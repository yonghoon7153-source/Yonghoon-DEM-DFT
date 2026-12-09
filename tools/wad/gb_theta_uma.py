#!/usr/bin/env python3
"""gb_theta_uma.py — θ UMA 카드의 UMA 쪽: V1 강체 단일점 (봉인) · V1 판정 · Σ 훑기 (§4 ⑥–⑫) · V3b DFT SCF 입력 · 판정 (개정 1). 화면은 진행만 · 값은 봉인 파일에만.

카드 db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json (비준 12-08 · 권고대로 · §1b · §2 · §4–§6 · §9 · §10) ·
  개정 1 (결과 전 · D-2026-12-09-dem-req03-gb-theta-uma-amend1 · ① 벌크 comp1 V0 · ⑤–⑧ · B DFT 쪽 게이트 R0–R4 · V3b 만드는 길).
    python3 tools/wad/gb_theta_uma.py v1-run   --src <1 단계 원자료 폴더> --out <폴더> [--device cuda] [--preflight]
    python3 tools/wad/gb_theta_uma.py v1-judge --sealed <폴더>/v1_uma_energies.json --sha256 <64 자> [--dft_csv …] [--dft_result …] [--json <출력>]
    python3 tools/wad/gb_theta_uma.py sweep    --candidates <candidates_<면>.json> --out <폴더> [--candidates_sha256 <64 자>] [--bulk_sha256 <64 자>]
                                               [--device cuda] [--preflight]      # --bulk_sha256 기본 = 카드 벌크 comp1 V0 (다른 값은 종료 8)
    python3 tools/wad/gb_theta_uma.py v3b-prepare --sweep <폴더>/sweep_111.json --sha256 <64 자> --out <새 폴더> [--r0_from <R0 탐침 잡 폴더>]
    python3 tools/wad/gb_theta_uma.py v3b-judge   --dir <V3b 본 런 잡 폴더> [--json <게이트 표>]
    python3 tools/wad/gb_theta_uma.py --selftest     # 가짜 계산기 (ase LJ) · 양성 + 음성 (V1 은 1 단계 입력 17 개 사본에서)
    python3 tools/wad/gb_theta_uma.py --mutants      # 판정 · 고르기 · 기하 · 벌크 · V3b 함수마다 한 자리를 바꿔 selftest 가 빨간불인지
  종료: 0 끝 · 1 못 넘음 (v1-judge · v3b-judge) · 2 거부 · 3 판정 못 함 · 4 기하 · 6 후보 0 · 7 수렴 상태 없음 · 8 벌크 거부 (개정 1 ①) · 9 시험 멈춤.
  ibb 잡 = tools/wad/run_gb_theta_uma_ibb.sbatch (MODE=v1-run | sweep · 가짜 홈 시험 tools/wad/test_run_gb_theta_uma_ibb.sh) ·
  감시 = watch -n 30 'bash …/tools/wad/watch_gb_theta_uma_ibb.sh <JOBID>' — <out>/progress.txt (key=value · 값 없음) 를 읽는다:
    mode · stage_order (<열쇠>:<이름>,… — V1 은 단일점 · 봉인 둘) · stage.<열쇠> = 대기|진행|끝|멈춤 · done/total · current ·
    current_dir (<out> 기준 · 그 잡의 progress.json = 스텝 · 벽시계) · 개수 (겹침 · ④ 로 뺌 · 미수렴 · 표지) · verdict · sealed_sha256.

UMA = relax_uma_d3.make_calc("uma", device, "none") — uma-s-1p1 · omat · default 모드 · 보정 없음 (옮기기 · 배율 · 맞춤 금지 · 카드 §5 공통).
  make_calc 의 'D3 없음 (시험용)' 표지는 이 카드 문장 (D3_NOTE) 으로 바꿔 적는다 · 체크포인트 sha256 을 못 재면 시작하지 않는다 (카드 §1b 결박).
  relax_uma_d3.py 의 CLI 와 '--d3 none 거부' (W_ad 카드 결박) 는 건드리지 않는다 — 함수 make_calc · single_points · relax_masked · atm_term 만 부른다.
  D3(BJ) 2 체 = gb_rigid_separation.d3_geoms (DFT 쪽 판독과 같은 길 · 카드 §5 '양쪽에 같은 꼴로 사후' · 그 함수가 없으면 'D3 없음' 으로 적는다) ·
  ATM 3 체 = relax_uma_d3.atm_term (기록만). 열린 상태 δ 10 Å 는 gb_rigid_separation.OPEN_DELTA_A 가 있으면 같은지 본다 (다르면 거부).

v1-run (카드 §5 V1 · §9): 1 단계 입력 17 → 탐침 둘이 δ 0 · 10 주 점과 같은 기하인지 좌표로 (1e-6 Å) → 기하 15 단일점 → 봉인 JSON + .sha256.
  거부: SHA256SUMS 불일치 · manifest 점 (주 15 = DELTAS · 탐침 2 = KPROBE_DELTAS · δ0 주 점이 첫째) · 넓이 (|a × b| ≠ manifest) · c ≠ c0 + δ ·
        주 점 데카르트 좌표가 δ 마다 다름 · 탐침 기하가 주 점과 다름 · 체크포인트 sha256 을 못 잼 (UMA) · 이미 봉인 파일이 있음 · 유한하지 않은 에너지.
v1-judge: 봉인 sha256 = --sha256 (+ .sha256 옆 파일) 일 때만 · ΔE(δ)/A = (E − E(δ0 주)) / A × 16.0217663 (gb_rigid_separation read 와 같은 넓이 · 식) ·
  ① |W_UMA^rigid(δ 10) − W_DFT^rigid(δ 10)| ≤ 0.05 J/m² (DFT 주 k) ② 15 점 ΔE(δ)/A RMSE ≤ 0.05 J/m² ·
  1 단계 G3 '통과' · CSV sha256 = 1 단계 결과 기록 · 넓이 = 1 단계 결과 기록 · δ0 의 DFT 값 = 0 일 때만 판정 (아니면 거부 · G3 면 '판정 못 함') ·
  화면 = 통과 / 못 넘음만 · --json = 게이트 표 (|Δ| · RMSE · 문턱 · 입력 sha256) — W 값은 어디에도 안 쓴다 (봉인 파일에만 있다) · 가짜 계산기 봉인은 판정 안 함.
sweep (카드 §4 ⑥–⑫ · 입력 = gb_csl_bicrystal.py build 의 candidates_<면>.json):
  ① 벌크 게이트 (개정 1 ①): 후보 파일의 bulk.sha256 = 카드 벌크 comp1 V0 (gb_csl_bicrystal.COMP1_SHA256) 이고 --bulk_sha256 도 그 값일 때만 —
     아니면 preflight 앞에서 종료 8 (파일 안 씀) · 봉인 기록에 벌크를 옮겨 적는다.
  ⑥ (꼴 × 종결 × 이동) 마다 간격 GAPS 9 점 강체 단일점 (다른 알갱이 쌍 < 1.5 Å 인 δ 는 건너뛰고 적는다) → 그 후보의 최저 δ
  ⑦ (꼴 × 종결) 묶음마다 최저 10 — 그 δ 에서 ④ 를 다시 보고 걸리면 빼고 (적고) 다음 후보
  ⑧ 10 개 이완 → 묶음의 수렴한 최저 3 은 c 를 −0.5 · −0.25 · +0.25 · +0.5 Å (알갱이 2 를 Δc/2 · 두 입계에 같게) 로 다시 이완 →
     5 점 2 차 맞춤의 훑기 구간 안 최저 c 에서 한 번 더 이완
  ⑨ 수렴한 상태 중 이완 E 최저 = 고른 상태 · Δσ = ΔE / (2A) ≤ 0.01 J/m² 인 상태는 다 열어 범위를 적는다 · 진 꼴의 최저는 기록만
  ⑩ 입계 1 가운데를 z 0 ≡ c 에 다시 놓고 (알갱이 표지로 펼쳐서 · 접어도 안 섞이게) 셀 경계 입계를 c + 10 Å (데카르트 그대로) → 이완 → W_sep ·
     D3 2 체 사후 · ATM 기록 (그 입계 상태 기하는 그대로 V3 입력 — gb_rigid_separation prepare --relax 가 같은 방식으로 연다)
  ⑫ 고른 상태를 알갱이마다 +ceil(5 Å / d) 층 → 같은 꼴 · 종결 · 이동 · 입계 간격 (δ + Δc/2) 으로 다시 만들어 이완 · 열기 → |ΔW| ≤ 0.01 J/m² 면 통과 ·
     넘으면 두꺼운 셀이 주 셀 (V3 도 그 셀 · 메모리 다시 봄)
  봉인: sweep_<면>.json (+ .sha256) · 구조 (load_structure 꼴 JSON + xyz + vasp): 주 셀 입계 · 주 셀 열린 상태 · V3b 최저 셋 · 두께 탐침 · 얇은 셀.
     V3b 셋 = 고르기 순위 (choice.ranked) 앞 셋 · 입계 1 이 z 면 하나로 안 갈리는 상태도 쓴다 (표지 · V3b 는 입계 상태 SCF 라 열지 않는다 —
     0b9f7ec3 은 그런 상태를 뺐다 · 그러면 순위와 셋이 어긋난다).
  개정 1 ⑤–⑧ (⑤ 묶음마다 최저 셋 · 끝점 맞춤은 표지만 · ⑥ Δσ = ΔE/(2A) · 미수렴 빼고 기록 · 진 꼴 근접이면 범위 둘 · ⑦ 1.5 Å 겹침은 δ 0 만 버림 ·
     ⑧ ⑫ 뒤 c 를 다시 안 훑음) 은 0b9f7ec3 의 읽기 그대로 정했다 — 이 판과 차이 없음 (2026-12-09 맞대 봄 · 위 ⑥–⑫ 절과 아래 '못 하는 것').
v3b-prepare (개정 1 'V3b_만드는_길' · B R0): 봉인 훑기 (면 111 · uma · '봉인 끝' · 벌크 comp1 V0 · v3b = 순위 앞 셋 · 상태 파일 sha256) →
  NN_v3b_N.in 셋 = gb_rigid_separation.write_input (2 단계 줄 · δ 0 · 진공 없음 · k = ceil(20 Å / |a_i|)) 에서 tprnfor 한 줄만 뺀 SCF
  (tstress · dipfield · relax · pseudo_dir 없음 — 있으면 거부) · manifest.json (에너지 없음) · R0.txt · SHA256SUMS · PSEUDO_SHA256 — run_gb_relax_ibb.sbatch 가 돈다.
  R0.txt 는 탐침 전 장 수 넷 다 none (본 런 RC 5 · PROBE=1 탐침만 돈다) → 탐침 잡 폴더를 --r0_from 으로 주면 탐침이 돈 입력 sha256 = 이 입력 ·
  STEP 줄 = 꼬리표 셋 · 끝 줄 ('NGPU=<1–4> PER_CARD_GB=<값|none> BASIS=…') 하나일 때만 그 줄을 새 폴더 R0.txt 에 옮긴다 (출력 폴더는 늘 새 폴더).
v3b-judge: 본 런 잡 폴더 (봉인 사본 + NN_v3b_N.out) → 탐침 폴더 · SHA256SUMS · manifest 꼴 · 시험 봉인을 거부하고 출력마다 R1 (SCF 미수렴 · JOB DONE) ·
  SCF 한 점 ('!' 한 줄 · Final energy · bfgs 없음) · 원자 수를 본 뒤 σ 차 = [E(고른 = 순위 1) − min E(셋)] × 13.6057 / (2A) × 16.0217663 ≤ 0.02 J/m² 면 통과
  (고른 상태가 DFT 최저면 0) · D3 는 게이트 밖 기록만 · 화면 = 통과 / 못 넘음만 · --json = σ 차 · 순서 (에너지 칸 없음).
  이어 돌리기: 같은 --out 이면 끝난 단일점 (rigid.jsonl) · 이완 (폴더마다 init.json 의 시작 구조 해시 = 새 시작 구조) 을 다시 안 돌린다.

⛔ 못 하는 것:
  · V2 (2 단계 쌍정 UMA) · 판독 · 보고 CSV (카드 §2 보고_꼴) 는 없다 — 판독은 1저자가 부를 때 (V1 은 v1-judge 만).
  · 후보를 만들지 않는다 (gb_csl_bicrystal.py) · ①–⑤ 를 다시 보지 않는다 (④ 는 ⑦ 의 최저 δ 에서만 다시 본다 · ③ 은 안 본다).
  · ⑧ c 다듬기는 (꼴 × 종결) 묶음마다 최저 3 이다 — 카드 '그 10 개 … 최저 3 개' 를 묶음 안으로 읽었다 (전체 3 이 아니다 · 해석) ·
    맞춤 이차식의 최저가 훑기 구간 끝 (±0.5 Å) 이면 표지만 한다 (구간을 넓히지 않는다 · 카드에 없는 규칙) · 점이 3 보다 적으면 다듬지 않는다.
  · ⑨ 미수렴 이완 (3,000 스텝 안에 fmax 0.02 eV/Å 못 감) 은 고르기에서 빼고 적는다 (카드에 없는 규칙) · Δσ = ΔE / (2A) (입계 둘 — 해석) ·
    다듬은 상태는 다듬기 전 상태를 대신한다 (c 훑기 점은 기록만 · 다듬은 이완이 미수렴이면 대신하지 않고 표지) · 진 꼴 상태가 근접 (Δσ ≤ 0.01) 안이면 W 범위를 전체 · 고른 꼴만 둘 다 적고
    표지한다 (카드 ⑨ '근접은 다 낸다' 와 '진 꼴 최저는 기록만' 이 겹친다 — 고르지 않는다).
  · ⑫ 두꺼운 셀은 c 를 다시 훑지 않는다 (같은 입계 간격) · V3b 셋은 얇은 셀 고르기에서 나온다 · 열린 상태가 미수렴이면 W 칸을 비운다.
  · 이완 경로 · 궤적을 남기지 않는다 · UMA 가 옳은지는 모른다 (게이트 V1–V3 가 본다) · GPU 공유 감시 없음 (ibb 장은 잡 몫) ·
    D3 · ATM 은 simple-dftd3 가 있을 때만 (없으면 '없음' 으로 적고 W_UMA 만).
  · 벌크 게이트는 sha256 만 본다 — 후보 파일이 그 벌크에서 바르게 만들어졌는지는 gb_csl_bicrystal 이 본다 (여기선 다시 안 짓는다).
  · V3b: 셋 = 순위 앞 셋 (전체) — 개정 1 '(꼴 × 끝면) 최저 셋' 이 묶음마다 하나인지는 정하지 않았다 (사용자 질문) · Σ3 (111) 후보가 0 이면
    V3b 를 못 만든다 ('봉인 끝' 훑기가 없다 · 개정 1 후보_0 → 사용자에게 묻는다) · R1 다시 돌리기 (SCF 점은 처음부터 β 0.1 로 한 번) 입력은
    아직 안 만든다 — v3b-judge 가 종료 3 으로 멈춘다 · R0 값을 정하지 않는다 (탐침 끝 줄을 옮길 뿐 · 넘으면 장 수를 바꾸는 건 사람) ·
    V3 (2 단계 DFT 이완 · W 비교) 는 gb_rigid_separation 쪽이다 · DFT 에너지를 화면 · 게이트 표 어디에도 안 쓴다 (출력 파일에만).
"""
import argparse
import csv
import glob
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import gb_csl_bicrystal as B  # noqa: E402
import gb_rigid_separation as G  # noqa: E402
import relax_uma_d3 as U  # noqa: E402

SlabError = U.SlabError
CARD = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
V1_SRC_DEFAULT = "db/raw/dem_req03_gb_sep_010_398866"
DFT_CSV_DEFAULT = "db/properties/dem_req03_gb_separation_010_result_2026_12_08_points.csv"
DFT_RESULT_DEFAULT = "db/properties/dem_req03_gb_separation_010_result_2026_12_08.json"
SEALED_V1 = "v1_uma_energies.json"
V1_SCHEMA = "gb_theta_uma_v1/v1"
SWEEP_SCHEMA = "gb_theta_uma_sweep/v1"
V1_TOL = 0.05                      # J/m² · V1 ① (카드 §5 · 비준 ①)
V1_RMSE_MAX = 0.05                 # J/m² · V1 ②
PROBE_TOL = 1e-6                   # Å · 탐침 = 주 점 기하
AREA_TOL = 1e-4                    # Å² · 넓이 대조
EPS = 1e-12
FMAX, STEPS, OPT = 0.02, 3000, "fire"        # 카드 §1b UMA 이완
C_SCAN = (-0.5, -0.25, 0.25, 0.5)  # ⑧ Å
N_REFINE = 3                       # ⑧ 묶음마다 최저 3
SIGMA_NEAR = 0.01                  # ⑨ J/m²
THICK_ADD_A = 5.0                  # ⑫ 알갱이마다 +5 Å 이상 (화학식 층째)
THICK_TOL = 0.01                   # ⑫ J/m²
OPEN_DELTA = 10.0                  # ⑩ Å — 카드 §1b '열린 상태 δ = 10 Å' (1 단계 G2 통과 → 고원 δ 10) · DFT 쪽 G.OPEN_DELTA_A 가 있으면 같아야 한다
TOP_K = B.TOP_K                    # ⑦ 10
GAPS = B.GAPS                      # ⑥ −0.5 … +1.5 Å (0.25)
TI_TOL_EV = 1e-3                   # 평행 이동 불변 점검 (다시 놓은 입계 상태 단일점 ↔ 이완 끝 에너지)
MARGIN_MIN = 0.05                  # Å · 입계 1 이 z 면 하나로 갈려야 (접어도 알갱이가 안 섞인다)
D3_NOTE = ("UMA 단독 (D3 끔 · PBE 짝 · θ 카드 §1b) — D3(BJ) 2 체는 이완 끝 기하에 사후로 (gb_rigid_separation.d3_geoms · DFT 쪽과 같은 길 · "
           "게이트 밖) · ATM 3 체는 기록만")
SEAL_NOTE = "원자료 — 화면 · 로그 · kb 허브 · open_items 에 옮기지 않는다 · 판독은 1저자가 부를 때 (V1 = v1-judge · sha256 을 open_items · 카드에 먼저 적은 뒤)"
STAGES = (("s6", "⑥ 강체"), ("s7", "⑦ 거르기"), ("s8", "⑧ 이완"), ("s8c", "⑧ c 다듬기"), ("s9", "⑨ 고르기"), ("s10", "⑩ 열기"),
          ("s12", "⑫ 두께"), ("seal", "봉인"))
V1_STAGES = (("s6", "V1 단일점"), ("seal", "봉인"))
D3_IMPL = None                     # 시험이 갈아 끼운다 (None = G.d3_geoms)
ATM_IMPL = None                    # 시험이 갈아 끼운다 (None = U.atm_term)
JM2 = G.EV_A2_TO_J_M2
# V3b (개정 1 'V3b_만드는_길' · 12-08 비준 '넣음') — Σ3 (111) UMA 최저 셋의 UMA 이완 구조로 DFT SCF · 고른 상태가 DFT 셋 중 최저이거나 σ 차 ≤ 0.02 J/m²
V3B_SCHEMA = "gb_theta_uma_v3b/v1"
V3B_GATES_SCHEMA = "gb_theta_uma_v3b_gates/v1"
V3B_N = 3                          # 최저 셋
V3B_PLANE = "111"                  # Σ3 (111) 만
V3B_TOL = 0.02                     # J/m² · σ 차 (주기 셀 입계 둘 · ΔE / (2A))
V3B_DROP = "    tprnfor     = .true."   # 2 단계와 같은 설정 (G.write_input) 에서 이 줄만 뺀다 — tprnfor · tstress 없음
V3B_FORBID = ("tprnfor", "tstress", "tefield", "dipfield", "'relax'", "pseudo_dir", "nstep")
V3B_SELECT = ("봉인 훑기의 고르기 순위 (choice.ranked · 수렴한 이완 · 다듬은 상태 · UMA E 오름) 의 앞 셋 = sweep 의 v3b (0b9f7ec3 읽기) — "
              "개정 1 '(꼴 × 끝면) 최저 셋' 이 묶음마다 하나인지는 정하지 않았다 (사용자 질문)")
V3B_GATE_RULE = ("V3b 통과 = 고른 상태 (UMA 최저 = 순위 1) 가 DFT 셋 중 최저이거나 σ 차 [E_DFT(고른) − min E_DFT] / (2A) ≤ 0.02 J/m² · "
                 "DFT = 2 단계와 같은 설정의 SCF 한 점 (진공 · dipfield · tprnfor · tstress 없음) · D3 는 게이트 밖 (기록만)")
R0_PENDING = ("탐침 전 — θ 개정 1 B R0: V3b 입력이 생기면 run_gb_relax_ibb.sbatch PROBE=1 로 잰 뒤 v3b-prepare --r0_from <탐침 잡 폴더> 로 "
              "새 폴더 (장마다 max(E_pw + 1.7, 실측 최대 + 1.1) GB)")
R0_PROBE_RE = re.compile(r"^NGPU=([1-4]) PER_CARD_GB=([0-9]+(?:\.[0-9]+)?|none) BASIS=(.+)$")


class Refuse(Exception):
    """입력 · 무결성 거부 (종료 2) — 파일을 쓰기 전에 멈춘다."""


class CannotJudge(Exception):
    """판정 못 함 (종료 3) — DFT 쪽에 값이 없다 (1 단계 G3 등)."""


class BulkRefuse(Refuse):
    """벌크 거부 (종료 8) — 후보 파일 · 봉인 훑기의 벌크 sha256 이 카드 벌크 comp1 V0 가 아니다 (개정 1 ①)."""


# ─────────────────────────────── 작은 도구 ───────────────────────────────
def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _home_scrub(o):
    """기록에 홈 경로가 들어가면 '~' 로 줄인다 (계정 이름을 저장소 · 봉인 파일에 남기지 않는다)."""
    h = os.path.expanduser("~")
    if isinstance(o, str):
        return o.replace(h, "~") if h and h != "/" else o
    if isinstance(o, dict):
        return {k: _home_scrub(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_home_scrub(v) for v in o]
    return o


def struct_hash(at):
    """시작 구조 해시 (원소 · 좌표 1e-8 Å · 격자 1e-10 Å) — 이어 돌리기에서 '같은 이완' 을 가른다."""
    d = {"s": at.get_chemical_symbols(), "p": np.round(at.positions, 8).tolist(), "c": np.round(at.cell.array, 10).tolist()}
    return hashlib.sha256(json.dumps(d, separators=(",", ":")).encode()).hexdigest()


def _dump(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, default=float)
    os.replace(tmp, path)


def _seal(path, obj):
    """봉인 = JSON 을 쓰고 sha256 을 옆 파일 (<이름>.sha256 · sha256sum 꼴) 에 — 반환 sha256."""
    _dump(path, obj)
    h = _sha(path)
    with open(path + ".sha256", "w", encoding="utf-8") as fh:
        fh.write(f"{h}  {os.path.basename(path)}\n")
    return h


def _ts():
    return time.strftime("%H:%M:%S")


class Progress:
    """progress.txt (key=value · 감시 스크립트가 읽는다) — 진행 · 개수 · 상태만 (값 없음)."""

    def __init__(self, out, mode, stages=STAGES, **kv):
        self.path = os.path.join(out, "progress.txt")
        self.t0 = time.time()
        self.last = 0.0
        self.stages = dict(stages)
        self.kv = {"mode": mode, "stage_order": ",".join(f"{k}:{lab}" for k, lab in stages), **{f"stage.{k}": "대기" for k, _ in stages}, **kv}
        self.write()

    def set(self, **kv):
        self.kv.update({k.replace("__", "."): v for k, v in kv.items()})
        self.write()

    def stage(self, key, state):
        self.kv[f"stage.{key}"] = state
        if state == "진행":
            self.kv["stage"] = self.stages[key]
        self.write()

    def write(self):
        self.kv["wall_s"] = f"{time.time() - self.t0:.0f}"
        self.kv["at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write("".join(f"{k}={v}\n" for k, v in self.kv.items()))
        os.replace(tmp, self.path)

    def say(self, msg, every=60.0, quiet=False):
        if quiet:
            return
        if every == 0 or time.time() - self.last >= every:
            self.last = time.time()
            print(f"[{_ts()}] {msg} · 경과 {time.time() - self.t0:.0f} s", flush=True)


def make_calc_bound(kind, device):
    """make_calc (D3 끔) + 카드 문장 + UMA 결박 (체크포인트 sha256 · 판 · 과제 · 모드). 못 재면 Refuse."""
    calc, info = U.make_calc(kind, device, "none")
    info["d3"] = D3_NOTE
    if kind == "uma":
        ck = info.get("checkpoint")
        if not isinstance(ck, list) or not ck:
            found = []
            for base in (os.environ.get("HF_HUB_CACHE"), os.path.join(os.environ["HF_HOME"], "hub") if os.environ.get("HF_HOME") else None):
                if base:
                    found += glob.glob(os.path.join(base, "**", "uma-s-1p1.pt"), recursive=True)
            if not found:
                raise Refuse("UMA 체크포인트 파일 (uma-s-1p1.pt) 을 못 찾아 sha256 을 못 잰다 — 카드 §1b 결박 불가 · 시작 안 함")
            info["checkpoint"] = [{"path": os.path.realpath(c), "sha256": _sha(c), "MB": round(os.path.getsize(c) / 2 ** 20)} for c in sorted(found)]
        for k, want in (("model", "uma-s-1p1"), ("task", "omat"), ("inference_settings", "default")):
            if info.get(k) != want:
                raise Refuse(f"UMA {k} = {info.get(k)!r} ≠ {want} — 카드 §1b")
    return calc, _home_scrub(info)


# ─────────────────────────────── V1 ───────────────────────────────
_CARDS = ("ATOMIC_SPECIES", "ATOMIC_POSITIONS", "K_POINTS", "CELL_PARAMETERS", "OCCUPATIONS", "CONSTRAINTS", "ATOMIC_FORCES",
          "ADDITIONAL_K_POINTS", "SOLVENTS", "HUBBARD", "&")


def parse_pw_in(path):
    """pw.x 입력 → (원소, 좌표 Å (N,3), 격자 Å (3,3)) — ibrav 0 · CELL_PARAMETERS angstrom · ATOMIC_POSITIONS angstrom | crystal 만 (그 밖 거부)."""
    lines = open(path, encoding="utf-8").read().splitlines()
    keys = {}
    for ln in lines:
        m = re.match(r"^\s*([A-Za-z_]+)\s*=\s*([^,!]+?)\s*,?\s*(!.*)?$", ln)
        if m:
            keys[m.group(1).lower()] = m.group(2).strip().strip("'\"")
    if keys.get("ibrav") != "0":
        raise Refuse(f"{os.path.basename(path)}: ibrav = {keys.get('ibrav')} (0 만)")
    nat = int(keys["nat"])

    def card(name):
        idx = [i for i, ln in enumerate(lines) if ln.strip().upper().startswith(name)]
        if len(idx) != 1:
            raise Refuse(f"{os.path.basename(path)}: {name} 줄 {len(idx)} 개")
        m = re.match(rf"\s*{name}\s*[\(\{{]?\s*([A-Za-z]*)", lines[idx[0]], re.I)
        return idx[0], (m.group(1).lower() if m else "")
    ic, uc = card("CELL_PARAMETERS")
    if uc != "angstrom":
        raise Refuse(f"{os.path.basename(path)}: CELL_PARAMETERS 단위 '{uc}' (angstrom 만)")
    cell = np.array([[float(x) for x in lines[ic + 1 + r].split()[:3]] for r in range(3)])
    ia, ua = card("ATOMIC_POSITIONS")
    if ua not in ("angstrom", "crystal"):
        raise Refuse(f"{os.path.basename(path)}: ATOMIC_POSITIONS 단위 '{ua}' (angstrom · crystal 만)")
    syms, xyz = [], []
    for ln in lines[ia + 1:ia + 1 + nat]:
        t = ln.split()
        if len(t) < 4 or not re.match(r"^[A-Z][a-z]?\d*$", t[0]):
            raise Refuse(f"{os.path.basename(path)}: 좌표 줄이 nat {nat} 보다 적다")
        syms.append(re.sub(r"\d+$", "", t[0]))
        xyz.append([float(x) for x in t[1:4]])
    rest = [ln for ln in lines[ia + 1 + nat:] if ln.strip()]
    if rest and not rest[0].strip().upper().startswith(_CARDS):
        raise Refuse(f"{os.path.basename(path)}: 좌표 줄이 nat {nat} 보다 많다")
    xyz = np.array(xyz)
    if ua == "crystal":
        xyz = xyz @ cell
    return syms, xyz, cell


def _sums(path):
    out = {}
    for ln in open(path, encoding="utf-8"):
        t = ln.split()
        if len(t) == 2:
            out[t[1].lstrip("*")] = t[0]
    return out


def v1_load(src):
    """1 단계 원자료 폴더 → (manifest, 주 점 15, 탐침 2, 기하, 탐침 대조). 하나라도 어긋나면 Refuse (아무것도 안 쓴다)."""
    mp = os.path.join(src, "manifest.json")
    man = json.load(open(mp, encoding="utf-8"))
    pts = man["points"]
    main = [p for p in pts if p.get("kind") == "main"]
    kp = [p for p in pts if p.get("kind") == "kprobe"]
    if len(main) + len(kp) != len(pts):
        raise Refuse("manifest 점에 main · kprobe 밖의 kind 가 있다")
    if tuple(float(p["delta_A"]) for p in main) != tuple(G.DELTAS):
        raise Refuse(f"주 점 δ = {[p['delta_A'] for p in main]} ≠ 1 단계 DELTAS (15 점 · 순서)")
    if tuple(float(p["delta_A"]) for p in kp) != tuple(G.KPROBE_DELTAS):
        raise Refuse(f"탐침 δ = {[p['delta_A'] for p in kp]} ≠ KPROBE_DELTAS")
    if float(main[0]["delta_A"]) != 0.0:
        raise Refuse("첫 주 점이 δ 0 이 아니다 — E0 정의 (gb_rigid_separation read)")
    sp = os.path.join(src, "SHA256SUMS")
    sums = _sums(sp) if os.path.exists(sp) else {}
    geoms = {}
    for p in pts:
        nm = p["tag"] + ".in"
        fp = os.path.join(src, nm)
        if nm not in sums:
            raise Refuse(f"SHA256SUMS 에 {nm} 가 없다")
        if _sha(fp) != sums[nm]:
            raise Refuse(f"{nm} sha256 불일치 (SHA256SUMS)")
        geoms[p["tag"]] = parse_pw_in(fp)
    A, c0, nat, comp = float(man["area_A2"]), float(man["c0_A"]), int(man["nat"]), man["composition"]
    for p in pts:
        syms, xyz, cell = geoms[p["tag"]]
        if len(syms) != nat or {e: syms.count(e) for e in comp} != comp or len(set(syms) - set(comp)):
            raise Refuse(f"{p['tag']}: 원자 수 · 조성이 manifest 와 다르다")
        if abs(cell[0, 2]) > 1e-9 or abs(cell[1, 2]) > 1e-9 or np.abs(cell[2, :2]).max() > 1e-9:
            raise Refuse(f"{p['tag']}: c ∥ z · a · b ⟂ z 가 아니다")
        a = float(np.linalg.norm(np.cross(cell[0], cell[1])))
        if abs(a - A) > AREA_TOL:
            raise Refuse(f"{p['tag']}: |a × b| 가 manifest 넓이와 {abs(a - A):.2e} Å² 다르다")
        if abs(cell[2, 2] - (c0 + float(p["delta_A"]))) > 1e-6:
            raise Refuse(f"{p['tag']}: c ≠ c0 + δ (manifest δ 와 입력이 다르다)")
    s0, x0, c00 = geoms[main[0]["tag"]]
    for p in main[1:]:
        syms, xyz, cell = geoms[p["tag"]]
        if syms != s0 or np.abs(cell[:2] - c00[:2]).max() > PROBE_TOL or np.abs(xyz - x0).max() > PROBE_TOL:
            raise Refuse(f"{p['tag']}: 주 점 데카르트 좌표 · 면내 격자가 δ0 과 다르다 (c → c + δ 꼴이 아니다)")
    dedupe = []
    for q in kp:
        same = [p for p in main if float(p["delta_A"]) == float(q["delta_A"])]
        if len(same) != 1:
            raise Refuse(f"탐침 {q['tag']} 의 짝 주 점이 {len(same)} 개")
        a1, b1 = geoms[q["tag"]], geoms[same[0]["tag"]]
        dev = max(float(np.abs(a1[1] - b1[1]).max()), float(np.abs(a1[2] - b1[2]).max()))
        if a1[0] != b1[0] or dev > PROBE_TOL:
            raise Refuse(f"탐침 {q['tag']} 기하가 주 점 {same[0]['tag']} 와 다르다 (어긋남 {dev:.1e} Å > {PROBE_TOL:g}) — 단일점 15 로 줄일 수 없다")
        dedupe.append({"probe": q["tag"], "same_as": same[0]["tag"], "max_dev_A": dev})
    return man, main, kp, geoms, dedupe, {"SHA256SUMS": _sha(sp), "manifest.json": _sha(mp), **{p["tag"] + ".in": sums[p["tag"] + ".in"] for p in pts}}


def v1_run(src, out, calc_kind="uma", device="cuda", preflight=False, quiet=False):
    """V1 단일점 15 → 봉인. 반환 sha256 (preflight 면 None)."""
    from ase import Atoms
    man, main, kp, geoms, dedupe, shas = v1_load(src)
    if preflight:
        print(f"preflight ✓ · 주 점 {len(main)} · 탐침 {len(kp)} = 주 점 기하 ({', '.join(d['probe'] + '→' + d['same_as'] for d in dedupe)}) · "
              f"단일점 {len(main)} · 넓이 · c · SHA256SUMS 대조 통과")
        return None
    sealed = os.path.join(out, SEALED_V1)
    if os.path.exists(sealed):
        raise Refuse(f"이미 봉인 파일이 있다 ({sealed}) — 봉인을 덮어쓰지 않는다")
    os.makedirs(out, exist_ok=True)
    prog = Progress(out, "v1-run", stages=V1_STAGES, total=len(main), done=0, probes=f"{len(dedupe)}/{len(kp)}", current="V1 단일점", current_dir=".")
    prog.stage("s6", "진행")
    calc, info = make_calc_bound(calc_kind, device)
    structs = [Atoms(geoms[p["tag"]][0], positions=geoms[p["tag"]][1], cell=geoms[p["tag"]][2], pbc=True) for p in main]
    rows = U.single_points(structs, calc, out, job_id="v1", quiet=quiet)
    if not all(math.isfinite(r["E_eV"]) for r in rows):
        prog.stage("s6", "멈춤")
        raise SlabError("유한하지 않은 에너지 — 봉인하지 않는다")
    prog.set(done=len(rows))
    prog.stage("s6", "끝")
    rec = {"schema": V1_SCHEMA, "card": CARD, "tool": "tools/wad/gb_theta_uma.py v1-run", "made_at": time.strftime("%Y-%m-%d %H:%M:%S"),
           "src": _home_scrub(os.path.relpath(os.path.abspath(src), REPO) if os.path.abspath(src).startswith(REPO) else os.path.abspath(src)),
           "inputs_sha256": shas, "name": man.get("name"), "nat": man["nat"], "area_A2": float(man["area_A2"]), "c0_A": float(man["c0_A"]),
           "probe_dedupe": dedupe, "calc": info, "settings": {"kind": "단일점 (이완 없음 · 셀 그대로 · pbc 3 축)", "corrections": "없음"},
           "points": [{"tag": p["tag"], "delta_A": float(p["delta_A"]), "E_eV": r["E_eV"], "forces_eV_A": r["forces_eV_A"]} for p, r in zip(main, rows)],
           "⛔": SEAL_NOTE}
    h = _seal(sealed, rec)
    prog.set(sealed_sha256=h, verdict="봉인 끝")
    prog.stage("seal", "끝")
    print(f"봉인 → {sealed} · sha256 {h}", flush=True)
    return h


def _find_g3(res):
    for k, v in res.items():
        if k.startswith("게이트") and isinstance(v, dict):
            for kk, vv in v.items():
                if kk.startswith("G3") and isinstance(vv, dict) and "판정" in vv:
                    return vv["판정"]
    return None


def v1_judge(sealed, sha, dft_csv=DFT_CSV_DEFAULT, dft_result=DFT_RESULT_DEFAULT, out_json=None, allow_mock=False, quiet=False):
    """V1 게이트 표 — ① |Δ|(δ 10) ② RMSE (15 점). 반환 표 (dict). 화면 = 통과 / 못 넘음만."""
    got = _sha(sealed)
    if got != sha:
        raise Refuse(f"봉인 sha256 불일치 ({got[:16]} ≠ {str(sha)[:16]}) — 판정하지 않는다")
    side = sealed + ".sha256"
    if os.path.exists(side) and open(side, encoding="utf-8").read().split()[0] != got:
        raise Refuse("봉인 옆 파일 (.sha256) 과 봉인 sha256 이 다르다")
    S = json.load(open(sealed, encoding="utf-8"))
    if S.get("schema") != V1_SCHEMA:
        raise Refuse(f"봉인 꼴 {S.get('schema')} ≠ {V1_SCHEMA}")
    if (S.get("calc") or {}).get("calc") != "uma" and not allow_mock:
        raise Refuse(f"봉인 계산기 = {(S.get('calc') or {}).get('calc')} — UMA 봉인만 판정한다 (가짜 계산기는 시험용)")
    pts = S["points"]
    if tuple(p["delta_A"] for p in pts) != tuple(G.DELTAS) or pts[0]["delta_A"] != 0.0:
        raise Refuse("봉인 점 δ ≠ 1 단계 DELTAS (첫 점 δ 0)")
    res = json.load(open(dft_result, encoding="utf-8"))
    g3 = _find_g3(res)
    if g3 is None:
        raise CannotJudge("1 단계 결과 기록에서 G3 판정을 못 찾았다 — 판정 못 함")
    if g3 != "통과":
        raise CannotJudge(f"1 단계 G3 = {g3} — DFT 곡선 없음 · 판정 못 함 (카드 §5 판정_못_함)")
    files = res.get("파일") or {}
    want = next((v.get("sha256") for k, v in files.items() if os.path.basename(k) == os.path.basename(dft_csv) and isinstance(v, dict)), None)
    if want is None or _sha(dft_csv) != want:
        raise Refuse("DFT 점 CSV sha256 이 1 단계 결과 기록과 다르다 (또는 기록이 없다)")
    A = float(S["area_A2"])
    a_res = (((res.get("계산") or {}).get("구조")) or {}).get("area_A2")
    if a_res is None or abs(float(a_res) - A) > AREA_TOL:
        raise Refuse("봉인 넓이가 1 단계 결과 기록의 넓이와 다르다 (또는 기록이 없다)")
    rows = list(csv.DictReader(open(dft_csv, encoding="utf-8")))
    dft = {}
    for r in rows:
        d = round(float(r["delta_A"]), 6)
        if d in dft:
            raise Refuse(f"DFT CSV δ {d} 가 두 번")
        dft[d] = float(r["dE_per_A_J_m2"])
    if sorted(dft) != sorted(round(d, 6) for d in G.DELTAS):
        raise Refuse(f"DFT CSV δ {sorted(dft)} ≠ 1 단계 DELTAS 15 점")
    if abs(dft[0.0]) > EPS:
        raise Refuse("DFT CSV 의 δ 0 값이 0 이 아니다 — ΔE(δ)/A 정의가 다르다")
    e0 = pts[0]["E_eV"]
    uma = {round(p["delta_A"], 6): (p["E_eV"] - e0) / A * JM2 for p in pts}
    d10 = abs(uma[10.0] - dft[10.0])
    rmse = math.sqrt(sum((uma[d] - dft[d]) ** 2 for d in uma) / len(uma))
    g1 = d10 <= V1_TOL + EPS
    g2 = rmse <= V1_RMSE_MAX + EPS
    tab = {"schema": "gb_theta_uma_v1_gates/v1", "card": CARD, "tool": "tools/wad/gb_theta_uma.py v1-judge",
           "inputs_sha256": {"sealed": got, "dft_csv": _sha(dft_csv), "dft_result": _sha(dft_result)},
           "definition": "ΔE(δ)/A = [E(δ) − E(δ0 주)] / A × 16.0217663 J/m² · A = 1 단계 manifest 넓이 (gb_rigid_separation read 와 같다) · 보정 없음",
           "gates": {"V1①": {"metric": "|W_UMA^rigid − W_DFT^rigid| (δ 10 · DFT 주 k)", "value_J_m2": d10, "threshold_J_m2": V1_TOL, "pass": g1},
                     "V1②": {"metric": "ΔE(δ)/A RMSE (15 점)", "value_J_m2": rmse, "threshold_J_m2": V1_RMSE_MAX, "pass": g2, "n": len(uma)}},
           "V1_pass": g1 and g2, "stage1_G3": g3,
           "⛔": "게이트 표만 (|Δ| · RMSE) — W 값 · 곡선은 봉인 파일에만 · 화면에는 통과 / 못 넘음만"}
    if out_json:
        _dump(out_json, tab)
    if not quiet:
        w = {True: "통과", False: "못 넘음"}
        print(f"V1 ① {w[g1]} · ② {w[g2]} → V1 {w[g1 and g2]}" + (f" · 게이트 표 → {out_json}" if out_json else ""), flush=True)
    return tab


# ─────────────────────────────── 훑기 — 순수 함수 (고르기 규칙) ───────────────────────────────
def best_gap(rows):
    """⑥ 한 후보의 강체 단일점 줄들 → 최저 E 의 {delta_A, E_eV} · 다 건너뛰었으면 None."""
    ok = [r for r in rows if "E_eV" in r and math.isfinite(r["E_eV"])]
    if not ok:
        return None
    r = min(ok, key=lambda r: (r["E_eV"], r["delta_A"]))
    return {"delta_A": r["delta_A"], "E_eV": r["E_eV"]}


def rank_groups(cands, best):
    """⑦ 묶음 (꼴 × 종결) 마다 최저 δ 의 E 순서 → {묶음: [cid…]} (④ 다시 보기 전)."""
    g = {}
    for c in cands:
        b = best.get(c["cid"])
        if b is not None:
            g.setdefault(c["group"], []).append((b["E_eV"], c["cid"]))
    return {k: [cid for _, cid in sorted(v)] for k, v in sorted(g.items())}


def pick_top(ids, ok_fn, k=TOP_K):
    """⑦ 순서대로 ④ 를 다시 보고 통과한 것만 k 개 → (고른 것, 뺀 것 [{cid, best}])."""
    acc, drop = [], []
    for cid in ids:
        if len(acc) >= k:
            break
        good, why = ok_fn(cid)
        if good:
            acc.append(cid)
        else:
            drop.append({"cid": cid, "best": why})
    return acc, drop


def separable(gap1):
    """입계 1 이 z 면 하나로 갈리는가 (접어도 알갱이가 안 섞인다) — V3 입력 · 열기의 전제."""
    return gap1 > MARGIN_MIN


def fit_c(pts, lo=min(C_SCAN), hi=max(C_SCAN)):
    """⑧ (Δc, E) 점들 → 맞춤 이차식의 [lo, hi] 안 최저 Δc. 점 < 3 이면 Δc 0 (다듬지 않음). 끝이면 표지."""
    xs = np.array([p[0] for p in pts], float)
    ys = np.array([p[1] for p in pts], float)
    if len(xs) < 3:
        return {"dc_A": 0.0, "how": f"점 {len(xs)} 개 (< 3) — 다듬지 않음", "flag": True, "n": len(xs)}
    a, b, c = np.polyfit(xs, ys, 2)
    cand = [lo, hi]
    if a > 0:
        v = -b / (2.0 * a)
        if lo - EPS <= v <= hi + EPS:
            cand.append(float(v))
    q = [a * x * x + b * x + c for x in cand]
    x = cand[int(np.argmin(q))]
    edge = abs(x - lo) < 1e-9 or abs(x - hi) < 1e-9
    return {"dc_A": float(x), "how": "맞춤 이차식 최저 — 훑기 구간 끝 (구간 밖일 수 있다)" if edge else "맞춤 이차식 꼭짓점",
            "flag": bool(edge), "coef": [float(a), float(b), float(c)], "n": len(xs)}


def choose(states, A):
    """⑨ 수렴한 상태 → 고른 상태 · 근접 (Δσ = ΔE/(2A) ≤ 0.01 J/m²) · 진 꼴의 최저 · 미수렴 뺌. 상태 = {sid, variant, E_eV, converged}."""
    ok = sorted([s for s in states if s["converged"]], key=lambda s: (s["E_eV"], s["sid"]))
    dropped = [s["sid"] for s in states if not s["converged"]]
    if not ok:
        return {"chosen": None, "near": [], "lost_variant_min": None, "dsigma_J_m2": {}, "ranked": [], "dropped_unconverged": dropped}
    e0 = ok[0]["E_eV"]
    ds = {s["sid"]: (s["E_eV"] - e0) / (2.0 * A) * JM2 for s in ok}
    near = [s["sid"] for s in ok if ds[s["sid"]] <= SIGMA_NEAR + EPS]
    lose = [s for s in ok if s["variant"] != ok[0]["variant"]]
    return {"chosen": ok[0]["sid"], "near": near, "lost_variant_min": lose[0]["sid"] if lose else None,
            "dsigma_J_m2": ds, "ranked": [s["sid"] for s in ok], "dropped_unconverged": dropped}


def near_summary(near, w_of, variant_of, chosen_variant):
    """⑨ 근접 상태의 W 범위 — 전체 · 고른 꼴만 둘 다 (카드 ⑨ '근접은 다 낸다' 와 '진 꼴의 최저는 기록만' 이 겹칠 때 고르지 않는다).
    w_of[sid] = W 또는 None (미수렴 · 못 엶) · variant_of[sid] = 꼴."""
    ws = [w_of[s] for s in near if w_of.get(s) is not None]
    same = [w_of[s] for s in near if w_of.get(s) is not None and variant_of.get(s) == chosen_variant]
    lost = [s for s in near if variant_of.get(s) != chosen_variant]
    return {"n": len(near), "n_with_W": len(ws), "range_J_m2": [min(ws), max(ws)] if ws else None,
            "range_same_variant_J_m2": [min(same), max(same)] if same else None, "lost_variant_near": lost}


def w_sep(e_open, e_bound, A):
    """W_sep = [E(열린 · 이완) − E(입계 · 이완)] / A (J/m²) — 카드 §1b · eV."""
    return (e_open - e_bound) / A * JM2


def thick_layers(d):
    """⑫ 알갱이마다 더할 화학식 층 수 = ceil(5 Å / d)."""
    return int(math.ceil(THICK_ADD_A / d - 1e-9))


def thick_decision(w_thin, w_thick):
    """⑫ |ΔW| ≤ 0.01 J/m² → 얇은 셀 그대로 · 아니면 두꺼운 셀이 주 셀."""
    if w_thin is None or w_thick is None:
        return {"pass": None, "main": "thin", "why": "W 가 없어 판정 못 함 (미수렴) — 얇은 셀 그대로 · 표지"}
    dw = abs(w_thick - w_thin)
    p = dw <= THICK_TOL + EPS
    return {"pass": p, "main": "thin" if p else "thick", "dW_J_m2": dw}


# ─────────────────────────────── 훑기 — 기하 ───────────────────────────────
def unwrap_grains(at, lab):
    """알갱이 표지로 z 를 펼친다 — 알갱이 1 ∈ [−c/4, 3c/4) · 알갱이 2 ∈ [c/4, 5c/4) (입계 1 = 셀 경계 · 입계 2 = c/2)."""
    c = float(at.cell.array[2, 2])
    z = at.positions[:, 2].copy()
    m1, m2 = lab == 0, lab == 1
    z[m1] = np.mod(z[m1] - c / 4 + c / 2, c) - c / 2 + c / 4
    z[m2] = np.mod(z[m2] - 3 * c / 4 + c / 2, c) - c / 2 + 3 * c / 4
    return z


def gb_gaps(at, lab):
    """(입계 1 틈 · 입계 2 틈) Å — 펼친 z 의 알갱이 끝 사이 (음수 = 두 알갱이가 z 로 겹친다)."""
    z = unwrap_grains(at, lab)
    c = float(at.cell.array[2, 2])
    return float(z[lab == 0].min() + c - z[lab == 1].max()), float(z[lab == 1].min() - z[lab == 0].max())


def shift_c(at, lab, dc):
    """⑧ c → c + Δc — 알갱이 2 를 Δc/2 올려 두 입계에 같게 (알갱이 안은 그대로)."""
    a = at.copy()
    z = unwrap_grains(a, lab)
    z[lab == 1] += dc / 2.0
    p = a.positions.copy()
    p[:, 2] = z
    cell = a.cell.array.copy()
    cell[2, 2] += dc
    a.set_cell(cell, scale_atoms=False)
    a.positions = p
    return a


def recentre(at, lab):
    """입계 1 가운데를 z 0 ≡ c 로 · z ∈ [0, c) 로 접는다 → (구조, 입계 1 틈). 틈 ≤ MARGIN_MIN 이면 접을 때 알갱이가 섞일 수 있다 (부르는 쪽이 본다)."""
    a = at.copy()
    z = unwrap_grains(a, lab)
    c = float(a.cell.array[2, 2])
    zt, zb = float(z[lab == 1].max()), float(z[lab == 0].min()) + c
    gap1 = zb - zt
    p = a.positions.copy()
    p[:, 2] = np.mod(z - 0.5 * (zt + zb), c)
    a.positions = p
    return a, gap1


def open_cell(at):
    """⑩ 셀 경계 입계를 c + OPEN_DELTA 로 (데카르트 좌표 그대로) — recentre 뒤에만 부른다."""
    a = at.copy()
    cell = a.cell.array.copy()
    cell[2, 2] += OPEN_DELTA
    a.set_cell(cell, scale_atoms=False)
    return a


def open_delta_check():
    """UMA 열린 상태 δ = DFT 쪽 (gb_rigid_separation.OPEN_DELTA_A · 2 단계 이완 길) δ — 다르면 V3 과 같은 기하가 아니다. 없으면 None."""
    v = getattr(G, "OPEN_DELTA_A", None)
    if v is not None and abs(float(v) - OPEN_DELTA) > 1e-9:
        raise Refuse(f"열린 상태 δ: UMA {OPEN_DELTA} ≠ DFT 쪽 {v} Å — 같은 기하로 열어야 한다 (카드 §1b)")
    return v


def _d3(geoms):
    f = D3_IMPL or getattr(G, "d3_geoms", None)
    if f is None:
        return None, "D3 없음 (gb_rigid_separation.d3_geoms 가 없다 — DFT 쪽과 같은 길이 없어 D3 를 안 낸다)"
    return f(geoms)


def _atm(at):
    return (ATM_IMPL or U.atm_term)(at)


# ─────────────────────────────── 훑기 — 후보 파일 · 이완 ───────────────────────────────
def bulk_gate(C, want_bulk_sha=B.COMP1_SHA256):
    """개정 1 ① — 후보 파일 (gb_csl_bicrystal build) 의 벌크 sha256 = 카드 벌크 comp1 V0 일 때만 (아니면 BulkRefuse · 종료 8).
    want_bulk_sha (실행기 BULK_SHA256 · --bulk_sha256) 도 카드 값이어야 한다 (두 곳 결박). 반환 후보 파일의 벌크 기록."""
    if want_bulk_sha != B.COMP1_SHA256:
        raise BulkRefuse(f"--bulk_sha256 {str(want_bulk_sha)[:16]}… ≠ 카드 벌크 comp1 V0 {B.COMP1_SHA256[:16]}… (개정 1 ① — 다른 벌크는 안 받는다)")
    got = (C.get("bulk") or {}).get("sha256")
    if got != want_bulk_sha:
        raise BulkRefuse(f"후보 파일 벌크 sha256 {str(got)[:16]}… ≠ 카드 벌크 comp1 V0 {want_bulk_sha[:16]}… — "
                         "후보 파일을 comp1 로 다시 만든다 (gb_csl_bicrystal.py build · 개정 1 ①)")
    return C["bulk"]


NEED = ("plane", "u1", "u2", "d_A", "area_A2", "n_layers", "nd_A", "gaps_A", "sets", "s", "oriented_bulk")


def load_candidates(path, want_sha=None):
    h = _sha(path)
    if want_sha and h != want_sha:
        raise Refuse(f"후보 파일 sha256 불일치 ({h[:16]} ≠ {want_sha[:16]})")
    C = json.load(open(path, encoding="utf-8"))
    if C.get("schema") != "gb_csl_candidates/v1":
        raise Refuse(f"후보 파일 꼴 {C.get('schema')} ≠ gb_csl_candidates/v1")
    miss = [k for k in NEED if k not in C]
    if miss:
        raise Refuse(f"후보 파일에 {miss} 가 없다 (gb_csl_bicrystal.py build 가 만든 파일이 아니다)")
    if tuple(round(float(x), 6) for x in C["gaps_A"]) != tuple(GAPS):
        raise Refuse(f"⑥ 간격 격자 {C['gaps_A']} ≠ 카드 {list(GAPS)}")
    if abs(C["nd_A"] - C["n_layers"] * C["d_A"]) > 1e-6:
        raise Refuse("nd ≠ 층 수 × d")
    return C, h


def cand_list(C):
    out = []
    for si, rec in enumerate(C["sets"]):
        for tr in rec["translations"]:
            g = f"{rec['variant']}_t{rec['term']}"
            out.append({"cid": f"{g}_i{tr['i']}_j{tr['j']}", "set": si, "group": g, "variant": rec["variant"], "term": rec["term"],
                        "t": [float(x) for x in tr["t_A"]], "i": tr["i"], "j": tr["j"]})
    if len({c["cid"] for c in out}) != len(out):
        raise Refuse("후보 이름이 겹친다 (꼴 · 종결 · i · j)")
    return out


def build(C, cand, delta, grain=None, nd=None):
    rec = C["sets"][cand["set"]]
    syms, pos = grain if grain is not None else (rec["grain1"]["symbols"], np.array(rec["grain1"]["positions"], float))
    return B.assemble(syms, pos, np.array(C["u1"], float), np.array(C["u2"], float), C["nd_A"] if nd is None else nd,
                      cand["variant"], np.array(cand["t"], float), delta)


def _pc_ob(C):
    from ase import Atoms
    ob = C["oriented_bulk"]
    o = Atoms(ob["symbols"], positions=ob["positions"], cell=ob["cell"], pbc=True)
    return {"u1": np.array(C["u1"], float), "u2": np.array(C["u2"], float), "s": np.array(C["s"], float), "d": float(C["d_A"])}, o


def grain_consistent(C, si):
    """후보 파일의 알갱이 1 = make_grain(벌크, n, z0) 인지 (⑫ 를 같은 알갱이로 두껍게 하려면)."""
    pc, ob = _pc_ob(C)
    rec = C["sets"][si]
    syms, pos = B.make_grain(ob, pc, C["n_layers"], rec["z0_A"])
    g = rec["grain1"]
    return syms == g["symbols"] and np.abs(np.asarray(pos) - np.asarray(g["positions"], float)).max() <= 1e-5


def _read_relaxed(xp, ref):
    from ase.io import read
    a = read(xp)
    if a.get_chemical_symbols() != ref.get_chemical_symbols():
        raise SlabError(f"{xp}: 원자 순서 · 원소가 시작 구조와 다르다")
    if np.abs(a.cell.array - ref.cell.array).max() > 1e-6:
        raise SlabError(f"{xp}: 셀이 바뀌었다 (셀 고정 이완이어야)")
    a.set_cell(ref.cell.array, scale_atoms=False)
    a.set_pbc(True)
    return a


def relax_job(at, calc, d, job, meta, quiet=False, count=None):
    """relax_masked (이온만 · 셀 고정 · FIRE 0.02 · 3,000) — 같은 시작 구조로 끝난 폴더면 다시 안 돌린다. 반환 (raw, 끝 구조)."""
    os.makedirs(d, exist_ok=True)
    h = struct_hash(at)
    ip, rp, xp = (os.path.join(d, x) for x in ("init.json", "raw_result.json", "relaxed.extxyz"))
    if all(os.path.exists(x) for x in (ip, rp, xp)):
        try:
            I, R = json.load(open(ip, encoding="utf-8")), json.load(open(rp, encoding="utf-8"))
            if I.get("init_sha256") == h and R.get("relaxed_sha256") == _sha(xp):
                if count is not None:
                    count["이어"] += 1
                return R, _read_relaxed(xp, at)
        except (OSError, ValueError):
            pass
    for x in (rp, xp):
        if os.path.exists(x):
            os.remove(x)
    _dump(ip, {"init_sha256": h, "job": job, "n_atoms": len(at), "meta": meta})
    raw, _ = U.relax_masked(at, [], [], calc, d, job_id=job, fmax=FMAX, steps=STEPS, optimizer=OPT, progress_s=60.0, quiet=quiet)
    if count is not None:
        count["새로"] += 1
    return raw, _read_relaxed(xp, at)


def _sp(at, calc, d, job):
    os.makedirs(d, exist_ok=True)
    return U.single_points([at], calc, d, job_id=job, quiet=True)[0]["E_eV"]


def write_state(at, lab, stem, meta):
    m = {**meta, "grain_labels": [int(x) for x in lab], "open_plane": "셀 경계 (z = 0 ≡ c) — gb_rigid_separation prepare --relax 가 연다"}
    return B.write_structure(at, stem, m)


def _relpath(p):
    ap = os.path.abspath(p)
    return os.path.relpath(ap, REPO) if ap.startswith(REPO + os.sep) else _home_scrub(ap)


def sweep(cand_path, out, calc_kind="uma", device="cuda", want_sha=None, preflight=False, quiet=False, want_bulk_sha=B.COMP1_SHA256):
    """§4 ⑥–⑫ → 봉인. 반환 (종료 코드, sha256 | None). 6 = 후보 0 · 벌크가 comp1 V0 가 아니면 BulkRefuse (preflight 전 · 종료 8)."""
    C, csha = load_candidates(cand_path, want_sha)
    bulk = bulk_gate(C, want_bulk_sha)
    cands = cand_list(C)
    plane = C["plane"]
    A = float(C["area_A2"])
    sets_ok = {si: grain_consistent(C, si) for si in range(len(C["sets"]))}
    n_sp = len(cands) * len(GAPS)
    if preflight:
        print(f"preflight ✓ · {plane} · 후보 {len(cands)} · 묶음 {len({c['group'] for c in cands})} · 강체 단일점 ≤ {n_sp} · "
              f"알갱이 다시 만들기 일치 {sum(sets_ok.values())}/{len(sets_ok)} · 원자 {C.get('n_atoms')} · 벌크 sha256 {bulk['sha256'][:16]}… (comp1 V0)")
        return 0, None
    sealed = os.path.join(out, f"sweep_{plane}.json")
    if os.path.exists(sealed):
        raise Refuse(f"이미 봉인 파일이 있다 ({sealed}) — 봉인을 덮어쓰지 않는다")
    os.makedirs(out, exist_ok=True)
    mp = os.path.join(out, "sweep_meta.json")
    if os.path.exists(mp) and json.load(open(mp, encoding="utf-8")).get("candidates_sha256") != csha:
        raise Refuse("이 폴더는 다른 후보 파일로 시작했다 (sweep_meta.json) — 이어 돌리지 않는다")
    _dump(mp, {"candidates_sha256": csha, "plane": plane, "card": CARD})
    prog = Progress(out, "sweep", plane=plane, done=0, total=len(cands), n_unconv=0, n_skip_overlap=0, n_drop_eq=0)
    flags, cnt = [], {"이어": 0, "새로": 0}
    rec = {"schema": SWEEP_SCHEMA, "card": CARD, "tool": "tools/wad/gb_theta_uma.py sweep", "plane": plane,
           "csl": C.get("csl"), "candidates": {"path": _relpath(cand_path), "sha256": csha, "n": len(cands)}, "bulk": bulk,
           "settings": {"fmax_eV_A": FMAX, "steps": STEPS, "optimizer": OPT, "cell": "고정 · 이온만", "gaps_A": list(GAPS), "top_k": TOP_K,
                        "c_scan_A": list(C_SCAN), "n_refine": N_REFINE, "sigma_near_J_m2": SIGMA_NEAR, "open_delta_A": OPEN_DELTA,
                        "thick_add_A": THICK_ADD_A, "thick_tol_J_m2": THICK_TOL, "area_A2": A, "dsigma": "ΔE / (2A) (입계 둘)",
                        "corrections": "없음"},
           "⛔": SEAL_NOTE}
    if not cands:
        prog.set(verdict="후보 0", sealed_sha256="")
        for k, _ in STAGES:
            prog.stage(k, "멈춤" if k == "s6" else "대기")
        rec.update({"verdict": "후보 0 — 만들기 규칙 ①–⑤ · ④ 를 넘은 후보가 없다 (gb_csl_bicrystal build 의 counts)", "counts": C.get("counts")})
        h = _seal(sealed, rec)
        print(f"후보 0 — 훑을 것 없음 · 봉인 → {sealed} · sha256 {h}", flush=True)
        return 6, h
    rec["open_delta_dft_side_A"] = open_delta_check()
    calc, info = make_calc_bound(calc_kind, device)
    rec["calc"] = info
    if not quiet:
        print(f"[{_ts()}] 훑기 {plane} 시작 · 후보 {len(cands)} · 묶음 {len({c['group'] for c in cands})} · 강체 단일점 ≤ {n_sp}", flush=True)

    # ⑥ 강체 단일점 (이어 돌리기: rigid.jsonl)
    prog.stage("s6", "진행")
    rp = os.path.join(out, "rigid.jsonl")
    done = {}
    if os.path.exists(rp):
        for ln in open(rp, encoding="utf-8"):
            if ln.strip():
                r = json.loads(ln)
                done[(r["cid"], r["delta_A"])] = r
    with open(rp, "a", encoding="utf-8") as fh:
        for k, c in enumerate(cands):
            todo = []
            for d in GAPS:
                if (c["cid"], d) in done:
                    continue
                at, lab = build(C, c, d)
                ov = B.overlap_min(at, lab)
                if ov < B.OVERLAP_MIN:
                    r = {"cid": c["cid"], "delta_A": d, "skip": "겹침 (다른 알갱이 쌍 < 1.5 Å)", "overlap_min_A": round(ov, 3)}
                    done[(c["cid"], d)] = r
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
                else:
                    todo.append((d, at))
            if todo:
                prog.set(current=c["cid"], current_dir="s6")
                rows = U.single_points([a for _, a in todo], calc, os.path.join(out, "s6"), job_id=c["cid"], quiet=True)
                for (d, _), r in zip(todo, rows):
                    if not math.isfinite(r["E_eV"]):
                        prog.stage("s6", "멈춤")
                        raise SlabError(f"⑥ {c['cid']} δ {d}: 유한하지 않은 에너지")
                    rr = {"cid": c["cid"], "delta_A": d, "E_eV": r["E_eV"]}
                    done[(c["cid"], d)] = rr
                    fh.write(json.dumps(rr) + "\n")
                fh.flush()
            nskip = sum(1 for r in done.values() if "skip" in r)
            prog.set(done=k + 1, n_skip_overlap=nskip)
            prog.say(f"⑥ 강체 단일점 · 후보 {k + 1}/{len(cands)} · 건너뜀 (겹침) {nskip}", every=0 if k + 1 == len(cands) else 60, quiet=quiet)
    best = {c["cid"]: best_gap([r for (cid, _), r in done.items() if cid == c["cid"]]) for c in cands}
    nodelta = [cid for cid, b in best.items() if b is None]
    if nodelta:
        flags.append(f"⑥ 모든 δ 가 겹쳐 뺀 후보 {len(nodelta)}")
    prog.stage("s6", "끝")

    # ⑦ 묶음마다 최저 10 · 그 δ 에서 ④ 다시 보기
    prog.stage("s7", "진행")
    ranked = rank_groups(cands, best)
    byid = {c["cid"]: c for c in cands}
    top, drop_eq = {}, []

    def eq_ok(cid):
        at, _ = build(C, byid[cid], best[cid]["delta_A"])
        eq = B.equal_gb(at)
        return eq["ok"], (eq.get("op") if eq["ok"] else eq.get("best"))
    for g, ids in ranked.items():
        top[g], dr = pick_top(ids, eq_ok)
        drop_eq += dr
    prog.set(n_drop_eq=len(drop_eq))
    if drop_eq:
        flags.append(f"⑦ 최저 δ 에서 ④ 가 걸려 뺀 후보 {len(drop_eq)}")
    prog.stage("s7", "끝")
    prog.say(f"⑦ 묶음 {len(top)} · 고른 후보 {sum(len(v) for v in top.values())} · ④ 로 뺌 {len(drop_eq)}", every=0, quiet=quiet)

    # ⑧ 이완 (10 개)
    prog.stage("s8", "진행")
    states, atoms_of = {}, {}
    todo8 = [(g, cid) for g, ids in top.items() for cid in ids]
    prog.set(done=0, total=len(todo8))
    for k, (g, cid) in enumerate(todo8):
        c = byid[cid]
        at, lab = build(C, c, best[cid]["delta_A"])
        sid = cid
        d = os.path.join(out, "s8", sid)
        prog.set(current=sid, current_dir=os.path.relpath(d, out))
        raw, fin = relax_job(at, calc, d, sid, {"stage": "⑧", "cid": cid, "delta_A": best[cid]["delta_A"]}, quiet=quiet, count=cnt)
        states[sid] = {"sid": sid, "cid": cid, "group": g, "variant": c["variant"], "term": c["term"], "set": c["set"], "delta_A": best[cid]["delta_A"],
                       "dc_A": 0.0, "c_A": float(at.cell.array[2, 2]), "E_eV": raw["E_final_eV"], "converged": bool(raw["converged_fmax"]),
                       "steps": raw["steps_taken"], "dir": os.path.relpath(d, out), "kind": "이완", "relaxed_sha256": raw["relaxed_sha256"]}
        atoms_of[sid] = (fin, lab)
        prog.set(done=k + 1, n_unconv=sum(1 for s in states.values() if not s["converged"]))
        prog.say(f"⑧ 이완 {k + 1}/{len(todo8)}", every=0 if k + 1 == len(todo8) else 60, quiet=quiet)
    if os.environ.get("GB_THETA_TEST_STOP") == "s8":     # 시험용 — 이어 돌리기 확인 (⑧ 뒤에 멈춘다)
        raise SystemExit(9)
    prog.stage("s8", "끝")

    # ⑧ c 다듬기 (묶음마다 수렴한 최저 3)
    prog.stage("s8c", "진행")
    cfit, cscan = {}, []
    todo_c = []
    for g in top:
        conv = sorted([s for s in states.values() if s["group"] == g and s["converged"] and s["kind"] == "이완"], key=lambda s: (s["E_eV"], s["sid"]))
        todo_c += [s["sid"] for s in conv[:N_REFINE]]
    prog.set(done=0, total=len(todo_c))
    for k, sid in enumerate(todo_c):
        s0 = states[sid]
        base, lab = atoms_of[sid]
        pts = [(0.0, s0["E_eV"])]
        for dc in C_SCAN:
            a2 = shift_c(base, lab, dc)
            d = os.path.join(out, "s8c", f"{sid}_c{dc:+.2f}")
            prog.set(current=f"{sid} Δc {dc:+.2f}", current_dir=os.path.relpath(d, out))
            raw, _ = relax_job(a2, calc, d, f"{sid}_c{dc:+.2f}", {"stage": "⑧c", "sid": sid, "dc_A": dc}, quiet=quiet, count=cnt)
            cscan.append({"sid": sid, "dc_A": dc, "E_eV": raw["E_final_eV"], "converged": bool(raw["converged_fmax"]), "dir": os.path.relpath(d, out)})
            if raw["converged_fmax"]:
                pts.append((dc, raw["E_final_eV"]))
        f = fit_c(pts)
        cfit[sid] = f
        if f["flag"]:
            flags.append(f"⑧ c 다듬기 {sid}: {f['how']}")
        a3 = shift_c(base, lab, f["dc_A"])
        rid = f"{sid}_cfin"
        d = os.path.join(out, "s8c", rid)
        raw, fin = relax_job(a3, calc, d, rid, {"stage": "⑧c 끝", "sid": sid, "dc_A": f["dc_A"]}, quiet=quiet, count=cnt)
        states[rid] = {**s0, "sid": rid, "dc_A": f["dc_A"], "c_A": float(a3.cell.array[2, 2]), "E_eV": raw["E_final_eV"],
                       "converged": bool(raw["converged_fmax"]), "steps": raw["steps_taken"], "dir": os.path.relpath(d, out), "kind": "다듬음",
                       "relaxed_sha256": raw["relaxed_sha256"], "refines": sid}
        atoms_of[rid] = (fin, lab)
        if raw["converged_fmax"]:
            s0["kind"] = "다듬기 전 (기록만)"
        else:   # 다듬은 이완이 미수렴 — 수렴한 다듬기 전 상태 (처음 c) 를 고르기에 그대로 둔다 (카드에 없는 해석 · 표지)
            flags.append(f"⑧ c 다듬기 {sid}: 다듬은 뒤 미수렴 — 다듬기 전 상태 (처음 c) 를 고르기에 둔다")
        lower =[p for p in pts if raw["converged_fmax"] and p[1] < raw["E_final_eV"] - 1e-4]
        if lower:
            flags.append(f"⑧ c 다듬기 {sid}: 다듬은 뒤가 훑기 점보다 높다 ({len(lower)} 점)")
        prog.set(done=k + 1, n_unconv=sum(1 for s in states.values() if not s["converged"]))
        prog.say(f"⑧ c 다듬기 {k + 1}/{len(todo_c)}", every=0 if k + 1 == len(todo_c) else 60, quiet=quiet)
    prog.stage("s8c", "끝")

    # ⑨ 고르기
    prog.stage("s9", "진행")
    pool = [s for s in states.values() if s["kind"] in ("이완", "다듬음")]
    ch = choose(pool, A)
    if ch["dropped_unconverged"]:
        flags.append(f"⑨ 미수렴이라 뺀 상태 {len(ch['dropped_unconverged'])}")
    if ch["chosen"] is None:
        prog.stage("s9", "멈춤")
        rec.update({"verdict": "수렴한 상태 없음 — 고르지 못함", "states": list(states.values()), "flags": flags})
        h = _seal(sealed, rec)
        print(f"⚠ 수렴한 상태 없음 · 봉인 → {sealed} · sha256 {h}", flush=True)
        return 7, h
    if ch["lost_variant_min"] is None:
        flags.append("⑨ 진 꼴의 상태 없음 (한 꼴만 남았다)")
    prog.stage("s9", "끝")
    prog.say(f"⑨ 고름 · 근접 (Δσ ≤ {SIGMA_NEAR}) {len(ch['near'])} · 미수렴 뺌 {len(ch['dropped_unconverged'])}", every=0, quiet=quiet)

    # ⑩ 열기 (고른 상태 + 근접)
    prog.stage("s10", "진행")
    opened = {}
    prog.set(done=0, total=len(ch["near"]))

    def open_one(sid, at, lab, tag):
        a_c, gap1 = recentre(at, lab)
        r = {"sid": sid, "gap1_A": gap1, "W_sep_uma_J_m2": None, "W_sep_uma_d3_J_m2": None, "ATM_J_m2": None, "flags": []}
        if not separable(gap1):
            r["flags"].append("입계 1 이 z 면 하나로 안 갈린다 — 열기 · V3 입력으로 못 씀")
            return r, a_c, None
        d = os.path.join(out, "s10", tag)
        e_b = _sp(a_c, calc, os.path.join(d, "bound_sp"), f"{tag}_bound")
        s = states.get(sid)
        if s is not None and abs(e_b - s["E_eV"]) > TI_TOL_EV:
            r["flags"].append("다시 놓은 입계 상태 단일점이 이완 끝과 다르다 (평행 이동 불변 점검)")
        a_o = open_cell(a_c)
        raw, fin = relax_job(a_o, calc, os.path.join(d, "open"), f"{tag}_open", {"stage": "⑩", "sid": sid}, quiet=quiet, count=cnt)
        r.update({"E_bound_eV": e_b, "E_open_eV": raw["E_final_eV"], "open_converged": bool(raw["converged_fmax"]), "open_steps": raw["steps_taken"],
                  "open_dir": os.path.relpath(os.path.join(d, "open"), out)})
        if raw["converged_fmax"]:
            r["W_sep_uma_J_m2"] = w_sep(raw["E_final_eV"], e_b, A)
        else:
            r["flags"].append("열린 상태 이완 미수렴 — W 칸 비움")
        e3, note = _d3({"b": (a_c.get_chemical_symbols(), a_c.positions.tolist(), a_c.cell.array.tolist()),
                        "o": (fin.get_chemical_symbols(), fin.positions.tolist(), fin.cell.array.tolist())})
        r["d3_note"] = f"{note} — 이 도구: UMA 기하 (입계 = 다시 놓은 입계 상태 · 열린 = 열린 상태 UMA 이완 끝)"
        if e3 and r["W_sep_uma_J_m2"] is not None:
            r["D3_J_m2"] = (e3["o"] - e3["b"]) * G.RY_EV / A * JM2
            r["W_sep_uma_d3_J_m2"] = r["W_sep_uma_J_m2"] + r["D3_J_m2"]
        ab, ao = _atm(a_c), _atm(fin)
        if ab is not None and ao is not None:
            r["ATM_J_m2"] = (ao - ab) / A * JM2
        return r, a_c, fin

    open_atoms = {}
    for k, sid in enumerate(ch["near"]):
        at, lab = atoms_of[sid]
        prog.set(current=sid, current_dir=os.path.join("s10", sid, "open"))
        r, a_c, fin = open_one(sid, at, lab, sid)
        opened[sid] = r
        open_atoms[sid] = (a_c, fin, lab)
        for f in r["flags"]:
            flags.append(f"⑩ {sid}: {f}")
        prog.set(done=k + 1)
        prog.say(f"⑩ 열기 {k + 1}/{len(ch['near'])}", every=0, quiet=quiet)
    cv = states[ch["chosen"]]["variant"]
    near_w = near_summary(ch["near"], {s: opened[s]["W_sep_uma_J_m2"] for s in ch["near"]}, {s: states[s]["variant"] for s in ch["near"]}, cv)
    for s_ in near_w["lost_variant_near"]:
        opened[s_]["flags"].append("진 꼴 상태가 근접 (Δσ ≤ 0.01) 안 — 카드 ⑨ '근접은 다 낸다' 와 '진 꼴 최저는 기록만' 이 겹친다 · 범위는 둘 다 적는다")
        flags.append(f"⑨ 진 꼴 근접 {s_} — W 범위를 전체 · 고른 꼴만 둘 다 적었다 (카드 결정 대기)")
    prog.stage("s10", "끝")

    # ⑫ 두께 탐침 (고른 상태)
    prog.stage("s12", "진행")
    s = states[ch["chosen"]]
    thick = {"sid": s["sid"], "k_layers": thick_layers(float(C["d_A"]))}
    th_atoms = None
    if not sets_ok[s["set"]]:
        thick.update({"pass": None, "main": "thin", "why": "후보 파일 알갱이가 다시 만든 알갱이와 다르다 — 두께 탐침 못 함 · 얇은 셀 그대로 · 표지"})
        flags.append("⑫ 두께 탐침 못 함 (알갱이 다시 만들기 불일치)")
    else:
        pc, ob = _pc_ob(C)
        n2 = int(C["n_layers"]) + thick["k_layers"]
        rset = C["sets"][s["set"]]
        g2 = B.make_grain(ob, pc, n2, rset["z0_A"])
        de = s["delta_A"] + s["dc_A"] / 2.0
        at2, lab2 = build(C, byid[s["cid"]], de, grain=g2, nd=n2 * float(C["d_A"]))
        thick.update({"n_layers": n2, "n_atoms": len(at2), "delta_eff_A": de, "overlap_min_A": round(B.overlap_min(at2, lab2), 3)})
        d = os.path.join(out, "s12")
        prog.set(current=f"{s['sid']} 두께", current_dir=os.path.join("s12", "bound"))
        raw, fin = relax_job(at2, calc, os.path.join(d, "bound"), f"{s['sid']}_thick", {"stage": "⑫", "sid": s["sid"], "n_layers": n2},
                             quiet=quiet, count=cnt)
        thick.update({"E_eV": raw["E_final_eV"], "converged": bool(raw["converged_fmax"]), "steps": raw["steps_taken"]})
        if not raw["converged_fmax"]:
            thick.update({"pass": None, "main": "thin", "why": "두꺼운 셀 입계 상태 미수렴 — 판정 못 함 · 얇은 셀 그대로 · 표지"})
            flags.append("⑫ 두꺼운 셀 이완 미수렴")
        else:
            states[f"{s['sid']}_thick"] = {**{k: s[k] for k in ("cid", "group", "variant", "term", "set")}, "sid": f"{s['sid']}_thick", "delta_A": de,
                                           "dc_A": 0.0, "c_A": float(at2.cell.array[2, 2]), "E_eV": raw["E_final_eV"], "converged": True,
                                           "steps": raw["steps_taken"], "dir": os.path.relpath(os.path.join(d, "bound"), out),
                                           "kind": "두께 탐침 (⑫ · 고르기 밖)", "relaxed_sha256": raw["relaxed_sha256"], "n_layers": n2}
            prog.set(current_dir=os.path.join("s10", f"{s['sid']}_thick", "open"))
            r2, a_c2, fin2 = open_one(f"{s['sid']}_thick", fin, lab2, f"{s['sid']}_thick")
            thick["open"] = r2
            th_atoms = (a_c2, fin2, lab2)
            thick.update(thick_decision(opened[s["sid"]]["W_sep_uma_J_m2"], r2["W_sep_uma_J_m2"]))
            if thick["pass"] is None:
                flags.append("⑫ W 가 없어 두께 판정 못 함")
    prog.stage("s12", "끝")
    prog.say(f"⑫ 두께 탐침 {({True: '통과', False: '걸림', None: '판정 못 함'})[thick.get('pass')]} → 주 셀 {thick['main']}", every=0, quiet=quiet)

    # 봉인 — 구조 먼저 (sha256 을 봉인 JSON 에)
    prog.stage("seal", "진행")
    sd = os.path.join(out, "states")
    os.makedirs(sd, exist_ok=True)
    files = {}
    pmeta = {"plane": plane, "csl": C.get("csl"), "candidates_sha256": csha, "card": CARD, "tool": "tools/wad/gb_theta_uma.py sweep",
             "calc": {k: info.get(k) for k in ("calc", "model", "task", "inference_settings")}}

    def meta_of(sid, extra):
        st = states.get(sid, {})
        return {**pmeta, **{k: st.get(k) for k in ("cid", "variant", "term", "delta_A", "dc_A", "c_A")}, "sid": sid,
                "t_A": byid[st["cid"]]["t"] if st.get("cid") in byid else None, **extra}
    a_c, fin, lab = open_atoms[ch["chosen"]]
    files.update(write_state(a_c, lab, os.path.join(sd, f"{plane}_thin_bound"), meta_of(ch["chosen"], {"state": "입계 · UMA 이완 끝 · 얇은 셀"})))
    if fin is not None:
        files.update(write_state(fin, lab, os.path.join(sd, f"{plane}_thin_open"), meta_of(ch["chosen"], {"state": "열린 · UMA 이완 끝 · 얇은 셀"})))
    if th_atoms is not None:
        files.update(write_state(th_atoms[0], th_atoms[2], os.path.join(sd, f"{plane}_thick_bound"),
                                 meta_of(ch["chosen"], {"state": "입계 · UMA 이완 끝 · 두꺼운 셀 (⑫)", "n_layers": thick.get("n_layers")})))
        if th_atoms[1] is not None:
            files.update(write_state(th_atoms[1], th_atoms[2], os.path.join(sd, f"{plane}_thick_open"),
                                     meta_of(ch["chosen"], {"state": "열린 · UMA 이완 끝 · 두꺼운 셀 (⑫)"})))
    main_tag = "thick" if thick.get("main") == "thick" else "thin"
    for suf in ("bound", "open"):
        for ext in (".json", ".xyz", ".vasp"):
            srcf = os.path.join(sd, f"{plane}_{main_tag}_{suf}{ext}")
            if os.path.exists(srcf):
                shutil.copyfile(srcf, os.path.join(sd, f"{plane}_main_{suf}{ext}"))
                files[f"{plane}_main_{suf}{ext}"] = _sha(srcf)
    v3b = []
    for i, sid in enumerate(ch["ranked"][:V3B_N], start=1):
        at, lab = atoms_of[sid]
        a_c, gap1 = recentre(at, lab)
        if not separable(gap1):    # 개정 1 V3b = 입계 상태 SCF (주기 셀 · 접어도 같은 구조) — 셋 다 쓴다 (0b9f7ec3 은 뺐다)
            flags.append(f"V3b {sid}: 입계 1 이 z 면 하나로 안 갈린다 — V3b (입계 상태 SCF) 에는 쓴다 · 열기 (⑩ · V3) 에는 못 씀")
        files.update(write_state(a_c, lab, os.path.join(sd, f"{plane}_v3b_{i}"), meta_of(sid, {"state": f"입계 · UMA 이완 끝 · V3b {i} 번째 낮은 상태"})))
        v3b.append(sid)
    files["rigid.jsonl"] = _sha(rp)
    rec.update({"calc": info, "flags": flags, "relax_count": cnt,
                "rigid": {"file": "rigid.jsonl", "n_rows": len(done), "n_skip_overlap": sum(1 for r in done.values() if "skip" in r),
                          "best": best, "no_delta": nodelta},
                "top": top, "drop_eq": drop_eq, "states": list(states.values()), "cscan": cscan, "cfit": cfit, "choice": ch,
                "open": opened, "near_W": near_w, "thickness": thick, "main_cell": main_tag, "v3b": v3b, "v3b_rule": V3B_SELECT,
                "chosen": {"sid": ch["chosen"], "variant": s["variant"], "term": s["term"], "cid": s["cid"],
                           "W_sep_uma_J_m2": (thick["open"]["W_sep_uma_J_m2"] if main_tag == "thick" else opened[ch["chosen"]]["W_sep_uma_J_m2"]),
                           "W_sep_uma_d3_J_m2": (thick["open"]["W_sep_uma_d3_J_m2"] if main_tag == "thick" else opened[ch["chosen"]]["W_sep_uma_d3_J_m2"])},
                "lost_variant_min": ch["lost_variant_min"], "files_sha256": files, "verdict": "봉인 끝"})
    h = _seal(sealed, rec)
    prog.set(sealed_sha256=h, verdict="봉인 끝", n_near=len(ch["near"]), thick=({True: "통과", False: "걸림", None: "판정 못 함"})[thick.get("pass")],
             main_cell=main_tag, n_flags=len(flags))
    prog.stage("seal", "끝")
    if not quiet:
        for f in flags:
            print(f"⚠ {f}", flush=True)
        print(f"봉인 → {sealed} · sha256 {h} · 이완 새로 {cnt['새로']} · 이어 {cnt['이어']}", flush=True)
    return 0, h


# ─────────────────────────────── V3b (개정 1 · DFT SCF 입력 · 판정) ───────────────────────────────
def v3b_states(sealed, sha, allow_mock=False, want_bulk_sha=B.COMP1_SHA256):
    """V3b 출발 — 봉인 훑기 (sweep_<면>.json) 의 sha256 (+ .sha256 옆 파일) · 꼴 · '봉인 끝' · 계산기 uma · 면 111 · 벌크 comp1 V0 ·
    v3b = 고르기 순위 앞 셋 · 고른 상태 = 순위 1 · 상태 파일 sha256 = 봉인 기록 · meta sid 를 본다 (allow_mock = 시험 · 계산기 · 면만 푼다).
    반환 (봉인 기록, 봉인 sha256, [(순위, sid, 상태 기록, 구조 파일)])."""
    got = _sha(sealed)
    if sha != got:
        raise Refuse(f"봉인 훑기 sha256 불일치 ({got[:16]} ≠ {str(sha)[:16]}) — V3b 입력을 만들지 않는다")
    side = sealed + ".sha256"
    side_h = open(side, encoding="utf-8").read().split()[0] if os.path.exists(side) else got
    if side_h != got:
        raise Refuse("V3b: 봉인 옆 파일 (.sha256) 과 봉인 sha256 이 다르다")
    R = json.load(open(sealed, encoding="utf-8"))
    if R.get("schema") != SWEEP_SCHEMA:
        raise Refuse(f"봉인 꼴 {R.get('schema')} ≠ {SWEEP_SCHEMA}")
    if R.get("verdict") != "봉인 끝":
        raise Refuse(f"봉인 판정 '{R.get('verdict')}' — '봉인 끝' 인 훑기만 (후보 0 · 수렴 상태 없음 봉인은 V3b 를 못 만든다)")
    if not allow_mock and (R.get("calc") or {}).get("calc") != "uma":
        raise Refuse(f"봉인 계산기 = {(R.get('calc') or {}).get('calc')} — UMA 훑기만 (가짜 계산기는 시험용)")
    if R.get("plane") != V3B_PLANE and not allow_mock:
        raise Refuse(f"면 {R.get('plane')} — V3b 는 Σ3 (111) 만 (개정 1)")
    bsha = (R.get("bulk") or {}).get("sha256")
    if bsha != want_bulk_sha or want_bulk_sha != B.COMP1_SHA256:
        raise BulkRefuse(f"봉인 훑기 벌크 sha256 {str(bsha)[:16]}… ≠ 카드 벌크 comp1 V0 {B.COMP1_SHA256[:16]}… (개정 1 ①)")
    ch = R.get("choice") or {}
    v3b, ranked = list(R.get("v3b") or []), list(ch.get("ranked") or [])
    if len(v3b) != V3B_N or v3b != ranked[:V3B_N]:
        raise Refuse(f"V3b 셋 {v3b} ≠ 고르기 순위 앞 {V3B_N} {ranked[:V3B_N]} — 셋이 다 있어야 만든다")
    if ch.get("chosen") != v3b[0]:
        raise Refuse(f"고른 상태 {ch.get('chosen')} ≠ V3b 순위 1 {v3b[0]}")
    states = {st["sid"]: st for st in R.get("states") or []}
    files = R.get("files_sha256") or {}
    sd = os.path.join(os.path.dirname(os.path.abspath(sealed)), "states")
    out = []
    for i, sid in enumerate(v3b, start=1):
        st = states.get(sid)
        if st is None or not st.get("converged"):
            raise Refuse(f"V3b {sid}: 봉인 상태 기록이 없거나 미수렴")
        name = f"{R['plane']}_v3b_{i}.json"
        p = os.path.join(sd, name)
        if not os.path.exists(p) or files.get(name) is None or _sha(p) != files[name]:
            raise Refuse(f"V3b 구조 {name}: 없거나 sha256 ≠ 봉인 기록")
        if (json.load(open(p, encoding="utf-8")).get("meta") or {}).get("sid") != sid:
            raise Refuse(f"V3b 구조 {name}: meta sid ≠ {sid}")
        out.append((i, sid, st, p))
    return R, got, out


def v3b_r0(nat, texts, r0_from=None):
    """R0.txt 본문 + 기록 — 탐침 전 = 장 수마다 none (본 런은 RC 5 · 탐침 PROBE=1 은 LIMIT_GB 만 읽는다) ·
    r0_from = 탐침 잡 폴더 (r0_probe.txt · SHA256SUMS): 탐침이 돈 입력 sha256 = 이 입력 · STEP 줄 = V3b 꼬리표 · 끝 줄 하나일 때만 그 끝 줄을 옮긴다."""
    lim = G.RELAX_GATES["R0_mem_per_card_GB"]
    head = ["# R0 — θ 카드 개정 1 B R0 식 (V3b): 장마다 M(N) = E_pw(N) + 1.7 GB · 탐침 실측 최대 + 1.1 GB 가 크면 그쪽 · ≤ LIMIT_GB ·"
            " 넘으면 N 4 · 4 도 넘으면 멈추고 묻는다",
            "# run_gb_relax_ibb.sbatch 가 NGPU 줄을 읽는다 — none 이면 본 런을 시작하지 않는다 (탐침 PROBE=1 은 LIMIT_GB 만) · SHA256SUMS 에 든다",
            f"N={nat}", f"LIMIT_GB={lim:g}"]
    lines = {g: f"NGPU={g} PER_CARD_GB=none BASIS={R0_PENDING}" for g in (1, 2, 3, 4)}
    info = {"file": "R0.txt", "limit_GB": lim, "formula": "M(N) = max(E_pw(N) + 1.7, 탐침 실측 최대 + 1.1) GB (θ 개정 1 B R0 식 · 교차)", "probe": None}
    if r0_from:
        pf, sf = os.path.join(r0_from, "r0_probe.txt"), os.path.join(r0_from, "SHA256SUMS")
        if not (os.path.isfile(pf) and os.path.isfile(sf)):
            raise Refuse("--r0_from 에 r0_probe.txt · SHA256SUMS 가 없다 (run_gb_relax_ibb.sbatch PROBE=1 잡 폴더를 준다)")
        sums = {}
        for ln in open(sf, encoding="utf-8"):
            t = ln.split()
            if len(t) == 2:
                sums[t[1].lstrip("*")] = t[0]
        bad = [tag for tag, txt in texts.items() if sums.get(tag + ".in") != G.sha256_text(txt)]
        if bad:
            raise Refuse(f"탐침이 돈 입력 sha256 ≠ 이 V3b 입력 ({bad}) — 같은 입력의 탐침만 옮긴다")
        L = open(pf, encoding="utf-8").read().splitlines()
        steps = [ln.split()[0][len("STEP="):] for ln in L if ln.startswith("STEP=")]
        if sorted(steps) != sorted(texts):
            raise Refuse(f"탐침 STEP 줄 {steps} ≠ V3b 꼬리표 {sorted(texts)} (덜 돈 탐침)")
        fins = [ln.strip() for ln in L if ln.startswith("NGPU=")]
        m = R0_PROBE_RE.match(fins[0]) if len(fins) == 1 else None
        if m is None:
            raise Refuse(f"탐침 끝 줄 'NGPU=<1–4> PER_CARD_GB=<값|none> BASIS=…' 이 하나가 아니다 ({len(fins)} 줄)")
        g, per, basis = m.groups()
        lines[int(g)] = f"NGPU={g} PER_CARD_GB={per} BASIS={basis}"
        info["probe"] = {"from": _relpath(r0_from), "r0_probe_sha256": _sha(pf), "sha256sums_sha256": _sha(sf), "ngpu": int(g),
                         "per_card_GB": None if per == "none" else float(per), "steps": sorted(steps)}
    return "\n".join(head + [lines[g] for g in (1, 2, 3, 4)]) + "\n", info


def v3b_prepare(sealed, sha, out, r0_from=None, allow_mock=False, want_bulk_sha=B.COMP1_SHA256):
    """V3b DFT SCF 입력 (01_v3b_1 · 02_v3b_2 · 03_v3b_3 .in · manifest.json · R0.txt · SHA256SUMS · PSEUDO_SHA256) — run_gb_relax_ibb.sbatch 가 돈다.
    입력 = gb_rigid_separation.write_input (2 단계 · 1 단계와 같은 줄 · k = ceil(20 Å / |a_i|)) 에서 tprnfor 한 줄만 뺀 SCF (δ 0 · 진공 없음).
    출력 폴더는 비어 있어야 (새 입력 = 새 폴더). 반환 manifest (에너지 없음)."""
    R, got, sts = v3b_states(sealed, sha, allow_mock, want_bulk_sha)
    if os.path.exists(out) and os.listdir(out):
        raise Refuse(f"출력 폴더가 비어 있지 않다 ({_relpath(out)}) — 새 입력은 새 폴더로")
    texts, rows, ref = {}, [], None
    for i, sid, st, p in sts:
        try:
            m, sites = G.load_structure(p)
            area, c0, cart = G.geometry(m, sites)
        except ValueError as e:
            raise Refuse(f"V3b 구조 {os.path.basename(p)}: {e}") from e
        els = [e for e, _ in cart]
        if ref is None:
            ref = (m, els, area)
        elif max(abs(m[r][q] - ref[0][r][q]) for r in range(2) for q in range(3)) > 1e-6 or sorted(els) != sorted(ref[1]):
            raise Refuse(f"V3b {sid}: 면내 셀 · 조성이 순위 1 과 다르다 (같은 후보 파일의 상태여야 · 같은 원자로 에너지를 맞댄다)")
        tag = f"{i:02d}_v3b_{i}"
        k = G.kmesh(m, G.KXL_MAIN)
        txt = G.write_input(tag, m, cart, 0.0, k)
        if txt.split("\n").count(V3B_DROP) != 1:
            raise Refuse("gb_rigid_separation.write_input 꼴이 바뀌었다 — tprnfor 줄이 하나가 아니다 (V3b 는 그 줄만 뺀다)")
        txt = "\n".join(ln for ln in txt.split("\n") if ln != V3B_DROP)
        bad = [w for w in V3B_FORBID if w in txt]
        if bad or "    calculation = 'scf'" not in txt.split("\n"):
            raise Refuse(f"V3b 입력에 {bad or 'calculation scf 없음'} — 2 단계와 같은 설정 · tprnfor · tstress · dipfield 없는 SCF 여야 (개정 1)")
        texts[tag] = txt
        rows.append({"tag": tag, "rank": i, "sid": sid, "cid": st.get("cid"), "variant": st.get("variant"), "term": st.get("term"),
                     "kind": st.get("kind"), "state": os.path.basename(p), "state_sha256": _sha(p), "c_A": round(c0, 6), "k": k})
    nat = len(ref[1])
    r0t, r0info = v3b_r0(nat, texts, r0_from)
    mock = (R.get("calc") or {}).get("calc") != "uma" or R.get("plane") != V3B_PLANE
    man = {"schema": V3B_SCHEMA, "mode": "v3b-scf", "tool": "tools/wad/gb_theta_uma.py v3b-prepare", "card": CARD, "amendment": B.AMEND1,
           "decision": B.AMEND1_DECISION, "rule": V3B_GATE_RULE, "selection": V3B_SELECT,
           "sweep": {"path": _relpath(sealed), "sha256": got, "plane": R.get("plane"), "calc": (R.get("calc") or {}).get("calc"),
                     "candidates_sha256": (R.get("candidates") or {}).get("sha256")},
           "bulk": R.get("bulk"), "mock": mock, "states": rows, "chosen_tag": rows[0]["tag"], "nat": nat, "area_A2": round(ref[2], 6),
           "composition": {e: ref[1].count(e) for e in sorted(set(ref[1]))},
           "settings": dict(G.SETTINGS, calc="scf (δ 0 · 진공 없음 · dipfield 없음 · tprnfor · tstress 없음 · gb_rigid_separation.write_input 에서 tprnfor 한 줄만 뺌)"),
           "gate": {"metric": "σ 차 = [E_DFT(고른 = 순위 1) − min E_DFT(셋)] [Ry] × 13.6057 / (2A) × 16.0217663 J/m²", "threshold_J_m2": V3B_TOL,
                    "pass": "고른 상태가 DFT 셋 중 최저이거나 σ 차 ≤ 0.02 J/m²"},
           "d3": "게이트 밖 · 기록만 (gb_rigid_separation.d3_geoms · 입력 기하)",
           "r0": r0info,
           "r1": "SCF 점이 R1 (미수렴 · JOB DONE 없음) 에 걸리면 처음부터 β 0.1 로 한 번 (개정 1 R1) — 이 도구는 그 입력을 아직 안 만든다 (v3b-judge 가 멈춘다 · 종료 3)",
           "chain": "01 → 02 → 03 · run_gb_relax_ibb.sbatch (한 점이라도 R1 을 못 넘으면 뒤 점은 안 돈다)"}
    os.makedirs(out, exist_ok=True)
    sums = []
    for tag, txt in texts.items():
        open(os.path.join(out, tag + ".in"), "w", encoding="utf-8").write(txt)
        sums.append(f"{G.sha256_text(txt)}  {tag}.in")
    mtxt = json.dumps(man, ensure_ascii=False, indent=1) + "\n"
    open(os.path.join(out, "manifest.json"), "w", encoding="utf-8").write(mtxt)
    open(os.path.join(out, "R0.txt"), "w", encoding="utf-8").write(r0t)
    sums += [f"{G.sha256_text(mtxt)}  manifest.json", f"{G.sha256_text(r0t)}  R0.txt"]
    open(os.path.join(out, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sums) + "\n")
    open(os.path.join(out, "PSEUDO_SHA256"), "w", encoding="utf-8").write("".join(f"{v}  {k}\n" for k, v in sorted(G.PSEUDO_SHA256.items())))
    return man


_NAT = re.compile(r"number of atoms/cell\s*=\s*(\d+)")


def v3b_judge(d, out_json=None, allow_mock=False, quiet=False):
    """V3b 판정 — 계산 폴더 (run_gb_relax_ibb.sbatch 잡 폴더: 봉인 사본 + NN_v3b_*.out) → 게이트 표. 화면 = 통과 / 못 넘음만 · 에너지는 어디에도 안 쓴다.
    거부: 탐침 폴더 (r0_probe.txt) · 봉인 sha256 (SHA256SUMS) · manifest 꼴 · 시험 봉인 (mock) · 봉인에 V3b 입력이 빠짐.
    판정 못 함 (종료 3): 출력이 R1 (미수렴 · JOB DONE 없음 · 없음) · SCF 한 점 (! 한 줄 · Final energy · bfgs 없음) · 원자 수 점검을 못 넘음."""
    if os.path.exists(os.path.join(d, "r0_probe.txt")):
        raise Refuse("탐침 폴더 (r0_probe.txt) — 출력이 잘렸다 · 판정하지 않는다 (본 런 폴더를 준다)")
    cs = G._check_sums(d)
    if not cs["pass"]:
        raise Refuse(f"입력 봉인 불일치 ({cs.get('bad') or cs.get('note')}) — 판정하지 않는다")
    mp = os.path.join(d, "manifest.json")
    man = json.load(open(mp, encoding="utf-8"))
    if man.get("schema") != V3B_SCHEMA or man.get("mode") != "v3b-scf":
        raise Refuse(f"V3b manifest 가 아니다 ({man.get('schema')} · {man.get('mode')})")
    if man.get("mock") and not allow_mock:
        raise Refuse("시험 봉인 (가짜 계산기 · 시험 면) 의 V3b — 판정하지 않는다")
    tags = [r["tag"] for r in man["states"]]
    listed = {ln.split()[1].lstrip("*") for ln in open(os.path.join(d, "SHA256SUMS"), encoding="utf-8") if len(ln.split()) == 2}
    if len(tags) != V3B_N or any(t + ".in" not in listed for t in tags) or "manifest.json" not in listed or man.get("chosen_tag") != tags[0]:
        raise Refuse("봉인 (SHA256SUMS) 에 V3b 입력 셋 · manifest 가 다 없거나 고른 상태 ≠ 순위 1")
    nat, A = int(man["nat"]), float(man["area_A2"])
    E, why = {}, {}
    for tag in tags:
        op = os.path.join(d, tag + ".out")
        r = G.parse_relax_out(op, nat)
        good, w = G.r1_check(r, "scf")
        w = list(w)
        if r.get("status") != "없음":
            mm = _NAT.search(open(op, errors="replace").read())
            if mm is None or int(mm.group(1)) != nat:
                w.append(f"원자 수 {mm.group(1) if mm else '없음'} ≠ manifest {nat}")
            if r["n_scf"] != 1:
                w.append(f"'!' 총에너지 줄 {r['n_scf']} 개 (SCF 한 점이어야)")
            if r["n_final_energy_lines"] or r["bfgs_converged"]:
                w.append("이완 출력 (Final energy · bfgs) — SCF 한 점이 아니다")
        if w:
            why[tag] = w
        else:
            E[tag] = r["E_last_Ry"]
    if why:
        raise CannotJudge("V3b 출력이 R1 · SCF 한 점 점검을 못 넘었다 — " + "; ".join(f"{t}: {' · '.join(v)}" for t, v in why.items())
                          + " · 개정 1 R1: SCF 점은 처음부터 β 0.1 로 한 번 (새 입력 · 새 폴더 · 이 도구는 그 입력을 아직 안 만든다)")
    ch = man["chosen_tag"]
    order = sorted(tags, key=lambda t: (E[t], t))
    gap = (E[ch] - E[order[0]]) * G.RY_EV / (2.0 * A) * JM2
    ok = gap <= V3B_TOL + EPS
    e3, note = _d3({t: G._input_geom(os.path.join(d, t + ".in")) for t in tags})
    d3rec = {"note": note, "in_gate": False}
    if e3:
        o3 = sorted(tags, key=lambda t: (E[t] + e3[t], t))
        g3 = (E[ch] + e3[ch] - E[o3[0]] - e3[o3[0]]) * G.RY_EV / (2.0 * A) * JM2
        d3rec.update({"order_with_d3": o3, "value_with_d3_J_m2": g3, "pass_with_d3": g3 <= V3B_TOL + EPS})
    tab = {"schema": V3B_GATES_SCHEMA, "card": CARD, "amendment": B.AMEND1, "tool": "tools/wad/gb_theta_uma.py v3b-judge",
           "inputs_sha256": {"manifest": _sha(mp), "sweep": (man.get("sweep") or {}).get("sha256"),
                             "outputs": {t: _sha(os.path.join(d, t + ".out")) for t in tags}},
           "definition": "σ 차 = [E_DFT(고른) − min E_DFT(셋)] [Ry] × 13.6057 / (2A) × 16.0217663 J/m² (A = manifest 넓이 · 주기 셀 입계 둘) · 보정 없음",
           "gates": {"V3b": {"metric": "σ 차 (고른 상태 − DFT 셋 최저)", "value_J_m2": gap, "threshold_J_m2": V3B_TOL, "pass": ok}},
           "V3b_pass": ok, "chosen_tag": ch, "chosen_is_dft_min": order[0] == ch, "dft_order": order, "uma_order": tags, "d3_record": d3rec,
           "rule": V3B_GATE_RULE, "⛔": "게이트 표만 (σ 차 · 순서) — 에너지는 출력 파일에만 · 화면에는 통과 / 못 넘음만"}
    if out_json:
        _dump(out_json, tab)
    if not quiet:
        print(f"V3b {({True: '통과', False: '못 넘음'})[ok]}" + (f" · 게이트 표 → {out_json}" if out_json else ""), flush=True)
    return tab


# ─────────────────────────────── 시험 고정물 ───────────────────────────────
def toy_candidates():
    """시험용 후보 파일 (fcc (100) 판 · 층마다 Li 하나 · S 하나 · LJ 평형 근처 · 4 층) — ref 알갱이만 아래층 하나를 Cl 로 바꿔 ④ 가 걸리게 · rot 는 2₁ 나사로 통과.
    물리 아님 (LJ 가 원소를 안 가른다) · 흐름 · 고르기 · 기하 · 봉인 · 이어 돌리기 시험만."""
    from ase import Atoms
    a = 3.62
    b, d = a / math.sqrt(2.0), a / 2.0
    u1, u2, s = np.array([2 * b, 0.0, 0.0]), np.array([0.0, b, 0.0]), np.array([b / 2, b / 2, d])
    ob = Atoms(["Li", "S"], positions=[[0.0, 0.0, 0.0], [b, 0.0, 0.0]], cell=[u1, u2, s], pbc=True)
    pc = {"u1": u1, "u2": u2, "s": s, "d": d}
    n, z0 = 4, d / 2.0
    syms, pos = B.make_grain(ob, pc, n, z0)
    tr = [{"i": 0, "j": 0, "t_A": [0.0, 0.0, 0.0]}, {"i": 1, "j": 1, "t_A": [b / 2, b / 2, 0.0]}, {"i": 1, "j": 0, "t_A": [b / 4, 0.0, 0.0]}]
    s_ref = list(syms)
    s_ref[int(np.lexsort((pos[:, 0], pos[:, 2]))[0])] = "Cl"     # ref 알갱이만 아래층 하나를 Cl → 입계 1 에 Cl 둘 · 입계 2 에 없음 (④ 걸림)
    sets = [{"variant": v, "term": 0, "z0_A": z0, "gap_width_A": d, "stoich_ok": True, "ps4_ok": True, "dipole_e_per_A": 0.0, "dipole_ok": True,
             "grain1": {"symbols": sy, "positions": np.round(pos, 6).tolist()}, "translations": [dict(t) for t in tr],
             "n_overlap": 0, "n_unequal": 0, "ops": {}} for v, sy in (("rot", list(syms)), ("ref", s_ref))]
    return {"schema": "gb_csl_candidates/v1", "plane": "toy", "csl": None, "u1": u1.tolist(), "u2": u2.tolist(), "d_A": d,
            "area_A2": float(np.linalg.norm(np.cross(u1, u2))), "n_layers": n, "nd_A": n * d, "n_atoms": 2 * n * 2, "t_grid": [2, 2],
            "gaps_A": list(GAPS), "terminations": [{"id": 0, "z0": z0, "width_A": d}], "sets": sets, "s": s.tolist(),
            "oriented_bulk": {"symbols": ob.get_chemical_symbols(), "positions": ob.positions.tolist(), "cell": ob.cell.array.tolist()},
            "counts": {"rot": {"candidates": 3}, "ref": {"candidates": 3}},
            "bulk": {"path": "시험 고정물 (벌크 아님 — 벌크 sha256 칸만 카드 값 · 개정 1 ① 게이트 시험용)", "sha256": B.COMP1_SHA256}}


def write_toy_candidates(dirpath, empty=False, bulk_sha=None):
    """시험 고정물 → <dir>/candidates_toy.json · SHA256SUMS (실행기 시험이 부른다). empty = 후보 0 판 · bulk_sha = 벌크 sha256 칸 (음성 시험 · 없으면 카드 값)."""
    os.makedirs(dirpath, exist_ok=True)
    C = toy_candidates()
    if bulk_sha is not None:
        C["bulk"]["sha256"] = bulk_sha
    if empty:
        for r in C["sets"]:
            r["translations"] = []
    p = os.path.join(dirpath, "candidates_toy.json")
    _dump(p, C)
    with open(os.path.join(dirpath, "SHA256SUMS"), "w", encoding="utf-8") as fh:
        fh.write(f"{_sha(p)}  candidates_toy.json\n")
    return p


# ─────────────────────────────── selftest ───────────────────────────────
def _selftest():
    import contextlib
    import io
    import tempfile
    from ase import Atoms
    global D3_IMPL, ATM_IMPL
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

    def raises(fn, exc=Refuse):
        try:
            fn()
        except exc:
            return True
        except Exception as e:  # noqa: BLE001
            print(f"    (다른 예외 {type(e).__name__}: {e})")
            return False
        return False

    T = tempfile.mkdtemp(prefix="gbtheta_")
    try:
        # ── P1 순수 함수 (고르기 규칙 · 카드 §4 · §5 숫자)
        ck("P1 V1 문턱 0.05 · RMSE 0.05 · 근접 0.01 · 두께 0.01 · 열기 10 Å · top 10 · c 훑기",
           (V1_TOL, V1_RMSE_MAX, SIGMA_NEAR, THICK_TOL, OPEN_DELTA, TOP_K, C_SCAN, N_REFINE) == (0.05, 0.05, 0.01, 0.01, 10.0, 10, (-0.5, -0.25, 0.25, 0.5), 3))
        ck("P1 이완 설정 (FIRE 0.02 · 3,000)", (FMAX, STEPS, OPT) == (0.02, 3000, "fire"))
        ck("P1 w_sep 식", abs(w_sep(-10.0, -11.0, 50.0) - 0.320435326) < 1e-9, w_sep(-10.0, -11.0, 50.0))
        ns = near_summary(["a", "b", "c", "d"], {"a": 0.30, "b": 0.36, "c": 0.25, "d": None}, {"a": "rot", "b": "rot", "c": "ref", "d": "rot"}, "rot")
        ck("P1 ⑨ 근접 범위 = 전체 · 고른 꼴만 둘 다 · 진 꼴 근접 적음 · W 없는 상태 뺌", ns["range_J_m2"] == [0.25, 0.36]
           and ns["range_same_variant_J_m2"] == [0.30, 0.36] and ns["lost_variant_near"] == ["c"] and ns["n_with_W"] == 3 and ns["n"] == 4, ns)
        rows = [{"delta_A": -0.5, "skip": "겹침"}, {"delta_A": 0.0, "E_eV": 1.0}, {"delta_A": 0.25, "E_eV": 0.5}, {"delta_A": 0.5, "E_eV": float("nan")}]
        ck("P1 ⑥ 최저 δ (겹침 · NaN 건너뜀)", best_gap(rows) == {"delta_A": 0.25, "E_eV": 0.5}, best_gap(rows))
        ck("N1 ⑥ 다 겹치면 None", best_gap([{"delta_A": 0.0, "skip": "겹침"}]) is None)
        ids = [f"c{i:02d}" for i in range(12)]
        acc, drop = pick_top(ids, lambda c: (c != "c01", "x"))
        ck("P1 ⑦ ④ 통과만 10 개 (뺀 것 적음)", acc == ["c00"] + ids[2:11] and drop == [{"cid": "c01", "best": "x"}], (acc, drop))
        rg = rank_groups([{"cid": "a", "group": "g"}, {"cid": "b", "group": "g"}, {"cid": "c", "group": "h"}, {"cid": "d", "group": "g"}],
                         {"a": {"E_eV": 2.0}, "b": {"E_eV": 1.0}, "c": {"E_eV": 0.0}, "d": None})
        ck("P1 ⑦ 묶음마다 E 순서 · 최저 δ 없는 후보 빠짐", rg == {"g": ["b", "a"], "h": ["c"]}, rg)
        f = fit_c([(x, 2.0 * (x - 0.1) ** 2 + 5.0) for x in (0.0,) + C_SCAN])
        ck("P1 ⑧ 2 차 맞춤 꼭짓점", abs(f["dc_A"] - 0.1) < 1e-9 and not f["flag"], f)
        f = fit_c([(x, -x * x) for x in (0.0,) + C_SCAN])
        ck("N1 ⑧ 위로 볼록 → 구간 끝 · 표지", abs(abs(f["dc_A"]) - 0.5) < 1e-12 and f["flag"], f)
        f = fit_c([(x, (x - 0.8) ** 2) for x in (0.0,) + C_SCAN])
        ck("N1 ⑧ 꼭짓점 훑기 밖 → +0.5 · 표지", abs(f["dc_A"] - 0.5) < 1e-12 and f["flag"], f)
        f = fit_c([(0.0, 1.0), (0.25, 0.5)])
        ck("N1 ⑧ 점 < 3 → 다듬지 않음 · 표지", f["dc_A"] == 0.0 and f["flag"], f)
        A = 50.0
        e = lambda ds: ds * 2.0 * A / JM2  # noqa: E731  Δσ (J/m²) → ΔE (eV)
        st = [{"sid": "s1", "variant": "rot", "E_eV": 0.0, "converged": True}, {"sid": "s2", "variant": "rot", "E_eV": e(0.008), "converged": True},
              {"sid": "s3", "variant": "rot", "E_eV": e(0.012), "converged": True}, {"sid": "s4", "variant": "ref", "E_eV": -1.0, "converged": False},
              {"sid": "s5", "variant": "ref", "E_eV": e(0.5), "converged": True}]
        ch = choose(st, A)
        ck("P1 ⑨ 고른 상태 = 수렴한 최저 (미수렴 뺌)", ch["chosen"] == "s1" and ch["dropped_unconverged"] == ["s4"], ch)
        ck("P1 ⑨ 근접 = Δσ = ΔE/(2A) ≤ 0.01 (0.008 안 · 0.012 밖)", ch["near"] == ["s1", "s2"], ch["near"])
        ck("P1 ⑨ 진 꼴의 최저 기록", ch["lost_variant_min"] == "s5", ch["lost_variant_min"])
        ck("N1 ⑨ 수렴한 상태 없음 → 못 고름", choose([dict(st[3])], A)["chosen"] is None)
        ck("P1 ⑫ 층 수 = ceil(5/d)", [thick_layers(x) for x in (5.82, 2.06, 2.25, 1.81, 5.0)] == [1, 3, 3, 3, 1],
           [thick_layers(x) for x in (5.82, 2.06, 2.25, 1.81, 5.0)])
        ck("P1 ⑫ |ΔW| 0.009 → 통과 (얇은 셀)", thick_decision(0.300, 0.309)["main"] == "thin")
        ck("N1 ⑫ |ΔW| 0.011 → 걸림 (두꺼운 셀이 주 셀)", thick_decision(0.300, 0.311)["main"] == "thick" and thick_decision(0.300, 0.311)["pass"] is False)
        ck("N1 ⑫ W 없음 → 판정 못 함", thick_decision(None, 0.3)["pass"] is None)
        try:
            okd = open_delta_check() in (None, 10.0)
        except Refuse:
            okd = False
        ck("P1 열린 상태 δ = DFT 쪽 (gb_rigid_separation.OPEN_DELTA_A 가 있으면 10 Å)", okd)
        had, v0 = hasattr(G, "OPEN_DELTA_A"), getattr(G, "OPEN_DELTA_A", None)
        G.OPEN_DELTA_A = 9.0
        try:
            ck("N1 DFT 쪽 열린 δ 가 다르면 → 거부", raises(open_delta_check))
        finally:
            if had:
                G.OPEN_DELTA_A = v0
            else:
                del G.OPEN_DELTA_A

        # ── P2 기하 (시험 고정물)
        C = toy_candidates()
        cands = cand_list(C)
        at0, lab = build(C, cands[0], 0.0)
        g1, g2 = gb_gaps(at0, lab)
        ck("P2 만든 직후 두 입계 틈 같음", abs(g1 - g2) < 1e-9, (g1, g2))
        a2 = shift_c(at0, lab, 0.4)
        h1, h2 = gb_gaps(a2, lab)
        ck("P2 ⑧ c + 0.4 → 두 입계 틈 + 0.2 씩", abs(h1 - g1 - 0.2) < 1e-9 and abs(h2 - g2 - 0.2) < 1e-9, (h1 - g1, h2 - g2))
        ck("P2 ⑧ c + 0.4 · 알갱이 1 그대로", abs(a2.cell.array[2, 2] - at0.cell.array[2, 2] - 0.4) < 1e-12
           and np.abs(unwrap_grains(a2, lab)[lab == 0] - unwrap_grains(at0, lab)[lab == 0]).max() < 1e-12)
        w = at0.copy()
        k1 = int(np.argmin(np.where(lab == 0, w.positions[:, 2], 1e9)))
        p = w.positions.copy()
        p[k1, 2] = -0.2
        w.positions = p
        w.wrap()                                     # 파일을 거쳐 접힌 꼴 (알갱이 1 원자가 셀 위쪽에)
        rc_, gap = recentre(w, lab)
        zc = rc_.positions[:, 2]
        cc = rc_.cell.array[2, 2]
        ck("P2 접힌 알갱이 1 원자 → 다시 놓으면 아래 (알갱이 1 쪽)", zc[k1] < cc / 2 and (zc[lab == 0] < cc / 2).all() and (zc[lab == 1] > cc / 2).all(),
           (zc[k1], cc))
        ck("P2 다시 놓은 뒤 입계 1 가운데 = 셀 경계", abs(zc[lab == 0].min() - (cc - zc[lab == 1].max())) < 1e-9 and separable(gap))
        o = open_cell(rc_)
        ck("P2 ⑩ 열기 = c + 10 · 데카르트 그대로", abs(o.cell.array[2, 2] - cc - 10.0) < 1e-12 and np.abs(o.positions - rc_.positions).max() == 0.0)
        bad_ = at0.copy()
        k2 = int(np.argmax(np.where(lab == 1, bad_.positions[:, 2], -1e9)))
        p = bad_.positions.copy()
        p[k2, 2] += 2.0                              # 알갱이 2 원자가 입계 1 을 넘어 알갱이 1 안으로
        bad_.positions = p
        ck("N2 입계 1 이 z 면으로 안 갈리면 separable 거짓", not separable(recentre(bad_, lab)[1]), recentre(bad_, lab)[1])
        ck("P2 후보 파일 알갱이 = 다시 만든 알갱이 (rot) · ref 는 Cl 로 바꿔 다름", grain_consistent(C, 0) and not grain_consistent(C, 1))

        # ── P3 UMA 결박 (make_calc 를 가짜로 — fairchem 없이 결박 규칙만)
        orig = U.make_calc
        env0 = {k: os.environ.pop(k) for k in ("HF_HUB_CACHE", "HF_HOME") if k in os.environ}
        base = {"calc": "uma", "model": "uma-s-1p1", "task": "omat", "inference_settings": "default", "d3": "없음 (시험용) — UMA 본 실행에서는 허용되지 않는다"}
        try:
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (None, {**base, "checkpoint": [{"path": os.path.expanduser("~/m/uma-s-1p1.pt"), "sha256": "a" * 64}]})
            _, inf = make_calc_bound("uma", "cpu")
            ck("P3 결박 · D3 문장 바꿈 · 홈 경로 줄임", inf["d3"] == D3_NOTE and inf["checkpoint"][0]["path"].startswith("~/"), inf)
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (None, {**base, "checkpoint": "⚠ 체크포인트 파일을 못 찾았다 — 결박 불가"})
            ck("N3 체크포인트 sha256 못 잼 → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (None, {**base, "task": "omol", "checkpoint": [{"path": "x", "sha256": "a" * 64}]})
            ck("N3 과제 omol → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
        finally:
            U.make_calc = orig
            os.environ.update(env0)

        # ── P4 V1 입력 (1 단계 원자료 사본 — .in · manifest · SHA256SUMS 만 · .out 은 안 읽는다)
        src0 = os.path.join(REPO, V1_SRC_DEFAULT)

        def v1copy(name):
            d = os.path.join(T, name)
            os.makedirs(d)
            for f in sorted(os.listdir(src0)):
                if f.endswith(".in") or f in ("manifest.json", "SHA256SUMS"):
                    shutil.copyfile(os.path.join(src0, f), os.path.join(d, f))
            return d

        def resum(d):
            with open(os.path.join(d, "SHA256SUMS"), "w", encoding="utf-8") as fh:
                for f in sorted(os.listdir(d)):
                    if f.endswith(".in"):
                        fh.write(f"{_sha(os.path.join(d, f))}  {f}\n")

        def edit_in(d, tag, fn):
            p_ = os.path.join(d, tag + ".in")
            L = open(p_, encoding="utf-8").read().splitlines()
            open(p_, "w", encoding="utf-8").write("\n".join(fn(L)) + "\n")
            resum(d)

        def edit_man(d, fn):
            p_ = os.path.join(d, "manifest.json")
            m = json.load(open(p_, encoding="utf-8"))
            fn(m)
            json.dump(m, open(p_, "w", encoding="utf-8"))

        def first_pos(L):
            return next(i for i, x in enumerate(L) if x.strip().startswith("ATOMIC_POSITIONS")) + 1

        def bump(L, dz):
            i = first_pos(L)
            t = L[i].split()
            L[i] = f"  {t[0]}  {t[1]}  {t[2]}  {float(t[3]) + dz:.10f}"
            return L
        d = v1copy("v1ok")
        man, main, kp, geoms, dd, shas = v1_load(d)
        ck("P4 V1 주 15 · 탐침 2 = δ0 · δ10 주 점 기하 (어긋남 0)", len(main) == 15 and [x["same_as"] for x in dd] == ["01_d00p00", "15_d10p00"]
           and max(x["max_dev_A"] for x in dd) <= PROBE_TOL, dd)
        from ase.io import read as aread
        for tg in ("01_d00p00", "15_d10p00"):
            ref = aread(os.path.join(d, tg + ".in"), format="espresso-in")
            sy, xyz, cell = geoms[tg]
            ck(f"P4 pw 입력 읽기 = ase espresso-in ({tg})", sy == ref.get_chemical_symbols() and np.abs(xyz - ref.positions).max() < 1e-8
               and np.abs(cell - ref.cell.array).max() < 1e-8)
        out = os.path.join(T, "v1out")
        h = v1_run(d, out, calc_kind="lj", device="cpu", quiet=True)
        S1 = json.load(open(os.path.join(out, SEALED_V1), encoding="utf-8"))
        ck("P4 V1 봉인 · .sha256 · 15 점 · 계산기 기록 · D3 문장", h == _sha(os.path.join(out, SEALED_V1))
           and open(os.path.join(out, SEALED_V1 + ".sha256")).read().split()[0] == h and len(S1["points"]) == 15
           and S1["calc"]["calc"] == "lj" and S1["calc"]["d3"] == D3_NOTE and len(S1["probe_dedupe"]) == 2)
        pg = dict(x.split("=", 1) for x in open(os.path.join(out, "progress.txt"), encoding="utf-8").read().splitlines())
        ck("P4 V1 progress (봉인 · 15/15 · sha256 · 단계 = V1 단일점 · 봉인 둘만)", pg.get("verdict") == "봉인 끝" and pg.get("done") == "15"
           and pg.get("sealed_sha256") == h and pg.get("stage_order") == "s6:V1 단일점,seal:봉인" and pg.get("stage.seal") == "끝"
           and not any(k.startswith("stage.s1") for k in pg), pg)
        ck("N4 이미 봉인 → 거부 (덮어쓰지 않는다)", raises(lambda: v1_run(d, out, calc_kind="lj", device="cpu", quiet=True)))
        d = v1copy("v1sha")
        open(os.path.join(d, "03_d00p50.in"), "a", encoding="utf-8").write("! 바뀜\n")
        ck("N4 입력 sha256 불일치 → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1probe")
        edit_in(d, "16_kp_d00p00", lambda L: bump(L, 1e-3))
        ck("N4 탐침 기하가 주 점과 1e-3 Å 다름 → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1main")
        edit_in(d, "05_d01p00", lambda L: bump(L, 0.01))
        ck("N4 주 점 데카르트 좌표가 δ 마다 다름 → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1area")
        edit_man(d, lambda m: m.update(area_A2=m["area_A2"] + 0.01))
        ck("N4 manifest 넓이 ≠ |a × b| → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1kind")
        edit_man(d, lambda m: m["points"][16].update(kind="main"))
        ck("N4 탐침을 주 점으로 적음 (주 16) → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1c0")
        edit_man(d, lambda m: m.update(c0_A=m["c0_A"] + 0.1))
        ck("N4 c ≠ c0 + δ → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1unit")
        edit_in(d, "02_d00p25", lambda L: [x.replace("ATOMIC_POSITIONS angstrom", "ATOMIC_POSITIONS bohr") for x in L])
        ck("N4 ATOMIC_POSITIONS bohr → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1few")
        edit_in(d, "02_d00p25", lambda L: L[:first_pos(L)] + L[first_pos(L) + 1:])
        ck("N4 좌표 줄 nat 보다 적음 → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1many")
        edit_in(d, "02_d00p25", lambda L: L[:first_pos(L)] + [L[first_pos(L)]] + L[first_pos(L):])
        ck("N4 좌표 줄 nat 보다 많음 → 거부", raises(lambda: v1_load(d)))

        # ── P5 V1 판정 (합성 봉인 · 합성 DFT 곡선 — 숫자는 시험용)
        Wt, lt, A1 = 0.4, 0.9, float(man["area_A2"])
        y = {dl: Wt * (1.0 - (1.0 + dl / lt) * math.exp(-dl / lt)) for dl in G.DELTAS}
        sv = {"schema": V1_SCHEMA, "area_A2": A1, "calc": {"calc": "uma"}, "points": [{"tag": f"p{i}", "delta_A": dl, "E_eV": -100.0 + y[dl] * A1 / JM2}
                                                                                    for i, dl in enumerate(G.DELTAS)]}
        sp_ = os.path.join(T, "sealed_syn.json")
        hs = _seal(sp_, sv)

        def mk_dft(off, g3="통과", drop=None, d0=0.0, area=None, sha=None, tag="x"):
            cp = os.path.join(T, f"pts_{tag}.csv")
            with open(cp, "w", encoding="utf-8", newline="") as fh:
                wtr = csv.writer(fh)
                wtr.writerow(G.POINT_CSV_COLS)
                for dl in G.DELTAS:
                    if dl == drop:
                        continue
                    v = d0 if dl == 0.0 else y[dl] + off
                    wtr.writerow([dl, repr(v)] + [""] * (len(G.POINT_CSV_COLS) - 2))
            rp_ = os.path.join(T, f"res_{tag}.json")
            json.dump({"게이트 (시험)": {"G3_수렴": {"판정": g3}}, "파일": {"db/x/" + os.path.basename(cp): {"sha256": sha or _sha(cp)}},
                       "계산": {"구조": {"area_A2": A1 if area is None else area}}}, open(rp_, "w", encoding="utf-8"), ensure_ascii=False)
            return cp, rp_

        def judge(off, **kw):
            cp, rp_ = mk_dft(off, **kw)
            return v1_judge(sp_, hs, cp, rp_, quiet=True)
        tb = judge(0.03, tag="a")
        ck("P5 V1 차 0.03 → ① · ② 통과", tb["gates"]["V1①"]["pass"] and tb["gates"]["V1②"]["pass"] and tb["V1_pass"], tb["gates"])
        tb = judge(0.0515, tag="b")
        ck("P5 V1 차 0.0515 → ① 못 넘음 · ② 통과 (RMSE 15 점 = 0.0498 · δ0 포함)", (not tb["gates"]["V1①"]["pass"]) and tb["gates"]["V1②"]["pass"],
           tb["gates"])
        tb = judge(0.05, tag="c")
        ck("P5 V1 차 = 0.05 → ① 통과 (≤)", tb["gates"]["V1①"]["pass"], tb["gates"]["V1①"])
        tb = judge(0.06, tag="d")
        ck("N5 V1 차 0.06 → ① · ② 못 넘음", not tb["gates"]["V1①"]["pass"] and not tb["gates"]["V1②"]["pass"] and not tb["V1_pass"])
        ck("P5 게이트 표에 W 칸 없음 (|Δ| · RMSE · 문턱만)", set(tb["gates"]["V1①"]) == {"metric", "value_J_m2", "threshold_J_m2", "pass"}
           and "points" not in tb and "E_eV" not in json.dumps(tb))
        cp, rp_ = mk_dft(0.03, tag="e")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            v1_judge(sp_, hs, cp, rp_)
        ck("P5 판정 화면 = 통과 / 못 넘음만 (숫자 없음)", "통과" in buf.getvalue() and not re.search(r"\d\.\d", buf.getvalue()), buf.getvalue())
        ck("N5 봉인 sha256 다름 → 거부", raises(lambda: v1_judge(sp_, "0" * 64, cp, rp_, quiet=True)))
        cp2, rp2 = mk_dft(0.03, drop=2.5, tag="f")
        ck("N5 DFT CSV 점 하나 빠짐 → 거부", raises(lambda: v1_judge(sp_, hs, cp2, rp2, quiet=True)))
        cp2, rp2 = mk_dft(0.03, d0=0.01, tag="g")
        ck("N5 DFT CSV δ0 ≠ 0 (정의 다름) → 거부", raises(lambda: v1_judge(sp_, hs, cp2, rp2, quiet=True)))
        cp2, rp2 = mk_dft(0.03, g3="걸림", tag="h")
        ck("N5 1 단계 G3 걸림 → 판정 못 함", raises(lambda: v1_judge(sp_, hs, cp2, rp2, quiet=True), CannotJudge))
        cp2, rp2 = mk_dft(0.03, sha="1" * 64, tag="i")
        ck("N5 CSV sha256 ≠ 1 단계 기록 → 거부", raises(lambda: v1_judge(sp_, hs, cp2, rp2, quiet=True)))
        cp2, rp2 = mk_dft(0.03, area=A1 + 0.01, tag="j")
        ck("N5 넓이 ≠ 1 단계 기록 → 거부", raises(lambda: v1_judge(sp_, hs, cp2, rp2, quiet=True)))
        ck("N5 가짜 계산기 (lj) 봉인 → 거부", raises(lambda: v1_judge(os.path.join(out, SEALED_V1), h, cp, rp_, quiet=True)))
        open(sp_ + ".sha256", "w").write("f" * 64 + "  sealed_syn.json\n")
        ck("N5 옆 파일 .sha256 이 다름 → 거부", raises(lambda: v1_judge(sp_, hs, cp, rp_, quiet=True)))

        # ── P6 훑기 (시험 고정물 · LJ · 가짜 D3 · ATM)
        D3_IMPL = lambda geoms: ({k: 1e-4 * float(np.asarray(v[2])[2][2]) for k, v in geoms.items()}, "시험 D3 (c 에 비례 · 물리 아님)")  # noqa: E731
        ATM_IMPL = lambda at: 1e-4 * float(at.cell.array[2, 2])  # noqa: E731
        sw = os.path.join(T, "sw")
        cpath = write_toy_candidates(os.path.join(sw, "in"))
        csha = _sha(cpath)
        ck("N6 후보 sha256 다름 → 거부", raises(lambda: load_candidates(cpath, "0" * 64)))
        Cg = toy_candidates()
        Cg["gaps_A"] = list(GAPS[:-1])
        pg_ = os.path.join(T, "cand_gaps.json")
        _dump(pg_, Cg)
        ck("N6 ⑥ 간격 격자 ≠ 카드 → 거부", raises(lambda: load_candidates(pg_)))
        Cn = toy_candidates()
        Cn["nd_A"] += 0.1
        pn_ = os.path.join(T, "cand_nd.json")
        _dump(pn_, Cn)
        ck("N6 nd ≠ 층 수 × d → 거부", raises(lambda: load_candidates(pn_)))
        ck("P6 preflight (계산 0)", sweep(cpath, os.path.join(T, "pf"), calc_kind="lj", device="cpu", preflight=True, quiet=True) == (0, None)
           and not os.path.exists(os.path.join(T, "pf")))
        o1 = os.path.join(sw, "out")
        os.environ["GB_THETA_TEST_STOP"] = "s8"
        try:
            ck("P6 ⑧ 뒤 멈춤 (시험 고리)", raises(lambda: sweep(cpath, o1, calc_kind="lj", device="cpu", quiet=True), SystemExit))
        finally:
            os.environ.pop("GB_THETA_TEST_STOP", None)
        Cm = toy_candidates()
        Cm["sets"][0]["translations"][2]["t_A"] = [0.5, 0.0, 0.0]
        pm_ = os.path.join(T, "cand_other.json")
        _dump(pm_, Cm)
        ck("N6 같은 폴더에 다른 후보 파일 → 거부 (이어 돌리지 않는다)", raises(lambda: sweep(pm_, o1, calc_kind="lj", device="cpu", quiet=True)))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc, hsw = sweep(cpath, o1, calc_kind="lj", device="cpu", want_sha=csha)
        R = json.load(open(os.path.join(o1, "sweep_toy.json"), encoding="utf-8"))
        ck("P6 훑기 봉인 · .sha256", rc == 0 and hsw == _sha(os.path.join(o1, "sweep_toy.json"))
           and open(os.path.join(o1, "sweep_toy.json.sha256")).read().split()[0] == hsw and R["verdict"] == "봉인 끝", (rc, R.get("verdict")))
        ck("P6 이어 돌리기 — ⑧ 이완 셋은 다시 안 돌림", R["relax_count"]["이어"] >= 3, R["relax_count"])
        ck("P6 화면 = 진행만 (소수 셋째 자리 숫자 없음)", not re.search(r"-?\d+\.\d{3,}", buf.getvalue()), re.findall(r"-?\d+\.\d{3,}", buf.getvalue())[:3])
        ck("P6 ⑥ 단일점 줄 6 × 9 · 겹침 건너뜀 3 (δ −0.5)", R["rigid"]["n_rows"] == 54 and R["rigid"]["n_skip_overlap"] == 3, R["rigid"]["n_skip_overlap"])
        ck("P6 ⑦ ref 후보는 ④ 다시 보기에서 다 빠짐 · rot 3", sorted(x["cid"] for x in R["drop_eq"]) == sorted(c["cid"] for c in cands if c["variant"] == "ref")
           and len(R["top"]["rot_t0"]) == 3 and R["top"]["ref_t0"] == [], (R["top"], len(R["drop_eq"])))
        kinds = [s["kind"] for s in R["states"]]
        ck("P6 ⑧ 다듬음 3 · 다듬기 전 3 · c 훑기 12", kinds.count("다듬음") == 3 and kinds.count("다듬기 전 (기록만)") == 3 and len(R["cscan"]) == 12, kinds)
        ck("P6 ⑨ 고른 상태 = 다듬은 상태 중 최저 · 진 꼴 없음 기록", R["chosen"]["variant"] == "rot" and R["lost_variant_min"] is None
           and R["choice"]["chosen"] == min((s for s in R["states"] if s["kind"] in ("이완", "다듬음") and s["converged"]), key=lambda s: s["E_eV"])["sid"])
        oc = R["open"][R["choice"]["chosen"]]
        ck("P6 ⑩ W · D3 (사후 · 같은 기하) · ATM 기록", oc["W_sep_uma_J_m2"] is not None
           and abs(oc["W_sep_uma_d3_J_m2"] - oc["W_sep_uma_J_m2"] - 1e-3 * G.RY_EV / R["settings"]["area_A2"] * JM2) < 1e-9
           and abs(oc["ATM_J_m2"] - 1e-3 / R["settings"]["area_A2"] * JM2) < 1e-9, oc)
        th = R["thickness"]
        ck("P6 ⑫ 두께 탐침 (+3 층 · 28 원자 · 판정 · 주 셀)", th["k_layers"] == 3 and th["n_layers"] == 7 and th["n_atoms"] == 28
           and th["pass"] in (True, False) and R["main_cell"] == ("thin" if th["pass"] else "thick"), {k: th.get(k) for k in ("k_layers", "n_layers", "pass")})
        sd = os.path.join(o1, "states")
        names = ("toy_main_bound.json", "toy_main_bound.xyz", "toy_main_bound.vasp", "toy_main_open.json", "toy_thin_bound.json", "toy_thick_bound.json",
                 "toy_v3b_1.json", "rigid.jsonl")
        ck("P6 봉인 파일 sha256 = 실제 파일", all(R["files_sha256"].get(n) == _sha(os.path.join(sd if n != "rigid.jsonl" else o1, n)) for n in names),
           [n for n in names if R["files_sha256"].get(n) is None])
        m_, sites = G.load_structure(os.path.join(sd, "toy_main_bound.json"))
        area, c0, cart = G.geometry(m_, [(e_ if e_ in G.SPECIES else "Li", f_) for e_, f_ in sites])
        lab_ = np.array(json.load(open(os.path.join(sd, "toy_main_bound.json"), encoding="utf-8"))["meta"]["grain_labels"])
        zz = np.array([q[2] for _, q in cart])
        ck("P6 주 셀 입계 상태 = load_structure 로 접어도 알갱이 1 아래 · 2 위 (V3 열기와 같은 꼴)", (zz[lab_ == 0] < c0 / 2).all() and (zz[lab_ == 1] > c0 / 2).all())
        pg = dict(x.split("=", 1) for x in open(os.path.join(o1, "progress.txt"), encoding="utf-8").read().splitlines())
        ck("P6 progress (단계 끝 · 봉인 sha256 · 단계 순서 8)", pg.get("stage.seal") == "끝" and pg.get("sealed_sha256") == hsw and pg.get("stage.s12") == "끝"
           and len(pg.get("stage_order", "").split(",")) == 8 and not re.search(r"\d\.\d{3,}", "".join(pg.values())), pg)
        ck("N6 봉인 뒤 다시 → 거부", raises(lambda: sweep(cpath, o1, calc_kind="lj", device="cpu", quiet=True)))
        calc, _ = U.make_calc("lj", "cpu", "none")
        cnt = {"이어": 0, "새로": 0}
        rd = os.path.join(T, "rj")
        x1, _ = build(C, cands[0], 0.0)
        relax_job(x1, calc, rd, "a", {}, quiet=True, count=cnt)
        relax_job(x1, calc, rd, "a", {}, quiet=True, count=cnt)
        x2 = x1.copy()
        p = x2.positions.copy()
        p[0, 0] += 0.1
        x2.positions = p
        relax_job(x2, calc, rd, "a", {}, quiet=True, count=cnt)
        ck("P6 이어 돌리기 = 같은 시작 구조만 (같은 셀 · 원자 하나 0.1 Å 다름 → 다시 돈다)", cnt == {"이어": 1, "새로": 2}, cnt)
        x3, _ = build(C, cands[0], 0.25)
        relax_job(x3, calc, rd, "a", {}, quiet=True, count=cnt)
        ck("P6 셀이 다른 시작 구조 → 다시 돈다", cnt == {"이어": 1, "새로": 3}, cnt)
        open(os.path.join(rd, "relaxed.extxyz"), "a", encoding="utf-8").write("\n")
        relax_job(x3, calc, rd, "a", {}, quiet=True, count=cnt)
        ck("N6 끝 구조 파일이 raw_result 의 sha256 과 다름 → 다시 돈다", cnt == {"이어": 1, "새로": 4}, cnt)
        # ⑧ 다듬은 이완이 다 미수렴 (시험 고리 · 끝 이완만) → 다듬기 전 상태가 고르기에 남고 표지 — 빼면 '수렴한 상태 없음' 으로 잘못 멈춘다
        rj0 = relax_job

        def rj_unconv(at, calc_, d, job, meta, quiet=False, count=None):
            raw, fin = rj0(at, calc_, d, job, meta, quiet=quiet, count=count)
            return ({**raw, "converged_fmax": False} if job.endswith("_cfin") else raw), fin
        globals()["relax_job"] = rj_unconv
        try:
            rcu, _ = sweep(cpath, os.path.join(T, "unconv_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            globals()["relax_job"] = rj0
        Ru = json.load(open(os.path.join(T, "unconv_out", "sweep_toy.json"), encoding="utf-8"))
        ku = [s["kind"] for s in Ru["states"]]
        ck("N6 ⑧ 다듬음 미수렴 → 다듬기 전 상태를 고르기에 둠 · 표지 3", rcu == 0 and ku.count("다듬기 전 (기록만)") == 0
           and (Ru.get("choice") or {}).get("chosen") in {s["refines"] for s in Ru["states"] if s.get("refines")}
           and sum("다듬은 뒤 미수렴" in f for f in Ru["flags"]) == 3, (rcu, ku.count("다듬기 전 (기록만)"), (Ru.get("choice") or {}).get("chosen")))
        pe = write_toy_candidates(os.path.join(T, "empty_in"), empty=True)
        rc0, h0 = sweep(pe, os.path.join(T, "empty_out"), calc_kind="lj", device="cpu", quiet=True)
        R0 = json.load(open(os.path.join(T, "empty_out", "sweep_toy.json"), encoding="utf-8"))
        ck("N6 후보 0 → 종료 6 · '후보 0' 봉인", rc0 == 6 and R0["verdict"].startswith("후보 0") and h0 == _sha(os.path.join(T, "empty_out", "sweep_toy.json")))
        # ── P7 개정 1 ① 벌크 게이트 (훑기) · V3b (봉인 훑기 → DFT SCF 입력 셋 · R0 · 판정) — 시험 봉인 (lj · toy) 은 allow_mock 으로만
        ck("P7 훑기 기록 = 벌크 comp1 V0 sha256 · v3b = 고르기 순위 앞 셋 · 고른 = 순위 1",
           R["bulk"]["sha256"] == B.COMP1_SHA256 and len(R["v3b"]) == 3 and R["v3b"] == R["choice"]["ranked"][:3] and R["v3b"][0] == R["choice"]["chosen"],
           (R.get("bulk"), R["v3b"], R["choice"]["ranked"]))
        pwb = write_toy_candidates(os.path.join(T, "wrong_bulk"), bulk_sha="0" * 64)
        ck("N7 후보 파일 벌크 sha256 ≠ comp1 → 벌크 거부 (preflight 앞 · 폴더 안 만듦)",
           raises(lambda: sweep(pwb, os.path.join(T, "wb_out"), calc_kind="lj", device="cpu", preflight=True, quiet=True), BulkRefuse)
           and not os.path.exists(os.path.join(T, "wb_out")))
        ck("N7 같은 틀린 sha256 을 --bulk_sha256 으로 줘도 → 벌크 거부 (카드 값에 결박)",
           raises(lambda: sweep(pwb, os.path.join(T, "wb_out"), calc_kind="lj", device="cpu", preflight=True, quiet=True, want_bulk_sha="0" * 64), BulkRefuse))
        ck("N7 --bulk_sha256 ≠ comp1 (후보 파일은 comp1) → 벌크 거부",
           raises(lambda: sweep(cpath, os.path.join(T, "wb_out"), calc_kind="lj", device="cpu", preflight=True, quiet=True, want_bulk_sha="0" * 64), BulkRefuse))
        Cb = toy_candidates()
        del Cb["bulk"]
        pnb = os.path.join(T, "cand_nobulk.json")
        _dump(pnb, Cb)
        ck("N7 후보 파일에 벌크 기록 없음 → 벌크 거부", raises(lambda: sweep(pnb, os.path.join(T, "wb_out"), calc_kind="lj", device="cpu", preflight=True, quiet=True), BulkRefuse))
        me = os.path.join(HERE, "gb_theta_uma.py")
        r8 = subprocess.run([sys.executable, "-I", me, "sweep", "--candidates", pwb, "--out", os.path.join(T, "cli8"), "--calc", "lj", "--device", "cpu",
                             "--preflight"], capture_output=True, text=True, timeout=600)
        ck("N7 명령줄 sweep · 벌크 다름 → 종료 8 (실행기가 RC 8 로 옮긴다)", r8.returncode == 8 and "벌크" in r8.stdout, (r8.returncode, r8.stdout[-200:], r8.stderr[-200:]))

        # 훑기 V3b: 입계 1 이 안 갈려도 셋 다 쓴다 (V3b = 입계 상태 SCF · 열기만 못 함) — 시험 고리 (separable 을 늘 거짓)
        sep0 = separable
        globals()["separable"] = lambda gap1: False
        try:
            rcs, _ = sweep(cpath, os.path.join(T, "nosep_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            globals()["separable"] = sep0
        Rs = json.load(open(os.path.join(T, "nosep_out", "sweep_toy.json"), encoding="utf-8"))
        ck("P7 입계 1 이 안 갈리는 상태도 V3b 셋 다 씀 · 표지 3 · 열기 W 없음",
           rcs == 0 and len(Rs["v3b"]) == 3 and Rs["v3b"] == Rs["choice"]["ranked"][:3] and sum(f.startswith("V3b ") and "안 갈린다" in f for f in Rs["flags"]) == 3
           and all(os.path.isfile(os.path.join(T, "nosep_out", "states", f"toy_v3b_{i}.json")) for i in (1, 2, 3))
           and Rs["open"][Rs["choice"]["chosen"]]["W_sep_uma_J_m2"] is None, (rcs, Rs["v3b"], [f for f in Rs["flags"] if f.startswith("V3b")]))

        sealed_ = os.path.join(o1, "sweep_toy.json")
        ck("N7 시험 봉인 (lj · toy) → V3b 거부 (allow_mock 없이)", raises(lambda: v3b_states(sealed_, hsw)))
        ck("N7 봉인 sha256 다름 → V3b 거부", raises(lambda: v3b_states(sealed_, "0" * 64, allow_mock=True)))
        vd = os.path.join(T, "v3b_a")
        man = v3b_prepare(sealed_, hsw, vd, allow_mock=True)
        vtags = [r_["tag"] for r_ in man["states"]]
        need = [t_ + ".in" for t_ in vtags] + ["manifest.json", "R0.txt", "SHA256SUMS", "PSEUDO_SHA256"]
        ck("P7 V3b 입력 셋 (01 · 02 · 03) · manifest · R0 · SHA256SUMS · PSEUDO_SHA256",
           vtags == ["01_v3b_1", "02_v3b_2", "03_v3b_3"] and all(os.path.isfile(os.path.join(vd, f_)) for f_ in need)
           and [r_["sid"] for r_ in man["states"]] == R["v3b"] and man["chosen_tag"] == "01_v3b_1" and man["mock"] is True, vtags)
        rs_ = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=vd, capture_output=True, text=True)
        ck("P7 sha256sum -c 통과 (실행기와 같은 대조) · PSEUDO_SHA256 = 2 단계 꼴",
           rs_.returncode == 0 and open(os.path.join(vd, "PSEUDO_SHA256"), encoding="utf-8").read()
           == "".join(f"{v}  {k}\n" for k, v in sorted(G.PSEUDO_SHA256.items())), rs_.stdout + rs_.stderr)
        same = []
        for r_ in man["states"]:
            m7, s7 = G.load_structure(os.path.join(o1, "states", r_["state"]))
            _, _, c7 = G.geometry(m7, s7)
            w7 = "\n".join(ln for ln in G.write_input(r_["tag"], m7, c7, 0.0, G.kmesh(m7, G.KXL_MAIN)).split("\n") if ln != V3B_DROP)
            same.append(open(os.path.join(vd, r_["tag"] + ".in"), encoding="utf-8").read() == w7)
        ck("P7 입력 = 2 단계 줄 (write_input · δ 0 · k = ceil(20 Å / |a|)) 에서 tprnfor 한 줄만 뺌", same == [True] * 3, same)
        tall = "".join(open(os.path.join(vd, t_ + ".in"), encoding="utf-8").read() for t_ in vtags)
        ck("P7 금지 낱말 없음 (tprnfor · tstress · tefield · dipfield · relax · pseudo_dir · nstep) · scf 셋",
           not [w_ for w_ in V3B_FORBID if w_ in tall] and tall.count("    calculation = 'scf'\n") == 3, [w_ for w_ in V3B_FORBID if w_ in tall])
        mt_ = open(os.path.join(vd, "manifest.json"), encoding="utf-8").read()
        ck("P7 manifest = 에너지 칸 없음 · 벌크 · 훑기 sha256 · 넓이 · 원자 수",
           not re.search(r'"E_(eV|Ry)|E_final|energies', mt_) and man["bulk"]["sha256"] == B.COMP1_SHA256 and man["sweep"]["sha256"] == hsw
           and man["nat"] == 16 and abs(man["area_A2"] - R["settings"]["area_A2"]) < 1e-5, (man["nat"], man["area_A2"]))
        r0a = open(os.path.join(vd, "R0.txt"), encoding="utf-8").read()
        ck("P7 R0 = 탐침 전 (장 수 넷 다 none · LIMIT_GB 23 · N)", "LIMIT_GB=23\n" in r0a and "N=16\n" in r0a
           and all(f"NGPU={g} PER_CARD_GB=none BASIS=" in r0a for g in (1, 2, 3, 4)) and man["r0"]["probe"] is None, r0a[-300:])
        # 실행기 줄 그대로 (run_gb_relax_ibb.sbatch 의 STEPS · LIM · LINE · EST — 고치지 않고 꺼내 bash 로 돌린다)
        rsrc = open(os.path.join(HERE, "run_gb_relax_ibb.sbatch"), encoding="utf-8").read().split("\n")
        keys = ("STEPS=$(", "LIM=$(", "LINE=$(", "EST=$(")
        grab = [[ln for ln in rsrc if ln.startswith(k_)] for k_ in keys]

        def runner_view(dir_):
            if any(len(g_) != 1 for g_ in grab):
                return None
            sh = "\n".join([grab[0][0], 'echo "STEPS=$(echo $STEPS)"', "for NGPU in 1 2 3 4; do", grab[1][0], grab[2][0], grab[3][0],
                            'echo "NGPU=$NGPU LIM=$LIM EST=$EST"', "done"])
            out_ = subprocess.run(["bash", "-c", sh], cwd=dir_, capture_output=True, text=True, timeout=60).stdout
            return out_.strip().split("\n")

        rv = runner_view(vd)
        ck("P7 실행기 줄로 읽으면: 단계 = 입력 셋 · LIMIT 23 · 장 수 넷 다 none (본 런 RC 5 · 탐침만)",
           rv == ["STEPS=01_v3b_1.in 02_v3b_2.in 03_v3b_3.in"] + [f"NGPU={g} LIM=23 EST=none" for g in (1, 2, 3, 4)], rv)

        # R0 탐침 끝 줄 옮기기 (--r0_from)
        def mk_probe(tag_, steps=None, fins=None, sums_edit=None, no_probe=False):
            pd_ = os.path.join(T, f"probe_{tag_}")
            os.makedirs(pd_)
            sm = open(os.path.join(vd, "SHA256SUMS"), encoding="utf-8").read()
            if sums_edit:
                sm = sm.replace(sums_edit, "0" * 64)
            open(os.path.join(pd_, "SHA256SUMS"), "w", encoding="utf-8").write(sm)
            if not no_probe:
                L = [f"STEP={t_} NGPU=3 EST_GB=none TOTAL_GB=none SMI_MAX_MIB=0 ITER=0 R0_GB=17.25 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=—"
                     for t_ in (vtags if steps is None else steps)]
                L += fins if fins is not None else ["NGPU=3 PER_CARD_GB=17.25 BASIS=탐침 잡 0 — 장마다 max(E_pw + 1.7, 실측 최대 + 1.1) GB · 3 단계 중 최대 · 다 통과 (θ 개정 1 B R0)"]
                open(os.path.join(pd_, "r0_probe.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
            return pd_

        vb = os.path.join(T, "v3b_b")
        manb = v3b_prepare(sealed_, hsw, vb, r0_from=mk_probe("ok"), allow_mock=True)
        rvb = runner_view(vb)
        ck("P7 --r0_from: 탐침 끝 줄 → NGPU 3 만 값 (17.25) · 나머지 none · 입력은 그대로",
           rvb == ["STEPS=01_v3b_1.in 02_v3b_2.in 03_v3b_3.in", "NGPU=1 LIM=23 EST=none", "NGPU=2 LIM=23 EST=none", "NGPU=3 LIM=23 EST=17.25",
                   "NGPU=4 LIM=23 EST=none"] and manb["r0"]["probe"]["ngpu"] == 3
           and all(open(os.path.join(vb, t_ + ".in"), encoding="utf-8").read() == open(os.path.join(vd, t_ + ".in"), encoding="utf-8").read() for t_ in vtags), rvb)
        h01 = [ln.split()[0] for ln in open(os.path.join(vd, "SHA256SUMS"), encoding="utf-8") if ln.split()[1] == "01_v3b_1.in"][0]
        for tag_, kw, what in (("st", {"steps": vtags[:2]}, "STEP 줄 하나 빠짐 (덜 돈 탐침)"),
                               ("sh", {"sums_edit": h01}, "탐침이 돈 입력 sha256 ≠ 이 입력"),
                               ("f2", {"fins": ["NGPU=3 PER_CARD_GB=17.25 BASIS=a", "NGPU=4 PER_CARD_GB=12.5 BASIS=b"]}, "끝 줄 둘"),
                               ("fx", {"fins": ["NGPU=5 PER_CARD_GB=17.25 BASIS=a"]}, "끝 줄 꼴이 틀림 (NGPU 5)"),
                               ("np", {"no_probe": True}, "r0_probe.txt 없음")):
            ck(f"N7 --r0_from {what} → 거부", raises(lambda: v3b_prepare(sealed_, hsw, os.path.join(T, f"v3b_n{tag_}"), r0_from=mk_probe(tag_, **kw), allow_mock=True)))
        ck("N7 출력 폴더가 비어 있지 않음 → 거부 (새 입력 = 새 폴더)", raises(lambda: v3b_prepare(sealed_, hsw, vd, allow_mock=True)))
        w0 = G.write_input
        try:
            G.write_input = lambda *a_, **k_: w0(*a_, **k_).replace(V3B_DROP + "\n", "")
            ck("N7 write_input 꼴이 바뀜 (tprnfor 줄 없음) → 거부", raises(lambda: v3b_prepare(sealed_, hsw, os.path.join(T, "v3b_w1"), allow_mock=True)))
            G.write_input = lambda *a_, **k_: w0(*a_, **k_).replace(V3B_DROP + "\n", V3B_DROP + "\n    tstress     = .true.\n")
            ck("N7 금지 낱말 (tstress) 이 들어감 → 거부", raises(lambda: v3b_prepare(sealed_, hsw, os.path.join(T, "v3b_w2"), allow_mock=True)))
        finally:
            G.write_input = w0

        # 봉인 사본 (상태 파일을 면 이름으로 · 기록을 고치고 · 다시 봉인) — 음성마다 하나
        def reseal(tag_, mod=None, plane="111", calc="uma", fmod=None):
            d_ = os.path.join(T, f"rs_{tag_}")
            os.makedirs(os.path.join(d_, "states"))
            R2 = json.load(open(sealed_, encoding="utf-8"))
            R2["plane"], R2["calc"] = plane, {**R2["calc"], "calc": calc}
            for i_ in (1, 2, 3):
                dst = os.path.join(d_, "states", f"{plane}_v3b_{i_}.json")
                shutil.copyfile(os.path.join(o1, "states", f"toy_v3b_{i_}.json"), dst)
                if fmod:
                    fmod(i_, dst)
                R2["files_sha256"][f"{plane}_v3b_{i_}.json"] = _sha(dst)
            if mod:
                mod(R2)
            p_ = os.path.join(d_, f"sweep_{plane}.json")
            return p_, _seal(p_, R2)

        pr, hr = reseal("ok")
        vr = os.path.join(T, "v3b_r")
        manr = v3b_prepare(pr, hr, vr)
        ck("P7 면 111 · uma 봉인 → allow_mock 없이 입력 셋 (mock 거짓)", manr["mock"] is False and manr["sweep"]["plane"] == "111" and len(manr["states"]) == 3)
        rk = R["choice"]["ranked"]

        def edit_site(i_want, fn):
            def f_(i_, path):
                if i_ == i_want:
                    J = json.load(open(path, encoding="utf-8"))
                    fn(J)
                    _dump(path, J)
            return f_

        def site_el(el):
            def fn(J):
                e_ = J.get("relaxed_structures", J)["sites"][0]["species"][0]
                e_["element"] = el if el else ("S" if e_["element"] == "Li" else "Li")   # None = Li ↔ S 맞바꿈 (조성이 바뀐다)
            return fn

        def stretch_a(J):
            st_ = J.get("relaxed_structures", J)
            st_["lattice"]["matrix"][0] = [x * 1.01 for x in st_["lattice"]["matrix"][0]]

        def sid_swap(J):
            J["meta"]["sid"] = rk[2]

        negs = (("calc", {"calc": "lj"}, Refuse, "계산기 lj"),
                ("plane", {"plane": "toy"}, Refuse, "면 toy (111 아님)"),
                ("schema", {"mod": lambda R2: R2.update(schema="x")}, Refuse, "봉인 꼴"),
                ("verdict", {"mod": lambda R2: R2.update(verdict="후보 0 — 훑을 것 없음")}, Refuse, "봉인 판정 '후보 0'"),
                ("bulk", {"mod": lambda R2: R2["bulk"].update(sha256="0" * 64)}, BulkRefuse, "봉인 벌크 sha256 ≠ comp1"),
                ("nobulk", {"mod": lambda R2: R2.pop("bulk")}, BulkRefuse, "봉인에 벌크 기록 없음"),
                ("two", {"mod": lambda R2: R2.update(v3b=rk[:2])}, Refuse, "V3b 둘"),
                ("order", {"mod": lambda R2: R2.update(v3b=[rk[0], rk[2], rk[1]])}, Refuse, "V3b 순서 ≠ 순위"),
                ("chosen", {"mod": lambda R2: R2["choice"].update(chosen=rk[1])}, Refuse, "고른 상태 ≠ 순위 1"),
                ("unconv", {"mod": lambda R2: [s_.update(converged=False) for s_ in R2["states"] if s_["sid"] == rk[1]]}, Refuse, "V3b 상태 미수렴"),
                ("sid", {"fmod": edit_site(2, sid_swap)}, Refuse, "상태 파일 meta sid ≠ 순위"),
                ("comp", {"fmod": edit_site(2, site_el(None))}, Refuse, "상태 조성 ≠ 순위 1"),
                ("cell", {"fmod": edit_site(3, stretch_a)}, Refuse, "면내 셀 ≠ 순위 1"),
                ("elem", {"fmod": edit_site(3, site_el("Na"))}, Refuse, "모르는 원소 (load_structure ValueError → 거부)"))
        for tag_, kw, exc, what in negs:
            p_, h_ = reseal(tag_, **kw)
            ck(f"N7 V3b 봉인 {what} → {'벌크 ' if exc is BulkRefuse else ''}거부", raises(lambda: v3b_prepare(p_, h_, os.path.join(T, f"v3b_{tag_}")), exc))
        ck("N7 --bulk_sha256 ≠ comp1 → V3b 벌크 거부", raises(lambda: v3b_states(pr, hr, want_bulk_sha="0" * 64), BulkRefuse))
        p_, h_ = reseal("fedit")
        open(os.path.join(os.path.dirname(p_), "states", "111_v3b_2.json"), "a", encoding="utf-8").write(" ")
        ck("N7 봉인 뒤 상태 파일 고침 → 거부", raises(lambda: v3b_states(p_, h_)))
        p_, h_ = reseal("side")
        open(p_ + ".sha256", "w", encoding="utf-8").write("f" * 64 + "  sweep_111.json\n")
        ck("N7 봉인 옆 파일 (.sha256) 다름 → 거부", raises(lambda: v3b_states(p_, h_)))
        r8b = subprocess.run([sys.executable, "-I", me, "v3b-prepare", "--sweep", pr, "--sha256", hr, "--out", os.path.join(T, "cli8b"),
                              "--bulk_sha256", "0" * 64], capture_output=True, text=True, timeout=600)
        ck("N7 명령줄 v3b-prepare · --bulk_sha256 다름 → 종료 8", r8b.returncode == 8, (r8b.returncode, r8b.stdout[-200:]))

        # V3b 판정 — 가짜 출력 (SCF 한 점 · 화면 = 통과 / 못 넘음만)
        A7 = float(manr["area_A2"])
        dE = lambda ds: ds * (2.0 * A7) / JM2 / G.RY_EV  # noqa: E731  σ 차 (J/m²) → ΔE (Ry)

        def fake_out(path, e_ry, nat=16, conv=True, done=True, n_bang=1, final=False):
            L = ["     Program PWSCF v.7.4.1 starts on  9Dec2026 at  0: 0: 0 ", f"     number of atoms/cell      = {nat:12d}", "     Self-consistent Calculation"]
            L += [f"!    total energy              = {e_ry!r} Ry"] * n_bang
            L.append("     convergence has been achieved in  12 iterations" if conv else "     convergence NOT achieved after 300 iterations: stopping")
            if final:
                L.append(f"     Final energy              = {e_ry!r} Ry")
            if done:
                L.append("     JOB DONE.")
            open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")

        def mk_job(tag_, es, src=None, **kw):
            jd = os.path.join(T, f"job_{tag_}")
            shutil.copytree(src or vr, jd)
            for i_, t_ in enumerate(vtags):
                if es[i_] is not None:
                    fake_out(os.path.join(jd, t_ + ".out"), es[i_], **(kw if i_ == 1 else {}))
            return jd

        base = -1.0
        jp = mk_job("pass0", [base, base + dE(0.3), base + dE(0.5)])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            tb = v3b_judge(jp, out_json=os.path.join(T, "v3b_gate.json"))
        gj = open(os.path.join(T, "v3b_gate.json"), encoding="utf-8").read()
        ck("P7 판정: 고른 = DFT 최저 → 통과 · 화면 = 'V3b 통과' 한 줄 (숫자 없음 · 경로만)", tb["V3b_pass"] and tb["chosen_is_dft_min"]
           and buf.getvalue().startswith("V3b 통과") and not re.search(r"\d\.\d", buf.getvalue()), buf.getvalue())
        ck("P7 게이트 표 = σ 차 · 순서 · D3 기록 (게이트 밖) · 에너지 칸 없음", not re.search(r'"E_|Ry"', gj) and tb["gates"]["V3b"]["threshold_J_m2"] == 0.02
           and tb["dft_order"] == vtags and tb["d3_record"]["in_gate"] is False and "order_with_d3" in tb["d3_record"], gj[:200])
        tb = v3b_judge(mk_job("edge", [base + dE(0.02), base, base + dE(0.3)]), quiet=True)
        ck("P7 판정: σ 차 = 0.02 (문턱 그대로) → 통과 · 고른 ≠ 최저 기록", tb["V3b_pass"] and not tb["chosen_is_dft_min"]
           and abs(tb["gates"]["V3b"]["value_J_m2"] - 0.02) < 1e-12 and tb["dft_order"][0] == "02_v3b_2", tb["gates"])
        tb = v3b_judge(mk_job("fail", [base + dE(0.021), base, base + dE(0.3)]), quiet=True)
        ck("N7 판정: σ 차 0.021 → 못 넘음", tb["V3b_pass"] is False and abs(tb["gates"]["V3b"]["value_J_m2"] - 0.021) < 1e-12, tb["gates"])
        rj = subprocess.run([sys.executable, "-I", me, "v3b-judge", "--dir", os.path.join(T, "job_fail")], capture_output=True, text=True, timeout=600)
        rjp = subprocess.run([sys.executable, "-I", me, "v3b-judge", "--dir", jp], capture_output=True, text=True, timeout=600)
        ck("P7 명령줄 v3b-judge 종료 = 통과 0 · 못 넘음 1 (화면 한 줄 · 숫자 없음)", rjp.returncode == 0 and rj.returncode == 1
           and rj.stdout.strip() == "V3b 못 넘음" and rjp.stdout.strip() == "V3b 통과", (rjp.returncode, rj.returncode, rj.stdout, rj.stderr[-300:]))
        e3_ = [base, base + dE(0.3), base + dE(0.5)]
        for tag_, kw, what in (("nc", {"conv": False}, "SCF 미수렴"), ("nd", {"done": False}, "JOB DONE 없음"), ("bang2", {"n_bang": 2}, "'!' 줄 둘"),
                               ("fin", {"final": True}, "Final energy 줄 (이완 출력)"), ("nat", {"nat": 15}, "원자 수 ≠ manifest")):
            ck(f"N7 판정: 출력 {what} → 판정 못 함 (종료 3)", raises(lambda: v3b_judge(mk_job(tag_, e3_, **kw), quiet=True), CannotJudge))
        ck("N7 판정: 출력 하나 없음 → 판정 못 함", raises(lambda: v3b_judge(mk_job("miss", [base, None, base]), quiet=True), CannotJudge))
        jx = mk_job("sum", e3_)
        open(os.path.join(jx, "02_v3b_2.in"), "a", encoding="utf-8").write(" ")
        ck("N7 판정: 입력이 봉인과 다름 (SHA256SUMS) → 거부", raises(lambda: v3b_judge(jx, quiet=True)))
        jx = mk_job("probe", e3_)
        open(os.path.join(jx, "r0_probe.txt"), "w", encoding="utf-8").write("STEP=01_v3b_1\n")
        ck("N7 판정: 탐침 폴더 (r0_probe.txt) → 거부", raises(lambda: v3b_judge(jx, quiet=True)))
        ck("N7 판정: 시험 봉인 (mock) 의 V3b → 거부 (allow_mock 없이)", raises(lambda: v3b_judge(mk_job("mock", e3_, src=vd), quiet=True)))
        jx = mk_job("schema", e3_)
        mj = json.load(open(os.path.join(jx, "manifest.json"), encoding="utf-8"))
        mj["schema"] = "x"
        mtx = json.dumps(mj, ensure_ascii=False, indent=1) + "\n"
        open(os.path.join(jx, "manifest.json"), "w", encoding="utf-8").write(mtx)
        sl = [ln if not ln.rstrip().endswith("manifest.json") else f"{G.sha256_text(mtx)}  manifest.json"
              for ln in open(os.path.join(jx, "SHA256SUMS"), encoding="utf-8").read().strip().split("\n")]
        open(os.path.join(jx, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sl) + "\n")
        ck("N7 판정: manifest 꼴이 V3b 아님 (봉인은 맞춤) → 거부", raises(lambda: v3b_judge(jx, quiet=True)))
        jx = mk_job("list", e3_)
        sl = [ln for ln in open(os.path.join(jx, "SHA256SUMS"), encoding="utf-8").read().strip().split("\n") if not ln.endswith("03_v3b_3.in")]
        open(os.path.join(jx, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sl) + "\n")
        ck("N7 판정: 봉인 목록에 V3b 입력 하나 빠짐 → 거부", raises(lambda: v3b_judge(jx, quiet=True)))
        D3_IMPL = ATM_IMPL = None
        import importlib.util
        e3, note = _d3({"b": (["Li"], [[0.0, 0.0, 0.0]], [[5.0, 0, 0], [0, 5.0, 0], [0, 0, 5.0]])})
        ck("P6 D3 길 = gb_rigid_separation.d3_geoms (dftd3 없으면 '없음')", (e3 is None and "없음" in note) if importlib.util.find_spec("dftd3") is None
           else isinstance(e3, dict), note)
    finally:
        D3_IMPL = ATM_IMPL = None
        shutil.rmtree(T, ignore_errors=True)
    print(f"selftest {ok}/{ok + bad} · 양성 {npn['P']} · 음성 {npn['N']} · {time.time() - t0:.0f} s")
    return 0 if bad == 0 else 1


# ─────────────────────────────── 돌연변이 ───────────────────────────────
def _mutants(names=None):
    """돌연변이마다 tools/wad 를 임시 폴더에 복사해 한 자리를 바꾸고 selftest 가 빨간불 (0 아닌 종료) 인지 (gb_csl_bicrystal 과 같은 꼴)."""
    import tempfile
    todo = [m for m in MUTANTS if not names or any(m[0].startswith(x) for x in names)]
    rows = []
    for name, old, new in todo:
        with tempfile.TemporaryDirectory() as T:
            os.makedirs(os.path.join(T, "tools"))
            shutil.copytree(HERE, os.path.join(T, "tools", "wad"), ignore=shutil.ignore_patterns("__pycache__"))
            os.symlink(os.path.join(REPO, "db"), os.path.join(T, "db"))
            p = os.path.join(T, "tools", "wad", "gb_theta_uma.py")
            src = open(p, encoding="utf-8").read()
            code, sep, table = src.partition("\nMUTANTS = (")
            if code.count(old) != 1:
                rows.append((name, f"무효 (자리 {code.count(old)} 번)", False))
                print(f"  {rows[-1][1]:<20s} {name}", flush=True)
                continue
            open(p, "w", encoding="utf-8").write(code.replace(old, new) + sep + table)
            r = subprocess.run([sys.executable, "-I", p, "--selftest"], capture_output=True, text=True, timeout=3600,
                               env={**os.environ, "GB_SELFTEST_FAILFAST": "1"})
            red = r.returncode != 0
            rows.append((name, "빨강 ✓" if red else "초록 ✗ (시험이 못 잡음)", red))
        print(f"  {rows[-1][1]:<20s} {name}", flush=True)
    caught = sum(1 for r in rows if r[2])
    print(f"{'✅' if caught == len(rows) else '⛔'} 돌연변이 {caught}/{len(rows)} 잡음")
    return 0 if caught == len(rows) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=("v1-run", "v1-judge", "sweep", "v3b-prepare", "v3b-judge"))
    ap.add_argument("--src", help="v1-run: 1 단계 원자료 폴더 (NN_*.in · manifest.json · SHA256SUMS)")
    ap.add_argument("--out", help="v1-run · sweep: 출력 폴더")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--calc", default="uma", choices=("uma", "lj", "emt"), help="lj · emt = 시험용 (봉인에 적힌다 · v1-judge 는 uma 봉인만 판정)")
    ap.add_argument("--preflight", action="store_true", help="입력 점검만 (계산기 안 부름 · 파일 안 씀)")
    ap.add_argument("--sealed")
    ap.add_argument("--sha256")
    ap.add_argument("--dft_csv", default=os.path.join(REPO, DFT_CSV_DEFAULT))
    ap.add_argument("--dft_result", default=os.path.join(REPO, DFT_RESULT_DEFAULT))
    ap.add_argument("--json", help="v1-judge: 게이트 표 JSON")
    ap.add_argument("--candidates")
    ap.add_argument("--candidates_sha256")
    ap.add_argument("--bulk_sha256", default=B.COMP1_SHA256, help="sweep · v3b-prepare: 카드 벌크 comp1 V0 sha256 (개정 1 ① · 다르면 종료 8)")
    ap.add_argument("--sweep", help="v3b-prepare: 봉인 훑기 sweep_111.json (--sha256 = 그 봉인 sha256)")
    ap.add_argument("--r0_from", help="v3b-prepare: R0 탐침 잡 폴더 (r0_probe.txt · SHA256SUMS) — 끝 줄을 새 폴더 R0.txt 에 옮긴다")
    ap.add_argument("--dir", help="v3b-judge: V3b 계산 폴더 (run_gb_relax_ibb.sbatch 잡 폴더 · NN_v3b_*.out)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--mutants", nargs="*", metavar="접두어")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    if a.mutants is not None:
        return _mutants(a.mutants)
    try:
        if a.cmd == "v1-run":
            if not (a.src and (a.out or a.preflight)):
                ap.error("v1-run 에는 --src · --out 이 필요하다")
            v1_run(a.src, a.out, calc_kind=a.calc, device=a.device, preflight=a.preflight)
            return 0
        if a.cmd == "v1-judge":
            if not (a.sealed and a.sha256):
                ap.error("v1-judge 에는 --sealed · --sha256 이 필요하다 (sha256 을 open_items · 카드에 먼저 적은 뒤)")
            t = v1_judge(a.sealed, a.sha256, a.dft_csv, a.dft_result, out_json=a.json)
            return 0 if t["V1_pass"] else 1
        if a.cmd == "sweep":
            if not (a.candidates and (a.out or a.preflight)):
                ap.error("sweep 에는 --candidates · --out 이 필요하다")
            rc, _ = sweep(a.candidates, a.out, calc_kind=a.calc, device=a.device, want_sha=a.candidates_sha256, preflight=a.preflight,
                          want_bulk_sha=a.bulk_sha256)
            return rc
        if a.cmd == "v3b-prepare":
            if not (a.sweep and a.sha256 and a.out):
                ap.error("v3b-prepare 에는 --sweep · --sha256 · --out 이 필요하다")
            man = v3b_prepare(a.sweep, a.sha256, a.out, r0_from=a.r0_from, want_bulk_sha=a.bulk_sha256)
            print(f"V3b 입력 {len(man['states'])} → {a.out} · R0 {'탐침 끝 줄 옮김' if man['r0']['probe'] else '탐침 전 (none · 본 런 RC 5)'}", flush=True)
            return 0
        if a.cmd == "v3b-judge":
            if not a.dir:
                ap.error("v3b-judge 에는 --dir 이 필요하다")
            t = v3b_judge(a.dir, out_json=a.json)
            return 0 if t["V3b_pass"] else 1
    except BulkRefuse as e:
        print(f"⛔ 벌크 거부: {e}", flush=True)
        return 8
    except Refuse as e:
        print(f"⛔ 거부: {e}", flush=True)
        return 2
    except CannotJudge as e:
        print(f"판정 못 함: {e}", flush=True)
        return 3
    except SlabError as e:
        print(f"⛔ 멈춤: {e}", flush=True)
        return 4
    ap.print_help()
    return 2


MUTANTS = (
    ("m01 V1 ① 문턱 0.05 → 0.5", "V1_TOL = 0.05 ", "V1_TOL = 0.5 "),
    ("m02 V1 ② RMSE 에서 δ0 뺌", "for d in uma) / len(uma))", "for d in uma if d) / (len(uma) - 1))"),
    ("m03 탐침 · 주 점 기하 허용 1e-6 → 1.0", "PROBE_TOL = 1e-6 ", "PROBE_TOL = 1.0 "),
    ("m04 넓이 대조 끔", "if abs(a - A) > AREA_TOL:", "if False:"),
    ("m05 E0 = 마지막 점", 'e0 = pts[0]["E_eV"]', 'e0 = pts[-1]["E_eV"]'),
    ("m06 단위 변환 끔", "JM2 = G.EV_A2_TO_J_M2", "JM2 = 1.0"),
    ("m07 ⑥ 최저 → 최고 δ", 'r = min(ok, key=lambda r: (r["E_eV"], r["delta_A"]))', 'r = max(ok, key=lambda r: (r["E_eV"], r["delta_A"]))'),
    ("m08 ⑦ 10 개 → 5 개", "if len(acc) >= k:", "if len(acc) >= k - 5:"),
    ("m09 ⑧ 꼭짓점 부호", "v = -b / (2.0 * a)", "v = b / (2.0 * a)"),
    ("m10 ⑨ Δσ = ΔE/A (입계 둘 빠짐)", '(s["E_eV"] - e0) / (2.0 * A) * JM2', '(s["E_eV"] - e0) / A * JM2'),
    ("m11 ⑨ 근접 0.01 → 0.1", "SIGMA_NEAR = 0.01 ", "SIGMA_NEAR = 0.1 "),
    ("m12 알갱이 펼치기 끔", "z[m1] = np.mod(z[m1] - c / 4 + c / 2, c) - c / 2 + c / 4", "z[m1] = z[m1]"),
    ("m13 ⑩ 열기 10 → 8 Å", "OPEN_DELTA = 10.0 ", "OPEN_DELTA = 8.0 "),
    ("m14 ⑫ 문턱 0.01 → 0.1", "THICK_TOL = 0.01 ", "THICK_TOL = 0.1 "),
    ("m15 ⑫ 층 수 ceil → floor", "int(math.ceil(THICK_ADD_A / d - 1e-9))", "int(math.floor(THICK_ADD_A / d))"),
    ("m16 ⑧ 알갱이 2 를 Δc (Δc/2 아님)", "z[lab == 1] += dc / 2.0", "z[lab == 1] += dc"),
    ("m17 봉인 sha256 대조 끔", "if got != sha:", "if False:"),
    ("m18 DFT δ0 정의 검사 끔", "if abs(dft[0.0]) > EPS:", "if False:"),
    ("m19 D3 차 부호", '(e3["o"] - e3["b"])', '(e3["b"] - e3["o"])'),
    ("m20 입계 1 가르기 검사 끔", "return gap1 > MARGIN_MIN", "return True"),
    ("m21 1 단계 G3 검사 끔", 'if g3 != "통과":', "if False:"),
    ("m22 ⑦ ④ 다시 보기 끔", 'return eq["ok"], ', "return True, "),
    ("m23 ⑥ 겹침 건너뛰기 끔", "if ov < B.OVERLAP_MIN:", "if False:"),
    ("m24 이어 돌리기 해시 무시", 'if I.get("init_sha256") == h and', "if True and"),
    ("m25 ⑨ 미수렴 뺌 끔", 'ok = sorted([s for s in states if s["converged"]]', "ok = sorted([s for s in states]"),
    ("m26 c ≠ c0 + δ 검사 끔", 'if abs(cell[2, 2] - (c0 + float(p["delta_A"]))) > 1e-6:', "if False:"),
    ("m27 주 점 데카르트 대조 끔", "if syms != s0 or np.abs(cell[:2] - c00[:2]).max() > PROBE_TOL or np.abs(xyz - x0).max() > PROBE_TOL:", "if False:"),
    ("m28 단위 검사 끔", 'if ua not in ("angstrom", "crystal"):', "if False:"),
    ("m29 가짜 계산기 봉인 판정 허용", '!= "uma" and not allow_mock:', '!= "uma" and False:'),
    ("m30 CSV sha256 대조 끔", "if want is None or _sha(dft_csv) != want:", "if False:"),
    ("m31 UMA 체크포인트 결박 끔", "            if not found:\n", "            if False:\n"),
    ("m32 이어 돌리기 끝 구조 sha256 무시", 'and R.get("relaxed_sha256") == _sha(xp):', ":"),
    ("m33 ⑨ 고른 꼴만 범위에 진 꼴 섞음", 'and variant_of.get(s) == chosen_variant]', "]"),
    ("m34 ⑧ 다듬음 미수렴이어도 다듬기 전 상태를 뺌", '        if raw["converged_fmax"]:\n            s0["kind"]', '        if True:\n            s0["kind"]'),
    ('m35 ① 벌크 게이트 끔 (후보 파일 sha256)', 'if got != want_bulk_sha:', 'if False:'),
    ('m36 ① --bulk_sha256 카드 결박 끔', 'if want_bulk_sha != B.COMP1_SHA256:', 'if False:'),
    ('m37 ① 훑기가 벌크 게이트를 안 부름', 'bulk = bulk_gate(C, want_bulk_sha)', 'bulk = C.get("bulk")'),
    ('m38 ① 벌크 거부 종료 8 → 2', 'return 8', 'return 2'),
    ('m39 V3b 안 갈리는 상태 뺌 (0b9f7ec3 꼴)', '            flags.append(f"V3b {sid}: 입계 1 이', '            continue\n            flags.append(f"V3b {sid}: 입계 1 이'),
    ('m40 V3b 봉인 sha256 대조 끔', 'if sha != got:', 'if False:'),
    ('m41 V3b 옆 파일 대조 끔', 'if side_h != got:', 'if False:'),
    ('m42 V3b \'봉인 끝\' 점검 끔', 'if R.get("verdict") != "봉인 끝":', 'if False:'),
    ('m43 V3b 계산기 uma 점검 끔', 'if not allow_mock and (R.get("calc") or {}).get("calc") != "uma":', 'if False:'),
    ('m44 V3b 면 111 점검 끔', 'if R.get("plane") != V3B_PLANE and not allow_mock:', 'if False:'),
    ('m45 V3b 봉인 벌크 점검 끔', 'if bsha != want_bulk_sha or want_bulk_sha != B.COMP1_SHA256:', 'if False:'),
    ('m46 V3b 셋 = 순위 앞 셋 점검 끔', 'if len(v3b) != V3B_N or v3b != ranked[:V3B_N]:', 'if False:'),
    ('m47 V3b 고른 = 순위 1 점검 끔', 'if ch.get("chosen") != v3b[0]:', 'if False:'),
    ('m48 V3b 상태 미수렴 점검 끔', 'if st is None or not st.get("converged"):', 'if st is None:'),
    ('m49 V3b 상태 파일 sha256 대조 끔', 'if not os.path.exists(p) or files.get(name) is None or _sha(p) != files[name]:', 'if not os.path.exists(p):'),
    ('m50 V3b meta sid 대조 끔', 'if (json.load(open(p, encoding="utf-8")).get("meta") or {}).get("sid") != sid:', 'if False:'),
    ('m51 V3b 출력 폴더 비어 있음 점검 끔', 'if os.path.exists(out) and os.listdir(out):', 'if False:'),
    ('m52 V3b 면내 셀 · 조성 대조 끔', 'elif max(abs(m[r][q] - ref[0][r][q]) for r in range(2) for q in range(3)) > 1e-6 or sorted(els) != sorted(ref[1]):', 'elif False:'),
    ('m53 V3b k 격자 = 탐침 k', 'k = G.kmesh(m, G.KXL_MAIN)', 'k = G.kmesh(m, G.KXL_PROBE)'),
    ('m54 V3b δ 0 → 10 (열린 셀)', 'txt = G.write_input(tag, m, cart, 0.0, k)', 'txt = G.write_input(tag, m, cart, 10.0, k)'),
    ('m55 V3b tprnfor 줄 수 점검 끔', 'if txt.split("\\n").count(V3B_DROP) != 1:', 'if False:'),
    ('m56 V3b 금지 낱말 점검 끔', 'bad = [w for w in V3B_FORBID if w in txt]', 'bad = []'),
    ('m57 R0 탐침 입력 sha256 대조 끔', 'bad = [tag for tag, txt in texts.items() if sums.get(tag + ".in") != G.sha256_text(txt)]', 'bad = []'),
    ('m58 R0 탐침 STEP 대조 끔', 'if sorted(steps) != sorted(texts):', 'if False:'),
    ('m59 R0 탐침 끝 줄 하나 → 마지막 줄', 'm = R0_PROBE_RE.match(fins[0]) if len(fins) == 1 else None', 'm = R0_PROBE_RE.match(fins[-1]) if fins else None'),
    ('m60 R0 끝 줄을 장 수 1 자리에', 'lines[int(g)] = f"NGPU={g} PER_CARD_GB={per} BASIS={basis}"', 'lines[1] = f"NGPU={g} PER_CARD_GB={per} BASIS={basis}"'),
    ('m61 V3b 판정 탐침 폴더 거부 끔', 'if os.path.exists(os.path.join(d, "r0_probe.txt")):', 'if False:'),
    ('m62 V3b 판정 봉인 대조 끔', 'if not cs["pass"]:', 'if False:'),
    ('m63 V3b 판정 manifest 꼴 점검 끔', 'if man.get("schema") != V3B_SCHEMA or man.get("mode") != "v3b-scf":', 'if False:'),
    ('m64 V3b 시험 봉인 판정 허용', 'if man.get("mock") and not allow_mock:', 'if False:'),
    ('m65 V3b 판정 봉인 목록 점검 끔', 'if len(tags) != V3B_N or any(t + ".in" not in listed for t in tags) or "manifest.json" not in listed or man.get("chosen_tag") != tags[0]:', 'if False:'),
    ('m66 V3b R1 점검 끔', 'good, w = G.r1_check(r, "scf")', 'good, w = True, []'),
    ('m67 V3b 원자 수 점검 끔', 'if mm is None or int(mm.group(1)) != nat:', 'if False:'),
    ("m68 V3b SCF 한 점 ('!' 하나) 점검 끔", 'if r["n_scf"] != 1:', 'if False:'),
    ('m69 V3b 이완 출력 점검 끔', 'if r["n_final_energy_lines"] or r["bfgs_converged"]:', 'if False:'),
    ('m70 V3b 문턱 0.02 → 0.2', 'V3B_TOL = 0.02 ', 'V3B_TOL = 0.2 '),
    ('m71 V3b σ 차 = ΔE/A (입계 둘 빠짐)', 'gap = (E[ch] - E[order[0]]) * G.RY_EV / (2.0 * A) * JM2', 'gap = (E[ch] - E[order[0]]) * G.RY_EV / A * JM2'),
    ('m72 V3b 최저 대신 최고와 맞댐', 'order = sorted(tags, key=lambda t: (E[t], t))', 'order = sorted(tags, key=lambda t: (-E[t], t))'),
    ('m73 v3b-judge 종료 못 넘음도 0', 'return 0 if t["V3b_pass"] else 1', 'return 0'),
)

if __name__ == "__main__":
    sys.exit(main())
