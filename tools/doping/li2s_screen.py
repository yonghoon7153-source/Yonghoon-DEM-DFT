#!/usr/bin/env python3
"""li2s_screen.py — Li₂S 양극 도핑 거르기 0 단계 도구: 형식 있는 값 · 매니페스트 (봉인 · 해시) · 자리 검사 · E1–E4 · 문 G0–G4 ·
순위 · UMA 구동기 (이완 · B₀ · NEB). 계산은 하지 않는다 — 기계 블록이 이 함수들을 부르고, 판독은 봉인된 매니페스트 아래서만 한다.

왜 (2026-12-08 · 트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자)
  카드 db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json (active · D-2026-12-08-li2s-cathode-doping-screen ·
  개정 2 그대로 비준) §11 도구 계획을 옮긴다. 카드를 다시 설계하지 않는다 — 카드가 열어 둔 곳은 OPEN_DECISIONS 에 원문을
  인용해 두고, 사용자가 고르기 전에는 매니페스트를 봉인하지 않는다 (봉인 = 0 단계 전 · 판독 코드가 해시를 확인).

사다리 (CLAUDE.md 코드 규율)
  · 궤도 · 문법 · 먼 자리 · 홉 = tools/doping/li2s_orbits.py (새 파일 · 같은 날 · 비슷한 도구 없음)
  · 껍질 LP = tools/cascade/dissolution_energy.py shell_lp (넓힘) · 띠틈 = tools/sei/extract_gap.gap_from_text (그대로 부름)
  · 홉 수 검산 = tools/sei/collect_neb.hop_check (그대로) · UMA 계산기 = tools/doping/run_uma_screening.load_uma_calc (그대로)
  · QE 입력 (중성 셀) = tools/sei/build_neb_inputs.neutral_cell_inputs (넓힘)
  · 여기 새로 둔 것: 값 형식 · 단위 · 매니페스트 · 자리 검사 · 문 · 순위 · 고정 셀 이완 (응력 기록 — run_uma_screening.relax_structure 는
    응력을 안 남기고 수렴을 걸음 수로 판정해서 쓰지 않았다) · B₀ 7 점 맞춤 · UMA NEB 구동기.

값 형식 (카드 §11 형식_있는_기록)
  값마다 {'status', 'value', 'unit', ...} — status ∈ ok · undefined (정의 안 됨) · failed · flagged (표지 이름 = flags) ·
  없는 값은 value None (0 · NaN 금지 · 검사가 막는다) · ok · flagged 는 유한한 숫자 · 순위 · 평균 · 문턱 판정은 ok 만 쓴다.
  단위 ∈ eV/cell · eV/cluster (묶음) · eV/atom · eV (사건 — E2 · 장벽 · 띠틈) · eV/Å · GPa · Å · Å³ — 바꾸려면 원자 수 · 묶음 수를
  명시하는 함수를 거친다 (81 원자 · 15 meV/atom = 1.215 eV/셀). 섞으면 UnitMismatch.

매니페스트 (카드 §11) — manifest-init → (기계 블록) probe-software · pp-fill · mp-fill · host-fill · b0-fit → decide (사용자) → manifest-seal
  비어 있는 기계 칸 · 안 고른 결정이 하나라도 있으면 봉인을 거부한다 (빈 칸을 ok 로 보지 않는다) · 봉인 뒤에는 고치지 않는다 ·
  readout 은 봉인 해시 = 결과 파일의 manifest_sha256 일 때만 돈다.

⛔ 이 도구가 못 하는 것
  · UMA · QE 를 여기서 돌리지 않는다 (구동기는 기계 블록용 · selftest 는 장난감 계산기로 배관만 본다).
  · 결정 (OPEN_DECISIONS) 을 대신 고르지 않는다 — 권고만 적는다. 고르지 않은 결정이 필요한 함수는 OpenDecision 으로 멈춘다.
  · 자리 검사는 이상 격자 자리로의 최근접 배정만 본다 — 결합 · 배위 변화 (자리는 그대로인데 국소 구조가 바뀜) 는 못 본다.
  · E_eff 는 순위 열쇠일 뿐 — 확산계수 · 전도도 · Ea 가 아니다 (카드 §5 · §12 ⚠) · 장벽을 문장에 쓸 때는 hop_line 한 줄을 같이.
  · G0 ⑤ 의 '순서 일치' 는 엄격한 순서만 본다 — 같은 값 (동점) 이 있으면 '판정 불가' 로 둔다 (카드에 동점 규칙 없음).
  · NEB 극대 셈은 수치 허용 없이 엄격 비교다 (같은 값이 이어지면 하나의 봉우리) · 극대 0 개도 '안장점 하나 아님' 이다.

  python3 tools/doping/li2s_screen.py --selftest                     # ①–⑪ (음성 포함) + 배관
  python3 tools/doping/li2s_screen.py manifest-init --out <m.json>
  python3 tools/doping/li2s_screen.py manifest-check --manifest <m.json>
  python3 tools/doping/li2s_screen.py decide --manifest <m.json> --id D05 --choice note      # 사용자가 고른 뒤에만
  python3 tools/doping/li2s_screen.py manifest-seal --manifest <m.json>
  python3 tools/doping/li2s_screen.py readout --manifest <m.json> --results <r.json> --out <o.json>
"""
import argparse
import copy
import hashlib
import itertools
import json
import math
import os
import sys
from datetime import date

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(ROOT, 'tools', 'cascade'))
sys.path.insert(2, os.path.join(ROOT, 'tools', 'sei'))
import li2s_orbits as O  # noqa: E402

CARD_PATH = 'db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json'
DECISIONS_PATH = 'db/governance/decisions.json'
DECISION_ID = 'D-2026-12-08-li2s-cathode-doping-screen'
KB_EV = 8.617333262e-5
GPA_A3_TO_EV = 6.241509e-3            # 1 GPa·Å³ (P²V/B 의 단위)
EV_A3_TO_GPA = 160.21766208

STATUSES = ('ok', 'undefined', 'failed', 'flagged')
UNITS = ('eV/cell', 'eV/cluster', 'eV/atom', 'eV', 'eV/Å', 'GPa', 'Å', 'Å³')
HOLD_FLAGS = ('검색 불완전', '안장점 하나 아님', 'site_reconstructed')    # 카드 §12 보류

# 카드 문턱 (§2 · §4 · §12) — 값 · 단위. 결정이 고르는 것 (G2 · G4 범위 · 동점 묶기 …) 은 OPEN_DECISIONS 로.
THRESH = {
    'site_disp': (1.0, 'Å'), 'spectator_disp': (0.8, 'Å'), 'far_asym': (0.03, 'eV'),
    'G0_1_rel_mae': (0.10, 'eV/cell'), 'G0_2_force_global': (0.15, 'eV/Å'), 'G0_2_force_local': (0.20, 'eV/Å'),
    'G0_3_sign_min': (0.10, 'eV/cell'), 'G0_4_E2_abs': (0.10, 'eV'), 'G0_4_sign_min': (0.05, 'eV'),
    'G0_5_E1_abs': (0.15, 'eV/cluster'), 'G0_6_E3_abs': (0.10, 'eV'),
    'G1_dgap': (0.10, 'eV'), 'G1_ionic_record': (0.05, 'eV'),
    'G2_ceiling': (1.0, 'eV/cluster'), 'G3_P': (1.5, 'GPa'), 'G3_sdev': (1.0, 'GPa'),
    'G4_E2': (0.05, 'eV'), 'G4_E3': (0.04, 'eV'), 'rank_tie': (0.05, 'eV'), 'site_undetermined': (0.10, 'eV/cluster'),
}
G2_XREF, G2_TREF = 0.02, 773.0
G2_LITERAL = 0.261
G2_FORMULA = KB_EV * G2_TREF * math.log(1.0 / G2_XREF)
K_STAGE2 = 5
UMA_RELAX = {'fmax_eV_A': 0.05, 'steps': 1500, 'optimizer': 'FIRE', 'doped_cell': 'fixed (무도핑 이완 격자 × 3)',
             'phases_and_host': 'cell + ions (FrechetCellFilter)'}
UMA_NEB = {'images': 7, 'climb': True, 'initial_path': 'idpp', 'spring_eV_A2': 0.1, 'optimizer': 'FIRE', 'fmax_eV_A': 0.03,
           'steps': 1500}
QE = {'convention': 'SEI NEB (tools/sei/build_neb_inputs.py 절연체 갈래)', 'ecutwfc_Ry': 60.0, 'ecutrho_Ry': 480.0,
      'smearing': 'gaussian', 'degauss_Ry': 0.005, 'path_thr': 0.05, 'num_of_images': 7, 'neb_stages': 'no-CI → CI auto (restart)',
      'tot_charge': 0.0, 'jellium': False, 'pp_library': 'GBRV v1.4', 'e4_nscf_occupations': 'fixed', 'e4_nscf_k': [4, 4, 4],
      'e4_nscf_shift': [0, 0, 0]}
STAGE0_PP_ELEMENTS = ('Li', 'S', 'Zr', 'Cu', 'I', 'Se')
PP_EXPECTED = {   # db/inputs/li2s_neb_cellconv_2026_10_09/pseudo/ (10-09 vc-relax · SEI NEB 와 같은 파일)
    'Li': ('li_pbe_v1.4.uspp.F.UPF', '02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5'),
    'S': ('s_pbe_v1.4.uspp.F.UPF', '84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df'),
}

# 카드 §12 1 단계 명단 (새 도펀트 27 + 내부 대조 2) · 기준 넷 (0 단계)
ROSTER = (
    *[(e, 'iso', (('8c', 0),)) for e in ('Na', 'K', 'Ag')], *[(e, 'iso', (('4a', 0),)) for e in ('O', 'Te')],
    *[(e, 'M2+', (('8c', 1),)) for e in ('Mg', 'Ca', 'Sr', 'Zn')],
    *[(e, 'X-', (('4a', 1),)) for e in ('F', 'Cl', 'Br')],
    *[(e, 'M3+', (('8c', 2), ('4b', 3))) for e in ('Al', 'Ga', 'In', 'Sc', 'Y', 'La')],
    *[(e, 'M4+', (('8c', 3), ('4b', 4))) for e in ('Si', 'Ge', 'Sn', 'Ti', 'Hf')],
    *[(e, 'M5+', (('8c', 4), ('4b', 5))) for e in ('P', 'Sb', 'Nb', 'Ta')],
    ('Cu', 'internal', (('8c', 0),)), ('I', 'internal', (('4a', 1),)),
)
REFERENCES = (('Se', 'ref', (('4a', 0),)), ('Cu+I', 'ref', (('8c+4a', 1),)), ('Zr', 'ref', (('8c', 3), ('4b', 4))))
CARD_STAGE1_TOTAL = 33224

# 카드가 열어 둔 곳 — 원문 인용 · 선택지 · 권고 (고르는 것은 사용자). 매니페스트 봉인 전에 다 골라야 한다.
OPEN_DECISIONS = (
    ('D01', 'UMA NEB 상 수', "§11 UMA_NEB: '상 7 · CI · IDPP 첫 경로 · 스프링 0.1 eV/Å² · FIRE · fmax 0.03 eV/Å · 1500 걸음'",
     {'interior': '안쪽 7 (끝 포함 9) — tools/neb_diffusion/argyrodite_cage_neb.py N_IMAGES 선례',
      'total': '끝 포함 7 (안쪽 5) — QE num_of_images 7 (SEI 규약) 과 같은 셈'}, 'interior'),
    ('D02', 'UMA NEB CI 시작 · 걸음 나눔', "§11 UMA_NEB: '… CI · … · fmax 0.03 eV/Å · 1500 걸음' (띠 단계 · 걸음 나눔 없음)",
     {'from_start': 'CI 를 처음부터 · 1500 걸음 한 번',
      'staged': 'CI 없는 띠 (fmax 0.05) → CI (fmax 0.03) · 합계 1500 걸음 — argyrodite_cage_neb · SEI DFT (no-CI → CI) 선례'},
     'staged'),
    ('D03', 'UMA NEB 접선', '§11 UMA_NEB 에 접선 방법이 없다',
     {'aseneb': 'ASE 기본', 'improvedtangent': 'argyrodite_cage_neb 선례'}, 'improvedtangent'),
    ('D04', 'Cu/I 탈출 홉 집합', "§2 E3 (나): '탈출 — 첫 → 둘째 껍질 홉만 … C* 의 첫 껍질 공공마다' · §2 E2: '근처 = N₁(Cu) ∪ N₁(I) (어느 쪽인지 기록)'",
     {'union': 'N₁(Cu) ∪ N₁(I) → (N₂(Cu) ∪ N₂(I)) − N₁ 합집합', 'per_defect': 'N₁(Cu) → N₂(Cu) · N₁(I) → N₂(I) 따로',
      'cu_only': '8c Cu 둘레만'}, 'union'),
    ('D05', "'비대칭' 표지의 효과",
     "§2 E3: '|E_f − E_i| > 0.03 eV 면 먼 경로 '비대칭' 표지' · §11: 'status = … flagged (표지 이름) · 순위 · 평균 · 문턱 판정은 "
     "status = ok 만' · §12 보류: '열쇠에 쓰는 값에 표지 ('검색 불완전' · '안장점 하나 아님' · site_reconstructed 만 남음) 가 있거나 status ≠ ok 면'",
     {'hold': "status flagged → 순위 보류 (§11 대로)", 'note': "기록만 · status ok 유지 (§12 보류 목록 셋만 보류)"}, 'note'),
    ('D06', 'G0 ① MAE 묶기 · 기준 배치를 평균에 넣나',
     "§4 G0 ①: '같은 조성 배치 사이 상대 에너지 MAE ≤ 0.10 eV/셀 (조성 묶음마다 UMA C* 를 0 으로 · Zr 8c · 4b 는 같은 조성이라 한 묶음)'",
     {'group=pooled|per_group': '두 묶음 (Cu/I 2 비교 · Zr 5 비교) 을 합친 MAE 하나 · 묶음마다 MAE ≤ 0.10',
      'ref=exclude|include': '기준 (UMA C*) 자신의 0 오차를 평균에서 뺀다 · 넣는다 (Cu/I 는 2 대 3 항 — 평균이 ⅔ 로 묽어진다)'},
     'group=per_group;ref=exclude'),
    ('D07', 'G0 ② 힘 RMSE 정의',
     "§4 G0 ②: '힘 벡터 RMSE: 전역 ≤ 0.15 eV/Å · 결함 국소 (도펀트 + 그 첫 껍질 + 공공 첫 껍질) ≤ 0.20 eV/Å' · "
     "'역방향 (DFT 이완 구조 → UMA 단일점) = E4 이온 이완 4 + DFT NEB 끝점 4'",
     {'norm=vector|component': '원자마다 |ΔF| 의 RMS (vector) · 성분 RMS (component · vector/√3)',
      'structures=forward|forward+reverse': '앞방향 11 만 · 앞 + 역방향 19 (agy 회신 권고)',
      'local=li_sublattice|nearest_any|union': 'Li 부격자 첫 껍질 · 종류 무관 최근접 배위 껍질 (Zr 둘레 S 넷 …) · 둘 다',
      'aggregate=per_structure|pooled': '구조마다 문턱 · 구조 전부 한 RMSE'},
     'norm=vector;structures=forward+reverse;local=union;aggregate=per_structure'),
    ('D08', 'G0 ③ 에너지 출처', "§4 G0 ③: 'Zr 8c 대 4b 에너지 차의 부호 일치 (|ΔE_DFT| ≥ 0.10 eV 일 때만 시험)'",
     {'forward_single_points': 'UMA 이완 C* 둘의 DFT 단일점 (고르기 11 안)', 'dft_relaxed': 'E4 DFT 이온 이완 C* 둘'},
     'forward_single_points'),
    ('D09', 'G2 층 1 문턱 값', "§4 G2: '문턱 = k_B·T_ref·ln(1/x_ref) · x_ref = 0.02 … T_ref = 773 K … → 0.261 eV/묶음'",
     {'literal': '0.261 (적힌 값)', 'formula': f'{G2_FORMULA:.5f} (식 그대로 · 0.261 은 반올림)'}, 'formula'),
    ('D10', 'G3 ‖σ_dev‖ 노름', "§4 G3: '응력 표지: |P| > 1.5 GPa 또는 ‖σ_dev‖ > 1.0 GPa'",
     {'frobenius': '√(s:s)', 'von_mises': '√(3/2 · s:s)', 'max_abs_eig': '편차 응력 고유값 절댓값 최대'}, 'frobenius'),
    ('D11', 'UMA B₀ 7 점 부피', "§2 E1: 'B = 그 방법의 Li₂S B₀ — UMA 는 7 점 E(V) 로 0 단계 전에 봉인' (부피 범위 없음)",
     {'pm6': 'V/V₀ 0.94 … 1.06 (0.02 간격 · 등방 · 프리미티브 Li₂S 는 내부 좌표가 대칭으로 고정)',
      'pm3': 'V/V₀ 0.97 … 1.03 (0.01 간격 · run_eos_10sweep 선례)', 'b2o3': 'V/V₀ 0.96 … 1.08 (0.02 간격 · b2o3_eos 선례)'}, 'pm6'),
    ('D12', 'G4 둘째 껍질 밖 결함 심기', "§4 G4 (가): 'C* 의 국소 배치 (도펀트 둘레 둘째 껍질까지) 를 그대로 심고 먼 자리 · 먼 경로는 같은 규칙으로 다시 고른다'",
     {'vector': '둘째 껍질 밖 공공도 같은 상대 벡터로 심기', 'refuse': '멈추고 사용자 결정'}, 'vector'),
    ('D13', 'G4 0.04 문턱 범위', "§4 G4 (가): 'E2 (|Δ| > 0.05 eV) · E3 먼 KRA 와 ΔE3 = 근처 (탈출 최소) − 먼 KRA (|Δ| > 0.04 eV)'",
     {'both': '먼 KRA 와 ΔE3 둘 다 0.04', 'dE3_only': 'ΔE3 만 0.04 · 먼 KRA 는 기록'}, 'both'),
    ('D14', '순위 동점 묶기', "§12 동점: '|ΔE_eff| < 0.05 eV (UMA 기록 문턱) 면 k_V 큰 쪽 → E1_corr 낮은 쪽 → 원소 기호 순' (0.05 는 이행적이지 않다)",
     {'leader': 'E_eff 순으로 맨 앞 값에서 0.05 안을 한 묶음', 'chain': '이웃끼리 0.05 안이면 이어 붙임'}, 'leader'),
    ('D15', '내부 대조 I_S + V_Li 의 순위 자리',
     "§12: '내부 대조 … I_S + V_Li (4a + 1V · 전수 5)' · '대상 = k_V ≥ 1 도펀트 중 G2 층 1 · 2' · '기준_넷 = … 순위 자리를 차지하지 않는다' · '내부 대조 둘은 2 단계 E4'",
     {'ranked': 'k_V 1 이라 순위 자리를 차지', 'marked': "'내부 대조' 표지 · 자리 안 차지 (어차피 2 단계 E4)"}, 'marked'),
    ('D16', 'E1 의 도핑 셀 에너지', "§2 E1: 'E1_raw = [E(도핑 셀) − min_α Σ_p α_p E_p] / N_dop' · §2 E2: 'C* = 검색한 배치 중 최저 (site_reconstructed 표지 없는 것)'",
     {'cstar': 'C* (표지 없는 최저) · 표지 포함 최저는 기록', 'global_min': '표지 포함 전체 최저'}, 'cstar'),
)
DECISION_OPTIONS = {d[0]: d[3] for d in OPEN_DECISIONS}


class TypedError(ValueError):
    pass


class UnitMismatch(ValueError):
    pass


class GateRefused(RuntimeError):
    pass


class ReadoutRefused(RuntimeError):
    pass


OpenDecision = O.OpenDecision
Undefined = O.Undefined


# ---------------------------------------------------------------- 값 형식
def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def ok(value, unit, **meta):
    if not _num(value):
        raise TypedError(f'ok 값은 유한한 숫자여야 한다 ({value!r}) — 없으면 undefined/failed 로')
    if unit not in UNITS:
        raise TypedError(f'모르는 단위 {unit!r}')
    return dict(meta, status='ok', value=float(value), unit=unit)


def flagged(value, unit, flags, **meta):
    flags = sorted({str(f) for f in flags})
    if not flags:
        raise TypedError('flagged 는 표지 이름이 있어야 한다')
    if not _num(value):
        raise TypedError(f'flagged 값도 유한한 숫자 ({value!r}) — 기록용 값이 없으면 failed')
    if unit not in UNITS:
        raise TypedError(f'모르는 단위 {unit!r}')
    return dict(meta, status='flagged', value=float(value), unit=unit, flags=flags)


def undefined(reason, unit=None, **meta):
    return dict(meta, status='undefined', value=None, unit=unit, reason=str(reason))


def failed(reason, unit=None, **meta):
    return dict(meta, status='failed', value=None, unit=unit, reason=str(reason))


def check(tv):
    """값 형식 검사 — 없는 값이 0 · NaN 으로 들어오면 여기서 막힌다."""
    if not isinstance(tv, dict) or tv.get('status') not in STATUSES:
        raise TypedError(f'형식 있는 값이 아니다: {tv!r}')
    st, v = tv['status'], tv.get('value')
    if st in ('ok', 'flagged'):
        if not _num(v):
            raise TypedError(f'{st} 값이 유한한 숫자가 아니다: {v!r}')
        if tv.get('unit') not in UNITS:
            raise TypedError(f"모르는 단위 {tv.get('unit')!r}")
        if st == 'flagged' and not tv.get('flags'):
            raise TypedError('flagged 인데 표지가 없다')
    else:
        if v is not None:
            raise TypedError(f'{st} 값은 None 이어야 한다 (0 · NaN 금지): {v!r}')
        if not tv.get('reason'):
            raise TypedError(f'{st} 는 이유가 있어야 한다')
    return tv


def is_ok(tv):
    return check(tv)['status'] == 'ok'


def with_flags(tv, *flags):
    check(tv)
    if tv['status'] in ('undefined', 'failed') or not flags:
        return tv
    meta = {k: v for k, v in tv.items() if k not in ('status', 'value', 'unit', 'flags')}
    return flagged(tv['value'], tv['unit'], list(tv.get('flags', [])) + list(flags), **meta)


def with_note(tv, text):
    out = dict(check(tv))
    out['notes'] = list(out.get('notes', [])) + [str(text)]
    return out


def _same_unit(a, b):
    if a.get('unit') is not None and b.get('unit') is not None and a['unit'] != b['unit']:
        raise UnitMismatch(f"단위가 다르다: {a['unit']} 대 {b['unit']} — 원자 수 · 묶음 수를 명시해 바꾼 뒤 비교한다")


def sub(a, b):
    """a − b (같은 단위만). 하나라도 undefined/failed 면 그 상태 · flagged 면 표지를 합친다."""
    check(a), check(b), _same_unit(a, b)
    bad = [x for x in (a, b) if x['status'] in ('undefined', 'failed')]
    if bad:
        st = 'failed' if any(x['status'] == 'failed' for x in bad) else 'undefined'
        why = ' · '.join(x['reason'] for x in bad)
        return (failed if st == 'failed' else undefined)(f'입력이 값이 아니다: {why}', a.get('unit'))
    fl = sorted(set(a.get('flags', [])) | set(b.get('flags', [])))
    v = a['value'] - b['value']
    return flagged(v, a['unit'], fl) if fl else ok(v, a['unit'])


def _count(n):
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise TypedError(f'개수는 양의 정수로 명시한다 ({n!r})')
    return n


def _rescale(tv, unit_from, unit_to, factor):
    check(tv)
    if tv['unit'] != unit_from:
        raise UnitMismatch(f"{unit_from} 이 아니라 {tv['unit']} 이다")
    out = dict(tv, unit=unit_to)
    if tv['status'] in ('ok', 'flagged'):
        out['value'] = tv['value'] * factor
    return out


def per_cluster(tv, n_dop):
    return _rescale(tv, 'eV/cell', 'eV/cluster', 1.0 / _count(n_dop))


def per_atom(tv, n_atoms):
    return _rescale(tv, 'eV/cell', 'eV/atom', 1.0 / _count(n_atoms))


def cell_from_atom(tv, n_atoms):
    return _rescale(tv, 'eV/atom', 'eV/cell', float(_count(n_atoms)))


def as_event(tv):
    """eV/cell 의 두 셀 에너지 차 → 사건 하나의 에너지 (eV · E2 는 '공공 하나 기준')."""
    return _rescale(tv, 'eV/cell', 'eV', 1.0)


def thr(name, value=None):
    v, u = THRESH[name] if value is None else (value, THRESH[name][1])
    return ok(v, u, threshold=name)


def at_most(tv, t):
    """tv ≤ t (같은 단위). ok 가 아니면 None (판정하지 않는다)."""
    check(tv), check(t), _same_unit(tv, t)
    return (tv['value'] <= t['value']) if tv['status'] == 'ok' else None


def mean_ok(vals, unit):
    """ok 값만의 평균 (제외한 수를 같이). ok 가 하나도 없으면 undefined."""
    use = []
    for v in vals:
        check(v)
        if v.get('unit') not in (None, unit):
            raise UnitMismatch(f"평균 단위 {unit} 대 {v['unit']}")
        if v['status'] == 'ok':
            use.append(v['value'])
    if not use:
        return undefined('ok 값이 없다', unit, n_used=0, n_excluded=len(vals))
    return ok(sum(use) / len(use), unit, n_used=len(use), n_excluded=len(vals) - len(use))


# ---------------------------------------------------------------- 결정 · 매니페스트
COMPOUND = {d[0]: {k.split('=', 1)[0]: tuple(k.split('=', 1)[1].split('|')) for k in d[3]}
            for d in OPEN_DECISIONS if all('=' in k for k in d[3])}


def need(dec, did):
    """사용자가 고른 결정을 꺼낸다. 없거나 선택지 밖이면 OpenDecision. 여러 칸 결정 (D06 · D07) 은 'a=x;b=y' → {a: x, b: y}."""
    ch = (dec or {}).get(did)
    if did in COMPOUND:
        want = COMPOUND[did]
        parts = dict(p.split('=', 1) for p in (ch or '').split(';') if '=' in p)
        if set(parts) != set(want) or any(parts[k] not in want[k] for k in want):
            rec = next(d[4] for d in OPEN_DECISIONS if d[0] == did)
            raise OpenDecision(f'{did} 를 고르지 않았다 (칸마다 하나씩) — 꼴: {rec} (사용자 결정)')
        return parts
    if ch not in DECISION_OPTIONS.get(did, {}):
        raise OpenDecision(f'{did} 를 고르지 않았다 — 선택지 {list(DECISION_OPTIONS.get(did, {}))} (사용자 결정)')
    return ch


def decisions_from_manifest(m):
    return {d['id']: d.get('chosen') for d in m.get('open_decisions', [])}


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for blk in iter(lambda: fh.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def _canon_json(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def manifest_hash(m):
    return hashlib.sha256(_canon_json({k: v for k, v in m.items() if k != 'seal'})).hexdigest()


def decision_state(root=ROOT, did=DECISION_ID):
    d = json.load(open(os.path.join(root, DECISIONS_PATH), encoding='utf-8'))
    for x in d.get('decisions', []):
        if x.get('id') == did:
            return x.get('decision_state')
    return None


def chemsys_list():
    out = []
    for e, _, _ in ROSTER:
        out.append('-'.join(sorted({'Li', 'S', e})))
    out += ['-'.join(sorted({'Li', 'S', 'Se'})), '-'.join(sorted({'Li', 'S', 'Cu', 'I'})), '-'.join(sorted({'Li', 'S', 'Zr'}))]
    return sorted(set(out))


def roster_counts(cell=None):
    """명단마다 배치 수 (전수 ≤ N_cap 이면 전수 · 넘으면 문법) — Burnside 셈 (빠름)."""
    cell = cell or O.Cell(3)
    rows, total = [], 0
    for e, grp, states in ROSTER + REFERENCES:
        for kind, k in states:
            anion = kind == '8c+4a'
            fam = O.Family(cell, '8c' if anion else kind, k, anion=anion)
            n_full = fam.burnside()
            n_s = n_full if n_full <= O.N_CAP else fam.burnside(fam.grammar_sites())
            rows.append({'element': e, 'group': grp, 'site': kind, 'k_V': k, 'family': fam.label, 'n_full': n_full,
                         'n_searched': n_s, 'mode': 'full' if n_full <= O.N_CAP else 'grammar_shells_1_2'})
            if grp != 'ref':
                total += n_s
    return rows, total


def manifest_template(root=ROOT):
    rows, total = roster_counts()
    if total != CARD_STAGE1_TOTAL:
        raise RuntimeError(f'1 단계 배치 합계 {total} ≠ 카드 {CARD_STAGE1_TOTAL} — 명단 옮김이 틀렸다')
    a_dft = (4 * O.V_PRIM_DFT) ** (1 / 3)
    return {
        'schema': 'li2s_cathode_doping_manifest/v1',
        'created': date.today().isoformat(),
        'card': {'path': CARD_PATH, 'sha256': _sha256_file(os.path.join(root, CARD_PATH)), 'decision': DECISION_ID,
                 'decision_state_at_init': decision_state(root)},
        'software': {'fairchem': None, 'uma_checkpoint': {'name': 'uma-s-1p1', 'task': 'omat', 'file': None, 'sha256': None},
                     'qe': None, 'ase': None, 'pymatgen': None},
        'pseudopotentials': {'library': 'GBRV v1.4',
                             'files': {e: {'file': None, 'sha256': None,
                                           **({'expected_file': PP_EXPECTED[e][0], 'expected_sha256': PP_EXPECTED[e][1]}
                                              if e in PP_EXPECTED else {})} for e in STAGE0_PP_ELEMENTS}},
        'mp_snapshot': {'query_date': None, 'db_version': None, 'window_eV_per_atom': 0.10, 'chemsys': chemsys_list(),
                        'entries': None, 'manifest_shell_sha256': None,
                        'rule': '부분계 전부 · 화학식마다 E_hull ≤ 0.10 전부 + 실험 관측 최저 (dissolution_energy.py shell-fetch)',
                        'id_note': '옮기는 중인 id 는 둘 다 — 응답은 지금 id 만 준다 (옛 id 는 따로 물어 legacy_ids 에)', 'legacy_ids': {},
                        'id_migration_note': None},
        'host': {'dft': {'source': 'db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153/01_vcrelax.out',
                         'V_prim_A3': O.V_PRIM_DFT, 'a_conv_A': a_dft},
                 'uma': {'prim_cell_A': None, 'a_conv_A': None, **UMA_RELAX}},
        'uma_li2s_B0': {'n_points': 7, 'eos': 'birchmurnaghan', 'volume_fractions': None, 'volumes_A3': None, 'energies_eV': None,
                        'B0_GPa': None, 'V0_A3': None},
        'enumeration': {'cell': '프리미티브 fcc 3×3×3 (Li₅₄S₂₇ · 81 원자) · G4 탐침 4×4×4',
                        'orbit_id': "'<묶음>|n<n>|X<4a>|V<8c>' — 자리 고정 대칭군 안 (정렬 X, 정렬 V) 사전순 최소 (li2s_orbits.py)",
                        'n_cap': O.N_CAP, 'grammar': '공공을 도펀트 첫 · 둘째 껍질에만 (8c 18 · 4b 32) — 전체 궤도 > N_cap 일 때',
                        'roster': rows, 'stage1_total': total, 'evidence': O.EVIDENCE_DIR},
        'g0_selection': {'rule': "기준마다 {C* · UMA 둘째 · 풀어낸 상태} — Cu/I 3 · Zr8c 3 · Zr4b 3 · Se_S 1 · 무도핑 1 = DFT 단일점 11 "
                                 "(UMA 이완 구조 · 상한 20) · 역방향 = E4 이온 이완 4 + DFT NEB 끝점 4 (카드 §4 G0)",
                         'n_forward': 11, 'cap': 20, 'n_reverse': 8},
        'thresholds': {k: {'value': v, 'unit': u} for k, (v, u) in THRESH.items()},
        'g2': {'x_ref': G2_XREF, 'T_ref_K': G2_TREF, 'literal_eV_cluster': G2_LITERAL, 'formula_eV_cluster': G2_FORMULA,
               'which': 'D09'},
        'ranking_rule': {'targets': 'k_V ≥ 1 · G2 층 1 · 2', 'state': '8c · 4b 중 E1_corr 낮은 쪽 · 차 < 0.10 → 자리 미정',
                         'key': 'E_eff = max(E3_탈출_최소, −E2 + E3_먼_KRA) · 작을수록 위 · 첫 껍질 공공 없으면 탈출 항 빠짐',
                         'ties': '|ΔE_eff| < 0.05 → k_V 큰 쪽 → E1_corr 낮은 쪽 → 원소 기호 (묶기 = D14)',
                         'hold': list(HOLD_FLAGS) + ['status ≠ ok'], 'K': K_STAGE2,
                         'references': "'기준' 표지 · 자리 안 차지", 'isoelectronic': '따로 표 · 순위 밖'},
        'uma_neb': UMA_NEB, 'uma_relax': UMA_RELAX, 'qe': QE,
        'open_decisions': [{'id': d[0], 'topic': d[1], 'card_quote': d[2], 'options': d[3], 'recommendation': d[4],
                            'chosen': None} for d in OPEN_DECISIONS],
    }


REQUIRED_FIELDS = (
    'software.fairchem', 'software.uma_checkpoint.file', 'software.uma_checkpoint.sha256', 'software.qe', 'software.ase',
    'software.pymatgen', *[f'pseudopotentials.files.{e}.{k}' for e in STAGE0_PP_ELEMENTS for k in ('file', 'sha256')],
    'mp_snapshot.query_date', 'mp_snapshot.db_version', 'mp_snapshot.entries', 'mp_snapshot.manifest_shell_sha256',
    'mp_snapshot.id_migration_note',
    'host.uma.prim_cell_A', 'host.uma.a_conv_A', 'uma_li2s_B0.volume_fractions', 'uma_li2s_B0.volumes_A3',
    'uma_li2s_B0.energies_eV', 'uma_li2s_B0.B0_GPa', 'uma_li2s_B0.V0_A3',
)


def _get(m, path):
    cur = m
    for k in path.split('.'):
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


def _empty(v):
    return v is None or (isinstance(v, (str, list, dict, tuple)) and len(v) == 0)


def manifest_missing(m, root=ROOT):
    """봉인을 막는 것 전부: 빈 기계 칸 · 안 고른 결정 · 기대 해시와 다른 PP · 카드 파일 바뀜 · 결정 active 아님."""
    miss = [f'빈 칸 {p}' for p in REQUIRED_FIELDS if _empty(_get(m, p))]
    for d in m.get('open_decisions', []):
        try:
            need({d['id']: d.get('chosen')}, d['id'])
        except OpenDecision:
            miss.append(f"결정 {d['id']} ({d['topic']}) 안 고름")
    for e, info in (_get(m, 'pseudopotentials.files') or {}).items():
        if info.get('expected_sha256') and info.get('sha256') and info['sha256'] != info['expected_sha256']:
            miss.append(f'PP {e} 해시가 10-09 파일과 다르다')
    ent = _get(m, 'mp_snapshot.entries') or {}
    lost = [c for c in (_get(m, 'mp_snapshot.chemsys') or []) if c not in ent]
    if ent and lost:
        miss.append(f'MP 스냅숏에 없는 계 {lost}')
    if _get(m, 'mp_snapshot.window_eV_per_atom') != 0.10:
        miss.append('MP 창이 카드 0.10 이 아니다')
    try:
        if _sha256_file(os.path.join(root, CARD_PATH)) != _get(m, 'card.sha256'):
            miss.append('카드 파일이 매니페스트를 만든 뒤 바뀌었다')
    except OSError:
        miss.append('카드 파일이 없다')
    if decision_state(root) != 'active':
        miss.append(f'{DECISION_ID} 가 active 가 아니다')
    return miss


def seal_manifest(m, root=ROOT):
    if m.get('seal'):
        raise ReadoutRefused('이미 봉인됐다 — 봉인 뒤에는 고치지 않는다')
    miss = manifest_missing(m, root)
    if miss:
        raise ReadoutRefused('봉인 거부 — ' + ' · '.join(miss))
    out = copy.deepcopy(m)
    out['seal'] = {'sha256': manifest_hash(out), 'sealed_at': date.today().isoformat()}
    return out


def verify_sealed(m, root=ROOT):
    s = m.get('seal') or {}
    if not s.get('sha256'):
        raise ReadoutRefused('봉인 안 된 매니페스트 — 판독하지 않는다')
    if manifest_hash(m) != s['sha256']:
        raise ReadoutRefused('매니페스트 해시가 봉인과 다르다 (봉인 뒤 고쳤다) — 판독하지 않는다')
    miss = manifest_missing(m, root)
    if miss:
        raise ReadoutRefused('봉인은 있는데 빈 칸 · 안 고른 결정이 있다: ' + ' · '.join(miss))
    return s['sha256']


def require_readout(m, results, root=ROOT):
    sha = verify_sealed(m, root)
    if results.get('manifest_sha256') != sha:
        raise ReadoutRefused(f"결과의 매니페스트 해시 {results.get('manifest_sha256')!r} ≠ 봉인 {sha[:12]}… — 판독하지 않는다")
    return sha


def set_field(m, path, value):
    if m.get('seal'):
        raise ReadoutRefused('봉인된 매니페스트는 고치지 않는다')
    keys = path.split('.')
    cur = m
    for k in keys[:-1]:
        if k not in cur or not isinstance(cur[k], dict):
            raise KeyError(f'매니페스트에 {path} 가 없다')
        cur = cur[k]
    if keys[-1] not in cur:
        raise KeyError(f'매니페스트에 {path} 가 없다 (새 칸을 만들지 않는다)')
    cur[keys[-1]] = value
    return m


def decide(m, did, choice):
    """사용자가 고른 것을 적는다 (이 도구는 스스로 부르지 않는다)."""
    if m.get('seal'):
        raise ReadoutRefused('봉인된 매니페스트는 고치지 않는다')
    for d in m['open_decisions']:
        if d['id'] == did:
            need({did: choice}, did)
            d['chosen'] = choice
            return m
    raise KeyError(did)


# ---------------------------------------------------------------- 자리 검사
def _mic_dist(cellA, d):
    """카르테시안 차 (…, 3) → 최소 이미지 거리 (Å)."""
    inv = np.linalg.inv(cellA)
    f = d @ inv
    f = f - np.rint(f)
    best = None
    for s in itertools.product((-1, 0, 1), repeat=3):
        c = (f + np.array(s)) @ cellA
        n = np.sqrt((c * c).sum(-1))
        best = n if best is None else np.minimum(best, n)
    return best


def site_check(positions, cell, a_conv, smap, dopant_atoms, thr_A=None):
    """이완 뒤 자리 검사 (카드 §11 '결함마다 최근접 자리 배정 · 변위 > 1.0 Å 또는 배정이 바뀌면 site_reconstructed').
    원자마다 이상 자리 (8c · 4a · 4b 전부) 중 최근접에 배정하고 결함 집합을 앞뒤로 비교한다 — 도펀트 원자의 자리 ·
    빈 8c (공공) · 찬 4b (침입) · 빈 4a. 하나라도 바뀌거나 · 한 자리에 원자 둘이 배정되거나 · 도펀트 변위 > 1.0 Å 면 재구성.
    공공은 '아무도 배정 안 된 8c' 라 원자 전부를 배정한다. 결함 집합을 안 바꾸는 재배정 (같은 종끼리 맞바꿈) 은 세지 않고 기록만.
    smap = build_atoms 의 이상 자리표 (원자 순서 그대로) · dopant_atoms = 도펀트 원자 번호 (Cu/I 는 둘 다)."""
    t = THRESH['site_disp'][0] if thr_A is None else thr_A
    pos = np.asarray(positions, float)
    if len(pos) != len(smap):
        raise ValueError(f'원자 수 {len(pos)} ≠ 자리표 {len(smap)}')
    cellA = cell.L * (a_conv / 4.0)
    table = [(k, i) for k in O.KINDS for i in range(len(cell.sub[k]))]
    col = {key: n for n, key in enumerate(table)}
    sp = np.vstack([np.asarray(cell.sub[k], float) * (a_conv / 4.0) for k in O.KINDS])
    assign, disp = [], np.zeros(len(pos))
    for i, r in enumerate(pos):
        dd = _mic_dist(cellA, r - sp)
        assign.append(table[int(np.argmin(dd))])
        disp[i] = float(dd[col[tuple(smap[i])]])

    def defects(asg):
        occ = {}
        for a in asg:
            occ[a] = occ.get(a, 0) + 1
        return {'dopant_sites': [list(asg[d]) for d in dopant_atoms],
                'empty_8c': [i for i in range(cell.n_li) if ('8c', i) not in occ],
                'occupied_4b': sorted(i for (k, i) in occ if k == '4b'),
                'empty_4a': [i for i in range(cell.n_s) if ('4a', i) not in occ],
                'double': sorted([k, i] for (k, i), c in occ.items() if c > 1)}
    before = defects([tuple(x) for x in smap])
    if before['double']:
        raise ValueError(f"자리표에 한 자리 두 원자: {before['double']}")
    after = defects(assign)
    reasons = [f'{k}: {before[k]} → {after[k]}' for k in ('dopant_sites', 'empty_8c', 'occupied_4b', 'empty_4a')
               if before[k] != after[k]]
    if after['double']:
        reasons.append(f"한 자리에 원자 둘: {after['double']}")
    dop = {int(i): float(disp[i]) for i in dopant_atoms}
    big = [i for i, d in dop.items() if d > t]
    if big:
        reasons.append(f'도펀트 변위 > {t} Å: {big}')
    moved = [{'atom': i, 'from': list(smap[i]), 'to': list(assign[i])} for i in range(len(pos)) if tuple(smap[i]) != assign[i]]
    return {'reconstructed': bool(reasons), 'reasons': reasons, 'before': before, 'after': after,
            'empty_8c_before': before['empty_8c'], 'empty_8c_after': after['empty_8c'], 'reassigned_atoms': moved,
            'dopant_disp_A': dop, 'max_disp_A': float(disp.max()) if len(disp) else None, 'thr_A': t}


LOCAL_MODES = ('li_sublattice', 'nearest_any', 'union')


def local_atoms(cell, smap, dopant_sites, vacancy_sites, mode):
    """G0 ② '결함 국소 (도펀트 + 그 첫 껍질 + 공공 첫 껍질)' 원자 번호 — 이상 자리표로 센다 (같은 구조의 UMA · DFT 힘에 같은 집합).
    첫 껍질 (D07 local): li_sublattice = 결함 점에서 가장 가까운 Li (8c) 껍질 (8c 둘레 a/2 여섯 · 4a · 4b 둘레 √3a/4 여덟) ·
    nearest_any = 종류 무관 가장 가까운 원자 껍질 (8c 둘레 S 넷 · 4a · 4b 둘레 Li 여덟) · union = 둘 다.
    dopant_sites · vacancy_sites = [(종류, 번호)] · 도펀트 원자 자신은 늘 넣는다. 결함이 없는 셀 (무도핑) 은 빈 목록."""
    if mode not in LOCAL_MODES:
        raise OpenDecision(f'국소 집합 {mode!r} — D07 local 선택지 {LOCAL_MODES}')
    pts = np.array([cell.sub[k][i] for k, i in smap])
    is8c = np.array([k == '8c' for k, _ in smap])
    out = set()
    for kind, idx in list(dopant_sites) + list(vacancy_sites):
        d2 = cell.d2(cell.sub[kind][idx], pts)
        out |= {int(i) for i in np.where(d2 == 0)[0]}
        if mode in ('li_sublattice', 'union'):
            m = int(d2[is8c & (d2 > 0)].min())
            out |= {int(i) for i in np.where(is8c & (d2 == m))[0]}
        if mode in ('nearest_any', 'union'):
            m = int(d2[d2 > 0].min())
            out |= {int(i) for i in np.where(d2 == m)[0]}
    return sorted(out)


def pick_lower_state(E8c, E4b):
    """같은 조성 두 상태 (Zr 8c · 4b 의 C*) 중 낮은 쪽 — G1 · G0 ⑥ (DFT 단일점) · G4 (UMA) 가 쓴다. 둘 다 ok 여야."""
    check(E8c), check(E4b), _same_unit(E8c, E4b)
    if not (E8c['status'] == 'ok' and E4b['status'] == 'ok'):
        raise Undefined('두 상태 에너지가 다 ok 가 아니라 낮은 상태를 못 고른다')
    return ('8c' if E8c['value'] <= E4b['value'] else '4b'), E8c['value'] - E4b['value']


def lowest_escape(profiles):
    """탈출 장벽이 가장 낮은 홉 (G0 ⑥ 'UMA 에서 탈출 장벽이 가장 낮은 홉') — ok 만 · 같은 값이면 앞 번호."""
    use = [(p['escape']['value'], i) for i, p in enumerate(profiles) if check(p['escape'])['status'] == 'ok']
    if not use:
        raise Undefined('ok 인 탈출 장벽이 없다')
    return min(use)[1]


def apply_site_check(energy, sc):
    """자리 검사 결과를 에너지 값에 싣는다 — 바뀌었으면 flagged(site_reconstructed) (값은 기록 · E2 · E3 끝점에서 빠진다)."""
    return with_flags(energy, 'site_reconstructed') if sc['reconstructed'] else energy


# ---------------------------------------------------------------- E1
def pressure_GPa(stress_GPa):
    s = np.asarray(stress_GPa, float)
    if s.shape == (6,):
        s = np.array([[s[0], s[5], s[4]], [s[5], s[1], s[3]], [s[4], s[3], s[2]]])
    return float(-np.trace(s) / 3.0), s


def sigma_dev(stress_GPa, norm):
    P, s = pressure_GPa(stress_GPa)
    dev = s + P * np.eye(3)                 # s − (tr s/3) I
    if norm == 'frobenius':
        return float(np.sqrt((dev * dev).sum()))
    if norm == 'von_mises':
        return float(np.sqrt(1.5 * (dev * dev).sum()))
    if norm == 'max_abs_eig':
        return float(np.abs(np.linalg.eigvalsh(dev)).max())
    raise OpenDecision(f'‖σ_dev‖ 노름 {norm!r} — D10 선택지 밖')


def e1_record(E_doped, target_counts, phases, n_dop=1, stress_GPa=None, V0_A3=None, B0_GPa=None, only_phases=None):
    """E1_raw = [E(도핑 셀) − min_α Σ α_p E_p] / N_dop · E1_corr = E1_raw − P²V₀/(2B)/N_dop (eV/묶음 · 둘 다 기록).
    phases = shell_lp 꼴 (에너지 = 같은 방법 · 이완된 상의 eV/화학식 단위). 상 하나라도 값이 없으면 LP 가 멈춘다.
    only_phases = 상 이름 목록 — G0 ⑤ 의 DFT 쪽 'DFT 기준상 = UMA 껍질 LP 에서 이긴 상' (그 상만으로 LP · 하나라도 없으면 멈춘다).
    도핑 셀 에너지가 flagged 면 표지가 E1 로 따라간다 (실패로 바꾸지 않는다) · undefined · failed 는 그대로."""
    import dissolution_energy as DE
    check(E_doped)
    if E_doped['unit'] != 'eV/cell':
        raise UnitMismatch('E(도핑 셀) 은 eV/cell')
    _count(n_dop)
    if E_doped['status'] in ('undefined', 'failed'):
        bad = (undefined if E_doped['status'] == 'undefined' else failed)(
            f"도핑 셀 에너지가 없다 ({E_doped['status']}: {E_doped.get('reason')})", 'eV/cluster')
        return {'E1_raw': bad, 'E1_corr': bad, 'decomposition': None}
    if only_phases is not None:
        names = {p['name'] for p in phases}
        lost = sorted(set(only_phases) - names)
        if lost:
            raise ValueError(f'UMA 가 이긴 상 {lost} 의 에너지가 없다 — 다른 상으로 바꿔 풀지 않는다')
        phases = [p for p in phases if p['name'] in set(only_phases)]
    lp = DE.shell_lp(target_counts, phases)
    raw = per_cluster(sub(E_doped, ok(lp['E_min_eV'], 'eV/cell')), n_dop)
    rec = {'E1_raw': raw, 'decomposition': lp['winner'], 'ties': lp['ties'], 'n_vertices': lp['n_vertices'],
           'phases_used': [p['name'] for p in phases]}
    if stress_GPa is None or not _num(V0_A3) or not _num(B0_GPa) or B0_GPa <= 0:
        rec['E1_corr'] = undefined('압력 보정에 필요한 응력 · V₀ · B₀ 가 없다', 'eV/cluster')
        return rec
    P, _ = pressure_GPa(stress_GPa)
    corr = P * P * V0_A3 / (2.0 * B0_GPa) * GPA_A3_TO_EV
    rec['E1_corr'] = sub(raw, per_cluster(ok(corr, 'eV/cell'), n_dop))
    rec.update({'P_GPa': P, 'pressure_correction_eV_cell': corr, 'V0_A3': V0_A3, 'B0_GPa': B0_GPa})
    return rec


# ---------------------------------------------------------------- E2
def pick_cstar(configs):
    """C* = ok 에너지 (site_reconstructed 아님) 중 최저 · 둘째 (G0 고르기) · 표지 포함 최저도 기록."""
    for c in configs:
        check(c['energy'])
        if c['energy'].get('unit') not in (None, 'eV/cell'):
            raise UnitMismatch('배치 에너지는 eV/cell')
    use = sorted((c for c in configs if c['energy']['status'] == 'ok'), key=lambda c: (c['energy']['value'], c['orbit_id']))
    allv = sorted((c for c in configs if c['energy']['status'] in ('ok', 'flagged')),
                  key=lambda c: (c['energy']['value'], c['orbit_id']))
    n_rec = sum(1 for c in configs if 'site_reconstructed' in c['energy'].get('flags', []))
    out = {'n_configs': len(configs), 'n_ok': len(use), 'n_reconstructed': n_rec,
           'global_min': allv[0] if allv else None, 'global_min_orbit': allv[0]['orbit_id'] if allv else None,
           'global_min_is_flagged': bool(allv) and allv[0]['energy']['status'] != 'ok'}
    if not use:
        why = 'site_reconstructed 만 남음' if n_rec else 'ok 에너지가 없다'
        out.update({'cstar': None, 'second': None, 'energy': undefined(why, 'eV/cell') if n_rec else failed(why, 'eV/cell')})
        return out
    out.update({'cstar': use[0], 'second': use[1] if len(use) > 1 else None, 'energy': use[0]['energy']})
    return out


def e1_cell_energy(pick, dec):
    """E1 에 넣는 도핑 셀 에너지 (D16): cstar = C* (표지 없는 최저) · global_min = 표지 포함 전체 최저
    (site_reconstructed 배치면 그 사실을 notes 로 남기고 값으로 쓴다 — 사용자가 그렇게 고른 경우만)."""
    how = need(dec, 'D16')
    if how == 'cstar' or pick['global_min'] is None:
        return pick['energy']
    g = pick['global_min']['energy']
    if g['status'] == 'flagged':
        other = [f for f in g['flags'] if f != 'site_reconstructed']
        meta = {k: v for k, v in g.items() if k not in ('status', 'value', 'unit', 'flags')}
        base = flagged(g['value'], g['unit'], other, **meta) if other else ok(g['value'], g['unit'], **meta)
        return with_note(base, f"site_reconstructed 배치 {pick['global_min']['orbit_id']} (D16 global_min)")
    return g


def e2_record(cstar_energy, released, k_v):
    """E2 = E(C*) − min_w E(풀어낸 w) (eV · 공공 하나 기준). k_V 0 → 정의 안 됨 · E2 > 0 → '검색 불완전'.
    released = [{'w', 'orbit_id', 'energy'}] — site_reconstructed 는 빼고 (기록) · failed/undefined 가 섞이면 최저를 믿을 수 없어 failed."""
    if k_v == 0:
        return {'E2': undefined('공공이 없는 셀 (k_V = 0) — E2 정의 안 됨', 'eV')}
    check(cstar_energy)
    if cstar_energy['status'] != 'ok':
        return {'E2': (failed if cstar_energy['status'] == 'failed' else undefined)(
            f"C* 에너지가 ok 아님 ({cstar_energy.get('reason') or cstar_energy.get('flags')})", 'eV')}
    if len(released) != k_v or len({r['w'] for r in released}) != k_v:
        return {'E2': failed(f"풀어낸 상태 {[r['w'] for r in released]} ≠ 공공 {k_v} 개 하나씩 (공공마다 한 번)", 'eV')}
    for r in released:
        check(r['energy'])
        if r['energy'].get('unit') != 'eV/cell':
            raise UnitMismatch('풀어낸 상태 에너지는 eV/cell')
    bad = [r for r in released if r['energy']['status'] in ('failed', 'undefined')]
    if bad:
        return {'E2': failed(f"풀어낸 상태 {[r['w'] for r in bad]} 의 에너지가 없다 — 최저를 정할 수 없다", 'eV')}
    odd = [r['w'] for r in released if r['energy']['status'] == 'flagged' and set(r['energy']['flags']) != {'site_reconstructed'}]
    if odd:
        return {'E2': failed(f'풀어낸 상태 {odd} 에 site_reconstructed 밖의 표지 — 어떻게 셀지 정해지지 않았다', 'eV')}
    excl = [r for r in released if r['energy']['status'] == 'flagged']
    use = [r for r in released if r['energy']['status'] == 'ok']
    if not use:
        return {'E2': undefined('풀어낸 상태가 site_reconstructed 만 남음', 'eV'), 'n_excluded': len(excl)}
    best = min(use, key=lambda r: (r['energy']['value'], r['orbit_id']))
    e2 = as_event(sub(cstar_energy, best['energy']))
    if e2['value'] > 0:
        e2 = with_flags(e2, '검색 불완전')
    return {'E2': e2, 'released_winner': {'w': best['w'], 'orbit_id': best['orbit_id']}, 'n_excluded': len(excl),
            'excluded': [r['w'] for r in excl]}


# ---------------------------------------------------------------- E3
def count_peaks(E):
    """안쪽 봉우리 수 — 같은 값이 이어지면 하나로 묶고 양옆보다 엄격히 높은 묶음만 센다 (수치 허용 없음)."""
    runs = []
    for x in E:
        if not runs or x != runs[-1]:
            runs.append(x)
    return sum(1 for i in range(1, len(runs) - 1) if runs[i] > runs[i - 1] and runs[i] > runs[i + 1])


def neb_profile(energies, converged, positions=None, moving=None, cellA=None, near='initial'):
    """NEB 곡선 (끝점 포함 에너지) → E‡ · KRA = E‡ − ½(E_i + E_f) · 탈출 = E‡ − E(근처) · 포획 = E‡ − E(먼 쪽) (eV).
    converged 는 꼭 준다 (True · False) — 미수렴 NEB 는 failed (곡선은 기록). '안장점 하나 아님' = 봉우리 ≠ 1 또는
    구경꾼 (뛰는 원자 밖) 의 처음 상 대비 변위 > 0.8 Å (끝 상 포함 — 두 끝점이 구경꾼에서 0.8 Å 넘게 다르면 그것도 센다)."""
    if converged not in (True, False):
        raise ValueError('converged 를 True · False 로 준다 (모르면 판독하지 않는다)')
    if near not in ('initial', 'final'):
        raise ValueError("near 는 'initial' · 'final'")
    if positions is not None and (moving is None or cellA is None):
        raise ValueError('구경꾼 검사에는 뛰는 원자 번호 · 셀이 있어야')
    E = [float(x) if _num(x) else float('nan') for x in energies]
    if len(E) < 3 or not all(math.isfinite(x) for x in E) or not converged:
        why = 'NEB 미수렴' if len(E) >= 3 and all(math.isfinite(x) for x in E) else 'NEB 에너지가 없거나 모자란다'
        bad = failed(why, 'eV', curve_eV=[x if math.isfinite(x) else None for x in E])
        return {'KRA': bad, 'escape': bad, 'capture': bad, 'flags': [], 'reasons': [why]}
    es = max(E)
    ei, ef = E[0], E[-1]
    en, efar = (ei, ef) if near == 'initial' else (ef, ei)
    npk = count_peaks(E)
    spect = None
    if positions is not None:
        P = [np.asarray(p, float) for p in positions]
        idx = [i for i in range(len(P[0])) if i != moving]
        spect = max(float(_mic_dist(np.asarray(cellA, float), p[idx] - P[0][idx]).max()) for p in P)
    why = []
    if npk != 1:
        why.append(f'봉우리 {npk} 개')
    if spect is not None and spect > THRESH['spectator_disp'][0]:
        why.append(f'구경꾼 변위 {spect:.2f} Å > {THRESH["spectator_disp"][0]}')
    fl = ['안장점 하나 아님'] if why else []
    mk = lambda v: flagged(v, 'eV', fl) if fl else ok(v, 'eV')
    return {'E_saddle_eV': es, 'KRA': mk(es - 0.5 * (ei + ef)), 'escape': mk(es - en), 'capture': mk(es - efar),
            'n_peaks': npk, 'spectator_max_A': spect, 'asym_eV': abs(ef - ei), 'flags': fl, 'reasons': why}


def e3_summary(escape_profiles, far_profile, has_first_shell_vacancy, dec):
    """요약값 (카드 §2 E3): 근처 = 탈출 장벽의 최소 · 먼 = 먼 경로 KRA · 먼 경로 '비대칭' 은 D05 대로.
    탈출 홉 하나라도 값이 없으면 최소는 failed · 표지가 있으면 최소에 표지를 합친다 (그 홉의 참값이 최소일 수 있다 — 보수적)."""
    if not has_first_shell_vacancy:
        esc = undefined('C* 에 첫 껍질 공공이 없다 — 탈출 항은 빠진다 (기록)', 'eV')
    elif not escape_profiles:
        esc = failed('탈출 홉 NEB 가 없다', 'eV')
    else:
        vals = [p['escape'] for p in escape_profiles]
        for v in vals:
            check(v)
        if any(v['status'] in ('failed', 'undefined') for v in vals):
            esc = failed('탈출 홉 중 값이 없는 것이 있다 — 최소를 믿을 수 없다', 'eV')
        else:
            m = min(v['value'] for v in vals)
            fl = sorted({f for v in vals for f in v.get('flags', [])})
            esc = flagged(m, 'eV', fl) if fl else ok(m, 'eV')
    kra = check(far_profile['KRA'])
    if kra['status'] in ('ok', 'flagged') and far_profile['asym_eV'] > THRESH['far_asym'][0]:
        kra = with_flags(kra, '비대칭') if need(dec, 'D05') == 'hold' else with_note(kra, '비대칭')
    return {'E3_escape_min': esc, 'E3_far_KRA': kra}


def e_eff(E2, esc_min, far_kra, escape_present):
    """E_eff = max(E3_탈출_최소, −E2 + E3_먼_KRA) (eV) — 첫 껍질 공공이 없으면 −E2 + E3_먼_KRA (기록). 쓴 값이 ok 가 아니면 보류."""
    used = [E2, far_kra] + ([esc_min] if escape_present else [])
    for v in used:
        check(v)
        if v.get('unit') != 'eV':
            raise UnitMismatch('E2 · E3 는 eV')
    if any(v['status'] != 'ok' for v in used):
        why = '; '.join(f"{v['status']} {v.get('flags') or v.get('reason')}" for v in used if v['status'] != 'ok')
        return failed(f'열쇠 값이 ok 아님 → 순위 보류 ({why})', 'eV')
    trap = -E2['value'] + far_kra['value']
    if escape_present:
        return ok(max(esc_min['value'], trap), 'eV', escape_term=True)
    return ok(trap, 'eV', escape_term=False, note='C* 에 첫 껍질 공공 없음 — 탈출 항 빠짐')


def hop_line(ea_eV, T_K=300.0):
    """장벽을 문장에 쓸 때 같이 싣는 홉 수 검산 한 줄 (tools/sei/collect_neb.hop_check · D-2026-09-27-barrier-hop-count)."""
    import collect_neb as CN
    r = CN.hop_check(ea_eV, T_K)
    return None if r is None else r.get('line')


# ---------------------------------------------------------------- E4
def gap_record(scf_text, nscf_text):
    """띠틈 (eV): 고정 점유 nscf 의 VBM/CBM 만 · 금속 지킴 = SCF (gaussian 0.005) 고유값으로 띠 겹침을 먼저 본다 ·
    겹치면 'metallic' 표지 · gap = max(0, CBM − VBM) (음수를 안 낸다)."""
    import extract_gap as XG
    try:
        gs = XG.gap_from_text(scf_text)
        gn = XG.gap_from_text(nscf_text)
    except ValueError as e:
        return failed(f'띠 읽기 실패: {e}', 'eV')
    if gn['verdict'].startswith('⛔'):
        return failed(f"nscf 판독 무효: {gn['verdict']}", 'eV')
    metal = gs['gap'] <= 0 or gn['gap'] <= 0
    meta = {'vbm_eV': gn['vbm'], 'cbm_eV': gn['cbm'], 'raw_cbm_minus_vbm_eV': gn['gap'], 'scf_cbm_minus_vbm_eV': gs['gap'],
            'nk_nscf': gn['nk']}
    g = max(0.0, gn['gap'])
    return flagged(g, 'eV', ['metallic'], **meta) if metal else ok(g, 'eV', **meta)


def dgap_record(g_doped, g_undoped):
    """Δgap = gap(도핑 셀) − gap(같은 셀 무도핑) — metallic 표지는 따라간다."""
    return sub(g_doped, g_undoped)


# ---------------------------------------------------------------- 문
def _all_ok(vals):
    return all(is_ok(v) for v in vals)


def force_rmse(F1, F2, idx=None, norm='vector'):
    A, B = np.asarray(F1, float), np.asarray(F2, float)
    if A.shape != B.shape or A.ndim != 2 or A.shape[1] != 3:
        raise ValueError(f'힘 배열 모양이 다르다 ({A.shape} 대 {B.shape})')
    d = A - B
    if idx is not None:
        if not len(idx):
            raise ValueError('국소 집합이 비었다 — RMSE 를 내지 않는다')
        d = d[list(idx)]
    if not np.isfinite(d).all():
        raise ValueError('힘에 유한하지 않은 값')
    if norm == 'vector':
        return float(np.sqrt((d * d).sum(1).mean()))
    if norm == 'component':
        return float(np.sqrt((d * d).mean()))
    raise OpenDecision(f'힘 RMSE 노름 {norm!r} — D07 선택지 밖')


def gate_g0(inp, dec):
    """G0 (UMA ↔ DFT · 카드 §4) ①–⑥ — 하나라도 못 넘거나 값이 없으면 불통과 (멈춤 → 사용자 결정)."""
    d06 = need(dec, 'D06')
    fdef = need(dec, 'D07')
    need(dec, 'D08')
    crit = {}

    def put(k, passed, **info):
        crit[k] = dict(info, passed=passed)
    # ① 상대 에너지 MAE
    errs, per = [], {}
    try:
        refs_used = {}
        for g, mem in inp['rel_energy_groups'].items():
            if not _all_ok([v for m in mem for v in (m['uma'], m['dft'])]) or any(m['uma']['unit'] != 'eV/cell' for m in mem):
                raise KeyError(f'{g}: 값이 전부 ok · eV/cell 이어야')
            cs = [m for m in mem if m.get('role') == 'cstar']
            if not cs or any(m.get('role') not in ('cstar', 'second', 'released') for m in mem):
                raise KeyError(f"{g}: role (cstar · second · released) 이 없거나 틀렸다")
            r = min(cs, key=lambda m: (m['uma']['value'], m.get('label', '')))       # 묶음의 UMA C* (Zr 은 8c · 4b C* 중 낮은 쪽)
            refs_used[g] = r.get('label')
            e = [abs((m['uma']['value'] - r['uma']['value']) - (m['dft']['value'] - r['dft']['value'])) for m in mem if m is not r]
            if not e:
                raise KeyError(f'{g}: 비교할 배치가 없다')
            e = e + ([0.0] if d06['ref'] == 'include' else [])
            per[g] = sum(e) / len(e)
            errs += e
        t = THRESH['G0_1_rel_mae'][0]
        ok1 = (sum(errs) / len(errs) <= t) if d06['group'] == 'pooled' else all(v <= t for v in per.values())
        put('1', ok1, mae_pooled=sum(errs) / len(errs), mae_per_group=per, how=d06, reference=refs_used)
    except (KeyError, TypeError) as e:
        put('1', None, why=str(e))
    # ② 힘
    try:
        rows = [f for f in inp['forces'] if fdef['structures'] == 'forward+reverse' or f['set'] == 'forward']
        if not rows or any(f.get('local_mode') != fdef['local'] for f in rows):
            raise KeyError(f"힘 구조가 없거나 국소 집합이 D07 local={fdef['local']} 로 안 만들어졌다")
        if fdef['structures'] == 'forward+reverse' and not any(f['set'] == 'reverse' for f in rows):
            raise KeyError('역방향 구조가 없다')
        tg, tl = THRESH['G0_2_force_global'][0], THRESH['G0_2_force_local'][0]
        with_local = [f for f in rows if len(f['local_idx'])]                       # 무도핑 셀은 국소 집합이 비었다 (전역만)
        if not with_local:
            raise KeyError('국소 집합이 있는 구조가 없다')
        if fdef['aggregate'] == 'per_structure':
            g = [force_rmse(f['F_uma'], f['F_dft'], None, fdef['norm']) for f in rows]
            lo = [force_rmse(f['F_uma'], f['F_dft'], f['local_idx'], fdef['norm']) for f in with_local]
            ok2 = max(g) <= tg and max(lo) <= tl
            put('2', ok2, rmse_global_max=max(g), rmse_local_max=max(lo), n_structures=len(rows),
                n_local=len(with_local))
        else:
            Fu = np.vstack([np.asarray(f['F_uma'], float) for f in rows])
            Fd = np.vstack([np.asarray(f['F_dft'], float) for f in rows])
            off, li = 0, []
            for f in rows:
                if len(np.asarray(f['F_uma'])) != len(np.asarray(f['F_dft'])):
                    raise ValueError(f"{f.get('label')}: 힘 배열 길이가 다르다")
                li += [off + i for i in f['local_idx']]
                off += len(f['F_uma'])
            g, lo = force_rmse(Fu, Fd, None, fdef['norm']), force_rmse(Fu, Fd, li, fdef['norm'])
            put('2', g <= tg and lo <= tl, rmse_global=g, rmse_local=lo, n_structures=len(rows))
    except (KeyError, TypeError, ValueError) as e:
        put('2', None, why=str(e))
    # ③ Zr 8c 대 4b 부호
    try:
        z = inp['zr_8c_minus_4b']
        if not _all_ok([z['uma'], z['dft']]):
            raise KeyError('값이 ok 아님')
        if abs(z['dft']['value']) >= THRESH['G0_3_sign_min'][0]:
            put('3', math.copysign(1, z['uma']['value']) == math.copysign(1, z['dft']['value']), tested=True)
        else:
            put('3', True, tested=False, why='|ΔE_DFT| < 0.10 — 시험 안 함')
    except (KeyError, TypeError) as e:
        put('3', None, why=str(e))
    # ④ E2
    try:
        rows4 = {}
        for k in ('CuI', 'Zr8c', 'Zr4b'):
            u, d = inp['E2'][k]['uma'], inp['E2'][k]['dft']
            if not _all_ok([u, d]):
                raise KeyError(f'{k} E2 값이 ok 아님')
            good = abs(u['value'] - d['value']) <= THRESH['G0_4_E2_abs'][0]
            if abs(d['value']) >= THRESH['G0_4_sign_min'][0]:
                good = good and math.copysign(1, u['value']) == math.copysign(1, d['value'])
            rows4[k] = good
        put('4', all(rows4.values()), per=rows4)
    except (KeyError, TypeError) as e:
        put('4', None, why=str(e))
    # ⑤ E1_raw
    try:
        keys = ('Se', 'CuI', 'Zr8c', 'Zr4b')
        vals = {k: (inp['E1_raw'][k]['uma'], inp['E1_raw'][k]['dft']) for k in keys}
        if not _all_ok([v for p in vals.values() for v in p]):
            raise KeyError('E1_raw 값이 ok 아님')
        absok = all(abs(u['value'] - d['value']) <= THRESH['G0_5_E1_abs'][0] for u, d in vals.values())
        du = [vals[k][0]['value'] for k in keys]
        dd = [vals[k][1]['value'] for k in keys]
        if len(set(du)) < 4 or len(set(dd)) < 4:
            put('5', None, abs_ok=absok, why='E1 값에 동점이 있어 순서를 판정하지 않는다 (카드에 동점 규칙 없음)')
        else:
            order = sorted(keys, key=lambda k: vals[k][0]['value']) == sorted(keys, key=lambda k: vals[k][1]['value'])
            put('5', absok and order, abs_ok=absok, order_ok=order)
    except (KeyError, TypeError) as e:
        put('5', None, why=str(e))
    # ⑥ E3 탈출
    try:
        rows6 = {}
        for k in ('Zr', 'CuI'):
            u, d = inp['E3_escape'][k]['uma'], inp['E3_escape'][k]['dft']
            if not _all_ok([u, d]):
                raise KeyError(f'{k} 탈출 장벽이 ok 아님 (C* 에 첫 껍질 공공이 없으면 ⑥ 을 못 본다 → 멈춤)')
            rows6[k] = abs(u['value'] - d['value']) <= THRESH['G0_6_E3_abs'][0]
        put('6', all(rows6.values()), per=rows6)
    except (KeyError, TypeError) as e:
        put('6', None, why=str(e))
    passed = all(c['passed'] is True for c in crit.values()) and len(crit) == 6
    return {'pass': passed, 'criteria': crit,
            'next': '통과 → E4 nscf · G1' if passed else '불통과 → UMA 순위를 내지 않고 멈춤 · 사용자 결정 (카드 §4 G0 · §9)'}


def gate_g1(g0, dgap_zr, dgap_cui):
    """G1 (개정 2 · 전자 쪽 굳은 문): 둘 다 Δgap ≥ +0.10 → 닫음 · 하나만 → 사용자 결정 · 그 밖 (좁아짐 · 문턱 안 · metallic) → 통과."""
    if not g0.get('pass'):
        return {'state': 'not_evaluated', 'why': 'G0 불통과 — G1 을 보지 않는다 (§4 G0 대로 멈춤)'}
    vals = {'Zr': check(dgap_zr), 'CuI': check(dgap_cui)}
    t = THRESH['G1_dgap'][0]
    widened, rows = [], {}
    for k, v in vals.items():
        if v['status'] in ('undefined', 'failed'):
            return {'state': 'incomplete', 'why': f'{k} Δgap 가 없다 — 판정 못 함 (1 단계로 가지 않는다)'}
        if v['status'] == 'flagged' and 'metallic' in v['flags']:
            rows[k] = 'metallic → 통과 쪽'
            continue
        if v['status'] != 'ok':
            return {'state': 'incomplete', 'why': f"{k} Δgap 표지 {v.get('flags')} — 판정 못 함"}
        if v['value'] >= t:
            widened.append(k)
            rows[k] = '넓어짐'
        else:
            rows[k] = '좁아짐 · 문턱 안'
    state = 'close' if len(widened) == 2 else ('user_decision' if len(widened) == 1 else 'pass')
    return {'state': state, 'per': rows,
            'next': {'close': '새 도펀트 순위 없이 닫음 (§9 · closed 파일 · 1 단계 안 돌림)', 'user_decision': '사용자 결정',
                     'pass': '1 단계 UMA 로'}[state]}


def g1_ionic_record(esc_min, far_kra, E2):
    """G1 이온 쪽 기록 (UMA · 문턱 0.05 · 자동 닫기 없음): 탈출 최소 대 같은 셀 먼 KRA · E2."""
    if not _all_ok([esc_min, far_kra]):
        return {'verdict': '판정 불가 (값 없음)', 'E2': E2}
    d = esc_min['value'] - far_kra['value']
    t = THRESH['G1_ionic_record'][0]
    v = '맞음 (장벽 ↓)' if d < -t else ('어긋남 (장벽 ↑)' if d > t else '판정 불가 (문턱 안)')
    return {'escape_minus_far_eV': d, 'verdict': v, 'E2': E2, 'auto_close': False}


def stage1_allowed(g1, user_choice=None):
    if g1.get('state') == 'pass':
        return True
    if g1.get('state') == 'user_decision' and user_choice == 'proceed':
        return True
    raise GateRefused(f"1 단계 거부 — G1 {g1.get('state')} ({g1.get('next') or g1.get('why')})")


def g2_threshold(dec):
    return G2_LITERAL if need(dec, 'D09') == 'literal' else G2_FORMULA


def g2_tier(E1_corr, dec):
    check(E1_corr)
    if E1_corr.get('unit') != 'eV/cluster':
        raise UnitMismatch('G2 는 eV/묶음')
    if E1_corr['status'] != 'ok':
        return None
    v = E1_corr['value']
    return 1 if v <= g2_threshold(dec) else (2 if v <= THRESH['G2_ceiling'][0] else 3)


def g2_mode(se_E1_corr, dec):
    """Se_S 양성 대조: 층 1 이면 G2 를 순위 기준으로 · 아니면 문턱을 바꾸지 않고 표지만 + 사용자 결정."""
    t = g2_tier(se_E1_corr, dec)
    return 'active' if t == 1 else 'flag_only_user_decision'


def g3_stress(stress_GPa, dec):
    P, _ = pressure_GPa(stress_GPa)
    sd = sigma_dev(stress_GPa, need(dec, 'D10'))
    flag = abs(P) > THRESH['G3_P'][0] or sd > THRESH['G3_sdev'][0]
    return {'P_GPa': P, 'sigma_dev_GPa': sd, 'flag': flag, 'sign': 'P > 0 (부풀고 싶어 함)' if P > 0 else 'P ≤ 0',
            'next': '그 도펀트 E1 을 UMA 4×4×4 로 다시 (G4 (나))' if flag else None}


def gate_g4(small, big, dec):
    """G4 (가): 3×3×3 대 4×4×4 — E2 |Δ| > 0.05 · ΔE3 (= 탈출 최소 − 먼 KRA) |Δ| > 0.04 (먼 KRA 도 · D13) → 그 양을 1 단계 대상 전부 4×4×4 로."""
    scope = need(dec, 'D13')
    out = {}
    for k in ('E2', 'E3_escape_min', 'E3_far_KRA'):
        check(small[k]), check(big[k])
    if not _all_ok([small['E2'], big['E2']]):
        out['E2'] = None
    else:
        out['E2'] = abs(big['E2']['value'] - small['E2']['value']) > THRESH['G4_E2'][0]
    if not _all_ok([small['E3_escape_min'], small['E3_far_KRA'], big['E3_escape_min'], big['E3_far_KRA']]):
        out['dE3'] = None
        out['far_KRA'] = None
    else:
        d_s = small['E3_escape_min']['value'] - small['E3_far_KRA']['value']
        d_b = big['E3_escape_min']['value'] - big['E3_far_KRA']['value']
        out['dE3'] = abs(d_b - d_s) > THRESH['G4_E3'][0]
        kd = abs(big['E3_far_KRA']['value'] - small['E3_far_KRA']['value'])
        out['far_KRA'] = (kd > THRESH['G4_E3'][0]) if scope == 'both' else None
    redo = [k for k, v in out.items() if v]
    unknown = [k for k, v in out.items() if v is None and not (k == 'far_KRA' and scope == 'dE3_only')]
    return {'exceeded': out, 'redo_at_444': redo, 'cannot_judge': unknown}


# ---------------------------------------------------------------- 순위
def choose_state(states):
    """8c · 4b 중 E1_corr 낮은 상태 · 차 < 0.10 eV → '자리 미정' · 둘 중 하나라도 값이 없으면 고르지 않는다."""
    if len(states) == 1:
        k = next(iter(states))
        return k, []
    vals = {k: check(s['E1_corr']) for k, s in states.items()}
    if not all(v['status'] == 'ok' for v in vals.values()):
        return None, ['상태를 못 고름 — E1_corr 값 없음']
    ks = sorted(vals, key=lambda k: (vals[k]['value'], k))
    notes = []
    if vals[ks[1]]['value'] - vals[ks[0]]['value'] < THRESH['site_undetermined'][0]:
        notes.append('자리 미정')
    return ks[0], notes


def _tie_groups(rows, how, tol):
    rows = sorted(rows, key=lambda r: (r['E_eff'], r['element']))
    groups = []
    for r in rows:
        if groups and ((how == 'leader' and r['E_eff'] - groups[-1][0]['E_eff'] < tol)
                       or (how == 'chain' and r['E_eff'] - groups[-1][-1]['E_eff'] < tol)):
            groups[-1].append(r)
        else:
            groups.append([r])
    return groups


def rank(entries, gates, dec, K=K_STAGE2):
    """카드 §12 순위. G0 불통과 · G1 이 통과 아니면 거부 (문 연동 ⑨). status ≠ ok 인 열쇠 값은 '순위 보류' (⑧)."""
    if not gates.get('g0', {}).get('pass'):
        raise GateRefused('G0 불통과 — UMA 순위를 내지 않는다 (§4 G0)')
    stage1_allowed(gates.get('g1', {}), gates.get('g1_user_choice'))
    tie_how = need(dec, 'D14')
    internal = need(dec, 'D15')
    need(dec, 'D05')
    mode = gates.get('g2_mode')
    if mode not in ('active', 'flag_only_user_decision'):
        raise GateRefused('G2 양성 대조 (Se_S) 판정이 없다')
    out = {'ranked': [], 'held': [], 'references': [], 'internal': [], 'isoelectronic': [], 'out_of_ranking': [],
           'g2_mode': mode}
    for e in entries:
        st, notes = choose_state(e['states'])
        base = {'element': e['element'], 'group': e['group'], 'notes': notes}
        if st is None:
            out['held'].append(dict(base, why=notes[0]))
            continue
        s = e['states'][st]
        kv = s['k_V']
        row = dict(base, state=st, k_V=kv, E1_corr=s['E1_corr'], orbit_cstar=s.get('orbit_cstar'),
                   states_E1_corr={k: v['E1_corr'] for k, v in e['states'].items()}, G3=s.get('g3'))
        tier = g2_tier(s['E1_corr'], dec)
        row['G2_tier'] = tier
        if tier == 2:
            row['notes'] = row['notes'] + ['준안정']
        if tier == 3 and mode != 'active':
            row['notes'] = row['notes'] + ['G2 층 3 (G2 는 표지만 · 사용자 결정)']
        if kv == 0:
            mark = {'ref': '기준', 'internal': '내부 대조'}.get(e['group'])
            out['isoelectronic'].append(dict(row, mark=mark) if mark else row)          # 등전자 표 (순위 밖 · Se_S · Cu_Li 같이)
            if e['group'] == 'ref':
                out['references'].append(dict(row, mark='기준'))
            continue
        if e['group'] == 'ref' or (e['group'] == 'internal' and internal == 'marked'):
            mark = '기준' if e['group'] == 'ref' else '내부 대조'
            rec = dict(row, mark=mark, E_eff_record=e_eff(s['E2'], s['E3_escape_min'], s['E3_far_KRA'], s['escape_present']))
            out['references' if e['group'] == 'ref' else 'internal'].append(rec)        # 순위 자리를 차지하지 않는다 (기록)
            continue
        if tier is None:
            out['held'].append(dict(row, why='E1_corr 이 ok 아님'))
            continue
        if mode == 'active' and tier == 3:
            out['out_of_ranking'].append(dict(row, why='G2 층 3 (E1_corr > 1.0)'))
            continue
        ee = e_eff(s['E2'], s['E3_escape_min'], s['E3_far_KRA'], s['escape_present'])
        row['E_eff_record'] = ee
        if ee['status'] != 'ok':
            out['held'].append(dict(row, why=ee['reason']))
            continue
        row['E_eff'] = ee['value']
        out['ranked'].append(row)
    order = []
    for g in _tie_groups(out['ranked'], tie_how, THRESH['rank_tie'][0]):
        order += sorted(g, key=lambda r: (-r['k_V'], r['E1_corr']['value'], r['element']))
    for i, r in enumerate(order, 1):
        r['rank'] = i
    out['ranked'] = order
    out['stage2'] = [r['element'] for r in order[:K]]
    if mode != 'active':
        out['user_decision_required'] = 'Se_S 가 G2 층 1 에 못 들었다 — G2 를 순위 기준에서 빼고 표지만 (문턱은 그대로) · 사용자 결정'
    return out


# ---------------------------------------------------------------- UMA 구동기 (기계 블록용 · 여기서 안 돈다)
def load_uma(device='cuda', task='omat'):
    from run_uma_screening import load_uma_calc
    return load_uma_calc(device, task)


def uma_relax(atoms, calc, fmax=None, steps=None, cell_filter=False, logfile=None):
    """UMA 이완 (FIRE · fmax 0.05 · 1500 걸음). cell_filter=False = 고정 셀 (도핑 셀) · True = FrechetCellFilter (상 · 호스트).
    수렴은 마지막 힘 (셀이면 필터 힘) ≤ fmax 로 판정한다 (걸음 수로 판정하지 않는다) · 응력 (GPa) 을 남긴다."""
    from ase.optimize import FIRE
    fmax = UMA_RELAX['fmax_eV_A'] if fmax is None else fmax
    steps = UMA_RELAX['steps'] if steps is None else steps
    atoms.calc = calc
    target = atoms
    if cell_filter:
        from ase.filters import FrechetCellFilter
        target = FrechetCellFilter(atoms)
    opt = FIRE(target, logfile=logfile)
    opt.run(fmax=fmax, steps=steps)
    fm = float(np.linalg.norm(target.get_forces(), axis=1).max())
    e = float(atoms.get_potential_energy())
    from ase.calculators.calculator import PropertyNotImplementedError
    try:
        s = atoms.get_stress(voigt=False) * EV_A3_TO_GPA
    except (PropertyNotImplementedError, NotImplementedError):   # 응력을 못 주는 계산기 — 없는 값 (0 으로 두지 않는다)
        s = None
    conv = fm <= fmax
    rec = {'energy': ok(e, 'eV/cell') if conv else failed(f'미수렴 (fmax {fm:.3f} > {fmax})', 'eV/cell', last_eV=e),
           'stress_GPa': None if s is None else np.asarray(s).tolist(), 'fmax_final': fm,
           'n_steps': int(opt.get_number_of_steps()), 'converged': conv, 'volume_A3': float(atoms.get_volume())}
    if s is not None:
        rec['P_GPa'] = pressure_GPa(s)[0]
    return rec


def b0_fractions(dec):
    return {'pm6': [0.94, 0.96, 0.98, 1.00, 1.02, 1.04, 1.06], 'pm3': [0.97, 0.98, 0.99, 1.00, 1.01, 1.02, 1.03],
            'b2o3': [0.96, 0.98, 1.00, 1.02, 1.04, 1.06, 1.08]}[need(dec, 'D11')]


def fit_b0(volumes, energies):
    """UMA Li₂S B₀ — 7 점 E(V) BM3 (ase.eos). 7 점이 아니거나 · 최저가 끝점이거나 · V₀ 가 범위 밖이면 멈춘다."""
    from ase.eos import EquationOfState
    from ase.units import kJ
    V = [float(v) for v in volumes]
    E = [float(e) for e in energies]
    if len(V) != 7 or len(E) != 7:
        raise ValueError(f'B₀ 는 7 점 E(V) (받음 {len(V)} · {len(E)})')
    if len(set(V)) != 7 or not all(math.isfinite(x) for x in V + E):
        raise ValueError('부피가 겹치거나 값이 유한하지 않다')
    order = sorted(range(7), key=lambda i: V[i])
    V = [V[i] for i in order]
    E = [E[i] for i in order]
    im = int(np.argmin(E))
    if im in (0, 6):
        raise ValueError('최저 에너지가 끝점이다 — 부피 범위가 최소를 안 감쌌다')
    v0, e0, B = EquationOfState(V, E, eos='birchmurnaghan').fit()
    if not (V[0] < v0 < V[-1]):
        raise ValueError(f'V₀ {v0:.3f} 가 범위 밖')
    return {'V0_A3': float(v0), 'E0_eV': float(e0), 'B0_GPa': float(B / kJ * 1.0e24), 'eos': 'birchmurnaghan', 'n_points': 7}


NEB_TANGENTS = ('aseneb', 'improvedtangent')


def uma_neb(initial, final, calc, dec, spring=None, fmax=None, steps=None, band_fmax=0.05, logfile=None):
    """UMA NEB (카드 §11 UMA_NEB · 비준): 상 7 · CI · IDPP 첫 경로 · 스프링 0.1 eV/Å² · FIRE · fmax 0.03 · 1500 걸음.
    상 수 셈 (D01) · CI 시작 · 걸음 나눔 (D02) · 접선 (D03) 은 사용자 결정 — 안 고르면 멈춘다.
    끝점은 li2s_orbits.hop_endpoint 로 만든 것 (원자 순서 같음 · 감싸지 않은 좌표)."""
    from ase.mep import NEB
    from ase.optimize import FIRE
    count, ci, tangent = need(dec, 'D01'), need(dec, 'D02'), need(dec, 'D03')
    spring = UMA_NEB['spring_eV_A2'] if spring is None else spring
    fmax = UMA_NEB['fmax_eV_A'] if fmax is None else fmax
    steps = UMA_NEB['steps'] if steps is None else steps
    if len(initial) != len(final) or initial.get_chemical_symbols() != final.get_chemical_symbols():
        raise ValueError('끝점 원자 순서가 다르다')
    n_int = UMA_NEB['images'] if count == 'interior' else UMA_NEB['images'] - 2
    images = [initial.copy()] + [initial.copy() for _ in range(n_int)] + [final.copy()]
    for im in images:
        im.calc = calc
    neb = NEB(images, k=spring, climb=(ci == 'from_start'), method=tangent, allow_shared_calculator=True)
    neb.interpolate(method='idpp')
    used = 0
    if ci == 'staged':
        o1 = FIRE(neb, logfile=logfile)
        o1.run(fmax=band_fmax, steps=steps)
        used = int(o1.get_number_of_steps())
        neb.climb = True
    o2 = FIRE(neb, logfile=logfile)
    left = max(steps - used, 0)
    if left:
        o2.run(fmax=fmax, steps=left)
    used += int(o2.get_number_of_steps())
    fm = float(np.linalg.norm(neb.get_forces(), axis=1).max())
    E = [float(im.get_potential_energy()) for im in images]
    return {'energies_eV': E, 'positions': [im.positions.copy() for im in images], 'converged': fm <= fmax,
            'fmax_final': fm, 'n_steps': used, 'n_images_total': len(images), 'tangent': tangent, 'ci': ci,
            'climb': bool(neb.climb)}


def collect_software(qe_out=None, uma_checkpoint=None):
    """기계에서 판 · 해시를 모은다 (가져오지 않는다 — 설치된 것의 판만 읽는다). 없는 것은 None (빈 칸 · 봉인이 막는다)."""
    from importlib import metadata
    out = {}
    for key, dist in (('fairchem', 'fairchem-core'), ('ase', 'ase'), ('pymatgen', 'pymatgen')):
        try:
            out[key] = metadata.version(dist)
        except metadata.PackageNotFoundError:
            out[key] = None
    out['qe'] = None
    if qe_out:
        import re
        m = re.search(r'Program PWSCF v\.?\s*([\w.]+)', open(qe_out, errors='ignore').read(200000))
        out['qe'] = m.group(1) if m else None
    out['uma_checkpoint'] = {'file': uma_checkpoint, 'sha256': _sha256_file(uma_checkpoint) if uma_checkpoint else None}
    return out


# ---------------------------------------------------------------- selftest
class _ToyCalc:
    """배관 시험용 장난감 계산기 — 원자 1 이 x 로 주기 2 Å 의 cos 우물 (장벽 1 eV · 안장점 x = 1) · 나머지는 조화 끈."""

    def __new__(cls):
        from ase.calculators.calculator import Calculator, all_changes

        class Toy(Calculator):
            implemented_properties = ['energy', 'forces']

            def calculate(self, atoms=None, properties=('energy',), system_changes=all_changes):
                Calculator.calculate(self, atoms, properties, system_changes)
                r = self.atoms.positions
                x, y, z = r[1]
                k0 = 5.0
                e = 0.5 * (1 - math.cos(math.pi * x)) + 0.5 * k0 * (y * y + z * z) + 0.5 * k0 * float(((r[0] - [0, 5, 0]) ** 2).sum())
                f = np.zeros_like(r)
                f[1] = [-0.5 * math.pi * math.sin(math.pi * x), -k0 * y, -k0 * z]
                f[0] = -k0 * (r[0] - [0, 5, 0])
                self.results = {'energy': e, 'forces': f}
        return Toy()


def _qe_fake(nelec, blocks):
    import extract_gap as XG
    return XG._qe_text(False, f'     number of electrons       =       {nelec:.2f}', blocks)


def _selftest():
    ok_ = []

    def chk(c, m):
        ok_.append(bool(c))
        print(('  ✓ ' if c else '  ✗ ') + m)

    def raises(fn, exc=Exception):
        try:
            fn()
        except exc:
            return True
        except Exception as e:                       # 다른 예외 = 틀린 거부
            print(f'      (다른 예외 {type(e).__name__}: {e})')
            return False
        return False

    def raises_msg(fn, exc, text):                    # 그 검사가 잡았는지 (다른 검사가 같은 예외를 먼저 낸 것과 가른다)
        try:
            fn()
        except exc as e:
            return text in str(e)
        except Exception as e:
            print(f'      (다른 예외 {type(e).__name__}: {e})')
            return False
        return False

    DEC = {d[0]: d[4] for d in OPEN_DECISIONS}       # 시험용 = 권고값 (실제 판독은 매니페스트의 사용자 선택만)
    cell = O.Cell(3)
    a = (4 * O.V_PRIM_DFT) ** (1 / 3)

    # ① 이분 거부 (li2s_orbits)
    chk(raises(lambda: O.first_shell_edges(cell, '8c'), Undefined) and len(O.first_shell_edges(cell, '4b')) == 12
        and len(O.first_shell_edges(cell, '4a')) == 12, '① 8c 첫 껍질 안 경로 거부 · 4a · 4b 변 12')

    # ② 자리 뜀
    fz = O.Family(cell, '8c', 3)
    v1 = sorted(i for i in range(54) if fz.shell_of[i] == 1)
    vz = tuple(v1[:3])
    at, sm = O.build_atoms(fz, (), vz, a, 'Zr')
    dop = [i for i, s in enumerate(sm) if s == ('8c', 0)]
    sc0 = site_check(at.positions, cell, a, sm, dop)
    eh = O.escape_hops(fz, (), vz)
    moved, smv, kmv = O.hop_endpoint(at, sm, fz, eh[0]['from'], eh[0]['to'], a)
    sc1 = site_check(moved.positions, cell, a, sm, dop)
    chk(not sc0['reconstructed'] and sc1['reconstructed'] and sc1['empty_8c_after'] != sc1['empty_8c_before'],
        '② 공공 자리가 바뀐 가짜 구조 → site_reconstructed (빈 8c 자리가 바뀜)')
    jig = at.positions.copy()
    rng = np.random.default_rng(3)
    jig += rng.normal(0, 0.12, jig.shape)
    chk(not site_check(jig, cell, a, sm, dop)['reconstructed'], '② 음성: 0.12 Å 흔들림은 재구성이 아니다')
    dz = at.positions.copy()
    dz[dop[0]] += np.array([1.1, 0, 0]) / 1.0
    scz = site_check(dz, cell, a, sm, dop)
    chk(scz['reconstructed'] and not scz['reassigned_atoms'] and scz['before'] == scz['after'],
        '② 도펀트 1.1 Å 변위 (최근접 자리는 그대로) → 변위 규칙으로 site_reconstructed')
    cfgs = [{'orbit_id': 'A', 'energy': apply_site_check(ok(-400.0, 'eV/cell'), sc1)},
            {'orbit_id': 'B', 'energy': apply_site_check(ok(-399.5, 'eV/cell'), sc0)},
            {'orbit_id': 'C', 'energy': ok(-399.2, 'eV/cell')}]
    pc = pick_cstar(cfgs)
    chk(pc['cstar']['orbit_id'] == 'B' and pc['n_reconstructed'] == 1 and pc['global_min_is_flagged'],
        '② 재구성된 더 낮은 배치 (A) 는 C* 에서 빠지고 에너지는 기록 (표지 포함 최저 = A)')
    rel = [{'w': 1, 'orbit_id': 'R1', 'energy': apply_site_check(ok(-399.9, 'eV/cell'), sc1)},
           {'w': 2, 'orbit_id': 'R2', 'energy': ok(-399.0, 'eV/cell')}, {'w': 3, 'orbit_id': 'R3', 'energy': ok(-398.8, 'eV/cell')}]
    r2 = e2_record(pc['cstar']['energy'], rel, 3)
    chk(r2['released_winner']['w'] == 2 and r2['excluded'] == [1] and abs(r2['E2']['value'] - (-0.5)) < 1e-12,
        '② 재구성된 풀어낸 상태는 E2 에서 빠진다 (w 1 제외 → w 2 · E2 = −0.5 eV)')
    allrec = [dict(r, energy=apply_site_check(r['energy'], sc1)) for r in rel]
    chk(e2_record(pc['cstar']['energy'], allrec, 3)['E2']['status'] == 'undefined', "② 다 재구성이면 E2 = 정의 안 됨 ('만 남음')")
    prof_rec = neb_profile([0.0, 0.2, 0.1], True)
    chk(prof_rec['KRA']['status'] == 'ok', '② (대조) 정상 끝점의 NEB 는 값이 있다')
    dbl = at.positions.copy()
    li_atoms = [i for i, s_ in enumerate(sm) if s_[0] == '8c' and i not in dop]
    dbl[li_atoms[0]] = at.positions[li_atoms[1]] + 0.05
    scd = site_check(dbl, cell, a, sm, dop)
    chk(scd['reconstructed'] and any('원자 둘' in r for r in scd['reasons']), '② 한 자리에 원자 둘 (Li 가 이웃 Li 자리로) → site_reconstructed')
    chk(raises(lambda: site_check(at.positions[:-1], cell, a, sm, dop), ValueError), '② 음성: 원자 수 ≠ 자리표면 멈춘다')
    D16c, D16g = dict(DEC, D16='cstar'), dict(DEC, D16='global_min')
    eg = e1_cell_energy(pc, D16g)
    chk(e1_cell_energy(pc, D16c)['value'] == -399.5 and eg['value'] == -400.0 and eg['status'] == 'ok' and eg.get('notes')
        and raises(lambda: e1_cell_energy(pc, {}), OpenDecision),
        'D16: cstar → C* (−399.5) · global_min → 재구성 배치 (−400.0 · 기록 남김) · 안 고르면 멈춘다')

    # ③ 다상 수지 (E1 경로)
    Ph = lambda f, e: {'name': f, 'counts': __import__('dissolution_energy').formula_counts(f), 'energy': e}
    ph = [Ph('Li2S', -14.0), Ph('LiI', -6.0), Ph('Cu2S', -10.0), Ph('CuI', -2.0), Ph('Cu', -1.0), Ph('I', -0.5), Ph('Li', -1.9),
          Ph('S', -4.1)]
    tgt = {'Li': 52, 'Cu': 1, 'S': 26, 'I': 1}
    r1 = e1_record(ok(-370.0, 'eV/cell'), tgt, ph, 1, stress_GPa=np.diag([-1.0, -1.0, -1.0]), V0_A3=1253.5, B0_GPa=40.0)
    win = {w['name']: w['alpha'] for w in r1['decomposition']}
    chk(win == {'Li2S': 25.5, 'LiI': 1.0, 'Cu2S': 0.5} and abs(r1['E1_raw']['value'] - (-370.0 + 368.0)) < 1e-9
        and r1['E1_raw']['unit'] == 'eV/cluster', '③ Li₅₂CuS₂₆I → 25.5 Li₂S + LiI + ½ Cu₂S · E1_raw (eV/묶음)')
    chk(abs(r1['E1_corr']['value'] - (r1['E1_raw']['value'] - 1.0 * 1253.5 / 80.0 * GPA_A3_TO_EV)) < 1e-12
        and abs(r1['P_GPa'] - 1.0) < 1e-12, '③ E1_corr = E1_raw − P²V₀/(2B) (P = −tr σ/3 = 1 GPa · 97.8 meV)')
    chk(raises(lambda: e1_record(ok(-370.0, 'eV/cell'), tgt, [p for p in ph if 'I' not in p['counts']], 1), ValueError),
        '③ 음성: 수지가 안 맞는 상 묶음 (I 없음) 은 거부')
    r1w = e1_record(ok(-370.0, 'eV/cell'), tgt, ph, 1, only_phases=['Li2S', 'LiI', 'Cu2S'])
    chk(abs(r1w['E1_raw']['value'] - r1['E1_raw']['value']) < 1e-12 and r1w['phases_used'] == ['Li2S', 'LiI', 'Cu2S']
        and raises(lambda: e1_record(ok(-370.0, 'eV/cell'), tgt, ph, 1, only_phases=['Li2S', 'LiI', 'Cu2S', 'Li3CuS2']), ValueError),
        '③ G0 ⑤ DFT 쪽: UMA 가 이긴 상만으로 LP · 그 상의 에너지가 없으면 멈춘다 (다른 상으로 안 바꿈)')
    chk(e1_record(flagged(-370.0, 'eV/cell', ['site_reconstructed']), tgt, ph, 1)['E1_raw']['flags'] == ['site_reconstructed'],
        '③ 표지 있는 도핑 셀 에너지 → E1 에 표지가 따라간다 (실패로 안 바꿈)')
    chk(e1_record(failed('relax 미수렴', 'eV/cell'), tgt, ph, 1)['E1_raw']['status'] == 'failed'
        and e1_record(ok(-370.0, 'eV/cell'), tgt, ph, 1)['E1_corr']['status'] == 'undefined',
        '③ 음성: 도핑 셀 값이 없으면 E1 도 없다 · B₀ 없으면 E1_corr = 정의 안 됨 (0 아님)')
    chk(e1_record(ok(-370.0, 'eV/cell'), tgt, ph, 1, stress_GPa=np.diag([-1.0, -1.0, -1.0]), V0_A3=1253.5,
                  B0_GPa=None)['E1_corr']['status'] == 'undefined'
        and abs(e1_record(ok(-370.0, 'eV/cell'), tgt, ph, 2)['E1_raw']['value'] - r1['E1_raw']['value'] / 2) < 1e-12,
        '③ 음성: 응력이 있어도 B₀ 가 없으면 E1_corr = 정의 안 됨 · N_dop 2 면 E1_raw 는 반 (묶음당)')

    # ④ 단위
    c81 = cell_from_atom(ok(0.015, 'eV/atom'), 81)
    chk(abs(c81['value'] - 1.215) < 1e-12 and c81['unit'] == 'eV/cell', '④ 81 원자 · 15 meV/atom = 1.215 eV/셀 (명시 변환)')
    chk(raises(lambda: at_most(ok(1.2, 'eV/cell'), ok(0.015, 'eV/atom')), UnitMismatch)
        and raises(lambda: sub(ok(1.0, 'eV/cluster'), ok(1.0, 'eV/cell')), UnitMismatch)
        and raises(lambda: g2_tier(ok(0.2, 'eV/cell'), DEC), UnitMismatch)
        and raises(lambda: per_cluster(ok(1.0, 'eV/atom'), 1), UnitMismatch),
        '④ 음성: 셀당 · 원자당 · 묶음당을 섞으면 실패 (값이 같아도 — N_dop 1 에서 eV/cell = eV/묶음 숫자)')
    chk(raises(lambda: cell_from_atom(ok(0.015, 'eV/atom'), 81.0), TypedError) and raises(lambda: per_cluster(ok(1, 'eV/cell'), True), TypedError),
        '④ 음성: 개수는 양의 정수로 명시 (81.0 · True 거부)')

    # ⑤ 금속
    sc_m = _qe_fake(4, [[-5.0, -1.0, 0.5, 3.0], [-4.5, 0.8, 0.9, 3.5]])
    gm = gap_record(sc_m, sc_m)
    chk(gm['status'] == 'flagged' and gm['flags'] == ['metallic'] and gm['value'] == 0.0 and gm['raw_cbm_minus_vbm_eV'] < 0,
        '⑤ 띠가 겹친 셀 → metallic · gap = 0 (음수 −0.3 을 안 낸다)')
    ins = _qe_fake(4, [[-5.0, -1.0, 2.0, 3.0], [-4.5, -0.5, 2.5, 3.5]])
    gi = gap_record(ins, ins)
    chk(gi['status'] == 'ok' and abs(gi['value'] - 2.5) < 1e-9, '⑤ 음성: 띠틈이 있는 셀은 ok 2.5 eV (표지 없음)')
    chk(gap_record(sc_m, ins)['flags'] == ['metallic'], '⑤ SCF (smearing) 에서 겹치면 nscf 가 띠틈을 보여도 metallic (금속 지킴 먼저)')
    import extract_gap as XG
    badq = XG._qe_text(False, '     number of electrons       =       4.00', [[-5.0, -1.0, 2.0, 3.0], [-4.5, -0.5, 2.5, 3.5]],
                       qe_line=(-0.5, 3.0))
    chk(gap_record(ins, badq)['status'] == 'failed', '⑤ 음성: nscf 띠가 QE 자체 HOMO/LUMO 와 어긋나면 failed (판독 무효 · 값 없음)')
    dg = dgap_record(gm, gi)
    chk(dg['status'] == 'flagged' and 'metallic' in dg['flags'], '⑤ Δgap 에 metallic 이 따라간다')

    # ⑥ 다중 안장
    p2 = neb_profile([0.0, 0.3, 0.1, 0.35, 0.0], True)
    p1 = neb_profile([0.0, 0.2, 0.4, 0.2, 0.05], True)
    chk(p2['flags'] == ['안장점 하나 아님'] and p2['KRA']['status'] == 'flagged' and p2['n_peaks'] == 2,
        "⑥ 극대가 둘인 NEB → '안장점 하나 아님'")
    chk(p1['flags'] == [] and p1['KRA']['status'] == 'ok' and abs(p1['KRA']['value'] - 0.375) < 1e-12
        and abs(p1['escape']['value'] - 0.4) < 1e-12 and abs(p1['capture']['value'] - 0.35) < 1e-12,
        '⑥ 음성: 봉우리 하나 → ok · KRA 0.375 · 탈출 0.40 · 포획 0.35')
    chk(neb_profile([0.0, 0.3, 0.3, 0.1], True)['n_peaks'] == 1 and neb_profile([0.0, 0.1, 0.2], True)['flags'] == ['안장점 하나 아님'],
        '⑥ 같은 값 꼭대기는 봉우리 하나 · 봉우리 0 (단조) 도 안장점 하나 아님')
    pos = [at.positions.copy() for _ in range(3)]
    pos[1] = pos[1].copy()
    spect = [i for i in range(len(at)) if i != kmv][5]
    pos[1][spect] += [0.9, 0, 0]
    ps = neb_profile([0.0, 0.3, 0.0], True, pos, kmv, at.cell.array)
    chk(ps['flags'] == ['안장점 하나 아님'] and ps['spectator_max_A'] > 0.8, "⑥ 구경꾼 0.9 Å → '안장점 하나 아님'")
    pu = neb_profile([0.0, 0.2, 0.4, 0.2, 0.05], False)
    chk(pu['KRA']['status'] == 'failed' and pu['KRA']['curve_eV'][2] == 0.4 and raises(lambda: neb_profile([0, 1, 0], None), ValueError),
        '⑥ 음성: 미수렴 NEB → failed (곡선은 기록) · 수렴 여부를 안 주면 멈춘다')

    # ⑦ 정규형 · Burnside (li2s_orbits)
    fam4 = O.Family(cell, '4b', 4)
    chk(fz.burnside() == 1248 and fam4.burnside() == 7471 and O.Family(cell, '8c', 1, anion=True).burnside() == 105
        and O.Family(cell, '4a', 1).burnside() == 5, '⑦ 궤도 수 = Burnside (1,248 · 7,471 · 105 · 5)')
    g = 7
    vg = tuple(sorted(int(i) for i in fz.pLi[g][list(vz)]))
    chk(fz.orbit_id((), vz) == fz.orbit_id((), vg) and fz.orbit_id((), vz) != fz.orbit_id((), (v1[0], v1[1], sorted(i for i in fz.v_cand if fz.shell_of[i] == 2)[0])),
        '⑦ 대칭으로 옮긴 같은 배치 = 같은 ID · 다른 배치 = 다른 ID')
    rows, tot = roster_counts(cell)
    chk(tot == CARD_STAGE1_TOTAL and sum(r['n_searched'] for r in rows if r['group'] == 'M5+' and r['site'] == '4b') == 17416,
        '⑦ 1 단계 명단 배치 합계 33,224 · M⁵⁺ 4b 17,416 (= 카드)')

    # ⑧ null 격리
    vals = [ok(0.1, 'eV'), failed('x', 'eV'), undefined('k_V 0', 'eV'), flagged(9.0, 'eV', ['안장점 하나 아님']), ok(0.3, 'eV')]
    mo = mean_ok(vals, 'eV')
    chk(abs(mo['value'] - 0.2) < 1e-12 and mo['n_excluded'] == 3, '⑧ 평균은 ok 만 (0.1 · 0.3 → 0.2 · 셋 제외)')
    chk(at_most(failed('x', 'eV'), thr('G0_4_E2_abs')) is None and at_most(ok(0.05, 'eV'), thr('G0_4_E2_abs')) is True,
        '⑧ 문턱 판정은 ok 만 (값 없음 → None · 통과 아님)')
    chk(raises(lambda: check({'status': 'undefined', 'value': 0.0, 'unit': 'eV', 'reason': 'x'}), TypedError)
        and raises(lambda: ok(float('nan'), 'eV'), TypedError) and raises(lambda: ok(None, 'eV'), TypedError),
        '⑧ 음성: 없는 값을 0 · NaN 으로 두면 거부')
    gates_ok = {'g0': {'pass': True}, 'g1': {'state': 'pass'}, 'g2_mode': 'active'}
    S = lambda e1, e2, esc, far, kv=1, present=True: {'E1_corr': ok(e1, 'eV/cluster'), 'E2': e2, 'E3_escape_min': esc,
                                                     'E3_far_KRA': far, 'k_V': kv, 'escape_present': present}
    ents = [{'element': 'Mg', 'group': 'M2+', 'states': {'8c': S(0.1, ok(-0.2, 'eV'), ok(0.30, 'eV'), ok(0.25, 'eV'))}},
            {'element': 'Ca', 'group': 'M2+', 'states': {'8c': S(0.1, failed('NEB 미수렴', 'eV'), ok(0.2, 'eV'), ok(0.2, 'eV'))}},
            {'element': 'Sr', 'group': 'M2+', 'states': {'8c': S(0.1, flagged(0.1, 'eV', ['검색 불완전']), ok(0.1, 'eV'), ok(0.1, 'eV'))}},
            {'element': 'Zn', 'group': 'M2+', 'states': {'8c': S(0.1, ok(-0.1, 'eV'), flagged(0.01, 'eV', ['안장점 하나 아님']), ok(0.2, 'eV'))}}]
    rk = rank(ents, gates_ok, DEC)
    chk([r['element'] for r in rk['ranked']] == ['Mg'] and sorted(h['element'] for h in rk['held']) == ['Ca', 'Sr', 'Zn'],
        '⑧ status ≠ ok (failed · 검색 불완전 · 안장점 하나 아님) 은 순위 보류 줄로 — 정렬에 안 들어간다')

    # ⑨ 문 연동
    chk(raises(lambda: rank(ents, dict(gates_ok, g0={'pass': False}), DEC), GateRefused), '⑨ G0 불통과면 순위 출력 거부')
    g0f = gate_g0({}, DEC)
    chk(not g0f['pass'] and all(c['passed'] is None for c in g0f['criteria'].values()), '⑨ G0 입력이 비면 판정 불가 = 불통과')
    g1c = gate_g1({'pass': True}, ok(0.2, 'eV'), ok(0.15, 'eV'))
    g1u = gate_g1({'pass': True}, ok(0.2, 'eV'), ok(-0.3, 'eV'))
    g1p = gate_g1({'pass': True}, flagged(0.0, 'eV', ['metallic']), ok(0.05, 'eV'))
    chk(g1c['state'] == 'close' and raises(lambda: stage1_allowed(g1c), GateRefused) and g1u['state'] == 'user_decision'
        and raises(lambda: stage1_allowed(g1u), GateRefused) and stage1_allowed(g1u, 'proceed') and g1p['state'] == 'pass'
        and stage1_allowed(g1p), '⑨ G1 닫힘이면 1 단계 거부 · 하나만 넓어짐 = 사용자 결정 · metallic · 문턱 안 = 통과')
    chk(gate_g1({'pass': False}, ok(0.2, 'eV'), ok(0.2, 'eV'))['state'] == 'not_evaluated'
        and raises(lambda: rank(ents, dict(gates_ok, g1=g1c), DEC), GateRefused), '⑨ G0 불통과면 G1 을 안 본다 · G1 닫힘이면 순위도 거부')
    m = manifest_template()
    chk(raises(lambda: seal_manifest(m), ReadoutRefused), '⑨ 빈 기계 칸 · 안 고른 결정이 있으면 봉인 거부')
    mm = _filled_fixture(m)
    sealed = seal_manifest(mm)
    sha = sealed['seal']['sha256']
    chk(require_readout(sealed, {'manifest_sha256': sha}) == sha, '⑨ 봉인 해시 = 결과 해시 → 판독 허용')
    chk(raises(lambda: require_readout(sealed, {'manifest_sha256': sha[:-1] + ('0' if sha[-1] != '0' else '1')}), ReadoutRefused),
        '⑨ 음성: 매니페스트 해시가 다르면 판독 거부')
    tam = copy.deepcopy(sealed)
    tam['thresholds']['G0_1_rel_mae']['value'] = 0.2
    chk(raises(lambda: require_readout(tam, {'manifest_sha256': sha}), ReadoutRefused), '⑨ 음성: 봉인 뒤 문턱을 고치면 판독 거부')
    chk(raises(lambda: require_readout(m, {'manifest_sha256': None}), ReadoutRefused), '⑨ 음성: 봉인 안 된 매니페스트는 판독 거부')
    half = copy.deepcopy(mm)
    half['software']['qe'] = ''
    chk(raises(lambda: seal_manifest(half), ReadoutRefused), "⑨ 음성: 빈 문자열 칸도 빈 칸 (ok 로 안 본다)")
    und = copy.deepcopy(mm)
    und['open_decisions'][4]['chosen'] = None
    chk(raises(lambda: seal_manifest(und), ReadoutRefused) and raises(lambda: need({}, 'D05'), OpenDecision),
        '⑨ 음성: 결정 하나라도 안 고르면 봉인 · 그 결정을 쓰는 함수가 멈춘다')
    badpp = copy.deepcopy(mm)
    badpp['pseudopotentials']['files']['Li']['sha256'] = '0' * 64
    chk(raises(lambda: seal_manifest(badpp), ReadoutRefused), '⑨ 음성: Li PP 해시가 10-09 파일과 다르면 봉인 거부')
    lostm = copy.deepcopy(mm)
    lostm['mp_snapshot']['entries'].pop(lostm['mp_snapshot']['chemsys'][0])
    w3 = copy.deepcopy(mm)
    w3['mp_snapshot']['window_eV_per_atom'] = 0.03
    cs_ = copy.deepcopy(mm)
    cs_['card']['sha256'] = '0' * 64
    im_ = copy.deepcopy(mm)
    im_['mp_snapshot']['id_migration_note'] = None
    chk(all(raises(lambda x=x: seal_manifest(x), ReadoutRefused) for x in (lostm, w3, cs_, im_)),
        '⑨ 음성: MP 스냅숏에 계 하나 빠짐 · 창 0.03 · 카드 파일 해시 다름 · id 옮김 기록 없음 → 봉인 거부')
    chk(raises(lambda: seal_manifest(sealed), ReadoutRefused)
        and raises(lambda: set_field(copy.deepcopy(sealed), 'software.qe', 'x'), ReadoutRefused)
        and raises(lambda: decide(copy.deepcopy(sealed), 'D05', 'note'), ReadoutRefused),
        '⑨ 음성: 봉인된 매니페스트는 다시 봉인 · 칸 고침 · 결정 고침 모두 거부')
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        for rel_ in (CARD_PATH, DECISIONS_PATH):
            os.makedirs(os.path.join(td, os.path.dirname(rel_)), exist_ok=True)
        shutil.copy(os.path.join(ROOT, CARD_PATH), os.path.join(td, CARD_PATH))

        def _dstate(st_):
            with open(os.path.join(td, DECISIONS_PATH), 'w', encoding='utf-8') as fh:
                json.dump({'decisions': [{'id': DECISION_ID, 'decision_state': st_}]}, fh)
            return manifest_missing(mm, td)
        miss_p, miss_a = _dstate('proposed'), _dstate('active')
    chk(any('active 가 아니다' in x for x in miss_p) and miss_a == [],
        '⑨ 음성: 결정 원장에서 카드 결정이 active 가 아니면 (proposed) 봉인 거부 · active 면 막는 것 없음')
    chk(need({'D06': 'group=pooled;ref=include'}, 'D06') == {'group': 'pooled', 'ref': 'include'}
        and raises(lambda: need({'D06': 'group=pooled'}, 'D06'), OpenDecision)
        and raises(lambda: need({'D06': 'group=x;ref=exclude'}, 'D06'), OpenDecision),
        '⑨ 여러 칸 결정 (D06): 칸마다 하나씩 고른 것만 · 한 칸 빠짐 · 선택지 밖 값 → 멈춘다')

    # ⑩ E2 > 0
    r10 = e2_record(ok(-400.0, 'eV/cell'), [{'w': 5, 'orbit_id': 'R', 'energy': ok(-400.2, 'eV/cell')}], 1)
    chk(r10['E2']['status'] == 'flagged' and r10['E2']['flags'] == ['검색 불완전'] and abs(r10['E2']['value'] - 0.2) < 1e-12,
        "⑩ E2 > 0 → '검색 불완전' 표지 (값 0.2 eV 기록)")
    r10n = e2_record(ok(-400.0, 'eV/cell'), [{'w': 5, 'orbit_id': 'R', 'energy': ok(-399.7, 'eV/cell')}], 1)
    chk(r10n['E2']['status'] == 'ok' and abs(r10n['E2']['value'] + 0.3) < 1e-12 and r10n['E2']['unit'] == 'eV',
        '⑩ 음성: E2 < 0 (붙잡음) 은 ok · 단위 eV (공공 하나)')
    k0 = e2_record(ok(-1.0, 'eV/cell'), [], 0)['E2']
    chk(k0['status'] == 'undefined' and 'k_V = 0' in k0['reason'], '⑩ k_V = 0 → E2 정의 안 됨 (이유 = 공공 없음)')
    rl = [{'w': 2, 'orbit_id': 'R2', 'energy': ok(-399.0, 'eV/cell')},
          {'w': 3, 'orbit_id': 'R3', 'energy': failed('relax 미수렴', 'eV/cell')}]
    chk(e2_record(ok(-400.0, 'eV/cell'), rl[:1], 2)['E2']['status'] == 'failed'
        and e2_record(ok(-400.0, 'eV/cell'), [rl[0], dict(rl[0])], 2)['E2']['status'] == 'failed'
        and e2_record(ok(-400.0, 'eV/cell'), rl, 2)['E2']['status'] == 'failed'
        and e2_record(failed('C* 미수렴', 'eV/cell'), rl[:1], 1)['E2']['status'] == 'failed',
        '⑩ 음성: 풀어낸 상태가 공공 수보다 적음 · 같은 w 둘 · 하나가 값 없음 · C* 값 없음 → E2 failed (최저를 못 정함)')

    # ⑪ Cu–I 7.41 Å 두 궤도
    fcu = O.Family(cell, '8c', 1, anion=True)
    w0 = fcu.v_cand[0]
    f13, f17 = O.far_site(fcu, (13,), (w0,), w0, a), O.far_site(fcu, (17,), (w0,), w0, a)
    chk(round(f13['d_min_A'], 3) == 7.411 and round(f17['d_min_A'], 3) == 6.987 and f13['n_tied_maxmin'] == 1
        and f17['n_tied_maxmin'] == 1 and f13['released_orbit'] != f17['released_orbit'],
        '⑪ Cu–I 7.41 Å S13 → 먼 자리 7.411 Å 한 곳 · S17 → 6.987 Å 한 곳 (서로 다른 궤도 · 다른 먼 자리)')

    # 문 · 순위 · 그 밖
    gi0 = _g0_fixture()
    chk(gate_g0(gi0, DEC)['pass'], 'G0: 맞춘 입력은 ①–⑥ 통과')
    bad1 = copy.deepcopy(gi0)
    bad1['E3_escape']['Zr']['uma'] = ok(0.75, 'eV')
    bad2 = copy.deepcopy(gi0)
    bad2['E1_raw']['Se']['uma'] = ok(2.0, 'eV/cluster')
    bad3 = copy.deepcopy(gi0)
    bad3['rel_energy_groups']['Zr'][2]['uma'] = ok(0.65, 'eV/cell')
    chk(not gate_g0(bad1, DEC)['pass'] and gate_g0(bad1, DEC)['criteria']['6']['passed'] is False
        and not gate_g0(bad2, DEC)['pass'] and not gate_g0(bad3, DEC)['pass'],
        'G0 음성: ⑥ 탈출 0.25 차 · ⑤ E1 순서 뒤집힘 · ① MAE 0.15 → 불통과')
    f2 = copy.deepcopy(gi0)
    f2['forces'][0]['F_dft'] = np.asarray(f2['forces'][0]['F_uma']) + 0.5
    s3 = copy.deepcopy(gi0)
    s3['zr_8c_minus_4b']['uma'] = ok(0.40, 'eV/cell')
    d4 = copy.deepcopy(gi0)
    d4['E2']['Zr8c']['dft'] = ok(-0.60, 'eV')
    g4s = copy.deepcopy(gi0)
    g4s['E2']['CuI'] = {'uma': ok(0.03, 'eV'), 'dft': ok(-0.06, 'eV')}
    a5 = copy.deepcopy(gi0)
    a5['E1_raw']['Se']['uma'] = ok(-0.20, 'eV/cluster')
    o5 = copy.deepcopy(gi0)
    o5['E1_raw']['Zr4b'] = {'uma': ok(1.14, 'eV/cluster'), 'dft': ok(1.16, 'eV/cluster')}
    o5['E1_raw']['Zr8c']['dft'] = ok(1.20, 'eV/cluster')
    cr = lambda x, k: gate_g0(x, DEC)['criteria'][k]
    chk(cr(f2, '2')['passed'] is False and cr(s3, '3')['passed'] is False and cr(d4, '4')['passed'] is False
        and cr(g4s, '4')['passed'] is False and cr(a5, '5')['passed'] is False and cr(a5, '5')['order_ok']
        and cr(o5, '5')['passed'] is False and cr(o5, '5')['abs_ok'],
        'G0 음성: ② 힘 0.87 eV/Å · ③ Zr 8c−4b 부호 반대 · ④ E2 차 0.20 · ④ 부호 반대 (|E2_DFT| 0.06 · 차 0.09) · '
        '⑤ 절대 차 0.30 (순서 같음) · ⑤ 순서만 뒤집힘 (차 ≤ 0.15) → 각각 불통과')
    chk(raises(lambda: gate_g0(gi0, {}), OpenDecision), 'G0 음성: 결정 (D06 · D07 · D08) 없이 부르면 멈춘다')
    c1x = gate_g0(gi0, DEC)['criteria']['1']
    c1i = gate_g0(gi0, dict(DEC, D06='group=per_group;ref=include'))['criteria']['1']
    chk(abs(c1x['mae_per_group']['CuI'] - 0.03) < 1e-12 and abs(c1i['mae_per_group']['CuI'] - 0.02) < 1e-12
        and c1x['reference'] == {'CuI': 'C*', 'Zr': '8c C*'}, 'G0 ①: 기준 = 묶음의 UMA C* (Zr 은 8c C*) · D06 ref exclude 0.03 대 include 0.02')
    sw = copy.deepcopy(gi0)
    sw['rel_energy_groups']['Zr'][3]['uma'] = ok(-0.10, 'eV/cell')
    chk(gate_g0(sw, DEC)['criteria']['1']['reference']['Zr'] == '4b C*', 'G0 ①: 4b C* 가 UMA 에서 더 낮으면 그쪽이 0 (자동 · 사람이 안 고름)')
    nr = copy.deepcopy(gi0)
    nr['rel_energy_groups']['CuI'][0]['role'] = 'second'
    chk(gate_g0(nr, DEC)['criteria']['1']['passed'] is None, 'G0 ① 음성: 묶음에 C* 가 없으면 판정 불가')
    c2 = gate_g0(gi0, DEC)['criteria']['2']
    chk(c2['passed'] and c2['n_structures'] == 3 and c2['n_local'] == 2, 'G0 ②: 무도핑 셀 (국소 집합 없음) 은 전역만 · 국소 RMSE 는 결함 셀만')
    chk(raises(lambda: force_rmse(np.zeros((4, 3)), np.zeros((4, 3)), []), ValueError)
        and raises(lambda: force_rmse(np.zeros((4, 3)), np.zeros((5, 3))), ValueError), 'G0 ② 음성: 빈 국소 집합 · 모양이 다른 힘은 거부')
    na = O.Family(cell, '8c', 0)
    at0, sm0 = O.build_atoms(na, (), (), a, 'Na')
    n_li_s = len(local_atoms(cell, sm0, [('8c', 0)], [], 'li_sublattice'))
    n_any_s = len(local_atoms(cell, sm0, [('8c', 0)], [], 'nearest_any'))
    f4b = O.Family(cell, '4b', 0)
    at4, sm4 = O.build_atoms(f4b, (), (), a, 'Y')
    n4 = (len(local_atoms(cell, sm4, [('4b', 0)], [], 'li_sublattice')), len(local_atoms(cell, sm4, [('4b', 0)], [], 'nearest_any')))
    lz = {m_: set(local_atoms(cell, sm, [('8c', 0)], [('8c', i) for i in vz], m_)) for m_ in LOCAL_MODES}
    chk((n_li_s, n_any_s) == (7, 5) and n4 == (9, 9) and lz['union'] == lz['li_sublattice'] | lz['nearest_any']
        and dop[0] in lz['nearest_any'] and local_atoms(cell, sm0, [], [], 'union') == []
        and raises(lambda: local_atoms(cell, sm, [('8c', 0)], [], 'x'), OpenDecision),
        'G0 ② 국소 집합: 8c 도펀트 = 자신 + Li 6 (li) · S 4 (nearest) · 4b = 자신 + Li 8 · union = 합 · 결함 없음 = 빈 목록')
    chk(pick_lower_state(ok(-1.0, 'eV/cell'), ok(-0.9, 'eV/cell'))[0] == '8c' and raises(
        lambda: pick_lower_state(ok(-1.0, 'eV/cell'), failed('x', 'eV/cell')), Undefined)
        and lowest_escape([p2, p1, neb_profile([0.0, 0.45, 0.0], True)]) == 1,
        '낮은 상태 고르기 (둘 다 ok 일 때만) · 탈출 최저 홉 (ok 만 · 표지 있는 p2 0.35 는 더 낮아도 안 고름 → p1 0.40)')
    se_pass = g2_mode(ok(0.2, 'eV/cluster'), DEC)
    se_fail = g2_mode(ok(0.4, 'eV/cluster'), DEC)
    chk(se_pass == 'active' and se_fail == 'flag_only_user_decision', 'G2: Se 층 1 → 순위 기준 · 못 들면 표지만 + 사용자 결정')
    chk(g2_tier(ok(0.2606, 'eV/cluster'), {'D09': 'literal'}) == 1 and g2_tier(ok(0.2606, 'eV/cluster'), {'D09': 'formula'}) == 2,
        'G2: 0.2606 은 D09 에 따라 층이 갈린다 (0.261 대 0.26059 — 결정이 필요한 까닭)')
    gs = g3_stress(np.diag([-2.0, -2.0, -2.0]), DEC)
    gs2 = g3_stress(np.diag([0.5, -0.4, -0.1]), DEC)
    chk(gs['flag'] and abs(gs['P_GPa'] - 2.0) < 1e-12 and not gs2['flag'] and abs(gs2['P_GPa']) < 1e-12,
        'G3: |P| 2 GPa → 응력 표지 · 편차 0.8 GPa (Frobenius 0.79) → 표지 없음')
    gs3 = g3_stress(np.diag([1.5, -1.5, 0.0]), DEC)
    chk(gs3['flag'] and abs(gs3['P_GPa']) < 1e-12, 'G3: P = 0 이어도 편차 ‖σ_dev‖ 2.1 GPa > 1.0 → 응력 표지')
    g4 = gate_g4({'E2': ok(-0.30, 'eV'), 'E3_escape_min': ok(0.30, 'eV'), 'E3_far_KRA': ok(0.25, 'eV')},
                 {'E2': ok(-0.40, 'eV'), 'E3_escape_min': ok(0.31, 'eV'), 'E3_far_KRA': ok(0.27, 'eV')}, DEC)
    chk(g4['redo_at_444'] == ['E2'] and not g4['cannot_judge'], 'G4: E2 |Δ| 0.10 > 0.05 → E2 를 4×4×4 로 · ΔE3 |Δ| 0.01 은 그대로')
    g4b = gate_g4({'E2': ok(-0.30, 'eV'), 'E3_escape_min': ok(0.30, 'eV'), 'E3_far_KRA': ok(0.25, 'eV')},
                  {'E2': ok(-0.31, 'eV'), 'E3_escape_min': ok(0.40, 'eV'), 'E3_far_KRA': ok(0.26, 'eV')}, DEC)
    g4c = gate_g4({'E2': failed('x', 'eV'), 'E3_escape_min': ok(0.30, 'eV'), 'E3_far_KRA': ok(0.25, 'eV')},
                  {'E2': ok(-0.40, 'eV'), 'E3_escape_min': ok(0.31, 'eV'), 'E3_far_KRA': ok(0.27, 'eV')}, DEC)
    chk(g4b['redo_at_444'] == ['dE3'] and g4c['cannot_judge'] == ['E2'] and 'E2' not in g4c['redo_at_444'],
        'G4: ΔE3 |Δ| 0.09 > 0.04 → ΔE3 를 4×4×4 로 · E2 값 없음 → 판정 불가 목록 (넘음으로 안 셈)')
    tie = [{'element': e, 'group': 'M3+', 'states': {'8c': S(e1, ok(0.0, 'eV'), ok(ee, 'eV'), ok(0.0, 'eV'), kv)}}
           for e, e1, ee, kv in (('Al', 0.2, 0.30, 2), ('Ga', 0.1, 0.33, 2), ('Sc', 0.15, 0.34, 3), ('In', 0.1, 0.50, 2))]
    rt = rank(tie, gates_ok, DEC)
    chk([r['element'] for r in rt['ranked']] == ['Sc', 'Ga', 'Al', 'In'], '순위 동점 (0.05 안): k_V 큰 쪽 → E1_corr 낮은 쪽 (Sc · Ga · Al · In)')
    chk([r['element'] for r in rank(tie, gates_ok, dict(DEC, D14='chain'))['ranked']] == ['Sc', 'Ga', 'Al', 'In'],
        '순위 동점 chain 묶기도 같은 답 (이 예)')
    two = [{'element': 'Ti', 'group': 'M4+', 'states': {'8c': S(0.30, ok(-0.1, 'eV'), ok(0.2, 'eV'), ok(0.2, 'eV'), 3),
                                                        '4b': S(0.35, ok(-0.2, 'eV'), ok(0.5, 'eV'), ok(0.3, 'eV'), 4)}}]
    r2s = rank(two, gates_ok, DEC)
    chk(r2s['ranked'][0]['state'] == '8c' and '자리 미정' in r2s['ranked'][0]['notes'] and '준안정' in r2s['ranked'][0]['notes'],
        "순위: 8c · 4b 중 E1_corr 낮은 쪽 · 차 0.05 < 0.10 → '자리 미정' · 층 2 → '준안정'")
    hs = rank([{'element': 'Nb', 'group': 'M5+', 'states': {'8c': S(0.30, ok(-0.1, 'eV'), ok(0.2, 'eV'), ok(0.2, 'eV'), 4),
                                                          '4b': dict(S(0.35, ok(-0.2, 'eV'), ok(0.5, 'eV'), ok(0.3, 'eV'), 5),
                                                                     E1_corr=failed('relax 미수렴', 'eV/cluster'))}}], gates_ok, DEC)
    chk(not hs['ranked'] and hs['held'][0]['element'] == 'Nb' and '상태를 못 고름' in hs['held'][0]['why'],
        '순위 음성: 8c · 4b 중 하나의 E1_corr 이 없으면 상태를 안 고르고 보류 (값 있는 쪽으로 몰래 안 감)')
    seven = [{'element': e, 'group': 'M2+', 'states': {'8c': S(0.1, ok(0.0, 'eV'), ok(0.1 * (i + 1), 'eV'), ok(0.0, 'eV'), 1)}}
             for i, e in enumerate(('Mg', 'Ca', 'Sr', 'Ba', 'Zn', 'Cd', 'Hg'))]
    r7 = rank(seven, gates_ok, DEC)
    chk(len(r7['ranked']) == 7 and r7['stage2'] == ['Mg', 'Ca', 'Sr', 'Ba', 'Zn'], '순위: 2 단계로 넘기는 것은 위 K = 5 개')
    ref = [{'element': 'Zr', 'group': 'ref', 'states': {'8c': S(0.1, ok(-0.1, 'eV'), ok(0.2, 'eV'), ok(0.2, 'eV'), 3)}},
           {'element': 'I', 'group': 'internal', 'states': {'4a': S(0.1, ok(-0.1, 'eV'), ok(0.2, 'eV'), ok(0.2, 'eV'), 1)}},
           {'element': 'Na', 'group': 'iso', 'states': {'8c': S(0.1, undefined('k_V 0', 'eV'), undefined('k_V 0', 'eV'),
                                                                 undefined('k_V 0', 'eV'), 0)}}]
    rr = rank(ref, gates_ok, DEC)
    chk(not rr['ranked'] and rr['references'][0]['mark'] == '기준' and rr['internal'][0]['mark'] == '내부 대조'
        and rr['isoelectronic'][0]['element'] == 'Na', "순위: 기준 · 내부 대조 (D15 marked) · 등전자는 순위 자리를 안 차지")
    iso = [{'element': 'Se', 'group': 'ref', 'states': {'4a': S(0.05, undefined('k_V 0', 'eV'), undefined('k_V 0', 'eV'),
                                                                undefined('k_V 0', 'eV'), 0)}},
           {'element': 'Cu', 'group': 'internal', 'states': {'8c': S(0.3, undefined('k_V 0', 'eV'), undefined('k_V 0', 'eV'),
                                                                     undefined('k_V 0', 'eV'), 0)}}]
    ri = rank(iso, gates_ok, DEC)
    chk([(r['element'], r.get('mark')) for r in ri['isoelectronic']] == [('Se', '기준'), ('Cu', '내부 대조')]
        and [r['element'] for r in ri['references']] == ['Se'], '순위: 등전자 표에 Se_S (기준) · Cu_Li (내부 대조) 를 같이 · Se 는 기준 줄에도')
    t3 = [{'element': 'La', 'group': 'M3+', 'states': {'8c': S(1.4, ok(-0.1, 'eV'), ok(0.3, 'eV'), ok(0.2, 'eV'), 2)}}]
    ra, rf = rank(t3, gates_ok, DEC), rank(t3, dict(gates_ok, g2_mode='flag_only_user_decision'), DEC)
    chk(ra['out_of_ranking'][0]['element'] == 'La' and not ra['ranked'] and rf['ranked'][0]['element'] == 'La'
        and any('층 3' in n_ for n_ in rf['ranked'][0]['notes']) and 'user_decision_required' in rf,
        'G2: Se 통과 → 층 3 은 순위 밖 · Se 못 넘음 → 층 3 도 순위에 남고 표지 + 사용자 결정')
    chk(e_eff(ok(-0.2, 'eV'), undefined('없음', 'eV'), ok(0.3, 'eV'), False)['value'] == 0.5
        and e_eff(ok(-0.2, 'eV'), ok(0.6, 'eV'), ok(0.3, 'eV'), True)['value'] == 0.6,
        'E_eff = max(탈출 최소, −E2 + 먼 KRA) · 첫 껍질 공공 없으면 탈출 항 빠짐')
    far = neb_profile([0.0, 0.3, 0.05], True)
    chk('비대칭' in e3_summary([p1], far, True, dict(DEC, D05='hold'))['E3_far_KRA'].get('flags', [])
        and e3_summary([p1], far, True, DEC)['E3_far_KRA']['status'] == 'ok',
        "E3: 먼 경로 |E_f − E_i| 0.05 > 0.03 → '비대칭' (D05 hold = 표지 · note = 기록만)")
    e3f = e3_summary([p1, neb_profile([0.0, 0.2, 0.1], False)], far, True, DEC)['E3_escape_min']
    e3g = e3_summary([p1, p2], far, True, DEC)['E3_escape_min']
    chk(e3f['status'] == 'failed' and e3g['status'] == 'flagged' and e3g['flags'] == ['안장점 하나 아님']
        and abs(e3g['value'] - 0.35) < 1e-12,
        'E3 탈출 최소: 홉 하나라도 값 없음 → failed · 표지 있는 홉 (0.35) 이 섞이면 최소에 표지를 합친다 (보수적)')
    hl = hop_line(0.30, 300.0)
    chk(isinstance(hl, str) and '홉 수 검산' in hl, '장벽 문장의 홉 수 검산 한 줄 (collect_neb.hop_check)')
    # B₀ · NEB 배관 (장난감)
    V0, B0, Bp = 46.4, 40.0, 4.0
    from ase.units import GPa as _GPa
    Bev = B0 * _GPa
    Vs = [V0 * f for f in b0_fractions(DEC)]
    Es = [-10 + 9 * V0 * Bev / 16 * (((V0 / v) ** (2 / 3) - 1) ** 3 * Bp + ((V0 / v) ** (2 / 3) - 1) ** 2 * (6 - 4 * (V0 / v) ** (2 / 3)))
          for v in Vs]
    fb = fit_b0(Vs, Es)
    chk(abs(fb['B0_GPa'] - 40.0) < 0.05 and abs(fb['V0_A3'] - V0) < 1e-3, f"B₀ 7 점 BM3: 40 GPa 되찾음 ({fb['B0_GPa']:.3f})")
    chk(raises_msg(lambda: fit_b0(Vs[:6], Es[:6]), ValueError, '7 점')
        and raises_msg(lambda: fit_b0([V0 * (1 + 0.02 * i) for i in range(7)], sorted(Es)), ValueError, '끝점'),
        'B₀ 음성: 6 점 · 최저가 끝점이면 거부 (그 검사가 잡는다 — 겹침 · V₀ 범위 검사가 대신 잡은 것과 가른다)')
    try:
        from ase import Atoms
        a0 = Atoms('HH', positions=[[0, 5, 0], [0, 0, 0]], cell=[10, 10, 10], pbc=False)
        a1 = Atoms('HH', positions=[[0, 5, 0], [2.0, 0, 0]], cell=[10, 10, 10], pbc=False)
        toy = _ToyCalc()
        a0.calc = toy
        a1.calc = toy
        rn = uma_neb(a0, a1, toy, DEC, steps=600)
        pr = neb_profile(rn['energies_eV'], rn['converged'])
        chk(rn['converged'] and rn['n_images_total'] == 9 and abs(pr['E_saddle_eV'] - 1.0) < 0.02 and pr['n_peaks'] == 1,
            f"NEB 구동기 배관 (장난감 · 상 9 · CI 단계 · IDPP): 안장점 {pr['E_saddle_eV']:.3f} eV ≈ 1")
        chk(raises(lambda: uma_neb(a0, a1, toy, {}, steps=10), OpenDecision), 'NEB 구동기 음성: D01–D03 없이 부르면 멈춘다')
        rn7 = uma_neb(a0, a1, toy, dict(DEC, D01='total'), steps=600)
        chk(rn['climb'] and rn7['n_images_total'] == 7 and rn7['converged'],
            'NEB 구동기: D02 staged → 끝 단계에 CI 켬 · D01 total → 끝 포함 7 상 (안쪽 5)')
        bad_end = Atoms('HHe', positions=[[0, 5, 0], [2.0, 0, 0]], cell=[10, 10, 10], pbc=False)
        chk(raises_msg(lambda: uma_neb(a0, bad_end, toy, DEC, steps=10), ValueError, '끝점 원자 순서'),
            'NEB 구동기 음성: 끝점 원자 순서가 다르면 우리 검사가 멈춘다 (ase NEB 의 같은 검사에 기대지 않는다)')
        rx = uma_relax(a0.copy(), toy, fmax=0.01, steps=200)
        chk(rx['converged'] and rx['stress_GPa'] is None and rx['energy']['status'] == 'ok',
            '이완 구동기 배관: 수렴은 힘으로 · 응력을 못 주면 None (0 아님)')
        a_off = a1.copy()
        a_off.positions[1, 0] = 0.5                  # cos 우물 중턱 (힘 ≠ 0)
        rx2 = uma_relax(a_off, toy, fmax=1e-9, steps=1)
        chk(rx2['energy']['status'] == 'failed' and rx2['energy']['value'] is None, '이완 음성: 미수렴은 failed (값 None · 마지막 에너지는 따로)')
    except ImportError:
        chk(False, 'ase 없음 — 배관 시험 못 함')
    print(f'selftest: {sum(ok_)}/{len(ok_)}')
    return 0 if all(ok_) else 1


def _filled_fixture(m):
    """selftest 용으로 기계 칸을 가짜로 채운 사본 (판독용 아님)."""
    mm = copy.deepcopy(m)
    mm['software'].update({'fairchem': '0.0-test', 'qe': '7.4.1', 'ase': '3.30.0', 'pymatgen': '0-test'})
    mm['software']['uma_checkpoint'].update({'file': '/x/uma.pt', 'sha256': 'a' * 64})
    for e, info in mm['pseudopotentials']['files'].items():
        info['file'] = info.get('expected_file') or f'{e.lower()}_test.UPF'
        info['sha256'] = info.get('expected_sha256') or 'b' * 64
    mm['mp_snapshot'].update({'query_date': '2026-12-09', 'db_version': 'test', 'manifest_shell_sha256': 'c' * 64,
                              'entries': {c: {'all': ['mp-1'], 'selected': ['mp-1']} for c in mm['mp_snapshot']['chemsys']},
                              'id_migration_note': 'test'})
    mm['host']['uma'].update({'prim_cell_A': [[0, 2.85, 2.85], [2.85, 0, 2.85], [2.85, 2.85, 0]], 'a_conv_A': 5.70})
    mm['uma_li2s_B0'].update({'volume_fractions': [0.94, 0.96, 0.98, 1.0, 1.02, 1.04, 1.06], 'volumes_A3': [1] * 7,
                              'energies_eV': [1] * 7, 'B0_GPa': 40.0, 'V0_A3': 46.0})
    for d in mm['open_decisions']:
        d['chosen'] = d['recommendation']
    return mm


def _g0_fixture():
    E = lambda v, u='eV/cell': ok(v, u)
    F = np.random.default_rng(5).normal(0, 0.05, (78, 3))
    return {
        'rel_energy_groups': {
            'CuI': [{'label': 'C*', 'role': 'cstar', 'uma': E(0.0), 'dft': E(0.0)},
                    {'label': '2nd', 'role': 'second', 'uma': E(0.10), 'dft': E(0.12)},
                    {'label': 'rel', 'role': 'released', 'uma': E(0.30), 'dft': E(0.26)}],
            'Zr': [{'label': '8c C*', 'role': 'cstar', 'uma': E(0.0), 'dft': E(0.0)},
                   {'label': '8c 2nd', 'role': 'second', 'uma': E(0.05), 'dft': E(0.07)},
                   {'label': '8c rel', 'role': 'released', 'uma': E(0.20), 'dft': E(0.15)},
                   {'label': '4b C*', 'role': 'cstar', 'uma': E(0.40), 'dft': E(0.45)},
                   {'label': '4b 2nd', 'role': 'second', 'uma': E(0.50), 'dft': E(0.52)},
                   {'label': '4b rel', 'role': 'released', 'uma': E(0.70), 'dft': E(0.66)}]},
        'forces': [{'label': 'f', 'set': 'forward', 'F_uma': F, 'F_dft': F * 1.1, 'local_idx': list(range(12)), 'local_mode': 'union'},
                   {'label': 'undoped', 'set': 'forward', 'F_uma': F, 'F_dft': F * 1.05, 'local_idx': [], 'local_mode': 'union'},
                   {'label': 'r', 'set': 'reverse', 'F_uma': F * 0.9, 'F_dft': F, 'local_idx': list(range(12)), 'local_mode': 'union'}],
        'zr_8c_minus_4b': {'uma': E(-0.40), 'dft': E(-0.45)},
        'E2': {k: {'uma': ok(v, 'eV'), 'dft': ok(v + 0.03, 'eV')} for k, v in (('CuI', -0.20), ('Zr8c', -0.40), ('Zr4b', -0.10))},
        'E1_raw': {k: {'uma': ok(v, 'eV/cluster'), 'dft': ok(v + 0.05, 'eV/cluster')}
                   for k, v in (('Se', 0.05), ('CuI', 0.60), ('Zr8c', 1.10), ('Zr4b', 1.50))},
        'E3_escape': {k: {'uma': ok(v, 'eV'), 'dft': ok(v + 0.04, 'eV')} for k, v in (('Zr', 0.50), ('CuI', 0.30))},
    }


# ---------------------------------------------------------------- 명령
def _load(p):
    return json.load(open(p, encoding='utf-8'))


def _dump(obj, p):
    with open(p, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))


def _typed_tree(x):
    if isinstance(x, dict) and x.get('status') in STATUSES and 'value' in x:
        return check(x)
    if isinstance(x, dict):
        return {k: _typed_tree(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_typed_tree(v) for v in x]
    return x


def main():
    if '--selftest' in sys.argv[1:]:
        return _selftest()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub_ = ap.add_subparsers(dest='cmd', required=True)
    p = sub_.add_parser('manifest-init')
    p.add_argument('--out', required=True)
    for name in ('manifest-check', 'manifest-seal'):
        sub_.add_parser(name).add_argument('--manifest', required=True)
    p = sub_.add_parser('decide', help='사용자가 고른 것을 적는다')
    p.add_argument('--manifest', required=True)
    p.add_argument('--id', required=True)
    p.add_argument('--choice', required=True)
    p = sub_.add_parser('manifest-set', help='기계 칸 채우기 (JSON {점 경로: 값})')
    p.add_argument('--manifest', required=True)
    p.add_argument('--json', required=True)
    p = sub_.add_parser('probe-software')
    p.add_argument('--qe-out')
    p.add_argument('--uma-checkpoint')
    p.add_argument('--manifest')
    p = sub_.add_parser('pp-fill')
    p.add_argument('--manifest', required=True)
    p.add_argument('--pseudo-dir', required=True)
    p = sub_.add_parser('mp-fill')
    p.add_argument('--manifest', required=True)
    p.add_argument('--shell-manifest', required=True, help='dissolution_energy.py shell-fetch 의 manifest_shell.json')
    p = sub_.add_parser('host-fill')
    p.add_argument('--manifest', required=True)
    p.add_argument('--prim-cell', required=True, help='UMA 이완 프리미티브 셀 JSON (3×3 Å)')
    p = sub_.add_parser('b0-fit')
    p.add_argument('--manifest', required=True)
    p.add_argument('--ev', required=True, help='JSON {volumes_A3: [7], energies_eV: [7]}')
    p = sub_.add_parser('readout')
    p.add_argument('--manifest', required=True)
    p.add_argument('--results', required=True)
    p.add_argument('--out', required=True)
    a = ap.parse_args()
    if a.cmd == 'manifest-init':
        if os.path.exists(a.out):
            sys.exit(f'⛔ {a.out} 가 이미 있다 — 덮어쓰지 않는다')
        _dump(manifest_template(), a.out)
        print(f'매니페스트 틀 → {a.out} (기계 칸 {len(REQUIRED_FIELDS)} · 결정 {len(OPEN_DECISIONS)} 비어 있음)')
        return 0
    m = _load(a.manifest) if getattr(a, 'manifest', None) else None
    if a.cmd == 'manifest-check':
        miss = manifest_missing(m)
        print('봉인 가능' if not miss else '봉인 못 함:\n  ' + '\n  '.join(miss))
        return 0 if not miss else 2
    if a.cmd == 'manifest-seal':
        try:
            s = seal_manifest(m)
        except ReadoutRefused as e:
            print(f'⛔ {e}')
            return 2
        _dump(s, a.manifest)
        print(f"봉인 {s['seal']['sha256']}")
        return 0
    if a.cmd == 'decide':
        _dump(decide(m, a.id, a.choice), a.manifest)
        print(f'{a.id} = {a.choice}')
        return 0
    if a.cmd == 'manifest-set':
        for k, v in _load(a.json).items():
            set_field(m, k, v)
        _dump(m, a.manifest)
        return 0
    if a.cmd == 'probe-software':
        sw = collect_software(a.qe_out, a.uma_checkpoint)
        print(json.dumps(sw, ensure_ascii=False, indent=1))
        if m is not None:
            for k in ('fairchem', 'ase', 'pymatgen', 'qe'):
                set_field(m, f'software.{k}', sw[k])
            set_field(m, 'software.uma_checkpoint.file', sw['uma_checkpoint']['file'])
            set_field(m, 'software.uma_checkpoint.sha256', sw['uma_checkpoint']['sha256'])
            _dump(m, a.manifest)
        return 0
    if a.cmd == 'pp-fill':
        import build_neb_inputs as BN
        pool = BN.find_pseudos(a.pseudo_dir)
        for e in STAGE0_PP_ELEMENTS:
            if e not in pool:
                sys.exit(f'⛔ {e} PP 가 {a.pseudo_dir} 에 없다')
            set_field(m, f'pseudopotentials.files.{e}.file', pool[e])
            set_field(m, f'pseudopotentials.files.{e}.sha256', _sha256_file(os.path.join(a.pseudo_dir, pool[e])))
        _dump(m, a.manifest)
        bad = [x for x in manifest_missing(m) if x.startswith('PP')]
        print('PP 채움' + (f' ⛔ {bad}' if bad else ''))
        return 0 if not bad else 2
    if a.cmd == 'mp-fill':
        sm = _load(a.shell_manifest)
        if sm.get('window_eV_per_atom') != 0.10:
            sys.exit(f"⛔ shell-fetch 창 {sm.get('window_eV_per_atom')} ≠ 카드 0.10")
        if sm.get('missing'):
            sys.exit(f"⛔ shell-fetch 에 빠진 부분계가 있다: {sm['missing']}")
        set_field(m, 'mp_snapshot.query_date', sm.get('date'))
        set_field(m, 'mp_snapshot.db_version', sm.get('mp_database_version'))
        set_field(m, 'mp_snapshot.entries', {cs: {'all': [d['material_id'] for d in v['docs']],
                                                   'selected': [d['material_id'] for d in v['selected']]}
                                              for cs, v in sm['chemsys'].items()})
        set_field(m, 'mp_snapshot.manifest_shell_sha256', _sha256_file(a.shell_manifest))
        _dump(m, a.manifest)
        print(f"MP {sm.get('mp_database_version')} · 계 {len(sm['chemsys'])} · ⚠ mp_snapshot.id_migration_note 는 id 옮김을 "
              f"확인한 뒤 manifest-set 으로 따로 채운다 (빈 칸이면 봉인 거부)")
        return 0
    if a.cmd == 'host-fill':
        cell3 = _load(a.prim_cell)
        set_field(m, 'host.uma.prim_cell_A', cell3)
        set_field(m, 'host.uma.a_conv_A', O.a_conv_from_prim(cell3))
        _dump(m, a.manifest)
        return 0
    if a.cmd == 'b0-fit':
        ev = _load(a.ev)
        fr = b0_fractions(decisions_from_manifest(m))
        r = fit_b0(ev['volumes_A3'], ev['energies_eV'])
        for k, v in (('volume_fractions', fr), ('volumes_A3', ev['volumes_A3']), ('energies_eV', ev['energies_eV']),
                     ('B0_GPa', r['B0_GPa']), ('V0_A3', r['V0_A3'])):
            set_field(m, f'uma_li2s_B0.{k}', v)
        _dump(m, a.manifest)
        print(f"UMA Li₂S B₀ {r['B0_GPa']:.2f} GPa · V₀ {r['V0_A3']:.3f} Å³")
        return 0
    if a.cmd == 'readout':
        res = _typed_tree(_load(a.results))
        try:
            sha = require_readout(m, res)
        except ReadoutRefused as e:
            print(f'⛔ {e}')
            return 3
        dec = decisions_from_manifest(m)
        out = {'manifest_sha256': sha, 'date': date.today().isoformat()}
        out['G0'] = gate_g0(res.get('g0', {}), dec)
        g1in = res.get('g1') or {}
        out['G1'] = gate_g1(out['G0'], g1in.get('dgap_zr', failed('없음', 'eV')), g1in.get('dgap_cui', failed('없음', 'eV')))
        if res.get('ranking'):
            try:
                gates = {'g0': out['G0'], 'g1': out['G1'], 'g1_user_choice': res['ranking'].get('g1_user_choice'),
                         'g2_mode': g2_mode(res['ranking']['se_E1_corr'], dec)}
                out['ranking'] = rank(res['ranking']['entries'], gates, dec)
            except GateRefused as e:
                out['ranking'] = {'refused': str(e)}
        _dump(out, a.out)
        print(f"G0 {'통과' if out['G0']['pass'] else '불통과'} · G1 {out['G1']['state']} → {a.out}")
        return 0
    return 1


if __name__ == '__main__':
    sys.exit(main())
