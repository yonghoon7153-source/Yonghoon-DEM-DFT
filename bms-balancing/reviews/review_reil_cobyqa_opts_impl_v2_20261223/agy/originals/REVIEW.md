[AGY 독립 리뷰] REIL-COBYQA-OPTS-IMPL-v2 — ACCEPT_IF · 추론 최상(XHigh)

- **요청 ID**: `REIL-COBYQA-OPTS-IMPL-v2` (순서의 2b · 둘째 판 — COBYQA 옵션 정정 `initial_tr_radius` `1.0 → 0.1` 구현 요청서 v2 정적 검토)
- **검토자**: `AGY` · **추론 강도**: 최상(`XHigh`) · **판정**: **`ACCEPT_IF`** (차단 `CK-B*` **0건** · 구현 전 조건 `CK-IF1`–`CK-IF2` **2건** · 비차단 `CK-N1`–`CK-N3` **3건** · `[A]` v1 지적 **8/8 닫힘**)
- **대상 브랜치 / 커밋**: `claude/14-gate-code-review-9qkx05` · `481c0bb2bcd8c575c96e280f82de9387f4227a2a` (루트 트리 `ea15185031be6203a89522b105bde92399b27637` · 줄 번호 기준 `272b4f7eb2fbdffcf3f265b229af4d629b835c37`)
- **대상 문서**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md` (`87,188 B`, SHA-256 `de3c74f3fe02e5f602c5d95323eb04a82e2f7699e0588e47f915c6d6104e79ad`) · `evidence/reil_opts2_impl_request_v2_20261223/` (5파일) · `evidence/reil_opts2_impl_request_20261223/` (v1 계산·사전 등록 바이트) · 원장 `docs/REIL_PREREQUISITES_STATUS_20261004.md` §211–§213

---

## 1. 판정 요약

**판정: `ACCEPT_IF` (구현 전 소규모 조건 2건 `CK-IF1`–`CK-IF2`만 M1 착수 전에 반영하면 1저자 구현 승인 상정 수용 · 재작성 불필요)**

요청서 v2는 v1에 대한 두 창 지적 28줄(원장 §211)과 1저자 결정 `AE1`–`AE4`(§212)를 전면·충실히 반영했으며, 우리 창(`[A]`)의 v1 지적 8건(`CJ-IF1`–`CJ-IF4`, `CJ-N1`–`CJ-N4`)이 **모두 닫혔음**을 확인했다. 2026-12-08 실제 실행 기록 10파일(unit 77 · wave 12 · 행 7,040)에 대해 판정기 v4의 계획 되살리기·미실행 규칙·`ROWS_A` 계획순 대조를 독립 재현해 어긋남 0을 확인했고, `AE2`(C5 `os.kill(os.getpid(), 9)`), `AE3`(`test_c4a_callcount.py` 10줄 `-B` 및 바이트 `60b3e4aa…` / `SCRIPT_D` `9937e96f…`), `AE4`(개발 실행 20회/60분 재계수), §208 재결속 구분 모두 설계·코드와 정합한다.

다만 v2가 새로 도입한 **부분 기록(`structural_partial`) 양방향 대조 규칙(§4-5 P3 · §4-7 규칙 7)**과 **판정기 변조 시험(§6-1 T5/T6)**에 국소적이지만 결정적인 구현 전 보완 2건이 남아 있다:
1. **`CK-IF1`**: `test_t05_judge_start_match_refuses`의 규칙 7 시작점 변조 2건(`partial_x_base_and_x_first_changed`, `partial_no_call_with_value`)과 `test_t06_judge_options_binding_refuses`의 `one_partial`·`one_row`에서 `SUPERVISOR_A.jsonl` `structural[].partial`·`STORE_A.json`·`ROWS_A.json` 동기화 규격을 명시하지 않으면, 전자는 규칙 7a(불일치)가 규칙 7b(시작점 검사 누락)를 가려 틀린 판정기를 통과시키고, 후자(`one_partial`)는 `start_match` 규칙 7이 함께 거짓이 되어 `"options_binding 만 거짓"` 단언이 M8 GREEN에서 확정 실패한다.
2. **`CK-IF2`**: `reil_c4_h.py:854`가 `fun=float(res.fun)`을 구조 중지 전에 기록하므로 정상적인 `structural_partial`에 `NaN`이 들어갈 수 있어 파이썬 `==` 비교가 정상 실행을 거짓으로 거부할 위험(기준 `(e)`)이 있으므로 `_canon` 기반 동등 비교를 명시해야 하며, `RunnerA._not_started`(`reil_c4a_run.py:1114`, `supervise_called=False`) 줄에 `"structural"` 키가 없는 정상 경우와 `partial`의 신원 키 대조를 규칙 7에 명확히 해야 한다.

두 조건 모두 설계 골격을 흔들지 않고 M1/M4 착수 전 명세 2–3줄 보완으로 즉시 닫을 수 있으므로 `ACCEPT_IF`로 판정한다.

---

## 2. 검토 범위 및 독립성 · 비승인 보존

- **검토 범위 4축**: ① v1 지적(원장 §211 28줄 · `[A]` 8건) 닫힘 여부 ② 새로 넣은 검사(계획 되살리기 · 미실행 규칙 · 부분 기록 맞춤 · 걸린 번호)의 정상 실행 오거부 또는 변조 오수용 여부 ③ 시험(새 43함수/151이름 · 기존 수정 5파일 · 전체 566 / RED 390)의 결함 탐지력 ④ §7 절차의 §208 재결속 및 `AE4` 합치 여부 + Q1–Q8 + L1–L6.
- **대상 신원 검증 (이중 확인)**:
  - 오프라인 자료 `REIL-COBYQA-OPTS-IMPL-v2_offline_481c0bb.zip` (`4,623,837 B`, SHA-256 `a6501aa92496af78690b8ca1e95ee20eee0c6c5591bfd5593e42646a790d97c7`)의 `README_OFFLINE.md` 확인 1–4 100% 통과(대상 커밋 `481c0bb2…` → 루트 트리 `ea151850…` → 트리 23개 → 파일 137개 blob SHA-1 및 SHA-256 머클 체인 오류 0).
  - 로컬 git 저장소에서도 동일 커밋 `481c0bb2…` 및 루트 트리 `ea151850…` 일치를 읽기 전용(`git cat-file` / `git rev-parse`)으로 교차 확인(`fetch`/`pull`/`checkout`/쓰기 0).
- **독립성·규율 준수**:
  - 저장소 스크립트·시험·계산/확인 도구(`scripts/`, `tests/`, `evidence/*/`, `design_calc_v2.py`, `check_request.py` 포함) **실행 0 · import 0**.
  - 네트워크/git 받기/설치/venv/pip 0 · 실자료(`LFP_Data.xlsx`) 및 `util_LFP.py`(사본 포함) 개봉 0 · COMSOL 0.
  - 대상 커밋 `481c0bb2…` 이후 커밋 및 다른 검토자의 회신(`bms-balancing/reviews/`) 일체 미열람(원장 §211 표의 요약만 대상 커밋 안에서 대조).
  - 2026-12-08 실제 실행 기록 검증, `test_c4a_callcount.py` 10줄 `-B` 시뮬레이션, AST 시험 수 계수, `REIL_C4A_JUDGE_DRAFT_v3` 항목 교차 대조는 모두 표준 라이브러리만으로 독립 작성해 읽기 전용 수행.
- **창 이름 및 보충 문서 경위**: 본문(`PROMPT_RECEIVED.txt`, `7,937 B`, `9f271059…`) 규칙(`<검토자>_REIL-COBYQA-OPTS-IMPL-v2_review.zip`, `<검토자>` = 자기 창 이름)에 따라 `AGY_REIL-COBYQA-OPTS-IMPL-v2_review.zip`으로 지정하고, 함께 받은 접근 보충(`SUPPLEMENT_RECEIVED.txt`, `3,443 B`, `d85f314a…`, 다른 창 이름 표기 포함)을 바이트 그대로 동봉했다.
- **비승인 보존**: 본 검토는 **정적 설계 검토**이며, 구현 · 시험 · `emit`/`check` · 재구축 환경 사용 · 최종 봉인 · 자료 복원 · Phase A v2 · C4-A · C4-B · `util_LFP.py` 읽기 · COMSOL 사용의 승인이 아니다.

---

## 3. 질문 Q1–Q8 답

- **Q1 (§4-7 계획 되살리기·미실행 규칙의 정상 실행 오거부 자리)**: **전역 중지(wave 1 및 ρ wave), `EXCEEDED_900`, `J_D` 분모 부재 건너뛰기, `last_wave_not_started`(잔여 ≤ 60 s), 고정 입력 자료 관문(J_Vs 22 전부 `ENDPOINT_GATE`, J_V/J_D 실행) 모두 정상 실행을 거부하지 않음을 `reil_c4_hb.py`·`reil_c4a_run.py` 및 2026-12-08 실제 기록으로 확인했다.** 다만 구현 시 ① `NaN`이 든 정상 `structural_partial`을 파이썬 `==`로 비교하거나, ② `supervise_called=False` 감시 줄(`_not_started`)에 `"structural"` 키가 없는 경우를 누락하면 정상 실행이 오거부되므로 `_canon` 비교와 `supervise_called=False` 분기를 명시해야 한다(`CK-IF2`). §9(6)의 더 엄격한 4자리는 모두 합당하며 수용 가능하다.
- **Q2 (§9(7) 외에 새 두 항목이 못 잡는 변조)**: **큰 구조적 사각지대는 없으나 세 가지 작은 틈이 있다.** ① 규칙 7에서 `structural_partial`의 `x_base`/`x_first` 외에 `partial` 안의 신원 키(`task_id`·`run_id`·`unit`·`x0`)를 계획과 직접 대조하지 않으면 `partial["x0"]`나 `partial["run_id"]` 단독 변조를 놓칠 수 있다(`CK-IF2`). ② 규칙 8의 `waves == 0` 예외에서 `STORE_A.not_run == {}`와 `END_RECORD.prep_exceeded is True`를 함께 보지 않으면 `start_match` 단독으로는 비정상 `waves == 0` 기록을 통과시킬 수 있다(전체 판정은 `phase_a.counts`가 잡음, `CK-N1`). ③ `options_binding` 규칙 3에서 `HEADER.options`의 정확한 키 집합(`maxfev == 2000` 비-bool 정수)과 `END_RECORD.options_error` 키 존재+`None`(`null(er, "options_error")`)을 명시 확인하는 편이 엄밀하다(`CK-N1`).
- **Q3 (§4-5 P3·부분 기록 규칙과 `reil_c4_monitor.py` 실제 반환 꼴 일치)**: **기본 구조(`worker_loop:157–160` → `ev["structural"]`의 `{"task_id": tid, ..., "partial": _jsonable(s.partial)}` 및 `_states:165–177`의 `row["structural_partial"]`)는 일치한다.** 다만 `reil_c4_h.py:854`가 `fun=float(res.fun)`을 구조 중지 전에 기록하고 `_jsonable`/`_plain`이 `NaN`을 보존하므로, `partial` 안에 `NaN`이 들었을 때 파이썬 `==`가 `False`가 되어 정상 `structural_partial`을 거부한다 — P3과 판정기 규칙 7 모두 `_canon` 기반 동등 비교를 써야 하며, `RunnerA._not_started`(`:1114`) 줄에 `"structural"` 키가 없음도 규칙 7에서 처리해야 한다(`CK-IF2`).
- **Q4 (§6-1 시험의 틀린 구현 통과 가능성 및 '그 항목만 거짓'·걸린 번호 성립 여부)**: **대체로 정교하게 격리되어 있으나, 규칙 7 및 `one_partial`/`one_row`의 다중 파일 동기화가 빠지면 두 문제가 생긴다 (`CK-IF1`).** ① `test_t05_judge_start_match_refuses`의 `partial_x_base_and_x_first_changed`·`partial_no_call_with_value`가 `STORE_A`/`ROWS_A`만 바꾸고 `SUPERVISOR_A.jsonl` `structural[].partial`을 함께 바꾸지 않으면, 규칙 7b(부분 기록 시작점 검사)를 통째로 빼먹은 틀린 판정기도 규칙 7a(`SUPERVISOR_A ≠ STORE_A`)로 `failed_rule == 7`을 내고 통과한다. ② `test_t06_judge_options_binding_refuses`의 `one_partial`이 `SUPERVISOR_A.jsonl` `structural[].partial`을 함께 바꾸지 않으면 `start_match` 규칙 7도 거짓이 되어 `"options_binding 만 거짓"`이 깨진다(`one_row` 및 `start_match` 규칙 6·8 경우도 `STORE_A`+`ROWS_A` 동시 수정 필수). 나머지 38개 변조 경우와 `seal_manifest`(두 항목 모두 1)는 Judge v3 기존 15항목과 대조해 격리가 성립한다.
- **Q5 (RED 예상 오류 및 §6-2 누락으로 깨질 기존 시험)**: **전체 15개 시험 파일과 17개 스크립트를 전수 대조한 결과 §6-2 누락으로 깨질 기존 시험은 0건이다** (`test_reil_c4a.py`, `test_reil_c4_0b2.py`, `test_reil_c5_pilot.py`, `test_reil_c6_profile.py`, `test_c4a_callcount.py` 5파일 수정이 완전하며, `c4a_callcount.py`의 `_PY_FLAGS`가 `B`를 지원하고 `AE2`의 `os.kill(os.getpid(), 9)`도 `reconcile_bucket` 및 `K4 ≤ 5`와 충돌 없음 확인). RED 예상도 대부분 정확하며, `test_t06_front_identity`의 `AttributeError`만 테스트가 `prof.OPTS_V2`를 참조할 때 성립하고 문자열 리터럴로 `e3a.identity(..., gen=...)`를 호출하면 `TypeError`가 될 수 있음을 M1 기대 목록 확정 시 유의하면 된다(`CK-N2`).
- **Q6 (§7-2 무효·보류·멈춤의 §208 합치 및 §7-3 다시 세기 허점)**: **§7-2의 3분류(네 식별 불일치 또는 `TOOL_ERROR` 외 문제 → 무효 / `TOOL_ERROR`만·예외·타임아웃·보고서 파손 → 보류 / rc 2 → 멈춤·무효 아님)는 원장 §208 문안과 100% 일치한다.** §7-3(`AE4`)의 `dev/01–20` + `dev/INDEX.jsonl` 재계수도 정직한 실행기 운영 하에서는 우회 구멍이 없다. 다만 `run_stage.py` 구현 시 ① 게이트 보고서의 `kind`와 8개 check 이름 집합 명시 확인, ② 시작 기록조차 못 쓰고 죽은 개발 폴더에 단계 상한(1,800 s) 적용 및 단조 시계(`time.monotonic`) 기반 비음수·유한 경과시간 검증 + `INDEX.jsonl` flush/fsync를 덧붙이면 더 견고하다(`CK-N3`).
- **Q7 (§11 (가) 표 28줄 중 미닫힘 지적)**: **원장 §211 표의 28줄과 우리 창(`[A]`)의 v1 지적 8건(`CJ-IF1`–`CJ-IF4`, `CJ-N1`–`CJ-N4`)이 모두 요청서 v2에 반영되어 닫혔다.** 남은 것은 v2의 신규 규칙·신규 시험에서 발생한 소규모 조건 2건(`CK-IF1`–`CK-IF2`)뿐이다.
- **Q8 (§12 `AD1`·`AD2`·`AD3`·`AD5` 권고 및 단서 반대 여부)**: **4건 모두 권고와 단서에 반대하지 않는다 (전부 지지).** `AD1`(후보로만·순서 3 전 Phase A v2 미사용), `AD2`(지정 util 사본 `bdf78273…`과 합성 입력 한정·`test_reil_c5_pilot.py:478` 1건 명시·구현 승인 글 별도 기재), `AD3`(정확 경계값만 예외·이웃값 미적용), `AD5`(실제로 돌려받지 못한 강제 중단만 예외·돌려받은 부분 기록은 평가 수 0이라도 확인) 모두 타당하다.

---

## 4. 주장 L1–L6 검증 표

| ID | 판정 | 무엇으로 확인했는지 |
|---|---|---|
| **L1** | **확인함** | 원장 §211 표 28줄을 요청서 v2 §11 (가) 28줄 및 본문 각 절(§4–§9, §12)과 1:1 대조: 28/28 모두 반영 확인(`[A]` 8건 전부 닫힘, `[C]` 11건 전부 반영 자리 확인). |
| **L2** | **확인함 (실제 기록 대조) / 판정기 코드 미구현·시작점 칸 미포함 확인 못 함** | 표준 라이브러리 독립 스크립트로 `evidence/reil_c4a_20261208/run/`의 `HEADER`·`STORE_A`·`ROWS_A`·`SUPERVISOR_A`와 봉인 `NS`·배열 재검증: unit 77 일치, 미실행 22(`J_Vs` 전부 `ENDPOINT_GATE`), wave 12, 행 7,040, 감시 7칸 어긋남 0, 행 신원·`x0` 어긋남 0, `ROWS_A == STORE_A`(계획순) 일치, 이름순 대비 다른 unit 52/55·다른 행 6,656/7,040, `J0` 재계산 22/22 일치. 판정기 v4 코드는 미구현이며 2026-12-08 기록에는 시작점 7칸이 없음. |
| **L3** | **설계·계산 확인함 / 국소 보완 2건(`CK-IF1`, `CK-IF2`) · 코드 실행은 확인 못 함** | 요청서 §4-7·§9(7)과 `design_calc_v2.py`·`reil_c4_hb.py`·`reil_c4a_run.py` 대조. 두 작업/두 unit 맞바꿈 및 5종의 unit 숨김 탐지 구조와 §9(7)의 3가지 한계는 타당하나, `partial` 안의 신원 키 대조 및 `NaN`-안전 비교(`CK-IF2`), `waves==0` `not_run` 확인(`CK-N1`) 보완 필요. 실행은 미확인. |
| **L4** | **확인함 (수정 자리 누락 0 · 옛 경로 보존 확인)** | 17개 스크립트·15개 시험 파일·v3 초안 3파일 전수 심볼 스캔(`env_identity`, `cobyqa_options`, `publish_store_a`, `load_store_a`, `DRY_OPTIONS`, `FRAME_RELPATHS`, `FRAME_COPIES`, `IMPL_REQUEST`, `SEAL_MANIFEST_SHA256`, `-I` 자식). 옛 경로(C5·C4-E·`reil_c6_mutation_proof`) v1 보존, `test_c4a_callcount.py` 10줄 `-B` 바이트(`55,095 B`, `60b3e4aa…`)·`SCRIPT_D`(`204 B`, `9937e96f…`) 독립 일치, §5·§6-2 누락 자리 0 확인. |
| **L5** | **설계 수량 확인함 / 규칙 7·`one_partial` 동기화 보완 필요(`CK-IF1`) · 실행은 확인 못 함** | 요청서 §6-1(43함수·151이름·K1 합 371·T2 368), §6-3(2026-12-08 352 + 새 151 + C5 43 + C6 20 = 566, RED 390)을 AST·`NODEIDS_A.txt`로 독립 검증 일치. 단 `CK-IF1` 미반영 시 규칙 7a가 규칙 7b 누락을 가리고 `one_partial`이 M8에서 깨질 수 있음. 실제 RED/GREEN 실행은 승인 전 미확인. |
| **L6** | **§208·AE4 설계 합치 확인함 / 실행은 확인 못 함** | 요청서 §7–§8, 원장 §208·§212, `scripts/reil_c4a_env_gate.py`, `evidence/reil_c4_env_rebinding_20261223/01_gate.json` 대조. 무효·보류·rc 2 3분류와 `dev/01–20`+`INDEX.jsonl` 재계수 구조가 §208·`AE4`와 일치(`CK-N3` 구현 세목 권장). `run_stage.py`/`check_records.py` 미구현·미실행. |

---

## 5. 요청서 §11 중 자기 창(`[A]` · AGY) v1 지적 닫힘 표

| v1 지적 ID | §11 표 줄 | 핵심 내용 | 판정 | v2 확인 근거 |
|---|---|---|---|---|
| `[A] CJ-IF1` | 표 3 | C5 `test_reil_c5_pilot.py:46` `os._exit(7)` vs `c4a_callcount.py` 충돌 | **닫힘** | AE2 채택 · §6-2 `:46` `os.kill(os.getpid(), 9)` + `:301–305` 단언 추가 · `K4 ≤ 5` 및 `reconcile_bucket` 호환 확인 |
| `[A] CJ-IF2` | 표 4 · 21 | `test_reil_c4a.py:1462` 0평가 행 누락 · `_done` 로컬 계산 · `test_b0_1` 1-ULP | **닫힘** | §6-2 `:1462` 수정(v1 오기 `:1466` 교정) · `_done :75` 구현 미호출 로컬 계산 · `test_b0_1` `x_base[3]` vs `x_first[3]` 명시 |
| `[A] CJ-IF3` | 표 5 · 7 · 8 · 9 · 12 | 판정기 v4 `FRAME_RELPATHS`/`FRAME_COPIES` · 봉인 내부 해시 · 부분 기록 · 0평가 분기 · 옵션 6규칙 | **닫힘** | §4-7·§5·§6-1에 v4 목록 갱신 + `test_f2_frame_lists_agree`, 규칙 1·6·7, `options_binding` 1–6표 및 15변조 시험 반영 *(v2 신규 규칙 7·`one_partial` 세부 보완은 `CK-IF1`·`CK-IF2`로 별도 지적)* |
| `[A] CJ-IF4` | 표 13 · 18 · 19 · 20 · 21 | `_finish_a` 끝 옵션 재읽기 · `options_meta_a`/식별 거부 조건 · `_run_local` 순서/표지/래핑 · `row_integrity_a` 형 검사 | **닫힘** | §4-4 코드(`opts` 선행·`seen` 전용 표지·`run_local` 래핑 T7), §4-5 `_finish_a`(`try/except`+`options_error`)·4조건·엄격 형 검사, §4-6 `accepted`/모르는 `gen` 거부, §5 `:1834–1844` 반영 |
| `[A] CJ-N1` | 표 22 · 23 · 25 | `-B`/`-p no:cacheprovider` · 게이트 문제 목록 확인 · 개발 실행 캐시 분리 | **닫힘** | AE3(`test_c4a_callcount.py` 10줄 `-B`), §7-2 `-B -m pytest -p no:cacheprovider`·네 식별·문제 목록·§208 분류, AE4(§7-3 `TMPDIR`/`MPLCONFIGDIR` 분리) 반영 |
| `[A] CJ-N2` | 표 28 | `c4a_callcount.py:84` `_TARGET` 별칭 검사 제외 범위 주석 | **닫힘** | §9(12)에 명시 |
| `[A] CJ-N3` | 표 27 | `RHOBEG >= RHOEND` 전제 및 `AD3` 이웃 값 문서화 | **닫힘** | §4-3에 `main.py:983–988` 전제 및 `0.6000000000000001`·`5e-324` 설명 반영 |
| `[A] CJ-N4` | 표 28 | `HEADER["implementation_basis"]` 키 호환성 및 `AD2` 교차 참조 | **닫힘** | §4-5 `opts_path` 병기 명시 · §12 `AD2` 단서에 §6-3 및 `test_reil_c5_pilot.py:478` 명시 |

*(미닫힘 v1 지적 0건 → 옛 `CJ-` ID 승계 0건)*

---

## 6. 새 지적 목록 (`CK-`)

### 구현 전 조건 (`CK-IF1`–`CK-IF2` · 차단 `CK-B*` 0건)

#### `CK-IF1` — 판정기 변조 시험(`T5` 규칙 7 · `T6` `one_partial` / `one_row`)의 `SUPERVISOR_A`·`STORE_A`·`ROWS_A` 동시 수정 규격 누락
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md:257, 344, 355, 388, 392` (§4-7 규칙 7, §6-1 `test_t05_judge_start_match_refuses` · `test_t06_judge_options_binding_refuses`)
- **차단 여부**: **조건 (`ACCEPT_IF` — M1 시험 고정 전 필수 반영)**
- **내용**:
  1. **틀린 판정기 통과 위험(기준 `(c)`)**: §4-7 규칙 7은 (7a) `SUPERVISOR_A.jsonl` `structural[].partial` ↔ `STORE_A` `row["structural_partial"]`의 양방향 대응·내용 일치와, (7b) `structural_partial`에 대한 규칙 6(시작점·평가 수 0) 검사를 **같은 번호 `7`**에 묶어 두었다. `test_t05_judge_start_match_refuses`의 `partial_x_base_and_x_first_changed`와 `partial_no_call_with_value`가 `STORE_A.json`(+`ROWS_A.json`)만 바꾸고 `SUPERVISOR_A.jsonl`의 `structural[].partial`을 함께 바꾸지 않으면, **(7b)를 아예 구현하지 않은 판정기도 (7a) 불일치로 `failed_rule == 7`을 반환해 두 시험을 통과**한다.
  2. **M8 GREEN 단언 충돌 위험**: `test_t06_judge_options_binding_refuses`는 **`"options_binding 만 거짓"`**(즉 `start_match`는 참)을 단언한다. 그러나 `one_partial`이 `STORE_A.json`+`ROWS_A.json`의 `structural_partial.options_received`만 바꾸고 `SUPERVISOR_A.jsonl`의 `structural[].partial`을 함께 바꾸지 않으면 **`start_match` 규칙 7도 거짓**이 되어 시험이 M8 GREEN에서 확정 실패한다. 같은 원리로 `one_row` 및 `start_match` 규칙 6·8 변조도 `STORE_A.json`과 `ROWS_A.json`을 함께 고치지 않으면 `start_match` 규칙 5(`ROWS_A ≠ STORE_A`)가 먼저 걸린다.
- **고칠 것**: M1 시험 작성 전 §6-1에 다음을 명시 반영한다:
  - `start_match` 규칙 6·8 변조와 `options_binding` `one_row` 변조는 해당 행을 `STORE_A.json`과 `ROWS_A.json`에 동일하게 반영(및 `END_RECORD.store_publish.sha256` 갱신)한다.
  - `partial_x_base_and_x_first_changed`, `partial_no_call_with_value`, `one_partial` 세 경우는 `STORE_A.json`, `ROWS_A.json`, 그리고 `SUPERVISOR_A.jsonl`의 해당 `structural[].partial`을 **셋 다 동일하게 수정**한다. 아울러 규칙 7의 시작점·무호출 두 경우는 `reason`에 시작점/무호출 까닭이 들어 있는지(또는 규칙 7a 대응 vs 7b 시작점으로 세분)까지 단언해 (7a)가 (7b) 누락을 가리지 못하게 한다.
- **확인 방법**: M1 고정 시험 코드에서 위 세 변조가 세 파일을 함께 갱신하고 `reason`을 단언하는지 확인, M8 GREEN에서 `test_t05_judge_start_match_refuses` 26건과 `test_t06_judge_options_binding_refuses` 15건이 정확한 항목·번호로 모두 통과하는지 확인.

#### `CK-IF2` — §4-5 P3 · §4-7 규칙 7의 `NaN` 포함 `structural_partial` 비교(`_canon`), `supervise_called=False` 처리, `partial` 신원 키 대조 명시
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md:216, 257` (§4-5 P3, §4-7 규칙 7) · `scripts/reil_c4_h.py:854–875` · `scripts/reil_c4_monitor.py:129–139, 157–178` · `scripts/reil_c4a_run.py:197–216, 1114`
- **차단 여부**: **조건 (`ACCEPT_IF` — M1/M4 착수 전 필수 반영)**
- **내용**:
  1. **`NaN` 포함 정상 부분 기록 오거부 위험(기준 `(e)`)**: `scripts/reil_c4_h.py:854`는 `OptimizeWarning`(`:856`), `UnclassifiedTermination`(`:868`), `_assess`(`:875`) 구조 중지 전에 `fun=float(res.fun)`을 기록한다. COBYQA는 비유한 목적함수 값을 그대로 받으므로(`test_03_nonfinite`) 정상적인 `structural_partial`에 `fun: NaN`이 들어갈 수 있으며, `reil_c4_monitor.py:129` (`_jsonable`)와 `reil_c4a_run.py:197` (`_plain`) 모두 `float("nan")`을 보존한다. 파이썬 `entry["partial"] == row["structural_partial"]`은 `NaN`이 하나라도 있으면 **`False`**가 되어 정상 실행을 거짓으로 거부하며, 반대로 `True == 1`·`1 == 1.0`을 같다고 오수용한다.
  2. **`supervise_called=False` 감시 줄 처리**: `RunnerA._not_started`(`scripts/reil_c4a_run.py:1114`, `last_wave_not_started` 정상 경우)가 쓰는 `SUPERVISOR_A.jsonl` 줄에는 `"structural"` 키 자체가 없다. 판정기 규칙 7이 `ln["structural"]`을 무조건 읽거나 `list`를 요구하면 `last_wave_not_started` 정상 실행이 실패한다.
  3. **`partial` 신원 키 대조**: 규칙 5는 `COMPLETED` 행의 `run_id`·`unit`·`x0` 등을 대조하고 규칙 7은 `partial`의 예측 5칸과 `x_first`만 대조한다. `partial` 안의 `task_id`·`run_id`·`unit`·`x0`도 계획과 대조해야 `partial["x0"]`·`partial["run_id"]` 단독 변조를 놓치지 않는다(또한 `structural[]`의 `task_id`에서 `bool` 거부 및 중복 `task_id` 거부 명시).
- **고칠 것**: §4-5 P3과 §4-7 규칙 7에 ① `structural[].partial` ↔ `row["structural_partial"]` 비교를 `_canon` 정본 JSON 문자열 비교(`reil_c4a_run.py:216`, `design_calc_v2.py:148`과 동일)로 명시하고, ② 규칙 7에서 `supervise_called is False` 줄은 `"structural"` 키 부재(또는 빈 목록)와 해당 wave 행의 `structural_partial` 0건을 확인하며 `supervise_called is True` 줄은 `isinstance(..., list)`·항목 `dict`·`task_id` 비-`bool`·중복 금지와 `partial`의 `task_id`/`run_id`/`unit`/`x0` 계획 일치를 확인하도록 적는다.
- **확인 방법**: `test_t05_structural_partials_are_mapped` 또는 `test_t05_judge_accepts_normal_folders`에서 `fun: NaN`을 포함한 정상 `structural_partial`과 `last_wave_not_started`가 모두 통과하고, `partial` 신원 변조가 거부되는지 확인.

---

### 비차단 지적 (`CK-N1`–`CK-N3`)

#### `CK-N1` — §4-7 규칙 8 `waves == 0` 예외(`not_run`/`prep_exceeded`) 및 `options_binding` 규칙 3(`options_error` 키 존재·`maxfev`) 엄밀화
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md:259, 271, 392` (§4-7 규칙 8, `options_binding` 표 3, §6-1)
- **차단 여부**: **비차단**
- **내용**: (a) 규칙 8의 `waves == 0` 예외에서 `STORE_A.not_run == {}` 및 `END_RECORD.prep_exceeded is True`까지 함께 확인하면 `phase_a.start_match` 단독으로도 비정상 `waves == 0` 기록을 거부한다(전체 판정은 이미 `phase_a.counts`가 거부). (b) `options_binding` 규칙 3에서 `HEADER.options`의 정확한 키 집합(`maxfev == 2000`, 비-`bool` 정수)과 `null(er, "options_error")` (키 존재 및 `None`, 판정기 v3 `:125` `null` 규칙)을 명시하고, 가능하면 `END_RECORD.options_error`가 비-null 문자열인 변조도 시험에 추가하면 더욱 완결적이다.
- **고칠 것**: 판정기 v4 구현 시 위 두 단언을 포함(요청서 문구 보강 선택).
- **확인 방법**: 판정기 v4 코드 및 `test_t05_judge_without_checked_rows` / `test_t06_judge_options_binding_refuses` 확인.

#### `CK-N2` — §6-1 `test_t06_front_identity` RED 예외형 메모 및 `bool_in_vector` 양쪽 벡터 확인
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md:347, 384, 390` (§6-1)
- **차단 여부**: **비차단**
- **내용**: (a) `test_t06_front_identity`의 RED 예상은 `AttributeError`인데, 이는 시험 본문이 `prof.OPTS_V2` 등 새 상수를 참조할 때 성립한다(문자열 리터럴 `"cobyqa-opts-v2"`를 `e3a.identity(..., gen=...)`에 바로 넘기면 옛 `e3a.identity`에서 `TypeError`가 난다). M1 기대 목록 확정 시 실제 시험 코드의 예외형과 일치시키면 된다. (b) `test_t05_row_integrity`의 `bool_in_vector`가 `x_base`와 `x_first` 양쪽 모두에서 `bool` 거부를 검증하는지 구현 시 확인 권장.
- **고칠 것**: M1 RED 기대 목록 작성 시 정확히 맞춰 고정.
- **확인 방법**: M3 RED 기록과 M1 기대 목록 일치 확인.

#### `CK-N3` — §7-2 / §7-3 `run_stage.py` 게이트 스키마·개발 실행 크래시 시간 산정 세목
- **근거 위치**: `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md:474, 496` (§7-2, §7-3) · `scripts/reil_c4a_env_gate.py:400–438`
- **차단 여부**: **비차단**
- **내용**: (a) §7-2의 게이트 통과 판정 시 `rep.get("kind") == "C4A_ENV_GATE"`, 정확히 8개 검사 이름 집합(`pins`, `interpreter`, `deb`, `libc`, `records`, `installed`, `unlisted`, `seal`) 각각의 `ok is True` · `n_problems == 0` · `problems == []`, 최상위 `"tool_error" not in rep`을 확인하도록 `run_stage.py`에 고정한다. (b) §7-3의 개발 실행 재계수 시 `dev/INDEX.jsonl` 쓰기 직후 flush+fsync하고, 시작 기록을 쓰기 전에 중단된 폴더는 최대 단계 상한(1,800 s)을 쓴 것으로 산정하며, 경과 시간은 실행당 `time.monotonic()`(게이트+명령 합)으로 재고 음수·비유한 값은 거부한다.
- **고칠 것**: M0 `run_stage.py` 구현 및 자가 시험에 반영.
- **확인 방법**: M0 자가 시험 통과 및 `check_records.py` 확인.

---

## 7. 첨부 증거

- `VERDICT.json`: 판정·Q1–Q8·L1–L6·`[A]` v1 닫힘 8건·`CK-` 지적 구조화 JSON
- `PROMPT_RECEIVED.txt`: 전달받은 본문 원문 바이트 그대로 (`7,937 B`, SHA-256 `9f27105983483c0caf1b01ddbdbf84654bdde22f639e5a9ec5b528f3e066b5d2`)
- `SUPPLEMENT_RECEIVED.txt`: 전달받은 접근 보충 원문 바이트 그대로 (`3,443 B`, SHA-256 `d85f314ace4177ec99fd1082ad09f451d847de9bda8d570d2a37e612a411488f`)
- `evidence/IMPL_V2_CROSSCHECK.md`: 오프라인 머클 1–4 + 로컬 git 교차 대조 · 2026-12-08 실제 기록 독립 검증 · `AE1`–`AE4` 정적 대조 · `CK-IF1`/`CK-IF2` 코드 트레이스
- `evidence/TARGET_IDENTITIES.json`: 검증 대상 커밋·파일·2026-12-08 재계산·시험 수·`AE3` 바이트 기계 판독 요약
