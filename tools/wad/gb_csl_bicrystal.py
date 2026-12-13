#!/usr/bin/env python3
"""gb_csl_bicrystal.py — Li₆PS₅Cl (F-43m) CSL 쌍결정 만들기 · 후보 · 점검 (θ UMA 카드 §4 ①–⑦ · ⑬).

카드 db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json (비준 12-08 · 권고대로) 의 만들기 규칙을 그대로 옮긴다 ·
결과 전 개정 1 ('⏩_개정_1_2026_12_09_결과_전' · D-2026-12-09-dem-req03-gb-theta-uma-amend1 · active) 의 ① 벌크 · ② 끝면 · ③④_Xie · 후보_0 과
결과 전 개정 2 ('⏩_개정_2_2026_12_09_결과_전' · D-2026-12-09-dem-req03-gb-theta-uma-amend2 · active · (나)-ⓐ 두 입계 평균) 를 따른다 (아래 '개정 2').
    python3 tools/wad/gb_csl_bicrystal.py csl                                  # Σ · 각 · 넓이 · 층 간격 · 원자 수 검산 (카드 a 10.08 Å · comp1 a 10.0551 Å)
    python3 tools/wad/gb_csl_bicrystal.py check <쌍결정.json|cif|vasp> [...]   # ① 화학량론 · PS₄ (게이트) · ③ 쌍극자 · ④ 두 입계 같음 (기록만 — Xie 셋 등)
    python3 tools/wad/gb_csl_bicrystal.py bulk-info <벌크>                      # fcc 주기 · 화학식 단위 · Li 정렬이 주기인지
    python3 tools/wad/gb_csl_bicrystal.py build --plane 111 --out <폴더>        # 후보 (① ② ③ ⑤ · ④ 기록만) → candidates_<면>.json (gb_csl_candidates/v2) + SHA256SUMS 줄 (벌크 = comp1 V0)
    python3 tools/wad/gb_csl_bicrystal.py counts --out <폴더> [--planes 111,…]  # 면 · 꼴 · 끝면마다 후보 수 · 입계마다 섞임 · ④ 어긋남 · V3 입력 점검 (구조만)
                                                                               #   → counts.json · counts.csv · counts_summary.csv · counts_candidates.csv · SHA256SUMS
    python3 tools/wad/gb_csl_bicrystal.py --selftest                           # 양성 (Xie 재현 · Σ 검산 · comp1 자르기 · 개정 2) + 음성 (⑬ 목록 · 벌크 · PS₄ 가르기 · H_TIE · 입계마다 섞임 · c/2 사본)
    python3 tools/wad/gb_csl_bicrystal.py --mutants                            # 점검 함수마다 한 자리를 바꿔 selftest 가 빨간불인지

벌크 (개정 1 ①): comp1 V0 = db/structures/comp1_V0_k444.xyz (sha256 COMP1_SHA256 · 52 원자 Li₂₄P₄S₂₀Cl₄ · 입방 a 10.0551 Å · 격자는 파일의 extxyz
  Lattice) — build · counts 는 이 sha256 이 아니면 거부 (종료 2) · 격자가 파일에 없으면 거부 (어림 · 기본값 없음) · 격자를 늘리거나 줄이지 않는다 (UMA · V3 · V3b 가 그 격자 그대로).
  옛 시험 벌크 (lpscl_F43m_24G_canonical.cif · Li 24g 이상 모형) 는 selftest 고정물로만 (카드 a 10.08 Å 넓이 · 층 간격 검산).
만드는 꼴 (카드 §1b): 알갱이 1 = 벌크를 (hkl) 로 세운 슬랩 (화학식 층 n = ceil(20 Å / d)) · 알갱이 2 =
  rot = 법선 둘레 180° (x, y, z) → (−x, −y, z) · ref = 입계면 반사 (x, y, z) → (x, y, −z) — 그다음 면내 이동 t · 법선 간격 δ.
  c = 2 (n d + δ) · 두 입계 틈 = 벌크 틈 + δ (두 입계에 같게) · 셀 경계 (z = 0 ≡ c) = 입계 ② (옛 글 '입계 1' · 여는 입계) · z = c/2 = 입계 ① (옛 '입계 2').
  셀 = (u1, u2, c ẑ) — u1 ∥ x · u2 는 xy 면 · c ⟂ ab (gb_rigid_separation.load_structure · geometry 가 읽는 꼴).
점검 (카드 §4 · 개정 1):
  ① 알갱이마다 화학식 단위째 (Li₆PS₅Cl × n · 두 알갱이 n 같음) · P 와 S 넷은 같은 알갱이 · S 는 P 하나에만
  ② 끝면 = 평면 아닌 자르기 (개정 1 ②) — 배정 높이 h (PS₄ 는 P 의 z 로 통째 · 나머지는 제 z) 로 원자를 나눈다 (알갱이 = h 가 [z0, z0 + n d) 인 벌크 상) ·
     z0 후보 = 한 주기 [0, d) 로 접은 배정 높이를 정렬해 이웃 사이 가운데 전부 (주기 끝 → 처음 포함) · 같은 높이 (차 ≤ H_TIE 0.01 Å · 개정 2 ⑥) 사이는
     안 자른다 → 나눔이 다 다르다 ('같은 나눔은 하나') · 틈 폭 문턱 없음 (겹침은 ⑤ 1.5 Å 가 거른다)
  ③ 열린 상태 (셀 경계 입계를 연 판) 의 형식 전하 쌍극자 |p_z| / A ≤ 1e-3 e/Å (se_sym_slab.FORMAL) — z 는 알갱이 표지로 펼친다
     (알갱이 1 ∈ [−c/4, 3c/4) · 2 ∈ [c/4, 5c/4) · 평면 아닌 자르기로 두 알갱이가 z 로 섞여도 판이 이어진다) → rot = 알갱이 쌍극자 × 2 · ref = 0 (상쇄)
  ④ 두 입계 같음 = 입계 ② (셀 경계) 의 면을 입계 ① (c/2) 의 면으로 보내는 등거리 변환 (W | τ) 이 원자마다 0.05 Å 안에서 구조를 자기 자신으로 —
     (개정 2 ②: 우리가 짓는 쌍결정에서는 게이트가 아니다 — 후보마다 최소 어긋남을 적는다 · equal_gb(full=True))
     W = W∥ ⊕ (±1) · W∥ = 면내 격자의 점군 전부 · τ = 원소가 가장 적은 원자를 같은 원소마다 잇는 이동 (자리를 가정하지 않고 찾는다).
     찾은 연산의 꼴을 적는다: 2₁ 나사 (법선) · 미끄럼 거울 · 이동 · 입계면 거울 + 이동 · 면내 2 회축 · 반전 · 회전반전.
     (조정 에이전트 12-08: 카드 문구 '면내 2 회축 또는 입계면 거울 + 이동' 은 z → −z 쪽 연산뿐이다 — rot 쌍정은 z → z + c/2 인
      2₁ 나사로 어떤 t 에서도 성립한다 · 그래서 둘 다 찾는다. 극성 면 (111) · (112) 의 ref 쌍정은 어느 쪽도 안 된다.)
  ⑤ 면내 이동 = 면내 원시 셀 격자 (N_k = ceil(|u_k| / 0.5)) · 다른 알갱이 원자쌍 < 1.5 Å 면 버린다 (δ = 0 에서만 · 개정 1 ⑦)
  ⑥ 법선 간격 격자 −0.5 … +1.5 Å (0.25) — 단일점은 gb_theta_uma.py sweep 이 한다 (여기서는 격자 · assemble 만)
  ⑬ selftest = Xie 010_0.25 · 111_0.45 · 110_0.47 (db/inputs/dem_req03_gb_sep_2026_12_07/source/) 와 Σ 검산 · 음성 목록.
  주어진 쌍결정 (check · Xie 세 구조 = 외부 이완 구조): ① 화학량론 · PS₄ 만 게이트 · ③ · ④ 는 기록만 (개정 1 ③④_Xie) — 우리가 짓는 쌍결정은
  ① · ③ · ⑤ 가 게이트 · ④ 는 기록만 (개정 2 ② · 아래).
개정 2 (결과 전 · (나)-ⓐ · 원자를 옮기지 않는다 · D-2026-12-09-dem-req03-gb-theta-uma-amend2):
  · 보고량 σ̄ = ΔE / (2A) — 셀에 든 두 입계 (위 끝면 + 그 거울상 · 아래 끝면 + 그 거울상) 의 평균 · 표지 '두 입계 다름 (평균)' (SIGMA_BAR_LABEL ·
    CSV 는 ASCII 'two GBs differ (mean)') · 입계 하나의 값처럼 쓰지 않는다. ref 꼴만 보고한다 — rot 는 ③ 에서 그대로 걸린다 (세고 적는다).
  · ④ 는 게이트에서 뺀다 — 후보마다 equal_gb(full=True) 로 두 입계를 잇는 등거리 변환의 최소 어긋남 (Å) 을 적는다 (eq4 · 기록만).
  · 입계 이름: ① = 셀 가운데 (z = c/2) 입계 = 알갱이 1 위 끝면 + 그 거울상 (ref) · ② = 셀 경계 (z 0 ≡ c) 입계 = 아래 끝면 + 그 거울상.
  · 섞임 (④ 섞이는 끝면): 입계마다 따로 — 그 입계의 z 틈 (gb_gap_pair · 알갱이 표지로 펼친 z) ≤ SEP_MIN 이면 z 면 하나로 못 가른다 (섞임) ·
    끝면 기록 = 만든 그대로 δ 0 (separable_delta0 {①, ②}) · σ̄ 순위 · V3b 에는 표지 · 여는 계산 (UMA W ⑩ · V3) 에는 못 쓴다 (gb_theta_uma 가 거른다).
  · 셀 경계로 옮기기 (to_boundary · 개정 2 ③): ② = 셀 그대로 (틈 가운데로 다시 놓기만) · ① = c/2 옮긴 사본 (입계 ① 틈 가운데를 z 0 ≡ c) —
    gb_rigid_separation prepare --relax 의 '셀 경계에서 연다' 길을 입계마다 그대로 쓴다 (그 도구는 안 고친다) · v3_input_check = 그 길의 구조 점검 (기록만).
  · H_TIE 0.01 Å (⑥) — 배정 높이 차 ≤ 0.01 Å 는 같은 높이 (사실상 한 평면 원자를 두 알갱이로 나누는 자르기를 없앤다) · 틈 폭 문턱은 여전히 없다.

⛔ 못 하는 것:
  · 벌크를 고르지 않는다 — comp1 V0 (개정 1 ①) 만 받는다 (sha256 대조 · 다른 벌크 · 격자를 바꾼 벌크는 거부). 격자 차 (Xie 10.08 대 10.0551 Å) 는 기록만.
  · ⑬ 양성 Xie 재현은 Xie 아래 알갱이를 슬랩으로 써서 회전 · 이동 · 간격 · 대응을 본다 — comp1 '벌크 → 슬랩' 고리는 화학량론 · PS₄ · 쌍극자 · ④ 규칙으로만 시험한다
    (comp1 쌍결정이 Xie 구조와 같은지는 안 본다 · 벌크가 다르다).
  · 에너지를 셈하지 않는다 (⑥–⑫ = gb_theta_uma.py) · 이완 구조의 입계 위치는 화학량론 절단 찾기로만 정한다 (틈 가운데) ·
    면내 격자가 비틀린 벌크 (Xie 격자) 에서는 격자 점군이 ±1 로 줄어든다 (그 밖의 연산은 0.05 Å 안에서 성립할 수 없다) ·
    쌍극자는 형식 전하 (이온 전하 아님) · 겹침 1.5 Å 은 δ = 0 에서만 버리고 ⑥ 의 다른 δ 는 sweep 이 건너뛰며 적는다 (개정 1 ⑦).
  · 평면 아닌 자르기는 두 알갱이를 z 로 섞을 수 있다 (PS₄ 의 S 가 자르기 높이 밖으로 나온다 · z 틈 < 0) — 이 도구는 그런 끝면을 빼지 않는다 (개정 2 ④ ·
    σ̄ 순위 · V3b 에는 쓴다) · 입계마다 섞임을 적을 뿐 — 여는 계산에서 거르는 것은 gb_theta_uma (⑩ · V3 입력) 다.
    만든 그대로 (δ 0) 의 섞임만 센다 — UMA 이완 상태의 섞임은 gb_theta_uma 가 다시 잰다 · ref 는 만든 그대로면 두 입계 z 틈이 같다 (거울 · 끝면마다).
  · 높이 차 ≤ H_TIE (0.01 Å · 개정 2 ⑥) 는 같은 높이로 본다 — 이웃 차로 잇는다 (이웃 차가 다 0.01 안인 높이 사슬은 폭이 0.01 을 넘어도 한 높이 ·
    comp1 다섯 면에서는 합친 높이 묶음의 폭이 0.0031 Å 이하 ((111) 0.0030 · (100) 0.0023) 라 상관없다 · selftest P14) · 틈 폭 문턱이 아니다 (겹침은 ⑤ 1.5 Å).
    대칭으로 같은 두 나눔 (다른 z0 · 같은 구조) 을 하나로 줄이지 않는다 (높이가 다르면 다른 나눔 · 개정 1 '같은 나눔' = 같은 원자 배정 ·
    σ̄ 가 0.001 J/m² 안으로 같은 끝면을 하나로 치는 것은 V3b 셋 고르기 — gb_theta_uma · 개정 2 ⑤).
  · ④ 최소 어긋남 (eq4 · full) = 시도한 연산 (면내 격자 점군 × ±z · τ = 기준 원소 원자 잇기 · 입계 면 교환 1 Å 안) 중 원자마다 최대 어긋남의 최솟값 —
    τ 를 맞춤으로 다듬지 않으니 참 최솟값의 위쪽 경계 · 시도한 연산이 없으면 None · 1:1 이 아닌 짝도 최솟값에 든다 (bijective 를 같이 적는다).
  · to_boundary ① 은 정확히 c/2 가 아니라 입계 ① 틈 가운데로 옮긴다 (만든 그대로면 꼭 c/2 · 이완 뒤면 두 틈 가운데 차만큼 다르다 — 정확히 c/2 면
    여는 면이 틈 밖에 놓일 수 있다) · 틈 ≤ SEP_MIN 인 입계는 옮겨도 열 수 없다 (감을 때 알갱이가 섞인다).
  · v3_input_check 는 gb_rigid_separation 의 구조 점검 (geometry · ps_bonds_check · dip_region) 을 부를 뿐이다 — 이완 · 에너지 · R0 · 다시 돌리기를 안 본다 ·
    counts 의 것은 이완 전 (만든 그대로 δ 0) 구조라 UMA 이완 상태의 V3 입력과 다를 수 있다 (기록만 · 고르기에 안 쓴다).
  · 후보 수를 고치지 않는다 — 규칙대로 0 이면 0 으로 적는다 (counts · 대체 규칙 없음 · 개정 1 후보_0). 개정 2 뒤 Σ3 (111) 후보가 0 이면 다시 사용자에게.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from fractions import Fraction
from itertools import product

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import se_sym_slab as S  # noqa: E402

SlabError = S.SlabError
CARD = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
AMEND1 = "⏩_개정_1_2026_12_09_결과_전 (빈칸 8 · DFT 쪽 게이트 R0–R4 · 권고대로)"
AMEND1_DECISION = "D-2026-12-09-dem-req03-gb-theta-uma-amend1"
AMEND2 = "⏩_개정_2_2026_12_09_결과_전 ((나)-ⓐ 두 입계 평균 · 권고대로)"
AMEND2_DECISION = "D-2026-12-09-dem-req03-gb-theta-uma-amend2"
XIE_DIR = os.path.join(REPO, "db", "inputs", "dem_req03_gb_sep_2026_12_07", "source")
TEST_BULK = os.path.join(REPO, "db", "structures", "lpscl_F43m_24G_canonical.cif")   # 시험 고정물만 (Li 24g 이상 모형) — 카드 벌크 아님
COMP1_BULK = os.path.join(REPO, "db", "structures", "comp1_V0_k444.xyz")             # 개정 1 ① 카드 벌크 (comp1 V0 · DFT k444 이완 V₀ · 음이온 정렬)
COMP1_SHA256 = "9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332"
H_TIE = 0.01                       # ② 배정 높이 차 ≤ 0.01 Å 는 같은 높이 (개정 2 ⑥ · 옛 1e-6 · 틈 폭 문턱 아님 — 개정 1 '틈 폭 문턱 없음' 그대로)
SEP_MIN = 0.05                     # 입계마다 z 면 하나로 갈린다 (gb_theta_uma.MARGIN_MIN 과 같은 값 · 여기선 기록 · 여는 계산에서 거르는 건 gb_theta_uma)
FU = {"Li": 6, "P": 1, "S": 5, "Cl": 1}
FORMAL = S.FORMAL
A_REF = 10.08                      # 카드 §1b 셈 격자 (Å)
GRAIN_MIN_A = 20.0                 # 알갱이 두께 ≥ 20 Å (화학식 층째)
DIPOLE_MAX = 1e-3                  # ③ e/Å
TOL_EQ = 0.05                      # ④ Å
TOL_PLANE = 1.0                    # ④ 입계 1 면의 상이 입계 2 면에서 이 안 (Å · 입계 1 → 입계 1 인 연산을 빼려고)
T_STEP_MAX = 0.5                   # ⑤ Å
OVERLAP_MIN = 1.5                  # ⑤ Å
GAPS = tuple(round(-0.5 + 0.25 * k, 2) for k in range(9))   # ⑥ −0.5 … +1.5 Å
TOP_K = 10                         # ⑦
RMSD_MAX = 0.4                     # ⑬ Å
# 카드 §1b 의 세 입계 + ⑬ 의 Σ1 (Xie 꼴) — 넓이 · 원자 수 · 층 간격은 카드 값 (a 10.08 Å · 검산용)
PLANES = {
    "111": {"hkl": (1, 1, 1), "sigma": 3, "axis": (1, -1, 0), "angle_deg": 70.53, "area_A2": 44.0, "n_atoms": 104, "d_A": 5.820},
    "112": {"hkl": (1, 1, 2), "sigma": 3, "axis": (1, -1, 0), "angle_deg": 109.47, "area_A2": 124.4, "n_atoms": 260, "d_A": 2.058},
    "210": {"hkl": (2, 1, 0), "sigma": 5, "axis": (0, 0, 1), "angle_deg": 53.13, "area_A2": 113.6, "n_atoms": 234, "d_A": 2.254},
    "110": {"hkl": (1, 1, 0), "sigma": 1, "axis": None, "angle_deg": None, "area_A2": 71.8, "n_atoms": 156, "d_A": 3.564},
    "100": {"hkl": (1, 0, 0), "sigma": 1, "axis": None, "angle_deg": None, "area_A2": 50.8, "n_atoms": 104, "d_A": 5.040},
}
VARIANTS = ("rot", "ref")
REPORT_VARIANTS = ("ref",)         # 개정 2 ② — 보고량은 ref 꼴만 (rot 는 ③ 에서 걸린다 · counts 는 둘 다 세어 적는다 · gb_theta_uma 는 ref 후보만 받는다)
GB_MID, GB_EDGE = "①", "②"        # 개정 2 ③ — ① = 셀 가운데 (z = c/2) 입계 · ② = 셀 경계 (z 0 ≡ c) 입계 (옛 글 '입계 1' = ② · '입계 2' = ①)
GBS = (GB_MID, GB_EDGE)
GB_ASCII = {GB_MID: "gb1_mid", GB_EDGE: "gb2_edge"}
GB_PAIR = {GB_MID: "위 끝면 + 그 거울상 (셀 가운데 입계 ① · ref)", GB_EDGE: "아래 끝면 + 그 거울상 (셀 경계 입계 ② · ref)"}
SIGMA_BAR_LABEL = "두 입계 다름 (평균)"            # 개정 2 ② — σ̄ 가 적히는 곳마다 (JSON · 화면)
SIGMA_BAR_LABEL_ASCII = "two GBs differ (mean)"   # CSV (ASCII 만)
SIGMA_BAR = ("σ̄ = ΔE / (2A) — 셀에 든 두 입계 (위 끝면 + 그 거울상 · 아래 끝면 + 그 거울상) 의 평균 · 표지 '" + SIGMA_BAR_LABEL
             + "' · 입계 하나의 값처럼 쓰지 않는다 (개정 2 ②)")
EQ4_RULE = ("④ 두 입계 같음 = 기록만 (개정 2 ② · 게이트 아님) — 후보마다 두 입계를 잇는 등거리 변환의 dev_min_A (Å · equal_gb full · "
            "이산 τ (기준 원자 잇기) 로 구한 다대일 최근접 거리 (many-to-one nearest-neighbor) 목적함수의 연속 이동 최솟값에 대한 상한 · "
            "1:1 대응 (bijective) 상한이 아님 · bijective 는 비게이팅 기록) · 0.05 Å 안 · 1:1 이면 ok (기록)")
SEP_RULE = ("입계마다 (① 셀 가운데 · ② 셀 경계) z 틈 (알갱이 표지로 펼친 z) > SEP_MIN 0.05 Å 면 z 면 하나로 갈린다 · 아니면 섞임 — "
            "섞인 입계는 여는 계산 (UMA W ⑩ · V3) 에 못 쓴다 · σ̄ 순위 · V3b 에는 표지만 (개정 2 ④)")


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _rel(p):
    """저장소 안이면 저장소 상대 경로 · 밖이면 이름만 (홈 · 기계 경로를 기록에 남기지 않는다)."""
    ap = os.path.abspath(p)
    return os.path.relpath(ap, REPO) if ap.startswith(REPO + os.sep) else os.path.basename(ap)


class BulkRefuse(SlabError):
    """벌크 거부 (개정 1 ①) — sha256 이 comp1 V0 가 아님 · 격자가 파일에 없음 · 못 읽음 (build · counts 종료 2)."""


# ─────────────────────────────── 읽기 · 쓰기 ───────────────────────────────
def read_bulk(path=COMP1_BULK, want_sha=COMP1_SHA256):
    """개정 1 ① 벌크 = comp1 V0 — 파일 sha256 = want_sha 일 때만 (None = 시험만) · 격자는 파일 것 그대로 (늘이거나 줄이지 않는다).
    격자가 파일에 없거나 (extxyz Lattice 없음 → 0 격자) 유한하지 않으면 거부 — 격자를 어림하지 않는다 (기본값 없음).
    파일의 에너지 · 출처 칸은 읽어도 쓰지 않는다 (계산기를 떼어 낸다). 반환 (Atoms, 기록 {path · sha256 · 원자 수 · 조성 · a · cellpar})."""
    if not os.path.isfile(path):
        raise BulkRefuse(f"벌크 파일이 없다 ({os.path.basename(path)})")
    h = _sha(path)
    if want_sha is not None and h != want_sha:
        raise BulkRefuse(f"벌크 sha256 {h[:16]}… ≠ 카드 벌크 comp1 V0 {want_sha[:16]}… (개정 1 ① — 다른 벌크 · 고친 벌크는 안 받는다)")
    from ase.io import read
    try:
        a = read(path)
    except Exception as e:  # noqa: BLE001
        raise BulkRefuse(f"벌크를 못 읽는다 ({type(e).__name__})") from e
    a.calc = None
    C = np.asarray(a.cell.array, float)
    if not np.isfinite(C).all() or abs(float(np.linalg.det(C))) < 1e-6:
        raise BulkRefuse("벌크 파일에 격자가 없다 (extxyz Lattice 없음 · 0 격자) — 격자를 어림하지 않는다 (개정 1 ①)")
    if not np.isfinite(a.positions).all():
        raise BulkRefuse("벌크 좌표가 유한하지 않다")
    a.set_pbc(True)
    el = a.get_chemical_symbols()
    info = {"path": _rel(path), "sha256": h, "sha256_pinned": want_sha is not None, "n_atoms": len(a),
            "composition": {e: el.count(e) for e in sorted(set(el))}, "a_A": round(float(np.cbrt(abs(np.linalg.det(C)))), 6),
            "cellpar": [round(float(x), 6) for x in a.cell.cellpar()], "lattice": "파일의 격자 그대로 (늘이거나 줄이지 않는다 · 개정 1 ①)"}
    return a, info


def read_structure(path):
    """JSON (relaxed_structures 꼴 · pymatgen 사전) 또는 ase 가 읽는 파일 → Atoms (pbc 3 축). 에너지 · sigma 키는 읽지 않는다."""
    from ase import Atoms
    if path.endswith(".json"):
        d = json.load(open(path, encoding="utf-8"))
        st = d.get("relaxed_structures", d)
        L = np.array(st["lattice"]["matrix"], float)
        el = [s["species"][0]["element"] for s in st["sites"]]
        f = np.array([s["abc"] for s in st["sites"]], float) % 1.0
        return Atoms(el, scaled_positions=f, cell=L, pbc=True)
    from ase.io import read
    a = read(path)
    a.set_pbc(True)
    return a


def structure_dict(atoms):
    """gb_rigid_separation.load_structure 가 읽는 꼴 (relaxed_structures · lattice.matrix · sites[species · abc])."""
    f = atoms.get_scaled_positions(wrap=True)
    return {"lattice": {"matrix": atoms.cell.array.tolist()},
            "sites": [{"species": [{"element": e, "occu": 1}], "abc": [float(x) for x in fr]} for e, fr in zip(atoms.get_chemical_symbols(), f)]}


def _json_default(o):
    """JSON 직렬화 보조 — numpy bool 이 default=float 에서 0.0/1.0 숫자로 바뀌는 함정 (FJ P0-2) 차단."""
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    return float(o)


def write_structure(atoms, stem, meta):
    """stem.json (load_structure 꼴 + meta) · stem.xyz · stem.vasp 쌍 → {경로: sha256}."""
    from ase.io import write
    js = {"schema": "gb_csl_structure/v1", "meta": meta, "relaxed_structures": structure_dict(atoms)}
    with open(stem + ".json", "w", encoding="utf-8") as fh:
        json.dump(js, fh, ensure_ascii=False, indent=1, default=_json_default)
    a = atoms.copy()
    a.wrap()
    write(stem + ".xyz", a, format="extxyz")
    write(stem + ".vasp", a, format="vasp", direct=True, sort=False)
    return {os.path.basename(stem + x): _sha(stem + x) for x in (".json", ".xyz", ".vasp")}


# ─────────────────────────────── CSL 검산 ───────────────────────────────
def rot180(n):
    n = np.asarray(n, float)
    return 2.0 * np.outer(n, n) / n.dot(n) - np.eye(3)


def sigma_of(hkl):
    """법선 둘레 180° 회전 (입방 기저) 의 Σ = 성분 분모의 최소공배수 (홀수 부분)."""
    n = [int(x) for x in hkl]
    nn = sum(x * x for x in n)
    den = 1
    for i in range(3):
        for j in range(3):
            fr = Fraction(2 * n[i] * n[j], nn) - (1 if i == j else 0)
            den = den * fr.denominator // math.gcd(den, fr.denominator)
    while den % 2 == 0 and den > 1:
        den //= 2
    return den


def cube_rotations():
    """입방 격자 고유 회전 24 개 (부호 붙은 순열 · det +1)."""
    out = []
    for perm in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)):
        for sg in product((1, -1), repeat=3):
            M = np.zeros((3, 3))
            for r, (cidx, s) in enumerate(zip(perm, sg)):
                M[r, cidx] = s
            if np.linalg.det(M) > 0:
                out.append(M)
    return out


def axis_angle(M):
    c = (np.trace(M) - 1.0) / 2.0
    th = math.degrees(math.acos(max(-1.0, min(1.0, c))))
    if th < 1e-6:
        return None, 0.0
    if abs(th - 180.0) < 1e-6:
        w, v = np.linalg.eigh((M + np.eye(3)) / 2.0)
        ax = v[:, int(np.argmax(w))]
    else:
        ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]])
    return ax / np.linalg.norm(ax), th


def csl_check(key, sigma=None, axis=None, angle=None, tol_deg=0.05):
    """카드 Σ · 축 · 각이 법선 둘레 180° 회전과 맞는지 — Σ 는 회전 행렬 분모 · 각은 입방 회전 24 개와 곱한 오정렬 중에 그 (축, 각) 이 있는지."""
    p = PLANES[key]
    sigma = p["sigma"] if sigma is None else sigma
    axis = p["axis"] if axis is None else axis
    angle = p["angle_deg"] if angle is None else angle
    R = rot180(p["hkl"])
    sg = sigma_of(p["hkl"])
    found = []
    for Sm in cube_rotations():
        ax, th = axis_angle(Sm @ R)
        if ax is not None:
            found.append((ax, th))
    ang_ok = True
    if axis is not None:
        a = np.asarray(axis, float) / np.linalg.norm(axis)
        ang_ok = any(abs(abs(float(ax @ a)) - 1.0) < 1e-6 and abs(th - angle) <= tol_deg for ax, th in found)
    flags = []
    if sg != sigma:
        flags.append(f"Σ {sigma} ≠ 계산 {sg}")
    if not ang_ok:
        flags.append(f"축 {axis} · 각 {angle}° 가 180° 회전의 오정렬 목록에 없다")
    return {"plane": key, "sigma_card": sigma, "sigma_calc": sg, "angle_ok": bool(ang_ok),
            "min_disorientation_deg": round(min(th for _, th in found), 3), "ok": bool(not flags), "flags": flags}


# ─────────────────────────────── 벌크 ───────────────────────────────
FCC_T = ((0.0, 0.5, 0.5), (0.5, 0.0, 0.5), (0.5, 0.5, 0.0))


def _match_dev(fa, fb, el, cell):
    """같은 원소끼리 분수좌표 fb 의 각 원자에서 fa 의 가장 가까운 원자까지 최대 거리 (3 축 주기 · Å)."""
    worst = 0.0
    for e in set(el):
        m = np.array([x == e for x in el])
        d = fb[m][:, None, :] - fa[m][None, :, :]
        d -= np.round(d)
        r = np.linalg.norm(d @ cell, axis=2).min(axis=1)
        worst = max(worst, float(r.max()))
    return worst


def bulk_cells(atoms, tol=TOL_EQ):
    """관용 셀 (입방 근처) → fcc 중심 이동으로 자기 자신과 겹치면 원시 fcc 셀 (화학식 1) · 아니면 관용 셀 그대로.
    반환 {conv, prim, basis (원시 셀 안 원자), fcc, fcc_dev_A, n_fu}. 입방에서 3 % · 3° 넘게 비틀리면 SlabError."""
    from ase import Atoms
    C = atoms.cell.array.copy()
    par = atoms.cell.cellpar()
    if max(par[:3]) / min(par[:3]) > 1.03 or max(abs(par[3:] - 90.0)) > 3.0:
        raise SlabError(f"벌크 셀이 입방 관용 셀이 아니다 (cellpar {np.round(par, 3).tolist()}) — (hkl) 은 관용 입방 기저로 센다")
    el = atoms.get_chemical_symbols()
    cnt = {e: el.count(e) for e in set(el)}
    if set(cnt) != set(FU) or len({cnt[e] / FU[e] for e in FU}) != 1:
        raise SlabError(f"벌크 조성 {cnt} 이 Li₆PS₅Cl 의 정수배가 아니다")
    f = atoms.get_scaled_positions(wrap=True)
    devs = [_match_dev(f, (f + np.array(t)) % 1.0, el, C) for t in FCC_T]
    fcc = max(devs) <= tol
    if fcc:
        P = 0.5 * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], float) @ C
        fp = (atoms.positions @ np.linalg.inv(P)) % 1.0
        keep, kept = [], []
        for i, x in enumerate(fp):
            dup = False
            for j in kept:
                if el[j] != el[i]:
                    continue
                d = x - fp[j]
                d -= np.round(d)
                if np.linalg.norm(d @ P) < tol:
                    dup = True
                    break
            if not dup:
                kept.append(i)
                keep.append(x)
        basis = Atoms([el[i] for i in kept], scaled_positions=np.array(keep), cell=P, pbc=True)
    else:
        P = C
        basis = atoms.copy()
    n_fu = basis.get_chemical_symbols().count("P")
    return {"conv": C, "prim": P, "basis": basis, "fcc": bool(fcc), "fcc_dev_A": round(max(devs), 4), "n_fu": n_fu}


def scaled_cubic(atoms, a):
    """입방 관용 셀을 a 로 등방 배율 (시험 · 검산용 — 카드 '격자 = Xie 쌍정 셀과 같은 벌크 격자' 는 사용자 결정)."""
    b = atoms.copy()
    s = a / float(np.cbrt(abs(np.linalg.det(b.cell.array))))
    b.set_cell(b.cell.array * s, scale_atoms=True)
    return b


# ─────────────────────────────── 면 세우기 ───────────────────────────────
def plane_cell(prim, conv, hkl, M=8):
    """(hkl) (관용 입방 기저) 을 법선 z 로 세운 원시 면내 셀 · 쌓기 벡터 · 층 간격 (정수 셈 · 어림 없음).
    반환 {u1, u2, s (실험실 틀 · z ∥ n), d, area, rot (실험실 ← 결정), nhat}."""
    hkl = np.asarray(hkl, float)
    F = prim @ np.linalg.inv(conv)                 # 원시 벡터의 관용 분수좌표 (행)
    q2f = 2.0 * F @ hkl
    q2 = np.round(q2f).astype(int)
    if np.abs(q2f - q2).max() > 1e-6:
        raise SlabError("원시 벡터 · (hkl) 내적이 반정수가 아니다 (격자 · 지수 확인)")
    g = 0
    for x in q2:
        g = math.gcd(g, abs(int(x)))
    G = hkl @ np.linalg.inv(conv).T
    nhat = G / np.linalg.norm(G)
    d = (g / 2.0) / np.linalg.norm(G)
    rng = np.arange(-M, M + 1)
    mm = np.array(list(product(rng, rng, rng)))
    s_idx = mm @ q2
    vec = mm @ prim
    ln = np.linalg.norm(vec, axis=1)
    ip = (s_idx == 0) & (ln > 1e-8)
    A_prim = abs(np.linalg.det(prim)) / d
    order = np.argsort(ln[ip])
    V = vec[ip][order]
    u1 = V[0]
    u2 = None
    for v in V[1:]:
        if abs(np.linalg.norm(np.cross(u1, v)) - A_prim) < 1e-6 * A_prim:
            u2 = v
            break
    if u2 is None:
        raise SlabError("원시 면내 셀을 못 찾았다 (M 을 키운다)")
    for _ in range(20):                            # 가우스 줄이기
        if np.linalg.norm(u2) < np.linalg.norm(u1):
            u1, u2 = u2, u1
        k = round(float(u1 @ u2) / float(u1 @ u1))
        if k == 0:
            break
        u2 = u2 - k * u1
    if np.cross(u1, u2) @ nhat < 0:
        u2 = -u2
    up = vec[s_idx == g]
    off = up - np.outer(up @ nhat, nhat)
    B2 = np.array([u1, u2]).T
    fr = np.linalg.lstsq(B2, off.T, rcond=None)[0].T
    red = off - (np.round(fr) @ np.array([u1, u2]))
    k = int(np.argmin(np.linalg.norm(red, axis=1)))
    s_vec = red[k] + d * nhat
    xh = u1 / np.linalg.norm(u1)
    yh = np.cross(nhat, xh)
    rot = np.array([xh, yh, nhat])
    return {"u1": rot @ u1, "u2": rot @ u2, "s": rot @ s_vec, "d": float(d), "area": float(np.linalg.norm(np.cross(u1, u2))),
            "rot": rot, "nhat": nhat, "hkl": hkl.astype(int).tolist()}


def oriented_bulk(basis, pc):
    from ase import Atoms
    pos = basis.positions @ pc["rot"].T
    cell = np.array([pc["u1"], pc["u2"], pc["s"]])
    fr = (pos @ np.linalg.inv(cell)) % 1.0
    return Atoms(basis.get_chemical_symbols(), scaled_positions=fr, cell=cell, pbc=True)


def _ps4_spans(ob):
    """PS₄ 마다 z 범위 (P 를 기준으로 펼친 S 넷) — 벌크 3 축 주기."""
    units, _ = S.ps4_units(ob)
    pos, cell = ob.positions, ob.cell.array
    spans = []
    for p, lst in units.items():
        zs = [pos[p, 2]] + [pos[j, 2] + (np.asarray(sh) @ cell)[2] for j, sh, _ in lst]
        spans.append((min(zs), max(zs)))
    return spans


def assign_heights(ob):
    """② 배정 높이 (개정 1 ②) — P = 제 z · PS₄ 의 S = 그 S 가 붙은 P 상의 z (z_P − (셀이동 · 셀)_z · se_sym_slab.ps4_units 의 셀이동 =
    S 상 pos[S] + 셀이동 · 셀 이 P 에 붙는다) · 나머지 (Li · Cl · 자유 S) = 제 z. 벌크 3 축 주기 · S 가 P 둘 (또는 같은 P 에 상 둘) 에 붙으면 SlabError.
    반환 (h (원자마다 · Å), PS₄ 목록)."""
    units, _ = S.ps4_units(ob)
    pos, cell = ob.positions, ob.cell.array
    h = pos[:, 2].astype(float).copy()
    owner = {}
    for p, lst in units.items():
        for j, sh, _ in lst:
            if j in owner:
                raise SlabError(f"S{j} 가 P{owner[j]} · P{p} 에 겹쳐 붙는다 — PS₄ 배정이 정의 안 됨")
            owner[j] = p
            h[j] = pos[p, 2] - float((np.asarray(sh) @ cell)[2])
    return h, units


def partition_of(h, z0, d):
    """나눔 표지 — 원자 i 의 알갱이 첫 상 k0_i = (h_i + k d ≥ z0 인 가장 작은 k) · 표지가 같으면 같은 나눔 (원자 배정이 같다)."""
    lo = z0 - 1e-9
    return [int(math.ceil((lo - float(x)) / d)) for x in h]


def height_cuts(h, d, tie=H_TIE):
    """② 높이 틈 (개정 2 ⑥) — 배정 높이 h 를 한 주기 [0, d) 로 접어 정렬 → 이웃 (끝 → 처음 + d 포함) 차가 tie 보다 큰 곳 [(lo, hi)] ·
    차 ≤ tie (0.01 Å) 는 같은 높이라 그 사이를 안 자른다 · 이웃 차로 잇는다 (사슬 — 묶음 폭은 tie 를 넘을 수 있다 · height_groups 로 잰다)."""
    hs = np.sort(np.mod(np.asarray(h, float), d))
    out = []
    N = len(hs)
    for k in range(N):
        lo = float(hs[k])
        hi = float(hs[k + 1]) if k + 1 < N else float(hs[0]) + d
        if hi - lo <= tie:
            continue
        out.append((lo, hi))
    return out


def height_groups(h, d, tie=H_TIE):
    """기록 — height_cuts 가 안 자른 이웃 높이를 이어 만든 '같은 높이' 묶음의 폭 (Å) 목록 (주기 끝 → 처음 포함 · 원자 하나 묶음은 0)."""
    hs = np.sort(np.mod(np.asarray(h, float), d))
    cuts = height_cuts(h, d, tie)
    if not cuts:
        return [float(hs[-1] - hs[0])]
    his = [hi for _, hi in cuts]
    los = [lo for lo, _ in cuts[1:]] + [cuts[0][0] + d]
    return [float(b - a) for a, b in zip(his, los)]


def terminations(ob, d, tie=H_TIE, h=None):
    """② 평면 아닌 자르기 (개정 1 ② · 개정 2 ⑥) — height_cuts 의 높이 틈마다 가운데 z0 하나 → 나눔이 다 다르다 · 틈 폭 문턱 없음.
    반환 [{id, z0, h_step_A (이웃 배정 높이 차 · 틈 폭 아님 · 기록), h_pair_A, n_ps4_straddle (그 z0 평면이 자를 PS₄ 수 · 기록만), k0 (나눔 표지)}]."""
    if h is None:
        h, _ = assign_heights(ob)
    spans = _ps4_spans(ob)
    out = []
    for lo, hi in height_cuts(h, d, tie):
        z0 = (0.5 * (lo + hi)) % d
        nstr = sum(1 for a, b in spans if any(a < z0 + m * d < b for m in (-2, -1, 0, 1, 2)))
        out.append({"id": len(out), "z0": float(z0), "h_step_A": float(hi - lo), "h_pair_A": [lo, hi], "n_ps4_straddle": int(nstr),
                    "k0": partition_of(h, z0, d)})
    return out


def make_grain(ob, pc, n, z0, h=None):
    """알갱이 = 배정 높이가 [z0, z0 + n d) 인 벌크 상 (원자마다 꼭 n 개 · PS₄ 는 제 P 와 같은 상 — 개정 1 ②) → z 를 z0 만큼 내리고 면내 감기.
    h = None 이면 assign_heights (PS₄ 통째) · h = 제 z 를 주면 평면 자르기 (시험의 음성 대조만). 원자 순서 = (상 k 오름 · 원자 번호 오름).
    반환 (기호, 위치) — 위치 z 는 PS₄ 의 S 만큼 [0, n d) 밖으로 나올 수 있다 (두 알갱이가 z 로 섞일 수 있다 · z_gap_delta0_A 로 적는다)."""
    d = pc["d"]
    u1, u2, s = pc["u1"], pc["u2"], pc["s"]
    base = ob.positions
    el = ob.get_chemical_symbols()
    if h is None:
        h, _ = assign_heights(ob)
    h = np.asarray(h, float)
    sz = float(s[2])
    lo = z0 - 1e-9
    kmin = int(math.floor((lo - float(h.max())) / sz)) - 1
    kmax = int(math.ceil((lo + n * d - float(h.min())) / sz)) + 1
    syms, pos, cnt = [], [], np.zeros(len(el), int)
    for k in range(kmin, kmax + 1):
        hk = h + k * sz
        m = (hk >= lo) & (hk < lo + n * d)
        for i in np.where(m)[0]:
            syms.append(el[i])
            pos.append(base[i] + k * s - np.array([0.0, 0.0, z0]))
            cnt[i] += 1
    if (cnt != n).any():
        raise SlabError(f"알갱이에 원자마다 상 {n} 개가 아니다 (상 수 {sorted(set(cnt.tolist()))}) — 쌓기 벡터 z ≠ d")
    pos = _wrap2d(np.array(pos), u1, u2)
    return syms, pos


def _wrap2d(pos, u1, u2):
    B = np.array([u1[:2], u2[:2]]).T
    fr = np.linalg.solve(B, pos[:, :2].T).T % 1.0
    out = pos.copy()
    out[:, :2] = fr @ np.array([u1[:2], u2[:2]])
    return out


def n_layers_for(d, grain_min=GRAIN_MIN_A):
    return int(math.ceil(grain_min / d - 1e-9))


# ─────────────────────────────── 쌍결정 ───────────────────────────────
def assemble(syms, pos1, u1, u2, nd, variant, t, delta):
    """알갱이 1 (z ∈ [0, nd)) → 쌍결정 Atoms · 알갱이 표지 (0 · 1). 입계 1 가운데 = z 0 ≡ c · 입계 2 가운데 = c/2."""
    from ase import Atoms
    p1 = np.asarray(pos1, float)
    zmin, zmax = float(p1[:, 2].min()), float(p1[:, 2].max())
    t = np.asarray(t, float)
    p2 = p1.copy()
    if variant == "rot":
        p2[:, :2] = -p1[:, :2] + t[:2]
        p2[:, 2] = p1[:, 2] + nd + delta
    elif variant == "ref":
        p2[:, :2] = p1[:, :2] + t[:2]
        p2[:, 2] = -p1[:, 2] + nd + delta + zmax + zmin
    else:
        raise SlabError(f"모르는 꼴 {variant}")
    c = 2.0 * (nd + delta)
    mid1 = 0.5 * (zmax + zmin - nd - delta)
    P = np.vstack([p1, p2])
    P[:, 2] = (P[:, 2] - mid1) % c
    P = _wrap2d(P, u1, u2)
    cell = np.array([u1, u2, [0.0, 0.0, c]])
    at = Atoms(list(syms) + list(syms), positions=P, cell=cell, pbc=True)
    lab = np.array([0] * len(syms) + [1] * len(syms))
    return at, lab


# ─────────────────────────────── 점검 ───────────────────────────────
def check_stoich(atoms, labels):
    """① 알갱이마다 Li₆PS₅Cl × n · 두 알갱이 n 같음."""
    el = np.array(atoms.get_chemical_symbols())
    ns, flags = [], []
    for g in (0, 1):
        cnt = {e: int(np.sum((el == e) & (labels == g))) for e in FU}
        n = cnt["P"]
        if any(cnt[e] != n * FU[e] for e in FU) or int(np.sum(labels == g)) != n * sum(FU.values()):
            flags.append(f"알갱이 {g + 1} 조성 {cnt} ≠ Li₆PS₅Cl × {n}")
        ns.append(n)
    if ns[0] != ns[1]:
        flags.append(f"두 알갱이 화학식 수 {ns[0]} ≠ {ns[1]}")
    return {"ok": not flags, "n_fu": ns, "flags": flags}


def check_ps4(atoms, labels, units=None):
    """① P 와 S 넷은 같은 알갱이 · S 는 P 하나에만 (3 축 주기 · R_PS 2.5 Å) · units = se_sym_slab.ps4_units 결과 (다시 안 셈)."""
    flags = []
    if units is None:
        try:
            units, _ = S.ps4_units(atoms)
        except SlabError as e:
            return {"ok": False, "flags": [str(e)]}
    owner = {}
    for p, lst in units.items():
        for j, _, _ in lst:
            if j in owner and owner[j] != p:
                flags.append(f"S{j} 가 P{owner[j]} · P{p} 둘에 걸린다")
            owner[j] = p
            if labels[j] != labels[p]:
                flags.append(f"PS₄ (P{p}) 의 S{j} 가 다른 알갱이")
    return {"ok": not flags, "n_units": len(units), "flags": flags[:6]}


def grain_ok(syms, pos, u1, u2):
    """① 알갱이 하나만 (위아래 진공 10 Å · pbc T,T,F) — 화학식 단위째 (stoich_ok) · P 마다 S 넷 · S 는 P 하나에만 (ps4_ok).
    맞붙은 다른 알갱이의 S 를 세지 않는다 · 평면 아닌 자르기의 S 가 0 아래로 나와도 되게 z 를 옮겨 센다 (진공 방향 주기 없음 · 옮겨도 같다)."""
    from ase import Atoms
    p = np.asarray(pos, float).copy()
    p[:, 2] += 10.0 - float(p[:, 2].min())
    g = Atoms(list(syms), positions=p, cell=[u1, u2, [0.0, 0.0, float(p[:, 2].max()) + 10.0]], pbc=(True, True, False))
    cnt = {e: list(syms).count(e) for e in FU}
    n = cnt["P"]
    sto = all(cnt[e] == n * FU[e] for e in FU) and len(syms) == n * sum(FU.values())
    flags = [] if sto else [f"조성 {cnt} ≠ Li₆PS₅Cl × {n}"]
    ps4 = True
    try:
        units, _ = S.ps4_units(g)
        seen = {}
        for pp, lst in units.items():
            for j, _, _ in lst:
                if j in seen:
                    flags.append(f"S{j} 가 P{seen[j]} · P{pp} 둘에 걸린다")
                    ps4 = False
                seen[j] = pp
    except SlabError as e:
        flags.append(str(e))
        ps4 = False
    return {"ok": bool(sto and ps4), "stoich_ok": bool(sto), "ps4_ok": bool(ps4), "n_fu": n, "flags": flags[:4]}


def unwrap_grains(atoms, labels):
    """알갱이 표지로 z 를 펼친다 — 알갱이 1 ∈ [−c/4, 3c/4) · 알갱이 2 ∈ [c/4, 5c/4) (입계 ② = 셀 경계 · 입계 ① = c/2 ·
    gb_theta_uma.unwrap_grains 와 같은 식)."""
    c = float(atoms.cell.array[2, 2])
    z = atoms.positions[:, 2].astype(float).copy()
    lab = np.asarray(labels)
    m1, m2 = lab == 0, lab == 1
    z[m1] = np.mod(z[m1] - c / 4 + c / 2, c) - c / 2 + c / 4
    z[m2] = np.mod(z[m2] - 3 * c / 4 + c / 2, c) - c / 2 + 3 * c / 4
    return z


def gb_gap_pair(atoms, labels):
    """개정 2 ④ — 입계마다 z 틈 (Å · 알갱이 표지로 펼친 z): ① 셀 가운데 = 알갱이 2 바닥 − 알갱이 1 꼭대기 · ② 셀 경계 = 알갱이 1 바닥 + c − 알갱이 2 꼭대기.
    음수 (≤ SEP_MIN) = 그 입계에서 두 알갱이가 z 로 섞인다 (z 면 하나로 못 가름). 두 입계를 따로 잰다 (옛 '입계 1' 만이 아니다)."""
    lab = np.asarray(labels)
    z = unwrap_grains(atoms, lab)
    c = float(atoms.cell.array[2, 2])
    return {GB_MID: float(z[lab == 1].min() - z[lab == 0].max()),
            GB_EDGE: float(z[lab == 0].min() + c - z[lab == 1].max())}


def to_boundary(atoms, labels, gb):
    """개정 2 ③ — 입계 gb 를 셀 경계 (z 0 ≡ c) 로: 그 입계 틈 가운데를 z 0 에 놓고 z 를 [0, c) 로 감은 사본 (z 로만 옮긴다 · 같은 결정 · 원자 순서 그대로).
    ② (셀 경계 입계) = 셀 그대로 (틈 가운데로 다시 놓기만 · 옛 recentre) · ① (셀 가운데 입계) = 그 사본을 c/2 (+ 두 틈 가운데 차) 옮긴 것.
    반환 (사본, {gb, gap_A (그 입계 z 틈), centre_A (펼친 z 의 틈 가운데 · 이만큼 뺐다)}). 틈 ≤ SEP_MIN 이면 감을 때 알갱이가 섞인다 (부르는 쪽이 본다)."""
    if gb not in GBS:
        raise SlabError(f"모르는 입계 {gb!r} (① · ② 만)")
    lab = np.asarray(labels)
    z = unwrap_grains(atoms, lab)
    c = float(atoms.cell.array[2, 2])
    if gb == GB_EDGE:
        lo, hi = float(z[lab == 1].max()), float(z[lab == 0].min()) + c
    else:
        lo, hi = float(z[lab == 0].max()), float(z[lab == 1].min())
    centre = 0.5 * (lo + hi)
    a = atoms.copy()
    p = a.positions.copy()
    p[:, 2] = np.mod(z - centre, c)
    a.positions = p
    return a, {"gb": gb, "gap_A": hi - lo, "centre_A": centre}


def v3_input_check(atoms):
    """V3 입력 점검 (기록만) — 셀 경계 입계를 여는 2 단계 길 (gb_rigid_separation prepare --relax) 이 구조에 거는 점검을 그대로 부른다:
    load_structure 꼴 (structure_dict · abc 를 mod 1) → geometry (c ⟂ ab) · ps_bonds_check (P 마다 S 넷 · 셀 경계를 가로지르는 P–S 0) ·
    dip_region (열린 셀 c + OPEN_DELTA_A 의 쌍극자 구간). 반환 {ok, why}. gb_rigid_separation 을 못 부르면 ok None (점검 없음)."""
    try:
        import gb_rigid_separation as G
    except ImportError:
        return {"ok": None, "why": "gb_rigid_separation 을 못 부른다 — 점검 없음"}
    st = structure_dict(atoms)
    m = st["lattice"]["matrix"]
    sites = [(s["species"][0]["element"], [float(x) % 1.0 for x in s["abc"]]) for s in st["sites"]]
    try:
        _, c0, cart = G.geometry(m, sites)
        G.ps_bonds_check(m, cart)
        G.dip_region([p[2] for _, p in cart], c0 + float(getattr(G, "OPEN_DELTA_A", 10.0)))
    except ValueError as e:
        return {"ok": False, "why": str(e)[:200]}
    return {"ok": True, "why": None}


def dipole_open(atoms, labels=None):
    """③ 열린 상태 (셀 경계 입계를 연 판) 의 형식 전하 쌍극자 p_z / A (e/Å) · 전하 합.
    labels (알갱이 표지) 를 주면 z 를 unwrap_grains 로 펼친다 — 우리가 짓는 쌍결정 (평면 아닌 자르기의 S 가 셀 경계를 넘어도 제 알갱이 쪽 ·
    rot = 알갱이 쌍극자 × 2 · ref = 0) · 없으면 z ∈ [0, c) 데카르트 그대로 (주어진 쌍결정 · Xie — 셀 경계가 깨끗한 틈일 때만 펼친 값과 같다)."""
    q = np.array([FORMAL[e] for e in atoms.get_chemical_symbols()], float)
    c = atoms.cell.array[2, 2]
    z = (atoms.get_scaled_positions(wrap=False)[:, 2] % 1.0) * c if labels is None else unwrap_grains(atoms, labels)
    A = float(np.linalg.norm(np.cross(atoms.cell.array[0], atoms.cell.array[1])))
    return {"pz_per_A_e_A": float((q * z).sum() / A), "charge": float(q.sum()),
            "ok": bool(abs(q.sum()) < 1e-9 and abs((q * z).sum() / A) <= DIPOLE_MAX)}


def overlap_min(atoms, labels):
    """⑤ 다른 알갱이 원자쌍 최소 거리 (3 축 주기)."""
    from ase.neighborlist import neighbor_list
    i, j, dd = neighbor_list("ijd", atoms, OVERLAP_MIN + 1.0)
    m = labels[i] != labels[j]
    return float(dd[m].min()) if m.any() else float("inf")


def _plane_ops(u1, u2, tol=1e-4):
    """면내 격자 (u1, u2) 의 점군 — 정수 행렬 (성분 −1 · 0 · 1) 이 거리를 지키는 것만 → 2×2 직교 행렬 목록."""
    B = np.array([u1[:2], u2[:2]]).T
    Bi = np.linalg.inv(B)
    ops = []
    for a, b, c_, d_ in product((-1, 0, 1), repeat=4):
        Mi = np.array([[a, b], [c_, d_]], float)
        if abs(abs(np.linalg.det(Mi)) - 1.0) > 1e-9:
            continue
        W = B @ Mi @ Bi
        if np.abs(W.T @ W - np.eye(2)).max() < tol:
            ops.append(W)
    return ops


def op_class(W2, wz):
    det = float(np.linalg.det(W2))
    ang = math.degrees(math.atan2(W2[1, 0], W2[0, 0])) % 360.0
    ident = np.allclose(W2, np.eye(2), atol=1e-6)
    neg = np.allclose(W2, -np.eye(2), atol=1e-6)
    if wz > 0:
        if ident:
            return "이동 (c/2 + 면내)"
        if det > 0:
            n = int(round(360.0 / ang)) if ang > 1e-6 else 1
            return "2₁ 나사 (법선)" if neg else f"{n} 회 나사 (법선)"
        return "미끄럼 거울 (법선을 품은 면)"
    if ident:
        return "입계면 거울 + 이동"
    if neg:
        return "반전 + 이동"
    if det < 0:
        return "면내 2 회축 + 이동"
    return "회전반전 (법선)"


def equal_gb(atoms, z1=0.0, z2=None, tol=TOL_EQ, tol_plane=TOL_PLANE, full=False):
    """④ 입계 ② 면 (z1 · 셀 경계) → 입계 ① 면 (z2 · c/2) 으로 보내고 원자마다 tol 안에서 구조를 자기 자신으로 보내는 (W | τ) 를 찾는다.
    W = W∥ ⊕ (±1) (면내 격자 점군 전부) · τ = 가장 드문 원소의 첫 원자를 같은 원소 원자마다 잇는다 (자리 가정 없음).
    반환 {ok, op (꼴), W, tau, dev_A (성립한 연산의 최대 어긋남), best (안 되면 가장 가까운 것), n_tried}.
    full = True (개정 2 ② · 기록): 기준 원소 0.5 Å 거르기 · 첫 성립에서 멈추기 없이 시도한 연산을 다 보고 dev_min_A 를 더한다 —
    dev_min_A 는 다대일 최근접 거리 (many-to-one nearest-neighbor) 목적함수의 연속 이동 최솟값에 대한 이산 이동 상한이다
    (1:1 bijective 대응 상한이 아님 · best.bijective 는 비게이팅 기록만) ·
    τ 는 (기준 원자 잇기 그대로 — 입계 면 교환 1 Å 안일 때) 와 (면내 = 기준 원자 잇기 · z = 입계 면을 정확히 맞바꾸는 이동) 둘 ·
    ok · op · dev_A = 0.05 Å 안 · 1:1 인 연산 가운데 가장 작은 것 (없으면 ok 거짓)."""
    cell = atoms.cell.array
    c = cell[2, 2]
    z2 = c / 2.0 if z2 is None else z2
    X = atoms.positions.copy()
    el = np.array(atoms.get_chemical_symbols())
    inv = np.linalg.inv(cell)
    groups = {e: np.where(el == e)[0] for e in sorted(set(el))}     # 이름 순 — 수가 같은 원소 (P · Cl) 의 기준 원소가 실행마다 안 바뀐다 (문자열 해시 순서 무관)
    anc_el = min(groups, key=lambda e: len(groups[e]))
    a0 = groups[anc_el][0]

    def dev_of(Y, idx):
        d = Y[:, None, :] - X[idx][None, :, :]
        f = d @ inv
        f -= np.round(f)
        r = np.linalg.norm(f @ cell, axis=2)
        nn = r.argmin(axis=1)
        return float(r.min(axis=1).max()), len(set(nn.tolist())) == len(idx)

    best, good = None, None
    tried = 0
    for W2 in _plane_ops(cell[0], cell[1]):
        for wz in (1.0, -1.0):
            W = np.zeros((3, 3))
            W[:2, :2] = W2
            W[2, 2] = wz
            Y = X @ W.T
            for q in groups[anc_el]:
                tau0 = X[q] - Y[a0]
                img = (wz * z1 + tau0[2] - z2) % c
                taus = [] if min(img, c - img) > tol_plane else [tau0]
                if full:                                         # 개정 2 기록 — 입계 면을 정확히 맞바꾸는 z 이동도 (면내 = 기준 원자 잇기 · 시도가 늘 있다)
                    taus.append(np.array([tau0[0], tau0[1], z2 - wz * z1]))
                for tau in taus:
                    tried += 1
                    if not full:                                 # 기준 원소로 먼저 거른다 (게이트 쓰임 · 빠르게) — full 은 다 본다 (최소 어긋남 기록)
                        dv, bij = dev_of(Y[groups[anc_el]] + tau, groups[anc_el])
                        if dv > max(tol, 0.5):
                            continue
                    worst, allbij = 0.0, True
                    for e, idx in groups.items():
                        dv, bij = dev_of(Y[idx] + tau, idx)
                        worst = max(worst, dv)
                        allbij = allbij and bij
                    better, hit = best is None or worst < best["dev_A"], worst <= tol and allbij
                    if not (better or hit):
                        continue                                 # 기록을 안 바꾸는 시도는 꼴 · 행렬을 안 적는다 (full 은 시도가 많다)
                    rec = {"op": op_class(W2, wz), "W": W.round(6).tolist(), "tau": np.asarray(tau).round(4).tolist(), "dev_A": round(worst, 4),
                           "bijective": bool(allbij)}
                    if better:
                        best = rec
                    if hit:
                        if not full:
                            return {"ok": True, **rec, "n_tried": tried}
                        if good is None or worst < good["dev_A"]:
                            good = rec
    if full:
        return {"ok": good is not None, "op": (good or {}).get("op"), "dev_A": (good or {}).get("dev_A"), "best": best,
                "dev_min_A": None if best is None else best["dev_A"], "n_tried": tried, "full": True}
    return {"ok": False, "op": None, "dev_A": None, "best": best, "n_tried": tried}


def eq4_record(eq):
    """개정 2 ② — equal_gb(full=True) 결과 → 후보 기록 (게이트 아님): ok (0.05 Å 안 · 1:1 연산 있음) ·
    dev_min_A (다대일 최근접 거리 목적함수의 연속 이동 최솟값에 대한 상한 Å · 1:1 대응 상한 아님 · 시도 없으면 None) ·
    op · bijective (비게이팅 기록) · n_tried · op_ok · dev_ok_A (ok 일 때 그 연산)."""
    b = eq.get("best") or {}
    ok = bool(eq.get("ok"))
    return {"ok": ok, "dev_min_A": eq.get("dev_min_A"), "dev_min_objective": "many_to_one_nearest_neighbor_upper_bound",
            "op": b.get("op"), "bijective": None if b.get("bijective") is None else bool(b.get("bijective")), "n_tried": eq.get("n_tried"),
            "op_ok": eq.get("op") if ok else None, "dev_ok_A": eq.get("dev_A") if ok else None}


def rmsd_match(A, B, cell2):
    """⑬ 원소별 대응 (헝가리안) 의 RMSD — 면내 최소상 · z 는 펼친 그대로 (Å)."""
    from scipy.optimize import linear_sum_assignment
    u1, u2 = cell2
    Bm = np.array([u1[:2], u2[:2]]).T
    Bi = np.linalg.inv(Bm)
    ea, eb = np.array(A.get_chemical_symbols()), np.array(B.get_chemical_symbols())
    tot, n = 0.0, 0
    for e in set(ea):
        ia, ib = np.where(ea == e)[0], np.where(eb == e)[0]
        if len(ia) != len(ib):
            return float("inf")
        d = A.positions[ia][:, None, :] - B.positions[ib][None, :, :]
        f = d[..., :2] @ Bi.T
        f -= np.round(f)
        d[..., :2] = f @ Bm.T
        D = (d ** 2).sum(axis=2)
        r, cidx = linear_sum_assignment(D)
        tot += float(D[r, cidx].sum())
        n += len(ia)
    return math.sqrt(tot / n)


# ─────────────────────────────── 주어진 쌍결정 (Xie 등) ───────────────────────────────
def _z_unwrapped(atoms):
    return (atoms.get_scaled_positions(wrap=False)[:, 2] % 1.0) * atoms.cell.array[2, 2]


def find_cuts(atoms, win=4.0):
    """이완된 쌍결정에서 두 입계 자리 찾기 — z ≈ 0 · c/2 둘레 ±win 의 원자 틈 쌍 가운데 두 알갱이가 다 화학량론 · PS₄ 온전한 것.
    반환 [{z1, z2, w1, w2, labels}] (좁은 틈 쪽이 넓은 순 · 없으면 빈 목록)."""
    c = atoms.cell.array[2, 2]
    z = _z_unwrapped(atoms)
    zs = np.sort(z)
    gaps = []
    for k in range(len(zs)):
        lo, hi = zs[k], (zs[k + 1] if k + 1 < len(zs) else zs[0] + c)
        if hi - lo > 0.05:
            gaps.append(((0.5 * (lo + hi)) % c, hi - lo))
    near = lambda g, ref: min(abs(g - ref), c - abs(g - ref)) <= win
    g1 = [g for g in gaps if near(g[0], 0.0)]
    g2 = [g for g in gaps if near(g[0], c / 2.0)]
    try:
        units, _ = S.ps4_units(atoms)
    except SlabError:
        return []
    out = []
    for a, wa in g1:
        for b, wb in g2:
            lab = np.where(((z - a) % c) < ((b - a) % c), 0, 1)
            if check_stoich(atoms, lab)["ok"] and check_ps4(atoms, lab, units)["ok"]:
                out.append({"z1": float(a), "z2": float(b), "w1": float(wa), "w2": float(wb), "labels": lab})
    out.sort(key=lambda r: -min(r["w1"], r["w2"]))
    return out


GIVEN_GATE_RULE = ("주어진 쌍결정 (Xie 셋 · 외부 이완 구조 · V1 · V2 · ⑬ 양성 기준) — ① 화학량론 · PS₄ 만 게이트 · ③ 쌍극자 · ④ 두 입계 같음은 기록만 "
                   "(개정 1 ③④_Xie) · 우리가 짓는 θ 쌍결정은 ①–④ 다 게이트 (enumerate_candidates)")


def check_given(path):
    """주어진 쌍결정 (Xie 셋 등) 의 ① · ③ · ④ — 셀 경계 = 여는 입계 (gb_rigid_separation 관례) · gate = ① 만 (③ · ④ 는 기록 · 개정 1 ③④_Xie)."""
    at = read_structure(path)
    cuts = find_cuts(at)
    rec = {"path": _rel(path), "sha256": _sha(path),
           "n_atoms": len(at), "area_A2": round(float(np.linalg.norm(np.cross(at.cell.array[0], at.cell.array[1]))), 3),
           "c_A": round(float(at.cell.array[2, 2]), 3), "n_cut_pairs": len(cuts)}
    rec["dipole_open_cell_boundary"] = dipole_open(at)
    if not cuts:
        rec.update({"stoich_ps4": {"ok": False, "flags": ["z≈0 · c/2 둘레에 화학량론 · PS₄ 온전한 절단 쌍이 없다"]}, "equal_gb": None})
    else:
        cu = cuts[0]
        rec["cuts"] = {"z1": round(cu["z1"], 3), "z2": round(cu["z2"], 3), "gap1_A": round(cu["w1"], 3), "gap2_A": round(cu["w2"], 3),
                       "n_fu": check_stoich(at, cu["labels"])["n_fu"]}
        rec["stoich_ps4"] = {"ok": True}
        rec["equal_gb"] = equal_gb(at, cu["z1"], cu["z2"])
    rec["gate"] = {"ok": bool(rec["stoich_ps4"]["ok"]), "rule": GIVEN_GATE_RULE, "gated": ["stoich_ps4"],
                   "record_only": ["dipole_open_cell_boundary", "equal_gb"]}
    return rec


# ─────────────────────────────── 후보 (①–⑤ + ④) ───────────────────────────────
def t_grid(u1, u2, step=T_STEP_MAX):
    n1 = int(math.ceil(np.linalg.norm(u1) / step - 1e-9))
    n2 = int(math.ceil(np.linalg.norm(u2) / step - 1e-9))
    return n1, n2, [(i, j, (i / n1) * np.asarray(u1) + (j / n2) * np.asarray(u2)) for i in range(n1) for j in range(n2)]


CUT_RULE = ("평면 아닌 자르기 (개정 1 ②) — 배정 높이 (PS₄ = P 의 z 로 통째 · 나머지 = 제 z) 로 나눈다 · z0 후보 = 한 주기 안 정렬한 배정 높이의 "
            f"이웃 사이 가운데 전부 (차 ≤ {H_TIE:g} Å 는 같은 높이 · 개정 2 ⑥ · 같은 나눔은 하나) · 틈 폭 문턱 없음 (겹침은 ⑤ 1.5 Å) · "
            "① · ③ · ⑤ 를 넘는 것만 후보 (④ 는 기록만 · 개정 2 ②)")
V3_NOT_OPENED = "섞임 (δ 0 에서 이 입계를 z 면 하나로 못 가름) — 안 엶 (개정 2 ④)"


def count_summary(sets, variant, n_terms, n_grid):
    """(꼴) 의 개수 (개정 2) — 끝면 · 게이트별 통과 · 겹침 · 후보 · 후보가 있는 끝면 · ④ 기록 (0.05 Å 안 · 1:1 연산이 없는 후보 · 게이트 아님) ·
    입계마다 (① · ②) 섞이는 끝면 · 그 입계를 열 수 있는 후보 (δ 0 · 만든 그대로) · δ 최대에서 갈리는 후보 (기록) · V3 입력 점검 통과 (counts 만)."""
    rs = [r for r in sets if r["variant"] == variant]
    ncand = lambda pred: sum(len(r["translations"]) for r in rs if pred(r))   # noqa: E731
    v3 = any("v3_check" in t for r in rs for t in r["translations"])
    out = {"terms": n_terms, "t_grid_n": n_grid,
           "pass_stoich": sum(1 for r in rs if r["stoich_ok"]),
           "pass_stoich_ps4": sum(1 for r in rs if r["stoich_ok"] and r["ps4_ok"]),
           "pass_stoich_ps4_dipole": sum(1 for r in rs if r["stoich_ok"] and r["ps4_ok"] and r["dipole_ok"]),
           "n_overlap": sum(r["n_overlap"] for r in rs), "eq4_fail": sum(r["n_eq4_fail"] for r in rs),
           "candidates": ncand(lambda r: True),
           "terms_with_candidates": sum(1 for r in rs if r["translations"])}
    for k in GBS:
        a = GB_ASCII[k]
        out[f"terms_mixing_{a}"] = sum(1 for r in rs if not r["separable_delta0"][k])
        out[f"candidates_open_{a}"] = ncand(lambda r, k=k: r["separable_delta0"][k])
        out[f"candidates_sep_delta_max_{a}"] = ncand(lambda r, k=k: r["separable_delta_max"][k])
        out[f"candidates_v3check_{a}"] = (sum(1 for r in rs for t in r["translations"] if (t.get("v3_check") or {}).get(k, {}).get("ok"))
                                          if v3 else None)
    out["candidates_open_both"] = ncand(lambda r: all(r["separable_delta0"][k] for k in GBS))
    return out


def enumerate_candidates(bulk_atoms, key, variants=VARIANTS, grain_min=GRAIN_MIN_A, progress=None, v3_check=False):
    """벌크 · 면 → 꼴 × 끝면 × 이동 후보 (개정 2: ① ② ③ ⑤ 를 넘은 것 · ④ 는 기록만 · 0 이면 0). 에너지 없음.
    끝면마다 입계마다 (① 셀 가운데 · ② 셀 경계) z 틈 · 갈림 (δ 0 · δ 최대 · 만든 그대로 · 이동과 무관) · 후보마다 ④ 최소 어긋남 (eq4) ·
    v3_check = 후보마다 입계마다 V3 입력 점검 (to_boundary → v3_input_check · 섞인 입계는 '안 엶' · 기록만 · counts 가 켠다)."""
    bc = bulk_cells(bulk_atoms)
    p = PLANES[key]
    pc = plane_cell(bc["prim"], bc["conv"], p["hkl"])
    ob = oriented_bulk(bc["basis"], pc)
    n = n_layers_for(pc["d"], grain_min)
    nd = n * pc["d"]
    h, _ = assign_heights(ob)
    terms = terminations(ob, pc["d"], h=h)
    n1, n2, grid = t_grid(pc["u1"], pc["u2"])
    out = {"plane": key, "csl": csl_check(key), "bulk_fcc": bc["fcc"], "bulk_n_fu_cell": bc["n_fu"], "fcc_dev_A": bc["fcc_dev_A"],
           "u1": pc["u1"].tolist(), "u2": pc["u2"].tolist(), "d_A": pc["d"], "area_A2": pc["area"], "n_layers": n, "nd_A": nd,
           "n_atoms": 2 * n * len(bc["basis"]), "t_grid": [n1, n2], "gaps_A": list(GAPS), "cut_rule": CUT_RULE, "h_tie_A": H_TIE,
           "height_group_width_max_A": round(max(height_groups(h, pc["d"])), 8), "sigma_bar": SIGMA_BAR, "eq4_rule": EQ4_RULE, "sep_rule": SEP_RULE,
           "gb_pair": GB_PAIR, "report_variants": list(REPORT_VARIANTS),
           "assign_heights_A": np.round(h, 8).tolist(), "terminations": terms, "sets": [],
           "s": pc["s"].tolist(), "oriented_bulk": {"symbols": ob.get_chemical_symbols(), "positions": ob.positions.round(8).tolist(),
                                                    "cell": ob.cell.array.round(10).tolist()}}
    for v in variants:
        for tm in terms:
            syms, pos = make_grain(ob, pc, n, tm["z0"], h=h)
            gk = grain_ok(syms, pos, pc["u1"], pc["u2"])
            at0, lab = assemble(syms, pos, pc["u1"], pc["u2"], nd, v, (0.0, 0.0, 0.0), 0.0)
            dp = dipole_open(at0, lab)                     # 꼴 · 끝면만으로 정해진다 (t · δ 와 무관 — 두 알갱이가 다 중성)
            g0 = gb_gap_pair(at0, lab)                     # 입계마다 z 틈 (δ 0 · 이동 무관 · 음수 = 그 입계에서 두 알갱이가 z 로 섞인다)
            gx = gb_gap_pair(*assemble(syms, pos, pc["u1"], pc["u2"], nd, v, (0.0, 0.0, 0.0), max(GAPS)))    # δ 최대 (기록)
            rec = {"variant": v, "term": tm["id"], "z0_A": tm["z0"], "h_step_A": tm["h_step_A"], "n_ps4_straddle": tm["n_ps4_straddle"],
                   "stoich_ok": bool(gk["stoich_ok"]), "ps4_ok": bool(gk["ps4_ok"]), "dipole_e_per_A": round(dp["pz_per_A_e_A"], 6), "dipole_ok": bool(dp["ok"]),
                   "z_gap_delta0_A": {k: round(g0[k], 6) for k in GBS}, "separable_delta0": {k: bool(g0[k] > SEP_MIN) for k in GBS},
                   "separable_delta_max": {k: bool(gx[k] > SEP_MIN) for k in GBS},
                   "grain1": {"symbols": syms, "positions": np.round(pos, 6).tolist()},
                   "translations": [], "n_overlap": 0, "n_eq4_fail": 0, "ops": {}}
            if gk["ok"] and dp["ok"]:
                for i, j, t in grid:
                    at, lab = assemble(syms, pos, pc["u1"], pc["u2"], nd, v, t, 0.0)
                    ov = overlap_min(at, lab)
                    if ov < OVERLAP_MIN:
                        rec["n_overlap"] += 1
                        continue
                    eq = eq4_record(equal_gb(at, full=True))        # ④ 기록만 (개정 2 ②) — 걸려도 후보에 남긴다
                    if eq["ok"]:
                        rec["ops"][eq["op_ok"]] = rec["ops"].get(eq["op_ok"], 0) + 1
                    else:
                        rec["n_eq4_fail"] += 1
                    tr = {"i": i, "j": j, "t_A": np.round(t, 6).tolist(), "overlap_min_A": round(ov, 3), "eq4": eq}
                    if v3_check:
                        tr["v3_check"] = {k: (v3_input_check(to_boundary(at, lab, k)[0]) if rec["separable_delta0"][k]
                                              else {"ok": False, "why": V3_NOT_OPENED}) for k in GBS}
                    rec["translations"].append(tr)
            if progress:
                progress(v, tm["id"], len(rec["translations"]))
            out["sets"].append(rec)
    out["counts"] = {v: count_summary(out["sets"], v, len(terms), n1 * n2) for v in variants}
    return out


# ─────────────────────────────── selftest ───────────────────────────────
def _xie(name):
    return os.path.join(XIE_DIR, name + ".json")


def _xie_reconstruct(name, variant="rot"):
    """⑬ 양성 — Xie 아래 알갱이를 슬랩으로 · 같은 만들기 (꼴 · t 격자 ≤ 0.5 Å · δ 격자 0.25 Å) 의 후보 전부 가운데
    Xie 상태에 가장 가까운 것의 RMSD (원소별 대응). 먼저 P 만으로 후보를 줄이고 (가까운 4 점) 그다음 전 원자.
    슬랩 한 층 두께 d = 알갱이 안 P 층 간격 평균 (이완 구조라 벌크 d 가 없다) · nd = 층 수 × d · Xie c 와 가장 가까운 δ 두 점."""
    at = read_structure(_xie(name))
    cuts = find_cuts(at)
    if not cuts:
        return {"ok": False, "why": "절단 쌍 없음"}
    cu = cuts[0]
    c = at.cell.array[2, 2]
    u1, u2 = at.cell.array[0], at.cell.array[1]
    z = _z_unwrapped(at)
    lab = cu["labels"]
    g1 = np.where(lab == 0)[0]
    el = np.array(at.get_chemical_symbols())
    P1 = at.positions[g1].copy()
    P1[:, 2] = (z[g1] - cu["z1"]) % c
    zP = np.sort(P1[el[g1] == "P", 2])
    cl = [[zP[0]]]
    for x in zP[1:]:                                # P 층 (1 Å 안은 같은 층) — 층마다 P 가 여럿일 수 있다 (111_0.45 = 층마다 2)
        (cl[-1].append(x) if x - cl[-1][-1] < 1.0 else cl.append([x]))
    zc = [float(np.mean(v)) for v in cl]
    d = (zc[-1] - zc[0]) / (len(zc) - 1)
    nd = len(zc) * d
    syms = list(el[g1])
    zmin, zmax = P1[:, 2].min(), P1[:, 2].max()
    ref = at.copy()
    rp = ref.positions.copy()
    rp[:, 2] = (z - cu["z1"]) % c
    ref.positions = rp
    isP = np.array([e == "P" for e in el])
    refP = ref[isP]
    n1, n2, grid = t_grid(u1, u2)
    cand_d = sorted(GAPS, key=lambda g: abs(g - (c / 2.0 - nd)))[:2]

    def build(t, dd):
        bi, _ = assemble(syms, P1, u1, u2, nd, variant, t, dd)
        bp = bi.positions.copy()
        bp[:, 2] = bp[:, 2] + 0.5 * (zmax + zmin - nd - dd)     # 입계 1 가운데 0 → 슬랩 틀 (cut1 = 0) 로 되돌린다
        bi.positions = bp
        return bi
    rough = []
    for i, j, t in grid:
        for dd in cand_d:
            bi = build(t, dd)
            rough.append((rmsd_match(bi[np.array([e == "P" for e in bi.get_chemical_symbols()])], refP, (u1, u2)), i, j, dd))
    rough.sort()
    best = (float("inf"), None)
    for _, i, j, dd in rough[:4]:
        bi = build((i / n1) * u1 + (j / n2) * u2, dd)
        ri = rmsd_match(bi, ref, (u1, u2))
        if ri < best[0]:
            best = (ri, {"t_frac": [i / n1, j / n2], "delta_A": dd})
    return {"ok": best[0] <= RMSD_MAX, "rmsd_A": round(best[0], 4), "at": best[1], "n_layers": len(zc), "d_A": round(d, 4),
            "n_candidates": len(grid) * len(cand_d)}


def _selftest():
    import tempfile
    ok = bad = 0
    npn = {"P": 0, "N": 0}         # 양성 (P…) · 음성 (N…) 시험 수 — 이름 첫 글자
    t0 = time.time()

    def ck(name, cond, info=""):
        nonlocal ok, bad
        npn["N" if name.startswith("N") else "P"] += 1
        if cond:
            ok += 1
        else:
            bad += 1
            print(f"  FAIL {name} {info}", flush=True)
            if os.environ.get("GB_SELFTEST_FAILFAST"):
                raise SystemExit(1)

    # ── 양성 P1: Σ · 각 · 넓이 · 층 간격 · 원자 수 (카드 §1b · a 10.08 Å · Li 24g 시험 고정물로 셈)
    for k in ("111", "112", "210", "110", "100"):
        r = csl_check(k)
        ck(f"P1 Σ·각 {k}", r["ok"], r["flags"])
    bulk = scaled_cubic(read_structure(TEST_BULK), A_REF)
    bc = bulk_cells(bulk)
    ck("P1 시험 벌크 fcc 주기 (화학식 1)", bc["fcc"] and bc["n_fu"] == 1, (bc["fcc"], bc["n_fu"], bc["fcc_dev_A"]))
    for k in ("111", "112", "210", "110", "100"):
        p = PLANES[k]
        pc = plane_cell(bc["prim"], bc["conv"], p["hkl"])
        n = n_layers_for(pc["d"])
        ck(f"P1 넓이 {k}", abs(pc["area"] - p["area_A2"]) <= 0.1, round(pc["area"], 3))
        ck(f"P1 층 간격 {k}", abs(pc["d"] - p["d_A"]) <= 0.002, round(pc["d"], 4))
        ck(f"P1 원자 수 {k}", 2 * n * len(bc["basis"]) == p["n_atoms"], 2 * n * len(bc["basis"]))
        ck(f"P1 c ⟂ ab {k}", abs(pc["u1"][2]) < 1e-9 and abs(pc["u2"][2]) < 1e-9 and abs(pc["s"][2] - pc["d"]) < 1e-9)
    # ── 음성 N6: 틀린 Σ · 틀린 각
    ck("N6 틀린 Σ (111 에 5)", not csl_check("111", sigma=5)["ok"])
    ck("N6 틀린 Σ (210 에 3)", not csl_check("210", sigma=3)["ok"])
    ck("N6 틀린 각 (111 에 53.13)", not csl_check("111", angle=53.13)["ok"])
    ck("N6 틀린 축 (210 에 [1-10])", not csl_check("210", axis=(1, -1, 0))["ok"])
    # ── 양성 P2: Xie 셋 — ① 화학량론 · PS₄ (절단 찾기) · ④ (어느 연산 · 얼마) · ③ 쌍극자 — 이완 구조라 0.05 Å 는 111_0.45 만 넘는다 (보고)
    xie = {}
    for nm in ("010_0.25", "111_0.45", "110_0.47"):
        r = check_given(_xie(nm))
        xie[nm] = r
        ck(f"P2 Xie {nm} 화학량론 · PS₄ 절단 있음", r["n_cut_pairs"] >= 1, r.get("stoich_ps4"))
    e111 = xie["111_0.45"]["equal_gb"]
    ck("P2 Xie 111_0.45 ④ 통과 = 2₁ 나사 ≤ 0.05 Å", e111["ok"] and e111["op"] == "2₁ 나사 (법선)", e111)
    at10 = read_structure(_xie("010_0.25"))
    cu10 = find_cuts(at10)[0]
    e10 = equal_gb(at10, cu10["z1"], cu10["z2"], tol=0.2)
    ck("P2 Xie 010_0.25 ④ 은 0.2 Å 에서 (이완 구조) · 0.05 Å 에서는 못 넘음", e10["ok"] and not xie["010_0.25"]["equal_gb"]["ok"], (e10, xie["010_0.25"]["equal_gb"]))
    e110 = equal_gb(read_structure(_xie("110_0.47")), tol=1.0)
    ck("P2 Xie 110_0.47 두 입계가 1 Å 안에서도 같지 않다 (보고 · 카드 ⑬ 과 어긋남)", not e110["ok"] and not xie["110_0.47"]["equal_gb"]["ok"], e110)
    for nm in ("010_0.25", "111_0.45"):
        ck(f"P2 Xie {nm} ③ 쌍극자 통과", xie[nm]["dipole_open_cell_boundary"]["ok"], xie[nm]["dipole_open_cell_boundary"])
    ck("P2 Xie 110_0.47 ③ 쌍극자 걸림 (+0.014 e/Å · 보고)", not xie["110_0.47"]["dipole_open_cell_boundary"]["ok"])
    for nm in ("010_0.25", "111_0.45", "110_0.47"):           # 개정 1 ③④_Xie — 주어진 쌍결정은 ① 화학량론 · PS₄ 만 게이트 · ③ · ④ 는 기록만
        g = xie[nm]["gate"]
        ck(f"P2 Xie {nm} 게이트 = ① 만 (통과) · ③ · ④ 는 기록만", g["ok"] and g["gated"] == ["stoich_ps4"]
           and set(g["record_only"]) == {"dipole_open_cell_boundary", "equal_gb"}, g)
    ck("P2 Xie 110_0.47 ③ · ④ 가 걸려도 게이트 통과 (기록만 · 개정 1 ③④_Xie)", xie["110_0.47"]["gate"]["ok"]
       and not xie["110_0.47"]["equal_gb"]["ok"] and not xie["110_0.47"]["dipole_open_cell_boundary"]["ok"])
    # ── 양성 P3: Xie 재현 — 같은 만들기 (rot · t 격자 ≤ 0.5 Å · δ 격자 0.25 Å) 의 가장 가까운 후보 RMSD ≤ 0.4 Å
    rec = {}
    for nm in ("010_0.25", "111_0.45", "110_0.47"):
        rec[nm] = _xie_reconstruct(nm, "rot")
    for nm in ("010_0.25", "111_0.45", "110_0.47"):
        ck(f"P3 Xie 재현 {nm} (rot · 가장 가까운 후보 RMSD ≤ 0.4)", rec[nm]["ok"], rec[nm])
    # ── 음성 N7: 반사 꼴로는 Xie 010 이 안 나와야 한다 (RMSD > 0.4)
    r = _xie_reconstruct("010_0.25", "ref")
    ck("N7 Xie 010 을 ref 로 재현 못 함", not r["ok"], r)
    # ── 음성 N1–N5 (Xie 010 을 깨뜨린다)
    at = read_structure(_xie("010_0.25"))
    cu = find_cuts(at)[0]
    lab = cu["labels"]
    el = np.array(at.get_chemical_symbols())
    li = int(np.where(el == "Li")[0][0])
    a1 = at.copy()
    del a1[li]
    ck("N1 원자 하나 뺀 셀 → ① 걸림", not check_stoich(a1, np.delete(lab, li))["ok"])
    ck("N1 원자 하나 뺀 셀 → 절단 쌍 없음", not find_cuts(a1))
    with tempfile.TemporaryDirectory() as T:
        pj = os.path.join(T, "xie010_minus_li.json")
        json.dump({"relaxed_structures": structure_dict(a1)}, open(pj, "w", encoding="utf-8"))
        rg = check_given(pj)
        ck("N1 원자 하나 뺀 Xie 010 → 주어진 쌍결정 게이트 (①) 걸림", not rg["gate"]["ok"], rg["gate"])
    units, _ = S.ps4_units(at)
    p0 = next(iter(units))
    lab2 = lab.copy()
    lab2[units[p0][0][0]] = 1 - lab2[units[p0][0][0]]
    ck("N2 PS₄ 를 깬 절단 → ① PS₄ 걸림", not check_ps4(at, lab2)["ok"])
    a3 = at.copy()
    pp = a3.positions.copy()
    k3 = int(np.where((el == "Li") & (lab == 0))[0][0])
    pp[k3, 2] += 3.0
    a3.positions = pp
    ck("N3 극성 (Li 3 Å 옮김) → ③ 걸림", not dipole_open(a3)["ok"], dipole_open(a3))
    ck("N3 양성 대조 Xie 010 → ③ 통과", dipole_open(at)["ok"])
    # N4 겹침: 알갱이 2 원자 하나를 알갱이 1 맨 위 원자 위 1.2 Å 로 (문턱 1.5 와 돌연변이 0.5 사이)
    a4 = at.copy()
    pp = a4.positions.copy()
    g2 = lab == 1
    zr = (_z_unwrapped(at) - cu["z1"]) % at.cell.array[2, 2]
    top1 = int(np.where(lab == 0)[0][np.argmax(zr[lab == 0])])
    bot2 = int(np.where(g2)[0][np.argmin(zr[g2])])
    pp[bot2] = pp[top1] + np.array([0.0, 0.0, 1.2])     # 알갱이 2 원자 하나를 알갱이 1 맨 위 원자 바로 위 1.2 Å 로 (문턱 1.5 와 0.5 사이)
    a4.positions = pp
    ov4 = overlap_min(a4, lab)
    ck("N4 겹친 이동 (1.2 Å) → ⑤ 걸림", abs(ov4 - 1.2) < 1e-6 and ov4 < OVERLAP_MIN, ov4)
    ck("N4 양성 대조 Xie 010 → ⑤ 통과", overlap_min(at, lab) >= OVERLAP_MIN, overlap_min(at, lab))
    # N5 두 입계가 다른 배치 (Xie 111_0.45 = 0.05 Å 에서 나사로 통과하는 쌍결정을 깨뜨린다) → ④ 걸림
    a11 = read_structure(_xie("111_0.45"))
    cu11 = find_cuts(a11)[0]
    l11 = cu11["labels"]
    e11 = np.array(a11.get_chemical_symbols())
    a5 = a11.copy()
    pp = a5.positions.copy()
    pp[l11 == 1, 2] += 0.3
    a5.positions = pp
    ck("N5 두 입계 다름 (알갱이 2 z +0.3 · 틈 −0.3 / +0.3) → ④ 걸림", not equal_gb(a5, cu11["z1"], cu11["z2"])["ok"])
    a5b = a11.copy()
    pp = a5b.positions.copy()
    kk = int(np.where((e11 == "Li") & (l11 == 1))[0][0])
    pp[kk, 0] += 0.3
    a5b.positions = pp
    ck("N5 한 입계 쪽 Li 하나 0.3 Å → ④ 걸림", not equal_gb(a5b, cu11["z1"], cu11["z2"])["ok"])
    # 유도 확인 (조정 에이전트 12-08): rot 쌍정은 알갱이 2 를 면내로 아무만큼 밀어도 2₁ 나사로 같음이 남는다 (양성)
    a5c = a11.copy()
    pp = a5c.positions.copy()
    pp[l11 == 1, :2] += np.array([0.37, -0.81])
    a5c.positions = pp
    a5c.wrap()
    r5c = equal_gb(a5c, cu11["z1"], cu11["z2"])
    ck("P4 알갱이 2 면내 임의 이동 → ④ 그대로 (2₁ 나사)", r5c["ok"] and r5c["op"] == "2₁ 나사 (법선)", r5c)
    # ── 개정 1 ① 벌크 = comp1 V0 — 읽기 (파일 sha256 · 격자 그대로) · 거부 (sha256 다름 · 격자 없음 · 없는 파일 · 옛 시험 벌크)
    cb, cinfo = read_bulk()
    ck("P10 comp1 V0 읽기 = sha256 · 52 원자 · Li₂₄P₄S₂₀Cl₄ · 입방 a 10.0551 Å (파일 격자 그대로)", cinfo["sha256"] == COMP1_SHA256
       and cinfo["n_atoms"] == 52 and cinfo["composition"] == {"Cl": 4, "Li": 24, "P": 4, "S": 20} and abs(cinfo["a_A"] - 10.055096) < 1e-4
       and all(abs(x - 90.0) < 1e-6 for x in cinfo["cellpar"][3:]) and max(cinfo["cellpar"][:3]) - min(cinfo["cellpar"][:3]) < 1e-6, cinfo)
    cbc = bulk_cells(cb)
    ck("P10 comp1 fcc 주기 · 원시 화학식 1 · 바탕 13 원자", cbc["fcc"] and cbc["n_fu"] == 1 and len(cbc["basis"]) == 13,
       (cbc["fcc"], cbc["n_fu"], cbc["fcc_dev_A"]))

    def _refused(f):
        try:
            f()
        except BulkRefuse:
            return True
        return False

    def _raises_slab(f):
        try:
            f()
        except SlabError:
            return True
        return False
    with tempfile.TemporaryDirectory() as T:
        L = open(COMP1_BULK, encoding="utf-8").read().split("\n")
        m = re.search(r"\d(?=\s)", L[2])
        p_edit = os.path.join(T, "comp1_edit.xyz")
        open(p_edit, "w", encoding="utf-8").write("\n".join(L[:2] + [L[2][:m.start()] + str((int(m.group()) + 1) % 10) + L[2][m.end():]] + L[3:]))
        ck("N10 숫자 하나 고친 comp1 → 거부 (sha256)", _refused(lambda: read_bulk(p_edit)))
        ck("N10 대조: 같은 파일 · sha 대조 끔 (want_sha None · 시험만) → 읽힘", not _refused(lambda: read_bulk(p_edit, None)))
        p_nolat = os.path.join(T, "comp1_nolat.xyz")
        open(p_nolat, "w", encoding="utf-8").write("\n".join([L[0], re.sub(r'pbc="[^"]*"\s*', "", re.sub(r'Lattice="[^"]*"\s*', "", L[1]))] + L[2:]))
        ck("N10 격자 지운 comp1 (sha 대조 끔) → 거부 (격자를 어림하지 않는다)", _refused(lambda: read_bulk(p_nolat, None)))
        ck("N10 없는 파일 → 거부", _refused(lambda: read_bulk(os.path.join(T, "none.xyz"))))
    ck("N10 옛 시험 벌크 (cif · Li 24g 이상 모형) → 거부 (카드 벌크 아님)", _refused(lambda: read_bulk(TEST_BULK)))

    # ── 개정 1 ② 평면 아닌 자르기 (comp1 · 다섯 면) — 배정 높이 · 끝면 · 나눔 · 알갱이 ①
    def _heights_brute(ob):
        """배정 높이를 따로 셈 — S 마다 (−3…3)³ 상의 P 를 다 훑어 R_PS 안 P 상 하나 → 그 z · 둘 이상이면 None · 없으면 (자유 S) 제 z."""
        el = np.array(ob.get_chemical_symbols())
        pos, cell = ob.positions, ob.cell.array
        hb = pos[:, 2].astype(float).copy()
        shifts = np.array(list(product(range(-3, 4), repeat=3)), float) @ cell
        for j in np.where(el == "S")[0]:
            hits = [pos[p] + s for p in np.where(el == "P")[0] for s in shifts if np.linalg.norm(pos[p] + s - pos[j]) < S.R_PS]
            if len(hits) > 1:
                return None
            if hits:
                hb[j] = float(hits[0][2])
        return hb

    def _cuts_ok(h, d, z0s):
        """높이 틈 (이웃 배정 높이 차 > H_TIE · 주기 끝 → 처음 포함) 마다 z0 가 꼭 하나 · 그 틈의 가운데 (terminations 와 따로 셈)."""
        v = np.sort(np.mod(np.asarray(h, float), d))
        gaps_ = [(float(v[i]), float(v[i + 1]) if i + 1 < len(v) else float(v[0]) + d) for i in range(len(v))]
        gaps_ = [(a_, b_) for a_, b_ in gaps_ if b_ - a_ > H_TIE]
        hit = [0] * len(gaps_)
        for z in z0s:
            for gi, (a_, b_) in enumerate(gaps_):
                for zc in (float(z) % d, float(z) % d + d):
                    if a_ < zc < b_:
                        if abs(zc - 0.5 * (a_ + b_)) > 1e-9:
                            return False
                        hit[gi] += 1
        return len(z0s) == len(gaps_) and all(x == 1 for x in hit)
    cpcs = {}
    N_TERMS_COMP1 = {"111": 7, "112": 9, "210": 9, "110": 9, "100": 5}     # H_TIE 0.01 (개정 2 ⑥) — 옛 1e-6 은 다섯 면 다 9
    for k in PLANES:
        pc = plane_cell(cbc["prim"], cbc["conv"], PLANES[k]["hkl"])
        ob = oriented_bulk(cbc["basis"], pc)
        n = n_layers_for(pc["d"])
        h, _ = assign_heights(ob)
        cpcs[k] = (pc, ob, h, n)
        hb = _heights_brute(ob)
        ck(f"P11 {k} 배정 높이 = PS₄ 의 S 는 붙은 P 상의 z · 나머지는 제 z (상 전수 훑기와 같다)", hb is not None and np.allclose(h, hb, atol=1e-9))
        terms = terminations(ob, pc["d"], h=h)
        ck(f"P11 {k} 끝면 z0 = 높이 틈마다 하나 · 틈 가운데 (따로 셈)", _cuts_ok(h, pc["d"], [t["z0"] for t in terms]), len(terms))
        ck(f"P14 {k} 끝면 {N_TERMS_COMP1[k]} (H_TIE 0.01 · 옛 1e-6 이면 9) · 합친 높이 묶음 폭 ≤ 0.0031 Å (사슬이 0.01 을 안 넘는다)",
           len(terms) == N_TERMS_COMP1[k] and len(terminations(ob, pc["d"], tie=1e-6, h=h)) == 9 and max(height_groups(h, pc["d"])) <= 0.0031,
           (len(terms), max(height_groups(h, pc["d"]))))
        ck(f"P11 {k} 나눔 표지가 다 다르다 (같은 나눔은 하나)", len({tuple(t["k0"]) for t in terms}) == len(terms))
        good = len(terms) >= 1
        for tm in terms:
            syms, pos = make_grain(ob, pc, n, tm["z0"], h=h)
            g = grain_ok(syms, pos, pc["u1"], pc["u2"])
            good = good and g["stoich_ok"] and g["ps4_ok"] and len(syms) == n * len(ob)
        ck(f"P11 {k} 끝면 ≥ 1 · 모두 알갱이 ① 통과 (화학식째 · PS₄ 통째 · 옛 평면 자르기는 112 · 210 에서 0)", good, len(terms))
    # 음성 N11: 평면 자르기 (h = 제 z) 로 PS₄ 하나의 P 와 맨 위 S 사이를 자르면 PS₄ 가 갈린다 · 같은 z0 를 배정 높이로 자르면 통째
    pc, ob, h, n = cpcs["111"]
    units, _ = S.ps4_units(ob)
    p0 = next(iter(units))
    zbad = 0.5 * (ob.positions[p0, 2] + max(ob.positions[j, 2] + float((np.asarray(sh) @ ob.cell.array)[2]) for j, sh, _ in units[p0]))
    syms, pos = make_grain(ob, pc, n, zbad, h=ob.positions[:, 2])
    gbad = grain_ok(syms, pos, pc["u1"], pc["u2"])
    ck("N11 평면 자르기 (h = 제 z) 가 PS₄ 를 가르면 → ① PS₄ 걸림 (화학량론은 맞음)", gbad["stoich_ok"] and not gbad["ps4_ok"], gbad)
    syms, pos = make_grain(ob, pc, n, zbad, h=h)
    ck("N11 대조: 같은 z0 를 배정 높이로 자르면 → ① 통과 (PS₄ 통째)", grain_ok(syms, pos, pc["u1"], pc["u2"])["ok"])

    # ── ③ 쌍극자 = 알갱이 표지로 펼친 z (rot = 알갱이 쌍극자 × 2 · ref = 0) · 입계 1 z 틈 (펼친 z) — 다섯 면 · 모든 끝면
    #    (셀 경계로 감은 z 는 ref 에서는 거울 짝이라 같고 · rot 에서는 섞인 끝면에서 값이 달라진다 — comp1 에서 rot 은 어느 쪽이든 ③ 이 걸린다)
    gap_ref, dip_ref, mixed, refsame = {}, {}, False, True
    for k in PLANES:
        pc, ob, h, n = cpcs[k]
        nd = n * pc["d"]
        okd = rotfail = True
        for tm in terminations(ob, pc["d"], h=h):
            syms, pos = make_grain(ob, pc, n, tm["z0"], h=h)
            q = np.array([FORMAL[e] for e in syms], float)
            pg = float((q * pos[:, 2]).sum() / pc["area"])                 # 알갱이 하나의 쌍극자 (자른 z 그대로 · 중성이라 원점 무관)
            ar, lr = assemble(syms, pos, pc["u1"], pc["u2"], nd, "rot", (0.0, 0.0, 0.0), 0.0)
            af, lf = assemble(syms, pos, pc["u1"], pc["u2"], nd, "ref", (0.0, 0.0, 0.0), 0.0)
            okd = okd and abs(dipole_open(ar, lr)["pz_per_A_e_A"] - 2.0 * pg) < 1e-8 and abs(dipole_open(af, lf)["pz_per_A_e_A"]) < 1e-8
            rotfail = rotfail and abs(2.0 * pg) > DIPOLE_MAX and not dipole_open(ar, lr)["ok"]
            zu = unwrap_grains(af, lf)
            gap_ref[(k, tm["id"])] = {GB_EDGE: float(zu[lf == 0].min() + af.cell.array[2, 2] - zu[lf == 1].max()),
                                      GB_MID: float(zu[lf == 1].min() - zu[lf == 0].max())}
            dip_ref[(k, tm["id"])] = 2.0 * pg
            mixed = mixed or abs(dipole_open(ar)["pz_per_A_e_A"] - 2.0 * pg) > 1e-6
            refsame = refsame and abs(dipole_open(af)["pz_per_A_e_A"]) < 1e-8
        ck(f"P12 {k} ③ rot = 알갱이 쌍극자 × 2 · ref = 0 (모든 끝면 · 표지로 펼친 z)", okd)
        ck(f"P12 {k} rot ③ 걸림 — 모든 끝면 |p|/A > 1e-3 e/Å (개정 2 ② 'rot 는 ③ 에서 그대로' → ref 만)", rotfail)
    ck("P12 셀 경계로 감은 z 는 섞인 끝면에서 rot 값이 달라진다 — 표지로 펼치는 까닭이 comp1 에 있다", mixed)
    ck("P12 ref 는 감은 z 로도 0 (입계 1 을 가로지르는 원자가 거울 짝 · 기록)", refsame)
    ck("P12 (111) 에 두 알갱이가 z 로 섞인 끝면이 있다 (입계 ② z 틈 < 0 · 기록만)", any(g[GB_EDGE] < 0 for (k, _), g in gap_ref.items() if k == "111"))
    # comp1 rot ④ = 2₁ 나사 (평면 아닌 끝면에서도) · (111) ref ④ 안 됨 (극성 면)
    for k in ("111", "100"):
        pc, ob, h, n = cpcs[k]
        tm = terminations(ob, pc["d"], h=h)[0]
        syms, pos = make_grain(ob, pc, n, tm["z0"], h=h)
        n1, n2, grid = t_grid(pc["u1"], pc["u2"])
        ck(f"P5 {k} comp1 t 격자 간격 ≤ 0.5 Å", np.linalg.norm(pc["u1"]) / n1 <= T_STEP_MAX + 1e-9 and np.linalg.norm(pc["u2"]) / n2 <= T_STEP_MAX + 1e-9)
        a, lb = assemble(syms, pos, pc["u1"], pc["u2"], n * pc["d"], "rot", grid[len(grid) // 3][2], 0.5)
        e = equal_gb(a)
        ck(f"P5 {k} comp1 rot ④ = 2₁ 나사 (평면 아닌 끝면)", e["ok"] and e["op"] == "2₁ 나사 (법선)", e)
        if k == "111":
            a, lb = assemble(syms, pos, pc["u1"], pc["u2"], n * pc["d"], "ref", grid[len(grid) // 3][2], 0.5)
            ck("P5 111 comp1 ref ④ 안 됨 (극성 면)", not equal_gb(a)["ok"])

    # ── 개정 2 — H_TIE · 입계마다 섞임 · c/2 사본 · V3 입력 점검 (comp1 (111) · 구조만)
    hs_ = [0.0, 0.005, 1.0, 1.05, 2.0]
    cu_ = [(round(a_, 6), round(b_, 6)) for a_, b_ in height_cuts(hs_, 3.0)]
    ck("P14 H_TIE 0.01 — 0.005 Å 차는 같은 높이 (안 자름) · 0.05 Å 차는 자름 · 주기 끝 → 처음 틈 포함", H_TIE == 0.01
       and cu_ == [(0.005, 1.0), (1.0, 1.05), (1.05, 2.0), (2.0, 3.0)], cu_)
    ck("N14 대조: 문턱 1e-6 (옛 규칙) 이면 0.005 Å 차도 자른다 · 문턱 0.06 이면 0.05 Å 차도 안 자른다",
       len(height_cuts(hs_, 3.0, tie=1e-6)) == 5 and len(height_cuts(hs_, 3.0, tie=0.06)) == 3)
    ck("P14 같은 높이 묶음 폭 = 이웃 차 사슬 (0.005 · 0 · 0 · 0)", [round(x, 9) for x in height_groups(hs_, 3.0)] == [0.0, 0.0, 0.0, 0.005],
       height_groups(hs_, 3.0))
    pc, ob, h, n = cpcs["111"]
    nd = n * pc["d"]
    t111 = terminations(ob, pc["d"], h=h)
    n1, n2, grid = t_grid(pc["u1"], pc["u2"])

    def first_free(tm, variant="ref", want_v3=None):
        syms, pos = make_grain(ob, pc, n, tm["z0"], h=h)
        for i, j, t in grid:
            a_, l_ = assemble(syms, pos, pc["u1"], pc["u2"], nd, variant, t, 0.0)
            if overlap_min(a_, l_) < OVERLAP_MIN:
                continue
            if want_v3 is None or all(v3_input_check(to_boundary(a_, l_, k_)[0])["ok"] for k_ in GBS):
                return a_, l_
        return None, None
    gsep = {tm["id"]: gb_gap_pair(*assemble(*make_grain(ob, pc, n, tm["z0"], h=h), pc["u1"], pc["u2"], nd, "ref", (0.0, 0.0, 0.0), 0.0)) for tm in t111}
    ck("P15 (111) ref 만든 그대로 — 두 입계 z 틈이 같다 (거울 · 끝면마다) · 갈리는 끝면 4 · 섞이는 끝면 3",
       all(abs(g_[GB_MID] - g_[GB_EDGE]) < 1e-9 for g_ in gsep.values()) and sum(g_[GB_EDGE] > SEP_MIN for g_ in gsep.values()) == 4, gsep)
    tsep = max(t111, key=lambda tm: gsep[tm["id"]][GB_EDGE])          # 가장 넓게 갈리는 끝면 (만든 그대로)
    tmix = min(t111, key=lambda tm: gsep[tm["id"]][GB_EDGE])          # 가장 깊게 섞이는 끝면
    at_, lb_ = first_free(tsep, want_v3=True)
    g_ = gb_gap_pair(at_, lb_)
    zu_ = unwrap_grains(at_, lb_)
    k_top1 = int(np.where(lb_ == 0)[0][np.argmax(zu_[lb_ == 0])])       # 알갱이 1 꼭대기 원자 (입계 ① 쪽)
    k_bot1 = int(np.where(lb_ == 0)[0][np.argmin(zu_[lb_ == 0])])       # 알갱이 1 바닥 원자 (입계 ② 쪽)
    a_m = at_.copy()
    pp = a_m.positions.copy()
    pp[k_top1, 2] += g_[GB_MID] + 0.3
    a_m.positions = pp
    g_m = gb_gap_pair(a_m, lb_)
    ck("P15 입계마다 따로 — 알갱이 1 꼭대기 원자를 입계 ① 너머로 → ① 만 섞임 · ② 그대로", g_m[GB_MID] < 0 < SEP_MIN < g_m[GB_EDGE]
       and abs(g_m[GB_EDGE] - g_[GB_EDGE]) < 1e-9, (g_, g_m))
    a_e = at_.copy()
    pp = a_e.positions.copy()
    pp[k_bot1, 2] -= g_[GB_EDGE] + 0.3
    a_e.positions = pp
    g_e = gb_gap_pair(a_e, lb_)
    ck("N15 알갱이 1 바닥 원자를 입계 ② 너머로 → ② 만 섞임 · ① 그대로 (옛 '입계 1' 하나만 보면 ① 의 섞임을 못 본다)",
       g_e[GB_EDGE] < 0 < SEP_MIN < g_e[GB_MID] and abs(g_e[GB_MID] - g_[GB_MID]) < 1e-9, (g_, g_e))
    a2_, i2_ = to_boundary(at_, lb_, GB_EDGE)
    a1_, i1_ = to_boundary(at_, lb_, GB_MID)
    c_ = float(at_.cell.array[2, 2])
    sh_ = (i2_["centre_A"] - i1_["centre_A"]) % c_
    dz_ = np.mod(a1_.positions[:, 2] - a2_.positions[:, 2] - sh_ + c_ / 2, c_) - c_ / 2
    ck("P16 ① 사본 = ② 사본을 z 로만 옮긴 같은 결정 (원소 · 순서 · 셀 · x y 같음 · z 차 하나 · 만든 그대로면 꼭 c/2)",
       a1_.get_chemical_symbols() == a2_.get_chemical_symbols() == at_.get_chemical_symbols() and np.allclose(a1_.cell.array, a2_.cell.array)
       and np.abs(a1_.positions[:, :2] - a2_.positions[:, :2]).max() < 1e-12 and np.abs(dz_).max() < 1e-9 and abs(sh_ - c_ / 2) < 1e-9, (sh_, c_ / 2))
    from ase.calculators.lj import LennardJones
    es_ = []
    for a_ in (at_, a2_, a1_):
        b_ = a_.copy()
        b_.calc = LennardJones(sigma=2.3, epsilon=0.02, rc=6.0, smooth=True)       # relax_uma_d3 make_calc('lj') 와 같은 가짜 계산기
        es_.append(float(b_.get_potential_energy()))
    ck("P16 같은 가짜 에너지 (LJ · 원본 · ② · ① 사본 · 1e-6 eV 안)", max(es_) - min(es_) < 1e-6, es_)
    z1s, z2s = a1_.positions[:, 2], a2_.positions[:, 2]
    lo1 = int(np.where(lb_ == 1)[0][np.argmin(z2s[lb_ == 1])])          # ② 사본에서 알갱이 2 바닥 (입계 ① 쪽) 원자
    hi0 = int(np.where(lb_ == 0)[0][np.argmax(z2s[lb_ == 0])])          # ② 사본에서 알갱이 1 꼭대기 (입계 ① 쪽) 원자
    ck("P16 ① 사본의 셀 경계 = 입계 ① (경계 바로 위 = 알갱이 2 바닥 · 바로 아래 = 알갱이 1 꼭대기 · 알갱이 2 아래 반 · 1 위 반)",
       int(np.argmin(z1s)) == lo1 and int(np.argmax(z1s)) == hi0 and (z1s[lb_ == 1] < c_ / 2).all() and (z1s[lb_ == 0] > c_ / 2).all())
    ck("N16 ② 사본의 셀 경계 = 입계 ② (경계 바로 위 = 알갱이 1 바닥 · ① 사본과 다르다)", int(np.argmin(z2s)) == k_bot1 != lo1
       and (z2s[lb_ == 0] < c_ / 2).all() and (z2s[lb_ == 1] > c_ / 2).all())
    v1c, v2c = v3_input_check(a1_), v3_input_check(a2_)
    ck("P16 V3 입력 점검 (gb_rigid_separation geometry · ps_bonds_check · dip_region) — 갈리는 끝면의 ① · ② 사본 통과", v1c["ok"] and v2c["ok"], (v1c, v2c))
    am_, lm_ = first_free(tmix)
    xm1, xm2 = to_boundary(am_, lm_, GB_MID)[0], to_boundary(am_, lm_, GB_EDGE)[0]
    zm1, zm2, cm_ = xm1.positions[:, 2], xm2.positions[:, 2], float(am_.cell.array[2, 2])
    ck("N16 섞이는 끝면은 셀 경계로 옮겨도 두 알갱이가 경계를 넘나든다 (z 틈 < 0 · ① · ② 사본 다) — 그래서 z 틈으로 '안 엶'",
       gb_gap_pair(am_, lm_)[GB_MID] < 0 and gb_gap_pair(am_, lm_)[GB_EDGE] < 0
       and not ((zm1[lm_ == 1] < cm_ / 2).all() and (zm1[lm_ == 0] > cm_ / 2).all())
       and not ((zm2[lm_ == 0] < cm_ / 2).all() and (zm2[lm_ == 1] > cm_ / 2).all()))
    vm1, vm2 = v3_input_check(xm1), v3_input_check(xm2)
    ck("N16 그 ① 사본은 V3 입력 점검 (gb_rigid_separation ps_bonds_check) 에도 걸린다 (셀 경계를 가로지르는 P–S) · ② 사본은 P–S 가 안 갈려 통과 — "
       "P–S 점검만으로는 섞임을 다 못 잡는다 (기록 · 그래서 여는 판단은 z 틈)", vm1["ok"] is False and "가로지르는" in str(vm1["why"]) and vm2["ok"] is True,
       (vm1, vm2))
    ck("N16 모르는 입계 이름 → SlabError", _raises_slab(lambda: to_boundary(at_, lb_, "1")))

    # ── 개정 2 — comp1 (111) 개수 (구조만) · ④ 기록만 · ref 만 후보 · 입계마다 섞임 · V3 입력 점검 · σ̄ 표지
    with tempfile.TemporaryDirectory() as T:
        crec = counts_run(T, ("111",))
        s3 = crec.get("sigma3_111") or {}
        n111 = s3.get("candidates")
        pl = crec["planes"]["111"]
        sets = pl["sets"]
        cr, cro = pl["counts"]["ref"], pl["counts"]["rot"]
        ck("P13 (111) 14 묶음 (2 꼴 × 7 끝면) · rot ③ 다 걸림 · ref ③ 다 통과 (|p| < 1e-9)", len(sets) == 14
           and all(not r["dipole_ok"] for r in sets if r["variant"] == "rot")
           and all(r["dipole_ok"] and abs(r["dipole_e_per_A"]) < 1e-9 for r in sets if r["variant"] == "ref"), len(sets))
        ck("P13 (111) ref 겹침 + 후보 = 끝면 × t 격자 (④ 는 버린 까닭이 아니다 · 개정 2 ②)",
           cr["n_overlap"] + cr["candidates"] == cr["terms"] * cr["t_grid_n"] == 7 * 225, cr)
        ck("P13 Σ3 (111) 후보 = ref 425 · rot 0 (12-09 겹침 없는 481 − 합쳐진 두 끝면의 8 + 48) · '후보 있음' 표지", n111 == 425
           and cr["candidates"] == 425 and cro["candidates"] == 0 and "후보 있음" in s3.get("note", ""), (n111, cr["candidates"], cro["candidates"], s3))
        rows_c = list(csv.DictReader(open(os.path.join(T, "counts_candidates.csv"), encoding="ascii")))
        mm = [float(r["eq4_mismatch_min_A"]) for r in rows_c if r["eq4_mismatch_min_A"]]
        ck("P13 (111) ④ 기록만 — 후보마다 최소 어긋남 (0.5 Å 거르기 없는 전수) · 0.05 Å 를 넘은 후보도 남는다 (다 넘음 · 최소 > 0.5 Å · 12-09 진단과 같다)",
           len(rows_c) == 425 and len(mm) == 425 and cr["eq4_fail"] == 425 and min(mm) > 0.5 and all(r["eq4_ok"] == "0" for r in rows_c),
           (len(rows_c), len(mm), min(mm) if mm else None, cr["eq4_fail"]))
        ck("P13 (111) 입계마다 — 섞이는 끝면 ① 3 · ② 3 · 열 수 있는 후보 ① 381 · ② 381 · 둘 다 381 (만든 그대로 δ 0)",
           cr["terms_mixing_gb1_mid"] == cr["terms_mixing_gb2_edge"] == 3 and cr["candidates_open_gb1_mid"] == cr["candidates_open_gb2_edge"]
           == cr["candidates_open_both"] == 381 and s3.get("open") == {GB_MID: 381, GB_EDGE: 381}, (cr, s3.get("open")))
        mixrows = [r for r in rows_c if r["sep_gb1_mid_delta0"] == "0"]
        ck("P13 (111) V3 입력 점검 — 섞인 입계는 '-' (안 엶) · 연 입계는 0 / 1 · 통과 수 = counts", len(mixrows) == 44
           and all(r["v3check_gb1_mid"] == "-" and r["v3check_gb2_edge"] == "-" for r in mixrows)
           and all(r["v3check_gb1_mid"] in ("0", "1") and r["v3check_gb2_edge"] in ("0", "1") for r in rows_c if r["sep_gb1_mid_delta0"] == "1")
           and cr["candidates_v3check_gb1_mid"] == sum(r["v3check_gb1_mid"] == "1" for r in rows_c)
           and cr["candidates_v3check_gb2_edge"] == sum(r["v3check_gb2_edge"] == "1" for r in rows_c), (len(mixrows), cr))
        ck("P13 (111) 기록한 입계마다 z 틈 (δ 0) = 펼친 z 따로 셈 (끝면마다 ① · ②)",
           all(abs(r["z_gap_delta0_A"][g] - gap_ref[("111", r["term"])][g]) < 2e-6 for r in sets for g in GBS))
        ck("P13 (111) 기록한 rot 쌍극자 = 알갱이 쌍극자 × 2 (표지로 펼친 z · 끝면마다)",
           all(abs(r["dipole_e_per_A"] - dip_ref[("111", r["term"])]) < 2e-6 for r in sets if r["variant"] == "rot"))
        L3 = {nm: open(os.path.join(T, nm), encoding="ascii").read().splitlines() for nm in ("counts.csv", "counts_summary.csv", "counts_candidates.csv")}
        lab_rows = [r["sigma_bar_label"] for r in csv.DictReader(open(os.path.join(T, "counts.csv"), encoding="ascii"))]
        ck("P13 CSV 셋 ASCII · 머리 = *_CSV_COLS · counts.csv 14 줄 · σ̄ 표지 'two GBs differ (mean)' = ref 후보 있는 끝면 줄만",
           L3["counts.csv"][0].split(",") == list(COUNT_CSV_COLS) and len(L3["counts.csv"]) == 15
           and L3["counts_summary.csv"][0].split(",") == list(SUMMARY_CSV_COLS) and L3["counts_candidates.csv"][0].split(",") == list(CAND_CSV_COLS)
           and sum(x == SIGMA_BAR_LABEL_ASCII for x in lab_rows) == 7 and sum(x == "" for x in lab_rows) == 7
           and all(r["sigma_bar_label"] == SIGMA_BAR_LABEL_ASCII for r in rows_c), (len(L3["counts.csv"]), lab_rows))
        js = json.load(open(os.path.join(T, "counts.json"), encoding="utf-8"))
        ck("P13 counts.json = 벌크 sha256 · 개정 2 · 도구 sha256 셋 (V3 점검이 부르는 gb_rigid_separation 포함) · 에너지 칸 없음 · σ̄ 표지 '두 입계 다름 (평균)' · H_TIE 0.01 · ④ 기록만",
           js["bulk"]["sha256"] == COMP1_SHA256 and js["amendment"] == AMEND2 and js["decision"] == AMEND2_DECISION and len(js["tool_sha256"]) == 3
           and js["tool_sha256"]["tools/wad/gb_rigid_separation.py"] == _sha(os.path.join(HERE, "gb_rigid_separation.py"))
           and "energy" not in json.dumps(js).lower() and js["rules"]["sigma_bar_label"] == SIGMA_BAR_LABEL and js["rules"]["h_tie_A"] == 0.01
           and js["rules"]["eq4"] == EQ4_RULE and js["schema"] == "gb_csl_counts/v2", js["bulk"])
        sm_ = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=T, capture_output=True, text=True)
        ck("P13 SHA256SUMS = 네 파일 (counts.json · CSV 셋) · sha256sum -c 통과", sm_.returncode == 0
           and len(open(os.path.join(T, "SHA256SUMS"), encoding="utf-8").read().splitlines()) == 4, sm_.stdout + sm_.stderr)
    # ── Q7: dev_min_A 는 다대일 최근접 거리 목적함수의 연속 이동 최솟값 상한 (1:1 bijective 상한 아님 · bijective 비게이팅 기록 · ok 는 1:1 필수)
    from ase import Atoms as _Atoms
    ck("P17 Q7 EQ4_RULE · equal_gb 문서가 dev_min_A 를 다대일 최근접 거리 상한으로 명시 (1:1 상한 아님)",
       "다대일 최근접 거리" in EQ4_RULE and "1:1 대응 (bijective) 상한이 아님" in EQ4_RULE
       and "다대일 최근접 거리" in (equal_gb.__doc__ or ""))
    # 두 원자가 같은 최근접 원자로 쏠리는 비일대일 반례: many-to-one dev_min_A ≤ 0.03 Å 이지만 bijective=False → ok=False
    nb_at = _Atoms(["P", "P", "Li", "Li", "Li"],
                   positions=[[0.0, 0.0, 0.0], [0.0, 0.0, 5.0], [2.0, 2.0, 0.02], [2.0, 2.0, 9.98], [2.0, 2.0, 5.0]],
                   cell=[[6.0, 0.0, 0.0], [0.0, 6.0, 0.0], [0.0, 0.0, 10.0]], pbc=True)
    nb_eq = eq4_record(equal_gb(nb_at, full=True))
    ck("N17 Q7 다대일 최근접 대응 (bijective=False · dev_min_A ≤ 0.03 Å) → ok=False · bijective=False · dev_min_objective 기록",
       nb_eq["ok"] is False and nb_eq["bijective"] is False and nb_eq["dev_min_A"] is not None and nb_eq["dev_min_A"] <= 0.03
       and nb_eq["dev_min_objective"] == "many_to_one_nearest_neighbor_upper_bound", nb_eq)
    # ── FJ P0-2: dipole_ok · separable · bijective 등 모든 불리언 필드는 네이티브 Python bool 로 JSON 직렬화 (0.0/1.0 차단)
    dp_t = dipole_open(read_structure(_xie("010_0.25")))
    ck("P18 FJ P0-2 dipole_open()['ok'] 가 네이티브 Python bool (numpy.bool_ 아님) · _json_default(np.bool_) 도 bool",
       type(dp_t["ok"]) is bool and type(_json_default(np.bool_(True))) is bool and _json_default(np.bool_(False)) is False,
       (type(dp_t["ok"]), type(_json_default(np.bool_(True)))))
    with tempfile.TemporaryDirectory() as T:
        b210 = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "build", "--plane", "210", "--out", T],
                              capture_output=True, text=True, timeout=180)
        c210_p = os.path.join(T, "candidates_210.json")
        c210 = json.load(open(c210_p, encoding="utf-8")) if os.path.isfile(c210_p) else {}
        bools_ok = (bool(c210.get("sets")) and all(
            type(s.get("dipole_ok")) is bool and type(s.get("stoich_ok")) is bool and type(s.get("ps4_ok")) is bool
            and all(type(s["separable_delta0"][k_]) is bool for k_ in GBS)
            and all(type(s["separable_delta_max"][k_]) is bool for k_ in GBS)
            and all(type(t["eq4"]["ok"]) is bool and (t["eq4"]["bijective"] is None or type(t["eq4"]["bijective"]) is bool)
                    for t in s["translations"])
            for s in c210["sets"]))
        ck("P18 FJ P0-2 실제 build --plane 210 산출 JSON 의 모든 불리언 칸 (dipole_ok · separable · bijective 등) 이 네이티브 JSON bool",
           b210.returncode == 0 and bools_ok, (b210.returncode, b210.stderr[-200:]))
    ck("P6 ⑥ 간격 격자 −0.5 … +1.5 (0.25 · 9 점)", GAPS == (-0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5))
    with tempfile.TemporaryDirectory() as T:   # SHA256SUMS 줄 — 실행기가 이 줄로 후보 파일을 대조한다
        for nm, tx in (("candidates_111.json", "a"), ("candidates_100.json", "b"), ("candidates_111.json", "c")):
            open(os.path.join(T, nm), "w").write(tx)
            _update_sums(T, nm, _sha(os.path.join(T, nm)))
        L = open(os.path.join(T, "SHA256SUMS")).read().splitlines()
        r = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=T, capture_output=True, text=True)
        ck("P9 SHA256SUMS = 면마다 한 줄 · 다시 만들면 그 줄만 바뀜 · sha256sum -c 통과", len(L) == 2 and r.returncode == 0
           and L[1].split()[0] == _sha(os.path.join(T, "candidates_111.json")), (L, r.stdout))
        open(os.path.join(T, "candidates_100.json"), "a").write("!")
        ck("N9 파일을 바꾸면 sha256sum -c 가 걸린다", subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=T, capture_output=True).returncode != 0)
    print(f"selftest {ok}/{ok + bad} · 양성 {npn['P']} · 음성 {npn['N']} · {time.time() - t0:.0f} s")
    for nm in ("010_0.25", "111_0.45", "110_0.47"):
        r = xie[nm]
        print(f"  Xie {nm}: ④ {(r.get('equal_gb') or {}).get('op')} · 어긋남 {(r.get('equal_gb') or {}).get('dev_A')} Å · "
              f"③ p_z/A {r['dipole_open_cell_boundary']['pz_per_A_e_A']:+.4f} e/Å · 재현 RMSD {rec[nm].get('rmsd_A')} Å")
    print(f"  comp1 V0 Σ3 (111) 후보 {n111} (개정 2 · ref · ④ 기록만) — 0 이면 V3 · V3b 판정 못 함 → 사용자에게")
    return 0 if bad == 0 else 1


# ─────────────────────────────── 돌연변이 ───────────────────────────────
def _mutants(names=None):
    """돌연변이마다 tools/wad 를 임시 폴더에 복사해 한 자리를 바꾸고 AST 검증 뒤 selftest 가 빨간불 (0 아닌 종료) 인지 (build_a5_vasp_package 꼴)."""
    import ast
    import tempfile
    todo = [m for m in MUTANTS if not names or any(m[0].startswith(x) for x in names)]
    rows = []
    for name, old, new in todo:
        with tempfile.TemporaryDirectory() as T:
            os.makedirs(os.path.join(T, "tools"))
            shutil.copytree(HERE, os.path.join(T, "tools", "wad"), ignore=shutil.ignore_patterns("__pycache__"))
            os.symlink(os.path.join(REPO, "db"), os.path.join(T, "db"))
            p = os.path.join(T, "tools", "wad", "gb_csl_bicrystal.py")
            src = open(p, encoding="utf-8").read()
            code, sep, table = src.partition("\nMUTANTS = (")
            if code.count(old) != 1:
                rows.append((name, f"무효 (자리 {code.count(old)} 번)", False))
                continue
            mutated = code.replace(old, new) + sep + table
            try:
                ast.parse(mutated)
            except SyntaxError as e:
                rows.append((name, f"무효 (구문 오류: {e.msg})", False))
                continue
            open(p, "w", encoding="utf-8").write(mutated)
            r = subprocess.run([sys.executable, "-I", p, "--selftest"], capture_output=True, text=True, timeout=3600,
                               env={**os.environ, "GB_SELFTEST_FAILFAST": "1"})
            red = r.returncode != 0
            rows.append((name, "빨강 ✓" if red else "초록 ✗ (시험이 못 잡음)", red))
        print(f"  {rows[-1][1]:<20s} {name}", flush=True)
    caught = sum(1 for r in rows if r[2])
    print(f"{'✅' if caught == len(rows) else '⛔'} 돌연변이 {caught}/{len(rows)} 잡음")
    return 0 if caught == len(rows) else 1


def _update_sums(dirpath, name, sha):
    """<폴더>/SHA256SUMS 의 name 줄만 바꾼다 (다른 면 줄은 그대로 · 이름 순) — 실행기 (run_gb_theta_uma_ibb.sbatch) 가 이 줄로 대조한다."""
    sp = os.path.join(dirpath, "SHA256SUMS")
    rows = {}
    if os.path.exists(sp):
        for ln in open(sp, encoding="utf-8"):
            t = ln.split()
            if len(t) == 2:
                rows[t[1].lstrip("*")] = t[0]
    rows[name] = sha
    with open(sp + ".tmp", "w", encoding="utf-8") as fh:
        fh.write("".join(f"{h}  {n}\n" for n, h in sorted(rows.items())))
    os.replace(sp + ".tmp", sp)


def _provenance(binfo):
    """기록 머리 — 카드 · 개정 (2 · 앞선 1) · 결정 · 도구 (sha256) · 벌크 · 규칙 (홈 경로 없음)."""
    return {"card": CARD, "amendment": AMEND2, "decision": AMEND2_DECISION, "amendment_prev": AMEND1, "decision_prev": AMEND1_DECISION,
            "tool": "tools/wad/gb_csl_bicrystal.py",
            "tool_sha256": {"tools/wad/gb_csl_bicrystal.py": _sha(os.path.abspath(__file__)),
                            "tools/wad/se_sym_slab.py": _sha(os.path.join(HERE, "se_sym_slab.py")),
                            "tools/wad/gb_rigid_separation.py": _sha(os.path.join(HERE, "gb_rigid_separation.py"))},   # v3_input_check 가 부른다 (V3 점검 열)
            "bulk": binfo,
            "rules": {"cut": CUT_RULE, "h_tie_A": H_TIE, "dipole_max_e_A": DIPOLE_MAX, "dipole_z": "알갱이 표지로 펼친 z (unwrap_grains)",
                      "tol_equal_A": TOL_EQ, "tol_plane_A": TOL_PLANE, "eq4": EQ4_RULE, "t_step_max_A": T_STEP_MAX, "overlap_min_A": OVERLAP_MIN,
                      "overlap_at": "δ 0 에서만 (개정 1 ⑦)", "grain_min_A": GRAIN_MIN_A, "top_k": TOP_K, "sep_min_A": SEP_MIN, "separable": SEP_RULE,
                      "gb_names": {GB_MID: "셀 가운데 (z = c/2)", GB_EDGE: "셀 경계 (z 0 ≡ c)"}, "gb_pair": GB_PAIR,
                      "report_variants": list(REPORT_VARIANTS), "sigma_bar": SIGMA_BAR, "sigma_bar_label": SIGMA_BAR_LABEL,
                      "v3_check": "to_boundary (입계마다 셀 경계로) → gb_rigid_separation geometry · ps_bonds_check · dip_region (기록만 · 이완 전 구조)"}}


COUNT_CSV_COLS = ("plane", "sigma", "variant", "term", "z0_A", "h_step_A", "n_ps4_straddle", "stoich_ok", "ps4_ok", "dipole_e_per_A",
                  "dipole_ok", "z_gap_gb1_mid_delta0_A", "z_gap_gb2_edge_delta0_A", "sep_gb1_mid_delta0", "sep_gb2_edge_delta0",
                  "n_translations", "n_overlap", "candidates", "eq4_fail", "eq4_mismatch_min_A", "eq4_mismatch_max_A",
                  "v3check_ok_gb1_mid", "v3check_ok_gb2_edge", "equal_ops", "sigma_bar_label")
SUMMARY_CSV_COLS = ("plane", "sigma", "variant", "terms", "pass_stoich_ps4", "pass_stoich_ps4_dipole", "n_overlap", "candidates",
                    "terms_with_candidates", "eq4_fail", "terms_mixing_gb1_mid", "terms_mixing_gb2_edge", "candidates_open_gb1_mid",
                    "candidates_open_gb2_edge", "candidates_open_both", "candidates_v3check_gb1_mid", "candidates_v3check_gb2_edge",
                    "candidates_sep_delta_max_gb1_mid", "candidates_sep_delta_max_gb2_edge", "sigma_bar_label")
CAND_CSV_COLS = ("plane", "sigma", "variant", "term", "i", "j", "t_x_A", "t_y_A", "overlap_min_A", "eq4_ok", "eq4_mismatch_min_A",
                 "eq4_op", "eq4_bijective", "eq4_n_tried", "sep_gb1_mid_delta0", "sep_gb2_edge_delta0", "v3check_gb1_mid",
                 "v3check_gb2_edge", "sigma_bar_label")


def _csv_label(variant, n_candidates):
    """CSV 의 σ̄ 표지 (ASCII) — 보고량이 σ̄ 인 줄 (ref · 후보 있음) 에만 'two GBs differ (mean)' · 나머지 빈칸."""
    return SIGMA_BAR_LABEL_ASCII if (variant in REPORT_VARIANTS and n_candidates) else ""


def _v3_cell(t, k):
    """counts_candidates.csv 의 V3 입력 점검 칸 — 1 통과 · 0 걸림 · '-' 섞인 입계 (안 엶) · '' 점검 없음."""
    v = (t.get("v3_check") or {}).get(k)
    if v is None or v.get("ok") is None:
        return ""
    if v.get("why") == V3_NOT_OPENED:
        return "-"
    return "1" if v["ok"] else "0"


def counts_run(out_dir, planes=tuple(PLANES), bulk_path=COMP1_BULK, want_sha=COMP1_SHA256, progress=None):
    """개정 2 — comp1 벌크로 면 · 꼴 · 끝면마다 후보 수 (구조만 · 에너지 0 건) · 입계마다 섞임 · 열 수 있는 후보 · ④ 최소 어긋남 · V3 입력 점검 →
    counts.json · counts.csv (끝면마다) · counts_summary.csv (꼴마다) · counts_candidates.csv (후보마다) · SHA256SUMS (그 넷 줄 · 다른 줄은 둔다).
    0 이면 0 으로 적는다 (대체 규칙 없음). 반환 기록 (dict)."""
    bulk, binfo = read_bulk(bulk_path, want_sha)
    os.makedirs(out_dir, exist_ok=True)
    rec = {"schema": "gb_csl_counts/v2", **_provenance(binfo), "planes": {}, "made_at": time.strftime("%Y-%m-%d %H:%M:%S"),
           "note": ("구조만 (에너지 0 건) · 후보 = ① 화학량론 · PS₄ · ③ 쌍극자 · ⑤ 겹침 (δ 0) 을 넘은 (꼴 × 끝면 × 이동) · ④ 두 입계 같음은 기록만 (개정 2 ②) · "
                    "입계마다 섞임 · 열 수 있는 후보 = 만든 그대로 δ 0 · V3 입력 점검은 이완 전 구조 (기록만) · 보고량 σ̄ 표지 '" + SIGMA_BAR_LABEL + "'")}
    rows, srows, crows = [], [], []
    for key in planes:
        res = enumerate_candidates(bulk, key, progress=(lambda v, t, n, key=key: progress(key, v, t, n)) if progress else None, v3_check=True)
        sg = PLANES[key]["sigma"]

        def eqs(r):
            return [t["eq4"]["dev_min_A"] for t in r["translations"] if t["eq4"]["dev_min_A"] is not None]
        rec["planes"][key] = {"sigma": sg, **{k: res[k] for k in ("csl", "bulk_fcc", "fcc_dev_A", "d_A", "area_A2", "n_layers", "nd_A", "n_atoms",
                                                                   "t_grid", "terminations", "counts", "height_group_width_max_A")},
                              "sets": [{k: v for k, v in r.items() if k not in ("grain1", "translations")}
                                       | {"n_candidates": len(r["translations"]), "eq4_mismatch_min_A": min(eqs(r), default=None),
                                          "eq4_mismatch_max_A": max(eqs(r), default=None),
                                          "eq4_no_op": sum(1 for t in r["translations"] if t["eq4"]["dev_min_A"] is None),
                                          "v3check_ok": {k: sum(1 for t in r["translations"] if t["v3_check"][k]["ok"]) for k in GBS}}
                                       for r in res["sets"]]}
        for r in res["sets"]:
            e = eqs(r)
            nc = len(r["translations"])
            rows.append({"plane": key, "sigma": sg, "variant": r["variant"], "term": r["term"], "z0_A": round(r["z0_A"], 6),
                         "h_step_A": round(r["h_step_A"], 6), "n_ps4_straddle": r["n_ps4_straddle"], "stoich_ok": int(r["stoich_ok"]),
                         "ps4_ok": int(r["ps4_ok"]), "dipole_e_per_A": r["dipole_e_per_A"], "dipole_ok": int(r["dipole_ok"]),
                         "z_gap_gb1_mid_delta0_A": r["z_gap_delta0_A"][GB_MID], "z_gap_gb2_edge_delta0_A": r["z_gap_delta0_A"][GB_EDGE],
                         "sep_gb1_mid_delta0": int(r["separable_delta0"][GB_MID]), "sep_gb2_edge_delta0": int(r["separable_delta0"][GB_EDGE]),
                         "n_translations": (res["t_grid"][0] * res["t_grid"][1]) if (r["stoich_ok"] and r["ps4_ok"] and r["dipole_ok"]) else 0,
                         "n_overlap": r["n_overlap"], "candidates": nc, "eq4_fail": r["n_eq4_fail"],
                         "eq4_mismatch_min_A": min(e) if e else "", "eq4_mismatch_max_A": max(e) if e else "",
                         "v3check_ok_gb1_mid": sum(1 for t in r["translations"] if t["v3_check"][GB_MID]["ok"]),
                         "v3check_ok_gb2_edge": sum(1 for t in r["translations"] if t["v3_check"][GB_EDGE]["ok"]),
                         "equal_ops": ";".join(f"{_ascii_op(k)}:{v}" for k, v in sorted(r["ops"].items())),
                         "sigma_bar_label": _csv_label(r["variant"], nc)})
            for t in r["translations"]:
                q = t["eq4"]
                crows.append({"plane": key, "sigma": sg, "variant": r["variant"], "term": r["term"], "i": t["i"], "j": t["j"],
                              "t_x_A": t["t_A"][0], "t_y_A": t["t_A"][1], "overlap_min_A": t["overlap_min_A"], "eq4_ok": int(q["ok"]),
                              "eq4_mismatch_min_A": "" if q["dev_min_A"] is None else q["dev_min_A"], "eq4_op": _ascii_op(q["op"]) if q["op"] else "",
                              "eq4_bijective": "" if q["bijective"] is None else int(q["bijective"]), "eq4_n_tried": q["n_tried"],
                              "sep_gb1_mid_delta0": int(r["separable_delta0"][GB_MID]), "sep_gb2_edge_delta0": int(r["separable_delta0"][GB_EDGE]),
                              "v3check_gb1_mid": _v3_cell(t, GB_MID), "v3check_gb2_edge": _v3_cell(t, GB_EDGE),
                              "sigma_bar_label": _csv_label(r["variant"], 1)})
        for v, c in res["counts"].items():
            srows.append({"plane": key, "sigma": sg, "variant": v, **{k: c[k] for k in SUMMARY_CSV_COLS[3:-1]},
                          "sigma_bar_label": _csv_label(v, c["candidates"])})
    s111 = rec["planes"].get("111")
    if s111 is not None:
        c3 = s111["counts"]
        n111 = sum(c["candidates"] for c in c3.values())
        rec["sigma3_111"] = {"candidates": n111, "by_variant": {v: c["candidates"] for v, c in c3.items()},
                             "open": {k: sum(c[f"candidates_open_{GB_ASCII[k]}"] for c in c3.values()) for k in GBS},
                             "note": ("Σ3 (111) 후보 0 — V3 · V3b 를 판정 못 함 → 사용자에게 묻는다 (개정 1 후보_0 · 개정 2 뒤에도 0 · 대체 규칙 없음)" if n111 == 0
                                      else "Σ3 (111) 후보 있음 (개정 2 · ref · ④ 기록만) — 열 수 있는 후보는 입계마다 'open' (만든 그대로 δ 0)")}
    with open(os.path.join(out_dir, "counts.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1, default=_json_default)
    for name, cols, data in (("counts.csv", COUNT_CSV_COLS, rows), ("counts_summary.csv", SUMMARY_CSV_COLS, srows),
                             ("counts_candidates.csv", CAND_CSV_COLS, crows)):
        with open(os.path.join(out_dir, name), "w", encoding="ascii", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(data)
    for name in ("counts.json", "counts.csv", "counts_summary.csv", "counts_candidates.csv"):
        _update_sums(out_dir, name, _sha(os.path.join(out_dir, name)))
    return rec


_OP_ASCII = {"2₁ 나사 (법선)": "screw_2_1_normal", "이동 (c/2 + 면내)": "translation", "미끄럼 거울 (법선을 품은 면)": "glide_normal",
             "입계면 거울 + 이동": "mirror_gb_plane", "반전 + 이동": "inversion", "면내 2 회축 + 이동": "inplane_2fold", "회전반전 (법선)": "rotoinversion_normal"}


def _ascii_op(op):
    """CSV 는 ASCII 만 — ④ 연산 이름 (op_class) → ASCII 표지 (n 회 나사 = screw_n_normal)."""
    if op in _OP_ASCII:
        return _OP_ASCII[op]
    m = re.match(r"(\d+) 회 나사", op or "")
    return f"screw_{m.group(1)}_normal" if m else "other"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=("csl", "check", "bulk-info", "build", "counts"))
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--bulk", default=COMP1_BULK, help="개정 1 ① comp1 V0 만 (sha256 대조 · 다른 파일은 sha256 이 같을 때만)")
    ap.add_argument("--plane", choices=tuple(PLANES))
    ap.add_argument("--planes", default=",".join(PLANES), help="counts: 쉼표로 (기본 다섯 면)")
    ap.add_argument("--variants", default="rot,ref")
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--mutants", nargs="*", metavar="접두어")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    if a.mutants is not None:
        return _mutants(a.mutants)
    if a.cmd == "csl":
        for lab_, at in (("카드 a 10.08 Å · 시험 고정물", scaled_cubic(read_structure(TEST_BULK), A_REF)), ("comp1 V0 (개정 1 ①)", read_bulk()[0])):
            bc = bulk_cells(at)
            for k, p in PLANES.items():
                r = csl_check(k)
                pc = plane_cell(bc["prim"], bc["conv"], p["hkl"])
                n = n_layers_for(pc["d"])
                print(f"{k}: Σ {r['sigma_calc']} (카드 {r['sigma_card']}) · 축·각 {'맞음' if r['angle_ok'] else '안 맞음'} · "
                      f"|u1| {np.linalg.norm(pc['u1']):.3f} · |u2| {np.linalg.norm(pc['u2']):.3f} Å · 넓이 {pc['area']:.2f} Å² · d {pc['d']:.3f} Å · "
                      f"층 {n} · 원자 {2 * n * len(bc['basis'])} ({lab_} · 화학식 1 원시 벌크)")
        return 0
    if a.cmd == "check":
        for p in a.paths:
            r = check_given(p)
            e = r.get("equal_gb") or {}
            print(f"{r['path']}: 원자 {r['n_atoms']} · 절단 쌍 {r['n_cut_pairs']} · 게이트 (① 만) {'통과' if r['gate']['ok'] else '걸림'} · "
                  f"③ p_z/A {r['dipole_open_cell_boundary']['pz_per_A_e_A']:+.4f} e/Å ({'통과' if r['dipole_open_cell_boundary']['ok'] else '걸림'} · 기록만) · "
                  f"④ {'통과 · ' + str(e.get('op')) + ' · ' + str(e.get('dev_A')) + ' Å' if e.get('ok') else '걸림 · 가장 가까운 ' + str((e.get('best') or {}).get('op')) + ' ' + str((e.get('best') or {}).get('dev_A'))} (기록만)")
        return 0
    if a.cmd == "bulk-info":
        for p in a.paths:
            at = read_structure(p)
            bc = bulk_cells(at)
            print(f"{os.path.basename(p)}: 원자 {len(at)} · fcc 주기 {'예' if bc['fcc'] else '아니오'} (어긋남 {bc['fcc_dev_A']} Å) · 원시 화학식 {bc['n_fu']}")
        return 0
    if a.cmd in ("build", "counts"):
        if not a.out or (a.cmd == "build" and not a.plane):
            ap.error("build 에는 --plane · --out · counts 에는 --out 이 필요하다 (벌크 = comp1 V0 · 개정 1 ①)")
        try:
            if a.cmd == "counts":
                planes = tuple(x for x in a.planes.split(",") if x)
                bad = [x for x in planes if x not in PLANES]
                if bad:
                    ap.error(f"모르는 면 {bad}")
                rec = counts_run(a.out, planes, a.bulk,
                                 progress=lambda k, v, t, n: print(f"[{time.strftime('%H:%M:%S')}] {k} {v} 끝면 {t} · 후보 {n}", flush=True))
                for k, pr in rec["planes"].items():
                    for v, c in pr["counts"].items():
                        print(f"{k} {v}: 끝면 {c['terms']} · ①③ 통과 {c['pass_stoich_ps4_dipole']} · 후보 {c['candidates']} · "
                              f"섞이는 끝면 ① {c['terms_mixing_gb1_mid']} ② {c['terms_mixing_gb2_edge']} · "
                              f"열 수 있는 후보 ① {c['candidates_open_gb1_mid']} ② {c['candidates_open_gb2_edge']} · "
                              f"V3 입력 점검 통과 ① {c['candidates_v3check_gb1_mid']} ② {c['candidates_v3check_gb2_edge']} · ④ 0.05 Å 넘음 {c['eq4_fail']} (기록)")
                if "sigma3_111" in rec:
                    s3 = rec["sigma3_111"]
                    print(f"⚠ {s3['note']}" if s3["candidates"] == 0 else f"Σ3 (111) 후보 {s3['candidates']} ({s3['by_variant']}) · σ̄ = {SIGMA_BAR_LABEL}")
                print(f"→ {os.path.join(a.out, 'counts.json')} · counts.csv · counts_summary.csv · counts_candidates.csv · SHA256SUMS")
                return 0
            bulk, binfo = read_bulk(a.bulk)
        except BulkRefuse as e:
            print(f"⛔ 거부: {e}", flush=True)
            return 2
        os.makedirs(a.out, exist_ok=True)
        res = enumerate_candidates(bulk, a.plane, tuple(a.variants.split(",")),
                                   progress=lambda v, t, n: print(f"[{time.strftime('%H:%M:%S')}] {a.plane} {v} 끝면 {t} · 후보 {n}", flush=True))
        res.update({"schema": "gb_csl_candidates/v2", **_provenance(binfo), "made_at": time.strftime("%Y-%m-%d %H:%M:%S")})
        p = os.path.join(a.out, f"candidates_{a.plane}.json")
        json.dump(res, open(p, "w", encoding="utf-8"), ensure_ascii=False, default=_json_default)
        _update_sums(a.out, os.path.basename(p), _sha(p))
        for v, cnt in res["counts"].items():
            print(f"{a.plane} {v}: 끝면 {cnt['terms']} · ①③ 통과 끝면 {cnt['pass_stoich_ps4_dipole']} · 후보 (⑤ 통과 · ④ 기록만) {cnt['candidates']} · "
                  f"열 수 있는 후보 ① {cnt['candidates_open_gb1_mid']} ② {cnt['candidates_open_gb2_edge']}")
        print(f"→ {p} · sha256 {_sha(p)}")
        return 0
    ap.print_help()
    return 2


MUTANTS = (
    ("m01 ① 화학량론 끔", 'return {"ok": not flags, "n_fu": ns, "flags": flags}', 'return {"ok": True, "n_fu": ns, "flags": flags}'),
    ("m02 ① PS₄ 알갱이 표지 무시", "if labels[j] != labels[p]:", "if False:"),
    ("m03 ③ 쌍극자 문턱 ×100", "DIPOLE_MAX = 1e-3 ", "DIPOLE_MAX = 1e-1 "),
    ("m04 ④ 허용 0.05 → 0.5", "TOL_EQ = 0.05 ", "TOL_EQ = 0.5 "),
    ("m05 ④ 입계 면 교환 조건 뺌", "taus = [] if min(img, c - img) > tol_plane else [tau0]", "taus = [tau0]"),
    ("m06 ⑤ 겹침 1.5 → 0.5", "OVERLAP_MIN = 1.5 ", "OVERLAP_MIN = 0.5 "),
    ("m07 Σ = |n|² (분모 아님)", "    return den\n", "    return nn\n"),
    ("m08 각 검사 끔", "ang_ok = any(", "ang_ok = True or any("),
    ("m09 ⑬ RMSD 0.4 → 4.0", "RMSD_MAX = 0.4 ", "RMSD_MAX = 4.0 "),
    ("m10 ② S 배정 높이 = 제 z (PS₄ 를 P 로 안 묶음)", "h[j] = pos[p, 2] - float((np.asarray(sh) @ cell)[2])", "h[j] = pos[j, 2]"),
    ("m11 ⑤ t 격자 0.5 → 1.0", "def t_grid(u1, u2, step=T_STEP_MAX):", "def t_grid(u1, u2, step=1.0):"),
    ("m12 rot 를 이동으로 (부호)", "p2[:, :2] = -p1[:, :2] + t[:2]", "p2[:, :2] = p1[:, :2] + t[:2]"),
    ("m13 ⑥ 간격 격자 0.5 간격", "GAPS = tuple(round(-0.5 + 0.25 * k, 2) for k in range(9))", "GAPS = tuple(round(-0.5 + 0.5 * k, 2) for k in range(5))"),
    ("m14 SHA256SUMS 옛 줄 지움", "                rows[t[1].lstrip(\"*\")] = t[0]\n", "                pass\n"),
    ("m15 ② z0 = 아래 높이 (틈 가운데 아님)", "z0 = (0.5 * (lo + hi)) % d", "z0 = lo % d"),
    ("m16 ② 같은 높이 사이도 자름 (같은 나눔 둘)", "if hi - lo <= tie:", "if hi - lo < 0:"),
    ("m17 ② 주기 끝 → 처음 틈 안 자름", "    N = len(hs)\n    for k in range(N):", "    N = len(hs)\n    for k in range(N - 1):"),
    ("m18 ③ z 를 알갱이 표지로 안 펼침", "else unwrap_grains(atoms, labels)", "else (atoms.get_scaled_positions(wrap=False)[:, 2] % 1.0) * c"),
    ("m19 ③ 후보 쌍극자에 표지 안 줌", "dp = dipole_open(at0, lab)", "dp = dipole_open(at0)"),
    ("m20 ① 벌크 sha256 대조 끔", "if want_sha is not None and h != want_sha:", "if False:"),
    ("m21 ① 벌크 격자 없음 검사 끔", "if not np.isfinite(C).all() or abs(float(np.linalg.det(C))) < 1e-6:", "if False:"),
    ("m22 ② 알갱이를 제 z 로 자름 (배정 높이 무시)", "hk = h + k * sz", "hk = base[:, 2] + k * sz"),
    ("m23 ③④_Xie 게이트에 ③ 넣음", 'rec["gate"] = {"ok": bool(rec["stoich_ps4"]["ok"]),',
     'rec["gate"] = {"ok": bool(rec["stoich_ps4"]["ok"]) and rec["dipole_open_cell_boundary"]["ok"],'),
    ("m24 ① 카드 벌크 sha256 한 자 바꿈", 'COMP1_SHA256 = "9754', 'COMP1_SHA256 = "8754'),
    ("m25 ② 셀 경계 z 틈에서 c 빠짐", "GB_EDGE: float(z[lab == 0].min() + c - z[lab == 1].max())}", "GB_EDGE: float(z[lab == 0].min() - z[lab == 1].max())}"),
    ("m26 H_TIE 0.01 → 1e-6 (개정 2 ⑥ 전)", "H_TIE = 0.01 ", "H_TIE = 1e-6 "),
    ("m27 ④ 다시 게이트 (개정 1 꼴)", "                        rec[\"n_eq4_fail\"] += 1\n", "                        rec[\"n_eq4_fail\"] += 1\n                        continue\n"),
    ("m28 ④ full 도 기준 원소 0.5 Å 거르기", "if not full:                                 # 기준 원소로", "if True:                                 # 기준 원소로"),
    ("m29 ① 틈 = ② 틈 (옛 '입계 1' 하나만)", "return {GB_MID: float(z[lab == 1].min() - z[lab == 0].max()),", "return {GB_MID: float(z[lab == 0].min() + c - z[lab == 1].max()),"),
    ("m30 ① 사본 = ② 사본 (c/2 안 옮김)", "        lo, hi = float(z[lab == 0].max()), float(z[lab == 1].min())\n", "        lo, hi = float(z[lab == 1].max()), float(z[lab == 0].min()) + c\n"),
    ("m31 V3 입력 점검에서 P–S 점검 뺌", "        G.ps_bonds_check(m, cart)\n", ""),
    ("m32 rot 도 ③ 없이 후보", "            if gk[\"ok\"] and dp[\"ok\"]:", "            if gk[\"ok\"] and (dp[\"ok\"] or v == \"rot\"):"),
    ("m33 σ̄ 표지 CSV 에서 빠짐", "return SIGMA_BAR_LABEL_ASCII if", "return \"\" if"),
    ("m34 섞임 기록이 δ 최대 틈", "\"separable_delta0\": {k: bool(g0[k] > SEP_MIN) for k in GBS}", "\"separable_delta0\": {k: bool(gx[k] > SEP_MIN) for k in GBS}"),
    ("m35 V3 점검이 섞인 입계도 엶", "v3_input_check(to_boundary(at, lab, k)[0]) if rec[\"separable_delta0\"][k]", "v3_input_check(to_boundary(at, lab, k)[0]) if True"),
    ("m36 같은 높이 사이도 자름 (tie 0)", "def height_cuts(h, d, tie=H_TIE):", "def height_cuts(h, d, tie=0.0):"),
    ("m37 ④ full 에서 정확한 면 교환 τ 뺌 (시도 없는 후보)", "                    taus.append(np.array([tau0[0], tau0[1], z2 - wz * z1]))\n", "                    pass\n"),
    ("m38 Q7 equal_gb ok 에서 1:1 (allbij) 조건 뺌", "worst <= tol and allbij", "worst <= tol"),
    ("m39 Q7 dev_min_A 다대일 최근접 거리 표기 빠짐", '"dev_min_objective": "many_to_one_nearest_neighbor_upper_bound"', '"dev_min_objective": "bijective_upper_bound"'),
    ("m40 FJ P0-2 dipole_open ok bool 변환 뺌", '"ok": bool(abs(q.sum()) < 1e-9 and abs((q * z).sum() / A) <= DIPOLE_MAX)}', '"ok": abs(q.sum()) < 1e-9 and abs((q * z).sum() / A) <= DIPOLE_MAX}'),
    ("m41 FJ P0-2 _json_default np.bool_ 을 float 로", '    if isinstance(o, np.bool_):\n        return bool(o)', '    if isinstance(o, np.bool_):\n        return float(o)'),
)

if __name__ == "__main__":
    sys.exit(main())
