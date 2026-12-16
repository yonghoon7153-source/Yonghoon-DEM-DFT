# Antigravity 독립 반박 리뷰 — 코팅 Stage 3B-0 r3 도구 · 실행기 · 시험 (COAT3B0R3-TOOL-RECHECK-1216)

> **표지**: **Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 `claude/stoic-knuth-NObVQ-backup` @ `ce67ef778`)** · `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `posthoc_amendment: true` · `amendment_id: G3B0-R3-LA-C2` · 요청서 `docs/reviews/rebuttal_coat3b0r3_tool_recheck_request_20261216.md`.
> **결론**: **`HOLD`** — **도구 판정기 (`scripts/coating_mpm_stage3b0_r3.py`) 에서 보고 판정 · 관문 사유 · 시도 부류 (`OK` / `FAIL` / `TECH_ARM` / `TECH_RESOURCE` / `TECH_TOOL`) 를 뒤집는 새 P1 4건 (`COAT3B0R3-TOOL-P1-01`–`P1-04`) 을 직접 재현했다.** 도구 수정 · 회귀 시험 보강 뒤 좁은 재확인 전까지 r3 본 발사를 보류한다.
> **범위별 요약**:
> - **판정기 · 분류기 (`classify_attempt`, `row_problems`, `evaluate_r3`)**: **`HOLD`** — 새 **P1 4건** (`P1-01`–`P1-04`) + 새 **P2 4건** (`P2-02`–`P2-05`).
> - **감싸개 · 비트 같음 · 동결 자산 무변경 · 기존 r2 비회귀**: **정상 확인** — 동결 자산 0 바이트 무변경 `[원자료 대조]`, `test_38` (12c) 및 무거운 `test_39` (18/24/36/48c × 200 걸음 · 4단계 × 50) 비트 불일치 0 (`OK` · 281.8 s) `[직접 재현]`, 기존 변이 49/49 잡힘 `[직접 재현]`, 기존 r2 시험 11/11 통과 (`USER=root`) `[직접 재현]`.
> - **실행기 (`docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh`) · 사전 측정 · 묶음 · 시험 보강**: **비차단 P2 남음** — `SELF-241` / `sacct -P` 고침과 중립 `.tgz` (`SELF-239`) · 위생 검사는 정상이나, 사전 측정 인자 불일치 (`P2-01`), OOM 무영수증 1회차 복구 뒤 묶음 거부 (`P2-02`), 변이 목록 밖 핵심 시험 공백 7건 (`P2-06`) 이 확인됨 `[직접 재현]`.
> - **근거 표지**: `[직접 재현]` = 이 창이 코드 · 시험 · 합성 반례 · 변이를 직접 실행해 얻은 출력 · `[원자료 대조]` = git diff · sha256 · 문서 원문 대조 · `[요청자 보고]` = 요청서/README 기재값 · `[추론]` = 코드 경로 해석 · `[미확인]` = 로컬에서 실행·확인하지 않은 항목.
> - **제한 준수**: 서버 접속 0 · 잡 발사/취소 0 · 등록 팔 9개 미실행 (s404 MPM 걸음 0) · 동결 자산 0 바이트 무변경 · 이번 회차 Codex 판정문 및 요청서 §6 제한 자료 미열람.

---

## 1. 도구 단계 agy 지적 5건 처분 (`닫힘 · 부분 · 열림`)

| 원장 ID (바깥 ID) | 등급 | 판정 | 근거 (`[직접 재현]` · `[원자료 대조]`) |
|---|---|---|---|
| `R3VA-P201` (V03-P2-01) | P2 | **부분** | PINCH 중 `j_bn = NaN` 이 만든 `P_bar_W = -1.0` 및 `0.10000000000000005` 를 비영 압착 FAIL 이나 `r2` 상한 `TECH_TOOL` 로 오독하지 않고 `TECH_ARM` 으로 분류하는 핵심 동작은 `classify_attempt` 와 `test_30` 으로 확인됨 `[직접 재현]`. 그러나 파생 결측 면제 범위가 과잉이라 `pinch_load_nf` 상태에서 `P_bar_W` 키 누락·문자열·부울 형 오류까지 면제되고, DWELL 전반부 `j_bn = NaN` 이 무관한 `P_dwell` 훼손을 가리며, `nf_top` 상위 키 묶기가 무관한 하위 키 훼손까지 가려 **`COAT3B0R3-TOOL-P1-04`** 로 남음 (`R3WC-P201` 문장과도 충돌; Codex 항목 자체의 원장 처분은 본 세션 몫). |
| `R3VA-P301` (V03-P3-01) | P3 | **닫힘** | `SanitizeRecorder` (`scripts/coating_mpm_stage3b0_r3.py` L1077–1113) 가 `rec.depth == 0` 에서만 `nonfinite_walk` 를 실행함. `{"a": [NaN], "b": {"c": +inf, "d": [1.0, -inf]}}` 입력에서 정확히 3건만 기록하고 반환값 불변임을 `test_31` 및 증거 스크립트 §2 로 확인 `[직접 재현]`. |
| `R3VA-P302` (V03-P3-02) | P3 | **닫힘** | `gc1_overlay` (L2237–2250) 에 `ord_ok=True ∧ R=None → ∞` 방어 규칙이 그대로 유지되며, `test_32` 및 증거 스크립트 §2 에서 합성 사전 (`open_pass=True`, `cap_pass=False`, `R_infinite=True`) 으로 검증됨 `[직접 재현]`. |
| `R3WA-P301` (V04-P3-01) | P3 | **닫힘** | `LockCheckRecorder` (L1179–1198) 가 `r2._verify_locked_upstream_hashes` 를 읽기 전용으로 감싸 원 예외 종류·첫 리포 모듈·줄을 `exception.wrapped_cause` 에 보존하고 `finally` 로 원 함수를 복구함 (`MemoryError → TECH_RESOURCE`, `ValueError → TECH_TOOL`, `restored=True`) `[직접 재현]`. |
| `R3WA-P302` (V04-P3-02) | P3 | **닫힘** | 동결 `r2` L626 `math.fsum` 유한 넘침 `OverflowError → TECH_TOOL` (`test_25`), `safe_fsum([1e308, 1e308]) = (None, "OVERFLOW")`, `ord_ok=False ∧ R=None` 인 `(1.01, 1.0, 1.0) → pass=True` 및 `(1.03, 1.0, 1.0) → pass=False` (`test_32` · 증거 스크립트 §2) 확인 `[직접 재현]`. |

---

## 2. 새 P1 (4건 — 차단 · `HOLD` 사유)

모든 P1 은 `docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck.py` (실행 출력 `docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck_output.txt`) 로 바이트 결정론 재현 (`RUN1 == RUN2`, `rc = 0`, `stderr = 0 B`) 했다 `[직접 재현]`.

### `COAT3B0R3-TOOL-P1-01` — `_FAIL_L_IF_FINITE` 의 `if f in core` 공허한 참: 필수 키 누락 (`min_j_bn` · `min_am_jn_node*`) 이 `TECH_TOOL` 대신 `FAIL` (`3B0_R3_HOLD`) 로 뒤집힘 `[직접 재현]`

- **자리**: `scripts/coating_mpm_stage3b0_r3.py` L2033–2039 (`classify_attempt`).
  - 현재 식: `if all(_fin(core.get(f)) is not None for f in fields if f in core):`
  - `R2_CODE_TABLE` L275–276: `min_j_bn_invalid → ("min_j_bn",)`, `min_am_jn_node_invalid → ("min_am_jn_node", "min_am_jn_node_raw")`.
- **반례**: 완주 영수증 (`R3`) 의 `core_result_raw` 에서 (i) `min_j_bn` 키 삭제, (ii) `min_am_jn_node_raw` 키 삭제 (`min_am_jn_node = 0.0` 유지), (iii) `min_am_jn_node` 키 삭제, 또는 (iv) 둘 다 삭제.
  - `for f in fields if f in core` 가 누락된 키를 걸러내어 `all([]) == True` 또는 `all([True]) == True` 가 된다. `_null_scan` 은 `None` 값만 검사하고 키 누락은 보지 않으므로 다른 어느 층도 잡지 못한다.
- **재현 명령**: `python3 -I docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck.py` (`[3. NEW_P1_COUNTEREXAMPLES]` `P1-01`).
- **기대값 (등록 v0.4 §6-4 L342 · L350 · L354)**: 4건 모두 `class = TECH_TOOL`, 전체 9팔 평가 `verdict = 3B0_R3_TECH_HOLD` (`reasons = ['TECH_TOOL']`).
- **실제값**: 4건 모두 `class = FAIL` (`fail_gate = L`, `tech = []`), 전체 9팔 평가 **`verdict = 3B0_R3_HOLD` (`reasons = ['GATE_FAIL_L']`)**.
- **수정 제안**: L2034 를 `if all(f in core and _fin(core.get(f)) is not None for f in fields):` 로 고치고, 4개 키 누락 경우와 유한 음수 FAIL 경우를 단위 시험에 추가.

### `COAT3B0R3-TOOL-P1-02` — `evaluate_r3` 의 조기 이탈 (`DOMAIN_EXIT_PINCH`/`DWELL`) 및 결정론적 `L` FAIL 에서 `NEG` · `C` 파생 결측이 `GATE_FAIL_NEG` · `GATE_FAIL_C` 로 오판정되고 `details.L.<arm>.gate_L = True` 모순 `[직접 재현]`

- **자리**: `scripts/coating_mpm_stage3b0_r3.py` L1923–1932 (`classify_attempt` 에서 `l_ok = False` 누락), L2607–2655 (`evaluate_r3` L2632 `NEG` 검사 · L2645 `c_rules_eval`).
- **반례 3건**:
  1. **R7 (NEG 팔) 확인된 `DOMAIN_EXIT_PINCH` (500 걸음 · `P_dwell = None` · `n_unobserved = 7`)**: `classify_attempt` 는 `gates = {'L': True, 'NEG': None, 'C_nonzero': None}` 를 반환하고, `evaluate_r3` L2632 (`if tag in NEG_TAGS and gates.get("NEG") is not True and not fin.get("deterministic_fail")`) 가 `None is not True` 를 참으로 읽어 `neg_ok = False` 로 뒤집는다.
  2. **R3 (s404 36c) 확인된 `DOMAIN_EXIT_PINCH` (500 걸음 · `P_dwell = None`)**: `evaluate_r3` L2645 가 `vals["R3"]["P_dwell"] = None` 을 그대로 `c_rules_eval` 에 넘겨 `eval_ladder` / `eval_time_pair` 가 `{'computable': False, 'pass': None, 'reason': 'MISSING', 'tech_class': 'TECH_TOOL'}` 를 내고 `c_ok = False` → `GATE_FAIL_C` 를 추가한다.
  3. **R3 걸음 도중 `ArithmeticError` 2회 반복 (`deterministic_fail = True`, `fail_gate = L`, `core = None`)**: 같은 경로로 `vals["R3"] = {q: None}` 이 `c_rules_eval` 로 들어가 `GATE_FAIL_C` 를 추가로 낸다 (R7 결정론적 실패에는 L2632 예외를 넣었으나 C 경로와 `DOMAIN_EXIT_*` NEG 경로는 빠짐).
- **재현 명령**: `python3 -I docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck.py` (`P1-02a`, `P1-02b`, `P1-02c`).
- **기대값 (등록 v0.4 §6-2 L318 · §6-4 `먼저 가르기` 3 L348 · §7 L426–429)**:
  - R7 `DOMAIN_EXIT_PINCH`: `verdict = 3B0_R3_HOLD`, `reasons = ['GATE_FAIL_L']` 만 (NEG 사유로 세지 않음 · `details.L.R7.gate_L = False`).
  - R3 `DOMAIN_EXIT_PINCH` / R3 결정론적 `L` FAIL: `verdict = 3B0_R3_HOLD`, `reasons = ['GATE_FAIL_L']` 만 · R3 에 의존하는 C 칸은 `'계산 불능 · DOMAIN_EXIT_PINCH'` (또는 결정론적 `L` FAIL 원인) 로 표기하고 `GATE_FAIL_C` 및 `tech_class: 'TECH_TOOL'` 을 내지 않음.
- **실제값**:
  - `P1-02a`: `reasons = ['GATE_FAIL_L', 'GATE_FAIL_NEG']`, `gates = {'G3B0-R3-L': False, 'G3B0-R3-NEG': False, 'G3B0-R3-C': True}`, `details.L.R7 = {'class': 'FAIL', 'gate_L': True}`.
  - `P1-02b`: `reasons = ['GATE_FAIL_L', 'GATE_FAIL_C']`, `gates['G3B0-R3-C'] = False`, `details.L.R3 = {'class': 'FAIL', 'gate_L': True}`, `details.C.ladders.P_dwell = {'computable': False, 'pass': None, 'reason': 'MISSING', 'tech_class': 'TECH_TOOL'}`.
  - `P1-02c`: `reasons = ['GATE_FAIL_L', 'GATE_FAIL_C']`, `gates['G3B0-R3-C'] = False`, `details.C.ladders.P_bar_W['tech_class'] = 'TECH_TOOL'`.
- **수정 제안**: `classify_attempt` 에서 `DOMAIN_EXIT_PINCH`/`DWELL` 시 `l_ok = False` 설정; `evaluate_r3` 에서 확인된 조기 이탈 · 결정론적 FAIL 팔의 파생 결측 칸을 원인 문자열과 함께 `NOT_COMPUTABLE` 로 분리해 `G3B0-R3-NEG` · `G3B0-R3-C` 에 거짓 `GATE_FAIL_NEG` · `GATE_FAIL_C` 를 붙이지 않도록 수정 (판정은 `G3B0-R3-L: False` 로 이미 `3B0_R3_HOLD`).

### `COAT3B0R3-TOOL-P1-03` — 음수 관측 카운터 (`n_viol_b = -1`, `memory_errors = -1`, `positive_rows_dropped = -1`) 및 불가능한 `positive_rows_dropped = 1` (`len(rows) = 0`) 미검증 → 훼손 영수증이 `OK` (`3B0_R3_PASS`) 또는 `TECH_RESOURCE` 로 통과 `[직접 재현]`

- **자리**: `scripts/coating_mpm_stage3b0_r3.py` L1572–1585 (`row_problems`), L1898–1906 · L2003–2010 (`classify_attempt`).
- **반례 3건**:
  1. `R1.observer.n_viol_b = -1`: `_int(-1)` 이 `-1` 을 반환하고 `elif nvb > 0:` 이 거짓이라 `classify_attempt` 가 `OK` 를 냄. 9팔 요약은 **`verdict = 3B0_R3_PASS`** 를 출력하면서 동시에 같은 요약 안 `report_only.per_arm.R1.la.b.pass` 는 `False` (`nvb == 0` 불일치) 로 자기 모순.
  2. `R1.observer.memory_errors = -1`: `if me:` 가 `-1` 을 참으로 읽어 `TECH_TOOL` 대신 **`TECH_RESOURCE`** (`OBSERVER_EXTRA_CALL_MEMORY_ERROR`) 로 오분류.
  3. `R1.observer.positive_rows_dropped = -1` (또는 `= 1` 이면서 `positive_rows = []`, `POS_ROW_CAP = 500` 미만이라 잘림 불가능) + `per_phase["PINCH"]` 를 `n_w_blade_positive = 999`, `sum_w_blade_positive = 1e-5` 로 변조: `elif dropped == 0 and ...:` 를 건너뛰어 `ROW_COUNT` · `ROW_SUM` · `ROW_TOTAL` 대조를 통째로 우회하고 **`OK`** 반환.
- **재현 명령**: `python3 -I docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck.py` (`P1-03a`, `P1-03b`, `P1-03c`).
- **기대값**: 3건 모두 `class = TECH_TOOL`, 전체 평가 `verdict = 3B0_R3_TECH_HOLD`.
- **실제값**: `P1-03a` = `OK` (`3B0_R3_PASS`, `report_la_b_pass = False`), `P1-03b` = `TECH_RESOURCE`, `P1-03c` (`dropped = -1` 및 `dropped = 1`) = `OK` (`tech = []`).
- **수정 제안**: L1899 에서 `me < 0 or ie < 0 or um < 0` → `OBSERVER_COUNTERS_INVALID`; L2005 에서 `nvb is None or nvb < 0` → `LA_B_COUNTER_INVALID`; `row_problems` L1573 에서 `dropped is None or dropped < 0 or (dropped > 0 and len(rows) < POS_ROW_CAP)` → `ROW_DROPPED_INVALID`.

### `COAT3B0R3-TOOL-P1-04` — `classify_attempt` 파생 결측 면제 및 `nf_top` 상위 키 묶기 과잉 (`R3VA-P201` × `R3WC-P201` 충돌): 무관한 칸 훼손 · 키 누락 · 형 오류가 `TECH_TOOL` 대신 `TECH_ARM` (반복 시 `FAIL`) 으로 격하됨 `[직접 재현]`

- **자리**: `scripts/coating_mpm_stage3b0_r3.py` L1883–1885, L1945–1950, L2022–2028 (`classify_attempt`), L1575 (`row_problems`).
- **반례 5건**:
  1. **(`P1-04a`) DWELL 전반부 `j_bn = NaN` + 무관한 `core.P_dwell` 변조**: `P_dwell` 과 `dwell_second_half_diag` 는 DWELL 후반부 (`ph_step >= n_ph // 2 + 1`, R7 기준 `3340–6678`) 만 쓰지만, L1884 `dwell_load_nf` 는 DWELL 전체를 묶는다. DWELL 1걸음 (`ph_step = 1`, 전체 `54963`) 에만 `j_bn = NaN` 이 있고 `core["P_dwell"]` 을 `999.0` (또는 1 ULP) 으로 변조해도 `P_dwell_bit_equal` 과 모든 `r2` `P_dwell` 검사를 건너뛰어 **`TECH_ARM`** (`tech_tool = []`) 이 되고, 같은 입력 2회 반복 시 **`CLASS_FAIL` (`fail_gate = L`)** 로 확정된다!
  2. **(`P1-04b`) `pinch_load_nf` + `P_bar_W` 키 누락 / 문자열 `"CORRUPT"` / 부울 `True`**: L1946 이 비트 대조를 빼고 L2025 가 `r2` `P_bar_W_missing_or_invalid` 를 건너뛰며 L2080 이 비영 검사를 건너뛰고 `_null_scan` 은 `None` 만 보므로, 키 삭제·문자열·부울 형 오류까지 모두 **`TECH_ARM`** (`tech_tool = []`) 으로 통과한다.
  3. **(`P1-04c`) `nf_top` 상위 키 묶기 — `blade_projection_diag.PINCH.max_jbn = +inf` + `dwell_second_half_diag = "CORRUPT"`**: `nf_top` 이 `"blade_projection_diag"` 로 뭉개지면서 `R2_CODE_TABLE` L345 (`dwell_second_half_diag_` → `("dwell_second_half_diag", "blade_projection_diag", "P_dwell")`) 가 `tops & nf_top` 에 걸려 건너뛰어져 **`TECH_ARM`** (`tech_tool = []`) 이 된다.
  4. **(`P1-04d`) `nf_top` 상위 키 묶기 — `adhesion.max_E_coh = NaN` + `adhesion.enabled = True` (`W_ad = 0` 등록 밖 설정)**: `"adhesion" in nf_top` 이 `adhesion_enabled_mismatch` (`_TOOL`) 를 가려 **`TECH_ARM`** (`tech_tool = []`) 이 된다.
  5. **(`P1-04e`) `w_nf` 전 단계 면제 — PINCH `K_after = NaN` + DWELL `per_phase` 합/횟수 `999` 변조**: PINCH 한 걸음의 `K_after = NaN` 이 `skip_totals=True` 로 DWELL·RELEASE·HOLD_FREE 의 `ROW_COUNT` · `ROW_SUM` 검사까지 전부 꺼서 **`TECH_ARM`** (`tech_tool = []`) 이 된다.
- **재현 명령**: `python3 -I docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck.py` (`P1-04a`–`P1-04e`).
- **기대값 (`R3WC-P201` · 등록 v0.4 §6-4 `먼저 가르기` 5 L350)**: 독립 기록 훼손·키 누락·형 오류·비유한이 닿지 않은 단계/칸 변조는 모두 **`TECH_TOOL`** 우선.
- **실제값**: 5건 모두 **`TECH_ARM`** (`tech_tool = []`), `P1-04a` 2회 반복 시 **`FAIL` (`L`)**.
- **수정 제안**:
  1. `dwell_load_nf` 는 `ph_step >= (n_dwell // 2) + 1` (DWELL 후반부) 인 `j_bn` 비유한에만 설정.
  2. `pinch_load_nf` / `dwell_load_nf` 에서도 `P_bar_W*` · `I_pinch` · `P_dwell` 키가 존재하고 (`None` 이거나 유한 실수일 것 — 단 `None` 은 `nfp` 에 있어야) 문자열·부울·키 누락이면 `TECH_TOOL` 을 유지.
  3. L2023 의 `tops & nf_top` 를 최상위 키가 아닌 **구체 하위 경로 단위**로 좁힘 (`adhesion.enabled`, `dwell_second_half_diag`, `blade_projection_diag.<phase>` 분리).
  4. `row_problems` 의 `skip_totals` 를 전역 부울이 아니라 비유한 걸음이 속한 **단계 집합 `skip_phases`** 에만 적용 (비유한이 없는 단계의 `ROW_COUNT` · `ROW_SUM` 은 계속 대조).

---

## 3. 새 P2 (6건 — 비차단 알려진 한계 · P1 수정과 함께 정리 권고)

### `COAT3B0R3-TOOL-P2-01` — `read_probe` · r3_run.sh start 의 프로브 인자 (`workers` · `slurm_mem_gb` · `steps`) 대조 누락 + `do_rerun` 의 `slurm_checks` 생략 `[직접 재현]`
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` L2928–2945 (`read_probe`), `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` L423 (`do_start`), L454–523 (`do_rerun`).
- **반례**: `rss = 4.0 GB` (9워커 32 GB 기준 `36 GB > 25.6 GB` → `LAUNCH_BLOCKED`) 인 2걸음 프로브를 `workers=1, slurm_mem_gb=32, steps=2` 로 저장하면 `LAUNCH_OK` 가 되고, 기본 `S3R3_WORKERS=9, S3R3_SLURM_MEM_GB=32, S3R3_PROBE_STEPS=200` 의 r3_run.sh start 가 `read_probe` 에서 `LAUNCH_OK` 를 받아 **`rc = 0`, `sbatch` 1회 제출**까지 진행한다 (증거 스크립트 `P2-01`) `[직접 재현]`. 또한 `do_rerun` 은 `slurm_checks` (QoS 코어 상한 · `sinfo`) 와 `driver --check` 를 생략한다 `[원자료 대조]`.
- **수정 제안**: `--read-probe` 에 `--workers`, `--slurm-mem-gb`, `--probe-steps` 를 넘겨 저장 JSON 의 `workers` · `slurm_mem_gb` · `steps` 일치 (기본 발사는 `steps == 200`) 와 현재 발사 인자 기준 규칙 재현을 강제; `do_rerun` 에 1코어 기준 `slurm_checks` 추가.

### `COAT3B0R3-TOOL-P2-02` — 1회차 OOM/신호 강제 종료(무영수증) → 2회차 `OK` → `3B0_R3_PASS` 정상 복구 뒤 `make_bundle(partial=False)` 가 거부됨 `[직접 재현]`
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` L3010–3013 (`make_bundle`).
- **반례**: R9 `attempt_1` 이 Slurm OOM 으로 영수증 없이 종료 (run_record.json `cause="STARTED"` + job_accounting.txt `900001 OUT_OF_MEMORY`) 하고 `attempt_2` 가 정상 완주해 `make_summary` 가 **`3B0_R3_PASS`** 를 내고 `--verify-out` 도 **`rc = 0`** (`pass: true`) 을 통과하는데도, `make_bundle(partial=False)` 는 L3012 (`all(isinstance(a.get("receipt"), dict) ... for a in atts)`) 에서 `attempt_1` 무영수증을 거부해 **`rc = 2` (`incomplete:S3B0R3_C48_MU50_DT48H_S404`)** 를 반환한다 (증거 스크립트 `P2-02`) `[직접 재현]`.
- **수정 제안**: `partial=False` 완전성 검사는 최종 시도에 `receipt`+`run_record` 가 있고, 이전 시도는 `run_record` (및 필요 시 회계) 로 확인된 `TECH_RESOURCE` 등 유효 종료일 때 허용하도록 수정.

### `COAT3B0R3-TOOL-P2-03` — `verify_summary` 가 `ev` 밖의 여분 키를 허용해 `3B0_R3_TECH_HOLD` 요약에 덧붙은 비교 수치를 `verified_complete` 로 통과시킴 (`SELF-240` 방어 공백) `[직접 재현]`
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` L2745–2751 (`verify_summary`).
- **반례**: `3B0_R3_TECH_HOLD` 인 r3_summary.json 에 `"details": {"C": {"P_bar_W": 0.4900950242573405}}` 와 `"hypothetical_table": [...]` 를 삽입해도 `verify_summary` 가 `{'pass': True, 'errors': []}` 를 반환하고 `make_bundle(partial=False)` 가 `verified_complete` 묶음을 생성한다 (증거 스크립트 `P2-03`) `[직접 재현]`.
- **수정 제안**: `verify_summary` 에서 `extra = set(summary) - set(ev) - {"wall_s", "env", "code_sha256"}` 가 비어 있지 않으면 `summary_extra_keys` 오류를 반환.

### `COAT3B0R3-TOOL-P2-04` — `steps_done == 0` 조기 중단 (`TIME_LIMIT` 또는 1걸음 `pre-step` `DOMAIN_EXIT_PINCH`) 시 `e_scale_status = "NOT_READ"` 가 `TECH_TOOL` 로 오분류됨 `[직접 재현]`
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` L1951–1952 (`classify_attempt`), L1626 (`crosscheck`).
- **반례**: 실제 12c 연기 시험 `run_smoke(..., limit_s=0.0)` 은 0걸음에서 `TIME_LIMIT` 으로 종료하고 `observer.e_scale_status = "NOT_READ"` 를 남기는데, `classify_attempt` 가 `CROSSCHECK:e_scale_matches_ledger` 를 올려 `TECH_RESOURCE` 대신 **`TECH_TOOL`** 을 반환한다 (증거 스크립트 `P2-04`) `[직접 재현]`. `steps_done == 0` 인 `pre-step` `DOMAIN_EXIT_PINCH` 도 같은 경로로 `TECH_TOOL` 이 된다.
- **수정 제안**: `early is not None and _int(core.get("steps_done")) == 0` 이면 `"e_scale_matches_ledger"` 를 파생 면제에 포함 (`e_scale_status == "NOT_READ"` 조건 확인 포함).

### `COAT3B0R3-TOOL-P2-05` — `resolve_arm` · `rerun_allowed` 의 핀/환경 경계 결함 (누락 `input_pin` 무시 · 이전 핀 `FAIL` 미검증 · `env_key=None` 동일 취급 · 핀 변경 뒤 `attempt=3` 교착) `[직접 재현]`
- **자리**: `scripts/coating_mpm_stage3b0_r3.py` L2143–2180 (`resolve_arm`), L2229 (`rerun_allowed`), L3308 (`main`), `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` L504.
- **반례 4건** (증거 스크립트 `P2-05`):
  1. `attempt_1 = (None, None)` (`input_pin = None`, `TECH_TOOL`) + `attempt_2 = OK` (`input_pin = P`) → `resolve_arm` 이 `attempt_1` 을 `older` 로 밀어 **`OK`** 반환.
  2. `attempt_1 = FAIL (OLD_PIN)` + `attempt_2 = OK (NEW_PIN)` → 이전 핀이 `TECH_TOOL` 로 닫혔는지 검증하지 않고 **`OK`** 반환.
  3. `env_key = None` 인 `TECH_ARM` 2회 → `json.dumps(None) == json.dumps(None)` 이 참이라 **`FAIL`** 로 확정 (등록 §6-4 는 같은 환경 확인을 요구).
  4. `attempt_1 = TECH_TOOL (OLD_PIN)` → 도구 수정 → `attempt_2 = TIME_LIMIT (NEW_PIN)` → `rerun_allowed` 가 `next_attempt = 3` 을 반환하지만 r3_run.sh L504 (`if [ "$att" = "2" ]`) 와 CLI `--run` L3308 (`attempt not in (1, 2)`) 이 `3` 을 거부해 재실행 교착.
- **수정 제안**: `resolve_arm` 에서 `older` 핀의 존재 사유(`TECH_TOOL`) 검증 및 `a1.get("env_key")` 가 유효한 비어 있지 않은 `dict` 일 때만 `same` 판정 허용; 새 핀의 시도 번호 규칙을 r3_run.sh · `--run` · `rerun_allowed` 사이에 통일.

### `COAT3B0R3-TOOL-P2-06` — 변이 목록(49건) 밖의 핵심 판정 · 가드 변이 7건 (`N01`–`N07`) 이 가벼운 시험 51/51 을 모두 통과 (`SURVIVED 7/7`) `[직접 재현]`
- **자리**: `scripts/test_coating_mpm_stage3b0_r3.py`, `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py`.
- **반례 (독립 변이 7건 · 전체 51개 가벼운 시험 `S3R3_SKIP_HEAVY=1` 에서 7/7 모두 `Ran 52 tests | OK (skipped=1)` 로 생존 `[직접 재현]`, 증거 스크립트 §5 에 표적 시험 생존 결정론 재현 수록)**:
  - `N01`: `S10_GA_FRAC = 0.05 / 1.5` → `0.0333` (`R3VC-P301` 경계 `(1.10332, 1.03332, 1.0)` 미시험).
  - `N02`: `evaluate_r3` L2591 재생 `TECH_CHECK` 불일치 → `TECH_TOOL` 승격 해제 (`test_37` 이 `replay_classify` 단위만 보고 `evaluate_r3` 통합을 안 봄).
  - `N03`: `classify_attempt` L2070 **`G3B0-R3-NEG` 조건 전체를 `neg_ok = True` 로 무력화** (`n_attached > 0`, `bar_theta.eps > 0`, `per_disk_tail_am_jn_max > 0` 실패 시험 0건!).
  - `N04`: `classify_attempt` L2096 `n_pinched_dwell_end < 1` FAIL 검사 해제.
  - `N05`: `classify_attempt` L2102 음수 `I_pinch < 0.0` FAIL 검사 해제.
  - `N06`: `classify_attempt` L2033 `_FAIL_L_IF_FINITE` (`min_j_bn < 0`, `min_am_jn_node` 불일치) FAIL 검사 해제.
  - `N07`: `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` L510 `do_rerun` 의 `verify_code_pins` 가드 해제.
- **수정 제안**: 위 7경로 (`NEG` FAIL 3가지, `n_pinched_dwell_end = 0`, `I_pinch < 0`, `min_j_bn < 0` / `min_am_jn_node` 불일치, `S10` `(1.10332, 1.03332, 1.0)`, `evaluate_r3` 재생 `TECH_CHECK` 불일치, `rerun` 핀 훼손 거부) 에 대한 단위 시험과 변이 항목 추가.

---

## 4. 새 P3 (2건 — 경미)

- **`COAT3B0R3-TOOL-P3-01`**: `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` 가 `driver` 실행 시 `python -I` (격리 모드) 를 붙이지 않음 (`do_check` L319, `do_probe` L347, `do_start` L423, `write_sbatch` L387 등 — `run_dry_bench` 내부 `--probe` 는 `-I` 사용) 및 `do_status` L570 · L580 의 `tr -cd '0-9'` 가 다중 클러스터 `sbatch --parsable` (`12345;cluster2`) 에서 클러스터 숫자까지 붙일 잠재 위험 (`cut -d';' -f1 | tr -cd '0-9'` 권고) `[추론 · 원자료 대조]`.
- **`COAT3B0R3-TOOL-P3-02`**: `_check_identity` 가 `receipt["env_key"]` 와 `run_record["env_key"]` 일치 및 `env_key` 스키마를 검사하지 않으며, `evaluate_r3` L2612 가 `core = None` 인 결정론적 실패 팔에 대해 S7 (`L-C`) `per_arm` 값을 `NOT_COMPUTABLE` 대신 `False` 로 표기함 `[직접 재현 · 추론]`.

---

## 5. 요청서 질문 Q1–Q6 답

| 질문 | 답 및 근거 |
|---|---|
| **Q1 (도구 단계 지적 · 파생 결측 범위)** | agy 지적 5건 중 4건 (`R3VA-P301 · P302 · R3WA-P301 · P302`) **닫힘**, `R3VA-P201` 은 **부분**. PINCH `j_bn = NaN` 의 `P_bar_W = -1.0` / `0.10000000000000005` 파생 처리는 동작하나, `dwell_load_nf` (DWELL 전반부 포함), `pinch_load_nf` (키 누락·문자열·부울 면제), `nf_top` (상위 키 묶기), `w_nf` (전 단계 `skip_totals`) 의 과잉 면제가 `R3WC-P201` ("하중 입력에서 직접 파생된 칸만 · 독립 칸은 계속 대조") 과 충돌한다 (**`P1-04`**) `[직접 재현]`. |
| **Q2 (판정기 ↔ 등록 §6)** | L-A (a) 결합 순서·`7·U_REF` 바닥·음수 부분합, (b) 호출 안 직접 비교 `n_viol_b` (`ratio_max_b` 기록만), GC-1 덧씌움 (`R_min` `1.677`/`0.843` · `R=None` · 비유한 먼저), 우선순위 TECH > HOLD > PASS, 원자적 덮어쓰기, TECH 요약 무수치 (`SELF-240`) 의 정상 경로는 등록 §6 과 맞다 `[직접 재현]`. 그러나 **`P1-01`** (`min_j_bn` / `min_am_jn_node*` 누락 → FAIL), **`P1-02`** (`DOMAIN_EXIT_PINCH` / 결정론적 `L` FAIL 의 거짓 `GATE_FAIL_NEG` · `GATE_FAIL_C` 및 `gate_L = True`), **`P1-03`** (음수 카운터 `n_viol_b = -1` → `3B0_R3_PASS` · `positive_rows_dropped` 우회), **`P1-04`** (파생 면제 과잉) 4건이 등록 §6 의 판정·부류를 뒤집는다 `[직접 재현]`. |
| **Q3 (먼저 가르기 · 예외 귀속 · 시도 한도)** | (i) `LOCKED_CORE_FILES` 를 C-0 동결 런타임 `.py` 15개로 잡은 것은 합당하다 — `test_11` 실측처럼 걸음 중 NaN 이 3B L1400 보다 먼저 동결 재료 모듈(`scripts/dem_suyoung_sf2d_dev.py` `plastic_project` `ValueError`)에서 멈추기 때문이다 (README §2 에 동결 런타임 15개 기준이 적혀 있음) `[직접 재현 · 추론]`. (ii) 기본 조기 중단·전원 이탈·출처 없는 `null`·걸음 루프 뒤 4갈래 예외 귀속은 동작하나 **`P1-01` · `P1-02` · `P1-04` · `P2-04`** 가 남음 `[직접 재현]`. (iii) 같은 핀 2회 상한·환경 교체 포함은 기본 동작하나 **`P2-05`** (`older` 핀 미검증 · `env_key=None` 동일 판정 · 핀 수정 뒤 `attempt=3` 교착) 가 남음 `[직접 재현]`. |
| **Q4 (감싸개 · 비트 같음)** | 감싸개 5종 (`R3Observer`, `SanitizeRecorder`, `PostLoopRecorder`, `LockCheckRecorder`, `CoreTracker`) 은 읽기 전용이며 `finally` 로 복구됨 · 실제 투영과 추가 관측 호출 분리 및 `MemoryError` 우선 분기 확인 (`test_12`, `test_27`–`test_29`) `[직접 재현]`. 비트 같음 시험 `test_38` (12c) 및 무거운 **`test_39` (18/24/36/48c × 200 걸음 · 4단계 × 50) 모두 비트 불일치 0 (`OK`, 281.8 s)** 으로 직접 확인했다 `[직접 재현]`. 단 200걸음 이후·s404 전용 분기는 미확인 (등록 §9 알려진 한계) `[미확인]`. |
| **Q5 (사전 측정 · 실행기 · 묶음)** | `prelaunch_rule` 식 (C-0 실측·probe 비·`1.5 × pred ≤ 35.75 h`·메모리·기계 열쇠·s202·358 식 미사용), `docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh` 의 `S3R3_*` 전용 변수·단계 표지·3종 시작 확인 인자·`SELF-241` + `sacct -P` 고침 (`CANCELLED by 1001|`, `OUT_OF_MEMORY|`, `NODE_FAIL|` 모두 정확 추출 `[직접 재현]`), 중립 `.tgz` (`SELF-239`) 및 위생 검사는 양호하다. 그러나 **`P2-01`** (`read_probe` / `start` 의 워커·메모리·걸음수 불일치 허용 + `do_rerun` 의 `slurm_checks` 생략), **`P2-02`** (OOM 1회차 무영수증 복구 뒤 `bundle` 실패), **`P2-03`** (`verify_summary` 여분 키 미검사) 가 남음 `[직접 재현]`. |
| **Q6 (시험 고침 7 · 변이 보강 5 · 새 변이)** | `git diff 7f5d20522 ce67ef778 -- scripts/test_coating_mpm_stage3b0_r3.py` 전수 대조 결과, 시험 고침 7건 (`test_14`, `test_07`, `test_11`, `test_23`, `test_29`, `test_33`, `test_38`) 과 변이 보강 5건 + `test_44` `sacct -P` 보강 모두 정당한 시험 결함 교정·강화이며 도구 버그를 감추려고 시험을 굽힌 정황은 없다 `[원자료 대조]`. 기존 변이 하네스 `docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py` 도 **49/49 KILLED (0 survived)** 로 직접 재현했다 `[직접 재현]`. 그러나 변이 목록 밖에서 직접 만든 핵심 변이 **7건 (`N01`–`N07`, 특히 `G3B0-R3-NEG` 를 `True` 로 고정하는 `N03`) 이 가벼운 시험 51/51 에서 모두 살아남았다 (`SURVIVED 7/7`, `P2-06`)** `[직접 재현]`. |

---

## 6. 닫힌 항목 · 닫지 않은 것

- **닫힌 항목**: `R3VA-P301`, `R3VA-P302`, `R3WA-P301`, `R3WA-P302`, 동결 자산 0 바이트 무변경 (`471b20c22..ce67ef778` 빈 diff · sha256 전수 일치), 감싸개 읽기 전용 및 12c + 18/24/36/48c 200걸음 비트 같음 (`test_38`, `test_39`), `docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt` 동기화 및 `SELF-241` / `sacct -P`, 시험 고침 7건·변이 보강 5건 정당성, 기존 변이 49/49 잡힘, 기존 r2 시험 11/11 비회귀.
- **닫지 않은 것**: `R3VA-P201` (`부분` — `P1-04` 해소 필요), 새 **P1 4건 (`COAT3B0R3-TOOL-P1-01`–`P1-04`)**, 새 **P2 6건 (`COAT3B0R3-TOOL-P2-01`–`P2-06`)**, 새 **P3 2건 (`P3-01`–`P3-02`)**, Codex 도구 지적 `R3WC-P201` 원장 처분 (본 세션 몫), 서버 환경 (Python 3.10.20 · NumPy 1.26.4) 에서의 s404 기하 재현 · 사전 측정 · r2 HOLD 봉인 확인 (발사 전 점검 몫 `[미확인]`).

---

## 7. 돌린 명령 (이 창 직접 실행 · Python 3.14.10 · NumPy 2.5.4 · 서버 접속 0 · 등록 팔 0)

1. `git diff --stat 471b20c22 ce67ef778 -- <동결 자산 9경로>` → 빈 출력 (0 바이트 변경) `[원자료 대조]`.
2. `git diff 7f5d20522 ce67ef778 -- scripts/test_coating_mpm_stage3b0_r3.py` → 214줄 전수 대조 (시험 고침 7 · 변이 보강 5 + `test_44` 확인) `[원자료 대조]`.
3. `python3 -I scripts/coating_mpm_stage3b0_r3.py --plan` (`rc=0`, 9팔 걸음 합 1,035,634) · `--check` (`rc=0`, `CHECK_R3_OK`, `geometry_s404.pass=true`) · `python3 scripts/make_coating_stage3b0_r3_block.py --check` (`rc=0`, `CHECK_OK r3_block.txt md5=512f04d59e1923e3da0bd9e083f71df2 pins=18`) `[직접 재현]`.
4. `S3R3_SKIP_HEAVY=1 python3 -m unittest -v scripts.test_coating_mpm_stage3b0_r3` → 51 통과 · 1 건너뜀 (`test_39`) · 58.3 s (`rc=0`) `[직접 재현]`.
5. `python3 -m unittest -v scripts.test_coating_mpm_stage3b0_r3.TestR3WrapperBitEqual.test_39_wrapper_bit_equal_18_24_36_48c` → `OK` (281.8 s, `rc=0`) `[직접 재현]`.
6. `python3 docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py --dest <임시 폴더>` → `mutations=49, killed=49, survived=0, not_applied=0` (81 s, `rc=0`) `[직접 재현]`.
7. 독립 변이 7건 (`N01`–`N07`, 임시 사본 + `S3R3_SKIP_HEAVY=1 python3 -m unittest scripts.test_coating_mpm_stage3b0_r3`) → **7/7 `SURVIVED`** (`Ran 52 tests | OK (skipped=1)`) `[직접 재현]`.
8. `USER=root python3 -m unittest scripts.test_coating_mpm_stage3b_r2` → `11/11 OK` (77.8 s, `rc=0`) `[직접 재현]` (동결 3A/3B 전체 104건 중 `test_coating_mpm_stage3b0_c0_diag` 외 나머지는 r3 0바이트 무변경 확인으로 대체 `[미확인]`).
9. `python3 -I docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck.py` 2회 실행 → `RUN1 == RUN2`, `rc = 0`, `stderr = 0 B` (출력 저장: `docs/reviews/agy_coat3b0r3_tool_recheck_evidence_20261216/verify_coat3b0r3_tool_recheck_output.txt`) `[직접 재현]`.
10. `python3 -I scripts/check_doc_refs.py --quiet` → `rc = 0` (`깨진 참조 없음`) `[직접 재현]`.
