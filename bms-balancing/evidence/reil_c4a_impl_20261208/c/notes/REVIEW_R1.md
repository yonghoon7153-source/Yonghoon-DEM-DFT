# REVIEW_R1 — `bms-balancing/scripts/reil_c4a_run.py` (static · read-only · scope = everything except StopRule_A / RunnerA / execute_a)

- Target bytes: HEAD = working tree, sha256 `33095683899d718547b21f710eb87172d8359da6a120aad47b857ff491f675a7` (1,922 lines). Skeleton baseline `7706d58`.
- Method: read code, spec v4 (§3 I1/I2/I4, §4, §5-1, §6-1, §8), env-binding correction, test file (all 1,612 lines), launcher,
  and the dependency modules (h · hb · mon · e3a · c5 · p0 · c6_profile · E `reil_c4e_run.py`). No pytest, no repo import, no repo code executed.
  Tools used: `git diff/show`, grep/Read, AST-only scripts (`review_tools/ast_names.py`, `review_tools/const_parity.py`), `/usr/bin/python3.11 -I`
  `ast.parse` + `symtable` (grammar/scoping under the venv's 3.11), stdlib JSON/sha reads of data files.
- Implementer notes (`IMPL_*_NOTES.md`) and `REVIEW_H.md` were NOT read.

## Verdict

**No WOULD_FAIL_GREEN found in my scope.** Every assert of the 25 in-scope nodeids holds on my trace, no unexpected exception escapes, and the
in-scope paths make zero K1–K7 calls. Confidence ≈ 95 % (residual = things only a run can show, e.g. an environment difference I could not see).

Static checks that passed:
- 3.11 grammar: `ast.parse` OK and `symtable` OK with `/usr/bin/python3.11` (no PEP 701 f-strings, no 3.12+ APIs found by grep).
- Unresolved names: 0 in every scope function and helper (AST tool).
- Every `c4a.<attr>` / `h.<attr>` the test file uses exists at module top level (AST cross-check).
- Signatures and docstrings of every scope function are byte-identical to b0 (`7706d58`) — the tests' contract did not move.
- Module import side effects are unchanged from the RED skeleton (only stdlib imports and literal constants added). The module never references
  `subprocess` / `Popen` / `os.kill(pg)` / `multiprocessing` / `scipy` / `pymoo` / `openpyxl` / `pandas` / git (grep = 0), so the alias audit
  (`tests/c4a_callcount.py` 843–892, identity match against `_ORIG`) has nothing to flag in `scripts.reil_c4a_run`. Default args hold only
  `time.monotonic`, `BMS`, `SOURCES_A_RELPATHS`, `N_WORKERS`, … (not instrumented). Lazy imports (`seal_sources_a` → launcher, `_load_inputs_a` →
  numpy) are not reached by any test.

Real data verified (stdlib reads only):
- `evidence/reil_p0_20261006/P0_RESULT.json` sha = `3875e650…` = `P0_RESULT_SHA256`; 11 analysis rows, int rows 0–10, all status OK;
  endpoint gate (Fraction rule of `h.endpoint_gate`) rejects all 11 rows → 22 gated J_Vs units → 77 × 128 = 9,856 · 9,856 − 22 × 128 = 7,040.
- `reil_c4_arrays_20261013/MANIFEST.json` sha = `861c33ac…`; name set = 4 npy + ARRAYS.json; all entries = bytes.
- New C6 `reil_c6_rebuild_20261124/MANIFEST.json` sha = `44e7900e…`; it carries the four `sobol_*.npy` entries and each equals the arrays
  folder's npy bytes (direct match). `ARRAYS.json` still records the OLD `c6_manifest_sha256` = `4f120948…` → `check_arrays_a` correctly only
  records it (543–545) and binds through the direct match (524–528). Conforms to the correction record.
- `evidence/reil_c4e1_20261106/run/` = exactly the 8 names of `E3A_RUN_FILES`, every sha equal.
- `COBYQA_OPTIONS.json` (new seal) has `options`; `h.OPTIONS["maxfev"]` = 2000 (int) → `prepare_a` step 9 passes.
- tmp/scratchpad/repo are ext4 (`/dev/vda`) → `os.link` in `publish_store_a` works in GREEN (TMPDIR = SP/c4a_tmp_20261208) and in the real run.

## Findings (most severe first)

| # | Severity | file:line | Scenario |
|---|---|---|---|
| F1 | SPEC_DEVIATION (minor) | `reil_c4a_run.py:1759` (IDENTITY content in `_finish_a`) · `1685` (HEADER) | v4 §4-2 item 4 (line 301): "원장 파일 sha · §N 원문 sha · 요청서 sha 를 `HEADER` · `IDENTITY` 에 남기고". The three shas (returned by `check_approval_a` 708) go only into HEADER (`header["approval"]`); `IDENTITY.json` = {start, end, changed, rehash_error} has none of them. No test checks this. Fix: copy `approval["ledger_sha256" / "section_sha256" / "request_sha256"]` into IDENTITY (via prep). |
| F2 | SPEC_DEVIATION (documented) | `reil_c4a_run.py:71` (mirror `reil_c4a_launch.py:133`) | LIMITS_A adds `rss_gap` 5.0 and `disk_gap` 15.0 — numbers not in v4 (§3 I4 196–197 lists only rss · disk_new · disk_free; grace in §8 517). They are required by `mon.supervise` (monitor 249–250 read `limits["rss_gap"/"disk_gap"]`) and come from the accepted E precedent (`reil_c4e_run.py:78–79`), but v4 §10 (555) lists "새 수치 … 의 채택" as not done in this stage. Both copies are equal (T14 parity holds). Must be surfaced explicitly in the result review / execution request binding block. |
| F3 | RISK (low · spec ambiguity) | `reil_c4a_run.py:1432–1457` (`validity_a`) with `1121–1124` · `1170–1185` | §5-1 validity (341) requires "용량 확인 ①–⑤ 초과 0". A check-① trip (supervise reason "디스크 표본: … 여유 … (하한 …)") becomes only the first reason; validity sees it only if ② (P6 re-measure) also exceeds. Scenario: ① trips on `disk_free` (free space low), free space recovers before ② → P6 passes → `runner.ok` True → `validity_a` valid True with "① 초과" in the record. For `disk_new` ② always re-catches (bytes do not shrink). The I3 table (159) says "② 에서 다시 잰다", so this is defensible — decide and document which rule wins. |
| F4 | RISK (low) | `reil_c4a_run.py:1411` | "배타 이름 바꾸기" is implemented as `os.link(tmp, target)` + unlink tmp. Correct (fails if target exists, no overwrite) but needs hard-link support; on a FS without it every publish fails (one attempt) → STORE_A absent, validity false. Verified ext4 for GREEN and for the real evidence folder (repo). |
| F5 | NIT (parity) | `reil_c4a_run.py:1603–1698` vs `reil_c4a_launch.py:926–932` | launcher precheck also refuses `execution_request` == `IMPL_REQUEST` and a non-positive `disk_new`; run-a has neither explicit check. Implicitly covered: v4 contains 0 ```` ```c4a-binding ```` blocks (grep), so `_one_block` (693) refuses it; LIMITS_A is a constant. Consider adding the explicit IMPL_REQUEST refusal for symmetry (§4-2 "implementation_basis 를 실행 승인으로 받지 않는다"). |
| F6 | NIT (parity) | `reil_c4a_run.py:683` · `1914` vs `reil_c4a_launch.py:548–552` | `(Path(bms)/rel).resolve()` can raise `ValueError` (NUL in ledger JSON path) / `RuntimeError` (symlink loop); `json.loads` can raise `RecursionError`. Launcher catches these and refuses; run-a lets them escape as non-C4AStop → `main` (catches only C4AStop/HStop) dies with a traceback (rc 1, not 3). Still fail-closed. |
| F7 | NIT | `reil_c4a_run.py:1626` | §4-2 3 (298–299): binding `sources_a.sha256` = "받은 목록 인자". run-a binds the *measured* list sha (`_sha_or_none(sources)`), then `load_sources_a` (1635) forces measured == `--sources-sha256`. Outcome-equivalent (both refuse), only the refusal reason differs when the list file ≠ argument. |
| F8 | NIT | `reil_c4a_run.py:1520–1530` · `1625–1627` | run-a has no `--frame-sources` argument, so `sources_a_frame.path` in `consumed` is read from the binding block being verified (self-referential); only its sha is measured independently. FRAME is the launcher's check (§3 I5), so acceptable — but state in the record that run-a's FRAME binding adds no path assurance. |
| F9 | NIT | `reil_c4a_run.py:75–76` · `1641–1643` · `1698` | `reil_c5_pilot._sibling` (c5 41–50) executes both `reil_p0.py` and `reil_c6_profile.py` inside the run-a process; `reil_p0.py` is in SOURCES_A but `reil_c6_profile.py` is not, so run-a's start/end identity never re-hashes it (only launcher EXTRA_EXECUTED pre/post — launch 57–59 · 899 · 964). Same as the E precedent (`MODULE_RELPATHS`) and documented in the comment; v4 §4-1 (278) says "구현 c 에서 import 그래프로 확정" — mention it in the result review. |
| F10 | NIT | `reil_c4a_run.py:1351–1353` (vs `reil_c4_hb.py:1358–1386`) | `counts_a.identities` are tautological over `plan_counts`' own fields (they hold even with duplicate `planned_units`), so they can never be False; the independent check is ROW_INTEGRITY_A. Fine per spec ("두 항등식"), just do not cite them as evidence. |
| F11 | NIT | `reil_c4a_run.py:1365–1384` | `warnings_summary_a` ignores the six warning fields inside STARTED_INTERRUPTED rows' `structural_partial` (h `_partial` 744–746 puts them there). "행마다 저장된 키" (v4 168) is ambiguous for partial rows — document the choice in `scope`. |
| F12 | NIT | `reil_c4a_run.py:533–538` | `check_arrays_a` ④ checks the local MANIFEST name set, not the folder's actual file set (an extra file in the folder passes). v4 319 "정확한 파일 집합"; E's `check_arrays` behaves the same; harmless (only the 4 npy are loaded). |
| F13 | NIT | `reil_c4a_run.py:342` · `373` | `plan_a` pins the P0 sha to the fixed constant (stricter than its docstring, which does not say so); `execution` counters are asserted by construction, not measured. |
| F14 | NIT | `reil_c4a_run.py:1650` | `prepare_a` creates `out` (step 6) before util load / P0 binding / options / gates / arrays; a later C4AStop leaves an empty `run/` and no HEADER — the reason survives only in stdout (captured by the launcher). Acceptable for a pre-start refusal. |

## Parity with the launcher (`scripts/reil_c4a_launch.py`)

- AST-evaluated constants, type-exact: `LIMITS_A` · `TIMES_S` · `N_WORKERS` · `TICK_S` · `DISK_EVERY_S` · `APPROVAL_SCOPE` (byte-equal) · `APPROVAL_KIND` ·
  `APPROVAL_DECISION` · `BINDING_KEYS` · `APPROVAL_KEYS` · `SOURCES_A_RELPATHS` · `SOURCES_A_SCHEMA` · `CHILD_WAIT_S` · `SEAL_MANIFEST_SHA256` ·
  `IMPL_REQUEST` — all SAME (tuples are tuples, floats are floats). `E3A_PREFIX` = `INPUT_E3A` = "E3A_"; `UTIL_BYTES` 33,754 = `DATA_FILES` util bytes.
  → T14 parity asserts (test 1270–1272) hold.
- Approval rules: `_section_bytes` ≡ `section_text`; `_fenced` · `_unique_pairs` · `_one_block` · `_key` · `_plain` · `_canon` identical; approval
  block rules ≡ `_approval_doc_problems`; binding rules ≡ `_binding_doc_problems`; returned record keys identical. Differences: run-a raises at the
  first problem (launcher collects); exception catching around `resolve` (F6); launcher-only extra checks (F5); launcher reads inputs via
  `_read_regular` (absolute · regular · no symlink), run-a via plain `read_bytes` (more permissive — covered by the launcher's precheck in the chain).
- Input names: `_input_files` (1497–1507) ≡ `measure_inputs` (765–793): `LFP_Data.xlsx` · `util_LFP.py` · `P0_RESULT.json` · `C6_MANIFEST.json` ·
  `ARRAYS_MANIFEST.json` · `E3A_<name>`. `p0_result` / `e3a_run` are not in argv — parity relies on both sides using the default constants (true for
  `launch_a` called from `main`).
- `consumed` values (real chain): `paths.data` = `str(xlsx.parent)` = launcher `str(data)` because argv passes `data/LFP_Data.xlsx`
  (launch 758) and launcher `main` uses `type=Path`; `work` · `evidence` · `sources.path` round-trip `str(Path)` unchanged; `times_s.child_wait`
  28,500.0 both; `limits_a` dict(LIMITS_A) both. No mismatch found.

## Real-data path (`prepare_a` · `run_a` · `build_parser` · `main`) — static

- Names / signatures all exist and match: `h.c5` · `h.e3a` · `h.p0` (h 37–42), `mon.owned(path, roots)`, `e3a.identity(*, venv, seal,
  manifest_sha256, env_identity=None)`, `c5.load_util(path, expected_sha) → (mod, str)`, `c5.GlobalStop`, `c5.check_options(table, options)`,
  `c5.model_digest`, `c5.BLAS_VARS`, `p0.SHA_XLSX/SIZE_XLSX/SHA_UTIL/SHEETS_REF/REF_STEP/REF_CELL/SHEETS_ANALYSIS/STEP_IDX/CELL_IDX`,
  `h.load_phase_a_arrays`, `e3a.E3aStop`, `hb.stage_a(unit_names, ctx, runner, store, arrays, n_workers)`.
- `_load_inputs_a` / `_binding_problems_a` are line-for-line E `load_inputs` / `binding_problems` (`reil_c4e_run.py` 415–472) with `h.ROWS`
  (= `e3a.ROWS`) and extra `isinstance` guards; ROW/REF key tuples identical.
- Step order = docstring = v4 §3 I1: fixed args → measure consumed → approval → sources → identity → input binding + arrays (C6 direct) → new
  `out` → util → Model/halfcell + P0 exact → options → gates → arrays. Name sets of `files_all` / `expected_all` are equal (13 inputs + 7 sources).
- argparse dest names match every `a.<x>` use; launcher `build_argv` passes all 14 run-a options; one JSON line on stdout with `ok` · `validity` ·
  `record` = what launcher `_child_result` (417–430) parses; rc 0 iff valid.
- `main` sets BLAS vars "before numpy" — true: no module in the import chain imports numpy at top level and no module-level call does (AST scan of
  h · hb · monitor · e3a · c5 · p0 · c6_profile · run), same as E (`reil_c4e_run.py` 828–829); the launcher also sets them in the child env.
- Real H COMPLETED rows (`_run_local` 815–877) carry every field `_completed_errors` requires, and `wall = t1 − t0` exactly; the monitor's
  `_jsonable` keeps floats unchanged — so ROW_INTEGRITY_A will not false-flag real rows. Monitor STARTED_INTERRUPTED rows carry `interrupt_reason`
  = the stop reason (None only if no stop) — a None would be (correctly, per §5-1) a field error.

## Tests traced (my scope — 25 nodeids)

| Test | Verdict |
|---|---|
| T01 `plan_a…real_p0_and_sealed_arrays` | PASS — 9,856 / 22 / 7,040 from real data; refusals (existing `out`, wrong manifest sha) raise C4AStop before `mkdir`; `plan2` not created |
| T02 `gate_keys_are_int…` | PASS — int keys 0–10, equals `h.endpoint_gate`, str keys and missing key 3 → C4AStop |
| T03 ×6 `an_input_sha_mismatch…[xlsx/util/p0/c6/arrays_manifest/e3a]` | PASS — positive table exact; one appended byte → C4AStop |
| T03 `a_missing_input_or_a_missing_expected_value…` | PASS — missing expected, missing file (OSError caught), bytes-only mismatch → C4AStop |
| T04 `changing_an_npy_and_its_local_manifest…` | PASS — positive record keys; `h.load_phase_a_arrays` self-consistency holds on the rewritten fixture; ② direct C6 match refuses both man args; wrong C6 sha refuses at ① |
| T05 ×4 `sources_a-{added,missing,changed,source_and_list}` | PASS — order ① sha → schema → set → entries → bytes; returned entries == list `files` |
| T06 `a_duplicate_in_place_of_a_run…` | PASS — ("duplicate", tid6) · ("missing", tid5); plan_counts blind; validity reason `ROW_INTEGRITY_A …` |
| T07 `127_and_129_rows_cancel…` | PASS — A: missing ta[7]; B: unplanned ta[7]; n_rows 127/129 |
| T07 `x0_or_run_id_different…` | PASS — x0_mismatch t[3], run_id_mismatch t[9] |
| T07 `legitimate_not_started_and_started_interrupted…` | PASS — 28 legit incomplete, structural [] |
| T07 `c2_a_row_whose_unit_differs…` | PASS — unit_mismatch for t[121] (NS) and t[5] (COMPLETED); rows unmodified; t[122] legit |
| T08 `legitimate_not_runs_are_counted…` | PASS — 4 not_run categories with reasons; identities True; integrity over {J_V\|A0\|2, J_D\|A0\|2} ok; validity True |
| T11 `the_run_aggregate_caps_truncated_keys_at_50…` | PASS — 50 kept (A_common=3), overflow 11, value 61, inexact 3, truncated 15, note/scope strings |
| T13 `store_a_round_trips_and_is_published_exclusively` | PASS — sha/bytes of published bytes, round trip equal, wrong sha → C4AStop, second publish refused without touching the file |
| T13 `a_write_failure_is_not_retried…` | PASS — out_dir is a file → NotADirectoryError caught, sha None, file untouched; validity reason `STORE_A …` |
| T14 `run_a_refuses_an_unbound_execution_approval…same_record` | PASS — section sha == sha(s151), 4 binding mismatches, §150, C4A_IMPLEMENTATION → C4AStop; launcher constants identical |
| T18 `the_absolute_deadlines_are_made_once…` | PASS — exact dict {1900.0, 27300.0, 27900.0, 28800.0} |

Also checked (other reviewer's tests, only where they pass through my functions): T09, T13 end-record, T17 handoff/validity lines, T18
execute tests — `row_integrity_a` · `counts_a` · `warnings_summary_a` · `publish_store_a` · `load_store_a` · `validity_a` · `handoff_a` raise
nothing on those inputs and return what the asserts read (e.g. T17 zero-eval: `hb.phase_a_complete` True → handoff `[U]`; T17 900.5:
excluded reason "P5 EXCEEDED_900"; T09: run_states {"NOT_STARTED": 256}, global_stops [STOP]).

## Delta review — fix batch R (`406f013` → `4ed91ae`, run.py sha256 `f1da2442…`) · launcher `e82456a`

Basis: the bytes reviewed above (`33095683…`) = `406f013` = `da39db3`. New run.py = `4ed91ae` = working tree (2,042 lines). The test file is unchanged
(`git diff --stat 406f013 e82456a` touches only run.py, launcher, judge v3 draft). Same rules: read-only, no pytest, no repo import, no execution.

**Verdict: still no WOULD_FAIL_GREEN in my scope.** R-A closes F1, R-F closes F6, R-B (RunnerA · other reviewer's code) addresses F3. No new finding
above NIT.

### What changed (AST body comparison of every function, old vs new)
- Unchanged in my scope: `plan_a` · `gates_a` · `check_gates_a` · `seal_sources_a` · `check_arrays_a` · `input_binding_a` · `_section_bytes` ·
  `_fenced` · `deadlines_a` · `row_integrity_a` · `counts_a` · `warnings_summary_a` · `publish_store_a` · `load_store_a` · `validity_a` ·
  `handoff_a` · `_input_files` · `_expected_inputs` · `_load_inputs_a` · `_binding_problems_a` · `build_parser` · `main` · `_plain`/`_key`/`_canon`/`_dumpb`.
- Changed in my scope (exception widening only, no rule change): `_read_bytes` (+ValueError, TypeError → C4AStop, 256) · `_json_obj` (+RecursionError,
  263) · `load_sources_a` (JSON +RecursionError 452; `resolve`/`is_file` wrapped 468–478) · `_binding_table` (+ValueError → error row, 576) ·
  `_one_block` (+RecursionError, 650–651) · `check_approval_a` (resolve wrapped 702–705) · `_bound_frame_path` / `_sha_or_none` (+RecursionError /
  ValueError) · `_finite` / `_n3` (no exception on huge ints) · `_completed_errors` (+OverflowError) · `prepare_a` (wrappers at 1700–1705, 1724–1729,
  1736–1743, 1745–1750, 1753–1757, 1774–1779; step order unchanged) · `run_a` (catch-all → C4AStop with type · `_where` file:line · message,
  1986–1989; C4AStop/HStop re-raised unchanged) · `_finish_a` (R-A IDENTITY keys 1863–1865; END `runner` + `line_errors`/`supervise_errors`;
  RULE_A `waves`). New: `_where`, `_check1_disk`, `StopRule_A._tick`. No new imports; two new string constants.

### (1) Re-trace of my in-scope tests against the new bytes
| Test | Verdict |
|---|---|
| T01 `plan_a` | PASS — body unchanged; refusals still C4AStop at the same conditions (existing `out`; manifest sha ≠ arg) before `mkdir`; `plan2` not created |
| T02 gates | PASS — unchanged (str keys / missing key 3 → C4AStop) |
| T03 ×6 + T03_a | PASS — missing file still FileNotFoundError → error row → `_stop` C4AStop; sha/bytes/expected-set refusals unchanged |
| T04 `check_arrays_a` | PASS — body unchanged; ② direct C6 refusal and ① sha refusal unchanged |
| T05 `sources_a-*` ×4 | PASS — same order and refusal points; for valid paths the wrapped `is_file`/`resolve` give the same `where_ok` |
| T06 · T07 ×4 · T08 | PASS — `row_integrity_a`/`counts_a`/`validity_a` unchanged; `_finite` identical for floats; `_completed_errors` same output on these rows |
| T11 aggregate | PASS — unchanged |
| T13 round trip · write failure | PASS — `publish_store_a`/`load_store_a` unchanged; NotADirectoryError still caught (ok False, sha None) |
| T14 `check_approval_a` + parity | PASS — `same_request` True for the fixture; 6 refusal sites unchanged; constants still identical (AST, type-exact) |
| T18 `deadlines_a` | PASS — unchanged |

- C4AStop expectations: every refusal raise in these tests is at an unchanged site. The widening only turns errors that were already exceptions into
  C4AStop; it adds no raise on a path that used to pass (no new check on valid inputs).
- Masking: the file has no `NotImplementedError` left (grep 0). New narrow handlers catch (OSError, ValueError, TypeError, RecursionError, and
  RuntimeError only around `Path.resolve`/`is_file`, which never raise NotImplementedError on POSIX); AssertionError is in none of them. The broad
  `except Exception` blocks (prepare_a, run_a, `_finite`, `_n3`) are not reached by any test or contain no test code. (T01's `forbid` AssertionError
  would be converted by prepare_a's util handler only if `prepare_a` ran; no test runs it.) The call counter's `CallBlocked` is a BaseException, so
  no `except Exception` can swallow a block, and the ledger decides failures anyway.
- Others' tests through my code: `_finish_a` with `_prep` headers (no `approval`) writes IDENTITY keys as None (JSON-safe); `rec["wave_rules"]`,
  `line_errors` and `supervise_errors` always exist in `RunnerA.record()`; no test reads these keys (grep). `_check1_disk` adds no P6 item in the
  existing tests (no test stop string starts with "디스크 표본:", and `_sup` disk samples are empty).

### R-A check (F1)
`IDENTITY.json` now has top-level `ledger_sha256` · `section_sha256` · `request_sha256` · `approval_section`, taken from `prep["header"]["approval"]`
(= the `check_approval_a` return also written to HEADER) and `header["approval_section"]`. This matches spec §4-2 item 4. It is consistent with the judge
v3 draft's check 13 (collects every `section_sha256` in run/HEADER.json and run/IDENTITY.json, requires all equal = launcher record). The launcher's new
`_identity_link` reads only IDENTITY `start`/`end` tables (keys = SOURCES_A relpaths, rows from `input_binding_a`), so the new top-level keys do not
interfere.

### (2) Launcher parity after `e82456a`
- `_one_block`: run-a 644–654 ≡ launcher 514–527. Same exception set (ValueError, RecursionError), and the three refusal templates are character-identical
  (launcher dropped its `[:300]` cut).
- Read/resolve: run-a `_read_bytes` (OSError, ValueError, TypeError) ≡ launcher `_read_plain` (OSError, TypeError, ValueError); run-a resolve catch
  (OSError, RuntimeError, ValueError) ≡ launcher `_approval_doc_problems` 585–586. `_section_bytes` ≡ `section_text`, `_fenced`, `_unique_pairs`,
  `_canon` unchanged on both sides.
- Constants re-checked by AST after both changes: all SAME (`LIMITS_A` · `TIMES_S` · `N_WORKERS` · `TICK_S` · `DISK_EVERY_S` · `APPROVAL_*` ·
  `BINDING_KEYS` · `SOURCES_A_*` · `CHILD_WAIT_S` · `SEAL_MANIFEST_SHA256` · `IMPL_REQUEST`).
- Remaining differences (not decision-changing): run-a raises at the first problem while the launcher collects all; approval-doc messages differ in
  wording ("승인 블록 …" vs "c4a-approval …"); launcher-only explicit IMPL_REQUEST / `disk_new` checks (F5, still NIT).
- Accept/refuse decisions now agree on the inputs that used to diverge. Resolve/NUL errors and deep JSON are refused on both sides; F6 is closed.
  A deep binding value that `json.loads` accepts but `_canon` overflows is refused on both sides (run-a via the `run_a` wrapper, launcher via
  `launch_a`'s precheck catch).

### (3) K-call / alias-audit
None new. run.py still references no subprocess / kill / multiprocessing / scipy / pymoo / openpyxl / pandas / git (grep); imports are unchanged
(stdlib + `scripts.reil_c4_h/hb/monitor`); `_where` only walks `e.__traceback__`; new module-level names are two strings. 3.11 `ast.parse` +
`symtable` OK for run.py and launcher; unresolved names = 0 in all scope functions and the new helpers. The launcher's `_identity_link` only does
`os.lstat` / reads / `json.loads`; in the T14 launch tests it returns a "없음" problem (fake child writes no IDENTITY.json), which none of those
tests asserts against.

### Residual NITs (delta)
- D-N1: `_read_bytes` now also turns a TypeError (e.g. a `None` path, i.e. a caller bug) into a "를 읽지 못한다" C4AStop. Fail-closed, but it is less
  clear when the cause is a code bug rather than bad input.
- D-N2: `run_a`'s catch-all gives a code bug in `prepare_a` the same rc 3 as a data refusal. The stop text tells them apart ("준비 예외 (시작 전 거부)
  — <Type> (<file>:<line>)"), so only the exit code is shared. Document this in the result review.
- F5 and F7–F14 are unchanged and remain NIT.
