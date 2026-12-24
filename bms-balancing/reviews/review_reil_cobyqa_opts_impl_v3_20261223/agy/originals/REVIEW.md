[AGY 독립 리뷰] REIL-COBYQA-OPTS-IMPL-v3 — ACCEPT_IF · 추론 최상(XHigh)

## 1. 판정 및 요약

- **판정:** **`ACCEPT_IF`** (구현 및 M1 시험 고정 전 조건 1건 **`CL-IF1`** 반영 시 수용; 차단 `CL-B*` 0건, 비차단 메모 `CL-N1`–`CL-N2` 2건)
- **요약:** 요청서 v3 (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md`, `115,533 B`, `498a9e4f…`) 는 원장 §215 표의 18 줄과 1저자 결정 AF1–AF4 (§216) 를 빠짐없이 반영했고, 우리 창(`AGY`)의 v2 지적 5 건(`CK-IF1` · `CK-IF2` · `CK-N1` · `CK-N2` · `CK-N3`) 을 모두 닫았다. `judge_model_v3.py` · `FIELD_TABLE_v3.json` · 2026-12-08 실실행 기록 12 파일(7,040 행 · `rho` 1,408 행) · `CALLS_GREEN_A.json` · `01_gate.json` 과 소스 7 + 감시 + 게이트 + 판정기 v3 를 교차 대조한 결과, 판정 규칙(§4-7) · P3(§4-5) · 폴더 변조 41 건(§6-1) · 절차(§7–§8) 의 핵심 설계는 정합하다. 다만 v3 에서 새로 도입한 AF3 ① (`test_05_global_stops` 의 2 자식 표지 10 s 대기) 은 가짜 `rss_fn`/`disk_fn` 안에서 예외를 던져 실패시키면 `scripts/reil_c5_pilot.py:487–491, 503–507` 이 이를 `"감시 실패 (메모리/디스크 표본): …"` 으로 변환해 7 경우 중 4 경우가 거짓 통과하는 함정이 있으므로, M1 전 §6-2 에 `_orch(...)` 바깥 단언 조건(`CL-IF1`) 을 명시하면 구현 승인을 물어도 된다.

## 2. 검토 범위 및 독립성

- **검토 대상:** 브랜치 `claude/14-gate-code-review-9qkx05`, 커밋 `171f801108caa41312eb19f01b7ba634ecc0df93` (루트 트리 `db44e5b15b5920f8444687467ec3e5806a0bf948`, 줄 번호 기준 `272b4f7eb2fbdffcf3f265b229af4d629b835c37`). 대상 문서 `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md`, 근거 폴더 `evidence/reil_opts2_impl_request_v3_20261223/` (11 파일), 원장 §215–§218, 견줄 기준(요청서 v2, 옵션 v2, 원장 §208, 스크립트 7 + 감시 + 게이트 + 시험 15 + 호출 계수기, 판정기·외곽·끝 기록기 v3 초안, 2026-12-08 C4-A 실행 기록 12 파일 및 `CALLS_GREEN_A.json`).
- **접근·무결성 경위:** 오프라인 자료 `REIL-COBYQA-OPTS-IMPL-v3_offline_171f801.zip` (`5,717,661 B`, SHA-256 `f6f4f0416ec6dd21a0c810560b92561662d41d9d20ee3960c9f0e75710371216`) 의 `README_OFFLINE.md` 확인 1–4 를 독립 수행해 커밋 객체 ↔ 트리 26 ↔ 파일 155 바이트 일치를 확인했고, 로컬 git 저장소 읽기 전용 객체 조회로도 동일 커밋·루트 트리를 교차 확인했다.
- **창 이름 및 보충 문서 경위:** 검토 창은 `AGY` 이며 본문 규격에 따라 회신 ZIP 이름을 `AGY_REIL-COBYQA-OPTS-IMPL-v3_review.zip` 으로 제출한다. 함께 전달된 공용 오프라인 접근 보충 문서(`2_CODEX_ACCESS_SUPPLEMENT (2).txt`, `3,542 B`, `2f879b2b…`) 는 본문(`1_PASTE_both_windows (2).txt`, `8,682 B`, `e0798dd7…`) 과 함께 바이트 그대로 `SUPPLEMENT_RECEIVED.txt` · `PROMPT_RECEIVED.txt` 로 동봉했다.
- **독립성 및 금지 준수:** 저장소 스크립트·시험·근거 계산 도구(`judge_model_v3.py` · `field_table_v3.py` · `random_runs_v3.py` · `check_request.py` 포함) 의 실행·import 0, git fetch/pull/checkout·네트워크 0, 설치·venv·pip 0, 실자료(`LFP_Data.xlsx`) · `util_LFP.py` (및 사본) 개봉 0, COMSOL 0, 타 검토자 회신·`reviews/` 및 대상 커밋 이후 이력 열람 0. 검토 기기에 SciPy 가 설치되어 있지 않아 COBYQA 원문 텍스트 재대조는 미수행(v1·v2 대비 §4-3 식 불변; 실제 일치 여부는 승인 뒤 M8 T2 확인 대상).
- **보존되는 비승인 범위:** 본 회신은 **정적 설계 검토** 뿐이며, 구현 · 시험 · `emit`/`check` · 재구축 환경 사용 · 최종 봉인 · 자료 복원 · Phase A v2 · C4-A · C4-B · `util_LFP.py` 읽기 · COMSOL 의 승인이 아니다.

## 3. 질문 Q1–Q8 답

- **Q1 (§11 (가) 18 줄 닫힘 — 특히 표 5·6·7·12·17):** 18 줄 모두 본문에 반영되었고 우리 창(`[A]`) v2 지적 5 건은 전부 닫혔다. 표 5(GREEN 3단계 `passed` · 개발 실행 3자 번호 일치)·표 6(AF2 `first_wave_stop_no_call`)·표 7(돈 `rho` 앞 조건·분모·`rho_value`)·표 17(v1 4건 재닫힘) 은 완결되었으나, 표 12(AF3 ① 급종료 시험 표지 10 s 대기) 는 가짜 표본 함수 내부 예외 삼킴을 막는 바깥 단언 명시(`CL-IF1`) 가 M1 전 조건으로 필요하다.
- **Q2 (§4-7 규칙의 정상 실행 오거부 가능성 및 정상 기록 17 밖의 실행기 출력 꼴):** `reil_c4a_run.py` · `reil_c4_hb.py` · `reil_c4_h.py` · `reil_c4_monitor.py` 의 전 경로와 2026-12-08 실기록 7,040 행을 추적한 결과, §4-7 이 정상 실행을 잘못 거부할 자리는 찾지 못했다. 정상 기록 17 에 없는 유효 실행 꼴(예: `StopRule_A` 비용 투영 중지, `rss_over`/`worker_exit` 중지, `minimize` 뒤 `_assess` 단계 구조 중지, `deepcopy` 단계 `n_eval` 부재 부분 기록) 도 모두 §4-7 을 통과하며, §9 의 6 에 밝힌 5 가지 엄격화 자리(부분 기록 없는 0 대조 중지 등) 만 예외다.
- **Q3 (칸 표 §3-4 의 '보지 않는다' 662 칸 까닭 정합성 및 누락 여부):** `FIELD_TABLE_v3.json` (`fa67a98e…`, 981 칸 = 297 + 22 + 662) 의 33 가지 까닭과 22 개 일부 검사 칸을 판정기 v3 초안 및 `reil_c4_hb.py` 와 전수 대조한 결과, 틀린 까닭이나 옵션·봉인·시작점 결속을 깨뜨릴 미검사 칸(§9 의 7 제외) 은 없다.
- **Q4 (§4-5 P3 넷 · §4-7 의 7 과 `reil_c4_monitor.py` 실제 반환 꼴 일치 여부):** 일치한다. `worker_loop` (`:162–189`) 의 FIFO `start` → `structural` 순서·`task_id=None` (`partial` 부재, `:188, :232`)·`_states` (`:193–208`) 의 `n_eval_observed` 하한 불변식(`count["n"] >= shared_prog[tid]`)·`_canon` (`reil_c4a_run.py:248`) NaN 처리가 모두 맞는다. 다만 `RunnerA._supervised` P3 에는 예외 포착이 없으므로 `partial_eval_bound` 구현 시 비-bool `int` 및 `n_eval_observed` 형식 방어가 필요하다(`CL-N1`).
- **Q5 (§6-1 두 표 41 건의 '그 항목만 거짓' 성립 및 함께 바꾸는 파일 누락 여부):** 성립하며 빠진 파일은 없다. 26 + 15 건의 동시 변경 파일(`STORE_A · ROWS_A · SUPERVISOR_A` 등) 과 해시 재기재(`END_RECORD.records_before_end.files`, `STORE_A` 변경 시 `END_RECORD.store_publish`) 를 `REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` 기존 15 항목과 대조한 결과 우발적 동반 실패가 발생하지 않는다.
- **Q6 (AF3 셋과 §7-2 · §7-3 · §8 의 6 의 빠져나갈 자리 여부):** §7-2 게이트 8 검사·`TOOL_ERROR` 혼재 무효 분류, §7-3 3자 번호 일치·단일 마감·1,800 s·단조 시계·글꼴 캐시 단방향 복사·`-B` SHA-256 (`60b3e4aa…`) 강제·시스템 파이썬 판정기 단독 확인(M4 중 읽기 전용), §8 의 6 GREEN 3 단계 전수 확인은 모두 빈틈이 없다. 유일한 빠짐 자리는 AF3 ① (`test_05_global_stops`) 의 표지 대기 실패 처리이며 `CL-IF1` 로 닫힌다.
- **Q7 (v3 고친 글이 새로 만든 문제):** 조건부 1건(`CL-IF1`: AF3 ① `test_05_global_stops` 표지 대기 타임아웃의 콜백 내 예외 삼킴 → 4/7 경우 거짓 통과 위험) 과 비차단 2건(`CL-N1`: P3 `partial_eval_bound` 형 방어, `CL-N2`: §4-7 규칙 8 `"계획한 unit 가운데 나머지"` 용어 구분) 이 v3 변경에서 새로 생겼다.
- **Q8 (§12 `AD1` · `AD2` · `AD3` · `AD5` 권고와 단서에 v2 대비 달라진 의견):** 달라진 의견 없음 — v2 와 동일하게 `AD1` · `AD2` · `AD3` · `AD5` 의 권고와 단서를 모두 지지한다(최종 결정은 1저자).

## 4. 주장 L1–L6 검증 표

| ID | 판정 | 무엇으로 봤는지 |
|---|---|---|
| L1 | **확인함** | 원장 §215 표 18 줄, 요청서 §11 (가), `REQUEST_v2_to_v3.diff` (`-111/+293` 줄 독립 재계산 일치), 본문 §0·§3-4·§4-5·§4-7·§6·§7·§8 1:1 대조 |
| L2 | **확인함** (정적 대조 · 모형 재실행은 금지 규칙상 미실행) | `judge_model_v3.py` 규칙 전수 코드 대조, `reil_c4a_run.py`·`reil_c4_hb.py`·`reil_c4_h.py`·`reil_c4_monitor.py` 전 경로 추적, `evidence/reil_c4a_20261208/run/` 12 파일(7,040 행 · `rho` 1,408 행 · `records_before_end` 10 파일 · `RULE_A` · `SUPERVISOR_A`) 독립 검증, `judge_model_v3.out.txt` A/D · `random_runs_v3.out.txt` A 대조 |
| L3 | **확인함** (정적 대조 · 모형 재실행은 금지 규칙상 미실행) | `judge_model_v3.py` 89 거부 경우(41+48), `field_table_v3.py`, `FIELD_TABLE_v3.json` (`fa67a98e…`, 981 칸 = 297+22+662 · 33 까닭 전수 감사), `random_runs_v3.py` 35 변조, `judge_model_v3.out.txt` B · `field_table_v3.out.txt` · `random_runs_v3.out.txt` B 대조 |
| L4 | **확인함** | `reil_c4_monitor.py` (`_jsonable:148`, `worker_loop:162–189`, `_states:193–208`, `apply_rule:225–234`, `supervise:237–367`), `reil_c4a_run.py` (`_plain:225`, `_canon:248`, `RunnerA._not_started:1106–1128`, `_p5:1130–1146`, `_supervised:1148–1268`, `_finish_a:1813–1932`), `reil_c4_h.py` (`_partial:737–748`, `_run_local:807–879`) 소스 전수 대조 (형 방어 메모 `CL-N1`) |
| L5 | **확인함** (설계 정적 대조 · RED/GREEN 실행은 승인 전 미확인) | §6-1 표 독립 재계산(45 함수 · 168 nodeid · K1 371 · GREEN 583 · RED 407), 폴더 거부 41 건 vs `REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` 15 항목 간섭 대조, `CALLS_GREEN_A.json` 및 `tests/c4a_callcount.py:1544–1627` 대조 (AF3 ① 타임아웃 단언 조건 `CL-IF1`) |
| L6 | **확인함** (설계 정적 대조 · `run_stage.py` 자가 시험은 M0 대상) | §7-2 `통과의 뜻`·분류표 vs `scripts/reil_c4a_env_gate.py:425–442` · `01_gate.json`, §7-3 3자 번호 일치·단일 마감·1,800 s·단조 시계·글꼴 캐시·`-B` 강제 및 `tests/test_c4a_callcount.py` 10 줄 `-B` 수정 바이트(`55,095 B` `60b3e4aa…`, `SCRIPT_D` `204 B` `9937e96f…`) 독립 재계산 대조 |

## 5. 요청서 §11 (가) 의 `[A]` (`AGY`) 옛 지적 닫힘 표

| 표 | 옛 지적 ID | 상태 | 닫힘 근거 |
|---|---|---|---|
| 4 | `[A] CK-IF1` | **닫힘** | §6-1 두 표(26 + 15 = 41 경우)에 함께 바꾸는 파일(`STORE_A · ROWS_A · SUPERVISOR_A` 등)과 해시 재기재(`records_before_end.files` · `store_publish`) 를 명시하고 `failed_rule` + `failed_check` 이름까지 단언 |
| 3 · 8 · 15 | `[A] CK-IF2` | **닫힘** | ① `_canon` (`reil_c4a_run.py:248`) 정본 JSON 비교 및 `partial_with_nan` · `copies_differ_in_type` 시험 추가 ② `called_line` / `uncalled_line` / `call_counts` / `stop` 규칙 2·4 명시 ③ P3 4 항목(`partial_entry`, `partial_pair`, `partial_identity` 9 칸, `partial_eval_bound`) 과 규칙 7 대칭 반영 |
| 10 · 16 | `[A] CK-N1` | **닫힘** | (a) `waves_zero` 에 `prep_exceeded is True` · 모든 기록 비어 있음 확인 및 `waves == 0` `SUPERVISOR_A.jsonl` 부재 허용(`reil_c4a_run.py:1891`) + `test_t05_judge_reads_a_run_without_waves` 추가 (b) `options_binding` 규칙 3 에 `HEADER.options`/`HEADER`/`RULE_A.rules`/`RULE_A.waves` `maxfev == 2000` (비-bool `int`) 및 `END_RECORD.options_error` 키 존재 + `null` 확인 추가 |
| 13 | `[A] CK-N2` | **닫힘** | `bool_in_x_base` · `bool_in_x_first` 2 경우 분리(거부 19), M1 RED 기대 목록에 단계·줄 번호·`KeyError` 키 이름까지 고정, 세대 시험은 `prof.OPTS_V1`/`OPTS_V2` 첫 줄 읽기(`AttributeError`)·합성 호출은 위치 인자 문자열(`TypeError`), 가짜 함수 내 단언 금지 명시 |
| 5 | `[A] CK-N3` | **닫힘** | §7-2 `통과의 뜻` 에 `kind == "C4A_ENV_GATE"` · 정확히 8 검사명 · `n_problems == 0` · `problems == []` · `tool_error` 부재 명시, §7-3 에 `INDEX.jsonl` 디스크 기록 · 3자 번호 일치 · 단일 마감 · 미시작 크래시 1,800 s · 단조 시계 비음수/유한 확인과 M0 자가 시험 반영 |

## 6. 새 지적 목록 (`CL-`)

### `CL-IF1` (조건부 · 구현 및 M1 전 반영 필요 · **v2 에는 없던 것 — v3 AF3 에서 새로 생김**)

- **근거 위치:** `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md:560` (§6-2 `FAKE_UTIL :24– · test_05_global_stops :277–`), `scripts/reil_c5_pilot.py:287–291, 487–491, 503–507`, `tests/test_reil_c5_pilot.py:288–302`
- **차단 여부:** 조건부 (`ACCEPT_IF` — 차단 기준 `(c)` 관련). `scripts/reil_c5_pilot.py:487–491` 과 `:503–507` 은 `rss_fn`/`disk_fn` 의 `Exception` 을 잡아 `reason = f"감시 실패 (메모리 표본): …"` / `f"감시 실패 (디스크 표본): …"` 로 바꾼다. `tests/test_reil_c5_pilot.py:288–302` 의 기대 문자열 `want` 가 `rss_over` = `"메모리"`, `monitor_fail` = `"감시 실패"`, `disk_new` · `disk_free` = `"디스크"` 이므로, 표지 2 개 10 s 대기 실패를 가짜 `rss_fn`/`disk_fn` 안의 `Exception`/`AssertionError` 로 구현하면 7 경우 중 4 경우가 `want in o["global_stop"]` 을 만족해 **거짓 통과**한다. 또한 `worker_exit`/`structural` 에서 `FAKE_UTIL` 안의 일반 예외는 `run_one()` (`:287–291`) 이 지역 `solver_error` 로 분류해 `'두 자식의 시작을 확인하지 못함'` 으로 떨어지지 않는다.
- **v2 에도 있던 것인지:** 아니오 (`v3 에서 AF3 ① 을 새로 추가하며 생긴 것`).
- **고칠 것:** §6-2 의 AF3 ① 항목에 §6-1 의 원칙(`"가짜로 바꾼 함수 안에서는 단언하지 않는다"`) 을 적용하여, 10 s 대기 타임아웃 여부는 `_orch(...)` 호출 **바깥**에서 `assert o["global_stop"] and want in o["global_stop"]` **보다 먼저** 표지 파일 2 개 존재 여부(또는 수집 플래그) 를 단언해 `'두 자식의 시작을 확인하지 못함'` 으로 실패하게 명시한다. 또한 `FAKE_UTIL.objective_fun` 이 `kind == "sleep"` 을 포함한 7 경우 모두에서 첫 호출 진입 시(`if k == ...` 분기 및 `time.sleep` 이전) 자식 PID 별 표지 파일을 기록함을 함께 밝힌다.
- **확인 방법:** M1 커밋의 `tests/test_reil_c5_pilot.py` 정적 대조(바깥 단언 위치 · 7 경우 표지 쓰기 위치) 및 M8 GREEN 통과 확인.

### `CL-N1` (비차단 · **v2 에는 없던 것 — v3 P3 `partial_eval_bound` 에서 새로 생김**)

- **근거 위치:** `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md:242`, `scripts/reil_c4a_run.py:1197–1218`, `evidence/reil_opts2_impl_request_v3_20261223/judge_model_v3.py:311–314, 339–340`
- **차단 여부:** 비차단 (정상 실행에서는 `mon.supervise` 와 `reil_c4_h._partial` 이 항상 올바른 형식을 생성하며, `row_integrity_a` 도 형을 검사함).
- **v2 에도 있던 것인지:** 아니오 (`v3 에서 P3 partial_eval_bound 를 새로 추가하며 생긴 것`).
- **고칠 것:** `RunnerA._supervised` P3 (`reil_c4a_run.py:1197–`) 는 `judge()` 와 달리 `try/except` 로 감싸져 있지 않으므로, M4 구현 시 `partial_eval_bound` 에서 `n_eval_observed` 가 `"≥ N · 미확인"` 꼴이 아니거나 `partial["n_eval"]` 이 비-bool `int` 가 아닌 경우(`None`/`str`/`bool`) 예외로 중단되지 않고 P3 `partial_eval_bound` 실패로 기록되게 방어한다.
- **확인 방법:** M4 `scripts/reil_c4a_run.py` P3 구현 대조.

### `CL-N2` (비차단 · **v2 에는 없던 것 — v3 §4-7 규칙 8 문구에서 새로 생김**)

- **근거 위치:** `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md:315`, `evidence/reil_opts2_impl_request_v3_20261223/judge_model_v3.py:326`, `scripts/reil_c4a_run.py:1553`, `evidence/reil_c4a_20261208/run/END_RECORD.json`
- **차단 여부:** 비차단 (§4-7 이 `judge_model_v3.py` 를 정본으로 고정했고, 모형·`handoff_a`·2026-12-08 실기록 모두 미실행 22 를 제외한 `order`=`run_units` 기준으로 일치함).
- **v2 에도 있던 것인지:** 아니오 (`v3 에서 규칙 8 handoff_list 를 새로 추가하며 생긴 것`).
- **고칠 것:** §4-7 규칙 8 의 `"계획한 unit 가운데 나머지"` 를 `"실행 계획에 오른 unit (미실행 제외) 가운데 나머지"` 로 구분해 규칙 2 의 `planned_units`(77) 와 혼동되지 않게 정리한다.
- **확인 방법:** 문서 문구 및 M4 판정기 v4 `check_start_match` 대조.
