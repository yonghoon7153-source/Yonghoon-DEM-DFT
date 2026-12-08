# IMPL_L_NOTES — REIL C4-A stage c · launcher_a + three v3 drafts (2026-12-08)

Scope: `bms-balancing/scripts/reil_c4a_launch.py` · `docs/REIL_C4A_{OUTER,JUDGE,END_WRITER}_DRAFT_v3_20261208.py.txt`. Nothing else edited.

## 0. Rule compliance (what I ran)

- No pytest, no repo-module import, no repo script, no venv python, no pip / network. No git add / commit / push / checkout / stash / reset.
  (The WIP commits `406f013` · `a8b087f` on the branch were made by the parent's Stop hook, not by me — so `HEAD` is no longer the b0
  skeleton; my signature checks use the pre-c commit `7706d58`.)
- Executions: `python3 -I -c "import ast,sys; ast.parse(...)" <file>` on each of the four files (several times · last run: all AST_OK).
  One stdlib-only JSON read (`python3 -I -c` + `json.load`) of the data file `evidence/reil_c4e1_20261106/05_run.meta.json` (key list ·
  `stage` · `child_result` · `request`) to confirm the v6 meta form.
- Read-only shell: grep · sed -n · wc · sha256sum · diff · awk · ls · find · cat/head of E1 evidence text files · `git status/diff/show/log`.

## 1. Final sha256 (bytes)

| file | sha256 | bytes |
|---|---|---|
| `scripts/reil_c4a_launch.py` | `2840e4d3d544f5f1fc65bcd9e8a5e7a97a7eae9f63bd7ca000b6a4f8723aabb4` | 71,381 |
| `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt` | `609dbc4683e05dcdaae1fa48dc34443a492e16d44c558699d4cfe8f5f6405b4c` | 42,583 |
| `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` | `9682e301b159a330d52de5ded3c25c9c29b749ed305ebab835200ea430146341` | 44,845 |
| `docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt` | `bfe8c3f3448c029bd02293a8f01388a5861c13b8145d432b3de8793ef1dfc2cd` | 11,793 |

Static checks done (read-only): 0 `NotImplementedError` in the four files · every skeleton `def`/`class` signature line of `7706d58`
appears verbatim and in order (awk extract + `grep -F -x`) · top-level constants of `7706d58` unchanged except `LIMITS_A` (+`rss_gap` 5.0 ·
`disk_gap` 15.0) and judge `MAX_CALLS` (+`"phase_a": 5`); outer/end-writer `WAIT_SLICE_S` · `EVIDENCE_NAME` changed comment only ·
diff v2 ↔ v3 of judge `judge()` / end-writer `step_row()` / whole outer: every E-path expression evaluates to v2's.

## 2. Test → my functions → why each assertion passes

T05 `frame-{added,missing,changed,source_and_list}` → `frame_problems` → `_load_list` (+ `_read_regular`) → `_check_files`
- positive `_list_problems(...) == []`: list sha = arg · schema = `L.FRAME_SCHEMA` · path set = SRC_RELS · entries hex64/int · bytes match → probs []; rows = 3 keys · `ok` is a real bool True.
- added: list gains `scripts/a_extra.py` → path-set problem. missing: path-set problem. changed: file bytes ≠ entry → `_check_files` problem.
- source_and_list: new list + new sha passes ([] and rows ok); old sha arg → "목록 sha256 … ≠ 인자" problem.

T14 `test_t14_the_child_argv_is_fixed…` → `build_argv` (+ `_interp`)
- `a1 == a1'` (pure function) · `a1[:5]` = `_interp(py, prefix)` · `a1[5]` = `str(bms/RUN_SCRIPT)` · `a1[6]` = `"run-a"`.
- `_pairs`: `--execution-request` = str(request) · `--execution-request-sha256` · `--approval-section` · `--sources` · `--sources-sha256` · `--out` = ev/run · `--evidence` = ev.
- no element contains `REIL_C4A_IMPL_REQUEST_v4_20261124.md` (IMPL_REQUEST never used in argv).
- `a2` (ev2 · §152): same length; differing indices = section · `--evidence` value · `--out` value — each a1 value is "§151" or starts with str(ev).

`_tree_a` (shared fixture) → `measure_inputs`
- returns 7 rows: LFP_Data.xlsx · util_LFP.py · P0_RESULT.json · C6_MANIFEST.json (seal/MANIFEST.json) · ARRAYS_MANIFEST.json · E3A_END_RECORD.json · E3A_ROWS.json, each exactly {"sha256","bytes"} → `want ⊆ shas` and `set(e) ⊇ {"sha256","bytes"}` hold.

T14 `test_t14_without_the_matching_execution_approval_no_child_is_launched[13]` → `launch_a` → `precheck` → `approval_problems`
- prepare: no record file / no pycache → mkdir prefix · mpl · tmp; `_child_env`; `build_argv`; probe via fake `run` (argv contains `-c` and `pycache_prefix=…`).
- every other precheck part passes on `_tree_a` (lists · extra · seal lock head line has env_profile sha · probe flags/specs = `_probe_doc` · data · inputs).
- per case the problem comes from `approval_problems`: no_section (§199 — no title line) · unrelated_section (§150 — 0 blocks · 0 opens) · rejected (decision) · implementation_only (kind) · two_blocks (2 blocks · 2 opens) · scope_differs (scope) · request_and_sha_swapped (path resolves to OTHER ≠ REQUEST_REL · block sha ≠ arg) · request_sha_arg (bytes sha ≠ "0"*64 · block sha ≠ arg) · request_body_changed (bytes sha ≠ arg) · binding_limits / _sources_sha / _inputs_sha (first sorted name `ARRAYS_MANIFEST.json`) / _times (`_canon` differs).
- `pre.ok` False → no git · no popen → `launched` False · `check4` None · stage false → meta written → return 1. Asserts: rc 1 ≠ 0 · popen.calls [] · launched False · precheck_ok False · precheck_problems non-empty.

T14 `test_t14_the_matching_execution_approval_launches_exactly_one_child` → `launch_a` (all parts)
- precheck ok (all checks above pass; `_canon` equality holds because the binding JSON round-trips the same Python types).
- git via fake run: rev-parse → "a"*40 · status → "" → `_record_problems` []. `_run_child` → FakePopen(argv, cwd, env, stdout=fo, stderr=fe, start_new_session=True) writes the JSON line; `_FakeProc.wait` → 0; `_cleanup_group` (timed_out False) → `_group_status` → `_proc_members` on the empty `t.proc` → "empty" on the first observation (no sleep · no killpg) · deadline_hit False.
- `_child_result` → ok True. `postcheck` ok. `check4([ev], 2**30)` ok.
- Asserts: popen.calls len 1 · launched True · precheck_ok True · kills [] · `popen.calls[0]["argv"] == meta["argv"]` (list of str · JSON round-trip) · start_new_session True · meta request = str(t.request) · no IMPL_REQUEST · pairs (request · sha · §151) · every run call is `git …` or contains `-c`.

T14 `test_t14_a_data_sha_or_frame_mismatch_or_an_existing_pycache_folder_launches_no_child[3]`
- pycache: `_entry_exists(work/pycache/07_phase_a)` → SystemExit before any mkdir / file (only `t_l0`, meta dict). SystemExit is not caught by `except Exception`. No meta · no precheck.json · popen [].
- data_sha: `_check_files(data, data_files)` → "자료 LFP_Data.xlsx: sha256 … ≠ 기대 …" (word present) + binding `inputs` mismatch. rc 1 · launched False.
- frame: `frame_problems` → "SOURCES_A_FRAME scripts/reil_c4a_launch.py: sha256 … ≠ 기대 …" (word present). rc 1 · launched False.

T14 `test_t14_check_4_after_the_child_exits_measures_the_stderr_file…` → `launch_a` → `check4` · `stage_verdict`
- both trees: binding `limits_a` = lim (disk_new 4 MiB) = consumed `dict(limits)` → precheck ok → launched True.
- small: evidence holds precheck.json (tens of KB) + empty porcelain files + one stdout line → bytes ≪ 4 MiB → ok True · limit 4,194,304.
- big: stderr.log 5 MiB → bytes > limit → ok False → term `check4_ok` False → complete False · handoff_allowed False.

T14 `test_t14_run_a_refuses_an_unbound_execution_approval…` (run-a's test — only the constant tuple concerns me)
- `L.LIMITS_A == c4a.LIMITS_A` (both `{"grace": 20.0, "rss": 4·2^30, "rss_gap": 5.0, "disk_new": 2^30, "disk_free": 5·2^30, "disk_gap": 15.0}` — verified by reading run-a after its implementation) · TIMES_S · N_WORKERS · TICK_S · DISK_EVERY_S · APPROVAL_SCOPE · BINDING_KEYS · APPROVAL_KEYS · SOURCES_A_RELPATHS · SOURCES_A_SCHEMA all equal (read run-a lines 54–110).

T15 `test_t15_outer_v3_watches_phase_a…` → `O3.watch_plan`
- {"allow_s": 28800.0, "slice_s": 6600.0, "start_wait_s": 60.0}; `J3.MAX_CALLS["phase_a"]` = 5 (int ≥ 1); 6600 × 5 = 33,000 ≥ 28,860; STEPS["phase_a"] = "07_phase_a" in all three; J3.ALLOW_S["phase_a"] = 28800.0.

T15 `test_t15_outer_v3_keeps_the_e_steps_of_v2` → `O3.watch_plan` · `O3.names`
- E steps → (ALLOW_S[step], WAIT_SLICE_S 6600.0, START_WAIT_S 60.0) = v2 · names uses the same four tuples · MAX_CALLS / ALLOW_S E entries = v2 · STEPS E part = v2.

T15 `test_t15_judge_v3_keeps_the_e_steps_of_v2_on_the_same_fixture` → `J3.judge` (E)
- For E: `is_a` False → no extra reads/items; `ov_kind/ov_total` = (K_OVERALL, TOTAL_S); `want_argv/launcher/request/terms/summary` = v2 literals; the guards `X is not None and …` are vacuous for E; out keys unchanged (no handoff/check5). Same items · observed · inputs · keys.

T15 `test_t15_judge_v3_lists_the_phase_a_items…` → `J3.judge(empty ev, "phase_a", "§99")`
- all 14 `PHASE_A_ITEMS` ids are emitted; on the empty folder: run_files (no run/) · counts · row_integrity · store_a · supervisor_lines (no file · waves not 0 → lines None) · post_checks · check4 (no meta) · section_unchanged (no recorded sha — ledger not even read) are False. No exception path (every lookup guarded by `dget` / isinstance). `execution_validity` False (many False items) → `handoff_list(False, {})` = [].

T15 `test_t15_judge_v3_handoff_list…` → `J3.handoff_list`: valid not True → []; True → only J_V|A0|0 (integrity/complete/p4 True and p5 "WITHIN_900").

T15 `test_t15_judge_v3_a_final_measurement…` → `J3.final_measure`: run/big.bin 3000 + meta.json 2 = 3002 > 2000 → ok False; `[root, root/run]` nested root dropped → exactly {"ok": True, "bytes": 3002, "limit": 4000} (no extra keys).

T15 `test_t15_judge_v3_a_changed_approval_section_text_is_false` → `J3.section_unchanged` · `J3.section_text`: §151 slice = s151 bytes → ok; appended §153 after §152 → §151 unchanged → ok; text edited → sha differs → False; §199 → None → False.

T15 `test_t15_end_writer_v3_collects_phase_a…` → `W3.step_row`: E names identical code path (is_a False); phase_a row has all v2 keys; meta `{"step","launched"}` → `row["meta"]` = take-row (path · sha256 · bytes · text) | summary → `row["meta"]["sha256"]` = sha of meta bytes.

## 3. Decisions on ambiguities

| # | where | decision |
|---|---|---|
| L1 | task text · E precedent `reil_c4e_run.py` 78–79 | `LIMITS_A` += `rss_gap` 5.0 · `disk_gap` 15.0 (monitor `Watch` sample-gap limits, monitor 249–250). Identical to run-a's. |
| L2 | `measure_inputs` docstring "이름 규칙은 c 에서 고정해 run-a 와 같게" | Aligned to run-a `_input_files` (read after it was implemented): `LFP_Data.xlsx` · `util_LFP.py` · `P0_RESULT.json` · `C6_MANIFEST.json` · `ARRAYS_MANIFEST.json` · `E3A_<name>` for each `e3a_run.iterdir()` entry (flat · sorted). Rows `{"sha256","bytes"}` (unreadable → None · None · "why" + precheck problem; folder unreadable/empty → one `E3A_` row with why). Reads are `_read_regular` (regular file only — fail-closed vs run-a's plain read; same bytes for regular files). |
| L3 | `approval_problems` docstring "run-a 의 check_approval_a 와 같은 규칙" | Ported run-a's rules 1:1 (problems list instead of raise · all checks run): section `^§[0-9]{2,3}$` · request sha arg hex64 · consumed dict · plain `read_bytes` of request / ledger · same §N slicing (`section_text` ≡ run-a `_section_bytes`, byte-identical) · strict UTF-8 of §N and request · `_fenced` (strip-based, counts opening lines) + `_one_block` (exactly one block · one opening line · closed · JSON object · duplicate keys rejected) · approval keys / kind / decision / scope / execution_request {path, sha256} · path relative (PurePosixPath) without `..` · `(bms/path).resolve() == request.resolve()` · block sha = arg · user_text non-blank · binding keys / approval_scope · values `_canon`-equal (type-strict JSON). Record keys = run-a's. |
| L4 | v4 §3 I5 · docstring "단계 판정 = 여섯 항" | `stage_verdict` = v6 five terms + `check4_ok`; `handoff_allowed` = complete AND check4 ok; `check4` measured only when the child started (after stdout/stderr closed and porcelain_end written · before meta); measurement errors → ok False + `errors` key (only extra key). |
| L5 | v4 §8 · docstring | child wait deadline = first `clock()` of launch_a + `child_wait_s`; the child gets `timeout = max(0, deadline − now)`; past it → v6 cleanup (group SIGKILL via injected killpg). |
| L6 | v6 `child_result` | phase_a child_ok = last non-empty stdout line is a JSON object with `ok is True` (run-a prints `{"ok": validity.valid, …}` or `{"ok": false, "stop", "kind"}` — read in run-a 1912–1917). Summary keeps ok · stop · kind · valid · reasons · record_state. |
| L7 | precheck docstring | added (launcher-only): execution request must not resolve to `bms/IMPL_REQUEST`; `limits["disk_new"]` positive int (check ④ needs it). Section format moved into `approval_problems` (as run-a). |
| L8 | postcheck docstring (no IDENTITY link listed) | no v6 `identity_link` (run-a's IDENTITY.json is an input-binding table, not v6's module rows); `run/` file names are only recorded (`run_files`) — judged by judge v3. |
| L9 | v4 §8 533 · A12 | phase_a slice = 6,600 s (`SLICE_S_A`, same as E) · `MAX_CALLS["phase_a"]` = 5. |
| L10 | outer v3 skeleton (`start(step, ev, section)` only) · FRAME contains the outer itself (cannot hold list shas as constants) | phase_a evidence folder `BMS/evidence/reil_c4a_YYYYMMDD` (`EVIDENCE_NAME_A`, same regex in launcher · outer · judge · end-writer); phase_a `00_overall.json` = {"kind": "REIL_C4A_OVERALL", "section", "T_a", "T_end" = T_a + 36,000 (§8 전체), "R": 1800, "execution_request" · "sources_a" · "sources_a_frame" each {"path" absolute, "sha256"}}. Outer builds the launcher_a argv from it; judge rebuilds the same argv. |
| L11 | v4 §4-1 "외곽은 launcher 를 띄우기 전에 같은 대조" | outer phase_a start: FRAME list sha = overall value → schema · path set = FRAME_RELPATHS · entries = BMS bytes · `00_outer.py` (itself) / `00_judge.py` / `00_end_writer.py` = the FRAME draft entries · launcher_a sha expected = FRAME entry (E keeps `LAUNCHER_SHA256`). |
| L12 | v4 §5-2 · judge docstring | judge phase_a items read documented run-a records (see §5) + launcher precheck/meta; extra common items `overall.phase_a_args` · `phase_a.frame`. `approval_binding` = launcher precheck ok + approval_problems [] + judge re-parse (same block rules as L3) of request binding (sources_a / frame = overall values) and §N approval. `section_unchanged`: all `section_sha256` values found (any depth) in run/HEADER.json + IDENTITY.json are one hex64 = launcher precheck `approval.section_sha256` → `section_unchanged(LEDGER, §N, sha)`. `handoff`: run-a END_RECORD.handoff well-formed · empty unless run-a valid · every run-a unit re-passes judge checks (ROW_INTEGRITY_A integrity_ok · no P4 post_check · P5 WITHIN_900 from SUPERVISOR lines) · launcher handoff_allowed. Output `handoff = handoff_list(execution_validity, units)` (phase_a_complete taken from run-a — judge is stdlib-only, cannot recompute). |
| L13 | v2 run.experimental_result was an item | phase_a experimental result is NOT an item (validity and verdict do not depend on it — §5-1 "따로"); `out["experimental_result"]` = run-a ok · END_RECORD.experiment · handoff · excluded · unit p5. `out["check5"]` = final_measure. |
| L14 | end-writer skeleton | `reil_c4a_*` folder → steps = phase_a only · copies `COPIES_A` (no identity helper) · launcher = `LAUNCHER_A`; `reil_c4e1_*` → v2 behaviour. phase_a row adds launcher_a meta fields + judge "handoff". |
| L15 | launcher constants "잠정 — c 에서 확정" | import graph read (grep): run-a → h · hb · monitor; h → e3a · monitor · c5; hb → h; e3a → monitor · c5; c5 → p0 · c6_profile by path → `SOURCES_A_RELPATHS` and `LEAVES` unchanged (and equal to run-a's). No wrapper file exists (E1 wrapper = shell line) → `FRAME_RELPATHS` unchanged (run-a's `seal_sources_a` imports these from the launcher). Comments updated only. |
| L16 | rule 5 | all v6 parts ported as `_`-prefixed helpers that take `run` / `popen` / `killpg` / `proc` / `read` / `clock` / `sleep` as required parameters (no new K-function defaults, no new module-level bindings); only `launch_a`'s existing defaults remain. |

## 4. `MAX_CALLS["phase_a"]`

T15 asserts `p["slice_s"] * J3.MAX_CALLS["phase_a"] >= p["allow_s"] + p["start_wait_s"]` with `p = O3.watch_plan("phase_a")`.
slice 6,600 s × 5 = 33,000 s ≥ 28,800 + 60 = 28,860 s. 4 × 6,600 = 26,400 < 28,860, so 5 is the smallest integer for this slice; each
wait call stays below the 2 h tool window as in E1 (v4 §8 533 "E1 의 6,600 s · ≤ 5").

## 5. Not made consistent here / open for the parent or the result review

1. **The phase_a `00_overall.json` writer (wrapper) is outside my four files.** Outer and judge v3 require the three A_ARGS keys; until the
   wrapper procedure writes them, outer phase_a start refuses (rc 3 · precheck) and the judge's argv/meta items are False.
2. **Path strings must be identical** across `00_overall.json`, launcher CLI (`str(Path(arg))`), run-a consumed values and the binding block
   (`sources_a.path` · `sources_a_frame.path` · `paths.*`): use normalized absolute paths (no `//`, no trailing `/`). run-a takes
   `sources_a_frame.path` from the binding block itself, the launcher from its CLI arg — they must be the same string.
3. **Judge ↔ run-a record contract** (read from run-a's implementation, not frozen by any test): END_RECORD keys `validity{valid,reasons}` ·
   `experiment` · `store_publish` · `waves` (= runner calls) · `handoff{units,excluded}` · `counts_for_validity`; SUPERVISOR_A line keys
   `supervise_called` · `post_checks[{check,unit,…}]` · `units{u:{p4_ok,p5}}` · `owned_alive_after` · `drain_ok`; HEADER `approval.section_sha256`;
   run/ set = STORE_A + SUPERVISOR_A (calls > 0) + 10 RECORD_FILES_A. If run-a changes these, the judge items silently go False (fail-closed,
   but after an expensive run) — worth a line in the result review.
4. Judge reads files outside the evidence folder (execution request · FRAME list · FRAME files · LEDGER) — v2 read only inside `<E>`; recorded in
   `inputs` under absolute paths.
5. `section_unchanged` re-reads the ledger itself (its contract); the approval re-check uses the cached read — the ledger is read twice.
6. Launcher `measure_inputs` and `_load_list` use `_read_regular` (absolute · regular · resolve-equal) while run-a reads plainly — identical
   for regular files; stricter (refusal) only for symlinks/odd paths.

## 6. K-call risk

- Target tests: none found. Child only via injected `popen` (FakePopen); probe + git only via injected `run` (`_fake_run`); cleanup only via
  injected `killpg` (never called — empty fake /proc → status "empty" on the first observation); /proc reads via injected `proc` (tmp dir).
  `shutil.which` · `shutil.disk_usage` · `resource.getrusage` · `Path.resolve` · `zipfile.is_zipfile` (not reached: probe path []) make no
  Popen / kill / fork / Excel calls.
- Alias audit: launcher module globals and helper defaults hold no K-function objects; `launch_a` kwdefaults (`subprocess.Popen` → the
  counter's CountedPopen · `os.killpg` → wrapped · `subprocess.run` not an `_ORIG` object) are unchanged from b0, as STATIC_REVIEW §2 expects.
- Drafts (T15): loaded by SourceFileLoader, not in sys.modules, not target-module names; import executes only definitions. The functions the
  tests call read files only. `subprocess.Popen` (outer `start`) and `os.killpg` (outer `kill`) are referenced only inside function bodies the
  tests never call (same as v2).
- Timing: the cleanup path performs no sleep on the empty fake /proc; T14 check ④ writes 5 MiB in tmp (by the test itself).

## 7. Fix batch (L-A launcher · L-B judge) — 2026-12-08

Same rules as §0: two files edited only (`scripts/reil_c4a_launch.py`, `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt`); executed only the AST
check (system python3 -I, both `AST_OK`), grep / sed -n / wc / sha256sum, plus read-only `diff` of v2 vs v3 judge text. No pytest, no repo import,
no git writes (`git status` shows only the two files as M against the hook's WIP HEAD).

New sha256 (bytes):
- `scripts/reil_c4a_launch.py` = `f48fd1915691ba2d6c2003892ef7b6da41b18d3e63978d86efb753a6ebf93ac5` (1184 lines; was `2840e4d3…aabb4`)
- `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` = `7ba6551e58ca0e8a29a8388bf939fe9e1972b1ef2733fad7f0d9ea4f57841564` (727 lines; was `9682e301…6341`)
- unchanged: outer v3 `609dbc46…405b4c` · end writer v3 `bfe8c3f3…fc2cd`

### L-A — postcheck `identity_link` (v6 e1 574–598, used at e1 619)
- `reil_c4a_launch.py:417–448` new `_identity_link(path, modules, *, relpaths=SOURCES_A_RELPATHS) -> list`: reads `<evidence>/run/IDENTITY.json`
  via `_read_regular` (regular file · absolute · resolve-equal — stricter than e1's `read_text`, no new false-STOP class because `main` 1176 fixes
  the evidence folder under `BMS/evidence` and precheck already requires resolve-equal module paths under the same BMS); for `start` and `end`
  tables and every SOURCES_A relpath: row present · `path` = precheck row `path` (`str(bms/rel)` from `_check_files`) · `sha256`/`bytes` = the
  SOURCES_A entry (`row["expected"]`). Format checked against run-a: `prepare_a` 1641–1643 (`files_all` keys = SOURCES_A relpaths, `BMS/rel`),
  `_binding_table` 549–567 (row `{path: str(p), sha256, bytes, expected, ok}`), IDENTITY.json at 1759 (`{"start", "end", "changed",
  "rehash_error"}`). Only `start`/`end` are read, so run-a's three new top-level sha keys are ignored. Module set ≠ SOURCES_A · missing ·
  unreadable · not JSON · missing table/row (incl. `end` = {} after a rehash error) · mismatch → problem strings; whole body in try/except →
  never raises.
- `reil_c4a_launch.py:1004–1005` postcheck: `link = _identity_link(Path(evidence)/"run"/"IDENTITY.json", (pre or {}).get("modules") or {})`;
  `probs += link` → postcheck ok false → `stage_verdict` postcheck_ok false → complete false → no handoff, rc 1 (existing path).
- `reil_c4a_launch.py:1023` return dict gains `"identity_link": link`; docstring 986–987.
- No new imports / module-level bindings; `_identity_link` makes no run / popen / killpg call.
- T14 retrace: the only assertion on stage/handoff is test 1237 (`m2["stage"]["complete"] is False and m2["handoff_allowed"] is False`) — still
  holds (the fake child writes no IDENTITY.json → one more postcheck problem). Positive test 1193–1200 asserts launched · precheck_ok · kills == [] ·
  argv · start_new_session · request · pairs · run.calls only — unaffected (no new run calls; cleanup unchanged). 1232/1236 check ④ is computed
  from the folder bytes independent of postcheck. Refusal cases (1184, 1212, 1222) never reach postcheck. No test checks postcheck's key set; the
  judge reads only `ok` · `problems` · `data` of `postcheck` (judge 437, 452).

### L-B — judge v3 path normalization (phase_a only)
- `judge:33` `import posixpath` (= `os.path` on POSIX; keeps the draft free of an `os` import · drafts are SourceFileLoader-loaded, not target
  module names, so the call-count alias audit does not see it).
- `judge:165–168` new `norm_path(v)`: `posixpath.normpath(v)` for a str starting with "/" (lexical: `//`, trailing `/`, `.`, `..`; keeps exactly two
  leading slashes like pathlib) else `v` unchanged; no filesystem access. normpath(str(Path(x))) == normpath(x), so the launcher's `str(Path(arg))`
  and the raw 00_overall.json string compare equal.
- `judge:171–175` new `same_arg(a, b)`: both dicts with keys exactly {"path","sha256"}, sha equal, both paths str and `norm_path`-equal.
- `judge:343–348` `outer.start_argv`: phase_a → element-wise `norm_path` on both lists (length · order · non-path elements compared as before,
  non-list argv → false, no exception); E → `want_argv is not None and s.get("argv") == want_argv` (want_argv is always a list for E → same bool as
  v2 `s.get("argv") == want_argv`).
- `judge:429–432` `meta.identity`: `req_ok` = `norm_path(m["request"]) == norm_path(o["execution_request"]["path"])` for phase_a, `m.get("request") ==
  REQUEST` for E; the item keeps v2's operand order (`want_request is not None` is True for E → value identical to v2).
- `judge:550` `phase_a.approval_binding`: `same_arg(b0.get("sources_a"), o["sources_a"])` and the same for `sources_a_frame` (were raw dict ==).
  `o[...]` already passed `arg_ok` (exact key set) under `args_ok`, so only path spelling changes the outcome.
- Docstring note `judge:26–27`.
- Left as is: `meta.launcher` path (434) compares two fixed constants, not 00_overall.json; `read(req["path"])` / `resolve()` (536, 545) already
  tolerate spelling.
- T15 retrace: 1346 (`J3.judge == J2.judge` for E steps) — E branches evaluate value-identical expressions, item order unchanged, `norm_path` /
  `same_arg` are never called for E (`args_ok` is False for E, approval block is under `if is_a`). 1349–1360 empty phase_a fixture: `o = {}` →
  `args_ok` False → `want_argv`/`want_request` None → `outer.start_argv` and `meta.identity` false by short-circuit (no `s["argv"]` access),
  approval block skipped → listed items false, `execution_validity` False, `handoff == []`. 1374–1400 (`final_measure`, `section_unchanged`,
  `handoff_list`) untouched.

### D1 — block parser RecursionError parity (launcher only)
- `reil_c4a_launch.py:514–527` `_one_block`: `except (ValueError, RecursionError)` and the problem text is now byte-identical to run-a's C4AStop
  (`scripts/reil_c4a_run.py:648–651` — `{where}: ```{tag} 블록이 JSON 이 아니다 — {type(e).__name__}: {e}`; `[:300]` dropped because run-a does not
  truncate, and its stdout records `str(e)` whole at 2035). Count / not-object branches, `_fenced` (488 ↔ 627) and `_unique_pairs` (505 ↔ 270) were
  already identical; call-site `where` strings match (896 ↔ 687 `원장 {section}`, 908 ↔ 716 `실행 요청서`). Result: a refusal problem, never an exception.
  New sha256 `scripts/reil_c4a_launch.py` = `69f996ae81fb1f469e1f7e1739e7a5f6f298f7c3f3ec62bb6cdd46a95c5c442d` (judge v3 unchanged `7ba6551e…41564`).
- T14 retrace: parity test 1240–1272 calls only run-a `check_approval_a` and compares constants (none touched); refusal cases 1175–1184 use valid
  JSON (two_blocks stops at the count branch), positive 1187–1200 and check ④ 1226–1237 get `(doc, [])` as before; no test reads this text. AST_OK.
- Not changed (scope): the launcher's other `json.loads` sites (`_load_list` 224, `_seal_lock_problems` 272, `_probe` 367, `_child_result` 456)
  still catch ValueError only; a RecursionError there falls to the generic handlers (precheck 1088, stage 1119) → fail-closed, but recorded as an
  exception rather than a refusal problem.
