#!/usr/bin/env python3
"""gb_theta_uma.py — θ UMA 카드의 UMA 쪽: V1 강체 단일점 (봉인) · V1 판정 · Σ 훑기 (§4 ⑥–⑫) · V3b DFT SCF 입력 · 판정 (개정 1 · 2). 화면은 진행만 · 값은 봉인 파일에만.

카드 db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json (비준 12-08 · 권고대로 · §1b · §2 · §4–§6 · §9 · §10) ·
  개정 1 (결과 전 · D-2026-12-09-dem-req03-gb-theta-uma-amend1 · ① 벌크 comp1 V0 · ⑤–⑧ · B DFT 쪽 게이트 R0–R4 · V3b 만드는 길) ·
  개정 2 (결과 전 · D-2026-12-09-dem-req03-gb-theta-uma-amend2 · (나)-ⓐ 두 입계 평균 σ̄ · ④ 기록만 · ref 꼴만 · V3 두 입계 다 엶 · 섞이는 끝면은
  여는 계산에서 뺌 · V3b 셋 = 끝면마다 최저 · H_TIE 0.01 Å) — 아래 '개정 2'.
    python3 tools/wad/gb_theta_uma.py v1-run   --src <1 단계 원자료 폴더> --out <폴더> [--device cuda] [--preflight] [--ckpt_sha256 <64 자>]
    python3 tools/wad/gb_theta_uma.py v1-judge --sealed <폴더>/v1_uma_energies.json --sha256 <64 자> [--dft_csv …] [--dft_result …] [--json <출력>]
                                               [--driver_sha256 <64 자>] [--ckpt_sha256 <64 자>]   # GN P2-6 실행 당시 핀 (kgy 판정 블록이 넘긴다)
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
    current_dir (<out> 기준 · 그 잡의 progress.json = 스텝 · 벽시계) · 개수 (겹침 · ④ 기록 n_eq4 · n_eq4_fail · 미수렴 · 섞임 n_mixing · 표지) ·
    verdict · sealed_sha256 · 개정 2: sigma_bar (σ̄ 표지) · 입계마다 W1 · W2 (엶 | 못 엶) · n_near_W* · thick_W* · main_cell_W* (값 없음).

UMA = relax_uma_d3.make_calc("uma", device, "none") — uma-s-1p1 · omat · default 모드 · 보정 없음 (옮기기 · 배율 · 맞춤 금지 · 카드 §5 공통).
  make_calc 의 'D3 없음 (시험용)' 표지는 이 카드 문장 (D3_NOTE) 으로 바꿔 적는다 · 체크포인트 sha256 을 못 재면 시작하지 않는다 (카드 §1b 결박).
  relax_uma_d3.py 의 CLI 와 '--d3 none 거부' (W_ad 카드 결박) 는 건드리지 않는다 — 함수 make_calc · single_points · relax_masked · atm_term 만 부른다.
  D3(BJ) 2 체 = gb_rigid_separation.d3_geoms (DFT 쪽 판독과 같은 길 · 카드 §5 '양쪽에 같은 꼴로 사후' · 그 함수가 없으면 'D3 없음' 으로 적는다) ·
  ATM 3 체 = relax_uma_d3.atm_term (기록만). 열린 상태 δ 10 Å 는 gb_rigid_separation.OPEN_DELTA_A 가 있으면 같은지 본다 (다르면 거부).

v1-run (카드 §5 V1 · §9): 1 단계 입력 17 → 탐침 둘이 δ 0 · 10 주 점과 같은 기하인지 좌표로 (1e-6 Å) → 기하 15 단일점 → 봉인 JSON + .sha256.
  거부: SHA256SUMS 불일치 · manifest 점 (주 15 = DELTAS · 탐침 2 = KPROBE_DELTAS · δ0 주 점이 첫째) · 넓이 (|a × b| ≠ manifest) · c ≠ c0 + δ ·
        주 점 데카르트 좌표가 δ 마다 다름 · 탐침 기하가 주 점과 다름 · 체크포인트 sha256 을 못 잼 (UMA) · 이미 봉인 파일이 있음 · 유한하지 않은 에너지 ·
        (GM P2-d) UMA 결박이 첫 평가 전 잣대 (v1_bind_probe_report — 체크포인트 = 기대값 (--ckpt_sha256 · 없으면 원장 기준_체크포인트) · fairchem 판 ·
        weights_match · 보조 두 파일 핀) 를 못 넘음 (단일점 0 번 · 봉인 없음) · 원장을 못 읽음.
v1-judge: 봉인 sha256 = --sha256 (+ .sha256 옆 파일) 일 때만 · 봉인 JSON 에 같은 키가 두 번이면 거부 · 최상위 driver_sha256 (64 자) · calc 의 체크포인트 칸 셋
  (checkpoint_sha256 · checkpoint.sha256 · loaded_checkpoint_sha256) = 원장 기준_체크포인트 (CKPT_LEDGER · 같은 키 두 번 · 못 읽음이면 거부 · GM P2-c — annotation 같은
  사본 칸은 안 본다) · (GN P2-6) --driver_sha256 을 주면 최상위 driver_sha256 = 그 값 (꼴만이 아니라 실행 당시 드라이버 핀) · --ckpt_sha256 을 주면
  작업 파일 원장 기준_체크포인트 = 그 값 (실행 판의 원장 blob — 미커밋 원장 거부) · ΔE(δ)/A = (E − E(δ0 주)) / A × 16.0217663 (gb_rigid_separation read 와 같은 넓이 · 식) ·
  ① |W_UMA^rigid(δ 10) − W_DFT^rigid(δ 10)| ≤ 0.05 J/m² (DFT 주 k) ② 15 점 ΔE(δ)/A RMSE ≤ 0.05 J/m² ·
  1 단계 G3 '통과' · CSV sha256 = 1 단계 결과 기록 · 넓이 = 1 단계 결과 기록 · δ0 의 DFT 값 = 0 일 때만 판정 (아니면 거부 · G3 면 '판정 못 함') ·
  화면 = 통과 / 못 넘음만 · --json = 게이트 표 (|Δ| · RMSE · 문턱 · 입력 sha256) — W 값은 어디에도 안 쓴다 (봉인 파일에만 있다) · 가짜 계산기 봉인은 판정 안 함.
sweep (카드 §4 ⑥–⑫ · 입력 = gb_csl_bicrystal.py build 의 candidates_<면>.json · gb_csl_candidates/v2 · 개정 2 — v1 (개정 1 후보) 은 거부):
  ① 벌크 게이트 (개정 1 ①): 후보 파일의 bulk.sha256 = 카드 벌크 comp1 V0 (gb_csl_bicrystal.COMP1_SHA256) 이고 --bulk_sha256 도 그 값일 때만 —
     아니면 preflight 앞에서 종료 8 (파일 안 씀) · 봉인 기록에 벌크를 옮겨 적는다.
  ⑥ (꼴 × 종결 × 이동) 마다 간격 GAPS 9 점 강체 단일점 (다른 알갱이 쌍 < 1.5 Å 인 δ 는 건너뛰고 적는다) → 그 후보의 최저 δ
  ⑦ (꼴 × 종결) 묶음마다 최저 10 — 그 δ 에서 ④ 를 다시 재어 기록만 (개정 2 ② · 걸려도 안 뺀다 · eq4) · ref 꼴 후보만 받는다 (rot 후보가 있으면 거부)
  ⑧ 10 개 이완 → 묶음의 수렴한 최저 3 은 c 를 −0.5 · −0.25 · +0.25 · +0.5 Å (알갱이 2 를 Δc/2 · 두 입계에 같게) 로 다시 이완 →
     5 점 2 차 맞춤의 훑기 구간 안 최저 c 에서 한 번 더 이완
  ⑨ 수렴한 상태 → σ̄ 순위 (σ̄ = ΔE / (2A) · 표지 '두 입계 다름 (평균)' · 개정 2 ②) · 고른 상태 = σ̄ 최저 (V3b '고른 상태') · 섞이는 상태도 순위에
     든다 (표지 · 개정 2 ④) · 진 꼴의 최저는 기록만 (ref 만이라 없다)
  ⑩ 입계마다 연다 (개정 2 ③ · 3_4): W① = 입계 ① (셀 가운데) 을 열 수 있는 상태 중 σ̄ 최저 · W② = 입계 ② (셀 경계) … · 같은 상태면 하나 ·
     없으면 '못 엶' (그 입계 V3 판정 못 함) · 열 수 있음 = 끝면 (후보 파일 · 만든 그대로 δ 0) 과 그 상태 (이완 끝) 가 둘 다 그 입계에서 갈린다.
     그 입계 틈 가운데를 z 0 ≡ c 에 놓은 사본 (gb_csl_bicrystal.to_boundary · ② = 셀 그대로 · ① = c/2 옮긴 사본) 의 셀 경계를 c + 10 Å
     (데카르트 그대로) → 이완 → W_UMA① · W_UMA② (V3 와 같은 꼴 · 평균 · 작은 값 하나로 줄이지 않는다) · D3 2 체 사후 · ATM 기록 ·
     근접 (입계마다 · 대표에서 σ̄ 0.01 J/m² 안 · 열 수 있는 상태) 도 열어 범위를 적는다 · V3 입력 점검 (gb_rigid_separation 구조 점검) 은 기록만.
  ⑫ 대표 상태마다 (W① · W② 가 같은 상태면 하나) 알갱이마다 +ceil(5 Å / d) 층 → 같은 꼴 · 종결 · 이동 · 입계 간격 (δ + Δc/2) 으로 다시 만들어
     이완 · 그 상태가 맡은 입계마다 열기 → |ΔW| ≤ 0.01 J/m² 면 통과 · 넘으면 그 입계는 두꺼운 셀이 주 셀 (V3 도 그 셀 · 메모리 다시 봄)
  봉인: sweep_<면>.json (+ .sha256) · 구조 (load_structure 꼴 JSON + xyz + vasp): 입계마다 <면>_W1_main_bound (V3 입력 · 입계 ① 이 셀 경계) ·
     <면>_W2_main_bound (입계 ② 가 셀 경계) · 열린 상태 · 얇은 / 두꺼운 셀 · V3b 셋 (<면>_v3b_N · 입계 ② 를 셀 경계에).
     V3b 셋 (개정 2 ⑤) = 끝면 (꼴 × 끝면 묶음) 마다 σ̄ 최저 상태 하나 → 그중 σ̄ 낮은 셋 · σ̄ 가 0.001 J/m² 안으로 같은 끝면은 하나로 친다 ·
     섞이는 상태도 쓴다 (표지 · V3b 는 입계 상태 SCF 라 열지 않는다).
  개정 1 ⑤–⑧ (⑤ 묶음마다 최저 셋 · 끝점 맞춤은 표지만 · ⑥ Δσ = ΔE/(2A) · 미수렴 빼고 기록 · 진 꼴 근접이면 범위 둘 · ⑦ 1.5 Å 겹침은 δ 0 만 버림 ·
     ⑧ ⑫ 뒤 c 를 다시 안 훑음) 은 0b9f7ec3 의 읽기 그대로 정했다 — 이 판과 차이 없음 (2026-12-09 맞대 봄 · 위 ⑥–⑫ 절과 아래 '못 하는 것').
v3b-prepare (개정 1 'V3b_만드는_길' · B R0 · 개정 2 ⑤): 봉인 훑기 (gb_theta_uma_sweep/v2 · 개정 2 · 면 111 · uma · '봉인 끝' · 벌크 comp1 V0 ·
  v3b = 개정 2 ⑤ 셋 (봉인 기록에서 다시 센다) · 상태 파일 sha256) →
  NN_v3b_N.in 셋 = gb_rigid_separation.write_input (2 단계 줄 · δ 0 · 진공 없음 · k = ceil(20 Å / |a_i|)) 에서 tprnfor 한 줄만 뺀 SCF
  (tstress · dipfield · relax · pseudo_dir 없음 — 있으면 거부) · manifest.json (에너지 없음) · R0.txt · SHA256SUMS · PSEUDO_SHA256 — run_gb_relax_ibb.sbatch 가 돈다.
  R0.txt 는 탐침 전 장 수 넷 다 none (본 런 RC 5 · PROBE=1 탐침만 돈다) → 탐침 잡 폴더를 --r0_from 으로 주면 탐침이 돈 입력 sha256 = 이 입력 ·
  STEP 줄 = 꼬리표 셋 · 끝 줄 ('NGPU=<1–4> PER_CARD_GB=<값|none> BASIS=…') 하나일 때만 그 줄을 새 폴더 R0.txt 에 옮긴다 (출력 폴더는 늘 새 폴더).
v3b-judge: 본 런 잡 폴더 (봉인 사본 + NN_v3b_N.out) → 탐침 폴더 · SHA256SUMS · manifest 꼴 · 시험 봉인을 거부하고 출력마다 R1 (SCF 미수렴 · JOB DONE) ·
  SCF 한 점 ('!' 한 줄 · Final energy · bfgs 없음) · 원자 수를 본 뒤 σ̄ 차 = [E(고른 = 순위 1) − min E(셋)] × 13.6057 / (2A) × 16.0217663 ≤ 0.02 J/m² 면 통과
  (고른 상태가 DFT 최저면 0 · σ̄ 표지 '두 입계 다름 (평균)') · D3 는 게이트 밖 기록만 · 화면 = 통과 / 못 넘음만 · --json = σ̄ 차 · 순서 (에너지 칸 없음) ·
  R1 에 걸리면 종료 3 — V3b (mode=v3b-scf) SCF R1 재시도 미지원 → 중단·사용자 확인 (1저자 보고 · 2 단계 R1 헬퍼는 mode=relax 전용).
  이어 돌리기: 같은 --out 이면 끝난 단일점 (rigid.jsonl) · 이완 (폴더마다 init.json 의 시작 구조 해시 = 새 시작 구조) 을 다시 안 돌린다.

개정 2 (결과 전 · (나)-ⓐ · 원자를 옮기지 않는다 · D-2026-12-09-dem-req03-gb-theta-uma-amend2):
  · 보고량 σ̄ = ΔE / (2A) — 셀에 든 두 입계의 평균 · 표지 '두 입계 다름 (평균)' (SIGMA_BAR_LABEL) 을 σ̄ 가 적히는 곳마다 (봉인 · V3b manifest ·
    게이트 표 · 화면) · 입계 하나의 값처럼 쓰지 않는다 · ref 꼴만 (rot 는 ③ 에서 걸린다 — rot 후보가 든 후보 파일은 거부).
  · 입계 이름: ① = 셀 가운데 (z = c/2) · ② = 셀 경계 (z 0 ≡ c) — 옛 글 '입계 1' = ② (gb_gaps 의 첫 값 · recentre 의 기본).
  · W① · W② 는 입계마다 따로 싣는다 (어느 끝면 쌍인지 pair 표지) — 평균 · 작은 값 하나로 줄이지 않는다.

⛔ 못 하는 것:
  · V2 (2 단계 쌍정 UMA) · 판독 · 보고 CSV (카드 §2 보고_꼴) 는 없다 — 판독은 1저자가 부를 때 (V1 은 v1-judge 만).
  · (GM P2-c · P2-d) 원장 (CKPT_LEDGER) 이 옳은지는 안 본다 — 원장 기록을 믿고 봉인 · 결박을 그 값과 맞댄다. v1-judge 는 --driver_sha256 · --ckpt_sha256 을
    안 주면 봉인의 driver_sha256 이 64 자리인지만 보고 어느 드라이버인지는 모른다 (GN P2-6 — 실행 판의 PIN_CODE · 원장 blob 에서 그 둘을 읽어 넘기는 것은
    클라우드 판정 블록 몫 · 이 도구는 받은 값과 맞댈 뿐 그 값이 맞는 판에서 왔는지는 못 본다). 첫 평가 전 결박 잣대는 결박 기록 (info) 을 볼 뿐이다 —
    평가 중의 지연 로드는 봉인 직전 활성 가중치 재검증이 본다.
  · 후보를 만들지 않는다 (gb_csl_bicrystal.py) · ①–⑤ 를 다시 보지 않는다 (④ 는 ⑦ 의 최저 δ 에서 다시 재어 기록만 · ③ 은 안 본다).
  · 개정 2 해석 (질문 · 카드에 없음): 열 수 있음 = 끝면 (만든 그대로 δ 0) 과 상태 (이완 끝) 가 둘 다 갈림 (둘 중 하나만 보면 결과가 다를 수 있다) ·
    근접 (⑨) = 입계마다 대표에서 σ̄ 0.01 J/m² 안 (열 수 있는 상태만) · ⑫ 두께 = 대표 상태마다 · 그 상태가 맡은 입계마다 판정 (주 셀도 입계마다) ·
    V3b 같은 끝면 묶기 = σ̄ 오름으로 앞에서부터 남긴 끝면과 맞댄다 (사슬로 잇지 않는다) · 끝면이 셋보다 적으면 V3b 를 안 만든다 (사람에게).
  · c/2 사본은 정확히 c/2 가 아니라 입계 ① 틈 가운데로 옮긴다 (gb_csl_bicrystal.to_boundary · 만든 그대로면 c/2 · 이완 뒤 차이는 boundary_centre_A) ·
    V3 입력 점검 (gb_rigid_separation geometry · ps_bonds_check · dip_region · 개정 3 Q7) — 실 벌크 (Li·P·S·Cl) 이완 끝 후보 중 입계 k 사본이
    v3_input_check (ok is False) 에 걸리면 skipped_v3_check · 표지를 남기고 통과하는 다음 σ̄ 최저 상태로 대표를 넘긴다 (다 걸리면 '못 엶') ·
    P–S 만 보는 점검이라 z 섞임은 못 잡는다 (그래서 여는 판단은 z 틈과 함께 본다).
  · ⑧ c 다듬기는 (꼴 × 종결) 묶음마다 최저 3 이다 — 카드 '그 10 개 … 최저 3 개' 를 묶음 안으로 읽었다 (전체 3 이 아니다 · 해석) ·
    맞춤 이차식의 최저가 훑기 구간 끝 (±0.5 Å) 이면 표지만 한다 (구간을 넓히지 않는다 · 카드에 없는 규칙) · 점이 3 보다 적으면 다듬지 않는다.
  · ⑨ 미수렴 이완 (3,000 스텝 안에 fmax 0.02 eV/Å 못 감) 은 고르기에서 빼고 적는다 (카드에 없는 규칙) · σ̄ = ΔE / (2A) (개정 2 · 두 입계 평균) ·
    다듬은 상태는 다듬기 전 상태를 대신한다 (c 훑기 점은 기록만 · 다듬은 이완이 미수렴이면 대신하지 않고 표지) · 진 꼴 상태가 근접 (Δσ ≤ 0.01) 안이면 W 범위를 전체 · 고른 꼴만 둘 다 적고
    표지한다 (카드 ⑨ '근접은 다 낸다' 와 '진 꼴 최저는 기록만' 이 겹친다 — 고르지 않는다).
  · ⑫ 두꺼운 셀은 c 를 다시 훑지 않는다 (같은 입계 간격) · V3b 셋은 얇은 셀 고르기에서 나온다 · 열린 상태가 미수렴이면 W 칸을 비운다.
  · 이완 경로 · 궤적을 남기지 않는다 · UMA 가 옳은지는 모른다 (게이트 V1–V3 가 본다) · GPU 공유 감시 없음 (ibb 장은 잡 몫) ·
    D3 · ATM 은 simple-dftd3 가 있을 때만 (없으면 '없음' 으로 적고 W_UMA 만).
  · 벌크 게이트는 sha256 만 본다 — 후보 파일이 그 벌크에서 바르게 만들어졌는지는 gb_csl_bicrystal 이 본다 (여기선 다시 안 짓는다).
  · V3b: 셋 = 개정 2 ⑤ (끝면마다 σ̄ 최저 → 낮은 셋 · 0.001 J/m² 안 같은 끝면은 하나) · Σ3 (111) 후보가 0 이면 V3b 를 못 만든다 ('봉인 끝' 훑기가
    없다 → 사용자에게) · V3b (mode=v3b-scf) SCF R1 재시도 미지원 — v3b-judge 가 종료 3 으로 멈추고 1저자 확인을 요청한다 ·
    R0 값을 정하지 않는다 (탐침 끝 줄을 옮길 뿐 · 넘으면 장 수를 바꾸는 건 사람) ·
    V3 (2 단계 DFT 이완 · W 비교) 는 gb_rigid_separation 쪽이다 (이 도구는 입계마다 셀 경계에 놓은 구조만 낸다) · DFT 에너지를 화면 · 게이트 표
    어디에도 안 쓴다 (출력 파일에만).
"""
import argparse
import csv
import glob
import hashlib
import io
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
STAGE1_MANIFEST_SHA256 = "adbcd1dd95dcb63e21a7be34ac1bfaddfb091a54e4239ec015c2e871ddd3c1f4"
STAGE1_SUMS_SHA256 = "f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873"
STAGE1_IN_SHA256 = {
    "01_d00p00.in": "9f06fe206818a32880b570bfbb50f2c3aea5dc005df01582ecf65ab8dd9a9afc",
    "02_d00p25.in": "f06afb0baa83828f1faddbf1308f115b8308bad280d3485eb845450d777e981f",
    "03_d00p50.in": "1f41842bcd877ea76bbad990c52d8b0daa7c87f7f42f306a7f87588d969f0915",
    "04_d00p75.in": "9e2c84189ab915dd8720b7d4d94c068ad686783dce2caafb9cbe210c84a22319",
    "05_d01p00.in": "cdfe0c033902140c2251234839ca7b3da86af77146098fa4a693828da41a9bd6",
    "06_d01p25.in": "21ecf4daee70532049888c591d29cd8d0587d6876ee3ca367236ac2cccb472d4",
    "07_d01p50.in": "1bc6ed9fb1d0755ba14d611e9ec07acdc4c7cfcb34123582836e605c87f0e4e9",
    "08_d02p00.in": "3f5b46501e263109c1082060a6adc46d76109bf3ac09ac074d625e5197a328f1",
    "09_d02p50.in": "d03a3939ae74a50d1ef88916ad1456cf81eda64ec6457395aa06cf05a9d499fa",
    "10_d03p00.in": "fb47ad74c752a39867608bafa3aa31c15c17266383db067175306e24f2c52fc4",
    "11_d04p00.in": "e03920ae584557edee2729187b81cb0b96fac65b1d0b4a110d8023733f7daf43",
    "12_d05p00.in": "a48da9b59fd87edb4d40f4db41e8759e474decdf5fe38a1bf53b8a063ca0d9b2",
    "13_d06p00.in": "443624fded679747cecffbc67a330b51bace9bee781d7448cf379e575f13ed9d",
    "14_d08p00.in": "52d325ae15c4966f36b20ab874badf81a4f55308137612940380c4f1b93e3aef",
    "15_d10p00.in": "aa331a76198affd406873081e82e8744a6de265f143d9bcfc771214162f4f19e",
    "16_kp_d00p00.in": "578bc44135e18a0b1ac1a47217d4ec2f6a1ff13008cfdfd657c2c4f714f66287",
    "17_kp_d10p00.in": "fc5ad84c2e45a7c4e20ed531055678dc6b224cf26aa8ff077798507ed14eea7e",
}
DFT_CSV_DEFAULT = "db/properties/dem_req03_gb_separation_010_result_2026_12_08_points.csv"
DFT_RESULT_DEFAULT = "db/properties/dem_req03_gb_separation_010_result_2026_12_08.json"
SEALED_V1 = "v1_uma_energies.json"
V1_SCHEMA = "gb_theta_uma_v1/v1"
SWEEP_SCHEMA = "gb_theta_uma_sweep/v2"     # 개정 2 (v1 = 개정 1 봉인 — V3b 가 안 받는다)
CAND_SCHEMA = "gb_csl_candidates/v2"       # 개정 2 후보 파일 (gb_csl_bicrystal build) — v1 (④ 게이트 · H_TIE 1e-6) 은 거부
SIGMA_BAR_LABEL = B.SIGMA_BAR_LABEL         # '두 입계 다름 (평균)' — σ̄ 가 적히는 곳마다
SIGMA_BAR_REL_SCOPE = "각 면 최저 대비 차이 · 면 간 입계 형성에너지 직접 비교 불가"
SIGMA_BAR_REL_NOTE = ("sigma_bar_rel_J_m2 = [E(상태) − E(해당 면 최저)] / (2A) × 16.0217663 J/m² — "
                      "각 면 최저 대비 차이 (면 내 상대 순위량 · 동일 면/조성/넓이/원자 수 비교 전용 · 면 간 입계 형성에너지 직접 비교 불가)")
GB_NUM = {B.GB_MID: 1, B.GB_EDGE: 2}       # 파일 · 진행 열쇠 (W1 = 입계 ① · W2 = 입계 ②)
OPEN_YES, OPEN_NO, OPEN_HOLD = "엶", "못 엶", "보류"
OPEN_RULE = ("개정 2 ④ · 3_4 — 입계마다 열 수 있음 = 끝면 (후보 파일 · 만든 그대로 δ 0 · separable_delta0) 과 그 상태 (이완 끝 입계 상태) 가 둘 다 "
             "그 입계에서 z 면 하나로 갈린다 (z 틈 > 0.05 Å) · W① = 입계 ① 을 열 수 있는 상태 중 σ̄ 최저 · W② = 입계 ② … · 같은 상태면 하나 · "
             "없으면 '못 엶' (그 입계 V3 판정 못 함) · 섞이는 상태는 σ̄ 순위 · V3b 에만 (표지)")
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
EQ4_IMPL = None                    # 시험이 갈아 끼운다 (None = gb_csl_bicrystal.equal_gb full · ④ 기록)
ATM_IMPL = None                    # 시험이 갈아 끼운다 (None = U.atm_term)
V3_CHECK_IMPL = None               # 시험이 갈아 끼운다 (None = gb_csl_bicrystal.v3_input_check · 개정 3 Q7)
JM2 = G.EV_A2_TO_J_M2
# V3b (개정 1 'V3b_만드는_길' · 12-08 비준 '넣음') — Σ3 (111) UMA 최저 셋의 UMA 이완 구조로 DFT SCF · 고른 상태가 DFT 셋 중 최저이거나 σ 차 ≤ 0.02 J/m²
V3B_SCHEMA = "gb_theta_uma_v3b/v2"           # 개정 2 (v1 = 개정 1 · 순위 앞 셋)
V3B_GATES_SCHEMA = "gb_theta_uma_v3b_gates/v2"
V3B_N = 3                          # 최저 셋
V3B_PLANE = "111"                  # Σ3 (111) 만
V3B_TOL = 0.02                     # J/m² · σ̄ 차 (주기 셀 입계 둘 · ΔE / (2A) · 두 입계 다름 (평균))
V3B_TERM_TIE = 0.001               # J/m² · 개정 2 ⑤ — σ̄ 가 이 안으로 같은 끝면은 하나로 친다 (대칭으로 같은 나눔)
V3B_DROP = "    tprnfor     = .true."   # 2 단계와 같은 설정 (G.write_input) 에서 이 줄만 뺀다 — tprnfor · tstress 없음
V3B_FORBID = ("tprnfor", "tstress", "tefield", "dipfield", "'relax'", "pseudo_dir", "nstep")
V3B_SELECT = ("개정 2 ⑤ — 봉인 훑기의 σ̄ 순위 (choice.ranked · 수렴한 이완 · 다듬은 상태 · UMA E 오름) 에서 끝면 (꼴 × 끝면 묶음) 마다 σ̄ 최저 상태 하나 → "
              "그중 σ̄ 낮은 셋 (순위 전체 앞 셋이 아님) · σ̄ 가 0.001 J/m² 안으로 같은 끝면은 하나로 친다 (낮은 쪽부터 남긴 끝면과 맞댄다 · 대칭으로 같은 나눔) · "
              "섞이는 끝면도 넣는다 (표지)")
V3B_GATE_RULE = ("V3b 통과 = 고른 상태 (UMA σ̄ 최저 = 순위 1) 가 DFT 셋 중 최저이거나 σ̄ 차 [E_DFT(고른) − min E_DFT] / (2A) ≤ 0.02 J/m² "
                 "(두 입계 다름 (평균)) · DFT = 2 단계와 같은 설정의 SCF 한 점 (진공 · dipfield · tprnfor · tstress 없음) · D3 는 게이트 밖 (기록만)")
V3B_R1_NOTE = ("V3b (mode=v3b-scf) SCF R1 재시도 미지원 · 판정 불가 (멈추고 1저자에게 보고 — "
               "gb_rigid_separation.py prepare --rerun 은 mode=relax 전용으로 mode=v3b-scf 를 거부한다)")
R0_PENDING = ("탐침 전 — θ 개정 1 B R0: V3b 입력이 생기면 run_gb_relax_ibb.sbatch PROBE=1 로 잰 뒤 v3b-prepare --r0_from <탐침 잡 폴더> 로 "
              "새 폴더 (장마다 max(E_pw + 1.7, 실측 최대 + 1.1) GB)")
R0_PROBE_RE = re.compile(r"^NGPU=([1-4]) PER_CARD_GB=([0-9]+(?:\.[0-9]+)?|none) BASIS=(.+)$")
AMEND2_COUNTS_DIR = "db/raw/dem_req03_gb_theta_checks_2026_12_09_amend2"
AMEND2_COUNTS_CSV_SHA256 = "50f897f570a4017d81a873bc8acc3548ac97ac275528d866110eb1e9e6fa20e6"
AMEND2_COUNTS_CANDIDATES_SHA256 = "b8896e8f11e101685af0f0cf6d55deae86412e5a6a07bd831fe328cac664aa92"
ALLOWED_STATE_KINDS = frozenset({"이완", "다듬음", "다듬기 전 (기록만)", "두께 탐침 (⑫ · 고르기 밖)"})
V3B_PSEUDO_SHA256 = {
    "cl_pbe_v1.4.uspp.F.UPF": "5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655",
    "li_pbe_v1.4.uspp.F.UPF": "02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5",
    "P.pbe-n-rrkjus_psl.1.0.0.UPF": "2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c",
    "s_pbe_v1.4.uspp.F.UPF": "84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df",
}
V3B_RUNTIME_SHA256 = "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53"
# GM P2-c · P2-d: 체크포인트 원장 (기준_체크포인트.sha256) — v1-judge 는 봉인의 calc 칸 셋을 이 값과 직접 대조 · v1-run (uma) 은 --ckpt_sha256 이 없으면 이 값을 기대값으로
CKPT_LEDGER = os.path.join(REPO, "db", "properties", "uma_checkpoint_provenance_2026_09_13.json")   # 시험이 갈아 끼운다 (selftest 는 시험용 원장)
CKPT_LEDGER_DEFAULT = CKPT_LEDGER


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


def _json_default(o):
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    return float(o)


def _is_finite_num(x):
    return not isinstance(x, bool) and isinstance(x, (int, float, np.number)) and math.isfinite(float(x))


def _forces_finite(forces):
    if not isinstance(forces, (list, tuple)) or not forces:
        return False
    for row in forces:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            return False
        if not all(_is_finite_num(v) for v in row):
            return False
    return True


def _raw_is_finite(R):
    if not isinstance(R, dict) or R.get("nonfinite") is True:
        return False
    if not (_is_finite_num(R.get("E_final_eV")) and _is_finite_num(R.get("fmax_free_final_eV_A"))):
        return False
    f_ = R.get("forces_final_eV_A")
    if f_ is not None and not _forces_finite(f_):
        return False
    return True


def _atomic_write_text(path, write_fn):
    import tempfile
    abs_path = os.path.abspath(os.fspath(path))
    parent_dir = os.path.dirname(abs_path) or "."
    base = os.path.basename(abs_path)
    fd, tmp = tempfile.mkstemp(prefix=f".{base}.", suffix=".tmp", dir=parent_dir)
    fh = None
    try:
        fh = os.fdopen(fd, "w", encoding="utf-8")
        fd = None
        write_fn(fh)
        fh.flush()
        fh.close()
        fh = None
        os.replace(tmp, path)
    except BaseException:
        if fh is not None:
            try:
                fh.close()
            except OSError:
                pass
        elif fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _dump(path, obj):
    _atomic_write_text(
        path,
        lambda fh: json.dump(obj, fh, ensure_ascii=False, allow_nan=False, default=_json_default),
    )


def _seal(path, obj):
    """봉인 = JSON 을 쓰고 sha256 을 옆 파일 (<이름>.sha256 · sha256sum 꼴) 에 — 반환 sha256."""
    _dump(path, obj)
    h = _sha(path)
    p_str = os.fspath(path)
    _atomic_write_text(
        p_str + ".sha256",
        lambda fh: fh.write(f"{h}  {os.path.basename(p_str)}\n"),
    )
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
        _atomic_write_text(
            self.path,
            lambda fh: fh.write("".join(f"{k}={v}\n" for k, v in self.kv.items())),
        )

    def say(self, msg, every=60.0, quiet=False):
        if quiet:
            return
        if every == 0 or time.time() - self.last >= every:
            self.last = time.time()
            print(f"[{_ts()}] {msg} · 경과 {time.time() - self.t0:.0f} s", flush=True)


def _is_sha256(x):
    return isinstance(x, str) and len(x) == 64 and all(c in "0123456789abcdef" for c in x)


def _json_nodup(pairs):
    """json object_pairs_hook — 같은 키가 두 번이면 ValueError (GM P2-c: json 은 뒤 값을 조용히 읽어 앞 값을 본 검사 · grep 과 갈린다)."""
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError(f"JSON 에 같은 키가 두 번 ({str(k)[:40]!r})")
        d[k] = v
    return d


def ledger_ckpt_sha(path=None):
    """체크포인트 원장 (CKPT_LEDGER · db/properties/uma_checkpoint_provenance_2026_09_13.json) 의 기준_체크포인트.sha256 — GM P2-c · P2-d.
    못 읽음 · 깨진 JSON · 같은 키 두 번 · 64 자리 16 진수가 아님 → Refuse (원장과 대조 못 하면 판정 · 결박하지 않는다).
    못 하는 것: 원장 자체가 옳은지 (실물 체크포인트를 다시 재는 일) 는 안 본다 — 원장 기록을 믿는다."""
    p = path or CKPT_LEDGER
    try:
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh, object_pairs_hook=_json_nodup)
    except (OSError, ValueError) as e:
        raise Refuse(f"체크포인트 원장을 못 읽었다 ({type(e).__name__} · {os.path.basename(p)} · {str(e)[:80] if isinstance(e, ValueError) else '파일'}) "
                     f"— 원장과 대조 못 함") from e
    rec = d.get("기준_체크포인트") if isinstance(d, dict) else None
    sha = rec.get("sha256") if isinstance(rec, dict) else None
    if not _is_sha256(sha):
        raise Refuse("체크포인트 원장 기준_체크포인트.sha256 이 64 자리 16 진수가 아니다 — 원장과 대조 못 함")
    return sha


def _loaded_ckpt_paths(calc):
    """계산기 · 예측기 객체 속성이 가리키는 고유 체크포인트 경로 목록을 모두 꺼낸다."""
    out = []
    for obj in (calc, getattr(calc, "predictor", None), getattr(calc, "predict_unit", None)):
        if obj is None:
            continue
        for attr in ("checkpoint_path", "ckpt_path", "model_path", "_checkpoint_path"):
            v = getattr(obj, attr, None)
            if isinstance(v, (str, os.PathLike)) and str(v):
                rp = os.path.realpath(os.fspath(v))
                if rp not in out:
                    out.append(rp)
    return out


def _loaded_ckpt_path(calc):
    """실제 로더가 연 단일 체크포인트 파일 경로를 계산기 객체에서 꺼낸다 (없으면 None)."""
    ps = _loaded_ckpt_paths(calc)
    return ps[0] if len(ps) == 1 else None


def _sealed_aux_pins_why(aux):
    """GL R14 (agy B-P2-3): 봉인의 aux_package_loads 가 fairchem 보조 파일 두 개 (U._UMA_AUX_PKG_RELPATHS) 를 2.21.0 고정 sha256 으로
    한 번씩 담았나 — 어긋나면 까닭 글자 · 맞으면 None. 항목 칸 = relpath · sha256 · count 셋만 · count = 1 이상 정수 · 순서는 안 본다.
    못 하는 것: 실행 때 정말 그 파일을 읽었는지는 다시 못 본다 (봉인 기록만 본다 — 기록은 결박 추적이 썼다)."""
    if not isinstance(aux, list):
        return "가 목록이 아니다"
    want = set(U._UMA_AUX_PKG_RELPATHS)
    seen = set()
    for a in aux:
        if not isinstance(a, dict) or set(a) != {"relpath", "sha256", "count"}:
            return "항목 칸 형식 오류 (relpath · sha256 · count 셋만)"
        r = a["relpath"]
        if not isinstance(r, str) or r not in want or r in seen:
            return f"에 허용 목록 밖이거나 중복인 보조 파일 ({str(r)[:60]!r})"
        if a["sha256"] != U._UMA_AUX_PKG_SHA256.get(r):
            return f"의 {r} sha256 ≠ {U._UMA_PROVEN_FAIRCHEM_VERSION} 고정값"
        c = a["count"]
        if isinstance(c, bool) or not isinstance(c, int) or c < 1:
            return f"의 {r} count 가 1 이상 정수가 아니다"
        seen.add(r)
    if seen != want:
        return f"에 보조 파일 {len(want - seen)} 개가 없다 ({U._UMA_PROVEN_FAIRCHEM_VERSION} 로더는 둘 다 읽는다)"
    return None


def _one_line(x, n=200):
    """화면 · key=value 줄에 넣을 글자 — 줄바꿈 · 제어 문자를 빈칸으로 · n 자까지."""
    return "".join(c if c.isprintable() else " " for c in str(x))[:n]


def v1_bind_probe_report(info, want_ckpt_sha):
    """GL R11 (Codex B7): kgy 실행기 --check 의 결박 탐침 (같은 env 의 CPU 에서 실물 make_calc_bound 1 회 · 에너지 평가 없음) 이
    화면에 낼 줄과 통과 여부 → (ok, lines). info = make_calc_bound 의 둘째 반환.
    잣대 = v1-judge (_v1_judge_impl · GL R14) 와 같다: fairchem 판 = 입증된 판 · 보조 두 파일 핀 (_sealed_aux_pins_why) + 체크포인트 sha256 = 원장 ·
    weights_match 가 True. 줄: bind_ckpt · bind_fairchem · bind_weights_match · bind_aux (파일 ×횟수 sha 앞 8) · 어긋나면 bind_problem 줄 (하나 이상).
    못 하는 것: 첫 평가 (지연 초기화) · GPU 로 옮긴 뒤의 로드 · 실행기가 쓸 드라이버 경로는 못 본다 (그건 --run 의 드라이버 결박이 다시 본다)."""
    calc_rec = info if isinstance(info, dict) else {}
    ev = calc_rec.get("loaded_checkpoint_evidence")
    ev = ev if isinstance(ev, dict) else {}
    ck, fc, wm, aux = calc_rec.get("checkpoint_sha256"), calc_rec.get("fairchem.core"), ev.get("weights_match"), ev.get("aux_package_loads")
    probs = []
    if not isinstance(info, dict):
        probs.append("make_calc_bound 기록이 dict 가 아니다")
    if not (_is_sha256(ck) and ck == want_ckpt_sha):
        probs.append("체크포인트 sha256 ≠ 원장")
    if fc != U._UMA_PROVEN_FAIRCHEM_VERSION:
        probs.append(f"fairchem.core 판 {_one_line(fc, 40)} ≠ {U._UMA_PROVEN_FAIRCHEM_VERSION}")
    if wm is not True:
        probs.append("weights_match 가 True 가 아니다")
    aux_why = _sealed_aux_pins_why(aux)
    if aux_why:
        probs.append("aux_package_loads " + aux_why)
    aux_txt = " · ".join(f"{os.path.basename(str(a.get('relpath')))} ×{a.get('count')} {str(a.get('sha256'))[:8]}…"
                         for a in (aux if isinstance(aux, list) else []) if isinstance(a, dict))
    lines = [f"bind_ckpt={_one_line(ck, 80)}", f"bind_fairchem={_one_line(fc, 40)}", f"bind_weights_match={_one_line(wm, 10)}",
             f"bind_aux={_one_line(aux_txt or '없음', 160)}"] + [f"bind_problem={_one_line(p)}" for p in probs]
    return (not probs), lines


def _validate_single_ckpt(ck_obj, require_exists=False, want_sha=None):
    """UMA 체크포인트 단일 파일 결박 검증 — 다중 목록 · 누락 · 비정상 sha256 · 파일 sha256 불일치 거부."""
    if isinstance(ck_obj, list):
        if len(ck_obj) != 1:
            raise Refuse(f"UMA 체크포인트가 단일 파일이 아니다 ({len(ck_obj)} 개) — 실제 로드한 단일 체크포인트 파일 1 개만 결박 가능 (다중 목록 거부)")
        one = ck_obj[0]
    elif isinstance(ck_obj, dict):
        one = ck_obj
    else:
        raise Refuse("UMA 체크포인트 기록이 단일 파일 사본 (dict) 이 아니다 — 결박 불가")
    if not isinstance(one, dict):
        raise Refuse("UMA 체크포인트 항목이 dict 가 아니다")
    raw_path = one.get("path")
    sha = one.get("sha256")
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise Refuse("UMA 체크포인트 path 가 비어 있다 — 결박 불가")
    if not _is_sha256(sha):
        raise Refuse(f"UMA 체크포인트 sha256 이 64 자리 16 진수가 아니다 ({sha!r}) — 결박 불가")
    if os.path.exists(raw_path):
        if not os.path.isfile(raw_path):
            raise Refuse(f"UMA 체크포인트 경로가 일반 파일이 아니다 ({raw_path})")
        actual = _sha(raw_path)
        if actual != sha:
            raise Refuse(f"UMA 체크포인트 파일 sha256 불일치 ({actual[:16]} ≠ {sha[:16]})")
    elif require_exists:
        raise Refuse(f"UMA 체크포인트 파일이 존재하지 않는다 ({raw_path})")
    if want_sha is not None and sha != want_sha:
        raise Refuse(f"UMA 체크포인트 sha256 이 요구 값과 다르다 ({sha[:16]} ≠ {str(want_sha)[:16]})")
    return dict(one)


def make_calc_bound(kind, device, want_ckpt_sha=None):
    """make_calc (D3 끔) + 카드 문장 + UMA 결박 (실제 로더가 성공 로드한 단일 체크포인트 파일 1 개 sha256 · 판 · 과제 · 모드).
    미사용 캐시 디렉터리 추측 · 경로 속성 단독 금지 — 실제 소비 바이트 증명을 입증 못 하거나 다중이면 첫 평가 전 Refuse."""
    calc, info = U.make_calc(kind, device, "none")
    info["d3"] = D3_NOTE
    if kind == "uma":
        conflicts = info.get("loaded_checkpoint_conflicts")
        if conflicts:
            raise Refuse("UMA 체크포인트 실제 로드 검증 충돌 — " + " ; ".join(str(x) for x in conflicts))
        loaded_list = info.get("loaded_checkpoint_paths")
        if isinstance(loaded_list, list) and len(loaded_list) > 1:
            raise Refuse(f"UMA 로더가 여러 체크포인트 파일 ({len(loaded_list)} 개) 을 열었다 — 단일 체크포인트 결박 불가")
        calc_paths = _loaded_ckpt_paths(calc)
        if len(calc_paths) > 1:
            raise Refuse(f"UMA 계산기 속성이 여러 체크포인트 파일 ({len(calc_paths)} 개) 을 가리킨다 — 결박 불가")
        loaded_calc = calc_paths[0] if len(calc_paths) == 1 else None
        raw_loaded_info = info.get("loaded_checkpoint_path")
        loaded_info = None
        if raw_loaded_info is not None:
            if not isinstance(raw_loaded_info, (str, os.PathLike)) or not str(raw_loaded_info):
                raise Refuse("UMA 로더 loaded_checkpoint_path 기록이 비정상이다 — 결박 불가")
            loaded_info = os.path.realpath(str(raw_loaded_info))
        if loaded_calc and loaded_info and loaded_calc != loaded_info:
            raise Refuse("UMA 계산기 속성 체크포인트 경로와 로더 기록 경로가 서로 다르다 — 결박 불가")
        loaded = loaded_info
        if not loaded:
            raise Refuse("실제 로더가 연 UMA 체크포인트 파일 경로 (uma-s-1p1.pt) 를 입증할 수 없다 (미사용 캐시 추측 · 속성 단독 금지) — 카드 §1b 결박 불가 · 첫 평가 전 중단")
        if not os.path.isfile(loaded):
            raise Refuse(f"실제 로더가 가리킨 UMA 체크포인트 파일이 없다 ({loaded})")
        actual = _sha(loaded)
        loaded_sha = info.get("loaded_checkpoint_sha256")
        if not _is_sha256(loaded_sha):
            raise Refuse("UMA 실제 읽은 체크포인트 바이트 sha256 기록이 없다 — 미검증 로드 거부")
        if loaded_sha is not None and loaded_sha != actual:
            raise Refuse("UMA 실제 읽은 체크포인트 바이트 sha256 이 현재 디스크 파일과 다르다 — 로드 중 교체 거부")
        ev_rec = info.get("loaded_checkpoint_evidence")
        if not isinstance(ev_rec, dict):
            raise Refuse("UMA 체크포인트 실제 로드 증거 (loaded_checkpoint_evidence) 누락 — 결박 불가")
        succ_loads = ev_rec.get("successful_loads")
        if isinstance(succ_loads, bool) or not isinstance(succ_loads, int) or succ_loads < 1:
            raise Refuse(f"UMA 성공한 가중치 체크포인트 로드 건수 부족 ({succ_loads!r} < 1) — 속성 단독 · 실패 폴백 거부")
        if ev_rec.get("verified_load_kind") not in ("torch_load", "load_predict_unit+torch_load"):
            raise Refuse(f"UMA 체크포인트 검증 로드 종류가 허용 목록 밖이다 ({ev_rec.get('verified_load_kind')!r})")
        if not _is_sha256(ev_rec.get("verified_read_sha256")) or ev_rec.get("verified_read_sha256") != actual:
            raise Refuse("UMA 로드 증거 바이트 sha256 누락 또는 현재 디스크 파일과 다르다 — 로드 중 교체 거부")
        failed_loads = ev_rec.get("failed_loads")
        if isinstance(failed_loads, bool) or not isinstance(failed_loads, int) or failed_loads != 0:
            raise Refuse(f"UMA 로더 실패 이력이 존재한다 (failed_loads={failed_loads!r} ≠ 0) — 결박 불가")
        ckpt_w_sha = ev_rec.get("checkpoint_weights_sha256")
        act_w_sha = ev_rec.get("active_model_weights_sha256")
        if not (_is_sha256(ckpt_w_sha) and _is_sha256(act_w_sha)) or ckpt_w_sha != act_w_sha:
            raise Refuse("UMA 체크포인트 역직렬화 가중치 지문과 활성 모델 파라미터 지문이 누락되었거나 불일치한다 — 결박 불가")
        if ev_rec.get("weights_match") is not True:
            raise Refuse("UMA 체크포인트 가중치↔활성 모델 일치(weights_match)가 True 가 아니다 — 결박 불가")
        w_cnt = ev_rec.get("weight_param_count")
        if isinstance(w_cnt, bool) or not isinstance(w_cnt, int) or w_cnt < 1:
            raise Refuse(f"UMA 검증된 활성 모델 파라미터 수 부족 ({w_cnt!r} < 1) — 결박 불가")
        w_xform = ev_rec.get("weight_transform")
        if not isinstance(w_xform, str) or not w_xform.strip():
            raise Refuse("UMA 가중치 대조 변환(weight_transform) 기록이 누락되었다 — 결박 불가")
        wt_parsed, wt_why = U.validate_weight_transform_evidence(ev_rec)
        if wt_parsed is None:
            raise Refuse(f"UMA 가중치 대조 변환/개수 불변량 위반 ({wt_why}) — 결박 불가")
        live_ok, live_why = U.verify_calc_active_weights(calc, ev_rec)
        if not live_ok:
            raise Refuse(f"UMA 활성 계산기(calc.predictor) 실시간 파라미터 검증 실패 ({live_why}) — 첫 평가 전 중단")
        ev_rec["pre_eval_weights_verified"] = True
        ev_rec["pre_eval_active_model_weights_sha256"] = ev_rec["active_model_weights_sha256"]
        prev = info.get("checkpoint")
        if isinstance(prev, dict) and prev.get("sha256") and prev.get("sha256") != actual:
            raise Refuse("UMA 체크포인트 기록 sha256 이 실제 로드된 파일과 다르다")
        if isinstance(prev, list):
            for item in prev:
                if isinstance(item, dict) and item.get("path") and os.path.realpath(item["path"]) == loaded and item.get("sha256") and item.get("sha256") != actual:
                    raise Refuse("UMA 체크포인트 기록 sha256 이 실제 로드된 파일과 다르다")
        single = _validate_single_ckpt(
            {"path": loaded, "sha256": actual, "MB": round(os.path.getsize(loaded) / 2 ** 20), "source": "loaded_calc"},
            require_exists=True, want_sha=want_ckpt_sha,
        )
        info["checkpoint"] = single
        info["checkpoint_path"] = single["path"]
        info["checkpoint_sha256"] = single["sha256"]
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


def stage1_ref_shas(ref_src=None):
    """1 단계 정본 입력 폴더 (manifest.json · SHA256SUMS · 17 개 .in) 의 기대 sha256 사전과 manifest 를 고정 정본 핀으로 검증·반환."""
    rdir = ref_src or os.path.join(REPO, V1_SRC_DEFAULT)
    mp, sp = os.path.join(rdir, "manifest.json"), os.path.join(rdir, "SHA256SUMS")
    if not (os.path.isfile(mp) and os.path.isfile(sp)):
        raise Refuse(f"1 단계 정본 폴더 ({rdir}) 에 manifest.json · SHA256SUMS 가 없다")
    with open(mp, "rb") as _fh_mp:
        mp_bytes = _fh_mp.read()
    with open(sp, "rb") as _fh_sp:
        sp_bytes = _fh_sp.read()
    msha = hashlib.sha256(mp_bytes).hexdigest()
    ssha = hashlib.sha256(sp_bytes).hexdigest()
    if msha != STAGE1_MANIFEST_SHA256 or ssha != STAGE1_SUMS_SHA256:
        raise Refuse("1 단계 정본 manifest.json · SHA256SUMS 해시가 고정 정본과 다르다 (경로 무관 정본 핀 강제)")
    man = json.loads(mp_bytes.decode("utf-8"))
    pts = man.get("points") or []
    main = [p for p in pts if p.get("kind") == "main"]
    kp = [p for p in pts if p.get("kind") == "kprobe"]
    if len(main) != len(G.DELTAS) or len(kp) != len(G.KPROBE_DELTAS) or len(pts) != len(main) + len(kp):
        raise Refuse("1 단계 정본 manifest 점 수가 15 + 2 = 17 이 아니다")
    sums = {}
    for ln in sp_bytes.decode("utf-8").splitlines():
        t_ = ln.split()
        if len(t_) == 2:
            sums[t_[1].lstrip("*")] = t_[0]
    want_names = {p["tag"] + ".in" for p in pts}
    if set(sums) != want_names or sums != STAGE1_IN_SHA256:
        raise Refuse("1 단계 정본 SHA256SUMS 목록/해시가 고정 정본 17 개 .in 과 일치하지 않는다")
    for nm in sorted(want_names):
        fp = os.path.join(rdir, nm)
        if not os.path.isfile(fp) or _sha(fp) != STAGE1_IN_SHA256[nm]:
            raise Refuse(f"1 단계 정본 입력 {nm} 이 고정 정본 SHA-256 과 불일치")
    return {"SHA256SUMS": ssha, "manifest.json": msha, **{p["tag"] + ".in": STAGE1_IN_SHA256[p["tag"] + ".in"] for p in pts}}, man


def v1_load(src, ref_src=None):
    """1 단계 원자료 폴더 → (manifest, 주 점 15, 탐침 2, 기하, 탐침 대조, 정본 대조 sha256). 하나라도 어긋나면 Refuse (아무것도 안 쓴다)."""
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
    got_shas = {"SHA256SUMS": _sha(sp), "manifest.json": _sha(mp), **{p["tag"] + ".in": sums[p["tag"] + ".in"] for p in pts}}
    ref_shas, _ = stage1_ref_shas(ref_src)
    if got_shas != ref_shas:
        diff = sorted(k for k in set(got_shas) | set(ref_shas) if got_shas.get(k) != ref_shas.get(k))
        raise Refuse(f"1 단계 정본 입력 (manifest.json · SHA256SUMS · 17 개 .in) 과 sha256 불일치 ({diff[:5]}) — 다른 기하 · 변조 입력 거부")
    return man, main, kp, geoms, dedupe, got_shas


def v1_run(src, out, calc_kind="uma", device="cuda", preflight=False, quiet=False, ref_src=None, want_ckpt_sha=None):
    """V1 단일점 15 → 봉인. 반환 sha256 (preflight 면 None).
    GM P2-d: UMA 면 기대 체크포인트 sha256 (want_ckpt_sha — kgy 실행기가 --ckpt_sha256 으로 원장 값을 넘긴다 · 없으면 원장 기준_체크포인트) 을 실제 계산기 결박
    (make_calc_bound) 에 넘기고, 첫 평가 전에 kgy 결박 탐침과 같은 잣대 (v1_bind_probe_report — 체크포인트 = 기대값 · fairchem 판 · weights_match · 보조 두 파일 핀)
    를 본다 — 못 넘으면 단일점 없이 Refuse (v1-judge 가 나중에 거부할 봉인을 만들지 않는다)."""
    from ase import Atoms
    if want_ckpt_sha is not None and not _is_sha256(want_ckpt_sha):
        raise Refuse("v1-run 기대 체크포인트 sha256 (--ckpt_sha256) 이 64 자리 16 진수가 아니다")
    man, main, kp, geoms, dedupe, shas = v1_load(src, ref_src=ref_src)
    if preflight:
        print(f"preflight ✓ · 주 점 {len(main)} · 탐침 {len(kp)} = 주 점 기하 ({', '.join(d['probe'] + '→' + d['same_as'] for d in dedupe)}) · "
              f"단일점 {len(main)} · 넓이 · c · SHA256SUMS 대조 통과")
        return None
    sealed = os.path.join(out, SEALED_V1)
    if os.path.exists(sealed):
        raise Refuse(f"이미 봉인 파일이 있다 ({sealed}) — 봉인을 덮어쓰지 않는다")
    want_ck = (want_ckpt_sha or ledger_ckpt_sha()) if calc_kind == "uma" else None   # 원장을 못 읽으면 폴더를 만들기 전에 Refuse
    os.makedirs(out, exist_ok=True)
    prog = Progress(out, "v1-run", stages=V1_STAGES, total=len(main), done=0, probes=f"{len(dedupe)}/{len(kp)}", current="V1 단일점", current_dir=".")
    prog.stage("s6", "진행")
    calc, info = make_calc_bound(calc_kind, device, want_ckpt_sha=want_ck)
    if calc_kind == "uma":
        bind_ok, bind_lines = v1_bind_probe_report(info, want_ck)
        if not bind_ok:
            prog.stage("s6", "멈춤")
            probs = [ln.split("=", 1)[1] for ln in bind_lines if ln.startswith("bind_problem=")]
            raise Refuse("UMA 결박이 첫 평가 전 잣대 (v1_bind_probe_report · kgy 결박 탐침과 같다) 를 못 넘었다 — " + " ; ".join(probs or ["까닭 줄 없음"])
                         + " — 단일점 없이 멈춤")
    structs =[Atoms(geoms[p["tag"]][0], positions=geoms[p["tag"]][1], cell=geoms[p["tag"]][2], pbc=True) for p in main]
    rows = U.single_points(structs, calc, out, job_id="v1", quiet=quiet)
    if not all(_is_finite_num(r.get("E_eV")) and _forces_finite(r.get("forces_eV_A")) for r in rows):
        prog.stage("s6", "멈춤")
        raise SlabError("유한하지 않은 에너지 또는 힘 — 봉인하지 않는다")
    if calc_kind == "uma":
        ev_post = info.get("loaded_checkpoint_evidence")
        post_ok, post_why = U.verify_calc_active_weights(calc, ev_post)
        if not post_ok:
            prog.stage("s6", "멈춤")
            raise Refuse(f"UMA 활성 계산기(calc.predictor) 봉인 직전 파라미터·버퍼 재검증 실패 ({post_why}) — 평가 중 가중치 변조 거부")
        ev_post["pre_seal_weights_verified"] = True
        ev_post["pre_seal_active_model_weights_sha256"] = ev_post["active_model_weights_sha256"]
    prog.set(done=len(rows))
    prog.stage("s6", "끝")
    rec = {"schema": V1_SCHEMA, "card": CARD, "tool": "tools/wad/gb_theta_uma.py v1-run", "driver_sha256": _sha(os.path.abspath(__file__)),
           "made_at": time.strftime("%Y-%m-%d %H:%M:%S"),
           "src": _home_scrub(os.path.relpath(os.path.abspath(src), REPO) if os.path.abspath(src).startswith(REPO) else os.path.abspath(src)),
           "inputs_sha256": shas, "name": man.get("name"), "nat": man["nat"], "area_A2": float(man["area_A2"]), "c0_A": float(man["c0_A"]),
           "probe_dedupe": dedupe, "calc": info, "settings": {"kind": "단일점 (이완 없음 · 셀 그대로 · pbc 3 축)", "corrections": "없음"},
           "points": [{"tag": p["tag"], "delta_A": float(p["delta_A"]), "in_sha256": shas[p["tag"] + ".in"], "E_eV": r["E_eV"], "forces_eV_A": r["forces_eV_A"]}
                      for p, r in zip(main, rows)],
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


def _clear_stale_out(out_json):
    if out_json and os.path.exists(out_json):
        os.remove(out_json)


def _posix_entry_path(p):
    """Resolve directory components POSIX-correctly (symlinks before '..') while keeping the final path component un-dereferenced."""
    s = os.fspath(p)
    if not s:
        return ""
    stripped = s.rstrip(os.sep) if s != os.sep else os.sep
    if os.altsep:
        stripped = stripped.rstrip(os.altsep) or os.sep
    parent, leaf = os.path.split(stripped)
    if leaf in ("", ".", ".."):
        return os.path.realpath(stripped)
    parent_real = os.path.realpath(parent or ".")
    return os.path.join(parent_real, leaf)


def _paths_alias(p1, p2):
    if not p1 or not p2:
        return False
    s1, s2 = os.fspath(p1), os.fspath(p2)
    try:
        if os.path.exists(s1) and os.path.exists(s2) and os.path.samefile(s1, s2):
            return True
    except OSError:
        pass
    try:
        if os.path.realpath(s1) == os.path.realpath(s2):
            return True
    except OSError:
        pass
    try:
        if _posix_entry_path(s1) == _posix_entry_path(s2):
            return True
    except OSError:
        pass
    return False


def _expand_path_chain(p):
    """Return deduplicated list of raw path, POSIX intermediate symlink hops (honoring directory symlinks before '..'), and realpath."""
    if not p:
        return []
    out = []
    seen_raw = set()
    seen_entries = set()

    def _add(x):
        if x and x not in seen_raw:
            seen_raw.add(x)
            out.append(x)

    cur = os.fspath(p)
    _add(cur)
    walk = cur
    for _ in range(40):
        try:
            step = _posix_entry_path(walk)
        except OSError:
            break
        _add(step)
        if step in seen_entries:
            break
        seen_entries.add(step)
        if not os.path.islink(step):
            break
        try:
            target = os.readlink(step)
        except OSError:
            break
        if not os.path.isabs(target):
            target = os.path.join(os.path.dirname(step), target)
        _add(target)
        walk = target
    try:
        _add(os.path.realpath(cur))
    except OSError:
        pass
    return out


def _as_path_list(val):
    if val is None:
        return []
    if isinstance(val, (str, os.PathLike)):
        s = os.fspath(val)
        return [s] if s else []
    out = []
    for item in val:
        if item:
            s = os.fspath(item)
            if s:
                out.append(s)
    return out


def _v1_judge_protected(sealed=None, dft_csv=None, dft_result=None, v1_src=None):
    prot = []
    for s_path in _as_path_list(sealed):
        for sp in _expand_path_chain(s_path):
            prot.append(("봉인 파일 (--sealed)", sp))
            prot.append(("봉인 옆 파일 (.sha256)", sp + ".sha256"))
    for c_path in _as_path_list(dft_csv):
        for cp_ in _expand_path_chain(c_path):
            prot.append(("DFT CSV (--dft_csv)", cp_))
    for r_path in _as_path_list(dft_result):
        for rp_ in _expand_path_chain(r_path):
            prot.append(("1 단계 결과 (--dft_result)", rp_))
    seen_dirs = set()
    dir_cands = _as_path_list(v1_src) + [os.path.join(REPO, V1_SRC_DEFAULT)]
    for rdir in dir_cands:
        for d_cand in _expand_path_chain(rdir):
            try:
                st_d = os.stat(d_cand)
                key_d = ("inode", st_d.st_dev, st_d.st_ino)
            except OSError:
                key_d = ("entry", _posix_entry_path(d_cand))
            if key_d in seen_dirs:
                continue
            seen_dirs.add(key_d)
            prot.append(("1 단계 manifest.json", os.path.join(d_cand, "manifest.json")))
            prot.append(("1 단계 SHA256SUMS", os.path.join(d_cand, "SHA256SUMS")))
            for nm in STAGE1_IN_SHA256:
                prot.append((f"1 단계 입력 ({nm})", os.path.join(d_cand, nm)))
    return prot


def _out_json_collision(out_json, protected):
    if not out_json:
        return None
    for label, p in protected:
        if _paths_alias(out_json, p):
            return label
    return None


class _OnceAction(argparse.Action):
    """Single-value CLI option that rejects duplicate occurrences consistently."""

    def __call__(self, parser, namespace, values, option_string=None):
        seen = getattr(namespace, "_once_seen", None)
        if seen is None:
            seen = set()
            setattr(namespace, "_once_seen", seen)
        if self.dest in seen:
            parser.error(f"옵션 중복 지정 거부: {option_string or self.dest} 는 한 번만 지정할 수 있다")
        seen.add(self.dest)
        setattr(namespace, self.dest, values)


def _parser_opt_sets(ap):
    value_opts, flag_opts, multi_opts = set(), set(), set()
    for act in ap._actions:
        if not act.option_strings:
            continue
        if act.nargs == 0:
            flag_opts.update(act.option_strings)
        elif act.nargs in ("*", "+"):
            multi_opts.update(act.option_strings)
        else:
            value_opts.update(act.option_strings)
    return value_opts, flag_opts, multi_opts


def _scan_cli_opts(argv, value_opts, flag_opts, multi_opts):
    opts = {}
    positionals = []
    unknown_opts = []
    missing_value_opts = []
    flags_seen = []
    i = 0
    n = len(argv)
    while i < n:
        tok = str(argv[i])
        if tok == "--":
            positionals.extend(str(x) for x in argv[i + 1:])
            break
        if tok.startswith("--") or tok == "-h":
            if "=" in tok:
                opt, val = tok.split("=", 1)
                if opt in value_opts:
                    opts.setdefault(opt, []).append(val)
                else:
                    unknown_opts.append(tok)
            elif tok in value_opts:
                if i + 1 < n and (not str(argv[i + 1]).startswith("-") or str(argv[i + 1]) == "-"):
                    opts.setdefault(tok, []).append(str(argv[i + 1]))
                    i += 1
                else:
                    missing_value_opts.append(tok)
            elif tok in flag_opts:
                flags_seen.append(tok)
            elif tok in multi_opts:
                vals = opts.setdefault(tok, [])
                while i + 1 < n and not str(argv[i + 1]).startswith("-"):
                    i += 1
                    vals.append(str(argv[i]))
            else:
                unknown_opts.append(tok)
        elif tok.startswith("-") and tok != "-":
            unknown_opts.append(tok)
        else:
            positionals.append(tok)
        i += 1
    return {
        "opts": opts,
        "positionals": positionals,
        "unknown_opts": unknown_opts,
        "missing_value_opts": missing_value_opts,
        "flags_seen": flags_seen,
    }


def _cleanup_v1_judge_on_cli_error(raw_argv, ap):
    """Identify v1-judge inputs and --json target with the exact same non-abbreviated option table as ArgumentParser.
    NEVER deletes anything if CLI is ambiguous (unknown/abbreviated flags, unexpected positionals,
    missing/empty input or output flag values, duplicate --json) or collides with ANY protected path."""
    value_opts, flag_opts, multi_opts = _parser_opt_sets(ap)
    scan = _scan_cli_opts(raw_argv, value_opts, flag_opts, multi_opts)
    if scan["positionals"] != ["v1-judge"]:
        return False
    if scan["unknown_opts"]:
        return False
    io_opts = {"--sealed", "--dft_csv", "--dft_result", "--v1_src", "--json"}
    if any(opt in io_opts for opt in scan["missing_value_opts"]):
        return False
    if any(any(v == "" for v in scan["opts"].get(opt, [])) for opt in io_opts):
        return False
    json_vals = scan["opts"].get("--json", [])
    if len(json_vals) != 1 or not json_vals[0]:
        return False
    j_path = json_vals[0]
    prot = _v1_judge_protected(
        sealed=scan["opts"].get("--sealed", []),
        dft_csv=scan["opts"].get("--dft_csv", []) or [os.path.join(REPO, DFT_CSV_DEFAULT)],
        dft_result=scan["opts"].get("--dft_result", []) or [os.path.join(REPO, DFT_RESULT_DEFAULT)],
        v1_src=scan["opts"].get("--v1_src", []) or [os.path.join(REPO, V1_SRC_DEFAULT)],
    )
    if _out_json_collision(j_path, prot):
        return False
    _clear_stale_out(j_path)
    return True


def v1_judge(sealed, sha, dft_csv=DFT_CSV_DEFAULT, dft_result=DFT_RESULT_DEFAULT, out_json=None, allow_mock=False, quiet=False, v1_src=None,
             want_driver_sha=None, want_ckpt_sha=None):
    """V1 게이트 표 — ① |Δ|(δ 10) ② RMSE (15 점). 1 단계 정본 17 개 입력 sha256 · 단일 체크포인트 결박까지 대조. 반환 표 (dict). 화면 = 통과 / 못 넘음만.
    GN P2-6: want_driver_sha (--driver_sha256) 를 주면 봉인 최상위 driver_sha256 = 그 값 (꼴만이 아니라 실행 당시 핀 — 판정 블록이 실행 판의 PIN_CODE 에서 넘긴다) ·
    want_ckpt_sha (--ckpt_sha256) 를 주면 작업 파일 원장 기준_체크포인트 = 그 값 (판정 블록이 실행 판의 원장 blob 에서 넘긴다 — 미커밋 원장 꼴 거부)."""
    protected = _v1_judge_protected(sealed=sealed, dft_csv=dft_csv, dft_result=dft_result, v1_src=v1_src)
    coll = _out_json_collision(out_json, protected)
    if coll:
        raise Refuse(f"출력 경로 (--json) 가 원본 {coll} 과 같은 파일을 가리킨다 — 원본 보호를 위해 삭제·덮어쓰기 없이 거부")
    try:
        return _v1_judge_impl(sealed, sha, dft_csv=dft_csv, dft_result=dft_result, out_json=out_json, allow_mock=allow_mock, quiet=quiet, v1_src=v1_src,
                              want_driver_sha=want_driver_sha, want_ckpt_sha=want_ckpt_sha)
    except (Refuse, CannotJudge, SlabError):
        _clear_stale_out(out_json)
        raise
    except BaseException as e:
        _clear_stale_out(out_json)
        if isinstance(e, (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, IndexError, ValueError, TypeError)):
            raise Refuse(f"V1 판정 입력/참조 읽기 실패 ({type(e).__name__}: {e}) — 이전 판정 파일 무효화") from e
        raise


def _v1_judge_impl(sealed, sha, dft_csv=DFT_CSV_DEFAULT, dft_result=DFT_RESULT_DEFAULT, out_json=None, allow_mock=False, quiet=False, v1_src=None,
                   want_driver_sha=None, want_ckpt_sha=None):
    for nm_, w_ in (("--driver_sha256", want_driver_sha), ("--ckpt_sha256", want_ckpt_sha)):   # GN P2-6: 판정 블록이 넘긴 실행 당시 핀 — 꼴이 틀리면 읽기 전에 거부
        if w_ is not None and not _is_sha256(w_):
            raise Refuse(f"v1-judge {nm_} 값이 64 자리 16 진수가 아니다 — 판정하지 않는다")
    with open(sealed, "rb") as _fh_sealed:
        sealed_bytes = _fh_sealed.read()
    got = hashlib.sha256(sealed_bytes).hexdigest()
    if got != sha:
        raise Refuse(f"봉인 sha256 불일치 ({got[:16]} ≠ {str(sha)[:16]}) — 판정하지 않는다")
    side_cands = []
    seen_side_ids = set()
    for sp_ in _expand_path_chain(sealed):
        sc_ = sp_ + ".sha256"
        if not os.path.exists(sc_):
            continue
        try:
            st_sc = os.stat(sc_)
            sc_id = (st_sc.st_dev, st_sc.st_ino)
        except OSError:
            sc_id = None
        if sc_id is not None:
            if sc_id in seen_side_ids:
                continue
            seen_side_ids.add(sc_id)
        elif sc_ in side_cands:
            continue
        side_cands.append(sc_)
    for side in side_cands:
        with open(side, encoding="utf-8") as _fh_side:
            side_toks = _fh_side.read().split()
        if not side_toks or side_toks[0] != got:
            raise Refuse("봉인 옆 파일 (.sha256) 이 비어 있거나 봉인 sha256 과 다르다")
    try:   # GM P2-c: 같은 키가 두 번이면 json 은 뒤 값을 읽는다 — 앞 값을 본 grep · 검사와 갈리니 판정하지 않는다
        S = json.loads(sealed_bytes.decode("utf-8"), object_pairs_hook=_json_nodup)
    except ValueError as e:
        raise Refuse(f"V1 봉인 JSON 을 못 읽었다 ({str(e)[:80]}) — 같은 키 두 번 · 깨진 JSON 은 판정 거부") from e
    if not isinstance(S, dict):
        raise Refuse("V1 봉인 JSON 루트가 객체 (dict) 가 아니다")
    if S.get("schema") != V1_SCHEMA:
        raise Refuse(f"봉인 꼴 {S.get('schema')} ≠ {V1_SCHEMA}")
    if not _is_sha256(S.get("driver_sha256")):   # GM P2-c: 드라이버 sha256 은 최상위 칸 (annotation 같은 안쪽 사본이 아니다)
        raise Refuse("V1 봉인 최상위 driver_sha256 이 없거나 64 자리 16 진수가 아니다 — 드라이버 결박 없는 봉인 거부")
    if want_driver_sha is not None and S["driver_sha256"] != want_driver_sha:   # GN P2-6: 꼴만이 아니라 실행 당시 드라이버 핀과 같아야
        raise Refuse(f"V1 봉인 최상위 driver_sha256 ({S['driver_sha256'][:16]}) ≠ 실행 당시 드라이버 핀 --driver_sha256 ({want_driver_sha[:16]}) — "
                     f"실행 판 (node.txt 의 commit) 의 PIN_CODE 와 다른 드라이버로 돈 봉인은 판정하지 않는다")
    calc_rec = S.get("calc") or {}
    if not isinstance(calc_rec, dict):
        raise Refuse("V1 봉인 calc 기록이 dict 가 아니다")
    if calc_rec.get("calc") != "uma" and not allow_mock:
        raise Refuse(f"봉인 계산기 = {calc_rec.get('calc')} — UMA 봉인만 판정한다 (가짜 계산기는 시험용)")
    ckpt_sha = None
    if not allow_mock:
        ck = calc_rec.get("checkpoint")
        if not isinstance(ck, dict):
            raise Refuse("V1 봉인 calc.checkpoint 가 단일 파일 기록 (dict) 이 아니다 — 모호한 다중 목록 · 누락 거부")
        ck_ok = _validate_single_ckpt(ck, require_exists=False)
        if ck_ok.get("source") != "loaded_calc":
            raise Refuse(f"V1 봉인 calc.checkpoint.source = {ck_ok.get('source')!r} ≠ 'loaded_calc' — 실제 로드 출처 미입증 체크포인트 거부")
        if calc_rec.get("loaded_checkpoint_conflicts"):
            raise Refuse("V1 봉인 calc.loaded_checkpoint_conflicts 가 비어 있지 않다 — 체크포인트 로드 충돌 봉인 거부")
        if calc_rec.get("checkpoint_sha256") is not None and calc_rec.get("checkpoint_sha256") != ck_ok["sha256"]:
            raise Refuse("V1 봉인 calc.checkpoint_sha256 이 calc.checkpoint.sha256 과 다르다")
        if not _is_sha256(calc_rec.get("loaded_checkpoint_sha256")) or calc_rec.get("loaded_checkpoint_sha256") != ck_ok["sha256"]:
            raise Refuse("V1 봉인 calc.loaded_checkpoint_sha256 누락 또는 calc.checkpoint.sha256 과 다르다")
        # GM P2-c: calc 의 체크포인트 칸 셋을 원장 기준_체크포인트와 직접 대조 — 셋이 서로만 같은 봉인 · 원장 값이 annotation 같은 사본 칸에만 있는 봉인을 거부
        led_ck = ledger_ckpt_sha()
        if want_ckpt_sha is not None and led_ck != want_ckpt_sha:   # GN P2-6: 작업 파일 원장 = 판정 블록이 실행 판의 원장 blob 에서 읽은 값
            raise Refuse(f"작업 파일 원장 기준_체크포인트 ({led_ck[:16]}) ≠ --ckpt_sha256 ({want_ckpt_sha[:16]}) — 실행 판의 원장 blob 과 다른 원장 "
                         f"(미커밋 · 바뀐 원장) 으로는 판정하지 않는다")
        for nm_, v_ in (("calc.checkpoint_sha256", calc_rec.get("checkpoint_sha256")), ("calc.checkpoint.sha256", ck_ok.get("sha256")),
                        ("calc.loaded_checkpoint_sha256", calc_rec.get("loaded_checkpoint_sha256"))):
            if v_ != led_ck:
                raise Refuse(f"V1 봉인 {nm_} ({str(v_)[:16]}) ≠ 원장 기준_체크포인트 ({led_ck[:16]}) — 원장 체크포인트로 돈 봉인만 판정한다 "
                             f"(annotation 같은 사본 칸은 안 본다)")
        ev_rec = calc_rec.get("loaded_checkpoint_evidence")
        if not isinstance(ev_rec, dict):
            raise Refuse("V1 봉인 calc.loaded_checkpoint_evidence 누락 — 실제 가중치 로드 증명 없는 봉인 거부")
        succ_loads = ev_rec.get("successful_loads")
        if isinstance(succ_loads, bool) or not isinstance(succ_loads, int) or succ_loads < 1:
            raise Refuse(f"V1 봉인 성공 체크포인트 로드 건수 부족 ({succ_loads!r} < 1) — 속성 단독 · 실패 폴백 봉인 거부")
        if ev_rec.get("verified_load_kind") not in ("torch_load", "load_predict_unit+torch_load"):
            raise Refuse(f"V1 봉인 체크포인트 검증 로드 종류 오류 ({ev_rec.get('verified_load_kind')!r})")
        if not _is_sha256(ev_rec.get("verified_read_sha256")) or ev_rec.get("verified_read_sha256") != ck_ok["sha256"]:
            raise Refuse("V1 봉인 calc.loaded_checkpoint_evidence.verified_read_sha256 누락 또는 체크포인트 sha256 과 불일치")
        failed_loads = ev_rec.get("failed_loads")
        if isinstance(failed_loads, bool) or not isinstance(failed_loads, int) or failed_loads != 0:
            raise Refuse(f"V1 봉인 체크포인트 로드 실패 이력 존재 (failed_loads={failed_loads!r} ≠ 0) — 거부")
        ckpt_w_sha = ev_rec.get("checkpoint_weights_sha256")
        act_w_sha = ev_rec.get("active_model_weights_sha256")
        if not (_is_sha256(ckpt_w_sha) and _is_sha256(act_w_sha)) or ckpt_w_sha != act_w_sha:
            raise Refuse("V1 봉인 가중치↔활성모델 지문(checkpoint_weights_sha256/active_model_weights_sha256) 누락 또는 불일치 — 구형/약한 증거 거부")
        if ev_rec.get("weights_match") is not True:
            raise Refuse("V1 봉인 weights_match ≠ True — 가중치 결속 미입증 봉인 거부")
        w_cnt = ev_rec.get("weight_param_count")
        if isinstance(w_cnt, bool) or not isinstance(w_cnt, int) or w_cnt < 1:
            raise Refuse(f"V1 봉인 활성 모델 파라미터 수 부족 ({w_cnt!r} < 1) — 거부")
        w_xform = ev_rec.get("weight_transform")
        if not isinstance(w_xform, str) or not w_xform.strip():
            raise Refuse("V1 봉인 weight_transform 누락 — 거부")
        wt_parsed, wt_why = U.validate_weight_transform_evidence(ev_rec)
        if wt_parsed is None:
            raise Refuse(f"V1 봉인 가중치 대조 변환/개수 불변량 위반 ({wt_why}) — 구형 부분집합·미등록 변환 거부")
        if ev_rec.get("pre_eval_weights_verified") is not True or ev_rec.get("pre_eval_active_model_weights_sha256") != ckpt_w_sha:
            raise Refuse("V1 봉인 평가 전 활성 모델 가중치 재검증 증거(pre_eval_weights_verified) 누락 또는 불일치 — 거부")
        if ev_rec.get("pre_seal_weights_verified") is not True or ev_rec.get("pre_seal_active_model_weights_sha256") != ckpt_w_sha:
            raise Refuse("V1 봉인 봉인 직전 활성 모델 가중치 재검증 증거(pre_seal_weights_verified) 누락 또는 불일치 — 거부")
        for k_, want_ in (("model", "uma-s-1p1"), ("task", "omat"), ("inference_settings", "default")):
            if calc_rec.get(k_) != want_:
                raise Refuse(f"V1 봉인 UMA {k_} = {calc_rec.get(k_)!r} ≠ {want_}")
        # GL R14 (agy B-P2-3): 실행 때 결박이 본 fairchem 판 · 보조 파일 핀을 판정이 오프라인으로 다시 본다
        if calc_rec.get("fairchem.core") != U._UMA_PROVEN_FAIRCHEM_VERSION:
            raise Refuse(f"V1 봉인 calc['fairchem.core'] = {str(calc_rec.get('fairchem.core'))[:40]!r} ≠ {U._UMA_PROVEN_FAIRCHEM_VERSION} "
                         f"— 가중치 증명이 입증된 판의 봉인만 판정한다")
        aux_why = _sealed_aux_pins_why(ev_rec.get("aux_package_loads"))
        if aux_why:
            raise Refuse(f"V1 봉인 loaded_checkpoint_evidence.aux_package_loads {aux_why} — 거부")
        ckpt_sha = ck_ok["sha256"]
    ref_shas, ref_man = stage1_ref_shas(v1_src)
    in_shas = S.get("inputs_sha256")
    if not isinstance(in_shas, dict) or in_shas != ref_shas:
        diff = sorted(k for k in set(ref_shas) | (set(in_shas) if isinstance(in_shas, dict) else set())
                      if (in_shas.get(k) if isinstance(in_shas, dict) else None) != ref_shas.get(k))
        raise Refuse(f"V1 봉인의 inputs_sha256 이 1 단계 정본 17 개 입력 · manifest · SHA256SUMS 와 불일치 ({diff[:5]}) — 판정 거부")
    pts = S["points"]
    if not isinstance(pts, list) or not all(isinstance(p, dict) for p in pts):
        raise Refuse("V1 봉인 points 가 dict 목록이 아니다")
    if tuple(p["delta_A"] for p in pts) != tuple(G.DELTAS) or pts[0]["delta_A"] != 0.0:
        raise Refuse("봉인 점 δ ≠ 1 단계 DELTAS (첫 점 δ 0)")
    ref_main_tags = [p["tag"] for p in ref_man["points"] if p.get("kind") == "main"]
    if [p.get("tag") for p in pts] != ref_main_tags:
        raise Refuse("V1 봉인 점 꼬리표 (tag) 가 1 단계 정본 manifest 주 점 15 개와 다르다")
    for p in pts:
        want_in = ref_shas.get(p["tag"] + ".in")
        if p.get("in_sha256") != want_in:
            raise Refuse(f"V1 봉인 점 {p.get('tag')} 의 in_sha256 ({str(p.get('in_sha256'))[:16]}) ≠ 1 단계 정본 ({str(want_in)[:16]})")
        if not _is_finite_num(p.get("E_eV")):
            raise Refuse(f"V1 봉인 점 {p.get('tag')} 의 에너지가 유한하지 않다")
        if p.get("forces_eV_A") is not None and not _forces_finite(p.get("forces_eV_A")):
            raise Refuse(f"V1 봉인 점 {p.get('tag')} 의 힘 배열에 비유한 값이 있다")
    with open(dft_result, "rb") as _fh_res:
        dft_result_bytes = _fh_res.read()
    dft_result_sha = hashlib.sha256(dft_result_bytes).hexdigest()
    res = json.loads(dft_result_bytes.decode("utf-8"))
    if not isinstance(res, dict):
        raise Refuse("1 단계 결과 기록 JSON 루트가 객체 (dict) 가 아니다")
    g3 = _find_g3(res)
    if g3 is None:
        raise CannotJudge("1 단계 결과 기록에서 G3 판정을 못 찾았다 — 판정 못 함")
    if g3 != "통과":
        raise CannotJudge(f"1 단계 G3 = {g3} — DFT 곡선 없음 · 판정 못 함 (카드 §5 판정_못_함)")
    files = res.get("파일") or {}
    want = next((v.get("sha256") for k, v in files.items() if os.path.basename(k) == os.path.basename(dft_csv) and isinstance(v, dict)), None)
    with open(dft_csv, "rb") as _fh_csv:
        dft_csv_bytes = _fh_csv.read()
    dft_csv_sha = hashlib.sha256(dft_csv_bytes).hexdigest()
    if want is None or dft_csv_sha != want:
        raise Refuse("DFT 점 CSV sha256 이 1 단계 결과 기록과 다르다 (또는 기록이 없다)")
    ref_area_raw = ref_man.get("area_A2")
    if not _is_finite_num(ref_area_raw) or float(ref_area_raw) <= 0.0:
        raise Refuse("1 단계 정본 manifest 넓이 (area_A2) 가 유한한 양수가 아니다")
    ref_area = float(ref_area_raw)
    a_sealed = S.get("area_A2")
    if not _is_finite_num(a_sealed) or float(a_sealed) <= 0.0 or abs(float(a_sealed) - ref_area) > AREA_TOL:
        raise Refuse("봉인 넓이가 유한한 양수가 아니거나 1 단계 정본 manifest 넓이와 다르다")
    A = float(a_sealed)
    a_res = (((res.get("계산") or {}).get("구조")) or {}).get("area_A2")
    if not _is_finite_num(a_res) or float(a_res) <= 0.0 or abs(float(a_res) - A) > AREA_TOL or abs(float(a_res) - ref_area) > AREA_TOL:
        raise Refuse("봉인 넓이가 1 단계 결과 기록의 유한한 양수 넓이 · 정본 manifest 넓이와 다르다 (또는 기록이 없다)")
    rows = list(csv.DictReader(io.StringIO(dft_csv_bytes.decode("utf-8"), newline="")))
    dft = {}
    for r in rows:
        d_raw = float(r["delta_A"])
        v_raw = float(r["dE_per_A_J_m2"])
        if not (math.isfinite(d_raw) and math.isfinite(v_raw)):
            raise Refuse("DFT CSV 에 비유한 숫자 (NaN/Inf) 가 있다")
        d = round(d_raw, 6)
        if d in dft:
            raise Refuse(f"DFT CSV δ {d} 가 두 번")
        dft[d] = v_raw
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
           "inputs_sha256": {"sealed": got, "dft_csv": dft_csv_sha, "dft_result": dft_result_sha,
                             "stage1_manifest": ref_shas["manifest.json"], "stage1_sums": ref_shas["SHA256SUMS"],
                             **({"checkpoint": ckpt_sha} if ckpt_sha else {})},
           "definition": "ΔE(δ)/A = [E(δ) − E(δ0 주)] / A × 16.0217663 J/m² · A = 1 단계 manifest 넓이 (gb_rigid_separation read 와 같다) · 보정 없음",
           "gates": {"V1①": {"metric": "|W_UMA^rigid − W_DFT^rigid| (δ 10 · DFT 주 k)", "value_J_m2": d10, "threshold_J_m2": V1_TOL, "pass": g1},
                     "V1②": {"metric": "ΔE(δ)/A RMSE (15 점)", "value_J_m2": rmse, "threshold_J_m2": V1_RMSE_MAX, "pass": g2, "n": len(uma)}},
           "V1_pass": g1 and g2, "stage1_G3": g3,
           "⛔": "게이트 표만 (|Δ| · RMSE) — W 값 · 곡선은 봉인 파일에만 · 화면에는 통과 / 못 넘음만"}
    if out_json:
        coll_w = _out_json_collision(out_json, _v1_judge_protected(sealed=sealed, dft_csv=dft_csv, dft_result=dft_result, v1_src=v1_src))
        if coll_w:
            raise Refuse(f"출력 경로 (--json) 가 원본 {coll_w} 과 같은 파일을 가리킨다 — 원본 덮어쓰기 거부")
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


def pick_top(ids, rec_fn, k=TOP_K):
    """⑦ 순서대로 앞 k 개 — 개정 2 ②: ④ 는 rec_fn 으로 다시 재어 기록만 (걸려도 빼지 않는다) → (고른 것, 기록 [{cid, ok, dev_min_A, …}])."""
    acc, recs = [], []
    for cid in ids:
        if len(acc) >= k:
            break
        r = rec_fn(cid)
        recs.append({"cid": cid, **r})
        acc.append(cid)
    return acc, recs


def separable(gap1):
    """입계 하나가 z 면 하나로 갈리는가 (접어도 알갱이가 안 섞인다) — V3 입력 · 열기의 전제 (입계마다 · 개정 2 ④)."""
    return gap1 > MARGIN_MIN


def separable_gb(at, lab):
    """입계마다 (① 셀 가운데 · ② 셀 경계) z 틈 (gb_csl_bicrystal.gb_gap_pair · 알갱이 표지로 펼친 z) 과 갈림 — 옛 '입계 1' 하나만이 아니다.
    반환 ({gb: 갈림}, {gb: 틈 Å})."""
    g = B.gb_gap_pair(at, lab)
    return {k: separable(v) for k, v in g.items()}, g


def openable_of(st, at, lab, cset):
    """개정 2 ④ · 3_4 — 상태 st (이완 끝 입계 상태 at · 알갱이 표지 lab) 의 입계마다 열 수 있는가 = 끝면 (후보 파일 묶음 cset · 만든 그대로 δ 0) 이
    그 입계에서 갈리고 그리고 그 상태 (이완 끝) 도 그 입계에서 갈린다 (둘 다 — 해석 · 질문). 반환 {gap_A, state_separable, term_separable_delta0,
    openable, mixing (못 여는 입계 목록)}."""
    ssep, gaps = separable_gb(at, lab)
    sd0 = cset.get("separable_delta0")
    if not isinstance(sd0, dict) or any(not isinstance(sd0.get(k), bool) for k in B.GBS):
        raise Refuse("후보 묶음 separable_delta0 값이 불리언 (bool) 이 아니다")
    tsep = {k: sd0[k] for k in B.GBS}
    op = {k: bool(tsep[k] and ssep[k]) for k in B.GBS}
    return {"gap_A": gaps, "state_separable": ssep, "term_separable_delta0": tsep, "openable": op, "mixing": [k for k in B.GBS if not op[k]]}


def fit_c(pts, lo=min(C_SCAN), hi=max(C_SCAN)):
    """⑧ (Δc, E) 점들 → 맞춤 이차식의 [lo, hi] 안 최저 Δc. 점 < 3 이면 Δc 0 (다듬지 않음). 끝이면 표지."""
    pts_ok = [(float(x), float(y)) for x, y in pts if _is_finite_num(x) and _is_finite_num(y)]
    xs = np.array([p[0] for p in pts_ok], float)
    ys = np.array([p[1] for p in pts_ok], float)
    if len(xs) < 3:
        return {"dc_A": 0.0, "how": f"유한 점 {len(xs)} 개 (< 3) — 다듬지 않음", "flag": True, "n": len(xs)}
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
    """⑨ 수렴한 상태 → σ̄ 순위 (개정 2 ② · σ̄ = ΔE/(2A) · 표지 '두 입계 다름 (평균)' · 각 면 최저 대비 차이 · 면 간 입계 형성에너지 직접 비교 불가) ·
    고른 상태 = σ̄ 최저 (V3b '고른 상태') · 근접 (σ̄ 차 ≤ 0.01 J/m² · 기록) · 진 꼴의 최저 · 미수렴 뺌. 상태 = {sid, variant, E_eV, converged}."""
    if not _is_finite_num(A) or float(A) <= 0.0:
        raise Refuse(f"비정상 넓이 A={A!r} — 순위 계산 거부")
    for st_ in states:
        if not isinstance(st_.get("converged"), bool):
            raise Refuse(f"상태 {st_.get('sid')!r}: converged 가 불리언 (bool) 이 아니다 ({st_.get('converged')!r})")
        if st_["converged"] and not _is_finite_num(st_.get("E_eV")):
            raise Refuse(f"상태 {st_.get('sid')!r}: 수렴 상태에서 E_eV 가 유한한 숫자가 아니다 ({st_.get('E_eV')!r})")
    ok = sorted([s for s in states if s["converged"]], key=lambda s: (s["E_eV"], s["sid"]))
    dropped = [s["sid"] for s in states if not s["converged"]]
    lab = {"sigma_bar_label": SIGMA_BAR_LABEL, "sigma_bar_def": B.SIGMA_BAR}
    lab.update({"sigma_bar_rel_scope": SIGMA_BAR_REL_SCOPE, "sigma_bar_rel_note": SIGMA_BAR_REL_NOTE, "cross_plane_comparable": False})
    if not ok:
        return {"chosen": None, "near": [], "lost_variant_min": None, "sigma_bar_rel_J_m2": {}, **lab, "ranked": [], "dropped_unconverged": dropped}
    e0 = ok[0]["E_eV"]
    ds = {s["sid"]: (s["E_eV"] - e0) / (2.0 * A) * JM2 for s in ok}
    near = [s["sid"] for s in ok if ds[s["sid"]] <= SIGMA_NEAR + EPS]
    lose = [s for s in ok if s["variant"] != ok[0]["variant"]]
    return {"chosen": ok[0]["sid"], "near": near, "lost_variant_min": lose[0]["sid"] if lose else None,
            "sigma_bar_rel_J_m2": ds, **lab, "ranked": [s["sid"] for s in ok], "dropped_unconverged": dropped}


def v3b_set(ranked, states, A, n=V3B_N, tie=V3B_TERM_TIE):
    """개정 2 ⑤ — V3b 셋: σ̄ 순위 (ranked · 수렴 상태 sid · E 오름) 에서 끝면 (꼴 × 끝면 묶음 = group) 마다 첫 상태 (= 그 끝면의 σ̄ 최저) →
    σ̄ 오름으로 앞에서부터 — 이미 남긴 끝면과 σ̄ 차 ≤ tie (0.001 J/m²) 면 같은 끝면 (대칭으로 같은 나눔) 으로 쳐서 빼고 (적고) · n 개까지.
    순위 전체의 앞 n 이 아니다 (개정 1 읽기와 다르다). 반환 (sid 목록, {per_term, same_as, tie_J_m2, rule, sigma_bar_label})."""
    info = {"per_term": [], "same_as": [], "tie_J_m2": tie, "rule": V3B_SELECT, "sigma_bar_label": SIGMA_BAR_LABEL,
            "sigma_bar_rel_scope": SIGMA_BAR_REL_SCOPE, "cross_plane_comparable": False}
    if not ranked:
        return [], info
    e0 = states[ranked[0]]["E_eV"]
    sb = {s: (states[s]["E_eV"] - e0) / (2.0 * A) * JM2 for s in ranked}
    first = {}
    for s in ranked:
        first.setdefault(states[s]["group"], s)
    mins = [s for s in ranked if first.get(states[s]["group"]) == s]
    kept = []
    for s in mins:
        if len(kept) >= n:
            break
        hit = next((k for k in kept if abs(sb[s] - sb[k]) <= tie + EPS), None)
        if hit is not None:
            info["same_as"].append({"sid": s, "group": states[s]["group"], "same_as": hit, "dsigma_bar_J_m2": abs(sb[s] - sb[hit])})
            continue
        kept.append(s)
    info["per_term"] = [{"group": states[s]["group"], "sid": s, "sigma_bar_rel_J_m2": sb[s]} for s in mins]
    return kept, info


def pick_open(ranked, openable, srel, v3_ok=None):
    """개정 2 3_4 · 개정 3 Q7 — 입계마다 (① 셀 가운데 · ② 셀 경계) 그 입계를 열 수 있고 v3_input_check 를 엄격히 통과한 (ok is True) 상태 중 σ̄ 최저 = 대표 (W① · W②) ·
    없으면 '못 엶' (전부 탈락 all_rejected vs 검사 미실시 unchecked 를 v3_state 로 분리 기록) · 같은 상태면 하나 (same_state) · 근접 = 조건을 넘은 상태 중 대표에서 σ̄ 0.01 J/m² 안.
    v3_ok 가 주어지면 strict bool True 만 허용 (False · None · 누락 · 문자열 'true' · 정수 1 모두 거부)."""
    out = {}
    for k in B.GBS:
        ok = [s for s in ranked if openable[s][k]]
        skipped, unchecked = [], []
        if v3_ok is not None:
            skipped = [s for s in ok if (v3_ok.get(s) or {}).get(k) is False]
            unchecked = [s for s in ok if not isinstance((v3_ok.get(s) or {}).get(k), bool)]
            ok = [s for s in ok if (v3_ok.get(s) or {}).get(k) is True]
        if not ok:
            rec = {"sid": None, "status": OPEN_NO, "near": []}
            if v3_ok is not None:
                rec["v3_state"] = ("all_rejected" if skipped and not unchecked else
                                   ("unchecked" if unchecked and not skipped else
                                    ("rejected_and_unchecked" if skipped and unchecked else "no_openable")))
            if skipped:
                rec["skipped_v3_check"] = skipped
            if unchecked:
                rec["unchecked_v3_check"] = unchecked
            out[k] = rec
            continue
        r0 = srel[ok[0]]
        rec = {"sid": ok[0], "status": OPEN_YES, "near": [s for s in ok if srel[s] - r0 <= SIGMA_NEAR + EPS]}
        if v3_ok is not None:
            rec["v3_state"] = "verified"
        if skipped:
            rec["skipped_v3_check"] = skipped
        if unchecked:
            rec["unchecked_v3_check"] = unchecked
        out[k] = rec
    out["same_state"] = out[B.GB_MID]["sid"] is not None and out[B.GB_MID]["sid"] == out[B.GB_EDGE]["sid"]
    return out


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
    """⑫ |ΔW| ≤ 0.01 J/m² → 얇은 셀 그대로 · 아니면 두꺼운 셀이 주 셀 · W 없음/비유한(미판정)이면 주 셀 None (V3 인계 차단)."""
    if not (_is_finite_num(w_thin) and _is_finite_num(w_thick)) or not math.isfinite(abs(float(w_thick) - float(w_thin))):
        return {"pass": None, "main": None, "ready": False, "why": "W 가 없어 두께 판정 못 함 (미수렴 · 보류) — V3 인계 차단"}
    dw = abs(float(w_thick) - float(w_thin))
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


def recentre(at, lab, gb=B.GB_EDGE):
    """입계 gb 틈 가운데를 z 0 ≡ c 로 · z ∈ [0, c) 로 접는다 → (구조, 그 입계 틈). 기본 = ② 셀 경계 입계 (옛 '입계 1') · ① = c/2 옮긴 사본 —
    gb_csl_bicrystal.to_boundary (개정 2 ③). 틈 ≤ MARGIN_MIN 이면 접을 때 알갱이가 섞일 수 있다 (부르는 쪽이 본다)."""
    a, info = B.to_boundary(at, lab, gb)
    return a, info["gap_A"]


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


def _v3_check(at):
    return (V3_CHECK_IMPL or B.v3_input_check)(at)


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


_COMP1_REF_CACHE = {}
_CANON_CANDS_CACHE = {}


def _ref_plane_from_comp1(plane):
    """봉인 벌크 comp1 V0 에서 면 plane 의 기준 셀 · oriented_bulk · 층 수를 재구성 (캐시)."""
    if plane not in _COMP1_REF_CACHE:
        bulk_at, _ = B.read_bulk()
        bc = B.bulk_cells(bulk_at)
        pc = B.plane_cell(bc["prim"], bc["conv"], B.PLANES[plane]["hkl"])
        ob = B.oriented_bulk(bc["basis"], pc)
        n = B.n_layers_for(pc["d"])
        _COMP1_REF_CACHE[plane] = (pc, ob, n)
    return _COMP1_REF_CACHE[plane]


def _ref_plane_canonical_cands(plane):
    """구조 전용 정본 (counts.csv · counts_candidates.csv · 고정 SHA-256 핀) 에서 등록 면의 기준 끝면·후보 ID·이동 집합을 읽는다."""
    if plane not in _CANON_CANDS_CACHE:
        cdir = os.path.join(REPO, AMEND2_COUNTS_DIR)
        cp = os.path.join(cdir, "counts.csv")
        ccp = os.path.join(cdir, "counts_candidates.csv")
        if not (os.path.isfile(cp) and os.path.isfile(ccp)):
            raise Refuse(f"구조 전용 정본 CSV ({AMEND2_COUNTS_DIR}) 가 없다 — 등록 면 후보 완전성 검증 불가")
        if _sha(cp) != AMEND2_COUNTS_CSV_SHA256 or _sha(ccp) != AMEND2_COUNTS_CANDIDATES_SHA256:
            raise Refuse("구조 전용 정본 CSV (counts.csv · counts_candidates.csv) SHA-256 이 고정 정본과 다르다")
        ref_terms, ref_cands = {}, {}
        for row in csv.DictReader(open(cp, encoding="utf-8")):
            if row.get("plane") == plane and row.get("variant") in B.REPORT_VARIANTS:
                ref_terms[int(row["term"])] = (
                    float(row["z0_A"]),
                    bool(int(row["sep_gb1_mid_delta0"])),
                    bool(int(row["sep_gb2_edge_delta0"])),
                )
        for row in csv.DictReader(open(ccp, encoding="utf-8")):
            if row.get("plane") == plane:
                key_ = (row["variant"], int(row["term"]), int(row["i"]), int(row["j"]))
                ref_cands[key_] = (
                    float(row["t_x_A"]),
                    float(row["t_y_A"]),
                    bool(int(row["sep_gb1_mid_delta0"])),
                    bool(int(row["sep_gb2_edge_delta0"])),
                )
        pc_ref, _, _ = _ref_plane_from_comp1(plane)
        n1, n2, _ = B.t_grid(pc_ref["u1"], pc_ref["u2"])
        _CANON_CANDS_CACHE[plane] = (ref_terms, ref_cands, [int(n1), int(n2)])
    return _CANON_CANDS_CACHE[plane]


def load_candidates(path, want_sha=None):
    h = _sha(path)
    if want_sha and h != want_sha:
        raise Refuse(f"후보 파일 sha256 불일치 ({h[:16]} ≠ {want_sha[:16]})")
    C = json.load(open(path, encoding="utf-8"))
    if C.get("schema") != CAND_SCHEMA or C.get("amendment") != B.AMEND2:
        raise Refuse(f"후보 파일 꼴 {C.get('schema')} ≠ {CAND_SCHEMA} (개정 2) — 개정 1 후보 파일 (④ 게이트 · H_TIE 1e-6) 은 안 받는다 · "
                     "gb_csl_bicrystal.py build 로 다시 만든다")
    miss = [k for k in NEED if k not in C]
    if miss:
        raise Refuse(f"후보 파일에 {miss} 가 없다 (gb_csl_bicrystal.py build 가 만든 파일이 아니다)")
    plane = C.get("plane")
    if not isinstance(plane, str) or (plane not in B.PLANES and plane != "toy"):
        raise Refuse(f"후보 파일 면 이름 {plane!r} 이 허용 목록 ({sorted(B.PLANES)} · toy) 에 없다")
    if not isinstance(C["sets"], list):
        raise Refuse("후보 파일 sets 가 목록이 아니다")
    bad = [i for i, r in enumerate(C["sets"]) if not isinstance(r.get("separable_delta0"), dict) or set(r["separable_delta0"]) != set(B.GBS)]
    if bad:
        raise Refuse(f"후보 파일 묶음 {bad[:5]} 에 입계마다 갈림 (separable_delta0 · ① · ②) 이 없다 (개정 2 ④)")
    for i, r in enumerate(C["sets"]):
        if any(not isinstance(r["separable_delta0"][k], bool) for k in B.GBS):
            raise Refuse(f"후보 파일 묶음 {i}: separable_delta0 값이 불리언 (bool) 이 아니다 ({r['separable_delta0']!r})")
        if "separable_delta_max" in r:
            sdm = r["separable_delta_max"]
            if not isinstance(sdm, dict) or set(sdm) != set(B.GBS) or any(not isinstance(sdm[k], bool) for k in B.GBS):
                raise Refuse(f"후보 파일 묶음 {i}: separable_delta_max 값이 불리언 (bool) 사전이 아니다")
        for bk in ("stoich_ok", "ps4_ok", "dipole_ok"):
            if bk in r and not isinstance(r[bk], bool):
                raise Refuse(f"후보 파일 묶음 {i}: {bk} 가 불리언 (bool) 이 아니다 ({r[bk]!r})")
        if r.get("translations"):
            for bk in ("stoich_ok", "ps4_ok", "dipole_ok"):
                if bk in r and r[bk] is not True:
                    raise Refuse(f"후보 파일 묶음 {i}: 후보가 있는데 {bk} 가 True 가 아니다")
    if tuple(round(float(x), 6) for x in C["gaps_A"]) != tuple(GAPS):
        raise Refuse(f"⑥ 간격 격자 {C['gaps_A']} ≠ 카드 {list(GAPS)}")
    if isinstance(C["n_layers"], bool) or not isinstance(C["n_layers"], int) or C["n_layers"] < 1:
        raise Refuse(f"n_layers = {C['n_layers']!r} (양의 정수여야)")
    if abs(C["nd_A"] - C["n_layers"] * C["d_A"]) > 1e-6:
        raise Refuse("nd ≠ 층 수 × d")
    try:
        pc, ob = _pc_ob(C)
    except Exception as e:
        raise Refuse(f"oriented_bulk / u1 / u2 / s 파싱 실패: {e}") from e
    u1, u2, sv = pc["u1"], pc["u2"], pc["s"]
    if abs(u1[2]) > 1e-6 or abs(u2[2]) > 1e-6 or abs(sv[2] - pc["d"]) > 1e-6:
        raise Refuse("후보 파일 u1 · u2 ⟂ z 또는 s_z = d_A 조건 위반")
    area_calc = float(np.linalg.norm(np.cross(u1, u2)))
    if abs(area_calc - float(C["area_A2"])) > AREA_TOL:
        raise Refuse(f"후보 파일 넓이 area_A2 ({C['area_A2']}) ≠ |u1 × u2| ({area_calc:.6f})")
    if np.abs(ob.cell.array - np.array([u1, u2, sv])).max() > 1e-5:
        raise Refuse("후보 파일 oriented_bulk 셀이 [u1, u2, s] 와 다르다")
    n_ob = len(ob)
    if C.get("n_atoms") is not None and int(C["n_atoms"]) != 2 * C["n_layers"] * n_ob:
        raise Refuse(f"후보 파일 n_atoms ({C.get('n_atoms')}) ≠ 2 × n_layers × len(oriented_bulk) ({2 * C['n_layers'] * n_ob})")
    ob_syms = ob.get_chemical_symbols()
    ob_comp = {e: ob_syms.count(e) for e in sorted(set(ob_syms))}
    seen_vt = set()
    for si, r in enumerate(C["sets"]):
        v_ = r.get("variant")
        if v_ not in B.VARIANTS:
            raise Refuse(f"후보 파일 묶음 {si}: 허용되지 않은 꼴 variant={v_!r}")
        tm_ = r.get("term")
        if isinstance(tm_, bool) or not isinstance(tm_, int):
            raise Refuse(f"후보 파일 묶음 {si}: term={tm_!r} 이 정수가 아니다")
        if (v_, tm_) in seen_vt:
            raise Refuse(f"후보 파일 묶음 {si}: 중복 (variant={v_}, term={tm_})")
        seen_vt.add((v_, tm_))
        g_syms = (r.get("grain1") or {}).get("symbols") or []
        g_comp = {e: g_syms.count(e) for e in sorted(set(g_syms))}
        want_comp = {e: cnt_ * C["n_layers"] for e, cnt_ in ob_comp.items()}
        if g_comp != want_comp:
            raise Refuse(f"후보 파일 묶음 {si}: 알갱이 1 조성 ({g_comp}) ≠ oriented_bulk × n_layers ({want_comp})")
        if not grain_consistent(C, si):
            raise Refuse(f"후보 파일 묶음 {si}: 알갱이 1 이 oriented_bulk 재구성 (make_grain) 과 불일치")
        # FJ P1-6: 최초 분리 표지 (separable_delta0 · separable_delta_max) 를 기하에서 직접 재검증
        g_pos = np.asarray(r["grain1"]["positions"], float)
        at0_, lab0_ = B.assemble(g_syms, g_pos, u1, u2, float(C["nd_A"]), v_, (0.0, 0.0, 0.0), 0.0)
        g0_ = B.gb_gap_pair(at0_, lab0_)
        want_sep0 = {k_: bool(g0_[k_] > B.SEP_MIN) for k_ in B.GBS}
        if r["separable_delta0"] != want_sep0:
            raise Refuse(f"후보 파일 묶음 {si}: separable_delta0 ({r['separable_delta0']}) ≠ 기하 재검증 ({want_sep0}) — 분리 표지 위조/불일치 거부")
        if "separable_delta_max" in r:
            atx_, labx_ = B.assemble(g_syms, g_pos, u1, u2, float(C["nd_A"]), v_, (0.0, 0.0, 0.0), max(GAPS))
            gx_ = B.gb_gap_pair(atx_, labx_)
            want_sepx = {k_: bool(gx_[k_] > B.SEP_MIN) for k_ in B.GBS}
            if r["separable_delta_max"] != want_sepx:
                raise Refuse(f"후보 파일 묶음 {si}: separable_delta_max ({r['separable_delta_max']}) ≠ 기하 재검증 ({want_sepx}) — 분리 표지 위조/불일치 거부")
        trs = r.get("translations")
        if not isinstance(trs, list):
            raise Refuse(f"후보 파일 묶음 {si}: translations 가 목록이 아니다")
        for ti, tr in enumerate(trs):
            if not isinstance(tr, dict):
                raise Refuse(f"후보 파일 묶음 {si} 이동 {ti}: 항목이 dict 가 아니다")
            ii, jj = tr.get("i"), tr.get("j")
            if isinstance(ii, bool) or not isinstance(ii, int) or isinstance(jj, bool) or not isinstance(jj, int):
                raise Refuse(f"후보 파일 묶음 {si} 이동 {ti}: i/j 격자 지수가 정수가 아니다")
            tv = tr.get("t_A")
            if (not isinstance(tv, (list, tuple)) or len(tv) != 3
                    or any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(float(x)) for x in tv)):
                raise Refuse(f"후보 파일 묶음 {si} 이동 {ti}: t_A 가 유한한 3 벡터가 아니다")
            if abs(float(tv[2])) > 1e-6:
                raise Refuse(f"후보 파일 묶음 {si} 이동 {ti}: 면외 이동 성분 t_z={tv[2]} ≠ 0 — 면내 이동만 허용")
    if plane in B.PLANES and (C.get("bulk") or {}).get("sha256") == B.COMP1_SHA256:
        pc_ref, ob_ref, n_ref = _ref_plane_from_comp1(plane)
        if abs(float(C["area_A2"]) - pc_ref["area"]) > AREA_TOL or abs(float(C["d_A"]) - pc_ref["d"]) > 1e-4:
            raise Refuse(f"후보 파일 면 {plane} 의 넓이/층간격이 봉인 벌크 comp1 V0 기준과 다르다")
        if np.abs(u1 - pc_ref["u1"]).max() > 1e-4 or np.abs(u2 - pc_ref["u2"]).max() > 1e-4 or np.abs(sv - pc_ref["s"]).max() > 1e-4:
            raise Refuse(f"후보 파일 면 {plane} 의 셀 벡터 [u1, u2, s] 가 봉인 벌크 comp1 V0 기준과 다르다")
        if C["n_layers"] != n_ref:
            raise Refuse(f"후보 파일 면 {plane} 의 n_layers ({C['n_layers']}) ≠ comp1 기준 ({n_ref})")
        if ob_syms != ob_ref.get_chemical_symbols() or np.abs(ob.positions - ob_ref.positions).max() > 1e-4:
            raise Refuse(f"후보 파일 면 {plane} 의 oriented_bulk 원소/좌표가 봉인 벌크 comp1 V0 기준과 다르다")
        # FJ P1-6: 등록 면의 후보 ID · 끝면 · 이동 집합을 구조 전용 정본 (counts.csv · counts_candidates.csv) 과 완전 대조
        ref_terms, ref_cands, ref_tgrid = _ref_plane_canonical_cands(plane)
        if C.get("t_grid") != ref_tgrid:
            raise Refuse(f"후보 파일 면 {plane} 의 t_grid ({C.get('t_grid')}) ≠ 구조 정본 ({ref_tgrid})")
        ref_sets = {r["term"]: r for r in C["sets"] if r["variant"] in B.REPORT_VARIANTS}
        if set(ref_sets) != set(ref_terms):
            raise Refuse(f"후보 파일 면 {plane} 의 ref 끝면 집합 ({sorted(ref_sets)}) ≠ 구조 정본 ({sorted(ref_terms)}) — 후보 누락/변조 거부")
        n1, n2 = ref_tgrid
        got_cands = {}
        for tm_id, (rz0, rsep1, rsep2) in ref_terms.items():
            r = ref_sets[tm_id]
            if abs(float(r.get("z0_A", -1e9)) - rz0) > 1e-4:
                raise Refuse(f"후보 파일 면 {plane} 끝면 {tm_id}: z0_A ({r.get('z0_A')}) ≠ 정본 ({rz0})")
            if r["separable_delta0"] != {B.GB_MID: rsep1, B.GB_EDGE: rsep2}:
                raise Refuse(f"후보 파일 면 {plane} 끝면 {tm_id}: separable_delta0 ≠ 구조 정본")
            for tr in r["translations"]:
                ii, jj, tv = tr["i"], tr["j"], np.asarray(tr["t_A"], float)
                if not (0 <= ii < n1 and 0 <= jj < n2):
                    raise Refuse(f"후보 파일 면 {plane} 끝면 {tm_id}: 격자 지수 ({ii}, {jj}) 범위 밖 ({n1}×{n2})")
                exp_t = (ii / n1) * u1 + (jj / n2) * u2
                if np.abs(tv - exp_t).max() > 1e-4:
                    raise Refuse(f"후보 파일 면 {plane} 끝면 {tm_id} ({ii},{jj}): 이동 벡터 t_A ≠ 격자 이동 벡터")
                ckey = (r["variant"], tm_id, ii, jj)
                if ckey in got_cands:
                    raise Refuse(f"후보 파일 면 {plane}: 중복 후보 {ckey}")
                got_cands[ckey] = (float(tv[0]), float(tv[1]))
        if set(got_cands) != set(ref_cands):
            miss_c = sorted(set(ref_cands) - set(got_cands))
            extra_c = sorted(set(got_cands) - set(ref_cands))
            raise Refuse(f"후보 파일 면 {plane}: 후보 집합 ({len(got_cands)}) ≠ 구조 정본 ({len(ref_cands)}) "
                         f"(누락 {len(miss_c)} {miss_c[:3]} · 추가 {len(extra_c)} {extra_c[:3]}) — 후보 누락/변조 거부")
        for ckey, (tx, ty) in got_cands.items():
            rtx, rty, _, _ = ref_cands[ckey]
            if abs(tx - rtx) > 1e-4 or abs(ty - rty) > 1e-4:
                raise Refuse(f"후보 파일 면 {plane} 후보 {ckey}: 이동 벡터 ({tx}, {ty}) ≠ 정본 ({rtx}, {rty})")
    return C, h


def cand_list(C):
    """후보 목록 — 개정 2 ②: ref 꼴만 받는다 (rot 후보가 있으면 ③ 이 rot 을 통과시켰다는 뜻 — 거부 · 벌크 · 도구를 본다)."""
    out = []
    for si, rec in enumerate(C["sets"]):
        if rec["variant"] not in B.REPORT_VARIANTS and rec["translations"]:
            raise Refuse(f"{rec['variant']} 꼴 후보 {len(rec['translations'])} (끝면 {rec['term']}) — 개정 2 ② 보고량은 ref 꼴만 "
                         "(rot 는 ③ 에서 걸려야 한다 · 벌크 · 도구를 본다)")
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


def _calc_fingerprint(calc):
    """계산기 클래스 · 매개변수 · 속성 · 이완 설정 · 드라이버 지문 (단독 relax_job 재개에서도 계산기 변경 감지)."""
    cls = f"{type(calc).__module__}.{type(calc).__qualname__}" if calc is not None else "None"
    params = getattr(calc, "parameters", None)
    pnorm = {str(k): repr(v) for k, v in sorted(params.items())} if isinstance(params, dict) else repr(params)
    extra = {}
    for attr in ("task_name", "model_name", "name", "checkpoint_path", "ckpt_path", "model_path"):
        v = getattr(calc, attr, None)
        if v is not None:
            extra[attr] = repr(v)
    if (not isinstance(params, dict) or not params) and hasattr(calc, "__dict__"):
        for k, v in sorted(calc.__dict__.items()):
            if k.startswith("_") or k in ("atoms", "results", "prefix", "directory", "label", "parameters", "nl", "use_cache", "implemented_properties", "ignored_changes"):
                continue
            if isinstance(v, (int, float, str, bool, list, tuple)):
                extra[f"attr.{k}"] = repr(v)
            elif callable(v) and hasattr(v, "__code__"):
                extra[f"fn.{k}"] = hashlib.sha256(v.__code__.co_code + repr(v.__code__.co_consts).encode()).hexdigest()[:16]
    payload = {"cls": cls, "params": pnorm, "extra": extra, "fmax": FMAX, "steps": STEPS, "opt": OPT,
               "amendment": B.AMEND2, "driver_sha256": _sha(os.path.abspath(__file__))}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def _exec_fingerprint(csha, plane, calc_info, calc=None):
    """전체 실행 지문 — 후보 · 면 · 계산기/체크포인트 · 드라이버 · 설정 · 개정."""
    ck = (calc_info or {}).get("checkpoint")
    ck_sha = ck.get("sha256") if isinstance(ck, dict) else (calc_info or {}).get("checkpoint_sha256")
    payload = {
        "candidates_sha256": csha, "plane": plane, "card": CARD, "amendment": B.AMEND2, "sweep_schema": SWEEP_SCHEMA,
        "driver_sha256": _sha(os.path.abspath(__file__)),
        "calc_fingerprint": _calc_fingerprint(calc) if calc is not None else None,
        "calc": {k: (calc_info or {}).get(k) for k in ("calc", "model", "task", "inference_settings", "lj", "emt", "fairchem.core", "torch", "cuda", "device")},
        "checkpoint_sha256": ck_sha,
        "settings": {"fmax_eV_A": FMAX, "steps": STEPS, "optimizer": OPT, "gaps_A": list(GAPS), "top_k": TOP_K,
                     "c_scan_A": list(C_SCAN), "n_refine": N_REFINE, "sigma_near_J_m2": SIGMA_NEAR,
                     "open_delta_A": OPEN_DELTA, "thick_add_A": THICK_ADD_A, "thick_tol_J_m2": THICK_TOL, "margin_min_A": MARGIN_MIN},
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest(), payload


def relax_job(at, calc, d, job, meta, quiet=False, count=None, exec_fp=None):
    """relax_masked (이온만 · 셀 고정 · FIRE 0.02 · 3,000) — 같은 작업명 · 시작 구조 · 실행/계산기 지문 · 출력 해시 결속일 때만 재사용.
    계산기/설정이 바뀌거나 외부 이완 결과 쌍 (raw_result.json · relaxed.extxyz) 이 들어온 캐시는 즉시 Refuse. 반환 (raw, 끝 구조)."""
    os.makedirs(d, exist_ok=True)
    h = struct_hash(at)
    cfp = _calc_fingerprint(calc)
    efp = exec_fp or cfp
    ip, rp, xp = (os.path.join(d, x) for x in ("init.json", "raw_result.json", "relaxed.extxyz"))
    if os.path.exists(ip):
        try:
            I = json.load(open(ip, encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise Refuse(f"손상된 캐시 메타 ({ip}) — 부분 캐시 재사용 거부") from e
        if not isinstance(I, dict) or I.get("calc_fingerprint") != cfp or I.get("exec_fingerprint") != efp:
            raise Refuse(f"캐시 폴더 ({d}) 의 실행 지문 (계산기 · 체크포인트 · 설정 · 드라이버) 이 다르다 — 오래된 캐시 재사용 거부")
        if I.get("init_sha256") == h:
            if I.get("job") != job:
                raise Refuse(f"캐시 폴더 ({d}) 의 작업명 ({I.get('job')!r}) ≠ 현재 작업 ({job!r}) — 외부 이완 캐시 재사용 거부")
            if all(os.path.exists(x) for x in (rp, xp)):
                try:
                    R = json.load(open(rp, encoding="utf-8"))
                except (OSError, ValueError) as e:
                    raise Refuse(f"손상된 이완 결과 캐시 ({rp}) — 재사용 거부") from e
                if (not isinstance(R, dict) or R.get("job") != job or R.get("init_structure_sha256") != h
                        or R.get("calc_fingerprint") != cfp or R.get("exec_fingerprint") != efp):
                    raise Refuse(f"캐시 폴더 ({d}) 의 raw_result.json 이 작업명 · 시작 구조 · 실행 지문과 불일치 — 외부 이완 결과 재사용 거부")
                if I.get("raw_result_sha256") is not None and I.get("raw_result_sha256") != _sha(rp):
                    raise Refuse(f"캐시 폴더 ({d}) 의 raw_result.json 해시가 init.json 기록과 불일치 — 외부/변조 결과 재사용 거부")
                if R.get("converged_fmax") is True and not _raw_is_finite(R):
                    raise Refuse(f"캐시 폴더 ({d}) 의 raw_result.json 이 수렴으로 표시되었으나 에너지/힘이 비유한 — 손상 캐시 거부")
                x_sha = _sha(xp)
                if R.get("relaxed_sha256") == x_sha and R.get("relaxed_extxyz_sha256") == x_sha:
                    if I.get("relaxed_extxyz_sha256") is not None and I.get("relaxed_extxyz_sha256") != x_sha:
                        raise Refuse(f"캐시 폴더 ({d}) 의 relaxed.extxyz 해시가 init.json 기록과 불일치 — 외부 이완 좌표 재사용 거부")
                    if _is_sha256(I.get("raw_result_sha256")) and _is_sha256(I.get("relaxed_extxyz_sha256")):
                        if count is not None:
                            count["이어"] += 1
                        return R, _read_relaxed(xp, at)
    for x in (rp, xp):
        if os.path.exists(x):
            os.remove(x)
    _dump(ip, {"init_sha256": h, "init_structure_sha256": h, "calc_fingerprint": cfp, "exec_fingerprint": efp,
               "job": job, "n_atoms": len(at), "meta": meta})
    raw, _ = U.relax_masked(at, [], [], calc, d, job_id=job, fmax=FMAX, steps=STEPS, optimizer=OPT, progress_s=60.0, quiet=quiet)
    if not _raw_is_finite(raw):
        raw = {**raw, "converged_fmax": False, "nonfinite": True,
               "E_final_eV": float(raw["E_final_eV"]) if _is_finite_num(raw.get("E_final_eV")) else None,
               "fmax_free_final_eV_A": float(raw["fmax_free_final_eV_A"]) if _is_finite_num(raw.get("fmax_free_final_eV_A")) else None,
               "forces_final_eV_A": raw.get("forces_final_eV_A") if _forces_finite(raw.get("forces_final_eV_A")) else None}
    r_sha = _sha(xp)
    raw = {**raw, "job": job, "init_structure_sha256": h, "calc_fingerprint": cfp, "exec_fingerprint": efp,
           "relaxed_sha256": r_sha, "relaxed_extxyz_sha256": r_sha}
    _dump(rp, raw)
    _dump(ip, {"init_sha256": h, "init_structure_sha256": h, "calc_fingerprint": cfp, "exec_fingerprint": efp,
               "job": job, "n_atoms": len(at), "meta": meta,
               "relaxed_extxyz_sha256": r_sha, "raw_result_sha256": _sha(rp)})
    if count is not None:
        count["새로"] += 1
    return raw, _read_relaxed(xp, at)


def _rigid_row_sha(fp, cfp, init_sha, cid, delta_A, e_ev=None, skip=None, overlap_min_A=None):
    """⑥ rigid.jsonl 행 무결성 해시 — 실행/계산기 지문 · 시작 구조 · 후보 · 간격 · 값 또는 겹침 제외 근거를 결속."""
    payload = {
        "exec_fingerprint": fp,
        "calc_fingerprint": cfp,
        "init_structure_sha256": init_sha,
        "cid": cid,
        "delta_A": round(float(delta_A), 6),
    }
    if skip is not None:
        payload["skip"] = str(skip)
        payload["overlap_min_A"] = round(float(overlap_min_A), 3) if _is_finite_num(overlap_min_A) else None
    else:
        payload["E_eV"] = repr(float(e_ev))
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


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
    if calc_kind == "uma" and plane not in B.PLANES:
        raise Refuse(f"UMA 훑기는 사전등록된 면 {sorted(B.PLANES)} 만 허용 (면 {plane!r} 거부)")
    A = float(C["area_A2"])
    sets_ok = {si: grain_consistent(C, si) for si in range(len(C["sets"]))}
    if not all(sets_ok.values()):
        raise Refuse(f"후보 파일 알갱이 재구성 불일치 ({sum(sets_ok.values())}/{len(sets_ok)}) — preflight 거부")
    n_sp = len(cands) * len(GAPS)
    if preflight:
        print(f"preflight ✓ · {plane} · 후보 {len(cands)} · 묶음 {len({c['group'] for c in cands})} · 강체 단일점 ≤ {n_sp} · "
              f"알갱이 다시 만들기 일치 {sum(sets_ok.values())}/{len(sets_ok)} · 원자 {C.get('n_atoms')} · 벌크 sha256 {bulk['sha256'][:16]}… (comp1 V0)")
        return 0, None
    sealed = os.path.join(out, f"sweep_{plane}.json")
    if os.path.exists(sealed + ".tmp"):
        raise Refuse(f"중단된 봉인 임시 파일 ({sealed}.tmp) 이 남아 있다 — 손상된 부분 캐시 재개 거부 (새 폴더에서 실행)")
    if os.path.exists(sealed):
        side_s = sealed + ".sha256"
        if not os.path.exists(side_s) or not open(side_s, encoding="utf-8").read().split() or open(side_s, encoding="utf-8").read().split()[0] != _sha(sealed):
            raise Refuse(f"불완전한 봉인 파일 ({sealed} · .sha256 없음/불일치) — 손상된 봉인 폴더 재개 거부 (새 폴더에서 실행)")
        raise Refuse(f"이미 봉인 파일이 있다 ({sealed}) — 봉인을 덮어쓰지 않는다")
    if cands:
        open_delta_val = open_delta_check()
        calc, info = make_calc_bound(calc_kind, device)
        fp, fp_payload = _exec_fingerprint(csha, plane, info, calc)
    else:
        open_delta_val, calc, info, fp, fp_payload = None, None, None, None, None
    os.makedirs(out, exist_ok=True)
    mp = os.path.join(out, "sweep_meta.json")
    rp = os.path.join(out, "rigid.jsonl")
    if os.path.exists(mp):
        try:
            prev_meta = json.load(open(mp, encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise Refuse("손상된 sweep_meta.json — 부분 캐시 재사용 거부") from e
        if not isinstance(prev_meta, dict) or prev_meta.get("candidates_sha256") != csha:
            raise Refuse("이 폴더는 다른 후보 파일로 시작했다 (sweep_meta.json) — 이어 돌리지 않는다")
        if cands and prev_meta.get("exec_fingerprint") != fp:
            raise Refuse("이 폴더의 실행 지문 (계산기 · 체크포인트 · 드라이버 · 설정 · 개정 · 후보) 이 다르다 — 오래된 캐시 재사용 거부")
    elif os.path.exists(rp) or os.path.exists(os.path.join(out, "s8")):
        raise Refuse("sweep_meta.json 없이 부분 캐시 (rigid.jsonl · s8) 가 존재한다 — 실행 지문 미확인 캐시 재사용 거부")
    _dump(mp, {"candidates_sha256": csha, "plane": plane, "card": CARD, "amendment": B.AMEND2,
               **({"exec_fingerprint": fp, "fingerprint_detail": fp_payload} if fp else {})})
    prog = Progress(out, "sweep", plane=plane, done=0, total=len(cands), n_unconv=0, n_skip_overlap=0, n_eq4=0, n_eq4_fail=0, n_mixing=0,
                    sigma_bar=SIGMA_BAR_LABEL)
    flags, cnt = [], {"이어": 0, "새로": 0}
    rec = {"schema": SWEEP_SCHEMA, "card": CARD, "amendment": B.AMEND2, "decision": B.AMEND2_DECISION, "tool": "tools/wad/gb_theta_uma.py sweep",
           "driver_sha256": _sha(os.path.abspath(__file__)),
           "plane": plane, "csl": C.get("csl"), "candidates": {"path": _relpath(cand_path), "sha256": csha, "n": len(cands), "schema": C.get("schema")},
           "bulk": bulk,
           "settings": {"fmax_eV_A": FMAX, "steps": STEPS, "optimizer": OPT, "cell": "고정 · 이온만", "gaps_A": list(GAPS), "top_k": TOP_K,
                        "c_scan_A": list(C_SCAN), "n_refine": N_REFINE, "sigma_near_J_m2": SIGMA_NEAR, "open_delta_A": OPEN_DELTA,
                        "thick_add_A": THICK_ADD_A, "thick_tol_J_m2": THICK_TOL, "area_A2": A, "sigma_bar": B.SIGMA_BAR,
                        "sigma_bar_label": SIGMA_BAR_LABEL, "sigma_bar_rel_scope": SIGMA_BAR_REL_SCOPE, "sigma_bar_rel_note": SIGMA_BAR_REL_NOTE,
                        "cross_plane_comparable": False, "eq4": B.EQ4_RULE, "open_rule": OPEN_RULE, "v3b_rule": V3B_SELECT,
                        "v3b_term_tie_J_m2": V3B_TERM_TIE, "report_variants": list(B.REPORT_VARIANTS),
                        "gb_names": {B.GB_MID: "셀 가운데 (z = c/2)", B.GB_EDGE: "셀 경계 (z 0 ≡ c)"}, "corrections": "없음"},
           "⛔": SEAL_NOTE}
    if not cands:
        prog.set(verdict="후보 0", sealed_sha256="")
        for k, _ in STAGES:
            prog.stage(k, "멈춤" if k == "s6" else "대기")
        rec.update({"verdict": "후보 0 — 만들기 규칙 (① ② ③ ⑤ · ④ 는 기록만 · 개정 2) 을 넘은 후보가 없다 (gb_csl_bicrystal build 의 counts)", "counts": C.get("counts")})
        h = _seal(sealed, rec)
        print(f"후보 0 — 훑을 것 없음 · 봉인 → {sealed} · sha256 {h}", flush=True)
        return 6, h
    rec["open_delta_dft_side_A"] = open_delta_val
    rec["calc"] = info
    rec["exec_fingerprint"] = fp
    if not quiet:
        print(f"[{_ts()}] 훑기 {plane} 시작 · 후보 {len(cands)} · 묶음 {len({c['group'] for c in cands})} · 강체 단일점 ≤ {n_sp}", flush=True)

    # ⑥ 강체 단일점 (이어 돌리기: rigid.jsonl — 행별 실행/계산기 지문 · 허용 격자/후보 · 고유 키 필수 · 잘림/손상 시 즉시 거부)
    prog.stage("s6", "진행")
    cfp = _calc_fingerprint(calc)
    byid_s6 = {c["cid"]: c for c in cands}
    allowed_cids = set(byid_s6)
    allowed_gaps = {round(float(d_), 6): float(d_) for d_ in GAPS}
    done = {}
    if os.path.exists(rp):
        raw_rp = open(rp, "rb").read()
        if raw_rp and not raw_rp.endswith(b"\n"):
            raise Refuse("rigid.jsonl 끝이 잘렸다 (개행 없음) — 손상된 부분 캐시 재사용 거부")
        for lno, ln in enumerate(raw_rp.decode("utf-8").splitlines(), start=1):
            if not ln.strip():
                continue
            try:
                r = json.loads(ln)
            except ValueError as e:
                raise Refuse(f"rigid.jsonl {lno} 번째 줄이 잘렸거나 손상된 JSON — 손상된 부분 캐시 재사용 거부") from e
            if not isinstance(r, dict):
                raise Refuse(f"rigid.jsonl {lno} 번째 줄 형식이 손상됨 — 손상된 부분 캐시 재사용 거부")
            cid_ = r.get("cid")
            da_ = r.get("delta_A")
            if not isinstance(cid_, str) or cid_ not in allowed_cids:
                raise Refuse(f"rigid.jsonl {lno} 번째 줄에 허용되지 않은 후보 cid ({cid_!r}) — 재사용 거부")
            if isinstance(da_, bool) or not isinstance(da_, (int, float)) or not math.isfinite(float(da_)):
                raise Refuse(f"rigid.jsonl {lno} 번째 줄 delta_A 숫자 형식이 손상됨 — 재사용 거부")
            d_round = round(float(da_), 6)
            if d_round not in allowed_gaps:
                raise Refuse(f"rigid.jsonl {lno} 번째 줄에 허용되지 않은 간격 격자 delta_A ({da_!r}) — 재사용 거부")
            d_key = allowed_gaps.get(d_round, d_round)
            if r.get("exec_fingerprint") != fp:
                raise Refuse(f"rigid.jsonl {lno} 번째 줄의 실행 지문이 누락되었거나 현재 실행과 다르다 — 재사용 거부")
            if r.get("calc_fingerprint") != cfp:
                raise Refuse(f"rigid.jsonl {lno} 번째 줄의 계산기 지문이 누락되었거나 현재 계산기와 다르다 — 재사용 거부")
            at_chk, lab_chk = build(C, byid_s6[cid_], d_key)
            want_init_sha = struct_hash(at_chk)
            if r.get("init_structure_sha256") != want_init_sha:
                raise Refuse(f"rigid.jsonl {lno} 번째 줄 시작 구조 해시가 (cid, delta_A) 기하와 불일치 — 행 교환/변조 캐시 재사용 거부")
            has_skip = "skip" in r
            if has_skip:
                if not isinstance(r.get("skip"), str) or not r["skip"].strip() or "E_eV" in r:
                    raise Refuse(f"rigid.jsonl {lno} 번째 줄 skip 형식이 손상됨 — 재사용 거부")
                ov_rec = r.get("overlap_min_A")
                if not _is_finite_num(ov_rec):
                    raise Refuse(f"rigid.jsonl {lno} 번째 줄 skip overlap_min_A 가 누락/손상됨 — 재사용 거부")
                ov_actual = B.overlap_min(at_chk, lab_chk)
                if ov_actual >= B.OVERLAP_MIN:
                    raise Refuse(f"rigid.jsonl {lno} 번째 줄: 실제 기하가 겹치지 않는데 ({ov_actual:.3f} Å ≥ {B.OVERLAP_MIN}) skip 으로 기록됨 — 위조 제외 캐시 재사용 거부")
                want_row_sha = _rigid_row_sha(fp, cfp, want_init_sha, cid_, d_key, skip=r["skip"], overlap_min_A=ov_rec)
            else:
                ev_ = r.get("E_eV")
                if isinstance(ev_, bool) or not isinstance(ev_, (int, float)) or not math.isfinite(float(ev_)):
                    raise Refuse(f"rigid.jsonl {lno} 번째 줄 에너지 값이 손상됨 — 재사용 거부")
                want_row_sha = _rigid_row_sha(fp, cfp, want_init_sha, cid_, d_key, e_ev=ev_)
            if r.get("row_sha256") != want_row_sha:
                raise Refuse(f"rigid.jsonl {lno} 번째 줄 행 무결성 해시 (row_sha256) 누락/불일치 — 손상/변조 캐시 재사용 거부")
            k_pair = (cid_, d_key)
            if k_pair in done:
                raise Refuse(f"rigid.jsonl {lno} 번째 줄에 중복 (cid, delta_A) 키 {k_pair} — 재사용 거부")
            done[k_pair] = r
    with open(rp, "a", encoding="utf-8") as fh:
        for k, c in enumerate(cands):
            todo = []
            for d in GAPS:
                if (c["cid"], float(d)) in done:
                    continue
                at, lab = build(C, c, d)
                init_sha = struct_hash(at)
                ov = B.overlap_min(at, lab)
                if ov < B.OVERLAP_MIN:
                    ov_r = round(ov, 3)
                    skip_msg = "겹침 (다른 알갱이 쌍 < 1.5 Å)"
                    r = {"cid": c["cid"], "delta_A": float(d), "skip": skip_msg, "overlap_min_A": ov_r,
                         "init_structure_sha256": init_sha, "exec_fingerprint": fp, "calc_fingerprint": cfp,
                         "row_sha256": _rigid_row_sha(fp, cfp, init_sha, c["cid"], d, skip=skip_msg, overlap_min_A=ov_r)}
                    done[(c["cid"], float(d))] = r
                    fh.write(json.dumps(r, ensure_ascii=False, allow_nan=False) + "\n")
                else:
                    todo.append((float(d), at, init_sha))
            if todo:
                prog.set(current=c["cid"], current_dir="s6")
                rows = U.single_points([a for _, a, _ in todo], calc, os.path.join(out, "s6"), job_id=c["cid"], quiet=True)
                for (d, _, init_sha), r in zip(todo, rows):
                    if not math.isfinite(r["E_eV"]):
                        prog.stage("s6", "멈춤")
                        raise SlabError(f"⑥ {c['cid']} δ {d}: 유한하지 않은 에너지")
                    ev = float(r["E_eV"])
                    rr = {"cid": c["cid"], "delta_A": float(d), "E_eV": ev,
                          "init_structure_sha256": init_sha, "exec_fingerprint": fp, "calc_fingerprint": cfp,
                          "row_sha256": _rigid_row_sha(fp, cfp, init_sha, c["cid"], d, e_ev=ev)}
                    done[(c["cid"], float(d))] = rr
                    fh.write(json.dumps(rr, allow_nan=False) + "\n")
                fh.flush()
            nskip = sum(1 for r in done.values() if "skip" in r)
            prog.set(done=k + 1, n_skip_overlap=nskip)
            prog.say(f"⑥ 강체 단일점 · 후보 {k + 1}/{len(cands)} · 건너뜀 (겹침) {nskip}", every=0 if k + 1 == len(cands) else 60, quiet=quiet)
    best = {c["cid"]: best_gap([r for (cid, _), r in done.items() if cid == c["cid"]]) for c in cands}
    nodelta = [cid for cid, b in best.items() if b is None]
    if nodelta:
        flags.append(f"⑥ 모든 δ 가 겹쳐 뺀 후보 {len(nodelta)}")
    prog.stage("s6", "끝")

    # ⑦ 묶음마다 최저 10 · 그 δ 에서 ④ 를 다시 재어 기록만 (개정 2 ② — 걸려도 빼지 않는다)
    prog.stage("s7", "진행")
    ranked = rank_groups(cands, best)
    byid = {c["cid"]: c for c in cands}
    top, eq4 = {}, []

    def eq_rec(cid):
        at, _ = build(C, byid[cid], best[cid]["delta_A"])
        return EQ4_IMPL(at) if EQ4_IMPL else B.eq4_record(B.equal_gb(at, full=True))
    for g, ids in ranked.items():
        top[g], rr = pick_top(ids, eq_rec)
        eq4 += rr
    n_eq4_fail = sum(1 for r in eq4 if not r["ok"])
    prog.set(n_eq4=len(eq4), n_eq4_fail=n_eq4_fail)
    prog.stage("s7", "끝")
    prog.say(f"⑦ 묶음 {len(top)} · 고른 후보 {sum(len(v) for v in top.values())} · ④ 기록 {len(eq4)} (0.05 Å 넘음 {n_eq4_fail} · 게이트 아님)",
             every=0, quiet=quiet)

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
        raw, fin = relax_job(at, calc, d, sid, {"stage": "⑧", "cid": cid, "delta_A": best[cid]["delta_A"]}, quiet=quiet, count=cnt, exec_fp=fp)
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
            raw, _ = relax_job(a2, calc, d, f"{sid}_c{dc:+.2f}", {"stage": "⑧c", "sid": sid, "dc_A": dc}, quiet=quiet, count=cnt, exec_fp=fp)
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
        raw, fin = relax_job(a3, calc, d, rid, {"stage": "⑧c 끝", "sid": sid, "dc_A": f["dc_A"]}, quiet=quiet, count=cnt, exec_fp=fp)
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

    # ⑨ 고르기 — σ̄ 순위 (개정 2 ② · '두 입계 다름 (평균)') · 섞이는 상태도 순위에 든다 (표지 · 개정 2 ④)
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
    sep = {}
    for sid in ch["ranked"]:
        st = states[sid]
        at, lab = atoms_of[sid]
        sep[sid] = openable_of(st, at, lab, C["sets"][st["set"]])
        st["separable"] = sep[sid]
    mixing = [sid for sid in ch["ranked"] if sep[sid]["mixing"]]
    if mixing:
        flags.append(f"⑨ 섞이는 상태 {len(mixing)} (입계 하나 이상) — σ̄ 순위 · V3b 에는 표지 달고 쓴다 · 그 입계는 여는 계산 (⑩ · V3) 에 못 쓴다 (개정 2 ④)")
    prog.set(n_mixing=len(mixing))
    prog.stage("s9", "끝")
    prog.say(f"⑨ 고름 (σ̄ · {SIGMA_BAR_LABEL}) · 순위 {len(ch['ranked'])} · 섞임 표지 {len(mixing)} · 미수렴 뺌 {len(ch['dropped_unconverged'])}",
             every=0, quiet=quiet)

    # ⑩ 입계마다 열기 (개정 2 ③ · 3_4 · 개정 3 Q7) — W① = 입계 ① 을 열 수 있고 V3 입력 점검을 넘은 상태 중 σ̄ 최저 · W② = 입계 ② … ·
    #    없으면 '못 엶' · 근접 (입계마다 · 대표에서 σ̄ 0.01 안) 도 연다 · W 는 입계마다 따로 (평균 · 작은 값으로 안 줄인다)
    prog.stage("s10", "진행")
    enforce_v3 = (V3_CHECK_IMPL is not None) or (calc_kind == "uma") or (set((C.get("oriented_bulk") or {}).get("symbols") or ()) >= {"Li", "P", "S", "Cl"})
    v3_pre = {}
    if enforce_v3:
        for sid in ch["ranked"]:
            at_, lab_ = atoms_of[sid]
            v3_pre[sid] = {}
            for k in B.GBS:
                if sep[sid]["openable"][k]:
                    a_b_, _ = B.to_boundary(at_, lab_, k)
                    v3_pre[sid][k] = _v3_check(a_b_)
    v3_ok_map = {s: {k: (v3_pre[s][k] or {}).get("ok") for k in v3_pre[s]} for s in v3_pre} if enforce_v3 else None
    po = pick_open(ch["ranked"], {s: sep[s]["openable"] for s in ch["ranked"]}, ch["sigma_bar_rel_J_m2"], v3_ok=v3_ok_map)
    for k in B.GBS:
        sk = po[k].get("skipped_v3_check") or []
        un = po[k].get("unchecked_v3_check") or []
        if sk:
            flags.append(f"⑩ W{GB_NUM[k]} V3 입력 점검 걸림으로 건너뜀 ({len(sk)} 개: {', '.join(sk[:4])}) — 통과하는 다음 σ̄ 최저 상태로 넘김 (개정 3 Q7)")
        if un:
            flags.append(f"⑩ W{GB_NUM[k]} V3 입력 점검 미실시/미상 ({len(un)} 개: {', '.join(un[:4])}) — strict ok is True 규칙으로 제외")
    jobs = [(k, s) for k in B.GBS for s in po[k]["near"]]
    prog.set(done=0, total=len(jobs))
    opened = {k: {} for k in B.GBS}

    def open_one(sid, at, lab, tag, gb):
        a_b, info_b = B.to_boundary(at, lab, gb)
        r = {"sid": sid, "gb": gb, "pair": B.GB_PAIR[gb], "gap_A": info_b["gap_A"], "boundary_centre_A": info_b["centre_A"],
             "c_bound_A": float(a_b.cell.array[2, 2]), "n_atoms": int(len(a_b)),
             "W_sep_uma_J_m2": None, "W_sep_uma_d3_J_m2": None, "ATM_J_m2": None,
             "translation_invariance_ok": None, "open_converged": None, "flags": []}
        if not separable(info_b["gap_A"]):
            r["flags"].append(f"입계 {gb} 가 z 면 하나로 안 갈린다 — 열기 · V3 입력으로 못 씀")
            return r, a_b, None
        r["v3_check"] = (v3_pre.get(sid) or {}).get(gb) or _v3_check(a_b)
        if enforce_v3 and (r["v3_check"] or {}).get("ok") is not True:
            r["flags"].append("V3 입력 점검 (gb_rigid_separation 구조 점검) 미통과 (ok is not True) — 까닭은 봉인 v3_check")
        elif (r["v3_check"] or {}).get("ok") is False:
            r["flags"].append("V3 입력 점검 (gb_rigid_separation 구조 점검) 못 넘음 — 까닭은 봉인 v3_check")
        d = os.path.join(out, "s10", tag)
        e_b = _sp(a_b, calc, os.path.join(d, "bound_sp"), f"{tag}_bound")
        s = states.get(sid)
        eb_ok = _is_finite_num(e_b)
        se_ok = s is not None and _is_finite_num(s.get("E_eV"))
        ti_diff = abs(float(e_b) - float(s["E_eV"])) if (eb_ok and se_ok) else None
        ti_ok = (ti_diff is not None and math.isfinite(ti_diff) and ti_diff <= TI_TOL_EV)
        r["E_bound_eV"] = float(e_b) if eb_ok else None
        r["translation_invariance_ok"] = ti_ok
        r["translation_invariance_dE_eV"] = ti_diff if (ti_diff is not None and math.isfinite(ti_diff)) else None
        if not ti_ok:
            r["flags"].append("셀 경계로 옮긴 입계 상태 단일점이 이완 끝과 다르거나 비유한하다 (평행 이동 불변 점검 실패 — W 보류 · V3 인계 차단)")
            return r, a_b, None
        a_o = open_cell(a_b)
        raw, fin = relax_job(a_o, calc, os.path.join(d, "open"), f"{tag}_open", {"stage": "⑩", "sid": sid, "gb": gb}, quiet=quiet, count=cnt, exec_fp=fp)
        open_finite = _raw_is_finite(raw)
        open_conv = bool(raw.get("converged_fmax")) and open_finite
        r.update({"E_open_eV": float(raw["E_final_eV"]) if _is_finite_num(raw.get("E_final_eV")) else None,
                  "open_converged": open_conv, "open_steps": raw["steps_taken"],
                  "open_dir": os.path.relpath(os.path.join(d, "open"), out)})
        if open_conv:
            wv = w_sep(float(raw["E_final_eV"]), float(e_b), A)
            if _is_finite_num(wv):
                r["W_sep_uma_J_m2"] = float(wv)
            else:
                r["open_converged"] = False
                r["W_sep_uma_J_m2"] = None
                r["flags"].append("열린 상태 W_sep 가 유한하지 않다 — W 칸 비움 · V3 인계 차단")
        else:
            r["flags"].append("열린 상태 이완 미수렴 또는 비유한 에너지/힘 — W 칸 비움 · V3 인계 차단")
        e3, note = _d3({"b": (a_b.get_chemical_symbols(), a_b.positions.tolist(), a_b.cell.array.tolist()),
                        "o": (fin.get_chemical_symbols(), fin.positions.tolist(), fin.cell.array.tolist())})
        r["d3_note"] = f"{note} — 이 도구: UMA 기하 (입계 = 셀 경계로 옮긴 입계 상태 · 열린 = 열린 상태 UMA 이완 끝)"
        if e3 and _is_finite_num(r["W_sep_uma_J_m2"]):
            d3v = (e3["o"] - e3["b"]) * G.RY_EV / A * JM2
            if _is_finite_num(d3v) and _is_finite_num(r["W_sep_uma_J_m2"] + d3v):
                r["D3_J_m2"] = float(d3v)
                r["W_sep_uma_d3_J_m2"] = float(r["W_sep_uma_J_m2"] + d3v)
        ab, ao = _atm(a_b), _atm(fin)
        if _is_finite_num(ab) and _is_finite_num(ao):
            atmv = (float(ao) - float(ab)) / A * JM2
            if _is_finite_num(atmv):
                r["ATM_J_m2"] = float(atmv)
        return r, a_b, fin

    open_atoms = {}
    for n_, (k, sid) in enumerate(jobs):
        at, lab = atoms_of[sid]
        tag = f"{sid}_W{GB_NUM[k]}"
        prog.set(current=f"{sid} W{GB_NUM[k]}", current_dir=os.path.join("s10", tag, "open"))
        r, a_b, fin = open_one(sid, at, lab, tag, k)
        opened[k][sid] = r
        open_atoms[(k, sid)] = (a_b, fin, lab)
        for f in r["flags"]:
            flags.append(f"⑩ W{GB_NUM[k]} {sid}: {f}")
        prog.set(done=n_ + 1)
        prog.say(f"⑩ 열기 {n_ + 1}/{len(jobs)}", every=0, quiet=quiet)
    W = {}
    for k in B.GBS:
        rep = po[k]["sid"]
        if rep is None:
            sk = po[k].get("skipped_v3_check") or []
            un = po[k].get("unchecked_v3_check") or []
            vst = po[k].get("v3_state")
            if vst == "unchecked":
                why_no = f"입계 {k} 를 열 수 있는 상태 ({len(un)} 개) 의 V3 입력 점검이 미실시/미상 (ok is not True) — 그 입계 V3 판정 못 함"
            elif sk and un:
                why_no = f"입계 {k} 를 열 수 있는 상태가 모두 V3 입력 점검 탈락 ({len(sk)}) 또는 미실시 ({len(un)}) — 그 입계 V3 판정 못 함"
            elif sk:
                why_no = f"입계 {k} 를 열 수 있는 상태 ({len(sk)} 개) 가 모두 V3 입력 점검에 걸림 — 그 입계 V3 판정 못 함 (개정 3 Q7)"
            else:
                why_no = f"입계 {k} 를 열 수 있는 상태가 없다 (끝면 · 이완 상태가 그 입계에서 섞임) — 그 입계 V3 판정 못 함 (개정 2 3_4)"
            W[k] = {"sid": None, "status": OPEN_NO, "pair": B.GB_PAIR[k], "why": why_no,
                    **({"v3_state": vst} if vst else {}),
                    **({"skipped_v3_check": sk} if sk else {}),
                    **({"unchecked_v3_check": un} if un else {})}
            flags.append(f"⑩ W{GB_NUM[k]} 못 엶 — {W[k]['why']}")
            continue
        nw = near_summary(po[k]["near"], {s: opened[k][s]["W_sep_uma_J_m2"] for s in po[k]["near"]},
                          {s: states[s]["variant"] for s in po[k]["near"]}, states[rep]["variant"])
        nw_tagged = {**nw, "source_cell": "thin", "is_thin_cell_reference_range": True}
        W[k] = {"sid": rep, "status": OPEN_YES, "pair": B.GB_PAIR[k], "variant": states[rep]["variant"], "term": states[rep]["term"],
                "cid": states[rep]["cid"], "sigma_bar_rel_J_m2": ch["sigma_bar_rel_J_m2"][rep], "sigma_bar_label": SIGMA_BAR_LABEL,
                "sigma_bar_rel_scope": SIGMA_BAR_REL_SCOPE, "cross_plane_comparable": False,
                "W_sep_uma_J_m2": opened[k][rep]["W_sep_uma_J_m2"], "W_sep_uma_d3_J_m2": opened[k][rep]["W_sep_uma_d3_J_m2"],
                "near": po[k]["near"], "near_W": nw_tagged,
                "thin_cell_reference_range": {**nw, "cell_kind": "thin",
                                              "note": "얇은 셀 근접 상태 (σ̄ 차 ≤ 0.01 J/m²) 의 참고 범위 — 두꺼운 셀 승격 시에도 근접 범위는 얇은 셀 기준"}}
    prog.stage("s10", "끝")

    # ⑫ 두께 탐침 — 대표 상태마다 (W① · W② 가 같은 상태면 하나 · 그 상태가 맡은 입계마다 ΔW · 주 셀도 입계마다 · 해석)
    prog.stage("s12", "진행")
    reps = {}
    for k in B.GBS:
        if po[k]["sid"] is not None:
            reps.setdefault(po[k]["sid"], []).append(k)
    thick, th_atoms = {}, {}
    for sid, gbs in reps.items():
        s = states[sid]
        t_ = {"sid": sid, "gbs": gbs, "k_layers": thick_layers(float(C["d_A"])), "per_gb": {}}
        if not sets_ok[s["set"]]:
            t_["per_gb"] = {k: {"pass": None, "main": None, "ready": False, "why": "후보 파일 알갱이가 다시 만든 알갱이와 다르다 — 두께 탐침 못 함 · V3 인계 차단"}
                            for k in gbs}
            flags.append(f"⑫ {sid}: 두께 탐침 못 함 (알갱이 다시 만들기 불일치)")
        else:
            pc, ob = _pc_ob(C)
            n2 = int(C["n_layers"]) + t_["k_layers"]
            rset = C["sets"][s["set"]]
            g2 = B.make_grain(ob, pc, n2, rset["z0_A"])
            de = s["delta_A"] + s["dc_A"] / 2.0
            at2, lab2 = build(C, byid[s["cid"]], de, grain=g2, nd=n2 * float(C["d_A"]))
            ov2 = B.overlap_min(at2, lab2)
            t_.update({"n_layers": n2, "n_atoms": len(at2), "delta_eff_A": de, "overlap_min_A": round(ov2, 3) if math.isfinite(ov2) else None})
            d = os.path.join(out, "s12", sid)
            prog.set(current=f"{sid} 두께", current_dir=os.path.join("s12", sid, "bound"))
            raw, fin = relax_job(at2, calc, os.path.join(d, "bound"), f"{sid}_thick", {"stage": "⑫", "sid": sid, "n_layers": n2},
                                 quiet=quiet, count=cnt, exec_fp=fp)
            t_.update({"E_eV": raw["E_final_eV"], "converged": bool(raw["converged_fmax"]), "steps": raw["steps_taken"]})
            if not raw["converged_fmax"]:
                t_["per_gb"] = {k: {"pass": None, "main": None, "ready": False, "why": "두꺼운 셀 입계 상태 미수렴 — 두께 판정 못 함 · V3 인계 차단"} for k in gbs}
                flags.append(f"⑫ {sid}: 두꺼운 셀 이완 미수렴")
            else:
                tid = f"{sid}_thick"
                states[tid] = {**{x: s[x] for x in ("cid", "group", "variant", "term", "set")}, "sid": tid, "delta_A": de,
                               "dc_A": 0.0, "c_A": float(at2.cell.array[2, 2]), "E_eV": raw["E_final_eV"], "converged": True,
                               "steps": raw["steps_taken"], "dir": os.path.relpath(os.path.join(d, "bound"), out),
                               "kind": "두께 탐침 (⑫ · 고르기 밖)", "relaxed_sha256": raw["relaxed_sha256"], "n_layers": n2}
                ssep_th, gaps_th = separable_gb(fin, lab2)
                for k in gbs:
                    tag = f"{tid}_W{GB_NUM[k]}"
                    prog.set(current_dir=os.path.join("s10", tag, "open"))
                    r2, a_c2, fin2 = open_one(tid, fin, lab2, tag, k)
                    th_atoms[(k, sid)] = (a_c2, fin2, lab2, {"gap_A": gaps_th, "state_separable": ssep_th})
                    dec = thick_decision(opened[k][sid]["W_sep_uma_J_m2"], r2["W_sep_uma_J_m2"])
                    if dec["main"] == "thick":
                        if enforce_v3 and (r2.get("v3_check") or {}).get("ok") is not True:
                            dec["main"] = None
                            dec["ready"] = False
                            dec["promotion_blocked"] = True
                            dec["why"] = "두꺼운 셀 V3 입력 점검 실패 (ok is not True) — 승격 및 V3 인계 차단"
                            flags.append(f"⑫ W{GB_NUM[k]} {tid}: 두꺼운 셀 V3 입력 점검 실패 — 승격 및 V3 인계 차단")
                        elif r2.get("translation_invariance_ok") is not True or r2.get("open_converged") is not True or not _is_finite_num(r2.get("W_sep_uma_J_m2")):
                            dec["main"] = None
                            dec["ready"] = False
                            dec["promotion_blocked"] = True
                            dec["why"] = "두꺼운 셀 평행 이동 불변성 또는 열린 이완/유한성 미통과 — 승격 및 V3 인계 차단"
                            flags.append(f"⑫ W{GB_NUM[k]} {tid}: {dec['why']}")
                    t_["per_gb"][k] = {**dec, "open": r2}
                    for f in r2["flags"]:
                        flags.append(f"⑫ W{GB_NUM[k]} {tid}: {f}")
                    if dec["pass"] is None:
                        flags.append(f"⑫ W{GB_NUM[k]} {sid}: W 가 없어 두께 판정 못 함")
        thick[sid] = t_
    main = {k: (thick[po[k]["sid"]]["per_gb"][k]["main"] if po[k]["sid"] is not None else None) for k in B.GBS}
    for k in B.GBS:
        if W[k]["status"] == OPEN_YES:
            pk = thick[W[k]["sid"]]["per_gb"][k]
            W[k].update({"thick_pass": pk.get("pass"), "main_cell": main[k]})
            if pk.get("promotion_blocked"):
                W[k].update({"W_thin_J_m2": W[k]["W_sep_uma_J_m2"], "W_sep_uma_J_m2": None, "W_sep_uma_d3_J_m2": None,
                             "thick_promotion_blocked": True, "why": pk.get("why")})
            elif main[k] is None:
                W[k].update({"W_thin_J_m2": W[k]["W_sep_uma_J_m2"], "W_sep_uma_J_m2": None, "W_sep_uma_d3_J_m2": None,
                             "why": pk.get("why")})
            if main[k] == "thick":
                W[k].update({"W_thin_J_m2": W[k]["W_sep_uma_J_m2"], "W_sep_uma_J_m2": pk["open"]["W_sep_uma_J_m2"],
                             "W_sep_uma_d3_J_m2": pk["open"]["W_sep_uma_d3_J_m2"],
                             "near_W_note": "근접 범위 (thin_cell_reference_range) 는 얇은 셀 상태 집합 기준 — 주 셀 (thick) 과 셀 두께가 다름"})
    th_word = {True: "통과", False: "걸림", None: "판정 못 함"}
    prog.stage("s12", "끝")
    prog.say("⑫ 두께 탐침 " + " · ".join(f"W{GB_NUM[k]} " + (f"{th_word[W[k]['thick_pass']]} → 주 셀 {main[k] or '보류'}" if W[k]["status"] == OPEN_YES else OPEN_NO)
                                     for k in B.GBS), every=0, quiet=quiet)

    # 봉인 — 구조 먼저 (sha256 을 봉인 JSON 에)
    prog.stage("seal", "진행")
    sd = os.path.join(out, "states")
    os.makedirs(sd, exist_ok=True)
    files = {}
    pmeta = {"plane": plane, "csl": C.get("csl"), "candidates_sha256": csha, "card": CARD, "tool": "tools/wad/gb_theta_uma.py sweep",
             "calc": {k: info.get(k) for k in ("calc", "model", "task", "inference_settings")}}

    def meta_of(sid, extra, state_sid=None, cell_atoms=None):
        st = states.get(state_sid or sid, {})
        base_m = {**pmeta, **{k_: st.get(k_) for k_ in ("cid", "variant", "term", "delta_A", "dc_A", "c_A")}, "sid": sid,
                  "t_A": byid[st["cid"]]["t"] if st.get("cid") in byid else None}
        if cell_atoms is not None:
            base_m["c_A"] = float(cell_atoms.cell.array[2, 2])
            base_m["n_atoms"] = int(len(cell_atoms))
            base_m["area_A2"] = float(np.linalg.norm(np.cross(cell_atoms.cell.array[0], cell_atoms.cell.array[1])))
        if state_sid is not None:
            base_m["cell_sid"] = state_sid
        return {**base_m, **extra}

    def _exported_v3_check(json_path):
        """실제 수출한 JSON 구조 파일을 다시 읽어 ps_bonds_check · dip_region (v3_check) 을 재검증."""
        from ase import Atoms as _Atoms
        m_, sites_ = G.load_structure(json_path)
        at_exp = _Atoms([e_ for e_, _ in sites_], scaled_positions=[f_ for _, f_ in sites_], cell=m_, pbc=True)
        return _v3_check(at_exp)

    def _clear_main_handoff(nk_):
        for suf_ in ("bound", "open"):
            for ext_ in (".json", ".xyz", ".vasp"):
                stale_f = os.path.join(sd, f"{plane}_W{nk_}_main_{suf_}{ext_}")
                if os.path.exists(stale_f):
                    os.remove(stale_f)

    v3_inputs = {}
    for k in B.GBS:          # 입계마다 V3 입력 (개정 2 ③) — 그 입계를 셀 경계에 놓은 대표 상태 (W① = c/2 옮긴 사본 · W② = 셀 그대로)
        nk, rep = GB_NUM[k], po[k]["sid"]
        if rep is None:
            _clear_main_handoff(nk)
            v3_inputs[k] = {"status": OPEN_NO, "ready": False, "file": None, "why": W[k]["why"],
                            **({"v3_state": po[k].get("v3_state")} if po[k].get("v3_state") else {})}
            continue
        open_note = f"셀 경계 (z 0 ≡ c) = 입계 {k} — gb_rigid_separation prepare --relax 가 연다 (write_state 의 open_plane 은 공통 글)"
        ex_thin = {"gb": k, "gb_pair": B.GB_PAIR[k], "open_gb_note": open_note, "cell_kind": "thin",
                   "n_layers": int(C["n_layers"]), "gap_A": opened[k][rep]["gap_A"],
                   "boundary_centre_A": opened[k][rep]["boundary_centre_A"], "separable": sep[rep]}
        a_b, fin, lab = open_atoms[(k, rep)]
        files.update(write_state(a_b, lab, os.path.join(sd, f"{plane}_W{nk}_thin_bound"),
                                 meta_of(rep, {"state": f"입계 · UMA 이완 끝 · 얇은 셀 · 입계 {k} 를 셀 경계에", **ex_thin}, cell_atoms=a_b)))
        if fin is not None:
            files.update(write_state(fin, lab, os.path.join(sd, f"{plane}_W{nk}_thin_open"),
                                     meta_of(rep, {"state": f"열린 (입계 {k}) · UMA 이완 끝 · 얇은 셀", **ex_thin}, cell_atoms=fin)))
        pk = thick[rep]["per_gb"][k]
        if (k, rep) in th_atoms:
            a2b, f2, l2, th_sep = th_atoms[(k, rep)]
            tid = f"{rep}_thick"
            r2_open = pk.get("open") or {}
            ex_thick = {"gb": k, "gb_pair": B.GB_PAIR[k], "open_gb_note": open_note, "cell_kind": "thick",
                        "n_layers": thick[rep].get("n_layers"), "gap_A": r2_open.get("gap_A"),
                        "boundary_centre_A": r2_open.get("boundary_centre_A"), "separable": th_sep}
            files.update(write_state(a2b, l2, os.path.join(sd, f"{plane}_W{nk}_thick_bound"),
                                     meta_of(rep, {"state": f"입계 · UMA 이완 끝 · 두꺼운 셀 (⑫) · 입계 {k} 를 셀 경계에", **ex_thick},
                                             state_sid=tid, cell_atoms=a2b)))
            if f2 is not None:
                files.update(write_state(f2, l2, os.path.join(sd, f"{plane}_W{nk}_thick_open"),
                                         meta_of(rep, {"state": f"열린 (입계 {k}) · UMA 이완 끝 · 두꺼운 셀 (⑫)", **ex_thick},
                                                 state_sid=tid, cell_atoms=f2)))
        mt = main[k]
        block_reasons = []
        m_open_rec = None
        if mt not in ("thin", "thick"):
            block_reasons.append(pk.get("why") or "두께 미판정 또는 두꺼운 셀 승격 차단 — 주 셀 미결정")
        else:
            m_open_rec = opened[k][rep] if mt == "thin" else (pk.get("open") or {})
            if not separable(m_open_rec.get("gap_A", -1.0)):
                block_reasons.append("주 셀 입계 z 틈 미분리")
            if m_open_rec.get("translation_invariance_ok") is not True:
                block_reasons.append("평행 이동 불변 점검 미통과")
            if m_open_rec.get("open_converged") is not True or not _is_finite_num(m_open_rec.get("W_sep_uma_J_m2")):
                block_reasons.append("열린 상태 이완 미수렴 또는 비유한 W (W 없음)")
            if enforce_v3 and (m_open_rec.get("v3_check") or {}).get("ok") is not True:
                block_reasons.append("주 셀 V3 입력 점검 미통과 (ok is not True)")
        exp_v3 = None
        if not block_reasons:
            src_bound = os.path.join(sd, f"{plane}_W{nk}_{mt}_bound.json")
            exp_v3 = _exported_v3_check(src_bound)
            if enforce_v3 and (exp_v3 or {}).get("ok") is not True:
                block_reasons.append(f"수출 주 셀 V3 점검 (ps_bonds_check · dip_region) 미통과: {(exp_v3 or {}).get('why')}")
        if block_reasons:
            _clear_main_handoff(nk)
            main[k] = None
            W[k]["main_cell"] = None
            W[k]["v3_ready"] = False
            W[k]["v3_block_reasons"] = block_reasons
            v3_inputs[k] = {"status": OPEN_HOLD, "ready": False, "sid": rep, "gb": k, "pair": B.GB_PAIR[k], "main_cell": None,
                            "file": None, "sha256": None, "why": " · ".join(block_reasons),
                            "v3_check": exp_v3 or (m_open_rec or {}).get("v3_check") or (pk.get("open") or {}).get("v3_check")}
            flags.append(f"⑩⑫ W{nk} V3 인계 차단 ({' · '.join(block_reasons)})")
        else:
            _clear_main_handoff(nk)
            handoff_shas = {}
            for suf in ("bound", "open"):
                for ext in (".json", ".xyz", ".vasp"):
                    srcf = os.path.join(sd, f"{plane}_W{nk}_{mt}_{suf}{ext}")
                    if os.path.exists(srcf):
                        dstf = os.path.join(sd, f"{plane}_W{nk}_main_{suf}{ext}")
                        shutil.copyfile(srcf, dstf + ".tmp")
                        os.replace(dstf + ".tmp", dstf)
                        dh_ = _sha(dstf)
                        files[f"{plane}_W{nk}_main_{suf}{ext}"] = dh_
                        handoff_shas[f"{plane}_W{nk}_main_{suf}{ext}"] = dh_
            mb = f"{plane}_W{nk}_main_bound.json"
            W[k]["v3_ready"] = True
            v3_inputs[k] = {"status": OPEN_YES, "ready": True, "sid": rep, "gb": k, "pair": B.GB_PAIR[k], "main_cell": mt, "file": f"states/{mb}",
                            "sha256": files.get(mb), "handoff_files_sha256": handoff_shas, "v3_check": exp_v3,
                            "prepare": f"python3 tools/wad/gb_rigid_separation.py prepare --relax --src states/{mb} --name {plane}_W{nk} … (셀 경계 = 입계 {k})"}
    v3b, vinfo = v3b_set(ch["ranked"], states, A)
    for i, sid in enumerate(v3b, start=1):
        at, lab = atoms_of[sid]
        a_c, _ = recentre(at, lab)
        if sep[sid]["mixing"]:    # 개정 2 ④ — V3b = 입계 상태 SCF (주기 셀 · 열지 않는다) 라 섞이는 상태도 쓴다 · 표지만
            flags.append(f"V3b {sid}: 섞이는 상태 (입계 {' · '.join(sep[sid]['mixing'])}) — V3b (입계 상태 SCF) 에는 쓴다 · 열기 (⑩ · V3) 에는 못 씀")
        files.update(write_state(a_c, lab, os.path.join(sd, f"{plane}_v3b_{i}"),
                                 meta_of(sid, {"state": f"입계 · UMA 이완 끝 · V3b {i} 번째 (끝면마다 σ̄ 최저 · 개정 2 ⑤)", "separable": sep[sid]})))
    if len(v3b) < V3B_N:
        flags.append(f"V3b 셋이 {len(v3b)} — 끝면 (σ̄ 0.001 J/m² 안 같은 끝면은 하나) 이 셋보다 적다 · v3b-prepare 가 거부한다 → 사용자에게")
    files["rigid.jsonl"] = _sha(rp)
    s0 = states[ch["chosen"]]
    rec.update({"calc": info, "flags": flags, "relax_count": cnt,
                "rigid": {"file": "rigid.jsonl", "n_rows": len(done), "n_skip_overlap": sum(1 for r in done.values() if "skip" in r),
                          "best": best, "no_delta": nodelta},
                "top": top, "eq4": eq4, "eq4_rule": B.EQ4_RULE, "states": list(states.values()), "cscan": cscan, "cfit": cfit, "choice": ch,
                "separable": sep, "open_rule": OPEN_RULE, "open_pick": po, "open": opened, "W": W, "thickness": thick, "main_cell": main,
                "v3_inputs": v3_inputs, "v3b": v3b, "v3b_rule": V3B_SELECT, "v3b_terms": vinfo,
                "chosen": {"sid": ch["chosen"], "variant": s0["variant"], "term": s0["term"], "cid": s0["cid"], "separable": sep[ch["chosen"]],
                           "sigma_bar_label": SIGMA_BAR_LABEL, "sigma_bar_rel_scope": SIGMA_BAR_REL_SCOPE, "cross_plane_comparable": False,
                           "note": "고른 상태 = σ̄ 최저 (V3b '고른 상태' · sigma_bar_rel_J_m2 는 각 면 최저 대비 차이 · 면 간 직접 비교 불가) — W 는 입계마다 따로 (개정 2 ③)"},
                "lost_variant_min": ch["lost_variant_min"], "files_sha256": files, "verdict": "봉인 끝"})
    h = _seal(sealed, rec)
    prog.set(sealed_sha256=h, verdict="봉인 끝", sigma_bar=SIGMA_BAR_LABEL, n_flags=len(flags), n_mixing=len(mixing), n_v3b=len(v3b),
             **{f"W{GB_NUM[k]}": W[k]["status"] for k in B.GBS}, **{f"n_near_W{GB_NUM[k]}": len(po[k]["near"]) for k in B.GBS},
             **{f"thick_W{GB_NUM[k]}": (th_word[W[k].get("thick_pass")] if W[k]["status"] == OPEN_YES else "—") for k in B.GBS},
             **{f"main_cell_W{GB_NUM[k]}": (main[k] or "—") for k in B.GBS})
    prog.stage("seal", "끝")
    if not quiet:
        for f in flags:
            print(f"⚠ {f}", flush=True)
        print(f"봉인 → {sealed} · sha256 {h} · 이완 새로 {cnt['새로']} · 이어 {cnt['이어']} · σ̄ = {SIGMA_BAR_LABEL} · "
              f"W① {W[B.GB_MID]['status']} · W② {W[B.GB_EDGE]['status']}", flush=True)
    return 0, h


# ─────────────────────────────── V3b (개정 1 · DFT SCF 입력 · 판정) ───────────────────────────────
def v3b_states(sealed, sha, allow_mock=False, want_bulk_sha=B.COMP1_SHA256):
    """V3b 출발 — 봉인 훑기 (sweep_<면>.json) 의 sha256 (+ .sha256 옆 파일) · 꼴 · '봉인 끝' · 계산기 uma · 면 111 · 벌크 comp1 V0 ·
    개정 2 · v3b = 개정 2 ⑤ 셋 (봉인 기록의 순위 · 상태 · 넓이로 v3b_set 을 다시 센 것과 같아야) · 고른 상태 = 순위 1 · 상태 파일 sha256 = 봉인 기록 ·
    meta sid 를 본다 (allow_mock = 시험 · 계산기 · 면만 푼다).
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
        raise Refuse(f"봉인 꼴 {R.get('schema')} ≠ {SWEEP_SCHEMA} (개정 2 — 개정 1 봉인은 V3b 를 못 만든다)")
    if R.get("amendment") != B.AMEND2:
        raise Refuse(f"봉인 개정 {str(R.get('amendment'))[:24]} ≠ 개정 2 — V3b 셋 규칙이 다르다")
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
    raw_states = list(R.get("states") or [])
    states = {}
    for st in raw_states:
        sid_ = st.get("sid")
        if not isinstance(sid_, str) or not sid_ or sid_ in states:
            raise Refuse(f"봉인 상태 목록에 비정상 또는 중복 sid ({sid_!r})")
        if not isinstance(st.get("converged"), bool):
            raise Refuse(f"봉인 상태 {sid_}: converged 가 불리언 (bool) 이 아니다")
        ev_st = st.get("E_eV")
        if st["converged"] and not _is_finite_num(ev_st):
            raise Refuse(f"봉인 상태 {sid_}: 수렴 상태의 에너지 E_eV 가 유한한 숫자가 아니다 ({ev_st!r})")
        if not st["converged"] and ev_st is not None and not _is_finite_num(ev_st):
            raise Refuse(f"봉인 상태 {sid_}: 미수렴 상태에 비유한 E_eV ({ev_st!r}) 가 기록됨")
        kind_ = st.get("kind")
        if kind_ not in ALLOWED_STATE_KINDS:
            raise Refuse(f"봉인 상태 {sid_}: 미등록 kind ({kind_!r}) — 허용된 상태 종류만 판정 가능")
        states[sid_] = st
    thick_map = R.get("thickness") if isinstance(R.get("thickness"), dict) else {}
    for st in raw_states:
        if st.get("kind") == "두께 탐침 (⑫ · 고르기 밖)":
            sid_ = st["sid"]
            parent_sid = sid_[:-len("_thick")] if sid_.endswith("_thick") else ""
            th_rec = thick_map.get(parent_sid) if parent_sid else None
            parent_st = states.get(parent_sid) if parent_sid else None
            if (not parent_sid or not isinstance(th_rec, dict) or parent_st is None
                    or parent_st.get("kind") not in ("이완", "다듬음") or parent_st.get("converged") is not True
                    or th_rec.get("sid") != parent_sid or th_rec.get("converged") is not True
                    or not _is_finite_num(th_rec.get("E_eV"))
                    or st.get("converged") is not True or not _is_finite_num(st.get("E_eV"))
                    or abs(float(st["E_eV"]) - float(th_rec["E_eV"])) > 1e-9):
                raise Refuse(f"봉인 상태 {sid_}: 유효한 부모 상태 · thickness 딕셔너리 대응 없는 두께 탐침 위장 상태 거부")
    refined_ok = {st.get("refines") for st in raw_states if st.get("kind") == "다듬음" and st.get("converged") is True and st.get("refines")}
    for st in raw_states:
        if st.get("kind") == "다듬기 전 (기록만)" and st["sid"] not in refined_ok:
            raise Refuse(f"봉인 상태 {st['sid']}: 수렴한 다듬음 상태 없이 '다듬기 전 (기록만)' 으로 제외됨 — 순위 누락 거부")
    eligible = [st for st in raw_states if st.get("kind") in ("이완", "다듬음")]
    try:
        area_v = float((R.get("settings") or {})["area_A2"])
        re_ch = choose(eligible, area_v)
        re_ranked = re_ch["ranked"]
        if re_ranked != ranked:
            raise Refuse("봉인 choice.ranked 가 전체 적격 얇은 상태 (이완 · 다듬음) 재계산 결과와 불일치 — 순위 누락 · 변조 거부")
        want, _ = v3b_set(re_ranked, states, area_v)
    except Refuse:
        raise
    except (KeyError, TypeError, ValueError) as e:
        raise Refuse(f"V3b 셋을 봉인 기록에서 다시 못 센다 ({type(e).__name__}) — 순위 · 상태 · 넓이가 다 있어야") from e
    if len(v3b) != V3B_N or v3b != want:
        raise Refuse(f"V3b 셋 {v3b} ≠ 개정 2 ⑤ 셋 {want} (끝면마다 σ̄ 최저 · 0.001 J/m² 안 같은 끝면은 하나 · {V3B_N} 개) — 셋이 다 있어야 만든다 (적으면 사용자에게)")
    if len(set(v3b)) != V3B_N or len({states[s]["group"] for s in v3b}) != V3B_N:
        raise Refuse(f"V3b 셋 {v3b} 에 서로 다른 SID · 끝면 {V3B_N} 개가 아니다")
    if ch.get("chosen") != v3b[0]:
        raise Refuse(f"고른 상태 {ch.get('chosen')} ≠ V3b 순위 1 {v3b[0]}")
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


def _v3b_pseudo_text():
    """정본 GBRV v1.4 / pslibrary 1.0.0 의사퍼텐셜 SHA-256 목록 텍스트를 고정 정본 핀과 대조 후 반환."""
    if dict(G.PSEUDO_SHA256) != V3B_PSEUDO_SHA256:
        raise Refuse("gb_rigid_separation.PSEUDO_SHA256 이 고정 정본 PP 지문 (Li · P · S · Cl) 과 불일치")
    return "".join(f"{v}  {k}\n" for k, v in sorted(V3B_PSEUDO_SHA256.items()))


def _verify_v3b_pseudo_file(d, sums_map):
    """V3b 폴더의 PSEUDO_SHA256 이 SHA256SUMS 에 봉인되어 있고 고정 정본 4 종 PP 지문과 정확히 일치하는지 검증."""
    if "PSEUDO_SHA256" not in sums_map:
        raise Refuse("V3b 봉인 (SHA256SUMS) 에 PSEUDO_SHA256 이 빠져 있다 — 미봉인 PP 목록 거부")
    pp_path = os.path.join(d, "PSEUDO_SHA256")
    if not os.path.isfile(pp_path):
        raise Refuse("V3b 폴더에 PSEUDO_SHA256 파일이 없다")
    pp_sha = _sha(pp_path)
    if pp_sha != sums_map["PSEUDO_SHA256"]:
        raise Refuse("V3b PSEUDO_SHA256 파일이 SHA256SUMS 봉인과 불일치")
    want_txt = _v3b_pseudo_text()
    want_sha = G.sha256_text(want_txt)
    lines = [ln for ln in open(pp_path, encoding="utf-8").read().splitlines() if ln.strip()]
    got_map = _sums(pp_path)
    if len(lines) != len(V3B_PSEUDO_SHA256) or got_map != V3B_PSEUDO_SHA256 or pp_sha != want_sha:
        raise Refuse("V3b PSEUDO_SHA256 내용이 고정 정본 GBRV v1.4 PP 지문 (Li · P · S · Cl) 과 불일치 — 교체 PP 거부")
    return pp_sha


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
        step_lines = [ln.strip() for ln in L if ln.startswith("STEP=")]
        steps = [ln.split()[0][len("STEP="):] for ln in step_lines]
        if sorted(steps) != sorted(texts):
            raise Refuse(f"탐침 STEP 줄 {steps} ≠ V3b 꼬리표 {sorted(texts)} (덜 돈 탐침)")
        fins = [ln.strip() for ln in L if ln.startswith("NGPU=")]
        m = R0_PROBE_RE.match(fins[0]) if len(fins) == 1 else None
        if m is None:
            raise Refuse(f"탐침 끝 줄 'NGPU=<1–4> PER_CARD_GB=<값|none> BASIS=…' 이 하나가 아니다 ({len(fins)} 줄)")
        g, per, basis = m.groups()
        footer_ngpu = int(g)
        if per == "none":
            raise Refuse("탐침 끝 줄 PER_CARD_GB=none — 측정/통과하지 않은 탐침은 R0.txt 로 옮길 수 없다")
        footer_per = float(per)
        if not math.isfinite(footer_per) or footer_per > lim + 1e-6:
            raise Refuse(f"탐침 끝 줄 PER_CARD_GB={per} 가 한도 {lim:g} GB 초과 (장 수를 늘려 다시 탐침)")
        step_r0s, step_recomp_r0s = [], []
        for ln in step_lines:
            kv = {}
            for tok in ln.split():
                if "=" in tok:
                    kk, vv = tok.split("=", 1)
                    if kk in kv:
                        raise Refuse(f"탐침 STEP 줄에 중복 키 ({kk!r}) — 변조 탐침 기록 거부")
                    kv[kk] = vv
            if kv.get("NGPU") != str(footer_ngpu):
                raise Refuse(f"탐침 STEP={kv.get('STEP')} NGPU={kv.get('NGPU')} ≠ 끝 줄 NGPU={footer_ngpu} (GPU 수 불일치 거부)")
            if kv.get("RESULT") != "통과":
                raise Refuse(f"탐침 STEP={kv.get('STEP')} RESULT={kv.get('RESULT')!r} ≠ '통과' (한도 초과/미통과 STEP 거부)")
            if "ERR" in kv:
                raise Refuse(f"탐침 STEP={kv.get('STEP')} 에 오류 표지 (ERR={kv.get('ERR')!r}) 가 있다")
            if "END" in kv and kv["END"] not in ("시간끝", "스스로끝"):
                raise Refuse(f"탐침 STEP={kv.get('STEP')} 비정상 종료 (END={kv.get('END')!r})")
            try:
                sl = float(kv["LIMIT_GB"])
                sr = float(kv["R0_GB"])
                est_gb = float(kv["EST_GB"])
                smi_mib = float(kv["SMI_MAX_MIB"])
                it_raw = kv["ITER"]
                if not re.match(r"^[0-9]+$", it_raw):
                    raise ValueError("ITER")
                it_val = int(it_raw)
            except (KeyError, ValueError) as e:
                raise Refuse(f"탐침 STEP={kv.get('STEP')} 에 유효한 EST_GB · SMI_MAX_MIB · ITER · LIMIT_GB · R0_GB 숫자가 없다") from e
            if not (math.isfinite(sl) and math.isfinite(sr) and math.isfinite(est_gb) and math.isfinite(smi_mib)):
                raise Refuse(f"탐침 STEP={kv.get('STEP')} 에 비유한 숫자가 있다")
            if abs(sl - lim) > 1e-6:
                raise Refuse(f"탐침 STEP={kv.get('STEP')} LIMIT_GB={sl} ≠ 카드 한도 {lim:g} GB")
            if it_val < 1 or smi_mib <= 0.0 or est_gb <= 0.0:
                raise Refuse(f"탐침 STEP={kv.get('STEP')} 유효 표본/반복 부족 (ITER={it_val} · SMI_MAX_MIB={smi_mib} · EST_GB={est_gb}) — 미실측 탐침 거부")
            recomp_r0 = max(est_gb + 1.7, smi_mib / 1024.0 + 1.1)
            if recomp_r0 > lim + 1e-6:
                raise Refuse(f"탐침 STEP={kv.get('STEP')} 원자료 재계산 R0={recomp_r0:.2f} GB > 한도 {lim:g} GB (과소 기록 탐침 거부)")
            if abs(sr - recomp_r0) > 0.02:
                raise Refuse(f"탐침 STEP={kv.get('STEP')} 기록 R0_GB={sr} ≠ 원자료 재계산 max(E_pw+1.7, meas+1.1)={recomp_r0:.2f} GB — 모순 탐침 거부")
            if sr > lim + 1e-6:
                raise Refuse(f"탐침 STEP={kv.get('STEP')} R0_GB={sr} > 한도 {lim:g} GB")
            step_r0s.append(sr)
            step_recomp_r0s.append(recomp_r0)
        max_step_r0 = max(step_r0s)
        if abs(footer_per - max_step_r0) > 1e-2:
            raise Refuse(f"탐침 끝 줄 PER_CARD_GB={footer_per} ≠ max(STEP R0_GB)={max_step_r0} (요약 불일치 거부)")
        max_recomp_r0 = max(step_recomp_r0s)
        if max_recomp_r0 > lim + 1e-6 or abs(footer_per - max_recomp_r0) > 0.02:
            raise Refuse(f"탐침 끝 줄 PER_CARD_GB={footer_per} ≠ 원자료 재계산 최대 R0={max_recomp_r0:.2f} GB (요약 불일치 거부)")
        want_pp_sha = G.sha256_text(_v3b_pseudo_text())
        if sums.get("PSEUDO_SHA256") != want_pp_sha:
            raise Refuse("탐침 SHA256SUMS 에 정본 PSEUDO_SHA256 봉인이 없거나 불일치 — 교체 PP 탐침 거부")
        _verify_v3b_pseudo_file(r0_from, sums)
        lines[int(g)] = f"NGPU={g} PER_CARD_GB={per} BASIS={basis}"
        info["probe"] = {"from": _relpath(r0_from), "r0_probe_sha256": _sha(pf), "sha256sums_sha256": _sha(sf), "ngpu": footer_ngpu,
                         "per_card_GB": footer_per, "max_step_R0_GB": max_step_r0, "steps": sorted(steps)}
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
        rows.append({"tag": tag, "rank": i, "sid": sid, "group": st.get("group"), "cid": st.get("cid"), "variant": st.get("variant"), "term": st.get("term"),
                     "kind": st.get("kind"), "state": os.path.basename(p), "state_sha256": _sha(p), "in_sha256": G.sha256_text(txt),
                     "c_A": round(c0, 6), "k": k, "mixing": (st.get("separable") or {}).get("mixing")})
    nat = len(ref[1])
    r0t, r0info = v3b_r0(nat, texts, r0_from)
    mock = (R.get("calc") or {}).get("calc") != "uma" or R.get("plane") != V3B_PLANE
    if len({r["tag"] for r in rows}) != V3B_N or len({r["sid"] for r in rows}) != V3B_N or len({(r["variant"], r["term"]) for r in rows}) != V3B_N:
        raise Refuse(f"V3b 입력 셋에 서로 다른 tag · sid · 끝면 {V3B_N} 개가 아니다")
    pptxt = _v3b_pseudo_text()
    pp_list_sha = G.sha256_text(pptxt)
    man = {"schema": V3B_SCHEMA, "mode": "v3b-scf", "tool": "tools/wad/gb_theta_uma.py v3b-prepare", "card": CARD, "amendment": B.AMEND2,
           "decision": B.AMEND2_DECISION, "amendment_r0": B.AMEND1, "rule": V3B_GATE_RULE, "selection": V3B_SELECT, "sigma_bar_label": SIGMA_BAR_LABEL,
           "sigma_bar_rel_scope": SIGMA_BAR_REL_SCOPE, "cross_plane_comparable": False,
           "v3b_terms": R.get("v3b_terms"),
           "sweep": {"path": _relpath(sealed), "sha256": got, "plane": R.get("plane"), "calc": (R.get("calc") or {}).get("calc"),
                     "candidates_sha256": (R.get("candidates") or {}).get("sha256")},
           "bulk": R.get("bulk"), "mock": mock, "states": rows, "chosen_tag": rows[0]["tag"], "nat": nat, "area_A2": round(ref[2], 6),
           "composition": {e: ref[1].count(e) for e in sorted(set(ref[1]))},
           "pseudo_sha256": dict(V3B_PSEUDO_SHA256), "pseudo_list_sha256": pp_list_sha,
           "settings": dict(G.SETTINGS, calc="scf (δ 0 · 진공 없음 · dipfield 없음 · tprnfor · tstress 없음 · gb_rigid_separation.write_input 에서 tprnfor 한 줄만 뺌)"),
           "gate": {"metric": "σ̄ 차 = [E_DFT(고른 = 순위 1) − min E_DFT(셋)] [Ry] × 13.6057 / (2A) × 16.0217663 J/m² (" + SIGMA_BAR_LABEL + ")",
                    "threshold_J_m2": V3B_TOL, "pass": "고른 상태가 DFT 셋 중 최저이거나 σ̄ 차 ≤ 0.02 J/m²", "sigma_bar_label": SIGMA_BAR_LABEL},
           "d3": "게이트 밖 · 기록만 (gb_rigid_separation.d3_geoms · 입력 기하)",
           "r0": r0info,
           "r1": "SCF 점이 R1 (미수렴 · JOB DONE 없음) 에 걸리면 v3b-judge 가 멈춘다 (종료 3) — " + V3B_R1_NOTE,
           "r1_policy": {"supported": False, "shared_relax_r1_compatible": False, "action": "stop_and_escalate_to_owner"},
           "chain": "01 → 02 → 03 · run_gb_relax_ibb.sbatch (한 점이라도 R1 을 못 넘으면 뒤 점은 안 돈다)"}
    os.makedirs(out, exist_ok=True)
    sums = []
    for tag, txt in texts.items():
        open(os.path.join(out, tag + ".in"), "w", encoding="utf-8").write(txt)
        sums.append(f"{G.sha256_text(txt)}  {tag}.in")
    mtxt = json.dumps(man, ensure_ascii=False, indent=1) + "\n"
    open(os.path.join(out, "manifest.json"), "w", encoding="utf-8").write(mtxt)
    open(os.path.join(out, "R0.txt"), "w", encoding="utf-8").write(r0t)
    open(os.path.join(out, "PSEUDO_SHA256"), "w", encoding="utf-8").write(pptxt)
    sums += [f"{G.sha256_text(mtxt)}  manifest.json", f"{G.sha256_text(r0t)}  R0.txt", f"{pp_list_sha}  PSEUDO_SHA256"]
    open(os.path.join(out, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sums) + "\n")
    return man


_NAT = re.compile(r"number of atoms/cell\s*=\s*(\d+)")
_QE_READ_IN = re.compile(r"Reading input from\s+(\S+)")
_QE_TAU = re.compile(r"^\s*(\d+)\s+([A-Z][a-z]?)\s+tau\(\s*\d+\)\s*=\s*\(\s*(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s*\)", re.M)


_QE_POS_HDR = re.compile(r"^\s*site\s+n\.\s+atom\s+positions\s*\(([^)]+)\)", re.I)


def _parse_qe_tau_blocks(txt):
    """QE 출력의 초기 원자 좌표 블록을 좌표계 (alat units · cryst. coord.) 별로 분리 파싱 (이중 표 중복 계수 방지 · FJ P3)."""
    blocks = {"alat": [], "cryst": []}
    cur = None
    stray = 0
    for ln in txt.splitlines():
        mh = _QE_POS_HDR.match(ln)
        if mh:
            unit = mh.group(1).strip().lower()
            if "alat" in unit:
                cur = []
                blocks["alat"].append(cur)
            elif "cryst" in unit:
                cur = []
                blocks["cryst"].append(cur)
            else:
                cur = None
            continue
        mt = _QE_TAU.match(ln)
        if mt:
            if cur is None:
                stray += 1
            else:
                cur.append(mt.groups())
        elif cur is not None and ln.strip():
            cur = None
    return blocks, stray


def _bind_qe_out_to_in(tag, in_path, out_path, nat):
    """QE SCF 출력 (.out) 이 대응 입력 (.in) 의 파일명 · 셀 · 원자 원소/좌표와 정확히 결속되는지 검증 (동일 nat 출력 교환 차단 · 이중 좌표표 지원)."""
    in_syms, in_xyz, in_cell = parse_pw_in(in_path)
    if len(in_syms) != nat:
        raise Refuse(f"V3b 입력 {tag}.in 원자 수 ({len(in_syms)}) ≠ manifest ({nat})")
    txt = open(out_path, errors="replace").read()
    hdr = G._out_header(txt)
    if hdr["n_runs"] != 1:
        raise Refuse(f"V3b 출력 {tag}.out: Program PWSCF 횟수 {hdr['n_runs']} ≠ 1")
    mi = _QE_READ_IN.search(txt)
    if mi is None or os.path.basename(mi.group(1)) != tag + ".in":
        raise Refuse(f"V3b 출력 {tag}.out: 'Reading input from' ({mi.group(1) if mi else '없음'}) ≠ {tag}.in — 출력 교환 · 불일치 거부")
    if hdr["cell_A"] is None:
        raise Refuse(f"V3b 출력 {tag}.out: 셀 머리 (alat · crystal axes) 없음 — 입력 결속 불가")
    if np.abs(np.array(hdr["cell_A"], float) - in_cell).max() > G.CARRY_CELL_TOL_A:
        raise Refuse(f"V3b 출력 {tag}.out: 셀 행렬이 {tag}.in 과 불일치 — 출력 교환 · 불일치 거부")
    ma = G._ALAT.search(txt)
    if ma is None:
        raise Refuse(f"V3b 출력 {tag}.out: alat 줄 없음 — 원자 좌표 대조 불가")
    alat_A = float(ma.group(1)) * G.BOHR_A
    blocks, stray = _parse_qe_tau_blocks(txt)
    if stray or len(blocks["alat"]) != 1 or len(blocks["cryst"]) > 1:
        raise Refuse(f"V3b 출력 {tag}.out: 초기 원자 좌표 블록 (tau) 수 비정상 (alat {len(blocks['alat'])} · cryst {len(blocks['cryst'])} · stray {stray}) — 입력 결속 불가")
    sites = blocks["alat"][0]
    if len(sites) != nat or [int(x[0]) for x in sites] != list(range(1, nat + 1)):
        raise Refuse(f"V3b 출력 {tag}.out: 초기 원자 좌표 블록 (tau) 수 {len(sites)} ≠ {nat} — 입력 결속 불가")
    out_syms = [x[1] for x in sites]
    out_xyz = np.array([[float(x[2]), float(x[3]), float(x[4])] for x in sites], float) * alat_A
    if out_syms != in_syms or np.abs(out_xyz - in_xyz).max() > G.CARRY_CELL_TOL_A:
        raise Refuse(f"V3b 출력 {tag}.out: 원자 원소/좌표가 {tag}.in 과 불일치 — 동일 원자 수 출력 교환 거부")
    if blocks["cryst"]:
        csites = blocks["cryst"][0]
        if len(csites) != nat or [int(x[0]) for x in csites] != list(range(1, nat + 1)):
            raise Refuse(f"V3b 출력 {tag}.out: 결정 좌표 블록 (cryst tau) 수 {len(csites)} ≠ {nat} — 입력 결속 불가")
        csyms = [x[1] for x in csites]
        cxyz = np.array([[float(x[2]), float(x[3]), float(x[4])] for x in csites], float) @ in_cell
        if csyms != in_syms or np.abs(cxyz - in_xyz).max() > G.CARRY_CELL_TOL_A:
            raise Refuse(f"V3b 출력 {tag}.out: 결정 좌표 블록 (cryst) 이 {tag}.in 과 불일치 — 동일 원자 수 출력 교환 거부")


def _verify_v3b_receipt(d, tag, in_path, out_path, pp_list_sha):
    """공용 러너 (run_gb_relax_ibb.sbatch) 가 성공 직후 기록한 <tag>.receipt 와 현재 디스크 파일 SHA-256 일치 검증 (FJ P0-3)."""
    rp = os.path.join(d, tag + ".receipt")
    if not os.path.isfile(rp):
        raise Refuse(f"V3b 단계 {tag} 성공 영수증 ({tag}.receipt) 이 없다 — 실패/미완료/미검증 잡 판정 거부")
    kv = {}
    for ln in open(rp, encoding="utf-8").read().splitlines():
        if not ln.strip():
            continue
        if "=" not in ln:
            raise Refuse(f"V3b 영수증 {tag}.receipt 형식 손상 ({ln!r})")
        k_, v_ = ln.split("=", 1)
        if k_ in kv:
            raise Refuse(f"V3b 영수증 {tag}.receipt 중복 키 ({k_})")
        kv[k_] = v_.strip()
    if kv.get("STEP") != tag:
        raise Refuse(f"V3b 영수증 {tag}.receipt STEP={kv.get('STEP')!r} ≠ {tag!r}")
    if kv.get("RC") != "0":
        raise Refuse(f"V3b 영수증 {tag}.receipt RC={kv.get('RC')!r} ≠ '0' — 실패 단계 거부")
    if kv.get("IN_SHA256") != _sha(in_path):
        raise Refuse(f"V3b 영수증 {tag}.receipt IN_SHA256 이 현재 {tag}.in 과 불일치")
    if kv.get("OUT_SHA256") != _sha(out_path):
        raise Refuse(f"V3b 영수증 {tag}.receipt OUT_SHA256 이 현재 {tag}.out 과 불일치 — 사후 출력 변조/낡은 영수증 거부")
    if kv.get("PP_SHA256") != pp_list_sha:
        raise Refuse(f"V3b 영수증 {tag}.receipt PP_SHA256 이 현재 정본 PSEUDO_SHA256 과 불일치")
    rt = kv.get("RUNTIME_SHA256")
    if not _is_sha256(rt):
        raise Refuse(f"V3b 영수증 {tag}.receipt RUNTIME_SHA256 비정상 ({rt!r})")
    return rt, _sha(rp)


def _verify_v3b_runner_done(d):
    """공용 러너 완료 표지 검증 — STOPPED.txt 부재 · done.txt RC=0 필수 (FJ P0-3)."""
    if os.path.exists(os.path.join(d, "STOPPED.txt")):
        raise Refuse("V3b 실행 폴더에 STOPPED.txt 가 있다 — 실패/중단된 잡 판정 거부")
    dp = os.path.join(d, "done.txt")
    if not os.path.isfile(dp):
        raise Refuse("V3b 실행 폴더에 done.txt 가 없다 — 미완료 잡 판정 거부")
    lines = [ln.strip() for ln in open(dp, encoding="utf-8").read().splitlines() if ln.strip()]
    if len(lines) != 1 or not re.match(r"^RC=0(?:\s|$)", lines[0]):
        raise Refuse(f"V3b 실행 폴더 done.txt 가 정상 완료 (RC=0) 가 아니다 ({lines!r}) — 실패 잡 판정 거부")
    seen_k = {}
    for tok in lines[0].split():
        if "=" not in tok:
            raise Refuse(f"V3b 실행 폴더 done.txt 형식 손상 ({tok!r}) — 실패/변조 잡 판정 거부")
        k_, v_ = tok.split("=", 1)
        if not k_ or k_ in seen_k:
            raise Refuse(f"V3b 실행 폴더 done.txt 중복/빈 키 ({k_!r}) — 완료 표지 변조 거부")
        seen_k[k_] = v_
    if set(seen_k) - {"RC", "WALL_S"}:
        raise Refuse(f"V3b 실행 폴더 done.txt 키 집합 비정상 ({sorted(seen_k)}) — 판정 거부")
    if "WALL_S" in seen_k:
        try:
            ws_ = float(seen_k["WALL_S"])
        except ValueError as e:
            raise Refuse(f"V3b 실행 폴더 done.txt WALL_S 비정상 ({seen_k['WALL_S']!r})") from e
        if not math.isfinite(ws_) or ws_ < 0:
            raise Refuse(f"V3b 실행 폴더 done.txt WALL_S 음수/비유한 ({ws_!r})")


def v3b_judge(d, out_json=None, allow_mock=False, quiet=False, want_sweep_sha=None, want_sums_sha=None):
    """V3b 판정 — 계산 폴더 (run_gb_relax_ibb.sbatch 잡 폴더: 봉인 사본 + NN_v3b_*.out + done.txt + *.receipt) → 게이트 표. 화면 = 통과 / 못 넘음만 · 에너지는 어디에도 안 쓴다.
    거부: 탐침 폴더 (r0_probe.txt) · 봉인 sha256 (SHA256SUMS · PSEUDO_SHA256 정본 핀) · manifest 꼴 · 시험 봉인 (mock) · 중복 태그/SID/끝면 · 순위/선택 불일치 · 입력 격자 면적 불일치 · 출력-입력 기하 불일치 (교환) · STOPPED.txt · done.txt RC≠0 · 태그별 성공 영수증 누락/불일치.
    판정 못 함 (종료 3): 출력이 R1 (미수렴 · JOB DONE 없음 · 없음) · SCF 한 점 (! 한 줄 · Final energy · bfgs 없음) · 원자 수 점검을 못 넘음."""
    try:
        return _v3b_judge_impl(d, out_json=out_json, allow_mock=allow_mock, quiet=quiet, want_sweep_sha=want_sweep_sha, want_sums_sha=want_sums_sha)
    except (Refuse, CannotJudge, SlabError):
        _clear_stale_out(out_json)
        raise


def _v3b_judge_impl(d, out_json=None, allow_mock=False, quiet=False, want_sweep_sha=None, want_sums_sha=None):
    if os.path.exists(os.path.join(d, "r0_probe.txt")):
        raise Refuse("탐침 폴더 (r0_probe.txt) — 출력이 잘렸다 · 판정하지 않는다 (본 런 폴더를 준다)")
    cs = G._check_sums(d)
    if not cs["pass"]:
        raise Refuse(f"입력 봉인 불일치 ({cs.get('bad') or cs.get('note')}) — 판정하지 않는다")
    sums_map = _sums(os.path.join(d, "SHA256SUMS"))
    pp_list_sha = _verify_v3b_pseudo_file(d, sums_map)
    mp = os.path.join(d, "manifest.json")
    man = json.load(open(mp, encoding="utf-8"))
    if man.get("schema") != V3B_SCHEMA or man.get("mode") != "v3b-scf":
        raise Refuse(f"V3b manifest 가 아니다 ({man.get('schema')} · {man.get('mode')})")
    if not isinstance(man.get("mock"), bool):
        raise Refuse(f"V3b manifest mock 값이 불리언 (bool) 이 아니다 ({man.get('mock')!r})")
    if man.get("mock") and not allow_mock:
        raise Refuse("시험 봉인 (가짜 계산기 · 시험 면) 의 V3b — 판정하지 않는다")
    if man.get("pseudo_sha256") is not None and man.get("pseudo_sha256") != V3B_PSEUDO_SHA256:
        raise Refuse("V3b manifest pseudo_sha256 이 고정 정본 PP 지문과 불일치")
    if man.get("pseudo_list_sha256") is not None and man.get("pseudo_list_sha256") != pp_list_sha:
        raise Refuse("V3b manifest pseudo_list_sha256 이 현재 PSEUDO_SHA256 과 불일치")
    mstates = man.get("states") or []
    tags = [r.get("tag") for r in mstates]
    listed = set(sums_map)
    if len(tags) != V3B_N or any(not isinstance(t, str) or t + ".in" not in listed for t in tags) or "manifest.json" not in listed or "R0.txt" not in listed or "PSEUDO_SHA256" not in listed or man.get("chosen_tag") != tags[0]:
        raise Refuse("봉인 (SHA256SUMS) 에 V3b 입력 셋 · manifest · R0 · PSEUDO_SHA256 이 다 없거나 고른 상태 ≠ 순위 1")
    sids = [r.get("sid") for r in mstates]
    terms = [(r.get("variant"), r.get("term")) for r in mstates]
    if len(set(tags)) != V3B_N or any(not isinstance(s_, str) or not s_ for s_ in sids) or len(set(sids)) != V3B_N or any(v_ is None or t_ is None for v_, t_ in terms) or len(set(terms)) != V3B_N:
        raise Refuse("V3b manifest 에 서로 다른 태그 · SID · 끝면 3 개가 아니다 (중복 태그/끝면 거부)")
    ranks = [r.get("rank") for r in mstates]
    want_ranks = list(range(1, V3B_N + 1))
    want_tags = [f"{i:02d}_v3b_{i}" for i in want_ranks]
    if any(isinstance(rk, bool) or not isinstance(rk, int) for rk in ranks) or ranks != want_ranks or tags != want_tags or man.get("chosen_tag") != want_tags[0]:
        raise Refuse(f"V3b manifest 순위/태그/선택 상태가 불일치 (ranks={ranks!r} · tags={tags!r} · chosen={man.get('chosen_tag')!r}) — 순위↔승자 변조 거부")
    v3b_terms_rec = man.get("v3b_terms")
    if isinstance(v3b_terms_rec, dict) and isinstance(v3b_terms_rec.get("per_term"), list):
        sb_map = {pt.get("sid"): pt.get("sigma_bar_rel_J_m2") for pt in v3b_terms_rec["per_term"] if isinstance(pt, dict)}
        if all(sid_ in sb_map for sid_ in sids):
            sb_vals = [sb_map[sid_] for sid_ in sids]
            if not all(_is_finite_num(v_) for v_ in sb_vals):
                raise Refuse("V3b manifest v3b_terms.per_term 에 비유한 sigma_bar_rel_J_m2 가 있다")
            sb_f = [float(v_) for v_ in sb_vals]
            if abs(sb_f[0]) > 1e-9 or any(sb_f[i] > sb_f[i + 1] + 1e-9 for i in range(len(sb_f) - 1)):
                raise Refuse(f"V3b manifest 상태 순서가 UMA σ̄ 순위 (v3b_terms) 와 충돌 ({sb_f}) — 순위↔승자 변조 거부")
    sw_rec = man.get("sweep")
    sw_sha = sw_rec.get("sha256") if isinstance(sw_rec, dict) else None
    if not _is_sha256(sw_sha):
        raise Refuse(f"V3b manifest sweep.sha256 이 유효한 64 자리 SHA-256 이 아니다 ({sw_sha!r})")
    if want_sweep_sha is not None and sw_sha != want_sweep_sha:
        raise Refuse(f"V3b manifest sweep.sha256 ({sw_sha[:16]}) ≠ 승인 원본 봉인 ({str(want_sweep_sha)[:16]})")
    if want_sums_sha is not None and _sha(os.path.join(d, "SHA256SUMS")) != want_sums_sha:
        raise Refuse("V3b SHA256SUMS 해시가 승인 원본 봉인과 불일치")
    if isinstance(man.get("nat"), bool) or not isinstance(man.get("nat"), int) or man["nat"] <= 0:
        raise Refuse(f"V3b manifest nat 비정상 ({man.get('nat')!r})")
    if not _is_finite_num(man.get("area_A2")) or float(man["area_A2"]) <= 0.0:
        raise Refuse(f"V3b manifest area_A2 가 양의 유한 숫자가 아니다 ({man.get('area_A2')!r}) — 분모 변조 거부")
    nat, A = int(man["nat"]), float(man["area_A2"])
    E, why = {}, {}
    ref_cell, ref_els = None, None
    for row in mstates:
        tag = row["tag"]
        ip = os.path.join(d, tag + ".in")
        if row.get("in_sha256") is not None and _sha(ip) != row["in_sha256"]:
            raise Refuse(f"V3b 입력 {tag}.in sha256 이 manifest in_sha256 과 불일치")
        in_syms, _, in_cell = parse_pw_in(ip)
        if not np.isfinite(in_cell).all() or len(in_syms) != nat:
            raise Refuse(f"V3b 입력 {tag}.in 격자 또는 원자 수 ({len(in_syms)} ≠ {nat}) 비정상")
        a_in = float(np.linalg.norm(np.cross(in_cell[0], in_cell[1])))
        if not math.isfinite(a_in) or a_in <= 0.0:
            raise Refuse(f"V3b 입력 {tag}.in 격자 단면적 |a × b| 이 양의 유한 값이 아니다 ({a_in!r})")
        if abs(a_in - A) > AREA_TOL:
            raise Refuse(f"V3b 입력 {tag}.in 격자 면적 ({a_in:.6f} Å²) ≠ manifest area_A2 ({A:.6f} Å²) — 분모 변조 거부")
        if ref_cell is None:
            ref_cell, ref_els = in_cell, sorted(in_syms)
        elif np.abs(in_cell[:2] - ref_cell[:2]).max() > 1e-6 or sorted(in_syms) != ref_els:
            raise Refuse(f"V3b 입력 {tag}.in 면내 격자/조성이 순위 1 과 불일치")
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
            _bind_qe_out_to_in(tag, ip, op, nat)
            E[tag] = r["E_last_Ry"]
    if why:
        raise CannotJudge("V3b 출력이 R1 · SCF 한 점 점검을 못 넘었다 — " + "; ".join(f"{t}: {' · '.join(v)}" for t, v in why.items())
                          + " · " + V3B_R1_NOTE)
    _verify_v3b_runner_done(d)
    rt_shas, rcpt_shas = {}, {}
    for tag in tags:
        rt_sha, rc_sha = _verify_v3b_receipt(d, tag, os.path.join(d, tag + ".in"), os.path.join(d, tag + ".out"), pp_list_sha)
        rt_shas[tag] = rt_sha
        rcpt_shas[tag] = rc_sha
    if len(set(rt_shas.values())) != 1:
        raise Refuse(f"V3b 영수증 3 장의 RUNTIME_SHA256 이 서로 다르다 ({rt_shas})")
    rt_common = next(iter(rt_shas.values()))
    if not allow_mock and rt_common != V3B_RUNTIME_SHA256:
        raise Refuse(f"V3b 영수증 RUNTIME_SHA256 ({rt_common[:16]}) ≠ 정본 qe_gpu_runtime.sh ({V3B_RUNTIME_SHA256[:16]})")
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
    tab = {"schema": V3B_GATES_SCHEMA, "card": CARD, "amendment": B.AMEND2, "tool": "tools/wad/gb_theta_uma.py v3b-judge",
           "inputs_sha256": {"manifest": _sha(mp), "sweep": (man.get("sweep") or {}).get("sha256"),
                             "pseudo_list": pp_list_sha, "runtime_sha256": rt_common,
                             "inputs": {t: _sha(os.path.join(d, t + ".in")) for t in tags},
                             "outputs": {t: _sha(os.path.join(d, t + ".out")) for t in tags},
                             "receipts": rcpt_shas},
           "definition": ("σ̄ 차 = [E_DFT(고른) − min E_DFT(셋)] [Ry] × 13.6057 / (2A) × 16.0217663 J/m² (A = manifest 넓이 · 주기 셀 입계 둘 · "
                          + SIGMA_BAR_LABEL + ") · 보정 없음"),
           "sigma_bar_label": SIGMA_BAR_LABEL, "sigma_bar_rel_scope": SIGMA_BAR_REL_SCOPE, "cross_plane_comparable": False,
           "gates": {"V3b": {"metric": "σ̄ 차 (고른 상태 − DFT 셋 최저 · " + SIGMA_BAR_LABEL + ")", "value_J_m2": gap, "threshold_J_m2": V3B_TOL, "pass": ok}},
           "V3b_pass": ok, "chosen_tag": ch, "chosen_is_dft_min": order[0] == ch, "dft_order": order, "uma_order": tags, "d3_record": d3rec,
           "rule": V3B_GATE_RULE, "⛔": "게이트 표만 (σ 차 · 순서) — 에너지는 출력 파일에만 · 화면에는 통과 / 못 넘음만"}
    if out_json:
        _dump(out_json, tab)
    if not quiet:
        print(f"V3b {({True: '통과', False: '못 넘음'})[ok]}" + (f" · 게이트 표 → {out_json}" if out_json else ""), flush=True)
    return tab


# ─────────────────────────────── 시험 고정물 ───────────────────────────────
def toy_candidates(with_rot=False):
    """시험용 후보 파일 (gb_csl_candidates/v2 · 개정 2) — fcc (100) 판 (층마다 Li 하나 · S 하나 · LJ 평형 근처 · 4 층) · ref 꼴만 ·
    '끝면' 넷 (같은 알갱이 · 면내 이동만 다름: 0 = 오목 + 다리 · 1 = 다리 · 2 = 꼭대기 · 3 = 오목 — 3 은 0 과 같은 구조라 V3b 같은 끝면 묶기 시험) ·
    두 입계 다 갈림 (separable_delta0). with_rot = rot 꼴 후보 묶음을 하나 더 (음성 — 개정 2 ② ref 만).
    물리 아님 (LJ 가 원소를 안 가른다) · 흐름 · 고르기 · 기하 · 봉인 · 이어 돌리기 시험만."""
    from ase import Atoms
    a = 3.62
    b, d = a / math.sqrt(2.0), a / 2.0
    u1, u2, s = np.array([2 * b, 0.0, 0.0]), np.array([0.0, b, 0.0]), np.array([b / 2, b / 2, d])
    ob = Atoms(["Li", "S"], positions=[[0.0, 0.0, 0.0], [b, 0.0, 0.0]], cell=[u1, u2, s], pbc=True)
    pc = {"u1": u1, "u2": u2, "s": s, "d": d}
    n, z0 = 4, d / 2.0
    syms, pos = B.make_grain(ob, pc, n, z0)
    hollow, bridge, top = (1, 1, [b / 2, b / 2, 0.0]), (1, 0, [b / 2, 0.0, 0.0]), (0, 0, [0.0, 0.0, 0.0])
    sep = {B.GB_MID: True, B.GB_EDGE: True}

    def one(v, term, trs):
        return {"variant": v, "term": term, "z0_A": z0, "h_step_A": d, "n_ps4_straddle": 0, "stoich_ok": True, "ps4_ok": True,
                "dipole_e_per_A": 0.0, "dipole_ok": True, "z_gap_delta0_A": {B.GB_MID: d, B.GB_EDGE: d}, "separable_delta0": dict(sep),
                "separable_delta_max": dict(sep), "grain1": {"symbols": list(syms), "positions": np.round(pos, 6).tolist()},
                "translations": [{"i": i, "j": j, "t_A": list(t)} for i, j, t in trs], "n_overlap": 0, "n_eq4_fail": 0, "ops": {}}
    sets = [one("ref", k, trs) for k, trs in ((0, [hollow, bridge]), (1, [bridge]), (2, [top]), (3, [hollow]))]
    if with_rot:
        sets.append(one("rot", 0, [hollow]))
    return {"schema": CAND_SCHEMA, "amendment": B.AMEND2, "decision": B.AMEND2_DECISION, "plane": "toy", "csl": None, "u1": u1.tolist(),
            "u2": u2.tolist(), "d_A": d, "area_A2": float(np.linalg.norm(np.cross(u1, u2))), "n_layers": n, "nd_A": n * d, "n_atoms": 2 * n * 2,
            "t_grid": [2, 2], "gaps_A": list(GAPS), "terminations": [{"id": k, "z0": z0, "h_step_A": d} for k in range(4)], "sets": sets,
            "s": s.tolist(), "oriented_bulk": {"symbols": ob.get_chemical_symbols(), "positions": ob.positions.tolist(), "cell": ob.cell.array.tolist()},
            "counts": {"ref": {"candidates": 5}},
            "bulk": {"path": "시험 고정물 (벌크 아님 — 벌크 sha256 칸만 카드 값 · 개정 1 ① 게이트 시험용)", "sha256": B.COMP1_SHA256}}


def write_toy_candidates(dirpath, empty=False, bulk_sha=None, with_rot=False, old=False):
    """시험 고정물 → <dir>/candidates_toy.json · SHA256SUMS (실행기 시험이 부른다). empty = 후보 0 판 · bulk_sha = 벌크 sha256 칸 (음성 시험 · 없으면 카드 값) ·
    with_rot = rot 후보 묶음 (음성 · 개정 2 ref 만) · old = 개정 1 꼴 (gb_csl_candidates/v1 · 개정 표지 없음 · 음성)."""
    os.makedirs(dirpath, exist_ok=True)
    C = toy_candidates(with_rot=with_rot)
    if bulk_sha is not None:
        C["bulk"]["sha256"] = bulk_sha
    if old:
        C["schema"] = "gb_csl_candidates/v1"
        C.pop("amendment", None)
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
    global D3_IMPL, ATM_IMPL, EQ4_IMPL, CKPT_LEDGER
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

    def raises(fn, exc=Refuse, match=None):
        try:
            fn()
        except exc as e:
            return True if match is None else (match in str(e))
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
        acc, recs = pick_top(ids, lambda c: {"ok": c != "c01", "dev_min_A": 0.7})
        ck("P1 ⑦ 앞 10 개 · ④ 는 기록만 — 걸린 c01 도 남는다 (개정 2 ②) · 기록 10", acc == ids[:10] and len(recs) == 10
           and recs[1] == {"cid": "c01", "ok": False, "dev_min_A": 0.7} and all(r["ok"] for r in recs if r["cid"] != "c01"), (acc, recs[:2]))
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
        ck("P1 ⑨ σ̄ 표지 '두 입계 다름 (평균)' · 각 면 최저 대비 차이 (면 간 직접 비교 불가 · Q1) · σ̄ 차 = ΔE/(2A) · 옛 칸 없음",
           ch["sigma_bar_label"] == SIGMA_BAR_LABEL == "두 입계 다름 (평균)" and abs(ch["sigma_bar_rel_J_m2"]["s2"] - 0.008) < 1e-12
           and "dsigma_J_m2" not in ch and B.SIGMA_BAR in ch["sigma_bar_def"]
           and ch.get("sigma_bar_rel_scope") == SIGMA_BAR_REL_SCOPE and ch.get("cross_plane_comparable") is False, ch.get("sigma_bar_label"))
        ck("N1 Q8 choose: converged 에 문자열 'false' 전달 → 거부",
           raises(lambda: choose([{**st[0], "converged": "false"}], A)))
        # 개정 2 ⑤ V3b 셋 — 끝면마다 최저 · 0.001 J/m² 안 같은 끝면 하나 (순수 함수)
        A5 = 50.0
        e5 = lambda ds: ds * 2.0 * A5 / JM2  # noqa: E731
        sv = {"a1": ("ga", 0.0), "a2": ("ga", 0.0002), "b1": ("gb", 0.0006), "c1": ("gc", 0.003), "a3": ("ga", 0.004), "d1": ("gd", 0.02),
              "e1": ("ge", 0.03)}
        st5 = {k_: {"sid": k_, "group": g_, "E_eV": e5(x_)} for k_, (g_, x_) in sv.items()}
        rk5 = sorted(st5, key=lambda k_: (st5[k_]["E_eV"], k_))
        vs, vi = v3b_set(rk5, st5, A5)
        ck("P1 V3b 셋 = 끝면마다 최저 → 낮은 셋 · 0.0006 J/m² 차 끝면 (gb) 은 ga 와 하나 · 순위 앞 셋 아님 (개정 2 ⑤)", vs == ["a1", "c1", "d1"]
           and [x_["same_as"] for x_ in vi["same_as"]] == ["a1"] and vs != rk5[:3] and vi["tie_J_m2"] == 0.001, (vs, vi["same_as"]))
        ck("N1 V3b 대조: 묶기 끄면 (tie 0) gb 가 들어온다 · 같은 끝면 둘째 (a2 · a3) 는 어느 쪽이든 안 들어온다", v3b_set(rk5, st5, A5, tie=0.0)[0]
           == ["a1", "b1", "c1"], v3b_set(rk5, st5, A5, tie=0.0)[0])
        st6 = {k_: dict(v_) for k_, v_ in st5.items()}
        st6["c1"]["E_eV"] = e5(0.0012)         # gb 0.0006 (ga 와 하나) · gc 0.0012 (남긴 ga 와 0.0012 > 0.001 — 남김 · 뺀 gb 와는 0.0006)
        rk6 = sorted(st6, key=lambda k_: (st6[k_]["E_eV"], k_))
        ck("P1 V3b 같은 끝면 맞대기는 남긴 끝면과만 (사슬로 안 잇는다 · 해석)", v3b_set(rk6, st6, A5)[0] == ["a1", "c1", "d1"], v3b_set(rk6, st6, A5)[0])
        ck("N1 V3b 끝면이 셋보다 적으면 셋이 안 된다 (sweep 표지 · v3b-prepare 거부)", v3b_set(["a1", "a2"], st5, A5)[0] == ["a1"])
        # 개정 2 3_4 — 입계마다 대표 (그 입계를 열 수 있는 상태 중 σ̄ 최저) · '못 엶' · 근접 (대표에서 0.01 안)
        rkp = ["s1", "s2", "s3", "s4", "s5"]
        sr = {"s1": 0.0, "s2": 0.004, "s3": 0.009, "s4": 0.012, "s5": 0.02}
        opn = {"s1": {B.GB_MID: False, B.GB_EDGE: False}, "s2": {B.GB_MID: True, B.GB_EDGE: False}, "s3": {B.GB_MID: False, B.GB_EDGE: True},
               "s4": {B.GB_MID: True, B.GB_EDGE: True}, "s5": {B.GB_MID: True, B.GB_EDGE: True}}
        po_ = pick_open(rkp, opn, sr)
        ck("P1 W① = ① 을 열 수 있는 상태 중 σ̄ 최저 (s2) · W② = ② … (s3) · σ̄ 최저 s1 (두 입계 섞임) 은 안 연다 · 근접 = 대표에서 0.01 안",
           po_[B.GB_MID]["sid"] == "s2" and po_[B.GB_EDGE]["sid"] == "s3" and not po_["same_state"]
           and po_[B.GB_MID]["near"] == ["s2", "s4"] and po_[B.GB_EDGE]["near"] == ["s3", "s4"], po_)
        po2 = pick_open(rkp, {k_: {B.GB_MID: k_ == "s4", B.GB_EDGE: k_ in ("s4", "s5")} for k_ in rkp}, sr)
        ck("P1 같은 상태면 하나 (s4 가 W① · W② 둘 다)", po2[B.GB_MID]["sid"] == po2[B.GB_EDGE]["sid"] == "s4" and po2["same_state"], po2)
        po3 = pick_open(rkp, {k_: {B.GB_MID: False, B.GB_EDGE: k_ == "s5"} for k_ in rkp}, sr)
        ck("N1 ① 을 열 수 있는 상태가 없으면 W① '못 엶' (대표 · 근접 없음) · W② 는 따로", po3[B.GB_MID] == {"sid": None, "status": "못 엶", "near": []}
           and po3[B.GB_EDGE]["sid"] == "s5" and po3[B.GB_EDGE]["status"] == "엶" and not po3["same_state"], po3)
        # 개정 3 Q7 — V3 입력 점검 걸림 시 다음 통과 σ̄ 최저 상태로 넘김 (다 걸리면 '못 엶')
        v3m = {"s2": {B.GB_MID: False, B.GB_EDGE: True}, "s3": {B.GB_MID: True, B.GB_EDGE: True},
               "s4": {B.GB_MID: True, B.GB_EDGE: True}, "s5": {B.GB_MID: True, B.GB_EDGE: True}}
        po4 = pick_open(rkp, opn, sr, v3_ok=v3m)
        ck("P1 개정 3 Q7 — W① 순위 1 (s2) 이 V3 점검 걸림 → 통과하는 다음 상태 s4 로 넘김 · skipped_v3_check 기록 · W② (s3) 그대로",
           po4[B.GB_MID]["sid"] == "s4" and po4[B.GB_MID].get("skipped_v3_check") == ["s2"]
           and po4[B.GB_MID]["near"] == ["s4", "s5"] and po4[B.GB_EDGE]["sid"] == "s3", po4)
        po5 = pick_open(rkp, opn, sr, v3_ok={k_: {B.GB_MID: False, B.GB_EDGE: True} for k_ in rkp})
        ck("N1 개정 3 Q7 — W① 열 수 있는 상태가 다 V3 점검 걸림 → '못 엶' · skipped_v3_check · v3_state=all_rejected",
           po5[B.GB_MID]["sid"] is None and po5[B.GB_MID]["status"] == "못 엶" and po5[B.GB_MID].get("v3_state") == "all_rejected"
           and po5[B.GB_MID].get("skipped_v3_check") == ["s2", "s4", "s5"] and po5[B.GB_EDGE]["sid"] == "s3", po5)
        # Q4: strict ok is True — None · 누락 · 문자열 'true' · 정수 1 모두 거부 · unchecked 와 all_rejected 상태 분리
        po6 = pick_open(rkp, opn, sr, v3_ok={"s2": {B.GB_MID: None}, "s4": {B.GB_MID: "true"}, "s5": {B.GB_MID: 1}, "s3": {B.GB_EDGE: True}})
        ck("N1 Q4 pick_open: None · 누락 · 'true' · 정수 1 모두 거부 (ok is True 만 허용) · v3_state=unchecked",
           po6[B.GB_MID]["sid"] is None and po6[B.GB_MID]["status"] == "못 엶" and po6[B.GB_MID].get("v3_state") == "unchecked"
           and po6[B.GB_MID].get("unchecked_v3_check") == ["s2", "s4", "s5"] and po6[B.GB_EDGE]["sid"] == "s3", po6)
        po7 = pick_open(rkp, opn, sr, v3_ok={"s2": {B.GB_MID: None}, "s4": {B.GB_MID: True}, "s3": {B.GB_EDGE: True}})
        ck("P1 Q4 pick_open: 미상(s2) 건너뛰고 strict True(s4) 선택 · unchecked_v3_check 기록",
           po7[B.GB_MID]["sid"] == "s4" and po7[B.GB_MID].get("unchecked_v3_check") == ["s2", "s5"] and po7[B.GB_MID].get("v3_state") == "verified", po7)
        ck("P1 ⑫ 층 수 = ceil(5/d)", [thick_layers(x) for x in (5.82, 2.06, 2.25, 1.81, 5.0)] == [1, 3, 3, 3, 1],
           [thick_layers(x) for x in (5.82, 2.06, 2.25, 1.81, 5.0)])
        ck("P1 ⑫ |ΔW| 0.009 → 통과 (얇은 셀)", thick_decision(0.300, 0.309)["main"] == "thin")
        ck("N1 ⑫ |ΔW| 0.011 → 걸림 (두꺼운 셀이 주 셀)", thick_decision(0.300, 0.311)["main"] == "thick" and thick_decision(0.300, 0.311)["pass"] is False)
        td_none = thick_decision(None, 0.3)
        ck("N1 Q6 ⑫ W 없음 → 판정 못 함 · main=None · ready=False (얇은 셀 자동 인계 차단)",
           td_none["pass"] is None and td_none["main"] is None and td_none.get("ready") is False, td_none)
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
        gg_, gp_ = gb_gaps(w, lab), B.gb_gap_pair(w, lab)
        ck("P2 훑기 쪽 펼치기 (gb_gaps · shift_c) = gb_csl_bicrystal 펼치기 (gb_gap_pair · to_boundary) — 셀 경계로 접힌 알갱이 1 원자도",
           abs(gg_[0] - gp_[B.GB_EDGE]) < 1e-12 and abs(gg_[1] - gp_[B.GB_MID]) < 1e-12, (gg_, gp_))
        o = open_cell(rc_)
        ck("P2 ⑩ 열기 = c + 10 · 데카르트 그대로", abs(o.cell.array[2, 2] - cc - 10.0) < 1e-12 and np.abs(o.positions - rc_.positions).max() == 0.0)
        bad_ = at0.copy()
        k2 = int(np.argmax(np.where(lab == 1, bad_.positions[:, 2], -1e9)))
        p = bad_.positions.copy()
        p[k2, 2] += 2.0                              # 알갱이 2 원자가 입계 1 을 넘어 알갱이 1 안으로
        bad_.positions = p
        ck("N2 입계 1 이 z 면으로 안 갈리면 separable 거짓", not separable(recentre(bad_, lab)[1]), recentre(bad_, lab)[1])
        Cx = toy_candidates()
        Cx["sets"][1]["grain1"]["symbols"][0] = "Cl"
        ck("P2 후보 파일 알갱이 = 다시 만든 알갱이 (끝면 넷) · 원소 하나 바꾸면 다름", all(grain_consistent(C, i) for i in range(4))
           and not grain_consistent(Cx, 1))
        # 개정 2 ④ — 입계마다 열 수 있음 = 끝면 (만든 그대로 δ 0) · 상태 (이완 끝) 둘 다 갈림
        ss = {"separable_delta0": {B.GB_MID: True, B.GB_EDGE: True}}
        o1_ = openable_of({}, at0, lab, ss)
        ck("P2 열 수 있음 = 끝면 · 상태 둘 다 갈림 (시험 고정물 · 두 입계)", o1_["openable"] == {B.GB_MID: True, B.GB_EDGE: True} and o1_["mixing"] == [], o1_)
        o2_ = openable_of({}, at0, lab, {"separable_delta0": {B.GB_MID: False, B.GB_EDGE: True}})
        ck("N2 끝면이 ① 에서 섞이면 (만든 그대로 δ 0) 상태가 갈려도 ① 은 못 연다 (개정 2 ④)", o2_["openable"] == {B.GB_MID: False, B.GB_EDGE: True}
           and o2_["mixing"] == [B.GB_MID] and o2_["state_separable"][B.GB_MID], o2_)
        b2_ = at0.copy()
        zu2 = unwrap_grains(b2_, lab)
        kb_ = int(np.where(lab == 0)[0][np.argmin(zu2[lab == 0])])          # 알갱이 1 바닥 원자 (입계 ② 쪽)
        p = b2_.positions.copy()
        p[kb_, 2] -= gb_gaps(at0, lab)[0] + 0.3
        b2_.positions = p
        o3_ = openable_of({}, b2_, lab, ss)
        ck("N2 상태 (이완 끝) 가 ② 에서 섞이면 끝면이 갈려도 ② 못 연다 · ① 은 연다 (입계마다 따로)", o3_["openable"] == {B.GB_MID: True, B.GB_EDGE: False}
           and not o3_["state_separable"][B.GB_EDGE] and o3_["gap_A"][B.GB_EDGE] < 0 < o3_["gap_A"][B.GB_MID], o3_)

        # ── P3 UMA 결박 (make_calc 를 가짜로 — fairchem 없이 결박 규칙만 · 미사용 캐시 추측 금지)
        orig = U.make_calc
        env0 = {k: os.environ.pop(k) for k in ("HF_HUB_CACHE", "HF_HOME") if k in os.environ}
        base = {"calc": "uma", "model": "uma-s-1p1", "task": "omat", "inference_settings": "default", "d3": "없음 (시험용) — UMA 본 실행에서는 허용되지 않는다"}
        try:
            ckf = os.path.join(T, "uma-s-1p1.pt")
            open(ckf, "wb").write(b"fake-uma-weights")
            ckf2 = os.path.join(T, "uma-s-1p1-other.pt")
            open(ckf2, "wb").write(b"other-uma-weights")
            ckf_sha = _sha(ckf)
            ckf2_sha = _sha(ckf2)
            import types as _types
            w_arr_ok = np.frombuffer(b"fake-uma-weights", dtype=np.uint8).copy()
            w_arr_bad = np.frombuffer(b"stale-uma-weight", dtype=np.uint8).copy()
            w_dig_ok = U._canonical_weights_digest({"layer.weight": U._tensor_spec(w_arr_ok)})
            class _FakeLoadedCalc:
                checkpoint_path = ckf
                predictor = _types.SimpleNamespace(checkpoint_path=ckf, weights=w_arr_ok)
            class _FakeMutatedCalc:
                checkpoint_path = ckf
                predictor = _types.SimpleNamespace(checkpoint_path=ckf, weights=w_arr_bad)
            def _ev_ok(p_, s_, kind_="torch_load", succ_=1, failed_=0, cw_=None, aw_=None, wm_=True, wc_=1, wx_="state_dict->predictor.weights:single_param(layer.weight)", ck_=None, mk_=0, eb_=None):
                return {"load_unit": [], "torch_load": [p_] if "torch_load" in str(kind_) else [], "attr": [],
                        "io_ckpt_reads": [p_], "failed_loads": failed_, "successful_loads": succ_,
                        "verified_load_kind": kind_, "verified_read_sha256": s_,
                        "checkpoint_weights_sha256": w_dig_ok if cw_ is None else cw_,
                        "active_model_weights_sha256": w_dig_ok if aw_ is None else aw_,
                        "weights_match": wm_, "weight_param_count": wc_,
                        "checkpoint_weight_key_count": wc_ if ck_ is None else ck_,
                        "missing_checkpoint_key_count": mk_,
                        "extra_live_buffer_keys": [] if eb_ is None else list(eb_),
                        "weight_transform": wx_}
            # 양성 1: 로더가 loaded_checkpoint_path + 소비 바이트 + 가중치↔활성모델 지문 증명으로 실제 연 단일 파일 노출
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_paths": [ckf],
                                                                                           "loaded_checkpoint_sha256": ckf_sha, "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha),
                                                                                           "checkpoint": [{"path": ckf, "sha256": ckf_sha, "source": "loaded_calc"}]})
            _, inf = make_calc_bound("uma", "cpu")
            ck("P3 결박 · 단일 체크포인트 dict (loaded_calc) · D3 문장 바꿈",
               inf["d3"] == D3_NOTE and isinstance(inf["checkpoint"], dict) and inf["checkpoint"]["source"] == "loaded_calc"
               and inf["checkpoint_sha256"] == ckf_sha, inf)
            # 음성 1 (FJ P0-1): 실제 열린 경로 미노출 + 캐시 목록만 1 개 → 미사용 캐시 추측 금지 · 첫 평가 전 즉시 거부
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (None, {**base, "checkpoint": [{"path": ckf, "sha256": ckf_sha}]})
            ck("N3 FJ P0-1 실제 로드 경로 미노출 (단일 캐시 후보만 존재) → 첫 평가 전 즉시 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (None, {**base, "checkpoint": "⚠ 체크포인트 파일을 못 찾았다 — 결박 불가"})
            try:
                make_calc_bound("uma", "cpu")
                _m31_msg = ""
            except Refuse as _e31:
                _m31_msg = str(_e31)
            ck("N3 체크포인트 sha256 못 잼 → 거부 (uma-s-1p1.pt 미발견)", "uma-s-1p1.pt" in _m31_msg, _m31_msg)
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (None, {**base, "loaded_checkpoint_paths": [ckf, ckf2], "checkpoint": [
                {"path": ckf, "sha256": ckf_sha}, {"path": ckf2, "sha256": ckf2_sha}]})
            ck("N3 Q10 다중 체크포인트 목록 (2 개 · 모호) → 거부",
               raises(lambda: make_calc_bound("uma", "cpu"))
               and raises(lambda: _validate_single_ckpt([{"path": ckf, "sha256": ckf_sha}, {"path": ckf2, "sha256": ckf2_sha}])))
            ck("N3 Q10 비정상 체크포인트 sha256 → 거부", raises(lambda: _validate_single_ckpt({"path": ckf, "sha256": "not-a-sha"})))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_sha256": ckf_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha),
                                                                                           "checkpoint": [{"path": ckf, "sha256": "0" * 64}]})
            ck("N3 Q10 실존 체크포인트 파일 sha256 불일치 → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            # FP/FS P0-1: 경로 속성 단독 · 실패 이력 · 가중치 불일치 · 실시간 계산기 변조 즉시 거부
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_sha256": ckf_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha), "checkpoint": "ignored"})
            ck("N3 FP P0-1 경로 속성 단독 (로더 loaded_checkpoint_path 없음) → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_sha256": ckf_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha, succ_=0), "checkpoint": "ignored"})
            ck("N3 FP P0-1 successful_loads=0 (성공 가중치 로드 0건) → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_sha256": ckf_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf, "0" * 64), "checkpoint": "ignored"})
            ck("N3 FP P0-1 verified_read_sha256 불일치 → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_sha256": ckf_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha, kind_="torch_load", failed_=1),
                                                                                           "checkpoint": "ignored"})
            ck("N3 FS P0-1 torch_load + failed_loads=1 → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_sha256": ckf_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha, kind_="load_predict_unit"),
                                                                                           "checkpoint": "ignored"})
            ck("N3 FS P0-1 구형 verified_load_kind='load_predict_unit' 단독 → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_sha256": ckf_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha, cw_="b" * 64),
                                                                                           "checkpoint": "ignored"})
            ck("N3 FS P0-1 checkpoint_weights_sha256 ≠ active_model_weights_sha256 → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_sha256": ckf_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha, wm_=False),
                                                                                           "checkpoint": "ignored"})
            ck("N3 FS P0-1 weights_match=False → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeMutatedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_sha256": ckf_sha,
                                                                                            "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha),
                                                                                            "checkpoint": "ignored"})
            ck("N3 FS P0-1 활성 계산기(calc.predictor) 실시간 파라미터 변조 → 첫 평가 전 즉시 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf, "loaded_checkpoint_sha256": ckf_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha), "checkpoint": "ignored"})
            _, inf_l = make_calc_bound("uma", "cpu")
            ck("P3 Q10/FP/FS 실제 로더가 연 단일 체크포인트 파일 경로/소비 바이트/가중치 지문 + 활성 모델 대조 결박",
               inf_l["checkpoint_sha256"] == ckf_sha and inf_l["checkpoint"]["source"] == "loaded_calc", inf_l)
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "loaded_checkpoint_path": ckf2, "loaded_checkpoint_sha256": ckf2_sha,
                                                                                           "loaded_checkpoint_evidence": _ev_ok(ckf2, ckf2_sha), "checkpoint": "ignored"})
            ck("N3 FJ P0-1 계산기 속성 경로 ≠ 로더 기록 경로 → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, device, d3, vram_cap_mib=None: (_FakeLoadedCalc(), {**base, "task": "omol", "loaded_checkpoint_path": ckf,
                                                                                           "loaded_checkpoint_sha256": ckf_sha, "loaded_checkpoint_evidence": _ev_ok(ckf, ckf_sha),
                                                                                           "checkpoint": [{"path": ckf, "sha256": ckf_sha}]})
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
        ck("N4 탐침 기하가 주 점과 1e-3 Å 다름 → 거부", raises(lambda: v1_load(d, ref_src=d), match="탐침"))
        d = v1copy("v1main")
        edit_in(d, "05_d01p00", lambda L: bump(L, 0.01))
        ck("N4 주 점 데카르트 좌표가 δ 마다 다름 → 거부", raises(lambda: v1_load(d, ref_src=d), match="주 점 데카르트"))
        d = v1copy("v1area")
        edit_man(d, lambda m: m.update(area_A2=m["area_A2"] + 0.01))
        ck("N4 manifest 넓이 ≠ |a × b| → 거부", raises(lambda: v1_load(d, ref_src=d), match="manifest 넓이"))
        d = v1copy("v1kind")
        edit_man(d, lambda m: m["points"][16].update(kind="main"))
        ck("N4 탐침을 주 점으로 적음 (주 16) → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1c0")
        edit_man(d, lambda m: m.update(c0_A=m["c0_A"] + 0.1))
        ck("N4 c ≠ c0 + δ → 거부", raises(lambda: v1_load(d, ref_src=d), match="c ≠ c0 + δ"))
        d = v1copy("v1unit")
        edit_in(d, "02_d00p25", lambda L: [x.replace("ATOMIC_POSITIONS angstrom", "ATOMIC_POSITIONS bohr") for x in L])
        ck("N4 ATOMIC_POSITIONS bohr → 거부", raises(lambda: v1_load(d, ref_src=d), match="ATOMIC_POSITIONS 단위"))
        d = v1copy("v1few")
        edit_in(d, "02_d00p25", lambda L: L[:first_pos(L)] + L[first_pos(L) + 1:])
        ck("N4 좌표 줄 nat 보다 적음 → 거부", raises(lambda: v1_load(d)))
        d = v1copy("v1many")
        edit_in(d, "02_d00p25", lambda L: L[:first_pos(L)] + [L[first_pos(L)]] + L[first_pos(L):])
        ck("N4 좌표 줄 nat 보다 많음 → 거부", raises(lambda: v1_load(d)))
        # Q10 반례: 17 개 입력 전체의 한 원자 좌표를 똑같이 +0.05 Å 이동 + SHA256SUMS 재생성 (넓이 · δ · 탐침 동일) → 정본 대조에서 거부
        d_alt = v1copy("v1shift_all")
        for f_ in sorted(os.listdir(d_alt)):
            if f_.endswith(".in"):
                p_ = os.path.join(d_alt, f_)
                L_ = bump(open(p_, encoding="utf-8").read().splitlines(), 0.05)
                open(p_, "w", encoding="utf-8").write("\n".join(L_) + "\n")
        resum(d_alt)
        ck("N4 Q10 17 개 입력 전체 한 원자 좌표 이동 (동일 넓이 · δ · 자체 SHA256SUMS 일치) → 정본 대조 거부", raises(lambda: v1_load(d_alt)))

        # ── P5 V1 판정 (합성 봉인 · 합성 DFT 곡선 — 숫자는 시험용)
        Wt, lt, A1 = 0.4, 0.9, float(man["area_A2"])
        y = {dl: Wt * (1.0 - (1.0 + dl / lt) * math.exp(-dl / lt)) for dl in G.DELTAS}
        ref_v1_shas, ref_v1_man = stage1_ref_shas()
        ref_main_tags = [p_["tag"] for p_ in ref_v1_man["points"] if p_.get("kind") == "main"]
        uma_ev_ok = {"load_unit": [], "torch_load": ["~/m/uma-s-1p1.pt"], "attr": ["~/m/uma-s-1p1.pt"], "io_ckpt_reads": ["~/m/uma-s-1p1.pt"],
                     "failed_loads": 0, "successful_loads": 1, "verified_load_kind": "torch_load", "verified_read_sha256": "a" * 64,
                     "checkpoint_weights_sha256": "c" * 64, "active_model_weights_sha256": "c" * 64,
                     "weights_match": True, "weight_param_count": 1, "checkpoint_weight_key_count": 1,
                     "missing_checkpoint_key_count": 0, "extra_live_buffer_keys": [],
                     "weight_transform": "state_dict->predictor.weights:single_param(layer.weight)",
                     "pre_eval_weights_verified": True, "pre_eval_active_model_weights_sha256": "c" * 64,
                     "pre_seal_weights_verified": True, "pre_seal_active_model_weights_sha256": "c" * 64,
                     "aux_package_loads": [{"relpath": r_, "sha256": U._UMA_AUX_PKG_SHA256[r_], "count": c_}      # 2.21.0 실측 꼴 (Jd ×2 · wigner ×1)
                                           for r_, c_ in zip(U._UMA_AUX_PKG_RELPATHS, (2, 1))]}
        uma_calc_ok = {"calc": "uma", "model": "uma-s-1p1", "task": "omat", "inference_settings": "default", "fairchem.core": U._UMA_PROVEN_FAIRCHEM_VERSION,
                       "checkpoint": {"path": "~/m/uma-s-1p1.pt", "sha256": "a" * 64, "source": "loaded_calc"},
                       "checkpoint_sha256": "a" * 64, "loaded_checkpoint_sha256": "a" * 64, "loaded_checkpoint_evidence": uma_ev_ok}
        # GM P2-c · P2-d: 시험용 원장 (기준_체크포인트.sha256 = 합성 체크포인트 'a'×64) — v1-judge · v1-run (uma) 이 이 값과 대조한다 (끝의 finally 가 되돌린다)
        led_ok = os.path.join(T, "ledger_ok.json")
        json.dump({"기준_체크포인트": {"sha256": "a" * 64, "bytes": 1}}, open(led_ok, "w", encoding="utf-8"), ensure_ascii=False)
        CKPT_LEDGER = led_ok
        sv = {"schema": V1_SCHEMA, "driver_sha256": "d" * 64, "area_A2": A1, "inputs_sha256": dict(ref_v1_shas), "calc": uma_calc_ok,
              "points": [{"tag": tg_, "delta_A": dl, "in_sha256": ref_v1_shas[tg_ + ".in"], "E_eV": -100.0 + y[dl] * A1 / JM2} for tg_, dl in zip(ref_main_tags, G.DELTAS)]}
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
        sp_ljc = os.path.join(T, "sealed_lj_with_ckpt.json")
        h_ljc = _seal(sp_ljc, {**sv, "calc": {**uma_calc_ok, "calc": "lj"}})
        ck("N5 가짜 계산기 (calc=lj · 체크포인트 형식은 맞춤) 봉인 → 거부", raises(lambda: v1_judge(sp_ljc, h_ljc, cp, rp_, quiet=True)))
        # Q10 v1-judge 음례: 다른 기하 (좌표 이동 입력 17 개) 봉인은 allow_mock=True 여도 거부 · 다중 체크포인트 목록도 거부
        alt_shas = {**ref_v1_shas, "01_d00p00.in": _sha(os.path.join(d_alt, "01_d00p00.in"))}
        sp_alt = os.path.join(T, "sealed_alt_geom.json")
        h_alt = _seal(sp_alt, {**sv, "inputs_sha256": alt_shas})
        ck("N5 Q10 v1-judge: 한 원자 좌표 이동 입력 sha256 봉인 → 거부 (allow_mock=True 포함)",
           raises(lambda: v1_judge(sp_alt, h_alt, cp, rp_, allow_mock=True, quiet=True))
           and raises(lambda: v1_judge(sp_alt, h_alt, cp, rp_, quiet=True)))
        sp_mck = os.path.join(T, "sealed_multickpt.json")
        h_mck = _seal(sp_mck, {**sv, "calc": {**uma_calc_ok, "checkpoint": [{"path": "a.pt", "sha256": "a" * 64}, {"path": "b.pt", "sha256": "b" * 64}]}})
        ck("N5 Q10 v1-judge: 다중 체크포인트 목록 UMA 봉인 → 거부", raises(lambda: v1_judge(sp_mck, h_mck, cp, rp_, quiet=True)))
        # FJ P0-1 / P1-4 음례: loaded_calc 출처 없는 체크포인트 · 이동 입력 --v1_src 우회 · 점별 in_sha256 모순
        sp_nosrc = os.path.join(T, "sealed_nosrc.json")
        h_nosrc = _seal(sp_nosrc, {**sv, "calc": {**uma_calc_ok, "checkpoint": {"path": "~/m/uma-s-1p1.pt", "sha256": "a" * 64}}})
        ck("N5 FJ P0-1 v1-judge: source≠'loaded_calc' 체크포인트 봉인 → 거부", raises(lambda: v1_judge(sp_nosrc, h_nosrc, cp, rp_, quiet=True)))
        alt_full_shas = {"SHA256SUMS": _sha(os.path.join(d_alt, "SHA256SUMS")), "manifest.json": _sha(os.path.join(d_alt, "manifest.json")),
                         **{f_: _sha(os.path.join(d_alt, f_)) for f_ in sorted(os.listdir(d_alt)) if f_.endswith(".in")}}
        sv_alt2 = {**sv, "inputs_sha256": alt_full_shas, "points": [{**p_, "in_sha256": alt_full_shas[p_["tag"] + ".in"]} for p_ in sv["points"]]}
        sp_alt2 = os.path.join(T, "sealed_alt_full.json")
        h_alt2 = _seal(sp_alt2, sv_alt2)
        ck("N5 FJ P1-4 v1-judge: 이동 입력을 --v1_src 로 넘겨도 고정 정본 핀으로 거부",
           raises(lambda: v1_judge(sp_alt2, h_alt2, cp, rp_, v1_src=d_alt, quiet=True)))
        d_alt_man = v1copy("v1alt_man")
        open(os.path.join(d_alt_man, "manifest.json"), "a", encoding="utf-8").write("\n")
        ck("N5 FJ P1-4 stage1_ref_shas: 17 개 .in 은 같고 manifest.json 만 다른 외부 ref_src → 고정 정본 핀으로 거부",
           raises(lambda: stage1_ref_shas(d_alt_man)))
        sv_badpt = {**sv, "points": [({**p_, "in_sha256": "0" * 64} if idx_ == 3 else p_) for idx_, p_ in enumerate(sv["points"])]}
        sp_badpt = os.path.join(T, "sealed_badpt_sha.json")
        h_badpt = _seal(sp_badpt, sv_badpt)
        ck("N5 FJ P1-4 v1-judge: 정본 manifest 인데 점별 in_sha256 변조 → 거부",
           raises(lambda: v1_judge(sp_badpt, h_badpt, cp, rp_, quiet=True)))
        # FP P0-1 v1-judge 음례: 소비 바이트 로드 증명 누락 · successful_loads=0 · 잘못된 로드 종류 · 검증 sha 불일치 거부
        sp_noev = os.path.join(T, "sealed_noev.json")
        h_noev = _seal(sp_noev, {**sv, "calc": {k_: v_ for k_, v_ in uma_calc_ok.items() if k_ != "loaded_checkpoint_evidence"}})
        ck("N5 FP P0-1 v1-judge: loaded_checkpoint_evidence 누락 봉인 → 거부", raises(lambda: v1_judge(sp_noev, h_noev, cp, rp_, quiet=True)))
        sp_zload = os.path.join(T, "sealed_zload.json")
        h_zload = _seal(sp_zload, {**sv, "calc": {**uma_calc_ok, "loaded_checkpoint_evidence": {**uma_ev_ok, "successful_loads": 0}}})
        ck("N5 FP P0-1 v1-judge: successful_loads=0 봉인 → 거부", raises(lambda: v1_judge(sp_zload, h_zload, cp, rp_, quiet=True)))
        sp_bkind = os.path.join(T, "sealed_bkind.json")
        h_bkind = _seal(sp_bkind, {**sv, "calc": {**uma_calc_ok, "loaded_checkpoint_evidence": {**uma_ev_ok, "verified_load_kind": "attr_only"}}})
        ck("N5 FP P0-1 v1-judge: 허용되지 않은 verified_load_kind 봉인 → 거부", raises(lambda: v1_judge(sp_bkind, h_bkind, cp, rp_, quiet=True)))
        sp_bvsha = os.path.join(T, "sealed_bvsha.json")
        h_bvsha = _seal(sp_bvsha, {**sv, "calc": {**uma_calc_ok, "loaded_checkpoint_evidence": {**uma_ev_ok, "verified_read_sha256": "b" * 64}}})
        ck("N5 FP P0-1 v1-judge: verified_read_sha256 불일치 봉인 → 거부", raises(lambda: v1_judge(sp_bvsha, h_bvsha, cp, rp_, quiet=True)))
        # ── GM P2-c (Codex B/judge.json): calc 의 체크포인트 칸 셋을 원장과 직접 · 같은 키 두 번 거부 · 최상위 driver_sha256 · 원장 자체 (못 읽음 · 중복 키 · 꼴)
        cp_gm, rp_gm = mk_dft(0.03, tag="gm")
        ck_9 = "9" * 64
        calc_9 = {**uma_calc_ok, "checkpoint": {**uma_calc_ok["checkpoint"], "sha256": ck_9}, "checkpoint_sha256": ck_9, "loaded_checkpoint_sha256": ck_9,
                  "loaded_checkpoint_evidence": {**uma_ev_ok, "verified_read_sha256": ck_9}}
        sp_gm = os.path.join(T, "sealed_gm_ann.json")
        h_gm = _seal(sp_gm, {**sv, "calc": calc_9, "annotation": {"checkpoint_sha256": "a" * 64}})
        ck("N5 GM P2-c v1-judge: calc 칸 셋은 서로 같지만 원장과 다르고 원장 값은 annotation 에만 → 거부",
           raises(lambda: v1_judge(sp_gm, h_gm, cp_gm, rp_gm, quiet=True), match="≠ 원장 기준_체크포인트"))
        led_9 = os.path.join(T, "ledger_9.json")
        json.dump({"기준_체크포인트": {"sha256": ck_9}}, open(led_9, "w", encoding="utf-8"))
        CKPT_LEDGER = led_9
        ck("N5 GM P2-c v1-judge: 원장이 다른 체크포인트 (봉인 칸 셋 = 'a'×64) → 거부", raises(lambda: v1_judge(sp_, hs, cp_gm, rp_gm, quiet=True), match="≠ 원장"))
        for led_tag_, led_txt_, led_m_ in (("중복 키", '{"기준_체크포인트": {"sha256": "%s"}, "기준_체크포인트": {"sha256": "%s"}}' % (ck_9, "a" * 64), "원장을 못 읽었다"),
                                           ("깨진 JSON", '{"기준_체크포인트": ', "원장을 못 읽었다"),
                                           ("sha256 꼴 아님 (대문자 — 까닭이 '꼴' 로 찍힌다)", '{"기준_체크포인트": {"sha256": "A%s"}}' % ("a" * 63), "64 자리 16 진수가 아니다")):
            open(led_9, "w", encoding="utf-8").write(led_txt_)
            ck(f"N5 GM P2-c 원장 {led_tag_} → v1-judge 거부", raises(lambda: v1_judge(sp_, hs, cp_gm, rp_gm, quiet=True), match=led_m_))
        CKPT_LEDGER = os.path.join(T, "ledger_없음.json")
        ck("N5 GM P2-c 원장 파일 없음 → v1-judge 거부", raises(lambda: v1_judge(sp_, hs, cp_gm, rp_gm, quiet=True), match="원장을 못 읽었다"))
        CKPT_LEDGER = led_ok
        ck("P5 GM P2-c 원장 = 봉인 칸 셋 → 통과 (시험용 원장)", v1_judge(sp_, hs, cp_gm, rp_gm, quiet=True)["V1_pass"])
        sp_dup = os.path.join(T, "sealed_gm_dup.json")
        txt_dup = json.dumps({**sv, "calc": uma_calc_ok}, ensure_ascii=False).replace('"calc": {', '"calc": {"checkpoint_sha256": "%s", ' % ck_9, 1)
        open(sp_dup, "w", encoding="utf-8").write(txt_dup)
        h_dup = _sha(sp_dup)
        open(sp_dup + ".sha256", "w").write(f"{h_dup}  {os.path.basename(sp_dup)}\n")
        ck("N5 GM P2-c v1-judge: calc 에 checkpoint_sha256 키 둘 (앞 = 딴 값 · 뒤 = 원장 — json 은 뒤를 읽는다) → 거부",
           json.loads(txt_dup)["calc"]["checkpoint_sha256"] == "a" * 64 and raises(lambda: v1_judge(sp_dup, h_dup, cp_gm, rp_gm, quiet=True), match="같은 키"))
        sp_nock = os.path.join(T, "sealed_gm_nock.json")
        h_nock = _seal(sp_nock, {**sv, "calc": {k_: v_ for k_, v_ in uma_calc_ok.items() if k_ != "checkpoint_sha256"}})
        ck("N5 GM P2-c v1-judge: calc.checkpoint_sha256 없음 → 거부 (원장 대조 칸)", raises(lambda: v1_judge(sp_nock, h_nock, cp_gm, rp_gm, quiet=True), match="원장"))
        sp_nodrv = os.path.join(T, "sealed_gm_nodrv.json")
        h_nodrv = _seal(sp_nodrv, {**{k_: v_ for k_, v_ in sv.items() if k_ != "driver_sha256"}, "annotation": {"driver_sha256": "d" * 64}})
        ck("N5 GM P2-c v1-judge: 최상위 driver_sha256 없음 (annotation 에만) → 거부",
           raises(lambda: v1_judge(sp_nodrv, h_nodrv, cp_gm, rp_gm, quiet=True), match="최상위 driver_sha256"))
        # ── GP-B (Codex GN P2-6 · B/judge.json driver_mismatch · uncommitted_ledger): 판정 블록이 넘기는 실행 당시 핀 — --driver_sha256 (실행 판 PIN_CODE 의 드라이버) ·
        #   --ckpt_sha256 (실행 판의 원장 blob) · 꼴만 보던 드라이버 · 작업 파일 원장만 보던 체크포인트를 그 값과 맞댄다
        ck("P5 GP-B v1-judge --driver_sha256 = 봉인 최상위 driver_sha256 · --ckpt_sha256 = 작업 파일 원장 = 봉인 칸 셋 → 통과",
           v1_judge(sp_, hs, cp_gm, rp_gm, quiet=True, want_driver_sha="d" * 64, want_ckpt_sha="a" * 64)["V1_pass"])
        ck("N5 GP-B v1-judge --driver_sha256 ≠ 봉인 최상위 driver_sha256 (꼴은 맞음 — 드라이버 · node.txt 를 같이 바꾼 회수본 꼴) → 거부",
           raises(lambda: v1_judge(sp_, hs, cp_gm, rp_gm, quiet=True, want_driver_sha="1" * 64), match="실행 당시 드라이버 핀"))
        ck("N5 GP-B v1-judge --driver_sha256 꼴 아님 (대문자) → 거부 (읽기 전)",
           raises(lambda: v1_judge(sp_, hs, cp_gm, rp_gm, quiet=True, want_driver_sha="D" * 64), match="--driver_sha256 값이 64 자리"))
        ck("N5 GP-B v1-judge --ckpt_sha256 ≠ 작업 파일 원장 (봉인 칸 셋 = 작업 파일 원장 — 미커밋 원장 + 맞춘 봉인 꼴) → 거부",
           raises(lambda: v1_judge(sp_, hs, cp_gm, rp_gm, quiet=True, want_ckpt_sha="9" * 64), match="작업 파일 원장 기준_체크포인트"))
        ck("N5 GP-B v1-judge --ckpt_sha256 꼴 아님 (63 자) → 거부 (읽기 전)",
           raises(lambda: v1_judge(sp_, hs, cp_gm, rp_gm, quiet=True, want_ckpt_sha="a" * 63), match="--ckpt_sha256 값이 64 자리"))
        # FP P1-5 v1-judge: 빈 .sha256 · DFT 기록 누락 · 손상 JSON · 비UTF-8 등 모든 예외에서 기존 통과 --json 무효화
        g_stale = os.path.join(T, "v1_stale_gate.json")
        sp_st = os.path.join(T, "sealed_stale_test.json")
        hs_st = _seal(sp_st, sv)
        for cname_, setup_fn_ in (
            ("empty_sidecar", lambda: (open(sp_st + ".sha256", "wb").write(b""), rp_, cp)),
            ("missing_dft_result", lambda: (None, os.path.join(T, "no_such_dft_result.json"), cp)),
            ("corrupt_dft_result", lambda: (open(os.path.join(T, "bad_res.json"), "wb").write(b"{"), os.path.join(T, "bad_res.json"), cp)),
            ("bad_utf8_dft_result", lambda: (open(os.path.join(T, "bin_res.json"), "wb").write(b"\xff\xfe"), os.path.join(T, "bin_res.json"), cp)),
            ("missing_dft_csv", lambda: (None, rp_, os.path.join(T, "no_such_dft.csv"))),
        ):
            open(sp_st + ".sha256", "w", encoding="utf-8").write(f"{hs_st}  sealed_stale_test.json\n")
            v1_judge(sp_st, hs_st, cp, rp_, out_json=g_stale, quiet=True)
            assert os.path.isfile(g_stale)
            _, rp_use, cp_use = setup_fn_()
            ck(f"N5 FP P1-5 v1-judge ({cname_}) → Refuse · 기존 통과 gate JSON 삭제",
               raises(lambda: v1_judge(sp_st, hs_st, cp_use, rp_use, out_json=g_stale, quiet=True))
               and not os.path.exists(g_stale))
        # FS P0-1 v1-judge 음례: 구형/약한 증거 (가중치 지문 누락 · 불일치 · weights_match=False · failed_loads=1 · 구형 kind) 거부
        legacy_ev = {k_: v_ for k_, v_ in uma_ev_ok.items() if k_ not in ("checkpoint_weights_sha256", "active_model_weights_sha256", "weights_match", "weight_param_count", "weight_transform")}
        for fs_tag_, fs_ev_ in (
            ("legacy_r4_no_weights", legacy_ev),
            ("weights_sha_mismatch", {**uma_ev_ok, "active_model_weights_sha256": "d" * 64}),
            ("weights_match_false", {**uma_ev_ok, "weights_match": False}),
            ("weight_param_count_zero", {**uma_ev_ok, "weight_param_count": 0}),
            ("failed_loads_nonzero", {**uma_ev_ok, "failed_loads": 1}),
            ("legacy_kind_load_unit", {**uma_ev_ok, "verified_load_kind": "load_predict_unit"}),
            ("legacy_kind_io_bound", {**uma_ev_ok, "verified_load_kind": "io_read_bound"}),
            ("empty_weight_transform", {**uma_ev_ok, "weight_transform": ""}),
        ):
            sp_fs = os.path.join(T, f"sealed_fs_{fs_tag_}.json")
            h_fs = _seal(sp_fs, {**sv, "calc": {**uma_calc_ok, "loaded_checkpoint_evidence": fs_ev_}})
            ck(f"N5 FS P0-1 v1-judge ({fs_tag_}) → 거부", raises(lambda: v1_judge(sp_fs, h_fs, cp, rp_, quiet=True)))
        # FS P1 v1-judge 음례: --json 이 --sealed / .sha256 / 기준 입력을 가리키면 삭제·덮어쓰기 없이 거부
        alias_dir = os.path.join(T, "fs_alias_sub")
        os.makedirs(alias_dir, exist_ok=True)
        sp_al = os.path.join(alias_dir, "sealed_alias.json")
        h_al = _seal(sp_al, sv)
        same_al = os.path.join(alias_dir, "..", "fs_alias_sub", "sealed_alias.json")
        ck("N5 FS P1 v1-judge (--json == --sealed · 잘못된 sha) → 거부 · 원본 봉인 삭제 안 함",
           raises(lambda: v1_judge(sp_al, "0" * 64, cp, rp_, out_json=same_al, quiet=True))
           and os.path.isfile(sp_al) and _sha(sp_al) == h_al)
        ck("N5 FS P1 v1-judge (--json == --sealed · 정상 sha) → 거부 · 원본 봉인 덮어쓰기 안 함",
           raises(lambda: v1_judge(sp_al, h_al, cp, rp_, out_json=same_al, quiet=True))
           and os.path.isfile(sp_al) and _sha(sp_al) == h_al and "V1_pass" not in open(sp_al, encoding="utf-8").read())
        ck("N5 FS P1 v1-judge (--json == --sealed.sha256) → 거부 · 옆 파일 보존",
           raises(lambda: v1_judge(sp_al, h_al, cp, rp_, out_json=sp_al + ".sha256", quiet=True))
           and os.path.isfile(sp_al + ".sha256") and open(sp_al + ".sha256", encoding="utf-8").read().startswith(h_al))
        ck("N5 FS P1 v1-judge (--json == --dft_result) → 거부 · 기준 결과 보존",
           raises(lambda: v1_judge(sp_al, h_al, cp, rp_, out_json=rp_, quiet=True))
           and os.path.isfile(rp_) and "V1_pass" not in open(rp_, encoding="utf-8").read())
        # FS P2 v1-judge 음례: 기준 면적 문자열 "NaN" · float('nan') · inf · 음수 · 봉인 면적 NaN/음수 거부
        for aname_, aval_ in (("str_nan", "NaN"), ("float_nan", float("nan")), ("float_inf", float("inf")), ("neg", -1.0), ("zero", 0.0)):
            cp_a, rp_a = mk_dft(0.03, area=aval_, tag=f"fsa_{aname_}")
            ck(f"N5 FS P2 v1-judge 기준 면적 ({aname_}) → 거부", raises(lambda: v1_judge(sp_al, h_al, cp_a, rp_a, quiet=True)))
        sp_bad_a = os.path.join(T, "sealed_bad_area.json")
        h_bad_a = _seal(sp_bad_a, {**sv, "area_A2": "NaN"})
        ck("N5 FS P2 v1-judge 봉인 면적 문자열 'NaN' → 거부", raises(lambda: v1_judge(sp_bad_a, h_bad_a, cp, rp_, quiet=True)))
        # FS P2 CLI: --sha256 값 누락 (argparse SystemExit) 시 비충돌 옛 --json 정리 · 충돌 --json 원본 보존
        g_cli = os.path.join(T, "fs_cli_stale.json")
        v1_judge(sp_al, h_al, cp, rp_, out_json=g_cli, quiet=True)
        assert os.path.isfile(g_cli)
        old_argv_fs = sys.argv
        try:
            sys.argv = ["gb_theta_uma.py", "v1-judge", "--sealed", sp_al, "--json", g_cli, "--sha256", "--dft_csv", cp, "--dft_result", rp_]
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                try:
                    globals()["main"]()
                    rc_mval = 0
                except SystemExit as _se_fs:
                    rc_mval = _se_fs.code
            ck("N5 FS P2 CLI --sha256 값 누락 → 종료 2 · 비충돌 옛 --json 삭제", rc_mval == 2 and not os.path.exists(g_cli), rc_mval)
            sys.argv = ["gb_theta_uma.py", "v1-judge", "--sealed", sp_al, "--json", same_al, "--sha256", "--dft_csv", cp, "--dft_result", rp_]
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                try:
                    globals()["main"]()
                    rc_mval2 = 0
                except SystemExit as _se_fs2:
                    rc_mval2 = _se_fs2.code
            ck("N5 FS P1/P2 CLI --sha256 값 누락 + --json==--sealed → 종료 2 · 원본 봉인 보존",
               rc_mval2 == 2 and os.path.isfile(sp_al) and _sha(sp_al) == h_al, rc_mval2)
            # FV P1-2: 축약형 거부 (allow_abbrev=False) · 중복 옵션 거부 · 모호한 오류 시 원본 보존
            def _run_cli_rc(argv_list):
                sys.argv = ["gb_theta_uma.py"] + list(argv_list)
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    try:
                        return globals()["main"]()
                    except SystemExit as _se_fv:
                        return _se_fv.code
            g_fv = os.path.join(T, "fv_cli_gate.json")
            v1_judge(sp_al, h_al, cp, rp_, out_json=g_fv, quiet=True)
            g_fv_sha = _sha(g_fv)
            rc_ab = _run_cli_rc(["v1-judge", "--seal", sp_al, "--jso", g_fv, "--sha256", h_al, "--dft_csv", cp, "--dft_result", rp_])
            ck("N5 FV P1-2 축약 옵션 (--seal/--jso) 거부 (allow_abbrev=False · 종료 2)", rc_ab == 2 and os.path.isfile(sp_al) and _sha(sp_al) == h_al, rc_ab)
            rc_abs = _run_cli_rc(["v1-judge", "--seal", sp_al, "--json", sp_al, "--sha256", "--dft_csv", cp, "--dft_result", rp_])
            ck("N5 FV P1-2 축약 --seal + --json==--sealed 파싱 오류 → 종료 2 · 원본 봉인 보존", rc_abs == 2 and os.path.isfile(sp_al) and _sha(sp_al) == h_al, rc_abs)
            rc_abj = _run_cli_rc(["v1-judge", "--sealed", sp_al, "--jso", g_fv, "--sha256", "--dft_csv", cp, "--dft_result", rp_])
            ck("N5 FV P1-2 축약 --jso 파싱 오류 → 종료 2 · 원본 보존", rc_abj == 2 and os.path.isfile(sp_al) and _sha(sp_al) == h_al, rc_abj)
            rc_dups = _run_cli_rc(["v1-judge", "--sealed", sp_al, "--sealed", os.path.join(T, "missing_fv.json"), "--json", sp_al, "--sha256", h_al, "--dft_csv", cp, "--dft_result", rp_])
            ck("N5 FV P1-2 중복 --sealed + --json==첫 원본 → 종료 2 · 원본 봉인 보존", rc_dups == 2 and os.path.isfile(sp_al) and _sha(sp_al) == h_al, rc_dups)
            g_fv2 = os.path.join(T, "fv_cli_gate2.json")
            open(g_fv2, "w", encoding="utf-8").write("{}\n")
            rc_dupj = _run_cli_rc(["v1-judge", "--sealed", sp_al, "--json", g_fv, "--json", g_fv2, "--sha256", h_al, "--dft_csv", cp, "--dft_result", rp_])
            ck("N5 FV P1-2 중복 --json → 종료 2 · 모호한 출력 둘 다 미삭제",
               rc_dupj == 2 and os.path.isfile(g_fv) and _sha(g_fv) == g_fv_sha and os.path.isfile(g_fv2), rc_dupj)
            # GP-B (GN P2-6) CLI: --driver_sha256 · --ckpt_sha256 이 v1_judge 로 간다 (다르면 종료 2 · 같으면 판정 · 두 번이면 종료 2)
            cli_base = ["v1-judge", "--sealed", sp_al, "--sha256", h_al, "--dft_csv", cp, "--dft_result", rp_]
            rc_gpd = _run_cli_rc(cli_base + ["--driver_sha256", "1" * 64])
            rc_gpc = _run_cli_rc(cli_base + ["--ckpt_sha256", "9" * 64])
            rc_gpok = _run_cli_rc(cli_base + ["--driver_sha256", "d" * 64, "--ckpt_sha256", "a" * 64])
            rc_gpdd = _run_cli_rc(cli_base + ["--driver_sha256", "1" * 64, "--driver_sha256", "d" * 64])   # 뒤 값 = 맞는 핀 — 두 번 받으면 뒤가 이겨 통과할 꼴
            ck("N5 GP-B CLI --driver_sha256 ≠ 봉인 → 종료 2 · --ckpt_sha256 ≠ 원장 → 종료 2 · 같은 둘 → 판정 (0 · 1) · --driver_sha256 두 번 → 종료 2",
               (rc_gpd, rc_gpc, rc_gpdd) == (2, 2, 2) and rc_gpok in (0, 1), (rc_gpd, rc_gpc, rc_gpok, rc_gpdd))
        finally:
            sys.argv = old_argv_fs
        # FV P0-1 & P2: 구형 부분집합 변환 · 미등록 변환 · single_param 개수 2 · pre_eval/pre_seal 누락 거부
        for fv_tag_, fv_ev_ in (
            ("legacy_named_params", {**uma_ev_ok, "weight_transform": "state_dict->module.named_parameters:exact(strip=module.,_orig_mod.)_all_named_parameters"}),
            ("unknown_transform", {**uma_ev_ok, "weight_transform": "not-a-real-transform"}),
            ("single_count_two", {**uma_ev_ok, "weight_param_count": 2, "checkpoint_weight_key_count": 2}),
            ("missing_ckpt_cnt", {k_: v_ for k_, v_ in uma_ev_ok.items() if k_ != "checkpoint_weight_key_count"}),
            ("nonzero_missing_keys", {**uma_ev_ok, "missing_checkpoint_key_count": 1}),
            ("missing_pre_eval", {k_: v_ for k_, v_ in uma_ev_ok.items() if k_ != "pre_eval_weights_verified"}),
            ("missing_pre_seal", {k_: v_ for k_, v_ in uma_ev_ok.items() if k_ != "pre_seal_weights_verified"}),
            ("pre_seal_sha_mismatch", {**uma_ev_ok, "pre_seal_active_model_weights_sha256": "d" * 64}),
        ):
            sp_fv = os.path.join(T, f"sealed_fv_{fv_tag_}.json")
            h_fv = _seal(sp_fv, {**sv, "calc": {**uma_calc_ok, "loaded_checkpoint_evidence": fv_ev_}})
            ck(f"N5 FV P0-1/P2 v1-judge ({fv_tag_}) → 거부", raises(lambda: v1_judge(sp_fv, h_fv, cp, rp_, quiet=True)))
        # GL R14 (agy B-P2-3): 봉인의 fairchem 판 · 보조 파일 핀을 판정이 오프라인으로 다시 (실행 때 결박이 본 것을 그대로 믿지 않는다)
        aux_ok_ = uma_ev_ok["aux_package_loads"]
        for r14_tag_, r14_calc_ in (
            ("fairchem_2_20_0", {**uma_calc_ok, "fairchem.core": "2.20.0"}),
            ("fairchem_missing", {k_: v_ for k_, v_ in uma_calc_ok.items() if k_ != "fairchem.core"}),
            ("aux_sha_zero", [dict(aux_ok_[0], sha256="0" * 64), aux_ok_[1]]),
            ("aux_empty", []),
            ("aux_key_missing", None),
            ("aux_one_only", [aux_ok_[0]]),
            ("aux_dup", [aux_ok_[0], dict(aux_ok_[0])]),
            ("aux_three", [aux_ok_[0], aux_ok_[1], dict(aux_ok_[1])]),
            ("aux_count_zero", [dict(aux_ok_[0], count=0), aux_ok_[1]]),
            ("aux_count_bool", [dict(aux_ok_[0], count=True), aux_ok_[1]]),
            ("aux_extra_field", [dict(aux_ok_[0], note="x"), aux_ok_[1]]),
            ("aux_wrong_rel", [dict(aux_ok_[0], relpath="models/uma/other.pt"), aux_ok_[1]]),
            ("aux_not_list", {a_["relpath"]: a_ for a_ in aux_ok_}),
        ):
            if isinstance(r14_calc_, dict) and "calc" in r14_calc_:
                r14_c = r14_calc_
            elif r14_calc_ is None:
                r14_c = {**uma_calc_ok, "loaded_checkpoint_evidence": {k_: v_ for k_, v_ in uma_ev_ok.items() if k_ != "aux_package_loads"}}
            else:
                r14_c = {**uma_calc_ok, "loaded_checkpoint_evidence": {**uma_ev_ok, "aux_package_loads": r14_calc_}}
            sp_r14 = os.path.join(T, f"sealed_r14_{r14_tag_}.json")
            h_r14 = _seal(sp_r14, {**sv, "calc": r14_c})
            ck(f"N5 GL R14 v1-judge ({r14_tag_}) → 거부", raises(lambda: v1_judge(sp_r14, h_r14, cp, rp_, quiet=True)))
        sp_r14ok = os.path.join(T, "sealed_r14_aux_order.json")
        h_r14ok = _seal(sp_r14ok, {**sv, "calc": {**uma_calc_ok, "loaded_checkpoint_evidence": {**uma_ev_ok, "aux_package_loads": aux_ok_[::-1]}}})
        ck("P5 GL R14 v1-judge 보조 두 파일 순서만 바뀜 → 통과 (집합으로 본다)", v1_judge(sp_r14ok, h_r14ok, cp, rp_, quiet=True)["V1_pass"])
        # GL R11 (Codex B7): kgy --check 결박 탐침의 판정 — v1-judge 와 같은 잣대 (fairchem 판 · 보조 핀) + 체크포인트 = 원장 · weights_match
        ok_b, lines_b = v1_bind_probe_report(uma_calc_ok, "a" * 64)
        ck("P5 GL R11 결박 탐침 보고 → 통과 · 줄 넷 (ckpt · fairchem · weights_match · aux) · 문제 0",
           ok_b and lines_b == [f"bind_ckpt={'a' * 64}", f"bind_fairchem={U._UMA_PROVEN_FAIRCHEM_VERSION}", "bind_weights_match=True",
                                "bind_aux=Jd.pt ×2 b4059c45… · wigner_d_coefficients.pt ×1 f431b4f9…"])
        for b_tag_, b_info_, b_want_ in (
            ("ckpt_other", uma_calc_ok, "b" * 64),
            ("ckpt_missing", {k_: v_ for k_, v_ in uma_calc_ok.items() if k_ != "checkpoint_sha256"}, None),
            ("fairchem_2_20_0", {**uma_calc_ok, "fairchem.core": "2.20.0"}, "a" * 64),
            ("weights_false", {**uma_calc_ok, "loaded_checkpoint_evidence": {**uma_ev_ok, "weights_match": False}}, "a" * 64),
            ("weights_str_true", {**uma_calc_ok, "loaded_checkpoint_evidence": {**uma_ev_ok, "weights_match": "True"}}, "a" * 64),
            ("aux_one_only", {**uma_calc_ok, "loaded_checkpoint_evidence": {**uma_ev_ok, "aux_package_loads": [aux_ok_[0]]}}, "a" * 64),
            ("aux_sha_zero", {**uma_calc_ok, "loaded_checkpoint_evidence": {**uma_ev_ok, "aux_package_loads": [dict(aux_ok_[0], sha256="0" * 64), aux_ok_[1]]}}, "a" * 64),
            ("ev_missing", {k_: v_ for k_, v_ in uma_calc_ok.items() if k_ != "loaded_checkpoint_evidence"}, "a" * 64),
            ("info_not_dict", None, "a" * 64),
        ):
            ok_n, lines_n = v1_bind_probe_report(b_info_, b_want_)
            ck(f"N5 GL R11 결박 탐침 보고 ({b_tag_}) → 못 넘음 (bind_problem 줄)", (not ok_n) and any(l_.startswith("bind_problem=") for l_ in lines_n))
        ok_nl, lines_nl = v1_bind_probe_report({**uma_calc_ok, "fairchem.core": "2.21.0\nbind_problem=\x1b[0m"}, "a" * 64)
        ck("N5 GL R11 결박 탐침 보고 — 값 속 줄바꿈 · 제어 문자는 한 줄로 (줄 위조 없음 · 판 다름으로 못 넘음)",
           (not ok_nl) and all(("\n" not in l_) and ("\x1b" not in l_) for l_ in lines_nl) and sum(1 for l_ in lines_nl if l_.startswith("bind_problem=")) == 1)
        # FV P0-1 양성: full state_dict + live_runtime_buffers 봉인 허용
        ev_buf_ok = {**uma_ev_ok, "weight_param_count": 2, "checkpoint_weight_key_count": 2,
                     "extra_live_buffer_keys": ["runtime_buf"],
                     "weight_transform": "state_dict->module.state_dict:exact(strip=module.,_orig_mod.)+live_runtime_buffers"}
        sp_buf = os.path.join(T, "sealed_fv_buf_ok.json")
        h_buf = _seal(sp_buf, {**sv, "calc": {**uma_calc_ok, "loaded_checkpoint_evidence": ev_buf_ok}})
        ck("P5 FV P0-1 full state_dict + live_runtime_buffers 봉인 → 통과", v1_judge(sp_buf, h_buf, cp, rp_, quiet=True)["V1_pass"])
        # FV P1-1: --sealed <gate>.tmp --json <gate>, <gate>.tmp 심볼릭/하드링크, 심볼릭 봉인의 실제 .sha256 보호
        g_tmp_out = os.path.join(T, "fv_tmp_gate.json")
        s_tmp_in = g_tmp_out + ".tmp"
        shutil.copyfile(sp_al, s_tmp_in)
        shutil.copyfile(sp_al + ".sha256", s_tmp_in + ".sha256")
        t_tmp = v1_judge(s_tmp_in, h_al, cp, rp_, out_json=g_tmp_out, quiet=True)
        ck("P5 FV P1-1 --sealed <gate>.tmp --json <gate> → 통과 · 봉인 사본 (<gate>.tmp) 보존",
           t_tmp["V1_pass"] and os.path.isfile(s_tmp_in) and _sha(s_tmp_in) == h_al)
        g_lnk_out = os.path.join(T, "fv_lnk_gate.json")
        lnk_tmp = g_lnk_out + ".tmp"
        os.symlink(sp_al, lnk_tmp)
        t_lnk = v1_judge(sp_al, h_al, cp, rp_, out_json=g_lnk_out, quiet=True)
        ck("P5 FV P1-1 기존 <gate>.tmp 심볼릭 링크 → 원본 봉인 덮어쓰기 없음",
           t_lnk["V1_pass"] and os.path.isfile(sp_al) and _sha(sp_al) == h_al and os.path.islink(lnk_tmp))
        alt_sym = os.path.join(T, "fv_alias_seal.json")
        os.symlink(sp_al, alt_sym)
        ck("N5 FV P1-1 심볼릭 --sealed 의 실제 옆 파일 (.sha256) 을 --json 으로 지정 → 거부 · 원본 보존",
           raises(lambda: v1_judge(alt_sym, h_al, cp, rp_, out_json=sp_al + ".sha256", quiet=True))
           and os.path.isfile(sp_al + ".sha256") and open(sp_al + ".sha256", encoding="utf-8").read().startswith(h_al))
        # FV P0-1 v1_run 봉인 직전 재검증: 첫 평가 중 활성 모델 파라미터 변조 시 봉인 거부
        orig_mcb_fv = make_calc_bound
        orig_sp_fv = U.single_points
        try:
            import types as _fv_types
            fv_w1 = np.asarray([0.0], dtype=np.float32)
            fv_w2 = np.asarray([3.0], dtype=np.float32)
            class _FvLateMod:
                def __init__(self):
                    self.a = fv_w1.copy()
                    self.b = fv_w2.copy()
                def state_dict(self):
                    return {"head_a.weight": self.a, "head_b.weight": self.b}
                def named_parameters(self, remove_duplicate=True):
                    yield "head_a.weight", self.a
                    yield "head_b.weight", self.b
            fv_mod = _FvLateMod()
            fv_calc = _fv_types.SimpleNamespace(predictor=_fv_types.SimpleNamespace(model=fv_mod))
            fv_dig = U._canonical_weights_digest({"head_a.weight": U._tensor_spec(fv_mod.a), "head_b.weight": U._tensor_spec(fv_mod.b)})
            fv_info = {**uma_calc_ok, "loaded_checkpoint_evidence": {
                **uma_ev_ok, "checkpoint_weights_sha256": fv_dig, "active_model_weights_sha256": fv_dig,
                "pre_eval_weights_verified": True, "pre_eval_active_model_weights_sha256": fv_dig,
                "weight_param_count": 2, "checkpoint_weight_key_count": 2, "extra_live_buffer_keys": [],
                "weight_transform": "state_dict->module.state_dict:exact(strip=module.,_orig_mod.)",
            }}
            fv_info["loaded_checkpoint_evidence"].pop("pre_seal_weights_verified", None)
            fv_info["loaded_checkpoint_evidence"].pop("pre_seal_active_model_weights_sha256", None)
            globals()["make_calc_bound"] = lambda kind_, dev_, want_ckpt_sha=None: (fv_calc, fv_info)
            fv_sp_calls = []
            def _sp_mutate(structs_, calc_, out_, job_id="", quiet=False):
                fv_sp_calls.append(1)
                calc_.predictor.model.b[:] = calc_.predictor.model.a
                return [{"E_eV": -10.0, "forces_eV_A": [[0.0, 0.0, 0.0]] * len(s_)} for s_ in structs_]
            U.single_points = _sp_mutate
            o_fv_late = os.path.join(T, "fv_v1_late_mut")
            ck("N4 FV P0-1 v1_run 평가 중 파라미터 변조 → 봉인 직전 재검증 거부 (Refuse · 봉인 없음 · 평가까지 갔다 = GM P2-d 첫 평가 전 잣대는 넘음)",
               raises(lambda: v1_run(src0, o_fv_late, calc_kind="uma", device="cpu", quiet=True), Refuse)
               and not os.path.exists(os.path.join(o_fv_late, SEALED_V1)) and bool(fv_sp_calls))
        finally:
            globals()["make_calc_bound"] = orig_mcb_fv
            U.single_points = orig_sp_fv
        # ── GM P2-d: v1_run (uma) 은 기대 체크포인트 sha256 (--ckpt_sha256 · 없으면 원장) 을 실제 계산기 결박에 넘기고 첫 평가 전에 결박 탐침 잣대
        #    (v1_bind_probe_report) 를 본다 — 못 넘으면 단일점 0 번 · 봉인 없음 · 진행 s6 멈춤
        orig_mcb_gm = make_calc_bound
        orig_sp_gm = U.single_points
        try:
            import types as _gm_types
            class _GmMod:
                def __init__(self):
                    self.a = np.asarray([0.0], dtype=np.float32)
                    self.b = np.asarray([3.0], dtype=np.float32)
                def state_dict(self):
                    return {"head_a.weight": self.a, "head_b.weight": self.b}
                def named_parameters(self, remove_duplicate=True):
                    yield "head_a.weight", self.a
                    yield "head_b.weight", self.b
            gm_mod = _GmMod()
            gm_calc = _gm_types.SimpleNamespace(predictor=_gm_types.SimpleNamespace(model=gm_mod))
            gm_dig = U._canonical_weights_digest({"head_a.weight": U._tensor_spec(gm_mod.a), "head_b.weight": U._tensor_spec(gm_mod.b)})
            gm_ev = {**uma_ev_ok, "checkpoint_weights_sha256": gm_dig, "active_model_weights_sha256": gm_dig,
                     "pre_eval_weights_verified": True, "pre_eval_active_model_weights_sha256": gm_dig,
                     "weight_param_count": 2, "checkpoint_weight_key_count": 2, "extra_live_buffer_keys": [],
                     "weight_transform": "state_dict->module.state_dict:exact(strip=module.,_orig_mod.)"}
            gm_ev.pop("pre_seal_weights_verified", None)
            gm_ev.pop("pre_seal_active_model_weights_sha256", None)
            gm_info_ok = {**uma_calc_ok, "loaded_checkpoint_evidence": gm_ev}
            gm_seen = {"want": [], "sp": 0}

            def _gm_mcb(info_):
                def f_(kind_, dev_, want_ckpt_sha=None):
                    gm_seen["want"].append(want_ckpt_sha)
                    return gm_calc, json.loads(json.dumps(info_))
                return f_

            def _gm_sp(structs_, calc_, out_, job_id="", quiet=False):
                gm_seen["sp"] += 1
                return [{"E_eV": -10.0 - 0.01 * i_, "forces_eV_A": [[0.0, 0.0, 0.0]] * len(s_)} for i_, s_ in enumerate(structs_)]
            U.single_points = _gm_sp
            globals()["make_calc_bound"] = _gm_mcb(gm_info_ok)
            o_gm = os.path.join(T, "gm_v1_ok")
            h_gm1 = v1_run(src0, o_gm, calc_kind="uma", device="cpu", quiet=True, want_ckpt_sha="a" * 64)
            ck("P4 GM P2-d v1_run (uma · --ckpt_sha256 = 결박 기록) → 결박에 그 값을 넘기고 단일점 · 봉인",
               _is_sha256(h_gm1) and gm_seen["want"][-1] == "a" * 64 and gm_seen["sp"] == 1 and os.path.isfile(os.path.join(o_gm, SEALED_V1)))
            h_gm2 = v1_run(src0, os.path.join(T, "gm_v1_ledger"), calc_kind="uma", device="cpu", quiet=True)
            ck("P4 GM P2-d v1_run (uma · --ckpt_sha256 없음) → 기대값 = 원장 기준_체크포인트 (시험용 원장 'a'×64)",
               _is_sha256(h_gm2) and gm_seen["want"][-1] == "a" * 64 and gm_seen["sp"] == 2)

            def gm_refused(tag_, info_=None, want_=None, match_="첫 평가 전"):
                globals()["make_calc_bound"] = _gm_mcb(info_ if info_ is not None else gm_info_ok)
                sp0_ = gm_seen["sp"]
                o_ = os.path.join(T, f"gm_v1_{tag_}")
                r_ = raises(lambda: v1_run(src0, o_, calc_kind="uma", device="cpu", quiet=True, want_ckpt_sha=want_), Refuse, match=match_)
                pg_ = os.path.join(o_, "progress.txt")
                stage_ok_ = (not os.path.exists(o_)) or ("stage.s6=멈춤" in open(pg_, encoding="utf-8").read().splitlines())
                return r_ and gm_seen["sp"] == sp0_ and not os.path.exists(os.path.join(o_, SEALED_V1)) and stage_ok_
            ck("N4 GM P2-d 기대값 ≠ 결박 기록 체크포인트 → 첫 평가 전 거부 (단일점 0 · 봉인 없음 · s6 멈춤)", gm_refused("want", want_="b" * 64))
            gm_aux = json.loads(json.dumps(gm_info_ok))
            gm_aux["loaded_checkpoint_evidence"]["aux_package_loads"].pop()
            ck("N4 GM P2-d 보조 파일 하나 빠진 결박 → 첫 평가 전 거부 (Codex B/loader_checks noquat)", gm_refused("aux", info_=gm_aux))
            ck("N4 GM P2-d fairchem 판 2.20.0 결박 → 첫 평가 전 거부", gm_refused("fc", info_={**gm_info_ok, "fairchem.core": "2.20.0"}))
            gm_wm = json.loads(json.dumps(gm_info_ok))
            gm_wm["loaded_checkpoint_evidence"]["weights_match"] = "True"
            ck("N4 GM P2-d weights_match 가 True (진리값) 가 아님 → 첫 평가 전 거부", gm_refused("wm", info_=gm_wm))
            json.dump({"기준_체크포인트": {"sha256": "9" * 64}}, open(led_9, "w", encoding="utf-8"))
            CKPT_LEDGER = led_9
            ck("N4 GM P2-d --ckpt_sha256 없음 · 원장 = 다른 체크포인트 → 첫 평가 전 거부", gm_refused("led9"))
            CKPT_LEDGER = os.path.join(T, "ledger_없음.json")
            ck("N4 GM P2-d --ckpt_sha256 없음 · 원장 못 읽음 → 폴더를 만들기 전에 거부", gm_refused("noled", match_="원장을 못 읽었다")
               and not os.path.exists(os.path.join(T, "gm_v1_noled")))
            CKPT_LEDGER = led_ok
            ck("N4 GM P2-d --ckpt_sha256 꼴이 아님 (대문자) → 거부 (폴더 안 만듦)", gm_refused("badfmt", want_="A" * 64, match_="16 진수")
               and not os.path.exists(os.path.join(T, "gm_v1_badfmt")))
        finally:
            globals()["make_calc_bound"] = orig_mcb_gm
            U.single_points = orig_sp_gm
            CKPT_LEDGER = led_ok
        open(sp_ + ".sha256", "w").write("f" * 64 + "  sealed_syn.json\n")
        ck("N5 옆 파일 .sha256 이 다름 → 거부", raises(lambda: v1_judge(sp_, hs, cp, rp_, quiet=True)))

        # ── FY P1-1: 디렉터리 심볼릭 링크 + '..' 중간 홉 옆 파일 보호 · 충돌 옆 파일 거부 · _paths_alias 비오탐
        fy_dir = os.path.join(T, "fy_paths")
        os.makedirs(os.path.join(fy_dir, "run", "inner"), exist_ok=True)
        fy_seal = os.path.join(fy_dir, "run", "sealed_fy.json")
        shutil.copyfile(sp_al, fy_seal)
        fy_side = fy_seal + ".sha256"
        shutil.copyfile(sp_al + ".sha256", fy_side)
        fy_rel = os.path.join(fy_dir, "run", "rel")
        os.symlink(fy_seal, fy_rel)
        fy_mid_side = fy_rel + ".sha256"
        shutil.copyfile(fy_side, fy_mid_side)
        os.symlink(os.path.join(fy_dir, "run", "inner"), os.path.join(fy_dir, "jump"))
        fy_via = os.path.join(fy_dir, "via_dotdot")
        os.symlink(os.path.join("jump", "..", "rel"), fy_via)
        ck("N5 FY P1-1 상대 디렉터리 심볼릭 홉 중간 옆 파일 (.sha256) 을 --json 으로 지정 → 거부 · 원본 보존",
           raises(lambda: v1_judge(fy_via, h_al, cp, rp_, out_json=fy_mid_side, quiet=True))
           and os.path.isfile(fy_mid_side) and open(fy_mid_side, encoding="utf-8").read().startswith(h_al))
        open(fy_mid_side, "w", encoding="utf-8").write("xx")
        fy_bad_gate = os.path.join(fy_dir, "fy_bad_mid_gate.json")
        ck("N5 FY P1-1 상대 디렉터리 심볼릭 홉 중간 옆 파일 변조 → 거부 · 게이트 미생성",
           raises(lambda: v1_judge(fy_via, h_al, cp, rp_, out_json=fy_bad_gate, quiet=True))
           and not os.path.exists(fy_bad_gate))
        shutil.copyfile(fy_side, fy_mid_side)
        # 2-hop relative directory symlink chain: via2 -> jump/../rel1 -> rel2 -> seal
        fy_rel2 = os.path.join(fy_dir, "run", "rel2")
        os.symlink(fy_seal, fy_rel2)
        fy_rel2_side = fy_rel2 + ".sha256"
        shutil.copyfile(fy_side, fy_rel2_side)
        fy_rel1 = os.path.join(fy_dir, "run", "rel1")
        os.symlink(fy_rel2, fy_rel1)
        fy_via2 = os.path.join(fy_dir, "via_dotdot_2hop")
        os.symlink(os.path.join("jump", "..", "rel1"), fy_via2)
        ck("N5 FY P1-1 2홉 상대 디렉터리 심볼릭 홉 중간 옆 파일 (rel2.sha256) 보호 → 거부 · 원본 보존",
           raises(lambda: v1_judge(fy_via2, h_al, cp, rp_, out_json=fy_rel2_side, quiet=True))
           and os.path.isfile(fy_rel2_side) and open(fy_rel2_side, encoding="utf-8").read().startswith(h_al))
        open(fy_rel2_side, "w", encoding="utf-8").write("xx")
        fy_bad2_gate = os.path.join(fy_dir, "fy_bad_mid2_gate.json")
        ck("N5 FY P1-1 2홉 상대 디렉터리 심볼릭 홉 중간 옆 파일 (rel2.sha256) 변조 → 거부 · 게이트 미생성",
           raises(lambda: v1_judge(fy_via2, h_al, cp, rp_, out_json=fy_bad2_gate, quiet=True))
           and not os.path.exists(fy_bad2_gate))
        shutil.copyfile(fy_side, fy_rel2_side)
        os.makedirs(os.path.join(fy_dir, "outer", "inner"), exist_ok=True)
        os.symlink(os.path.join(fy_dir, "outer", "inner"), os.path.join(fy_dir, "run", "parent_link"))
        fy_outer_seal = os.path.join(fy_dir, "outer", "sealed_fy.json")
        os.symlink(fy_seal, fy_outer_seal)
        shutil.copyfile(fy_side, fy_outer_seal + ".sha256")
        fy_raw_dotdot = os.path.join(fy_dir, "run", "parent_link", "..", "sealed_fy.json")
        ck("P5 FY P1-1 디렉터리 심볼릭+.. 서로 다른 두 옆 파일은 _paths_alias False",
           not _paths_alias(fy_raw_dotdot + ".sha256", fy_side))
        open(fy_side, "w", encoding="utf-8").write("xx")
        fy_alias_gate = os.path.join(fy_dir, "fy_alias_conflict_gate.json")
        ck("N5 FY P1-1 디렉터리 심볼릭+.. 별칭 경로에서도 실제 옆 파일 변조 거부 (abspath 충돌 중복 제거 금지)",
           raises(lambda: v1_judge(fy_raw_dotdot, h_al, cp, rp_, out_json=fy_alias_gate, quiet=True))
           and not os.path.exists(fy_alias_gate))
        shutil.copyfile(sp_al + ".sha256", fy_side)

        # ── FY P1-2: v1-judge 단일 바이트 읽기 (sealed · dft_result · dft_csv TOCTOU 교체 차단)
        fy_stale_obj = json.loads(open(sp_al, encoding="utf-8").read())
        fy_stale_obj["calc"]["loaded_checkpoint_evidence"].pop("pre_seal_weights_verified", None)
        fy_toctou_seal = os.path.join(fy_dir, "toctou_sealed.json")
        fy_toctou_sha = _seal(fy_toctou_seal, fy_stale_obj)
        fy_toctou_gate = os.path.join(fy_dir, "toctou_gate.json")
        fy_real_open = open
        fy_events = []
        fy_had_open = "open" in globals()
        fy_prev_open = globals().get("open")
        def _fy_toctou_open(path_, *aa_, **kw_):
            if os.fspath(path_) == fy_toctou_seal:
                if aa_[:1] == ("rb",):
                    fy_events.append("rb")
                elif fy_events == ["rb"]:
                    alt_ = os.path.join(fy_dir, "toctou_refreshed.json")
                    shutil.copyfile(sp_al, alt_)
                    os.replace(alt_, fy_toctou_seal)
                    fy_events.append("refreshed")
            return fy_real_open(path_, *aa_, **kw_)
        globals()["open"] = _fy_toctou_open
        try:
            toctou_refused = raises(lambda: v1_judge(fy_toctou_seal, fy_toctou_sha, cp, rp_, out_json=fy_toctou_gate, quiet=True))
        finally:
            if fy_had_open:
                globals()["open"] = fy_prev_open
            else:
                globals().pop("open", None)
        ck("N5 FY P1-2 v1-judge 봉인 단일 바이트 읽기 → 두 번째 열기 없음 · 동시 교체 TOCTOU 거부",
           toctou_refused and "refreshed" not in fy_events and not os.path.exists(fy_toctou_gate), fy_events)
        fy_ref_counts = {"res": 0, "csv": 0}
        def _fy_count_open(path_, *aa_, **kw_):
            ps_ = os.fspath(path_)
            if ps_ == rp_:
                fy_ref_counts["res"] += 1
            elif ps_ == cp:
                fy_ref_counts["csv"] += 1
            return fy_real_open(path_, *aa_, **kw_)
        globals()["open"] = _fy_count_open
        try:
            t_once = v1_judge(sp_al, h_al, cp, rp_, quiet=True)
        finally:
            if fy_had_open:
                globals()["open"] = fy_prev_open
            else:
                globals().pop("open", None)
        ck("P5 FY P1-2 v1-judge dft_result · dft_csv 각 1회 단일 읽기 검증",
           t_once["V1_pass"] and fy_ref_counts["res"] == 1 and fy_ref_counts["csv"] == 1, fy_ref_counts)

        # ── FY P1-3: Progress.write 고유 임시 파일 (기존 progress.txt.tmp 심볼릭/하드링크 대상 원본 보존)
        for pt_kind in ("symlink", "hardlink"):
            pt_dir = os.path.join(fy_dir, f"prog_{pt_kind}")
            os.makedirs(pt_dir, exist_ok=True)
            pt_sent = os.path.join(fy_dir, f"sent_{pt_kind}.txt")
            open(pt_sent, "w", encoding="utf-8").write("KEEP-INTACT\n")
            pt_sha = _sha(pt_sent)
            pt_trap = os.path.join(pt_dir, "progress.txt.tmp")
            if pt_kind == "symlink":
                os.symlink(pt_sent, pt_trap)
            else:
                os.link(pt_sent, pt_trap)
            pr_fy = Progress(pt_dir, "v1-run", stages=V1_STAGES, total=15, done=0)
            pr_fy.set(done=1)
            ck(f"P5 FY P1-3 Progress.write 기존 progress.txt.tmp ({pt_kind}) 대상 원본 보존",
               _sha(pt_sent) == pt_sha and os.path.isfile(os.path.join(pt_dir, "progress.txt")), pt_kind)

        # ── FY P0-2 v1_run 엔드투엔드: 봉인 직전 model.state_dict() 실패 시 백업 predictor.state_dict 콜러블 폴백 거부
        orig_mcb_fy2 = make_calc_bound
        orig_sp_fy2 = U.single_points
        try:
            import types as _fy_types
            fy_a0 = np.asarray([0.0], dtype=np.float32)
            fy_b0 = np.asarray([3.0], dtype=np.float32)
            class _FyIntMod:
                def __init__(self):
                    self.a = fy_a0.copy()
                    self.b = fy_b0.copy()
                    self.broken = False
                def state_dict(self):
                    if self.broken:
                        raise RuntimeError("active state not available after evaluation")
                    return {"head_a.weight": self.a, "head_b.weight": self.b}
                def named_parameters(self, remove_duplicate=True):
                    yield "head_a.weight", self.a
                    yield "head_b.weight", self.b
            fy_im = _FyIntMod()
            fy_pred = _fy_types.SimpleNamespace(
                model=fy_im,
                state_dict=lambda: {"head_a.weight": fy_a0.copy(), "head_b.weight": fy_b0.copy()},
            )
            fy_calc2 = _fy_types.SimpleNamespace(predictor=fy_pred)
            fy_dig2 = U._canonical_weights_digest({"head_a.weight": U._tensor_spec(fy_a0), "head_b.weight": U._tensor_spec(fy_b0)})
            fy_ev2 = {
                **uma_ev_ok, "checkpoint_weights_sha256": fy_dig2, "active_model_weights_sha256": fy_dig2,
                "pre_eval_weights_verified": True, "pre_eval_active_model_weights_sha256": fy_dig2,
                "weight_param_count": 2, "checkpoint_weight_key_count": 2, "extra_live_buffer_keys": [],
                "weight_transform": "state_dict->module.state_dict:exact(strip=module.,_orig_mod.)",
            }
            fy_ev2.pop("pre_seal_weights_verified", None)
            fy_ev2.pop("pre_seal_active_model_weights_sha256", None)
            fy_info2 = {**uma_calc_ok, "loaded_checkpoint_evidence": fy_ev2}
            ok_pre_fy2, _ = U.verify_calc_active_weights(fy_calc2, fy_ev2)
            globals()["make_calc_bound"] = lambda kind_, dev_, want_ckpt_sha=None: (fy_calc2, fy_info2)
            fy_sp_calls = []
            def _sp_break_fy2(structs_, calc_, out_, job_id="", quiet=False):
                fy_sp_calls.append(1)
                calc_.predictor.model.b[:] = calc_.predictor.model.a
                calc_.predictor.model.broken = True
                return [{"E_eV": -10.0, "forces_eV_A": [[0.0, 0.0, 0.0]] * len(s_)} for s_ in structs_]
            U.single_points = _sp_break_fy2
            o_fy_int = os.path.join(T, "fy_v1_intermittent")
            ck("N4 FY P0-2 v1_run 평가 후 model.state_dict() 예외 + 백업 콜러블 → 봉인 거부 (Refuse · 봉인 없음)",
               ok_pre_fy2 and raises(lambda: v1_run(src0, o_fy_int, calc_kind="uma", device="cpu", quiet=True), Refuse)
               and not os.path.exists(os.path.join(o_fy_int, SEALED_V1)) and bool(fy_sp_calls))
        finally:
            globals()["make_calc_bound"] = orig_mcb_fy2
            U.single_points = orig_sp_fy2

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
        p_old = write_toy_candidates(os.path.join(T, "old_in"), old=True)
        ck("N6 개정 1 후보 파일 (gb_csl_candidates/v1 · ④ 게이트 · H_TIE 1e-6) → 거부 (개정 2)", raises(lambda: load_candidates(p_old)))
        Cs = toy_candidates()
        del Cs["sets"][2]["separable_delta0"]
        ps_ = os.path.join(T, "cand_nosep.json")
        _dump(ps_, Cs)
        ck("N6 묶음에 입계마다 갈림 (separable_delta0) 이 없다 → 거부", raises(lambda: load_candidates(ps_)))
        p_rot = write_toy_candidates(os.path.join(T, "rot_in"), with_rot=True)
        ck("N6 rot 꼴 후보가 든 후보 파일 → 거부 (개정 2 ② ref 꼴만 · preflight 앞)", raises(lambda: sweep(p_rot, os.path.join(T, "rot_out"), calc_kind="lj",
           device="cpu", preflight=True, quiet=True)) and not os.path.exists(os.path.join(T, "rot_out")))
        # Q8 후보 preflight 음례: 면 이름 위조 · 2 배 넓이 · 조성/알갱이 부분 불일치 · 문자열 'false' · UMA 에 toy 면
        C_pl = toy_candidates()
        C_pl["plane"] = "111"
        p_pl = os.path.join(T, "cand_relabel111.json"); _dump(p_pl, C_pl)
        ck("N6 Q8 면 이름 '111' 위조 (comp1 111 기하 불일치) → 거부", raises(lambda: load_candidates(p_pl)))
        C_unk = toy_candidates()
        C_unk["plane"] = "999"
        p_unk = os.path.join(T, "cand_unkplane.json"); _dump(p_unk, C_unk)
        ck("N6 Q8 모르는 면 이름 '999' → 거부", raises(lambda: load_candidates(p_unk)))
        C_ar = toy_candidates()
        C_ar["area_A2"] = C_ar["area_A2"] * 2.0
        p_ar = os.path.join(T, "cand_2area.json"); _dump(p_ar, C_ar)
        ck("N6 Q8 넓이 2 배 조작 (area_A2 ≠ |u1 × u2|) → 거부", raises(lambda: load_candidates(p_ar)))
        C_gr = toy_candidates()
        C_gr["sets"][1]["grain1"]["positions"][0][2] += 0.25
        p_gr = os.path.join(T, "cand_badgrain.json"); _dump(p_gr, C_gr)
        ck("N6 Q8 알갱이 1 부분 재구성 불일치 → preflight 거부", raises(lambda: load_candidates(p_gr)))
        C_cp = toy_candidates()
        C_cp["sets"][0]["grain1"]["symbols"][0] = "S"
        p_cp = os.path.join(T, "cand_badcomp.json"); _dump(p_cp, C_cp)
        ck("N6 Q8 알갱이 1 조성 불일치 → 거부", raises(lambda: load_candidates(p_cp)))
        C_sb = toy_candidates()
        C_sb["sets"][0]["separable_delta0"][B.GB_MID] = "false"
        p_sb = os.path.join(T, "cand_strbool.json"); _dump(p_sb, C_sb)
        ck("N6 Q8 separable_delta0 문자열 'false' (truthy 함정) → 거부", raises(lambda: load_candidates(p_sb)))
        C_sb2 = toy_candidates()
        C_sb2["sets"][0]["stoich_ok"] = "false"
        p_sb2 = os.path.join(T, "cand_strbool2.json"); _dump(p_sb2, C_sb2)
        ck("N6 Q8 stoich_ok 문자열 'false' → 거부", raises(lambda: load_candidates(p_sb2)))
        ck("N6 Q8 UMA 실행에 면 'toy' 전달 → 거부", raises(lambda: sweep(cpath, os.path.join(T, "uma_toy"), calc_kind="uma", device="cpu", preflight=True, quiet=True)))
        ck("P6 preflight (계산 0)", sweep(cpath, os.path.join(T, "pf"), calc_kind="lj", device="cpu", preflight=True, quiet=True) == (0, None)
           and not os.path.exists(os.path.join(T, "pf")))
        o1 = os.path.join(sw, "out")
        os.environ["GB_THETA_TEST_STOP"] = "s8"
        try:
            ck("P6 ⑧ 뒤 멈춤 (시험 고리)", raises(lambda: sweep(cpath, o1, calc_kind="lj", device="cpu", quiet=True), SystemExit))
        finally:
            os.environ.pop("GB_THETA_TEST_STOP", None)
        Cm = toy_candidates()
        Cm["sets"][0]["translations"][1]["t_A"] = [0.5, 0.0, 0.0]
        pm_ = os.path.join(T, "cand_other.json")
        _dump(pm_, Cm)
        ck("N6 같은 폴더에 다른 후보 파일 → 거부 (이어 돌리지 않는다)", raises(lambda: sweep(pm_, o1, calc_kind="lj", device="cpu", quiet=True)))
        # Q9: 계산기/설정 변경 시 오래된 캐시 재사용 거부 (0 회 평가 캐시 히트 차단)
        ck("N6 Q9 같은 폴더에 다른 계산기 (emt) 로 재개 → 실행 지문 불일치 거부",
           raises(lambda: sweep(cpath, o1, calc_kind="emt", device="cpu", quiet=True)))
        # Q9: s6 (rigid.jsonl) 만 있는 폴더에서 계산기 변경 (emt) → sweep_meta.json 실행 지문 불일치로 즉시 거부
        o_s6 = os.path.join(T, "s6only_out")
        os.makedirs(o_s6)
        shutil.copyfile(os.path.join(o1, "sweep_meta.json"), os.path.join(o_s6, "sweep_meta.json"))
        shutil.copyfile(os.path.join(o1, "rigid.jsonl"), os.path.join(o_s6, "rigid.jsonl"))
        ck("N6 Q9 s6 캐시만 있는 폴더에서 다른 계산기 (emt) 재개 → sweep_meta 실행 지문 거부",
           raises(lambda: sweep(cpath, o_s6, calc_kind="emt", device="cpu", quiet=True)))
        # Q9: 잘린 rigid.jsonl (JSON 손상 · 끝 개행 누락) · 중단된 봉인 (.tmp / .sha256 누락) 거부
        o_trunc = os.path.join(T, "trunc_out")
        shutil.copytree(o1, o_trunc)
        with open(os.path.join(o_trunc, "rigid.jsonl"), "ab") as fh_:
            fh_.write(b'{"cid": "ref_t0_i1_j1", "delta_A": ')
        ck("N6 Q9 잘린 rigid.jsonl (손상 JSON) → 거부", raises(lambda: sweep(cpath, o_trunc, calc_kind="lj", device="cpu", quiet=True)))
        o_nonl = os.path.join(T, "nonl_out")
        shutil.copytree(o_s6, o_nonl)
        rb_ = open(os.path.join(o_nonl, "rigid.jsonl"), "rb").read().rstrip(b"\n")
        open(os.path.join(o_nonl, "rigid.jsonl"), "wb").write(rb_)
        ck("N6 Q9 rigid.jsonl 끝 개행 누락 (미완성 쓰기) → 거부", raises(lambda: sweep(cpath, o_nonl, calc_kind="lj", device="cpu", quiet=True)))
        o_tmp = os.path.join(T, "tmp_seal_out")
        shutil.copytree(o1, o_tmp)
        open(os.path.join(o_tmp, "sweep_toy.json.tmp"), "w", encoding="utf-8").write("{partial")
        ck("N6 Q9 중단된 봉인 임시 파일 (.tmp) → 거부", raises(lambda: sweep(cpath, o_tmp, calc_kind="lj", device="cpu", quiet=True)))
        o_noside = os.path.join(T, "noside_seal_out")
        shutil.copytree(o1, o_noside)
        open(os.path.join(o_noside, "sweep_toy.json"), "w", encoding="utf-8").write("{}")
        ck("N6 Q9 .sha256 없는 불완전 봉인 파일 → 거부", raises(lambda: sweep(cpath, o_noside, calc_kind="lj", device="cpu", quiet=True)))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc, hsw = sweep(cpath, o1, calc_kind="lj", device="cpu", want_sha=csha)
        R = json.load(open(os.path.join(o1, "sweep_toy.json"), encoding="utf-8"))
        ck("P6 훑기 봉인 · .sha256", rc == 0 and hsw == _sha(os.path.join(o1, "sweep_toy.json"))
           and open(os.path.join(o1, "sweep_toy.json.sha256")).read().split()[0] == hsw and R["verdict"] == "봉인 끝", (rc, R.get("verdict")))
        ck("P6 이어 돌리기 — ⑧ 이완 다섯은 다시 안 돌림", R["relax_count"]["이어"] >= 5, R["relax_count"])
        ck("P6 화면 = 진행만 (소수 셋째 자리 숫자 없음)", not re.search(r"-?\d+\.\d{3,}", buf.getvalue()), re.findall(r"-?\d+\.\d{3,}", buf.getvalue())[:3])
        ck("P6 화면 σ̄ 표지 '두 입계 다름 (평균)' (⑨ 줄 · 봉인 줄) · W① · W② 엶", buf.getvalue().count(SIGMA_BAR_LABEL) >= 2
           and "W① 엶 · W② 엶" in buf.getvalue(), buf.getvalue()[-300:])
        ck("P6 ⑥ 단일점 줄 5 × 9 · 겹침 건너뜀 1 (꼭대기 · δ −0.5)", R["rigid"]["n_rows"] == 45 and R["rigid"]["n_skip_overlap"] == 1, R["rigid"]["n_skip_overlap"])
        ck("P6 ⑦ ④ 기록만 — 후보 다섯 다 top (묶음 넷) · ④ 기록 다섯 (최소 어긋남 · 게이트 아님)",
           sorted(sum(R["top"].values(), [])) == sorted(c["cid"] for c in cands) and len(R["top"]) == 4 and len(R["eq4"]) == 5
           and all(r_["dev_min_A"] is not None and r_["n_tried"] > 0 for r_ in R["eq4"]), (R["top"], R["eq4"][:1]))
        kinds = [s["kind"] for s in R["states"]]
        ck("P6 ⑧ 다듬음 5 · 다듬기 전 5 · c 훑기 20", kinds.count("다듬음") == 5 and kinds.count("다듬기 전 (기록만)") == 5 and len(R["cscan"]) == 20, kinds)
        ck("P6 ⑨ 고른 상태 = 다듬은 상태 중 σ̄ 최저 (ref · 오목 t0) · 진 꼴 없음 기록", R["chosen"]["variant"] == "ref" and R["lost_variant_min"] is None
           and R["choice"]["chosen"] == min((s for s in R["states"] if s["kind"] in ("이완", "다듬음") and s["converged"]), key=lambda s: (s["E_eV"], s["sid"]))["sid"]
           and {s["sid"]: s for s in R["states"]}[R["chosen"]["sid"]]["group"] == "ref_t0")
        ck("P6 봉인 = 개정 2 · σ̄ 표지 · Q1 면 내 상대량 명시 (settings · choice · chosen · W) · Q6 thin_cell_reference_range",
           R["amendment"] == B.AMEND2 and R["schema"] == SWEEP_SCHEMA
           and R["settings"]["sigma_bar_label"] == R["choice"]["sigma_bar_label"] == R["chosen"]["sigma_bar_label"] == SIGMA_BAR_LABEL
           and R["settings"]["sigma_bar_rel_scope"] == R["choice"]["sigma_bar_rel_scope"] == R["chosen"]["sigma_bar_rel_scope"] == SIGMA_BAR_REL_SCOPE
           and R["settings"]["cross_plane_comparable"] is False and R["choice"]["cross_plane_comparable"] is False
           and all(R["W"][k]["sigma_bar_label"] == SIGMA_BAR_LABEL and R["W"][k]["sigma_bar_rel_scope"] == SIGMA_BAR_REL_SCOPE
                   and R["W"][k]["cross_plane_comparable"] is False and R["W"][k]["thin_cell_reference_range"]["cell_kind"] == "thin"
                   and R["W"][k]["near_W"]["is_thin_cell_reference_range"] is True for k in B.GBS)
           and R["eq4_rule"] == B.EQ4_RULE and R["open_rule"] == OPEN_RULE)
        oc = {k: R["open"][k][R["W"][k]["sid"]] for k in B.GBS}
        ck("P6 ⑩ 입계마다 W (① · ② 엶 · 같은 상태 = σ̄ 최저) · D3 (사후 · 같은 기하) · ATM 기록",
           all(R["W"][k]["status"] == "엶" and R["W"][k]["sid"] == R["choice"]["chosen"] for k in B.GBS) and R["open_pick"]["same_state"]
           and all(oc[k]["W_sep_uma_J_m2"] is not None and abs(oc[k]["W_sep_uma_d3_J_m2"] - oc[k]["W_sep_uma_J_m2"] - 1e-3 * G.RY_EV / R["settings"]["area_A2"] * JM2) < 1e-9
                   and abs(oc[k]["ATM_J_m2"] - 1e-3 / R["settings"]["area_A2"] * JM2) < 1e-9 and oc[k]["gb"] == k for k in B.GBS), oc)
        ck("P6 ⑩ 근접 = 입계마다 대표에서 σ̄ 0.01 안 (같은 구조 t3 오목 포함) · 연 것 = 근접", all(R["choice"]["chosen"] in R["W"][k]["near"]
           and len(R["W"][k]["near"]) >= 2 and set(R["open"][k]) == set(R["W"][k]["near"]) for k in B.GBS), {k: R["W"][k]["near"] for k in B.GBS})
        th = R["thickness"][R["choice"]["chosen"]]
        ck("P6 ⑫ 두께 탐침 하나 (대표 같은 상태 · +3 층 · 28 원자 · 입계마다 판정 · 주 셀)", len(R["thickness"]) == 1 and th["k_layers"] == 3
           and th["n_layers"] == 7 and th["n_atoms"] == 28 and all(th["per_gb"][k]["pass"] in (True, False) for k in B.GBS)
           and R["main_cell"] == {k: ("thin" if th["per_gb"][k]["pass"] else "thick") for k in B.GBS}, {k: th["per_gb"][k].get("pass") for k in B.GBS})
        sd = os.path.join(o1, "states")
        names = ("toy_W1_main_bound.json", "toy_W1_main_bound.xyz", "toy_W1_main_bound.vasp", "toy_W1_main_open.json", "toy_W2_main_bound.json",
                 "toy_W2_main_open.json", "toy_W1_thin_bound.json", "toy_W2_thin_bound.json", "toy_W1_thick_bound.json", "toy_v3b_1.json", "rigid.jsonl")
        ck("P6 봉인 파일 sha256 = 실제 파일 (입계마다 V3 입력 W1 · W2)", all(R["files_sha256"].get(n) == _sha(os.path.join(sd if n != "rigid.jsonl" else o1, n))
                                                                    for n in names), [n for n in names if R["files_sha256"].get(n) is None])
        ck("P6 V3 입력 = 입계마다 (파일 · sha256 · 대표 · 주 셀 · 셀 경계 입계)", all(R["v3_inputs"][k]["status"] == "엶"
           and R["v3_inputs"][k]["file"] == f"states/toy_W{GB_NUM[k]}_main_bound.json" and R["v3_inputs"][k]["sha256"] == R["files_sha256"][f"toy_W{GB_NUM[k]}_main_bound.json"]
           and R["v3_inputs"][k]["gb"] == k and R["v3_inputs"][k]["main_cell"] == R["main_cell"][k] for k in B.GBS))
        for k in B.GBS:
            m_, sites = G.load_structure(os.path.join(sd, f"toy_W{GB_NUM[k]}_main_bound.json"))
            area, c0, cart = G.geometry(m_, [(e_ if e_ in G.SPECIES else "Li", f_) for e_, f_ in sites])
            lab_ = np.array(json.load(open(os.path.join(sd, f"toy_W{GB_NUM[k]}_main_bound.json"), encoding="utf-8"))["meta"]["grain_labels"])
            zz = np.array([q[2] for _, q in cart])
            lo_, hi_ = (0, 1) if k == B.GB_EDGE else (1, 0)
            ck(f"P6 W{GB_NUM[k]} 주 셀 입계 상태 = load_structure 로 접어도 알갱이 {lo_ + 1} 아래 · {hi_ + 1} 위 (셀 경계 = 입계 {k} · V3 열기와 같은 꼴)",
               (zz[lab_ == lo_] < c0 / 2).all() and (zz[lab_ == hi_] > c0 / 2).all())
        pg = dict(x.split("=", 1) for x in open(os.path.join(o1, "progress.txt"), encoding="utf-8").read().splitlines())
        ck("P6 progress (단계 끝 · 봉인 sha256 · 단계 순서 8 · σ̄ 표지 · W1 · W2 엶 · 근접 · 두께 · 주 셀)", pg.get("stage.seal") == "끝"
           and pg.get("sealed_sha256") == hsw and pg.get("stage.s12") == "끝" and len(pg.get("stage_order", "").split(",")) == 8
           and pg.get("sigma_bar") == SIGMA_BAR_LABEL and pg.get("W1") == pg.get("W2") == "엶" and pg.get("n_near_W1", "").isdigit()
           and pg.get("thick_W1") in ("통과", "걸림") and pg.get("main_cell_W2") in ("thin", "thick") and pg.get("n_eq4") == "5"
           and not re.search(r"\d\.\d{3,}", "".join(pg.values())), pg)
        # 개정 2 ③ — W① 사본 (c/2 옮김) = W② 사본 (셀 그대로) 을 z 로만 옮긴 같은 결정 · 같은 가짜 에너지 · 여는 입계 = 셀 경계
        def load_state(p_):
            J_ = json.load(open(p_, encoding="utf-8"))
            mm_, ss_ = G.load_structure(p_)
            return J_["meta"], Atoms([e_ for e_, _ in ss_], scaled_positions=[f_ for _, f_ in ss_], cell=mm_, pbc=True)
        m1_, x1_ = load_state(os.path.join(sd, "toy_W1_thin_bound.json"))
        m2_, x2_ = load_state(os.path.join(sd, "toy_W2_thin_bound.json"))
        lb9 = np.array(m1_["grain_labels"])
        c9 = float(x1_.cell.array[2, 2])
        sh9 = (m2_["boundary_centre_A"] - m1_["boundary_centre_A"]) % c9
        dz9 = np.mod(x1_.positions[:, 2] - x2_.positions[:, 2] - sh9 + c9 / 2, c9) - c9 / 2
        ck("P9 W① 사본 = W② 사본을 z 로만 옮긴 같은 결정 (같은 상태 · 원소 · 순서 · 셀 · x y 같음 · z 차 하나 ≈ c/2)", m1_["sid"] == m2_["sid"]
           and x1_.get_chemical_symbols() == x2_.get_chemical_symbols() and np.allclose(x1_.cell.array, x2_.cell.array)
           and np.abs(x1_.positions[:, :2] - x2_.positions[:, :2]).max() < 1e-6 and np.abs(dz9).max() < 1e-6 and abs(sh9 - c9 / 2) < 0.5
           and m1_["gb"] == B.GB_MID and m2_["gb"] == B.GB_EDGE, (sh9, c9 / 2))
        calc9, _ = U.make_calc("lj", "cpu", "none")
        e9 = []
        for x_ in (x1_, x2_):
            x_.calc = calc9
            e9.append(float(x_.get_potential_energy()))
        est9 = {s["sid"]: s for s in R["states"]}[m1_["sid"]]["E_eV"]
        ck("P9 같은 가짜 에너지 (LJ · W① · W② 사본 · 이완 끝과 1e-5 eV 안) · 평행 이동 점검 표지 없음", abs(e9[0] - e9[1]) < 1e-6 and abs(e9[0] - est9) < 1e-5
           and not any("평행 이동" in f for f in R["flags"]), (e9, est9))

        def ends(z_, mask, low):
            v_ = z_[mask].min() if low else z_[mask].max()
            return {int(i_) for i_ in np.where(mask & (np.abs(z_ - v_) < 0.05))[0]}
        allm = np.ones(len(lb9), bool)
        ck("P9 여는 입계 = 셀 경계 — W① 사본: 경계 위 = 알갱이 2 바닥 · 아래 = 알갱이 1 꼭대기 (= W② 사본의 c/2 입계 ① 원자) · W② 사본: 경계 위 = 알갱이 1 바닥",
           ends(x1_.positions[:, 2], allm, True) == ends(x2_.positions[:, 2], lb9 == 1, True)
           and ends(x1_.positions[:, 2], allm, False) == ends(x2_.positions[:, 2], lb9 == 0, False)
           and ends(x2_.positions[:, 2], allm, True) == ends(x2_.positions[:, 2], lb9 == 0, True)
           and (x1_.positions[lb9 == 1, 2] < c9 / 2).all() and (x1_.positions[lb9 == 0, 2] > c9 / 2).all())
        ck("N6 봉인 뒤 다시 → 거부", raises(lambda: sweep(cpath, o1, calc_kind="lj", device="cpu", quiet=True)))
        # 개정 3 Q7 — sweep 종단 시험: V3_CHECK_IMPL 로 최고 순위 상태의 ① 사본만 거절 → W① 이 다음 통과 상태로 넘어가고 W② 는 유지
        global V3_CHECK_IMPL
        old_v3 = V3_CHECK_IMPL
        top_w1 = atoms_of_top = None
        m1_top = json.load(open(os.path.join(sd, "toy_W1_thin_bound.json"), encoding="utf-8"))
        top_sid = m1_top["meta"]["sid"]
        top_c_a = float(x1_.cell.array[2, 2])
        def _reject_top_w1(at_):
            # toy_W1_thin_bound 과 같은 셀 높이 + 같은 z 좌표 분포면 거절 (x,y 주기 감김 무관 · W② 와 z 가 c/2 다름)
            if abs(float(at_.cell.array[2, 2]) - top_c_a) < 1e-4 and np.allclose(at_.positions[:, 2], x1_.positions[:, 2], atol=1e-2):
                return {"ok": False, "why": "시험: Q7 V3 입력 점검 거절 (1 순위 W①)"}
            return {"ok": True, "why": None}
        V3_CHECK_IMPL = _reject_top_w1
        try:
            o_q7 = os.path.join(T, "sw_q7")
            rc_q7, _ = sweep(cpath, o_q7, calc_kind="lj", device="cpu", quiet=True)
            Rq7 = json.load(open(os.path.join(o_q7, "sweep_toy.json"), encoding="utf-8"))
            ck("P9 개정 3 Q7 sweep — 1 순위 W① V3 점검 걸림 → W① 다음 통과 상태로 넘김 · skipped_v3_check · 표지 · W② 1 순위 유지",
               rc_q7 == 0 and Rq7["W"][B.GB_MID]["status"] == "엶" and Rq7["W"][B.GB_MID]["sid"] != top_sid
               and top_sid in (Rq7["open_pick"][B.GB_MID].get("skipped_v3_check") or [])
               and Rq7["W"][B.GB_EDGE]["sid"] == top_sid
               and any("개정 3 Q7" in f for f in Rq7["flags"])
               and Rq7["v3_inputs"][B.GB_MID]["sid"] == Rq7["W"][B.GB_MID]["sid"],
               (top_sid, Rq7["W"][B.GB_MID].get("sid"), Rq7["open_pick"][B.GB_MID].get("skipped_v3_check")))
        finally:
            V3_CHECK_IMPL = old_v3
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
        from ase.calculators.lj import LennardJones as _LJ
        calc_other = _LJ(sigma=2.3, epsilon=0.05, rc=6.0, smooth=True)
        ck("N6 Q9 relax_job 계산기/매개변수 변경 후 같은 폴더 재개 → 0 회 평가 캐시 거부 (Refuse)",
           raises(lambda: relax_job(x3, calc_other, rd, "a", {}, quiet=True, count=cnt)) and cnt == {"이어": 1, "새로": 4}, cnt)
        ck("N6 Q9 relax_job exec_fp 변경 후 같은 폴더 재개 → 거부",
           raises(lambda: relax_job(x3, calc, rd, "a", {}, quiet=True, count=cnt, exec_fp="f" * 64)))
        # ⑧ 다듬은 이완이 다 미수렴 (시험 고리 · 끝 이완만) → 다듬기 전 상태가 고르기에 남고 표지 — 빼면 '수렴한 상태 없음' 으로 잘못 멈춘다
        rj0 = relax_job

        def rj_unconv(at, calc_, d, job, meta, quiet=False, count=None, exec_fp=None):
            raw, fin = rj0(at, calc_, d, job, meta, quiet=quiet, count=count, exec_fp=exec_fp)
            return ({**raw, "converged_fmax": False} if job.endswith("_cfin") else raw), fin
        globals()["relax_job"] = rj_unconv
        try:
            rcu, _ = sweep(cpath, os.path.join(T, "unconv_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            globals()["relax_job"] = rj0
        Ru = json.load(open(os.path.join(T, "unconv_out", "sweep_toy.json"), encoding="utf-8"))
        ku = [s["kind"] for s in Ru["states"]]
        ck("N6 ⑧ 다듬음 미수렴 → 다듬기 전 상태를 고르기에 둠 · 표지 5", rcu == 0 and ku.count("다듬기 전 (기록만)") == 0
           and (Ru.get("choice") or {}).get("chosen") in {s["refines"] for s in Ru["states"] if s.get("refines")}
           and sum("다듬은 뒤 미수렴" in f for f in Ru["flags"]) == 5, (rcu, ku.count("다듬기 전 (기록만)"), (Ru.get("choice") or {}).get("chosen")))
        pe = write_toy_candidates(os.path.join(T, "empty_in"), empty=True)
        rc0, h0 = sweep(pe, os.path.join(T, "empty_out"), calc_kind="lj", device="cpu", quiet=True)
        R0 = json.load(open(os.path.join(T, "empty_out", "sweep_toy.json"), encoding="utf-8"))
        ck("N6 후보 0 → 종료 6 · '후보 0' 봉인", rc0 == 6 and R0["verdict"].startswith("후보 0") and h0 == _sha(os.path.join(T, "empty_out", "sweep_toy.json")))
        # ── P7 개정 1 ① 벌크 게이트 (훑기) · V3b (봉인 훑기 → DFT SCF 입력 셋 · R0 · 판정) — 시험 봉인 (lj · toy) 은 allow_mock 으로만
        stR = {s["sid"]: s for s in R["states"]}
        ck("P7 훑기 기록 = 벌크 comp1 V0 sha256 · v3b = 개정 2 ⑤ 셋 (끝면 셋 · t3 오목은 t0 와 하나 · 순위 앞 셋 아님) · 고른 = 순위 1",
           R["bulk"]["sha256"] == B.COMP1_SHA256 and len(R["v3b"]) == 3 and R["v3b"] == v3b_set(R["choice"]["ranked"], stR, R["settings"]["area_A2"])[0]
           and R["v3b"] != R["choice"]["ranked"][:3] and [stR[s]["group"] for s in R["v3b"]] == ["ref_t0", "ref_t1", "ref_t2"]
           and [x_["group"] for x_ in R["v3b_terms"]["same_as"]] == ["ref_t3"] and R["v3b"][0] == R["choice"]["chosen"],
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

        # 훑기: 두 입계 다 섞이는 상태도 σ̄ 순위 · V3b 셋에 쓴다 (표지) · W① · W② 는 '못 엶' · ④ 가 다 걸려도 후보를 안 뺀다 —
        #   시험 고리 (separable 을 늘 거짓 · ④ 기록을 늘 '걸림')
        sep0 = separable
        globals()["separable"] = lambda gap1: False
        EQ4_IMPL = lambda at_: {"ok": False, "dev_min_A": 0.9, "op": "시험", "bijective": True, "n_tried": 1}  # noqa: E731
        try:
            rcs, _ = sweep(cpath, os.path.join(T, "nosep_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            globals()["separable"] = sep0
            EQ4_IMPL = None
        Rs = json.load(open(os.path.join(T, "nosep_out", "sweep_toy.json"), encoding="utf-8"))
        ck("P7 섞이는 상태도 σ̄ 순위 · V3b 셋 다 씀 · V3b 섞임 표지 3 · W① · W② 못 엶 · V3 입력 · 두께 탐침 없음",
           rcs == 0 and len(Rs["v3b"]) == 3 and Rs["v3b"] == v3b_set(Rs["choice"]["ranked"], {s["sid"]: s for s in Rs["states"]}, Rs["settings"]["area_A2"])[0]
           and sum(f.startswith("V3b ") and "섞이는 상태" in f for f in Rs["flags"]) == 3
           and all(os.path.isfile(os.path.join(T, "nosep_out", "states", f"toy_v3b_{i}.json")) for i in (1, 2, 3))
           and all(Rs["W"][k]["status"] == "못 엶" and Rs["v3_inputs"][k]["file"] is None for k in B.GBS) and Rs["thickness"] == {}
           and not os.path.exists(os.path.join(T, "nosep_out", "states", "toy_W1_main_bound.json"))
           and len(Rs["separable"]) == len(Rs["choice"]["ranked"]) and all(v_["mixing"] == list(B.GBS) for v_ in Rs["separable"].values()),
           (rcs, Rs["v3b"], [f for f in Rs["flags"] if f.startswith("V3b")]))
        ck("P7 ④ 가 다 걸려도 (기록 '걸림') 후보를 안 뺀다 — top = 후보 다섯 다 · eq4 기록 다섯 다 걸림 (개정 2 ②)",
           sorted(sum(Rs["top"].values(), [])) == sorted(c["cid"] for c in cands) and len(Rs["eq4"]) == 5 and not any(r_["ok"] for r_ in Rs["eq4"]), Rs["top"])
        pgs = dict(x.split("=", 1) for x in open(os.path.join(T, "nosep_out", "progress.txt"), encoding="utf-8").read().splitlines())
        ck("P7 progress W1 · W2 = 못 엶 · 두께 — · 주 셀 — · ④ 0.05 넘음 5", pgs.get("W1") == pgs.get("W2") == "못 엶" and pgs.get("thick_W1") == "—"
           and pgs.get("main_cell_W2") == "—" and pgs.get("n_eq4_fail") == "5", pgs)
        # 대표가 둘 (W① ≠ W②) — 시험 고리: 오목 끝면 (t0 · t3) 은 입계 ① 을 못 연다 (끝면이 ① 에서 섞인 것처럼)
        oo0 = openable_of

        def oo_two(st_, at_, lab__, cset_):
            r_ = oo0(st_, at_, lab__, cset_)
            if st_.get("group") in ("ref_t0", "ref_t3"):
                r_["openable"][B.GB_MID] = False
                r_["mixing"] = [k_ for k_ in B.GBS if not r_["openable"][k_]]
            return r_
        globals()["openable_of"] = oo_two
        try:
            rc2, _ = sweep(cpath, os.path.join(T, "two_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            globals()["openable_of"] = oo0
        R2w = json.load(open(os.path.join(T, "two_out", "sweep_toy.json"), encoding="utf-8"))
        st2 = {s["sid"]: s for s in R2w["states"]}
        w1_, w2_ = R2w["W"][B.GB_MID], R2w["W"][B.GB_EDGE]
        ck("P8 대표 둘 — W② = σ̄ 최저 (오목 t0) · W① = ① 을 열 수 있는 상태 중 σ̄ 최저 (다리 t1) · 두께 탐침 둘 (대표마다)",
           rc2 == 0 and w2_["sid"] == R2w["choice"]["chosen"] and st2[w1_["sid"]]["group"] == "ref_t1" and w1_["status"] == w2_["status"] == "엶"
           and set(R2w["thickness"]) == {w1_["sid"], w2_["sid"]} and not R2w["open_pick"]["same_state"]
           and R2w["thickness"][w1_["sid"]]["gbs"] == [B.GB_MID] and R2w["thickness"][w2_["sid"]]["gbs"] == [B.GB_EDGE], (rc2, w1_.get("sid"), w2_.get("sid")))
        j1 = json.load(open(os.path.join(T, "two_out", "states", "toy_W1_main_bound.json"), encoding="utf-8"))["meta"]
        j2 = json.load(open(os.path.join(T, "two_out", "states", "toy_W2_main_bound.json"), encoding="utf-8"))["meta"]
        ck("P8 V3 입력 둘 — W1 (대표 t1 · 입계 ① 이 셀 경계) · W2 (대표 t0 · 입계 ② 가 셀 경계) · 근접에 ① 못 여는 상태 없음 · 섞임 표지",
           R2w["v3_inputs"][B.GB_MID]["sid"] == j1["sid"] == w1_["sid"] and R2w["v3_inputs"][B.GB_EDGE]["sid"] == j2["sid"] == w2_["sid"]
           and j1["gb"] == B.GB_MID and j2["gb"] == B.GB_EDGE and all(st2[s]["group"] not in ("ref_t0", "ref_t3") for s in w1_["near"])
           and set(R2w["open"][B.GB_MID]) == set(w1_["near"]) and set(R2w["open"][B.GB_EDGE]) == set(w2_["near"])
           and any("섞이는 상태" in f for f in R2w["flags"]), (j1.get("sid"), j2.get("sid"), w1_["near"]))

        # ⑫ 걸림 (시험 고리: 두께 문턱을 음수로) → 입계마다 두꺼운 셀이 주 셀 · W = 두꺼운 셀 W (얇은 셀 W 는 W_thin) · V3 입력 = 두꺼운 셀
        tt0 = THICK_TOL
        globals()["THICK_TOL"] = -1.0
        try:
            rct, _ = sweep(cpath, os.path.join(T, "thick_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            globals()["THICK_TOL"] = tt0
        Rt = json.load(open(os.path.join(T, "thick_out", "sweep_toy.json"), encoding="utf-8"))
        sdt = os.path.join(T, "thick_out", "states")
        okt = rct == 0
        for k in B.GBS:
            wk, pk = Rt["W"][k], Rt["thickness"][Rt["W"][k]["sid"]]["per_gb"][k]
            mbt = os.path.join(sdt, f"toy_W{GB_NUM[k]}_main_bound.json")
            mj_ = json.load(open(mbt, encoding="utf-8"))
            tm_ = json.load(open(os.path.join(sdt, f"toy_W{GB_NUM[k]}_thin_bound.json"), encoding="utf-8"))["meta"]
            actual_c = float(mj_["relaxed_structures"]["lattice"]["matrix"][2][2])
            okt = (okt and wk["main_cell"] == Rt["main_cell"][k] == Rt["v3_inputs"][k]["main_cell"] == "thick" and wk["thick_pass"] is False
                   and wk["W_sep_uma_J_m2"] == pk["open"]["W_sep_uma_J_m2"] and wk["W_thin_J_m2"] == Rt["open"][k][wk["sid"]]["W_sep_uma_J_m2"]
                   and open(mbt, encoding="utf-8").read() == open(os.path.join(sdt, f"toy_W{GB_NUM[k]}_thick_bound.json"), encoding="utf-8").read()
                   and Rt["v3_inputs"][k]["sha256"] == _sha(mbt) and Rt["v3_inputs"][k]["ready"] is True
                   and len(mj_["relaxed_structures"]["sites"]) == 28
                   and abs(mj_["meta"]["c_A"] - actual_c) < 1e-6 and mj_["meta"]["c_A"] > tm_["c_A"] + 5.0
                   and abs(mj_["meta"]["boundary_centre_A"] - pk["open"]["boundary_centre_A"]) < 1e-9
                   and mj_["meta"]["n_atoms"] == 28 and mj_["meta"]["cell_kind"] == "thick"
                   and wk["thin_cell_reference_range"]["cell_kind"] == "thin")
        pgt = dict(x.split("=", 1) for x in open(os.path.join(T, "thick_out", "progress.txt"), encoding="utf-8").read().splitlines())
        ck("P8 Q6 ⑫ 걸림 → 두꺼운 셀 승격 · 주 셀 메타데이터 (c_A · boundary_centre_A · n_atoms 28 · cell_kind=thick) 실제 두꺼운 셀에서 재계산 · thin_cell_reference_range",
           okt and pgt.get("thick_W1") == pgt.get("thick_W2") == "걸림" and pgt.get("main_cell_W1") == "thick",
           {k: Rt["W"][k].get("main_cell") for k in B.GBS})

        # Q3 음례: 평행 이동 불변 점검 실패 → W 보류 (None) · V3 인계 차단 (ready=False · main 파일 없음)
        sp0 = _sp
        globals()["_sp"] = lambda at_, calc_, d_, job_: sp0(at_, calc_, d_, job_) + 0.5
        try:
            rc_ti, _ = sweep(cpath, os.path.join(T, "ti_fail_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            globals()["_sp"] = sp0
        Rti = json.load(open(os.path.join(T, "ti_fail_out", "sweep_toy.json"), encoding="utf-8"))
        ck("N9 Q3 평행 이동 불변 실패 → W=None 보류 · V3 인계 차단 (ready=False · status=보류 · main_bound 파일 없음)",
           rc_ti == 0 and all(Rti["W"][k]["W_sep_uma_J_m2"] is None and Rti["W"][k]["v3_ready"] is False
                              and Rti["v3_inputs"][k]["ready"] is False and Rti["v3_inputs"][k]["status"] == OPEN_HOLD
                              and Rti["v3_inputs"][k]["file"] is None
                              and not os.path.exists(os.path.join(T, "ti_fail_out", "states", f"toy_W{GB_NUM[k]}_main_bound.json"))
                              and Rti["open"][k][Rti["W"][k]["sid"]]["translation_invariance_ok"] is False for k in B.GBS),
           {k: (Rti["W"][k].get("W_sep_uma_J_m2"), Rti["v3_inputs"][k].get("ready"), Rti["v3_inputs"][k].get("status")) for k in B.GBS})

        # Q4 음례: 두꺼운 셀 V3 구조 점검 실패 → 두꺼운 셀 승격 및 V3 인계 차단 (얇은 셀은 통과 · 두꺼운 셀만 거절 · THICK_TOL=-1)
        old_v3_th, tt0_b = V3_CHECK_IMPL, THICK_TOL
        V3_CHECK_IMPL = lambda at_: {"ok": len(at_) < 20, "why": None if len(at_) < 20 else "시험: 두꺼운 셀 V3 실패"}  # noqa: E731
        globals()["THICK_TOL"] = -1.0
        try:
            rc_thv3, _ = sweep(cpath, os.path.join(T, "th_v3fail_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            V3_CHECK_IMPL = old_v3_th
            globals()["THICK_TOL"] = tt0_b
        Rthv3 = json.load(open(os.path.join(T, "th_v3fail_out", "sweep_toy.json"), encoding="utf-8"))
        ck("N9 Q4 두꺼운 셀 V3 점검 실패 → 승격 차단 (main=None) · V3 인계 차단 (ready=False · file=None · main_bound 없음)",
           rc_thv3 == 0 and all(Rthv3["main_cell"][k] is None and Rthv3["W"][k].get("thick_promotion_blocked") is True
                                and Rthv3["W"][k]["W_sep_uma_J_m2"] is None and Rthv3["v3_inputs"][k]["ready"] is False
                                and Rthv3["v3_inputs"][k]["status"] == OPEN_HOLD and Rthv3["v3_inputs"][k]["file"] is None
                                and not os.path.exists(os.path.join(T, "th_v3fail_out", "states", f"toy_W{GB_NUM[k]}_main_bound.json"))
                                for k in B.GBS),
           {k: (Rthv3["main_cell"][k], Rthv3["v3_inputs"][k].get("ready")) for k in B.GBS})

        # Q3 음례: 수출 주 셀 재검증 실패 → V3 인계 차단
        old_v3_exp = V3_CHECK_IMPL
        _seen_exp = {"n": 0}
        def _fail_on_export(at_):
            _seen_exp["n"] += 1
            # pre-check & open_one 통과 후 실제 수출 JSON 재검증 시점에서 실패 (마지막 2 회)
            return {"ok": True, "why": None}
        V3_CHECK_IMPL = lambda at_: {"ok": False, "why": "수출 셀 ps_bonds_check 실패"} if getattr(at_, "_exp_fail", False) else {"ok": True, "why": None}  # noqa: E731
        # 더 직접적: V3_CHECK_IMPL 이 thin/thick 사전 점검은 통과시키되, 수출 파일 재검증 (v3_pre 이후 main_bound 파일) 에서 거절하도록 호출 횟수 기반 시험
        _exp_calls = {"n": 0}
        def _v3_fail_export(at_):
            _exp_calls["n"] += 1
            # 16 원자 얇은 셀: v3_pre (5*2=10 회) 통과, 두꺼운 셀 (28 원자, 2 회) 통과, 수출 재검증 (13, 14 회째) 에서 실패
            if _exp_calls["n"] > 12:
                return {"ok": False, "why": "시험: 수출 주 셀 ps_bonds_check · dip_region 실패"}
            return {"ok": True, "why": None}
        V3_CHECK_IMPL = _v3_fail_export
        try:
            rc_exp, _ = sweep(cpath, os.path.join(T, "exp_v3fail_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            V3_CHECK_IMPL = old_v3_exp
        Rexp = json.load(open(os.path.join(T, "exp_v3fail_out", "sweep_toy.json"), encoding="utf-8"))
        ck("N9 Q3 실제 수출 주 셀 V3 (ps_bonds_check · dip_region) 재검증 실패 → V3 인계 차단 (ready=False)",
           rc_exp == 0 and all(Rexp["v3_inputs"][k]["ready"] is False and Rexp["v3_inputs"][k]["status"] == OPEN_HOLD
                               and Rexp["v3_inputs"][k]["file"] is None for k in B.GBS),
           {k: Rexp["v3_inputs"][k] for k in B.GBS})

        # Q6 음례: 열린 상태 이완 미수렴 · 두께 미판정 → V3 인계 차단 (ready=False · file=None)
        def rj_open_unconv(at, calc_, d, job, meta, quiet=False, count=None, exec_fp=None):
            raw, fin = rj0(at, calc_, d, job, meta, quiet=quiet, count=count, exec_fp=exec_fp)
            return ({**raw, "converged_fmax": False} if job.endswith("_open") else raw), fin
        globals()["relax_job"] = rj_open_unconv
        try:
            rc_ou, _ = sweep(cpath, os.path.join(T, "open_unconv_out"), calc_kind="lj", device="cpu", quiet=True)
        finally:
            globals()["relax_job"] = rj0
        Rou = json.load(open(os.path.join(T, "open_unconv_out", "sweep_toy.json"), encoding="utf-8"))
        ck("N9 Q6 열린 셀 미수렴 / 두께 미판정 → main=None · V3 인계 차단 (ready=False · status=보류 · main_bound 없음)",
           rc_ou == 0 and all(Rou["W"][k]["W_sep_uma_J_m2"] is None and Rou["W"][k]["thick_pass"] is None
                              and Rou["main_cell"][k] is None and Rou["v3_inputs"][k]["ready"] is False
                              and Rou["v3_inputs"][k]["status"] == OPEN_HOLD and Rou["v3_inputs"][k]["file"] is None
                              and not os.path.exists(os.path.join(T, "open_unconv_out", "states", f"toy_W{GB_NUM[k]}_main_bound.json"))
                              for k in B.GBS),
           {k: (Rou["W"][k].get("thick_pass"), Rou["main_cell"][k], Rou["v3_inputs"][k].get("ready")) for k in B.GBS})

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
        ck("P7 V3b manifest = 개정 2 · 셋 규칙 · σ̄ 표지 · Q1 면 내 상대량 · 상태마다 섞임/in_sha256 · R1 미지원 정책", man["amendment"] == B.AMEND2
           and man["selection"] == V3B_SELECT and man["sigma_bar_label"] == SIGMA_BAR_LABEL and SIGMA_BAR_LABEL in man["gate"]["metric"]
           and man["sigma_bar_rel_scope"] == SIGMA_BAR_REL_SCOPE and man["cross_plane_comparable"] is False
           and all("mixing" in r_ and _is_sha256(r_.get("in_sha256")) for r_ in man["states"])
           and "재시도 미지원" in man["r1"] and man["r1_policy"]["shared_relax_r1_compatible"] is False
           and man["v3b_terms"] == R["v3b_terms"], man.get("amendment"))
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
        def mk_probe(tag_, steps=None, fins=None, sums_edit=None, no_probe=False, copy_pp=True):
            pd_ = os.path.join(T, f"probe_{tag_}")
            os.makedirs(pd_)
            sm = open(os.path.join(vd, "SHA256SUMS"), encoding="utf-8").read()
            if sums_edit:
                sm = sm.replace(sums_edit, "0" * 64)
            open(os.path.join(pd_, "SHA256SUMS"), "w", encoding="utf-8").write(sm)
            if copy_pp:
                shutil.copyfile(os.path.join(vd, "PSEUDO_SHA256"), os.path.join(pd_, "PSEUDO_SHA256"))
            if not no_probe:
                L = [f"STEP={t_} NGPU=3 EST_GB=15.55 TOTAL_GB=15.55 SMI_MAX_MIB=4096 ITER=2 R0_GB=17.25 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=—"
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
                               ("f2", {"fins": ["NGPU=3 PER_CARD_GB=17.25 BASIS=a", "NGPU=3 PER_CARD_GB=17.25 BASIS=b"]}, "끝 줄 둘"),
                               ("fx", {"fins": ["NGPU=5 PER_CARD_GB=17.25 BASIS=a"]}, "끝 줄 꼴이 틀림 (NGPU 5)"),
                               ("np", {"no_probe": True}, "r0_probe.txt 없음"),
                               ("g4", {"fins": ["NGPU=4 PER_CARD_GB=17.25 BASIS=mismatch"]}, "STEP NGPU=3 ≠ 끝 줄 NGPU=4"),
                               ("mx", {"fins": ["NGPU=3 PER_CARD_GB=16.00 BASIS=low"]}, "끝 줄 PER_CARD_GB ≠ max(STEP R0_GB)")):
            ck(f"N7 --r0_from {what} → 거부", raises(lambda: v3b_prepare(sealed_, hsw, os.path.join(T, f"v3b_n{tag_}"), r0_from=mk_probe(tag_, **kw), allow_mock=True)))
        # Codex FG Q8 반례: 3 GPU 한도 초과 STEP + 4 GPU 통과 요약
        pd_over = mk_probe("over34")
        open(os.path.join(pd_over, "r0_probe.txt"), "w", encoding="utf-8").write(
            "\n".join(f"STEP={t_} NGPU=3 RESULT=over LIMIT_GB=23 R0_GB=26" for t_ in vtags) + "\nNGPU=4 PER_CARD_GB=19 BASIS=test-only\n")
        ck("N7 Q8 R0 반례: 3-GPU 한도 초과 STEP + 4-GPU 통과 요약 → 거부",
           raises(lambda: v3b_prepare(sealed_, hsw, os.path.join(T, "v3b_nover34"), r0_from=pd_over, allow_mock=True)))
        pd_res = mk_probe("resfail")
        open(os.path.join(pd_res, "r0_probe.txt"), "w", encoding="utf-8").write(
            "\n".join(f"STEP={t_} NGPU=3 EST_GB=15.55 TOTAL_GB=15.55 SMI_MAX_MIB=4096 ITER=2 RESULT=넘음 LIMIT_GB=23 R0_GB=17.25" for t_ in vtags)
            + "\nNGPU=3 PER_CARD_GB=17.25 BASIS=bad-res\n")
        ck("N7 Q8 R0 STEP RESULT ≠ '통과' → 거부",
           raises(lambda: v3b_prepare(sealed_, hsw, os.path.join(T, "v3b_nresfail"), r0_from=pd_res, allow_mock=True)))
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

        def sids_rank3(i_, path):      # 상태 파일 meta sid 를 순위 앞 셋에 맞춘다 (V3b 셋 점검만 걸리게)
            J = json.load(open(path, encoding="utf-8"))
            J["meta"]["sid"] = rk[i_ - 1]
            _dump(path, J)

        def swap_23_files(i_, path):   # 2 · 3 번째 상태 파일 meta sid 를 맞바꾼다 (v3b != want 만 걸리게)
            if i_ in (2, 3):
                src_i = 3 if i_ == 2 else 2
                shutil.copyfile(os.path.join(o1, "states", f"toy_v3b_{src_i}.json"), path)

        negs = (("calc", {"calc": "lj"}, Refuse, "계산기 lj"),
                ("plane", {"plane": "toy"}, Refuse, "면 toy (111 아님)"),
                ("schema", {"mod": lambda R2: R2.update(schema="x")}, Refuse, "봉인 꼴"),
                ("verdict", {"mod": lambda R2: R2.update(verdict="후보 0 — 훑을 것 없음")}, Refuse, "봉인 판정 '후보 0'"),
                ("bulk", {"mod": lambda R2: R2["bulk"].update(sha256="0" * 64)}, BulkRefuse, "봉인 벌크 sha256 ≠ comp1"),
                ("nobulk", {"mod": lambda R2: R2.pop("bulk")}, BulkRefuse, "봉인에 벌크 기록 없음"),
                ("two", {"mod": lambda R2: R2.update(v3b=rk[:2])}, Refuse, "V3b 둘"),
                ("order", {"mod": lambda R2: R2.update(v3b=[rk[0], rk[2], rk[1]])}, Refuse, "V3b 순서 ≠ 순위"),
                ("order23", {"mod": lambda R2: R2.update(v3b=[R["v3b"][0], R["v3b"][2], R["v3b"][1]]), "fmod": swap_23_files}, Refuse, "V3b 2·3 순위 맞바꿈 (상태 파일도 맞춤 · v3b != want)"),
                ("convstr", {"mod": lambda R2: [s_.update(converged="false") for s_ in R2["states"] if s_.get("kind") == "다듬기 전 (기록만)"][:1]}, Refuse, "V3b 봉인 상태 converged 문자열 'false'"),
                ("chosen", {"mod": lambda R2: R2["choice"].update(chosen=rk[1])}, Refuse, "고른 상태 ≠ 순위 1"),
                ("unconv", {"mod": lambda R2: [s_.update(converged=False) for s_ in R2["states"] if s_["sid"] == R["v3b"][1]]}, Refuse, "V3b 상태 미수렴"),
                ("rank3", {"mod": lambda R2: R2.update(v3b=rk[:3])}, Refuse, "V3b = 순위 앞 셋 (개정 1 꼴)"),
                ("rank3m", {"mod": lambda R2: R2.update(v3b=rk[:3]), "fmod": sids_rank3}, Refuse, "V3b = 순위 앞 셋 (개정 1 꼴 · 상태 파일 sid 도 맞춤)"),
                ("amend", {"mod": lambda R2: R2.update(amendment=B.AMEND1)}, Refuse, "봉인 개정 1"),
                ("schema1", {"mod": lambda R2: R2.update(schema="gb_theta_uma_sweep/v1")}, Refuse, "봉인 꼴 v1 (개정 1)"),
                ("noarea", {"mod": lambda R2: R2["settings"].pop("area_A2")}, Refuse, "봉인 넓이 없음 (V3b 셋을 다시 못 셈)"),
                ("truncrk", {"mod": lambda R2: R2["states"].append({**R2["states"][0], "sid": "ref_t9_hidden", "cid": "ref_t9_hidden", "group": "ref_t9", "term": 9, "kind": "다듬음", "converged": True, "E_eV": min(x_["E_eV"] for x_ in R2["states"]) - 1.0})}, Refuse, "Q8 실제 적격 최저 상태를 choice.ranked 에서 누락 (전체 얇은 상태 재계산 불일치)"),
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

        def fake_out(path, e_ry, nat=16, conv=True, done=True, n_bang=1, final=False, in_path=None, tag_name=None, omit_geom=False, dual_coords=False, bad_cryst=False):
            L = ["     Program PWSCF v.7.4.1 starts on  9Dec2026 at  0: 0: 0 "]
            if tag_name is not None:
                L.append(f"     Reading input from {tag_name}.in")
            elif in_path is not None:
                L.append(f"     Reading input from {os.path.basename(in_path)}")
            if in_path is not None and not omit_geom:
                sy_, xyz_, cell_ = parse_pw_in(in_path)
                alat_A_ = float(np.linalg.norm(cell_[0]))
                alat_bohr_ = alat_A_ / G.BOHR_A
                L.append(f"     lattice parameter (alat)  = {alat_bohr_:12.6f}  a.u.")
                L.append(f"     number of atoms/cell      = {nat:12d}")
                L.append("     crystal axes: (cart. coord. in units of alat)")
                for r_i in range(3):
                    ax_ = cell_[r_i] / alat_A_
                    L.append(f"               a({r_i + 1}) = ( {ax_[0]:10.6f} {ax_[1]:10.6f} {ax_[2]:10.6f} )")
                L.append("   Cartesian axes")
                L.append("     site n.     atom                  positions (alat units)")
                for s_i, (el_, q_) in enumerate(zip(sy_, xyz_), start=1):
                    t_ = q_ / alat_A_
                    L.append(f"      {s_i:4d}        {el_:<3s}  tau({s_i:4d}) = ( {t_[0]:11.7f} {t_[1]:11.7f} {t_[2]:11.7f} )")
                if dual_coords:
                    cryst_ = xyz_ @ np.linalg.inv(cell_)
                    if bad_cryst:
                        cryst_[0, 2] += 0.05
                    L.append("   Crystallographic axes")
                    L.append("     site n.     atom                  positions (cryst. coord.)")
                    for s_i, (el_, c_) in enumerate(zip(sy_, cryst_), start=1):
                        L.append(f"      {s_i:4d}        {el_:<3s}  tau({s_i:4d}) = ( {c_[0]:10.7f} {c_[1]:10.7f} {c_[2]:10.7f} )")
            else:
                L.append(f"     number of atoms/cell      = {nat:12d}")
            L.append("     Self-consistent Calculation")
            L += [f"!    total energy              = {e_ry!r} Ry"] * n_bang
            L.append("     convergence has been achieved in  12 iterations" if conv else "     convergence NOT achieved after 300 iterations: stopping")
            if final:
                L.append(f"     Final energy              = {e_ry!r} Ry")
            if done:
                L.append("     JOB DONE.")
            open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")

        def write_receipt(jd, t_, rc_val=0, rt_sha=V3B_RUNTIME_SHA256, pp_sha=None, out_sha=None, in_sha=None):
            in_p = os.path.join(jd, t_ + ".in")
            out_p = os.path.join(jd, t_ + ".out")
            pp_p = os.path.join(jd, "PSEUDO_SHA256")
            txt_r = (f"STEP={t_}\nRC={rc_val}\nIN_SHA256={in_sha or _sha(in_p)}\n"
                     f"PP_SHA256={pp_sha or _sha(pp_p)}\nOUT_SHA256={out_sha or _sha(out_p)}\n"
                     f"RUNTIME_SHA256={rt_sha}\n")
            open(os.path.join(jd, t_ + ".receipt"), "w", encoding="utf-8").write(txt_r)

        def mk_job(tag_, es, src=None, write_done=True, write_receipts=True, **kw):
            jd = os.path.join(T, f"job_{tag_}")
            shutil.copytree(src or vr, jd)
            for i_, t_ in enumerate(vtags):
                if es[i_] is not None:
                    fake_out(os.path.join(jd, t_ + ".out"), es[i_], in_path=os.path.join(jd, t_ + ".in"), **(kw if i_ == 1 else {}))
                    if write_receipts:
                        write_receipt(jd, t_)
            if write_done:
                open(os.path.join(jd, "done.txt"), "w", encoding="utf-8").write("RC=0 WALL_S=1\n")
            return jd

        base = -1.0
        jp = mk_job("pass0", [base, base + dE(0.3), base + dE(0.5)])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            tb = v3b_judge(jp, out_json=os.path.join(T, "v3b_gate.json"))
        gj = open(os.path.join(T, "v3b_gate.json"), encoding="utf-8").read()
        ck("P7 판정: 고른 = DFT 최저 → 통과 · 화면 = 'V3b 통과' 한 줄 (숫자 없음 · 경로만)", tb["V3b_pass"] and tb["chosen_is_dft_min"]
           and buf.getvalue().startswith("V3b 통과") and not re.search(r"\d\.\d", buf.getvalue()), buf.getvalue())
        ck("P7 게이트 표 = σ̄ 차 · 순서 · D3 기록 (게이트 밖) · 에너지 칸 없음", not re.search(r'"E_|Ry"', gj) and tb["gates"]["V3b"]["threshold_J_m2"] == 0.02
           and tb["dft_order"] == vtags and tb["d3_record"]["in_gate"] is False and "order_with_d3" in tb["d3_record"], gj[:200])
        ck("P7 게이트 표 σ̄ 표지 '두 입계 다름 (평균)' (정의 · 게이트 · 머리) · 개정 2", tb["sigma_bar_label"] == SIGMA_BAR_LABEL and SIGMA_BAR_LABEL in tb["definition"]
           and SIGMA_BAR_LABEL in tb["gates"]["V3b"]["metric"] and tb["amendment"] == B.AMEND2, tb.get("sigma_bar_label"))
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
        try:
            v3b_judge(mk_job("nc2", e3_, conv=False), quiet=True)
            msg_ = ""
        except CannotJudge as e_:
            msg_ = str(e_)
        ck("N7 Q8 판정 못 함 (R1) 안내 = SCF R1 재시도 미지원 · 판정 불가 · 1저자 보고 (깨진 2 단계 위임 제거)",
           "재시도 미지원" in msg_ and "판정 불가" in msg_ and "1저자" in msg_ and "같이 쓴다" not in msg_, msg_[-240:])
        rj3 = subprocess.run([sys.executable, "-I", me, "v3b-judge", "--dir", os.path.join(T, "job_nc2")], capture_output=True, text=True, timeout=600)
        ck("N7 Q8 명령줄 v3b-judge · R1 → 종료 3 · 화면에 SCF R1 재시도 미지원 안내",
           rj3.returncode == 3 and "재시도 미지원" in rj3.stdout and "판정 불가" in rj3.stdout, (rj3.returncode, rj3.stdout[-200:]))
        # Q8 반례 1: 같은 원자 수 완결 출력 두 개 교환 → 거부 (판정 뒤집힘 차단)
        j_sw = mk_job("swap_out", [base, base + dE(0.3), base + dE(0.5)])
        b0_ = open(os.path.join(j_sw, vtags[0] + ".out"), "rb").read()
        b1_ = open(os.path.join(j_sw, vtags[1] + ".out"), "rb").read()
        open(os.path.join(j_sw, vtags[0] + ".out"), "wb").write(b1_)
        open(os.path.join(j_sw, vtags[1] + ".out"), "wb").write(b0_)
        ck("N7 Q8 동일 원자 수 출력 교환 → 거부 (판정 뒤집힘 차단)", raises(lambda: v3b_judge(j_sw, quiet=True)))
        # Q8 반례 2: Reading input from 파일명만 위조하고 좌표는 다른 상태 출력 → 원자 좌표 대조에서 거부
        j_sp = mk_job("spoof_name", [base, base + dE(0.3), base + dE(0.5)])
        t1_spoof = open(os.path.join(j_sp, vtags[1] + ".out"), encoding="utf-8").read().replace(vtags[1] + ".in", vtags[0] + ".in")
        open(os.path.join(j_sp, vtags[0] + ".out"), "w", encoding="utf-8").write(t1_spoof)
        ck("N7 Q8 파일명 위조 + 다른 상태 좌표 출력 → 원자 좌표 결속 거부", raises(lambda: v3b_judge(j_sp, quiet=True)))
        # Q8 반례 2b: 파일명 · 셀 완전히 동일하고 원자 1 의 좌표만 0.05 alat 이동 → 원자 좌표 결속에서만 검출
        j_sc = mk_job("samecell_coord", [base, base + dE(0.3), base + dE(0.5)])
        p_sc0 = os.path.join(j_sc, vtags[0] + ".out")
        t_sc0 = open(p_sc0, encoding="utf-8").read()
        m_t1 = _QE_TAU.search(t_sc0)
        assert m_t1 is not None
        shifted_ln = m_t1.group(0).replace(m_t1.group(5), f"{float(m_t1.group(5)) + 0.05:.7f}", 1)
        open(p_sc0, "w", encoding="utf-8").write(t_sc0.replace(m_t1.group(0), shifted_ln, 1))
        ck("N7 Q8 동일 파일명 · 동일 셀 · 원자 좌표 불일치 출력 → 거부", raises(lambda: v3b_judge(j_sc, quiet=True)))
        # Q8 반례 3: 셀/좌표 머리 없는 출력 → 입력 결속 불가 거부
        ck("N7 Q8 QE 셀/좌표 머리 없는 출력 → 거부", raises(lambda: v3b_judge(mk_job("nogeom", e3_, omit_geom=True), quiet=True)))
        # Q8 반례 4: 한 태그 3 번 반복 manifest (단일 출력으로 통과 시도) → 거부
        j_dup = mk_job("dup_tag", e3_)
        mjd = json.load(open(os.path.join(j_dup, "manifest.json"), encoding="utf-8"))
        mjd["states"] = [dict(mjd["states"][0]), dict(mjd["states"][0]), dict(mjd["states"][0])]
        mtxd = json.dumps(mjd, ensure_ascii=False, indent=1) + "\n"
        open(os.path.join(j_dup, "manifest.json"), "w", encoding="utf-8").write(mtxd)
        sld = [ln if not ln.rstrip().endswith("manifest.json") else f"{G.sha256_text(mtxd)}  manifest.json"
               for ln in open(os.path.join(j_dup, "SHA256SUMS"), encoding="utf-8").read().strip().split("\n")]
        open(os.path.join(j_dup, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sld) + "\n")
        ck("N7 Q8 한 태그 3 번 반복 manifest → 거부", raises(lambda: v3b_judge(j_dup, quiet=True)))
        # Q8 반례 5: manifest mock 에 문자열 'false' → 거부
        j_mb = mk_job("mock_str", e3_)
        mjmb = json.load(open(os.path.join(j_mb, "manifest.json"), encoding="utf-8"))
        mjmb["mock"] = "false"
        mtxmb = json.dumps(mjmb, ensure_ascii=False, indent=1) + "\n"
        open(os.path.join(j_mb, "manifest.json"), "w", encoding="utf-8").write(mtxmb)
        slmb = [ln if not ln.rstrip().endswith("manifest.json") else f"{G.sha256_text(mtxmb)}  manifest.json"
                for ln in open(os.path.join(j_mb, "SHA256SUMS"), encoding="utf-8").read().strip().split("\n")]
        open(os.path.join(j_mb, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(slmb) + "\n")
        ck("N7 Q8 manifest mock 문자열 'false' → 거부", raises(lambda: v3b_judge(j_mb, quiet=True)))
        jx = mk_job("sum", e3_)
        open(os.path.join(jx, "02_v3b_2.in"), "a", encoding="utf-8").write(" ")
        ck("N7 판정: 입력이 봉인과 다름 (SHA256SUMS) → 거부", raises(lambda: v3b_judge(jx, quiet=True)))
        jx_r0 = mk_job("sum_r0", e3_)
        open(os.path.join(jx_r0, "R0.txt"), "a", encoding="utf-8").write("# tampered\n")
        ck("N7 판정: R0.txt 가 봉인 (SHA256SUMS) 과 다름 → 거부", raises(lambda: v3b_judge(jx_r0, quiet=True)))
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

        # ── FJ R2 통합 회귀시험 (P0-2 · P0-3 · P1-5 · P1-6 · P1-7 · P2-10 · P3)
        # FJ P0-3 & P1-7: PSEUDO_SHA256 봉인 · 정본 PP 핀 · 러너 실패/영수증/런타임 검증
        ck("P7 FJ P1-7 v3b-prepare SHA256SUMS 에 PSEUDO_SHA256 포함 · 정본 런타임 SHA 일치",
           "PSEUDO_SHA256" in _sums(os.path.join(vr, "SHA256SUMS"))
           and _sha(os.path.join(REPO, "tools", "lib", "qe_gpu_runtime.sh")) == V3B_RUNTIME_SHA256)
        j_fail17 = mk_job("fj_fail17", e3_)
        open(os.path.join(j_fail17, "done.txt"), "w", encoding="utf-8").write("RC=17 WALL_S=1\n")
        open(os.path.join(j_fail17, "STOPPED.txt"), "w", encoding="utf-8").write("STOP 03_v3b_3 rc=17\n")
        os.remove(os.path.join(j_fail17, vtags[-1] + ".receipt"))
        ck("N7 FJ P0-3 러너 실패 (RC=17 · STOPPED.txt · 영수증 2/3 · 출력은 깨끗) → 거부",
           raises(lambda: v3b_judge(j_fail17, quiet=True)))
        j_stop = mk_job("fj_stopped", e3_)
        open(os.path.join(j_stop, "STOPPED.txt"), "w", encoding="utf-8").write("STOP\n")
        ck("N7 FJ P0-3 STOPPED.txt 존재 (done RC=0 · 영수증 3/3) → 거부", raises(lambda: v3b_judge(j_stop, quiet=True)))
        j_rc1 = mk_job("fj_done_rc1", e3_)
        open(os.path.join(j_rc1, "done.txt"), "w", encoding="utf-8").write("RC=1 WALL_S=1\n")
        ck("N7 FJ P0-3 done.txt RC≠0 (STOPPED 없음 · 영수증 3/3) → 거부", raises(lambda: v3b_judge(j_rc1, quiet=True)))
        j_norcpt = mk_job("fj_norcpt", e3_)
        os.remove(os.path.join(j_norcpt, vtags[-1] + ".receipt"))
        ck("N7 FJ P0-3 태그 3 영수증 누락 (done RC=0 · STOPPED 없음) → 거부", raises(lambda: v3b_judge(j_norcpt, quiet=True)))
        j_stale = mk_job("fj_stale_out", e3_)
        fake_out(os.path.join(j_stale, vtags[0] + ".out"), base + dE(0.5), in_path=os.path.join(j_stale, vtags[0] + ".in"))
        ck("N7 FJ P0-3 완료 후 출력 에너지만 변조 (낡은 영수증 OUT_SHA256 불일치) → 거부",
           raises(lambda: v3b_judge(j_stale, quiet=True)))
        j_badpp_r = mk_job("fj_badpp_rcpt", e3_)
        write_receipt(j_badpp_r, vtags[0], pp_sha="0" * 64)
        ck("N7 FJ P0-3 영수증 PP_SHA256 불일치 → 거부", raises(lambda: v3b_judge(j_badpp_r, quiet=True)))
        j_badrt = mk_job("fj_badrt", e3_)
        for t_ in vtags:
            write_receipt(j_badrt, t_, rt_sha="1" * 64)
        ck("N7 FJ P0-3 영수증 RUNTIME_SHA256 ≠ 정본 qe_gpu_runtime.sh → 거부",
           raises(lambda: v3b_judge(j_badrt, quiet=True)))
        j_fakepp = mk_job("fj_fakepp", e3_)
        fake_pp_txt = "".join(f"{'f' * 64}  {k_}\n" for k_ in sorted(V3B_PSEUDO_SHA256))
        open(os.path.join(j_fakepp, "PSEUDO_SHA256"), "w", encoding="utf-8").write(fake_pp_txt)
        ck("N7 FJ P1-7 PSEUDO_SHA256 교체 시 SHA256SUMS 불일치 → 거부", raises(lambda: v3b_judge(j_fakepp, quiet=True)))
        sl_fp = [ln if not ln.rstrip().endswith("PSEUDO_SHA256") else f"{G.sha256_text(fake_pp_txt)}  PSEUDO_SHA256"
                 for ln in open(os.path.join(j_fakepp, "SHA256SUMS"), encoding="utf-8").read().strip().split("\n")]
        open(os.path.join(j_fakepp, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sl_fp) + "\n")
        for t_ in vtags:
            write_receipt(j_fakepp, t_, pp_sha=G.sha256_text(fake_pp_txt))
        ck("N7 FJ P1-7 PSEUDO_SHA256 · SHA256SUMS · 영수증을 가짜 PP 로 일관 재봉인해도 정본 PP 핀으로 거부",
           raises(lambda: v3b_judge(j_fakepp, quiet=True)))
        # manifest 에 pseudo_sha256/pseudo_list_sha256 이 없는 경우에도 _verify_v3b_pseudo_file 의 정본 4종 PP 핀이 독립적으로 거부
        mj_fp = json.load(open(os.path.join(j_fakepp, "manifest.json"), encoding="utf-8"))
        mj_fp.pop("pseudo_sha256", None); mj_fp.pop("pseudo_list_sha256", None)
        mtxt_fp = json.dumps(mj_fp, ensure_ascii=False, indent=1) + "\n"
        open(os.path.join(j_fakepp, "manifest.json"), "w", encoding="utf-8").write(mtxt_fp)
        sl_fp2 = [ln if not ln.rstrip().endswith("manifest.json") else f"{G.sha256_text(mtxt_fp)}  manifest.json"
                  for ln in open(os.path.join(j_fakepp, "SHA256SUMS"), encoding="utf-8").read().strip().split("\n")]
        open(os.path.join(j_fakepp, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sl_fp2) + "\n")
        ck("N7 FJ P1-7 manifest PP 칸 제거 + 가짜 PP 재봉인 → _verify_v3b_pseudo_file 정본 PP 핀으로 거부",
           raises(lambda: v3b_judge(j_fakepp, quiet=True)))
        # FJ P3: 이중 좌표표 (Cartesian + Crystallographic) 통과 · 결정좌표 변조 거부 · 보관 QE 7.4.1 원자료 결속
        j_dual = mk_job("fj_dual", e3_, dual_coords=True)
        ck("P7 FJ P3 QE 이중 좌표표 (alat + cryst) 출력 → 중복 계수 없이 통과",
           v3b_judge(j_dual, quiet=True)["V3b_pass"] is True)
        j_dual_bad = mk_job("fj_dual_bad", e3_, dual_coords=True, bad_cryst=True)
        ck("N7 FJ P3 QE 이중 좌표표 중 cryst 좌표 변조 → 거부", raises(lambda: v3b_judge(j_dual_bad, quiet=True)))
        # FJ P1-6: 미등록 kind 상태가 낮은 후보를 숨기는 공격 → 거부
        p_uk, h_uk = reseal("fj_unk_kind", mod=lambda R2: R2["states"].append(
            {**R2["states"][0], "sid": "extra_unk", "cid": "extra_unk", "group": "ref_t9", "term": 9, "kind": "이완?", "converged": True, "E_eV": -9999.0}))
        ck("N7 FJ P1-6 V3b 봉인 미등록 상태 kind ('이완?') → 거부", raises(lambda: v3b_states(p_uk, h_uk)))
        # FJ P0-2 & P1-6: 실제 build --plane 210 → sweep --preflight 종단 통과 · 후보 누락 · separable 위조 · 면외 이동 거부
        b210_dir = os.path.join(T, "real_210")
        rb210 = subprocess.run([sys.executable, "-I", os.path.join(HERE, "gb_csl_bicrystal.py"), "build", "--plane", "210", "--out", b210_dir],
                               capture_output=True, text=True, timeout=180)
        p210 = os.path.join(b210_dir, "candidates_210.json")
        ck("P6 FJ P0-2 실제 build --plane 210 → sweep --preflight 종단 통과",
           rb210.returncode == 0 and sweep(p210, None, want_sha=_sha(p210), preflight=True, quiet=True) == (0, None), rb210.stderr[-200:])
        c210_orig = json.load(open(p210, encoding="utf-8"))
        si210 = next(i_ for i_, g_ in enumerate(c210_orig["sets"]) if g_["translations"])
        c210_miss = json.loads(json.dumps(c210_orig))
        c210_miss["sets"][si210]["translations"].pop()
        p210_miss = os.path.join(T, "c210_miss.json"); _dump(p210_miss, c210_miss)
        ck("N6 FJ P1-6 등록 면 (210) 후보 12 개 중 1 개 누락 → preflight 거부",
           raises(lambda: sweep(p210_miss, None, want_sha=_sha(p210_miss), preflight=True, quiet=True)))
        c210_sep = json.loads(json.dumps(c210_orig))
        k_false = next(k_ for k_, v_ in c210_sep["sets"][si210]["separable_delta0"].items() if v_ is False)
        c210_sep["sets"][si210]["separable_delta0"][k_false] = True
        p210_sep = os.path.join(T, "c210_sep.json"); _dump(p210_sep, c210_sep)
        ck("N6 FJ P1-6 기하 그대로 두고 separable_delta0 만 True 로 위조 → 거부",
           raises(lambda: sweep(p210_sep, None, want_sha=_sha(p210_sep), preflight=True, quiet=True)))
        c_tsep = toy_candidates()
        c_tsep["sets"][0]["separable_delta0"][B.GB_MID] = False
        p_tsep = os.path.join(T, "cand_toy_sep.json"); _dump(p_tsep, c_tsep)
        ck("N6 FJ P1-6 비등록 면 (toy) 에서도 separable_delta0 기하 불일치 위조 → 거부", raises(lambda: load_candidates(p_tsep)))
        c_tz = toy_candidates()
        c_tz["sets"][0]["translations"][0]["t_A"] = [0.0, 0.0, 1.0]
        p_tz = os.path.join(T, "cand_tz.json"); _dump(p_tz, c_tz)
        ck("N6 FJ P1-6 면외 이동 벡터 t_z ≠ 0 → 거부", raises(lambda: load_candidates(p_tz)))
        # FJ P1-5: rigid.jsonl 행별 지문 누락/외부 이식/격자 외 δ/중복 키 거부 + relax_job 외부 결과 쌍 거부 + 런타임 지문
        o_rg = os.path.join(T, "fj_rigid_base")
        os.makedirs(o_rg)
        shutil.copyfile(os.path.join(o1, "sweep_meta.json"), os.path.join(o_rg, "sweep_meta.json"))
        cid0_ = cands[0]["cid"]
        fp_o1 = json.load(open(os.path.join(o1, "sweep_meta.json"), encoding="utf-8"))["exec_fingerprint"]
        cfp_lj = _calc_fingerprint(calc)
        rg_valid0 = json.loads(open(os.path.join(o1, "rigid.jsonl"), encoding="utf-8").read().splitlines()[0])
        rg_no_fp = {k_: v_ for k_, v_ in rg_valid0.items() if k_ != "exec_fingerprint"}
        open(os.path.join(o_rg, "rigid.jsonl"), "w", encoding="utf-8").write(json.dumps(rg_no_fp, ensure_ascii=False) + "\n")
        ck("N6 FJ P1-5 rigid.jsonl 실행 지문 누락 행 (calc_fingerprint 는 일치) → 거부", raises(lambda: sweep(cpath, o_rg, calc_kind="lj", device="cpu", quiet=True)))
        d_oob_ = max(GAPS) + 1.0
        at_oob_, _ = build(C, cands[0], d_oob_)
        ih_oob_ = struct_hash(at_oob_)
        open(os.path.join(o_rg, "rigid.jsonl"), "w", encoding="utf-8").write(
            json.dumps({"cid": cid0_, "delta_A": d_oob_, "E_eV": -1.0, "init_structure_sha256": ih_oob_,
                        "exec_fingerprint": fp_o1, "calc_fingerprint": cfp_lj,
                        "row_sha256": _rigid_row_sha(fp_o1, cfp_lj, ih_oob_, cid0_, d_oob_, e_ev=-1.0)}) + "\n")
        ck("N6 FJ P1-5 rigid.jsonl 격자 외 delta_A → 거부", raises(lambda: sweep(cpath, o_rg, calc_kind="lj", device="cpu", quiet=True)))
        row_ok_rg = json.dumps(rg_valid0, ensure_ascii=False)
        open(os.path.join(o_rg, "rigid.jsonl"), "w", encoding="utf-8").write(row_ok_rg + "\n" + row_ok_rg + "\n")
        ck("N6 FJ P1-5 rigid.jsonl 중복 (cid, delta_A) 키 → 거부", raises(lambda: sweep(cpath, o_rg, calc_kind="lj", device="cpu", quiet=True)))
        rg_lines = [json.loads(x_) for x_ in open(os.path.join(o1, "rigid.jsonl"), encoding="utf-8").read().splitlines() if x_.strip()]
        ck("P6 FJ P1-5 정상 작성 rigid.jsonl 모든 행에 exec_fingerprint · calc_fingerprint 포함",
           bool(rg_lines) and all(r_.get("exec_fingerprint") == fp_o1 and r_.get("calc_fingerprint") == cfp_lj for r_ in rg_lines))
        rd_a, rd_b = os.path.join(T, "fj_rj_a"), os.path.join(T, "fj_rj_b")
        relax_job(x1, calc, rd_a, "jobA", {}, quiet=True, exec_fp="samefp")
        relax_job(x2, calc, rd_b, "jobB", {}, quiet=True, exec_fp="samefp")
        shutil.copyfile(os.path.join(rd_b, "raw_result.json"), os.path.join(rd_a, "raw_result.json"))
        shutil.copyfile(os.path.join(rd_b, "relaxed.extxyz"), os.path.join(rd_a, "relaxed.extxyz"))
        ck("N6 FJ P1-5 relax_job 외부 (raw_result.json · relaxed.extxyz) 쌍 복사 → 거부",
           raises(lambda: relax_job(x1, calc, rd_a, "jobA", {}, quiet=True, exec_fp="samefp")))
        # init.json 에 raw_result_sha256 없이 relaxed_extxyz_sha256 만 맞춘 경우에도 raw_result.json 의 job/init_structure_sha256 결속이 독립적으로 거부
        rd_a2 = os.path.join(T, "fj_rj_a2")
        shutil.copytree(rd_a, rd_a2)
        ia2 = json.load(open(os.path.join(rd_a2, "init.json"), encoding="utf-8"))
        ia2.pop("raw_result_sha256", None)
        ia2["relaxed_extxyz_sha256"] = _sha(os.path.join(rd_a2, "relaxed.extxyz"))
        _dump(os.path.join(rd_a2, "init.json"), ia2)
        ck("N6 FJ P1-5 relax_job init.json 해시만 맞춘 외부 raw_result.json (job/init 불일치) → 거부",
           raises(lambda: relax_job(x1, calc, rd_a2, "jobA", {}, quiet=True, exec_fp="samefp")))
        ci_fp0 = {"calc": "uma", "model": "uma-s-1p1", "task": "omat", "inference_settings": "default",
                  "checkpoint": {"sha256": "a" * 64}, "fairchem.core": "1.0", "torch": "2.0", "cuda": "12.1", "device": "cuda"}
        fp_rt0 = _exec_fingerprint("x", "111", ci_fp0, None)[0]
        ck("P6 FJ P1-5 _exec_fingerprint 가 fairchem/torch/cuda/device 변경에도 반응",
           all(fp_rt0 != _exec_fingerprint("x", "111", {**ci_fp0, k_: "other"}, None)[0] for k_ in ("fairchem.core", "torch", "cuda", "device")))
        # FJ P2-10: 봉인 전 중단 뒤 보류 재개 시 앞선 *_main_bound.json 잔존 파일 제거
        o_st = os.path.join(T, "fj_stale_exp")
        old_seal_fn = _seal
        globals()["_seal"] = lambda *a_, **k_: (_ for _ in ()).throw(RuntimeError("sim_stop"))
        try:
            sweep(cpath, o_st, calc_kind="lj", device="cpu", quiet=True)
        except RuntimeError:
            pass
        finally:
            globals()["_seal"] = old_seal_fn
        ck("P6 FJ P2-10 봉인 직전 중단 시 임시 main_bound 파일 생성 확인",
           all(os.path.isfile(os.path.join(o_st, "states", f"toy_W{GB_NUM[k_]}_main_bound.json")) for k_ in B.GBS))
        old_v3_st = V3_CHECK_IMPL
        _st_n = {"n": 0}
        def _v3_fail_on_replay(at_):
            _st_n["n"] += 1
            return {"ok": False, "why": "replay export fail"} if _st_n["n"] > 12 else {"ok": True, "why": None}
        V3_CHECK_IMPL = _v3_fail_on_replay
        try:
            rc_st, _ = sweep(cpath, o_st, calc_kind="lj", device="cpu", quiet=True)
        finally:
            V3_CHECK_IMPL = old_v3_st
        R_st = json.load(open(os.path.join(o_st, "sweep_toy.json"), encoding="utf-8"))
        ck("N6 FJ P2-10 보류 재개 시 앞선 미봉인 *_main_bound.json 잔존 파일 삭제 확인",
           rc_st == 0 and all(R_st["v3_inputs"][k_]["ready"] is False and R_st["v3_inputs"][k_]["file"] is None
                              and not os.path.exists(os.path.join(o_st, "states", f"toy_W{GB_NUM[k_]}_main_bound.json"))
                              for k_ in B.GBS))

        # ── FM R3 회귀 시험 (P0-1 · P0-2 · P1-3 · P1-5 · P1-6 · P2-8 · P2-9) ──
        # FM P0-1: make_calc_bound 가 로더 충돌 · 실제 읽은 바이트 SHA 불일치 · 계산기 다중 속성 경로를 첫 평가 전 거부
        orig_mc_fm = U.make_calc
        try:
            ckf_fm1, ckf_fm2 = os.path.join(T, "fm_a.pt"), os.path.join(T, "fm_b.pt")
            open(ckf_fm1, "wb").write(b"fm-primary")
            open(ckf_fm2, "wb").write(b"fm-other")
            base_fm = {"calc": "uma", "model": "uma-s-1p1", "task": "omat", "inference_settings": "default", "d3": "없음"}
            fm1_w = np.frombuffer(b"fm-primary", dtype=np.uint8).copy()
            fm1_wdig = U._canonical_weights_digest({"layer.weight": U._tensor_spec(fm1_w)})
            class _FmCalcAttr:
                checkpoint_path = ckf_fm1
                predictor = _types.SimpleNamespace(checkpoint_path=ckf_fm1, weights=fm1_w)
            class _FmCalcMulti:
                checkpoint_path = ckf_fm1
                model_path = ckf_fm2
                predictor = _types.SimpleNamespace(checkpoint_path=ckf_fm1, weights=fm1_w)
            fm1_sha = _sha(ckf_fm1)
            fm1_ev = {"load_unit": [], "torch_load": [ckf_fm1], "attr": [ckf_fm1], "io_ckpt_reads": [ckf_fm1],
                      "failed_loads": 0, "successful_loads": 1, "verified_load_kind": "torch_load", "verified_read_sha256": fm1_sha,
                      "checkpoint_weights_sha256": fm1_wdig, "active_model_weights_sha256": fm1_wdig,
                      "weights_match": True, "weight_param_count": 1, "checkpoint_weight_key_count": 1,
                      "missing_checkpoint_key_count": 0, "extra_live_buffer_keys": [],
                      "weight_transform": "state_dict->predictor.weights:single_param(layer.weight)"}
            U.make_calc = lambda kind, dev, d3, vram_cap_mib=None: (_FmCalcAttr(), {**base_fm, "loaded_checkpoint_conflicts": ["contradict"], "loaded_checkpoint_path": ckf_fm1,
                                                                                    "loaded_checkpoint_sha256": fm1_sha, "loaded_checkpoint_evidence": fm1_ev})
            ck("N3 FM P0-1 로더 충돌 기록 존재 시 계산기 속성이 있어도 즉시 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, dev, d3, vram_cap_mib=None: (_FmCalcAttr(), {**base_fm, "loaded_checkpoint_path": ckf_fm1, "loaded_checkpoint_sha256": "0" * 64,
                                                                                    "loaded_checkpoint_evidence": fm1_ev})
            ck("N3 FM P0-1 실제 읽은 체크포인트 바이트 sha256 ≠ 디스크 파일 (반환 전 교체) → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
            U.make_calc = lambda kind, dev, d3, vram_cap_mib=None: (_FmCalcMulti(), {**base_fm, "loaded_checkpoint_path": ckf_fm1, "loaded_checkpoint_sha256": fm1_sha,
                                                                                     "loaded_checkpoint_evidence": fm1_ev})
            ck("N3 FM P0-1 계산기 속성 다중 체크포인트 경로 (checkpoint_path ≠ model_path) → 거부", raises(lambda: make_calc_bound("uma", "cpu")))
        finally:
            U.make_calc = orig_mc_fm

        # FM P2-9: V1 유한 에너지 + NaN 힘 → 봉인 거부 (SlabError)
        orig_sp_fm = U.single_points
        try:
            def _sp_nan_force(structs_, calc_, out_, job_id="", quiet=False):
                rows_ = orig_sp_fm(structs_, calc_, out_, job_id=job_id, quiet=quiet)
                rows_[0]["forces_eV_A"][0][0] = float("nan")
                return rows_
            U.single_points = _sp_nan_force
            o_v1nf = os.path.join(T, "fm_v1_nanf")
            ck("N4 FM P2-9 V1 에너지 유한 · 힘 NaN → SlabError 거부 · 봉인 파일 없음",
               raises(lambda: v1_run(src0, o_v1nf, calc_kind="lj", device="cpu", quiet=True), SlabError)
               and not os.path.exists(os.path.join(o_v1nf, SEALED_V1)))
        finally:
            U.single_points = orig_sp_fm

        # FM P0-2: thick_decision 비유한 W 보류 + 두꺼운 열린 셀 NaN 에너지 시 승격/인계 0건 차단 + allow_nan=False
        td_nan = thick_decision(0.3, float("nan"))
        td_inf = thick_decision(0.3, float("inf"))
        ck("N1 FM P0-2 thick_decision NaN/Inf → 보류 (pass=None · main=None · ready=False)",
           td_nan["pass"] is None and td_nan["main"] is None and td_nan.get("ready") is False
           and td_inf["pass"] is None and td_inf["main"] is None and td_inf.get("ready") is False, (td_nan, td_inf))
        ck("N1 FM P0-2 _dump allow_nan=False → 비유한 JSON 직렬화 거부",
           raises(lambda: _dump(os.path.join(T, "fm_nan_dump.json"), {"x": float("nan")}), ValueError))
        from ase.calculators.calculator import Calculator as _FmCalc, all_changes as _fm_ch
        class _FmNanThickOpen(_FmCalc):
            implemented_properties = ["energy", "forces"]
            def __init__(self, n0, c0):
                super().__init__()
                self._n0, self._c0 = n0, c0
            def calculate(self, atoms=None, properties=("energy",), system_changes=_fm_ch):
                super().calculate(atoms, properties, system_changes)
                e_ = float("nan") if (len(atoms) > self._n0 and float(atoms.cell[2, 2]) > self._c0 + 16.0) else 0.0
                self.results = {"energy": e_, "forces": np.zeros_like(atoms.positions)}
        orig_mcb_fm = make_calc_bound
        o_nfth = os.path.join(T, "fm_nan_thick")
        globals()["make_calc_bound"] = lambda *a_, **kw_: (_FmNanThickOpen(C["n_atoms"], C["nd_A"] * 2), {"calc": "lj", "device": "cpu"})
        try:
            rc_nfth, _ = sweep(cpath, o_nfth, calc_kind="lj", device="cpu", quiet=True)
        finally:
            globals()["make_calc_bound"] = orig_mcb_fm
        R_nfth = json.load(open(os.path.join(o_nfth, "sweep_toy.json"), encoding="utf-8"))
        nfth_txt = open(os.path.join(o_nfth, "sweep_toy.json"), encoding="utf-8").read()
        ck("N9 FM P0-2 두꺼운 열린 셀 NaN 에너지 → 승격·인계 0건 보류 · JSON NaN 없음",
           rc_nfth == 0 and "NaN" not in nfth_txt and "Infinity" not in nfth_txt
           and all(R_nfth["main_cell"][k_] is None and R_nfth["v3_inputs"][k_]["ready"] is False
                   and len(R_nfth["v3_inputs"][k_].get("handoff_files_sha256", {})) == 0 for k_ in B.GBS))

        # FM P1-3: rigid.jsonl 행 스왑 · 에너지 변조 · 비겹침 위조 skip 거부 + relax_job init.json 해시 누락 폐기 후 재계산
        def _mk_rg_tamper(tag_t, mut_fn):
            od_ = os.path.join(T, f"fm_rg_{tag_t}")
            os.makedirs(od_)
            shutil.copyfile(os.path.join(o1, "sweep_meta.json"), os.path.join(od_, "sweep_meta.json"))
            rows_t = [json.loads(ln_) for ln_ in open(os.path.join(o1, "rigid.jsonl"), encoding="utf-8").read().splitlines() if ln_.strip()]
            mut_fn(rows_t)
            open(os.path.join(od_, "rigid.jsonl"), "w", encoding="utf-8").write("".join(json.dumps(x_, ensure_ascii=False) + "\n" for x_ in rows_t))
            return od_
        def _mut_swap(rows_t):
            i0 = next(i for i, r in enumerate(rows_t) if r["cid"] == cid0_ and "E_eV" in r)
            i1 = next(i for i, r in enumerate(rows_t) if r["cid"] == cid0_ and i != i0 and "E_eV" in r)
            rows_t[i0]["delta_A"], rows_t[i1]["delta_A"] = rows_t[i1]["delta_A"], rows_t[i0]["delta_A"]
        def _mut_e(rows_t):
            i0 = next(i for i, r in enumerate(rows_t) if r["cid"] == cid0_ and "E_eV" in r)
            rows_t[i0]["E_eV"] = rows_t[i0]["E_eV"] + 1.0
        def _mut_fskip(rows_t):
            i0 = next(i for i, r in enumerate(rows_t) if r["cid"] == cid0_ and "E_eV" in r)
            r0 = rows_t[i0]
            r0.pop("E_eV", None)
            r0["skip"] = "겹침 (다른 알갱이 쌍 < 1.5 Å)"
            r0["overlap_min_A"] = 0.5
            r0["row_sha256"] = _rigid_row_sha(r0["exec_fingerprint"], r0["calc_fingerprint"], r0["init_structure_sha256"],
                                              r0["cid"], r0["delta_A"], skip=r0["skip"], overlap_min_A=0.5)
        ck("N6 FM P1-3 rigid.jsonl 정상 간격 키 스왑 → 거부", raises(lambda: sweep(cpath, _mk_rg_tamper("swap", _mut_swap), calc_kind="lj", device="cpu", quiet=True)))
        ck("N6 FM P1-3 rigid.jsonl 에너지 값 변조 (동일 지문) → 거부", raises(lambda: sweep(cpath, _mk_rg_tamper("eng", _mut_e), calc_kind="lj", device="cpu", quiet=True)))
        ck("N6 FM P1-3 rigid.jsonl 해시 재계산 위조 겹침 skip → 기하 겹침 재검증 거부", raises(lambda: sweep(cpath, _mk_rg_tamper("fskip", _mut_fskip), calc_kind="lj", device="cpu", quiet=True)))
        rd_mh = os.path.join(T, "fm_rj_miss_hash")
        raw_mh0, _ = relax_job(x1, calc, rd_mh, "jobMH", {}, quiet=True, exec_fp="mhfp")
        rp_mh = os.path.join(rd_mh, "raw_result.json")
        ip_mh = os.path.join(rd_mh, "init.json")
        rmh_bad = json.load(open(rp_mh, encoding="utf-8"))
        rmh_bad["converged_fmax"] = False
        _dump(rp_mh, rmh_bad)
        imh_bad = json.load(open(ip_mh, encoding="utf-8"))
        imh_bad.pop("raw_result_sha256", None)
        _dump(ip_mh, imh_bad)
        cnt_mh = {"이어": 0, "새로": 0}
        raw_mh1, _ = relax_job(x1, calc, rd_mh, "jobMH", {}, quiet=True, count=cnt_mh, exec_fp="mhfp")
        ck("N6 FM P1-3 relax_job init.json raw_result_sha256 누락 → 미해시 캐시 폐기 후 재계산",
           raw_mh0["converged_fmax"] is True and raw_mh1["converged_fmax"] is True and cnt_mh["새로"] == 1 and cnt_mh["이어"] == 0, cnt_mh)

        # FM P1-6: 부모 없는 null 두께 상태 · 선택 상태 NaN · R0 0반복/0표본 · 원자료 모순 과소평가 · PSEUDO_SHA256 부재 거부
        p_thn, h_thn = reseal("fm_null_thick", mod=lambda R2: (
            R2["states"].append({**R2["states"][0], "sid": "ghost_thick", "cid": "ghost", "kind": "두께 탐침 (⑫ · 고르기 밖)"}),
            R2.setdefault("thickness", {}).__setitem__("ghost", None),
        ))
        ck("N7 FM P1-6 부모 없는 null 두께 탐침 상태 → 거부", raises(lambda: v3b_states(p_thn, h_thn, allow_mock=True)))
        p_nan_e = os.path.join(T, "fm_nan_state.json")
        R_nane = json.loads(open(sealed_, encoding="utf-8").read())
        R_nane["states"][0]["E_eV"] = float("nan")
        open(p_nan_e, "w", encoding="utf-8").write(json.dumps(R_nane, ensure_ascii=False))
        h_nane = _sha(p_nan_e)
        open(p_nan_e + ".sha256", "w", encoding="utf-8").write(f"{h_nane}  {os.path.basename(p_nan_e)}\n")
        ck("N7 FM P1-6 선택 상태 비유한 (NaN) 에너지 → 거부", raises(lambda: v3b_states(p_nan_e, h_nane, allow_mock=True)))
        pd_z0 = mk_probe("fm_z0")
        open(os.path.join(pd_z0, "r0_probe.txt"), "w", encoding="utf-8").write(
            "\n".join(f"STEP={t_} NGPU=3 EST_GB=15.55 TOTAL_GB=15.55 SMI_MAX_MIB=0 ITER=0 R0_GB=17.25 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=—" for t_ in vtags)
            + "\nNGPU=3 PER_CARD_GB=17.25 BASIS=zero-iter\n")
        ck("N7 FM P1-6 R0 0 반복 · 0 SMI 표본 탐침 → 거부", raises(lambda: v3b_prepare(sealed_, hsw, os.path.join(T, "v3b_fmz0"), r0_from=pd_z0, allow_mock=True)))
        pd_cu = mk_probe("fm_cu")
        open(os.path.join(pd_cu, "r0_probe.txt"), "w", encoding="utf-8").write(
            "\n".join(f"STEP={t_} NGPU=3 EST_GB=33.30 TOTAL_GB=33.30 SMI_MAX_MIB=4096 ITER=2 R0_GB=17.25 LIMIT_GB=23 RESULT=통과 END=시간끝 WALL_S=360 SYM=—" for t_ in vtags)
            + "\nNGPU=3 PER_CARD_GB=17.25 BASIS=underest\n")
        ck("N7 FM P1-6 R0 원자료 재계산 한도 초과 모순 과소평가 → 거부", raises(lambda: v3b_prepare(sealed_, hsw, os.path.join(T, "v3b_fmcu"), r0_from=pd_cu, allow_mock=True)))
        pd_nopp = mk_probe("fm_nopp", copy_pp=False)
        ck("N7 FM P1-6 R0 PSEUDO_SHA256 파일 부재 (SHA256SUMS 줄만 존재) → 거부", raises(lambda: v3b_prepare(sealed_, hsw, os.path.join(T, "v3b_fmnopp"), r0_from=pd_nopp, allow_mock=True)))

        # FM P1-5 & P2-8: V3b 면적 음수/과대 재봉인 · 순위↔승자 충돌 재봉인 · done.txt 한 줄 중복 RC · 실패 시 옛 판정 JSON 삭제
        def _reseal_man(jd_, mut_fn):
            mp_ = os.path.join(jd_, "manifest.json")
            md_ = json.load(open(mp_, encoding="utf-8"))
            mut_fn(md_)
            mtx_ = json.dumps(md_, ensure_ascii=False, indent=1) + "\n"
            open(mp_, "w", encoding="utf-8").write(mtx_)
            sl_ = [ln if not ln.rstrip().endswith("manifest.json") else f"{G.sha256_text(mtx_)}  manifest.json"
                   for ln in open(os.path.join(jd_, "SHA256SUMS"), encoding="utf-8").read().strip().split("\n")]
            open(os.path.join(jd_, "SHA256SUMS"), "w", encoding="utf-8").write("\n".join(sl_) + "\n")
        j_a_big = mk_job("fm_area_big", [base + dE(0.05), base, base + dE(0.3)])
        _reseal_man(j_a_big, lambda m_: m_.__setitem__("area_A2", m_["area_A2"] * 1000.0))
        ck("N7 FM P1-5 manifest 과대 양수 면적 로컬 재봉인 → 입력 격자 재계산 대조 거부", raises(lambda: v3b_judge(j_a_big, quiet=True)))
        j_a_neg = mk_job("fm_area_neg", [base + dE(0.05), base, base + dE(0.3)])
        _reseal_man(j_a_neg, lambda m_: m_.__setitem__("area_A2", -m_["area_A2"]))
        ck("N7 FM P1-5 manifest 음수 면적 로컬 재봉인 → 거부", raises(lambda: v3b_judge(j_a_neg, quiet=True)))
        j_rk = mk_job("fm_rank_swap", [base + dE(0.05), base, base + dE(0.3)])
        def _swap_win(m_):
            m_["states"][0], m_["states"][1] = m_["states"][1], m_["states"][0]
            m_["chosen_tag"] = m_["states"][0]["tag"]
            m_["v3b_terms"] = None
        _reseal_man(j_rk, _swap_win)
        ck("N7 FM P1-5 manifest 앞 두 행·선택 태그 교환 재봉인 (순위 충돌) → 거부", raises(lambda: v3b_judge(j_rk, quiet=True)))
        j_dup_rc = mk_job("fm_duprc", e3_)
        open(os.path.join(j_dup_rc, "done.txt"), "w", encoding="utf-8").write("RC=0 WALL_S=1 RC=7\n")
        ck("N7 FM P2-8 done.txt 한 줄 중복 RC (RC=0 WALL_S=1 RC=7) → 거부", raises(lambda: v3b_judge(j_dup_rc, quiet=True)))
        stale_out = os.path.join(T, "fm_stale_v3b_gates.json")
        v3b_judge(jp, out_json=stale_out, quiet=True)
        ck("P7 FM P2-8 사전 통과 JSON 생성 확인", os.path.isfile(stale_out))
        ck("N7 FM P2-8 거부 (rc=2) 시 기존 통과 판정 JSON 삭제",
           raises(lambda: v3b_judge(j_dup_rc, out_json=stale_out, quiet=True)) and not os.path.exists(stale_out))
        v3b_judge(jp, out_json=stale_out, quiet=True)
        ck("N7 FM P2-8 판정 못 함 (CannotJudge · rc=3) 시 기존 통과 판정 JSON 삭제",
           raises(lambda: v3b_judge(mk_job("fm_nc_stale", e3_, conv=False), out_json=stale_out, quiet=True), CannotJudge)
           and not os.path.exists(stale_out))

        D3_IMPL = ATM_IMPL = EQ4_IMPL = None
        import importlib.util
        e3, note = _d3({"b": (["Li"], [[0.0, 0.0, 0.0]], [[5.0, 0, 0], [0, 5.0, 0], [0, 0, 5.0]])})
        ck("P6 D3 길 = gb_rigid_separation.d3_geoms (dftd3 없으면 '없음')", (e3 is None and "없음" in note) if importlib.util.find_spec("dftd3") is None
           else isinstance(e3, dict), note)
    finally:
        D3_IMPL = ATM_IMPL = EQ4_IMPL = None
        CKPT_LEDGER = CKPT_LEDGER_DEFAULT
        shutil.rmtree(T, ignore_errors=True)
    print(f"selftest {ok}/{ok + bad} · 양성 {npn['P']} · 음성 {npn['N']} · {time.time() - t0:.0f} s")
    return 0 if bad == 0 else 1


# ─────────────────────────────── 돌연변이 ───────────────────────────────
def _mutants(names=None):
    """돌연변이마다 tools/wad 를 임시 폴더에 복사해 한 자리를 바꾸고 AST 검증 뒤 selftest 가 빨간불 (0 아닌 종료) 인지 (gb_csl_bicrystal 과 같은 꼴)."""
    import ast
    import tempfile
    todo = [m for m in MUTANTS if not names or any(m[0].startswith(x) for x in names)]
    rows = []
    for name, old, new in todo:
        with tempfile.TemporaryDirectory() as T:
            os.makedirs(os.path.join(T, "tools"))
            shutil.copytree(HERE, os.path.join(T, "tools", "wad"), ignore=shutil.ignore_patterns("__pycache__"))
            if os.path.isdir(os.path.join(REPO, "tools", "lib")):
                os.symlink(os.path.join(REPO, "tools", "lib"), os.path.join(T, "tools", "lib"))
            os.symlink(os.path.join(REPO, "db"), os.path.join(T, "db"))
            p = os.path.join(T, "tools", "wad", "gb_theta_uma.py")
            src = open(p, encoding="utf-8").read()
            code, sep, table = src.partition("\nMUTANTS = (")
            if code.count(old) != 1:
                rows.append((name, f"무효 (자리 {code.count(old)} 번)", False))
                print(f"  {rows[-1][1]:<20s} {name}", flush=True)
                continue
            mutated = code.replace(old, new) + sep + table
            try:
                ast.parse(mutated)
            except SyntaxError as e:
                rows.append((name, f"무효 (구문 오류: {e.msg})", False))
                print(f"  {rows[-1][1]:<20s} {name}", flush=True)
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)
    ap.add_argument("cmd", nargs="?", choices=("v1-run", "v1-judge", "sweep", "v3b-prepare", "v3b-judge"))
    ap.add_argument("--src", action=_OnceAction, help="v1-run: 1 단계 원자료 폴더 (NN_*.in · manifest.json · SHA256SUMS)")
    ap.add_argument("--out", action=_OnceAction, help="v1-run · sweep: 출력 폴더")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--calc", default="uma", choices=("uma", "lj", "emt"), help="lj · emt = 시험용 (봉인에 적힌다 · v1-judge 는 uma 봉인만 판정)")
    ap.add_argument("--preflight", action="store_true", help="입력 점검만 (계산기 안 부름 · 파일 안 씀)")
    ap.add_argument("--ckpt_sha256", action=_OnceAction,
                    help="v1-run (uma): 기대 체크포인트 sha256 (없으면 원장 기준_체크포인트) — 실제 계산기 결박 · 첫 평가 전 결박 잣대 (GM P2-d · kgy 실행기가 넘긴다) · "
                         "v1-judge: 실행 판의 원장 blob 값 — 작업 파일 원장 = 이 값 (GN P2-6 · 판정 블록이 넘긴다)")
    ap.add_argument("--driver_sha256", action=_OnceAction,
                    help="v1-judge: 실행 당시 드라이버 핀 (실행 판 PIN_CODE 의 gb_theta_uma.py sha256) — 봉인 최상위 driver_sha256 = 이 값 (GN P2-6 · 판정 블록이 넘긴다)")
    ap.add_argument("--sealed", action=_OnceAction)
    ap.add_argument("--sha256", action=_OnceAction)
    ap.add_argument("--dft_csv", action=_OnceAction, default=os.path.join(REPO, DFT_CSV_DEFAULT))
    ap.add_argument("--dft_result", action=_OnceAction, default=os.path.join(REPO, DFT_RESULT_DEFAULT))
    ap.add_argument("--v1_src", action=_OnceAction, default=os.path.join(REPO, V1_SRC_DEFAULT), help="v1-judge: 1 단계 정본 입력 폴더 (manifest.json · SHA256SUMS · 17 개 .in)")
    ap.add_argument("--json", action=_OnceAction, help="v1-judge: 게이트 표 JSON")
    ap.add_argument("--candidates", action=_OnceAction)
    ap.add_argument("--candidates_sha256", action=_OnceAction)
    ap.add_argument("--bulk_sha256", action=_OnceAction, default=B.COMP1_SHA256, help="sweep · v3b-prepare: 카드 벌크 comp1 V0 sha256 (개정 1 ① · 다르면 종료 8)")
    ap.add_argument("--sweep", action=_OnceAction, help="v3b-prepare: 봉인 훑기 sweep_111.json (--sha256 = 그 봉인 sha256)")
    ap.add_argument("--r0_from", action=_OnceAction, help="v3b-prepare: R0 탐침 잡 폴더 (r0_probe.txt · SHA256SUMS) — 끝 줄을 새 폴더 R0.txt 에 옮긴다")
    ap.add_argument("--dir", action=_OnceAction, help="v3b-judge: V3b 계산 폴더 (run_gb_relax_ibb.sbatch 잡 폴더 · NN_v3b_*.out)")
    ap.add_argument("--sweep_sha256", action=_OnceAction, help="v3b-judge: 승인 원본 봉인 sweep sha256 (지정 시 manifest.sweep.sha256 대조)")
    ap.add_argument("--sums_sha256", action=_OnceAction, help="v3b-judge: 승인 원본 V3b 입력 SHA256SUMS sha256 (지정 시 대조)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--mutants", nargs="*", metavar="접두어")
    raw_argv = sys.argv[1:]
    try:
        a = ap.parse_args()
    except SystemExit as exc:
        if exc.code not in (0, None) and ("v1-judge" in raw_argv):
            _cleanup_v1_judge_on_cli_error(raw_argv, ap)
        raise
    if a.selftest:
        return _selftest()
    if a.mutants is not None:
        return _mutants(a.mutants)
    try:
        if a.cmd == "v1-run":
            if not (a.src and (a.out or a.preflight)):
                ap.error("v1-run 에는 --src · --out 이 필요하다")
            v1_run(a.src, a.out, calc_kind=a.calc, device=a.device, preflight=a.preflight, want_ckpt_sha=a.ckpt_sha256)
            return 0
        if a.cmd == "v1-judge":
            if not (a.sealed and a.sha256):
                _cleanup_v1_judge_on_cli_error(raw_argv, ap)
                ap.error("v1-judge 에는 --sealed · --sha256 이 필요하다 (sha256 을 open_items · 카드에 먼저 적은 뒤)")
            t = v1_judge(a.sealed, a.sha256, a.dft_csv, a.dft_result, out_json=a.json, v1_src=a.v1_src,
                         want_driver_sha=a.driver_sha256, want_ckpt_sha=a.ckpt_sha256)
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
            t = v3b_judge(a.dir, out_json=a.json, want_sweep_sha=a.sweep_sha256, want_sums_sha=a.sums_sha256)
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
    ("m22 ⑦ ④ 걸리면 뺌 (개정 1 꼴)", "        acc.append(cid)\n    return acc, recs", "        if r.get(\"ok\"):\n            acc.append(cid)\n    return acc, recs"),
    ("m23 ⑥ 겹침 건너뛰기 끔", "if ov < B.OVERLAP_MIN:", "if False:"),
    ("m24 이어 돌리기 해시 무시", 'if I.get("init_sha256") == h:', "if True:"),
    ("m25 ⑨ 미수렴 뺌 끔", 'ok = sorted([s for s in states if s["converged"]]', "ok = sorted([s for s in states]"),
    ("m26 c ≠ c0 + δ 검사 끔", 'if abs(cell[2, 2] - (c0 + float(p["delta_A"]))) > 1e-6:', "if False:"),
    ("m27 주 점 데카르트 대조 끔", "if syms != s0 or np.abs(cell[:2] - c00[:2]).max() > PROBE_TOL or np.abs(xyz - x0).max() > PROBE_TOL:", "if False:"),
    ("m28 단위 검사 끔", 'if ua not in ("angstrom", "crystal"):', "if False:"),
    ("m29 가짜 계산기 봉인 판정 허용", '!= "uma" and not allow_mock:', '!= "uma" and False:'),
    ("m30 CSV sha256 대조 끔", "if want is None or dft_csv_sha != want:", "if False:"),
    ("m31 UMA 체크포인트 결박 끔", "        if not loaded:\n", "        if False:\n"),
    ("m32 이어 돌리기 끝 구조 sha256 무시", 'if R.get("relaxed_sha256") == x_sha and R.get("relaxed_extxyz_sha256") == x_sha:', "if True:"),
    ("m33 ⑨ 고른 꼴만 범위에 진 꼴 섞음", 'and variant_of.get(s) == chosen_variant]', "]"),
    ("m34 ⑧ 다듬음 미수렴이어도 다듬기 전 상태를 뺌", '        if raw["converged_fmax"]:\n            s0["kind"]', '        if True:\n            s0["kind"]'),
    ('m35 ① 벌크 게이트 끔 (후보 파일 sha256)', 'if got != want_bulk_sha:', 'if False:'),
    ('m36 ① --bulk_sha256 카드 결박 끔', 'if want_bulk_sha != B.COMP1_SHA256:', 'if False:'),
    ('m37 ① 훑기가 벌크 게이트를 안 부름', 'bulk = bulk_gate(C, want_bulk_sha)', 'bulk = C.get("bulk")'),
    ('m38 ① 벌크 거부 종료 8 → 2', 'return 8', 'return 2'),
    ('m39 V3b 섞이는 상태 뺌 (0b9f7ec3 꼴)', '            flags.append(f"V3b {sid}: 섞이는 상태', '            continue\n            flags.append(f"V3b {sid}: 섞이는 상태'),
    ('m40 V3b 봉인 sha256 대조 끔', 'if sha != got:', 'if False:'),
    ('m41 V3b 옆 파일 대조 끔', 'if side_h != got:', 'if False:'),
    ('m42 V3b \'봉인 끝\' 점검 끔', 'if R.get("verdict") != "봉인 끝":', 'if False:'),
    ('m43 V3b 계산기 uma 점검 끔', 'if not allow_mock and (R.get("calc") or {}).get("calc") != "uma":', 'if False:'),
    ('m44 V3b 면 111 점검 끔', 'if R.get("plane") != V3B_PLANE and not allow_mock:', 'if False:'),
    ('m45 V3b 봉인 벌크 점검 끔', 'if bsha != want_bulk_sha or want_bulk_sha != B.COMP1_SHA256:', 'if False:'),
    ('m46 V3b 셋 = 개정 2 ⑤ 셋 점검 끔', 'if len(v3b) != V3B_N or v3b != want:', 'if False:'),
    ('m47 V3b 고른 = 순위 1 점검 끔', 'if ch.get("chosen") != v3b[0]:', 'if False:'),
    ('m48 V3b 상태 converged 불리언 점검 끔', 'if not isinstance(st.get("converged"), bool):', 'if False:'),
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
    ('m65 V3b 판정 봉인 목록 점검 끔', 'if len(tags) != V3B_N or any(not isinstance(t, str) or t + ".in" not in listed for t in tags) or "manifest.json" not in listed or "R0.txt" not in listed or "PSEUDO_SHA256" not in listed or man.get("chosen_tag") != tags[0]:', 'if False:'),
    ('m66 V3b R1 점검 끔', 'good, w = G.r1_check(r, "scf")', 'good, w = True, []'),
    ('m67 V3b 원자 수 점검 끔', 'if mm is None or int(mm.group(1)) != nat:', 'if False:'),
    ("m68 V3b SCF 한 점 ('!' 하나) 점검 끔", 'if r["n_scf"] != 1:', 'if False:'),
    ('m69 V3b 이완 출력 점검 끔', 'if r["n_final_energy_lines"] or r["bfgs_converged"]:', 'if False:'),
    ('m70 V3b 문턱 0.02 → 0.2', 'V3B_TOL = 0.02 ', 'V3B_TOL = 0.2 '),
    ('m71 V3b σ 차 = ΔE/A (입계 둘 빠짐)', 'gap = (E[ch] - E[order[0]]) * G.RY_EV / (2.0 * A) * JM2', 'gap = (E[ch] - E[order[0]]) * G.RY_EV / A * JM2'),
    ('m72 V3b 최저 대신 최고와 맞댐', 'order = sorted(tags, key=lambda t: (E[t], t))', 'order = sorted(tags, key=lambda t: (-E[t], t))'),
    ('m73 v3b-judge 종료 못 넘음도 0', 'return 0 if t["V3b_pass"] else 1', 'return 0'),
    ('m74 σ̄ 표지 빠짐 (⑨ choose)', 'lab = {"sigma_bar_label": SIGMA_BAR_LABEL, "sigma_bar_def": B.SIGMA_BAR}', 'lab = {}'),
    ('m75 W 대표 = σ̄ 최저 (입계 갈림 안 봄)', 'ok = [s for s in ranked if openable[s][k]]', 'ok = list(ranked)'),
    ('m76 W② 를 ① 갈림으로 고름', 'ok = [s for s in ranked if openable[s][k]]', 'ok = [s for s in ranked if openable[s][B.GB_MID]]'),
    ('m77 못 엶 대신 순위 1', 'rec = {"sid": None, "status": OPEN_NO, "near": []}', 'rec = {"sid": ranked[0], "status": OPEN_YES, "near": [ranked[0]]}'),
    ('m78 열 수 있음 = 상태만 (끝면 섞임 무시)', 'op = {k: bool(tsep[k] and ssep[k]) for k in B.GBS}', 'op = {k: bool(ssep[k]) for k in B.GBS}'),
    ('m79 열 수 있음 = 끝면만 (이완 상태 섞임 무시)', 'op = {k: bool(tsep[k] and ssep[k]) for k in B.GBS}', 'op = {k: bool(tsep[k]) for k in B.GBS}'),
    ('m80 ① 도 셀 그대로 (c/2 안 옮김)', 'a_b, info_b = B.to_boundary(at, lab, gb)', 'a_b, info_b = B.to_boundary(at, lab, B.GB_EDGE)'),
    ('m81 V3b 셋 = 순위 앞 셋 (끝면 묶음 안 함)', 'first.setdefault(states[s]["group"], s)', 'first.setdefault(s, s)'),
    ('m82 V3b 같은 끝면 0.001 안 묶음', 'hit = next((k for k in kept if abs(sb[s] - sb[k]) <= tie + EPS), None)', 'hit = None'),
    ('m83 V3b 같은 끝면 문턱 0.001 → 0.1', 'V3B_TERM_TIE = 0.001 ', 'V3B_TERM_TIE = 0.1 '),
    ('m84 V3b 봉인 셋 점검이 개정 1 꼴 (순위 앞 셋)', 'if len(v3b) != V3B_N or v3b != want:', 'if len(v3b) != V3B_N or v3b != ranked[:V3B_N]:'),
    ('m85 후보 파일 개정 2 점검 끔', 'if C.get("schema") != CAND_SCHEMA or C.get("amendment") != B.AMEND2:', 'if False:'),
    ('m86 rot 후보도 받음', 'if rec["variant"] not in B.REPORT_VARIANTS and rec["translations"]:', 'if False:'),
    ('m87 V3b R1 미지원 안내를 깨진 2 단계 위임으로 되돌림', 'V3B_R1_NOTE = ("V3b (mode=v3b-scf) SCF R1 재시도 미지원 · 판정 불가 (멈추고 1저자에게 보고 — "',
     'V3B_R1_NOTE = ("다시 돌리기는 2 단계 R1 다시 돌리기 경로 (gb_rigid_separation) 를 같이 쓴다 · "'),
    ('m88 봉인 개정 2 점검 끔 (V3b)', 'if R.get("amendment") != B.AMEND2:', 'if False:'),
    ('m89 근접 = 순위 1 기준 (대표 아님)', 'r0 = srel[ok[0]]', 'r0 = srel[ranked[0]]'),
    ('m90 ⑦ ④ 기록 안 함', '        recs.append({"cid": cid, **r})\n', ''),
    ('m91 열기 · V3 입력을 대표 아닌 σ̄ 최저로', 'jobs = [(k, s) for k in B.GBS for s in po[k]["near"]]', 'jobs = [(k, s) for k in B.GBS for s in ch["near"]]'),
    ('m92 ⑫ 걸림이어도 W 를 얇은 셀로', '            if main[k] == "thick":', '            if False:'),
    ('m93 ⑫ 주 셀 파일을 늘 얇은 셀로', 'srcf = os.path.join(sd, f"{plane}_W{nk}_{mt}_{suf}{ext}")', 'srcf = os.path.join(sd, f"{plane}_W{nk}_thin_{suf}{ext}")'),
    ('m94 개정 3 Q7 V3 점검 건너뛰기 끔 (pick_open)', 'ok = [s for s in ok if (v3_ok.get(s) or {}).get(k) is True]', 'ok = list(ok)'),
    ('m95 개정 3 Q7 sweep 에 v3_ok 안 넘김', 'po = pick_open(ch["ranked"], {s: sep[s]["openable"] for s in ch["ranked"]}, ch["sigma_bar_rel_J_m2"], v3_ok=v3_ok_map)',
     'po = pick_open(ch["ranked"], {s: sep[s]["openable"] for s in ch["ranked"]}, ch["sigma_bar_rel_J_m2"], v3_ok=None)'),
    ('m96 개정 3 Q7 enforce_v3 끔', 'if enforce_v3:', 'if False:'),
    ('m97 Q10 v1_load 정본 17 개 sha256 대조 끔', 'if got_shas != ref_shas:', 'if False:'),
    ('m98 Q10 v1_judge 정본 17 개 inputs_sha256 대조 끔', 'if not isinstance(in_shas, dict) or in_shas != ref_shas:', 'if False:'),
    ('m99 Q10 다중 체크포인트 목록 거부 끔', 'if len(ck_obj) != 1:', 'if len(ck_obj) == 0:'),
    ('m100 Q1 sigma_bar_rel_scope 면 내 상대량 표지 빠짐', 'lab.update({"sigma_bar_rel_scope": SIGMA_BAR_REL_SCOPE, "sigma_bar_rel_note": SIGMA_BAR_REL_NOTE, "cross_plane_comparable": False})', 'pass'),
    ('m101 Q3 평행 이동 불변 실패 보류 끔', 'if not ti_ok:', 'if False:'),
    ('m102 Q3 실제 수출 주 셀 V3 재검증 끔', 'if enforce_v3 and (exp_v3 or {}).get("ok") is not True:', 'if False:'),
    ('m103 Q4 pick_open strict ok is True 를 is not False 로 약화', 'ok = [s for s in ok if (v3_ok.get(s) or {}).get(k) is True]', 'ok = [s for s in ok if (v3_ok.get(s) or {}).get(k) is not False]'),
    ('m104 Q4 두꺼운 셀 V3 점검 실패 승격 차단 끔', 'if enforce_v3 and (r2.get("v3_check") or {}).get("ok") is not True:', 'if False:'),
    ('m105 Q6 두께 미판정 시 주 셀을 thin 으로 되돌림', 'return {"pass": None, "main": None, "ready": False, "why": "W 가 없어 두께 판정 못 함 (미수렴 · 보류) — V3 인계 차단"}', 'return {"pass": None, "main": "thin", "ready": True, "why": "W 없음"}'),
    ('m106 Q6 두꺼운 셀 메타 boundary_centre_A 를 얇은 셀 값으로', '"boundary_centre_A": r2_open.get("boundary_centre_A")', '"boundary_centre_A": opened[k][rep]["boundary_centre_A"]'),
    ('m107 Q8 후보 separable_delta0 strict bool 검사 끔', 'if any(not isinstance(r["separable_delta0"][k], bool) for k in B.GBS):', 'if False:'),
    ('m108 Q8 후보 알갱이 재구성 불일치 거부 끔', 'if not grain_consistent(C, si):', 'if False:'),
    ('m109 Q8 후보 면 기하 comp1 V0 대조 끔', 'if plane in B.PLANES and (C.get("bulk") or {}).get("sha256") == B.COMP1_SHA256:', 'if False:'),
    ('m110 Q8 V3b 전체 얇은 상태 재순위 대신 저장된 choice 만 신뢰', 're_ch = choose(eligible, area_v)', 're_ch = ch'),
    ('m111 Q8 R0 STEP NGPU vs 끝 줄 NGPU 대조 끔', 'if kv.get("NGPU") != str(footer_ngpu):', 'if False:'),
    ('m112 Q8 R0 STEP RESULT == 통과 검사 끔', 'if kv.get("RESULT") != "통과":', 'if False:'),
    ('m113 Q8 R0 끝 줄 PER_CARD_GB vs max(STEP R0_GB) 대조 끔', 'if abs(footer_per - max_step_r0) > 1e-2:', 'if False:'),
    ('m114 Q8 V3b 중복 태그/SID/끝면 검사 끔', 'if len(set(tags)) != V3B_N or any(not isinstance(s_, str) or not s_ for s_ in sids) or len(set(sids)) != V3B_N or any(v_ is None or t_ is None for v_, t_ in terms) or len(set(terms)) != V3B_N:', 'if False:'),
    ('m115 Q8 V3b 출력-입력 결속 (_bind_qe_out_to_in) 끔', '_bind_qe_out_to_in(tag, ip, op, nat)', 'pass'),
    ('m116 Q8 V3b 출력-입력 원자 좌표 대조 끔', 'if out_syms != in_syms or np.abs(out_xyz - in_xyz).max() > G.CARRY_CELL_TOL_A:', 'if False:'),
    ('m117 Q9 relax_job 실행/계산기 지문 대조 끔', 'if not isinstance(I, dict) or I.get("calc_fingerprint") != cfp or I.get("exec_fingerprint") != efp:', 'if False:'),
    ('m118 Q9 sweep 실행 지문 대조 끔', 'if cands and prev_meta.get("exec_fingerprint") != fp:', 'if False:'),
    ('m119 Q9 잘린 rigid.jsonl 거부 끔', 'if raw_rp and not raw_rp.endswith(b"\\n"):', 'if False:'),
    ('m120 FJ P0-1 v1_judge loaded_calc 출처 검사 끔', 'if ck_ok.get("source") != "loaded_calc":', 'if False:'),
    ('m121 FJ P1-4 stage1_ref_shas 경로 무관 정본 핀 끔', 'if msha != STAGE1_MANIFEST_SHA256 or ssha != STAGE1_SUMS_SHA256:', 'if False:'),
    ('m122 FJ P1-4 v1_judge 점별 in_sha256 대조 끔', 'if p.get("in_sha256") != want_in:', 'if False:'),
    ('m123 FJ P0-3 v3b_judge STOPPED.txt 검사 끔', 'if os.path.exists(os.path.join(d, "STOPPED.txt")):', 'if False:'),
    ('m124 FJ P0-3 v3b_judge done.txt RC=0 검사 끔', 'if len(lines) != 1 or not re.match(r"^RC=0(?:\\s|$)", lines[0]):', 'if False:'),
    ('m125 FJ P0-3 v3b_judge 누락 영수증 검사 끔', 'if not os.path.isfile(rp):\n        raise Refuse(f"V3b 단계 {tag} 성공 영수증 ({tag}.receipt) 이 없다 — 실패/미완료/미검증 잡 판정 거부")', 'if not os.path.isfile(rp):\n        return V3B_RUNTIME_SHA256, "0" * 64'),
    ('m126 FJ P0-3 v3b_judge 영수증 OUT_SHA256 대조 끔', 'if kv.get("OUT_SHA256") != _sha(out_path):', 'if False:'),
    ('m127 FJ P0-3 v3b_judge 영수증 PP_SHA256 대조 끔', 'if kv.get("PP_SHA256") != pp_list_sha:', 'if False:'),
    ('m128 FJ P0-3 v3b_judge 정본 RUNTIME_SHA256 대조 끔', 'if not allow_mock and rt_common != V3B_RUNTIME_SHA256:', 'if False:'),
    ('m129 FJ P1-7 v3b_prepare SHA256SUMS 에서 PSEUDO_SHA256 뺌', 'sums += [f"{G.sha256_text(mtxt)}  manifest.json", f"{G.sha256_text(r0t)}  R0.txt", f"{pp_list_sha}  PSEUDO_SHA256"]', 'sums += [f"{G.sha256_text(mtxt)}  manifest.json", f"{G.sha256_text(r0t)}  R0.txt"]'),
    ('m130 FJ P1-7 v3b_judge 정본 PP 4종 핀 대조 끔', 'if len(lines) != len(V3B_PSEUDO_SHA256) or got_map != V3B_PSEUDO_SHA256 or pp_sha != want_sha:', 'if False:'),
    ('m131 FJ P1-5 rigid.jsonl 누락 exec_fingerprint 허용', 'if r.get("exec_fingerprint") != fp:', 'if r.get("exec_fingerprint") is not None and r.get("exec_fingerprint") != fp:'),
    ('m132 FJ P1-5 rigid.jsonl 허용 격자 delta_A 검사 끔', 'if d_round not in allowed_gaps:', 'if False:'),
    ('m133 FJ P1-5 rigid.jsonl 중복 키 검사 끔', 'if k_pair in done:', 'if False:'),
    ('m134 FJ P1-5 relax_job 외부 raw_result.json 결속 검사 끔', '                if (not isinstance(R, dict) or R.get("job") != job or R.get("init_structure_sha256") != h\n                        or R.get("calc_fingerprint") != cfp or R.get("exec_fingerprint") != efp):', '                if False:'),
    ('m135 FJ P1-6 후보 separable_delta0 기하 재검증 끔', 'if r["separable_delta0"] != want_sep0:', 'if False:'),
    ('m136 FJ P1-6 등록 면 후보 완전성 대조 끔', 'if set(got_cands) != set(ref_cands):', 'if False:'),
    ('m137 FJ P1-6 면외 이동 t_z 검사 끔', 'if abs(float(tv[2])) > 1e-6:', 'if False:'),
    ('m138 FJ P1-6 V3b 미등록 상태 kind 거부 끔', 'if kind_ not in ALLOWED_STATE_KINDS:', 'if False:'),
    ('m139 FJ P2-10 보류 재개 시 잔존 main_bound 정리 끔', '        if block_reasons:\n            _clear_main_handoff(nk)', '        if block_reasons:\n            pass'),
    ('m140 FJ P3 이중 좌표표 cryst 좌표 대조 끔', 'if csyms != in_syms or np.abs(cxyz - in_xyz).max() > G.CARRY_CELL_TOL_A:', 'if False:'),
    ('m141 FM P0-1 make_calc_bound 로더 충돌 거부 끔', 'if conflicts:\n            raise Refuse("UMA 체크포인트 실제 로드 검증 충돌 — " + " ; ".join(str(x) for x in conflicts))', 'if False:\n            pass'),
    ('m142 FM P0-1 make_calc_bound 실제 읽은 바이트 sha256 대조 끔', 'if loaded_sha is not None and loaded_sha != actual:', 'if False:'),
    ('m143 FM P0-1 계산기 다중 속성 경로 거부 끔', 'if len(calc_paths) > 1:', 'if False:'),
    ('m144 FM P2-9 V1 힘 유한성 검사 끔', 'if not all(_is_finite_num(r.get("E_eV")) and _forces_finite(r.get("forces_eV_A")) for r in rows):', 'if not all(_is_finite_num(r.get("E_eV")) for r in rows):'),
    ('m145 FM P0-2 thick_decision 비유한 W 보류 끔', 'if not (_is_finite_num(w_thin) and _is_finite_num(w_thick)) or not math.isfinite(abs(float(w_thick) - float(w_thin))):', 'if w_thin is None or w_thick is None:'),
    ('m146 FM P0-2 _dump allow_nan=False 끔', 'json.dump(obj, fh, ensure_ascii=False, allow_nan=False, default=_json_default)', 'json.dump(obj, fh, ensure_ascii=False, allow_nan=True, default=_json_default)'),
    ('m147 FM P1-3 rigid.jsonl 위조 skip 기하 겹침 재검증 끔', 'if ov_actual >= B.OVERLAP_MIN:', 'if False:'),
    ('m148 FM P1-3 rigid.jsonl 행 무결성 해시 (row_sha256) 대조 끔', 'if r.get("row_sha256") != want_row_sha:', 'if False:'),
    ('m149 FM P1-3 relax_job init.json 필수 해시 누락 재사용 허용', 'if _is_sha256(I.get("raw_result_sha256")) and _is_sha256(I.get("relaxed_extxyz_sha256")):', 'if True:'),
    ('m150 FM P1-6 v3b_states 부모 없는 null 두께 탐침 허용', 'or not isinstance(th_rec, dict) or parent_st is None', 'or False'),
    ('m151 FM P1-6 v3b_r0 0반복/0SMI 거부 끔', 'if it_val < 1 or smi_mib <= 0.0 or est_gb <= 0.0:', 'if False:'),
    ('m152 FM P1-6 v3b_r0 원자료 재계산 한도 대조 끔', 'recomp_r0 = max(est_gb + 1.7, smi_mib / 1024.0 + 1.1)', 'recomp_r0 = sr'),
    ('m153 FM P1-5 v3b_judge 입력 격자 면적 대조 끔', 'if abs(a_in - A) > AREA_TOL:', 'if False:'),
    ('m154 FM P1-5 v3b_judge 순위↔태그↔선택 상태 대조 끔', 'if any(isinstance(rk, bool) or not isinstance(rk, int) for rk in ranks) or ranks != want_ranks or tags != want_tags or man.get("chosen_tag") != want_tags[0]:', 'if False:'),
    ('m155 FM P2-8 done.txt 중복 키 거부 끔', 'if not k_ or k_ in seen_k:', 'if not k_:'),
    ('m156 FM P2-8 실패 시 옛 판정 JSON 삭제 끔', 'if out_json and os.path.exists(out_json):\n        os.remove(out_json)', 'pass'),
    ('m157 FM P1-6 v3b_r0 PSEUDO_SHA256 부재 시 검사 생략', '        _verify_v3b_pseudo_file(r0_from, sums)', '        if os.path.isfile(os.path.join(r0_from, "PSEUDO_SHA256")):\n            _verify_v3b_pseudo_file(r0_from, sums)'),
    ('m158 FP P0-1 make_calc_bound 경로 속성 단독 폴백 허용', '        loaded = loaded_info', '        loaded = loaded_calc or loaded_info'),
    ('m159 FP P0-1 make_calc_bound successful_loads<1 거부 끔', '        if isinstance(succ_loads, bool) or not isinstance(succ_loads, int) or succ_loads < 1:\n            raise Refuse(f"UMA 성공한 가중치 체크포인트 로드 건수 부족 ({succ_loads!r} < 1) — 속성 단독 · 실패 폴백 거부")', '        if False:\n            pass'),
    ('m160 FP P0-1 make_calc_bound verified_read_sha256 대조 끔', '        if not _is_sha256(ev_rec.get("verified_read_sha256")) or ev_rec.get("verified_read_sha256") != actual:', '        if False:'),
    ('m161 FP P0-1 v1_judge loaded_checkpoint_evidence 누락 거부 끔', '        if not isinstance(ev_rec, dict):\n            raise Refuse("V1 봉인 calc.loaded_checkpoint_evidence 누락 — 실제 가중치 로드 증명 없는 봉인 거부")', '        if False:\n            pass'),
    ('m162 FP P0-1 v1_judge successful_loads<1 거부 끔', '        if isinstance(succ_loads, bool) or not isinstance(succ_loads, int) or succ_loads < 1:\n            raise Refuse(f"V1 봉인 성공 체크포인트 로드 건수 부족 ({succ_loads!r} < 1) — 속성 단독 · 실패 폴백 봉인 거부")', '        if False:\n            pass'),
    ('m163 FP P1-5 v1_judge 예외 시 이전 JSON 정리/Refuse 변환 끔', '    except BaseException as e:\n        _clear_stale_out(out_json)\n        if isinstance(e, (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, IndexError, ValueError, TypeError)):\n            raise Refuse(f"V1 판정 입력/참조 읽기 실패 ({type(e).__name__}: {e}) — 이전 판정 파일 무효화") from e\n        raise', '    except MemoryError:\n        raise'),
    ('m164 FP P1-5 v1_judge 빈 .sha256 옆 파일 검사 끔', '        if not side_toks or side_toks[0] != got:', '        if side_toks and side_toks[0] != got:'),
    ('m165 FS P0-1 make_calc_bound 가중치↔활성모델 지문 대조 끔', '        if not (_is_sha256(ckpt_w_sha) and _is_sha256(act_w_sha)) or ckpt_w_sha != act_w_sha:\n            raise Refuse("UMA 체크포인트 역직렬화 가중치 지문과 활성 모델 파라미터 지문이 누락되었거나 불일치한다 — 결박 불가")', '        if False:\n            pass'),
    ('m166 FS P0-1 make_calc_bound weights_match True 검사 끔', '        if ev_rec.get("weights_match") is not True:\n            raise Refuse("UMA 체크포인트 가중치↔활성 모델 일치(weights_match)가 True 가 아니다 — 결박 불가")', '        if False:\n            pass'),
    ('m167 FS P0-1 make_calc_bound failed_loads==0 검사 끔', '        if isinstance(failed_loads, bool) or not isinstance(failed_loads, int) or failed_loads != 0:\n            raise Refuse(f"UMA 로더 실패 이력이 존재한다 (failed_loads={failed_loads!r} ≠ 0) — 결박 불가")', '        if False:\n            pass'),
    ('m168 FS P0-1 make_calc_bound 활성 계산기 실시간 파라미터 재검증 끔', '        live_ok, live_why = U.verify_calc_active_weights(calc, ev_rec)\n        if not live_ok:', '        live_ok, live_why = True, None\n        if not live_ok:'),
    ('m169 FS P0-1 v1_judge 가중치↔활성모델 지문 대조 끔', '        if not (_is_sha256(ckpt_w_sha) and _is_sha256(act_w_sha)) or ckpt_w_sha != act_w_sha:\n            raise Refuse("V1 봉인 가중치↔활성모델 지문(checkpoint_weights_sha256/active_model_weights_sha256) 누락 또는 불일치 — 구형/약한 증거 거부")', '        if False:\n            pass'),
    ('m170 FS P0-1 v1_judge weights_match True 검사 끔', '        if ev_rec.get("weights_match") is not True:\n            raise Refuse("V1 봉인 weights_match ≠ True — 가중치 결속 미입증 봉인 거부")', '        if False:\n            pass'),
    ('m171 FS P0-1 v1_judge failed_loads==0 검사 끔', '        if isinstance(failed_loads, bool) or not isinstance(failed_loads, int) or failed_loads != 0:\n            raise Refuse(f"V1 봉인 체크포인트 로드 실패 이력 존재 (failed_loads={failed_loads!r} ≠ 0) — 거부")', '        if False:\n            pass'),
    ('m172 FS P1 v1_judge 출력 경로(--json) 원본 충돌 차단 끔', '    coll = _out_json_collision(out_json, protected)\n    if coll:', '    coll = None\n    if coll:'),
    ('m173 FS P2 v1_judge 기준 넓이 유한 양수 검사 끔', '    if not _is_finite_num(a_res) or float(a_res) <= 0.0 or abs(float(a_res) - A) > AREA_TOL or abs(float(a_res) - ref_area) > AREA_TOL:', '    if a_res is None or abs(float(a_res) - A) > AREA_TOL:'),
    ('m174 FS P2 main v1-judge 파싱 실패 시 옛 --json 정리 끔', '        if exc.code not in (0, None) and ("v1-judge" in raw_argv):', '        if False:'),
    ('m175 FV P0-1 v1_run 봉인 직전 활성 모델 재검증 끔', '        post_ok, post_why = U.verify_calc_active_weights(calc, ev_post)', '        post_ok, post_why = True, None'),
    ('m176 FV P0-1/P2 v1_judge weight_transform 화이트리스트·개수 불변량 검사 끔', '        wt_parsed, wt_why = U.validate_weight_transform_evidence(ev_rec)\n        if wt_parsed is None:\n            raise Refuse(f"V1 봉인 가중치 대조 변환/개수 불변량 위반 ({wt_why}) — 구형 부분집합·미등록 변환 거부")', '        wt_parsed, wt_why = {}, None\n        if False:\n            pass'),
    ('m177 FV P0-1 v1_judge pre_seal_weights_verified 검사 끔', '        if ev_rec.get("pre_seal_weights_verified") is not True or ev_rec.get("pre_seal_active_model_weights_sha256") != ckpt_w_sha:', '        if False:'),
    ('m178 FV P0-1 v1_judge pre_eval_weights_verified 검사 끔', '        if ev_rec.get("pre_eval_weights_verified") is not True or ev_rec.get("pre_eval_active_model_weights_sha256") != ckpt_w_sha:', '        if False:'),
    ('m179 FV P1-1 _atomic_write_text 고유 임시 파일 대신 고정 .tmp 회귀', '    fd, tmp = tempfile.mkstemp(prefix=f".{base}.", suffix=".tmp", dir=parent_dir)', '    tmp = os.fspath(path) + ".tmp"; fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)'),
    ('m180 FV P1-1 _v1_judge_protected 심볼릭 봉인 실제 옆 파일(.sha256) 보호 끔', '        for sp in _expand_path_chain(s_path):', '        for sp in (s_path,):'),
    ('m181 FV P1-2 ArgumentParser allow_abbrev=False 끔', '    ap = argparse.ArgumentParser(description=__doc__.split("\\n")[0], allow_abbrev=False)', '    ap = argparse.ArgumentParser(description=__doc__.split("\\n")[0], allow_abbrev=True)'),
    ('m182 FV P1-2 _OnceAction 중복 옵션 거부 끔', '        if self.dest in seen:\n            parser.error(f"옵션 중복 지정 거부: {option_string or self.dest} 는 한 번만 지정할 수 있다")', '        if False:\n            pass'),
    ('m183 FY P1-3 Progress.write 고유 임시 파일 대신 고정 .tmp 회귀', '        _atomic_write_text(\n            self.path,\n            lambda fh: fh.write("".join(f"{k}={v}\\n" for k, v in self.kv.items())),\n        )', '        _tmp_p = self.path + ".tmp"; open(_tmp_p, "w", encoding="utf-8").write("".join(f"{k}={v}\\n" for k, v in self.kv.items())); os.replace(_tmp_p, self.path)'),
    ('m184 FY P1-1 _posix_entry_path 디렉터리 심볼릭+.. 렉시컬 normpath 회귀', '    parent_real = os.path.realpath(parent or ".")\n    return os.path.join(parent_real, leaf)', '    return os.path.normpath(os.path.abspath(stripped))'),
    ('m185 FY P1-1 _paths_alias 디렉터리 심볼릭+.. 렉시컬 abspath 동일시 회귀', '    s1, s2 = os.fspath(p1), os.fspath(p2)', '    s1, s2 = os.fspath(p1), os.fspath(p2)\n    if os.path.normpath(os.path.abspath(s1)) == os.path.normpath(os.path.abspath(s2)):\n        return True'),
    ('m186 FY P1-1 _v1_judge_impl 옆 파일 inode 중복 제거를 렉시컬 경로로 회귀', '        try:\n            st_sc = os.stat(sc_)\n            sc_id = (st_sc.st_dev, st_sc.st_ino)\n        except OSError:\n            sc_id = None', '        sc_id = os.path.normpath(os.path.abspath(sc_))'),
    ('m187 FY P1-1 _expand_path_chain 상대 디렉터리 심볼릭 홉 추적 끔', '            step = _posix_entry_path(walk)', '            step = os.path.normpath(os.path.abspath(walk))'),
    ('m188 FY P1-2 _v1_judge_impl sealed 단일 읽기 대신 재오픈 TOCTOU 회귀', '        S = json.loads(sealed_bytes.decode("utf-8"), object_pairs_hook=_json_nodup)', '        S = json.load(open(sealed, encoding="utf-8"), object_pairs_hook=_json_nodup)'),
    ('m189 FY P1-2 _v1_judge_impl dft_result 단일 읽기 대신 재오픈 회귀', '    res = json.loads(dft_result_bytes.decode("utf-8"))', '    res = json.load(open(dft_result, encoding="utf-8"))'),
    ('m190 FY P1-2 _v1_judge_impl dft_csv 단일 읽기 대신 재오픈 회귀', '    rows = list(csv.DictReader(io.StringIO(dft_csv_bytes.decode("utf-8"), newline="")))', '    rows = list(csv.DictReader(open(dft_csv, encoding="utf-8")))'),
    ('m191 GL R14 v1_judge 봉인 fairchem 판 대조 끔', '        if calc_rec.get("fairchem.core") != U._UMA_PROVEN_FAIRCHEM_VERSION:', '        if False:'),
    ('m192 GL R14 v1_judge 보조 파일 핀 대조 끔', '        if aux_why:', '        if False:'),
    ('m193 GL R14 보조 파일 빠짐 허용 (부분집합)', '    if seen != want:', '    if not seen <= want:'),
    ('m194 GL R14 보조 count 0 허용', '        if isinstance(c, bool) or not isinstance(c, int) or c < 1:', '        if isinstance(c, bool) or not isinstance(c, int) or c < 0:'),
    ('m195 GL R14 보조 count bool 허용', '        if isinstance(c, bool) or not isinstance(c, int) or c < 1:', '        if not isinstance(c, int) or c < 1:'),
    ('m196 GL R14 보조 항목 덧칸 허용', '        if not isinstance(a, dict) or set(a) != {"relpath", "sha256", "count"}:', '        if not isinstance(a, dict) or not {"relpath", "sha256", "count"} <= set(a):'),
    ('m197 GL R14 보조 sha256 고정값 대조 끔', '        if a["sha256"] != U._UMA_AUX_PKG_SHA256.get(r):', '        if False:'),
    ('m198 GL R14 보조 중복 항목 허용', '        if not isinstance(r, str) or r not in want or r in seen:', '        if not isinstance(r, str) or r not in want:'),
    ('m199 GL R11 결박 탐침 보고 체크포인트 = 원장 대조 끔', '    if not (_is_sha256(ck) and ck == want_ckpt_sha):', '    if not _is_sha256(ck):'),
    ('m200 GL R11 결박 탐침 보고 fairchem 판 대조 끔', '    if fc != U._UMA_PROVEN_FAIRCHEM_VERSION:', '    if False:'),
    ('m201 GL R11 결박 탐침 보고 weights_match 진리값 대신 거짓만 거부', '    if wm is not True:', '    if wm is False:'),
    ('m202 GL R11 결박 탐침 보고 보조 핀 대조 끔', '    if aux_why:\n        probs.append("aux_package_loads " + aux_why)', '    if False:\n        probs.append("aux_package_loads " + aux_why)'),
    ('m203 GL R11 결박 탐침 줄 한 줄 만들기 끔 (줄바꿈 · 제어 문자 통과)', '    return "".join(c if c.isprintable() else " " for c in str(x))[:n]', '    return str(x)[:n]'),
    ('m204 GL R11 결박 탐침 보고 늘 통과', '    return (not probs), lines', '    return True, lines'),
    ('m205 GM P2-c v1-judge calc 체크포인트 칸 = 원장 대조 끔', '            if v_ != led_ck:', '            if False:'),
    ('m206 GM P2-c 봉인 JSON 같은 키 허용', '        S = json.loads(sealed_bytes.decode("utf-8"), object_pairs_hook=_json_nodup)', '        S = json.loads(sealed_bytes.decode("utf-8"))'),
    ('m207 GM P2-c 최상위 driver_sha256 검사 끔', '    if not _is_sha256(S.get("driver_sha256")):', '    if False:'),
    ('m208 GM P2-c 원장 같은 키 허용', '            d = json.load(fh, object_pairs_hook=_json_nodup)', '            d = json.load(fh)'),
    ('m209 GM P2-c 원장 sha256 꼴 검사 끔', '    if not _is_sha256(sha):\n        raise Refuse("체크포인트 원장', '    if False:\n        raise Refuse("체크포인트 원장'),
    ('m210 GM P2-d v1_run 첫 평가 전 결박 잣대 끔', '        if not bind_ok:', '        if False:'),
    ('m211 GM P2-d v1_run 원장 기대값 안 넘김 (--ckpt_sha256 없으면 None)', '    want_ck = (want_ckpt_sha or ledger_ckpt_sha()) if calc_kind == "uma" else None', '    want_ck = want_ckpt_sha'),
    ('m212 GM P2-d --ckpt_sha256 꼴 검사 끔', '    if want_ckpt_sha is not None and not _is_sha256(want_ckpt_sha):', '    if False:'),
    ('m213 GM P2-c 같은 키 거부 끔 (hook 이 덮어씀)', '        if k in d:\n            raise ValueError(f"JSON 에 같은 키가 두 번', '        if False:\n            raise ValueError(f"JSON 에 같은 키가 두 번'),
    ('m214 GP-B v1-judge 실행 당시 드라이버 핀 대조 끔 (GN P2-6)', '    if want_driver_sha is not None and S["driver_sha256"] != want_driver_sha:', '    if False:'),
    ('m215 GP-B v1-judge 작업 파일 원장 = --ckpt_sha256 대조 끔 (GN P2-6)', '        if want_ckpt_sha is not None and led_ck != want_ckpt_sha:', '        if False:'),
    ('m216 GP-B v1-judge 핀 꼴 검사 끔', '        if w_ is not None and not _is_sha256(w_):', '        if False:'),
    ('m217 GP-B CLI 가 --driver_sha256 을 안 넘김', 'want_driver_sha=a.driver_sha256, want_ckpt_sha=a.ckpt_sha256)', 'want_driver_sha=None, want_ckpt_sha=a.ckpt_sha256)'),
    ('m218 GP-B CLI 가 v1-judge 에 --ckpt_sha256 을 안 넘김', 'want_driver_sha=a.driver_sha256, want_ckpt_sha=a.ckpt_sha256)', 'want_driver_sha=a.driver_sha256, want_ckpt_sha=None)'),
    ('m219 GP-B v1_judge 가 판독에 핀을 안 넘김', '                              want_driver_sha=want_driver_sha, want_ckpt_sha=want_ckpt_sha)', '                              want_driver_sha=None, want_ckpt_sha=None)'),
    ('m220 GP-B --driver_sha256 두 번 허용 (뒤 값이 이김)', '    ap.add_argument("--driver_sha256", action=_OnceAction,', '    ap.add_argument("--driver_sha256",'),
)

if __name__ == "__main__":
    sys.exit(main())
