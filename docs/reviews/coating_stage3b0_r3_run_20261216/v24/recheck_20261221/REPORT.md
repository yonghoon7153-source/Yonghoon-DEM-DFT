새 결함 P1 2 · P2 0 · P3 0 · 22 항목 닫힘 19 · 부분 3 · 안 닫힘 0

# 코팅 3B-0 r3 도구 v2.4 — 독립 짧은 재확인 (2026-12-21 · DEVELOPMENT_DATA_ONLY · 판정 아님)

- 검토자 = 고친 사람이 아니다.  판정은 고친 쪽 기록을 열기 전에 적었다 — `out/judgments_before_notes.txt` (첫 줄 `2026-12-21T04:33:30Z` · 커밋 = 세션 가지 `43d204142` — 임시 가지 원본을 cherry-pick -x 로 옮긴 판).  노트를 읽은 뒤 생각은 §9 에만 적는다.
- 대상 = HEAD `756d334c4` (도구 sha256 `18dbea2e…` 확인).  기준 = v2.3 `7aa3fb519`.
- 같은 탐침을 두 사본 (v23 · v24 · 리포 밖) 에 돌렸다.  사본 = 두 커밋의 git blob 과 같다 (v23 1,380 / 1,380 · v24 1,384 / 1,384 · v24 사본은 고친 쪽 기록 폴더 `v24/` 를 일부러 뺐다).  재현 = `README.md`.
- 지위: 등록 런 0 · 서버 0 · GPU 0 · 망 0 · OS 신호 0 (신호 = 같은 프로세스 안 `TerminationSignal` · 추적 훅).  MPM 적분 = 12 칸 · 씨앗 202 · PINCH 5 걸음 연기 시험만 (등록 팔 아님).
- 근거 줄 = 등록 초안 v0.4 §6-4 (sha256 `e75a0ef7…`): L341 TECH-팔 · L342 TECH-도구 · L343 TECH-자원 (`MemoryError` 어디서 났든) · L348 원인에서 생긴 결측 · L350 독립 기록 훼손 = TECH-도구가 가장 앞섬 · L351 예외 귀속 · L356 같은 비트 = 정제 전 기록끼리 · L357 시도 한도 · L361 TECH 동안 비교 수치 없음 · L363 아홉 팔 환경 교체 = 같은 환경으로 못 돌릴 때만 · L368 열쇠 칸.

## 1. 22 항목 판정

| 항목 | 판정 | 반례 → 기대 | 실제 v2.3 → v2.4 | 재현 (`scripts/` · `out/`) |
|---|---|---|---|---|
| R3T-P102 | 닫힘 | 관측 카운터 −1 · True · 2.0 · 호출보다 큼 · 양의 줄 하나의 `max_at_step` None · `k_before_at_max` None · 최대 −1 / 1 → TECH_TOOL | 카운터 TECH_TOOL → TECH_TOOL · 최대 위치 None OK → TECH_TOOL · 최대 −1 / 1 PASS → TECH_HOLD (`ROW_MAX_ROW_MISMATCH`) | `probes_items.py` · Codex `records.py` |
| R3T-P105 | 부분 | 실행 기록 ↔ 영수증 모순 → TECH_TOOL · 두 쪽에 같은 틀린 꼴 자리 (단계 걸음 −1 / 0 / True · `steps_done` −1 / True / 10^13 · 줄 0 / −5) 두 번 → 결정적 FAIL 아님 · 시간표가 가질 수 없는 자리 두 번 → 결정적 FAIL 아님 | 모순 TECH_TOOL 두 판 · 틀린 꼴 = 결정적 FAIL (True 둘은 v2.3 도 TECH_TOOL) → TECH_HOLD · **시간표가 가질 수 없는 자리 = 두 판 결정적 FAIL** (남은 것 = RC4-01) | `probes_items.py` · `exc_place_probe.py` · `exc_place_probe2.py` |
| R3T-P106 | 닫힘 | 영수증 · 실행 기록 없는 반복 → TECH_TOOL · 완전한 실행 기록의 잠긴 코어 IN_STEP 예외 반복 → 결정적 FAIL (옳음) · 두 쪽 같은 틀린 꼴 (`cpu_model` False / None · 단계 걸음 −1) → TECH_HOLD | TECH_TOOL 두 판 · 결정적 FAIL 두 판 · 틀린 꼴 결정적 FAIL → TECH_HOLD | `probes_items.py` · Codex `records.py` · `exc_place_probe.py` |
| R3PA-P101 | 닫힘 | 모순 걸음 · 반환 기록 다섯 (단계표에 없는 단계 · 모르는 칸 · 걸음 불일치 · 범위 밖 걸음 · 저장값 유한) 두 번 → TECH_TOOL · TECH_HOLD · verify rc 2 | v2.3 부터 TECH_TOOL · v2.4 같음 | `probes_items.py` |
| R3PA-P201 | 닫힘 | 양의 줄을 쓰는 자리마다 정직한 `MemoryError` (npos · 합 · 질량 마디 · 최대 · 최대 걸음 · ULP · 줄 상한 · 덧붙임) → TECH_RESOURCE | 두 판 TECH_RESOURCE (20 / 20 · 쏜 것 모두) | `cuts_pos.py` |
| R3RC-P101 | 닫힘 | B1a · B1b · B1c · B2a · B2b · B4 · B3 두 번 → TECH_TOOL · TECH_HOLD · verify rc 2 | 두 판 같음 (v2.3 부터) | `probes_items.py` |
| R3RC-P301 | 닫힘 | `on_step` 첫머리 (호출 +1 전) 정직한 `MemoryError` → TECH_RESOURCE | TECH_TOOL (`CROSSCHECK:calls_by_phase_match_expected` · `…blade_steps_match_r2_diag`) → TECH_RESOURCE | `cuts_any.py` (`on_calls`) |
| R3R2-P201 | 닫힘 | 비유한 `j_bn` 기록 뒤 · `W_b` · `w_blade` · 합 전 정직한 IN_STEP 신호 → TECH_RESOURCE · RERUN_ONCE | 두 판 TECH_RESOURCE · 실제 끊는 자리 11 곳 (`wrap_k_before` · `wrap_real` · `wrap_inc` · `wrap_k_after` · `on_calls` · PINCH dts / ps / 쌍 · 기록 · `W_b` · 합) 의 신호 14 · `MemoryError` 5 = v2.4 모두 TECH_RESOURCE (쏜 19 / 19 · npos 자리는 이 런에서 닿지 않음 → `cuts_pos.py` 가 덮음) | `probes_items.py` · `cuts_any.py` |
| R3R2-P203 | 부분 | (가) 관측 합 NaN 만 (F3) · (나) 커널 합 NaN 만 (F4 · F5 · 줄 있음 / 없음) → TECH_TOOL | 결정적 FAIL → TECH_TOOL (`STORED_VALUES_CONTRADICT:SUM_POS_BLADE_NULL_MISMATCH`) · 남은 것: (다) 외톨이 `w_blade` NaN + null 합 · 두 합 모두 NaN 인데 걸음 기록 없음 (관측기 오류 없음) = 두 판 결정적 FAIL · HOLD | Codex `sums.py` · `probes_items.py` · `attacks_v24.py` |
| R3FX-P301 | 닫힘 | PINCH 두 덧붙임 사이 신호 (호출 1 · 2 · 3) → 완전한 쌍만 · `ValueError` 없음 · TECH_RESOURCE | cut2 `I_pinch` 138.888… → 69.444… · cut3 `ValueError` (TECH_TOOL) → 쌍 · TECH_RESOURCE · `on_pinch_ps` · `on_pinch_pairs` 의 신호 · `MemoryError` → TECH_RESOURCE | Codex `signals.py` · `cuts_any.py` |
| R3R3-P201 | 닫힘 (면제) | 위조 신호 영수증 (늦은 기록 · 틀린 걸음 / 상 · POST_LOOP · 호출 없음 / −1 · 코어 `[]` · 반복 `j_bt` · `W_b` 뒤 `j_bt` · PRE_STEP + 호출 61645 + 기록) · 내 꼴 (`steps_done` 9.0 · 단계 걸음 9.0 / True · 상 `'RELEASE '` · KE 2n−1 · 상별 호출 모자람 / 남는 키) → TECH_TOOL | TECH_RESOURCE · RERUN_ONCE → TECH_TOOL · 정직한 끊김은 TECH_RESOURCE 그대로.  기록이 없는 신호 영수증은 자리 · 관측 칸이 무엇이든 TECH_RESOURCE (면제 밖 · RC4-01 에 넣음) | Codex `signals.py` · `attacks_v24.py` · `exc_place_probe3.py` |
| R3R3-P301 | 닫힘 | 고정 시험에 IN_STEP 신호 꼴 · 변이 'IN_STEP 일 때만 면제 끔' (Codex L2223 · 재확인 M55 꼴 = P05) · 'IN_STEP 시점 검사 끔' (G10) | P05 = test_109 · 110 이 잡음 · G10 = test_109 | `mutants_v24.py` |
| R3V23-P101 | 닫힘 | 첫 판 과학 HOLD (TECH 없음) 또는 TECH_TOOL + 정상 둘째 판 아홉 · 같은 핀 · 다른 열쇠 → 사전 · 사후 모두 자격 없음 (함수 하나) | PASS → TECH_HOLD (`OLD_RUN_NOT_TECH` · `OLD_RUN_TECH_TOOL`) · G15 · G16 잡힘 | Codex `environment.py` · `mutants_v24.py` |
| R3V23-P102 | 닫힘 | 자격 있는 아홉 팔 교체 + 옛 FAIL: 새 R3 OK / TECH_* → 새 판으로 판정 · 옛 FAIL 다섯 → PASS | HOLD → PASS / TECH_HOLD (`gates` false) · 다섯 = TECH_HOLD → PASS | Codex `environment.py` |
| R3V23-P103 | 닫힘 | `K_before` +inf · `w` −inf · `cum_D_c` 유한 · `K_before` NaN 옆 `w` −inf → TECH_TOOL · 정직한 +inf / −inf + `cum_D_c` inf → 결정적 FAIL (옳음) | 결정적 FAIL → TECH_TOOL (`W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` · `STEP_CHAIN_KIND`) · 정직 꼴 그대로 | Codex `records.py` |
| R3V23-P104 | 부분 | IN_STEP 안 `core_return` · `r2_return` 기록 · 단계 걸음 −1 · 틀린 자리 · NaN / +inf 중복 · 사유 · `cpu_model` False / None 두 번 → 결정적 FAIL 아님 | 결정적 FAIL → TECH_TOOL / TECH_HOLD · 남은 것: 시간표가 가질 수 없는 예외 자리는 여전히 완전한 반복 증거 → 결정적 FAIL (RC4-01) | Codex `records.py` · `exc_place_probe*.py` |
| R3V23-P105 | 닫힘 | 같은 창 최대 평균 한쪽만 NaN (W · W_half · W_double) · 줄 하나의 최대 −1 / 1 / NaN · 둘째 줄과 같음 · 줄보다 큰 최대 · 질량 마디 다름 · ULP 1.0 → TECH_TOOL | 결정적 FAIL / PASS → TECH_TOOL · 내 꼴 OK → TECH_TOOL · 정직한 같음 · 줄 상한 1 은 OK 그대로 | Codex `records.py` · `attacks_v24.py` |
| R3V23-P106 | 닫힘 | sacct rc 0 `TIMEOUT2\|` · `TIMEOUT\|9` · `T1IMEOUT` · `TIMEOUT OTHER` → 상태 없음 · TECH_TOOL · 허가 없음 · 내 꼴: `CANCELLED by ١٢٣` / `'12 3'` / 빈 · `TIMEOUT\|\|` · 공백 · `OUT_OF_MEMORY+` · CR · squeue `RUNNING2` / 두 줄 | 허가 TECH_RESOURCE → 허가 없음 TECH_TOOL · 정직한 `TIMEOUT\|` · `TIMEOUT` · `CANCELLED by 123` 는 허가 그대로 | Codex `surface.py` · `surface_more.py` |
| R3V23-P201 | 닫힘 | `wall_s` · `env` · `code_sha256` 아래 `gates` · `wall_s` True / 1.0 / −1 · `env` 남는 키 / int Python 판 · 대문자 hex · `frozen_pins_ok` `'true'` · `files` 남는 키 → 검증 false · 묶음 rc 2 | 검증 true · rc 0 → false · rc 2 (`wall_s` 10^30 은 두 판 검증 true · 상한 없음 = 관찰) | Codex `surface.py` · `attacks_v24.py` |
| R3V23-P202 | 닫힘 | 첫 팔 영수증 `env_key.python_version = {}` → 구조화된 TECH_HOLD | `TypeError` rc 1 → TECH_HOLD rc 0 · G18 잡힘 (`TypeError` 가 돌아옴) | Codex `reeval.py` · `mutants_v24.py` |
| R3V23-P301 | 닫힘 | Codex L1407 · L2306 · L4188 · L4208 변이 (+ L2223 IN_STEP 면제 끔) | v2.3 가벼운 묶음에서 생존 → test_114 · test_105 · test_109 / 110 이 잡음 (P01 – P05) | `mutants_v24.py` |
| R3V23-Q701 | 닫힘 | `--check` 열쇠 `blas_core` None · `cpu_model` 공백 · BLAS 판 `[]` → 중지 | `CHECK_R3_OK` rc 0 → `CHECK_R3_STOP_ENV_KEY` rc 2 · 완전 열쇠 OK 두 판 · G19 · G20 잡힘 | `probes_items.py` · `mutants_v24.py` |

부분 셋의 남은 것: R3T-P105 · R3V23-P104 = RC4-01 · R3R2-P203 = 계획 §0 의 '나머지' (고친 쪽도 닫지 않는 것으로 적음 · §9).

## 2. 새 결함

### RC4-01 [P1] 예외 기록의 자리를 시간표 · 시점과 대조하지 않는다

- 자리: `record_identity_problems` 설명글 (도구 L2272 – L2273) "The exception place itself is not checked against the schedule here (identity_complete decides whether it is repeat evidence)" · `identity_complete` (L2139 –) 는 꼴만 본다 (native int ≥ 1 · 시점 셋).  시도 단계에서 자리를 시간표와 묶는 곳은 신호 면제 (`signal_cut_step`) 뿐이다.
- 정직한 IN_STEP 자리 (잠긴 코어 3B 읽기 · 범위 = 상 루프 L1209 부터): 걸음 n 의 `steps_done += 1` (L1268) 전 = locate(`steps_done` + 1) · 그 뒤 = locate(`steps_done`) · 상 준비 줄 (L1210 – L1225) = (다음 상, 앞 상 길이) · `steps_done` = 앞 상 끝 · 첫 상 준비 = (PINCH, None).
- 반례 (R7 · RELEASE 5 = 걸음 61645 · R7 단계 = PINCH 54,962 · DWELL 6,678 · RELEASE 30,324 · HOLD_FREE 13,355 · 잠긴 코어 IN_STEP 예외 · 영수증 · 실행 기록 같은 자리):
  - (가) **두 번 → 결정적 FAIL · `3B0_R3_HOLD` · verify rc 0** (두 판 같음): 상 `'NOPE'` · 상 PINCH (`steps_done` 61645) · (RELEASE, 5) + `steps_done` 61640 · (RELEASE, 5) + `steps_done` 61650 · (RELEASE, 30325) + `steps_done` 61645.
  - (나) **한 번 + 깨끗한 시도 2 → 팔 OK · `3B0_R3_PASS`** (두 판 같음): 위 다섯 · 단계 걸음 −1 / 0 / True · `steps_done` −1 / True / 10^13 · 첫 줄 0 / −5 · PRE_STEP 신호 + 자리 칸 · PRE_STEP 신호 + 관측 호출 61645 (기록 없음).
- 기대 [해석: L350 '독립 기록 훼손' 에 '시간표가 가질 수 없는 예외 자리' 를 넣음 · L351 = 예외 자리로 부류를 가름]: 시도 = TECH_TOOL.  그러면 (가) = TECH_HOLD · (나) = TECH_TOOL_RERUN_IN_SAME_PIN → TECH_HOLD.  v2.4 가 IN_STEP 안 반환 기록에 이미 그렇게 한다 (참조 = `exc_place_probe3.py` 첫 줄: v2.3 TECH_ARM → PASS · v2.4 TECH_TOOL → `TECH_TOOL_RERUN_IN_SAME_PIN` · TECH_HOLD).
- 대조 (정직 · 옳음): locate(`steps_done` + 1) 두 번 = 결정적 FAIL · 상 준비 자리 (RELEASE, 6678) @ 61640 · (HOLD_FREE, 30324) @ 91964 두 번 = 결정적 FAIL.  ⚠ (HOLD_FREE, 30324) 는 단계 걸음이 그 상 길이 (13,355) 보다 큰데 정직하다 — '단계 걸음 ≤ 상 길이' 만으로 고치면 정직한 기록을 거부한다.  허용 자리는 위 네 꼴이다.
- 회귀 아님 (v2.3 도 같다).  §4 기준 P1 = 가질 수 없는 기록이 결정적 FAIL (가) · OK (나) 를 받는다.
- 재현: `cd <wt>/docs/reviews/coating_stage3b0_r3_run_20261216/v24/recheck_20261221 && RC_COPIES=<scratch>/coat_v24_rc_copies RC_TMP=<scratch>/coat_v24_rc_tmp bash scripts/run_in.sh v24 scripts/exc_place_probe2.py` → `place 5 steps after steps_done | twice {… "det": true, "final": "FAIL", "verdict": "3B0_R3_HOLD", "verify_rc": 0}` (함께: `exc_place_probe.py` · `exc_place_probe3.py` · 대조 `exc_place_probe4.py`).

### RC4-02 [P1] 환경 교체 자격의 새 열쇠 검사가 도구 자신의 열쇠 규칙보다 약하다

- 자리: `software_key_complete` (L526 – L527) = None · `""` · `()` 만 뺀다 · 자격 함수 L3661 `if not software_key_complete(k_new) or k_new == k_old` (글자 그대로 비교).  같은 도구의 `_key_complete` (L774 · 반복 증거) · `env_key_problems` (L495 – L510 · `--check`) 는 공백 · '미기록' · 다른 형을 거부한다.
- 반례: 첫 판 R1 TECH_ARM (NaN 하중) · R3 FAIL (`P_dwell` 0) · 나머지 일곱 OK.  둘째 판 = 아홉 팔 OK · 같은 핀 · 등록 꼴 사유 · 열쇠 = 옛 열쇠에 python 판 끝 공백 / 앞 공백 / `'   '` / `'미기록'` · 또는 numpy 판 끝 공백.
- 실제: v2.4 = 사전 허가 함수에 그 열쇠를 넣으면 true · 판정 `3B0_R3_PASS` · verified true (옛 판 R3 FAIL 이 사라짐).  v2.3 = `3B0_R3_HOLD` (`GATE_FAIL_C` · 옛 판 FAIL 고름).
- 대조: 정말 새 환경 = v2.4 PASS (옳음) · 같은 열쇠 = 두 판 TECH_HOLD (옳음).
- 자격 판단의 약함은 v2.3 에도 있다 — 옛 FAIL 없는 첫 판이면 끝 공백만 다른 열쇠가 두 판 모두 PASS (`attacks_v24.py` E 줄).  v2.4 는 새 판으로 판정하므로 (Q1) 그 약함이 옛 판 FAIL 까지 지운다.  그래서 v2.4 에서 판정이 바뀐다 (HOLD → PASS).
- 기대 (L363 = 같은 환경으로 못 돌릴 때만 · L368 열쇠): 공백만 다른 열쇠 = 같은 소프트웨어 환경 · 빈 · '미기록' = 불완전 열쇠 → 자격 없음 → 둘째 판 팔 TECH_TOOL `ENV_CHANGE_NOT_ELIGIBLE_SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE` → `3B0_R3_TECH_HOLD`.
- 실행 경로: 실행기 `--run` 가드 (`run_attempt_problems` → L3853 `env_change_allowed_now(inp, accounting=…)`) 는 열쇠를 넘기지 않는다 → 자격 함수가 지금 기계의 `env_key(env_record())` 를 쓴다 (L3656) → 정직한 기계에서는 같은 열쇠면 거부된다 [코드 읽기 · 실행 안 함].  그래서 이 길은 손으로 고친 영수증에서 열린다 (§4 '정직하지 않은 기록이 OK').  `env_record` 는 python 판 = `platform.python_version()` · numpy = `str(np.__version__)` 이라 공백 · '미기록' 을 쓰지 않는다 [코드 읽기 · 라이브러리가 공백을 돌려주지 않는다는 것은 추정].
- 재현: `cd <wt>/docs/reviews/coating_stage3b0_r3_run_20261216/v24/recheck_20261221 && RC_COPIES=<scratch>/coat_v24_rc_copies RC_TMP=<scratch>/coat_v24_rc_tmp bash scripts/run_in.sh v24 scripts/env_key_probe.py` → `old key, python_version + trailing space {… "pre_check": [true, []], … "verdict": "3B0_R3_PASS", "verified": true}`.

### 번호 없는 관찰

- `load_accounting` 은 작업 번호 칸을 `str.isdigit()` 로 읽는다 (유니코드 숫자 통과).  실행기 `exact_state` 는 ASCII 숫자만 받는다.  판정이 바뀌는 길은 찾지 못했다 [추정].
- 시험 전용 주입 훅을 쓴 정직 런은 관측 보고 잎 `injection_log` 를 남겨 두 판 모두 `OBSERVER_RECORD_AT_NON_VALUE_LEAF` (TECH_TOOL) 가 된다.  시험 훅만의 일이다 (생산 경로 아님).  훅 기록 없이 다시 돌리면 TECH_ARM 두 번 → 결정적 FAIL (옳음 · `honest_inf2.py`).

## 3. 새 가드 공격 (작은 반례 · 표에 적은 RC4-02 꼴 · R3R2-P203 나머지 말고는 v2.4 에서 잡힘)

| 가드 | 내 반례 | v2.4 |
|---|---|---|
| 신호 면제 `signal_cut_step` | `steps_done` 9.0 · 단계 걸음 9.0 / True · 상 `'RELEASE '` · KE 보조 2n−1 · 상별 호출 모자람 · 남는 상 키 | TECH_TOOL |
| 줄 최대 `_row_max_problems` | 둘째 줄과 같은 최대 · 줄보다 큰 최대 · 질량 마디 다름 · ULP 1.0 | TECH_TOOL (정직한 같음 · 줄 상한 1 = OK) |
| 저장 합 `stored_sum_problems` | 관측 합만 NaN · 커널 합만 NaN (줄 있음 / 없음) | TECH_TOOL (두 합 모두 NaN + 걸음 기록 없음 = 결정적 FAIL · R3R2-P203 나머지) |
| 기록 꼴 `identity_complete` · `record_identity_problems` | 자리 글자꼴 · 사유 · 걸음 자리 0 / True / 실수 · 중복 · 차례 | TECH_TOOL |
| 요약 실행 칸 | `wall_s` True / 1.0 / −1 · `env` 남는 키 · 대문자 hex · `'true'` | 검증 false · rc 2 |
| 열쇠 칸 형식 | 환경 교체 새 열쇠의 BLAS 이름 = 목록 | v2.3 PASS → v2.4 TECH_HOLD (구조화) |
| 회계 · 대기열 상태 | 위 R3V23-P106 줄 | 허가 없음 |
| 환경 교체 사유 · 열쇠 | 사유 꼴 셋 (끝 줄바꿈 · 유니코드 숫자 · 81 자) · 새 열쇠 = 옛 열쇠 / BLAS 코어만 다름 / python 판 None · 끝 공백만 다름 · '미기록' | 사유 · 같은 열쇠 · None = 두 판 TECH_HOLD · **끝 공백 · '미기록' = PASS (RC4-02)** |
| 결합 · 판본 (노트 읽은 뒤 · §9) | R7 영수증 한 칸씩 28 꼴: 스키마 v1 · 실행 기록 스키마 v0 · 도구 해시 = 다른 판 · 코어 해시 한 글자 · 해시 칸 없음 · `frozen_pins_ok` False · 입력 핀 (한쪽 · 두 쪽) · 팔 ID (실행 기록 · 영수증 · 코어 결과 · arm) · 시도 번호 · 등록 · 등록 문서 · 표지 · `physics_result` · 열쇠 · env ↔ env_key · 원인 · 실행 기록 없음 / None · 범위 · 씨앗 · `smoke_test` | 28 / 28 TECH_TOOL · `3B0_R3_TECH_HOLD` · verify rc 2 (두 판 같음 · 대조 깨끗함 = PASS) |

시도 수: `attacks_v24.py` 65 줄 (TECH_TOOL 18 · TECH_RESOURCE 3 · OK 3 · 끝 부류 TECH_TOOL 17 · FAIL 1 · OK 1 · TECH_RESOURCE 1).  노트 읽은 뒤 `bind_probe.py` 29 줄 (고친 꼴 28 = TECH_TOOL · 대조 1 = OK).

## 4. 정직한 회귀 · 판정 경로 변화

정직한 회귀 = 찾지 못함 (0).  돌린 정직 경로:
- 실제 12 칸 런에 NaN · inf · 1e300 주입 → TECH_ARM 두 번 → 결정적 FAIL L (두 판 같음 · `honest_runs.py` · `honest_inf2.py`).
- 관측기 자리마다 정직한 신호 · `MemoryError` (쏜 것 19 + 20) → v2.4 모두 TECH_RESOURCE · RERUN_ONCE (v2.3 = `on_calls` `MemoryError` TECH_TOOL · `on_pinch_ps` 신호 · `MemoryError` 의 보고 `ValueError` → TECH_TOOL) (`cuts_any.py` · `cuts_pos.py`).
- 정직한 회계 `TIMEOUT|` · `TIMEOUT` · `CANCELLED by 123` = 두 판 허가.  `--check` 완전 열쇠 = 두 판 OK.  정상 환경 교체 = 두 판 PASS.  Codex 의 정직 대조 줄 = v2.4 에서도 같음.
- 가벼운 묶음 = 116 OK (건너뜀 1 · 95.5 s · 100.8 s) — 변이 대조 N00 (주석 한 줄 + 생성기 핀) 사본에서 두 번.

v2.3 → v2.4 판정 경로 변화 (모두 위 반례로 확인 · §6-4 대조):

| # | 변화 | 근거 줄 | §6-4 와 |
|---|---|---|---|
| 1 | 기록 모순의 새 TECH-도구 사유 (부호별 전파 · 종류 · 신원 · 차례 · 쌍둥이 칸 · 줄 최대 · 저장 합 null) — 옛 결정적 FAIL / PASS → TECH_HOLD | L342 · L350 · L356 | 맞음 (RC4-01 = 예외 자리는 빠짐) |
| 2 | 신호 면제를 잘린 호출 하나에 묶음 — 위조 신호 영수증 TECH_RESOURCE → TECH_TOOL | L343 · L345 – L348 · L350 | 맞음 (기록 없는 영수증은 RC4-01) |
| 3 | `on_step` 안 `MemoryError` 어디서든 TECH_RESOURCE (자리 확인 실패가 자기 호출을 설명) | L343 | 맞음 |
| 4 | PINCH 표본을 쌍으로 — 끊긴 `I_pinch` 값 · `ValueError` 사라짐 | L343 | 맞음 |
| 5 | 환경 교체 = 자격 함수 하나 · 새 판으로 판정 · 같은 핀 다른 열쇠 = TECH-도구 | L357 · L361 · L363 | 맞음 (RC4-02 = 새 열쇠 완전성) |
| 6 | 실행기가 회계 · 대기열 상태를 통째로 정확히 읽음 — 가짜 상태 허가 → 허가 없음 | L343 · L347 · L350 | 맞음 |
| 7 | 요약 실행 칸 형식 검사 — 숨긴 칸 검증 true → false · rc 2 | L361 · L362 | 맞음 |
| 8 | 열쇠 칸 형식 → `TypeError` 대신 구조화된 TECH_HOLD | L350 · L368 | 맞음 |
| 9 | `--check` 가 불완전 열쇠에서 멈춤 (`CHECK_R3_STOP_ENV_KEY` rc 2) | L368 · 계획 Q4 | 맞음 |
| 10 | 발사 탐침 `read_probe` = 코드 무변경 · 시험만 더함 | 등록 §4-3 | 변화 없음 |

## 5. 변이 시험

- 틀: 공식 하네스 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` 의 도우미 (`_copy_tree` · `_env` · `_clear_pyc` · `_maker`) 를 리포 밖 사본에서 썼다.  변이마다 생성기로 핀을 다시 쓴다 → 도구 sha256 핀 시험 실패는 잡음으로 세지 않는다.  대조 N00 (주석 한 줄) = 전체 116 OK (핀 실패 0).
- 결과: **29 / 29 바른 이유로 잡힘 · 생존 0**.  잡은 단언 = 부류 · 판정 · 표지 (G18 은 옛 `TypeError` 가 돌아옴).

| 변이 | 항목 | 지운 · 약하게 한 가드 | 잡은 시험 |
|---|---|---|---|
| G01 · G02 | R3V23-P103 | −inf `w` 옆 유한 `cum_D_c` · 사슬 종류 규칙 | test_79 · 106 / 106 · 109 |
| G03 – G06 | R3V23-P104 | IN_STEP 안 반환 기록 · 걸음 기록 중복 · 자리 글자꼴 · 원천 사유 | test_107 |
| G07 · G08 | R3V23-P105 | 쌍둥이 칸 · 상 최대 ↔ 그 줄 | test_108 |
| G09 | R3R2-P203 | 저장 합 null 짝 | test_113 |
| G10 – G14 | R3R3-P201 | 면제의 IN_STEP 시점 · KE 2n · 자리 = 걸음 n · 상별 호출 · 단계 걸음 native int | test_109 (G11 은 110 도 · G13 은 115 도) |
| G15 · G16 | R3V23-P101 · P102 | 옛 판 TECH 조건 · 옛 판 TECH-도구 거부 | test_86 · 95 · 97 / 95 · 97 |
| G17 · G18 | R3V23-P201 · P202 | 요약 실행 칸 · 열쇠 칸 형식 | test_102 / 103 |
| G19 · G20 | R3V23-Q701 | `--check` 중지 · 공백 칸 받음 | test_104 (G20 은 103 도) |
| G21 – G23 | R3V23-P106 | 실행기 상태 첫 `\|` 에서 자름 · `CANCELLED by` 숫자 아님 받음 · squeue 한 줄 규칙 | test_100 · 101 / 100 / 101 |
| G24 | R3T-P102 | 관측 카운터 잘못 받음 | 겨눈 시험 (85 · 107) 통과 → 전체 묶음 test_70 (`'OK' != 'TECH_TOOL'`) |
| P01 – P04 | R3V23-P301 | Codex L1407 · L2306 · L4188 · L4208 | test_114 / 114 / 105 / 105 |
| P05 | R3R3-P301 · R3V23-P301 | Codex L2223 · 재확인 M55 꼴 (IN_STEP 면제만 끔) | test_109 · 110 |

- 내 기록 실수: `out/mutants_v24.jsonl` 의 G24 `item` 칸이 `R3V23-P102` 로 적혔다 — 맞는 항목은 `R3T-P102` 다 (변이 내용 · 결과는 그대로).
- 고친 쪽의 겨눈 변이 (b2 §6) = 89 / 91 · 생존 둘 = 같은 뜻 (M56 · M57) — 내 결과와 어긋나지 않는다.

## 6. 동결 파일

- 17 / 17 SAME — v2.3 blob = HEAD blob = 작업 파일 blob = v2.3 목록의 blob (등록 초안 `e75a0ef7…` 포함).  `out/frozen_blob_compare_rc.txt` · 스크립트 `scripts/frozen17.sh` (노트 읽은 뒤 저장 · 같은 SAME 줄을 다시 냄).

## 7. [미확인] · [추정]

- [미확인] 실제 Slurm 의 sacct · squeue 칸 꼴 (가짜 Slurm 만).
- [미확인] 완전한 등록 팔 런 (무거움 · 돌리지 않음) · 무거운 test_39 · 동결 r2 회귀 (돌리지 않음).
- [미확인] 실제 OS 신호 도착 (모두 같은 프로세스 안).
- [미확인] v2.2 가 기록 없는 PRE_STEP 신호 영수증을 어떻게 갈랐는지.
- [미확인] 실행기 `--run` 가드가 RC4-02 꼴 열쇠에서 거부하는지 (코드 읽기만).
- [추정] 정직한 `env_record` 는 열쇠 칸에 공백 · '미기록' 을 쓰지 않는다 (코드 = `platform.python_version()` · `str(np.__version__)` · 라이브러리 응답은 추정).
- [추정] 유니코드 숫자 작업 번호는 판정에 닿지 않는다.

## 8. 커밋 · 결과 폴더

- 결과 폴더 = `docs/reviews/coating_stage3b0_r3_run_20261216/v24/recheck_20261221/` (검토 조수의 작업 트리 임시 가지에서 만들고 세션 가지로 cherry-pick -x 로 옮김 · 12-21).
- `43d204142` = 탐침 · 변이 · 판정 (노트 읽기 전).
- `6cfb32200` (둘째 커밋) = 이 보고 · `README.md` · `scripts/exc_place_probe4.py` · `scripts/bind_probe.py` · `scripts/frozen17.sh` · 그 출력.

## 9. 판정 변경 (노트 읽은 뒤 · 2026-12-21T04:34Z 부터)

읽은 것: `docs/reviews/coating_stage3b0_r3_run_20261216/v24/b1_notes.md` (§0 – §3 앞부분 · 나머지는 핵심어로 훑음) · `docs/reviews/coating_stage3b0_r3_run_20261216/v24/b2_notes.md` (전부) · README '지금 (12-21)' 줄 ('대체됨 12-21' 표지는 수만 셈 = 15 줄 · 상태 줄 1 + 14) · v2.4 커밋 본문 (`7aa3fb519..756d334c4` · 핵심어로 훑음) · 원장의 22 항목 끝 메모.  적색 기록 (`tests_first_red_*`) · 증거 폴더 (`b1_evidence/` · `b2_evidence/`) 는 열지 않았다 (노트 본문의 인용만).

**판정 변경 = 없음.**  수는 그대로다 (닫힘 19 · 부분 3 · 안 닫힘 0 · P1 2).  이유:

- RC4-01: 고친 쪽 한계 목록 (b2 §9) 은 "PRE_STEP 영수증인데 호출 > 0 은 호출 수와 대조하지 않는다" 만 적는다 — (나) 의 PRE_STEP 꼴은 알려진 한계다.  TECH-팔 자리 (가) 는 노트 · 한계 목록 · 커밋 본문에 없다 (도구 설명글 한 줄뿐).  b2 §2 의 "위조가 얻는 것은 같은 핀에서 한 번 다시 돌리기뿐" 은 신호 영수증에만 맞다 — 잠긴 코어 예외 (TECH-팔) 는 결정적 FAIL 길에 들어간다.  P1 그대로.
- RC4-02: b1 §2 (6) 이 새 열쇠 완전 = "네 칸 모두 비지 않음" 이라고 약한 규칙을 그대로 적는다.  한계로는 적지 않았다.  같은 도구의 `--check` (b1 §1 H) 는 빈 · '미기록' 을 막는다 — 한 도구 안 두 규칙.  P1 그대로.
- R3R2-P203: 원장 메모 · b2 §9 가 (다) 를 'P2 알려진 한계' 로 적는다.  내 '부분' 과 같은 뜻이다.  원장 상태 `claimed_fixed` 는 하위 경우만 덮는다.
- R3R3-P201: 원장 제목이 "PRE_STEP 인데 호출 수 61645" 를 예로 든다.  Codex 증거의 그 꼴은 기록이 있고 (`pre with late record`) v2.4 = TECH_TOOL 이다.  기록 없는 꼴은 면제 밖이라 RC4-01 에 두고 '닫힘 (면제)' 를 유지한다.  엄격히 읽으면 '부분' 으로 볼 수도 있다 (읽는 쪽이 정할 것).
- 노트를 읽은 뒤 더한 것: `exc_place_probe4.py` — 상 준비 줄의 정직 자리 대조 (b2 §9 의 '상 준비 줄' 말과 3B L1209 – L1226 읽기에서 생각함).  판정은 바뀌지 않고 RC4-01 의 고칠 범위만 좁힌다 (§2 ⚠).
- 노트를 읽은 뒤 더한 공격: `bind_probe.py` — 지시서 §3-2 의 '영수증 ↔ 결과 결합 누락 · 다른 판본 영수증' 을 판정 전에 따로 돌리지 않았다 (빠뜨림).  깨끗한 R7 시도 1 의 한 칸만 고친 28 꼴 = 두 판 모두 TECH_TOOL · `3B0_R3_TECH_HOLD` · verify rc 2 · 대조 (안 고침) = PASS.  판정 변경 없음 (L350 과 맞음).
- 내 실수 하나: `exc_place_probe.py` 의 `phase_step=6 (not steps_done's place)` 꼬리표는 틀렸다.  (RELEASE, 6) @ `steps_done` 61645 = locate(`steps_done` + 1) = 정직한 자리다 (결정적 FAIL = 옳음).  판정 · RC4-01 근거에는 쓰지 않았다 (근거 = `exc_place_probe2.py` 의 ±5 · 단계 걸음 30325 · `exc_place_probe.py` 의 `'NOPE'` · PINCH).
