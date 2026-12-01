#!/usr/bin/env python3
"""tetra_site_occupancy.py — Li 사면체 자리 체류 분율 (Morgan 2021 형 0–5) + 24g 근방 체류 q(r).

정의 · 게이트의 정본은 보고량 카드다 (이 도구는 그 카드를 코드로 옮긴 것이다):
  db/properties/li_tetra_site_occupancy_estimand_2026_12_01.json
  결정 D-2026-12-01-li-tetra-site-occupancy (active · 사용자 비준 2026-12-01 · 결과 전)
  배경 litdb/papers/morgan2021_anion_disorder_superionic_mechanism_li6ps5x.md §5-B (형 표) · §6-2
이 도구는 결과가 하나도 없을 때 커밋됐다 (카드 G0). 결과를 본 뒤 고치면 그 판독은 버리고 고친 도구로
처음부터 다시 낸다 (카드 §6 · CLAUDE.md '판독 도구를 고치면 과거 마감부터 재현').

왜 tools/ionic/cage_jump_descriptors.py (--li_sites) 를 확장하지 않고 새 파일인가
  이 도구는 Python 3.12 와 site-analysis==1.11.0 (둘 다 카드가 고정 · 다르면 G0 에서 멈춘다) 이 있어야 돈다.
  site-analysis 1.11.0 은 Python ≥ 3.12 라 uma env (Python 3.11) 에 깔 수 없다 — 카드가 분석 전용 환경 (py3.12) 을
  따로 둔 이유다. cage_jump_descriptors.py 는
  uma env 에서 numpy 만으로 도는 탐색 도구 (10-14 λ_min 훑기 · 보고량 아님) 라, 거기에 site-analysis 의존을
  얹으면 그 도구가 uma env 에서 깨진다. 그래서 새 파일로 둔다 (카드 1b '분석' 줄).
  재사용: extended-xyz 리더는 tools/ionic/aimd_jump_stats.py::read_traj 를 그대로 쓴다 (framework_site_census.py 와
  같은 규약 · numpy 만이라 3.12 에서도 import 된다). 읽기 경로라서 그 파일의 sha256 도 결과에 적는다.

하위 명령
  frame      정적 구조 하나 (V0) 에서 이상 F-43m 음이온 틀을 그 계의 셀 · 격자상수로 세우고
             실제 음이온을 가장 가까운 이상 자리와 짝짓고 (1 대 1 이 아니면 멈춤), 음이온을 P 배위 기하로
             라벨하고 (16e = P 에 결합 · 4a = 둘레 P 6 개 팔면체 · 4d = 둘레 P 4 개 사면체 (Morgan 설정의 4c) ·
             P 는 주기 이미지까지 센다), 사면체를 **이상 틀**에서 만들어 (실제 구조 Delaunay 아님) 형 0–5 를 매긴다.
             형 2 · 5 는 공유면 규칙으로 가른다. G1 셈이 카드와 다르면 멈춘다. (600–1000 K 의 순간 프레임 하나를 주면
             열 잡음에 짝짓기 · 라벨이 흔히 멈춘다 — 궤적은 occupancy 가 표류 뺀 시간 평균 구조로 짝짓는다.)
  occupancy  궤적 하나 (한 계 · 한 T · 한 시드) 에 site-analysis 1.11.0 다면체 자리 (꼭짓점 = 짝지은 음이온의
             순간 위치 · reference centre 사용 · commitment r_c 0.5 Å 주 · 0.3 · 0.7 Å 감도) 를 돌려 p_k 를 내고,
             24g 근방 체류 q(r) (r 0.3 · 0.5 · 0.7 Å · 같은 24g 에 연속 ≥ 2 프레임만) 를 센다. G1 · G2 · G3 가 멈추면
             값을 싣지 않고 (판독 금지 · 카드 §6) 멈춤 기록만 쓴다. 상태 (status) 는 run_status() 한 곳에서 정한다:
             G0 못 지남 (selftest 건너뜀 · 도구 미커밋) 또는 카드 MD 설정과 다른 궤적 (card_settings_check —
             저장 간격 · 프레임 수 · 생산 길이 · dt · T · 시드 · 평형 · 셀 · UMA 판 · 무질서 0) 이면 'excluded',
             G4 를 못 지나면 'not_converged' — 둘 다 값은 남긴다 (비교에서 빼는 것은 판독 단계).
  --selftest 음성 경로 포함 (아래 _selftest 머리 목록). occupancy 는 시작할 때 이걸 먼저 돌려 G0 에 적는다.

  python3 tools/ionic/tetra_site_occupancy.py frame --xyz db/structures/comp1_V0_k444.xyz --system comp1
  python3 tools/ionic/tetra_site_occupancy.py occupancy --traj <run>/T600/traj.xyz --system comp1 --out <run>/T600/tetra_occ.json
  python3 tools/ionic/tetra_site_occupancy.py --selftest

이 도구가 못 하는 것 (한계)
  · 고유구조 (inherent structure · 프레임마다 0 K 로 내린 구조) 로 세지 않는다 — Morgan 과 다르다. 순간 구조 +
    commitment 로 센다 (카드 §3 열적_흔들림). 그 차이는 한계로 적을 것이지 이 도구가 메우지 않는다.
  · 런 하나 (한 시드) 의 p_k · q(r) · G0–G4 까지만 낸다. G5 (계 · T 마다 G4 통과 시드 ≥ 2) · G6 (골격 게이트 —
    tools/ionic/msd_diffusive_check.py --framework --from_traj) · Δp_k = p_k(modelc) − p_k(comp1) 표 ·
    '구별됨 / 안 됨' 판정은 하지 않는다 (판독 단계 몫).
  · G0 의 '결과 전 커밋' 은 git 으로 본다 (도구 · 리더 파일이 깨끗하고 커밋이 있어야 통과) — 저장소 밖 사본이나
    고친 채로 돌리면 G0 못 지남 (excluded) 이다. 커밋이 결과보다 먼저인지 (시각) 는 git 이 아니라 기록 순서로 본다.
  · 카드 MD 설정 대조는 드라이버가 남긴 기록으로만 한다: 옆 aimd_results.json (T · 저장 · 프레임 · 생산 · dt) ·
    세 단계 위 run_meta.json (시드 · 평형 · 셀 · UMA 판 · 라벨 · V0) · 경로 이름 (s<시드>/d0.00_cfg0/T<K>).
    friction 0.02 · UMA task omat · Langevin 은 드라이버가 어느 파일에도 안 남겨서 못 본다 (러너 고정값을 믿는다).
    기록 파일이 없으면 그 항목은 'unverified' (못 봄) 로 적고 빼지 않는다 — '다름' 만 excluded 다.
  · 셀이 변하는 궤적 (NPT) 은 못 다룬다 — 멈춘다. 프레임마다 원자 순서가 바뀌는 파일 · 잘린 프레임 · 머리줄이
    species 다음 pos 가 아닌 파일도 멈춘다.
  · 음이온 짝짓기 · P 배위 라벨은 **골격 표류를 뺀 궤적 시간 평균 구조**로 한 번 한다 (카드는 어느 배치로 짝짓는지
    말하지 않는다 · 12-01 확인은 V0 였다). 순간 프레임 하나로 하면 600–1000 K 열 잡음 (P 0.2–0.25 · 자유 음이온
    0.25–0.35 Å) 에 P–P 이웃 ±10 % · P 배위 각 판정이 흔히 멈춘다 (selftest 3b: 1000 K 꼴 합성 40 프레임 모두 G1
    멈춤 · 평균은 통과). 음이온이 자리를 옮기는 (골격이 흐르는) 런은 평균이 흐려져 G1 에서 멈추거나 G6 가 가린다 —
    이 도구가 따로 가리지는 못한다. 꼭짓점은 매 프레임 그 음이온의 순간 위치를 따라간다.
  · 꼭짓점의 주기 이미지는 프레임 0 에서 '이상 꼭짓점에서 가장 가까운 이미지' (정적 + 열 변위 ≲ 2 Å · 여유 = 가장
    짧은 격자 벡터의 절반 · modelc 3.5 Å) 로 정하고, 그 뒤로는 프레임 사이 이동을 이어 붙인다 (track_framework) —
    골격 전체가 표류해도 (Langevin 질량중심 · 종 사이 표류) 안 흔들린다. 한 프레임에 골격 원자가 가장 짧은 격자 벡터의
    0.45 배 (modelc 3.15 Å · comp1 4.52 Å) 넘게 움직이면 이어 붙일 수 없어 G2 로 멈춘다 (1000 K 의 100 fs 이동 꼬리 ~2.3 Å).
  · site-analysis 자체는 꼭짓점을 처음 (그리고 한 번에 0.3 분율 넘게 움직였을 때) '기준 중심에 가장 가까운 이미지'
    로 펼친다. 얇은 60° modelc 셀에서는 그 여유가 0.55–0.88 Å 뿐이라 (V0 · 이상 틀 실측) 열 운동에 이미지가 뒤집혀
    사면체가 망가진다 (합성 재현 · 실제 modelc V0 + 1000 K 꼴 잡음 30 프레임에서 6 번 중 3 번 'too distorted' 멈춤).
    그래서 이 도구는 그 Trajectory 의 자리마다 site-analysis 의 비공개 메서드 PolyhedralSite._unwrap 을 갈아 끼워
    이미지를 위 이어 붙인 위치에 맞추고, 매 프레임 모든 자리의 꼭짓점을 읽어 그 위치와 대조해 어긋나면 G2 로 멈춘다 —
    site-analysis 1.11.0 의 내부 (_unwrap 이 처음 · 다시 펼칠 때 불린다) 에 기댄다 (판을 고정하는 이유 하나 더 · 판이
    바뀌어 _unwrap 이 안 불리면 대조가 먼저 잡는다).
  · F-43m argyrodite 틀 (P 가 fcc · PS₄ 온전 · 자유 음이온이 4a · 4d) 밖의 계는 못 다룬다 — 유리 · 다른 구조형은
    G1 에서 멈춘다. 음이온은 S · Cl 만 받는다 (Br · I · O 가 있으면 멈춘다).
  · G2 의 실제 모습: 사면체가 공간을 빈틈없이 나누므로 Li-프레임이 배정 못 되는 것은 사면체가 뒤집힐 때뿐이고, 그때
    site-analysis 1.11.0 은 그 자리를 시험하는 순간 'too distorted' 로 멈춘다 → 이 도구는 그것을 G2 멈춤으로 적는다.
    오류 없이 빈틈만 생기는 경우는 합성으로도 못 만들었다 (경계 위 점도 포함 배정된다) — 그래서 G2 판정 자체는 단위
    시험 · 배선 시험으로만 확인했다. 시험되지 않은 자리의 뒤집힘 (겹침) 은 G2 에 안 보이고 진단 수로만 남는다.
  · 저장 프레임 사이 (100 fs 안) 의 움직임은 못 본다 · 속도를 쓰지 않는다.
  · 형 · 24g 를 Wyckoff 글자로 판정하지 않는다 (설정마다 글자가 다르다 — 카드 A_형_매기기 ③). 라벨 '4a' · '4d' 는
    카드의 이름이고 P 배위 기하로 정한다.
  · q(r) 의 24g 위치는 형 5 쌍 공유면 세 음이온의 **순간 위치** 중심이다 — 이상 좌표가 아니다. '연속 2 프레임'
    은 **같은 24g** 에 머문 경우만 센다 (서로 다른 24g 를 한 프레임씩 지난 것은 둘 다 스파이크다 · 카드 문장은
    같은/아무 24g 를 말하지 않는다 — 머무름의 뜻으로 같은 자리로 읽었다).
  · G2 는 기하 배정 (그 프레임에 Li 가 실제로 든 사면체) 으로 잰다 — commitment 배정은 마지막 자리를 들고 가서
    빈틈을 숨긴다 (카드는 어느 배정인지 말하지 않는다 — 더 엄한 쪽으로 읽었다).
  · 점유 % 는 실험 NMR 분율과 같은 축의 양이 아니다 (카드 1c · 5b) — 이 도구는 그런 비교를 하지 않는다.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import platform
import subprocess
import sys
import types
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
import aimd_jump_stats as _ajs                       # noqa: E402  같은 extxyz 리더 (framework_site_census.py 와 같은 규약)
from aimd_jump_stats import read_traj                # noqa: E402

CARD_REL = "db/properties/li_tetra_site_occupancy_estimand_2026_12_01.json"
DECISION_ID = "D-2026-12-01-li-tetra-site-occupancy"
SITE_ANALYSIS_PIN = "1.11.0"
PYTHON_PIN = (3, 12)              # 카드 1b · G0 · §8: 분석 전용 env = Python 3.12 (≥ 가 아니다)

# ── 카드 값 (결과 전 고정 · 카드 §2 · §4 — 여기서 바꾸지 않는다) ─────────────────────────────────────────────
RC_MAIN = 0.5                     # commitment 반지름 r_c (Å) 주 값 — 판정은 주 값 (카드 A_머무름)
RC_ALL = (0.3, 0.5, 0.7)          # 주 + 감도
R24_MAIN = 0.5                    # 24g 근방 반지름 r (Å) 주 값 (카드 B_24g_근방)
R24_ALL = (0.3, 0.5, 0.7)
MIN_STAY_FRAMES = 2               # 연속 2 프레임 (200 fs) 이상만 — 한 프레임 스파이크는 뺀다
G2_MIN = Fraction(999, 1000)      # G2: 배정된 Li-프레임 ≥ 99.9 %
G4_MAX = Fraction(5, 100)         # G4: 앞 · 뒤 100 ps 의 p_5 차 ≤ 0.05 · p_2 차 ≤ 0.05
CARD_SAVE_FS = 100.0              # 저장 100 fs (카드 1b MD 줄)
CARD_PROD_PS = 200.0              # 생산 200 ps → 2,000 프레임 · G4 반쪽 = 100 ps
CARD_FRAMES = int(round(CARD_PROD_PS * 1000.0 / CARD_SAVE_FS))
CARD_DT_FS = 2.0                  # 카드 1b MD 줄 (dt 2 fs · 평형 5 ps · 시드 s2 · s3 · s4 · 600 / 800 / 1000 K)
CARD_EQUIL_PS = 5.0
CARD_SEEDS = (2, 3, 4)
CARD_T_K = (600, 800, 1000)
CARD_UMA = "uma-s-1p1"
CARD_CFG_DIR = "d0.00_cfg0"       # 무질서 0.0 · cfg 1 → 드라이버의 d{d:.2f}_cfg{ci} 폴더
TYPES = (0, 1, 2, 3, 4, 5)
PER_FU = (1, 4, 12, 1, 4, 12)     # 형 0–5 / f.u. — 정육면체 한 칸 (4 f.u.) = 4 · 16 · 48 · 4 · 16 · 48 (136)
CARD_SYSTEMS = {                  # 카드 1b 계 줄 · G1 줄 (modelc 는 5 f.u. 몫 — 이상 틀 기준)
    "comp1": {"formula": {"Li": 24, "P": 4, "S": 20, "Cl": 4}, "G1": (4, 16, 48, 4, 16, 48), "total": 136,
              "v0": "comp1_V0_k444.xyz"},
    "modelc": {"formula": {"Li": 27, "P": 5, "S": 22, "Cl": 8}, "G1": (5, 20, 60, 5, 20, 60), "total": 170,
               "v0": "modelc_V0_k663.xyz"},
}

# ── 기하 문턱 (형 정의가 아니라 이상 틀을 알아보는 데 쓰는 값 · 간격이 커서 결과에 안 민감하다) ───────────────────
ANIONS = ("S", "Cl")
KNOWN_SPECIES = ("Li", "P") + ANIONS
PS_BOND_A = 2.6          # P–S 결합 (V0 2.04–2.11 Å · 그다음 P 는 ≥ 4.0 Å) — framework_site_census.py s_bond_A 와 같은 값
P_SHELL_A_FRAC = 0.65    # 자유 음이온 둘레 P 껍질 (× a): 사면체 자리 4 개 0.433a · 팔면체 자리 6 개 0.5a · 다음 ≥ 0.829a
P_NN_TOL = 0.10          # P–P 최근접 a/√2 의 ±10 %
CELL_HALFINT_TOL = 0.06  # 셀 벡터의 정육면체 좌표가 반정수에서 벗어나도 되는 폭
TCP_EDGE_MAX = 0.5       # 이상 틀 사면체 모서리 0.354 · 0.415 · 0.433 a · 그다음 음이온 거리 ≥ 0.6 a
PAIR_RMAX = 0.3          # 실제 음이온 → 이상 자리 짝 찾기 반경 (× a) — 이상 자리 사이 최소 0.354 a
HOME_OFFSET = 0.0137     # 홈 셀 경계에 무게중심이 걸리지 않게 (이상 틀은 특수 위치가 많다)
STEP_MAX_LMIN = 0.45     # 한 프레임 사이 골격 원자 이동 상한 (× 가장 짧은 격자 벡터 · modelc 3.15 Å · comp1 4.52 Å) —
                         # 절반 (0.5) 안이어야 가장 짧은 이미지가 참 이동이다. 1000 K 음이온의 100 fs 이동은 꼬리까지 ~2.3 Å
                         # (성분 σ ≈ 0.45 Å) 라 이 문턱은 저장 간격이 다르거나 골격이 흐를 때만 걸린다.

_PRIM =np.array([[0, .5, .5], [.5, 0, .5], [.5, .5, 0]])
_T_EVEN = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float)
# 이상 F-43m 틀 — P 자리 하나에서의 변위 (정육면체 단위 a · 방향 s = ±1 은 실제 구조에 맞춘다):
#   16e (P 에 결합)                       P + s/8 · T_even      (이상 x = 5/8 또는 3/8)
#   '4a' (둘레 P 6 개 · 팔면체)            P + (1/2, 0, 0)
#   '4d' (둘레 P 4 개 · 사면체 · Morgan 4c) P − s/4 · (1, 1, 1)
CLASSES = ("16e", "4a", "4d")


class G1Stop(Exception):
    """G1 (사면체 셈 · 음이온 짝짓기 · 라벨) 이 멈췄다 — 판독하지 않는다 (카드 §6)."""


class GateStop(Exception):
    """G2 · G3 (또는 site-analysis 가 프레임을 못 넘김) 가 멈췄다 — 판독하지 않는다 (카드 §6)."""

    def __init__(self, gate, msg, values=None):
        super().__init__(msg)
        self.gate, self.values = gate, values or {}


# ═══════════════════════════════════════════ 주기 기하 ═══════════════════════════════════════════════════════
def shortest_lattice_vector(cell):
    """가장 짧은 0 아닌 격자 벡터 길이 (Å) — 이 길이의 절반 안의 변위는 가장 짧은 이미지가 유일하게 참이다."""
    cell = np.asarray(cell, float)
    n = np.array([x for x in itertools.product(range(-2, 3), repeat=3) if any(x)], float)
    return float(np.linalg.norm(n @ cell, axis=1).min())


def perp_widths(cell):
    cell = np.asarray(cell, float)
    V = abs(np.linalg.det(cell))
    return np.array([V / np.linalg.norm(np.cross(cell[(i + 1) % 3], cell[(i + 2) % 3])) for i in range(3)])


def image_shifts(cell, rmax):
    """정수 이미지 이동 목록 — 감싼 분율 차 (성분 ∈ [−½, ½)) 에서 거리 ≤ rmax 인 이미지를 **모두** 덮는다.
    |v| ≤ rmax 면 분율 성분 |f_i + n_i| ≤ rmax / w_i (w = 수직폭) 라 |n_i| ≤ rmax / w_i + ½ 이면 충분하다.
    반올림 한 번 (또는 27 이웃) 이 아니다 — 60° modelc 셀처럼 얇고 비뚤어진 셀에서도 빠짐없다."""
    n = np.ceil(np.asarray(rmax, float) / perp_widths(cell) + 0.5).astype(int)
    return np.array(list(itertools.product(*[range(-k, k + 1) for k in n])), float)


def pairs_within(fa, fb, cell, rmax):
    """a 점마다 거리 ≤ rmax 인 b 의 (원자, 이미지) 를 **전부** 준다 (같은 원자의 여러 이미지도 따로 센다).
    반환: ia, ib, shift (b 의 이미지 = fb[ib] + shift), vec (a → b 이미지 · Cartesian), dist."""
    fa = np.atleast_2d(np.asarray(fa, float))
    fb = np.atleast_2d(np.asarray(fb, float))
    d = fb[None, :, :] - fa[:, None, :]
    wrap = np.floor(d + 0.5)
    d = d - wrap
    S = image_shifts(cell, rmax)
    v = (d[:, :, None, :] + S[None, None, :, :]) @ cell
    r = np.linalg.norm(v, axis=-1)
    ia, ib, k = np.nonzero(r <= rmax)
    shift = np.rint(S[k] - wrap[ia, ib]).astype(int)
    return ia, ib, shift, v[ia, ib, k], r[ia, ib, k]


def min_image(dfrac, cell, rmax):
    """분율 차 (..., 3) 의 가장 짧은 이미지 벡터 (Cartesian) 와 그 정수 이동 — 가장 짧은 것이 rmax 안이면 정확하다."""
    dfrac = np.asarray(dfrac, float)
    wrap = np.floor(dfrac + 0.5)
    d = dfrac - wrap
    S = image_shifts(cell, rmax)
    v = (d[..., None, :] + S) @ cell
    k = np.einsum("...k,...k->...", v, v).argmin(axis=-1)
    best = np.take_along_axis(v, k[..., None, None], axis=-2)[..., 0, :]
    return best, np.rint(S[k] - wrap).astype(int)


# ═══════════════════════════════════════════ 이상 틀 · 짝짓기 · 라벨 ═══════════════════════════════════════════
def _cubic_axes_from_P(fP, cell, a):
    """P–P 최근접 (a/√2 · P 하나에 12 개 · 이미지 포함) 에서 정육면체 축 3 개 (행 = 단위벡터)."""
    nn = a / math.sqrt(2)
    ia, ib, sh, v, r = pairs_within(fP, fP, cell, (1 + 2 * P_NN_TOL) * nn)
    keep = (r > 1e-6) & (np.abs(r - nn) < P_NN_TOL * nn)
    cnt = np.bincount(ia[keep], minlength=len(fP))
    if not np.all(cnt == 12):
        raise G1Stop(f"P 부분격자가 a = {a:.4f} Å 의 fcc 가 아니다 — P 마다 a/√2 이웃 (이미지 포함) 이 12 개여야 하는데 "
                     f"{cnt.tolist()} (셀을 잘못 줬거나 argyrodite 틀이 아니다)")
    V = v[keep]
    U = V / np.linalg.norm(V, axis=1, keepdims=True)
    reps = []
    for i in range(len(U)):
        for j in range(i + 1, len(U)):
            if abs(U[i] @ U[j]) < 0.25:                        # 90° 짝 → 합 · 차가 정육면체 축
                for w in (V[i] + V[j], V[i] - V[j]):
                    w = w / np.linalg.norm(w)
                    for rep in reps:
                        if abs(w @ rep[0]) > 0.95:
                            rep[1].append(w if w @ rep[0] > 0 else -w)
                            break
                    else:
                        reps.append((w, [w]))
    if len(reps) != 3:
        raise G1Stop(f"P–P 최근접에서 정육면체 축을 3 개로 못 모았다 ({len(reps)} 개)")
    R = np.array([np.mean(acc, axis=0) for _, acc in reps])
    u, _, vt = np.linalg.svd(R)
    return u @ vt


def _fcc_points_in_cell(N):
    """fcc 격자점 (정육면체 단위) 중 셀 (셀 분율 [0,1)) 안의 대표 — |det N| · 4 개."""
    Ninv = np.linalg.inv(N)
    K = int(np.ceil(2 * np.abs(N).sum())) + 2
    m = np.array(list(itertools.product(range(-K, K + 1), repeat=3)), float)
    f = (m @ _PRIM) @ Ninv
    f = f - np.floor(f + 1e-9)
    key = np.round(f, 6) % 1.0
    _, first = np.unique(key, axis=0, return_index=True)
    return (m[np.sort(first)] @ _PRIM)


def ideal_sites(N, c0, s):
    """이상 틀 (셀 분율 · [0,1)) — P, 음이온 자리와 그 종류. c0 = 원점 P 의 정육면체 좌표 · s = ±1."""
    Ninv = np.linalg.inv(N)
    g = _fcc_points_in_cell(N)
    if len(g) != int(round(abs(np.linalg.det(N)) * 4)):
        raise G1Stop(f"셀 안 fcc 격자점 {len(g)} ≠ |det N| × 4 = {abs(np.linalg.det(N)) * 4:.3f}")
    g = g + c0
    cP = g
    c16 = (g[:, None, :] + s * _T_EVEN[None] / 8.0).reshape(-1, 3)
    c4a = g + np.array([0.5, 0.0, 0.0])
    c4d = g - s * 0.25
    an = np.concatenate([c16, c4a, c4d])
    cls = np.array(["16e"] * len(c16) + ["4a"] * len(c4a) + ["4d"] * len(c4d))
    fP = (cP @ Ninv) % 1.0
    fA = (an @ Ninv) % 1.0
    return fP, fA, cls


def pair_nearest(f_real, f_ideal, cell, rmax):
    """실제 점마다 가장 가까운 이상 자리 (이미지 포함). 반환: idx (없으면 −1), dist, 변위 (실제 − 이상 · Cartesian)."""
    ia, ib, sh, v, r = pairs_within(f_real, f_ideal, cell, rmax)
    best = np.full(len(f_real), -1)
    bd = np.full(len(f_real), np.inf)
    disp = np.zeros((len(f_real), 3))
    for a_, b_, vv, rr in zip(ia, ib, v, r):
        if rr < bd[a_]:
            best[a_], bd[a_], disp[a_] = b_, rr, -vv
    return best, bd, disp


def _one_to_one(best, n_ideal):
    return bool(np.all(best >= 0) and len(set(best.tolist())) == len(best) == n_ideal)


def _is_octahedron(V):
    U = V / np.linalg.norm(V, axis=1, keepdims=True)
    C = U @ U.T
    np.fill_diagonal(C, np.nan)                                       # 자기 자신은 세지 않는다
    return bool(np.all((C < -0.85).sum(axis=1) == 1) and np.all((np.abs(C) < 0.35).sum(axis=1) == 4))


def _is_tetrahedron(V):
    U = V / np.linalg.norm(V, axis=1, keepdims=True)
    C = (U @ U.T)[np.triu_indices(4, 1)]
    return bool(np.all(np.abs(C + 1.0 / 3.0) < 0.2))


def p_coordination_labels(f_an, f_P, cell, a):
    """음이온을 P 배위 기하로 라벨 (원소 S · Cl 로 가르지 않는다 — 카드 §3 형_정의가_조성에_안_기대는가).
    16e = P 가 PS_BOND_A 안에 하나 · 4a = 결합 없음 + 둘레 P 6 개 팔면체 · 4d = 결합 없음 + 둘레 P 4 개 사면체.
    P 는 (원자, 이미지) 쌍으로 센다 — 셀에 P 가 4 · 5 개뿐이라 같은 원자가 여러 이미지로 둘레에 선다."""
    ia, ib, sh, v, r = pairs_within(f_an, f_P, cell, P_SHELL_A_FRAC * a)
    labels, bonded_P = [], []
    for i in range(len(f_an)):
        m = ia == i
        rr, vv = r[m], v[m]
        bonded = rr < PS_BOND_A
        nb = int(bonded.sum())
        lab, bp = None, None
        if nb == 1:
            lab, bp = "16e", (int(ib[m][bonded][0]), tuple(sh[m][bonded][0].tolist()))
        elif nb == 0:
            if len(rr) == 6 and _is_octahedron(vv):
                lab = "4a"
            elif len(rr) == 4 and _is_tetrahedron(vv):
                lab = "4d"
        labels.append(lab)
        bonded_P.append(bp)
    return labels, bonded_P


def _real_P_and_anions(sym):
    bad = sorted(set(sym) - set(KNOWN_SPECIES))
    if bad:
        raise G1Stop(f"모르는 원소 {bad} — 이 도구는 Li · P · S · Cl 만 받는다")
    iP = np.where(sym == "P")[0]
    iA = np.where(np.isin(sym, ANIONS))[0]
    if len(iP) == 0:
        raise G1Stop("P 가 없다")
    return iP, iA


def build_tetrahedra(f_sites, cell, a):
    """점 집합 (셀 분율) 의 주기 Delaunay — 홈 셀에 무게중심이 든 사면체 하나씩 (꼭짓점 = (자리, 이미지)).
    G1 은 이걸 **이상 틀**에 부른다 (카드 A_형_매기기 ①: 실제 구조 Delaunay 로 만들지 않는다)."""
    from scipy.spatial import Delaunay
    n = len(f_sites)
    S = image_shifts(cell, 0.6 * a).astype(int)
    pts = ((f_sites[None, :, :] + S[:, None, :]).reshape(-1, 3)) @ cell
    site = np.tile(np.arange(n), len(S))
    img = np.repeat(S, n, axis=0)
    tri = Delaunay(pts)
    simp = tri.simplices
    cen = pts[simp].mean(axis=1) @ np.linalg.inv(cell)
    home = np.all(np.floor(cen - HOME_OFFSET) == 0, axis=1)
    tets = []
    for sm in simp[home]:
        verts = [(int(site[j]), tuple(int(x) for x in img[j])) for j in sm]
        tets.append(verts)
    return tets


def _vert_cart(f_sites, verts, cell):
    return np.array([(f_sites[i] + np.array(s)) @ cell for i, s in verts])


def _face_key(verts):
    vs = sorted(verts)
    s0 = np.array(vs[0][1])
    return tuple((i, tuple(int(x) for x in (np.array(s) - s0))) for i, s in vs)


def _bary(p, X):
    A = np.vstack([(X[1:] - X[0]).T])
    lam = np.linalg.solve(A, p - X[0])
    return np.concatenate([[1 - lam.sum()], lam])


def build_frame(sym, pos, cell, system=None):
    """카드 A_형_매기기 ①–③ + G1. 실패하면 G1Stop. 반환 dict 는 JSON 으로 쓸 수 있다."""
    sym = np.asarray(sym)
    pos = np.asarray(pos, float)
    cell = np.asarray(cell, float)
    if abs(np.linalg.det(cell)) < 1e-6:
        raise G1Stop("셀 부피가 0 이다")
    inv = np.linalg.inv(cell)
    frac = pos @ inv
    iP, iA = _real_P_and_anions(sym)
    if system is not None:
        want = CARD_SYSTEMS[system]["formula"]
        have = {e: int((sym == e).sum()) for e in KNOWN_SPECIES}
        if have != want:
            raise G1Stop(f"{system} 조성이 카드와 다르다: {have} ≠ {want}")
    nP = len(iP)
    V = abs(np.linalg.det(cell))
    a = (4.0 * V / nP) ** (1.0 / 3.0)                              # 그 계 자신의 격자상수 (P 하나 = 원시 칸 하나)
    fP_real, fA_real = frac[iP], frac[iA]
    R = _cubic_axes_from_P(fP_real, cell, a)
    N_raw = cell @ R.T / a
    N = np.round(2 * N_raw) / 2
    dev = float(np.max(np.abs(N_raw - N)))
    if dev > CELL_HALFINT_TOL:
        raise G1Stop(f"셀 벡터가 정육면체 격자 (a = {a:.4f} Å) 의 반정수 벡터가 아니다 (최대 어긋남 {dev:.3f}) — "
                     "셀을 잘못 줬다 (예: 60° 셀을 직교로)")
    twoN = np.rint(2 * N).astype(int)
    if np.any(twoN.sum(axis=1) % 2):
        raise G1Stop(f"셀 벡터 {N.tolist()} 가 fcc 병진이 아니다 (h+k+l 홀수)")
    nfu = abs(np.linalg.det(N)) * 4
    if abs(nfu - nP) > 1e-6:
        raise G1Stop(f"셀의 원시 칸 수 {nfu:.3f} ≠ P 수 {nP}")
    nfu = int(round(nfu))
    if len(iA) != 6 * nfu:
        raise G1Stop(f"음이온 {len(iA)} 개 ≠ 6 × {nfu} f.u.")

    # ── 방향 s 와 원점: P 0 에 이상 P 를 놓고, 짝 (P + 음이온) 의 평균 변위로 원점을 다듬는다 ───────────────────────
    best = None
    for s in (+1, -1):
        c0 = fP_real[0] @ N
        for it in range(3):
            fPi, fAi, cls = ideal_sites(N, c0, s)
            pP, dP, xP = pair_nearest(fP_real, fPi, cell, PAIR_RMAX * a)
            pA, dA, xA = pair_nearest(fA_real, fAi, cell, PAIR_RMAX * a)
            if not (_one_to_one(pP, len(fPi)) and _one_to_one(pA, len(fAi))):
                break
            if it < 2:                                             # 마지막 짝짓기는 마지막 원점 그대로 쓴다
                c0 = c0 + ((np.concatenate([xP, xA]).mean(axis=0)) @ inv) @ N
        else:
            rms = float(np.sqrt(np.mean(np.concatenate([dP, dA]) ** 2)))
            if best is None or rms < best["rms"]:
                best = dict(s=s, c0=c0, fPi=fPi, fAi=fAi, cls=cls, pP=pP, pA=pA, dA=dA, dP=dP, rms=rms)
    if best is None:
        raise G1Stop("음이온 (또는 P) 과 이상 자리의 짝짓기가 1 대 1 이 아니다 — 두 방향 (s = ±1) 모두 "
                     "(셀을 잘못 줬거나 음이온이 제자리를 떠났다)")
    s, fPi, fAi, cls, pA, pP = best["s"], best["fPi"], best["fAi"], best["cls"], best["pA"], best["pP"]
    ideal_to_atom = np.empty(len(fAi), int)
    ideal_to_atom[pA] = iA                                         # 이상 자리 → 실제 음이온 원자 번호
    idealP_to_atom = np.empty(len(fPi), int)
    idealP_to_atom[pP] = iP

    # ── 라벨: 실제 구조의 P 배위 기하 · 이상 자리 종류와 같아야 한다 ──────────────────────────────────────────────
    labels, bonded = p_coordination_labels(fA_real, fP_real, cell, a)
    for k, (lab, j) in enumerate(zip(labels, pA)):
        if lab is None:
            raise G1Stop(f"음이온 원자 {iA[k]} ({sym[iA[k]]}) 를 P 배위 기하로 못 가렸다 "
                         "(결합 P 1 개도 · 둘레 P 6 개 팔면체도 · 4 개 사면체도 아니다)")
        if lab != cls[j]:
            raise G1Stop(f"음이온 원자 {iA[k]} 의 P 배위 라벨 {lab} ≠ 짝지은 이상 자리 종류 {cls[j]}")
        if lab == "16e" and sym[iA[k]] != "S":
            raise G1Stop(f"P 에 결합한 음이온 원자 {iA[k]} 가 S 가 아니다 ({sym[iA[k]]})")
    ps4 = {}
    for k, (lab, bp) in enumerate(zip(labels, bonded)):
        if lab == "16e":
            ps4.setdefault(int(iP[bp[0]]), []).append(int(iA[k]))
    if sorted(ps4) != sorted(int(x) for x in iP) or any(len(v) != 4 for v in ps4.values()):
        raise G1Stop(f"PS₄ 가 온전하지 않다 (P 마다 결합 S 4 개여야 한다): { {p: len(v) for p, v in ps4.items()} }")

    # ── 사면체: 이상 틀에서 ────────────────────────────────────────────────────────────────────────────────
    tets = build_tetrahedra(fAi, cell, a)
    vol = 0.0
    for tv in tets:
        X = _vert_cart(fAi, tv, cell)
        vol += abs(np.linalg.det(X[1:] - X[0])) / 6.0
        e = max(np.linalg.norm(X[i] - X[j]) for i in range(4) for j in range(i + 1, 4))
        if e > TCP_EDGE_MAX * a:
            raise G1Stop(f"이상 틀 사면체 모서리 {e:.3f} Å > {TCP_EDGE_MAX} a — 사면체 밀쌓기가 아니다")
    if abs(vol - V) > 1e-6 * V:
        raise G1Stop(f"사면체 부피 합 {vol:.4f} ≠ 셀 부피 {V:.4f} Å³ — 빈틈 · 겹침이 있다")
    faces = {}
    for t, tv in enumerate(tets):
        for drop in range(4):
            faces.setdefault(_face_key([tv[j] for j in range(4) if j != drop]), []).append(t)
    if any(len(v) != 2 for v in faces.values()):
        raise G1Stop("어떤 면이 사면체 둘에 공유되지 않는다 — 주기 이미지 처리가 틀렸다")

    def neighbor(t, face):
        a_, b_ = faces[_face_key(face)]
        return b_ if a_ == t else a_

    # ── 형 매기기 ──────────────────────────────────────────────────────────────────────────────────────────
    comp = []
    for tv in tets:
        c = {k: 0 for k in CLASSES}
        for i, _ in tv:
            c[cls[i]] += 1
        comp.append((c["16e"], c["4a"], c["4d"]))
    ttype = [None] * len(tets)
    holder = {}
    for t, tv in enumerate(tets):
        X = _vert_cart(fAi, tv, cell)
        cen = X.mean(axis=0) @ inv
        vec, _ = min_image(fPi - cen, cell, 0.6 * a)
        k = int(np.argmin(np.linalg.norm(vec, axis=1)))
        inside = bool(np.all(_bary(X.mean(axis=0) + vec[k], X) > 1e-9))
        if inside:
            if comp[t] != (4, 0, 0):
                raise G1Stop(f"P 를 품은 사면체 {t} 의 꼭짓점이 16e 넷이 아니다 ({comp[t]})")
            ttype[t] = 0
            holder.setdefault(k, []).append(t)
        elif comp[t] == (4, 0, 0):
            ttype[t] = 3
        elif comp[t] == (3, 1, 0):
            ttype[t] = 4
        elif comp[t] == (3, 0, 1):
            ttype[t] = 1
        elif comp[t] == (2, 1, 1):
            ttype[t] = "A2B2"
        else:
            raise G1Stop(f"사면체 {t} 의 꼭짓점 묶음 (16e, 4a, 4d) = {comp[t]} 은 형 표에 없다")
    if sorted(holder) != list(range(len(fPi))) or any(len(v) != 1 for v in holder.values()):
        raise G1Stop("P 하나가 사면체 정확히 하나에 들어 있지 않다")
    for kP, (t,) in holder.items():                                    # 실제 PS₄ = 형 0 꼭짓점
        verts = sorted(int(ideal_to_atom[i]) for i, _ in tets[t])
        if verts != sorted(ps4[int(idealP_to_atom[kP])]):
            raise G1Stop(f"형 0 사면체 {t} 의 꼭짓점 {verts} ≠ 그 P 의 실제 결합 S {sorted(ps4[int(idealP_to_atom[kP])])}")
    rule_face = {}
    for t, tv in enumerate(tets):
        if ttype[t] != "A2B2":
            continue
        same = []
        for drop in range(4):
            face = [tv[j] for j in range(4) if j != drop]
            nb = neighbor(t, face)
            if comp[nb] == (2, 1, 1):
                same.append(face)
        if len(same) != 3:
            raise G1Stop(f"사면체 {t} (16e 2 + 4a + 4d) 가 같은 묶음 이웃과 공유하는 면이 3 이 아니다 ({len(same)})")
        one = [f for f in same if sum(cls[i] != "16e" for i, _ in f) == 1]
        if len(one) != 1:
            raise G1Stop(f"사면체 {t}: 같은 묶음 공유면 셋 중 자유 음이온이 하나뿐인 면이 {len(one)} 개 (1 이어야 한다)")
        free = [cls[i] for i, _ in one[0] if cls[i] != "16e"][0]
        ttype[t] = 5 if free == "4d" else 2                            # 4d 를 품으면 형 5 · 4a 를 품으면 형 2
        rule_face[t] = one[0]
    for t, f in rule_face.items():                                     # 쌍은 같은 형 · 같은 면이어야 한다
        nb = neighbor(t, f)
        if nb not in rule_face or ttype[nb] != ttype[t] or _face_key(rule_face[nb]) != _face_key(f):
            raise G1Stop(f"공유면 규칙의 쌍이 맞지 않는다 (사면체 {t} ↔ {nb})")

    counts = tuple(int(sum(1 for x in ttype if x == k)) for k in TYPES)
    expect = tuple(c * nfu for c in PER_FU)
    if system is not None and CARD_SYSTEMS[system]["G1"] != expect:
        raise G1Stop(f"{system}: f.u. {nfu} 의 기대 셈 {expect} ≠ 카드 {CARD_SYSTEMS[system]['G1']}")
    if counts != expect:
        raise G1Stop(f"G1 사면체 셈 (형 0–5) {counts} ≠ 카드 {expect} (합 {sum(counts)} ≠ {sum(expect)})")

    # ── 24g = 형 5 쌍 공유면 (꼭짓점 16e 2 + 4d 1) ─────────────────────────────────────────────────────────────
    seen, faces24 = set(), []
    for t, f in rule_face.items():
        if ttype[t] != 5 or _face_key(f) in seen:
            continue
        seen.add(_face_key(f))
        X = _vert_cart(fAi, f, cell)
        faces24.append({"atoms": [int(ideal_to_atom[i]) for i, _ in f],
                        "ref_frac": (X.mean(axis=0) @ inv).tolist(),
                        "ideal_vert_frac": [(fAi[i] + np.array(sh)).tolist() for i, sh in f],
                        "tets": sorted([t, neighbor(t, f)])})
    if len(faces24) * 2 != counts[5]:
        raise G1Stop(f"24g 면 {len(faces24)} 개 ≠ 형 5 {counts[5]} / 2")
    ref24 = np.array([f["ref_frac"] for f in faces24])
    ia, ib, _, _, r = pairs_within(ref24, ref24, cell, 2 * max(R24_ALL) + 1e-6)
    if np.any((r > 1e-6) | (ia != ib)):
        raise G1Stop("24g 자리 둘이 2 × r 안에 있다 — q(r) 의 '가장 가까운 24g' 가 하나로 안 정해진다")

    tet_out = []
    for t, tv in enumerate(tets):
        X = _vert_cart(fAi, tv, cell)
        tet_out.append({"type": int(ttype[t]),
                        "atoms": [int(ideal_to_atom[i]) for i, _ in tv],
                        "ref_frac": (X.mean(axis=0) @ inv).tolist(),
                        "ideal_vert_frac": [(fAi[i] + np.array(sh)).tolist() for i, sh in tv]})
    lab_by_atom = {int(iA[k]): labels[k] for k in range(len(iA))}
    free_cl = {c: sum(1 for k in range(len(iA)) if labels[k] == c and sym[iA[k]] == "Cl") for c in ("4a", "4d")}
    return {
        "G1": {"pass": True, "counts_type0_5": list(counts), "expected_type0_5": list(expect),
               "total": int(sum(counts)), "card_total": CARD_SYSTEMS[system]["total"] if system else None},
        "n_fu": nfu, "a_A": a, "orientation_s": int(s), "cell_in_cubic_units": N.tolist(),
        "cell_halfint_max_dev": dev,
        "pairing": {"one_to_one": True, "anion_max_disp_A": float(best["dA"].max()),
                    "anion_rms_disp_A": float(np.sqrt(np.mean(best["dA"] ** 2))),
                    "P_max_disp_A": float(best["dP"].max())},
        "labels": {"by_atom": lab_by_atom,
                   "counts": {c: int(sum(1 for x in labels if x == c)) for c in CLASSES},
                   "Cl_on": free_cl, "note": "4a = 둘레 P 6 개 팔면체 · 4d = 둘레 P 4 개 사면체 (Morgan 설정의 4c)"},
        "tiling": {"n_tetrahedra": len(tets), "volume_sum_A3": vol, "cell_volume_A3": V, "n_faces": len(faces)},
        "face_pairs": sorted(sorted(v) for v in faces.values()),
        "tetrahedra": tet_out,
        "faces_24g": faces24,
        "ideal_anion_frac_by_atom": {int(ideal_to_atom[j]): fAi[j].tolist() for j in range(len(fAi))},
    }


# ═══════════════════════════════════════════ site-analysis · q(r) · 게이트 ════════════════════════════════════
def _check_env():
    from importlib.metadata import version, PackageNotFoundError
    try:
        sa = version("site-analysis")
    except PackageNotFoundError:
        raise SystemExit(f"⛔ G0: site-analysis 가 없다 — 분석 전용 env (Python {'.'.join(map(str, PYTHON_PIN))} · "
                         f"site-analysis=={SITE_ANALYSIS_PIN}) 에서 돌린다")
    if tuple(sys.version_info[:2]) != PYTHON_PIN:
        raise SystemExit(f"⛔ G0: Python {platform.python_version()} — 카드의 분석 env 는 {'.'.join(map(str, PYTHON_PIN))} 이다 "
                         "(uma env (3.11) 도 · 다른 판도 아니다)")
    if sa != SITE_ANALYSIS_PIN:
        raise SystemExit(f"⛔ G0: site-analysis {sa} ≠ {SITE_ANALYSIS_PIN} (카드가 고정) — 다른 판으로 내지 않는다")


def _versions():
    """G0 기록용 판. numba 는 site-analysis 의 선택 백엔드라 (있으면 다른 코드 경로) 있는지까지 적는다."""
    from importlib.metadata import version, PackageNotFoundError
    out = {"python": platform.python_version()}
    for name, keys in (("site-analysis", ("site-analysis",)), ("numpy", ("numpy",)), ("scipy", ("scipy",)),
                       ("pymatgen", ("pymatgen", "pymatgen-core")), ("numba", ("numba",))):
        v = None
        for k in keys:
            try:
                v = version(k)
                break
            except PackageNotFoundError:
                continue
        out[name] = v
    return out


def _structures(sym, frames, cell):
    from pymatgen.core import Lattice, Structure
    lat = Lattice(np.asarray(cell, float))
    species = [str(x) for x in sym]
    return [Structure(lat, species, np.asarray(p, float), coords_are_cartesian=True) for p in frames]


def _tet_vertices_now(frac_all, atoms, ideal_vert_frac, cell, a):
    """한 프레임만 볼 때의 꼭짓점 순간 위치 (Cartesian · atoms 모양 + 3) = 이상 꼭짓점 (이미지 포함) + (실제 − 이상) 의
    가장 짧은 이미지. 음이온이 이상 자리에서 가장 짧은 격자 벡터의 절반 (modelc 3.5 Å) 안에 있을 때만 맞다 — 궤적에서는
    골격 표류가 그 여유를 먹으므로 TrackedVertices (프레임 0 대비 + 이어진 변위) 를 쓴다 (selftest 의 한 프레임 기하용)."""
    iv = np.asarray(ideal_vert_frac, float)
    v, _ = min_image(np.asarray(frac_all, float)[np.asarray(atoms, int)] - iv, cell, 0.45 * a)
    return iv @ np.asarray(cell, float) + v


def track_framework(sym, frames, cell, idx=None):
    """골격 원자 (Li 아닌 것) 의 이어진 변위 (프레임 0 기준 · Cartesian · (nF, nAtoms, 3) · Li 줄은 0) 와 골격 무게중심
    표류 (nF, 3). 프레임 사이 이동을 가장 짧은 이미지로 이어 붙인다 — 골격 전체가 표류해도 (Langevin 의 계 질량중심 /
    종 사이 표류 · fixcm 이 없으면 200 ps 에 10 Å 넘게) 이미지가 안 흔들린다. 감싼 궤적 (경계에서 한 칸 점프) 도 같다.
    한 프레임에 가장 짧은 격자 벡터의 STEP_MAX_LMIN 배 넘게 움직인 골격 원자가 있으면 GateStop (G2) — 이어 붙일 수 없다.
    idx 를 주면 그 원자만 따라간다 (sym 없이 · 진단 함수가 꼭짓점 원자만 볼 때)."""
    cell = np.asarray(cell, float)
    inv = np.linalg.inv(cell)
    fw = np.where(np.asarray(sym) != "Li")[0] if idx is None else np.unique(np.asarray(idx, int))
    F = np.asarray(frames, float)[:, fw] @ inv
    lim = STEP_MAX_LMIN * shortest_lattice_vector(cell)
    disp = np.zeros((len(F), np.asarray(frames[0]).shape[0], 3))
    acc = np.zeros((len(fw), 3))
    for k in range(1, len(F)):
        v, _ = min_image(F[k] - F[k - 1], cell, lim)
        step = float(np.linalg.norm(v, axis=1).max()) if len(fw) else 0.0
        if step > lim:
            raise GateStop("G2", f"골격 원자가 프레임 {k - 1}→{k} 에 {step:.2f} Å 움직였다 (> {lim:.2f} Å) — 이어 따라갈 수 "
                                 "없다 (저장 간격이 다르거나 골격이 흐른다)", {"failed_at_frame": k})
        acc = acc + v
        disp[k, fw] = acc
    drift = disp[:, fw].mean(axis=1) if len(fw) else np.zeros((len(F), 3))
    return {"disp": disp, "drift": drift, "fw": fw}


def mean_structure(frames, trk):
    """골격 표류를 뺀 시간 평균 위치 (프레임 0 의 골격 무게중심 기준) — 짝짓기 · 라벨 (build_frame) 용. Li 줄은 프레임 0.
    한 프레임 (600–1000 K) 으로 짝지으면 열 잡음에 P–P 이웃 · P 배위 판정이 흔히 멈춘다 (selftest 3b) — 평균은 V0 같은
    정적 구조에 가깝다. 사면체 꼭짓점은 여전히 매 프레임 순간 위치다 (카드 A_형_매기기 ①)."""
    out = np.array(frames[0], float, copy=True)
    fw = trk["fw"]
    rel = trk["disp"][:, fw] - trk["drift"][:, None, :]
    out[fw] = out[fw] + rel.mean(axis=0)
    return out


class TrackedVertices:
    """꼭짓점 묶음 (원자 번호 (..., n) · 이상 꼭짓점 분율 (..., n, 3)) 의 프레임별 순간 위치 (Cartesian) = 이상 꼭짓점 +
    프레임 0 의 이상 대비 변위 (가장 짧은 이미지 · 정적 + 열 ≲ 2 Å) + 그 원자의 이어진 변위 (track_framework)."""

    def __init__(self, frame0, trk, atoms, ideal_vert_frac, cell, a):
        cell = np.asarray(cell, float)
        self.at = np.asarray(atoms, int)
        iv = np.asarray(ideal_vert_frac, float)
        f0 = np.asarray(frame0, float) @ np.linalg.inv(cell)
        d0, _ = min_image(f0[self.at] - iv, cell, 0.45 * a)
        self.base = iv @ cell + d0
        self.disp = trk["disp"]

    def __call__(self, k):
        return self.base + self.disp[k][self.at]


def _vertex_images_differ(sa_vertex_frac, want_cart, cell, atol=1e-4):
    """site-analysis 가 펼친 꼭짓점 (셀 분율 · (T, 4, 3)) 과 틀이 기대하는 꼭짓점 (Cartesian · (T, 4, 3)) 을 꼭짓점 0
    에서 본 벡터로 댄다 (site-analysis 는 펼친 뒤 통째로 셀 단위 이동을 한다). 이미지가 다르면 차가 격자 벡터다.
    다른 사면체 번호 배열을 돌려준다."""
    sa = np.asarray(sa_vertex_frac, float) @ np.asarray(cell, float)
    want = np.asarray(want_cart, float)
    d = (sa - sa[:, :1]) - (want - want[:, :1])
    return np.where(np.abs(d).max(axis=(1, 2)) > atol)[0]


def run_site_analysis(sym, frames, cell, frame, rc, structures=None, trk=None, _image_defence=True):
    """site-analysis 1.11.0 다면체 자리 (형 = 라벨) · commitment r_c. 반환: committed, geometric (F, nLi) · −1 = 없음.
    꼭짓점 = 짝지은 음이온 원자 (매 프레임 순간 위치) · reference centre = 이상 사면체 무게중심 (셀 분율).
    꼭짓점 이미지: site-analysis 는 처음 (그리고 한 번에 0.3 분율 넘게 움직였을 때) 꼭짓점을 기준 중심에 가장 가까운
    이미지로 펼치고 (PolyhedralSite._unwrap) 그 뒤로는 이어서 따라간다. 얇은 60° 셀에서는 그 여유가 0.55–0.88 Å 라
    열 운동에 뒤집힌다 → ① 이 Trajectory 의 자리마다 _unwrap 을 갈아 끼워 이미지를 이 도구가 이어 붙인 위치
    (TrackedVertices · 골격 표류에 안 흔들린다) 에 맞추고 ② 매 프레임 모든 자리의 꼭짓점을 읽고 ③ 그 위치와 대조한다
    (두 추적이 갈리면 G2 멈춤). ①은 site-analysis 1.11.0 의 비공개 메서드에 기댄다 — 판이 바뀌면 ③ 이 먼저 잡는다.
    trk 를 안 주면 여기서 track_framework 를 돈다.
    _image_defence=False 는 selftest 의 음성 시연 전용 (①–③ 없이 site-analysis 그대로) — 판독에 쓰지 않는다."""
    from pymatgen.core import Lattice, Structure
    from site_analysis.atom import Atom
    from site_analysis.polyhedral_site import PolyhedralSite
    from site_analysis.site import Site
    from site_analysis.trajectory import Trajectory

    Site.reset_index()
    sites = [PolyhedralSite(vertex_indices=t["atoms"], label=f"type{t['type']}",
                            reference_center=np.asarray(t["ref_frac"], float)) for t in frame["tetrahedra"]]
    if [st.index for st in sites] != list(range(len(sites))):
        raise G1Stop("site-analysis 자리 번호가 사면체 번호와 다르다")
    li = [int(i) for i in np.where(np.asarray(sym) == "Li")[0]]
    atoms = [Atom(index=i, species_string="Li") for i in li]
    # TrajectoryBuilder.with_existing_sites 는 같은 꼭짓점 원자 묶음을 '중복' 으로 거른다 — 얇은 셀에서는 이미지만 다른
    # 두 사면체가 같은 원자 넷을 가질 수 있어서, Trajectory 를 직접 만들고 공유면을 이상 틀 기하로 찾게 한다.
    traj = Trajectory(sites=sites, atoms=atoms, commitment_radius=rc)
    species = [str(x) for x in sym]
    lat = Lattice(np.asarray(cell, float))
    ref_frac = np.asarray(frames[0], float) @ np.linalg.inv(cell)
    for j, f in frame["ideal_anion_frac_by_atom"].items():         # 공유면은 이상 틀 기하에서 찾는다
        ref_frac[int(j)] = f
    traj.find_shared_faces(Structure(lat, species, ref_frac))
    got = sorted(sorted(fc.site_indices) for fc in traj.shared_faces())
    if got != frame["face_pairs"]:
        raise G1Stop(f"site-analysis 공유면 ({len(got)}) 이 틀의 면 ({len(frame['face_pairs'])}) 과 다르다")
    for t, st in enumerate(sites):                                    # site-analysis 가 고른 꼭짓점 이미지 = 틀
        uw = st._unwrapped_vertex_coords(ref_frac, lat.matrix)
        want = np.asarray(frame["tetrahedra"][t]["ideal_vert_frac"])
        if not np.allclose((uw - uw[0]) @ cell, (want - want[0]) @ cell, atol=1e-6):
            raise G1Stop(f"site-analysis 가 사면체 {t} 의 꼭짓점을 다른 이미지로 펼쳤다")
    if structures is None:
        structures = _structures(sym, frames, cell)
    if trk is None:
        trk = track_framework(sym, frames, cell)
    verts = TrackedVertices(frames[0], trk, [t["atoms"] for t in frame["tetrahedra"]],
                            [t["ideal_vert_frac"] for t in frame["tetrahedra"]], cell, frame["a_A"])
    cur = {"X": verts(0)}
    inv_c = np.linalg.inv(np.asarray(cell, float))

    def tracked_unwrap(site, frac_coords, lattice_matrix):            # ① PolyhedralSite._unwrap 과 같은 꼴을 돌려준다
        fc = np.asarray(frac_coords, float)
        wrapped = fc - np.floor(fc)
        shifts = np.rint(cur["X"][site.index] @ inv_c - wrapped).astype(np.int64)
        un = wrapped + shifts
        return wrapped, un - np.floor(un.min(axis=0)), shifts

    for st in (sites if _image_defence else ()):
        st._unwrap = types.MethodType(tracked_unwrap, st)
    for k, st in enumerate(structures):
        cur["X"] = verts(k)
        try:
            traj.append_timestep(st, t=k)
            if not _image_defence:
                continue
            sa_v = np.array([s.vertex_coords for s in sites])          # ② 모든 자리를 이 프레임으로
        except (RuntimeError, ValueError) as err:
            raise GateStop("G2", f"site-analysis 가 프레임 {k} 를 못 넘겼다: {err}", {"failed_at_frame": k}) from err
        bad = _vertex_images_differ(sa_v, cur["X"], cell)
        if bad.size:                                                  # ③ 틀과 대조 — 어긋나면 그 사면체는 카드의 것이 아니다
            raise GateStop("G2", f"site-analysis 가 프레임 {k} 에서 사면체 {bad[:5].tolist()} 의 꼭짓점을 틀과 다른 "
                                 "주기 이미지로 잡았다 (얇은 셀 이미지 뒤집힘)",
                           {"failed_at_frame": k, "tetrahedra": bad.tolist()})

    def arr(rows):
        return np.array([[-1 if x is None else int(x) for x in row] for row in rows], int)

    return arr(traj.atoms_trajectory), arr(traj.geometric_trajectory)


def type_fractions(assign, ttype):
    """Li-프레임 배정 (−1 = 없음) → 형별 개수 (0–5) 와 분모 (전체 Li-프레임)."""
    assign = np.asarray(assign)
    tot = int(assign.size)
    ok = assign[assign >= 0]
    cnt = np.bincount(np.asarray(ttype)[ok], minlength=6) if ok.size else np.zeros(6, int)
    return [int(x) for x in cnt], tot


def g2_gate(geometric):
    """G2: 배정된 Li-프레임 ≥ 99.9 % — **기하 배정** (그 프레임에 Li 가 실제로 든 사면체) 으로 잰다.
    commitment 배정은 마지막 자리를 들고 가서 빈틈을 숨긴다 (카드 §3 빈틈: 배정 못 된 Li-프레임 몫을 G2 로 잰다)."""
    g = np.asarray(geometric)
    n_ok, tot = int((g >= 0).sum()), int(g.size)
    frac = Fraction(n_ok, tot) if tot else Fraction(0)
    return {"pass": bool(tot and frac >= G2_MIN), "assigned": n_ok, "total": tot, "fraction": float(frac),
            "threshold": float(G2_MIN), "measured_on": "geometric (site-analysis geometric_trajectory)"}


def g3_gate(committed_by_rc, geometric, ttype):
    """G3: 형 0 (PS₄ 안) 점유 = 0 — r_c 셋의 commitment 배정과 기하 배정 **모두**에서 0 이어야 한다."""
    t = np.asarray(ttype)
    vals = {}
    for rc, c in committed_by_rc.items():
        c = np.asarray(c)
        vals[f"committed_rc_{rc}"] = int(((c >= 0) & (t[np.clip(c, 0, None)] == 0)).sum())
    g = np.asarray(geometric)
    vals["geometric"] = int(((g >= 0) & (t[np.clip(g, 0, None)] == 0)).sum())
    return {"pass": all(v == 0 for v in vals.values()), "type0_li_frames": vals}


def g4_gate(committed_main, ttype, n_half):
    """G4: 같은 런의 앞 반 · 뒤 반 (프레임 [0, n_half) · [n_half, 2 n_half) — 이어진 시간 구간) 의 p_5 · p_2 차 ≤ 0.05."""
    c = np.asarray(committed_main)
    if c.shape[0] != 2 * n_half:
        raise ValueError(f"G4 반쪽 {n_half} 프레임 × 2 ≠ 궤적 {c.shape[0]} 프레임")
    halves = []
    for part in (c[:n_half], c[n_half:]):
        cnt, tot = type_fractions(part, ttype)
        halves.append({k: Fraction(cnt[k], tot) for k in (5, 2)})
    d5, d2 = abs(halves[0][5] - halves[1][5]), abs(halves[0][2] - halves[1][2])
    return {"pass": bool(d5 <= G4_MAX and d2 <= G4_MAX),
            "p5_halves": [float(h[5]) for h in halves], "p2_halves": [float(h[2]) for h in halves],
            "dp5": float(d5), "dp2": float(d2), "threshold": float(G4_MAX)}


def q24(sym, frames, cell, frame, radii, min_stay=MIN_STAY_FRAMES, trk=None):
    """24g 근방 체류: Li 가 형 5 쌍 공유면 (순간 음이온 위치) 중심에서 r 안에 **같은 24g 에 연속 min_stay 프레임 이상**
    있었던 Li-프레임 / 전체 Li-프레임. 한 프레임짜리 스파이크는 뺀다 (카드 B_24g_근방)."""
    cell = np.asarray(cell, float)
    inv = np.linalg.inv(cell)
    li = np.where(np.asarray(sym) == "Li")[0]
    if trk is None:
        trk = track_framework(sym, frames, cell)
    verts = TrackedVertices(frames[0], trk, [f["atoms"] for f in frame["faces_24g"]],
                            [f["ideal_vert_frac"] for f in frame["faces_24g"]], cell, frame["a_A"])
    rmax = max(radii)
    nF, nL = len(frames), len(li)
    near = np.full((nF, nL), -1)
    dist = np.full((nF, nL), np.inf)
    for t, p in enumerate(frames):
        fr = np.asarray(p, float) @ inv
        cen = verts(t).mean(axis=1) @ inv                              # 순간 꼭짓점 무게중심 (분율 · 표류 따라감)
        d, _ = min_image(fr[li][:, None, :] - cen[None, :, :], cell, rmax)
        r = np.linalg.norm(d, axis=-1)
        k = r.argmin(axis=1)
        near[t], dist[t] = k, r[np.arange(nL), k]
    out = {}
    for rr in radii:
        lab = np.where(dist <= rr, near, -1)
        kept = 0
        for j in range(nL):
            col = lab[:, j]
            t = 0
            while t < nF:
                if col[t] < 0:
                    t += 1
                    continue
                u = t
                while u + 1 < nF and col[u + 1] == col[t]:
                    u += 1
                if u - t + 1 >= min_stay:
                    kept += u - t + 1
                t = u + 1
        out[rr] = (int(kept), int(nF * nL))
    return out


# ═══════════════════════════════════════════ 궤적 읽기 · 기록 ══════════════════════════════════════════════════
def _species_per_frame(path):
    """프레임마다 원소 열 — read_traj 는 첫 프레임 원소만 돌려주므로 순서가 바뀌면 조용히 틀린다. 따로 본다.
    머리줄도 여기서 본다: read_traj 는 열 이름을 안 묻고 1–3 열을 좌표로 읽는다 (species 다음 pos 여야 맞다)."""
    seqs = []
    with open(path) as fh:
        while True:
            head = fh.readline()
            if not head:
                break
            if not head.strip():
                continue
            n = int(head.split()[0])
            com = fh.readline()
            if "Properties=species:S:1:pos:R:3" not in com:
                raise SystemExit(f"⛔ {path}: 프레임 {len(seqs)} 의 Properties 가 species:S:1:pos:R:3 로 시작하지 않는다")
            if 'Lattice="' not in com:
                raise SystemExit(f"⛔ {path}: 프레임 {len(seqs)} 에 Lattice= 가 없다 — 셀을 모른다")
            rows = [fh.readline() for _ in range(n)]
            if any(not r.strip() for r in rows):
                raise SystemExit(f"⛔ {path}: 프레임 {len(seqs)} 이 잘렸다 (원자 줄 {n} 개가 다 있지 않다)")
            seqs.append(tuple(r.split()[0] for r in rows))
    return seqs


def read_trajectory(path):
    seqs = _species_per_frame(path)                                   # 머리줄 · 잘림 · 원소 순서를 먼저 본다
    sym, pos, cells = read_traj(str(path))
    if len(seqs) != len(pos) or any(s != tuple(sym) for s in seqs):
        raise SystemExit(f"⛔ {path}: 프레임마다 원자 순서 · 수가 같지 않다 — 이 도구는 못 다룬다")
    if not np.allclose(cells, cells[0], atol=1e-8):
        raise SystemExit(f"⛔ {path}: 셀이 프레임마다 다르다 (NPT?) — 이 도구는 NVT 궤적만 다룬다")
    if not np.all(np.isfinite(pos)):
        raise SystemExit(f"⛔ {path}: 좌표에 NaN/inf 가 있다")
    return sym, pos, cells[0]


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git(*args):
    try:
        return subprocess.run(["git", "-C", str(HERE), *args], capture_output=True, text=True, timeout=20,
                              check=True).stdout.strip()
    except Exception:                                                 # noqa: BLE001 — git 이 없으면 기록만 비운다
        return None


def tool_record():
    me, dep = Path(__file__).resolve(), Path(_ajs.__file__).resolve()
    dirty = _git("status", "--porcelain", "--", str(me), str(dep))
    return {"path": str(me), "sha256": _sha256(me), "git_head": _git("rev-parse", "HEAD"),
            "git_last_commit_for_tool": _git("log", "-1", "--format=%H", "--", str(me)) or None,
            "git_dirty": None if dirty is None else bool(dirty),
            "reader": {"path": str(dep), "sha256": _sha256(dep), "function": "aimd_jump_stats.read_traj"}}


def _frame_summary(fr):
    """기록용 틀 요약 — 원자별 라벨 · 사면체 (형 · 꼭짓점 원자) · 24g 면 원자까지 (감사용 · 좌표는 뺀다)."""
    return {k: fr[k] for k in ("G1", "n_fu", "a_A", "orientation_s", "cell_in_cubic_units", "cell_halfint_max_dev",
                               "pairing", "tiling", "labels")} | {
        "tetrahedra": [{"type": t["type"], "atoms": t["atoms"]} for t in fr["tetrahedra"]],
        "faces_24g": [{"atoms": f["atoms"], "tets": f["tets"]} for f in fr["faces_24g"]]}


def inverted_tetrahedra(frames, cell, frame, trk=None):
    """진단 (게이트 아님): 프레임마다 순간 꼭짓점으로 뒤집힌 (부호가 이상 틀과 반대인) 사면체 수.
    뒤집히면 분할이 겹침 + 빈틈이 된다 — G2 는 빈틈 (배정 없음) 만 재고, site-analysis 는 처음 맞는 자리에 배정하므로
    겹침은 G2 에 안 보인다. 그래서 이 수를 따로 적는다."""
    cell = np.asarray(cell, float)
    at = np.array([t["atoms"] for t in frame["tetrahedra"]], int)                 # (T, 4)
    iv = np.array([t["ideal_vert_frac"] for t in frame["tetrahedra"]], float)     # (T, 4, 3)
    X0 = iv @ cell
    s0 = np.sign(np.linalg.det(X0[:, 1:] - X0[:, :1]))
    if trk is None:
        trk = track_framework(None, frames, cell, idx=at.ravel())
    verts = TrackedVertices(frames[0], trk, at, iv, cell, frame["a_A"])
    per = []
    for k in range(len(frames)):
        X = verts(k)
        per.append(int((np.sign(np.linalg.det(X[:, 1:] - X[:, :1])) != s0).sum()))
    per = np.array(per)
    return {"tet_frames_inverted": int(per.sum()), "frames_with_any": int((per > 0).sum()), "n_frames": len(per),
            "note": "진단 · 게이트 아님 — G2 는 빈틈만 잰다 · 뒤집힌 사면체의 겹침은 이 수로만 보인다"}


def stop_gates(committed, geometric, ttype):
    """G2 (기하 배정률) · G3 (형 0 점유) — 못 지나면 GateStop (판독 금지). 지나면 두 게이트 값."""
    g2 = g2_gate(geometric)
    if not g2["pass"]:
        bad = np.argwhere(np.asarray(geometric) < 0)[:10].tolist()
        raise GateStop("G2", f"G2: 배정된 Li-프레임 {g2['assigned']}/{g2['total']} = {g2['fraction']:.5f} < 99.9 %",
                       {"G2": g2, "first_unassigned_frame_li": bad})
    g3 = g3_gate(committed, geometric, ttype)
    if not g3["pass"]:
        raise GateStop("G3", f"G3: 형 0 (PS₄ 안) 점유가 0 이 아니다 {g3['type0_li_frames']} — 정의 오류", {"G3": g3})
    return g2, g3


def _num(x):
    try:
        return None if x is None else float(x)
    except (TypeError, ValueError):
        return None


def card_settings_check(system, traj_path, n_frames, save_fs, sidecar, run_meta):
    """카드 1b MD 줄 · §6 ('저장 간격 · 생산 길이 · 시드' 가 다르면 그 런은 비교에서 뺀다) 을 런 기록과 댄다.
    sidecar = 궤적 옆 aimd_results.json · run_meta = 세 단계 위 run_meta.json (드라이버 배치 <OUT>/s<N>/d0.00_cfg0/T<K>/).
    다르면 mismatches (→ excluded) · 기록이 없어 못 보면 unverified (못 봄 ≠ 다름 — excluded 로 만들지 않는다).
    halves_100ps = G4 의 '앞 · 뒤 100 ps' 가 정의되는가 (저장 100 fs · 2,000 프레임)."""
    mis, unv, seen = [], [], {}

    def cmp(key, have, want, src, ok=None):
        seen[key] = {"have": have, "want": want, "source": src}
        if have is None:
            unv.append(f"{key} ({src})")
        elif not (ok(have) if ok else have == want):
            mis.append(f"{key} = {have} ≠ 카드 {want} ({src})")

    p = Path(traj_path)
    cmp("save_fs", _num(save_fs), CARD_SAVE_FS, "aimd_results.json · --save_fs")
    cmp("n_frames", int(n_frames), CARD_FRAMES, "traj.xyz")
    sc = sidecar if sidecar is not None else {}
    src = "aimd_results.json" if sidecar is not None else "aimd_results.json 없음"
    cmp("prod_ps", _num(sc.get("prod_ps")), CARD_PROD_PS, src)
    cmp("dt_fs", _num(sc.get("dt_fs")), CARD_DT_FS, src)
    t_dir = p.parent.name[1:] if p.parent.name[:1] == "T" and p.parent.name[1:].isdigit() else None
    T = _num(sc.get("T_K"))
    if T is None and t_dir is not None:
        T, src_T = float(t_dir), "경로 T<K>"
    else:
        src_T = src
    cmp("T_K", T, list(CARD_T_K), src_T, ok=lambda v: v in CARD_T_K)
    if T is not None and t_dir is not None and float(t_dir) != T:
        mis.append(f"T_K: 경로 T{t_dir} ≠ aimd_results.json {T:g}")
    rm = run_meta if run_meta is not None else {}
    src = "run_meta.json" if run_meta is not None else "run_meta.json 없음"
    seed = rm.get("seed")
    s_dir = p.parent.parent.parent.name
    s_dir = int(s_dir[1:]) if s_dir[:1] == "s" and s_dir[1:].isdigit() else None
    if seed is None and s_dir is not None:
        seed, src_s = s_dir, "경로 s<N>"
    else:
        src_s = src
    cmp("seed", None if seed is None else int(seed), list(CARD_SEEDS), src_s, ok=lambda v: v in CARD_SEEDS)
    if seed is not None and s_dir is not None and int(seed) != s_dir:
        mis.append(f"seed: 경로 s{s_dir} ≠ run_meta.json {seed}")
    cmp("run_meta.prod_ps", _num(rm.get("prod_ps")), CARD_PROD_PS, src)
    cmp("equilib_ps", _num(rm.get("equilib_ps")), CARD_EQUIL_PS, src)
    sup = rm.get("supercell")
    cmp("supercell", None if sup is None else [int(x) for x in sup], [1, 1, 1], src)
    cmp("uma_model", rm.get("uma_model"), CARD_UMA, src)
    cmp("label", rm.get("label"), system, src)
    v0 = rm.get("v0_xyz")
    cmp("v0_xyz", None if v0 is None else Path(str(v0)).name, CARD_SYSTEMS[system]["v0"], src)
    temps = rm.get("temperatures")
    if temps is not None and T is not None and T not in [float(x) for x in temps]:
        mis.append(f"T_K {T:g} 가 run_meta.json temperatures {temps} 에 없다")
    cfg = p.parent.parent.name
    if cfg[:1] == "d" and "_cfg" in cfg:
        cmp("disorder_cfg_dir", cfg, CARD_CFG_DIR, "경로 d<무질서>_cfg<번호>")
    else:
        cmp("disorder_cfg_dir", None, CARD_CFG_DIR, "경로가 드라이버 배치가 아니다")
    halves = (_num(save_fs) == CARD_SAVE_FS) and int(n_frames) == CARD_FRAMES
    return {"match": not mis, "mismatches": mis, "unverified": unv, "checked": seen, "halves_100ps": bool(halves),
            "not_checkable": "friction 0.02 · UMA task omat · Langevin NVT — 드라이버가 파일에 안 남긴다 (러너 고정값)"}


def g0_gate(selftest_n, tool):
    """G0 (카드): selftest 통과 (음성 포함) + 도구 결과 전 커밋 (sha 를 결과에). selftest_n = 통과 수 (건너뛰면 None).
    tool = tool_record() — git 이 깨끗하다 (False) 고 말하고 도구 커밋이 있어야 통과 (git 을 못 읽으면 못 지남)."""
    why = []
    if selftest_n is None:
        why.append("selftest 건너뜀 (--skip_selftest)")
    dirty = tool.get("git_dirty")
    if dirty is None:
        why.append("git 으로 도구 · 리더의 커밋 상태를 못 읽었다 (저장소 밖 사본?)")
    elif dirty:
        why.append("도구 · 리더 파일에 커밋 안 된 변경이 있다 (결과 전 커밋이 아니다)")
    if not tool.get("git_last_commit_for_tool"):
        why.append("도구 커밋이 없다")
    return {"pass": not why, "selftest": "건너뜀" if selftest_n is None else f"PASS ({selftest_n})",
            "tool_sha256": tool.get("sha256"), "tool_commit": tool.get("git_last_commit_for_tool"), "why_not": why}


def run_status(g0, settings, g4):
    """런 상태를 한 곳에서 정한다 (G1 · G2 · G3 멈춤은 그 전에 STOP_*). 값은 어느 경우에도 기록에 남는다."""
    if not g0["pass"]:
        return "excluded — G0 못 지남 (" + " · ".join(g0["why_not"]) + ") · 값은 기록 · 비교에서 뺀다"
    if not settings["match"]:
        return "excluded — 카드 설정과 다른 궤적 (카드 §6 · card_settings.mismatches · 값은 기록 · 비교에서 뺀다)"
    if not g4["pass"]:
        return "not_converged — G4 못 지남 (수렴 안 됨 · 값은 기록 · 비교에서 뺀다)"
    tail = (f" · 기록으로 못 본 설정 {len(settings['unverified'])} 개 (card_settings.unverified)"
            if settings["unverified"] else "")
    return "ok — G0–G4 통과 (G5 · G6 은 이 도구 밖)" + tail


def analyse(sym, frames, cell, system, rcs=RC_ALL, radii=R24_ALL):
    """occupancy 의 계산 몸통 (selftest 도 이걸 부른다). G1 · G2 · G3 가 멈추면 G1Stop · GateStop."""
    trk = track_framework(sym, frames, cell)                            # 골격 이어진 변위 (표류 · 감김에 안 흔들린다)
    fr = build_frame(sym, mean_structure(frames, trk), cell, system)   # 짝짓기 · 라벨은 표류 뺀 시간 평균 구조로
    fr["pairing"]["reference"] = f"골격 표류를 뺀 {len(frames)} 프레임 평균 구조 (꼭짓점은 매 프레임 순간 위치)"
    ttype = [t["type"] for t in fr["tetrahedra"]]
    structures = _structures(sym, frames, cell)
    committed, geometric = {}, None
    try:
        for rc in rcs:
            c, g = run_site_analysis(sym, frames, cell, fr, rc, structures, trk=trk)
            if geometric is not None and not np.array_equal(g, geometric):
                raise GateStop("G2", "r_c 만 바꿨는데 기하 배정이 달라졌다 — site-analysis 실행이 결정적이지 않다")
            committed[rc], geometric = c, g
        g2, g3 = stop_gates(committed, geometric, ttype)
    except GateStop as err:                                           # 원인 찾기용 — G1 을 지난 틀은 같이 남긴다
        err.values["G1"], err.values["frame_summary"] = fr["G1"], _frame_summary(fr)
        raise
    g2 = g2 | {"inversion_diagnostic": inverted_tetrahedra(frames, cell, fr, trk=trk)}
    nF = len(frames)
    occ = {}
    for rc in rcs:
        cnt, tot = type_fractions(committed[rc], ttype)
        g4v = (g4_gate(committed[rc], ttype, nF // 2) if nF % 2 == 0 else
               {"pass": False, "note": f"프레임 {nF} 이 홀수라 앞 · 뒤 반으로 못 나눈다"})
        occ[str(rc)] = {"p_k": {str(k): cnt[k] / tot for k in TYPES}, "counts": {str(k): cnt[k] for k in TYPES},
                        "li_frames": tot, "unassigned_committed": int((committed[rc] < 0).sum()), "G4_values": g4v}
    g4 = occ[str(RC_MAIN)]["G4_values"] | {"evaluated_at_rc": RC_MAIN}
    q = q24(sym, frames, cell, fr, radii, trk=trk)
    qout = {str(r): {"q": k / n, "li_frames_kept": k, "li_frames": n} for r, (k, n) in q.items()}
    return fr, {"G2": g2, "G3": g3, "G4": g4}, occ, qout


def cmd_frame(a):
    sym, pos, cell = read_trajectory(a.xyz)
    try:                                                              # 여러 프레임이면 occupancy 와 같이 표류 뺀 평균 구조로
        ref = pos[0] if len(pos) == 1 else mean_structure(pos, track_framework(sym, pos, cell))
        fr = build_frame(sym, ref, cell, a.system)
    except (G1Stop, GateStop) as err:
        print(f"⛔ {'G1' if isinstance(err, G1Stop) else err.gate} 멈춤: {err}")
        return 2
    fr["pairing"]["reference"] = "구조 하나 그대로" if len(pos) == 1 else f"골격 표류를 뺀 {len(pos)} 프레임 평균 구조"
    g = fr["G1"]
    print(f"G1 통과 — 형 0–5 = {' · '.join(map(str, g['counts_type0_5']))} (합 {g['total']}) · f.u. {fr['n_fu']} · "
          f"a = {fr['a_A']:.4f} Å · s = {fr['orientation_s']:+d}")
    print(f"   라벨 (P 배위 기하) {fr['labels']['counts']} · Cl 이 앉은 자유 자리 {fr['labels']['Cl_on']} · "
          f"짝 최대 변위 {fr['pairing']['anion_max_disp_A']:.3f} Å · 24g 면 {len(fr['faces_24g'])}")
    if a.out:
        Path(a.out).write_text(json.dumps({"input": {"path": str(a.xyz), "sha256": _sha256(a.xyz)},
                                           "system": a.system, "tool": tool_record(), **fr},
                                          ensure_ascii=False, indent=1))
        print(f"-> {a.out}")
    return 0


def _read_json_input(rec, key, path):
    """기록용 입력 하나 — 있으면 내용 · sha256, 없으면 '못 찾음' 을 경로와 같이 적는다 (없음과 안 봄을 가른다)."""
    if path.exists():
        content = json.loads(path.read_text())
        rec["inputs"][key] = {"path": str(path.resolve()), "sha256": _sha256(path), "content": content}
        return content
    rec["inputs"][key] = {"path": str(path), "found": False}
    return None


def cmd_occupancy(a):
    _check_env()
    rec = {"schema": "tetra_site_occupancy/v1", "card": CARD_REL, "decision": DECISION_ID, "system": a.system,
           "label": a.label, "tool": tool_record(), "versions": _versions()}
    card = REPO / CARD_REL
    rec["card_sha256"] = _sha256(card) if card.exists() else None
    traj = Path(a.traj)
    rec["inputs"] = {"traj": {"path": str(traj.resolve()), "sha256": _sha256(traj)}}
    meta = _read_json_input(rec, "sidecar", traj.parent / "aimd_results.json")
    run_meta = _read_json_input(rec, "run_meta", traj.parent.parent.parent / "run_meta.json")
    save_fs = a.save_fs if a.save_fs is not None else (meta or {}).get("save_fs")
    if save_fs is None:
        raise SystemExit("⛔ save_fs 를 모른다 — 옆에 aimd_results.json 이 없으면 --save_fs 를 준다")
    if meta and a.save_fs is not None and _num(meta.get("save_fs")) != float(a.save_fs):
        raise SystemExit(f"⛔ --save_fs {a.save_fs} ≠ sidecar {meta.get('save_fs')}")

    def write(status, code):
        rec["status"] = status
        if a.out:
            Path(a.out).write_text(json.dumps(rec, ensure_ascii=False, indent=1))
            print(f"-> {a.out}")
        return code

    rec["G0"] = g0_gate(None if a.skip_selftest else _selftest(quiet=True), rec["tool"])
    sym, frames, cell = read_trajectory(traj)
    nF = len(frames)
    if meta and int(meta.get("n_frames", nF)) != nF:
        raise SystemExit(f"⛔ 프레임 {nF} ≠ sidecar n_frames {meta.get('n_frames')}")
    settings = card_settings_check(a.system, traj, nF, save_fs, meta, run_meta)
    rec["trajectory"] = {"n_frames": nF, "save_fs": float(save_fs), "duration_ps": nF * float(save_fs) / 1000.0,
                         "T_K": settings["checked"]["T_K"]["have"], "n_atoms": int(len(sym))}
    rec["card_settings"] = settings
    rec["analysis"] = {"rc_A": list(RC_ALL), "rc_main_A": RC_MAIN, "r24_A": list(R24_ALL), "r24_main_A": R24_MAIN,
                       "min_stay_frames": MIN_STAY_FRAMES, "G2_min": float(G2_MIN), "G4_max": float(G4_MAX),
                       "G4_halves": "프레임 [0, n/2) · [n/2, n) — 이어진 앞 · 뒤 반"}
    try:
        fr, gates, occ, q = analyse(sym, frames, cell, a.system)
    except G1Stop as err:
        rec["G1"] = {"pass": False, "stop": str(err)}
        print(f"⛔ G1 멈춤: {err}")
        return write("STOP_G1 — 판독하지 않는다 (카드 §6)", 2)
    except GateStop as err:
        rec["G1"] = err.values.pop("G1", None)
        rec["frame"] = err.values.pop("frame_summary", None)
        rec[err.gate] = {"pass": False, "stop": str(err)}
        rec["stop_values"] = err.values
        print(f"⛔ {err.gate} 멈춤: {err}")
        return write(f"STOP_{err.gate} — 판독하지 않는다 (카드 §6 · 원인부터)", 2)
    rec["frame"] = _frame_summary(fr)
    rec["G1"] = fr["G1"]
    rec.update(gates)
    rec["occupancy_by_rc"] = occ
    rec["q24_by_r"] = q
    if not settings["halves_100ps"]:
        rec["G4"]["pass"] = False
        rec["G4"]["note"] = "궤적이 카드 설정 (200 ps · 100 fs) 과 달라 '앞 · 뒤 100 ps' 를 평가하지 못한다"
    status = run_status(rec["G0"], settings, rec["G4"])
    print(f"{status}\n   p_k (r_c {RC_MAIN}) = " + " · ".join(f"{k}:{occ[str(RC_MAIN)]['p_k'][str(k)]:.4f}" for k in TYPES)
          + f" · q({R24_MAIN}) = {q[str(R24_MAIN)]['q']:.4f}")
    if settings["mismatches"]:
        print("   카드 설정과 다름: " + " · ".join(settings["mismatches"]))
    if settings["unverified"]:
        print("   기록으로 못 봄: " + " · ".join(settings["unverified"]))
    return write(status, 0)


# ═══════════════════════════════════════════ selftest ════════════════════════════════════════════════════════
def _synthetic(kind, a, s=+1, jitter=0.0, rng=None, li_cubic=(), cl_on_4d=0, rot=None, origin=None):
    """합성 argyrodite 틀 (P · 16e S · 4a Cl · 4d S/Cl) + Li (정육면체 좌표로 준 점들).
    kind = 'cubic' (정육면체 한 칸 · 4 f.u.) 또는 'prim60' (원시 칸 1×1×5 · 60° · 5 f.u. — modelc 꼴).
    정육면체 좌표의 원점 설정 = Morgan 설정 (P 4b (½,½,½) · s=+1 이면 16e x = 5/8 · 4a (0,0,0) · 4d 자리는 4c (¼,¼,¼))."""
    N = np.eye(3) if kind == "cubic" else np.array([[.5, .5, 0], [.5, 0, .5], [0, 2.5, 2.5]])
    R = np.eye(3) if rot is None else rot
    cell = N @ (a * R)
    c0 = np.array([.5, .5, .5]) if origin is None else np.asarray(origin, float)
    fP, fA, cls = ideal_sites(N, c0, s)
    sym = ["P"] * len(fP) + ["S" if c == "16e" else "Cl" if c == "4a" else "S" for c in cls]
    i4d = [k for k, c in enumerate(cls) if c == "4d"]
    for k in i4d[:cl_on_4d]:
        sym[len(fP) + k] = "Cl"
    f = np.concatenate([fP, fA])
    Ninv = np.linalg.inv(N)
    fl = (np.asarray(li_cubic, float).reshape(-1, 3) @ Ninv) % 1.0 if len(li_cubic) else np.zeros((0, 3))
    sym += ["Li"] * len(fl)
    pos = np.concatenate([f, fl]) @ cell
    if jitter:
        pos[: len(f)] += rng.normal(0, jitter, (len(f), 3))
    return np.array(sym), pos, cell, N


def _selftest(quiet=False):
    """음성 경로 포함. 형의 정답은 생산 코드가 아니라 결정학에서 따로 박는다 (Morgan 2021 Table 1 + F-43m Wyckoff ·
    Morgan 설정: P 4b (½,½,½) · 16e x = 5/8 · 4a (0,0,0) · 4c (¼,¼,¼) = 카드의 '4d'):
      형 5 = 4c 둘레 48h 쌍 — 무게중심 (0, 3/16, 3/16) · 쌍의 공유면 중심 = 24g (0, ¼, ¼) ((x,¼,¼) 는 4c 를 지난다)
      형 2 = 4a 둘레 48h 쌍 — (1/16, 1/16, ¼) · 공유면 중심 (0, 0, ¼) = 24f ((x,0,0) 는 4a 를 지난다)
      형 4 = 16e (4a 4 배위) — (5/32, 5/32, 27/32) · 형 0 = 4b (P 자리)
    그래서 4a · 4d 라벨을 바꾸거나 공유면 규칙을 빼면 (G1 셈은 그대로일 수 있어도) 여기서 빨간불이 난다.
    """
    ok = 0
    log = (lambda *x: None) if quiet else print

    def chk(cond, what):
        nonlocal ok
        if not cond:
            raise SystemExit(f"selftest FAIL: {what}")
        ok += 1
        log(f"  ✓ {what}")

    def stops(fn, exc, what, needle=None):
        nonlocal ok
        try:
            fn()
        except exc as err:
            if needle and needle not in str(err):
                raise SystemExit(f"selftest FAIL: [음성] {what} — 멈췄지만 이유가 다르다: {err}")
            ok += 1
            log(f"  ✓ [음성] {what}")
            return
        raise SystemExit(f"selftest FAIL: [음성] {what} — 멈추지 않았다")

    rng = np.random.default_rng(20261201)
    rng2 = np.random.default_rng(20261202)                            # 나중에 붙인 시험용 (위 rng 의 흐름은 그대로 둔다)
    A1, A6 = 10.055, 9.909
    GT5, GT2, GT4 = (0, 3 / 16, 3 / 16), (1 / 16, 1 / 16, .25), (5 / 32, 5 / 32, 27 / 32)
    G24, G24b, GP = (0, .25, .25), (.25, 0, .25), (.5, .5, .5)
    cub = lambda c, a=A1: np.asarray(c, float) * a                    # noqa: E731  정육면체 좌표 → Cartesian (R = I)
    th = rng.uniform(0, 2 * np.pi, 3)
    Rz = lambda t: np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]])  # noqa: E731
    Rx = lambda t: np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])  # noqa: E731
    ROT = Rz(th[0]) @ Rx(th[1]) @ Rz(th[2])

    log("0. 카드 값 (결과 전 고정)")
    chk((RC_MAIN, RC_ALL, R24_MAIN, R24_ALL, MIN_STAY_FRAMES, G2_MIN, G4_MAX, CARD_SAVE_FS, CARD_PROD_PS, PER_FU) ==
        (0.5, (0.3, 0.5, 0.7), 0.5, (0.3, 0.5, 0.7), 2, Fraction(999, 1000), Fraction(1, 20), 100.0, 200.0,
         (1, 4, 12, 1, 4, 12)), "코드의 r_c · r · 연속 2 프레임 · G2 99.9 % · G4 0.05 · 100 fs · 200 ps · 형/f.u. = 카드")
    chk((CARD_FRAMES, CARD_DT_FS, CARD_EQUIL_PS, CARD_SEEDS, CARD_T_K, CARD_UMA, CARD_CFG_DIR, PYTHON_PIN,
         CARD_SYSTEMS["comp1"]["v0"], CARD_SYSTEMS["modelc"]["v0"]) ==
        (2000, 2.0, 5.0, (2, 3, 4), (600, 800, 1000), "uma-s-1p1", "d0.00_cfg0", (3, 12), "comp1_V0_k444.xyz",
         "modelc_V0_k663.xyz"), "코드의 MD 설정 (2,000 프레임 · dt 2 fs · 평형 5 ps · 시드 2–4 · 600/800/1000 K · UMA · "
        "무질서 0 · V0) · Python 3.12 = 카드")
    card_p = REPO / CARD_REL
    if card_p.exists():
        card = json.loads(card_p.read_text(encoding="utf-8"))
        txt = json.dumps(card, ensure_ascii=False)
        need = ("r_c = 0.5 Å (주)", "감도 0.3 · 0.7 Å", "연속 2 프레임", "≥ 99.9 %", "p_5 차 ≤ 0.05 · p_2 차 ≤ 0.05",
                "4 · 16 · 48 · 4 · 16 · 48", "5 · 20 · 60 · 5 · 20 · 60", "site-analysis==1.11.0", DECISION_ID,
                "dt 2 fs", "평형 5 ps", "생산 200 ps", "저장 100 fs", "2,000 프레임", "시드 s2 · s3 · s4",
                "600 / 800 / 1000 K", "uma-s-1p1", "무질서 0.0 · cfg 1", "comp1_V0_k444.xyz", "modelc_V0_k663.xyz",
                "Python 3.12")
        chk(all(s in txt for s in need) and "active" in card.get("status", ""), "카드 원문에 같은 값 · 결정 active")
        dec = REPO / "db/governance/decisions.json"
        amended = any(k.startswith("⏩_개정") for k in card) or (dec.exists() and f"{DECISION_ID}-amend" in dec.read_text())
        chk(not amended, "카드 · 결정 원장에 개정이 없다 (개정이 생기면 이 도구를 그 개정과 먼저 대조한다)")
    else:
        log("  · 카드 파일이 없어 원문 대조를 건너뛴다")

    log("0b. G0 환경 고정 (Python 3.12 · site-analysis 1.11.0) — 다르면 멈춘다")
    import importlib.metadata as _md
    real_vi, real_ver = sys.version_info, _md.version
    try:
        sys.version_info = (3, 13, 0, "final", 0)
        stops(_check_env, SystemExit, "Python 3.13 (≥ 3.12 이지만 카드는 3.12) 이면 G0 멈춤", "Python")
        sys.version_info = real_vi
        _md.version = lambda name: "1.10.0" if name == "site-analysis" else real_ver(name)
        stops(_check_env, SystemExit, "site-analysis 1.10.0 이면 G0 멈춤 (카드 고정 1.11.0)", "1.10.0")

        def _missing(name):
            if name == "site-analysis":
                raise _md.PackageNotFoundError(name)
            return real_ver(name)
        _md.version = _missing
        stops(_check_env, SystemExit, "site-analysis 가 없으면 G0 멈춤", "없다")
    finally:
        sys.version_info, _md.version = real_vi, real_ver
    _check_env()
    chk(True, "되돌린 뒤 실제 환경은 G0 통과")

    log("1. 주기 기하")
    Lm = np.array([[6.0683, 0.0, 3.5035], [2.0228, 5.7213, 3.5035], [0.0, 0.0, 35.0355]])   # modelc V0 셀
    fd = rng.uniform(-1, 1, size=(3000, 3))
    brute = np.min(np.linalg.norm((fd[:, None, :] + np.array(list(itertools.product(range(-3, 4), repeat=3))))
                                  @ Lm, axis=2), axis=1)
    chk(np.allclose(np.linalg.norm(min_image(fd, Lm, 12.0)[0], axis=1), brute, atol=1e-9),
        "가장 짧은 이미지 = 무차별 대입 (343 이미지) · modelc 60° 셀")
    plain = np.linalg.norm((fd - np.round(fd)) @ Lm, axis=1)
    chk(np.mean(plain > brute + 1e-6) > 0.05, "[음성] 분율 반올림 한 번은 60° 셀에서 가장 짧은 이미지가 아니다")
    fa_, fb_ = rng.uniform(0, 1, (7, 3)), rng.uniform(0, 1, (5, 3))
    ia, ib, sh, v, r = pairs_within(fa_, fb_, Lm, 12.0)                # 12 Å > 2 × 수직폭 5.72 Å — 이웃 셀 ±1 로는 모자란다
    allsh = np.array(list(itertools.product(range(-5, 6), repeat=3)), float)
    bf = np.linalg.norm((fb_[None, :, None, :] + allsh[None, None] - fa_[:, None, None, :]) @ Lm, axis=-1)
    chk(len(r) == int((bf <= 12.0).sum()) and np.allclose(np.sort(r), np.sort(bf[bf <= 12.0])),
        "pairs_within: 12 Å 안 (원자, 이미지) 쌍 전부 = 무차별 대입 (1331 이미지) · 같은 원자의 이미지도 따로 센다")

    log("2. 합성 정육면체 (comp1 꼴 · 4 f.u.) — G1 · 라벨 · 24g")
    sym, pos, cell, _ = _synthetic("cubic", A1, li_cubic=[GT5] * 24)
    fr = build_frame(sym, pos, cell, "comp1")
    chk(tuple(fr["G1"]["counts_type0_5"]) == (4, 16, 48, 4, 16, 48), "정육면체 G1 = 4 · 16 · 48 · 4 · 16 · 48 (136)")
    chk(fr["labels"]["counts"] == {"16e": 16, "4a": 4, "4d": 4}, "라벨 16e 16 · 4a 4 · 4d 4 (P 배위 기하)")
    chk(len(fr["faces_24g"]) == 24, "24g 면 24 개 (형 5 쌍 = 48 / 2)")
    g24 = (np.array([f["ref_frac"] for f in fr["faces_24g"]]) % 1.0)
    chk(np.any(np.all(np.abs((g24 - np.array(G24) + 0.5) % 1 - 0.5) < 1e-6, axis=1)),
        "24g 면 중심에 결정학 24g (0, ¼, ¼) 가 있다")
    chk(not np.any(np.all(np.abs((g24 - np.array([0, 0, .25]) + 0.5) % 1 - 0.5) < 1e-6, axis=1)),
        "[음성] 24f (0, 0, ¼) (형 2 쌍의 면) 는 24g 면이 아니다")
    keep_per_fu = globals()["PER_FU"]
    globals()["PER_FU"] = (1, 4, 12, 1, 4, 13)
    try:
        stops(lambda: build_frame(sym, pos, cell, None), G1Stop,
              "G1 마지막 셈 대조 배선: 기대 셈이 하나라도 다르면 멈춘다 (형 5 기대를 13/f.u. 로 바꿔 봄)", "G1 사면체 셈")
    finally:
        globals()["PER_FU"] = keep_per_fu

    log("3. 합성 60° 원시 1×1×5 (modelc 꼴 · 5 f.u.) · 회전 · 떨림 · 원자 순서 섞기")
    sym6, pos6, cell6, _ = _synthetic("prim60", A6, li_cubic=[GT5] * 27, cl_on_4d=3, rot=ROT, jitter=0.03, rng=rng)
    perm = rng.permutation(len(sym6))
    sym6, pos6 = sym6[perm], pos6[perm]
    fr6 = build_frame(sym6, pos6, cell6, "modelc")
    chk(tuple(fr6["G1"]["counts_type0_5"]) == (5, 20, 60, 5, 20, 60), "60° 셀 G1 = 5 · 20 · 60 · 5 · 20 · 60 (170)")
    chk(fr6["labels"]["Cl_on"] == {"4a": 5, "4d": 3}, "60° 셀: Cl 의 자유 자리 4a 5 · 4d 3 (P 배위 기하로 셈)")
    stops(lambda: build_frame(sym6, pos6, np.diag(np.linalg.norm(cell6, axis=1)), "modelc"), G1Stop,
          "60° 셀을 같은 길이의 직교 셀로 주면 G1 멈춤")
    stops(lambda: build_frame(sym6, pos6, cell6 @ np.diag([1.0, 1.0, 1.0]) * np.array([[1], [1], [0.8]]), "modelc"),
          G1Stop, "60° 셀의 긴 축을 0.8 배로 주면 G1 멈춤")

    log("3b. 열 잡음 · 골격 표류: 짝짓기는 표류 뺀 시간 평균 구조로 · 꼭짓점은 이어진 변위로")
    syH, poH, ceH, _ = _synthetic("prim60", A6, li_cubic=[GT5] * 27, cl_on_4d=3, rot=ROT)
    hot = _thermal_frames(syH, poH, ceH, rng2, 40, s_p=0.25, s_free=0.32)    # 1000 K 꼴 변위
    n_stop = 0
    for q_ in hot:
        try:
            build_frame(syH, q_, ceH, "modelc")
        except G1Stop:
            n_stop += 1
    trH = track_framework(syH, hot, ceH)
    frH = build_frame(syH, mean_structure(hot, trH), ceH, "modelc")
    chk(n_stop >= 1 and tuple(frH["G1"]["counts_type0_5"]) == CARD_SYSTEMS["modelc"]["G1"],
        f"[음성] 1000 K 꼴 한 프레임씩 짝지으면 40 중 {n_stop} 이 G1 멈춤 — 표류 뺀 40 프레임 평균으로는 G1 170 통과")
    syD, poD, ceD, _ = _synthetic("prim60", A6, li_cubic=[GT5, GT2, GT4, G24], rot=ROT)
    nD = len(poD) - 4
    baseD = [poD + np.concatenate([rng2.normal(0, 0.05, (nD, 3)), np.zeros((4, 3))]) for _ in range(12)]
    uD = rng2.normal(size=3)
    uD /= np.linalg.norm(uD)
    drifted = [p_ + 1.1 * k * uD for k, p_ in enumerate(baseD)]          # 모두 같이 12 Å 표류 (fixcm 없는 Langevin 꼴)
    _, gU, oU, qU = analyse(syD, baseD, ceD, None)
    _, gV, oV, qV = analyse(syD, drifted, ceD, None)
    chk(oU == oV and qU == qV and gV["G2"]["pass"] and gV["G2"]["inversion_diagnostic"]["tet_frames_inverted"] == 0,
        "60° 셀: 골격 · Li 가 같이 12 Å 표류해도 (프레임마다 1.1 Å) p_k · q(r) · 진단이 표류 없을 때와 같다")
    baseH = [poD + np.concatenate([rng2.normal(0, 0.25, (nD, 3)), np.zeros((4, 3))]) for _ in range(12)]
    a1D = ceD[0] / np.linalg.norm(ceD[0])
    stepH = 0.5 * float(np.linalg.norm(ceD[0])) / 5.5                   # 평균 표류 = 격자 벡터 a1 의 정확히 절반
    halfD = [p_ + k * stepH * a1D for k, p_ in enumerate(baseH)]
    _, _, oH0, qH0 = analyse(syD, baseH, ceD, None)
    _, gH1, oH1, qH1 = analyse(syD, halfD, ceD, None)
    chk(oH0 == oH1 and qH0 == qH1 and gH1["G2"]["pass"],
        "평균 표류가 격자 벡터의 절반 (3.5 Å · 이미지 경계 위) 이어도 같다 — 평균 구조에서 표류를 빼서 프레임 0 이 이상 틀과 맞다")
    jumpD = [p_.copy() for p_ in baseD[:3]]
    iSD = int(np.where(syD == "S")[0][0])
    jumpD[2][iSD] += 3.3 * uD
    stops(lambda: analyse(syD, jumpD, ceD, None), GateStop,
          "골격 원자가 한 프레임에 3.3 Å (> 가장 짧은 격자 벡터 × 0.45 = 3.15 Å) 뛰면 이어 따라가지 않고 G2 멈춤", "움직였다")
    stepD = [p_.copy() for p_ in baseD[:3]]
    stepD[2][iSD] += 2.9 * uD
    chk(analyse(syD, stepD, ceD, None)[1]["G2"]["pass"],
        "한 프레임 2.9 Å 이동 (1000 K 꼬리 ~2.3 Å 보다 큼 · 문턱 3.15 Å 안) 은 받아들인다 — 문턱은 가장 짧은 격자 벡터 기준")
    chk(abs(shortest_lattice_vector(ceD) - A6 / math.sqrt(2)) < 1e-9 and abs(perp_widths(ceD).min() - 5.7215) < 1e-3
        and abs(shortest_lattice_vector(np.diag([A1, A1, A1])) - A1) < 1e-9,
        "가장 짧은 격자 벡터: 60° 셀 a/√2 = 7.007 Å (수직폭 5.72 Å 와 다르다) · 정육면체 a")

    log("4. 짝짓기 · 조성 · PS₄")
    iS = np.where(sym == "S")[0]
    bad = pos.copy()
    bad[iS[0]] = pos[iS[1]] + np.array([0.15, 0.0, 0.0])
    stops(lambda: build_frame(sym, bad, cell, "comp1"), G1Stop, "음이온 둘이 한 이상 자리로 가면 G1 멈춤", "1 대 1")
    stops(lambda: build_frame(sym, pos, cell, "modelc"), G1Stop, "comp1 구조를 modelc 로 주면 멈춤", "조성")
    s16 = [k for k, lab in fr["labels"]["by_atom"].items() if lab == "16e"][0]
    iPs = np.where(sym == "P")[0]
    vec, _ = min_image((pos[s16] - pos[iPs]) @ np.linalg.inv(cell), cell, 3.0)
    u = vec[np.argmin(np.linalg.norm(vec, axis=1))]
    br = pos.copy()
    br[s16] = pos[s16] + 1.5 * u / np.linalg.norm(u)
    stops(lambda: build_frame(sym, br, cell, "comp1"), G1Stop, "P–S 하나를 1.5 Å 끊으면 G1 멈춤 (라벨 · PS₄)")

    log("5. site-analysis: 결정학 정답 자리의 Li → 형 5 · 2 · 4 (정육면체 · 60° 셀 · s = −1)")
    inv1 = lambda p: tuple(1.0 - np.asarray(p))                       # noqa: E731  P (½,½,½) 를 지나는 반전 → s = −1 틀
    cases = (("정육면체", "cubic", A1, None, +1, (GT5, GT2, GT4)),
             ("60° 셀", "prim60", A6, ROT, +1, (GT5, GT2, GT4)),
             ("s = −1 (16e x = 3/8)", "cubic", A1, None, -1, (inv1(GT5), inv1(GT2), inv1(GT4))))
    for name, kind, a_, rot, s_, li in cases:
        sy, po, ce, _ = _synthetic(kind, a_, s=s_, li_cubic=li, rot=rot)
        nfw = len(po) - 3
        frames = [po + np.concatenate([rng.normal(0, 0.03, (nfw, 3)), np.zeros((3, 3))]) for _ in range(4)]
        fr_, gates, occ, q = analyse(sy, frames, ce, None)
        tt = np.array([t["type"] for t in fr_["tetrahedra"]])
        cm, _ = run_site_analysis(sy, frames, ce, fr_, RC_MAIN)
        chk(all(tt[cm[k]].tolist() == [5, 2, 4] for k in range(4)), f"{name}: 정답 자리 Li → 형 5 · 2 · 4")
        p = occ[str(RC_MAIN)]["p_k"]
        chk(all(abs(p[k] - 1 / 3) < 1e-12 for k in ("5", "2", "4")), f"{name}: p_5 = p_2 = p_4 = 1/3")
        chk(gates["G2"]["pass"] and gates["G3"]["pass"] and gates["G4"]["pass"], f"{name}: G2 · G3 · G4 통과")

    Lshift = lambda c: np.array([x for x in itertools.product(range(-2, 3), repeat=3) if any(x)], float) @ c  # noqa: E731

    def nearest_image_margin(points_frac, centre_frac, c):
        """점 (이미지 포함 분율) 이 '중심에 가장 가까운 이미지' 경계까지 남은 거리 (Å) · 그 경계 쪽 단위 방향."""
        L_ = Lshift(c)
        d = np.asarray(points_frac, float) @ c - np.asarray(centre_frac, float) @ c
        m = (0.5 * np.einsum("ij,ij->i", L_, L_)[None, :] - d @ L_.T) / np.linalg.norm(L_, axis=1)[None, :]
        i, k = np.unravel_index(int(np.argmin(m)), m.shape)
        return float(m[i, k]), int(i), L_[k] / np.linalg.norm(L_[k])

    log("5b. r_c 배선: 형 4 무게중심에서 0.4 · 0.6 Å 인 Li 는 r_c 0.3 · 0.5 · 0.7 마다 따로 옮긴다")
    sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[GT5])
    iLi = int(np.where(sy == "Li")[0][0])
    frR = build_frame(sy, po, ce)
    t4 = next(t for t in frR["tetrahedra"] if t["type"] == 4)
    X4 = np.array(t4["ideal_vert_frac"]) @ ce
    c4 = X4.mean(axis=0)
    u4 = (X4[0] - c4) / np.linalg.norm(X4[0] - c4)                     # 꼭짓점 쪽 — 확실히 그 사면체 안이다
    for d in (0.4, 0.6):
        _, _, occR, _ = analyse(sy, [po] + [_with(po, iLi, c4 + d * u4)] * 3, ce, None)
        got = tuple(occR[str(rc)]["p_k"]["4"] for rc in RC_ALL)
        want = tuple(0.75 if d <= rc else 0.0 for rc in RC_ALL)
        chk(got == want, f"형 5 → 형 4 중심에서 {d} Å: r_c 0.3 · 0.5 · 0.7 의 p_4 = {want} (r_c 마다 따로 돈다)")

    log("5c. 좌표 감기: 원점 이동 · 원자마다 ±2 격자 벡터 점프 (감싼 · 안 감싼 궤적) 에 p_k · q(r) 가 그대로")
    sy, po, ce, _ = _synthetic("prim60", A6, li_cubic=[GT5, GT2, GT4, G24], rot=ROT)
    nfw = len(po) - 4
    base = [po + np.concatenate([rng2.normal(0, 0.05, (nfw, 3)), np.zeros((4, 3))]) for _ in range(6)]
    _, gA, oA, qA = analyse(sy, base, ce, None)
    shift = rng2.uniform(-5.0, 5.0, 3)
    jumped = [p + shift + rng2.integers(-2, 3, (len(p), 3)) @ ce for p in base]
    _, gB, oB, qB = analyse(sy, jumped, ce, None)
    chk(oA == oB and qA == qB and gB["G2"]["pass"] and qA[str(R24_MAIN)]["li_frames_kept"] == 6,
        "60° 셀: 원점 이동 + 원자마다 ±2 격자 벡터 점프 → p_k · q(r) 같다 (24g 위 Li 6 프레임 셈)")

    log("5d. 얇은 60° 셀의 꼭짓점 이미지 — site-analysis 는 처음에 '기준 중심에 가장 가까운 이미지' 로 펼친다")
    sy0, po0, ceT, _ = _synthetic("prim60", A6, rot=ROT)
    frT = build_frame(sy0, po0, ceT)
    invT = np.linalg.inv(ceT)
    worst = (np.inf,)
    for ti, t in enumerate(frT["tetrahedra"]):
        mrg, j, uu = nearest_image_margin(t["ideal_vert_frac"], t["ref_frac"], ceT)
        if mrg < worst[0]:
            worst = (mrg, ti, t["atoms"][j], uu)
    mrg, tX, atV, uV = worst
    chk(0.5 < mrg < 1.0, f"이상 틀에서 꼭짓점의 이미지 여유 최소 {mrg:.3f} Å — 열 운동 크기다 (그래서 방어가 필요하다)")
    syL = np.array(list(sy0) + ["Li"])
    atT = [t["atoms"] for t in frT["tetrahedra"]]
    ivT = [t["ideal_vert_frac"] for t in frT["tetrahedra"]]

    def thin_frame(disp, li_cart):
        p = np.concatenate([po0, np.asarray(li_cart, float)[None]])
        p[atV] = po0[atV] + disp * uV
        return p

    def centroid_X(disp):                                             # 꼭짓점을 옮긴 뒤 사면체 tX 의 순간 무게중심
        return _tet_vertices_now(thin_frame(disp, np.zeros(3)) @ invT, [atT[tX]], [ivT[tX]], ceT, frT["a_A"])[0].mean(0)

    def tet_of(fr_, p, x):                                            # 틀 기하만으로 (site-analysis 없이) x 를 품은 사면체
        X = _tet_vertices_now(p @ invT, [t["atoms"] for t in fr_["tetrahedra"]],
                              [t["ideal_vert_frac"] for t in fr_["tetrahedra"]], ceT, fr_["a_A"])
        c_ = X.mean(axis=1)
        v_, _ = min_image((np.asarray(x) @ invT)[None, :] - c_ @ invT, ceT, 0.6 * fr_["a_A"])
        return [t for t in range(len(X)) if np.all(_bary(c_[t] + v_[t], X[t]) > -1e-9)]

    trI = [thin_frame(mrg + 0.15, centroid_X(mrg + 0.15))] * 3
    frI = build_frame(syL, trI[0], ceT)
    cI, gI = run_site_analysis(syL, trI, ceT, frI, RC_MAIN)
    hit = tet_of(frI, trI[0], trI[0][-1])
    chk(len(hit) == 1 and gI[:, 0].tolist() == hit * 3 and cI[:, 0].tolist() == hit * 3,
        f"첫 프레임에 꼭짓점이 이미지 경계를 0.15 Å 넘어도 (여유 {mrg:.2f} Å) 사면체가 틀 그대로 — Li 는 제 사면체에")
    stops(lambda: run_site_analysis(syL, trI, ceT, frI, RC_MAIN, _image_defence=False), GateStop,
          "방어 없이 (site-analysis 그대로) 는 같은 첫 프레임에서 사면체가 망가져 멈춘다 — 방어가 필요한 이유",
          "못 넘겼다")
    farY = max(range(len(atT)), key=lambda t: float(np.linalg.norm(min_image(
        np.asarray(frT["tetrahedra"][t]["ref_frac"]) - po0[atV] @ invT, ceT, 40.0)[0])))
    liY = np.asarray(frT["tetrahedra"][farY]["ref_frac"]) @ ceT
    trS = ([thin_frame(-1.0, centroid_X(-1.0))] + [thin_frame(-1.0, liY)] * 4
           + [thin_frame(d, liY) for d in (-0.45, 0.1, 0.65, 1.2)] + [thin_frame(1.2, centroid_X(1.2))])
    frS = build_frame(syL, trS[0], ceT)
    cS, gS = run_site_analysis(syL, trS, ceT, frS, RC_MAIN)
    h0, h9 = tet_of(frS, trS[0], trS[0][-1]), tet_of(frS, trS[-1], trS[-1][-1])
    chk(len(h0) == 1 and h0 == h9 and gS[0, 0] == h0[0] and gS[-1, 0] == h9[0],
        "오래 안 물은 자리 (Li 가 멀리 간 사이 꼭짓점이 −1.0 → +1.2 Å) 도 이미지가 이어 붙인 위치를 따른다")
    jump = 2.2
    chk(float(np.abs((jump * uV) @ invT).max()) > 0.3, "(전제) 2.2 Å 이동은 site-analysis 의 0.3 분율 문턱을 넘는다 (다시 펼침)")
    trJ = [thin_frame(0.0, liY), thin_frame(jump, liY), thin_frame(jump, centroid_X(jump))]
    frJ = build_frame(syL, trJ[0], ceT)
    cJ, gJ = run_site_analysis(syL, trJ, ceT, frJ, RC_MAIN)
    hJ = tet_of(frJ, trJ[2], trJ[2][-1])
    chk(len(hJ) == 1 and gJ[2, 0] == hJ[0] and cJ[2, 0] == hJ[0],
        "한 프레임에 꼭짓점이 2.2 Å 뛰어 site-analysis 가 다시 펼쳐도 이미지는 이어 붙인 위치를 따른다 — Li 는 제 사면체에")
    stops(lambda: run_site_analysis(syL, trJ, ceT, frJ, RC_MAIN, _image_defence=False), GateStop,
          "방어 없이는 그 '다시 펼침' (기준 중심에 가장 가까운 이미지) 에서 사면체가 망가져 멈춘다", "못 넘겼다")
    real_diff = globals()["_vertex_images_differ"]
    globals()["_vertex_images_differ"] = lambda *a_, **k_: np.array([0])
    try:
        stops(lambda: run_site_analysis(syL, trI, ceT, frI, RC_MAIN), GateStop,
              "대조 배선: 두 추적이 갈렸다고 나오면 G2 로 멈춘다 (대조 함수를 '갈림' 으로 바꿔 봄)", "이미지")
    finally:
        globals()["_vertex_images_differ"] = real_diff
    ivA = np.asarray(ivT, float)
    chk(_vertex_images_differ(ivA, ivA @ ceT, ceT).size == 0, "꼭짓점 이미지 대조: 같은 이미지면 0 개")
    ivB = ivA.copy()
    ivB[3, 2] += np.array([1.0, 0.0, 0.0])
    chk(_vertex_images_differ(ivB, ivA @ ceT, ceT).tolist() == [3],
        "[음성] 꼭짓점 이미지 대조: 꼭짓점 하나가 격자 벡터만큼 다른 이미지면 그 사면체를 잡는다")

    log("6. 24g 근방 q(r): 연속 3 프레임은 센다 · 한 프레임 스파이크는 안 센다")
    sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[G24, GT5])
    iLi = np.where(sy == "Li")[0]
    traj = []
    for t in range(6):
        p = po.copy()
        p[iLi[0]] = cub(G24 if t < 3 else GT5)
        p[iLi[1]] = cub(G24b if t == 4 else GT5)
        traj.append(p)
    fr9 = build_frame(sy, traj[0], ce)
    qq = q24(sy, traj, ce, fr9, R24_ALL)
    chk(qq[R24_MAIN] == (3, 12), f"q(0.5): 24g 위 연속 3 프레임 → 3 Li-프레임 · 스파이크 1 프레임 → 0 ({qq[R24_MAIN]})")
    chk(qq[0.3] == (3, 12) and qq[0.7] == (3, 12), "q(0.3) · q(0.7) 도 3 (24g 바로 위 · 형 5 무게중심은 0.89 Å 밖)")
    chk(q24(sy, traj, ce, fr9, R24_ALL, min_stay=1)[R24_MAIN] == (4, 12), "[음성] 연속 문턱을 빼면 스파이크가 섞인다 (4)")
    sy6, po6, ce6, N6 = _synthetic("prim60", A6, li_cubic=[G24], rot=ROT)
    Ninv6 = np.linalg.inv(N6)
    p24 = ((np.array(G24) @ Ninv6) % 1.0) @ ce6
    tr6 = [po6] * 2
    fr96 = build_frame(sy6, po6, ce6)
    chk(q24(sy6, tr6, ce6, fr96, R24_ALL)[R24_MAIN] == (2, 2) and np.allclose(po6[-1], p24),
        "60° 셀: 24g 위 Li 2 프레임 → q = 1")
    tr2 = []
    for t in range(4):
        p = po.copy()
        p[iLi[0]] = cub(G24 if t == 0 else G24b if t == 1 else GT5)
        p[iLi[1]] = cub(GT5)
        tr2.append(p)
    chk(all(v == (0, 8) for v in q24(sy, tr2, ce, fr9, R24_ALL).values()),
        "[음성] 서로 다른 24g 에 한 프레임씩 (이어진 2 프레임이지만 같은 자리가 아니다) → 0 (같은 24g 에 머문 것만)")
    e24 = np.array([1.0, 0.0, 0.0])
    for d in (0.4, 0.6):
        trr = [_with(_with(po, iLi[0], cub(G24) + d * e24), iLi[1], cub(GT5))] * 3
        got = q24(sy, trr, ce, fr9, R24_ALL)
        want = {r: ((3 if d <= r else 0), 6) for r in R24_ALL}
        chk(got == want, f"r 배선: 24g 에서 {d} Å 인 Li 3 프레임 → q(0.3 · 0.5 · 0.7) = "
                         f"{[want[r][0] for r in R24_ALL]} / 6 (r 마다 따로 센다)")
    m24 = (np.inf,)
    for fi, f in enumerate(fr96["faces_24g"]):
        mrg_, j, uu = nearest_image_margin(f["ideal_vert_frac"], f["ref_frac"], ce6)
        if mrg_ < m24[0]:
            m24 = (mrg_, fi, f["atoms"][j], uu)
    mrg24, fi24, at24, u24 = m24
    push = mrg24 + 0.15
    pq = po6.copy()
    pq[at24] = po6[at24] + push * u24
    pq[-1] = np.asarray(fr96["faces_24g"][fi24]["ref_frac"]) @ ce6 + push * u24 / 3.0   # 순간 면 중심 (정답 · 손 계산)
    chk(q24(sy6, [pq, pq], ce6, fr96, R24_ALL)[R24_MAIN] == (2, 2),
        f"60° 셀: 24g 면 꼭짓점이 (면 중심 기준) 이미지 경계를 넘어도 ({mrg24:.2f} + 0.15 Å) 순간 면 중심을 맞게 잡는다")

    log("7. G3: PS₄ 안의 Li 는 멈춘다 (commitment 로 잡히는 곳 · 기하 배정으로만 잡히는 곳)")
    sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[GT5])
    iLi = int(np.where(sy == "Li")[0][0])
    toS = np.array([1.0, 1.0, 1.0]) / math.sqrt(3)                    # s = +1: 16e 는 P + a/8 (1,1,1) 쪽
    for label, where in (("P 0.2 Å 옆 · r_c 안", cub(GP) + 0.2 * toS),
                         ("P 에서 S 쪽 1.0 Å · r_c 밖", cub(GP) + 1.0 * toS)):
        tr = [po] + [_with(po, iLi, where)] * 3
        stops(lambda tr=tr: analyse(sy, tr, ce, None), GateStop, f"PS₄ 안 Li ({label}) → G3 멈춤", "G3")

    log("8. commitment: 형 5 에서 이웃 형 4 로 면을 0.02 Å 넘어도 r_c 밖이면 형 5 에 남는다")
    fr11 = build_frame(sy, po, ce)
    tt = np.array([t["type"] for t in fr11["tetrahedra"]])
    tA = int(run_site_analysis(sy, [po], ce, fr11, RC_MAIN)[0][0][0])
    chk(tt[tA] == 5, "출발 사면체 (결정학 형 5 자리) 가 형 5")
    XA = np.array(fr11["tetrahedra"][tA]["ideal_vert_frac"]) @ ce
    cand = None
    for drop in range(4):
        face = np.delete(XA, drop, axis=0)
        nrm = np.cross(face[1] - face[0], face[2] - face[0])
        nrm /= np.linalg.norm(nrm)
        if nrm @ (face.mean(axis=0) - XA.mean(axis=0)) < 0:
            nrm = -nrm
        probe = face.mean(axis=0) + 0.02 * nrm
        cc, gg = run_site_analysis(sy, [po, _with(po, iLi, probe)], ce, fr11, RC_MAIN)
        if gg[1][0] >= 0 and tt[gg[1][0]] == 4:
            cen4 = np.array(fr11["tetrahedra"][gg[1][0]]["ref_frac"]) @ ce
            if np.linalg.norm(probe - cen4) > max(RC_ALL) + 0.02:
                cand = (probe, cc, gg)
                break
    chk(cand is not None, "형 5 의 면 너머 형 4 탐침 (그 중심에서 r_c 최대보다 멀다) 을 찾았다")
    probe, cc, gg = cand
    chk(tt[cc[1][0]] == 5 and tt[gg[1][0]] == 4, "기하 배정은 형 4 · commitment 배정은 형 5 에 남는다")
    _, _, occ11, _ = analyse(sy, [po] + [_with(po, iLi, probe)] * 3, ce, None)
    chk(all(occ11[str(rc)]["p_k"]["5"] == 1.0 for rc in RC_ALL), "r_c 0.3 · 0.5 · 0.7 모두 p_5 = 1 (탐침은 안 옮긴다)")
    deep = cen4 + 0.25 * (probe - cen4) / np.linalg.norm(probe - cen4)
    _, _, occ11b, _ = analyse(sy, [po] + [_with(po, iLi, deep)] * 3, ce, None)
    chk(occ11b[str(RC_MAIN)]["p_k"]["4"] == 0.75, "[음성] 형 4 중심 0.25 Å 안으로 들어가면 옮긴다 (p_4 = 3/4)")

    log("9. G4: 이어진 앞 · 뒤 반")
    tr = [_with(po, iLi, cub(GT5))] * 4 + [_with(po, iLi, cub(GT2))] * 4
    _, g12, _, _ = analyse(sy, tr, ce, None)
    chk(not g12["G4"]["pass"] and g12["G4"]["dp5"] == 1.0, "앞 반 형 5 → 뒤 반 형 2 이면 '수렴 안 됨' (Δp_5 = 1)")
    chk(g12["G4"]["p5_halves"] == [1.0, 0.0], "[음성] 짝 · 홀 프레임으로 나누면 [½, ½] 로 숨는다 — 이어진 반쪽은 [1, 0]")
    chk(analyse(sy, [po] * 8, ce, None)[1]["G4"]["pass"], "가만있는 런은 통과")
    tt2 = np.array([5, 2])
    cm = np.zeros((40, 1), int)
    cm[20] = 1
    chk(g4_gate(cm, tt2, 20)["pass"] and g4_gate(cm, tt2, 20)["dp5"] == 0.05, "G4: 차 = 0.05 정확히는 통과 (≤ · 분수로 잰다)")
    cm[21] = 1
    chk(not g4_gate(cm, tt2, 20)["pass"], "[음성] G4: 차 0.10 은 못 지난다")
    tt3 = np.array([5, 2, 4])
    cm3 = np.zeros((40, 2), int)
    cm3[:20, 1], cm3[20:, 1] = 2, 1                                    # Li 하나는 늘 형 5 · 다른 하나는 형 4 → 형 2
    g = g4_gate(cm3, tt3, 20)
    chk(not g["pass"] and g["dp5"] == 0.0 and g["dp2"] == 0.5, "[음성] G4: p_5 는 그대로 · p_2 만 0.5 바뀌어도 못 지난다")
    cm4 = np.zeros((40, 1), int)
    cm4[20:] = 2                                                       # 형 5 → 형 4 (p_2 는 늘 0)
    g = g4_gate(cm4, tt3, 20)
    chk(not g["pass"] and g["dp5"] == 1.0 and g["dp2"] == 0.0, "[음성] G4: p_2 는 그대로 · p_5 만 바뀌어도 못 지난다")

    log("10. G2 · G3 묶음 (stop_gates)")
    ttq = np.array([5, 0])
    full = np.zeros((1000, 1), int)
    one_gap, two_gap = full.copy(), full.copy()
    one_gap[0] = -1
    two_gap[:2] = -1
    chk(stop_gates({0.5: full}, one_gap, ttq)[0]["pass"], "G2: 999/1000 = 99.9 % 는 통과 (≥)")
    stops(lambda: stop_gates({0.5: full}, two_gap, ttq), GateStop, "G2: 998/1000 는 멈춘다", "G2")
    stops(lambda: stop_gates({0.5: full, 0.7: full}, two_gap, ttq), GateStop,
          "G2 는 기하 배정으로 잰다 — commitment 배정이 다 차 있어도 기하 빈틈 2/1000 이면 멈춘다", "G2")
    c7 = full.copy()
    c7[5] = 1
    stops(lambda: stop_gates({0.5: full, 0.7: c7}, full, ttq), GateStop, "G3: r_c 0.7 에서만 형 0 이어도 멈춘다", "G3")
    g7 = full.copy()
    g7[9] = 1
    stops(lambda: stop_gates({0.5: full}, g7, ttq), GateStop, "G3: 기하 배정에서만 형 0 이어도 멈춘다", "G3")
    sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[GT5])
    real_rsa = globals()["run_site_analysis"]

    def fake_rsa(sym_, frames_, cell_, frame_, rc_, structures=None, **kw):  # 배선 시험: commitment 는 꽉 · 기하는 빈틈
        c, g = real_rsa(sym_, frames_, cell_, frame_, rc_, structures, **kw)
        g = g.copy()
        g[1:] = -1
        return c, g
    globals()["run_site_analysis"] = fake_rsa
    try:
        stops(lambda: analyse(sy, [po] * 4, ce, None), GateStop,
              "analyse 배선: commitment 배정이 꽉 차도 기하 배정 빈틈 (3/4) 이면 G2 로 멈춘다", "G2")
    finally:
        globals()["run_site_analysis"] = real_rsa
    frD = build_frame(sy, po, ce)
    chk(inverted_tetrahedra([po] * 3, ce, frD)["tet_frames_inverted"] == 0, "진단: 이상 틀 그대로면 뒤집힌 사면체 0")
    tD = frD["tetrahedra"][0]
    XD = np.array(tD["ideal_vert_frac"]) @ ce
    nrm = np.cross(XD[2] - XD[1], XD[3] - XD[1])
    nrm /= np.linalg.norm(nrm)
    flipped = _with(po, tD["atoms"][0], XD[0] - 1.05 * ((XD[0] - XD[1]) @ nrm) * nrm)  # 꼭짓점을 맞은편 면 5 % 너머로
    chk(inverted_tetrahedra([po, flipped], ce, frD)["frames_with_any"] == 1, "[음성] 진단: 꼭짓점 하나를 면 너머로 뒤집으면 잡는다")

    log("11. 궤적 리더")
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        wxyz = _write_xyz
        sy, po, ce, _ = _synthetic("cubic", A1, li_cubic=[GT5, GT2])
        good = os.path.join(td, "good.xyz")
        wxyz(good, [(sy, po, ce)] * 3)
        s_, p_, c_ = read_trajectory(good)
        chk(p_.shape == (3, len(sy), 3) and np.allclose(c_, ce) and list(s_) == list(sy), "리더: 3 프레임 · 셀 · 원소 그대로")
        sw = sy.copy()
        sw[[0, -1]] = sw[[-1, 0]]
        bad1 = os.path.join(td, "order.xyz")
        wxyz(bad1, [(sy, po, ce), (sw, po, ce), (sy, po, ce)])
        stops(lambda: read_trajectory(bad1), SystemExit, "프레임 사이 원자 순서가 바뀌면 멈춤", "순서")
        bad2 = os.path.join(td, "npt.xyz")
        wxyz(bad2, [(sy, po, ce), (sy, po, ce * 1.01), (sy, po, ce)])
        stops(lambda: read_trajectory(bad2), SystemExit, "셀이 바뀌면 (NPT) 멈춤", "셀")
        lines = open(good).read().splitlines()
        hdr = os.path.join(td, "hdr.xyz")                             # 열 순서가 pos 다음 species
        with open(hdr, "w") as fh:
            for ln in lines:
                t_ = ln.split()
                if "Properties=" in ln:
                    fh.write(ln.replace("species:S:1:pos:R:3", "pos:R:3:species:S:1") + "\n")
                elif len(t_) == 4:
                    fh.write(f"{t_[1]} {t_[2]} {t_[3]} {t_[0]}\n")
                else:
                    fh.write(ln + "\n")
        stops(lambda: read_trajectory(hdr), SystemExit, "머리줄이 species 다음 pos 가 아니면 (열 순서) 멈춤", "Properties")
        cut = os.path.join(td, "cut.xyz")                             # 마지막 프레임이 쓰다 끊김 (증분 기록 중 죽은 런)
        open(cut, "w").write("\n".join(lines[:-2]) + "\n")
        stops(lambda: read_trajectory(cut), SystemExit, "마지막 프레임이 잘리면 멈춤", "잘렸다")
        nolat = os.path.join(td, "nolat.xyz")
        open(nolat, "w").write("\n".join(ln.split(" Properties=")[0].replace("Lattice=", "Cell=") + " Properties="
                                         + ln.split(" Properties=")[1] if "Properties=" in ln else ln
                                         for ln in lines) + "\n")
        stops(lambda: read_trajectory(nolat), SystemExit, "머리줄에 Lattice= 가 없으면 멈춤", "Lattice")

    log("12. 저장소 V0 (있으면): 카드 12-01 기하 확인 재현")
    v0 = {"comp1": REPO / "db/structures/comp1_V0_k444.xyz", "modelc": REPO / "db/structures/modelc_V0_k663.xyz"}
    if all(p.exists() for p in v0.values()):
        for name, p in v0.items():
            s_, p_, c_ = read_trajectory(p)
            f_ = build_frame(s_, p_[0], c_, name)
            chk(tuple(f_["G1"]["counts_type0_5"]) == CARD_SYSTEMS[name]["G1"],
                f"{name} V0: G1 = {' · '.join(map(str, CARD_SYSTEMS[name]['G1']))} ({CARD_SYSTEMS[name]['total']})")
            want = {"comp1": {"4a": 4, "4d": 0}, "modelc": {"4a": 5, "4d": 3}}[name]
            chk(f_["labels"]["Cl_on"] == want, f"{name} V0: Cl 의 자유 자리 {want} (카드 4d-Cl "
                f"{'0' if name == 'comp1' else '60'} %)")
        s_, p_, c_ = read_trajectory(v0["modelc"])
        iA = np.where(np.isin(s_, ANIONS))[0]
        fr_real = (p_[0][iA] @ np.linalg.inv(c_)) % 1.0
        tr_real = build_tetrahedra(fr_real, c_, A6)
        v_real = 0.0
        for tv in tr_real:
            X = _vert_cart(fr_real, tv, c_)
            v_real += abs(np.linalg.det(X[1:] - X[0])) / 6.0
        chk(len(tr_real) != 170 and abs(v_real - abs(np.linalg.det(c_))) < 1e-6 * abs(np.linalg.det(c_)),
            f"[음성] 실제 modelc V0 음이온의 주기 Delaunay 는 빈틈없는 분할인데 {len(tr_real)} ≠ 170 — 이상 틀로 만드는 이유 "
            "(카드 12-01 기록은 127 · 수는 다르지만 둘 다 170 이 아니다)")
        hotR = _thermal_frames(s_, p_[0], c_, rng2, 30, s_p=0.25, s_free=0.32, s_li=0.3)
        frR_, gR, _, _ = analyse(s_, hotR, c_, "modelc")
        chk(frR_["G1"]["pass"] and gR["G2"]["fraction"] == 1.0 and gR["G3"]["pass"],
            "실제 modelc V0 + 1000 K 꼴 열 잡음 30 프레임: G1 170 · G2 100 % · G3 · 꼭짓점 이미지 대조 통과")
    else:
        log("  · 저장소 V0 파일이 없어 12 번을 건너뛴다 (통과 수가 그만큼 적다)")

    log("13. 카드 MD 설정 대조 · G0 · 상태 (한 곳)")
    good_sc = {"T_K": 600, "save_fs": 100.0, "n_frames": 2000, "prod_ps": 200.0, "dt_fs": 2.0}
    good_rm = {"label": "comp1", "seed": 2, "prod_ps": 200.0, "equilib_ps": 5.0, "supercell": [1, 1, 1],
               "uma_model": "uma-s-1p1", "v0_xyz": "/w/db/structures/comp1_V0_k444.xyz", "temperatures": [600.0],
               "save_traj": True}
    tp = Path("/runs/highT_reseed_traj_comp1/comp1/s2/d0.00_cfg0/T600/traj.xyz")

    def cs(system="comp1", path=tp, nf=2000, save=100.0, sc=good_sc, rm=good_rm):
        return card_settings_check(system, path, nf, save, sc, rm)

    def keys(lst):
        return {x.split(" ")[0].rstrip(":") for x in lst}

    r0 = cs()
    chk(r0["match"] and not r0["unverified"] and r0["halves_100ps"], "설정 대조: 카드 그대로인 기록은 통과 · 못 본 것 0")
    cases = (("시드 5 (run_meta)", dict(rm=good_rm | {"seed": 5}), "seed"),
             ("경로 s5 · run_meta 없음", dict(rm=None, path=Path(str(tp).replace("/s2/", "/s5/"))), "seed"),
             ("dt 1 fs", dict(sc=good_sc | {"dt_fs": 1.0}), "dt_fs"),
             ("100 ps · 1,000 프레임", dict(sc=good_sc | {"prod_ps": 100.0, "n_frames": 1000}, nf=1000), "n_frames"),
             ("저장 50 fs", dict(save=50.0), "save_fs"),
             ("700 K", dict(sc=good_sc | {"T_K": 700}, path=Path(str(tp).replace("T600", "T700"))), "T_K"),
             ("경로 T800 ≠ sidecar 600", dict(path=Path(str(tp).replace("T600", "T800"))), "T_K"),
             ("평형 10 ps", dict(rm=good_rm | {"equilib_ps": 10.0}), "equilib_ps"),
             ("셀 2×2×1", dict(rm=good_rm | {"supercell": [2, 2, 1]}), "supercell"),
             ("UMA 판", dict(rm=good_rm | {"uma_model": "uma-s-1p2"}), "uma_model"),
             ("라벨 modelc", dict(rm=good_rm | {"label": "modelc"}), "label"),
             ("V0 다름", dict(rm=good_rm | {"v0_xyz": "/w/comp1_backupA.xyz"}), "v0_xyz"),
             ("무질서 0.20", dict(path=Path(str(tp).replace("d0.00_cfg0", "d0.20_cfg0"))), "disorder_cfg_dir"),
             ("run_meta temperatures 에 T 없음", dict(rm=good_rm | {"temperatures": [800.0]}), "T_K"),
             ("run_meta 생산 100 ps", dict(rm=good_rm | {"prod_ps": 100.0}), "run_meta.prod_ps"))
    for what, kw, key in cases:
        r_ = cs(**kw)
        chk(not r_["match"] and key in keys(r_["mismatches"]), f"[음성] 설정 대조: {what} → excluded ({key})")
    chk(not cs(nf=1000)["halves_100ps"] and not cs(save=50.0)["halves_100ps"], "설정 대조: 2,000 프레임 · 100 fs 가 아니면 "
        "G4 의 '앞 · 뒤 100 ps' 가 정의되지 않는다")
    ru = cs(rm=None, sc=None, path=Path("/tmp/somewhere/traj.xyz"))
    chk(ru["match"] and {"prod_ps", "dt_fs", "T_K", "seed", "equilib_ps", "supercell", "uma_model", "label", "v0_xyz",
                         "disorder_cfg_dir"} <= keys(ru["unverified"]),
        "설정 대조: 기록이 없으면 '못 봄' 으로 적고 빼지 않는다 (없음 ≠ 다름)")
    clean = {"git_dirty": False, "git_last_commit_for_tool": "f" * 40, "sha256": "0" * 64}
    chk(g0_gate(80, clean)["pass"], "G0: selftest 통과 · 도구 커밋 · 깨끗 → 통과")
    for what, n_, tool_ in (("selftest 건너뜀", None, clean), ("도구를 고친 채", 80, clean | {"git_dirty": True}),
                            ("git 을 못 읽음 (저장소 밖 사본)", 80, clean | {"git_dirty": None}),
                            ("도구 커밋 없음", 80, clean | {"git_last_commit_for_tool": None})):
        chk(not g0_gate(n_, tool_)["pass"], f"[음성] G0: {what} → 못 지남")
    g0p, g0f = g0_gate(80, clean), g0_gate(None, clean)
    sok, sbad = cs(), cs(rm=good_rm | {"seed": 5})
    chk(run_status(g0p, sok, {"pass": True}).startswith("ok — G0–G4"), "상태: 다 지나면 ok")
    chk(run_status(g0f, sok, {"pass": True}).startswith("excluded — G0"), "[음성] 상태: G0 못 지나면 G4 가 지나도 excluded")
    chk(run_status(g0p, sbad, {"pass": True}).startswith("excluded — 카드 설정"), "[음성] 상태: 카드 설정과 다르면 excluded")
    chk(run_status(g0p, sok, {"pass": False}).startswith("not_converged"), "[음성] 상태: G4 못 지나면 not_converged")
    st_u = run_status(g0p, ru, {"pass": True})
    chk(st_u.startswith("ok") and "못 본 설정" in st_u, "상태: 못 본 설정은 ok 에 덧붙여 적는다 (빼지 않는다)")

    log("14. occupancy 배선 (짧은 합성 comp1 궤적 · 드라이버 폴더 배치 · --skip_selftest)")
    import contextlib
    import io
    syE, poE, ceE, _ = _synthetic("cubic", A1)
    frE = build_frame(syE, poE, ceE)
    t5 = [np.asarray(t["ref_frac"]) @ ceE for t in frE["tetrahedra"] if t["type"] == 5][:24]
    syE = np.array(list(syE) + ["Li"] * 24)
    poE = np.concatenate([poE, np.array(t5)])
    with tempfile.TemporaryDirectory() as td:
        run = Path(td) / "comp1" / "s2"
        tdir = run / CARD_CFG_DIR / "T600"
        tdir.mkdir(parents=True)
        _write_xyz(tdir / "traj.xyz", [(syE, poE, ceE)] * 4)
        (tdir / "aimd_results.json").write_text(json.dumps(good_sc | {"n_frames": 4}))
        (run / "run_meta.json").write_text(json.dumps(good_rm))
        out1, out2 = Path(td) / "occ1.json", Path(td) / "occ2.json"
        with contextlib.redirect_stdout(io.StringIO()):
            rc1 = main(["occupancy", "--traj", str(tdir / "traj.xyz"), "--system", "comp1", "--skip_selftest",
                        "--out", str(out1)])
            rc2 = main(["occupancy", "--traj", str(tdir / "traj.xyz"), "--system", "modelc", "--skip_selftest",
                        "--out", str(out2)])
        r1, r2 = json.loads(out1.read_text()), json.loads(out2.read_text())
        chk(rc1 == 0 and r1["status"].startswith("excluded — G0") and keys(r1["card_settings"]["mismatches"]) == {"n_frames"}
            and not r1["card_settings"]["unverified"] and r1["G1"]["pass"] and r1["G4"]["pass"] is False
            and r1["occupancy_by_rc"][str(RC_MAIN)]["p_k"]["5"] == 1.0 and r1["inputs"]["run_meta"]["content"]["seed"] == 2,
            "occupancy: 기록 (sidecar · run_meta) 을 읽어 대조 · G0 건너뜀 → excluded · 4 프레임 → n_frames 만 다름 · p_5 = 1")
        chk(rc2 == 2 and r2["status"].startswith("STOP_G1") and "occupancy_by_rc" not in r2 and "q24_by_r" not in r2,
            "[음성] occupancy: 계를 잘못 주면 (comp1 궤적을 modelc 로) STOP_G1 · 값을 싣지 않는다")
    log(f"selftest PASS ({ok})")
    return ok


def _with(pos, i, x):
    p = np.array(pos, float, copy=True)
    p[i] = x
    return p


def _write_xyz(path, frames_):
    """selftest 용 extxyz (드라이버 traj.xyz 와 같은 머리줄 꼴). frames_ = [(sym, pos, cell), ...]."""
    with open(path, "w") as fh:
        for sy_k, po_k, ce_k in frames_:
            lat = " ".join(f"{x:.8f}" for x in np.asarray(ce_k).ravel())
            fh.write(f"{len(sy_k)}\nLattice=\"{lat}\" Properties=species:S:1:pos:R:3 pbc=\"T T T\"\n")
            for e, (x, y, z) in zip(sy_k, po_k):
                fh.write(f"{e} {x:.8f} {y:.8f} {z:.8f}\n")


def _thermal_frames(sym, pos, cell, rng, n, s_p, s_free, s_bond=0.05, s_li=0.0):
    """selftest 용 열 잡음 프레임 n 개: PS₄ 를 통째로 σ s_p 옮기고 (결합 S 는 P 를 따라감 + σ s_bond) · 자유 음이온 σ s_free ·
    Li σ s_li (모두 성분마다 · Å). 600–1000 K argyrodite 의 원자 변위 크기 (P 0.2–0.25 · 자유 음이온 0.25–0.35 Å)."""
    sym = np.asarray(sym)
    inv = np.linalg.inv(np.asarray(cell, float))
    iP = np.where(sym == "P")[0]
    owner = {}
    for j in np.where(sym == "S")[0]:
        v, _ = min_image((pos[iP] - pos[j]) @ inv, cell, 3.0)
        d = np.linalg.norm(v, axis=1)
        if d.min() < PS_BOND_A:
            owner[int(j)] = int(iP[int(d.argmin())])
    out = []
    for _ in range(n):
        q = np.array(pos, float, copy=True)
        sh = {int(i): rng.normal(0, s_p, 3) for i in iP}
        for i in iP:
            q[i] += sh[int(i)]
        for j in np.where(np.isin(sym, ANIONS))[0]:
            q[j] += (sh[owner[int(j)]] + rng.normal(0, s_bond, 3)) if int(j) in owner else rng.normal(0, s_free, 3)
        li = np.where(sym == "Li")[0]
        q[li] += rng.normal(0, s_li, (len(li), 3))
        out.append(q)
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        _check_env()
        _selftest()
        return 0
    ap = argparse.ArgumentParser(prog="tetra_site_occupancy.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("frame", help="이상 틀 · 짝짓기 · 라벨 · 형 매기기 · G1 (구조 하나)")
    f.add_argument("--xyz", required=True, help="extended xyz (Lattice=) — 첫 프레임을 쓴다")
    f.add_argument("--system", choices=sorted(CARD_SYSTEMS), default=None, help="주면 카드 조성 · G1 셈도 대조")
    f.add_argument("--out", default=None, help="틀 JSON")
    o = sub.add_parser("occupancy", help="궤적 하나 → p_k (r_c 0.3 · 0.5 · 0.7) · q(r) · G0–G4")
    o.add_argument("--traj", required=True, help="traj.xyz (disorder_ensemble_diffusion.py --save_traj)")
    o.add_argument("--system", choices=sorted(CARD_SYSTEMS), required=True)
    o.add_argument("--label", default=None, help="기록용 (예: comp1_s2_T600)")
    o.add_argument("--save_fs", type=float, default=None, help="옆에 aimd_results.json 이 없을 때만")
    o.add_argument("--out", default=None, help="결과 JSON")
    o.add_argument("--skip_selftest", action="store_true", help="G0 selftest 를 건너뛴다 (결과에 'G0 미확인' 으로 남는다)")
    a = ap.parse_args(argv)
    return cmd_frame(a) if a.cmd == "frame" else cmd_occupancy(a)


if __name__ == "__main__":
    sys.exit(main())
