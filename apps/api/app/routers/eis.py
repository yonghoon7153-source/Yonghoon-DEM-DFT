"""Impedance: upload a spectrum, fit a circuit, read the parameters off.

The workflow this replaces is manual end to end -- open the ``.mpr`` in
EC-Lab, export ``.mpt``, open that in ZView, draw a circuit, type six starting
values, fit, copy to the clipboard, paste into Excel.  Everything here is that
same sequence with nobody in it, which is only honest if the failures are as
visible as the successes: a fit that did not converge, a parameter whose error
bar swallows it, points dropped before fitting.  See ADR 0019.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import math
import re
from datetime import datetime, timezone

import numpy as np
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlmodel import Session, col, select

from wrdkit.eis import (
    LIQUID,
    SOLID,
    Spectrum,
    UnknownColumn,
    edge_misfit,
    inductive_mask,
    ionic_conductivity,
    label_arcs,
    read_mps_text,
    total_resistance,
)
from wrdkit.eis.biologic import read_mpr_sweeps, read_mpt_sweeps
from wrdkit.eis.circuit import CircuitError, parse_circuit
from wrdkit.eis.conductivity import (
    ACTIVATION_BASES,
    activation_energy,
    conductivity_ms_cm,
    real_axis_crossing,
)
from wrdkit.eis.derive import (
    CONFIGS,
    FULL,
    HALF,
    SYMMETRIC,
    blocking_verdict,
)
from wrdkit.eis.fit import is_exponent, seed_spread_exceeded

from .. import storage
from ..db import get_session
from ..deps import (
    checked_new_cell,
    circle_cm2,
    make_cell,
    one_upload_at_a_time,
    order_by_date_anchor,
    resolve_conditions,
)
from ..models import ExperimentGroup, Sample, SpectrumFit, SpectrumRecord
from ..schemas import (
    ActivationEnergyOut,
    ConductivityRowOut,
    DrtOut,
    DrtPeakOut,
    DrtSweepOut,
    EisDashboardOut,
    EisDashboardRow,
    LinearFitOut,
    RefitAllOut,
    ScanConductivityOut,
    ScanDeleteOut,
    ScanOut,
    ScanPointOut,
    ScanResistanceIn,
    ScanSocIn,
    ScanSocOut,
    ScanTemperatureIn,
    ScanValuesOut,
    SpectrumDetailOut,
    SpectrumFitOut,
    SpectrumOut,
    SpectrumPointsOut,
    SpectrumUpdate,
    SymDashboardOut,
    SymDashboardRow,
)
from ..settings import settings

#: 이 값을 만든 판정 규칙의 이름.  저장한 행마다 함께 남긴다 — 문턱을 나중에
#: 옮기면 옛 숫자가 어느 규칙으로 나온 것인지 알아야 다시 판정할 수 있다
#: (Codex 판정 리뷰 #6).  규칙을 바꾸면 이 이름도 올린다.
#:
#: v2 (ADR 0045 보완 9): 지수는 흩어짐을 비가 아니라 차이로 보고, 그 양 끝
#: (``spread_low``·``spread_high``)도 남긴다.  v1 행의 지수는 읽을 때 새 규칙을
#: 씌운다 (`apply_exchangeable`).
DETERMINATION_POLICY = "eis-ident-v2"

router = APIRouter(prefix="/api/eis", tags=["eis"])

KINDS = (LIQUID, SOLID)

#: 무엇을 쟀나.  전해질이 무엇이냐와는 다른 질문이고, 아크의 뜻을 바꾼다 —
#: 전고체 **대칭셀**의 두 아크는 벌크와 입계지만 **풀셀**의 두 아크는 아니다.
CELL_CONFIGS = CONFIGS

#: Circuits offered on screen, per measurement kind.  The first is the default.
#: These are the ones this lab actually uses -- the liquid list comes from the
#: procedure sheet, the solid one from an ion-blocking symmetric cell (two arcs
#: and a blocking tail).  A person can still type any circuit.
PRESETS: dict[str, list[dict]] = {
    LIQUID: [
        {"circuit": "L1-R0-p(R1,CPE1)-p(R2,CPE2)-Ws3",
         "label": "배선 + 두 아크 + 유한 확산",
         "note": "배선 인덕턴스를 함께 둔다. 7 MHz 까지 재면 케이블·셀 홀더의 인덕턴스가 고주파 점을 실수축 위로 밀어 올리고, 그 점들을 빼도 **바로 아래 점들이 이미 휘어 있다** — 없이 맞추면 모델이 그 굽이를 첫 아크를 찌그러뜨려 흉내낸다 (하프셀 실측에서 최대오차 12–15 %). 유도성 꼬리가 없는 파일이면 `L1` 은 미결정으로 뜨고, `auto` 는 χ² 로 고르므로 그때는 아래 회로가 이긴다."},
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)",
         "label": "두 아크 (SEI + 전하이동)",
         "note": "절차서의 기본 회로. 물리적으로 100% 맞지는 않지만 "
                 "피팅이 쉽고 오차가 크지 않아 관례로 쓴다."},
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)-W1",
         "label": "두 아크 + 확산 꼬리",
         "note": "저주파에 45° 직선이 보일 때. 전극 내부 리튬 확산."},
        {"circuit": "R0-p(R1,CPE1)",
         "label": "한 아크",
         "note": "반원이 하나만 보일 때."},
    ],
    SOLID: [
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)-CPE3",
         "label": "벌크 + 입계 + 블로킹",
         "note": "이온 블로킹 전극 대칭셀. 고주파 아크가 grain 내부, "
                 "저주파 아크가 grain boundary, 끝의 CPE 가 리튬 블로킹."},
        {"circuit": "p(R1,CPE1)-p(R2,CPE2)-CPE3",
         "label": "직렬 저항 없이",
         "note": "고주파 절편이 사실상 0 일 때."},
        {"circuit": "R0-p(R1,CPE1)-CPE3",
         "label": "아크 하나 + 블로킹",
         "note": "벌크와 입계가 분리되지 않을 때."},
    ],
}

#: 무엇을 쟀는지가 **어떤 회로를 기본으로 줄지**까지 정한다.
#:
#: 전해질 종류만으로는 부족하다.  같은 액체 전해질이라도 리튬 대극을 쓴
#: 하프셀은 대극의 계면이 아크를 하나 더 얹고, 대칭셀은 같은 전극이 둘이라
#: 아크가 두 배로 나온다 (한쪽 값은 절반이다).  풀셀은 두 전극이 겹쳐 보여
#: 분리가 안 된다.  아크의 *이름*은 이미 이 구분을 따르므로(ADR 0019,
#: derive.BY_CONFIG), 회로도 같은 축에 놓는다.
#:
#: 여기 없는 조합은 종류별 기본(``PRESETS``)으로 떨어진다.
PRESETS_BY_CONFIG: dict[tuple[str, str], list[dict]] = {
    # **인덕턴스가 먼저다.**  실측 2026-08-27, 하프셀 SOC 스캔 11스윕에서
    # `L1` 이 있고 없고가 그림을 갈랐다 (같은 씨앗·같은 restarts):
    #
    #     회로                        평균오차   최대오차   미결정
    #     R0-2아크-Ws3 (옛 기본)        2.04 %   12–15 %      0
    #     L1-R0-2아크-Ws3               1.61 %    2–4.5 %     12
    #     R0-3아크-Ws4                  0.96 %    8.8–12 %    12
    #     L1-R0-3아크-Ws4               0.65 %    1.8–3.8 %    4
    #
    # **최대오차 열이 요점이다.**  `L1` 없이는 12–15 % 가 전부 고주파 끝에
    # 몰렸다 -- 유도성 점을 빼도 그 **바로 아래** 점들이 이미 인덕턴스로
    # 휘어 있어서, 모델이 그 굽이를 첫 아크를 찌그러뜨려 흉내낸다.  화면에서
    # "반원 두 개가 안 나온다" 로 보이던 것이 그것이다.
    #
    # 전고체 프리셋은 ADR 0028 때 이미 `L1` 을 달았는데 액체 쪽만 빠져 있었다.
    (LIQUID, HALF): [
        {"circuit": "L1-R0-p(R1,CPE1)-p(R2,CPE2)-p(R3,CPE3)-Ws4",
         "label": "배선 + 아크 셋 + 유한 확산",
         "note": "실측 하프셀 SOC 스캔 11스윕에서 가장 잘 맞았다 "
                 "(평균 0.65 %, 최대 3.8 %). 아크가 셋인 것은 대극 필름, "
                 "작동전극 필름, 전하이동이 각각 다른 시간상수를 갖기 "
                 "때문이다 — 둘로 줄이면 가운데가 뭉개진다."},
        {"circuit": "L1-R0-p(R1,CPE1)-p(R2,CPE2)-Ws3",
         "label": "배선 + 아크 둘 + 유한 확산",
         "note": "아크가 둘로만 갈릴 때. 같은 실측에서 평균 1.61 %."},
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)-Ws3",
         "label": "확산이 유한할 때 (Ws · 배선 없이)",
         "note": "고주파에 유도성 꼬리가 아예 없을 때. 있으면 이 회로는 "
                 "그 굽이를 첫 아크로 흉내내서 최대오차가 12–15 % 로 "
                 "튄다 (실측). 저주파에서 45° 직선이 꺾여 반원으로 닫히면 "
                 "유한 확산이다 — χ² 가 반무한 W 보다 낮았다 (양극 21스윕 "
                 "5.5e-4 대 1.1e-3, 음극 16스윕 5.0e-4 대 5.4e-4)."},
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)-W3",
         "label": "대극 계면 + 전하이동 + 반무한 확산",
         "note": "리튬 대극 하프셀. 고주파 아크는 대개 리튬 표면 필름, "
                 "저주파 아크가 작동전극의 전하이동, 끝의 45° 가 확산."},
        {"circuit": "R0-p(R1,CPE1)-W2",
         "label": "아크 하나 + 확산",
         "note": "대극 아크와 작동전극 아크가 겹쳐 하나로 보일 때."},
    ],
    (LIQUID, FULL): [
        {"circuit": "L1-R0-p(R1,CPE1)-p(R2,CPE2)-Ws3",
         "label": "배선 + 두 아크 + 유한 확산",
         "note": "배선 인덕턴스를 함께 둔다. 7 MHz 까지 재면 케이블·셀 홀더의 인덕턴스가 고주파 점을 실수축 위로 밀어 올리고, 그 점들을 빼도 **바로 아래 점들이 이미 휘어 있다** — 없이 맞추면 모델이 그 굽이를 첫 아크를 찌그러뜨려 흉내낸다 (하프셀 실측에서 최대오차 12–15 %). 유도성 꼬리가 없는 파일이면 `L1` 은 미결정으로 뜨고, `auto` 는 χ² 로 고르므로 그때는 아래 회로가 이긴다."},
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)-W3",
         "label": "SEI + 전하이동 + 확산",
         "note": "풀셀은 두 전극이 함께 보인다 — 어느 쪽 아크인지는 이 "
                 "측정만으로 못 가른다."},
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)",
         "label": "두 아크 (절차서 기본)",
         "note": "확산 꼬리가 안 보이거나 저주파를 안 잰 경우."},
        {"circuit": "R0-p(R1,CPE1)",
         "label": "한 아크",
         "note": "반원이 하나만 보일 때."},
    ],
    (LIQUID, SYMMETRIC): [
        {"circuit": "L1-R0-p(R1,CPE1)-p(R2,CPE2)-W3",
         "label": "배선 + 두 아크 + 확산",
         "note": "배선 인덕턴스를 함께 둔다. 7 MHz 까지 재면 케이블·셀 홀더의 인덕턴스가 고주파 점을 실수축 위로 밀어 올리고, 그 점들을 빼도 **바로 아래 점들이 이미 휘어 있다** — 없이 맞추면 모델이 그 굽이를 첫 아크를 찌그러뜨려 흉내낸다 (하프셀 실측에서 최대오차 12–15 %). 유도성 꼬리가 없는 파일이면 `L1` 은 미결정으로 뜨고, `auto` 는 χ² 로 고르므로 그때는 아래 회로가 이긴다."},
        {"circuit": "R0-p(R1,CPE1)-W2",
         "label": "대칭셀 — 한 아크 + 확산",
         "note": "같은 전극이 둘이라 아크는 두 전극의 합이다. "
                 "한쪽 전극 값은 절반으로 본다."},
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)",
         "label": "두 아크",
         "note": "필름과 전하이동이 갈려 보일 때. 역시 한쪽은 절반이다."},
    ],
    # 대칭셀은 랩 코드를 아직 못 받았다 (ADR 0028).  임시로 전송선을 두되,
    # **한쪽 전극 값은 절반**이라는 것을 note 로 남긴다 -- 같은 전극이 둘이다.
    (SOLID, SYMMETRIC): [
        {"circuit": "R0-TL1",
         "label": "복합전극 모델 (임시)",
         "note": "반응이 전극 두께 전체에 퍼져 일어나는 모델(전송선). 같은 "
                 "전극이 둘이라 이온 경로 저항과 반응 저항은 두 전극의 합이다 "
                 "— 한쪽 값은 절반으로 본다. 랩의 대칭셀 모델이 오면 바꾼다."},
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)-CPE3",
         "label": "벌크 + 입계 + 블로킹",
         "note": "이온 블로킹 대칭셀 — 전도도를 내는 그 측정이다. 반응이 "
                 "일어나지 않으므로 복합전극 모델이 아니라 아크 둘(벌크·입계)과 "
                 "수직으로 서는 블로킹 꼬리로 읽는다."},
        # 황화물 블로킹 펠릿 (SS|전해질|SS).  실측 2026-09-23 검수: 온도 스캔 9개,
        # 70여 스윕에서 벌크·입계 반원은 7 MHz 위에 있어 보이지 않았다 (R0 ≈
        # 실수축 교점).  위의 두 아크 회로는 꼬리의 곡률을 µF 대 "아크" 로 흉내
        # 냈고, L1 이 없어 고주파 끝에서 11–30 % 어긋났다 — L1 을 단 첫 스윕들은
        # 최대 1.4–3.7 % (ADR 0041).
        {"circuit": "L1-R0-CPE1",
         "label": "블로킹 전해질 — 반원이 측정창 위에 있을 때",
         "note": "황화물 펠릿을 상온 근처에서 재면 벌크·입계 반원은 수 MHz 위에 "
                 "있어 보이지 않는다. 나이퀴스트는 배선 인덕턴스의 꼬리, 실수축 "
                 "절편, 수직으로 서는 블로킹 꼬리뿐이다. 절편 R0 가 전해질 저항"
                 "(벌크+입계)이고 CPE1 이 전극 이중층이다 — 전도도는 R0 로 낸다."},
        {"circuit": "L1-R0-p(R1,CPE1)-CPE2",
         "label": "블로킹 + 아크 하나",
         "note": "블로킹 꼬리 앞에 아크가 하나 보일 때 (Vadhva 외 2021 의 "
                 "R0(RQ)Q). 그 아크가 무엇인지는 커패시턴스가 가른다 — µF/cm² "
                 "대면 전극 계면이라 전도도는 R0 로, 입계 크기면 R0 + R1 로 "
                 "낸다 (벌크는 잰 주파수 위, 절편에 있다)."},
        {"circuit": "L1-R0-p(R1,CPE1)-p(R2,CPE2)-CPE3",
         "label": "아크 둘 + 블로킹 (배선 L 포함)",
         "note": "`벌크 + 입계 + 블로킹` 에 배선 인덕턴스를 더한 것 — 벌크와 입계 "
                 "반원이 둘 다 측정창 안에 보이는 펠릿(산화물)을 같은 배선으로 잴 "
                 "때. 황화물 펠릿(B11–B14)의 두 \"아크\" 는 µF/cm² 대 꼬리의 "
                 "곡률이었다 — 그때는 위의 `L1-R0-CPE1` 이다."},
        # 막지 않는 대칭셀 (Li|전해질|Li).  실측 2026-09-23: 저주파 위상이 0° 인
        # 셀을 위 회로로 맞추면 끝의 CPE3 가 Q=1000·n=1.00 으로 경계에 붙는다 —
        # 맞춤이 **있지도 않은 블로킹을 지우려는** 모습이다.  이 회로가 있어야
        # `auto` 가 그 셀에 맞는 답을 고를 수 있다.
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)",
         "label": "두 아크 — 블로킹 없이",
         "note": "저주파 끝이 수직으로 서지 않고 실수축으로 내려올 때 (위상이 "
                 "0° 로 돌아온다). Li|전해질|Li 처럼 이온을 막지 않는 전극이면 "
                 "이것이다. 이때 두 아크는 벌크·입계가 아닐 수 있다 — 벌크 "
                 "아크는 보통 MHz 위에 있어서 R0 에 섞인다. 전도도는 막는 셀에서 "
                 "잰다."},
    ],
    # 전고체는 랩의 실제 모델을 쓴다 (ADR 0028).  아크 회로는 뺐다 -- 복합전극의
    # 저주파는 계면 하나가 아니라 두께 전체에 퍼진 반응이고, R-CPE 는 그것을
    # 숫자가 아무 뜻도 없는 값으로만 흉내낼 수 있다.
    (SOLID, FULL): [
        {"circuit": "L1-R0-p(R1,CPE1)-TL1",
         "label": "복합전극 + 확산 (전고체 기본)",
         "note": "반응이 전극 표면이 아니라 두께 전체에 퍼져 일어나는 "
                 "모델이다(전송선 TLM). L1 배선 인덕턴스, R0 직렬 저항, "
                 "p(R1,CPE1) 상대 전극 아크, TL1 이 복합전극 — 이온이 지나는 "
                 "길의 저항과 전자가 지나는 길의 저항을 따로 두고 그 사이에서 "
                 "반응과 확산이 일어난다. 고주파의 45° 직선과 저주파에서 "
                 "실수축이 이온 저항의 1/3 만큼 밀리는 것이 이 모델의 표시다."},
        {"circuit": "R0-TL1",
         "label": "복합전극만 (가장 단순)",
         "note": "상대 전극 아크가 안 보이고 배선 인덕턴스도 없을 때. "
                 "파라미터가 다섯 개 적어 값이 훨씬 잘 결정된다 — 잘 안 맞을 "
                 "때 여기서 시작해 하나씩 붙이는 편이 빠르다."},
        {"circuit": "L1-R0-p(R1,CPE1)-TLR1",
         "label": "복합전극 — 확산 항 없이",
         "note": "저주파 꼬리가 안 보일 때. 반응 저항과 계면 축전만 남긴다."},
    ],
    (SOLID, HALF): [
        {"circuit": "L1-R0-p(R1,CPE1)-TL1",
         "label": "복합전극 + 확산 (전고체 하프셀 기본)",
         "note": "하프셀도 작동전극은 복합전극이라 풀셀과 같은 모델이 먼저다. "
                 "상대 전극(리튬/인듐) 계면은 앞의 p(R1,CPE1) 이 받는다."},
        {"circuit": "R0-p(R1,CPE1)-p(R2,CPE2)-CPE3",
         "label": "블로킹 꼬리로 끝날 때",
         "note": "저주파가 45° 가 아니라 수직으로 서면 확산이 아니라 블로킹이다."},
    ],
}


#: ``circuit=auto`` — 프리셋을 전부 맞춰 보고 가장 잘 맞은 것을 쓴다.
#:
#: 사람이 하던 일이 그대로 이것이다: 회로를 바꿔 가며 몇 번 맞춰 보고 χ² 와
#: 모양을 본다.  기본 회로 하나만 돌리면 그 회로가 이 셀에 안 맞을 때 "피팅이
#: 이상하다" 로만 보이는데, 실제로는 **회로가 틀린 것**이다 -- 실측 전고체
#: 풀셀 스캔에서 기본이던 반무한 W 는 21스윕 중 한 번도 못 이겼다.
AUTO = "auto"


def presets_for(kind: str, config: str = "") -> list[dict]:
    """The circuits to offer for this measurement, most likely first."""
    return PRESETS_BY_CONFIG.get((kind, config)) or PRESETS[kind]


def _get(session: Session, spectrum_id: int) -> SpectrumRecord:
    record = session.get(SpectrumRecord, spectrum_id)
    if record is None:
        raise HTTPException(404, f"spectrum {spectrum_id} not found")
    return record


def _validate_kind(kind: str) -> str:
    if kind not in KINDS:
        raise HTTPException(422, f"kind must be one of {', '.join(KINDS)}")
    return kind


def _validate_config(config: str) -> str:
    """빈 문자열은 "아직 안 정함" 이다 — 틀린 값이 아니라 없는 값."""
    if config and config not in CELL_CONFIGS:
        raise HTTPException(
            422, f"cell_config must be one of {', '.join(CELL_CONFIGS)} (or empty)")
    return config


#: 목록이 맞춤을 한 번에 읽을 때 `IN (...)` 에 넣는 id 수.  SQLite 의 변수 상한
#: (옛 판 999) 아래로 잘라 묻는다.
_IN_CHUNK = 500


def _fits_by_spectrum(session: Session, spectrum_ids) -> dict[int, list[SpectrumFit]]:
    """스펙트럼마다의 맞춤 — 목록 하나에 조회 한두 번으로 (ADR 0048 보완 2).

    행마다 `select(SpectrumFit) ... == id` 를 물으면 목록 길이만큼 조회가 는다
    (합성 710 행에서 목록 시간의 절반).  답은 같아야 한다: 한 스펙트럼의 맞춤을
    **id 순**으로 둔다 -- 행마다 물을 때 SQLite 가 주던 차례이고, `_in_use` 의
    동률은 그 차례로 갈린다.
    """
    ids = sorted({int(i) for i in spectrum_ids if i is not None})
    out: dict[int, list[SpectrumFit]] = {i: [] for i in ids}
    for start in range(0, len(ids), _IN_CHUNK):
        chunk = ids[start:start + _IN_CHUNK]
        for fit in session.exec(
                select(SpectrumFit).where(SpectrumFit.spectrum_id.in_(chunk))):
            out[fit.spectrum_id].append(fit)
    for fits in out.values():
        fits.sort(key=lambda fit: fit.id or 0)
    return out


def _warm_identity_map(session: Session, records) -> None:
    """행마다 `session.get` 으로 꺼낼 셀과 그룹을 한 번에 읽어 둔다.

    `_out` 과 `resolve_conditions` 는 행마다 셀·그룹을 `session.get` 으로
    꺼낸다.  처음 꺼낼 때마다 조회가 하나씩 나가는데, 여기서 미리 읽어 두면
    그 뒤는 세션의 identity map 이 답한다 -- 코드는 그대로, 조회만 준다.
    """
    sample_ids = sorted({r.sample_id for r in records if r.sample_id})
    for start in range(0, len(sample_ids), _IN_CHUNK):
        session.exec(select(Sample).where(
            Sample.id.in_(sample_ids[start:start + _IN_CHUNK]))).all()
    session.exec(select(ExperimentGroup)).all()


def _out(session: Session, record: SpectrumRecord, *,
         duplicate: bool = False, spread_to: int = 0, cell_created: bool = False,
         fits: list[SpectrumFit] | None = None) -> SpectrumOut:
    """``fits`` 를 주면 그 스펙트럼의 맞춤을 다시 묻지 않는다 (목록이 한꺼번에 읽어 둔 것)."""
    sample_name = None
    if record.sample_id:
        sample = session.get(Sample, record.sample_id)
        sample_name = sample.name if sample else None
    if fits is None:
        fits = session.exec(
            select(SpectrumFit).where(SpectrumFit.spectrum_id == record.id)).all()
    best = _in_use(fits)
    return SpectrumOut(
        **record.model_dump(exclude={"settings_json"}),
        **resolve_conditions(session, record),
        sample_name=sample_name,
        fit_count=len(fits),
        best_chi_squared=best.chi_squared if best else None,
        best_circuit=best.circuit if best else "",
        duplicate=duplicate,
        cell_created=cell_created,
        spread_to_sweeps=spread_to,
        area_cm2_effective=_geometry(session, record)[1],
        cell_config_effective=_cell_config(record),
    )


def _geometry(session: Session, record: SpectrumRecord) -> tuple[float | None, float | None]:
    """Thickness in cm and area in cm², the spectrum's own or the cell's.

    Returns ``None`` for whatever is missing rather than a default: a
    conductivity computed from a made-up thickness is a made-up conductivity
    and looks exactly like a measured one (§0.4).
    """
    thickness_um = record.thickness_um
    area = record.area_cm2
    # 잰 것은 지름이고 면적은 거기서 나온 수다.  그래도 **적어 넣은 면적이
    # 이긴다**: 원이 아닌 전극이 있고, 그때 지름은 잴 수 있는 값이 아니다.
    if area is None and record.diameter_mm:
        area = circle_cm2(record.diameter_mm)
    if (thickness_um is None or area is None) and record.sample_id:
        sample = session.get(Sample, record.sample_id)
        if sample is not None:
            if thickness_um is None:
                thickness_um = sample.thickness_um
            if area is None:
                area = sample.area_cm2
                if area is None and sample.diameter_mm:
                    area = circle_cm2(sample.diameter_mm)
    thickness_cm = thickness_um / 1e4 if thickness_um else None
    return thickness_cm, area


# --------------------------------------------------------------------------
# reading
# --------------------------------------------------------------------------
@router.get("/circuits")
def circuits():
    """The circuits the screen offers, and what each one is for."""
    kind_label = {LIQUID: "액체 전해질", SOLID: "전고체"}
    config_label = {SYMMETRIC: "대칭셀", FULL: "풀셀", HALF: "하프셀"}
    return {
        "kinds": [{"kind": kind, "label": kind_label[kind],
                   "presets": PRESETS[kind]} for kind in KINDS],
        "auto": AUTO,
        # 여섯 조합 — 화면의 드롭박스 하나가 이것을 그대로 쓴다.  아크의
        # 이름과 회로가 같은 축에서 갈리므로, 고르는 것도 한 번이어야 한다.
        "combinations": [
            {"kind": kind, "cell_config": config,
             "label": f"{kind_label[kind]} · {config_label[config]}",
             "presets": presets_for(kind, config)}
            for kind in KINDS for config in CELL_CONFIGS
        ],
    }


@router.get("/spectra", response_model=list[SpectrumOut])
def list_spectra(session: Session = Depends(get_session),
                 kind: str | None = Query(None),
                 cell_config: str | None = Query(None),
                 sample_id: int | None = Query(None),
                 search: str | None = Query(None)):
    statement = select(SpectrumRecord)
    if kind:
        statement = statement.where(SpectrumRecord.kind == _validate_kind(kind))
    if cell_config:
        statement = statement.where(
            SpectrumRecord.cell_config == _validate_config(cell_config))
    if sample_id is not None:
        statement = statement.where(SpectrumRecord.sample_id == sample_id)
    records = session.exec(
        statement.order_by(SpectrumRecord.uploaded_at.desc())).all()
    # **한 셀 안이냐 전체 목록이냐로 순서가 갈린다.**
    #
    # 한 셀 안(`sample_id`)에서는 사이클 번호가 사람이 보고 싶은 순서다 — 3번
    # 다음이 200번이지 올린 순서가 아니다.  스윕 번호가 마지막 기준인 것도
    # 그 자리의 이야기다: SOC 스캔의 21행은 사이클 번호가 전부 비어 있고 같은
    # 커밋에서 나와 시각도 같아서, 이것이 없으면 순서가 DB 가 주는 대로다.
    # 스윕 순서는 곧 측정 순서이고 SOC 순서다 (ADR 0022).
    #
    # 그런데 **전체 목록에서는 그 규칙이 해롭다.**  서로 다른 셀의 1번들이 위에
    # 모이고 방금 올린 200번은 한참 아래에 묻힌다 — 실측으로 그렇게 됐다.
    # 여기서 사람이 찾는 것은 늘 방금 올린 것이므로 시각순을 그대로 둔다.
    if sample_id is not None:
        records = sorted(records, key=lambda r: (r.at_cycle is None,
                                                 r.at_cycle if r.at_cycle is not None else 0,
                                                 r.uploaded_at, r.sweep_index))
    else:
        # **초 단위로 자른다.**  SOC 스캔 한 파일의 21행은 한 번의 업로드에서
        # 나오지만 행마다 `_now()` 가 따로 불려서 마이크로초가 다르다.  그대로
        # 내림차순으로 세우면 한 스캔 안이 거꾸로 뒤집힌다 -- 21번 스윕이 맨 위,
        # 1번이 맨 아래.  SOC 순서로 안 보이면 21행을 훑어야 한다 (ADR 0022).
        #
        # 같은 초에 들어온 것은 한 번의 업로드다.  그 안에서는 스윕 번호가
        # 순서이고, 그것이 곧 측정 순서이자 SOC 순서다.
        records = sorted(
            records,
            key=lambda r: (r.uploaded_at.replace(microsecond=0), -r.sweep_index),
            reverse=True)
    if search:
        needle = search.lower()
        records = [r for r in records
                   if needle in r.name.lower() or needle in r.original_name.lower()]
    _warm_identity_map(session, records)
    fits = _fits_by_spectrum(session, (record.id for record in records))
    return [_out(session, record, fits=fits.get(record.id or 0, []))
            for record in records]


@router.get("/spectra/{spectrum_id}", response_model=SpectrumDetailOut)
def read_spectrum(spectrum_id: int, session: Session = Depends(get_session)):
    record = _get(session, spectrum_id)
    thickness_cm, area = _geometry(session, record)
    fits = session.exec(
        select(SpectrumFit).where(SpectrumFit.spectrum_id == spectrum_id)
        .order_by(SpectrumFit.created_at.desc())).all()
    return SpectrumDetailOut(
        **_out(session, record).model_dump(),
        settings=json.loads(record.settings_json) if record.settings_json else {},
        thickness_cm=thickness_cm,
        fits=[_fit_out(session, record, fit) for fit in fits],
    )


def _load_points(record: SpectrumRecord):
    """This spectrum's points -- from the cache, or rebuilt from the original.

    The cache is verified against the record's hash (a swapped or stale file
    under the right id returned another cell's impedance, review #12), and a
    missing or wrong cache is not the user's problem while the immutable
    original is still on disk: it is re-parsed and re-cached here.  Only when
    the original is gone too does this ask for a re-upload -- and the upload
    path restores originals even for known hashes, so that advice now works.
    """
    spectrum = storage.load_spectrum(record.id, record.sha256)
    if spectrum is not None:
        return spectrum
    path = storage.spectrum_upload_path(record.sha256, record.source_format)
    try:
        content = path.read_bytes()
    except OSError:
        raise HTTPException(
            409, f"{record.name}: 파싱 결과도 원본도 없습니다 — "
                 f"파일을 다시 올려 주세요") from None
    if hashlib.sha256(content).hexdigest() != record.sha256:
        raise HTTPException(
            409, f"{record.name}: 저장된 원본이 기록과 다릅니다 — "
                 f"파일을 다시 올려 주세요")
    try:
        spectrum = _sweep_spectrum(record, content)
    except HTTPException:
        raise
    except (UnknownColumn, ValueError) as exc:
        raise HTTPException(409, f"{record.name}: 원본을 다시 읽지 못했습니다 "
                                 f"— {exc}") from exc
    storage.cache_spectrum(record.id, spectrum, record.sha256)
    return spectrum


def _sweep_spectrum(record: SpectrumRecord, content: bytes) -> Spectrum:
    """이 기록의 스윕을 원본 바이트에서 다시 읽는다 — **스윕 번호로** 고른다.

    전에는 파일 전체를 한 스윕으로 읽었다 (`read_mpr_bytes`).  그 함수는 스윕이
    여럿이면 일부러 거절하므로, 스캔의 캐시 하나가 사라지면 되살리는 길이
    늘 409 로 끝났다 (ADR 0040).

    오늘 파서가 센 스윕 수가 기록과 다르면 **고르지 않는다.**  번호가 가리키는
    스윕이 바뀌었을 수 있고, 그때 조용히 고르면 다른 온도·다른 SOC 의 점이 이
    이름으로 들어간다.
    """
    sweeps, _ = _parse_sweeps(content, record.original_name or record.name)
    return _pick_sweep(record, sweeps)


def _pick_sweep(record: SpectrumRecord, sweeps: list) -> Spectrum:
    """읽어 둔 스윕들에서 이 기록의 것을 고른다 — 스윕 수가 기록과 같을 때만.

    `_sweep_spectrum` 과 나눈 이유: 검수는 한 원본을 한 번만 파싱해 스윕
    스물이 나눠 쓴다 (ADR 0040).  고르는 규칙은 한 곳에만 둔다.
    """
    declared = record.sweep_count or 1
    if len(sweeps) != declared:
        raise ValueError(
            f"원본에서 스윕이 {len(sweeps)}개 읽히는데 기록은 {declared}개입니다 — "
            f"어느 스윕인지 확신할 수 없어 고르지 않습니다")
    index = (record.sweep_index or 1) - 1
    if not 0 <= index < len(sweeps):
        raise ValueError(f"스윕 번호 {record.sweep_index} 가 파일에 없습니다")
    return sweeps[index].spectrum


def _id_list(ids: str) -> list[int]:
    """``"3,7,9"`` -> ``[3, 7, 9]``.

    겹쳐 그리는 화면이 쓰는 상한(12)이 여기 한 군데에 있다.  점과 맞춤 곡선이
    서로 다른 상한을 쓰면 한쪽만 잘려 돌아오고, 그 그림은 곡선이 없는 그림과
    구분되지 않는다.
    """
    wanted: list[int] = []
    for chunk in ids.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if not chunk.lstrip("-").isdigit():
            raise HTTPException(422, f"스펙트럼 id 가 아닙니다: {chunk!r}")
        wanted.append(int(chunk))
    if not wanted:
        raise HTTPException(422, "고른 스펙트럼이 없습니다")
    if len(wanted) > 12:
        raise HTTPException(422, "한 번에 12개까지만 겹쳐 그립니다")
    return wanted


@router.get("/points", response_model=list[SpectrumPointsOut])
def many_points(ids: str = Query(..., description="쉼표로 구분한 스펙트럼 id"),
                session: Session = Depends(get_session)):
    """여러 스펙트럼의 점을 한 번에.

    나이퀴스트를 겹쳐 그리려면 두세 개가 동시에 필요하고, 하나씩 부르면 화면이
    부분적으로 채워지며 축이 두 번 다시 잡힌다.  못 읽은 것은 **조용히 빠지지
    않고** 그 자리에서 404 로 말한다 — 곡선 하나가 없는 그림은 있는 그림과
    구분되지 않는다.
    """
    wanted = _id_list(ids)

    out = []
    for spectrum_id in wanted:
        record = _get(session, spectrum_id)
        out.append(_points_out(record, _load_points(record)))
    return out


def _points_out(record: SpectrumRecord, spectrum) -> SpectrumPointsOut:
    return SpectrumPointsOut(
        id=record.id,
        name=record.name,
        kind=record.kind,
        at_cycle=record.at_cycle,
        frequency_hz=[float(v) for v in spectrum.frequency_hz],
        z_re=[float(v) for v in spectrum.z_re],
        z_im=[float(v) for v in spectrum.z_im],
        magnitude=[float(v) for v in spectrum.magnitude],
        phase_deg=[float(v) for v in spectrum.phase_deg],
    )


@router.get("/fits", response_model=list[SpectrumFitOut])
def many_fits(ids: str = Query(..., description="쉼표로 구분한 스펙트럼 id"),
              session: Session = Depends(get_session)):
    """여러 스펙트럼의 **가장 잘 맞은** 피팅을 한 번에.

    ``/points`` 와 짝이다.  겹쳐 보는 화면에서 맞춤 곡선을 실측 위에 얹으려면
    고른 것 전부의 곡선이 동시에 필요하고, 하나씩 부르면 축이 열두 번 다시
    잡힌다.

    ``/points`` 와 달리 **없는 것은 404 가 아니다.**  피팅은 스펙트럼마다 있을
    수도 없을 수도 있는 것이라, 없다는 사실 자체가 화면이 말해야 할 내용이다
    (§0.4) -- 돌아온 목록에 없는 id 가 곧 "아직 안 맞췄다" 이고, 화면은 그
    이름을 적는다.  스펙트럼 자체가 없으면 그때는 404 다.
    """
    out = []
    for spectrum_id in _id_list(ids):
        record = _get(session, spectrum_id)
        fit = _best_fit(session, spectrum_id)
        if fit is not None:
            out.append(_fit_out(session, record, fit))
    return out


@router.get("/spectra/{spectrum_id}/points", response_model=SpectrumPointsOut)
def spectrum_points(spectrum_id: int, session: Session = Depends(get_session)):
    """The measured points, raw ohms and hertz (ADR 0001)."""
    record = _get(session, spectrum_id)
    return _points_out(record, _load_points(record))


# --------------------------------------------------------------------------
# 대시보드 -- 셀 한 줄
# --------------------------------------------------------------------------

def _group_names(session: Session, sample) -> tuple[int | None, str, str]:
    """(그룹 id, 그룹 이름, 상위 그룹 이름).

    셋을 함께 내는 이유는 화면이 이 한 줄로 두 가지를 하기 때문이다: 그룹·
    소그룹으로 거르기(id)와 "부모 · 자식" 으로 적기(이름 둘).  id 만 주면
    화면이 그룹 표를 한 번 더 물어야 하고, 이름만 주면 소그룹으로 거를 수
    없다 (ADR 0025).
    """
    return _group_by_id(session, sample.group_id if sample is not None else None)


def _group_by_id(session: Session, group_id: int | None) -> tuple[int | None, str, str]:
    """같은 셋을, 셀이 아니라 **그룹 id 하나**에서.

    셀에 안 붙은 측정도 자기 그룹을 가진다 (ADR 0027).  대시보드가 셀을 통해서만
    그룹을 읽으면 그 줄의 그룹 칸이 늘 비고, 화면은 "그룹이 없는 측정" 이라고
    말하게 된다 -- 실제로는 적혀 있는데 읽는 길이 없었을 뿐이다.
    """
    group = session.get(ExperimentGroup, group_id) if group_id else None
    if group is None:
        return None, "", ""
    parent = session.get(ExperimentGroup, group.parent_id) if group.parent_id else None
    return group.id, group.name, parent.name if parent else ""

def _series_resistance(parameters: list[dict]) -> float | None:
    """직렬 저항 (R0/Rs).  결정되지 않았으면 `None` 이다.

    이름으로 찾는다.  회로마다 순서가 다르고, 저장할 때 고주파 아크가 앞으로
    오도록 다시 정렬하므로 위치는 믿을 것이 못 된다.
    """
    for entry in parameters:
        if entry.get("name") in ("R0", "Rs") and entry.get("determined"):
            return float(entry["value"])
    return None


@router.get("/dashboard", response_model=EisDashboardOut)
def dashboard(session: Session = Depends(get_session)):
    """셀마다 한 줄: 몇 개 쟀고, 몇 개 맞췄고, 저항이 얼마인가.

    충방전 대시보드와 같은 자리에 서는 화면이라 같은 규칙을 따른다 -- 맞춘 적이
    없으면 저항 칸은 비고, 0 이 아니다 (§0.4).  전해질 종류가 한 셀 안에서
    갈리면 종류 칸도 비운다: 액체와 전고체의 아크는 이름부터 다르므로
    (ADR 0019) 둘을 한 줄로 요약하면 그 줄이 거짓말을 한다.
    """
    records = session.exec(select(SpectrumRecord)).all()
    by_sample: dict[int, list[SpectrumRecord]] = {}
    #: 셀에 안 붙은 것은 **파일**로 묶는다.  스윕이 스물인 SOC 스캔 하나가
    #: 스무 줄이 되면 표가 그것만으로 덮인다 (ADR 0022 와 같은 셈법).
    loose: dict[str, list[SpectrumRecord]] = {}
    for record in records:
        if record.sample_id is None:
            loose.setdefault(record.sha256, []).append(record)
            continue
        by_sample.setdefault(record.sample_id, []).append(record)

    rows = []
    for sample_id, items in by_sample.items():
        sample = session.get(Sample, sample_id)
        if sample is None:
            # 셀이 지워졌는데 스펙트럼이 남아 있다.  붙어 있지 않은 것과 같이
            # 다루는 편이 정확하다 -- 갈 곳 없는 것은 마찬가지다.
            for orphan in items:
                loose.setdefault(orphan.sha256, []).append(orphan)
            continue
        items = sorted(items, key=lambda r: (r.measured_at or r.uploaded_at,
                                             r.sweep_index))
        kinds = {r.kind for r in items}
        configs = {r.cell_config for r in items if r.cell_config}
        # 스캔은 **파일** 단위다.  스윕 21개를 스캔 21개로 세면 이 셀이 스물한
        # 번 측정한 것처럼 보인다.
        scans = {r.sha256 for r in items if r.sweep_count > 1}

        latest = items[-1]
        lead = _lead_sweep(latest, items)
        fit = _best_fit(session, latest.id or 0)
        parameters = apply_exchangeable(
            fit.circuit, json.loads(fit.parameters_json)) if fit and fit.parameters_json else []
        total = None
        if parameters:
            total = total_resistance(_FitStub(
                circuit=fit.circuit,
                parameters=_stub_parameters(fit.circuit, parameters)))

        group_id, group_name, parent_name = _group_names(session, sample)
        rows.append(EisDashboardRow(
            sample_id=sample_id,
            sample_name=sample.name,
            name=latest.original_name or latest.name,
            spectrum_id=lead.id,
            scan_sha256=latest.sha256 if latest.sweep_count > 1 else "",
            group_id=group_id,
            group_name=group_name,
            group_parent_name=parent_name,
            owner=sample.created_by or "",
            kind=next(iter(kinds)) if len(kinds) == 1 else "",
            cell_config=next(iter(configs)) if len(configs) == 1 else "",
            spectra=len(items),
            scans=len(scans),
            fitted=sum(1 for r in items if _best_fit(session, r.id or 0)),
            purposes=sorted({r.purpose for r in items if r.purpose}),
            last_circuit=fit.circuit if fit else "",
            last_at_cycle=latest.at_cycle,
            series_resistance_ohm=_series_resistance(parameters),
            total_resistance_ohm=total,
            measured_at=latest.measured_at or latest.uploaded_at,
            # 이 줄의 것 중 가장 늦게 올라온 때 — `latest` 는 잰 때로 고른
            # 것이라 그 하나만 보면 나중에 올린 옛 측정을 놓친다.
            uploaded_at=max(r.uploaded_at for r in items),
            # 차례를 정하는 값 (아래 `order_by_date_anchor`).  이 줄의 것 중
            # 하나라도 적혀 있으면 그중 가장 늦은 날로 본다 — 한 줄에 여러
            # 측정이 묶이므로, 하나만 비었다고 이 셀 전체를 "안 적음" 으로
            # 올리면 이미 정리된 셀이 맨 위에 계속 남는다.
            test_date=max((r.test_date for r in items if r.test_date), default=""),
        ))

    # 안 붙은 파일도 줄로.  셀 칸이 비어 있다는 것 자체가 이 줄의 정보다 --
    # 그것이 곧 "이 파일에는 아직 할 일이 있다" 이고, 배너로만 세면 몇 개인지만
    # 알고 무엇인지는 다른 화면에 가야 안다.
    unattached = 0
    for items in loose.values():
        items = sorted(items, key=lambda r: (r.measured_at or r.uploaded_at,
                                             r.sweep_index))
        unattached += len(items)
        kinds = {r.kind for r in items}
        configs = {r.cell_config for r in items if r.cell_config}
        latest = items[-1]
        lead = _lead_sweep(latest, items)
        fit = _best_fit(session, latest.id or 0)
        parameters = apply_exchangeable(
            fit.circuit, json.loads(fit.parameters_json)) if fit and fit.parameters_json else []
        total = None
        if parameters:
            total = total_resistance(_FitStub(
                circuit=fit.circuit,
                parameters=_stub_parameters(fit.circuit, parameters)))
        # 같은 파일의 스윕들이 저마다 다른 그룹일 수 있다.  하나로 모이지
        # 않으면 그룹을 비운다 -- 아무 하나를 골라 적으면 그 줄이 거짓말한다.
        own = {r.group_id for r in items if r.group_id}
        group_id, group_name, parent_name = _group_by_id(
            session, next(iter(own)) if len(own) == 1 else None)
        rows.append(EisDashboardRow(
            sample_id=None,
            sample_name="",
            name=latest.original_name or latest.name,
            spectrum_id=lead.id,
            scan_sha256=latest.sha256 if latest.sweep_count > 1 else "",
            attached=False,
            group_id=group_id,
            group_name=group_name,
            group_parent_name=parent_name,
            owner=latest.created_by or "",
            kind=next(iter(kinds)) if len(kinds) == 1 else "",
            cell_config=next(iter(configs)) if len(configs) == 1 else "",
            spectra=len(items),
            scans=1 if latest.sweep_count > 1 else 0,
            fitted=sum(1 for r in items if _best_fit(session, r.id or 0)),
            purposes=sorted({r.purpose for r in items if r.purpose}),
            last_circuit=fit.circuit if fit else "",
            last_at_cycle=latest.at_cycle,
            series_resistance_ohm=_series_resistance(parameters),
            total_resistance_ohm=total,
            measured_at=latest.measured_at or latest.uploaded_at,
            # 이 줄의 것 중 가장 늦게 올라온 때 — `latest` 는 잰 때로 고른
            # 것이라 그 하나만 보면 나중에 올린 옛 측정을 놓친다.
            uploaded_at=max(r.uploaded_at for r in items),
            # 차례를 정하는 값 (아래 `order_by_date_anchor`).  이 줄의 것 중
            # 하나라도 적혀 있으면 그중 가장 늦은 날로 본다 — 한 줄에 여러
            # 측정이 묶이므로, 하나만 비었다고 이 셀 전체를 "안 적음" 으로
            # 올리면 이미 정리된 셀이 맨 위에 계속 남는다.
            test_date=max((r.test_date for r in items if r.test_date), default=""),
        ))

    # 붙은 것이 먼저, 그 안에서 그룹·셀 이름순.  안 붙은 것은 아래로 모인다 --
    # 표의 첫인상이 "아직 정리 안 된 파일" 이 되면 안 된다.
    # **가장 늦게 올라온 것이 맨 위다.**  이 표를 여는 가장 흔한 이유가 "방금
    # 올린 것을 본다" 이고, 그때 그것이 어디 있는지 찾아야 하면 표가 일을 안 한
    # 셈이다.  잰 때가 아니라 올린 때로 세는 이유는 지난달에 잰 파일을 오늘
    # 올리는 일이 흔해서다.
    #
    # 붙은 것을 위로 올리던 규칙은 뺐다.  올린 직후가 바로 안 붙은 상태라,
    # 그 규칙이 정확히 방금 올린 줄을 아래로 밀어냈다.
    # 같은 때에 올라온 줄끼리는 예전 순서(그룹 · 셀 · 이름)를 지킨다.  파이썬의
    # 정렬은 안정적이므로 두 번 부르면 "올린 때 내림차순, 동률은 이름순" 이
    # 된다 — 한 key 에 reverse=True 로 묶으면 이름까지 거꾸로 간다.
    rows.sort(key=lambda r: (r.group_name, r.sample_name, r.name))
    # 그리고 **시험일을 아직 안 적은 줄이 맨 위**다 — 충방전 대시보드·셀
    # 라이브러리와 같은 규칙 (`deps.order_by_date_anchor`).  안 적은 줄이 곧
    # 할 일이 남은 줄이고, 그 줄을 날짜 정렬의 끝으로 밀면 채워 넣으라고
    # 보여 주는 자리가 가장 안 보이는 자리가 된다.
    rows = order_by_date_anchor(
        rows,
        anchor=lambda r: r.test_date or "",
        recency=lambda r: r.uploaded_at or datetime.min,
    )
    return EisDashboardOut(rows=rows, unattached=unattached)


# --------------------------------------------------------------------------
# 스캔 -- 한 파일에서 나온 스윕들을 하나로 (ADR 0022)
# --------------------------------------------------------------------------
#: 스윕이 이보다 적으면 스캔이라고 부르지 않는다.  둘은 "전·후" 이고, 그것은
#: 목록 화면이 이미 하는 일이다.  추세선은 셋부터 선이 된다.
MIN_SCAN_SWEEPS = 3


def _best_fit(session: Session, spectrum_id: int) -> SpectrumFit | None:
    """그 스펙트럼의 **쓰는 맞춤**.  수렴한 것이 없으면 ``None``.

    고른 것(``chosen_at``)이 있으면 가장 최근에 고른 것이다 (ADR 0045).  없으면
    수렴한 것 중 χ² 가 가장 작은 것 — 가장 최근 것이 아니다: SOC 스캔은 스물을
    한꺼번에 피팅하고, 그중 몇은 회로를 바꿔 다시 맞춘다.  추세선에는 각 SOC 에서
    **가장 잘 맞은** 값이 놓여야 서로 비교가 된다.

    χ² 최소만으로는 모자랐다: 파라미터가 많은 회로일수록 χ² 가 작아서, 검수가
    권한 단순한 회로로 다시 맞춰도 옛 회로가 계속 쓰였다.  그래서 사람이 (또는
    `bml refit` 이) 고른 것이 이긴다.
    """
    return _in_use(session.exec(
        select(SpectrumFit).where(SpectrumFit.spectrum_id == spectrum_id)).all())


def _in_use(fits) -> SpectrumFit | None:
    """`_best_fit` 의 규칙 — 이미 읽어 둔 한 스펙트럼의 맞춤들에서 고른다.

    목록(`_out` 의 ``best_circuit``)과 상세가 서로 다른 맞춤을 가리키지 않게
    규칙을 한 곳에 둔다.
    """
    usable = [f for f in fits if f.converged and f.chi_squared is not None]
    if not usable:
        return None
    chosen = [f for f in usable if f.chosen_at is not None]
    if chosen:
        return max(chosen, key=lambda f: (f.chosen_at, f.id or 0))
    return min(usable, key=lambda f: f.chi_squared)


def _scan_point(session: Session, record: SpectrumRecord) -> ScanPointOut:
    point = ScanPointOut(
        spectrum_id=record.id or 0,
        sweep_index=record.sweep_index,
        name=record.name or record.original_name,
        capacity_mah=record.capacity_mah,
        potential_v=record.potential_v,
        soc_percent=record.soc_percent,
        temperature_c=record.temperature_c,
        resistance_ohm=record.resistance_ohm,
        n_points=record.n_points,
        frequency_start_hz=record.frequency_start_hz,
        frequency_end_hz=record.frequency_end_hz,
    )
    fit = _best_fit(session, record.id or 0)
    if fit is None:
        return point
    point.fit_id = fit.id
    point.circuit = fit.circuit
    point.chi_squared = fit.chi_squared

    parameters = apply_exchangeable(
        fit.circuit, json.loads(fit.parameters_json) if fit.parameters_json else [])
    # 미결정 파라미터는 빼고 넘긴다.  오차막대가 값을 삼킨 점을 추세선에
    # 얹으면, 화면은 그것을 다른 점과 똑같이 그리고 사람은 그것이 측정값인 줄
    # 안다 (§0.4).  뺀 자리는 선이 끊어져서 보인다.
    point.values = {p["name"]: float(p["value"]) for p in parameters
                    if p.get("determined")}
    # **단위도 같이 보낸다.**  면적으로 규격화해도 되는 값인지는 단위가 정하지
    # 이름이 정하지 않는다 (`ScanPointOut.units`).  값이 미결정이라 안 나가는
    # 파라미터의 단위까지 보낸다 — 표의 머리 칸은 값이 없어도 서 있다.
    point.units = {p["name"]: str(p.get("unit") or "") for p in parameters}
    # 회로가 달라도 뜻이 같은 둘.  스윕 표가 SOC 를 따라가는 값이 이것이고,
    # 파라미터 이름(`R0`/`Rs`)은 회로마다 달라 표의 열이 될 수 없다.
    point.series_resistance_ohm = _series_resistance(parameters)
    if parameters:
        try:
            point.total_resistance_ohm = total_resistance(_FitStub(
                circuit=fit.circuit,
                parameters=_stub_parameters(fit.circuit, parameters)))
        except (KeyError, TypeError, ValueError):
            # 총저항을 못 세는 회로가 있다 (전송선처럼).  모르면 비운다 (§0.4).
            point.total_resistance_ohm = None
    if parameters:
        stub = _FitStub(circuit=fit.circuit, parameters=[
            *_stub_parameters(fit.circuit, parameters)])
        thickness_cm, area = _geometry(session, record)
        point.labels = {m.parameter: m.label
                        for m in label_arcs(stub, record.kind, _cell_config(record),
                                            thickness_cm=thickness_cm, area_cm2=area)}
    return point


def _scan_out(session: Session, records: list[SpectrumRecord], *,
              with_points: bool) -> ScanOut:
    head = records[0]
    sample = session.get(Sample, head.sample_id) if head.sample_id else None
    points = [_scan_point(session, r) for r in records]
    # 스윕 전부가 같은 면적일 때만 넘긴다.  한 스캔은 한 파일이고 한 셀이라
    # 보통 같지만, 스윕 하나의 면적을 손으로 고쳤으면 다르다 — 그때 대표값
    # 하나로 전부를 나누면 그림에 섞인 수가 나오고, 섞였다는 표시는 어디에도
    # 안 남는다 (§0.4).  하나라도 비거나 어긋나면 `None` 이고, 화면은 Ω 로
    # 그리면서 왜인지를 적는다.
    areas = [_geometry(session, r)[1] for r in records]
    area = areas[0] if areas and all(
        one is not None and one == areas[0] for one in areas) else None
    parameters: list[str] = []
    for point in points:
        for name in point.values:
            if name not in parameters:
                parameters.append(name)
    return ScanOut(
        sha256=head.sha256,
        name=head.name or head.original_name,
        original_name=head.original_name,
        kind=head.kind,
        cell_config=head.cell_config,
        purpose=head.purpose,
        sample_id=head.sample_id,
        sample_name=sample.name if sample else None,
        sweeps=len(records),
        fitted=sum(1 for p in points if p.fit_id is not None),
        parameters=parameters,
        area_cm2_effective=area,
        points=points if with_points else [],
    )


def _lead_sweep(latest: SpectrumRecord,
                items: list[SpectrumRecord]) -> SpectrumRecord:
    """The row's representative spectrum -- **sweep #1** for a SOC scan.

    The list is sorted by measured time, so ``items[-1]`` is the *last* sweep.
    That is the right answer for "what was measured most recently" and the
    wrong one for "which one do I open": opening a scan lands you on sweep 11,
    the far end of the SOC axis, with ten siblings you cannot see.  Sweep 1 is
    where the conditions get filled in (and from there they spread to the rest
    -- see ``_spread_over_scan``), so it is the one the name should open.

    Only for scans.  A row of separate spectra of one cell keeps the newest.
    """
    if latest.sweep_count <= 1:
        return latest
    same_file = [one for one in items if one.sha256 == latest.sha256]
    return min(same_file, key=lambda one: one.sweep_index, default=latest)


def _auto_high_hz(record: SpectrumRecord) -> float | None:
    """추천 상한 — 유도성 점을 뺀 뒤 남는 가장 높은 주파수.

    **하한은 추천하지 않는다.**  저주파 끝의 어긋남은 회로가 그 구간을 설명
    하는지의 문제라 맞춰 본 뒤에야 잴 수 있고 (``edge_misfit``), 맞추기 전에
    그은 하한은 근거 없이 데이터를 버리는 것이다.  상한은 다르다: 실수축
    **위**에 있는 점(Z″ > 0)은 배선과 셀 홀더의 인덕턴스이지 셀이 아니고, 그
    판정은 부호 하나라 맞추기 전에도 정확하다.

    스윕마다 따로 잰다.  한 파일 안에서도 유도성 꼬리의 길이가 스윕마다
    다르고, 1번 스윕의 상한을 열한 개에 그대로 쓰면 어떤 스윕은 셀을 버리고
    어떤 스윕은 배선을 남긴다.
    """
    spectrum = _load_points(record)
    if spectrum is None:
        return None
    kept = spectrum.select(~inductive_mask(spectrum))
    return float(np.max(kept.frequency_hz)) if len(kept) else None


@router.post("/scans/{sha256}/fit")
def fit_scan(sha256: str,
             circuit: str | None = Query(None, description="비우면 이 종류의 기본 회로"),
             drop_inductive: bool = Query(
                 True, description="실수축 위의 고주파 꼬리를 뺀다 (화면의 그 체크박스)"),
             frequency_low_hz: float | None = Query(
                 None, gt=0, description="맞출 하한 — 비우면 끝까지"),
             frequency_high_hz: float | None = Query(
                 None, gt=0, description="맞출 상한 — 비우면 스윕마다 자동(유도성 위쪽 끝)"),
             auto_high: bool = Query(
                 True, description="상한을 안 줬을 때 스윕마다 자동으로 잡을까"),
             sync_conditions: bool = Query(
                 True, description="1번 스윕의 기하·조건을 나머지에도 먼저 맞춘다"),
             restarts: int | None = Query(None, ge=0, le=64),
             session: Session = Depends(get_session)):
    """Fit every sweep of one SOC scan with the same circuit.

    A scan is one file of one cell, so the circuit that fits sweep 1 is the
    circuit for all of them -- and fitting twenty one at a time, by hand, is
    the reason this screen exists at all.

    **The screen's settings come through.**  The first version took only the
    circuit and then quietly used the server's defaults: the "drop the
    inductive tail" checkbox and both frequency boxes, sitting right above the
    button, did nothing (Codex #4).  Someone who narrowed the window to 1–100 Hz
    and pressed this got a fit over the whole sweep, stored under the same
    name.  Every control is passed explicitly now.

    ``auto_high`` only fills in an upper cut **that was not given**: without it,
    each sweep would be trimmed to the same hard-coded number even though the
    inductive tail is a different length in each one (``_auto_high_hz``).  The
    lower end is never invented -- the low-frequency misfit is a question about
    whether the circuit explains that band, and it can only be measured after a
    fit (``edge_misfit``).

    Reported per sweep, success and failure both: one sweep that will not fit
    must not stop the other twenty, and a batch that only counted successes
    would read as a small batch instead of a half-failed one.
    """
    records = _scan_records(session, sha256)
    if not records:
        raise HTTPException(404, f"스캔 {sha256[:12]} 을 찾을 수 없습니다")

    # **먼저 조건을 맞춘다.**  1번 스윕에만 지름을 적어 둔 스캔이 흔하다 (전파가
    # 생기기 전에 올린 파일, 또는 셀에 붙이기 전에 적어 둔 것).  그대로 맞추면
    # 결과 열한 줄 중 하나만 Ω·cm² 로 그려지고, 그 차이는 표에서 줄표로만
    # 보인다.  맞추기 전에 한 번 고르는 편이 낫다.
    synced = 0
    if sync_conditions:
        lead = records[0]
        shared = {key: getattr(lead, key) for key in SCAN_SHARED_FIELDS}
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        for one in records[1:]:
            if all(getattr(one, key) == value for key, value in shared.items()):
                continue
            for key, value in shared.items():
                setattr(one, key, value)
            one.updated_at = now
            session.add(one)
            synced += 1
        if synced:
            session.commit()

    done, failed = [], []
    for record in records:
        # 사람이 적은 상한이 이긴다.  안 적었을 때만 스윕마다 자동으로 잡는다 —
        # 한 파일 안에서도 유도성 꼬리의 길이가 달라서, 하나의 수를 열한 개에
        # 그대로 쓰면 어떤 스윕은 셀을 버리고 어떤 스윕은 배선을 남긴다.
        high = frequency_high_hz
        if high is None and auto_high:
            high = _auto_high_hz(record)
        try:
            out = _run_fit(session, record.id, circuit=circuit,
                           drop_inductive=drop_inductive,
                           frequency_low_hz=frequency_low_hz,
                           frequency_high_hz=high,
                           restarts=restarts)
        except HTTPException as exc:
            failed.append({"spectrum_id": record.id, "detail": exc.detail})
            continue
        except Exception as exc:  # noqa: BLE001
            failed.append({"spectrum_id": record.id,
                           "detail": f"{type(exc).__name__}: {exc}"})
            continue
        done.append(out)
    return {"fitted": done, "failed": failed,
            "requested": len(records),
            # 몇 줄의 조건이 1번을 따라갔는지 — 화면이 적는다.  말없이 열 줄을
            # 고치면 다른 스윕을 연 사람이 "내가 안 적었는데" 를 만난다.
            "synced": synced,
            "converged": sum(1 for out in done if out.converged)}


def _scan_records(session: Session, sha256: str) -> list[SpectrumRecord]:
    records = session.exec(
        select(SpectrumRecord).where(SpectrumRecord.sha256 == sha256)).all()
    return sorted(records, key=lambda r: r.sweep_index)


@router.get("/scans", response_model=list[ScanOut])
def list_scans(session: Session = Depends(get_session),
               sample_id: int | None = Query(None)):
    """스윕이 여럿인 원본만 — SOC 스캔의 목록.

    ``sha256`` 으로 묶는다.  ADR 0022 이후 한 행은 ``(sha256, sweep_index)``
    이므로, 같은 sha 를 가진 행들이 곧 한 파일에서 나온 스윕들이다.
    """
    statement = select(SpectrumRecord)
    if sample_id is not None:
        statement = statement.where(SpectrumRecord.sample_id == sample_id)
    grouped: dict[str, list[SpectrumRecord]] = {}
    for record in session.exec(statement).all():
        grouped.setdefault(record.sha256, []).append(record)

    scans = [_scan_out(session, sorted(rows, key=lambda r: r.sweep_index),
                       with_points=False)
             for rows in grouped.values() if len(rows) >= MIN_SCAN_SWEEPS]
    return sorted(scans, key=lambda s: (s.sample_name or "", s.name))


@router.get("/scans/{sha256}", response_model=ScanOut)
def read_scan(sha256: str, session: Session = Depends(get_session)):
    """한 스캔의 모든 스윕과, 각 스윕에서 가장 잘 맞은 피팅의 값들."""
    records = _scan_records(session, sha256)
    if not records:
        raise HTTPException(404, f"스캔 {sha256[:12]} 을 찾을 수 없습니다")
    return _scan_out(session, records, with_points=True)


@router.delete("/scans/{sha256}", response_model=ScanDeleteOut)
def delete_scan(sha256: str, session: Session = Depends(get_session)):
    """한 파일에서 나온 스윕 **전부**를 기록에서 지운다.  원본은 남는다 (§0.2).

    스윕 하나씩 지우는 길(`DELETE /spectra/{id}`)이 따로 있는데도 이것이
    필요한 이유는 **세는 단위가 다르기** 때문이다.  올린 것은 파일 하나고,
    거기서 스윕 스물한 개가 나온다.  올린 것을 무르려면 스물한 번을 눌러야
    했고, 한 번이라도 빠뜨리면 스윕 한 개짜리 스캔이 목록에 남아 "이게 뭐지"
    가 된다 -- 되돌리기가 원래 동작보다 어려우면 사람은 되돌리지 않는다.

    맞춤도 함께 간다.  맞춤은 스펙트럼에 붙어 사는 값이라 스펙트럼이 없으면
    가리킬 곳이 없다.
    """
    records = _scan_records(session, sha256)
    if not records:
        raise HTTPException(404, f"스캔 {sha256[:12]} 을 찾을 수 없습니다")

    ids = [record.id for record in records if record.id is not None]
    fits = session.exec(
        select(SpectrumFit).where(col(SpectrumFit.spectrum_id).in_(ids))).all()
    for fit in fits:
        session.delete(fit)
    for record in records:
        if record.id is not None:
            storage.drop_spectrum_cache(record.id)
        session.delete(record)
    session.commit()
    return ScanDeleteOut(sweeps=len(records), fits=len(fits))


@router.put("/scans/{sha256}/soc", response_model=ScanSocOut)
def write_scan_soc(sha256: str, payload: ScanSocIn,
                   session: Session = Depends(get_session)):
    """이 스캔의 SOC 를 스윕 차례대로 적는다 (ADR 0038).

    계측기가 모르는 값이라 검증할 근거가 파일 안에 없다.  그래서 여기서 보는
    것은 둘뿐이다.

    **개수.**  스윕 수와 다르면 저장하지 않고 두 수를 함께 적어 돌려준다.
    앞에서부터 채우고 뒤를 비우는 것은 하지 않는다 — 어느 스윕이 빠진 것인지
    알 방법이 없고, 한 칸 밀린 SOC 축은 그림이 멀쩡해 보이므로 제일 나쁜
    실패다.

    **범위.**  0~100 밖은 거절한다.  `null` 은 "그 스윕은 모른다" 라서 통과한다
    — 적었던 것을 지우는 길이 있어야 한다 (§0.4).
    """
    records = _scan_records(session, sha256)
    if not records:
        raise HTTPException(404, f"스캔 {sha256[:12]} 을 찾을 수 없습니다")

    values = payload.soc_percent
    if len(values) != len(records):
        raise HTTPException(
            422,
            f"스윕이 {len(records)}개인데 {len(values)}개를 받았습니다 — "
            f"수가 같아야 어느 스윕의 SOC 인지 정해집니다")

    for index, value in enumerate(values, start=1):
        if value is None:
            continue
        if not math.isfinite(value) or not 0 <= value <= 100:
            raise HTTPException(
                422, f"{index}번째 값이 SOC 범위를 벗어납니다: {value}")

    filled = 0
    for record, value in zip(records, values, strict=True):
        record.soc_percent = value
        session.add(record)
        if value is not None:
            filled += 1
    session.commit()
    return ScanSocOut(sweeps=len(records), filled=filled,
                      cleared=len(records) - filled)


#: 대칭셀 파트가 스캔을 모으는 목적 이름.  **자유 입력이므로 고정 목록이
#: 아니다** — 이 문자열이 들어 있거나 셀 구성이 대칭셀이면 이 파트의 것으로
#: 본다.  넉넉하게 잡는 쪽이 맞다: 여기 안 보이는 파일은 사람이 찾을 자리가
#: 없고, 잘못 들어온 파일은 눈에 띄면 그만이다.
CONDUCTIVITY_PURPOSE = "이온전도도"


def _is_symmetric(record: SpectrumRecord) -> bool:
    return CONDUCTIVITY_PURPOSE in (record.purpose or "") or record.cell_config == SYMMETRIC


def _cell_config(record: SpectrumRecord) -> str:
    """셀 구성으로 **읽을** 것 — 적힌 것, 없으면 목적이 이온전도도 스윕인 전고체는
    대칭셀 (ADR 0047 결정 4).

    대칭셀 파트는 목적으로 이미 그렇게 본다 (`_is_symmetric`) — 스캔 칸의 Ea 가
    나오는데 스펙트럼 검수만 "셀 구성이 비어 있습니다 — 전도도도 안 나옵니다" 였다
    (실측 B18 아홉).  이름·σ·검수가 이것 하나를 쓴다.  **기록은 고치지 않는다**:
    사람이 적지 않은 구성을 지어내지 않고, 적으면 그것이 이긴다.  액체는 하지
    않는다 — 액체 대칭셀의 이름(필름·계면)은 전도도 셀의 아크가 아니다.
    """
    if record.cell_config:
        return record.cell_config
    if record.kind == SOLID and CONDUCTIVITY_PURPOSE in (record.purpose or ""):
        return SYMMETRIC
    return ""


@router.get("/sym/dashboard", response_model=SymDashboardOut)
def sym_dashboard(session: Session = Depends(get_session),
                  basis: str = Query("sigma")):
    """대칭셀 대시보드 — 전해질 한 파일이 한 줄, 활성화에너지까지.

    **한 번에 낸다.**  화면이 파일마다 `/conductivity` 를 부르면 스캔 스무 개에
    스무 번이고, 그동안 표는 부분적으로 채워지며 "아직 없음" 과 "정말 없음" 이
    구분되지 않는다.

    σ 는 **가장 높은 온도의 것**을 낸다.  슬라이드의 표에서 첫 줄에 오는 수이고,
    전해질끼리 견줄 때 제일 먼저 보는 값이라서다.  온도를 안 적었으면 `None`
    이다 — 스윕 차례의 첫 번째를 대신 쓰지 않는다 (그것은 가장 높은 온도라는
    보장이 없고, 보장 없는 수를 표의 그 칸에 놓으면 견줄 수 없는 것을 견주게
    된다).
    """
    if basis not in ACTIVATION_BASES:
        raise HTTPException(
            422, f"기준은 {' 또는 '.join(ACTIVATION_BASES)} 여야 합니다: {basis}")

    grouped: dict[str, list[SpectrumRecord]] = {}
    for record in session.exec(select(SpectrumRecord)).all():
        grouped.setdefault(record.sha256, []).append(record)

    rows: list[SymDashboardRow] = []
    others = 0
    for records in grouped.values():
        if len(records) < MIN_SCAN_SWEEPS:
            continue
        records = sorted(records, key=lambda one: one.sweep_index)
        head = records[0]
        if not _is_symmetric(head):
            others += 1
            continue
        rows.append(_sym_row(session, records, basis))

    rows.sort(key=lambda one: (one.uploaded_at is None, one.uploaded_at), reverse=True)
    return SymDashboardOut(rows=rows, other_scans=others)


def _sym_row(session: Session, records: list[SpectrumRecord],
             basis: str) -> SymDashboardRow:
    head = records[0]
    sample = session.get(Sample, head.sample_id) if head.sample_id else None
    group = session.get(ExperimentGroup, head.group_id) if head.group_id else None
    parent = (session.get(ExperimentGroup, group.parent_id)
              if group is not None and group.parent_id else None)

    temperatures: list[float | None] = []
    sigmas: list[float | None] = []
    resistances = 0
    thickness_mm = area_cm2 = None
    fitted = 0
    for record in records:
        thickness_cm, area = _geometry(session, record)
        millimetres = thickness_cm * 10.0 if thickness_cm else None
        if thickness_mm is None:
            thickness_mm = millimetres
        if area_cm2 is None:
            area_cm2 = area
        resistance, source = _sweep_resistance(record)
        if source == "typed":
            resistances += 1
        temperatures.append(record.temperature_c)
        sigmas.append(conductivity_ms_cm(resistance, thickness_mm=millimetres,
                                         area_cm2=area))
        if _best_fit(session, record.id or 0) is not None:
            fitted += 1

    written = [one for one in temperatures if one is not None]
    # 가장 높은 온도의 σ.  둘 다 있는 줄에서만 고른다 -- 온도만 있는 줄을
    # 골라 놓고 σ 가 없다고 적으면 그 칸은 아무것도 말하지 않는다.
    top = None
    pairs = [(t, s) for t, s in zip(temperatures, sigmas, strict=True)
             if t is not None and s is not None]
    if pairs:
        top = max(pairs, key=lambda pair: pair[0])[1]

    result = activation_energy(temperatures, sigmas, basis=basis)
    return SymDashboardRow(
        sha256=head.sha256,
        name=_scan_display_name(head),
        original_name=head.original_name,
        sample_id=head.sample_id,
        sample_name=sample.name if sample else "",
        group_id=head.group_id,
        group_name=group.name if group else "",
        group_parent_name=parent.name if parent else "",
        owner=head.created_by,
        purpose=head.purpose,
        cell_config=head.cell_config,
        sweeps=len(records),
        fitted=fitted,
        temperatures_written=len(written),
        temperature_high_c=max(written) if written else None,
        temperature_low_c=min(written) if written else None,
        resistances_written=resistances,
        thickness_mm=thickness_mm,
        area_cm2=area_cm2,
        sigma_top_ms_cm=top,
        activation_energy_ev=result.activation_energy_ev,
        activation_stderr_ev=result.stderr_ev,
        r_squared=result.fit.r_squared if result.fit else None,
        points_used=result.points_used,
        reason=result.reason,
        uploaded_at=head.uploaded_at,
    )


def _scan_display_name(record: SpectrumRecord) -> str:
    """스윕 번호를 뗀 이름.  목록의 한 줄이 파일이므로 `#1` 은 뜻이 없다."""
    name = record.name or record.original_name
    return re.sub(r"\s*#\d+$", "", name)


@router.put("/scans/{sha256}/temperature", response_model=ScanValuesOut)
def write_scan_temperature(sha256: str, payload: ScanTemperatureIn,
                           session: Session = Depends(get_session)):
    """이 스캔의 온도를 스윕 차례대로 적는다 (ADR 0039).

    SOC 와 같은 규칙이다 (`write_scan_soc` 를 보라): **개수가 스윕 수와 다르면
    아무것도 쓰지 않는다.**  앞에서부터 채우면 한 칸 밀린 온도축이 생기는데,
    Arrhenius 직선은 그래도 그럴듯하게 그려지고 활성화에너지만 조용히 틀린다.

    범위는 액체질소(-196 °C)부터 1000 °C 까지만 본다.  이 칸에 들어올 수 있는
    잘못은 대부분 단위 착각(켈빈을 그대로 적는 것)인데, 298 을 °C 로 읽으면
    1000 을 넘지 않아 이 문턱으로는 못 잡는다 -- 그래서 **화면이 되읽어 주는
    것**이 진짜 방어선이고, 여기 문턱은 오타를 막는 정도다.
    """
    records = _scan_records(session, sha256)
    if not records:
        raise HTTPException(404, f"스캔 {sha256[:12]} 을 찾을 수 없습니다")

    values = payload.temperature_c
    if len(values) != len(records):
        raise HTTPException(
            422,
            f"스윕이 {len(records)}개인데 {len(values)}개를 받았습니다 — "
            f"수가 같아야 어느 스윕의 온도인지 정해집니다")
    for index, value in enumerate(values, start=1):
        if value is None:
            continue
        if not math.isfinite(value) or not -273.15 < value <= 1000:
            raise HTTPException(
                422, f"{index}번째 값이 온도로 읽히지 않습니다: {value}")
    return _write_scan_column(session, records, "temperature_c", values)


@router.put("/scans/{sha256}/resistance", response_model=ScanValuesOut)
def write_scan_resistance(sha256: str, payload: ScanResistanceIn,
                          session: Session = Depends(get_session)):
    """스윕마다 눈으로 읽은 전해질 저항 (Ω).  적으면 맞춤보다 이것이 이긴다.

    0 이나 음수는 저항이 아니다.  `null` 로 비우면 맞춤의 총저항으로 돌아간다
    -- 손으로 적은 것을 무르는 길이 있어야 한다 (§0.4).
    """
    records = _scan_records(session, sha256)
    if not records:
        raise HTTPException(404, f"스캔 {sha256[:12]} 을 찾을 수 없습니다")

    values = payload.resistance_ohm
    if len(values) != len(records):
        raise HTTPException(
            422,
            f"스윕이 {len(records)}개인데 {len(values)}개를 받았습니다 — "
            f"수가 같아야 어느 스윕의 저항인지 정해집니다")
    for index, value in enumerate(values, start=1):
        if value is None:
            continue
        if not math.isfinite(value) or value <= 0:
            raise HTTPException(
                422, f"{index}번째 값이 저항이 아닙니다: {value}")
    return _write_scan_column(session, records, "resistance_ohm", values)


def _write_scan_column(session: Session, records: list[SpectrumRecord],
                       field: str, values: list[float | None]) -> ScanValuesOut:
    """검사를 마친 값들을 스윕 차례대로 쓴다.  거절은 여기 오기 전에 끝난다."""
    filled = 0
    for record, value in zip(records, values, strict=True):
        setattr(record, field, value)
        session.add(record)
        if value is not None:
            filled += 1
    session.commit()
    return ScanValuesOut(sweeps=len(records), filled=filled,
                         cleared=len(records) - filled)


@router.get("/scans/{sha256}/conductivity", response_model=ScanConductivityOut)
def scan_conductivity(sha256: str, basis: str = Query("sigma"),
                      session: Session = Depends(get_session)):
    """온도별 이온전도도 표와, 그 점들이 그리는 활성화에너지 (ADR 0039).

    **저항은 사람이 적은 것만 쓴다** (`_sweep_resistance`).  읽을 수 있는 두
    수 -- 실수축 교점(`crossing_ohm`)과 맞춤의 총저항(`fit_ohm`) -- 은 제안으로
    나란히 내보내고, 어느 것을 쓸지는 화면에서 사람이 누른다.  둘을 저절로
    쓰지 않는 이유는 `_sweep_resistance` 에 적혀 있다 (총저항이 4710배 크게
    나온 실측이 있다).

    두께·면적은 스윕 자신의 것을 쓰고, 비어 있으면 붙은 셀의 것을 쓴다
    (`_geometry` 의 규칙 그대로).  EC-Lab 이 `.mpt` 머리말에 적어 둔
    ``Electrode surface area`` 는 **쓰지 않는다**: 아무도 안 고친 기본값
    0.001 cm² 이고, 그 면적으로 계산된 전도도 열이 파일 안에 이미 들어 있다.
    """
    if basis not in ACTIVATION_BASES:
        raise HTTPException(
            422, f"기준은 {' 또는 '.join(ACTIVATION_BASES)} 여야 합니다: {basis}")
    records = _scan_records(session, sha256)
    if not records:
        raise HTTPException(404, f"스캔 {sha256[:12]} 을 찾을 수 없습니다")

    rows: list[ConductivityRowOut] = []
    fit_sigmas: list[float | None] = []
    for record in records:
        thickness_cm, area_cm2 = _geometry(session, record)
        thickness_mm = thickness_cm * 10.0 if thickness_cm else None
        resistance, source = _sweep_resistance(record)
        point = _scan_point(session, record)
        fit_ohm = point.total_resistance_ohm
        electrolyte = fit_electrolyte_ohm(session, record)
        fit_sigmas.append(conductivity_ms_cm(electrolyte, thickness_mm=thickness_mm,
                                             area_cm2=area_cm2))
        rows.append(ConductivityRowOut(
            spectrum_id=record.id or 0,
            sweep_index=record.sweep_index,
            name=record.name or record.original_name,
            temperature_c=record.temperature_c,
            thickness_mm=thickness_mm,
            area_cm2=area_cm2,
            resistance_ohm=resistance,
            resistance_source=source,
            crossing_ohm=_crossing_of(record),
            fit_ohm=fit_ohm if fit_ohm and fit_ohm > 0 else None,
            sigma_ms_cm=conductivity_ms_cm(resistance, thickness_mm=thickness_mm,
                                           area_cm2=area_cm2),
            fit_electrolyte_ohm=electrolyte,
        ))

    result = activation_energy([row.temperature_c for row in rows],
                               [row.sigma_ms_cm for row in rows], basis=basis)
    fitted = activation_energy([row.temperature_c for row in rows], fit_sigmas,
                               basis=basis)
    missing = [name for name, absent in (
        ("온도", all(row.temperature_c is None for row in rows)),
        ("두께", all(row.thickness_mm is None for row in rows)),
        ("면적", all(row.area_cm2 is None for row in rows)),
        ("저항", all(row.resistance_ohm is None for row in rows)),
    ) if absent]

    head = records[0]
    return ScanConductivityOut(
        sha256=sha256, name=head.name or head.original_name,
        sweeps=len(records), rows=rows, missing=missing,
        activation=_activation_out(result),
        fit_activation=_activation_out(fitted),
    )


def fit_electrolyte_ohm(session: Session, record: SpectrumRecord,
                        spectrum: Spectrum | None = None) -> float | None:
    """쓰는 맞춤이 말하는 전해질 저항 — σ 에 쓰는 것 (ADR 0039 보완 1).

    `ionic_conductivity` 의 ``total_ohm`` 이다: 막는 펠릿은 R0 (벌크가 R0 에
    숨었으면 R0 + 입계 크기 아크), 벌크 아크가 보이면 그 아크들.  전극 계면 크기
    아크는 뺀다 (ADR 0041·0047).  스펙트럼 화면의 σ 와 같은 길이다.

    맞춤이 없거나, 저항이 미결정이거나, 안 막는 셀이면 ``None`` — 모르는 수로
    Ea 를 내지 않는다 (§0.4).  사람이 적은 저항을 바꾸지 않는다: 옆에 적는 값이다.
    """
    fit = _best_fit(session, record.id or 0)
    if fit is None or record.kind != SOLID:
        return None
    if spectrum is None:
        try:
            spectrum = _load_points(record)
        except HTTPException:
            return None
    if spectrum is None:
        return None
    parameters = apply_exchangeable(
        fit.circuit, json.loads(fit.parameters_json) if fit.parameters_json else [])
    stub = _FitStub(circuit=fit.circuit,
                    parameters=_stub_parameters(fit.circuit, parameters))
    thickness_cm, area = _geometry(session, record)
    try:
        found = ionic_conductivity(
            stub, thickness_cm=thickness_cm, area_cm2=area, config=_cell_config(record),
            blocking=blocking_verdict(spectrum.frequency_hz, spectrum.z_re, spectrum.z_im))
    except (KeyError, TypeError, ValueError, CircuitError):
        return None
    value = found.get("total_ohm")
    return float(value) if value is not None and value > 0 else None


def _crossing_of(record: SpectrumRecord) -> float | None:
    """이 스윕의 실수축 교점 — **제안**이다 (`real_axis_crossing` 의 설명).

    점을 못 읽는 것은 여기서 화면을 멈출 이유가 아니다: 교점은 곁들임이고,
    없으면 칸이 비는 것으로 충분하다.
    """
    try:
        spectrum = _load_points(record)
    except HTTPException:
        return None
    return real_axis_crossing(spectrum.frequency_hz, spectrum.z_re, spectrum.z_im)


def _sweep_resistance(record: SpectrumRecord) -> tuple[float | None, str]:
    """이 스윕의 전해질 저항 — **사람이 적은 것만** (2026-09-16 고침).

    처음에는 적힌 값이 없으면 맞춤의 총저항으로 채웠다.  그것이 틀렸다.
    블로킹 대칭셀의 나이퀴스트는 반원이 아니라 올라가는 꼬리라, 회로에 그
    꼬리를 담을 요소가 없으면 맞춤은 `p(R1,CPE1)` 로 꼬리를 흉내낸다 -- 그때
    `R1` 은 아크가 아니라 꼬리의 높이이고, 총저항은 전해질 저항이 아니다.

    실측 `B12_activationE_C02.mpt` 를 `R0-p(R1,CPE1)` 로 맞추면 총저항이 온도
    아홉 점에서 **4710~8193배** 크게 나온다 (60 °C 에서 교점 4.82 Ω, 총저항
    22687 Ω).  그대로 σ 에 넣으면 19.3 mS/cm 가 0.0041 mS/cm 가 되는데, 표는
    아홉 줄이 다 채워진 채로 멀쩡해 보이고 `fitting` 이라고만 적혀 있었다.

    그래서 자동으로 채우지 않는다.  읽을 수 있는 두 수(실수축 교점과 맞춤의
    총저항)는 **제안으로 나란히** 내보내고, 어느 것을 쓸지는 사람이 누른다.
    """
    if record.resistance_ohm is not None and record.resistance_ohm > 0:
        return record.resistance_ohm, "typed"
    return None, ""


def _activation_out(result) -> ActivationEnergyOut:
    """`wrdkit` 의 결과를 화면이 쓰는 모양으로.

    직선을 그리는 두 열까지 함께 보낸다.  화면이 ln 과 1000/T 를 다시 계산하면
    계산이 두 군데가 되고, 두 군데가 있으면 언젠가 갈라진다.
    """
    fit = None
    inverse: list[float] = []
    logs: list[float] = []
    if result.fit is not None:
        source = result.fit
        fit = LinearFitOut(
            slope=source.slope, intercept=source.intercept,
            slope_stderr=source.slope_stderr,
            intercept_stderr=source.intercept_stderr,
            n_points=source.n_points, dof=source.dof, rss=source.rss,
            pearson_r=source.pearson_r, r_squared=source.r_squared,
            adj_r_squared=source.adj_r_squared,
            slope_t=source.slope_t, slope_p=source.slope_p,
            intercept_t=source.intercept_t, intercept_p=source.intercept_p,
            f_value=source.f_value, f_p=source.f_p)
        inverse = [float(x) for x in result.x]
        logs = [float(y) for y in result.y]
    return ActivationEnergyOut(
        activation_energy_ev=result.activation_energy_ev,
        stderr_ev=result.stderr_ev, basis=result.basis,
        points_used=result.points_used, reason=result.reason,
        warnings=list(result.warnings),
        fit=fit, inverse_temperature=inverse, log_sigma=logs)


@router.get("/scans/{sha256}/points", response_model=list[SpectrumPointsOut])
def scan_points(sha256: str, session: Session = Depends(get_session)):
    """한 스캔의 **모든** 스윕의 점 — 나이퀴스트를 한 화면에 겹치려고.

    `/points` 의 열두 개 상한을 여기서는 안 쓴다.  거기 상한이 있는 이유는
    사람이 아무 스펙트럼이나 골라 넣을 수 있어서인데, 여기서 돌아오는 것은
    **한 파일이 담고 있는 것 전부**다 — 사람이 고르는 것이 아니라 파일이
    정하는 수이고, 계측기가 한 파일에 넣는 스윕은 수십 개 규모다.

    스윕을 낱개로 열두 개씩 나눠 부르면 화면이 부분적으로 채워지며 축이 여러
    번 다시 잡히고, **그 사이 그림은 스캔의 일부만 보여 주면서 전부인 척
    한다** -- SOC 스캔을 겹쳐 보는 이유가 정확히 그 전체 모양이다.
    """
    records = _scan_records(session, sha256)
    if not records:
        raise HTTPException(404, f"스캔 {sha256[:12]} 을 찾을 수 없습니다")
    return [_points_out(record, _load_points(record)) for record in records]


# --------------------------------------------------------------------------
# writing
# --------------------------------------------------------------------------
def _parse_sweeps(content: bytes, filename: str):
    """Every impedance sweep in the upload, by content not by name (ADR 0022)."""
    if content[:22] == b"BIO-LOGIC MODULAR FILE":
        return read_mpr_sweeps(content), "mpr"
    text = content.decode("latin-1", errors="replace")
    if "Nb header lines" in text:
        return read_mpt_sweeps(text), "mpt"
    raise HTTPException(
        422,
        f"{filename!r} 은 BioLogic .mpr 도 EC-Lab .mpt 도 아닙니다 — "
        "EC-Lab 에서 저장한 원본이나 텍스트 내보내기를 올려 주세요")


def _normalised_stem(filename: str) -> str:
    """The experiment name a file belongs to: extension off, channel off.

    EC-Lab appends ``_C01`` to the data files of an experiment and not to its
    ``.mps`` -- `A_C01.mpr` pairs with `A.mps`.
    """
    stem = re.sub(r"\.[^.]+$", "", filename or "")
    return re.sub(r"_C\d+$", "", stem, flags=re.IGNORECASE)


def _check_settings_stem(data_name: str | None, settings_name: str | None) -> None:
    """Refuse a settings file that names a different experiment.

    The client pairs by name too, but it once had a "one of each -- just
    attach it" fallback that stored another experiment's amplitude and device
    as this measurement's conditions (review #13).  The server cannot know
    which pairing the client intended, but it can see the names disagree.
    """
    if not data_name or not settings_name:
        return
    data_stem = _normalised_stem(data_name)
    settings_stem = _normalised_stem(settings_name)
    if data_stem and settings_stem and data_stem != settings_stem:
        raise HTTPException(
            422,
            f"설정 파일 {settings_name!r} 은 {data_name!r} 의 짝이 아닙니다 — "
            f"실험 이름이 다릅니다 ({settings_stem!r} ≠ {data_stem!r})")


@router.post("/spectra/upload", response_model=SpectrumOut, status_code=201)
def upload_spectrum(
    file: UploadFile = File(...),
    settings_file: UploadFile | None = File(None),
    sample_id: int | None = Query(None),
    new_cell: str | None = Query(
        None, description="이 이름의 셀을 만들어 붙인다 — 파일을 받아들인 뒤에만"),
    group_id: int | None = Query(
        None, description="이 측정이 속한 그룹 — 셀에 안 붙이고 올려도 남는다"),
    kind: str = Query(LIQUID),
    cell_config: str = Query(""),
    at_cycle: int | None = Query(None, ge=0),
    purpose: str = Query("", description="무엇을 보려고 잰 측정인가 (자유 입력)"),
    fit: str = Query("none", pattern="^(auto|none)$",
                     description="올리면서 회로를 골라 맞출지 (auto) 말지 (none)"),
    session: Session = Depends(get_session),
    _queue: None = Depends(one_upload_at_a_time),
):
    """Store one ``.mpr`` or ``.mpt``, with its ``.mps`` when there is one.

    The same bytes twice is the same spectrum, as with cycling files: the same
    measurement reaches us from the instrument PC and from somebody's laptop.

    ``fit=auto`` 는 올리면서 프리셋을 전부 맞춰 보고 가장 잘 맞은 것을 남긴다
    (`_run_auto`).  올려 두고 나중에 맞추면 목록에 저항이 빈 줄로 쌓이고, 그
    줄은 "안 맞는 셀" 과 "아직 안 눌러 본 셀" 을 구분해 주지 않는다 —
    업로드 화면이 이것을 켜서 보낸다.

    **기본은 끔이다.**  전고체 프리셋 셋을 다 맞추는 데 스펙트럼 하나당
    20 초쯤 걸린다.  요청 하나가 그만큼 서 있는 것은 화면이 "올리는 중" 을
    띄워 놓고 기다릴 때나 괜찮고, 스크립트나 대량 적재에서는 그냥 느린
    업로드다.  비용을 내는 쪽이 켠다.

    켜도 **첫 스윕만** 맞춘다.  SOC 스캔 하나가 스윕 스물한 개인데 프리셋이
    셋이면 한 번 올리는 데 몇 분이 걸리고, 그동안 브라우저는 아무 말 없이
    기다린다.  나머지는 목록에서 골라 한 번에 맞춘다 (`POST /spectra/fit`).
    """
    _validate_kind(kind)
    _validate_config(cell_config)
    new_cell = checked_new_cell(session, new_cell, sample_id=sample_id, group_id=group_id)
    # **그룹은 셀이 없어도 남아야 한다** (ADR 0027: 측정은 제 조건을 갖는다).
    # 예전에는 업로드 화면의 그룹이 **새로 만드는 셀**에만 붙었다.  그래서
    # 셀을 안 만들고 파일만 올리면 -- SOC 스캔을 일단 올려 두는 흔한 순서다 --
    # ① 에서 고른 그룹이 아무 데도 안 가고 사라졌고, 목록에는 '그룹 없음' 으로
    # 떴다.  화면은 물어봤는데 답이 버려진 셈이다.
    if group_id is not None and session.get(ExperimentGroup, group_id) is None:
        raise HTTPException(404, f"group {group_id} not found")
    # PATCH 는 확인하는데 업로드는 안 하고 있었다.  없는 셀 번호로 올리면
    # 스펙트럼이 아무 데도 안 붙은 채 조용히 저장되고, 셀 화면에서는 영영
    # 안 보인다 -- 붙였다고 생각한 사람에게는 사라진 것과 같다.
    if sample_id is not None and session.get(Sample, sample_id) is None:
        raise HTTPException(404, f"sample {sample_id} not found")
    if file.size is not None and file.size > settings.max_upload_bytes:
        raise HTTPException(413, f"file is {file.size / 1e6:.0f} MB; the limit is "
                                 f"{settings.max_upload_bytes / 1e6:.0f} MB")
    # **일반 함수다** -- 스레드에서 돌아서, 자동 맞춤이 25 초를 쓰는 동안에도
    # 다른 화면은 답한다 (ADR 0048).  업로드끼리는 `one_upload_at_a_time` 이
    # 줄을 세운다.
    content = file.file.read()
    if not content:
        raise HTTPException(422, "uploaded file is empty")

    digest = hashlib.sha256(content).hexdigest()
    existing = session.exec(
        select(SpectrumRecord).where(SpectrumRecord.sha256 == digest)).first()
    if existing is not None:
        # Re-uploading known bytes is also the recovery path: the screen says
        # "올려 주세요" when the original or the cache is gone, and a dedup
        # that returns before storing anything made that advice a lie (#23).
        storage.store_bytes(content, storage.spectrum_upload_path(
            digest, existing.source_format))
        # 스윕마다 캐시가 따로다 — 스캔이면 사라진 것을 **전부** 되살린다.
        for twin in session.exec(select(SpectrumRecord).where(
                SpectrumRecord.sha256 == digest)).all():
            if storage.load_spectrum(twin.id, twin.sha256) is not None:
                continue
            # 못 읽으면 넘어간다 — 무엇이 틀렸는지는 읽는 길이 말한다.
            with contextlib.suppress(HTTPException, UnknownColumn, ValueError):
                storage.cache_spectrum(twin.id, _sweep_spectrum(twin, content),
                                       twin.sha256)
        # Blank fields the first upload did not carry may be filled by a
        # later one -- filled ones are never overwritten (§0.3 spirit).
        # ``kind`` stays as it is: its default is a real value, so a repeat
        # upload cannot tell "chose liquid" from "did not choose" (#22).
        changed = False
        # 셀이 이미 있는 스펙트럼이면 새 셀은 만들지 않는다 (ADR 0024 보완).
        cell_created = new_cell is not None and existing.sample_id is None
        if cell_created:
            sample_id = make_cell(session, new_cell, group_id)
        if sample_id is not None and existing.sample_id is None:
            existing.sample_id = sample_id
            changed = True
        if group_id is not None and existing.group_id is None:
            existing.group_id = group_id
            changed = True
        if cell_config and not existing.cell_config:
            existing.cell_config = cell_config
            changed = True
        if at_cycle is not None and existing.at_cycle is None:
            existing.at_cycle = at_cycle
            changed = True
        if purpose and not existing.purpose:
            existing.purpose = purpose
            changed = True
        if settings_file is not None and not existing.settings_json:
            _check_settings_stem(file.filename, settings_file.filename)
            raw = settings_file.file.read()
            if raw:
                existing.settings_sha256 = hashlib.sha256(raw).hexdigest()
                existing.settings_name = settings_file.filename or ""
                storage.store_bytes(raw, storage.spectrum_upload_path(
                    existing.settings_sha256, "mps"))
                changed = True
                try:
                    meta = read_mps_text(raw.decode("latin-1", errors="replace"))
                except ValueError:
                    meta = {}
                if meta:
                    existing.settings_json = json.dumps(meta, ensure_ascii=False)
                    if existing.amplitude_mv is None:
                        existing.amplitude_mv = _float(meta.get("amplitude_mv"))
                    if not existing.device:
                        existing.device = str(meta.get("Device", ""))
                    if not existing.technique:
                        existing.technique = str(meta.get("technique", ""))
        if changed:
            session.add(existing)
            session.commit()
            session.refresh(existing)
        return _out(session, existing, duplicate=True, cell_created=cell_created)

    try:
        sweeps, source_format = _parse_sweeps(content, file.filename or "upload")
    except UnknownColumn as exc:
        raise HTTPException(422, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, f"could not read {file.filename!r}: {exc}") from exc
    if not sweeps:
        raise HTTPException(422, f"{file.filename!r} 에 임피던스 스윕이 없습니다")

    meta: dict = {}
    settings_sha = ""
    settings_name = ""
    if settings_file is not None:
        _check_settings_stem(file.filename, settings_file.filename)
        raw = settings_file.file.read()
        if raw:
            # 원문 보존이 먼저다 (§0.2 정신, 리뷰 #21).  settings_json 은
            # 파서가 이해한 부분집합이고, 파서가 모르는 줄은 원문 바이트에서만
            # 되찾는다.
            settings_sha = hashlib.sha256(raw).hexdigest()
            settings_name = settings_file.filename or ""
            storage.store_bytes(raw, storage.spectrum_upload_path(settings_sha,
                                                                  "mps"))
            try:
                meta = read_mps_text(raw.decode("latin-1", errors="replace"))
            except ValueError:
                meta = {}

    storage.store_bytes(content,
                        storage.spectrum_upload_path(digest, source_format))

    stem = (file.filename or "spectrum").rsplit(".", 1)[0]
    # 파일이 스스로 말하는 것은 묻지 않는다 (§0.3).  스윕이 여럿이고 용량이
    # 스윕마다 다르면 그것이 SOC 스캔이라는 뜻이다.
    measured_purpose = purpose
    if not measured_purpose and len(sweeps) > 1:
        # 용량이 먼저다.  용량 컬럼이 없는 내보내기도 있어서, 그때는 전위가
        # SOC 의 대리값이다 -- 같은 SOC 를 온도만 바꿔 잰 파일은 둘 다
        # 안 움직이므로 목적을 지어내지 않는다 (§0.4).
        for values, floor in ((
                [sw.capacity_mah for sw in sweeps if sw.capacity_mah is not None], 1e-6),
                ([sw.potential_v for sw in sweeps if sw.potential_v is not None], 0.01)):
            if len(values) > 1 and max(values) - min(values) > floor:
                measured_purpose = "SOC별"
                break

    if new_cell is not None:
        sample_id = make_cell(session, new_cell, group_id)
    created: list[SpectrumRecord] = []
    for sweep in sweeps:
        spectrum = sweep.spectrum
        record = SpectrumRecord(
            sample_id=sample_id,
            group_id=group_id,
            # 스윕이 여럿이면 이름으로 구별돼야 한다 -- 같은 파일에서 나온
            # 21개가 전부 같은 이름이면 목록에서 고를 수가 없다.
            name=stem if len(sweeps) == 1 else f"{stem} #{sweep.index}",
            kind=kind,
            cell_config=cell_config,
            at_cycle=at_cycle,
            purpose=measured_purpose,
            sweep_index=sweep.index,
            sweep_count=len(sweeps),
            potential_v=sweep.potential_v,
            capacity_mah=sweep.capacity_mah,
            original_name=file.filename or "",
            sha256=digest,
            size_bytes=len(content),
            source_format=source_format,
            n_points=len(spectrum),
            frequency_start_hz=float(np.max(spectrum.frequency_hz)),
            frequency_end_hz=float(np.min(spectrum.frequency_hz)),
            amplitude_mv=_float(meta.get("amplitude_mv")),
            device=str(meta.get("Device", "")),
            technique=str(meta.get("technique", spectrum.metadata.get("technique", ""))),
            settings_json=json.dumps(meta, ensure_ascii=False) if meta else "",
            settings_sha256=settings_sha,
            settings_name=settings_name,
        )
        session.add(record)
        created.append(record)
    session.commit()
    for record, sweep in zip(created, sweeps, strict=True):
        session.refresh(record)
        storage.cache_spectrum(record.id, sweep.spectrum, record.sha256)

    if fit == AUTO and created:
        # 맞추기가 실패해도 업로드는 성공이다.  파일은 이미 저장됐고 (§0.2),
        # 여기서 500 을 내면 사람은 "안 올라갔다" 로 읽고 같은 파일을 다시
        # 던진다 -- 그리고 다시 같은 자리에서 실패한다.
        try:
            _run_auto(session, created[0], sweeps[0].spectrum,
                      drop_inductive=True, frequency_low_hz=None,
                      frequency_high_hz=None, restarts=None)
        except HTTPException:
            raise
        except Exception:                            # pragma: no cover
            session.rollback()
        session.refresh(created[0])
    return _out(session, created[0], cell_created=new_cell is not None)


def _float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


@router.patch("/spectra/{spectrum_id}", response_model=SpectrumOut)
def update_spectrum(spectrum_id: int, payload: SpectrumUpdate,
                    session: Session = Depends(get_session)):
    record = _get(session, spectrum_id)
    values = payload.model_dump(exclude_unset=True, exclude={"clear"})
    if "kind" in values:
        _validate_kind(values["kind"])
    if "cell_config" in values:
        values["cell_config"] = _validate_config(values["cell_config"] or "")
    if "name" in values:
        name = (values["name"] or "").strip()
        if not name:
            raise HTTPException(422, "spectrum name cannot be empty")
        values["name"] = name
    if (values.get("sample_id") is not None
            and session.get(Sample, values["sample_id"]) is None):
        raise HTTPException(404, f"sample {values['sample_id']} not found")
    # 없는 그룹에 붙이면 목록에서 사라진 것처럼 보인다: 어느 그룹 필터에도
    # 안 걸리고, 화면은 지워진 그룹 이름을 못 찾아 빈칸을 그린다.
    if (values.get("group_id") is not None
            and session.get(ExperimentGroup, values["group_id"]) is None):
        raise HTTPException(404, f"group {values['group_id']} not found")
    for key, value in values.items():
        setattr(record, key, value)
    for field in payload.clear:
        # 사람이 넣은 것만 비울 수 있다.  hasattr 전체를 열어 두면 주파수
        # 범위·측정 시각 같은 **계측기가 준** 값까지 지워지는데(리뷰 #24),
        # 그것은 파일에서 온 사실이라 지우면 재업로드 dedup 로도 안 돌아온다.
        if field not in CLEARABLE_SPECTRUM_FIELDS:
            raise HTTPException(
                422, f"{field!r} 은 비울 수 없습니다 — 계측기 파일에서 온 "
                     f"값입니다 (비울 수 있는 것: "
                     f"{', '.join(sorted(CLEARABLE_SPECTRUM_FIELDS))})")
        setattr(record, field, None)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    record.updated_at = now
    session.add(record)
    siblings = _spread_over_scan(session, record, values, payload.clear, now)
    session.commit()
    session.refresh(record)
    return _out(session, record, spread_to=siblings)


#: 한 스캔의 스윕 전부가 나눠 갖는 칸들 — 스윕 하나를 고치면 나머지도 따라간다.
#:
#: **왜 나눠 갖는가.**  SOC 스캔 하나는 파일 하나이고 셀 하나다.  지름 14 mm 를
#: 1번 스윕에만 적어 넣으면 2~11번은 면적을 모르는 채로 남고, 화면은 그 열한
#: 줄을 서로 다른 단위(Ω / Ω·cm²)로 그린다 — 같은 파일인데.  스윕마다 손으로
#: 열한 번 적는 것이 유일한 대안이었다.
#:
#: **왜 전부는 아닌가.**  `name` 은 스윕마다 `#3` 이 붙어 있어 그것이 곧
#: 구별이다.  `at_cycle` 은 스캔이 사이클 하나에서 나오므로 같아도 되지만,
#: 스윕을 골라 다른 사이클에 붙이는 일이 실제로 있어 남겨 둔다.
#:
#: **`temperature_c` 는 2026-09-16 에 빠졌다** (ADR 0039).  ADR 0027 이 이 칸을
#: 만들 때 스캔은 한 온도에서 찍는 것이었고, 그래서 나눠 갖는 것이 편의였다.
#: 이온전도도 스윕은 정반대다 — **스윕마다 온도가 다른 것이 그 측정의 전부**다.
#: 나눠 가진 채로 두면 스윕 하나의 조건을 고치는 PATCH 한 번이 아홉 개의 온도를
#: 모두 같은 값으로 덮고, 화면은 그 뒤에도 Arrhenius 직선을 그린다 (점 아홉 개가
#: 한 자리에 겹쳐서 — 기울기가 없어 "온도가 모두 같다" 로 떨어진다).  여러 줄을
#: 한 번에 적는 편의는 `PUT /scans/{sha}/temperature` 가 대신한다.
SCAN_SHARED_FIELDS = {
    # 기하 — 이것을 고치면 모든 스윕의 Ω·cm² 가 함께 바뀐다.
    "thickness_um", "area_cm2", "diameter_mm",
    # 측정 자신의 조건 (ADR 0027) 과 붙은 셀.
    "sample_id", "group_id", "test_date", "cathode_type", "process",
    "kind", "cell_config", "purpose",
}


def _spread_over_scan(session: Session, record: SpectrumRecord,
                      values: dict, cleared: list[str], now) -> int:
    """Copy the shared fields onto the other sweeps of the same file.

    Returns how many other rows changed, so the screen can say it.  Silence
    here would be the worst of both: eleven rows quietly rewritten, and no way
    to tell from the screen that they were.
    """
    touched = ({key for key in values if key in SCAN_SHARED_FIELDS}
               | {key for key in cleared if key in SCAN_SHARED_FIELDS})
    if not touched:
        return 0
    others = [one for one in _scan_records(session, record.sha256)
              if one.id != record.id]
    for one in others:
        for key in touched:
            setattr(one, key, getattr(record, key))
        one.updated_at = now
        session.add(one)
    return len(others)


#: PATCH ``clear`` 가 비울 수 있는 필드 — 전부 사람이 입력하는 것들이다.
CLEARABLE_SPECTRUM_FIELDS = {"sample_id", "at_cycle", "thickness_um",
                             "area_cm2", "diameter_mm", "measured_at",
                             # 측정 자신의 조건 (ADR 0027).  비우면 붙은 셀의
                             # 값이 도로 비쳐 보인다 -- 그것이 이 칸의 뜻이다.
                             "group_id", "temperature_c"}


@router.delete("/spectra/{spectrum_id}", status_code=204)
def delete_spectrum(spectrum_id: int, session: Session = Depends(get_session)):
    """Forget the record and its parsed points.  The original file stays (§0.2)."""
    record = _get(session, spectrum_id)
    for fit in session.exec(
            select(SpectrumFit).where(SpectrumFit.spectrum_id == spectrum_id)).all():
        session.delete(fit)
    storage.drop_spectrum_cache(spectrum_id)
    session.delete(record)
    session.commit()


# --------------------------------------------------------------------------
# fitting
# --------------------------------------------------------------------------
def _fitted_band(spectrum: Spectrum, fit: SpectrumFit) -> Spectrum:
    """The points the fit actually used, as best the stored row can say.

    ``frequency_low_hz``/``frequency_high_hz`` are written from the fitter's
    own working set, so they already carry both the frequency window and the
    inductive drop -- the inductive points sit above the real axis at the top
    of the sweep, so cutting at the highest *used* frequency removes them.

    Interior points the inductive mask happened to catch (a noisy one crossing
    the axis mid-curve) come back into the drawn curve.  That is harmless: one
    extra frequency inside the fitted band is interpolation between points the
    fit did use, not the extrapolation this function exists to stop.

    Older rows without the two columns fall back to the whole spectrum, which
    is what they got before.
    """
    low, high = fit.frequency_low_hz, fit.frequency_high_hz
    if low is None or high is None:
        return spectrum
    mask = (spectrum.frequency_hz >= low) & (spectrum.frequency_hz <= high)
    kept = spectrum.select(mask)
    # 창이 어긋나 아무것도 안 남으면 옛 동작으로 돌아간다 -- 빈 곡선은 화면에서
    # "회로를 못 읽었다" 와 구분되지 않는다.
    return kept if len(kept) >= 2 else spectrum


def _fit_out(session: Session, record: SpectrumRecord,
             fit: SpectrumFit) -> SpectrumFitOut:
    """A stored fit, with the labels and conductivities derived now.

    The numbers are frozen at fit time; the **names** are not.  Deriving them
    on read means a better label scheme reaches old fits, and -- more to the
    point -- a spectrum whose kind was corrected from liquid to solid shows the
    right names without refitting.  ``fit.kind`` is what the fit was reported
    under; the record's current kind is what the screen asks about, so both are
    sent and the screen can say when they disagree.
    """
    parameters = apply_exchangeable(
        fit.circuit, json.loads(fit.parameters_json) if fit.parameters_json else [])
    thickness_cm, area = _geometry(session, record)
    fitted_frequency: list[float] | None = None
    fitted_re: list[float] | None = None
    fitted_im: list[float] | None = None
    fitted_note = ""
    suggested_low: float | None = None
    suggested_low_drops = 0
    suggested_high: float | None = None
    if parameters:
        # The curve the parameters mean, evaluated by the same AST that fitted
        # them.  The screen used to rebuild it from the parameter names and
        # silently drew a different curve for any circuit with L, Ws, Wo or
        # nesting (review #6); now the server is the only evaluator.
        try:
            model = parse_circuit(fit.circuit)
            spectrum = storage.load_spectrum(record.id, record.sha256)
            if spectrum is not None:
                # By name, not position: the stored list is re-ordered so the
                # high-frequency arc comes first, which is not always the
                # circuit's own parameter order.
                by_name = {p["name"]: float(p["value"]) for p in parameters}
                values = np.array([by_name[name]
                                   for name in model.parameter_names])
                # **맞추는 데 쓴 구간에서만** 그린다.  창을 좁혀 맞췄으면 그
                # 밖은 외삽이고, 모델은 거기서 무엇이든 할 수 있다 — 실측
                # 전고체 풀셀에서 저주파 일곱 점을 빼고 맞췄더니 그 일곱 점
                # 위의 곡선이 되돌아 나와 갈고리를 그렸다.  아무 점도 없는
                # 곳의 그림인데 화면에서는 맞춤이 터진 것으로 읽힌다.
                used = _fitted_band(spectrum, fit)
                z = model.impedance(values, used.frequency_hz)
                fitted_frequency = [float(v) for v in used.frequency_hz]
                fitted_re = [float(v) for v in z.real]
                fitted_im = [float(v) for v in z.imag]

                # 추천 하한·상한.  읽을 때 다시 재므로 옛 피팅에도 붙는다.
                edge = edge_misfit(used.frequency_hz, used.z, z,
                                   len(model.parameter_names))
                if edge is not None:
                    suggested_low = edge.threshold_hz
                    suggested_low_drops = edge.count
                kept = spectrum.select(~inductive_mask(spectrum))
                if len(kept):
                    suggested_high = float(np.max(kept.frequency_hz))
            else:
                fitted_note = "파싱 결과가 없어 곡선을 계산하지 못했습니다"
        except (CircuitError, KeyError) as exc:
            fitted_note = f"회로를 읽지 못해 곡선이 없습니다: {exc}"
    arcs: list[dict] = []
    conductivity: dict = {}
    blocking: dict | None = None
    if parameters:
        stub = _FitStub(circuit=fit.circuit, parameters=[
            *_stub_parameters(fit.circuit, parameters)])
        # 두께·면적이 있으면 이름이 커패시턴스를 따른다 (ADR 0047) — 검수와 같은 이름.
        for meaning in label_arcs(stub, record.kind, _cell_config(record),
                                  thickness_cm=thickness_cm, area_cm2=area):
            arcs.append({"parameter": meaning.parameter, "label": meaning.label,
                         "note": meaning.note, "value_ohm": meaning.value_ohm,
                         "determined": meaning.determined})
        if record.kind == SOLID:
            # 셀 구성만으로는 막는지 모른다 — 스펙트럼의 저주파 끝에 묻는다.
            # 점을 못 읽으면 `None` 이고, 그때는 예전처럼 셀 구성만 본다.
            points = storage.load_spectrum(record.id, record.sha256)
            if points is not None:
                blocking = blocking_verdict(points.frequency_hz, points.z_re,
                                            points.z_im)
            conductivity = ionic_conductivity(stub, thickness_cm=thickness_cm,
                                              area_cm2=area,
                                              config=_cell_config(record),
                                              blocking=blocking)
        total = total_resistance(stub)
        if total is not None:
            conductivity.setdefault("total_ohm", total)
    in_use = _best_fit(session, fit.spectrum_id)
    return SpectrumFitOut(
        **fit.model_dump(exclude={"parameters_json"}),
        in_use=in_use is not None and in_use.id == fit.id,
        parameters=parameters,
        arcs=arcs,
        conductivity=conductivity,
        blocking=blocking or {},
        kind_now=record.kind,
        fitted_frequency_hz=fitted_frequency,
        fitted_z_re=fitted_re,
        fitted_z_im=fitted_im,
        fitted_note=fitted_note,
        suggested_low_hz=suggested_low,
        suggested_low_drops=suggested_low_drops,
        suggested_high_hz=suggested_high,
    )


class _ParameterStub:
    """Enough of ``wrdkit.eis.Parameter`` for the labelling helpers.

    Rebuilding the real dataclass would mean re-deriving ``determined`` from a
    stored stderr, and the two definitions would drift.  The stored flag is the
    one the fit reported; that is the one to show.
    """

    def __init__(self, name: str, value: float, unit: str = "",
                 stderr: float | None = None, determined: bool = False,
                 status: str = "", reason: str = "", spread: float | None = None,
                 alias_of: str = "", **_ignored) -> None:
        self.name = name
        self.value = value
        self.unit = unit
        self.stderr = stderr
        self.determined = determined
        #: 저장된 진단.  옛 행에는 없다 — 그때는 빈 문자열이고, 화면이
        #: "왜 미결정인지 기록이 없다" 로 읽는다.
        self.status = status
        self.reason = reason
        self.spread = spread
        self.alias_of = alias_of


def _stub_parameters(circuit: str, parameters: list[dict]) -> list[_ParameterStub]:
    """저장된 JSON 을 읽으면서 **회로가 아는 축퇴를 소급 적용**한다.

    `alias_of` 는 새로 맞출 때만 붙는다.  그래서 이번 수정 전에 맞춘 TL/TLR
    행은 화면·내보내기에서 계속 "이온 레일 / 전자 레일 측정값" 으로 남았고,
    같은 셀을 다시 맞춘 것만 미결정이 됐다 — 같은 식의 구조적 사실이 DB 안에서
    작성 시점에 따라 달라졌다 (Codex 판정 리뷰 #3).

    **이것만 소급한다.**  통계 문턱을 옛 행에 다시 씌우는 것은 그때의 진단이
    없어서 못 하지만, 맞바꿔도 같은 곡선이라는 것은 **식의 성질**이라 데이터가
    필요 없다.  옛 행이든 새 행이든 참이다.
    """
    return [_ParameterStub(**one) for one in apply_exchangeable(circuit, parameters)]


def apply_exchangeable(circuit: str, parameters: list[dict]) -> list[dict]:
    """저장된 파라미터 dict 에 **지금 규칙**을 씌운다 — 응답에 실리는 것에도.

    셋을 한다.

    1. **옛 행을 강등한다.**  `policy` 열쇠가 없는 행은 이 규칙이 생기기 전에
       저장된 것이다.  그 `determined: true` 가 흩어짐을 통과해서 참인지,
       검사를 아예 못 해서 참인지 JSON 으로는 구별할 수 없다 — 그래서 측정값
       으로 쓰지 않고 `legacy_unknown` 으로 낸다 (Codex 판정 리뷰 #6).
       값은 그대로 보인다; 총저항·전도도·추세로만 안 간다.
       **다시 맞추면 사라지는 표시다** (`POST /api/eis/refit`).
    2. **회로가 아는 축퇴를 씌운다.**  통계 문턱과 달리 이것은 식의 성질이라
       옛 행에도 소급할 수 있다 (Codex 판정 리뷰 #3).
    3. **지수의 흩어짐을 차이로 다시 본다** (ADR 0045 보완 9).  v1 행은 비와 값만
       남겼지만, 값이 두 끝 사이에 있으니 차이의 범위가 나온다 — 그것으로 판정할
       수 있는 만큼 씌운다 (`seed_spread_exceeded`).  행을 고치지 않고 읽을 때마다
       씌운다.  `bml reparse` 는 옛 맞춤을 지워 `bml refit --undo` 의 길을 없앤다.

    스텁에만 씌우면 아크 이름과 전도도만 고쳐지고, 화면이 실제로 그리는
    `parameters` 목록에는 옛 `determined: true` 가 그대로 남는다.  같은 응답
    안에서 두 자리가 서로 다른 말을 하게 된다.
    """
    parameters = [
        _exponent_spread(one) if one.get("policy") else {
            **one, "determined": False, "status": "legacy_unknown",
            "reason": "legacy_no_diagnostics",
        }
        for one in parameters
    ]
    try:
        pairs = parse_circuit(circuit).exchangeable_pairs
    except Exception:  # noqa: BLE001 — 못 읽는 회로는 그냥 손대지 않는다
        return parameters
    if not pairs:
        return parameters
    out = [dict(one) for one in parameters]
    by_name = {one.get("name"): one for one in out}
    for left, right in pairs:
        for a, b in ((left, right), (right, left)):
            one = by_name.get(a)
            if one is None:
                continue
            one["alias_of"] = b
            one["determined"] = False
            one["status"] = "undetermined"
            one["reason"] = "structural_alias"
    return out


def _exponent_spread(one: dict) -> dict:
    """정해짐인 지수 행이 차이 규칙(보완 9)으로는 미결정이면 그렇게 낸다."""
    if one.get("status") != "determined" or not is_exponent(str(one.get("name", ""))):
        return one
    try:
        exceeded = seed_spread_exceeded(
            str(one["name"]), spread=_float_or_none(one.get("spread")),
            value=_float_or_none(one.get("value")),
            low=_float_or_none(one.get("spread_low")),
            high=_float_or_none(one.get("spread_high")))
    except (TypeError, ValueError):
        return one
    if not exceeded:
        return one
    return {**one, "determined": False, "status": "undetermined", "reason": "seed_spread"}


def _float_or_none(value) -> float | None:
    return float(value) if isinstance(value, (int, float)) else None


class _FitStub:
    def __init__(self, circuit: str, parameters: list) -> None:
        self.circuit = circuit
        self.parameters = parameters


@router.post("/spectra/{spectrum_id}/fit", response_model=SpectrumFitOut,
             status_code=201)
def fit_spectrum(spectrum_id: int,
                 circuit: str = Query(None, description="비우면 그 종류의 기본 회로"),
                 drop_inductive: bool = Query(True),
                 frequency_low_hz: float | None = Query(None),
                 frequency_high_hz: float | None = Query(None),
                 restarts: int | None = Query(
                     None, ge=0, le=64,
                     description="비우면 회로에 맞춰 정한다 (확산이 있으면 더 많이)"),
                 session: Session = Depends(get_session)):
    """Fit one circuit to one spectrum and keep the result."""
    return _run_fit(session, spectrum_id, circuit=circuit,
                    drop_inductive=drop_inductive,
                    frequency_low_hz=frequency_low_hz,
                    frequency_high_hz=frequency_high_hz, restarts=restarts)


def _run_fit(session: Session, spectrum_id: int, *, circuit: str | None,
             drop_inductive: bool = True, frequency_low_hz: float | None = None,
             frequency_high_hz: float | None = None,
             restarts: int | None = None) -> SpectrumFitOut:
    """The work behind both fit endpoints.

    A plain function rather than one route calling the other: FastAPI fills a
    route's defaults from its ``Query`` objects only when the request goes
    through the router, so calling it directly hands the *Query objects
    themselves* to the fitter -- which fails somewhere far away, in the
    comparison of two frequencies.

    Failure is stored too.  A spectrum that will not fit is a finding about the
    cell or the circuit, and hiding it means the next person tries the same
    thing and waits for the same answer.
    """
    record = _get(session, spectrum_id)
    spectrum = _load_points(record)

    if (circuit or "").strip().lower() == AUTO:
        return _run_auto(session, record, spectrum,
                         drop_inductive=drop_inductive,
                         frequency_low_hz=frequency_low_hz,
                         frequency_high_hz=frequency_high_hz,
                         restarts=restarts)

    text = circuit or presets_for(record.kind, _cell_config(record))[0]["circuit"]
    window = None
    if frequency_low_hz is not None or frequency_high_hz is not None:
        window = (frequency_low_hz or 0.0,
                  frequency_high_hz or float(np.max(spectrum.frequency_hz)))

    fit = _fit_row(record, spectrum, text, drop_inductive=drop_inductive,
                   window=window, restarts=restarts)
    session.add(fit)
    record.last_circuit = fit.circuit
    session.add(record)
    session.commit()
    session.refresh(fit)
    return _fit_out(session, record, fit)


def _fit_row(record: SpectrumRecord, spectrum, circuit: str, *, drop_inductive: bool,
             window: tuple[float, float] | None, restarts: int | None = None,
             start_from: dict[str, float] | None = None) -> SpectrumFit:
    """Fit and build the row -- **not added to the session**.

    `bml refit` audits a fit before deciding to keep it (ADR 0045), so the
    fitting and the saving are two steps.  ``start_from`` is the old fit's
    values moved onto this circuit (``wrdkit.eis.refit.seed_values``).
    """
    try:
        from wrdkit.eis import fit_circuit
        from wrdkit.eis.circuit import CircuitError
    except ImportError as exc:                       # pragma: no cover
        raise HTTPException(503, str(exc)) from exc

    try:
        result = fit_circuit(spectrum, circuit, drop_inductive=drop_inductive,
                             frequency_range=window, restarts=restarts,
                             start_from=start_from)
    except CircuitError as exc:
        raise HTTPException(422, f"회로를 읽지 못했습니다: {exc}") from exc

    used = result.frequency_hz
    return SpectrumFit(
        spectrum_id=record.id or 0,
        circuit=result.circuit,
        kind=record.kind,
        converged=result.converged,
        chi_squared=None if not np.isfinite(result.chi_squared)
        else float(result.chi_squared),
        reason=result.reason,
        # **판정의 근거를 함께 남긴다.**  전에는 `determined` 불리언 하나만
        # 저장해서, 그 참이 흩어짐을 통과한 것인지 검사를 아예 못 한 것인지
        # 나중에 알 방법이 없었다 (Codex 판정 리뷰 #6).
        parameters_json=json.dumps([
            {"name": p.name, "value": p.value, "unit": p.unit,
             "stderr": p.stderr, "determined": p.determined,
             "relative_error": p.relative_error,
             "status": p.status, "reason": p.reason,
             "spread": p.spread, "spread_low": p.spread_low,
             "spread_high": p.spread_high, "alias_of": p.alias_of,
             "policy": DETERMINATION_POLICY}
            for p in result.parameters], ensure_ascii=False),
        dropped_inductive=result.dropped_inductive,
        dropped_out_of_range=result.dropped_out_of_range,
        frequency_low_hz=float(np.min(used)) if len(used) else None,
        frequency_high_hz=float(np.max(used)) if len(used) else None,
        starts=result.starts,
        starts_converged=result.starts_converged,
    )


def _run_auto(session: Session, record: SpectrumRecord, spectrum, *,
              drop_inductive: bool, frequency_low_hz: float | None,
              frequency_high_hz: float | None,
              restarts: int | None) -> SpectrumFitOut:
    """Fit every preset for this measurement and return the best by chi-square.

    All of them are stored, the failures included.  Two reasons: the screen's
    "best fit" already means *lowest chi-square among the converged* so the
    stored set is what it reads, and a circuit that will not fit this cell is
    a finding -- discarding it means the next person tries it again and waits
    for the same answer.

    Best is the lowest chi-square among the fits that converged.  When none
    converge the first one is returned, so the reply still says why.
    """
    outs: list[SpectrumFitOut] = []
    for preset in presets_for(record.kind, _cell_config(record)):
        outs.append(_run_fit(session, record.id or 0, circuit=preset["circuit"],
                             drop_inductive=drop_inductive,
                             frequency_low_hz=frequency_low_hz,
                             frequency_high_hz=frequency_high_hz,
                             restarts=restarts))
    converged = [out for out in outs
                 if out.converged and out.chi_squared is not None]
    if not converged:
        return outs[0]
    return min(converged, key=lambda out: out.chi_squared)


@router.post("/refit", response_model=RefitAllOut)
def refit_all(session: Session = Depends(get_session)):
    """저장된 맞춤을 **전부 다시** 한다 — 판정 규칙이 바뀌었을 때 쓰는 것.

    충방전의 `POST /api/runs/reparse` 와 같은 자리다.  다른 점은 다시 읽는
    것이 원본 바이트가 아니라 **맞춤**이라는 것이다: 파싱은 결정적이지만 맞춤은
    시작점을 흩어 가장 좋은 것을 고르므로, 규칙이 바뀌면 그 규칙으로 다시
    맞춰야 값과 판정이 짝이 맞는다.

    **왜 필요한가.**  `parameters_json` 은 판정의 근거(`status`·`reason`·
    `spread`·정책 이름)를 이제야 담기 시작했다.  그 전 행에는 `determined`
    불리언 하나뿐이라, 그 참이 흩어짐을 통과해서 참인지 검사를 아예 못 해서
    참인지 알 수가 없다 — 그래서 읽을 때 `legacy_unknown` 으로 강등한다
    (`apply_exchangeable`).  강등만 하고 끝내면 올려 둔 셀의 전도도·추세가
    통째로 비므로, **되돌리는 길**이 같이 있어야 한다.  이것이 그 길이다.

    회로와 주파수창은 **그 스펙트럼의 쓰는 맞춤**(`_best_fit`)의 것을 쓴다.
    사람이 골라 둔 것을 여기서 바꾸지 않는다 — 고른 표시(``chosen_at``)도 새
    맞춤으로 옮긴다 (ADR 0045).

    한 스펙트럼이 실패해도 멈추지 않는다 (`/runs/reparse` 와 같은 규칙).
    그리고 **수렴하지 않으면 옛 행을 지우지 않는다** — 새 맞춤이 답을 못 냈는데
    옛 답까지 없애면 화면에서 그 셀이 통째로 사라진다.
    """
    records = session.exec(select(SpectrumRecord).order_by(SpectrumRecord.id)).all()
    done = 0
    stalled = 0
    failed: list[dict] = []
    for record in records:
        best = _best_fit(session, record.id or 0)
        if best is None:
            continue
        old_ids = [f.id for f in session.exec(
            select(SpectrumFit).where(SpectrumFit.spectrum_id == record.id)).all()]
        try:
            fresh = _run_fit(
                session, record.id or 0, circuit=best.circuit,
                drop_inductive=best.dropped_inductive > 0,
                frequency_low_hz=best.frequency_low_hz,
                frequency_high_hz=best.frequency_high_hz)
        except HTTPException as exc:
            failed.append({"run_id": record.id, "name": record.name
                           or record.original_name, "reason": str(exc.detail)})
            continue
        except (CircuitError, ValueError, FileNotFoundError) as exc:
            failed.append({"run_id": record.id, "name": record.name
                           or record.original_name, "reason": str(exc)})
            continue
        if not fresh.converged:
            # 새 맞춤이 답을 못 냈다.  옛 행을 남긴다 — 새 규칙으로는 미결정
            # 이지만, 있던 값까지 지우면 그 셀이 화면에서 사라진다.
            stalled += 1
            continue
        if best.chosen_at is not None:
            # 사람이 고른 맞춤을 다시 한 것이면 새 것도 고른 것이다.  안 그러면
            # 다음에 화면에서 더 작은 χ² 가 나오는 순간 그쪽으로 넘어간다.
            # 묶음 이름(``origin``)은 옮기지 않는다 — 옛 행이 지워졌으니
            # `bml refit --undo` 가 이것을 지우면 그 셀에 맞춤이 하나도 없다.
            row = session.get(SpectrumFit, fresh.id)
            if row is not None:
                row.chosen_at = best.chosen_at
                session.add(row)
        for fit_id in old_ids:
            stale = session.get(SpectrumFit, fit_id)
            if stale is not None:
                session.delete(stale)
        done += 1
    session.commit()
    return RefitAllOut(total=len(records), refitted=done,
                       not_converged=stalled, failed=failed)


@router.post("/fit-batch")
def fit_batch(spectrum_ids: list[int],
              circuit: str | None = Query(None),
              restarts: int | None = Query(None, ge=0, le=64),
              session: Session = Depends(get_session)):
    """Fit many spectra in one go -- the point of automating this at all.

    Each spectrum is reported separately, success or failure, because one that
    will not fit must not stop the other twenty.  The reply says how many did
    and how many did not; a caller that only counted the successes would read
    a half-failed batch as a small one.
    """
    if not spectrum_ids:
        raise HTTPException(422, "고른 스펙트럼이 없습니다")
    if len(spectrum_ids) > 200:
        raise HTTPException(422, "한 번에 200개까지만 맞춥니다")

    done, failed = [], []
    for spectrum_id in spectrum_ids:
        try:
            out = _run_fit(session, spectrum_id, circuit=circuit,
                           restarts=restarts)
        except HTTPException as exc:
            failed.append({"spectrum_id": spectrum_id, "detail": exc.detail})
            continue
        except Exception as exc:  # noqa: BLE001
            # 하나의 예기치 못한 예외가 나머지 스물을 세우면 안 된다 — 이
            # 함수의 존재 이유가 그것이다 (리뷰 A6).  무엇이었는지는 남긴다.
            failed.append({"spectrum_id": spectrum_id,
                           "detail": f"{type(exc).__name__}: {exc}"})
            continue
        done.append(out)
    return {"fitted": done, "failed": failed,
            "requested": len(spectrum_ids),
            "converged": sum(1 for out in done if out.converged)}


@router.post("/fits/{fit_id}/use", response_model=SpectrumFitOut)
def use_fit(fit_id: int, session: Session = Depends(get_session)):
    """이 맞춤을 그 스펙트럼의 **쓰는 맞춤**으로 고른다 (ADR 0045).

    다른 맞춤은 지우지 않는다 — 다시 고르면 돌아간다.  수렴하지 않은 맞춤은
    값이 없어 고를 수 없다: 고르면 σ·스캔이 통째로 비고, 그 까닭이 화면에
    안 보인다.
    """
    fit = session.get(SpectrumFit, fit_id)
    if fit is None:
        raise HTTPException(404, f"fit {fit_id} not found")
    if not fit.converged or fit.chi_squared is None:
        raise HTTPException(422, "수렴하지 않은 맞춤은 쓸 수 없습니다 — 값이 없습니다")
    fit.chosen_at = datetime.now(timezone.utc).replace(tzinfo=None)
    session.add(fit)
    session.commit()
    session.refresh(fit)
    return _fit_out(session, _get(session, fit.spectrum_id), fit)


@router.delete("/fits/{fit_id}", status_code=204)
def delete_fit(fit_id: int, session: Session = Depends(get_session)):
    fit = session.get(SpectrumFit, fit_id)
    if fit is None:
        raise HTTPException(404, f"fit {fit_id} not found")
    session.delete(fit)
    session.commit()


# --------------------------------------------------------------------------
# DRT
# --------------------------------------------------------------------------
def _drt_out(spectrum_id: int, result) -> DrtOut:
    return DrtOut(
        spectrum_id=spectrum_id,
        regularisation=result.regularisation,
        derivative_order=result.derivative_order,
        tau_s=[float(v) for v in result.tau_s],
        gamma_ohm=[float(v) for v in result.gamma_ohm],
        r_inf_ohm=result.r_inf_ohm,
        inductance_h=result.inductance_h,
        chi_squared=result.chi_squared,
        residual_norm=result.residual_norm,
        penalty_norm=result.penalty_norm,
        peaks=[DrtPeakOut(**vars(peak)) for peak in result.peaks],
        total_polarisation_ohm=result.total_polarisation_ohm,
        dropped_inductive=result.dropped_inductive,
    )


def _drt_module():
    try:
        from wrdkit.eis import drt as module
    except ImportError as exc:                       # pragma: no cover
        raise HTTPException(503, str(exc)) from exc
    return module


@router.get("/spectra/{spectrum_id}/drt", response_model=DrtOut)
def spectrum_drt(spectrum_id: int,
                 regularisation: float = Query(1e-3, gt=0),
                 derivative_order: int = Query(0, ge=0, le=2),
                 drop_inductive: bool = Query(True),
                 session: Session = Depends(get_session)):
    """이완 시간 분포 하나 — 주어진 λ 에서.

    저장하지 않는다.  피팅과 달리 DRT 는 같은 입력에 같은 답을 주고(볼록 문제),
    수십 밀리초면 끝난다.  저장하면 λ 를 바꿔 볼 때마다 행이 쌓이는데, λ 를
    바꿔 보는 것이 이 화면에서 하는 일의 전부다.
    """
    record = _get(session, spectrum_id)
    spectrum = _load_points(record)
    module = _drt_module()
    try:
        result = module.drt(spectrum, regularisation=regularisation,
                            derivative_order=derivative_order,
                            drop_inductive=drop_inductive)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return _drt_out(spectrum_id, result)


@router.get("/spectra/{spectrum_id}/drt/sweep", response_model=DrtSweepOut)
def spectrum_drt_sweep(spectrum_id: int,
                       derivative_order: int = Query(0, ge=0, le=2),
                       drop_inductive: bool = Query(True),
                       session: Session = Depends(get_session)):
    """λ 를 여섯 자리에 걸쳐 훑고, L 곡선 모서리를 이유와 함께 짚는다.

    고르는 것이 아니라 **보여 주는** 것이다 (ADR 0005 와 같은 태도): 양 끝의
    실패 모드 -- 잡음 봉우리의 숲과 하나로 뭉친 덩어리 -- 가 함께 보여야 가운데가
    선택으로 읽힌다.  모서리가 없으면 없다고 말한다.
    """
    record = _get(session, spectrum_id)
    spectrum = _load_points(record)
    module = _drt_module()
    results = module.sweep(spectrum, derivative_order=derivative_order,
                           drop_inductive=drop_inductive)
    if not results:
        raise HTTPException(422, "이 스펙트럼으로는 DRT 를 풀지 못했습니다")
    index, reason = module.lcurve_corner(results)
    return DrtSweepOut(
        spectrum_id=spectrum_id,
        results=[_drt_out(spectrum_id, result) for result in results],
        suggested_index=index,
        suggested_reason=reason,
    )
