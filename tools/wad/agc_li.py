#!/usr/bin/env python3
"""agc_li.py — W_ad Ag–C 층 계면 (Li 안 찬 · 찬 · 반응 전 · 반응 뒤) **U 단계** (UMA + D3 · 모든 쌍 · 모든 겹침 위치) + **S0** bulk 격자 (DFT 고정셀 EOS).

카드 db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json (개정 1–3) · 세부 사전등록 PREREG (아래 · sha256 결속 · 덧붙임 1 · 2 포함) · 결정
D-2026-12-01-wad-agc-li-interfaces-prereg · -amend3 · D-2026-12-01-wad-agc-li-prereg-addendum1 · -addendum2 (active) · 공존 예외 D-2026-12-01-gabia-uma-coexist-bsite-wad-u (러너가 검사) ·
덧붙임 4 (따로 파일 ADDENDUM4_FILE · sha256 결속 · 결정 D-2026-12-02-wad-agc-li-prereg-addendum4 — check_addendum4 가 다시 재기 · 합치기 · 합친 격자 읽기 전에 본다) ·
덧붙임 5 (따로 파일 ADDENDUM5_FILE · sha256 결속 · 결정 D-2026-12-02-wad-agc-li-prereg-addendum5 — check_addendum5 를 계획 (--plan) 이 먼저 보고 plan.json 에 지문을 적는다 ·
  _plan 이 그 지문을 본다): 합친 S0 격자에서 사전등록 짝 §3 맞춤이 없어진 네 쌍 — ① B4 = LiCl(110) 6 층 (라벨 'LiCl(110) — LiCl(100) 아님') ② B5ctl 뺌
  (라벨 '맞춤 없음 (S0 격자 · 덧붙임 5 ②)') ③ B6 상대 지수 상한 20 · 'U 단계만 (DFT 검증 없음)' · 큐 맨 뒤 ④ E2 = Li(100) 7 층 (라벨 'Li(100) — 다른 쌍은 Li(110)').
  §3 맞춤 표는 둘 — PICK (덧붙임 5 판 · 계획 · --match) · PICK_PREREG (사전등록 §3 판 · 얼림 · 사전등록 표 재현 · 잠정 격자 시험에만).

    python3 tools/wad/agc_li.py --selftest                                         # 모의 계산기 (LJ) · 합성 원자료 · 음성 경로
    # S0 — kgy · QE GPU · 고정셀 EOS (사전등록 §8 S0) · 실행은 tools/doping/run_force_check_scf.sh
    python3 tools/wad/agc_li.py --s0_inputs --out <dir> --pseudo_dir <dir>         # 다섯 상 53 점 (Li₃Ag 는 여기 넣지 않는다 — 덧붙임 2 ④)
    python3 tools/wad/agc_li.py --s0_collect <dir> --out <s0_lattice.json>        # 게이트만 찍는다 (격자 · 에너지 값은 파일에만)
    # S0b — kgy · Li₃Ag 만 따로 (덧붙임 2 ④ · 같은 함수 · 같은 설정 · 원시 4 원자 · 부피 ±6 % 7 점) · 폴더 이름은 's0b'
    python3 tools/wad/agc_li.py --s0b_inputs --out <RUN>/s0b --pseudo_dir <dir> --li3ag_dir db/structures
    python3 tools/wad/agc_li.py --s0b_collect <RUN>/s0b --out <s0b_lattice.json>  # 게이트만
    # 덧붙임 4 — S0 · S0b 창을 옮겨 한 번 더 (kgy · 결과 전 · 한 번만 · 다시 잴 상 · 새 가운데는 규칙 ① ② 로만 · 같은 함수 · 같은 설정)
    python3 tools/wad/agc_li.py --s0_recenter <RUN>/s0 --out <RUN>/s0r --pseudo_dir <첫 판과 같은 dir> --lattice <s0_lattice.json> [--dry_run]
    python3 tools/wad/agc_li.py --s0_recenter <RUN>/s0b --out <RUN>/s0br --pseudo_dir <dir> --lattice <s0b_lattice.json> --li3ag_dir db/structures [--dry_run]
    python3 tools/wad/agc_li.py --s0r_collect <RUN>/s0r --out <s0r_lattice.json>    # 게이트만 · 새 점만 (--s0br_collect 도 같다)
    python3 tools/wad/agc_li.py --s0_merge <s0_lattice.json> <s0r_lattice.json> --out <s0_lattice_merged.json>   # 모든 상 PASS 일 때만 종료 0 (S0b 도 같은 꼴)
    # Li₃Ag — gabia uma env (mp_api · 키 = 환경변수 MP_API_KEY · 찍지 않는다)
    python3 tools/wad/agc_li.py --fetch_li3ag --out_dir db/structures
    python3 tools/wad/agc_li.py --li3ag_report --li3ag_dir db/structures           # 기하만 (규칙 (a) 덧붙임 2 판정 · 바탕 (110) 면 · d_hkl)
    # U 단계 — gabia (러너 tools/wad/agc_li_queue_gabia.sh 가 부른다)
    python3 tools/wad/agc_li.py --match [--lattice <s0_lattice.json>]             # §3 맞춤 표 (덧붙임 5 판 · 기하만) · 사전등록 표와 다르면 둘 다 · B5ctl 은 '계획 밖' 라벨
    python3 tools/wad/agc_li.py --plan <RUN> --lattice <s0_lattice.json>           # 계획 + P0 잡 (포아송 · Li₁₅Ag UMA EOS) — 격자 판은 허용 목록으로 본다
    python3 tools/wad/agc_li.py --append_b8a <RUN> --s0b_lattice <s0b_lattice.json> --li3ag_dir db/structures [--dry_run]
                                                                                   # B8a 를 도는 큐에 덧붙인다 (plan_b8a.json + 잡 하나 · plan.json 안 바꿈)
    python3 tools/wad/agc_li.py --next_jobs <RUN>                                  # 준비된 잡 id (필요하면 모형을 만든다 · 값은 안 찍는다)
    python3 tools/wad/agc_li.py --run_job <RUN> <JOB> [--calc uma] [--gpu_start_max_mib 38000 --gpu_kill_total_mib 45500 --vram_cap_mib 6000]
    python3 tools/wad/agc_li.py --status <RUN>                                     # 진행만 (잡 · 스텝 · 벽시계 · 상 별 끝/전체)
    python3 tools/wad/agc_li.py --verify <RUN>                                     # 모형 sha256 · 같은 입력으로 다시 만들어 바이트 대조
    # 판독 — 사용자가 부를 때만 (W 값을 찍는다)
    python3 tools/wad/agc_li.py --readout <RUN> --out <result.json>

U 단계 (사전등록 §6 · §7): W_sep = [E_A + E_B − E_bound]/A (개정 1 · 같은 상자 · 고립 슬랩 둘 따로 이완) · E = E_UMA(uma-s-1p1 · omat · default)
  + E_D3(BJ 2체) · FIRE fmax 0.02 · 3000 스텝 · 셀 고정 (CLAUDE.md: vc-relax 없음 · argyrodite 슬랩도 고정셀) · 격자 = S0 의 PBE+D3 값.
  B1 (LPSCl|Li) = 강체 d 훑기 (1.4–3.6 Å · 12 점 · 가장 낮은 셋 포물선) + Li 이완판 (G7) · 위치 = Λ 위 3×3 · 정합 쌍은 bcc 이어짐 점 덧.
B8a (덧붙임 2): 규칙 (a) = 아핀 사상 주 늘림 ≤ 1 % · 모든 원자 bcc 자리 0.3 Å 안 (rule_a_bcc) · 면 = 바탕 bcc (110) · 면마다 Li₃Ag 검사 ·
  정합 판정 = S0 a(bcc Li) 대 S0b a(Li₃Ag 바탕 bcc) |차| ≤ 1 % → 정합 (bcc 이어짐 덧점 · W 최대) · 아니면 부정합 (§3 맞춤 · 9 점 · 평균형) ·
  판 = 바탕 (110) 면 4 장 · Li(110) 5 층 · d₀ 2.43 · U 단계만. 다섯 상 S0 (덧붙임 1 판 14bd1d4e 로 만든 격자) 는 허용 목록 (PREREG_COMPAT) 으로 받는다.
  B8a 는 다른 쌍을 기다리게 하지 않는다: 계획 · 큐는 다섯 상 격자로 먼저 돌고, s0b 가 오면 --append_b8a 가 plan_b8a.json 과 잡 하나를 더한다 —
  도는 큐는 다음 잡 차례에 그것을 보고 (러너는 안 바뀐다), B8a 잡은 다른 쌍의 준비된 잡 뒤에 선다 · B8a 가 규칙에서 막히면 b8a_blocked.json 에 적고 B8a 만 멈춘다.
⛔ 결과 전 규칙: 화면 · 로그에는 잡 id · 스텝 · 벽시계 · 게이트 통과 여부만 — W · 에너지 · γLi 는 원자료 파일에만 (판독은 --readout).
⛔ 못 하는 것: DFT 확인 (V 단계 B7 · 개정 3) 입력을 만들지 않는다 · B8a 의 D 단계 입력을 만들지 않는다 (덧붙임 2 ⑥ — '1차 D 값을 본 뒤 다시') ·
   B2 · B4 의 DFT 프로브 · 외주는 안 한다 (B4 는 덧붙임 5 ① 로 LiCl(110) — 옛 U4 대체 면이 이제 B4 다) · UMA 값을 DEM 에 넘기지 않는다 (개정 1 · 3) ·
   덧붙임 5: B4 (LiCl(110)) · E2 (Li(100)) 는 면을 바꿨다 — 사전등록 원래 면의 W 와 같은 양이 아니다 (계획 · 모형 메타 · 판독에 면 표지를 늘 단다 ·
   면 표지 없이 견주지 않는다) · B6 은 U 단계만 — V · D 입력 · D 위치를 내지 않는다 (판독의 §10 고르기는 U 대조 (두께 · G12) 에만 쓰고 'D 위치 아님' 을 단다) ·
   B5ctl 이 빠져 B5 의 Li 면 (110) 선택이 면 대조로 확인되지 않는다 (판독 B5 줄에 그 한계를 싣는다) · B6 맨 뒤는 큐 정렬만이다 — B8a 가 덧붙을 때까지
   B6 을 붙잡아 두지 않는다 (B8a 가 늦게 덧붙으면 그 전에 이미 돈 B6 잡이 있을 수 있다) · 시험 격자 (s0dir_lattice — S0 원형 셀 × 첫 판 극소 방향) 는 시험용이다
   (합친 격자 값은 gabia 에만 있어 여기서 재현하지 못한다 · 결과를 본 선택 아님) · B8b (고정 4×2 정합 셀) · E1 (고정 SE 셀) 은 §3 맞춤이 아니라 G6 만 본다 —
   --match 표에 없다 (합친 격자의 B8b G6 는 계획 (--plan) 이 처음 본다) ·
   표면 에너지로 면 · 종단을 고르지 않는다 · 대칭 등가 위치를 줄이지 않는다 (다 돈다) ·
   규칙 (a) 의 늘림은 Minkowski 축약 기저끼리 (순열 · 부호) 견준 값이다 — bcc 근처 격자에는 정확하지만 먼 격자 (fcc 58.74 %) 는 최솟값 (Bain ≈ 20.6 %) 이 아니라 위 어림 ·
   보고의 fcc 칸도 같은 위 어림이다 (fcc 축약 기저는 꼴이 여럿이라 완전 fcc 도 0 이 아닐 수 있다 — L1₂ 장난감 41.42 %) · 판정에는 bcc 칸만 쓴다 ·
   0.3 Å 는 늘어난 (실제) 부분격자 자리에서 잰다 (이상 bcc 로 옮긴 뒤가 아니다 · 늘림 ≤ 1 % 라 차이 ≤ 0.003 Å) ·
   B8a 의 {110} 고르기는 바탕 축 (데카르트 x · y 쪽) 에서 결정적으로 하나 — 점군이 m-3m 보다 낮은 질서면 {110} 변형들이 같지 않다 (Li₃Ag Fm-3m 은 같다) ·
   덧붙임 2 는 mp-865875 (받은 원시 셀 sha256) 에만 정했다 — 다른 Li₃Ag 구조로는 S0b · B8a 를 만들지 않는다 (사용자 결정) ·
   B8a 맞춤의 상대 지수 상한 B8A_NP (12) 는 덧붙임에 없는 도구 칸이다 (고르는 셀 = 넓이 순 상위 10 개 중 메모리 최소 — NP 는 찾는 폭만 넓힌다 ·
   부정합 갈래의 가장 작은 맞춤은 지수 8 · ≈ 232 Å² 라 B8a 는 다른 쌍보다 큰 셀이다 — 붙음 ≈ 260 원자 · 두께 대조 ≈ 430 원자) ·
   덧붙임 4: 다시 잴 상 · 새 가운데는 ① ② 규칙으로만 고른다 (손으로 고르는 칸 없음) · 한 번만 (다시 잰 판을 다시 재지 않는다 — 다시 FAIL 이면 'S0 FAIL' 라벨 · 사용자) ·
   ② 가 방향을 안 정하는 경우 (맞춤 실패인데 가장 낮은 점이 창 안 · Li₃P 가장 낮은 격자점에 끝 성분 없음) 는 라벨 'S0 다시 잡기 규칙 밖' 만 남긴다 (도구 칸 · 지어내지 않는다) ·
   경계는 소수 9 자리로 비교한다 (정확히 경계 = 끝 아님 · 한계와 같음 = 됨) · 외삽 V₀ (창 밖) 가 맞는지는 새 점을 재야 안다 ·
   합친 파일을 읽는 쪽 (gabia) 은 두 격자 파일이 없어 상 값을 바이트로 다시 대조하지 못한다 (합칠 때 kgy 가 두 파일 sha256 · 고르기를 본다 · 읽을 때는
   적힌 묶임 · 출처 ↔ ① 만) · 합치지 않은 첫 판 파일은 다시 잴 상 (창 끝) 이 있으면 거부한다 — 그 창은 도구 상수 (±6 % · Li₃P 원형 a₀ c₀) 로 다시 만든 것이다.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import se_sym_slab as S                      # noqa: E402
import build_aprime_interfaces as B          # noqa: E402

SlabError = S.SlabError
REPO = S.REPO
PREREG = "db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json"
PREREG_SHA256 = "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59"   # 비준 판 83ecdabb + 덧붙임 1 (14bd1d4e) + 덧붙임 2 (사용자 비준 2026-12-01 저녁)
# ⚠ 12-01: 덧붙임 1 을 사전등록에 적은 뒤 이 줄을 안 고쳐서 gabia 블록 1 · kgy S0 가 ③ 에서 멈췄다 (옛 결속 70bc4909 = 덧붙임 전 판) —
#   결속된 파일을 고치면 이 줄과 selftest 를 **같은 커밋**에서 같이 본다 (덧붙임 2 는 그렇게 했다 · ⑦).
CARD = "db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json"
DECISIONS_REQUIRED = ("D-2026-12-01-wad-agc-li-interfaces-prereg", "D-2026-12-01-wad-agc-li-interfaces-amend3",
                      "D-2026-12-01-wad-agc-li-prereg-addendum1", "D-2026-12-01-wad-agc-li-prereg-addendum2")
EXCEPTION_ID = "D-2026-12-01-gabia-uma-coexist-bsite-wad-u"
SCHEMA_PLAN, SCHEMA_S0, SCHEMA_LAT = "wad_agc_li_plan/v1", "wad_agc_li_s0_plan/v1", "wad_agc_li_s0_lattice/v1"
SCHEMA_S0B, SCHEMA_LAT_B, SCHEMA_PLAN_B8A = "wad_agc_li_s0b_plan/v1", "wad_agc_li_s0b_lattice/v1", "wad_agc_li_plan_b8a/v1"
ADDENDUM2_KEY = "⏩_덧붙임_2_B8a_Li3Ag_2026_12_01 (결과 전 · 계산 0 건)"
# ── 덧붙임 4 (S0 창을 옮겨 한 번 더 · 따로 파일 · 사전등록 파일은 안 바뀐다 · 결과 전 · W 0 건) ──
ADDENDUM4_FILE = "db/properties/wad_agc_li_interfaces_prereg_addendum4_2026_12_02.json"
ADDENDUM4_SHA256 = "123af4e826830732a4b2bd6ad5f80f79bff924d629f26cf69d6d70cc456baf2b"
ADDENDUM4_DECISION = "D-2026-12-02-wad-agc-li-prereg-addendum4"
SCHEMA_S0R, SCHEMA_S0BR = "wad_agc_li_s0r_plan/v1", "wad_agc_li_s0br_plan/v1"
SCHEMA_LAT_R, SCHEMA_LAT_BR = "wad_agc_li_s0r_lattice/v1", "wad_agc_li_s0br_lattice/v1"
RC_FILES = {"s0": ("s0_plan.json", SCHEMA_S0, SCHEMA_LAT), "s0b": ("s0b_plan.json", SCHEMA_S0B, SCHEMA_LAT_B),      # 종류 → (계획 파일 · 계획 schema · 격자 schema)
            "s0r": ("s0r_plan.json", SCHEMA_S0R, SCHEMA_LAT_R), "s0br": ("s0br_plan.json", SCHEMA_S0BR, SCHEMA_LAT_BR)}
RC_KIND = {"s0": "s0r", "s0b": "s0br"}         # 첫 판 → 다시 잰 판 (폴더 이름 = 종류 · ⑦ '폴더 s0br')
RC_EDGE_V, RC_EDGE_LI3P = 0.02, 0.01            # ① (b) 창 끝 한 칸 안 — 입방 (V₀ − V_min)/V_ref < 0.02 · Li₃P |a/a₀ − 1| 또는 |c/c₀ − 1| > 0.01
RC_STEP_V, RC_STEP_LI3P = 0.02, 0.01            # ② 맞춤 실패면 가장 낮은 점에서 끝 쪽으로 한 칸 (부피 2 % · Li₃P 1 %) 더
RC_LIM_V, RC_LIM_LI3P = 0.18, 0.06              # ② 이동 한계 — 입방 |V_c/V_ref − 1| ≤ 0.18 · Li₃P |Δa/a₀| · |Δc/c₀| ≤ 0.06
RC_LABEL_LIMIT, RC_LABEL_FAIL = "S0 창 이동 한계", "S0 FAIL"          # ② 넘음 · ⑤ 다시 잰 판도 FAIL — 그 격자가 필요한 쌍은 만들지 않는다 (사용자에게)
RC_LABEL_RULE = "S0 다시 잡기 규칙 밖"           # 도구 칸 (덧붙임에 없음) — ② 가 방향을 정하지 않는 경우 (맞춤 실패인데 가장 낮은 점이 창 안 등) · 지어내지 않는다
RC_ROUND = 9                                    # 경계 비교 자리 (정확히 경계 = 끝 아님 · 한계와 같음 = 됨 — 부동소수 잡음 ≪ 1e-9 가 경계를 넘기지 않게)
# ── 덧붙임 5 (합친 S0 격자에서 사전등록 짝 §3 맞춤이 없어진 네 쌍의 갈래 · 따로 파일 · 사전등록 · 덧붙임 4 파일은 안 바뀐다 · 결과 전 · W 0 건) ──
ADDENDUM5_FILE = "db/properties/wad_agc_li_interfaces_prereg_addendum5_2026_12_02.json"
ADDENDUM5_SHA256 = "eb02e7677389bdbde51ca62e781a09fa0709922f16c7de29108f27f932114c22"
ADDENDUM5_DECISION = "D-2026-12-02-wad-agc-li-prereg-addendum5"
B4_LABEL = "LiCl(110) — LiCl(100) 아님"                 # ① 요약표 · 보고 스칼라 옆에 늘 (B2–B4 최솟값 칸에 들어가는 쌍이라 면 표지를 같이 넘긴다)
E2_LABEL = "Li(100) — 다른 쌍은 Li(110)"                # ④ B1 과 같은 표지 · γLi 짝도 Li(100)
B6_STAGE = "U 단계만 (DFT 검증 없음 · 덧붙임 5 ③)"       # ③ 덧붙임 3 ② 라벨 · V · D 잡 없음 · 큐 맨 뒤
B5CTL_LABEL = "맞춤 없음 (S0 격자 · 덧붙임 5 ②)"          # ② 계획 · 잡 · 표에서 계산하지 않는다 · 요약표 면 대조 칸에 라벨만
B5CTL_LIMIT = "B5 의 Li 면 (110) 선택이 면 대조로 확인되지 않는다"     # 덧붙임 5 '못 하는 것' 셋째 — 판독 B5 줄에 싣는다
A5_LINE = "합친 S0 격자에서 네 쌍 (B4 · B5ctl · B6 · E2) 의 사전등록 짝 맞춤이 없어 덧붙임 5 로 바꿨다"   # '보고할_때' 한 줄
# ── 사전등록 판 허용 목록 (덧붙임 2 · 잠금 경로) ──
#   S0 격자 파일은 그 S0 를 만든 판의 사전등록 지문 (prereg_sha256) 을 들고 온다. 지금 판이 아니면 **이 목록에 있을 때만** 받는다 —
#   항목마다 '그 판 = 지금 판에서 keys_added 를 뺀 것' 을 도구가 바이트로 다시 만들어 본다 (적어 둔 이유가 맞는지 기계가 확인한다 ·
#   그 사이 §8 S0 설정 같은 다른 곳이 바뀌었으면 다시 만든 지문이 달라 거부된다). 목록 밖 · 이유가 안 맞는 판 · 다른 종류 기록은 거부한다.
PREREG_COMPAT = {
    "14bd1d4e2cac474f7436a2200fe1bdd3ba622b316531cf42fe09b8398bafc551": {
        "kinds": ("s0",),
        "keys_added": (ADDENDUM2_KEY,),
        "why": "덧붙임 1 판 — kgy S0 (bcc Li · Li₂S · LiCl · Li₃P · Li₁₅Ag · 53 점) 를 이 판으로 만들었다 · 덧붙임 2 는 키 하나만 더했고 "
               "§8 S0 설정 · 다섯 상 · 점을 바꾸지 않았다 (④ '도는 S0 (53 점) 는 건드리지 않고 따로 (s0b)') → 같은 설정의 S0 격자다",
    },
}

# ── 사전등록 값 (결과를 보고 바꾸지 않는다 · selftest '사전등록 대조' 가 PREREG 본문과 맞춰 본다) ──
PROV = {"a_Li": 3.43, "a_SE": 10.0550956357, "a_Li2S": 5.69, "a_Li3P": 4.25, "c_Li3P": 7.58, "a_LiCl": 5.10,
        "a_Ag": 4.07045, "a_C": 2.46604, "d_gr": 3.35, "a_Li15Ag": 3.40}      # §3 잠정 격자 (scan_record.PROV) · Li₁₅Ag 3.40 = §3 B8b 가정 — 시험용
A_AG, A_C, D_GR, A_SE = B.A_AG_PBE_D3, B.A_C_PBE_D3, 3.35, B.SE_A        # §1: Ag · 흑연 · SE 는 기존 상수 그대로 (S0 안 함)
FMAX, MAX_STEPS = 0.02, 3000                  # §7 · G0
FIX_TOL_A = 1e-4                              # G0 고정 · 면내 고정 원자 이동
VAC_A, MARGIN_A = 15.0, 1.0                   # §4 상자 · G3 ①
EPS_MAX, AREA_MAX, AREA_LABEL = B.STRAIN_MAX_PCT, B.STRAIN_AREA_MAX_PCT, B.STRAIN_AREA_LABEL_PCT   # G6 3.0 · 6.0 · 5.0
G5_SPREAD = 0.15                              # G5 (max − min)/|평균|
G7_DISP_A, G7_ANION_WIN_A = 0.8, 1.0          # G7
G9_GAMMA_TOL, G9_FIT_N = 0.01, 4              # G9 ① γLi 두께 · 직선 맞춤 가장 큰 N 넷
THICK_LABEL_J = 0.02                          # §4 U 두께 대조 라벨
G10_CH_MAX, G10_HLI_MIN, G10_CC_MAX = 1.25, 1.8, 1.6
G11_TOL_J, G12_TOL_J = 0.05, 0.02
SLIP_A = 0.2                                  # §5 미끄러짐 라벨
D0 = {"Li-S": 2.6, "Li-Cl": 2.6, "Li-P": 2.6, "Li-C": 2.4, "Li-adLi": 2.6, "Li-Ag": 2.7, "Li-Li": 2.43}   # §4 d₀ 시작
D0_E2_SCAN, D0_E1_OPEN = 2.3, 2.6             # 덧붙임 1 ② (비준) — E2 = scan_record 의 2.3 · E1 2.6 (LPSCl 접촉과 같은 값) · 시작값이고 이완이 정한다
B1L_A_SE = {"Li": 20, "P": 4, "S": 18, "Cl": 4}   # 덧붙임 1 ① (비준) — B1 Li 바깥 2 층 SE = 46 원자 · 중성 (사전등록 §1 의 '48 · Li₂₂' 는 전하 +2 오기)
ADLI_H_A = 1.8                                # B6 흡착 Li 높이 시작 (scan_record B6 두께 8.5 = 흑연 6.7 + 1.8) — 이완이 정한다
B1_D_SCAN = tuple(round(1.4 + 0.2 * k, 2) for k in range(12))        # §6 B1 U: 1.4–3.6 Å · 0.2 Å · 12 점
POISSON_PTS = (-0.03, -0.02, -0.01, 0.0, 0.01, 0.02, 0.03)           # §4 포아송 7 점 ±3 %
EOS_V_PTS = (-0.06, -0.04, -0.02, 0.0, 0.02, 0.04, 0.06)              # §8 S0 부피 ±6 % 7 점
LI3P_PTS = (-0.02, -0.01, 0.0, 0.01, 0.02)                            # §8 S0 Li₃P a · c ±2 % 5×5
K_SPACING = 0.20                              # §8 k: n_i = ceil(|b_i| / 0.20 Å⁻¹)
REG_N = 3                                     # §5 3×3
CH_A = 1.09                                   # §2 C–H 시작
LI_LAYERS = {"110": 5, "100": 7, "111": 11}   # §4 D 모형
LI_THICK_ADD, PARTNER_THICK_ADD = 4, 2        # §4 두께 대조 (Li +4 층 · 상대 +2 단위)
GAMMA_N = {"110": (5, 7, 9, 11, 13), "100": (7, 9, 11, 13, 15, 17), "111": (11, 13, 15, 17, 19, 21, 23, 25)}   # G9 ①
EV_A2_J = 16.02176634


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _jdump(obj, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1, default=float)
        fh.write("\n")
    os.replace(tmp, path)


def check_prereg(repo=REPO):
    p = os.path.join(repo, PREREG)
    s = _sha(p)
    if s != PREREG_SHA256:
        raise SlabError(f"사전등록 {PREREG} sha256 {s[:16]} ≠ 결속 {PREREG_SHA256[:16]} — 이 도구는 비준 판에만 쓴다 (덧붙임이 있으면 도구와 함께 새 판으로)")
    return s


def prereg_version_ok(sha, kind, repo=REPO, compat=None):
    """기록 (kind = 's0' 격자 · 's0b' 격자) 이 들고 온 사전등록 지문 → 받는 이유 (문자열) · 아니면 SlabError — 잠금 경로 (다음 단을 잘못 여는 길).
    지금 판이면 받는다 · PREREG_COMPAT 항목이면 kind 가 맞고 '지금 판 − keys_added' 가 그 지문을 바이트로 다시 낼 때만 받는다 (이유를 기계가 확인)."""
    import collections
    cur = check_prereg(repo)
    if not (isinstance(sha, str) and len(sha) == 64):
        raise SlabError(f"{kind} 기록에 사전등록 지문 (prereg_sha256) 이 없거나 꼴이 틀리다 ({str(sha)[:20]!r}) — 어느 판으로 만든 것인지 모르면 받지 않는다")
    if sha == cur:
        return "지금 판"
    ent = (PREREG_COMPAT if compat is None else compat).get(sha)
    if ent is None:
        raise SlabError(f"{kind} 기록의 사전등록 지문 {sha[:16]} 은 지금 판 ({cur[:16]}) 도 허용 목록도 아니다 — 옛 판을 조용히 받지 않는다")
    if kind not in ent["kinds"]:
        raise SlabError(f"사전등록 {sha[:16]} 은 {list(ent['kinds'])} 기록에만 허용된다 — {kind} 기록은 지금 판으로 만들어야 한다")
    d = json.load(open(os.path.join(repo, PREREG), encoding="utf-8"), object_pairs_hook=collections.OrderedDict)
    for k in ent["keys_added"]:
        if k not in d:
            raise SlabError(f"허용 목록 {sha[:16]}: 지금 판에 '{k[:24]}…' 키가 없다 — 적어 둔 이유가 맞지 않는다 · 받지 않는다")
        d.pop(k)
    again = hashlib.sha256(json.dumps(d, ensure_ascii=False, indent=1).encode("utf-8")).hexdigest()
    if again != sha:
        raise SlabError(f"허용 목록 {sha[:16]}: 지금 판에서 더한 키를 빼도 그 판이 안 나온다 ({again[:16]}) — 그 사이 다른 곳이 바뀌었다 · 받지 않는다")
    return ent["why"]


def decision_states(ids, repo=REPO):
    D = json.load(open(os.path.join(repo, "db", "governance", "decisions.json"), encoding="utf-8"))
    L = D["decisions"] if isinstance(D, dict) else D
    out = {}
    for i in ids:
        x = [e for e in L if e.get("id") == i]
        out[i] = x[0].get("decision_state", "") if x else ""
    return out


def check_decisions(repo=REPO):
    """DECISIONS_REQUIRED 가 원장에서 전부 active 인가 — 아니면 SlabError (계획 · S0b · B8a 덧붙임이 먼저 본다)."""
    st = decision_states(DECISIONS_REQUIRED, repo)
    bad = {k: (v or "없음") for k, v in st.items() if v != "active"}
    if bad:
        raise SlabError(f"결정이 원장에서 active 가 아니다 {bad} — active 일 때만 만든다")
    return st


def check_addendum4(repo=REPO):
    """덧붙임 4 결속 — 파일 sha256 = ADDENDUM4_SHA256 · 결정 ADDENDUM4_DECISION 이 원장에서 active · 그 원장 항목의 addendum_sha256 도 같은 값
    (셋 중 하나라도 아니면 SlabError). 다시 재기 (--s0_recenter) · 합치기 (--s0_merge) · 합친 격자를 읽는 두 곳 (load_lattice · load_s0b_lattice) 이 먼저 본다."""
    p = os.path.join(repo, ADDENDUM4_FILE)
    s = _sha(p) if os.path.isfile(p) else "없음"
    if s != ADDENDUM4_SHA256:
        raise SlabError(f"덧붙임 4 {ADDENDUM4_FILE} sha256 {s[:16]} ≠ 결속 {ADDENDUM4_SHA256[:16]} — 비준 판에만 쓴다")
    st = decision_states((ADDENDUM4_DECISION,), repo).get(ADDENDUM4_DECISION, "")
    if st != "active":
        raise SlabError(f"결정 {ADDENDUM4_DECISION} 가 원장에서 active 가 아니다 ({st or '없음'}) — 덧붙임 4 는 active 일 때만")
    D = json.load(open(os.path.join(repo, "db", "governance", "decisions.json"), encoding="utf-8"))
    e = next((x for x in (D["decisions"] if isinstance(D, dict) else D) if x.get("id") == ADDENDUM4_DECISION), {})
    if e.get("addendum_sha256") != ADDENDUM4_SHA256:
        raise SlabError(f"원장 {ADDENDUM4_DECISION} 의 addendum_sha256 {str(e.get('addendum_sha256'))[:16]} ≠ 결속 {ADDENDUM4_SHA256[:16]} — 결정과 파일이 다른 판이다")
    return s


def check_addendum5(repo=REPO):
    """덧붙임 5 결속 (check_addendum4 와 같은 꼴) — 파일 sha256 = ADDENDUM5_SHA256 · 결정 ADDENDUM5_DECISION 이 원장에서 active · 그 원장 항목의
    addendum_sha256 도 같은 값 (셋 중 하나라도 아니면 SlabError). 계획 (make_plan) 이 먼저 보고 plan.json 에 지문을 적는다 — 그 뒤 계획을 읽는 곳 (_plan) 은 그 지문을 본다."""
    p = os.path.join(repo, ADDENDUM5_FILE)
    s = _sha(p) if os.path.isfile(p) else "없음"
    if s != ADDENDUM5_SHA256:
        raise SlabError(f"덧붙임 5 {ADDENDUM5_FILE} sha256 {s[:16]} ≠ 결속 {ADDENDUM5_SHA256[:16]} — 비준 판에만 쓴다")
    st = decision_states((ADDENDUM5_DECISION,), repo).get(ADDENDUM5_DECISION, "")
    if st != "active":
        raise SlabError(f"결정 {ADDENDUM5_DECISION} 가 원장에서 active 가 아니다 ({st or '없음'}) — 덧붙임 5 는 active 일 때만")
    D = json.load(open(os.path.join(repo, "db", "governance", "decisions.json"), encoding="utf-8"))
    e = next((x for x in (D["decisions"] if isinstance(D, dict) else D) if x.get("id") == ADDENDUM5_DECISION), {})
    if e.get("addendum_sha256") != ADDENDUM5_SHA256:
        raise SlabError(f"원장 {ADDENDUM5_DECISION} 의 addendum_sha256 {str(e.get('addendum_sha256'))[:16]} ≠ 결속 {ADDENDUM5_SHA256[:16]} — 결정과 파일이 다른 판이다")
    return s


# ─────────────────────────────── 격자 (S0 또는 잠정) ───────────────────────────────
def hexl(a):
    return np.array([[a, a / 2.0], [0.0, a * math.sqrt(3) / 2.0]])


def sq(a):
    return np.array([[a, 0.0], [0.0, a]])


def rect(a, b):
    return np.array([[a, 0.0], [0.0, b]])


def li2d(a, facet):
    """match.py 의 Li 면 원시 격자 (열) — li110 · li100 · li111."""
    if facet == "110":
        return np.array([[a, a / 2.0], [0.0, a / math.sqrt(2)]])
    if facet == "100":
        return sq(a)
    if facet == "111":
        s = a * math.sqrt(2)
        return np.array([[s, s / 2.0], [0.0, s * math.sqrt(3) / 2.0]])
    raise SlabError(f"모르는 Li 면 {facet}")


def load_lattice(path=None, allow_provisional=False):
    """S0 격자 JSON (s0_collect 산출 · 또는 덧붙임 4 합친 파일 s0_merge 산출) → 격자 dict. path 없이 부르면 잠정 격자 (시험 · 맞춤 표 재현만 · allow_provisional 필수).
    ⛔ 사전등록 §7: U 단계 격자 = S0 의 PBE+D3 값 — 실행 계획 (--plan) 은 잠정 격자를 거부한다.
    ⛔ 덧붙임 4 ⑥: 다시 잰 판 격자 (s0r schema) 를 그대로 주면 거부 · 합친 파일 ('merged') 은 결속 (_check_merged) 을 본다 ·
       합치지 않은 첫 판 파일에 다시 잴 상 (PASS 인데 극소가 창 끝 한 칸 안 · ① (b)) 이 있으면 거부 — 그 파일은 U 단계 격자가 아니다."""
    if path is None:
        if not allow_provisional:
            raise SlabError("격자 JSON 이 없다 — U 단계는 S0 (PBE+D3 고정셀 EOS) 격자로만 만든다 (사전등록 §7 · §3 다시 맞춤 규칙)")
        L = dict(PROV); L.update({"source": "provisional (사전등록 §3 잠정 · 시험용)", "sha256": None, "li3ag": None})
        return L
    d = json.load(open(path, encoding="utf-8"))
    if d.get("schema") in (SCHEMA_LAT_R, SCHEMA_LAT_BR):
        raise SlabError("다시 잰 판 격자 (s0r · s0br) 는 그대로 쓰지 않는다 — 첫 판과 합친 파일 (--s0_merge) 만 받는다 (덧붙임 4 ⑥)")
    if d.get("schema") != SCHEMA_LAT:
        raise SlabError(f"격자 파일 schema {d.get('schema')!r} ≠ {SCHEMA_LAT}")
    merged = _check_merged(d, "s0") if "merged" in d else None
    why = prereg_version_ok(d.get("prereg_sha256"), "s0")          # 지금 판 · 허용 목록 (덧붙임 1 판) 만 — 아니면 거부
    ph = d.get("phases", {})
    need = {"Li_bcc": "a_A", "Li2S": "a_A", "LiCl": "a_A", "Li3P": ("a_A", "c_A"), "Li15Ag": "a_bcc_A"}
    for k in need:
        if k not in ph or ph[k].get("gate") != "PASS":
            raise SlabError(f"S0 격자 {k} 가 없거나 게이트 PASS 가 아니다 ({(ph.get(k) or {}).get('gate')}) — 그 격자로 만들지 않는다")
    edge = [] if merged is not None else _raw_recenter_needed(d)
    if edge:
        raise SlabError(f"S0 격자 {edge} 는 PASS 지만 극소가 창 끝 한 칸 안이다 — 덧붙임 4 ① (b) · ⑥: 다시 잰 뒤 합친 파일 (--s0_merge) 로만 만든다")
    L = {"a_Li": ph["Li_bcc"]["a_A"], "a_Li2S": ph["Li2S"]["a_A"], "a_LiCl": ph["LiCl"]["a_A"], "a_Li3P": ph["Li3P"]["a_A"],
         "c_Li3P": ph["Li3P"]["c_A"], "a_Li15Ag": ph["Li15Ag"]["a_bcc_A"], "a_Ag": A_AG, "a_C": A_C, "d_gr": D_GR, "a_SE": A_SE,
         "source": f"S0 {os.path.basename(path)}", "sha256": _sha(path), "li3ag": ph.get("Li3Ag"),
         "prereg_sha256_of_s0": d["prereg_sha256"], "prereg_accept": why}
    if merged is not None:
        L["merged_from"] = merged
    for k, v in L.items():
        if k.startswith(("a_", "c_", "d_")) and not (isinstance(v, (int, float)) and np.isfinite(v) and 1.0 < v < 20.0):
            raise SlabError(f"격자 {k} = {v!r} — 유한한 Å 값이 아니다")
    return L


# 시험 격자 (덧붙임 5 시험용 · 결과를 본 선택 아님) — 합친 S0 격자 값은 gabia 에만 있어 여기서 재현하지 못한다. S0 첫 판 극소 방향 (12-02 00:10 게이트 기록 ·
#   기하: bcc Li V₀/V_ref 0.907 · Li₁₅Ag 0.837 · Li₂S 0.947 · LiCl 0.972 → a 배율 0.968 · 0.942 · 0.982 · 0.990 · Li₃P a −2.6 % · c −3.1 %) 을 **S0 원형 셀** 에 건다
#   (s0_prototypes — bcc Li · Li₁₅Ag 는 a 3.43 · Li₂S · LiCl · Li₃P 는 MP 파일 · 원형 = 그 배율의 기준). 잠정 격자 PROV (Li₁₅Ag 3.40 · Li₂S 5.69 · LiCl 5.10 ·
#   Li₃P 4.25/7.58 — 원형과 다르다) 에 바로 걸면 B2 (Li₂S 5.588 · 맞춤 없음) · B8b (Li₁₅Ag 3.203 → 고정 4×2 셀 주 변형 −3.54 % · G6 거부) 가 깨진다 —
#   원형 기준이면 계획용 쌍 전부가 맞고 사전등록 짝 넷 (B4 LiCl(100) · B5ctl · B6 상한 10 · E2 Li(110)) 은 맞춤이 없다 (gabia 블록 2 ③ 과 같은 꼴 · selftest).
TEST_S0_DIR = {"a_Li": 0.968, "a_Li15Ag": 0.942, "a_Li2S": 0.982, "a_LiCl": 0.990, "a_Li3P": 0.974, "c_Li3P": 0.969}


def s0dir_lattice():
    """시험 격자 dict (위 주석) — PROV + {k: S0 원형 값 × TEST_S0_DIR[k]} · source '시험 격자 …' (S0 아님 — 계획은 allow_provisional 시험에서만 받는다)."""
    protos, mp = s0_prototypes()
    c3 = protos["Li3P"].cell.array
    ref = {"a_Li": PROV["a_Li"], "a_Li15Ag": PROV["a_Li"], "a_Li2S": mp["Li2S_a_MP_A"], "a_LiCl": mp["LiCl_a_MP_A"],
           "a_Li3P": float(np.linalg.norm(c3[0])), "c_Li3P": float(np.linalg.norm(c3[2]))}
    L = dict(PROV)
    L.update({k: ref[k] * f for k, f in TEST_S0_DIR.items()})
    L.update({"source": "시험 격자 (S0 원형 셀 × 첫 판 극소 방향 · 시험용 · 결과를 본 선택 아님)", "sha256": None, "li3ag": None,
              "test_scale": dict(TEST_S0_DIR), "test_ref_A": ref})
    return L


# ─────────────────────────────── 메모리 모형 (scan_record pick 규칙) ───────────────────────────────
ZV = {"Li": 3, "P": 5, "S": 6, "Cl": 7, "C": 4, "H": 1, "Ag": 19}
NH = {"Li": 13, "P": 18, "S": 18, "Cl": 18, "C": 8, "H": 2, "Ag": 18}
US = {"Li", "P", "S", "Cl", "C", "H"}


def mem_model_GB(comp, V_A3):
    """design.py mem_GB 그대로 (52/520 Ry) — 맞춤 고르기 (§3 '메모리 모형이 가장 작은 셀') 에만 쓴다 · 판정 아님."""
    ngm, npw = 1351.0 * V_A3, 42.7 * V_A3
    nel = sum(ZV[e] * n for e, n in comp.items())
    nbnd = int(max(1.2 * nel / 2, nel / 2 + 4))
    nbeta = sum(NH[e] * n for e, n in comp.items())
    dense = max([(NH[e] * (NH[e] + 1) // 2 + n) for e, n in comp.items() if e in US] or [0])
    return 16.0 * (ngm * (dense + 137) + npw * (nbeta + nbnd)) / 1e9


# scan_record.py 의 D 표 (std 행) — (상대 원시칸 조성, 상대 두께 Å, Li 면, Li 층, d₀, NP) · 고르기 규칙의 일부라 그대로 옮긴다
# ⛔ 덧붙임 5 (2026-12-02): 이 표는 사전등록 §3 판으로 **얼린다** (PICK_PREREG · 바꾸지 않는다) — 사전등록 §3 표 재현 (compare_prereg_table · 잠정 격자 시험) 에만 쓴다.
#   계획 · --match 는 아래 PICK (덧붙임 5 판) 을 쓴다.
PICK_PREREG = {"B1": ({"Li": 28, "P": 4, "S": 22, "Cl": 4}, 8.6, "100", 7, 2.6, 2),
               "B2": ({"Li": 8, "S": 4}, 11.5, "100", 7, 2.6, 12), "B3": ({"Li": 9, "P": 3}, 10.1, "110", 5, 2.6, 12),
               "B4": ({"Li": 5, "Cl": 5}, 10.2, "110", 5, 2.6, 16), "B5": ({"C": 6}, 6.7, "110", 5, 2.4, 30),
               "B5ctl": ({"C": 6}, 6.7, "111", 11, 2.4, 8), "B6": ({"C": 18, "Li": 1}, 8.5, "110", 5, 2.6, 10),
               "B7": ({"Ag": 4}, 7.05, "110", 5, 2.7, 16), "E2": ({"C": 24, "H": 4}, 10.7, "110", 5, 2.3, 4)}
B4_PLANES = 6                                     # 덧붙임 5 ① — LiCl(110) 판 6 층 (사전등록 §3 대체 행 · §4 'LiCl(110) 6 층 (9.0 Å)' 과 같은 층 수)


def licl110_d(a):
    """암염 (110) 면 간격 d₁₁₀ = a/(2√2) — 면마다 Li 1 · Cl 1 (원시 면칸 rect(a, a/√2) 하나에)."""
    return a / (2.0 * math.sqrt(2.0))


def b4_thick_A(L):
    """덧붙임 5 ① B4 상대 두께 tA = (6 − 1)·d₁₁₀ — 격자 (S0 LiCl a) 에서 낸다 (§3 고르기 메모리 모형의 c 에 들어간다 · partner_slab B4 판의 z 폭과 같다)."""
    return (B4_PLANES - 1) * licl110_d(L["a_LiCl"])


# 덧붙임 5 판 (계획용) — ① B4 = LiCl(110) (조성 6 면 × (Li 1 · Cl 1) · 두께는 격자에서) ② B5ctl 뺌 ③ B6 상한 10 → 20 (나머지 그대로) ④ E2 = Li(100) 7 층 · d₀ 2.3 · 상한 4
PICK = {k: v for k, v in PICK_PREREG.items() if k != "B5ctl"}
PICK.update({"B4": ({"Li": 6, "Cl": 6}, b4_thick_A, "110", 5, 2.6, 16),
             "B6": ({"C": 18, "Li": 1}, 8.5, "110", 5, 2.6, 20),
             "E2": ({"C": 24, "H": 4}, 10.7, "100", 7, 2.3, 4)})
PICK_TABLES = {"a5": PICK, "prereg": PICK_PREREG}       # 표 이름 → 표 (partner_lattice · pick_match · match_table 의 table 인자)
A5_PREREG_PAIR = {"B4": "사전등록 짝 LiCl(100) | Li(110) · 상한 16 → 덧붙임 5 ① LiCl(110) (LiCl(100) 아님)",
                  "B6": "사전등록 짝 상대 지수 상한 10 → 덧붙임 5 ③ 상한 20 · U 단계만 (DFT 검증 없음)",
                  "E2": "사전등록 짝 Li(110) 5 층 → 덧붙임 5 ④ Li(100) 7 층 (다른 쌍은 Li(110))",
                  "B5ctl": "사전등록 짝 흑연 2×2 | Li(111) 1×1 · 상한 8 (B5 면 대조)"}


def _pick_table(table):
    """표 이름 ('a5' = 덧붙임 5 · 계획 · 'prereg' = 사전등록 §3 판 · 표 재현만) → 표 — 모르는 이름이면 SlabError (조용히 다른 표를 쓰지 않는다)."""
    if table not in PICK_TABLES:
        raise SlabError(f"맞춤 표 {table!r} 를 모른다 — 'a5' (덧붙임 5 · 계획) 또는 'prereg' (사전등록 §3 판 · 표 재현만)")
    return PICK_TABLES[table]


def pick_row(pair, L, table="a5"):
    """표의 쌍 한 줄 (조성, 두께, Li 면, Li 층, d₀, NP) — 두께가 함수면 (덧붙임 5 ① B4) 격자 L 에서 낸다 · 표에 없는 쌍이면 SlabError."""
    T = _pick_table(table)
    if pair not in T:
        raise SlabError(f"맞춤 표 {table} 에 {pair} 가 없다" + (f" — {B5CTL_LABEL} · 계획 밖" if pair == "B5ctl" else ""))
    pc, tA, f, NL, d0, NP = T[pair]
    return pc, (float(tA(L)) if callable(tA) else tA), f, NL, d0, NP


def partner_lattice(pair, L, table="a5"):
    """§3 맞춤의 상대 면 격자 (열) — 표 (table) 마다 같고 B4 만 다르다: 사전등록 = LiCl(100) (원시 a/√2 정사각) · 덧붙임 5 ① = LiCl(110) (a × a/√2 직사각)."""
    _pick_table(table)
    if pair == "B1":
        return sq(L["a_SE"])
    if pair == "B2":
        return hexl(L["a_Li2S"] / math.sqrt(2))
    if pair == "B3":
        return hexl(L["a_Li3P"])
    if pair == "B4":
        if table == "prereg":
            return sq(L["a_LiCl"] / math.sqrt(2))
        return rect(L["a_LiCl"], L["a_LiCl"] / math.sqrt(2))       # 덧붙임 5 ① — [001] (a) · [1-10]/2 (a/√2) · licl110_period 의 B2 와 같은 틀
    if pair in ("B5", "B5ctl"):
        return hexl(L["a_C"])
    if pair == "B6":
        return hexl(L["a_C"] * math.sqrt(3))
    if pair == "B7":
        return hexl(L["a_Ag"] / math.sqrt(2))
    if pair == "E2":
        return rect(L["a_C"], 2 * L["d_gr"])
    raise SlabError(f"맞춤 상대 격자 없음 {pair}")


def _pick(P, Lf, pc, tA, f, NL, d0, NP, a_li, what):
    """§3 맞춤 + 고르기 (scan_record 와 같은 규칙: 상위 10 개 중 메모리 모형 최소 · 같으면 최대 변형 작은 쪽) — 쌍 표 (PICK · PICK_PREREG) · B8a 가 같은 함수."""
    m = B.coincidence_match(P, Lf, NP=NP, NL=80, max_aspect=6.0)
    if not m:
        raise SlabError(f"{what}: 변형 ≤ {EPS_MAX} % · 면적 ≤ {AREA_MAX} % 맞춤이 없다 — §17 U3 · U4 갈래 (사용자)")
    dL = {"110": a_li / math.sqrt(2), "100": a_li / 2, "111": a_li / (2 * math.sqrt(3))}[f]
    best = None
    for r in m[:10]:
        nLi = r["nLi_per_layer"] * NL
        cb = {e: n * r["nP"] for e, n in pc.items()}
        cb["Li"] = cb.get("Li", 0) + nLi
        c = tA + d0 + (NL - 1) * dL + VAC_A + MARGIN_A
        cand = (mem_model_GB(cb, r["area_A2"] * c), r["max_eps_pct"])
        if best is None or cand < best[0]:
            best = (cand, r)
    return best[1]


def pick_match(pair, L, table="a5"):
    """§3 맞춤 + 고르기 → (r, P, Lf) — 표 (기본 PICK = 덧붙임 5 · 'prereg' = 사전등록 §3 판) 의 쌍 (B8a 는 b8a_pick)."""
    pc, tA, f, NL, d0, NP = pick_row(pair, L, table)
    P, Lf = partner_lattice(pair, L, table), li2d(L["a_Li"], f)
    return _pick(P, Lf, pc, tA, f, NL, d0, NP, L["a_Li"], pair), P, Lf


_B8A_PER = {}


def b8a_period(L):
    """B8a 상대 — Li₃Ag 원시 셀 (L['li3ag_prim_poscar'] · 받은 파일 그대로) 을 S0b 배율로 늘여 규칙 (a) (덧붙임 2 ①) → 바탕 bcc (110) 한 주기 (②) · 캐시."""
    import io
    from ase.io import read
    txt = L.get("li3ag_prim_poscar")
    if not txt or hashlib.sha256(txt.encode("utf-8")).hexdigest() != B8A_PRIM_SHA256:
        raise SlabError("B8a: Li₃Ag 원시 셀 글이 없거나 받은 파일 (mp-865875 prim sha256) 과 다르다")
    key = (B8A_PRIM_SHA256, round(float(L["li3ag_scale"]), 12))
    if key not in _B8A_PER:
        at = read(io.StringIO(txt), format="vasp")
        at.set_cell(at.cell.array * float(L["li3ag_scale"]), scale_atoms=True)
        ra = rule_a_bcc(at)
        if not ra["pass"]:
            raise SlabError(f"B8a: Li₃Ag 규칙 (a) 불통과 (늘림 {ra.get('bcc_stretch_pct')} % · 편차 {ra.get('max_dev_A')} Å) — 덧붙임 2 ① 밖 (사용자)")
        _B8A_PER[key] = (bcc110_period(at, ra), ra)
    per, ra = _B8A_PER[key]
    if abs(ra["a_bcc_A"] - float(L["a_Li3Ag_bcc"])) > 1e-6:             # 캐시 밖에서 매번 본다 (같은 배율 · 다른 a 를 놓치지 않게)
        raise SlabError(f"B8a: 늘인 구조의 바탕 bcc a {ra['a_bcc_A']:.6f} ≠ S0b a {float(L['a_Li3Ag_bcc']):.6f} — 배율 · 격자가 안 맞는다")
    return per, ra


def b8a_pick(L, NP=None):
    """덧붙임 2 ③ — §3 맞춤 (같은 도구 · 같은 변형 한계 · 같은 고르기) 을 Li₃Ag 바탕 (110) 면 격자 ↔ Li(110) 에 · 판 = 바탕 (110) 면 4 장 · Li 5 층 · d₀ 2.43."""
    from collections import Counter
    per, _ra = b8a_period(L)
    pc = Counter(s for _z, at in B.stack_planes(per, B8A_PLANES) for s, _f in at)     # 상대 원시칸 조성 × 4 면
    tA = (B8A_PLANES - 1) * per["a_bcc"] / math.sqrt(2)
    P, Lf = per["B2"], li2d(L["a_Li"], "110")
    return _pick(P, Lf, dict(pc), tA, "110", B8A_LI_LAYERS, B8A_D0, NP or B8A_NP, L["a_Li"], "B8a"), P, Lf


def b8a_bccx_shift(F, a_li, a3):
    """정합 B8a 의 'bcc 이어짐' 위치 (덧붙임 2 ③ 덧점) — F 가 Li(110) 격자를 바탕 bcc(110) 격자 그대로 (단모듈 정수 사상) 옮기고, F 로 옮긴 Li 쌓임 이동이
    바탕 bcc(110) 쌓임 이동과 바탕 격자 벡터만큼만 다를 때만 그 이동 (s_xy) 을 돌려준다 — 아니면 SlabError (bcc 이어짐이 정의되지 않는다 · 덧점을 만들지 않는다)."""
    F = np.asarray(F, float)
    P3, Lf = li2d(a3, "110"), li2d(a_li, "110")
    Z = np.linalg.solve(P3, F @ Lf)
    if np.abs(Z - np.rint(Z)).max() > 1e-6 or round(abs(np.linalg.det(Z))) != 1:
        raise SlabError("B8a 정합 쌍: §3 맞춤의 F 가 Li(110) 격자를 바탕 bcc(110) 격자로 옮기지 않는다 — bcc 이어짐이 없다 (사용자 결정)")
    pl, pp = li_period(a_li, "110"), li_period(a3, "110")
    t_li = F @ (pl["B2"] @ pl["t"])
    q = np.linalg.solve(P3, pp["B2"] @ pp["t"] - t_li)
    if np.abs(q - np.rint(q)).max() > 1e-6:
        raise SlabError("B8a 정합 쌍: F 로 옮긴 Li 쌓임 이동이 바탕 bcc(110) 쌓임과 다르다 — 덧점을 만들지 않는다")
    return t_li


def match_table(L, table="a5"):
    """--match 표 (기하만) — 쌍마다 셀 · 변형 · Λ · 지수 (table = 'a5' 덧붙임 5 판 · 'prereg' 사전등록 §3 판).
    덧붙임 5 판은 B4 · B6 · E2 줄에 사전등록 짝 (prereg_pair) 을 적고, B5ctl 은 계산하지 않고 라벨 줄만 둔다 ('맞춤 없음 (S0 격자 · 덧붙임 5 ②) — 계획 밖')."""
    T = _pick_table(table)
    rows = {}
    for pair in T:
        try:
            r, P, Lf = pick_match(pair, L, table)
        except SlabError as e:
            rows[pair] = {"match": None, "why": str(e)}
        else:
            lam, la = B.registry_lattice(P, Lf, r)
            rows[pair] = {"Li_facet": T[pair][2], "cell_A": r["V_A"], "area_A2": r["area_A2"], "partner_index": r["nP"], "HNF_partner": r["HNF_P"],
                          "Li_per_layer": r["nLi_per_layer"], "HNF_Li": r["HNF_Li"], "eps_Li_principal_pct": r["eps_principal_pct"],
                          "area_strain_pct": r["area_strain_pct"], "Lambda_A": lam.round(4).tolist(), "Lambda_area_A2": round(la, 4)}
        if table == "a5" and pair in A5_PREREG_PAIR:
            rows[pair]["prereg_pair"] = A5_PREREG_PAIR[pair]
    if table == "a5":
        rows["B5ctl"] = {"match": None, "label": f"{B5CTL_LABEL} — 계획 밖", "prereg_pair": A5_PREREG_PAIR["B5ctl"]}
    return rows


# 사전등록 §3 표 (잠정 격자) — selftest 가 위 맞춤으로 다시 낸다 (셀 · 지수 · 변형 · Λ 넓이)
PREREG_TABLE = {
    "B1": {"cell_A": [[10.0551, 0.0], [0.0, 10.0551]], "HNF_Li": [[3, 0], [0, 3]], "eps": [-2.283, -2.283], "area_pct": -4.514},
    "B2": {"cell_A": [[12.0703, -6.9688], [8.0469, 6.9688]], "HNF_P": [[5, 0], [1, 2]], "HNF_Li": [[4, 0], [1, 3]], "eps": [-2.249, 1.586], "lam_area": 2.3365},
    "B3": {"cell_A": [[8.5, -7.3612], [8.5, 7.3612]], "HNF_P": [[4, 0], [1, 2]], "HNF_Li": [[5, 0], [1, 3]], "eps": [-0.875, 1.169], "lam_area": 1.0428},
    "B4": {"cell_A": [[14.425, 0.0], [3.6062, 10.8187]], "HNF_P": [[4, 0], [1, 3]], "HNF_Li": [[6, 0], [1, 3]], "eps": [1.376, 2.804], "lam_area": 0.7225},
    "B5": {"cell_A": [[7.3981, 8.5426], [-7.3981, 8.5426]], "HNF_P": [[6, 0], [1, 4]], "HNF_Li": [[5, 0], [1, 3]], "eps": [-0.378, 1.677], "lam_area": 1.0533},
    "B5ctl": {"cell_A": [[2.466, 4.2713], [-2.466, 4.2713]], "eps": [1.677, 1.677], "lam_area": 5.2666},
    "B6": {"cell_A": [[8.5426, -7.3981], [8.5426, 7.3981]], "eps": [-0.378, 1.677], "lam_area": 1.0533},
    "B7": {"cell_A": [[8.6347, 0.0], [2.8782, 9.9705]], "HNF_P": [[3, 0], [2, 4]], "HNF_Li": [[5, 0], [1, 2]], "eps": [0.697, 2.773], "lam_area": 1.4349},
    "E2": {"cell_A": [[0.0, 6.7], [-4.9321, 0.0]], "HNF_Li": [[2, 0], [1, 2]], "eps": [-2.332, 1.677], "lam_area": 4.1306},
}


PREREG_B4ALT = ("3_셀_맞춤 (계산함 · 잠정 격자)", "표 (D 모형 · 잠정)", "B4 대체 LiCl(110) | Li(110)")   # 사전등록 파일 안 자리 (덧붙임 5 ① 의 B4 = 이 행의 면)


def prereg_b4alt_row(repo=REPO):
    """사전등록 §3 '대체 LiCl(110) | Li(110)' 행 그대로 (파일 sha256 결속을 먼저 본다) — 덧붙임 5 ① B4 의 잠정 격자 대조 · --match 대조에 쓴다."""
    check_prereg(repo)
    d = json.load(open(os.path.join(repo, PREREG), encoding="utf-8"))
    for k in PREREG_B4ALT:
        d = d[k]
    return d


def prereg_table_for(table="prereg"):
    """compare_prereg_table 의 대조 행 — 'prereg' = 사전등록 §3 표 (9 쌍) · 'a5' = 같은 면 · 같은 짝이 남은 쌍 (B1 · B2 · B3 · B5 · B6 · B7) +
    B4 = 사전등록 §3 '대체 LiCl(110)' 행 (파일에서) · E2 Li(100) · B5ctl 은 견줄 행이 없다 (덧붙임 5 ② ④)."""
    if table == "prereg":
        return PREREG_TABLE
    _pick_table(table)
    row = prereg_b4alt_row()
    want = {k: v for k, v in PREREG_TABLE.items() if k not in ("B4", "B5ctl", "E2")}
    want["B4"] = {"cell_A": row["셀_Å"], "HNF_P": row["HNF_상대"], "HNF_Li": row["HNF_Li"], "eps": row["Li_변형_%"], "lam_area": row["Λ_넓이_Å²"],
                  "area_pct": row["면적_%"]}
    return want


def compare_prereg_table(rows, tol=2e-3, want_table=None):
    """맞춤 표 ↔ 사전등록 §3 표 — 다른 칸을 돌려준다 (S0 격자에서는 달라도 된다: §3 '둘 다 적고 새 셀을 쓴다') · want_table = prereg_table_for(…) (기본 사전등록 표)."""
    diff = {}
    for k, want in (PREREG_TABLE if want_table is None else want_table).items():
        got = rows.get(k) or {}
        if not got.get("cell_A"):
            diff[k] = "맞춤 없음"
            continue
        bad = []
        if np.abs(np.array(got["cell_A"]) - np.array(want["cell_A"])).max() > tol:
            bad.append("셀")
        if "HNF_P" in want and got["HNF_partner"] != want["HNF_P"]:
            bad.append("HNF_P")
        if "HNF_Li" in want and got["HNF_Li"] != want["HNF_Li"]:
            bad.append("HNF_Li")
        if np.abs(np.array(got["eps_Li_principal_pct"]) - np.array(want["eps"])).max() > 2e-3:
            bad.append("변형")
        if "lam_area" in want and abs(got["Lambda_area_A2"] - want["lam_area"]) > 2e-3:
            bad.append("Λ")
        if "area_pct" in want and abs(got["area_strain_pct"] - want["area_pct"]) > 2e-3:
            bad.append("면적")
        if bad:
            diff[k] = bad
    return diff


# ─────────────────────────────── S0: bulk 고정셀 EOS (kgy · QE GPU) ───────────────────────────────
S0_PP = ("li_pbe_v1.4.uspp.F.UPF", "P.pbe-n-rrkjus_psl.1.0.0.UPF", "s_pbe_v1.4.uspp.F.UPF", "cl_pbe_v1.4.uspp.F.UPF", "Ag_ONCV_PBE-1.0.oncvpsp.upf")
MP_FILES = {"Li2S": "db/structures/sei_li2s_mp-1153.vasp", "Li3P": "db/structures/sei_li3p_mp-736.vasp", "LiCl": "db/structures/sei_licl_mp-22905.vasp"}


def kgrid(cell, spacing=K_SPACING):
    """§8 k 규칙 — Γ 중심 · n_i = ceil(|b_i| / 0.20 Å⁻¹) (|b| 에 2π 포함 · 사전등록 B1 4×4 · B7 4×4 와 같은 값)."""
    rec = 2 * math.pi * np.linalg.inv(np.asarray(cell, float)).T
    return tuple(int(math.ceil(np.linalg.norm(b) / spacing - 1e-9)) for b in rec)


def _nn_fingerprint(at, n=12, rcut=6.0):
    """원자마다 (원소, 가까운 이웃 n 개의 (거리, 원소)) — 집합으로 견준다 (원시 셀 · 관습 셀 무관)."""
    from ase.neighborlist import neighbor_list
    i, j, d = neighbor_list("ijd", at, rcut)
    sy = at.get_chemical_symbols()
    fp = set()
    for k in range(len(at)):
        m = i == k
        fp.add((sy[k],) + tuple(sorted(zip(np.round(d[m], 3).tolist(), [sy[x] for x in j[m]]))[:n]))
    return fp


def li3p_ideal(a=None, c=None):
    """MP mp-736 (Li₃P · P6₃/mmc) 를 **이상 육방** 셀로 — MP 파일 반올림 (격자 1e-7 · 분수 1/3 = 0.333333) 을 맞춘다 (내부 z(4f) 는 그대로) ·
    a · c 를 주면 그 값으로 (S0 · 모형). 맞춤 (hexl) 과 같은 계량이어야 Li 쪽 사상이 같은 셀에 닿는다 (2026-12-01 실측: 1.2e-6 Å 어긋남)."""
    from ase.io import read
    mp = read(os.path.join(REPO, MP_FILES["Li3P"]))
    C0 = mp.cell.array
    a = a or float(np.linalg.norm(C0[0])); c = c or float(np.linalg.norm(C0[2]))
    fr = mp.get_scaled_positions(wrap=True)
    for k in range(3):
        for t_ in (1 / 3, 2 / 3):
            m = np.abs(fr[:, k] - t_) < 1e-5
            fr[m, k] = t_
    at = mp.copy()
    at.set_cell([[a, 0, 0], [-a / 2, a * math.sqrt(3) / 2, 0], [0, 0, c]], scale_atoms=False)
    at.set_scaled_positions(fr)
    return at


def s0_prototypes(L=None):
    """S0 상 (사전등록 §8): 입방 bcc Li · Li₂S · LiCl · Li₁₅Ag (16 자리) — 원형에서 · Li₃P 는 MP 파일 (육방 · 내부 좌표 그대로).
    Li₂S · LiCl 은 MP 파일과 같은 구조임을 거리 지문으로 확인한다 (원시 셀 · 데카르트 축을 맞추려고 원형을 쓴다 · 자유 좌표 없음)."""
    from ase.build import bulk
    from ase.io import read
    L = L or PROV
    out = {"Li_bcc": bulk("Li", "bcc", a=L["a_Li"])}
    mp_li2s, mp_licl = read(os.path.join(REPO, MP_FILES["Li2S"])), read(os.path.join(REPO, MP_FILES["LiCl"]))
    a_li2s_mp = float(np.linalg.norm(mp_li2s.cell.array[0])) * math.sqrt(2)
    a_licl_mp = float(mp_licl.cell.array[0, 0])
    for name, proto, mp in (("Li2S", bulk("SLi2", "fluorite", a=a_li2s_mp), mp_li2s), ("LiCl", bulk("LiCl", "rocksalt", a=a_licl_mp), mp_licl)):
        if _nn_fingerprint(proto) != _nn_fingerprint(mp):
            raise SlabError(f"S0 {name}: 원형이 MP 파일 ({MP_FILES[name]}) 과 거리 지문이 다르다 — 원형을 쓰지 않는다")
        out[name] = proto
    li15 = bulk("Li", "bcc", a=L["a_Li"], cubic=True).repeat((2, 2, 2))
    sy = li15.get_chemical_symbols(); sy[0] = "Ag"; li15.set_chemical_symbols(sy)
    out["Li15Ag"] = li15
    out["Li3P"] = li3p_ideal()
    return out, {"Li2S_a_MP_A": a_li2s_mp, "LiCl_a_MP_A": a_licl_mp}


S0_SETTINGS = "§8 S0 — 52/520 · PBE+D3(BJ) 2체 · mv 0.01 · nspin 1 · local-TF 0.3 · conv 1e-8 · relax (이온만 · 셀 고정) · tstress"


def _s0_phase(out, name, at, pseudo_dir):
    """상 하나의 S0 점 (scf.in) — s0_inputs · s0b_inputs 가 **같은 함수** (같은 qe_input 설정 · 같은 k 0.20 규칙 · 같은 점 · 덧붙임 2 ④ '같은 설정').
    입방 = 부피 ±6 % 7 점 · Li₃P = a · c ±2 % 5×5 · k = 상 가운데 셀에서 (그 상의 점은 같은 k)."""
    import build_aprime_s3 as B3
    A0 = at.cell.array.copy()
    k = kgrid(A0)
    pts = []
    if name == "Li3P":
        grid = [(x, y) for x in LI3P_PTS for y in LI3P_PTS]
    else:
        grid = [(x, None) for x in EOS_V_PTS]
    for x, y in grid:
        a = at.copy()
        if name == "Li3P":
            C = A0.copy(); C[:2] *= (1 + x); C[2] *= (1 + y)
            tag = f"a{int(round(x * 100)):+d}_c{int(round(y * 100)):+d}"
        else:
            C = A0 * (1 + x) ** (1.0 / 3.0)
            tag = f"v{int(round(x * 100)):+d}"
        a.set_cell(C, scale_atoms=True)
        d = os.path.join(out, f"{name}_{tag}")
        os.makedirs(d, exist_ok=True)
        txt = B3.qe_input(a, f"s0_{name}_{tag}", k, pseudo_dir, calc="relax", smearing=("mv", 0.01), tstress=True)
        p = os.path.join(d, "scf.in")
        open(p, "w", encoding="utf-8").write(txt)
        pts.append({"tag": tag, "dir": f"{name}_{tag}", "x": x, "y": y, "V_A3": float(abs(np.linalg.det(C))), "cell_A": C.tolist(), "scf_in_sha256": _sha(p)})
    return {"n_atoms": len(at), "formula": at.get_chemical_formula(), "k": list(k), "ref_cell_A": A0.tolist(),
            "kind": "a_c_grid" if name == "Li3P" else "volume_eos", "points": pts}


def s0_inputs(out, pseudo_dir, li3ag_dir=None, L=None):
    """S0 입력 — <out>/<상>_<점>/scf.in (run_force_check_scf.sh 가 그대로 받는 꼴) + s0_plan.json · 다섯 상 53 점.
    설정 = §8 (52/520 · PBE+D3(BJ) 2체 · mv 0.01 · nspin 1 · local-TF 0.3 · conv 1e-8 · 'relax' 고정셀 = 이온만 · tstress) ·
    k = 상 가운데 셀에서 0.20 규칙 (그 상의 점은 같은 k) · 입방 = 부피 ±6 % 7 점 · Li₃P = a · c ±2 % 5×5.
    ⛔ Li₃Ag 는 여기 넣지 않는다 (덧붙임 2 ④ — 따로 s0b · --s0b_inputs) · vc-relax 를 쓰지 않는다 (CLAUDE.md) · 격자 값은 여기서 정하지 않는다 (집계 --s0_collect)."""
    import build_aprime_s3 as B3
    if li3ag_dir:
        raise SlabError("Li₃Ag 는 S0 (53 점) 에 넣지 않는다 — 덧붙임 2 ④ '도는 S0 는 건드리지 않고 따로 (s0b)' → --s0b_inputs")
    protos, mp = s0_prototypes(L)
    os.makedirs(out, exist_ok=True)
    plan = {"schema": SCHEMA_S0, "prereg": PREREG, "prereg_sha256": PREREG_SHA256, "settings": S0_SETTINGS,
            "pseudo_dir": pseudo_dir, "pp_files": list(S0_PP), "pp_sha256": {f: B3.PP_SHA[f] for f in S0_PP}, "mp_reference": mp, "phases": {}}
    for name, at in protos.items():
        plan["phases"][name] = _s0_phase(out, name, at, pseudo_dir)
    _jdump(plan, os.path.join(out, "s0_plan.json"))
    return plan


def s0b_inputs(out, pseudo_dir, li3ag_dir):
    """S0b 입력 (덧붙임 2 ④) — Li₃Ag 원시 4 원자 · 고정셀 부피 ±6 % 7 점 · BM3 · k 0.20 규칙 · S0 와 **같은 함수 · 같은 설정** · 따로 <RUN>/s0b.
    구조는 덧붙임 2 가 정한 것만 (mp-865875 · 받은 원시 셀 sha256 · 입방 · 공간군 일치 · 규칙 (a) 통과) — 아니면 SlabError.
    ⛔ 도는 S0 폴더 (s0_plan.json 이 있는 곳) 에 쓰지 않는다 · 이미 있으면 덮지 않는다 · 폴더 이름은 's0b'."""
    import build_aprime_s3 as B3
    from ase.io import read
    check_prereg(); check_decisions()
    if os.path.basename(os.path.normpath(out)) != S0B_DIR:
        raise SlabError(f"S0b 폴더 이름은 '{S0B_DIR}' (덧붙임 2 ④ '따로 (s0b)') — {out}")
    if os.path.isfile(os.path.join(out, "s0_plan.json")) or os.path.isfile(os.path.join(out, "s0b_plan.json")):
        raise SlabError(f"{out} 에 S0 · S0b 계획이 이미 있다 — 덮지 않는다 (도는 S0 는 건드리지 않는다)")
    pv = load_li3ag(li3ag_dir)
    b8a_structure_check(pv)
    at = read(pv["prim_path"])
    ra = rule_a_bcc(at)
    if not ra["pass"]:
        raise SlabError(f"Li₃Ag 규칙 (a) 불통과 (늘림 {ra.get('bcc_stretch_pct')} % · 편차 {ra.get('max_dev_A')} Å) — 덧붙임 2 ① 밖 (사용자)")
    os.makedirs(out, exist_ok=True)
    plan = {"schema": SCHEMA_S0B, "prereg": PREREG, "prereg_sha256": PREREG_SHA256, "addendum": ADDENDUM2_KEY, "settings": S0_SETTINGS,
            "same_as_s0": "s0_inputs 와 같은 함수 _s0_phase (qe_input 설정 · k 0.20 규칙 · 부피 ±6 % 7 점 · BM3 집계) — 덧붙임 2 ④",
            "pseudo_dir": pseudo_dir, "pp_files": list(S0_PP), "pp_sha256": {f: B3.PP_SHA[f] for f in S0_PP},
            "li3ag": {"material_id": pv["material_id"], "spacegroup_mp": pv["spacegroup_mp"], "spacegroup_check": pv["spacegroup_check"],
                      "cubic": pv["cubic"], "prim_file": os.path.basename(pv["prim_path"]), "prim_sha256": pv["prim_sha256"]},
            "rule_a": {k: ra.get(k) for k in ("pass", "max_dev_A", "bcc_stretch_pct", "fcc_stretch_pct", "HNF", "a_bcc_A", "tol_A", "stretch_max_pct")},
            "phases": {"Li3Ag": _s0_phase(out, "Li3Ag", at, pseudo_dir)}}
    _jdump(plan, os.path.join(out, "s0b_plan.json"))
    return plan


_RE_E = r"^!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry"


def parse_s0_out(path):
    """S0 점 하나 — 완료 (JOB DONE · SCF 수렴 · 힘 · bfgs converged · 응력) 와 마지막 '!' 에너지 (eV · 원자료)."""
    import re
    if not os.path.isfile(path):
        return {"ok": False, "why": "출력 없음"}
    t = open(path, encoding="utf-8", errors="replace").read()
    need = {"JOB DONE": "JOB DONE", "convergence has been achieved": "SCF 수렴", "Forces acting on atoms": "힘", "bfgs converged in": "bfgs 수렴",
            "total   stress": "응력"}
    miss = [v for k, v in need.items() if k not in t]
    if "bfgs failed" in t:
        miss.append("bfgs failed")
    es = re.findall(_RE_E, t, flags=re.M)
    if not es:
        miss.append("에너지 줄")
    if miss:
        return {"ok": False, "why": "없음/실패: " + " · ".join(miss)}
    return {"ok": True, "E_eV": float(es[-1]) * 13.605693122994}


def s0_collect(run_dir, kind="s0"):
    """S0 집계 → s0_lattice.json 내용 (kind 's0b' = S0b → s0b_lattice.json · 같은 게이트 · 같은 맞춤). 게이트 = 점 전부 완료 · 극소가 훑은 범위
    **안** (끝점 아님) · (Li₃P) 2 차 맞춤 헤시안 양정치. 입방 = ase EquationOfState BM3 (b2o3_eos_fit 방식) → V₀ → a · Li₃P = E(a, c) 2 차 다항 최소 → a₀ · c₀ ·
    Li₃Ag = V₀ → 배율 · 바탕 bcc a = (2 V₀ / 원자 수)^(1/3) (규칙 (a): 원자 하나 = bcc 자리 하나).
    덧붙임 4 (kind 's0r' · 's0br' → s0r_lattice.json · s0br_lattice.json): **같은 게이트 · 같은 맞춤을 새 점만으로** (④ — 계획의 first_points 는 기록이고 맞춤에
    안 섞는다) · 다시 잰 상이 다시 FAIL 이면 라벨 'S0 FAIL' (⑤) · 고른 상 가운데 점이 없는 상 (② 한계 · 규칙 밖) 은 그 라벨을 게이트로 적는다 (PASS 아님) ·
    입방은 첫 판 가운데 (원형) 기준 배율 scale_vs_first_ref 도 적는다 (합칠 때 그 값이 scale_vs_ref 가 된다 — B8a 는 받은 원시 셀 × 배율).
    ⛔ 화면에는 게이트만 (격자 · E₀ · B₀ 는 파일에만)."""
    from ase.eos import EquationOfState
    pname, pschema, oschema = RC_FILES[kind]
    plan = json.load(open(os.path.join(run_dir, pname), encoding="utf-8"))
    if plan.get("schema") != pschema:
        raise SlabError(f"{pname} schema 불일치")
    res = {"schema": oschema, f"{kind}_plan_sha256": _sha(os.path.join(run_dir, pname)), "prereg_sha256": plan["prereg_sha256"], "phases": {}}
    if kind in ("s0b", "s0br"):
        res["li3ag"] = plan["li3ag"]
    rc = kind in RC_KIND.values()
    if rc:
        if plan.get("addendum4_sha256") != ADDENDUM4_SHA256:
            raise SlabError(f"{pname} 의 덧붙임 4 지문 {str(plan.get('addendum4_sha256'))[:16]} ≠ 결속 {ADDENDUM4_SHA256[:16]} — 다른 판의 다시 재기를 모으지 않는다")
        sel = plan.get("selection") or {}
        want = {n for n, s_ in sel.items() if s_.get("selected") and not s_.get("label")}
        if set(plan["phases"]) != want:
            raise SlabError(f"{pname}: 점이 있는 상 {sorted(plan['phases'])} ≠ 고른 상 (라벨 없음) {sorted(want)} — 계획이 고르기와 다르다")
        res.update({"addendum4": ADDENDUM4_FILE, "addendum4_sha256": ADDENDUM4_SHA256, "recenter_of": plan["recenter_of"], "selection": sel})
    for name, ph in plan["phases"].items():
        rows, bad = [], []
        for pt in ph["points"]:
            if _sha(os.path.join(run_dir, pt["dir"], "scf.in")) != pt["scf_in_sha256"]:
                bad.append(f"{pt['dir']}: scf.in 이 계획과 다르다")
                continue
            r = parse_s0_out(os.path.join(run_dir, pt["dir"], "scf.out"))
            if not r["ok"]:
                bad.append(f"{pt['dir']}: {r['why']}")
                continue
            rows.append((pt, r["E_eV"]))
        rec = {"n_points": len(ph["points"]), "n_ok": len(rows), "problems": bad}
        if bad:
            rec["gate"] = "INCOMPLETE"
            res["phases"][name] = rec
            continue
        if ph["kind"] == "volume_eos":
            import warnings
            V = np.array([p["V_A3"] for p, _ in rows]); E = np.array([e for _, e in rows])
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")                    # 맞춤 실패는 아래 게이트가 FAIL 로 적는다 (경고 줄은 찍지 않는다)
                try:
                    v0, e0, Bm = EquationOfState(V, E, eos="birchmurnaghan").fit()
                except Exception:  # noqa: BLE001
                    v0, e0, Bm = float("nan"), float("nan"), float("nan")
                v0 = float(v0) if np.isfinite(v0) and v0 > 0 else float("nan")
            inside = bool(np.isfinite(v0) and V.min() < v0 < V.max())
            s = (v0 / abs(np.linalg.det(np.array(ph["ref_cell_A"])))) ** (1.0 / 3.0) if np.isfinite(v0) else float("nan")
            rec.update({"V0_A3": float(v0), "E0_eV_raw": float(e0), "B0_GPa_raw": float(Bm * 160.21766208), "scale_vs_ref": float(s),
                        "gate": "PASS" if inside else "FAIL", "gate_rule": "BM3 V₀ 가 7 점 부피 범위 안 (끝점 아님)"})
            if "first_ref_cell_A" in ph:
                rec["scale_vs_first_ref"] = float((v0 / abs(np.linalg.det(np.array(ph["first_ref_cell_A"])))) ** (1.0 / 3.0)) if np.isfinite(v0) else float("nan")
            if name == "Li_bcc":
                rec["a_A"] = float((2 * v0) ** (1 / 3))
            elif name in ("Li2S", "LiCl"):
                rec["a_A"] = float((4 * v0) ** (1 / 3))
            elif name == "Li15Ag":
                rec["a_bcc_A"] = float((v0 / 8) ** (1 / 3))
            elif name == "Li3Ag":
                rec["cell_A"] = (np.array(ph["ref_cell_A"]) * s).tolist()
                rec["a_bcc_A"] = float((2.0 * v0 / ph["n_atoms"]) ** (1 / 3))
            else:
                rec["cell_A"] = (np.array(ph["ref_cell_A"]) * s).tolist()
        else:
            A0 = np.array(ph["ref_cell_A"]); a0, c0 = float(np.linalg.norm(A0[0])), float(np.linalg.norm(A0[2]))
            X = np.array([[p["x"], p["y"]] for p, _ in rows]); E = np.array([e for _, e in rows])
            a, c = a0 * (1 + X[:, 0]), c0 * (1 + X[:, 1])
            M = np.column_stack([np.ones_like(a), a, c, a * a, c * c, a * c])
            p = np.linalg.lstsq(M, E, rcond=None)[0]
            H = np.array([[2 * p[3], p[5]], [p[5], 2 * p[4]]])
            ok_h = bool(np.all(np.linalg.eigvalsh(H) > 0))
            amin, cmin = np.linalg.solve(H, -np.array([p[1], p[2]])) if ok_h else (np.nan, np.nan)
            inside = ok_h and a.min() < amin < a.max() and c.min() < cmin < c.max()
            rec.update({"a_A": float(amin), "c_A": float(cmin), "hessian_pos_def": ok_h, "gate": "PASS" if inside else "FAIL",
                        "gate_rule": "2 차 맞춤 헤시안 양정치 · 극소 (a, c) 가 5×5 격자 안"})
        if rc and rec["gate"] == "FAIL":
            rec["label"] = RC_LABEL_FAIL                      # ⑤ — 한 번만 · 그 격자가 필요한 쌍은 만들지 않는다 (사용자에게)
        res["phases"][name] = rec
    if rc:
        for name, s_ in sel.items():
            if s_.get("selected") and s_.get("label"):
                res["phases"][name] = {"n_points": 0, "n_ok": 0, "problems": [], "gate": s_["label"], "label": s_["label"]}
    return res


# ─────────────────────────────── 덧붙임 4 — S0 창을 옮겨 한 번 더 (kgy · 결과 전 · W 0 건 · 한 번만) ───────────────────────────────
def _rc_r(v):
    return round(float(v), RC_ROUND)


def _rc_eq(a, b):
    """기록 대조 한 칸 — 수 (bool 아님) 는 상대 1e-9 · 둘 다 NaN 이면 같다 · 그 밖은 == ."""
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)          # noqa: E731
    if num(a) and num(b):
        fa, fb = float(a), float(b)
        return (math.isnan(fa) and math.isnan(fb)) or (math.isfinite(fa) and math.isfinite(fb) and math.isclose(fa, fb, rel_tol=1e-9, abs_tol=0.0))
    return a == b


def _rc_select(kindph, gate, d_lo=None, d_hi=None, x=None, y=None):
    """덧붙임 4 ① — 다시 잴 상인가 → (고름, 이유). (a) 게이트 FAIL → 고른다 · (b) PASS 인데 극소가 창 끝에서 한 칸 안 → 고른다:
    입방 d_lo = (V₀ − V_min)/V_ref < 0.02 또는 d_hi = (V_max − V₀)/V_ref < 0.02 · Li₃P x = a/a₀ − 1 · y = c/c₀ − 1 의 어느 쪽이든 |값| > 0.01 · 그 밖 PASS → 그대로.
    INCOMPLETE → SlabError (다시 가운데로 잡지 않는다 · 그 점을 다시 돌리는 일) · 모르는 게이트 → SlabError. 비교는 RC_ROUND 자리 (정확히 경계 = 끝 아님)."""
    if gate == "INCOMPLETE":
        raise SlabError("첫 판에 INCOMPLETE 상이 있다 — 다시 가운데로 잡지 않는다 (덧붙임 4 ① · 그 점을 다시 돌리는 일 · 블록 규칙) · 아무것도 안 만든다")
    if gate == "FAIL":
        return True, "①-(a) 게이트 FAIL"
    if gate != "PASS":
        raise SlabError(f"첫 판 게이트 {gate!r} — 고르기는 PASS · FAIL 만 받는다")
    if kindph == "a_c_grid":
        if _rc_r(abs(x)) > RC_EDGE_LI3P or _rc_r(abs(y)) > RC_EDGE_LI3P:
            return True, "①-(b) PASS 지만 극소가 끝 칸 (±0.02) 에서 한 칸 (0.01) 안"
        return False, "PASS · 극소가 끝 칸에서 한 칸보다 안쪽 — 첫 판 값 그대로"
    if _rc_r(d_lo) < RC_EDGE_V or _rc_r(d_hi) < RC_EDGE_V:
        return True, "①-(b) PASS 지만 극소가 창 끝에서 한 칸 (2 %) 안"
    return False, "PASS · 극소가 창 끝에서 한 칸보다 안쪽 — 첫 판 값 그대로"


def _rc_first(ph, rec):
    """첫 판 상 하나의 고르기 · 가운데 입력 (기하만 · 에너지 없음) — 계획 (가운데 셀 · 점 부피 · a₀ c₀) + 격자 기록 (게이트 · V₀ · a · c)."""
    A0 = np.array(ph["ref_cell_A"], float)
    if ph["kind"] == "volume_eos":
        Vs = [float(p["V_A3"]) for p in ph["points"]]
        return {"gate": rec.get("gate"), "kind": "volume_eos", "V_ref_A3": float(abs(np.linalg.det(A0))), "V_min_A3": min(Vs), "V_max_A3": max(Vs),
                "V0_A3": rec.get("V0_A3")}
    return {"gate": rec.get("gate"), "kind": "a_c_grid", "a0_A": float(np.linalg.norm(A0[0])), "c0_A": float(np.linalg.norm(A0[2])),
            "a_A": rec.get("a_A"), "c_A": rec.get("c_A"), "hessian_pos_def": rec.get("hessian_pos_def")}


def _rc_decide(f):
    """① 를 계획의 창으로 (_rc_first) — s0_recenter 가 고르는 값 (그 뒤 _rc_decide_lat 과 같은지 본다)."""
    if f["gate"] != "PASS":
        return _rc_select(f["kind"], f["gate"])
    if f["kind"] == "volume_eos":
        v0, Vr = float(f["V0_A3"]), f["V_ref_A3"]
        return _rc_select("volume_eos", "PASS", d_lo=(v0 - f["V_min_A3"]) / Vr, d_hi=(f["V_max_A3"] - v0) / Vr)
    return _rc_select("a_c_grid", "PASS", x=float(f["a_A"]) / f["a0_A"] - 1.0, y=float(f["c_A"]) / f["c0_A"] - 1.0)


_LI3P_A0C0 = []


def _rc_decide_lat(name, rec):
    """① 를 격자 기록 하나 + 도구 상수로 (계획 없이) — 입방 V₀/V_ref = scale_vs_ref³ · 창 = 1 + EOS_V_PTS 양 끝 · Li₃P a₀ · c₀ = li3p_ideal() 셀 (첫 판 원형).
    합치기 (s0_merge) · 합친 파일 읽기 (_check_merged) · 합치지 않은 첫 판 파일 읽기 (load_lattice · load_s0b_lattice) 가 같은 함수 — 고르기가 첫 판 격자 값의 함수인가."""
    gate = rec.get("gate")
    if gate != "PASS":
        return _rc_select(None, gate)
    if name == "Li3P":
        if not _LI3P_A0C0:
            C = li3p_ideal().cell.array
            _LI3P_A0C0.extend([float(np.linalg.norm(C[0])), float(np.linalg.norm(C[2]))])
        return _rc_select("a_c_grid", "PASS", x=float(rec["a_A"]) / _LI3P_A0C0[0] - 1.0, y=float(rec["c_A"]) / _LI3P_A0C0[1] - 1.0)
    v = float(rec["scale_vs_ref"]) ** 3
    return _rc_select("volume_eos", "PASS", d_lo=v - (1.0 + min(EOS_V_PTS)), d_hi=(1.0 + max(EOS_V_PTS)) - v)


def _raw_recenter_needed(d):
    """합치지 않은 첫 판 격자 (s0 · s0b) 에서 PASS 인데 ① (b) 에 걸리는 상 — 있으면 그 파일은 U 단계 격자가 아니다 (⑥ · 읽는 두 곳이 거부)."""
    return [n for n, rec in (d.get("phases") or {}).items() if rec.get("gate") == "PASS" and _rc_decide_lat(n, rec)[0]]


def _rc_fit_ok(f):
    if f["kind"] == "volume_eos":
        v0 = f.get("V0_A3")
        return isinstance(v0, (int, float)) and np.isfinite(v0) and v0 > 0
    return bool(f.get("hessian_pos_def")) and all(isinstance(v, (int, float)) and np.isfinite(v) for v in (f.get("a_A"), f.get("c_A")))


def _rc_center(f, lowest=None):
    """덧붙임 4 ② — 새 가운데 (첫 판 가운데 셀 기준 상대값) · 이동 한계 → dict (label = None · 'S0 창 이동 한계' · 'S0 다시 잡기 규칙 밖').
    입방: 맞춤 V₀ 유한 · 양수 → V_c/V_ref = V₀/V_ref · 아니면 가장 낮은 점 (lowest = (x, None)) 이 창 끝 (±0.06) 이면 그 끝 쪽으로 한 칸 (2 %) 더 · 창 안이면 규칙 밖.
    Li₃P: 헤시안 양정치 · 극소 유한 → 맞춤 극소 · 아니면 가장 낮은 격자점 (lowest = (x, y)) 에서 끝 (±0.02) 에 있는 성분만 한 칸 (1 %) 더 · 끝 성분이 없으면 규칙 밖.
    한계 (입방 |V_c/V_ref − 1| ≤ 0.18 · Li₃P |Δa/a₀| ≤ 0.06 · |Δc/c₀| ≤ 0.06) 를 넘으면 라벨 — 값을 자르지 않는다 (점을 안 만든다 · 사용자에게)."""
    if f["kind"] == "volume_eos":
        if _rc_fit_ok(f):
            r, br = float(f["V0_A3"]) / f["V_ref_A3"], "② 첫 판 BM3 V₀"
        else:
            x = lowest[0] if lowest else None
            if x is None or _rc_r(abs(x)) != _rc_r(max(EOS_V_PTS)):
                return {"branch": "② 맞춤 실패 · 가장 낮은 점이 창 끝이 아니다 (방향 없음)", "lowest_x": x, "label": RC_LABEL_RULE}
            r, br = 1.0 + x + math.copysign(RC_STEP_V, x), "② 맞춤 실패 → 가장 낮은 점에서 끝 쪽으로 한 칸 (2 %) 더"
        dev = abs(r - 1.0)
        ok = _rc_r(dev) <= RC_LIM_V
        return {"branch": br, "Vc_over_Vref": r, "limit": {"value": dev, "max": RC_LIM_V, "ok": ok}, "label": None if ok else RC_LABEL_LIMIT}
    if _rc_fit_ok(f):
        ra, rc_, br = float(f["a_A"]) / f["a0_A"], float(f["c_A"]) / f["c0_A"], "② 첫 판 2 차 맞춤 극소"
    else:
        mv = [math.copysign(RC_STEP_LI3P, q) if _rc_r(abs(q)) == _rc_r(max(LI3P_PTS)) else 0.0 for q in (lowest or ())]
        if not any(mv):
            return {"branch": "② 헤시안 양정치 아님 · 가장 낮은 격자점이 끝에 없다 (방향 없음)", "lowest_xy": list(lowest or ()), "label": RC_LABEL_RULE}
        ra, rc_, br = 1.0 + lowest[0] + mv[0], 1.0 + lowest[1] + mv[1], "② 헤시안 양정치 아님 → 가장 낮은 격자점에서 끝 성분만 한 칸 (1 %) 더"
    dev = [abs(ra - 1.0), abs(rc_ - 1.0)]
    ok = _rc_r(dev[0]) <= RC_LIM_LI3P and _rc_r(dev[1]) <= RC_LIM_LI3P
    return {"branch": br, "a_over_a0": ra, "c_over_c0": rc_, "limit": {"value": dev, "max": RC_LIM_LI3P, "ok": ok}, "label": None if ok else RC_LABEL_LIMIT}


def _rc_lowest(first_dir, ph):
    """맞춤이 실패한 상만 — 첫 판 출력에서 가장 낮은 점의 (x, y) (같은 완료 판정 parse_s0_out · 에너지는 돌려주지도 적지도 않는다)."""
    best = None
    for pt in ph["points"]:
        r = parse_s0_out(os.path.join(first_dir, pt["dir"], "scf.out"))
        if not r["ok"]:
            raise SlabError(f"{pt['dir']}: {r['why']} — 첫 판 출력이 격자 파일과 다르다")
        if best is None or r["E_eV"] < best[0]:
            best = (r["E_eV"], pt["x"], pt["y"])
    return best[1], best[2]


_RC_SAME = ("gate", "n_points", "n_ok", "V0_A3", "scale_vs_ref", "a_A", "c_A", "a_bcc_A", "hessian_pos_def")


def _rc_same_lattice(lat, again):
    """첫 판 격자 파일 ↔ 지금 첫 판 출력으로 다시 낸 집계 (같은 s0_collect) — 다른 칸 목록 (상 · 게이트 · 점 수 · 기하 칸 · 수는 상대 1e-9)."""
    P, Q = lat.get("phases") or {}, again.get("phases") or {}
    if set(P) != set(Q):
        return [f"상 {sorted(P)} ≠ {sorted(Q)}"]
    return [f"{n}.{k}" for n in P for k in _RC_SAME if not _rc_eq(P[n].get(k), Q[n].get(k))]


def s0_recenter(first_dir, out, pseudo_dir, lattice_path, li3ag_dir=None, dry_run=False):
    """덧붙임 4 ① ② ③ — 첫 판 (s0 · s0b) 격자에서 다시 잴 상을 규칙으로 고르고 (손으로 고르지 않는다) 새 가운데 셀 둘레에 첫 판과 **같은 함수 (_s0_phase) ·
    같은 꼴 · 같은 설정** 으로 새 점을 만든다 → <out>/<상>_<점>/scf.in + s0r_plan.json (S0b 면 s0br_plan.json). 종류는 first_dir 의 첫 판 계획이 정한다
    (s0_plan.json → out 폴더 이름 's0r' · s0b_plan.json → 's0br').
    결속: 사전등록 · 결정 · 덧붙임 4 (파일 · 결정 · 원장) · 첫 판 계획 sha256 · 첫 판 격자 파일 sha256 (그 파일의 {kind}_plan_sha256 = 첫 판 계획 sha256 이고
    지금 첫 판 출력으로 다시 낸 집계와 같은 값) · 첫 판 점 = 원형을 같은 함수로 다시 만든 scf.in (바이트) — 원형 (s0_prototypes · 받은 Li₃Ag 원시 셀) 을 늘려 쓰기 전에 본다.
    고르기 = 계획의 창 (점 부피 · a₀ c₀) 으로 내고 도구 상수 창 (_rc_decide_lat) 과 같아야 한다 · 새 가운데 = 입방 (V₀/V_ref)^(1/3) 등방 축척 (원자 분수 좌표 그대로) ·
    Li₃P = li3p_ideal(a, c) · 한계를 넘거나 ② 가 방향을 안 정하면 그 상은 라벨만 (점 없음).
    거부 (SlabError · 아무것도 안 쓴다): 결속 · 다시 잰 판을 다시 (한 번만) · 첫 판 계획이 없거나 둘 · 폴더 이름 · out 에 계획이 이미 있다 · PP 폴더 · 설정이 첫 판과 다르다 ·
    격자 파일이 안 묶였거나 출력과 다르다 · INCOMPLETE 상 · 다시 잴 상 없음. dry_run = 고르기 · 가운데만 돌려준다 (쓰지 않는다)."""
    import tempfile
    import build_aprime_s3 as B3
    from ase.io import read
    check_prereg(); check_decisions(); check_addendum4()
    for nm in (RC_FILES["s0r"][0], RC_FILES["s0br"][0]):
        if os.path.isfile(os.path.join(first_dir, nm)):
            raise SlabError(f"{first_dir} 는 다시 잰 판 ({nm}) 이다 — 덧붙임 4 ⑤ 한 번만 (다시 잰 판을 다시 재지 않는다 · 사용자에게)")
    have = [k for k in ("s0", "s0b") if os.path.isfile(os.path.join(first_dir, RC_FILES[k][0]))]
    if len(have) != 1:
        raise SlabError(f"{first_dir}: 첫 판 계획 (s0_plan.json · s0b_plan.json) 이 하나여야 한다 ({have or '없음'})")
    kind = have[0]; rkind = RC_KIND[kind]
    pf = os.path.join(first_dir, RC_FILES[kind][0])
    fp = json.load(open(pf, encoding="utf-8"))
    if fp.get("schema") != RC_FILES[kind][1] or "recenter_of" in fp:
        raise SlabError(f"{pf}: 첫 판 계획이 아니다 (schema {fp.get('schema')!r}) — 덧붙임 4 ⑤ 한 번만 (이름만 바꾼 다시 잰 판도 다시 재지 않는다)")
    if os.path.basename(os.path.normpath(out)) != rkind:
        raise SlabError(f"다시 잰 판 폴더 이름은 '{rkind}' (덧붙임 4 ⑦) — {out}")
    if any(os.path.isfile(os.path.join(out, v[0])) for v in RC_FILES.values()):
        raise SlabError(f"{out} 에 계획이 이미 있다 — 덮지 않는다 (한 번만)")
    if fp.get("settings") != S0_SETTINGS or fp.get("pp_files") != list(S0_PP) or fp.get("pp_sha256") != {f: B3.PP_SHA[f] for f in S0_PP}:
        raise SlabError("첫 판 계획의 설정 · PP 가 지금 §8 S0 설정과 다르다 — 같은 설정으로만 다시 잰다 (덧붙임 4 ③)")
    if pseudo_dir != fp.get("pseudo_dir"):
        raise SlabError(f"PP 폴더 {pseudo_dir!r} ≠ 첫 판 {fp.get('pseudo_dir')!r} — 같은 설정으로만 다시 잰다 (덧붙임 4 ③)")
    first_why = prereg_version_ok(fp.get("prereg_sha256"), kind)
    lat = json.load(open(lattice_path, encoding="utf-8"))
    if lat.get("schema") != RC_FILES[kind][2] or "merged" in lat:
        raise SlabError(f"{lattice_path}: {kind} 첫 판 격자 파일이 아니다 (schema {lat.get('schema')!r} · 합친 파일도 아니어야 한다)")
    psha, lsha = _sha(pf), _sha(lattice_path)
    if lat.get(f"{kind}_plan_sha256") != psha or lat.get("prereg_sha256") != fp.get("prereg_sha256"):
        raise SlabError(f"{lattice_path} 가 {pf} 에 묶이지 않았다 (계획 sha256 · 사전등록 지문) — 다른 첫 판의 격자로 고르지 않는다")
    diff = _rc_same_lattice(lat, s0_collect(first_dir, kind))
    if diff:
        raise SlabError(f"첫 판 격자 파일이 지금 첫 판 출력으로 다시 낸 집계와 다르다 {diff[:6]} — 손댄 파일 · 바뀐 출력 (다시 집계하고 본다)")
    if kind == "s0":
        protos, _mp = s0_prototypes(PROV)
    else:
        if not li3ag_dir:
            raise SlabError("S0b 다시 재기에는 --li3ag_dir (받은 Li₃Ag · 덧붙임 2 구조) 가 필요하다")
        pv = load_li3ag(li3ag_dir)
        b8a_structure_check(pv)
        if pv["prim_sha256"] != (fp.get("li3ag") or {}).get("prim_sha256"):
            raise SlabError("받은 Li₃Ag 원시 셀이 첫 판 S0b 계획의 구조 (prim sha256) 와 다르다")
        at = read(pv["prim_path"])
        if not rule_a_bcc(at)["pass"]:
            raise SlabError("Li₃Ag 규칙 (a) 불통과 — 덧붙임 2 ① 밖 (사용자)")
        protos = {"Li3Ag": at}
    if set(protos) != set(fp["phases"]):
        raise SlabError(f"원형 상 {sorted(protos)} ≠ 첫 판 상 {sorted(fp['phases'])}")
    with tempfile.TemporaryDirectory() as T:
        for name, ph in fp["phases"].items():
            if not np.allclose(protos[name].cell.array, np.array(ph["ref_cell_A"], float), rtol=0.0, atol=1e-9):
                raise SlabError(f"{name}: 원형 셀이 첫 판 가운데 셀과 다르다 (1e-9 Å) — 이 원형을 늘려 쓰지 않는다")
            q = _s0_phase(T, name, protos[name], fp["pseudo_dir"])
            if [p["scf_in_sha256"] for p in q["points"]] != [p["scf_in_sha256"] for p in ph["points"]] or q["k"] != ph["k"]:
                raise SlabError(f"{name}: 원형을 같은 함수로 다시 만든 첫 판 점이 첫 판 scf.in 과 바이트가 다르다 — 같은 원형 · 같은 함수가 아니다")
    sel = {}
    for name, ph in fp["phases"].items():
        f = _rc_first(ph, lat["phases"][name])
        pick, why = _rc_decide(f)
        if pick != _rc_decide_lat(name, lat["phases"][name])[0]:
            raise SlabError(f"{name}: 계획의 창으로 고른 것과 도구 상수 창으로 고른 것이 다르다 — 첫 판 창이 §8 꼴이 아니다")
        s = {"selected": pick, "rule": why, "first": f, "center": None, "label": None}
        if pick:
            c = _rc_center(f, None if _rc_fit_ok(f) else _rc_lowest(first_dir, ph))
            s.update({"center": c, "label": c.get("label")})
        sel[name] = s
    if not any(s["selected"] for s in sel.values()):
        raise SlabError(f"다시 잴 상 없음 — 첫 판 {sorted(sel)} 이 모두 PASS 이고 창 끝 한 칸 안이 아니다 · 첫 판 격자를 그대로 쓴다 (덧붙임 4 ①)")
    n_new = sum(len(fp["phases"][n]["points"]) for n, s in sel.items() if s["selected"] and not s["label"])     # 같은 꼴 (7 · 25) — 미리 보기도 이 수를 찍는다
    plan = {"schema": RC_FILES[rkind][1], "prereg": PREREG, "prereg_sha256": PREREG_SHA256, "addendum4": ADDENDUM4_FILE, "addendum4_sha256": ADDENDUM4_SHA256,
            "decision": ADDENDUM4_DECISION, "settings": S0_SETTINGS, "n_new_points": n_new,
            "same_as_s0": "첫 판과 같은 함수 _s0_phase · 같은 꼴 (입방 ±6 % 7 점 · Li₃P ±2 % 5×5) · 같은 설정 · k 0.20 규칙을 새 가운데 셀에 (덧붙임 4 ③)",
            "pseudo_dir": pseudo_dir, "pp_files": list(S0_PP), "pp_sha256": {f: B3.PP_SHA[f] for f in S0_PP},
            "recenter_of": {"kind": kind, "first_dir": os.path.abspath(first_dir), "first_plan_sha256": psha, "first_lattice_file": os.path.abspath(lattice_path),
                            "first_lattice_sha256": lsha, "first_prereg_sha256": fp.get("prereg_sha256"), "first_prereg_accept": first_why},
            "selection": sel, "phases": {},
            "⛔": "결과 전 — 기하만 (W · 에너지 없음) · 첫 판 점 (first_points) 은 기록이고 맞춤에 안 섞는다 (④) · 한 번만 (⑤)"}
    if kind == "s0b":
        plan.update({"addendum": fp.get("addendum"), "li3ag": fp["li3ag"]})
    if dry_run:
        return dict(plan, dry_run=True)
    os.makedirs(out, exist_ok=True)
    for name, s in sel.items():
        if not s["selected"] or s["label"]:
            continue
        ph, c = fp["phases"][name], s["center"]
        if ph["kind"] == "volume_eos":
            at = protos[name].copy()
            at.set_cell(protos[name].cell.array * c["Vc_over_Vref"] ** (1.0 / 3.0), scale_atoms=True)
        else:
            at = li3p_ideal(c["a_over_a0"] * s["first"]["a0_A"], c["c_over_c0"] * s["first"]["c0_A"])
        rec = _s0_phase(out, name, at, pseudo_dir)
        rec.update({"first_ref_cell_A": ph["ref_cell_A"], "center": c,
                    "first_points": [{k: p[k] for k in ("tag", "dir", "x", "y", "V_A3", "scf_in_sha256")} for p in ph["points"]]})
        plan["phases"][name] = rec
    _jdump(plan, os.path.join(out, RC_FILES[rkind][0]))
    return plan


def s0_merge(first_lat_path, recenter_lat_path, out=None):
    """덧붙임 4 ⑥ — U 단계 격자 = 첫 판 (다시 안 잰 상) + 다시 잰 판 (다시 잰 상) → 첫 판 종류의 격자 schema (SCHEMA_LAT · SCHEMA_LAT_B — 읽는 쪽이 그대로) +
    'merged' (상마다 출처 · 두 격자 · 두 계획 sha256 · 덧붙임 4 sha256 · 첫 판 사전등록 지문과 받는 이유 · 고르기 · 격자 표지) · prereg_sha256 = 지금 판 ·
    다시 잰 상은 그 기록 + first_scan (첫 판 기록 · FAIL 기록을 같이 싣는다) · scale_vs_ref 는 첫 판 가운데 (원형) 기준으로 바꿔 적는다 (B8a = 받은 원시 셀 × 배율).
    거부 (SlabError · 아무것도 안 쓴다): 덧붙임 4 결속 · 첫 판이 아니거나 합친 파일 · 종류 짝 (s0 ↔ s0r · s0b ↔ s0br) · 다시 잰 판의 recenter_of.first_lattice_sha256 ≠
    이 첫 판 파일 sha256 (다른 첫 판과 섞지 않는다) · 첫 판 기록 (종류 · 계획 · 사전등록) · 다시 잰 판 사전등록 ≠ 지금 판 · 고르기를 첫 판 격자에서 같은 함수로 다시 못 냄 ·
    다시 잰 판의 상 ≠ 고른 상 · (S0b) 구조 기록이 다르다. CLI 종료 코드는 모든 상 PASS 일 때만 0 (그때만 gabia 로 — 블록 규칙)."""
    check_prereg(); check_addendum4()
    F = json.load(open(first_lat_path, encoding="utf-8")); R = json.load(open(recenter_lat_path, encoding="utf-8"))
    kind = {SCHEMA_LAT: "s0", SCHEMA_LAT_B: "s0b"}.get(F.get("schema"))
    if kind is None or "merged" in F:
        raise SlabError(f"{first_lat_path}: 첫 판 격자 (s0 · s0b) 가 아니다 (schema {F.get('schema')!r} · 합친 파일은 다시 합치지 않는다)")
    rkind = RC_KIND[kind]
    if R.get("schema") != RC_FILES[rkind][2]:
        raise SlabError(f"{recenter_lat_path}: {rkind} 격자가 아니다 (schema {R.get('schema')!r}) — 첫 판 {kind} 와 짝이 아니다")
    ro = R.get("recenter_of") or {}
    fsha = _sha(first_lat_path)
    if ro.get("first_lattice_sha256") != fsha:
        raise SlabError(f"다시 잰 판은 첫 판 격자 {str(ro.get('first_lattice_sha256'))[:16]} 에 묶여 있다 ≠ 이 파일 {fsha[:16]} — 다른 첫 판과 섞지 않는다 (덧붙임 4 ⑥)")
    if ro.get("kind") != kind or ro.get("first_plan_sha256") != F.get(f"{kind}_plan_sha256") or ro.get("first_prereg_sha256") != F.get("prereg_sha256"):
        raise SlabError("다시 잰 판의 첫 판 기록 (종류 · 계획 sha256 · 사전등록 지문) 이 이 첫 판 격자와 다르다")
    if R.get("addendum4_sha256") != ADDENDUM4_SHA256 or R.get("prereg_sha256") != PREREG_SHA256:
        raise SlabError("다시 잰 판의 덧붙임 4 · 사전등록 지문이 지금 결속과 다르다 — 지금 판으로 다시 잰 것만 합친다")
    first_why = prereg_version_ok(F.get("prereg_sha256"), kind)
    sel = R.get("selection") or {}
    if set(sel) != set(F.get("phases") or {}):
        raise SlabError(f"고르기 상 {sorted(sel)} ≠ 첫 판 상 {sorted(F.get('phases') or {})}")
    for name, s in sel.items():
        if _rc_decide_lat(name, F["phases"][name])[0] != bool(s.get("selected")):
            raise SlabError(f"{name}: 고르기가 첫 판 격자 값에서 같은 규칙 (①) 으로 다시 안 나온다 — 손댄 고르기 · 다른 첫 판")
    picked = {n for n, s in sel.items() if s.get("selected")}
    if set(R.get("phases") or {}) != picked:
        raise SlabError(f"다시 잰 판의 상 {sorted(R.get('phases') or {})} ≠ 고른 상 {sorted(picked)}")
    if kind == "s0b" and F.get("li3ag") != R.get("li3ag"):
        raise SlabError("S0b 첫 판 · 다시 잰 판의 Li₃Ag 구조 기록이 다르다")
    phases, src = {}, {}
    for name in F["phases"]:
        if name in picked:
            rec = dict(R["phases"][name])
            if "scale_vs_first_ref" in rec:
                rec["scale_vs_recenter_ref"], rec["scale_vs_ref"] = rec.get("scale_vs_ref"), rec["scale_vs_first_ref"]
            rec.update({"source": rkind, "first_scan": F["phases"][name]})
        else:
            rec = dict(F["phases"][name], source=kind)
        phases[name], src[name] = rec, rec["source"]
    res = {"schema": F["schema"], f"{kind}_plan_sha256": F[f"{kind}_plan_sha256"], "prereg_sha256": PREREG_SHA256, "phases": phases,
           "merged": {"rule": "덧붙임 4 ⑥ — 첫 판 (다시 안 잰 상) + 다시 잰 판 (다시 잰 상) · 다섯 상 (S0b 는 하나) 모두 PASS 일 때만 gabia 로",
                      "label": "PBE+D3(BJ) 고정셀 EOS · 창 옮겨 한 번 더 (덧붙임 4)", "addendum4": ADDENDUM4_FILE, "addendum4_sha256": ADDENDUM4_SHA256,
                      "phase_source": src, "first_lattice_file": os.path.abspath(first_lat_path), "first_lattice_sha256": fsha,
                      "recenter_lattice_file": os.path.abspath(recenter_lat_path), "recenter_lattice_sha256": _sha(recenter_lat_path),
                      "first_plan_sha256": F[f"{kind}_plan_sha256"], "recenter_plan_sha256": R.get(f"{rkind}_plan_sha256"), "recenter_of": ro,
                      "first_prereg_sha256": F.get("prereg_sha256"), "first_prereg_accept": first_why, "selection": sel}}
    if kind == "s0b":
        res["li3ag"] = F["li3ag"]
    if out:
        _jdump(res, out)
    return res


def _check_merged(d, kind):
    """합친 격자 (덧붙임 4 ⑥) 를 읽기 전 — 잠금 경로: 덧붙임 4 결속 (파일 · 결정 · 원장) · 적힌 덧붙임 지문 · 적힌 sha256 꼴과 묶임 (다시 잰 판 → 첫 판 격자 ·
    첫 판 계획 = 이 파일의 {kind}_plan_sha256) · 상마다 출처 (모든 상 · s0 · s0r 만 · 다시 잰 상 하나 이상 · 기록과 같음) · 출처가 ① 과 맞나 (다시 안 잰 상은 안 고를 값 ·
    다시 잰 상의 first_scan 은 고를 값) · 첫 판 사전등록 지문이 받을 판인가 → 기록 요약 (아니면 SlabError).
    ⛔ 상 값 자체는 대조하지 못한다 — 두 격자 파일이 여기 (gabia) 없다 (합칠 때 kgy 가 두 파일 sha256 을 봤다)."""
    check_addendum4()
    m = d.get("merged") or {}
    rkind = RC_KIND[kind]
    if m.get("addendum4_sha256") != ADDENDUM4_SHA256:
        raise SlabError(f"합친 격자의 덧붙임 4 지문 {str(m.get('addendum4_sha256'))[:16]} ≠ 결속 {ADDENDUM4_SHA256[:16]}")
    shas = [m.get(k) for k in ("first_lattice_sha256", "recenter_lattice_sha256", "first_plan_sha256", "recenter_plan_sha256")]
    if not all(isinstance(v, str) and len(v) == 64 for v in shas):
        raise SlabError("합친 격자에 두 격자 · 두 계획 sha256 이 다 적혀 있지 않다")
    ro = m.get("recenter_of") or {}
    if ro.get("kind") != kind or ro.get("first_lattice_sha256") != m["first_lattice_sha256"] or not (
            ro.get("first_plan_sha256") == m["first_plan_sha256"] == d.get(f"{kind}_plan_sha256")):
        raise SlabError("합친 격자의 묶임이 끊겼다 (다시 잰 판 → 첫 판 격자 · 첫 판 계획 sha256) — 받지 않는다")
    src, ph = m.get("phase_source") or {}, d.get("phases") or {}
    if set(src) != set(ph) or not set(src.values()) <= {kind, rkind} or rkind not in src.values() or any(ph[n].get("source") != s for n, s in src.items()):
        raise SlabError(f"합친 격자의 상마다 출처가 맞지 않는다 ({src}) — 받지 않는다")
    for n, s in src.items():
        if _rc_decide_lat(n, ph[n]["first_scan"] if s == rkind else ph[n])[0] != (s == rkind):
            raise SlabError(f"합친 격자 {n}: 출처 {s} 가 덧붙임 4 ① 고르기와 맞지 않는다 — 받지 않는다")
    return {"label": m.get("label"), "phase_source": src, "first_lattice_sha256": m["first_lattice_sha256"], "recenter_lattice_sha256": m["recenter_lattice_sha256"],
            "addendum4_sha256": m["addendum4_sha256"], "first_prereg_sha256": m.get("first_prereg_sha256"),
            "first_prereg_accept": prereg_version_ok(m.get("first_prereg_sha256"), kind)}


# ─────────────────────────────── Li₃Ag 받기 (gabia uma env · mp_api) ───────────────────────────────
SCHEMA_LI3AG = "wad_agc_li_li3ag_fetch/v1"


def _mp_fetcher_default(formula):
    """mp_api + pymatgen (gabia uma env) — 키는 환경변수 MP_API_KEY 에서만 읽고 찍지 않는다. MP 의 공간군과 우리 대칭 검사 (spglib) 를 둘 다 낸다."""
    key = os.environ.get("MP_API_KEY")
    if not key:
        raise SlabError("MP_API_KEY 가 없다 — 키 줄을 따로 붙여넣고 다시 (키는 찍지 않는다)")
    from mp_api.client import MPRester
    from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
    from pymatgen.io.vasp import Poscar
    with MPRester(key) as mpr:
        docs = mpr.materials.summary.search(formula=formula, fields=["material_id", "formula_pretty", "energy_above_hull", "nsites", "symmetry", "structure"])
        try:
            ver = str(mpr.get_database_version())
        except Exception:  # noqa: BLE001
            ver = None
    out = []
    for d in docs:
        st = d.structure
        sga = SpacegroupAnalyzer(st, symprec=0.01)
        prim = sga.get_primitive_standard_structure()
        sym = d.symmetry
        out.append({"material_id": str(d.material_id), "formula_pretty": str(d.formula_pretty), "energy_above_hull": d.energy_above_hull,
                    "nsites": int(d.nsites), "spacegroup_mp": {"symbol": getattr(sym, "symbol", None), "number": getattr(sym, "number", None),
                                                               "crystal_system": str(getattr(sym, "crystal_system", None))},
                    "spacegroup_check": {"symbol": sga.get_space_group_symbol(), "number": sga.get_space_group_number(), "symprec": 0.01, "tool": "pymatgen SpacegroupAnalyzer (spglib)"},
                    "poscar": Poscar(st).get_str(), "prim_poscar": Poscar(prim).get_str(),
                    "raw_doc_keys": sorted(k for k in ("material_id", "formula_pretty", "energy_above_hull", "nsites", "symmetry"))})
    return out, ver


def fetch_li3ag(out_dir, fetcher=None, formula="Li3Ag"):
    """사전등록 §1 B8a 규칙: summary 검색 formula 'Li3Ag' · e_above_hull 최소 · 같으면 원자 수 적은 쪽 (그래도 같으면 material_id 사전순 — 결정적 ·
    사전등록에 없는 마지막 칸) → 파일 셋 (MP 구조 · 원시 표준 셀 · 받은 기록). 공간군은 MP 값과 우리 검사 둘 다 적고 지어내지 않는다 —
    둘이 다르면 기록에 '불일치' 를 남기고 멈춘다 (rc ≠ 0 · 사람이 본다). 옛 id: MP 문서에 따로 없으면 '없음 (받은 id 하나)' 로 적는다."""
    docs, ver = (fetcher or _mp_fetcher_default)(formula)
    if not docs:
        raise SlabError(f"MP 에 {formula} 가 없다 — B8a 는 사용자 결정 (지어내지 않는다)")
    for d in docs:
        if d.get("energy_above_hull") is None or d.get("nsites") is None:
            raise SlabError(f"{d.get('material_id')}: e_above_hull · nsites 가 비었다 — 고를 수 없다")
    docs = sorted(docs, key=lambda d: (float(d["energy_above_hull"]), int(d["nsites"]), str(d["material_id"])))
    d = docs[0]
    ties = [x["material_id"] for x in docs if abs(float(x["energy_above_hull"]) - float(d["energy_above_hull"])) < 1e-12]
    mid = d["material_id"]
    safe = mid.replace("/", "_")
    os.makedirs(out_dir, exist_ok=True)
    p1, p2 = os.path.join(out_dir, f"li3ag_{safe}.vasp"), os.path.join(out_dir, f"li3ag_{safe}_prim.vasp")
    open(p1, "w", encoding="utf-8").write(d["poscar"]); open(p2, "w", encoding="utf-8").write(d["prim_poscar"])
    sgm, sgc = d.get("spacegroup_mp") or {}, d.get("spacegroup_check") or {}
    agree = sgm.get("number") is not None and sgm.get("number") == sgc.get("number")
    num = sgc.get("number") if agree else None
    rec = {"schema": SCHEMA_LI3AG, "prereg": PREREG, "rule": "§1 B8a: formula Li3Ag · e_above_hull 최소 · 같으면 원자 수 적은 쪽 · (그래도 같으면 id 사전순)",
           "material_id": mid, "material_id_old": d.get("material_id_old") or "MP 문서에 따로 없음 (받은 id 하나 — id 이전 중이라 새 · 옛 짝은 MP 쪽에서 확인)",
           "id_scheme": "새 체계 (문자)" if not mid.replace("mp-", "").isdigit() else "옛 체계 (숫자)",
           "formula_pretty": d["formula_pretty"], "energy_above_hull_eV_atom": float(d["energy_above_hull"]), "nsites": int(d["nsites"]),
           "candidates": [{"material_id": x["material_id"], "energy_above_hull": float(x["energy_above_hull"]), "nsites": int(x["nsites"])} for x in docs],
           "tie_at_min_hull": ties, "spacegroup_mp": sgm, "spacegroup_check": sgc, "spacegroup_agree": agree,
           "cubic": bool(agree and num is not None and 195 <= int(num) <= 230), "database_version": ver,
           "files": {"mp": os.path.basename(p1), "prim": os.path.basename(p2)}, "sha256": {"mp": _sha(p1), "prim": _sha(p2)},
           "fetched_at": time.strftime("%Y-%m-%d %H:%M:%S"), "⛔": "에너지 값은 MP 의 e_above_hull 하나만 (고르기 규칙) — 우리 계산값 아님"}
    pv = os.path.join(out_dir, f"li3ag_{safe}_provenance.json")
    _jdump(rec, pv)
    return rec, pv


def load_li3ag(dir_):
    """받은 기록 → 원시 셀 경로 · sha256 대조 (손댄 파일 거부)."""
    import glob
    ps = sorted(glob.glob(os.path.join(dir_, "li3ag_*_provenance.json")))
    if len(ps) != 1:
        raise SlabError(f"{dir_}: Li₃Ag 받은 기록이 {len(ps)} 개 — 하나여야 한다")
    rec = json.load(open(ps[0], encoding="utf-8"))
    if rec.get("schema") != SCHEMA_LI3AG:
        raise SlabError("Li₃Ag 기록 schema 불일치")
    pp = os.path.join(dir_, rec["files"]["prim"])
    if _sha(pp) != rec["sha256"]["prim"] or _sha(os.path.join(dir_, rec["files"]["mp"])) != rec["sha256"]["mp"]:
        raise SlabError("Li₃Ag 파일 sha256 가 받은 기록과 다르다 (손댄 구조?)")
    if not rec.get("spacegroup_agree"):
        raise SlabError("Li₃Ag 공간군: MP 값과 우리 검사가 다르다 — 지어내지 않는다 · 사람이 본다")
    return {"material_id": rec["material_id"], "spacegroup_mp": rec["spacegroup_mp"], "spacegroup_check": rec["spacegroup_check"],
            "cubic": rec["cubic"], "prim_path": pp, "prim_sha256": rec["sha256"]["prim"], "record": rec}


# ─────────────────────────────── 덧붙임 2 ① · ② — 규칙 (a) · 바탕 bcc (110) (기하만 · 에너지 없음) ───────────────────────────────
RULE_A_STRETCH_PCT, RULE_A_TOL_A = 1.0, 0.3      # 덧붙임 2 ① — bcc 초격자 = 아핀 사상 주 늘림 ≤ 1 % 이고 모든 원자가 bcc 자리 0.3 Å 안
COHERENT_PCT = 1.0                               # 덧붙임 2 ③ — §10 '≤ 1 %' 를 S0 DFT 격자로 (|a(Li₃Ag 바탕 bcc)/a(bcc Li) − 1|)
B8A_PLANES, B8A_LI_LAYERS = 4, 5                 # 덧붙임 2 ⑤ — Li₃Ag 판 = 바탕 (110) 면 4 장 · Li(110) 5 층
B8A_D0 = D0["Li-Li"]                             # 덧붙임 2 ⑤ — d₀ 2.43 Å (B8b 와 같은 Li–Li 시작값 · 이완이 정한다)
B8A_MATERIAL_ID = "mp-865875"                    # 덧붙임 2 근거 (gabia 블록 1 · 받은 구조)
B8A_PRIM_SHA256 = "4a97ef53e77fa45d9cc4ac8dd375b2d0e8e4d031f9c590e6a13c6f72e2bd014f"   # db/structures/li3ag_mp-865875_prim.vasp (받은 기록과 같다)
B8A_NP = 12                                      # 도구 칸 (덧붙임에 없음) — §3 맞춤의 상대 지수 상한 (Li₃Ag 면 칸 ≈ 29 Å² × 12 ≈ 348 Å² 까지)
#   ⚠ 2026-12-01 기하만 훑음 (결과 전): Li₃Ag(110) 직사각 (2a × √2a) ↔ Li(110) 은 a_Li 3.42–3.45 · a₃ ±1 % 전부에서 가장 작은 맞춤이 상대 지수 8 (≈ 232 Å² ·
#   Li 층당 27 · 회전 · 등방에 가까운 변형) 이고 다음이 9 — 지수 ≤ 7 에는 3 % 맞춤이 없다. NP 8 이면 지수 8 맞춤이 3 % 를 넘는 순간 '맞춤 없음' 이 되는
#   경계라 12 로 둔다 · 고르는 규칙 (넓이 순 상위 10 개 중 메모리 최소) 이라 NP 는 찾는 폭만 넓히고 고른 셀을 바꾸지 않는다 (selftest: NP 9 · 12 · 16 같은 셀).
S0B_DIR = "s0b"                                  # 덧붙임 2 ④ — '따로 (s0b)'
_BCC_BASE = 0.5 * np.array([[-1, 1, 1], [1, -1, 1], [1, 1, -1]], float)
_FCC_BASE = 0.5 * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], float)


def _metric_stretch(Ab):
    """부분격자 기저 (행) ↔ 같은 부피의 이상 bcc · fcc — Minkowski 축약 기저를 이상 기저의 순열 · 부호와 견준 주 늘림 최소 (소수 · 반올림 없음).
    bcc 근처 격자에는 아핀 사상의 주 늘림 그대로다 (축약 기저 = F × 이상 축약 기저) · 먼 격자에는 위 어림 (fcc 58.74 % — Bain 최소 ≈ 20.6 % 가 아니다).
    ⚠ 12-01 (덧붙임 2 시험 중): 옛 판 (li3ag_report) 은 대칭이 아닌 Gi⁻¹G 에 eigvalsh 를 써서 늘어난 격자의 늘림이 틀렸다 (z 2 % 늘인 D0₃ → 2.05 % · 맞는 값 1.33 %) —
    이상 격자 (Gi⁻¹G = c·I) 는 같은 값이라 gabia 블록 1 보고 (Li₃Ag bcc 0.0 % · fcc 58.74 %) 는 그대로다. 이제 Cholesky 로 대칭 꼴 L⁻¹ G L⁻ᵀ 를 푼다."""
    import itertools
    from ase.geometry import minkowski_reduce
    R, _ = minkowski_reduce(np.asarray(Ab, float))
    G = R @ R.T
    V = abs(np.linalg.det(R))
    out = {}
    for kind, base in (("bcc", _BCC_BASE), ("fcc", _FCC_BASE)):
        aa = (V / abs(np.linalg.det(base))) ** (1 / 3)
        Bi = base * aa
        sbest = None
        for perm in itertools.permutations(range(3)):
            for sg in itertools.product((1, -1), repeat=3):
                Bv = Bi[list(perm)] * np.array(sg)[:, None]
                Lc = np.linalg.cholesky(Bv @ Bv.T)                 # Gi = L Lᵀ → Gi⁻¹G 와 닮은 대칭 L⁻¹ G L⁻ᵀ (eigvalsh 는 대칭 행렬에만 맞다)
                M = np.linalg.solve(Lc, np.linalg.solve(Lc, G).T)
                w = np.linalg.eigvalsh(0.5 * (M + M.T))
                st = float(np.max(np.abs(np.sqrt(np.abs(w)) - 1)))
                sbest = st if sbest is None else min(sbest, st)
        out[kind] = (float(aa), sbest)
    return out


def _site_key(n, H):
    """부분격자 정수 좌표 n → 셀 격자 (행 = H) 로 줄인 자리 표지 (H 는 아래 삼각 Hermite 꼴)."""
    k = np.array(n, int)
    for r in (2, 1, 0):
        k = k - (k[r] // int(H[r][r])) * np.array(H[r], int)
    return tuple(int(v) for v in k)


def rule_a_bcc(at, tol=RULE_A_TOL_A, stretch_max_pct=RULE_A_STRETCH_PCT):
    """덧붙임 2 ① — bcc 초격자 판정: 원자 N 개 셀의 지수 N 부분격자 (Hermite 꼴 전부) 가운데 ⓐ 모든 원자가 자기 자리에서 tol (0.3 Å) 안 ·
    ⓑ 자리 하나에 원자 하나 · ⓒ 그 부분격자 ↔ 이상 bcc 아핀 사상의 주 늘림 ≤ stretch_max_pct (1 %) 인 것이 있으면 통과.
    반환: pass · max_dev_A · bcc/fcc_stretch_pct · HNF · a_bcc_A (부분격자 부피) · sub_basis_A · (통과면) axes (바탕 입방 축 e1 e2 e3 · 행).
    ⛔ 0.3 Å 는 실제 (늘어난) 부분격자 자리에서 잰다 · fcc 질서 (L1₂ 꼴) 는 ⓐⓑ 를 지나도 ⓒ 에서 떨어진다 (덧붙임 2 가 막은 구멍)."""
    C = at.cell.array; N = len(at); X = at.get_positions()
    cands = []
    for a_ in range(1, N + 1):
        if N % a_:
            continue
        for b_ in range(1, N // a_ + 1):
            if (N // a_) % b_:
                continue
            c_ = N // a_ // b_
            for d1 in range(b_):
                for e1 in range(c_):
                    for f1 in range(c_):
                        H = np.array([[a_, 0, 0], [d1, b_, 0], [e1, f1, c_]], float)
                        Ab = np.linalg.solve(H, C)          # 부분격자 기저 (행) — 셀 = H @ Ab
                        fr = X @ np.linalg.inv(Ab)
                        dev = float(np.linalg.norm((fr - np.rint(fr)) @ Ab, axis=1).max())
                        if dev > tol:
                            continue
                        keys = {_site_key(np.rint(f).astype(int), H.astype(int)) for f in fr}
                        met = _metric_stretch(Ab)
                        cands.append({"dev": dev, "HNF": H.astype(int).tolist(), "Ab": Ab, "one_to_one": len(keys) == N,
                                      "a_bcc": met["bcc"][0], "bcc": met["bcc"][1], "fcc": met["fcc"][1]})
    ok = [c for c in cands if c["one_to_one"] and 100 * c["bcc"] <= stretch_max_pct + 1e-9]
    rep = {"pass": bool(ok), "n_sites": N, "tol_A": tol, "stretch_max_pct": stretch_max_pct, "simple_lattice": bool(cands),
           "rule": "덧붙임 2 ① — 아핀 사상 주 늘림 ≤ 1 % 이고 모든 원자가 bcc 자리 0.3 Å 안 (자리 하나에 원자 하나)"}
    best = min(ok, key=lambda c: (c["bcc"], c["dev"])) if ok else (min(cands, key=lambda c: c["dev"]) if cands else None)
    if best is not None:
        rep.update({"max_dev_A": round(best["dev"], 4), "HNF": best["HNF"], "one_to_one": best["one_to_one"],
                    "bcc_stretch_pct": round(100 * best["bcc"], 2), "fcc_stretch_pct": round(100 * best["fcc"], 2),
                    "fcc_note": "표준 fcc 기저의 순열 · 부호와만 견준 위 어림 — fcc 축약 기저는 꼴이 여럿이라 완전 fcc 도 0 이 아닐 수 있다 · 판정에 안 쓴다",
                    "a_bcc_A": float(best["a_bcc"]), "sub_basis_A": np.asarray(best["Ab"]).tolist()})
    if ok:
        rep["axes"] = bcc_axes(best["Ab"], best["a_bcc"]).tolist()
    return rep


def bcc_axes(Ab, a):
    """바탕 bcc 입방 축 — 부분격자의 둘째 껍질 (길이 ≈ a · 6 개 ±e) 에서 e1 = 데카르트 x 성분 최대 · e2 = e1 ⊥ 가운데 y 성분 최대 · e3 = e1 × e2 쪽 (오른손 · 결정적)."""
    import itertools
    vs = [np.array(n, float) @ np.asarray(Ab, float) for n in itertools.product(range(-3, 4), repeat=3)]
    vs = [v for v in vs if abs(np.linalg.norm(v) / a - 1) < 0.02]
    if len(vs) != 6:
        raise SlabError(f"바탕 bcc 축: 길이 a 벡터가 {len(vs)} 개 (6 이어야 한다) — 입방 bcc 가 아니다")
    key = lambda v, o: tuple(round(float(v[i]), 6) for i in o)
    e1 = max(vs, key=lambda v: key(v, (0, 1, 2)))
    perp = [v for v in vs if abs(v @ e1) < 0.05 * a * a]
    if len(perp) != 4:
        raise SlabError(f"바탕 bcc 축: e1 에 직교하는 길이 a 벡터가 {len(perp)} 개 (4 여야 한다) — 입방 축이 아니다")
    e2 = max(perp, key=lambda v: key(v, (1, 2, 0)))
    e3 = max(vs, key=lambda v: float(v @ np.cross(e1, e2)))
    E = np.array([e1, e2, e3])
    Gn = (E @ E.T) / (a * a)
    if np.abs(Gn - np.eye(3)).max() > 0.03 or np.linalg.det(E) <= 0:
        raise SlabError("바탕 bcc 축이 직교 · 오른손이 아니다")
    return E


def _formula_of(symbols):
    from collections import Counter
    c = Counter(symbols); g = 0
    for v in c.values():
        g = math.gcd(g, v)
    return {e: n // g for e, n in sorted(c.items())}


def _stoich_ok(cnt, formula):
    if set(cnt) != set(formula):
        return False
    r = {cnt[e] / formula[e] for e in formula}
    return len(r) == 1 and abs(list(r)[0] - round(list(r)[0])) < 1e-9


def plane_stoich_check(at, lay, formula, what):
    """덧붙임 2 ② — 면마다 조성이 화학식의 정수배 (화학량론 · 비극성) 인가 · 아니면 SlabError (그 면 번호 · 조성)."""
    from collections import Counter
    sy = np.array(at.get_chemical_symbols())
    for k in sorted(set(np.asarray(lay).tolist())):
        cnt = Counter(sy[np.asarray(lay) == k].tolist())
        if not _stoich_ok(cnt, formula):
            raise SlabError(f"{what}: 면 {k} 조성 {dict(cnt)} 가 {formula} 의 정수배가 아니다 — 화학량론 · 비극성 면이 아니다 (덧붙임 2 ②)")
    return True


def bcc110_period(at, ra):
    """규칙 (a) 를 지난 bcc 초격자 → 바탕 bcc (110) 방향 한 주기 (B.oriented_period). 틀 = li2d 와 같다 (x ∥ e3 · y ∥ (e1 − e2)/√2 · z ∥ e1 + e2).
    면내 기저 = 초격자의 그 면 격자 Hermite 꼴 (e3 쪽 가장 짧은 벡터 m·e3 + 나머지를 그것으로 줄임). 검사 (아니면 SlabError): 면 격자 ⊂ 바탕 (110) 격자 (li2d 정수 조합) ·
    면 간격 = a/√2 (모든 바탕 자리가 찬다) · 면마다 원자 = 면 지수 · 면마다 조성 = bulk 화학식의 정수배 (덧붙임 2 ② '화학량론 · 비극성')."""
    from collections import Counter
    a = float(ra["a_bcc_A"]); E = np.asarray(ra["axes"], float)
    e1, e2, e3 = E
    n = e1 + e2
    u1p, u2p = e3, 0.5 * (e1 - e2 + e3)
    C = at.cell.array

    def inlat(v):
        f = np.linalg.solve(C.T, v)
        return np.abs(f - np.rint(f)).max() < 1e-6
    m = next((p for p in range(1, 13) if inlat(p * u1p)), None)
    bq = next(((b, q) for q in range(1, 13) for b in range(m or 1) if inlat(b * u1p + q * u2p)), None) if m else None
    if not (m and bq):
        raise SlabError("바탕 (110) 면 격자를 못 찾았다 (지수 ≤ 12)")
    w1 = m * u1p; w2 = bq[0] * u1p + bq[1] * u2p
    w2 = w2 - round(float(w2 @ w1) / float(w1 @ w1)) * w1
    per = B.oriented_period(at, n, w1, w2)
    K = B.int_matrix(li2d(a, "110"), per["B2"], "B8a 면 격자 ⊂ 바탕 bcc (110)")
    idx = int(round(abs(np.linalg.det(K))))
    zs = [z for z, _ in per["planes"]] + [per["h"]]
    gaps = np.diff(zs)
    if idx != m * bq[1] or len(per["planes"]) * idx != len(at) or np.abs(gaps - a / math.sqrt(2)).max() > 1e-4 \
            or any(len(p) != idx for _, p in per["planes"]):
        raise SlabError(f"바탕 (110) 면: 지수 {idx} · 면 {len(per['planes'])} · 간격 {np.round(gaps, 4).tolist()} — 모든 바탕 자리가 찬 면이 아니다")
    formula = _formula_of(at.get_chemical_symbols())
    for k, (z, pl) in enumerate(per["planes"]):
        cnt = Counter(s for s, _ in pl)
        if not _stoich_ok(cnt, formula):
            raise SlabError(f"바탕 (110) 면 {k} 조성 {dict(cnt)} 가 {formula} 의 정수배가 아니다 — 화학량론 · 비극성 면이 아니다 (덧붙임 2 ②)")
    per.update({"K_parent": K.tolist(), "index": idx, "a_bcc": a, "formula": formula, "n_planes_period": len(per["planes"])})
    return per


def b8a_structure_check(pv):
    """덧붙임 2 가 정한 구조인가 — mp-865875 · 받은 원시 셀 sha256 · 입방 (§8 '입방이면') · 공간군 일치 (load_li3ag) · 아니면 SlabError."""
    if pv["material_id"] != B8A_MATERIAL_ID or pv["prim_sha256"] != B8A_PRIM_SHA256:
        raise SlabError(f"Li₃Ag {pv['material_id']} (prim {pv['prim_sha256'][:16]}) — 덧붙임 2 는 {B8A_MATERIAL_ID} ({B8A_PRIM_SHA256[:16]}) 에만 정했다 (사용자 결정)")
    if not pv["cubic"]:
        raise SlabError("Li₃Ag 가 입방이 아니다 — §8 은 '입방이면' 만 정했다 (사용자 결정)")
    return True


def b8a_coherence(a_li, a3):
    """덧붙임 2 ③ — §10 '≤ 1 %' 를 S0 DFT 격자로: |a(Li₃Ag 바탕 bcc) / a(bcc Li) − 1| ≤ 1 % 면 정합 쌍 (Li 쪽이 변형을 진다 · 판정은 반올림 전 값)."""
    mis = 100.0 * (float(a3) / float(a_li) - 1.0)
    coh = abs(mis) <= COHERENT_PCT + 1e-12
    return {"branch": "coherent" if coh else "incoherent", "mismatch_pct": round(mis, 4), "threshold_pct": COHERENT_PCT,
            "rule": "덧붙임 2 ③ — §10 '≤ 1 %' 를 S0 DFT 격자 (bcc Li a · Li₃Ag 바탕 bcc a) 로 · |a₃/a_Li − 1| ≤ 1 % 면 정합",
            "then": ("정합 쌍 — §3 맞춤 셀 (bcc 이어짐 사상) · 9 점 + bcc 이어짐 1 · W_D = 최대 (§10)" if coh else
                     "부정합 쌍 — §3 맞춤 (같은 도구 · 같은 변형 한계) · 9 점 (bcc 이어짐 덧점 없음) · W_D = 평균형 (§10)"),
            "why": f"|{mis:+.3f} %| {'≤' if coh else '>'} {COHERENT_PCT:g} %"}


def li3ag_report(dir_, tol=RULE_A_TOL_A):
    """기하 보고 (에너지 없음): ① 규칙 (a) — 덧붙임 2 판정 (rule_a_bcc · 늘림 ≤ 1 % · 0.3 Å · 자리 하나 원자 하나) + 옛 보고 칸 (한 격자 위인가 ·
    가장 가까운 이상 bcc · fcc 계량 늘림) · ② 바탕 bcc (110) 면 (통과면 · 면 지수 · 면 조성 · 간격) · ③ 규칙 (b) 후보 — |h|,|k|,|l| ≤ 2 면의 d_hkl 상위 8 개."""
    import itertools
    from ase.io import read
    pv = load_li3ag(dir_)
    at = read(pv["prim_path"])
    C = at.cell.array; N = len(at)
    ra = rule_a_bcc(at, tol=tol)
    rep = {"material_id": pv["material_id"], "spacegroup": pv["spacegroup_check"], "n_prim": N, "rule_a_simple_lattice": ra["simple_lattice"]}
    if ra.get("HNF") is not None:
        rep.update({"rule_a_max_dev_A": ra["max_dev_A"], "sublattice_HNF": ra["HNF"],
                    "nearest_metric": {"bcc": {"a_ideal_A": round(ra["a_bcc_A"], 4), "max_principal_stretch_pct": ra["bcc_stretch_pct"]},
                                       "fcc": {"max_principal_stretch_pct": ra["fcc_stretch_pct"]}}})
    rep["rule_a_addendum2"] = {k: ra.get(k) for k in ("pass", "bcc_stretch_pct", "max_dev_A", "one_to_one", "stretch_max_pct", "tol_A", "rule")}
    if ra["pass"]:
        per = bcc110_period(at, ra)
        rep["parent_bcc110"] = {"plane_index": per["index"], "planes_per_period": per["n_planes_period"], "d_110_A": round(per["a_bcc"] / math.sqrt(2), 4),
                                "plane_formula": per["formula"], "cell2_A": np.round(per["B2"].T, 4).tolist(), "K_in_parent_110": per["K_parent"]}
    rec = 2 * math.pi * np.linalg.inv(C).T
    cands = []
    for h, k, l in itertools.product(range(-2, 3), repeat=3):
        if (h, k, l) == (0, 0, 0) or math.gcd(math.gcd(abs(h), abs(k)), abs(l)) != 1:
            continue
        if (h, k, l) < (0, 0, 0) and (-h, -k, -l) != (h, k, l):
            continue
        g = h * rec[0] + k * rec[1] + l * rec[2]
        cands.append((round(2 * math.pi / np.linalg.norm(g), 6), abs(h) + abs(k) + abs(l), (h, k, l)))
    cands = sorted(set(cands), key=lambda q: (-q[0], q[1], q[2]))
    rep["rule_b_candidates_d_hkl_A"] = [{"hkl_prim": list(c[2]), "d_A": c[0]} for c in cands[:8]]
    rep["⛔"] = "기하만 — 면 · 판 · 정합 판정은 덧붙임 2 (결과 전) · 모형은 --append_b8a (S0b 격자 뒤)"
    return rep


# ─────────────────────────────── 슬랩 (상대 · Li) ───────────────────────────────
LI_ORIENT = {"110": ((1, 1, 0), (0, 0, 1), (0.5, -0.5, 0.5)), "100": ((0, 0, 1), (1, 0, 0), (0, 1, 0)), "111": ((1, 1, 1), (1, -1, 0), (1, 0, -1))}
FCC111 = ((1, 1, 1), (0.5, -0.5, 0.0), (0.5, 0.0, -0.5))
PAIRS_U = ("B1s", "B1l", "B2", "B3", "B4", "B5", "B6", "B7", "B7rev", "B8b", "E1", "E2")   # B8a 는 덧붙임 2 — S0b 뒤 --append_b8a · B5ctl 은 덧붙임 5 ② 로 뺌
B1_TERM = {"B1s": "s_outer", "B1l": "li_outer"}
PAIR_NOTE = {"B1s": "LPSCl(001) S 바깥 | Li(100) — 반응 전 · 강체 + Li 이완판", "B1l": "LPSCl(001) Li·PS₄ 바깥 | Li(100) — 반응 전 · 강체 + Li 이완판",
             "B2": "Li₂S(111) | Li(100)", "B3": "Li₃P(0001) | Li(110)", "B4": f"LiCl(110) 6 층 | Li(110) · {B4_LABEL} (덧붙임 5 ①)", "B5": "흑연(0001) AB 3 | Li(110)",
             "B5ctl": f"흑연 2×2 | Li(111) 1×1 (B5 면 대조) — {B5CTL_LABEL} — 계산하지 않는다 (계획 밖)",
             "B6": f"Li √3 흡착 흑연 | Li(110) (면 (i)) · {B6_STAGE}", "B7": "Ag(111) | Li(110)",
             "B7rev": "Ag(111) | Li(110) 역하중 (Li 무변형 · Ag 변형 · 민감도)", "B8b": "Li(Ag) 6.25 % bcc(110) | Li(110) (정합 · bcc 이어짐 덧점)",
             "B8a": "Li₃Ag (mp-865875 · D0₃) 바탕 bcc(110) 4 면 | Li(110) 5 층 (덧붙임 2 · 정합 판정은 S0 · S0b 격자)",
             "E1": "흑연 zigzag 가장자리 (ABC) | LPSCl(001) 1×1 (S 바깥)", "E2": f"흑연 zigzag 가장자리 (AB) | Li(100) 7 층 · {E2_LABEL} (덧붙임 5 ④)"}
A5_FACE_LABEL = {"B4": B4_LABEL, "E2": E2_LABEL}         # 덧붙임 5 ① ④ — 면을 바꾼 쌍 (계획 쌍 기록 · 판독에 늘)


def _slab(sym, pos, cell2, c=40.0):
    from ase import Atoms
    C = np.zeros((3, 3)); C[:2, :2] = np.asarray(cell2, float); C[2, 2] = c
    return Atoms(sym, positions=np.asarray(pos, float), cell=C, pbc=(True, True, False))


def bcc_prim(a, el="Li"):
    from ase.build import bulk
    return bulk(el, "bcc", a=a)


def li_period(a, facet):
    n, u1, u2 = LI_ORIENT[facet]
    per = B.oriented_period(bcc_prim(a), n, a * np.array(u1, float), a * np.array(u2, float))
    if np.abs(per["B2"] - li2d(a, facet)).max() > 1e-9:
        raise SlabError(f"Li({facet}) 면내 기저가 맞춤 기저 (match.py) 와 다르다")
    return per


def fcc111_period(a, el):
    from ase.build import bulk
    n, u1, u2 = FCC111
    return B.oriented_period(bulk(el, "fcc", a=a), n, a * np.array(u1), a * np.array(u2))


LICL110 = ((1, 1, 0), (0.0, 0.0, 1.0), (0.5, -0.5, 0.0))      # 덧붙임 5 ① — 법선 (110) · u1 = a[001] · u2 = (a/2)[1-10] (오른손: u1 × u2 ∥ +(110))


def licl110_period(a):
    """덧붙임 5 ① — 암염 LiCl 의 (110) 방향 한 주기: 면내 B2 = rect(a, a/√2) (맞춤 상대 격자 그대로 — M_P 가 정수 · 판 셀 = 맞춤 셀) ·
    주기 = 면 하나 (간격 d₁₁₀ = a/(2√2)) · 면마다 Li 1 · Cl 1 (화학량론 · 비극성 · Tasker I) · 아니면 SlabError."""
    from ase.build import bulk
    n, u1, u2 = LICL110
    per = B.oriented_period(bulk("LiCl", "rocksalt", a=a), n, a * np.array(u1), a * np.array(u2))
    if np.abs(per["B2"] - rect(a, a / math.sqrt(2))).max() > 1e-9 or abs(per["h"] - licl110_d(a)) > 1e-9 or len(per["planes"]) != 1:
        raise SlabError("LiCl(110) 주기: 면내 기저가 rect(a, a/√2) 가 아니거나 · 면 간격이 a/(2√2) 가 아니거나 · 주기당 면이 하나가 아니다")
    return per


def layer_slab(per, n_planes, M, spacing=None, F=None, start=0, el_map=None):
    """주기 면을 n_planes 개 쌓아 초격자 M 으로 — spacing 을 주면 면 간격을 그 값으로 (원 간격 비례 · 포아송) · F = 면내 사상."""
    planes = B.stack_planes(per, n_planes, start)
    zs = None
    if spacing is not None:
        if len(per["planes"]) != 1:
            raise SlabError("layer_slab: 층간 (포아송) 은 주기당 면 하나인 슬랩 (bcc · fcc) 에만")
        zs = [z * (spacing / per["h"]) for z, _ in planes]
    sym, pos, lay, c2 = B.layer_supercell(planes, per["B2"], M, zs=zs, F=F)
    return _slab(sym, pos, c2), lay


def graphite_planes(a, n, start_type=0, d=None):
    d = d or D_GR
    A_ = [(0.0, 0.0), (1 / 3, 1 / 3)]; B_ = [(1 / 3, 1 / 3), (2 / 3, 2 / 3)]
    return [(k * d, [("C", f) for f in (A_ if (k + start_type) % 2 == 0 else B_)]) for k in range(n)]


def sqrt3_frame_planes(a, n_c, d=None, adlayer=True, h_ad=ADLI_H_A):
    """흑연 AB n_c 장 + (맨 위 시트 육각 중심) Li √3×√3R30° — **√3 셀 틀** (hexl(a√3)) 의 분수좌표로 (B6 맞춤 상대 격자와 같은 틀)."""
    d = d or D_GR
    g = hexl(a)
    P6g = np.column_stack([g[:, 0] + g[:, 1], -g[:, 0] + 2 * g[:, 1]])      # 흑연 틀의 √3 셀 (a√3 · 30° · 90°)
    rot = np.array([[math.cos(-math.pi / 6), -math.sin(-math.pi / 6)], [math.sin(-math.pi / 6), math.cos(-math.pi / 6)]])
    if np.abs(rot @ P6g - hexl(a * math.sqrt(3))).max() > 1e-9:
        raise SlabError("√3 틀 회전 검산 실패")
    out = []
    for k, (z, at) in enumerate(graphite_planes(a, n_c, d=d)):
        fr = []
        for s, f in at:
            for i in range(-3, 4):
                for j in range(-3, 4):
                    q = np.linalg.solve(P6g, g @ (np.array(f) + [i, j]))
                    q = np.where(np.abs(q) < 1e-9, 0.0, q); q = np.where(np.abs(q - 1) < 1e-9, 1.0, q)
                    if (q >= 0).all() and (q < 1).all():
                        fr.append((s, (round(float(q[0]), 10), round(float(q[1]), 10))))
        fr = sorted(set(fr), key=lambda x: (x[1], x[0]))
        if len(fr) != 6:
            raise SlabError(f"√3 셀 시트 원자 {len(fr)} ≠ 6")
        out.append((z, fr))
    if adlayer:
        top_type = (n_c - 1) % 2
        hol = (2 / 3, 2 / 3) if top_type == 0 else (0.0, 0.0)
        hs = []
        for i in range(-3, 4):
            for j in range(-3, 4):
                q = np.linalg.solve(P6g, g @ (np.array(hol) + [i, j]))
                q = np.where(np.abs(q) < 1e-9, 0.0, q); q = np.where(np.abs(q - 1) < 1e-9, 1.0, q)
                if (q >= 0).all() and (q < 1).all():
                    hs.append((round(float(q[0]), 10), round(float(q[1]), 10)))
        hs = sorted(set(hs))
        if len(hs) != 3:
            raise SlabError(f"√3 셀 육각 중심 {len(hs)} ≠ 3")
        out.append((out[-1][0] + h_ad, [("Li", hs[0])]))            # 셋은 흑연 병진으로 등가 — 사전순 첫째 (결정적)
    return out


def zigzag_edge(a, n_along, stacking, depth, d=None, ch=CH_A):
    """흑연 zigzag 가장자리 판 (사전등록 §1 · §2): 시트가 계면에 수직 · x = zigzag (주기 a) · y = 시트 쌓임 (간격 d) · z = 깊이 (판 법선).
    깊이 주기 √3a 마다 시트당 C 4 개 ((0,0) (a/2,δ) (a/2,3δ) (0,4δ) · δ = a/(2√3)) · 양쪽 면 가장자리 C 에 H (C–H 1.09 · 대칭 판 · 쌍극자 0).
    쌓임 AB / ABC: 시트 k 의 시트 안 이동 = k·(a/2, δ) 를 |z 이동| 최소인 대표로 (ABC 셋째 = (−a/2, −δ)).
    반환 (sym, pos, rect (2×2 행 = (n_along·a, 0) · (0, n_sheet·d)), layer_id) — layer_id = 시트마다 zigzag 사슬 번호 (H 는 붙은 C 의 사슬)."""
    d = d or D_GR
    dl = a / (2 * math.sqrt(3))
    nsh = {"AB": 2, "ABC": 3}[stacking]
    offs = [(0.0, 0.0), (a / 2, dl), (-a / 2, -dl)][:nsh]
    sym, pos, lid = [], [], []
    base = [(0.0, 0.0, 0), (a / 2, dl, 0), (a / 2, 3 * dl, 1), (0.0, 4 * dl, 1)]     # (x, z, 사슬)
    per = 6 * dl
    for k in range(nsh):
        ox, oz = offs[k]
        for p in range(depth):
            for i in range(n_along):
                for bx, bz, ch_ in base:
                    sym.append("C"); pos.append([(bx + ox + i * a) % (n_along * a), k * d, bz + oz + p * per]); lid.append((k, 2 * p + ch_))
        zb, zt = oz, oz + (depth - 1) * per + 4 * dl
        for i in range(n_along):
            sym.append("H"); pos.append([(0.0 + ox + i * a) % (n_along * a), k * d, zb - ch]); lid.append((k, 0))
            sym.append("H"); pos.append([(0.0 + ox + i * a) % (n_along * a), k * d, zt + ch]); lid.append((k, 2 * depth - 1))
    pos = np.array(pos); pos[:, 2] -= pos[:, 2].min()
    return sym, pos, np.array([[n_along * a, 0.0], [0.0, nsh * d]]), lid


def edge_supercell(a, stacking, depth, M, d=None):
    """덧붙임 5 ④ — zigzag 가장자리 판을 **원시 가장자리 셀** (zigzag_edge(a, 1, …) · rect(a, n_sheet·d)) 에서 정수 초격자 M 으로 (일반 꼴 · det 제한 없음).
    M = 행 = 초격자 벡터의 원시 성분 (layer_supercell 과 같은 뜻 · 맞춤의 M_P). 원자 = |det M| × 원시 원자 (아니면 layer_supercell 이 거부) ·
    순서 = 원시 원자 순서 (시트 · 깊이 · 사슬 · H) → 초격자 분수 사전순 (결정적) · 면내 좌표는 셀 [0,1)² 안 (감김) · z = 원시 판 그대로 (쌓임 이동 그대로) ·
    layer_id = 원시 원자의 (시트, 사슬) — 초격자가 쌓임 방향으로 원시 주기 여럿이면 같은 시트 번호가 되풀이된다 (back_layers 는 시트마다 같은 사슬 번호를 고르므로
    병진으로 같은 시트끼리 뜻이 같다). 반환 (sym, pos (n,3), cell2 (2×2 행), layer_id 목록).
    ⛔ 못 하는 것: 쌓임 순서는 원시 셀 (AB · ABC) 그대로다 (초격자로 쌓임을 바꾸지 않는다) · 깊이 (판 두께) 도 그대로 — 면내 초격자만 만든다."""
    d = d or D_GR
    sym0, pos0, rc, lid0 = zigzag_edge(a, 1, stacking, depth, d=d)
    B2 = rc.T                                                     # 열 = 원시 벡터 (a, 0) · (0, n_sheet·d)
    planes = []
    for s, p in zip(sym0, pos0):
        f = np.linalg.solve(B2, p[:2])
        f = f - np.floor(f + 1e-12)
        planes.append((float(p[2]), [(s, (float(f[0]), float(f[1])))]))   # 원자 하나 = '면' 하나 (z 를 그대로 · 순서 = 원시 원자)
    sym, pos, lay, c2 = B.layer_supercell(planes, B2, M)
    return sym, pos, c2, [tuple(lid0[k]) for k in lay]


def _wrap_to_cell(pos, cell2):
    fr = np.linalg.solve(np.asarray(cell2, float).T, pos[:, :2].T).T
    fr = fr - np.floor(fr + 1e-12)
    out = pos.copy(); out[:, :2] = fr @ np.asarray(cell2, float)
    return out


def far_half(at, idx=None):
    """사전등록 §4 A (아래) 고정 = 계면 반대쪽 절반 (원자 단위 · 중심면 (z_min + z_max)/2 이하 · 동률은 고정 쪽) — se_sym_slab.fixed_mask_policy far_half 와 같은 뜻."""
    idx = list(range(len(at))) if idx is None else list(idx)
    z = at.get_positions()[idx, 2]
    mid = 0.5 * (z.min() + z.max())
    return sorted(int(i) for i, zz in zip(idx, z) if zz <= mid + 1e-6)


def far_half_lpscl(A, sentinel_z=None):
    """LPSCl 은 그 함수 그대로 (사전등록 §4) — se_sym_slab.fixed_mask_policy 를 A + 표지 원자 (Ag · 계면 쪽 위) 에 부른다 (원소 역할을 쓰려고)."""
    from ase import Atoms
    x = A.get_positions()
    top = x[:, 2].max() + (3.0 if sentinel_z is None else sentinel_z)
    prox = A.copy() + Atoms("Ag", positions=[[x[:, 0].mean(), x[:, 1].mean(), top]])
    got = S.fixed_mask_policy(prox, ads_elements=("Ag",), substrate_elements=S.SE_ELEMENTS)
    mine = far_half(A)
    if got != mine:
        raise SlabError("LPSCl far_half: fixed_mask_policy 와 원자 단위 규칙이 다르다")
    return got


def back_layers(at, idx, n=2, tol=0.1, from_top=True, layer_id=None):
    """사전등록 §4 B (위) = 계면 반대쪽 n 층 (면내 고정 · z 자유) — 층 = z 가 tol 안인 원자 묶음 · 가장자리 판은 layer_id (시트마다 사슬)."""
    idx = list(idx)
    if layer_id is not None:
        out = []
        for sh in sorted({li[0] for li in layer_id}):
            ch = sorted({li[1] for li in layer_id if li[0] == sh})
            keep = ch[-n:] if from_top else ch[:n]
            out += [i for i, li in zip(idx, layer_id) if li[0] == sh and li[1] in keep]
        return sorted(out)
    z = at.get_positions()[idx, 2]
    groups = []
    for zz in sorted(z, reverse=from_top):
        if not groups or abs(zz - groups[-1]) > tol:
            groups.append(zz)
    sel = groups[:n]
    return sorted(int(i) for i, zz in zip(idx, z) if any(abs(zz - g) <= tol for g in sel))


# ─────────────────────────────── 쌍 조립 ───────────────────────────────
_PG_CACHE = {}


def pair_geometry(pair, L):
    """쌍마다 맞춤 · 변형 · Λ · 셀 (원자 없이) — 계획 · 포아송 키 · 시험이 같은 함수를 쓴다 (같은 격자 · 같은 쌍은 한 번만 맞춘다 · 사본을 돌려준다)."""
    key = (pair, tuple(sorted((k, float(v)) for k, v in L.items() if isinstance(v, (int, float)) and not isinstance(v, bool))))
    if key not in _PG_CACHE:
        _PG_CACHE[key] = _pair_geometry(pair, L)
    return dict(_PG_CACHE[key])


def _pair_geometry(pair, L):
    g = {"pair": pair, "note": PAIR_NOTE[pair]}
    if pair in ("B1s", "B1l", "B2", "B3", "B4", "B5", "B6", "B7", "B7rev", "E2"):            # B5ctl 은 덧붙임 5 ② 로 뺐다 (모르는 쌍 → 거부)
        base = "B1" if pair in ("B1s", "B1l") else ("B7" if pair == "B7rev" else pair)
        r, P, Lf = pick_match(base, L)
        Vr, U = r["_Vr"], r["_U"]
        F = Vr @ np.linalg.inv(U)
        lam, la = B.registry_lattice(P, Lf, r)
        g.update({"facet": PICK[base][2], "P": P, "Lf": Lf, "Vr": Vr, "U": U, "nP": r["nP"], "nLi": r["nLi_per_layer"],
                  "M_P": B.int_matrix(P, Vr, f"{pair} 상대 초격자").T, "M_L": B.int_matrix(Lf, U, f"{pair} Li 초격자").T,
                  "eps_pct": r["eps_principal_pct"], "area_pct": r["area_strain_pct"]})
        if pair == "B7rev":
            Fr = U @ np.linalg.inv(Vr)
            e = B.principal_stretch(U, Vr)
            g.update({"F": np.eye(2), "F_partner": Fr, "cell2": U.T, "lam": B.lagrange2(*(Fr @ lam.T).T), "strained": "partner",
                      "eps_pct": [round(100 * float(x), 3) for x in e], "area_pct": round(100 * (abs(np.linalg.det(U)) / abs(np.linalg.det(Vr)) - 1), 3)})
            g["lam"] = np.array(g["lam"])
        else:
            g.update({"F": F, "F_partner": np.eye(2), "cell2": Vr.T, "lam": lam, "strained": "Li"})
    elif pair == "B8b":
        aA, aL = L["a_Li15Ag"], L["a_Li"]
        P = li2d(aA, "110"); Lf = li2d(aL, "110"); M = np.array([[4, 0], [0, 2]])
        Vr, U = P @ M.T, Lf @ M.T
        F = Vr @ np.linalg.inv(U)
        r = {"_Vr": Vr, "_U": U, "nP": 1, "nLi_per_layer": 8}
        lam, la = B.registry_lattice(Vr, Lf, r)
        e = B.principal_stretch(Vr, U)
        g.update({"facet": "110", "P": Vr, "Lf": Lf, "Vr": Vr, "U": U, "nP": 1, "nLi": 8, "M_P": M, "M_L": M, "F": F, "F_partner": np.eye(2),
                  "cell2": Vr.T, "lam": lam, "strained": "Li", "eps_pct": [round(100 * float(x), 3) for x in e],
                  "area_pct": round(100 * (abs(np.linalg.det(Vr)) / abs(np.linalg.det(U)) - 1), 3)})
    elif pair == "B8a":                                        # 덧붙임 2 — 두 갈래 모두 §3 맞춤 셀 · 정합이면 bcc 이어짐 사상이어야 덧점을 단다
        r, P, Lf = b8a_pick(L)
        Vr, U = r["_Vr"], r["_U"]
        F = Vr @ np.linalg.inv(U)
        lam, la = B.registry_lattice(P, Lf, r)
        coh = b8a_coherence(L["a_Li"], L["a_Li3Ag_bcc"])
        g.update({"facet": "110", "P": P, "Lf": Lf, "Vr": Vr, "U": U, "nP": r["nP"], "nLi": r["nLi_per_layer"],
                  "M_P": B.int_matrix(P, Vr, "B8a 상대 초격자").T, "M_L": B.int_matrix(Lf, U, "B8a Li 초격자").T,
                  "eps_pct": r["eps_principal_pct"], "area_pct": r["area_strain_pct"], "F": F, "F_partner": np.eye(2), "cell2": Vr.T, "lam": lam,
                  "strained": "Li", "coherence": coh, "HNF_partner": r["HNF_P"], "HNF_Li": r["HNF_Li"]})
        if coh["branch"] == "coherent":
            g["bccx_s_xy"] = b8a_bccx_shift(F, L["a_Li"], L["a_Li3Ag_bcc"])
    elif pair == "E1":
        aS, a = L["a_SE"], L["a_C"]
        Vr = sq(aS); Ue = rect(4 * a, 3 * L["d_gr"])
        Fe = Vr @ np.linalg.inv(Ue)
        r = {"_Vr": Vr, "_U": Ue, "nP": 1, "nLi_per_layer": 4}
        lam, la = B.registry_lattice(Vr, rect(a, 3 * L["d_gr"]), r)
        g.update({"facet": None, "P": Vr, "Vr": Vr, "U": Ue, "F": np.eye(2), "F_partner": Fe, "cell2": Vr.T, "lam": lam, "strained": "carbon (A1 규약 · SE 고정)",
                  "eps_pct": [round(100 * (aS / (4 * a) - 1), 3), round(100 * (aS / (3 * L["d_gr"]) - 1), 3)],
                  "area_pct": round(100 * (aS * aS / (4 * a * 3 * L["d_gr"]) - 1), 3)})
    else:
        raise SlabError(f"모르는 쌍 {pair}")
    g["label_area"] = B.principal_strain_guard(g["eps_pct"], g["area_pct"], f"{pair} G6")
    g["lam_area"] = float(abs(np.linalg.det(np.asarray(g["lam"]))))
    return g


def _poisson_cell(per, F, lam_scale, el):
    """변형된 bulk (포아송 훑기) — 면내 F·B2 · 법선 λ·h · 한 주기 원자 → 3D 주기 (≥ 8 Å 로 늘려 UMA 이웃 안전)."""
    from ase import Atoms
    B2 = per["B2"]; FB = F @ B2
    a3 = np.array([*(F @ (B2 @ per["t"])), lam_scale * per["h"]])
    C = np.array([[*FB[:, 0], 0.0], [*FB[:, 1], 0.0], a3])
    pos = []
    sym = []
    for z, at in per["planes"]:
        for s, fr in at:
            xy = FB @ np.array(fr) + (z / per["h"]) * 0.0
            pos.append([xy[0], xy[1], z * lam_scale]); sym.append(s)
    a = Atoms(sym, positions=pos, cell=C, pbc=True)
    rep = [max(1, int(math.ceil(8.0 / (abs(np.linalg.det(C)) / np.linalg.norm(np.cross(C[(k + 1) % 3], C[(k + 2) % 3])))))) for k in range(3)]
    return a.repeat(rep)


def poisson_specs(L):
    """포아송 훑기 목록 — 변형된 쪽 (Li · B7rev 는 Ag) 마다 7 점 (±3 %) · 키 = <면>__<쌍>."""
    out = {}
    for pair in PAIRS_U:
        if pair in ("E1",):
            continue
        g = pair_geometry(pair, L)
        if pair == "B7rev":
            per = fcc111_period(L["a_Ag"], "Ag"); F = g["F_partner"]; el = "Ag"; key = f"Ag111__{pair}"
        else:
            per = li_period(L["a_Li"], g["facet"]); F = g["F"]; el = "Li"; key = f"Li{g['facet']}__{pair}"
        out[key] = {"pair": pair, "el": el, "facet": "111" if el == "Ag" else g["facet"], "F": F.tolist(), "h_A": per["h"], "lams": [1 + x for x in POISSON_PTS]}
    return out


def poisson_spacing(scan):
    """포아송 7 점 → 2 차 맞춤 극소 λ* (훑은 범위 안 · 곡률 > 0 이어야 한다 · 아니면 거부) → 층간 λ*·h · 극소 원자당 에너지 (γLi 변형본 E_bulk(F) · 원자료)."""
    x = np.array(scan["lams"]); e = np.array(scan["E_per_atom_eV"])
    p = np.polyfit(x, e, 2)
    if p[0] <= 0:
        raise SlabError(f"포아송 {scan.get('key')}: 곡률 ≤ 0 — 극소가 없다 (사용자 결정)")
    lm = -p[1] / (2 * p[0])
    if not (x.min() < lm < x.max()):
        raise SlabError(f"포아송 {scan.get('key')}: 극소 λ* 가 ±3 % 밖 — 외삽하지 않는다 (사용자 결정)")
    return float(lm), float(np.polyval(p, lm))


def partner_slab(pair, g, L, n_units=None, se_layers=2):
    """상대 (아래 · A) 슬랩 — 최종 셀 틀 · z 0 부터. 반환 (Atoms, 메타 dict (종단 · 단위 수 · 기준 원자 · 고정 규칙))."""
    from ase.build import bulk
    from ase.io import read
    meta = {}
    if pair in ("B1s", "B1l", "E1"):
        term = B1_TERM.get(pair, "s_outer")
        if se_layers == 2:
            slab, sm = S.build_slab(read(S.BULK_DEFAULT), term, n_layers=2, vacuum=16.0)
            meta["se_cut"] = sm
        elif se_layers == 4:
            slab, _sp = B.se_slab_from_relaxed(term)
            meta["se_source"] = slab.info.get("source")
        else:
            raise SlabError("SE 두께는 2 (D 모형) · 4 (대조) 만")
        sp = B.RELAXED[term][2]
        if np.abs(slab.cell.array[:2, :2] - np.asarray(g["cell2"])).max() > 1e-6:
            raise SlabError(f"{pair}: SE 슬랩 면내 셀이 맞춤 셀과 다르다")
        x = slab.get_positions(); x[:, 2] -= x[:, 2].min(); slab.set_positions(x)
        reg = B.registry_select(slab, sp, sgn=1.0)
        meta.update({"term": term, "se_layers": se_layers, "a_ref": int(reg["A"]), "a_ref_rule": f"registry_select({sp}) A", "formula": slab.get_chemical_formula()})
        return _slab(slab.get_chemical_symbols(), slab.get_positions(), g["cell2"]), meta, "lpscl"
    if pair == "B2":
        per = B.oriented_period(bulk("SLi2", "fluorite", a=L["a_Li2S"]), FCC111[0], L["a_Li2S"] * np.array(FCC111[1]), L["a_Li2S"] * np.array(FCC111[2]))
        st, npl = B.units_by_largest_gap(per, {"Li": 2, "S": 1})
        nu = n_units or 4
        at, lay = layer_slab(per, nu * npl, g["M_P"], start=st)
        meta.update({"term": "Li–S–Li 삼중층 (Tasker II)", "units": nu})
    elif pair == "B3":
        mp = li3p_ideal(L["a_Li3P"], L["c_Li3P"])
        C1 = mp.cell.array
        per = B.oriented_period(mp, C1[2], C1[0], C1[0] + C1[1])
        st, npl = B.units_by_largest_gap(per, {"Li": 3, "P": 1})
        nu = n_units or 3
        at, lay = layer_slab(per, nu * npl, g["M_P"], start=st)
        meta.update({"term": "Li(4f)–[Li(2b)P]–Li(4f) 샌드위치 (가장 넓은 틈에서 자름)", "units": nu, "internal_z": "MP 분수좌표 그대로 (S0 a · c 로 늘임)"})
    elif pair == "B4":                                            # 덧붙임 5 ① — LiCl(110) (LiCl(100) 아님) · 기본 6 면 · 두께 대조 6 + 2
        per = licl110_period(L["a_LiCl"])
        nu = n_units or B4_PLANES
        at, lay = layer_slab(per, nu, g["M_P"])
        if np.abs(at.cell.array[:2, :2] - np.asarray(g["cell2"], float)).max() > 1e-9:
            raise SlabError("B4: LiCl(110) 판의 면내 셀이 맞춤 셀과 다르다 (rect(a, a/√2) 틀 · M_P)")
        plane_stoich_check(at, lay, {"Cl": 1, "Li": 1}, f"B4 LiCl(110) 판 ({nu} 면)")          # 면마다 LiCl 정수배 (암염 (110) · 비극성)
        meta.update({"term": f"암염 (110) 면마다 화학량론 · 비극성 — {B4_LABEL} (덧붙임 5 ①)", "units": nu, "unit": "LiCl(110) 면",
                     "normal": [1, 1, 0], "d110_A": licl110_d(L["a_LiCl"])})
    elif pair == "B5":
        nu = n_units or 3
        planes = graphite_planes(L["a_C"], nu, d=L["d_gr"])
        sym, pos, lay, c2 = B.layer_supercell(planes, hexl(L["a_C"]), g["M_P"])
        at = _slab(sym, pos, c2)
        meta.update({"term": "흑연 기저면 AB (Bernal)", "units": nu})
    elif pair == "B6":
        nu = n_units or 3
        planes = sqrt3_frame_planes(L["a_C"], nu, d=L["d_gr"])
        sym, pos, lay, c2 = B.layer_supercell(planes, hexl(L["a_C"] * math.sqrt(3)), g["M_P"])
        at = _slab(sym, pos, c2)
        meta.update({"term": "흑연 AB + Li √3×√3R30° (맨 위 시트 육각 중심 · C 6 당 Li 1)", "units": nu, "adlayer_h_A": ADLI_H_A})
    elif pair in ("B7", "B7rev"):
        per = fcc111_period(L["a_Ag"], "Ag")
        nu = n_units or 4
        Fp = g["F_partner"]
        at, lay = layer_slab(per, nu, g["M_P"], F=Fp, spacing=None if pair == "B7" else g.get("partner_spacing"))
        meta.update({"term": "fcc(111)", "units": nu})
    elif pair == "B8b":
        per = li_period(L["a_Li15Ag"], "110")
        nu = n_units or 6
        at, lay = layer_slab(per, nu, g["M_P"])
        at = _place_ag_b8b(at, lay, nu)
        meta.update({"term": "Li(Ag) bcc(110) · Ag 3 (계면층 · 3 · 5 층 · 위 층 Ag 와 가장 먼 자리)", "units": nu})
    elif pair == "B8a":
        per, _ra = b8a_period(L)
        nu = n_units or B8A_PLANES
        at, lay = layer_slab(per, nu, g["M_P"])
        plane_stoich_check(at, lay, per["formula"], f"B8a Li₃Ag 판 ({nu} 면)")
        meta.update({"term": "Li₃Ag 바탕 bcc(110) — 면마다 Li₃Ag (화학량론 · 비극성 · 덧붙임 2 ②)", "units": nu, "unit": "바탕 (110) 면",
                     "plane_index": per["index"], "material_id": B8A_MATERIAL_ID})
    elif pair == "E2":                                            # 덧붙임 5 ④ — Li(100) 맞춤은 원시 가장자리 칸의 4 배 꼴 → 원시 칸 × 정수 초격자 (일반 꼴)
        nu = n_units or 3
        if np.abs(rect(L["a_C"], 2 * L["d_gr"]) - np.asarray(g["P"], float)).max() > 1e-9:
            raise SlabError("E2: 맞춤 상대 격자가 원시 가장자리 칸 rect(a, 2d) 가 아니다")
        sym, pos, c2, lid = edge_supercell(L["a_C"], "AB", nu, g["M_P"], d=L["d_gr"])
        if np.abs(np.asarray(c2) - np.asarray(g["cell2"], float)).max() > 1e-9:
            raise SlabError("E2: 가장자리 초격자의 면내 셀이 맞춤 셀과 다르다")
        at = _slab(sym, pos, g["cell2"])
        meta.update({"term": f"zigzag (10-10) H 종단 대칭 판 · AB · 원시 칸 × 정수 초격자 · {E2_LABEL} (덧붙임 5 ④)", "units": nu, "layer_id": lid,
                     "supercell_index": int(round(abs(np.linalg.det(np.asarray(g["M_P"], float)))))})
        lay = None
    else:
        raise SlabError(f"상대 슬랩 없음 {pair}")
    x = at.get_positions(); x[:, 2] -= x[:, 2].min(); at.set_positions(x)
    meta["a_ref"] = B.top_layer_min_id(at)
    meta["a_ref_rule"] = "맨 위층 (0.1 Å) 원자 ID 최소"
    meta["formula"] = at.get_chemical_formula()
    return at, meta, "plain"


def _place_ag_b8b(at, lay, n):
    """사전등록 §2 B8b: 6 층 × 8 자리 중 Ag 3 — 계면층 (맨 위) · 3 · 5 층 (계면층부터 홀수) · 층 안 = 위 층 Ag 와 면내 (최소영상) 거리가 가장 먼 자리 ·
    같으면 자리 번호 작은 쪽 · 계면층은 위 층 Ag 가 없어 자리 번호 최소."""
    x = at.get_positions(); C2 = at.cell.array[:2, :2]
    order = sorted(set(lay.tolist()), reverse=True)           # 맨 위 = 계면층
    sy = at.get_chemical_symbols()
    prev = None
    for k in range(0, len(order), 2):                          # 계면층부터 홀수 층 (1 · 3 · 5 …) — 6 층 Ag 3 · 8 층 Ag 4 (6.25 % 유지)
        sites = [int(i) for i in np.where(lay == order[k])[0]]
        if prev is None:
            pick = min(sites)
        else:
            def dmin(i):
                best = np.inf
                for na in (-1, 0, 1):
                    for nb in (-1, 0, 1):
                        v = x[i, :2] - x[prev, :2] + na * C2[0] + nb * C2[1]
                        best = min(best, float(np.hypot(*v)))
                return round(best, 6)
            pick = sorted(sites, key=lambda i: (-dmin(i), i))[0]
        sy[pick] = "Ag"; prev = pick
    at.set_chemical_symbols(sy)
    if sy.count("Ag") != (len(order) + 1) // 2 or abs(sy.count("Ag") / len(sy) - 0.0625) > 1e-9:
        raise SlabError(f"B8b: Ag {sy.count('Ag')} / {len(sy)} — 6.25 % 가 아니다")
    return at


def li_side(pair, g, L, spacing, n_layers=None, facet=None):
    facet = facet or g["facet"]
    n = n_layers or LI_LAYERS[facet]
    per = li_period(L["a_Li"], facet)
    at, lay = layer_slab(per, n, g["M_L"], spacing=spacing, F=g["F"])
    return at, lay


def edge_side_e1(g, L, depth=2):
    sym, pos, rc, lid = zigzag_edge(L["a_C"], 4, "ABC", depth, d=L["d_gr"])
    Fe = g["F_partner"]
    p2 = pos.copy(); p2[:, :2] = (Fe @ pos[:, :2].T).T
    at = _slab(sym, _wrap_to_cell(p2, g["cell2"]), g["cell2"])
    return at, lid


# ─────────────────────────────── 계획 · 모형 · 잡 ───────────────────────────────
PHASES = ("P0", "P1", "P2", "P3", "P4", "P5")
PHASE_NOTE = {"P0": "포아송 층간 (변형된 쪽) · Li₁₅Ag UMA EOS (정보)", "P1": "고립 슬랩 (A · B) · γLi 두께 사다리 · B1 고립 SE · Li",
              "P2": "붙은 상태 9 위치 (+ bcc 이어짐) · B7 역하중", "P3": "B1 강체 d 훑기 (위치마다 12 점)",
              "P4": "B1 Li 이완판 (강체 극소에서)", "P5": "평균형 위치 두께 대조 · G11 SE 4 층 · G12 B6 면 (ii) · γLi 변형본"}
THICK_PAIRS = ("B2", "B3", "B4", "B5", "B6", "B7", "B8b", "E2")      # §4 두께 대조 (B1 · E1 은 아래 따로) — B7rev 는 B7 의 민감도라 뺀다 · B5ctl 은 덧붙임 5 ② 로 뺌
THICK_UNITS = {"B2": 4, "B3": 3, "B4": B4_PLANES, "B5": 3, "B6": 3, "B7": 4, "B8b": 6, "E2": 3, "B8a": B8A_PLANES}   # B4 단위 = LiCl(110) 면 (덧붙임 5 ①) · B8a = 바탕 (110) 면
PAIR_D0 = {"B1s": None, "B1l": None, "B2": 2.6, "B3": 2.6, "B4": 2.6, "B5": 2.4, "B6": D0["Li-adLi"], "B7": D0["Li-Ag"],
           "B7rev": D0["Li-Ag"], "B8b": D0["Li-Li"], "E1": D0_E1_OPEN, "E2": D0_E2_SCAN, "B8a": B8A_D0}
B8A_P0 = "P0__poisson_B8a"
B8A_BLOCKED = "b8a_blocked.json"


def _is_b8a(jid):
    """B8a 잡 id (P0__poisson_B8a · B8a__* · thick__B8a__* · gamstr__B8a) — 다른 쌍 id 에는 'B8a' 가 없다 (B8b ≠ B8a)."""
    return "B8a" in jid


def _is_b6(jid):
    """B6 잡 id (B6__A · B6__B · B6__rIJ · thick__B6__A/B/bound · gamstr__B6 · g12__B6__A2/B2) — '__' 로 나눈 토막 하나가 정확히 'B6' 인 것만
    (덧붙임 5 ③ 큐 맨 뒤). 다른 쌍 (B5 · B7 · B8a · B8b …) · P0 · γ 사다리 id 에는 그 토막이 없다 · 'B60__…' · 'xB6__…' 같은 꼴도 잡지 않는다."""
    return "B6" in jid.split("__")


def _queue_key(j):
    """next_jobs 정렬 — (B6 인가 (덧붙임 5 ③ 맨 뒤), B8a 인가 (덧붙임 2 · 다른 쌍 뒤), 상 순서, id) → 다른 쌍 → B8a → B6 (순서만 · 붙잡아 두지 않는다)."""
    return (_is_b6(j["id"]), _is_b8a(j["id"]), PHASES.index(j["phase"]), j["id"])


def tools_sha():
    return {f: _sha(os.path.join(HERE, f)) for f in ("agc_li.py", "build_aprime_interfaces.py", "relax_uma_d3.py", "se_sym_slab.py", "build_aprime_s3.py")}


def _jpath(run, jid, *a):
    return os.path.join(run, "jobs", jid, *a)


def write_model(run, jid, kind, structs, meta, phase, deps=()):
    """잡 하나 = 모형 폴더 jobs/<id>/ (start.extxyz 또는 sp_XX.extxyz · job.json) — 이미 있으면 sha 를 대조만 한다 (다시 쓰지 않는다)."""
    from ase.io import write
    d = _jpath(run, jid)
    jp = os.path.join(d, "job.json")
    if os.path.isfile(jp):
        old = json.load(open(jp, encoding="utf-8"))
        for k, v in old["sha256"].items():
            if _sha(os.path.join(d, k)) != v:
                raise SlabError(f"{jid}: {k} sha256 가 job.json 과 다르다 (손댄 모형?)")
        return old
    os.makedirs(d, exist_ok=True)
    names = ["start.extxyz"] if kind == "relax" else [f"sp_{k:02d}.extxyz" for k in range(len(structs))]
    sha = {}
    for nm, s in zip(names, structs):
        a = s.copy(); a.calc = None; a.set_constraint(); a.set_pbc((True, True, False))
        write(os.path.join(d, nm), a); sha[nm] = _sha(os.path.join(d, nm))
    spec = {"schema": "wad_agc_li_job/v1", "id": jid, "phase": phase, "kind": kind, "deps": list(deps), "files": names, "sha256": sha,
            "n_atoms": len(structs[0]), "meta": meta}
    _jdump(spec, jp)
    return spec


def job_done(run, jid):
    p = _jpath(run, jid, "raw_result.json")
    if not os.path.isfile(p):
        return False
    try:
        r = json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if r.get("job") != jid:
        return False
    if r.get("kind") == "relax":
        rp = _jpath(run, jid, "relaxed.extxyz")
        return os.path.isfile(rp) and _sha(rp) == r.get("relaxed_sha256")
    return True


def job_failed(run, jid):
    return os.path.isfile(_jpath(run, jid, "failed.json"))


def load_raw(run, jid):
    return json.load(open(_jpath(run, jid, "raw_result.json"), encoding="utf-8"))


def all_jobs(run):
    d = os.path.join(run, "jobs")
    out = []
    for jid in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        p = os.path.join(d, jid, "job.json")
        if os.path.isfile(p):
            out.append(json.load(open(p, encoding="utf-8")))
    return out


def make_plan(run, lattice_path, allow_provisional=False, li3ag_dir=None, test_lattice=None):
    """계획 — 격자 · 쌍 기하 (맞춤 · 변형 · Λ) · 결속 sha · P0 잡 둘. ⛔ 격자는 S0 만 (잠정 · 시험 격자는 시험에서만 allow_provisional) ·
    격자 판 = 지금 판 또는 허용 목록 (load_lattice → prereg_version_ok) · B8a 는 여기 없다 (S0b 뒤 --append_b8a).
    덧붙임 5: 결속 (check_addendum5) 을 먼저 본다 · 쌍 = PAIRS_U (B5ctl 없음) · 맞춤 = PICK (덧붙임 5 판) · plan.json 에 덧붙임 5 파일 · sha256 · 결정 ·
    B4 · E2 면 표지 (label_face) · B6 단계 ('U 단계만') · not_in_plan (B5ctl · 사전등록 B4 짝 LiCl(100)) 을 적는다 (_plan 이 지문 · 쌍을 다시 본다).
    test_lattice (시험만 · 격자 파일 없이 · allow_provisional) — 잠정 격자 PROV 에는 덧붙임 5 ④ E2 Li(100) 맞춤이 없어 시험 계획은 s0dir_lattice() 로 만든다."""
    check_prereg(); check_decisions(); check_addendum5()
    if test_lattice is not None and (lattice_path or not allow_provisional):
        raise SlabError("시험 격자 (test_lattice) 는 시험에서만 — 격자 파일 없이 · allow_provisional 일 때")
    L = dict(test_lattice) if test_lattice is not None else load_lattice(lattice_path, allow_provisional=allow_provisional)
    if os.path.isfile(os.path.join(run, "plan.json")):
        raise SlabError(f"{run}/plan.json 이 이미 있다 — 다른 계획을 덮지 않는다 (새 RUN 폴더를 쓴다)")
    pairs = {}
    for p in PAIRS_U:
        g = pair_geometry(p, L)
        pairs[p] = {"note": g["note"], "facet": g.get("facet"), "cell2_A": np.asarray(g["cell2"]).tolist(), "eps_pct": g["eps_pct"], "area_pct": g["area_pct"],
                    "label_area": g["label_area"], "strained": g["strained"], "Lambda_A": np.asarray(g["lam"]).tolist(), "Lambda_area_A2": g["lam_area"],
                    "n_registry": REG_N * REG_N + (1 if p == "B8b" else 0)}
        if p in A5_FACE_LABEL:
            pairs[p]["label_face"] = A5_FACE_LABEL[p]                 # 덧붙임 5 ① ④ — 면을 바꾼 쌍
        if p == "B6":
            pairs[p]["stage"] = B6_STAGE                             # 덧붙임 5 ③ — V · D 잡을 만들지 않는다 · 큐 맨 뒤
    plan = {"schema": SCHEMA_PLAN, "created": time.strftime("%Y-%m-%d %H:%M:%S"), "prereg": PREREG, "prereg_sha256": PREREG_SHA256, "card": CARD,
            "decisions": list(DECISIONS_REQUIRED), "exception": EXCEPTION_ID, "lattice": L, "lattice_file": os.path.abspath(lattice_path) if lattice_path else None,
            "addendum5": ADDENDUM5_FILE, "addendum5_sha256": ADDENDUM5_SHA256, "addendum5_decision": ADDENDUM5_DECISION, "addendum5_line": A5_LINE,
            "tools_sha256": tools_sha(), "pairs": pairs, "poisson": poisson_specs(L),
            "uma": {"model": "uma-s-1p1", "task": "omat", "inference_settings": "default", "d3": "BJ 2체 (simple-dftd3 · PBE s6 1 · s8 0.7875 · a1 0.4289 · a2 4.4407)",
                    "fmax_eV_A": FMAX, "max_steps": MAX_STEPS, "optimizer": "FIRE", "cell": "고정"},
            "not_in_plan": {"B8a": "Li₃Ag — 덧붙임 2 · S0b 격자가 오면 --append_b8a 가 plan_b8a.json + 잡을 더한다 (이 파일은 안 바뀐다 · 다른 쌍은 기다리지 않는다)",
                            "B5ctl": f"{B5CTL_LABEL} — 계산하지 않는다 (한계: {B5CTL_LIMIT})",
                            "B4_LiCl100": f"LiCl(100) | Li(110) — 사전등록 B4 짝 · 합친 S0 격자에서 상한 16 맞춤 없음 → 덧붙임 5 ① 로 B4 = LiCl(110) ({B4_LABEL}) · "
                                          "계산하지 않는다"},
            "⛔": "결과 전 — 화면 · 로그에는 진행만 · 값은 jobs/*/raw_result.json (판독은 --readout)"}
    os.makedirs(run, exist_ok=True)
    _jdump(plan, os.path.join(run, "plan.json"))
    write_model(run, "P0__poisson", "poisson", [_poisson_cell(li_period(L["a_Li"], "110"), np.eye(2), 1.0, "Li")], {"what": "포아송 훑기 — 계획의 poisson 표를 잡이 직접 만든다 (자리 표시 구조)"}, "P0")
    # ⚠ 12-01 (덧붙임 2 작업 중 발견): 이 잡의 종류가 'sp' 였다 — run_job 이 포아송 표 대신 자리 표시 구조 단일점 하나를 돌리고 'scans' 없는 원자료를 써서
    #   build_base 가 KeyError 로 멈췄을 것이다 (selftest 는 원자료를 합성해 못 봤다 → 이제 LJ 로 run_job 을 실제로 돌려 본다).
    from ase.build import bulk
    li15 = bulk("Li", "bcc", a=L["a_Li15Ag"], cubic=True).repeat((2, 2, 2)); sy = li15.get_chemical_symbols(); sy[0] = "Ag"; li15.set_chemical_symbols(sy)
    eos = []
    for x in EOS_V_PTS:
        a = li15.copy(); a.set_cell(li15.cell.array * (1 + x) ** (1 / 3), scale_atoms=True); a.set_pbc(True); eos.append(a)
    write_model(run, "P0__eos_Li15Ag", "eos", eos, {"what": "Li₁₅Ag UMA 고정셀 EOS (정보 · 판정은 DFT S0)", "x": list(EOS_V_PTS)}, "P0")
    return plan


def _plan(run):
    """plan.json — schema · 사전등록 결속 · 덧붙임 5 지문 (없거나 다르면 거부 — 덧붙임 5 전 계획 · 다른 판) · 쌍 = PAIRS_U (B5ctl 이 있거나 쌍이 다르면 거부 · 덧붙임 5 ②)."""
    p = json.load(open(os.path.join(run, "plan.json"), encoding="utf-8"))
    if p.get("schema") != SCHEMA_PLAN or p.get("prereg_sha256") != PREREG_SHA256:
        raise SlabError("plan.json schema · 사전등록 결속이 다르다")
    if p.get("addendum5_sha256") != ADDENDUM5_SHA256:
        raise SlabError(f"plan.json 의 덧붙임 5 지문 {str(p.get('addendum5_sha256'))[:16]} ≠ 결속 {ADDENDUM5_SHA256[:16]} — 덧붙임 5 전 (또는 다른 판) 계획은 "
                        "쓰지 않는다 (새 RUN 에 --plan)")
    pairs = p.get("pairs") or {}
    if set(pairs) != set(PAIRS_U):
        raise SlabError(f"plan.json 쌍 {sorted(pairs)} ≠ 도구 쌍 {sorted(PAIRS_U)} — B5ctl 은 덧붙임 5 ② 로 뺐다 (계획에 있으면 거부) · 다른 판 계획을 쓰지 않는다")
    return p


def spacings(run, plan):
    r = load_raw(run, "P0__poisson")
    out = {}
    for k, sc in r["scans"].items():
        sc = dict(sc); sc["key"] = k
        lm, eb = poisson_spacing(sc)
        out[k] = {"lam": lm, "d_A": lm * plan["poisson"][k]["h_A"], "E_bulk_per_atom_eV": eb}
    return out


def _masks_A(A, kind):
    return far_half_lpscl(A) if kind == "lpscl" else far_half(A)


def _build_pair(run, pair, g, L, sp, made):
    """쌍 하나의 기본 모형 (P1 · P2) — 고립 A · B · 9 위치 붙음 (+ bcc 이어짐: B8b · 정합 B8a) · B1 은 고립 SE · Li (강체 상자) 만.
    build_base (13 쌍) 와 build_b8a (덧붙임 2) 가 같은 함수를 쓴다 (같은 상자 · 같은 제약 · 같은 위치 규칙)."""
    if pair == "B7rev":
        g["partner_spacing"] = sp["Ag111__B7rev"]["d_A"]
    A, am, akind = partner_slab(pair, g, L)
    if pair == "E1":
        Bs, blid = edge_side_e1(g, L, depth=2)
        b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True, layer_id=blid)
    else:
        spc = None if pair == "B7rev" else sp[f"Li{g['facet']}__{pair}"]["d_A"]      # B7rev: Li 무변형 → bulk 층간
        Bs, _ = li_side(pair, g, L, spc, n_layers=B8A_LI_LAYERS if pair == "B8a" else None)
        b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True)
    b_ref = B.top_layer_min_id(Bs, top=False)
    fixA = _masks_A(A, akind)
    nA = len(A)
    base_meta = {"pair": pair, "note": PAIR_NOTE[pair], "partner": {k: v for k, v in am.items() if k != "layer_id"}, "eps_pct": g["eps_pct"], "area_pct": g["area_pct"],
                 "label_area": g["label_area"], "strained": g["strained"], "area_A2": float(abs(np.linalg.det(np.asarray(g["cell2"])))), "n_A": nA, "n_B": len(Bs)}
    if pair == "B8a":
        base_meta["coherence"] = g["coherence"]
    if pair in ("B1s", "B1l"):
        tb = B.three_box(A, Bs, (0.0, 0.0), max(B1_D_SCAN), am["a_ref"], b_ref)
        meta = base_meta | {"box": tb["meta"], "d_rule": "상자 = d 3.6 Å (훑기 최대) 로 — 강체 점 모두 같은 c · 진공 ≥ 15"}
        made.append(write_model(run, f"{pair}__A", "relax", [tb["A"]], meta | {"role": "A", "fixed": fixA, "lateral": []}, "P1"))
        made.append(write_model(run, f"{pair}__B", "relax", [tb["B"]], meta | {"role": "B", "fixed": [], "lateral": b_back}, "P1"))
        return
    regs = [(n, f, s) for n, f, s in B.registry_grid(g["lam"], REG_N)]
    if pair == "B8b":
        per = li_period(L["a_Li"], "110")
        t_cart = g["F"] @ (per["B2"] @ per["t"])
        regs.append(("bccx", None, t_cart))
    elif pair == "B8a" and g["coherence"]["branch"] == "coherent":    # 덧붙임 2 ③ — 정합 쌍만 덧점 (부정합은 9 점)
        regs.append(("bccx", None, g["bccx_s_xy"]))
    d0 = PAIR_D0[pair]
    for name, fr, s in regs:
        tb = B.three_box(A, Bs, s, d0, am["a_ref"], b_ref)
        if name == "r00":
            meta0 = base_meta | {"box": tb["meta"]}
            made.append(write_model(run, f"{pair}__A", "relax", [tb["A"]], meta0 | {"role": "A", "fixed": fixA, "lateral": []}, "P1"))
            made.append(write_model(run, f"{pair}__B", "relax", [tb["B"]], meta0 | {"role": "B", "fixed": [], "lateral": b_back}, "P1"))
        meta = base_meta | {"box": tb["meta"], "registry": name, "registry_frac": fr, "s_xy_A": [float(v) for v in s],
                            "role": "bound", "fixed": fixA, "lateral": [nA + i for i in b_back],
                            "b_interface_idx": [nA + i for i in np.where(Bs.get_positions()[:, 2] < Bs.get_positions()[:, 2].min() + 0.1)[0].tolist()]}
        made.append(write_model(run, f"{pair}__{name}", "relax", [tb["bound"]], meta, "P2", deps=[f"{pair}__A", f"{pair}__B"]))


def build_base(run):
    """P0 뒤 기본 모형 (P1 · P2) — 쌍마다 고립 A · B · 9 위치 붙음 (+ bcc 이어짐) · B1 고립 SE · Li (강체 상자) · γLi 사다리."""
    plan = _plan(run); L = plan["lattice"]; sp = spacings(run, plan)
    made = []
    for pair in PAIRS_U:
        _build_pair(run, pair, pair_geometry(pair, L), L, sp, made)
    for facet, Ns in GAMMA_N.items():
        per = li_period(L["a_Li"], facet)
        for N in Ns:
            at, lay = layer_slab(per, N, np.eye(2, dtype=int))
            x = at.get_positions(); x[:, 2] += VAC_A / 2 + MARGIN_A / 2 - x[:, 2].min(); at.set_positions(x)
            C = at.cell.array.copy(); C[2, 2] = float(x[:, 2].max() - x[:, 2].min()) + VAC_A + MARGIN_A; at.set_cell(C)
            mid = [int(i) for i in np.where(lay == (N - 1) // 2)[0]]
            made.append(write_model(run, f"gam{facet}__N{N:02d}", "relax", [at], {"pair": f"gam{facet}", "facet": facet, "N": N, "strain": "없음",
                                                                                  "area_A2": float(abs(np.linalg.det(at.cell.array[:2, :2]))),
                                                                                  "role": "gamma", "fixed": mid, "lateral": []}, "P1"))
    _jdump({"built": time.strftime("%Y-%m-%d %H:%M:%S"), "n_jobs": len(made), "tools_sha256": tools_sha(), "plan_sha256": _sha(os.path.join(run, "plan.json")),
            "poisson_raw_sha256": _sha(_jpath(run, "P0__poisson", "raw_result.json"))}, os.path.join(run, "build_base.json"))
    return made


# ─────────────────────────────── 덧붙임 2 — B8a 를 도는 계획에 덧붙이기 (plan_b8a.json · plan.json 은 안 바꾼다) ───────────────────────────────
def load_s0b_lattice(path):
    """S0b 격자 (s0b_collect 산출) → {a_Li3Ag_bcc · li3ag_scale · sha256 · prereg_accept · li3ag} — 잠금 경로.
    schema · 사전등록 판 (지금 판만 — 허용 목록 항목은 's0' 기록에만) · Li₃Ag 게이트 PASS · 덧붙임 2 구조 (mp-865875 · prim sha256) ·
    a 와 배율이 받은 구조의 바탕 a 와 맞는가 (a = a_MP × 배율) — 아니면 SlabError.
    덧붙임 4 ⑥ ⑦: 다시 잰 판 격자 (s0br schema) 를 그대로 주면 거부 · 합친 파일 ('merged') 은 결속 (_check_merged) 을 본다 · 합치지 않은 S0b 파일인데
    Li₃Ag 극소가 창 끝 한 칸 안 (① (b)) 이면 거부 (다시 잰 뒤 합친 파일로만)."""
    d = json.load(open(path, encoding="utf-8"))
    if d.get("schema") in (SCHEMA_LAT_R, SCHEMA_LAT_BR):
        raise SlabError("다시 잰 판 격자 (s0r · s0br) 는 그대로 쓰지 않는다 — 첫 판과 합친 파일 (--s0_merge) 만 받는다 (덧붙임 4 ⑥ ⑦)")
    if d.get("schema") != SCHEMA_LAT_B:
        raise SlabError(f"S0b 격자 schema {d.get('schema')!r} ≠ {SCHEMA_LAT_B} (S0 다섯 상 파일을 S0b 로 쓰지 않는다)")
    merged = _check_merged(d, "s0b") if "merged" in d else None
    why = prereg_version_ok(d.get("prereg_sha256"), "s0b")
    ph = (d.get("phases") or {}).get("Li3Ag") or {}
    if ph.get("gate") != "PASS":
        raise SlabError(f"S0b Li₃Ag 게이트 {ph.get('gate')} — PASS 가 아니면 B8a 를 만들지 않는다")
    if merged is None and _raw_recenter_needed(d):
        raise SlabError("S0b Li₃Ag 는 PASS 지만 극소가 창 끝 한 칸 안이다 — 덧붙임 4 ① (b) · ⑦: 다시 잰 뒤 합친 파일 (--s0_merge) 로만 B8a 를 만든다")
    a, s = ph.get("a_bcc_A"), ph.get("scale_vs_ref")
    if not all(isinstance(v, (int, float)) and np.isfinite(v) for v in (a, s)) or not (1.0 < a < 20.0 and 0.8 < s < 1.25):
        raise SlabError(f"S0b Li₃Ag a {a!r} · 배율 {s!r} — 유한한 값이 아니다")
    li = d.get("li3ag") or {}
    if li.get("material_id") != B8A_MATERIAL_ID or li.get("prim_sha256") != B8A_PRIM_SHA256:
        raise SlabError(f"S0b 구조 {li.get('material_id')} ({str(li.get('prim_sha256'))[:16]}) — 덧붙임 2 의 {B8A_MATERIAL_ID} 가 아니다")
    return {"a_Li3Ag_bcc": float(a), "li3ag_scale": float(s), "sha256": _sha(path), "source": f"S0b {os.path.basename(path)}", "prereg_accept": why, "li3ag": li}


def _plan_b8a(run):
    """plan_b8a.json — schema · 사전등록 결속 · 이 RUN 의 plan.json 에 묶였나 · 원시 셀 글 sha256 (잠금 경로 · 아니면 SlabError)."""
    p = json.load(open(os.path.join(run, "plan_b8a.json"), encoding="utf-8"))
    if p.get("schema") != SCHEMA_PLAN_B8A or p.get("prereg_sha256") != PREREG_SHA256:
        raise SlabError("plan_b8a.json schema · 사전등록 결속이 다르다")
    if p.get("plan_sha256") != _sha(os.path.join(run, "plan.json")):
        raise SlabError("plan_b8a.json 이 이 RUN 의 plan.json 에 묶이지 않았다 (다른 계획 · 바뀐 계획)")
    if hashlib.sha256(p["lattice_b8a"]["li3ag_prim_poscar"].encode("utf-8")).hexdigest() != B8A_PRIM_SHA256:
        raise SlabError("plan_b8a.json 의 Li₃Ag 원시 셀 글이 받은 파일과 다르다")
    return p


def _b8a_lattice(plan, pb):
    L8 = dict(plan["lattice"])
    L8.update({k: pb["lattice_b8a"][k] for k in ("a_Li3Ag_bcc", "li3ag_scale", "li3ag_prim_poscar")})
    return L8


def _b8a_spacings(run, pb):
    """B8a 포아송 (P0__poisson_B8a 원자료) → {'Li110__B8a': 층간 · 극소 원자당 에너지} — 같은 규칙 (poisson_spacing · 곡률 > 0 · ±3 % 안)."""
    r = load_raw(run, B8A_P0)
    out = {}
    for k, sc in r["scans"].items():
        sc = dict(sc); sc["key"] = k
        lm, eb = poisson_spacing(sc)
        out[k] = {"lam": lm, "d_A": lm * pb["poisson"][k]["h_A"], "E_bulk_per_atom_eV": eb}
    if set(out) != set(pb["poisson"]):
        raise SlabError(f"B8a 포아송 원자료 키 {sorted(out)} ≠ 계획 {sorted(pb['poisson'])}")
    return out


def append_b8a(run, s0b_path, li3ag_dir, dry_run=False, allow_provisional=False):
    """덧붙임 2 — 도는 (또는 걸 준비가 된) U 단계 RUN 에 B8a 를 더한다: plan_b8a.json (원자적) + 잡 P0__poisson_B8a 하나.
    plan.json · 다른 잡 · 큐 러너는 안 바꾼다 — 큐는 다음 잡 차례에 next_jobs 가 새 잡을 본다 (B8a 잡은 다른 쌍의 준비된 잡 뒤 ·
    P0 이 끝나면 next_jobs 가 B8a 기본 모형 (고립 2 · 9 점 (+ 정합이면 bcc 이어짐 1)) 을 · 그 뒤 두께 대조 3 · γLi 변형본 1 을 만든다).
    정합 판정 = S0 격자 (plan.json 의 bcc Li a) 대 S0b 격자 (Li₃Ag 바탕 bcc a) · ≤ 1 % → 정합 · 기록 = plan_b8a.json 'coherence' (갈래 · 차 · 이유).
    ⛔ 이미 있으면 다시 쓰지 않는다 · 계획 격자가 S0 가 아니면 거부 (시험만 allow_provisional) · dry_run 은 아무것도 안 쓴다."""
    check_prereg(); check_decisions()
    if not os.path.isfile(os.path.join(run, "plan.json")):
        raise SlabError(f"{run}/plan.json 이 없다 — 계획 (--plan · 다섯 상 S0 격자) 이 먼저다 · B8a 는 그 뒤에 덧붙인다")
    plan = _plan(run)
    if not (allow_provisional or str(plan["lattice"].get("source", "")).startswith("S0")):
        raise SlabError("계획 격자가 S0 가 아니다 — 정합 판정은 S0 DFT 격자로만 (덧붙임 2 ③)")
    pbp = os.path.join(run, "plan_b8a.json")
    if os.path.isfile(pbp) and not dry_run:
        raise SlabError(f"{pbp} 가 이미 있다 — B8a 덧붙임은 한 번 (다시 쓰지 않는다)")
    S8 = load_s0b_lattice(s0b_path)
    pv = load_li3ag(li3ag_dir)
    b8a_structure_check(pv)
    text = open(pv["prim_path"], encoding="utf-8").read()
    L8 = dict(plan["lattice"]); L8.update({"a_Li3Ag_bcc": S8["a_Li3Ag_bcc"], "li3ag_scale": S8["li3ag_scale"], "li3ag_prim_poscar": text})
    g = pair_geometry("B8a", L8)
    per, ra = b8a_period(L8)
    coh = g["coherence"]
    pl = li_period(L8["a_Li"], "110")
    pspec = {"Li110__B8a": {"pair": "B8a", "el": "Li", "facet": "110", "F": np.asarray(g["F"]).tolist(), "h_A": pl["h"], "lams": [1 + x for x in POISSON_PTS]}}
    n_reg = REG_N * REG_N + (1 if coh["branch"] == "coherent" else 0)
    nA = int(round(abs(np.linalg.det(np.asarray(g["M_P"]))))) * per["index"] * B8A_PLANES
    nB = int(g["nLi"]) * B8A_LI_LAYERS
    pb = {"schema": SCHEMA_PLAN_B8A, "created": time.strftime("%Y-%m-%d %H:%M:%S"), "prereg": PREREG, "prereg_sha256": PREREG_SHA256, "addendum": ADDENDUM2_KEY,
          "decisions": list(DECISIONS_REQUIRED), "plan_sha256": _sha(os.path.join(run, "plan.json")),
          "s0b_lattice_file": os.path.abspath(s0b_path), "s0b_lattice_sha256": S8["sha256"], "s0b_prereg_accept": S8["prereg_accept"],
          "s0_lattice_prereg_accept": plan["lattice"].get("prereg_accept"),
          "lattice_b8a": {"a_Li3Ag_bcc": S8["a_Li3Ag_bcc"], "li3ag_scale": S8["li3ag_scale"], "li3ag_prim_poscar": text, "li3ag_prim_sha256": B8A_PRIM_SHA256,
                          "material_id": B8A_MATERIAL_ID},
          "rule_a": {k: ra.get(k) for k in ("pass", "max_dev_A", "bcc_stretch_pct", "fcc_stretch_pct", "HNF", "a_bcc_A", "tol_A", "stretch_max_pct", "rule")},
          "coherence": coh,
          "pair": {"note": PAIR_NOTE["B8a"], "facet": "110", "cell2_A": np.asarray(g["cell2"]).tolist(), "eps_pct": g["eps_pct"], "area_pct": g["area_pct"],
                   "label_area": g["label_area"], "strained": g["strained"], "Lambda_A": np.asarray(g["lam"]).tolist(), "Lambda_area_A2": g["lam_area"],
                   "n_registry": n_reg, "partner_index": g["nP"], "HNF_partner": g["HNF_partner"], "Li_per_layer": g["nLi"], "HNF_Li": g["HNF_Li"],
                   "planes": B8A_PLANES, "Li_layers": B8A_LI_LAYERS, "d0_A": B8A_D0, "plane_index": per["index"], "plane_formula": per["formula"],
                   "n_A": nA, "n_B": nB, "bccx_s_xy_A": np.asarray(g["bccx_s_xy"]).tolist() if "bccx_s_xy" in g else None},
          "poisson": pspec,
          "jobs": {"now": [B8A_P0], "after_P0": ["B8a__A", "B8a__B"] + [f"B8a__r{i}{j}" for i in range(REG_N) for j in range(REG_N)] + (["B8a__bccx"] if n_reg == 10 else []),
                   "after_registries": ["thick__B8a__A", "thick__B8a__B", "thick__B8a__bound"], "after_gamma110": ["gamstr__B8a"]},
          "queue": "B8a 잡은 다른 쌍의 준비된 잡 뒤에 선다 (next_jobs 정렬) · B8a 가 규칙에서 막히면 b8a_blocked.json 에 적고 B8a 만 멈춘다 (다른 쌍은 그대로)",
          "stage": "U 단계만 (덧붙임 2 ⑥ — D 단계는 '1차 D 값을 본 뒤 다시')", "tools_sha256": tools_sha(),
          "⛔": "결과 전 — 기하 · 격자만 (W · 에너지 없음) · 판독은 --readout"}
    if dry_run:
        return pb
    _jdump(pb, pbp)                                              # 먼저 계획 (원자적) → 그 다음 잡 (job.json 이 마지막 · all_jobs 는 job.json 이 있어야 본다)
    write_model(run, B8A_P0, "poisson", [_poisson_cell(pl, np.asarray(g["F"]), 1.0, "Li")],
                {"what": "B8a 포아송 훑기 (Li(110) · B8a 맞춤의 F · 7 점) — 잡이 poisson_table 로 직접 만든다 (자리 표시 구조)", "poisson_table": pspec, "for_pair": "B8a"}, "P0")
    return pb


def build_b8a(run):
    """B8a P0 뒤 기본 모형 — 고립 A (Li₃Ag 4 면) · B (Li(110) 5 층) · 9 위치 붙음 (+ 정합이면 bcc 이어짐) · d₀ 2.43 — _build_pair (13 쌍과 같은 함수)."""
    plan = _plan(run); pb = _plan_b8a(run); L8 = _b8a_lattice(plan, pb)
    sp8 = _b8a_spacings(run, pb)
    made = []
    _build_pair(run, "B8a", pair_geometry("B8a", L8), L8, sp8, made)
    _jdump({"built": time.strftime("%Y-%m-%d %H:%M:%S"), "n_jobs": len(made), "tools_sha256": tools_sha(), "plan_sha256": _sha(os.path.join(run, "plan.json")),
            "plan_b8a_sha256": _sha(os.path.join(run, "plan_b8a.json")), "poisson_raw_sha256": _sha(_jpath(run, B8A_P0, "raw_result.json"))},
           os.path.join(run, "build_b8a.json"))
    return made

# ─────────────────────────────── 게이트 · W (판독과 파생 잡이 같은 함수를 쓴다) ───────────────────────────────
def _read_struct(run, jid, name):
    from ase.io import read
    a = read(_jpath(run, jid, name)); a.set_pbc((True, True, False))
    return a


def ps4_check(init, final):
    """PS₄ 온전 (interface_check 와 같은 정의: P 마다 R_PS 안 S 넷 · 짝 불변 · 면내 최소영상) — P · S 가 없으면 None (해당 없음)."""
    from ase.neighborlist import neighbor_list
    sy = np.array(init.get_chemical_symbols())
    if not ((sy == "P").any() and (sy == "S").any()):
        return None

    def partners(at):
        i, j = neighbor_list("ij", at, {("P", "S"): S.R_PS})
        return {int(p): sorted(int(v) for v, w in zip(j, i) if w == p and sy[v] == "S") for p in np.where(sy == "P")[0]}
    p0, p1 = partners(init), partners(final)
    flags = []
    broken = [p for p, v in p1.items() if len(v) != 4]
    if broken:
        flags.append(f"PS₄ 깨짐 P {broken[:5]}")
    changed = [p for p in p0 if p0[p] != p1[p] and p not in broken]
    if changed:
        flags.append(f"PS₄ 짝 바뀜 P {changed[:5]}")
    return flags


def g10_check(init, final):
    """G10 가장자리 무결성 — 모든 C–H ≤ 1.25 · H 와 Li ≥ 1.8 · 처음 C–C 결합 (≤ 1.6) 이 끝에도 ≤ 1.6 · H 가 없으면 None."""
    from ase.neighborlist import neighbor_list
    sy = np.array(final.get_chemical_symbols())
    if not (sy == "H").any():
        return None
    flags = []
    iH = np.where(sy == "H")[0]; iC = np.where(sy == "C")[0]
    D = final.get_all_distances(mic=True)
    ch = D[np.ix_(iH, iC)].min(axis=1)
    if (ch > G10_CH_MAX).any():
        flags.append(f"C–H > {G10_CH_MAX} Å ({int((ch > G10_CH_MAX).sum())} 개)")
    iL = np.where(sy == "Li")[0]
    if len(iL) and D[np.ix_(iH, iL)].min() < G10_HLI_MIN:
        flags.append(f"H–Li < {G10_HLI_MIN} Å")
    i, j = neighbor_list("ij", init, {("C", "C"): G10_CC_MAX})
    bad = [(a, b) for a, b in zip(i, j) if a < b and D[a, b] > G10_CC_MAX]
    if bad:
        flags.append(f"C–C 결합 끊김 {len(bad)}")
    return flags


def g0(run, jid):
    """G0 — UMA: fmax ≤ 0.02 를 3000 스텝 안 · 고정 원자 · 면내 고정 원자 이동 ≤ 1e-4 Å · LPSCl PS₄ (붙은 E1 은 interface_check 깃발 0) · 가장자리 G10.
    반환 (ok, 이유 목록) — INCOMPLETE 는 세고 뺀다 (교체 없음)."""
    if not job_done(run, jid):
        return False, ["끝나지 않음" if not job_failed(run, jid) else "실패 (failed.json)"]
    raw = load_raw(run, jid); spec = json.load(open(_jpath(run, jid, "job.json"), encoding="utf-8"))
    why = []
    f, n = raw.get("fmax_free_final_eV_A"), raw.get("steps_taken")
    if not (raw.get("converged_fmax") and f is not None and f <= FMAX + 1e-12 and n is not None and n <= MAX_STEPS):
        why.append("미수렴 (fmax · 스텝)")
    if raw.get("fixed_disp_max_A") is None or raw["fixed_disp_max_A"] > FIX_TOL_A:
        why.append("고정 원자 이동")
    if raw.get("lateral_inplane_disp_max_A") is None or raw["lateral_inplane_disp_max_A"] > FIX_TOL_A:
        why.append("면내 고정 원자 이동")
    init, fin = _read_struct(run, jid, "start.extxyz"), _read_struct(run, jid, "relaxed.extxyz")
    m = spec["meta"]
    if m.get("pair") == "E1" and m.get("role") in ("bound",):
        nA = m["n_A"]
        chk = S.interface_check(init, fin, ads_elements=("C", "H"), substrate_elements=S.SE_ELEMENTS, fixed_idx=m["fixed"], lateral_fixed_idx=())
        if chk["flags"]:
            why.append("interface_check: " + " | ".join(chk["flags"])[:200])
    else:
        pf = ps4_check(init, fin)
        if pf:
            why += pf
    gf = g10_check(init, fin)
    if gf:
        why += ["G10 가장자리 반응: " + x for x in gf]
    return (not why), why


def _E(run, jid):
    return float(load_raw(run, jid)["E_final_eV"])


def _atm(run, jid):
    v = load_raw(run, jid).get("E_ATM_eV")
    return None if v is None else float(v)


def w_triplet(run, idA, idB, idb, area):
    """W_sep = [E_A + E_B − E_bound]/A (개정 1) · ATM 열 따로 · G0 셋 다 통과해야 값 (아니면 INCOMPLETE · 이유)."""
    oks = {j: g0(run, j) for j in (idA, idB, idb)}
    bad = {j: w for j, (ok, w) in oks.items() if not ok}
    if bad:
        return {"W_J_m2": None, "status": "INCOMPLETE", "why": bad}
    eA, eB, eb = _E(run, idA), _E(run, idB), _E(run, idb)
    aA, aB, ab = _atm(run, idA), _atm(run, idB), _atm(run, idb)
    return {"W_J_m2": (eA + eB - eb) / area * EV_A2_J, "dW_ATM_J_m2": None if None in (aA, aB, ab) else (aA + aB - ab) / area * EV_A2_J,
            "status": "OK", "E_raw_eV": {"A": eA, "B": eB, "bound": eb}}


def slip_of(run, jid):
    spec = json.load(open(_jpath(run, jid, "job.json"), encoding="utf-8"))
    idx = spec["meta"].get("b_interface_idx") or []
    if not idx or not job_done(run, jid):
        return None
    a, b = _read_struct(run, jid, "start.extxyz"), _read_struct(run, jid, "relaxed.extxyz")
    v = (b.get_positions()[idx, :2] - a.get_positions()[idx, :2]).mean(axis=0)
    return float(np.hypot(*v))


def _pair_rec(run, pair):
    """계획의 쌍 기록 — B8a 는 plan_b8a.json (덧붙임 2) · 나머지는 plan.json."""
    if pair == "B8a":
        return _plan_b8a(run)["pair"]
    return _plan(run)["pairs"][pair]


def _has_bccx(run, pair):
    """bcc 이어짐 덧점이 있는 쌍 — B8b (정합) · B8a 는 정합 갈래일 때만 (덧붙임 2 ③)."""
    return pair == "B8b" or (pair == "B8a" and _plan_b8a(run)["coherence"]["branch"] == "coherent")


def pair_points(run, pair):
    rec = _pair_rec(run, pair)
    area = float(abs(np.linalg.det(np.array(rec["cell2_A"]))))
    names = [f"r{i}{j}" for i in range(REG_N) for j in range(REG_N)] + (["bccx"] if _has_bccx(run, pair) else [])
    out = {}
    for nm in names:
        r = w_triplet(run, f"{pair}__A", f"{pair}__B", f"{pair}__{nm}", area)
        s = slip_of(run, f"{pair}__{nm}")
        r["slip_A"] = s
        r["label_slip"] = "미끄러짐" if (s is not None and s > SLIP_A) else None
        out[nm] = r
    return out, area


def select_positions(pts, coherent=False):
    """§10 · G5 — 9 점 격자 통계 (평균 · 표준편차 · [min, max]) · 최대 W (정합 쌍은 bcc 이어짐 포함) · 평균형 (|W − 평균| 최소 · 같으면 앞 번호 ·
    최대와 같으면 다음) · G5 (max − min)/|평균| > 0.15 면 최소 위치도."""
    grid = [(k, v["W_J_m2"]) for k, v in pts.items() if k != "bccx" and v["W_J_m2"] is not None]
    if not grid:
        return {"n_valid": 0}
    w = np.array([x for _, x in grid]); mean = float(w.mean())
    allv = [(k, v["W_J_m2"]) for k, v in pts.items() if v["W_J_m2"] is not None and (coherent or k != "bccx")]
    kmax = max(allv, key=lambda q: (q[1], -[k for k, _ in allv].index(q[0])))[0]
    order = sorted(grid, key=lambda q: (abs(q[1] - mean), [k for k, _ in grid].index(q[0])))
    kmean = order[0][0] if order[0][0] != kmax or len(order) == 1 else order[1][0]
    spread = float((w.max() - w.min()) / abs(mean)) if mean != 0 else float("inf")
    kmin = min(grid, key=lambda q: q[1])[0]
    return {"n_valid": len(grid), "n_grid": sum(1 for k in pts if k != "bccx"), "mean": mean, "std": float(w.std(ddof=0)), "min": float(w.min()), "max": float(w.max()),
            "G5_spread": spread, "G5_add_min": spread > G5_SPREAD, "pick_max": kmax, "pick_mean_type": kmean, "pick_min": kmin if spread > G5_SPREAD else None}


def rigid_fit(ds, es):
    """B1 강체 훑기 — 가장 낮은 셋에 포물선 → d* · E_min (셋이 이웃이고 꼭짓점이 셋 안이면) · 아니면 가장 낮은 격자점 + 라벨."""
    ds, es = np.asarray(ds, float), np.asarray(es, float)
    o = np.argsort(es)[:3]
    lab = None
    if sorted(o.tolist()) == list(range(min(o), min(o) + 3)):
        p = np.polyfit(ds[o], es[o], 2)
        if p[0] > 0:
            dm = -p[1] / (2 * p[0])
            if ds[o].min() <= dm <= ds[o].max():
                return float(dm), float(np.polyval(p, dm)), None
        lab = "포물선 꼭짓점이 세 점 밖"
    else:
        lab = "가장 낮은 셋이 이웃하지 않음"
    k = int(np.argmin(es))
    if k in (0, len(ds) - 1):
        lab = (lab + " · " if lab else "") + "끝점 극소 (U 훑기 범위 끝)"
    return float(ds[k]), float(es[k]), lab


def rigid_place(Arel, Brel, s_xy, d, a_ref, b_ref, c):
    """B1 강체 배치 — 이완한 고립 SE · Li 를 좌표 그대로 · B 면내 (A[a_ref] − B[b_ref]) + s · B 바닥 = SE 꼭대기 + d · 같은 c (고립 상자) · 진공 ≥ 15."""
    from ase import Atoms
    xa, xb = Arel.get_positions().copy(), Brel.get_positions().copy()
    C2 = Arel.cell.array[:2, :2]
    xb[:, :2] += (xa[a_ref, :2] - xb[b_ref, :2]) + np.asarray(s_xy, float)
    xb[:, 2] += (xa[:, 2].max() + d) - xb[:, 2].min()
    fr = np.linalg.solve(C2.T, xb[:, :2].T).T; fr -= np.floor(fr + 1e-12); xb[:, :2] = fr @ C2
    C = np.zeros((3, 3)); C[:2, :2] = C2; C[2, 2] = c
    at = Atoms(Arel.get_chemical_symbols() + Brel.get_chemical_symbols(), positions=np.vstack([xa, xb]), cell=C, pbc=(True, True, False))
    z = at.get_positions()[:, 2]
    if c - (z.max() - z.min()) < VAC_A - 1e-6 or z.min() < 0 or z.max() >= c:
        raise SlabError(f"B1 강체 d {d}: 진공 {c - (z.max() - z.min()):.3f} < {VAC_A} Å 또는 상자 밖 — 거부")
    return at


# ─────────────────────────────── 파생 잡 (P3 · P4 · P5) ───────────────────────────────
def _ok_all(run, ids):
    return all(job_done(run, j) for j in ids)


def derive(run):
    """준비된 파생 잡을 만든다 (결정적 · 이미 있으면 sha 대조만) — 값은 찍지 않는다. 반환 새로 만든 잡 수."""
    plan = _plan(run); L = plan["lattice"]; n_new = 0
    have = {j["id"] for j in all_jobs(run)}

    def add(jid, kind, structs, meta, phase, deps):
        nonlocal n_new
        if jid not in have:
            write_model(run, jid, kind, structs, meta, phase, deps); have.add(jid); n_new += 1
    regs9 = [f"r{i}{j}" for i in range(REG_N) for j in range(REG_N)]
    for b1 in ("B1s", "B1l"):
        A_id, B_id = f"{b1}__A", f"{b1}__B"
        if all(f"{b1}__{k}_{r}" in have for k in ("rigid", "lirelax") for r in regs9):
            continue
        if not (_ok_all(run, (A_id, B_id)) and g0(run, A_id)[0] and g0(run, B_id)[0]):
            continue
        sa = json.load(open(_jpath(run, A_id, "job.json"), encoding="utf-8"))["meta"]
        Ar, Br = _read_struct(run, A_id, "relaxed.extxyz"), _read_struct(run, B_id, "relaxed.extxyz")
        c = sa["box"]["c_A"]; a_ref = sa["partner"]["a_ref"]; b_ref = sa["box"]["b_ref_in_B"]
        lam = np.array(plan["pairs"][b1]["Lambda_A"])
        for nm, fr, s in B.registry_grid(lam, REG_N):
            rid = f"{b1}__rigid_{nm}"
            structs = [rigid_place(Ar, Br, s, d, a_ref, b_ref, c) for d in B1_D_SCAN] if rid not in have else None
            if rid not in have:
                add(rid, "sp", structs, {"pair": b1, "role": "rigid", "registry": nm, "s_xy_A": [float(v) for v in s], "d_A": list(B1_D_SCAN),
                                         "n_A": len(Ar), "n_B": len(Br), "area_A2": sa["area_A2"], "c_A": c}, "P3", [A_id, B_id])
            if job_done(run, rid) and f"{b1}__lirelax_{nm}" not in have:
                rr = load_raw(run, rid)
                dstar, _, lab = rigid_fit(B1_D_SCAN, [q["E_eV"] for q in rr["rows"]])
                lat = [len(Ar) + i for i in json.load(open(_jpath(run, B_id, "job.json"), encoding="utf-8"))["meta"]["lateral"]]
                st = rigid_place(Ar, Br, s, dstar, a_ref, b_ref, c)
                zB = st.get_positions()[len(Ar):, 2]
                add(f"{b1}__lirelax_{nm}", "relax", [st], {"pair": b1, "role": "lirelax", "registry": nm, "s_xy_A": [float(v) for v in s], "d_start_A": dstar,
                                                          "d_label": lab, "n_A": len(Ar), "n_B": len(Br), "area_A2": sa["area_A2"],
                                                          "fixed": list(range(len(Ar))), "lateral": lat,
                                                          "b_interface_idx": [len(Ar) + int(i) for i in np.where(zB < zB.min() + 0.1)[0]]}, "P4", [rid])
    # P5 — 평균형 위치가 필요한 대조 (쌍의 9 점 + 고립 둘이 다 끝나야)
    sp = spacings(run, plan)
    for pair in THICK_PAIRS + ("E1",):                       # B6 는 THICK_PAIRS 안 (G12 도 여기서)
        want = [f"thick__{pair}__{r}" for r in ("A", "B", "bound")] + ([f"g11__E1__{r}" for r in ("A", "B", "bound")] if pair == "E1" else []) \
            + (["g12__B6__A2", "g12__B6__B2"] if pair == "B6" else [])
        if all(w in have for w in want):
            continue
        ids = [f"{pair}__A", f"{pair}__B"] + [f"{pair}__r{i}{j}" for i in range(REG_N) for j in range(REG_N)]
        if not all(job_done(run, j) or job_failed(run, j) for j in ids):
            continue
        pts, area = pair_points(run, pair)
        sel = select_positions(pts)
        if not sel.get("n_valid"):
            continue
        reg = sel["pick_mean_type"]
        g = pair_geometry(pair, L)
        s = dict((n, s_) for n, _f, s_ in B.registry_grid(g["lam"], REG_N))[reg]
        if pair in THICK_PAIRS or pair == "E1":
            _add_thick(run, add, pair, g, L, sp, reg, s)
        if pair == "E1":
            _add_e1_g11(run, add, g, L, reg, s)
        if pair == "B6":
            _add_b6_g12(run, add, reg)
    for b1 in ("B1s", "B1l"):
        if all(f"{tg}__{b1}__{r}" in have for tg in ("thick", "g11") for r in ("A", "B", "rigid")):
            continue
        rig = [f"{b1}__rigid_r{i}{j}" for i in range(REG_N) for j in range(REG_N)]
        if not all(job_done(run, j) or job_failed(run, j) for j in rig) or not job_done(run, f"{b1}__A"):
            continue
        pts = b1_rigid_points(run, b1)
        sel = select_positions({k: {"W_J_m2": v.get("W_rigid_J_m2")} for k, v in pts.items()})
        if not sel.get("n_valid"):
            continue
        reg = sel["pick_mean_type"]
        s = np.array(pts[reg]["s_xy_A"])
        _add_b1_controls(run, add, b1, L, sp, reg, s)
    _add_gamma_strained(run, add, L, sp, have)
    return n_new


def _add_thick(run, add, pair, g, L, sp, reg, s):
    if pair == "B7rev":
        return
    if pair == "E1":
        A, am, akind = partner_slab(pair, g, L, se_layers=4)
        Bs, lid = edge_side_e1(g, L, depth=2 + PARTNER_THICK_ADD)
        b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True, layer_id=lid)
    else:
        A, am, akind = partner_slab(pair, g, L, n_units=THICK_UNITS[pair] + PARTNER_THICK_ADD)
        Bs, _ = li_side(pair, g, L, sp[f"Li{g['facet']}__{pair}"]["d_A"], n_layers=LI_LAYERS[g["facet"]] + LI_THICK_ADD)
        b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True)
    b_ref = B.top_layer_min_id(Bs, top=False)
    tb = B.three_box(A, Bs, s, PAIR_D0[pair], am["a_ref"], b_ref)
    fixA = _masks_A(A, akind); nA = len(A)
    m0 = {"pair": f"thick_{pair}", "base_pair": pair, "registry": reg, "role": "thick", "area_A2": float(abs(np.linalg.det(tb["bound"].cell.array[:2, :2]))),
          "box": tb["meta"], "n_A": nA, "n_B": len(Bs), "partner": {k: v for k, v in am.items() if k != "layer_id"}}
    deps = [f"{pair}__{reg}"]
    add(f"thick__{pair}__A", "relax", [tb["A"]], m0 | {"role": "A", "fixed": fixA, "lateral": []}, "P5", deps)
    add(f"thick__{pair}__B", "relax", [tb["B"]], m0 | {"role": "B", "fixed": [], "lateral": b_back}, "P5", deps)
    add(f"thick__{pair}__bound", "relax", [tb["bound"]], m0 | {"role": "bound", "fixed": fixA, "lateral": [nA + i for i in b_back]}, "P5", deps)


def _add_e1_g11(run, add, g, L, reg, s):
    A, am, akind = partner_slab("E1", g, L, se_layers=4)
    Bs, lid = edge_side_e1(g, L, depth=2)
    b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True, layer_id=lid)
    tb = B.three_box(A, Bs, s, PAIR_D0["E1"], am["a_ref"], B.top_layer_min_id(Bs, top=False))
    fixA = _masks_A(A, akind); nA = len(A)
    m0 = {"pair": "g11_E1", "base_pair": "E1", "registry": reg, "area_A2": float(abs(np.linalg.det(tb["bound"].cell.array[:2, :2]))), "box": tb["meta"], "n_A": nA, "n_B": len(Bs)}
    add("g11__E1__A", "relax", [tb["A"]], m0 | {"role": "A", "fixed": fixA, "lateral": []}, "P5", [f"E1__{reg}"])
    add("g11__E1__B", "relax", [tb["B"]], m0 | {"role": "B", "fixed": [], "lateral": b_back}, "P5", [f"E1__{reg}"])
    add("g11__E1__bound", "relax", [tb["bound"]], m0 | {"role": "bound", "fixed": fixA, "lateral": [nA + i for i in b_back]}, "P5", [f"E1__{reg}"])


def _add_b6_g12(run, add, reg):
    """G12 B6 면 (ii) — A′ = 흑연 · B′ = 흡착층 + Li 판 · 붙은 상태 = 면 (i) 의 평균형 위치 그 배치 (같은 원자 · 같은 좌표 · 같은 상자)."""
    from ase import Atoms
    jb = json.load(open(_jpath(run, f"B6__{reg}", "job.json"), encoding="utf-8"))
    b = _read_struct(run, f"B6__{reg}", "start.extxyz"); nA = jb["meta"]["n_A"]
    sy = b.get_chemical_symbols(); x = b.get_positions()
    ad = [i for i in range(nA) if sy[i] == "Li"]; gr = [i for i in range(nA) if sy[i] != "Li"]
    Bi = ad + list(range(nA, len(b)))
    mk = lambda idx: Atoms([sy[i] for i in idx], positions=x[idx], cell=b.cell.array, pbc=(True, True, False))
    fixA = [gr.index(i) for i in jb["meta"]["fixed"] if i in gr]
    if len(fixA) != len(jb["meta"]["fixed"]):
        raise SlabError("G12: A 고정 집합에 흡착 Li 가 들어 있다 — 면 (ii) 를 같은 제약으로 못 나눈다")
    lat = [Bi.index(i) for i in jb["meta"]["lateral"]]
    m0 = {"pair": "g12_B6", "base_pair": "B6", "registry": reg, "area_A2": jb["meta"]["area_A2"], "plane": "(ii) 흑연 | 흡착층 + Li"}
    add("g12__B6__A2", "relax", [mk(gr)], m0 | {"role": "A2", "fixed": fixA, "lateral": []}, "P5", [f"B6__{reg}"])
    add("g12__B6__B2", "relax", [mk(Bi)], m0 | {"role": "B2", "fixed": [], "lateral": lat}, "P5", [f"B6__{reg}"])


def _add_b1_controls(run, add, b1, L, sp, reg, s):
    """B1 대조 둘 (평균형 위치): thick = SE 4 층 + Li(100) 11 층 · g11 = SE 4 층 + Li(100) 7 층 — 고립 둘을 먼저 이완 → 강체 12 점."""
    g = pair_geometry(b1, L)
    for tag, nli in (("thick", LI_LAYERS["100"] + LI_THICK_ADD), ("g11", LI_LAYERS["100"])):
        A, am, akind = partner_slab(b1, g, L, se_layers=4)
        Bs, _ = li_side(b1, g, L, sp[f"Li100__{b1}"]["d_A"], n_layers=nli)
        b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True)
        b_ref = B.top_layer_min_id(Bs, top=False)
        tb = B.three_box(A, Bs, (0.0, 0.0), max(B1_D_SCAN), am["a_ref"], b_ref)
        m0 = {"pair": f"{tag}_{b1}", "base_pair": b1, "registry": reg, "area_A2": float(abs(np.linalg.det(tb["A"].cell.array[:2, :2]))), "box": tb["meta"],
              "partner": {k: v for k, v in am.items() if k != "layer_id"}, "n_A": len(A), "n_B": len(Bs)}
        idA, idB = f"{tag}__{b1}__A", f"{tag}__{b1}__B"
        add(idA, "relax", [tb["A"]], m0 | {"role": "A", "fixed": _masks_A(A, akind), "lateral": []}, "P5", [f"{b1}__rigid_{reg}"])
        add(idB, "relax", [tb["B"]], m0 | {"role": "B", "fixed": [], "lateral": b_back}, "P5", [f"{b1}__rigid_{reg}"])
        if job_done(run, idA) and job_done(run, idB) and g0(run, idA)[0] and g0(run, idB)[0]:
            Ar, Br = _read_struct(run, idA, "relaxed.extxyz"), _read_struct(run, idB, "relaxed.extxyz")
            structs = [rigid_place(Ar, Br, s, d, am["a_ref"], b_ref, tb["meta"]["c_A"]) for d in B1_D_SCAN]
            add(f"{tag}__{b1}__rigid", "sp", structs, m0 | {"role": "rigid", "s_xy_A": [float(v) for v in s], "d_A": list(B1_D_SCAN)}, "P5", [idA, idB])


def gamma_ladder(run, facet):
    """G9 ① — 무변형 원시 슬랩 사다리 → E_bulk = 가장 큰 N 넷의 E(N) 직선 기울기 · γ(N) · |γ(N) − γ(N+2)| ≤ 0.01 인 가장 작은 N."""
    rows = []
    for N in GAMMA_N[facet]:
        jid = f"gam{facet}__N{N:02d}"
        ok, why = g0(run, jid)
        rows.append((N, _E(run, jid) if ok else None, why))
    val = [(N, e) for N, e, _ in rows if e is not None]
    if len(val) < G9_FIT_N:
        return {"status": "INCOMPLETE", "rows": [(N, w) for N, _, w in rows]}
    spec = json.load(open(_jpath(run, f"gam{facet}__N{GAMMA_N[facet][0]:02d}", "job.json"), encoding="utf-8"))
    A = spec["meta"]["area_A2"]
    big = sorted(val)[-G9_FIT_N:]
    slope, icpt = np.polyfit([n for n, _ in big], [e for _, e in big], 1)
    gam = {N: (e - N * slope) / (2 * A) * EV_A2_J for N, e in val}
    Nc = None
    for N in sorted(gam):
        if N + 2 in gam and abs(gam[N] - gam[N + 2]) <= G9_GAMMA_TOL:
            Nc = N
            break
    return {"status": "OK", "E_bulk_eV": float(slope), "gamma_J_m2": {str(k): v for k, v in gam.items()}, "N_conv": Nc,
            "label": None if Nc else "γ 두께 미수렴 (사다리 안에서 |Δγ| ≤ 0.01 없음 · 가장 큰 N 을 쓴다)", "area_A2": A}


def _add_gamma_strained(run, add, L, sp, have=()):
    for facet in GAMMA_N:
        if not all(job_done(run, f"gam{facet}__N{N:02d}") or job_failed(run, f"gam{facet}__N{N:02d}") for N in GAMMA_N[facet]):
            continue
        gl = gamma_ladder(run, facet)
        if gl["status"] != "OK":
            continue
        N = gl["N_conv"] or max(GAMMA_N[facet])
        for pair in PAIRS_U:
            if pair in ("E1", "B7rev", "B1l") or f"gamstr__{pair}" in have:
                continue
            g = pair_geometry(pair, L)
            if g.get("facet") != facet:
                continue
            _add_gamstr_one(add, pair, g, L, sp, facet, N)


def _add_gamstr_one(add, pair, g, L, sp, facet, N):
    """γLi 변형본 하나 — 같은 F 의 무한 Li 판 N 층 (사다리 N_conv) · 층간 = 그 쌍의 포아송 극소 · 가운데 층 고정 (13 쌍 · B8a 가 같은 함수)."""
    per = li_period(L["a_Li"], facet)
    at, lay = layer_slab(per, N, np.eye(2, dtype=int), spacing=sp[f"Li{facet}__{pair}"]["d_A"], F=g["F"])
    x = at.get_positions(); x[:, 2] += VAC_A / 2 + MARGIN_A / 2 - x[:, 2].min(); at.set_positions(x)
    C = at.cell.array.copy(); C[2, 2] = float(x[:, 2].max() - x[:, 2].min()) + VAC_A + MARGIN_A; at.set_cell(C)
    mid = [int(i) for i in np.where(lay == (N - 1) // 2)[0]]
    add(f"gamstr__{pair}", "relax", [at], {"pair": f"gamstr_{pair}", "base_pair": pair, "facet": facet, "N": N, "N_rule": "사다리 N_conv (없으면 가장 큰 N)",
                                           "area_A2": float(abs(np.linalg.det(at.cell.array[:2, :2]))), "role": "gamma_strained", "fixed": mid, "lateral": [],
                                           "poisson_key": f"Li{facet}__{pair}"}, "P5", [f"gam{facet}__N{N:02d}"])


def b1_rigid_points(run, b1):
    plan = _plan(run)
    A_id, B_id = f"{b1}__A", f"{b1}__B"
    out = {}
    okA, okB = g0(run, A_id)[0], g0(run, B_id)[0]
    area = float(abs(np.linalg.det(np.array(plan["pairs"][b1]["cell2_A"]))))
    for i in range(REG_N):
        for j in range(REG_N):
            nm = f"r{i}{j}"; rid = f"{b1}__rigid_{nm}"
            rec = {"s_xy_A": None, "W_rigid_J_m2": None}
            if os.path.isfile(_jpath(run, rid, "job.json")):
                rec["s_xy_A"] = json.load(open(_jpath(run, rid, "job.json"), encoding="utf-8"))["meta"]["s_xy_A"]
            if okA and okB and job_done(run, rid):
                rr = load_raw(run, rid)
                es = [q["E_eV"] for q in rr["rows"]]
                dm, em, lab = rigid_fit(B1_D_SCAN, es)
                k = int(np.argmin(es)); F = np.array(rr["rows"][k]["forces_eV_A"]); nA = json.load(open(_jpath(run, rid, "job.json"), encoding="utf-8"))["meta"]["n_A"]
                fn = np.linalg.norm(F, axis=1)
                rec.update({"d_star_A": dm, "d_label": lab, "W_rigid_J_m2": (_E(run, A_id) + _E(run, B_id) - em) / area * EV_A2_J,
                            "force_at_min_grid": {"SE_max": float(fn[:nA].max()), "SE_rms": float(np.sqrt((fn[:nA] ** 2).mean())),
                                                  "Li_max": float(fn[nA:].max()), "Li_rms": float(np.sqrt((fn[nA:] ** 2).mean())), "d_A": B1_D_SCAN[k]}})
            lid = f"{b1}__lirelax_{nm}"
            if job_done(run, lid) and okA and okB:
                ok, why = g0(run, lid)
                st, fi = _read_struct(run, lid, "start.extxyz"), _read_struct(run, lid, "relaxed.extxyz")
                nA = json.load(open(_jpath(run, lid, "job.json"), encoding="utf-8"))["meta"]["n_A"]
                dmax = float(np.linalg.norm(fi.get_positions()[nA:] - st.get_positions()[nA:], axis=1).max())
                xs = fi.get_positions()[:nA]; sy = np.array(fi.get_chemical_symbols()[:nA])
                an = np.isin(sy, ["S", "Cl"]); ztop = xs[an, 2].max()
                plane = float(xs[an & (xs[:, 2] > ztop - G7_ANION_WIN_A), 2].mean())
                g7 = dmax < G7_DISP_A and float(fi.get_positions()[nA:, 2].min()) > plane
                rec["lirelax"] = {"G0": ok, "G0_why": why, "G7": g7, "G7_disp_max_A": dmax, "G7_rule": f"Li 최대 변위 < {G7_DISP_A} · Li z 최소 > 음이온 면 (맨 위 S·Cl {G7_ANION_WIN_A} Å 창 평균)",
                                  "W_relax_J_m2": ((_E(run, A_id) + _E(run, B_id) - _E(run, lid)) / area * EV_A2_J) if (ok and g7) else None,
                                  "label": None if g7 else "자발 반응 — Li 이완값 버림 · 강체값만"}
            out[nm] = rec
    return out


def derive_b8a(run):
    """B8a 파생 잡 (덧붙임 2 · 13 쌍과 같은 규칙) — 9 점 + 고립 둘이 다 끝나면 평균형 위치에서 두께 대조 3 (Li₃Ag 6 면 + Li 9 층) ·
    γLi (110) 사다리가 끝나면 변형본 1 (B8a 의 F · 포아송 극소 층간). 값은 안 찍는다 · 이미 있으면 sha 대조만. 반환 새로 만든 잡 수."""
    plan = _plan(run); pb = _plan_b8a(run); L8 = _b8a_lattice(plan, pb); sp8 = _b8a_spacings(run, pb); n_new = 0
    have = {j["id"] for j in all_jobs(run)}

    def add(jid, kind, structs, meta, phase, deps):
        nonlocal n_new
        if jid not in have:
            write_model(run, jid, kind, structs, meta, phase, deps); have.add(jid); n_new += 1
    if not all(f"thick__B8a__{r}" in have for r in ("A", "B", "bound")):
        ids = ["B8a__A", "B8a__B"] + [f"B8a__r{i}{j}" for i in range(REG_N) for j in range(REG_N)]
        if all(os.path.isfile(_jpath(run, j, "job.json")) for j in ids) and all(job_done(run, j) or job_failed(run, j) for j in ids):
            pts, _area = pair_points(run, "B8a")
            sel = select_positions(pts)                         # 평균형 = 9 점 격자에서 (bcc 이어짐 덧점은 평균형에 안 든다 · §4 두께 대조)
            if sel.get("n_valid"):
                reg = sel["pick_mean_type"]
                g = pair_geometry("B8a", L8)
                s = dict((n, s_) for n, _f, s_ in B.registry_grid(g["lam"], REG_N))[reg]
                _add_thick(run, add, "B8a", g, L8, sp8, reg, s)
    if "gamstr__B8a" not in have and all(job_done(run, f"gam110__N{N:02d}") or job_failed(run, f"gam110__N{N:02d}") for N in GAMMA_N["110"]):
        gl = gamma_ladder(run, "110")
        if gl["status"] == "OK":
            _add_gamstr_one(add, "B8a", pair_geometry("B8a", L8), L8, sp8, "110", gl["N_conv"] or max(GAMMA_N["110"]))
    return n_new


def _b8a_step(run):
    """next_jobs 안의 B8a 몫 — 'off' (덧붙이지 않음) · 'blocked' (b8a_blocked.json) · 'active'. B8a 규칙이 막으면 (SlabError) 이유를 b8a_blocked.json 에
    적고 'blocked' — B8a 만 멈추고 다른 쌍은 그대로 간다 (B8a 가 다른 쌍을 막지 않는다 · 사용자가 보고 파일을 지우면 다시 본다). 화면 · stderr 에는 안 찍는다
    (큐가 '⛔' 줄을 next_jobs 거부로 읽는다)."""
    if not os.path.isfile(os.path.join(run, "plan_b8a.json")):
        return "off"
    if os.path.isfile(os.path.join(run, B8A_BLOCKED)):
        return "blocked"
    try:
        _plan_b8a(run)
        if job_done(run, B8A_P0) and not os.path.isfile(os.path.join(run, "build_b8a.json")):
            build_b8a(run)
        if os.path.isfile(os.path.join(run, "build_b8a.json")):
            derive_b8a(run)
    except SlabError as e:
        _jdump({"at": time.strftime("%Y-%m-%d %H:%M:%S"), "why": str(e),
                "rule": "B8a 만 멈춘다 — 다른 쌍은 그대로 (덧붙임 2 · B8a 가 다른 쌍을 막지 않는다) · 사용자 결정 뒤 이 파일을 지우면 다음 차례에 다시 본다"},
               os.path.join(run, B8A_BLOCKED))
        return "blocked"
    return "active"


# ─────────────────────────────── 큐 · 잡 실행 · 진행 · 대조 ───────────────────────────────
def next_jobs(run):
    """준비된 잡 id (상 순서 → id) — P0 이 끝났으면 기본 모형을 한 번 만들고 · 파생 잡을 만든다 · 값은 안 찍는다.
    B8a (덧붙임 2 · plan_b8a.json 이 있을 때만) 잡은 다른 쌍의 준비된 잡 **뒤** 에 선다 · B8a 가 막히면 (b8a_blocked.json) B8a 잡은 내지 않는다 ·
    B6 잡 (덧붙임 5 ③) 은 B8a 를 포함한 다른 모든 준비된 잡 뒤 (_queue_key — 순서만 · B8a 가 덧붙을 때까지 기다리게 하지 않는다)."""
    _plan(run)
    if all(job_done(run, j) for j in ("P0__poisson", "P0__eos_Li15Ag")) and not os.path.isfile(os.path.join(run, "build_base.json")):
        build_base(run)
    if os.path.isfile(os.path.join(run, "build_base.json")):
        derive(run)
    b8a = _b8a_step(run)
    jobs = all_jobs(run)
    done = {j["id"] for j in jobs if job_done(run, j["id"])}
    ready = [j for j in jobs if j["id"] not in done and not job_failed(run, j["id"]) and all(d in done for d in j.get("deps", []))]
    if b8a != "active":
        ready = [j for j in ready if not _is_b8a(j["id"])]
    ready.sort(key=_queue_key)                                   # 다른 쌍 → B8a → B6 (덧붙임 5 ③ 맨 뒤)
    return [j["id"] for j in ready]


def _poisson_structs(plan, key, table=None):
    L = plan["lattice"]; s = (table or plan["poisson"])[key]
    per = fcc111_period(L["a_Ag"], "Ag") if s["el"] == "Ag" else li_period(L["a_Li"], s["facet"])
    return [_poisson_cell(per, np.array(s["F"]), lam, s["el"]) for lam in s["lams"]]


def run_job(run, jid, calc_kind="uma", device="cuda", d3="auto", vram_cap_mib=None, gpu_kill_total_mib=None, gpu_start_max_mib=None, gpu_wait_s=3600,
            progress_s=60.0):
    """잡 하나 — UMA (uma-s-1p1 · omat · default) + D3(BJ 2체) · 셀 고정 · 원자료는 jobs/<id>/raw_result.json · 화면은 진행만.
    GPU 안전장치 (relax_uma_d3 그대로): 시작 문턱 (못 열면 계산 0 · 종료 4) · 합계 감시 (넘으면 이 프로세스만 종료 3) · torch 상한."""
    import relax_uma_d3 as R
    from ase.io import read
    plan = _plan(run)
    sp = json.load(open(_jpath(run, jid, "job.json"), encoding="utf-8"))
    out = _jpath(run, jid)
    if job_done(run, jid):
        print(f"{jid} · 이미 끝 (건너뜀)"); return 0
    for k, v in sp["sha256"].items():
        if _sha(os.path.join(out, k)) != v:
            raise SlabError(f"{jid}: {k} sha256 가 job.json 과 다르다 — 손댄 모형은 돌리지 않는다")
    if calc_kind == "uma" and d3 == "none":
        raise SlabError("UMA 본 실행에 --d3 none 은 허용되지 않는다 (사전등록 §7 UMA + D3(BJ))")
    if gpu_start_max_mib is not None:
        g = R.gpu_start_gate(gpu_start_max_mib, gpu_wait_s)
        if not g["ok"]:
            print(f"⛔ 시작 문턱: {g['reason']} — 계산하지 않는다 (종료 4)", flush=True)
            return 4
    if gpu_kill_total_mib is not None:
        R.start_gpu_watchdog(gpu_kill_total_mib, out)
    calc, info = R.make_calc(calc_kind, device, d3 if calc_kind == "uma" else "none", vram_cap_mib)
    t0 = time.time()
    print(f"[{time.strftime('%F %T')}] ▶ {jid} · {sp['kind']} · 원자 {sp['n_atoms']} · {calc_kind}", flush=True)
    base = {"job": jid, "kind": sp["kind"], "phase": sp["phase"], "calculator": info, "plan_sha256": _sha(os.path.join(run, "plan.json")),
            "tools_sha256": tools_sha(), "⛔": "원자료 — 화면 · 로그 · 노트에 옮기지 않는다 (판독은 --readout)"}
    if sp["kind"] == "relax":
        at = read(os.path.join(out, "start.extxyz")); at.set_pbc((True, True, False))
        raw, rc = R.relax_masked(at, sp["meta"]["fixed"], sp["meta"]["lateral"], calc, out, jid, FMAX, MAX_STEPS, progress_s=progress_s)
        fin = read(os.path.join(out, "relaxed.extxyz"))
        raw.update(base); raw["E_ATM_eV"] = R.atm_term(fin); raw["peak_mem"] = R._peak_mem()
    elif sp["kind"] in ("sp", "eos", "poisson"):
        if sp["kind"] == "poisson":
            table = sp["meta"].get("poisson_table") or plan["poisson"]          # P0__poisson = 계획 표 · P0__poisson_B8a = 잡 meta 의 표 (덧붙임 2)
            scans = {}
            for key in sorted(table):
                st = _poisson_structs(plan, key, table)
                rows = R.single_points(st, calc, out, f"{jid}:{key}")
                scans[key] = {"lams": table[key]["lams"], "E_per_atom_eV": [r["E_eV"] / len(s) for r, s in zip(rows, st)]}
            raw = dict(base, scans=scans)
        elif sp["kind"] == "eos":
            rows = []
            for k, f in enumerate(sp["files"]):
                a = read(os.path.join(out, f)); a.set_pbc(True)
                r_, _rc = R.relax_masked(a, [], [], calc, os.path.join(out, f"pt{k}"), f"{jid}:{k}", FMAX, MAX_STEPS, progress_s=progress_s, quiet=True)
                rows.append({"V_A3": float(a.get_volume()), "E_eV": r_["E_final_eV"], "converged": r_["converged_fmax"]})
            raw = dict(base, rows=rows, x=sp["meta"]["x"])
        else:
            st = [read(os.path.join(out, f)) for f in sp["files"]]
            rows = R.single_points(st, calc, out, jid)
            raw = dict(base, rows=rows, atm=[R.atm_term(s) for s in st])
        raw["wall_s"] = round(time.time() - t0, 1); raw["peak_mem"] = R._peak_mem(); rc = 0
    else:
        raise SlabError(f"모르는 잡 종류 {sp['kind']}")
    _jdump(raw, os.path.join(out, "raw_result.json"))
    print(f"[{time.strftime('%F %T')}] ■ {jid} · 끝 · {time.time() - t0:.0f} s", flush=True)
    return rc


def status(run):
    """진행만 — 상마다 정의 · 끝 · 실패 · 남음 / 지금 도는 잡 (진행 기록) — 값 없음."""
    jobs = all_jobs(run)
    rows = {p: [0, 0, 0] for p in PHASES}
    for j in jobs:
        r = rows[j["phase"]]; r[0] += 1
        if job_done(run, j["id"]):
            r[1] += 1
        elif job_failed(run, j["id"]):
            r[2] += 1
    cur = None
    for j in jobs:
        p = _jpath(run, j["id"], "progress.json")
        if os.path.isfile(p) and not job_done(run, j["id"]) and not job_failed(run, j["id"]):
            q = json.load(open(p, encoding="utf-8"))
            if cur is None or os.path.getmtime(p) > cur[0]:
                cur = (os.path.getmtime(p), j["id"], q.get("step"), q.get("wall_s"))
    lines = [f"{p}: 끝 {r[1]}/{r[0]} · 실패 {r[2]}" + ("" if r[0] else " (아직 안 만듦)") + f" — {PHASE_NOTE[p]}" for p, r in rows.items()]
    if cur:
        lines.append(f"지금: {cur[1]} · 스텝 {cur[2]} · {cur[3]:.0f} s (기록 {time.strftime('%H:%M:%S', time.localtime(cur[0]))})")
    for b1 in ("B1s", "B1l"):
        ids = (f"{b1}__A", f"{b1}__B")
        if all(os.path.isfile(_jpath(run, i, "job.json")) for i in ids) and all(job_done(run, i) or job_failed(run, i) for i in ids):
            bad = [i for i in ids if not g0(run, i)[0]]
            if bad:
                lines.append(f"⚠ {b1} 강체 훑기 막힘 — 고립 이완 G0 실패 {bad} (그 종단은 판독에 INCOMPLETE · 사용자 결정)")
    lines += _b8a_status(run, jobs)
    return lines


def _b8a_status(run, jobs):
    """B8a 줄 (덧붙임 2) — 덧붙였나 · 정합 갈래 (기하) · B8a 잡 끝/전체 · 막힘 — 값 없음."""
    if not os.path.isfile(os.path.join(run, "plan_b8a.json")):
        return ["B8a: 아직 안 덧붙임 (S0b 격자가 오면 --append_b8a · 다른 쌍은 기다리지 않는다)"]
    try:
        c = _plan_b8a(run)["coherence"]
    except SlabError as e:
        return [f"⚠ B8a plan_b8a.json 문제 — {e}"]
    ids = [j["id"] for j in jobs if _is_b8a(j["id"])]
    out = [f"B8a: 덧붙임 2 · {'정합' if c['branch'] == 'coherent' else '부정합'} 쌍 ({c['why']}) · 잡 끝 {sum(job_done(run, i) for i in ids)}/{len(ids)} · 실패 "
           f"{sum(job_failed(run, i) for i in ids)} (다른 쌍 뒤에 돈다)"]
    bp = os.path.join(run, B8A_BLOCKED)
    if os.path.isfile(bp):
        out.append(f"⚠ B8a 막힘 — {json.load(open(bp, encoding='utf-8')).get('why', '')[:150]} ({B8A_BLOCKED} · B8a 만 멈춤 · 사용자 결정)")
    return out


def verify(run):
    """대조 — ① 모든 잡 파일 sha256 = job.json ② 같은 계획 + P0 원자료로 기본 모형을 다시 만들어 바이트 대조 (결정성)."""
    import shutil
    import tempfile
    bad = []
    for j in all_jobs(run):
        for k, v in j["sha256"].items():
            if _sha(_jpath(run, j["id"], k)) != v:
                bad.append(f"{j['id']}/{k}")
    n_cmp = 0
    if os.path.isfile(os.path.join(run, "build_base.json")):
        with tempfile.TemporaryDirectory() as T:
            os.makedirs(os.path.join(T, "jobs", "P0__poisson"))
            shutil.copy(os.path.join(run, "plan.json"), os.path.join(T, "plan.json"))
            shutil.copy(_jpath(run, "P0__poisson", "raw_result.json"), os.path.join(T, "jobs", "P0__poisson", "raw_result.json"))
            for j in build_base(T):
                n_cmp += 1
                ref = json.load(open(_jpath(run, j["id"], "job.json"), encoding="utf-8"))
                if ref["sha256"] != j["sha256"] or ref["meta"].get("fixed") != j["meta"].get("fixed") or ref["meta"].get("lateral") != j["meta"].get("lateral"):
                    bad.append(f"다시 만듦 다름: {j['id']}")
    if os.path.isfile(os.path.join(run, "build_b8a.json")):      # 덧붙임 2 — B8a 기본 모형도 같은 계획 둘 + B8a 포아송 원자료로 다시 만들어 견준다
        with tempfile.TemporaryDirectory() as T:
            os.makedirs(os.path.join(T, "jobs", B8A_P0))
            for f in ("plan.json", "plan_b8a.json"):
                shutil.copy(os.path.join(run, f), os.path.join(T, f))
            shutil.copy(_jpath(run, B8A_P0, "raw_result.json"), _jpath(T, B8A_P0, "raw_result.json"))
            for j in build_b8a(T):
                n_cmp += 1
                ref = json.load(open(_jpath(run, j["id"], "job.json"), encoding="utf-8"))
                if ref["sha256"] != j["sha256"] or ref["meta"].get("fixed") != j["meta"].get("fixed") or ref["meta"].get("lateral") != j["meta"].get("lateral"):
                    bad.append(f"다시 만듦 다름: {j['id']}")
    return {"n_jobs": len(all_jobs(run)), "rebuilt_compared": n_cmp, "mismatch": bad}


# ─────────────────────────────── 판독 (사용자가 부를 때만) ───────────────────────────────
def theta_eff(W, g):
    """§12 유효 Young–Dupré 각 (고체 Li 등방 근사): W ≥ 2γ → 0° · W ≤ 0 → 180° · 그 사이 arccos(W/γ − 1)."""
    if W is None or g is None or g <= 0:
        return None
    if W >= 2 * g:
        return 0.0
    if W <= 0:
        return 180.0
    return math.degrees(math.acos(W / g - 1))


def readout(run):
    """U 단계 판독 — 쌍마다 위치 W (UMA 표지) · G0 · G5 · §10 고르기 · 미끄러짐 · 두께 · G10 · G11 · G12 · B1 강체 · Li 이완판 (G7) ·
    γLi 사다리 (G9 ①) · 변형본 · 판정 둘. ⛔ UMA 값 — 훑기 · 위치 고르기로만 (개정 1 · 3) · DEM 에 넘기지 않는다 · 보고값 아님.
    덧붙임 5: B4 · E2 줄에 면 표지 (label_face) · B6 줄에 'U 단계만' (stage · §10 고르기는 U 대조에만 · D 위치 아님) · B5 줄에 면 대조 (B5ctl) 라벨과 한계 ·
    B5ctl 은 not_computed 에 라벨만 · 맨 위에 덧붙임 5 한 줄 (addendum5) — 늘 싣는다."""
    plan = _plan(run); L = plan["lattice"]
    res = {"schema": "wad_agc_li_u_readout/v1", "run": os.path.abspath(run), "plan_sha256": _sha(os.path.join(run, "plan.json")), "prereg_sha256": PREREG_SHA256,
           "label": "UMA (uma-s-1p1 omat + D3(BJ) 2체) — U 단계 훑기 · 위치 고르기 전용 · 보고값 · DEM 넘김 아님 (카드 개정 1 · 3)", "pairs": {}, "gamma": {},
           "addendum5": {"file": ADDENDUM5_FILE, "sha256": ADDENDUM5_SHA256, "decision": ADDENDUM5_DECISION, "line": A5_LINE,
                         "labels": {"B4": B4_LABEL, "E2": E2_LABEL, "B6": B6_STAGE, "B5ctl": B5CTL_LABEL}},
           "not_computed": {"B5ctl": {"note": PAIR_NOTE["B5ctl"], "status": f"{B5CTL_LABEL} — 계산하지 않는다", "limit": B5CTL_LIMIT}}}
    sp = spacings(run, plan)
    for facet in GAMMA_N:
        res["gamma"][facet] = gamma_ladder(run, facet)
    gmin = [v["gamma_J_m2"][str(v["N_conv"] or max(GAMMA_N[f]))] for f, v in res["gamma"].items() if v["status"] == "OK"]
    gmin = min(gmin) if gmin else None
    pairs = PAIRS_U
    if os.path.isfile(os.path.join(run, "plan_b8a.json")):        # 덧붙임 2 — B8a 는 P0 이 끝났고 막히지 않았을 때만 판독 (아니면 그 이유만)
        pb = _plan_b8a(run)
        if job_done(run, B8A_P0) and not os.path.isfile(os.path.join(run, B8A_BLOCKED)):
            sp = dict(sp); sp.update(_b8a_spacings(run, pb)); pairs = PAIRS_U + ("B8a",)
        else:
            res["pairs"]["B8a"] = {"note": PAIR_NOTE["B8a"], "geometry": pb["pair"], "coherence": pb["coherence"],
                                   "status": "막힘 (b8a_blocked.json)" if os.path.isfile(os.path.join(run, B8A_BLOCKED)) else "아직 (B8a 포아송 P0 안 끝남)"}
    for pair in pairs:
        rec = {"note": PAIR_NOTE[pair], "geometry": _pair_rec(run, pair)}
        coh = _has_bccx(run, pair)                                 # 정합 쌍 (B8b · 정합 B8a) = 최대 W · 덧점 포함
        if pair == "B8a":
            rec["coherence"] = pb["coherence"]
        if pair in A5_FACE_LABEL:                                  # 덧붙임 5 ① ④ — 면을 바꾼 쌍 (요약표 · 보고 스칼라 옆에 늘)
            rec["label_face"] = A5_FACE_LABEL[pair]
        if pair == "B6":                                           # 덧붙임 5 ③ — 늘 (값이 없어도)
            rec["stage"] = B6_STAGE
        if pair == "B5":                                           # 덧붙임 5 ② — 면 대조 쌍 (B5ctl) 을 뺐다: 라벨 · 한계
            rec["facet_control"] = {"pair": "B5ctl", "status": B5CTL_LABEL, "limit": B5CTL_LIMIT}
        if pair in ("B1s", "B1l"):
            pts = b1_rigid_points(run, pair)
            rec["rigid"] = pts
            rec["selection_rigid"] = select_positions({k: {"W_J_m2": v.get("W_rigid_J_m2")} for k, v in pts.items()})
            for tag in ("thick", "g11"):
                rid = f"{tag}__{pair}__rigid"
                if job_done(run, rid) and g0(run, f"{tag}__{pair}__A")[0] and g0(run, f"{tag}__{pair}__B")[0]:
                    sp_ = json.load(open(_jpath(run, rid, "job.json"), encoding="utf-8"))["meta"]
                    dm, em, lab = rigid_fit(B1_D_SCAN, [q["E_eV"] for q in load_raw(run, rid)["rows"]])
                    Wc = (_E(run, f"{tag}__{pair}__A") + _E(run, f"{tag}__{pair}__B") - em) / sp_["area_A2"] * EV_A2_J
                    W0 = pts[sp_["registry"]]["W_rigid_J_m2"]
                    tol = THICK_LABEL_J if tag == "thick" else G11_TOL_J
                    rec[tag] = {"registry": sp_["registry"], "W_J_m2": Wc, "dW_J_m2": None if W0 is None else Wc - W0,
                                "label": None if (W0 is None or abs(Wc - W0) <= tol) else (f"두께 민감 (+Δ_U {Wc - W0:+.3f})" if tag == "thick" else f"SE 2 층 모형 (4 층 대비 {Wc - W0:+.3f})")}
            res["pairs"][pair] = rec
            continue
        pts, area = pair_points(run, pair)
        rec["points"] = pts
        rec["selection"] = select_positions(pts, coherent=coh)
        sel = rec["selection"]
        if pair == "B6":                                           # 덧붙임 5 ③ — §10 고르기 (최대 · 평균형 · 최소) 는 D 위치 (§10 D_위치) 가 아니다
            sel["D_stage"] = f"{B6_STAGE} — §10 고르기는 U 대조 (두께 · G12) 에만 · D 위치 아님"
        if sel.get("n_valid"):
            reg = sel["pick_mean_type"]
            for tag, tol, ids in (("thick", THICK_LABEL_J, (f"thick__{pair}__A", f"thick__{pair}__B", f"thick__{pair}__bound")),
                                  ("g11", G11_TOL_J, ("g11__E1__A", "g11__E1__B", "g11__E1__bound"))):
                if tag == "g11" and pair != "E1":
                    continue
                if all(os.path.isfile(_jpath(run, i, "job.json")) for i in ids):
                    ar = json.load(open(_jpath(run, ids[2], "job.json"), encoding="utf-8"))["meta"]["area_A2"]
                    w = w_triplet(run, ids[0], ids[1], ids[2], ar)
                    W0 = pts[reg]["W_J_m2"]
                    if w["W_J_m2"] is not None and W0 is not None:
                        d = w["W_J_m2"] - W0
                        w["label"] = None if abs(d) <= tol else (f"두께 민감 (+Δ_U {d:+.3f})" if tag == "thick" else f"SE 2 층 모형 (4 층 대비 {d:+.3f})")
                    rec[tag] = w
            if pair == "B6" and all(os.path.isfile(_jpath(run, i, "job.json")) for i in ("g12__B6__A2", "g12__B6__B2")):
                w2 = w_triplet(run, "g12__B6__A2", "g12__B6__B2", f"B6__{reg}", area)
                if w2["W_J_m2"] is not None and pts[reg]["W_J_m2"] is not None:
                    w2["label"] = "다른 면이 더 약할 수 있다 (UMA)" if w2["W_J_m2"] < pts[reg]["W_J_m2"] - G12_TOL_J else None
                rec["g12_plane_ii"] = w2
        facet = rec["geometry"].get("facet")
        if facet:
            gs = None
            key = f"gamstr__{pair}" if pair != "B7rev" else None
            if key and job_done(run, key) and g0(run, key)[0]:
                m = json.load(open(_jpath(run, key, "job.json"), encoding="utf-8"))["meta"]
                eb = sp[m["poisson_key"]]["E_bulk_per_atom_eV"]
                gs = (_E(run, key) - m["N"] * eb) / (2 * m["area_A2"]) * EV_A2_J
            gl = res["gamma"].get(facet, {})
            g_un = gl["gamma_J_m2"][str(gl["N_conv"] or max(GAMMA_N[facet]))] if gl.get("status") == "OK" else None
            gp = gs if gs is not None else g_un
            Wm = sel.get("mean") if sel.get("n_valid") else None
            Wmx = (rec["points"][sel["pick_max"]]["W_J_m2"] if sel.get("n_valid") else None)
            Wrep = Wmx if coh else Wm
            rec["gamma_pair"] = {"strained_same_F_J_m2": gs, "unstrained_same_facet_J_m2": g_un, "min_unstrained_J_m2": gmin,
                                 "used": "변형본" if gs is not None else "무변형 (변형본 없음)"}
            rec["judgement_U"] = {"W_rep_J_m2": Wrep, "W_rep_rule": "정합 쌍 = 최대 W · 부정합 = 9 점 평균 (§10 · U 표지)",
                                  "theta_eff_deg": theta_eff(Wrep, gp), "W_gt_gamma": None if (Wrep is None or gp is None) else Wrep > gp,
                                  "W_over_2gamma": None if (Wrep is None or gp is None) else Wrep / (2 * gp),
                                  "theta_eff_deg_gamma_min": theta_eff(Wrep, gmin)}
        res["pairs"][pair] = rec
    return res


# ─────────────────────────────── selftest ───────────────────────────────
PREREG_TEXT_CHECKS = (   # (이 코드 값, 사전등록 본문에 있어야 하는 문구) — 문턱 상수 ↔ 사전등록 값 대조 (§14)
    (FMAX == 0.02 and MAX_STEPS == 3000, "fmax 0.02 eV/Å · 최대 3000 스텝"),
    (VAC_A == 15.0 and MARGIN_A == 1.0, "진공 15 Å + 여유 1 Å"),
    (B1_D_SCAN[0] == 1.4 and B1_D_SCAN[-1] == 3.6 and len(B1_D_SCAN) == 12, "d = 1.4–3.6 Å 0.2 Å 간격 12 점"),
    (G5_SPREAD == 0.15, "(max − min)/|평균| > 0.15"),
    (G7_DISP_A == 0.8 and G7_ANION_WIN_A == 1.0, "Li 판 원자 최대 변위 < 0.8 Å"),
    (G7_ANION_WIN_A == 1.0, "1.0 Å 안 원자들의 평균 z"),
    (G9_GAMMA_TOL == 0.01 and G9_FIT_N == 4, "|γ(N) − γ(N+2)| ≤ 0.01 J/m² 인 가장 작은 N"),
    (G9_FIT_N == 4, "가장 큰 N 넷"),
    (THICK_LABEL_J == 0.02, "|W_U(두꺼운) − W_U(D 모형)| > 0.02 J/m²"),
    (G10_CH_MAX == 1.25 and G10_HLI_MIN == 1.8 and G10_CC_MAX == 1.6, "C–H ≤ 1.25 Å · H 와 금속 Li 거리 ≥ 1.8 Å"),
    (G10_CC_MAX == 1.6, "C–C ≤ 1.6 Å"),
    (G11_TOL_J == 0.05, "|W_U(4층) − W_U(2층)| > 0.05 J/m²"),
    (G12_TOL_J == 0.02, "W_U(ii) < W_U(i) − 0.02 J/m²"),
    (SLIP_A == 0.2, "0.2 Å 를 넘으면 그 점에 '미끄러짐'"),
    (FIX_TOL_A == 1e-4, "고정 원자 이동 ≤ 1e-4 Å"),
    (POISSON_PTS[0] == -0.03 and len(POISSON_PTS) == 7, "고정셀 점 7 개 (±3 %)"),
    (EOS_V_PTS[-1] == 0.06 and len(EOS_V_PTS) == 7, "부피 ±6 % 7 점"),
    (LI3P_PTS[-1] == 0.02 and len(LI3P_PTS) == 5, "a · c 각 ±2 % 5×5"),
    (K_SPACING == 0.20, "ceil(|b_i| / 0.20 Å⁻¹)"),
    (D0 == {"Li-S": 2.6, "Li-Cl": 2.6, "Li-P": 2.6, "Li-C": 2.4, "Li-adLi": 2.6, "Li-Ag": 2.7, "Li-Li": 2.43}, "Li–S 2.6 · Li–Cl 2.6 · Li–P 2.6 · Li–C 2.4 (흡착 Li 2.6) · Li–Ag 2.7 · Li–Li 2.43"),
    (LI_LAYERS == {"110": 5, "100": 7, "111": 11}, "\"Li(110)\": \"5 층"),
    (D0_E1_OPEN == 2.6 and D0_E2_SCAN == 2.3, "d₀ = 2.6 Å (E1) · 2.3 Å (E2)"),          # 덧붙임 1 ②
    (sum(B1L_A_SE.values()) == 46 and B1L_A_SE["Li"] == 20, "46 원자 Li₂₀P₄S₁₈Cl₄"),     # 덧붙임 1 ①
    (GAMMA_N["110"] == (5, 7, 9, 11, 13) and GAMMA_N["100"][-1] == 17 and GAMMA_N["111"][-1] == 25, "(110) 5–13 · (100) 7–17 · (111) 11–25 층"),
    (CH_A == 1.09, "C–H 1.09 Å 시작"),
    (REG_N == 3, "3×3 균일 격자"),
    (EPS_MAX == 3.0 and AREA_MAX == 6.0 and AREA_LABEL == 5.0, "|ε_i| ≤ 3.0 % · 면적 |ΔA/A₀| ≤ 6.0 % (5.0 % 넘으면"),
    # ── 덧붙임 2 (B8a Li₃Ag) — 상수 ↔ 덧붙임 문구 (⑦: 결속 · 결정 목록 · 문구 대조를 같은 커밋에서) ──
    (ADDENDUM2_KEY.startswith("⏩_덧붙임_2_B8a_Li3Ag_2026_12_01"), ADDENDUM2_KEY),
    ("D-2026-12-01-wad-agc-li-prereg-addendum2" in DECISIONS_REQUIRED, "결정 D-2026-12-01-wad-agc-li-prereg-addendum2"),
    (RULE_A_STRETCH_PCT == 1.0 and RULE_A_TOL_A == 0.3, "아핀 사상의 주 늘림 ≤ 1 % 이고 모든 원자가 bcc 자리에서 0.3 Å 안"),
    (COHERENT_PCT == 1.0, "§10 의 '≤ 1 %' 를 S0 DFT 격자 (bcc Li 와 Li₃Ag 바탕 bcc) 로 판정"),
    (REG_N == 3, "겹침 9 점 (bcc 이어짐 덧점 없음) · ≤ 1 % 면 정합 쌍 (W_D 최대 · 덧점)"),
    (B8A_PLANES == 4, "Li₃Ag 판 = 바탕 (110) 면 4 장"),
    (B8A_LI_LAYERS == 5 and B8A_D0 == 2.43, "Li(110) 5 층 · d₀ 2.43 Å (B8b 와 같은 Li–Li 시작값"),
    (len(EOS_V_PTS) == 7 and EOS_V_PTS[-1] == 0.06 and K_SPACING == 0.20 and S0B_DIR == "s0b",
     "Li₃Ag 원시 4 원자 · 고정셀 부피 ±6 % 7 점 · BM3 · k 0.20 규칙 · 같은 설정 · 도는 S0 (53 점) 는 건드리지 않고 따로 (s0b)"),
    (B8A_MATERIAL_ID == "mp-865875", "Li₃Ag 기하 보고 (mp-865875 · db/structures/li3ag_mp-865875_provenance.json)"),
)


def prereg_text_problems(txt):
    """PREREG_TEXT_CHECKS 가운데 지금 맞지 않는 것 (상수가 틀렸거나 문구가 본문에 없다) — selftest 와 음성 시험이 같은 함수."""
    return [phrase for ok, phrase in PREREG_TEXT_CHECKS if not (ok and phrase in txt)]


ADDENDUM4_TEXT_CHECKS = (   # (이 코드 값, 덧붙임 4 본문에 있어야 하는 문구) — 끝 · 한 칸 · 한계 · 라벨 · 폴더 · 꼴 ↔ 덧붙임 문구 (파일은 sha256 로도 결속)
    (RC_EDGE_V == 0.02, "(V₀ − V_min)/V_ref < 0.02 또는 (V_max − V₀)/V_ref < 0.02"),
    (RC_EDGE_LI3P == 0.01, "어느 성분이든 |값| > 0.01"),
    (RC_STEP_V == 0.02, "그 끝 쪽으로 한 칸 (부피 2 %) 더"),
    (RC_STEP_LI3P == 0.01, "끝 쪽으로 한 칸 (1 %) 더"),
    (RC_LIM_V == 0.18 and RC_LIM_LI3P == 0.06, "입방 |V_c/V_ref − 1| ≤ 0.18 · Li₃P |Δa/a₀| ≤ 0.06 · |Δc/c₀| ≤ 0.06"),
    (RC_LABEL_LIMIT == "S0 창 이동 한계", "라벨 'S0 창 이동 한계'"),
    (RC_LABEL_FAIL == "S0 FAIL", "'S0 FAIL' 라벨"),
    (RC_KIND == {"s0": "s0r", "s0b": "s0br"}, "폴더 s0br"),
    (len(EOS_V_PTS) == 7 and EOS_V_PTS[-1] == 0.06 and len(LI3P_PTS) == 5 and LI3P_PTS[-1] == 0.02, "입방 부피 ±6 % 7 점 (2 % 간격) · Li₃P a · c ±2 % 5×5 (1 % 간격)"),
    (K_SPACING == 0.20, "k = 같은 0.20 규칙을 새 가운데 셀에"),
)


def addendum4_text_problems(txt):
    """ADDENDUM4_TEXT_CHECKS 가운데 지금 맞지 않는 것 — selftest 와 음성 시험이 같은 함수."""
    return [phrase for ok, phrase in ADDENDUM4_TEXT_CHECKS if not (ok and phrase in txt)]


ADDENDUM5_TEXT_CHECKS = (   # (이 코드 값, 덧붙임 5 본문에 있어야 하는 문구) — 표 · 판 · 라벨 · 큐 순서 ↔ 덧붙임 문구 (파일은 sha256 로도 결속)
    (B4_PLANES == 6 and PICK["B4"][0] == {"Li": 6, "Cl": 6} and PICK["B4"][2:] == ("110", 5, 2.6, 16) and THICK_UNITS["B4"] == B4_PLANES and PAIR_D0["B4"] == 2.6,
     "판 = LiCl(110) 6 층 (사전등록 §3 대체 행과 같은 층 수) · Li(110) 5 층 · d₀ 2.6 Å (사전등록 B4 그대로) · 상대 지수 상한 16 (사전등록 B4 그대로)"),
    (np.allclose(partner_lattice("B4", {"a_LiCl": 5.0}), rect(5.0, 5.0 / math.sqrt(2))) and LICL110[0] == (1, 1, 0) and abs(licl110_d(5.0) - 5.0 / (2 * math.sqrt(2))) < 1e-15,
     "상대 = LiCl(110) (암염 (110) 면 · 면 격자 a × a/√2 직사각"),
    (B4_LABEL == "LiCl(110) — LiCl(100) 아님", "라벨 'LiCl(110) — LiCl(100) 아님'"),
    (all("B5ctl" not in T for T in (PICK, PAIRS_U, THICK_PAIRS, THICK_UNITS, PAIR_D0)) and "B5ctl" in PICK_PREREG, "뺀다 — 계획 · 잡 · 표에서 계산하지 않고"),
    (B5CTL_LABEL == "맞춤 없음 (S0 격자 · 덧붙임 5 ②)", "'맞춤 없음 (S0 격자 · 덧붙임 5)' 라벨만 남긴다"),
    (B5CTL_LIMIT == "B5 의 Li 면 (110) 선택이 면 대조로 확인되지 않는다", "B5ctl 이 빠져 B5 의 Li 면 선택 (110) 이 면 대조로 확인되지 않는다"),
    (PICK["B6"][5] == 20 and PICK_PREREG["B6"][5] == 10 and PICK["B6"][:5] == PICK_PREREG["B6"][:5], "상대 지수 상한 10 → 20 (같은 함수 · 같은 고르기 · 나머지 PICK 값 그대로)"),
    (B6_STAGE.startswith("U 단계만 (DFT 검증 없음"), "'U 단계만 (DFT 검증 없음)' (덧붙임 3 ② 라벨 · V · D 단계 잡을 만들지 않는다)"),
    (_queue_key({"id": "B6__A", "phase": "P1"}) > _queue_key({"id": "thick__B8a__A", "phase": "P5"}) > _queue_key({"id": "B5__r00", "phase": "P5"}),
     "큐 순서는 **맨 뒤** (B8a 를 포함한 다른 모든 쌍의 준비된 잡 뒤"),
    (PICK["E2"][2:] == ("100", 7, 2.3, 4) and PICK["E2"][:2] == PICK_PREREG["E2"][:2] and LI_LAYERS["100"] == 7 and PAIR_D0["E2"] == 2.3,
     "Li 면 (110) → (100) · Li 층 수는 (100) 관례 7 (B1 · B2 와 같다) · d₀ 2.3 Å · 상대 지수 상한 4 (사전등록 E2 그대로)"),
    (E2_LABEL == "Li(100) — 다른 쌍은 Li(110)", "라벨 'Li(100) — 다른 쌍은 Li(110)' (B1 과 같은 표지)"),
    (all(PICK[k] == PICK_PREREG[k] for k in ("B1", "B2", "B3", "B5", "B7")), "B1 · B2 · B3 · B5 · B7 은 §3 규칙대로 새 셀을 쓴다"),
    (EPS_MAX == 3.0 and AREA_MAX == 6.0 and AREA_LABEL == 5.0, "G6 문턱 (3.0 % · 6.0 % · 5 % 넘으면 면적 라벨)"),
    (A5_LINE.endswith("의 사전등록 짝 맞춤이 없어 덧붙임 5 로 바꿨다"), "네 쌍의 사전등록 짝 맞춤이 없어 덧붙임 5 로 바꿨다"),
)


def addendum5_text_problems(txt):
    """ADDENDUM5_TEXT_CHECKS 가운데 지금 맞지 않는 것 — selftest 와 음성 시험이 같은 함수."""
    return [phrase for ok, phrase in ADDENDUM5_TEXT_CHECKS if not (ok and phrase in txt)]


def _fake_s0_out(path, E_eV, V_A3):
    E_ry = E_eV / 13.605693122994
    open(path, "w").write(f"     unit-cell volume = {V_A3 / 0.148184711:.4f} (a.u.)^3\n!    total energy              = {E_ry:.10f} Ry\n"
                          "     convergence has been achieved in  10 iterations\n     Forces acting on atoms (cartesian axes, Ry/au):\n"
                          "     total   stress  (Ry/bohr**3)                   (kbar)     P=       0.10\n"
                          "     bfgs converged in   1 scf cycles and   0 bfgs steps\n\n     JOB DONE.\n")


def _poscar_text(at):
    import io
    from ase.io import write
    b = io.StringIO(); write(b, at, format="vasp", direct=True); return b.getvalue()


def _synth_done(run, jid, E, relaxed=None, **kw):
    """합성 원자료 (시험 전용) — relax 는 start 를 그대로 (또는 relaxed) 이완본으로 · sp 는 rows."""
    from ase.io import write, read
    sp = json.load(open(_jpath(run, jid, "job.json"), encoding="utf-8"))
    out = _jpath(run, jid)
    if sp["kind"] == "relax":
        a = relaxed if relaxed is not None else read(os.path.join(out, "start.extxyz"))
        a.set_pbc((True, True, False)); write(os.path.join(out, "relaxed.extxyz"), a)
        raw = {"job": jid, "kind": "relax", "converged_fmax": True, "fmax_free_final_eV_A": 0.01, "steps_taken": 50, "fixed_disp_max_A": 0.0,
               "lateral_inplane_disp_max_A": 0.0, "relaxed_sha256": _sha(os.path.join(out, "relaxed.extxyz")), "E_final_eV": float(E), "E_ATM_eV": None}
    else:
        raw = {"job": jid, "kind": sp["kind"], "rows": [{"E_eV": float(e), "forces_eV_A": np.zeros((sp["n_atoms"], 3)).tolist()} for e in E]}
    raw.update(kw)
    _jdump(raw, os.path.join(out, "raw_result.json"))


def _selftest(quick=False):
    import contextlib
    import io
    import re
    import shutil
    import tempfile
    from collections import Counter
    from ase.io import read, write
    n_ok = n_bad = 0

    def ck(name, cond, info=""):
        nonlocal n_ok, n_bad
        if cond:
            n_ok += 1
        else:
            n_bad += 1
            print(f"  ✗ {name} {str(info)[:300]}")
    # ① 사전등록 결속 · 문턱 상수 ↔ 본문
    ck("사전등록 sha256 = 결속 판", check_prereg() == PREREG_SHA256)
    txt = open(os.path.join(REPO, PREREG), encoding="utf-8").read()
    for ok, phrase in PREREG_TEXT_CHECKS:
        ck(f"상수 ↔ 사전등록 문구 '{phrase[:40]}'", ok and phrase in txt, phrase)
    st = decision_states(DECISIONS_REQUIRED + (EXCEPTION_ID,))
    ck("결정 다섯 (사전등록 · 개정 3 · 덧붙임 1 · 덧붙임 2 · 공존 예외) 이 원장에서 active", all(v == "active" for v in st.values()) and len(st) == 5, st)
    with tempfile.TemporaryDirectory() as T:
        os.makedirs(os.path.join(T, "db", "properties")); os.makedirs(os.path.join(T, "db", "governance"))
        open(os.path.join(T, PREREG), "w", encoding="utf-8").write(txt.replace("0.15", "0.16", 1))
        try:
            check_prereg(T); bad = False
        except SlabError as e:
            bad = "sha256" in str(e)
        ck("⛔음성 사전등록 한 글자 바뀜 (0.15 → 0.16) → 거부", bad)
    bad_txt = txt.replace("Li₃Ag 판 = 바탕 (110) 면 4 장", "Li₃Ag 판 = 바탕 (110) 면 5 장")
    ck("⛔음성 문구 대조: 덧붙임 2 의 '면 4 장' 이 '면 5 장' 이면 그 대조만 빨강 (상수 ↔ 본문)", prereg_text_problems(txt) == []
       and prereg_text_problems(bad_txt) == ["Li₃Ag 판 = 바탕 (110) 면 4 장"], prereg_text_problems(bad_txt))
    _KNOB = r"^ *(ecutwfc|ecutrho|occupations|smearing|degauss|nosym|conv_thr|mixing_mode|mixing_beta|electron_maxstep|diagonalization|nspin) *="

    def runner_key(path):    # run_force_check_scf.sh _settings_key 그대로 (grep · 공백 지움 · sort · md5 앞 8) — kgy S0 실측 key 588427be
        ls = sorted(x.replace(" ", "").replace("\t", "") for x in open(path, encoding="utf-8").read().splitlines() if re.match(_KNOB, x))
        return hashlib.md5(("\n".join(ls) + "\n").encode()).hexdigest()[:8]
    # ② 맞춤 = 사전등록 §3 표 (잠정 격자 · PICK_PREREG) · 덧붙임 5 판 (PICK) · 시험 격자 · 음성
    L0 = load_lattice(allow_provisional=True)
    rows = match_table(L0, table="prereg")
    ck("맞춤: 사전등록 §3 표 9 쌍 재현 (셀 · HNF · 주 변형 · Λ · 면적 · 얼린 표 PICK_PREREG)", compare_prereg_table(rows) == {}, compare_prereg_table(rows))
    alt = prereg_b4alt_row()
    r5 = match_table(L0)
    rB4 = r5["B4"]
    gB4 = pair_geometry("B4", L0)
    AB4, mB4, _k = partner_slab("B4", gB4, L0)
    BB4, _ = li_side("B4", gB4, L0, None)
    ck("덧붙임 5 ① B4 (잠정 격자) = 사전등록 §3 '대체 LiCl(110) | Li(110)' 행 (파일에서) — 셀 · 73.6 Å² · 지수 4 · HNF · Li 층당 9 · −0.875 % 등방 · 면적 · Λ · 원자 93 (6 층 48 + 5 층 45)",
       np.abs(np.array(rB4["cell_A"]) - np.array(alt["셀_Å"])).max() < 2e-3 and abs(rB4["area_A2"] - alt["넓이_Å²"]) < 2e-3 and rB4["partner_index"] == alt["상대_지수"]
       and rB4["HNF_partner"] == alt["HNF_상대"] and rB4["Li_per_layer"] == alt["Li_층당"] and rB4["HNF_Li"] == alt["HNF_Li"]
       and np.abs(np.array(rB4["eps_Li_principal_pct"]) - np.array(alt["Li_변형_%"])).max() < 2e-3 and abs(rB4["area_strain_pct"] - alt["면적_%"]) < 2e-3
       and np.abs(np.array(rB4["Lambda_A"]) - np.array(alt["Λ_Å"])).max() < 2e-3 and abs(rB4["Lambda_area_A2"] - alt["Λ_넓이_Å²"]) < 2e-3
       and (len(AB4), len(BB4)) == (48, 45) and len(AB4) + len(BB4) == int(alt["원자"].split()[0]) == 93 and abs(alt["넓이_Å²"] - 73.6) < 0.05, (rB4, len(AB4), len(BB4)))
    ck("덧붙임 5 판 (잠정 격자): 같은 면이 남은 쌍 (B1 · B2 · B3 · B5 · B6 상한 20 · B7) + B4 대체 행 = 사전등록 표 그대로 · E2 Li(100) 맞춤 없음 · B5ctl 은 '계획 밖' 라벨 줄",
       compare_prereg_table(r5, want_table=prereg_table_for("a5")) == {} and r5["E2"].get("match", 0) is None and "맞춤이 없다" in r5["E2"]["why"]
       and r5["B5ctl"] == {"match": None, "label": f"{B5CTL_LABEL} — 계획 밖", "prereg_pair": A5_PREREG_PAIR["B5ctl"]}
       and all(r5[k]["prereg_pair"] == A5_PREREG_PAIR[k] for k in ("B4", "B6", "E2")) and set(r5) == set(PICK) | {"B5ctl"}
       and set(prereg_table_for("a5")) == {"B1", "B2", "B3", "B4", "B5", "B6", "B7"} and prereg_table_for("a5")["B4"]["cell_A"] == alt["셀_Å"],
       compare_prereg_table(r5, want_table=prereg_table_for("a5")))
    LT = s0dir_lattice()
    gT, badT = {}, {}
    for p_ in PAIRS_U:
        try:
            gT[p_] = pair_geometry(p_, LT)
        except SlabError as e:
            badT[p_] = str(e)[:80]
    rT = match_table(LT, table="prereg")
    ck("시험 격자 (S0 원형 × 첫 판 극소 방향): 계획용 쌍 12 전부 맞는다 · 사전등록 짝 넷 (B4 · B5ctl · B6 · E2) 맞춤 없음 · 나머지 다섯 맞춤 (gabia 블록 2 ③ 꼴)",
       not badT and len(gT) == 12 and {k for k, v in rT.items() if not v.get("cell_A")} == {"B4", "B5ctl", "B6", "E2"}
       and {k for k, v in rT.items() if v.get("cell_A")} == {"B1", "B2", "B3", "B5", "B7"}, (badT, {k: bool(v.get("cell_A")) for k, v in rT.items()}))
    Lraw = dict(PROV); Lraw.update({k: PROV[k] * f for k, f in TEST_S0_DIR.items()})
    brk = []
    for p_ in ("B2", "B8b"):
        try:
            pair_geometry(p_, Lraw)
        except SlabError as e:
            brk.append((p_, "맞춤이 없다" in str(e) or "G6 거부" in str(e)))
    ck("시험 격자 기준: 배율을 잠정 격자 PROV 에 바로 걸면 B2 (맞춤 없음) · B8b (고정 4×2 셀 G6 거부) 가 깨진다 → 원형 (S0 기준 셀) 에 건다", brk == [("B2", True), ("B8b", True)], brk)
    try:
        pick_match("B1", dict(L0, a_Li=3.50)); bad = False
    except SlabError as e:
        bad = "맞춤이 없다" in str(e)
    ck("⛔음성 a_Li 3.50 → B1 Li(100) 3×3 −4.2 % → 맞춤 없음 (U1 갈래)", bad)
    try:
        load_lattice(None); bad = False
    except SlabError as e:
        bad = "S0" in str(e)
    ck("⛔음성 격자 파일 없이 계획 → 거부 (U 단계 = S0 격자)", bad)
    # ③ S0 입력 · 집계 (합성 출력)
    import build_aprime_s3 as B3
    from ase import Atoms
    a3 = Atoms("LiAgC", positions=[[0, 0, 0], [1.5, 1.5, 2.0], [0, 1.5, 4.0]], cell=[[3, 0, 0], [0, 3, 0], [0, 0, 20]], pbc=(True, True, False))
    hs = [hashlib.sha256(B3.qe_input(a3, "p", (3, 3, 1), "/x", **kw).encode()).hexdigest()[:16] for kw in ({}, {"calc": "relax", "fixed": [0], "lateral": [2]})]
    ck("qe_input 회귀: 기본 호출 출력 바이트 그대로 (smearing · tstress 인자 추가 전 sha)", hs == ["bbee24c78963bbb7", "0dafc9fb69e316d7"], hs)
    with tempfile.TemporaryDirectory() as T:
        plan = s0_inputs(os.path.join(T, "s0"), "/home/kgy/work/pseudo_wadu")
        ins = sorted(os.path.join(T, "s0", p["dir"], "scf.in") for ph in plan["phases"].values() for p in ph["points"])
        keyset = set()
        for p in ins:
            t = open(p).read()
            keyset.add(tuple(sorted(re.findall(r"^ *(ecutwfc|ecutrho|occupations|smearing|degauss|conv_thr|mixing_mode|mixing_beta|electron_maxstep|nspin) *=.*$", t, re.M))))
        knobs = "\n".join(sorted(set(re.findall(r"^ *(?:ecutwfc|ecutrho|occupations|smearing|degauss|conv_thr|mixing_mode|mixing_beta|electron_maxstep|nspin) *=.*$", open(ins[0]).read(), re.M))))
        ck("S0: 점 수 = 7 × 4 (Li · Li₂S · LiCl · Li₁₅Ag) + 25 (Li₃P) · 설정 균일 (실행기 화이트리스트)", len(ins) == 53 and len(keyset) == 1, (len(ins), len(keyset)))
        t0 = open(ins[0]).read()
        ck("S0: relax (이온만) · vc-relax 없음 · mv 0.01 · tstress · D3 2체 · 52/520", "calculation = 'relax'" in t0 and "vc-relax" not in "".join(open(p).read() for p in ins)
           and "smearing = 'mv'" in t0 and "degauss = 0.01" in t0 and "tstress = .true." in t0 and "dftd3_threebody = .false." in t0 and "ecutwfc = 52.0" in t0, knobs)
        ck("S0: bcc Li 원시 k = 13 13 13 (0.20 규칙) · Li₃P k = 9 9 5", plan["phases"]["Li_bcc"]["k"] == [13, 13, 13] and plan["phases"]["Li3P"]["k"] == [9, 9, 5],
           (plan["phases"]["Li_bcc"]["k"], plan["phases"]["Li3P"]["k"]))
        ck("S0: PP 다섯 sha256 가 build_aprime_s3.PP_SHA 와 같다", plan["pp_sha256"] == {f: B3.PP_SHA[f] for f in S0_PP})
        # 합성 출력: 입방 E(V) = 2 차 (극소 V* = 1.01 V_ref) · Li₃P E(a,c) 2 차 (극소 a*·c* 안)
        for name, ph in plan["phases"].items():
            Vr = abs(np.linalg.det(np.array(ph["ref_cell_A"])))
            for p in ph["points"]:
                if ph["kind"] == "volume_eos":
                    E = 0.5 * ((p["V_A3"] - 1.01 * Vr) / Vr) ** 2 * 50.0
                else:
                    A0 = np.array(ph["ref_cell_A"]); a = np.linalg.norm(A0[0]) * (1 + p["x"]); c = np.linalg.norm(A0[2]) * (1 + p["y"])
                    E = 3.0 * (a - 1.005 * np.linalg.norm(A0[0])) ** 2 + 1.0 * (c - 0.995 * np.linalg.norm(A0[2])) ** 2
                _fake_s0_out(os.path.join(T, "s0", p["dir"], "scf.out"), E, p["V_A3"])
        lat = s0_collect(os.path.join(T, "s0"))
        ok = all(v["gate"] == "PASS" for v in lat["phases"].values())
        aLi = lat["phases"]["Li_bcc"]["a_A"]
        ck("S0 집계 (합성): 다섯 상 PASS · bcc a = 3.43·1.01^(1/3) · Li₃P a·c 극소 복원", ok and abs(aLi - 3.43 * 1.01 ** (1 / 3)) < 2e-3
           and abs(lat["phases"]["Li3P"]["a_A"] / (4.2192739 * 1.005) - 1) < 1e-6, {k: v["gate"] for k, v in lat["phases"].items()})
        _jdump(lat, os.path.join(T, "lat.json"))
        L1 = load_lattice(os.path.join(T, "lat.json"))
        ck("격자 파일 → load_lattice (S0 출처 · sha)", L1["source"].startswith("S0") and L1["sha256"] == _sha(os.path.join(T, "lat.json")))
        ck("S0 입력 설정 키 = kgy S0 실측 588427be (실행기 화이트리스트 키)", runner_key(ins[-1]) == "588427be", runner_key(ins[-1]))
        # ③′ 격자 판 허용 목록 (덧붙임 2 · 잠금) — 지금 판 · 덧붙임 1 판 (도는 kgy S0) 만 받고 나머지는 거부
        OLD = "14bd1d4e2cac474f7436a2200fe1bdd3ba622b316531cf42fe09b8398bafc551"
        ck("격자 판: 지금 판 지문 → '지금 판'", L1["prereg_accept"] == "지금 판" and L1["prereg_sha256_of_s0"] == PREREG_SHA256, L1.get("prereg_accept"))
        _jdump(dict(lat, prereg_sha256=OLD), os.path.join(T, "lat14.json"))
        L14 = load_lattice(os.path.join(T, "lat14.json"))
        ck("격자 판: 덧붙임 1 판 (14bd1d4e · kgy S0) → 허용 목록으로 받는다 · 이유 기록 (지금 판 − 덧붙임 2 키 = 그 판 바이트)", "덧붙임 1 판" in L14["prereg_accept"]
           and L14["prereg_sha256_of_s0"] == OLD and prereg_version_ok(OLD, "s0") == PREREG_COMPAT[OLD]["why"], L14.get("prereg_accept"))
        for nm, sha_, kind_, word in (("목록 밖 옛 판 (70bc4909… 꼴)", "70bc4909" + "0" * 56, "s0", "허용 목록도 아니다"), ("지문 없음", None, "s0", "지문"),
                                      ("덧붙임 1 판을 s0b 기록으로", OLD, "s0b", "기록에만 허용")):
            try:
                prereg_version_ok(sha_, kind_); bad = False
            except SlabError as e:
                bad = word in str(e)
            ck(f"⛔음성 격자 판: {nm} → 거부", bad)
        for nm, lat_x in (("목록 밖 판", dict(lat, prereg_sha256="70bc4909" + "0" * 56)), ("지문 없는 파일", {k: v for k, v in lat.items() if k != "prereg_sha256"})):
            _jdump(lat_x, os.path.join(T, "lat_x.json"))
            try:
                load_lattice(os.path.join(T, "lat_x.json")); bad = False
            except SlabError as e:
                bad = "사전등록" in str(e)
            ck(f"⛔음성 load_lattice: {nm} 격자 → 거부 (조용히 옛 판을 받지 않는다)", bad)
        fake = "f" * 64
        for nm, ent in (("이유가 안 맞는 항목 (빼도 그 판이 안 나옴)", {"kinds": ("s0",), "keys_added": (ADDENDUM2_KEY,), "why": "x"}),
                        ("지금 판에 없는 키를 뺀다는 항목", {"kinds": ("s0",), "keys_added": ("없는 키",), "why": "x"})):
            try:
                prereg_version_ok(fake, "s0", compat={fake: ent}); bad = False
            except SlabError as e:
                bad = "허용 목록" in str(e)
            ck(f"⛔음성 허용 목록: {nm} → 거부", bad)
        bad_ph = dict(lat["phases"]); bad_ph["LiCl"] = dict(lat["phases"]["LiCl"], a_A=float("nan"))
        for nm, lat_x, word in (("schema 가 다른 파일", dict(lat, schema=SCHEMA_LAT_B), "schema"), ("유한하지 않은 격자 값 (LiCl a = nan)", dict(lat, phases=bad_ph), "유한한")):
            _jdump(lat_x, os.path.join(T, "lat_x.json"))
            try:
                load_lattice(os.path.join(T, "lat_x.json")); bad = False
            except SlabError as e:
                bad = word in str(e)
            ck(f"⛔음성 load_lattice: {nm} → 거부", bad)
        _G = globals()
        _ds = _G["decision_states"]
        _G["decision_states"] = lambda ids, repo=REPO: {i: ("proposed" if i.endswith("addendum2") else "active") for i in ids}
        try:
            try:
                check_decisions(); bad = False
            except SlabError as e:
                bad = "active" in str(e)
            try:
                make_plan(os.path.join(T, "run_dec"), None, allow_provisional=True); bad2 = False
            except SlabError as e:
                bad2 = "active" in str(e)
        finally:
            _G["decision_states"] = _ds
        ck("⛔음성 결정: 덧붙임 2 가 proposed 면 check_decisions · make_plan 이 거부 (계획을 안 만든다)", bad and bad2 and not os.path.exists(os.path.join(T, "run_dec", "plan.json")))
        p0 = plan["phases"]["Li_bcc"]["points"][0]
        _fake_s0_out(os.path.join(T, "s0", p0["dir"], "scf.out"), 99.0, p0["V_A3"])
        for p in plan["phases"]["Li_bcc"]["points"]:
            _fake_s0_out(os.path.join(T, "s0", p["dir"], "scf.out"), -p["V_A3"], p["V_A3"])          # 단조 → 극소가 범위 밖
        ck("⛔음성 S0: E(V) 단조 (극소 범위 밖) → FAIL", s0_collect(os.path.join(T, "s0"))["phases"]["Li_bcc"]["gate"] == "FAIL")
        os.remove(os.path.join(T, "s0", p0["dir"], "scf.out"))
        ck("⛔음성 S0: 점 하나 출력 없음 → INCOMPLETE", s0_collect(os.path.join(T, "s0"))["phases"]["Li_bcc"]["gate"] == "INCOMPLETE")
        open(os.path.join(T, "s0", p0["dir"], "scf.in"), "a").write("\n")
        ck("⛔음성 S0: scf.in 이 계획과 다르면 문제로 센다", any("계획과 다르다" in x for x in s0_collect(os.path.join(T, "s0"))["phases"]["Li_bcc"]["problems"]))
        bad_lat = dict(lat); bad_lat["phases"] = dict(lat["phases"]); bad_lat["phases"]["Li3P"] = dict(lat["phases"]["Li3P"], gate="FAIL")
        _jdump(bad_lat, os.path.join(T, "lat_bad.json"))
        try:
            load_lattice(os.path.join(T, "lat_bad.json")); bad = False
        except SlabError as e:
            bad = "PASS" in str(e)
        ck("⛔음성 격자 파일에 FAIL 상 → 그 격자로 안 만든다", bad)
        # ④ Li₃Ag 받기 (가짜 받기) · 보고
        from ase.build import bulk
        d03 = bulk("Ag", "fcc", a=6.6) + Atoms("Li3", scaled_positions=[[0.25, 0.25, 0.25], [0.5, 0.5, 0.5], [0.75, 0.75, 0.75]], cell=bulk("Ag", "fcc", a=6.6).cell)
        d03 = Atoms(["Ag", "Li", "Li", "Li"], scaled_positions=[[0, 0, 0], [0.25, 0.25, 0.25], [0.5, 0.5, 0.5], [0.75, 0.75, 0.75]], cell=bulk("Ag", "fcc", a=6.6).cell, pbc=True)
        doc = lambda mid, e, n, num=225, sym="Fm-3m", chk=225: {"material_id": mid, "formula_pretty": "Li3Ag", "energy_above_hull": e, "nsites": n,
                                                              "spacegroup_mp": {"symbol": sym, "number": num}, "spacegroup_check": {"symbol": sym, "number": chk},
                                                              "poscar": _poscar_text(d03), "prim_poscar": _poscar_text(d03)}
        fk = lambda f: ([doc("mp-zzz", 0.0, 16), doc("mp-aaa", 0.0, 4), doc("mp-bbb", 0.01, 4)], "2026.09.28")
        rec, pv = fetch_li3ag(os.path.join(T, "li3ag"), fetcher=fk)
        ck("Li₃Ag: hull 최소 → 같으면 원자 적은 쪽 (mp-aaa · 4) · 같은 hull 둘 기록 · 입방 · DB 판", rec["material_id"] == "mp-aaa" and rec["tie_at_min_hull"] == ["mp-aaa", "mp-zzz"]
           and rec["cubic"] and rec["database_version"] == "2026.09.28", rec)
        rp = li3ag_report(os.path.join(T, "li3ag"))
        ck("Li₃Ag 보고: D0₃ 꼴 → 규칙 (a) 한 격자 위 · bcc 계량 늘임 0 · fcc 늘임 큼 (질문 표지)", rp["rule_a_simple_lattice"] and rp["nearest_metric"]["bcc"]["max_principal_stretch_pct"] < 0.01
           and rp["nearest_metric"]["fcc"]["max_principal_stretch_pct"] > 5, rp.get("nearest_metric"))
        LIDIR = os.path.join(REPO, "db", "structures")
        s0b = s0b_inputs(os.path.join(T, "s0b"), "/home/kgy/work/pseudo_wadu", LIDIR)
        sb_in = sorted(os.path.join(T, "s0b", p["dir"], "scf.in") for p in s0b["phases"]["Li3Ag"]["points"])
        ck("S0: Li₃Ag 가 입방이면 7 점 더 (Fm-3m) — 덧붙임 2 ④ 로 따로 s0b (원시 4 원자 · 부피 ±6 % · 같은 함수)", list(s0b["phases"]) == ["Li3Ag"]
           and len(sb_in) == 7 and s0b["phases"]["Li3Ag"]["n_atoms"] == 4 and s0b["schema"] == SCHEMA_S0B and s0b["prereg_sha256"] == PREREG_SHA256)
        tb0 = open(sb_in[0]).read()
        ck("S0b 설정 = S0 설정 (실행기 키 588427be · relax · tstress · mv 0.01 · D3 2체 · 52/520 · k 0.20 규칙 9 9 9 · PP 같은 sha)",
           runner_key(sb_in[0]) == runner_key(ins[-1]) == "588427be" and "calculation = 'relax'" in tb0 and "tstress = .true." in tb0 and "dftd3_threebody = .false." in tb0
           and s0b["phases"]["Li3Ag"]["k"] == list(kgrid(np.array(s0b["phases"]["Li3Ag"]["ref_cell_A"]))) == [9, 9, 9] and s0b["pp_sha256"] == plan["pp_sha256"]
           and s0b["settings"] == plan["settings"], (runner_key(sb_in[0]), s0b["phases"]["Li3Ag"]["k"]))
        for nm, call, word in (("S0 (53 점) 에 Li₃Ag 를 넣기", lambda: s0_inputs(os.path.join(T, "s0x"), "/x", li3ag_dir=LIDIR), "s0b"),
                               ("덧붙임 2 구조가 아닌 Li₃Ag (가짜 mp-aaa)", lambda: s0b_inputs(os.path.join(T, "y", "s0b"), "/x", os.path.join(T, "li3ag")), "mp-865875"),
                               ("폴더 이름이 s0b 가 아님", lambda: s0b_inputs(os.path.join(T, "s0bx"), "/x", LIDIR), "'s0b'"),
                               ("이미 있는 s0b 를 다시", lambda: s0b_inputs(os.path.join(T, "s0b"), "/x", LIDIR), "덮지 않는다")):
            try:
                call(); bad = False
            except SlabError as e:
                bad = word in str(e)
            ck(f"⛔음성 S0b: {nm} → 거부", bad)
        phb = s0b["phases"]["Li3Ag"]; Vb = abs(np.linalg.det(np.array(phb["ref_cell_A"])))
        for p in phb["points"]:
            _fake_s0_out(os.path.join(T, "s0b", p["dir"], "scf.out"), 0.5 * ((p["V_A3"] - 1.01 * Vb) / Vb) ** 2 * 50.0, p["V_A3"])
        slat = s0_collect(os.path.join(T, "s0b"), "s0b")
        ck("S0b 집계 (합성): Li₃Ag PASS · 바탕 a = 3.20195·1.01^(1/3) · s0b schema · 구조 기록 (mp-865875 · prim sha)", slat["schema"] == SCHEMA_LAT_B
           and slat["phases"]["Li3Ag"]["gate"] == "PASS" and abs(slat["phases"]["Li3Ag"]["a_bcc_A"] - 3.20195 * 1.01 ** (1 / 3)) < 2e-3
           and slat["li3ag"]["material_id"] == B8A_MATERIAL_ID and slat["li3ag"]["prim_sha256"] == B8A_PRIM_SHA256, slat["phases"]["Li3Ag"].get("gate"))
        _jdump(slat, os.path.join(T, "s0b_lattice.json"))
        S8 = load_s0b_lattice(os.path.join(T, "s0b_lattice.json"))
        ck("load_s0b_lattice: 지금 판 · PASS · a · 배율 · 구조", S8["prereg_accept"] == "지금 판" and abs(S8["a_Li3Ag_bcc"] - slat["phases"]["Li3Ag"]["a_bcc_A"]) < 1e-12)
        for nm, d_, word in (("S0 다섯 상 파일을 S0b 로", lat, "schema"), ("Li₃Ag 게이트 FAIL", dict(slat, phases={"Li3Ag": dict(slat["phases"]["Li3Ag"], gate="FAIL")}), "PASS"),
                             ("덧붙임 1 판 지문", dict(slat, prereg_sha256=OLD), "기록에만 허용"),
                             ("다른 구조 기록", dict(slat, li3ag=dict(slat["li3ag"], material_id="mp-aaa")), "덧붙임 2")):
            _jdump(d_, os.path.join(T, "s0b_x.json"))
            try:
                load_s0b_lattice(os.path.join(T, "s0b_x.json")); bad = False
            except SlabError as e:
                bad = word in str(e)
            ck(f"⛔음성 load_s0b_lattice: {nm} → 거부", bad)
        _jdump(dict(slat, phases={"Li3Ag": dict(slat["phases"]["Li3Ag"], a_bcc_A=float("nan"))}), os.path.join(T, "s0b_x.json"))
        try:
            load_s0b_lattice(os.path.join(T, "s0b_x.json")); bad = False
        except SlabError as e:
            bad = "유한한" in str(e)
        ck("⛔음성 load_s0b_lattice: a = nan → 거부", bad)
        pv8 = load_li3ag(LIDIR)
        try:
            b8a_structure_check(dict(pv8, cubic=False)); bad = False
        except SlabError as e:
            bad = "입방" in str(e)
        ck("덧붙임 2 구조 검사: 받은 Li₃Ag 통과 · ⛔음성 입방이 아니면 거부 (§8 '입방이면')", b8a_structure_check(pv8) and bad)
        _G = globals(); _ra0, _ds0 = _G["rule_a_bcc"], _G["decision_states"]
        for nm, patch, word in (("규칙 (a) 불통과", ("rule_a_bcc", lambda at, **k: {"pass": False, "bcc_stretch_pct": 9.9, "max_dev_A": 0.0}), "규칙 (a)"),
                                ("덧붙임 2 결정 proposed", ("decision_states", lambda ids, repo=REPO: {i: "proposed" for i in ids}), "active")):
            _G[patch[0]] = patch[1]
            try:
                s0b_inputs(os.path.join(T, "z", "s0b"), "/x", LIDIR); bad = False
            except SlabError as e:
                bad = word in str(e)
            finally:
                _G["rule_a_bcc"], _G["decision_states"] = _ra0, _ds0
            ck(f"⛔음성 S0b: {nm} → 거부 · 입력 안 씀", bad and not os.path.exists(os.path.join(T, "z", "s0b", "s0b_plan.json")))
        open(os.path.join(T, "li3ag", rec["files"]["prim"]), "a").write("\n")
        try:
            load_li3ag(os.path.join(T, "li3ag")); bad = False
        except SlabError as e:
            bad = "sha256" in str(e)
        ck("⛔음성 Li₃Ag: 받은 파일을 손대면 거부", bad)
        try:
            fetch_li3ag(os.path.join(T, "x"), fetcher=lambda f: ([], None)); bad = False
        except SlabError as e:
            bad = "지어내지" in str(e)
        ck("⛔음성 Li₃Ag: MP 에 없음 → 거부 (지어내지 않는다)", bad)
        rec2, _ = fetch_li3ag(os.path.join(T, "li3ag2"), fetcher=lambda f: ([doc("mp-q", 0.0, 4, num=225, chk=221)], None))
        try:
            load_li3ag(os.path.join(T, "li3ag2")); bad = False
        except SlabError as e:
            bad = "공간군" in str(e)
        ck("⛔음성 Li₃Ag: MP 공간군 ≠ 우리 검사 → 기록 · 쓰지 않는다 (cubic False)", bad and not rec2["cubic"] and not rec2["spacegroup_agree"])
    # ⑤ 모형 (시험 격자 · 합성 포아송) — 쌍 · 위치 · 원자 수 · 진공 · 마스크 · 화학량론 · 대칭 (잠정 격자 PROV 에는 덧붙임 5 ④ E2 Li(100) 맞춤이 없다)
    with tempfile.TemporaryDirectory() as T:
        run = os.path.join(T, "run")
        try:
            make_plan(os.path.join(T, "run_prov"), None, allow_provisional=True); bad = False
        except SlabError as e:
            bad = "E2" in str(e) and "맞춤이 없다" in str(e)
        ck("⛔음성 계획: 잠정 격자 (PROV) 로는 덧붙임 5 ④ E2 Li(100) 맞춤이 없다 → 거부 · 계획 안 씀 (그래서 시험 계획은 시험 격자)", bad
           and not os.path.exists(os.path.join(T, "run_prov", "plan.json")))
        try:
            make_plan(os.path.join(T, "run_tl"), "x.json", allow_provisional=True, test_lattice=LT); bad = False
        except SlabError as e:
            bad = "시험에서만" in str(e)
        ck("⛔음성 계획: 시험 격자를 격자 파일과 같이 (또는 allow_provisional 없이) → 거부", bad)
        plan = make_plan(run, None, allow_provisional=True, test_lattice=LT)
        ck("계획: P0 잡 둘 · 쌍 12 (B5ctl 없음) · 포아송 키 11 (Li 10 + Ag 1 · E2 = Li100__E2)", len(all_jobs(run)) == 2 and len(plan["pairs"]) == 12 and len(plan["poisson"]) == 11
           and "B5ctl" not in plan["pairs"] and "Li100__E2" in plan["poisson"] and "Li110__E2" not in plan["poisson"] and plan["poisson"]["Li100__E2"]["facet"] == "100",
           sorted(plan["poisson"]))
        ck("계획 (덧붙임 5): 파일 · sha256 · 결정 · 한 줄 · B4 · E2 면 표지 · B6 'U 단계만' · not_in_plan (B5ctl 라벨 · 한계 · 사전등록 B4 LiCl(100)) · 옛 B4alt 없음",
           plan["addendum5"] == ADDENDUM5_FILE and plan["addendum5_sha256"] == ADDENDUM5_SHA256 and plan["addendum5_decision"] == ADDENDUM5_DECISION
           and plan["addendum5_line"] == A5_LINE and plan["pairs"]["B4"]["label_face"] == B4_LABEL and plan["pairs"]["E2"]["label_face"] == E2_LABEL
           and plan["pairs"]["E2"]["facet"] == "100" and plan["pairs"]["B6"]["stage"] == B6_STAGE and "stage" not in plan["pairs"]["B5"]
           and plan["not_in_plan"]["B5ctl"].startswith(f"{B5CTL_LABEL} — 계산하지 않는다") and B5CTL_LIMIT in plan["not_in_plan"]["B5ctl"]
           and "LiCl(100)" in plan["not_in_plan"]["B4_LiCl100"] and "B4alt" not in plan["not_in_plan"] and B4_LABEL in plan["pairs"]["B4"]["note"]
           and E2_LABEL in plan["pairs"]["E2"]["note"] and B6_STAGE in plan["pairs"]["B6"]["note"], {k: plan["pairs"][k].get("label_face") for k in ("B4", "E2")})
        try:
            make_plan(run, None, allow_provisional=True, test_lattice=LT); bad = False
        except SlabError as e:
            bad = "덮지" in str(e)
        ck("⛔음성 계획: 같은 RUN 에 두 번 → 거부", bad)
        ck("next_jobs: P0 둘만 (아직 모형 없음)", next_jobs(run) == ["P0__eos_Li15Ag", "P0__poisson"], next_jobs(run))
        sc = {k: {"lams": v["lams"], "E_per_atom_eV": [10 * (l - 1.0) ** 2 - 1.9 for l in v["lams"]]} for k, v in plan["poisson"].items()}
        _jdump({"job": "P0__poisson", "kind": "poisson", "scans": sc}, _jpath(run, "P0__poisson", "raw_result.json"))
        _synth_done(run, "P0__eos_Li15Ag", [0.0] * 7)
        t1 = time.time(); ready = next_jobs(run); tb = time.time() - t1
        js = {j["id"]: j for j in all_jobs(run)}
        cnt = {}
        for j in js.values():
            cnt[j["meta"].get("pair", "P0")] = cnt.get(j["meta"].get("pair", "P0"), 0) + 1
        want = {"B1s": 2, "B1l": 2, "B2": 11, "B3": 11, "B4": 11, "B5": 11, "B6": 11, "B7": 11, "B7rev": 11, "B8b": 12, "E1": 11, "E2": 11,
                "gam110": 5, "gam100": 6, "gam111": 8}
        ck(f"기본 모형: 쌍마다 잡 수 (고립 2 + 위치 9 · B8b +1 · B1 고립 2 · γ 사다리 19 · B5ctl 없음) · {tb:.0f} s", all(cnt.get(k) == v for k, v in want.items())
           and set(cnt) == set(want) | {"P0"}, cnt)
        nat = {p: js[f"{p}__r00"]["n_atoms"] for p in ("B2", "B3", "B4", "B5", "B6", "B7", "B8b", "E1", "E2")}
        nat.update({"B1s": js["B1s__A"]["n_atoms"] + js["B1s__B"]["n_atoms"], "B1l": js["B1l__A"]["n_atoms"] + js["B1l__B"]["n_atoms"]})
        want_n = {"B1s": 121, "B1l": 109, "B2": 204, "B3": 171, "B4": 93, "B5": 246, "B6": 469, "B7": 103, "B8b": 88, "E1": 178, "E2": 154}
        ck("원자 수 (시험 격자 · 판 수는 사전등록 §4 그대로 · B1 Li 바깥 109 = SE 46 + Li 63 — 덧붙임 1 ①) · B4 93 = LiCl(110) 48 + Li 45 · E2 154 = C 96 + H 16 + Li(100) 42 · "
           "B6 469 = C 288 + 흡착 16 + Li 165 (gabia 대안 훑기와 같은 원자 수)", nat == want_n, nat)
        aB4 = read(_jpath(run, "B4__A", "start.extxyz")); zB4 = np.round(aB4.get_positions()[:, 2], 4); syB4 = np.array(aB4.get_chemical_symbols())
        plB4 = sorted(set(zB4.tolist()))
        ck("B4 판 (덧붙임 5 ①): LiCl(110) 6 면 × (Li 4 · Cl 4) · 면 간격 d₁₁₀ = a/(2√2) · 두께 = PICK 두께 5·d₁₁₀ (b4_thick_A) · 면내 셀 = 맞춤 셀 · term 에 'LiCl(100) 아님'",
           len(plB4) == B4_PLANES == 6 and all(Counter(syB4[zB4 == z_].tolist()) == Counter({"Li": 4, "Cl": 4}) for z_ in plB4)
           and np.allclose(np.diff(plB4), licl110_d(LT["a_LiCl"]), atol=2e-4) and abs((max(plB4) - min(plB4)) - b4_thick_A(LT)) < 2e-4
           and abs(pick_row("B4", LT)[1] - b4_thick_A(LT)) < 1e-12 and np.abs(aB4.cell.array[:2, :2] - np.array(plan["pairs"]["B4"]["cell2_A"])).max() < 1e-9
           and B4_LABEL in js["B4__A"]["meta"]["partner"]["term"] and js["B4__A"]["meta"]["partner"]["units"] == 6, (len(plB4), np.round(np.diff(plB4), 4).tolist()))
        e2B = js["E2__B"]["meta"]
        ck("E2 (덧붙임 5 ④): Li(100) 7 층 × 6 (B 42) · 포아송 키 Li100__E2 · 계획 면 100", e2B["n_B"] == 42 and plan["pairs"]["E2"]["facet"] == "100"
           and len(set(np.round(read(_jpath(run, "E2__B", "start.extxyz")).get_positions()[:, 2], 3).tolist())) == 7, e2B["n_B"])
        vac = [js[k]["meta"]["box"]["vacuum_bound_A"] for k in js if js[k]["meta"].get("role") == "bound"]
        ck("붙은 상태 진공 ≥ 15 Å (G3 ①) · 모든 위치", vac and min(vac) >= 15.0, min(vac) if vac else None)
        mask_ok, sto_ok, near_ok = True, True, True
        for k, j in js.items():
            m = j["meta"]
            if m.get("role") == "bound":
                nA = m["n_A"]
                if any(i >= nA for i in m["fixed"]) or any(i < nA for i in m["lateral"]) or not m["fixed"] or not m["lateral"]:
                    mask_ok = False
                a = read(_jpath(run, k, "start.extxyz"))
                D = a.get_all_distances(mic=True); np.fill_diagonal(D, 9)
                if D.min() < 1.0:
                    near_ok = False
        ck("마스크: A 쪽만 고정 · B 쪽만 면내 고정 (붙은 상태 전부)", mask_ok)
        ck("붙은 상태: 원자 사이 최단 ≥ 1.0 Å (겹침 없음)", near_ok)
        from collections import Counter
        for p, f in (("B2", {"Li": 2, "S": 1}), ("B3", {"Li": 3, "P": 1}), ("B4", {"Li": 1, "Cl": 1})):
            a = read(_jpath(run, f"{p}__A", "start.extxyz")); c = Counter(a.get_chemical_symbols())
            r_ = {e: c[e] / n for e, n in f.items()}
            if len({round(v, 9) for v in r_.values()}) != 1:
                sto_ok = False
            z = a.get_positions()[:, 2]; zc = 0.5 * (z.min() + z.max())
            pat = sorted((round(abs(zz - zc), 3), s) for zz, s in zip(z, a.get_chemical_symbols()))
            if Counter(pat) != Counter(pat):
                sto_ok = False
            up = sorted((round(zz - zc, 3), s) for zz, s in zip(z, a.get_chemical_symbols()) if zz > zc + 1e-3)
            dn = sorted((round(zc - zz, 3), s) for zz, s in zip(z, a.get_chemical_symbols()) if zz < zc - 1e-3)
            if up != dn:
                sto_ok = False
        ck("산물 슬랩 (Li₂S · Li₃P · LiCl): 화학량론 · z 거울 (쌍극자 0 종단)", sto_ok)
        b8 = read(_jpath(run, "B8b__r00", "start.extxyz")); ag = [i for i, s in enumerate(b8.get_chemical_symbols()) if s == "Ag"]
        nA8 = js["B8b__r00"]["meta"]["n_A"]
        ck("B8b: Ag 3 / Li(Ag) 48 = 6.25 % · 계면층에 하나", len(ag) == 3 and nA8 == 48 and max(b8.get_positions()[ag, 2]) > b8.get_positions()[:nA8, 2].max() - 0.1)
        e2 = read(_jpath(run, "E2__A", "start.extxyz"))
        ck("E2 가장자리: C 96 · H 16 (원시 칸 × 4 · 덧붙임 5 ④) · 대칭 판 (양면 H)", Counter(e2.get_chemical_symbols()) == Counter({"C": 96, "H": 16}))
        b6 = read(_jpath(run, "B6__A", "start.extxyz"))
        ck("B6: 흡착 Li 16 = C 288 / 18 · 맨 위 (상한 20 · √3 셀 16)", Counter(b6.get_chemical_symbols()) == Counter({"C": 288, "Li": 16}) and all(
            s != "Li" or z > b6.get_positions()[:, 2].max() - 0.01 for s, z in zip(b6.get_chemical_symbols(), b6.get_positions()[:, 2])))
        ck("B1 Li 바깥 A = Li₂₀P₄S₁₈Cl₄ (전하 0 · se_sym_slab.build_slab n_layers=2)", Counter(read(_jpath(run, "B1l__A", "start.extxyz")).get_chemical_symbols()) == Counter(B1L_A_SE))
        ck("next_jobs: 다음 = P1 (고립 · γ) 먼저 · 값 없는 id 만", ready and all(js[r]["phase"] == "P1" for r in ready[:5]), ready[:5])
        i6 = [i for i, x in enumerate(ready) if _is_b6(x)]
        ck("큐 순서 (덧붙임 5 ③): B6 잡 (고립 둘) 은 준비된 다른 잡 (γ 사다리 P1 포함) 뒤 맨 끝", ready[-2:] == ["B6__A", "B6__B"] and i6 == [len(ready) - 2, len(ready) - 1], ready[-4:])
        vr = verify(run)
        ck("verify: 파일 sha · 기본 모형 다시 만들기 바이트 같음", not vr["mismatch"] and vr["rebuilt_compared"] > 100, vr)
        open(_jpath(run, "B3__r11", "start.extxyz"), "a").write("\n")
        ck("⛔음성 verify: 모형 하나 손대면 잡힌다", any("B3__r11" in x for x in verify(run)["mismatch"]))
        try:
            run_job(run, "B3__r11", calc_kind="lj", device="cpu"); bad = False
        except SlabError as e:
            bad = "손댄" in str(e)
        ck("⛔음성 run_job: 손댄 모형은 돌리지 않는다", bad)
        # ⑥ 잡 실행 (LJ 모의 · 작은 잡) — 화면에 값 없음 · 원자료 · 끝 표지
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = run_job(run, "gam110__N05", calc_kind="lj", device="cpu", progress_s=0.0)
        raw = load_raw(run, "gam110__N05")
        out_txt = buf.getvalue()
        ck("run_job (LJ): 끝 표지 · 원자료 에너지 · 화면에 값 없음 (진행 줄만)", job_done(run, "gam110__N05") and np.isfinite(raw["E_final_eV"])
           and f"{raw['E_final_eV']:.3f}" not in out_txt and "eV" not in out_txt and "▶ gam110__N05" in out_txt, out_txt[-300:])
        ck("status: 상 줄 · 값 없음", all("eV" not in x and "J/m" not in x for x in status(run)) and any(x.startswith("P1:") for x in status(run)))
        try:
            run_job(run, "gam110__N07", calc_kind="uma", d3="none"); bad = False
        except Exception as e:  # noqa: BLE001 — 계산기를 만들기 전에 SlabError 로 막혀야 한다 (다른 예외 = 막지 못한 것)
            bad = isinstance(e, SlabError) and "d3" in str(e).lower()
        ck("⛔음성 run_job: UMA + --d3 none → 거부", bad)
        gv = os.path.join(T, "gv"); fake = os.path.join(T, "fake-nvsmi")
        open(fake, "w").write(f"#!/bin/sh\ncat {gv}\n"); os.chmod(fake, 0o755); open(gv, "w").write("43000\n")
        env0 = {k: os.environ.get(k) for k in ("WAD_NVSMI", "WAD_GUARD_POLL")}
        os.environ.update({"WAD_NVSMI": fake, "WAD_GUARD_POLL": "0.1"})
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                rc4 = run_job(run, "gam110__N07", calc_kind="lj", device="cpu", gpu_start_max_mib=38000, gpu_wait_s=1)
        finally:
            for k, v in env0.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        ck("⛔음성 run_job 시작 문턱: 합계 43000 > 38000 → 종료 4 · 원자료 없음", rc4 == 4 and not job_done(run, "gam110__N07"))
        # ⑦ 합성 원자료로 파생 · 판독 (W 식 · G0 · G5 · §10 · 미끄러짐 · G7 · G10 · γ · θ)
        js = {j["id"]: j for j in all_jobs(run)}
        rng = np.random.default_rng(7)
        for jid, j in js.items():
            if j["phase"] not in ("P1", "P2"):                    # LJ 로 돈 gam110__N05 도 합성값으로 덮는다 (판독 시험용)
                continue
            m = j["meta"]
            if m.get("role") == "gamma":
                E = -1.9 * m["N"] + (0.6 if m["facet"] == "100" else 0.5) * m["area_A2"] / EV_A2_J * 2      # γ = 0.5 J/m² 정확히 ((100) 만 0.6 — E2 짝 면 시험)
            elif m.get("role") == "A":
                E = -100.0
            elif m.get("role") == "B":
                E = -50.0
            else:
                w = {"r00": 0.30, "r01": 0.31, "r02": 0.32, "r10": 0.33, "r11": 0.34, "r12": 0.35, "r20": 0.36, "r21": 0.37, "r22": 0.38, "bccx": 0.50}[m["registry"]]
                E = -150.0 - w * m["area_A2"] / EV_A2_J
            _synth_done(run, jid, E)
        pts, area = pair_points(run, "B3")
        ck("판독 W 식: W = (E_A + E_B − E_bound)/A × 16.0218 (합성 0.30–0.38 복원)", abs(pts["r00"]["W_J_m2"] - 0.30) < 1e-9 and abs(pts["r22"]["W_J_m2"] - 0.38) < 1e-9, pts["r00"])
        sel = select_positions(pts)
        ck("§10 · G5: 평균 0.34 · 최대 r22 · 평균형 r11 · 퍼짐 0.235 > 0.15 → 최소 r00 더함", abs(sel["mean"] - 0.34) < 1e-9 and sel["pick_max"] == "r22" and sel["pick_mean_type"] == "r11"
           and sel["G5_add_min"] and sel["pick_min"] == "r00", sel)
        sb = select_positions(pair_points(run, "B8b")[0], coherent=True)
        ck("정합 쌍 B8b: 최대 = bcc 이어짐 (0.50) · 평균은 9 점만", sb["pick_max"] == "bccx" and abs(sb["mean"] - 0.34) < 1e-9, sb)
        a = read(_jpath(run, "B3__r12", "relaxed.extxyz")); x = a.get_positions(); idx = js["B3__r12"]["meta"]["b_interface_idx"]; x[idx, 0] += 0.3; a.set_positions(x)
        _synth_done(run, "B3__r12", -150.0 - 0.35 * area / EV_A2_J, relaxed=a)
        ck("미끄러짐: B 계면층 면내 평균 0.3 Å > 0.2 → 라벨 (빼지 않는다)", pair_points(run, "B3")[0]["r12"]["label_slip"] == "미끄러짐")
        _synth_done(run, "B3__r10", -150.0, fixed_disp_max_A=2e-4)
        ck("⛔음성 G0: 고정 원자 2e-4 Å 이동 → 그 점 INCOMPLETE (세고 뺀다)", pair_points(run, "B3")[0]["r10"]["status"] == "INCOMPLETE")
        _synth_done(run, "B3__r10", -150.0, converged_fmax=False, fmax_free_final_eV_A=0.05)
        ck("⛔음성 G0: 미수렴 → INCOMPLETE", pair_points(run, "B3")[0]["r10"]["status"] == "INCOMPLETE")
        a = read(_jpath(run, "B1s__A", "relaxed.extxyz")); x = a.get_positions(); sy = a.get_chemical_symbols()
        iS = [i for i, s in enumerate(sy) if s == "S"]; x[iS[0], 2] += 3.0; a.set_positions(x)
        _synth_done(run, "E1__A", -100.0)
        a1 = read(_jpath(run, "E1__A", "relaxed.extxyz")); x1 = a1.get_positions(); sy1 = a1.get_chemical_symbols()
        pS = [i for i, s in enumerate(sy1) if s == "S"]; x1[pS[0], 2] += 3.0; a1.set_positions(x1)
        _synth_done(run, "E1__A", -100.0, relaxed=a1)
        ok_e1, why = g0(run, "E1__A")
        ck("⛔음성 G0 LPSCl: S 하나 3 Å 뗌 → PS₄ 깨짐 → INCOMPLETE", not ok_e1 and any("PS₄" in w for w in why), why)
        _synth_done(run, "E1__A", -100.0)
        e2b = read(_jpath(run, "E2__r00", "relaxed.extxyz")); x2 = e2b.get_positions(); s2 = e2b.get_chemical_symbols()
        iH = min((i for i, s in enumerate(s2) if s == "H"), key=lambda i: (x2[i, 2], i)); x2[iH, 2] -= 0.5; e2b.set_positions(x2)     # 바닥 H (C 아래) 를 더 아래로
        _synth_done(run, "E2__r00", -150.0, relaxed=e2b)
        ok_e2, why2 = g0(run, "E2__r00")
        ck("⛔음성 G10: C–H 1.59 Å → '가장자리 반응' INCOMPLETE", not ok_e2 and any("G10" in w for w in why2), why2)
        _synth_done(run, "E2__r00", -150.0 - 0.30 * js["E2__r00"]["meta"]["area_A2"] / EV_A2_J)          # 되돌림 (판독 시험용)
        gl = gamma_ladder(run, "110")
        ck("G9 ①: 합성 γ = 0.5 J/m² 복원 · 가장 작은 수렴 N = 5 · E_bulk 기울기 −1.9", gl["status"] == "OK" and abs(gl["gamma_J_m2"]["5"] - 0.5) < 1e-6 and gl["N_conv"] == 5
           and abs(gl["E_bulk_eV"] + 1.9) < 1e-9, gl)
        ck("θ_eff: W ≥ 2γ → 0° · W ≤ 0 → 180° · W = γ → 90°", theta_eff(1.0, 0.5) == 0.0 and theta_eff(-0.1, 0.5) == 180.0 and abs(theta_eff(0.5, 0.5) - 90.0) < 1e-9)
        # 파생: B1 강체 → Li 이완판 · 평균형 대조 · γ 변형본
        nj = next_jobs(run)
        js = {j["id"]: j for j in all_jobs(run)}
        ck("파생 P3: B1 강체 18 (위치 9 × 종단 2 · 점 12) · P5: 두께 대조 · G11 · G12 · γ 변형본", sum(1 for k in js if "__rigid_r" in k) == 18
           and all(len(js[k]["files"]) == 12 for k in js if "__rigid_r" in k) and "thick__B3__bound" in js and "g11__E1__bound" in js and "g12__B6__B2" in js
           and "gamstr__B3" in js, sorted(k for k in js if js[k]["phase"] == "P5")[:12])
        ck("파생 P5: 평균형 위치 = r11 (합성) 에서 두께 대조", js["thick__B3__bound"]["meta"]["registry"] == "r11")
        ck("두께 대조 B3: 상대 +2 단위 (샌드위치 5) · Li +4 층 (9) → 원자 = 5·32 + 9·15", js["thick__B3__bound"]["n_atoms"] == 5 * 32 + 9 * 15, js["thick__B3__bound"]["n_atoms"])
        ck("두께 대조 B4 (덧붙임 5 ①): LiCl(110) 6 + 2 = 8 면 (64) · Li(110) 5 + 4 = 9 층 (81) → 145 · 단위 = (110) 면", js["thick__B4__A"]["n_atoms"] == 8 * 8
           and js["thick__B4__B"]["n_atoms"] == 9 * 9 and js["thick__B4__bound"]["n_atoms"] == 145 and js["thick__B4__A"]["meta"]["partner"]["units"] == 8
           and THICK_UNITS["B4"] == B4_PLANES, (js["thick__B4__A"]["n_atoms"], js["thick__B4__bound"]["n_atoms"]))
        b6ids = {k for k in js if js[k]["meta"].get("pair") == "B6" or js[k]["meta"].get("base_pair") == "B6"}
        ck("_is_b6 = 실제 B6 잡 (메타 pair · base_pair = B6 — 고립 · 위치 9 · 두께 3 · G12 2 · 변형본 1) 과 정확히 같은 집합 · 다른 잡은 안 잡는다",
           {k for k in js if _is_b6(k)} == b6ids and len(b6ids) == 17, sorted({k for k in js if _is_b6(k)} ^ b6ids))
        g2m = js.get("gamstr__E2", {}).get("meta", {})
        ck("γLi 짝 (덧붙임 5 ④): gamstr__E2 = Li(100) 면 · 포아송 키 Li100__E2 · (100) 사다리 N_conv 7 에 묶임 · Li(110) 변형본 아님",
           g2m.get("facet") == "100" and g2m.get("poisson_key") == "Li100__E2" and js["gamstr__E2"]["deps"] == ["gam100__N07"] and g2m.get("N") == 7, g2m)
        spE = spacings(run, plan)["Li100__E2"]["E_bulk_per_atom_eV"]
        _synth_done(run, "gamstr__E2", g2m["N"] * spE + 2 * g2m["area_A2"] * 0.65 / EV_A2_J)          # 변형본 γ = 0.65 (E2 짝 면 시험)
        for k in [k for k in js if "__rigid_r" in k]:
            ds = np.array(B1_D_SCAN); _synth_done(run, k, list(5.0 * (ds - 2.4) ** 2 - 160.0))
        next_jobs(run)
        js = {j["id"]: j for j in all_jobs(run)}
        ck("파생 P4: Li 이완판 18 · 시작 d* = 2.4 (합성 포물선 꼭짓점)", sum(1 for k in js if "__lirelax_" in k) == 18
           and abs(js["B1s__lirelax_r11"]["meta"]["d_start_A"] - 2.4) < 1e-6, js.get("B1s__lirelax_r11", {}).get("meta", {}).get("d_start_A"))
        lid = "B1s__lirelax_r11"
        _synth_done(run, lid, -160.0 - 0.2)
        rp = b1_rigid_points(run, "B1s")
        ck("B1 강체 W = (E_A + E_B − E_min)/A · Li 이완판 G7 통과 (변위 0) · W_relax 있음", rp["r11"]["W_rigid_J_m2"] is not None and rp["r11"]["lirelax"]["G7"]
           and rp["r11"]["lirelax"]["W_relax_J_m2"] is not None
           and abs(rp["r11"]["W_rigid_J_m2"] - ((-100 - 50 + 160) / js[lid]["meta"]["area_A2"] * EV_A2_J)) < 1e-6, rp["r11"])
        a = read(_jpath(run, lid, "start.extxyz")); x = a.get_positions(); nA = js[lid]["meta"]["n_A"]; x[nA, 0] += 1.0; a.set_positions(x)
        _synth_done(run, lid, -160.2, relaxed=a)
        ck("⛔음성 G7: Li 원자 1.0 Å 이동 → '자발 반응' · Li 이완값 버림", (b1_rigid_points(run, "B1s")["r11"]["lirelax"]["label"] or "").startswith("자발 반응")
           and b1_rigid_points(run, "B1s")["r11"]["lirelax"]["W_relax_J_m2"] is None)
        _synth_done(run, "B1l__A", -100.0, converged_fmax=False, fmax_free_final_eV_A=0.5)
        ck("status: B1 고립 G0 실패 → '강체 훑기 막힘' 줄", any("B1l 강체 훑기 막힘" in x for x in status(run)), status(run)[-2:])
        _synth_done(run, "B1l__A", -100.0)
        res = readout(run)
        ck("판독: 12 쌍 (B5ctl 없음) · γ 세 면 · UMA 표지 · B3 θ (γ 변형본 없으면 무변형 (110) 0.5)", len(res["pairs"]) == 12 and "B5ctl" not in res["pairs"]
           and set(res["gamma"]) == {"110", "100", "111"} and "보고값" in res["label"] and res["pairs"]["B3"]["judgement_U"]["theta_eff_deg"] is not None
           and abs(res["pairs"]["B3"]["gamma_pair"]["unstrained_same_facet_J_m2"] - 0.5) < 1e-6, res["pairs"]["B3"].get("judgement_U"))
        rE2 = res["pairs"]["E2"]; gpE = rE2["gamma_pair"]; jE = rE2["judgement_U"]
        ck("판독 E2 (덧붙임 5 ④): W 조립 (9 점 평균 0.34) · γ 짝 = (100) 변형본 0.65 · 무변형 같은 면 = (100) 0.6 · θ = arccos(W/γ − 1) 로 그 γ · 면 표지",
           abs(rE2["selection"]["mean"] - 0.34) < 1e-9 and rE2["geometry"]["facet"] == "100" and abs(gpE["strained_same_F_J_m2"] - 0.65) < 1e-6
           and abs(gpE["unstrained_same_facet_J_m2"] - 0.6) < 1e-6 and gpE["used"] == "변형본" and abs(jE["theta_eff_deg"] - math.degrees(math.acos(0.34 / 0.65 - 1))) < 1e-6
           and rE2["label_face"] == E2_LABEL, (gpE, jE))
        ck("판독 (덧붙임 5): B4 면 표지 · B6 'U 단계만' (값 줄 · §10 고르기 'D 위치 아님') · B5 면 대조 라벨 · 한계 · B5ctl 계산 안 함 · 한 줄",
           res["pairs"]["B4"]["label_face"] == B4_LABEL and res["pairs"]["B6"]["stage"] == B6_STAGE and "D 위치 아님" in res["pairs"]["B6"]["selection"]["D_stage"]
           and "D_stage" not in res["pairs"]["B5"]["selection"] and res["pairs"]["B5"]["facet_control"] == {"pair": "B5ctl", "status": B5CTL_LABEL, "limit": B5CTL_LIMIT}
           and res["not_computed"]["B5ctl"]["limit"] == B5CTL_LIMIT and res["not_computed"]["B5ctl"]["status"].startswith(B5CTL_LABEL)
           and res["addendum5"]["line"] == A5_LINE and res["addendum5"]["sha256"] == ADDENDUM5_SHA256 and "stage" not in res["pairs"]["B5"], res["pairs"]["B6"].get("stage"))
        argv0 = sys.argv
        bo = io.StringIO()
        try:
            with contextlib.redirect_stdout(bo):
                sys.argv = ["agc_li.py", "--readout", run]
                rc_r = main()
        finally:
            sys.argv = argv0
        lines_r = bo.getvalue().splitlines()
        ck("--readout (CLI): B6 줄에 'U 단계만' · B4 · E2 줄에 면 표지 · B5 아래 면 대조 줄 (한계) · B5ctl 줄 · 덧붙임 5 한 줄 (값이 없는 줄에도 표지)",
           rc_r == 0 and any(x.startswith("  B6:") and B6_STAGE in x for x in lines_r) and any(x.startswith("  B4:") and B4_LABEL in x for x in lines_r)
           and any(x.startswith("  E2:") and E2_LABEL in x for x in lines_r) and any(x.startswith("    면 대조 B5ctl") and B5CTL_LIMIT in x for x in lines_r)
           and any(x.startswith("  B5ctl:") for x in lines_r) and any(A5_LINE in x for x in lines_r), lines_r[-6:])
    # ⑧ 덧붙임 2 — B8a (규칙 (a) · 바탕 (110) · 면 조성 · 정합 판정 두 갈래 · NP 불변 · 덧붙이기 · 큐 순서 · 막힘 격리 · 파생 · 판독 · 대조)
    from collections import Counter
    OLD14 = "14bd1d4e2cac474f7436a2200fe1bdd3ba622b316531cf42fe09b8398bafc551"
    from ase import Atoms
    LIDIR = os.path.join(REPO, "db", "structures")
    li3 = read(os.path.join(LIDIR, "li3ag_mp-865875_prim.vasp"))
    ra = rule_a_bcc(li3)
    ck("규칙 (a) Li₃Ag mp-865875: 통과 · 편차 0 · 늘림 0 · HNF [[1,0,0],[0,1,0],[3,3,4]] · 자리 하나 원자 하나 · fcc 로 보면 58.74 %", ra["pass"] and ra["max_dev_A"] < 1e-6
       and ra["bcc_stretch_pct"] < 1e-6 and ra["HNF"] == [[1, 0, 0], [0, 1, 0], [3, 3, 4]] and ra["one_to_one"] and abs(ra["fcc_stretch_pct"] - 58.74) < 0.01, ra)
    l12 = Atoms(["Ag", "Li", "Li", "Li"], scaled_positions=[[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]], cell=np.eye(3) * 4.0, pbc=True)
    rl = rule_a_bcc(l12)
    ck("⛔음성 규칙 (a): fcc 질서 (L1₂ 꼴 장난감) — 한 격자 위 (편차 0) 인데 bcc 늘림 > 1 % → 불통과 (덧붙임 2 가 막은 구멍)", rl["simple_lattice"] and not rl["pass"]
       and rl["max_dev_A"] < 1e-6 and rl["bcc_stretch_pct"] > 1.0, rl)

    def d03(sz=1.0, shift=None, a=3.2):
        C = np.array([[0, a, a], [a, 0, a], [a, a, 0]], float); C[:, 2] *= sz
        x = Atoms(["Li", "Li", "Li", "Ag"], scaled_positions=[[.25, .25, .25], [.75, .75, .75], [.5, .5, .5], [0, 0, 0]], cell=C, pbc=True)
        if shift is not None:
            q = x.get_positions(); q[0] += shift; x.set_positions(q)
        return x
    r2, r3 = rule_a_bcc(d03(sz=1.005)), rule_a_bcc(d03(sz=1.02))
    ck("규칙 (a): z 0.5 % 늘인 D0₃ → 통과 (늘림 0.33 % ≤ 1 %)", r2["pass"] and 0.2 < r2["bcc_stretch_pct"] < 0.5, r2.get("bcc_stretch_pct"))
    ck("⛔음성 규칙 (a): z 2 % 늘인 D0₃ → 늘림 1.33 % > 1 % → 불통과", not r3["pass"] and 1.0 < r3["bcc_stretch_pct"] < 2.0, r3.get("bcc_stretch_pct"))
    r4, r5 = rule_a_bcc(d03(shift=[0.25, 0, 0])), rule_a_bcc(d03(shift=[0.35, 0, 0]))
    ck("규칙 (a): 원자 하나 0.25 Å 밀림 → 통과 (bcc 자리 0.3 Å 안)", r4["pass"] and abs(r4["max_dev_A"] - 0.25) < 1e-6, r4.get("max_dev_A"))
    ck("⛔음성 규칙 (a): 원자 하나 0.35 Å 밀림 → 불통과 (0.3 Å 밖)", not r5["pass"] and not r5["simple_lattice"], r5)
    r6 = rule_a_bcc(Atoms(["Li", "Li"], positions=[[0, 0, 0], [0.1, 0, 0]], cell=np.eye(3) * 3.2, pbc=True))
    ck("⛔음성 규칙 (a): 두 원자가 한 자리 (0.1 Å) → 자리 하나 원자 하나가 아니다 → 불통과", not r6["pass"] and r6.get("one_to_one") is False, r6)
    per = bcc110_period(li3, ra)
    ck("바탕 bcc (110): 주기 면 1 · 면 지수 4 · 면마다 Li₃Ag · 면내 2a × √2a · K = [[2,−1],[0,2]] · 면 간격 a/√2", per["n_planes_period"] == 1 and per["index"] == 4
       and per["formula"] == {"Ag": 1, "Li": 3} and np.allclose(per["B2"], [[2 * 3.20195, 0], [0, math.sqrt(2) * 3.20195]], atol=1e-6) and per["K_parent"] == [[2, -1], [0, 2]]
       and abs(per["h"] - 3.20195 / math.sqrt(2)) < 1e-9, (per["B2"].round(4).tolist(), per["K_parent"]))
    try:
        bcc_axes(np.array(rl["sub_basis_A"]), rl["a_bcc_A"]); bad = False
    except SlabError as e:
        bad = "6 이어야" in str(e)
    cth = 0.6736
    rh = np.array([[1, 0, 0], [cth, math.sqrt(1 - cth * cth), 0], [0, 0, 0]], float)
    rh[2] = [cth, (cth - cth * cth) / math.sqrt(1 - cth * cth), 0]; rh[2, 2] = math.sqrt(1 - rh[2, 0] ** 2 - rh[2, 1] ** 2)
    a_rh = (2 * abs(np.linalg.det(rh * 3.0))) ** (1 / 3)
    try:
        bcc_axes(rh * 3.0, a_rh); bad2 = False
    except SlabError as e:
        bad2 = "직교" in str(e)
    ck("⛔음성 바탕 bcc 축: fcc 부분격자 (길이 a 벡터 6 개 아님) · 마름모 격자 (직교 아님) → 거부", bad and bad2)
    a_ = 3.2
    lay_toy = Atoms(["Ag", "Li", "Li", "Li"], positions=[[0, 0, 0], [a_, 0, 0], [a_ / 2, a_ / 2, a_ / 2], [a_ / 2, -a_ / 2, a_ / 2]], cell=[[a_, -a_, 0], [a_, a_, 0], [0, 0, a_]], pbc=True)
    rt = rule_a_bcc(lay_toy)
    try:
        bcc110_period(lay_toy, rt); bad = False
    except SlabError as e:
        bad = "화학량론" in str(e)
    ck("⛔음성 바탕 (110): 한 면 걸러 Ag 가 모인 bcc 초격자 (Li₃Ag 조성) — 규칙 (a) 는 통과 · 면 조성 (LiAg · Li₂) 검사에서 거부", rt["pass"] and bad)
    slab_, lay_ = layer_slab(per, B8A_PLANES, np.eye(2, dtype=int))
    ok_pos = plane_stoich_check(slab_, lay_, per["formula"], "시험")
    sy_ = slab_.get_chemical_symbols(); sy_[[i for i, s_ in enumerate(sy_) if s_ == "Ag" and lay_[i] == 0][0]] = "Li"; slab_.set_chemical_symbols(sy_)
    try:
        plane_stoich_check(slab_, lay_, per["formula"], "시험"); bad = False
    except SlabError as e:
        bad = "면 0" in str(e)
    ck("면 조성 검사: Li₃Ag 4 면 판은 통과 · ⛔음성 한 면의 Ag 하나를 Li 로 바꾸면 그 면에서 거부", ok_pos and bad)
    ck("⛔음성 면 조성: 화학식 비는 맞는데 다른 원소가 섞인 면 (Li₃Ag + Cl) → 화학량론 아님", _stoich_ok(Counter({"Li": 3, "Ag": 1}), {"Ag": 1, "Li": 3})
       and not _stoich_ok(Counter({"Li": 3, "Ag": 1, "Cl": 1}), {"Ag": 1, "Li": 3}) and not _stoich_ok(Counter({"Li": 4}), {"Ag": 1, "Li": 3}))
    ck("⛔음성 면 조성: 원소는 같은데 비가 틀린 면 (Li₂Ag₂) · 화학식의 정수배가 아닌 면 (Li₃Ag 대 Li₆Ag₂ 의 절반) → 화학량론 아님 · 정수배 (Li₆Ag₂) 는 통과",
       not _stoich_ok(Counter({"Li": 2, "Ag": 2}), {"Ag": 1, "Li": 3}) and not _stoich_ok(Counter({"Li": 3, "Ag": 1}), {"Ag": 2, "Li": 6})
       and _stoich_ok(Counter({"Li": 6, "Ag": 2}), {"Ag": 1, "Li": 3}))
    cs = [b8a_coherence(3.43, 3.43 * f_)["branch"] for f_ in (1.005, 3.202 / 3.43, 1.01, 1.0101, 0.99)]
    ck("정합 판정 (합성 격자): +0.5 % 정합 · −6.6 % (MP 어림) 부정합 · +1.00 % 정합 (≤) · +1.01 % 부정합 · −1.00 % 정합", cs == ["coherent", "incoherent", "coherent", "incoherent", "coherent"], cs)
    text8 = open(os.path.join(LIDIR, "li3ag_mp-865875_prim.vasp"), encoding="utf-8").read()
    L8 = dict(L0); L8.update({"a_Li3Ag_bcc": ra["a_bcc_A"], "li3ag_scale": 1.0, "li3ag_prim_poscar": text8})
    try:
        b8a_period(dict(L8, li3ag_prim_poscar=text8 + " ")); bad = False
    except SlabError as e:
        bad = "원시 셀" in str(e)
    _G = globals(); _ra2 = _G["rule_a_bcc"]
    _G["rule_a_bcc"] = lambda at, **k: {"pass": False, "bcc_stretch_pct": 9.9, "max_dev_A": 0.0}
    try:
        try:
            b8a_period(dict(L8, li3ag_scale=1.0123, a_Li3Ag_bcc=ra["a_bcc_A"] * 1.0123)); bad2 = False
        except SlabError as e:
            bad2 = "규칙 (a)" in str(e)
    finally:
        _G["rule_a_bcc"] = _ra2
    ck("⛔음성 B8a 상대: 원시 셀 글이 받은 파일과 다르면 · 규칙 (a) 불통과면 → 판을 만들지 않는다", bad and bad2)
    picks = [b8a_pick(L8, NP=n_)[0] for n_ in (9, 12, 16)]
    ck("B8a §3 맞춤 (MP 격자 · 잠정 Li): 지수 8 · Li 층당 27 · ≤ 3 % · NP 9 · 12 · 16 에서 같은 셀 (NP 는 찾는 폭만)", all(q["V_A"] == picks[0]["V_A"] and q["nP"] == 8
       and q["nLi_per_layer"] == 27 and q["max_eps_pct"] <= 3.0 for q in picks), [(q["nP"], q["V_A"]) for q in picks])
    try:
        b8a_pick(L8, NP=7); bad = False
    except SlabError as e:
        bad = "맞춤이 없다" in str(e)
    ck("⛔음성 B8a 맞춤: NP 7 이면 지수 ≤ 7 에 3 % 맞춤이 없다 → 거부 (그래서 NP 12)", bad)
    L8c = dict(L8, a_Li=L8["a_Li3Ag_bcc"] / 1.004)
    gc = pair_geometry("B8a", L8c)
    ck("정합 갈래 (합성 a_Li = a₃/1.004): §3 맞춤 = Li₃Ag 면 칸 (지수 1 · Li 층당 4) · F = 1.004 I · 덧점 있음", gc["coherence"]["branch"] == "coherent" and gc["nP"] == 1
       and gc["nLi"] == 4 and np.allclose(gc["F"], 1.004 * np.eye(2), atol=1e-9) and "bccx_s_xy" in gc, (gc["nP"], gc["nLi"], gc["F"].round(5).tolist()))
    P3_, Lf_ = li2d(L8c["a_Li3Ag_bcc"], "110"), li2d(L8c["a_Li"], "110")
    rot = np.array([[math.cos(0.5), -math.sin(0.5)], [math.sin(0.5), math.cos(0.5)]]) * 1.004
    shear = P3_ @ np.array([[1, 0], [1, 1]], float) @ np.linalg.inv(Lf_)
    for nm, F_, word in (("돌린 F (격자 사상 아님)", rot, "옮기지 않는다"), ("단모듈 전단 F (쌓임 이동이 다른 꼴)", shear, "쌓임")):
        try:
            b8a_bccx_shift(F_, L8c["a_Li"], L8c["a_Li3Ag_bcc"]); bad = False
        except SlabError as e:
            bad = word in str(e)
        ck(f"⛔음성 bcc 이어짐 검사: {nm} → 덧점을 만들지 않는다", bad)
    with tempfile.TemporaryDirectory() as T2:
        made = []
        _build_pair(T2, "B8a", gc, L8c, {"Li110__B8a": {"d_A": L8c["a_Li"] / math.sqrt(2)}}, made)
        ids8 = sorted(j["id"] for j in made)
        bx = read(_jpath(T2, "B8a__bccx", "start.extxyz")); nA_ = made[0]["meta"]["n_A"]
        xa, xb = bx.get_positions()[:nA_], bx.get_positions()[nA_:]
        za = np.round(xa[:, 2], 4); zs_ = sorted(set(za.tolist())); C2 = bx.cell.array[:2, :2]
        below = xa[za == zs_[-2]][:, :2]; bot = xb[xb[:, 2] < xb[:, 2].min() + 0.1][:, :2]

        def on(p_, Q):
            f_ = np.linalg.solve(C2.T, (Q - p_).T).T
            return np.abs(f_ - np.rint(f_)).max(axis=1).min() < 1e-6
        ck("정합 갈래 모형: 고립 2 + 위치 9 + bcc 이어짐 1 · A 16 (4 면 × 4) · B 20 (5 층 × 4) · d₀ 2.43 · 덧점의 Li 첫 층 = 바탕 bcc 다음 면 자리",
           len(made) == 12 and "B8a__bccx" in ids8 and nA_ == 16 and made[0]["meta"]["n_B"] == 20 and abs(made[2]["meta"]["box"]["d0_A"] - 2.43) < 1e-12
           and all(on(p_, below) for p_ in bot), ids8)
    with tempfile.TemporaryDirectory() as T:
        # 덧붙이기 흐름 (부정합 · 잠정 계획 + 합성 S0b) — 계획 · 잡 · 순서 · 기본 모형 · 파생 · 판독 · 대조
        run = os.path.join(T, "run")
        try:
            append_b8a(run, os.path.join(T, "none.json"), LIDIR, allow_provisional=True); bad = False
        except SlabError as e:
            bad = "계획" in str(e)
        ck("⛔음성 덧붙이기: 계획 (plan.json) 이 없으면 거부", bad)
        plan = make_plan(run, None, allow_provisional=True, test_lattice=LT)
        psha = _sha(os.path.join(run, "plan.json"))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            run_job(run, "P0__poisson", calc_kind="lj", device="cpu", progress_s=0.0)
        rp0 = load_raw(run, "P0__poisson")
        ck("run_job P0__poisson (LJ): 포아송 표 11 키 × 7 점 원자료 (옛 판은 'sp' 종류라 단일점 하나 · build_base KeyError)", json.load(open(_jpath(run, "P0__poisson", "job.json")))["kind"] == "poisson"
           and len(rp0.get("scans", {})) == 11 and all(len(v["E_per_atom_eV"]) == 7 for v in rp0["scans"].values()), sorted(rp0))
        os.remove(_jpath(run, "P0__poisson", "raw_result.json"))
        sb = s0b_inputs(os.path.join(T, "s0b"), "/x", LIDIR)
        phb = sb["phases"]["Li3Ag"]; Vb = abs(np.linalg.det(np.array(phb["ref_cell_A"])))
        for p in phb["points"]:
            _fake_s0_out(os.path.join(T, "s0b", p["dir"], "scf.out"), 0.5 * ((p["V_A3"] - 1.01 * Vb) / Vb) ** 2 * 50.0, p["V_A3"])
        s0bl = os.path.join(T, "s0b_lattice.json")
        _jdump(s0_collect(os.path.join(T, "s0b"), "s0b"), s0bl)
        pbd = append_b8a(run, s0bl, LIDIR, dry_run=True, allow_provisional=True)
        ck("덧붙이기 미리 보기: 아무것도 안 쓴다 · 부정합 (시험 격자 ≈ −3.2 %) · 위치 9", not os.path.exists(os.path.join(run, "plan_b8a.json")) and not os.path.exists(_jpath(run, B8A_P0))
           and pbd["coherence"]["branch"] == "incoherent" and pbd["pair"]["n_registry"] == 9, pbd["coherence"])
        try:
            append_b8a(run, s0bl, LIDIR); bad = False
        except SlabError as e:
            bad = "S0" in str(e)
        ck("⛔음성 덧붙이기: 계획 격자가 S0 가 아니면 거부 (정합 판정은 S0 격자로)", bad)
        bad_s = json.load(open(s0bl)); bad_s["phases"]["Li3Ag"]["a_bcc_A"] += 0.01; _jdump(bad_s, os.path.join(T, "s0b_bad.json"))
        try:
            append_b8a(run, os.path.join(T, "s0b_bad.json"), LIDIR, allow_provisional=True); bad = False
        except SlabError as e:
            bad = "배율" in str(e)
        ck("⛔음성 덧붙이기: S0b a 와 배율이 안 맞으면 (a + 0.01) 거부 · 아무것도 안 쓴다", bad and not os.path.exists(os.path.join(run, "plan_b8a.json")))
        pb = append_b8a(run, s0bl, LIDIR, allow_provisional=True)
        ck("덧붙이기: plan_b8a.json + 잡 P0__poisson_B8a 하나 · plan.json 바이트 그대로 · 다른 잡 그대로", _sha(os.path.join(run, "plan.json")) == psha
           and sorted(j["id"] for j in all_jobs(run)) == ["P0__eos_Li15Ag", "P0__poisson", B8A_P0] and pb["plan_sha256"] == psha)
        ck("덧붙이기 기록 (시험 격자): 부정합 · 이유 · 규칙 (a) · §3 셀 (지수 8 · Li 층당 30) · 원자 128 + 150 · 9 점 · d₀ 2.43", pb["coherence"]["branch"] == "incoherent"
           and "> 1 %" in pb["coherence"]["why"] and pb["rule_a"]["pass"] and pb["pair"]["partner_index"] == 8 and pb["pair"]["Li_per_layer"] == 30
           and pb["pair"]["n_A"] == 128 and pb["pair"]["n_B"] == 150 and pb["pair"]["n_registry"] == 9 and pb["pair"]["d0_A"] == 2.43, pb["pair"])
        try:
            append_b8a(run, s0bl, LIDIR, allow_provisional=True); bad = False
        except SlabError as e:
            bad = "이미" in str(e)
        ck("⛔음성 덧붙이기 두 번 → 거부 (다시 쓰지 않는다)", bad)
        ck("큐 순서: B8a 잡은 다른 쌍 뒤 (P0 셋 가운데 마지막)", next_jobs(run) == ["P0__eos_Li15Ag", "P0__poisson", B8A_P0], next_jobs(run))
        with contextlib.redirect_stdout(io.StringIO()):
            run_job(run, B8A_P0, calc_kind="lj", device="cpu", progress_s=0.0)
        rr8 = load_raw(run, B8A_P0)
        ck("run_job P0__poisson_B8a (LJ): 잡 meta 의 표 — 키 Li110__B8a 하나 · 7 점", sorted(rr8["scans"]) == ["Li110__B8a"] and len(rr8["scans"]["Li110__B8a"]["E_per_atom_eV"]) == 7)
        lam8 = rr8["scans"]["Li110__B8a"]["lams"]
        _jdump({"job": B8A_P0, "kind": "poisson", "scans": {"Li110__B8a": {"lams": lam8, "E_per_atom_eV": [10 * (l - 1.0) ** 2 - 1.9 for l in lam8]}}}, _jpath(run, B8A_P0, "raw_result.json"))
        nb = next_jobs(run)
        js = {j["id"]: j for j in all_jobs(run)}
        b8 = sorted(k for k in js if k.startswith("B8a__"))
        ck("B8a 기본 모형 (다른 쌍 P0 를 기다리지 않는다): 고립 2 + 위치 9 · 덧점 없음 · build_b8a.json · 다른 쌍 모형은 아직 0", b8 == sorted(["B8a__A", "B8a__B"]
           + [f"B8a__r{i}{j}" for i in range(REG_N) for j in range(REG_N)]) and os.path.isfile(os.path.join(run, "build_b8a.json")) and not os.path.isfile(os.path.join(run, "build_base.json")), b8)
        ck("큐 순서: 준비된 잡 = 다른 쌍 P0 둘 먼저 · B8a 고립 둘 뒤", nb == ["P0__eos_Li15Ag", "P0__poisson", "B8a__A", "B8a__B"], nb)
        A8 = read(_jpath(run, "B8a__A", "start.extxyz")); z8 = np.round(A8.get_positions()[:, 2], 3); sy8 = np.array(A8.get_chemical_symbols())
        pl8 = [Counter(sy8[z8 == z_].tolist()) for z_ in sorted(set(z8.tolist()))]
        m8 = js["B8a__r11"]["meta"]
        ck("B8a 모형: A = 4 면 × (Li 24 · Ag 8) · 면 간격 a₃/√2 · A 아래 절반 고정 (64) · B = Li 5 층 × 30 · 뒤 2 층 면내 고정 (60) · d₀ 2.43 · 진공 ≥ 15",
           pl8 == [Counter({"Li": 24, "Ag": 8})] * 4 and np.allclose(np.diff(sorted(set(z8.tolist()))), pb["lattice_b8a"]["a_Li3Ag_bcc"] / math.sqrt(2), atol=2e-3)
           and len(m8["fixed"]) == 64 and m8["n_B"] == 150 and len(m8["lateral"]) == 60 and m8["box"]["d0_A"] == 2.43 and m8["box"]["vacuum_bound_A"] >= 15.0
           and m8["coherence"]["branch"] == "incoherent", (pl8, len(m8["fixed"]), len(m8["lateral"])))
        # 막힘 격리 — 따로 RUN 에서 B8a 포아송 곡률 ≤ 0 → B8a 만 멈춘다 (다른 쌍 그대로 · 예외 없음 · stderr 없음)
        run2 = os.path.join(T, "run2")
        make_plan(run2, None, allow_provisional=True, test_lattice=LT)
        append_b8a(run2, s0bl, LIDIR, allow_provisional=True)
        _jdump({"job": B8A_P0, "kind": "poisson", "scans": {"Li110__B8a": {"lams": lam8, "E_per_atom_eV": [-10 * (l - 1.0) ** 2 for l in lam8]}}}, _jpath(run2, B8A_P0, "raw_result.json"))
        eb = io.StringIO()
        with contextlib.redirect_stderr(eb), contextlib.redirect_stdout(io.StringIO()):
            nb2 = next_jobs(run2)
        ck("B8a 막힘 격리: 곡률 ≤ 0 → b8a_blocked.json · 다른 쌍 잡은 그대로 나온다 · B8a 잡 안 냄 · stderr 에 ⛔ 없음 · status 에 '⚠ B8a 막힘'",
           nb2 == ["P0__eos_Li15Ag", "P0__poisson"] and os.path.isfile(os.path.join(run2, B8A_BLOCKED)) and "⛔" not in eb.getvalue()
           and any(x.startswith("⚠ B8a 막힘") for x in status(run2)), (nb2, status(run2)[-2:]))
        os.remove(os.path.join(run2, B8A_BLOCKED))
        _jdump({"job": B8A_P0, "kind": "poisson", "scans": {"Li110__B8a": {"lams": lam8, "E_per_atom_eV": [10 * (l - 1.0) ** 2 for l in lam8]}}}, _jpath(run2, B8A_P0, "raw_result.json"))
        ck("B8a 막힘 풀기: 사용자가 파일을 지우고 원자료가 맞으면 다음 차례에 B8a 를 다시 본다", "B8a__A" in next_jobs(run2))
        # 파생 (평균형 두께 대조 · γLi 변형본) · 판독 (부정합 → 9 점 평균) · 대조
        sc = {k: {"lams": v["lams"], "E_per_atom_eV": [10 * (l - 1.0) ** 2 - 1.9 for l in v["lams"]]} for k, v in plan["poisson"].items()}
        _jdump({"job": "P0__poisson", "kind": "poisson", "scans": sc}, _jpath(run, "P0__poisson", "raw_result.json"))
        _synth_done(run, "P0__eos_Li15Ag", [0.0] * 7)
        next_jobs(run)
        js = {j["id"]: j for j in all_jobs(run)}
        wv = {f"r{i}{j}": 0.30 + 0.01 * (3 * i + j) for i in range(REG_N) for j in range(REG_N)}
        for jid, j in js.items():
            m = j["meta"]
            if jid.startswith("B8a__"):
                _synth_done(run, jid, -100.0 if m["role"] == "A" else (-50.0 if m["role"] == "B" else -150.0 - wv[m["registry"]] * m["area_A2"] / EV_A2_J))
            elif jid.startswith("gam110__"):
                _synth_done(run, jid, -1.9 * m["N"] + 0.5 * m["area_A2"] / EV_A2_J * 2)
        nb3 = next_jobs(run)
        js = {j["id"]: j for j in all_jobs(run)}
        ck("B8a 파생: 평균형 위치 (r11) 두께 대조 3 (Li₃Ag 6 면 + Li 9 층 = 192 + 270) · γLi 변형본 1 (B8a 의 F · 포아송 키 Li110__B8a)",
           all(f"thick__B8a__{r}" in js for r in ("A", "B", "bound")) and js["thick__B8a__bound"]["meta"]["registry"] == "r11"
           and js["thick__B8a__bound"]["n_atoms"] == 192 + 270 and js.get("gamstr__B8a", {}).get("meta", {}).get("poisson_key") == "Li110__B8a", sorted(k for k in js if "B8a" in k and "__r" not in k))
        b8_ready = [i for i, x in enumerate(nb3) if _is_b8a(x)]
        b6_ready = [i for i, x in enumerate(nb3) if _is_b6(x)]
        rest = [i for i, x in enumerate(nb3) if not (_is_b8a(x) or _is_b6(x))]
        ck("큐 순서 (파생 뒤): B8a 잡은 준비된 다른 쌍 잡 뒤 · B6 잡 (덧붙임 5 ③) 은 그 B8a 뒤 맨 끝", b8_ready and b6_ready and rest
           and min(b8_ready) > max(rest) and min(b6_ready) > max(b8_ready) and max(b6_ready) == len(nb3) - 1, nb3[-6:])
        bo8 = io.StringIO()
        try:
            with contextlib.redirect_stdout(bo8):
                sys.argv = ["agc_li.py", "--readout", run]
                main()
        finally:
            sys.argv = argv0
        ck("--readout (CLI): B6 값이 아직 없어도 줄에 'U 단계만' (늘) · 판독 기록에도 stage", any(x.startswith("  B6: 유효 위치 없음") and B6_STAGE in x for x in bo8.getvalue().splitlines())
           and readout(run)["pairs"]["B6"]["stage"] == B6_STAGE, [x for x in bo8.getvalue().splitlines() if x.startswith("  B6")])
        res8 = readout(run)["pairs"]["B8a"]
        sel8 = res8["selection"]
        ck("판독 B8a (부정합): 9 점 평균 0.34 (합성) · 덧점 없음 · W_rep = 평균 · 갈래 기록", abs(sel8["mean"] - 0.34) < 1e-9 and "bccx" not in res8["points"]
           and abs(res8["judgement_U"]["W_rep_J_m2"] - 0.34) < 1e-9 and res8["coherence"]["branch"] == "incoherent", sel8)
        ck("status: B8a 줄 (부정합 · 잡 끝/전체 · 값 없음)", any(x.startswith("B8a: 덧붙임 2 · 부정합") for x in status(run)) and all("eV" not in x and "J/m" not in x for x in status(run)))
        vr8 = verify(run)
        ck("verify: 다른 쌍 + B8a 기본 모형을 다시 만들어 바이트 같음 (B8a 11 포함 · B5ctl 없음 134 + 11)", not vr8["mismatch"] and vr8["rebuilt_compared"] == 134 + 11, vr8)
        open(_jpath(run, "B8a__r11", "start.extxyz"), "a").write("\n")
        ck("⛔음성 verify: B8a 모형 하나 손대면 잡힌다", any("B8a__r11" in x for x in verify(run)["mismatch"]))
        pbj = json.load(open(os.path.join(run, "plan_b8a.json"), encoding="utf-8"))
        for nm, mut, word in (("사전등록 결속이 다름", lambda d: d.update(prereg_sha256=OLD14), "사전등록 결속"),
                              ("plan.json 지문이 다름 (다른 계획)", lambda d: d.update(plan_sha256="0" * 64), "plan.json"),
                              ("원시 셀 글이 다름", lambda d: d["lattice_b8a"].update(li3ag_prim_poscar=d["lattice_b8a"]["li3ag_prim_poscar"] + " "), "원시 셀")):
            d_ = json.loads(json.dumps(pbj)); mut(d_)
            _jdump(d_, os.path.join(run, "plan_b8a.json"))
            try:
                _plan_b8a(run); bad = False
            except SlabError as e:
                bad = word in str(e)
            ck(f"⛔음성 plan_b8a.json: {nm} → 거부", bad)
        _jdump(pbj, os.path.join(run, "plan_b8a.json"))
        ck("plan_b8a.json 되돌림 → 다시 받는다", _plan_b8a(run)["schema"] == SCHEMA_PLAN_B8A)
        _G = globals(); _ds1 = _G["decision_states"]
        _G["decision_states"] = lambda ids, repo=REPO: {i: ("proposed" if i.endswith("addendum2") else "active") for i in ids}
        try:
            try:
                append_b8a(run2 + "x", s0bl, LIDIR, allow_provisional=True); bad = False
            except SlabError as e:
                bad = "active" in str(e)
        finally:
            _G["decision_states"] = _ds1
        ck("⛔음성 덧붙이기: 덧붙임 2 결정이 active 가 아니면 거부", bad)
        _jdump({"why": "시험 — 사용자가 멈춤"}, os.path.join(run2, B8A_BLOCKED))
        nb4 = next_jobs(run2)
        ck("B8a 막힘 (사용자가 멈춤): 이미 만든 B8a 잡도 내지 않는다 · 다른 쌍 잡은 그대로", nb4 == ["P0__eos_Li15Ag", "P0__poisson"], nb4)
    # ⑨ 덧붙임 4 — S0 창 옮겨 한 번 더 (결속 · ① 경계 · ② 가운데 · 한계 · 같은 함수 · 거부 · 모으기 (새 점만) · 합치기 · 읽기 · 합치지 않은 첫 판 · S0b)
    _G = globals(); _ds9, _sha9, _pr9 = _G["decision_states"], _G["ADDENDUM4_SHA256"], _G["s0_prototypes"]
    prop4 = lambda ids, repo=REPO: {i: ("proposed" if i == ADDENDUM4_DECISION else "active") for i in ids}     # noqa: E731

    def _refuse(call, word):
        try:
            call()
            return False
        except SlabError as e:
            return word in str(e)

    def _patched(name, val, call, word):
        old = _G[name]; _G[name] = val
        try:
            return _refuse(call, word)
        finally:
            _G[name] = old

    def _bm3(V, V0, B0=0.3, Bp=4.0):
        eta = (V0 / V) ** (2.0 / 3.0)
        return -100.0 + 9.0 * V0 * B0 / 16.0 * ((eta - 1.0) ** 3 * Bp + (eta - 1.0) ** 2 * (6.0 - 4.0 * eta))

    def _fake_scan(run_, plan_, rv, xy=(0.0, 0.0)):
        """합성 출력 — 입방 BM3 (극소 V₀ = rv[상] × 계획 가운데 부피) · Li₃P 2 차 (극소 a₀(1+x) · c₀(1+y)) — 시험 전용."""
        for name, ph in plan_["phases"].items():
            A0 = np.array(ph["ref_cell_A"]); Vr = abs(np.linalg.det(A0)); a0_, c0_ = np.linalg.norm(A0[0]), np.linalg.norm(A0[2])
            for p in ph["points"]:
                E = (_bm3(p["V_A3"], rv[name] * Vr) if ph["kind"] == "volume_eos" else
                     3.0 * (a0_ * (p["x"] - xy[0])) ** 2 + 1.0 * (c0_ * (p["y"] - xy[1])) ** 2)
                _fake_s0_out(os.path.join(run_, p["dir"], "scf.out"), E, p["V_A3"])

    def _qe_frac(path):
        t = open(path, encoding="utf-8").read().splitlines()
        i, j = t.index("CELL_PARAMETERS angstrom"), t.index("ATOMIC_POSITIONS angstrom")
        C = np.array([[float(v) for v in t[i + k].split()] for k in (1, 2, 3)])
        X = []
        for ln in t[j + 1:]:
            if not ln.strip():
                break
            X.append([float(v) for v in ln.split()[1:4]])
        return np.array(X) @ np.linalg.inv(C)

    def _same_frac(fa, fb):
        d_ = np.asarray(fa) - np.asarray(fb)
        return float(np.abs(d_ - np.rint(d_)).max()) < 1e-8
    txt4 = open(os.path.join(REPO, ADDENDUM4_FILE), encoding="utf-8").read()
    ck("덧붙임 4 결속: 파일 sha256 · 결정 active · 원장 항목 addendum_sha256 = 결속", check_addendum4() == ADDENDUM4_SHA256)
    for ok, phrase in ADDENDUM4_TEXT_CHECKS:
        ck(f"상수 ↔ 덧붙임 4 문구 '{phrase[:40]}'", ok and phrase in txt4, phrase)
    bad4 = txt4.replace("라벨 'S0 창 이동 한계'", "라벨 'S0 창 한계'")
    ck("⛔음성 덧붙임 4 문구 대조: 라벨 문구가 바뀌면 그 대조만 빨강", addendum4_text_problems(txt4) == [] and addendum4_text_problems(bad4) == ["라벨 'S0 창 이동 한계'"],
       addendum4_text_problems(bad4))
    with tempfile.TemporaryDirectory() as T:
        os.makedirs(os.path.join(T, "db", "properties")); os.makedirs(os.path.join(T, "db", "governance"))
        for nm, body, st_, sha_, word in (("덧붙임 파일 한 글자 바뀜 (0.18 → 0.19)", txt4.replace("0.18", "0.19", 1), "active", ADDENDUM4_SHA256, "비준 판"),
                                          ("결정 proposed", txt4, "proposed", ADDENDUM4_SHA256, "active"),
                                          ("원장 항목의 addendum_sha256 이 다른 판", txt4, "active", "0" * 64, "다른 판"),
                                          ("같은 파일 · active · 같은 지문 (대조군 — 받아야 한다)", txt4, "active", ADDENDUM4_SHA256, None)):
            open(os.path.join(T, ADDENDUM4_FILE), "w", encoding="utf-8").write(body)
            _jdump({"decisions": [{"id": ADDENDUM4_DECISION, "decision_state": st_, "addendum_sha256": sha_}]}, os.path.join(T, "db", "governance", "decisions.json"))
            if word is None:
                ck(f"덧붙임 4 결속 (임시 저장소): {nm}", check_addendum4(T) == ADDENDUM4_SHA256)
            else:
                ck(f"⛔음성 덧붙임 4 결속: {nm} → 거부", _refuse(lambda: check_addendum4(T), word))
    sl = lambda **k: _rc_select("volume_eos", "PASS", **k)[0]          # noqa: E731
    sp = lambda **k: _rc_select("a_c_grid", "PASS", **k)[0]            # noqa: E731
    ck("① 끝 경계 (입방): d_lo · d_hi 정확히 0.02 → 끝 아님 · 0.0199 → 끝 (아래 · 위 따로) · 반올림 (0.02 − 1e-12 → 끝 아님)",
       not sl(d_lo=0.02, d_hi=0.1) and not sl(d_lo=0.1, d_hi=0.02) and sl(d_lo=0.0199, d_hi=0.1) and sl(d_lo=0.1, d_hi=0.0199)
       and not sl(d_lo=0.02 - 1e-12, d_hi=0.1) and not sl(d_lo=0.1, d_hi=0.02 - 1e-12))
    ck("① 끝 경계 (Li₃P): |x| · |y| 정확히 0.01 → 끝 아님 · 0.0101 → 끝 · 음수 (−0.015) 도 끝 · 반올림 (0.01 + 1e-12 → 끝 아님)",
       not sp(x=0.01, y=0.0) and not sp(x=0.0, y=-0.01) and sp(x=0.0101, y=0.0) and sp(x=0.0, y=0.0101) and sp(x=-0.015, y=0.0) and sp(x=0.0, y=-0.015)
       and not sp(x=0.01 + 1e-12, y=0.0) and not sp(x=0.0, y=-(0.01 + 1e-12)))
    ck("① (a) FAIL → 고름 (입방 · Li₃P) · PASS 안쪽 → 그대로", _rc_select("volume_eos", "FAIL")[0] and _rc_select("a_c_grid", "FAIL")[0]
       and not sl(d_lo=0.05, d_hi=0.07) and not sp(x=0.005, y=-0.005))
    for nm, gate_, word in (("INCOMPLETE", "INCOMPLETE", "다시 돌리는"), ("모르는 게이트 (라벨)", RC_LABEL_LIMIT, "PASS · FAIL 만")):
        ck(f"⛔음성 ① 고르기: {nm} → 거부", _refuse(lambda: _rc_select("volume_eos", gate_), word))
    fV = lambda r_, Vr=20.0: {"kind": "volume_eos", "gate": "FAIL", "V_ref_A3": Vr, "V_min_A3": 0.94 * Vr, "V_max_A3": 1.06 * Vr,      # noqa: E731
                              "V0_A3": None if r_ is None else r_ * Vr}
    c1, c2, c3, c4 = _rc_center(fV(0.82)), _rc_center(fV(0.8199)), _rc_center(fV(1.18)), _rc_center(fV(1.1801))
    ck("② 입방 가운데 = 첫 판 V₀ · 한계 |V_c/V_ref − 1| ≤ 0.18 (정확히 0.18 = 됨 · 넘으면 라벨 · 값은 자르지 않는다)",
       abs(c1["Vc_over_Vref"] - 0.82) < 1e-12 and c1["label"] is None and abs(c3["Vc_over_Vref"] - 1.18) < 1e-12 and c3["label"] is None
       and c2["label"] == RC_LABEL_LIMIT and abs(c2["Vc_over_Vref"] - 0.8199) < 1e-12 and c4["label"] == RC_LABEL_LIMIT and abs(c4["Vc_over_Vref"] - 1.1801) < 1e-12, (c1, c2, c4))
    n1, n2, n3 = _rc_center(fV(None), (-0.06, None)), _rc_center(fV(None), (0.06, None)), _rc_center(fV(None), (-0.04, None))
    n4 = _rc_center(dict(fV(None), V0_A3=float("nan")), (-0.06, None))
    ck("② 입방 맞춤 실패 (V₀ 없음 · NaN): 가장 낮은 점이 끝이면 그 끝 쪽으로 한 칸 (0.92 · 1.08) · 창 안이면 '규칙 밖' 라벨 (지어내지 않는다)",
       abs(n1["Vc_over_Vref"] - 0.92) < 1e-12 and abs(n2["Vc_over_Vref"] - 1.08) < 1e-12 and n3["label"] == RC_LABEL_RULE and "Vc_over_Vref" not in n3
       and abs(n4["Vc_over_Vref"] - 0.92) < 1e-12 and n1["label"] is None, (n1, n2, n3))
    fP = lambda a_, c_, pd=True: {"kind": "a_c_grid", "gate": "FAIL", "a0_A": 4.0, "c0_A": 7.0, "a_A": None if a_ is None else 4.0 * a_,      # noqa: E731
                                  "c_A": None if c_ is None else 7.0 * c_, "hessian_pos_def": pd}
    p1, p2, p3, p4_ = _rc_center(fP(0.974, 0.969)), _rc_center(fP(0.94, 1.06)), _rc_center(fP(0.9399, 1.0)), _rc_center(fP(1.0, 1.0601))
    ck("② Li₃P 가운데 = 2 차 맞춤 극소 (a/a₀ · c/c₀) · 한계 0.06 (정확히 = 됨 · a · c 따로 넘으면 라벨 · 자르지 않는다)",
       abs(p1["a_over_a0"] - 0.974) < 1e-12 and abs(p1["c_over_c0"] - 0.969) < 1e-12 and p1["label"] is None and p2["label"] is None
       and p3["label"] == RC_LABEL_LIMIT and abs(p3["a_over_a0"] - 0.9399) < 1e-12 and p4_["label"] == RC_LABEL_LIMIT and abs(p4_["c_over_c0"] - 1.0601) < 1e-12, (p1, p3, p4_))
    q1, q2, q3 = (_rc_center(fP(None, None, False), lw) for lw in ((-0.02, 0.0), (-0.02, 0.02), (0.01, 0.0)))
    q4 = _rc_center(fP(0.98, 0.99, False), (-0.02, 0.0))
    ck("② Li₃P 헤시안 양정치 아님: 가장 낮은 격자점에서 끝 성분만 한 칸 (−0.02 → 0.97 · c 그대로 / 둘 다 끝 → 0.97 · 1.03) · 끝이 없으면 '규칙 밖' · 극소 값이 있어도 맞춤을 안 쓴다",
       abs(q1["a_over_a0"] - 0.97) < 1e-12 and abs(q1["c_over_c0"] - 1.0) < 1e-12 and abs(q2["a_over_a0"] - 0.97) < 1e-12 and abs(q2["c_over_c0"] - 1.03) < 1e-12
       and q3["label"] == RC_LABEL_RULE and abs(q4["a_over_a0"] - 0.97) < 1e-12 and abs(q4["c_over_c0"] - 1.0) < 1e-12, (q1, q2, q3, q4))
    with tempfile.TemporaryDirectory() as T:
        P4 = "/home/kgy/work/pseudo_wadu"
        # 첫 판 (12-02 꼴 합성 · 기하만): bcc Li 0.907 · Li₁₅Ag 0.837 (창 밖 외삽) · Li₃P −2.57 % · −3.13 % · Li₂S 0.947 (창 끝) · LiCl 0.972
        R3 = os.path.join(T, "run"); S0d, S0r = os.path.join(R3, "s0"), os.path.join(R3, "s0r")
        fpl = s0_inputs(S0d, P4)
        _fake_scan(S0d, fpl, {"Li_bcc": 0.907, "Li15Ag": 0.837, "Li2S": 0.947, "LiCl": 0.972}, (-0.0257, -0.0313))
        flat = os.path.join(R3, "s0_lattice.json"); lat1 = s0_collect(S0d); _jdump(lat1, flat)
        g1 = {k: v["gate"] for k, v in lat1["phases"].items()}
        ck("덧붙임 4 합성 첫 판 (12-02 꼴): bcc Li · Li₁₅Ag · Li₃P FAIL · Li₂S · LiCl PASS", g1 == {"Li_bcc": "FAIL", "Li15Ag": "FAIL", "Li3P": "FAIL", "Li2S": "PASS", "LiCl": "PASS"}, g1)
        dr = s0_recenter(S0d, S0r, P4, flat, dry_run=True)
        sd = dr["selection"]; cs = {k: s["center"] for k, s in sd.items() if s["selected"]}
        ck("① 고르기 (미리 보기 · 아무것도 안 씀): FAIL 셋 + 창 끝 Li₂S · LiCl 그대로 · 이유 (a) · (b) 기록", {k for k, s in sd.items() if s["selected"]} == {"Li_bcc", "Li15Ag", "Li3P", "Li2S"}
           and not os.path.exists(S0r) and sd["Li2S"]["rule"].startswith("①-(b)") and sd["Li3P"]["rule"].startswith("①-(a)") and not sd["LiCl"]["selected"], {k: s["rule"] for k, s in sd.items()})
        ck("② 새 가운데 = 첫 판 맞춤 극소 (bcc Li 0.907 · Li₁₅Ag 0.837 · Li₂S 0.947 · Li₃P a/a₀ 0.9743 · c/c₀ 0.9687 · 한계 안 · 라벨 없음)",
           all(abs(cs[k]["Vc_over_Vref"] - r_) < 1e-5 for k, r_ in (("Li_bcc", 0.907), ("Li15Ag", 0.837), ("Li2S", 0.947)))
           and abs(cs["Li3P"]["a_over_a0"] - 0.9743) < 1e-6 and abs(cs["Li3P"]["c_over_c0"] - 0.9687) < 1e-6 and all(c["label"] is None for c in cs.values()), cs)
        Vr2 = abs(np.linalg.det(np.array(fpl["phases"]["Li2S"]["ref_cell_A"])))
        A3p = np.array(fpl["phases"]["Li3P"]["ref_cell_A"]); a0p, c0p = np.linalg.norm(A3p[0]), np.linalg.norm(A3p[2])
        bs = [_rc_decide(_rc_first(fpl["phases"]["Li2S"], {"gate": "PASS", "V0_A3": r_ * Vr2}))[0] for r_ in (0.96, 0.9599, 1.04, 1.0401)]
        bs += [_rc_decide(_rc_first(fpl["phases"]["Li3P"], {"gate": "PASS", "a_A": r_ * a0p, "c_A": c0p}))[0] for r_ in (1.01, 1.0101)]
        bs += [_rc_decide_lat("Li2S", {"gate": "PASS", "scale_vs_ref": 0.96 ** (1 / 3)})[0], _rc_decide_lat("Li3P", {"gate": "PASS", "a_A": 1.01 * a0p, "c_A": c0p})[0]]
        ck("① 경계 (계획의 창 · 도구 상수 창): V₀ 정확히 0.96 · 1.04 V_ref → 끝 아님 · 0.9599 · 1.0401 → 끝 · Li₃P |x| 정확히 0.01 → 끝 아님 · 0.0101 → 끝",
           bs == [False, True, False, True, False, True, False, False], bs)
        # 거부 — 쓰기 전 (아무것도 안 만든다)
        ck("⛔음성 다시 재기: 덧붙임 4 결정 proposed → 거부 · 아무것도 안 씀", _patched("decision_states", prop4, lambda: s0_recenter(S0d, S0r, P4, flat), "active")
           and not os.path.exists(S0r))
        ck("⛔음성 다시 재기: 덧붙임 4 지문 다름 → 거부 · 아무것도 안 씀", _patched("ADDENDUM4_SHA256", "0" * 64, lambda: s0_recenter(S0d, S0r, P4, flat), "비준 판")
           and not os.path.exists(S0r))
        lx = os.path.join(R3, "lat_x.json")

        def _lat(mut):
            d_ = json.loads(json.dumps(lat1)); mut(d_); _jdump(d_, lx); return lx
        for nm, call, word in (("폴더 이름이 s0r 가 아님", lambda: s0_recenter(S0d, os.path.join(R3, "s0x"), P4, flat), "'s0r'"),
                               ("PP 폴더가 첫 판과 다름", lambda: s0_recenter(S0d, S0r, "/other/pseudo", flat), "PP 폴더"),
                               ("격자 파일이 첫 판 계획에 안 묶임", lambda: s0_recenter(S0d, S0r, P4, _lat(lambda d_: d_.update(s0_plan_sha256="0" * 64))), "묶이지"),
                               ("격자 파일 값을 손댐 (Li₂S V₀ × 1.001)", lambda: s0_recenter(S0d, S0r, P4, _lat(lambda d_: d_["phases"]["Li2S"].update(V0_A3=d_["phases"]["Li2S"]["V0_A3"] * 1.001))),
                                "다시 낸 집계와 다르다"),
                               ("합친 파일을 첫 판 격자로", lambda: s0_recenter(S0d, S0r, P4, _lat(lambda d_: d_.update(merged={}))), "첫 판 격자 파일이 아니다"),
                               ("다시 잰 판 격자를 첫 판 격자로", lambda: s0_recenter(S0d, S0r, P4, _lat(lambda d_: d_.update(schema=SCHEMA_LAT_R))), "첫 판 격자 파일이 아니다")):
            ck(f"⛔음성 다시 재기: {nm} → 거부 · 아무것도 안 씀", _refuse(call, word) and not os.path.exists(S0r))
        from ase.build import bulk as _bulk

        def _protos_cell(L=None):
            p_, m_ = _pr9(L); p_ = dict(p_); p_["Li_bcc"] = _bulk("Li", "bcc", a=3.44); return p_, m_

        def _protos_pos(L=None):
            p_, m_ = _pr9(L); p_ = dict(p_); x_ = p_["Li3P"].copy(); q_ = x_.get_positions(); q_[0, 0] += 0.01; x_.set_positions(q_); p_["Li3P"] = x_; return p_, m_
        for nm, fn, word in (("원형 셀이 첫 판 가운데 셀과 다름 (bcc Li a 3.44)", _protos_cell, "원형 셀"), ("원형 원자 자리가 다름 (Li₃P 원자 하나 0.01 Å · 셀 같음)", _protos_pos, "바이트")):
            ck(f"⛔음성 다시 재기: {nm} → 거부 (늘려 쓰기 전에 첫 판 점을 같은 함수로 다시 만들어 본다) · 아무것도 안 씀",
               _patched("s0_prototypes", fn, lambda: s0_recenter(S0d, S0r, P4, flat), word) and not os.path.exists(S0r))
        pf_txt = open(os.path.join(S0d, "s0_plan.json"), encoding="utf-8").read()
        pj = json.loads(pf_txt); pj["settings"] += " "; _jdump(pj, os.path.join(S0d, "s0_plan.json"))
        _jdump(s0_collect(S0d), lx)
        r_set = _refuse(lambda: s0_recenter(S0d, S0r, P4, lx), "설정")
        open(os.path.join(S0d, "s0_plan.json"), "w", encoding="utf-8").write(pf_txt)
        ck("⛔음성 다시 재기: 첫 판 계획의 설정이 지금 §8 과 다름 (격자는 그 계획에 묶임) → 거부", r_set and _sha(os.path.join(S0d, "s0_plan.json")) == lat1["s0_plan_sha256"])
        _rdl = _G["_rc_decide_lat"]
        ck("⛔음성 다시 재기 (방어): 계획의 창과 도구 상수 창이 다르게 고르면 거부 · 아무것도 안 씀",
           _patched("_rc_decide_lat", lambda n, r: (not _rdl(n, r)[0], "시험"), lambda: s0_recenter(S0d, S0r, P4, flat), "도구 상수 창") and not os.path.exists(S0r))
        # 쓰기 — 46 점
        rp = s0_recenter(S0d, S0r, P4, flat)
        ins_r = sorted(os.path.join(S0r, p["dir"], "scf.in") for ph in rp["phases"].values() for p in ph["points"])
        cnt_r = {k: len(v["points"]) for k, v in rp["phases"].items()}
        ck("③ 새 점 46 = bcc Li 7 · Li₁₅Ag 7 · Li₂S 7 · Li₃P 25 (LiCl 없음) · 모든 scf.in 설정 키 588427be · s0r schema · 첫 판 계획 · 격자 · 덧붙임 4 결속",
           len(ins_r) == 46 and cnt_r == {"Li_bcc": 7, "Li15Ag": 7, "Li2S": 7, "Li3P": 25} and {runner_key(p) for p in ins_r} == {"588427be"}
           and rp["n_new_points"] == 46 and dr["n_new_points"] == 46 and rp["schema"] == SCHEMA_S0R and rp["recenter_of"]["first_lattice_sha256"] == _sha(flat) and rp["recenter_of"]["first_plan_sha256"] == lat1["s0_plan_sha256"]
           and rp["addendum4_sha256"] == ADDENDUM4_SHA256 and not any(d_.startswith("LiCl") for d_ in os.listdir(S0r)), (len(ins_r), cnt_r, {runner_key(p) for p in ins_r}))
        geo_ok, frac_ok = True, True
        protos9, _ = s0_prototypes()
        for name, ph in rp["phases"].items():
            A1 = np.array(ph["ref_cell_A"]); f1 = rp["selection"][name]["first"]
            if ph["kind"] == "volume_eos":
                s_ = (lat1["phases"][name]["V0_A3"] / f1["V_ref_A3"]) ** (1 / 3)
                geo_ok = geo_ok and abs(abs(np.linalg.det(A1)) / lat1["phases"][name]["V0_A3"] - 1) < 1e-9 and np.allclose(A1, np.array(fpl["phases"][name]["ref_cell_A"]) * s_, atol=1e-9)
                frac_ok = frac_ok and _same_frac(_qe_frac(os.path.join(S0r, f"{name}_v+0", "scf.in")), protos9[name].get_scaled_positions(wrap=False))
            else:
                geo_ok = geo_ok and abs(np.linalg.norm(A1[0]) / lat1["phases"]["Li3P"]["a_A"] - 1) < 1e-9 and abs(np.linalg.norm(A1[2]) / lat1["phases"]["Li3P"]["c_A"] - 1) < 1e-9
                frac_ok = frac_ok and _same_frac(_qe_frac(os.path.join(S0r, "Li3P_a+0_c+0", "scf.in")), li3p_ideal().get_scaled_positions(wrap=False))
            geo_ok = geo_ok and ph["k"] == list(kgrid(A1)) and [p["tag"] for p in ph["points"]] == [p["tag"] for p in fpl["phases"][name]["points"]]
        ck("② ③ 새 가운데 셀 = 첫 판 맞춤 극소 (입방 부피 = BM3 V₀ · 등방 · Li₃P a · c = 2 차 극소) · k = 새 셀의 0.20 규칙 · 같은 점 이름", geo_ok)
        ck("② 등방 축척 · 원자 분수 좌표 그대로 (새 가운데 점 scf.in ↔ 원형 · Li₂S · Li₁₅Ag · Li₃P)", frac_ok)
        for nm, call, word in (("같은 s0r 에 두 번", lambda: s0_recenter(S0d, S0r, P4, flat), "이미"),
                               ("다시 잰 판 (s0r) 을 다시", lambda: s0_recenter(S0r, os.path.join(T, "y", "s0r"), P4, flat), "한 번만")):
            ck(f"⛔음성 다시 재기: {nm} → 거부", _refuse(call, word))
        ren = os.path.join(T, "renamed"); os.makedirs(ren); shutil.copy(os.path.join(S0r, "s0r_plan.json"), os.path.join(ren, "s0_plan.json"))
        ck("⛔음성 다시 재기: 이름만 s0_plan.json 으로 바꾼 다시 잰 판 → 거부 (한 번만)", _refuse(lambda: s0_recenter(ren, os.path.join(T, "z", "s0r"), P4, flat), "한 번만"))
        two = os.path.join(T, "two"); os.makedirs(two); shutil.copy(os.path.join(S0d, "s0_plan.json"), two); open(os.path.join(two, "s0b_plan.json"), "w").write("{}")
        ck("⛔음성 다시 재기: 첫 판 계획이 둘 (s0 · s0b) → 거부", _refuse(lambda: s0_recenter(two, os.path.join(T, "w", "s0r"), P4, flat), "하나여야"))
        # 모으기 (새 점만) · 거부
        _fake_scan(S0r, rp, {"Li_bcc": 1.01, "Li15Ag": 0.99, "Li2S": 1.012}, (0.004, -0.003))
        rl = s0_collect(S0r, "s0r"); rlat = os.path.join(R3, "s0r_lattice.json"); _jdump(rl, rlat)
        A3n = np.array(rp["phases"]["Li3P"]["ref_cell_A"])
        V0ok = all(abs(rl["phases"][k]["V0_A3"] / (r_ * abs(np.linalg.det(np.array(rp["phases"][k]["ref_cell_A"])))) - 1) < 1e-6 for k, r_ in (("Li_bcc", 1.01), ("Li15Ag", 0.99), ("Li2S", 1.012)))
        ck("④ 다시 잰 판 모으기 (새 점만): 네 상 PASS · 점 7 · 25 · V₀ = 새 가운데 × 1.01 · 0.99 · 1.012 · Li₃P 극소 = 새 가운데 × (1.004, 0.997) (첫 판 점이 섞이면 어긋난다) · 첫 판 기준 배율 · 결속",
           {k: v["gate"] for k, v in rl["phases"].items()} == {"Li_bcc": "PASS", "Li15Ag": "PASS", "Li2S": "PASS", "Li3P": "PASS"} and V0ok
           and [rl["phases"][k]["n_ok"] for k in ("Li_bcc", "Li3P")] == [7, 25] and rl["schema"] == SCHEMA_LAT_R and rl["recenter_of"] == rp["recenter_of"]
           and abs(rl["phases"]["Li3P"]["a_A"] / (1.004 * np.linalg.norm(A3n[0])) - 1) < 1e-6 and abs(rl["phases"]["Li3P"]["c_A"] / (0.997 * np.linalg.norm(A3n[2])) - 1) < 1e-6
           and abs(rl["phases"]["Li_bcc"]["scale_vs_first_ref"] ** 3 * rp["selection"]["Li_bcc"]["first"]["V_ref_A3"] / rl["phases"]["Li_bcc"]["V0_A3"] - 1) < 1e-9,
           {k: v["gate"] for k, v in rl["phases"].items()})
        rpt = open(os.path.join(S0r, "s0r_plan.json"), encoding="utf-8").read()
        for nm, mut, word in (("계획의 덧붙임 4 지문이 다름", lambda d_: d_.update(addendum4_sha256="0" * 64), "덧붙임 4 지문"),
                              ("점 있는 상 ≠ 고른 상 (LiCl 을 고른 것으로)", lambda d_: d_["selection"]["LiCl"].update(selected=True), "고르기와 다르다")):
            d_ = json.loads(rpt); mut(d_); _jdump(d_, os.path.join(S0r, "s0r_plan.json"))
            ck(f"⛔음성 다시 잰 판 모으기: {nm} → 거부", _refuse(lambda: s0_collect(S0r, "s0r"), word))
        open(os.path.join(S0r, "s0r_plan.json"), "w", encoding="utf-8").write(rpt)
        ck("⛔음성 다시 잰 판 격자 (s0r) 를 load_lattice 에 그대로 → 거부 (합친 파일만)", _refuse(lambda: load_lattice(rlat), "--s0_merge"))
        # 합치기 · 읽기
        mfile = os.path.join(R3, "s0_lattice_merged.json")
        M = s0_merge(flat, rlat, mfile)
        src9 = M["merged"]["phase_source"]
        ck("⑥ 합치기: 출처 (bcc Li · Li₁₅Ag · Li₂S · Li₃P = s0r · LiCl = s0) · 다섯 PASS · 첫 판 schema · 지금 판 · 두 격자 · 두 계획 · 덧붙임 4 sha256 · 첫 판 FAIL 기록 · 표지",
           src9 == {"Li_bcc": "s0r", "Li15Ag": "s0r", "Li2S": "s0r", "Li3P": "s0r", "LiCl": "s0"} and all(v["gate"] == "PASS" for v in M["phases"].values())
           and M["schema"] == SCHEMA_LAT and M["prereg_sha256"] == PREREG_SHA256 and M["merged"]["first_lattice_sha256"] == _sha(flat)
           and M["merged"]["recenter_lattice_sha256"] == _sha(rlat) and M["merged"]["recenter_plan_sha256"] == rl["s0r_plan_sha256"]
           and M["merged"]["first_plan_sha256"] == lat1["s0_plan_sha256"] == M["s0_plan_sha256"] and M["merged"]["addendum4_sha256"] == ADDENDUM4_SHA256
           and M["phases"]["Li_bcc"]["first_scan"]["gate"] == "FAIL" and "덧붙임 4" in M["merged"]["label"] and M["merged"]["first_prereg_accept"] == "지금 판", src9)
        Lm = load_lattice(mfile)
        ck("합친 격자 → load_lattice: 다시 잰 상 = 다시 잰 판 값 · LiCl = 첫 판 값 · 출처 · 표지 (계획 lattice.merged_from)",
           Lm["a_Li"] == rl["phases"]["Li_bcc"]["a_A"] and Lm["a_Li2S"] == rl["phases"]["Li2S"]["a_A"] and Lm["a_Li15Ag"] == rl["phases"]["Li15Ag"]["a_bcc_A"]
           and Lm["a_Li3P"] == rl["phases"]["Li3P"]["a_A"] and Lm["c_Li3P"] == rl["phases"]["Li3P"]["c_A"] and Lm["a_LiCl"] == lat1["phases"]["LiCl"]["a_A"]
           and Lm["merged_from"]["phase_source"] == src9 and Lm["source"].startswith("S0") and Lm["prereg_accept"] == "지금 판")
        argv0 = sys.argv
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                sys.argv = ["agc_li.py", "--s0_merge", flat, rlat, "--out", os.path.join(R3, "m_cli.json")]
                rc_m = main()
        finally:
            sys.argv = argv0
        ck("--s0_merge (CLI): 다섯 상 PASS → 종료 0 · 같은 출처", rc_m == 0 and json.load(open(os.path.join(R3, "m_cli.json"), encoding="utf-8"))["merged"]["phase_source"] == src9, rc_m)
        flat2 = os.path.join(R3, "lat_other.json"); _jdump(dict(lat1, note="다른 첫 판"), flat2)
        ck("⛔음성 합치기: 다른 첫 판 격자 (sha256 다름) → 거부 (섞지 않는다) · 아무것도 안 씀", _refuse(lambda: s0_merge(flat2, rlat, os.path.join(R3, "mx.json")), "섞지")
           and not os.path.exists(os.path.join(R3, "mx.json")))
        rlx = os.path.join(R3, "rl_x.json")

        def _rl(mut):
            d_ = json.loads(json.dumps(rl)); mut(d_); _jdump(d_, rlx); return rlx
        for nm, mut, word in (("고르기를 손댐 (LiCl 고름)", lambda d_: d_["selection"]["LiCl"].update(selected=True), "고르기가"),
                              ("다시 잰 판 사전등록이 옛 판", lambda d_: d_.update(prereg_sha256=OLD14), "지금 결속"),
                              ("다시 잰 판 덧붙임 지문이 다름", lambda d_: d_.update(addendum4_sha256="0" * 64), "지금 결속"),
                              ("첫 판 계획 기록이 다름", lambda d_: d_["recenter_of"].update(first_plan_sha256="0" * 64), "첫 판 기록"),
                              ("고른 상 하나가 다시 잰 판에 없음 (Li₂S)", lambda d_: d_["phases"].pop("Li2S"), "고른 상"),
                              ("짝이 아닌 다시 잰 판 (s0br schema)", lambda d_: d_.update(schema=SCHEMA_LAT_BR), "짝이 아니다")):
            ck(f"⛔음성 합치기: {nm} → 거부", _refuse(lambda: s0_merge(flat, _rl(mut), os.path.join(R3, "mx.json")), word))
        ck("⛔음성 합치기: 합친 파일을 첫 판으로 → 거부", _refuse(lambda: s0_merge(mfile, rlat, os.path.join(R3, "mx.json")), "합친 파일은 다시 합치지"))
        ck("⛔음성 덧붙임 4 결정 proposed → 합치기 거부", _patched("decision_states", prop4, lambda: s0_merge(flat, rlat, os.path.join(R3, "mx.json")), "active"))
        ck("⛔음성 덧붙임 4 결정 proposed → 합친 격자 읽기 (load_lattice) 거부", _patched("decision_states", prop4, lambda: load_lattice(mfile), "active"))
        Md = json.load(open(mfile, encoding="utf-8")); mx = os.path.join(R3, "m_x.json")

        def _mm(mut):
            d_ = json.loads(json.dumps(Md)); mut(d_); _jdump(d_, mx); return mx

        def _flip_src(d_):
            d_["merged"]["phase_source"]["LiCl"] = "s0r"; d_["phases"]["LiCl"]["source"] = "s0r"; d_["phases"]["LiCl"]["first_scan"] = dict(d_["phases"]["LiCl"])
        for nm, mut, word in (("덧붙임 4 지문이 다름", lambda d_: d_["merged"].update(addendum4_sha256="0" * 64), "덧붙임 4 지문"),
                              ("다시 잰 판 격자 sha256 이 없음", lambda d_: d_["merged"].pop("recenter_lattice_sha256"), "다 적혀"),
                              ("묶임 끊김 (첫 판 격자 sha256 다름)", lambda d_: d_["merged"].update(first_lattice_sha256="1" * 64), "묶임"),
                              ("첫 판 계획 sha256 이 파일 칸과 다름", lambda d_: d_.update(s0_plan_sha256="2" * 64), "묶임"),
                              ("출처 칸과 상 기록이 다름", lambda d_: d_["merged"]["phase_source"].update(LiCl="s0r"), "출처가 맞지"),
                              ("출처가 ① 과 안 맞음 (안 고를 LiCl 을 s0r 로)", _flip_src, "고르기와 맞지"),
                              ("첫 판 사전등록 지문이 목록 밖", lambda d_: d_["merged"].update(first_prereg_sha256="70bc4909" + "0" * 56), "허용 목록")):
            ck(f"⛔음성 합친 격자 읽기: {nm} → 거부", _refuse(lambda: load_lattice(_mm(mut)), word))
        # ⑤ 다시 잰 상이 다시 FAIL (bcc Li 출력을 단조로 바꿈 — 위 시험 뒤)
        for p in rp["phases"]["Li_bcc"]["points"]:
            _fake_s0_out(os.path.join(S0r, p["dir"], "scf.out"), -p["V_A3"], p["V_A3"])
        rlf = s0_collect(S0r, "s0r"); rlatf = os.path.join(R3, "s0r_lattice_fail.json"); _jdump(rlf, rlatf)
        Mf = s0_merge(flat, rlatf, os.path.join(R3, "merged_fail.json"))
        ck("⑤ 다시 잰 상이 다시 FAIL → 라벨 'S0 FAIL' (다시 잰 판 · 합친 파일) · load_lattice 거부 (한 번만)", rlf["phases"]["Li_bcc"]["gate"] == "FAIL"
           and rlf["phases"]["Li_bcc"].get("label") == RC_LABEL_FAIL and Mf["phases"]["Li_bcc"].get("label") == RC_LABEL_FAIL
           and _refuse(lambda: load_lattice(os.path.join(R3, "merged_fail.json")), "PASS"))
        # 합치지 않은 첫 판 (다섯 PASS) · 다시 잴 상 없음 · 창 끝 거부 · INCOMPLETE
        R4 = os.path.join(T, "run4"); S4 = os.path.join(R4, "s0")
        p4 = s0_inputs(S4, P4); _fake_scan(S4, p4, {"Li_bcc": 1.0, "Li15Ag": 1.0, "Li2S": 1.0, "LiCl": 1.0}, (0.0, 0.0))
        l4 = s0_collect(S4); lat4 = os.path.join(R4, "s0_lattice.json"); _jdump(l4, lat4)
        ck("합치지 않은 첫 판 (다섯 PASS · 모두 창 안쪽) → load_lattice 그대로 받는다", load_lattice(lat4)["source"].startswith("S0"))
        ck("⛔음성 다시 재기: 다섯 상 PASS · 창 안쪽 → '다시 잴 상 없음' 거부 · 아무것도 안 씀",
           _refuse(lambda: s0_recenter(S4, os.path.join(R4, "s0r"), P4, lat4), "다시 잴 상 없음") and not os.path.exists(os.path.join(R4, "s0r")))
        le = os.path.join(R4, "lat_edge.json")
        for nm, mut in (("Li₂S V₀ 0.95 V_ref (아래 끝 한 칸 안)", lambda d_: d_["phases"]["Li2S"].update(scale_vs_ref=0.95 ** (1 / 3))),
                        ("Li₂S V₀ 1.05 V_ref (위 끝 한 칸 안)", lambda d_: d_["phases"]["Li2S"].update(scale_vs_ref=1.05 ** (1 / 3))),
                        ("Li₃P a/a₀ − 1 = 0.015", lambda d_: d_["phases"]["Li3P"].update(a_A=d_["phases"]["Li3P"]["a_A"] * 1.015))):
            d_ = json.loads(json.dumps(l4)); mut(d_); _jdump(d_, le)
            ck(f"⛔음성 합치지 않은 첫 판 파일 (PASS): {nm} → load_lattice 거부 (덧붙임 4 ① (b) · ⑥)", _refuse(lambda: load_lattice(le), "창 끝"))
        os.remove(os.path.join(S4, "Li2S_v+2", "scf.out")); _jdump(s0_collect(S4), lat4)
        ck("⛔음성 다시 재기: 첫 판에 INCOMPLETE 상 → 거부 (다시 가운데로 안 잡는다) · 아무것도 안 씀",
           _refuse(lambda: s0_recenter(S4, os.path.join(R4, "s0r"), P4, lat4), "다시 돌리는") and not os.path.exists(os.path.join(R4, "s0r")))
        # 이동 한계 (Li₁₅Ag V₀ 0.80 · Li₃P a −6.5 %) → 라벨 · 점 없음 · 합친 파일 PASS 아님
        R5 = os.path.join(T, "run5"); S5, S5r = os.path.join(R5, "s0"), os.path.join(R5, "s0r")
        p5 = s0_inputs(S5, P4); _fake_scan(S5, p5, {"Li_bcc": 0.907, "Li15Ag": 0.80, "Li2S": 0.947, "LiCl": 0.972}, (-0.065, -0.0313))
        lat5 = os.path.join(R5, "s0_lattice.json"); _jdump(s0_collect(S5), lat5)
        b_ = io.StringIO()
        try:
            with contextlib.redirect_stdout(b_):
                sys.argv = ["agc_li.py", "--s0_recenter", S5, "--out", S5r, "--pseudo_dir", P4, "--lattice", lat5, "--dry_run"]
                rc_d = main()
        finally:
            sys.argv = argv0
        ck("--s0_recenter --dry_run (CLI): 종료 0 · 아무것도 안 씀 · 상마다 고르기 줄 · 한계 라벨 줄 · 만들 점 14 · 에너지 없음", rc_d == 0 and not os.path.exists(S5r) and "미리 보기" in b_.getvalue()
           and "만들 새 점 14 개" in b_.getvalue()
           and "LiCl: 그대로" in b_.getvalue() and RC_LABEL_LIMIT in b_.getvalue() and "eV" not in b_.getvalue(), b_.getvalue()[-400:])
        rp5 = s0_recenter(S5, S5r, P4, lat5); s5 = rp5["selection"]
        ck("② 이동 한계: Li₁₅Ag V₀ 0.80 (|−0.20| > 0.18) · Li₃P a −6.5 % (> 6 %) → 라벨 'S0 창 이동 한계' · 값을 자르지 않음 · 그 상 점 없음 (bcc Li · Li₂S 14 점)",
           s5["Li15Ag"]["label"] == RC_LABEL_LIMIT and s5["Li3P"]["label"] == RC_LABEL_LIMIT and abs(s5["Li15Ag"]["center"]["Vc_over_Vref"] - 0.80) < 1e-5
           and abs(s5["Li3P"]["center"]["a_over_a0"] - 0.935) < 1e-6 and set(rp5["phases"]) == {"Li_bcc", "Li2S"} and sum(len(v["points"]) for v in rp5["phases"].values()) == 14
           and not any(d_.startswith(("Li15Ag", "Li3P")) for d_ in os.listdir(S5r)), {k: s.get("label") for k, s in s5.items()})
        _fake_scan(S5r, rp5, {"Li_bcc": 1.0, "Li2S": 1.0})
        rlat5 = os.path.join(R5, "s0r_lattice.json")
        b_ = io.StringIO()
        try:
            with contextlib.redirect_stdout(b_):
                sys.argv = ["agc_li.py", "--s0r_collect", S5r, "--out", rlat5]
                rc_c5 = main()
        finally:
            sys.argv = argv0
        rl5 = json.load(open(rlat5, encoding="utf-8"))
        ck("--s0r_collect (CLI): s0r 격자 · 라벨 상이 있으면 종료 1 · 게이트 줄만 (값 없음)", rc_c5 == 1 and rl5["schema"] == SCHEMA_LAT_R and "게이트 S0 창 이동 한계" in b_.getvalue()
           and "eV" not in b_.getvalue(), b_.getvalue()[-300:])
        M5 = s0_merge(lat5, rlat5, os.path.join(R5, "merged.json"))
        ck("한계 라벨 상 → 다시 잰 판 (게이트 = 라벨 · 점 0) → 합친 파일 Li₁₅Ag · Li₃P PASS 아님 · bcc Li · Li₂S PASS", rl5["phases"]["Li15Ag"]["gate"] == RC_LABEL_LIMIT
           and rl5["phases"]["Li3P"]["n_points"] == 0 and M5["phases"]["Li15Ag"]["gate"] == RC_LABEL_LIMIT and M5["phases"]["Li3P"]["gate"] == RC_LABEL_LIMIT
           and M5["phases"]["Li_bcc"]["gate"] == "PASS" and M5["phases"]["Li2S"]["gate"] == "PASS", {k: v["gate"] for k, v in M5["phases"].items()})
        ck("⛔음성 합친 격자에 한계 라벨 상 → load_lattice 거부 (그 격자가 필요한 쌍은 만들지 않는다)", _refuse(lambda: load_lattice(os.path.join(R5, "merged.json")), "PASS"))
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                sys.argv = ["agc_li.py", "--s0_merge", lat5, rlat5, "--out", os.path.join(R5, "m_cli.json")]
                rc_m5 = main()
        finally:
            sys.argv = argv0
        ck("--s0_merge (CLI): PASS 아닌 상 → 종료 1 (보내지 않는다)", rc_m5 == 1, rc_m5)
        # 맞춤 실패 가지 (bcc Li E = +V → BM3 V₀ 음수 = NaN · Li₃P 안장 = 헤시안 양정치 아님) — 첫 판 출력의 가장 낮은 점에서 한 칸
        R7 = os.path.join(T, "run7"); S7 = os.path.join(R7, "s0")
        p7 = s0_inputs(S7, P4); _fake_scan(S7, p7, {"Li_bcc": 1.0, "Li15Ag": 1.0, "Li2S": 1.0, "LiCl": 1.0})
        for p in p7["phases"]["Li_bcc"]["points"]:
            _fake_s0_out(os.path.join(S7, p["dir"], "scf.out"), p["V_A3"], p["V_A3"])
        A7 = np.array(p7["phases"]["Li3P"]["ref_cell_A"]); a7, c7 = np.linalg.norm(A7[0]), np.linalg.norm(A7[2])
        for p in p7["phases"]["Li3P"]["points"]:
            _fake_s0_out(os.path.join(S7, p["dir"], "scf.out"), -3.0 * (a7 * (p["x"] - 0.005)) ** 2 + (c7 * p["y"]) ** 2, p["V_A3"])
        lat7 = os.path.join(R7, "s0_lattice.json"); l7 = s0_collect(S7); _jdump(l7, lat7)
        d7 = s0_recenter(S7, os.path.join(R7, "s0r"), P4, lat7, dry_run=True)["selection"]
        ck("② 맞춤 실패 가지 (첫 판 출력): bcc Li V₀ NaN → 가장 낮은 점 (−6 %) 에서 한 칸 → 0.92 · Li₃P 안장 → 가장 낮은 격자점 (a −2 % · c 0) 에서 a 만 한 칸 → (0.97, 1.0)",
           not math.isfinite(l7["phases"]["Li_bcc"]["V0_A3"]) and not l7["phases"]["Li3P"]["hessian_pos_def"] and abs(d7["Li_bcc"]["center"]["Vc_over_Vref"] - 0.92) < 1e-12
           and abs(d7["Li3P"]["center"]["a_over_a0"] - 0.97) < 1e-12 and abs(d7["Li3P"]["center"]["c_over_c0"] - 1.0) < 1e-12
           and {k for k, s in d7.items() if s["selected"]} == {"Li_bcc", "Li3P"}, {k: s.get("center") for k, s in d7.items()})
        # S0b (⑦) — Li₃Ag 창 끝 → s0br → 합친 S0b 격자 → B8a 읽기
        R6 = os.path.join(T, "run6"); S6, S6r = os.path.join(R6, "s0b"), os.path.join(R6, "s0br")
        sb6 = s0b_inputs(S6, P4, LIDIR); _fake_scan(S6, sb6, {"Li3Ag": 0.95})
        l6 = s0_collect(S6, "s0b"); lat6 = os.path.join(R6, "s0b_lattice.json"); _jdump(l6, lat6)
        ck("S0b 첫 판 (합성): Li₃Ag PASS · V₀ 0.95 V_ref (창 끝 한 칸 안)", l6["phases"]["Li3Ag"]["gate"] == "PASS", l6["phases"]["Li3Ag"].get("gate"))
        ck("⛔음성 합치지 않은 S0b 파일인데 Li₃Ag 창 끝 → load_s0b_lattice 거부 (⑦ · 그 격자로 B8a 를 안 만든다)", _refuse(lambda: load_s0b_lattice(lat6), "창 끝"))
        ck("⛔음성 S0b 다시 재기: --li3ag_dir 없음 → 거부", _refuse(lambda: s0_recenter(S6, S6r, P4, lat6), "li3ag_dir"))
        ck("⛔음성 S0b 다시 재기: 폴더 이름 s0r (s0br 아님) → 거부", _refuse(lambda: s0_recenter(S6, os.path.join(R6, "s0r"), P4, lat6, li3ag_dir=LIDIR), "'s0br'"))
        sb_txt = open(os.path.join(S6, "s0b_plan.json"), encoding="utf-8").read()
        sbj = json.loads(sb_txt); sbj["li3ag"]["prim_sha256"] = "0" * 64; _jdump(sbj, os.path.join(S6, "s0b_plan.json"))
        lat6x = os.path.join(R6, "lat6x.json"); _jdump(s0_collect(S6, "s0b"), lat6x)
        r_prim = _refuse(lambda: s0_recenter(S6, S6r, P4, lat6x, li3ag_dir=LIDIR), "원시 셀")
        open(os.path.join(S6, "s0b_plan.json"), "w", encoding="utf-8").write(sb_txt)
        ck("⛔음성 S0b 다시 재기: 첫 판 계획의 구조 (prim sha256) ≠ 받은 Li₃Ag → 거부 · 아무것도 안 씀", r_prim and not os.path.exists(S6r)
           and _sha(os.path.join(S6, "s0b_plan.json")) == l6["s0b_plan_sha256"])
        ck("⛔음성 S0b 다시 재기: 규칙 (a) 불통과 → 거부 · 아무것도 안 씀", _patched("rule_a_bcc", lambda at, **k: {"pass": False}, lambda: s0_recenter(S6, S6r, P4, lat6, li3ag_dir=LIDIR), "규칙 (a)")
           and not os.path.exists(S6r))
        rp6 = s0_recenter(S6, S6r, P4, lat6, li3ag_dir=LIDIR)
        in6 = sorted(os.path.join(S6r, p["dir"], "scf.in") for p in rp6["phases"]["Li3Ag"]["points"])
        A6 = np.array(rp6["phases"]["Li3Ag"]["ref_cell_A"])
        ck("⑦ S0b 다시 재기: Li₃Ag 7 점 · s0br schema · 설정 키 588427be · k = 새 셀 0.20 규칙 · 새 가운데 부피 = 첫 판 V₀ · 원자 분수 좌표 그대로 · 구조 기록 그대로",
           len(in6) == 7 and rp6["schema"] == SCHEMA_S0BR and {runner_key(p) for p in in6} == {"588427be"} and rp6["phases"]["Li3Ag"]["k"] == list(kgrid(A6))
           and abs(abs(np.linalg.det(A6)) / l6["phases"]["Li3Ag"]["V0_A3"] - 1) < 1e-9 and rp6["li3ag"] == sb6["li3ag"]
           and _same_frac(_qe_frac(os.path.join(S6r, "Li3Ag_v+0", "scf.in")), read(os.path.join(LIDIR, "li3ag_mp-865875_prim.vasp")).get_scaled_positions(wrap=False)),
           (len(in6), {runner_key(p) for p in in6}))
        _fake_scan(S6r, rp6, {"Li3Ag": 1.01})
        rl6 = s0_collect(S6r, "s0br"); rlat6 = os.path.join(R6, "s0br_lattice.json"); _jdump(rl6, rlat6)
        ck("⛔음성 다시 잰 판 격자 (s0br) 를 load_s0b_lattice 에 그대로 → 거부", _refuse(lambda: load_s0b_lattice(rlat6), "--s0_merge"))
        ck("⛔음성 합치기: 첫 판 S0b 격자 + 다섯 상 다시 잰 판 (s0r) → 거부 (짝이 아니다)", _refuse(lambda: s0_merge(lat6, rlat, os.path.join(R6, "mx.json")), "짝이 아니다"))
        rx6 = os.path.join(R6, "rl6_x.json"); d6 = json.loads(json.dumps(rl6)); d6["li3ag"]["material_id"] = "mp-aaa"; _jdump(d6, rx6)
        ck("⛔음성 합치기 (S0b): 다시 잰 판의 Li₃Ag 구조 기록이 다름 → 거부", _refuse(lambda: s0_merge(lat6, rx6, os.path.join(R6, "mx.json")), "구조 기록"))
        m6 = os.path.join(R6, "s0b_lattice_merged.json"); M6 = s0_merge(lat6, rlat6, m6)
        S8m = load_s0b_lattice(m6)
        Vp = abs(np.linalg.det(read(os.path.join(LIDIR, "li3ag_mp-865875_prim.vasp")).cell.array))
        try:
            b8a_period(dict(L0, a_Li3Ag_bcc=S8m["a_Li3Ag_bcc"], li3ag_scale=S8m["li3ag_scale"], li3ag_prim_poscar=text8)); per_ok = True
        except SlabError:
            per_ok = False
        ck("⑦ S0b 합치기 → load_s0b_lattice 받는다 · a = 다시 잰 판 값 · 배율 = 받은 원시 셀 기준 (배율³ × V_prim = V₀) · B8a 상대 (b8a_period) 가 그 배율 · a 를 받는다",
           M6["schema"] == SCHEMA_LAT_B and M6["merged"]["phase_source"] == {"Li3Ag": "s0br"} and S8m["a_Li3Ag_bcc"] == rl6["phases"]["Li3Ag"]["a_bcc_A"]
           and abs(S8m["li3ag_scale"] ** 3 * Vp / rl6["phases"]["Li3Ag"]["V0_A3"] - 1) < 1e-9 and per_ok and M6["li3ag"] == l6["li3ag"], (S8m.get("li3ag_scale"), per_ok))
        ck("⛔음성 덧붙임 4 결정 proposed → 합친 S0b 격자 읽기 (load_s0b_lattice) 거부", _patched("decision_states", prop4, lambda: load_s0b_lattice(m6), "active"))
    # ⑩ 덧붙임 5 — 결속 (파일 · 결정 · 원장) · 문구 대조 · 계획 거부 · _plan 거부 (지문 · 쌍) · B4 판 (LiCl(110)) 음성 · E2 초격자 (일반 꼴) · B6 큐 순서 · _is_b6
    txt5 = open(os.path.join(REPO, ADDENDUM5_FILE), encoding="utf-8").read()
    ck("덧붙임 5 결속: 파일 sha256 · 결정 active · 원장 항목 addendum_sha256 = 결속", check_addendum5() == ADDENDUM5_SHA256)
    for ok, phrase in ADDENDUM5_TEXT_CHECKS:
        ck(f"상수 ↔ 덧붙임 5 문구 '{phrase[:40]}'", ok and phrase in txt5, phrase)
    bad5 = txt5.replace("라벨 'Li(100) — 다른 쌍은 Li(110)'", "라벨 'Li(100)'")
    ck("⛔음성 덧붙임 5 문구 대조: E2 라벨 문구가 바뀌면 그 대조만 빨강", addendum5_text_problems(txt5) == []
       and addendum5_text_problems(bad5) == ["라벨 'Li(100) — 다른 쌍은 Li(110)' (B1 과 같은 표지)"], addendum5_text_problems(bad5))
    led = json.load(open(os.path.join(REPO, "db", "governance", "decisions.json"), encoding="utf-8"))
    with tempfile.TemporaryDirectory() as T:
        os.makedirs(os.path.join(T, "db", "properties")); os.makedirs(os.path.join(T, "db", "governance"))

        def _led(**upd):
            d_ = json.loads(json.dumps(led))
            for e_ in (d_["decisions"] if isinstance(d_, dict) else d_):
                if e_.get("id") == ADDENDUM5_DECISION:
                    e_.update(upd)
            return d_
        for nm, body, ledger, word in (("덧붙임 파일 한 글자 바뀜 (상한 10 → 21)", txt5.replace("10 → 20", "10 → 21", 1), _led(), "비준 판"),
                                       ("결정 proposed (원장을 고친 임시 복사본)", txt5, _led(decision_state="proposed"), "active"),
                                       ("원장 항목의 addendum_sha256 이 다른 판 (원장 임시 복사본)", txt5, _led(addendum_sha256="0" * 64), "다른 판"),
                                       ("같은 파일 · 원장 그대로 (대조군 — 받아야 한다)", txt5, _led(), None)):
            open(os.path.join(T, ADDENDUM5_FILE), "w", encoding="utf-8").write(body)
            _jdump(ledger, os.path.join(T, "db", "governance", "decisions.json"))
            if word is None:
                ck(f"덧붙임 5 결속 (임시 저장소): {nm}", check_addendum5(T) == ADDENDUM5_SHA256)
            else:
                ck(f"⛔음성 덧붙임 5 결속: {nm} → 거부", _refuse(lambda: check_addendum5(T), word))
    prop5 = lambda ids, repo=REPO: {i: ("proposed" if i == ADDENDUM5_DECISION else "active") for i in ids}     # noqa: E731
    with tempfile.TemporaryDirectory() as T:
        r10 = os.path.join(T, "run")
        ck("⛔음성 계획: 덧붙임 5 결정 proposed → make_plan 거부 · 계획 안 씀", _patched("decision_states", prop5,
           lambda: make_plan(r10, None, allow_provisional=True, test_lattice=LT), "active") and not os.path.exists(os.path.join(r10, "plan.json")))
        ck("⛔음성 계획: 덧붙임 5 지문 (도구 상수) 이 파일과 다름 → make_plan 거부 · 계획 안 씀", _patched("ADDENDUM5_SHA256", "0" * 64,
           lambda: make_plan(r10, None, allow_provisional=True, test_lattice=LT), "비준 판") and not os.path.exists(os.path.join(r10, "plan.json")))
        make_plan(r10, None, allow_provisional=True, test_lattice=LT)
        pj10 = open(os.path.join(r10, "plan.json"), encoding="utf-8").read()
        for nm, mut, word in (("덧붙임 5 지문이 없음 (덧붙임 5 전 계획)", lambda d_: d_.pop("addendum5_sha256"), "덧붙임 5 지문"),
                              ("덧붙임 5 지문이 다름", lambda d_: d_.update(addendum5_sha256="0" * 64), "덧붙임 5 지문"),
                              ("쌍에 B5ctl 이 있음 (덧붙임 5 ② 앞 계획)", lambda d_: d_["pairs"].update(B5ctl=dict(d_["pairs"]["B5"])), "B5ctl"),
                              ("쌍 하나가 빠짐 (B6)", lambda d_: d_["pairs"].pop("B6"), "도구 쌍")):
            d_ = json.loads(pj10); mut(d_); _jdump(d_, os.path.join(r10, "plan.json"))
            ck(f"⛔음성 _plan: {nm} → 거부 (next_jobs 도 계획을 안 받는다)", _refuse(lambda: _plan(r10), word) and _refuse(lambda: next_jobs(r10), word))
        open(os.path.join(r10, "plan.json"), "w", encoding="utf-8").write(pj10)
        ck("_plan: 되돌린 계획은 받는다 · 다음 잡 P0 둘", _plan(r10)["addendum5_sha256"] == ADDENDUM5_SHA256 and next_jobs(r10) == ["P0__eos_Li15Ag", "P0__poisson"])
    # B4 판 음성 — 면 화학량론 검사 호출 · 주기 틀 (LiCl(100) 틀이면 거부)
    gB4T = pair_geometry("B4", LT)
    _lp = _G["licl110_period"]

    def _polar(a):
        per_ = dict(_lp(a)); z_, at_ = per_["planes"][0]
        per_["planes"] = [(z_, [("Li", f_) for _s, f_ in at_])]
        return per_
    ck("⛔음성 B4 판: 면마다 LiCl 이 아닌 주기 (Cl → Li 장난감) → partner_slab 이 면 화학량론 (plane_stoich_check) 에서 거부",
       _patched("licl110_period", _polar, lambda: partner_slab("B4", gB4T, LT), "화학량론"))
    ck("⛔음성 B4 주기: 법선 (001) · 옛 LiCl(100) 면내 틀로 바꾸면 licl110_period 가 거부 (rect(a, a/√2) · d₁₁₀ · 면 하나)",
       _patched("LICL110", ((0, 0, 1), (0.5, 0.5, 0.0), (-0.5, 0.5, 0.0)), lambda: licl110_period(5.0), "rect(a, a/√2)"))
    ck("⛔음성 B4 판: 맞춤 셀과 다른 면내 셀 (cell2 를 손댐) → 거부", _refuse(lambda: partner_slab("B4", dict(gB4T, cell2=np.asarray(gB4T["cell2"]) * 1.01), LT), "맞춤 셀과 다르다"))
    try:
        pick_row("B5ctl", LT); bad = False
    except SlabError as e:
        bad = B5CTL_LABEL in str(e)
    ck("⛔음성 덧붙임 5 표에 B5ctl 이 없다 → pick_row 거부 (라벨) · 모르는 표 이름 거부 · 쌍 기하도 '모르는 쌍'", bad and _refuse(lambda: match_table(LT, table="x"), "모른다")
       and _refuse(lambda: _pair_geometry("B5ctl", LT), "모르는 쌍"))

    # E2 초격자 — 원시 가장자리 칸 × 정수 행렬 (일반 꼴) ↔ 직접 만든 직사각 판 (옛 경로) · 시트/사슬 id · 감김 · 쌓임
    def _edge_set(sym, pos, lid, cell2):
        C2 = np.asarray(cell2, float)
        fr = np.linalg.solve(C2.T, np.asarray(pos)[:, :2].T).T
        fr = np.round(fr - np.floor(fr + 1e-9), 6) % 1.0
        return Counter((s, float(f[0]), float(f[1]), round(float(p[2]), 6), tuple(l_)) for s, f, p, l_ in zip(sym, fr, pos, lid))
    for nm, L_, tab in (("덧붙임 5 E2 (시험 격자 · Li(100) · 원시 칸 × 4)", LT, "a5"), ("사전등록 E2 (잠정 격자 · Li(110) · 원시 칸 × 2 — 옛 경로의 판)", L0, "prereg")):
        r_, P_, _Lf = pick_match("E2", L_, tab)
        Vr_ = r_["_Vr"]; K_ = B.int_matrix(P_, Vr_, "E2")
        g_ = {"P": P_, "Vr": Vr_, "M_P": K_.T, "cell2": Vr_.T}
        A_, m_, _k = partner_slab("E2", g_, L_)
        n_ = int(round(abs(np.linalg.det(K_))))
        sym_d, pos_d, rc_d, lid_d = zigzag_edge(L_["a_C"], n_, "AB", 3, d=L_["d_gr"])
        same_lat = round(abs(np.linalg.det(B.int_matrix(rc_d.T, Vr_, "E2 직사각")))) == 1
        fr_ = np.linalg.solve(np.asarray(g_["cell2"]).T, A_.get_positions()[:, :2].T).T
        ck(f"E2 초격자 {nm}: 원자 {len(A_)} = {n_} × 28 · 직접 만든 직사각 판과 같은 자리 (원소 · 셀 분수 · z · 시트/사슬 id) · 셀 안 감김 · 메타 지수",
           same_lat and len(A_) == 28 * n_ and _edge_set(A_.get_chemical_symbols(), A_.get_positions(), m_["layer_id"], g_["cell2"]) == _edge_set(sym_d, pos_d, lid_d, g_["cell2"])
           and (fr_ > -1e-9).all() and (fr_ < 1 - 1e-9).all() and m_["supercell_index"] == n_ and E2_LABEL in m_["term"], (nm, len(A_), n_))
    a_c, d_c = LT["a_C"], LT["d_gr"]
    Msh = np.array([[2, 0], [1, 2]])
    sym_s, pos_s, c2_s, lid_s = edge_supercell(a_c, "AB", 3, Msh, d=d_c)
    sym_1, pos_1, rc_1, lid_1 = zigzag_edge(a_c, 1, "AB", 3, d=d_c)
    prim = lambda sy, ps, li: Counter((s, round(float(p[0]) % a_c, 6) % round(a_c, 6), round(float(p[1]) % (2 * d_c), 6) % round(2 * d_c, 6), round(float(p[2]), 6), tuple(l_))   # noqa: E731
                                      for s, p, l_ in zip(sy, ps, li))
    frs = np.linalg.solve(np.asarray(c2_s).T, pos_s[:, :2].T).T
    ck("E2 초격자 (기운 정수 행렬 [[2,0],[1,2]]): 원자 4 × 28 · 원시 격자로 접으면 원시 칸의 자리가 4 번씩 (빠짐 · 겹침 없음) · 셀 안 감김 · 면내 셀 = M·원시",
       len(sym_s) == 4 * 28 and prim(sym_s, pos_s, lid_s) == Counter({k: 4 * v for k, v in prim(sym_1, pos_1, lid_1).items()})
       and (frs > -1e-9).all() and (frs < 1 - 1e-9).all() and np.allclose(c2_s, Msh @ rc_1), len(sym_s))
    gE = pair_geometry("E2", LT)
    for nm, gx, word in (("맞춤 상대 격자가 원시 가장자리 칸이 아님 (2a × 2d)", dict(gE, P=rect(2 * a_c, 2 * d_c)), "원시 가장자리 칸"),
                         ("면내 셀이 초격자와 다름 (cell2 를 손댐)", dict(gE, cell2=np.asarray(gE["cell2"]) * 1.01), "맞춤 셀과 다르다")):
        ck(f"⛔음성 E2 판: {nm} → 거부", _refuse(lambda: partner_slab("E2", gx, LT), word))
    # B6 큐 — _is_b6 (실제 잡 id 문법) · 합성 ready 목록 정렬
    pos6 = ["B6__A", "B6__B", "B6__r00", "B6__r22", "thick__B6__A", "thick__B6__B", "thick__B6__bound", "gamstr__B6", "g12__B6__A2", "g12__B6__B2"]
    neg6 = ["B5__A", "B5__r00", "B8a__A", "B8b__r00", "thick__B5__bound", "gamstr__B7", "g11__E1__A", "gam110__N05", "P0__poisson", "P0__poisson_B8a",
            "B60__A", "xB6__r00", "B6x__A", "thick__B66__A", "gamstr__B6b", "B1s__rigid_r00"]
    ck("_is_b6: B6 잡 id 꼴 (고립 · 위치 · 두께 · 변형본 · G12) 만 · 다른 쌍 · P0 · γ · 'B60' · 'xB6' · 'B6x' 꼴은 아니다", all(_is_b6(x) for x in pos6)
       and not any(_is_b6(x) for x in neg6), [x for x in pos6 if not _is_b6(x)] + [x for x in neg6 if _is_b6(x)])
    synth = [{"id": i_, "phase": ph_} for i_, ph_ in (("B6__A", "P1"), ("B8a__A", "P1"), ("B3__A", "P1"), ("gamstr__B6", "P5"), ("thick__B8a__A", "P5"),
                                                    ("thick__B3__A", "P5"), ("P0__poisson_B8a", "P0"), ("g12__B6__A2", "P5"), ("gam110__N05", "P1"), ("B6__r00", "P2"))]
    order = [j["id"] for j in sorted(synth, key=_queue_key)]
    ck("큐 정렬 (합성 ready 목록 · 덧붙임 5 ③): 다른 쌍 (상 순서) → B8a → B6 맨 뒤", order == ["B3__A", "gam110__N05", "thick__B3__A", "P0__poisson_B8a", "B8a__A",
                                                                                   "thick__B8a__A", "B6__A", "B6__r00", "g12__B6__A2", "gamstr__B6"], order)
    print(f"{'✅' if n_bad == 0 else '⛔'} agc_li selftest {n_ok}/{n_ok + n_bad} 통과")
    return 0 if n_bad == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--s0_inputs", action="store_true"); ap.add_argument("--s0_collect", metavar="DIR")
    ap.add_argument("--s0b_inputs", action="store_true"); ap.add_argument("--s0b_collect", metavar="DIR")
    ap.add_argument("--s0_recenter", metavar="FIRST_DIR"); ap.add_argument("--s0r_collect", metavar="DIR"); ap.add_argument("--s0br_collect", metavar="DIR")
    ap.add_argument("--s0_merge", nargs=2, metavar=("FIRST_LATTICE", "RECENTER_LATTICE"))
    ap.add_argument("--append_b8a", metavar="RUN"); ap.add_argument("--s0b_lattice"); ap.add_argument("--dry_run", action="store_true")
    ap.add_argument("--pseudo_dir"); ap.add_argument("--li3ag_dir")
    ap.add_argument("--fetch_li3ag", action="store_true"); ap.add_argument("--li3ag_report", action="store_true"); ap.add_argument("--out_dir")
    ap.add_argument("--match", action="store_true"); ap.add_argument("--lattice")
    ap.add_argument("--plan", metavar="RUN"); ap.add_argument("--next_jobs", metavar="RUN"); ap.add_argument("--one", action="store_true")
    ap.add_argument("--run_job", nargs=2, metavar=("RUN", "JOB"))
    ap.add_argument("--status", metavar="RUN"); ap.add_argument("--verify", metavar="RUN"); ap.add_argument("--readout", metavar="RUN")
    ap.add_argument("--out")
    ap.add_argument("--calc", choices=["uma", "lj"], default="uma"); ap.add_argument("--device", default="cuda")
    ap.add_argument("--d3", choices=["auto", "dftd3", "torch_dftd", "dftd3_cli", "none"], default="auto")
    ap.add_argument("--vram_cap_mib", type=float); ap.add_argument("--gpu_kill_total_mib", type=int); ap.add_argument("--gpu_start_max_mib", type=int)
    ap.add_argument("--gpu_wait_s", type=int, default=3600); ap.add_argument("--progress_s", type=float, default=60.0)
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    if a.s0_inputs:
        if not (a.out and a.pseudo_dir):
            ap.error("--s0_inputs 에는 --out · --pseudo_dir")
        p = s0_inputs(a.out, a.pseudo_dir, a.li3ag_dir)
        for k, v in p["phases"].items():
            print(f"  {k}: 점 {len(v['points'])} · 원자 {v['n_atoms']} · k {' '.join(map(str, v['k']))}")
        print(f"→ {a.out}/s0_plan.json (입력 {sum(len(v['points']) for v in p['phases'].values())} 개 · relax 고정셀 · 실행기 tools/doping/run_force_check_scf.sh)")
        return 0
    if a.s0_collect or a.s0b_collect or a.s0r_collect or a.s0br_collect:
        if not a.out:
            ap.error("--s0_collect · --s0b_collect · --s0r_collect · --s0br_collect 에는 --out")
        kind, d_ = next((k, v) for k, v in (("s0", a.s0_collect), ("s0b", a.s0b_collect), ("s0r", a.s0r_collect), ("s0br", a.s0br_collect)) if v)
        r = s0_collect(d_, kind)
        _jdump(r, a.out)
        for k, v in r["phases"].items():
            print(f"  {k}: {v['n_ok']}/{v['n_points']} 점 · 게이트 {v['gate']}" + (f" · 문제 {len(v['problems'])}" if v.get("problems") else "")
                  + (f" · 라벨 {v['label']}" if v.get("label") and v["label"] != v["gate"] else ""))
        print(f"→ {a.out} (격자 · 에너지 값은 파일에만 — 화면에 안 찍는다)")
        return 0 if all(v["gate"] == "PASS" for v in r["phases"].values()) else 1
    if a.s0_recenter:
        if not (a.out and a.pseudo_dir and a.lattice):
            ap.error("--s0_recenter 에는 --out <RUN>/s0r (S0b 는 s0br) · --pseudo_dir (첫 판과 같은 것) · --lattice <첫 판 격자> (S0b 는 --li3ag_dir 도)")
        p = s0_recenter(a.s0_recenter, a.out, a.pseudo_dir, a.lattice, li3ag_dir=a.li3ag_dir, dry_run=a.dry_run)
        for k, s in p["selection"].items():
            c = s.get("center") or {}
            if not s["selected"]:
                print(f"  {k}: 그대로 — {s['rule']}")
            elif s.get("label"):
                print(f"  {k}: 고름 ({s['rule']}) → ⚠ {s['label']} ({c.get('branch')}) — 점 없음 · 사용자에게")
            else:
                where = (f"V_c/V_ref {c['Vc_over_Vref']:.4f}" if "Vc_over_Vref" in c else f"a/a₀ {c['a_over_a0']:.4f} · c/c₀ {c['c_over_c0']:.4f}")
                ph = p["phases"].get(k) or {}
                print(f"  {k}: 고름 ({s['rule']}) → 새 가운데 {where} ({c['branch']})" + (f" · 점 {len(ph['points'])} · k {' '.join(map(str, ph['k']))}" if ph else ""))
        print(f"→ {'미리 보기 — 아무것도 안 썼다' if a.dry_run else a.out + '/' + RC_FILES[RC_KIND[p['recenter_of']['kind']]][0]} "
              f"({'만들 ' if a.dry_run else ''}새 점 {p['n_new_points']} 개 · 첫 판과 같은 함수 · 같은 설정 · 실행기 tools/doping/run_force_check_scf.sh · 덧붙임 4)")
        return 0
    if a.s0_merge:
        if not a.out:
            ap.error("--s0_merge 에는 --out <합친 격자 json>")
        r = s0_merge(a.s0_merge[0], a.s0_merge[1], a.out)
        src = r["merged"]["phase_source"]
        for k, v in r["phases"].items():
            print(f"  {k}: 출처 {src[k]} · 게이트 {v['gate']}" + (f" · 라벨 {v['label']}" if v.get("label") and v["label"] != v["gate"] else ""))
        ok = all(v["gate"] == "PASS" for v in r["phases"].values())
        print(f"→ {a.out} ({'모든 상 PASS — 보낼 수 있다' if ok else 'PASS 아닌 상이 있다 — 보내지 않는다 (사용자에게 · 덧붙임 4 ⑤)'} · 격자 값은 파일에만)")
        return 0 if ok else 1
    if a.s0b_inputs:
        if not (a.out and a.pseudo_dir and a.li3ag_dir):
            ap.error("--s0b_inputs 에는 --out <RUN>/s0b · --pseudo_dir · --li3ag_dir")
        p = s0b_inputs(a.out, a.pseudo_dir, a.li3ag_dir)
        v = p["phases"]["Li3Ag"]
        print(f"  Li3Ag ({p['li3ag']['material_id']}): 점 {len(v['points'])} · 원자 {v['n_atoms']} · k {' '.join(map(str, v['k']))} · 규칙 (a) 통과 "
              f"(늘림 {p['rule_a']['bcc_stretch_pct']} % · 편차 {p['rule_a']['max_dev_A']} Å)")
        print(f"→ {a.out}/s0b_plan.json (입력 {len(v['points'])} 개 · S0 와 같은 함수 · 같은 설정 · relax 고정셀 · 실행기 tools/doping/run_force_check_scf.sh)")
        return 0
    if a.append_b8a:
        if not (a.s0b_lattice and a.li3ag_dir):
            ap.error("--append_b8a 에는 --s0b_lattice · --li3ag_dir")
        pb = append_b8a(a.append_b8a, a.s0b_lattice, a.li3ag_dir, dry_run=a.dry_run)
        c, q = pb["coherence"], pb["pair"]
        print(f"B8a 덧붙임 ({'미리 보기 — 쓰지 않았다' if a.dry_run else '썼다 · plan_b8a.json + ' + B8A_P0}): {'정합' if c['branch'] == 'coherent' else '부정합'} 쌍 "
              f"({c['why']}) → {c['then']}")
        print(f"  §3 맞춤 셀 {np.round(np.array(q['cell2_A']), 4).tolist()} · Li(110) 층당 {q['Li_per_layer']} · 주 변형 {q['eps_pct']} % · 면적 {q['area_pct']} % · "
              f"Λ {q['Lambda_area_A2']:.4f} Å² · 위치 {q['n_registry']}")
        print(f"  판: Li₃Ag 바탕 (110) 면 {q['planes']} 장 (면마다 {q['plane_formula']} · 면 지수 {q['plane_index']}) + Li(110) {q['Li_layers']} 층 · d₀ {q['d0_A']} Å · "
              f"원자 {q['n_A']} + {q['n_B']} = {q['n_A'] + q['n_B']}")
        print(f"  격자 판: S0 = {str(pb['s0_lattice_prereg_accept'])[:60]} · S0b = {pb['s0b_prereg_accept'][:40]}")
        print(f"  잡: {B8A_P0} → (P0 뒤 큐가 만든다) 고립 2 · 위치 {q['n_registry']} → 두께 대조 3 · γLi 변형본 1 — 큐는 다른 쌍의 준비된 잡 뒤에 B8a 를 돌린다")
        return 0
    if a.fetch_li3ag:
        rec, pv = fetch_li3ag(a.out_dir or os.path.join(REPO, "db", "structures"))
        print(f"Li₃Ag 받음: {rec['material_id']} ({rec['id_scheme']}) · 공간군 MP {rec['spacegroup_mp'].get('symbol')} ({rec['spacegroup_mp'].get('number')}) · "
              f"우리 검사 {rec['spacegroup_check'].get('symbol')} ({rec['spacegroup_check'].get('number')}) · 일치 {rec['spacegroup_agree']} · 원자 {rec['nsites']} · "
              f"입방 {rec['cubic']} · DB {rec['database_version']} · 같은 hull {rec['tie_at_min_hull']}")
        print(f"  sha256 mp {rec['sha256']['mp'][:16]} · prim {rec['sha256']['prim'][:16]} → {pv}")
        return 0 if rec["spacegroup_agree"] else 2
    if a.li3ag_report:
        print(json.dumps(li3ag_report(a.li3ag_dir or os.path.join(REPO, "db", "structures")), ensure_ascii=False, indent=1, default=float))
        return 0
    if a.match:
        L = load_lattice(a.lattice, allow_provisional=a.lattice is None)
        rows = match_table(L)                                     # 덧붙임 5 판 (B4 LiCl(110) · B6 상한 20 · E2 Li(100) · B5ctl 계획 밖 라벨)
        for k, v in rows.items():
            print(f"  {k}: " + (f"셀 {v['cell_A']} · {v['area_A2']} Å² · Li({v['Li_facet']}) 층당 {v['Li_per_layer']} · 주 변형 {v['eps_Li_principal_pct']} % · 면적 {v['area_strain_pct']} % · Λ {v['Lambda_area_A2']} Å²"
                                if v.get("cell_A") else (v.get("label") or v.get("why"))) + (f" · [{v['prereg_pair']}]" if v.get("prereg_pair") else ""))
        d = compare_prereg_table(rows, want_table=prereg_table_for("a5"))
        print(f"사전등록 §3 표와 다른 칸 (덧붙임 5 판 — B4 는 사전등록 '대체 LiCl(110)' 행과 · E2 Li(100) · B5ctl 은 견줄 행 없음): {d if d else '없음'} "
              f"(격자 출처 {L['source']}) — S0 격자에서는 달라도 된다 (§3: 둘 다 적고 새 셀)")
        return 0
    if a.plan:
        if not a.lattice:
            ap.error("--plan 에는 --lattice (S0 격자 JSON)")
        p = make_plan(a.plan, a.lattice)
        print(f"계획 → {a.plan}/plan.json · 쌍 {len(p['pairs'])} · 포아송 {len(p['poisson'])} · P0 잡 2 · 격자 판 {str(p['lattice'].get('prereg_accept'))[:48]} · "
              f"B8a 는 S0b 뒤 --append_b8a · 덧붙임 5 (B4 LiCl(110) · B5ctl 뺌 · B6 U 단계만 · 큐 맨 뒤 · E2 Li(100))")
        return 0
    if a.next_jobs:
        ids = next_jobs(a.next_jobs)
        print("\n".join(ids[:1] if a.one else ids))
        return 0
    if a.run_job:
        return run_job(a.run_job[0], a.run_job[1], a.calc, a.device, a.d3, a.vram_cap_mib, a.gpu_kill_total_mib, a.gpu_start_max_mib, a.gpu_wait_s, a.progress_s)
    if a.status:
        print("\n".join(status(a.status)))
        return 0
    if a.verify:
        v = verify(a.verify)
        print(f"verify: 잡 {v['n_jobs']} · 다시 만들어 견준 기본 모형 {v['rebuilt_compared']} · 다름 {len(v['mismatch'])}" + (f" {v['mismatch'][:5]}" if v["mismatch"] else ""))
        return 0 if not v["mismatch"] else 1
    if a.readout:
        r = readout(a.readout)
        if a.out:
            _jdump(r, a.out)
        for k, v in r["pairs"].items():
            s = v.get("selection") or v.get("selection_rigid") or {}
            tag = "".join(f" · {x}" for x in (v.get("label_face"), v.get("stage")) if x)          # 덧붙임 5 표지 — 늘 (값이 없어도)
            if s.get("n_valid"):
                print(f"  {k}: W_U 평균 {s['mean']:.3f} · [{s['min']:.3f}, {s['max']:.3f}] J/m² · 유효 {s['n_valid']}/{s.get('n_grid', 9)} · 최대 {s['pick_max']} · 평균형 {s['pick_mean_type']}"
                      + (f" · 최소 {s['pick_min']}" if s.get("pick_min") else "") + tag)
            else:
                print(f"  {k}: 유효 위치 없음{tag}")
            if v.get("facet_control"):
                print(f"    면 대조 {v['facet_control']['pair']}: {v['facet_control']['status']} — {v['facet_control']['limit']}")
        for k, v in (r.get("not_computed") or {}).items():
            print(f"  {k}: {v['status']} — {v['limit']}")
        print(f"덧붙임 5 — {r['addendum5']['line']}")
        print(f"UMA 표지 — {r['label']}" + (f" → {a.out}" if a.out else ""))
        return 0
    ap.error("명령이 없다 — --selftest · --s0_inputs · --s0_collect · --s0b_inputs · --s0b_collect · --s0_recenter · --s0r_collect · --s0br_collect · --s0_merge · "
             "--fetch_li3ag · --li3ag_report · --match · --plan · --append_b8a · --next_jobs · --run_job · --status · --verify · --readout")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SlabError as e:
        print(f"⛔ {e}")
        sys.exit(2)
