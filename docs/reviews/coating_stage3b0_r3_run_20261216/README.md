# 코팅 2D MPM Stage 3B-0 r3 — 도구 · 실행기 · 시험 (개발 자료 · 판정 아님 · 2026-12-16)

> **표지 (영수증 · 요약 출력에 그대로)**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · 개정 `G3B0-R3-LA-C2` (그 아래 `G3B0-R2-C1` · `GC-1`) · 노트 "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".
> **이름 (등록 Q12 · 도구에서 고정)**: 등록 `coating_stage3b0_r3_7disk_baseline_20261216_v1` · study scope `STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2` · 판정 `3B0_R3_PASS` / `3B0_R3_HOLD` / `3B0_R3_TECH_HOLD` · 사유 `GATE_FAIL_L` · `GATE_FAIL_NEG` · `GATE_FAIL_C` · `TECH_ARM` · `TECH_TOOL` · `TECH_RESOURCE` · 우선순위 TECH > HOLD > PASS.
> **근거**: 등록 v0.4 `docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md` (1저자 12-16 비준 = §10 Q1–Q14 권고대로 · 그 파일 sha256 `e75a0ef7…` 를 시험이 지킨다) §4 · §6 · §11 · 두 창 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_20261216.md` · `docs/reviews/rebuttal_compare_coat3b0r3_v03_20261216.md` · `docs/reviews/rebuttal_compare_coat3b0r3_v04_20261216.md` 의 도구 단계 항목.
> **지위**: 도구 · 시험만 (**개발 자료**).  등록 런 0 건 · 계산 서버 접속 0 · 잡 제출 0.  이 컨테이너에서 돈 MPM 은 연기 시험 (12c 짧은 단계 · 18 · 24 · 36 · 48c 각 200 걸음 · probe 2 걸음 · 시드 s202 · s101) 뿐이고 등록 칸 값이 아니다.  관문 시드 s404 는 기하 검사만 (MPM 걸음 0).  ⚠ 정정 12-16 (Codex T111 · 원문은 그대로 둠) — 등록 9 팔 본 런 0 건.  공식 시험 `test_51` 은 s404 7 팔에도 팔당 5 걸음 (PINCH 2 · DWELL 1 · RELEASE 1 · HOLD_FREE 1) 의 축소 단계를 등록 격자에서 실행했다 (시험 1 회당 합 35 걸음 · 위 연기 목록에서 빠졌던 것 · 로그에 관문 값 없음 · 축소 영수증은 `--verify-out` 이 등록 밖으로 거부 · 결과 판정에 쓰지 않음 · 실행 횟수는 기록 없음 [미확인]).  발사용 사전 측정 시드 = s202 (근거 = `docs/reviews/codex_review_coat3b0r3_tool_recheck_20261216.md` T111).  발사 순서 = 두 창 구현 재확인 GO → r2 HOLD 봉인 확인 (Q13) → 발사 전 점검 (s404 기하 서버 재현 · 사전 측정) → **1저자 발사 승인** (등록 §4-4).
> **동결 자산 0 바이트 무변경**: 잠긴 3A · 3B · pilot · r2 모듈 겸 평가기 · C-0 드라이버 · r2 · C-0 실행기와 블록 · 기하 기록 (s303 · s404) · r2 · C-0 회수 원자료 (시험 `test_50` 이 sha256 로 지킨다).  동결 함수는 읽기 전용으로 감싼다 — 모듈 속성을 그 호출 동안만 바꾸고 `finally` 로 되돌린다 (`test_29` 가 되돌림을 본다).

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 | 닫지 않는 것 |
|---|---|
| r3 도구 `scripts/coating_mpm_stage3b0_r3.py` (팔 9 · 판정기 · 영수증 · 감싸개 · 사전 측정식 · 묶음) · 실행기 · 블록 · 생성기 · 시험 (시험 먼저) | 등록 런 자체 (1저자 발사 승인 뒤) · 관문 값 · 판정 |
| 등록 §11 의 시험 요구 (§8 대응표) + 대조표 도구 단계 여섯 (`R3VA-P201` · `R3VA-P301` · `R3VA-P302` · `R3WC-P201` · `R3WA-P301` · `R3WA-P302` · §9) | 원장 상태 바꾸기 · 진행 기록 · CLAUDE.md (본 세션 몫) |
| 실행기 결함 `SELF-241` 고침 (`squeue` 오류 ↔ 큐에서 빠짐) · `SELF-239` (gzip 머리 시각 고정) · `SELF-240` (TECH 출력에 비교 수치 없음) | r2 HOLD 봉인 · 서버 재현 (발사 전 점검 몫) |
| 등록 이름 · 팔 ID 문자열 고정 (Q12) | 등록 문턱 · 식 · 팔 · 시드 · dt · 걸음 (한 글자도 안 바꿈) |

## 1. 팔 9 (등록 §4-1 그대로 · `--plan` 으로 다시 찍힌다)

| # | 팔 ID | c (grid) | seed | ν | dt (`float.hex` · C-0 영수증과 같음) | 걸음 | 역할 |
|---|---|---|---:|---|---|---:|---|
| R1 | `S3B0R3_C18_MU50_DT36_S404` | 18 (300) | 404 | 1/2 | `0x1.3a109b750f4b7p-12` (= C-0 D0) | 52,660 | C · L · 비영 |
| R2 | `S3B0R3_C24_MU50_DT24H_S404` | 24 (400) | 404 | 1/2 | `0x1.d718e92f96f13p-13` (= D6) | 70,213 | C · L · 비영 |
| R3 | `S3B0R3_C36_MU50_DT36H_S404` | 36 (600) | 404 | 1/2 | `0x1.3a109b750f4b7p-13` (= D7) | 105,319 | C · L · 비영 |
| R4 | `S3B0R3_C18_MU50_DT36H_S404` | 18 (300) | 404 | 1/4 | `0x1.3a109b750f4b7p-13` (= D1) | 105,319 | C (18c 시간쌍 고운 쪽) · L · 비영 |
| R5 | `S3B0R3_C24_MU50_DT24Q_S404` | 24 (400) | 404 | 1/4 | `0x1.d718e92f96f13p-14` (= D2) | 140,425 | C · L · 비영 |
| R6 | `S3B0R3_C36_MU50_DT36Q_S404` | 36 (600) | 404 | 1/4 | `0x1.3a109b750f4b7p-14` (= D3) | 210,635 | C · L · 비영 |
| R7 | `S3B0R3_C36_MU50_DT36H_S202` | 36 (600) | 202 | 1/2 | `0x1.3a109b750f4b7p-13` (= D7) | 105,319 | NEG · L · 비영 · 재생 대조 (r2 `S3B0R2_C36_MU50_DT36H_S202`) |
| R8 | `S3B0R3_C36_MU50_DT36H_S101` | 36 (600) | 101 | 1/2 | `0x1.3a109b750f4b7p-13` (= D7) | 105,319 | NEG · L · 비영 · 재생 대조 (C-0 `C0D_D7_C36_DT36H_S101` 의 PINCH · DWELL) |
| R9 | `S3B0R3_C48_MU50_DT48H_S404` | 48 (800) | 404 | 1/2 | `0x1.d718e92f96f13p-14` (= D4) | 140,425 | C-2 (P_bar_W 사다리 3) · L · 비영 |

- dt = `dt_cfl(c) × ν` (잠긴 3A) · 단계표 = r2 `build_stage3b_r2_phases(dt)` 네 단계 (PINCH · DWELL · RELEASE · HOLD_FREE) 그대로 · 걸음 9/9 = 등록 표 (`test_01` · `test_02`).  R7 의 단계 경계 PINCH 1–54,962 · DWELL 54,963–61,640 · RELEASE 61,641–91,964 · HOLD_FREE 91,965–105,319 · `T_tot` 15.772039774.  48c ν 1/4 (280,848 걸음) 은 팔이 아니다.
- 팔당 한도 = 128,700 s (35.75 h) — 잡 36 h 안에서 팔이 스스로 멈추고 `TIME_LIMIT` 영수증을 남긴다.  워커 9 · 큰 팔부터 (R9 → R6 → …).

## 2. 판정기 (등록 §6 · 코드 자리)

| 관문 | 내용 (정본 = 등록 §6) | 코드 |
|---|---|---|
| `G3B0-R3-L` | 동결 r2 `_verify_finite_gl` 조건 (단 `sum_pos_subproj != 0` 하나만 L-A 로 바꿈) + r2 영수증 검증기 꼴 + r3 단계표 검증.  **L-A (a)** 네 부분 합 유한 · ≥ 0 · 저장된 합 = ((se_se + st1) + blade) + st2 비트 같음 · 합 ≤ 1e-12 · max(max_w_b, 7 · U_REF = 3.166725394818511e-05).  **L-A (b)** 같은 호출 안 직접 비교의 위반 수 `n_viol_b == 0` (w > 1e-12 · max(\|W_b\|, E_scale)) — 비 (`ratio_max_b`) 는 기록만 | `la_a_check` · `la_b_violation` · `judge_la` |
| `G3B0-R3-NEG` | R7 · R8 꼬리 창 0 / (분리 + 이탈 = 7) · `eps == 0.0` · `per_disk_tail_am_jn_max` 모두 0 · 전원 이탈은 정상 완주 (0 / 0 / 7) | `classify_attempt` 의 NEG 절 |
| `G3B0-R3-C` | 비영 압착 (9 팔) · 시간쌍 r2 `_rel_pair_strict` (P_bar_W 24c R2 ↔ R5 · 36c R3 ↔ R6 / P_dwell 18c R1 ↔ R4 · 24c · 36c) · GC-1 r2 `_eval_gc1_scale_invariant` + 덧씌움 `ga ∧ (sat ∨ (ord ∧ R ≥ R_min))` (P_bar_W R2 → R3 → R9 · R_min 1.677 / P_dwell R1 → R2 → R3 · 0.843) · `ord_ok` 참의 R `null` = ∞ · 비유한 입력은 동결 함수 전에 TECH-팔 | `eval_time_pair` · `eval_ladder` · `gc1_overlay` · `c_rules_eval` |

- **TECH ↔ FAIL (§6-4)**: 먼저 가르기 = 실행 기록 (팔마다 영수증과 따로 · `run_record.json`) → 예외 · 정제 전 비유한 기록 (재귀 깊이 0) → 파생 결측 (PINCH 하중 비유한 → `P_bar_W*` · `I_pinch` · 빠진 집계 / DWELL → `P_dwell` / 걸음 비유한 → 합 · 양수 건 합계) → 관문.  같은 칸 같은 종류 두 번 (같은 비트 · 같은 자리) = 결정론적 FAIL · 아니면 다시 돈 판으로 판정 · 그 판도 TECH = `3B0_R3_TECH_HOLD` · 핀마다 시도 2 회 (환경 교체 포함 · 세 번째 없음).  예외 귀속: `MemoryError` (관측용 추가 호출 포함) → TECH-자원 · 잠긴 엔진 (동결 런타임 모듈) 안 · 걸음 도중 → TECH-팔 · 걸음 루프 뒤 후처리는 입력이 비유한에서 파생됐으면 TECH-팔, 유한하면 TECH-도구 · r3 코드 · 관측기 내부 (`ArithmeticError` 포함) → TECH-도구.  코드 = `classify_attempt` · `resolve_arm` · `attribute_exception` · `classify_exception` · `rerun_allowed` · `plan_env_change_rerun`.
- **출력**: 요약 `r3_summary.json` 은 먼저 지우고 원자적으로 다시 쓴다 (실패 경로에 PASS 요약이 남지 않게) · TECH 요약에는 비교 수치 · 가상 판정표 · 보고 칸이 없다 (`SELF-240` 꼴) · 보고만 칸 (§6-6) 과 가상 판정표 (§6-7 · S1–S10 · L1–L3) 는 판정 함수의 입력이 아니다 (`test_34` 가 보고 칸을 바꿔도 판정이 같음을 본다).

## 3. 감싸개 (동결 함수 읽기만)

| 감싸개 | 무엇을 | 대조표 항목 |
|---|---|---|
| `R3Observer` (날 투영) | 실제 투영 호출과 관측용 추가 호출 (`cm.grid_ke` 두 번) 을 따로 셈 · 단계별 호출 수 · 날 법선 충격량 양수 횟수 · 최댓값 (NaN 은 셈하지 않음) · 걸음별 L-A (b) 직접 비교 · 양수 건 기록 (걸음 순) · 정제 전 비유한 기록 · `MemoryError` 먼저 (TECH-자원) · 그 밖 관측기 내부 오류 (TECH-도구) | `R3WC-P201` · R3VC-P202 |
| `SanitizeRecorder` | 동결 `_sanitize_json` 의 맨 위 호출 (재귀 깊이 0) 에서만 트리를 한 번 돌아 nan · +inf · −inf 를 자리와 함께 기록 (자기 재귀로 세 번 세지 않음) | `R3VA-P301` |
| `PostLoopRecorder` | 걸음 루프 뒤 r2 후처리 함수에 들어간 입력의 비유한 여부 · 예외를 낸 함수 | R3VA-P101 |
| `LockCheckRecorder` | r2 잠금 검사 `_verify_locked_upstream_hashes` 의 원 예외 종류 · 자리 (L403 의 `RuntimeError` 는 원인을 잃는다) | `R3WA-P301` |
| `CoreTracker` | 잠긴 코어가 돌아왔는지 (걸음 루프 뒤 예외의 시점 판정) | §6-4 예외 귀속 |

## 4. 발사 전 사전 측정 (등록 §4-3 · 결과 전 고정)

- probe = 36c · 48c 를 따로 한 프로세스씩 · 시드 **s202** (s404 는 발사 전 MPM 0) [⚠ 정정 12-16 (Codex T111 · 원문은 그대로 둠) — 등록 본 런 · probe 의 s404 걸음은 0 이지만 공식 시험 `test_51` 이 s404 7 팔을 팔당 5 걸음 축소 단계로 적분했다 (시험 1 회당 합 35 걸음 · 결과 판정에 쓰지 않음 · 머리 '지위' 줄의 정정과 같음) · 발사용 사전 측정 시드 = s202 그대로] · ν = 1/2 dt · 날을 클러스터 꼭대기에서 · 관측기 포함 · 200 걸음 · 기계 열쇠 (CPU 모델 · 코어 수) 기록 · 폴더마다 한 번만 (좋은 값이 나올 때까지 다시 돌리지 않는다).
- 예측 (팔마다) = C-0 실측 걸음당 (같은 격자 · 같은 ν · 둘이면 큰 쪽: R1 = max(D0, D5) · R2 = D6 · R3 · R7 · R8 = D7 · R4 = D1 · R5 = D2 · R6 = D3 · R9 = D4) × (새 probe 걸음당 큰 값 ÷ C-0 probe 걸음당 · R9 는 48c `453.89964228030294` ms · 나머지 36c `251.55828224960715` ms) × r3 걸음.
- **발사 ⇔** 아홉 팔 모두 예측 × 1.5 ≤ 35.75 h ∧ rss48 + (워커 − 1) × rss36 ≤ 0.8 × 잡 메모리 ∧ probe 정상 (C-0 꼴 + 관측기 교차 검사 참 + 기계 열쇠).  판정은 이 식 하나로만 한다 (경계 근처 ms 를 반올림해 쓰지 않는다) · C-0 의 '48c = 비 × r2 36c 실측 최대' 식은 쓰지 않는다 (도구 파일에 그 상수가 없음을 `test_40` 이 본다).  못 넘으면 발사하지 않고 1저자 (R9 를 저절로 빼지 않는다).
- 결정 줄 (`.s3r3_probe_status`) 은 결과 파일 (`r3_probe.json`) 에서 규칙을 다시 계산해 같을 때만 쓰이고, `start` 가 그 둘이 같은지 다시 본다.

## 5. 실행 순서 (서버 이름 · 주소 없이 · 붙여 넣을 줄)

1. (리포) 코드 묶음: `python3 scripts/make_coating_stage3b0_r3_block.py --make-code-tgz r3_code.tgz` → 18 파일 (r3 드라이버 + C-0 의 동결 런타임 15 + C-0 드라이버 + s404 기하 기록 · 시험 파일은 싣지 않음) [⚠ v2 (12-16): **20 파일** = + 재생 기준 둘 (R7 ↔ r2 · R8 ↔ C-0 영수증 · R3T-P201) · §12] · 중립 소유자 · gzip 머리 시각 고정 (같은 파일이면 같은 바이트 · `SELF-239`).  블록 = `docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt` (첫 줄 `set +H` · md5 확인 뒤에만 실행기 설치 · 본문 `!` 0 · 탭 0 · CR 0).
2. (계산 서버) 코드 풀기: `mkdir -p ~/coating_r3_20261216/code && tar -xzf ~/r3_code.tgz -C ~/coating_r3_20261216/code`
3. 설치 + 점검 (발사 안 함): `S3R3_PY=<venv_python> bash ~/r3_block.txt` → `CHECK_OK` (코드 핀 18/18 [⚠ v2: 20/20] · 드라이버 `--check` = `CHECK_R3_OK` · s404 기하 4/4 + 기록과 칸마다 엄격 상대식 1e-12 · 0 은 정확 일치).
4. 사전 측정: `S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh probe` → `PROBE_DONE decision=LAUNCH_OK` 또는 `LAUNCH_BLOCKED` (그때는 발사하지 않고 1저자).  [⚠ v2: 결정 줄은 기록의 워커 · 잡 메모리 · 걸음이 이 폴더 값과 같을 때만 (R3T-P108)]
5. **두 창 구현 재확인 GO · r2 HOLD 봉인 · 1저자 발사 승인 뒤**: `S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh start --confirm-first-author-go --confirm-dft-notified --confirm-r2-hold-sealed` (세 인자가 다 있어야 · 같은 폴더 두 번째 제출 거부 · [⚠ v2: 기록이 이 등록 · s202 · 200 걸음 · 워커 9 일 때만 · 사전 측정식을 이 발사의 잡 메모리로 다시 셈 · 잡 번호 = `;` 앞 숫자만 (R3T-P108 · P302)] · `--cpus-per-task=9` · `--time=36:00:00` · 팔당 `--limit-s 128700`).
6. 지켜보기: `watch -n 30 'squeue -u "$USER"; bash ~/coating_r3_20261216/r3_run.sh status'` — `status` 는 관문 값을 찍지 않는다 (`arms_done=n/9` · 상태 · probe 결정만).
7. TECH-자원 다시 돌리기 (그 팔만 · 평가기가 허락할 때만 · 팔마다 한 번 [⚠ v2: 평가기 규칙 그대로 — 핀마다 두 번까지 · 다음 시도 = 폴더 최댓값 + 1 · 제출 전 코드 핀 · 큐 검사 (1 코어) · 드라이버 `--check` · 아홉 팔 환경 교체 = `rerun-env` · §12]): `S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh rerun --arm <팔 ID> --confirm-first-author-go --confirm-dft-notified`
8. 회수: `S3R3_PY=<venv_python> bash ~/coating_r3_20261216/r3_run.sh bundle` (완전 검증 · 실패 시 `bundle-partial`) → 요약 · 팔 영수증 · 실행 기록 · probe 결과 · 회계 줄 · `env_host.json` · `SHA256SUMS.txt`.  묶기 전 위생 검사 (그 기계의 호스트 이름 · 계정 · 홈 · 실행 폴더 + 리포 밖 금지 목록 `S3R3_DENYLIST_FILE`) 에 걸리면 거부.
9. (리포) 1저자가 올린 묶음을 원자료 폴더에 풀고 `python3 scripts/coating_mpm_stage3b0_r3.py --verify-out --out <폴더>` → `--evaluate-only --out <폴더>`.

## 6. 실행기 (C-0 판 + `SELF-241`)

| 원장 | 바뀐 것 |
|---|---|
| `SELF-241` | `status` 가 `squeue -j` 종료 코드 ≠ 0 이면 오류 문구 (`error: ` 뒤를 글자만 남겨) 와 회계 (`sacct -P` State · 파싱용 출력이라 `OUT_OF_MEMORY` 처럼 긴 상태가 10 칸에서 잘리지 않는다) 로 가른다: 회계가 있으면 `state=LEFT_QUEUE_ACCOUNTING_<STATE>` + 출력 폴더의 `job_accounting.txt` (`<잡 번호> <STATE>`) · 없으면 `state=SQUEUE_ERROR_RC_<rc>` · 종료 코드 0 인데 빈 줄이면 `FINISHED_OR_LEFT_QUEUE_NO_ACCOUNTING` |
| C3R2A-P202 꼴 | `S3R3_*` 변수만 읽는다 · 범용 `RUN_DIR` · `OUT_DIR` · `CODE_ROOT` · `PY_VENV` 와 C-0 의 `C0D_*` 가 셸에 있으면 '무시' 한 줄 · 생성기 lint 가 그런 변수 읽기를 막는다 |
| C3R2C-P203 꼴 | `check` · `status` 첫 줄 = `ACTIVE run_dir=… code_dir=… out_dir=…` · 단계 표지 `.s3r3_stage_marker` (등록 이름 한 줄) 가 정확히 맞아야 `check` 밖의 명령이 움직인다 · 표지 없는 비어 있지 않은 폴더 = 거부 |
| 새로 | `start` 세 확인 인자 (1저자 GO · DFT 쪽 알림 · r2 HOLD 봉인) · probe 결정 재현 대조 · `rerun --arm` (평가기 `--rerun-check` 가 허락할 때만 · 팔마다 한 번 · `--attempt 2`) [⚠ v2: 시도 번호 = 평가기가 준 값 (2–9) · 시도마다 한 번 · `rerun-env` 새로 · 회계는 rc 0 + 알려진 상태 한 줄일 때만 기록 · §12] |

- 제출 전 검사 (C-0 꼴): `sinfo` · 같은 이름 잡 없음 · qos 사용 코어 + 요청 ≤ 60 · 요청 + 다른 웨이브 몫 20 ≤ 60 · 코드 핀 · 드라이버 `--check`.

## 7. 시험 (`scripts/test_coating_mpm_stage3b0_r3.py` · unittest · 52 개) [⚠ v2: 71 개 · §12-5]

- **고치기 전 (시험 먼저 커밋 `7f5d20522`)**: 52 개 모두 실패 — 오류 51 (도구 모듈 없음 48 · 생성기 모듈 없음 2 · README 없음 1) · 실패 1 (실행기 없음 · bash 종료 코드 127).  모두 '그 파일이 아직 없다' 는 옳은 이유.
- **도구 뒤 (이 컨테이너 · Python 3.11.18 · NumPy 2.4.6)**: **52 / 52 통과** — 가벼운 51 (`S3R3_SKIP_HEAVY=1` · 약 75–85 s) + 무거운 `test_39` (18 · 24 · 36 · 48c × 200 걸음 감싸개 비트 같음 · 594.8 s).  지금 시험 파일을 도구 파일 (드라이버 · 생성기 · 실행기 · README) 없는 사본에 다시 돌려도 52 / 52 가 같은 이유로 실패한다 (오류 51 · 실패 1).
- **도구 뒤에 고친 시험 7 곳** (도구가 맞고 시험의 기대 · 합성 입력이 틀린 경우 · 시험 커밋 뒤에 고침 · 도구를 시험에 맞춰 바꾸지 않음):
  1. `test_14` 마지막 줄 — 일관된 맞바꿈 뒤 `judge_la` 출력 전체를 비교했는데, 그 안의 `measured_rows` 는 걸음별 기록이라 맞바꾼 w 를 그대로 싣는다 → L-A 판정 부분 (a · b.pass · n_viol_b) 만 비교.
  2. `test_07` 결합 순서 예 — `1e-16 + (1e-32 + 1e-32)` 와 `(1e-16 + 1e-32) + 1e-32` 는 같은 비트였다 (둘 다 2 ULP 올림) → 각 항이 반 ULP 아래이고 둘의 합이 반 ULP 위인 `2⁻⁷⁰ · (1, 1e-16, 1e-16)` 로 바꿈 (`0x1.0000000000001p-70` ↔ `0x1.0000000000000p-70`).
  3. `test_11` 예외 종류 — 격자 속도 NaN 은 잠긴 코어의 x 검사 (3B L1400 `ArithmeticError`) 보다 먼저 동결 재료 갱신 (`plastic_project` 의 `ValueError`) 에서 멈춘다 → 종류 대신 '잠긴 엔진 · 걸음 도중 · TECH-팔 · 두 번 = 결정론적 FAIL' 을 본다.
  4. `test_23` — 두 번째 실행을 attempt 1 영수증 + attempt 2 실행 기록으로 만들어 도구가 `RUN_RECORD_RECEIPT_CONTRADICTION` (TECH-도구) 을 옳게 냈다 → 같은 시도 번호로 만듦.
  5. `test_29` — 잠금 검사 대역 함수가 시험 파일 (리포 파일) 안에서 예외를 내서 '처음 만나는 리포 모듈' 이 시험 파일로 옳게 찍혔다 → 실제 라이브러리처럼 리포 밖 (`unittest.mock` 의 `side_effect`) 에서 내게 함.
  6. `test_33` 분모 0 예 — `P_bar_W = 0` 인데 `I_pinch` 와 PINCH 날 충격량 집계가 양수로 남아 동결 r2 영수증 관계 (`I_pinch_exceeds_blade_impulse_upper_bound`) 가 옳게 TECH-도구를 냈다 → 압착 0 영수증을 자기 일관되게 (`I_pinch = 0` · PINCH 양수 횟수 0 · 최댓값 0).
  7. `test_38` — 감싸지 않은 호출은 명목 dt (`0.5 · dt_cfl(12)`) 를, 연기 실행은 첫 단계 dt 를 넘겨 메아리 칸 (`dt_nominal` · `dt_eff`) 만 달랐다 → `run_smoke` 에 `dt_nominal` 인자를 더하고 (기본 = 첫 단계 dt · 등록 팔 경로 무관) 두 쪽에 같은 입력을 줌.
- **변이 시험** (`mutation/run_mutations.py` · 필요한 파일만 담은 임시 사본에서 새 검사 하나씩을 빼거나 무르게 하고 그 검사를 맡은 시험만 돌림 · 리포 파일은 안 건드림 · 드라이버 · 실행기 변이 뒤에는 사본의 생성기를 다시 돌려 핀을 맞춘다 — 실행기 시험이 낡은 핀이 아니라 그 변이 때문에 실패하게):
  - 1 회차 = 48 개 중 **잡힘 42 · 살아남음 6** (`mutation/mutation_results_round1_20261216.jsonl`).  살아남은 여섯 = 시험 구멍 (도구 결함 아님): M03 7 · U_REF 하한 (리포 r2 칸의 max_w_b 가 7 · U_REF 보다 커서 하한이 드러나지 않음) · M04 음수 부분 합 (같은 입력을 비트 대조가 먼저 잡음) · M31 R1 의 C-0 두 팔 가운데 큰 쪽 (예측값을 보지 않았음) · M39 등록 이름 (다른 층이 같이 잡음) · M40 KE 짝 플래그 부류 (등록 꼴 영수증으로 분류하지 않았음) · R02 r2 봉인 인자 (다른 가드가 먼저 막음).
  - 시험 보강 5 곳 (도구는 그대로): `test_07` (부분 합을 맞춘 음수 · max_w_b = 0 에서 하한 0.5 · 2 배) · `test_40` (R1 = D5) · `test_36` (등록 이름만 다른 영수증) · `test_24` (`False` + 유한 피연산자 = TECH-도구 · 비유한 피연산자 = TECH-팔) · `test_43` (다른 조건이 다 갖춰진 상태에서 세 확인 인자 하나씩 빼기 = 거부 · 제출 0).
  - 2 회차 = **48 / 48 잡힘** (`mutation/mutation_results_round2_20261216.jsonl`).
  - 3 회차 (아래 실행기 고침 뒤 · 변이 R09 를 더함) = **49 / 49 잡힘** (`mutation/mutation_results_round3_20261216.jsonl` · 최종).  다시 돌리기: `python3 docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py --dest <리포 밖 빈 임시 폴더>` (약 2–3 분 · 복사 목록에 제한 자료 폴더는 없다).
- **도구 커밋 (`ce10d3286`) 뒤 실행기 고침 1** (요청서 커밋): `status` 의 회계 읽기를 `sacct -P` (파싱용 출력) 로 — 기본 출력은 State 칸을 10 글자에서 잘라 `OUT_OF_MEMORY` 가 `OUT_OF_ME+` 가 되고, 그러면 평가기의 TECH-자원 회계 목록에 걸리지 않는다 [추론 · sacct 기본 칸 넓이 · 서버에서 확인 안 함].  `test_44` 의 가짜 `sacct` 를 실제처럼 (`-P` 가 없으면 10 글자에서 자름) 바꾸고 긴 상태 시험을 더했다 · 변이 R09 가 이 고침을 지킨다.  도구 (`scripts/coating_mpm_stage3b0_r3.py`) 는 바뀌지 않았다 (sha256 같음).
- **기존 코팅 회귀**: 바뀐 기존 파일 0 (새 파일만).  C-0 · r2 시험 43 개 = 38 통과 + 5 실패 — 다섯은 동결 r2 실행기 (`set -u` 아래 `$USER`) 가 `USER` 없는 이 컨테이너 셸에서 멈춘 것이고 (`USER: unbound variable`), 같은 다섯을 `USER=root` 로 다시 돌리면 5 / 5 통과.  r3 실행기는 `USER` 가 없으면 `id -un` 으로 읽는다.  코팅 시험 전체 (3A · 3B · pilot 둘 · 2B · 2C · r2 · C-0 · 104 개) 를 `USER=root` 로 = **102 통과 · 2 실패** — 둘 다 동결 3B 시험 (`test_IM01_…` · `test_T_3B3_…`) 의 해석 각 오차 문턱 1e-9 ° 를 이 컨테이너 (NumPy 2.4.6) 의 8.54e-07 ° 가 넘은 것이다 · 도구 파일을 뺀 사본에서도 같은 둘이 실패한다 · 3B 모듈 · 시험은 0 바이트 무변경 → r3 와 무관 (환경 차 [추정] · 원래 판 NumPy 1.26.4 에서는 확인 안 함 [미확인]).

## 8. 등록 §11 요구 ↔ 시험

| §11 요구 | 시험 |
|---|---|
| 팔 이름 · 걸음 9/9 · dt 비트 · 단계 경계 · 표지 · 노트 | `test_01` · `test_02` · `test_03` |
| 기하 s404 재현 (엄격 상대식 · 0 정확 · s303 무변경) | `test_04` |
| L-A 변이 — 측정 순증분 기준 (K = 2⁻¹⁸ 두 주입 같은 측정 · K = 0 갈림) · 직접 비교 (1 ULP 비 가장자리) · (a) 부분 합 · 결합 순서 · 비유한 = TECH-팔 · 주입이 커널 합과 관측 기록에 같게 보임 · 닿는 걸음 소산 아래 주입 = PASS (§8-9 사각 문서화) · SE–SE 주입 = (a) 만 FAIL · 한 걸음 NaN = TECH-팔 · 두 번 = FAIL | `test_05` – `test_11` |
| 교차 검사 10 + 호출 수 · 맞바꿈 (합계로 못 봄 · 줄 대조로 봄 · 일관 맞바꿈은 못 봄 = 한계) | `test_12` – `test_14` |
| TECH ↔ FAIL 대응표 · 부울 거짓 ↔ 형 오류 · nan / +inf / −inf / 정상 null / 키 없음 · 출처 없는 null · 같은 비트 두 번 · 한 걸음 `w_blade` NaN | `test_15` – `test_18` |
| 전원 이탈 (105,318 · 105,319 · 91,964) · 호출 수 부풀림 · 조기 중단 (PINCH 이탈 두 경로 · `TIME_LIMIT` · 일곱 뒤 `TIME_LIMIT` · 영수증 없는 강제 종료 · 실행 기록도 없음 · `DOMAIN_EXIT_RELEASE` · 훼손 + 이탈) | `test_19` · `test_20` |
| 예외 귀속 표 · 시도 한도 · 환경 교체 (같은 핀 횟수) · 다른 환경 같은 꼴 두 번 = 그 밖의 TECH | `test_21` · `test_22` |
| (v0.4) 걸음 루프 뒤 예외 네 갈래 (L593 · L594 · L611 · L612 · L215 · L347) · 유한 입력 = TECH-도구 · KE 짝 플래그 피연산자 · `math.fsum` 넘침 · 유한 이탈 + 같은 걸음 NaN · 추가 호출 `MemoryError` ↔ `ArithmeticError` · 실제 투영 오류 · 잠금 검사 원 예외 | `test_23` – `test_29` |
| (v0.4) PINCH 중 NaN 의 `P_bar_W` (−1.0 · 0.10000000000000005) · 파생 결측 범위 · NaN 충격량 집계 | `test_30` |
| (v0.4) 정제 전 기록 재귀 깊이 0 | `test_31` |
| GC-1 · `ord_ok` 참 ∧ R `null` · (1.01, 1, 1) · (1.03, 1, 1) · 사유만 출력 · 비유한 먼저 · x = 0.50 · 0.49 · 0.48 · 요청서 식 · §8-5 반례 | `test_32` |
| §5-0 s202 칸 재현 · 가상 판정표 (국소 · 전체 · S9 넷 · 분모 0 = 계산 불능) | `test_33` |
| 우선순위 · TECH 출력에 수치 없음 · 보고 칸이 판정에 새지 않음 · 요약 원자적 덮어쓰기 · 입력 거부 | `test_34` – `test_36` |
| 재생 대조 꼴 · 열쇠 기록 (모자라면 기록만) | `test_37` |
| 감싸개 있음 ↔ 없음 비트 같음 (12c + 18 · 24 · 36 · 48c × 200 걸음 · 네 단계 × 50) | `test_38` · `test_39` (무거움) |
| 사전 측정식 (C-0 칸 · probe 비 · 35.75 h × 1.5 · 메모리 · s202 · '358' 식 안 씀 · 경계 ms 탈락 · 기계 열쇠) | `test_40` · `test_45` |
| 블록 · 핀 · 코드 묶음 재현 · 실행기 (표지 · 범용 변수 · 시작 가드 · `SELF-241` · probe 한 번 · 묶음 · 다시 돌리기) | `test_41` – `test_47` |
| 위생 · 자기검사 플래그 없음 · 런타임 신원 없음 · 동결 자산 · `--run` 경로 · README | `test_48` – `test_52` |
| 기존 코팅 회귀 비회귀 | 기존 코팅 시험 파일을 따로 돌림 (§7) |

## 9. 대조표 도구 단계 항목 ↔ 자리

| 원장 ID | 자리 (코드 · 시험) |
|---|---|
| `R3VA-P201` | PINCH 하중 비유한이면 `P_bar_W*` (−1.0 이든 유한 양수든) · `I_pinch` · 빠진 집계를 파생 결측으로 (`classify_attempt` 의 파생 결측 집합 → `crosscheck(…, derived)` 가 그 칸만 비교하지 않음) · `test_30` |
| `R3WC-P201` | 파생 결측은 하중 입력의 비유한에서 직접 파생된 칸만 · 걸음 수와 유한한 독립 칸은 계속 대조 (1 ULP 편집 = TECH-도구) · NaN 충격량은 양수 횟수 · 최댓값을 갱신하지 않음 (`R3Observer.on_step`) · `test_30` |
| `R3VA-P301` | `SanitizeRecorder` (깊이 0 에서만 기록) · `test_31` |
| `R3VA-P302` | `gc1_overlay` 단위 시험은 동결 함수 출력 사전을 합성해 넣음 · `test_32` |
| `R3WA-P301` | `LockCheckRecorder` (원 예외 종류 · 첫 리포 모듈 · 줄 보존 · 되돌림) · `test_29` |
| `R3WA-P302` | 동결 r2 L626 `math.fsum` 넘침 = 유한 입력 → TECH-도구 (`test_25`) · `ord_ok` 거짓 GC-1 (1.01, 1, 1) · (1.03, 1, 1) (`test_32`) |

## 10. 한계 · 남은 것

1. 일관된 (K_after, w) 묶음 맞바꿈 (걸음 번호 유지) 은 줄 대조로도 안 잡힌다 (`test_14` 가 한계로 보인다 · R3VC-P203).
2. 닿는 걸음에서 소산보다 작은 주입은 L-A 가 못 본다 (§8-9 사각 · `test_09`).
3. KE 짝 플래그는 부울 하나라 유한성을 보증하지 못한다 — 정제 전 기록으로 가른다 (R3WC-P301).
4. 재생 대조 (R7 ↔ r2 · R8 ↔ C-0) 는 기록만이고 판정 입력이 아니다.  열쇠 (Python · NumPy · BLAS · 코어 · CPU 모델) 가 모자라면 기록만.
5. 서버 쪽 s404 기하 재현 · 사전 측정은 발사 전 점검 몫이다 (이 컨테이너 값 = 연기 시험).
6. 감싸개 비트 같음은 한 기계 · 200 걸음까지다 (등록 걸음 전체는 아님).

## 11. 파일

- 지문 (이 판 = v1 · ⚠ v2 지문 = §12-9): 도구 sha256 `561f5b621bec01edde64e018dee9e8c403d175804fabc40bbb19ba889cf560ab` · 생성기 `298fa65ab30b25e0…` · 실행기 sha256 `7153523f35591fa3…` · md5 `512f04d59e1923e3da0bd9e083f71df2` (블록의 md5 게이트) · 블록 sha256 `e1194d917aacef60…` · 코드 핀 18 (`python3 scripts/make_coating_stage3b0_r3_block.py --check` = `CHECK_OK`).
- 도구 `scripts/coating_mpm_stage3b0_r3.py` (`--plan` · `--check` · `--geom-check` · `--dry-bench` · `--read-probe` · `--run` · `--evaluate-only` · `--verify-out` · `--rerun-check` · `--env-change-check` · `--make-bundle` · `--hygiene-scan` · 자기검사 플래그 없음)
- 생성기 `scripts/make_coating_stage3b0_r3_block.py` (`--check` · `--make-code-tgz`)
- 실행기 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` · 블록 `docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt`
- 시험 `scripts/test_coating_mpm_stage3b0_r3.py` — `python3 -m unittest scripts.test_coating_mpm_stage3b0_r3` (무거운 `test_39` 를 빼려면 `S3R3_SKIP_HEAVY=1`)
- 변이 시험 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` · 결과 `mutation/mutation_results_round1_20261216.jsonl` · `mutation/mutation_results_round2_20261216.jsonl` · `mutation/mutation_results_round3_20261216.jsonl` (§7 · 최종 = 3 회차)

## 12. 도구 v2 (12-16 · 두 창 재확인 `COAT3B0R3-TOOL-RECHECK-1216` 처분 · 개발 자료 · 판정 아님)

> **근거**: 두 창 대조표 `docs/reviews/rebuttal_compare_coat3b0r3_tool_20261216.md` (묶음 ID `R3T-…`) · 고침 계획 `docs/reviews/coating_stage3b0_r3_tool_v2_plan_20261216.md` (§8 Q1–Q6 = 1저자 12-16 *"권고대로"*) · 시험 먼저 기록 `docs/reviews/coating_stage3b0_r3_run_20261216/v2/tests_first_red_20261216.md` · 두 창 증거 다시 돌리기 `docs/reviews/coating_stage3b0_r3_run_20261216/v2/evidence_rerun_20261216/README.md`.
> **커밋**: 시험 먼저 1 `91f2995ae` (test_53–68 · test_51 둘로 · s404 지킴 · 고친 옛 시험 넷) → 시험 먼저 2 `e23334627` (test_69 · test_70 = v2 가 더하는 검사 표면) → 도구 v2 `dfdd2cb79` (드라이버 · 실행기 · 생성기 · 블록) → 변이 4 · 5 회차 + 시험 보강 둘 `5a22a3a10` → 이 절.
> **지위**: 등록 런 0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · 이 컨테이너 MPM = 연기 시험 (s202 · s101) 만 · **s404 적분 0** (§12-4).  위 §0–§11 은 v1 기록 — v2 에서 바뀐 줄에는 '⚠ v2' 표지.
> **바뀌지 않은 것**: 등록 문면 (sha256 `e75a0ef7…` · `test_50`) · 문턱 · 정의 · 팔 9 · 시드 (관문 s404 · probe s202) · dt 비트 · 걸음 · 판정 우선순위 · 이름 — `--plan` 출력이 v1 출력 (Codex `plan.log`) 과 **바이트 같음** · 등록 쪽 상수 58 개 (문턱 · 팔 · 걸음 · 사전 측정 · 재생 기준 · 표지 · 사유 코드 …) 가 v1 과 같은 식 (AST 대조) · 동결 자산 (잠긴 3A · 3B · pilot · r2 · C-0 드라이버 · C-0 · r2 실행 묶음 폴더 · 기하 기록 둘 · r2 · C-0 회수 원자료 · 등록) 의 v1 대비 차이 0 줄.

### 12-1 고친 것 ↔ 자리 ↔ 닫은 시험 (원장 항목마다)

| 원장 | 고친 것 | 자리 | 닫은 시험 |
|---|---|---|---|
| `R3T-P101` (+ 재개방 `R3WC-P201` · `R3VA-P201`) | 파생 면제를 원인의 창 · 단계 · 하위 경로로 좁힘 — DWELL 충격량 비유한은 후반 평균 창 (단계 걸음 > n_DWELL // 2) 안일 때만 P_dwell 파생 · r2 검증 코드 ↔ **하위 경로** 표 (`adhesion.enabled` · `blade_projection_diag.<단계>` · 원판 번호 …) · 표 밖 코드는 면제 없음 · 걸음 비유한은 자기 줄 · ±inf 인 자기 단계 합계 · 전체 합만 면제 (NaN 은 양수 합에 못 들어감) · 파생 하중 칸은 '있고 수' 또는 '기록이 받치는 null' 일 때만 | `classify_attempt` · `dwell_window_first_step` · `R2_CODE_TABLE` · `_map_r2_code` · `step_record_scope` · `row_problems` · `_load_value_ok` | test_53 (+ test_30 대조 그대로) |
| `R3T-P102` | 카운터 범위 검사 (정수 · 부울 아님 · 0 ≤ 값 · `n_viol_b` ≤ 실제 투영 호출 · 오류 수 ≤ 보조 + 실제 호출 + 2) · L-A (b) 상태 함수 하나를 분류기와 `judge_la` 가 같이 씀 · 줄 잘림은 상한에서만 · 보존 + 잘림 = 단계 양수 횟수 · 양수 단계는 최대 위치 필수 | `la_b_status` · `_counter` · `row_problems` | test_54 · test_70 |
| `R3T-P103` · `R3T-P205` | KE 프레임 읽기 · 보조 KE 호출 실패를 계수 (MemoryError = TECH-자원 · 그 밖 = 관측 내부 오류 = TECH-도구) · 보조 호출 실패를 걸음 · 단계 · 앞뒤 · 종류로 기록 (`extra_call_failures`) → 그 경우 관측 전체 합만 파생 · 기록 꼴 · 수 대조 · 0 걸음 확인된 조기 중단의 읽지 못한 e_scale = 파생 | `R3Observer._extra` · `_read_ke_from_core_frame` · `extra_failures_check` | test_55 · test_70 |
| `R3T-P104` | 후처리 예외 = **실패한 자리**의 입력이 비유한일 때만 파생 (r2 L347 원판 d · L215 / L187 / L204 의 `xy` · `jn` · L593 · 594 · 611 · 612 기존 규칙 그대로 · 표 밖 = 파생 아님) · 영수증의 저장된 파생 표지는 영수증의 기록으로 다시 셈한 값과 같아야 함 | `postloop_derived` · `attribute_exception` · `classify_attempt` | test_56 · test_58 (+ test_23 · test_25 그대로) |
| `R3T-P105` | 실행 기록 검사 (영수증 유무 무관): 칸 집합 · 스키마 · 표지 · 팔 · 시도 = 폴더 · 64 자리 핀 · 원인 ↔ 예외 · 열쇠 꼴 · 잡 번호 · 사유 · 영수증 ↔ 실행 기록 (팔 · 시도 · 핀 · 열쇠 · 예외 · 원인) · 영수증 핀 = 자기 파일 지문의 핀 · 영수증 열쇠 = 자기 환경 기록의 열쇠 | `run_record_problems` · `run_record_receipt_problems` · `_check_identity` · `pin_of_files` | test_57 · test_70 |
| `R3T-P106` | 반복 FAIL = 식별 칸이 모두 있고 (기록: 사유 · 자리 · 경로 · 종류 · 단계 · 걸음 / 예외: 종류 · 모듈 · 줄 · 시점 · 걸음 안이면 단계 · 걸음) 두 시도 열쇠가 **완전하고 같을** 때만 · 아니면 TECH-도구 (`REPEAT_EVIDENCE_INCOMPLETE`) · 영수증 없는 시도 = 실행 기록 예외가 식별 · 비유한 기록 꼴 검사 | `identity_complete` · `run_record_identity` · `nonfinite_record_ok` · `_resolve_pin_block` | test_58 · test_70 |
| `R3T-P107` | 묶음 단위 시도 · 핀 · 환경: 시도 번호 1…N 빈틈 없음 · 핀 알려짐 · 핀 블록 연속 (되돌아가기 없음) · 새 핀 = 영수증이 증명하는 옛 핀 블록이 TECH-도구로 닫힌 뒤에만 · 옛 FAIL 은 서 있음 · 판정 시도들의 소프트웨어 열쇠 (Python · NumPy · BLAS 이름 · 판) 하나 (한 팔만 다르면 그 팔 TECH-도구 · 단 FAIL 은 서 있음) · **아홉 팔 환경 교체 (Q5 최소)** = 아홉 팔 모두 시도 1 · 2 · 한 핀 · 시도 2 마다 같은 사유 · 새 완전 소프트웨어 열쇠 → 시도 2 로 판정 (첫 판 sha256 보존 · 첫 판 FAIL 은 서 있음) · `rerun_allowed` · `--run` · 실행기가 같은 규칙 (다음 시도 = 폴더 최댓값 + 1) | `resolve_arm` · `resolve_suite` · `env_change_plan` · `rerun_allowed` · `env_change_allowed_now` · `run_attempt_problems` · 실행기 `rerun` · `rerun-env` | test_59 · test_69 · test_70 |
| `R3T-P108` | `read_probe` = 이 등록 · s202 · 호출 값 (워커 · 걸음 · 메모리) 결속 · `--for-launch` = 200 걸음 · 워커 9 · 이 발사의 잡 메모리로 식을 다시 셈 · `rerun` = 코드 핀 + 큐 검사 (1 코어) + 드라이버 `--check` + 평가기 | `read_probe` · 실행기 `do_start` · `do_probe` · `do_rerun` | test_60 · test_70 |
| `R3T-P109` | 회계 = `sacct` 종료 코드 0 ∧ 줄 정확히 하나 ∧ 알려진 상태일 때만 기록 (아니면 `ACCOUNTING_QUERY_FAILED_RC_<rc>` · `ACCOUNTING_AMBIGUOUS_LINES_<n>` · `ACCOUNTING_UNKNOWN_STATE`) · 같은 잡의 다른 상태 줄 = `CONFLICT` (자원 상태 아님) | 실행기 `job_state` · `load_accounting` | test_61 · test_70 |
| `R3T-P110` · `R3T-P204` | `verify_summary` = 다시 낸 칸과 같고 **다른 칸 없음** · 정식 묶음 = 마지막 시도 영수증 + 실행 기록 · 앞 시도 실행 기록 · 스테이징 사본을 다시 평가해 같을 때만 묶음 · `--verify-out` = 마지막 핀 블록의 시도 + 미등록 폴더 = 오류 | `verify_summary` · `make_bundle` · `main --verify-out` | test_62 · test_67 · test_70 |
| `R3T-P111` | 시험만 (§12-4) | 시험 모듈 | test_63 · test_51 · test_51b |
| `R3T-P112` | `_FAIL_L_IF_FINITE` = 모든 칸이 **있고** 유한일 때만 FAIL L · 키 없음 = TECH-도구 | `classify_attempt` | test_64 |
| `R3T-P113` | 확인된 원인 (조기 이탈 · 결정론적 FAIL) 으로 비운 팔의 칸 = `NOT_COMPUTABLE` + 원인 · 관문 = 참 / 거짓 / 계산 불능 (`None`) · 사유 = 거짓인 관문만 · `details.L.gate_L` 거짓 · S7 계산 불능 | `NotComputable` · `evaluate_r3` · `c_rules_eval` · `hypothetical_table` | test_65 |
| `R3T-P201` | 코드 묶음에 재생 기준 둘 (핀 18 → 20) — 배포본과 리포가 같은 재생 기록 | 생성기 `_code_pins` | test_67 |
| `R3T-P202` | 시험 · 변이 (§12-6) | — | test_68 · 변이 4 · 5 회차 |
| `R3T-P203` | '잠긴 코어' = 동결 런타임 15 (§12-3) · 도구에 목록을 글로 적고 `--check` 가 C-0 핀의 파이썬 파일과 대조 | `LOCKED_CORE_FILES` · `cmd_check` | test_66 · test_70 |
| `R3T-P301` | 시험의 `extractall(filter="data")` | 시험 | test_42 |
| `R3T-P302` | 실행기 → 드라이버 호출 모두 `-I` · `--parsable` 답의 `;` 앞 숫자만 잡 번호 (숫자 아니면 거부) · 생성기 lint 가 `-I` 없는 호출 거부 | 실행기 · 생성기 `lint` | test_60 · test_70 |

- 지난 항목: agy 닫힘 셋 (`R3VA-P301` 정제 기록 깊이 0 · `R3WA-P301` 잠금 검사 원인 보존 · `R3WA-P302` 동결 L626 `fsum` 넘침 = TECH-도구) 은 v2 에서 코드 자리가 바뀌지 않았고 그 시험 (test_31 · test_29 · test_25) 이 그대로 통과 — 닫기는 Codex 재확인 몫 (계획 §8 Q6).

### 12-2 판정 경로가 바뀌는 곳 (v1 → v2 · 계획 §6 표의 실현)

| 경우 | v1 | v2 |
|---|---|---|
| DWELL 평균 창 밖 NaN + P_dwell 편집 · 한 단계 NaN + 다른 단계 합 편집 · PINCH NaN + 하중 칸 없음 / 문자열 / 부울 · 다른 하위 경로 훼손 | TECH_ARM (반복 = FAIL) | TECH_TOOL |
| `n_viol_b` < 0 · > 호출 수 · 오류 계수 < 0 · 잘림 수 불가능 · 최대 위치 null | OK · FAIL · TECH_RESOURCE | TECH_TOOL |
| 필수 키 없음 (`min_j_bn` · `min_am_jn_node*`) | FAIL (HOLD) | TECH_TOOL |
| KE 프레임 읽기 MemoryError / 그 밖 | OK | TECH_RESOURCE / TECH_TOOL |
| 보조 KE MemoryError (양수 걸음) · 0 걸음 조기 중단 | TECH_TOOL | TECH_RESOURCE (한 번 다시) |
| 후처리 예외: 유한 원인 + 다른 원판 비유한 | TECH_ARM | TECH_TOOL |
| 실행 기록 신원 · 표지 · 열쇠 · 원인 · 핀 모순 | OK · TECH_RESOURCE | TECH_TOOL |
| 증거가 빠진 반복 | FAIL (HOLD) | TECH_TOOL |
| 영수증 없는 완전한 같은 코어 예외 두 번 | TECH_ARM (TECH_HOLD) | FAIL (HOLD) |
| 한 팔만 소프트웨어 환경 교체 · 시도 2 단독 · 시도 3 · 기록 없는 시도 1 + 시도 2 | PASS | TECH_TOOL |
| 옛 핀 FAIL 뒤 새 핀 OK | PASS | FAIL |
| 승인된 아홉 팔 환경 교체 | TECH (8 팔 `RERUN_WITHOUT_TECH`) | 시도 2 로 판정 (첫 판 sha256 보존) |
| 조기 이탈 · 결정론적 L FAIL 팔이 있는 묶음 | 사유에 `GATE_FAIL_NEG` · `GATE_FAIL_C` 추가 · C 칸 `MISSING` / `TECH_TOOL` | 사유 = `GATE_FAIL_L` 만 · NEG · C = 계산 불능 · 칸 = `NOT_COMPUTABLE` + 원인 |
| 시작 조건 ≠ probe 기록 (메모리 · 워커 · 걸음 · 시드 · 등록명) | 제출 | 거부 · 제출 0 |
| 회계 조회 실패 + 부분 출력 · 모호한 답 · 모순 줄 | TECH_RESOURCE · 재시도 제출 | 기록 안 함 · TECH_TOOL · 거부 |
| 미등록 폴더 · TECH 요약 + 비교 칸 | 묶음 verified · 복원 뒤 PASS · 칸 보존 | 묶음 거부 · 검증 거짓 |
| OOM 무영수증 시도 1 + 시도 2 OK 묶음 | 정식 묶음 거부 | 정식 묶음 (복원 뒤 PASS) |
| 배포본 ↔ 리포 재생 기록 | 리포 검증 rc 2 | 같은 답 |
| (v2 가 더한 것) 핀이 엇갈린 블록 · 영수증이 증명 못 하는 옛 핀 · OK 뒤 새 핀 · 다른 소프트웨어 환경의 단독 FAIL · 첫 판 FAIL 뒤 환경 교체 | (규칙 없음) | TECH_TOOL · TECH_TOOL · TECH_TOOL · FAIL 유지 · FAIL 유지 |

### 12-3 '잠긴 코어' = 동결 런타임 15 (1저자 Q4)

등록이 적은 넷 (`scripts/coating_mpm_stage3a.py` · `scripts/coating_mpm_stage3b.py` · `scripts/coating_mpm_impact_pilot.py` · `scripts/coating_mpm_stage3b_r2.py`) + 그 넷이 부르는 동결 모듈 열하나 (`scripts/coating_mpm_cluster_pilot.py` · `scripts/coating_mpm_cluster_stage2b.py` · `scripts/coating_mpm_cluster_stage2c.py` · `scripts/suyoung_u6_first_dev.py` · `scripts/dem_suyoung_sf2d_dev.py` · `scripts/suyoung_multicontact_dev.py` · `scripts/suyoung_u6b_dev.py` · `docs/reviews/suyoung_next_registrations_20261125/driver/driver.py` · `docs/reviews/suyoung_floor_contact_20261123/material_floor.py` · `docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py` · `docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py`).  걸음 도중 이 15 개 안에서 난 예외 = TECH-팔 (예: 동결 재료 갱신의 `ValueError` = `scripts/dem_suyoung_sf2d_dev.py` · test_11).  도구 상수 = 이 목록 (글로) · 시험 = 도구와 독립인 같은 목록 (test_66) · `--check` = C-0 핀의 파이썬 파일과 같음 (다르면 `locked_core_list`).

### 12-4 s404 적분 0 (1저자 Q1)

- 등록 '발사 전 s404 MPM 0 걸음' = 등록 본 런 · probe 기준 (등록 문면은 안 고침).  **v2 부터 어떤 시험도 s404 를 적분하지 않는다**: test_51 = 아홉 등록 ID 의 `--run` 배선을 동결 코어 대역 (`_fake_core_factory`) · 워커 1 로 (MPM 0 걸음) · test_51b = 대조 시드 R7 (s202) · R8 (s101) 만 실제 짧은 적분 (5 걸음씩) · test_63 = 모듈 지킴 (`setUpModule` — `run_r3_arm` · `run_smoke` 앞에서 시드 404 ∧ 진짜 코어면 즉시 실패) + 정적 검사 (다른 시험에 `seed=404` 호출 없음).
- v2 작업의 모든 실행 (시험 먼저 적색 둘 · 가벼운 · 무거운 · 변이 4 · 5 회차 · 두 창 증거 다시 돌리기) 도 s404 적분 0 — 적색 실행에서 `--run` 을 부르는 하위 시험은 대역 코어 + 워커 1 · 고치기 전 test_51 은 돌리지 않았다.  지난 이력 (v1 test_51 회당 s404 7 팔 × 5 걸음 · 적어도 12 회) 은 대조표 §2-3 그대로 (0 으로 만들지 않음).

### 12-5 시험 · 회귀 (이 컨테이너 · Python 3.11.18 · NumPy 2.4.6 · 수치 스레드 1)

- 가벼운 **71 개 = 70 통과 + 무거운 test_39 건너뜀** (`S3R3_SKIP_HEAVY=1` · 약 76–105 s) · 무거운 test_39 (18 · 24 · 36 · 48c × 200 걸음 감싸개 비트 같음 · s202) **통과 312.8 s** · 동결 r2 회귀 `USER=root python3 -m unittest scripts.test_coating_mpm_stage3b_r2` **11 / 11 (210 s)**.
- 시험 먼저 적색 (v1 도구): 1 차 = 67 돌림 · 실패 함수 13 (하위 76) · 2 차 = 2 돌림 · 하위 27 (실패 26 + 오류 1) — 모두 옳은 이유 (기록 파일).
- 바꾼 옛 시험 (1 차 시험 먼저 커밋 · v1 에서도 통과): test_11 (측정된 예외 종류 · 첫 모듈 고정 + 독립 목록 대조) · test_22 (합성 시도에 완전한 식별 · 열쇠 — 반복 FAIL 증거 요건 · 기대값 그대로) · test_42 (`filter="data"`) · test_51 → test_51 + test_51b.  2 차 커밋 안: test_70 실행기 하위 둘을 하위마다 새 폴더로.  변이 4 회차 뒤 보강 (`5a22a3a10` · 도구 무변경): test_60 (실행기 핀만 보는 변조 = 실린 재생 기준) · test_70 (TECH-도구로 닫힌 핀으로 되돌아가기).
- 도구 `--plan` = v1 출력과 바이트 같음 · `--check` = `CHECK_R3_OK` (새 정보 칸 `env_key_complete` · `locked_core_files` 15) · 생성기 `--check` = `CHECK_OK` 핀 20.

### 12-6 변이 (`mutation/run_mutations.py` · 4 · 5 회차)

- 목록 128 = 옛 49 (v2 글로 옮긴 M09 · M19 · M21 · M23 · R01 · R04 · R09) + Codex S9 + agy N01–N07 (v2 글) + R3T 항목별 V01–V42 + v2 검사별 W01–W29.  한 변이 = 한 파일 안 여러 바꿈 가능 · 생성기도 변이 대상 · 나열한 시험은 s404 를 적분하지 않는다 (`--run` 지킴은 대역 코어 시험으로만 본다).
- 4 회차 (`mutation/mutation_results_round4_20261216.jsonl`) = **125 / 128** · 살아남음 N07 · V06 · W19 — 셋 다 두 번째 층이 같은 입력을 잡아 시험이 그 검사 하나를 가르지 못한 것 (도구 결함 아님) → 시험 보강 둘 + V06 = 두 층을 함께 끄는 변이.
- 5 회차 (`mutation/mutation_results_round5_20261216.jsonl` · 최종) = **128 / 128 잡힘** · 적용 안 됨 0 · 약 5 분.

### 12-7 두 창 증거 다시 돌리기 (요약 — 줄마다 표 = `v2/evidence_rerun_20261216/README.md`)

- Codex 프로브 13 + mutant: 결함을 보이던 줄은 모두 기대 부류 · 판정으로 바뀌었고 대조 · 정상 줄은 바이트 같음 (`restore` · `controls` · `smoke` 전부 같음 · `edges` 26/28 · `observer` 17/21 · `phase` 7/9 · `derive_probe` 3/6 · `resolve_probe` 6/21 · `gates` 12/21 · `q5_runner` 3/9 · `q5_bundle` 1/2 · `q5_relay` 3/7 같음).  rc 1 셋 = 고친 동작 때문 — `gates` (거부된 묶음의 없는 압축 파일을 엶) · `trace51` (v2 test_51 은 워커 풀을 안 거침 · 적분 0) · `mutant` (S9 변이가 이제 잡힘).
- agy 스크립트: 그대로면 P1-01 묶음이 기대대로 TECH_HOLD 라 관문 칸이 없어 `KeyError` → 리포 밖 사본에서 출력 안전만 고쳐 (입력 · 논리 0 줄) 끝까지: 61 줄 중 같은 32 · 바뀐 29 (지문 셋 · P1 열아홉 · P2 다섯 · v1 글 변이 둘 = 적용 안 됨).

### 12-8 남긴 것 · 한계 · [미확인]

1. **환경 열쇠 완전성은 시도마다 요구하지 않는다** (계획 §2 E 의 '열쇠 완전' 문장보다 좁게 구현) — 열쇠 꼴 (여섯 칸) 만 시도마다 보고, 완전성은 반복 FAIL · 환경 교체에서만 요구한다.  이유: 불완전한 열쇠는 등록이 이미 적은 기록 상태 (재생 = 기록만) 이고, 시도마다 요구하면 BLAS 코어를 못 읽는 서버에서 아홉 팔이 모두 TECH-도구가 된다.  C-0 서버 영수증의 환경 기록에는 BLAS 코어 · CPU 모델 칸 자체가 없다 (그 도구가 기록하지 않음 [원자료 대조]) → r3 서버에서 열쇠가 완전한지는 **[미확인]** · 발사 전 `--check` 의 `env_key_complete` 로 본다 · 불완전하면 같은 비트 두 번도 FAIL 이 아니라 TECH-도구 (`REPEAT_EVIDENCE_INCOMPLETE`).
2. 새 핀은 그 팔의 옛 핀 블록이 **영수증이 증명하는** TECH-도구로 닫힌 뒤에만 — 다른 팔의 같은 핀 재시도 (TECH-자원 · TECH-팔) 는 도구를 고쳐 새 핀을 배포하기 **전에** 마쳐야 한다 (아니면 그 팔 `NEW_PIN_WITHOUT_TECH_TOOL`).  영수증 없는 옛 핀 시도 (예: 회계로만 확인된 종료) 로는 새 핀을 열 수 없다 (`OLDER_PIN_NOT_VERIFIED` · 보수 쪽).
3. 환경 교체에서 첫 판 FAIL · 다른 소프트웨어 환경의 단독 FAIL 은 서 있다 — 등록 '결과를 덮지 않음' 의 보수 읽기 [추론] · Q5 문면 '새 판으로 판정' 보다 좁다 (판정을 PASS 쪽으로 옮기지 않는 방향만).  환경 교체 꼴은 아홉 팔 모두 시도 1 · 2 일 때만 (재시도 뒤 교체는 TECH-도구 · 보수).  승인 자체는 실행기 확인 인자 꼴 (`--confirm-env-change`) 이고 코드는 승인을 못 본다.
4. 한 팔 소프트웨어 열쇠 다름은 묶음 단위 규칙 (`resolve_suite`) — `resolve_arm` 혼자는 보지 않는다 (Codex `resolve_probe` 19 줄의 첫 칸 = OK · 판정 = TECH_HOLD).  같은 소프트웨어 + 다른 CPU (노드 차이) 는 허용.
5. 후처리 예외 귀속 표 = 동결 r2 의 고정 문장 꼴뿐 (표 밖 = TECH-도구) · `'invalid lc_theta_total or w_ad'` 는 두 칸 중 하나가 비유한이면 파생으로 읽는다 (짝 칸의 유한 무효는 못 가름 · 등록 w_ad = 0).
6. 두 층이 겹치는 곳 (변이 4 회차가 드러냄): 실행기 `rerun` 의 드라이버 `--check` 는 코드 핀 검사와 대부분 겹친다 (핀만 보는 변조 = 실린 재생 기준) · 조기 이탈 팔의 분류기 `gates.L` 거짓은 묶음 판정의 실패 사유와 겹친다 (그 줄만의 변이 없음) · 음수 오류 계수는 카운터 검사와 보조 호출 기록 검사가 둘 다 잡는다.
7. NaN 걸음이 자기 단계 합계를 면제하지 않는 것 (±inf 만 면제) 은 계획 문장 ('비유한 걸음이 난 단계') 보다 엄격하다 — NaN 은 `w > 0` 이 거짓이라 양수 합 · 횟수에 들어가지 않는다 (관측기 · 커널 같은 식).
8. v1 한계 (§10 1–6) 그대로 · 실행기 `rerun-env` 는 가짜 Slurm 으로만 시험.
9. **남은 것 (본 세션 몫)**: 내부 사전 공격 (독립 조수 · diff 만) → Codex 한 창 재확인 (계획 §7) → GO 뒤 r2 HOLD 봉인 확인 · 발사 전 점검 (서버 s404 기하 재현 · 사전 측정 · `env_key_complete`) → 1저자 발사 승인.

### 12-9 지문 (v2)

- 도구 `scripts/coating_mpm_stage3b0_r3.py` sha256 `839367a18b3ea136cb7c440ad3766c38511a29b0074d883672712b05546c8268` (영수증 스키마 `coating_stage3b0_r3_arm_receipt_v2` · 요약 `coating_stage3b0_r3_summary_v2` · 실행 기록 · probe 스키마 그대로) · 생성기 `0899f7bcb2d55c10ec965d4200e44d9a90f2998ba8950499bfc16031ebb955fe` · 실행기 sha256 `9839c217c96053a15ec2f3b2261b6d56c14afb3cf376c18fd99b666aca389b1f` · md5 `72a75c3baffb37a88a51cf2bb9ef7912` (블록의 md5 게이트) · 블록 sha256 `f0b7eb98d9ef37cbd12caee031f5e8266c5f945eb00e508ddff52b81c4bfdab4` · 코드 핀 20.
- 시험 `scripts/test_coating_mpm_stage3b0_r3.py` sha256 `963f10ff8890195aaa90f2671c14a42e83ef7c96e5659b63df0a40166b6b25e4` (71 개) · 변이 하네스 `ab94e8e7aab8b65f3cb21f6c18c3deb68e83a4cf8a44c3ea5a8d924850a3b821`.
- 실행기 명령: `check` · `probe` · `start` · `status` · `rerun` · **`rerun-env --reason <한 단어> --confirm-first-author-go --confirm-dft-notified --confirm-env-change`** (새로 · 폴더당 한 번 · 평가기 `--env-change-check` 가 허락할 때만) · `bundle` · `bundle-partial`.  도구 CLI 새 인자: `--read-probe … --workers --slurm-mem-gb --dry-bench-steps --for-launch`.
