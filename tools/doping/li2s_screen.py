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
import errno
import hashlib
import itertools
import json
import math
import os
import posixpath
import re
import sys
import tempfile
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext

import numpy as np

BOHR_TO_A = 0.529177210903

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(ROOT, 'tools', 'cascade'))
sys.path.insert(2, os.path.join(ROOT, 'tools', 'sei'))
import li2s_orbits as O  # noqa: E402

CARD_PATH = 'db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json'
DECISIONS_PATH = 'db/governance/decisions.json'
DECISION_ID = 'D-2026-12-08-li2s-cathode-doping-screen'
AMEND1_DECISION_ID = 'D-2026-12-08-li2s-cathode-doping-amend1-open-decisions'
DECISION_SCOPE = 'li2s_cathode.doping_screen'
REQUIRED_DECISION_IDS = (DECISION_ID, AMEND1_DECISION_ID)
B0_FRAC_TOL = 2e-3
B0_REFIT_TOL = 1e-3
V0_REFIT_TOL = 1e-3
G0_REL_ENERGY_GROUPS = ('CuI', 'Zr')
G0_REL_ENERGY_ROLES = {
    'CuI': (('CuI', 'cstar'), ('CuI', 'second'), ('CuI', 'released')),
    'Zr': (('8c', 'cstar'), ('8c', 'second'), ('8c', 'released'),
           ('4b', 'cstar'), ('4b', 'second'), ('4b', 'released')),
}
G0_FORWARD_ROLES = (
    'CuI_cstar', 'CuI_second', 'CuI_released',
    'Zr8c_cstar', 'Zr8c_second', 'Zr8c_released',
    'Zr4b_cstar', 'Zr4b_second', 'Zr4b_released',
    'Se_cstar', 'undoped',
)
G0_REVERSE_ROLES = (
    'E4_Se', 'E4_CuI', 'E4_Zr8c', 'E4_Zr4b',
    'NEB_Zr_initial', 'NEB_Zr_final', 'NEB_CuI_initial', 'NEB_CuI_final',
)
G0_ROLE_COMPOSITION = {
    'undoped': {'Li': 54, 'S': 27},
    'Se_cstar': {'Li': 54, 'S': 26, 'Se': 1},
    'E4_Se': {'Li': 54, 'S': 26, 'Se': 1},
    **{r: {'Li': 52, 'Cu': 1, 'S': 26, 'I': 1} for r in (
        'CuI_cstar', 'CuI_second', 'CuI_released', 'E4_CuI', 'NEB_CuI_initial', 'NEB_CuI_final')},
    **{r: {'Li': 50, 'Zr': 1, 'S': 27} for r in (
        'Zr8c_cstar', 'Zr8c_second', 'Zr8c_released', 'Zr4b_cstar', 'Zr4b_second', 'Zr4b_released',
        'E4_Zr8c', 'E4_Zr4b', 'NEB_Zr_initial', 'NEB_Zr_final')},
}
G0_ROLE_NAT = {r: sum(c.values()) for r, c in G0_ROLE_COMPOSITION.items()}
G0_ROLE_SITE_SPEC = {
    'undoped': ((), 0),
    'Se_cstar': ((('Se', '4a'),), 0),
    'E4_Se': ((('Se', '4a'),), 0),
    **{r: ((('Cu', '8c'), ('I', '4a')), 1) for r in (
        'CuI_cstar', 'CuI_second', 'CuI_released', 'E4_CuI', 'NEB_CuI_initial', 'NEB_CuI_final')},
    **{r: ((('Zr', '8c'),), 3) for r in (
        'Zr8c_cstar', 'Zr8c_second', 'Zr8c_released', 'E4_Zr8c')},
    **{r: ((('Zr', '4b'),), 4) for r in (
        'Zr4b_cstar', 'Zr4b_second', 'Zr4b_released', 'E4_Zr4b')},
}
G0_NEB_ZR_ALLOWED_SPECS = frozenset({
    ((('Zr', '8c'),), 3),
    ((('Zr', '4b'),), 4),
})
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
REQUIRED_OPEN_DECISION_IDS = tuple(d[0] for d in OPEN_DECISIONS)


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
    if isinstance(x, Decimal):
        return x.is_finite()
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


def _to_dec(x):
    if isinstance(x, Decimal):
        if not x.is_finite():
            raise TypedError(f'유한한 십진수가 아니다: {x!r}')
        return x
    if not _num(x):
        raise TypedError(f'유한한 숫자가 아니다: {x!r}')
    try:
        return Decimal(str(x))
    except InvalidOperation as e:
        raise TypedError(f'십진수 변환 실패: {x!r}') from e


def _dec_sub(a, b):
    da, db = _to_dec(a), _to_dec(b)
    if db == 0:
        return da
    if da == 0:
        return db.copy_negate()
    ta, tb = da.as_tuple(), db.as_tuple()
    exp_span = abs(ta.exponent - tb.exponent)
    if exp_span > 1000:
        raise TypedError(f'십진수 지수 범위 초과: {da!r}, {db!r}')
    need_prec = max(28, len(ta.digits) + len(tb.digits) + exp_span + 8)
    with localcontext() as ctx:
        ctx.prec = need_prec
        return da - db


def _dec_cmp(a, b):
    da, db = _to_dec(a), _to_dec(b)
    return -1 if da < db else (1 if da > db else 0)


def _g0_3_tested(delta_val):
    return abs(_to_dec(delta_val)) >= _to_dec(THRESH['G0_3_sign_min'][0])


def _g1_zr_near(delta_val):
    return not _g0_3_tested(delta_val)


def sub(a, b):
    """a − b (같은 단위만). 하나라도 undefined/failed 면 그 상태 · flagged 면 표지를 합친다."""
    check(a), check(b), _same_unit(a, b)
    bad = [x for x in (a, b) if x['status'] in ('undefined', 'failed')]
    if bad:
        st = 'failed' if any(x['status'] == 'failed' for x in bad) else 'undefined'
        why = ' · '.join(x['reason'] for x in bad)
        return (failed if st == 'failed' else undefined)(f'입력이 값이 아니다: {why}', a.get('unit'))
    fl = sorted(set(a.get('flags', [])) | set(b.get('flags', [])))
    v = float(_dec_sub(a['value'], b['value']))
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


def _no_duplicate_keys(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f'JSON 중복 키 거부: {k!r}')
        out[k] = v
    return out


def _decision_record(root=ROOT, did=DECISION_ID):
    try:
        with open(os.path.join(root, DECISIONS_PATH), encoding='utf-8') as fh:
            d = json.load(fh, object_pairs_hook=_no_duplicate_keys)
    except (OSError, ValueError):
        return None
    for x in d.get('decisions', []):
        if x.get('id') == did:
            return x
    return None


def decision_state(root=ROOT, did=DECISION_ID):
    rec = _decision_record(root, did)
    if rec is None:
        return None
    st, ds = rec.get('status'), rec.get('decision_state')
    if st is not None and ds is not None:
        return st if st == ds else f'{st}/{ds}'
    return st or ds


def decision_is_active(root=ROOT, did=DECISION_ID):
    rec = _decision_record(root, did)
    if rec is None:
        return False
    return rec.get('status') == 'active' and rec.get('decision_state') == 'active'


def ratified_open_decisions(root=ROOT, did=AMEND1_DECISION_ID):
    rec = _decision_record(root, did)
    if rec is None:
        return None
    table = None
    for k, v in rec.items():
        if (k.startswith('비준_선택') or k == 'ratified_choices') and isinstance(v, dict):
            table = v
            break
    if not isinstance(table, dict):
        return None
    out = {}
    for key, val in table.items():
        if isinstance(val, dict) and 'choice' in val:
            out[key] = val['choice']
        elif isinstance(val, str):
            out[key] = val
    return out


def verify_owner_decision(rec, expected_choice=None, root=ROOT, *, expected_gate=None, candidate=None, required_items=None):
    """사용자 결정 기록 검증 — 단순 문자열 거부 · decisions.json 의 active + 현 트랙/카드 범위 +
    결과 확인(results_seen is True) + 원장 승인 문(gate)/행동(choice)/후보/항목과 결속한다."""
    if not isinstance(rec, dict):
        return False, '단순 문자열이 아니라 decision_id 를 담은 사용자 결정 기록 dict 가 필요하다'
    did = rec.get('decision_id')
    if not isinstance(did, str) or not did.strip():
        return False, '사용자 결정 기록에 decision_id 가 없다'
    if expected_choice is not None and rec.get('choice') != expected_choice:
        return False, f"사용자 결정 선택 {rec.get('choice')!r} ≠ 기대 {expected_choice!r}"
    if expected_gate is not None and rec.get('gate') is not None and rec.get('gate') != expected_gate:
        return False, f"사용자 결정 문 {rec.get('gate')!r} ≠ 기대 {expected_gate!r}"
    drec = _decision_record(root, did)
    if drec is None or not (drec.get('status') == 'active' and drec.get('decision_state') == 'active'):
        return False, f'결정 원장에서 {did} 가 active 가 아니다'
    if drec.get('scope') != DECISION_SCOPE:
        return False, f"결정 {did} 범위 {drec.get('scope')!r} ≠ 현 트랙 {DECISION_SCOPE!r}"
    if drec.get('card') is not None and drec.get('card') != CARD_PATH:
        return False, f"결정 {did} 카드 {drec.get('card')!r} ≠ 현 카드 {CARD_PATH!r}"
    if did in REQUIRED_DECISION_IDS or drec.get('results_seen') is not True:
        return False, f"결정 {did} 는 결과 확인(results_seen=True) 완료 결정이 아니다 ({drec.get('results_seen')!r})"
    auth = drec.get('gate_action') if isinstance(drec.get('gate_action'), dict) else drec.get('owner_decision')
    if not isinstance(auth, dict):
        auth = {}
    ledger_gate = auth.get('gate', drec.get('gate'))
    ledger_choice = auth.get('choice', auth.get('action', drec.get('choice', drec.get('action'))))
    if expected_gate is not None and ledger_gate != expected_gate:
        return False, f'결정 {did} 원장 승인 문 ({ledger_gate!r}) ≠ 기대 ({expected_gate!r})'
    if expected_choice is not None and ledger_choice != expected_choice:
        return False, f'결정 {did} 원장 승인 행동 ({ledger_choice!r}) ≠ 기대 ({expected_choice!r})'
    if candidate is not None:
        cands = auth.get('candidates', drec.get('candidates'))
        all_cands = (expected_gate == 'G4' and auth.get('all_candidates') is True
                     and cands is None and rec.get('candidate') is None)
        if not all_cands:
            if not isinstance(cands, (list, tuple)) or candidate not in cands:
                return False, f'결정 {did} 원장에 후보 {candidate!r} 명시 면제가 없다 ({cands!r})'
            if rec.get('candidate') is not None and rec.get('candidate') != candidate:
                return False, f"사용자 결정 후보 {rec.get('candidate')!r} ≠ 대상 {candidate!r}"
    if required_items is not None:
        items = auth.get('items', auth.get('quantities', drec.get('items')))
        req_set = {str(x) for x in required_items}
        if items is not None:
            if not isinstance(items, (list, tuple)) or not req_set.issubset({str(x) for x in items}):
                return False, f'결정 {did} 원장 승인 항목 ({items!r}) 이 필요 항목 ({sorted(req_set)}) 을 덮지 않는다'
        rec_items = rec.get('items')
        if rec_items is not None:
            if not isinstance(rec_items, (list, tuple)) or not req_set.issubset({str(x) for x in rec_items}):
                return False, f'사용자 결정 기록 항목 ({rec_items!r}) 이 필요 항목 ({sorted(req_set)}) 을 덮지 않는다'
    return True, did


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
                 'uma': {'prim_cell_A': None, 'a_conv_A': None, **copy.deepcopy(UMA_RELAX)}},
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
        'uma_neb': copy.deepcopy(UMA_NEB), 'uma_relax': copy.deepcopy(UMA_RELAX), 'qe': copy.deepcopy(QE),
        'open_decisions': [{'id': d[0], 'topic': d[1], 'card_quote': d[2], 'options': copy.deepcopy(d[3]), 'recommendation': d[4],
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
ALLOWED_SET_FIELDS = frozenset(REQUIRED_FIELDS) | {'mp_snapshot.legacy_ids'}
_FIXED_PLAN_CACHE = None


def _canonical_fixed_plan():
    """정본 매니페스트의 고정 계획 (30칸·결정 선택값·생성일 제외) — 봉인·재검증 대조 기준."""
    global _FIXED_PLAN_CACHE
    if _FIXED_PLAN_CACHE is None:
        rows, total = roster_counts()
        a_dft = (4 * O.V_PRIM_DFT) ** (1 / 3)
        _FIXED_PLAN_CACHE = {
            'top_keys': {
                'schema', 'created', 'card', 'software', 'pseudopotentials', 'mp_snapshot',
                'host', 'uma_li2s_B0', 'enumeration', 'g0_selection', 'thresholds', 'g2',
                'ranking_rule', 'uma_neb', 'uma_relax', 'qe', 'open_decisions',
            },
            'schema': 'li2s_cathode_doping_manifest/v1',
            'card_fixed': {'path': CARD_PATH, 'decision': DECISION_ID},
            'uma_checkpoint_fixed': {'name': 'uma-s-1p1', 'task': 'omat'},
            'pp_library': 'GBRV v1.4',
            'mp_fixed': {
                'chemsys': chemsys_list(),
                'rule': '부분계 전부 · 화학식마다 E_hull ≤ 0.10 전부 + 실험 관측 최저 (dissolution_energy.py shell-fetch)',
                'id_note': '옮기는 중인 id 는 둘 다 — 응답은 지금 id 만 준다 (옛 id 는 따로 물어 legacy_ids 에)',
            },
            'host_dft': {
                'source': 'db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153/01_vcrelax.out',
                'V_prim_A3': O.V_PRIM_DFT,
                'a_conv_A': a_dft,
            },
            'host_uma_fixed': copy.deepcopy(UMA_RELAX),
            'b0_fixed': {'n_points': 7, 'eos': 'birchmurnaghan'},
            'enumeration': {
                'cell': '프리미티브 fcc 3×3×3 (Li₅₄S₂₇ · 81 원자) · G4 탐침 4×4×4',
                'orbit_id': "'<묶음>|n<n>|X<4a>|V<8c>' — 자리 고정 대칭군 안 (정렬 X, 정렬 V) 사전순 최소 (li2s_orbits.py)",
                'n_cap': O.N_CAP,
                'grammar': '공공을 도펀트 첫 · 둘째 껍질에만 (8c 18 · 4b 32) — 전체 궤도 > N_cap 일 때',
                'roster': rows,
                'stage1_total': total,
                'evidence': O.EVIDENCE_DIR,
            },
            'g0_selection': {
                'rule': "기준마다 {C* · UMA 둘째 · 풀어낸 상태} — Cu/I 3 · Zr8c 3 · Zr4b 3 · Se_S 1 · 무도핑 1 = DFT 단일점 11 "
                        "(UMA 이완 구조 · 상한 20) · 역방향 = E4 이온 이완 4 + DFT NEB 끝점 4 (카드 §4 G0)",
                'n_forward': 11, 'cap': 20, 'n_reverse': 8,
            },
            'g2': {'x_ref': G2_XREF, 'T_ref_K': G2_TREF, 'literal_eV_cluster': G2_LITERAL,
                   'formula_eV_cluster': G2_FORMULA, 'which': 'D09'},
            'ranking_rule': {
                'targets': 'k_V ≥ 1 · G2 층 1 · 2', 'state': '8c · 4b 중 E1_corr 낮은 쪽 · 차 < 0.10 → 자리 미정',
                'key': 'E_eff = max(E3_탈출_최소, −E2 + E3_먼_KRA) · 작을수록 위 · 첫 껍질 공공 없으면 탈출 항 빠짐',
                'ties': '|ΔE_eff| < 0.05 → k_V 큰 쪽 → E1_corr 낮은 쪽 → 원소 기호 (묶기 = D14)',
                'hold': list(HOLD_FLAGS) + ['status ≠ ok'], 'K': K_STAGE2,
                'references': "'기준' 표지 · 자리 안 차지", 'isoelectronic': '따로 표 · 순위 밖',
            },
            'uma_neb': copy.deepcopy(UMA_NEB),
            'uma_relax': copy.deepcopy(UMA_RELAX),
            'qe': copy.deepcopy(QE),
            'open_decisions_meta': {
                d[0]: {'id': d[0], 'topic': d[1], 'card_quote': d[2], 'options': copy.deepcopy(d[3]), 'recommendation': d[4]}
                for d in OPEN_DECISIONS
            },
        }
    return copy.deepcopy(_FIXED_PLAN_CACHE)


def _get(m, path):
    cur = m
    for k in path.split('.'):
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


def _empty(v):
    return v is None or (isinstance(v, (str, list, dict, tuple)) and len(v) == 0)


def _nonblank_str(v):
    return isinstance(v, str) and bool(v.strip())


def _is_sha256_hex(v):
    return isinstance(v, str) and bool(re.fullmatch(r'[0-9a-fA-F]{64}', v))


def _mp_doc_record(d):
    if not isinstance(d, dict):
        return None
    out = {
        'material_id': d.get('material_id'),
        'formula_pretty': d.get('formula_pretty'),
        'energy_above_hull': d.get('energy_above_hull'),
        'theoretical': d.get('theoretical'),
        'deprecated': d.get('deprecated', False),
    }
    if d.get('nsites') is not None:
        out['nsites'] = d.get('nsites')
    return out


def _mp_strict_formula_counts(formula_pretty):
    """FZ P0-1 (12-16 개정): 엄격한 양의 정수 화학식만 허용한다 — 소수 · 0 · 선행 0 · 지수 · 앞뒤 공백 · 빈 괄호 · 짝 안 맞는 괄호는 None.
    괄호 배수는 이 파서가 직접 센다 (MP formula_pretty 가 실제로 준다 — 12-16 gabia 스냅숏 6 개: Li(TaS2)2 · Li(TiS2)2 ·
    Li(ZrS2)2 · Li7(Cu6S5)2 · Li5(NbS2)7 · Li7(SbS)2). ⚠ 공용 dissolution_energy.formula_counts 는 괄호를 못 읽는다
    (Li(TaS2)2 → Li1 Ta1 S2) — MP 화학식은 그 함수로 세지 않고 이 함수로만 센다 (옛 판은 그 함수와 같은 답만 받아서
    괄호 배수를 다 거부했고, 실제 스냅숏이 mp-fill 에서 막혔다)."""
    if not _nonblank_str(formula_pretty):
        return None
    s = formula_pretty.strip()
    if formula_pretty != s:
        return None
    stack = [{}]
    has_elem = [False]
    pos = 0
    n_s = len(s)
    while pos < n_s:
        ch = s[pos]
        if ch == '(':
            stack.append({})
            has_elem.append(False)
            pos += 1
            continue
        if ch == ')':
            if len(stack) == 1 or not has_elem[-1]:
                return None
            pos += 1
            m_mul = re.match(r'[1-9]\d*', s[pos:])
            if m_mul:
                mul = int(m_mul.group(0))
                pos += len(m_mul.group(0))
            else:
                if pos < n_s and s[pos].isdigit():
                    return None
                mul = 1
            grp = stack.pop()
            has_elem.pop()
            for el, cnt in grp.items():
                stack[-1][el] = stack[-1].get(el, 0) + cnt * mul
            has_elem[-1] = True
            continue
        m_el = re.match(r'([A-Z][a-z]?)', s[pos:])
        if not m_el:
            return None
        el = m_el.group(1)
        pos += len(el)
        m_cnt = re.match(r'[1-9]\d*', s[pos:])
        if m_cnt:
            cnt = int(m_cnt.group(0))
            pos += len(m_cnt.group(0))
        else:
            if pos < n_s and s[pos].isdigit():
                return None
            cnt = 1
        stack[-1][el] = stack[-1].get(el, 0) + cnt
        has_elem[-1] = True
    if len(stack) != 1 or not stack[0]:
        return None
    counts = stack[0]
    if any(not isinstance(v, int) or v <= 0 for v in counts.values()):
        return None
    return counts


def _mp_doc_elements(formula_pretty):
    counts = _mp_strict_formula_counts(formula_pretty)
    if not counts:
        return None
    return set(counts.keys())


def _mp_norm_doc_map(docs):
    if not isinstance(docs, list):
        return None
    out = {}
    for d in docs:
        if not isinstance(d, dict):
            return None
        mid = d.get('material_id')
        if not _nonblank_str(mid) or mid in out:
            return None
        eh = d.get('energy_above_hull')
        if eh is not None and not _num(eh):
            return None
        th = d.get('theoretical')
        if th is not None and not isinstance(th, bool):
            return None
        dep = d.get('deprecated', False)
        if dep is not None and not isinstance(dep, bool):
            return None
        ns = d.get('nsites')
        if ns is not None and (isinstance(ns, bool) or not isinstance(ns, int) or ns <= 0):
            return None
        eh_norm = None if eh is None else str(_to_dec(eh).normalize())
        out[mid] = {
            'material_id': mid,
            'formula_pretty': d.get('formula_pretty'),
            'energy_above_hull': eh_norm,
            'theoretical': th,
            'deprecated': bool(dep),
            'nsites': ns,
        }
    return out


def _chemsys_target_compositions():
    """봉인 명단(ROSTER + REFERENCES) 각 원소 계의 3×3×3 도핑 셀 목표 원자 조성 목록."""
    out = {}
    for elem, _, states in ROSTER + REFERENCES:
        for site, k_v in states:
            if site == '8c+4a':
                tgt = {'Li': 54 - 1 - int(k_v), 'S': 26, 'Cu': 1, 'I': 1}
            elif site == '8c':
                tgt = {'Li': 54 - 1 - int(k_v), 'S': 27, elem: 1}
            elif site == '4b':
                tgt = {'Li': 54 - int(k_v), 'S': 27, elem: 1}
            elif site == '4a':
                tgt = {'Li': 54 - int(k_v), 'S': 26, elem: 1}
            else:
                continue
            cs = '-'.join(sorted(tgt))
            lst = out.setdefault(cs, [])
            if tgt not in lst:
                lst.append(tgt)
    return out


def _mp_can_balance_target(target, sel_docs):
    """선택된 후보상(sel_docs)의 비음 선형결합(α≥0)으로 target 원자 조성을 닫을 수 있는지 검증한다."""
    import dissolution_energy as DE
    els = sorted(e for e, n in target.items() if n > 0)
    present = set()
    elemental = set()
    rays = {}
    for d in sel_docs:
        fp = d.get('formula_pretty')
        cnts = _mp_strict_formula_counts(fp)
        if not cnts:
            return False, f'양의 정수 화학식이 아닌 선택 상: {fp!r}'
        if any(e not in target for e in cnts):
            continue
        present.update(cnts.keys())
        if len(cnts) == 1:
            elemental.update(cnts.keys())
        tot = float(sum(cnts.values()))
        vec = tuple(float(cnts.get(e, 0)) for e in els)
        ray_key = tuple(round(v / tot, 10) for v in vec)
        if ray_key not in rays:
            rays[ray_key] = vec
    missing_els = [e for e in els if e not in present]
    if missing_els:
        return False, f'원소 {missing_els} 포함 선택 상 없음'
    if set(els).issubset(elemental):
        return True, None
    if not rays:
        return False, '유효한 선택 상 화학식 없음'
    A = np.array(list(rays.values()), float).T
    b = np.array([float(target[e]) for e in els], float)
    r = int(np.linalg.matrix_rank(A))
    if int(np.linalg.matrix_rank(np.column_stack([A, b]))) > r:
        return False, f'대상 조성 {target} 원자 수지 불가 (행렬 계수 부족)'
    from scipy.optimize import linprog
    res = linprog(np.zeros(A.shape[1], float), A_eq=A, b_eq=b, bounds=(0.0, None), method='highs')
    if not res.success or res.x is None:
        return False, f'대상 조성 {target} 비음(α≥0) 원자 수지 불가'
    x = np.maximum(np.asarray(res.x, float), 0.0)
    if float(np.max(np.abs(A @ x - b))) > 1e-6:
        return False, f'대상 조성 {target} 원자 수지 잔차 초과'
    return True, None


def _check_mp_cross_system_and_feasibility(valid_entries, cs_req, *, prefix=''):
    """FW P0-1: (1) 모든 계에 걸친 공통 부분계(각 문서 실제 원소 집합 기준)의 material_id 집합과
    선택 관련 필드(formula_pretty · energy_above_hull · theoretical · deprecated · nsites) 완전 일치,
    (2) 동일 material_id 의 계 간 필드 일치, (3) 각 계 선택 후보상의 대상 조성 원자 수지(α≥0) 가능성 검증."""
    import dissolution_energy as DE
    errs = []
    targets_map = _chemsys_target_compositions()
    by_sub = {}
    sub_to_systems = {}
    global_by_id = {}
    for cs in cs_req:
        if cs not in valid_entries:
            continue
        rec = valid_entries[cs]
        docs = rec['docs']
        sel_ids = set(rec['selected'])
        doc_map = _mp_norm_doc_map(docs)
        if doc_map is None:
            continue
        sub_buckets = {}
        for mid, nd in doc_map.items():
            els_d = _mp_doc_elements(nd['formula_pretty'])
            if not els_d:
                continue
            sub_k = '-'.join(sorted(els_d))
            sub_buckets.setdefault(sub_k, {})[mid] = nd
            if mid in global_by_id:
                prev_cs, prev_nd = global_by_id[mid]
                if nd != prev_nd:
                    errs.append(f'{prefix}MP 동일 material_id {mid} 선택 필드 계 간 불일치 ({prev_cs} ≠ {cs})')
            else:
                global_by_id[mid] = (cs, nd)
        by_sub[cs] = sub_buckets
        for sub_k in DE.chemsys_subsystems(cs.split('-')):
            sub_to_systems.setdefault(sub_k, []).append(cs)
        sel_docs = [doc_map[mid] for mid in sorted(sel_ids) if mid in doc_map]
        targets = targets_map.get(cs) or [{el: 1 for el in cs.split('-')}]
        for tgt in targets:
            ok_bal, why_bal = _mp_can_balance_target(tgt, sel_docs)
            if not ok_bal:
                errs.append(f'{prefix}MP 계 {cs} 선택 후보상으로 대상 조성 원자 수지 불가: {why_bal}')
                break
    for sub_k in sorted(sub_to_systems):
        sys_list = sub_to_systems[sub_k]
        if len(sys_list) < 2:
            continue
        ref_cs = sys_list[0]
        ref_docs = by_sub[ref_cs].get(sub_k, {})
        for other_cs in sys_list[1:]:
            other_docs = by_sub[other_cs].get(sub_k, {})
            if set(other_docs) != set(ref_docs):
                miss_id = sorted(set(ref_docs) - set(other_docs))
                extra_id = sorted(set(other_docs) - set(ref_docs))
                errs.append(
                    f'{prefix}MP 공통 부분계 {sub_k} 후보 ID 집합 불일치 '
                    f'({ref_cs} vs {other_cs}: 누락 {miss_id} · 추가 {extra_id})'
                )
    return errs


def _check_mp_raw_selected_payload(c, r_docs, r_sel, window=0.10, *, require_xyz=False):
    """FW P2 + GC P2: 원본 shell_manifest 의 selected 핵심 필드(formula_pretty·theoretical·energy_above_hull·xyz_file) 필수화 및 docs 정본 교차 대조."""
    import dissolution_energy as DE
    doc_by_id = {d['material_id']: d for d in r_docs if isinstance(d, dict) and _nonblank_str(d.get('material_id'))}
    re_sel_by_id = {d['material_id']: d for d in DE.select_shell([_mp_doc_record(d) for d in r_docs], window)}
    for sd in r_sel:
        mid = sd.get('material_id')
        cd = doc_by_id.get(mid)
        if cd is None:
            continue
        for req_k in ('formula_pretty', 'theoretical', 'energy_above_hull'):
            if req_k not in sd:
                return f'MP 원본 shell 계 {c}.selected[{mid}] 필수 필드 {req_k} 누락'
        if require_xyz and 'xyz_file' not in sd:
            return f'MP 원본 shell 계 {c}.selected[{mid}] 필수 필드 xyz_file 누락'
        for fk in ('formula_pretty', 'theoretical', 'nsites', 'spacegroup'):
            if fk in sd and sd[fk] != cd.get(fk):
                return f'MP 원본 shell 계 {c}.selected[{mid}] 필드 {fk} ({sd[fk]!r}) ≠ docs 정본 ({cd.get(fk)!r})'
            if fk in sd and type(sd[fk]) is not type(cd.get(fk)):
                return f'MP 원본 shell 계 {c}.selected[{mid}] 필드 {fk} 타입({type(sd[fk]).__name__}) ≠ docs 정본 타입({type(cd.get(fk)).__name__})'
        if 'deprecated' in sd:
            s_dep, c_dep = sd['deprecated'], cd.get('deprecated', False)
            if not isinstance(s_dep, bool) or not isinstance(c_dep, bool) or s_dep is not c_dep:
                return f"MP 원본 shell 계 {c}.selected[{mid}] 필드 deprecated ({s_dep!r}) ≠ docs 정본 ({c_dep!r})"
        if 'xyz_file' in sd:
            s_xyz = sd['xyz_file']
            exp_xyz = f"{cd.get('formula_pretty')}__{mid}.extxyz"
            if not _nonblank_str(s_xyz) or os.path.basename(s_xyz.replace('\\', '/')) != exp_xyz:
                return f'MP 원본 shell 계 {c}.selected[{mid}] 필드 xyz_file ({s_xyz!r}) ≠ 기대 파일명 ({exp_xyz!r})'
        if 'energy_above_hull' in sd:
            s_eh, c_eh = sd['energy_above_hull'], cd.get('energy_above_hull')
            if (s_eh is None) != (c_eh is None):
                return f'MP 원본 shell 계 {c}.selected[{mid}] 필드 energy_above_hull ({s_eh!r}) ≠ docs 정본 ({c_eh!r})'
            if s_eh is not None:
                if not _num(s_eh) or not _num(c_eh) or _to_dec(s_eh) != _to_dec(c_eh):
                    return f'MP 원본 shell 계 {c}.selected[{mid}] 필드 energy_above_hull ({s_eh!r}) ≠ docs 정본 ({c_eh!r})'
        if 'reason' in sd and mid in re_sel_by_id and sd['reason'] != re_sel_by_id[mid].get('reason'):
            return f"MP 원본 shell 계 {c}.selected[{mid}] 필드 reason ({sd['reason']!r}) ≠ 재계산 ({re_sel_by_id[mid].get('reason')!r})"
    return None


def _mp_snapshot_binding_digest(query_date, db_version, shell_sha, entries):
    if not isinstance(entries, dict):
        return None
    norm_entries = {}
    for cs in sorted(entries):
        ent = entries[cs]
        if not isinstance(ent, dict):
            return None
        docs_map = _mp_norm_doc_map(ent.get('docs'))
        if docs_map is None:
            return None
        norm_entries[cs] = {
            'all': sorted(ent.get('all') or []),
            'selected': sorted(ent.get('selected') or []),
            'docs': [docs_map[k] for k in sorted(docs_map)],
            'subsystems': sorted(ent['subsystems']) if isinstance(ent.get('subsystems'), list) else ent.get('subsystems'),
            'n_docs': ent.get('n_docs'),
        }
    payload = {
        'query_date': query_date,
        'db_version': db_version,
        'manifest_shell_sha256': str(shell_sha).lower() if isinstance(shell_sha, str) else shell_sha,
        'entries': norm_entries,
    }
    return hashlib.sha256(_canon_json(payload)).hexdigest()


def _check_mp_docs_selection(c, all_ids, sel_ids, docs, window=0.10, *, subsystems=None, n_docs=None):
    import dissolution_energy as DE
    if len(all_ids) != len(set(all_ids)):
        return f'MP 스냅숏 계 {c}.all 에 중복 ID 가 있다'
    if len(sel_ids) != len(set(sel_ids)):
        return f'MP 스냅숏 계 {c}.selected 에 중복 ID 가 있다'
    if not isinstance(docs, list) or not docs:
        return f'MP 스냅숏 계 {c}.docs (원본 후보 문서 목록) 가 없어 select_shell({window:.2f}) 재검증을 못 한다'
    if subsystems is not None:
        exp_subs = DE.chemsys_subsystems(c.split('-'))
        if (not isinstance(subsystems, list) or not all(_nonblank_str(s) for s in subsystems)
                or len(subsystems) != len(set(subsystems)) or set(subsystems) != set(exp_subs)):
            return f'MP 스냅숏 계 {c}.subsystems ({subsystems!r}) ≠ 기대 부분계 ({exp_subs})'
    if n_docs is not None:
        if isinstance(n_docs, bool) or not isinstance(n_docs, int) or n_docs != len(docs):
            return f'MP 스냅숏 계 {c}.n_docs ({n_docs!r}) ≠ docs 개수 ({len(docs)})'
    allowed_els = set(c.split('-'))
    clean_docs = []
    seen_doc_ids = set()
    for d in docs:
        if not isinstance(d, dict):
            return f'MP 스냅숏 계 {c}.docs 항목이 dict 가 아니다'
        mid = d.get('material_id')
        fp = d.get('formula_pretty')
        eh = d.get('energy_above_hull')
        th = d.get('theoretical')
        dep = d.get('deprecated', False)
        if not _nonblank_str(mid):
            return f'MP 스냅숏 계 {c}.docs material_id 누락/형식 오류'
        if mid in seen_doc_ids:
            return f'MP 스냅숏 계 {c}.docs 중복 material_id: {mid}'
        seen_doc_ids.add(mid)
        if not _nonblank_str(fp):
            return f'MP 스냅숏 계 {c}.docs[{mid}] formula_pretty 누락/형식 오류'
        doc_els = _mp_doc_elements(fp)
        if not doc_els or not doc_els.issubset(allowed_els):
            if not doc_els:
                return f'MP 스냅숏 계 {c}.docs[{mid}] 화학식 {fp!r} 가 공용 파서 호환 양의 정수 화학식이 아니다'
            return f'MP 스냅숏 계 {c}.docs[{mid}] 화학식 {fp!r} 원소({sorted(doc_els or ())})가 계 원소({sorted(allowed_els)}) 밖이다'
        if eh is not None and not _num(eh):
            return f'MP 스냅숏 계 {c}.docs[{mid}] energy_above_hull 비유한 값: {eh!r}'
        if th is not None and not isinstance(th, bool):
            return f'MP 스냅숏 계 {c}.docs[{mid}] theoretical bool 오류: {th!r}'
        if dep is not None and not isinstance(dep, bool):
            return f'MP 스냅숏 계 {c}.docs[{mid}] deprecated bool 오류: {dep!r}'
        ns = d.get('nsites')
        if ns is not None and (isinstance(ns, bool) or not isinstance(ns, int) or ns <= 0):
            return f'MP 스냅숏 계 {c}.docs[{mid}] nsites 양의 정수 오류: {ns!r}'
        clean_rec = {
            'material_id': mid, 'formula_pretty': fp, 'energy_above_hull': eh,
            'theoretical': th, 'deprecated': bool(dep),
        }
        if ns is not None:
            clean_rec['nsites'] = ns
        clean_docs.append(clean_rec)
    if seen_doc_ids != set(all_ids):
        return f'MP 스냅숏 계 {c}.docs ID 집합 ≠ all ID 집합'
    exp_sel = [d['material_id'] for d in DE.select_shell(clean_docs, window)]
    if set(sel_ids) != set(exp_sel):
        omitted = sorted(set(exp_sel) - set(sel_ids))
        extra = sorted(set(sel_ids) - set(exp_sel))
        return f'MP 스냅숏 계 {c}.selected ≠ select_shell(docs, {window:.2f}) 재계산 (누락 {omitted} · 추가 {extra})'
    return None


def manifest_missing(m, root=ROOT, shell_manifest=None, pseudo_dir=None, *, require_sources=False):
    """봉인을 막는 것 전부: 빈 기계 칸 · D01–D16 전 키/비준값 일치 · 활성 결정 2건 · 실행 문턱 THRESH 일치 ·
    6종 동일 GBRV PP 이름/해시 · MP select_shell(docs, 0.10) 재계산 일치 · 카드 파일 바뀜 · B₀ 부피 일정/순서 불일치."""
    miss = [f'빈 칸 {p}' for p in REQUIRED_FIELDS if _empty(_get(m, p))]
    od = m.get('open_decisions')
    if not isinstance(od, list):
        miss.append('open_decisions 가 목록이 아니다')
        od = []
    seen_dids, dup_dids, chosen_map = set(), [], {}
    for d in od:
        if not isinstance(d, dict) or not d.get('id'):
            miss.append(f'open_decisions 항목 형식 오류: {d!r}')
            continue
        did = d['id']
        if did in seen_dids:
            dup_dids.append(did)
        seen_dids.add(did)
        chosen_map[did] = d.get('chosen')
        try:
            need({did: d.get('chosen')}, did)
        except OpenDecision:
            miss.append(f"결정 {did} ({d.get('topic', '')}) 안 고름")
    if dup_dids:
        miss.append(f'결정 키 중복: {sorted(set(dup_dids))}')
    missing_dids = [k for k in REQUIRED_OPEN_DECISION_IDS if k not in seen_dids]
    if missing_dids:
        miss.append(f'결정 키 누락 (D01–D16 필수): {missing_dids}')
    extra_dids = sorted(seen_dids - set(REQUIRED_OPEN_DECISION_IDS))
    if extra_dids:
        miss.append(f'알 수 없는 결정 키: {extra_dids}')
    mt = m.get('thresholds')
    if not isinstance(mt, dict):
        miss.append('thresholds 가 dict 가 아니다')
    else:
        missing_t = sorted(set(THRESH) - set(mt))
        extra_t = sorted(set(mt) - set(THRESH))
        if missing_t:
            miss.append(f'문턱 키 누락: {missing_t}')
        if extra_t:
            miss.append(f'알 수 없는 문턱 키: {extra_t}')
        for k, (ev, eu) in THRESH.items():
            if k not in mt:
                continue
            entry = mt[k]
            if (not isinstance(entry, dict) or not _num(entry.get('value'))
                    or abs(float(entry['value']) - float(ev)) > 1e-12 or entry.get('unit') != eu):
                miss.append(f'문턱 {k} ({entry}) ≠ 실행 상수 ({ev} {eu})')
    g0s = m.get('g0_selection') or {}
    if g0s.get('n_forward') != len(G0_FORWARD_ROLES) or g0s.get('n_reverse') != len(G0_REVERSE_ROLES):
        miss.append(f"g0_selection ({g0s.get('n_forward')}/{g0s.get('n_reverse')}) ≠ 비준 ({len(G0_FORWARD_ROLES)}/{len(G0_REVERSE_ROLES)})")
    # FK P1-5: 비-30칸 고정 계획 정본 대조 (명단·QE 격자/폭·NEB/이완·G2·순위 규칙·PP 기대해시·호스트 DFT·결정 원문)
    canon = _canonical_fixed_plan()
    if set(m.keys()) - {'seal'} != canon['top_keys']:
        miss.append(f"매니페스트 최상위 키 불일치: {sorted(set(m.keys()) - {'seal'})}")
    if m.get('schema') != canon['schema']:
        miss.append(f"schema ({m.get('schema')!r}) ≠ 정본 ({canon['schema']!r})")
    for ck, cv in canon['card_fixed'].items():
        if _get(m, f'card.{ck}') != cv:
            miss.append(f"card.{ck} ({_get(m, f'card.{ck}')!r}) ≠ 정본 ({cv!r})")
    for sk, sv in canon['uma_checkpoint_fixed'].items():
        if _get(m, f'software.uma_checkpoint.{sk}') != sv:
            miss.append(f"software.uma_checkpoint.{sk} ≠ 정본 ({sv!r})")
    if _get(m, 'pseudopotentials.library') != canon['pp_library']:
        miss.append(f"pseudopotentials.library ≠ 정본 ({canon['pp_library']!r})")
    pp_files = _get(m, 'pseudopotentials.files')
    if not isinstance(pp_files, dict) or set(pp_files.keys()) != set(STAGE0_PP_ELEMENTS):
        miss.append(f'pseudopotentials.files 원소 집합 ≠ 정본 {list(STAGE0_PP_ELEMENTS)}')
    else:
        for e in PP_EXPECTED:
            info = pp_files.get(e) or {}
            if info.get('expected_file') != PP_EXPECTED[e][0] or info.get('expected_sha256') != PP_EXPECTED[e][1]:
                miss.append(f'PP {e} 정본 기대 파일/해시 불일치')
    for mk, mv in canon['mp_fixed'].items():
        if _get(m, f'mp_snapshot.{mk}') != mv:
            miss.append(f'mp_snapshot.{mk} ≠ 정본')
    if _get(m, 'host.dft') != canon['host_dft']:
        miss.append('host.dft ≠ 정본')
    for hk, hv in canon['host_uma_fixed'].items():
        if _get(m, f'host.uma.{hk}') != hv:
            miss.append(f'host.uma.{hk} ≠ 정본 ({hv!r})')
    for bk, bv in canon['b0_fixed'].items():
        if _get(m, f'uma_li2s_B0.{bk}') != bv:
            miss.append(f'uma_li2s_B0.{bk} ≠ 정본 ({bv!r})')
    for sec in ('enumeration', 'g0_selection', 'g2', 'ranking_rule', 'uma_neb', 'uma_relax', 'qe'):
        if m.get(sec) != canon[sec]:
            miss.append(f'고정 계획 {sec} 이 정본과 다르다')
    for d in od:
        if isinstance(d, dict) and d.get('id') in canon['open_decisions_meta']:
            exp_dm = canon['open_decisions_meta'][d['id']]
            if any(d.get(k) != v for k, v in exp_dm.items()):
                miss.append(f"open_decisions[{d['id']}] 고정 원문/선택지가 정본과 다르다")
    for sp in ('software.fairchem', 'software.uma_checkpoint.file', 'software.qe', 'software.ase', 'software.pymatgen',
               'mp_snapshot.query_date', 'mp_snapshot.db_version', 'mp_snapshot.id_migration_note'):
        sv_ = _get(m, sp)
        if not _empty(sv_) and not _nonblank_str(sv_):
            miss.append(f'{sp} 은 비어 있지 않은 문자열이어야 한다 ({sv_!r})')
    for hp in ('software.uma_checkpoint.sha256', 'mp_snapshot.manifest_shell_sha256'):
        hv_ = _get(m, hp)
        if not _empty(hv_) and not _is_sha256_hex(hv_):
            miss.append(f'{hp} 은 64자리 16진 SHA-256 이어야 한다 ({hv_!r})')
    import build_neb_inputs as BN
    pp_seen_files, pp_seen_shas = {}, {}
    for e, info in (_get(m, 'pseudopotentials.files') or {}).items():
        if not isinstance(info, dict):
            miss.append(f'PP {e} 항목이 dict 가 아니다')
            continue
        pfn, psha = info.get('file'), info.get('sha256')
        base_pp = None
        if not _empty(pfn):
            if not _nonblank_str(pfn) or pfn != pfn.strip():
                miss.append(f'PP {e} 파일명은 앞뒤 공백 없는 문자열이어야 한다 ({pfn!r})')
            else:
                base_pp = os.path.basename(pfn)
                if '/' in pfn or '\\' in pfn or base_pp != pfn or pfn in ('.', '..') or os.path.splitdrive(pfn)[0]:
                    miss.append(f'PP {e} 파일명({pfn!r})은 경로 구분자 없는 순수 파일명이어야 한다')
                elif not base_pp.lower().endswith('.upf') or not re.match(rf'^{re.escape(str(e))}[._-]', base_pp, re.I):
                    miss.append(f'PP {e} 파일명({pfn!r})이 원소 {e} 지정 UPF 형식이 아니다')
                elif not re.search(BN.GBRV_NAME, base_pp):
                    miss.append(f'PP {e} 파일명({pfn!r})이 GBRV 이름 꼴({BN.GBRV_NAME})이 아니다')
                if e in PP_EXPECTED and pfn != PP_EXPECTED[e][0]:
                    miss.append(f'PP {e} 파일명({pfn!r}) ≠ 10-09 지정 파일({PP_EXPECTED[e][0]!r})')
                bn_low = base_pp.lower()
                if bn_low in pp_seen_files:
                    miss.append(f'PP 파일 중복 사용: {e} 와 {pp_seen_files[bn_low]} 가 같은 파일({base_pp!r})을 지정했다')
                else:
                    pp_seen_files[bn_low] = e
        if not _empty(psha):
            if not _is_sha256_hex(psha):
                miss.append(f'PP {e} 해시는 64자리 16진 SHA-256 이어야 한다 ({psha!r})')
            else:
                if info.get('expected_sha256') and psha.lower() != str(info['expected_sha256']).lower():
                    miss.append(f'PP {e} 해시가 10-09 파일과 다르다')
                sh_low = psha.lower()
                if sh_low in pp_seen_shas:
                    miss.append(f'PP 해시 중복 사용: {e} 와 {pp_seen_shas[sh_low]} 가 같은 SHA-256 을 공유한다')
                else:
                    pp_seen_shas[sh_low] = e
                if pseudo_dir is not None and _nonblank_str(pfn) and pfn == pfn.strip():
                    pp_path = os.path.join(pseudo_dir, pfn)
                    if not os.path.isfile(pp_path):
                        miss.append(f'PP {e} 파일이 지정 디렉터리({pseudo_dir})에 없다: {pfn!r}')
                    elif _sha256_file(pp_path).lower() != sh_low:
                        miss.append(f'PP {e} 디렉터리 실파일 해시 ≠ 매니페스트 해시 ({pfn!r})')
    ent_raw = _get(m, 'mp_snapshot.entries')
    if not _empty(ent_raw):
        if not isinstance(ent_raw, dict):
            miss.append(f'mp_snapshot.entries 는 dict 이어야 한다 ({type(ent_raw).__name__}: {ent_raw!r})')
        else:
            cs_req = _get(m, 'mp_snapshot.chemsys') or []
            lost = [c for c in cs_req if c not in ent_raw]
            if lost:
                miss.append(f'MP 스냅숏에 없는 계 {lost}')
            extra_cs = sorted(set(ent_raw) - set(cs_req))
            if extra_cs:
                miss.append(f'MP 스냅숏에 정본 밖 계 {extra_cs}')
            valid_stored_mp = {}
            for c in cs_req:
                if c not in ent_raw:
                    continue
                rec_mp = ent_raw[c]
                if not isinstance(rec_mp, dict):
                    miss.append(f'MP 스냅숏 계 {c} 항목이 dict 가 아니다')
                    continue
                all_ids, sel_ids = rec_mp.get('all'), rec_mp.get('selected')
                if not isinstance(all_ids, list) or not all_ids or not all(_nonblank_str(x) for x in all_ids):
                    miss.append(f'MP 스냅숏 계 {c}.all 은 비어 있지 않은 문자열 목록이어야 한다')
                elif not isinstance(sel_ids, list) or not sel_ids or not all(_nonblank_str(x) for x in sel_ids):
                    miss.append(f'MP 스냅숏 계 {c}.selected 는 비어 있지 않은 문자열 목록이어야 한다')
                elif not set(sel_ids).issubset(set(all_ids)):
                    miss.append(f'MP 스냅숏 계 {c}.selected 에 all 에 없는 ID 가 있다: {sorted(set(sel_ids) - set(all_ids))}')
                else:
                    mp_err = _check_mp_docs_selection(
                        c, all_ids, sel_ids, rec_mp.get('docs'), window=0.10,
                        subsystems=rec_mp.get('subsystems'), n_docs=rec_mp.get('n_docs'),
                    )
                    if mp_err:
                        miss.append(mp_err)
                    elif sel_ids:
                        valid_stored_mp[c] = {'docs': rec_mp.get('docs'), 'selected': sel_ids}
            if valid_stored_mp:
                miss.extend(_check_mp_cross_system_and_feasibility(valid_stored_mp, cs_req))
    bind_sha = _get(m, 'mp_snapshot.source_binding_sha256')
    if bind_sha is not None:
        exp_bind = _mp_snapshot_binding_digest(
            _get(m, 'mp_snapshot.query_date'), _get(m, 'mp_snapshot.db_version'),
            _get(m, 'mp_snapshot.manifest_shell_sha256'), ent_raw,
        )
        if not _is_sha256_hex(bind_sha) or exp_bind is None or bind_sha.lower() != exp_bind.lower():
            miss.append('mp_snapshot.source_binding_sha256 불일치 (mp-fill 이후 entries/query_date/db_version 변조 검출)')
    if require_sources:
        if shell_manifest is None:
            miss.append('공식 봉인에는 원본 MP shell 파일(--shell-manifest)이 필수다')
        if pseudo_dir is None:
            miss.append('공식 봉인에는 실파일 PP 디렉터리(--pseudo-dir)가 필수다')
    if shell_manifest is not None:
        raw_sha = None
        sm_raw = None
        sm_loaded = False
        try:
            raw_sha = _sha256_file(shell_manifest)
            sm_raw = _load(shell_manifest)
            sm_loaded = True
        except (OSError, ValueError) as e:
            miss.append(f'MP 원본 shell 파일 읽기 실패: {e}')
        if raw_sha is not None:
            stored_sha = _get(m, 'mp_snapshot.manifest_shell_sha256')
            if not _is_sha256_hex(stored_sha) or raw_sha.lower() != stored_sha.lower():
                miss.append('MP 원본 shell 파일 SHA-256 ≠ mp_snapshot.manifest_shell_sha256')
        if sm_loaded and not isinstance(sm_raw, dict):
            miss.append(f'MP 원본 shell 파일은 JSON 객체(dict)여야 한다 (받음 {type(sm_raw).__name__})')
        elif isinstance(sm_raw, dict):
            import dissolution_energy as DE
            if sm_raw.get('window_eV_per_atom') != 0.10:
                miss.append(f"MP 원본 shell 파일 창 {sm_raw.get('window_eV_per_atom')!r} ≠ 0.10")
            raw_miss = sm_raw.get('missing')
            if not isinstance(raw_miss, list) or len(raw_miss) > 0:
                miss.append(f"MP 원본 shell 파일에 빠진 부분계가 있거나 missing 형식 오류: {raw_miss!r}")
            raw_errs = sm_raw.get('errors')
            if raw_errs is not None and (not isinstance(raw_errs, dict) or len(raw_errs) > 0):
                miss.append(f"MP 원본 shell 파일에 조회 오류(errors)가 있다: {raw_errs!r}")
            raw_date = sm_raw.get('date')
            raw_dbv = sm_raw.get('mp_database_version')
            if not _nonblank_str(raw_date) or _get(m, 'mp_snapshot.query_date') != raw_date:
                miss.append(f"MP query_date ({_get(m, 'mp_snapshot.query_date')!r}) ≠ 원본 shell date ({raw_date!r})")
            if not _nonblank_str(raw_dbv) or _get(m, 'mp_snapshot.db_version') != raw_dbv:
                miss.append(f"MP db_version ({_get(m, 'mp_snapshot.db_version')!r}) ≠ 원본 shell mp_database_version ({raw_dbv!r})")
            raw_cs = sm_raw.get('chemsys')
            if not isinstance(raw_cs, dict) or not isinstance(ent_raw, dict):
                miss.append('MP 원본 shell 파일 chemsys 또는 매니페스트 entries 형식 오류')
            else:
                cs_req = _get(m, 'mp_snapshot.chemsys') or []
                raw_from_fetch = isinstance(sm_raw.get('what'), str) and 'shell-fetch' in sm_raw.get('what')
                raw_req_xyz = raw_from_fetch or any(
                    isinstance(sd_, dict) and 'xyz_file' in sd_
                    for v_ in raw_cs.values() if isinstance(v_, dict) and isinstance(v_.get('selected'), list)
                    for sd_ in v_['selected']
                )
                valid_raw_mp = {}
                for c in cs_req:
                    if c not in raw_cs or c not in ent_raw or not isinstance(raw_cs[c], dict) or not isinstance(ent_raw[c], dict):
                        miss.append(f'MP 원본 shell 파일 계 {c} 누락/형식 오류')
                        continue
                    r_ent = raw_cs[c]
                    r_docs = r_ent.get('docs')
                    r_sel = r_ent.get('selected')
                    r_subs = r_ent.get('subsystems')
                    r_ndocs = r_ent.get('n_docs')
                    if (not isinstance(r_docs, list) or not isinstance(r_sel, list)
                            or not all(isinstance(d, dict) for d in r_docs)
                            or not all(isinstance(d, dict) for d in r_sel)):
                        miss.append(f'MP 원본 shell 파일 계 {c} docs/selected 목록 형식 오류')
                        continue
                    if r_subs is None:
                        miss.append(f'MP 원본 shell 파일 계 {c} subsystems 누락')
                        continue
                    if r_ndocs is None:
                        miss.append(f'MP 원본 shell 파일 계 {c} n_docs 누락')
                        continue
                    r_all_ids = [d.get('material_id') for d in r_docs if isinstance(d, dict)]
                    r_sel_ids = [d.get('material_id') for d in r_sel if isinstance(d, dict)]
                    r_err = _check_mp_docs_selection(
                        c, r_all_ids, r_sel_ids, r_docs, window=0.10,
                        subsystems=r_subs, n_docs=r_ndocs,
                    )
                    if r_err:
                        miss.append(f'원본 shell: {r_err}')
                    else:
                        valid_raw_mp[c] = {'docs': r_docs, 'selected': r_sel_ids}
                        p_err = _check_mp_raw_selected_payload(c, r_docs, r_sel, window=0.10, require_xyz=raw_req_xyz)
                        if p_err:
                            miss.append(p_err)
                        r_doc_map = _mp_norm_doc_map(r_docs)
                        m_doc_map = _mp_norm_doc_map(ent_raw[c].get('docs'))
                        re_sel_ids = [d['material_id'] for d in DE.select_shell([_mp_doc_record(d) for d in r_docs], 0.10)]
                        if (set(ent_raw[c].get('all') or []) != set(r_all_ids)
                                or set(ent_raw[c].get('selected') or []) != set(re_sel_ids)
                                or len(ent_raw[c].get('all') or []) != len(r_all_ids)
                                or len(ent_raw[c].get('selected') or []) != len(re_sel_ids)):
                            miss.append(f'MP 계 {c} 매니페스트 all/selected ≠ 원본 shell 파일')
                        elif m_doc_map != r_doc_map:
                            miss.append(f'MP 계 {c} 매니페스트 docs 내용 ≠ 원본 shell 파일')
                if valid_raw_mp:
                    miss.extend(_check_mp_cross_system_and_feasibility(valid_raw_mp, cs_req, prefix='원본 shell: '))
    if _get(m, 'mp_snapshot.window_eV_per_atom') != 0.10:
        miss.append('MP 창이 카드 0.10 이 아니다')
    try:
        if _sha256_file(os.path.join(root, CARD_PATH)) != _get(m, 'card.sha256'):
            miss.append('카드 파일이 매니페스트를 만든 뒤 바뀌었다')
    except OSError:
        miss.append('카드 파일이 없다')
    for did in REQUIRED_DECISION_IDS:
        if not decision_is_active(root, did):
            miss.append(f'{did} 가 active 가 아니다')
    rat = ratified_open_decisions(root)
    if not isinstance(rat, dict) or any(k not in rat for k in REQUIRED_OPEN_DECISION_IDS):
        miss.append(f'{AMEND1_DECISION_ID} 에 D01–D16 비준 선택이 다 없다')
    else:
        for k in REQUIRED_OPEN_DECISION_IDS:
            if k in chosen_map and chosen_map[k] is not None and chosen_map[k] != rat[k]:
                miss.append(f'결정 {k} 선택값 {chosen_map[k]!r} ≠ 비준값 {rat[k]!r}')
    prim = _get(m, 'host.uma.prim_cell_A')
    a_uma = _get(m, 'host.uma.a_conv_A')
    a_from_prim = None
    if not _empty(prim):
        if (not isinstance(prim, (list, tuple)) or len(prim) != 3
                or not all(isinstance(r, (list, tuple)) and len(r) == 3 and all(_num(x) for x in r) for r in prim)):
            miss.append(f'host.uma.prim_cell_A 는 유한한 숫자의 3×3 행렬이어야 한다 ({prim!r})')
        else:
            try:
                p_arr = np.asarray(prim, float)
                if float(np.min(np.linalg.norm(p_arr, axis=1))) <= 1e-12:
                    raise ValueError('영벡터 격자 축')
                a_from_prim = float(O.a_conv_from_prim(prim))
                v_p_chk = host_prim_volume(prim)
                if not (_num(a_from_prim) and a_from_prim > 0 and _num(v_p_chk) and v_p_chk > 0):
                    raise ValueError(f'비양수 격자/부피 ({a_from_prim!r}, {v_p_chk!r})')
            except (ValueError, TypeError) as e:
                a_from_prim = None
                miss.append(f'host.uma.prim_cell_A 가 유효한 fcc 프리미티브 셀이 아니다: {e}')
    if not _empty(a_uma):
        if not _num(a_uma) or float(a_uma) <= 0:
            miss.append(f'host.uma.a_conv_A 는 유한한 양수여야 한다 ({a_uma!r})')
        elif a_from_prim is not None and abs(float(a_uma) - a_from_prim) > 1e-4:
            miss.append(f'host.uma.a_conv_A ({float(a_uma):.6f}) ≠ host.uma.prim_cell_A 유래 입방 격자 ({a_from_prim:.6f} Å)')
    b0_vols = _get(m, 'uma_li2s_B0.volumes_A3')
    b0_enes = _get(m, 'uma_li2s_B0.energies_eV')
    b0_fracs = _get(m, 'uma_li2s_B0.volume_fractions')
    b0_stored = _get(m, 'uma_li2s_B0.B0_GPa')
    v0_stored = _get(m, 'uma_li2s_B0.V0_A3')
    if not _empty(b0_stored) and (not _num(b0_stored) or float(b0_stored) <= 0):
        miss.append(f'uma_li2s_B0.B0_GPa 는 유한한 양수여야 한다 ({b0_stored!r})')
    if not _empty(v0_stored) and (not _num(v0_stored) or float(v0_stored) <= 0):
        miss.append(f'uma_li2s_B0.V0_A3 는 유한한 양수여야 한다 ({v0_stored!r})')
    if a_from_prim is not None and not _empty(b0_vols) and not _empty(b0_fracs) and 'D11' in chosen_map:
        try:
            exp_fr = b0_fractions({'D11': chosen_map['D11']})
            v_host = host_prim_volume(prim)
            if not isinstance(b0_vols, (list, tuple)) or len(b0_vols) != 7 or not all(_num(x) for x in b0_vols):
                raise ValueError(f'volumes_A3 는 유한한 7 점 목록이어야 한다 ({type(b0_vols).__name__} len={len(b0_vols) if isinstance(b0_vols, (list, tuple)) else "?"})')
            check_b0_schedule(b0_vols, v_host, exp_fr)
            if (not isinstance(b0_fracs, (list, tuple)) or len(b0_fracs) != len(exp_fr)
                    or any(not _num(x) or abs(float(x) - ef) > B0_FRAC_TOL
                           for x, ef in zip(sorted(b0_fracs), sorted(exp_fr)))
                    or any(abs(float(fr_) - float(vo_) / v_host) > B0_FRAC_TOL
                           for vo_, fr_ in zip(b0_vols, b0_fracs))):
                miss.append(f"uma_li2s_B0.volume_fractions 가 D11 ({chosen_map['D11']}) 또는 volumes_A3 순서와 다르다")
            if not _empty(b0_enes):
                if not isinstance(b0_enes, (list, tuple)) or len(b0_enes) != 7 or not all(_num(x) for x in b0_enes):
                    miss.append(f'uma_li2s_B0.energies_eV 는 유한한 7 점 목록이어야 한다 (받음 {len(b0_enes) if isinstance(b0_enes, (list, tuple)) else type(b0_enes).__name__})')
                elif not _num(b0_stored) or float(b0_stored) <= 0 or not _num(v0_stored) or float(v0_stored) <= 0:
                    miss.append(f'uma_li2s_B0 저장 B0_GPa/V0_A3 는 유한한 양수여야 한다 ({b0_stored!r} · {v0_stored!r})')
                else:
                    refit = fit_b0(b0_vols, b0_enes, expected_fractions=exp_fr, v_ref=v_host)
                    if abs(float(b0_stored) - refit['B0_GPa']) > B0_REFIT_TOL:
                        miss.append(f"uma_li2s_B0 저장 B0_GPa ({float(b0_stored):.6f}) ≠ 7점 재적합 ({refit['B0_GPa']:.6f} GPa)")
                    if abs(float(v0_stored) - refit['V0_A3']) > V0_REFIT_TOL:
                        miss.append(f"uma_li2s_B0 저장 V0_A3 ({float(v0_stored):.6f}) ≠ 7점 재적합 ({refit['V0_A3']:.6f} Å³)")
        except (OpenDecision, ValueError, TypeError, RuntimeError) as e:
            miss.append(f'uma_li2s_B0 부피 일정 또는 재적합 불일치: {e}')
    return miss


def seal_manifest(m, root=ROOT, shell_manifest=None, pseudo_dir=None, *, require_sources=False):
    if m.get('seal'):
        raise ReadoutRefused('이미 봉인됐다 — 봉인 뒤에는 고치지 않는다')
    miss = manifest_missing(m, root, shell_manifest=shell_manifest, pseudo_dir=pseudo_dir, require_sources=require_sources)
    if miss:
        raise ReadoutRefused('봉인 거부 — ' + ' · '.join(miss))
    out = copy.deepcopy(m)
    out['seal'] = {'sha256': manifest_hash(out), 'sealed_at': date.today().isoformat()}
    return out


def verify_sealed(m, root=ROOT, shell_manifest=None, pseudo_dir=None, *, require_sources=False):
    s = m.get('seal') or {}
    if not s.get('sha256'):
        raise ReadoutRefused('봉인 안 된 매니페스트 — 판독하지 않는다')
    if manifest_hash(m) != s['sha256']:
        raise ReadoutRefused('매니페스트 해시가 봉인과 다르다 (봉인 뒤 고쳤다) — 판독하지 않는다')
    miss = manifest_missing(m, root, shell_manifest=shell_manifest, pseudo_dir=pseudo_dir, require_sources=require_sources)
    if miss:
        raise ReadoutRefused('봉인은 있는데 빈 칸 · 안 고른 결정이 있다: ' + ' · '.join(miss))
    return s['sha256']


def verify_official_seal(m, shell_manifest, pseudo_dir, root=ROOT):
    """공식 봉인 직전·사후 통합 검사 — 원본 MP shell 객체/SHA/부분계/원소/문서와 6종 실파일 PP 해시를 필수 대조한다."""
    if m.get('seal'):
        return verify_sealed(m, root=root, shell_manifest=shell_manifest, pseudo_dir=pseudo_dir, require_sources=True)
    miss = manifest_missing(m, root=root, shell_manifest=shell_manifest, pseudo_dir=pseudo_dir, require_sources=True)
    if miss:
        raise ReadoutRefused('공식 봉인 거부 — ' + ' · '.join(miss))
    return manifest_hash(m)


def require_readout(m, results, root=ROOT):
    sha = verify_sealed(m, root)
    if results.get('manifest_sha256') != sha:
        raise ReadoutRefused(f"결과의 매니페스트 해시 {results.get('manifest_sha256')!r} ≠ 봉인 {sha[:12]}… — 판독하지 않는다")
    return sha


def set_field(m, path, value):
    if m.get('seal'):
        raise ReadoutRefused('봉인된 매니페스트는 고치지 않는다')
    if path not in ALLOWED_SET_FIELDS:
        raise ReadoutRefused(f'고정 계획 칸 {path!r} 은 수정할 수 없다 (허용 30칸 + mp_snapshot.legacy_ids 만)')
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


def site_check(positions, cell, a_conv, smap, dopant_atoms, thr_A=None, symbols=None, cell_A=None):
    """이완 뒤 자리 검사 (카드 §11 '결함마다 최근접 자리 배정 · 변위 > 1.0 Å 또는 배정이 바뀌면 site_reconstructed').
    원자마다 이상 자리 (8c · 4a · 4b 전부) 중 최근접에 배정하고 원소별 자리 점유 (Li→8c · S→4a · 도펀트→목표 자리) 와
    결함 집합 (도펀트 자리 · 빈 8c · 찬 4b · 빈 4a) 을 앞뒤로 비교한다. 호스트 Li↔S 맞바꿈 (안티사이트) ·
    결함 집합 바뀜 · 한 자리 두 원자 · 도펀트 변위 > 1.0 Å 면 모두 site_reconstructed.
    smap = build_atoms 의 이상 자리표 (원자 순서 그대로) · dopant_atoms = 도펀트 원자 번호 (Cu/I 는 둘 다)."""
    t = THRESH['site_disp'][0] if thr_A is None else thr_A
    pos = np.asarray(positions, float)
    if len(pos) != len(smap):
        raise ValueError(f'원자 수 {len(pos)} ≠ 자리표 {len(smap)}')
    if symbols is not None and len(symbols) != len(smap):
        raise ValueError(f'원소 기호 수 {len(symbols)} ≠ 자리표 {len(smap)}')
    dop_set = {int(d) for d in dopant_atoms}
    if any(d < 0 or d >= len(pos) for d in dop_set):
        raise ValueError(f'도펀트 원자 번호 범위 밖: {dopant_atoms}')
    cellA = np.asarray(cell_A, float) if cell_A is not None else cell.L * (a_conv / 4.0)
    table = [(k, i) for k in O.KINDS for i in range(len(cell.sub[k]))]
    col = {key: n for n, key in enumerate(table)}
    if cell_A is not None:
        invL = np.linalg.inv(cell.L)
        sp = np.vstack([(np.asarray(cell.sub[k], float) @ invL) @ cellA for k in O.KINDS])
    else:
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
    # P0-3: 원소별 자리 점유 (호스트 Li 는 8c 만 · 호스트 S 는 4a 만 — Li↔S 안티사이트 검출)
    sublattice_swaps = [{'atom': i, 'from': list(smap[i]), 'to': list(assign[i])}
                        for i in range(len(pos)) if i not in dop_set and tuple(smap[i])[0] != assign[i][0]]
    if sublattice_swaps:
        reasons.append(f'원소별 자리 부격자 바뀜 (안티사이트): {sublattice_swaps}')
    species_swaps = []
    if symbols is not None:
        orig_sp = {tuple(smap[i]): symbols[i] for i in range(len(smap))}
        species_swaps = [{'atom': i, 'symbol': symbols[i], 'site': list(assign[i]), 'expected_symbol': orig_sp[assign[i]]}
                         for i in range(len(pos)) if assign[i] in orig_sp and orig_sp[assign[i]] != symbols[i]]
        if species_swaps:
            reasons.append(f'원소 종 불일치 자리 점유: {species_swaps}')
    if after['double']:
        reasons.append(f"한 자리에 원자 둘: {after['double']}")
    dop = {int(i): float(disp[i]) for i in dopant_atoms}
    big = [i for i, d in dop.items() if d > t]
    if big:
        reasons.append(f'도펀트 변위 > {t} Å: {big}')
    moved = [{'atom': i, 'from': list(smap[i]), 'to': list(assign[i])} for i in range(len(pos)) if tuple(smap[i]) != assign[i]]
    return {'reconstructed': bool(reasons), 'reasons': reasons, 'before': before, 'after': after,
            'empty_8c_before': before['empty_8c'], 'empty_8c_after': after['empty_8c'], 'reassigned_atoms': moved,
            'sublattice_swaps': sublattice_swaps, 'species_swaps': species_swaps,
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
    if stress_GPa is None:
        raise ValueError('응력(stress_GPa) 이 없다')
    raw = stress_GPa.tolist() if hasattr(stress_GPa, 'tolist') else stress_GPa
    if isinstance(raw, (list, tuple)) and len(raw) == 6 and all(_num(x) for x in raw):
        v = [float(x) for x in raw]
        s = np.array([[v[0], v[5], v[4]], [v[5], v[1], v[3]], [v[4], v[3], v[2]]], float)
    elif (isinstance(raw, (list, tuple)) and len(raw) == 3
          and all(isinstance(r, (list, tuple)) and len(r) == 3 and all(_num(x) for x in r) for r in raw)):
        s = np.array(raw, float)
        if not np.allclose(s, s.T, atol=1e-5, rtol=0):
            raise ValueError('응력 텐서 3×3 이 대칭이 아니다')
    else:
        raise ValueError(f'응력(stress_GPa) 은 유한한 숫자의 6성분 Voigt 또는 3×3 대칭 행렬이어야 한다: {stress_GPa!r}')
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
    if stress_GPa is None or not _num(V0_A3) or not _num(B0_GPa) or B0_GPa <= 0 or V0_A3 <= 0:
        rec['E1_corr'] = undefined('압력 보정에 필요한 응력 · V₀ · B₀ 가 없다', 'eV/cluster')
        return rec
    P, _ = pressure_GPa(stress_GPa)
    corr = P * P * V0_A3 / (2.0 * B0_GPa) * GPA_A3_TO_EV
    rec['E1_corr'] = sub(raw, per_cluster(ok(corr, 'eV/cell'), n_dop))
    rec.update({'P_GPa': P, 'pressure_correction_eV_cell': corr, 'V0_A3': V0_A3, 'B0_GPa': B0_GPa})
    return rec


# ---------------------------------------------------------------- E2
_ORBIT_PLAN_CACHE = {}
_CELL_CACHE = {}


def _cell(n=3):
    n = int(n)
    if n not in _CELL_CACHE:
        _CELL_CACHE[n] = O.Cell(n)
    return _CELL_CACHE[n]


def expected_orbits_for_family(site, k_v, n=3, n_cap=O.N_CAP):
    """봉인된 열거 계획에서 (site, k_v) 묶음의 정규 orbit_id 목록을 독립 도출한다."""
    key = (str(site), int(k_v), int(n), int(n_cap))
    if key not in _ORBIT_PLAN_CACHE:
        anion = (site == '8c+4a')
        kind = '8c' if anion else site
        enum = O.enumerate_family(_cell(n), kind, int(k_v), anion=anion, n_cap=int(n_cap))
        _ORBIT_PLAN_CACHE[key] = tuple(o['orbit_id'] for o in enum['orbits'])
    return list(_ORBIT_PLAN_CACHE[key])


def parse_and_verify_orbit_id(orbit_id, site, k_v, n=3, n_cap=O.N_CAP):
    """orbit_id 가 (site, k_v, n) 의 봉인된 검색 집합(전수 또는 문법) 정본 궤도인지 독립 검증하고 (fam, X, V) 를 반환한다."""
    if not isinstance(orbit_id, str) or not orbit_id.strip():
        raise ValueError(f'orbit_id 가 비어 있거나 문자열이 아니다: {orbit_id!r}')
    m = re.match(r'^([^|]+)\|n(\d+)\|X([^|]+)\|V([^|]+)$', orbit_id)
    if not m:
        raise ValueError(f'알 수 없는 orbit_id 형식: {orbit_id!r}')
    anion = (site == '8c+4a')
    kind = '8c' if anion else site
    fam = O.Family(_cell(n), kind, int(k_v), anion=anion)
    if m.group(1) != fam.label or int(m.group(2)) != int(n):
        raise ValueError(f'orbit_id {orbit_id!r} 이 묶음 {fam.label}|n{n} 과 맞지 않는다')

    def _parse_idx(tok):
        if tok == '-':
            return ()
        parts = tok.split('.')
        if any(not p.isdigit() for p in parts):
            raise ValueError(f'orbit_id 자리 번호 형식 오류: {orbit_id!r}')
        return tuple(int(p) for p in parts)

    x, v = _parse_idx(m.group(3)), _parse_idx(m.group(4))
    x, v = fam._check(x, v)
    if fam.orbit_id(x, v) != orbit_id:
        raise ValueError(f'orbit_id {orbit_id!r} 이 정규형이 아니다 (기대 {fam.orbit_id(x, v)!r})')
    if fam.burnside() > int(n_cap):
        gram = set(fam.grammar_sites())
        if any(i not in gram for i in v):
            raise ValueError(f'orbit_id {orbit_id!r} 이 문법(첫·둘째 껍질) 검색 집합 밖이다')
    return fam, x, v


def expected_escape_hops_for_orbit(orbit_id, site, k_v, dec, n=3, n_cap=O.N_CAP):
    """선택한 C* orbit_id 기하에서 첫 껍질 공공 여부와 탈출 hop_id 목록을 독립 도출한다."""
    fam, x, v = parse_and_verify_orbit_id(orbit_id, site, k_v, n=n, n_cap=n_cap)
    cu_opt = need(dec, 'D04') if fam.k_x else None
    hops = O.escape_hops(fam, x, v, cu_i_escape=cu_opt)
    hop_ids = [f"{h['from']}->{h['to']}|{h['final_orbit']}" for h in hops]
    return {'has_first_shell_vacancy': bool(hops), 'hops': hops, 'hop_ids': hop_ids}


def pick_cstar(configs, expected_orbits=None, *, family=None, n=3, n_cap=O.N_CAP):
    """C* = ok 에너지 (site_reconstructed 아님) 중 최저 · 둘째 (G0 고르기) · 표지 포함 최저도 기록.
    P0-3/P1-7/FK P1-10: 중복 orbit_id 즉시 거부 · 봉인된 계획 expected_orbits 필수 전달 ·
    family=(site, k_v) 또는 O.Family 지정 시 고정 열거에서 독립 도출해 공동 축소를 차단한다."""
    if family is not None:
        if isinstance(family, O.Family):
            f_site = '8c+4a' if family.k_x else family.kind
            f_kv, f_n = family.k_v, family.cell.n
        elif isinstance(family, (tuple, list)) and len(family) == 2:
            f_site, f_kv, f_n = family[0], family[1], n
        else:
            raise ValueError(f'family 형식 오류: {family!r}')
        derived = expected_orbits_for_family(f_site, f_kv, n=f_n, n_cap=n_cap)
        if expected_orbits is not None and set(expected_orbits) != set(derived):
            raise ValueError(f'전달된 expected_orbits ({len(list(expected_orbits))}개) ≠ 봉인 열거 계획 ({len(derived)}개) — 공동 축소 거부')
        expected_orbits = derived
    elif expected_orbits is not None:
        exp_tmp = list(expected_orbits)
        fam_hdrs = []
        for oid_ in exp_tmp:
            if isinstance(oid_, str):
                mh = re.match(r'^(8c\+4a|8c|4b|4a)\+(\d+)V\|n(\d+)\|X[^|]+\|V[^|]+$', oid_)
                if mh:
                    fam_hdrs.append((mh.group(1), int(mh.group(2)), int(mh.group(3))))
        if fam_hdrs:
            if len(fam_hdrs) != len(exp_tmp) or len(set(fam_hdrs)) != 1:
                raise ValueError(f'정본 orbit_id 목록에 서로 다른 묶음이 섞여 있다: {sorted(set(fam_hdrs))}')
            f_site, f_kv, f_n = fam_hdrs[0]
            derived = expected_orbits_for_family(f_site, f_kv, n=f_n, n_cap=n_cap)
            if set(exp_tmp) != set(derived):
                raise ValueError(f'전달된 expected_orbits ({len(exp_tmp)}개) ≠ 봉인 열거 계획 ({len(derived)}개) — 공동 축소 거부')
    seen, dups = set(), []
    for c in configs:
        oid = c.get('orbit_id')
        if not isinstance(oid, str) or not oid.strip():
            raise ValueError(f'orbit_id 가 없거나 비었다: {c!r}')
        if oid in seen:
            dups.append(oid)
        seen.add(oid)
        check(c['energy'])
        if c['energy'].get('unit') not in (None, 'eV/cell'):
            raise UnitMismatch('배치 에너지는 eV/cell')
    if dups:
        raise ValueError(f'중복 orbit_id 거부: {sorted(set(dups))}')
    if expected_orbits is None:
        raise ValueError('expected_orbits (봉인된 계획 orbit_id 목록) 가 필수다 — 예상 열거 목록 없이 C* 를 판정하지 않는다')
    exp_list = list(expected_orbits)
    if not exp_list or len(exp_list) != len(set(exp_list)) or any(not isinstance(o, str) or not o.strip() for o in exp_list):
        raise ValueError('expected_orbits 는 비어 있지 않고 중복 없는 orbit_id 목록이어야 한다')
    exp_set = set(exp_list)
    unexpected = sorted(seen - exp_set)
    if unexpected:
        raise ValueError(f'열거 목록에 없는 orbit_id: {unexpected[:5]}')
    missing_orbits = sorted(exp_set - seen)
    use = sorted((c for c in configs if c['energy']['status'] == 'ok'), key=lambda c: (c['energy']['value'], c['orbit_id']))
    allv = sorted((c for c in configs if c['energy']['status'] in ('ok', 'flagged')),
                  key=lambda c: (c['energy']['value'], c['orbit_id']))
    rec_orbits = sorted(c['orbit_id'] for c in configs if 'site_reconstructed' in c['energy'].get('flags', []))
    failed_orbits = sorted(c['orbit_id'] for c in configs if c['energy']['status'] in ('failed', 'undefined'))
    n_rec = len(rec_orbits)
    out = {'n_configs': len(configs), 'n_ok': len(use), 'n_reconstructed': n_rec,
           'reconstructed_orbits': rec_orbits, 'failed_orbits': failed_orbits, 'missing_orbits': missing_orbits,
           'complete': (not missing_orbits) and (not failed_orbits),
           'global_min': allv[0] if allv else None, 'global_min_orbit': allv[0]['orbit_id'] if allv else None,
           'global_min_is_flagged': bool(allv) and allv[0]['energy']['status'] != 'ok'}
    if missing_orbits:
        why = f'열거 궤도 누락 ({len(missing_orbits)}개): {missing_orbits[:5]}'
        out.update({'cstar': None, 'second': None, 'energy': failed(why, 'eV/cell')})
        return out
    if failed_orbits:
        why = f'미완결/실패 궤도 ({len(failed_orbits)}개): {failed_orbits[:5]} — C* 최솟값을 신뢰할 수 없다'
        out.update({'cstar': None, 'second': None, 'energy': failed(why, 'eV/cell')})
        return out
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


def neb_profile(energies, converged, positions=None, moving=None, cellA=None, near='initial',
                symbols=None, moving_symbol=None, expected_endpoints=None, endpoint_tol=0.05):
    """NEB 곡선 (끝점 포함 에너지) → E‡ · KRA = E‡ − ½(E_i + E_f) · 탈출 = E‡ − E(근처) · 포획 = E‡ − E(먼 쪽) (eV).
    converged 는 꼭 준다 (True · False) — 미수렴 NEB 는 failed (곡선은 기록).
    P0-3: 전 영상 좌표 (positions · moving · cellA) 없이는 ok 장벽을 내지 않는다 (spectator_max_A=None 으로 ok 불가) ·
    끝점 원자 대응 · 이동 원자 정체성 (변위 ≥ 0.5 Å · 최대 변위 원자) 을 확인한다."""
    if not isinstance(converged, bool):
        raise ValueError('converged 를 True · False 로 준다 (모르면 판독하지 않는다)')
    if near not in ('initial', 'final'):
        raise ValueError("near 는 'initial' · 'final'")
    if positions is not None and (moving is None or cellA is None):
        raise ValueError('구경꾼 검사에는 뛰는 원자 번호 · 셀이 있어야')
    E = [float(x) if _num(x) else float('nan') for x in energies]
    if len(E) < 3 or not all(math.isfinite(x) for x in E) or not converged:
        why = 'NEB 미수렴' if len(E) >= 3 and all(math.isfinite(x) for x in E) else 'NEB 에너지가 없거나 모자란다'
        bad = failed(why, 'eV', curve_eV=[x if math.isfinite(x) else None for x in E])
        return {'KRA': bad, 'escape': bad, 'capture': bad, 'spectator_max_A': None, 'flags': [], 'reasons': [why]}

    def _fail_neb(why_msg):
        bad = failed(why_msg, 'eV', curve_eV=E)
        return {'KRA': bad, 'escape': bad, 'capture': bad, 'spectator_max_A': None, 'flags': [], 'reasons': [why_msg]}

    if positions is None:
        return _fail_neb('NEB 전 영상 좌표(positions)가 없다 — 구경꾼 변위 및 끝점 검사 없이 ok 불가')
    if len(positions) != len(E) or any(p is None for p in positions):
        return _fail_neb(f'NEB 영상 좌표 누락 (좌표 {len(positions)}개 · 에너지 {len(E)}개 또는 None 포함)')
    P = [np.asarray(p, float) for p in positions]
    nat = P[0].shape[0] if P[0].ndim == 2 else 0
    if nat < 2 or any(p.ndim != 2 or p.shape != (nat, 3) or not np.isfinite(p).all() for p in P):
        return _fail_neb('NEB 영상 좌표 배열 모양 불일치 (N×3 · N≥2) 또는 비유한 값')
    if isinstance(moving, bool) or not isinstance(moving, (int, np.integer)) or not (0 <= int(moving) < nat):
        raise ValueError(f'뛰는 원자 번호 moving={moving!r} 범위 밖 (0..{nat - 1})')
    moving = int(moving)
    cell_arr = np.asarray(cellA, float)
    if cell_arr.shape != (3, 3) or not np.isfinite(cell_arr).all() or abs(float(np.linalg.det(cell_arr))) < 1e-6:
        raise ValueError('셀 행렬 cellA 가 유효한 3×3 가역 행렬이 아니다')
    if symbols is not None:
        if len(symbols) == len(E) and len(symbols) > 0 and isinstance(symbols[0], (list, tuple)):
            sym0 = list(symbols[0])
            if len(sym0) != nat or any(list(s) != sym0 for s in symbols):
                return _fail_neb('NEB 영상 간 원자 목록/순서 불일치')
        else:
            sym0 = list(symbols)
            if len(sym0) != nat:
                return _fail_neb(f'NEB 원소 기호 수 ({len(sym0)}) ≠ 원자 수 ({nat})')
        if moving_symbol is not None and sym0[moving] != moving_symbol:
            return _fail_neb(f'이동 원자({moving}) 원소 {sym0[moving]!r} ≠ 기대 {moving_symbol!r}')
    if expected_endpoints is not None:
        p0_ref, p1_ref = np.asarray(expected_endpoints[0], float), np.asarray(expected_endpoints[1], float)
        if (p0_ref.shape != (nat, 3) or p1_ref.shape != (nat, 3)
                or float(_mic_dist(cell_arr, P[0] - p0_ref).max()) > endpoint_tol
                or float(_mic_dist(cell_arr, P[-1] - p1_ref).max()) > endpoint_tol):
            return _fail_neb('NEB 끝점 좌표가 예상 끝점과 일치하지 않는다')
    end_disp = _mic_dist(cell_arr, P[-1] - P[0])
    mv_disp = float(end_disp[moving])
    idx = [i for i in range(nat) if i != moving]
    if mv_disp < 0.5:
        return _fail_neb(f'이동 원자({moving}) 끝점 변위 {mv_disp:.3f} Å < 0.5 Å — 이동 원자 불일치 또는 동일 끝점')
    max_other_end = float(end_disp[idx].max())
    if max_other_end >= mv_disp:
        return _fail_neb(f'구경꾼 끝점 변위 ({max_other_end:.3f} Å) ≥ 지정 이동 원자({moving}) ({mv_disp:.3f} Å) — 끝점 원자 대응 불일치')
    es = max(E)
    ei, ef = E[0], E[-1]
    en, efar = (ei, ef) if near == 'initial' else (ef, ei)
    npk = count_peaks(E)
    spect = max(float(_mic_dist(cell_arr, p[idx] - P[0][idx]).max()) for p in P)
    why = []
    if npk != 1:
        why.append(f'봉우리 {npk} 개')
    if spect is not None and spect > THRESH['spectator_disp'][0]:
        why.append(f'구경꾼 변위 {spect:.2f} Å > {THRESH["spectator_disp"][0]}')
    fl = ['안장점 하나 아님'] if why else []
    mk = lambda v: flagged(v, 'eV', fl) if fl else ok(v, 'eV')
    return {'E_saddle_eV': es, 'KRA': mk(es - 0.5 * (ei + ef)), 'escape': mk(es - en), 'capture': mk(es - efar),
            'n_peaks': npk, 'spectator_max_A': spect, 'moving_disp_A': mv_disp, 'asym_eV': abs(ef - ei),
            'flags': fl, 'reasons': why}


def e3_summary(escape_profiles, far_profile, has_first_shell_vacancy, dec, expected_escape_hops=None, *,
               cstar_orbit=None, site=None, k_v=None, n=3, n_cap=O.N_CAP):
    """요약값 (카드 §2 E3): 근처 = 탈출 장벽의 최소 · 먼 = 먼 경로 KRA · 먼 경로 '비대칭' 은 D05 대로.
    탈출 홉 하나라도 값이 없으면 최소는 failed · 표지가 있으면 최소에 표지를 합친다 (그 홉의 참값이 최소일 수 있다 — 보수적).
    P0-3/P1-7/FK P1-10: hop_id 중복 거부 · has_first_shell_vacancy 는 엄격한 bool (미상이면 보류/failed) ·
    cstar_orbit 지정 시 C* 기하에서 탈출 홉을 독립 도출해 공동 축소를 차단한다."""
    missing_hops = []
    if not isinstance(has_first_shell_vacancy, bool):
        kra = check(far_profile['KRA'])
        if kra['status'] in ('ok', 'flagged') and far_profile['asym_eV'] > THRESH['far_asym'][0]:
            kra = with_flags(kra, '비대칭') if need(dec, 'D05') == 'hold' else with_note(kra, '비대칭')
        return {'E3_escape_min': failed(f'has_first_shell_vacancy 가 bool 이 아니다 ({has_first_shell_vacancy!r}) — 첫 껍질 공공 여부 미상 보류', 'eV'),
                'E3_far_KRA': kra, 'missing_escape_hops': []}
    if cstar_orbit is not None:
        if site is None or k_v is None:
            raise ValueError('cstar_orbit 검증에는 site 와 k_v 가 필요하다')
        plan = expected_escape_hops_for_orbit(cstar_orbit, site, k_v, dec, n=n, n_cap=n_cap)
        if has_first_shell_vacancy is not plan['has_first_shell_vacancy']:
            raise ValueError(f"has_first_shell_vacancy={has_first_shell_vacancy} ≠ C* 기하 도출값 ({plan['has_first_shell_vacancy']})")
        if expected_escape_hops is not None and set(expected_escape_hops) != set(plan['hop_ids']):
            raise ValueError(f"전달된 expected_escape_hops ({len(list(expected_escape_hops))}개) ≠ C* 기하 도출 탈출 홉 ({len(plan['hop_ids'])}개) — 공동 축소 거부")
        expected_escape_hops = plan['hop_ids'] if plan['has_first_shell_vacancy'] else None
    if not has_first_shell_vacancy:
        if expected_escape_hops:
            raise ValueError('has_first_shell_vacancy=False 인데 비어 있지 않은 expected_escape_hops 가 주어졌다')
        if has_first_shell_vacancy is False and escape_profiles:
            raise ValueError('has_first_shell_vacancy=False 인데 비어 있지 않은 escape_profiles 가 주어졌다')
        esc = undefined('C* 에 첫 껍질 공공이 없다 — 탈출 항은 빠진다 (기록)', 'eV')
    else:
        if expected_escape_hops is None:
            raise ValueError('expected_escape_hops (봉인된 계획 탈출 hop_id 목록) 가 필수다 — 예상 홉 목록 없이 탈출 최솟값을 판정하지 않는다')
        exp_h = list(expected_escape_hops)
        if not exp_h or len(exp_h) != len(set(exp_h)) or any(not isinstance(h, str) or not h.strip() for h in exp_h):
            raise ValueError('expected_escape_hops 는 중복 없는 비어 있지 않은 hop_id 목록이어야 한다')
        if not escape_profiles:
            missing_hops = sorted(exp_h)
            esc = failed(f'탈출 홉 NEB 가 없다 (예상 {len(missing_hops)}건 누락: {missing_hops})', 'eV')
        else:
            hop_ids = [p.get('hop_id') for p in escape_profiles if p.get('hop_id') is not None]
            if len(hop_ids) != len(set(hop_ids)):
                raise ValueError('탈출 홉 목록에 중복 hop_id 가 있다')
            if len(hop_ids) != len(escape_profiles):
                raise ValueError('expected_escape_hops 검사에는 모든 탈출 프로파일에 hop_id 가 있어야 한다')
            extra_h = sorted(set(hop_ids) - set(exp_h))
            if extra_h:
                raise ValueError(f'예상 열거에 없는 탈출 hop_id: {extra_h}')
            missing_hops = sorted(set(exp_h) - set(hop_ids))
            vals = [p['escape'] for p in escape_profiles]
            for v in vals:
                check(v)
            if missing_hops:
                esc = failed(f'예상 탈출 홉 누락 ({len(missing_hops)}건): {missing_hops}', 'eV')
            elif any(v['status'] in ('failed', 'undefined') for v in vals):
                esc = failed('탈출 홉 중 값이 없는 것이 있다 — 최소를 믿을 수 없다', 'eV')
            else:
                m = min(v['value'] for v in vals)
                fl = sorted({f for v in vals for f in v.get('flags', [])})
                esc = flagged(m, 'eV', fl) if fl else ok(m, 'eV')
    kra = check(far_profile['KRA'])
    if kra['status'] in ('ok', 'flagged') and far_profile['asym_eV'] > THRESH['far_asym'][0]:
        kra = with_flags(kra, '비대칭') if need(dec, 'D05') == 'hold' else with_note(kra, '비대칭')
    return {'E3_escape_min': esc, 'E3_far_KRA': kra, 'missing_escape_hops': missing_hops}


def e_eff(E2, esc_min, far_kra, escape_present):
    """E_eff = max(E3_탈출_최소, −E2 + E3_먼_KRA) (eV) — 첫 껍질 공공이 없으면 −E2 + E3_먼_KRA (기록). 쓴 값이 ok 가 아니거나
    escape_present 가 bool 이 아니면(미상) 보류 · escape_present=False 면 E3_escape_min 은 undefined 여야 한다."""
    if not isinstance(escape_present, bool):
        return failed(f'escape_present (첫 껍질 공공 여부) 가 미상 또는 bool 아님 ({escape_present!r}) → 순위 보류', 'eV')
    check(esc_min)
    if not escape_present and esc_min['status'] != 'undefined':
        return failed(f"escape_present=False 인데 E3_escape_min 상태가 undefined 가 아니다 ({esc_min['status']}) → 순위 보류", 'eV')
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
def _last_pwscf_segment(text):
    """마지막 Program PWSCF 실행 세그먼트만 반환한다 (앞 실행의 JOB DONE · 밴드가 섞이는 것을 막는다)."""
    idx = text.rfind('Program PWSCF')
    return text[idx:] if idx >= 0 else text


def _is_abs_qe_path(s):
    return s.startswith('/') or bool(re.match(r'^[A-Za-z]:/', s))


def _norm_save_dir(path, cwd=None):
    if not path:
        return None
    s = str(path).strip().rstrip(':').strip().replace('\\', '/')
    if len(s) > 1:
        s = s.rstrip('/')
    for suf in ('/charge-density.dat', '/charge-density.hdf5', '/charge-density', '/data-file-schema.xml'):
        if s.endswith(suf):
            s = s[:-len(suf)]
    if not s:
        return None
    if not _is_abs_qe_path(s) and cwd is not None:
        c = str(cwd).strip().replace('\\', '/')
        if not _is_abs_qe_path(c):
            raise ValueError(f'작업 디렉터리 cwd 는 절대 경로여야 한다: {cwd!r}')
        s = posixpath.join(c, s)
    return posixpath.normpath(s)


def _parse_3floats(s):
    nums = re.findall(r'-?\d+\.\d+(?:[eEdD][+-]?\d+)?|-?\d+(?:[eEdD][+-]?\d+)?', s)
    if len(nums) != 3:
        return None
    vals = [float(x.replace('D', 'e').replace('d', 'e')) for x in nums]
    return vals if all(math.isfinite(v) for v in vals) else None


def _wrap_frac4(vec):
    out = []
    for x in vec:
        v = float(x) - math.floor(float(x))
        if v < 1e-4 or abs(v - 1.0) < 1e-4:
            v = 0.0
        rv = round(v, 4)
        if rv >= 1.0:
            rv = 0.0
        out.append(rv)
    return tuple(out)


def _sealed_dft_host_3x3x3(host_dft=None):
    """FW P0-2: 봉인 매니페스트 host.dft (a_conv_A · V_prim_A3) 로부터 무도핑 DFT 3×3×3 기준 셀과 구조를 독립 생성한다."""
    cell3 = _cell(3)
    if host_dft is None:
        v_prim = float(O.V_PRIM_DFT)
        a_dft = (4.0 * v_prim) ** (1.0 / 3.0)
    else:
        if not isinstance(host_dft, dict) or not _num(host_dft.get('a_conv_A')) or not _num(host_dft.get('V_prim_A3')):
            raise ValueError(f'봉인 host.dft 격자 정보 누락/형식 오류: {host_dft!r}')
        a_dft = float(host_dft['a_conv_A'])
        v_prim = float(host_dft['V_prim_A3'])
        if a_dft <= 0 or v_prim <= 0 or abs((a_dft ** 3) / 4.0 - v_prim) > 1e-4:
            raise ValueError(f'봉인 host.dft a_conv_A({a_dft}) 와 V_prim_A3({v_prim}) 불일치')
    at, _ = O.build_atoms(O.Family(cell3, '4a', 0), (), (), a_dft, 'S')
    cellA = cell3.L * (a_dft / 4.0)
    syms = at.get_chemical_symbols()
    pos = np.asarray(at.positions, float)
    return {
        'a_conv_A': a_dft,
        'V_prim_A3': v_prim,
        'cell_A': cellA,
        'vol_A3': float(abs(np.linalg.det(cellA))),
        'phys_fp': _physical_structure_fingerprint(cellA, syms, pos),
        'phys_geom': _physical_structure_geom(cellA, syms, pos),
    }


def _sealed_uma_host_3x3x3(host_uma):
    """FZ P0-2: 봉인 매니페스트 host.uma (prim_cell_A · a_conv_A) 로부터 순방향 UMA 3×3×3 고정 셀 기준을 도출한다."""
    cell3 = _cell(3)
    if not isinstance(host_uma, dict) or not _num(host_uma.get('a_conv_A')):
        raise ValueError(f'봉인 host.uma 격자 정보 누락/형식 오류: {host_uma!r}')
    a_uma = float(host_uma['a_conv_A'])
    if a_uma <= 0:
        raise ValueError(f'봉인 host.uma a_conv_A 는 양수여야 한다 ({a_uma!r})')
    prim = host_uma.get('prim_cell_A')
    if prim is not None:
        if (not isinstance(prim, (list, tuple)) or len(prim) != 3
                or not all(isinstance(r, (list, tuple)) and len(r) == 3 and all(_num(x) for x in r) for r in prim)):
            raise ValueError(f'봉인 host.uma.prim_cell_A 형식 오류: {prim!r}')
        a_from_prim = float(O.a_conv_from_prim(prim))
        v_prim = float(host_prim_volume(prim))
        if not (_num(a_from_prim) and a_from_prim > 0 and _num(v_prim) and v_prim > 0) or abs(a_uma - a_from_prim) > 1e-4:
            raise ValueError(f'봉인 host.uma a_conv_A({a_uma}) 와 prim_cell_A 유래 격자({a_from_prim}) 불일치')
    else:
        v_in = host_uma.get('V_prim_A3')
        v_prim = float(v_in) if _num(v_in) else (a_uma ** 3) / 4.0
        if v_prim <= 0 or abs((a_uma ** 3) / 4.0 - v_prim) > 1e-4:
            raise ValueError(f'봉인 host.uma a_conv_A({a_uma}) 와 V_prim_A3({v_prim}) 불일치')
    cellA = cell3.L * (a_uma / 4.0)
    return {
        'a_conv_A': a_uma,
        'V_prim_A3': v_prim,
        'cell_A': cellA,
        'vol_A3': float(abs(np.linalg.det(cellA))),
    }


def _cell_matches_dft_host(axes_A, dft_ref, *, cell_tol_A=5e-4, vol_rel_tol=5e-4):
    """FW P0-2: 실차원 셀(axes_A)이 봉인된 host.dft 3×3×3 기준 셀과 격자 벡터·길이·부피에서 일치하는지 검증한다."""
    if axes_A is None:
        return False, '실차원 셀 축(axes_A) 누락'
    try:
        A = np.asarray(axes_A, float)
    except (TypeError, ValueError):
        return False, '실차원 셀 축 형식 오류'
    if A.shape != (3, 3) or not np.isfinite(A).all():
        return False, '실차원 셀 축 모양 또는 비유한 값 오류'
    vol = abs(float(np.linalg.det(A)))
    if vol <= 1e-6:
        return False, '실차원 셀 부피가 비양수'
    A_ref = dft_ref['cell_A']
    v_ref = dft_ref['vol_A3']
    cdiff = float(np.max(np.abs(A - A_ref)))
    ldiff = float(np.max(np.abs(np.linalg.norm(A, axis=1) - np.linalg.norm(A_ref, axis=1))))
    vdiff = abs(vol - v_ref) / max(vol, v_ref)
    if cdiff > cell_tol_A or ldiff > cell_tol_A or vdiff > vol_rel_tol:
        return False, f'Δa={cdiff:.5f} Å · Δ|a|={ldiff:.5f} Å · ΔV/V={vdiff:.5f} (기대 V={v_ref:.4f} Å³)'
    return True, None


def _physical_structure_geom(axes, syms, pos):
    """단위 환산(Å) 실차원 셀 · 원소 · 직교좌표(Å) 직렬화 표현."""
    A = np.asarray(axes, float)
    P = np.asarray(pos, float)
    if (A.shape != (3, 3) or not np.isfinite(A).all() or abs(float(np.linalg.det(A))) < 1e-8
            or P.ndim != 2 or P.shape != (len(syms), 3) or not np.isfinite(P).all() or not len(syms)):
        return None
    return {
        'axes_A': [[float(x) for x in row] for row in A],
        'vol_A3': float(abs(np.linalg.det(A))),
        'symbols': [str(s) for s in syms],
        'positions_A': [[float(x) for x in row] for row in P],
    }


def _structures_physically_equivalent(g1, g2, *, cell_tol_A=1e-3, vol_rel_tol=1e-3, pos_tol_A=1e-5):
    """실차원 셀 크기(격자 벡터·길이·부피)를 먼저 확인한 뒤, 원소별 주기경계 최소 거리(<= pos_tol_A)로
    동종 원자 행 순열 및 주기 평행이동에 불변인 구조 동등성을 검증한다 (FT P0-3 + P2)."""
    if not isinstance(g1, dict) or not isinstance(g2, dict):
        return False, '실차원 구조 기하(dict) 누락'
    try:
        A1 = np.asarray(g1['axes_A'], float)
        A2 = np.asarray(g2['axes_A'], float)
        P1 = np.asarray(g1['positions_A'], float)
        P2 = np.asarray(g2['positions_A'], float)
        syms1 = [str(s) for s in g1['symbols']]
        syms2 = [str(s) for s in g2['symbols']]
    except (KeyError, TypeError, ValueError):
        return False, '실차원 구조 기하 필드 형식 오류'
    if (A1.shape != (3, 3) or A2.shape != (3, 3) or not (np.isfinite(A1).all() and np.isfinite(A2).all())
            or P1.ndim != 2 or P2.ndim != 2 or P1.shape != (len(syms1), 3) or P2.shape != (len(syms2), 3)
            or not (np.isfinite(P1).all() and np.isfinite(P2).all()) or not syms1 or len(syms1) != len(syms2)):
        return False, '실차원 구조 배열 모양 또는 비유한 값 오류'
    v1 = abs(float(np.linalg.det(A1)))
    v2 = abs(float(np.linalg.det(A2)))
    if v1 <= 1e-6 or v2 <= 1e-6:
        return False, '실차원 셀 부피가 비양수'
    for g_, v_ in ((g1, v1), (g2, v2)):
        if g_.get('vol_A3') is not None:
            if not _num(g_['vol_A3']) or abs(float(g_['vol_A3']) - v_) / max(v_, 1e-12) > vol_rel_tol:
                return False, f"실차원 셀 부피 선언({g_['vol_A3']!r}) ≠ 행렬식({v_:.4f} Å³)"
    max_cell_diff = float(np.max(np.abs(A1 - A2)))
    max_len_diff = float(np.max(np.abs(np.linalg.norm(A1, axis=1) - np.linalg.norm(A2, axis=1))))
    vol_rel_diff = abs(v1 - v2) / max(v1, v2)
    if max_cell_diff > cell_tol_A or max_len_diff > cell_tol_A or vol_rel_diff > vol_rel_tol:
        return False, f'실차원 셀 크기 불일치 (Δa={max_cell_diff:.5f} Å · Δ|a|={max_len_diff:.5f} Å · ΔV/V={vol_rel_diff:.5f})'
    comp1, comp2 = {}, {}
    idx1, idx2 = {}, {}
    for i, el in enumerate(syms1):
        comp1[el] = comp1.get(el, 0) + 1
        idx1.setdefault(el, []).append(i)
    for i, el in enumerate(syms2):
        comp2[el] = comp2.get(el, 0) + 1
        idx2.setdefault(el, []).append(i)
    if comp1 != comp2:
        return False, f'원소 조성 불일치 ({comp1} 대 {comp2})'
    inv1 = np.linalg.inv(A1)
    inv2 = np.linalg.inv(A2)
    sorted_els = sorted(comp1, key=lambda e: (comp1[e], e))
    rarest_el = sorted_els[0]
    ref1 = P1[idx1[rarest_el][0]]
    F1_all = (P1 - ref1) @ inv1
    F1_by_el = {el: F1_all[idx1[el]] for el in sorted_els}
    for j_ref in idx2[rarest_el]:
        ref2 = P2[j_ref]
        F2_all = (P2 - ref2) @ inv2
        matched_all = True
        worst_d = 0.0
        for el in sorted_els:
            F1e = F1_by_el[el]
            F2e = F2_all[idx2[el]]
            df = F1e[:, None, :] - F2e[None, :, :]
            df = df - np.rint(df)
            d_cart = df @ A1
            D = np.sqrt((d_cart * d_cart).sum(-1))
            j_best = np.argmin(D, axis=1)
            d_best = D[np.arange(len(F1e)), j_best]
            md = float(np.max(d_best))
            if md > pos_tol_A or len(set(j_best.tolist())) != len(F1e):
                matched_all = False
                break
            if md > worst_d:
                worst_d = md
        if matched_all:
            return True, worst_d
    return False, f'원소별 주기경계 최소 거리 불일치 (허용 {pos_tol_A:.1e} Å 초과)'


def _physical_structure_fingerprint(axes, syms, pos):
    """동종 원자 행 순열 및 주기 셀 평행이동에 불변인 실차원 물리 구조 지문 (조성·실차원 셀 Å·부피·상대 분수좌표)."""
    A = np.asarray(axes, float)
    if A.shape != (3, 3) or not np.isfinite(A).all() or abs(float(np.linalg.det(A))) < 1e-8:
        return None
    n0 = float(np.linalg.norm(A[0]))
    if n0 <= 1e-12:
        return None
    Ainv = np.linalg.inv(A)
    P = np.asarray(pos, float)
    if P.ndim != 2 or P.shape != (len(syms), 3) or not np.isfinite(P).all():
        return None
    fracs = P @ Ainv
    comp = {}
    by_sp = {}
    for el, f in zip(syms, fracs):
        comp[el] = comp.get(el, 0) + 1
        by_sp.setdefault(el, []).append(f)
    if not comp:
        return None
    rarest_el = min(sorted(comp), key=lambda e: (comp[e], e))
    best = None
    for f0 in by_sp[rarest_el]:
        cand = sorted((el, _wrap_frac4(f - f0)) for el, f in zip(syms, fracs))
        if best is None or cand < best:
            best = cand
    canon = {
        'nat': len(syms),
        'composition': sorted(comp.items()),
        'axes_A': [[round(float(x), 3) for x in row] for row in A],
        'vol_A3': round(abs(float(np.linalg.det(A))), 2),
        'sites': [[el, list(xyz)] for el, xyz in best],
    }
    return hashlib.sha256(json.dumps(canon, sort_keys=True, separators=(',', ':')).encode('utf-8')).hexdigest()


def _extract_pwscf_lineage(seg):
    """마지막 PWSCF 세그먼트에서 완전한 구조(nat · alat · vol · a(1..3) · tau nat행) · 밀도 계보를 추출한다."""
    mnat = re.search(r'number of atoms/cell\s*=\s*(\d+)', seg)
    nat = int(mnat.group(1)) if mnat else None
    mvol = re.search(r'unit-cell volume\s*=\s*([\d.]+)', seg)
    vol = float(mvol.group(1)) if mvol else None
    malat = re.search(r'lattice parameter \(alat\)\s*=\s*([\d.]+)', seg)
    alat = float(malat.group(1)) if malat else None
    axes_map = {}
    for m_ax in re.finditer(r'a\(([123])\)\s*=\s*\(\s*([^)]+)\)', seg):
        idx_a = int(m_ax.group(1))
        if idx_a not in axes_map:
            vec = _parse_3floats(m_ax.group(2))
            if vec is not None:
                axes_map[idx_a] = vec
    axes = [axes_map[1], axes_map[2], axes_map[3]] if set(axes_map) == {1, 2, 3} else None
    if axes is not None and abs(float(np.linalg.det(np.asarray(axes, float)))) < 1e-6:
        axes = None
    sites = re.findall(r'site\s+n\.\s+atom[\s\S]*?(?:\n\s*\n|\Z)', seg)
    tau = []
    tau_ok = False
    if sites:
        raw_tau = re.findall(
            r'^\s*(\d+)\s+([A-Z][a-z]?\d*)\s+tau\(\s*(\d+)\)\s*=\s*\(\s*([^)]+)\)',
            sites[0], re.M)
        if nat is not None and nat > 0 and len(raw_tau) == nat:
            parsed = []
            valid = True
            for exp_i, (i1, el, i2, coords) in enumerate(raw_tau, 1):
                vec = _parse_3floats(coords)
                if int(i1) != exp_i or int(i2) != exp_i or vec is None:
                    valid = False
                    break
                parsed.append([el, float(vec[0]), float(vec[1]), float(vec[2])])
            if valid:
                tau = parsed
                tau_ok = True
    fp = None
    geom = None
    ordered_fp = None
    comp = None
    if nat is not None and nat > 0 and alat is not None and alat > 0 and vol is not None and vol > 0 and axes is not None and tau_ok:
        axes_arr = np.asarray(axes, float)
        vol_calc = (float(alat) ** 3) * abs(float(np.linalg.det(axes_arr)))
        if abs(vol_calc - float(vol)) / max(float(vol), 1e-12) <= 1e-3:
            syms_t = [el for el, _, _, _ in tau]
            pos_t = [[x, y, z] for _, x, y, z in tau]
            comp = {}
            for el in syms_t:
                comp[el] = comp.get(el, 0) + 1
            scale_A = float(alat) * BOHR_TO_A
            axes_A = axes_arr * scale_A
            pos_A = np.asarray(pos_t, float) * scale_A
            fp = _physical_structure_fingerprint(axes_A, syms_t, pos_A)
            geom = _physical_structure_geom(axes_A, syms_t, pos_A)
            canon_ord = {
                'nat': nat,
                'alat': round(alat, 4),
                'vol': round(vol, 2),
                'axes': [[round(x, 6) for x in row] for row in axes],
                'tau': [[el, round(x, 6), round(y, 6), round(z, 6)] for el, x, y, z in tau],
            }
            ordered_fp = hashlib.sha256(json.dumps(canon_ord, sort_keys=True).encode('utf-8')).hexdigest()
    save_dirs = re.findall(r'Writing all to output data dir[ \t]+([^\r\n]+)', seg)
    save_dir = _norm_save_dir(save_dirs[-1]) if save_dirs else None
    read_m = (re.findall(r'The potential is recalculated from file\s*:[ \t]*(?:\r?\n[ \t]*)?([^\r\n]+)', seg)
              or re.findall(r'Reading data from directory\s*:[ \t]*(?:\r?\n[ \t]*)?([^\r\n]+)', seg))
    read_dir = _norm_save_dir(read_m[-1]) if read_m else None
    return {'nat': nat, 'vol_bohr3': vol, 'alat_bohr': alat, 'axes': axes, 'n_tau': len(tau), 'tau': tau,
            'composition': comp, 'structure_fingerprint': fp, 'structure_geometry': geom,
            'ordered_structure_fingerprint': ordered_fp, 'save_dir': save_dir, 'read_dir': read_dir}


def _parse_pwscf_k_tables(seg):
    """QE 7.4.1 머리말의 Cartesian ('cart. coord. in units 2pi/alat') 과 crystal ('cryst. coord.') k표를 분리 파싱한다."""
    mk = re.search(r'number of k points\s*=\s*\d+[^\n]*', seg)
    if not mk:
        return {'cart': None, 'cryst': None}
    lines = seg[mk.end():].splitlines()
    tables = {'cart': None, 'cryst': None}
    cur = None
    krow_re = re.compile(r'^\s*k\(\s*(\d+)\)\s*=\s*\(\s*([^)]+)\)\s*,\s*wk\s*=\s*(-?[\d.]+(?:[eEdD][+-]?\d+)?)')
    for ln in lines:
        if any(stop in ln for stop in ('End of self-consistent', 'End of band structure', 'bands (ev)')):
            break
        low = ln.lower()
        if 'cart. coord.' in low:
            if tables['cart'] is not None:
                raise ValueError('머리말에 cart. coord. k표가 중복 출현했다')
            tables['cart'] = []
            cur = 'cart'
            continue
        if 'cryst. coord.' in low:
            if tables['cryst'] is not None:
                raise ValueError('머리말에 cryst. coord. k표가 중복 출현했다')
            tables['cryst'] = []
            cur = 'cryst'
            continue
        m = krow_re.match(ln)
        if m:
            if cur is None:
                raise ValueError('표 머리말(cart. coord. / cryst. coord.) 없는 k점 행이 출현했다')
            vec = _parse_3floats(m.group(2))
            wk = float(m.group(3).replace('D', 'e').replace('d', 'e'))
            if vec is None or not math.isfinite(wk):
                raise ValueError(f'k점 행 파싱 실패: {ln.strip()!r}')
            tables[cur].append((int(m.group(1)), vec, wk))
        elif cur is not None and tables[cur]:
            cur = None
    return tables


def _parse_pwscf_band_blocks(seg):
    """마지막 PWSCF 세그먼트에서 k 점별 밴드 블록 [(chan, k_coord, [e...]), …] 을 읽는다."""
    blocks, lines, i, chan = [], seg.splitlines(), 0, 0
    while i < len(lines):
        if 'SPIN DOWN' in lines[i]:
            chan = 1
        if 'bands (ev)' in lines[i]:
            m_k = re.search(r'k\s*=\s*([^(]+?)(?:\(|bands)', lines[i])
            k_coord = _parse_3floats(m_k.group(1)) if m_k else None
            i += 1
            vals = []
            while i < len(lines):
                ln = lines[i].strip()
                if not ln:
                    if vals:
                        break
                    i += 1
                    continue
                try:
                    vals += [float(x) for x in ln.split()]
                except ValueError:
                    break
                i += 1
            if vals:
                blocks.append((chan, k_coord, vals))
        else:
            i += 1
    return blocks


def _canon_k_cryst(kr, tol=1e-5):
    """결정 k좌표를 역격자 정수 이동 제거 후 [0, 1) 로 정규화한다."""
    out = []
    for x in kr:
        v = float(x) - math.floor(float(x))
        if v < tol or abs(v - 1.0) < tol:
            v = 0.0
        out.append(v)
    return tuple(out)


def _torus_dist_inf(a, b):
    best = 0.0
    for x, y in zip(a, b):
        d = abs(x - y)
        d = min(d, 1.0 - d)
        if d > best:
            best = d
    return best


def _crystal_point_group(axes, tau, tol=1e-5):
    """셀 축 a(1..3) 와 원자 좌표 tau 에서 결정 점군 연산 S (분수좌표 f' = f @ S + t) 목록을 엄격 판정(QE accep=1e-5 · 일대일 대응)으로 구한다."""
    A = np.asarray(axes, float)
    M = A @ A.T
    Minv = np.linalg.inv(M)
    diag = np.diag(M)
    m_scale = float(np.max(np.abs(M)))
    lat_tol = max(float(tol), 1e-5)
    row_cands = []
    for i in range(3):
        bnds = [min(5, int(math.ceil(math.sqrt(max(0.0, diag[i] * Minv[j, j])) + 1e-6))) for j in range(3)]
        cands = []
        for u in itertools.product(*(range(-b, b + 1) for b in bnds)):
            if u == (0, 0, 0):
                continue
            uv = np.array(u, float)
            if abs(float(uv @ M @ uv) - diag[i]) <= lat_tol * diag[i]:
                cands.append(u)
        row_cands.append(cands)
    lattice_ops = []
    for r0 in row_cands[0]:
        u0 = np.array(r0, float)
        for r1 in row_cands[1]:
            u1 = np.array(r1, float)
            if abs(float(u0 @ M @ u1) - M[0, 1]) > lat_tol * m_scale:
                continue
            for r2 in row_cands[2]:
                u2 = np.array(r2, float)
                if abs(float(u0 @ M @ u2) - M[0, 2]) > lat_tol * m_scale:
                    continue
                if abs(float(u1 @ M @ u2) - M[1, 2]) > lat_tol * m_scale:
                    continue
                S = np.array([r0, r1, r2], dtype=int)
                if abs(int(round(float(np.linalg.det(S))))) == 1:
                    lattice_ops.append(S)
    if not tau:
        return [np.eye(3, dtype=int)]
    Ainv = np.linalg.inv(A)
    by_sp = {}
    for el, x, y, z in tau:
        f = (np.array([x, y, z], float) @ Ainv) % 1.0
        by_sp.setdefault(el, []).append(f)
    sp_arrs = {el: np.array(pts, float) for el, pts in by_sp.items()}
    sp_ordered = [sp_arrs[el] for el in sorted(sp_arrs, key=lambda el: len(sp_arrs[el]))]
    anchor_pts = sp_ordered[0]
    f0 = anchor_pts[0]
    pg = []
    for S in lattice_ops:
        f0S = f0 @ S
        ok_S = False
        for fj in anchor_pts:
            t = (fj - f0S) % 1.0
            all_match = True
            for pts in sp_ordered:
                mapped = (pts @ S + t) % 1.0
                diff = np.abs(mapped[:, None, :] - pts[None, :, :])
                diff = np.minimum(diff, 1.0 - diff)
                pairs = (diff.max(axis=2) <= tol)
                if not ((pairs.sum(axis=0) == 1).all() and (pairs.sum(axis=1) == 1).all()):
                    all_match = False
                    break
            if all_match:
                ok_S = True
                break
        if ok_S:
            pg.append(S)
    return pg or [np.eye(3, dtype=int)]


def _grid_preserved_ops(ops, grid, shift=(0, 0, 0)):
    n = np.array(grid, dtype=int)
    s = np.array(shift, dtype=int)
    keep, seen = [], set()
    for R in ops:
        Rt = np.asarray(R, dtype=int).T
        key = tuple(Rt.flatten().tolist())
        if key in seen:
            continue
        if any((int(n[j]) * int(Rt[d, j])) % int(n[d]) != 0 for d in range(3) for j in range(3)):
            continue
        if any(s):
            sh_vec = (s / (2.0 * n)) @ Rt - (s / (2.0 * n))
            if any(abs(sh_vec[j] * n[j] - round(sh_vec[j] * n[j])) > 1e-6 for j in range(3)):
                continue
        seen.add(key)
        keep.append(Rt)
    return keep


def _verify_kgrid_orbits(k_cryst_pts, expected_wsum, grid, shift, pg_ops):
    """역격자 정규화 k점 집합과 점별 다중도가 해당 구조의 대칭 궤도 분할(full+TR · spatial · TR · none)과 정확히 맞는지 검증한다."""
    n1, n2, n3 = grid
    ntot = n1 * n2 * n3
    q_map = {}
    for kr, wk in k_cryst_pts:
        idx = []
        for d in range(3):
            u = kr[d] * grid[d] - 0.5 * shift[d]
            iu = int(round(u))
            if abs(u - iu) > 1e-3:
                return False, f'k점 결정좌표 {kr} 이 목표 격자 {grid} (shift={shift}) 위에 있지 않다'
            idx.append(iu % grid[d])
        q = tuple(idx)
        if q in q_map:
            return False, f'목표 격자 {grid} 위 역격자 등가 중복 k점 {q}'
        mult_f = wk * ntot / expected_wsum
        m = int(round(mult_f))
        if m < 1 or abs(mult_f - m) > 1e-2:
            return False, f'k점 가중치 {wk} 이 목표 격자 {grid} 다중도와 맞지 않는다'
        if shift == (0, 0, 0) and q == (0, 0, 0) and m != 1:
            return False, f'Γ 점 가중치 {wk} (다중도 {mult_f:.2f}) ≠ 목표 격자 {grid} 의 기대 다중도 1'
        q_map[q] = m
    if sum(q_map.values()) != ntot:
        return False, f'k점 다중도 합 {sum(q_map.values())} ≠ 목표 격자 총점수 {ntot}'
    I3 = np.eye(3, dtype=int)
    modes = (
        ('full_tr', list(pg_ops) + [-R for R in pg_ops]),
        ('spatial', list(pg_ops)),
        ('tr_only', [I3, -I3]),
        ('none', [I3]),
    )
    full_pts = list(itertools.product(range(n1), range(n2), range(n3)))
    n_arr = np.array(grid, dtype=int)
    s_arr = np.array(shift, dtype=int)
    for mode_name, raw_H in modes:
        H = _grid_preserved_ops(raw_H, grid, shift)
        orbits, rep_of = {}, {}
        for g in full_pts:
            if g in rep_of:
                continue
            orb = set()
            for Rt in H:
                kv = ((np.array(g, float) + 0.5 * s_arr) / n_arr) @ Rt
                gp = tuple(int(round(kv[j] * grid[j] - 0.5 * shift[j])) % grid[j] for j in range(3))
                orb.add(gp)
            rep = min(orb)
            orbits[rep] = len(orb)
            for p in orb:
                rep_of[p] = rep
        if len(q_map) != len(orbits):
            continue
        seen_reps = set()
        match = True
        for q, m in q_map.items():
            rep = rep_of[q]
            if rep in seen_reps or orbits[rep] != m:
                match = False
                break
            seen_reps.add(rep)
        if match and len(seen_reps) == len(orbits):
            return True, mode_name
    return False, f'k점 고유 집합 또는 점별 다중도가 구조 대칭 궤도와 맞지 않는다 (격자 {grid} · 보고 {len(q_map)}점)'


def _validate_pwscf_gap(text, role=None, expected_nk=None, expected_nbnd=None,
                        expected_kgrid=None, expected_kpts=None, require_gamma=True,
                        expected_degauss_Ry=None, expected_kshift=(0, 0, 0)):
    """P0-3/P0-4/FK 엄격 PWSCF 출력 검증 뒤 원본 extract_gap.gap_from_text(seg) 를 호출한다 (b2o3 핀 보존)."""
    import extract_gap as XG
    seg = _last_pwscf_segment(text)
    if 'JOB DONE' not in seg:
        raise ValueError('마지막 Program PWSCF 실행에 JOB DONE 이 없다 — 미완결 출력')
    if re.search(r'convergence NOT achieved', seg):
        raise ValueError('SCF 미수렴 (convergence NOT achieved)')
    if re.search(r'Error in routine', seg):
        raise ValueError('QE 실행 오류 (Error in routine)')
    is_scf = ('convergence has been achieved' in seg) or ('End of self-consistent calculation' in seg)
    is_nscf = ('End of band structure calculation' in seg) or ('Band Structure Calculation' in seg)
    if role == 'scf':
        if 'convergence has been achieved' not in seg or is_nscf:
            raise ValueError('SCF 출력이 아니거나 수렴 (convergence has been achieved) 표시가 없다')
    elif role == 'nscf':
        if 'End of band structure calculation' not in seg or is_scf:
            raise ValueError('NSCF 출력이 아니거나 밴드 계산 종료 (End of band structure calculation) 표시가 없다')
    elif role is not None:
        raise ValueError(f"모르는 role {role!r} ('scf' 또는 'nscf')")
    else:
        if not (is_scf or is_nscf):
            raise ValueError('계산 완료 표시 (End of band structure / convergence has been achieved) 가 없다')
    calc_type = 'nscf' if (is_nscf and not is_scf) else ('scf' if (is_scf and not is_nscf) else 'ambiguous')
    ms = re.search(r'number of Kohn-Sham states\s*=\s*(\d+)', seg)
    if not ms:
        raise ValueError('number of Kohn-Sham states (nbnd) 를 못 읽었다')
    nbnd = int(ms.group(1))
    if expected_nbnd is not None and nbnd != expected_nbnd:
        raise ValueError(f'선언된 nbnd {nbnd} ≠ 기대 {expected_nbnd}')
    mk = re.search(r'number of k points\s*=\s*(\d+)([^\n]*)', seg)
    if not mk:
        raise ValueError('number of k points 를 못 읽었다 — 미완결 또는 비정상 출력')
    nk_declared = int(mk.group(1))
    if nk_declared <= 0:
        raise ValueError(f'선언된 k점 수가 양수가 아니다 ({nk_declared})')
    if expected_nk is not None and nk_declared != expected_nk:
        raise ValueError(f'선언된 k점 수 {nk_declared} ≠ 기대 {expected_nk}')
    kline_tail = mk.group(2).lower()
    smearing = ('smearing' in kline_tail) or ('the Fermi energy is' in seg)
    gaussian_smearing = ('gaussian' in kline_tail and 'smearing' in kline_tail
                         and bool(re.search(r'the Fermi energy is\s+-?[\d.]+', seg)))
    if role == 'scf':
        if not gaussian_smearing:
            raise ValueError('SCF 출력에 Gaussian smearing 또는 Fermi 에너지 표시가 없다 (금속 지킴 조건 불충족)')
        if expected_degauss_Ry is not None:
            mw = re.search(r'width\s*\(ry\)\s*=\s*([\d.]+)', kline_tail)
            if not mw or abs(float(mw.group(1)) - float(expected_degauss_Ry)) > 1e-5:
                raise ValueError(f"SCF Gaussian smearing 폭 {mw.group(1) if mw else None!r} ≠ 기대 {expected_degauss_Ry}")
    if role == 'nscf':
        if smearing:
            raise ValueError('nscf 가 고정 점유 (fixed) 가 아니라 smearing 출력이다')
        if not re.search(r'highest occupied, lowest unoccupied level \(ev\):\s*(-?[\d.]+)\s+(-?[\d.]+)', seg):
            raise ValueError('고정 점유 nscf 출력에 QE HOMO/LUMO 줄이 없다 (calculation=bands 또는 비정상 nscf)')
    spin = 'SPIN UP' in seg
    lineage = _extract_pwscf_lineage(seg)
    ktables = _parse_pwscf_k_tables(seg)
    cart_rows = ktables['cart']
    cryst_rows = ktables['cryst']
    if cart_rows is None:
        raise ValueError('머리말 Cartesian k점 표 (cart. coord. in units 2pi/alat) 가 없다')
    expected_wsum = 1.0 if spin else 2.0

    def _check_ktable(name, rows):
        if len(rows) != nk_declared:
            raise ValueError(f'머리말 {name} k점 목록 {len(rows)} 개 ≠ 선언된 k점 수 {nk_declared}')
        if [r[0] for r in rows] != list(range(1, nk_declared + 1)):
            raise ValueError(f'머리말 {name} k점 번호가 1..{nk_declared} 순서가 아니다')
        if any(r[2] <= 0 or not math.isfinite(r[2]) for r in rows):
            raise ValueError(f'머리말 {name} k점 가중치 wk 가 양수가 아니다')
        wsum = sum(r[2] for r in rows)
        if abs(wsum - expected_wsum) > 1e-2:
            raise ValueError(f'머리말 {name} k점 가중치 합 {wsum:.6f} ≠ 기대 {expected_wsum:.1f}')
        for a in range(len(rows)):
            for b in range(a + 1, len(rows)):
                if max(abs(rows[a][1][d] - rows[b][1][d]) for d in range(3)) <= 1e-5:
                    raise ValueError(f'머리말 {name} k점 목록에 중복 k좌표가 있다 ({rows[a][0]}, {rows[b][0]})')

    _check_ktable('cart', cart_rows)
    A_mat = np.asarray(lineage['axes'], float) if lineage['axes'] is not None else None
    if cryst_rows is not None:
        _check_ktable('cryst', cryst_rows)
        for (_, kc, wc), (_, kr, wr) in zip(cart_rows, cryst_rows):
            if abs(wc - wr) > 1e-5:
                raise ValueError(f'cart/cryst k표 가중치 불일치 ({wc} 대 {wr})')
            if A_mat is not None:
                kc_to_cr = np.asarray(kc, float) @ A_mat.T
                if float(np.max(np.abs(kc_to_cr - np.asarray(kr, float)))) > 1e-3:
                    raise ValueError(f'cart↔cryst k좌표 변환 불일치 ({kc} → {kc_to_cr.tolist()} 대 {kr})')
    if require_gamma and not any(max(abs(c) for c in kc) <= 1e-5 for _, kc, _ in cart_rows):
        raise ValueError('머리말 k점 목록에 Γ (0, 0, 0) 이 없다 — Γ 중심 자동 격자가 아니다')
    k_cryst_pts = None
    if cryst_rows is not None:
        k_cryst_pts = [(kr, wr) for _, kr, wr in cryst_rows]
    elif A_mat is not None:
        k_cryst_pts = [((np.asarray(kc, float) @ A_mat.T).tolist(), wc) for _, kc, wc in cart_rows]
    if k_cryst_pts is not None:
        canon_cryst = [_canon_k_cryst(kr) for kr, _ in k_cryst_pts]
        for a in range(len(canon_cryst)):
            for b in range(a + 1, len(canon_cryst)):
                if _torus_dist_inf(canon_cryst[a], canon_cryst[b]) <= 1e-4:
                    raise ValueError(f'역격자 등가 중복 k점이 있다 (k({a + 1})={k_cryst_pts[a][0]} ≡ k({b + 1})={k_cryst_pts[b][0]} mod 1)')
    if expected_kshift is None:
        expected_kshift = (0, 0, 0)
    if len(expected_kshift) != 3 or any(isinstance(s_, bool) or not isinstance(s_, int) or s_ not in (0, 1) for s_ in expected_kshift):
        raise ValueError(f'expected_kshift 형식 오류: {expected_kshift!r}')
    if expected_kgrid is not None:
        if len(expected_kgrid) != 3 or any(isinstance(n, bool) or not isinstance(n, int) or n <= 0 for n in expected_kgrid):
            raise ValueError(f'expected_kgrid 형식 오류: {expected_kgrid!r}')
        if k_cryst_pts is None or A_mat is None:
            raise ValueError('목표 k격자 검증에 필요한 셀 축 a(1..3) 가 없다')
        pg_ops = [np.eye(3, dtype=int)] if re.search(r'No symmetry found', seg) else _crystal_point_group(A_mat, lineage.get('tau'))
        ok_grid, grid_msg = _verify_kgrid_orbits(k_cryst_pts, expected_wsum, tuple(expected_kgrid), tuple(expected_kshift), pg_ops)
        if not ok_grid:
            raise ValueError(grid_msg)
    elif require_gamma and k_cryst_pts is not None and A_mat is not None:
        gamma_ws = [wk for kr, wk in k_cryst_pts if _torus_dist_inf(_canon_k_cryst(kr), (0.0, 0.0, 0.0)) <= 1e-4]
        if gamma_ws:
            ntot_f = expected_wsum / gamma_ws[0]
            ntot_i = int(round(ntot_f))
            if ntot_i < 1 or abs(ntot_f - ntot_i) > 1e-2 * max(1, ntot_i):
                raise ValueError(f'Γ 점 가중치 {gamma_ws[0]} 가 정수 총격자 크기와 맞지 않는다 ({ntot_f:.4f})')
            pg_ops = [np.eye(3, dtype=int)] if re.search(r'No symmetry found', seg) else _crystal_point_group(A_mat, lineage.get('tau'))
            matched_any = False
            divs = [d for d in range(1, ntot_i + 1) if ntot_i % d == 0]
            for n1 in divs:
                rem = ntot_i // n1
                for n2 in divs:
                    if rem % n2 != 0:
                        continue
                    n3 = rem // n2
                    g_cand = (n1, n2, n3)
                    if any(abs(kr[d] * g_cand[d] - round(kr[d] * g_cand[d])) > 1e-3 for kr, _ in k_cryst_pts for d in range(3)):
                        continue
                    ok_g, _ = _verify_kgrid_orbits(k_cryst_pts, expected_wsum, g_cand, (0, 0, 0), pg_ops)
                    if ok_g:
                        matched_any = True
                        break
                if matched_any:
                    break
            if not matched_any:
                raise ValueError(f'k점 집합 또는 점별 다중도가 Γ 가중치 기준 어떤 자동 격자(총 {ntot_i}점)의 대칭 궤도와도 맞지 않는다')
    if expected_kpts is not None:
        if len(expected_kpts) != nk_declared:
            raise ValueError(f'선언 k점 수 {nk_declared} ≠ 기대 k점 목록 길이 {len(expected_kpts)}')
        for j, (exp_k, (_, got_k, _)) in enumerate(zip(expected_kpts, cart_rows), 1):
            if max(abs(float(exp_k[d]) - got_k[d]) for d in range(3)) > 1e-3:
                raise ValueError(f'k({j}) 좌표 {got_k} ≠ 기대 {list(exp_k)}')
    blocks = _parse_pwscf_band_blocks(seg)
    if not blocks:
        raise ValueError("밴드 블록을 못 찾았다 — 출력에 'bands (ev)' 가 있는지 확인할 것")
    expected_blocks = (2 * nk_declared) if spin else nk_declared
    if len(blocks) != expected_blocks:
        raise ValueError(f'읽은 밴드 k-블록 수 {len(blocks)} ≠ 선언된 k점 블록 수 {expected_blocks} — 잘린 출력')
    bad_len = [(idx_, len(e)) for idx_, (_, _, e) in enumerate(blocks) if len(e) != nbnd]
    if bad_len:
        raise ValueError(f'밴드 수 불일치 (k-블록 {bad_len[:3]} · 선언 nbnd={nbnd}) — 잘린 밴드 블록')
    nonfinite_eig = [(idx_, val_) for idx_, (_, _, e) in enumerate(blocks) for val_ in e if not math.isfinite(val_)]
    if nonfinite_eig:
        raise ValueError(f'밴드 고유값에 비유한 값(NaN/Inf)이 있다 (k-블록 #{nonfinite_eig[0][0] + 1}: {nonfinite_eig[0][1]!r})')
    channels = (0, 1) if spin else (0,)
    for ch in channels:
        ch_blocks = [b for b in blocks if b[0] == ch]
        if len(ch_blocks) != nk_declared:
            raise ValueError(f'스핀 채널 {ch} 밴드 블록 수 {len(ch_blocks)} ≠ 선언된 k점 수 {nk_declared}')
        for j, ((_, k_hdr, _), (_, k_blk, _)) in enumerate(zip(cart_rows, ch_blocks), 1):
            if k_blk is None or max(abs(k_blk[d] - k_hdr[d]) for d in range(3)) > 1e-3:
                raise ValueError(f'밴드 블록 #{j} k좌표 {k_blk} ≠ 머리말 k({j}) {k_hdr}')
    res = XG.gap_from_text(seg)
    for k_f in ('vbm', 'cbm', 'gap', 'nelec'):
        if not _num(res.get(k_f)):
            raise ValueError(f'추출된 {k_f} 값이 유한하지 않다: {res.get(k_f)!r}')
    if not _num(res['cbm'] - res['vbm']):
        raise ValueError('추출된 CBM − VBM 차이가 유한하지 않다')
    for k_q in ('qe_homo', 'qe_lumo'):
        if res.get(k_q) is not None and not _num(res.get(k_q)):
            raise ValueError(f'추출된 {k_q} 값이 유한하지 않다: {res.get(k_q)!r}')
    res.update({'nk_declared': nk_declared, 'calc_type': calc_type, 'smearing': smearing,
                'has_cryst_ktable': cryst_rows is not None, **lineage})
    return res


def gap_record(scf_text, nscf_text, expected_nk_nscf=None, expected_nbnd_nscf=None,
               expected_kgrid_nscf=None, expected_kpts_nscf=None, expected_degauss_scf=None, *,
               expected_kshift_nscf=None, scf_cwd=None, nscf_cwd=None, manifest=None):
    """띠틈 (eV): 고정 점유 nscf 의 VBM/CBM 만 · 금속 지킴 = SCF (gaussian 0.005) 고유값으로 띠 겹침을 먼저 본다 ·
    겹치면 'metallic' 표지 · gap = max(0, CBM − VBM) (음수를 안 낸다).
    P0-3/P0-4/FK: 마지막 Program PWSCF · JOB DONE · SCF Gaussian smearing 수렴(카드 기본폭 0.005 Ry) ·
    NSCF 고정점유 완결 · 고유값 전 성분 유한성 · 역격자 정규화 중복 k점/격자/구조 대칭 다중도 일치 ·
    완전 구조 지문 필수 · 작업 디렉터리 기준 상대/절대 밀도 저장 계보 검증."""
    if manifest is not None:
        verify_sealed(manifest)
        mqe = manifest['qe']
        if expected_kgrid_nscf is None:
            expected_kgrid_nscf = tuple(mqe['e4_nscf_k'])
        if expected_kshift_nscf is None:
            expected_kshift_nscf = tuple(mqe['e4_nscf_shift'])
        if expected_degauss_scf is None:
            expected_degauss_scf = float(mqe['degauss_Ry'])
    if expected_degauss_scf is None:
        expected_degauss_scf = QE['degauss_Ry']
    if expected_kshift_nscf is None:
        expected_kshift_nscf = tuple(QE['e4_nscf_shift'])
    try:
        gs = _validate_pwscf_gap(scf_text, role='scf', expected_degauss_Ry=expected_degauss_scf)
        gn = _validate_pwscf_gap(nscf_text, role='nscf', expected_nk=expected_nk_nscf,
                                 expected_nbnd=expected_nbnd_nscf, expected_kgrid=expected_kgrid_nscf,
                                 expected_kpts=expected_kpts_nscf, expected_kshift=expected_kshift_nscf,
                                 require_gamma=(tuple(expected_kshift_nscf) == (0, 0, 0)))
    except ValueError as e:
        return failed(f'띠 읽기 실패: {e}', 'eV')
    if gn['verdict'].startswith('⛔'):
        return failed(f"nscf 판독 무효: {gn['verdict']}", 'eV')
    if abs(gs['nelec'] - gn['nelec']) > 1e-6:
        return failed(f"SCF↔NSCF 전자 수 불일치 ({gs['nelec']} 대 {gn['nelec']})", 'eV')
    if gs.get('nat') is None or gn.get('nat') is None or gs['nat'] != gn['nat']:
        return failed(f"SCF↔NSCF 원자 수 계보 누락 또는 불일치 ({gs.get('nat')} 대 {gn.get('nat')})", 'eV')
    if gs.get('vol_bohr3') is None or gn.get('vol_bohr3') is None or abs(gs['vol_bohr3'] - gn['vol_bohr3']) > 1e-2:
        return failed(f"SCF↔NSCF 셀 부피 계보 누락 또는 불일치 ({gs.get('vol_bohr3')} 대 {gn.get('vol_bohr3')})", 'eV')
    if not gs.get('structure_fingerprint') or not gn.get('structure_fingerprint'):
        return failed('SCF 또는 NSCF 출력에 완전한 구조표(셀 축 a(1..3) · nat개 원자 좌표 tau)가 없다', 'eV')
    if gs['structure_fingerprint'] != gn['structure_fingerprint']:
        return failed('SCF↔NSCF 구조 지문 (격자/원자 좌표) 불일치', 'eV')
    if gs.get('ordered_structure_fingerprint') != gn.get('ordered_structure_fingerprint'):
        return failed('SCF↔NSCF 원자 순서/격자 계보 불일치', 'eV')
    gs_raw, gn_raw = gs.get('save_dir'), gn.get('read_dir')
    if not gs_raw or not gn_raw:
        return failed(f'SCF↔NSCF 밀도 저장 계보 누락 (SCF={gs_raw!r} · NSCF={gn_raw!r})', 'eV')
    if (scf_cwd is not None) != (nscf_cwd is not None) and (not _is_abs_qe_path(gs_raw) or not _is_abs_qe_path(gn_raw)):
        return failed('한쪽 작업 디렉터리만 제공되어 상대 저장 경로를 확인할 수 없다', 'eV')
    try:
        gs_dir = _norm_save_dir(gs_raw, scf_cwd)
        gn_dir = _norm_save_dir(gn_raw, nscf_cwd)
    except ValueError as e:
        return failed(f'SCF↔NSCF 저장 경로 정규화 실패: {e}', 'eV')
    if _is_abs_qe_path(gs_dir) != _is_abs_qe_path(gn_dir):
        return failed(f'SCF↔NSCF 저장 경로 기준 불일치 (상대 대 절대: SCF={gs_dir!r} · NSCF={gn_dir!r})', 'eV')
    if gs_dir != gn_dir:
        return failed(f'SCF↔NSCF 밀도 저장 계보 불일치 (SCF={gs_dir!r} · NSCF={gn_dir!r})', 'eV')
    if not all(_num(x) for x in (gs.get('vbm'), gs.get('cbm'), gs.get('gap'), gn.get('vbm'), gn.get('cbm'), gn.get('gap'))):
        return failed('SCF 또는 NSCF 의 VBM/CBM/gap 값이 유한하지 않다', 'eV')
    gs['gap'] = float(_dec_sub(gs['cbm'], gs['vbm']))
    gn['gap'] = float(_dec_sub(gn['cbm'], gn['vbm']))
    metal = gs['gap'] <= 0 or gn['gap'] <= 0
    meta = {'vbm_eV': gn['vbm'], 'cbm_eV': gn['cbm'], 'raw_cbm_minus_vbm_eV': gn['gap'], 'scf_cbm_minus_vbm_eV': gs['gap'],
            'nk_nscf': gn['nk'], 'nk_scf': gs['nk'], 'nbnd_nscf': gn['nbnd'], 'lineage_dir': gn_dir,
            'structure_fingerprint': gn['structure_fingerprint'],
            'structure_geometry': gn['structure_geometry'],
            'composition': gn['composition'],
            'scf_sha256': hashlib.sha256(scf_text.encode('utf-8')).hexdigest(),
            'nscf_sha256': hashlib.sha256(nscf_text.encode('utf-8')).hexdigest()}
    g = max(0.0, gn['gap'])
    return flagged(g, 'eV', ['metallic'], **meta) if metal else ok(g, 'eV', **meta)


DOPED_PROVENANCE_KEYS = (
    'site', 'structure_fingerprint', 'structure_geometry', 'lineage_dir', 'scf_sha256', 'nscf_sha256',
    'source_sha256', 'orbit_id', 'geometry_hash', 'g0_parent', 'source', 'source_path',
    'composition', 'raw_cbm_minus_vbm_eV', 'scf_cbm_minus_vbm_eV',
    'e4_manifest_sha256', 'e4_kgrid', 'e4_kshift', 'e4_degauss_Ry',
    'e4_gap_eV', 'e4_status', 'e4_flags', 'e4_site', 'e4_g0_parent',
    'e4_geometry_hash', 'e4_orbit_id', 'e4_provenance_sha256',
)


def _canon_geom_payload(geom):
    if not isinstance(geom, dict):
        return None
    try:
        axes = [[round(float(x), 8) for x in row] for row in geom['axes_A']]
        pos = [[round(float(x), 8) for x in row] for row in geom['positions_A']]
        syms = [str(s) for s in geom['symbols']]
        vol = round(float(geom['vol_A3']), 6) if _num(geom.get('vol_A3')) else None
    except (KeyError, TypeError, ValueError):
        return None
    return {'axes_A': axes, 'vol_A3': vol, 'symbols': syms, 'positions_A': pos}


def _dec_canon_str(x):
    return str(_to_dec(x).normalize()) if _num(x) else None


def _e4_raw_gap_dec(obj):
    """FW P0-3: 검증된 E4 기록의 원고유값(raw_cbm_minus_vbm_eV 또는 e4_gap_eV)에서 정확한 십진 띠틈을 산출한다."""
    if not isinstance(obj, dict):
        return None
    if _num(obj.get('raw_cbm_minus_vbm_eV')):
        return max(Decimal('0'), _to_dec(obj['raw_cbm_minus_vbm_eV']))
    if _num(obj.get('e4_gap_eV')):
        return _to_dec(obj['e4_gap_eV'])
    return None


def _e4_provenance_digest(rec, *, manifest_sha256, kgrid, kshift, degauss_Ry,
                          e4_site=None, e4_g0_parent=None, e4_geometry_hash=None, e4_orbit_id=None):
    payload = {
        'e4_manifest_sha256': manifest_sha256,
        'e4_kgrid': list(kgrid),
        'e4_kshift': list(kshift),
        'e4_degauss_Ry': round(float(degauss_Ry), 8),
        'scf_sha256': rec.get('scf_sha256'),
        'nscf_sha256': rec.get('nscf_sha256'),
        'structure_fingerprint': rec.get('structure_fingerprint'),
        'structure_geometry': _canon_geom_payload(rec.get('structure_geometry')),
        'composition': sorted((rec.get('composition') or {}).items()),
        'raw_cbm_minus_vbm_eV': _dec_canon_str(rec.get('raw_cbm_minus_vbm_eV')),
        'scf_cbm_minus_vbm_eV': _dec_canon_str(rec.get('scf_cbm_minus_vbm_eV')),
        'e4_status': rec.get('e4_status'),
        'e4_gap_eV': _dec_canon_str(rec.get('e4_gap_eV')),
        'e4_flags': list(rec.get('e4_flags') or ()),
        'e4_site': e4_site,
        'e4_g0_parent': e4_g0_parent,
        'e4_geometry_hash': e4_geometry_hash,
        'e4_orbit_id': e4_orbit_id,
    }
    return hashlib.sha256(_canon_json(payload)).hexdigest()


def _dgap_provenance_digest(res, und_ref):
    payload = {
        'status': res.get('status'),
        'value': _dec_canon_str(res.get('value')),
        'flags': list(res.get('flags') or ()),
        'site': res.get('site'),
        'g0_parent': res.get('g0_parent'),
        'geometry_hash': res.get('geometry_hash'),
        'orbit_id': res.get('orbit_id'),
        'doped_e4_provenance_sha256': res.get('e4_provenance_sha256'),
        'undoped_e4_provenance_sha256': (und_ref or {}).get('e4_provenance_sha256'),
    }
    return hashlib.sha256(_canon_json(payload)).hexdigest()


def e4_gap_record(scf_text, nscf_text, manifest, *, expected_nk_nscf=None, expected_nbnd_nscf=None,
                  expected_kpts_nscf=None, scf_cwd=None, nscf_cwd=None,
                  site=None, geometry_hash=None, orbit_id=None, g0_parent=None):
    """생산 E4 판독 진입점 — 봉인된 매니페스트(필수)의 카드 격자(4×4×4)·이동(0,0,0)·Gaussian 폭(0.005 Ry)을 강제하고
    봉인 SHA·원출력·물리 구조 지문 무결성 증명을 기록한다."""
    if not isinstance(manifest, dict):
        raise ReadoutRefused('생산 E4 판독은 봉인된 매니페스트가 필수다 (manifest=None 또는 비-dict 거부)')
    m_sha = verify_sealed(manifest)
    rec = gap_record(scf_text, nscf_text, expected_nk_nscf=expected_nk_nscf,
                     expected_nbnd_nscf=expected_nbnd_nscf, expected_kpts_nscf=expected_kpts_nscf,
                     scf_cwd=scf_cwd, nscf_cwd=nscf_cwd, manifest=manifest)
    if rec['status'] in ('ok', 'flagged'):
        mqe = manifest['qe']
        kgrid = list(mqe['e4_nscf_k'])
        kshift = list(mqe['e4_nscf_shift'])
        dg_ry = float(mqe['degauss_Ry'])
        rec['e4_manifest_sha256'] = m_sha
        rec['e4_kgrid'] = kgrid
        rec['e4_kshift'] = kshift
        rec['e4_degauss_Ry'] = dg_ry
        rec['e4_gap_eV'] = float(rec['value'])
        rec['e4_status'] = rec['status']
        rec['e4_flags'] = list(rec.get('flags') or ())
        for k_, e4k_, v_ in (('site', 'e4_site', site), ('geometry_hash', 'e4_geometry_hash', geometry_hash),
                             ('orbit_id', 'e4_orbit_id', orbit_id), ('g0_parent', 'e4_g0_parent', g0_parent)):
            if v_ is not None:
                rec[k_] = v_
                rec[e4k_] = v_
        rec['e4_provenance_sha256'] = _e4_provenance_digest(
            rec, manifest_sha256=m_sha, kgrid=kgrid, kshift=kshift, degauss_Ry=dg_ry,
            e4_site=site, e4_g0_parent=g0_parent, e4_geometry_hash=geometry_hash, e4_orbit_id=orbit_id,
        )
    return rec


def dgap_record(g_doped, g_undoped, *, site=None, geometry_hash=None, orbit_id=None, g0_parent=None):
    """Δgap = gap(도핑 셀) − gap(같은 셀 무도핑) — metallic 표지와 도핑 쪽 출처(site·지문·원출력·G0 부모)를 보존하고 무도핑 기준 출처는 분리 저장한다."""
    res = sub(g_doped, g_undoped)
    if res['status'] in ('ok', 'flagged'):
        for k_ in DOPED_PROVENANCE_KEYS:
            if g_doped.get(k_) is not None:
                res[k_] = g_doped[k_]
        for k_, v_ in (('site', site), ('geometry_hash', geometry_hash), ('orbit_id', orbit_id), ('g0_parent', g0_parent)):
            if v_ is not None:
                if res.get(k_) is not None and res[k_] != v_:
                    raise ValueError(f'dgap_record {k_} ({v_!r}) ≠ 도핑 입력 {k_} ({res[k_]!r})')
                res[k_] = v_
        und_ref = {k_: g_undoped[k_] for k_ in DOPED_PROVENANCE_KEYS if g_undoped.get(k_) is not None}
        if und_ref:
            res['undoped_reference'] = und_ref
        if res.get('e4_provenance_sha256') is not None and und_ref.get('e4_provenance_sha256') is not None:
            res['dgap_provenance_sha256'] = _dgap_provenance_digest(res, und_ref)
    return res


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


def _estimate_a_conv_from_smap(pu, smap_norm, cell3, a_conv_hint=None, cell_A=None):
    """진단용 4a–8c 최근접 결합 길이 기반 격자 추정 (GC P0: cell_A 제공 시 최소 이미지 거리 사용 · 유효 쌍 없으면 None)."""
    if a_conv_hint is not None and _num(a_conv_hint) and float(a_conv_hint) > 0:
        return float(a_conv_hint)
    ideal_u = np.array([cell3.sub[k][i] for k, i in smap_norm], float)
    idx_4a = [n for n, (k, _) in enumerate(smap_norm) if k == '4a']
    idx_8c = [n for n, (k, _) in enumerate(smap_norm) if k == '8c']
    if idx_4a and idx_8c:
        invL = np.linalg.inv(cell3.L)
        du = ideal_u[idx_4a][:, None, :] - ideal_u[idx_8c][None, :, :]
        dfu = du @ invL
        dfu = dfu - np.rint(dfu)
        d_int = np.linalg.norm(dfu @ cell3.L, axis=2)
        ii, jj = np.where(np.abs(d_int - math.sqrt(3.0)) < 1e-6)
        if len(ii):
            diff_pos = pu[np.array(idx_4a)[ii]] - pu[np.array(idx_8c)[jj]]
            if cell_A is not None:
                c_arr = np.asarray(cell_A, float)
                if c_arr.shape == (3, 3) and np.isfinite(c_arr).all() and abs(float(np.linalg.det(c_arr))) > 1e-6:
                    r_real = _mic_dist(c_arr, diff_pos)
                else:
                    r_real = np.linalg.norm(diff_pos, axis=1)
            else:
                r_real = np.linalg.norm(diff_pos, axis=1)
            ok_r = r_real[(r_real > 1.0) & (r_real < 4.0)]
            if len(ok_r):
                a_est = float(np.median(ok_r)) * 4.0 / math.sqrt(3.0)
                if 4.0 <= a_est <= 8.0:
                    return a_est
    return None


def _align_positions_to_smap(pu, smap_norm, cell3, a_conv_hint=None, cell_A=None):
    ideal_u = np.array([cell3.sub[k][i] for k, i in smap_norm], float)
    if cell_A is not None:
        cellA = np.asarray(cell_A, float)
        if a_conv_hint is not None and _num(a_conv_hint) and float(a_conv_hint) > 0:
            a_c = float(a_conv_hint)
        else:
            a_c = (4.0 * abs(float(np.linalg.det(cellA))) / 27.0) ** (1.0 / 3.0)
        ideal_A = (ideal_u @ np.linalg.inv(cell3.L)) @ cellA
    else:
        a_est = _estimate_a_conv_from_smap(pu, smap_norm, cell3, a_conv_hint=a_conv_hint)
        a_c = a_est if a_est is not None else (4.0 * O.V_PRIM_DFT) ** (1.0 / 3.0)
        cellA = cell3.L * (a_c / 4.0)
        ideal_A = ideal_u * (a_c / 4.0)
    inv_cell = np.linalg.inv(cellA)
    df = (pu - ideal_A) @ inv_cell
    ang = np.angle(np.mean(np.exp(2j * np.pi * df), axis=0)) / (2.0 * np.pi)
    df_c = (df - ang) - np.rint(df - ang)
    shift_f = ang + np.median(df_c, axis=0)
    pu_aligned = pu - shift_f @ cellA
    return a_c, cellA, ideal_A, pu_aligned


def _check_positions_smap_match(pu, smap_norm, cell3, a_conv_hint=None, tol_A=1.2, cell_A=None):
    """원자 좌표가 자리표 smap 의 이상 구조와 일치하는지 봉인 셀 최소 이미지로 확인한다 (원자 행 교환·가짜 좌표 차단)."""
    a_c, cellA, ideal_A, pu_aligned = _align_positions_to_smap(pu, smap_norm, cell3, a_conv_hint=a_conv_hint, cell_A=cell_A)
    dists = _mic_dist(cellA, pu_aligned - ideal_A)
    max_d = float(dists.max()) if len(dists) else 0.0
    if max_d > tol_A:
        bad_i = int(np.argmax(dists))
        raise ValueError(f'원자 #{bad_i} 좌표가 자리표 {smap_norm[bad_i]} 와 {max_d:.2f} Å 어긋난다 (> {tol_A} Å) — 원자 순서/좌표/자리표 불일치')
    return a_c, cellA, pu_aligned


_FAM_CACHE = {}


def _fam_cached(cell3, kind, k_v, anion=False):
    key = (cell3.n, kind, int(k_v), bool(anion))
    if key not in _FAM_CACHE:
        _FAM_CACHE[key] = O.Family(cell3, kind, int(k_v), anion=bool(anion))
    return _FAM_CACHE[key]


def _g0_role_orbit(cell3, syms, smap_norm, vac_norm):
    """G0 구조의 실제 점유 Wyckoff 자리에서 정규 궤도 ID 와 고정 도펀트 기준(원점 정렬) X·V 를 직접 산출한다."""
    dop_typed = tuple(sorted((sym, site) for sym, site in zip(syms, smap_norm) if sym not in ('Li', 'S')))
    if not dop_typed and not vac_norm:
        return {'fam': None, 'x': (), 'v': (), 'orbit_id': 'undoped', 'dop_typed': (), 'primary': None}
    by_el = {}
    for sym, site in dop_typed:
        by_el.setdefault(sym, []).append(site)
    if set(by_el) == {'Se'} and len(by_el['Se']) == 1 and by_el['Se'][0][0] == '4a' and len(vac_norm) == 0:
        fam = _fam_cached(cell3, '4a', 0, False)
        return {'fam': fam, 'x': (), 'v': (), 'orbit_id': fam.orbit_id((), ()),
                'dop_typed': dop_typed, 'primary': by_el['Se'][0]}

    def _map_to_origin(primary_site):
        pkind, pidx = primary_site
        p0 = cell3.sub[pkind][0]
        pd = cell3.sub[pkind][pidx]
        invert = (pkind == '8c' and pidx >= cell3.n_s)

        def _xf(kind, idx):
            pt = cell3.sub[kind][idx]
            mapped = (p0 - (pt - pd)) if invert else (pt + (p0 - pd))
            return cell3.index(kind, mapped)

        return _xf

    if set(by_el) == {'Cu', 'I'} and len(by_el['Cu']) == 1 and len(by_el['I']) == 1:
        cu_s, i_s = by_el['Cu'][0], by_el['I'][0]
        xf = _map_to_origin(cu_s)
        x_c = (xf('4a', i_s[1]),)
        v_c = tuple(sorted(xf('8c', idx) for _, idx in vac_norm))
        fam = _fam_cached(cell3, '8c', len(v_c), True)
        return {'fam': fam, 'x': x_c, 'v': v_c, 'orbit_id': fam.orbit_id(x_c, v_c),
                'dop_typed': dop_typed, 'primary': cu_s}
    if set(by_el) == {'Zr'} and len(by_el['Zr']) == 1:
        zr_s = by_el['Zr'][0]
        xf = _map_to_origin(zr_s)
        v_c = tuple(sorted(xf('8c', idx) for _, idx in vac_norm))
        fam = _fam_cached(cell3, zr_s[0], len(v_c), False)
        return {'fam': fam, 'x': (), 'v': v_c, 'orbit_id': fam.orbit_id((), v_c),
                'dop_typed': dop_typed, 'primary': zr_s}
    raise ValueError(f'G0 역할 궤도 분류 불가 도펀트 구성: {dop_typed} · vac={len(vac_norm)}')


def _validate_e2_release(rc, rr, label):
    """G0 E2 풀어낸 상태(released)가 고정 도펀트를 보존하고 li2s_orbits.far_site 허용 공공 이동과 일치하는지 검증한다."""
    oc, orr = rc['orb'], rr['orb']
    fam = oc['fam']
    if fam is None or orr['fam'] is None or fam.label != orr['fam'].label:
        raise ValueError(f'{label}: C* 와 released 의 결함 묶음이 다르다')
    if rc['dop_typed'] != rr['dop_typed']:
        raise ValueError(f"{label}: released 가 고정 도펀트 자리({rc['dop_typed']})를 바꾸었다 ({rr['dop_typed']})")
    allowed_v_sets = set()
    allowed_orbits = set()
    any_self = False
    for w in oc['v']:
        fs = O.far_site(fam, oc['x'], oc['v'], w)
        allowed_orbits.add(fs['released_orbit'])
        if fs['is_self']:
            any_self = True
        others = [i for i in oc['v'] if i != w]
        allowed_v_sets.add(tuple(sorted(others + [fs['site']])))
        for t_ in fs.get('tied_after_sum') or ():
            if t_['orbit'] == fs['released_orbit']:
                allowed_v_sets.add(tuple(sorted(others + [int(t_['site'])])))
    if orr['orbit_id'] not in allowed_orbits or orr['v'] not in allowed_v_sets:
        raise ValueError(
            f"{label}: released 공공 배치 V={orr['v']} ({orr['orbit_id']}) 가 "
            f"C* V={oc['v']} 의 far_site 허용 이동({sorted(allowed_v_sets)})과 일치하지 않는다"
        )
    if not any_self and rc['gh'] == rr['gh']:
        raise ValueError(f'{label}: far_site 가 제자리(is_self)가 아닌데 C* 와 released 가 같은 geometry_hash 를 공유한다')


def _parse_hop_pair(spec, label):
    if isinstance(spec, str):
        m_h = re.fullmatch(r'\s*(\d+)\s*(?:->|→|,)\s*(\d+)\s*', spec)
        if not m_h:
            raise ValueError(f'{label}: hop_id 형식이 틀렸다 ({spec!r}; 예: "28->6")')
        return int(m_h.group(1)), int(m_h.group(2))
    if isinstance(spec, dict):
        notations = _extract_hop_notations(spec, label)
        if not notations:
            raise ValueError(f'{label}: 홉 시작/도착 자리(from/to)가 없다 ({spec!r})')
        pairs = {(a, b) for _, a, b in notations}
        if len(pairs) > 1:
            raise ValueError(f'{label}: 서로 모순되는 홉 표기 ({notations})')
        return notations[0][1], notations[0][2]
    raise ValueError(f'{label}: 알 수 없는 홉 명세 ({spec!r})')


def _extract_hop_notations(spec, label, *, _depth=0):
    """FW P1 / FZ P2-2: dict 에 제공된 모든 홉 표기(중첩 hop_id · from/to · from_site/to_site)를 빠짐없이 펼쳐 추출·검증한다."""
    if _depth > 8:
        raise ValueError(f'{label}: 중첩 hop_id 깊이가 허용 한도를 넘었다')
    if not isinstance(spec, dict):
        raise ValueError(f'{label}: 홉 명세가 dict 가 아니다 ({spec!r})')
    out = []
    if 'hop_id' in spec and spec['hop_id'] is not None:
        hid = spec['hop_id']
        if isinstance(hid, dict):
            sub_notes = _extract_hop_notations(hid, f'{label}.hop_id', _depth=_depth + 1)
            if not sub_notes:
                raise ValueError(f'{label}: 중첩 hop_id dict 에 홉 시작/도착 자리(from/to)가 없다 ({hid!r})')
            for sub_tag, ha, hb in sub_notes:
                out.append((f'hop_id.{sub_tag}', ha, hb))
        else:
            ha, hb = _parse_hop_pair(hid, label)
            out.append(('hop_id', ha, hb))
    for ka, kb, tag in (('from', 'to', 'from/to'), ('from_site', 'to_site', 'from_site/to_site')):
        has_a = (ka in spec and spec[ka] is not None)
        has_b = (kb in spec and spec[kb] is not None)
        if has_a or has_b:
            if not (has_a and has_b):
                raise ValueError(f'{label}: {tag} 한쪽만 제공됐다 ({spec.get(ka)!r}, {spec.get(kb)!r})')
            va, vb = spec[ka], spec[kb]
            if (isinstance(va, bool) or isinstance(vb, bool)
                    or not isinstance(va, (int, np.integer)) or not isinstance(vb, (int, np.integer))):
                raise ValueError(f'{label}: {tag} 자리가 정수가 아니다 ({va!r}, {vb!r})')
            out.append((tag, int(va), int(vb)))
    return out


def _normalize_hop_notations(spec, fam_h, stab_h, n_li, label, *, required=False):
    """FW P1: 제공된 모든 홉 표기를 초기 구조 보존 대칭군(stab_h)으로 정규화하고 완전 일치를 요구한다."""
    notations = _extract_hop_notations(spec, label)
    if not notations:
        if required:
            raise ValueError(f'{label}: 홉 표기(hop_id · from/to · from_site/to_site)가 없다')
        return None
    normed = []
    for tag, ha, hb in notations:
        if not (0 <= ha < n_li and 0 <= hb < n_li):
            raise ValueError(f'{label}: {tag} 자리 범위 밖: ({ha}, {hb})')
        ck = min((int(fam_h.pLi[g][ha]), int(fam_h.pLi[g][hb])) for g in stab_h)
        normed.append((tag, ha, hb, ck))
    uniq_keys = {ck for _, _, _, ck in normed}
    if len(uniq_keys) > 1:
        desc = ', '.join(f'{tag}={ha}->{hb}(canon={ck})' for tag, ha, hb, ck in normed)
        raise ValueError(f'{label}: 서로 모순되는 홉 표기 ({desc}) — 같은 대칭 정규 홉으로 일치해야 한다')
    _, ha0, hb0, ck0 = normed[0]
    return ck0, ha0, hb0


def _validate_g0_escape_hop(ep_i, ep_f, cell3, d04_mode, label):
    """G0⑥ 탈출 홉 검증 (FT P0-2): 초기↔끝점 사이에 정확히 공공 1개만 이동하고,
    초기 구조를 보존하는 대칭군(config_stabilizer)과 비준 D04 아래 첫→둘째 껍질 escape_hops 에 속함을 검증한다."""
    if ep_i['spec'] != ep_f['spec']:
        raise ValueError(f'{label}: NEB 끝점 도펀트 자리/공공 수 불일치')
    if ep_i['dop_typed'] != ep_f['dop_typed']:
        raise ValueError(f'{label}: NEB 끝점 고정 도펀트 자리 불일치')
    oi, of = ep_i['orb'], ep_f['orb']
    fam = oi['fam']
    if fam is None or of['fam'] is None or fam.label != of['fam'].label or oi['x'] != of['x']:
        raise ValueError(f'{label}: NEB 끝점 결함 묶음 또는 고정 음이온 자리가 다르다')
    x_i, v_i, v_f = oi['x'], oi['v'], of['v']
    left = sorted(set(v_i) - set(v_f))
    right = sorted(set(v_f) - set(v_i))
    if len(left) != 1 or len(right) != 1:
        raise ValueError(f'{label}: NEB 끝점 사이 공공은 정확히 1개만 이동해야 한다 (사라짐 {left} · 생김 {right})')
    a_v, b_v = left[0], right[0]
    hops = O.escape_hops(fam, x_i, v_i, cu_i_escape=(d04_mode if fam.k_x else None))
    if not hops:
        raise ValueError(f"{label}: 초기 C* ({oi['orbit_id']}) 에 D04={d04_mode} 기준 허용 탈출 홉이 없다 (escape_hops 비어 있음)")
    if b_v not in O._li_nbrs(cell3, a_v):
        raise ValueError(f'{label}: 공공 이동 {a_v}→{b_v} 은 <100> 최근접 홉이 아니다')
    stab = fam.config_stabilizer(x_i, v_i)
    allowed_by_key = {
        min((int(fam.pLi[g][h['from']]), int(fam.pLi[g][h['to']])) for g in stab): h
        for h in hops
    }
    actual_key = min((int(fam.pLi[g][a_v]), int(fam.pLi[g][b_v])) for g in stab)
    if actual_key not in allowed_by_key:
        raise ValueError(
            f"{label}: 방향 홉 {a_v}→{b_v} 이 초기 구조 보존 대칭·D04={d04_mode} 아래 허용 첫→둘째 껍질 escape_hops 에 없다"
        )
    return {
        'from': a_v, 'to': b_v, 'canon_key': actual_key, 'matched_hop': allowed_by_key.get(actual_key),
        'hops': hops, 'allowed_by_key': allowed_by_key, 'fam': fam, 'stab': stab,
    }


def _inspect_g0_endpoint(inp, role, cell3, expected_set=None):
    """G0④/⑥ 끝점 검증용 — 해당 역할의 힘 행을 찾아 조성·자리표·site_check·정규 궤도를 직접 확인한다."""
    all_f = inp.get('forces')
    if not isinstance(all_f, list):
        raise KeyError(f'{role}: 끝점 구조 검증을 위한 forces 목록이 없다')
    hits = [f for f in all_f if isinstance(f, dict) and f.get('role') == role
            and (expected_set is None or f.get('set') == expected_set)]
    if len(hits) != 1:
        raise KeyError(f'{role}: 끝점 힘 구조가 정확히 하나여야 한다 (발견 {len(hits)})')
    f = hits[0]
    gh = f.get('geometry_hash')
    if not _nonblank_str(gh):
        raise KeyError(f'{role}: geometry_hash 가 없다')
    exp_nat = G0_ROLE_NAT[role]
    syms_u, syms_d = f.get('symbols_uma'), f.get('symbols_dft')
    if (not isinstance(syms_u, (list, tuple)) or not isinstance(syms_d, (list, tuple))
            or len(syms_u) != exp_nat or list(syms_u) != list(syms_d)):
        raise ValueError(f'{role}: UMA/DFT 원소 순서 누락 또는 불일치')
    comp_got = {el: list(syms_u).count(el) for el in set(syms_u)}
    if comp_got != G0_ROLE_COMPOSITION[role]:
        raise ValueError(f'{role}: 조성 {comp_got} ≠ 기대 {G0_ROLE_COMPOSITION[role]}')
    for skey in ('smap', 'dopant_sites', 'vacancy_sites'):
        if skey not in f or f[skey] is None:
            raise ValueError(f'{role}: {skey} 누락')
    smap_norm = _norm_site_list(f['smap'], cell3, f'{role}: smap')
    if len(smap_norm) != exp_nat:
        raise ValueError(f'{role}: smap 길이 오류')
    dop_norm = _norm_site_list(f['dopant_sites'], cell3, f'{role}: dopant_sites')
    vac_norm = _norm_site_list(f['vacancy_sites'], cell3, f'{role}: vacancy_sites')
    smap_set = set(smap_norm)
    if any(('4a', i) not in smap_set for i in range(cell3.n_s)):
        raise ValueError(f'{role}: smap 에 빈 4a 자리가 있다')
    if any((sym == 'Li' and site[0] != '8c') or (sym == 'S' and site[0] != '4a') for sym, site in zip(syms_u, smap_norm)):
        raise ValueError(f'{role}: smap 호스트 부격자 불일치')
    exp_dop = sorted(site for sym, site in zip(syms_u, smap_norm) if sym not in ('Li', 'S'))
    exp_vac = sorted(('8c', i) for i in range(cell3.n_li) if ('8c', i) not in smap_set)
    if sorted(dop_norm) != exp_dop or sorted(vac_norm) != exp_vac:
        raise ValueError(f'{role}: dopant_sites/vacancy_sites 불일치')
    actual_dop_spec = tuple(sorted((sym, site[0]) for sym, site in zip(syms_u, smap_norm) if sym not in ('Li', 'S')))
    actual_role_spec = (actual_dop_spec, len(vac_norm))
    if role in G0_ROLE_SITE_SPEC and actual_role_spec != G0_ROLE_SITE_SPEC[role]:
        raise ValueError(f'{role}: 실제 도펀트 자리/공공 수 {actual_role_spec} ≠ 기대 {G0_ROLE_SITE_SPEC[role]}')
    if role in ('NEB_Zr_initial', 'NEB_Zr_final') and actual_role_spec not in G0_NEB_ZR_ALLOWED_SPECS:
        raise ValueError(f'{role}: Zr NEB 상태 오류 ({actual_role_spec})')
    pos_u, pos_d = f.get('positions_uma'), f.get('positions_dft')
    if pos_u is None or pos_d is None:
        raise ValueError(f'{role}: positions_uma/positions_dft 누락')
    pu, pd = np.asarray(pos_u, float), np.asarray(pos_d, float)
    if pu.shape != (exp_nat, 3) or pd.shape != (exp_nat, 3) or not (np.isfinite(pu).all() and np.isfinite(pd).all()):
        raise ValueError(f'{role}: 좌표 배열 오류')
    if not np.allclose(pu, pd, atol=1e-4, rtol=0):
        raise ValueError(f'{role}: UMA/DFT 좌표 불일치')
    a_hint = f.get('a_conv_A')
    ep_cell = None
    if f.get('cell_A') is not None:
        c_arr = np.asarray(f['cell_A'], float)
        if c_arr.shape == (3, 3) and np.isfinite(c_arr).all() and abs(float(np.linalg.det(c_arr))) > 1e-6:
            ep_cell = c_arr
            if a_hint is None:
                a_hint = (4.0 * abs(float(np.linalg.det(c_arr))) / 27.0) ** (1.0 / 3.0)
    a_c, cellA, _, pu_aligned = _align_positions_to_smap(pu, smap_norm, cell3, a_conv_hint=a_hint, cell_A=ep_cell)
    dop_atom_idx = [i for i, sym in enumerate(syms_u) if sym not in ('Li', 'S')]
    sc = site_check(pu_aligned, cell3, a_c, smap_norm, dop_atom_idx, symbols=syms_u, cell_A=cellA)
    orb = _g0_role_orbit(cell3, syms_u, smap_norm, vac_norm)
    return {'gh': gh, 'spec': actual_role_spec, 'orb': orb, 'dop_typed': orb['dop_typed'],
            'site_check': sc, 'dop': sorted(dop_norm), 'vac': sorted(vac_norm),
            'phys_fp': _physical_structure_fingerprint(cellA, syms_u, pu_aligned),
            'phys_geom': _physical_structure_geom(cellA, syms_u, pu_aligned)}


def _norm_site_list(raw, cell3, label):
    if not isinstance(raw, (list, tuple)):
        raise ValueError(f'{label} 는 (종류, 번호) 목록이어야 한다 ({type(raw).__name__})')
    out = []
    for item in raw:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError(f'{label} 항목 형식 오류: {item!r}')
        kind, idx = item[0], item[1]
        if kind not in O.KINDS or isinstance(idx, bool) or not isinstance(idx, (int, np.integer)):
            raise ValueError(f'{label} 자리 오류: {item!r}')
        idx = int(idx)
        if not (0 <= idx < len(cell3.sub[kind])):
            raise ValueError(f'{label} 자리 번호 범위 밖: {item!r}')
        out.append((kind, idx))
    if len(out) != len(set(out)):
        raise ValueError(f'{label} 에 중복 자리가 있다')
    return out


def _same_strict_sign(a, b):
    """부호 일치: 0 은 동률(부호 없음)이므로 양/음 어느 쪽과도 일치로 치지 않는다."""
    return (a > 0 and b > 0) or (a < 0 and b < 0)


def gate_g0(inp, dec, *, host_dft=None, host_uma=None, manifest=None, require_cell=None):
    """G0 (UMA ↔ DFT · 카드 §4) ①–⑥ — 하나라도 못 넘거나 값이 없으면 불통과 (멈춤 → 사용자 결정).
    P0-1/FK: CuI · Zr 두 묶음 필수 · UMA/DFT 양쪽 단위 명시 · D07 앞방향 11 + 역방향 8 역할 완전성 ·
    양쪽 원소 순서/좌표/자리표/공공목록(0개도 명시 []) 구조 대조 + 국소 집합 직접 재계산 ·
    D08 에 따른 G0① Zr C* 두 행 직접 자리 차 산출 및 중복값 불일치 거부."""
    d04 = need(dec, 'D04')
    d06 = need(dec, 'D06')
    fdef = need(dec, 'D07')
    d08 = need(dec, 'D08')
    if host_dft is None and isinstance(manifest, dict):
        host_dft = _get(manifest, 'host.dft')
    if host_uma is None and isinstance(manifest, dict):
        host_uma = _get(manifest, 'host.uma')
        if host_uma is None:
            raise ValueError('봉인 매니페스트 host.uma 격자 정보 누락')
    require_cell_eff = (
        True if manifest is not None else (
            (host_uma is not None or host_dft is not None)
            if require_cell is None else bool(require_cell)
        )
    )
    dft_ref = _sealed_dft_host_3x3x3(host_dft)
    uma_ref = _sealed_uma_host_3x3x3(host_uma) if host_uma is not None else None
    crit = {}
    energy_gh_by_fwd_role = {}
    e4_structs = {}
    e4_geoms = {}
    e4_parents = {}
    cell3 = _cell(3)

    def put(k, passed, **info):
        crit[k] = dict(info, passed=passed)
    # ① 상대 에너지 MAE
    errs, per, per_dec = [], {}, {}
    try:
        groups = inp['rel_energy_groups']
        if not isinstance(groups, dict):
            raise KeyError('rel_energy_groups 가 dict 가 아니다')
        missing_g = [g for g in G0_REL_ENERGY_GROUPS if g not in groups]
        extra_g = sorted(set(groups) - set(G0_REL_ENERGY_GROUPS))
        if missing_g or extra_g:
            raise KeyError(f'상대 에너지 필수 묶음 불일치 (누락 {missing_g} · 미지정 {extra_g}; CuI · Zr 둘 다 필수)')
        refs_used, n_roles_per, n_uniq_per, n_comp_per, shared_e = {}, {}, {}, {}, {}
        for g in groups:
            mem = groups[g]
            if not isinstance(mem, list) or not mem:
                raise KeyError(f'{g}: 배치 목록이 비었다')
            for m in mem:
                u, d = m['uma'], m['dft']
                if not _all_ok([u, d]):
                    raise KeyError(f'{g}: UMA/DFT 값이 전부 ok 이어야')
                if u.get('unit') != 'eV/cell' or d.get('unit') != 'eV/cell':
                    raise KeyError(f"{g}: UMA/DFT 에너지 단위가 둘 다 eV/cell 이어야 (받음 {u.get('unit')!r} · {d.get('unit')!r})")
                if m.get('role') not in ('cstar', 'second', 'released'):
                    raise KeyError(f"{g}: role (cstar · second · released) 이 없거나 틀렸다")
                gh = m.get('geometry_hash')
                if not isinstance(gh, str) or not gh.strip():
                    raise KeyError(f"{g}: geometry_hash 가 없다 ({m.get('label')})")
            exp_slots = set(G0_REL_ENERGY_ROLES[g])
            slots = [(m.get('state'), m.get('role')) for m in mem]
            if len(slots) != len(set(slots)) or set(slots) != exp_slots:
                raise KeyError(f'{g}: 필수 (state, role) 불일치 (기대 {sorted(exp_slots)} · 받음 {sorted(slots)})')
            by_gh = {}
            for m in mem:
                gh = m['geometry_hash']
                if gh in by_gh:
                    prev = by_gh[gh][0]
                    if (abs(prev['uma']['value'] - m['uma']['value']) > 1e-9
                            or abs(prev['dft']['value'] - m['dft']['value']) > 1e-9):
                        raise KeyError(f'{g}: 같은 geometry_hash ({gh}) 에 서로 다른 에너지가 들어왔다')
                by_gh.setdefault(gh, []).append(m)
                fwd_role = f"{'CuI' if g == 'CuI' else 'Zr' + m['state']}_{m['role']}"
                energy_gh_by_fwd_role[fwd_role] = gh
            for st_k in sorted({m['state'] for m in mem}):
                cs_st = [m for m in mem if m['state'] == st_k and m['role'] == 'cstar']
                sec_st = [m for m in mem if m['state'] == st_k and m['role'] == 'second']
                if len(cs_st) == 1 and len(sec_st) == 1:
                    if _to_dec(sec_st[0]['uma']['value']) < _to_dec(cs_st[0]['uma']['value']):
                        raise ValueError(
                            f"{g}:{st_k}: UMA 둘째 에너지({sec_st[0]['uma']['value']})가 "
                            f"C*({cs_st[0]['uma']['value']})보다 낮다 — 0단계 기준 구조 선정 모순"
                        )
            cs = [m for m in mem if m.get('role') == 'cstar']
            r = min(cs, key=lambda m: (m['uma']['value'], m.get('label', '')))       # 묶음의 UMA C* (Zr 은 8c · 4b C* 중 낮은 쪽)
            refs_used[g] = r.get('label')
            uniq_other = [ms[0] for gh, ms in by_gh.items() if gh != r['geometry_hash']]
            e_dec = [abs(_dec_sub(m['uma']['value'], r['uma']['value']) - _dec_sub(m['dft']['value'], r['dft']['value'])) for m in uniq_other]
            if not e_dec:
                raise KeyError(f'{g}: 기준과 다른 비교 배치가 없다')
            e = [float(x) for x in e_dec]
            e = e + ([0.0] if d06['ref'] == 'include' else [])
            per_dec[g] = sum(_to_dec(x) for x in e) / Decimal(len(e))
            per[g] = float(per_dec[g])
            errs += e
            n_roles_per[g] = len(mem)
            n_uniq_per[g] = len(by_gh)
            n_comp_per[g] = len(e)
            for gh, ms in by_gh.items():
                if len(ms) > 1:
                    st_set = {m['state'] for m in ms}
                    if len(st_set) > 1:
                        raise ValueError(f'{g}: 양립 불가 상태({sorted(st_set)})가 같은 geometry_hash ({gh}) 를 공유한다')
                    r_set = {m['role'] for m in ms}
                    if 'cstar' in r_set and 'second' in r_set:
                        raise ValueError(f'{g}: 같은 상태의 cstar 와 second 가 같은 geometry_hash ({gh}) 를 공유한다')
            shared_e[g] = {gh: [f"{m['state']}:{m['role']}" for m in ms] for gh, ms in by_gh.items() if len(ms) > 1}
        t = THRESH['G0_1_rel_mae'][0]
        ok1 = (sum(_to_dec(x) for x in errs) <= _to_dec(t) * Decimal(len(errs))) if d06['group'] == 'pooled' else all(v <= _to_dec(t) for v in per_dec.values())
        put('1', ok1, mae_pooled=sum(errs) / len(errs), mae_per_group=per, how=d06, reference=refs_used,
            n_roles=n_roles_per, n_unique_geometries=n_uniq_per, n_comparisons=n_comp_per, shared_geometries=shared_e)
    except (KeyError, TypeError, ValueError, TypedError) as e:
        put('1', None, why=str(e))
    # ② 힘
    try:
        all_f = inp['forces']
        if not isinstance(all_f, list) or not all_f:
            raise KeyError('힘 구조 목록이 비었다')
        if any(not isinstance(f, dict) or f.get('set') not in ('forward', 'reverse') for f in all_f):
            raise KeyError("힘 구조 set 은 'forward' 또는 'reverse' 이어야 한다")
        rows = [f for f in all_f if fdef['structures'] == 'forward+reverse' or f['set'] == 'forward']
        if not rows or any(f.get('local_mode') != fdef['local'] for f in rows):
            raise KeyError(f"힘 구조가 없거나 국소 집합이 D07 local={fdef['local']} 로 안 만들어졌다")
        req_keys = {('forward', r) for r in G0_FORWARD_ROLES}
        if fdef['structures'] == 'forward+reverse':
            req_keys |= {('reverse', r) for r in G0_REVERSE_ROLES}
        seen_keys = []
        by_gh = {}
        for f in rows:
            role = f.get('role')
            gh = f.get('geometry_hash')
            if not isinstance(role, str) or not role.strip():
                raise KeyError(f"힘 구조 role 이 없다 ({f.get('label')})")
            if not isinstance(gh, str) or not gh.strip():
                raise KeyError(f"힘 구조 geometry_hash 가 없다 ({f.get('set')}:{role})")
            for hk in ('geometry_hash_uma', 'geometry_hash_dft'):
                if hk in f and f[hk] != gh:
                    raise KeyError(f"{f['set']}:{role}: {hk} ({f[hk]}) ≠ geometry_hash ({gh}) — 동일 기하 수직 비교 아님")
            if role not in G0_ROLE_NAT:
                raise KeyError(f"{f['set']}:{role}: 지정되지 않은 G0 힘 역할")
            u_common = f.get('unit')
            u_uma = f.get('unit_uma', u_common)
            u_dft = f.get('unit_dft', u_common)
            if u_common is not None and u_common != 'eV/Å':
                raise KeyError(f"{f['set']}:{role}: 힘 단위 unit={u_common!r} ≠ 'eV/Å'")
            if u_uma != 'eV/Å' or u_dft != 'eV/Å':
                raise KeyError(f"{f['set']}:{role}: UMA/DFT 힘 단위가 명시적 'eV/Å' 이어야 한다 (uma={u_uma!r} · dft={u_dft!r})")
            exp_nat = G0_ROLE_NAT[role]
            if 'nat' in f and (isinstance(f['nat'], bool) or not isinstance(f['nat'], (int, np.integer)) or int(f['nat']) != exp_nat):
                raise ValueError(f"{f['set']}:{role}: 선언 nat ({f['nat']!r}) ≠ 역할 기대 원자 수 ({exp_nat})")
            Fu = np.asarray(f['F_uma'], float)
            Fd = np.asarray(f['F_dft'], float)
            if Fu.shape != Fd.shape or Fu.ndim != 2 or Fu.shape[1] != 3 or Fu.shape[0] != exp_nat:
                raise ValueError(f"{f['set']}:{role}: 힘 배열 모양 오류 ({Fu.shape} 대 {Fd.shape} · 기대 ({exp_nat}, 3))")
            if not (np.isfinite(Fu).all() and np.isfinite(Fd).all()):
                raise ValueError(f"{f['set']}:{role}: 힘에 비유한 값")
            syms_u = f.get('symbols_uma')
            syms_d = f.get('symbols_dft')
            if (not isinstance(syms_u, (list, tuple)) or not isinstance(syms_d, (list, tuple))
                    or len(syms_u) != exp_nat or list(syms_u) != list(syms_d)):
                raise ValueError(f"{f['set']}:{role}: UMA/DFT 원자 순서(symbols_uma · symbols_dft) 누락 또는 불일치 (기대 {exp_nat} · 공통 symbols 대체 거부)")
            if 'symbols' in f and f['symbols'] is not None:
                if not isinstance(f['symbols'], (list, tuple)) or list(f['symbols']) != list(syms_u):
                    raise ValueError(f"{f['set']}:{role}: 공통 symbols 가 symbols_uma/symbols_dft 와 불일치한다")
            comp_got = {el: list(syms_u).count(el) for el in set(syms_u)}
            if comp_got != G0_ROLE_COMPOSITION[role]:
                raise ValueError(f"{f['set']}:{role}: 힘 구조 조성 {comp_got} ≠ 기대 {G0_ROLE_COMPOSITION[role]}")
            for skey in ('smap', 'dopant_sites', 'vacancy_sites'):
                if skey not in f or f[skey] is None:
                    raise ValueError(f"{f['set']}:{role}: 국소 집합 재계산에 필요한 {skey} 키가 없다 (공공 0개도 빈 목록 [] 명시 필수)")
            smap_norm = _norm_site_list(f['smap'], cell3, f"{f['set']}:{role}: smap")
            if len(smap_norm) != exp_nat:
                raise ValueError(f"{f['set']}:{role}: smap 길이 ({len(smap_norm)}) ≠ 기대 원자 수 ({exp_nat})")
            dop_norm = _norm_site_list(f['dopant_sites'], cell3, f"{f['set']}:{role}: dopant_sites")
            vac_norm = _norm_site_list(f['vacancy_sites'], cell3, f"{f['set']}:{role}: vacancy_sites")
            smap_set = set(smap_norm)
            if any(('4a', i) not in smap_set for i in range(cell3.n_s)):
                raise ValueError(f"{f['set']}:{role}: smap 에 비어 있는 4a(S) 부격자 자리가 있다")
            if any((sym == 'Li' and site[0] != '8c') or (sym == 'S' and site[0] != '4a')
                   for sym, site in zip(syms_u, smap_norm)):
                raise ValueError(f"{f['set']}:{role}: smap 부격자가 호스트 Li(8c)/S(4a) 와 맞지 않는다")
            exp_dop_sites = sorted(site for sym, site in zip(syms_u, smap_norm) if sym not in ('Li', 'S'))
            if sorted(dop_norm) != exp_dop_sites:
                raise ValueError(f"{f['set']}:{role}: dopant_sites ({sorted(dop_norm)}) ≠ 구조 도펀트 자리 ({exp_dop_sites})")
            exp_vac_sites = sorted(('8c', i) for i in range(cell3.n_li) if ('8c', i) not in smap_set)
            if sorted(vac_norm) != exp_vac_sites:
                raise ValueError(f"{f['set']}:{role}: vacancy_sites ({sorted(vac_norm)}) ≠ 빈 8c 공공 자리 ({exp_vac_sites})")
            actual_dop_spec = tuple(sorted((sym, site[0]) for sym, site in zip(syms_u, smap_norm) if sym not in ('Li', 'S')))
            actual_role_spec = (actual_dop_spec, len(vac_norm))
            if role in G0_ROLE_SITE_SPEC:
                if actual_role_spec != G0_ROLE_SITE_SPEC[role]:
                    raise ValueError(f"{f['set']}:{role}: 실제 도펀트 자리/공공 수 {actual_role_spec} ≠ 역할 기대 {G0_ROLE_SITE_SPEC[role]}")
            elif role in ('NEB_Zr_initial', 'NEB_Zr_final'):
                if actual_role_spec not in G0_NEB_ZR_ALLOWED_SPECS:
                    raise ValueError(f"{f['set']}:{role}: Zr NEB 구조는 8c+3V 또는 4b+4V 이어야 한다 ({actual_role_spec})")
            pos_u = f.get('positions_uma')
            pos_d = f.get('positions_dft')
            if pos_u is None or pos_d is None:
                raise ValueError(f"{f['set']}:{role}: UMA/DFT 원자 좌표(positions_uma · positions_dft) 양쪽 모두 필수다 (공통 positions 대체 거부)")
            pu, pd = np.asarray(pos_u, float), np.asarray(pos_d, float)
            if pu.shape != (exp_nat, 3) or pd.shape != (exp_nat, 3) or not (np.isfinite(pu).all() and np.isfinite(pd).all()):
                raise ValueError(f"{f['set']}:{role}: 좌표 배열 모양 오류 ({pu.shape} 대 {pd.shape} · 기대 ({exp_nat}, 3))")
            if not np.allclose(pu, pd, atol=1e-4, rtol=0):
                raise ValueError(f"{f['set']}:{role}: UMA/DFT 원자 좌표 또는 순서 불일치")
            if 'positions' in f and f['positions'] is not None:
                pc = np.asarray(f['positions'], float)
                if pc.shape != (exp_nat, 3) or not np.isfinite(pc).all() or not np.allclose(pc, pu, atol=1e-4, rtol=0):
                    raise ValueError(f"{f['set']}:{role}: 공통 positions 가 positions_uma/positions_dft 와 불일치한다")
            if f.get('a_conv_A') is not None and (not _num(f['a_conv_A']) or float(f['a_conv_A']) <= 0):
                raise ValueError(f"{f['set']}:{role}: 선언 a_conv_A 가 유한한 양수가 아니다 ({f['a_conv_A']!r})")
            cell_arr = None
            if f.get('cell_A') is not None:
                cell_arr = np.asarray(f['cell_A'], float)
                if cell_arr.shape != (3, 3) or not np.isfinite(cell_arr).all() or abs(float(np.linalg.det(cell_arr))) <= 1e-6:
                    raise ValueError(f"{f['set']}:{role}: 선언 cell_A 가 유효한 비퇴화 3×3 행렬이 아니다")
            if cell_arr is not None and f.get('a_conv_A') is not None:
                _a_decl = float(f['a_conv_A'])
                _decl_ref = {'cell_A': cell3.L * (_a_decl / 4.0), 'vol_A3': 27.0 * (_a_decl ** 3) / 4.0}
                ok_cons, why_cons = _cell_matches_dft_host(cell_arr, _decl_ref)
                if not ok_cons:
                    raise ValueError(f"{f['set']}:{role}: 선언 cell_A 와 a_conv_A ({_a_decl:.6f} Å) 가 서로 모순된다 ({why_cons})")
            if require_cell_eff and cell_arr is None:
                raise ValueError(
                    f"{f['set']}:{role}: 공식/봉인 판독에서는 힘 행의 실제 3×3 셀 행렬(cell_A)이 필수다 (누락 보류)"
                )
            if f['set'] == 'reverse':
                if cell_arr is not None:
                    ok_rc, why_rc = _cell_matches_dft_host(cell_arr, dft_ref)
                    if not ok_rc:
                        raise ValueError(f"reverse:{role}: 선언 cell_A ≠ 봉인 host.dft 3×3×3 셀 ({why_rc})")
                if f.get('a_conv_A') is not None:
                    if not _num(f['a_conv_A']) or abs(float(f['a_conv_A']) - dft_ref['a_conv_A']) > 5e-4:
                        raise ValueError(
                            f"reverse:{role}: 선언 a_conv_A ({f['a_conv_A']!r}) ≠ 봉인 host.dft ({dft_ref['a_conv_A']:.6f} Å)"
                        )
                a_use = dft_ref['a_conv_A']
                cell_use = cell_arr if cell_arr is not None else dft_ref['cell_A']
                if not require_cell_eff and f.get('a_conv_A') is None and cell_arr is None:
                    a_diag_r = _estimate_a_conv_from_smap(pu, smap_norm, cell3, a_conv_hint=None, cell_A=dft_ref['cell_A'])
                    if a_diag_r is not None and abs(a_diag_r - dft_ref['a_conv_A']) / dft_ref['a_conv_A'] > 0.03:
                        raise ValueError(
                            f"reverse:{role}: 좌표 추정 격자 ({a_diag_r:.5f} Å) ≠ 봉인 host.dft ({dft_ref['a_conv_A']:.5f} Å)"
                        )
            elif f['set'] == 'forward' and uma_ref is not None:
                if cell_arr is not None:
                    ok_fc, why_fc = _cell_matches_dft_host(cell_arr, uma_ref)
                    if not ok_fc:
                        raise ValueError(f"forward:{role}: 선언 cell_A ≠ 봉인 host.uma 3×3×3 셀 ({why_fc})")
                if f.get('a_conv_A') is not None:
                    if not _num(f['a_conv_A']) or abs(float(f['a_conv_A']) - uma_ref['a_conv_A']) > 5e-4:
                        raise ValueError(
                            f"forward:{role}: 선언 a_conv_A ({f['a_conv_A']!r}) ≠ 봉인 host.uma ({uma_ref['a_conv_A']:.6f} Å)"
                        )
                a_use = uma_ref['a_conv_A']
                cell_use = cell_arr if cell_arr is not None else uma_ref['cell_A']
            else:
                if cell_arr is not None:
                    a_vol = (4.0 * abs(float(np.linalg.det(cell_arr))) / 27.0) ** (1.0 / 3.0)
                    _cub_ref = {'cell_A': cell3.L * (a_vol / 4.0), 'vol_A3': 27.0 * (a_vol ** 3) / 4.0}
                    ok_cub, why_cub = _cell_matches_dft_host(cell_arr, _cub_ref)
                    if not ok_cub:
                        raise ValueError(f"{f['set']}:{role}: 선언 cell_A 가 입방 3×3×3 fcc 셀이 아니다 ({why_cub})")
                    a_use = float(f['a_conv_A']) if f.get('a_conv_A') is not None else a_vol
                    cell_use = cell_arr
                elif f.get('a_conv_A') is not None:
                    a_use = float(f['a_conv_A'])
                    cell_use = cell3.L * (a_use / 4.0)
                else:
                    a_est_u = _estimate_a_conv_from_smap(pu, smap_norm, cell3, a_conv_hint=None)
                    a_use = a_est_u if a_est_u is not None else dft_ref['a_conv_A']
                    cell_use = cell3.L * (a_use / 4.0)
            a_c, cellA, pu_aligned = _check_positions_smap_match(pu, smap_norm, cell3, a_conv_hint=a_use, cell_A=cell_use)
            dop_atom_idx = [i for i, sym in enumerate(syms_u) if sym not in ('Li', 'S')]
            sc_row = site_check(pu_aligned, cell3, a_c, smap_norm, dop_atom_idx, symbols=syms_u, cell_A=cellA)
            if sc_row['reconstructed']:
                raise ValueError(f"{f['set']}:{role}: site_check 재구성 검출 ({'; '.join(sc_row['reasons'])})")
            orb_row = _g0_role_orbit(cell3, syms_u, smap_norm, vac_norm)
            phys_fp_row = _physical_structure_fingerprint(cellA, syms_u, pu_aligned)
            phys_geom_row = _physical_structure_geom(cellA, syms_u, pu_aligned)
            exp_li = local_atoms(cell3, smap_norm, dop_norm, vac_norm, fdef['local'])
            if 'local_idx' in f and f['local_idx'] is not None:
                li = f['local_idx']
                if (not isinstance(li, (list, tuple))
                        or any(isinstance(i, bool) or not isinstance(i, (int, np.integer)) or not (0 <= int(i) < exp_nat) for i in li)
                        or len(li) != len(set(li))):
                    raise ValueError(f"{f['set']}:{role}: local_idx 형식/범위/중복 오류")
                if sorted(int(i) for i in li) != exp_li:
                    raise ValueError(f"{f['set']}:{role}: local_idx ({sorted(int(i) for i in li)}) ≠ 기하 기준 ({exp_li})")
            if role == 'undoped':
                if len(exp_li) != 0:
                    raise ValueError('undoped 구조의 국소 집합은 비어 있어야 한다')
            elif len(exp_li) == 0:
                raise ValueError(f"{f['set']}:{role}: 결함 구조의 국소 집합이 비어 있다")
            if f['set'] == 'forward' and role in energy_gh_by_fwd_role and energy_gh_by_fwd_role[role] != gh:
                raise KeyError(f"forward:{role}: 힘 geometry_hash ({gh}) ≠ 상대 에너지 geometry_hash ({energy_gh_by_fwd_role[role]})")
            seen_keys.append((f['set'], role))
            row_pack = {'f': f, 'Fu': Fu, 'Fd': Fd, 'local_idx': exp_li, 'syms': list(syms_u),
                        'pos': pu, 'smap': smap_norm, 'dop': sorted(dop_norm), 'vac': sorted(vac_norm),
                        'spec': actual_role_spec, 'gh': gh, 'orb': orb_row, 'dop_typed': orb_row['dop_typed'],
                        'phys_fp': phys_fp_row, 'phys_geom': phys_geom_row, 'site_check': sc_row}
            if gh in by_gh:
                prev = by_gh[gh][0]
                if (prev['local_idx'] != exp_li
                        or prev['syms'] != list(syms_u)
                        or prev['smap'] != smap_norm
                        or prev['dop'] != sorted(dop_norm)
                        or prev['vac'] != sorted(vac_norm)
                        or not np.allclose(prev['pos'], pu, atol=1e-4, rtol=0)
                        or prev['Fu'].shape != Fu.shape
                        or not np.allclose(prev['Fu'], Fu, atol=1e-12, rtol=0)
                        or not np.allclose(prev['Fd'], Fd, atol=1e-12, rtol=0)):
                    raise ValueError(f"같은 geometry_hash ({gh}) 를 공유하는 역할의 힘 · 원소 · 좌표 · 자리표 또는 local_idx 가 어긋난다")
            by_gh.setdefault(gh, []).append(row_pack)
        if len(seen_keys) != len(set(seen_keys)):
            raise KeyError('힘 표본에 중복 (set, role) 이 있다')
        if set(seen_keys) != req_keys:
            miss_k = sorted(req_keys - set(seen_keys))
            extra_k = sorted(set(seen_keys) - req_keys)
            raise KeyError(f'D07 힘 표본 역할 불일치 — 누락 {len(miss_k)}건 ({miss_k[:4]}) · 미지정 {len(extra_k)}건 ({extra_k[:4]})')
        by_role_pack = {r['f']['role']: r for grp in by_gh.values() for r in grp}
        for r_a, r_b in (('CuI_cstar', 'CuI_second'), ('Zr8c_cstar', 'Zr8c_second'), ('Zr4b_cstar', 'Zr4b_second'),
                         ('NEB_CuI_initial', 'NEB_CuI_final'), ('NEB_Zr_initial', 'NEB_Zr_final')):
            if r_a in by_role_pack and r_b in by_role_pack:
                if by_role_pack[r_a]['gh'] == by_role_pack[r_b]['gh']:
                    raise ValueError(f'양립 불가 역할 ({r_a}, {r_b}) 이 같은 geometry_hash 를 공유한다')
        for r_a, r_b in (('CuI_cstar', 'CuI_second'), ('Zr8c_cstar', 'Zr8c_second'), ('Zr4b_cstar', 'Zr4b_second')):
            if r_a in by_role_pack and r_b in by_role_pack:
                if by_role_pack[r_a]['orb']['orbit_id'] == by_role_pack[r_b]['orb']['orbit_id']:
                    raise ValueError(f"양립 불가 역할 ({r_a}, {r_b}) 의 실제 점유 궤도가 동일하다 ({by_role_pack[r_a]['orb']['orbit_id']})")
        for role_s, site_s, kv_s in (
            ('Se_cstar', '4a', 0),
            ('CuI_cstar', '8c+4a', 1), ('CuI_second', '8c+4a', 1),
            ('Zr8c_cstar', '8c', 3), ('Zr8c_second', '8c', 3),
            ('Zr4b_cstar', '4b', 4), ('Zr4b_second', '4b', 4),
        ):
            if role_s in by_role_pack and by_role_pack[role_s]['spec'] == G0_ROLE_SITE_SPEC[role_s]:
                parse_and_verify_orbit_id(by_role_pack[role_s]['orb']['orbit_id'], site_s, kv_s, n=3)
        for r_c, r_r in (('CuI_cstar', 'CuI_released'), ('Zr8c_cstar', 'Zr8c_released'), ('Zr4b_cstar', 'Zr4b_released')):
            if r_c in by_role_pack and r_r in by_role_pack:
                _validate_e2_release(by_role_pack[r_c], by_role_pack[r_r], f'{r_c}→{r_r}')
        for r_c, r_e4 in (('Se_cstar', 'E4_Se'), ('CuI_cstar', 'E4_CuI'), ('Zr8c_cstar', 'E4_Zr8c'), ('Zr4b_cstar', 'E4_Zr4b')):
            if r_c in by_role_pack and r_e4 in by_role_pack:
                if by_role_pack[r_c]['orb']['orbit_id'] != by_role_pack[r_e4]['orb']['orbit_id']:
                    raise ValueError(
                        f"{r_e4} 점유 궤도 ({by_role_pack[r_e4]['orb']['orbit_id']}) ≠ "
                        f"{r_c} 점유 궤도 ({by_role_pack[r_c]['orb']['orbit_id']})"
                    )
        for r_i, r_f in (('NEB_CuI_initial', 'NEB_CuI_final'), ('NEB_Zr_initial', 'NEB_Zr_final')):
            if r_i in by_role_pack and r_f in by_role_pack:
                if by_role_pack[r_i]['spec'] != by_role_pack[r_f]['spec']:
                    raise ValueError(f'NEB 끝점 ({r_i}, {r_f}) 의 도펀트 자리/공공 수가 일치하지 않는다')
                elif by_role_pack[r_i]['dop_typed'] != by_role_pack[r_f]['dop_typed']:
                    raise ValueError(f'NEB 끝점 ({r_i}, {r_f}) 의 고정 도펀트 자리가 일치하지 않는다')
                if by_role_pack[r_i]['dop'] == by_role_pack[r_f]['dop'] and by_role_pack[r_i]['vac'] == by_role_pack[r_f]['vac']:
                    raise ValueError(f'NEB 끝점 ({r_i}, {r_f}) 의 결함 자리가 동일하다 (끝점 중복 거부)')
        e4_structs = {
            'undoped': dft_ref['phys_fp'],
            **({k_: by_role_pack[r_]['phys_fp'] for k_, r_ in (('CuI', 'E4_CuI'), ('Zr8c', 'E4_Zr8c'), ('Zr4b', 'E4_Zr4b'))
                if r_ in by_role_pack}),
        }
        e4_geoms = {
            'undoped': dft_ref['phys_geom'],
            **({k_: by_role_pack[r_]['phys_geom'] for k_, r_ in (('CuI', 'E4_CuI'), ('Zr8c', 'E4_Zr8c'), ('Zr4b', 'E4_Zr4b'))
                if r_ in by_role_pack}),
        }
        for pk_, fr_ in (('CuI', 'CuI_cstar'), ('Zr8c', 'Zr8c_cstar'), ('Zr4b', 'Zr4b_cstar')):
            if fr_ in by_role_pack:
                e4_parents[pk_] = by_role_pack[fr_]['gh']
        uniq_rows = [grp[0] for grp in by_gh.values()]
        shared_f = {gh: [f"{r['f']['set']}:{r['f']['role']}" for r in grp] for gh, grp in by_gh.items() if len(grp) > 1}
        tg, tl = THRESH['G0_2_force_global'][0], THRESH['G0_2_force_local'][0]
        with_local = [r for r in uniq_rows if len(r['local_idx'])]                       # 무도핑 셀은 국소 집합이 비었다 (전역만)
        if not with_local:
            raise KeyError('국소 집합이 있는 구조가 없다')
        n_fwd = sum(1 for s_, _ in seen_keys if s_ == 'forward')
        n_rev = sum(1 for s_, _ in seen_keys if s_ == 'reverse')
        if fdef['aggregate'] == 'per_structure':
            g = [force_rmse(r['Fu'], r['Fd'], None, fdef['norm']) for r in uniq_rows]
            lo = [force_rmse(r['Fu'], r['Fd'], r['local_idx'], fdef['norm']) for r in with_local]
            ok2 = max(g) <= tg and max(lo) <= tl
            put('2', ok2, rmse_global_max=max(g), rmse_local_max=max(lo), n_structures=len(uniq_rows),
                n_local=len(with_local), n_roles=len(rows), n_forward_roles=n_fwd, n_reverse_roles=n_rev,
                shared_geometries=shared_f)
        else:
            Fu_all = np.vstack([r['Fu'] for r in uniq_rows])
            Fd_all = np.vstack([r['Fd'] for r in uniq_rows])
            off, li = 0, []
            for r in uniq_rows:
                li += [off + int(i) for i in r['local_idx']]
                off += len(r['Fu'])
            g, lo = force_rmse(Fu_all, Fd_all, None, fdef['norm']), force_rmse(Fu_all, Fd_all, li, fdef['norm'])
            put('2', g <= tg and lo <= tl, rmse_global=g, rmse_local=lo, n_structures=len(uniq_rows),
                n_local=len(with_local), n_roles=len(rows), n_forward_roles=n_fwd, n_reverse_roles=n_rev,
                shared_geometries=shared_f)
    except (KeyError, TypeError, ValueError) as e:
        put('2', None, why=str(e))
    # ③ Zr 8c 대 4b 부호 (FK P0-1: D08=forward_single_points 면 G0① Zr C* 두 행에서 UMA·DFT 차이를 직접 산출하고
    # 중복 zr_8c_minus_4b 불일치를 거부한다. G1 이 이 검증 차이를 직접 소비한다)
    try:
        zr_rows = (inp.get('rel_energy_groups') or {}).get('Zr') if isinstance(inp.get('rel_energy_groups'), dict) else None
        cstar_8c = [m for m in (zr_rows or []) if isinstance(m, dict) and m.get('state') == '8c' and m.get('role') == 'cstar']
        cstar_4b = [m for m in (zr_rows or []) if isinstance(m, dict) and m.get('state') == '4b' and m.get('role') == 'cstar']
        gh_8c = cstar_8c[0].get('geometry_hash') if len(cstar_8c) == 1 else None
        gh_4b = cstar_4b[0].get('geometry_hash') if len(cstar_4b) == 1 else None
        if gh_8c is not None and gh_4b is not None and gh_8c == gh_4b:
            raise ValueError(f'Zr 8c C* 와 4b C* 가 같은 geometry_hash ({gh_8c}) 를 공유할 수 없다')
        if d08 == 'forward_single_points':
            if len(cstar_8c) != 1 or len(cstar_4b) != 1:
                raise KeyError('D08 forward_single_points: G0① Zr 8c/4b C* 두 행이 정확히 하나씩 있어야 한다')
            r8, r4 = cstar_8c[0], cstar_4b[0]
            if (not _all_ok([r8['uma'], r8['dft'], r4['uma'], r4['dft']])
                    or any(x.get('unit') != 'eV/cell' for x in (r8['uma'], r8['dft'], r4['uma'], r4['dft']))):
                raise KeyError('G0① Zr 8c/4b C* UMA/DFT 에너지가 전부 ok · eV/cell 이어야 한다')
            d_uma_dec = _dec_sub(r8['uma']['value'], r4['uma']['value'])
            d_dft_dec = _dec_sub(r8['dft']['value'], r4['dft']['value'])
            d_uma, d_dft = float(d_uma_dec), float(d_dft_dec)
            z = inp.get('zr_8c_minus_4b')
            if z is not None:
                if (not isinstance(z, dict) or not _all_ok([z['uma'], z['dft']])
                        or z['uma'].get('unit') != 'eV/cell' or z['dft'].get('unit') != 'eV/cell'):
                    raise KeyError('zr_8c_minus_4b 값이 전부 ok · eV/cell 이어야 한다')
                if abs(_dec_sub(z['uma']['value'], d_uma_dec)) > Decimal('1e-6') or abs(_dec_sub(z['dft']['value'], d_dft_dec)) > Decimal('1e-6'):
                    raise ValueError(
                        f"zr_8c_minus_4b (UMA={float(z['uma']['value']):+.6f}, DFT={float(z['dft']['value']):+.6f}) "
                        f"≠ G0① Zr C* 두 행 직접 차 (UMA={d_uma:+.6f}, DFT={d_dft:+.6f} eV/cell)"
                    )
        else:
            z = inp['zr_8c_minus_4b']
            if not _all_ok([z['uma'], z['dft']]) or z['uma'].get('unit') != 'eV/cell' or z['dft'].get('unit') != 'eV/cell':
                raise KeyError('Zr 8c−4b 값이 전부 ok · eV/cell 이어야')
            d_uma_dec = _to_dec(z['uma']['value'])
            d_dft_dec = _to_dec(z['dft']['value'])
            d_uma, d_dft = float(d_uma_dec), float(d_dft_dec)
            if len(cstar_8c) == 1 and len(cstar_4b) == 1 and _all_ok([cstar_8c[0]['uma'], cstar_4b[0]['uma']]):
                row_uma_dec = _dec_sub(cstar_8c[0]['uma']['value'], cstar_4b[0]['uma']['value'])
                if abs(d_uma_dec - row_uma_dec) > Decimal('1e-6'):
                    raise ValueError(f'zr_8c_minus_4b UMA ({d_uma:+.6f}) ≠ G0① Zr C* UMA 차 ({float(row_uma_dec):+.6f})')
        c3_meta = {
            'uma_delta_eV_per_cell': d_uma,
            'dft_delta_eV_per_cell': d_dft,
            'uma_delta_eV_per_cell_decimal': str(d_uma_dec),
            'dft_delta_eV_per_cell_decimal': str(d_dft_dec),
            'source': d08,
        }
        if gh_8c:
            c3_meta['geometry_hash_8c'] = gh_8c
        if gh_4b:
            c3_meta['geometry_hash_4b'] = gh_4b
        if _g0_3_tested(d_dft_dec):
            put('3', _same_strict_sign(d_uma, d_dft), tested=True, **c3_meta)
        else:
            put('3', True, tested=False, why='|ΔE_DFT| < 0.10 — 시험 안 함', **c3_meta)
    except (KeyError, TypeError, ValueError, TypedError) as e:
        put('3', None, why=str(e))
    # ④ E2 (FN P0-2: G0① 고정 C* · released 원행에서 UMA·DFT E2 직접 산출 + 별도 E2 요약 불일치 거부)
    try:
        groups4 = inp['rel_energy_groups']
        if not isinstance(groups4, dict):
            raise KeyError('rel_energy_groups 가 dict 가 아니다')
        e2_in = inp.get('E2')
        if e2_in is not None and not isinstance(e2_in, dict):
            raise TypeError('E2 요약이 dict 가 아니다')
        rows4, derived4 = {}, {}
        for k, grp, st in (('CuI', 'CuI', 'CuI'), ('Zr8c', 'Zr', '8c'), ('Zr4b', 'Zr', '4b')):
            mem4 = groups4.get(grp)
            if not isinstance(mem4, list):
                raise KeyError(f'{grp} 상대 에너지 목록이 없다')
            cs_rows = [r for r in mem4 if isinstance(r, dict) and r.get('state') == st and r.get('role') == 'cstar']
            rl_rows = [r for r in mem4 if isinstance(r, dict) and r.get('state') == st and r.get('role') == 'released']
            if len(cs_rows) != 1 or len(rl_rows) != 1:
                raise KeyError(f'{k}: G0① 고정 C* · released 두 행이 정확히 하나씩 있어야 한다')
            rc, rr = cs_rows[0], rl_rows[0]
            if (not _all_ok([rc['uma'], rc['dft'], rr['uma'], rr['dft']])
                    or any(x.get('unit') != 'eV/cell' for x in (rc['uma'], rc['dft'], rr['uma'], rr['dft']))):
                raise KeyError(f'{k}: C* · released UMA/DFT 에너지가 전부 ok · eV/cell 이어야 한다')
            gh_c, gh_r = rc.get('geometry_hash'), rr.get('geometry_hash')
            if not _nonblank_str(gh_c) or not _nonblank_str(gh_r):
                raise KeyError(f'{k}: C* · released 행의 geometry_hash 가 필수다')
            # FQ P0-2: E2 끝점(C*·released)에 기존 site_check 적용 + 고정 도펀트/far_site 허용 공공 이동 검증
            ep_c = _inspect_g0_endpoint(inp, f'{k}_cstar', cell3, expected_set='forward')
            ep_r = _inspect_g0_endpoint(inp, f'{k}_released', cell3, expected_set='forward')
            if ep_c['site_check']['reconstructed']:
                raise ValueError(f"{k}_cstar E2 끝점 site_check 재구성 검출 ({'; '.join(ep_c['site_check']['reasons'])})")
            if ep_r['site_check']['reconstructed']:
                raise ValueError(f"{k}_released E2 끝점 site_check 재구성 검출 ({'; '.join(ep_r['site_check']['reasons'])})")
            if ep_c['gh'] != gh_c or ep_r['gh'] != gh_r:
                raise ValueError(f'{k}: E2 에너지 행 geometry_hash ≠ 대응 힘 구조 geometry_hash')
            _validate_e2_release(ep_c, ep_r, f'{k} E2')
            u_dec = _dec_sub(rc['uma']['value'], rr['uma']['value'])
            d_dec = _dec_sub(rc['dft']['value'], rr['dft']['value'])
            u_val, d_val = float(u_dec), float(d_dec)
            if e2_in is not None and k in e2_in and e2_in[k] is not None:
                ek = e2_in[k]
                u, d = ek['uma'], ek['dft']
                if not _all_ok([u, d]) or u.get('unit') != 'eV' or d.get('unit') != 'eV':
                    raise KeyError(f'{k} E2 값이 ok · eV 아님')
                if abs(_dec_sub(u['value'], u_dec)) > Decimal('1e-6') or abs(_dec_sub(d['value'], d_dec)) > Decimal('1e-6'):
                    raise ValueError(
                        f"{k} E2 요약 (UMA={float(u['value']):+.6f}, DFT={float(d['value']):+.6f}) "
                        f"≠ G0① C*−released 직접 산출 (UMA={u_val:+.6f}, DFT={d_val:+.6f} eV)"
                    )
                if ek.get('cstar_geometry_hash') is not None and ek['cstar_geometry_hash'] != gh_c:
                    raise ValueError(f'{k} E2 cstar_geometry_hash 불일치')
                if ek.get('released_geometry_hash') is not None and ek['released_geometry_hash'] != gh_r:
                    raise ValueError(f'{k} E2 released_geometry_hash 불일치')
            good = abs(u_dec - d_dec) <= _to_dec(THRESH['G0_4_E2_abs'][0])
            if abs(d_dec) >= _to_dec(THRESH['G0_4_sign_min'][0]):
                good = good and _same_strict_sign(u_val, d_val)
            rows4[k] = good
            derived4[k] = {'uma': u_val, 'dft': d_val, 'cstar_geometry_hash': gh_c, 'released_geometry_hash': gh_r}
        put('4', all(rows4.values()), per=rows4, derived=derived4)
    except (KeyError, TypeError, ValueError, TypedError) as e:
        put('4', None, why=str(e))
    # ⑤ E1_raw
    try:
        keys = ('Se', 'CuI', 'Zr8c', 'Zr4b')
        vals = {k: (inp['E1_raw'][k]['uma'], inp['E1_raw'][k]['dft']) for k in keys}
        if (not _all_ok([v for p in vals.values() for v in p])
                or any(u.get('unit') != 'eV/cluster' or d.get('unit') != 'eV/cluster' for u, d in vals.values())):
            raise KeyError('E1_raw 값이 ok · eV/cluster 아님')
        absok = all(abs(_dec_sub(u['value'], d['value'])) <= _to_dec(THRESH['G0_5_E1_abs'][0]) for u, d in vals.values())
        du = [vals[k][0]['value'] for k in keys]
        dd = [vals[k][1]['value'] for k in keys]
        if len(set(du)) < 4 or len(set(dd)) < 4:
            put('5', None, abs_ok=absok, why='E1 값에 동점이 있어 순서를 판정하지 않는다 (카드에 동점 규칙 없음)')
        else:
            order = sorted(keys, key=lambda k: vals[k][0]['value']) == sorted(keys, key=lambda k: vals[k][1]['value'])
            put('5', absok and order, abs_ok=absok, order_ok=order)
    except (KeyError, TypeError, TypedError) as e:
        put('5', None, why=str(e))
    # ⑥ E3 탈출 (FQ P0-2: G0③ DFT 최저 Zr 상태와 NEB 끝점 일치 + NEB 끝점 site_check 필수)
    try:
        c3_ref = crit.get('3') or {}
        d_dft_ref = c3_ref.get('dft_delta_eV_per_cell')
        if not _num(d_dft_ref):
            raise KeyError('G0③ Zr 8c−4b DFT 에너지 차가 없어 Zr DFT 최저 상태와 NEB 끝점을 대조할 수 없다')
        d_dft_dec_s = c3_ref.get('dft_delta_eV_per_cell_decimal')
        d_dft_dec_ref = Decimal(d_dft_dec_s) if _nonblank_str(d_dft_dec_s) else _to_dec(d_dft_ref)
        dft_lower_zr = '8c' if d_dft_dec_ref < 0 else ('4b' if d_dft_dec_ref > 0 else None)
        neb_zr_state = None
        neb_eps = {}
        neb_hops = {}
        if fdef['structures'] == 'forward+reverse':
            for neb_r in ('NEB_Zr_initial', 'NEB_Zr_final', 'NEB_CuI_initial', 'NEB_CuI_final'):
                ep_n = _inspect_g0_endpoint(inp, neb_r, cell3, expected_set='reverse')
                if ep_n['site_check']['reconstructed']:
                    raise ValueError(f"{neb_r} E3 끝점 site_check 재구성 검출 ({'; '.join(ep_n['site_check']['reasons'])})")
                neb_eps[neb_r] = ep_n
            neb_zi, neb_zf = neb_eps['NEB_Zr_initial'], neb_eps['NEB_Zr_final']
            if neb_zi['spec'] != neb_zf['spec']:
                raise ValueError('NEB_Zr 끝점 상태가 서로 다르다')
            if neb_zi['dop_typed'] != neb_zf['dop_typed']:
                raise ValueError('NEB_Zr 끝점 고정 도펀트 자리가 서로 다르다')
            neb_zr_state = '8c' if neb_zi['spec'] == ((('Zr', '8c'),), 3) else '4b'
            if dft_lower_zr is not None and neb_zr_state != dft_lower_zr:
                raise ValueError(
                    f'Zr DFT 최저 상태는 {dft_lower_zr} (ΔE_DFT={float(d_dft_ref):+.4f} eV/cell) 이나 '
                    f'NEB_Zr 끝점이 {neb_zr_state} 이다'
                )
            zr_cs_ep = _inspect_g0_endpoint(inp, f'Zr{neb_zr_state}_cstar', cell3, expected_set='forward')
            if neb_zi['orb']['orbit_id'] != zr_cs_ep['orb']['orbit_id']:
                raise ValueError(
                    f"NEB_Zr_initial 궤도 ({neb_zi['orb']['orbit_id']}) ≠ Zr{neb_zr_state}_cstar 궤도 ({zr_cs_ep['orb']['orbit_id']})"
                )
            neb_hops['Zr'] = _validate_g0_escape_hop(neb_zi, neb_zf, cell3, d04, 'NEB_Zr')
            cui_ni, cui_nf = neb_eps['NEB_CuI_initial'], neb_eps['NEB_CuI_final']
            if cui_ni['dop_typed'] != cui_nf['dop_typed']:
                raise ValueError('NEB_CuI 끝점 고정 도펀트 자리가 서로 다르다')
            cui_cs_ep = _inspect_g0_endpoint(inp, 'CuI_cstar', cell3, expected_set='forward')
            if cui_ni['orb']['orbit_id'] != cui_cs_ep['orb']['orbit_id']:
                raise ValueError(
                    f"NEB_CuI_initial 궤도 ({cui_ni['orb']['orbit_id']}) ≠ CuI_cstar 궤도 ({cui_cs_ep['orb']['orbit_id']})"
                )
            neb_hops['CuI'] = _validate_g0_escape_hop(cui_ni, cui_nf, cell3, d04, 'NEB_CuI')
        rows6 = {}
        hops_meta = {}
        for k in ('Zr', 'CuI'):
            e3k = inp['E3_escape'][k]
            chosen_u_dec = None
            u, d = e3k['uma'], e3k['dft']
            if not _all_ok([u, d]) or u.get('unit') != 'eV' or d.get('unit') != 'eV':
                raise KeyError(f'{k} 탈출 장벽이 ok · eV 아님 (C* 에 첫 껍질 공공이 없으면 ⑥ 을 못 본다 → 멈춤)')
            if k == 'Zr' and e3k.get('site') is not None:
                if e3k['site'] not in ('8c', '4b'):
                    raise ValueError(f"E3_escape.Zr site ({e3k['site']!r}) 는 '8c' 또는 '4b' 이어야 한다")
                if dft_lower_zr is not None and e3k['site'] != dft_lower_zr:
                    raise ValueError(f"E3_escape.Zr site ({e3k['site']!r}) ≠ DFT 최저 상태 ({dft_lower_zr!r})")
                if neb_zr_state is not None and e3k['site'] != neb_zr_state:
                    raise ValueError(f"E3_escape.Zr site ({e3k['site']!r}) ≠ 실제 NEB_Zr 끝점 자리 ({neb_zr_state!r})")
            if neb_eps:
                hi = neb_hops[k]
                ep_i_gh = neb_eps[f'NEB_{k}_initial']['gh']
                ep_f_gh = neb_eps[f'NEB_{k}_final']['gh']
                if not _nonblank_str(e3k.get('initial_geometry_hash')) or e3k['initial_geometry_hash'] != ep_i_gh:
                    raise ValueError(f'{k} E3 initial_geometry_hash 누락 또는 불일치')
                if not _nonblank_str(e3k.get('final_geometry_hash')) or e3k['final_geometry_hash'] != ep_f_gh:
                    raise ValueError(f'{k} E3 final_geometry_hash 누락 또는 불일치')
                exp_cs_gh = (c3_ref.get(f'geometry_hash_{neb_zr_state}') if k == 'Zr' else energy_gh_by_fwd_role.get('CuI_cstar'))
                if exp_cs_gh is not None and (not _nonblank_str(e3k.get('cstar_geometry_hash')) or e3k['cstar_geometry_hash'] != exp_cs_gh):
                    raise ValueError(f'{k} E3 cstar_geometry_hash 누락 또는 불일치')
                fam_h, stab_h = hi['fam'], hi['stab']
                spec_hop = _normalize_hop_notations(e3k, fam_h, stab_h, cell3.n_li, f'{k} E3 hop_id', required=False)
                if spec_hop is not None:
                    hk_spec, ha, hb = spec_hop
                    if hk_spec != hi['canon_key']:
                        raise ValueError(f"{k} E3 hop_id ({ha}→{hb}) ≠ 실제 NEB 끝점 홉 ({hi['from']}→{hi['to']})")
                cand_list = e3k.get('uma_escape_hops')
                if cand_list is not None or len(hi['hops']) > 1:
                    if not isinstance(cand_list, list) or not cand_list:
                        raise ValueError(f"{k} E3 허용 탈출 홉이 {len(hi['hops'])}개이므로 UMA 최저 홉 선정을 위한 uma_escape_hops 목록이 필수다")
                    seen_keys = {}
                    for idx_c, crow in enumerate(cand_list):
                        if not isinstance(crow, dict):
                            raise ValueError(f'{k} uma_escape_hops[{idx_c}] 항목이 dict 가 아니다')
                        cu = crow.get('uma')
                        if not is_ok(cu) or cu.get('unit') != 'eV':
                            raise ValueError(f'{k} uma_escape_hops[{idx_c}] uma 값이 ok · eV 가 아니다')
                        ck, ca, cb = _normalize_hop_notations(
                            crow, fam_h, stab_h, cell3.n_li, f'{k} uma_escape_hops[{idx_c}]', required=True
                        )
                        if ck not in hi['allowed_by_key']:
                            raise ValueError(f'{k} uma_escape_hops[{idx_c}] ({ca}→{cb}) 가 허용 escape_hops 밖이다')
                        if ck in seen_keys:
                            raise ValueError(f'{k} uma_escape_hops 에 대칭 동등 홉 중복: {ck}')
                        seen_keys[ck] = crow
                    if set(seen_keys) != set(hi['allowed_by_key']):
                        raise ValueError(f"{k} uma_escape_hops 가 허용 escape_hops 전체({len(hi['allowed_by_key'])}개)를 덮지 않는다")
                    min_u_dec = min(_to_dec(r_['uma']['value']) for r_ in seen_keys.values())
                    chosen_row = seen_keys[hi['canon_key']]
                    chosen_u_dec = _to_dec(chosen_row['uma']['value'])
                    if chosen_u_dec > min_u_dec:
                        raise ValueError(
                            f"{k} NEB 선택 홉({hi['from']}→{hi['to']}, UMA={chosen_u_dec} eV)이 "
                            f"UMA 최저 탈출 홉({min_u_dec} eV)이 아니다"
                        )
                    if _dec_sub(chosen_u_dec, u['value']).copy_abs() > Decimal('1e-9'):
                        raise ValueError(f"{k} E3 uma({u['value']}) ≠ 선택된 UMA 최저 탈출 홉({chosen_u_dec} eV)")
                    if not _nonblank_str(chosen_row.get('initial_geometry_hash')) or chosen_row['initial_geometry_hash'] != ep_i_gh:
                        raise ValueError(f'{k} 선택된 UMA 홉 initial_geometry_hash 누락 또는 ≠ NEB_{k}_initial')
                    if not _nonblank_str(chosen_row.get('final_geometry_hash')) or chosen_row['final_geometry_hash'] != ep_f_gh:
                        raise ValueError(f'{k} 선택된 UMA 홉 final_geometry_hash 누락 또는 ≠ NEB_{k}_final')
                hops_meta[k] = {'from': hi['from'], 'to': hi['to'], 'canon_key': list(hi['canon_key']),
                                'n_escape_hops': len(hi['hops']), 'initial_geometry_hash': ep_i_gh, 'final_geometry_hash': ep_f_gh}
            rows6[k] = _dec_sub(u['value'], d['value']).copy_abs() <= _to_dec(THRESH['G0_6_E3_abs'][0])
            if chosen_u_dec is not None:
                t6_dec = _to_dec(THRESH['G0_6_E3_abs'][0])
                chosen_pass = _dec_sub(chosen_u_dec, d['value']).copy_abs() <= t6_dec
                if chosen_pass != rows6[k]:
                    raise ValueError(
                        f"{k} E3 요약 uma({u['value']}) 판정({rows6[k]}) ≠ 선택된 UMA 홉 원값({chosen_u_dec} eV) 판정({chosen_pass}) — 경계 반올림 불일치 보류"
                    )
                rows6[k] = chosen_pass
        put('6', all(rows6.values()), per=rows6, zr_neb_state=neb_zr_state, zr_dft_ground_state=dft_lower_zr, hops=hops_meta)
    except (KeyError, TypeError, ValueError, TypedError) as e:
        put('6', None, why=str(e))
    passed = all(c['passed'] is True for c in crit.values()) and len(crit) == 6
    out_g0 = {'pass': passed, 'criteria': crit,
              'next': '통과 → E4 nscf · G1' if passed else '불통과 → UMA 순위를 내지 않고 멈춤 · 사용자 결정 (카드 §4 G0 · §9)'}
    if e4_structs:
        out_g0['e4_structures'] = e4_structs
    if e4_geoms:
        out_g0['e4_geometries'] = e4_geoms
    if e4_parents:
        out_g0['e4_parents'] = e4_parents
    return out_g0


def _g1_classify_one(v, t):
    v = check(v)
    if v['status'] in ('undefined', 'failed'):
        return None, '값이 없다 — 판정 못 함 (1 단계로 가지 않는다)'
    if v.get('unit') != 'eV':
        return None, f"단위 오류 ({v.get('unit')!r} ≠ 'eV') — 판정 못 함"
    if v['status'] == 'flagged' and 'metallic' in v['flags']:
        return False, 'metallic → 통과 쪽'
    if v['status'] != 'ok':
        return None, f"표지 {v.get('flags')} — 판정 못 함"
    d_raw = _e4_raw_gap_dec(v)
    u_raw = _e4_raw_gap_dec(v.get('undoped_reference'))
    if d_raw is not None and u_raw is not None:
        exact_dec = d_raw - u_raw
        if (_to_dec(v['value']) != _to_dec(float(exact_dec))
                or (_dec_cmp(v['value'], t) >= 0) != (_dec_cmp(exact_dec, t) >= 0)):
            return None, f"저장 Δgap ({v['value']!r}) ≠ 원 E4 십진 차이 ({exact_dec}) — 경계/정밀도 불일치 보류"
        return (True, '넓어짐') if _dec_cmp(exact_dec, t) >= 0 else (False, '좁아짐 · 문턱 안')
    return (True, '넓어짐') if _dec_cmp(v['value'], t) >= 0 else (False, '좁아짐 · 문턱 안')


def _verify_single_e4_proof(obj, label, manifest_sha256=None, require_prod=False):
    if not isinstance(obj, dict):
        return f'{label} E4 출처 기록이 dict 가 아니다'
    has_prod = any(obj.get(k_) is not None for k_ in ('e4_provenance_sha256', 'e4_manifest_sha256'))
    if require_prod and not has_prod:
        return f'{label} 에 봉인 매니페스트 결속 생산 e4_gap_record 출처가 없다 (일반 gap_record 또는 출처 없는 요약 거부)'
    if not has_prod:
        return None
    msha = obj.get('e4_manifest_sha256')
    if not _is_sha256_hex(msha):
        return f'{label} e4_manifest_sha256 가 유효한 64-hex 가 아니다'
    if manifest_sha256 is not None and msha.lower() != str(manifest_sha256).lower():
        return f'{label} e4_manifest_sha256 ({msha[:12]}…) ≠ 현재 봉인 매니페스트 ({str(manifest_sha256)[:12]}…)'
    if obj.get('e4_kgrid') != list(QE['e4_nscf_k']) or obj.get('e4_kshift') != list(QE['e4_nscf_shift']):
        return f"{label} E4 k-격자({obj.get('e4_kgrid')}/{obj.get('e4_kshift')}) ≠ 카드 정본({QE['e4_nscf_k']}/{QE['e4_nscf_shift']})"
    dg_ry = obj.get('e4_degauss_Ry')
    if not _num(dg_ry) or abs(float(dg_ry) - float(QE['degauss_Ry'])) > 1e-6:
        return f"{label} E4 SCF Gaussian 폭({dg_ry!r}) ≠ 카드 정본({QE['degauss_Ry']})"
    for hk in ('scf_sha256', 'nscf_sha256', 'structure_fingerprint', 'e4_provenance_sha256'):
        if not _is_sha256_hex(obj.get(hk)):
            return f'{label} 필수 E4 출처 해시 {hk} 누락 또는 형식 오류'
    comp = obj.get('composition')
    if not isinstance(comp, dict) or not comp:
        return f'{label} E4 조성(composition) 정보 누락'
    if require_prod and _canon_geom_payload(obj.get('structure_geometry')) is None:
        return f'{label} E4 실차원 구조 기하(structure_geometry) 누락 또는 형식 오류'
    e4_st = obj.get('e4_status')
    e4_fl = obj.get('e4_flags')
    if e4_st not in ('ok', 'flagged') or not isinstance(e4_fl, list) or not all(isinstance(x, str) and x for x in e4_fl):
        return f'{label} E4 원판정 상태/표지 형식 오류 ({e4_st!r}, {e4_fl!r})'
    if (e4_st == 'ok') != (len(e4_fl) == 0):
        return f'{label} E4 원판정 상태({e4_st})와 표지({e4_fl})가 모순된다'
    if not _num(obj.get('e4_gap_eV')):
        return f"{label} E4 원띠틈 값(e4_gap_eV)이 유한하지 않다 ({obj.get('e4_gap_eV')!r})"
    raw_n = obj.get('raw_cbm_minus_vbm_eV')
    raw_s = obj.get('scf_cbm_minus_vbm_eV')
    if raw_n is not None or raw_s is not None:
        if not (_num(raw_n) and _num(raw_s)):
            return f'{label} E4 원고유값 차이(raw/scf_cbm_minus_vbm_eV) 비유한 값'
        exp_metal = (_to_dec(raw_s) <= 0) or (_to_dec(raw_n) <= 0)
        exp_e4_fl = ['metallic'] if exp_metal else []
        exp_e4_st = 'flagged' if exp_metal else 'ok'
        exp_e4_gap = max(Decimal('0'), _to_dec(raw_n))
        if (e4_st != exp_e4_st or sorted(e4_fl) != exp_e4_fl
                or abs(_to_dec(obj['e4_gap_eV']) - exp_e4_gap) > Decimal('1e-9')):
            return f'{label} E4 원판정(status/flags/gap)이 SCF/NSCF 원고유값 금속 판정과 모순된다'
        if _to_dec(obj['e4_gap_eV']) != exp_e4_gap:
            return f"{label} E4 e4_gap_eV ({obj['e4_gap_eV']!r}) ≠ 원고유값 십진 띠틈 ({exp_e4_gap})"
    exp_dig = _e4_provenance_digest(
        obj, manifest_sha256=msha, kgrid=obj['e4_kgrid'], kshift=obj['e4_kshift'], degauss_Ry=dg_ry,
        e4_site=obj.get('e4_site'), e4_g0_parent=obj.get('e4_g0_parent'),
        e4_geometry_hash=obj.get('e4_geometry_hash'), e4_orbit_id=obj.get('e4_orbit_id'),
    )
    if obj['e4_provenance_sha256'].lower() != exp_dig.lower():
        return f'{label} e4_provenance_sha256 무결성 불일치 (사후 변조 또는 출처 삭제 검출)'
    for e4k, plaink in (('e4_site', 'site'), ('e4_g0_parent', 'g0_parent'),
                        ('e4_geometry_hash', 'geometry_hash'), ('e4_orbit_id', 'orbit_id')):
        if obj.get(e4k) is not None and obj.get(plaink) != obj.get(e4k):
            return f"{label} {plaink} ({obj.get(plaink)!r}) ≠ e4_gap_record 원본 {e4k} ({obj.get(e4k)!r})"
    return None


def _verify_g1_dgap_record(rec, role_label, *, manifest_sha256=None, g0_e4_structs=None,
                           g0_e4_geoms=None, dft_host_ref=None, require_prod=False):
    err = _verify_single_e4_proof(rec, role_label, manifest_sha256=manifest_sha256, require_prod=require_prod)
    if err:
        return err
    und = rec.get('undoped_reference')
    if require_prod:
        if not isinstance(und, dict):
            return f'{role_label} 에 무도핑 기준 출처(undoped_reference)가 없다'
        uerr = _verify_single_e4_proof(und, f'{role_label}.undoped_reference',
                                       manifest_sha256=manifest_sha256, require_prod=True)
        if uerr:
            return uerr
        if not _is_sha256_hex(rec.get('dgap_provenance_sha256')):
            return f'{role_label} dgap_provenance_sha256 누락 (dgap_record 경유 필수)'
        if rec['dgap_provenance_sha256'].lower() != _dgap_provenance_digest(rec, und).lower():
            return f'{role_label} dgap_provenance_sha256 무결성 불일치 (사후 변조 검출)'
        if _num(rec.get('e4_gap_eV')) and _num(und.get('e4_gap_eV')) and _num(rec.get('value')):
            if abs(_dec_sub(rec['e4_gap_eV'], und['e4_gap_eV']) - _to_dec(rec['value'])) > Decimal('1e-9'):
                return f'{role_label} Δgap 값 ≠ 도핑−무도핑 E4 원차이'
    elif isinstance(und, dict) and rec.get('dgap_provenance_sha256') is not None:
        if (not _is_sha256_hex(rec.get('dgap_provenance_sha256'))
                or rec['dgap_provenance_sha256'].lower() != _dgap_provenance_digest(rec, und).lower()):
            return f'{role_label} dgap_provenance_sha256 무결성 불일치'
    # FT P0-4: 검증된 두 E4 의 원판정(e4_status·e4_flags·e4_gap_eV)에서 Δgap 상태·표지·값 재유도 대조
    if isinstance(und, dict) and rec.get('e4_status') is not None and und.get('e4_status') is not None:
        d_fl = rec.get('e4_flags')
        u_fl = und.get('e4_flags')
        if not isinstance(d_fl, list) or not isinstance(u_fl, list):
            return f'{role_label} E4 원표지(e4_flags) 누락 또는 형식 오류'
        exp_fl = sorted(set(d_fl) | set(u_fl))
        exp_st = 'flagged' if exp_fl else 'ok'
        got_fl = list(rec.get('flags') or ())
        if rec.get('status') != exp_st or sorted(set(got_fl)) != exp_fl or len(got_fl) != len(exp_fl):
            return (f"{role_label} Δgap 상태/표지({rec.get('status')}, {got_fl}) ≠ "
                    f"두 E4 원판정 재유도({exp_st}, {exp_fl}) — 표지 변조/불일치 거부")
        if _num(rec.get('e4_gap_eV')) and _num(und.get('e4_gap_eV')) and _num(rec.get('value')):
            exact_dgap_dec = _e4_raw_gap_dec(rec) - _e4_raw_gap_dec(und)
            if _to_dec(rec['value']) != _to_dec(float(exact_dgap_dec)):
                return f"{role_label} 저장 Δgap ({rec['value']!r}) ≠ 원 E4 십진 차이 ({exact_dgap_dec})"
    if isinstance(und, dict):
        for hk in ('scf_sha256', 'nscf_sha256', 'structure_fingerprint', 'e4_provenance_sha256'):
            if rec.get(hk) is not None and und.get(hk) is not None and rec[hk] == und[hk]:
                return f'{role_label} 도핑 셀과 무도핑 기준이 같은 {hk} 를 공유한다 (자기 자신 차감 거부)'
        if und.get('composition') is not None and und['composition'] != G0_ROLE_COMPOSITION['undoped']:
            return f"{role_label} 무도핑 기준 조성({und['composition']}) ≠ 무도핑 호스트({G0_ROLE_COMPOSITION['undoped']})"
        ref_u_geom = dft_host_ref['phys_geom'] if dft_host_ref is not None else (g0_e4_geoms.get('undoped') if g0_e4_geoms else None)
        ref_u_fp = dft_host_ref['phys_fp'] if dft_host_ref is not None else (g0_e4_structs.get('undoped') if g0_e4_structs else None)
        if ref_u_geom is not None and und.get('structure_geometry') is not None:
            eq_u, why_u = _structures_physically_equivalent(und['structure_geometry'], ref_u_geom, cell_tol_A=5e-4, vol_rel_tol=5e-4)
            if not eq_u:
                return f'{role_label} 무도핑 기준 실차원 셀/좌표 ≠ 봉인 host.dft 3×3×3 구조 ({why_u})'
        elif ref_u_fp is not None and und.get('structure_fingerprint') is not None:
            if und['structure_fingerprint'] != ref_u_fp:
                return f'{role_label} 무도핑 기준 구조 지문 ≠ 봉인 host.dft 3×3×3 구조'
    exp_comp = G0_ROLE_COMPOSITION.get(f'E4_{role_label}')
    if exp_comp is not None and rec.get('composition') is not None and rec['composition'] != exp_comp:
        return f"{role_label} 도핑 조성({rec['composition']}) ≠ 역할 기대({exp_comp})"
    if require_prod or rec.get('e4_provenance_sha256') is not None:
        if g0_e4_geoms and g0_e4_geoms.get(role_label) and rec.get('structure_geometry') is not None:
            eq_r, why_r = _structures_physically_equivalent(rec['structure_geometry'], g0_e4_geoms[role_label])
            if not eq_r:
                return f'{role_label} E4 실차원 셀/좌표 ≠ G0 검증 E4_{role_label} DFT 이완 구조 ({why_r})'
        elif g0_e4_structs and g0_e4_structs.get(role_label) and rec.get('structure_fingerprint') is not None:
            if rec['structure_fingerprint'] != g0_e4_structs[role_label]:
                return f'{role_label} E4 구조 지문 ≠ G0 검증 E4_{role_label} DFT 이완 구조'
        if dft_host_ref is not None and rec.get('structure_geometry') is not None:
            ok_dc, why_dc = _cell_matches_dft_host(rec['structure_geometry'].get('axes_A'), dft_host_ref)
            if not ok_dc:
                return f'{role_label} E4 실차원 셀 ≠ 봉인 host.dft 3×3×3 셀 ({why_dc})'
    return None


def gate_g1(g0, dgap_zr=None, dgap_cui=None, dgap_zr_alt=None, zr_site_delta_eV=None, *,
            dgap_zr_8c=None, dgap_zr_4b=None, manifest_sha256=None, manifest=None, host_dft=None):
    """G1 (개정 2 · 전자 쪽 굳은 문 · Q6 2026-12-11 · P1-5 · FQ P0-3):
    G0 에서 검증된 Zr 8c−4b DFT 에너지 차를 직접 소비하고 8c/4b 두 자리를 식별·결속한다.
    봉인 매니페스트가 주어지면(공식 readout) 모든 E4 기록이 생산 e4_gap_record → dgap_record 를 거쳐
    봉인 SHA · G0 DFT 이완 구조 · 공통 무도핑 호스트 · 원출력 상이성을 만족해야 한다."""
    if manifest is not None:
        m_sha_v = verify_sealed(manifest)
        if manifest_sha256 is not None and str(manifest_sha256).lower() != m_sha_v.lower():
            return {'state': 'incomplete', 'why': 'gate_g1 manifest_sha256 ≠ 전달된 봉인 매니페스트 해시'}
        manifest_sha256 = m_sha_v
        if host_dft is None:
            host_dft = _get(manifest, 'host.dft')
    try:
        dft_host_ref = _sealed_dft_host_3x3x3(host_dft)
    except ValueError as e:
        return {'state': 'incomplete', 'why': str(e)}
    if g0.get('pass') is not True:
        return {'state': 'not_evaluated', 'why': 'G0 불통과 — G1 을 보지 않는다 (§4 G0 대로 멈춤)'}
    c3 = (g0.get('criteria') or {}).get('3') if isinstance(g0, dict) else None
    g0_delta = c3.get('dft_delta_eV_per_cell') if isinstance(c3, dict) else None
    if g0_delta is None:
        return {'state': 'incomplete', 'why': 'G0 검증 Zr 8c−4b DFT 에너지 차 (criteria.3.dft_delta_eV_per_cell) 가 없다 — Q6 판정 불가'}
    if not _num(g0_delta):
        return {'state': 'incomplete', 'why': f'G0 Zr 8c−4b DFT 에너지 차가 유한한 숫자가 아니다 ({g0_delta!r})'}
    delta = float(g0_delta)
    g0_delta_dec_raw = c3.get('dft_delta_eV_per_cell_decimal') if isinstance(c3, dict) else None
    if g0_delta_dec_raw is not None:
        if not _nonblank_str(g0_delta_dec_raw):
            return {'state': 'incomplete', 'why': f'G0 criteria.3 dft_delta_eV_per_cell_decimal 형식 오류 ({g0_delta_dec_raw!r})'}
        try:
            delta_dec = Decimal(g0_delta_dec_raw.strip())
        except InvalidOperation:
            return {'state': 'incomplete', 'why': f'G0 criteria.3 dft_delta_eV_per_cell_decimal 파싱 오류 ({g0_delta_dec_raw!r})'}
        if not delta_dec.is_finite() or abs(float(delta_dec) - delta) > 1e-12:
            return {'state': 'incomplete', 'why': 'G0 criteria.3 dft_delta_eV_per_cell_decimal ≠ dft_delta_eV_per_cell'}
    else:
        delta_dec = _to_dec(g0_delta)
    c3_tested = c3.get('tested') if isinstance(c3, dict) else None
    if c3_tested is not None:
        if not isinstance(c3_tested, bool):
            return {'state': 'incomplete', 'why': f'G0 criteria.3 tested 값이 bool 이 아니다 ({c3_tested!r})'}
        if g0_delta_dec_raw is not None and _g0_3_tested(delta_dec) != c3_tested:
            return {'state': 'incomplete', 'why': 'G0 criteria.3 tested 와 십진 dft_delta_eV_per_cell_decimal 이 모순된다'}
    if zr_site_delta_eV is not None:
        if not _num(zr_site_delta_eV):
            return {'state': 'incomplete', 'why': f'G1 zr_site_delta_eV 가 유한한 숫자가 아니다 ({zr_site_delta_eV!r})'}
        if abs(float(zr_site_delta_eV) - delta) > 1e-6:
            return {'state': 'incomplete',
                    'why': f'G1 zr_site_delta_eV ({float(zr_site_delta_eV):+.6f}) ≠ G0 검증 Zr 8c−4b DFT 차이 ({delta:+.6f} eV/cell)'}

    by_site = {'8c': None, '4b': None}

    def _bind_site(site, rec, src, require_site=True):
        if site not in ('8c', '4b'):
            return f"{src} 자리 표지 {site!r} 가 '8c'/'4b' 가 아니다"
        if type(rec) is not dict:
            return f'{src} 자료가 dict 가 아니다'
        if require_site and rec.get('site') != site:
            return f"{src} 에 명시적 site={site!r} 표지가 없거나 어긋난다 (받음 {rec.get('site')!r})"
        if rec.get('site') is not None and rec.get('site') != site:
            return f"{src} 의 site={rec.get('site')!r} ≠ {site!r}"
        if by_site[site] is not None:
            return f'Zr {site} 자리 E4 자료가 중복 지정됐다 ({src})'
        if isinstance(c3, dict):
            exp_gh = c3.get(f'geometry_hash_{site}')
            if exp_gh is not None:
                for gk in ('geometry_hash', 'g0_parent'):
                    if rec.get(gk) is not None and rec.get(gk) != exp_gh:
                        return f"{src} 의 {gk} ({rec.get(gk)!r}) ≠ G0 Zr {site} C* ({exp_gh!r})"
        by_site[site] = rec
        return None

    for site_k, rec, src in (('8c', dgap_zr_8c, 'dgap_zr_8c'), ('4b', dgap_zr_4b, 'dgap_zr_4b')):
        if rec is not None:
            err = _bind_site(site_k, rec, src, require_site=True)
            if err:
                return {'state': 'incomplete', 'why': err}
    for rec, src in ((dgap_zr, 'dgap_zr'), (dgap_zr_alt, 'dgap_zr_alt')):
        if rec is None:
            continue
        st = rec.get('site') if isinstance(rec, dict) else None
        if st is None:
            return {'state': 'incomplete', 'why': f"{src} 에 명시적 자리 표지 site ('8c'/'4b') 가 없다 — 순서 추정 거부"}
        err = _bind_site(st, rec, src, require_site=False)
        if err:
            return {'state': 'incomplete', 'why': err}
    if isinstance(by_site['8c'], dict) and isinstance(by_site['4b'], dict):
        for gk_sym in ('g0_parent', 'geometry_hash'):
            if (by_site['8c'].get(gk_sym) is not None) != (by_site['4b'].get(gk_sym) is not None):
                return {'state': 'incomplete',
                        'why': f'Zr 8c 와 4b 중 한쪽만 {gk_sym} 가 제공됐다 — 양쪽 모두 G0 C* 부모 해시를 일치시켜야 한다'}
        prov_keys = ('source_sha256', 'structure_fingerprint', 'orbit_id',
                     'source', 'source_path', 'scf_sha256', 'nscf_sha256', 'geometry_hash', 'g0_parent')
        p8 = {pk: by_site['8c'][pk].strip() for pk in prov_keys
              if isinstance(by_site['8c'].get(pk), str) and by_site['8c'][pk].strip()}
        p4 = {pk: by_site['4b'][pk].strip() for pk in prov_keys
              if isinstance(by_site['4b'].get(pk), str) and by_site['4b'][pk].strip()}
        for _side, _pd in ((by_site['8c'], p8), (by_site['4b'], p4)):
            _ld = _side.get('lineage_dir')
            if isinstance(_ld, str) and _ld.strip():
                try:
                    _ldn = _norm_save_dir(_ld)
                except ValueError:
                    _ldn = None
                if _ldn and _is_abs_qe_path(_ldn):
                    _pd['lineage_dir'] = _ldn
        common_pk = sorted(set(p8) & set(p4))
        if not common_pk:
            why_p = ('Zr 8c 와 4b E4 자료 양쪽 모두에 비어 있지 않은 도핑 출처 식별자가 필수다 — 출처 누락 복제 우회 거부'
                     if (not p8 or not p4)
                     else 'Zr 8c 와 4b E4 자료에 공통 대조 가능한 도핑 출처 키가 없다 — 서로 다른 도핑 구조임을 확인 불가')
            return {'state': 'incomplete', 'why': why_p}
        for pk in common_pk:
            if p8[pk] == p4[pk]:
                return {'state': 'incomplete', 'why': f'Zr 8c 와 4b E4 자료가 같은 출처 {pk} ({p8[pk]!r}) 를 공유한다 — 복제 거부'}
    lower_site = '8c' if delta_dec <= 0 else '4b'
    other_site = '4b' if lower_site == '8c' else '8c'

    t = THRESH['G1_dgap'][0]
    if dgap_cui is None:
        return {'state': 'incomplete', 'why': 'CuI Δgap 값이 없다 — 판정 못 함'}
    if type(dgap_cui) is not dict:
        return {'state': 'incomplete', 'why': 'dgap_cui 자료가 dict 가 아니다'}
    g0_e4_parents = g0.get('e4_parents') if isinstance(g0, dict) else None
    exp_cui_gh = g0_e4_parents.get('CuI') if isinstance(g0_e4_parents, dict) else None
    if exp_cui_gh is not None:
        for gk in ('geometry_hash', 'g0_parent'):
            if dgap_cui.get(gk) is not None and dgap_cui.get(gk) != exp_cui_gh:
                return {'state': 'incomplete', 'why': f"dgap_cui 의 {gk} ({dgap_cui.get(gk)!r}) ≠ G0 CuI C* ({exp_cui_gh!r})"}
    is_w_cui, label_cui = _g1_classify_one(dgap_cui, t)
    if is_w_cui is None:
        return {'state': 'incomplete', 'why': f'CuI Δgap {label_cui}'}

    near = (not c3_tested) if isinstance(c3_tested, bool) else _g1_zr_near(delta_dec)
    active_zr_sites = ('8c', '4b') if near else tuple(s_ for s_ in ('8c', '4b') if by_site[s_] is not None)
    if near:
        missing_sites = [s_ for s_ in ('8c', '4b') if by_site[s_] is None]
        if missing_sites:
            return {'state': 'incomplete',
                    'why': f'Zr 8c/4b 에너지 근접 (|ΔE|={abs(delta_dec)} < 0.10 eV/cell) 이나 자리 {missing_sites} E4 누락'}
    else:
        if by_site[lower_site] is None:
            return {'state': 'incomplete',
                    'why': f'G0 에서 Zr {lower_site} 가 더 낮으나 (ΔE={delta:+.4f} eV/cell) Zr {lower_site} E4 자료가 없다'}

    # FQ/FT P0-3+P0-4+P2: 생산 E4 출처·봉인 SHA·실차원 셀/원소별 PBC 동등성·원판정 표지 일치·CuI↔Zr 출력/부모 상이성·공통 호스트 검증
    require_prod = manifest_sha256 is not None
    g0_e4_structs = g0.get('e4_structures') if isinstance(g0, dict) else None
    g0_e4_geoms = g0.get('e4_geometries') if isinstance(g0, dict) else None
    active_e4 = [('CuI', dgap_cui)] + [(f'Zr{s_}', by_site[s_]) for s_ in active_zr_sites]
    for role_lbl, rec_e4 in active_e4:
        err_e4 = _verify_g1_dgap_record(rec_e4, role_lbl, manifest_sha256=manifest_sha256,
                                        g0_e4_structs=g0_e4_structs, g0_e4_geoms=g0_e4_geoms,
                                        dft_host_ref=dft_host_ref,
                                        require_prod=require_prod)
        if err_e4:
            return {'state': 'incomplete', 'why': err_e4}
    for s_ in active_zr_sites:
        rec_zr = by_site[s_]
        for dk in ('scf_sha256', 'nscf_sha256', 'structure_fingerprint', 'source_sha256', 'e4_provenance_sha256', 'g0_parent', 'geometry_hash'):
            vc = dgap_cui.get(dk)
            vz = rec_zr.get(dk)
            if isinstance(vc, str) and vc.strip() and isinstance(vz, str) and vz.strip() and vc.strip() == vz.strip():
                return {'state': 'incomplete',
                        'why': f'CuI 와 Zr {s_} E4 자료가 같은 {dk} ({vc!r}) 를 공유한다 — 원출력 재사용 거부'}
    und_refs = [(lbl_, rec_.get('undoped_reference')) for lbl_, rec_ in active_e4
                if isinstance(rec_.get('undoped_reference'), dict)]
    if len(und_refs) >= 2:
        l0, u0 = und_refs[0]
        for lk, uk in und_refs[1:]:
            for hk in ('scf_sha256', 'nscf_sha256', 'structure_fingerprint', 'e4_provenance_sha256'):
                if require_prod or (u0.get(hk) is not None or uk.get(hk) is not None):
                    if u0.get(hk) != uk.get(hk):
                        return {'state': 'incomplete',
                                'why': f'{l0} 와 {lk} 가 서로 다른 무도핑 기준({hk})을 사용했다 — 공통 무도핑 원본 필수'}

    widened, rows = [], {}
    zr_ambiguous = False
    if near:
        is_w_8c, label_8c = _g1_classify_one(by_site['8c'], t)
        if is_w_8c is None:
            return {'state': 'incomplete', 'why': f'Zr 8c Δgap {label_8c}'}
        is_w_4b, label_4b = _g1_classify_one(by_site['4b'], t)
        if is_w_4b is None:
            return {'state': 'incomplete', 'why': f'Zr 4b Δgap {label_4b}'}
        if is_w_8c != is_w_4b:
            zr_ambiguous = True
            rows['Zr'] = f'판정 불가 (8c/4b 근접 · E4 상반: 8c={label_8c} 대 4b={label_4b} → 사용자 결정)'
        else:
            if is_w_8c:
                widened.append('Zr')
            rows['Zr'] = f'{label_8c} (8c/4b 일치)'
    else:
        is_w_zr, label_zr = _g1_classify_one(by_site[lower_site], t)
        if is_w_zr is None:
            return {'state': 'incomplete', 'why': f'Zr {lower_site} Δgap {label_zr}'}
        if is_w_zr:
            widened.append('Zr')
        rows['Zr'] = f'{label_zr} ({lower_site})'
    if is_w_cui:
        widened.append('CuI')
    rows['CuI'] = label_cui
    if zr_ambiguous:
        state = 'user_decision'
    else:
        state = 'close' if len(widened) == 2 else ('user_decision' if len(widened) == 1 else 'pass')
    return {'state': state, 'per': rows, 'zr_site_delta_eV': delta, 'zr_ground_site': lower_site,
            'zr_sites_used': ['8c', '4b'] if near else [lower_site],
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


def stage1_allowed(g1, user_choice=None, root=ROOT):
    if g1.get('state') == 'pass':
        return True
    if g1.get('state') == 'user_decision':
        ok_dec, why_dec = verify_owner_decision(user_choice, expected_choice='proceed', root=root, expected_gate='G1')
        if ok_dec:
            return True
        raise GateRefused(f"1 단계 거부 — G1 user_decision 진행은 활성 사용자 결정 기록이 필요 ({why_dec})")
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
    """G4 (가): 3×3×3 대 4×4×4 — E2 |Δ| > 0.05 · ΔE3 (= 탈출 최소 − 먼 KRA) |Δ| > 0.04 (먼 KRA 도 · D13) → 그 양을 1 단계 대상 전부 4×4×4 로.
    P1-1: D13=both 일 때 탈출 경로가 undefined/실패여도 유효한 먼 KRA 차이를 독립 판정한다."""
    scope = need(dec, 'D13')
    out = {}
    for k in ('E2', 'E3_escape_min', 'E3_far_KRA'):
        check(small[k]), check(big[k])
        for tv in (small[k], big[k]):
            if tv['status'] in ('ok', 'flagged') and tv.get('unit') != 'eV':
                raise UnitMismatch(f'G4 {k} 단위는 eV 이어야 한다')
    if not _all_ok([small['E2'], big['E2']]):
        out['E2'] = None
    else:
        out['E2'] = abs(big['E2']['value'] - small['E2']['value']) > THRESH['G4_E2'][0]
    if not _all_ok([small['E3_escape_min'], small['E3_far_KRA'], big['E3_escape_min'], big['E3_far_KRA']]):
        out['dE3'] = None
    else:
        d_s = small['E3_escape_min']['value'] - small['E3_far_KRA']['value']
        d_b = big['E3_escape_min']['value'] - big['E3_far_KRA']['value']
        out['dE3'] = abs(d_b - d_s) > THRESH['G4_E3'][0]
    if scope == 'both':
        if not _all_ok([small['E3_far_KRA'], big['E3_far_KRA']]):
            out['far_KRA'] = None
        else:
            kd = abs(big['E3_far_KRA']['value'] - small['E3_far_KRA']['value'])
            out['far_KRA'] = kd > THRESH['G4_E3'][0]
    else:
        out['far_KRA'] = None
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


def _validate_g3_state(s, dec):
    """후보 상태의 G3 응력 기록 완전성·일관성 검증 (P1-6): raw stress_GPa 가 있으면 재판독하고,
    g3 dict 는 P_GPa · sigma_dev_GPa · flag 존재 및 문턱 일치까지 확인한다."""
    if 'stress_GPa' in s and s['stress_GPa'] is not None:
        try:
            calc = g3_stress(s['stress_GPa'], dec)
        except (ValueError, TypeError, OpenDecision) as e:
            return False, None, f'G3 stress_GPa 판독 오류: {e}'
        g3 = s.get('g3')
        if g3 is not None:
            if (not isinstance(g3, dict) or not _num(g3.get('P_GPa')) or not _num(g3.get('sigma_dev_GPa'))
                    or not isinstance(g3.get('flag'), bool)
                    or abs(float(g3['P_GPa']) - calc['P_GPa']) > 1e-6
                    or abs(float(g3['sigma_dev_GPa']) - calc['sigma_dev_GPa']) > 1e-6
                    or g3['flag'] != calc['flag']):
                return False, g3 if isinstance(g3, dict) else None, 'G3 저장 기록이 stress_GPa 재판독과 다르다'
        return True, calc, None
    g3 = s.get('g3')
    if not isinstance(g3, dict):
        return False, None, 'G3 응력 기록 없음'
    if (not _num(g3.get('P_GPa')) or not _num(g3.get('sigma_dev_GPa'))
            or float(g3['sigma_dev_GPa']) < 0 or not isinstance(g3.get('flag'), bool)):
        return False, g3, 'G3 응력 기록 불완전 (P_GPa · sigma_dev_GPa · flag 필수)'
    exp_flag = abs(float(g3['P_GPa'])) > THRESH['G3_P'][0] or float(g3['sigma_dev_GPa']) > THRESH['G3_sdev'][0]
    if g3['flag'] != exp_flag:
        return False, g3, f"G3 flag ({g3['flag']}) ≠ 문턱 재계산 ({exp_flag})"
    return True, g3, None


def _resolve_g4_for_rank(g4_raw, dec):
    """rank/readout 용 G4 완전성 검증 (P1-6): small/big 실자료는 gate_g4 로 재판독하고,
    부분 입력(small 만 등)이나 불완전·불일치 dict 는 거부한다."""
    if not isinstance(g4_raw, dict):
        return None, 'G4 4×4×4 탐침 결과 또는 활성 사용자 면제 결정이 없다'
    if 'small' in g4_raw or 'big' in g4_raw:
        if 'small' not in g4_raw or 'big' not in g4_raw:
            return None, 'G4 입력 불완전 — small(3×3×3) 과 big(4×4×4) 실자료가 둘 다 있어야 한다'
        try:
            return gate_g4(g4_raw['small'], g4_raw['big'], dec), None
        except (KeyError, TypeError, ValueError, TypedError, UnitMismatch, OpenDecision) as e:
            return None, f'G4 실자료 재판독 실패: {e}'
    if g4_raw.get('valid') is False or 'error' in g4_raw:
        return None, f"G4 입력 불완전/오류 ({g4_raw.get('error')})"
    exc = g4_raw.get('exceeded')
    redo = g4_raw.get('redo_at_444')
    cj = g4_raw.get('cannot_judge')
    if (not isinstance(exc, dict) or not isinstance(redo, (list, tuple)) or not isinstance(cj, (list, tuple))
            or not {'E2', 'dE3', 'far_KRA'}.issubset(exc.keys())
            or any(not (exc.get(k) is None or isinstance(exc.get(k), bool)) for k in ('E2', 'dE3', 'far_KRA'))):
        return None, 'G4 판정 결과 형식 불완전 (exceeded[E2/dE3/far_KRA] · redo_at_444 · cannot_judge 필수)'
    scope = need(dec, 'D13')
    exp_redo = {k for k in ('E2', 'dE3', 'far_KRA') if exc.get(k) is True}
    exp_cj = {k for k in ('E2', 'dE3', 'far_KRA') if exc.get(k) is None and not (k == 'far_KRA' and scope == 'dE3_only')}
    if set(redo) != exp_redo or set(cj) != exp_cj:
        return None, 'G4 판정 결과 내부 불일치 (exceeded ↔ redo_at_444 / cannot_judge)'
    return g4_raw, None


def _roster_spec_from_manifest(manifest):
    rows = _get(manifest, 'enumeration.roster')
    if not isinstance(rows, list) or not rows:
        raise GateRefused('봉인 매니페스트에 enumeration.roster 가 없다')
    spec = {}
    for r in rows:
        el, grp, site, kv = r['element'], r['group'], r['site'], r['k_V']
        entry = spec.setdefault(el, {'group': grp, 'states': {}})
        entry['states'][site] = kv
    return spec


def rank(entries, gates, dec, K=K_STAGE2, root=ROOT, *, manifest=None):
    """카드 §12 순위. G0 불통과 · G1 이 통과 아니면 거부 (문 연동 ⑨). status ≠ ok 인 열쇠 값은 '순위 보류' (⑧).
    P1-2/FK P1-10·11: 중복 후보 거부 · 봉인 매니페스트 전달 시 전체 명단/상태 집합/k_V/orbit_cstar/탈출 홉 독립 검증 ·
    엄격 bool(is True) · 후보·항목 범위 G3/G4 면제 및 results_seen=True 검증."""
    if gates.get('g0', {}).get('pass') is not True:
        raise GateRefused('G0 불통과 — UMA 순위를 내지 않는다 (§4 G0)')
    stage1_allowed(gates.get('g1', {}), gates.get('g1_user_choice'), root=root)
    tie_how = need(dec, 'D14')
    internal = need(dec, 'D15')
    need(dec, 'D05')
    mode = gates.get('g2_mode')
    if mode not in ('active', 'flag_only_user_decision'):
        raise GateRefused('G2 양성 대조 (Se_S) 판정이 없다')
    if not isinstance(entries, list):
        raise GateRefused('순위 입력 entries 가 목록이 아니다')
    seen_els, dup_els = set(), []
    for e in entries:
        if not isinstance(e, dict) or not isinstance(e.get('element'), str) or not e['element'].strip():
            raise GateRefused(f'순위 항목 element 가 유효한 문자열이 아니다: {e!r}')
        el = e['element']
        if el in seen_els:
            dup_els.append(el)
        seen_els.add(el)
    if dup_els:
        raise GateRefused(f'순위 입력에 중복 후보 원소가 있다: {sorted(set(dup_els))}')
    roster_spec = None
    roster_blockers = []
    n_cap_plan = O.N_CAP
    if manifest is not None:
        roster_spec = _roster_spec_from_manifest(manifest)
        n_cap_plan = int(_get(manifest, 'enumeration.n_cap') or O.N_CAP)
        req_els = {el for el, info in roster_spec.items() if info['group'] != 'ref'}
        missing_els = sorted(req_els - seen_els)
        if missing_els:
            roster_blockers.append(f'봉인 명단 누락 후보 ({len(missing_els)}건): {missing_els[:6]}')
        unknown_els = sorted(seen_els - set(roster_spec))
        if unknown_els:
            roster_blockers.append(f'봉인 명단에 없는 후보: {unknown_els}')
    out = {'ranked': [], 'held': [], 'references': [], 'internal': [], 'isoelectronic': [], 'out_of_ranking': [],
           'g2_mode': mode}
    for e in entries:
        el = e['element']
        grp = e.get('group')
        states_dict = e.get('states')
        base = {'element': el, 'group': grp, 'notes': []}
        if not isinstance(states_dict, dict) or not states_dict:
            out['held'].append(dict(base, why='상태 목록(states) 이 비어 있거나 dict 가 아니다'))
            roster_blockers.append(f'{el}: 상태 목록 누락')
            continue
        if roster_spec is not None and el in roster_spec:
            exp_info = roster_spec[el]
            if grp != exp_info['group']:
                msg = f"그룹 불일치 ({grp!r} ≠ 봉인 {exp_info['group']!r})"
                out['held'].append(dict(base, why=msg))
                roster_blockers.append(f'{el}: {msg}')
                continue
            exp_st = exp_info['states']
            if set(states_dict.keys()) != set(exp_st.keys()):
                miss_st = sorted(set(exp_st) - set(states_dict))
                extra_st = sorted(set(states_dict) - set(exp_st))
                msg = f'필수 상태 집합 불일치 (누락 {miss_st} · 미지정 {extra_st})'
                out['held'].append(dict(base, why=msg))
                roster_blockers.append(f'{el}: {msg}')
                continue
            bad_kv = [sk for sk, sv in states_dict.items()
                      if not isinstance(sv, dict) or isinstance(sv.get('k_V'), bool) or sv.get('k_V') != exp_st[sk]]
            if bad_kv:
                msg = f'상태 {bad_kv} 의 k_V 가 봉인 명단과 다르다'
                out['held'].append(dict(base, why=msg))
                roster_blockers.append(f'{el}: {msg}')
                continue
            # 봉인 명단 모드에서는 선택 전 모든 상태의 orbit_cstar 도 정본 열거와 대조한다
            orbit_bad = None
            for sk, sv in states_dict.items():
                oc = sv.get('orbit_cstar')
                if oc is None:
                    orbit_bad = f'{sk}: orbit_cstar 누락 — 봉인 열거 계획과 대조 불가'
                    break
                try:
                    parse_and_verify_orbit_id(oc, sk, exp_st[sk], n=3, n_cap=n_cap_plan)
                except ValueError as exc:
                    orbit_bad = f'{sk}: {exc}'
                    break
                if sv.get('searched_orbits') is not None:
                    exp_orbs = expected_orbits_for_family(sk, exp_st[sk], n=3, n_cap=n_cap_plan)
                    if not isinstance(sv['searched_orbits'], (list, tuple)) or set(sv['searched_orbits']) != set(exp_orbs):
                        orbit_bad = f'{sk}: searched_orbits 가 봉인 열거({len(exp_orbs)}개) 와 다르다'
                        break
            if orbit_bad:
                out['held'].append(dict(base, why=orbit_bad))
                roster_blockers.append(f'{el}: {orbit_bad}')
                continue
        st, notes = choose_state(states_dict)
        base = {'element': el, 'group': grp, 'notes': notes}
        if st is None:
            out['held'].append(dict(base, why=notes[0]))
            continue
        s = states_dict[st]
        kv = s['k_V']
        oc = s.get('orbit_cstar')
        if oc is not None:
            try:
                parse_and_verify_orbit_id(oc, st, kv, n=3, n_cap=n_cap_plan)
            except ValueError as exc:
                msg = f'알 수 없는/비정규 orbit_cstar: {exc}'
                out['held'].append(dict(base, state=st, orbit_cstar=oc, why=msg))
                roster_blockers.append(f'{el}: {msg}')
                continue
            if kv >= 1:
                try:
                    hplan = expected_escape_hops_for_orbit(oc, st, kv, dec, n=3, n_cap=n_cap_plan)
                except (ValueError, OpenDecision) as exc:
                    msg = f'C* 탈출 홉 도출 실패: {exc}'
                    out['held'].append(dict(base, state=st, orbit_cstar=oc, why=msg))
                    roster_blockers.append(f'{el}: {msg}')
                    continue
                if s.get('escape_present') is not hplan['has_first_shell_vacancy']:
                    msg = (f"escape_present ({s.get('escape_present')!r}) ≠ C* 기하 도출 첫 껍질 공공 여부 "
                           f"({hplan['has_first_shell_vacancy']})")
                    out['held'].append(dict(base, state=st, orbit_cstar=oc, why=msg))
                    roster_blockers.append(f'{el}: {msg}')
                    continue
                if s.get('escape_hop_ids') is not None:
                    ehids = s['escape_hop_ids']
                    if (not isinstance(ehids, (list, tuple)) or len(ehids) != len(set(ehids))
                            or set(ehids) != set(hplan['hop_ids'])):
                        msg = f"escape_hop_ids ({ehids!r}) ≠ C* 기하 도출 홉 ({hplan['hop_ids']})"
                        out['held'].append(dict(base, state=st, orbit_cstar=oc, why=msg))
                        roster_blockers.append(f'{el}: {msg}')
                        continue
                elif s.get('escape_profiles') is not None:
                    eprofs = s['escape_profiles']
                    pids = [p.get('hop_id') for p in eprofs] if isinstance(eprofs, (list, tuple)) else None
                    if pids is None or any(p is None for p in pids) or len(pids) != len(set(pids)) or set(pids) != set(hplan['hop_ids']):
                        msg = f"escape_profiles hop_id ({pids!r}) ≠ C* 기하 도출 홉 ({hplan['hop_ids']})"
                        out['held'].append(dict(base, state=st, orbit_cstar=oc, why=msg))
                        roster_blockers.append(f'{el}: {msg}')
                        continue
                elif roster_spec is not None and hplan['has_first_shell_vacancy']:
                    msg = '탈출 홉 ID (escape_hop_ids 또는 escape_profiles) 누락 — C* 기하 도출 홉과 대조 불가'
                    out['held'].append(dict(base, state=st, orbit_cstar=oc, why=msg))
                    roster_blockers.append(f'{el}: {msg}')
                    continue
        g3_valid, g3_rec, g3_err = _validate_g3_state(s, dec)
        row = dict(base, state=st, k_V=kv, E1_corr=s['E1_corr'], orbit_cstar=oc,
                   states_E1_corr={k: v['E1_corr'] for k, v in states_dict.items()}, G3=g3_rec,
                   g3_valid=g3_valid, g3_error=g3_err,
                   g3_444_verified=(s.get('g3_444_verified') is True), g3_waiver=s.get('g3_waiver'))
        tier = g2_tier(s['E1_corr'], dec)
        row['G2_tier'] = tier
        if tier == 2:
            row['notes'] = row['notes'] + ['준안정']
        if tier == 3 and mode != 'active':
            row['notes'] = row['notes'] + ['G2 층 3 (G2 는 표지만 · 사용자 결정)']
        if kv == 0:
            mark = {'ref': '기준', 'internal': '내부 대조'}.get(grp)
            out['isoelectronic'].append(dict(row, mark=mark) if mark else row)          # 등전자 표 (순위 밖 · Se_S · Cu_Li 같이)
            if grp == 'ref':
                out['references'].append(dict(row, mark='기준'))
            continue
        if grp == 'ref' or (grp == 'internal' and internal == 'marked'):
            mark = '기준' if grp == 'ref' else '내부 대조'
            rec = dict(row, mark=mark, E_eff_record=e_eff(s['E2'], s['E3_escape_min'], s['E3_far_KRA'], s.get('escape_present')))
            out['references' if grp == 'ref' else 'internal'].append(rec)        # 순위 자리를 차지하지 않는다 (기록)
            continue
        if tier is None:
            out['held'].append(dict(row, why='E1_corr 이 ok 아님'))
            continue
        if mode == 'active' and tier == 3:
            out['out_of_ranking'].append(dict(row, why='G2 층 3 (E1_corr > 1.0)'))
            continue
        ee = e_eff(s['E2'], s['E3_escape_min'], s['E3_far_KRA'], s.get('escape_present'))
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
    provisional = [r['element'] for r in order[:K]]
    blockers = list(roster_blockers)
    if mode != 'active':
        g2_ok, _ = verify_owner_decision(gates.get('g2_user_decision'), expected_choice='proceed', root=root, expected_gate='G2')
        if not g2_ok:
            blockers.append('Se_S 가 G2 층 1 에 못 들었다 — G2 를 순위 기준에서 빼고 표지만 (문턱은 그대로) · 사용자 결정')
    g4, g4_err = _resolve_g4_for_rank(gates.get('g4'), dec)

    def _g4_waived_for(items_req):
        w = gates.get('g4_waiver')
        if w is None:
            return False
        if not order:
            return verify_owner_decision(w, expected_choice='waive', root=root, expected_gate='G4',
                                         required_items=items_req or None)[0]
        return all(verify_owner_decision(w, expected_choice='waive', root=root, expected_gate='G4',
                                         candidate=r['element'], required_items=items_req or None)[0]
                   for r in order)

    g4_redo_done = (gates.get('g4_redo_completed') is True)
    if g4_redo_done and gates.get('g4_redo_items') is not None and g4 is not None:
        ri = gates.get('g4_redo_items')
        if not isinstance(ri, (list, tuple)) or not set(g4.get('redo_at_444') or []).issubset(set(ri)):
            g4_redo_done = False
    if g4 is None:
        if not _g4_waived_for(['missing_g4']):
            blockers.append(g4_err)
    else:
        if g4.get('cannot_judge') and not _g4_waived_for(g4.get('cannot_judge')):
            blockers.append(f"G4 판정 불가 항목 ({g4['cannot_judge']}) — 확인 또는 해당 후보·항목 명시 사용자 면제 결정 필요")
        if g4.get('redo_at_444') and not g4_redo_done and not _g4_waived_for(g4.get('redo_at_444')):
            blockers.append(f"G4 4×4×4 재계산 대상 ({g4['redo_at_444']}) 미완료 — 완료 또는 해당 후보·항목 명시 사용자 면제 결정 필요")
    g3_missing, g3_unresolved = [], []
    for r in order:
        cand_waived = (
            (r.get('g3_waiver') is not None and verify_owner_decision(
                r.get('g3_waiver'), expected_choice='waive', root=root, expected_gate='G3', candidate=r['element'])[0])
            or (gates.get('g3_waiver') is not None and verify_owner_decision(
                gates.get('g3_waiver'), expected_choice='waive', root=root, expected_gate='G3', candidate=r['element'])[0])
        )
        if not r.get('g3_valid'):
            if not cand_waived:
                g3_missing.append(r['element'])
        elif r['G3']['flag'] is True:
            if not ((r.get('g3_444_verified') is True) or cand_waived):
                g3_unresolved.append(r['element'])
    if g3_missing:
        blockers.append(f'G3 응력 기록 누락/불완전 후보 ({g3_missing}) — 응력 판독 또는 해당 후보 명시 면제 결정 필요')
    if g3_unresolved:
        blockers.append(f'G3 응력 표지 후보 ({g3_unresolved}) 4×4×4 E1 재검 또는 해당 후보 명시 면제 결정 없음')
    if blockers:
        out['stage2'] = []
        out['provisional_stage2'] = provisional
        out['stage2_blocked_reasons'] = blockers
        out['user_decision_required'] = ' · '.join(blockers)
    else:
        out['stage2'] = provisional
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


def host_prim_volume(prim_cell):
    """UMA 이완 프리미티브 fcc 셀 (3×3 Å) 의 부피 (Å³). fcc 기하가 아니면 ValueError."""
    O.a_conv_from_prim(prim_cell)
    v = float(abs(np.linalg.det(np.asarray(prim_cell, float))))
    if not _num(v) or v <= 0:
        raise ValueError(f'프리미티브 셀 부피가 유효하지 않다 ({v!r})')
    return v


def check_b0_schedule(volumes, v_ref, expected_fractions, tol=B0_FRAC_TOL):
    """입력 E(V) 부피점이 호스트 기준 부피 × D11 비준 비율과 일치하는지 검사한다 (예: ±6% vs ±3% 거부)."""
    if not _num(v_ref) or v_ref <= 0:
        raise ValueError(f'기준 호스트 부피 V_ref 가 유효하지 않다 ({v_ref!r})')
    V = [float(v) for v in volumes]
    ef = sorted(float(x) for x in expected_fractions)
    if len(V) != len(ef) or not all(math.isfinite(x) and x > 0 for x in V):
        raise ValueError(f'B₀ 부피점 {len(V)} 개 ≠ 기대 {len(ef)} 개 또는 비유한 값')
    V_sorted = sorted(V)
    actual = [v / float(v_ref) for v in V_sorted]
    diffs = [abs(a - e) for a, e in zip(actual, ef)]
    if max(diffs) > tol:
        raise ValueError(
            f'입력 부피 비율 {[round(x, 4) for x in actual]} ≠ D11 비준 비율 {ef} '
            f'(최대 오차 {max(diffs):.4f} > 허용 {tol}; V_ref={v_ref:.4f} Å³)'
        )
    return actual


def fit_b0(volumes, energies, expected_fractions=None, v_ref=None, tol=B0_FRAC_TOL):
    """UMA Li₂S B₀ — 7 점 E(V) BM3 (ase.eos). 7 점이 아니거나 · 최저가 끝점이거나 · V₀ 가 범위 밖이거나
    (expected_fractions · v_ref 가 주어지면) D11 부피 일정과 어긋나면 멈춘다."""
    from ase.eos import EquationOfState
    from ase.units import kJ
    V = [float(v) for v in volumes]
    E = [float(e) for e in energies]
    if len(V) != 7 or len(E) != 7:
        raise ValueError(f'B₀ 는 7 점 E(V) (받음 {len(V)} · {len(E)})')
    if len(set(V)) != 7 or not all(math.isfinite(x) for x in V + E):
        raise ValueError('부피가 겹치거나 값이 유한하지 않다')
    actual_fr = None
    if expected_fractions is not None or v_ref is not None:
        if expected_fractions is None or v_ref is None:
            raise ValueError('B₀ 부피 일정 검사는 expected_fractions 와 v_ref 둘 다 필요하다')
        actual_fr = check_b0_schedule(V, v_ref, expected_fractions, tol=tol)
    order = sorted(range(7), key=lambda i: V[i])
    V = [V[i] for i in order]
    E = [E[i] for i in order]
    im = int(np.argmin(E))
    if im in (0, 6):
        raise ValueError('최저 에너지가 끝점이다 — 부피 범위가 최소를 안 감쌌다')
    v0, e0, B = EquationOfState(V, E, eos='birchmurnaghan').fit()
    if not (_num(v0) and v0 > 0 and V[0] < v0 < V[-1]):
        raise ValueError(f'V₀ {v0!r} 가 유한한 양수가 아니거나 범위 밖')
    b0_gpa = float(B / kJ * 1.0e24) if _num(B) else float('nan')
    if not (_num(b0_gpa) and b0_gpa > 0):
        raise ValueError(f'적합 B₀ ({b0_gpa!r} GPa) 가 유한한 양수가 아니다')
    if not _num(e0):
        raise ValueError(f'적합 E₀ ({e0!r} eV) 가 유한하지 않다')
    out = {'V0_A3': float(v0), 'E0_eV': float(e0), 'B0_GPa': b0_gpa, 'eos': 'birchmurnaghan', 'n_points': 7,
           'volumes_A3': V, 'energies_eV': E}
    if actual_fr is not None:
        out['actual_volume_fractions'] = actual_fr
    return out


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


def _qe_complete_text(nelec, blocks, *, calc='nscf', smearing=False, converged=True, qe_line=None,
                      nat=2, vol=1000.0, save_dir=None, read_dir=None, job_done=True, nk=None, nbnd=None,
                      high_verbosity=True, kpts=None, include_sites=True, include_axes=True):
    nb = nbnd if nbnd is not None else (len(blocks[0]) if blocks else 8)
    nk_val = nk if nk is not None else len(blocks)
    if kpts is None:
        kpts = [(0.5 * i / max(1, nk_val - 1) if nk_val > 1 else 0.0, 0.0, 0.0) for i in range(nk_val)]
    wk = 2.0 / max(1, len(kpts))
    L = ['     Program PWSCF v.7.4.1 starts on  1Dec2026 at 10:00:00 ']
    if include_axes:
        L += [
            '     lattice parameter (alat)  =      10.0000  a.u.',
            '     a(1) = (   1.000000   0.000000   0.000000 )',
            '     a(2) = (   0.000000   1.000000   0.000000 )',
            '     a(3) = (   0.000000   0.000000   1.000000 )',
        ]
    L += [
        f'     unit-cell volume          =    {vol:.4f} (a.u.)^3',
        f'     number of atoms/cell      =           {nat}',
        f'     number of electrons       =       {nelec:.2f}',
        f'     number of Kohn-Sham states=           {nb}',
    ]
    if include_sites:
        L.append('     site n.     atom                  positions (alat units)')
        for idx_s in range(1, nat + 1):
            el = 'Li' if idx_s % 2 else 'S'
            L.append(f'     {idx_s:4d}           {el:<2s}  tau({idx_s:4d}) = (  {0.01 * idx_s:9.5f}  0.00000  0.00000 )')
        L.append('')
    L.append(f'     number of k points=    {nk_val}' + ('  Gaussian smearing, width (Ry)=  0.0050' if smearing else ''))
    table_names = ['cart. coord. in units 2pi/alat'] + (['cryst. coord.'] if high_verbosity else [])
    for tname in table_names:
        L.append('                       ' + tname)
        for j, (kx, ky, kz) in enumerate(kpts, 1):
            L.append(f'        k({j:5d}) = ({kx:12.7f}{ky:12.7f}{kz:12.7f}), wk = {wk:10.7f}')
        L.append('')
    if read_dir is not None:
        L += ['     The potential is recalculated from file :', f'     {read_dir}/charge-density']
    if calc == 'scf':
        L.append('     End of self-consistent calculation')
        L.append('     convergence has been achieved in  10 iterations' if converged
                 else '     convergence NOT achieved after 200 iterations: stopping')
    elif calc == 'nscf':
        L.append('     End of band structure calculation')
    for j, b in enumerate(blocks):
        kx, ky, kz = kpts[j] if j < len(kpts) else (0.0, 0.0, 0.0)
        L += ['', f'          k ={kx:7.4f}{ky:7.4f}{kz:7.4f} (  100 PWs)   bands (ev):', '',
              '   ' + '  '.join(f'{x:8.4f}' for x in b), '']
    if calc == 'scf' and smearing:
        L.append('     the Fermi energy is     0.5000 ev')
    if qe_line is None and calc == 'nscf' and not smearing and blocks:
        nocc = int(round(nelec / 2))
        if nocc >= 1 and all(len(b) > nocc for b in blocks):
            qe_line = (max(b[nocc - 1] for b in blocks), min(b[nocc] for b in blocks))
    if qe_line:
        L.append(f'     highest occupied, lowest unoccupied level (ev):    {qe_line[0]:.4f}   {qe_line[1]:.4f}')
    if save_dir is not None:
        L.append(f'     Writing all to output data dir {save_dir}/ :')
    if job_done:
        L.append('   JOB DONE.')
    return '\n'.join(L) + '\n'


def _qe_complete_pair(nelec, blocks_scf, blocks_nscf, *, qe_line=None, nat=2, vol=1000.0,
                      save_dir='./tmp/zr.save', read_dir='./tmp/zr.save',
                      scf_converged=True, scf_smearing=True, nscf_smearing=False, nscf_job_done=True,
                      nscf_nk=None, nscf_nbnd=None, high_verbosity=True, kpts_nscf=None,
                      include_sites=True, include_axes=True):
    scf = _qe_complete_text(nelec, blocks_scf, calc='scf', smearing=scf_smearing, converged=scf_converged,
                            nat=nat, vol=vol, save_dir=save_dir, job_done=True, high_verbosity=high_verbosity,
                            include_sites=include_sites, include_axes=include_axes)
    nscf = _qe_complete_text(nelec, blocks_nscf, calc='nscf', smearing=nscf_smearing, qe_line=qe_line,
                             nat=nat, vol=vol, read_dir=read_dir, job_done=nscf_job_done, nk=nscf_nk, nbnd=nscf_nbnd,
                             high_verbosity=high_verbosity, kpts=kpts_nscf,
                             include_sites=include_sites, include_axes=include_axes)
    return scf, nscf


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

    def _neb_pos(n_img, at0, at1, spect_bump=None):
        arr = [at0.positions + (at1.positions - at0.positions) * (i / (n_img - 1)) for i in range(n_img)]
        if spect_bump is not None:
            idx_, vec_ = spect_bump
            arr[n_img // 2] = arr[n_img // 2].copy()
            arr[n_img // 2][idx_] += vec_
        return arr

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
    pc = pick_cstar(cfgs, expected_orbits=['A', 'B', 'C'])
    chk(pc['cstar']['orbit_id'] == 'B' and pc['n_reconstructed'] == 1 and pc['global_min_is_flagged'],
        '② 재구성된 더 낮은 배치 (A) 는 C* 에서 빠지고 에너지는 기록 (표지 포함 최저 = A)')
    chk(raises(lambda: pick_cstar(cfgs[:1]), ValueError),
        '② FH P1-7 음성: expected_orbits 생략 시 pick_cstar 즉시 거부 (누락 후보 complete=True 차단)')
    rel = [{'w': 1, 'orbit_id': 'R1', 'energy': apply_site_check(ok(-399.9, 'eV/cell'), sc1)},
           {'w': 2, 'orbit_id': 'R2', 'energy': ok(-399.0, 'eV/cell')}, {'w': 3, 'orbit_id': 'R3', 'energy': ok(-398.8, 'eV/cell')}]
    r2 = e2_record(pc['cstar']['energy'], rel, 3)
    chk(r2['released_winner']['w'] == 2 and r2['excluded'] == [1] and abs(r2['E2']['value'] - (-0.5)) < 1e-12,
        '② 재구성된 풀어낸 상태는 E2 에서 빠진다 (w 1 제외 → w 2 · E2 = −0.5 eV)')
    allrec = [dict(r, energy=apply_site_check(r['energy'], sc1)) for r in rel]
    chk(e2_record(pc['cstar']['energy'], allrec, 3)['E2']['status'] == 'undefined', "② 다 재구성이면 E2 = 정의 안 됨 ('만 남음')")
    # P0-3 (Probe 4): 호스트 Li↔S 맞바꿈 (안티사이트) → site_reconstructed · 에너지 status ≠ ok
    syms_z = at.get_chemical_symbols()
    i_li, i_s = syms_z.index('Li'), syms_z.index('S')
    pos_anti = at.positions.copy()
    pos_anti[[i_li, i_s]] = pos_anti[[i_s, i_li]]
    sc_anti = site_check(pos_anti, cell, a, sm, dop)
    chk(sc_anti['reconstructed'] and len(sc_anti['sublattice_swaps']) == 2
        and apply_site_check(ok(0.0, 'eV/cell'), sc_anti)['status'] == 'flagged',
        '② P0-3 음성: 호스트 Li↔S 안티사이트 맞바꿈 → site_reconstructed · 에너지 status flagged')
    sc_anti_sym = site_check(pos_anti, cell, a, sm, dop, symbols=syms_z)
    chk(sc_anti_sym['species_swaps'] != [] and any('원소 종 불일치' in r for r in sc_anti_sym['reasons']),
        '② P0-3 음성: symbols 전달 시 원소 종 불일치 사유도 기록')
    # P0-3 (Probe 3): 중복 orbit_id 거부 · 예상 궤도 누락 vs 재구성 제외 구분
    dup_cfg = {'orbit_id': 'same-id', 'energy': ok(0.0, 'eV/cell')}
    chk(raises(lambda: pick_cstar([dup_cfg, dup_cfg]), ValueError)
        and raises(lambda: pick_cstar([dup_cfg, dup_cfg], expected_orbits=['same-id']), ValueError),
        '② P0-3 음성: 중복 orbit_id → pick_cstar 즉시 거부 (C* = 차점 불가)')
    pc_exp_ok = pick_cstar(cfgs, expected_orbits=['A', 'B', 'C'])
    pc_exp_miss = pick_cstar(cfgs[:2], expected_orbits=['A', 'B', 'C'])
    pc_exp_fail = pick_cstar(cfgs[:2] + [{'orbit_id': 'C', 'energy': failed('미수렴', 'eV/cell')}], expected_orbits=['A', 'B', 'C'])
    chk(pc_exp_ok['complete'] and pc_exp_ok['reconstructed_orbits'] == ['A'] and pc_exp_ok['missing_orbits'] == []
        and not pc_exp_miss['complete'] and pc_exp_miss['missing_orbits'] == ['C'] and pc_exp_miss['energy']['status'] == 'failed'
        and pc_exp_miss['cstar'] is None and not pc_exp_fail['complete'] and pc_exp_fail['failed_orbits'] == ['C']
        and pc_exp_fail['energy']['status'] == 'failed'
        and raises(lambda: pick_cstar(cfgs, expected_orbits=['A', 'B']), ValueError),
        '② P0-3: 열거 궤도 완전성 — 재구성 제외(ok) · 누락(failed) · 미완결(failed) · 미지정 ID(ValueError) 구분')
    prof_rec = neb_profile([0.0, 0.2, 0.1], True, _neb_pos(3, at, moved), kmv, at.cell.array)
    chk(prof_rec['KRA']['status'] == 'ok' and prof_rec['spectator_max_A'] is not None,
        '② (대조) 전 영상 좌표가 있는 정상 끝점 NEB 는 값이 있다')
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

    # ⑤ 금속 · P0-4 완결성 · 계보
    blk_m = [[-5.0, -1.0, 0.5, 3.0], [-4.5, 0.8, 0.9, 3.5]]
    blk_i = [[-5.0, -1.0, 2.0, 3.0], [-4.5, -0.5, 2.5, 3.5]]
    scf_m, nscf_m = _qe_complete_pair(4, blk_m, blk_m)
    gm = gap_record(scf_m, nscf_m)
    chk(gm['status'] == 'flagged' and gm['flags'] == ['metallic'] and gm['value'] == 0.0 and gm['raw_cbm_minus_vbm_eV'] < 0,
        '⑤ 띠가 겹친 셀 → metallic · gap = 0 (음수 −0.3 을 안 낸다)')
    scf_i, nscf_i = _qe_complete_pair(4, blk_i, blk_i, qe_line=(-0.5, 2.0))
    gi = gap_record(scf_i, nscf_i, expected_nk_nscf=2, expected_nbnd_nscf=4)
    chk(gi['status'] == 'ok' and abs(gi['value'] - 2.5) < 1e-9, '⑤ 음성: 띠틈이 있는 셀은 ok 2.5 eV (표지 없음)')
    chk(gap_record(scf_m, nscf_i)['flags'] == ['metallic'], '⑤ SCF (smearing) 에서 겹치면 nscf 가 띠틈을 보여도 metallic (금속 지킴 먼저)')
    _, badq = _qe_complete_pair(4, blk_i, blk_i, qe_line=(-0.5, 3.0))
    chk(gap_record(scf_i, badq)['status'] == 'failed', '⑤ 음성: nscf 띠가 QE 자체 HOMO/LUMO 와 어긋나면 failed (판독 무효 · 값 없음)')
    dg = dgap_record(gm, gi)
    chk(dg['status'] == 'flagged' and 'metallic' in dg['flags'], '⑤ Δgap 에 metallic 이 따라간다')
    # P0-4 (Probe 8) 음성 시험들
    trunc = _qe_fake(4, [[-3.0, -2.0, 1.0, 2.0]])
    g_trunc = gap_record(trunc, trunc)
    _, nscf_no_done = _qe_complete_pair(4, blk_i, blk_i, nscf_job_done=False)
    _, nscf_short_k = _qe_complete_pair(4, blk_i, blk_i[:1], nscf_nk=2)
    _, nscf_short_b = _qe_complete_pair(4, blk_i, blk_i, nscf_nbnd=8)
    _, nscf_smear = _qe_complete_pair(4, blk_i, blk_i, nscf_smearing=True, qe_line=(-0.5, 2.0))
    scf_nc, _ = _qe_complete_pair(4, blk_i, blk_i, scf_converged=False)
    _, nscf_other_dir = _qe_complete_pair(4, blk_i, blk_i, read_dir='./tmp/other.save')
    _, nscf_other_nat = _qe_complete_pair(4, blk_i, blk_i, nat=80)
    nscf_2nd_head = nscf_i + '     Program PWSCF v.7.4.1 starts\n     number of electrons       =       4.00\n'
    nscf_smear_fermi = nscf_smear.replace('   JOB DONE.', '     the Fermi energy is     0.5000 ev\n   JOB DONE.')
    scf_fix_homo = _qe_complete_text(4, blk_i, calc='scf', smearing=False, converged=True, qe_line=(-0.5, 2.0), save_dir='./tmp/zr.save')
    chk(g_trunc['status'] == 'failed' and 'nk_nscf' not in g_trunc
        and gap_record(scf_i, nscf_no_done)['status'] == 'failed'
        and gap_record(scf_i, nscf_i + nscf_no_done)['status'] == 'failed'
        and gap_record(scf_i, nscf_2nd_head)['status'] == 'failed'
        and gap_record(scf_i, nscf_short_k)['status'] == 'failed'
        and gap_record(scf_i, nscf_short_b)['status'] == 'failed'
        and gap_record(scf_i, nscf_smear)['status'] == 'failed'
        and gap_record(scf_nc, nscf_i)['status'] == 'failed'
        and raises(lambda: _validate_pwscf_gap(scf_nc), ValueError)
        and raises(lambda: _validate_pwscf_gap(nscf_smear_fermi, role='scf'), ValueError)
        and raises(lambda: _validate_pwscf_gap(scf_fix_homo, role='nscf'), ValueError)
        and gap_record(nscf_i, nscf_i)['status'] == 'failed'
        and gap_record(scf_i, scf_i)['status'] == 'failed'
        and gap_record(scf_i, nscf_i, expected_nk_nscf=4)['status'] == 'failed'
        and gap_record(scf_i, nscf_other_dir)['status'] == 'failed'
        and gap_record(scf_i, nscf_other_nat)['status'] == 'failed',
        '⑤ P0-4 음성: JOB DONE 없음 · 2차 PWSCF 잘림 · k/nbnd 부족 · 기대 nk 불일치 · smearing nscf · SCF 미수렴 · 역할/계보 불일치 → 전부 failed')
    # FH P0-3 & P0-4 양성/음성 시험: verbosity='high' 이중 k표 · off-mesh/중복 k표 · 격자 Γ 다중도 · 고정점유 SCF · 구조표 누락
    scf_hi, nscf_hi = _qe_complete_pair(4, blk_i, blk_i, qe_line=(-0.5, 2.0), high_verbosity=True)
    scf_lo, nscf_lo = _qe_complete_pair(4, blk_i, blk_i, qe_line=(-0.5, 2.0), high_verbosity=False)
    scf_fix, _ = _qe_complete_pair(4, blk_i, blk_i, scf_smearing=False)
    scf_nosite, nscf_nosite = _qe_complete_pair(4, blk_i, blk_i, include_sites=False)
    scf_noax, nscf_noax = _qe_complete_pair(4, blk_i, blk_i, include_axes=False)
    _, nscf_offmesh = _qe_complete_pair(4, blk_i, blk_i, kpts_nscf=[(0.1, 0.0, 0.0), (0.2, 0.0, 0.0)])
    nscf_dupk = nscf_hi.replace('k = 0.5000 0.0000 0.0000', 'k = 0.0000 0.0000 0.0000')
    nscf_badcryst = nscf_hi.replace('cryst. coord.\n        k(    1) = (   0.0000000   0.0000000   0.0000000), wk =  1.0000000\n        k(    2) = (   0.5000000   0.0000000   0.0000000)',
                                    'cryst. coord.\n        k(    1) = (   0.0000000   0.0000000   0.0000000), wk =  1.0000000\n        k(    2) = (   0.0000000   0.5000000   0.0000000)')
    scf_mp_smear = scf_hi.replace('Gaussian smearing', 'Methfessel-Paxton smearing')
    nscf_no_homo = '\n'.join(ln for ln in nscf_hi.splitlines() if 'highest occupied' not in ln) + '\n'
    g_hi = gap_record(scf_hi, nscf_hi, expected_nk_nscf=2, expected_nbnd_nscf=4, expected_kgrid_nscf=(2, 1, 1), expected_degauss_scf=0.005)
    chk(g_hi['status'] == 'ok' and abs(g_hi['value'] - 2.5) < 1e-9
        and gap_record(scf_lo, nscf_hi, expected_nk_nscf=2, expected_nbnd_nscf=4)['status'] == 'ok'
        and gap_record(scf_hi, nscf_lo, expected_nk_nscf=2, expected_nbnd_nscf=4)['status'] == 'ok'
        and gap_record(scf_fix, nscf_hi)['status'] == 'failed'
        and gap_record(scf_mp_smear, nscf_hi)['status'] == 'failed'
        and gap_record(scf_hi, nscf_hi, expected_degauss_scf=0.02)['status'] == 'failed'
        and gap_record(scf_hi, nscf_offmesh)['status'] == 'failed'
        and gap_record(scf_hi, nscf_dupk)['status'] == 'failed'
        and gap_record(scf_hi, nscf_badcryst)['status'] == 'failed'
        and gap_record(scf_hi, nscf_no_homo)['status'] == 'failed'
        and gap_record(scf_hi, nscf_hi, expected_kgrid_nscf=(4, 4, 4))['status'] == 'failed'
        and gap_record(scf_nosite, nscf_nosite)['status'] == 'failed'
        and gap_record(scf_noax, nscf_noax)['status'] == 'failed',
        '⑤ FH P0-3/P0-4: verbosity=high 이중 k표 통과 · 고정점유 SCF · off-mesh/중복 k블록 · cart↔cryst 불일치 · 성긴 격자(Γ 다중도) · 양쪽 구조표 누락 → 전부 failed')

    # ⑥ 다중 안장 · P0-3 전 영상 좌표 · 끝점 원자 대응 · 이동 원자 검증
    pos5 = _neb_pos(5, at, moved)
    pos4 = _neb_pos(4, at, moved)
    pos3 = _neb_pos(3, at, moved)
    p2 = neb_profile([0.0, 0.3, 0.1, 0.35, 0.0], True, pos5, kmv, at.cell.array)
    p1 = neb_profile([0.0, 0.2, 0.4, 0.2, 0.05], True, pos5, kmv, at.cell.array)
    chk(p2['flags'] == ['안장점 하나 아님'] and p2['KRA']['status'] == 'flagged' and p2['n_peaks'] == 2,
        "⑥ 극대가 둘인 NEB → '안장점 하나 아님'")
    chk(p1['flags'] == [] and p1['KRA']['status'] == 'ok' and abs(p1['KRA']['value'] - 0.375) < 1e-12
        and abs(p1['escape']['value'] - 0.4) < 1e-12 and abs(p1['capture']['value'] - 0.35) < 1e-12,
        '⑥ 음성: 봉우리 하나 → ok · KRA 0.375 · 탈출 0.40 · 포획 0.35')
    chk(neb_profile([0.0, 0.3, 0.3, 0.1], True, pos4, kmv, at.cell.array)['n_peaks'] == 1
        and neb_profile([0.0, 0.1, 0.2], True, pos3, kmv, at.cell.array)['flags'] == ['안장점 하나 아님'],
        '⑥ 같은 값 꼭대기는 봉우리 하나 · 봉우리 0 (단조) 도 안장점 하나 아님')
    spect = [i for i in range(len(at)) if i != kmv][5]
    pos_sp = _neb_pos(3, at, moved, spect_bump=(spect, np.array([0.9, 0.0, 0.0])))
    ps = neb_profile([0.0, 0.3, 0.0], True, pos_sp, kmv, at.cell.array)
    chk(ps['flags'] == ['안장점 하나 아님'] and ps['spectator_max_A'] > 0.8, "⑥ 구경꾼 0.9 Å → '안장점 하나 아님'")
    pu = neb_profile([0.0, 0.2, 0.4, 0.2, 0.05], False, pos5, kmv, at.cell.array)
    chk(pu['KRA']['status'] == 'failed' and pu['KRA']['curve_eV'][2] == 0.4 and raises(lambda: neb_profile([0, 1, 0], None), ValueError),
        '⑥ 음성: 미수렴 NEB → failed (곡선은 기록) · 수렴 여부를 안 주면 멈춘다')
    # P0-3 (Probe 7): 좌표 없는 NEB · 누락 영상 · 잘못된 이동 원자 · 끝점 불일치 → 전부 failed
    p_noimg = neb_profile([0.0, 0.4, 0.0], True)
    p_short = neb_profile([0.0, 0.4, 0.0], True, pos3[:2], kmv, at.cell.array)
    p_noneimg = neb_profile([0.0, 0.4, 0.0], True, [pos3[0], None, pos3[2]], kmv, at.cell.array)
    # 각각 독립 분리 시험: (1) 이동 원자 변위 0.2 Å < 0.5 Å (구경꾼 0 Å) (2) 이동 원자 0.6 Å ≥ 0.5 Å 이나 구경꾼 끝점 0.7 Å ≥ 0.6 Å
    pos_tiny = [at.positions.copy(), at.positions.copy(), at.positions.copy()]
    pos_tiny[1][kmv] += np.array([0.1, 0.0, 0.0])
    pos_tiny[2][kmv] += np.array([0.2, 0.0, 0.0])
    pos_swapmv = [at.positions.copy(), at.positions.copy(), at.positions.copy()]
    pos_swapmv[1][kmv] += np.array([0.3, 0.0, 0.0])
    pos_swapmv[2][kmv] += np.array([0.6, 0.0, 0.0])
    pos_swapmv[1][spect] += np.array([0.35, 0.0, 0.0])
    pos_swapmv[2][spect] += np.array([0.7, 0.0, 0.0])
    p_wrongmv = neb_profile([0.0, 0.4, 0.0], True, pos_swapmv, kmv, at.cell.array)
    p_sameend = neb_profile([0.0, 0.4, 0.0], True, pos_tiny, kmv, at.cell.array)
    p_badsym = neb_profile([0.0, 0.4, 0.0], True, pos3, kmv, at.cell.array, symbols=[syms_z, syms_z, list(reversed(syms_z))])
    p_badmvsym = neb_profile([0.0, 0.4, 0.0], True, pos3, kmv, at.cell.array, symbols=syms_z, moving_symbol='S')
    chk(p_noimg['escape']['status'] == 'failed' and p_noimg['spectator_max_A'] is None
        and p_short['escape']['status'] == 'failed' and p_noneimg['escape']['status'] == 'failed'
        and p_wrongmv['escape']['status'] == 'failed' and p_sameend['escape']['status'] == 'failed'
        and p_badsym['escape']['status'] == 'failed' and p_badmvsym['escape']['status'] == 'failed',
        '⑥ P0-3 음성: 좌표 없음(positions=None) · 영상 누락 · 이동 원자 불일치 · 동일 끝점 · 원소 순서 불일치 → 전부 failed')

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
    gates_ok = {'g0': {'pass': True}, 'g1': {'state': 'pass'}, 'g2_mode': 'active',
                'g4': {'exceeded': {'E2': False, 'dE3': False, 'far_KRA': False}, 'redo_at_444': [], 'cannot_judge': []}}
    _g3_zero = g3_stress(np.zeros((3, 3)), DEC)
    S = lambda e1, e2, esc, far, kv=1, present=True: {'E1_corr': ok(e1, 'eV/cluster'), 'E2': e2, 'E3_escape_min': esc,
                                                     'E3_far_KRA': far, 'k_V': kv, 'escape_present': present, 'g3': _g3_zero}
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
    g0_far8c = {'pass': True, 'criteria': {'3': {'passed': True, 'dft_delta_eV_per_cell': -0.45}}}
    g0_near = {'pass': True, 'criteria': {'3': {'passed': True, 'dft_delta_eV_per_cell': -0.04}}}
    g0_far4b = {'pass': True, 'criteria': {'3': {'passed': True, 'dft_delta_eV_per_cell': 0.25}}}
    g1c = gate_g1(g0_far8c, ok(0.2, 'eV', site='8c'), ok(0.15, 'eV'))
    g1u = gate_g1(g0_far8c, ok(0.2, 'eV', site='8c'), ok(-0.3, 'eV'))
    g1p = gate_g1(g0_far8c, flagged(0.0, 'eV', ['metallic'], site='8c'), ok(0.05, 'eV'))
    _s8, _s4 = '8' * 64, '4' * 64
    g1_q6_amb = gate_g1(g0_near, ok(-0.15, 'eV', site='8c', source_sha256=_s8), ok(-0.2, 'eV'),
                        dgap_zr_alt=ok(0.18, 'eV', site='4b', source_sha256=_s4))
    g1_q6_miss = gate_g1(g0_near, ok(-0.15, 'eV', site='8c', source_sha256=_s8), ok(-0.2, 'eV'))
    g1_q6_far = gate_g1(g0_far8c, ok(-0.15, 'eV', site='8c', source_sha256=_s8), ok(-0.2, 'eV'),
                        dgap_zr_alt=ok(0.18, 'eV', site='4b', source_sha256=_s4))
    chk(g1_q6_amb['state'] == 'user_decision' and raises(lambda: stage1_allowed(g1_q6_amb), GateRefused)
        and g1_q6_miss['state'] == 'incomplete' and "자리 ['4b'] E4 누락" in g1_q6_miss['why'] and g1_q6_far['state'] == 'pass',
        '⑨ Q6: Zr 8c/4b 에너지 근접 (<0.10) + E4 상반 → user_decision · 반대 자리 누락 → incomplete · ≥0.10 → 주 자리 판정')
    # FH P1-5 음성 시험: G0 직접 소비 (중복 delta 생략 우회 불가 · 불일치 delta · 동자리 별칭 · 단위 오류 · 4b 최저 오선택 · G0 delta 누락)
    chk(gate_g1(g0_near, ok(0.2, 'eV', site='8c', source_sha256=_s8), ok(0.2, 'eV'),
                dgap_zr_alt=ok(-0.1, 'eV', site='4b', source_sha256=_s4))['state'] == 'user_decision'
        and gate_g1(g0_near, ok(-0.1, 'eV', site='8c', source_sha256=_s8), ok(-0.1, 'eV'),
                    dgap_zr_alt=ok(0.2, 'eV', site='4b', source_sha256=_s4), zr_site_delta_eV=-0.25)['state'] == 'incomplete'
        and gate_g1(g0_near, ok(-0.1, 'eV', site='8c', source_sha256=_s8), ok(-0.1, 'eV'),
                    dgap_zr_alt=ok(-0.1, 'eV', site='8c', source_sha256=_s4))['state'] == 'incomplete'
        and gate_g1(g0_far8c, ok(-0.1, 'eV', site='8c', source_sha256=_s8), ok(-0.1, 'eV'),
                    dgap_zr_alt=ok(0.2, 'eV', site='8c', source_sha256=_s4))['state'] == 'incomplete'
        and gate_g1(g0_near, ok(-0.1, 'eV', site='8c', source_sha256=_s8), ok(-0.1, 'eV'),
                    dgap_zr_alt=ok(0.2, 'GPa', site='4b', source_sha256=_s4))['state'] == 'incomplete'
        and gate_g1(g0_far8c, ok(0.12, 'GPa', site='8c', source_sha256=_s8), ok(0.14, 'eV'))['state'] == 'incomplete'
        and gate_g1(g0_far4b, ok(-0.1, 'eV', site='8c', source_sha256=_s8), ok(0.10, 'eV'),
                    dgap_zr_alt=ok(0.2, 'eV', site='4b', source_sha256=_s4))['state'] == 'close'
        and gate_g1(g0_far4b, ok(-0.1, 'eV', site='8c', source_sha256=_s8), ok(0.10, 'eV'))['state'] == 'incomplete'
        and gate_g1(g0_near, None, ok(-0.1, 'eV'),
                    dgap_zr_8c=ok(-0.1, 'eV', site='8c', source_sha256=_s8),
                    dgap_zr_4b=ok(0.2, 'eV', site='4b', source_sha256=_s4))['state'] == 'user_decision'
        and gate_g1({'pass': True}, ok(0.0, 'eV', site='8c', source_sha256=_s8), ok(0.0, 'eV'))['state'] == 'incomplete',
        '⑨ FH P1-5 음성: G0 Zr 자리 차 직접 소비 · stale delta · 동자리 중복 · 비-eV 단위 · 4b 최저 라우팅 · dgap_zr_8c/4b · G0 delta 누락 차단')
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory() as td_g1:
        os.makedirs(os.path.join(td_g1, os.path.dirname(DECISIONS_PATH)), exist_ok=True)
        with open(os.path.join(td_g1, DECISIONS_PATH), 'w', encoding='utf-8') as fh:
            json.dump({'decisions': [
                {'id': 'D-test-g1-proceed', 'status': 'active', 'decision_state': 'active',
                 'scope': DECISION_SCOPE, 'card': CARD_PATH, 'results_seen': True,
                 'gate_action': {'gate': 'G1', 'choice': 'proceed'}},
                {'id': 'D-test-g1-proposed', 'status': 'proposed', 'decision_state': 'proposed',
                 'scope': DECISION_SCOPE, 'card': CARD_PATH, 'results_seen': True,
                 'gate_action': {'gate': 'G1', 'choice': 'proceed'}},
                {'id': 'D-test-other-track', 'status': 'active', 'decision_state': 'active',
                 'scope': 'wad.dem_request03.lpscl_gb_theta', 'results_seen': True,
                 'gate_action': {'gate': 'G1', 'choice': 'proceed'}},
                {'id': 'D-test-prerun', 'status': 'active', 'decision_state': 'active',
                 'scope': DECISION_SCOPE, 'card': CARD_PATH, 'results_seen': False,
                 'gate_action': {'gate': 'G1', 'choice': 'proceed'}},
                {'id': 'D-test-wrong-gate', 'status': 'active', 'decision_state': 'active',
                 'scope': DECISION_SCOPE, 'card': CARD_PATH, 'results_seen': True,
                 'gate_action': {'gate': 'G2', 'choice': 'proceed'}},
                {'id': 'D-test-wrong-choice', 'status': 'active', 'decision_state': 'active',
                 'scope': DECISION_SCOPE, 'card': CARD_PATH, 'results_seen': True,
                 'gate_action': {'gate': 'G1', 'choice': 'close'}},
                {'id': 'D-test-g3-waive-ca', 'status': 'active', 'decision_state': 'active',
                 'scope': DECISION_SCOPE, 'card': CARD_PATH, 'results_seen': True,
                 'gate_action': {'gate': 'G3', 'choice': 'waive', 'candidates': ['Ca']}},
                {'id': 'D-test-g3-waive-mg', 'status': 'active', 'decision_state': 'active',
                 'scope': DECISION_SCOPE, 'card': CARD_PATH, 'results_seen': True,
                 'gate_action': {'gate': 'G3', 'choice': 'waive', 'candidates': ['Mg']}},
                {'id': 'D-test-g4-waive', 'status': 'active', 'decision_state': 'active',
                 'scope': DECISION_SCOPE, 'card': CARD_PATH, 'results_seen': True,
                 'gate_action': {'gate': 'G4', 'choice': 'waive'}},
            ]}, fh)
        chk(g1c['state'] == 'close' and raises(lambda: stage1_allowed(g1c), GateRefused) and g1u['state'] == 'user_decision'
            and raises(lambda: stage1_allowed(g1u), GateRefused)
            and raises(lambda: stage1_allowed(g1u, 'proceed'), GateRefused)
            and raises(lambda: stage1_allowed(g1u, {'decision_id': 'D-test-g1-proposed', 'choice': 'proceed'}, root=td_g1), GateRefused)
            and stage1_allowed(g1u, {'decision_id': 'D-test-g1-proceed', 'choice': 'proceed'}, root=td_g1)
            and g1p['state'] == 'pass' and stage1_allowed(g1p),
            '⑨ G1 P1-2: 닫힘 거부 · 하나만 넓어짐은 단순 proceed 문자열·비활성 결정 거부 · 활성 사용자 결정 기록만 통과')
        chk(raises(lambda: stage1_allowed(g1u, {'decision_id': 'D-test-other-track', 'choice': 'proceed'}, root=td_g1), GateRefused)
            and raises(lambda: stage1_allowed(g1u, {'decision_id': 'D-test-prerun', 'choice': 'proceed'}, root=td_g1), GateRefused)
            and raises(lambda: stage1_allowed(g1u, {'decision_id': 'D-test-wrong-gate', 'choice': 'proceed'}, root=td_g1), GateRefused)
            and raises(lambda: stage1_allowed(g1u, {'decision_id': 'D-test-wrong-choice', 'choice': 'proceed'}, root=td_g1), GateRefused)
            and raises(lambda: stage1_allowed(g1u, {'decision_id': AMEND1_DECISION_ID, 'choice': 'proceed'}, root=ROOT), GateRefused)
            and not verify_owner_decision({'decision_id': 'D-test-g3-waive-ca', 'choice': 'waive'}, expected_choice='waive', root=td_g1, expected_gate='G3', candidate='Mg')[0]
            and verify_owner_decision({'decision_id': 'D-test-g3-waive-mg', 'choice': 'waive'}, expected_choice='waive', root=td_g1, expected_gate='G3', candidate='Mg')[0]
            and verify_owner_decision({'decision_id': 'D-test-g4-waive', 'choice': 'waive'}, expected_choice='waive', root=td_g1, expected_gate='G4')[0],
            '⑨ FH P1-6 음성: 타 트랙·결과 전(amend1)·다른 문(G2)·다른 행동(close)·타 후보(Ca) G3 면제 전부 거부 · 현 트랙/문/후보 일치만 허용')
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
    tam_sw = copy.deepcopy(sealed)
    tam_sw['software']['qe'] = '7.4.2-tampered'
    chk(raises(lambda: require_readout(tam, {'manifest_sha256': sha}), ReadoutRefused)
        and raises(lambda: require_readout(tam_sw, {'manifest_sha256': sha}), ReadoutRefused),
        '⑨ 음성: 봉인 뒤 문턱 또는 SW 버전을 고치면 판독 거부')
    chk(raises(lambda: require_readout(m, {'manifest_sha256': None}), ReadoutRefused), '⑨ 음성: 봉인 안 된 매니페스트는 판독 거부')
    half = copy.deepcopy(mm)
    half['software']['qe'] = ''
    chk(raises(lambda: seal_manifest(half), ReadoutRefused) and '빈 칸 software.qe' in manifest_missing(half),
        "⑨ 음성: 빈 문자열 칸도 빈 칸 (ok 로 안 본다 · 어느 칸인지 이름이 나온다)")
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
    with tempfile.TemporaryDirectory() as td:
        for rel_ in (CARD_PATH, DECISIONS_PATH):
            os.makedirs(os.path.join(td, os.path.dirname(rel_)), exist_ok=True)
        shutil.copy(os.path.join(ROOT, CARD_PATH), os.path.join(td, CARD_PATH))
        rat_choices = {d[0]: {'choice': d[4]} for d in OPEN_DECISIONS}

        def _dstate(st_main, st_amend='active'):
            with open(os.path.join(td, DECISIONS_PATH), 'w', encoding='utf-8') as fh:
                json.dump({'decisions': [
                    {'id': DECISION_ID, 'status': st_main, 'decision_state': st_main},
                    {'id': AMEND1_DECISION_ID, 'status': st_amend, 'decision_state': st_amend,
                     '비준_선택 (2026-12-08 · 권고대로)': rat_choices},
                ]}, fh)
            return manifest_missing(mm, td)
        miss_p, miss_am, miss_a = _dstate('proposed', 'active'), _dstate('active', 'proposed'), _dstate('active', 'active')
    chk(any(DECISION_ID in x and 'active 가 아니다' in x for x in miss_p)
        and any(AMEND1_DECISION_ID in x and 'active 가 아니다' in x for x in miss_am) and miss_a == [],
        '⑨ P0-2 음성: 본 결정 · amend1 결정 둘 다 status=active 여야 봉인 허용 (하나라도 proposed 면 거부)')
    # P0-2 (Probe 2): D13 누락 · D07 다른 허용 선택지 · 실행 상수 THRESH 와 다른 G0 문턱 → 봉인 · 검증 모두 거부
    bad_d13 = copy.deepcopy(mm)
    bad_d13['open_decisions'] = [d for d in bad_d13['open_decisions'] if d['id'] != 'D13']
    bad_d07 = copy.deepcopy(mm)
    for d_ in bad_d07['open_decisions']:
        if d_['id'] == 'D07':
            d_['chosen'] = 'norm=component;structures=forward;local=union;aggregate=pooled'
    bad_thr = copy.deepcopy(mm)
    bad_thr['thresholds']['G0_1_rel_mae']['value'] = 8.0
    bad_tunit = copy.deepcopy(mm)
    bad_tunit['thresholds']['G0_1_rel_mae']['unit'] = 'eV/atom'
    bad_b0m = copy.deepcopy(mm)
    bad_b0m['uma_li2s_B0']['volumes_A3'] = [round(host_prim_volume(mm['host']['uma']['prim_cell_A']) * f, 6)
                                            for f in [0.97, 0.98, 0.99, 1.0, 1.01, 1.02, 1.03]]
    forged = copy.deepcopy(bad_thr)
    forged['seal'] = {'sha256': manifest_hash(forged), 'sealed_at': '2026-12-11'}
    chk(all(raises(lambda x=x: seal_manifest(x), ReadoutRefused) for x in (bad_d13, bad_d07, bad_thr, bad_tunit, bad_b0m))
        and raises(lambda: verify_sealed(forged), ReadoutRefused),
        '⑨ P0-2 음성: D13 누락 · D07 비준 외 선택지 · 문턱 8.0 변조 · 문턱 단위 변조 · B₀ ±3% 불일치 → 봉인·검증 모두 거부')
    b0_short_e = copy.deepcopy(mm)
    b0_short_e['uma_li2s_B0']['energies_eV'] = b0_short_e['uma_li2s_B0']['energies_eV'][:6]
    b0_stale = copy.deepcopy(mm)
    b0_stale['uma_li2s_B0']['B0_GPa'] = 2.0 * b0_stale['uma_li2s_B0']['B0_GPa']
    b0_stale_v0 = copy.deepcopy(mm)
    b0_stale_v0['uma_li2s_B0']['V0_A3'] = b0_stale_v0['uma_li2s_B0']['V0_A3'] + 0.5
    b0_forged = copy.deepcopy(b0_stale)
    b0_forged['seal'] = {'sha256': manifest_hash(b0_forged), 'sealed_at': '2026-12-11'}
    chk(raises(lambda: seal_manifest(b0_short_e), ReadoutRefused)
        and raises(lambda: seal_manifest(b0_stale), ReadoutRefused)
        and raises(lambda: seal_manifest(b0_stale_v0), ReadoutRefused)
        and raises(lambda: verify_sealed(b0_forged), ReadoutRefused),
        '⑨ FH P0-1 음성: 6점 에너지 · 저장 B₀ 2배 변조 · V₀ 변조 · 위조 해시 재검증 → 전부 7점 재적합으로 거부')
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
    for r_ in s3['rel_energy_groups']['Zr']:
        if r_['state'] == '4b':
            r_['uma'] = ok(r_['uma']['value'] - 0.80, 'eV/cell')
    s3['zr_8c_minus_4b']['uma'] = ok(0.40, 'eV/cell')
    d4 = copy.deepcopy(gi0)
    d4['rel_energy_groups']['Zr'][2]['dft'] = ok(0.60, 'eV/cell')
    d4['E2']['Zr8c']['dft'] = ok(-0.60, 'eV')
    g4s = copy.deepcopy(gi0)
    g4s['rel_energy_groups']['CuI'][2]['uma'] = ok(-0.03, 'eV/cell')
    g4s['rel_energy_groups']['CuI'][2]['dft'] = ok(0.06, 'eV/cell')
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
    # ① 문턱 단독 (12-16 · 변이 'G0 ① 문턱' 이 초록이었다 — 위 bad3 은 ④ E2 요약 불일치로 먼저 막혀서 ① 을 따로 보지 않았다):
    #   CuI second 의 DFT 만 바꾼다 (E2 = released − C* 라 ④ 와 무관) → ① 만 갈린다
    m1 = copy.deepcopy(gi0)
    m1['rel_energy_groups']['CuI'][1]['dft'] = ok(0.30, 'eV/cell')       # 오차 0.20 + released 0.04 → CuI MAE 0.12
    m1b = copy.deepcopy(gi0)
    m1b['rel_energy_groups']['CuI'][1]['dft'] = ok(0.26, 'eV/cell')      # 오차 0.16 + 0.04 → MAE 정확히 0.10 (문턱 포함)
    g_m1, g_m1b = gate_g0(m1, DEC), gate_g0(m1b, DEC)
    g_m1p = gate_g0(m1, dict(DEC, D06='group=pooled;ref=exclude'))
    chk(g_m1['criteria']['1']['passed'] is False and abs(g_m1['criteria']['1']['mae_per_group']['CuI'] - 0.12) < 1e-12
        and all(g_m1['criteria'][k]['passed'] for k in ('2', '3', '4', '5', '6')) and not g_m1['pass']
        and g_m1b['criteria']['1']['passed'] is True and g_m1b['pass'] and g_m1p['criteria']['1']['passed'] is True,
        'G0 ① 음성: CuI MAE 0.12 > 0.10 → ① 만 불통과 (② – ⑥ 통과) · 경계 MAE 0.10 은 통과 (≤) · 같은 입력 D06 pooled (0.06) 는 통과')
    c2 = gate_g0(gi0, DEC)['criteria']['2']
    chk(c2['passed'] and c2['n_structures'] == 19 and c2['n_local'] == 18 and c2['n_roles'] == 19
        and c2['n_forward_roles'] == 11 and c2['n_reverse_roles'] == 8,
        'G0 ②: D07 앞방향 11 + 역방향 8 = 19 구조 (무도핑 1 은 전역만 · 국소 RMSE 는 결함 18)')
    # P0-1 (Probe 1) 음성: Zr 묶음 누락 · DFT 단위 eV/atom · 역방향 1개만 · 앞방향 누락 · 기하 해시 불일치
    p1_comb = copy.deepcopy(gi0)
    del p1_comb['rel_energy_groups']['Zr']
    p1_comb['forces'] = p1_comb['forces'][-1:]
    for mem_ in p1_comb['rel_energy_groups']['CuI']:
        mem_['dft']['unit'] = 'eV/atom'
    p1_no_zr = copy.deepcopy(gi0)
    del p1_no_zr['rel_energy_groups']['Zr']
    p1_no_cui = copy.deepcopy(gi0)
    del p1_no_cui['rel_energy_groups']['CuI']
    p1_bad_dft_u = copy.deepcopy(gi0)
    p1_bad_dft_u['rel_energy_groups']['CuI'][1]['dft']['unit'] = 'eV/atom'
    p1_no_fwd = copy.deepcopy(gi0)
    p1_no_fwd['forces'] = [f_ for f_ in p1_no_fwd['forces'] if f_['set'] == 'reverse']
    p1_no_rev = copy.deepcopy(gi0)
    p1_no_rev['forces'] = [f_ for f_ in p1_no_rev['forces'] if f_['set'] == 'forward']
    p1_one_rev = copy.deepcopy(gi0)
    p1_one_rev['forces'] = p1_one_rev['forces'][:-1]
    p1_gh_mis = copy.deepcopy(gi0)
    p1_gh_mis['forces'][0]['geometry_hash_dft'] = 'different_hash'
    chk(not gate_g0(p1_comb, DEC)['pass'] and gate_g0(p1_comb, DEC)['criteria']['1']['passed'] is None
        and gate_g0(p1_comb, DEC)['criteria']['2']['passed'] is None
        and not gate_g0(p1_no_zr, DEC)['pass'] and not gate_g0(p1_no_cui, DEC)['pass']
        and all(gate_g0(g_, DEC)['criteria']['1']['passed'] is None for g_ in (p1_no_zr, p1_no_cui))
        and not gate_g0(p1_bad_dft_u, DEC)['pass']
        and not gate_g0(p1_no_fwd, DEC)['pass'] and not gate_g0(p1_no_rev, DEC)['pass']
        and not gate_g0(p1_one_rev, DEC)['pass'] and not gate_g0(p1_gh_mis, DEC)['pass'],
        'G0 P0-1 음성: Zr 누락 · DFT eV/atom · 앞방향 누락 · 역방향 누락/부분 · 기하 해시 불일치 → 전부 불통과')
    # P0-1 정당한 역할 공유: 19 역할 전부 있되 E4_CuI 와 NEB_CuI_initial 이 같은 기하 해시 → 중복 제거 분모 기록 (18) · 누락은 거부
    p1_share = copy.deepcopy(gi0)
    e4_cui_row = next(r_ for r_ in p1_share['forces'] if r_['role'] == 'E4_CuI')
    neb_cui_row = next(r_ for r_ in p1_share['forces'] if r_['role'] == 'NEB_CuI_initial')
    neb_cui_row['geometry_hash'] = e4_cui_row['geometry_hash']
    p1_share['E3_escape']['CuI']['initial_geometry_hash'] = e4_cui_row['geometry_hash']
    neb_cui_row['F_uma'] = e4_cui_row['F_uma'].copy()
    neb_cui_row['F_dft'] = e4_cui_row['F_dft'].copy()
    neb_cui_row['local_idx'] = list(e4_cui_row['local_idx'])
    g0_sh = gate_g0(p1_share, DEC)
    chk(g0_sh['pass'] and g0_sh['criteria']['2']['n_roles'] == 19 and g0_sh['criteria']['2']['n_structures'] == 18
        and e4_cui_row['geometry_hash'] in g0_sh['criteria']['2']['shared_geometries'],
        'G0 P0-1: 정당한 역할 공유 시 19 역할 확인 + 중복 제거 분모 (n_structures=18) 명시 기록')
    # FH P0-2 음성 시험: 공통 행 누락(80→79) · 단위 누락 · 비-eV/Å 단위 · 원소 순서/조성 오류 · 도펀트 local_idx 누락 · 좌표 불일치
    g0_trunc79 = copy.deepcopy(gi0)
    g0_trunc79['forces'][0]['F_uma'] = g0_trunc79['forces'][0]['F_uma'][:-1]
    g0_trunc79['forces'][0]['F_dft'] = g0_trunc79['forces'][0]['F_dft'][:-1]
    g0_nounit = copy.deepcopy(gi0)
    del g0_nounit['forces'][0]['unit']
    g0_badu = copy.deepcopy(gi0)
    g0_badu['forces'][0]['unit_dft'] = 'Ry/Bohr'
    g0_badsym = copy.deepcopy(gi0)
    g0_badsym['forces'][0]['symbols_dft'] = list(reversed(g0_badsym['forces'][0]['symbols']))
    g0_nodop = copy.deepcopy(gi0)
    g0_nodop['forces'][0]['local_idx'] = list(range(5, 15))
    g0_badpos = copy.deepcopy(gi0)
    g0_badpos['forces'][0]['positions_uma'] = g0_badpos['forces'][0]['positions'].copy()
    g0_badpos['forces'][0]['positions_dft'] = g0_badpos['forces'][0]['positions'].copy()
    g0_badpos['forces'][0]['positions_dft'][[28, 29]] = g0_badpos['forces'][0]['positions_dft'][[29, 28]]
    chk(not gate_g0(g0_trunc79, DEC)['pass'] and gate_g0(g0_trunc79, DEC)['criteria']['2']['passed'] is None
        and not gate_g0(g0_nounit, DEC)['pass'] and gate_g0(g0_nounit, DEC)['criteria']['2']['passed'] is None
        and not gate_g0(g0_badu, DEC)['pass'] and not gate_g0(g0_badsym, DEC)['pass']
        and not gate_g0(g0_nodop, DEC)['pass'] and not gate_g0(g0_badpos, DEC)['pass'],
        'G0 FH P0-2 음성: 80→79 공통 행 누락 · 힘 단위 누락 · DFT 단위 불일치 · 원소 순서 불일치 · 도펀트 local_idx 누락 · 좌표 불일치 → 전부 불통과')
    # FH P0-2 좌표 단독 (12-16 · 변이 'FH P0-2 G0 힘 좌표' 가 초록이었다 — forces[0] 은 CuI_cstar 라 ④ · ⑥ 끝점 검사가 같은 좌표를
    #   한 번 더 봐서 ② 의 좌표 지킴이 빠져도 전체 불통과가 났다): 끝점이 아닌 CuI_second 의 DFT 좌표 한 원자만 옮긴다
    def _g0_shift_dft_pos(role_, dx_):
        x_ = copy.deepcopy(gi0)
        row_ = next(r_ for r_ in x_['forces'] if r_['role'] == role_)
        row_['positions_uma'] = np.asarray(row_['positions'], float).copy()
        row_['positions_dft'] = np.asarray(row_['positions'], float).copy()
        row_['positions_dft'][28, 0] += dx_
        return gate_g0(x_, DEC)
    g_pmov, g_pin = _g0_shift_dft_pos('CuI_second', 1e-3), _g0_shift_dft_pos('CuI_second', 5e-5)
    chk(g_pmov['criteria']['2']['passed'] is None and '좌표 또는 순서 불일치' in g_pmov['criteria']['2'].get('why', '')
        and all(g_pmov['criteria'][k]['passed'] for k in ('1', '3', '4', '5', '6')) and not g_pmov['pass'] and g_pin['pass'],
        'G0 FH P0-2 음성: 끝점이 아닌 CuI_second 의 DFT 좌표 1e-3 Å 어긋남 → ② 만 판정 불가 (다른 문 통과) · 5e-5 Å (허용 1e-4 안) 은 통과')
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
        and lowest_escape([p2, p1, neb_profile([0.0, 0.45, 0.0], True, pos3, kmv, at.cell.array)]) == 1,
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
    # P1-1 (Probe 6): D13=both 에서 탈출 경로가 undefined 여도 유효한 먼 KRA 차이를 독립 판정
    g4_noesc = gate_g4({'E2': ok(0.0, 'eV'), 'E3_escape_min': undefined('첫 껍질 공공 없음', 'eV'), 'E3_far_KRA': ok(0.20, 'eV')},
                       {'E2': ok(0.0, 'eV'), 'E3_escape_min': undefined('첫 껍질 공공 없음', 'eV'), 'E3_far_KRA': ok(0.30, 'eV')}, DEC)
    g4_dE3only = gate_g4({'E2': ok(0.0, 'eV'), 'E3_escape_min': undefined('첫 껍질 공공 없음', 'eV'), 'E3_far_KRA': ok(0.20, 'eV')},
                         {'E2': ok(0.0, 'eV'), 'E3_escape_min': undefined('첫 껍질 공공 없음', 'eV'), 'E3_far_KRA': ok(0.30, 'eV')},
                         dict(DEC, D13='dE3_only'))
    chk(g4_noesc['exceeded']['far_KRA'] is True and g4_noesc['redo_at_444'] == ['far_KRA']
        and g4_dE3only['exceeded']['far_KRA'] is None and g4_dE3only['redo_at_444'] == [],
        'G4 P1-1: D13=both 에서 탈출 undefined 여도 먼 KRA |Δ| 0.10 > 0.04 → far_KRA True · redo_at_444=[far_KRA]')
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
        and any('층 3' in n_ for n_ in rf['ranked'][0]['notes']) and 'user_decision_required' in rf
        and rf['stage2'] == [] and rf['provisional_stage2'] == ['La'],
        'G2 P1-2: Se 못 넘음 → 잠정 진단만 남기고 stage2=[] (사용자 결정 전 실행 명단 비움)')
    # P1-2 & FH P1-6: G4 누락/부분 · G4 재검 미완료 · G3 누락/불일치/미재검 → 모두 stage2=[]
    r_nog4 = rank(seven[:2], {k: v for k, v in gates_ok.items() if k != 'g4'}, DEC)
    r_g4redo = rank(seven[:2], dict(gates_ok, g4={'exceeded': {'E2': False, 'dE3': False, 'far_KRA': True},
                                                  'redo_at_444': ['far_KRA'], 'cannot_judge': []}), DEC)
    r_g4done = rank(seven[:2], dict(gates_ok, g4={'exceeded': {'E2': False, 'dE3': False, 'far_KRA': True},
                                                  'redo_at_444': ['far_KRA'], 'cannot_judge': []},
                                    g4_redo_completed=True), DEC)
    g3_flag_rec = {'flag': True, 'P_GPa': 2.0, 'sigma_dev_GPa': 0.0}
    g3_ent = [{'element': 'Mg', 'group': 'M2+', 'states': {'8c': dict(S(0.1, ok(-0.2, 'eV'), ok(0.3, 'eV'), ok(0.2, 'eV')),
                                                                      g3=g3_flag_rec)}}]
    g3_ok_ent = [{'element': 'Mg', 'group': 'M2+', 'states': {'8c': dict(S(0.1, ok(-0.2, 'eV'), ok(0.3, 'eV'), ok(0.2, 'eV')),
                                                                         g3=g3_flag_rec, g3_444_verified=True)}}]
    r_g3blk = rank(g3_ent, gates_ok, DEC)
    r_g3clr = rank(g3_ok_ent, gates_ok, DEC)
    chk(r_nog4['stage2'] == [] and 'user_decision_required' in r_nog4
        and r_g4redo['stage2'] == [] and r_g4done['stage2'] == ['Mg', 'Ca']
        and r_g3blk['stage2'] == [] and 'user_decision_required' in r_g3blk and r_g3clr['stage2'] == ['Mg'],
        'P1-2: G4 누락 · G4 재검 미완료 · G3 응력 표지 미재검 → stage2=[] · 재검 완료 시에만 stage2 출력')
    _pkt = {'E2': ok(-0.2, 'eV'), 'E3_escape_min': ok(0.3, 'eV'), 'E3_far_KRA': ok(0.2, 'eV')}
    r_g4_half = rank(seven[:1], dict(gates_ok, g4={'small': _pkt}), DEC)
    r_g4_empty = rank(seven[:1], dict(gates_ok, g4={}), DEC)
    r_g4_partial_keys = rank(seven[:1], dict(gates_ok, g4={'exceeded': {'E2': False, 'dE3': False}, 'redo_at_444': [], 'cannot_judge': []}), dict(DEC, D13='dE3_only'))
    r_g4_raw = rank(seven[:1], dict(gates_ok, g4={'small': _pkt, 'big': _pkt}), DEC)
    g3_miss_ent = [{'element': 'Mg', 'group': 'M2+', 'states': {'8c': {k: v for k, v in S(0.1, ok(-0.2, 'eV'), ok(0.3, 'eV'), ok(0.2, 'eV')).items() if k != 'g3'}}}]
    g3_lie_ent = [{'element': 'Mg', 'group': 'M2+', 'states': {'8c': dict(S(0.1, ok(-0.2, 'eV'), ok(0.3, 'eV'), ok(0.2, 'eV')),
                                                                          g3={'flag': False, 'P_GPa': 3.0, 'sigma_dev_GPa': 0.0})}}]
    chk(r_g4_half['stage2'] == [] and r_g4_empty['stage2'] == [] and r_g4_partial_keys['stage2'] == [] and r_g4_raw['stage2'] == ['Mg']
        and rank(g3_miss_ent, gates_ok, DEC)['stage2'] == []
        and rank(g3_lie_ent, gates_ok, DEC)['stage2'] == [],
        'FH P1-6 음성: small-only/빈 G4 · 후보 G3 누락 · G3 flag 거짓 보고 → stage2=[] (small+big 실자료 재판독은 통과)')
    chk(e_eff(ok(-0.2, 'eV'), undefined('없음', 'eV'), ok(0.3, 'eV'), False)['value'] == 0.5
        and e_eff(ok(-0.2, 'eV'), ok(0.6, 'eV'), ok(0.3, 'eV'), True)['value'] == 0.6,
        'E_eff = max(탈출 최소, −E2 + 먼 KRA) · 첫 껍질 공공 없으면 탈출 항 빠짐')
    far = neb_profile([0.0, 0.3, 0.05], True, pos3, kmv, at.cell.array)
    p1_h = dict(p1, hop_id='h1')
    p2_h = dict(p2, hop_id='h2')
    p_fail_h = dict(neb_profile([0.0, 0.2, 0.1], False, pos3, kmv, at.cell.array), hop_id='h2')
    chk('비대칭' in e3_summary([p1_h], far, True, dict(DEC, D05='hold'), expected_escape_hops=['h1'])['E3_far_KRA'].get('flags', [])
        and e3_summary([p1_h], far, True, DEC, expected_escape_hops=['h1'])['E3_far_KRA']['status'] == 'ok',
        "E3: 먼 경로 |E_f − E_i| 0.05 > 0.03 → '비대칭' (D05 hold = 표지 · note = 기록만)")
    e3f = e3_summary([p1_h, p_fail_h], far, True, DEC, expected_escape_hops=['h1', 'h2'])['E3_escape_min']
    e3g = e3_summary([p1_h, p2_h], far, True, DEC, expected_escape_hops=['h1', 'h2'])['E3_escape_min']
    chk(raises(lambda: e3_summary([p1_h, p1_h], far, True, DEC, expected_escape_hops=['h1']), ValueError)
        and raises(lambda: e3_summary([p1_h], far, True, DEC), ValueError)
        and e3_summary([], far, False, DEC)['E3_escape_min']['status'] == 'undefined'
        and raises(lambda: e3_summary([], far, False, DEC, expected_escape_hops=['h1']), ValueError)
        and e3_summary([p1_h], far, True, DEC, expected_escape_hops=['h1', 'h2'])['E3_escape_min']['status'] == 'failed'
        and e3_summary([p1_h], far, True, DEC, expected_escape_hops=['h1'])['E3_escape_min']['status'] == 'ok',
        'E3 P0-3/FH P1-7: 중복 hop_id 거부 · expected_escape_hops 생략 거부 · 누락 홉 → failed · 첫 껍질 공공 없음은 undefined')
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
    fb = fit_b0(Vs, Es, expected_fractions=b0_fractions(DEC), v_ref=V0)
    chk(abs(fb['B0_GPa'] - 40.0) < 0.05 and abs(fb['V0_A3'] - V0) < 1e-3, f"B₀ 7 점 BM3: 40 GPa 되찾음 ({fb['B0_GPa']:.3f})")
    Vs_pm3 = [V0 * f for f in b0_fractions({'D11': 'pm3'})]
    Es_pm3 = [-10 + 9 * V0 * Bev / 16 * (((V0 / v) ** (2 / 3) - 1) ** 3 * Bp + ((V0 / v) ** (2 / 3) - 1) ** 2 * (6 - 4 * (V0 / v) ** (2 / 3)))
              for v in Vs_pm3]
    chk(raises_msg(lambda: fit_b0(Vs_pm3, Es_pm3, expected_fractions=b0_fractions(DEC), v_ref=V0), ValueError, '비준 비율'),
        'B₀ P0-2 음성: D11 ±6% 에 ±3% 부피점 입력 시 거부 (잘못된 ±6% 라벨 기록 차단)')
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
        pr = neb_profile(rn['energies_eV'], rn['converged'], rn['positions'], 1, a0.cell.array)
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
    # CLI 종단간 음성 시험 (Probe 9 readout · Probe 10 b0-fit)
    import subprocess as _sp
    with tempfile.TemporaryDirectory() as td_cli:
        mf_b0 = os.path.join(td_cli, 'b0m.json')
        ev_b0 = os.path.join(td_cli, 'b0.json')
        m_b0 = _filled_fixture(m)
        v_h = host_prim_volume(m_b0['host']['uma']['prim_cell_A'])
        Vs_bad = [v_h * f for f in [0.97, 0.98, 0.99, 1.0, 1.01, 1.02, 1.03]]
        Es_bad = [-10 + 9 * v_h * Bev / 16 * (((v_h / v) ** (2 / 3) - 1) ** 3 * Bp + ((v_h / v) ** (2 / 3) - 1) ** 2 * (6 - 4 * (v_h / v) ** (2 / 3)))
                  for v in Vs_bad]
        _dump(m_b0, mf_b0)
        _dump({'volumes_A3': Vs_bad, 'energies_eV': Es_bad}, ev_b0)
        rc_b0 = _sp.run([sys.executable, os.path.abspath(__file__), 'b0-fit', '--manifest', mf_b0, '--ev', ev_b0],
                        capture_output=True, text=True).returncode
        chk(rc_b0 != 0, 'CLI b0-fit P0-2 음성: ±3% 입력에 0 이 아닌 종료코드로 거부')
        mf_ro = os.path.join(td_cli, 'seal.json')
        rf_ro = os.path.join(td_cli, 'res.json')
        of_ro = os.path.join(td_cli, 'out.json')
        _dump(sealed, mf_ro)
        _A_e4 = (np.ones((3, 3)) - np.eye(3)) / math.sqrt(2.0)

        def _e4_mesh_sel(n_k):
            pts_ = []
            for v_ in itertools.product(range(n_k), repeat=3):
                opp_ = tuple(-x_ % n_k for x_ in v_)
                if v_ <= opp_:
                    pts_.append((tuple((x_ if 2 * x_ <= n_k else x_ - n_k) / n_k for x_ in v_), 1 if opp_ == v_ else 2))
            return pts_

        def _e4_role_pw(g0_src, role_name, folder, scf_mode, widen=False, swap_li=False, n_k=None, scale=1.0, cbm=None):
            f_r = next(r_ for r_ in g0_src['forces'] if r_['role'] == role_name)
            syms_r = list(f_r['symbols'])
            alat_r = 3.0 * a / math.sqrt(2.0)
            alat_b = (alat_r / BOHR_TO_A) * float(scale)
            pts_r = np.asarray(f_r['positions_dft'], float) / alat_r
            if swap_li:
                li_i, li_j = [k_ for k_, el_ in enumerate(syms_r) if el_ == 'Li'][:2]
                pts_r = pts_r.copy()
                pts_r[[li_i, li_j]] = pts_r[[li_j, li_i]]
            k_n = n_k if n_k is not None else (3 if scf_mode else 4)
            kpts_ = _e4_mesh_sel(k_n)
            mult_ = sum(w_ for _, w_ in kpts_)
            occ_ = '  Gaussian smearing, width (Ry)=  0.0050' if scf_mode else ''
            ls_ = [
                '     Program PWSCF v.7.4.1 starts',
                f'     lattice parameter (alat) = {alat_b:.4f} a.u.',
                f'     unit-cell volume = {(alat_b ** 3) * np.linalg.det(_A_e4):12.4f} (a.u.)^3',
                f'     number of atoms/cell = {len(syms_r)}',
                '     number of electrons = 8.00',
                '     number of Kohn-Sham states= 6',
                '     crystal axes: (cart. coord. in units of alat)',
            ]
            for j_, row_ in enumerate(_A_e4, 1):
                ls_.append(f'         a({j_}) = (' + ''.join(f'{x_:12.7f}' for x_ in row_) + ' )')
            ls_.append('')
            ls_.append('     site n.     atom                  positions (alat units)')
            for j_, (el_, xyz_) in enumerate(zip(syms_r, pts_r), 1):
                ls_.append(f'    {j_:6}        {el_:6} tau({j_:4d}) = (' + ''.join(f'{x_:12.7f}' for x_ in xyz_) + '  )')
            ls_.append('')
            ls_.append(f'     number of k points={len(kpts_):6d}{occ_}')
            for cr_ in (False, True):
                ls_.append(' ' * 23 + ('cryst. coord.' if cr_ else 'cart. coord. in units 2pi/alat'))
                for j_, (p_, w_) in enumerate(kpts_, 1):
                    vc_ = p_ if cr_ else np.linalg.solve(_A_e4, p_)
                    ls_.append(f'        k({j_:5d}) = (' + ''.join(f'{x_:12.7f}' for x_ in vc_) + f'), wk ={2 * w_ / mult_:12.7f}')
                ls_.append('')
            if scf_mode:
                ls_.append('     End of self-consistent calculation')
            else:
                ls_.extend(['     The potential is recalculated from file :', '     ' + folder + '/charge-density',
                            '     Band Structure Calculation', '     End of band structure calculation'])
            cbm_v = float(cbm) if cbm is not None else (1.9 if widen else 1.5)
            for p_, _ in kpts_:
                kc_ = np.linalg.solve(_A_e4, p_)
                bs_ = [-8.0, -5.0, -3.0, 1.0, cbm_v, 4.0]
                ls_.extend(['', '          k =' + ''.join(f'{x_:7.4f}' for x_ in kc_) + ' (   100 PWs)   bands (ev):',
                            '', '  ' + ''.join(f'{e_:9.4f}' for e_ in bs_)])
            if scf_mode:
                ls_.extend(['     the Fermi energy is     1.2500 ev',
                            '     convergence has been achieved in   9 iterations',
                            '     Writing all to output data dir ' + folder + '/ :'])
            else:
                ls_.append(f'     highest occupied, lowest unoccupied level (ev):     1.0000    {cbm_v:.4f}')
            ls_.append('   JOB DONE.')
            return '\n'.join(ls_) + '\n'

        def _e4_dgap_pack(g0_src, *, widen_4b=False, use_alias=False, with_parents=True):
            _h = e4_gap_record(_e4_role_pw(g0_src, 'undoped', '/work/host.save', True),
                               _e4_role_pw(g0_src, 'undoped', '/work/host.save', False), sealed)
            _cu = e4_gap_record(_e4_role_pw(g0_src, 'E4_CuI', '/work/cui.save', True),
                                _e4_role_pw(g0_src, 'E4_CuI', '/work/cui.save', False), sealed)
            _p8 = 'gh_fwd_Zr8c_cstar' if with_parents else None
            _p4 = 'gh_fwd_Zr4b_cstar' if with_parents else None
            _z8 = e4_gap_record(_e4_role_pw(g0_src, 'E4_Zr8c', '/work/z8.save', True),
                                _e4_role_pw(g0_src, 'E4_Zr8c', '/work/z8.save', False), sealed, site='8c', g0_parent=_p8)
            _z4 = e4_gap_record(_e4_role_pw(g0_src, 'E4_Zr4b', '/work/z4.save', True, widen=widen_4b),
                                _e4_role_pw(g0_src, 'E4_Zr4b', '/work/z4.save', False, widen=widen_4b), sealed, site='4b', g0_parent=_p4)
            if use_alias:
                return {'dgap_zr': dgap_record(_z8, _h), 'dgap_zr_alt': dgap_record(_z4, _h), 'dgap_cui': dgap_record(_cu, _h)}
            return {'dgap_zr_8c': dgap_record(_z8, _h), 'dgap_zr_4b': dgap_record(_z4, _h), 'dgap_cui': dgap_record(_cu, _h)}

        _uscale_cli = sealed['host']['uma']['a_conv_A'] / a

        def _cli_uma_fwd(g_src):
            _w = copy.deepcopy(g_src)
            for _rr in _w['forces']:
                if _rr['set'] == 'forward':
                    _rr['a_conv_A'] = a * _uscale_cli
                    _rr['cell_A'] = (_A_e4 * (3.0 * a / math.sqrt(2.0)) * _uscale_cli).tolist()
                    for _pk in ('positions', 'positions_uma', 'positions_dft'):
                        _rr[_pk] = np.asarray(_rr[_pk], float) * _uscale_cli
            return _w

        _g1_cli_pass = _e4_dgap_pack(gi0, widen_4b=False)
        _dump({'manifest_sha256': sha, 'g0': _cli_uma_fwd(gi0), 'g1': _g1_cli_pass,
               'ranking': {'se_E1_corr': ok(2.0, 'eV/cluster'),
                           'entries': [{'element': 'Mg', 'group': 'M2+', 'states': {'8c': S(2.0, ok(-0.2, 'eV'), ok(0.2, 'eV'), ok(0.2, 'eV'))}}]}}, rf_ro)
        cp_ro = _sp.run([sys.executable, os.path.abspath(__file__), 'readout', '--manifest', mf_ro, '--results', rf_ro, '--out', of_ro],
                        capture_output=True, text=True)
        ro_out = _load(of_ro) if os.path.isfile(of_ro) else {}
        chk(cp_ro.returncode == 0 and ro_out.get('G0', {}).get('pass') is True
            and 'user_decision_required' in ro_out.get('ranking', {})
            and ro_out.get('ranking', {}).get('stage2') == [],
            'CLI readout P1-2 음성: G0·G1 통과해도 Se 층 3 + G4 누락 시 stage2=[] (사용자 결정 전 실행 명단 비움)')
        # FH P1-5 & P1-6 CLI 종단간 음성 시험
        gi_near = copy.deepcopy(gi0)
        for m_k in ('uma', 'dft'):
            gi_near['zr_8c_minus_4b'][m_k] = ok(-0.04, 'eV/cell')
            zr4_rows = [r_ for r_ in gi_near['rel_energy_groups']['Zr'] if r_['state'] == '4b']
            off_4b = 0.04 - next(r_[m_k]['value'] for r_ in zr4_rows if r_['role'] == 'cstar')
            for r_ in zr4_rows:
                r_[m_k] = ok(r_[m_k]['value'] + off_4b, 'eV/cell')
        _pkt_cli = {'E2': ok(-0.2, 'eV'), 'E3_escape_min': ok(0.3, 'eV'), 'E3_far_KRA': ok(0.2, 'eV')}
        _ent_cli = [{'element': 'Mg', 'group': 'M2+', 'states': {'8c': S(0.05, ok(-0.2, 'eV'), ok(0.3, 'eV'), ok(0.2, 'eV'))}}]
        rf_q6 = os.path.join(td_cli, 'res_q6.json')
        of_q6 = os.path.join(td_cli, 'out_q6.json')
        _dump({'manifest_sha256': sha, 'g0': _cli_uma_fwd(gi_near),
               'g1': _e4_dgap_pack(gi_near, widen_4b=True, use_alias=True),
               'g4': {'small': _pkt_cli, 'big': _pkt_cli},
               'ranking': {'se_E1_corr': ok(0.05, 'eV/cluster'), 'entries': _ent_cli,
                           'g1_user_choice': {'decision_id': AMEND1_DECISION_ID, 'choice': 'proceed'}}}, rf_q6)
        cp_q6 = _sp.run([sys.executable, os.path.abspath(__file__), 'readout', '--manifest', mf_ro, '--results', rf_q6, '--out', of_q6],
                        capture_output=True, text=True)
        q6_out = _load(of_q6) if os.path.isfile(of_q6) else {}
        rf_half = os.path.join(td_cli, 'res_half.json')
        of_half = os.path.join(td_cli, 'out_half.json')
        _dump({'manifest_sha256': sha, 'g0': _cli_uma_fwd(gi0),
               'g1': _g1_cli_pass,
               'g4': {'small': _pkt_cli},
               'ranking': {'se_E1_corr': ok(0.05, 'eV/cluster'), 'entries': _ent_cli}}, rf_half)
        cp_half = _sp.run([sys.executable, os.path.abspath(__file__), 'readout', '--manifest', mf_ro, '--results', rf_half, '--out', of_half],
                          capture_output=True, text=True)
        half_out = _load(of_half) if os.path.isfile(of_half) else {}
        chk(cp_q6.returncode == 0 and q6_out.get('G1', {}).get('state') == 'user_decision'
            and q6_out.get('ranking', {}).get('stage2') == [] and 'refused' in q6_out.get('ranking', {})
            and cp_half.returncode == 0 and half_out.get('ranking', {}).get('stage2') == [],
            'CLI readout FH P1-5/P1-6 음성: zr_site_delta_eV 생략 Q6 직접 소비 + amend1 사전결정 거부 + small-only G4 차단')

        # ── FK R3 종합 검증 (P0-1..4 · P1-5..8 · P1-10..11) ─────────────────────────────────
        # FK P0-1: D08 forward_single_points → G0① Zr C* 두 행에서 UMA·DFT 직접 차 산출 · 모순 zr_8c_minus_4b 거부
        g0_stale_dft = copy.deepcopy(gi_near)
        g0_stale_dft['zr_8c_minus_4b']['dft'] = ok(-0.45, 'eV/cell')
        g0_no_dup = copy.deepcopy(gi_near)
        del g0_no_dup['zr_8c_minus_4b']
        g0_miss_4b = copy.deepcopy(gi0)
        g0_miss_4b['rel_energy_groups']['Zr'] = [r_ for r_ in g0_miss_4b['rel_energy_groups']['Zr']
                                                 if not (r_['state'] == '4b' and r_['role'] == 'cstar')]
        g0_nodup_res = gate_g0(g0_no_dup, DEC)
        chk(not gate_g0(g0_stale_dft, DEC)['pass'] and gate_g0(g0_stale_dft, DEC)['criteria']['3']['passed'] is None
            and g0_nodup_res['pass'] and abs(g0_nodup_res['criteria']['3']['dft_delta_eV_per_cell'] - (-0.04)) < 1e-9
            and gate_g0(g0_miss_4b, DEC)['criteria']['3']['passed'] is None,
            'FK P0-1: G0③ Zr C* 두 행 직접 차 산출 (생략 통과 · 모순 zr_8c_minus_4b 거부 · 4b C* 누락 거부)')

        # FK P0-2: D07 힘 좌표·원소·자리표·공공목록(0개도 []) 필수 + 국소 집합 재계산 + 좌표↔자리표 대조
        g0_nocoord = copy.deepcopy(gi0)
        del g0_nocoord['forces'][0]['positions_dft']
        g0_nosym = copy.deepcopy(gi0)
        del g0_nosym['forces'][0]['symbols_dft']
        g0_se_novac = copy.deepcopy(gi0)
        se_row = next(r_ for r_ in g0_se_novac['forces'] if r_['role'] == 'Se_cstar')
        se_row['local_idx'] = [0]
        del se_row['vacancy_sites']
        g0_swap_both = copy.deepcopy(gi0)
        sr_both = next(r_ for r_ in g0_swap_both['forces'] if r_['role'] == 'Se_cstar')
        li_se = sr_both['local_idx']
        i_sw = li_se[1]
        j_sw = next(k_ for k_, el_ in enumerate(sr_both['symbols']) if k_ not in li_se and el_ == 'Li')
        for _pk in ('positions', 'positions_uma', 'positions_dft'):
            sr_both[_pk][[i_sw, j_sw]] = sr_both[_pk][[j_sw, i_sw]]
        g0_recomp_fail = copy.deepcopy(gi0)
        sr_rc = next(r_ for r_ in g0_recomp_fail['forces'] if r_['role'] == 'Se_cstar')
        del sr_rc['local_idx']
        sr_rc['F_dft'][li_se[1]] = sr_rc['F_uma'][li_se[1]] + [0.95, 0.0, 0.0]
        chk(gate_g0(g0_nocoord, DEC)['criteria']['2']['passed'] is None
            and gate_g0(g0_nosym, DEC)['criteria']['2']['passed'] is None
            and gate_g0(g0_se_novac, DEC)['criteria']['2']['passed'] is None
            and gate_g0(g0_swap_both, DEC)['criteria']['2']['passed'] is None
            and gate_g0(g0_recomp_fail, DEC)['criteria']['2']['passed'] is False,
            'FK P0-2: 좌표·원소·vacancy_sites([]) 누락 · 좌표↔자리표 Li 교환 전부 거부 + local_idx 생략 시 기하 재계산으로 국소 오차 검출')

        # FK P0-3, P0-4 & P1-8: NaN 고유값 차단 · 36/64점 역격자 정규화/대칭 다중도 · 카드 기본폭 · 상대/절대 저장 경로
        A_ob = (np.ones((3, 3)) - np.eye(3)) / math.sqrt(2.0)

        def _fk_mesh(n_k, full_mode=False):
            pts_ = []
            for v_ in itertools.product(range(n_k), repeat=3):
                if full_mode:
                    pts_.append((tuple((x_ if 2 * x_ <= n_k else x_ - n_k) / n_k for x_ in v_), 1))
                else:
                    opp_ = tuple(-x_ % n_k for x_ in v_)
                    if v_ <= opp_:
                        pts_.append((tuple((x_ if 2 * x_ <= n_k else x_ - n_k) / n_k for x_ in v_), 1 if opp_ == v_ else 2))
            return pts_

        def _fk_cart(p_):
            return np.linalg.solve(A_ob, p_)

        def _fk_pw(scf_mode=False, pts_=None, folder='./tmp/si.save', width=0.005, state_='reg'):
            if pts_ is None:
                pts_ = _fk_mesh(3 if scf_mode else 4)
            mult_ = sum(w_ for _, w_ in pts_)
            occ_ = f'  Gaussian smearing, width (Ry)={width:8.4f}' if scf_mode else ''
            ls_ = [
                '     Program PWSCF v.7.4.1 starts',
                '     lattice parameter (alat) = 10.0000 a.u.',
                f'     unit-cell volume = {1000 * np.linalg.det(A_ob):12.4f} (a.u.)^3',
                '     number of atoms/cell = 2',
                '     number of electrons = 8.00',
                '     number of Kohn-Sham states= 6',
                '     crystal axes: (cart. coord. in units of alat)',
            ]
            for j_, row_ in enumerate(A_ob, 1):
                ls_.append(f'         a({j_}) = (' + ''.join(f'{x_:12.7f}' for x_ in row_) + ' )')
            ls_.extend([
                '', '     site n.     atom                  positions (alat units)',
                '         1        Si     tau(   1) = (   0.0000000   0.0000000   0.0000000  )',
                '         2        Si     tau(   2) = (   0.3152000   0.2835000   0.2961000  )',
                '', f'     number of k points={len(pts_):6d}{occ_}',
            ])
            for cr_ in (False, True):
                ls_.append(' ' * 23 + ('cryst. coord.' if cr_ else 'cart. coord. in units 2pi/alat'))
                for j_, (p_, w_) in enumerate(pts_, 1):
                    vc_ = p_ if cr_ else _fk_cart(p_)
                    ls_.append(f'        k({j_:5d}) = (' + ''.join(f'{x_:12.7f}' for x_ in vc_) + f'), wk ={2 * w_ / mult_:12.7f}')
                ls_.append('')
            if scf_mode:
                ls_.append('     End of self-consistent calculation')
            else:
                ls_.extend(['     The potential is recalculated from file :', '     ' + folder + '/charge-density',
                            '     Band Structure Calculation', '     End of band structure calculation'])
            for j_, (p_, _) in enumerate(pts_):
                bs_ = [-8.0, -5.0, -3.0, 1.0, 1.5, 4.0]
                if j_ == 1 and state_ in ('cross', 'nan'):
                    bs_[3:5] = [1.8 if state_ == 'cross' else float('nan'), 2.0]
                ls_.extend(['', '          k =' + ''.join(f'{x_:7.4f}' for x_ in _fk_cart(p_)) + ' (   100 PWs)   bands (ev):',
                            '', '  ' + ''.join(f'{e_:9.4f}' for e_ in bs_)])
            if scf_mode:
                ls_.extend(['     the Fermi energy is     1.2500 ev',
                            '     convergence has been achieved in   9 iterations',
                            '     Writing all to output data dir ' + folder + '/ :'])
            else:
                ls_.append('     highest occupied, lowest unoccupied level (ev):     1.0000    1.5000')
            ls_.append('   JOB DONE.')
            return '\n'.join(ls_) + '\n'

        fk_scf, fk_nscf36 = _fk_pw(True), _fk_pw(False)
        fk_scf64, fk_nscf64 = _fk_pw(True, pts_=_fk_mesh(3, True)), _fk_pw(False, pts_=_fk_mesh(4, True))
        m4_pts = _fk_mesh(4)
        m4_alias = list(m4_pts)
        m4_alias[m4_alias.index(((0.0, 0.5, 0.0), 1))] = ((0.0, 0.0, -0.5), 1)
        m4_badw = list(m4_pts)
        m4_badw[1], m4_badw[3] = (m4_badw[1][0], 1), (m4_badw[3][0], 3)
        m4_off = list(m4_pts)
        m4_off[1] = ((0.0, 0.0, 0.13), 2)
        fk_ord = dict(expected_nk_nscf=36, expected_nbnd_nscf=6, expected_kgrid_nscf=(4, 4, 4),
                      expected_degauss_scf=0.005, expected_kpts_nscf=[_fk_cart(p_) for p_, _ in m4_pts])
        chk(e4_gap_record(fk_scf, fk_nscf36, sealed, expected_nk_nscf=36, expected_nbnd_nscf=6)['status'] == 'ok'
            and e4_gap_record(fk_scf64, fk_nscf64, sealed, expected_nk_nscf=64, expected_nbnd_nscf=6)['status'] == 'ok'
            and gap_record(_fk_pw(True, state_='cross'), fk_nscf36, expected_kgrid_nscf=(4, 4, 4))['status'] == 'flagged'
            and gap_record(_fk_pw(True, state_='nan'), fk_nscf36, **fk_ord)['status'] == 'failed'
            and gap_record(fk_scf, _fk_pw(False, state_='nan'), **fk_ord)['status'] == 'failed',
            'FK P0-3: 36/64점 이중 k표 통과 · SCF 띠겹침 flagged · SCF/NSCF 고유값 NaN → failed (ok 반전 차단)')
        chk(gap_record(_fk_pw(True, width=0.02), fk_nscf36)['status'] == 'failed'
            and gap_record(fk_scf, _fk_pw(False, pts_=m4_off), expected_nk_nscf=36, expected_nbnd_nscf=6)['status'] == 'failed'
            and gap_record(fk_scf, _fk_pw(False, pts_=m4_alias), expected_kgrid_nscf=(4, 4, 4))['status'] == 'failed'
            and raises(lambda: _validate_pwscf_gap(_fk_pw(False, pts_=m4_alias), role='nscf', require_gamma=False), ValueError)
            and gap_record(fk_scf, _fk_pw(False, pts_=m4_badw), **fk_ord)['status'] == 'failed',
            'FK P0-4: 카드 기본폭(0.005) 강제 · 개수만 지정한 격자밖(0.13) 거부 · 역격자 등가 중복(35고유점) 거부 · 다중도 2,2→1,3 변조 거부')
        chk(gap_record(fk_scf, _fk_pw(False, folder='/tmp/si.save'), **fk_ord)['status'] == 'failed'
            and gap_record(fk_scf, fk_nscf36, scf_cwd='/work/a', nscf_cwd='/work/b')['status'] == 'failed'
            and gap_record(fk_scf, fk_nscf36, scf_cwd='/work/a')['status'] == 'failed'
            and gap_record(fk_scf, _fk_pw(False, folder='/work/zr/tmp/si.save'), scf_cwd='/work/zr', nscf_cwd='/work/zr')['status'] == 'ok',
            'FK P1-8: ./tmp/si.save 대 /tmp/si.save 거부 · 다른 cwd·한쪽 cwd 거부 · 동일 절대 경로 해석만 ok')

        # FK P1-5 & P1-6: 30칸 외 고정 계획 수정/봉인 거부 + 음수/0 B₀·V₀ 거부
        m_al = copy.deepcopy(mm)
        m_al['enumeration']['roster'] = [r_ for r_ in m_al['enumeration']['roster'] if not (r_['element'] == 'Al' and r_['site'] == '4b')]
        m_k2 = copy.deepcopy(mm)
        m_k2['qe']['e4_nscf_k'] = [2, 2, 2]
        m_w2 = copy.deepcopy(mm)
        m_w2['qe']['degauss_Ry'] = 0.02
        m_al_forged = copy.deepcopy(m_al)
        m_al_forged['seal'] = {'sha256': manifest_hash(m_al_forged), 'sealed_at': '2026-12-13'}
        m_tpl_rat = copy.deepcopy(m)
        for d_ in m_tpl_rat['open_decisions']:
            d_['chosen'] = d_['recommendation']
        chk(len(manifest_missing(m_tpl_rat)) == 30
            and raises(lambda: set_field(copy.deepcopy(mm), 'enumeration.roster', []), ReadoutRefused)
            and raises(lambda: set_field(copy.deepcopy(mm), 'qe.e4_nscf_k', [2, 2, 2]), ReadoutRefused)
            and raises(lambda: set_field(copy.deepcopy(mm), 'qe.degauss_Ry', 0.02), ReadoutRefused)
            and raises(lambda: seal_manifest(m_al), ReadoutRefused)
            and raises(lambda: seal_manifest(m_k2), ReadoutRefused)
            and raises(lambda: seal_manifest(m_w2), ReadoutRefused)
            and raises(lambda: verify_sealed(m_al_forged), ReadoutRefused),
            'FK P1-5: 비-30칸 고정 계획(Al 4b · 4×4×4 · 0.005 폭) set_field/봉인/위조재검증 전부 거부 · 원 템플릿 빈칸 30 유지')
        bad_neg_b0 = copy.deepcopy(mm)
        bad_neg_b0['uma_li2s_B0']['energies_eV'] = [0.0, -1.0, 1.0, 1.0, 1.0, -1.0, 0.0]
        bad_neg_b0['uma_li2s_B0']['B0_GPa'] = -50.0
        bad_zero_b0 = copy.deepcopy(mm)
        bad_zero_b0['uma_li2s_B0']['B0_GPa'] = 0.0
        chk(raises(lambda: fit_b0(bad_neg_b0['uma_li2s_B0']['volumes_A3'], bad_neg_b0['uma_li2s_B0']['energies_eV'],
                                  bad_neg_b0['uma_li2s_B0']['volume_fractions'], host_prim_volume(mm['host']['uma']['prim_cell_A'])), ValueError)
            and raises(lambda: seal_manifest(bad_neg_b0), ReadoutRefused)
            and raises(lambda: seal_manifest(bad_zero_b0), ReadoutRefused)
            and e1_record(ok(-370.0, 'eV/cell'), tgt, ph, 1, stress_GPa=np.diag([-1.0, -1.0, -1.0]), V0_A3=-10.0, B0_GPa=40.0)['E1_corr']['status'] == 'undefined',
            'FK P1-6: 음수/0 재적합·저장 B₀·V₀ 봉인 및 fit_b0 거부 · 음수 V₀ E1_corr undefined')

        # FK P1-7: G1 미상 자리 순서 추정 제거 + 출처 복제 차단
        g0_near_gh = {'pass': True, 'criteria': {'3': {'passed': True, 'dft_delta_eV_per_cell': -0.04,
                                                       'geometry_hash_8c': 'gh_8c', 'geometry_hash_4b': 'gh_4b'}}}
        chk(gate_g1(g0_near_gh, None, ok(-0.1, 'eV'), dgap_zr_8c=ok(-0.1, 'eV', site='8c', source_sha256='a' * 64),
                    dgap_zr_alt=ok(-0.1, 'eV', source_sha256='a' * 64))['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.1, 'eV'), dgap_zr_8c=ok(-0.1, 'eV', site='8c', source_sha256='a' * 64),
                        dgap_zr_alt=ok(-0.1, 'eV', source_sha256='b' * 64))['state'] == 'incomplete'
            and gate_g1(g0_near_gh, ok(-0.1, 'eV', source_sha256='a' * 64), ok(-0.1, 'eV'),
                        dgap_zr_alt=ok(-0.1, 'eV', source_sha256='a' * 64))['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.1, 'eV'),
                        dgap_zr_8c=ok(-0.1, 'eV', site='8c', source_sha256='a' * 64),
                        dgap_zr_4b=ok(-0.1, 'eV', site='4b', source_sha256='a' * 64))['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.1, 'eV'),
                        dgap_zr_8c=ok(-0.1, 'eV', site='8c', geometry_hash='gh_4b'),
                        dgap_zr_4b=ok(-0.1, 'eV', site='4b', geometry_hash='gh_4b'))['state'] == 'incomplete'
            and gate_g1({'pass': True}, ok(0.0, 'eV', site='8c'), ok(0.0, 'eV'), zr_site_delta_eV=-0.45)['state'] == 'incomplete',
            'FK P1-7: G1 미상 site 순서 추정 제거 · 동일 source_sha256 복제 차단 · geometry_hash 불일치 차단 · G0 누락 delta 차단')

        # FK P1-10 & P1-11: 독립 궤도/홉 도출 · escape_present 엄격 bool · 불완전 응력 · 문자열 "false" · 후보/항목 범위 G4 면제 · results_seen is True
        mg_orbs = expected_orbits_for_family('8c', 1)
        mg_cstar = mg_orbs[0]
        mg_hplan = expected_escape_hops_for_orbit(mg_cstar, '8c', 1, DEC)
        chk(raises(lambda: pick_cstar([{'orbit_id': mg_cstar, 'energy': ok(0.0, 'eV/cell')}], [mg_cstar], family=('8c', 1)), ValueError)
            and raises(lambda: pick_cstar([{'orbit_id': mg_cstar, 'energy': ok(0.0, 'eV/cell')}], [mg_cstar]), ValueError)
            and pick_cstar([{'orbit_id': o_, 'energy': ok(0.01 * i_, 'eV/cell')} for i_, o_ in enumerate(mg_orbs)], family=('8c', 1))['complete']
            and e3_summary([p1_h], far, None, DEC)['E3_escape_min']['status'] == 'failed'
            and raises(lambda: e3_summary([p1_h], far, False, DEC), ValueError)
            and raises(lambda: e3_summary([dict(p1, hop_id='fake_h')], far, True, DEC, ['fake_h'], cstar_orbit=mg_cstar, site='8c', k_v=1), ValueError)
            and e_eff(ok(-0.2, 'eV'), undefined('없음', 'eV'), ok(0.2, 'eV'), None)['status'] == 'failed'
            and e_eff(ok(-0.2, 'eV'), failed('x', 'eV'), ok(0.2, 'eV'), None)['status'] == 'failed'
            and e_eff(ok(-0.2, 'eV'), failed('x', 'eV'), ok(0.2, 'eV'), False)['status'] == 'failed'
            and raises(lambda: pressure_GPa([[0.0]]), ValueError)
            and raises(lambda: pressure_GPa([0, 0, 0, None, 0, 0]), ValueError)
            and raises(lambda: neb_profile([0.0, 0.3, 0.0], 1, pos3, kmv, at.cell.array), ValueError),
            'FK P1-10/11 단위: 궤도·홉 공동 축소 거부 · escape_present=None/모순False 보류 · [[0.]]/None 응력 거부 · 비-bool converged 거부')
        # 엄격 bool (g3_444_verified="false" · g4_redo_completed="false") + 불완전 응력 + 후보/항목 G4 면제 + results_seen is True
        st_bad_s1 = dict(S(0.1, ok(-0.2, 'eV'), ok(0.3, 'eV'), ok(0.2, 'eV')), stress_GPa=[[0.0]])
        del st_bad_s1['g3']
        st_bad_s2 = dict(S(0.1, ok(-0.2, 'eV'), ok(0.3, 'eV'), ok(0.2, 'eV')), stress_GPa=[0, 0, 0, None, 0, 0])
        del st_bad_s2['g3']
        st_g3_str = dict(S(0.1, ok(-0.2, 'eV'), ok(0.3, 'eV'), ok(0.2, 'eV')), g3=g3_flag_rec, g3_444_verified='false')
        chk(rank([{'element': 'Mg', 'group': 'M2+', 'states': {'8c': st_bad_s1}}], gates_ok, DEC)['stage2'] == []
            and rank([{'element': 'Mg', 'group': 'M2+', 'states': {'8c': st_bad_s2}}], gates_ok, DEC)['stage2'] == []
            and rank([{'element': 'Mg', 'group': 'M2+', 'states': {'8c': st_g3_str}}], gates_ok, DEC)['stage2'] == []
            and rank(seven[:1], dict(gates_ok, g4={'exceeded': {'E2': False, 'dE3': False, 'far_KRA': True},
                                                   'redo_at_444': ['far_KRA'], 'cannot_judge': []},
                                     g4_redo_completed='false'), DEC)['stage2'] == []
            and raises(lambda: rank([seven[0], copy.deepcopy(seven[0])], gates_ok, DEC), GateRefused),
            'FK P1-10/11 순위: [[0.]]/None 응력 · "false" 문자열 재검완료 · 중복 Mg 전부 차단')
        with tempfile.TemporaryDirectory() as td_w:
            os.makedirs(os.path.join(td_w, os.path.dirname(DECISIONS_PATH)), exist_ok=True)
            with open(os.path.join(td_w, DECISIONS_PATH), 'w', encoding='utf-8') as fh:
                json.dump({'decisions': [
                    {'id': 'D-g4-mg', 'status': 'active', 'decision_state': 'active', 'scope': DECISION_SCOPE,
                     'card': CARD_PATH, 'results_seen': True, 'gate_action': {'gate': 'G4', 'choice': 'waive', 'candidates': ['Mg']}},
                    {'id': 'D-g4-ca', 'status': 'active', 'decision_state': 'active', 'scope': DECISION_SCOPE,
                     'card': CARD_PATH, 'results_seen': True, 'gate_action': {'gate': 'G4', 'choice': 'waive', 'candidates': ['Ca']}},
                    {'id': 'D-g4-noseen', 'status': 'active', 'decision_state': 'active', 'scope': DECISION_SCOPE,
                     'card': CARD_PATH, 'gate_action': {'gate': 'G4', 'choice': 'waive', 'candidates': ['Mg']}},
                    {'id': 'D-g4-strseen', 'status': 'active', 'decision_state': 'active', 'scope': DECISION_SCOPE,
                     'card': CARD_PATH, 'results_seen': 'false', 'gate_action': {'gate': 'G4', 'choice': 'waive', 'candidates': ['Mg']}},
                    {'id': 'D-g4-item-e2', 'status': 'active', 'decision_state': 'active', 'scope': DECISION_SCOPE,
                     'card': CARD_PATH, 'results_seen': True, 'gate_action': {'gate': 'G4', 'choice': 'waive', 'candidates': ['Mg'], 'items': ['E2']}},
                ]}, fh)
            base_nog4 = {'g0': {'pass': True}, 'g1': {'state': 'pass'}, 'g2_mode': 'active'}
            g4_far_redo = {'exceeded': {'E2': False, 'dE3': False, 'far_KRA': True}, 'redo_at_444': ['far_KRA'], 'cannot_judge': []}
            chk(rank(seven[:1], dict(base_nog4, g4_waiver={'decision_id': 'D-g4-mg', 'choice': 'waive', 'candidate': 'Mg'}), DEC, root=td_w)['stage2'] == ['Mg']
                and rank(seven[:1], dict(base_nog4, g4_waiver={'decision_id': 'D-g4-ca', 'choice': 'waive', 'candidate': 'Ca'}), DEC, root=td_w)['stage2'] == []
                and rank(seven[:1], dict(base_nog4, g4_waiver={'decision_id': 'D-g4-noseen', 'choice': 'waive', 'candidate': 'Mg'}), DEC, root=td_w)['stage2'] == []
                and rank(seven[:1], dict(base_nog4, g4_waiver={'decision_id': 'D-g4-strseen', 'choice': 'waive', 'candidate': 'Mg'}), DEC, root=td_w)['stage2'] == []
                and rank(seven[:1], dict(base_nog4, g4=g4_far_redo, g4_waiver={'decision_id': 'D-g4-item-e2', 'choice': 'waive', 'candidate': 'Mg'}), DEC, root=td_w)['stage2'] == [],
                'FK P1-11 면제 범위: G4 Mg 면제만 통과 · Ca 한정 면제/results_seen 누락·"false"/항목 불일치(E2≠far_KRA) 전부 차단')

        # FK P1-10 전체 1단계 명단(29후보) 종단간 CLI readout 양성 대조 + 누락/중복/미상궤도/미상공공 음성 차단
        def _sample_orbit_and_hops(site_k, kv_):
            fam_ = O.Family(cell, '8c' if site_k == '8c+4a' else site_k, kv_, anion=(site_k == '8c+4a'))
            x_ = (13,) if fam_.k_x else ()
            if kv_ == 0:
                v_ = ()
            else:
                cand_ = fam_.grammar_sites() if fam_.burnside() > O.N_CAP else fam_.v_cand
                cand_ = sorted(cand_, key=lambda i_: (int(fam_.shell_of[i_]), i_))
                v_ = tuple(sorted(cand_[:kv_]))
            oid_ = fam_.orbit_id(x_, v_)
            hp_ = expected_escape_hops_for_orbit(oid_, site_k, kv_, DEC) if kv_ >= 1 else {'has_first_shell_vacancy': False, 'hop_ids': []}
            return oid_, hp_

        full_entries = []
        for idx_r, (el_, grp_, st_pairs) in enumerate(ROSTER):
            st_map = {}
            for st_k, kv_ in st_pairs:
                oid_, hp_ = _sample_orbit_and_hops(st_k, kv_)
                if kv_ == 0:
                    st_map[st_k] = {'k_V': 0, 'E1_corr': ok(0.10, 'eV/cluster'), 'orbit_cstar': oid_,
                                    'E2': undefined('k_V 0', 'eV'), 'E3_escape_min': undefined('k_V 0', 'eV'),
                                    'E3_far_KRA': undefined('k_V 0', 'eV'), 'escape_present': False, 'g3': _g3_zero}
                else:
                    esc_p = hp_['has_first_shell_vacancy']
                    e_esc = ok(0.20 + 0.01 * idx_r, 'eV') if esc_p else undefined('첫 껍질 공공 없음', 'eV')
                    st_rec = {'k_V': kv_, 'E1_corr': ok(0.10 + (0.05 if st_k == '4b' else 0.0), 'eV/cluster'),
                              'orbit_cstar': oid_, 'E2': ok(-0.10, 'eV'), 'E3_escape_min': e_esc,
                              'E3_far_KRA': ok(0.15, 'eV'), 'escape_present': esc_p, 'g3': _g3_zero}
                    if esc_p:
                        st_rec['escape_hop_ids'] = hp_['hop_ids']
                    st_map[st_k] = st_rec
            full_entries.append({'element': el_, 'group': grp_, 'states': st_map})
        full_res = {'manifest_sha256': sha, 'g0': _cli_uma_fwd(gi0),
                    'g1': _g1_cli_pass,
                    'g4': {'small': _pkt_cli, 'big': _pkt_cli},
                    'ranking': {'se_E1_corr': ok(0.05, 'eV/cluster'), 'entries': full_entries}}

        def _cli_ro(payload, tag_):
            rf_ = os.path.join(td_cli, f'fk_{tag_}_in.json')
            of_ = os.path.join(td_cli, f'fk_{tag_}_out.json')
            _dump(payload, rf_)
            cp_ = _sp.run([sys.executable, os.path.abspath(__file__), 'readout', '--manifest', mf_ro, '--results', rf_, '--out', of_],
                          capture_output=True, text=True)
            return cp_.returncode, _load(of_) if os.path.isfile(of_) else {}

        rc_ok, out_ok = _cli_ro(full_res, 'full_ok')
        res_no_al4b = copy.deepcopy(full_res)
        del next(e_ for e_ in res_no_al4b['ranking']['entries'] if e_['element'] == 'Al')['states']['4b']
        _, out_no_al4b = _cli_ro(res_no_al4b, 'no_al4b')
        res_drop_mg = copy.deepcopy(full_res)
        res_drop_mg['ranking']['entries'] = [e_ for e_ in res_drop_mg['ranking']['entries'] if e_['element'] != 'Mg']
        _, out_drop_mg = _cli_ro(res_drop_mg, 'drop_mg')
        res_bad_orb = copy.deepcopy(full_res)
        next(e_ for e_ in res_bad_orb['ranking']['entries'] if e_['element'] == 'Mg')['states']['8c']['orbit_cstar'] = 'not_a_planned_orbit'
        _, out_bad_orb = _cli_ro(res_bad_orb, 'bad_orb')
        res_bad_hop = copy.deepcopy(full_res)
        next(e_ for e_ in res_bad_hop['ranking']['entries'] if e_['element'] == 'Mg')['states']['8c']['escape_hop_ids'] = []
        _, out_bad_hop = _cli_ro(res_bad_hop, 'bad_hop')
        chk(rc_ok == 0 and len(out_ok.get('ranking', {}).get('stage2', [])) == K_STAGE2
            and out_no_al4b.get('ranking', {}).get('stage2') == []
            and out_drop_mg.get('ranking', {}).get('stage2') == []
            and out_bad_orb.get('ranking', {}).get('stage2') == []
            and out_bad_hop.get('ranking', {}).get('stage2') == [],
            'FK P1-10 CLI readout: 29후보 정본 명단·궤도·홉 완전 대조 → stage2 5종 통과 · Al 4b 누락/Mg 탈락/미상 궤도/홉 불일치 전부 stage2=[]')

        # ── FN R4 봉인·0단계 진입 차단 6건 + P2 검증 ───────────────────────────────────────
        # FN P0-1: D07·D08 역할별 실구조(자리·공공 수) 대조 + 양립 불가 역할 공유 거부 + 공통 좌표/원소 대체 금지
        def _swap_force_row(g0_d, src_role, dst_role, keep_hash=False):
            a_r = next(r_ for r_ in g0_d['forces'] if r_['role'] == src_role)
            b_r = next(r_ for r_ in g0_d['forces'] if r_['role'] == dst_role)
            keep_k = ('label', 'role', 'geometry_hash') if keep_hash else ('label', 'role')
            saved = {k_: b_r[k_] for k_ in keep_k}
            b_r.update(copy.deepcopy(a_r))
            b_r.update(saved)

        fn_swap_e4 = copy.deepcopy(gi0)
        _swap_force_row(fn_swap_e4, 'E4_Zr8c', 'E4_Zr4b', keep_hash=False)
        fn_swap_4b_kh = copy.deepcopy(gi0)
        _swap_force_row(fn_swap_4b_kh, 'Zr8c_cstar', 'Zr4b_cstar', keep_hash=True)
        fn_same_cstar = copy.deepcopy(gi0)
        _swap_force_row(fn_same_cstar, 'Zr8c_cstar', 'Zr4b_cstar', keep_hash=False)
        zr_cs = [r_ for r_ in fn_same_cstar['rel_energy_groups']['Zr'] if r_['role'] == 'cstar']
        for k_ in ('geometry_hash', 'uma', 'dft'):
            zr_cs[1][k_] = copy.deepcopy(zr_cs[0][k_])
        del fn_same_cstar['zr_8c_minus_4b']
        fn_cstar_sec_gh = copy.deepcopy(gi0)
        fn_cstar_sec_gh['rel_energy_groups']['CuI'][1]['geometry_hash'] = fn_cstar_sec_gh['rel_energy_groups']['CuI'][0]['geometry_hash']
        fn_cstar_sec_gh['rel_energy_groups']['CuI'][1]['uma'] = copy.deepcopy(fn_cstar_sec_gh['rel_energy_groups']['CuI'][0]['uma'])
        fn_cstar_sec_gh['rel_energy_groups']['CuI'][1]['dft'] = copy.deepcopy(fn_cstar_sec_gh['rel_energy_groups']['CuI'][0]['dft'])
        fn_neb_same = copy.deepcopy(gi0)
        _swap_force_row(fn_neb_same, 'NEB_CuI_initial', 'NEB_CuI_final', keep_hash=False)
        fn_neb_same_kh = copy.deepcopy(gi0)
        _swap_force_row(fn_neb_same_kh, 'NEB_CuI_initial', 'NEB_CuI_final', keep_hash=True)
        fn_neb_zr_mis = copy.deepcopy(gi0)
        _swap_force_row(fn_neb_zr_mis, 'E4_Zr4b', 'NEB_Zr_final', keep_hash=True)
        fn_all_4b_as_8c = copy.deepcopy(gi0)
        for _src8, _dst4 in (('Zr8c_cstar', 'Zr4b_cstar'), ('Zr8c_second', 'Zr4b_second'),
                             ('Zr8c_released', 'Zr4b_released'), ('E4_Zr8c', 'E4_Zr4b')):
            _swap_force_row(fn_all_4b_as_8c, _src8, _dst4, keep_hash=True)
        fn_drop_dft_pos = copy.deepcopy(gi0)
        del next(r_ for r_ in fn_drop_dft_pos['forces'] if r_['role'] == 'Se_cstar')['positions_dft']
        fn_bad_common_pos = copy.deepcopy(gi0)
        sr_cp = next(r_ for r_ in fn_bad_common_pos['forces'] if r_['role'] == 'Se_cstar')
        sr_cp['positions'] = sr_cp['positions'].copy()
        sr_cp['positions'][0, 0] += 0.5
        fn_bad_common_sym = copy.deepcopy(gi0)
        sr_cs = next(r_ for r_ in fn_bad_common_sym['forces'] if r_['role'] == 'Se_cstar')
        sr_cs['symbols'] = list(reversed(sr_cs['symbols']))
        _fn_neb_mis_res = gate_g0(fn_neb_zr_mis, DEC)['criteria']['2']
        chk(gate_g0(fn_swap_e4, DEC)['criteria']['2']['passed'] is None
            and gate_g0(fn_swap_4b_kh, DEC)['criteria']['2']['passed'] is None
            and gate_g0(fn_all_4b_as_8c, DEC)['criteria']['2']['passed'] is None
            and gate_g0(fn_same_cstar, DEC)['criteria']['1']['passed'] is None
            and gate_g0(fn_same_cstar, DEC)['criteria']['2']['passed'] is None
            and gate_g0(fn_same_cstar, DEC)['criteria']['3']['passed'] is None
            and gate_g0(fn_cstar_sec_gh, DEC)['criteria']['1']['passed'] is None
            and gate_g0(fn_neb_same, DEC)['criteria']['2']['passed'] is None
            and gate_g0(fn_neb_same_kh, DEC)['criteria']['2']['passed'] is None
            and _fn_neb_mis_res['passed'] is None and '도펀트 자리/공공 수' in _fn_neb_mis_res.get('why', '')
            and gate_g0(fn_drop_dft_pos, DEC)['criteria']['2']['passed'] is None
            and gate_g0(fn_bad_common_pos, DEC)['criteria']['2']['passed'] is None
            and gate_g0(fn_bad_common_sym, DEC)['criteria']['2']['passed'] is None,
            'FN P0-1: D07·D08 8c↔4b 교체 · 동일 C* 복제 · NEB 끝점 중복/상태불일치 · positions_dft 누락 공통좌표 대체 전부 거부')

        # FN P0-2 + P2 UMA 0 동률: G0④ Cu/I·Zr E2 를 고정 C*·released 원행에서 직접 산출 + 요약 불일치 거부 + 0 동률 대칭 실패
        fn_stale_e2 = copy.deepcopy(gi0)
        fn_stale_e2['rel_energy_groups']['CuI'][2]['dft'] = ok(0.14, 'eV/cell')
        fn_derived_e2 = copy.deepcopy(fn_stale_e2)
        fn_derived_e2['E2']['CuI']['dft'] = ok(-0.14, 'eV')
        fn_omit_e2 = copy.deepcopy(gi0)
        del fn_omit_e2['E2']
        fn_bad_e2_gh = copy.deepcopy(gi0)
        fn_bad_e2_gh['E2']['CuI']['released_geometry_hash'] = 'wrong_hash'
        fn_tie_pos, fn_tie_neg = copy.deepcopy(gi0), copy.deepcopy(gi0)
        for _g_t, _dft_d in ((fn_tie_pos, 0.11), (fn_tie_neg, -0.11)):
            for _m_k, _dd in (('uma', 0.0), ('dft', _dft_d)):
                _zr4 = [r_ for r_ in _g_t['rel_energy_groups']['Zr'] if r_['state'] == '4b']
                _sh = -_dd - _zr4[0][_m_k]['value']
                for r_ in _zr4:
                    r_[_m_k] = ok(r_[_m_k]['value'] + _sh, 'eV/cell')
            _g_t['zr_8c_minus_4b'] = {'uma': ok(0.0, 'eV/cell'), 'dft': ok(_dft_d, 'eV/cell')}
        fn_e2_tie_pos, fn_e2_tie_neg = copy.deepcopy(gi0), copy.deepcopy(gi0)
        for _g_e, _e2d in ((fn_e2_tie_pos, 0.06), (fn_e2_tie_neg, -0.06)):
            _g_e['rel_energy_groups']['CuI'][2]['uma'] = ok(0.0, 'eV/cell')
            _g_e['rel_energy_groups']['CuI'][2]['dft'] = ok(-_e2d, 'eV/cell')
            _g_e['E2']['CuI'] = {'uma': ok(0.0, 'eV'), 'dft': ok(_e2d, 'eV')}
        chk(gate_g0(fn_stale_e2, DEC)['criteria']['4']['passed'] is None
            and gate_g0(fn_derived_e2, DEC)['criteria']['4']['passed'] is False
            and gate_g0(fn_omit_e2, DEC)['pass'] is True
            and gate_g0(fn_bad_e2_gh, DEC)['criteria']['4']['passed'] is None
            and gate_g0(fn_tie_pos, DEC)['criteria']['3']['passed'] is False
            and gate_g0(fn_tie_neg, DEC)['criteria']['3']['passed'] is False
            and gate_g0(fn_e2_tie_pos, DEC)['criteria']['4']['passed'] is False
            and gate_g0(fn_e2_tie_neg, DEC)['criteria']['4']['passed'] is False,
            'FN P0-2 + P2: G0④ Cu/I·Zr E2 C*−released 직접 산출(생략 통과 · stale 요약 거부 · 재계산 실패) + UMA 0 동률 ±DFT 대칭 불통과')

        # FN P0-3: dgap_record 도핑 출처(site·지문·원출력·G0 부모) 보존 + 무도핑 기준 분리 + G1 양쪽 실존·상이성 필수
        e4_one = e4_gap_record(fk_scf, fk_nscf36, sealed, site='8c', g0_parent='gh_8c')
        dg_one = dgap_record(e4_one, ok(0.7, 'eV', structure_fingerprint='c' * 64))
        dg_retag_4b = dict(copy.deepcopy(dg_one), site='4b')
        dg_drop_4b = ok(-0.2, 'eV', site='4b')
        dg_disjoint_8 = ok(-0.2, 'eV', site='8c', lineage_dir='/a/8c.save')
        dg_disjoint_4 = ok(0.2, 'eV', site='4b', structure_fingerprint='d' * 64)
        dg_good_8 = ok(-0.2, 'eV', site='8c', source_sha256='8' * 64, g0_parent='gh_8c')
        dg_good_4 = ok(0.2, 'eV', site='4b', source_sha256='4' * 64, g0_parent='gh_4b')
        dg_bad_parent = ok(0.2, 'eV', site='4b', source_sha256='4' * 64, g0_parent='gh_wrong_other')
        dg_nosite_8 = ok(-0.2, 'eV', source_sha256='8' * 64)
        dg_nosite_4 = ok(0.2, 'eV', source_sha256='4' * 64)
        chk(e4_one['status'] == 'ok' and e4_one.get('scf_sha256') and e4_one.get('nscf_sha256')
            and dg_one.get('structure_fingerprint') == e4_one['structure_fingerprint']
            and dg_one.get('lineage_dir') == e4_one['lineage_dir']
            and dg_one.get('scf_sha256') == e4_one['scf_sha256']
            and dg_one.get('nscf_sha256') == e4_one['nscf_sha256']
            and dg_one.get('site') == '8c' and dg_one.get('g0_parent') == 'gh_8c'
            and dg_one.get('undoped_reference', {}).get('structure_fingerprint') == 'c' * 64
            and raises(lambda: dgap_record(e4_one, ok(0.7, 'eV'), site='4b'), ValueError)
            and gate_g1(g0_near_gh, None, ok(-0.2, 'eV'), dgap_zr_8c=dg_one, dgap_zr_4b=copy.deepcopy(dg_one))['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.2, 'eV'), dgap_zr_8c=dg_one, dgap_zr_4b=dg_retag_4b)['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.2, 'eV'), dgap_zr_8c=dg_good_8, dgap_zr_4b=dg_drop_4b)['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.2, 'eV'), dgap_zr_8c=ok(-0.2, 'eV'), dgap_zr_4b=ok(-0.2, 'eV'))['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.2, 'eV'), dgap_zr_8c=dg_nosite_8, dgap_zr_4b=dg_nosite_4)['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.2, 'eV'), dgap_zr_8c=dg_disjoint_8, dgap_zr_4b=dg_disjoint_4)['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.2, 'eV'), dgap_zr_8c=dg_good_8, dgap_zr_4b=dg_bad_parent)['state'] == 'incomplete'
            and gate_g1(g0_near_gh, None, ok(-0.2, 'eV'), dgap_zr_8c=dg_good_8, dgap_zr_4b=dg_good_4)['state'] == 'user_decision',
            'FN P0-3: dgap_record 도핑 출처 보존 + 무도핑 분리 + G1 복제/재표지/출처누락/비공통키/부모불일치 전부 incomplete')

        # FN P0-4 + P1-2 + P2 QE: 미세 변위(0.00045 alat) 점군 2개 판정(24점 ok · 8점 failed) · 봉인 필수 · 공백 경로
        at_se, _ = O.build_atoms(O.Family(cell, '4a', 0), (), (), 1.0, 'Se')
        A_se = np.array(at_se.cell) / np.linalg.norm(at_se.cell[0])
        xyz_se = at_se.positions / np.linalg.norm(at_se.cell[0])
        xyz_se = xyz_se - xyz_se[0].copy()
        syms_se = at_se.get_chemical_symbols()
        i_li_diag = next(j_ for j_, (el_, v_) in enumerate(zip(syms_se, xyz_se)) if el_ == 'Li' and np.ptp(v_) < 1e-7)
        xyz_slight = xyz_se.copy()
        xyz_slight[i_li_diag, 2] += 0.00045
        tau_ideal = [[el_, round(float(v_[0]), 7), round(float(v_[1]), 7), round(float(v_[2]), 7)] for el_, v_ in zip(syms_se, xyz_se)]
        tau_slight = [[el_, round(float(v_[0]), 7), round(float(v_[1]), 7), round(float(v_[2]), 7)] for el_, v_ in zip(syms_se, xyz_slight)]
        pg_ideal = _crystal_point_group(np.round(A_se, 7), tau_ideal)
        pg_slight = _crystal_point_group(np.round(A_se, 7), tau_slight)

        def _redmesh_pg(pg_list):
            rs_, seen_ = [], set()
            ops_t = list(pg_list)
            for pt_ in itertools.product(range(4), repeat=3):
                if pt_ in seen_:
                    continue
                orb_ = {tuple((s_ * (R_ @ pt_)) % 4) for R_ in ops_t for s_ in (-1, 1)}
                seen_.update(orb_)
                rs_.append((tuple((x_ if 2 * x_ <= 4 else x_ - 4) / 4 for x_ in pt_), len(orb_)))
            return rs_

        def _se_pw(pts_xyz, scf_m, kmesh_, no_sym=False):
            t_ = _fk_pw(scf_m, pts_=_fk_mesh(3) if scf_m else kmesh_)
            t_ = t_.replace('number of atoms/cell = 2', 'number of atoms/cell = 81')
            # replace axes with A_se and site table with 81 Se-doped positions
            a_lines = ''.join(f'         a({j_}) = (' + ''.join(f'{x_:12.7f}' for x_ in row_) + ' )\n' for j_, row_ in enumerate(A_se, 1))
            head_ = t_.split('         a(1) =')[0] + a_lines + '\n     site n.     atom                  positions (alat units)\n'
            sites_ = ''.join(f'    {j_:6}        {el_:6} tau({j_:4d}) = (' + ''.join(f'{x_:12.7f}' for x_ in v_) + '  )\n'
                             for j_, (el_, v_) in enumerate(zip(syms_se, pts_xyz), 1))
            extra_ns = '     No symmetry found\n' if no_sym else ''
            # regenerate k-tables using A_se
            tail_k = t_.split('     number of k points=')[1]
            # compute cart coords for A_se
            k_used = _fk_mesh(3) if scf_m else kmesh_
            mult_k = sum(w_ for _, w_ in k_used)
            occ_k = '  Gaussian smearing, width (Ry)=  0.0050' if scf_m else ''
            kt_ = [f'     number of k points={len(k_used):6d}{occ_k}']
            for cr_ in (False, True):
                kt_.append(' ' * 23 + ('cryst. coord.' if cr_ else 'cart. coord. in units 2pi/alat'))
                for j_, (p_, w_) in enumerate(k_used, 1):
                    vc_ = p_ if cr_ else np.linalg.solve(A_se, p_)
                    kt_.append(f'        k({j_:5d}) = (' + ''.join(f'{x_:12.7f}' for x_ in vc_) + f'), wk ={2 * w_ / mult_k:12.7f}')
                kt_.append('')
            rest_ = '     End of self-consistent' + tail_k.split('     End of self-consistent')[1] if scf_m else (
                '     The potential is recalculated' + tail_k.split('     The potential is recalculated')[1])
            # fix band block k coords to match A_se cart coords
            pre_b = rest_.split('\n          k =')[0]
            post_b = '     the Fermi energy' + rest_.split('     the Fermi energy')[1] if scf_m else (
                '     highest occupied,' + rest_.split('     highest occupied,')[1])
            b_lines = []
            for p_, _ in k_used:
                kc_ = np.linalg.solve(A_se, p_)
                b_lines.extend(['', '          k =' + ''.join(f'{x_:7.4f}' for x_ in kc_) + ' (   100 PWs)   bands (ev):',
                                '', '   -8.0000  -5.0000  -3.0000   1.0000   1.5000   4.0000'])
            return head_ + sites_ + '\n' + extra_ns + '\n'.join(kt_) + '\n' + pre_b + '\n' + '\n'.join(b_lines) + '\n' + post_b

        m8_cub = _redmesh_pg(pg_ideal)
        m24_sli = _redmesh_pg(pg_slight)
        sc_ideal = _se_pw(xyz_se, True, None)
        sc_sli = _se_pw(xyz_slight, True, None)
        chk(len(pg_ideal) == 48 and len(pg_slight) == 2 and len(_crystal_point_group(A_se, [])) == 1
            and len(m8_cub) == 8 and len(m24_sli) == 24
            and e4_gap_record(sc_ideal, _se_pw(xyz_se, False, m8_cub), sealed)['status'] == 'ok'
            and e4_gap_record(sc_sli, _se_pw(xyz_slight, False, m24_sli), sealed)['status'] == 'ok'
            and e4_gap_record(sc_sli, _se_pw(xyz_slight, False, m8_cub), sealed)['status'] == 'failed'
            and e4_gap_record(sc_ideal, _se_pw(xyz_se, False, m8_cub, no_sym=True), sealed)['status'] == 'failed'
            and raises(lambda: e4_gap_record(fk_scf, _fk_pw(False, pts_=_fk_mesh(3)), None), ReadoutRefused)
            and raises(lambda: e4_gap_record(fk_scf, _fk_pw(False, pts_=_fk_mesh(3)), manifest_template()), ReadoutRefused)
            and e4_gap_record(_fk_pw(True, folder='/sample/shared path/a.save'), _fk_pw(False, folder='/sample/shared path/a.save'), sealed)['status'] == 'ok'
            and e4_gap_record(_fk_pw(True, folder='/sample/shared path/a.save'), _fk_pw(False, folder='/sample/shared path/b.save'), sealed)['status'] == 'failed',
            'FN P0-4/P1-2/P2 QE: 미세변위 2대칭(24점 ok·8점 failed) · No symmetry found 거부 · manifest=None/미봉인 거부 · 공백 save 경로 구분')

        # FN P1-1 + P2 매니페스트: 30칸 타입/의미 검증 · 템플릿 deepcopy · 봉인 후 manifest-check 변조 검출 · mp-fill selected⊆all
        def _bad_m(fn_mut):
            xm = copy.deepcopy(mm)
            fn_mut(xm)
            return xm

        m_a0 = _bad_m(lambda x: x['host']['uma'].__setitem__('a_conv_A', 0))
        m_a0_noprim = _bad_m(lambda x: x['host']['uma'].update({'prim_cell_A': None, 'a_conv_A': 0}))
        m_abig = _bad_m(lambda x: x['host']['uma'].__setitem__('a_conv_A', 1.2 * x['host']['uma']['a_conv_A']))
        m_prim_bad = _bad_m(lambda x: x['host']['uma'].__setitem__('prim_cell_A', [[0, 0, 0], [0, 0, 0], [0, 0, 0]]))
        m_sw_num = _bad_m(lambda x: x['software'].__setitem__('fairchem', 0))
        m_sha_sp = _bad_m(lambda x: x['software']['uma_checkpoint'].__setitem__('sha256', ' '))
        m_sha_16 = _bad_m(lambda x: x['software']['uma_checkpoint'].__setitem__('sha256', '1' * 16))
        m_pp_0 = _bad_m(lambda x: x['pseudopotentials']['files']['Li'].__setitem__('sha256', 0))
        m_pp_zrli = _bad_m(lambda x: x['pseudopotentials']['files']['Zr'].update({'file': PP_EXPECTED['Li'][0], 'sha256': PP_EXPECTED['Li'][1]}))
        m_pp_badfn = _bad_m(lambda x: x['pseudopotentials']['files']['Zr'].__setitem__('file', 'fe_pbe_v1.4.uspp.F.UPF'))
        m_pp_dupsha = _bad_m(lambda x: x['pseudopotentials']['files']['Cu'].__setitem__('sha256', x['pseudopotentials']['files']['Zr']['sha256']))
        _mp_hi_doc = [{'material_id': 'mp-1', 'formula_pretty': 'Li2S', 'energy_above_hull': 0.50, 'theoretical': True, 'deprecated': False}]
        _mp_ok_doc = [{'material_id': 'mp-1', 'formula_pretty': 'Li2S', 'energy_above_hull': 0.0, 'theoretical': False, 'deprecated': False}]
        m_mp_false = _bad_m(lambda x: x['mp_snapshot'].__setitem__('entries', False))
        m_mp_nosel = _bad_m(lambda x: x['mp_snapshot'].__setitem__('entries', {c_: {'all': ['mp-1'], 'selected': [], 'docs': copy.deepcopy(_mp_hi_doc)} for c_ in x['mp_snapshot']['chemsys']}))
        m_mp_sub = _bad_m(lambda x: x['mp_snapshot'].__setitem__('entries', {c_: {'all': ['mp-1'], 'selected': ['mp-2'], 'docs': copy.deepcopy(_mp_ok_doc)} for c_ in x['mp_snapshot']['chemsys']}))
        m_mp_extra = _bad_m(lambda x: x['mp_snapshot']['entries'].__setitem__('Xe-Li-S', {'all': ['mp-1'], 'selected': ['mp-1'], 'docs': copy.deepcopy(_mp_ok_doc)}))
        tpl_iso = manifest_template()
        tpl_iso['qe']['e4_nscf_k'] = [2, 2, 2]
        mf_tamp = os.path.join(td_cli, 'tampered_seal.json')
        m_tamp = copy.deepcopy(sealed)
        m_tamp['software']['qe'] = 'changed_after_seal'
        _dump(m_tamp, mf_tamp)
        rc_tamp_chk = _sp.run([sys.executable, os.path.abspath(__file__), 'manifest-check', '--manifest', mf_tamp],
                              capture_output=True, text=True).returncode
        rc_ok_chk = _sp.run([sys.executable, os.path.abspath(__file__), 'manifest-check', '--manifest', mf_ro],
                            capture_output=True, text=True).returncode
        mf_mpf = os.path.join(td_cli, 'mpf_m.json')
        sf_mpf = os.path.join(td_cli, 'mpf_shell.json')
        _dump(mm, mf_mpf)
        _mpf_before_bytes = open(mf_mpf, 'rb').read()
        _dump({'date': '2026-12-13', 'mp_database_version': 'fixture', 'window_eV_per_atom': 0.10, 'missing': [],
               'chemsys': {c_: {'docs': [{'material_id': 'mp-1'}], 'selected': [{'material_id': 'mp-2'}]}
                           for c_ in mm['mp_snapshot']['chemsys']}}, sf_mpf)
        rc_mpf = _sp.run([sys.executable, os.path.abspath(__file__), 'mp-fill', '--manifest', mf_mpf, '--shell-manifest', sf_mpf],
                         capture_output=True, text=True).returncode
        chk(all(raises(lambda bm=bm_: seal_manifest(bm), ReadoutRefused) for bm_ in (
                m_a0, m_abig, m_prim_bad, m_sw_num, m_sha_sp, m_sha_16, m_pp_0, m_pp_zrli, m_pp_badfn,
                m_pp_dupsha, m_mp_false, m_mp_nosel, m_mp_sub, m_mp_extra))
            and any('all 에 없는 ID' in msg_ for msg_ in manifest_missing(m_mp_sub))
            and QE['e4_nscf_k'] == [4, 4, 4] and tpl_iso['qe'] is not QE
            and raises(lambda: seal_manifest(_filled_fixture(tpl_iso)), ReadoutRefused)
            and any('a_conv_A' in msg_ and '양수' in msg_ for msg_ in manifest_missing(m_a0_noprim))
            and rc_tamp_chk == 2 and rc_ok_chk == 0 and rc_mpf == 2
            and open(mf_mpf, 'rb').read() == _mpf_before_bytes
            and raises(lambda: seal_manifest(_load(mf_mpf), shell_manifest=sf_mpf), ReadoutRefused),
            'FN P1-1/P2 매니페스트: 30칸 타입/양수격자/64-hex/PP지정·중복/MP selected⊆all 전부 거부 + deepcopy + 봉인후 manifest-check/mp-fill 거부')

        # ── FQ R5 회귀 검증 (P0-1 · P0-2 · P0-3 · P1 · P2) ─────────────────────────────────
        # FQ P0-1: MP 후보상 select_shell(docs, 0.10) 직접 재계산 검증 (창 안 누락 · 관측 최저 누락 · 제외상 추가 · 사후 변경 · docs 누락/중복/불일치)
        import dissolution_energy as _DE_fq
        _fq_snap = {'date': '2026-12-13', 'mp_database_version': 'mock', 'window_eV_per_atom': 0.10,
                    'missing': [], 'errors': {}, 'chemsys': {}}
        _fq_all_els = sorted({e_ for c_ in mm['mp_snapshot']['chemsys'] for e_ in c_.split('-')})
        for _cs in mm['mp_snapshot']['chemsys']:
            _docs = [{'material_id': f'mp-{i_}', 'formula_pretty': el_, 'energy_above_hull': 0.0,
                      'theoretical': True, 'deprecated': False}
                     for i_, el_ in enumerate(_fq_all_els, 1) if el_ in _cs.split('-')]
            _docs.append({'material_id': 'mp-201', 'formula_pretty': 'Li2S', 'energy_above_hull': 0.0,
                          'theoretical': True, 'deprecated': False})
            if _cs == 'Li-S-Zr':
                _docs += [
                    {'material_id': 'mp-202', 'formula_pretty': 'ZrS2', 'energy_above_hull': 0.01, 'theoretical': True, 'deprecated': False},
                    {'material_id': 'mp-203', 'formula_pretty': 'ZrS2', 'energy_above_hull': 0.17, 'theoretical': False, 'deprecated': False},
                    {'material_id': 'mp-204', 'formula_pretty': 'ZrS2', 'energy_above_hull': 0.20, 'theoretical': True, 'deprecated': False},
                ]
            _fq_snap['chemsys'][_cs] = {'subsystems': _DE_fq.chemsys_subsystems(_cs.split('-')), 'n_docs': len(_docs), 'docs': _docs, 'selected': _DE_fq.select_shell(_docs, 0.10)}
        _fq_mf = os.path.join(td_cli, 'fq_mp_m.json')
        _fq_raw = os.path.join(td_cli, 'fq_mp_raw.json')
        _dump(mm, _fq_mf)
        _dump(_fq_snap, _fq_raw)
        _rc_mp_ok = _sp.run([sys.executable, os.path.abspath(__file__), 'mp-fill', '--manifest', _fq_mf, '--shell-manifest', _fq_raw],
                            capture_output=True, text=True).returncode
        _m_mp_filled = _load(_fq_mf)
        _m_mp_unit = copy.deepcopy(_m_mp_filled)
        _m_mp_unit['mp_snapshot'].pop('source_binding_sha256', None)
        _m_mp_omit_win = copy.deepcopy(_m_mp_unit)
        _m_mp_omit_win['mp_snapshot']['entries']['Li-S-Zr']['selected'].remove('mp-202')
        _m_mp_omit_obs = copy.deepcopy(_m_mp_unit)
        _m_mp_omit_obs['mp_snapshot']['entries']['Li-S-Zr']['selected'].remove('mp-203')
        _m_mp_add_exc = copy.deepcopy(_m_mp_unit)
        _m_mp_add_exc['mp_snapshot']['entries']['Li-S-Zr']['selected'].append('mp-204')
        _m_mp_nodocs = copy.deepcopy(_m_mp_unit)
        del _m_mp_nodocs['mp_snapshot']['entries']['Li-S-Zr']['docs']
        _m_mp_dupsel = copy.deepcopy(_m_mp_unit)
        _m_mp_dupsel['mp_snapshot']['entries']['Li-S-Zr']['selected'].append('mp-202')
        _m_mp_docmis = copy.deepcopy(_m_mp_unit)
        _m_mp_docmis['mp_snapshot']['entries']['Li-S-Zr']['all'].append('mp-998')
        _fq_raw_alt = os.path.join(td_cli, 'fq_mp_raw_alt.json')
        _snap_alt = copy.deepcopy(_fq_snap)
        _snap_alt['mp_database_version'] = 'mock-other'
        _dump(_snap_alt, _fq_raw_alt)
        chk(_rc_mp_ok == 0 and bool(verify_sealed(seal_manifest(_m_mp_filled, shell_manifest=_fq_raw), shell_manifest=_fq_raw))
            and all(raises(lambda bm=bm_: seal_manifest(bm), ReadoutRefused) for bm_ in (
                _m_mp_omit_win, _m_mp_omit_obs, _m_mp_add_exc, _m_mp_nodocs, _m_mp_dupsel, _m_mp_docmis))
            and raises(lambda: seal_manifest(_m_mp_filled, shell_manifest=_fq_raw_alt), ReadoutRefused),
            'FQ P0-1: MP select_shell(docs, 0.10) 재계산 일치 통과 · 창안/관측최저 누락·제외상 추가·docs 누락/불일치·중복 ID·원본 SHA 불일치 전부 거부')

        # FQ P1 + P2 (GBRV 6종 · PP 실파일 해시 · B0 역순 정렬 · JSON 중복 키 거부)
        _fq_pp_dir = os.path.join(td_cli, 'fq_pp')
        os.makedirs(_fq_pp_dir, exist_ok=True)
        _m_pp_gbrv_ok = copy.deepcopy(mm)
        for _el, _inf in _m_pp_gbrv_ok['pseudopotentials']['files'].items():
            _p_path = os.path.join(_fq_pp_dir, _inf['file'])
            with open(_p_path, 'w', encoding='ascii') as _fh:
                _fh.write(f'<PP_HEADER element="{_el}" z_valence="2.0" />\n{_el}\n')
            if _el not in PP_EXPECTED:
                _inf['sha256'] = _sha256_file(_p_path)
            else:
                _inf['expected_sha256'] = _inf['expected_sha256']  # Li/S keep pinned hash; test Zr dir hash below
        _m_pp_non_gbrv = copy.deepcopy(mm)
        _m_pp_non_gbrv['pseudopotentials']['files']['Zr']['file'] = 'Zr.pbe-spn-kjpaw.UPF'
        _m_pp_dir_bad = copy.deepcopy(_m_pp_gbrv_ok)
        _m_pp_dir_bad['pseudopotentials']['files']['Zr']['sha256'] = '1' * 64
        _fq_b0_m = os.path.join(td_cli, 'fq_b0_m.json')
        _fq_b0_ev = os.path.join(td_cli, 'fq_b0_ev.json')
        _dump(mm, _fq_b0_m)
        _dump({'volumes_A3': mm['uma_li2s_B0']['volumes_A3'][::-1],
               'energies_eV': mm['uma_li2s_B0']['energies_eV'][::-1]}, _fq_b0_ev)
        _rc_b0_rev = _sp.run([sys.executable, os.path.abspath(__file__), 'b0-fit', '--manifest', _fq_b0_m, '--ev', _fq_b0_ev],
                             capture_output=True, text=True).returncode
        _m_b0_rev = _load(_fq_b0_m)
        _v_h_fq = host_prim_volume(mm['host']['uma']['prim_cell_A'])
        _true_fr_rev = [round(v_ / _v_h_fq, 6) for v_ in _m_b0_rev['uma_li2s_B0']['volumes_A3']]
        _m_b0_misorder = copy.deepcopy(mm)
        _m_b0_misorder['uma_li2s_B0']['volumes_A3'] = list(reversed(_m_b0_misorder['uma_li2s_B0']['volumes_A3']))
        _m_b0_misorder['uma_li2s_B0']['energies_eV'] = list(reversed(_m_b0_misorder['uma_li2s_B0']['energies_eV']))
        _fq_dup_mf = os.path.join(td_cli, 'fq_dup_key.json')
        _dump(sealed, _fq_dup_mf)
        _raw_dup = open(_fq_dup_mf, encoding='utf-8').read()
        _b_dup, _s_dup, _a_dup = _raw_dup.rpartition('"a_conv_A": ')
        with open(_fq_dup_mf, 'w', encoding='utf-8') as _fh:
            _fh.write(_b_dup + '"a_conv_A": 0, "a_conv_A": ' + _a_dup)
        _rc_dup_chk = _sp.run([sys.executable, os.path.abspath(__file__), 'manifest-check', '--manifest', _fq_dup_mf],
                              capture_output=True, text=True).returncode
        chk(raises(lambda: seal_manifest(_m_pp_non_gbrv), ReadoutRefused)
            and any('실파일 해시' in x_ for x_ in manifest_missing(_m_pp_dir_bad, pseudo_dir=_fq_pp_dir))
            and not any('Zr' in x_ and '실파일 해시' in x_ for x_ in manifest_missing(_m_pp_gbrv_ok, pseudo_dir=_fq_pp_dir))
            and _rc_b0_rev == 0 and _m_b0_rev['uma_li2s_B0']['volume_fractions'] == _true_fr_rev
            and bool(verify_sealed(seal_manifest(_m_b0_rev)))
            and raises(lambda: seal_manifest(_m_b0_misorder), ReadoutRefused)
            and raises(lambda: _load(_fq_dup_mf), ValueError) and _rc_dup_chk == 2,
            'FQ P1/P2: 6종 GBRV PP(Zr.pbe-spn-kjpaw 거부)·디렉터리 해시 대조 · 역순 B0 3열 동시 정렬 · JSON 중복 키 거부')

        # FQ P0-2: G0 실제 점유 궤도 · 고정 도펀트 · far_site 허용 이동 · E4↔C* 궤도 · DFT 최저 상태↔Zr NEB · site_check 연결
        _fq_sec_copy = copy.deepcopy(gi0)
        _r_cui_cs = next(r_ for r_ in _fq_sec_copy['forces'] if r_['role'] == 'CuI_cstar')
        _r_cui_sec = next(r_ for r_ in _fq_sec_copy['forces'] if r_['role'] == 'CuI_second')
        _r_cui_sec.update({k_: copy.deepcopy(v_) for k_, v_ in _r_cui_cs.items() if k_ not in ('role', 'label', 'geometry_hash')})
        _fq_rel_move_i = copy.deepcopy(gi0)
        _fam_cui_fq = O.Family(cell, '8c', 1, anion=True)
        _far_cui_fq = O.far_site(_fam_cui_fq, (13,), (1,), 1)['site']
        _at_rel_i, _sm_rel_i = O.build_atoms(_fam_cui_fq, (0,), (_far_cui_fq,), a, 'Cu', anion='I')
        _r_cui_rel_i = next(r_ for r_ in _fq_rel_move_i['forces'] if r_['role'] == 'CuI_released')
        _r_cui_rel_i.update(smap=_sm_rel_i, dopant_sites=[('8c', 0), ('4a', 0)], vacancy_sites=[('8c', _far_cui_fq)],
                            local_idx=local_atoms(cell, _sm_rel_i, [('8c', 0), ('4a', 0)], [('8c', _far_cui_fq)], 'union'),
                            symbols=_at_rel_i.get_chemical_symbols(), symbols_uma=_at_rel_i.get_chemical_symbols(),
                            symbols_dft=_at_rel_i.get_chemical_symbols(), positions=_at_rel_i.positions.copy(),
                            positions_uma=_at_rel_i.positions.copy(), positions_dft=_at_rel_i.positions.copy())
        _fq_rel_bad_v = copy.deepcopy(gi0)
        _at_rel_v, _sm_rel_v = O.build_atoms(_fam_cui_fq, (13,), (4,), a, 'Cu', anion='I')
        _r_cui_rel_v = next(r_ for r_ in _fq_rel_bad_v['forces'] if r_['role'] == 'CuI_released')
        _r_cui_rel_v.update(smap=_sm_rel_v, dopant_sites=[('8c', 0), ('4a', 13)], vacancy_sites=[('8c', 4)],
                            local_idx=local_atoms(cell, _sm_rel_v, [('8c', 0), ('4a', 13)], [('8c', 4)], 'union'),
                            symbols=_at_rel_v.get_chemical_symbols(), symbols_uma=_at_rel_v.get_chemical_symbols(),
                            symbols_dft=_at_rel_v.get_chemical_symbols(), positions=_at_rel_v.positions.copy(),
                            positions_uma=_at_rel_v.positions.copy(), positions_dft=_at_rel_v.positions.copy())
        _fq_e4_wrong_orb = copy.deepcopy(gi0)
        _r_e4_c = next(r_ for r_ in _fq_e4_wrong_orb['forces'] if r_['role'] == 'E4_CuI')
        _r_sec_c = next(r_ for r_ in _fq_e4_wrong_orb['forces'] if r_['role'] == 'CuI_second')
        _r_e4_c.update({k_: copy.deepcopy(v_) for k_, v_ in _r_sec_c.items() if k_ not in ('set', 'role', 'label', 'geometry_hash')})
        _fq_low4b_8cneb = copy.deepcopy(gi0)
        for _mk in ('uma', 'dft'):
            _z4r = [r_ for r_ in _fq_low4b_8cneb['rel_energy_groups']['Zr'] if r_['state'] == '4b']
            _sh4 = -0.15 - _z4r[0][_mk]['value']
            for _rz in _z4r:
                _rz[_mk] = ok(_rz[_mk]['value'] + _sh4, 'eV/cell')
            _fq_low4b_8cneb['zr_8c_minus_4b'][_mk] = ok(0.15, 'eV/cell')
        _fq_low4b_8cneb['E3_escape']['Zr']['site'] = '4b'
        _fq_low4b_8cneb_nosite = copy.deepcopy(_fq_low4b_8cneb)
        _fq_low4b_8cneb_nosite['E3_escape']['Zr'].pop('site', None)
        _fq_low4b_4bneb = copy.deepcopy(_fq_low4b_8cneb)
        _fam4_fq = O.Family(cell, '4b', 4)
        _hops4_fq = O.escape_hops(_fam4_fq, (), (0, 1, 3, 4))
        for _rn, _vs4 in (('NEB_Zr_initial', (0, 1, 3, 4)), ('NEB_Zr_final', tuple(_hops4_fq[0]['final']['V']))):
            _at4n, _sm4n = O.build_atoms(_fam4_fq, (), _vs4, a, 'Zr')
            _rn_row = next(r_ for r_ in _fq_low4b_4bneb['forces'] if r_['role'] == _rn)
            _dop4n, _vac4n = [('4b', 0)], [('8c', i_) for i_ in _vs4]
            _rn_row.update(smap=_sm4n, dopant_sites=_dop4n, vacancy_sites=_vac4n,
                           local_idx=local_atoms(cell, _sm4n, _dop4n, _vac4n, 'union'),
                           symbols=_at4n.get_chemical_symbols(), symbols_uma=_at4n.get_chemical_symbols(),
                           symbols_dft=_at4n.get_chemical_symbols(), positions=_at4n.positions.copy(),
                           positions_uma=_at4n.positions.copy(), positions_dft=_at4n.positions.copy())
        _fq_low4b_4bneb['E3_escape']['Zr'].update({
            'site': '4b', 'cstar_geometry_hash': 'gh_fwd_Zr4b_cstar',
            'uma_escape_hops': [
                {'from': h_['from'], 'to': h_['to'], 'uma': ok(0.50 + 0.05 * i_, 'eV'),
                 **({'initial_geometry_hash': 'gh_rev_NEB_Zr_initial', 'final_geometry_hash': 'gh_rev_NEB_Zr_final'} if i_ == 0 else {})}
                for i_, h_ in enumerate(_hops4_fq)
            ],
        })
        _fq_neb_cui_bad_init = copy.deepcopy(gi0)
        _hops_c4 = O.escape_hops(_fam_cui_fq, (13,), (4,), cu_i_escape='union')
        for _rn_c, _vc_c in (('NEB_CuI_initial', (4,)), ('NEB_CuI_final', tuple(_hops_c4[0]['final']['V']))):
            _at_c4, _sm_c4 = O.build_atoms(_fam_cui_fq, (13,), _vc_c, a, 'Cu', anion='I')
            _rw_c4 = next(r_ for r_ in _fq_neb_cui_bad_init['forces'] if r_['role'] == _rn_c)
            _rw_c4.update(smap=_sm_c4, dopant_sites=[('8c', 0), ('4a', 13)], vacancy_sites=[('8c', _vc_c[0])],
                          local_idx=local_atoms(cell, _sm_c4, [('8c', 0), ('4a', 13)], [('8c', _vc_c[0])], 'union'),
                          symbols=_at_c4.get_chemical_symbols(), symbols_uma=_at_c4.get_chemical_symbols(),
                          symbols_dft=_at_c4.get_chemical_symbols(), positions=_at_c4.positions.copy(),
                          positions_uma=_at_c4.positions.copy(), positions_dft=_at_c4.positions.copy())

        def _disp_cu(role_k, d_A):
            _g_d = copy.deepcopy(gi0)
            _rr = next(r_ for r_ in _g_d['forces'] if r_['role'] == role_k)
            _j_cu = _rr['symbols'].index('Cu')
            for _pk in ('positions', 'positions_uma', 'positions_dft'):
                _rr[_pk] = _rr[_pk].copy()
                _rr[_pk][_j_cu, 0] += d_A
            _rr['a_conv_A'] = a
            return _g_d

        _g_d099 = gate_g0(_disp_cu('CuI_cstar', 0.99), DEC)
        _g_d110 = gate_g0(_disp_cu('CuI_cstar', 1.10), DEC)
        _g_d125 = gate_g0(_disp_cu('CuI_cstar', 1.25), DEC)
        _g_e4_110 = gate_g0(_disp_cu('E4_CuI', 1.10), DEC)
        _g_neb_110 = gate_g0(_disp_cu('NEB_CuI_initial', 1.10), DEC)
        _g_rel_i_res = gate_g0(_fq_rel_move_i, DEC)
        chk(gate_g0(_fq_sec_copy, DEC)['criteria']['2']['passed'] is None
            and _g_rel_i_res['criteria']['2']['passed'] is None and _g_rel_i_res['criteria']['4']['passed'] is None
            and '고정 도펀트' in _g_rel_i_res['criteria']['2'].get('why', '')
            and gate_g0(_fq_rel_bad_v, DEC)['criteria']['2']['passed'] is None
            and gate_g0(_fq_rel_bad_v, DEC)['criteria']['4']['passed'] is None
            and gate_g0(_fq_e4_wrong_orb, DEC)['criteria']['2']['passed'] is None
            and gate_g0(_fq_low4b_8cneb, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fq_low4b_8cneb_nosite, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fq_low4b_4bneb, DEC)['pass'] is True
            and gate_g0(_fq_neb_cui_bad_init, DEC)['criteria']['6']['passed'] is None
            and _g_d099['pass'] is True and _g_d099['criteria']['2']['passed'] is True and _g_d099['criteria']['4']['passed'] is True
            and _g_d110['pass'] is False and _g_d110['criteria']['2']['passed'] is None and _g_d110['criteria']['4']['passed'] is None
            and _g_d125['pass'] is False and _g_d125['criteria']['2']['passed'] is None and _g_d125['criteria']['4']['passed'] is None
            and _g_e4_110['criteria']['2']['passed'] is None
            and _g_neb_110['criteria']['6']['passed'] is None,
            'FQ P0-2: C*↔second 궤도 구별 · released 고정 도펀트/far_site · E4↔C* 궤도 · DFT 최저 4b↔NEB 일치 · site_check(0.99 통과·1.10/1.25 거부)')

        # FQ P0-3 + P2 상대 경로: 생산 E4 출처 · 순열 불변 지문 · 봉인 SHA · 무결성 해시 · 공통 호스트 · CuI↔Zr · 비대칭 g0_parent · 상대 lineage_dir
        _g0_near_res = gate_g0(gi_near, DEC)
        _fq_h = e4_gap_record(_e4_role_pw(gi_near, 'undoped', '/work/host.save', True),
                              _e4_role_pw(gi_near, 'undoped', '/work/host.save', False), sealed)
        _fq_cu = e4_gap_record(_e4_role_pw(gi_near, 'E4_CuI', '/work/cui.save', True),
                               _e4_role_pw(gi_near, 'E4_CuI', '/work/cui.save', False), sealed)
        _fq_z8 = e4_gap_record(_e4_role_pw(gi_near, 'E4_Zr8c', '/work/z8.save', True),
                               _e4_role_pw(gi_near, 'E4_Zr8c', '/work/z8.save', False), sealed, site='8c', g0_parent='gh_fwd_Zr8c_cstar')
        _fq_z4 = e4_gap_record(_e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4.save', True, widen=True),
                               _e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4.save', False, widen=True), sealed, site='4b', g0_parent='gh_fwd_Zr4b_cstar')
        _fq_z8_swap = e4_gap_record(_e4_role_pw(gi_near, 'E4_Zr8c', '/work/z4sw.save', True, swap_li=True),
                                    _e4_role_pw(gi_near, 'E4_Zr8c', '/work/z4sw.save', False, swap_li=True), sealed, site='4b', g0_parent='gh_fwd_Zr4b_cstar')
        _fq_z4_3cube = gap_record(_e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4_3.save', True, n_k=3),
                                  _e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4_3.save', False, n_k=3))
        _fq_z4_3cube.update(site='4b', g0_parent='gh_fwd_Zr4b_cstar')
        _dg_cu, _dg_z8, _dg_z4 = dgap_record(_fq_cu, _fq_h), dgap_record(_fq_z8, _fq_h), dgap_record(_fq_z4, _fq_h)
        _dg_z4_3cube = dgap_record(_fq_z4_3cube, _fq_h)
        _dg_z4_3cube_forged = copy.deepcopy(_dg_z4_3cube)
        _dg_z4_3cube_forged['dgap_provenance_sha256'] = _dgap_provenance_digest(_dg_z4_3cube_forged, _dg_z4_3cube_forged.get('undoped_reference'))
        _dg_z4_nopar = _e4_dgap_pack(gi_near, widen_4b=True, with_parents=False)
        _dg_z4_drop_par = copy.deepcopy(_dg_z4)
        _dg_z4_drop_par.pop('g0_parent', None)
        _dg_z4_tamp_e4 = copy.deepcopy(_dg_z4)
        _old_scf = _dg_z4_tamp_e4.get('scf_sha256') or ('0' * 64)
        _dg_z4_tamp_e4['scf_sha256'] = ('0' if _old_scf[0] != '0' else '1') + _old_scf[1:]
        _dg_z4_tamp_dg = copy.deepcopy(_dg_z4)
        _old_dgp = _dg_z4_tamp_dg.get('dgap_provenance_sha256') or ('0' * 64)
        _dg_z4_tamp_dg['dgap_provenance_sha256'] = ('0' if _old_dgp[0] != '0' else '1') + _old_dgp[1:]
        _mm2 = copy.deepcopy(mm)
        _mm2['software']['qe'] = '7.4.1-alt'
        _sealed2 = seal_manifest(_mm2)
        _fq_h_m2 = e4_gap_record(_e4_role_pw(gi_near, 'undoped', '/work/host.save', True),
                                 _e4_role_pw(gi_near, 'undoped', '/work/host.save', False), _sealed2)
        _fq_cu_m2 = e4_gap_record(_e4_role_pw(gi_near, 'E4_CuI', '/work/cui.save', True),
                                  _e4_role_pw(gi_near, 'E4_CuI', '/work/cui.save', False), _sealed2)
        _fq_z8_m2 = e4_gap_record(_e4_role_pw(gi_near, 'E4_Zr8c', '/work/z8.save', True),
                                  _e4_role_pw(gi_near, 'E4_Zr8c', '/work/z8.save', False), _sealed2, site='8c', g0_parent='gh_fwd_Zr8c_cstar')
        _fq_z4_m2 = e4_gap_record(_e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4m2.save', True, widen=True),
                                  _e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4m2.save', False, widen=True), _sealed2, site='4b', g0_parent='gh_fwd_Zr4b_cstar')
        _fq_z4_wrong_struct = e4_gap_record(_e4_role_pw(gi_near, 'Zr4b_second', '/work/z4sec.save', True, widen=True),
                                            _e4_role_pw(gi_near, 'Zr4b_second', '/work/z4sec.save', False, widen=True), sealed, site='4b', g0_parent='gh_fwd_Zr4b_cstar')
        # CLI readout 거부: 일반 ok 요약(생산 E4 출처 없음)
        _rc_bare, _out_bare = _cli_ro({'manifest_sha256': sha, 'g0': _cli_uma_fwd(gi0),
                                       'g1': {'dgap_zr': ok(0.0, 'eV', site='8c'), 'dgap_cui': ok(0.0, 'eV')}}, 'fq_bare')
        # 직교 단위 음성: 자기 차감 · CuI↔Zr 원출력 공유 · 다른 무도핑 호스트 · 비대칭 g0_parent · 상대/절대 lineage_dir
        _u_self = gate_g1(g0_far8c, ok(0.0, 'eV', site='8c', scf_sha256='x' * 64, undoped_reference={'scf_sha256': 'x' * 64}), ok(-0.2, 'eV'))
        _u_cu_zr = gate_g1(g0_far8c, ok(-0.2, 'eV', site='8c', nscf_sha256='c' * 64), ok(-0.2, 'eV', nscf_sha256='c' * 64))
        _u_diff_h = gate_g1(g0_far8c,
                            ok(-0.2, 'eV', site='8c', scf_sha256='8' * 64, undoped_reference={'scf_sha256': '1' * 64}),
                            ok(-0.2, 'eV', scf_sha256='c' * 64, undoped_reference={'scf_sha256': '2' * 64}))
        _u_asym_p = gate_g1(g0_near_gh, None, ok(-0.2, 'eV'),
                            dgap_zr_8c=ok(-0.2, 'eV', site='8c', source_sha256='8' * 64, g0_parent='gh_8c'),
                            dgap_zr_4b=ok(0.2, 'eV', site='4b', source_sha256='4' * 64))
        _u_rel_dir = gate_g1(_g0_near_res, None, ok(-0.2, 'eV'),
                             dgap_zr_8c=ok(-0.2, 'eV', site='8c', source_sha256='8' * 64, structure_fingerprint='8' * 64,
                                           g0_parent='gh_fwd_Zr8c_cstar', lineage_dir='scratch/common.save'),
                             dgap_zr_4b=ok(-0.2, 'eV', site='4b', source_sha256='4' * 64, structure_fingerprint='4' * 64,
                                           g0_parent='gh_fwd_Zr4b_cstar', lineage_dir='scratch/common.save'))
        _u_abs_dir = gate_g1(_g0_near_res, None, ok(-0.2, 'eV'),
                             dgap_zr_8c=ok(-0.2, 'eV', site='8c', source_sha256='8' * 64, structure_fingerprint='8' * 64,
                                           g0_parent='gh_fwd_Zr8c_cstar', lineage_dir='/trial/common.save'),
                             dgap_zr_4b=ok(-0.2, 'eV', site='4b', source_sha256='4' * 64, structure_fingerprint='4' * 64,
                                           g0_parent='gh_fwd_Zr4b_cstar', lineage_dir='/trial/common.save'))
        chk(_fq_z8['structure_fingerprint'] == _fq_z8_swap['structure_fingerprint']
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4, manifest_sha256=sha)['state'] == 'user_decision'
            and gate_g1(_g0_near_res, None, _dg_z4_nopar['dgap_cui'], dgap_zr_8c=_dg_z4_nopar['dgap_zr_8c'],
                        dgap_zr_4b=_dg_z4_nopar['dgap_zr_4b'], manifest_sha256=sha)['state'] == 'user_decision'
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=dgap_record(_fq_z8_swap, _fq_h), manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4_3cube, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4_3cube_forged, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=dgap_record(_fq_z4, _fq_z4), manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4_drop_par, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4_tamp_e4, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4_tamp_dg, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, dgap_record(_fq_cu_m2, _fq_h_m2), dgap_zr_8c=dgap_record(_fq_z8_m2, _fq_h_m2),
                        dgap_zr_4b=dgap_record(_fq_z4_m2, _fq_h_m2), manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=dgap_record(_fq_z4_wrong_struct, _fq_h), manifest_sha256=sha)['state'] == 'incomplete'
            and _rc_bare == 0 and _out_bare.get('G1', {}).get('state') == 'incomplete'
            and _u_self['state'] == 'incomplete' and _u_cu_zr['state'] == 'incomplete'
            and _u_diff_h['state'] == 'incomplete' and _u_asym_p['state'] == 'incomplete'
            and _u_rel_dir['state'] == 'pass' and _u_abs_dir['state'] == 'incomplete',
            'FQ P0-3/P2: 생산 E4 출처·봉인 SHA·순열불변 지문·무결성 해시·자기차감/타호스트/CuI재사용/일반gap_record/비대칭부모 차단 + 상대 lineage_dir 오탐 해소')

        # FT P0-1 + P1-1: MP 원본(null/부분계누락/타계문서복사/n_docs/docs값변조/날짜판불일치/source_binding/--official) & PP 순수파일명/실경로 SHA
        _ft_raw_ok = os.path.join(td_cli, 'ft_mp_ok.json')
        _ft_mf_ok = os.path.join(td_cli, 'ft_mf_ok.json')
        _ft_patch = os.path.join(td_cli, 'ft_patch.json')
        _dump(_fq_snap, _ft_raw_ok)
        _dump(mm, _ft_mf_ok)
        _rc_ft_fill = _sp.run([sys.executable, os.path.abspath(__file__), 'mp-fill', '--manifest', _ft_mf_ok, '--shell-manifest', _ft_raw_ok],
                              capture_output=True, text=True).returncode
        _dump({'mp_snapshot.id_migration_note': 'checked-ft'}, _ft_patch)
        _rc_ft_note = _sp.run([sys.executable, os.path.abspath(__file__), 'manifest-set', '--manifest', _ft_mf_ok, '--json', _ft_patch],
                              capture_output=True, text=True).returncode
        _m_ft_ok = _load(_ft_mf_ok)
        _m_ft_stale_ent = copy.deepcopy(_m_ft_ok)
        _d202_s = next(d_ for d_ in _m_ft_stale_ent['mp_snapshot']['entries']['Li-S-Zr']['docs'] if d_['material_id'] == 'mp-202')
        _d202_s['energy_above_hull'] = 0.19
        _m_ft_stale_ent['mp_snapshot']['entries']['Li-S-Zr']['selected'] = [
            d_['material_id'] for d_ in _DE_fq.select_shell(_m_ft_stale_ent['mp_snapshot']['entries']['Li-S-Zr']['docs'], 0.10)]
        _m_ft_chg_docs = copy.deepcopy(_m_ft_ok)
        next(d_ for d_ in _m_ft_chg_docs['mp_snapshot']['entries']['Li-S-Zr']['docs'] if d_['material_id'] == 'mp-202')['energy_above_hull'] = 0.02
        _m_ft_chg_docs_nobind = copy.deepcopy(_m_ft_chg_docs)
        _m_ft_chg_docs_nobind['mp_snapshot'].pop('source_binding_sha256', None)
        _m_ft_stale_dv = copy.deepcopy(_m_ft_ok)
        _m_ft_stale_dv['mp_snapshot']['query_date'] = '2026-01-01'
        _m_ft_stale_dv['mp_snapshot']['db_version'] = 'mock-B'
        _m_ft_stale_date_only = copy.deepcopy(_m_ft_ok)
        _m_ft_stale_date_only['mp_snapshot']['query_date'] = '2026-01-01'
        _m_ft_stale_date_only['mp_snapshot'].pop('source_binding_sha256', None)
        _m_ft_stale_dbv_only = copy.deepcopy(_m_ft_ok)
        _m_ft_stale_dbv_only['mp_snapshot']['db_version'] = 'mock-B'
        _m_ft_stale_dbv_only['mp_snapshot'].pop('source_binding_sha256', None)
        _ft_raw_null = os.path.join(td_cli, 'ft_raw_null.json')
        open(_ft_raw_null, 'w', encoding='utf-8').write('null')
        _ft_raw_submiss = os.path.join(td_cli, 'ft_raw_submiss.json')
        _snap_sm = copy.deepcopy(_fq_snap)
        _snap_sm['chemsys']['Li-S-Zr']['subsystems'].remove('S-Zr')
        _snap_sm['chemsys']['Li-S-Zr']['docs'] = [d_ for d_ in _snap_sm['chemsys']['Li-S-Zr']['docs'] if d_['formula_pretty'] != 'ZrS2']
        _snap_sm['chemsys']['Li-S-Zr']['n_docs'] = len(_snap_sm['chemsys']['Li-S-Zr']['docs'])
        _snap_sm['chemsys']['Li-S-Zr']['selected'] = _DE_fq.select_shell(_snap_sm['chemsys']['Li-S-Zr']['docs'], 0.10)
        _dump(_snap_sm, _ft_raw_submiss)
        def _inject_snap_m(snap_obj, raw_path):
            _xm = copy.deepcopy(mm)
            _ent = {
                cs_: {'all': [d_['material_id'] for d_ in v_['docs']],
                      'selected': [d_['material_id'] for d_ in v_['selected']],
                      'docs': [_mp_doc_record(d_) for d_ in v_['docs']],
                      **({'subsystems': list(v_['subsystems'])} if isinstance(v_.get('subsystems'), list) else {}),
                      **({'n_docs': v_['n_docs']} if 'n_docs' in v_ else {})}
                for cs_, v_ in snap_obj['chemsys'].items()
            }
            _rsha = _sha256_file(raw_path)
            _xm['mp_snapshot'].update({'query_date': snap_obj.get('date'), 'db_version': snap_obj.get('mp_database_version'),
                                       'entries': _ent, 'manifest_shell_sha256': _rsha,
                                       'source_binding_sha256': _mp_snapshot_binding_digest(
                                           snap_obj.get('date'), snap_obj.get('mp_database_version'), _rsha, _ent)})
            return _xm
        _ft_mf_sm = os.path.join(td_cli, 'ft_mf_sm.json')
        _dump(mm, _ft_mf_sm)
        _ft_sm_before = open(_ft_mf_sm, 'rb').read()
        _rc_sm = _sp.run([sys.executable, os.path.abspath(__file__), 'mp-fill', '--manifest', _ft_mf_sm, '--shell-manifest', _ft_raw_submiss],
                         capture_output=True, text=True).returncode
        _m_ft_sm_dir = _inject_snap_m(_snap_sm, _ft_raw_submiss)
        _ft_raw_wrongchem = os.path.join(td_cli, 'ft_raw_wrongchem.json')
        _snap_wc = copy.deepcopy(_fq_snap)
        _snap_wc['chemsys']['Li-S-Zr']['docs'] = copy.deepcopy(_snap_wc['chemsys']['Cu-Li-S']['docs'])
        _snap_wc['chemsys']['Li-S-Zr']['n_docs'] = len(_snap_wc['chemsys']['Li-S-Zr']['docs'])
        _snap_wc['chemsys']['Li-S-Zr']['selected'] = _DE_fq.select_shell(_snap_wc['chemsys']['Li-S-Zr']['docs'], 0.10)
        _dump(_snap_wc, _ft_raw_wrongchem)
        _ft_mf_wc = os.path.join(td_cli, 'ft_mf_wc.json')
        _dump(mm, _ft_mf_wc)
        _ft_wc_before = open(_ft_mf_wc, 'rb').read()
        _rc_wc = _sp.run([sys.executable, os.path.abspath(__file__), 'mp-fill', '--manifest', _ft_mf_wc, '--shell-manifest', _ft_raw_wrongchem],
                         capture_output=True, text=True).returncode
        _m_ft_wc_dir = _inject_snap_m(_snap_wc, _ft_raw_wrongchem)
        _m_ft_foreign = copy.deepcopy(_m_ft_ok)
        _m_ft_foreign['mp_snapshot'].pop('source_binding_sha256', None)
        _m_ft_foreign['mp_snapshot']['entries']['Li-S-Zr']['docs'].append(
            {'material_id': 'mp-999', 'formula_pretty': 'FeS2', 'energy_above_hull': 0.0, 'theoretical': True, 'deprecated': False})
        _m_ft_foreign['mp_snapshot']['entries']['Li-S-Zr']['all'].append('mp-999')
        _m_ft_foreign['mp_snapshot']['entries']['Li-S-Zr']['selected'].append('mp-999')
        _m_ft_foreign['mp_snapshot']['entries']['Li-S-Zr']['n_docs'] += 1
        _ft_raw_ndocs = os.path.join(td_cli, 'ft_raw_ndocs.json')
        _snap_nd = copy.deepcopy(_fq_snap)
        _snap_nd['chemsys']['Li-S-Zr']['docs'] = [d_ for d_ in _snap_nd['chemsys']['Li-S-Zr']['docs'] if d_['material_id'] != 'mp-202']
        _snap_nd['chemsys']['Li-S-Zr']['selected'] = _DE_fq.select_shell(_snap_nd['chemsys']['Li-S-Zr']['docs'], 0.10)
        _dump(_snap_nd, _ft_raw_ndocs)
        _ft_mf_nd = os.path.join(td_cli, 'ft_mf_nd.json')
        _dump(mm, _ft_mf_nd)
        _ft_nd_before = open(_ft_mf_nd, 'rb').read()
        _rc_nd = _sp.run([sys.executable, os.path.abspath(__file__), 'mp-fill', '--manifest', _ft_mf_nd, '--shell-manifest', _ft_raw_ndocs],
                         capture_output=True, text=True).returncode
        _m_ft_nd_dir = _inject_snap_m(_snap_nd, _ft_raw_ndocs)
        _ft_pp_dir = os.path.join(td_cli, 'ft_pp')
        _ft_pp_sub = os.path.join(_ft_pp_dir, 'other')
        os.makedirs(_ft_pp_sub, exist_ok=True)
        _zr_fn = 'zr_pbe_v1.4.uspp.F.UPF'
        open(os.path.join(_ft_pp_dir, _zr_fn), 'w', encoding='ascii').write('<PP_HEADER element="Zr" z_valence="12.0" />\n')
        open(os.path.join(_ft_pp_sub, _zr_fn), 'w', encoding='ascii').write('<PP_HEADER element="Zr" z_valence="14.0" />\n')
        _m_pp_subdir = copy.deepcopy(mm)
        _m_pp_subdir['pseudopotentials']['files']['Zr'].update(file='other/' + _zr_fn, sha256=_sha256_file(os.path.join(_ft_pp_dir, _zr_fn)))
        _m_pp_bslash = copy.deepcopy(mm)
        _m_pp_bslash['pseudopotentials']['files']['Cu']['file'] = 'other\\cu_pbe_v1.4.uspp.F.UPF'
        _diag_pp_sub = manifest_missing(_m_pp_subdir, pseudo_dir=_ft_pp_dir)
        chk(_rc_ft_fill == 0 and _rc_ft_note == 0
            and bool(verify_sealed(seal_manifest(_m_ft_ok, shell_manifest=_ft_raw_ok), shell_manifest=_ft_raw_ok))
            and raises(lambda: seal_manifest(_m_ft_ok, require_sources=True), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_ok, pseudo_dir=_ft_pp_dir, require_sources=True), ReadoutRefused)
            and any('원본 MP shell' in x_ for x_ in manifest_missing(_m_ft_ok, pseudo_dir=_ft_pp_dir, require_sources=True))
            and raises(lambda: seal_manifest(_m_ft_ok, shell_manifest=_ft_raw_ok, require_sources=True), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_stale_ent), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_stale_ent, shell_manifest=_ft_raw_ok), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_chg_docs), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_chg_docs_nobind, shell_manifest=_ft_raw_ok), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_stale_dv), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_stale_date_only, shell_manifest=_ft_raw_ok), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_stale_dbv_only, shell_manifest=_ft_raw_ok), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_ok, shell_manifest=_ft_raw_null), ReadoutRefused)
            and any('JSON 객체' in x_ for x_ in manifest_missing(_m_ft_ok, shell_manifest=_ft_raw_null))
            and any('SHA-256' in x_ for x_ in manifest_missing(_m_ft_ok, shell_manifest=_ft_raw_null))
            and _rc_sm == 2 and open(_ft_mf_sm, 'rb').read() == _ft_sm_before
            and raises(lambda: seal_manifest(_m_ft_sm_dir), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_sm_dir, shell_manifest=_ft_raw_submiss), ReadoutRefused)
            and _rc_wc == 2 and open(_ft_mf_wc, 'rb').read() == _ft_wc_before
            and raises(lambda: seal_manifest(_m_ft_wc_dir), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_wc_dir, shell_manifest=_ft_raw_wrongchem), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_foreign), ReadoutRefused)
            and _rc_nd == 2 and open(_ft_mf_nd, 'rb').read() == _ft_nd_before
            and raises(lambda: seal_manifest(_m_ft_nd_dir), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_ft_nd_dir, shell_manifest=_ft_raw_ndocs), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_pp_subdir), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_pp_bslash), ReadoutRefused)
            and any('순수 파일명' in x_ and 'Zr' in x_ for x_ in _diag_pp_sub)
            and any('실파일 해시' in x_ and 'Zr' in x_ for x_ in _diag_pp_sub),
            'FT P0-1/P1-1: MP 원본 null·SHA·부분계·원소·n_docs·docs값·날짜판·source_binding·--official 및 PP 순수파일명/실경로 SHA 검증')

        # FT P0-2 + P1-2: G0⑥ 탈출 홉(다공공·비최근접·오껍질·빈목록·UMA최저홉·끝점해시) & 계열내 C*≤second 순서
        def _ft_set_neb(g_in, k_fam, role_name, v_new):
            _w = copy.deepcopy(g_in)
            _is_cui = (k_fam == 'CuI')
            _fam_ft = O.Family(cell, '8c', 1 if _is_cui else 3, anion=_is_cui)
            _x_ft = (13,) if _is_cui else ()
            _at_ft, _sm_ft = O.build_atoms(_fam_ft, _x_ft, v_new, a, 'Cu' if _is_cui else 'Zr', anion='I' if _is_cui else None)
            _rw = next(r_ for r_ in _w['forces'] if r_['role'] == role_name)
            _dop_ft = [('8c', 0), ('4a', 13)] if _is_cui else [('8c', 0)]
            _vac_ft = [('8c', i_) for i_ in v_new]
            _rw.update(smap=_sm_ft, dopant_sites=_dop_ft, vacancy_sites=_vac_ft,
                       local_idx=local_atoms(cell, _sm_ft, _dop_ft, _vac_ft, 'union'),
                       symbols=_at_ft.get_chemical_symbols(), symbols_uma=_at_ft.get_chemical_symbols(),
                       symbols_dft=_at_ft.get_chemical_symbols(), positions=_at_ft.positions.copy(),
                       positions_uma=_at_ft.positions.copy(), positions_dft=_at_ft.positions.copy())
            return _w

        _ft_3vac = _ft_set_neb(gi0, 'Zr', 'NEB_Zr_final', (3, 4, 5))
        _ft_4b_2vac = copy.deepcopy(_fq_low4b_4bneb)
        _at4_2v, _sm4_2v = O.build_atoms(_fam4_fq, (), (1, 3, 28, 42), a, 'Zr')
        _rn4_2v = next(r_ for r_ in _ft_4b_2vac['forces'] if r_['role'] == 'NEB_Zr_final')
        _rn4_2v.update(smap=_sm4_2v, dopant_sites=[('4b', 0)], vacancy_sites=[('8c', i_) for i_ in (1, 3, 28, 42)],
                       local_idx=local_atoms(cell, _sm4_2v, [('4b', 0)], [('8c', i_) for i_ in (1, 3, 28, 42)], 'union'),
                       symbols=_at4_2v.get_chemical_symbols(), symbols_uma=_at4_2v.get_chemical_symbols(),
                       symbols_dft=_at4_2v.get_chemical_symbols(), positions=_at4_2v.positions.copy(),
                       positions_uma=_at4_2v.positions.copy(), positions_dft=_at4_2v.positions.copy())
        _ft_non_nn = _ft_set_neb(gi0, 'CuI', 'NEB_CuI_final', (1,))
        _ft_wrong_sh = _ft_set_neb(gi0, 'Zr', 'NEB_Zr_final', (1, 2, 25))
        _ft_empty_esc = _ft_set_neb(gi0, 'CuI', 'CuI_cstar', (1,))
        _ft_empty_esc = _ft_set_neb(_ft_empty_esc, 'CuI', 'E4_CuI', (1,))
        _ft_empty_esc = _ft_set_neb(_ft_empty_esc, 'CuI', 'NEB_CuI_initial', (1,))
        _ft_empty_esc = _ft_set_neb(_ft_empty_esc, 'CuI', 'NEB_CuI_final', (O._li_nbrs(cell, 1)[0],))
        # Symmetry-equivalent alternative CuI escape hop from v=28 (different b in same stabilizer orbit)
        _fam_cui_ft = O.Family(cell, '8c', 1, anion=True)
        _stab_cui_ft = _fam_cui_ft.config_stabilizer((13,), (28,))
        _alt_b_cui = next(int(_fam_cui_ft.pLi[g_][6]) for g_ in _stab_cui_ft if int(_fam_cui_ft.pLi[g_][6]) != 6)
        _ft_sym_alt_hop = _ft_set_neb(gi0, 'CuI', 'NEB_CuI_final', (_alt_b_cui,))
        _ft_miss_e3_gh = copy.deepcopy(gi0)
        del _ft_miss_e3_gh['E3_escape']['Zr']['final_geometry_hash']
        _ft_bad_hopid = copy.deepcopy(gi0)
        _ft_bad_hopid['E3_escape']['CuI']['hop_id'] = '28->1'
        _ft_4b_no_cands = copy.deepcopy(_fq_low4b_4bneb)
        del _ft_4b_no_cands['E3_escape']['Zr']['uma_escape_hops']
        _ft_4b_not_min = copy.deepcopy(_fq_low4b_4bneb)
        _ft_4b_not_min['E3_escape']['Zr']['uma_escape_hops'][0]['uma'] = ok(0.65, 'eV')
        _ft_4b_not_min['E3_escape']['Zr']['uma'] = ok(0.65, 'eV')
        _ft_4b_not_min['E3_escape']['Zr']['dft'] = ok(0.66, 'eV')
        _ft_sec_low_cui = copy.deepcopy(gi0)
        _ft_sec_low_cui['rel_energy_groups']['CuI'][1]['uma'] = ok(-0.10, 'eV/cell')
        _ft_sec_low_cui['rel_energy_groups']['CuI'][1]['dft'] = ok(-0.10, 'eV/cell')
        _ft_sec_low_zr = copy.deepcopy(gi0)
        _ft_sec_low_zr['rel_energy_groups']['Zr'][1]['uma'] = ok(-0.05, 'eV/cell')
        chk(gate_g0(_ft_sym_alt_hop, DEC)['pass'] is True
            and gate_g0(_ft_3vac, DEC)['pass'] is False and gate_g0(_ft_3vac, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_ft_4b_2vac, DEC)['pass'] is False and gate_g0(_ft_4b_2vac, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_ft_non_nn, DEC)['pass'] is False and gate_g0(_ft_non_nn, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_ft_wrong_sh, DEC)['pass'] is False and gate_g0(_ft_wrong_sh, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_ft_empty_esc, DEC)['pass'] is False and gate_g0(_ft_empty_esc, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_ft_miss_e3_gh, DEC)['pass'] is False and gate_g0(_ft_miss_e3_gh, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_ft_bad_hopid, DEC)['pass'] is False and gate_g0(_ft_bad_hopid, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_ft_4b_no_cands, DEC)['pass'] is False and gate_g0(_ft_4b_no_cands, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_ft_4b_not_min, DEC)['pass'] is False and gate_g0(_ft_4b_not_min, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_ft_sec_low_cui, DEC)['pass'] is False and gate_g0(_ft_sec_low_cui, DEC)['criteria']['1']['passed'] is None
            and gate_g0(_ft_sec_low_zr, DEC)['pass'] is False and gate_g0(_ft_sec_low_zr, DEC)['criteria']['1']['passed'] is None,
            'FT P0-2/P1-2: 대칭 동등 홉 통과 · 3공공/비최근접/오껍질/빈escape_hops/끝점해시누락/비최저UMA홉/계열내 second<C* 전부 보류')

        # FT P0-3 + P0-4 + P0-5 + P2: 실차원 셀·CuI 부모·E4 원판정 표지 모순·십진 0.10 경계·G0③↔G1 상보성·QE 7자리 반올림 동등성
        _ft_h_105 = e4_gap_record(_e4_role_pw(gi_near, 'undoped', '/work/h105.save', True, scale=1.05),
                                  _e4_role_pw(gi_near, 'undoped', '/work/h105.save', False, scale=1.05), sealed)
        _ft_z4_105 = e4_gap_record(_e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4105.save', True, widen=True, scale=1.05),
                                   _e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4105.save', False, widen=True, scale=1.05), sealed,
                                   site='4b', g0_parent='gh_fwd_Zr4b_cstar')
        _ft_cu_badpar = e4_gap_record(_e4_role_pw(gi_near, 'E4_CuI', '/work/cubp.save', True),
                                      _e4_role_pw(gi_near, 'E4_CuI', '/work/cubp.save', False), sealed,
                                      g0_parent='gh_fwd_Zr4b_cstar')
        _ft_cu_se_par = e4_gap_record(_e4_role_pw(gi_near, 'E4_CuI', '/work/cuse.save', True),
                                      _e4_role_pw(gi_near, 'E4_CuI', '/work/cuse.save', False), sealed,
                                      g0_parent='gh_fwd_Se_cstar')
        _ft_cu_okpar = e4_gap_record(_e4_role_pw(gi_near, 'E4_CuI', '/work/cuok.save', True),
                                     _e4_role_pw(gi_near, 'E4_CuI', '/work/cuok.save', False), sealed,
                                     g0_parent='gh_fwd_CuI_cstar')
        _ft_z4_swap = e4_gap_record(_e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4sw.save', True, widen=True, swap_li=True),
                                    _e4_role_pw(gi_near, 'E4_Zr4b', '/work/z4sw.save', False, widen=True, swap_li=True), sealed,
                                    site='4b', g0_parent='gh_fwd_Zr4b_cstar')
        # P0-4 stale flag & P0-5 exact 0.10 boundaries
        _ft_h_16 = e4_gap_record(_e4_role_pw(gi_near, 'undoped', '/work/h16.save', True, cbm='1.6000'),
                                 _e4_role_pw(gi_near, 'undoped', '/work/h16.save', False, cbm='1.6000'), sealed)
        _ft_h_15 = e4_gap_record(_e4_role_pw(gi_near, 'undoped', '/work/h15.save', True, cbm='1.5000'),
                                 _e4_role_pw(gi_near, 'undoped', '/work/h15.save', False, cbm='1.5000'), sealed)
        def _ft_pack_cbm(h_rec, cbm_s, tag_s):
            _c_ = e4_gap_record(_e4_role_pw(gi_near, 'E4_CuI', f'/work/cu_{tag_s}.save', True, cbm=cbm_s),
                                _e4_role_pw(gi_near, 'E4_CuI', f'/work/cu_{tag_s}.save', False, cbm=cbm_s), sealed, g0_parent='gh_fwd_CuI_cstar')
            _8_ = e4_gap_record(_e4_role_pw(gi_near, 'E4_Zr8c', f'/work/z8_{tag_s}.save', True, cbm=cbm_s),
                                _e4_role_pw(gi_near, 'E4_Zr8c', f'/work/z8_{tag_s}.save', False, cbm=cbm_s), sealed, site='8c', g0_parent='gh_fwd_Zr8c_cstar')
            _4_ = e4_gap_record(_e4_role_pw(gi_near, 'E4_Zr4b', f'/work/z4_{tag_s}.save', True, cbm=cbm_s),
                                _e4_role_pw(gi_near, 'E4_Zr4b', f'/work/z4_{tag_s}.save', False, cbm=cbm_s), sealed, site='4b', g0_parent='gh_fwd_Zr4b_cstar')
            return dict(dgap_cui=dgap_record(_c_, h_rec), dgap_zr_8c=dgap_record(_8_, h_rec), dgap_zr_4b=dgap_record(_4_, h_rec))
        _pk_eqA = _ft_pack_cbm(_ft_h_16, '1.7000', 'eqA')
        _pk_eqB = _ft_pack_cbm(_ft_h_15, '1.6000', 'eqB')
        _pk_lo = _ft_pack_cbm(_ft_h_16, '1.6999', 'lo')
        _pk_hi = _ft_pack_cbm(_ft_h_16, '1.7001', 'hi')
        _pk_stale_fl = _ft_pack_cbm(with_flags(_ft_h_16, 'metallic'), '1.7001', 'stf')
        # Forged e4_status contradicting raw positive gap (even with recomputed digests)
        _ft_h_forged = copy.deepcopy(_ft_h_16)
        _ft_h_forged.update(status='flagged', flags=['metallic'], e4_status='flagged', e4_flags=['metallic'])
        _ft_h_forged['e4_provenance_sha256'] = _e4_provenance_digest(
            _ft_h_forged, manifest_sha256=sha, kgrid=_ft_h_forged['e4_kgrid'],
            kshift=_ft_h_forged['e4_kshift'], degauss_Ry=_ft_h_forged['e4_degauss_Ry'])
        _pk_forged_fl = _ft_pack_cbm(_ft_h_forged, '1.7001', 'fgf')
        # Genuinely metallic host (cbm=0.9 <= vbm=1.0) should still pass
        _ft_h_real_met = e4_gap_record(_e4_role_pw(gi_near, 'undoped', '/work/hmet.save', True, cbm='1.0000'),
                                       _e4_role_pw(gi_near, 'undoped', '/work/hmet.save', False, cbm='1.0000'), sealed)
        _pk_real_met = _ft_pack_cbm(_ft_h_real_met, '1.7001', 'rmet')
        # P0-5 G0(3) sign_test case_A (-1.7000 - (-1.6000)) vs case_B (-1.6000 - (-1.5000)) and G0(3)<->G1 complementarity
        def _ft_sign_case(x8_s, x4_s, uma_4b_0):
            _vv = copy.deepcopy(gi0)
            for _st_s, _c_s in (('8c', x8_s), ('4b', x4_s)):
                _rows_s = [r_ for r_ in _vv['rel_energy_groups']['Zr'] if r_['state'] == _st_s]
                for _rw_s, _off_s in zip(_rows_s, ('0.0000', '0.0700', '0.1500' if _st_s == '8c' else '0.2100')):
                    _rw_s['dft'] = ok(float(Decimal(_c_s) + Decimal(_off_s)), 'eV/cell')
                if _st_s == '4b':
                    _u40 = Decimal(uma_4b_0)
                    for _rw_s, _off_s in zip(_rows_s, (Decimal('0'), Decimal('0.1000'), Decimal('0.3000'))):
                        _rw_s['uma'] = ok(float(_u40 + _off_s), 'eV/cell')
            _vv.pop('E2', None)
            _vv.pop('zr_8c_minus_4b', None)
            return _vv
        _g0_sA = gate_g0(_ft_sign_case('-1.7000', '-1.6000', '-0.0100'), DEC)
        _g0_sB = gate_g0(_ft_sign_case('-1.6000', '-1.5000', '-0.0100'), DEC)
        _g0_comp_eq = gate_g0(_ft_sign_case('-1.7000', '-1.6000', '0.1000'), DEC)
        _g0_comp_lt = gate_g0(_ft_sign_case('-1.6999', '-1.6000', '0.0999'), DEC)
        # P2 QE 7-decimal rounding bin boundary: discrete fp differs, physical geom matches within 1e-5 Å
        _ft_rnd_pass = False
        _ft_rnd_fp_diff = False
        _rr_z4 = next(r_ for r_ in gi_near['forces'] if r_['role'] == 'E4_Zr4b')
        _L_p2 = 3.0 * a / math.sqrt(2.0)
        _col_p2 = _rr_z4['symbols'].index('Li')
        _ref_p2 = _rr_z4['symbols'].index('Zr')
        _ax_p2 = (np.asarray(_rr_z4['positions_dft'], float)[_col_p2] - np.asarray(_rr_z4['positions_dft'], float)[_ref_p2]) @ np.linalg.inv(_A_e4 * _L_p2)
        for _di in range(-25, 26):
            _gi_p2 = copy.deepcopy(gi_near)
            _ff_p2 = next(r_ for r_ in _gi_p2['forces'] if r_['role'] == 'E4_Zr4b')
            _sh_p2 = round(float(_ax_p2[0]), 4) + 0.00025 + _di * 1e-8 - float(_ax_p2[0])
            for _pk_ in ('positions', 'positions_dft', 'positions_uma'):
                _ff_p2[_pk_] = np.asarray(_ff_p2[_pk_], float).copy()
                _ff_p2[_pk_][_col_p2] += _sh_p2 * _L_p2 * _A_e4[0]
            _g0_p2 = gate_g0(_gi_p2, DEC)
            _z4_p2 = e4_gap_record(_e4_role_pw(_gi_p2, 'E4_Zr4b', '/work/z4p2.save', True, widen=True),
                                   _e4_role_pw(_gi_p2, 'E4_Zr4b', '/work/z4p2.save', False, widen=True), sealed,
                                   site='4b', g0_parent='gh_fwd_Zr4b_cstar')
            if _g0_p2['pass'] and _g0_p2['e4_structures']['Zr4b'] != _z4_p2['structure_fingerprint']:
                _ft_rnd_fp_diff = True
                _g1_p2 = gate_g1(_g0_p2, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=dgap_record(_z4_p2, _fq_h), manifest_sha256=sha)
                _ft_rnd_pass = (_g1_p2['state'] == 'user_decision')
                break
        # Tiny 0.01 Å single-atom shift (> 1e-5 Å) must still be rejected
        _gi_shift = copy.deepcopy(gi_near)
        _ff_sh = next(r_ for r_ in _gi_shift['forces'] if r_['role'] == 'E4_Zr4b')
        for _pk_ in ('positions', 'positions_dft', 'positions_uma'):
            _ff_sh[_pk_] = np.asarray(_ff_sh[_pk_], float).copy()
            _ff_sh[_pk_][_col_p2, 0] += 0.01
        _g0_sh1 = gate_g0(_gi_shift, DEC)
        chk(gate_g1(_g0_near_res, None, dgap_record(_ft_cu_okpar, _fq_h), dgap_zr_8c=_dg_z8, dgap_zr_4b=dgap_record(_ft_z4_swap, _fq_h), manifest_sha256=sha)['state'] == 'user_decision'
            and gate_g1(_g0_near_res, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=dgap_record(_ft_z4_105, _fq_h), manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, dgap_record(_fq_cu, _ft_h_105), dgap_zr_8c=dgap_record(_fq_z8, _ft_h_105), dgap_zr_4b=dgap_record(_fq_z4, _ft_h_105), manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, dgap_record(_ft_cu_badpar, _fq_h), dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, dgap_record(_ft_cu_se_par, _fq_h), dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4, manifest_sha256=sha)['state'] == 'incomplete'
            and _ft_z4_105['structure_fingerprint'] != _fq_z4['structure_fingerprint']
            and _ft_h_105['structure_fingerprint'] != _fq_h['structure_fingerprint']
            and gate_g1(_g0_near_res, None, **_pk_lo, manifest_sha256=sha)['state'] == 'pass'
            and gate_g1(_g0_near_res, None, **_pk_eqA, manifest_sha256=sha)['state'] == 'close'
            and gate_g1(_g0_near_res, None, **_pk_eqB, manifest_sha256=sha)['state'] == 'close'
            and gate_g1(_g0_near_res, None, **_pk_hi, manifest_sha256=sha)['state'] == 'close'
            and _pk_eqA['dgap_cui']['value'] == 0.1 and _pk_eqB['dgap_cui']['value'] == 0.1
            and gate_g1(_g0_near_res, None, **_pk_stale_fl, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, **_pk_forged_fl, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, **_pk_real_met, manifest_sha256=sha)['state'] == 'pass'
            and _g0_sA['criteria']['3'].get('tested') is True and _g0_sA['pass'] is False and _g0_sA['criteria']['3'].get('dft_delta_eV_per_cell') == -0.1
            and _g0_sB['criteria']['3'].get('tested') is True and _g0_sB['pass'] is False and _g0_sB['criteria']['3'].get('dft_delta_eV_per_cell') == -0.1
            and _g0_comp_eq['pass'] is True and _g0_comp_eq['criteria']['3'].get('tested') is True
            and gate_g1(_g0_comp_eq, None, _dg_cu, dgap_zr_8c=_dg_z8, manifest_sha256=sha)['state'] == 'pass'
            and _g0_comp_lt['pass'] is True and _g0_comp_lt['criteria']['3'].get('tested') is False
            and gate_g1(_g0_comp_lt, None, _dg_cu, dgap_zr_8c=_dg_z8, manifest_sha256=sha)['state'] == 'incomplete'
            and _ft_rnd_fp_diff and _ft_rnd_pass
            and gate_g1(_g0_sh1, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4, manifest_sha256=sha)['state'] == 'incomplete',
            'FT P0-3/P0-4/P0-5/P2: 1.05배 셀·CuI 타부모·stale/위조 metallic 표지 차단 + 0.10 십진 경계/G0③↔G1 상보성 + QE 7자리 반올림 동등성')

        # ── FW R7 회귀 검증 (P0-1 · P0-2 · P0-3 · P0-4 · P1 · P2) ─────────────────────────────────
        # FW P0-1 + P2: 공통 부분계 ID·선택필드 계간 일치 · 대상 조성 원자 수지(empty_zr & 비음 콘 LP) · 원본 selected 중복 필드 대조
        _fw_snap = copy.deepcopy(_fq_snap)
        for _fw_cs in ('Cu-Li-S', 'Cu-I-Li-S'):
            _fw_snap['chemsys'][_fw_cs]['docs'].append(
                {'material_id': 'mp-302', 'formula_pretty': 'Cu2S', 'energy_above_hull': 0.01,
                 'theoretical': True, 'deprecated': False, 'nsites': 3})
            _fw_snap['chemsys'][_fw_cs]['n_docs'] = len(_fw_snap['chemsys'][_fw_cs]['docs'])
            _fw_snap['chemsys'][_fw_cs]['selected'] = _DE_fq.select_shell(_fw_snap['chemsys'][_fw_cs]['docs'], 0.10)
        def _fw_mp_run(tag_s, snap_obj):
            _raw_p = os.path.join(td_cli, f'fw_mp_{tag_s}_raw.json')
            _mf_p = os.path.join(td_cli, f'fw_mp_{tag_s}_mf.json')
            _dump(snap_obj, _raw_p)
            _dump(mm, _mf_p)
            _before_b = open(_mf_p, 'rb').read()
            _rc_f = _sp.run([sys.executable, os.path.abspath(__file__), 'mp-fill', '--manifest', _mf_p, '--shell-manifest', _raw_p],
                            capture_output=True, text=True).returncode
            _unchanged = (open(_mf_p, 'rb').read() == _before_b)
            _m_out = _load(_mf_p) if _rc_f == 0 else _inject_snap_m(snap_obj, _raw_p)
            return _rc_f, _m_out, _raw_p, _unchanged
        _rc_fw_ok, _m_fw_ok, _raw_fw_ok, _ = _fw_mp_run('ok', _fw_snap)
        _snap_omit_li2s = copy.deepcopy(_fw_snap)
        _snap_omit_li2s['chemsys']['Cu-I-Li-S']['docs'] = [
            d_ for d_ in _snap_omit_li2s['chemsys']['Cu-I-Li-S']['docs'] if d_['material_id'] != 'mp-201']
        _snap_omit_li2s['chemsys']['Cu-I-Li-S']['n_docs'] = len(_snap_omit_li2s['chemsys']['Cu-I-Li-S']['docs'])
        _snap_omit_li2s['chemsys']['Cu-I-Li-S']['selected'] = _DE_fq.select_shell(_snap_omit_li2s['chemsys']['Cu-I-Li-S']['docs'], 0.10)
        _rc_fw_oli2s, _m_fw_oli2s, _raw_fw_oli2s, _u_oli2s = _fw_mp_run('oli2s', _snap_omit_li2s)
        _snap_omit_cu2s = copy.deepcopy(_fw_snap)
        _snap_omit_cu2s['chemsys']['Cu-Li-S']['docs'] = [
            d_ for d_ in _snap_omit_cu2s['chemsys']['Cu-Li-S']['docs'] if d_['material_id'] != 'mp-302']
        _snap_omit_cu2s['chemsys']['Cu-Li-S']['n_docs'] = len(_snap_omit_cu2s['chemsys']['Cu-Li-S']['docs'])
        _snap_omit_cu2s['chemsys']['Cu-Li-S']['selected'] = _DE_fq.select_shell(_snap_omit_cu2s['chemsys']['Cu-Li-S']['docs'], 0.10)
        _rc_fw_ocu2s, _m_fw_ocu2s, _raw_fw_ocu2s, _u_ocu2s = _fw_mp_run('ocu2s', _snap_omit_cu2s)
        _snap_id_dis = copy.deepcopy(_fw_snap)
        next(d_ for d_ in _snap_id_dis['chemsys']['Cu-Li-S']['docs'] if d_['material_id'] == 'mp-302')['energy_above_hull'] = 0.20
        _snap_id_dis['chemsys']['Cu-Li-S']['selected'] = _DE_fq.select_shell(_snap_id_dis['chemsys']['Cu-Li-S']['docs'], 0.10)
        _rc_fw_iddis, _m_fw_iddis, _raw_fw_iddis, _u_iddis = _fw_mp_run('iddis', _snap_id_dis)
        _snap_emp_zr = copy.deepcopy(_fw_snap)
        _snap_emp_zr['chemsys']['Li-S-Zr']['docs'] = [
            d_ for d_ in _snap_emp_zr['chemsys']['Li-S-Zr']['docs'] if 'Zr' not in d_['formula_pretty']]
        _snap_emp_zr['chemsys']['Li-S-Zr']['n_docs'] = len(_snap_emp_zr['chemsys']['Li-S-Zr']['docs'])
        _snap_emp_zr['chemsys']['Li-S-Zr']['selected'] = _DE_fq.select_shell(_snap_emp_zr['chemsys']['Li-S-Zr']['docs'], 0.10)
        _rc_fw_ezr, _m_fw_ezr, _raw_fw_ezr, _u_ezr = _fw_mp_run('ezr', _snap_emp_zr)
        _snap_sel_conf = copy.deepcopy(_fw_snap)
        next(z_ for z_ in _snap_sel_conf['chemsys']['Cu-I-Li-S']['selected'] if z_['material_id'] == 'mp-302')['formula_pretty'] = 'AgCl'
        _rc_fw_sconf, _m_fw_sconf, _raw_fw_sconf, _u_sconf = _fw_mp_run('sconf', _snap_sel_conf)
        # Non-elemental exact LP cone feasibility: {Li2S, ZrS2} feasible for Li50ZrS27; {Li2S, ZrS3, S} rank-3 but alpha_S=-1 infeasible!
        _bal_ok, _ = _mp_can_balance_target({'Li': 50, 'Zr': 1, 'S': 27},
                                            [{'formula_pretty': 'Li2S'}, {'formula_pretty': 'ZrS2'}])
        _bal_neg, _ = _mp_can_balance_target({'Li': 50, 'Zr': 1, 'S': 27},
                                             [{'formula_pretty': 'Li2S'}, {'formula_pretty': 'ZrS3'}, {'formula_pretty': 'S'}])
        chk(_rc_fw_ok == 0 and bool(verify_sealed(seal_manifest(_m_fw_ok, shell_manifest=_raw_fw_ok), shell_manifest=_raw_fw_ok))
            and _rc_fw_oli2s == 2 and raises(lambda: seal_manifest(_m_fw_oli2s), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_fw_oli2s, shell_manifest=_raw_fw_oli2s), ReadoutRefused)
            and _rc_fw_ocu2s == 2 and raises(lambda: seal_manifest(_m_fw_ocu2s), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_fw_ocu2s, shell_manifest=_raw_fw_ocu2s), ReadoutRefused)
            and _rc_fw_iddis == 2 and raises(lambda: seal_manifest(_m_fw_iddis), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_fw_iddis, shell_manifest=_raw_fw_iddis), ReadoutRefused)
            and _rc_fw_ezr == 2 and raises(lambda: seal_manifest(_m_fw_ezr), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_fw_ezr, shell_manifest=_raw_fw_ezr), ReadoutRefused)
            and _rc_fw_sconf == 2 and raises(lambda: seal_manifest(_m_fw_sconf, shell_manifest=_raw_fw_sconf), ReadoutRefused)
            and _u_oli2s and _u_ocu2s and _u_iddis and _u_ezr and _u_sconf
            and _bal_ok and (not _bal_neg),
            'FW P0-1/P2: 공통 부분계 ID·선택필드 일치 · empty_zr/비음콘 LP 수지 · 원본 selected 중복 필드(AgCl≠Cu2S) 검증')

        # FW P0-2: 무도핑 E4 봉인 host.dft 3×3×3 독립 결속 + 정방향 UMA 격자 분리 + 역방향/도핑 E4 공통 DFT 셀 검증
        _fw_uscale = mm['host']['uma']['a_conv_A'] / mm['host']['dft']['a_conv_A']
        def _fw_scale_role(g_src, r_name, sc_val, *, set_cell=True, set_a=True):
            _w = copy.deepcopy(g_src)
            _rr = next(r_ for r_ in _w['forces'] if r_['role'] == r_name)
            if set_a:
                _rr['a_conv_A'] = a * sc_val
            else:
                _rr.pop('a_conv_A', None)
            if set_cell:
                _rr['cell_A'] = (_A_e4 * (3.0 * a / math.sqrt(2.0)) * sc_val).tolist()
            else:
                _rr.pop('cell_A', None)
            for _pk in ('positions', 'positions_uma', 'positions_dft'):
                _rr[_pk] = np.asarray(_rr[_pk], float) * sc_val
            return _w
        _gi_uma_host = _fw_scale_role(gi_near, 'undoped', _fw_uscale)
        _g0_uma_host = gate_g0(_gi_uma_host, DEC, host_dft=mm['host']['dft'])
        _dft_ref_chk = _sealed_dft_host_3x3x3(mm['host']['dft'])
        _fw_h_uma = e4_gap_record(_e4_role_pw(gi_near, 'undoped', '/work/huma.save', True, scale=_fw_uscale),
                                  _e4_role_pw(gi_near, 'undoped', '/work/huma.save', False, scale=_fw_uscale), sealed)
        _gi_z4_105_cell = _fw_scale_role(gi_near, 'E4_Zr4b', 1.05, set_cell=True, set_a=False)
        _gi_z4_105_aconv = _fw_scale_role(gi_near, 'E4_Zr4b', 1.05, set_cell=False, set_a=True)
        _gi_z4_105_nohint = _fw_scale_role(gi_near, 'E4_Zr4b', 1.05, set_cell=False, set_a=False)
        # Forged g0 with 1.05x e4_geometries['Zr4b'] AND UMA e4_geometries['undoped'] to test G1 independent sealed-DFT enforcement
        _g0_forged_cell = copy.deepcopy(_g0_near_res)
        _g0_forged_cell['e4_geometries']['Zr4b'] = copy.deepcopy(_ft_z4_105['structure_geometry'])
        _g0_forged_cell['e4_structures']['Zr4b'] = _ft_z4_105['structure_fingerprint']
        _g0_forged_u = copy.deepcopy(_g0_near_res)
        _g0_forged_u['e4_geometries']['undoped'] = copy.deepcopy(_fw_h_uma['structure_geometry'])
        _g0_forged_u['e4_structures']['undoped'] = _fw_h_uma['structure_fingerprint']
        _gi_u105 = _fw_scale_role(gi_near, 'undoped', 1.05)
        _g0_u105 = gate_g0(_gi_u105, DEC, host_dft=mm['host']['dft'])
        chk(_g0_uma_host['pass'] is True
            and _g0_uma_host['e4_geometries']['undoped'] == _dft_ref_chk['phys_geom']
            and gate_g1(_g0_uma_host, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=_dg_z4,
                        host_dft=mm['host']['dft'], manifest_sha256=sha)['state'] == 'user_decision'
            and gate_g1(_g0_uma_host, None, dgap_record(_fq_cu, _fw_h_uma),
                        dgap_zr_8c=dgap_record(_fq_z8, _fw_h_uma), dgap_zr_4b=dgap_record(_fq_z4, _fw_h_uma),
                        host_dft=mm['host']['dft'], manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_forged_u, None, dgap_record(_fq_cu, _fw_h_uma), dgap_zr_8c=dgap_record(_fq_z8, _fw_h_uma),
                        dgap_zr_4b=dgap_record(_fq_z4, _fw_h_uma),
                        host_dft=mm['host']['dft'], manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g0(_gi_z4_105_cell, DEC, host_dft=mm['host']['dft'])['pass'] is False
            and gate_g0(_gi_z4_105_aconv, DEC, host_dft=mm['host']['dft'])['pass'] is False
            and gate_g0(_gi_z4_105_aconv, DEC)['pass'] is False
            and gate_g0(_gi_z4_105_nohint, DEC, host_dft=mm['host']['dft'])['pass'] is False
            and gate_g0(_gi_z4_105_nohint, DEC)['pass'] is False
            and gate_g1(_g0_forged_cell, None, _dg_cu, dgap_zr_8c=_dg_z8, dgap_zr_4b=dgap_record(_ft_z4_105, _fq_h),
                        host_dft=mm['host']['dft'], manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_u105, None, dgap_record(_fq_cu, _ft_h_105), dgap_zr_8c=dgap_record(_fq_z8, _ft_h_105),
                        dgap_zr_4b=dgap_record(_fq_z4, _ft_h_105),
                        host_dft=mm['host']['dft'], manifest_sha256=sha)['state'] == 'incomplete',
            'FW P0-2: G0 정방향 UMA 호스트 + E4 무도핑 DFT 호스트 통과 · UMA E4 및 쌍동 1.05배 역방향/QE 셀 전부 차단')

        # FW P0-3: 저장 Δgap 1-ULP/float 오차 보류 + 십진 정확 해시 + G0③ tested 보수(meV_conversion) G1 직접 소비
        _pk_fsub = copy.deepcopy(_pk_eqA)
        for _z_ in _pk_fsub.values():
            _z_['value'] = _z_.get('e4_gap_eV', 0.7) - (_z_.get('undoped_reference') or {}).get('e4_gap_eV', 0.6)
        _pk_1ulp_cu = copy.deepcopy(_pk_eqA)
        _pk_1ulp_cu['dgap_cui']['value'] = math.nextafter(0.1, 0.0)
        _pk_1ulp_rehash = copy.deepcopy(_pk_1ulp_cu)
        _pk_1ulp_rehash['dgap_cui']['dgap_provenance_sha256'] = _dgap_provenance_digest(
            _pk_1ulp_rehash['dgap_cui'], _pk_1ulp_rehash['dgap_cui'].get('undoped_reference'))
        _ft_h_16_ulp = copy.deepcopy(_ft_h_16)
        _ft_h_16_ulp['value'] = math.nextafter(_ft_h_16_ulp['value'], math.inf)
        _pk_ref_ulp = _ft_pack_cbm(_ft_h_16_ulp, '1.7000', 'refulp')
        _cls_1ulp_direct, _ = _g1_classify_one(_pk_1ulp_rehash['dgap_cui'], THRESH['G1_dgap'][0])
        _ver_1ulp_direct = _verify_g1_dgap_record(_pk_1ulp_rehash['dgap_cui'], 'CuI', manifest_sha256=sha,
                                                  g0_e4_geoms=_g0_near_res['e4_geometries'],
                                                  dft_host_ref=_dft_ref_chk, require_prod=True)
        # G0(3) <-> G1 complementarity under nominal meV conversion (13*0.001 - 113*0.001 = -0.099999999999999999)
        _gi_mev = copy.deepcopy(gi0)
        for _st_m, _val_m in (('8c', 13 * 0.001), ('4b', 113 * 0.001)):
            _grp_m = [r_ for r_ in _gi_mev['rel_energy_groups']['Zr'] if r_['state'] == _st_m]
            for _mk_m in ('dft', 'uma'):
                _base_m = Decimal(str(_grp_m[0][_mk_m]['value']))
                for _rz_m in _grp_m:
                    _rz_m[_mk_m] = ok(float(Decimal(str(_val_m)) + Decimal(str(_rz_m[_mk_m]['value'])) - _base_m), 'eV/cell')
        _gi_mev.pop('E2', None)
        _gi_mev.pop('zr_8c_minus_4b', None)
        _g0_mev = gate_g0(_gi_mev, DEC)
        _g1_mev_no4b = gate_g1(_g0_mev, None, _pk_eqA['dgap_cui'], dgap_zr_8c=_pk_eqA['dgap_zr_8c'], manifest_sha256=sha)
        chk(_dgap_provenance_digest(_pk_eqA['dgap_cui'], _pk_eqA['dgap_cui'].get('undoped_reference'))
            != _dgap_provenance_digest(_pk_1ulp_cu['dgap_cui'], _pk_1ulp_cu['dgap_cui'].get('undoped_reference'))
            and gate_g1(_g0_near_res, None, **_pk_eqA, manifest_sha256=sha)['state'] == 'close'
            and gate_g1(_g0_near_res, None, **_pk_fsub, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, **_pk_1ulp_cu, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, **_pk_1ulp_rehash, manifest_sha256=sha)['state'] == 'incomplete'
            and gate_g1(_g0_near_res, None, **_pk_ref_ulp, manifest_sha256=sha)['state'] == 'incomplete'
            and _cls_1ulp_direct is None and (_ver_1ulp_direct is not None)
            and _g0_mev['pass'] is True and _g0_mev['criteria']['3']['tested'] is False
            and _g0_mev['criteria']['3']['dft_delta_eV_per_cell'] == -0.1
            and _g0_mev['criteria']['3']['dft_delta_eV_per_cell_decimal'] == '-0.099999999999999999'
            and _g1_mev_no4b['state'] == 'incomplete',
            'FW P0-3: 십진 정확 dgap 지문 · 1-ULP/float 뺄셈/사전참조 변조 보류 · G0③ tested 보수(meV_conversion) G1 상보성 일치')

        # FW P0-4 + P1: Zr 4b 846 검색 문법 검증 · 홉 표기(from/to·모순 hop_id·중복+hop_id·선택행 해시 누락) · Zr 동률 선언 site≠NEB 자리
        _fw_far4 = tuple(i_ for i_ in range(cell.n_li) if _fam4_fq.shell_of[i_] > 2)[:4]
        def _fw_swap4(g_src, rn_s, vs_s):
            _w = copy.deepcopy(g_src)
            _at4, _sm4 = O.build_atoms(_fam4_fq, (), vs_s, a, 'Zr')
            _rw = next(r_ for r_ in _w['forces'] if r_['role'] == rn_s)
            _dop4, _vac4 = [('4b', 0)], [('8c', j_) for j_ in vs_s]
            _rw.update(smap=_sm4, dopant_sites=_dop4, vacancy_sites=_vac4,
                       local_idx=local_atoms(cell, _sm4, _dop4, _vac4, 'union'),
                       symbols=_at4.get_chemical_symbols(), symbols_uma=_at4.get_chemical_symbols(),
                       symbols_dft=_at4.get_chemical_symbols(), positions=_at4.positions.copy(),
                       positions_uma=_at4.positions.copy(), positions_dft=_at4.positions.copy())
            return _w
        _fw_out_sec = _fw_swap4(gi0, 'Zr4b_second', _fw_far4)
        _fw_out_cs = _fw_swap4(gi0, 'Zr4b_cstar', _fw_far4)
        _fw_out_cs = _fw_swap4(_fw_out_cs, 'Zr4b_released', tuple(O.far_site(_fam4_fq, (), _fw_far4, _fw_far4[0])['released']['V']))
        _fw_out_cs = _fw_swap4(_fw_out_cs, 'E4_Zr4b', _fw_far4)
        _fw_from_to = copy.deepcopy(gi0)
        _fw_from_to['E3_escape']['CuI'].update({'from': 28, 'to': 1})
        _fw_conflict = copy.deepcopy(gi0)
        _fw_conflict['E3_escape']['CuI'].update({'hop_id': '28->6', 'from_site': 28, 'to_site': 1})
        _fw_consistent_hop = copy.deepcopy(gi0)
        _fw_consistent_hop['E3_escape']['CuI'].update({'hop_id': '28->6', 'from': 28, 'to': 6})
        _fw_dup_plus_id = copy.deepcopy(_fq_low4b_4bneb)
        _r0_fw = _fw_dup_plus_id['E3_escape']['Zr']['uma_escape_hops'][0]
        _r1_fw = _fw_dup_plus_id['E3_escape']['Zr']['uma_escape_hops'][1]
        _r0_fw['hop_id'] = f"{_r0_fw['from']}->{_r0_fw['to']}"
        _r0_fw['from'], _r0_fw['to'] = _r1_fw['from'], _r1_fw['to']
        _fw_omit_rhash = copy.deepcopy(_fq_low4b_4bneb)
        del _fw_omit_rhash['E3_escape']['Zr']['uma_escape_hops'][0]['initial_geometry_hash']
        del _fw_omit_rhash['E3_escape']['Zr']['uma_escape_hops'][0]['final_geometry_hash']
        _fw_omit_init_rhash = copy.deepcopy(_fq_low4b_4bneb)
        del _fw_omit_init_rhash['E3_escape']['Zr']['uma_escape_hops'][0]['initial_geometry_hash']
        _fw_omit_fin_rhash = copy.deepcopy(_fq_low4b_4bneb)
        del _fw_omit_fin_rhash['E3_escape']['Zr']['uma_escape_hops'][0]['final_geometry_hash']
        _fw_tie_4b_on_8c = copy.deepcopy(gi0)
        for _mk_t in ('uma', 'dft'):
            _z4t = [r_ for r_ in _fw_tie_4b_on_8c['rel_energy_groups']['Zr'] if r_['state'] == '4b']
            _sh_t = -_z4t[0][_mk_t]['value']
            for _rt in _z4t:
                _rt[_mk_t] = ok(_rt[_mk_t]['value'] + _sh_t, 'eV/cell')
            _fw_tie_4b_on_8c['zr_8c_minus_4b'][_mk_t] = ok(0.0, 'eV/cell')
        _fw_tie_4b_on_8c['E3_escape']['Zr']['site'] = '4b'
        chk(gate_g0(gi0, DEC)['pass'] is True
            and gate_g0(_fw_consistent_hop, DEC)['pass'] is True
            and gate_g0(_fw_out_sec, DEC)['criteria']['2']['passed'] is None
            and gate_g0(_fw_out_cs, DEC)['criteria']['2']['passed'] is None
            and gate_g0(_fw_from_to, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fw_conflict, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fw_dup_plus_id, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fw_omit_rhash, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fw_omit_init_rhash, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fw_omit_fin_rhash, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fw_tie_4b_on_8c, DEC)['criteria']['6']['passed'] is None,
            'FW P0-4/P1: Zr 4b 846 검색 문법(C*/second) · from/to/모순 hop_id/중복+hop_id/선택행 해시 누락 · Zr 동률 site≠NEB 자리 전부 보류')

        # ── FZ R8 회귀 검증 (P0-1 · P0-2 · P1 · P2-1 · P2-2 · P3) ─────────────────────────────────
        # FZ P0-1 + P2-1 + P3: 소수/비정수/괄호배수 화학식 거부 · LiS 무S 정상 대조 · selected bool 엄격타입/xyz_file 검증 · mp-fill 실패 시 기존 파일 보존
        def _fz_no_s_snap(extra_formula, extra_nsites=2):
            _sn = copy.deepcopy(_fw_snap)
            for _cs_k, _ent_v in _sn['chemsys'].items():
                _ent_v['docs'] = [d_ for d_ in _ent_v['docs'] if d_['formula_pretty'] != 'S']
                _ent_v['docs'].append({
                    'material_id': 'mp-299', 'formula_pretty': extra_formula,
                    'energy_above_hull': 0.0, 'theoretical': True, 'deprecated': False, 'nsites': extra_nsites,
                })
                _ent_v['n_docs'] = len(_ent_v['docs'])
                _ent_v['selected'] = _DE_fq.select_shell(_ent_v['docs'], 0.10)
            return _sn
        _rc_fz_frac, _m_fz_frac, _raw_fz_frac, _u_fz_frac = _fw_mp_run('fz_frac', _fz_no_s_snap('Li1.9S', 29))
        _rc_fz_eqint, _m_fz_eqint, _raw_fz_eqint, _u_fz_eqint = _fw_mp_run('fz_eqint', _fz_no_s_snap('Li19S10', 29))
        _rc_fz_valid_nos, _m_fz_valid_nos, _raw_fz_valid_nos, _ = _fw_mp_run('fz_valid_nos', _fz_no_s_snap('LiS', 2))
        _rc_fz_paren, _m_fz_paren, _raw_fz_paren, _u_fz_paren = _fw_mp_run('fz_paren', _fz_no_s_snap('Li2(LiS3)2', 10))
        # 괄호 화학식도 원자 수지 검사를 그대로 받는다: Li2(LiS)2 = Li4S2 (Li2S 와 같은 비) 는 S 상을 뺀 스냅숏에서 S 가 모자라 거부
        _rc_fz_paren_bal, _m_fz_paren_bal, _raw_fz_paren_bal, _u_fz_paren_bal = _fw_mp_run('fz_paren_bal', _fz_no_s_snap('Li2(LiS)2', 6))
        _rc_fz_paren_bad, _m_fz_paren_bad, _raw_fz_paren_bad, _u_fz_paren_bad = _fw_mp_run('fz_paren_bad', _fz_no_s_snap('Li2(LiS', 3))
        _bal_frac_ok, _ = _mp_can_balance_target({'Li': 50, 'Zr': 1, 'S': 27},
                                                 [{'formula_pretty': 'Li2S'}, {'formula_pretty': 'Li1.9S'}, {'formula_pretty': 'Zr'}])
        _bal_lis_ok, _ = _mp_can_balance_target({'Li': 50, 'Zr': 1, 'S': 27},
                                                [{'formula_pretty': 'Li2S'}, {'formula_pretty': 'LiS'}, {'formula_pretty': 'Zr'}])
        _snap_int1 = copy.deepcopy(_fw_snap)
        next(z_ for z_ in _snap_int1['chemsys']['Cu-I-Li-S']['selected'] if z_['material_id'] == 'mp-201')['theoretical'] = 1
        _rc_fz_int1, _m_fz_int1, _raw_fz_int1, _u_fz_int1 = _fw_mp_run('fz_int1', _snap_int1)
        _snap_obs0 = copy.deepcopy(_fw_snap)
        for _cs_k in ('Cu-I-Li-S', 'Li-S-Zr', 'Cu-Li-S', 'Li-S-Se'):
            if _cs_k in _snap_obs0['chemsys']:
                _snap_obs0['chemsys'][_cs_k]['docs'].append({
                    'material_id': 'mp-298', 'formula_pretty': 'LiS', 'energy_above_hull': 0.20,
                    'theoretical': False, 'deprecated': False, 'nsites': 2,
                })
                _snap_obs0['chemsys'][_cs_k]['n_docs'] = len(_snap_obs0['chemsys'][_cs_k]['docs'])
                _snap_obs0['chemsys'][_cs_k]['selected'] = _DE_fq.select_shell(_snap_obs0['chemsys'][_cs_k]['docs'], 0.10)
        next(z_ for z_ in _snap_obs0['chemsys']['Cu-I-Li-S']['selected'] if z_['material_id'] == 'mp-298')['theoretical'] = 0
        _rc_fz_obs0, _m_fz_obs0, _raw_fz_obs0, _u_fz_obs0 = _fw_mp_run('fz_obs0', _snap_obs0)
        _snap_dep0 = copy.deepcopy(_fw_snap)
        next(z_ for z_ in _snap_dep0['chemsys']['Cu-I-Li-S']['selected'] if z_['material_id'] == 'mp-201')['deprecated'] = 0
        _rc_fz_dep0, _m_fz_dep0, _raw_fz_dep0, _u_fz_dep0 = _fw_mp_run('fz_dep0', _snap_dep0)
        _snap_xyz = copy.deepcopy(_fw_snap)
        for _ent_x in _snap_xyz['chemsys'].values():
            for _z_x in _ent_x['selected']:
                _z_x['xyz_file'] = f"{_z_x['formula_pretty']}__{_z_x['material_id']}.extxyz"
        _rc_fz_xyz_ok, _m_fz_xyz_ok, _raw_fz_xyz_ok, _ = _fw_mp_run('fz_xyz_ok', _snap_xyz)
        _snap_xyz_bad = copy.deepcopy(_snap_xyz)
        next(z_ for z_ in _snap_xyz_bad['chemsys']['Cu-I-Li-S']['selected'] if z_['material_id'] == 'mp-201')['xyz_file'] = 'S__mp-3.extxyz'
        _rc_fz_xyz_bad, _m_fz_xyz_bad, _raw_fz_xyz_bad, _u_fz_xyz_bad = _fw_mp_run('fz_xyz_bad', _snap_xyz_bad)
        chk(_mp_strict_formula_counts('Li2S') == {'Li': 2, 'S': 1}
            and _mp_strict_formula_counts('Li19S10') == {'Li': 19, 'S': 10}
            and _mp_strict_formula_counts('Li2(PS4)') == {'Li': 2, 'P': 1, 'S': 4}
            and _mp_strict_formula_counts('Li1.9S') is None
            and _mp_strict_formula_counts('Li2(PS4)2') == {'Li': 2, 'P': 2, 'S': 8}
            and _mp_strict_formula_counts('Li0S') is None
            and _mp_strict_formula_counts('Li02S') is None
            and _mp_strict_formula_counts('Li1e2S') is None
            and _mp_strict_formula_counts(' Li2S ') is None
            and (not _bal_frac_ok) and _bal_lis_ok
            and _rc_fz_valid_nos == 0 and bool(verify_sealed(seal_manifest(_m_fz_valid_nos, shell_manifest=_raw_fz_valid_nos), shell_manifest=_raw_fz_valid_nos))
            and _rc_fz_frac == 2 and _u_fz_frac
            and raises(lambda: seal_manifest(_m_fz_frac), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_fz_frac, shell_manifest=_raw_fz_frac), ReadoutRefused)
            and _rc_fz_eqint == 2 and _u_fz_eqint
            and raises(lambda: seal_manifest(_m_fz_eqint), ReadoutRefused)
            and _rc_fz_paren == 0 and bool(verify_sealed(seal_manifest(_m_fz_paren, shell_manifest=_raw_fz_paren), shell_manifest=_raw_fz_paren))
            and _rc_fz_paren_bad == 2 and _u_fz_paren_bad
            and _rc_fz_paren_bal == 2 and _u_fz_paren_bal
            and raises(lambda: seal_manifest(_m_fz_paren_bal, shell_manifest=_raw_fz_paren_bal), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_fz_paren_bad), ReadoutRefused)
            and raises(lambda: seal_manifest(_m_fz_paren_bad, shell_manifest=_raw_fz_paren_bad), ReadoutRefused)
            and _rc_fz_int1 == 2 and _u_fz_int1
            and raises(lambda: seal_manifest(_m_fz_int1, shell_manifest=_raw_fz_int1), ReadoutRefused)
            and _rc_fz_obs0 == 2 and _u_fz_obs0
            and raises(lambda: seal_manifest(_m_fz_obs0, shell_manifest=_raw_fz_obs0), ReadoutRefused)
            and _rc_fz_dep0 == 2 and _u_fz_dep0
            and raises(lambda: seal_manifest(_m_fz_dep0, shell_manifest=_raw_fz_dep0), ReadoutRefused)
            and _rc_fz_xyz_ok == 0
            and _rc_fz_xyz_bad == 2 and _u_fz_xyz_bad
            and raises(lambda: seal_manifest(_m_fz_xyz_bad, shell_manifest=_raw_fz_xyz_bad), ReadoutRefused),
            'FZ P0-1/P2-1/P3: 소수 화학식 차단 · 괄호 배수는 바로 센다 (12-16 개정 · Li2(LiS3)2 통과 · Li2(LiS)2 는 원자 수지로 차단 · 짝 안 맞는 괄호 차단 · LiS 무S 통과) · selected bool/deprecated/xyz_file 엄격 검증 · mp-fill 실패 시 원파일 보존')
        # 12-16 개정: 실제 MP 스냅숏 (gabia) 의 괄호 화학식 여섯 · 괄호 음성 · 공용 파서가 괄호를 못 읽는다는 사실 (그래서 MP 화학식은 이 파서로만)
        import dissolution_energy as _DE_paren
        chk(_mp_strict_formula_counts('Li(TaS2)2') == {'Li': 1, 'Ta': 2, 'S': 4}
            and _mp_strict_formula_counts('Li(TiS2)2') == {'Li': 1, 'Ti': 2, 'S': 4}
            and _mp_strict_formula_counts('Li(ZrS2)2') == {'Li': 1, 'Zr': 2, 'S': 4}
            and _mp_strict_formula_counts('Li7(Cu6S5)2') == {'Li': 7, 'Cu': 12, 'S': 10}
            and _mp_strict_formula_counts('Li5(NbS2)7') == {'Li': 5, 'Nb': 7, 'S': 14}
            and _mp_strict_formula_counts('Li7(SbS)2') == {'Li': 7, 'Sb': 2, 'S': 2}
            and _mp_doc_elements('Li7(Cu6S5)2') == {'Li', 'Cu', 'S'}
            and _mp_strict_formula_counts('Li(TaS2)0') is None
            and _mp_strict_formula_counts('Li(TaS2)02') is None
            and _mp_strict_formula_counts('Li()2') is None
            and _mp_strict_formula_counts('Li(TaS2') is None
            and _mp_strict_formula_counts('LiTaS2)2') is None
            and _mp_strict_formula_counts('Li(Ta1.5S2)2') is None
            and _mp_strict_formula_counts('Li(TaS2)2 ') is None
            and _DE_paren.formula_counts('Li(TaS2)2') == {'Li': 1, 'Ta': 1, 'S': 2},
            '12-16 개정: MP 괄호 화학식 여섯을 바로 센다 (Li(TaS2)2 → Li1 Ta2 S4 …) · 괄호 0 · 선행 0 · 빈 괄호 · 짝 안 맞음 · 괄호 안 소수 · 뒤 공백 차단 · 공용 파서는 괄호를 못 읽는다 (MP 화학식은 이 파서로만)')

        # FZ P0-2: 순방향 G0 셀 ↔ 봉인 host.uma 검증 (단일/전체 1.01배 · cell_A 단독 모순 · a_conv_A 단독 · 무힌트 좌표 · DFT↔UMA 혼용 · CLI readout)
        def _fz_uma_fwd(g_src, scale_mult=1.0, roles=None, *, set_cell=True, set_a=True, scale_pos=True):
            _w = copy.deepcopy(g_src)
            _rset = set(G0_FORWARD_ROLES) if roles is None else set(roles)
            for _rr in _w['forces']:
                if _rr['set'] == 'forward':
                    _sc_this = _fw_uscale * (scale_mult if _rr['role'] in _rset else 1.0)
                    if set_a:
                        _rr['a_conv_A'] = a * _sc_this
                    else:
                        _rr.pop('a_conv_A', None)
                    if set_cell:
                        _rr['cell_A'] = (_A_e4 * (3.0 * a / math.sqrt(2.0)) * _sc_this).tolist()
                    else:
                        _rr.pop('cell_A', None)
                    if scale_pos:
                        for _pk in ('positions', 'positions_uma', 'positions_dft'):
                            _rr[_pk] = np.asarray(_rr[_pk], float) * _sc_this
                elif _rr['set'] == 'reverse':
                    _rr['a_conv_A'] = a
                    _rr['cell_A'] = (_A_e4 * (3.0 * a / math.sqrt(2.0))).tolist()
            return _w

        _fz_good_g0 = _fz_uma_fwd(gi0)
        _fz_fwd_all101 = _fz_uma_fwd(gi0, 1.01)
        _fz_fwd_cui101 = _fz_uma_fwd(gi0, 1.01, roles=['CuI_cstar'])
        _fz_fwd_z4s101 = _fz_uma_fwd(gi0, 1.01, roles=['Zr4b_second'])
        _fz_fwd_cell_only_conflict = copy.deepcopy(_fz_good_g0)
        next(r_ for r_ in _fz_fwd_cell_only_conflict['forces'] if r_['role'] == 'CuI_cstar')['cell_A'] = (
            _A_e4 * (3.0 * a / math.sqrt(2.0)) * _fw_uscale * 1.01
        ).tolist()
        _fz_fwd_cell_only_noa = copy.deepcopy(_fz_fwd_cell_only_conflict)
        next(r_ for r_ in _fz_fwd_cell_only_noa['forces'] if r_['role'] == 'CuI_cstar').pop('a_conv_A', None)
        _fz_fwd_a_only_nocell = copy.deepcopy(_fz_good_g0)
        _r_aonly = next(r_ for r_ in _fz_fwd_a_only_nocell['forces'] if r_['role'] == 'CuI_cstar')
        _r_aonly.pop('cell_A', None)
        _r_aonly['a_conv_A'] = a * _fw_uscale * 1.01
        _fz_fwd_pos_only_nohint = copy.deepcopy(_fz_good_g0)
        _r_ponly = next(r_ for r_ in _fz_fwd_pos_only_nohint['forces'] if r_['role'] == 'CuI_cstar')
        _r_ponly.pop('cell_A', None)
        _r_ponly.pop('a_conv_A', None)
        for _pk in ('positions', 'positions_uma', 'positions_dft'):
            _r_ponly[_pk] = np.asarray(_r_ponly[_pk], float) * 1.01
        _fz_fwd_dft_swap = copy.deepcopy(_fz_good_g0)
        _r_dsw = next(r_ for r_ in _fz_fwd_dft_swap['forces'] if r_['role'] == 'undoped')
        _r_dsw['a_conv_A'] = a
        _r_dsw['cell_A'] = (_A_e4 * (3.0 * a / math.sqrt(2.0))).tolist()

        def _fz_cli_ro(tag_r, g0_obj):
            _rf = os.path.join(td_cli, f'fz_ro_{tag_r}.json')
            _of = os.path.join(td_cli, f'fz_out_{tag_r}.json')
            _dump({'manifest_sha256': sha, 'g0': g0_obj, 'g1': _g1_cli_pass}, _rf)
            _cp = _sp.run([sys.executable, os.path.abspath(__file__), 'readout', '--manifest', mf_ro, '--results', _rf, '--out', _of],
                          capture_output=True, text=True)
            return _cp.returncode, (_load(_of) if os.path.isfile(_of) else {})

        _rc_fz_ro_good, _out_fz_ro_good = _fz_cli_ro('good', _fz_good_g0)
        _rc_fz_ro_f101, _out_fz_ro_f101 = _fz_cli_ro('f101', _fz_fwd_all101)
        _rc_fz_ro_cui101, _out_fz_ro_cui101 = _fz_cli_ro('cui101', _fz_fwd_cui101)
        chk(gate_g0(_fz_good_g0, DEC, manifest=sealed)['pass'] is True
            and gate_g0(_fz_fwd_all101, DEC, manifest=sealed)['pass'] is False
            and gate_g0(_fz_fwd_cui101, DEC, manifest=sealed)['pass'] is False
            and gate_g0(_fz_fwd_z4s101, DEC, manifest=sealed)['pass'] is False
            and gate_g0(_fz_fwd_cell_only_conflict, DEC, manifest=sealed)['pass'] is False
            and gate_g0(_fz_fwd_cell_only_conflict, DEC)['pass'] is False
            and gate_g0(_fz_fwd_cell_only_noa, DEC, manifest=sealed)['pass'] is False
            and gate_g0(_fz_fwd_a_only_nocell, DEC, manifest=sealed)['pass'] is False
            and gate_g0(_fz_fwd_a_only_nocell, DEC, host_dft=sealed['host']['dft'], host_uma=sealed['host']['uma'], require_cell=False)['pass'] is False
            and gate_g0(_fz_fwd_pos_only_nohint, DEC, manifest=sealed)['pass'] is False
            and gate_g0(_fz_fwd_dft_swap, DEC, manifest=sealed)['pass'] is False
            and _rc_fz_ro_good == 0 and _out_fz_ro_good.get('G0', {}).get('pass') is True and _out_fz_ro_good.get('G1', {}).get('state') == 'pass'
            and _rc_fz_ro_f101 == 0 and _out_fz_ro_f101.get('G0', {}).get('pass') is False and _out_fz_ro_f101.get('G1', {}).get('state') == 'not_evaluated'
            and _rc_fz_ro_cui101 == 0 and _out_fz_ro_cui101.get('G0', {}).get('pass') is False and _out_fz_ro_cui101.get('G1', {}).get('state') == 'not_evaluated',
            'FZ P0-2: 순방향 11역할 봉인 host.uma 대조(cell_A·a_conv_A·좌표추정·cell_A↔a_conv_A 모순·DFT 혼용) 및 CLI readout G0/G1 차단')

        # FZ P1 + P2-2: E3 선택행 원값 직접 십진 판정(경계 반올림 보류) + 중첩 hop_id dict 대칭 정규화
        def _fz_e3_case(base_g, raw_v, sum_v, dft_v=0.6):
            _w = copy.deepcopy(base_g)
            _e3z = _w['E3_escape']['Zr']
            if 'uma_escape_hops' in _e3z:
                _e3z['uma_escape_hops'][0]['uma'] = ok(raw_v, 'eV')
            else:
                _ep_zi = _inspect_g0_endpoint(_w, 'NEB_Zr_initial', _cell(3))
                _ep_zf = _inspect_g0_endpoint(_w, 'NEB_Zr_final', _cell(3))
                _hi0 = _validate_g0_escape_hop(_ep_zi, _ep_zf, _cell(3), DEC['D04'], 'NEB_Zr')
                _e3z['uma_escape_hops'] = [{
                    'from': _hi0['from'], 'to': _hi0['to'],
                    'initial_geometry_hash': _ep_zi['gh'],
                    'final_geometry_hash': _ep_zf['gh'],
                    'uma': ok(raw_v, 'eV'),
                }]
            _e3z['uma'] = ok(sum_v, 'eV')
            _e3z['dft'] = ok(dft_v, 'eV')
            return _w

        _fz_e3_at_1 = _fz_e3_case(_fz_good_g0, 0.5, 0.5)
        _fz_e3_rec_1 = _fz_e3_case(_fz_good_g0, 0.4999999996, 0.4999999996)
        _fz_e3_rnd_1 = _fz_e3_case(_fz_good_g0, 0.4999999996, 0.5)
        _fz_e3_rnd_m = _fz_e3_case(_fq_low4b_4bneb, 0.4999999996, 0.5)
        _fz_e3_ulp_m = _fz_e3_case(_fq_low4b_4bneb, math.nextafter(0.5, -math.inf), 0.5)
        _fz_e3_rev_m = _fz_e3_case(_fq_low4b_4bneb, 0.5, 0.4999999996)
        _rc_fz_e3_at, _out_fz_e3_at = _fz_cli_ro('e3_at', _fz_e3_at_1)
        _rc_fz_e3_rnd, _out_fz_e3_rnd = _fz_cli_ro('e3_rnd', _fz_e3_rnd_1)

        # Nested hop_id symmetry equivalence (CuI 8c & Zr 4b) vs genuinely conflicting nested hop_id
        _fz_nest_cui_ok = copy.deepcopy(gi0)
        _fz_nest_cui_ok['E3_escape']['CuI']['hop_id'] = {'from': 28, 'to': 6, 'from_site': 28, 'to_site': 7}
        _fz_nest_cui_bad = copy.deepcopy(gi0)
        _fz_nest_cui_bad['E3_escape']['CuI']['hop_id'] = {'from': 28, 'to': 6, 'from_site': 28, 'to_site': 1}
        _fz_nest_4b_ok = copy.deepcopy(_fq_low4b_4bneb)
        _ep_4b_i = _inspect_g0_endpoint(_fz_nest_4b_ok, 'NEB_Zr_initial', _cell(3))
        _ep_4b_f = _inspect_g0_endpoint(_fz_nest_4b_ok, 'NEB_Zr_final', _cell(3))
        _oi_4b = _ep_4b_i['orb']
        _fm_4b = _oi_4b['fam']
        _st_4b = _fm_4b.config_stabilizer(_oi_4b['x'], _oi_4b['v'])
        _h4b = _validate_g0_escape_hop(_ep_4b_i, _ep_4b_f, _cell(3), DEC['D04'], 'NEB_Zr')
        _pairs_4b = sorted({(int(_fm_4b.pLi[g_][_h4b['from']]), int(_fm_4b.pLi[g_][_h4b['to']])) for g_ in _st_4b})
        if len(_pairs_4b) >= 2:
            _fz_nest_4b_ok['E3_escape']['Zr']['hop_id'] = {
                'from': _pairs_4b[0][0], 'to': _pairs_4b[0][1],
                'from_site': _pairs_4b[1][0], 'to_site': _pairs_4b[1][1],
            }
        _fz_nest_empty = copy.deepcopy(gi0)
        _fz_nest_empty['E3_escape']['CuI']['hop_id'] = {}
        chk(gate_g0(_fz_e3_at_1, DEC, manifest=sealed)['pass'] is True
            and gate_g0(_fz_e3_rec_1, DEC, manifest=sealed)['criteria']['6']['passed'] is False
            and gate_g0(_fz_e3_rnd_1, DEC, manifest=sealed)['criteria']['6']['passed'] is None
            and gate_g0(_fz_e3_rnd_m, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fz_e3_ulp_m, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fz_e3_rev_m, DEC)['criteria']['6']['passed'] is None
            and _rc_fz_e3_at == 0 and _out_fz_e3_at.get('G0', {}).get('pass') is True and _out_fz_e3_at.get('G1', {}).get('state') == 'pass'
            and _rc_fz_e3_rnd == 0 and _out_fz_e3_rnd.get('G0', {}).get('pass') is False and _out_fz_e3_rnd.get('G1', {}).get('state') == 'not_evaluated'
            and len(_pairs_4b) >= 2
            and gate_g0(_fz_nest_cui_ok, DEC)['pass'] is True
            and gate_g0(_fz_nest_4b_ok, DEC)['pass'] is True
            and gate_g0(_fz_nest_cui_bad, DEC)['criteria']['6']['passed'] is None
            and gate_g0(_fz_nest_empty, DEC)['criteria']['6']['passed'] is None,
            'FZ P1/P2-2: E3 선택행 원값 십진 판정 및 경계 반올림 보류(단일·다중·CLI) + 중첩 hop_id dict 대칭 정규화 및 모순 거부')

        # ── GC R9 회귀 검증 (P0 · P1 · P2 · P3) ────────────────────────────────────────────────────
        # GC P0: 공식/봉인 판독 힘 행 cell_A 필수(누락·a_conv_A 단독 보류) · 비정방 셀 거부 · 봉인 셀 최소 이미지 주기 동등성(shift == shift_image)
        _gc_c3 = _cell(3)
        _gc_ua = sealed['host']['uma']['a_conv_A']
        _gc_da = sealed['host']['dft']['a_conv_A']
        _gc_A_uma = _gc_c3.L * (_gc_ua / 4.0)
        _gc_base = copy.deepcopy(_fz_good_g0)

        def _gc_mut_row(g_src, role_k, *, stretch=(1.0, 1.0, 1.0), fields='both', shift_8c=0.0, image_4a=False):
            _w = copy.deepcopy(g_src)
            _rr = next(r_ for r_ in _w['forces'] if r_['role'] == role_k)
            _ref_a = _gc_ua if _rr['set'] == 'forward' else _gc_da
            _st = np.asarray(stretch, float)
            _axes = _gc_c3.L * (_ref_a / 4.0) * _st
            _pos = np.asarray(_rr['positions_dft'], float) * _st
            if shift_8c:
                _D = np.zeros_like(_pos)
                for _ii, (_sk, _sj) in enumerate(_rr['smap']):
                    if _sk == '8c':
                        _D[_ii] = shift_8c if _sj < _gc_c3.n_s else -shift_8c
                _pos = _pos + _D
            if image_4a:
                _pos[[_ii for _ii, (_sk, _) in enumerate(_rr['smap']) if _sk == '4a']] += _axes[0]
            for _pk in ('positions', 'positions_uma', 'positions_dft'):
                _rr[_pk] = _pos.copy()
            _rr.pop('a_conv_A', None)
            _rr.pop('cell_A', None)
            if fields in ('a', 'both'):
                _rr['a_conv_A'] = float(_ref_a * _st[0])
            if fields in ('cell', 'both'):
                _rr['cell_A'] = _axes.tolist()
            return _w

        _gc_fwd_dft_none = _gc_mut_row(_gc_base, 'CuI_cstar', stretch=(_gc_da / _gc_ua,) * 3, fields='none')
        _gc_fwd_100_aonly = _gc_mut_row(_gc_base, 'CuI_cstar', stretch=(1.0, 1.0, 1.0), fields='a')
        _gc_fwd_100_pnone = _gc_mut_row(_gc_base, 'undoped', stretch=(1.0, 1.0, 1.0), fields='none', image_4a=True)
        _gc_deform = (1.05, math.sqrt(2.0 - 1.05 ** 2), 1.0)
        _gc_fwd_nc_cell = _gc_mut_row(_gc_base, 'CuI_cstar', stretch=_gc_deform, fields='cell')
        _gc_fwd_nc_none = _gc_mut_row(_gc_base, 'CuI_cstar', stretch=_gc_deform, fields='none')
        _gc_rev_101_none = _gc_mut_row(_gc_base, 'NEB_Zr_final', stretch=(1.01, 1.01, 1.01), fields='none')
        _gc_shift = _gc_mut_row(_gc_base, 'CuI_cstar', shift_8c=0.03, image_4a=False)
        _gc_shift_img = _gc_mut_row(_gc_base, 'CuI_cstar', shift_8c=0.03, image_4a=True)
        _gc_r_sh = next(r_ for r_ in _gc_shift['forces'] if r_['role'] == 'CuI_cstar')
        _gc_r_si = next(r_ for r_ in _gc_shift_img['forces'] if r_['role'] == 'CuI_cstar')
        _gc_pos_far = np.asarray(_gc_r_sh['positions_dft'], float).copy()
        _gc_pos_far[[_ii for _ii, (_sk, _) in enumerate(_gc_r_sh['smap']) if _sk == '4a']] += 2.0 * _gc_A_uma[0]
        _gc_est_sh_mic = _estimate_a_conv_from_smap(_gc_r_sh['positions_dft'], _gc_r_sh['smap'], _gc_c3, cell_A=_gc_A_uma)
        _gc_est_si_mic = _estimate_a_conv_from_smap(_gc_pos_far, _gc_r_sh['smap'], _gc_c3, cell_A=_gc_A_uma)
        _gc_est_si_nocell = _estimate_a_conv_from_smap(_gc_pos_far, _gc_r_sh['smap'], _gc_c3)
        _gc_g0_sh = gate_g0(_gc_shift, DEC, manifest=sealed)
        _gc_g0_si = gate_g0(_gc_shift_img, DEC, manifest=sealed)
        _rc_gc_sh, _out_gc_sh = _fz_cli_ro('gc_shift', _gc_shift)
        _rc_gc_si, _out_gc_si = _fz_cli_ro('gc_shift_img', _gc_shift_img)
        _rc_gc_none, _out_gc_none = _fz_cli_ro('gc_dft_none', _gc_fwd_dft_none)
        _rc_gc_rnone, _out_gc_rnone = _fz_cli_ro('gc_rev_none', _gc_rev_101_none)
        chk(gate_g0(_gc_fwd_dft_none, DEC, manifest=sealed)['criteria']['2']['passed'] is None
            and gate_g0(_gc_fwd_100_aonly, DEC, manifest=sealed)['criteria']['2']['passed'] is None
            and gate_g0(_gc_fwd_100_pnone, DEC, manifest=sealed)['criteria']['2']['passed'] is None
            and gate_g0(_gc_fwd_nc_cell, DEC, manifest=sealed)['criteria']['2']['passed'] is None
            and gate_g0(_gc_fwd_nc_cell, DEC)['criteria']['2']['passed'] is None
            and gate_g0(_gc_fwd_nc_none, DEC, manifest=sealed)['criteria']['2']['passed'] is None
            and gate_g0(_gc_rev_101_none, DEC, manifest=sealed)['criteria']['2']['passed'] is None
            and _gc_g0_sh['pass'] is True and _gc_g0_si['pass'] is True
            and _gc_g0_sh['criteria']['2']['passed'] is True and _gc_g0_si['criteria']['2']['passed'] is True
            and _rc_gc_sh == 0 and _out_gc_sh.get('G0', {}).get('pass') is True and _out_gc_sh.get('G1', {}).get('state') == 'pass'
            and _rc_gc_si == 0 and _out_gc_si.get('G0', {}).get('pass') is True and _out_gc_si.get('G1', {}).get('state') == 'pass'
            and _rc_gc_none == 0 and _out_gc_none.get('G0', {}).get('pass') is False and _out_gc_none.get('G1', {}).get('state') == 'not_evaluated'
            and _rc_gc_rnone == 0 and _out_gc_rnone.get('G0', {}).get('pass') is False and _out_gc_rnone.get('G1', {}).get('state') == 'not_evaluated'
            and _gc_est_sh_mic is not None and _gc_est_si_mic is not None and abs(_gc_est_sh_mic - _gc_est_si_mic) < 1e-12
            and _gc_est_si_nocell is None,
            'GC P0: 공식/봉인 힘 행 cell_A 필수(누락·a_conv_A 단독·비정방·역방향 누락 보류) + 봉인 셀 최소 이미지 주기 동등성(shift==shift_image)')

        # GC P1: E3 원문 JSON 숫자 토큰 Decimal 정밀도 보존 (17자리 및 35자리 경계 초과 차단)
        _gc_e3_tmpl_g0 = copy.deepcopy(_fz_e3_at_1)
        _gc_e3_z = _gc_e3_tmpl_g0['E3_escape']['Zr']
        _gc_e3_z['uma_escape_hops'][0]['uma'] = dict(ok(0.5, 'eV'), value='GC_RAW_TOK')
        _gc_e3_z['uma'] = dict(ok(0.5, 'eV'), value='GC_SUM_TOK')
        _gc_e3_z['dft'] = dict(ok(0.6, 'eV'), value='GC_DFT_TOK')
        _gc_e3_tmpl_p = os.path.join(td_cli, 'gc_e3_tmpl.json')
        _dump({'manifest_sha256': sha, 'g0': _gc_e3_tmpl_g0, 'g1': _g1_cli_pass}, _gc_e3_tmpl_p)
        with open(_gc_e3_tmpl_p, encoding='utf-8') as _tfh:
            _gc_e3_tmpl_txt = _tfh.read()

        def _gc_e3_wire(tag_, raw_s, sum_s, dft_s):
            _in_p = os.path.join(td_cli, f'gc_e3_{tag_}_in.json')
            _out_p = os.path.join(td_cli, f'gc_e3_{tag_}_out.json')
            _wire = _gc_e3_tmpl_txt.replace('"GC_RAW_TOK"', raw_s).replace('"GC_SUM_TOK"', sum_s).replace('"GC_DFT_TOK"', dft_s)
            with open(_in_p, 'w', encoding='utf-8') as _wfh:
                _wfh.write(_wire)
            _cp = _sp.run([sys.executable, os.path.abspath(__file__), 'readout', '--manifest', mf_ro, '--results', _in_p, '--out', _out_p],
                          capture_output=True, text=True)
            return _cp.returncode, (_load(_out_p) if os.path.isfile(_out_p) else {})

        _gc_e3_cases = [
            ('at', '0.5', '0.5', '0.6', True, True),
            ('lower_json_raw', '0.49999999999999999', '0.5', '0.6', None, False),
            ('lower_json_both', '0.49999999999999999', '0.49999999999999999', '0.6', False, False),
            ('upper_json_raw', '0.50000000000000001', '0.5', '0.4', None, False),
            ('lower_json_summary', '0.5', '0.49999999999999999', '0.6', None, False),
            ('lower_json_dft', '0.5', '0.5', '0.60000000000000001', False, False),
            ('g17', '0.29999999999999999', '0.3', '0.40000000000000002', False, False),
            ('prec35', '0.49999999999999999999999999999999999', '0.5', '0.6', None, False),
        ]
        _gc_e3_ok = True
        for _tag_e, _rs, _ss, _ds, _exp_c6, _exp_g0 in _gc_e3_cases:
            _rc_e, _ro_e = _gc_e3_wire(_tag_e, _rs, _ss, _ds)
            if (_rc_e != 0 or _ro_e.get('G0', {}).get('criteria', {}).get('6', {}).get('passed') is not _exp_c6
                    or _ro_e.get('G0', {}).get('pass') is not _exp_g0):
                _gc_e3_ok = False
        chk(_gc_e3_ok and _num(Decimal('0.49999999999999999')) and not _num(Decimal('NaN')),
            'GC P1: E3 원문 JSON Decimal 정밀도 보존(17자리·35자리 경계 등호 통과/초과 차단)')

        # GC P2 + P3: MP selected 핵심 필드(theoretical·formula_pretty·energy_above_hull·xyz_file) 누락 거부 + _dump OSError 시 원본 보존
        _gc_snap_base = copy.deepcopy(_snap_xyz)
        _gc_snap_base['what'] = '껍질 LP 후보상 (dissolution_energy.py shell-fetch)'
        for _cs_k, _ent_v in _gc_snap_base['chemsys'].items():
            for _sd_x in _ent_v['selected']:
                _sd_x['xyz_file'] = f"{_sd_x['formula_pretty']}__{_sd_x['material_id']}.extxyz"
        _rc_gc_mp_ok, _, _, _ = _fw_mp_run('gc_mp_ok', _gc_snap_base)
        _gc_mp_miss_ok = True
        for _mk in ('theoretical', 'formula_pretty', 'energy_above_hull', 'xyz_file'):
            _sn_m = copy.deepcopy(_gc_snap_base)
            del next(z_ for z_ in _sn_m['chemsys']['Cu-I-Li-S']['selected'] if z_['material_id'] == 'mp-201')[_mk]
            _rc_m, _m_m, _raw_m, _unch_m = _fw_mp_run(f'gc_no_{_mk}', _sn_m)
            if not (_rc_m == 2 and _unch_m and raises(lambda _mm=_m_m, _rr=_raw_m: seal_manifest(_mm, shell_manifest=_rr), ReadoutRefused)):
                _gc_mp_miss_ok = False
        _gc_atom_dir = os.path.join(td_cli, 'gc_atomic_dump')
        os.makedirs(_gc_atom_dir, exist_ok=True)
        _gc_atom_p = os.path.join(_gc_atom_dir, 'target.json')
        _dump({'keep': 'original', 'v': 1}, _gc_atom_p)
        with open(_gc_atom_p, 'rb') as _afh:
            _gc_before_b = _afh.read()
        _orig_jdump = json.dump

        def _boom_dump(*_args, **_kwargs):
            raise OSError('simulated write interruption')

        _gc_dump_exc = False
        try:
            json.dump = _boom_dump
            try:
                _dump({'keep': 'corrupted'}, _gc_atom_p)
            except OSError:
                _gc_dump_exc = True
        finally:
            json.dump = _orig_jdump
        with open(_gc_atom_p, 'rb') as _afh2:
            _gc_after_b = _afh2.read()
        _gc_left_tmps = [fn_ for fn_ in os.listdir(_gc_atom_dir) if fn_.startswith('.tmp_li2s_')]
        chk(_rc_gc_mp_ok == 0 and _gc_mp_miss_ok
            and _gc_dump_exc and _gc_after_b == _gc_before_b and _gc_left_tmps == [],
            'GC P2/P3: selected 필수 필드(theoretical·formula_pretty·energy_above_hull·xyz_file) 누락 거부 + _dump 중단 시 원본 보존 및 임시파일 정리')

        # ── GF R10 회귀 검증 (P1 · P2 · P3) ────────────────────────────────────────────────────
        # GF P1: _dec_sub 0 피연산자 무반올림 정밀도 보존(29+ 자리) + E3 원문 JSON CLI 대조
        from fractions import Fraction as _Frac
        _gf_z_exact = True
        for _dg in (1, 17, 28, 29, 35, 67, 100):
            for _sg in ('', '-'):
                for _tk in ('1' + '0' * (_dg - 1), '9' * _dg, '1' + '0' * max(0, _dg - 2) + '1'):
                    _da = Decimal(_sg + _tk + 'e-' + str(len(_tk)))
                    for _zb in (0, Decimal('0.0'), Decimal('-0.0000')):
                        if _Frac(_dec_sub(_da, _zb)) != _Frac(_da) - _Frac(_zb):
                            _gf_z_exact = False
                        if _Frac(_dec_sub(_zb, _da)) != _Frac(_zb) - _Frac(_da):
                            _gf_z_exact = False
        _gf_above = '0.1' + '0' * 27 + '1'
        _gf_below = '0.0' + '9' * 28
        _gf_e3_cases = [
            ('gf_at_zero', '0', '0.0', '0.10', True, True),
            ('gf_under29_zero_dft', _gf_below, _gf_below, '0', True, True),
            ('gf_over29_zero_uma', '0.0', '0.0', _gf_above, False, False),
            ('gf_over29_zero_dft', _gf_above, _gf_above, '0', False, False),
            ('gf_over29_zero_row', _gf_above, '0.1', '0.0', None, False),
            ('gf_over29_zero_sum', '0.1', _gf_above, '-0.0', None, False),
            ('gf_over29_zero_exp', '0', '0', '1.' + '0' * 27 + '1e-1', False, False),
        ]
        _gf_e3_ok = True
        for _tag_g, _rs_g, _ss_g, _ds_g, _exp_c6_g, _exp_g0_g in _gf_e3_cases:
            _rc_g, _ro_g = _gc_e3_wire(_tag_g, _rs_g, _ss_g, _ds_g)
            if (_rc_g != 0 or _ro_g.get('G0', {}).get('criteria', {}).get('6', {}).get('passed') is not _exp_c6_g
                    or _ro_g.get('G0', {}).get('pass') is not _exp_g0_g):
                _gf_e3_ok = False
        chk(_gf_z_exact and _gf_e3_ok,
            'GF P1: _dec_sub 0 피연산자 무반올림 정밀도 보존(29+·67·100자리) 및 E3 원문 CLI 경계 차단')

        # GF P2: what 부재 혼합 계 xyz_file 누락 차단(전면 무 xyz_file 레거시 허용) + 봉인 manifest 시 require_cell=False 우회 차단
        _gf_mixed = copy.deepcopy(_gc_snap_base)
        _gf_mixed.pop('what', None)
        for _sd_mx in _gf_mixed['chemsys']['Cu-I-Li-S']['selected']:
            _sd_mx.pop('xyz_file', None)
        _rc_gf_mixed, _m_gf_mixed, _raw_gf_mixed, _unch_gf_mixed = _fw_mp_run('gf_mixed_groups', _gf_mixed)
        _gf_legacy = copy.deepcopy(_gc_snap_base)
        _gf_legacy.pop('what', None)
        for _ent_lg in _gf_legacy['chemsys'].values():
            for _sd_lg in _ent_lg['selected']:
                _sd_lg.pop('xyz_file', None)
        _rc_gf_legacy, _m_gf_legacy, _raw_gf_legacy, _ = _fw_mp_run('gf_legacy_no_xyz', _gf_legacy)
        _gf_fwd_nocell_ok_a = _gc_mut_row(_gc_base, 'CuI_cstar', stretch=(1.0, 1.0, 1.0), fields='a')
        _gf_rev_nocell_ok_a = _gc_mut_row(_gc_base, 'NEB_Zr_final', stretch=(1.0, 1.0, 1.0), fields='a')
        _gf_fwd_ovr = gate_g0(_gf_fwd_nocell_ok_a, DEC, manifest=sealed, require_cell=False)
        _gf_rev_ovr = gate_g0(_gf_rev_nocell_ok_a, DEC, manifest=sealed, require_cell=False)
        chk(_rc_gf_mixed == 2 and _unch_gf_mixed
            and raises(lambda: seal_manifest(_m_gf_mixed, shell_manifest=_raw_gf_mixed), ReadoutRefused)
            and _rc_gf_legacy == 0
            and bool(verify_sealed(seal_manifest(_m_gf_legacy, shell_manifest=_raw_gf_legacy), shell_manifest=_raw_gf_legacy))
            and _gf_fwd_ovr['pass'] is False and _gf_fwd_ovr['criteria']['2']['passed'] is None
            and _gf_rev_ovr['pass'] is False and _gf_rev_ovr['criteria']['2']['passed'] is None,
            'GF P2: what 부재 혼합 계 xyz_file 누락 차단(레거시 무 xyz_file 허용) + 봉인 manifest 시 require_cell=False 우회 차단')

        # GF P3: _dump fsync 실제 I/O 오류(EIO·ENOSPC) 전파·원본 보존·임시파일 정리 + 비지원 파일시스템(EINVAL) 허용
        _gf_fs_ok = True
        _orig_fsync = os.fsync
        for _err_code in (errno.EIO, errno.ENOSPC):
            _gf_fp = os.path.join(_gc_atom_dir, f'fsync_{_err_code}.json')
            _dump({'keep': 'fsync_orig', 'code': _err_code}, _gf_fp)
            with open(_gf_fp, 'rb') as _ffh:
                _gf_fb_before = _ffh.read()
            _gf_raised = False
            try:
                def _boom_fsync(_fd, _ec=_err_code):
                    raise OSError(_ec, 'synthetic fsync I/O fault')
                os.fsync = _boom_fsync
                try:
                    _dump({'keep': 'corrupted'}, _gf_fp)
                except OSError:
                    _gf_raised = True
            finally:
                os.fsync = _orig_fsync
            with open(_gf_fp, 'rb') as _ffh2:
                _gf_fb_after = _ffh2.read()
            _gf_tmps = [fn_ for fn_ in os.listdir(_gc_atom_dir) if fn_.startswith('.tmp_li2s_')]
            if not (_gf_raised and _gf_fb_after == _gf_fb_before and _gf_tmps == []):
                _gf_fs_ok = False
        _gf_einval_p = os.path.join(_gc_atom_dir, 'fsync_einval.json')
        _dump({'v': 1}, _gf_einval_p)
        _gf_einval_ok = False
        try:
            def _einval_fsync(_fd):
                raise OSError(errno.EINVAL, 'unsupported fsync')
            os.fsync = _einval_fsync
            try:
                _dump({'v': 2}, _gf_einval_p)
                _gf_einval_ok = (_load(_gf_einval_p) == {'v': 2})
            except OSError:
                _gf_einval_ok = False
        finally:
            os.fsync = _orig_fsync
        _gf_einval_tmps = [fn_ for fn_ in os.listdir(_gc_atom_dir) if fn_.startswith('.tmp_li2s_')]
        chk(_gf_fs_ok and _gf_einval_ok and _gf_einval_tmps == [],
            'GF P3: _dump fsync 실제 I/O 오류(EIO·ENOSPC) 전파 및 원본 보존·임시파일 정리 + EINVAL 비지원 허용')
    print(f'selftest: {sum(ok_)}/{len(ok_)}')
    return 0 if all(ok_) else 1


def _filled_fixture(m):
    """selftest 용으로 기계 칸을 가짜로 채운 사본 (판독용 아님)."""
    mm = copy.deepcopy(m)
    mm['software'].update({'fairchem': '0.0-test', 'qe': '7.4.1', 'ase': '3.30.0', 'pymatgen': '0-test'})
    mm['software']['uma_checkpoint'].update({'file': '/x/uma.pt', 'sha256': 'a' * 64})
    for e, info in mm['pseudopotentials']['files'].items():
        info['file'] = info.get('expected_file') or f'{e.lower()}_pbe_v1.4.uspp.F.UPF'
        info['sha256'] = info.get('expected_sha256') or hashlib.sha256(f'fixture-pp-{e}'.encode('utf-8')).hexdigest()
    import dissolution_energy as _DE_fix
    _fix_all_els = sorted({el_ for c_ in mm['mp_snapshot']['chemsys'] for el_ in c_.split('-')})
    _fix_entries = {}
    for _c in mm['mp_snapshot']['chemsys']:
        _els_c = _c.split('-')
        _c_docs = [{'material_id': f'mp-el-{i_}', 'formula_pretty': el_, 'energy_above_hull': 0.0,
                    'theoretical': False, 'deprecated': False}
                   for i_, el_ in enumerate(_fix_all_els, 1) if el_ in _els_c]
        _c_docs.append({'material_id': 'mp-1', 'formula_pretty': 'Li2S', 'energy_above_hull': 0.0,
                        'theoretical': False, 'deprecated': False})
        _c_ids = [d_['material_id'] for d_ in _c_docs]
        _fix_entries[_c] = {'all': list(_c_ids), 'selected': list(_c_ids), 'docs': _c_docs,
                            'subsystems': _DE_fix.chemsys_subsystems(_els_c), 'n_docs': len(_c_docs)}
    mm['mp_snapshot'].update({'query_date': '2026-12-09', 'db_version': 'test', 'manifest_shell_sha256': 'c' * 64,
                              'entries': _fix_entries,
                              'id_migration_note': 'test'})
    prim_ = [[0, 2.85, 2.85], [2.85, 0, 2.85], [2.85, 2.85, 0]]
    v_prim_ = host_prim_volume(prim_)
    fr_ = [0.94, 0.96, 0.98, 1.0, 1.02, 1.04, 1.06]
    vols_ = [round(v_prim_ * f, 6) for f in fr_]
    enes_ = [-10.0 + 0.5 * (f - 1.0) ** 2 for f in fr_]
    fit_ = fit_b0(vols_, enes_, expected_fractions=fr_, v_ref=v_prim_)
    mm['host']['uma'].update({'prim_cell_A': prim_, 'a_conv_A': O.a_conv_from_prim(prim_)})
    mm['uma_li2s_B0'].update({'volume_fractions': fr_, 'volumes_A3': vols_,
                              'energies_eV': enes_,
                              'B0_GPa': fit_['B0_GPa'], 'V0_A3': fit_['V0_A3']})
    for d in mm['open_decisions']:
        d['chosen'] = d['recommendation']
    return mm


def _g0_fixture():
    E = lambda v, u='eV/cell': ok(v, u)
    rng = np.random.default_rng(5)
    cell = _cell(3)
    a_conv = (4.0 * O.V_PRIM_DFT) ** (1.0 / 3.0)
    forces = []

    def _build_role_struct(role):
        if role == 'undoped':
            at, sm = O.build_atoms(O.Family(cell, '4a', 0), (), (), a_conv, 'S')
            return at, sm, [], []
        if role in ('Se_cstar', 'E4_Se'):
            at, sm = O.build_atoms(O.Family(cell, '4a', 0), (), (), a_conv, 'Se')
            return at, sm, [('4a', 0)], []
        if role.startswith('CuI_') or role in ('E4_CuI', 'NEB_CuI_initial', 'NEB_CuI_final'):
            fam = _fam_cached(cell, '8c', 1, True)
            cui_cstar_v = 28
            if role == 'CuI_released':
                v_site = O.far_site(fam, (13,), (cui_cstar_v,), cui_cstar_v)['site']
            elif role == 'CuI_second':
                far_cui = O.far_site(fam, (13,), (cui_cstar_v,), cui_cstar_v)['site']
                cstar_oid = fam.orbit_id((13,), (cui_cstar_v,))
                v_site = next(j for j in range(1, 54) if j not in (cui_cstar_v, far_cui) and fam.orbit_id((13,), (j,)) != cstar_oid)
            elif role == 'NEB_CuI_final':
                v_site = O.escape_hops(fam, (13,), (cui_cstar_v,), cu_i_escape='union')[0]['final']['V'][0]
            else:
                v_site = cui_cstar_v
            at, sm = O.build_atoms(fam, (13,), (v_site,), a_conv, 'Cu', anion='I')
            return at, sm, [('8c', 0), ('4a', 13)], [('8c', v_site)]
        if role.startswith('Zr8c_') or role in ('E4_Zr8c', 'NEB_Zr_initial', 'NEB_Zr_final'):
            fam = _fam_cached(cell, '8c', 3, False)
            zr8_cstar_v = (1, 2, 28)
            if role == 'Zr8c_released':
                vs = tuple(O.far_site(fam, (), zr8_cstar_v, 28)['released']['V'])
            elif role == 'Zr8c_second':
                cstar_oid = fam.orbit_id((), zr8_cstar_v)
                rel_oid = O.far_site(fam, (), zr8_cstar_v, 28)['released_orbit']
                j_sec = next(j for j in range(3, 54) if j != 28 and fam.orbit_id((), (1, 2, j)) not in (cstar_oid, rel_oid))
                vs = tuple(sorted((1, 2, j_sec)))
            elif role == 'NEB_Zr_final':
                vs = tuple(O.escape_hops(fam, (), zr8_cstar_v)[0]['final']['V'])
            else:
                vs = zr8_cstar_v
            at, sm = O.build_atoms(fam, (), vs, a_conv, 'Zr')
            return at, sm, [('8c', 0)], [('8c', i) for i in vs]
        if role.startswith('Zr4b_') or role == 'E4_Zr4b':
            fam = _fam_cached(cell, '4b', 4, False)
            zr4b_cstar_v = (0, 1, 3, 4)
            if role == 'Zr4b_released':
                vs = tuple(O.far_site(fam, (), zr4b_cstar_v, zr4b_cstar_v[0])['released']['V'])
            elif role == 'Zr4b_second':
                cstar_oid = fam.orbit_id((), zr4b_cstar_v)
                rel_oid = O.far_site(fam, (), zr4b_cstar_v, zr4b_cstar_v[0])['released_orbit']
                gram4 = fam.grammar_sites()
                j_sec = next(
                    j for j in gram4
                    if j not in zr4b_cstar_v[:3]
                    and fam.orbit_id((), tuple(sorted(zr4b_cstar_v[:3] + (j,)))) not in (cstar_oid, rel_oid)
                )
                vs = tuple(sorted(zr4b_cstar_v[:3] + (j_sec,)))
            else:
                vs = zr4b_cstar_v
            at, sm = O.build_atoms(fam, (), vs, a_conv, 'Zr')
            return at, sm, [('4b', 0)], [('8c', i) for i in vs]
        raise ValueError(f'알 수 없는 G0 역할: {role}')

    for set_name, role_list, scale_u, scale_d in (
        ('forward', G0_FORWARD_ROLES, 1.0, 1.08),
        ('reverse', G0_REVERSE_ROLES, 0.92, 1.0),
    ):
        for role in role_list:
            at, sm, dop_s, vac_s = _build_role_struct(role)
            syms_ = at.get_chemical_symbols()
            nat_ = len(syms_)
            F = rng.normal(0, 0.05, (nat_, 3))
            li = local_atoms(cell, sm, dop_s, vac_s, 'union')
            prefix = 'gh_fwd_' if set_name == 'forward' else 'gh_rev_'
            forces.append({'label': role, 'set': set_name, 'role': role, 'geometry_hash': f'{prefix}{role}',
                           'nat': nat_, 'a_conv_A': a_conv, 'cell_A': at.cell.array.tolist(),
                           'symbols': list(syms_), 'symbols_uma': list(syms_), 'symbols_dft': list(syms_),
                           'positions': at.positions.copy(), 'positions_uma': at.positions.copy(), 'positions_dft': at.positions.copy(),
                           'smap': list(sm), 'dopant_sites': list(dop_s), 'vacancy_sites': list(vac_s),
                           'unit': 'eV/Å', 'F_uma': F * scale_u, 'F_dft': F * scale_d,
                           'local_idx': li, 'local_mode': 'union'})
    return {
        'rel_energy_groups': {
            'CuI': [{'label': 'C*', 'state': 'CuI', 'role': 'cstar', 'geometry_hash': 'gh_fwd_CuI_cstar', 'uma': E(0.0), 'dft': E(0.0)},
                    {'label': '2nd', 'state': 'CuI', 'role': 'second', 'geometry_hash': 'gh_fwd_CuI_second', 'uma': E(0.10), 'dft': E(0.12)},
                    {'label': 'rel', 'state': 'CuI', 'role': 'released', 'geometry_hash': 'gh_fwd_CuI_released', 'uma': E(0.30), 'dft': E(0.26)}],
            'Zr': [{'label': '8c C*', 'state': '8c', 'role': 'cstar', 'geometry_hash': 'gh_fwd_Zr8c_cstar', 'uma': E(0.0), 'dft': E(0.0)},
                   {'label': '8c 2nd', 'state': '8c', 'role': 'second', 'geometry_hash': 'gh_fwd_Zr8c_second', 'uma': E(0.05), 'dft': E(0.07)},
                   {'label': '8c rel', 'state': '8c', 'role': 'released', 'geometry_hash': 'gh_fwd_Zr8c_released', 'uma': E(0.20), 'dft': E(0.15)},
                   {'label': '4b C*', 'state': '4b', 'role': 'cstar', 'geometry_hash': 'gh_fwd_Zr4b_cstar', 'uma': E(0.40), 'dft': E(0.45)},
                   {'label': '4b 2nd', 'state': '4b', 'role': 'second', 'geometry_hash': 'gh_fwd_Zr4b_second', 'uma': E(0.50), 'dft': E(0.52)},
                   {'label': '4b rel', 'state': '4b', 'role': 'released', 'geometry_hash': 'gh_fwd_Zr4b_released', 'uma': E(0.70), 'dft': E(0.66)}]},
        'forces': forces,
        'zr_8c_minus_4b': {'uma': E(-0.40), 'dft': E(-0.45)},
        'E2': {'CuI': {'uma': ok(-0.30, 'eV'), 'dft': ok(-0.26, 'eV')},
               'Zr8c': {'uma': ok(-0.20, 'eV'), 'dft': ok(-0.15, 'eV')},
               'Zr4b': {'uma': ok(-0.30, 'eV'), 'dft': ok(-0.21, 'eV')}},
        'E1_raw': {k: {'uma': ok(v, 'eV/cluster'), 'dft': ok(v + 0.05, 'eV/cluster')}
                   for k, v in (('Se', 0.05), ('CuI', 0.60), ('Zr8c', 1.10), ('Zr4b', 1.50))},
        'E3_escape': {
            'Zr': {'uma': ok(0.50, 'eV'), 'dft': ok(0.54, 'eV'), 'site': '8c',
                   'cstar_geometry_hash': 'gh_fwd_Zr8c_cstar',
                   'initial_geometry_hash': 'gh_rev_NEB_Zr_initial',
                   'final_geometry_hash': 'gh_rev_NEB_Zr_final'},
            'CuI': {'uma': ok(0.30, 'eV'), 'dft': ok(0.34, 'eV'),
                    'cstar_geometry_hash': 'gh_fwd_CuI_cstar',
                    'initial_geometry_hash': 'gh_rev_NEB_CuI_initial',
                    'final_geometry_hash': 'gh_rev_NEB_CuI_final'},
        },
    }


# ---------------------------------------------------------------- 명령
def _load(p, *, parse_float=None):
    with open(p, encoding='utf-8') as fh:
        if parse_float is not None:
            return json.load(fh, object_pairs_hook=_no_duplicate_keys, parse_float=parse_float)
        return json.load(fh, object_pairs_hook=_no_duplicate_keys)


def _apply_exact_e3_decimals(res, exact_res):
    """GC P1: JSON 원문 숫자 토큰의 Decimal 정밀도를 E3_escape 후보·요약·DFT 값에 손실 없이 보존한다."""
    if not isinstance(res, dict) or not isinstance(exact_res, dict):
        return res
    g0_r, g0_e = res.get('g0'), exact_res.get('g0')
    if not isinstance(g0_r, dict) or not isinstance(g0_e, dict):
        return res
    e3_r, e3_e = g0_r.get('E3_escape'), g0_e.get('E3_escape')
    if not isinstance(e3_r, dict) or not isinstance(e3_e, dict):
        return res

    def _copy_val(dst_tv, src_tv):
        if isinstance(dst_tv, dict) and isinstance(src_tv, dict) and 'value' in dst_tv and isinstance(src_tv.get('value'), Decimal):
            dst_tv['value'] = src_tv['value']

    for k, entry_r in e3_r.items():
        entry_e = e3_e.get(k)
        if not isinstance(entry_r, dict) or not isinstance(entry_e, dict):
            continue
        _copy_val(entry_r.get('uma'), entry_e.get('uma'))
        _copy_val(entry_r.get('dft'), entry_e.get('dft'))
        hops_r, hops_e = entry_r.get('uma_escape_hops'), entry_e.get('uma_escape_hops')
        if isinstance(hops_r, list) and isinstance(hops_e, list) and len(hops_r) == len(hops_e):
            for hr, he in zip(hops_r, hops_e):
                if isinstance(hr, dict) and isinstance(he, dict):
                    _copy_val(hr.get('uma'), he.get('uma'))
    return res


def _dump(obj, p):
    target = os.fspath(p)
    parent = os.path.dirname(os.path.abspath(target)) or '.'
    os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix='.tmp_li2s_', suffix='.json', dir=parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=1, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x))
            fh.flush()
            try:
                os.fsync(fh.fileno())
            except OSError as exc:
                if exc.errno not in (
                    errno.EINVAL, errno.EBADF, errno.EROFS,
                    getattr(errno, 'ENOTSUP', errno.EINVAL),
                    getattr(errno, 'EOPNOTSUPP', errno.EINVAL),
                ):
                    raise
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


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
        pm_ = sub_.add_parser(name)
        pm_.add_argument('--manifest', required=True)
        pm_.add_argument('--shell-manifest', help='원본 manifest_shell.json 대조(공식 봉인 시 필수)')
        pm_.add_argument('--pseudo-dir', help='실행용 PP 디렉터리 해시 대조(공식 봉인 시 필수)')
        pm_.add_argument('--official', action='store_true', help='공식 봉인 모드 (--shell-manifest · --pseudo-dir 필수)')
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
    try:
        m = _load(a.manifest) if getattr(a, 'manifest', None) else None
    except (OSError, ValueError) as e:
        print(f'⛔ 매니페스트 읽기 실패: {e}')
        return 3 if a.cmd == 'readout' else 2
    if a.cmd == 'manifest-check':
        if m.get('seal'):
            try:
                sha = verify_sealed(m, shell_manifest=a.shell_manifest, pseudo_dir=a.pseudo_dir, require_sources=a.official)
                print(f'봉인 검증 통과 ({sha})')
                return 0
            except ReadoutRefused as e:
                print(f'⛔ 봉인 검증 실패: {e}')
                return 2
        miss = manifest_missing(m, shell_manifest=a.shell_manifest, pseudo_dir=a.pseudo_dir, require_sources=a.official)
        print('봉인 가능' if not miss else '봉인 못 함:\n  ' + '\n  '.join(miss))
        return 0 if not miss else 2
    if a.cmd == 'manifest-seal':
        try:
            s = seal_manifest(m, shell_manifest=a.shell_manifest, pseudo_dir=a.pseudo_dir, require_sources=a.official)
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
        try:
            for k, v in _load(a.json).items():
                set_field(m, k, v)
        except (ReadoutRefused, KeyError, OSError, ValueError) as e:
            print(f'⛔ {e}')
            return 2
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
        try:
            dir_upfs = sorted(f for f in os.listdir(a.pseudo_dir) if f.lower().endswith('.upf'))
        except OSError:
            dir_upfs = []
        for e in STAGE0_PP_ELEMENTS:
            gbrv_hits = [fn for fn in dir_upfs
                         if re.match(rf'^{re.escape(e)}[._-]', fn, re.I) and re.search(BN.GBRV_NAME, fn)]
            if gbrv_hits:
                pool[e] = gbrv_hits[0]
            if e not in pool:
                sys.exit(f'⛔ {e} PP 가 {a.pseudo_dir} 에 없다')
            if '/' in pool[e] or '\\' in pool[e] or os.path.basename(pool[e]) != pool[e]:
                sys.exit(f'⛔ {e} PP 파일명({pool[e]!r})은 순수 파일명이어야 한다')
            set_field(m, f'pseudopotentials.files.{e}.file', pool[e])
            set_field(m, f'pseudopotentials.files.{e}.sha256', _sha256_file(os.path.join(a.pseudo_dir, pool[e])))
        _dump(m, a.manifest)
        bad = [x for x in manifest_missing(m, pseudo_dir=a.pseudo_dir) if x.startswith('PP')]
        print('PP 채움' + (f' ⛔ {bad}' if bad else ''))
        return 0 if not bad else 2
    if a.cmd == 'mp-fill':
        try:
            sm = _load(a.shell_manifest)
        except (OSError, ValueError) as e:
            print(f'⛔ mp-fill 파일 읽기 실패: {e}')
            return 2
        if not isinstance(sm, dict):
            print(f'⛔ mp-fill 원본 shell 파일이 JSON 객체(dict)가 아니다: {type(sm).__name__}')
            return 2
        if sm.get('window_eV_per_atom') != 0.10:
            sys.exit(f"⛔ shell-fetch 창 {sm.get('window_eV_per_atom')} ≠ 카드 0.10")
        if sm.get('missing'):
            sys.exit(f"⛔ shell-fetch 에 빠진 부분계가 있다: {sm['missing']}")
        m_cand = copy.deepcopy(m)
        try:
            if not isinstance(sm.get('chemsys'), dict):
                raise TypeError('shell-fetch chemsys 가 dict 가 아니다')
            entries_filled = {
                cs: {'all': [d['material_id'] for d in v['docs']],
                     'selected': [d['material_id'] for d in v['selected']],
                     'docs': [_mp_doc_record(d) for d in v['docs']],
                     **({'subsystems': list(v['subsystems'])} if isinstance(v.get('subsystems'), list) else {}),
                     **({'n_docs': v['n_docs']} if 'n_docs' in v else {})}
                for cs, v in sm['chemsys'].items()}
            raw_sha_fill = _sha256_file(a.shell_manifest)
            set_field(m_cand, 'mp_snapshot.query_date', sm.get('date'))
            set_field(m_cand, 'mp_snapshot.db_version', sm.get('mp_database_version'))
            set_field(m_cand, 'mp_snapshot.entries', entries_filled)
            set_field(m_cand, 'mp_snapshot.manifest_shell_sha256', raw_sha_fill)
            m_cand['mp_snapshot']['source_binding_sha256'] = _mp_snapshot_binding_digest(
                sm.get('date'), sm.get('mp_database_version'), raw_sha_fill, entries_filled,
            )
        except (ReadoutRefused, KeyError, TypeError, AttributeError) as e:
            print(f'⛔ mp-fill 거부: {e}')
            return 2
        bad = [x for x in manifest_missing(m_cand, shell_manifest=a.shell_manifest)
               if ('MP' in x or 'mp_snapshot' in x) and x != '빈 칸 mp_snapshot.id_migration_note']
        if bad:
            print('⛔ MP 채움 검증 실패: ' + ' · '.join(bad))
            return 2
        _dump(m_cand, a.manifest)
        print(f"MP {sm.get('mp_database_version')} · 계 {len(sm['chemsys'])} · ⚠ mp_snapshot.id_migration_note 는 id 옮김을 "
              f"확인한 뒤 manifest-set 으로 따로 채운다 (빈 칸이면 봉인 거부)")
        return 0
    if a.cmd == 'host-fill':
        try:
            cell3 = _load(a.prim_cell)
        except (OSError, ValueError) as e:
            print(f'⛔ host-fill 파일 읽기 실패: {e}')
            return 2
        set_field(m, 'host.uma.prim_cell_A', cell3)
        set_field(m, 'host.uma.a_conv_A', O.a_conv_from_prim(cell3))
        _dump(m, a.manifest)
        return 0
    if a.cmd == 'b0-fit':
        try:
            ev = _load(a.ev)
        except (OSError, ValueError) as e:
            print(f'⛔ b0-fit 파일 읽기 실패: {e}')
            return 2
        prim = _get(m, 'host.uma.prim_cell_A')
        if _empty(prim):
            print('⛔ host.uma.prim_cell_A 가 비어 있다 — host-fill 로 기준 호스트 셀을 먼저 채운다')
            return 2
        try:
            fr = b0_fractions(decisions_from_manifest(m))
            v_host = host_prim_volume(prim)
            r = fit_b0(ev['volumes_A3'], ev['energies_eV'], expected_fractions=fr, v_ref=v_host)
        except (OpenDecision, ValueError, KeyError) as e:
            print(f'⛔ b0-fit 거부: {e}')
            return 2
        for k, v in (('volume_fractions', [round(x, 6) for x in r['actual_volume_fractions']]),
                     ('volumes_A3', r['volumes_A3']), ('energies_eV', r['energies_eV']),
                     ('B0_GPa', r['B0_GPa']), ('V0_A3', r['V0_A3'])):
            set_field(m, f'uma_li2s_B0.{k}', v)
        _dump(m, a.manifest)
        print(f"UMA Li₂S B₀ {r['B0_GPa']:.2f} GPa · V₀ {r['V0_A3']:.3f} Å³")
        return 0
    if a.cmd == 'readout':
        try:
            with open(a.results, encoding='utf-8') as _rfh:
                _raw_txt = _rfh.read()
            raw_res = json.loads(_raw_txt, object_pairs_hook=_no_duplicate_keys)
            exact_res = json.loads(_raw_txt, object_pairs_hook=_no_duplicate_keys, parse_float=Decimal)
            _apply_exact_e3_decimals(raw_res, exact_res)
            res = _typed_tree(raw_res)
        except (OSError, ValueError) as e:
            print(f'⛔ 결과 파일 읽기 실패: {e}')
            return 3
        try:
            sha = require_readout(m, res)
        except ReadoutRefused as e:
            print(f'⛔ {e}')
            return 3
        dec = decisions_from_manifest(m)
        dft_host_m = _get(m, 'host.dft')
        uma_host_m = _get(m, 'host.uma')
        out = {'manifest_sha256': sha, 'date': date.today().isoformat()}
        out['G0'] = gate_g0(res.get('g0', {}), dec, host_dft=dft_host_m, host_uma=uma_host_m)
        g1in = res.get('g1') or {}
        out['G1'] = gate_g1(out['G0'], g1in.get('dgap_zr'), g1in.get('dgap_cui', failed('없음', 'eV')),
                            dgap_zr_alt=g1in.get('dgap_zr_alt'), zr_site_delta_eV=g1in.get('zr_site_delta_eV'),
                            dgap_zr_8c=g1in.get('dgap_zr_8c'), dgap_zr_4b=g1in.get('dgap_zr_4b'),
                            host_dft=dft_host_m,
                            manifest_sha256=sha)
        g4_src = res.get('g4') if 'g4' in res else (res.get('ranking') or {}).get('g4')
        if g4_src is not None:
            if isinstance(g4_src, dict) and 'small' in g4_src and 'big' in g4_src:
                try:
                    out['G4'] = gate_g4(g4_src['small'], g4_src['big'], dec)
                except (KeyError, TypeError, ValueError, TypedError, UnitMismatch, OpenDecision) as e:
                    out['G4'] = {'valid': False, 'error': str(e), 'exceeded': {}, 'redo_at_444': [], 'cannot_judge': ['g4_invalid']}
            else:
                out['G4'] = {'valid': False, 'error': 'G4 는 small(3×3×3) 과 big(4×4×4) 실자료 쌍을 모두 담아야 한다',
                             'exceeded': {}, 'redo_at_444': [], 'cannot_judge': ['g4_incomplete']}
        if res.get('ranking'):
            try:
                rk_in = res['ranking']
                gates = {
                    'g0': out['G0'], 'g1': out['G1'], 'g1_user_choice': rk_in.get('g1_user_choice'),
                    'g2_mode': g2_mode(rk_in['se_E1_corr'], dec),
                    'g2_user_decision': rk_in.get('g2_user_decision'),
                    'g4': out.get('G4'),
                    'g4_redo_completed': rk_in.get('g4_redo_completed', False),
                    'g4_redo_items': rk_in.get('g4_redo_items'),
                    'g4_waiver': rk_in.get('g4_waiver'),
                    'g3_waiver': rk_in.get('g3_waiver'),
                }
                out['ranking'] = rank(rk_in['entries'], gates, dec, manifest=m)
            except GateRefused as e:
                out['ranking'] = {'refused': str(e), 'stage2': [], 'held': [], 'ranked': []}
        _dump(out, a.out)
        print(f"G0 {'통과' if out['G0']['pass'] else '불통과'} · G1 {out['G1']['state']} → {a.out}")
        return 0
    return 1


if __name__ == '__main__':
    sys.exit(main())
