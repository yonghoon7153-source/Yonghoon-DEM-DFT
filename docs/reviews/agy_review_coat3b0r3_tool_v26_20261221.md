[AGY 독립 리뷰] COAT3B0R3-TOOL-V26-1221 — HOLD
요청: docs/reviews/rebuttal_coat3b0r3_tool_v26_request_20261221.md

> **표지**: Antigravity 독립 반박 (Codex verified 아님) · `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · 등록 `coating_stage3b0_r3_7disk_baseline_20261216_v1` · study scope `STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2` · "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정" · "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)"
> **리뷰 핀**: `721925b6617e48bd0459d6b635ce8c29b4d1dce7` (가지 `claude/sdcp-dem-manuscript-si-pqwtv8` · 로컬 리뷰 가지 `agy/review-coat3b0r3-v26-1221`)
> **대상 지문**: `scripts/coating_mpm_stage3b0_r3.py` (299,810 B · sha256 `cd40cfbb2a60b9103f06db85ab9029df84b426b8dfaac3c664fea3a9c5375b27`) · `scripts/test_coating_mpm_stage3b0_r3.py` (548,575 B · sha256 `e69fb6dab460acca1437c69b964e34566a5bbb6d69d4f2e6a7cbb03f81bb7eda`) · `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` (32,147 B · sha256 `0f6c693d2e644334608fd17b1d7e9ded0e22bd74833d16b8970be497134f1bee` · md5=7467fae41dd19ff84f52952da505466f) · `docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt` (32,846 B · sha256 `09b728b0b0455335ca1b770a88bb83914cf6342d29f1378bbf37d91b7462428c`)
> **독립 증거**: `docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26.py` (sha256 `2957f5a9d13c6ba37fcd44d34a7e764a2d00112be7a0332a08454eabc5d7042b`) · 출력 `docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26_output.txt` (58줄 · 2회 연속 실행 바이트 일치 · rc 0 · stderr 0 B · sha256 `355e3d6a5f3bc0b78e1eea0ac9ea739faf76002ae9e4766335fef1d6cd16460e`)
> **실행 범위**: 등록 런 0 · 계산 서버 접속 0 · 실제 제출 0 · 동결 자산 · 기존 파일 무변경 (17/17 동결 자산 + 보충 v25 바이트 동일 확인)

## 결론 · 범위

- **판정**: **HOLD** (코팅 Stage 3B-0 r3 도구 v2.6 발사 전 승인 및 본 발사 진입 보류 · 최소 수정 v2.7 + 좁은 재확인 필요).
- **요약**:
  - v2.4 – v2.6 의 기존 지적 수정 자체는 탄탄하며 정직한 경로의 거짓 TECH 도 발견되지 않았다 (가벼운 시험 127 OK · 동결 r2 회귀 11 OK · 생성기 `--check` OK · 동결 17/17 + 보충 v25 바이트 동일 · v2.6 탐침 14/14 바이트 재현 `[직접 재현]`).
  - 그러나 v2.4 – v2.6 노트 · 등록 보충에 공시되지 않았고 **요약 판정 (`3B0_R3_TECH_HOLD` → `3B0_R3_PASS` 또는 결정론적 FAIL `3B0_R3_HOLD`) 을 직접 바꾸며 `verify_summary=True` · `--verify-out` rc 0 을 통과하는 새 P1 4건** (`R3V26-P101` – `R3V26-P104`) 을 직접 재현했다 `[직접 재현]`. 요청서 §6 기준 ("HOLD = 보고 숫자 · 주장이 바뀌는 새 P1 만") 에 따라 **HOLD** 로 판정한다.
  - 부가적으로 새 P2 3건 (`R3V26-P201` – `R3V26-P203`) 과 P3 2건 (`R3V26-P301` – `R3V26-P302`) 을 기록한다.

---

## 1. 새 결함 (P1 · P2 · P3)

모든 P1 · P2 · P3 의 재현 명령은 리포 루트에서 아래와 같다 (리포 읽기 전용 · 2회 바이트 일치):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B \
  docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26.py
```

### P1 (4건 — 차단)

#### `R3V26-P101` [P1] `classify_exception` 이 `wrapped_cause["type"] == "MemoryError"` 를 출처 · 꼴 · `lock_check` 대조 없이 신뢰하여 r3 도구 버그 · 불가 자리를 `TECH_RESOURCE` → `3B0_R3_PASS` 로 통과시킨다
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` `classify_exception` L1546–L1561 (`wc.get("type") == "MemoryError"` → `CLASS_TECH_RESOURCE`), `RECORD_FORM_RULES` L1627–L1630 (`wrapped_cause` 누락), `LockCheckRecorder` L1411–L1430 (`scripts/coating_mpm_stage3b_r2.py` L398–L403 의 `RuntimeError` 포장만 생성 · `build_receipt` L1852/L1931 의 `lock_check` 와 쌍).
- **반례 4종** (`docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26_output.txt` SECTION 2 `[직접 재현]`):
  1. `P101_1a_tool_bug_wrapped_mem`: r3 도구 자체 버그 (`type="ZeroDivisionError"`, `first_repo_module="scripts/coating_mpm_stage3b0_r3.py"`, `first_repo_line=1917`, `first_repo_function="run_r3_arm"`, `locked_core=False`, `timing="PRE_STEP"`, `lock_check={"called": 0, "cause": None}`) 에 `"wrapped_cause": {"type": "MemoryError"}` 를 붙임.
  2. `P101_1b_instep_async_place_wrapped_mem`: 잠긴 코어 `IN_STEP` `ZeroDivisionError` 를 동기 예외가 가질 수 없는 비동기 꼴 (5) 자리 `(None, None) @ steps_done=0` 에 두고 `"wrapped_cause": {"type": "MemoryError"}` 를 붙임 (`classify_exception != CLASS_TECH_ARM` 이 되어 L2620 `asynchronous=True` 로 v2.5 좁은 자리 가드까지 우회).
  3. `P101_1c_runrecord_only_tool_bug_wrapped_mem`: 영수증 없는 실행 기록만 (`receipt=None`, `cause="EXCEPTION"`, r3 도구 버그) 에 `"wrapped_cause": {"type": "MemoryError"}` 를 붙임 (`_run_one_worker` L5352 는 `lock_cause` 를 넘기지 않으므로 쓰개가 절대 쓸 수 없는 조합).
  4. `P101_1d_malformed_wrapped_cause_twice`: 잠긴 코어 `IN_STEP` `ArithmeticError` 에 `"wrapped_cause": "NOT_A_DICT_OR_NONE"` (dict 도 None 도 아님) 를 2회 반복.
- **기대 vs 실제**:
  - **기대** (등록 초안 L342 · L350 · L351): 1a–1c 는 r3 도구 오류 또는 기록 훼손 → `TECH_TOOL` (`FIX_TOOL_NEW_PIN`) · 같은 핀 시도 2 와 묶이면 `TECH_TOOL_RERUN_IN_SAME_PIN` → `3B0_R3_TECH_HOLD`; 1d 는 기록 훼손 → `TECH_TOOL` → `3B0_R3_TECH_HOLD`.
  - **실제 (v2.6)**: 1a · 1b · 1c 모두 시도 1 = `TECH_RESOURCE` (`tech_reasons_tool=[]`) → 같은 핀 깨끗한 시도 2 와 합쳐 **`verdict="3B0_R3_PASS"`, `verify_summary=True`, `--verify-out rc=0`**. 1d 는 **`arm_class="FAIL"`, `deterministic_fail=True`, `verdict="3B0_R3_HOLD"`, `--verify-out rc=0`**.
- **수정 방향**: `RECORD_FORM_RULES` 에 `wrapped_cause` 규칙 (`None` 또는 `LockCheckRecorder` 의 5키 `{type, first_repo_module, first_repo_line, first_repo_function, message}` 정확 일치 + `_name_form` · frame 검사) 추가, 영수증 경로에서 `rec["lock_check"]` (`called >= 1`, `cause == ex["wrapped_cause"]`) 대조, `classify_exception` 의 `wrapped_cause` `MemoryError` 분기는 `ex["type"] == "RuntimeError"` ∧ `first_repo_module == "scripts/coating_mpm_stage3b_r2.py"` ∧ `timing == "PRE_STEP"` (그리고 `receipt is not None`) 일 때만 허용.

#### `R3V26-P102` [P1] `ex["type"]` (`attribute_exception` L1529) 이 `RECORD_FORM_RULES` 에서 빠져 쓰개가 쓸 수 없는 예외 이름들이 결정론적 FAIL · `3B0_R3_PASS` · TECH 요약 원문 노출을 만든다
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` `attribute_exception` L1529 (`"type": type(exc).__name__`), `RECORD_FORM_RULES` L1627–L1630 (`python_cause_type` L1537 만 `_name_form` 으로 검사하고 바로 위의 `type` 을 누락), `identity_complete` L2413, `_cause_exception_ok` L3128, `_tech_summary` L4641 + L3520.
- **반례 8종** (`docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26_output.txt` SECTION 3 `[직접 재현]`):
  - 잠긴 코어 `IN_STEP` 예외 (영수증 + 실행 기록 일치) 의 `ex["type"]` 에 `"   "` (공백만) · `"Value Error"` · `"Zero\nDivision"` · `"ArithmeticError\u200b"` (ZWSP) · `"\uff36\uff41\uff4c\uff55\uff45\uff25\uff52\uff52\uff4f\uff52"` (전각) · `"123"` · `"P_bar_W 500 PASS"`, 그리고 영수증 없는 실행 기록만 (`receipt=None`) 의 `"bad\ntype\u200b!"`.
- **기대 vs 실제**:
  - **기대** (등록 초안 L350 · L351 · L361 · `R3RC5-P102` 와 같은 기준): `type(exc).__name__` 이 쓸 수 없는 이름 → `TECH_TOOL` (`EXCEPTION_PLACE_NOT_ON_SCHEDULE:TYPE`) · 1회+깨끗 시도 2 = `3B0_R3_TECH_HOLD` · 2회 반복 = `3B0_R3_TECH_HOLD` · TECH 요약 사유 칸에 임의 원문 노출 없음.
  - **실제 (v2.6)**: 7종 모두 1회+깨끗 시도 2 → **`verdict="3B0_R3_PASS"`, `--verify-out rc=0`**; 7종 + 실행 기록만 2회 반복 → **`deterministic_fail=True`, `verdict="3B0_R3_HOLD"`, `--verify-out rc=0`**; 1회 단독 TECH 요약에서 `arms.<id>.reasons` 에 **`"EXCEPTION:P_bar_W 500 PASS:IN_STEP"`** 원문 그대로 노출 (등록 L361 위반 · v2.4 `fbc310f89` 가 막은 `env_change_reason` 노출과 같은 부류).
- **수정 방향**: `RECORD_FORM_RULES` 에 `("exception", "type", ...)` 추가 (None 불가, `_name_form(v)` 필수), `_tech_summary` / L3520 에서 `_name_form` 밖의 `type` 은 코드 토큰으로 치환.

#### `R3V26-P103` [P1] `classify_attempt` L3456 이 dict 아닌 `core_result_raw` (`["CORRUPT"]` 등) 를 `None` 으로 묵인하고, `core is None` 예외 영수증의 상위 훼손 칸도 검사하지 않는다
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` `classify_attempt` L3456 (`core = rec.get("core_result_raw") if isinstance(rec.get("core_result_raw"), dict) else None`) · L3566–L3569 (예외 영수증 조기 반환), `build_receipt` L1812 · L1835–L1840.
- **반례 3종** (`docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26_output.txt` SECTION 4 `[직접 재현]`):
  1. `P103_corrupt_core_instep`: 잠긴 코어 `IN_STEP` `ArithmeticError` 영수증 (비유한 기록 0) 에 `core_result_raw=["CORRUPT"]`.
  2. `P103_corrupt_core_prestep_sig`: `PRE_STEP` `TerminationSignal` 영수증 (비유한 기록 0) 에 `core_result_raw=["CORRUPT"]`.
  3. `P103_corrupt_top_fields_core_none`: `core_result_raw=None` 인 `IN_STEP` `ArithmeticError` 영수증에 `pinch_dwell_completed=True`, `steps_done=-999`, `sim_time="GARBAGE"` (`build_receipt` L1835–L1839 는 `core is None` 일 때 항상 `False, None, None, None, None` 만 기록).
- **기대 vs 실제**:
  - **기대** (등록 초안 L350 · v2.4 `R3R3-P201` 의 `malformed core` 거부 원칙): `core_result_raw` 가 `None` 도 `dict` 도 아니거나 `core is None` 인데 상위 요약 칸이 모순이면 `TECH_TOOL` → `3B0_R3_TECH_HOLD`.
  - **실제 (v2.6)**: `signal_cut_step` (L2916) 은 신호 면제가 필요한 비유한 기록이 있을 때만 `core_result_raw` 형을 검사한다. 비유한 기록이 없으면 1 · 3 의 2회 반복 = **`deterministic_fail=True`, `verdict="3B0_R3_HOLD"`, `--verify-out rc=0`**, 1 · 2 · 3 의 1회+깨끗 시도 2 = **`verdict="3B0_R3_PASS"`, `--verify-out rc=0`**.
- **수정 방향**: L3456 에서 `rec.get("core_result_raw") is not None and not isinstance(rec.get("core_result_raw"), dict)` 이면 `CORE_RESULT_NOT_A_DICT` (`TECH_TOOL`) 추가; `core is None` 분기에서 `pinch_dwell_completed is False` 및 `steps_done` · `sim_time` · `elapsed_s` · `ms_per_step` 모두 `None` 임을 검사.

#### `R3V26-P104` [P1] `software_key_change_problems` 가 `software_key_norm` (모든 유니코드 공백 제거) 뒤에 꼴 검사를 돌려 줄바꿈 · 탭 · 전각 공백 (`U+3000`) · 줄 구분자 (`U+2028`) 가 든 훼손 열쇠로 첫 판 FAIL 을 지우고 `3B0_R3_PASS` 를 통과시킨다
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` `software_key_change_problems` L1782–L1785 (`software_key_norm` 호출 뒤 `record_form_problems("software_key", rec)` 실행) · `docs/reviews/coating_stage3b0_r3_run_20261216/v26/notes.md` §9 해석 3 (W25 · `test_123` L8109).
- **반례 6종** (`docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26_output.txt` SECTION 5 `[직접 재현]`):
  - 첫 판 = R1 `TECH_ARM` + R3 과학 `FAIL` (`LA_A_SUM_LIMIT`) + 나머지 7 OK (`old_verdict="3B0_R3_TECH_HOLD"`, `TECH_TOOL` 없음). 둘째 판 9팔 OK 의 `env_key` (`env` 와 일치) 를 아래 훼손 문자열로 설정:
    - `new.python_version = "3.11.0\n"`
    - `new.python_version = "3\n.\t11\r.\u30000"` (줄바꿈 · 탭 · CR · 전각 공백 `U+3000`)
    - `new.numpy_version = "2 . 5 . 4\u2028"` (공백 · 줄 구분자 `U+2028`)
    - `new.blas_name = "open\nblas64"` (+ `python_version="3.11.0"`)
    - `new.blas_version = ["0\u3000", "3\t", "27\n"]`
    - `old.python_version = "3.10.20\n\u3000"` + 정직한 `new.python_version = "3.11.0"`
- **기대 vs 실제**:
  - **기대** (등록 초안 L350 · L363 · `R3RC5-P103` 기준): `env_record()` 는 `python_version` · `numpy_version` · `blas_name` · `blas_version` 에 줄바꿈 · 탭 · 공백 · `U+3000` · `U+2028` 을 쓰지 않는다. 따라서 이는 바뀐 환경이 아니라 기록 훼손 → `SOFTWARE_KEY_FORM:<old|new>.<field>` · 사전 허가 `allowed=False` · 사후 `3B0_R3_TECH_HOLD`.
  - **실제 (v2.6)**: 6종 모두 **`pre_allowed=True`, `pre_errors=[]`, `final_verdict="3B0_R3_PASS"`, `verify_summary=True`, `--verify-out rc=0`** — 첫 판 R3 과학 `FAIL` 이 지워지고 `PASS` 로 판정된다.
  - **v2.6 해석 3 검토**: `docs/reviews/coating_stage3b0_r3_run_20261216/v26/notes.md` §9 해석 3 (W25) 은 `"정직한 옛 열쇠 + 끝 공백"` 을 대조로 통과시키려 정규화 뒤 꼴 검사를 택했으나, 정직한 `env_record()` 는 끝 공백 자체를 쓰지 않으며, `str.split()` 이 `\n` · `\r` · `\t` · `U+2028` · `U+3000` 까지 모두 지워 `R3RC5-P103` 의 "쓰개가 쓸 수 없는 글자 거부" 원칙을 직접 깨뜨린다.
- **수정 방향**: `record_form_problems("software_key", raw_rec)` 를 정규화 전 원문 `k_old` · `k_new` 에 적용 (v2.5 의 공백 정규화 동일 판정을 앞에 두어 이유 순서를 유지하더라도, 공백 제거 후 달라진 훼손 열쇠는 원문 꼴 검사에서 반드시 거부). `test_123` L8109 · W25 기대를 거부로 전환.

---

### P2 (3건 — 비차단 · v2.7 동시 정리 권고)

1. **`R3V26-P201` [P2] `POST_LOOP` `postloop_derived` (`R2_POSTLOOP_FIELD_LINES` L1469–L1472) 가 예외 형 (`TypeError`) · 함수 이름 (`run_stage3b_r2_cluster_arm`) · `calls > 0` 을 확인하지 않는다** (`docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26_output.txt` SECTION 6 `[직접 재현]`):
   - 반례: `POST_LOOP`, `scripts/coating_mpm_stage3b_r2.py` L593, `type="ZeroDivisionError"`, `first_repo_function="_verify_locked_upstream_hashes"`, `real_projection_calls=0` + `core_return` `u_el_release_start_per_disk[0]` 기록 → 기대 `TECH_TOOL`, 실제 **`TECH_ARM` (`tool=[]`)**. (해당 필드의 실제 비유한 `core_return` 기록이 함께 필요하므로 P2.)
2. **`R3V26-P202` [P2] `core is None` 예외 영수증에서 관측기 세는 칸의 전역 상한 (`calls <= planned_steps` · `extra <= 2*calls + 2` · `calls_by_phase` 키 ⊆ 단계표 · `calls == 0 ⇒ calls_by_phase == {}`) 이 비어 있다** (`docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26_output.txt` SECTION 6 `[직접 재현]`):
   - 반례: `PRE_STEP` 신호 + `python_cause_type="ArithmeticError"` + `real_projection_calls=10**12` (계획 걸음 105,319 의 ~10⁷배) → 시도 2 OK 와 합쳐 `3B0_R3_PASS` (`vrc=0`); `PRE_STEP` 신호 + `calls_by_phase={"BOGUS_PHASE": 0}` → `3B0_R3_PASS`; `IN_STEP` `steps_done=5` + `extra_observation_calls=999999` · `calls_by_phase={"HOLD_FREE": 100000, "BOGUS_PHASE": 500}` 2회 → `3B0_R3_HOLD` (`det=True`). (`docs/reviews/coating_stage3b0_r3_run_20261216/v26/notes.md` §10 L239–L240 에 일부 한계가 공시돼 있어 P2 로 분류.)
3. **`R3V26-P203` [P2] Python ≥ 3.14 PEP 649 `__annotate__` 합성 코드 이름이 `module_code_names` 에 없다** (`[직접 재현]` — Python 3.14.10 vs Python 3.12.3 비교):
   - `LOCKED_CORE_FILES` 15개 파일을 실제 `compile()` 하여 얻은 `co_name` 집합과 `module_code_names()` 를 대조한 결과, Python 3.12.3 에서는 차이 `0건` (`{}`) 이나 Python 3.14.10 에서는 6개 파일 (`scripts/coating_mpm_stage3a.py`, `scripts/coating_mpm_stage3b.py`, `scripts/coating_mpm_stage3b_r2.py`, `scripts/coating_mpm_impact_pilot.py`, `scripts/coating_mpm_cluster_stage2b.py`, `scripts/coating_mpm_cluster_stage2c.py`) 에서 `["__annotate__"]` 가 누락됨을 직접 확인 (`docs/reviews/coating_stage3b0_r3_run_20261216/v26/notes.md` §11 L251 `[추정]` 을 실측 확인). 계산 서버 Python 3.10.20 에는 영향이 없어 P2.

### P3 (2건 — 관찰)

1. **`R3V26-P301` [P3]** `_name_form` (L1670–L1674) 이 Python 예약어 (`"None"`, `"True"`, `"class"`) 와 ZWNJ/ZWJ (`U+200C` · `U+200D`, `docs/reviews/coating_stage3b0_r3_run_20261216/v26/notes.md` §11 L250 기 공시) 를 통과시킨다 (`docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26_output.txt` SECTION 6: `_name_form("None") == True`, `_name_form("KeyError\u200c") == True` `[직접 재현]`). `not keyword.iskeyword(v)` 추가가 안전하다.
2. **`R3V26-P302` [P3]** `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` 의 `exact_state` 는 `CANCELLED+` · `OUT_OF_MEMORY+` 같은 `+` 접미사를 미확인 상태로 거부한다 (fail-closed · `docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26_output.txt` SECTION 7 `[직접 재현]`). 계산 서버 실제 Slurm `sacct -n -X -P -o State` 의 정확한 출력 꼴은 `[미확인]` 이므로 사전 점검 시 실제 1줄 확인을 권고한다.

---

## 2. 지난 항목 닫힘 판정 (요청서 §1 · §2 전수)

| 원장 항목 | 판정 | 근거 (`[직접 재현 · 원자료 대조]`) |
|---|---|---|
| `R3V23-P101` (`6a0e89dad`) | **닫힘** | 사전 · 사후 단일 `env_change_eligibility` 확인 · 옛 판 HOLD / `TECH_TOOL` 양쪽 거부 (SECTION 7 · `test_95`/`97`) |
| `R3V23-P102` (`6a0e89dad`) | **닫힘** | 승인 교체 = 시도 2 단독 판정 · 단독 타 환경 OK/FAIL 모두 `TECH_TOOL` (`test_96`/`98`) |
| `R3V23-P103` (`b6372caf4`) | **닫힘** | `step_kind_problems` · `W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE` · `observer_kind_possible` (`test_106` · 탐침 14/14 SAME) |
| `R3V23-P104` (`5da001b89` + v2.6 메모) | **부분** | 이름 붙은 v2.3/RC4/RC5-01 꼴은 닫힘 (RC5-01 이 `calls <= steps_done` 우회를 닫는다는 해석 타당). 단 새 P1 `R3V26-P102` (`ex["type"]`) · `R3V26-P103` (`core_result_raw` 비-dict) 이 반복 증거 훼손 경로를 남김 |
| `R3V23-P105` (`b6372caf4`) | **닫힘** | `observer_twin_problems` · `_row_is_max`/`_row_max_problems` (`test_108`) |
| `R3V23-P106` (`37db5ed10`) | **닫힘** | `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` `exact_state` 22개 변형 문자열 전부 기대대로 분리 (SECTION 7 · `test_100`/`101`) |
| `R3V23-P201` (`a12dd87c4`) | **닫힘** | `wall_s`/`env`/`code_sha256` 아래 `gates` 숨김 시 `verify_summary` 거짓 · `make_bundle` rc 2 `STOP` (SECTION 7) |
| `R3V23-P202` (`a12dd87c4`/`baf3914f5`) | **닫힘** | `env_key.python_version={}` → `TypeError` 없이 구조화된 `3B0_R3_TECH_HOLD` (SECTION 7) |
| `R3V23-P301` (`b029f4fd7`/`59b26291f`) | **닫힘** | Codex 경계 변이 4건 (`read_probe` · `postloop_derived` · `record_receipt_problems`) `test_105`/`114` 로 고정 |
| `R3V23-Q701` (`a12dd87c4`) | **닫힘** | `env_key_problems` 결측 · 공백 · `'미기록'` → `CHECK_R3_STOP_ENV_KEY` rc 2 (SECTION 7 · `test_104`) |
| `R3R3-P201` (`15c4e0a93`) | **닫힘** | 신호 면제를 `IN_STEP` 잘린 호출 하나에 엄격 결합 (`test_109`/`110` · 탐침 14/14 SAME) |
| `R3R3-P301` (`59b26291f`) | **닫힘** | `IN_STEP` 신호 시험 · M55 변이 포착 (`test_109`/`110`) |
| `R3FX-P301` (`15c4e0a93`) | **닫힘** | `pinch_pairs` 단일 튜플 추가 · 보고 읽기 (`test_111`/`112`) |
| `R3RC4-P101` (`5da001b89` + `6f7d9692e`) | **부분** | 시간표 자리 집합 · `PRE_STEP` 0호출 · RC5-01/02 이름 붙은 사례는 닫힘. 단 `R3V26-P101` (`wrapped_cause` 로 비동기 꼴 (5) 우회) · `R3V26-P102` (`ex["type"]`) 가 남음 |
| `R3RC4-P102` (`397e58124` + v2.6 메모) | **부분** | 공백만 다른 열쇠 · 불완전 옛 열쇠 · RC5-03 비ASCII 사례는 닫힘. 단 `R3V26-P104` (바뀐 열쇠 안 `\n`/`\t`/`U+3000`/`U+2028`) 가 남음 |
| `R3RC5-P101` (`6f7d9692e`) | **닫힘** | 세 관측기 계수기 (`real_projection_calls` · `extra_observation_calls` · `calls_by_phase`) 3개 호출처 일괄 검사 (SECTION 7 · `test_120`/`121`) |
| `R3RC5-P102` (`6f7d9692e`) | **부분** | `first_repo_frame` · `first_repo_function` · `locked_core` · `python_cause_type` 은 닫힘 (SECTION 7). 단 같은 예외 레코드의 `type` (`R3V26-P102`) · `wrapped_cause` (`R3V26-P101`) 누락 |
| `R3RC5-P103` (`6f7d9692e`) | **부분** | ZWSP · BOM · 전각 · 타 문자 숫자 · BLAS `.`+`-` · BLAS 대소문자는 닫힘 (SECTION 7). 단 정규화 뒤 검사 때문에 `\n`/`\t`/`U+3000`/`U+2028` 통과 (`R3V26-P104`) |
| `R3RC5-P301` (`6f7d9692e`) | **닫힘** | `first_repo_function` · `locked_core` 꼴 검사 추가 (`test_122`/`126`) |
| `R3T-P102` (v2.6 메모) | **닫힘** | 세 관측기 계수기 + `row_problems` / `crosscheck` 닫힘 (`per_phase.*` 예외 영수증 경계는 P2 `R3V26-P202` 로 분리) |
| `R3T-P107` · `P109` · `P110` · `R3PA-P202` | **닫힘** | 남은 칸 (`R3V23-P101`/`P102`/`P106`/`P201` · Q2) 이 v2.4 에서 모두 닫힘 → 함께 닫힘 처분 타당 |
| `R3PA-P302` · `R3PA-P304` · `R3R2-P203` (나머지) · P3 열린 항목 6건 | **알려진 한계 유지** | v2.4 `nonfinite_dropped_by_source` 기록 보강 확인 (`R3PA-P304`), 나머지는 비차단 알려진 한계로 타당 |

---

## 3. 요청서 §4 질문 (Q1–Q5) 답변

- **Q1 (거짓 TECH — `exc_place_probe3` `'PRE_STEP signal, honest'`)**:
  - 계산 서버 Python 3.10.20 기준으로 v2.6 기록 꼴 검사가 정직한 실행을 TECH 로 만드는 경로는 **발견되지 않았다 (`0건`)** `[직접 재현 · 원자료 대조]`.
  - `exc_place_probe3` 의 `calls=None` (세는 칸 없는 관측기 dict) 은 **정직한 일꾼이 절대 쓸 수 없는 꼴**이다: `run_r3_arm` L1924 는 항상 `obs.report(core)` 를 넘기며 `report()` L1259–L1263 이 세 칸을 무조건 채운다; `_run_one_worker` L5344–L5349 는 `run_r3_arm` 밖 `TerminationSignal` / `MemoryError` 에서 영수증을 아예 쓰지 않고 실행 기록만 남기며, L5353 은 `report=None` (`OBSERVER_MISSING`) 을 쓴다. 따라서 `docs/reviews/coating_stage3b0_r3_run_20261216/v26/notes.md` §9 해석 1 은 타당하다 (SECTION 7 `Q1_PRE_STEP_OBSERVER`: `honest_zero_report="TECH_RESOURCE"`, `partial_no_counters="TECH_TOOL"`, `observer_none="TECH_TOOL"`).
  - 단, 미래 Python ≥ 3.14 에서는 PEP 649 `__annotate__` 누락 (`R3V26-P203`) 이 잠재 거짓 TECH 요인이 되므로 기록해 둔다 `[직접 재현]`.
- **Q2 (등록 문장 — 보충 v25 + v2.6 §12 제안 ①②③)**:
  - **보충 v25 두 문장 + §3 한계**: 취지 타당. 단 `R3V26-P104` 수정과 맞물려 *"공백만 다른 열쇠 = 같은 환경 (거부)"* 가 *"다른 글자가 바뀌면 공백 · 줄바꿈이 든 훼손 열쇠도 허용"* 으로 읽히지 않도록 원문 꼴 요구를 명시해야 한다.
  - **v2.6 §12 제안 ① (L350 꼴 · 범위 · 글자 예시)**: 보충 문서에 채택 권고 (P2 · 문서). v2.7 수정 뒤 `exception.type`, `exception.wrapped_cause`, 비-dict `core_result_raw` 도 예시에 포함.
  - **v2.6 §12 제안 ② (L363 BLAS 대소문자 + 쓸 수 없는 글자 거부)**: 채택 권고 (P2 · 문서). "모든 공백 제거 뒤 꼴 검사" 대신 **원문 열쇠가 기록기 꼴(공백 · 줄바꿈 · 서식 · 전각 불가)일 것** 으로 적는다 (`R3V26-P104` 해소).
  - **v2.6 §12 제안 ③ (공백만 다른 두 열쇠 사유의 칸 이름 여부)**: 이 사유 코드 이름만 위해 도구를 고칠 필요는 없고 보충에 현재 순서를 적는 것 (P3) 으로 충분하다 (v2.7 수정 시 원문 꼴 우선으로 통일하면 자연스럽게 칸 이름도 붙는다).
- **Q3 (한계 등급 — §2)**:
  - 요청서 §2 에 공시된 한계 (`docs/reviews/coating_stage3b0_r3_run_20261216/v26/notes.md` §10–§11, `R3PA-P302`/`P304`, `R3R2-P203` 나머지, P3 열린 항목 6건) 는 모두 **알려진 한계 (P2 · P3) 로 수용 가능**하다.
  - 반면 새 P1 4건 (`R3V26-P101` – `R3V26-P104`) 은 §2 에 공시되지 않은 (또는 `R3V26-P104` 처럼 해석 3 이 `R3RC5-P103` 과 정면 충돌하는) **차단 P1** 이다.
- **Q4 (계산 서버 Python 3.10.20 / NumPy 1.26.4 호환성)**:
  - **정적 · AST 점검** (`[직접 재현 · 원자료 대조]`): `scripts/coating_mpm_stage3b0_r3.py` 에 Python 3.11+ 전용 AST 노드 `0건` (`TryStar`/`TypeAlias` 등 없음), Python 3.11+/NumPy 2.x 전용 API 없음 (`math.ulp` Py 3.9+, `np.show_config(mode="dicts")` NumPy 1.26.0+). Python 3.10 의 내포 프레임 (`<listcomp>` 등) 도 `module_code_names` 에 모두 포함된다.
  - **실제 서버 `env` 대조** (`docs/data/coating_stage3b0_c0_diag_20261215/return_412184/C0D_D7_C36_DT36H_S101/diag_receipt.json` `[직접 재현 · 원자료 대조]`): `python_version="3.10.20"`, `numpy_version="1.26.4"`, `blas_name="openblas64"`, `blas_version=["0", "3", "23", "dev"]` → `software_key_complete=True`, `record_form_problems("software_key", ...)=[]` (**0 오류**).
  - **유니코드 판 차이 (3.10 Unicode 13.0 vs 3.13 Unicode 15.1)**: 리포 코드 · 내장 예외 · 버전 문자열은 모두 ASCII 이므로 `str.isidentifier` · NFKC · 명시적 ASCII 정규식 (`[0-9A-Za-z...]`) 이 동일하게 동작한다 `[추론 · 원자료 대조]`.
  - **사전 점검 주의 (`[원자료 대조 · 미확인]`)**: 위 C-0 영수증 `env` 에는 `blas_core` · `cpu_model` 이 없으며, 계산 서버 Python 3.10.20 환경에 `threadpoolctl` 이 설치돼 있는지는 **`[미확인]`** 이다. 미설치 시 v2.4 `--check` 가 의도대로 `CHECK_R3_STOP_ENV_KEY` (`ENV_KEY_INCOMPLETE:blas_core`, rc 2) 로 정지한다.
- **Q5 (다음 범위 — v2.7 최소 범위)**:
  - r2 HOLD 봉인 확인 · 발사 전 점검으로 바로 넘어가지 않고, **최소 수정 v2.7** (시험 먼저 · 동결 17 + 등록 초안 0 바이트) 을 만든 뒤 **좁은 재확인**을 거친다:
    1. **필수 (차단 P1 4건)**: `R3V26-P101` (`wrapped_cause` 꼴 · `lock_check` 일치 · `RuntimeError`+`r2`+`PRE_STEP` 한정) · `R3V26-P102` (`ex["type"]` `_name_form` 필수 + TECH 요약 정제) · `R3V26-P103` (비-dict `core_result_raw` 거부 + `core is None` 상위 칸 불변식) · `R3V26-P104` (`software_key_change_problems` 원문 꼴 검사, W25/해석 3 반전).
    2. **권고 (같은 작은 패치에 함께 정리 가능)**: `R3V26-P201` (`postloop_derived` L593–612 `TypeError`+함수명) · `R3V26-P202` (예외 영수증 관측기 전역 상한) · `R3V26-P203` (Py 3.14 `__annotate__`) · `R3V26-P301` (`not keyword.iskeyword`).
  - v2.7 좁은 재확인 GO 이후 → r2 HOLD 봉인 확인 (등록 Q13) → 계산 서버 `--check` (`threadpoolctl` · 실제 `sacct` 출력 꼴 확인 포함) → 사전 탐침 순서로 진행한다.

---

## 4. 돌린 명령 · 확인 요약

| 검사 | 환경 · 실행 요약 | 결과 |
|---|---|---|
| 생성기 `--check` (`scripts/make_coating_stage3b0_r3_block.py --check`) | 격리 `/tmp` 아카이브 (`721925b66`) · Python 3.14.10 · NumPy 2.5.4 | `CHECK_OK r3_block.txt md5=7467fae41dd19ff84f52952da505466f pins=20` · rc 0 `[직접 재현]` |
| 가벼운 시험 묶음 (`S3R3_SKIP_HEAVY=1 USER=tester python -B -m unittest scripts.test_coating_mpm_stage3b0_r3`) | 격리 `/tmp` 아카이브 · 스레드 1 | `Ran 127 tests in 79.120s — OK (skipped=1)` `[직접 재현]` |
| 동결 r2 회귀 (`USER=tester python -B -m unittest scripts.test_coating_mpm_stage3b_r2`) | 격리 `/tmp` 아카이브 · 스레드 1 | `Ran 11 tests in 71.245s — OK` `[직접 재현]` |
| 동결 17 + 보충 v25 대조 (`docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/scripts/frozen17_v26.sh`) | 작업 트리 (`721925b66`) | `17 / 17 SAME` + 보충 v25 `SAME` (diff 0줄) `[직접 재현]` |
| v2.6 탐침 14건 바이트 재현 (`docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/scripts/run_evidence.sh <tmp> probes_final`) | `91e34a43f` (= `721925b66` 도구 · 시험 · 실행기 · 블록 diff 0줄) · Python 3.14.10 | 14/14 `SAME` + `docs/reviews/coating_stage3b0_r3_run_20261216/v26/evidence/probes_final_copy_v26.txt` `SAME` · rc 0 `[직접 재현]` |
| 잠긴 코어 15개 파일 `compile()` vs `module_code_names()` 대조 | Python 3.12.3 vs Python 3.14.10 | Py 3.12.3: 차이 `{}` · Py 3.14.10: 6개 파일 `["__annotate__"]` (`R3V26-P203`) `[직접 재현]` |
| 독립 결정론 반례 스크립트 (`docs/reviews/agy_coat3b0r3_tool_v26_evidence_20261221/verify_coat3b0r3_v26.py`) | 2회 연속 실행 (`-B`, 스레드 1) | `DETERMINISTIC=YES` · rc 0/0 · stderr 0/0 B · 58줄 바이트 일치 `[직접 재현]` |
| 미실행 항목 | 무거운 `test_39` · 59개 변이 전수 · 계산 서버 Python 3.10.20 실행 · 실제 Slurm `sacct` | `[미확인]` (요청자 보고: `test_39` OK · 변이 58/59 N00 생존 `[요청자 보고]`) |
