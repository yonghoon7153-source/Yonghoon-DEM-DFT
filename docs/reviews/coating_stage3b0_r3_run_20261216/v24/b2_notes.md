# 코팅 3B-0 r3 도구 v2.4 묶음 2 — 고친 기록 (2026-12-21 · DEVELOPMENT_DATA_ONLY · 판정 아님)

> **근거**: Codex v2.3 판정 `docs/reviews/codex_review_coat3b0r3_tool_v23_20261217.md` (V23-P103 · P104 · P105 · Q3 = `R3R3-P201` · `R3R3-P301` · `R3RC-P301` · `R3FX-P301` · Q4 = `R3R2-P203` 하위 경우) 와 그 증거 `docs/reviews/codex_coat3b0r3_tool_v23_evidence_20261217/` · 재확인 `docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_20261217/REPORT.md` (M55) · 비준된 계획 `docs/reviews/coating_stage3b0_r3_tool_v24_plan_20261218.md` §2 B · C · E · G (✅ 1저자 12-18 *"v2.4 권고대로"* = 계획 §6 Q1–Q4 권고대로 — 계획 L104).
> **범위 (묶음 2)** = B (`R3V23-P103` · `P104` · `P105` + 재개방 `R3T-P102` · `R3T-P105` · `R3T-P106` · 열림 `R3PA-P101` · `R3RC-P101` 의 남은 칸) · C (`R3R3-P201` P1 · `R3RC-P301` · `R3FX-P301` + 재개방 `R3R2-P201` · `R3PA-P201` · 재확인 M55) · E (`R3R2-P203` 하위 경우 · Codex Q4) · G 의 기록 쪽 시험 (v2.3 L1407 · L2306 경계 + IN_STEP · M55 = `R3R3-P301`).  **닫지 않는 것** = 계획 §0 그대로 — `R3PA-P302` · `R3PA-P304` (이번에는 원천별 버림 수 · 첫 버림 자리를 **기록만** 더함 · 판정 무변경 · §1 E) · `R3R2-P203` 나머지 · `R3PA-P305` · `R3RC-P305` · `R3RC-P306` · `R3R2-P202` 범위 밖 · `R3WC-P301` · `R3WC-P302` · `R3WA-P303`.  묶음 1 몫 (A · D · F · H · G 의 L4188 · L4208) 의 함수는 AST 같음 (§5-4).
> **지위**: 등록 런 0 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm 만) · OS 신호 0 (신호 = 같은 프로세스 안의 `TerminationSignal` · 추적 훅) · MPM 적분 = 12 칸 · 씨앗 202 · PINCH 5 걸음 연기 시험 (test_110 · 111 · 등록 팔 아님) · 무거운 test_39 (감싸개 비트 같음 · 1 개) · 동결 r2 회귀 11 · s404 적분 0.  원장 (`docs/reviews/findings.json`) · README · 진행 기록은 고치지 않았다 — §7 = 문서 단계가 '대체됨' 표지를 붙일 문장.
> **가지 · 컨테이너**: 임시 가지 `tmp/coat-r3-v24-b2-1221` (기반 `51ca7f43f` = 묶음 1 도구 `fbc310f89` + 묶음 1 기록 `5d4e0c248` + 반입 기록 커밋 · 도구 sha256 `f35ab029…` 같음 · push 없음).  이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · 수치 스레드 1 · `python3 -B` · 무거운 일은 한 번에 하나.

## 0. 커밋 (차례대로 · 모두 이 가지)

> **본 가지 반입 (12-21 · `cherry-pick -x`)**: 이 기록의 커밋 번호는 본 가지 번호로 바꿔 적었다 (임시 가지 번호는 각 커밋 메시지의 "cherry picked from commit" 줄에 남는다 · §3 의 `git archive <번호>` 사본은 임시 가지에서 만든 것이고 도구 · 시험 바이트는 본 가지 번호와 같다).  §11 의 md5 두 값은 내용 해시다.  내용은 바꾸지 않았다.

| sha | 시각 (UTC) | 제목 | 내용 |
|---|---|---|---|
| `59b26291f` | 12-21 00:47 | Coating r3 tool v2.4: bundle 2 tests first (record identity, signs, twins and maxima, signal waiver, pinch pairs, stored sums, G boundaries) | 시험 파일만 (+963 / −42) — test_106 – test_114 · 바꾼 옛 기대 (§4-1) · 시험 도우미 |
| `19ebeb694` | 12-21 00:56 | Coating r3 tool v2.4: bundle 2 red record (tests first on the bundle 1 tool) | 적색 기록 [`tests_first_red_b2_20261221.md`](tests_first_red_b2_20261221.md) (§4-3) |
| `a8718938d` | 12-21 01:58 | Coating r3 tool v2.4: bundle 2 tests added while fixing - native-int cut place, cut maximum update, lost observer call (tests only) | 시험만 (+105 · 지움 0) — test_109 의 native int 자리 · 잘린 최대 셋 · 새 test_115 (자리 확인 on_step 실패) (§4-2) |
| `b6372caf4` | 12-21 02:01 | Coating r3 tool v2.4: non-finite records keep their written identity, signs and twin fields (bundle 2 B) | 도구 +257 / −16 · 실행기 · 블록 핀 줄 |
| `15c4e0a93` | 12-21 02:03 | Coating r3 tool v2.4: the signal waiver binds the cut call; a located observer failure explains its own call (bundle 2 C) | 도구 +128 / −34 · 핀 줄 |
| `d72e5a2d6` | 12-21 02:05 | Coating r3 tool v2.4: stored blade sums share null-ness; drop counts recorded per source (bundle 2 E) | 도구 +52 / −2 · 핀 줄 |
| `3ab341c85` | 12-21 02:56 | Coating r3 tool v2.4: bundle 2 test inputs for six guards the targeted mutants passed (tests only) | 시험만 (+58 · 지움 0) — 1 회차 변이 생존 여섯 (B03 · B08 · C03 · E07 · E08 · E09) 을 잡는 입력 (§6) |
| (이 커밋) | 12-21 | Coating r3 tool v2.4: bundle 2 notes and evidence | 이 기록 · `b2_evidence/` |

- 도구 커밋 셋 (`b6372caf4` · `15c4e0a93` · `d72e5a2d6`) 마다 생성기 `scripts/make_coating_stage3b0_r3_block.py` 를 인자 없이 돌려 실행기 `r3_run.sh` 의 핀 줄 (L54 · `PINNED_SHA256` 의 도구 줄) 과 블록 `r3_block.txt` 를 다시 썼다 (손으로 고친 핀 0 · 생성기 sha256 `0899f7bc…` 무변경).  실행기 본문 무변경 (815 줄 · 묶음 1 → v2.4 차이 = 그 한 줄).  마지막 사본 (`git archive 3ab341c85`) 에서 생성기 `--check` = `CHECK_OK r3_block.txt md5=a72d2c5a8df297bd9e1e1a34edf485bd pins=20` (rc 0).
- 도구 커밋은 시험 파일을 건드리지 않았다.  `59b26291f` 뒤의 시험 커밋 둘은 더하기만 (지움 0 · 새 하위 시험 · 새 test_115) — 바꾼 옛 기대는 전부 `59b26291f` 에 있다 (§4-1).
- 도구 묶음 1 → v2.4 = +437 / −52 줄 (4,822 → 5,207 줄) · 시험 = +1,126 / −42 (6,110 → 7,194 줄).

## 1. 고친 것 ↔ 등록 근거 ↔ 자리 ↔ 닫은 시험

등록 근거 = 등록 초안 v0.4 §6-4 (sha256 `e75a0ef7…` · 바이트 그대로): L341 TECH-팔 ("그 팔만 같은 입력 · 같은 환경으로 한 번 다시") · L342 TECH-도구 · L343 TECH-자원 ("`MemoryError` 포함 — 어디서 났든" · 한 번 다시) · L345 – L350 먼저 가르기 (L348 = 원인에서 생긴 결측 · L350 = 독립 기록 훼손 = TECH-도구가 가장 앞섬) · L351 예외 귀속 · L352 – L355 정제 전 기록 · L356 '같은 비트' = 정제 전 기록끼리만 · L357 시도 한도 · L361 TECH 동안 비교 수치 없음.  자리 = v2.4 (`3ab341c85`) 의 줄.

| 항목 | 고친 것 | 등록 근거 | 자리 (v2.4) | 닫은 시험 |
|---|---|---|---|---|
| **B** `R3V23-P103` (부호별 전파 · 기록 종류) | ① 한 호출의 비유한 값은 산술을 지킨다 — NaN `j` 옆 NaN 아닌 `W_b` · NaN 피연산자 (`j_bn` · `j_bt` · `K_before` · `K_after` · `W_b`) 옆 NaN 아닌 `w_blade` = `STEP_CHAIN_KIND` (모든 놓인 걸음 · **면제 전에** 읽음 — 잘린 호출이 쓴 기록도 실제 값).  ② `w_blade` −inf 옆 저장된 커널 `cum_D_c` 유한 = `W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` (동결 3B L1460 – L1462 `w_proj` · L1493 `cum_d_c += -w_proj`: 그 걸음부터 비유한이 남는다 · 양의 합은 `max(-inf, 0) = 0` 이라 유한 허용 그대로).  ③ 관측기 보고 잎의 기록 종류 — 최대 · 양의 합 · ULP 비 · L-B 비 = `+inf` 만 · 최대에서의 `K_before` · `W_b` = `−inf` 만 · 관측 합 = `nan` · `+inf` · 그 밖 잎 = 아무 종류 (`OBSERVER_RECORD_KIND_IMPOSSIBLE`) | L341 · L350 · L356 | `step_kind_problems` L2324 – L2339 · `step_chain_problems` L2474 – L2513 (② = L2507 – L2512) · `_OBS_KIND_PHASE` · `_OBS_KIND_TOP` L2347 – L2349 · `observer_kind_possible` L2352 – L2356 · `record_receipt_problems` L2678 – L2682 | test_106 · test_79 (H7 다시 지음 · v2.3 H7 꼴 = 음성) · test_81 · test_87 · test_94 |
| **B** `R3V23-P104` (+ 재개방 `R3T-P105` · `R3T-P106` · `R3PA-P101` · `R3RC-P101` 의 남은 칸) | ① **쓴 꼴의 신원**: 원천마다 자기 사유 (관측기 보고 = `NONFINITE_OBSERVER` · 정제 자리 = `NONFINITE_AT_RETURN` · 걸음 = `NONFINITE_STEP_VALUE`) · 자리 글자꼴 · 걸음 자리 = native int ≥ 1 (bool · 0 · 정수 실수 아님) · 예외 줄 = native int ≥ 1 · 시점 = 팔 실행기가 쓰는 셋 (`EXCEPTION_TIMINGS` L187) · IN_STEP 이면 상 · 단계 걸음 ≥ 1 · `steps_done` ≥ 0.  ② **쓴 차례 · 하나씩** (`record_identity_problems` · 코드 `NONFINITE_RECORD_IDENTITY:`): 걸음 기록 (걸음, 칸) 한 번 · 걸음 오름 · 한 호출 안 `j_bn` → `j_bt` → `K_before` → `K_after` → `W_b` → `w_blade` · 관측기 잎 한 번 · 반환 경로 한 번 · 코어 정제 기록이 r2 것보다 앞 · 코어 기록은 코어 키에만 · r2 기록은 r2 자기 키 (`R2_OWN_TOP_KEYS` 23 개 · 동결 r2 모듈에서 · 시험은 AST 로 같은 집합을 만든다) 에만 · IN_STEP 예외 = 반환 정제 전에 끝남 (반환 기록 없음 · `steps_done` 뒤 걸음 기록 없음 · 관측기 호출 ≤ `steps_done`) · POST_LOOP · PRE_STEP 영수증의 반환 기록은 일률 거부하지 않음 (늦은 예외 · 신호 전에 코어가 이미 반환했을 수 있다 · test_107 대조 둘).  ③ **반복 증거 완전성** `_key_complete` = 열쇠 형식 바름 ∧ 열쇠 문제 없음 (묶음 1 의 `--check` 열쇠 규칙과 같은 함수 — `cpu_model=False` 같은 '비어 있지 않은 아무 값' 은 완전 열쇠가 아님) | L350 · L352 – L356 | `identity_complete` L2139 – L2182 · `_source_reason` L2204 – L2207 · `nonfinite_record_ok` L2210 – L2225 · `_STEP_FIELD_ORDER` L2232 · `R2_OWN_TOP_KEYS` L2237 – L2244 · `record_identity_problems` L2263 – L2321 (분류 L3126 – L3127) · `_key_complete` L774 – L779 | test_107 · test_37 (재생 `full` 열쇠의 BLAS 판 = 글자 목록) |
| **B** `R3V23-P105` (+ 재개방 `R3T-P102` 의 최대 위치) | ① **같은 창 두 칸** (`loads_observed.P_bar_<W>` ↔ `pinch_window.<W>.max_mean` · 세 창) = 둘 다 수이고 비트 같음, 또는 둘 다 null 이고 기록 종류 같음 (종류는 `nonfinite_dropped` 0 일 때만 — 상한이 두 칸 사이를 자를 수 있다) → 아니면 `OBSERVER_DUPLICATE_FIELD:<W>` (창 덩어리 없는 옛 대역 보고는 대조 안 함).  ② **양의 줄 최대 ↔ 그 줄**: 최대 위치 `max_at_step` = 상 시작 + `max_at_phase_step` − 1 (`ROW_MAX_POSITION_MISMATCH`) · 최대 값 · 위치 · 최대에서의 `K_before` · `W_b` · 질량 마디 · ULP 비 = 가장 큰 첫 줄의 값 (넘친 ULP 비 = null · `ROW_MAX_ROW_MISMATCH`) · 줄 상한에서 잘렸으면 최대가 남은 줄 안이면 그 줄 · 밖이면 남은 줄 모두보다 큼 · 자리 확인 실패로 잃은 상 = 남은 줄 모두 이상만 | L350 | `observer_twin_problems` L2961 – L2988 (`_TWIN_WINDOWS` L2958 · 분류 L3184) · `_row_is_max` L1950 – L1962 · `_row_max_problems` L1965 – L1992 (`row_problems` L1827 – L1947 안 · 분류 코드 `CROSSCHECK:positive_rows_consistent:`) | test_108 |
| **C** `R3R3-P201` (P1 · + 재개방 `R3R2-P201` · 재확인 M55) | **면제는 영수증이 묶는 잘린 호출 하나에만** (§2) — 코어 키가 실제 null (형식 틀린 `[]` 는 없음이 아님) · 예외 형 둘 · IN_STEP · `steps_done` native int = 관측기 실제 투영 호출 n · 예외의 상 · 단계 걸음 = 시간표에서 걸음 n 의 자리 · KE 보조 읽기 2n · 시간표의 상별 호출 수 (자리 확인 on_step 실패 수만큼만 모자람 허용) · 걸음 n 기록 = 한 호출 사슬의 앞부분.  기록 목록에서 잘린 걸음을 고르지 않는다 (v2.3 의 마지막 기록 대체 제거).  잘린 최대 = 잘린 호출 자신의 상 · 걸음 · 단계 걸음 + 그 상의 앞선 양의 최대 (`n_w_blade_positive` ≥ 2) | L343 · L345 – L348 · L351 | `signal_cut_step` L2528 – L2572 · `locate_step` L2247 – L2260 · `record_receipt_problems` L2626 (잘린 걸음) · L2632 – L2636 (잘린 최대) | test_109 · test_110 (진짜 IN_STEP 신호 기록 · M55) · test_89 · test_90 · test_91 |
| **C** `R3RC-P301` (+ 재개방 `R3PA-P201`) | **자리 확인 on_step 실패는 자기 호출을 설명한다** — on_step 안 `MemoryError` (또는 다른 오류 · 자리 기록 있음) 는 그 호출을 상 호출 수 · 양의 j 수 · 최대 j · PINCH / DWELL 표본 앞에서 멈출 수 있다: 대조 `calls_by_phase` · 칼날 진단을 그 수만큼 (상마다 최대 k) 모자람으로 읽음 · 관측기 최대 j ≤ 커널 · 들어가지도 못한 상은 그 상 걸음 수 무관 · PINCH 실패 = 창 하중 · `I_pinch` 파생 · DWELL 둘째 절반 창 실패 = `P_dwell` 파생 (KE 읽기 실패는 이 셈에 넣지 않음 · 그 길은 v2.1 그대로) | L343 · L348 | `on_step_lost` L2516 – L2525 · `_count_short_by` L1776 – L1782 · `_blade_diag_match` L1785 – L1812 · `crosscheck` L2015 – L2045 · 분류 파생 L3230 – L3252 | test_115 · test_111 (MemoryError 두 자리) · test_109 (자리 확인 실패가 설명하는 모자람) |
| **C** `R3FX-P301` | **PINCH 표본을 쌍으로** — `on_step` 이 `(dt, p)` 쌍을 한 번에 더하고 (`pinch_pairs`) 보고는 쌍만 읽는다 (창 셋 · `I_pinch` · 시계열).  옛 두 목록 (`pinch_dts` · `pinch_ps`) 은 그대로 더해지지만 읽는 곳이 없다 [코드 읽기] — Codex `signals.py` 의 `lens` 출력이 그대로인 까닭 | L343 | `R3Observer.__init__` L1003 · `on_step` L1119 – L1121 · `report` L1229 – L1238 | test_112 · test_111 (L1064 호출 3) |
| **E** `R3R2-P203` 하위 경우 (Codex Q4) | ① 관측기 셈 오류도 자리 확인 실패도 없으면 관측 `sum_pos_blade_observed` 와 커널 `ledger_summary.sum_pos_blade` 는 null 여부가 같고 (F3 · F4 · F5 → `STORED_VALUES_CONTRADICT:SUM_POS_BLADE_NULL_MISMATCH`) 둘 다 null 이면 기록 종류가 같다 (`…:SUM_POS_BLADE_KIND_MISMATCH` · 두 쪽 기록이 다 있을 때만).  ② `la_a_check`: 저장된 부분 합 (양의 합 넷) 이 비유한인데 총합 `sum_pos_subproj` 유한 = `LA_A_PARTIAL_NONFINITE_BUT_SUM_FINITE:<부분>` (3B L1808 의 총합 = 네 부분의 합).  ③ **기록만** (`R3PA-P304` 기록 몫): 영수증 `nonfinite_dropped_by_source` = 원천 셋 (`step` = 관측기 걸음 기록 · `sanitizer` = 정제 기록기 · `receipt_cap` = 영수증 5,000 상한) 마다 `dropped` 와 첫 버림 자리 — 판정은 읽지 않는다 (칸 이름은 `build_receipt` L1601 한 곳에만 나온다 [grep]) · `nonfinite_dropped` · 5,000 상한 · 스키마 이름 무변경.  F6 (`cum_D_c` 만 비유한) = TECH-팔 그대로 | L342 (저장 총합 ≠ 네 부분 합) · L350 | `stored_sum_problems` L2991 – L3011 (분류 L3269) · `la_a_check` L931 – L972 (L957 – L960) · `_nf` L1089 – L1096 · `SanitizeRecorder` L1292 – L1331 · `build_receipt` L1565 – L1616 · `run_r3_arm` L1689 – L1693 | test_113 · test_110 (원천별 버림 칸) |
| **G** 기록 쪽 (`R3R3-P301` · Codex `edges.py` L1407 · L2306) | 도구 무변경 — 시험만: 이웃 원판의 비유한 인자를 파생으로 받는 꼴 (v2.3 L1407) · PINCH 첫 걸음 `j_bn` 을 `I_pinch` 대조에서 빼는 꼴 (v2.3 L2306) 을 잡는 고정 시험.  IN_STEP · M55 = test_109 · test_110 | — | (`postloop_derived` L1471 = v2.3 L1407 · 함수 AST 같음 · `record_receipt_problems` L2657 = v2.3 L2306 · 그 줄 글자 같음) | test_114 (묶음 1 도구에서도 통과 — 코드는 맞고 시험이 없었다) |

구현 결정 (계획이 정하지 않은 자리 · 이유):
- **기록 종류 검사는 면제 전에** — 잘린 호출이 쓴 기록도 실제 값이다.  그래서 잘린 걸음의 외톨이 `w_blade` NaN (위쪽 기록 없음) 은 종류 규칙에 걸리지 않고 여전히 면제된다 (`R3R2-P203` 나머지 · §9).
- **상별 호출 수의 하한 = 시간표 − 그 상의 자리 확인 on_step 실패 수** — 실패 하나는 자기 호출 하나만 세기 전에 멈출 수 있다.  신호 자체는 자리 기록이 없으므로 모자람을 설명하지 못한다 (L1056 앞 신호 = 면제 없음 · 기록도 없으니 TECH-자원 그대로).
- **잃은 표본의 하중은 파생만** — 자리 확인 실패로 PINCH / DWELL 표본을 잃은 셈은 그 하중을 대조에서 빼되 (`derived`) 비유한 값 규칙 (`_load_value_ok` · null 이면 기록 필요) 은 비유한 원인에만 쓴다.  잃은 표본 때문에 창이 덮이지 않아 null 인 창 하중은 null 기록이 없어도 정상이다 (구현 중 `LOAD_FIELD_INVALID:P_bar_W*` 거짓 거부를 보고 고침 · test_111 MemoryError 사례).
- **쌍둥이 종류 비교는 `nonfinite_dropped` 0 일 때만** · **저장 합 비교는 관측기 오류 · 자리 확인 실패가 없을 때만** (오류는 한 걸음의 더하기를 건너뛸 수 있다) · **종류 비교는 두 쪽 기록이 다 있을 때만** (상한이 한쪽을 밀어낼 수 있다).
- **`R2_OWN_TOP_KEYS` 를 고정 집합으로** — 동결 r2 의 `res_out.update(...)` 키 + `compute_pinched_subset_and_lambdas` 반환 키 (r2 L604 – L629) 23 개 · 시험 모듈이 같은 집합을 AST 로 만들어 대조 (변이 B30 이 잡힘).
- **영수증 스키마 이름은 그대로** (`coating_stage3b0_r3_arm_receipt_v2`) — 새 칸은 기록만이고 판정이 읽지 않으므로 옛 영수증 (칸 없음) 도 같은 판정을 받는다 [코드 읽기].

## 2. 신호 면제 — 조건 (정확히) · 경계

`signal_cut_step(receipt, core, calls, recs, phases)` (L2528 – L2572) 가 걸음 n 을 돌려줄 때만 면제가 있다.  `calls` = 관측 보고 `real_projection_calls` 를 `_counter` 로 읽은 값 (native int · 0 이상 · bool 아님) · `core` = 영수증의 날 `core_result_raw` 값.  조건 (모두):

1. `core is None` (형식 틀린 `[]` · `{}` 는 None 이 아님 — Codex `malformed core`).
2. 예외 기록이 dict 이고 형 ∈ {`TerminationSignal`, `KeyboardInterrupt`} (`SIGNAL_EXCEPTION_TYPES` L2406).
3. 시점 = `IN_STEP` · `type(steps_done) is int` · `steps_done == calls` (calls 없음 · −1 · 실수 · bool = 면제 없음).
4. `locate_step(phases, calls)` = (예외 상, 예외 단계 걸음) · 단계 걸음 native int (`locate_step` = native int 1 … 전체 걸음만).
5. `extra_observation_calls == 2n` (호출 n 의 KE 두 읽기가 끝남 — 그 호출의 기록은 그 뒤에만 생긴다).
6. `calls_by_phase` 의 키 ⊆ 시간표 상 이름 · 상마다 `want − lost ≤ v ≤ want` (want = 잘린 상 앞 상은 그 상 전체 걸음 수 · 잘린 상은 n 의 단계 걸음 · 뒤 상은 0 · lost = 그 상의 자리 확인 on_step 실패 수).
7. 걸음 n 의 기록이 한 호출 사슬의 앞부분: `j` + `w_blade` 인데 `W_b` 없음 = 면제 없음 (차례 · 하나씩 = `record_identity_problems`).

면제가 하는 일 (`record_receipt_problems`): 걸음 n 의 놓인 기록만 사슬 · 관측 합 읽기 (`step_chain_problems`) 에서 뺀다 · 잘린 호출이 쓰던 최대의 ULP 잎 (`per_phase.<상>.ulp_ratio_at_max`) 하나를 관측기 잎 규칙에서 받는다 — 그 상 = n 의 상 · `max_at_step` = n · `max_at_phase_step` = n 의 단계 걸음 · `n_w_blade_positive` ≥ 2 (잘린 호출 + 앞선 양의 최대) 일 때만.  기록 종류 (`step_kind_problems`) · 관측기 잎의 종류 · 신원 (`record_identity_problems`) · 다른 걸음 · 다른 최대 · KE 비 · PINCH / DWELL 충격 대조 · 반환 잎 · 쌍둥이 · 저장 합은 면제 없이 그대로 읽는다.

면제 조건 밖: 기록은 모든 규칙으로 읽는다 → 규칙에 걸리면 TECH-도구 (Codex `signals.py` 의 아홉 꼴 모두) · 사슬이 완전하면 신호 영수증의 부류는 예외 형이 정한다 = TECH-자원 [코드 읽기: 신호 영수증은 늘 자원 사유 `EXCEPTION:<형>:<시점>` 을 갖고 `_finish` (L2839) 의 차례가 TECH-도구 > TECH-자원 > TECH-팔 > FAIL].  계획 §2 C 의 "실제 비유한이면 TECH-팔" 꼴은 신호 영수증에서는 생기지 않는다 (같은 차례 때문) — 신호가 아닌 예외 (커널 `ArithmeticError` 등) 의 실제 비유한은 그대로 TECH-팔.

**경계 — 위조 기록이 얻을 수 있는 것** (`b2_evidence/checks/waiver_boundary.txt` · 스크립트 `waiver_boundary.py` · R7 · 잘린 걸음 n = 61645 = RELEASE 단계 걸음 5 · 마지막 사본에서 다시 돌려 바이트 같음):

| 사례 | 시도 | 팔 결과 |
|---|---|---|
| 1 정직한 끊김 (잘린 호출의 외톨이 `j_bt` NaN) | TECH_RESOURCE | TECH_RESOURCE · `RERUN_ONCE` |
| 2 면제 안에서 손으로 쓴 기록 (`j_bn` +inf · `W_b` NaN — vy = 0 이면 정직한 끊김도 남기는 꼴 · 도구가 가르지 못함) | TECH_RESOURCE | TECH_RESOURCE · `RERUN_ONCE` |
| 3 같은 위조 영수증 두 번 | TECH_RESOURCE · TECH_RESOURCE | TECH_RESOURCE · `CLOSED_TECH_HOLD` (`SECOND_ATTEMPT_TECH`) · 결정적 FAIL 아님 |
| 4 위조 (TECH-자원) 뒤 RELEASE 5 커널 `ArithmeticError` (TECH-팔) | TECH_RESOURCE · TECH_ARM | TECH_ARM · `CLOSED_TECH_HOLD` · 결정적 FAIL 아님 |
| 5 위조 셋 (같은 핀 세 번째) | TECH_RESOURCE × 3 | TECH_TOOL `ATTEMPT_LIMIT_EXCEEDED` · `CLOSED_TECH_HOLD` |
| 6 같은 위조 기록을 PRE_STEP 신호 아래 (면제할 호출 없음) | TECH_TOOL `NONFINITE_RECORD_CONTRADICTS_RECEIPT:STEP_CHAIN_NO_W_BLADE` | TECH_TOOL · `FIX_TOOL_NEW_PIN` |
| 7 대조: 커널 `ArithmeticError` 두 번 | TECH_ARM · TECH_ARM | FAIL · `DETERMINISTIC_TECH_ARM_REPEAT` |

⇒ 면제 조건을 맞춘 위조 기록이 얻는 것은 **같은 핀에서 한 번 다시 돌리기뿐**이다.  두 번째도 TECH 면 `CLOSED_TECH_HOLD` (비교 수치 없음 · L361) · 세 번째 = `ATTEMPT_LIMIT_EXCEEDED`.  결정적 FAIL (물리 FAIL) 은 같은 TECH-팔 비트 두 번 (`_resolve_pin_block` L3452) 에서만 나오고 신호 영수증은 TECH-팔이 아니므로 위조 면제 기록은 그 길에 들어가지 못한다.  다시 돌린 판이 끝까지 돌면 코어 결과가 있어 면제 없이 읽힌다 [추론].

## 3. 판정 경로가 바뀌는 곳 (v2.3 → v2.4-b1 → v2.4 · Codex 증거 스크립트 다시 돌리기)

Codex 증거 스크립트를 세 사본 (`git archive 7aa3fb519` = v2.3 · `git archive 51ca7f43f` = v2.4-b1 (도구 = `fbc310f89`) · `git archive d72e5a2d6` = v2.4 · 모두 리포 밖) 의 루트에서 `PYTHONPATH=. python3 -B -W default <스크립트>` (수치 스레드 1) 로 돌림.  `3ab341c85` 사본 (도구 바이트 같음 · 시험 파일만 다름) 에서 다시 돌린 스무 파일 (`.out` · `.err`) 은 `d72e5a2d6` 사본의 것과 바이트 같음.  각 사본은 자기 시험 모듈의 도우미를 쓴다 — v2.4 의 도우미는 팔 실행기의 기록 꼴 (`_auto_records`) 과 관측기 ULP 식을 쓴다 (`59b26291f`) · v2.4 열이 읽는 것의 일부다.  출력 = `b2_evidence/codex_rerun/v24/` · 줄 차이 전부 = `b2_evidence/codex_rerun/diff_b1_v24.txt`.

- **v2.3 · v2.4-b1 열 = 묶음 1 증거와 바이트 같음** (`b1_evidence/codex_rerun/v23/*.out` 열 · `b1_evidence/codex_rerun/v24/*.out` 아홉 · b1 의 `edges` 는 `edges.err` 만 — 리포 밖 경로 글자만 다름).  v2.3 → v2.4-b1 = 묶음 1 의 environment · surface · reeval (묶음 1 기록 §3) · v2.4-b1 → v2.4 에서 그 셋과 `edges_adapted` (L4188 · L4208) 는 **바이트 같음** (묶음 1 줄 그대로).
- **v2.4-b1 → v2.4 에서 바뀐 스크립트** = records · sums · signals · cuts_adapted (+ 줄 옮김 산물인 plain `cuts`) — 아래 줄 말고는 바이트 같음.  plain `cuts.py` · `edges.py` 는 v2.3 줄 번호로 도구를 고친다: v2.4 에서 `cuts` 의 L1011 은 다른 줄을 추적하고 (줄 옮김 산물 · 신호가 그 줄에 닿지 않아 끝까지 돎 = FAIL `core` true) `edges` 는 자기 assert 에서 멈춘다 (rc 1 · stderr 653 B — 오늘 v2.4-b1 사본에서도 같은 653 B · 묶음 1 기록의 577 B 와의 차이는 리포 밖 경로 글자 길이 · `b2_evidence/codex_rerun/v24/edges.err` = 그 경로를 `<scratch>` 로 바꾼 사본).  비교는 글자로 줄을 찾는 `cuts_adapted` · `edges_adapted` (묶음 1 의 `b1_evidence/codex_rerun/adapted/`) 로 한다.

| 스크립트 · 사례 | v2.3 = v2.4-b1 | v2.4 | 근거 |
|---|---|---|---|
| records `K_before=+inf w=-inf cum_D_c=finite` · `H7 test_79` | 첫 TECH_ARM → FAIL (det) · `3B0_R3_HOLD` | TECH_TOOL `NONFINITE_RECORD_CONTRADICTS_RECEIPT:W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` · `3B0_R3_TECH_HOLD` | P103 ② |
| records `K_before=nan w=-inf cum_D_c=inf` | FAIL (det) | TECH_TOOL `…:STEP_CHAIN_KIND` | P103 ① |
| records `in step core_return` | FAIL (det) | TECH_TOOL `NONFINITE_RECORD_IDENTITY:RETURN_RECORD_BEFORE_RETURN` | P104 ② |
| records `in step r2_return` | FAIL (det) | TECH_TOOL `…:R2_RETURN_RECORD_AT_CORE_KEY` + `…:RETURN_RECORD_BEFORE_RETURN` | P104 ② |
| records `in step -1` · `cpu_model=False` | 첫 TECH_ARM → FAIL (det) | 첫 TECH_ARM (한 번 다시) → 같은 꼴 둘째 = TECH_TOOL · `3B0_R3_TECH_HOLD` · `verify_rc` 0 (사유 = `REPEAT_EVIDENCE_INCOMPLETE` [코드 읽기 — 스크립트는 첫 시도 사유만 찍음]) | P104 ① · ③ |
| records `wrong_site` · `conflict` · `reason` | FAIL (det) | TECH_TOOL `…:R2_RETURN_RECORD_AT_CORE_KEY` · `…:RETURN_RECORD_DUPLICATE` · `NONFINITE_RECORD_INVALID` | P104 ① · ② |
| records `finite load but NaN W` · `W_half` · `W_double` | FAIL (det) | TECH_TOOL `OBSERVER_DUPLICATE_FIELD:W` · `:W_half` · `:W_double` | P105 ① |
| records `max -1.0` · `max 1.0` | OK · `3B0_R3_PASS` + 공개 줄 `published {"count": 1, "maximum": -1.0 / 1.0, …}` | TECH_TOOL `CROSSCHECK:positive_rows_consistent:ROW_MAX_ROW_MISMATCH` · 공개 줄 없음 (출력 26 → 24 줄) | P105 ② |
| records `max nan` | FAIL (det) | TECH_TOOL `…:OBSERVER_RECORD_KIND_IMPOSSIBLE` + `ROW_MAX_ROW_MISMATCH` | P103 ③ · P105 ② |
| records 그대로 (대조) | `K_before=+inf w=-inf cum_D_c=inf` · `in step` · `correct_site` · `cpu_model=SYNTH_CPU` = FAIL (det) · `max None` = PASS · `K_before=nan w=nan cum_D_c=finite` · `cpu_model=None` = TECH_TOOL | 같음 | 정직한 반복은 여전히 결정적 FAIL |
| sums `explicit finite` | FAIL (det) | TECH_TOOL `…:W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` | P103 ② |
| sums `F3` · `F4 with row` | FAIL (det) | TECH_TOOL `STORED_VALUES_CONTRADICT:SUM_POS_BLADE_NULL_MISMATCH` | E ① |
| sums `F4` · `F5` (줄 없음) | TECH_TOOL `CROSSCHECK:positive_rows_consistent:ROW_TOTAL` | TECH_TOOL (같은 사유 + `…:SUM_POS_BLADE_NULL_MISMATCH`) | E ① |
| sums `F5 with row` | FAIL (det) | TECH_TOOL `…:SUM_POS_BLADE_NULL_MISMATCH` + `LA_A_PARTIAL_NONFINITE_BUT_SUM_FINITE:sum_pos_blade` | E ① · ② |
| sums `F6` (`cum_D_c` 만) | FAIL (det) | 같음 | 범위 밖 (Codex Q4) |
| signals `pre with late record` · `bad step` · `bad phase` · `late post` · `missing` · `negative` · `malformed core` · `repeat` · `ordering` | TECH_RESOURCE · `RERUN_ONCE` | TECH_TOOL · `FIX_TOOL_NEW_PIN` | P201 (§2) |
| signals `genuine pre shape` · `before increment` · `matching prefix` | TECH_RESOURCE | 같음 | 정직한 끊김 |
| signals `broken chain` · `earlier` | TECH_TOOL | 같음 | — |
| signals `cut2` · `cut3` | `I_pinch` 138.88888888888889 · `ValueError` (`lens` [2, 1] · [3, 2]) | 69.44444444444444 · 138.88888888888889 (= `paired` · `lens` 그대로) | FX-P301 |
| cuts_adapted 정직점 (Codex 표의 다섯 점 = L1004 · L1005 / L1006 (한 점) · L1011 · L1056 · L1071 · 줄 번호 = v2.3) · L1064 호출 2 | TECH_RESOURCE · `RERUN_ONCE` | 같음 (호출 · 보조 · PINCH 칸도 Codex 표와 같음: 2 · 4 · 2 / 2 · 5 · 2 / 2 · 5 · 2 / 3 · 5 · 2 / 3 · 6 · 2 / 3 · 6 · 3 · L1064 호출 2 = 2 · 4 · 2) | 정직점 거짓 거부 없음 |
| cuts_adapted 신호 L1064 (호출 3) | 보고 `ValueError` → TECH_TOOL (PRE_STEP) | TECH_RESOURCE · `RERUN_ONCE` (IN_STEP · 3 · 6 · PINCH 3) | FX-P301 |
| cuts_adapted `MemoryError` L1056 | TECH_TOOL `CROSSCHECK:calls_by_phase_match_expected` · `CROSSCHECK:blade_steps_match_r2_diag` | TECH_RESOURCE · `RERUN_ONCE` (사유 없음) | RC-P301 |
| cuts_adapted `MemoryError` L1064 | 보고 `ValueError` → TECH_TOOL | TECH_RESOURCE · `RERUN_ONCE` | RC-P301 · FX-P301 |
| cuts_adapted `guard` | `blocked` 0 | 같음 | — |
| edges_adapted (`adjacent_disk` · L4188 · L4208 · `pinch1`) | 실제 false · FAIL · FAIL · TECH_TOOL / 변이 true · LAUNCH_OK · LAUNCH_OK · TECH_ARM | 같음 | 묶음 1 줄 그대로 · 변이는 이제 시험이 잡음 (§6) |

- records 의 `verify_rc` 칸 = 시험 도우미 `_v21_suite` 의 `--verify-out` 종료 코드다 — 첫 시도가 TECH_TOOL 인 줄은 v2.4-b1 에서도 2 (`K_before=nan w=nan cum_D_c=finite`) 였다 · 첫 TECH_ARM → 끝 TECH_TOOL 줄은 0.
- 위 v2.4 열은 적색 기록 §4 (시험 먼저 단계에서 고정한 기대) 와 줄마다 같다 — 다른 점 하나: sums `F4` · `F5` 의 "그대로" 는 부류 · 동작이 그대로이고 사유에 `SUM_POS_BLADE_NULL_MISMATCH` 가 하나 더해졌다.

바뀐 줄 인용 (글자 그대로 · `-` = v2.4-b1 · `+` = v2.4 · 전부 = `b2_evidence/codex_rerun/diff_b1_v24.txt`):

```
records      -K_before=+inf w=-inf cum_D_c=finite {"det": true, "final": "FAIL", "first": "TECH_ARM", "gates": true, "reasons": [], "verdict": "3B0_R3_HOLD", "verified": true, "verify_rc": 0}
records      +K_before=+inf w=-inf cum_D_c=finite {"det": false, "final": "TECH_TOOL", "first": "TECH_TOOL", "gates": false, "reasons": ["NONFINITE_RECORD_CONTRADICTS_RECEIPT:W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE"], "verdict": "3B0_R3_TECH_HOLD", "verified": true, "verify_rc": 2}
records      -max 1.0 {"det": false, "final": "OK", "first": "OK", "gates": true, "reasons": [], "verdict": "3B0_R3_PASS", "verified": true, "verify_rc": 0}
records      -published {"count": 1, "maximum": 1.0, "total": 1.6905358295497317e-22}
records      +max 1.0 {"det": false, "final": "TECH_TOOL", "first": "TECH_TOOL", "gates": false, "reasons": ["CROSSCHECK:positive_rows_consistent:ROW_MAX_ROW_MISMATCH"], "verdict": "3B0_R3_TECH_HOLD", "verified": true, "verify_rc": 2}
sums         -F5 with row {"det": true, "final": "FAIL", "first": "TECH_ARM", "gates": true, "reasons": [], "verdict": "3B0_R3_HOLD", "verified": true, "verify_rc": 0}
sums         +F5 with row {"det": false, "final": "TECH_TOOL", "first": "TECH_TOOL", "gates": false, "reasons": ["STORED_VALUES_CONTRADICT:SUM_POS_BLADE_NULL_MISMATCH", "LA_A_PARTIAL_NONFINITE_BUT_SUM_FINITE:sum_pos_blade"], "verdict": "3B0_R3_TECH_HOLD", "verified": true, "verify_rc": 2}
signals      -bad step {"action": "RERUN_ONCE", "calls": 61645, "cls": "TECH_RESOURCE", "fields": ["j_bt"], "step": 61644, "timing": "IN_STEP"}
signals      +bad step {"action": "FIX_TOOL_NEW_PIN", "calls": 61645, "cls": "TECH_TOOL", "fields": ["j_bt"], "step": 61644, "timing": "IN_STEP"}
signals      -cut3 {"I_pinch": "ValueError", "lens": [3, 2], "paired": 138.88888888888889}
signals      +cut3 {"I_pinch": 138.88888888888889, "lens": [3, 2], "paired": 138.88888888888889}
cuts_adapted -MemoryError {"action": "FIX_TOOL_NEW_PIN", "calls": 5, "cls": "TECH_TOOL", "core": true, "extra": 10, "k": 3, "line": 1056, "ph": null, "ph_calls": {"PINCH": 4}, "steps": null, "timing": null, "tool": ["CROSSCHECK:calls_by_phase_match_expected", "CROSSCHECK:blade_steps_match_r2_diag"]}
cuts_adapted +MemoryError {"action": "RERUN_ONCE", "calls": 5, "cls": "TECH_RESOURCE", "core": true, "extra": 10, "k": 3, "line": 1056, "ph": null, "ph_calls": {"PINCH": 4}, "steps": null, "timing": null, "tool": []}
```

## 4. 바꾼 옛 시험 기대 · 고치며 더한 시험 · 적색

### 4-1 바꾼 옛 기대 (모두 `59b26291f` · 그 밖의 옛 기대는 하나도 바꾸지 않음)

| 시험 · 하위 | v2.3 · 묶음 1 기대 | v2.4 기대 | 이유 (결정) |
|---|---|---|---|
| test_79 대조 `H7` | `W_b` +inf · `w_blade` −inf · 유한 원장 (cum_D_c 유한) = TECH_ARM | 그 걸음이 남기는 원장 (`cum_w_b` · `max_w_b` · `cum_D_c` +inf) 과 함께 = TECH_ARM | P103 ② — 커널은 `cum_D_c += -w_proj` 로 비유한을 남긴다 (Codex Q6 · 계획 §2 B) |
| test_79 새 음성 `v2.3 H7 form` | (없음) | 유한 `cum_D_c` 옆 = TECH_TOOL `W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` | P103 ② |
| test_81 대조 (센 관측기 `MemoryError`) | ULP 기록 종류 `nan` | `+inf` (ULP 비가 가질 수 있는 유일한 비유한) | P103 ③ |
| test_87 `H7` | 유한 원장 | 다시 지은 원장 | P103 ② |
| test_89 잘림 목록 (S3 · S4 · S5 · `K_before` · `w_blade` · `KeyboardInterrupt` · ULP) | 시험이 만든 PRE_STEP 신호 자리 | 팔 실행기가 매기는 IN_STEP 자리 (`steps_done` = 호출 수 · 그 걸음의 상 · 단계 걸음) · ULP 종류 `+inf` | R3R3-P201 — PRE_STEP 은 면제할 호출이 없다 |
| test_89 `a report without real_projection_calls` | 잘림 = TECH_RESOURCE (기록 마지막 걸음) | 남김 = TECH_TOOL | R3R3-P201 — 기록 목록에서 고르지 않음 |
| test_89 새 `a PRE_STEP signal` | (v2.3 = 잘림 S3 꼴) | TECH_TOOL | R3R3-P201 |
| test_89 남김 나머지 · 마지막 하위 (코어 결과 옆 신호) | PRE_STEP 신호 | IN_STEP 신호 · 자동 기록 = 팔 실행기 쓰기 꼴 | R3R3-P201 · P104 |
| test_90 | 시험의 PRE_STEP 자리 = [] | IN_STEP 자리 (`steps_done` 2 · PINCH 2) = [] | R3R3-P201 |
| test_91 | 기본 PRE_STEP 신호 | IN_STEP 신호 (RELEASE 5) | R3R3-P201 |
| test_94 M15 | PINCH `max_jbn` NaN 기록 = [] | `+inf` = [] · NaN = `OBSERVER_RECORD_KIND_IMPOSSIBLE` | P103 ③ |
| test_37 (재생) `full` 열쇠 | BLAS 판 `"0.3.23"` | `["0", "3", "23"]` | P104 ③ (`_key_complete` = `--check` 열쇠 규칙) |

시험 도우미 (값 아님 · 꼴): `make_obs` = 관측기 ULP 식 · `make_receipt` 자동 기록 = 팔 실행기 쓰기 꼴 (`_auto_records` · 관측기 보고 기록의 사유 = 생산자와 같은 `NONFINITE_OBSERVER` — 옛 L307 은 사유 없이 `nonfinite_walk(obs, site="observer")`) · `_v23_exc_receipt` = `calls` 개 호출의 정직한 계수 (KE 읽기 2n · 상별 호출 수).  묶음 1 도구에서 이 도우미 변경으로 깨진 옛 시험 0 (적색 기록 §3).

### 4-2 고치며 더한 시험 (`a8718938d` · 시험만)

- test_109: 잘린 자리의 native int (단계 걸음 `3.0` · `True` = 면제 없음) · 잘린 최대 셋 (그 상의 첫 최대 = 면제 없음 · 단계 걸음 다름 · v2.3 꼴 = 다른 상의 `max_at_step` = n).
- test_115 (새): 자리 확인 on_step 실패가 자기 호출을 설명 — `_blade_diag_match` 일곱 (모자람 k 까지 · k 넘음 · 최대 j · 관측기 최대 > 커널 · 안 들어간 상 · KE 읽기 실패는 셈 안 함 · …) + 부류 셋.
- 묶음 1 도구에서 새 하위 20 중 14 실패 (test_109 = 실패 3 · 오류 1 · test_115 = 실패 3 · 오류 7) — `b2_evidence/checks/light_suites.txt` 의 T 줄.

### 4-3 적색 (요약 · 전문 = [`tests_first_red_b2_20261221.md`](tests_first_red_b2_20261221.md))

시험 먼저 (`59b26291f`) 를 묶음 1 도구로: **115 개 돌림 · 건너뜀 1 · 실패 시험 함수 12 (새 8 + 바꾼 옛 4) · 하위 실패 96 · 하위 오류 3** · 97.434 s.  test_114 는 묶음 1 도구에서 통과 (G 는 코드가 맞고 시험이 없었다).  고치는 동안 (`a8718938d` 시험 · 사본): 묶음 1 도구 = 실패 102 · 오류 11 → B (`b6372caf4`) = 실패 43 · 오류 11 (B 의 시험 통과) → B + C (`15c4e0a93`) = 실패 7 (test_110 원천별 버림 칸 1 · test_113 6 = E 만) → `d72e5a2d6` = OK.

## 5. 확인 (이 컨테이너 12-21 · Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · 수치 스레드 1 · `python3 -B`)

### 5-1 가벼운 묶음 (`S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3`)

| 상태 | 결과 |
|---|---|
| `d72e5a2d6` (작업 트리) 보통 · threadpoolctl 숨김 (PYTHONPATH 대역) · 숨김 (system site-packages 없는 venv) | 116 OK (건너뜀 1) · 106.224 s · 117.358 s · 111.418 s |
| **`3ab341c85` (작업 트리 · 마지막)** 보통 · 대역 · venv | **116 OK (건너뜀 1)** · 109.288 s (벽시계 109.8) · 115.860 s (116.5) · 121.486 s (122.1) · 뒤에 남은 `__pycache__` 0 · 작업 트리 깨끗 |
| 묶음 1 기록 (같은 묶음 · `b1_evidence/checks/light_suites.txt`) | 106 OK · 100.653 s · 101.929 s · 98.638 s |

숨김 두 길 = 묶음 1 의 방법 (대역 = `threadpoolctl.py` 가 `ImportError` 를 냄 · 자식 프로세스도 물려받음 · venv = threadpoolctl 없는 NumPy).

### 5-2 `--plan` · `--check` (사본 루트 · `b2_evidence/checks/plan_check.txt`)

| 출력 | v2.4 (`d72e5a2d6` · `3ab341c85` 사본 — 네 파일 cmp 같음) | 묶음 1 기록 |
|---|---|---|
| `--plan` | rc 0 · 3,067 B · sha256 `de21184edebca0b532ed352890885cc3b4633bc778eb0e48726315c6ea64899a` | 같음 |
| `--check` (완전 열쇠) | rc 0 · 3,437 B · `54ef8bb34eb92d02a271d5a98a61fe0e730c846b3d0ef721278e67f814b6b342` · `CHECK_R3_OK` · `env_key_complete` true | 같음 |
| `--check` 대역 · venv | 둘 다 rc 2 · 3,480 B · `4c4f51ac1e61a835001366c20c950cb087f51cee5f7a8af6cbb37753c75a17e5` · `CHECK_R3_STOP_ENV_KEY` · 오류 `["ENV_KEY_INCOMPLETE:blas_core"]` | 같음 |

완전 열쇠 `--check` JSON 은 이 기계의 CPU 모델 · BLAS 코어를 담으므로 바이트 같음 = 같은 기록 기계 칸 (묶음 1 의 12-20 기록과 같은 기계 칸이다).

### 5-3 무거운 시험 (도구의 `report` 를 바꿨으므로 · 작업 트리 `d72e5a2d6` · 도구 바이트 = 마지막과 같음)

- test_39 (`S3R3_SKIP_HEAVY` 없이 · 18 · 24 · 36 · 48c × 200 걸음 감싸개 비트 같음): **1 개 OK · 265.981 s** (벽시계 266.6) · `b2_evidence/checks/heavy_test39.txt`.
- 동결 r2 회귀 `python3 -B -m unittest scripts.test_coating_mpm_stage3b_r2`: 이 컨테이너에는 `USER` 환경 변수가 없어 처음엔 **11 개 중 실패 5** (test_06 · 08 · 09 · 10 · 11 · 79.147 s) — 동결 r2 실행기 `docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh` L233 · L249 가 `set -u` 아래 `$USER` 를 읽어 `USER: unbound variable` 로 멈춘다 (r3 실행기는 L41 `${USER:-$(id -un)}`).  `USER=tester` 로 다시: **11 개 OK · 127.202 s**.  r2 파일은 이 가지에서 바뀌지 않았다 (묶음 1 → v2.4 바뀐 파일 다섯 = 도구 · 시험 · 실행기 · 블록 · 적색 기록) — 환경 쪽 발견이다 [r2 실행기의 그 줄 = 파일 읽기 · 원인 단정은 출력 두 줄까지].  `b2_evidence/checks/heavy_r2.txt` · `heavy_r2_user.txt`.

### 5-4 동결 17 · 함수 대조 · 작업 트리

- 동결 17 (목록 = v2.3 검증의 `frozen17.txt` · 등록 초안 포함): HEAD `3ab341c85` 의 git blob = `7aa3fb519` 의 blob · **17 / 17 SAME** (`b2_evidence/checks/frozen17.txt` · 스크립트 `frozen17.sh`).  생성기 `0899f7bc…` · 등록 초안 `e75a0ef7…` 무변경.
- 함수 대조 (AST · git 객체만 읽음 · `b2_evidence/checks/fn_compare.txt` · 스크립트 `fn_compare_b2.py`): `51ca7f43f` → `3ab341c85` = 같음 314 · 바뀜 21 · 더함 17 · 지움 0.  커밋별: B 바뀜 7 · 더함 13 / C 바뀜 9 · 더함 3 / E 바뀜 10 · 더함 1 / `d72e5a2d6` → `3ab341c85` 바뀜 0.  **묶음 1 의 함수** (`env_change_eligibility` · `_resolve_pin_block` · `resolve_suite` · `resolve_arm` · `summary_run_field_problems` · `cmd_check` · `env_key_problems` · `env_key_wellformed` · `read_probe` · `replay_compare` · `make_summary` · `_finish`) **AST 같음**.
- 작업 트리: 커밋 뒤 깨끗 · `__pycache__` 0 (러너 시험의 `-I` 자식이 만드는 것은 돌릴 때마다 지움).

## 6. 겨눈 변이 (작은 하네스 · 리포 밖 사본)

하네스 = `b2_evidence/mutants/mut_b2.py` (묶음 1 의 `mut_b1.py` 와 같은 틀 — 리포의 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` 의 사본 복사 · 블록 생성 도우미를 씀 · 바꿀 글은 도구에 정확히 한 번 · 변이마다 사본의 생성기로 핀을 다시 쓰고 · 끝나면 바이트 그대로 되돌림).  1 단 = 묶음 2 시험 묶음 (새 test_106 – test_115 + 기대를 바꾼 옛 test_37 · 79 · 81 · 87 · 89 · 90 · 91 · 94 · 18 개) · 2 단 = 가벼운 묶음 전체 (1 단 생존 · 그리고 Codex L1407 · L2306 · L2223 와 재확인 M55 · M56 · M57 은 Codex · 재확인처럼 처음부터 전체).  요약기 `summ.py`.

| 회차 | 대상 | 결과 |
|---|---|---|
| 1 (12-21 · `d72e5a2d6` 의 시험 · 1,796 s) | 변이 91 · 기준 = 18 개 OK | **83 / 91** 잡힘 · 생존 여덟: B03 (종류를 면제 뒤에 읽음) · B08 (ULP 잎 NaN 받음) · C03 (`steps_done` ≠ 호출 받음) · E07 · E08 · E09 (첫 버림 대신 마지막) = 시험 입력이 없었다 · M56 · M57 = 같은 뜻 변이 (아래) |
| 2 (12-21 · `3ab341c85` 의 시험) | 생존 여섯 | B03 · B08 먼저 (2 / 2) → 여섯 모두 **6 / 6** — test_109 (B03 · C03) · test_106 (B08 · `k_before_at_max` 1.0 인 ULP 종류 반복) · test_113 (E07 – E09 · 원천마다 버림 둘) |
| **마지막 (12-21 · HEAD `3ab341c85` · 작업 트리를 사본에 복사 · 1,175 s)** | 변이 91 · 기준 = 18 개 OK | **89 / 91** 잡힘 · 생존 = M56 · M57 (같은 뜻 · 아래) 둘뿐 · 사본의 도구 · 실행기 · 블록이 끝난 뒤 HEAD 바이트로 돌아옴 (sha256 대조) |

같은 뜻 (잡히면 안 되는) 생존 둘: **M56** (PRE_STEP 신호에서 면제를 끔) — v2.4 는 IN_STEP 만 면제하므로 같은 뜻 · **M57** (주석 한 줄 · 중립 대조).

Codex · 재확인 변이 (전체 묶음): **G1407** (이웃 원판 인자를 파생으로) · **G2306** (PINCH 첫 걸음을 `I_pinch` 대조에서 뺌) = test_114 · **G2223a** (IN_STEP 면제 끔 = M55 를 같은 줄에) · **M55** = 둘 다 test_109 · 110 · 89 · 90 · 91 (각각 하위 실패 19) · **G2223b** (코어 있음 검사 없앰) = test_109 · 89 · **G2223c** (`KeyboardInterrupt` 면제 끔) = test_89 (마지막 회차의 잡은 시험 = `results_final.jsonl` · `summary_final.txt`).  v2.3 에서 Codex L1407 · L2306 · L2223 (IN_STEP 면제 끔) 은 가벼운 묶음 전체를 통과했고 (Codex 증거 `surv1407.out` · `surv2306.out` · `surv2223.out` 첫 줄 = rc 0) 재확인 M55 는 동작상 살아남았다 (재확인 보고 L103) · Codex 의 L2223 둘째 (코어 있음 검사 없앰 = G2223b) 는 v2.3 에서도 하나가 잡았다 (`surv2223.out` 둘째 줄 rc 1) · G2223c 는 이 기록이 더한 것.  M56 은 v2.3 에서 test_89 · 90 · 91 이 잡았다 (재확인 보고 L104) — v2.4 는 PRE_STEP 에 면제가 없어 같은 뜻이 되었다 (그 시험들의 신호가 IN_STEP 으로 바뀐 것 = §4-1).

변이 목록 (묶음 · 잡은 시험 · 자세히 = `summary_final.txt`): B01 – B08 종류 (NaN j 옆 W_b · NaN 피연산자 옆 ±inf w · 면제 뒤 읽기 · −inf w 옆 유한 cum_D_c · 관측기 종류 넷) = test_106 · 109 · 79 · 94 · B09 `_key_complete` v2.3 = test_107 · B10 – B30 신원 (자리 · 사유 · 걸음 자리 0 / bool / 실수 · 시점 · 줄 · IN_STEP 단계 걸음 · `steps_done` −1 · 중복 · 차례 · `steps_done` 뒤 · 관측기 잎 둘 · 반환 둘 · r2 앞 · 키 자리 둘 · IN_STEP 반환 · 호출 > `steps_done` · 분류기가 신원을 안 읽음 · `R2_OWN_TOP_KEYS` 하나 뺌) = test_107 (+109) · B31 – B34 쌍둥이 · B35 – B42 줄 최대 = test_108 · C01 – C14 면제 조건 (시점 · `steps_done` 꼴 · 호출 · 자리 · 단계 걸음 꼴 · KE 2n / 2n−1 · 상별 수 · 잃은 호출 설명 · 넘침 · 모르는 상 · 앞부분 규칙 · 형식 틀린 코어 · v2.3 대체) = test_109 (+110 · 89) · C15 – C17 잘린 최대 = test_109 · C18 – C30 잃은 호출 = test_115 · 111 (+109) · C31 PINCH 두 목록 = test_111 · 112 · C32 `locate_step` 실수 / bool = test_109 · E01 – E06 저장 합 · L-A · 원천별 칸 = test_113 (+79 · 110) · E07 – E09 첫 버림 = test_113.

## 7. README 에서 '대체됨' 표지를 붙일 문장 (문서 단계 몫 · 줄 = 지금 README `docs/reviews/coating_stage3b0_r3_run_20261216/README.md` 641 줄)

| 줄 · 절 | 지금 문장 (요지) | v2.4 |
|---|---|---|
| L348 · §13-6 2 | `R3PA-P304` **(고치지 않음)** — 영수증 `nonfinite_dropped` 에 관측기 · 정제 기록기의 버린 수가 안 더해짐 | 원천별 버림 수 + 첫 버림 자리 **기록** (`nonfinite_dropped_by_source` · 판정 무변경 · `nonfinite_dropped` 와 5,000 자르기 그대로) — 한계 자체 (코어 반환 기록이 먼저 밀려남) 는 남음 |
| L474 · §14-5 1 | N3 **(고치지 않음)**: `on_step` 첫머리 MemoryError = TECH-도구 | 고침 (`R3RC-P301` · `R3PA-P201`) — 자리 확인 on_step 실패는 자기 호출을 설명 → TECH-자원 |
| L479 · §14-5 6 | (가) 기록 종류의 맞물림은 보지 않음 · (다) `w_blade` −inf ⇒ 커널 `cum_D_c` null 은 대조하지 않음 | (가) 종류를 읽음 (`step_kind_problems`) · (다) `W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` · (나) 는 그대로 |
| L484 · §14-5 8 | "[추론] 정직한 관측기가 B1–B4 꼴을 낼 수 없다" | 신호 아래서 틀림 (L485 정정 · 이미 §15) — 그리고 아래 L485 끝 문장도 |
| L485 · §14-5 8 정정 | 끝 문장 "위 문장은 관측기 오류 (센 오류 · 자리 기록) 와 끝난 호출에는 맞다" | 자리 확인 on_step 실패는 자기 호출을 상 호출 수 · 양의 j 수 · 최대 j · PINCH / DWELL 표본 앞에서 멈출 수 있다 — v2.3 TECH-도구 (`CROSSCHECK`) → v2.4 TECH-자원 |
| L533 · §15-1 `R3R2-P201` 행 | 잘린 걸음 = `real_projection_calls` (없거나 형이 틀리면 걸음 기록의 가장 큰 걸음) · 예외 형 + 코어 결과 없음만 | 대체 제거 · IN_STEP · `steps_done` · 자리 · KE 2n · 상별 수에 묶임 (§2) |
| L539 · §15-1 결정 2 | 기록 종류 (`nan` · `±inf`) 는 보지 않음 | 면제 전에 종류를 읽음 |
| L540 · §15-1 결정 3 | 수가 없을 때만 가장 큰 기록 걸음 (U06 · U07) | 제거 — 수가 없으면 면제 없음 |
| L541 · §15-1 결정 4 | 잘린 최대 = `max_at_step` 이 잘린 걸음 | + `max_at_phase_step` = 잘린 자리 · 자기 상 · `n_w_blade_positive` ≥ 2 |
| L542 · §15-1 결정 5 | 영수증의 예외 형만 봄 | + IN_STEP 자리 결속 (실행 기록의 원인 `SIGNAL` 은 여전히 조건 아님) |
| L590 · §15-4 U05 – U07 행 | 잘린 걸음 고르기 (호출 수 우선 · 없을 때 가장 큰 기록 걸음) | 이력 표지 (U06 · U07 의 대체는 없어짐 · test_89 의 그 하위는 TECH-도구 기대로 바뀜 · §4-1) |
| L602 · §15-5 1 | `R3R2-P203` **(고치지 않음)** · (가) F3 · (나) F4 / F5 · Codex 질문 (2) "버린 수를 보고에 넣는 길" | (가) · (나) = 관측기 오류 없으면 TECH-도구 (E) · (다) 외톨이 `w_blade` NaN + null 합 (B6) 은 그대로 (`R3R2-P203` 나머지) · 질문 (2) = 영수증에 기록만 |
| L603 · §15-5 2 | 핀치 목록 끊김 **(고치지 않음 · 범위 밖)** | 고침 (`R3FX-P301` · 쌍) — `report()` 가 `try` 밖인 것은 그대로 |
| L604 · §15-5 3 | (가) 예외 형 + 코어 결과 없음 · (나) 기록 종류는 보지 않음 (외톨이 `w_blade` NaN 도 면제) · (다) **끊긴 때는 확인하지 않는다** | (가) + IN_STEP 결속 · (나) 종류는 면제 전에 읽음 · 단 잘린 걸음의 외톨이 `w_blade` NaN 은 여전히 면제 (`R3R2-P203` 나머지) · (다) `steps_done` = 호출 + KE 2n 을 읽으므로 다음 호출의 `K_before` 읽기 · 투영 · POST_LOOP 의 신호는 끝난 호출을 면제하지 않음 (Codex 정직점 다섯은 기록이 없어 TECH-자원 그대로) |
| L608 · §15-5 7 | "N3 (`on_step` 첫머리 MemoryError = TECH-도구) … 그대로" | N3 고침 |

## 8. 생각하지 못했던 것 · 맡긴 쪽이 볼 것

- **잃은 표본의 창 하중 null** — 처음 구현은 PINCH 표본을 잃은 셈에도 비유한 값 규칙 (null 이면 기록 필요) 을 써서 test_111 의 MemoryError 사례가 `LOAD_FIELD_INVALID:P_bar_W*` 로 거짓 거부됐다 (표본이 창을 덮지 못하면 창 하중은 정상적으로 null).  비유한 원인에만 값 규칙을 쓰도록 고침 (§1 구현 결정).
- **동결 r2 회귀의 `USER`** (§5-3) — 계산 서버에서는 보통 있지만 컨테이너 · `env -i` 실행에서는 r2 실행기가 멈춘다.  r3 실행기는 대비돼 있다.  [미확인] 계산 서버 쪽.
- **1 회차 변이 생존 여섯 = 시험 입력 공백** (B03 · B08 · C03 · E07 · E08 · E09) — 도구 코드는 맞았다 (2 회차 6 / 6 · `3ab341c85`).
- **plain `cuts.py` 의 줄 옮김** — v2.4 에서 `cuts` 의 L1011 줄은 다른 줄이라 신호가 닿지 않는다 (FAIL `core` true · 판정 경로 변화 아님).  묶음 1 과 같은 이유로 `cuts_adapted` 가 비교다.
- **재확인의 L2225 (v2.3 대체) 변이** — v2.4 에서 그 대체 코드가 없어져 같은 글로 겨눌 수 없다 · 대신 C14 (대체를 되살림) 가 잡힌다.
- **도구 밖 알림** — 기다리는 동안 한 번 `[agent-proxy]` 알림 (외부 패키지 호스트 403 거부) 이 보였다 · 내 명령이 낸 접속이 아니다 [출처 미확인].

## 9. 알려진 한계 · [미확인]

- **잘린 걸음의 외톨이 `w_blade` NaN** (위쪽 기록 없음 · null 합) 은 여전히 면제된다 — 종류 규칙은 NaN 피연산자 기록이 있을 때만 걸린다 (`R3R2-P203` 나머지 · P2).
- **쌍둥이 칸**: 창 덩어리 (`pinch_window`) 없는 보고는 대조 안 함 · 둘 다 null 의 종류 비교는 `nonfinite_dropped` 0 일 때만.
- **줄 최대**: 비유한 상 · 읽지 않는 줄 (`unread`) · 버림 수가 형식 틀림이면 건너뜀 · 자리 확인 실패로 잃은 상은 '남은 줄 모두 이상' 만 보고 위치는 보지 않는다.
- **저장 합**: 관측기 오류 · 자리 확인 실패가 있으면 건너뜀 · 종류 비교는 두 쪽 기록이 다 있을 때만.
- **자리 확인 실패가 잘린 걸음에 있으면** TECH-자원 (설계대로 · 실패는 그 호출의 무엇이든 멈출 수 있다).
- **신호가 상 준비 줄 (걸음 루프 밖) 이나 모든 원판이 빠진 뒤에 오면** 자리가 묶이지 않아 면제 없음 — 기록이 없으면 TECH-자원 그대로 · 끝난 호출의 결함 기록은 규칙대로 읽힌다 [코드 읽기].
- **PRE_STEP 영수증인데 호출 > 0** 은 호출 수와 대조하지 않는다 (걸음 기록이 있으면 사슬 규칙이 잡는다) [코드 읽기].
- **영수증 스키마 이름 무변경** — 새 칸 유무를 스키마로 가를 수 없다 (판정은 그 칸을 읽지 않음).
- `report()` 의 창 계산이 `try` 밖인 것은 그대로 (쌍으로 바꿔 두 목록 길이 어긋남은 없어짐).
- [미확인] 실제 OS 신호 도착 (모든 신호 = 같은 프로세스 안) · 계산 서버의 threadpoolctl · `USER` · s404 적분 · 등록 팔 런.

## 10. 증거 파일 (`b2_evidence/` · 작은 글 파일만 · 절대 경로 없음 = `<scratch>`)

- `b2_evidence/checks/`: `plan_check.txt` · `light_suites.txt` · `frozen17.txt` + `frozen17.sh` · `fn_compare.txt` + `fn_compare_b2.py` · `waiver_boundary.txt` + `waiver_boundary.py` · `heavy_test39.txt` · `heavy_r2.txt` (`USER` 없음) · `heavy_r2_user.txt`.
- `b2_evidence/codex_rerun/`: `diff_b1_v24.txt` (실행 요약 · 출력 같음 / 다름 · v2.4-b1 → v2.4 줄 차이 전부) · `b2_evidence/codex_rerun/v24/*.out` (+ `b2_evidence/codex_rerun/v24/edges.err` · `b2_evidence/codex_rerun/v24/_runs.txt`) · `make_codex_diff.py` · `run_codex.sh`.  v2.3 · v2.4-b1 출력은 묶음 1 증거 (`b1_evidence/codex_rerun/v23/` · `v24/`) 와 바이트 같아 다시 넣지 않았다.
- `b2_evidence/mutants/`: `mut_b2.py` · `summ.py` · `results_round1.jsonl` · `results_round2_b03_b08.jsonl` · `results_round2.jsonl` · `results_final.jsonl` · `summary_final.txt`.

## 11. 지문 (v2.4-b1 `51ca7f43f` → v2.4 `3ab341c85`)

| 파일 | v2.4-b1 sha256 | v2.4 sha256 | 크기 |
|---|---|---|---|
| 도구 `scripts/coating_mpm_stage3b0_r3.py` | `f35ab0298a35e69ce859e3174fd0ac2d7c3a30fe87b69e85423404c5fc0a67cc` | `18dbea2e7f9ee3362ea265b13f87981c3a841f4c4c2c4661823d942bbc85e21f` | 4,822 → 5,207 줄 |
| 시험 `scripts/test_coating_mpm_stage3b0_r3.py` | `25187311db208cdeaf83bc9821b856e78fdba0f1e305243c32591650b95f132d` | `c1860e9a0fd6b102b06468027084d0e91da13abbd7e5e3bc718ef60b91523b73` | 6,110 → 7,194 줄 |
| 실행기 `r3_run.sh` | `8049cefda1256a8b9029a0de9109c84073c5eed1266a45ef558768b0e3096ea0` (md5 digest `5686cdb658aa88394cfa6f786d493ee2`) | `cfbca3fcc34cf61d75073f62e3cab969be21e4a74d205d81ffbf32c7d3584e1f` (md5 digest `a72d2c5a8df297bd9e1e1a34edf485bd`) | 815 줄 (핀 줄 하나) |
| 블록 `r3_block.txt` | `6e01f5808bf81565484c0350c31ff27a2f16f01c352914aeb41cc093afe5e72a` | `b3873df098ca759978ce9d00342ed6f6e580c2a6c7d3c944bf937bfa82c753bd` | 32,846 B → 32,846 B |
| 생성기 `scripts/make_coating_stage3b0_r3_block.py` | `0899f7bcb2d55c10ec965d4200e44d9a90f2998ba8950499bfc16031ebb955fe` | 같음 | — |
| 등록 초안 | `e75a0ef7306ec8a6aaafc5c7b96d23af5feb494959925a87ef2a9bfadeba0039` | 같음 | — |
