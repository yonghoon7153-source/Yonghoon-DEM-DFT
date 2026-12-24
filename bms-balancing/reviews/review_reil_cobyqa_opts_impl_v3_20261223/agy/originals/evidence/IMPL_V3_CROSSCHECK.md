# REIL-COBYQA-OPTS-IMPL-v3 독립 정적 교차 검증 근거 (`AGY`)

- **대상 커밋:** `171f801108caa41312eb19f01b7ba634ecc0df93` (루트 트리 `db44e5b15b5920f8444687467ec3e5806a0bf948`, 줄 번호 기준 `272b4f7eb2fbdffcf3f265b229af4d629b835c37`)
- **검증 방식:** 오프라인 묶음(`REIL-COBYQA-OPTS-IMPL-v3_offline_171f801.zip`, 5,717,661 B, `f6f4f041…`) 머클 확인 1–4 통과(트리 26 · 파일 155 · 오류 0) 및 로컬 git 저장소 읽기 전용 트리 일치 확인. 저장소 스크립트·시험·계산 도구의 실행·import 0, 네트워크 0, 실자료·`util_LFP.py` 개봉 0.

## 1. v2 → v3 변경분 및 수량 독립 대조

1. **`REQUEST_v2_to_v3.diff` 재계산 일치:** `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md` → `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md` (`115,533 B`, `786` 줄, `498a9e4f…`) 의 unified diff (`n=0`) 를 독립 재계산한 결과 커밋된 `REQUEST_v2_to_v3.diff` 와 바이트 단위 완전 일치 (`-111` 줄 / `+293` 줄).
2. **시험 수량 독립 재계산 (§6-1 · §6-3 · §7-1 · §8 · 원장 §218):**
   - 새 시험 함수: `45` 개 (`test_reil_c4a_opts2.py`)
   - 매개변수 전개 nodeid: `168` 개
   - 실제 COBYQA `minimize` 호출 상한 `K1`: `4 × 64 + 2 × 56 + 3 = 371` (v1·v2 와 동일)
   - GREEN 수집 목록: `352 + 168 + 43 + 20 = 583`
   - RED 6 파일 목록: `239 + 168 = 407`
3. **AE3 `tests/test_c4a_callcount.py` 바이트 독립 재계산:**
   - 10 개 격리 자식 줄(`:38, :44, :179, :197, :256, :275, :541, :599, :643, :729` — `:44` 는 작은따옴표 `'-I'`, 나머지 9 줄은 큰따옴표 `"-I"`) 에 `-B` 추가 시:
     - 파일 크기 `55,095 B`, SHA-256 `60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da` (요청서 §6-2 와 정확 일치)
     - AST 추출 `SCRIPT_D`: `204 B`, SHA-256 `9937e96f14c16f182833e4cb9878030347754f7566e66b4d499f20f5436ca99c` (요청서 §6-3 과 정확 일치)

## 2. 2026-12-08 실실행 기록 (`evidence/reil_c4a_20261208/run/`) 및 `CALLS_GREEN_A.json` 대조

1. **`END_RECORD.records_before_end.files` (10 파일):** `COUNTS.json` · `HEADER.json` · `IDENTITY.json` · `OPERATION.json` · `RESOURCES.json` · `ROWS_A.json` · `ROW_INTEGRITY_A.json` · `RULE_A.json` · `STORE_A.json` · `WARNINGS.json` 10 파일의 디스크 SHA-256 이 `END_RECORD.json` 의 기록과 10/10 일치 (`SUPERVISOR_A.jsonl` · `END_RECORD.json` 미포함 확인).
2. **`rho` 분모 및 `rho_value` 정확 일치:** 11 개 `rho|A0|*` 단위의 `rho_denominators` 가 `J_V|A0|*` · `J_D|A0|*` 의 `witness == "valid"` 행 `value` 최소값과 11/11 일치. 완료·유효 `rho` 행 `1,408` 개 전수에서 `r["value"] == max(c["J_V"] / den[0], c["J_D"] / den[1])` 이 오차 0 으로 1,408/1,408 일치.
3. **`SUPERVISOR_A.jsonl` · `RULE_A.json` · `HEADER.json` · `END_RECORD.json`:**
   - `SUPERVISOR_A.jsonl` 12 줄 모두 `supervise_called=True`, `reason=None`, `global_stop_returned=None`; `END_RECORD.runner`: `calls=12`, `supervise_calls=12`, `supervisor_lines=12`, `persistent_stop=None`, `waves=12`.
   - `RULE_A.json`: `rules` 12 개 · `waves` 12 개 모두 `maxfev == 2000` (비-bool `int`), `HEADER.maxfev == 2000`, `HEADER.options.maxfev == 2000`.
   - `END_RECORD.handoff`: `units` 55 개, `excluded` 0 개, `units ∪ excluded == run_units` (55 개, `not_run` 22 개 `NOT_RUN:ENDPOINT_GATE` 제외).
4. **`CALLS_GREEN_A.json` (§8 의 6 대조):**
   - `items`: 352 고유 nodeid (실행 순), `results`: 키 집합이 `items` 와 동일(정렬 저장 — `items` 와 순서 다름, §8 의 6 명시와 일치), 352/352 항목이 `setup`/`call`/`teardown` 3 단계 모두 `outcome == "passed"`.
   - `head.stage == "GREEN"`, `head.exitstatus == 0`, `not_run == []`, `problems == []`, `stopped is None`, `ok is True`, `collect == {"errors": [], "skips": ["tests/test_reil_c4e1_runner.py"]}`.
   - `tests/c4a_callcount.py:1544–1627` 확인: `where = f"{last.path}:{last.lineno + 1}:{last.name}"` (`:1550`), `_PRE_BLOCKS`·버킷 문제·차단·자식 대조가 모두 `problems` 와 `ok` 로 집계됨.
5. **`01_gate.json` 및 `scripts/reil_c4a_env_gate.py:425–442` (§7-2 대조):**
   - `kind == "C4A_ENV_GATE"`, `ok is True`, `tool_sha256 == "ad0e38d5…"`, `checks` 정확히 8 키(`deb`, `installed`, `interpreter`, `libc`, `pins`, `records`, `seal`, `unlisted`) 모두 `ok=True`, `n_problems=0`, `problems=[]`, `tool_error` 키 부재.
   - `reil_c4a_env_gate.py:434–435` 는 `TOOL_ERROR` 가 하나라도 섞이면 다른 문제가 있어도 `rc 3` 을 반환하므로, §7-2 분류표가 "rc 1 이든 3 이든 `TOOL_ERROR` 밖의 문제가 하나라도 있으면 무효"로 잡은 것은 소스와 정확히 일치.

## 3. §4-7 판정 규칙 · P3 · `FIELD_TABLE_v3.json` · 폴더 시험 41 건 정적 대조

1. **실행기·감시 모듈 전 경로 대조:**
   - `scripts/reil_c4_h.py:737–748` (`_partial`), `:807–879` (`_run_local`), `:920–927` (`rho_denominators`), `:1086–1120` (`cost_sample_judgment`): `n_eval == 0` `solver_error` 는 `excluded_solver_error` (`format_ok=True`) 로 P4 통과.
   - `scripts/reil_c4_monitor.py:148–234, 255–367`: `worker_loop` 는 `start` 뒤 `structural` 을 같은 FIFO 큐에 넣고 즉시 반환(`tid` 중복·`done` 혼재 불가), `task_id=None` 항목(`:188, :232`) 은 `partial` 키 부재, `shared_prog[tid]` 는 `count["n"] += 1` 뒤에 갱신되므로 `partial["n_eval"] >= low` 불변식 성립.
   - `scripts/reil_c4_hb.py:1082–1175` (`stage_a`, `rho_wave`): 전역 중지(`global_stop` 비-None) 시 후속 `rho` 는 모두 `runner` 호출 없이 `NOT_RUN:RHO_PRECONDITION` 으로 분류 → `global_stop_returned` 는 마지막 감시 줄에만 비-None 가능.
   - `scripts/reil_c4a_run.py:1106–1306, 1327–1427, 1550–1586, 1813–1932`:
     - `waves == 0` (`prep_exceeded=True`): `SUPERVISOR_A.jsonl` 미생성(`:1891`), 나머지 10 파일 생성 및 `records_before_end.files` 기재. `start_match`·`options_binding` 참, `phase_a.counts` 거짓(`plan_units_missing_from_store` 77).
     - `handoff_a` (`:1553`): `run_units = [u for u in phase_a if u not in not_run]` 기준으로 `units`/`excluded` 분할 → `judge_model_v3.py:326` 의 `set(order) - set(ho["units"])` 와 일치 (단, §4-7 규칙 8 본문의 `"계획한 unit 가운데 나머지"` 표기는 `CL-N2` 비차단 메모).
     - `RunnerA._supervised` P3 (`:1197–1218`): `try/except` 보호가 없어 `partial_eval_bound` 구현 시 `n_eval` 비-bool `int` 및 `n_eval_observed` 형식 방어가 필요 (`CL-N1` 비차단 메모).
2. **폴더 시험 41 건 vs 판정기 v3 기존 15 항목 간섭 점검 (`docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt:470–615`):**
   - `start_match` 거부 26 건 · `options_binding` 거부 15 건에서 요청서 §6-1 표의 '함께 바꾸는 것' 및 해시 재기재(`END_RECORD.records_before_end.files`, `STORE_A` 변경 시 `END_RECORD.store_publish`) 적용 시 기존 15 항목(`phase_a.run_files`, `counts`, `row_integrity`, `store_a`, `warnings`, `supervisor_lines`, `cleanup`, `approval_binding`, `validity_separate`, `post_checks`, `check4`, `check5`, `section_unchanged`, `handoff`, `frame`) 중 우발적으로 거짓이 되는 항목 없음 확인.
   - `first_wave_stop_no_call` (AF2 · `test_t05_judge_accepts_normal_folders` 7 번째 정상 폴더) 에서도 `validity.valid == True`, `handoff.units == []`, `meta.handoff_allowed == True` (`scripts/reil_c4a_launch.py:1137`) 로 기존 15 항목 + 새 2 항목 = 17 항목 전부 참 성립.
3. **`FIELD_TABLE_v3.json` (`fa67a98e…`, 981 칸) 전수 감사:**
   - 297 셋 다 거부 · 22 일부만 거부 · 662 보지 않음 (33 까닭 · 까닭 없는 칸 0).
   - 22 개 일부만 거부 칸과 662 개 미검사 칸의 33 개 까닭을 `REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` 및 `scripts/reil_c4_hb.py` 와 대조한 결과 틀린 까닭이나 옵션·봉인·시작점 결속에 구멍을 내는 미검사 칸 없음 확인.
4. **기존 15 개 시험 파일 영향 스캔:**
   - `tests/test_reil_c5_pilot.py:342` 만 `options` 인자 누락(`:364` 는 이미 `options=opts` 명시), `tests/test_reil_c4e1_launch.py:479` 는 고치지 않는 `reil_c4e1_launch.py` 의 상수만 확인, `tests/test_reil_c4a.py` `_tree_a` 는 가짜 저장소로 `L.FRAME_RELPATHS`/`L.EXTRA_EXECUTED` 생성 → §6-2 목록 외 예기치 않게 깨지는 기존 시험 없음.

## 4. 신규 발견 (`CL-IF1` 조건부 핵심 근거)

- **`CL-IF1` (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v3_20261223.md:560`, `scripts/reil_c5_pilot.py:287–291, 487–491, 503–507`, `tests/test_reil_c5_pilot.py:288–302`):**
  - AF3 ① 은 `test_05_global_stops` 의 7 경우 모두에서 멈춤을 일으키는 쪽(`FAKE_UTIL` · 가짜 `rss_fn` · 가짜 `disk_fn`) 이 2 자식 표지를 최대 10 s 기다린 뒤 모이지 않으면 `'두 자식의 시작을 확인하지 못함'` 으로 떨어지게 규정함.
  - 그러나 `scripts/reil_c5_pilot.py:487–491` 은 `rss_fn` 의 `Exception` 을 잡아 `reason = f"감시 실패 (메모리 표본): …"` 로, `:503–507` 은 `disk_fn` 의 `Exception` 을 잡아 `reason = f"감시 실패 (디스크 표본): …"` 로 변환함.
  - `tests/test_reil_c5_pilot.py:288–302` 의 기대 부분 문자열 `want` 가 `rss_over` = `"메모리"`, `monitor_fail` = `"감시 실패"`, `disk_new`/`disk_free` = `"디스크"` 이므로, 가짜 `rss_fn`/`disk_fn` 안에서 `TimeoutError`/`AssertionError("두 자식의 시작을 확인하지 못함")` 을 던지면 **`orchestrate()` 가 이를 잡아 `want` 를 포함한 `global_stop` 을 돌려주어 7 경우 중 4 경우가 거짓 통과**함. 또한 `worker_exit`/`structural` 에서 `FAKE_UTIL` 안의 일반 예외는 `run_one()` (`:287–291`) 이 지역 `solver_error` 로 분류해 의도한 메시지로 떨어지지 않음.
  - §6-1 의 `"가짜로 바꾼 함수 안에서는 단언하지 않는다"` 원칙을 §6-2 AF3 ① 에도 적용하여, `_orch(...)` **바깥**에서 `assert o["global_stop"] and want in o["global_stop"]` **보다 먼저** 2 자식 표지 수집 완료를 단언하면 7 경우 모두 깔끔히 닫힘.
