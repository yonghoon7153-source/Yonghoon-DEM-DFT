# W_ad 23 런 후속 팩 — 경계 중복 규칙 W23-02b 등록 (사후 규칙 바꿈 · 값 열기 전)

- **날짜**: 2026-12-07 · **결정**: 1저자 12-07 "다 권고대로" (Q1 (가) · Q2 · Q3)
- **지위**: **사후 규칙 바꿈 (값 열기 전 등록)** · 결과 0 건 — 7C 브래킷 · 6C 판정 지표는 **미계산 · 미열람** · agy 반박 전 · 서버 실행 전
- **바꾸는 정본 조항**: 사전등록 `docs/reviews/dft_carbon_peel_stage7c_6c_8b1ext_20261204/preregistration.md` §4 의 2 번 항목 괄호 안 *"청크 경계 중복은 전 물리열 Decimal 완전 일치 1회만 허용, 미세 상충 … 전면 거부"*.  원 문장은 고치지 않는다 (등록 기록 보존) — 이 문서가 그 괄호를 대신한다.
- **코드 · 시험**: `scripts/carbon_peel_followup_23run_pack.py` (팩 판 `wad_followup_23run_v8`) · `scripts/test_wad_w2302b_refinalize.py` (새) · `scripts/test_wad_followup_23run_pack.py` (test_17 · test_10 · 대역 설치 두 줄) · `scripts/wad_followup_test_standins.py` (새 · 시험 전용)
- **팩 sha256**: 이 등록과 같은 판 (v8) = 66af516f69344e55021743add689c9652d639aa54bcc4299b90cfce8794d7f72 · 고치기 전 (v7) = 7c44fc9f09dc59bdde347a3fdaab9ebeb674fa17a95f8c2a16c2a54cf8333747
- **v8.1 (12-07 · agy W23B-1207 조건 2 · 1저자 Q1 (나))**: 재확정 영수증 표지 두 상수만 좁힘 (§11) · 팩 sha256 = 253bb96489d39ccb7ff86572bcee4057a9cd7590744120e22e33b314b4dd865e · `test_wad_w2302b_refinalize.py` = f3541590d667f0f4541d52c6cf1de5656aab1503e0b7da44302e95022960e703 · 서버 절차 §8 의 기대값은 v8.1 로 읽는다
- **시험 출력**: 같은 폴더 `evidence/` (고치기 전 · 뒤 · 경로는 `<리포>` · `<임시>` 로 가림)

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| 검증 규칙 W23-02 의 결함 — 실제 LAMMPS 경계 중복 (끝자리만 다름) 을 상충으로 거부 → **W23-02b** (코드 · 시험) | 서버 실행 (하지 않았다 · §8 절차만) |
| 재실행 없이 보존 원자료를 새 규칙으로 다시 확정하는 경로 **`--mode refinalize-preserved`** (코드 · 모의 LAMMPS 끝-끝 시험) | 7C 브래킷 · 6C 강도비 · 결합 판정 (계산 · 열람 안 함) |
| 395821 꼴 실패의 재현 (모의 LAMMPS · 20 팔 격리 · 같은 사유 글자) | agy 반박 리뷰 (이 문서 뒤) · 원장 `findings.json` (메인 몫) |
| | 이 리포에 없는 s6 · s7 원본으로 시험 (서버에서만 · §7-3) |

## 1. 무엇이 실패했나 (확인된 사실 · 1저자가 붙여 준 서버 출력)

- ibb Slurm 잡 395821 (23 런 · CPU 20 · 봉인 런처 · 바탕 = agy 279d6a3eb 의 팩 · 우리 리포 대응 = 7b3a8c440 (대응표 "같음") · 이 리포의 고치기 전 팩 sha256 = 7c44fc9f09dc59bdde347a3fdaab9ebeb674fa17a95f8c2a16c2a54cf8333747 — 서버 번들의 팩과 같은지는 서버 확인 전 · §8 의 0) = **FAILED** (ExitCode 1 · 05:52:29 — 1저자 전달 그대로).  제출 · 자원 = `docs/reviews/agy_supp_20261206/03_wad/wad_ibb_395821_status.md`.
- 검증 통과 **3/23** (8B1 ext 셋) · 나머지 **20 런 (7C 12 + 6C 8)** 이 전부 같은 사유로 게시 거부:
  `self-recomp failed (conflicting_duplicate_step:20000:disp_band_um|disp_grip_um:line_104)` · time_limited 0.
- 보존 위치 (서버 · 리포 밖): 출력 폴더 `out_wad_followup_23run/` 아래 `_preserved_incomplete/<case_id>_<UTC 시각>_<6자>_exception/` 20 개 · 통과한 셋 = `arms/`.  결과 tar sha256 c05d630d… (1저자 기록).
- 실제 원자료 한 예 (S7C_plam30_B_s101_p95 · pull_trace 103 · 104 행 · 화면이 F_bot 뒤에서 잘림):

  ```
  20000 0.1 0.00275911932841022 0.00999999999999979 1492.34103130793 1531.238356…
  20000 0.1 0.00275911932840978 0.0100000000000007 1492.34500049195 1531.1919523…
  ```

  같은 런이 써 둔 peel_curve CSV 의 step 20000 줄 = `20000,1.000000000e-07,0.0027591,0.0100000,1.492341031e-06,0.373085,275,7292,0.033183,0.179797,4.767571` → Fn_N 이 **첫 줄** (1492.34103130793 nN) 값이다.
- 20 런 전수 스캔 (1저자 · 보존 pull_trace · 런마다 모든 중복 경계): 런당 중복 29–121 개 (step 0 포함 · step 0 은 차이 0) · 시간 · 변위 열 상대 차 최대 4.4e-14 … **7.1e-13** (전체 최대 = S6C_fcr2x_all_mold20_s303) · 힘 등 열 차 / 그 열 곡선 |최대| 최대 4.4e-5 … **1.8e-3** (전체 최대 = S6C_fcr1x_pouch1_s303 · 다음 1.6e-3 = S6C_fcr1x_mold20_s202) · 런 마지막 step = 560,000 … 2,400,000 (모두 20,000 의 배수).

## 2. 원인

1. **검증기 (확인)**: `parse_pull_trace_strict` 의 W23-02 규칙 = 청크 경계 (step % 20,000 = 0) 중복을 **Decimal 완전 같음**일 때만 허용.  열 순서대로 처음 다른 열에서 거부한다 → 395821 의 사유 글자 (`disp_band_um` 또는 `disp_grip_um` · `line_104`) 가 정확히 이것이다.
2. **덱 (판독)**: 6C 박리 덱 (`scripts/carbon_peel_stage6b_fcr_sweep_run.py` 의 build_stage6b_peel_deck · 생산 설정 print 간격 200 · 조각 20,000 step) 은 `fix ftrace all print …` 로 pull_trace 를 쓰고, `label pull_loop` → `run {n_chunk_steps}` → 조기 정지 판단 → `jump SELF pull_loop` 를 되풀이한다 (`scripts/carbon_peel_stage5_p1_closure_run.py` 도 같은 꼴).  7C 덱은 이 리포에 없는 carbon_peel_stage7_physics_run.py 가 만든다 — 직접 보지 못했다 [미확인 · 같은 pull_trace 머리 · 같은 실패 글자로 보아 같은 꼴로 추정].
3. **LAMMPS 쪽 [추정 · LAMMPS 소스 기억 · 이 리포에서 확인 안 함]**: `fix print` 는 `run` 이 시작할 때 (setup) 지금 step 이 print 간격의 배수면 그 step 을 한 번 더 찍는다 → 조각 끝 step 이 조각 끝에 한 번 + 다음 `run` 의 setup 에 한 번 = 두 줄.  중복 수 범위 29–121 이 마지막 step 범위 560,000–2,400,000 의 (÷ 20,000 + 1) = 29 · 121 과 양 끝에서 맞는다 → step 0 과 마지막 step 도 두 번 찍힌 셈이다 [산술 · 런별 대조 안 함].
4. **두 번째 줄이 다른 까닭 [추정 · 확인 안 함]**: setup 이 힘을 처음부터 다시 계산한다.  ① 감쇠력 (granular `damping viscoelastic`) 이 조각 끝에는 반 걸음 속도, setup 에는 온 걸음 속도로 계산될 수 있다 → 힘 열 차이 (곡선 최대의 1e-3 자리) ② setup 의 주기 경계 재배치 · 이웃 목록 · 원자 정렬이 합의 순서를 바꾼다 → 변위 열 끝자리 차이 (1e-13 자리 · 변위가 작은 앞쪽 경계일수록 상대 차가 크다).
5. **첫 줄을 남기는 근거**: ① 런이 쓴 CSV 가 이미 첫 줄이다 — `s5.parse_trace_dedup` 이 같은 step 의 두 번째 줄을 건너뛴다 (`if st in seen_steps: continue`) · §1 의 CSV 와 맞는다 ② 덱의 조기 정지 판단 (`variable ft_now equal $(v_F_top)` · `run` 직후) 은 조각 끝 힘 = 첫 줄 값을 본다 [추정 · LAMMPS 변수 평가 시점 판독].
6. **시험이 못 잡은 까닭 (확인)**: 기존 시험 (test_10 · test_17 · 모의 실행기) 은 `_make_pull_trace_text(... include_exact_chunk_dup=True)` 로 **완전히 같은** 가짜 중복만 썼다.  R2-A (test_17) 는 오히려 1e-9 nN 차이도 거부하라고 단언했다.

## 3. 새 규칙 W23-02b (1저자 숫자 그대로)

청크 경계 (step % `PEEL_CHUNK_STEPS` (20,000) = 0 · step 0 포함) 에서 같은 step 이 **정확히 두 줄**일 때만:

| | 규칙 | 숫자 | 관측 최대 (§1) | 문턱 / 관측 |
|---|---|---|---|---|
| (a) | `time_us` · `disp_band_um` · `disp_grip_um`: \|a−b\| ≤ tol · max(\|a\|, \|b\|) (둘 다 0 이면 통과) | 1e-12 | 7.1e-13 | ≈ 1.4 배 |
| (b) | 그 밖의 모든 수치 열 (`F_top_nN` · `F_bot_nN` · `ke` · 머리에 있는 나머지): \|a−b\| ≤ tol · (그 열 곡선 \|값\| 최대 · **남긴 줄** 기준) · 파일을 다 읽은 뒤 판정 | 1e-2 | 1.8e-3 | ≈ 5.6 배 |
| (c) | 남기는 줄 = **첫 줄** · 두 번째 줄은 버리되 기록 | | | |
| (d) | 기록 (`trace_stats` · 영수증): 규칙 이름 `W23-02b` · 중복 수 (완전 같음 / 허용폭 안) · (a) 열별 최대 상대 차 + step · (b) 열별 최대 (차 / 곡선 최대) + step + 곡선 최대 · 남긴 줄 = first · 중복 줄 쌍 `[step, 남긴 행, 버린 행]` | | | |
| (e) | 거부 그대로: 경계 아닌 중복 · 세 줄 이상 · (a) 또는 (b) 넘음 (사유 = `conflicting_duplicate_step:<step>:<열>:line_<행>:W23-02b_…=<값>`) · 비유한 · 형식 오류.  박자 · 시간 · 변위 운동학 · 끝 step · 조기 정지 상태 기계 · CSV ↔ trace 대조는 그대로 | | | |
| (f) | 민감도 (보고 전용 · 판정 아님): 재확정 경로에서 판정 지표를 첫 줄 · 끝 줄 두 방식으로 계산해 최대 차를 기록 | | | |

- **문턱을 정한 순서**: 문턱은 §1 의 중복 차이 분포 (서버 스캔) 를 본 **뒤** 정했다.  판정 지표 (7C f_up · 분류 · 브래킷, 6C 강도비 · 결합 단조성) 는 **보기 전**이다 — 그래서 이름이 "사후 규칙 바꿈 (값 열기 전 등록)" 이다.
- **옛 규칙**: `PULL_TRACE_DUP_RULES["W23-02"]` (두 허용폭 = 0) 로 남겼다.  쓰임 = 395821 실패의 재현 (시험) 뿐 · 게시 경로의 기본은 `PULL_TRACE_DUP_RULE = "W23-02b"`.  옛 규칙의 사유 글자는 v7 과 같다 (`conflicting_duplicate_step:20000:disp_band_um:line_104`).
- **두 줄 순서를 바꾸면**: (a) 는 대칭이라 같은 판정이다.  (b) 의 곡선 최대는 남긴 줄 기준이라, 곡선 최대가 중복 경계에 있을 때만 그 최대가 두 줄 차이만큼 바뀐다 → 판정이 뒤집히려면 어떤 비가 1e-2 에서 (1e-2 × 그 차이 ÷ 곡선 최대) 안쪽에 있어야 한다.  관측 최대 1.8e-3 에서는 뒤집힐 수 없다 [산술].  시험 test_c 의 (1) (2) 가 통과 · 거부 양쪽을 두 순서로, (5) 가 순서를 바꿔도 파일상 첫 줄이 남는 것을 본다.
- **(a) 여유가 1.4 배뿐이다**: 다른 기계 · 다른 LAMMPS 빌드에서 반올림이 더 크면 그 런은 **거부** (멈춤) 된다 — 틀린 값으로 통과하지는 않는다.  허용폭을 늘리려면 새 등록 (§10 Q2).

## 4. 재확정 절차 (`--mode refinalize-preserved`)

`python3 scripts/carbon_peel_followup_23run_pack.py --mode refinalize-preserved --from-out-dir <원 출력> --out-dir <새 출력> --amendment-doc <이 문서> --source-job-id 395821 [--source-pack-sha256 <원 팩 sha256>]`

1. **가드 (아무것도 쓰기 전)**: 새 출력 ≠ 원 출력 · 서로 안에 있지 않음 · 새 출력은 비었음 (잠금 파일만 허용) · 등록 문서 있음 · 잡 번호 = 십진수 · 원 팩 sha256 = 64 자리.  1–3 단계의 거부 = rc 1 · 새 폴더를 만들지 않는다 (test_e).
2. **원 폴더 = 읽기만**: 원 폴더의 기존 잠금 파일을 **읽기 전용으로 열어 공유 잠금** (만들지 않는다 · 쓰지 않는다 · 쓰는 프로세스가 잡고 있으면 거부).  잠금 파일이 없거나 파일시스템이 공유 잠금을 받지 않으면 잠금 없이 진행하고 그 상태를 요약 `shared_lock_status` 에 적는다.  어느 쪽이든 모든 파일 sha256 목록 (전) → 끝에 다시 (후) → 다르면 상태 `REFINALIZE_ABORTED_SOURCE_CHANGED` · rc 1.
3. **원 실행 신원 확인 (어긋나면 거부 · rc 1 · 게시 0)**: 원 요약 = canonical 23 런 RUN_ALL · 원 receipt 의 summary_sha256 = 원 요약 바이트 · 감사 끝난 9 모듈의 지금 바이트 + `--source-pack-sha256` (기본 = v7 팩 sha256 7c44fc9f09dc59bdde347a3fdaab9ebeb674fa17a95f8c2a16c2a54cf8333747) 이 원 요약의 code_manifest_sha256 을 **그대로 재현**해야 한다 → 그 코드 해시 + 원 pack_version 으로 23 런 spec_sha256 를 다시 계산해 원 receipt 의 `verified_arm_spec_sha256` (8B1 셋) 과 대조 · 원 nw_cache 세 시드 검증 (원 엔진 sha256).
4. **팔 계획**: `arms/<cid>/` 에 있으면 **복사** · 원 요약 `error_arms` 에 있고 사유가 `self-recomp failed (conflicting_duplicate_step:` 이며 7C/6C 이고 보존 폴더가 정확히 하나 (`<cid>_<UTC>_<6자>_exception`) 면 **재확정** · 그 밖 (다른 사유 · 폴더 0 또는 2+) 은 손대지 않고 진단에 적는다.
5. **새 폴더에만 쓰기** (새 폴더의 잠금 · `.staging` → 검증 → 원자 게시):
   - nw_cache 바이트 그대로 복사 (sha256 대조).
   - 복사 팔: 폴더 전체 복사 · sha256 대조 → 원 신원 (pack_version · spec_sha256 · 엔진) 으로 `verify_arm_bundle` → 게시.  bed · deck 재생성 sha256 이 원 영수증과 같은지 교차 기록 (`regeneration_crosscheck_copied_arms`).
   - 재확정 팔: 보존 폴더 파일 전부를 그대로 복사 (sha256 대조) → 영수증을 **run-all 과 같은 조립 함수** (`_assemble_peel_receipt`) 로 만든다.  `s5.postprocess_stage5` 는 2 프레임 가짜 작업 폴더 (보존 pull_trace · atoms 처음/끝 · pairs 처음 + 끝) 로 부르고, 그것이 쓴 CSV 는 버린다 — 대신 **런이 쓴 원 CSV** 의 흔적 열 (step · time_s · disp_band_um · disp_grip_um · Fn_N · sigma_MPa) 이 그 재생성과 글자까지 같아야 한다 (첫 줄 유지의 실데이터 확인 · 다르면 그 팔 거부).  다시 만들 수 없는 6 칸은 null (§6).  W23-02b 독립 재계산 (`recompute_peel_metrics_from_raw`) 은 원 CSV · 원 pull_trace 를 읽는다.
   - 재확정 팔의 영수증마다 `refinalization` 블록 (복사 팔 셋의 영수증은 원 바이트 그대로라 이 블록이 없다 · 새 폴더의 요약 · 영수증에 같은 표지): 규칙 · 허용폭 · 표지 (`POST_HOC_RULE_AMENDMENT_REGISTERED_BEFORE_VALUES_OPENED` · "사후 규칙 바꿈 (값 열기 전 등록)") · 등록 문서 이름 · sha256 · 원 잡 번호 · 원 폴더 이름 · 원 보존 폴더 이름 · 원 격리 시각 · 원 오류 글 · 원 원자료 sha256 전부 · 원 pack_version · 원 코드 · 이 코드 (pack sha256 · 판 · git) · LAMMPS 실행 0 · 재생성 bed/deck sha256 (관측 아님 표지) · 민감도 (f).
   - 영수증 윗단 신원 = **원 실행**의 것 (pack_version · spec_sha256 · code_manifest · lammps_bin_sha256) · 시각 = 재확정 시각.
6. **게시**: 새 폴더 `arms/` 를 원 신원으로 다시 전수 검증 → 평가 (`build_pack_evaluation` = run-all 과 같은 함수) → `wad_followup_refinalized_summary.json` · `…_report.md` · `…_receipt.json` · `…_source_manifest.json` (원 폴더 sha256 전 · 후).  상태 = `REFINALIZED_W23_02B` (23/23 · rc 0) · 아니면 `REFINALIZED_W23_02B_INCOMPLETE` (rc 1).  재확정이 쓰는 글에는 원 · 새 폴더 이름만 넣고, 진단 글의 경로는 `<source>` · `<out>` · `<tmp>` 로 바꾼다 (모의 시험 test_d = 새 폴더의 모든 파일에 임시 경로 0).
7. **민감도 (f · 보고 전용)**: 팔마다 판정 지표 11 개 (σ_max · F_top 최대 · 끝 σ · 마감 응력 % · 끝 변위 · G_dem · G_dem_grip · 작용반작용 % · f_up · f_cnf · 계면 접촉 손실) 의 첫 줄 · 끝 줄 차 (절대 · 상대 · 최대) · 범주 4 개 (절단 · 파단 위치 · 최대 힘 step · 완료 꼴) 같음 여부 · 끝 줄로 조기 정지를 다시 돌린 결과 + 평가 전체를 끝 줄로 다시 계산한 것과의 차이 (범주 차 수 · 수치 최대 상대 차).  판정에는 쓰지 않는다.

## 5. 이미 본 값 (Q2 · 진단 중 열람 · 판정 미사용)

- S7C_plam30_B_s101_p95 peel_curve CSV (런이 쓴 것): step 19,600–21,200 아홉 줄 σ = 0.364257 · 0.370267 · 0.373085 · 0.380140 · 0.355916 · 0.367265 · 0.370946 · 0.363116 · 0.345822 MPa · 접촉 n_inter/intra 275/7292 → 273/7277 (21,000 부터) · contact_area_ratio_interlayer 0.033183 → 0.032883 · 끝 두 줄 step 1,019,800 σ 0.000578 · 1,020,000 σ 0.000611 MPa (n 257/7107 · ratio 0.030109) · 파일 5,102 줄.
- 같은 런 pull_trace step 20000 두 줄 (§1).
- 20 런의 마지막 step: S6C_fcr1x_mold20_s202 1,620,000 · s303 2,400,000 · pouch1_s202 780,000 · pouch1_s303 560,000 · fcr2x_all_mold20_s202 1,600,000 · s303 1,520,000 · fcr4x_all_mold20_s202 1,200,000 · s303 1,480,000 · S7C_plam20_B s101 1,680,000 · s202 1,760,000 · s303 1,280,000 · plam25 s101 1,180,000 · s202 2,100,000 · s303 2,400,000 · plam30 s101 1,020,000 · s202 1,540,000 · s303 1,640,000 · plam35 s101 1,960,000 · s202 1,900,000 · s303 1,940,000 · 중복 차이 최대 = §1.
- 20 런 engine_state_markers.txt 앞 200 자: STATE_BONDS_INIT nb (6C 148 · 7C 136) · STATE_FORM Ptop/Pbot (6C mold 약 144.6–146.4 MPa · pouch 약 0.97 · 7C 약 19.2–34.1 MPa) · **6C STATE_BONDS_AFTER_FORM nb = fcr1x mold s202 113 · s303 108 · pouch 148 · 148 · fcr2x mold s202 131 · s303 129 · fcr4x mold 148 · 148** · STATE_OPER Ptop (6C mold 약 20.5–22.5 MPa).
  ⚠ **이미 열람**: 6C 결합 수는 6C 판정 (1x · 2x · 4x 결합 파단 단조성 · `bond_breakage_monotone_nonincreasing_1x_2x_4x`) 과 바로 이어진다.  이 숫자로 규칙을 고르지 않았다 (규칙은 pull_trace 중복 차이만 본다) — 그래도 agy 반박에 이 사실을 넘긴다.
- 통과한 8B1 셋 (탐색 트랙 · 원 요약에 게시됨): b1_last_step 5,020,000 · 6,400,000 · 6,400,000 · gate PASS · 영수증 두 개의 state_done Fx 347.765789 · 256.061209 nN 등.

## 6. 가능성 지도 — 영수증 칸 ↔ 보존 원자료

보존 폴더 (7C) = `atoms_key_endpoints_<cid>.dump` · `contacts_raw/` (pairs_peak_comp · pairs_step0 · pairs_end · atoms_peak_comp · atoms_step0 — 뒤 둘은 덱이 만들었을 때) · `engine_state_markers.txt` (원 stdout 의 STATE_ 줄) · `peel_curve_<cid>.csv` · `pull_trace_<cid>.txt` · `trajectories/` · 6C 는 `bonds_raw/` 도 (원 코드가 재계산 **전에** 복사한다 — 코드 판독 · 서버 확인 전).  영수증 (`receipt.json`) 은 재계산 실패로 써지지 않았다.

| 칸 | 원 run-all 의 출처 | 보존 원자료로 | 비고 |
|---|---|---|---|
| pack_version · case_id · track_id · 스펙 반향 (P_form · P_oper · 속도 · max_disp …) | 코드 · spec | 예 | 원 요약 pack_version |
| spec_sha256 | 코드 해시 + spec + 초기 기하 | 예 (다시 계산) | §4-3 대조 · 8B1 셋으로 끝-끝 확인 |
| code_git_sha · code_manifest_sha256 | 원 실행 | 예 (원 요약) | |
| lammps_bin_sha256 · lammps_version | 원 요약 `lammps_qualification` | 예 | 실행 파일 경로는 출력에 안 쓴다 |
| nw_settled_sha256 · nw_settled_geom_sha256 (7C) | nw_cache | 예 (원 nw_cache 검증) | |
| bed_data_sha256 · deck_sha256 | LAMMPS 작업 폴더 (지워진 임시 폴더) | **재생성** (결정적 생성기 · 관측 아님) | 복사 팔 (8B1) 로 재생성 일치를 교차 확인 |
| timestamp_utc | 원 영수증 작성 시각 | 아니오 → 재확정 시각 | 원 격리 시각 = 보존 폴더 이름 (`source_quarantine_utc`) |
| n_top_grip · z_p95 … · P_fab_actual · Ptop/Pbot_form · Pbot_after_unload · ke_after_unload | engine_state_markers.txt | 예 | |
| P_form_achieved · P_oper_achieved (postprocess) | stdout 의 STATE_ (s6.parse_states) | 예 (같은 함수를 표식 글에) | 원 함수가 STATE_ 줄만 읽는지 [미확인] · verify 가 엄격 파서로 따로 대조 |
| 흔적 기반 postprocess 칸 (σ_start · σ_max · 끝 σ · 절단 · K 맞춤 · δ_0 · G_dem · G_czm_energy · 작용반작용 …) | pull_trace (첫 줄 유지) | 예 (2 프레임 가짜 작업 폴더로 같은 함수) | |
| 처음 · 끝 접촉 (n_inter 처음/끝 · cb/ag · 잔류 겹침 · 접촉 면적비) | pairs.dump 처음 · 끝 프레임 | 예 (pairs_step0 · pairs_end) | pairs_step0 = run 0 의 step 0 [추정: pairs.dump 첫 프레임과 같은 상태] |
| **sigma_first_MPa · delta_full_um · delta_f_full_um · G_czm_full_J_m2 · G_czm_full_over_G_dem** | pairs.dump **모든** 프레임 | **아니오 → null** (사유 기록) | 처음 · 끝 프레임만 보존 |
| **wall_s** | LAMMPS 벽시계 (메모리) | **아니오 → null** | |
| W23-02b 재계산 칸 (흔적 통계 · F_top 최대 원문자열 · σ_max_exact · f_up · f_cnf · 파단 위치 · 계면 접촉 손실 · 끝 원자) | 보존 원자료 | 예 | |
| exact_dR_peak_comp · exact_dR_step0 · contact_area_ratio_start | contacts_raw | 예 | |
| bond_break_stats (7C) | 표식 (STATE_BONDS_*) · 없으면 bed 결합 수 | 예 | |
| vgcf_bond_stats · bond_stage_type_audit (6C) | bonds_raw 5 시점 + 표식 | 예 (bonds_raw 가 있으면) | |
| n_total_spheres | bed | 재생성 bed | = 원자 끝점 수와 같아야 함 (재계산이 강제) |
| artifact_sha256s | 단계 폴더 파일 | 예 | 원 바이트 그대로 · sha256 같음 |
| peel_curve CSV | 런이 씀 (`s5.parse_trace_dedup` = 첫 줄) | **원본 그대로** | 흔적 열은 재생성과 같아야 · 접촉 열 (가운데 행) 은 모든 pairs 프레임이 없어 다시 못 만든다 (판정에 안 쓴다) |

## 7. 시험 (unittest · pytest 없음)

### 7-1. 목록

| 시험 | 보는 것 |
|---|---|
| test_a (새) | §1 의 실제 두 줄 (F_bot 나머지 · ke 는 시험용 채움) 을 step 20000 에 넣은 2,628 행 흔적: 기본 규칙 = 통과 · 첫 줄 유지 (F_top 1492.34103130793) · 기록 칸 (완전 같음 1 = step 0 · 허용폭 안 26 · 행 쌍 [20000, 103, 104]) · 옛 규칙 = `conflicting_duplicate_step:20000:disp_band_um:line_104` (395821 과 같은 글자) · 끝 줄 변형은 104 행을 남김 |
| test_b (새) | 같은 흔적 + 런이 쓰는 꼴의 CSV (`s5.postprocess_stage5` 가 씀 = 첫 줄) 로 자기 재계산 경로 — 새 규칙 통과 · 옛 규칙은 395821 사유 |
| test_c (새) | 반례: 변위 상대 2e-12 거부 · 0.9e-12 통과 · 힘 2e-2 × 곡선 최대 거부 · 0.5e-2 통과 (각 두 순서) · 세 줄 거부 · 경계 아닌 중복 (근사 같음) 거부 · 순서 바꿈 = 같은 판정 + 파일상 첫 줄 유지 · 곡선 최대 0 인 열 (같은 0 통과 · 1e-30 거부) · 비유한 거부 |
| test_d (새) | 끝-끝: 모의 LAMMPS (모든 경계에 끝자리만 다른 두 번째 줄) + 옛 규칙 run-all → 395821 과 같은 실패 (FAILED_INCOMPLETE · 3/23 · 20 팔 `…_exception` 격리 · 사유 `…:20000:disp_band_um:line_104`) → 새 규칙 run-all 대조군 COMPLETE 23/23 → refinalize-preserved: rc 0 · LAMMPS 호출 0 · **원 폴더 sha256 전후 같음** · 8B1 셋 폴더 sha256 같음 · 재확정 20 팔의 원자료 = 보존 원본 sha256 · 영수증 provenance · null 칸 · 민감도 · **평가가 대조군 run-all 평가와 같음** · 새 폴더의 모든 파일에 임시 경로 0 |
| test_e (새) | 가드: 같은 폴더 · 원 폴더 안 · 비지 않은 새 폴더 · 틀린 원 팩 sha256 (코드 신원 불일치) · 등록 문서 없음 · 잡 번호 `39582x` · 빈 잡 번호 · 원 팩 sha256 꼴 아님 → 모두 rc 1 · 코드 신원 · 문서 · 잡 번호 · sha 꼴 거부 때 새 폴더를 만들지 않음 · 원 폴더 무변경.  원 사본의 한 보존 pull_trace (S7C_plam25_B_s202_p95) 의 40000 두 번째 줄 F_top 에 +500 nN (허용폭 밖) → 그 팔만 미게시 (사유 `conflicting_duplicate_step:40000:F_top_nN…`) · `REFINALIZED_W23_02B_INCOMPLETE` (22/23 · rc 1) · s202 브래킷 null · 원 사본 무변경 |
| test_17 (고침) | R2-A 의 뜻을 W23-02b 로: 1e-9 nN 차 = 받아들임 (두 순서 · 첫 줄 유지) · 옛 규칙 = 두 순서 거부 (원 반례 보존) · 가짜 충돌을 허용폭 밖 (곡선 최대의 1.01e-2) 으로 옮겨 두 순서 거부 · 끝자리 0 만 다른 값 = 완전 같음 |
| test_10 (주석만) | 가짜 충돌 2440 vs 12000 nN (차 9560 nN) = 남는 줄의 곡선 최대 기준 약 3.9 배 (2440 줄이 남을 때) · 약 0.80 배 (12000 줄이 남을 때) → 두 순서 모두 새 허용폭 밖이라 뜻 그대로 |

### 7-2. 고치기 전 → 뒤 (이 리포 · 대역 사용 · `evidence/`)

| 묶음 | 고치기 전 | 고친 뒤 |
|---|---|---|
| 원래 시험 30 개 (시험 · 팩 둘 다 원래 · 대역 설치 두 줄만 추가) | 30/30 OK (`00_baseline_original_tests_original_pack.txt`) | — |
| 새 시험 5 개 | 0/5 (실패 4 · 오류 1 — test_a · test_b 의 실패 사유 = `conflicting_duplicate_step:20000:disp_band_um:line_104` (395821 과 같은 글자) · test_c 는 거부 사유에 새 꼴 (`W23-02b_…`) 이 없어 실패 · test_d 는 395821 재현까지 통과하고 새 규칙 대조군 rc 1 에서 실패 · test_e 오류 = 새 모드 없음 (argparse 종료 2)) (`01_…`) | 5/5 OK (`03_…`) |
| 고친 test_17 포함 기존 30 개 | 29/30 (test_17 실패 · 사유 `conflicting_duplicate_step:20000:F_top_nN:line_103`) (`02_…`) | 30/30 OK (`03_…`) |
| `scripts/test_stage8_known_answers.py` (스크립트) | — | T0–T9 PASS · rc 0 (팩을 import 하지 않는다) (`04_…`) |
| `scripts/test_stage7b_multiseed.py` | 이 리포에서는 import 실패 (s6 원본 없음 · 이 묶음 전부터 같음) (`05_…`) | 대역을 넣고 돌리면 12 개 중 통과 11 · 오류 1 (대역에 Arm A 의 `build_cb_cluster_bed_on_cnf` 없음 · 팩은 이 함수를 쓰지 않는다) (`06_…`) |

### 7-3. 대역 (중요한 한정)

- 이 리포에는 `carbon_peel_stage6_bonus_run.py` · `carbon_peel_stage7_physics_run.py` 원본이 없다 (agy 로컬에만 · `docs/reviews/doc_refs_allowlist.tsv` 의 external 줄).  그래서 팩 자체가 이 리포에서 import 되지 않고, 위 숫자는 전부 **시험 전용 대역** (`scripts/wad_followup_test_standins.py`) 으로 낸 것이다.
- 대역은 원본이 import 경로에 **없을 때만** 들어간다 (원본이 있는 번들 · 서버에서는 아무것도 안 한다).  대역 s6 = 리포의 정본 s101 정착 CNF 의 위상 + 시드별 결정적 섭동 · Ag–C 층 = 실제 Stage 1 의 CB · Ag 입자 · 대역 s7 덱 = 7B 가 찾는 문자열을 품은 **글** (모의 LAMMPS 는 표지 문자열만 본다).
- ⇒ **서버 (원본 모듈) 에서 같은 시험 35 개를 다시 돌려야 한다** (§8-1).  거기서 `[TEST-STANDIN]` 줄이 나오면 원본이 없다는 뜻이다.

## 8. 서버 실행 절차 (CPU · LAMMPS 0 · 분 단위 [추정])

```bash
# 0) 원 출력 폴더는 읽기만 한다.  코드는 원 번들 사본 + 새 파일 넷 (원 번들 = 395821 이 돈 코드 · s6 · s7 원본 포함).
cd <작업 폴더>
cp -a <원 번들 폴더> wad23_refin_code
sha256sum wad23_refin_code/scripts/carbon_peel_followup_23run_pack.py
#    기대 7c44fc9f09dc59bdde347a3fdaab9ebeb674fa17a95f8c2a16c2a54cf8333747 — 다르면 그 값을 아래 --source-pack-sha256 로 준다
cp <리포 사본>/scripts/carbon_peel_followup_23run_pack.py \
   <리포 사본>/scripts/test_wad_followup_23run_pack.py \
   <리포 사본>/scripts/test_wad_w2302b_refinalize.py \
   <리포 사본>/scripts/wad_followup_test_standins.py  wad23_refin_code/scripts/
cp <리포 사본>/docs/reviews/wad_23run_w2302b_amendment_20261207/registration.md wad23_refin_code/registration_w2302b.md
sha256sum wad23_refin_code/scripts/carbon_peel_followup_23run_pack.py   # 이제 새 팩 — 기대 (v8.1) 253bb96489d39ccb7ff86572bcee4057a9cd7590744120e22e33b314b4dd865e  (v8 = 66af516f…)
sha256sum wad23_refin_code/registration_w2302b.md          # 영수증에 묶이는 값 — 기록

# 1) 시험 (원본 모듈 · 대역 꺼짐)
cd wad23_refin_code
python3 -m unittest scripts/test_wad_followup_23run_pack.py scripts/test_wad_w2302b_refinalize.py > ../w2302b_tests.txt 2>&1; echo "rc=$?"
tail -3 ../w2302b_tests.txt                     # Ran 35 · OK
grep -c TEST-STANDIN ../w2302b_tests.txt        # 0 이어야 한다

# 2) 원 폴더 지문 (전)
( cd <작업 폴더>/out_wad_followup_23run && find . -type f -print0 | sort -z | xargs -0 sha256sum ) > ../w2302b_src_before.sha256

# 3) 재확정
python3 scripts/carbon_peel_followup_23run_pack.py --mode refinalize-preserved \
  --from-out-dir <작업 폴더>/out_wad_followup_23run \
  --out-dir <작업 폴더>/out_wad_followup_23run_refin_w2302b \
  --amendment-doc registration_w2302b.md --source-job-id 395821 > ../w2302b_refin.txt 2>&1; echo "rc=$?"
tail -2 ../w2302b_refin.txt                     # [REFINALIZE_PRESERVED REFINALIZED_W23_02B] verified=23/23 ... lammps_runs=0

# 4) 원 폴더 지문 (후) — 같아야 한다
( cd <작업 폴더>/out_wad_followup_23run && find . -type f -print0 | sort -z | xargs -0 sha256sum ) > ../w2302b_src_after.sha256
cmp ../w2302b_src_before.sha256 ../w2302b_src_after.sha256 && echo SOURCE_UNCHANGED

# 5) 돌려줄 묶음 (판정 열기 전에 agy 반박 순서는 1저자)
cd <작업 폴더>
tar -czf w2302b_refin_return.tgz out_wad_followup_23run_refin_w2302b w2302b_tests.txt w2302b_refin.txt w2302b_src_before.sha256 w2302b_src_after.sha256
sha256sum w2302b_refin_return.tgz
```

- 재확정이 rc 1 이면 끝 줄 (`[REFINALIZE-REFUSED]` · `[REFINALIZE-FAILED]` · `[LOCK-CONTENTION]` · 또는 상태 줄) 이 이유다.  가드 · 신원 확인 단계 (§4 의 1–3) 의 거부면 새 폴더를 만들지 않는다 · 쓰기 단계에서 멈추면 새 폴더에 일부가 남을 수 있다 — 어느 쪽이든 새 폴더를 지우고 새 이름으로 다시.  `REFINALIZED_W23_02B_INCOMPLETE` 면 요약의 `unverified_diagnostics` 를 그대로 가져온다 (판정 열람 금지).
- 이 절차는 원 폴더에 아무것도 쓰지 않는다.  ⚠ 원 폴더를 대상으로 다른 모드를 돌리지 않는다 — run-all 은 원 요약 · 영수증 · 보고를 `_superseded_published/` 로 옮기고 20 팔을 LAMMPS 로 새로 돌린다 (= 재실행 · 1저자 Q1 (가) 와 어긋남) · analyze-only 는 원 폴더에 분석 파일을 쓴다 [코드 판독].

## 9. 한정

- 시험 숫자는 대역으로 냈다 (§7-3) — 원본 모듈로는 서버 시험이 처음이다.
- (a) 허용폭 여유 1.4 배 (§3) · 순서 바꿈 판정 불변은 (b) 에서 산술 한정.
- 재생성 bed · deck sha256 은 관측이 아니다 (보존 폴더에 원 bed.data · 덱이 없다).  복사 팔 셋으로 재생성 일치만 교차 확인하고, 어긋나도 게시는 막지 않는다 (요약의 `regeneration_crosscheck_copied_arms` 로 본다).
- 6 칸 null (§6) — 판정 지표가 아니다 (평가 함수는 이 칸을 읽지 않는다 · 코드 판독).
- `s6.parse_states` 를 원 stdout 대신 보존 표식 글 (STATE_ 줄) 에 부른다 — 원본 함수가 STATE_ 줄만 읽는지 [미확인].  판정에 쓰는 P_form / P_oper achieved 는 verify 가 엄격 파서로 표식에서 따로 대조한다 (2e-3).
- 6C 보존 폴더의 `bonds_raw/` 5 시점 = 코드 판독상 있다 · 서버 확인 전 (없으면 그 팔은 검증에서 거부된다).
- 이 모드는 395821 꼴 (canonical 23 · W23-02 경계 중복 실패) 에만 쓴다.  다른 실패 사유 팔은 건드리지 않고 진단에 적는다.
- "fix print 가 setup 에서 다시 찍는다" · "첫 줄 = LAMMPS 가 조기 정지 판단에 쓴 값" · "두 번째 줄이 다른 까닭" 은 [추정] (§2).  7C 덱 생성기는 이 리포에 없어 직접 보지 못했다.
- 재확정 코드의 git 칸 (`refinalize_code_git_sha`) 은 git 이 없는 번들 사본에서는 원 번들 MANIFEST 의 해시 표지가 된다 — 새 팩을 가리키지 않는다.  새 팩의 신원은 같은 영수증의 `refinalize_pack_sha256` 로 본다 (§8 의 0 에서 기록).
- 민감도 (f) 는 보고 전용 — 판정 · 게시에 쓰지 않는다.

## 10. 열린 질문 (1저자 · 권고 한 줄씩)

- **Q1** (이미 본 6C 결합 수) agy 반박 요청서에 §5 의 6C 결합 수 열람 사실을 넣을까? — 권고: 넣는다 (숨기지 않는다 · 규칙 선택에는 쓰지 않았다).
- **Q2** (a) 허용폭 1e-12 의 여유 1.4 배를 그대로 둘까? — 권고: 그대로 (넘는 런은 멈춤 쪽 · 늘리려면 새 등록).
- **Q3** 재생성 bed/deck sha256 을 영수증 윗단 칸에 둘까 (지금 = 두고 출처 표지) null 로 둘까? — 권고: 지금대로 · 서버의 8B1 교차 확인이 어긋나면 null 로 바꾼다.
- **Q4** 팩 판을 v7 → v8 로 올린 것 (앞으로의 run-all 영수증 세대 구분) — 권고: 그대로.
- **Q5** 서버 실행 순서 — 권고: agy 반박 (이 문서 · 코드) → 서버 시험 35 → 재확정 → 돌려받은 묶음 반입 → 판정 열람.

## 11. 12-07 개정 — agy W23B-1207 조건 2 (1저자 Q1 (나))

- agy W23B-1207 (조건부 GO · 판정문 `docs/reviews/agy_review_w2302b_amendment_20261207.md`) 조건 2: 재확정 영수증의 일괄 표지 "사후 규칙 바꿈 (값 열기 전 등록)" 을 그대로 쓰지 않고 한정한다 — §5 에 적은 대로 6C STATE_BONDS_AFTER_FORM 결합 수와 S7C_plam30_B_s101_p95 일부 행을 진단 중 이미 봤기 때문.
- 고친 것 = 팩 상수 둘 (`REFINALIZE_AMENDMENT_LABEL` · `REFINALIZE_AMENDMENT_LABEL_KO`) + 그 값을 고정하는 시험 두 줄.  새 한국어 표지 = 판정문 조건 2 문구 그대로: "사후 규칙 바꿈 — 7C 브래킷 및 6C 강도비 (>2.0x) 판정 지표 열람 전 등록; 6C STATE_BONDS_AFTER_FORM 결합 수 (성형 파단 단조성과 직결) 및 S7C_plam30_B_s101_p95 일부 행은 진단 중 기열람 (단 W23-02b 는 pull_trace 중복만 대상으로 하며 6C 결합 수에 영향 없음)".  영문 표지 = `POST_HOC_RULE_AMENDMENT_REGISTERED_BEFORE_7C_BRACKET_AND_6C_RATIO_METRICS_OPENED_6C_BOND_COUNTS_AND_S7C_PLAM30_ROWS_PREVIEWED`.
- 규칙 · 판정 · 조립 · 검증 함수 무변경 (상수 두 줄 · 시험 두 줄).
- 시험 먼저: 시험만 바꾼 상태 = `test_wad_w2302b_refinalize.py` 5 개 중 1 실패 (옛 표지 글자가 나옴 · `evidence/07_label_before_fix_test_wad_w2302b_refinalize.txt`) → 상수 고친 뒤 = 두 시험 파일 35 개 OK (이 컨테이너 · 원본 s6 · s7 없어 대역 4 줄 · `evidence/08_label_after_fix_both_test_files.txt`).  서버에서 원본 모듈로 35 를 다시 돌린다 (조건 1 (a) · §8 의 1).
- 서버 보조 스크립트 (12-07 · agy W23B 조건 1 (b) · (c) · W23B-P202 · P204 운영 가드 · 읽기만): `server/w23_continuity.py` (395821 반환 tar ↔ 원 출력 폴더 파일별 sha256 · 빠짐 · 남음 → CONTINUITY_OK 일 때만 재확정) · `server/w23_cond1c.py` (재확정 요약에서 상태 · 8B1 재생성 대조 · 팔별 peel_completion_mode · last_variant_early_stop_replay 같은지만 · 판정 지표 · 수치 차이는 출력 안 함).  모의 자료로 양성 · 변조 · 남는 파일 · tar 없음 네 경우 확인.

