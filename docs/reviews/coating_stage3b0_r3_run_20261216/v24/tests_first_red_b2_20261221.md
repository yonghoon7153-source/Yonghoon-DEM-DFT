# 코팅 3B-0 r3 도구 v2.4 묶음 2 — 시험 먼저 적색 기록 (2026-12-21 · DEVELOPMENT_DATA_ONLY · 판정 아님)

- 근거: Codex v2.3 판정 (`docs/reviews/codex_review_coat3b0r3_tool_v23_20261217.md` · V23-P103 · P104 · P105 · R3R3-P201 · R3RC-P301 · R3FX-P301 · Q4) 과 재확인 (`docs/reviews/coating_stage3b0_r3_run_20261216/v23/recheck_20261217/REPORT.md` · M55) · 비준된 v2.4 계획 (`docs/reviews/coating_stage3b0_r3_tool_v24_plan_20261218.md` §2 B · C · E · G 의 기록 쪽 · 1저자 12-18 *"v2.4 권고대로"*).  묶음 1 몫 (A · D · F · H · G 의 L4188 · L4208) 은 건드리지 않았다.
- 이 기록은 **시험 파일만 바꾼 커밋** `311d70c5c` (도구 · 생성기 · 실행기 · 블록 · 등록 0 줄) 에서 묶음 1 도구로 새 시험을 돌린 결과다.  묶음 1 지문: 도구 sha256 `f35ab0298a35…c0a67cc` · 실행기 `8049cefda125…096ea0` · 블록 `6e01f5808bf8…e72a` · 생성기 `0899f7bcb2d5…b955fe` · 시험 (바꾸기 전) `25187311db20…5f132d` (6,110 줄) → 바꾼 뒤 `049cf74230e2…3020b` (7,031 줄 · +963 / −42).
- 환경: 이 컨테이너 Python 3.13.18 · NumPy 2.5.3 · threadpoolctl 3.8.0 · 서버 접속 0 · 실제 제출 0 · OS 신호 0 (신호 = 같은 프로세스 안의 `TerminationSignal` · 추적 훅).  MPM 적분 = 12 칸 · 씨앗 202 · PINCH 5 걸음 연기 시험만 (test_110 · test_111 · 등록 팔 아님 · s404 0).
- 돌린 자리: `git archive 51ca7f43f` 사본 (리포 밖) 에 이 커밋의 시험 파일만 넣음.

명령 (사본 루트 · 스레드 1):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3
```

결과: **115 개 돌림** = 묶음 1 의 106 + 새 9 (test_106 – test_114) · 건너뜀 1 (무거운 test_39) · **실패 시험 함수 12 개** (새 8 + 바꾼 옛 4) · 하위 실패 96 · 하위 오류 3 · 97.434 s (벽시계 98.0 s).  통과 = 옛 101 (+ 건너뜀 1) + 새 1 (test_114).

## 1. 새 시험 — 묶음 1 도구에서 실패한 이유

하위 수 = 그 함수의 하위 시험 (subTest) 가운데 실패 · 오류 / 전체.

| 시험 | 항목 | 하위 실패 | 묶음 1 실제 | 기대 (v2.4) |
|---|---|---:|---|---|
| test_106 | B · R3V23-P103 부호별 전파 (Codex records.py · sums.py `explicit finite`) | 13 / 23 | K_before +inf → w_blade −inf 옆 유한 cum_D_c (0.0 명시 포함) · v2.3 H7 꼴 = TECH_ARM → 두 번 결정적 FAIL · NaN 피연산자 옆 −inf / +inf (K NaN · w −inf · j_bt NaN · W_b +inf · W_b NaN · w −inf) = TECH_ARM · 관측기 기록 종류 일곱 (상 최대 w_blade · max_jbn NaN · 상 양의 합 · 관측 합 −inf · 비 NaN · 최대에서의 K_before +inf · W_b NaN) = [] (문제 없음) | TECH_TOOL `NONFINITE_RECORD_CONTRADICTS_RECEIPT:W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` · `…:STEP_CHAIN_KIND` · 관측기 종류 = `OBSERVER_RECORD_KIND_IMPOSSIBLE` · 두 번이어도 FAIL 아님 |
| test_107 | B · R3V23-P104 (재개방 R3T-P105 · P106 · R3PA-P101 · R3RC-P101 나머지 · Codex records.py) | 19 / 27 | wrong_site · conflict · reason (core 기록에 관측기 사유 · 관측기 기록에 반환 사유) · r2 자기 키를 core_return 에 · r2 기록이 core 기록 앞 · 관측기 잎 두 번 · 한 호출 기록 거꾸로 · 같은 칸 두 번 · 뒤 걸음이 앞 걸음보다 먼저 · IN_STEP 의 반환 기록 (Codex `in step core_return` · `r2_return`) · steps_done 뒤 걸음 기록 = 받아들임 → 두 번 결정적 FAIL · `in step −1` 두 번 = FAIL · `identity_complete` 가 걸음 기록의 반환 사유 · 단계 걸음 0 · True · 걸음 2.0 · 자리 `steps` · 반환 기록의 단계 걸음 · 걸음 칸 · 관측기 사유 · 자리 `other:a b` · 예외 timing `WHENEVER` · 줄 True · 0 · 단계 걸음 0 · steps_done −1 · 빈 상 이름을 완전으로 · `_key_complete` 가 cpu_model False / 0 · 목록 BLAS 코어 · 글자 BLAS 판 · 정수 BLAS 판 · `미기록` · 빈칸 · 덧칸 열쇠를 완전으로 · Codex cpu_model=False 두 번 = FAIL · `R2_OWN_TOP_KEYS` 없음 | TECH_TOOL `NONFINITE_RECORD_IDENTITY:<코드>` (`R2_RETURN_RECORD_AT_CORE_KEY` · `CORE_RETURN_RECORD_AT_R2_KEY` · `RETURN_RECORD_DUPLICATE` · `RETURN_RECORD_ORDER` · `OBSERVER_RECORD_DUPLICATE` · `STEP_RECORD_ORDER` · `STEP_RECORD_DUPLICATE` · `RETURN_RECORD_BEFORE_RETURN` · `STEP_RECORD_AFTER_STEPS_DONE` · `EXCEPTION_STEPS_DONE_BELOW_OBSERVER_CALLS`) · 사유 엇갈림 = `NONFINITE_RECORD_INVALID` · `in step −1` 첫 판 TECH_ARM · 두 번 = TECH_TOOL `REPEAT_EVIDENCE_INCOMPLETE` · cpu_model=False 두 번 = TECH_TOOL · `R2_OWN_TOP_KEYS` = 동결 r2 의 자기 키 23 개 (AST) |
| test_108 | B · R3V23-P105 쌍둥이 칸 · 양의 줄 최대 (Codex records.py) | 21 / 28 | `pinch_window.<W>.max_mean` NaN 옆 유한 `P_bar_<W>` (세 창) · 한 ulp 다름 · 한쪽만 기록 · 종류 다른 기록 = 결정적 FAIL 또는 OK · 양의 줄 하나에 최대 −1 / 1 / 한 ulp 위 = OK (PASS 에 최대 −1.0 · 1.0 공개) · 최대 NaN 두 번 = FAIL · 최대 위치 (max_at_step 8 · null) · 최대에서의 K_before · W_b · 질량 마디 · ULP 가 그 줄과 달라도 OK · 같은 w 두 줄에서 최대를 둘째로 옮겨도 OK · 줄 상한에서 잘린 뒤 버린 줄 최대가 남은 최대보다 크지 않아도 · 남은 줄 위치에 다른 값 · 잃은 줄의 상 최대가 남은 줄보다 작아도 받아들임 | TECH_TOOL `OBSERVER_DUPLICATE_FIELD:<W>` · `CROSSCHECK:positive_rows_consistent:ROW_MAX_ROW_MISMATCH` · `…:ROW_MAX_POSITION_MISMATCH` · 최대 −1 묶음 = TECH_HOLD (공개 값 없음) · 최대 NaN 두 번 FAIL 아님 |
| test_109 | C · R3R3-P201 (P1 · Codex signals.py) + R3RC-P301 넓힘 | 21 / 28 | PRE_STEP 늦은 기록 · bad step · bad phase · late post · calls 없음 · 음수 · 형식 틀린 코어 (`[]`) · repeat · ordering = 면제 (TECH_RESOURCE · RERUN_ONCE) · KE 읽기 2n−1 · 상별 호출 수 (RELEASE 4 · 앞 상 하나 모자람 · 뒤 상 호출 · 모르는 상 · 표 아님) · steps_done 실수 · 단계 걸음 6 · 자리 확인 실패가 설명하지 못하는 모자람 (PINCH 7 on_step 실패 옆 PINCH 둘 · RELEASE 하나 · K 읽기 실패 옆 PINCH 하나) = 면제 · `locate_step` 없음 | 면제 없음 = TECH_TOOL · FIX_TOOL_NEW_PIN (자리 확인 on_step 실패가 자기 상 호출 하나를 설명할 때만 면제 유지) |
| test_110 | C · M55 진짜 IN_STEP 신호 기록 (엔진 12 칸 연기 시험) | 6 / 6 | 본문 (TECH_RESOURCE · RERUN_ONCE) 은 통과 · 같은 영수증에 PRE_STEP · POST_LOOP · steps_done 2 · KE 5 번 · PINCH 2 호출을 넣어도 면제 = TECH_RESOURCE · 원천별 버림 칸 없음 | 다섯 꼴 = TECH_TOOL · 영수증 `nonfinite_dropped_by_source` = 원천 셋 (0 · 첫 버림 없음) |
| test_111 | C · Codex cuts.py 다섯 정직점 + R3FX-P301 + R3RC-P301 (엔진) | 3 / 10 | 정직점 다섯 (Codex 표 다섯 줄 · 줄 여섯) · L1064 (호출 2) = TECH_RESOURCE (통과) · L1064 (호출 3) 신호 = 보고 `ValueError` (오류) · on_step 안 MemoryError (`st["calls"] += 1` 앞) = TECH_TOOL `calls_by_phase_match_expected` · `blade_steps_match_r2_diag` · (`self.pinch_ps.append` 앞) = 보고 `ValueError` (오류) | 전부 TECH_RESOURCE (자리 확인 on_step 실패가 자기 호출 · 표본을 설명) |
| test_112 | C · R3FX-P301 PINCH 표본 쌍 (Codex signals.py cut1–3) | 2 / 3 | cut1 = 0.0 (통과) · cut2 = I_pinch 138.88888888888889 (dt 2 개 × 표본 1 개 방송) · cut3 = `ValueError` | 쌍 수 = k − 1 · I_pinch = 0.0 · 69.44444444444444 · 138.88888888888889 |
| test_113 | E · R3R2-P203 하위 꼴 (Codex Q4 · sums.py F3 · F4 · F5) | 6 / 11 | F3 · F4 줄 있음 · F5 줄 있음 = TECH_ARM → 두 번 결정적 FAIL · 두 합 null 에 종류 다른 기록 = TECH_ARM · `la_a_check` 가 null 부분 합 옆 유한 총합을 TECH_ARM 으로 · 원천별 버림 (관측기 첫 버림 · 정제기 첫 버림 · 영수증 상한 첫 버림) 칸 없음 | TECH_TOOL `STORED_VALUES_CONTRADICT:SUM_POS_BLADE_NULL_MISMATCH` · `…:SUM_POS_BLADE_KIND_MISMATCH` · `LA_A_PARTIAL_NONFINITE_BUT_SUM_FINITE:sum_pos_blade` · 영수증 `nonfinite_dropped_by_source` (기록만) |

## 2. 묶음 1 에서 이미 통과한 것 (정직한 대조 · 경계)

- test_114 (G · Codex edges.py L1407 · L2306 · 4 / 4 통과): `postloop_derived` = 메시지의 디스크 3 에서만 참 (이웃 4 · 2 = 거짓) · PINCH 첫 걸음의 j_bn 사슬 옆 유한 관측 I_pinch = TECH_TOOL `PINCH_IMPULSE_BUT_I_PINCH_FINITE`.  **v2.3 · 묶음 1 코드는 맞다** — 시험이 없어 두 돌연변이가 살아남았다.  이 시험은 돌연변이를 잡는 고정 시험이다 (돌연변이 확인 = 도구 커밋 뒤 기록).
- test_106 대조 10: 다시 지은 H7 (W_b +inf · w_blade −inf 와 그 걸음이 남기는 원장 cum_w_b · max_w_b · cum_D_c +inf) · K_before +inf → w −inf 옆 cum_D_c +inf · j_bt +inf (W_b · w NaN) · DWELL 1 j_bn −inf 사슬 = TECH_ARM → 두 번 결정적 FAIL · 관측기 기록 종류의 허용 꼴 (최대 · 양의 합 · 비 +inf · 최대에서의 K_before · W_b −inf · 관측 합 NaN) = 문제 없음.
- test_107 대조 8: correct_site · r2 키를 core 기록 뒤 r2_return 에 · 두 종류 키의 자동 기록 (팔 실행기 쓰기 꼴) · 차례로 된 두 걸음 사슬 = TECH_ARM → 결정적 FAIL · 기록 없는 IN_STEP 커널 예외 (Codex `in step`) = 두 번 FAIL · POST_LOOP 커널 예외의 반환 기록 · PRE_STEP 신호의 반환 기록 (코어가 추적 표지 전에 돌아온 경우 · r2 의 finally) = 신원 사유 없음 · Codex cpu_model=SYNTH_CPU 두 번 = 결정적 FAIL.
- test_108 대조 7: 쌍둥이 비트 같음 = OK · 두 쌍둥이 null 에 같은 종류 기록 = TECH_ARM → FAIL · 같은 w 두 줄의 최대 = 첫째 줄 · 줄 상한에서 버린 줄 최대 (5e-23 > 남은 줄 전부) · 남은 줄 위치의 그 줄 값 = OK · 잃은 줄의 상 최대 5e-23 ≥ 남은 줄 = TECH_RESOURCE · 진짜 관측기의 양의 줄 · 최대 (`row_problems` = []).
- test_109 대조 7: Codex genuine pre · before increment · matching prefix = TECH_RESOURCE · broken chain · earlier = TECH_TOOL · 자리 확인 on_step MemoryError (PINCH 7) 가 PINCH 하나 모자람을 설명 = TECH_RESOURCE · 잘린 걸음 자신이 자리 확인 on_step 실패 걸음 = TECH_RESOURCE (자리 확인 경로).
- test_110 본문 · test_111 정직점 다섯 + L1064 (호출 2) · test_112 cut1 · test_113 대조 다섯 (F6 · H3 = TECH_ARM → FAIL · K 읽기 실패 자리 확인 = TECH_RESOURCE · Codex F4 / F5 줄 없음 = TECH_TOOL 그대로).  `la_a_check` 의 두 부분 모두 null = TECH_ARM 은 같은 하위 시험의 첫 단언 (부분 하나 null = TECH_TOOL) 이 묶음 1 에서 실패해 돌지 않았다.

## 3. 바꾼 옛 시험 기대 (비준 결정별)

| 시험 · 하위 | v2.3 · 묶음 1 기대 | v2.4 기대 | 바꾼 결정 |
|---|---|---|---|
| test_79 대조 `H7` | W_b +inf · w_blade −inf · 유한 합 (cum_D_c 유한) = TECH_ARM | 그 걸음이 남기는 원장 (cum_w_b · max_w_b · cum_D_c +inf) 과 함께 = TECH_ARM | P103 (커널 cum_D_c −= w_proj) |
| test_79 새 나쁜 꼴 `v2.3 H7 form` | (없음 · v2.3 은 대조) | 유한 cum_D_c 옆 = TECH_TOOL `W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` | P103 |
| test_81 대조 `a counted observer MemoryError …` | ULP 기록 종류 nan | 종류 +inf (ULP 비가 가질 수 있는 유일한 비유한) | P103 관측기 종류 |
| test_87 `H7` | 유한 원장 | 다시 지은 원장 | P103 |
| test_89 잘림 목록 (S3 · S4 · S5 · K_before · w_blade · KeyboardInterrupt · ULP) | 시험이 만든 PRE_STEP 신호 자리 (코어 틀 없음) | 팔 실행기가 매기는 IN_STEP 자리 (`steps_done` = 호출 수 · 그 걸음의 상 · 단계 걸음) · ULP 기록 종류 +inf | R3R3-P201 |
| test_89 `a report without real_projection_calls …` | 잘림 (기록 마지막 걸음 = 잘린 호출) = TECH_RESOURCE | 남김 = TECH_TOOL (기록 목록이 잘린 걸음을 고르지 않는다) | R3R3-P201 |
| test_89 새 남김 `a PRE_STEP signal …` | (v2.3 = 잘림 S3 꼴) | TECH_TOOL | R3R3-P201 |
| test_89 남김 나머지 · 마지막 하위 (코어 결과 옆 신호) | PRE_STEP 신호 | IN_STEP 신호 (면제가 좁아도 같은 코드로 남는지) · 자동 기록 = 팔 실행기 쓰기 꼴 | R3R3-P201 · P104 |
| test_90 | 시험의 PRE_STEP 자리 = 면제 ([]) | IN_STEP 자리 (`steps_done` 2 · PINCH 2) = [] · PRE_STEP 자리 = v2.2 코드 | R3R3-P201 |
| test_91 | 기본 PRE_STEP 신호 | IN_STEP 신호 (RELEASE 5) | R3R3-P201 |
| test_94 M15 | PINCH max_jbn NaN 기록 = [] | PINCH max_jbn +inf = [] · NaN = `OBSERVER_RECORD_KIND_IMPOSSIBLE` | P103 관측기 종류 |
| test_37 (재생) `full` 열쇠 | BLAS 판 `"0.3.23"` (글자) | `["0", "3", "23"]` (열쇠 꼴) — `_key_complete` = `--check` 열쇠 규칙 | P104 |

- 도우미 (값 아님 · 꼴): `make_obs` 가 관측기 ULP 식 (`w / ulp(K_before)` · 유한 K_before > 0 · 아니면 null) 을 쓴다 · `make_receipt` 자동 기록 = 팔 실행기 쓰기 꼴 (`_auto_records`: 코어 키 = core_return · r2 자기 키 = r2_return · 관측기 = `NONFINITE_OBSERVER`) · `_v23_exc_receipt` 가 `calls` 개 호출의 정직한 계수 (KE 읽기 2n · 상별 호출 수) 를 함께 적는다 (`obs_extra` 가 덮을 수 있다).  묶음 1 도구에서 이 도우미 변경으로 깨진 옛 시험 0.
- 그 밖의 옛 기대는 바꾸지 않았다.

## 4. Codex 스크립트 사례별 기대 (C 표 · 묶음 1 실제 → v2.4)

| 스크립트 · 사례 | 묶음 1 | v2.4 기대 |
|---|---|---|
| records `K_before=+inf w=-inf cum_D_c=finite` | 결정적 FAIL | TECH_TOOL (`W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE`) |
| records `K_before=nan w=-inf cum_D_c=inf` | 결정적 FAIL | TECH_TOOL (`STEP_CHAIN_KIND`) |
| records `K_before=+inf w=-inf cum_D_c=inf` | 결정적 FAIL | 그대로 |
| records `K_before=nan w=nan cum_D_c=finite` | TECH_TOOL | 그대로 |
| records `H7 test_79` | 결정적 FAIL | TECH_TOOL (`W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE`) |
| records `in step` | 결정적 FAIL | 그대로 |
| records `in step core_return` · `in step r2_return` | 결정적 FAIL | TECH_TOOL (`RETURN_RECORD_BEFORE_RETURN` · r2 쪽은 `R2_RETURN_RECORD_AT_CORE_KEY` 도) |
| records `in step -1` | 결정적 FAIL | 첫 판 TECH_ARM · 끝 TECH_TOOL (`REPEAT_EVIDENCE_INCOMPLETE`) |
| records `correct_site` | 결정적 FAIL | 그대로 |
| records `wrong_site` · `conflict` · `reason` | 결정적 FAIL | TECH_TOOL |
| records `finite load but NaN W` · `W_half` · `W_double` | 결정적 FAIL | TECH_TOOL (`OBSERVER_DUPLICATE_FIELD:<W>`) |
| records `max None` | PASS (최대 1.6905358295497317e-22) | 그대로 |
| records `max -1.0` · `max 1.0` | PASS (최대 −1.0 · 1.0 공개) | TECH_TOOL (`ROW_MAX_ROW_MISMATCH`) · 공개 없음 |
| records `max nan` | 결정적 FAIL | TECH_TOOL |
| records `cpu_model=False` | 결정적 FAIL | 끝 TECH_TOOL |
| records `cpu_model=None` · `SYNTH_CPU` | 끝 TECH_TOOL · 결정적 FAIL | 그대로 |
| sums `explicit finite` · `F3` · `F4 with row` · `F5 with row` | 결정적 FAIL | TECH_TOOL |
| sums `F4` · `F5` | TECH_TOOL (ROW_TOTAL) | 그대로 |
| sums `F6` | 결정적 FAIL | 그대로 |
| signals `genuine pre shape` · `before increment` · `matching prefix` | TECH_RESOURCE | 그대로 |
| signals `pre with late record` · `bad step` · `bad phase` · `late post` · `missing` · `negative` · `malformed core` · `repeat` · `ordering` | TECH_RESOURCE (RERUN_ONCE) | TECH_TOOL (FIX_TOOL_NEW_PIN) |
| signals `broken chain` · `earlier` | TECH_TOOL | 그대로 |
| signals `cut1` · `cut2` · `cut3` | 0.0 · 138.88888888888889 · `ValueError` | 0.0 · 69.44444444444444 · 138.88888888888889 |
| cuts 정직점 다섯 (Codex 표 다섯 줄 = L1004 · L1005·1006 · L1011 · L1056 · L1071) · L1064 호출 2 | TECH_RESOURCE | 그대로 |
| cuts 신호 L1064 호출 3 | 보고 `ValueError` → TECH_TOOL | TECH_RESOURCE |
| cuts MemoryError L1056 · L1064 (호출 3) | TECH_TOOL · 보고 `ValueError` | TECH_RESOURCE |

- 스크립트 사례의 줄 번호는 v2.3 의 줄이다 (cuts 는 글자로 옮긴 판 `cuts_adapted` 로 돌린다).  세 사본 (v2.3 · 묶음 1 · HEAD) 실제 출력과 줄 차이는 도구 커밋 뒤 `b2_notes.md` · `b2_evidence/` 에 적는다.
