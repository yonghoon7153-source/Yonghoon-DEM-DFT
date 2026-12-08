# REVIEW_H — independent static review of the I3 / I4(N5) change to `bms-balancing/scripts/reil_c4_h.py`

- Reviewed: `git diff 7706d58 af8b54d -- bms-balancing/scripts/reil_c4_h.py`. The working tree is byte-identical to af8b54d (blob 288864a, sha256 7c614cd1…).
- Spec: `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` §3 I3 (133–171), §3 I4 (173–198), §6-3 (467–474), plus the b0 docstrings sealed in 2bfea7b.
- Method: read-only. No pytest, no repo import, no repo or diff code executed.
- Allowed checks I ran:
  - AST parse and `compile()` (not executed) under `/usr/bin/python3.11`. The venv is also 3.11.18. No unresolved names in `_partial`, `_run_local`, `run_local`, `_WarnBox.*`, `cost_sample_judgment`, `_brief` or `_assess`.
  - Stdlib-only encode/decode checks on sample strings, against my own spec-derived reference ("longest code-point prefix ≤ 240 B").
  - Reads of `/usr/lib/python3.11/warnings.py`, pytest 9.1.1 `_pytest/warnings.py`, and scipy 1.17.1 `_optimize.py` / `_cobyqa_py.py`.

## Verdict

**No WOULD_FAIL_GREEN and no SPEC_DEVIATION found in this diff.** Two RISKs sit outside h. Four NITs follow.

Confidence is high (about 90%) for the h part. The remaining uncertainty is in code outside this diff: the c4a skeleton, and real-COBYQA paths. The diff does not change call counts or control flow on those paths.

## Findings (most severe first)

### RISK-1 — the format-error `reason` cannot be passed straight through by `StopRule_A` (interface to c4a)

- **Where:** `reil_c4_h.py:1100`, `:1108`, `:1120`.
- **What the h function returns:** the reason starts with `"비용 표본 형식 오류 — termination …"` (or `"… — 입력이 dict 가 아님 …"`).
- **What the test needs:** `reil_c4a_run.py` `COST_FORMAT_PREFIX = "비용 표본 형식 오류 — task "`. T12 `test_t12_a_malformed_normal_return_row_is_a_string_reason_not_a_structural_error[nan_wall|negative_wall|bool_n_eval|zero_n_eval]` asserts `r.startswith("비용 표본 형식 오류 — task 0")`.
- **Consequence:** if `StopRule_A.__call__` returns `j["reason"]` as is, those 4 nodeids fail.
- **Why h is not at fault:** h cannot know the task id. The snapshot `done` entries carry only wall, n_eval and termination (`mon.rule_snapshot` 219). h matches its sealed docstring ("비용 표본 형식 오류 — …").
- **For the c4a implementer:**
  - Build the reason as `COST_FORMAT_PREFIX + str(tid) + …`.
  - Avoid naive concatenation, which would repeat the phrase: `"… — task 0 · 비용 표본 형식 오류 — termination …"`.
  - Pick the first task in id order (c4a docstring 192–193).

### RISK-2 — context: GREEN also needs the c4a implementation and a clean tree (not a defect of this diff)

- `scripts/reil_c4a_run.py` is still all `NotImplementedError` at af8b54d and in the working tree. That covers `StopRule_A`, `RunnerA`, `row_integrity_a`, `warnings_summary_a`, `handoff_a`, `validity_a`, and the rest.
- So most `test_reil_c4a.py` target nodeids still fail until I1, I2, I4-rule and I5 land. Among them: T11 `the_run_aggregate…` and T12 `StopRule_A` ×7.
- `evidence/…/c/run_c.py` refuses to launch on uncommitted changes under `scripts/`. `scripts/reil_c4a_launch.py` is currently modified in the working tree.

### NIT-1 — the unknown-option stop's `traceback` can omit the triggering text

- **Where:** `reil_c4_h.py:858`, `"traceback": wf["warnings"][:3]`.
- **What happens:** in the late case (the unknown-option warning arrives after the 20-key cap), the 3 listed keys are unrelated warnings.
- **Impact:**
  - No test checks this in the late case. 0b2 `test_b0_1` checks the early case, where it is `[msg]` as expected.
  - The old `msgs[:3]` (sorted full texts) did not guarantee inclusion either.
  - The spec does not define this field.
- **Option:** put `WARN_UNKNOWN_OPTION`'s text first when `box.unknown_option` is set. Diagnostic value only.

### NIT-2 — lone surrogates are measured with `surrogatepass`

- **Where:** `reil_c4_h.py:1060`, `:1065`.
- **What happens:** a key holding a lone surrogate is ≤ 240 B under surrogatepass (3 B per surrogate). A strict `k.encode("utf-8")` on that key raises.
- **Downstream:** `mon._canon` (`ensure_ascii=False` then `.encode("utf-8")`) would raise on such a key.
- **Why this is a NIT:**
  - The old code stored the full text and had the same exposure, so this is not a regression.
  - No test feeds surrogates.
  - The truncation itself never creates a new lone surrogate; the cut-back loop stops on a lead byte.

### NIT-3 — numpy scalars are rejected by `cost_sample_judgment`

- **Where:** `reil_c4_h.py:1103`, `:1110`.
- **What happens:** `np.int64` n_eval (not `int`) and `np.float32` wall (not `float`) are classed as `format_error`.
- **Impact:** this is fail-closed. Real rows carry a Python int (`count["n"]`) and a Python float (`time.monotonic` difference). No test is affected.
- **Side note:** `_brief` correctly survives `repr()` failures, e.g. the 3.11 int-digits limit on a huge int.

### NIT-4 — `n_total` is incremented before the text is built

- **Where:** `reil_c4_h.py:1055–1056`.
- **What happens:** if `str(message)` raised (a contrived broken `Warning.__str__`), the exception would now surface at the `warn()` call site inside the optimizer. It would be classified `ours`, giving a structural stop, because the `show` frame in h.py is in `_OURS`.
- **Old behaviour:** a structural stop after the block. Same outcome class, just earlier.

## Spec conformance (I3 · I4 N5 · b0 docstrings): all OK

- **`__init__`:** `counts` {} · three int counters 0 · `unknown_option` False. `__slots__` is unchanged, so there is no `__dict__`.
- **`show`:**
  - `n_total += 1` on every warning.
  - `unknown_option` is set from the full text, before truncation and independent of storage.
  - The key is the code-point prefix ≤ 240 B. The cut-back loop skips continuation bytes `10xxxxxx`.
  - My spec reference gives the same key length for all 8 cases (ASCII 314, Hangul 200 → 238 B, exact 240 / 241, a 4-byte emoji at the cut → 239, a lone surrogate → 239, a surrogate pair as two units → 238, é×120 → 239). I traced the diff's loop by hand for each.
  - `n_truncated` counts every truncated warning, including overflowed ones (T11 expects 100).
  - Existing key: +1. New key while fewer than 20: stored. Otherwise `n_overflow += 1`. Returns None and prints nothing.
- **`fields()`:**
  - `warnings` = sorted list (a fresh list).
  - `n_distinct` = `len(counts) + int(n_overflow > 0)`.
  - `exact` = `n_overflow == 0 and n_truncated == 0`, a real bool.
  - Keys come back in `WARN_FIELDS` order.
- **`_run_local`:**
  - Uses `catch_warnings()`, then `showwarning = box.show`, then `simplefilter("always")`.
  - The six fields go on both normal and solver_error rows.
  - The unknown-option decision uses `box.unknown_option`, after the return fields or error are written (v2 order unchanged).
  - The early structural `_partial` is evaluated before `__exit__`, so it holds the values at that moment.
- **`_partial`:**
  - Adds `box.fields()` only when `acc["wbox"]` exists.
  - No fields when the error comes from `make_problem` / `_check_task`, before the box.
  - No fields from hb `run_nominal_grid`, which never has a box.
- **`cost_sample_judgment`:**
  - `eligible` needs termination ∈ {converged, budget}, a finite non-negative non-bool int/float wall, and a non-bool int n_eval > 0. Then `c = wall/n`, with `ArithmeticError` mapped to format_error.
  - Otherwise `format_error`: string reason, `c` None, `format_ok` False, no exception.
  - `excluded_solver_error`: `c` None; `format_ok` = non-bool int ≥ 0 (a bool result).
  - Termination outside the three values gives format_error.
- **Behaviour outside I3 is unchanged:**
  - The order of check_task, row, count, cons, minimize, classify, row update, unknown check, solver_error / unclassified / `_assess` is the same.
  - `acc["caught"]` had no other reader in scripts/ or tests/.
  - Only `_partial`, `_run_local` and the b0 block changed. b0 itself was append-only (83e3458 → 2bfea7b, +64 / −0).
  - hb, monitor, c5, e3a and p0 are unchanged since 83e3458.
- **Warning plumbing:**
  - In 3.11.18, `_showwarnmsg` calls the replaced `showwarning` with 6 positional args, which fits `show(message, category, filename, lineno, file=None, line=None)`. C-level warnings use the same path.
  - Pytest 9.1.1 wraps each test in `catch_warnings(record=True)`. Our block nests inside it, and `__exit__` restores `filters`, `showwarning` and `_showwarnmsg_impl` on every path, so nothing leaks between tests. Same capture semantics as the old `record=True`.
  - The e3a module already uses this exact pattern (`reil_c4_e3a.py:267–269`).
- **Call counting:**
  - No new import, and no binding of minimize, Popen, kill, multiprocessing or an Excel reader. The diff's `+` lines contain no process paths.
  - The `minimize` import inside `_run_local` is still local, resolved at call time, so monkeypatched fakes keep K1 at 0 for T11.
  - New globals (`_brief`, `_WarnBox` attributes, constants) hold no original objects, so the alias audit stays clean.
- **Byte binding:** the old h sha (fa4c1277…) appears only in b0/b2 records: `BOOTSTRAP_A`, `ALLOW_A_TABLE.static_crosscheck`, `judge_try2`.
  - `run_c.py` skips IMPL_FILES (h is one).
  - The run-mode `ALLOW_A.json` does not bind h.
  - No test pins h.py bytes. E-series tests use the path string only as an out-of-list key.

## Tests traced (one-line verdict each)

`tests/test_reil_c4a.py`:

| Test | Verdict |
|---|---|
| T11 `the_recorder_keeps_20_keys…` | PASS — 20 keys exact; w20 overflows; w00 count 2; (22, 21, 1, 0); exact `is False`. |
| T11 `truncation_at_240_bytes_and_a_prefix_collision…` | PASS — key = first 240 chars; (2, 1, 0, 2); the 가×200 key is 238 B, a prefix, `n_truncated` 1. |
| T11 `the_recorder_retains_only_its_five_slots…` | PASS — slots unchanged, no `__dict__`; 20 keys ≤ 240 B; (100, 80, 100); types `[int, int, int, bool]`. |
| T11 `a_late_unknown_option_after_the_key_cap…` | PASS — flag set although overflowed; the run raises Structural OptimizeWarning; partial six = expected (21, 21, False, 1, 0); `n_eval` 0. |
| T11 `an_early_structural_error_partial_keeps…` | PASS — RuntimeError from the fake minimize; frames: test file, then h.py, so `ours` and structural inside the block; six fields = `want`. |
| T11 `the_run_aggregate_caps…` | NOT h — `c4a.warnings_summary_a` is still a skeleton (RISK-2). |
| T12 `the_single_n5_judgment…` | PASS — c 0.25; budget 0.0 eligible; solver_error `n_eval` 0 → `format_ok is True`; `n_eval` True → `is False`; all 9×2 bad rows → format_error with str reason and `c` None. |
| T12 `StopRule_A` ×7 (incl. the 4-param malformed test) | NOT h — skeleton. The h contract is consistent; see RISK-1 for the prefix. |
| T17 `bad_rows_from_the_final_drain…`, `a_zero_evaluation_solver_error_row…` | NOT h (RunnerA). h semantics match: converged with `n_eval` 0 or NaN wall → `format_ok` False; solver_error with `n_eval` 0 → True. |

`tests/test_reil_c4_0b2.py`:

| Test | Verdict |
|---|---|
| `test_b0_1_phase_a_rows_are_unchanged…` | PASS on all three exact dicts: normal 0·0·True·0·0, solver_error 0·0·True·0·0, unknown partial 1·1·True·0·0 with traceback `[msg]`. Key sets match. First run since the b0 edit (b2 ran only 2 files). |
| `test_b0_2[profile\|simultaneous\|nominal]` | PASS — UNKNOWN key stored; `x_free` / `x` / status / termination / `n_eval` kept; no witness or value. |
| `test_b0_3`, `test_b0_4`, `test_b0_5` | PASS — flow unchanged; no warnings or key-set assertions. |
| `p_2[*]`, `s_3`, `n_1`, `n_2`, `r_1`, `r_2`, `c_*` (incl. `c_8` via fork `supervise_runner`) | Unaffected — rows are JSON-safe; no warnings or key-set assertions. |

`tests/test_reil_c4_0b1.py`:

| Test | Verdict |
|---|---|
| `test_08_a_run_records_reeval…` (real COBYQA via spy) | Unaffected. |
| `test_08_a_util_error_is_solver_error_and_our_error_is_structural` | PASS — solver_error row; patched `witness` raises Structural via the `run_local` outer handler. |
| `test_08_rho_runs…` | PASS — KeyError in `_check_task` before the box, so no fields; `pytest.raises(Exception)`. |
| `test_07_*`, seal / dryrun `HStop` tests | Do not reach the changed code. |

`tests/test_reil_c4_0b1_fix.py`:

| Test | Verdict |
|---|---|
| `n1_a` (fork; MemoryError inside the block) | PASS — (3, 2), MemoryError. |
| `n1_b` (real COBYQA + unknown option) | PASS — scipy 1.17.1 `_minimize_cobyqa` emits `"Unknown solver options: not_a_cobyqa_option"` first, so the key is stored and the flag set. |
| `n1_c` | PASS. |
| `n1_d`, `n2_b`, `n2_c[*]`, `n2_d`, `n3_a`, `n3_b`, `n3_c` | PASS — unchanged flow. |
| `a1_*` | Do not reach the changed code. |

`tests/test_reil_c4_0b1_fix2.py`:

| Test | Verdict |
|---|---|
| `r1_a` | PASS. |
| `r1_b` (fork) | PASS. |
| `r1_c` (warn + util error → error kept, structural, no return fields) | PASS. |
| `r1_d` | PASS. |
| `r1_e` (real COBYQA) | PASS. |

Other files:

| File | Verdict |
|---|---|
| `tests/test_reil_c4_0b2_fix.py` `n1_a` (`direct_runner`; stop text from `info` type / origin / stage / message) | PASS. `n1_b` does not reach h. |
| `test_reil_c4e.py`, `test_reil_c4e_fix.py`, `test_reil_c4e1_launch.py`, `test_reil_c4e1_runner.py` | Do not import h — unaffected (the runner file is skipped without `REIL_C4E1_RUNNER_UNDER_TEST`). |
| `test_reil_c4_0a.py`, `test_reil_c4_0a_fix.py` | Use e3a only — unaffected. |
| `test_c4a_callcount.py` | Does not reference h. Alias audit clean for h. |
