#!/usr/bin/env python3
"""k1_alpha.py — 우주 K1 α(T) (LPSCl comp1 · UMA 등방 MTK NPT) 의 **결과 전** 도구: 계획 · 환경 지문 · 판독 · 게이트.

정본은 보고량 카드다 (이 도구는 카드를 코드로 옮긴 것이다 · 충돌하면 카드가 이긴다):
  db/properties/space_k1_lpscl_alpha_T_estimand_2026_12_01.json — 결정 D-2026-12-01-space-k1-lpscl-alpha-t (active)
  카드 원문 + 덮어쓰는 다섯 키: ⏩_개정_1_EY_반영 · ⏩_사용자_결정 · ⏩_개정_2_FA_반영 (처분표 kb/reviews/claude_EY_… · claude_FA_…) ·
  ⏩_개정_3_열린_질문_일곱 (사용자 2026-12-01 저녁 '권고대로' — 열린 선택 일곱 + Q23 을 결정으로 · Q14 규칙 · 과도 판정이
  두 번 다 떨어지면 α(T) 캠페인 전체 멈춤) ·
  ⏩_개정_4_FD_반영 (사용자 2026-12-01 '권고대로해' · 결정 D-2026-12-01-space-k1-lpscl-alpha-t-amend4 · 처분표
  kb/reviews/claude_FD_reconcile_space_k1_alpha_T_amend3_2026_12_01.md — 개정 3 의 Q23 · 파일럿 길이 · §4 G-mode 프레임 온도를 덮는다:
  과도 판정 = 첫 창 대 끝 창 (W 30 ps) · 잣대 SE 는 첫 창 뒤 기준 구간 [D + W, 끝] 의 10 ps 고정 블록 (끝에 맞춤) · Student-t ·
  K < 4 → 창이 모자라다 · 파일럿 20 + 120 ps · 합성 문 (봉인 전) · G-mode 부피 고정 NVT 253.15 · 293.15 · 333.15 K · 남은 열린 선택 15 결정)
  도구 메모 kb/projects/space_k1_alpha_T_tools_2026_12_01.md (무엇을 하나 · sha256 · 실제 단계 순서 · 결정된 선택)
MD 를 도는 쪽 (UMA · ASE) 은 tools/modelc_v3/disorder_ensemble_diffusion.py 의 K1 경로 (--k1 …) 다. 이 파일은 numpy · scipy ·
ASE (읽기 · selftest 의 싼 계산기) 만 쓴다 — UMA · torch 없이 돈다.

하위 명령
  plan seal --root R [--order_seed N]     봉인 계획 (실행 목록 · 섞은 (T, 배치) 순서 · 멈춤 순서 ①② · 상한 450 GPU-h · 결정된 선택 ·
                                           비용 어림) — 봉인 전에 원장 결정 셋 active · 카드 개정 3 · 4 결속 · 파일럿 여유 · 합성 문을 본다
  synth-gate [--tau 0.1,1,2] [--n 1000]    개정 4 합성 문 (봉인 때와 같은 계산 · τ_V 를 바꿔 비율만 볼 수도 · 기록 아님)
  plan check --root R                      봉인 해시 · 카드 해시 대조
  plan decide --root R KEY VALUE --why …   단계 결정을 덧붙인다 (봉인 부분은 안 바뀐다)
  ledger-add --root R --run_id ID --gpu_h X --status done   외부 잡 (G8 DFT 등) 의 비용 기록
  g1 --root R --points eos_points.json [--apply]           UMA EOS 대 DFT comp1_v3 (같은 맞춤기 fit_bm_eos.fit_bm3)
  gmode --root R --eval gmode_eval.json [--apply]          turbo − default 퍼텐셜 압력 차 통계만 → 모드
  pilot --root R --run_dir D [--apply]                     τ_V · σ_V/⟨V⟩ · 과도 판정 · t_prod 규칙 (⟨V⟩ 는 찍지 않는다)
  run-summary --root R --run_dir D                         런 하나 G2 (+ 홉 · 유도값) → run_summary.json
  g8-table --root R --uma_run D --dft_dir X --T K …        G8 표 (QE 출력 + 같은 스텝 UMA thermo)
  g9 --npz phonons.npz                                     R(T) (질량 가중 동역학 행렬 섭동 · 허수 모드 규칙)
  readout --root R                                         캠페인 판독 → <R>/k1_readout_provisional.json (정본 레지스트리에 안 쓴다)
  --selftest                                               음성 경로 포함 (아래 _selftest 머리)

⛔ 이 도구가 못 하는 것 (한계)
  · MD · DFT 를 돌리지 않는다 — 기록을 읽고 판정만 한다 (MD 는 드라이버 · DFT 단일점은 tools/doping/run_force_check_scf.sh).
  · 카드가 정하지 않은 것은 정하지 않는다 — 열린 선택 23 개는 개정 3 (여덟) · 개정 4 (열다섯) 로 전부 '결정' 이다. 미정이 하나라도
    남거나 도구 값이 카드 글자와 갈라지면 봉인하지 않는다 (card_amend_problem · 개정 4 FD Q6 '결과 뒤 손잡이'). 새 선택은 카드
    개정 뒤에만 넣는다. 판독 기록은 늘 provisional 이고 open_choices_pending 칸은 남지만 비어 있다.
  · 블록 평균 표준오차 (block_se — G2 · τ_V · σ_V · 런 SE) 는 Flyvbjerg–Petersen 블록 변환 + Jonsson (Phys. Rev. E 98, 043304,
    2018) 의 자동 고원 판정이다. 자기상관이 런 길이에 견줄 만하면 (고원 없음) SE 는 하한이다 — 'se_warn' 으로 적을 뿐 고치지 못한다.
    tools/ionic/msd_diffusive_check.py::tau_int_geyer 를 쓰지 않은 이유: 순수 파이썬 O(n²) 라 60,000 점 thermo 에 못 쓰고
    카드는 블록 평균 (FP) 을 지정한다.
  · 과도 판정 (개정 4 FD Q1) 의 잣대는 자동 고원이 아니라 기준 구간을 B = 10 ps 고정 블록으로 자른 SE 다 (카드 §3b 사전값 τ_V 상한
    2 ps × 4 위). 파일럿 τ̂_V 가 B/4 = 2.5 ps 를 넘으면 블록이 짧아 SE 가 작게 나오고 판정이 거짓 멈춤 쪽 (보수) 으로 기운다 —
    기록 (transient_tau_flag) 만 하고 B 를 바꾸지 않는다 (결과 뒤 손잡이 없음). 기준 구간이 블록 수에 맞지 않으면 앞 나머지를 버린다.
  · 합성 문 (synthetic_gate · 봉인 전) 은 AR(1) 합성 잡음 (Δt 10 fs · σ 0.1 % · τ_V 2 ps) 위의 비율이다 — 실제 UMA 파일럿의 거짓
    멈춤 비율이 아니다. 작은 과도를 보는 힘은 실제 파일럿 잡음 크기에 달렸다 (경사 시험은 σ 0.1 % · φ 0.9 ≈ τ_V 0.1 ps 하나뿐).
  · 케이지 판정은 tools/ionic/tetra_site_occupancy.py::build_frame 의 이상 음이온 틀 ('4d' = 둘레 P 4 개 = Morgan 4c 자리)
    을 런의 시작 구조에서 한 번 세운다. 셀이 등방이 아니게 크게 비틀리면 (C4) 분율 좌표 틀이 맞는다는 가정이 약해진다.
    0.5 ps 사이의 움직임은 못 본다 · '≥ 2 ps 머묾' = 같은 케이지에 연속 프레임 수 × 0.5 ps ≥ 2 ps (4 프레임).
  · G8 의 1 차 섭동식 · G9 의 준조화 비는 어림이다 — 판정 이름표를 붙일 뿐 UMA 를 보정하지 않는다.
  · 실험 · 문헌 α 와 대조하지 않는다 (카드 5b · 5c). 정본 레지스트리 (canonical_registry.json) 에는 쓰지 않는다 — 쓰려 하면 멈춘다.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import functools
import hashlib
import itertools
import json
import math
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
CARD_REL = "db/properties/space_k1_lpscl_alpha_T_estimand_2026_12_01.json"
DECISION_ID = "D-2026-12-01-space-k1-lpscl-alpha-t"   # 결정 원장 id 그대로 (2026-12-01 개정 3 때 고침 · 옛 값은 줄인 이름이었다)
AMEND3_DECISION_ID = "D-2026-12-01-space-k1-lpscl-alpha-t-amend3"   # 개정 3 (열린 선택 일곱 · Q14 · Q23)
AMEND4_DECISION_ID = "D-2026-12-01-space-k1-lpscl-alpha-t-amend4"   # 개정 4 (FD 반영) — 봉인 전에 원장에서 active 여야 한다
AMEND_DECISIONS = (AMEND3_DECISION_ID, AMEND4_DECISION_ID)           # 이 도구가 옮긴 개정 — 봉인 전에 셋 (본 결정 포함) 다 active
CKPT_LEDGER_REL = "db/properties/uma_checkpoint_provenance_2026_09_13.json"
EOS_LEDGER_REL = "db/properties/eos.json"
DRIVER_REL = "tools/modelc_v3/disorder_ensemble_diffusion.py"
SELF_REL = "tools/space/k1_alpha.py"

KB_EV = 8.617333262e-5           # eV/K (정본 자릿수 · convention_check ③)
EV_A3_TO_GPA = 160.21766208
THZ_PER_SQRT_EV_A2_AMU = 15.633302    # sqrt(eV/Å²/amu) → THz (ν = √λ / 2π)
H_EV_PER_THZ = 4.135667696e-3

# ── 카드 값 (결과 전 고정 · 여기서 바꾸지 않는다 — 바꾸려면 카드 개정) ─────────────────────────────────────────
T_WINDOW = (253.15, 273.15, 293.15, 313.15, 333.15)       # §1b 온도_격자 · 머리값 5 점
T_OUTER = (233.15, 353.15)                               # 곡률 · 불연속 보기만
T_ALL = tuple(sorted(T_WINDOW + T_OUTER))
T_CENTER = 293.15
CONFIGS = ("c1", "c2", "c3")                              # §3 ⑤ n_c = 3
CONFIGS_EXTRA = ("c4", "c5")                              # G5 · 연장 규칙 (최대 5)
SIGMA_TARGET = 5e-6                                      # §3b 목표 · 확인 칸 ⑦
DT_FS = 2.0
TDAMP_STEPS, PDAMP_STEPS = 100, 1000                     # §1b MD_설정 (통상 값)
TCHAIN = PCHAIN = 3                                      # ASE 기본 사슬 길이 (카드: 'Nosé–Hoover 사슬' — 길이 미정 · 기록)
FRICTION = 0.02                                          # Langevin 관례 (C2 · G-mode NVT · 담금질)
EQ_PS = 20.0
THERMO_FS = 10.0
FRAME_PS = 0.5
TPROD_MIN, TPROD_MAX, TPROD_STEP = 200.0, 600.0, 100.0
PILOT_T, PILOT_PROD_PS = 333.15, 120.0   # 개정 1 Q4 (333 K) · 개정 4 FD Q2 (생산 80 → 120 ps · 20 + 120 = 140 ps · 14,001 줄)
CAP_GPU_H = 450.0                                        # §4c 상한_제안 (사용자 비준)
N_LI_2X2X2 = 192

G2 = {"T_kin_rel": 0.01, "T_elem_rel": 0.03, "stat_nse": 3.0, "P_nse": 3.0, "P_floor_GPa": 0.01,
      "anion_msd_A2": 1.0, "ps_bond_A": 2.6, "blowup_rel": 0.10}
MIN_WINDOW_PASS = 4                                      # 결측 규칙: 창 5 점 중 ≥ 4
G1 = {"V0_rel": 0.01, "B0_rel": 0.20, "B0p_abs": 1.5}
GMODE = {"end_diff_GPa": 0.002, "max_abs_GPa": 0.01, "n_frames_each": 10}
GMODE_NVT_T = (253.15, 293.15, 333.15)   # 개정 4 FD Q5 — 부피 고정 NVT 짧은 런 세 온도 (개정 3 Q12 로 빠진 가운데 293.15 K 를 되살림)
GMODE_SOURCES = {**{f"nvt_T{T:.2f}": f"gmode_nvt_T{T:.2f}" for T in GMODE_NVT_T},
                 "pilot": f"pilot_c1_T{PILOT_T:.2f}"}            # G-mode 판독 묶음 → 런 (드라이버 k1_job_gmode 가 이 표를 읽는다)
GMODE_ENDS = (f"nvt_T{min(GMODE_NVT_T):.2f}", f"nvt_T{max(GMODE_NVT_T):.2f}")   # 판정식 그대로 — 두 끝 (253.15 대 333.15 K) 평균 차
G3_REL = 0.20
G5_PMIN = 0.01
G8 = {"thr_K": 1e-5, "overlap_max": 2.0, "M_min": 20, "M_max": 40, "spacing_min_ps": 4.0, "n_boot": 1000,
      "probe_n": 5, "dP_target_GPa": 0.0087}
G9 = {"imag_THz": 0.3, "imag_frac_max": 0.01, "R_cold_min": 0.9, "vol_scales": (0.99, 1.00, 1.01)}
HOP = {"sustain_ps": 2.0, "flag_frac": {333.15: 0.05, 353.15: 0.10}, "mobile_frac": 0.20, "mobile_T": 333.15,
       "mobile_n_configs": 2}
CURV = {"resid_nsig": 4.0, "resid_n_configs": 2, "c_nsig": 2.0}
FLEX = {"angle_deg": 1.5, "aniso_rel": 0.015, "vol_rel": 0.010, "nsig": 2.0, "catastrophic_vol_rel": 0.05}
TAGS = ("고전 MD (classical MD)", "담금질 배치 (quenched configurations)", "모양 고정 (fixed cubic shape)",
        "UMA 모델 값 (uma-s-1p1 · omat)")

ENSEMBLE_CLASS = {"npt_mtk_iso": "IsotropicMTKNPT", "npt_mtk_full": "MTKNPT", "langevin_nvt": "Langevin"}
BERENDSEN_CLASSES = ("NPTBerendsen", "NVTBerendsen", "Inhomogeneous_NPTBerendsen", "NPTBerendsenInhomogeneous")

# ── 열린 선택 (카드 원문이 정하지 않았던 것 · 메모 §5 와 같은 번호) — 개정 3 (여덟) · 개정 4 (열다섯) 로 전부 '결정' ──────────
#   by = 그 Q 를 정한 개정 (카드 키 'Q<번호>_…' 가 있는 곳) · Q23 은 개정 3 에서 정했고 개정 4 FD Q1 이 규칙을 덮었다 (amended_by).
#   미정이 하나라도 남으면 봉인하지 않는다 (card_amend_problem · 개정 4 FD Q6 — 결과 뒤 손잡이) · 판독의 open_choices_pending 은 빈 칸.
DECIDED_BY = "사용자 2026-12-01 저녁 '권고대로' · 카드 ⏩_개정_3_열린_질문_일곱_2026_12_01"
DECIDED_BY4 = "사용자 2026-12-01 '권고대로해' · 카드 ⏩_개정_4_FD_반영_2026_12_01 (권고 그대로)"
CARD_AMEND3_KEY = "⏩_개정_3_열린_질문_일곱_2026_12_01 (결과 전 · 계산 0 건)"
CARD_AMEND4_KEY = "⏩_개정_4_FD_반영_2026_12_01 (결과 전 · 계산 0 건)"
AMEND4_DECIDED_PREFIX = "결정 (권고 그대로) — "      # 개정 4 의 'Q<번호>_' 칸 글자 = 이 머리 + json(값) + ' · ' + 까닭 (card_amend_problem 이 본다)
OPEN_CHOICES = {
    "Q1_g8_label_precedence": {"value": "amend2_literal", "status": "결정", "by": DECIDED_BY,
                               "why": "개정 2 문구를 글자 그대로 — σ(βΔU) ≤ 2 이고 공분산 항을 넣은 |δα| > 1e-5 (점 추정) → 'G8 fail (UMA bias exceeds "
                                      "threshold)' · 2σ 유의 여부는 따로 적는다 · 나머지 두 이름표는 §4 G8 원문 그대로"},
    "Q2_g8_bulk_modulus": {"value": "B_T_NVT_C2", "status": "결정", "by": DECIDED_BY,
                           "why": "δα = Δ(δP)/(80 K · B_T) 의 B_T 가 어느 것인지 없다 — 권고: G6 과 같은 C2 의 B_T (NVT 길)"},
    "Q3_control_lengths_ps": {"status": "결정", "by": DECIDED_BY, "value": {"C1": 200.0, "C2": 140.0, "C3": 200.0, "C4": "t_prod", "C5": "t_prod",
                                        "C6": "t_prod", "G8_uma": 200.0},
                              "why": "대조 런 길이는 §4c 비용 표에만 있다 (C1 2×220 · C2 4×160 · C3 2×220 · C4–C6 320 = 20 + t_prod)"},
    "Q4_c5_damping": {"value": "time_fixed", "status": "결정", "by": DECIDED_BY4,
                      "why": "dt 1 fs 런의 감쇠를 스텝 (100 · 1000) 으로 둘지 시간 (200 fs · 2 ps) 으로 둘지 — 권고: 시간 고정 (dt 만 바꾼다)"},
    "Q5_c3_c6_anneal_ps": {"value": 50.0, "status": "결정", "by": DECIDED_BY,
                           "why": "§4c 는 C3 담금질 30 ps · C6 50 ps · 개정 1 Q8 은 '같은 600 K 어닐' — 권고: 둘 다 50 ps (주 배치와 같은 규칙)"},
    "Q6_c6_temperatures": {"value": [253.15, 333.15], "status": "결정", "by": DECIDED_BY4, "why": "C6 두 런의 온도가 없다 — 권고: 창 두 끝 (C3 와 같다)"},
    "Q7_retry_position": {"value": "immediately_after", "status": "결정", "by": DECIDED_BY4,
                          "why": "G2 재시도 (새 속도 시드 1 회) 를 어디에 넣는지 없다 — 권고: 떨어진 런 바로 뒤"},
    "Q8_stationarity_rule_attempts": {"value": "any_attempt", "status": "결정", "by": DECIDED_BY4,
                                      "why": "§3 ⑦ '정상성이 떨어지면' 을 재시도로 통과한 런까지 세는지 — 권고: 모든 시도 (보수)"},
    "Q9_discontinuity_counting": {"value": "configs_with_any_point", "status": "결정", "by": DECIDED_BY4,
                                  "why": "§3 ⑥ '어느 점이든 잔차 > 4σ 가 배치 둘 이상' — 권고: 어느 점이든 > 4σ 가 있는 배치 수 ≥ 2 (보수)"},
    "Q10_g9_framework_mode": {"value": 0.5, "status": "결정", "by": DECIDED_BY4,
                              "why": "'골격 (P · S · Cl) 허수 모드' 판정 기준이 없다 — 권고: 고유벡터 무게 Σ_골격 |e|² > 0.5"},
    "Q11_g9_volume_and_relax": {"status": "결정", "by": DECIDED_BY4, "value": {"V0": "DFT_V0_structure_file", "fmax_eV_A": 0.005, "delta_A": 0.01,
                                          "q_set": "commensurate_2x2x2"},
                                "why": "G9 의 V₀ (DFT V₀ 로 읽음) · 이완 문턱 · 변위 · q 집합이 없다 — 권고값"},
    "Q12_gmode_pilot_T": {"value": 333.15, "status": "결정", "by": DECIDED_BY,
                          "why": "G-mode 원문의 '파일럿 프레임 (293.15 K)' 은 개정 1 Q4 (파일럿 333 K) 전 문구 — 권고: 실제 파일럿 (333.15 K) 프레임"},
    "Q13_extension_length": {"value": "scale_to_target", "status": "결정", "by": DECIDED_BY4,
                             "why": "연장 규칙 '같은 길이만큼 연장 (최대 600)' 의 길이가 없다 — 권고: t·(σ_within/σ_target)² 를 100 ps 로 올림 (최대 600)"},
    "Q14_discard_extension": {"value": {"rule": "double_once_then_campaign_stop", "factor": 2.0, "max_checks": 2},
                              "status": "결정", "by": DECIDED_BY,
                              "why": "과도 판정이 떨어지면 버림을 한 번만 두 배 (20 → 40 ps · 모든 런) 하고 같은 판정을 한 번 더 (같은 파일럿 궤적 · "
                                     "새 MD 없음) · 그래도 떨어지면 α(T) 캠페인 전체 멈춤 (파일럿 뒤의 어떤 잡도 시작하지 않는다 · 다음은 새 사용자 결정) · "
                                     "더 늘리지 않는다 — 12-01 저녁 고침 (옛 읽기: 333.15 K 런만 결측으로 건너뜀)"},
    "Q15_nvt_stationarity": {"value": "P_total_halves", "status": "결정", "by": DECIDED_BY4,
                             "why": "NVT 런 (C2 · G-mode) 은 V 가 고정 — 권고: 같은 정상성 규칙을 P_total 에"},
    "Q16_g1_relax_fmax": {"value": 0.01, "status": "결정", "by": DECIDED_BY4, "why": "G1 '셀 고정 이온 이완' 문턱이 없다 — 권고 0.01 eV/Å (수렴 못 하면 G1 판정 불가)"},
    "Q17_g8_snapshot_grid": {"value": "40_grid_every_5ps", "status": "결정", "by": DECIDED_BY4,
                             "why": "M = 20 이면 어느 스냅숏인지 없다 — 권고: 5 ps (≥ 2τ_V) 격자 40 점 중 짝수 번째 · 탐침 5 장은 8 번째마다 (두 집합에 다 든다)"},
    "Q18_anneal_redraw_seed": {"value": "seed_c_plus_1000k", "status": "결정", "by": DECIDED_BY4,
                               "why": "담금질 검사에 떨어지면 '같은 규칙으로 다시 뽑는다' — 다시 뽑는 시드가 없다 — 권고: 담금질 시드 c + 1000·k"},
    "Q19_order_seed": {"value": "sha256(decision_id)[:8]", "status": "결정", "by": DECIDED_BY4,
                       "why": "섞는 순서의 시드 값 자체 — 권고: 결정 ID 의 sha256 앞 8 자리 (사람이 고르지 않는다)"},
    "Q20_extension_restart": {"value": "positions_momenta_cell_only", "status": "결정", "by": DECIDED_BY4,
                              "why": "연장 (이어 돌리기) 에서 Nosé–Hoover 사슬 · 바로스탯 운동량은 0 에서 다시 — 권고: 그대로 · 버림 없음"},
    "Q21_one_queue_per_root": {"value": "serial_single_queue", "status": "결정", "by": DECIDED_BY,
                               "why": "봉인 순서는 직렬이다 — 한 루트에 큐 하나 (잠금). GPU 여럿 병렬은 순서를 나누는 새 결정 — 권고: 직렬 하나로 시작"},
    "Q23_transient_se_source": {"value": {"rule": "first_vs_last_window_ref_fixed_blocks_student_t", "window_ps": 30.0,
                                          "block_ps": 10.0, "K_min": 4, "t_quantile": 0.975},
                                "status": "결정", "by": DECIDED_BY, "amended_by": DECIDED_BY4 + " · FD_Q1_Q2 (개정 3 Q23 을 덮는다)",
                                "why": "개정 4 FD Q1 · Q2 — 버림 D 뒤 ln V 의 첫 창 (W = 30 ps) 평균 대 끝 창 (W) 평균 · 잣대 SE 는 첫 창 뒤 기준 구간 "
                                       "[D + W, 끝] 을 B = 10 ps 고정 블록 (끝에 맞춰 K = ⌊구간/B⌋ · 앞 나머지 버림) 으로 — SE_ref = sd(블록 평균, ddof 1)/√K · "
                                       "SE_W = SE_ref·√(K·B/W) · 지남 ⇔ |Δ| ≤ t_{0.975, K−1}·√2·SE_W · K < 4 → 창이 모자라다 · 첫 창의 SE 는 안 쓴다 · "
                                       "파일럿 τ̂_V > 2.5 ps (B < 4 τ̂_V) 면 기록만 (B 를 안 바꾼다). 옛 판 (개정 3 · 20 ps 창 · 2√2 × 끝 창 블록 SE) 은 "
                                       "합성 AR(1) 에서 τ_V 1 · 2 ps 거짓 멈춤 11.4 · 18.3 % 였다 (agy FD Q1 · Q2)"},
    "Q22_driver_version_reading": {"value": "md_driver_sha256_and_nvidia_driver", "status": "결정", "by": DECIDED_BY4,
                                   "why": "FA Q7 '드라이버 판' 을 MD 드라이버 sha256 과 NVIDIA 드라이버 판 둘 다로 읽었다 (둘 다 대조) — 권고: 그대로"},
}


TRANSIENT_FACTOR = OPEN_CHOICES["Q14_discard_extension"]["value"]["factor"]         # 개정 3 Q14 — 버림 두 배 (한 번만)
TRANSIENT_MAX_CHECKS = OPEN_CHOICES["Q14_discard_extension"]["value"]["max_checks"]  # 판정은 두 번까지 (더 늘리지 않는다)
_Q23 = OPEN_CHOICES["Q23_transient_se_source"]["value"]                               # 개정 4 FD Q1 · Q2 (개정 3 Q23 을 덮는다)
TRANSIENT_WINDOW_PS = float(_Q23["window_ps"])        # 첫 창 · 끝 창 폭 W
TRANSIENT_BLOCK_PS = float(_Q23["block_ps"])          # 기준 구간 [D + W, 끝] 의 고정 블록 폭 B (끝에 맞춤 · 결과 뒤 안 바꾼다)
TRANSIENT_K_MIN = int(_Q23["K_min"])                  # 블록 K < 4 → 창이 모자라다
TRANSIENT_T_QUANTILE = float(_Q23["t_quantile"])      # t_{0.975, K−1} (양측 95 %)
TRANSIENT_TAU_FLAG_PS = TRANSIENT_BLOCK_PS / 4.0      # 파일럿 τ̂_V > B/4 (= 2.5 ps · B < 4 τ̂_V) → 기록만
TRANSIENT_SHORT = "창이 모자라다"                      # 카드 FD_Q1_Q2 글자 그대로 (card_fd_text_problem 이 본다)
TAU_FLAG_KEY = "transient_tau_flag"                                                   # 계획 결정 키 (기록만 · pilot --apply 가 쓴다)
CAMPAIGN_STOP_KEY = "campaign_stop"                                                   # 계획 결정 키 (pilot --apply 가 쓴다 · 개정 3 Q14)
CAMPAIGN_STOP_LABEL = "campaign stopped — pilot transient not settled (Q14)"          # 카드 Q14_도구_읽기 와 글자 그대로 (selftest 가 본다)
CAMPAIGN_STOP_NEXT = "새 사용자 결정 (next step: a new user decision)"
#: 개정 4 '합성 문' (FD_합성_문) — 봉인 전 · selftest. 합성 AR(1) 위에서 이 도구의 transient_rule 을 그대로 돌린다.
#   ① 과도 없는 파일럿 n_trials 번 (τ_V 2 ps) → 캠페인 멈춤 비율 ≤ 3 % ② 30 ps 까지 남는 1.5 % 경사 (φ 0.9 · 시드 0–29) → 첫 판정 통과 ≤ 3/30
SYNTH_GATE = {"n_trials": 1000, "tau_V_ps": 2.0, "sigma_rel": 0.001, "dt_ps": 0.01, "stop_max_frac": 0.03,
              "ramp_rel": 0.015, "ramp_until_ps": 30.0, "ramp_phi": 0.9, "ramp_seeds": 30, "ramp_first_pass_max": 3}


def pilot_margin_problem(prod_ps=None, eq_ps=EQ_PS, thermo_fs=THERMO_FS):
    """개정 4 FD Q2 — 파일럿 길이가 두 판정 (버림 eq · eq × TRANSIENT_FACTOR) 모두에 창 둘 (첫 · 끝 창 W) 과 기준 구간 블록
    K ≥ TRANSIENT_K_MIN 을 남기는가. 점은 드라이버 thermo 꼴 (0 스텝 줄부터 thermo_fs 마다 · 끝 스텝 포함) 로 센다 — 버림 D 뒤 점 =
    (eq + prod − D)/Δt · K = ⌊(점 − W/Δt) / (B/Δt)⌋. 문제 문자열 또는 None. (20 + 120 ps → 버림 20 뒤 K 9 · 버림 40 뒤 K 7 ·
    개정 3 의 20 + 80 ps 는 버림 40 뒤 K 3 → 막는다.)"""
    prod_ps = PILOT_PROD_PS if prod_ps is None else float(prod_ps)
    dt = float(thermo_fs) / 1000.0
    nW, nB = int(round(TRANSIENT_WINDOW_PS / dt)), int(round(TRANSIENT_BLOCK_PS / dt))
    for dsc in [float(eq_ps), float(eq_ps) * TRANSIENT_FACTOR][:TRANSIENT_MAX_CHECKS]:
        n = int(round((eq_ps + prod_ps - dsc) / dt))
        K = (n - nW) // nB if n >= 2 * nW else 0
        if n < 2 * nW or K < TRANSIENT_K_MIN:
            return (f"파일럿 {eq_ps:g} + {prod_ps:g} ps — 버림 {dsc:g} ps 뒤 {n} 점 · 창 둘 {2 * nW} 점 · 기준 구간 블록 K = {K} "
                    f"< {TRANSIENT_K_MIN} (개정 4 FD Q2)")
    return None


def open_choices_split(choices=None):
    """(결정 dict · 미정 목록) — 판독 기록이 둘을 따로 적는다 (개정 4 뒤 결정 23 · 미정 0 — 칸은 남긴다)."""
    choices = OPEN_CHOICES if choices is None else choices
    dec = {k: v["value"] for k, v in choices.items() if v.get("status") == "결정"}
    return dec, sorted(k for k in choices if k not in dec)


class RefuseStart(RuntimeError):
    """시작하지 않는다 (카드 규칙) — 환경 지문 · MTK 클래스 · 봉인 · 순서 · 상한 · 결정 누락."""


class StopReadout(RuntimeError):
    """판독하지 않는다 (짝 깨짐 · 잘못된 기록 · 정본 레지스트리 쓰기)."""


# ═══════════════════════════════════════════ 작은 도구 ════════════════════════════════════════════════════════
def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _sha256_json(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def _utc():
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _tkey(T):
    return f"T{float(T):.2f}"


def _fin(x):
    try:
        return x is not None and math.isfinite(float(x))
    except (TypeError, ValueError):
        return False


def _write_json(path, obj):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=float))
    os.replace(tmp, path)


# ═══════════════════════════════════════════ ① 계획 · 순서 · 시드 · 상한 ═══════════════════════════════════════
def default_order_seed():
    """Q19 권고 — 결정 ID 의 sha256 앞 8 자리 (사람이 고른 수가 아니다)."""
    return int(hashlib.sha256(DECISION_ID.encode()).hexdigest()[:8], 16)


def velocity_seed(run_id, attempt=1):
    """런마다 결정적 속도 시드 (§3 ⑤ '(c · T) 에서 결정적으로') — 재시도는 attempt 로 새 시드 (G2)."""
    return int(hashlib.sha256(f"{DECISION_ID}|{run_id}|attempt{int(attempt)}".encode()).hexdigest()[:8], 16)


def interleave(run_ids, seed, salt):
    """봉인 순열 (FA Q7) — 같은 시드 · 같은 목록이면 늘 같은 순서. salt 로 블록마다 다른 순열."""
    ids = sorted(run_ids)
    rng = np.random.default_rng([int(seed), int(hashlib.sha256(salt.encode()).hexdigest()[:8], 16)])
    return [ids[i] for i in rng.permutation(len(ids))]


def _md(run_id, group, block, T, *, structure, ensemble="npt_mtk_iso", P=0.0, sc=(2, 2, 2), dt=DT_FS,
        eq="discard", prod, config=None, vscale=None, volume="none", source=""):
    return {"run_id": run_id, "kind": "md", "group": group, "block": block, "T_K": float(T), "P_ext_GPa": float(P),
            "ensemble": ensemble, "supercell": list(sc), "dt_fs": float(dt), "eq": eq, "prod": prod,
            "config_id": config, "structure": structure, "volume": volume, "volume_scale": vscale,
            "thermo_fs": THERMO_FS, "frame_ps": FRAME_PS, "tchain": TCHAIN, "pchain": PCHAIN, "friction": FRICTION,
            "source": source}


def _job(run_id, kind, group, block, source, **kw):
    d = {"run_id": run_id, "kind": kind, "group": group, "block": block, "source": source}
    d.update(kw)
    return d


def build_roster(order_seed, configs=CONFIGS):
    """카드 §4c 멈춤 순서 ① · ② 그대로의 실행 목록. 반환 (runs dict, blocks [[id…], [id…]])."""
    L = OPEN_CHOICES["Q3_control_lengths_ps"]["value"]
    runs, b1, b2 = {}, [], []

    def add(lst, r):
        runs[r["run_id"]] = r
        lst.append(r["run_id"])

    # ① 0 단계 — G1 · G9 (MD 아님) · G-mode NVT · 담금질 (파일럿이 c1 을 쓴다) · 파일럿 · G-mode 판독
    add(b1, _job("g1_eos", "eos", "stage0", 1, "§4 G1 · 개정 없음", structure="v0", supercell=[1, 1, 1]))
    add(b1, _job("g9_phonons", "phonons", "stage0", 1, "§2 R(T) · 개정 1 Q6 · 개정 2 정의", structure="v0",
                 supercell=[1, 1, 1], phonon_supercell=[2, 2, 2]))
    for T in GMODE_NVT_T:                                # 개정 4 FD Q5 — 253.15 · 293.15 · 333.15 K (293.15 K 를 되살림)
        add(b1, _md(f"gmode_nvt_{_tkey(T)}", "stage0", 1, T, structure="v0", ensemble="langevin_nvt", eq=5.0, prod=5.0,
                    volume="structure", source="§4 G-mode (DFT V₀ × 8 · 평형 5 + 5 ps) · 개정 4 FD Q5 (세 온도)"))
    for c in configs:
        add(b1, _job(f"anneal_{c}", "anneal", "anneal", 1, "§1b 배열_층 (600 K · 50 ps · FIRE 0.03)", config_id=c,
                     supercell=[2, 2, 2], anneal_T=600.0, anneal_ps=50.0, fmax=0.03, d_disorder=0.0))
    add(b1, _md(f"pilot_c1_{_tkey(PILOT_T)}", "pilot", 1, PILOT_T, structure="config:c1", eq=EQ_PS, prod=PILOT_PROD_PS,
                config="c1", source="§3b 길이_규칙 · 개정 1 Q4 (333 K) · 개정 4 FD Q2 (생산 120 ps) · 본 런에 안 쓴다"))
    add(b1, _job("gmode_eval", "gmode", "stage0", 1, "§4 G-mode (프레임 각 10 · Q12 · 개정 4 FD Q5 — NVT 세 온도 + 파일럿)"))
    main = [_md(f"main_{c}_{_tkey(T)}", "main", 1, T, structure=f"config:{c}", prod="t_prod", config=c,
                source="§2 머리값 · §1b") for c in configs for T in T_WINDOW]
    for r in main:
        runs[r["run_id"]] = r
    b1 += interleave([r["run_id"] for r in main], order_seed, "main_window")
    for T in (253.15, 333.15):
        add(b1, _md(f"g8_uma_{_tkey(T)}", "G8", 1, T, structure="v0", sc=(1, 1, 1), prod=L["G8_uma"],
                    source="§4 G8 (52 원자 · 평형 20 + 생산 200)"))
    add(b1, _job("g8_dft", "external", "G8", 1, "§4 G8 DFT 단일점 (QE GPU · 이 드라이버 밖)"))
    for P in (+0.2, -0.2):
        add(b1, _md(f"c1_c1_{_tkey(T_CENTER)}_P{P:+.2f}", "C1", 1, T_CENTER, structure="config:c1", P=P, prod=L["C1"],
                    config="c1", source="§2 B_T,resp (C1)"))
    for T, vs, tag in ((253.15, 1.0, "Vfix"), (333.15, 1.0, "Vfix"), (T_CENTER, 1.01, "Vp1"), (T_CENTER, 0.99, "Vm1")):
        add(b1, _md(f"c2_c1_{_tkey(T)}_{tag}", "C2", 1, T, structure="config:c1", ensemble="langevin_nvt",
                    prod=L["C2"], config="c1", vscale=vs, volume="c2_volume",
                    source="§2 α_NVT (C2) · 개정 1 Q2 (⟨V⟩_NPT(293 K) 중심)"))
    # ② 바깥 2 점 → C3 → C4 → C5 → C6
    outer = [_md(f"main_{c}_{_tkey(T)}", "outer", 2, T, structure=f"config:{c}", prod="t_prod", config=c,
                 source="§1b 바깥 2 점 (곡률 · 불연속)") for c in configs for T in T_OUTER]
    for r in outer:
        runs[r["run_id"]] = r
    b2 += interleave([r["run_id"] for r in outer], order_seed, "outer")
    add(b2, _job("anneal_c3x3", "anneal", "C3", 2, "§3 ③ · 개정 1 Q8 (같은 600 K 어닐 · 다른 배치) · Q5",
                 config_id="c3x3", supercell=[3, 3, 3], anneal_T=600.0,
                 anneal_ps=OPEN_CHOICES["Q5_c3_c6_anneal_ps"]["value"], fmax=0.03, d_disorder=0.0))
    for T in (253.15, 333.15):
        add(b2, _md(f"c3_c3x3_{_tkey(T)}", "C3", 2, T, structure="config:c3x3", sc=(3, 3, 3), prod=L["C3"],
                    config="c3x3", source="§3 ③ C3 · G7"))
    add(b2, _md(f"c4_c1_{_tkey(T_CENTER)}_full", "C4", 2, T_CENTER, structure="config:c1", ensemble="npt_mtk_full",
                prod="t_prod", config="c1", source="§3 ② C4 · 개정 1 Q3 · 개정 2 Q5 · 확인 칸 ⑥"))
    add(b2, _md(f"c5_c1_{_tkey(353.15)}_dt1", "C5", 2, 353.15, structure="config:c1", dt=1.0, prod="t_prod",
                config="c1", source="§3 ⑫ C5 · 개정 1 Q2 · Q8 · Q4"))
    add(b2, _job("anneal_c6", "anneal", "C6", 2, "§1c C6 (d = 0.5 · 민감도 기록)", config_id="c6", supercell=[2, 2, 2],
                 anneal_T=600.0, anneal_ps=OPEN_CHOICES["Q5_c3_c6_anneal_ps"]["value"], fmax=0.03, d_disorder=0.5))
    for T in OPEN_CHOICES["Q6_c6_temperatures"]["value"]:
        add(b2, _md(f"c6_c6_{_tkey(T)}", "C6", 2, T, structure="config:c6", prod="t_prod", config="c6",
                    source="§1c C6 · Q6"))
    return runs, [b1, b2]


def _ledger(ledger=None):
    """결정 원장 (경로 · 이미 읽은 dict · 기본 db/governance/decisions.json)."""
    if isinstance(ledger, dict):
        return ledger
    return json.loads(Path(ledger or REPO / "db/governance/decisions.json").read_text())


def decision_binding_problem(decision_id=None, ledger=None):
    """결정 원장에 그 결정 id 가 정확히 하나 · card 칸이 이 카드 · decision_state 'active' · 개정이면 amends 에 본 결정이 있는가 —
    기록 · 시드가 원장과 이어지게 (2026-12-01 개정 3 때 잡았다: 도구가 줄인 id 'D-2026-12-01-space-k1-alpha-t' 를 쓰고 있었다 ·
    원장에는 없다). 개정 4 (FD 반영) 부터 active 도 본다 — 비준 전 (proposed) · 대체된 개정으로 봉인하지 않는다."""
    decision_id = DECISION_ID if decision_id is None else decision_id
    led = _ledger(ledger)
    hit = [x for x in led.get("decisions", []) if x.get("id") == decision_id]
    if len(hit) != 1:
        return f"결정 원장에 {decision_id} 가 {len(hit)} 개 (1 이어야 한다)"
    if hit[0].get("card") != CARD_REL:
        return f"{decision_id} 의 card 칸 {hit[0].get('card')!r} ≠ {CARD_REL}"
    if hit[0].get("decision_state") != "active":
        return f"{decision_id} 의 decision_state {hit[0].get('decision_state')!r} ≠ 'active' (비준 전 · 대체된 결정으로 봉인하지 않는다)"
    if decision_id != DECISION_ID:
        am = hit[0].get("amends")
        am = [am] if isinstance(am, str) else list(am or [])
        if DECISION_ID not in am:
            return f"{decision_id} 의 amends {am} 에 {DECISION_ID} 가 없다 (이 카드의 개정이 아니다)"
    return None


def decisions_binding_problems(ledger=None):
    """봉인 전 원장 결속 — 본 결정 + 이 도구가 옮긴 개정 (AMEND_DECISIONS: 개정 3 · 개정 4) 이 다 원장에 하나씩 · 이 카드 · active."""
    led = _ledger(ledger)
    return [x for x in (decision_binding_problem(i, led) for i in (DECISION_ID,) + AMEND_DECISIONS) if x]


def _card_q_numbers(block):
    """개정 키 안의 'Q<번호>_' 로 **시작하는** 키만 센다 → {번호: 카드 키}. 개정 4 의 규칙 키 'FD_…' (예: 'FD_Q1_Q2_…' ·
    'FD_Q7_…') 는 Q 결정이 아니라 세지 않는다 (앞에 붙은 'FD_' 때문에 re.match 가 안 맞는다 · re.search 면 센다 — 쓰지 않는다)."""
    return {int(m.group(1)): k for k in block for m in [re.match(r"Q(\d+)_", k)] if m}


def card_fd_text_problem(block):
    """개정 4 FD 규칙 키의 글자 핀 — 도구 상수 (W · B · K 최소 · t 분위 · τ̂_V 기록 문턱 · 파일럿 길이 · thermo 줄 · 판정마다 K ·
    합성 문 · G-mode 세 온도 · 판정식) 가 카드 글자에 그대로 있는가. 카드는 봉인 (고치지 않는다) — 갈라지면 도구를 고친다."""
    G = SYNTH_GATE
    dt = THERMO_FS / 1000.0
    nW, nB = int(round(TRANSIENT_WINDOW_PS / dt)), int(round(TRANSIENT_BLOCK_PS / dt))
    T_end = EQ_PS + PILOT_PROD_PS
    n_lines = int(round(T_end / dt)) + 1
    Ks = [(int(round((T_end - d_) / dt)) - nW) // nB for d_ in (EQ_PS, EQ_PS * TRANSIENT_FACTOR)]
    want = {
        "FD_Q1_Q2_과도_판정_통계 (개정 3 Q23 을 덮는다)": [
            f"첫 창 (W = {TRANSIENT_WINDOW_PS:g} ps)", f"폭 B = {TRANSIENT_BLOCK_PS:g} ps 고정 블록", "끝에 맞춰 K = ⌊구간/B⌋ 블록 (앞 나머지는 버림)",
            "SE_ref = sd(블록 평균, ddof 1)/√K", "SE_W = SE_ref · √(K·B/W)", f"t_{{{TRANSIENT_T_QUANTILE:g}, K−1}} · √2 · SE_W",
            f"K < {TRANSIENT_K_MIN} → '{TRANSIENT_SHORT}'", "첫 창의 SE 는 판정에 안 쓴다",
            f"τ̂_V 가 {TRANSIENT_TAU_FLAG_PS:g} ps 를 넘으면 (B < 4 τ̂_V) 판독에 기록만"],
        "FD_Q2_파일럿_길이 (개정 3 파일럿_길이 를 덮는다)": [
            f"{PILOT_T:g} K 파일럿 = 평형 (버림) {EQ_PS:g} ps + 생산 {PILOT_PROD_PS:g} ps = {T_end:g} ps", f"→ {n_lines:,} 줄",
            f"기준 구간 [{EQ_PS + TRANSIENT_WINDOW_PS:g}, {T_end:g}] ps (K = {Ks[0]})",
            f"기준 구간 [{EQ_PS * TRANSIENT_FACTOR + TRANSIENT_WINDOW_PS:g}, {T_end:g}] ps (K = {Ks[1]})"],
        "FD_Q4_같은_궤적": ["같은 파일럿 궤적에서 한다"],
        "FD_합성_문 (도구 봉인 전 · selftest)": [
            f"(Δt {G['dt_ps'] * 1000:g} fs · σ {G['sigma_rel'] * 100:g} %)", f"과도 없는 {T_end:g} ps 파일럿 {G['n_trials']:,} 번",
            f"τ_V {G['tau_V_ps']:g} ps 에서 ≤ {G['stop_max_frac'] * 100:g} %",
            f"{G['ramp_until_ps']:g} ps 까지 남는 {G['ramp_rel'] * 100:g} % 경사 과도", f"시드 0–{G['ramp_seeds'] - 1}",
            f"첫 판정 통과 ≤ {G['ramp_first_pass_max']}/{G['ramp_seeds']}", "도구가 봉인을 거부한다"],
        "FD_Q5_G-mode_세_온도 (§4 G-mode 프레임 온도를 덮는다)": [
            f"{PILOT_T:g} K 파일럿 프레임 {GMODE['n_frames_each']}", " · ".join(f"{T:g}" for T in GMODE_NVT_T) + " K 부피 고정 NVT 짧은 런",
            "평형 5 + 5 ps", f"프레임 각 {GMODE['n_frames_each']}",
            f"두 끝 ({min(GMODE_NVT_T):g} 대 {max(GMODE_NVT_T):g} K) 평균 차 ≤ {GMODE['end_diff_GPa']:g} GPa",
            f"프레임 최대 |ΔP_mode| ≤ {GMODE['max_abs_GPa']:g} GPa"],
    }
    miss = [f"{k} 에 '{f}' 가 없다" for k, frags in want.items() for f in frags if f not in str(block.get(k, ""))]
    if miss:
        return "카드 개정 4 FD 글자 ≠ 도구 상수 — " + " · ".join(miss)
    return None


def card_amend_problem(choices=None, card_path=None):
    """카드 개정 3 · 4 ↔ 도구 열린 선택 (개정 4 · 2026-12-01 — 옛 card_amend3_problem 을 넓혔다). 문제 문자열 또는 None.
      ① 도구 '결정' Q 집합 = 카드 개정 3 의 Q 키 ∪ 개정 4 의 Q 키 ('Q<번호>_' 로 시작하는 키만 · 개정 4 의 규칙 키 'FD_…' 는 안 센다)
      ② 두 개정이 같은 Q 를 둘 다 정하지 않는다 (개정 4 는 남은 미정 15 만)  ③ 도구에 미정이 없다 (결과 뒤 손잡이 · FD Q6)
      ④ 개정 4 의 Q 칸 글자 = '결정 (권고 그대로) — ' + json(도구 값) + ' · ' + 도구 까닭 (값이 권고 그대로인지)
      ⑤ FD 규칙 키의 글자 핀 (card_fd_text_problem)."""
    choices = OPEN_CHOICES if choices is None else choices
    d = json.loads(Path(card_path or REPO / CARD_REL).read_text())
    miss = [k for k in (CARD_AMEND3_KEY, CARD_AMEND4_KEY) if k not in d]
    if miss:
        return f"카드에 {miss} 가 없다"
    q3, q4 = _card_q_numbers(d[CARD_AMEND3_KEY]), _card_q_numbers(d[CARD_AMEND4_KEY])
    tool = {int(re.match(r"Q(\d+)_", k).group(1)): (k, v) for k, v in choices.items()}
    probs = []
    both = sorted(set(q3) & set(q4))
    if both:
        probs.append(f"카드 개정 3 · 4 가 같은 Q {both} 를 둘 다 정한다 (개정 4 는 남은 미정만)")
    card_q = sorted(set(q3) | set(q4))
    tool_dec = sorted(q for q, (k, v) in tool.items() if v.get("status") == "결정")
    if card_q != tool_dec:
        probs.append(f"카드 개정 3 ∪ 4 의 Q {card_q} ≠ 도구 결정 Q {tool_dec}")
    pend = sorted(k for q, (k, v) in tool.items() if v.get("status") != "결정")
    if pend:
        probs.append(f"도구에 미정 {pend} — 결과 뒤 손잡이 (개정 4 FD Q6) · 미정이 있으면 봉인하지 않는다")
    for q, ck in sorted(q4.items()):
        if q in tool:
            k, v = tool[q]
            want = f"{AMEND4_DECIDED_PREFIX}{json.dumps(v['value'], ensure_ascii=False)} · {v['why']}"
            if d[CARD_AMEND4_KEY][ck] != want:
                probs.append(f"카드 {ck} 글자 ≠ 도구 {k} 의 값 · 까닭 (권고 그대로여야 한다)")
    fd = card_fd_text_problem(d[CARD_AMEND4_KEY])
    if fd:
        probs.append(fd)
    return " · ".join(probs) if probs else None


def seal_plan(card_path=None, order_seed=None, cap=CAP_GPU_H, calc="uma", ledger=None):
    """봉인 계획 (파일럿 전 · FA Q7 · Q8). 봉인 부분 = 실행 목록 · 순서 · 멈춤 순서 · 상한 · 결정된 선택 · 카드 해시 · 합성 문 · 비용 어림.
    봉인 전에 차례로 본다 (하나라도 걸리면 RefuseStart): ① 원장 — 본 결정 · 개정 3 · 개정 4 가 하나씩 · 이 카드 · active
    ② 파일럿 여유 (pilot_margin_problem — 두 판정 모두 창 둘 · K ≥ 4) ③ 카드 결속 (card_amend_problem — 결정 Q 집합 · 미정 0 ·
    개정 4 값 글자 · FD 글자 핀) ④ 합성 문 (synthetic_gate — 개정 4 FD: 못 지나면 봉인 거부)."""
    bad = decisions_binding_problems(ledger)
    if bad:
        raise RefuseStart("결속 문제 — 봉인하지 않는다: " + " · ".join(bad))
    pm = pilot_margin_problem()
    if pm:
        raise RefuseStart("파일럿이 짧다 — 봉인하지 않는다: " + pm)
    cp = card_amend_problem(card_path=card_path)
    if cp:
        raise RefuseStart("카드 결속 문제 — 봉인하지 않는다: " + cp)
    sg = synthetic_gate()
    if not sg["pass"]:
        raise RefuseStart("합성 문을 못 지났다 — 봉인하지 않는다 (개정 4 FD_합성_문): " + synthetic_gate_line(sg))
    card_path = Path(card_path or REPO / CARD_REL)
    seed = default_order_seed() if order_seed is None else int(order_seed)
    runs, blocks = build_roster(seed)
    sealed = {"schema": "k1_plan/v1", "card": CARD_REL, "card_sha256": _sha256_file(card_path), "decision": DECISION_ID,
              "amend_decisions": list(AMEND_DECISIONS),
              "calc": calc, "order_seed": seed,
              "order_seed_rule": "Q19 sha256(decision_id)[:8] (개정 4 결정)" if order_seed is None else "사용자가 준 값",
              "cap_gpu_h": float(cap), "stop_order": {"1": blocks[0], "2": blocks[1]}, "runs": runs,
              "open_choices": OPEN_CHOICES,
              "synthetic_gate": {k: v for k, v in sg.items() if k not in ("runtime_s", "memo")},
              "cost_estimate_gpu_h": cost_estimate(runs, blocks),
              "stop_rule": "누적 + 다음 런 견적 > 상한이면 새 런을 시작하지 않는다 · ① 이 끝나기 전에 멈추면 α̅_V 를 내지 않는다 (§4c)",
              "velocity_seed_rule": "sha256('<결정 ID>|<run_id>|attempt<k>')[:8] (재시도마다 새 시드)",
              "sealed_utc": _utc()}
    plan = {"sealed": sealed, "sealed_sha256": _sha256_json(sealed), "decisions": []}
    return plan


def verify_plan(plan, card_path=None):
    """봉인 해시 · 카드 해시. 하나라도 다르면 RefuseStart (봉인 뒤에 계획이나 카드가 바뀌었다)."""
    if _sha256_json(plan["sealed"]) != plan.get("sealed_sha256"):
        raise RefuseStart("봉인 계획의 해시가 맞지 않는다 — 봉인 뒤에 실행 목록 · 순서 · 상한이 바뀌었다")
    card_path = Path(card_path or REPO / plan["sealed"]["card"])
    if card_path.exists() and _sha256_file(card_path) != plan["sealed"]["card_sha256"]:
        raise RefuseStart(f"카드 {card_path.name} 가 봉인 뒤에 바뀌었다 — 새 결정으로 다시 봉인한다")
    return True


def load_plan(root):
    p = Path(root) / "k1_plan.json"
    if not p.exists():
        raise RefuseStart(f"{p} 가 없다 — 'plan seal' 로 먼저 봉인한다")
    plan = json.loads(p.read_text())
    verify_plan(plan)
    return plan


def add_decision(plan, key, value, why, evidence=None, by="agent"):
    rec = {"key": key, "value": value, "why": why, "by": by, "utc": _utc()}
    if evidence:
        rec["evidence"] = str(evidence)
        if Path(evidence).exists():
            rec["evidence_sha256"] = _sha256_file(evidence)
    plan["decisions"].append(rec)
    return rec


def latest_decision(plan, key):
    for d in reversed(plan.get("decisions", [])):
        if d["key"] == key:
            return d["value"]
    return None


class MissingDecision(RefuseStart):
    pass


class CampaignStopped(RefuseStart):
    """개정 3 Q14 (2026-12-01 저녁 고침) — 333 K 파일럿 과도 판정이 버림 20 ps · 40 ps 에서 두 번 다 떨어졌다 → α(T) 캠페인 전체 멈춤.
    파일럿 뒤의 어떤 잡도 시작하지 않는다 (주 · 바깥 · G8 · C1–C6 · 담금질 · G-mode 판독) · 다음은 새 사용자 결정."""


def campaign_stop_record(plan):
    """계획에 적힌 캠페인 멈춤 (pilot --apply 가 쓴다) — 없으면 None."""
    return latest_decision(plan, CAMPAIGN_STOP_KEY)


def campaign_stop_problem(plan, run_id):
    """멈춘 캠페인에서 이 잡을 시작하면 안 되는가 → 이유 또는 None. 남는 것은 봉인 순서에서 파일럿까지 (0 단계 · 담금질 · 파일럿 —
    이미 끝난 런이다) 뿐이다 · 그 밖은 (봉인 순서에 없는 id 포함) 전부 거부한다."""
    if not campaign_stop_record(plan):
        return None
    ids = stop_order_ids(plan)
    keep = ids[:ids.index(f"pilot_c1_{_tkey(PILOT_T)}") + 1]
    if run_id in keep:
        return None
    return f"{run_id}: {CAMPAIGN_STOP_LABEL} — 파일럿 뒤의 어떤 잡도 시작하지 않는다 · 다음은 새 사용자 결정 (개정 3 Q14)"


def resolve_run(plan, run_id):
    """봉인 목록 + 단계 결정 → 실제 설정. 필요한 결정이 없으면 MissingDecision (조용히 기본값을 쓰지 않는다)."""
    S = plan["sealed"]
    try:
        r = dict(run_spec_any(plan, run_id))
    except KeyError:
        raise RefuseStart(f"{run_id} 는 봉인 목록 (add_configs 포함) 에 없다")
    r["plan_sealed_sha256"] = plan["sealed_sha256"]
    r["calc"] = S["calc"]
    why = campaign_stop_problem(plan, run_id)
    if why:                                              # 개정 3 Q14 (12-01 저녁) — MD 가 아닌 잡 (담금질 · G-mode 판독 · G8 DFT) 도 안 연다
        raise CampaignStopped(why)
    if r["kind"] != "md":
        return r
    if latest_decision(plan, "g1") is not True:
        raise MissingDecision("G1 통과 결정이 없다 — G1 이 떨어지거나 아직이면 MD 를 던지지 않는다 (§4 G1)")
    if r["eq"] == "discard":
        v = latest_decision(plan, "discard_ps")
        if v is None:
            raise MissingDecision(f"{run_id}: 버림 길이 결정 (discard_ps) 이 없다 — 333 K 파일럿 과도 판정 뒤 (개정 2 Q1)")
        r["eq_ps"] = float(v)
    else:
        r["eq_ps"] = float(r["eq"])
    if r["prod"] == "t_prod":
        v = latest_decision(plan, "t_prod_ps")
        if v is None:
            raise MissingDecision(f"{run_id}: t_prod 결정이 없다 — 파일럿 길이 규칙 뒤 (§3b)")
        ext = latest_decision(plan, "extend_to_ps")
        r["prod_ps"] = float(max(float(v), float(ext))) if ext is not None and r["group"] in ("main", "outer") else float(v)
    else:
        r["prod_ps"] = float(r["prod"])
    early = r["group"] in ("stage0", "pilot")
    mode = latest_decision(plan, "inference_mode")
    if mode is None and not early:
        raise MissingDecision(f"{run_id}: G-mode 결정 (inference_mode) 이 없다 — 0 단계 뒤")
    r["inference_mode"] = "default" if early else mode
    if r["volume"] == "c2_volume":
        v = latest_decision(plan, "c2_volume_A3")
        if v is None:
            raise MissingDecision(f"{run_id}: C2 고정 부피 (⟨V⟩_NPT(293 K) of c1) 결정이 없다 — 주 런 c1 293.15 K 판독 뒤")
        r["volume_A3"] = float(v) * float(r["volume_scale"])
    if r["group"] == "C5" and OPEN_CHOICES["Q4_c5_damping"]["value"] == "time_fixed":
        r["tdamp_fs"], r["pdamp_fs"] = TDAMP_STEPS * DT_FS, PDAMP_STEPS * DT_FS
    else:
        r["tdamp_fs"], r["pdamp_fs"] = TDAMP_STEPS * r["dt_fs"], PDAMP_STEPS * r["dt_fs"]
    for k in ("thermo_fs", "frame_ps"):
        n = (r[k] * (1000.0 if k == "frame_ps" else 1.0)) / r["dt_fs"]
        if abs(n - round(n)) > 1e-9:
            raise RefuseStart(f"{run_id}: {k} 가 dt 의 정수배가 아니다")
    return r


def estimate_gpu_h(spec, plan):
    """다음 런 견적 (GPU-h). MD = (평형 + 생산) ps × (2 fs / dt) / 처리량 · 처리량은 파일럿이 갈아끼운다 (§4c)."""
    k = spec["kind"]
    if k == "eos":
        return 0.5
    if k == "phonons":
        return 1.5
    if k == "gmode":
        return 0.2
    if k == "external":
        return 0.0
    ps_h_416 = latest_decision(plan, "throughput_ps_per_h_416") or 35.0
    sc = spec.get("supercell") or [2, 2, 2]
    n_cells = int(np.prod(sc))
    scale = {1: 1.0 / 2.0, 8: 1.0, 27: 2.6}.get(n_cells, n_cells / 8.0)   # §4c: 1404 원자 ≈ 2.6 배 · 52 원자 ≈ 73 ps/h
    if k == "anneal":
        return float(spec.get("anneal_ps", 50.0)) / float(ps_h_416) * scale
    ps = float(spec.get("eq_ps", 0.0)) + float(spec.get("prod_ps", 0.0))
    return ps * (DT_FS / float(spec["dt_fs"])) / float(ps_h_416) * scale


def cost_estimate(runs, blocks, t_prod_ps=300.0, discard_ps=EQ_PS, ps_per_h_416=35.0):
    """봉인 때 비용 어림 (GPU-h · 판정 · 상한 검사에 안 쓴다 — 큐는 잡마다 estimate_gpu_h 로 다시 잰다). 실행 목록의 런마다
    estimate_gpu_h 를 §4c 가운데 가정 (35 ps/h · t_prod 300 ps · 버림 20 ps) 으로 — 묶음 (group) · 멈춤 블록 ① ② · 전체 합.
    개정 4 의 293.15 K G-mode NVT 런 (10 ps) 과 140 ps 파일럿이 0 단계 (stage0 · pilot) 몫에 든다."""
    plan0 = {"decisions": [{"key": "throughput_ps_per_h_416", "value": float(ps_per_h_416)}]}
    by_run = {}
    for rid, r in runs.items():
        s = dict(r)
        if s["kind"] == "md":
            s["eq_ps"] = float(discard_ps) if s["eq"] == "discard" else float(s["eq"])
            s["prod_ps"] = float(t_prod_ps) if s["prod"] == "t_prod" else float(s["prod"])
        by_run[rid] = estimate_gpu_h(s, plan0)
    by_group = {}
    for rid, r in runs.items():
        by_group[r["group"]] = by_group.get(r["group"], 0.0) + by_run[rid]
    b1, b2 = (float(sum(by_run[i] for i in b)) for b in blocks)
    return {"assumptions": f"{ps_per_h_416:g} ps/h (416 원자) · t_prod {t_prod_ps:g} ps · 버림 {discard_ps:g} ps (§4c 가운데 · 어림)",
            "by_group": {k: round(v, 4) for k, v in sorted(by_group.items())}, "block1": round(b1, 4), "block2": round(b2, 4),
            "total": round(b1 + b2, 4), "gmode_nvt_runs": {i: round(by_run[i], 4) for i in sorted(by_run) if i.startswith("gmode_nvt_")}}


def ledger_path(root):
    return Path(root) / "k1_ledger.jsonl"


def read_ledger(root):
    p = ledger_path(root)
    if not p.exists():
        return []
    rows = []
    for i, ln in enumerate(p.read_text().splitlines(), 1):
        if ln.strip():
            try:
                rows.append(json.loads(ln))
            except json.JSONDecodeError as e:
                raise RefuseStart(f"장부 {p} 의 {i} 째 줄이 깨졌다 ({e}) — 고치기 전에 새 런을 시작하지 않는다")
    return rows


def append_ledger(root, row):
    row = dict(row)
    row.setdefault("utc", _utc())
    for k in ("run_id", "status", "gpu_h"):
        if k not in row:
            raise ValueError(f"장부 행에 {k} 가 없다")
    if row["status"] not in ("done", "g2_fail", "failed", "missing", "running", "crashed"):
        raise ValueError(f"장부 status 어휘 밖: {row['status']}")
    with open(ledger_path(root), "a") as f:
        f.write(json.dumps(row, ensure_ascii=False, default=float) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return row


def cumulative_gpu_h(rows):
    return float(sum(float(r.get("gpu_h") or 0.0) for r in rows if r.get("status") != "running"))


def cap_check(rows, next_estimate, cap):
    """§4c — 누적 + 다음 런 견적 > 상한이면 False (새 런을 시작하지 않는다)."""
    cum = cumulative_gpu_h(rows)
    ok = cum + float(next_estimate) <= float(cap) + 1e-12
    return ok, cum, (f"누적 {cum:.2f} + 견적 {float(next_estimate):.2f} {'≤' if ok else '>'} 상한 {float(cap):.1f} GPU-h")


def run_state(rows, run_id):
    """'done' · 'missing' · ('retry', k) · 'pending' — 시도 (attempt) 마다 마지막 행이 그 시도의 상태다 (연장 뒤 G2 실패가
    'done' 을 덮을 수 있게). G2 두 번 떨어지면 결측 (§4 G2). 'crashed' (드라이버가 죽음) 는 시도로 세지 않는다 — 비용만 센다."""
    last = {}
    for r in rows:
        if r["run_id"] != run_id or r["status"] in ("running", "crashed"):
            continue
        if r["status"] == "missing":
            return "missing"
        last[int(r.get("attempt", 1))] = r["status"]
    if any(v == "done" for v in last.values()):
        return "done"
    fails = sum(1 for v in last.values() if v in ("g2_fail", "failed"))
    if fails >= 2:
        return "missing"
    if fails == 1:
        return ("retry", max(last) + 1)
    return "pending"


def stop_order_ids(plan):
    S = plan["sealed"]
    ids = list(S["stop_order"]["1"]) + list(S["stop_order"]["2"])
    extra = latest_decision(plan, "add_configs") or []
    if extra:                                            # G5 · 연장 규칙 → c4 · c5 를 모든 온도에 (① 창 끝 · ② 바깥 끝에 섞어 붙인다)
        runs, _ = build_roster(S["order_seed"], configs=tuple(extra))
        add1 = [k for k, v in runs.items() if v.get("group") in ("anneal", "main")]
        add2 = [k for k, v in runs.items() if v.get("group") == "outer"]
        i1 = len(S["stop_order"]["1"])
        ids = ids[:i1] + interleave(add1, S["order_seed"], "add_window") + ids[i1:] + interleave(add2, S["order_seed"], "add_outer")
    return ids


def block_of(plan, run_id):
    S = plan["sealed"]
    if run_id in S["stop_order"]["1"]:
        return 1
    if run_id in S["stop_order"]["2"]:
        return 2
    return 1 if (run_id.startswith("anneal_") or run_id.split("_")[-1] in [_tkey(t) for t in T_WINDOW]) else 2


def run_spec_any(plan, run_id):
    """봉인 목록 또는 add_configs 로 붙은 런의 틀."""
    S = plan["sealed"]
    if run_id in S["runs"]:
        return S["runs"][run_id]
    extra = latest_decision(plan, "add_configs") or []
    runs, _ = build_roster(S["order_seed"], configs=tuple(extra))
    return runs[run_id]


def block1_complete(plan, rows):
    """멈춤 순서 ① 이 다 끝났나 (모든 런이 done 또는 결측)."""
    ids = [i for i in stop_order_ids(plan) if block_of(plan, i) == 1]
    return all(run_state(rows, i) in ("done", "missing") for i in ids)


# ═══════════════════════════════════════════ ② 환경 지문 ═══════════════════════════════════════════════════════
FP_KEYS = ("calc", "uma_checkpoint_sha256", "fairchem_core", "ase", "torch", "cuda", "nvidia_driver", "gpu_name",
           "numpy", "python", "hostname", "md_driver_sha256", "k1_module_sha256")


def _pkg_version(name):
    from importlib import metadata
    try:
        return metadata.version(name)
    except Exception:
        return None


def find_uma_checkpoints():
    """fairchem 캐시의 uma-s-1p1.pt — 기계마다 캐시가 다르면 환경 변수 K1_UMA_CHECKPOINT 로 그 파일 하나를 준다 (기계 중립)."""
    import glob
    if os.environ.get("K1_UMA_CHECKPOINT"):
        return [os.path.realpath(os.environ["K1_UMA_CHECKPOINT"])]
    pats = ["~/.cache/fairchem/models--facebook--UMA/**/uma-s-1p1.pt",
            "~/.cache/huggingface/hub/models--facebook--UMA/**/uma-s-1p1.pt"]
    out = []
    for p in pats:
        out += glob.glob(os.path.expanduser(p), recursive=True)
    return sorted(set(os.path.realpath(x) for x in out))


def ledger_checkpoint_sha():
    d = json.loads((REPO / CKPT_LEDGER_REL).read_text())
    return d["기준_체크포인트"]["sha256"]


def collect_fingerprint(calc_kind, driver_path=None, checkpoint_paths=None):
    """잡 시작 때의 환경 지문 (FA Q7): UMA 체크포인트 sha256 · ASE · PyTorch · CUDA · NVIDIA 드라이버 · MD 드라이버 판 (sha256) ·
    이 모듈 판 · fairchem · numpy · python · 호스트 · GPU 이름. 못 읽은 칸은 None 으로 적는다 (지어내지 않는다)."""
    fp = {"calc": calc_kind, "ase": _pkg_version("ase"), "numpy": _pkg_version("numpy"),
          "python": platform.python_version(), "hostname": platform.node(),
          "fairchem_core": _pkg_version("fairchem-core"), "torch": None, "cuda": None, "gpu_name": None,
          "nvidia_driver": None, "uma_checkpoint_sha256": None, "uma_checkpoints": None,
          "md_driver_sha256": _sha256_file(driver_path or REPO / DRIVER_REL),
          "k1_module_sha256": _sha256_file(__file__)}
    try:
        import torch                                     # noqa: F401
        fp["torch"] = torch.__version__
        fp["cuda"] = torch.version.cuda
        if torch.cuda.is_available():
            fp["gpu_name"] = torch.cuda.get_device_name(0)
    except Exception:
        pass
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=20)
        if r.returncode == 0 and r.stdout.strip():
            fp["nvidia_driver"] = sorted(set(x.strip() for x in r.stdout.splitlines() if x.strip()))[0]
    except Exception:
        pass
    fp["tools_git"] = tools_git_state([Path(driver_path or REPO / DRIVER_REL), Path(__file__)])
    if calc_kind == "uma":
        paths = find_uma_checkpoints() if checkpoint_paths is None else list(checkpoint_paths)
        shas = sorted(set(_sha256_file(p) for p in paths))
        fp["uma_checkpoints"] = [{"path": p} for p in paths]
        fp["uma_checkpoint_sha256"] = shas[0] if len(shas) == 1 else (None if not shas else "AMBIGUOUS:" + ",".join(shas))
    return fp


def tools_git_state(paths):
    """도구 파일이 커밋된 판 그대로인가 (G0 '결과 전 커밋 · sha 를 결과에'). HEAD 는 적기만 한다 (다른 파일 커밋으로 바뀐다)."""
    out = {"head": None, "clean": {}}
    try:
        r = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=20)
        out["head"] = r.stdout.strip() or None
        for p in paths:
            q = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", str(p)], capture_output=True, text=True,
                               timeout=20)
            out["clean"][Path(p).name] = (q.returncode == 0 and q.stdout.strip() == "")
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def fingerprint_problems(fp, calc_kind):
    """지문 자체의 문제 (첫 잡이든 아니든). UMA 면 체크포인트가 하나로 정해지고 원장 값과 같아야 한다."""
    q = []
    if fp.get("ase") is None:
        q.append("ASE 판을 못 읽었다")
    if calc_kind == "uma":
        s = fp.get("uma_checkpoint_sha256")
        if not s:
            q.append("UMA 체크포인트 파일을 못 찾았다 — 해시 없이 시작하지 않는다")
        elif s.startswith("AMBIGUOUS"):
            q.append(f"UMA 체크포인트가 여럿이고 해시가 다르다 ({s}) — 어느 것을 쓰는지 정해지지 않는다")
        elif s != ledger_checkpoint_sha():
            q.append(f"UMA 체크포인트 sha256 {s[:16]}… ≠ 원장 {CKPT_LEDGER_REL} 의 기준값 — 다른 가중치다")
        if not fp.get("torch") or not fp.get("fairchem_core"):
            q.append("torch · fairchem 판을 못 읽었다")
        tg = fp.get("tools_git") or {}
        if not tg.get("head") or not tg.get("clean") or not all(tg["clean"].values()):
            q.append(f"드라이버 · k1 모듈이 커밋된 판이 아니다 ({tg}) — 결과 전 커밋된 도구로만 돈다 (G0)")
    return q


def compare_fingerprint(ref, now):
    return [f"{k}: 첫 잡 {ref.get(k)!r} ≠ 지금 {now.get(k)!r}" for k in FP_KEYS if ref.get(k) != now.get(k)]


def check_or_init_reference(root, fp, first_job=False):
    """첫 잡 지문과 대조 — 다르면 RefuseStart. 기준 파일은 **첫 잡임을 밝힐 때만** 만든다 (경로 오타로 새 기준이 조용히
    생기는 길을 막는다)."""
    p = Path(root) / "k1_env_reference.json"
    probs = fingerprint_problems(fp, fp.get("calc"))
    if probs:
        raise RefuseStart("환경 지문 문제 — " + " · ".join(probs))
    if p.exists():
        if first_job:
            raise RefuseStart(f"{p} 가 이미 있다 — 첫 잡 기준을 다시 만들지 않는다 (기계 · 판을 바꾸려면 새 결정)")
        ref = json.loads(p.read_text())
        bad = compare_fingerprint(ref["fingerprint"], fp)
        if bad:
            raise RefuseStart("환경 지문이 첫 잡과 다르다 — 시작하지 않는다 (FA Q7): " + " · ".join(bad))
        return ref
    if not first_job:
        raise RefuseStart(f"첫 잡 기준 {p} 가 없다 — 첫 잡이면 --k1_first_job 을 밝힌다 (자동으로 만들지 않는다)")
    ref = {"fingerprint": fp, "fingerprint_sha256": _sha256_json({k: fp.get(k) for k in FP_KEYS}), "utc": _utc()}
    _write_json(p, ref)
    return ref


def require_mtk(module=None):
    """카드 §1b · §3 ①: 설치 판에 IsotropicMTKNPT · MTKNPT 가 없으면 시작하지 않는다 (다른 바로스탯으로 바꾸지 않는다)."""
    if module is None:
        try:
            import ase.md.nose_hoover_chain as module
        except Exception as e:
            raise RefuseStart(f"ase.md.nose_hoover_chain 를 못 읽는다 ({type(e).__name__}: {e}) — MTK 없이 시작하지 않는다")
    missing = [n for n in ("IsotropicMTKNPT", "MTKNPT") if not hasattr(module, n)]
    if missing:
        import ase
        raise RefuseStart(f"ASE {getattr(ase, '__version__', '?')} 에 {missing} 가 없다 — 시작하지 않는다 "
                          "(바로스탯을 바꾸려면 카드 개정 · Berendsen 금지)")
    return module.IsotropicMTKNPT, module.MTKNPT


# ═══════════════════════════════════════════ ③ 읽기 · 블록 평균 ═════════════════════════════════════════════════
THERMO_REQUIRED = ("step", "t_ps", "phase", "V_A3", "P_total_GPa", "P_pot_GPa", "T_K", "E_kin_eV")


def read_thermo(path):
    """드라이버의 thermo.csv → 열 dict (숫자 열은 float 배열 · phase 는 문자열 배열). 필수 열이 없으면 StopReadout."""
    with open(path) as f:
        head = f.readline().strip().split(",")
        rows = [ln.rstrip("\n").split(",") for ln in f if ln.strip()]
    miss = [c for c in THERMO_REQUIRED if c not in head]
    if miss:
        raise StopReadout(f"{path}: 필수 열 {miss} 이 없다")
    cols = {}
    for j, c in enumerate(head):
        v = [r[j] if j < len(r) else "nan" for r in rows]
        cols[c] = np.array(v) if c == "phase" else np.array([float(x) for x in v])
    st = cols["step"]
    if len(st) > 1 and np.any(np.diff(st) <= 0):
        raise StopReadout(f"{path}: step 이 단조 증가가 아니다 (두 런을 이어 붙였거나 기록이 깨졌다)")
    return cols


def prod_rows(th):
    return th["phase"] == "prod"


def block_se(x):
    """Flyvbjerg–Petersen 블록 변환 + Jonsson (2018) 자동 고원 판정 → 평균 · SE · τ (스텝 단위 g/2).
    n 이 2 의 거듭제곱이 아니면 단계마다 홀수 끝 하나를 버린다 (FP 원문 방식). 반환 dict · 못 내면 None."""
    from scipy.stats import chi2
    x = np.asarray(x, float)
    if len(x) < 32 or not np.all(np.isfinite(x)):
        return None
    mu = float(x.mean())
    var0 = float(x.var())
    if var0 <= 0:
        return {"mean": mu, "se": 0.0, "var": 0.0, "g": 1.0, "level": 0, "n_blocks": len(x), "warn": "분산 0"}
    lv, y = [], x.copy()
    while len(y) >= 4:
        n = len(y)
        s = float(y.var())
        gam = float(((y[:-1] - mu) * (y[1:] - mu)).sum() / n)
        lv.append((n, s, gam))
        if n % 2:
            y = y[:-1]
        y = 0.5 * (y[0::2] + y[1::2])
    d = len(lv)
    stat = np.array([n * (g / s) ** 2 if s > 0 else 0.0 for n, s, g in lv])
    M = np.cumsum(stat[::-1])[::-1]
    k = d - 1
    for j in range(d):
        if M[j] < chi2.ppf(0.99, d - j):
            k = j
            break
    n_k, s_k, _ = lv[k]
    se = math.sqrt(s_k / (n_k - 1)) if n_k > 1 else float("nan")
    g = max(1.0, se * se * len(x) / var0)
    warn = "고원 없음 (Jonsson: 자료가 모자라다) — SE 는 하한" if k >= d - 1 else None
    return {"mean": mu, "se": se, "var": var0, "g": g, "level": int(k), "n_blocks": int(n_k), "warn": warn}


def tau_from_block(b, dt_ps):
    """적분 자기상관 시간 τ = g·Δt/2 (g = n·SE²/σ² · §3b 의 SE ≈ σ√(2τ/t) 와 같은 정의)."""
    return None if b is None else 0.5 * b["g"] * dt_ps


def read_frames(path):
    """traj.xyz (extxyz) → symbols, pos (T,N,3), cells (T,3,3), steps (T,)."""
    from ase.io import iread
    sym, pos, cells, steps = None, [], [], []
    for a in iread(str(path), index=":"):
        s = a.get_chemical_symbols()
        if sym is None:
            sym = s
        elif s != sym:
            raise StopReadout(f"{path}: 프레임마다 원자 순서 · 종이 다르다")
        pos.append(a.get_positions())
        cells.append(a.cell.array.copy())
        steps.append(int(a.info.get("step", -1)))
    if not pos:
        raise StopReadout(f"{path}: 프레임이 없다")
    return np.array(sym), np.array(pos), np.array(cells), np.array(steps)


FRAMEWORK = ("P", "S", "Cl")
ANIONS = ("S", "Cl")
MASS = {"Li": 6.94, "P": 30.974, "S": 32.06, "Cl": 35.45}


def framework_disp(sym, pos, cells):
    """프레임 0 기준 변위 (Cartesian) — 분수좌표에서 이어 붙이고 (MIC) 그 프레임 셀을 곱한다 (아핀 셀 변형은 변위가 아니다) ·
    골격 (P · S · Cl) 질량 중심 이동을 뺀다 (§2 Li 홉 '골격 COM 을 뺀 궤적'). 반환 disp (T,N,3) · 골격 COM 분율 이동 (T,3)."""
    sym = np.asarray(sym)
    frac = np.einsum("tnj,tjk->tnk", pos, np.linalg.inv(cells))
    df = np.diff(frac, axis=0)
    df -= np.round(df)
    uw = np.concatenate([frac[:1], frac[:1] + np.cumsum(df, axis=0)], axis=0)
    ds = uw - uw[:1]
    fw = np.isin(sym, FRAMEWORK)
    m = np.array([MASS.get(e, 1.0) for e in sym])[fw]
    com = (ds[:, fw] * m[None, :, None]).sum(1) / m.sum()
    ds = ds - com[:, None, :]
    return np.einsum("tnj,tjk->tnk", ds, cells), com


def ps4_fraction(sym, pos, cells, bond=G2["ps_bond_A"]):
    """(프레임, P) 중 P–S ≤ 2.6 Å 가 정확히 넷인 몫 — 1.000 이어야 한다 (G2 골격)."""
    sym = np.asarray(sym)
    iP, iS = np.where(sym == "P")[0], np.where(sym == "S")[0]
    if len(iP) == 0:
        return None
    ok = tot = 0
    for t in range(len(pos)):
        inv = np.linalg.inv(cells[t])
        d = (pos[t][iS][None, :, :] - pos[t][iP][:, None, :]) @ inv
        d -= np.round(d)
        r = np.linalg.norm(d @ cells[t], axis=-1)
        ok += int(((r <= bond).sum(1) == 4).sum())
        tot += len(iP)
    return ok / tot


def cage_sites(sym0, pos0, cell0):
    """이상 음이온 틀 (tools/ionic/tetra_site_occupancy.build_frame) 의 '4d' 자리 (= 둘레 P 4 개 · Morgan 4c · Li 케이지 중심)
    의 분율 좌표. comp1 2×2×2 실측: Li 모두 자기 4d 에서 2.32–2.52 Å · 둘째 4d ≥ 5.09 Å · 케이지마다 6."""
    sys.path.insert(0, str(REPO / "tools/ionic"))
    import tetra_site_occupancy as tso
    fr = tso.build_frame(np.asarray(sym0), np.asarray(pos0, float), np.asarray(cell0, float))
    by, ideal = fr["labels"]["by_atom"], fr["ideal_anion_frac_by_atom"]
    f = np.array([ideal[k] for k, v in by.items() if v == "4d"], float)
    return f, {"n_cages": len(f), "a_A": fr["a_A"], "frame_tool": "tools/ionic/tetra_site_occupancy.py::build_frame"}


def cage_index(sym, pos, cells, sites):
    """프레임마다 Li 의 케이지 (가장 가까운 4d 이상 자리 · 골격 COM 이동을 뺀 분율 좌표 · 그 프레임 셀의 MIC)."""
    sym = np.asarray(sym)
    li = np.where(sym == "Li")[0]
    _, com = framework_disp(sym, pos, cells)
    out = np.empty((len(pos), len(li)), int)
    for t in range(len(pos)):
        f = pos[t][li] @ np.linalg.inv(cells[t]) - com[t]
        d = sites[None, :, :] - f[:, None, :]
        d -= np.round(d)
        r = np.linalg.norm(d @ cells[t], axis=-1)
        out[t] = r.argmin(1)
    return out


def hop_stats(cage, frame_ps, sustain_ps=HOP["sustain_ps"]):
    """지속 케이지 사이 홉 (개정 2 Q4): 처음 케이지를 떠나 다른 케이지에 연속 ≥ 2 ps 머문 Li 수 · f_hop = 그 수 / n_Li.
    케이지 안 48h ↔ 48h 이동은 케이지가 안 바뀌어 세지 않는다 (개정 1 Q5). 이벤트 = 지속 체류 구간 사이의 케이지 바뀜."""
    nmin = int(math.ceil(sustain_ps / frame_ps - 1e-9))
    T, n = cage.shape
    hopped, events, unconfirmed = 0, 0, 0
    for i in range(n):
        c = cage[:, i]
        segs, s = [], 0
        for t in range(1, T + 1):
            if t == T or c[t] != c[s]:
                segs.append((int(c[s]), t - s, t == T))
                s = t
        sust = [g for g in segs if g[1] >= nmin]
        if any(g[0] != c[0] for g in sust):
            hopped += 1
        events += sum(1 for a, b in zip(sust, sust[1:]) if a[0] != b[0])
        if segs and segs[-1][2] and segs[-1][1] < nmin and segs[-1][0] != c[0]:
            unconfirmed += 1
    return {"n_li": int(n), "n_hopped_li": int(hopped), "f_hop": hopped / n if n else None, "n_events": int(events),
            "n_unconfirmed_at_end": int(unconfirmed), "min_frames": nmin, "frame_ps": frame_ps}


def hop_flag(T, hs):
    """333 K ≤ 5 % · 353 K ≤ 10 % — 넘으면 'configuration changed' (빼지 않는다 · 개정 2 Q4). 정수 비교 (192 의 ≤ 9 · ≤ 19)."""
    lim = HOP["flag_frac"].get(round(float(T), 2))
    if lim is None or hs is None:
        return None
    over = hs["n_hopped_li"] * 100 > round(lim * 100) * hs["n_li"]
    return "configuration changed" if over else None


# ═══════════════════════════════════════════ ④ 런 하나 — 설정 대조 · G2 ═══════════════════════════════════════
SETTINGS_KEYS = ("ensemble", "T_K", "P_ext_GPa", "dt_fs", "tdamp_fs", "pdamp_fs", "tchain", "pchain", "eq_ps", "prod_ps",
                 "thermo_fs", "frame_ps", "supercell", "inference_mode", "calc", "friction", "volume_A3")


def settings_problems(rec, spec, ref_fp=None):
    """카드 · 계획과 다른 런은 뺀다 (G0 ⑥): 모드 · dt · 바로스탯 매개변수 · 판 · 열욕 · 길이 · 속도 시드 규칙 · 지문."""
    q = []
    rs = rec.get("spec", {})
    for k in SETTINGS_KEYS:
        a, b = rs.get(k), spec.get(k)
        if k == "friction" and spec.get("ensemble") != "langevin_nvt":
            continue
        if k == "volume_A3" and b is None:
            continue
        if isinstance(b, float) or isinstance(a, float):
            if not (_fin(a) and _fin(b) and abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(b)))):
                q.append(f"{k}: 런 {a!r} ≠ 계획 {b!r}")
        elif a != b:
            q.append(f"{k}: 런 {a!r} ≠ 계획 {b!r}")
    dyn = rec.get("dynamics", {}).get("class")
    if dyn in BERENDSEN_CLASSES:
        q.append(f"동역학 {dyn} — Berendsen 은 K1 어디에도 쓰지 않는다 (§3 ①)")
    elif dyn != ENSEMBLE_CLASS.get(spec.get("ensemble")):
        q.append(f"동역학 클래스 {dyn!r} ≠ 앙상블 {spec.get('ensemble')!r} 의 {ENSEMBLE_CLASS.get(spec.get('ensemble'))!r}")
    att = int(rec.get("attempt", 1))
    if rec.get("velocity_seed") != velocity_seed(spec["run_id"], att):
        q.append("속도 시드가 결정 규칙 (run_id · attempt) 과 다르다")
    if ref_fp is not None:
        bad = compare_fingerprint(ref_fp, rec.get("fingerprint", {}))
        if bad:
            q.append("환경 지문이 첫 잡과 다르다 — " + " · ".join(bad))
    if rec.get("plan_sealed_sha256") != spec.get("plan_sealed_sha256"):
        q.append("런이 다른 봉인 계획으로 돌았다")
    return q


def pressure_column_problem(th, n_atoms):
    """P_total 열이 정말 운동 항을 포함하는가 — P_total − P_pot = 2E_kin/(3V) (줄마다 · 상대 1e-3). 아니면 문제 문장."""
    pk = 2.0 * th["E_kin_eV"] / (3.0 * th["V_A3"]) * EV_A3_TO_GPA
    d = th["P_total_GPa"] - th["P_pot_GPa"]
    bad = np.abs(d - pk) > 1e-3 * np.maximum(np.abs(pk), 1e-6) + 1e-6
    if np.any(bad):
        return (f"P_total − P_pot 이 운동 항 2E_kin/(3V) 와 {int(bad.sum())}/{len(bad)} 줄에서 다르다 — "
                "압력 열이 운동 항을 빼먹었거나 바뀌었다 (§3 ⑩) · 판정은 총압으로만")
    return None


def _halves(x):
    h = len(x) // 2
    return x[:h], x[h:]


def stationarity(x):
    """앞 · 뒤 반 평균 차 ≤ 3 SE_comb (각 반의 블록 SE · 제곱합)."""
    a, b = _halves(np.asarray(x, float))
    ba, bb = block_se(a), block_se(b)
    if ba is None or bb is None:
        return {"pass": False, "why": "반쪽이 블록 평균에 너무 짧다"}
    se = math.hypot(ba["se"], bb["se"])
    d = bb["mean"] - ba["mean"]
    ok = abs(d) <= G2["stat_nse"] * se if se > 0 else abs(d) == 0
    return {"pass": bool(ok), "diff": d, "se_comb": se, "nse": (abs(d) / se if se > 0 else None)}


def g2_run(th, frames, spec, symbols_order=None):
    """G2 (런 유효) — 운동 온도 ±1 % · 원소별 ±3 % (생산 구간 시간 평균 · 개정 2) · 정상성 · 압력 · 골격 · NaN · 셀 폭주."""
    m = prod_rows(th)
    out = {"criteria": {}}
    C = out["criteria"]
    T = float(spec["T_K"])
    fin = all(np.all(np.isfinite(th[k][m])) for k in ("V_A3", "P_total_GPa", "T_K"))
    C["finite"] = {"pass": bool(fin)}
    Tm = float(np.mean(th["T_K"][m]))
    C["T_kin"] = {"pass": abs(Tm / T - 1) <= G2["T_kin_rel"], "mean_K": Tm}
    el = {}
    for c in th:
        if c.startswith("T_") and c != "T_K":
            v = float(np.mean(th[c][m]))
            el[c[2:]] = {"mean_K": v, "pass": abs(v / T - 1) <= G2["T_elem_rel"]}
    C["T_elements"] = {"pass": bool(el) and all(v["pass"] for v in el.values()), "by_element": el}
    npt = spec["ensemble"].startswith("npt")
    if npt:
        C["stationarity"] = stationarity(np.log(th["V_A3"][m]))
        C["stationarity"]["series"] = "ln V"
        bp = block_se(th["P_total_GPa"][m])
        dP = bp["mean"] - float(spec["P_ext_GPa"]) if bp else float("nan")
        lim = max(G2["P_nse"] * bp["se"], G2["P_floor_GPa"]) if bp else float("nan")
        C["pressure"] = {"pass": bool(bp is not None and abs(dP) <= lim), "mean_minus_Pext_GPa": dP, "limit_GPa": lim}
    else:
        C["stationarity"] = stationarity(th["P_total_GPa"][m])
        C["stationarity"]["series"] = "P_total (NVT · Q15)"
    V = th["V_A3"][m]
    blow = bool(np.any(np.abs(V / V[0] - 1) > G2["blowup_rel"])) if len(V) else True
    C["cell_blowup"] = {"pass": not blow}
    if frames is not None:
        sym, pos, cells, steps = frames
        disp, _ = framework_disp(sym, pos, cells)
        an = np.isin(sym, ANIONS)
        msd = (disp[:, an] ** 2).sum(-1).mean(-1)
        ps4 = ps4_fraction(sym, pos, cells)
        C["framework"] = {"pass": bool(float(msd.max()) < G2["anion_msd_A2"] and ps4 == 1.0),
                          "anion_msd_max_A2": float(msd.max()), "ps4_fraction": ps4}
    else:
        C["framework"] = {"pass": False, "why": "프레임이 없다"}
    out["pass"] = all(v.get("pass") for v in C.values())
    return out


def summarize_run(run_dir, spec, ref_fp=None, with_hops=True, cage_cache=None):
    """런 하나 — 설정 대조 · 압력 열 · G2 · 유도값 (⟨V⟩ · SE · τ_V · B_T,fluct · ⟨P⟩ · ⟨σ_dev⟩ · 셀 모양) · 홉."""
    run_dir = Path(run_dir)
    rec = json.loads((run_dir / "run.json").read_text())
    th = read_thermo(run_dir / "thermo.csv")
    fr = read_frames(run_dir / "traj.xyz")
    sym, pos, cells, steps = fr
    eq_steps = int(round(float(spec["eq_ps"]) * 1000.0 / float(spec["dt_fs"])))
    keep = steps >= eq_steps
    frames = (sym, pos[keep], cells[keep], steps[keep])
    m = prod_rows(th)
    dt_th = float(spec["thermo_fs"]) / 1000.0
    out = {"run_id": spec["run_id"], "attempt": int(rec.get("attempt", 1)), "group": spec["group"], "T_K": spec["T_K"],
           "config_id": spec.get("config_id"), "config_sha256": rec.get("config", {}).get("sha256"),
           "n_atoms": len(sym), "excluded": [], "status": rec.get("status")}
    out["excluded"] += settings_problems(rec, spec, ref_fp)
    pp = pressure_column_problem(th, len(sym))
    if pp:
        out["excluded"].append(pp)
    if rec.get("status") != "done":
        out["excluded"].append(f"런 상태 {rec.get('status')!r} (done 이 아니다)")
    nprod = int(m.sum())
    want = int(round(float(spec["prod_ps"]) * 1000.0 / float(spec["thermo_fs"])))
    if nprod != want:
        out["excluded"].append(f"생산 thermo 줄 {nprod} ≠ 계획 {want}")
    out["G2"] = g2_run(th, frames, spec)
    bV = block_se(th["V_A3"][m])
    out["V_mean_A3"] = bV["mean"] if bV else None
    out["se_lnV"] = bV["se"] / bV["mean"] if bV else None
    out["se_warn"] = bV["warn"] if bV else "블록 평균 불가"
    out["tau_V_ps"] = tau_from_block(bV, dt_th)
    out["sigma_V_rel"] = math.sqrt(bV["var"]) / bV["mean"] if bV else None
    if bV and bV["var"] > 0:
        out["B_T_fluct_GPa"] = KB_EV * float(spec["T_K"]) * bV["mean"] / bV["var"] * EV_A3_TO_GPA
    bp = block_se(th["P_total_GPa"][m])
    out["P_total_mean_GPa"], out["P_total_se_GPa"] = (bp["mean"], bp["se"]) if bp else (None, None)
    bq = block_se(th["P_pot_GPa"][m])
    out["P_pot_mean_GPa"] = bq["mean"] if bq else None
    dev = [c for c in ("sdev_xx", "sdev_yy", "sdev_zz", "sdev_yz", "sdev_xz", "sdev_xy") if c in th]
    if dev:
        out["sigma_dev_mean_GPa"] = {c: float(np.mean(th[c][m])) for c in dev}
    if "a_A" in th:
        cellpar = {k: (float(np.mean(th[k][m])), (block_se(th[k][m]) or {}).get("se")) for k in
                   ("a_A", "b_A", "c_A", "alpha_deg", "beta_deg", "gamma_deg") if k in th}
        out["cellpar_mean_se"] = cellpar
    if "E_cons_eV" in th and np.all(np.isfinite(th["E_cons_eV"][m])):
        t = th["t_ps"][m]
        out["E_cons_drift_eV_per_ps_atom"] = float(np.polyfit(t, th["E_cons_eV"][m], 1)[0]) / len(sym)
    if with_hops and "Li" in set(sym.tolist()):
        key = rec.get("config", {}).get("sha256")
        try:
            if cage_cache is not None and key in cage_cache:
                sites = cage_cache[key]
            else:
                s0 = read_frames(run_dir / "start.xyz")
                sites, _ = cage_sites(s0[0], s0[1][0], s0[2][0])
                if cage_cache is not None:
                    cage_cache[key] = sites
            ci = cage_index(*frames[:3], sites)
            hs = hop_stats(ci, float(spec["frame_ps"]))
            out["hops"] = hs
            out["hop_flag"] = hop_flag(spec["T_K"], hs)
        except Exception as e:                           # 이상 틀을 못 세우면 홉을 '0' 으로 두지 않는다 — 못 셌다고 적는다
            out["hops"], out["hop_flag"] = None, None
            out["hops_why"] = f"{type(e).__name__}: {e}"
            if round(float(spec["T_K"]), 2) in HOP["flag_frac"]:
                out["excluded"].append(f"333 · 353 K 홉 표지 규칙을 못 본다 (케이지 틀 실패: {out['hops_why'][:80]})")
    out["usable"] = not out["excluded"] and out["G2"]["pass"]
    return out


# ═══════════════════════════════════════════ ⑤ 파일럿 · 길이 규칙 ═══════════════════════════════════════════════
def t_prod_rule(tau_V_ps, sigma_V_rel, n_c=len(CONFIGS)):
    """§3b 길이 규칙 — t_prod = 100 ps 단위 올림 [1.5 × 2τ_V (σ_V/V)² / (n_c σ_target² · 4000 K²)] · 200–600 ps."""
    raw = 1.5 * 2.0 * tau_V_ps * sigma_V_rel ** 2 / (n_c * SIGMA_TARGET ** 2 * 4000.0)
    t = math.ceil(raw / TPROD_STEP - 1e-12) * TPROD_STEP
    return float(min(TPROD_MAX, max(TPROD_MIN, t))), float(raw)


@functools.lru_cache(maxsize=None)
def _t_quantile(q, nu):
    """Student-t 분위 t_{q, ν} (scipy) — 판정마다 같은 (q, ν) 를 다시 셈하지 않게 담아 둔다."""
    from scipy.stats import t as _tdist
    return float(_tdist.ppf(float(q), int(nu)))


def transient_check(lnV, dt_ps, window_ps=None, block_ps=None):
    """개정 4 FD Q1 · Q2 (개정 3 Q23 을 덮는다) — 버림 D 뒤 ln V 의 첫 창 (W = 30 ps) 평균 대 끝 창 (W) 평균.
    잣대 SE 는 첫 창 뒤 기준 구간 [D + W, 끝] 을 폭 B = 10 ps 고정 블록으로 나눈 블록 평균에서 잰다 — 끝에 맞춰 K = ⌊구간/B⌋
    블록 (앞 나머지는 버림) · SE_ref = sd(블록 평균, ddof 1)/√K · SE_W = SE_ref·√(K·B/W). 지남 ⇔ |평균(끝 창) − 평균(첫 창)|
    ≤ t_{0.975, K−1}·√2·SE_W (양측 95 %) · 창 둘이 안 남거나 K < 4 → '창이 모자라다' (지나지 않음).
    첫 창의 SE 는 판정에 안 쓴다 (과도가 남은 창은 제 SE 를 키운다 · 개정 3 Q23 취지 그대로) · B 는 τ̂_V 로 바꾸지 않는다.
    window_ps · block_ps 를 주지 않으면 부를 때의 TRANSIENT_WINDOW_PS · TRANSIENT_BLOCK_PS (카드 값) 를 쓴다."""
    W = TRANSIENT_WINDOW_PS if window_ps is None else float(window_ps)
    B = TRANSIENT_BLOCK_PS if block_ps is None else float(block_ps)
    x = np.asarray(lnV, float)
    nW, nB = int(round(W / dt_ps)), int(round(B / dt_ps))
    out = {"pass": False, "window_ps": W, "block_ps": B, "n_points": int(len(x)), "K": 0,
           "rule": "|Δ| ≤ t_{0.975, K−1} · √2 · SE_W (개정 4 FD Q1 · SE_W = 기준 구간 10 ps 고정 블록 · nse = |Δ| / SE_W)"}
    if not np.all(np.isfinite(x)):
        return dict(out, why="유한하지 않은 값 (기록이 깨졌다)")
    K = (len(x) - nW) // nB if len(x) >= 2 * nW else 0
    out["K"] = int(K)
    if K < TRANSIENT_K_MIN:
        return dict(out, why=TRANSIENT_SHORT)
    a, ref = x[:nW], x[nW:]
    bm = ref[len(ref) - K * nB:].reshape(K, nB).mean(axis=1)      # 끝에 맞춘 고정 블록 (앞 나머지 버림)
    se_ref = float(bm.std(ddof=1)) / math.sqrt(K)                  # SE_ref = sd(블록 평균, ddof 1)/√K
    nu = K - 1
    se_w = se_ref * math.sqrt(K * nB / nW)                          # SE_W = SE_ref·√(K·B/W) — 창 W 하나의 평균 SE
    tq = _t_quantile(TRANSIENT_T_QUANTILE, nu)
    se_d = math.sqrt(2.0) * se_w                                    # 두 창 평균 차의 SE (첫 창의 SE 는 안 쓴다)
    d = float(x[-nW:].mean() - a.mean())                            # 끝 창 − 첫 창
    thr = tq * se_d
    out.update({"pass": bool(abs(d) <= thr), "nu": int(nu), "t_q": tq, "d_lnV": d, "se_ref": se_ref, "se_W": se_w,
                "se_diff": se_d, "threshold": thr, "nse": abs(d) / se_w if se_w > 0 else None,
                "n_dropped_leading": int(len(ref) - K * nB)})
    return out


def transient_rule(t_ps, lnV, dt_ps, eq_ps=EQ_PS):
    """개정 3 Q14 + 개정 4 FD Q1 · Q4 — 버림 eq_ps 뒤 과도 판정 (transient_check) → 떨어지면 버림을 **한 번만** 두 배 (모든 런) 하고
    같은 판정을 한 번 더 (같은 파일럿 궤적 · 평형 구간도 thermo 에 있다 · 새 MD 없음 · FD Q4) → 그래도 떨어지면 **α(T) 캠페인 전체
    멈춤** (개정 3 Q14 읽기 — 파일럿 뒤의 어떤 잡도 시작하지 않는다 · 다음은 새 사용자 결정) · 더 늘리지 않는다.
    반환 verdict = pass · pass_after_doubling · campaign_stop · discard_ps (모든 런의 버림 · 멈춤이면 마지막에 본 값) ·
    checks (최대 TRANSIENT_MAX_CHECKS)."""
    t_ps, lnV = np.asarray(t_ps, float), np.asarray(lnV, float)
    discards = [float(eq_ps), float(eq_ps) * TRANSIENT_FACTOR][:TRANSIENT_MAX_CHECKS]
    checks = []
    for dsc in discards:
        c = transient_check(lnV[t_ps > dsc + 1e-9], dt_ps)
        checks.append(dict(c, discard_ps=dsc))
        if c["pass"]:
            break
    last = checks[-1]
    if last["pass"]:
        verdict = "pass" if len(checks) == 1 else "pass_after_doubling"
    else:
        verdict = "campaign_stop"
    out = {"verdict": verdict, "pass": verdict != "campaign_stop", "discard_ps": last["discard_ps"], "checks": checks,
           "once_only": True, "rule": "개정 3 Q14 · 개정 4 FD Q1 (첫 창 대 끝 창 W 30 ps · 기준 구간 10 ps 고정 블록 · Student-t · "
                                     "버림 두 배 한 번 · 판정 두 번까지 · 같은 궤적 · 두 번 다 떨어지면 캠페인 멈춤)"}
    if verdict == "campaign_stop":
        out.update(label=CAMPAIGN_STOP_LABEL, next=CAMPAIGN_STOP_NEXT)
    return out


def transient_tau_flag(tau_V_ps):
    """개정 4 FD Q1 — 파일럿 τ̂_V > B/4 (= 2.5 ps · B < 4 τ̂_V) 면 기록 한 줄 (dict) · 아니면 None. 그때 판정은 거짓 멈춤 쪽 (보수) 으로
    기울 뿐이다 — B 를 바꾸지 않는다 (결과 뒤 손잡이 없음 · 판정은 이 기록을 읽지 않는다)."""
    if _fin(tau_V_ps) and float(tau_V_ps) > TRANSIENT_TAU_FLAG_PS:
        return {"flag": f"pilot τ̂_V {float(tau_V_ps):.2f} ps > {TRANSIENT_TAU_FLAG_PS:g} ps (B = {TRANSIENT_BLOCK_PS:g} ps < 4 τ̂_V) — 기록만 · "
                        "판정은 거짓 멈춤 쪽 (보수) 으로 기울 뿐 · B 를 바꾸지 않는다 (개정 4 FD Q1)",
                "tau_V_ps": float(tau_V_ps), "threshold_ps": TRANSIENT_TAU_FLAG_PS, "block_ps": TRANSIENT_BLOCK_PS}
    return None


# ── 개정 4 합성 문 (FD_합성_문 · 봉인 전 · selftest) ─────────────────────────────────────────────────────────────
def _ar1(n, phi, sd, rng):
    """AR(1) 합성 잡음 (정상 분산 sd² · x₀ = e₀) — 합성 문 · selftest 가 쓴다 (실데이터 아님)."""
    from scipy.signal import lfilter
    e = rng.normal(0.0, sd * math.sqrt(1 - phi * phi), n)
    return lfilter([1.0], [1.0, -phi], e)


def ar1_phi(tau_ps, dt_ps):
    """적분 자기상관 시간 τ (tau_from_block 과 같은 정의 τ = g·Δt/2) 의 AR(1) 계수 φ = (2τ/Δt − 1)/(2τ/Δt + 1)."""
    r = 2.0 * float(tau_ps) / float(dt_ps)
    return (r - 1.0) / (r + 1.0)


def pilot_layout(dt_ps=None, prod_ps=None):
    """드라이버 thermo 꼴 시각 — 0 스텝 줄부터 Δt 마다 끝 스텝까지 (20 + 120 ps · 10 fs → 14,001 줄)."""
    dt = THERMO_FS / 1000.0 if dt_ps is None else float(dt_ps)
    prod = PILOT_PROD_PS if prod_ps is None else float(prod_ps)
    return np.arange(int(round((EQ_PS + prod) / dt)) + 1) * dt


def synthetic_seed():
    """합성 문 잡음 시드 = 개정 4 결정 id 의 sha256 앞 8 자리 (사람이 고르지 않는다 · Q19 와 같은 꼴) · 경사는 시드 0–29."""
    return int(hashlib.sha256(AMEND4_DECISION_ID.encode()).hexdigest()[:8], 16)


_SYNTH_MEMO = {}


def synthetic_gate(n_trials=None, tau_ps=None):
    """개정 4 합성 문 — 합성 AR(1) (Δt 10 fs · σ 0.1 %) 위에서 이 도구의 transient_rule (버림 20 → 40 · 같은 궤적) 을 그대로 돌린다.
      ① 과도 없는 파일럿 (EQ_PS + PILOT_PROD_PS · 드라이버 thermo 꼴) n_trials 번 · τ_V (φ = ar1_phi) → 캠페인 멈춤 비율 ≤ 3 %
      ② 30 ps 까지 남는 1.5 % 경사 과도 (φ 0.9 ≈ τ_V 0.1 ps · 시드 0–29 · selftest 의 경사 그대로) → 첫 판정 통과 ≤ 3/30
    반환 dict — pass (둘 다) · 셈 · 시드 · runtime_s. seal_plan 이 pass False 면 봉인을 거부한다. 같은 프로세스에서는 ① 의 셈을
    규칙 상수 (W · B · K 최소 · t 분위 · 버림 · 파일럿 길이 · 잡음) 를 열쇠로 담아 둔다 (memo) — 문턱 비교는 부를 때마다 다시 한다.
    못 하는 것: 실제 UMA 파일럿의 거짓 멈춤 비율이 아니다 (AR(1) 하나 · τ_V 하나) · 작은 과도를 보는 힘은 실제 잡음에 달렸다."""
    G = SYNTH_GATE
    n = int(G["n_trials"] if n_trials is None else n_trials)
    tau = float(G["tau_V_ps"] if tau_ps is None else tau_ps)
    dt = float(G["dt_ps"])
    L = pilot_layout(dt)
    seed = synthetic_seed()
    phi = ar1_phi(tau, dt)
    verdicts = ("pass", "pass_after_doubling", "campaign_stop")
    key = (n, tau, seed, len(L), dt, EQ_PS, TRANSIENT_WINDOW_PS, TRANSIENT_BLOCK_PS, TRANSIENT_K_MIN, TRANSIENT_T_QUANTILE,
           TRANSIENT_FACTOR, TRANSIENT_MAX_CHECKS, float(G["sigma_rel"]))
    memo = key in _SYNTH_MEMO
    if not memo:
        t0 = time.perf_counter()
        rng = np.random.default_rng(seed)
        cnt = dict.fromkeys(verdicts, 0)
        for _ in range(n):
            cnt[transient_rule(L, _ar1(len(L), phi, G["sigma_rel"], rng), dt)["verdict"]] += 1
        _SYNTH_MEMO[key] = (cnt, time.perf_counter() - t0)
    cnt, t_noise = _SYNTH_MEMO[key]
    t1 = time.perf_counter()
    ramp = dict.fromkeys(verdicts, 0)
    for sd in range(int(G["ramp_seeds"])):
        x = (math.log(8133.0) + _ar1(len(L), G["ramp_phi"], G["sigma_rel"], np.random.default_rng(sd))
             + G["ramp_rel"] * np.clip(G["ramp_until_ps"] - L, 0.0, None) / G["ramp_until_ps"])
        ramp[transient_rule(L, x, dt)["verdict"]] += 1
    t_ramp = time.perf_counter() - t1
    stop_frac = cnt["campaign_stop"] / n
    ok_noise = stop_frac <= G["stop_max_frac"] + 1e-12
    ok_ramp = ramp["pass"] <= G["ramp_first_pass_max"]
    return {"pass": bool(ok_noise and ok_ramp),
            "rule": "개정 4 FD_합성_문 — ① 과도 없는 파일럿 캠페인 멈춤 ≤ 3 % (τ_V 2 ps) ② 1.5 % 경사 (30 ps 까지) 첫 판정 통과 ≤ 3/30",
            "pilot_ps": float(EQ_PS + PILOT_PROD_PS), "n_lines": int(len(L)),
            "noise": {"pass": bool(ok_noise), "n_trials": n, "tau_V_ps": tau, "phi": phi, "sigma_rel": float(G["sigma_rel"]),
                      "seed": seed, "seed_rule": "sha256(개정 4 결정 id)[:8]", "counts": cnt, "stop_frac": stop_frac,
                      "stop_max_frac": float(G["stop_max_frac"])},
            "ramp": {"pass": bool(ok_ramp), "rel": float(G["ramp_rel"]), "until_ps": float(G["ramp_until_ps"]),
                     "phi": float(G["ramp_phi"]), "seeds": f"0–{int(G['ramp_seeds']) - 1}", "counts": ramp,
                     "first_pass_max": int(G["ramp_first_pass_max"])},
            "runtime_s": float(t_noise + t_ramp), "memo": memo}


def synthetic_gate_line(sg):
    """합성 문 한 줄 (봉인 거부 · selftest · CLI)."""
    nz, rp = sg["noise"], sg["ramp"]
    return (f"τ_V {nz['tau_V_ps']:g} ps 파일럿 {nz['n_trials']:,} 번 캠페인 멈춤 {nz['counts']['campaign_stop']} "
            f"({100 * nz['stop_frac']:.1f} % · 문 ≤ {100 * nz['stop_max_frac']:g} %) · 경사 30 번 첫 통과 {rp['counts']['pass']} · "
            f"둘째 통과 {rp['counts']['pass_after_doubling']} · 멈춤 {rp['counts']['campaign_stop']} (문 첫 통과 ≤ {rp['first_pass_max']})")


def pilot_readout(run_dir, spec, ref_fp=None):
    """파일럿 판독 — τ_V · σ_V/⟨V⟩ · 과도 판정 (Q14 · 개정 4 FD Q1) · t_prod 만 (§3b · 카드 G0 ⑦: ⟨V⟩ 를 찍지 않는다 · 온도 하나라
    기울기 없음). τ_V · σ_V 는 마지막 버림 (20 또는 40 ps) 뒤 구간에서 잰다 (버림이 두 배가 되면 모든 런이 그 버림을 쓴다).
    τ̂_V > 2.5 ps 면 transient_tau_flag 를 같이 적는다 (기록만 · 판정은 이미 끝났다 · B 를 안 바꾼다).
    과도 판정이 campaign_stop 이어도 판독은 낸다 (기록용) — 결정을 쓰는 것은 pilot_apply 다."""
    rec = json.loads((Path(run_dir) / "run.json").read_text())
    th = read_thermo(Path(run_dir) / "thermo.csv")
    dt = float(spec["thermo_fs"]) / 1000.0
    tr = transient_rule(th["t_ps"], np.log(th["V_A3"]), dt, eq_ps=float(spec["eq_ps"]))
    m = th["t_ps"] > tr["discard_ps"] + 1e-9
    V = th["V_A3"][m]
    b = block_se(V)
    if b is None:
        raise StopReadout("파일럿 생산 구간이 블록 평균에 너무 짧다")
    tau = tau_from_block(b, dt)
    srel = math.sqrt(b["var"]) / b["mean"]
    tp, raw = t_prod_rule(tau, srel)
    probs = settings_problems(rec, spec, ref_fp) + ([pressure_column_problem(th, 1)] if pressure_column_problem(th, 1) else [])
    return {"run_id": spec["run_id"], "tau_V_ps": tau, "sigma_V_rel": srel, "se_warn": b["warn"],
            "transient": tr, "transient_tau_flag": transient_tau_flag(tau), "t_prod_ps": tp, "t_prod_raw_ps": raw,
            "settings_problems": probs,
            "rule": "t_prod = ⌈1.5·2τ_V(σ_V/V)²/(n_c σ²·4000 K²)⌉₁₀₀ · 200–600 ps · 모든 (c, T) 같은 값",
            "⛔": "파일럿의 ⟨V⟩ 는 이 판독에 없다 (카드 G0 ⑦ · 본 런 맞춤에 안 쓴다 · §6)"}


def pilot_apply(plan, r, run_dir):
    """`pilot --apply` — 파일럿 판독 (pilot_readout) → 계획 결정. 반환 = 이번에 쓴 결정 키 목록.
    개정 3 Q14 (12-01 저녁 고침): 과도 판정이 두 번 다 떨어지면 t_prod · 버림 결정을 쓰지 않고 campaign_stop 하나만 쓴다
    (그 뒤 resolve_run 이 파일럿 뒤의 모든 잡을 거부한다 · 다음은 새 사용자 결정). 처리량은 측정이라 늘 적는다 ·
    τ̂_V 기록 (개정 4 FD Q1 · 기록만) 도 있으면 늘 적는다 (판독 기록의 flags 로 이어진다)."""
    if r["settings_problems"]:
        raise SystemExit("⛔ 파일럿 설정 문제 — 결정을 쓰지 않는다: " + " · ".join(r["settings_problems"]))
    th, rj = str(Path(run_dir) / "thermo.csv"), str(Path(run_dir) / "run.json")
    keys = []
    thr = json.loads(Path(rj).read_text()).get("throughput_ps_per_h")
    if _fin(thr):
        add_decision(plan, "throughput_ps_per_h_416", float(thr), "§4c 파일럿이 처리량을 갈아끼운다", evidence=rj)
        keys.append("throughput_ps_per_h_416")
    if r.get("transient_tau_flag"):
        add_decision(plan, TAU_FLAG_KEY, r["transient_tau_flag"], "개정 4 FD Q1 — 파일럿 τ̂_V > B/4 · 기록만 (B 를 바꾸지 않는다)",
                     evidence=th)
        keys.append(TAU_FLAG_KEY)
    tr = r["transient"]
    if tr["verdict"] == "campaign_stop":
        add_decision(plan, CAMPAIGN_STOP_KEY, {"label": CAMPAIGN_STOP_LABEL, "next": CAMPAIGN_STOP_NEXT, "run_id": r["run_id"],
                                                "checks": tr["checks"]},
                     "개정 3 Q14 · 개정 4 FD Q1 — 333 K 파일럿 과도 판정이 버림 20 · 40 ps 두 번 다 떨어졌다 → α(T) 캠페인 전체 멈춤",
                     evidence=th)
        return keys + [CAMPAIGN_STOP_KEY]
    add_decision(plan, "t_prod_ps", r["t_prod_ps"], "§3b 길이 규칙", evidence=th)
    add_decision(plan, "discard_ps", tr["discard_ps"], f"개정 3 Q14 · 개정 4 FD Q1 — 과도 판정 {tr['verdict']} (판정 {len(tr['checks'])} 번)",
                 evidence=th)
    return keys + ["t_prod_ps", "discard_ps"]


# ═══════════════════════════════════════════ ⑥ 기울기 · 배치 · 곡률 ════════════════════════════════════════════
def wls_line(x, y, se):
    """가중 최소제곱 직선 (가중 1/SE²) — 기울기의 SE 는 런 안 오차의 전파다 (맞춤 잔차로 키우지 않는다 · §2 불확도)."""
    x, y, se = (np.asarray(v, float) for v in (x, y, se))
    w = 1.0 / se ** 2
    xb = (w * x).sum() / w.sum()
    S = (w * (x - xb) ** 2).sum()
    b = (w * (x - xb) * y).sum() / S
    a = (w * y).sum() / w.sum()
    r = (y - a - b * (x - xb)) / se
    return {"slope": float(b), "se_slope": float(math.sqrt(1.0 / S)), "x_bar": float(xb), "y_bar": float(a),
            "chi2": float((r ** 2).sum()), "n": int(len(x))}


def wls_quad(x, y, se, xc=T_CENTER):
    """가중 2 차 맞춤 y = a + b(x−x̄) + c(x−x̄)² → (a, b, c) · 공분산 · 표준화 잔차."""
    x, y, se = (np.asarray(v, float) for v in (x, y, se))
    X = np.vstack([np.ones_like(x), x - xc, (x - xc) ** 2]).T
    W = np.diag(1.0 / se ** 2)
    cov = np.linalg.inv(X.T @ W @ X)
    p = cov @ X.T @ W @ y
    r = (y - X @ p) / se
    return {"a": float(p[0]), "b": float(p[1]), "c": float(p[2]), "se_c": float(math.sqrt(cov[2, 2])),
            "se_b": float(math.sqrt(cov[1, 1])), "resid_nsig": r.tolist()}


def check_pairing(summaries):
    """짝 설계 (§1b · §6) — 한 배치의 모든 온도가 같은 시작 구조 (sha256) 여야 한다. 깨지면 StopReadout."""
    by = {}
    for s in summaries:
        if s.get("config_id") is None:
            continue
        by.setdefault(s["config_id"], set()).add(s.get("config_sha256"))
    bad = {c: sorted(str(x) for x in v) for c, v in by.items() if len(v) != 1 or None in v}
    if bad:
        raise StopReadout(f"배치 짝이 깨졌다 (한 배치가 온도마다 다른 구조) — 판독하지 않는다 (§6): {bad}")
    return True


def alpha_per_config(points):
    """points = {T: (lnV_mean, se)} (G2 통과 런만) → 창 5 점 중 ≥ 4 일 때 α_c (결측 규칙)."""
    Ts = [T for T in T_WINDOW if T in points]
    if len(Ts) < MIN_WINDOW_PASS:
        return None
    return wls_line(Ts, [points[T][0] for T in Ts], [points[T][1] for T in Ts])


def aggregate(alpha_c):
    """α̅_V = 배치 평균 · σ_within = √ΣSE²/n_c · σ_between = sd/√n_c · 머리값 σ = max (§2 불확도) · 범위 · 배치별 표 (개정 1 Q4)."""
    cs = sorted(alpha_c)
    a = np.array([alpha_c[c]["slope"] for c in cs])
    s = np.array([alpha_c[c]["se_slope"] for c in cs])
    n = len(a)
    sw = float(math.sqrt((s ** 2).sum()) / n)
    sb = float(np.std(a, ddof=1) / math.sqrt(n)) if n > 1 else float("nan")
    return {"alpha_bar": float(a.mean()), "sigma_within": sw, "sigma_between": sb,
            "sigma_head": float(max(sw, sb)) if _fin(sb) else sw, "range": [float(a.min()), float(a.max())],
            "n_c": n, "table": [{"config": c, "alpha": float(x), "sigma": float(y)} for c, x, y in zip(cs, a, s)]}


def g5_check(alpha_c, n_added=0):
    """G5 — χ² = Σ (α_c − α̅_w)²/SE² (자유도 n_c − 1) · p ≥ 0.01 일치 · 아니면 c4 · c5 → 그래도 '배치 의존' + 머리값 σ = σ_between."""
    from scipy.stats import chi2
    a = np.array([v["slope"] for v in alpha_c.values()])
    s = np.array([v["se_slope"] for v in alpha_c.values()])
    w = 1.0 / s ** 2
    aw = (w * a).sum() / w.sum()
    x2 = float((w * (a - aw) ** 2).sum())
    p = float(chi2.sf(x2, len(a) - 1))
    if p >= G5_PMIN:
        act = "consistent"
    elif n_added == 0 and len(a) < len(CONFIGS) + len(CONFIGS_EXTRA):
        act = "add c4 c5 (모든 온도)"
    else:
        act = f"configuration dependent (p = {p:.3g}) — 머리값 σ = σ_between"
    return {"chi2": x2, "dof": len(a) - 1, "p": p, "action": act}


def extension_decision(sigma_within, t_prod, n_added=0):
    """§3b 연장 규칙 — σ_within > 목표면 ① 모든 (c, T) 연장 (최대 600 · 길이 Q13) → ② c4 · c5 → ③ '해상도 부족'."""
    if sigma_within <= SIGMA_TARGET:
        return {"action": "none"}
    if t_prod < TPROD_MAX:
        new = math.ceil(t_prod * (sigma_within / SIGMA_TARGET) ** 2 / TPROD_STEP - 1e-12) * TPROD_STEP
        return {"action": "extend", "extend_to_ps": float(min(TPROD_MAX, max(new, t_prod + TPROD_STEP))),
                "choice": "Q13 scale_to_target (권고 · 미정)"}
    if n_added == 0:
        return {"action": "add c4 c5"}
    return {"action": "resolution insufficient", "label": f"해상도 부족 — σ = {sigma_within:.3g} K⁻¹ 로 기록 · 판정 문장 없음"}


def curvature_rule(points_by_c):
    """7 점 2 차 맞춤 (배치마다) — c̄ · σ_c = max(SE 전파, 배치 흩어짐) (개정 2 Q2) · |c̄| ≥ 2σ_c 일 때만 양 끝 α = b̄ + 2c̄(T − T̄)
    (개정 1 Q1) · 불연속 의심 (§3 ⑥: 잔차 > 4σ 가 있는 배치 ≥ 2 · Q9)."""
    fits = {}
    for c, pts in points_by_c.items():
        Ts = [T for T in T_ALL if T in pts]
        if len(Ts) < len(T_ALL):
            return {"evaluated": False, "why": f"{c}: 7 점이 다 없다 ({len(Ts)})"}
        fits[c] = wls_quad(Ts, [pts[T][0] for T in Ts], [pts[T][1] for T in Ts])
    cs = np.array([f["c"] for f in fits.values()])
    bs = np.array([f["b"] for f in fits.values()])
    se = np.array([f["se_c"] for f in fits.values()])
    n = len(cs)
    s_prop = math.sqrt((se ** 2).sum()) / n
    s_betw = float(np.std(cs, ddof=1) / math.sqrt(n)) if n > 1 else 0.0
    sc = max(s_prop, s_betw)
    cbar, bbar = float(cs.mean()), float(bs.mean())
    out = {"evaluated": True, "c_bar": cbar, "sigma_c": sc, "b_bar": bbar,
           "configs_with_resid_gt4": sorted(c for c, f in fits.items()
                                           if max(abs(r) for r in f["resid_nsig"]) > CURV["resid_nsig"])}
    out["discontinuity_suspected"] = len(out["configs_with_resid_gt4"]) >= CURV["resid_n_configs"]
    if abs(cbar) >= CURV["c_nsig"] * sc:
        out["alpha_ends"] = {_tkey(T): bbar + 2.0 * cbar * (T - T_CENTER) for T in (253.15, 333.15)}
    else:
        out["alpha_ends"] = None
        out["sentence"] = "창 안 α 의 온도 변화는 이 해상도로 판정 안 함"
    return out


# ═══════════════════════════════════════════ ⑦ 게이트 G1 · G-mode · G3 · G6 · G7 · C4 · C5 ═══════════════════════
def eos_scales_from_ledger():
    """eos.json comp1_v3 data_source 의 'v{096,…}' → 부피 비 8 개 (G1 '같은 부피 8 점'). 꼴이 다르면 멈춘다."""
    d = json.loads((REPO / EOS_LEDGER_REL).read_text())
    e = [r for r in d["results"] if r.get("id") == "comp1_v3"]
    if len(e) != 1:
        raise StopReadout("eos.json 에 comp1_v3 가 하나가 아니다")
    return parse_eos_scales(e[0]["data_source"]), e[0]


def parse_eos_scales(src):
    m = re.search(r"v\{([0-9,]+)\}", src)
    if not m:
        raise StopReadout(f"data_source 에서 부피 목록을 못 읽었다: {src!r}")
    sc = [int(x) / 100.0 for x in m.group(1).split(",")]
    if len(sc) != 8 or sorted(sc) != sc:
        raise StopReadout(f"부피 목록이 8 개 오름차순이 아니다: {sc}")
    return sc


def g1_check(points, dft=None):
    """G1 — UMA EOS (셀 고정 이온 이완 8 점) 를 같은 맞춤기 (tools/modelc_v3/fit_bm_eos.fit_bm3) 로 → DFT comp1_v3 와
    |V₀ 비 − 1| ≤ 1 % · |B₀ 비 − 1| ≤ 20 % · |ΔB′| ≤ 1.5. 이완 미수렴 점이 있으면 판정 불가 (값을 안 낸다)."""
    sys.path.insert(0, str(REPO / "tools/modelc_v3"))
    import fit_bm_eos
    if dft is None:
        _, dft = eos_scales_from_ledger()
    bad = [p for p in points if not p.get("converged")]
    if bad:
        return {"pass": None, "why": f"이완 미수렴 {len(bad)} 점 — G1 판정 불가 (MD 를 던지지 않는다)"}
    V = np.array([p["V_A3"] for p in points])
    E = np.array([p["E_eV"] for p in points])
    fit = fit_bm_eos.fit_bm3(V, E)
    r = {"V0": fit["V0_A3"] / dft["V0_A3"] - 1, "B0": fit["B0_GPa"] / dft["B0_GPa"] - 1, "B0p": fit["B0_prime"] - dft["B0_prime"]}
    ok = abs(r["V0"]) <= G1["V0_rel"] and abs(r["B0"]) <= G1["B0_rel"] and abs(r["B0p"]) <= G1["B0p_abs"]
    return {"pass": bool(ok), "uma_fit": fit, "dft": {k: dft[k] for k in ("V0_A3", "B0_GPa", "B0_prime")},
            "rel_or_abs_diff": r, "thresholds": G1, "B_ratio_uma_over_dft": fit["B0_GPa"] / dft["B0_GPa"]}


def gmode_decide(rows):
    """G-mode — 같은 좌표의 turbo − default 퍼텐셜 압력 차만 받는다 (P · V 는 받지 않는다). 묶음 = 부피 고정 NVT 세 온도
    (253.15 · 293.15 · 333.15 K · 개정 4 FD Q5) + 파일럿 (333.15 K · 개정 3 Q12) — 묶음마다 프레임 10 개여야 한다.
    판정식 그대로: 두 끝 (253.15 대 333.15 K NVT) 평균 차 ≤ 0.002 GPa 이고 모든 프레임 (네 묶음) |ΔP| ≤ 0.01 GPa 면 turbo ·
    아니면 default."""
    g = {}
    for r in rows:
        if set(r) - {"group", "frame", "dP_mode_GPa"}:
            raise StopReadout("G-mode 입력에 ΔP_mode 밖의 열이 있다 (P · V 를 판독기에 넣지 않는다)")
        g.setdefault(r["group"], []).append(float(r["dP_mode_GPa"]))
    need = tuple(GMODE_SOURCES)
    miss = [k for k in need if len(g.get(k, [])) != GMODE["n_frames_each"]]
    if miss:
        return {"mode": None, "why": f"그룹 {miss} 의 프레임이 {GMODE['n_frames_each']} 개가 아니다"}
    lo, hi = GMODE_ENDS
    d_end = abs(np.mean(g[hi]) - np.mean(g[lo]))
    mx = max(abs(x) for v in g.values() for x in v)
    ok = d_end <= GMODE["end_diff_GPa"] and mx <= GMODE["max_abs_GPa"]
    return {"mode": "turbo" if ok else "default", "end_mean_diff_GPa": float(d_end), "max_abs_GPa": float(mx),
            "groups": sorted(g), "ends": list(GMODE_ENDS),
            "thresholds": {k: GMODE[k] for k in ("end_diff_GPa", "max_abs_GPa")}}


def g3_check(B_fluct, V_plus, se_plus, V_minus, se_minus, dP=0.4):
    """G3 — B_T,resp = −⟨V⟩ ΔP/Δ⟨V⟩ (C1 ±0.2 GPa) · |B_fluct/B_resp − 1| ≤ 0.20. 못 지나면 오차는 블록 평균만 · 머리값은 G6 필수."""
    dV = V_plus - V_minus
    Vm = 0.5 * (V_plus + V_minus)
    B = -Vm * dP / dV
    sB = abs(B) * math.hypot(se_plus, se_minus) / abs(dV)
    rel = B_fluct / B - 1.0
    return {"pass": bool(abs(rel) <= G3_REL), "B_resp_GPa": float(B), "B_resp_se_GPa": float(sB),
            "B_fluct_GPa": float(B_fluct), "rel": float(rel),
            "if_fail": "MTK 요동을 믿지 않는다 → 오차는 블록 평균만 · 머리값은 G6 이 지나야만"}


def g6_check(alpha_npt, se_npt, P253, se253, P333, se333, Pp, sep, Pm, sem, V):
    """G6 — α_NVT = (∂⟨P⟩/∂T)_V / B_T · B_T = −V ∂⟨P⟩/∂V (293 K · V(1 ± 0.01)) · 중심 V = ⟨V⟩_NPT(293 K) (개정 1 Q2).
    |α_NPT(c1) − α_NVT(c1)| ≤ 2σ_comb 아니면 α̅_V 를 내지 않는다."""
    dPdT = (P333 - P253) / (333.15 - 253.15)
    s_dPdT = math.hypot(se253, se333) / 80.0
    B = -(Pp - Pm) / 0.02
    sB = math.hypot(sep, sem) / 0.02
    a = dPdT / B
    sa = abs(a) * math.hypot(s_dPdT / abs(dPdT) if dPdT else float("inf"), sB / abs(B))
    sc = math.hypot(se_npt, sa)
    return {"pass": bool(abs(alpha_npt - a) <= 2.0 * sc), "alpha_NVT": a, "sigma_NVT": sa, "B_T_NVT_GPa": B,
            "B_T_NVT_se_GPa": sB, "sigma_comb": sc, "volume_A3": V}


def g7_check(lnV253, se253, lnV333, se333, alpha_bar, sigma_head):
    """G7 — α(3×3×3) 두 점 기울기 대 2×2×2 α̅_V (σ_between 포함 · 개정 1 Q8) · 2σ_comb 밖이면 '크기 미수렴' 표지."""
    a3 = (lnV333 - lnV253) / 80.0
    s3 = math.hypot(se253, se333) / 80.0
    sc = math.hypot(s3, sigma_head)
    ok = abs(a3 - alpha_bar) <= 2.0 * sc
    return {"pass": bool(ok), "alpha_3x3x3": a3, "sigma_3x3x3": s3, "sigma_comb": sc,
            "label": None if ok else "크기 미수렴 (size not converged)"}


def c5_check(lnV_dt1, se1, lnV_dt2, se2, drift_dt1=None, drift_dt2=None):
    """C5 (dt) — 353 K ⟨V⟩ 차 ≤ 2σ_comb (개정 1 Q8) · 확장 해밀토니안 드리프트 기록 (개정 1 Q2). 못 지나면 dt 1 fs 로 카드 개정."""
    sc = math.hypot(se1, se2)
    ok = abs(lnV_dt1 - lnV_dt2) <= 2.0 * sc
    return {"pass": bool(ok), "dlnV": lnV_dt1 - lnV_dt2, "sigma_comb": sc, "E_cons_drift_dt1": drift_dt1,
            "E_cons_drift_dt2": drift_dt2, "if_fail": "dt 1 fs 로 카드 개정 (모든 런을 다시) — 이 카드의 머리값 없음"}


def flex_cell_check(flex, iso):
    """C4 유연 셀 (개정 1 Q3 · 개정 2 Q5) — 각 |θ − 90°| > 1.5° · 축 비등방 > 1.5 % · |V_flex − V_iso|/V_iso > 1.0 % 를
    각각 '문턱 초과가 2σ 유의' 일 때만 넘은 것으로 · 하나라도 넘으면 보고량 이름 바꿈 · 파국 (PS₄ 깨짐 또는 |ΔV|/V > 5 %) 만 머리값 보류."""
    cp = flex["cellpar_mean_se"]
    exc = {}
    for k in ("alpha_deg", "beta_deg", "gamma_deg"):
        m, se = cp[k]
        exc[k] = (abs(m - 90.0) - FLEX["angle_deg"]) > FLEX["nsig"] * (se or 0.0)
    L = {k: cp[k] for k in ("a_A", "b_A", "c_A")}
    ms = [v[0] for v in L.values()]
    i_max, i_min = int(np.argmax(ms)), int(np.argmin(ms))
    ses = [v[1] or 0.0 for v in L.values()]
    an = (ms[i_max] - ms[i_min]) / np.mean(ms)
    san = math.hypot(ses[i_max], ses[i_min]) / np.mean(ms)
    exc["axis_anisotropy"] = (an - FLEX["aniso_rel"]) > FLEX["nsig"] * san
    dv = (flex["V_mean_A3"] - iso["V_mean_A3"]) / iso["V_mean_A3"]
    sdv = math.hypot(flex["se_lnV"], iso["se_lnV"])
    exc["volume"] = (abs(dv) - FLEX["vol_rel"]) > FLEX["nsig"] * sdv
    branch = not flex["G2"]["criteria"]["stationarity"]["pass"]       # '다른 가지로 빠짐' = 부피 계단 (정상성 실패)
    exc["other_branch"] = bool(branch)
    ps4 = flex["G2"]["criteria"]["framework"].get("ps4_fraction")
    catastrophic = (ps4 is not None and ps4 < 1.0) or abs(dv) > FLEX["catastrophic_vol_rel"]
    renamed = any(exc.values())
    return {"exceeded": {k: bool(v) for k, v in exc.items()}, "axis_anisotropy": float(an), "dV_rel": float(dv),
            "renamed": bool(renamed), "catastrophic": bool(catastrophic),
            "name": ("모양 제약 정렬 모델 α̅_V,iso (정육면체 계량 불안정)" if renamed else "α̅_V"),
            "headline_withheld": bool(catastrophic)}


# ═══════════════════════════════════════════ ⑧ G8 ══════════════════════════════════════════════════════════════
def g8_grid(t_prod_start_ps, prod_ps, tau_V_ps, M):
    """스냅숏 시각 (Q17 권고) — 간격 Δ = max(5 ps, 2τ_V 를 0.5 ps 로 올림) 격자에서 M 개 (M = 20 이면 짝수 번째) · 탐침 = 8 번째마다."""
    step = max(5.0, math.ceil(2.0 * tau_V_ps / FRAME_PS - 1e-12) * FRAME_PS)
    grid = [t_prod_start_ps + step * (k + 1) for k in range(int(prod_ps // step))]
    if M == G8["M_max"]:
        pick = grid[:M]
    else:
        pick = grid[0:2 * M:2]
    probe = grid[0:40:8]
    return {"spacing_ps": step, "times_ps": pick, "probe_times_ps": probe, "enough": len(pick) >= M}


def g8_choose_M(probe_dP_by_T):
    """다섯 장 탐침 → n = ⌈2s²/(0.0087 GPa)²⌉ 로 20 과 40 중 고른다 (개정 2 Q3)."""
    n = max(math.ceil(2.0 * np.var(v, ddof=1) / G8["dP_target_GPa"] ** 2) for v in probe_dP_by_T.values())
    return G8["M_min"] if n <= G8["M_min"] else G8["M_max"]


def g8_dft_input(template_text, atoms, prefix):
    """runs/static_ab/a/scf.in 승계 — prefix · CELL_PARAMETERS · ATOMIC_POSITIONS 만 바꾼다 (나머지 바이트 그대로 · 점마다 같은 설정)."""
    lines = template_text.splitlines()
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if re.match(r"\s*prefix\s*=", ln):
            out.append(f"    prefix      = '{prefix}'")
        elif ln.strip().startswith("CELL_PARAMETERS"):
            out.append("CELL_PARAMETERS angstrom")
            out += ["   " + "  ".join(f"{x:.10f}" for x in row) for row in atoms.cell.array]
            i += 3
        elif ln.strip().startswith("ATOMIC_POSITIONS"):
            out.append("ATOMIC_POSITIONS crystal")
            nat = len(atoms)
            for s, f in zip(atoms.get_chemical_symbols(), atoms.get_scaled_positions(wrap=False)):
                out.append(f"  {s}  {f[0]:.10f}  {f[1]:.10f}  {f[2]:.10f}")
            i += nat
        else:
            out.append(ln)
        i += 1
    return "\n".join(out) + "\n"


def _settings_part(scf_text):
    """구조 · prefix 를 뺀 입력 (점마다 같아야 하는 부분)."""
    keep, skip = [], 0
    lines = scf_text.splitlines()
    nat = int(re.search(r"nat\s*=\s*(\d+)", scf_text).group(1))
    for ln in lines:
        if skip:
            skip -= 1
            continue
        if re.match(r"\s*prefix\s*=", ln):
            continue
        if ln.strip().startswith("CELL_PARAMETERS"):
            skip = 3
            continue
        if ln.strip().startswith("ATOMIC_POSITIONS"):
            skip = nat
            continue
        keep.append(ln.rstrip())
    return "\n".join(keep)


def g8_table(rows_uma, dft_dirs, template_text):
    """G8 표 — (UMA 스냅숏 행: T · step · t_ps · P_pot · E_pot · 좌표) 과 그 점의 QE 출력 (scf.in · scf.out). 설정이 템플릿과
    다르거나 좌표가 다르면 멈춘다 (같은 좌표 · 점마다 같은 설정). QE 판독은 tools/doping/generate_dft_inputs.py 의 파서."""
    sys.path.insert(0, str(REPO / "tools/doping"))
    from generate_dft_inputs import parse_pw_out, parse_pw_stress
    ref = _settings_part(template_text)
    table = []
    for r, d in zip(rows_uma, dft_dirs):
        d = Path(d)
        sin = (d / "scf.in").read_text()
        if _settings_part(sin) != ref:
            raise StopReadout(f"{d}: scf.in 설정이 승계 템플릿과 다르다 — 점마다 다른 설정 금지 (§4 G8)")
        fr = re.findall(r"^\s*([A-Z][a-z]?)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*$",
                        sin.split("ATOMIC_POSITIONS")[1], re.M)
        f = np.array([[float(a), float(b), float(c)] for _, a, b, c in fr])
        cell = np.array(r["cell"], float)
        dpos = (f @ cell) - np.array(r["positions"], float)
        if f.shape != np.array(r["positions"]).shape or np.abs(dpos).max() > 1e-6:
            raise StopReadout(f"{d}: DFT 좌표가 UMA 스냅숏과 다르다 (같은 좌표의 퍼텐셜 압력끼리 · 회신 BR Q4)")
        txt = (d / "scf.out").read_text(errors="replace")
        E, _, flags = parse_pw_out(txt)
        if not (flags["converged"] and flags["job_done"]):
            raise StopReadout(f"{d}: SCF 미수렴 또는 미완 — 모든 점을 같은 다른 설정으로 다시 봉인한다 (§4 G8)")
        P = parse_pw_stress(txt)["P_GPa"]
        table.append({"T_K": r["T_K"], "t_ps": r["t_ps"], "step": r["step"], "P_uma_pot_GPa": r["P_pot_GPa"],
                      "U_uma_eV": r["E_pot_eV"], "P_dft_GPa": P, "U_dft_eV": E})
    return table


def g8_evaluate(table, B_T_GPa, tau_V_by_T=None, seed=None, n_boot=G8["n_boot"]):
    """G8 — δ⟨P⟩(T) = ⟨ΔP⟩_UMA − β Cov_UMA(P_UMA,pot, ΔU) (개정 1 Q7 · 두 항 따로 · 합쳐) · σ(βΔU) 겹침 진단 ·
    δα = [δP(333) − δP(253)]/(80 K · B_T) · 2σ = 부트스트랩 (1000 · 시드 고정 · 개정 2 Q3) · 이름표 (개정 2 Q1 · Q1 선택)."""
    seed = int(hashlib.sha256((DECISION_ID + "|G8").encode()).hexdigest()[:8], 16) if seed is None else seed
    byT = {}
    for r in table:
        byT.setdefault(round(float(r["T_K"]), 2), []).append(r)
    if sorted(byT) != [253.15, 333.15]:
        return {"label": None, "why": f"온도가 253.15 · 333.15 둘이 아니다 ({sorted(byT)})"}
    out = {"per_T": {}}
    arrs = {}
    for T, rs in byT.items():
        rs = sorted(rs, key=lambda x: x["t_ps"])
        if len(rs) < G8["M_min"]:
            return {"label": None, "why": f"{T} K 스냅숏 {len(rs)} < {G8['M_min']} (개정 2 Q3)"}
        t = np.array([x["t_ps"] for x in rs])
        sp = float(np.min(np.diff(t)))
        need = max(G8["spacing_min_ps"], 2.0 * (tau_V_by_T or {}).get(T, 0.0))
        if sp + 1e-9 < need:
            return {"label": None, "why": f"{T} K 스냅숏 간격 {sp} ps < {need} ps (≥ 2τ_V · 적어도 4 ps)"}
        P = np.array([x["P_uma_pot_GPa"] for x in rs])
        dP = np.array([x["P_dft_GPa"] - x["P_uma_pot_GPa"] for x in rs])
        dU = np.array([x["U_dft_eV"] - x["U_uma_eV"] for x in rs])
        arrs[T] = (P, dP, dU)
    beta = {T: 1.0 / (KB_EV * T) for T in arrs}

    def dpress(T, idx=None):
        P, dP, dU = arrs[T]
        if idx is not None:
            P, dP, dU = P[idx], dP[idx], dU[idx]
        cov = float(np.cov(P, dU, ddof=1)[0, 1])
        return float(dP.mean()), -beta[T] * cov

    for T in arrs:
        t1, t2 = dpress(T)
        out["per_T"][_tkey(T)] = {"M": len(arrs[T][0]), "mean_dP_GPa": t1, "cov_term_GPa": t2, "delta_P_GPa": t1 + t2,
                                  "sigma_beta_dU": float(beta[T] * np.std(arrs[T][2], ddof=1))}
    d = lambda a, b: (a - b) / (80.0 * B_T_GPa)
    lo, hi = out["per_T"]["T253.15"], out["per_T"]["T333.15"]
    da = d(hi["delta_P_GPa"], lo["delta_P_GPa"])
    out["delta_alpha"] = da
    out["delta_alpha_no_cov"] = d(hi["mean_dP_GPa"], lo["mean_dP_GPa"])
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(int(n_boot)):
        v = {}
        for T in arrs:
            idx = rng.integers(0, len(arrs[T][0]), len(arrs[T][0]))
            a, b = dpress(T, idx)
            v[T] = a + b
        boots.append(d(v[333.15], v[253.15]))
    s = float(np.std(boots, ddof=1))
    out.update({"sigma_boot": s, "two_sigma": 2.0 * s, "n_boot": int(n_boot), "boot_seed": seed, "B_T_GPa": B_T_GPa,
                "B_T_choice": "Q2 " + OPEN_CHOICES["Q2_g8_bulk_modulus"]["value"] + " (권고 · 미정)"})
    thr = G8["thr_K"]
    over = max(v["sigma_beta_dU"] for v in out["per_T"].values()) > G8["overlap_max"]
    if over:
        out["label"] = "non-perturbative mismatch (inconclusive · 1 차 검사 불가)"
    elif abs(da) > thr:
        out["label"] = "G8 fail (UMA bias exceeds threshold)"
        out["significant_beyond_2sigma"] = bool(abs(da) - 2.0 * s > thr)
    elif 2.0 * s <= thr:
        out["label"] = "DFT 응력 대조 해상도 안"
    else:
        out["label"] = "DFT 대조 해상도 부족"
    return out


# ═══════════════════════════════════════════ ⑨ G9 R(T) ═════════════════════════════════════════════════════════
def g9_evaluate(D_minus, D0, D_plus, q_list, V0, symbols, temps=T_ALL, framework_w=None):
    """R(T) = Σ γ_i c_V,i / (k_B Σ γ_i) — γ_i = −(V/2ω_i²) e_i† [(D(1.01V₀) − D(0.99V₀))/(0.02 V₀)] e_i (개정 1 Q6 · 순번 짝짓기
    안 함) · D = M^{-1/2} Φ M^{-1/2} (질량 가중 · 개정 2) · Γ 의 병진 셋을 뺀다 · 허수 (> 0.3 THz) 비율 > 1 % 이거나 골격
    (P · S · Cl) 허수 모드 하나라도 있으면 R 미정의. 입력 D 는 q 마다 (3N×3N 복소 · eV/Å²/amu)."""
    framework_w = OPEN_CHOICES["Q10_g9_framework_mode"]["value"] if framework_w is None else framework_w
    sym = np.repeat(np.asarray(symbols), 3)
    fw = np.isin(sym, FRAMEWORK)
    gam, nu, n_imag, n_soft, fw_imag, n_tot = [], [], 0, 0, 0, 0
    for q, Dm, Dc, Dp in zip(q_list, D_minus, D0, D_plus):
        lam, E = np.linalg.eigh(np.asarray(Dc))
        dD = (np.asarray(Dp) - np.asarray(Dm)) / 0.02 / V0
        is_gamma = np.allclose(q, 0.0)
        order = np.argsort(np.abs(lam))
        skip = set(order[:3].tolist()) if is_gamma else set()
        for i in range(len(lam)):
            if i in skip:
                continue
            n_tot += 1
            f = math.copysign(math.sqrt(abs(lam[i])), lam[i]) * THZ_PER_SQRT_EV_A2_AMU
            if lam[i] < 0:
                if abs(f) > G9["imag_THz"]:
                    n_imag += 1
                    if float((np.abs(E[fw, i]) ** 2).sum()) > framework_w:
                        fw_imag += 1
                else:
                    n_soft += 1
                continue
            e = E[:, i]
            dl = float(np.real(np.conj(e) @ dD @ e))
            gam.append(-V0 / (2.0 * lam[i]) * dl)
            nu.append(f)
    gam, nu = np.array(gam), np.array(nu)
    frac = n_imag / n_tot if n_tot else 1.0
    out = {"n_modes": n_tot, "n_imag": n_imag, "imag_fraction": frac, "n_soft_excluded": n_soft,
           "n_framework_imag": fw_imag, "gamma_mean": float(gam.mean()) if len(gam) else None}
    if frac > G9["imag_frac_max"] or fw_imag > 0:
        out.update({"R": None, "defined": False,
                    "why": f"허수 비율 {frac:.3%} (> 1 %?) · 골격 허수 {fw_imag} — R(T) 미정의 (개정 1 Q6)"})
        return out
    sg = gam.sum()
    R = {}
    for T in temps:
        x = H_EV_PER_THZ * nu / (KB_EV * T)
        cv = x ** 2 * np.exp(x) / np.expm1(x) ** 2
        R[_tkey(T)] = float((gam * cv).sum() / sg) if sg != 0 else None
    out.update({"R": R, "defined": True})
    r253 = R.get("T253.15")
    out["cold_caveat"] = ("고전 MD 는 차가운 끝에서 α 를 약 1/R 배 과대평가할 수 있다 (UMA QHA 어림)"
                          if r253 is not None and r253 < G9["R_cold_min"] else None)
    return out


# ═══════════════════════════════════════════ ⑩ 캠페인 판독 · 잠정 기록 ════════════════════════════════════════════
READOUT_TOOLS = (SELF_REL, DRIVER_REL, "tools/modelc_v3/fit_bm_eos.py", "tools/ionic/tetra_site_occupancy.py",
                 "tools/ionic/aimd_jump_stats.py", "tools/doping/generate_dft_inputs.py")


def readout_tool_shas():
    """판독이 읽는 도구들의 sha256 (판독 도구를 결과 뒤에 고치면 과거 판독을 재현해야 한다 · §6)."""
    return {r: (_sha256_file(REPO / r) if (REPO / r).exists() else None) for r in READOUT_TOOLS}


def canonical_path_guard(path):
    """정본 레지스트리 (canonical_registry.json) 경로면 StopReadout — 쓰기 전에 부른다 (개정 2 Q6)."""
    p = Path(path).resolve()
    if p.name == "canonical_registry.json" or p == (REPO / "db/properties/canonical_registry.json").resolve():
        raise StopReadout("정본 레지스트리에는 쓰지 않는다 — 런로그 (잠정 기록) 에만 (개정 2 Q6)")
    return p


def write_provisional(path, rec):
    """잠정 기록만 쓴다 — 정본 레지스트리에는 쓰지 않는다 (개정 2 Q6). citable false · provisional 을 늘 박는다."""
    p = canonical_path_guard(path)
    rec = dict(rec)
    rec["citable"] = False
    rec["provisional"] = True
    _write_json(p, rec)
    return p


def campaign_readout(root, plan, summaries, extras=None, ref_fp=None):
    """판독 한 번 (§8 5) — 짝 · 결측 · α_c · 집계 · G3–G9 · 홉 표지 · 유연 셀 · dt · 곡률 · 상한 멈춤 규칙 → 기록 dict.
    summaries = summarize_run() 결과 목록 (재시도 포함) · extras = {g1, gmode, g8, g9, B_T_for_g8}."""
    extras = extras or {}
    rows = read_ledger(root)
    rec = {"schema": "k1_readout/v1", "card": CARD_REL, "decision": DECISION_ID, "plan_sealed_sha256": plan["sealed_sha256"],
           "utc": _utc(), "tags": list(TAGS), "open_choices_pending": open_choices_split()[1],
           "open_choices_decided": open_choices_split()[0], "flags": [], "headline": None,
           "withheld_because": [], "tool_sha256": readout_tool_shas()}
    check_pairing(summaries)
    use = {}                                             # run_id → 쓸 수 있는 요약 (재시도면 나중 시도)
    stat_fail = {}
    for s in sorted(summaries, key=lambda x: int(x.get("attempt", 1))):
        if s["group"] in ("main", "outer") and not s["G2"]["criteria"].get("stationarity", {}).get("pass", True):
            stat_fail.setdefault((s.get("config_id"), round(float(s["T_K"]), 2)), set()).add(s["attempt"])
        if s["usable"]:
            use[s["run_id"]] = s
        if s.get("hop_flag"):
            rec["flags"].append({"run_id": s["run_id"], "flag": s["hop_flag"], "f_hop": s["hops"]["f_hop"]})
        if s.get("hops_why"):
            rec["flags"].append({"run_id": s["run_id"], "flag": "홉을 못 셌다", "why": s["hops_why"]})
    rec["excluded_runs"] = [{"run_id": s["run_id"], "attempt": s["attempt"], "why": s["excluded"] or ["G2"]}
                            for s in summaries if not s["usable"]]
    tf = latest_decision(plan, TAU_FLAG_KEY)
    if tf:                                               # 개정 4 FD Q1 — 파일럿 τ̂_V > 2.5 ps 기록 (판정은 바꾸지 않는다 · 멈춘 캠페인에도 싣는다)
        rec["flags"].append(dict(tf, source="pilot (개정 4 FD Q1 · 기록만)"))
    stop = campaign_stop_record(plan)
    if stop:                                             # 개정 3 Q14 (12-01 저녁) — 캠페인 멈춤 · 파일럿 뒤 런은 (있어도) 안 읽는다 · α 숫자 없음
        rec.update(campaign_stop=stop, next=CAMPAIGN_STOP_NEXT)
        rec["withheld_because"].append(f"{CAMPAIGN_STOP_LABEL} — 다음은 새 사용자 결정 (개정 3 Q14)")
        return rec
    main = {k: v for k, v in use.items() if v["group"] in ("main", "outer")}
    cfgs = sorted({v["config_id"] for v in main.values()})
    pts = {c: {round(float(v["T_K"]), 2): (math.log(v["V_mean_A3"]), v["se_lnV"]) for v in main.values() if v["config_id"] == c}
           for c in cfgs}
    # 결측 규칙 · §3 ⑦ 정상성
    for T in T_WINDOW:
        miss = [c for c in cfgs if T not in pts[c]]
        if len(miss) >= 2:
            rec["withheld_because"].append(f"창 {T} K 가 배치 {miss} 에서 G2 를 못 지났다 (결측 규칙)")
        st = [c for c in cfgs if (c, T) in stat_fail]
        if len(st) >= 2:
            rec["withheld_because"].append(f"창 {T} K 정상성이 배치 {st} 에서 떨어졌다 (§3 ⑦ · Q8 모든 시도)")
    ac = {c: a for c in cfgs if (a := alpha_per_config(pts[c])) is not None}
    rec["alpha_by_config"] = {c: {"alpha": a["slope"], "sigma": a["se_slope"], "n_points": a["n"]} for c, a in ac.items()}
    blk1 = block1_complete(plan, rows)
    stop = Path(root) / "k1_stop.json"
    capped = stop.exists()
    rec["cap"] = {"stopped": capped, "block1_complete": blk1, "cumulative_gpu_h": cumulative_gpu_h(rows),
                  "cap_gpu_h": plan["sealed"]["cap_gpu_h"]}
    g6_done = all(run_state(rows, i) == "done" for i in stop_order_ids(plan) if i.startswith("c2_"))
    g8_done = run_state(rows, "g8_dft") == "done" and "g8" in extras
    if capped and not blk1:
        rec["withheld_because"].append("상한으로 멈춤 순서 ① 이 끝나기 전에 멈췄다 — α̅_V 를 내지 않는다 (§4c)")
        rec["incomplete_provisional"] = {"label": "미완결 · 잠정 (비준 불가 · 머리값 아님)",
                                         "G6_done": g6_done, "G8_done": g8_done,
                                         "alpha_by_config": rec.pop("alpha_by_config")}
        return rec
    if len(ac) < len(CONFIGS):
        rec["withheld_because"].append(f"α_c 가 배치 {len(ac)} 개에서만 나왔다 (≥ {len(CONFIGS)} 필요 · §9)")
        return rec
    agg = aggregate(ac)
    rec["aggregate"] = agg
    g5 = g5_check(ac, n_added=len(latest_decision(plan, "add_configs") or []))
    rec["G5"] = g5
    if g5["action"].startswith("add"):
        rec["withheld_because"].append("G5 불일치 — c4 · c5 를 모든 온도에 더한다 (결과 전 규칙)")
    sigma = agg["sigma_between"] if g5["action"].startswith("configuration dependent") else agg["sigma_head"]
    if g5["action"].startswith("configuration dependent"):
        rec["flags"].append({"flag": g5["action"]})
    tp = latest_decision(plan, "t_prod_ps") or TPROD_MIN
    ext = extension_decision(agg["sigma_within"], max(tp, latest_decision(plan, "extend_to_ps") or 0),
                             n_added=len(latest_decision(plan, "add_configs") or []))
    rec["extension"] = ext
    if ext["action"] in ("extend", "add c4 c5"):
        rec["withheld_because"].append(f"연장 규칙 발동 ({ext['action']}) — 생산 뒤 σ_within > 목표")
    rec["G4"] = {"pass": sigma <= SIGMA_TARGET, "sigma": sigma,
                 "label": None if sigma <= SIGMA_TARGET else "해상도 부족 (resolution insufficient)"}
    # G3 · G6 · G7 · C4 · C5 · 곡률 · G8 · G9 · G1 · G-mode
    m293 = use.get(f"main_c1_{_tkey(T_CENTER)}")
    c1p = use.get(f"c1_c1_{_tkey(T_CENTER)}_P+0.20")
    c1m = use.get(f"c1_c1_{_tkey(T_CENTER)}_P-0.20")
    if m293 and c1p and c1m and m293.get("B_T_fluct_GPa"):
        rec["G3"] = g3_check(m293["B_T_fluct_GPa"], c1p["V_mean_A3"], c1p["V_mean_A3"] * c1p["se_lnV"],
                             c1m["V_mean_A3"], c1m["V_mean_A3"] * c1m["se_lnV"])
    else:
        rec["G3"] = {"pass": None, "why": "C1 또는 c1 293.15 K 주 런이 없다"}
    c2 = {v["run_id"].split("_")[-1] + "_" + _tkey(v["T_K"]): v for v in use.values() if v["group"] == "C2"}
    try:
        a1 = ac["c1"]
        g6 = g6_check(a1["slope"], a1["se_slope"], c2["Vfix_T253.15"]["P_total_mean_GPa"], c2["Vfix_T253.15"]["P_total_se_GPa"],
                      c2["Vfix_T333.15"]["P_total_mean_GPa"], c2["Vfix_T333.15"]["P_total_se_GPa"],
                      c2["Vp1_T293.15"]["P_total_mean_GPa"], c2["Vp1_T293.15"]["P_total_se_GPa"],
                      c2["Vm1_T293.15"]["P_total_mean_GPa"], c2["Vm1_T293.15"]["P_total_se_GPa"],
                      latest_decision(plan, "c2_volume_A3"))
        rec["G6"] = g6
        if not g6["pass"]:
            rec["withheld_because"].append("G6 — NPT 와 NVT 길이 2σ_comb 밖 (바로스탯 인공물 또는 비선형)")
    except KeyError:
        rec["G6"] = {"pass": None, "why": "C2 네 런 또는 c1 기울기가 없다"}
        rec["withheld_because"].append("G6 미완 — 머리값 없음")
    if rec["G3"].get("pass") is False and not rec["G6"].get("pass"):
        rec["withheld_because"].append("G3 실패 · G6 미통과 — 머리값은 G6 이 지나야만 (§4 G3)")
    c3 = {round(float(v["T_K"]), 2): v for v in use.values() if v["group"] == "C3"}
    if 253.15 in c3 and 333.15 in c3:
        rec["G7"] = g7_check(math.log(c3[253.15]["V_mean_A3"]), c3[253.15]["se_lnV"], math.log(c3[333.15]["V_mean_A3"]),
                             c3[333.15]["se_lnV"], agg["alpha_bar"], agg["sigma_head"])
        if rec["G7"]["label"]:
            rec["flags"].append({"flag": rec["G7"]["label"]})
    flex = next((v for v in use.values() if v["group"] == "C4"), None)
    if flex is not None and m293 is not None:
        rec["C4"] = flex_cell_check(flex, m293)
        if rec["C4"]["headline_withheld"]:
            rec["withheld_because"].append("C4 파국 붕괴 (PS₄ 깨짐 또는 |ΔV|/V > 5 %) — 머리값 보류 (개정 2 Q5)")
    c5 = next((v for v in use.values() if v["group"] == "C5"), None)
    m353 = use.get(f"main_c1_{_tkey(353.15)}")
    if c5 is not None and m353 is not None:
        rec["C5"] = c5_check(math.log(c5["V_mean_A3"]), c5["se_lnV"], math.log(m353["V_mean_A3"]), m353["se_lnV"],
                             c5.get("E_cons_drift_eV_per_ps_atom"), m353.get("E_cons_drift_eV_per_ps_atom"))
        if not rec["C5"]["pass"]:
            rec["withheld_because"].append("C5 — dt 1 fs 와 2 fs 의 353 K ⟨V⟩ 가 2σ_comb 밖 → dt 1 fs 로 카드 개정")
    curv = curvature_rule(pts) if all(len(pts[c]) == len(T_ALL) for c in cfgs) else {"evaluated": False, "why": "바깥 2 점 미완"}
    rec["curvature"] = curv
    if curv.get("discontinuity_suspected"):
        rec["withheld_because"].append("불연속 의심 (7 점 잔차 > 4σ 가 배치 둘 이상) — α̅_V 를 내지 않고 카드 개정 (§3 ⑥)")
    mob = sorted({s["config_id"] for s in summaries if s["group"] == "main" and round(float(s["T_K"]), 2) == HOP["mobile_T"]
                  and s.get("hops") and s["hops"]["f_hop"] > HOP["mobile_frac"]})
    if len(mob) >= HOP["mobile_n_configs"]:
        rec["flags"].append({"flag": "partially mobile at 333 K", "configs": mob})
    for k in ("g1", "gmode", "g8", "g9"):
        if k in extras:
            rec[k.upper()] = extras[k]
    if latest_decision(plan, "g1") is not True:
        rec["withheld_because"].append("G1 통과 결정이 계획에 없다")
    if extras.get("g1", {}).get("pass") is False:
        rec["withheld_because"].append("G1 실패 — UMA 정적 EOS 불일치 · 이 모델로 K1 보고량을 정의하지 않는다 (§9)")
    if "g8" not in extras or extras["g8"].get("label") is None:
        rec["withheld_because"].append("G8 미완 또는 표본 부족 — 머리값 없음 (개정 2 Q6)")
    if not rec["withheld_because"]:
        name = rec.get("C4", {}).get("name", "α̅_V")
        rec["headline"] = {"name": name, "alpha_bar_V_per_K": agg["alpha_bar"], "sigma": sigma, "range": agg["range"],
                           "table": agg["table"], "n_c": agg["n_c"], "tags": list(TAGS),
                           "G8_phrase": extras.get("g8", {}).get("label"),
                           "status": "잠정 — 사용자 비준 전 (정본 레지스트리 아님 · citable false)"}
    return rec


# ═══════════════════════════════════════════ ⑪ selftest 용 싼 계산기 ═══════════════════════════════════════════
def harmonic_box_calc(frac0, k, B0_GPa, V0):
    """조화 상자 — 원자마다 셀을 따라 움직이는 자리 (분율 frac0) 에 용수철 k_i + 부피 탄성 ½(B₀/V₀)(V − V₀)².
    stress = Σ k d⊗d / V + (B₀/V₀)(V − V₀) I (ASE 부호). 용수철 비리얼 −NkT/V 가 운동 항 +NkT/V 를 지워 ⟨P_total⟩ = 0 ↔ ⟨V⟩ = V₀ ·
    B_T = B₀ V/V₀ 로 안다 — G3 · 압력 운동 항 시험에 쓴다 (물리 아님)."""
    from ase.calculators.calculator import Calculator, all_changes
    st = {"frac0": np.asarray(frac0, float), "k": np.asarray(k, float), "V0": float(V0)}

    class _HB(Calculator):
        implemented_properties = ["energy", "forces", "stress"]

        def calculate(self, atoms=None, properties=("energy",), system_changes=all_changes):
            super().calculate(atoms, properties, system_changes)
            h = self.atoms.cell.array
            V = abs(np.linalg.det(h))
            if len(self.atoms) != len(st["frac0"]):              # 다른 원자 수 (포논 초격자) — 처음 본 구조를 자리로
                st.update(frac0=self.atoms.get_scaled_positions(), k=np.full(len(self.atoms), float(st["k"].mean())), V0=V)
            frac0, k, V0 = st["frac0"], st["k"], st["V0"]
            ds = self.atoms.positions @ np.linalg.inv(h) - frac0
            ds -= np.round(ds)
            d = ds @ h
            kd = k[:, None] * d
            B0 = B0_GPa / EV_A3_TO_GPA
            sig = (d.T @ kd) / V + B0 / V0 * (V - V0) * np.eye(3)
            self.results = {"energy": float(0.5 * (kd * d).sum() + 0.5 * B0 / V0 * (V - V0) ** 2), "forces": -kd,
                            "stress": np.array([sig[0, 0], sig[1, 1], sig[2, 2], sig[1, 2], sig[0, 2], sig[0, 1]])}
    return _HB()


# ═══════════════════════════════════════════ ⑫ selftest ════════════════════════════════════════════════════════
def _fake_thermo(path, V, P_total, T_set, E_kin, phase_n_eq, extra=None, P_pot=None):
    n = len(V)
    cols = {"step": np.arange(n) * 5, "t_ps": np.arange(n) * 0.01, "phase": ["eq"] * phase_n_eq + ["prod"] * (n - phase_n_eq),
            "V_A3": V, "P_total_GPa": P_total,
            "P_pot_GPa": P_total - 2.0 * E_kin / (3.0 * V) * EV_A3_TO_GPA if P_pot is None else P_pot,
            "T_K": np.full(n, T_set), "E_kin_eV": E_kin}
    cols.update(extra or {})
    keys = list(cols)
    with open(path, "w") as f:
        f.write(",".join(keys) + "\n")
        for i in range(n):
            f.write(",".join(str(cols[k][i]) for k in keys) + "\n")


def _selftest():
    """양성 + 음성. 카드 G0 의 일곱 + 과제 목록:
      ① 운동 항을 뺀 압력 → 압력 열 검사 · G2 압력 게이트가 잡는다 (조화 상자 MTK MD)
      ② Berendsen 궤적 → G3 가 떨어진다 (조화 상자 · 같은 계산기) · 설정 대조도 Berendsen 을 뺀다
      ③ 부피 계단 → G2 정상성이 잡는다            ④ 아는 기울기를 오차 안에서 되찾는다 (배치 셋 · AR(1))
      ⑤ 온도마다 다른 배치 (짝 깨짐) → 멈춘다       ⑥ 모드 · dt · 바로스탯 매개변수 · 판 · 지문이 다른 런을 뺀다
      ⑦ 파일럿 판독이 ⟨V⟩ 를 찍지 않는다             · 환경 지문 불일치 · 첫 잡 기준 없이 시작 · MTK 클래스 없음 → 시작 거부
      · 홉 > 문턱 → 표지 (빼지 않는다) · 2 ps 미만 이탈은 안 센다    · G8 겹침 상실과 편향 실패는 다른 이름표
      · 상한 멈춤 (① 미완) → α̅_V 없음 · 정본 레지스트리에 안 쓴다    · G1 · G-mode · G5 · G6 · G7 · C4 · C5 · 곡률 · G9 · 블록 SE
      · 개정 4: 과도 판정 (첫 창 대 끝 창 · 10 ps 고정 블록 · 끝에 맞춤 · ddof 1 · Student-t · K < 4 → 창이 모자라다) · 파일럿 140 ps 여유 ·
        합성 문 (봉인 거부 길 · 짧은 블록 · 경사 없음이면 문이 떨어진다) · τ̂_V 기록만 · G-mode 세 온도 · 결정 23 · 원장 active · 카드 글자 핀"""
    import io
    import tempfile
    from contextlib import redirect_stdout
    from ase.io import read as aread
    ok = [0, 0]

    def chk(c, m):
        ok[0] += 1
        ok[1] += bool(c)
        print(("  ✓ " if c else "  ✗ ") + m, flush=True)

    rng = np.random.default_rng(20261201)
    tmp = Path(tempfile.mkdtemp(prefix="k1sel_", dir=str(REPO / ".k1tmp") if (REPO / ".k1tmp").is_dir() else None))
    try:
        # ── 블록 SE (Jonsson) — AR(1) 참값 대비 ──────────────────────────────────────────────────────────────
        phi, n = 0.98, 40000
        cover = 0
        for i in range(20):
            x = _ar1(n, phi, 1.0, rng)
            b = block_se(x)
            g_true = (1 + phi) / (1 - phi)
            se_true = math.sqrt(g_true / n)
            cover += abs(b["mean"]) <= 2.0 * b["se"]
            if i == 0:
                chk(0.75 < b["se"] / se_true < 1.3, f"[양성] 블록 SE ≈ AR(1) 참값 (비 {b['se'] / se_true:.2f})")
                chk(abs(tau_from_block(b, 1.0) - 0.5 * g_true) / (0.5 * g_true) < 0.35, "[양성] τ = g/2 가 AR(1) 참값 근처")
        chk(cover >= 16, f"[양성] 20 번 중 평균 0 이 2 SE 안 {cover} (≥ 16)")
        chk(block_se(np.ones(10)) is None, "[음성] 32 점 미만은 None (못 구한 것 · 0 이 아니다)")
        chk(block_se(np.r_[np.zeros(100), np.nan]) is None, "[음성] NaN 이 있으면 None")

        # ── ④ 아는 기울기 되찾기 ──────────────────────────────────────────────────────────────────────────
        a_true, hit = 5e-5, 0
        for rep in range(12):
            ac = {}
            for ci, off in enumerate((0.0, 2e-4, -1e-4)):
                pts = {}
                for T in T_WINDOW:
                    V = 8133.0 * math.exp(off + a_true * (T - T_CENTER)) * (1 + _ar1(20000, 0.95, 0.0045, rng))
                    b = block_se(V)
                    pts[T] = (math.log(b["mean"]), b["se"] / b["mean"])
                ac[f"c{ci + 1}"] = alpha_per_config(pts)
            agg = aggregate(ac)
            hit += abs(agg["alpha_bar"] - a_true) <= 2.0 * agg["sigma_head"]
        chk(hit >= 10, f"[양성] 기울기 5e-5 를 2σ 안에서 되찾음 {hit}/12 (≥ 10)")
        chk(abs(wls_line([1, 2, 3], [2, 4, 6], [1, 1, 1])["slope"] - 2) < 1e-12, "[양성] WLS 기울기 (정확한 직선)")
        w1 = wls_line(T_WINDOW, [0, 0, 0, 0, 0], [1e-4] * 5)
        chk(abs(w1["se_slope"] - 1e-4 / math.sqrt(4000.0)) < 1e-12, "[양성] SE(α_c) = SE/√Σ(T−T̄)² = SE/63.2 K (§3b)")
        pts4 = {T: (0.0, 1e-4) for T in T_WINDOW[:3]}
        chk(alpha_per_config(pts4) is None, "[음성] 창 5 점 중 3 점이면 α_c 없음 (결측 규칙 ≥ 4)")
        agg2 = aggregate({"c1": {"slope": 1e-5, "se_slope": 1e-7}, "c2": {"slope": 3e-5, "se_slope": 1e-7},
                          "c3": {"slope": 2e-5, "se_slope": 1e-7}})
        chk(agg2["sigma_head"] == agg2["sigma_between"] > agg2["sigma_within"], "[양성] 머리값 σ = max(σ_within, σ_between)")
        g5a = g5_check({"c1": {"slope": 1e-5, "se_slope": 1e-7}, "c2": {"slope": 3e-5, "se_slope": 1e-7},
                        "c3": {"slope": 2e-5, "se_slope": 1e-7}})
        chk(g5a["action"].startswith("add"), "[음성] G5: 배치가 엇갈리면 c4 · c5 를 부른다")
        g5b = g5_check({"c1": {"slope": 1e-5, "se_slope": 1e-7}, "c2": {"slope": 3e-5, "se_slope": 1e-7},
                        "c3": {"slope": 2e-5, "se_slope": 1e-7}}, n_added=2)
        chk(g5b["action"].startswith("configuration dependent"), "[음성] G5: c4 · c5 뒤에도 엇갈리면 '배치 의존' 표지")
        chk(g5_check({c: {"slope": 2e-5, "se_slope": 1e-6} for c in CONFIGS})["action"] == "consistent", "[양성] G5 일치")
        e1 = extension_decision(1e-5, 300.0)
        chk(e1["action"] == "extend" and e1["extend_to_ps"] == 600.0, "[음성] 연장 규칙: σ_within > 목표 → 연장 (최대 600)")
        chk(extension_decision(1e-5, 600.0)["action"] == "add c4 c5", "[음성] 600 ps 에서도 넘으면 c4 · c5")
        chk(extension_decision(1e-5, 600.0, 2)["action"] == "resolution insufficient", "[음성] 그래도 넘으면 '해상도 부족'")
        chk(extension_decision(4e-6, 300.0)["action"] == "none", "[양성] 목표 안이면 연장 없음")

        # ── 곡률 · 불연속 ─────────────────────────────────────────────────────────────────────────────────
        def pts7(c2v, noise=1e-5, bump=None):
            out = {}
            for ci in range(3):
                d = {}
                for T in T_ALL:
                    y = 5e-5 * (T - T_CENTER) + c2v * (T - T_CENTER) ** 2 + rng.normal(0, noise)
                    if bump and T == bump[0] and ci < bump[1]:
                        y += 10 * noise
                    d[T] = (y, noise)
                out[f"c{ci + 1}"] = d
            return out
        cr = curvature_rule(pts7(5e-7))
        chk(cr["alpha_ends"] is not None, "[양성] 곡률 |c| ≥ 2σ_c → 양 끝 α 병기")
        cr0 = curvature_rule(pts7(0.0, noise=1e-4))
        chk(cr0["alpha_ends"] is None and "판정 안 함" in cr0["sentence"], "[음성] 곡률이 작으면 양 끝 α 없음 · 판정 안 함 문장")
        crb = curvature_rule(pts7(0.0, bump=(273.15, 2)))
        chk(crb["discontinuity_suspected"], "[음성] 잔차 > 4σ 가 배치 둘 → 불연속 의심")
        chk(not curvature_rule(pts7(0.0, bump=(273.15, 1)))["discontinuity_suspected"], "[양성] 배치 하나뿐이면 불연속 의심 아님")

        # ── ⑤ 짝 깨짐 ───────────────────────────────────────────────────────────────────────────────────
        s_ok = [{"config_id": "c1", "config_sha256": "aa"}, {"config_id": "c1", "config_sha256": "aa"}]
        chk(check_pairing(s_ok) is True, "[양성] 같은 배치 · 같은 구조 해시 → 짝 유지")
        try:
            check_pairing(s_ok + [{"config_id": "c1", "config_sha256": "bb"}])
            chk(False, "[음성] 짝 깨짐을 못 잡았다")
        except StopReadout:
            chk(True, "[음성] 온도마다 다른 배치 구조 → 판독 멈춤 (⑤)")

        # ── 계획 · 순서 · 시드 · 상한 ──────────────────────────────────────────────────────────────────────
        plan = seal_plan()
        p2 = seal_plan()
        chk(p2["sealed"]["stop_order"] == plan["sealed"]["stop_order"], "[양성] 같은 시드 → 같은 섞은 순서 (봉인 재현)")
        mains = [i for i in plan["sealed"]["stop_order"]["1"] if i.startswith("main_")]
        chk(len(mains) == 15 and mains != sorted(mains), "[양성] 주 창 15 런이 섞인 순서 (시드 고정 순열)")
        chk(seal_plan(order_seed=7)["sealed"]["stop_order"] != plan["sealed"]["stop_order"], "[양성] 시드가 다르면 순서가 다르다")
        b1 = plan["sealed"]["stop_order"]["1"]
        order_groups = [plan["sealed"]["runs"][i]["group"] for i in b1]
        firsts = [order_groups.index(g) for g in ("stage0", "anneal", "pilot", "main", "G8", "C1", "C2")]
        chk(firsts == sorted(firsts), "[양성] 멈춤 순서 ① = 0 단계 → 담금질 → 파일럿 → 주 창 → G8 → C1 → C2")
        chk([plan["sealed"]["runs"][i]["group"] for i in plan["sealed"]["stop_order"]["2"]][:6] == ["outer"] * 6,
            "[양성] ② 는 바깥 2 점 × 3 배치부터")
        RS = plan["sealed"]["runs"]
        gmn = [i for i in b1 if i.startswith("gmode_nvt_")]
        chk(gmn == ["gmode_nvt_T253.15", "gmode_nvt_T293.15", "gmode_nvt_T333.15"]
            and all(RS[i]["ensemble"] == "langevin_nvt" and RS[i]["eq"] == 5.0 and RS[i]["prod"] == 5.0 and RS[i]["volume"] == "structure"
                    and RS[i]["structure"] == "v0" and RS[i]["supercell"] == [2, 2, 2] for i in gmn)
            and b1.index(gmn[-1]) < b1.index("anneal_c1") and set(GMODE_SOURCES.values()) <= set(b1),
            "[양성] 개정 4 FD Q5: G-mode 부피 고정 NVT 세 런 (253.15 · 293.15 · 333.15 K · DFT V₀ × 8 · 5 + 5 ps) — 담금질 전 · "
            "G-mode 묶음의 런이 다 봉인 목록에 있다")
        ps_ = RS[f"pilot_c1_{_tkey(PILOT_T)}"]
        chk(ps_["eq"] == 20.0 and ps_["prod"] == 120.0 and len(pilot_layout()) == 14001,
            "[양성] 개정 4 FD Q2: 파일럿 333.15 K = 평형 20 + 생산 120 ps (thermo 0 스텝 줄부터 14,001 줄)")
        ce = plan["sealed"]["cost_estimate_gpu_h"]
        chk(abs(ce["gmode_nvt_runs"]["gmode_nvt_T293.15"] - 10.0 / 35.0) < 1e-4 and len(ce["gmode_nvt_runs"]) == 3
            and abs(ce["by_group"]["pilot"] - 140.0 / 35.0) < 1e-4 and abs(ce["by_group"]["stage0"] - (0.5 + 1.5 + 0.2 + 30.0 / 35.0)) < 1e-3
            and abs(ce["total"] - ce["block1"] - ce["block2"]) < 1e-3,
            f"[양성] 비용 어림 (35 ps/h · t_prod 300): 293.15 K NVT 런 {ce['gmode_nvt_runs']['gmode_nvt_T293.15']:.2f} · 파일럿 "
            f"{ce['by_group']['pilot']:.2f} · 0 단계 {ce['by_group']['stage0']:.2f} · ① {ce['block1']:.1f} · 합 {ce['total']:.1f} GPU-h")
        chk(velocity_seed("main_c1_T293.15") == velocity_seed("main_c1_T293.15")
            and velocity_seed("main_c1_T293.15", 2) != velocity_seed("main_c1_T293.15")
            and velocity_seed("main_c2_T293.15") != velocity_seed("main_c1_T293.15"), "[양성] 속도 시드 결정적 · 런 · 시도마다 다르다")
        bad = json.loads(json.dumps(plan))
        bad["sealed"]["cap_gpu_h"] = 900.0
        try:
            verify_plan(bad)
            chk(False, "[음성] 봉인 뒤 상한 바꿈을 못 잡았다")
        except RefuseStart:
            chk(True, "[음성] 봉인 뒤 계획을 바꾸면 시작 거부")
        try:
            resolve_run(plan, "main_c1_T293.15")
            chk(False, "[음성] 결정 없이 주 런을 풀었다")
        except MissingDecision as e:
            chk("G1" in str(e), "[음성] G1 통과 결정 없이는 MD 를 풀지 않는다")
        pl = json.loads(json.dumps(plan))
        add_decision(pl, "g1", True, "selftest")
        try:
            resolve_run(pl, "main_c1_T293.15")
            chk(False, "[음성] 버림 길이 결정 없이 풀었다")
        except MissingDecision:
            chk(True, "[음성] 파일럿 판정 전 (discard · t_prod · 모드 없음) 주 런을 풀지 않는다")
        for k, v in (("discard_ps", 20.0), ("t_prod_ps", 300.0), ("inference_mode", "default")):
            add_decision(pl, k, v, "selftest")
        sp = resolve_run(pl, "main_c1_T293.15")
        chk(sp["eq_ps"] == 20.0 and sp["prod_ps"] == 300.0 and sp["tdamp_fs"] == 200.0 and sp["pdamp_fs"] == 2000.0,
            "[양성] 주 런 설정: 평형 20 · 생산 t_prod · 열욕 100 스텝 (200 fs) · 바로스탯 1000 스텝 (2 ps)")
        s5 = resolve_run(pl, "c5_c1_T353.15_dt1")
        chk(s5["dt_fs"] == 1.0 and s5["tdamp_fs"] == 200.0, "[양성] C5 dt 1 fs · 감쇠 시간 고정 (Q4 · 개정 4 결정)")
        g293 = resolve_run(pl, "gmode_nvt_T293.15")
        chk(g293["eq_ps"] == 5.0 and g293["prod_ps"] == 5.0 and g293["inference_mode"] == "default"
            and abs(estimate_gpu_h(g293, pl) - estimate_gpu_h(resolve_run(pl, "gmode_nvt_T253.15"), pl)) < 1e-12
            and abs(estimate_gpu_h(g293, pl) - 10.0 / 35.0) < 1e-12,
            "[양성] 293.15 K G-mode NVT 런: 5 + 5 ps · 기본 모드 · 잡마다 상한 견적 (10 ps / 35 ps/h) 이 253 · 333 K 런과 같다")
        try:
            resolve_run(pl, "c2_c1_T253.15_Vfix")
            chk(False, "[음성] C2 부피 없이 풀었다")
        except MissingDecision:
            chk(True, "[음성] C2 는 ⟨V⟩_NPT(293 K) 결정 없이 풀지 않는다")
        rows = [{"run_id": "x", "status": "done", "gpu_h": 440.0}]
        chk(cap_check(rows, 9.0, 450)[0] and not cap_check(rows, 11.0, 450)[0], "[음성] 누적 + 견적 > 상한이면 시작 안 함")
        chk(run_state([{"run_id": "r", "status": "g2_fail"}], "r") == ("retry", 2)
            and run_state([{"run_id": "r", "status": "g2_fail", "attempt": 1}, {"run_id": "r", "status": "g2_fail", "attempt": 2}], "r")
            == "missing", "[양성] G2 한 번 → 재시도 · 두 번 → 결측")
        chk(run_state([{"run_id": "r", "status": "done", "attempt": 1}, {"run_id": "r", "status": "g2_fail", "attempt": 1}], "r")
            == ("retry", 2), "[음성] 연장 뒤 G2 실패는 그 시도의 'done' 을 덮는다 → 새 시드로 재시도")
        chk(run_state([{"run_id": "r", "status": "crashed", "attempt": 1}], "r") == "pending", "[양성] 죽은 시도 (crashed) 는 시도로 세지 않는다")

        # ── 환경 지문 · MTK ───────────────────────────────────────────────────────────────────────────────
        fp = collect_fingerprint("harmonic")
        r = tmp / "camp"
        r.mkdir()
        try:
            check_or_init_reference(r, fp, first_job=False)
            chk(False, "[음성] 첫 잡 기준 없이 시작했다")
        except RefuseStart:
            chk(True, "[음성] 첫 잡 기준이 없으면 (밝히지 않으면) 시작 거부")
        check_or_init_reference(r, fp, first_job=True)
        chk(check_or_init_reference(r, dict(fp)) is not None, "[양성] 같은 지문 → 시작")
        for key, val in (("ase", "0.0.1"), ("torch", "9.9"), ("uma_checkpoint_sha256", "0" * 64), ("md_driver_sha256", "f" * 64)):
            fp2 = dict(fp)
            fp2[key] = val
            try:
                check_or_init_reference(r, fp2)
                chk(False, f"[음성] 지문 {key} 불일치를 못 잡았다")
            except RefuseStart:
                chk(True, f"[음성] 지문 {key} 가 첫 잡과 다르면 시작 거부")
        fpu = dict(fp, calc="uma", uma_checkpoint_sha256="1" * 64, torch="2.8", fairchem_core="2.19")
        chk(any("원장" in x for x in fingerprint_problems(fpu, "uma")), "[음성] UMA 체크포인트 해시가 원장과 다르면 문제")
        fpu["uma_checkpoint_sha256"] = ledger_checkpoint_sha()
        fpu["tools_git"] = {"head": "x", "clean": {"a.py": True, "b.py": True}}
        chk(fingerprint_problems(fpu, "uma") == [], "[양성] 원장과 같은 체크포인트 해시 · 커밋된 도구면 문제 없음")
        fpu["tools_git"] = {"head": "x", "clean": {"a.py": True, "b.py": False}}
        chk(any("커밋" in x for x in fingerprint_problems(fpu, "uma")), "[음성] 도구가 커밋된 판이 아니면 (UMA 본 런) 문제")
        chk(all(require_mtk()), "[양성] 이 ASE 에 IsotropicMTKNPT · MTKNPT 가 있다")
        import types
        try:
            require_mtk(types.SimpleNamespace(MTKNPT=object))
            chk(False, "[음성] MTK 클래스 없음을 못 잡았다")
        except RefuseStart:
            chk(True, "[음성] IsotropicMTKNPT 가 없는 판이면 시작 거부 (다른 바로스탯으로 안 바꾼다)")

        # ── ① · ② 조화 상자 MD — 운동 항 · Berendsen ─────────────────────────────────────────────────────
        from ase import Atoms, units
        from ase.md.nptberendsen import NPTBerendsen
        from ase.md.velocitydistribution import MaxwellBoltzmannDistribution, Stationary
        IsoMTK, _ = require_mtk()
        nn, a0 = 3, 3.0
        s0 = np.array(list(itertools.product(range(nn), repeat=3)), float) / nn
        N = len(s0)
        cell = np.eye(3) * a0 * nn
        V0 = float(np.linalg.det(cell))
        kk = rng.uniform(1.0, 3.0, N)
        mm = rng.uniform(20.0, 40.0, N)

        def box():
            at = Atoms("Ar%d" % N, scaled_positions=s0, cell=cell, pbc=True)
            at.set_masses(mm)
            at.calc = harmonic_box_calc(s0, kk, 20.0, V0)
            MaxwellBoltzmannDistribution(at, temperature_K=300.0, rng=np.random.default_rng(5))
            Stationary(at)
            return at

        def series(dyn, at, nsteps, every=2):
            V, Pt, Pp, Ek = [], [], [], []
            for i in range(nsteps):
                dyn.run(1)
                if i % every == 0:
                    st = at.get_stress(include_ideal_gas=False)
                    V.append(at.get_volume())
                    Ek.append(at.get_kinetic_energy())
                    Pp.append(-st[:3].mean() * EV_A3_TO_GPA)
                    Pt.append(Pp[-1] + 2 * Ek[-1] / (3 * V[-1]) * EV_A3_TO_GPA)
            return np.array(V), np.array(Pt), np.array(Pp), np.array(Ek)

        at = box()
        dyn = IsoMTK(at, 4 * units.fs, temperature_K=300.0, pressure_au=0.0, tdamp=100 * units.fs, pdamp=400 * units.fs)
        Vm, Ptm, Ppm, Ekm = series(dyn, at, 2000)
        th = tmp / "thermo_mtk.csv"
        _fake_thermo(th, Vm, Ptm, 300.0, Ekm, 0)
        thd = read_thermo(th)
        chk(pressure_column_problem(thd, N) is None, "[양성] MTK: P_total − P_pot = 2E_kin/(3V) (운동 항 포함)")
        spec_h = {"T_K": 300.0, "ensemble": "npt_mtk_iso", "P_ext_GPa": 0.0}
        g2a = g2_run(thd, None, spec_h)
        chk(g2a["criteria"]["pressure"]["pass"], f"[양성] 총압 게이트 통과 (⟨P_total⟩ − 0 = {g2a['criteria']['pressure']['mean_minus_Pext_GPa']:.3f} GPa)")
        _fake_thermo(th, Vm, Ppm, 300.0, Ekm, 0, P_pot=Ppm)
        thb = read_thermo(th)
        chk(pressure_column_problem(thb, N) is not None, "[음성] ① 운동 항을 뺀 압력을 총압 열에 넣으면 압력 열 검사가 잡는다")
        chk(not g2_run(thb, None, spec_h)["criteria"]["pressure"]["pass"], "[음성] ① 운동 항 뺀 압력 → G2 압력 게이트 실패")
        at = box()
        dyn = NPTBerendsen(at, 4 * units.fs, temperature_K=300.0, pressure_au=0.0, taut=100 * units.fs,
                           taup=400 * units.fs, compressibility_au=1.0 / (20.0 * units.GPa))
        Vb, _, _, _ = series(dyn, at, 1500)
        bb = block_se(Vb)
        Bb = KB_EV * 300.0 * bb["mean"] / bb["var"] * EV_A3_TO_GPA
        Vp, Vmn = V0 * (1 - 0.2 / 20.0), V0 * (1 + 0.2 / 20.0)
        g3b = g3_check(Bb, Vp, 0.01, Vmn, 0.01)
        chk(not g3b["pass"], f"[음성] ② Berendsen 궤적의 B_fluct {Bb:.3g} GPa → G3 실패 (B_resp {g3b['B_resp_GPa']:.1f})")
        Vg = V0 * (1 + _ar1(60000, 0.9, math.sqrt(KB_EV * 300.0 / (20.0 / EV_A3_TO_GPA * V0)), rng))
        bg = block_se(Vg)
        Bg = KB_EV * 300.0 * bg["mean"] / bg["var"] * EV_A3_TO_GPA
        chk(g3_check(Bg, Vp, 0.01, Vmn, 0.01)["pass"], f"[양성] 바른 요동 (B {Bg:.1f} GPa) → G3 통과")
        rec_b = {"spec": {"ensemble": "npt_mtk_iso"}, "dynamics": {"class": "NPTBerendsen"}, "attempt": 1}
        chk(any("§3 ①" in x for x in settings_problems(rec_b, {"run_id": "x", "ensemble": "npt_mtk_iso"})),
            "[음성] ② 설정 대조: Berendsen 동역학 런은 뺀다 (Berendsen 금지 문장)")

        # ── ③ 계단 · 정상성 · G2 의 다른 기준 (가짜 thermo · 프레임) ─────────────────────────────────────────────
        base = _ar1(30000, 0.95, 0.004, rng)
        chk(stationarity(base)["pass"], "[양성] 계단 없는 ln V → 정상성 통과")
        step = base.copy()
        step[15000:] += 0.003
        chk(not stationarity(step)["pass"], "[음성] ③ 부피 계단 (0.3 %) → 정상성 실패")
        nT = 6000
        Vok = 8133.0 * np.exp(_ar1(nT, 0.95, 0.004, rng))
        Ek0 = np.full(nT, 1.5 * 416 * KB_EV * 293.15)
        elem = {f"T_{e}": np.full(nT, 293.15) for e in ("Cl", "Li", "P", "S")}
        sp2 = {"T_K": 293.15, "ensemble": "npt_mtk_iso", "P_ext_GPa": 0.0}
        a8x = aread(str(REPO / "db/structures/comp1_V0_k444.xyz"))
        fr_ok = (np.array(a8x.get_chemical_symbols()), np.repeat(a8x.get_positions()[None], 5, 0),
                 np.repeat(a8x.cell.array[None], 5, 0), np.arange(5))

        def g2_of(V=Vok, T=293.15, el=elem, frames=fr_ok):
            _fake_thermo(th, V, np.zeros(len(V)), T, Ek0[:len(V)], 0, extra=el)
            return g2_run(read_thermo(th), frames, sp2)
        chk(g2_of()["pass"], "[양성] G2 전부 통과 (운동 온도 · 원소별 · 정상성 · 압력 · 골격 · 폭주)")
        Vst = Vok.copy()
        Vst[nT // 2:] *= 1.003
        chk(not g2_of(V=Vst)["criteria"]["stationarity"]["pass"], "[음성] ③ 계단이 든 V(t) → G2 가 잡는다")
        chk(not g2_of(T=300.0)["criteria"]["T_kin"]["pass"], "[음성] G2: ⟨T_kin⟩ 이 설정의 ±1 % 밖 → 실패")
        chk(not g2_of(el=dict(elem, T_Li=np.full(nT, 303.0)))["criteria"]["T_elements"]["pass"],
            "[음성] G2: 원소 하나 (Li) 운동 온도가 ±3 % 밖 → 실패 (등분배)")
        pb = fr_ok[1].copy()
        iS0 = int(np.where(fr_ok[0] == "S")[0][0])
        pb[2:, iS0] += np.array([1.2, 0.0, 0.0])
        chk(not g2_of(frames=(fr_ok[0], pb, fr_ok[2], fr_ok[3]))["criteria"]["framework"]["pass"],
            "[음성] G2: P–S 결합 하나 2.6 Å 밖 (PS₄ < 1.000) → 골격 실패")
        pa = fr_ok[1].copy()
        iA = np.where(np.isin(fr_ok[0], ANIONS))[0]
        pa[:, iA[-1]] += np.array([0.0, 0.0, 1.0])[None, :] * np.array([0.0, 0.0, 2.0, 4.0, 6.0])[:, None]   # 2 Å 씩 (이어 붙일 수 있게)
        chk(not g2_of(frames=(fr_ok[0], pa, fr_ok[2], fr_ok[3]))["criteria"]["framework"]["pass"],
            "[음성] G2: 자유 음이온 하나 6 Å 이동 (음이온 MSD > 1 Å²) → 골격 실패")
        Vb2 = Vok.copy()
        Vb2[-100:] *= 1.2
        chk(not g2_of(V=Vb2)["criteria"]["cell_blowup"]["pass"], "[음성] G2: 셀 폭주 (부피 +20 %) → 실패")

        # ── ⑥ 설정 불일치 ─────────────────────────────────────────────────────────────────────────────────
        spec_s = dict(sp)
        recg = {"spec": {k: spec_s.get(k) for k in SETTINGS_KEYS}, "dynamics": {"class": "IsotropicMTKNPT"},
                "attempt": 1, "velocity_seed": velocity_seed(spec_s["run_id"], 1), "fingerprint": fp,
                "plan_sealed_sha256": spec_s["plan_sealed_sha256"]}
        chk(settings_problems(recg, spec_s, fp) == [], "[양성] 계획과 같은 런 → 설정 문제 없음")
        for k, v in (("inference_mode", "turbo"), ("dt_fs", 1.0), ("pdamp_fs", 1000.0), ("tchain", 1)):
            rr = json.loads(json.dumps(recg))
            rr["spec"][k] = v
            chk(settings_problems(rr, spec_s, fp), f"[음성] ⑥ {k} 가 계획과 다른 런은 뺀다")
        rr = json.loads(json.dumps(recg))
        rr["fingerprint"]["ase"] = "3.28.0"
        chk(any("지문" in x for x in settings_problems(rr, spec_s, fp)), "[음성] ⑥ 판 (지문) 이 첫 잡과 다른 런은 뺀다")
        rr = json.loads(json.dumps(recg))
        rr["velocity_seed"] = 1
        chk(any("속도 시드" in x for x in settings_problems(rr, spec_s, fp)), "[음성] 속도 시드가 규칙과 다른 런은 뺀다")

        # ── ⑦ 파일럿 — ⟨V⟩ 를 찍지 않는다 ───────────────────────────────────────────────────────────────
        pdir = tmp / "pilot"
        pdir.mkdir()
        nP = int((EQ_PS + PILOT_PROD_PS) * 100)
        Vp_ = 8133.123456 * (1 + _ar1(nP, 0.99, 0.0045, rng))
        Ek_ = np.full(nP, 1.5 * 416 * KB_EV * 333.15)
        _fake_thermo(pdir / "thermo.csv", Vp_, np.zeros(nP), 333.15, Ek_, int(EQ_PS * 100))
        pspec = {"run_id": "pilot_c1_T333.15", "T_K": 333.15, "thermo_fs": 10.0, "ensemble": "npt_mtk_iso", "eq_ps": EQ_PS}
        (pdir / "run.json").write_text(json.dumps({"spec": {}, "dynamics": {"class": "IsotropicMTKNPT"}}))
        buf = io.StringIO()
        with redirect_stdout(buf):
            pr = pilot_readout(pdir, pspec)
            print(json.dumps(pr, ensure_ascii=False, default=float))
        vmean = float(np.mean(Vp_[int(EQ_PS * 100):]))
        txt = buf.getvalue()
        chk(not any(k.startswith("V_mean") or k == "V_A3" for k in pr) and f"{vmean:.1f}" not in txt and "8133" not in txt,
            "[음성] ⑦ 파일럿 판독은 ⟨V⟩ 를 찍지 않는다 (열쇠 · 출력 글자)")
        chk(TPROD_MIN <= pr["t_prod_ps"] <= TPROD_MAX and pr["t_prod_ps"] % 100 == 0, f"[양성] t_prod 규칙 → {pr['t_prod_ps']:.0f} ps")
        chk(t_prod_rule(1.0, 0.004)[0] == 200.0 and t_prod_rule(2.0, 0.0048)[0] == 500.0 and t_prod_rule(50.0, 0.01)[0] == 600.0,
            "[양성] t_prod 규칙 값 (τ 1 ps · 0.4 % → 200 · τ 2 · 0.48 % → 500 (카드 §3b 917/3 × 1.5) · 상한 600)")
        nz1 = _ar1(6000, 0.9, 0.001, rng)                 # 이 자리의 난수 쓰임은 개정 3 판과 같은 수 (6,000 점 둘) — 위 파일럿 고정물이 140 ps 로 길어져 흐름 자체는 바뀌었다
        nz2 = _ar1(6000, 0.9, 0.001, rng)
        nz12 = np.r_[nz1, nz2]                            # 버림 20 뒤 파일럿 120 ps (12,000 점 · K 9)
        drift = np.log(8133.0) + np.r_[np.linspace(0.004, 0.0, 2000), np.zeros(10000)] + nz12
        cdr = transient_check(drift, 0.01)
        chk(not cdr["pass"] and cdr["K"] == 9, "[음성] 버림 뒤에도 남은 부피 과도 (첫 20 ps 0.4 % → 0) → '과도 끝' 아님 (K 9)")
        chk(transient_check(nz12, 0.01)["pass"], "[양성] 과도 없는 파일럿 (120 ps) → '과도 끝'")
        c60 = transient_check(nz1, 0.01)
        chk(not c60["pass"] and c60.get("why") == TRANSIENT_SHORT and c60["K"] == 3,
            "[음성] 버림 뒤 60 ps (개정 3 의 100 ps 파일럿 · 버림 40 뒤 길이) → 첫 창 30 + 기준 구간 30 ps · K 3 < 4 → '창이 모자라다'")
        cnan = transient_check(np.r_[nz12[:-1], np.nan], 0.01)
        chk(not cnan["pass"] and str(cnan.get("why", "")).startswith("유한하지 않은"),
            "[음성] ln V 에 NaN 이 있으면 지나지 않는다 (기록이 깨졌다 · '창이 모자라다' 와 다른 까닭)")

        # ── 홉 — 문턱 넘으면 표지 · 2 ps 미만 이탈은 안 센다 ───────────────────────────────────────────────
        a52 = aread(str(REPO / "db/structures/comp1_V0_k444.xyz"))
        a8 = a52.repeat((2, 2, 2))
        sym8 = np.array(a8.get_chemical_symbols())
        sites, info = cage_sites(sym8, a8.get_positions(), a8.cell.array)
        chk(info["n_cages"] == 32, "[양성] comp1 2×2×2 케이지 (이상 틀 4d) 32 개")
        li = np.where(sym8 == "Li")[0]
        T_fr = 40
        pos = np.repeat(a8.get_positions()[None], T_fr, axis=0)
        cells = np.repeat(a8.cell.array[None], T_fr, axis=0)
        ci0 = cage_index(sym8, pos[:1], cells[:1], sites)[0]
        tgt = {}
        for j in range(12):                                   # Li 12 개를 이웃 케이지 자리로 (≥ 2 ps = 4 프레임 이상)
            i = li[j]
            other = np.argsort(np.linalg.norm((((sites - a8.get_scaled_positions()[i]) + 0.5) % 1 - 0.5) @ a8.cell.array, axis=1))
            k = next(x for x in other if x != ci0[j])
            tgt[j] = k
            pos[10:20, i] = sites[k] @ a8.cell.array + np.array([0.3, 0.0, 0.0])
        j_short = 12                                          # 1.5 ps (3 프레임) 만 나갔다 오는 Li
        i = li[j_short]
        k = next(x for x in np.argsort(np.linalg.norm((((sites - a8.get_scaled_positions()[i]) + 0.5) % 1 - 0.5) @ a8.cell.array, axis=1)) if x != ci0[j_short])
        pos[25:28, i] = sites[k] @ a8.cell.array
        pos += rng.normal(0, 0.05, pos.shape)
        hs = hop_stats(cage_index(sym8, pos, cells, sites), FRAME_PS)
        chk(hs["n_hopped_li"] == 12, f"[양성] 지속 이탈 (≥ 2 ps) Li 12 개를 센다 ({hs['n_hopped_li']})")
        chk(hs["n_events"] == 24, f"[양성] 이벤트 = 가고 돌아옴 24 ({hs['n_events']})")
        chk(hop_flag(333.15, hs) == "configuration changed", "[음성] 333 K f_hop 12/192 > 5 % → 'configuration changed' 표지")
        chk(hop_flag(353.15, hs) is None, "[양성] 353 K 문턱 10 % (≤ 19) 안이면 표지 없음")
        chk(hop_flag(333.15, dict(hs, n_hopped_li=9)) is None and hop_flag(333.15, dict(hs, n_hopped_li=10)) is not None,
            "[양성] 333 K 경계: 9/192 표지 없음 · 10/192 표지")
        hs2 = hop_stats(cage_index(sym8, pos[:, :], cells, sites)[:, 12:13], FRAME_PS)
        chk(hs2["n_hopped_li"] == 0, "[음성] 1.5 ps 만 나갔다 온 Li 는 홉이 아니다 (2 ps 규칙)")
        drift_pos = pos + np.linspace(0, 1, T_fr)[:, None, None] * np.array([2.5, 0, 0])   # 골격 · Li 가 같이 2.5 Å 표류
        hs3 = hop_stats(cage_index(sym8, drift_pos, cells, sites), FRAME_PS)
        chk(hs3["n_hopped_li"] == 12, "[양성] 골격 COM 표류를 빼고 센다 (같이 2.5 Å 움직여도 홉 수 그대로)")

        # ── 캠페인 판독: 표지는 빼지 않는다 · 상한 멈춤 · 정본 레지스트리 ──────────────────────────────────────
        def summ(c, T, a=5e-5, hop=None, grp="main", stat=True):
            lnv = math.log(8133.0) + a * (T - T_CENTER) + {"c1": 0.0, "c2": 1e-4, "c3": -1e-4}.get(c, 0.0)
            s = {"run_id": f"main_{c}_{_tkey(T)}", "attempt": 1, "group": grp, "T_K": T, "config_id": c,
                 "config_sha256": c * 4, "usable": True, "excluded": [], "V_mean_A3": math.exp(lnv), "se_lnV": 2e-6,
                 "G2": {"pass": True, "criteria": {"stationarity": {"pass": stat}}}}
            if hop is not None:
                s["hops"] = {"f_hop": hop / 192, "n_hopped_li": hop, "n_li": 192}
                s["hop_flag"] = hop_flag(T, s["hops"])
            return s
        root2 = tmp / "camp2"
        root2.mkdir()
        S = [summ(c, T, hop=(12 if T == 333.15 and c == "c1" else 0)) for c in CONFIGS for T in T_WINDOW]
        rd = campaign_readout(root2, pl, S)
        chk(rd["headline"] is None and any("G6" in x for x in rd["withheld_because"]), "[양성] G6 · G8 없으면 머리값 없음")
        chk("c1" in rd["alpha_by_config"] and any(f.get("flag") == "configuration changed" for f in rd["flags"]),
            "[양성] 홉 문턱 넘은 런은 표지만 · 기울기에서 빼지 않는다 (c1 α 있음)")
        S2 = [summ(c, T, hop=(50 if T == 333.15 and c != "c3" else 0)) for c in CONFIGS for T in T_WINDOW]
        rd2 = campaign_readout(root2, pl, S2)
        chk(any(f.get("flag") == "partially mobile at 333 K" for f in rd2["flags"]), "[음성] 333 K 배치 둘이 f_hop > 20 % → 'partially mobile'")
        S3 = [summ(c, T, stat=not (T == 273.15 and c in ("c1", "c2"))) for c in CONFIGS for T in T_WINDOW]
        rd3 = campaign_readout(root2, pl, S3)
        chk(any("§3 ⑦" in x for x in rd3["withheld_because"]), "[음성] 창 한 온도 정상성이 배치 둘에서 떨어지면 α̅_V 를 내지 않는다")
        def ctl(rid, grp, T, V=8133.0, se=2e-6, P=0.0, Pse=1e-4, B=None):
            return {"run_id": rid, "attempt": 1, "group": grp, "T_K": T, "config_id": "c1", "config_sha256": "c1" * 4,
                    "usable": True, "excluded": [], "V_mean_A3": V, "se_lnV": se, "P_total_mean_GPa": P, "P_total_se_GPa": Pse,
                    "B_T_fluct_GPa": B, "G2": {"pass": True, "criteria": {"stationarity": {"pass": True}}}}
        Bm, aa = 25.0, 5e-5
        S5 = [summ(c, T) for c in CONFIGS for T in T_WINDOW]
        S5[[s_["run_id"] for s_ in S5].index("main_c1_T293.15")]["B_T_fluct_GPa"] = Bm
        S5 += [ctl("c1_c1_T293.15_P+0.20", "C1", T_CENTER, V=8133.0 * (1 - 0.2 / Bm)),
               ctl("c1_c1_T293.15_P-0.20", "C1", T_CENTER, V=8133.0 * (1 + 0.2 / Bm)),
               ctl("c2_c1_T253.15_Vfix", "C2", 253.15, P=-40 * aa * Bm), ctl("c2_c1_T333.15_Vfix", "C2", 333.15, P=40 * aa * Bm),
               ctl("c2_c1_T293.15_Vp1", "C2", T_CENTER, P=-0.01 * Bm), ctl("c2_c1_T293.15_Vm1", "C2", T_CENTER, P=0.01 * Bm)]
        pl5 = json.loads(json.dumps(pl))
        add_decision(pl5, "c2_volume_A3", 8133.0, "selftest")
        rd5 = campaign_readout(root2, pl5, S5)
        chk(rd5["G3"].get("pass") is True and rd5["G6"].get("pass") is True and abs(rd5["G6"]["B_T_NVT_GPa"] - Bm) < 1e-9,
            "[양성] C1 두 런 · C2 네 런이 서로 덮지 않는다 → G3 · G6 계산 (run_id 로 구별)")
        root3 = tmp / "camp3"
        root3.mkdir()
        append_ledger(root3, {"run_id": "g1_eos", "status": "done", "gpu_h": 449.0})
        (root3 / "k1_stop.json").write_text(json.dumps({"why": "cap"}))
        rd4 = campaign_readout(root3, pl, S)
        chk("aggregate" not in rd4 and rd4["headline"] is None and "incomplete_provisional" in rd4
            and "비준 불가" in rd4["incomplete_provisional"]["label"], "[음성] 상한 멈춤 (① 미완) → α̅_V 없음 · '미완결 · 잠정'")
        try:
            canonical_path_guard(REPO / "db/properties/canonical_registry.json")       # 쓰지 않고 가드만 (변이가 진짜 파일을 못 건드리게)
            chk(False, "[음성] 정본 레지스트리 경로를 못 막았다")
        except StopReadout:
            chk(True, "[음성] 정본 레지스트리 경로 (db/properties/canonical_registry.json) 는 막는다")
        try:
            write_provisional(tmp / "canonical_registry.json", rd4)
            chk(False, "[음성] 이름이 canonical_registry.json 인 곳에 썼다")
        except StopReadout:
            chk(True, "[음성] 이름이 canonical_registry.json 이면 어디든 쓰지 않는다 (잠정 기록만)")
        wp = write_provisional(root3 / "k1_readout_provisional.json", rd4)
        chk(json.loads(wp.read_text())["citable"] is False, "[양성] 잠정 기록은 citable false · provisional")

        def flexs(ang=90.0, ab=(20.1, 20.1, 20.1), V=8133.0, stat=True, ps4=1.0):
            return {"cellpar_mean_se": {"a_A": (ab[0], 0.001), "b_A": (ab[1], 0.001), "c_A": (ab[2], 0.001),
                                        "alpha_deg": (ang, 0.05), "beta_deg": (90.0, 0.05), "gamma_deg": (90.0, 0.05)},
                    "V_mean_A3": V, "se_lnV": 1e-4,
                    "G2": {"criteria": {"stationarity": {"pass": stat}, "framework": {"ps4_fraction": ps4}}}}
        iso = {"V_mean_A3": 8133.0, "se_lnV": 1e-4}

        # ── summarize_run — 가짜 런 폴더 (드라이버 꼴) ─────────────────────────────────────────────────────────
        from ase.io import write as awrite
        rdir = tmp / "runs" / "main_c1_T293.15"
        rdir.mkdir(parents=True)
        spr = dict(sp, eq_ps=2.0, prod_ps=40.0)                # 짧게 (시험 시간) — 설정 대조는 같은 spec 끼리
        neq = int(spr["eq_ps"] * 100)
        npr = int(spr["prod_ps"] * 100)
        ntot = neq + 1 + npr                               # 드라이버 꼴: 줄 n = 0, 5, … · n ≤ eq 는 'eq' (n = 0 포함) · 그 뒤 생산
        Vr = 1016.6 * np.exp(_ar1(ntot, 0.95, 0.004, rng))
        _fake_thermo(rdir / "thermo.csv", Vr, np.zeros(ntot), 293.15, np.full(ntot, 1.5 * 52 * KB_EV * 293.15), neq + 1,
                     extra={f"T_{e}": np.full(ntot, 293.15) for e in ("Cl", "Li", "P", "S")})
        awrite(str(rdir / "start.xyz"), a8x, format="extxyz")
        for k_ in range(0, (neq + npr) * 5, 250):
            fr_ = a8x.copy()
            fr_.info = {"step": k_}
            awrite(str(rdir / "traj.xyz"), fr_, format="extxyz", append=True)
        rj = {"run_id": spr["run_id"], "attempt": 1, "spec": {k: spr.get(k) for k in SETTINGS_KEYS},
              "dynamics": {"class": "IsotropicMTKNPT"}, "velocity_seed": velocity_seed(spr["run_id"], 1),
              "fingerprint": fp, "plan_sealed_sha256": spr["plan_sealed_sha256"], "status": "done",
              "config": {"sha256": "abc", "config_id": "c1"}}
        (rdir / "run.json").write_text(json.dumps(rj))
        sr = summarize_run(rdir, spr, fp)
        chk(sr["excluded"] == [] and sr["V_mean_A3"] and sr["tau_V_ps"] and sr["hops"]["n_li"] == 24,
            "[양성] summarize_run: 드라이버 꼴 런 폴더 → 제외 없음 · ⟨V⟩ · τ_V · 홉 (Li 24)")
        rj2 = dict(rj, status="running")
        (rdir / "run.json").write_text(json.dumps(rj2))
        chk(any("done 이 아니다" in x for x in summarize_run(rdir, spr, fp)["excluded"]), "[음성] 끝나지 않은 런 (running) 은 뺀다")
        (rdir / "run.json").write_text(json.dumps(rj))
        chk(any("생산 thermo 줄" in x for x in summarize_run(rdir, dict(spr, prod_ps=spr["prod_ps"] + 1.0), fp)["excluded"]),
            "[음성] 생산 thermo 줄 수가 계획과 다르면 뺀다 (잘린 런 · 다른 길이)")

        (rdir / "run_summary.json").write_text(json.dumps(dict(sr, usable=False, attempt=1)))
        r2d = tmp / "runs" / "main_c1_T293.15__a2"
        r2d.mkdir()
        (r2d / "run_summary.json").write_text(json.dumps(dict(sr, usable=True, attempt=2)))
        (tmp / "runs" / "main_c1_T293.15_other").mkdir()
        chk(usable_run(tmp, "main_c1_T293.15")[0] == r2d, "[양성] 재시도로 통과한 시도 (__a2) 를 고른다 (이름이 비슷한 다른 런은 안 섞는다)")
        (r2d / "run_summary.json").write_text(json.dumps(dict(sr, usable=False, attempt=2)))
        try:
            usable_run(tmp, "main_c1_T293.15")
            chk(False, "[음성] 쓸 수 없는 시도만 있는데 골랐다")
        except SystemExit:
            chk(True, "[음성] 쓸 수 있는 시도가 없으면 그 값을 쓰는 결정을 내리지 않는다")

        # ── 캠페인 머리값 길 (G3 · G6 · G8 · C4 다 있을 때) · G4 · G1 결정 ─────────────────────────────────────
        g8x = {"label": "DFT 응력 대조 해상도 안 (within DFT stress-check resolution)"}
        rd6 = campaign_readout(root2, pl5, S5)
        chk(rd6["headline"] is None and rd6["withheld_because"] and all("G8" in x for x in rd6["withheld_because"]),
            "[음성] G8 만 없으면 그 이유 하나로 머리값 없음")
        rd7 = campaign_readout(root2, pl5, S5, extras={"g8": g8x})
        chk(rd7["headline"] is not None and rd7["headline"]["name"] == "α̅_V" and abs(rd7["headline"]["alpha_bar_V_per_K"] - 5e-5) < 1e-7
            and rd7["headline"]["G8_phrase"] == g8x["label"] and len(rd7["headline"]["tags"]) == 4,
            "[양성] 게이트가 다 지나면 잠정 머리값 (α̅ = 5e-5 · 표지 넷 · G8 문구)")
        fl = ctl("c4_c1_T293.15_full", "C4", T_CENTER)
        fl.update(flexs(ang=92.0))
        fl["usable"] = True
        rd8 = campaign_readout(root2, pl5, S5 + [fl], extras={"g8": g8x})
        chk(rd8["headline"] is not None and "정육면체 계량 불안정" in rd8["headline"]["name"], "[음성] 유연 셀이 넘으면 머리값 이름이 바뀐다")
        S9 = [dict(x, se_lnV=1e-3) if x["group"] == "main" else x for x in S5]
        rd9 = campaign_readout(root2, pl5, S9, extras={"g8": g8x})
        chk(rd9["G4"]["pass"] is False and rd9["extension"]["action"] == "extend" and rd9["headline"] is None,
            "[음성] σ 가 목표를 넘으면 G4 '해상도 부족' · 연장 규칙 발동 · 머리값 없음")
        def wh(rd_, needle):
            return rd_["headline"] is None and any(needle in x for x in rd_["withheld_because"])
        S6 = [dict(x, P_total_mean_GPa=x["P_total_mean_GPa"] * 1.6) if x["run_id"] == "c2_c1_T333.15_Vfix" else x for x in S5]
        chk(wh(campaign_readout(root2, pl5, S6, extras={"g8": g8x}), "G6"), "[음성] 판독: G6 실패 (NVT 길 1.6 배) → 머리값 보류")
        flc = dict(fl)
        flc.update(flexs(ps4=0.99))
        flc["usable"] = True
        chk(wh(campaign_readout(root2, pl5, S5 + [flc], extras={"g8": g8x}), "C4"), "[음성] 판독: C4 파국 (PS₄ 깨짐) → 머리값 보류")
        S7 = S5 + [summ(c, T, grp="outer") for c in CONFIGS for T in T_OUTER]
        c5r = ctl("c5_c1_T353.15_dt1", "C5", 353.15, V=math.exp(math.log(8133.0) + 5e-5 * 60) * 1.001)
        chk(wh(campaign_readout(root2, pl5, S7 + [c5r], extras={"g8": g8x}), "C5"), "[음성] 판독: C5 (dt 1 fs 와 ⟨V⟩ 0.1 % 차) → 머리값 보류")
        chk(campaign_readout(root2, pl5, S7, extras={"g8": g8x})["curvature"]["evaluated"], "[양성] 판독: 7 점이 다 있으면 곡률을 본다")
        S8 = [dict(x, V_mean_A3=x["V_mean_A3"] * (1 + 4e-5)) if (x["T_K"] == 273.15 and x["config_id"] in ("c1", "c2")
              and x["group"] == "main") else x for x in S7]
        chk(wh(campaign_readout(root2, pl5, S8, extras={"g8": g8x}), "불연속"), "[음성] 판독: 7 점 잔차 > 4σ 가 배치 둘 → 불연속 의심 · 보류")
        S10 = [dict(x, V_mean_A3=x["V_mean_A3"] * math.exp(3e-5 * (x["T_K"] - T_CENTER))) if x["config_id"] == "c2"
               and x["group"] == "main" else x for x in S5]
        chk(wh(campaign_readout(root2, pl5, S10, extras={"g8": g8x}), "G5"), "[음성] 판독: 배치 α 가 엇갈리면 (G5) c4 · c5 · 보류")
        S11 = [x for x in S5 if not (x["T_K"] == 273.15 and x["config_id"] in ("c1", "c2") and x["group"] == "main")]
        chk(wh(campaign_readout(root2, pl5, S11, extras={"g8": g8x}), "결측"), "[음성] 판독: 창 한 온도가 배치 둘에서 빠지면 보류 (결측 규칙)")
        chk(wh(campaign_readout(root2, pl5, S5, extras={"g8": g8x, "g1": {"pass": False}}), "G1 실패"),
            "[음성] 판독: G1 실패면 보류 (이 모델로 보고량을 정의하지 않는다)")
        S12 = [x for x in S5 if x.get("config_id") != "c3"]
        chk(wh(campaign_readout(root2, pl5, S12, extras={"g8": g8x}), "배치 2 개"), "[음성] 판독: α_c 가 배치 둘뿐이면 보류 (§9 배치 ≥ 3)")
        pl0 = json.loads(json.dumps(pl5))
        pl0["decisions"] = [d_ for d_ in pl0["decisions"] if d_["key"] != "g1"]
        chk(any("G1" in x for x in campaign_readout(root2, pl0, S5, extras={"g8": g8x})["withheld_because"]),
            "[음성] G1 통과 결정이 없으면 머리값 없음")

        # ── G1 · G-mode · G6 · G7 · C4 · C5 ────────────────────────────────────────────────────────────────
        sc8, dft = eos_scales_from_ledger()
        chk(sc8 == [0.96, 0.97, 0.98, 0.99, 1.0, 1.02, 1.04, 1.06], "[양성] G1 부피 8 점을 원장 data_source 에서 읽는다")
        try:
            parse_eos_scales("v{096,100}")
            chk(False, "[음성] 부피 목록 꼴 오류를 못 잡았다")
        except StopReadout:
            chk(True, "[음성] 부피 목록이 8 개가 아니면 멈춘다")
        sys.path.insert(0, str(REPO / "tools/modelc_v3"))
        import fit_bm_eos
        Vd = np.array(sc8) * dft["V0_A3"]

        def eos_pts(V0s, B0s, Bps):
            E = fit_bm_eos.bm3(Vd, V0s, -1000.0, B0s, Bps)
            return [{"V_A3": float(v), "E_eV": float(e), "converged": True} for v, e in zip(Vd, E)]
        chk(g1_check(eos_pts(dft["V0_A3"] * 1.005, dft["B0_GPa"] * 0.9, dft["B0_prime"] + 1.0))["pass"], "[양성] G1 문턱 안 → 통과")
        chk(g1_check(eos_pts(dft["V0_A3"] * 1.02, dft["B0_GPa"], dft["B0_prime"]))["pass"] is False, "[음성] G1 V₀ 2 % → 실패")
        chk(g1_check(eos_pts(dft["V0_A3"], dft["B0_GPa"] * 0.75, dft["B0_prime"]))["pass"] is False, "[음성] G1 B₀ −25 % → 실패")
        chk(g1_check(eos_pts(dft["V0_A3"], dft["B0_GPa"], dft["B0_prime"] + 2.0))["pass"] is False, "[음성] G1 B′ +2 → 실패")
        pts_nc = eos_pts(dft["V0_A3"], dft["B0_GPa"], dft["B0_prime"])
        pts_nc[3]["converged"] = False
        chk(g1_check(pts_nc)["pass"] is None, "[음성] 이완 미수렴 점이 있으면 G1 판정 불가 (통과로 안 친다)")
        rows_g = [{"group": g, "frame": i, "dP_mode_GPa": 0.001} for g in ("nvt_T253.15", "nvt_T293.15", "nvt_T333.15", "pilot")
                  for i in range(10)]
        chk(gmode_decide(rows_g)["mode"] == "turbo" and set(GMODE_SOURCES) == {"nvt_T253.15", "nvt_T293.15", "nvt_T333.15", "pilot"}
            and GMODE_SOURCES["pilot"] == "pilot_c1_T333.15",
            "[양성] G-mode 문턱 안 → turbo (네 묶음 — NVT 253.15 · 293.15 · 333.15 K + 파일럿 333.15 K · 개정 4 FD Q5)")
        chk(gmode_decide([r for r in rows_g if r["group"] != "nvt_T293.15"])["mode"] is None,
            "[음성] 293.15 K NVT 프레임이 없으면 모드를 정하지 않는다 (개정 4 FD Q5 — 세 온도)")
        rows_g293 = [dict(r, dP_mode_GPa=(0.004 if r["group"] == "nvt_T293.15" else 0.001)) for r in rows_g]
        chk(gmode_decide(rows_g293)["mode"] == "turbo" and gmode_decide(rows_g293)["end_mean_diff_GPa"] == 0.0,
            "[양성] 293.15 K 는 두 끝이 아니다 — 293 묶음 평균이 0.003 달라도 두 끝 (253.15 대 333.15 K) 차는 0 → turbo (판정식 그대로)")
        rows_g293b = [dict(r) for r in rows_g]
        rows_g293b[15]["dP_mode_GPa"] = 0.02                 # 293.15 K 묶음의 프레임 하나
        chk(rows_g293b[15]["group"] == "nvt_T293.15" and gmode_decide(rows_g293b)["mode"] == "default",
            "[음성] 293.15 K 프레임 하나 |ΔP| 0.02 > 0.01 → default (프레임 최대 규칙에 293 이 든다)")
        rows_g2 = [dict(r, dP_mode_GPa=(0.004 if r["group"] == "nvt_T333.15" else 0.001)) for r in rows_g]
        chk(gmode_decide(rows_g2)["mode"] == "default", "[음성] G-mode 두 끝 차 0.003 > 0.002 → default")
        rows_g3 = [dict(r) for r in rows_g]
        rows_g3[5]["dP_mode_GPa"] = 0.02
        chk(gmode_decide(rows_g3)["mode"] == "default", "[음성] G-mode 프레임 하나 |ΔP| 0.02 > 0.01 → default")
        try:
            gmode_decide([dict(r, P_GPa=1.0) for r in rows_g])
            chk(False, "[음성] G-mode 에 P 를 넣었는데 안 막았다")
        except StopReadout:
            chk(True, "[음성] G-mode 판독기에 P · V 열을 넣으면 멈춘다 (ΔP_mode 만)")
        chk(gmode_decide(rows_g[:-1])["mode"] is None, "[음성] 프레임 10 개가 아니면 모드를 정하지 않는다")
        B = 25.0
        aN = 5e-5
        dPdT = aN * B
        g6p = g6_check(aN, 3e-6, 0.0, 1e-4, dPdT * 80, 1e-4, -0.01 * B, 1e-4, 0.01 * B, 1e-4, 8133.0)
        chk(g6p["pass"] and abs(g6p["B_T_NVT_GPa"] - B) < 1e-9, "[양성] G6: NVT 길 α = NPT α → 통과 · B_T = −V∂P/∂V")
        chk(not g6_check(aN * 1.5, 3e-6, 0.0, 1e-4, dPdT * 80, 1e-4, -0.01 * B, 1e-4, 0.01 * B, 1e-4, 8133.0)["pass"],
            "[음성] G6: 두 길이 2σ 밖 → 실패")
        chk(g7_check(0.0, 1e-5, 80 * 5e-5, 1e-5, 5e-5, 3e-6)["pass"], "[양성] G7 크기 일치")
        g7f = g7_check(0.0, 1e-6, 80 * 8e-5, 1e-6, 5e-5, 3e-6)
        chk(not g7f["pass"] and "미수렴" in g7f["label"], "[음성] G7 크기 어긋남 → '크기 미수렴' 표지")
        chk(c5_check(0.0, 1e-5, 1e-5, 1e-5)["pass"] and not c5_check(0.0, 1e-5, 1e-4, 1e-5)["pass"], "[양성·음성] C5 dt 대조 2σ_comb")

        chk(not flex_cell_check(flexs(), iso)["renamed"], "[양성] 유연 셀이 정육면체에 머물면 이름 그대로")
        fx = flex_cell_check(flexs(ang=92.0), iso)
        chk(fx["renamed"] and not fx["headline_withheld"] and "정육면체 계량 불안정" in fx["name"], "[음성] 각 2° → 이름 바꿈 (보고는 한다)")
        chk(not flex_cell_check(dict(flexs(ang=91.55), cellpar_mean_se=dict(flexs()["cellpar_mean_se"], alpha_deg=(91.55, 0.05))),
                                iso)["renamed"], "[양성] 문턱 초과가 2σ 유의가 아니면 넘은 것으로 안 친다")
        chk(flex_cell_check(flexs(ab=(20.1, 20.1, 20.6)), iso)["exceeded"]["axis_anisotropy"], "[음성] 축 비등방 2.5 % → 넘음")
        chk(flex_cell_check(flexs(V=8133.0 * 1.06), iso)["headline_withheld"], "[음성] |ΔV|/V 6 % → 파국 · 머리값 보류")
        chk(flex_cell_check(flexs(ps4=0.99), iso)["headline_withheld"], "[음성] PS₄ 깨짐 → 파국 · 머리값 보류")

        # ── G8 — 겹침 상실 대 편향 실패 ─────────────────────────────────────────────────────────────────────
        def g8tab(sdU, bias, M=20, spacing=5.0, cov=0.0):
            tb = []
            for T in (253.15, 333.15):
                Pu = rng.normal(0.0, 0.05, M)
                dU = rng.normal(0.0, sdU, M) + cov * Pu
                for i in range(M):
                    tb.append({"T_K": T, "t_ps": 20 + spacing * (i + 1), "P_uma_pot_GPa": Pu[i], "U_uma_eV": 0.0,
                               "P_dft_GPa": Pu[i] + 0.1 + (bias * 80 * 25.0 if T == 333.15 else 0.0) + rng.normal(0, 0.002),
                               "U_dft_eV": dU[i]})
            return tb
        r_ok = g8_evaluate(g8tab(0.002, 0.0), 25.0)
        chk(r_ok["label"].startswith("DFT 응력 대조 해상도 안"), f"[양성] G8 작은 차 → 해상도 안 ({r_ok['label']})")
        r_np = g8_evaluate(g8tab(0.2, 0.0), 25.0)
        chk(r_np["label"].startswith("non-perturbative"), "[음성] σ(βΔU) > 2 → 'non-perturbative mismatch (inconclusive)'")
        r_b = g8_evaluate(g8tab(0.002, 3e-5), 25.0)
        chk(r_b["label"].startswith("G8 fail") and r_b["label"] != r_np["label"], "[음성] 겹침 유지 · |δα| > 1e-5 → 'G8 fail (UMA bias)' (다른 이름표)")
        r_c = g8_evaluate(g8tab(0.002, 0.0, cov=0.05), 25.0)
        chk(abs(r_c["per_T"]["T253.15"]["cov_term_GPa"]) > 0 and r_c["delta_alpha"] != r_c["delta_alpha_no_cov"],
            "[양성] 공분산 항을 따로 · 합쳐 적는다")
        chk(g8_evaluate(g8tab(0.002, 0.0, M=19), 25.0)["label"] is None, "[음성] 온도당 스냅숏 < 20 → 판정 안 함")
        chk(g8_evaluate(g8tab(0.002, 0.0, spacing=3.0), 25.0)["label"] is None, "[음성] 스냅숏 간격 < 4 ps → 판정 안 함")
        chk(g8_evaluate(g8tab(0.002, 0.0, spacing=5.0), 25.0, tau_V_by_T={253.15: 3.0, 333.15: 3.0})["label"] is None,
            "[음성] 간격 < 2τ_V → 판정 안 함")
        t1 = g8tab(0.002, 0.0)
        chk(g8_evaluate(t1, 25.0)["sigma_boot"] == g8_evaluate(t1, 25.0)["sigma_boot"], "[양성] 부트스트랩 시드 고정 → 재현")
        gr = g8_grid(20.0, 200.0, 1.0, 20)
        chk(gr["spacing_ps"] == 5.0 and len(gr["times_ps"]) == 20 and set(gr["probe_times_ps"]) <= set(gr["times_ps"]),
            "[양성] G8 격자 5 ps · M = 20 · 탐침 5 장이 집합 안")
        chk(g8_grid(20.0, 200.0, 4.0, 40)["enough"] is False, "[음성] 2τ_V 8 ps 면 200 ps 에 40 장이 안 나온다 → 모자람")
        chk(g8_choose_M({253.15: [0, 0.001, -0.001, 0.0005, 0], 333.15: [0] * 5}) == 20
            and g8_choose_M({253.15: [0, 0.05, -0.05, 0.025, 0], 333.15: [0] * 5}) == 40, "[양성] 탐침 산포로 M 20 · 40 고르기")
        tmpl = (REPO / "runs/static_ab/a/scf.in").read_text()
        a_sn = a52.copy()
        a_sn.positions += rng.normal(0, 0.1, a_sn.positions.shape)
        txt_in = g8_dft_input(tmpl, a_sn, "k1g8_x")
        chk(_settings_part(txt_in) == _settings_part(tmpl), "[양성] G8 DFT 입력 = 승계 템플릿 (구조 · prefix 만 바뀜)")
        chk(_settings_part(txt_in.replace("conv_thr     = 1.0d-9", "conv_thr     = 1.0d-8")) != _settings_part(tmpl),
            "[음성] 설정 한 줄이라도 바뀌면 템플릿과 다르다 (점마다 다른 설정 금지)")

        # ── G8 표 — QE 출력 (가짜) + 같은 좌표 · 같은 설정 ───────────────────────────────────────────────────────
        def qe_out(E_ry, P_kbar, n, conv=True):
            f = "\n".join(f"     atom {i + 1:4d} type  1   force =     0.00000000    0.00000000    0.00000000" for i in range(n))
            rows3 = "".join("   0.0 0.0 0.0  " + " ".join(f"{(P_kbar if i == k else 0.0):10.2f}" for k in range(3)) + "\n"
                            for i in range(3))
            return ("     Program PWSCF v.7.4.1 starts on  1Dec2026\n"
                    f"!    total energy              =   {E_ry:.8f} Ry\n"
                    + ("     convergence has been achieved in  12 iterations\n" if conv else "")
                    + "     Forces acting on atoms (cartesian axes, Ry/au):\n\n" + f + "\n\n"
                    + f"     total   stress  (Ry/bohr**3)                   (kbar)     P=  {P_kbar:12.2f}\n" + rows3
                    + "\n     JOB DONE.\n")
        g8d = tmp / "g8"
        rows_u, dirs = [], []
        for i in range(3):
            w = g8d / f"p{i}"
            w.mkdir(parents=True)
            an = a52.copy()
            an.positions += rng.normal(0, 0.05, an.positions.shape)
            (w / "scf.in").write_text(g8_dft_input(tmpl, an, f"p{i}"))
            (w / "scf.out").write_text(qe_out(-1000.0 - i, -10.0 * (i + 1), len(an)))
            rows_u.append({"T_K": 253.15, "t_ps": 25.0 + 5 * i, "step": 12500 + 2500 * i, "P_pot_GPa": -0.5, "E_pot_eV": -13900.0,
                           "positions": an.get_positions().tolist(), "cell": an.cell.array.tolist()})
            dirs.append(w)
        tb = g8_table(rows_u, dirs, tmpl)
        chk(len(tb) == 3 and abs(tb[1]["P_dft_GPa"] - (-2.0)) < 1e-9 and abs(tb[1]["U_dft_eV"] - (-1001.0 * 13.605693122994)) < 1e-6,
            "[양성] G8 표: QE 에너지 · 압력 (kbar → GPa) 과 UMA 행을 같은 점끼리 묶는다")
        bad_rows = json.loads(json.dumps(rows_u))
        bad_rows[2]["positions"][0][0] += 0.01
        try:
            g8_table(bad_rows, dirs, tmpl)
            chk(False, "[음성] 좌표 다른 점을 못 잡았다")
        except StopReadout:
            chk(True, "[음성] G8: DFT 좌표가 UMA 스냅숏과 다르면 멈춘다 (같은 좌표끼리)")
        (dirs[1] / "scf.in").write_text((dirs[1] / "scf.in").read_text().replace("degauss     = 0.01", "degauss     = 0.02"))
        try:
            g8_table(rows_u, dirs, tmpl)
            chk(False, "[음성] 설정 다른 점을 못 잡았다")
        except StopReadout:
            chk(True, "[음성] G8: 한 점이라도 설정이 다르면 멈춘다 (점마다 다른 설정 금지)")
        (dirs[1] / "scf.in").write_text((dirs[1] / "scf.in").read_text().replace("degauss     = 0.02", "degauss     = 0.01"))
        (dirs[0] / "scf.out").write_text(qe_out(-1000.0, -10.0, len(a52), conv=False))
        try:
            g8_table(rows_u, dirs, tmpl)
            chk(False, "[음성] 미수렴 SCF 를 못 잡았다")
        except StopReadout:
            chk(True, "[음성] G8: SCF 미수렴 점이 있으면 멈춘다 (다른 설정으로 전부 다시 봉인)")

        # ── G9 — 아는 γ · 허수 모드 규칙 ──────────────────────────────────────────────────────────────────────
        nat = 4
        syms = ["Li", "Li", "S", "S"]
        lam0 = np.array([0.0, 0.0, 0.0] + list(np.linspace(0.02, 0.2, 3 * nat - 3)))
        gam_true = np.array([0, 0, 0] + list(np.linspace(0.5, 2.5, 3 * nat - 3)))
        Q, _ = np.linalg.qr(rng.normal(size=(3 * nat, 3 * nat)))

        def Dv(s, lam=lam0):
            return Q @ np.diag(lam * s ** (-2 * gam_true)) @ Q.T
        Vv = 100.0
        g9 = g9_evaluate([Dv(0.99)], [Dv(1.0)], [Dv(1.01)], [np.zeros(3)], Vv, syms)
        nu = np.sqrt(lam0[3:]) * THZ_PER_SQRT_EV_A2_AMU
        x = H_EV_PER_THZ * nu / (KB_EV * 253.15)
        cv = x ** 2 * np.exp(x) / np.expm1(x) ** 2
        R_true = (gam_true[3:] * cv).sum() / gam_true[3:].sum()
        chk(g9["defined"] and abs(g9["R"]["T253.15"] - R_true) < 2e-3, f"[양성] G9 아는 γ 에서 R(253) = {g9['R']['T253.15']:.4f} (참 {R_true:.4f})")
        lam_i = lam0.copy()
        lam_i[5] = -0.01
        g9i = g9_evaluate([Dv(0.99, lam_i)], [Dv(1.0, lam_i)], [Dv(1.01, lam_i)], [np.zeros(3)], Vv, ["Li"] * nat)
        chk(not g9i["defined"] and g9i["n_framework_imag"] == 0 and g9i["imag_fraction"] > 0.01,
            "[음성] 허수 모드 비율 > 1 % → R(T) 미정의 (Li 만의 모드 — 골격 규칙이 아니라 비율 규칙이 막는다)")
        big = 51
        lamb = np.array([0, 0, 0] + list(np.linspace(0.02, 0.2, 3 * big - 3)))
        lamb[10] = -0.002
        Qb, _ = np.linalg.qr(rng.normal(size=(3 * big, 3 * big)))
        Db = Qb @ np.diag(lamb) @ Qb.T
        g9f = g9_evaluate([Db], [Db], [Db], [np.zeros(3)], Vv, ["S"] * big)
        chk(not g9f["defined"] and g9f["n_framework_imag"] == 1 and g9f["imag_fraction"] < 0.01,
            "[음성] 허수 비율 < 1 % 여도 골격 (S) 허수 모드가 있으면 R 미정의")
        g9l = g9_evaluate([Db], [Db], [Db], [np.zeros(3)], Vv, ["Li"] * big)
        chk(g9l["defined"] or g9l["R"] is None, "[양성] Li 만의 허수 모드 하나 (< 1 %) 는 R 을 막지 않는다")
        g9c = g9_evaluate([Dv(0.99, lam0 * 50)], [Dv(1.0, lam0 * 50)], [Dv(1.01, lam0 * 50)], [np.zeros(3)], Vv, syms)
        chk(g9c["cold_caveat"] is not None, "[양성] 높은 주파수 (R(253) < 0.9) → 차가운 끝 과대평가 한 줄")
        # ── 개정 3 · 개정 4 (2026-12-01) — 결정 23 · 원장 · 카드 결속 · Q14 · FD 과도 판정 · 합성 문 (난수는 따로 — 위 시험의 난수 흐름을 안 바꾼다) ──
        dec, pend = open_choices_split()
        chk(sorted(int(re.match(r"Q(\d+)_", k).group(1)) for k in dec) == list(range(1, 24)) and pend == [],
            "[양성] 개정 3 · 4: 열린 선택 23 개 모두 결정 (개정 3 여덟 · 개정 4 열다섯) · 미정 0")
        chk(rd5["open_choices_pending"] == [] and set(rd5["open_choices_decided"]) == set(dec),
            "[양성] 판독 기록: '미정' 칸은 남지만 비었다 · 결정 23 이 다 실린다")
        chk(decision_binding_problem() is None and decisions_binding_problems() == [],
            "[양성] 원장: 본 결정 · 개정 3 · 개정 4 가 하나씩 · 이 카드 · active · 개정은 본 결정을 amends 로")
        chk(decision_binding_problem("D-2026-12-01-space-k1-alpha-t") is not None, "[음성] 옛 줄인 id 는 원장에 없다 → 결속 문제")
        led0 = json.loads((REPO / "db/governance/decisions.json").read_text())
        mini = {"decisions": [json.loads(json.dumps(e)) for e in led0["decisions"] if e.get("id") in (DECISION_ID,) + AMEND_DECISIONS]}
        chk(len(mini["decisions"]) == 3 and decisions_binding_problems(mini) == [], "[양성] 원장의 결정 셋만 떼어 낸 시험 원장도 결속 맞음")

        def led_with(**chg):
            m_ = json.loads(json.dumps(mini))
            for e_ in m_["decisions"]:
                if e_["id"] == AMEND4_DECISION_ID:
                    e_.update(chg)
            return m_
        chk(any("'proposed'" in x for x in decisions_binding_problems(led_with(decision_state="proposed"))),
            "[음성] 개정 4 결정이 proposed (비준 전) 면 결속 문제")
        chk(any("amends" in x for x in decisions_binding_problems(led_with(amends=["D-x"]))),
            "[음성] 개정 4 결정의 amends 에 본 결정이 없으면 결속 문제 (이 카드의 개정이 아니다)")
        mini_no4 = {"decisions": [e_ for e_ in mini["decisions"] if e_["id"] != AMEND4_DECISION_ID]}
        chk(any(AMEND4_DECISION_ID in x and "0 개" in x for x in decisions_binding_problems(mini_no4)),
            "[음성] 원장에 개정 4 결정이 없으면 결속 문제")
        chk(card_amend_problem() is None,
            "[양성] 카드 개정 3 ∪ 4 의 Q 집합 = 도구 결정 Q 집합 · 미정 0 · 개정 4 값 · 까닭 글자 그대로 · FD 규칙 글자 핀")
        oc2 = json.loads(json.dumps(OPEN_CHOICES))
        oc2["Q4_c5_damping"]["status"] = "미정"
        chk("미정" in (card_amend_problem(oc2) or ""), "[음성] 미정이 하나라도 남으면 결속 문제 (결과 뒤 손잡이 · 개정 4 FD Q6)")
        oc3 = json.loads(json.dumps(OPEN_CHOICES))
        oc3["Q24_new_choice"] = {"value": 1, "status": "결정", "by": DECIDED_BY4, "why": "x"}
        chk(card_amend_problem(oc3) is not None, "[음성] 도구가 카드 (개정 3 · 4) 에 없는 Q 를 결정으로 적으면 결속 문제")
        oc4 = json.loads(json.dumps(OPEN_CHOICES))
        oc4["Q6_c6_temperatures"]["value"] = [253.15, 353.15]
        chk("Q6" in (card_amend_problem(oc4) or ""), "[음성] 개정 4 칸의 값과 도구 값이 다르면 (권고 그대로가 아니면) 결속 문제")
        card = json.loads((REPO / CARD_REL).read_text())

        def card_with(key, text=None, replace=None):
            c_ = json.loads(json.dumps(card))
            blk = c_[CARD_AMEND4_KEY]
            blk[key] = text if replace is None else blk[key].replace(*replace)
            p_ = tmp / f"card_{len(list(tmp.glob('card_*.json')))}.json"
            p_.write_text(json.dumps(c_, ensure_ascii=False))
            return p_
        chk(card_amend_problem(card_path=card_with("FD_Q24_새_규칙 (시험)", "규칙 키 — Q 결정이 아니다")) is None,
            "[양성] 개정 4 의 'FD_…' 규칙 키 (FD_Q24_…) 는 Q 결정으로 세지 않는다")
        chk("둘 다" in (card_amend_problem(card_path=card_with("Q1_G8_이름표 (시험)", "결정 — 두 번")) or ""),
            "[음성] 개정 3 · 4 가 같은 Q (Q1) 를 둘 다 정하면 결속 문제")
        kfd = "FD_Q1_Q2_과도_판정_통계 (개정 3 Q23 을 덮는다)"
        chk("W = 30 ps" in (card_amend_problem(card_path=card_with(kfd, replace=("(W = 30 ps)", "(W = 20 ps)"))) or ""),
            "[음성] FD 규칙 글자 (W = 30 ps) 가 도구 상수와 갈라지면 결속 문제 (글자 핀)")
        chk("293.15" in (card_amend_problem(card_path=card_with("FD_Q5_G-mode_세_온도 (§4 G-mode 프레임 온도를 덮는다)",
                                                                replace=("253.15 · 293.15 · 333.15 K", "253.15 · 333.15 K"))) or ""),
            "[음성] FD G-mode 세 온도 글자가 도구 (GMODE_NVT_T) 와 갈라지면 결속 문제 (글자 핀)")
        a2 = json.dumps({k: v for k, v in card.items() if k.startswith("⏩_개정_2")}, ensure_ascii=False)
        g8txt = card["4_검증_게이트_결과_보기_전에_정한다"]["G8_UMA_동적"]
        rng14 = np.random.default_rng(14)

        def g8tab2(noise):
            tb = []
            for T in (253.15, 333.15):
                Pu = rng14.normal(0.0, 0.05, 20)
                for i in range(20):
                    tb.append({"T_K": T, "t_ps": 25.0 + 5 * i, "P_uma_pot_GPa": Pu[i], "U_uma_eV": 0.0,
                               "P_dft_GPa": Pu[i] + 0.1 + rng14.normal(0, noise), "U_dft_eV": rng14.normal(0, 0.002)})
            return tb
        r_ins = g8_evaluate(g8tab2(0.05), 25.0)
        chk(r_ins["label"] == "DFT 대조 해상도 부족", f"[양성] G8 산포가 크면 '해상도 부족' ({r_ins['label']})")
        chk(all(f"'{x}'" in a2 for x in (r_np["label"], r_b["label"]))
            and all(f"'{x}'" in g8txt for x in (r_ok["label"], r_ins["label"])),
            "[양성] Q1: G8 이름표 넷이 카드 문구와 글자 그대로 (개정 2 둘 · §4 G8 원문 둘)")
        q14txt = card[CARD_AMEND3_KEY]["Q14_도구_읽기"]
        chk(f"'{CAMPAIGN_STOP_LABEL}'" in q14txt and "캠페인 전체 멈춤" in q14txt,
            "[양성] Q14: 멈춤 기록 문구가 카드 Q14_도구_읽기 와 글자 그대로 ('campaign stopped — …')")

        def layout(T_end, short=0):                     # 드라이버 thermo 꼴 — 0 스텝 줄부터 10 fs 마다 끝 스텝까지 (short = 끝에서 모자란 줄)
            return np.arange(int(round(T_end / 0.01)) + 1 - short) * 0.01
        tq = layout(EQ_PS + PILOT_PROD_PS)               # 파일럿 20 + 120 ps = 14,001 줄 (개정 4 FD Q2)
        nW = int(round(TRANSIENT_WINDOW_PS / 0.01))
        chk(len(tq) == 14001 and np.array_equal(tq, pilot_layout()), "[양성] 파일럿 시각 = 드라이버 thermo 꼴 (0 스텝 줄부터 14,001 줄)")

        def settled(copy_from=None):
            """정상 궤적 (AR1 · σ 0.1 %) — copy_from = t0 이면 t > t0 의 첫 창 (W) 을 끝 창의 잡음으로 바꾼다 (두 창 평균이 같다 · Δ = 0)."""
            x = np.full(len(tq), np.log(8133.0)) + _ar1(len(tq), 0.9, 0.001, rng14)
            if copy_from is not None:
                j = int(np.searchsorted(tq, copy_from + 1e-9))
                x[j:j + nW] = x[-nW:]
            return x
        # FD Q1 — 첫 창 대 끝 창 · 잣대 = 기준 구간 [D + W, 끝] 의 10 ps 고정 블록 (끝에 맞춤) · t_{0.975, K−1}·√2·SE_W
        xb = settled(copy_from=EQ_PS)
        xa = xb[tq > EQ_PS + 1e-9]
        cb = transient_check(xa, 0.01)
        bm_ = xa[nW:].reshape(9, 1000).mean(axis=1)
        se_ref_ = float(bm_.std(ddof=1)) / 3.0
        chk(cb["pass"] and cb["d_lnV"] == 0.0 and cb["K"] == 9 and cb["nu"] == 8 and cb["n_dropped_leading"] == 0
            and abs(cb["t_q"] - 2.306004) < 1e-6 and cb["se_ref"] == se_ref_ and abs(cb["se_W"] - se_ref_ * math.sqrt(3.0)) < 1e-15,
            "[양성] FD Q1: 정상 궤적 (두 창 평균 같음) → 지남 · 기준 구간 [50, 140] ps K 9 · ν 8 · t 2.306 · "
            "SE_ref = sd(블록 평균 9, ddof 1)/√9 · SE_W = SE_ref·√(9·10/30)")
        rem = np.r_[xa[:nW], np.full(500, xa[nW] + 0.01), xa[nW:]]    # 기준 구간 앞에 5 ps (500 점) 덧붙임 — 블록 밖 앞 나머지
        crm = transient_check(rem, 0.01)
        chk(crm["K"] == 9 and crm["n_dropped_leading"] == 500 and crm["se_ref"] == cb["se_ref"] and crm["d_lnV"] == cb["d_lnV"],
            "[양성] FD Q1: 기준 구간이 블록에 안 맞으면 끝에 맞춰 자르고 앞 나머지 (500 점 · 0.01 튐) 를 버린다 (블록이 안 본다)")
        jb = int(np.searchsorted(tq, EQ_PS + 1e-9))

        def shifted(c):
            y = xb.copy()
            y[jb:jb + nW] += c * cb["se_W"]
            return transient_check(y[tq > EQ_PS + 1e-9], 0.01)
        b_in, b_out = shifted(3.23), shifted(3.29)
        chk(b_in["pass"] and abs(b_in["nse"] - 3.23) < 1e-6,
            "[양성] FD Q1: |Δ| = 3.23 SE_W → 지남 (문턱 t_{0.975, 8}·√2 = 3.26 SE_W · 정규 2·√2 = 2.83 이나 ν = K (3.20) 면 떨어졌을 것)")
        chk(not b_out["pass"] and abs(b_out["nse"] - 3.29) < 1e-6, "[음성] FD Q1: |Δ| = 3.29 SE_W → 떨어짐 (문턱 3.26 SE_W)")

        def ramp15(seed):                                # 개정 3 때의 합성 시험 그대로 (시드 0–29 · 30 ps 까지 남는 1.5 % 경사 · φ 0.9)
            return (np.log(8133.0) + _ar1(len(tq), 0.9, 0.001, np.random.default_rng(seed))
                    + 0.015 * np.clip(30.0 - tq, 0.0, None) / 30.0)
        v15 = [transient_rule(tq, ramp15(sd), 0.01)["verdict"] for sd in range(30)]
        n15 = {k_: v15.count(k_) for k_ in ("pass", "pass_after_doubling", "campaign_stop")}
        chk(n15["pass"] <= 3, f"[음성] FD 합성 문 ②: 30 ps 까지 남는 1.5 % 경사 과도 (140 ps 파일럿) → 첫 판정 통과 {n15['pass']}/30 · "
                              f"두 번째 통과 {n15['pass_after_doubling']} · 멈춤 {n15['campaign_stop']} (3 이하여야)")
        chk(n15 == {"pass": 0, "pass_after_doubling": 28, "campaign_stop": 2},
            "[양성] 처분표 재현 (claude_FD_reconcile V2 · 경사 30 번 · 같은 시드): 첫 통과 0 · 둘째 통과 28 · 멈춤 2")
        # 파일럿 길이 (개정 4 FD Q2) — 두 번째 판정 (버림 40 ps) 에도 창 둘 + 기준 구간 K ≥ 4

        def second_check(tt):                            # 정상 궤적 · 버림 40 뒤 첫 창 = 끝 창 잡음 (창만 되면 확실히 지난다)
            x = np.full(len(tt), np.log(8133.0)) + _ar1(len(tt), 0.9, 0.001, rng14)
            j = np.flatnonzero(tt > EQ_PS * TRANSIENT_FACTOR + 1e-9)
            if len(j) >= 2 * nW:
                x[j[0]:j[0] + nW] = x[-nW:]
            return transient_check(x[j], 0.01), len(j)
        (cn0, pn0), (co0, po0) = second_check(layout(EQ_PS + PILOT_PROD_PS)), second_check(layout(100.0))
        chk(pn0 == 10000 and cn0["pass"] and cn0["K"] == 7 and cn0["nu"] == 6 and abs(cn0["t_q"] - 2.446912) < 1e-6
            and po0 == 6000 and not co0["pass"] and co0.get("why") == TRANSIENT_SHORT and co0["K"] == 3
            and pilot_margin_problem() is None and pilot_margin_problem(prod_ps=80.0) is not None,
            "[양성 · 음성] 파일럿 20 + 120 ps: 버림 40 뒤 10,000 점 → 기준 구간 [70, 140] ps K 7 · ν 6 · 지남 · 개정 3 의 20 + 80 ps 는 "
            "6,000 점 → K 3 → '창이 모자라다' (봉인 전 여유 검사가 막는다)")
        (cn1, pn1), (co1, po1) = second_check(layout(EQ_PS + PILOT_PROD_PS, short=1)), second_check(layout(100.0, short=1))
        chk(cn1["pass"] and pn1 == 9999 and cn1["K"] == 6 and cn1["n_dropped_leading"] == 999 and not co1["pass"]
            and co1.get("why") == TRANSIENT_SHORT and po1 == 5999,
            "[양성 · 음성] thermo 끝 줄 하나 모자람: 140 ps 파일럿 → 9,999 점 · 끝에 맞춘 블록 K 6 (앞 999 점 버림) · 지남 · "
            "100 ps 파일럿 → 5,999 점 → '창이 모자라다'")
        chk(pilot_margin_problem(prod_ps=90.0) is None and pilot_margin_problem(prod_ps=89.99) is not None,
            "[양성 · 음성] 파일럿 여유 경계: 20 + 90 ps → 버림 40 뒤 K 4 (지남) · 20 + 89.99 ps → K 3 (막음)")
        # 합성 문 (개정 4 FD_합성_문 · 봉인 전) — 봉인이 부르는 그 함수
        sg = synthetic_gate()
        chk(sg["pass"] and sg["noise"]["n_trials"] == 1000 and sg["noise"]["tau_V_ps"] == 2.0 and sg["noise"]["stop_frac"] <= 0.03
            and sg["ramp"]["counts"] == n15 and sg["n_lines"] == 14001 and sg["noise"]["seed"] == synthetic_seed(),
            f"[양성] 개정 4 합성 문: {synthetic_gate_line(sg)} · {sg['runtime_s']:.2f} s")
        chk(abs(ar1_phi(2.0, 0.01) - 399.0 / 401.0) < 1e-15 and abs(ar1_phi(0.1, 0.01) - 19.0 / 21.0) < 1e-15,
            "[양성] 합성 문 잡음: φ = (2τ/Δt − 1)/(2τ/Δt + 1) (τ_V 2 ps → 399/401)")
        _g = globals()
        _old_B = _g["TRANSIENT_BLOCK_PS"]
        _g["TRANSIENT_BLOCK_PS"] = 2.0                   # 블록 2 ps (< 4 τ_V) — 짧은 블록이면 SE 가 작아 거짓 멈춤이 는다
        try:
            sgb = synthetic_gate()
        finally:
            _g["TRANSIENT_BLOCK_PS"] = _old_B
        chk(not sgb["pass"] and not sgb["noise"]["pass"],
            f"[음성] 합성 문 ①: 기준 구간 블록 2 ps 판정이면 τ_V 2 ps 거짓 멈춤 {100 * sgb['noise']['stop_frac']:.1f} % > 3 % → 못 지난다 (빈 문이 아니다)")
        _old_rr = SYNTH_GATE["ramp_rel"]
        SYNTH_GATE["ramp_rel"] = 0.0                     # 경사 없음 — 첫 판정 통과가 많아 문 ② 가 막아야 한다
        try:
            sgr = synthetic_gate()
        finally:
            SYNTH_GATE["ramp_rel"] = _old_rr
        chk(not sgr["pass"] and not sgr["ramp"]["pass"] and sgr["ramp"]["counts"]["pass"] > 3,
            f"[음성] 합성 문 ②: 경사가 없으면 첫 판정 통과 {sgr['ramp']['counts']['pass']}/30 > 3 → 못 지난다 (경사 검출 문이 빈 문이 아니다)")
        # τ̂_V 기록 (개정 4 FD Q1 — 기록만 · B 를 안 바꾼다)
        chk(TRANSIENT_TAU_FLAG_PS == 2.5 and transient_tau_flag(2.4) is None and transient_tau_flag(2.6) is not None
            and transient_tau_flag(None) is None, "[양성 · 음성] τ̂_V 기록 문턱 = B/4 = 2.5 ps (2.4 → 없음 · 2.6 → 기록)")

        def q14_series(kind):                            # 규칙 논리 시험은 잡음 없이 (판정 결과가 난수에 안 기댄다)
            base = np.full(len(tq), np.log(8133.0))
            if kind == "step40":                         # 40 ps 까지 0.2 % 높았다가 끝나는 과도 (창 안은 평평 — 첫 판정이 확실히 잡는다)
                return base + 0.002 * (tq < 40.0)
            if kind == "ramp_all":                       # 파일럿 끝까지 가는 과도
                return base + 0.006 * (tq[-1] - tq) / tq[-1]
            return base
        q0 = transient_rule(tq, q14_series("none"), 0.01)
        chk(q0["verdict"] == "pass" and q0["discard_ps"] == 20.0 and len(q0["checks"]) == 1, "[양성] Q14: 과도 없음 → 버림 20 ps 그대로 (판정 한 번)")
        q1 = transient_rule(tq, q14_series("step40"), 0.01)
        chk(q1["verdict"] == "pass_after_doubling" and q1["discard_ps"] == 40.0 and len(q1["checks"]) == 2
            and not q1["checks"][0]["pass"], "[양성] Q14: 40 ps 까지 남는 과도 → 첫 판정 실패 · 버림 두 배 (40 ps) 뒤 통과")
        q2 = transient_rule(tq, q14_series("ramp_all"), 0.01)
        chk(q2["verdict"] == "campaign_stop" and q2["discard_ps"] == 40.0 and [c_["discard_ps"] for c_ in q2["checks"]] == [20.0, 40.0]
            and not q2["pass"] and q2["label"] == CAMPAIGN_STOP_LABEL and q2["next"] == CAMPAIGN_STOP_NEXT,
            "[음성] Q14: 끝까지 가는 과도 → 버림 20 · 40 ps 두 번 다 실패 → 캠페인 멈춤 (세 번째 판정 · 더 늘리기 없음)")
        thermo_args = (np.zeros(len(tq)), 333.15, np.full(len(tq), 1.5 * 416 * KB_EV * 333.15), 2001)
        pdir2 = tmp / "pilot2"
        pdir2.mkdir()
        lnv2 = settled(copy_from=40.0) + 0.002 * (tq < 40.0)    # 40 ps 까지 과도 · 버림 40 뒤 두 창 평균 같음 (두 번째 판정이 확실히 지난다)
        _fake_thermo(pdir2 / "thermo.csv", np.exp(lnv2), *thermo_args)
        (pdir2 / "run.json").write_text(json.dumps({"spec": {}, "dynamics": {"class": "IsotropicMTKNPT"}, "throughput_ps_per_h": 12.5}))
        pr2 = pilot_readout(pdir2, pspec)
        b40 = block_se(np.exp(lnv2)[tq > 40.0 + 1e-9])
        chk(pr2["transient"]["verdict"] == "pass_after_doubling"
            and abs(pr2["sigma_V_rel"] - math.sqrt(b40["var"]) / b40["mean"]) < 1e-12,
            "[양성] Q14: 파일럿 판독은 버림이 두 배가 되면 τ_V · σ_V 를 40 ps 뒤 구간에서 잰다")
        pl14 = json.loads(json.dumps(pl))
        n14 = len(pl14["decisions"])
        k14 = pilot_apply(pl14, dict(pr2, settings_problems=[]), pdir2)
        chk(k14 == ["throughput_ps_per_h_416", "t_prod_ps", "discard_ps"] == [x["key"] for x in pl14["decisions"][n14:]]
            and latest_decision(pl14, "discard_ps") == 40.0 and campaign_stop_record(pl14) is None
            and resolve_run(pl14, "main_c1_T333.15")["eq_ps"] == 40.0 and resolve_run(pl14, "g8_uma_T253.15")["eq_ps"] == 40.0,
            "[양성] Q14: 두 번째 판정이 지나면 버림 40 ps 를 모든 런에 (주 · G8 UMA eq 40) · 멈춤 없음")
        pdir3 = tmp / "pilot3"
        pdir3.mkdir()
        _fake_thermo(pdir3 / "thermo.csv", np.exp(settled() + 0.006 * (tq[-1] - tq) / tq[-1]), *thermo_args)   # 끝까지 가는 과도 (잡음 위)
        (pdir3 / "run.json").write_text(json.dumps({"spec": {}, "dynamics": {"class": "IsotropicMTKNPT"}, "throughput_ps_per_h": 12.5}))
        pr3 = pilot_readout(pdir3, pspec)
        pl16 = json.loads(json.dumps(pl))
        n16 = len(pl16["decisions"])
        k16 = pilot_apply(pl16, dict(pr3, settings_problems=[]), pdir3)
        stop16 = campaign_stop_record(pl16)
        chk(pr3["transient"]["verdict"] == "campaign_stop" and pr3["transient_tau_flag"] is not None
            and k16 == ["throughput_ps_per_h_416", TAU_FLAG_KEY, CAMPAIGN_STOP_KEY] == [x["key"] for x in pl16["decisions"][n16:]]
            and stop16["label"] == CAMPAIGN_STOP_LABEL and [c_["discard_ps"] for c_ in stop16["checks"]] == [20.0, 40.0],
            f"[음성] Q14: 파일럿 과도가 두 번 다 안 끝나면 계획에 캠페인 멈춤만 적는다 (버림 · t_prod 결정을 안 쓴다 · 끝까지 가는 경사가 "
            f"τ̂_V 를 {pr3['tau_V_ps']:.1f} ps 로 키운 기록은 따로 남는다)")
        ids16 = stop_order_ids(pl16)
        ip16 = ids16.index(f"pilot_c1_{_tkey(PILOT_T)}")
        refused = []
        for rid_ in ids16:
            try:
                resolve_run(pl16, rid_)
            except CampaignStopped:
                refused.append(rid_)
        grp16 = {run_spec_any(pl16, x)["group"] for x in refused}
        chk(refused == ids16[ip16 + 1:] and {"main", "outer", "G8", "C1", "C2", "C3", "C4", "C5", "C6"} <= grp16
            and "gmode_eval" in refused and "anneal_c6" in refused,
            f"[음성] Q14: 멈춘 캠페인 — 파일럿 뒤 {len(refused)} 잡 (주 · 바깥 · G8 · C1–C6 · 담금질 · G-mode 판독) 을 하나도 안 푼다 · 파일럿까지는 그대로")
        pl17 = json.loads(json.dumps(pl5))
        add_decision(pl17, CAMPAIGN_STOP_KEY, stop16, "selftest")
        rdq = campaign_readout(root2, pl17, S5, extras={"g8": g8x})
        chk(rdq["headline"] is None and rdq["campaign_stop"]["label"] == CAMPAIGN_STOP_LABEL and rdq["next"] == CAMPAIGN_STOP_NEXT
            and rdq["withheld_because"] == [f"{CAMPAIGN_STOP_LABEL} — 다음은 새 사용자 결정 (개정 3 Q14)"] and "alpha_by_config" not in rdq,
            "[음성] Q14: 멈춘 캠페인의 판독 — 'campaign stopped …' · 다음은 새 사용자 결정 · α 숫자를 안 낸다 (주 런 요약이 있어도)")
        pdir4 = tmp / "pilot4"
        pdir4.mkdir()
        lnv4 = np.log(8133.0) + _ar1(len(tq), ar1_phi(8.0, 0.01), 0.001, rng14)    # τ_V 8 ps 잡음 (τ̂_V > 2.5 ps 가 나와야)
        _fake_thermo(pdir4 / "thermo.csv", np.exp(lnv4), *thermo_args)
        (pdir4 / "run.json").write_text(json.dumps({"spec": {}, "dynamics": {"class": "IsotropicMTKNPT"}, "throughput_ps_per_h": 12.5}))
        pr4 = pilot_readout(pdir4, pspec)
        tf4 = pr4["transient_tau_flag"]
        chk(tf4 is not None and pr4["tau_V_ps"] > 2.5 and abs(tf4["tau_V_ps"] - pr4["tau_V_ps"]) < 1e-12
            and all(c_["block_ps"] == 10.0 and c_["window_ps"] == 30.0 for c_ in pr4["transient"]["checks"]),
            f"[양성] τ̂_V {pr4['tau_V_ps']:.2f} ps > 2.5 ps 파일럿 → 판독에 기록 · 판정 블록은 그대로 10 ps (B 를 안 바꾼다)")
        pl18 = json.loads(json.dumps(pl))
        k18 = pilot_apply(pl18, dict(pr4, settings_problems=[]), pdir4)
        chk(k18[:2] == ["throughput_ps_per_h_416", TAU_FLAG_KEY] and latest_decision(pl18, TAU_FLAG_KEY)["tau_V_ps"] == tf4["tau_V_ps"],
            "[양성] pilot --apply: τ̂_V 기록을 계획에 적는다 (기록만 · 판정 결정과 따로)")
        pl19 = json.loads(json.dumps(pl5))
        add_decision(pl19, TAU_FLAG_KEY, tf4, "selftest")
        rdt = campaign_readout(root2, pl19, S5, extras={"g8": g8x})
        chk(any(str(f_.get("flag", "")).startswith("pilot τ̂_V") for f_ in rdt["flags"]) and rdt["headline"] is not None
            and rdt["headline"]["alpha_bar_V_per_K"] == rd7["headline"]["alpha_bar_V_per_K"],
            "[양성] 판독 기록: 파일럿 τ̂_V 기록이 flags 에 실린다 · 머리값 · 판정은 그대로 (기록만)")
        try:
            sp_ok = seal_plan()
            chk(sp_ok["sealed"]["synthetic_gate"]["pass"] and "runtime_s" not in sp_ok["sealed"]["synthetic_gate"]
                and sp_ok["sealed"]["amend_decisions"] == list(AMEND_DECISIONS),
                "[양성] 결속이 맞으면 봉인한다 (합성 문 결과 · 개정 결정 둘이 봉인에 실린다)")
        except RefuseStart as e:
            chk(False, f"[양성] 결속이 맞는데 봉인을 거부했다 ({e})")
        _old_id = _g["DECISION_ID"]
        _g["DECISION_ID"] = "D-2026-12-01-space-k1-alpha-t"            # 옛 줄인 id 로 되돌려 본다
        try:
            seal_plan()
            chk(False, "[음성] 결정 id 가 원장에 없는데 봉인했다")
        except RefuseStart as e:
            chk("결속 문제" in str(e), "[음성] 결정 id 가 원장과 안 맞으면 봉인하지 않는다 (시드 · 기록이 원장과 끊긴다)")
        finally:
            _g["DECISION_ID"] = _old_id
        for tag_, led_obj in (("proposed", led_with(decision_state="proposed")), ("없음", mini_no4)):
            led_p = tmp / f"ledger_{len(list(tmp.glob('ledger_*.json')))}.json"
            led_p.write_text(json.dumps(led_obj, ensure_ascii=False))
            try:
                seal_plan(ledger=led_p)
                chk(False, f"[음성] 개정 4 결정이 {tag_} 인데 봉인했다")
            except RefuseStart as e:
                chk("결속 문제" in str(e) and AMEND4_DECISION_ID in str(e),
                    f"[음성] 원장의 개정 4 결정이 {tag_} 이면 봉인하지 않는다 (active 여야)")
        _old_pp = _g["PILOT_PROD_PS"]
        _g["PILOT_PROD_PS"] = 80.0                                    # 개정 3 의 파일럿 (20 + 80 = 100 ps) 로 되돌려 본다
        try:
            seal_plan()
            chk(False, "[음성] 100 ps 파일럿 (개정 3 길이) 로 봉인했다")
        except RefuseStart as e:
            chk("파일럿이 짧다" in str(e), "[음성] 100 ps 파일럿 (버림 40 뒤 K 3) 이면 봉인하지 않는다 (봉인 전 여유 검사 · 카드 글자 핀보다 먼저)")
        finally:
            _g["PILOT_PROD_PS"] = _old_pp
        _q4 = OPEN_CHOICES["Q4_c5_damping"]["status"]
        OPEN_CHOICES["Q4_c5_damping"]["status"] = "미정"              # 미정 하나를 남겨 본다
        try:
            seal_plan()
            chk(False, "[음성] 미정이 남았는데 봉인했다")
        except RefuseStart as e:
            chk("카드 결속 문제" in str(e) and "미정" in str(e), "[음성] 열린 선택에 미정이 하나라도 남으면 봉인하지 않는다 (결과 뒤 손잡이)")
        finally:
            OPEN_CHOICES["Q4_c5_damping"]["status"] = _q4
        try:
            seal_plan(card_path=card_with("Q6_C6_온도", replace=("[253.15, 333.15]", "[253.15, 353.15]")))
            chk(False, "[음성] 카드 값과 도구 값이 다른데 봉인했다")
        except RefuseStart as e:
            chk("카드 결속 문제" in str(e) and "Q6" in str(e), "[음성] 카드 개정 4 의 값 글자와 도구 값이 갈라지면 봉인하지 않는다")
        _old_sg = _g["synthetic_gate"]
        _g["synthetic_gate"] = lambda *a_, **k_: dict(sg, **{"pass": False})   # 합성 문이 떨어진 결과 (봉인이 그 결과를 따르는가)
        try:
            seal_plan()
            chk(False, "[음성] 합성 문이 떨어졌는데 봉인했다")
        except RefuseStart as e:
            chk("합성 문" in str(e), "[음성] 합성 문을 못 지나면 봉인하지 않는다 (개정 4 FD_합성_문)")
        finally:
            _g["synthetic_gate"] = _old_sg
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"selftest: {ok[1]}/{ok[0]}")
    return 0 if ok[0] == ok[1] else 1


# ═══════════════════════════════════════════ CLI ═══════════════════════════════════════════════════════════════
def usable_run(root, run_id):
    """그 런의 쓸 수 있는 시도 (G2 재시도면 runs/<id>__a2 …) — 가장 나중 시도 중 usable 인 것. 없으면 SystemExit (지어내지 않는다)."""
    best = None
    for d in sorted(Path(root).glob(f"runs/{run_id}*")):
        if d.name != run_id and not re.fullmatch(re.escape(run_id) + r"__a\d+", d.name):
            continue
        f = d / "run_summary.json"
        if f.exists():
            s_ = json.loads(f.read_text())
            if s_.get("usable") and (best is None or s_["attempt"] > best[1]["attempt"]):
                best = (d, s_)
    if best is None:
        raise SystemExit(f"⛔ {run_id}: 쓸 수 있는 시도가 없다 (G2 · 설정) — 이 값을 쓰는 결정을 내리지 않는다")
    return best


def _g8_runs(root):
    out = {}
    for T in (253.15, 333.15):
        d, summ = usable_run(root, f"g8_uma_{_tkey(T)}")
        out[T] = (d, summ, json.loads((d / "run.json").read_text()))
    return out


def _cli_g8_inputs(a, plan, root):
    """G8 DFT 입력 (승계 템플릿 runs/static_ab/a/scf.in) — 탐침 5 장 또는 M 장. 점마다 frame.json (좌표 · 셀 · 스텝 · UMA P_pot · E_pot)."""
    from ase.io import iread
    tmpl = (REPO / "runs/static_ab/a/scf.in").read_text()
    out_root = Path(a.dft_root)
    n = 0
    for T, (d, summ, rec) in _g8_runs(root).items():
        if not summ["usable"]:
            raise SystemExit(f"⛔ {d.name} 를 쓸 수 없다 (G2 · 설정) — G8 입력을 만들지 않는다")
        sp = rec["spec"]
        g = g8_grid(sp["eq_ps"], sp["prod_ps"], summ["tau_V_ps"], a.M or G8["M_min"])
        times = g["probe_times_ps"] if a.probe else g["times_ps"]
        if not a.probe and (a.M not in (G8["M_min"], G8["M_max"]) or not g["enough"]):
            raise SystemExit(f"⛔ M 은 20 또는 40 (탐침 뒤) · 격자가 모자라면 만들지 않는다 ({g})")
        th = read_thermo(d / "thermo.csv")
        steps = {int(round(t * 1000.0 / sp["dt_fs"])) for t in times}
        for at in iread(str(d / "traj.xyz"), index=":"):
            st = int(at.info.get("step", -1))
            if st not in steps:
                continue
            j = int(np.where(th["step"] == st)[0][0])
            name = f"k1g8_{_tkey(T)}_s{st}"
            w = out_root / name
            w.mkdir(parents=True, exist_ok=True)
            (w / "scf.in").write_text(g8_dft_input(tmpl, at, name))
            _write_json(w / "frame.json", {"T_K": T, "step": st, "t_ps": st * sp["dt_fs"] / 1000.0,
                                           "positions": at.get_positions().tolist(), "cell": at.cell.array.tolist(),
                                           "P_pot_GPa": float(th["P_pot_GPa"][j]), "E_pot_eV": float(th["E_pot_eV"][j]),
                                           "uma_run": d.name, "uma_run_traj_sha256": _sha256_file(d / "traj.xyz")})
            n += 1
    print(f"G8 DFT 입력 {n} 점 → {out_root} (실행은 tools/doping/run_force_check_scf.sh · QE GPU)")
    return 0


def _cli_g8_table(a, plan, root):
    dirs = sorted(p for p in Path(a.dft_root).iterdir() if (p / "frame.json").exists() and (p / "scf.out").exists())
    rows = [json.loads((p / "frame.json").read_text()) for p in dirs]
    tmpl = (REPO / "runs/static_ab/a/scf.in").read_text()
    tb = g8_table(rows, dirs, tmpl)
    _write_json(root / "g8_table.json", {"rows": tb, "n": len(tb), "dft_root": str(a.dft_root)})
    print(f"G8 표 {len(tb)} 행 → {root / 'g8_table.json'}")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        return _selftest()
    ap = argparse.ArgumentParser(prog="k1_alpha.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("action", choices=("seal", "check", "decide", "show"))
    p.add_argument("key", nargs="?")
    p.add_argument("value", nargs="?")
    p.add_argument("--root", required=True)
    p.add_argument("--order_seed", type=int, default=None)
    p.add_argument("--why", default="")
    p.add_argument("--by", default="사용자")
    p.add_argument("--calc", default="uma")
    lg = sub.add_parser("ledger-add")
    lg.add_argument("--root", required=True)
    lg.add_argument("--run_id", required=True)
    lg.add_argument("--gpu_h", type=float, required=True)
    lg.add_argument("--status", required=True)
    lg.add_argument("--note", default="")
    sgp = sub.add_parser("synth-gate", help="개정 4 합성 문 (봉인 때와 같은 계산) — --tau 로 다른 τ_V 의 비율도 (문은 τ_V 2 ps)")
    sgp.add_argument("--tau", default=None, help="τ_V (ps) — 쉼표로 여럿 (예 0.1,1,2) · 기본 2")
    sgp.add_argument("--n", type=int, default=None, help="잡음 시행 수 (기본 1000)")
    for name in ("g1", "gmode", "pilot", "run-summary", "readout", "c2-volume", "g8-inputs", "g8-table", "g8", "g9"):
        q = sub.add_parser(name)
        q.add_argument("--root", required=True)
        q.add_argument("--points")
        q.add_argument("--eval")
        q.add_argument("--run_dir")
        q.add_argument("--npz")
        q.add_argument("--dft_root")
        q.add_argument("--probe", action="store_true", help="g8-inputs: 탐침 5 장만")
        q.add_argument("--M", type=int, default=None, help="g8-inputs: 20 또는 40 (탐침 뒤 g8 --choose_M 결과)")
        q.add_argument("--choose_M", action="store_true", help="g8: 탐침 표로 M 만 고른다")
        q.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        path = Path(a.root) / "k1_plan.json"
        if a.action == "seal":
            if path.exists():
                raise SystemExit(f"⛔ {path} 가 이미 있다 — 다시 봉인하지 않는다 (새 결정 · 새 루트)")
            Path(a.root).mkdir(parents=True, exist_ok=True)
            _write_json(path, seal_plan(order_seed=a.order_seed, calc=a.calc))
            print(f"봉인 → {path}")
            return 0
        plan = load_plan(a.root)
        if a.action == "check":
            print(f"봉인 해시 · 카드 해시 맞음 ({plan['sealed_sha256'][:16]}…) · 결정 {len(plan['decisions'])} 건")
            return 0
        if a.action == "show":
            print(json.dumps({"stop_order": plan["sealed"]["stop_order"], "decisions": plan["decisions"]}, ensure_ascii=False, indent=1))
            return 0
        try:
            val = json.loads(a.value)
        except (TypeError, json.JSONDecodeError):
            val = a.value
        add_decision(plan, a.key, val, a.why, by=a.by)
        _write_json(path, plan)
        print(f"결정 덧붙임 {a.key} = {val!r}")
        return 0
    if a.cmd == "ledger-add":
        append_ledger(a.root, {"run_id": a.run_id, "status": a.status, "gpu_h": a.gpu_h, "note": a.note, "kind": "manual"})
        return 0
    if a.cmd == "synth-gate":
        taus = [float(x) for x in a.tau.split(",")] if a.tau else [SYNTH_GATE["tau_V_ps"]]
        res = [synthetic_gate(n_trials=a.n, tau_ps=t_) for t_ in taus]
        for r_ in res:
            print(f"{'지남' if r_['pass'] else '못 지남'} · {synthetic_gate_line(r_)} · {r_['runtime_s']:.2f} s")
        return 0 if all(r_["pass"] for r_ in res) else 1
    plan = load_plan(a.root)
    root = Path(a.root)
    if a.cmd == "g9":
        z = np.load(a.npz, allow_pickle=False)
        r = g9_evaluate(z["D_minus"], z["D0"], z["D_plus"], z["q"], float(z["V0"]), [str(s) for s in z["symbols"]])
        r["npz"], r["npz_sha256"] = str(a.npz), _sha256_file(a.npz)
        _write_json(root / "g9_result.json", r)
        print(json.dumps({k: r[k] for k in ("defined", "R", "imag_fraction", "n_framework_imag") if k in r}, ensure_ascii=False, default=float))
        return 0
    ref = json.loads((Path(a.root) / "k1_env_reference.json").read_text())["fingerprint"] \
        if (Path(a.root) / "k1_env_reference.json").exists() else None
    if a.cmd == "g1":
        r = g1_check(json.loads(Path(a.points).read_text())["points"])
        _write_json(root / "g1_result.json", r)
        print(json.dumps(r, ensure_ascii=False, indent=1, default=float))
        if a.apply and r["pass"] is not None:
            add_decision(plan, "g1", bool(r["pass"]), "G1 판독 (k1_alpha.py g1)", evidence=a.points)
            _write_json(Path(a.root) / "k1_plan.json", plan)
        return 0
    if a.cmd == "gmode":
        r = gmode_decide(json.loads(Path(a.eval).read_text())["rows"])
        _write_json(root / "gmode_result.json", r)
        print(json.dumps(r, ensure_ascii=False, indent=1, default=float))
        if a.apply and r["mode"]:
            add_decision(plan, "inference_mode", r["mode"], "G-mode 판독", evidence=a.eval)
            _write_json(Path(a.root) / "k1_plan.json", plan)
        return 0
    run_id = json.loads((Path(a.run_dir) / "run.json").read_text())["run_id"] if a.run_dir else None
    if a.cmd == "pilot":
        spec = resolve_run(plan, run_id)
        r = pilot_readout(a.run_dir, spec, ref)
        print(json.dumps(r, ensure_ascii=False, indent=1, default=float))
        if a.apply:
            if CAMPAIGN_STOP_KEY in pilot_apply(plan, r, a.run_dir):
                print(f"⛔ {CAMPAIGN_STOP_LABEL} — 파일럿 뒤의 어떤 잡도 시작하지 않는다 · 다음은 새 사용자 결정 (개정 3 Q14)")
            _write_json(Path(a.root) / "k1_plan.json", plan)
        return 0
    if a.cmd == "run-summary":
        spec = resolve_run(plan, run_id)
        s = summarize_run(a.run_dir, spec, ref)
        _write_json(Path(a.run_dir) / "run_summary.json", s)
        print(json.dumps({k: s[k] for k in ("run_id", "usable", "excluded")}, ensure_ascii=False, indent=1) + "\n G2 " + str(s["G2"]["pass"]))
        return 0
    if a.cmd == "c2-volume":
        dsum, s = usable_run(root, f"main_c1_{_tkey(T_CENTER)}")
        if a.apply:
            add_decision(plan, "c2_volume_A3", s["V_mean_A3"], "개정 1 Q2 — C2 중심 부피 = ⟨V⟩_NPT(293 K) of c1",
                         evidence=str(dsum / "run_summary.json"))
            _write_json(root / "k1_plan.json", plan)
        print("C2 중심 부피 결정을 " + ("덧붙였다" if a.apply else "계산했다 (--apply 없이 쓰지 않음)"))
        return 0
    if a.cmd == "g8-inputs":
        return _cli_g8_inputs(a, plan, root)
    if a.cmd == "g8-table":
        return _cli_g8_table(a, plan, root)
    if a.cmd == "g8":
        tb = json.loads((root / "g8_table.json").read_text())["rows"]
        if a.choose_M:
            byT = {}
            for r in tb:
                byT.setdefault(round(float(r["T_K"]), 2), []).append(r["P_dft_GPa"] - r["P_uma_pot_GPa"])
            print(f"M = {g8_choose_M(byT)} (개정 2 Q3)")
            return 0
        rd = json.loads((root / "k1_readout_provisional.json").read_text()) if (root / "k1_readout_provisional.json").exists() else {}
        B = (rd.get("G6") or {}).get("B_T_NVT_GPa")
        if not _fin(B):
            raise SystemExit("⛔ G8 의 B_T (Q2 권고 = C2 의 B_T) 가 아직 없다 — C2 판독 뒤")
        tau = {T: summ["tau_V_ps"] for T, (_, summ, _) in _g8_runs(root).items()}
        r = g8_evaluate(tb, float(B), tau_V_by_T=tau)
        _write_json(root / "g8_result.json", r)
        print(json.dumps({k: r.get(k) for k in ("label", "delta_alpha", "two_sigma")}, ensure_ascii=False, default=float))
        return 0
    if a.cmd == "readout":
        sums = [json.loads(p.read_text()) for p in sorted(root.glob("runs/*/run_summary.json"))]
        ex = {}
        for k in ("g1", "gmode", "g8", "g9"):
            f = root / f"{k}_result.json"
            if f.exists():
                ex[k] = json.loads(f.read_text())
        rec = campaign_readout(root, plan, sums, ex, ref)
        out = write_provisional(root / "k1_readout_provisional.json", rec)
        print(f"잠정 기록 → {out} · 머리값 {'있음 (잠정)' if rec['headline'] else '없음'} · 보류 이유 {len(rec['withheld_because'])}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
