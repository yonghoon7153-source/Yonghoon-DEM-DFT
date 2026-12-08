# REVIEW_L — independent static review · C4-A c · launcher_a + v3 drafts (read-only · 2026-12-08)

Target bytes: commit `da39db3` (b0 skeleton baseline `7706d58`). `git status` of all 4 files + `reil_c4a_run.py` + `tests/test_reil_c4a.py` = clean at review time.
Files: `bms-balancing/scripts/reil_c4a_launch.py` · `docs/REIL_C4A_{OUTER,JUDGE,END_WRITER}_DRAFT_v3_20261208.py.txt`.
Method: line-by-line trace of every target test that reaches these files + AST-only tooling (no pytest · no import / exec of repo code · drafts not executed).

## 0. Verdict

| class | count |
|---|---|
| WOULD_FAIL_GREEN | **0** |
| SPEC_DEVIATION (hard) | 0 (one b0 text gap, F4 — not a c change) |
| RISK | 3 (F1 · F2 · F3) |
| NIT | 4 (F4–F7) + 1 run.py observation (F8, outside the four files) |

Confidence that the 32 nodeids below pass in GREEN as far as these four files are concerned: high (~90 %). Residual risk = run.py edits after this review → re-check PP1–PP9 (§3).

## 1. Findings (ranked)

| # | sev | file:line | concrete scenario | suggestion |
|---|---|---|---|---|
| F1 | RISK (v6-form gap) | `scripts/reil_c4a_launch.py:948-985` (postcheck) vs v6 `reil_c4e1_launch.py:576-598 · 618-620` | v6's run-step postcheck linked the child's `run/IDENTITY.json` start/end module rows (path · sha · bytes) to the launcher's checked paths (`identity_link`). launcher_a has no analog, and judge v3 reads IDENTITY only for `section_sha256`. Not tested · not GREEN-relevant. Mitigants exist: argv[5] = checked run-a path (907) · probe pins `scripts.*` load selection (913) · run-a compares start/end itself (run.py 1732). | Either port an `identity_link_a` (IDENTITY.start/end rows for `SOURCES_A_RELPATHS` = `pre.modules` path/sha/bytes) or state the omission in the result §. |
| F2 | RISK (real run · false STOP) | judge v3 `:319 · :408-409 · :527`; launcher `:918-919 · :1019`; outer v3 `:211-218` | `00_overall.json` paths go verbatim into the outer's argv. launcher_a normalizes them via argparse `type=Path`, so `meta.request` and the `consumed.sources_a.path` (and hence the binding) use `str(Path(raw))`. The judge compares those with the raw strings: `meta.identity` uses `want_request = o["execution_request"]["path"]` and `phase_a.approval_binding` uses `b0["sources_a"] == o["sources_a"]`. A non-normalized absolute path in 00_overall (`//`, trailing `/`, `/./`) therefore gives STOP on an otherwise valid run. | Judge: compare `str(Path(x))` on both sides, or make `arg_ok` (outer 188 · judge 162) reject `str(Path(p)) != p`. At minimum, the execution request should require normalized absolute paths. |
| F3 | RISK (coverage) | judge v3 `:449-593` | T15 exercises phase_a only on an empty fixture (all items false) plus the helpers. The MATCH path (all 14 items true) is verified only by my reading against run.py's current record schemas (PP8 — consistent today). A future run.py schema change would not fail GREEN, but it would turn a valid 10 h run into a STOP. | Re-check PP8 whenever run.py's record writers change. A positive synthetic fixture test is out of scope (tests are frozen). |
| F4 | NIT / spec-text gap (b0, not c) | launcher `:71-73 · :77-78`; spec §4-1 line 279 | §4-1 lists `SOURCES_A_FRAME` = launcher · outer · judge · end writer v3 · **wrapper**. `FRAME_RELPATHS` has four entries, justified only by a code comment ("wrapper has no file — E1 precedent"). The constant is unchanged since b0 and is used by T05/T14. | Disclose this in the result § as a §4-1 wording deviation. Do not change the constant. |
| F5 | NIT | launcher `:143` (used `:833 · :1129`); same pattern in run.py `:147` · judge `:50` · outer `:51` · v6 | `SECTION.match` uses `^…$`, and `$` also matches before a trailing `\n`, so `"§151\n"` passes the format check. It is then refused, because `section_text` finds no `## §151\n ` heading (fail-closed). | Use `fullmatch` in all copies (only if every copy changes together · rule parity). |
| F6 | NIT | spec §8 line 506; launcher `:1015` | §8 makes launcher_a responsible for the condition `t_a0 − S0 ≤ 300`. launcher_a neither checks nor records it (it can be derived from `meta.start_utc` vs `child.start_utc` and outer_start `epoch`). `t_l0` is taken inside `launch_a`, after argparse (ms-scale). The spec already makes a breach fail-closed (child deadline / outer deadline). | Optionally record `precheck_s` = child start − `t_l0` in meta. |
| F7 | NIT | launcher `:940-945 · :1086`; judge `:554 · :605-633` | Checks ④ and ⑤ sum every file under the evidence root, including pre-existing copies and outer records, not only "새 산출". This is conservative and the same root as run-a `out_roots=(out, evidence)` (run.py 1845). | None. |
| F8 | observation (run.py — outside the 4 files) | run.py `:1682-1685` (HEADER) · `:1759` (IDENTITY) vs spec §4-2 item 4 | §4-2 says the §N sha goes into HEADER **and** IDENTITY. run-a puts `section_sha256` only in HEADER (inside `approval`). judge v3 `:558` collects it from both files with `deep_values`, so it tolerates this. | For the run.py reviewer. |

## 2. Tests traced (32 nodeids that reach these files)

The RED tally in ledger §156 (launcher 23 · JUDGE 5 · OUTER 2 · END_WRITER 1 = 31) matches this enumeration. There is one more nodeid, the T14 run-a parity test, which compares launcher constants.

| nodeid (test_reil_c4a.py) | path through the new code | verdict |
|---|---|---|
| `test_t05_…[frame-added]` | `frame_problems` 796 → `_load_list` 214: sha matches the new list → "목록 밖" `scripts/a_extra.py` → `({}, [prob])` | PASS |
| `test_t05_…[frame-missing]` | `_load_list`: missing `scripts/a_two.py` → prob | PASS |
| `test_t05_…[frame-changed]` | list OK → `_check_files` 243: sha mismatch → rows + prob | PASS |
| `test_t05_…[frame-source_and_list]` | new sha → `[]` + rows (3 · ok True); old sha → `_load_list` sha prob | PASS |
| `test_t14_the_child_argv_is_fixed…` | `build_argv` 748: deterministic; `[:5]` = `_interp`; `[5]` = bms/RUN_SCRIPT; `_pairs` keys; diff with ev2/§152 = only §151 · ev · ev/run | PASS |
| `test_t14_without_…[no_section]` | `section_text` → None → prob → no child · meta written · rc 1 | PASS |
| `…[unrelated_section]` | §150 cut → 0 `c4a-approval` blocks → prob | PASS |
| `…[rejected]` · `…[implementation_only]` · `…[scope_differs]` | `_approval_doc_problems` decision / kind / scope prob | PASS |
| `…[two_blocks]` | `_fenced` → 2 blocks / 2 openers → prob | PASS |
| `…[request_and_sha_swapped]` | arg sha matches OTHER; approval path resolves to the original + sha ≠ arg → 2 probs | PASS |
| `…[request_sha_arg]` | actual sha ≠ "0"*64 → prob | PASS |
| `…[request_body_changed]` | appended bytes → sha ≠ arg → prob | PASS |
| `…[binding_limits]` · `…[binding_sources_sha]` · `…[binding_inputs_sha]` (`ARRAYS_MANIFEST.json` = first sorted key) · `…[binding_times]` | approval OK (re-pointed); `_binding_doc_problems` `_canon` mismatch on that key | PASS |
| `test_t14_the_matching_execution_approval_launches_exactly_one_child` | every precheck sub-check passes on `_tree_a`: lists · FRAME · extra · seal lock (head line `sha256 <env_profile>`) · leaf shadow · argv · fake probe flags / specs · data · inputs · approval · not IMPL · disk_new int. Git fake: HEAD a*40; FakePopen 1 call (start_new_session True); group empty (`t.proc` empty) → killpg 0; postcheck OK (prefix empty); argv equals meta.argv; meta.request = str(t.request); run.calls are git or `-c` | PASS |
| `test_t14_a_data_sha_…[data_sha]` | `_check_files(data)` prob contains `LFP_Data.xlsx` · no child | PASS |
| `…[frame]` | FRAME prob contains `scripts/reil_c4a_launch.py` · no child | PASS |
| `…[pycache]` | `_entry_exists(prefix)` → `SystemExit` before any write (not caught by `except Exception`) · no meta / precheck | PASS |
| `test_t14_check_4_after_the_child_exits…` | small: `check4([ev], 4 MiB)` ok True · limit 4194304; big: stderr 5 MiB → ok False · bytes > limit → stage.complete False (`check4_ok` term) · handoff_allowed False | PASS |
| `test_t14_run_a_refuses_an_unbound_execution_approval…` | run.py `check_approval_a` 638-708 traced: positive returns section / ledger / request sha; the 4 bad consumed values, §150, and `C4A_IMPLEMENTATION` all raise C4AStop; constant tuples equal (AST, §3 PP2) | PASS (with current run.py) |
| `test_t15_outer_v3_watches_phase_a…` | `watch_plan("phase_a")` = {28800.0, 6600.0, 60.0}; MAX_CALLS 5 → 33000 ≥ 28860; STEPS equal "07_phase_a" ×3; J3.ALLOW_S equal | PASS |
| `test_t15_outer_v3_keeps_the_e_steps_of_v2` | E: `watch_plan` = v2 values; `names` code unchanged; J3 MAX_CALLS / ALLOW_S E values equal; STEPS subset equal | PASS |
| `test_t15_judge_v3_keeps_the_e_steps_of_v2_on_the_same_fixture` | E path expression-identical to v2 (diff hunks only add `want_*` locals with the same values · `is_a` blocks skipped · no extra reads → same `inputs`) · no `handoff` / `check5` keys for E | PASS |
| `test_t15_judge_v3_lists_the_phase_a_items…` | empty ev: 14 PHASE_A_ITEMS present; the 8 asserted items are False; check5 True (0 B) not asserted; validity False; `handoff == []`; no exception (all `dget` / short-circuit guards) | PASS |
| `test_t15_judge_v3_handoff_list…` | False → []; True → `["J_V|A0|0"]` | PASS |
| `test_t15_judge_v3_a_final_measurement…` | 3002 > 2000 → ok False; nested root counted once → exact 3-key dict | PASS |
| `test_t15_judge_v3_a_changed_approval_section_text_is_false` | `section_text` cut = s151; appended §153 → same; edited heading still starts `## §151 ` → sha differs; §199 → None | PASS |
| `test_t15_end_writer_v3_collects_phase_a…` | E `step_row` identical (summary dict = v2 literal · `is_a` False); phase_a row ⊇ v2 run-row keys; meta.sha256 of bytes | PASS |
| (not traced — run-a only) `test_t14_cleanup_left_over_or_missing_supervisor_evidence…[3]` | RunnerA — outside the four files | — |

Specific asks:
- meta keys / values: all asserted keys exist (launched · precheck_ok · precheck_problems · argv · request · check4.{ok, bytes, limit} · stage.complete · handoff_allowed).
- Files written: refusal → precheck + meta only. pycache → nothing.
- popen: 0 or 1. argv equality holds. SystemExit only on the intended path.
- check ④: ok ⇔ total ≤ limit (fail ⇔ >, as spec §3 I5). The judge's ⑤ uses the same rule.
- Env: `_child_env` is v6-identical (SECRET regex · `GIT_*` except `GIT_SSL_CAINFO` · `SSH_ASKPASS`). Only names (`env_removed_names`) and the fixed `env_set` values reach meta. precheck / postcheck carry no env.
- JSON key order is never compared. v2 vs v3 on the same fixture gives identical dicts.

## 3. run.py parity points (re-check when run.py is final)

Current status measured on run.py = HEAD `da39db3` bytes (working tree clean).

| id | launcher / draft side | run.py side | status now |
|---|---|---|---|
| PP1 | `approval_problems` 821-879 + `_approval_doc_problems` 529 · `_binding_doc_problems` 563 · `section_text` 806 · `_fenced` 454 · `_one_block` 480 · `_unique_pairs` 471 · `_canon`/`_plain`/`_key` 494-522 · `SECTION` 143 | `check_approval_a` 638-708 · `_section_bytes` 586 · `_fenced` 608 · `_one_block` 625 · `_unique_pairs` 258 · `_canon` 236 · `_plain` 213 · `_key` 204 · `_SECTION` 147 | accept/reject rule-equivalent. Differences: launcher lists all problems (run-a raises at the first); launcher also catches TypeError / ValueError on reads and resolve. `section_text` ≡ `_section_bytes` (checked: trailing-\n · no-\n · last-line heading · duplicates · 4-digit §) |
| PP2 | constants `LIMITS_A` · `TIMES_S` · `N_WORKERS` · `TICK_S` · `DISK_EVERY_S` · `APPROVAL_SCOPE` · `BINDING_KEYS` · `APPROVAL_KEYS` · `SOURCES_A_RELPATHS` · `SOURCES_A_SCHEMA` (T14 asserts) + `APPROVAL_KIND` · `APPROVAL_DECISION` · `CHILD_WAIT_S` · `IMPL_REQUEST` · `SEAL_MANIFEST_SHA256` | same names in run.py 54-110 | all EQUAL (AST evaluator · type-strict). run.py `seal_sources_a` 482 also re-checks SOURCES_A_* at runtime |
| PP3 | `measure_inputs` 765-793 · `INPUT_*` 153-157 (names: `LFP_Data.xlsx` · `util_LFP.py` · `P0_RESULT.json` · `C6_MANIFEST.json` · `ARRAYS_MANIFEST.json` · `E3A_<sorted iterdir>`; value = exactly {sha256, bytes}) | `_input_files` 1497-1507 · `INPUT_NAMES` / `E3A_PREFIX` 99-100 · consumed `inputs` 1628 · `E3A_RUN` 87 · `P0_RESULT` 81 | same names, value shape, E3A folder and P0 path. Real `evidence/reil_c4e1_20261106/run/` = 8 files = `E3A_RUN_FILES` |
| PP4 | consumed dict, precheck 918-922 | `prepare_a` consumed 1626-1630 | equal under default args: sources_a sha (arg vs file sha — equal once `_load_list` passes); sources_a_frame (arg vs path read back from the binding + file sha); `times_s.child_wait` (param vs constant); `paths.data` = str(data) vs str(xlsx.parent) |
| PP5 | `build_argv` 748-761 (14 flags · `--out` = ev/run · `--seal-manifest-sha256` = constant · xlsx / util in DATA) | `build_parser` 1891-1894 (14 required) · `prepare_a` guards 1612-1620 | match |
| PP6 | `_child_result` 417-430 · `rc_0` term | `main` 1912-1918 (last line {ok, validity{valid, reasons}, record{state}, …} or {ok false, stop, kind}; rc 0 / 2 / 3) | match |
| PP7 | `LEAVES` 81 · `SOURCES_A_RELPATHS` 74 · `EXTRA_EXECUTED` 57 | package imports run.py 47-49 · h 37-39 · hb 33 · e3a 39-40; c5 44-51 path-loads `reil_c6_profile` · `reil_p0` | match (p0 in SOURCES_A · c6_profile + env_profile in EXTRA) |
| PP8 | judge v3 449-587 reads `run/` | `_finish_a` 1755-1801 (END_RECORD: waves · store_publish · counts_for_validity incl. plan_units_missing_from_store · validity{valid, reasons} · experiment · handoff{units, excluded}) · `counts_a` 1342 · `row_integrity_a` 1279 · `warnings_summary_a` 1357 · SUPERVISOR lines 1052 / 1094 / 1190 (wave · supervise_called · owned_alive_after · drain_ok · post_checks[{check, unit}] · units[u].p5) · HEADER.approval.section_sha256 1682 | field names match. `RUN_FILES_A` = {STORE_A, SUPERVISOR_A, RECORD_FILES_A} (12 · AST). `WARN_*` labels and `DISK_NEW_A` = run.py (AST). No stray files in run/ (publish_store_a unlinks its tmp · `_write_line` appends) |
| PP9 | judge `phase_a.handoff` 566-583 re-derives p4 / p5 from SUPERVISOR lines | `handoff_a` 1460-1493 (RunnerA.record()["units"] = the same `verdicts`) | consistent |

## 4. Mechanical checks run (outputs seen)

- `/usr/bin/python3.11 -I -B` `ast.parse(feature_version=(3,11))` + `compile` (not executed): 4/4 OK.
- symtable undefined-global scan: 0 in all 4 (+ v2 judge). The checker caught 3/3 planted errors on a sample.
- Intra-module call ↔ signature binding (positional · kw-only required · unknown kw): all bind in all 4. The checker caught 3/3 planted errors.
- Shadowing: only judge `section_unchanged(…, sha256)` shadows the `sha256()` helper, and it uses `hashlib.sha256` → safe.
- b0 → c: no b0 function name, signature or constant was removed or changed (additions only).
- Module-level code: only `Path(…)` · `re.compile(…)` · tuple building. The new imports are stdlib only (no counted call at import).
- Direct counted calls: the launcher has none (`subprocess.TimeoutExpired` class refs only · `popen` / `run` / `killpg` defaults bound at def-time after counter install → `CountedPopen` / K4 wrapper · `subprocess.run` is not an `_ORIG` object). The outer's `subprocess.Popen` (336) and `os.killpg` (592) are reached only from `start` / `kill` (same as v2, not called by T15). No partial / importlib caching of originals. The drafts are not in `sys.modules` (alias audit scope).
- Repo bytes vs launcher constants: seal MANIFEST `44e7900e…` · lock `d550457a…` (= MANIFEST entry) · lock head line contains env_profile `83b0d836…` · `reil_c6_profile.py` 15,915 B `408afc4b…` · env_profile 22,333 B · P0 `3875e650…` · arrays MANIFEST `861c33ac…` — all match.
- No stale `__pycache__` / pyc anywhere under bms-balancing.

## 5. Delta review — `da39db3` → `7dadb5c` (fix batch L · L-A launcher identity_link · L-B judge path normalization)

Bytes reviewed:
- launcher `f48fd191…` and judge v3 `7ba6551e…`. Both equal `7dadb5c`, which equals the working tree.
- outer v3, end writer v3 and `tests/test_reil_c4a.py` are unchanged since `7dadb5c`.
- run.py is a live working tree: HEAD `0955aa0` (fix batch R) + uncommitted edits. It changed three times while I read it (`af8960a7` → `127092ab` → `f1da2442`, last mtime 09:05:54 · 137,281 B). Final checks used a copy of `f1da2442`.

Verdict:
- WOULD_FAIL_GREEN 0.
- F1 closed by L-A. F2 closed by L-B. F8 closed by run.py (IDENTITY now carries `section_sha256`).
- New: 1 NIT (D1) and 1 run.py caution (D2).

### 5-1. Re-trace against the new bytes

| test | effect of the delta | what the test asserts | verdict |
|---|---|---|---|
| T14 positive 1187-1200 | The fake child writes no `run/IDENTITY.json`. `_identity_link` (417) → `_read_regular` hits lstat FileNotFoundError and returns 1 problem `run-a IDENTITY.json …/ev/run/IDENTITY.json: 없음 (FileNotFoundError)` → postcheck.ok False → stage.complete False · handoff_allowed False · rc 1 (was 0). | Not asserted. Unchanged: popen 1 call · `start_new_session` True · `kills == []` (cleanup runs inside `_run_child`, before postcheck; the link sends no signals) · launched / precheck_ok True · argv · request · `_pairs` · run.calls. No `errors` entry is added. meta stays JSON-serializable (`identity_link` = list of str). | PASS |
| T14 check4 1226-1237 | The link is read-only and runs before check4 (1004 < 1086+), so the measured bytes are identical. | 1232 small `check4.ok` True + limit 4 MiB ✓ (small's stage is now incomplete — not asserted) · 1236 big `ok` False + bytes > limit ✓ · 1237 `stage.complete` False + `handoff_allowed` False ✓ (now false for two reasons) | PASS |
| T14 refusals ×13 · data_sha · frame · pycache | Precheck fails or SystemExit fires → no child → postcheck is never reached. | unchanged | PASS |
| T14 build_argv · T05 frame ×4 | untouched functions | unchanged | PASS |
| T14 run-a parity 1240-1272 | Constants equal vs snapshot `f1da2442` (AST · 15/15). `check_approval_a` rule is unchanged (only exception hardening — §5-2). | unchanged | PASS |
| T15 ×8 | The judge's E branches keep the exact v2 expressions: `argv_ok = want_argv is not None and s.get("argv") == want_argv` (347) · `req_ok = … else (m.get("request") == want_request)` (430) · `same_arg` sits only inside phase_a's `if args_ok` (550) → the E dict equals v2. Empty-fixture phase_a: argv_ok False (want_argv None); meta.identity False (its step and `want_request is not None` conjuncts mask `norm_path(None) == norm_path(None)`); approval_binding skipped (args_ok False). | The 8 asserted items are still False · all 14 PHASE_A_ITEMS ids present · validity False · handoff []. handoff_list / final_measure / section_unchanged / outer / end writer untouched. | PASS |

Mechanical checks on the new bytes:
- 3.11 parse OK.
- Undefined-global scan clean.
- Intra-module call binding OK.
- Shadowing: none new (only the pre-existing safe `section_unchanged(…, sha256)`).
- No module-level side effects. The judge's new import is `posixpath` only.

### 5-2. `_identity_link` vs run-a's actual IDENTITY.json (live working tree)

- run-a now writes `IDENTITY.json = {"start", "end", "changed", "rehash_error"` plus new top-level `"ledger_sha256", "section_sha256", "request_sha256", "approval_section"}` (snapshot 1861-1863 · values from `apv` = HEADER.approval = the `check_approval_a` return).
- The tables themselves are unchanged:
  - start = `input_binding_a(files_all, expected_all)` (1733); end = `_binding_table(files_all, expected_all)[0]` (1798).
  - Keys = input names + SOURCES_A relpaths (1731: `{rel: BMS / rel}`).
  - Row = `{"path": str(p), "sha256", "bytes", "expected": dict(exp), "ok"(, "error")}` (`_binding_table`, row shape unchanged).
- The launcher reads only `start`/`end` `[rel]` for rel in SOURCES_A_RELPATHS:
  - path vs `pre.modules[rel].path`. Both are canonical: run-a's BMS = `Path(__file__).resolve().parents[1]`, and the launcher's row path already passed `_read_regular`'s `resolve() == p`.
  - sha / bytes vs `pre.modules[rel].expected` (= the list entry = run-a's `src`).
  - Result: 0 problems on a valid run. **The module-table structure is unchanged, and the new top-level keys are ignored by the launcher.**
- Semantics equal v6 `identity_link` 576-598, with a regular-file read instead of `read_text`, and it never raises (the whole body is in `try/except Exception`; RecursionError included).
- Run-a stop paths (C4AStop before `out/` exists · RECORD_INCOMPLETE · timeout) → no or partial IDENTITY → link problem. Stage is already false in those cases, so no new false negative and no new false positive.
- Judge side effect (intended): `deep_values(IDENTITY, "section_sha256")` now also finds the top-level copy, from the same source as HEADER, so `phase_a.section_unchanged` needs both equal — true by construction.
- **D2 (caution — run.py):** keep the new keys top-level. If they ever move inside `start`/`end`, run-a's own `_identity_changed` (1801-) treats non-row values as changed → validity false. The launcher would be unaffected.
- run.py drift vs my first review, re-checked on the snapshot:
  - `_section_bytes` · `_fenced` · `_unique_pairs` · `_canon` / `_plain` / `_key` · `_input_files` · `build_parser` · `main` are AST-identical.
  - `check_approval_a`: only the resolve is wrapped (→ C4AStop).
  - `_one_block`: also catches RecursionError.
  - `INPUT_NAMES` · `E3A_PREFIX` · the consumed `inputs` shape (1715) are unchanged.
  - Parity constants 15/15 EQUAL · WARN_* 3/3 EQUAL.

### 5-3. K-call / alias audit (new code)

- `_identity_link`: `os.lstat` · `Path.resolve` · `read_bytes` · `json.loads` only. kw default `relpaths=SOURCES_A_RELPATHS` (a tuple of str) is not an `_ORIG` object. 0 counted calls (K1–K7).
- Judge: `import posixpath` + pure `norm_path` / `same_arg` (lexical `normpath` — no FS, no env; the docstring's "no `import os`" stays literally true). The draft is loaded only in the T15 call phase and is not in `sys.modules`, so it is outside the alias audit scope.

### 5-4. L-B correctness

- Both sides are normalized at all 3 comparison points: `outer.start_argv` (phase_a 343-346) · `meta.identity` (430) · `approval_binding` `same_arg` (550).
- `posixpath.normpath` agrees with pathlib on `//` (kept, POSIX rule) · `///` → `/` · trailing `/` · `/./`. `..` collapses only in normpath, but both sides go through normpath, so they still compare equal.
- No new false MATCH: the launcher refuses unless the binding path equals `str(Path(raw))` exactly, so the judge only equates strings the launcher already bound. In the argv comparison, both sides come from the same raw `00_overall.json` strings.

### 5-5. New NIT

- **D1 (NIT — reporting parity, not outcome):** run.py `_one_block` now maps RecursionError to C4AStop. The launcher's `_one_block` (514-521) catches ValueError only. A pathologically nested approval/binding JSON therefore raises out of `approval_problems` and `precheck`, and is caught by `launch_a`'s precheck guard (1088-1090) → `pre.ok` False · `errors[0]` · no child. The fail-closed outcome is the same as run-a's; only the record differs (the whole precheck record becomes `사전 대조 예외 RecursionError`). Optional fix: add RecursionError to the launcher's `_one_block`.
