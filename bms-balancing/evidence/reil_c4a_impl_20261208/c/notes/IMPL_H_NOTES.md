# C4-A stage c — I3 implementation notes (`bms-balancing/scripts/reil_c4_h.py`) — 2026-12-08

Spec: `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` §3 I3 (133–171), §3 I4 (173–198), §6-1 T11/T12, §6-3 (467–474).
Only `scripts/reil_c4_h.py` was edited. Nothing was staged, committed or pushed. No test was run.

## 1. File identity

| | b0 (HEAD 7706d58, = index) | after c |
|---|---|---|
| sha256 | `fa4c12779f7f54cec9021fa8d3525b15195cbd74d4942d1882101403235d8e3d` | **`7c614cd1a5d2e8e1720339385b63f235c4fa328a7b25a53e094c689a82e9209a`** |
| bytes / lines | 69,234 / 1,180 | 72,864 / 1,236 |

- `git diff --numstat` = `76 20`. AST parse OK with the system python3 (3.13.18), also with `feature_version=(3, 11)`.
- Every added f-string has no quotes or backslashes inside `{}`, so it is valid in 3.11 (the system interpreter is 3.13, which is more lenient).
- `grep -c NotImplementedError` = 0.
- No trailing whitespace or tabs in the added lines. Line lengths are ≤ 129 (the file already has lines up to 160).
- **Line numbers kept.** Every hunk before line 1012 replaces lines one-for-one. So every h.py line that v4, the test docstrings and the run-a skeleton cite keeps its b0 number:
  - 737 `_partial` · 807 `_run_local` · 812 `_check_task` · 814 `t0`
  - 836 `with` · 840 `minimize(` · 842–845 early structural · 856–859 unknown option
  - 875 `_assess` · 877 `wall = t1 − t0` · 881 `run_local`
- Only the b0 block's bodies grew. `dryrun` moves 1077 → 1133 and `main` moves 1156 → 1212 (+56). Nothing cites those lines.

## 2. Diff summary (existing lines changed and why)

| where (line) | before | after | why |
|---|---|---|---|
| `_partial` 738–739 docstring | "경고 원문" | "경고 여섯 필드 · `acc["wbox"]` 의 그 시점 값 · 기록기 전에는 없음" | v4 151 |
| `_partial` 744–746 | `caught = acc.get("caught")` → `part["warnings"] = sorted({…})[:20]` | `box = acc.get("wbox")` → `if box is not None: part.update(box.fields())` | v4 150–151. All six fields at that time; no box means no fields (never zero-filled). acc without a box (hb `run_nominal_grid`, early `run_local` errors) behaves exactly as before. |
| `_run_local` 835 | `res, err = None, None` | `res, err, box = None, None, _WarnBox()` | Creates the box. It is not visible to `_partial` until 837. Placed here to keep line numbers. |
| 836 | `with warnings.catch_warnings(record=True) as caught:` | `with warnings.catch_warnings():` | v4 135 |
| 837 | `acc["caught"] = caught` | `acc["wbox"], warnings.showwarning = box, box.show` | v4 135 and 150. The hook is installed inside the block, and `__exit__` restores `showwarning`, `_showwarnmsg_impl` and the filters. `acc["wbox"]` is set at the same point where `acc["caught"]` was. |
| 838 | `warnings.simplefilter("always")` | unchanged | v4 135 |
| 847–848 | `msgs = sorted({…})` · `row.update(…, warnings=msgs[:20])` | `wf = box.fields()` · `row.update(n_eval=…, n_nonfinite=…, **wf)` | v4 144. The normal and solver_error rows both get the six fields. |
| 856 | `if any("Unknown solver options" in m for m in msgs):` | `if box.unknown_option:` | v4 150. The flag is set independently of key storage, so a late warning after the 20-key cap still stops. |
| 858 | `"traceback": msgs[:3]` | `"traceback": wf["warnings"][:3]` | Same info dict shape (v2). The first 3 sorted stored keys. |
| 1012–1014 comment | "b0 골격 … 이름 · 서명만 … c 에서 채우고 … 바꾼다" | "b0 에서 골격 · c 에서 구현 · 같은 c 에서 `_run_local` · `_partial` 을 `acc["wbox"]` 로 바꿨다" | Task instruction. |
| 1031 `_WarnBox` docstring | "연결은 c 에서" | "`_run_local` 에 c 에서 연결" | Tense only. The contract is unchanged. |
| 1047–1083 | 3 × `raise NotImplementedError` | `__init__` · `show` · `fields` bodies | Docstring contract (§3). |
| 1099–1121 | `raise NotImplementedError` | `cost_sample_judgment` body | Docstring contract (§3). |
| 1124–1129 | — | new private `_brief(v)` (repr[:80], never raises) | Reason strings must never raise (contract). No name collision (checked: no duplicate top-level names). |

Unchanged:
- Names, signatures and qualnames: `show(self, message, category, filename, lineno, file=None, line=None)`, `fields(self)`, `cost_sample_judgment(done)` (checked by AST).
- `__slots__` = `("counts", "n_total", "n_overflow", "n_truncated", "unknown_option")`.
- The constants.
- The `cost_sample_judgment` docstring, byte for byte. The other agent relies on it.
- No new imports, no import-time code, and no new global, default or class attribute that holds a K-function.

## 3. Implementation (contract → code)

### `_WarnBox.show`

1. `n_total += 1`.
2. `text = f"{category.__name__}: {message}"`. This is the same string the old code built from `w.category.__name__` and `w.message`, because `_showwarnmsg` passes `msg.message` (the Warning instance).
3. `WARN_UNKNOWN_OPTION in text` (the full text) sets `unknown_option = True`.
4. `b = text[:241].encode("utf-8", "surrogatepass")`. Every character is at least 1 byte, so the first 241 characters are enough to decide whether the text exceeds 240 bytes. This also bounds the work per warning.
5. If `len(b) > 240`:
   - set `cut = 240`;
   - step back while `(b[cut] & 0xC0) == 0x80` (a continuation byte means the character was split);
   - `key = b[:cut].decode("utf-8", "surrogatepass")`;
   - `n_truncated += 1`.

   Otherwise `key = text`. The key is always an exact prefix of `text`.
6. An existing key adds 1. Otherwise, if `len(counts) < 20`, it becomes a new key with count 1. Otherwise `n_overflow += 1`.

It prints nothing and returns None.

### `fields()`

- `warnings` = `sorted(counts)` (a new list)
- `warnings_n_total` = `n_total`
- `warnings_n_distinct` = `len(counts) + int(n_overflow > 0)`
- `warnings_distinct_exact` = `n_overflow == 0 and n_truncated == 0` (always a real bool)
- `warnings_n_overflow`, `warnings_n_truncated`

The keys are equal to `WARN_FIELDS` in the same order. I checked this by AST against `WARN_FIELDS`, the test's `SIX` and `NOWARN`, and the three 0b2 dicts (each of the five new keys appears 3×).

### `cost_sample_judgment(done)`

1. Input that is not a dict → format_error.
2. `termination == "solver_error"` (str) → `excluded_solver_error`, c None, reason None, `format_ok = (non-bool int and n_eval >= 0)`.
3. termination not a str, or not in `COST_TERMINATIONS` → format_error.
4. wall is bad if it is a bool, not an int or float, a non-finite float, or `< 0`.
5. n_eval is bad if it is not a non-bool int or not `> 0`.
6. Neither is bad → `eligible`, `c = wall / n_eval` (exact Python division on the original values), reason None, format_ok True. An `ArithmeticError` from a huge int becomes format_error.
7. Every format_error has c None, format_ok False and a reason string that starts with `"비용 표본 형식 오류 — "`. The function never raises.

## 4. Per-test trace (functions exercised → why each assert holds)

### D. Targets in `tests/test_reil_c4a.py` that hit my code

| test | exercised | why each assertion holds |
|---|---|---|
| `test_t11_the_recorder_keeps_20_keys_counts_overflow_and_reports_a_lower_bound` | `__init__` · `show` · `fields` | After 20 distinct 16 B keys, `fields()` equals the literal (sorted list · 20 · 20+0 · True · 0 · 0). `w20` is new at 20 keys, so overflow is 1. `w00` exists, so its count is 2. The tuple is (22, 21, 1, 0). `exact` is the object `False` (`1 == 0` short-circuits). There are 20 keys and `w20` is not among them. `counts["UserWarning: w00"] == 2`, and `unknown_option is False`. |
| `test_t11_truncation_at_240_bytes_and_a_prefix_collision_make_the_distinct_count_inexact` | same | The 314 B ASCII text is sliced to 241 characters = 241 B > 240. `b[240]` = 0x78 is not a continuation byte, so the key is the first 240 characters = `("UserWarning: "+base)[:240]`. Both texts give the same key (count 2), so `list(counts) == [key]`, the tuple is (2, 1, 0, 2), and `exact` is False (truncated 2). For "가"×200 (613 B): `b[240]` and `b[239]` are continuation bytes, so cut = 238 and the key is "UserWarning: "+"가"×75. That is 238 B (237 < 238 ≤ 240), a prefix, and `n_truncated` is 1. |
| `test_t11_the_recorder_retains_only_its_five_slots_with_at_most_20_keys_of_240_bytes` | same | Each of the 100 texts is 416 B and their first 16 characters are distinct, so there are 20 keys of exactly 240 B, 80 overflows and 100 truncations. `__slots__` is unchanged. There is no `__dict__`: the class is slotted and `__init__` assigns only the 5 slots. The sum is 4,800 ≤ 4,800, the count values are `int`, and the types are [int, int, int, bool]. |
| `test_t11_a_late_unknown_option_after_the_key_cap_is_still_a_structural_stop` | `show` + `run_phase_a` → `run_local` → `_run_local` (`minimize` = the fake via the local import at line 811) → `_partial` | Unit part: the flag is True, overflow is 1, and the text is not stored. Run part: the hook is installed at 837, and the 21 fake warnings give 20 keys (w00–w19), overflow 1 and `unknown_option` True. The normal return fields are written (`termination` "converged", since `success` is True). Line 856 then raises `Structural` (`type` "OptimizeWarning"). The partial's six fields are (sorted w00–w19 · 21 · 21 · False · 1 · 0), and `n_eval` is 0 because the fake never calls `fun`. |
| `test_t11_an_early_structural_error_partial_keeps_the_warning_counts_at_that_point` | `show` · `fields` · `_run_local` 842–845 · `classify` · `_partial` | The fake warns a, b, a and then raises `RuntimeError`. `classify`: the deepest frame (the test file) is neither ours nor scipy, and the next one (`_run_local`) is in `_OURS`, so origin is "ours" and kind is structural; `type` is "RuntimeError". `_partial` runs inside the block, where `acc["wbox"]` is set, so the six fields equal `want` (["UserWarning: a", "UserWarning: b"] · 3 · 2 · True · 0 · 0). |
| `test_t12_the_single_n5_judgment_classifies_samples_solver_error_exclusions_and_format_errors` | `cost_sample_judgment` | converged 2.0/8 → eligible with c `0.25` and format_ok `True`. budget 0.0/3 → eligible (0.0 is not < 0). solver_error with n 0 → excluded, c None, format_ok `True` (`n_int and 0 >= 0`). solver_error with n True → format_ok `False`. Each of the 9 bad rows × 2 terminations → format_error, format_ok `False`, c None, reason a str. |

Targets that only consume the contract (implemented by the other agent; my outputs for their inputs):
- **T12 StopRule_A (8 functions, 11 nodeids):**
  - `_d(nan)`, `_d(-1.0)`, `_d(1.0, n_eval=True)` and `_d(1.0, n_eval=0)` → format_error, never an exception.
  - `_d(k)` with n 1024 → eligible with `c = k/1024`. This is exact in binary, so the boundary 990 + 8·1024·(5/1024)/4 = 1000.0 is exact.
  - solver_error rows (n 0 or 5) → excluded with format_ok True.
- **T17 RunnerA P4:**
  - `_done` rows → eligible.
  - converged with n_eval 0 → format_error.
  - wall NaN → format_error.
  - A row without `t_end`, or with wall ≠ t_end − t_start, is still eligible here. P4's own time checks catch those.
  - solver_error with n_eval 0 → excluded with format_ok True (not a row error).
- `test_t11_the_run_aggregate…` uses only `c4a.warnings_summary_a` on hand-built rows, so it does not depend on h.py.

### C. Regression tests (every test that drives `_run_local` / `_partial`)

| file :: test | path through my change | why it stays green |
|---|---|---|
| 0b2 :: `test_b0_1_phase_a_rows_are_unchanged_by_the_generalization` (exact dicts) | normal / solver_error / unknown-option partial | (1) Normal: the row keys are BASE ∪ {n_eval, n_nonfinite} ∪ six ∪ RET ∪ {value, components, reeval_error, witness, feasibility_class, residuals, active, n_out_PE, n_out_NE, state} ∪ TIMES. The fake minimize and fake util warn nothing (the old expectation was already `warnings: []`), so the values are 0 · 0 · True · 0 · 0, which equals `want`. (2) solver_error: the ValueError comes from the util frame, so it is local. The row gets the six fields with zeros and the nulls, and equality holds after `pop("error")`. (3) Unknown-option partial: the single warning text is 60 B and is stored. The partial is row ∪ count ∪ six ∪ stop_error, and `stop.traceback == [msg]` (`wf["warnings"][:3]`). The counts (1 · 1 · True · 0 · 0) equal `part` (`t_start` excluded). Dict `==` ignores order. |
| 0b2 :: `test_b0_2_…` [profile · simultaneous · nominal] | Phase B through `h.run_local` | The UNKNOWN text is the first stored key, so `any(UNKNOWN in w for w in part["warnings"])`. `x_free`, `x`, status, termination and n_eval are unchanged code. witness and value are absent. |
| 0b2 :: `b0_3`, `b0_4`, `b0_5`, `p_2`×3 (real COBYQA), `p_7`, `s_3` (real), `n_2` (real, refine), `c_8` (fork supervise + Phase B) | `_run_local` | No assertion reads the warning fields. The flow is unchanged. The fork rows are JSON-able (list[str] / int / bool). b0_4's ZeroDivisionError in `hb.residuals_b` goes through the `run_local` catch-all, so origin is "ours" and the partial has the six fields. p_7's seal failure is raised in `make_problem` before the box exists, so the partial has no fields. |
| 0b2 :: `n_1` (`hb.run_nominal_grid`) | `_assess` with an acc that has no `wbox` | `_partial` adds no fields, exactly as before. |
| 0b2_fix :: `test_n1_a_a_wave_one_structural_stop…` | `hb.direct_runner` → first `run_phase_a` → unknown option | `Structural("OptimizeWarning")`, so the stop string contains "OptimizeWarning". The 1 STARTED_INTERRUPTED + 255 NOT_STARTED accounting is unchanged. |
| 0b1 :: `test_08_a_run_records…` (real COBYQA ×2) | `_run_local` | The DRY_OPTIONS are valid, so the flag stays False (the old full-text check would also have been False). Assertions cover only termination, witness, value, residuals and bounds. |
| 0b1 :: `test_08_a_util_error_is_solver_error_and_our_error_is_structural` | solver_error row; then `witness` → 1/0 in `_assess` | The local error is a row. The ZeroDivisionError goes through the `run_local` catch-all to `Structural`. |
| 0b1 :: `test_08_rho_runs…` | ρ row; `denominators={}` → KeyError in `_check_task` | The row is valid. The second call raises `Structural` (an Exception) before the box exists, so there are no fields. |
| 0b1_fix :: `n1_a` (fork, MemoryError on the 3rd call) | partial inside the block | `n_eval` 3 and `n_nonfinite` 2 are unchanged. The partial also carries the six fields. |
| 0b1_fix :: `n1_b` (real COBYQA + unknown option) | `show` (scipy `_check_unknown_options` warns first) → flag | The key "OptimizeWarning: Unknown solver options: not_a_cobyqa_option" is stored, so `any("Unknown solver options" in w)`. `stop_error.type` is "OptimizeWarning". n_eval > 0. |
| 0b1_fix :: `n1_c`, `n1_d` (fork), `n2_b`, `n2_c`×2, `n2_d` (fork), `n3_a`, `n3_b`, `n3_c` | unchanged branches | No warning assertions. In each partial the six fields are extra keys, and none of them is `witness` or `value`. |
| 0b1_fix2 :: `r1_a`, `r1_b` (fork), `r1_c`, `r1_d`, `r1_e` (real) | unknown-option paths with and without a return | r1_c: the warning comes first, then the util ValueError is classified local; the flag stops the run; and the partial has no x, fun, status, message, nfev, nit, termination, witness or value (the six fields do not overlap), with n_eval 1. The others behave as in b0_2 and n1_b. |

## 5. Decisions on ambiguities

| # | point | decision | basis |
|---|---|---|---|
| D1 | Where to create the box | Create it on line 835 (`res, err, box = None, None, _WarnBox()`) and assign `acc["wbox"]` together with the hook on line 837, inside the block. Partials before 837 have no fields. | v4 151 "기록기가 아직 없으면 필드를 넣지 않는다". Line numbers preserved (§1). |
| D2 | `info["traceback"]` of the unknown-option stop | `wf["warnings"][:3]`: the first 3 sorted stored keys, the same shape as the old `msgs[:3]` and equal to `[msg]` in 0b2. If the unknown-option warning overflowed the cap, its text is not in the traceback, because the box cannot retain it with the slots fixed. The message still says "알 수 없는 옵션 경고". | v4 150 "(v2 그대로)" |
| D3 | `warnings` when more than 20 distinct texts arrive | The first 20 keys seen, sorted, replacing "the 20 smallest of the sorted set". This is the box semantics v4 requires. No regression test has more than 20 distinct. | v4 139 · 144 |
| D4 | `n_truncated` unit | Per occurrence, including warnings that overflow. | Docstring "잘리면 += 1" · T11 (2 and 100) |
| D5 | Lone surrogates in a warning text | `surrogatepass` on both encode and decode. The key stays an exact prefix and `show` cannot raise. The old code stored such texts verbatim too, so this changes nothing downstream. | Docstring "키는 언제나 text 의 앞부분" |
| D6 | `reason` for excluded_solver_error | `None`. The docstring names a reason only for format_error. A non-None reason could make a `reason`-based StopRule_A stop on a solver_error row, which the docstring forbids. | Docstring 1072 · run-a 192–193 |
| D7 | Non-dict `done`, a non-str termination, or `c` that cannot be represented (a huge int) | format_error with a reason, never an exception. Strict types: numpy integers are not "int", and np.float64 is accepted as a float subclass. | Docstring "예외를 던지지 않는다" · "(bool 아닌 int · float)" |
| D8 | Reason text | Starts with `"비용 표본 형식 오류 — "` and names the termination and the bad field(s). StopRule_A builds its own "… — task <id> …" from `COST_FORMAT_PREFIX` (run-a 93 · 192). | v4 177 · run-a skeleton |

## 6. Not made consistent / observations (none blocks GREEN as far as I can trace)

- No test looked inconsistent with the spec for I3/N5. No test was edited.
- D2 and D3 are spec-mandated narrowings of diagnostics. They are worth one line in the result §.
- The `_assess` re-evaluation warnings stay outside the capture (line 875, after the block). This matches v4 152 ("미집계 (stderr)").

## 7. K-call risk

- **My change adds no calls to K1–K7, no import, and no binding at import time.**
  - `minimize` is still taken from the function-local `from scipy.optimize import Bounds, LinearConstraint, minimize` (line 811) at call time, so the T11 monkeypatch applies and K1 is 0 in T11.
  - The only library calls are `warnings.catch_warnings`, `warnings.simplefilter`, `str.encode` / `decode`, `sorted`, `math.isfinite` and `repr`.
  - The counter's alias audit sees `_brief` (no defaults) and `show`'s defaults (`None`, `None`). Neither is an original object.
- The counter's install-integrity check runs at teardown, after `monkeypatch` has restored `scipy.optimize.minimize`. This is the same situation as the existing 0b2 tests.
- **Pre-existing, unrelated to h.py:** STATIC_REVIEW §5 found that matplotlib's `fc-list` subprocess runs when the util copy is loaded. The GREEN runner (`c/run_c.py`) inherits the b1/b2 env, which sets `MPLCONFIGDIR` to the prebuilt cache (`…/scratchpad/c4a_mplconfig_20261208`, see `mpl_cache/`). Nothing in h.py touches this.
- GREEN prechecks (`c/run_c.py` 42–82): h.py is listed in `IMPL_FILES` (sha recorded only), and it requires a clean committed tree. The orchestrator must commit h.py before GREEN.

## 8. Rule-compliance disclosure

- **Not done:** no pytest, no import of repo modules, no repo scripts, no venv python, no pip or network, and no git add, commit, push, checkout, stash or reset.
- **Read-only git:** `git diff`, `git show HEAD:… | sha256sum`, `git log`, `git status`.
- **Shell reads:** Grep / Read tools, `sed -n`, `wc`, `sha256sum`, `ls`, `od`, `awk` / `sort` / `uniq` pipes.
- **System `python3 -I` (3.13.18) runs:**
  - `ast.parse` syntax checks (×3, one with `feature_version=(3, 11)`);
  - one AST-only literal extraction over the text of h.py, `tests/test_reil_c4a.py` and `tests/test_reil_c4_0b2.py`, to compare `WARN_FIELDS`, the `fields()` keys, `SIX` / `NOWARN`, the slots and the signatures (stdlib only, nothing imported or executed);
  - one stdlib line-length measurement of h.py as text;
  - `print(sys.version)`.
