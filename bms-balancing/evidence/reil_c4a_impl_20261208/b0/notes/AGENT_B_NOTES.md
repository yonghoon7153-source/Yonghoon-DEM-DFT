# AGENT B — REIL C4-A b0 notes (③ counter · T16 self-checks · ④ §6-3 · ⑤ ALLOW_A_TABLE · ⑦ ALLOW_COLLECT_A · ⑥ self-check half)

Spec: `bms-balancing/docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` (sha256 85e148b4…; "v4 NNN" below = its line numbers).
Date 2026-12-08. Base commit at time of writing: `2bfea7b` (see §0).

## 0. Status in one table

| item | state | evidence |
|---|---|---|
| ③ counter `tests/c4a_callcount.py` | complete (not a skeleton), **never executed** | AST parse (3.11) ok · own AST undefined-name / import-order checker: 0 (negative control catches 6/6 planted faults) |
| self-checks `tests/test_c4a_callcount.py` | 22 test functions → 42 nodeids (T16 + T16a–j), **never executed** | AST ok · checker 0 · its 23 inner source constants parse and have 0 undefined names |
| ④ §6-3 in `tests/test_reil_c4_0b2.py` | done — 5 keys × 3 dicts, nothing else | AST diff vs HEAD: only the 5 keys added per dict, existing keys/values/order unchanged, statements 18→18, asserts 4→4 |
| ⑤ `b0/ALLOW_A_TABLE.json` | written (78 rows) | own restatement of the counter's validator rules: 0 problems (negative control catches 5/5) |
| ⑦ `b0/ALLOW_COLLECT_A.json` | written | same check |
| ⑥ self-check half `b0/EXPECT_A_selfcheck.json` | written (22 patterns → 42 nodeids) | consistent with table rows (check_tables.py) |
| static cross-check (v4 265–268) | 0 — recorded in ALLOW_A_TABLE `static_crosscheck` | 28 files by name scope · 0 out-of-K paths · get_context = fork ×2 (monitor 242 · c5_pilot 422) · util copy names 0 |
| generator `b0/derive_allow_a.py` | copy of the tool that produced ⑤ ⑦ ⑥ (byte-identical, sha recorded inside ⑤ and ⑥) | positive control rc 0; negative controls (os.system in scope → rc 1; missing new file → rc 1; overwrite → rc 1) |
| git | I did **not** add / commit / push | — |

Nothing from the repo was executed: no pytest, no import of any repo module (including the counter), no repo script, no venv/pip.
Python runs were only `/usr/bin/python3.11 -I -B` AST parses and my own AST/byte-reading scratch tools (they `ast.parse` repo files, never import them).
3.11 was used instead of the system 3.13 so 3.12+-only syntax would fail the parse (sealed venv is 3.11.18).

**WIP commit observation:** commit `2bfea7b` ("WIP (b0 진행 중 · 검토 전 · 실행 0) …", author "Claude", 02:33 UTC) was made by another agent/session, not by me.
It contains `tests/c4a_callcount.py` (disk == that commit, sha d8916091…) and agent A's files. My later files are uncommitted (see §1).

## 1. Files created / changed

| path (under `bms-balancing/`) | state | lines / bytes | sha256 | purpose |
|---|---|---|---|---|
| `tests/c4a_callcount.py` | new — in WIP `2bfea7b`, disk == HEAD | 1647 / 79493 | d89160914b03fd4db6f875cba38253cc60495ab75c1d6669dc8dd5efa290c90a | ③ counter plugin (I7), enabled only by `-p tests.c4a_callcount` |
| `tests/test_c4a_callcount.py` | new — untracked | 1074 / 55035 | 22dc3fd9cde56c5fb29b153b39f449c6251cbe0f3c1a2af834f8a3a59e262433 | T16 + T16a–j self-checks (need run mode; harmless real calls only, all blocked/negative paths inside counted sub-pytests) |
| `tests/test_reil_c4_0b2.py` | modified (unstaged) | 818 / 55375 | 5bee843fb5925608f2e943ae2d9b4228d05884f746af11f66f317e03b2d6c984 (HEAD: 01f58c6d…, 54873 B) | ④ §6-3 limited correction |
| `evidence/reil_c4a_impl_20261208/b0/ALLOW_A_TABLE.json` | new — untracked | 4210 / 111031 | dd58887ffcf2b434398a9edcc58ee54629e75027b3f53db20b9dd8ccadbf6e76 | ⑤ function table, kind `C4A_ALLOW_TABLE` |
| `evidence/reil_c4a_impl_20261208/b0/ALLOW_COLLECT_A.json` | new — untracked | 35 / 633 | 2433a8cd19d2b31a6b730b2089f81f3b9d1e4ce6cd31d3088333a8a0a5a5bc41 | ⑦ collect-only table, kind `C4A_ALLOW_COLLECT` |
| `evidence/reil_c4a_impl_20261208/b0/EXPECT_A_selfcheck.json` | new — untracked | 908 / 17449 | 0885b3be8489cff2a8719dc5884a7393c715fbd7808749ee48023c0bb756e458 | ⑥ self-check half of EXPECT_A (kind `C4A_EXPECT_SELFCHECK`) |
| `evidence/reil_c4a_impl_20261208/b0/derive_allow_a.py` | new — untracked | 536 / 39322 | c9da75c1ea3256b82681718d84f0cf7f272017bb876ff9d68ae398321625644f | generator of the three JSON files (AST/bytes only, x-mode, fail-closed on cross-check) |

Not touched: `EXPECT_A_targets.json` (agent A; sha 6016e53d… before and after), all files listed as off-limits.

Scratch only (not in repo, `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad/c4a_b0/`):
`check_undefined.py` (undefined names + import-time order), `check_inner_src.py` (inner SRC_* constants), `check_tables.py` (table structure from the
counter's validator rules), `check_0b2_edit.py` (§6-3 AST diff), `scan_launch_sites.py`, `scan_risky.py`, `check_names.py`, `consts.py`, `xcheck_probe.py`,
`dry/` (pre-edit dry run), `negtree/` (negative-control copy), `appendix_*.md`.

**Regeneration rule (important):** ⑤ and ⑥ record the bytes/sha of their sources (counter, self-check file, launcher, 11 regression files, v4) and the
cross-check covers whatever matches the name glob *now* (incl. agent A's in-progress `scripts/reil_c4a_*.py`, `tests/test_reil_c4a.py`). If any of those
files changes before the BOOTSTRAP_A seal, delete the three JSON outputs and rerun:
`cd bms-balancing && python3 -I -B evidence/reil_c4a_impl_20261208/b0/derive_allow_a.py . evidence/reil_c4a_impl_20261208/b0`
(it refuses to overwrite; exits ≠ 0 after writing if the cross-check is not 0 or an expected new file is missing). Same for the self-check sha in ⑥.

## 2. How each allowance number was derived

Table-wide rules (in ⑤ `rules`, `zero_default`, `buckets`): R1–R7 transcribed verbatim from v4 409–421. Functions not in the table = all K 0; parametrized
nodeids inherit the function row (counter `nodeid_function_key` 1236); a table row with no collected nodeid = b1 stop. `buckets.collect` and
`buckets.session` = all 0 (R7). K7 = 0 everywhere (R6, enforced by validator `_limits_problems` 1088).
Line basis: `basis`/`rules`/`launcher_helpers` cite pin `fa502acb` lines (v4 text); each row's `lines` and each call site's `line` are current disk lines
(sources sha). Only `test_reil_c4_0b2.py` differs (rows shifted +3 below line 205 by §6-3). I verified with `git diff --stat fa502acb HEAD` that the launcher,
the launcher test and the other regression files are unchanged since pin; `reil_c4_h.py` changed only by an insertion after line 1009 (agent A), so R1's
h.py 807/812/840/881 references still hold.

### 2.1 v4 §6-2 rows (23 rows, transcribed — v4 426–448)

Generator `V4_ROWS` (derive_allow_a.py 69–114) copies each row's numbers, basis text and rules; it checks the function exists as a module-level function
(AST) and records its disk line range. I did not re-derive these numbers (spot checks only, in the earlier part of this task).

| v4 line | file :: function (prefix) | limits |
|---|---|---|
| 426–428 | 0a :: test_02_a_slow_sample… / test_02_a_late_rss… / test_02_all_tasks_complete… | K4 4 · K5 2 each |
| 429 | 0a :: test_07_the_preserved_util_copy… | K2 1 |
| 430 | 0a_fix :: test_n4_b_the_partial_crosses… | K4 2 · K5 1 |
| 431 | 0a_fix :: test_out_the_synthetic_nsga2_outcome… | K2 1 |
| 432–434 | 0b1 :: test_08_a_run_records… / test_08_a_util_error… / test_08_rho_runs… | K1 2 each |
| 435 | 0b1_fix :: test_n1_a_counts_and_the_stop_error… | K1 1 · K4 2 · K5 1 |
| 436 | 0b1_fix :: test_n1_b_an_unknown_option_stop… | K1 1 |
| 437 | 0b1_fix :: test_n1_d_the_same_path_without_an_error… | K1 1 · K4 2 · K5 1 |
| 438 | 0b1_fix :: test_n2_d_an_unclassified_return… | K4 2 · K5 1 |
| 439 | 0b1_fix2 :: test_r1_b_the_return_fields_cross… | K4 2 · K5 1 |
| 440 | 0b1_fix2 :: test_r1_e_the_real_scipy_warning_path… | K1 1 |
| 441–443 | 0b2 :: test_p_2_elimination… (3 params) / test_s_3_the_simultaneous… / test_n_2_the_lowest_grid_point… | K1 1 each |
| 444 | 0b2 :: test_c_8_end_to_end_one_cell… | K4 4 · K5 2 |
| 445–446 | c4e :: test_m_1_a_rule_reason… / test_r_6_call_cap_three_paths… | K4 4 · K5 2 each |
| 447 | c4e :: test_s_4_end_to_end_synthetic_run… | K4 16 · K5 8 |
| 448 | c4e :: test_d_5_fetch_takes_only_two_paths… | K3 16 · K6 16 · programs [git] |

### 2.2 Launcher regression `tests/test_reil_c4e1_launch.py` (33 functions — numbers derived in b0, v4 453–455)

K1 · K2 · K5 · K7 = 0 (launch test docstring 17, v4 453). K3 · K6 by R5 helper values, K4 by R4, per call site, multiplied by static loop counts
(generator `scan_function`; a call site inside a loop whose count is not static aborts generation). **Rule S** (⑤ `rule_s`) fixes how "max over paths"
(v4 409) is applied:
- each helper call contributes the R5/R4 helper value (the maximum over that helper's internal paths);
- reductions only where statically certain: (가) an injected fake replaces the Popen/killpg site — `launch(popen=…)` → child site 786 is not a Popen (K3 −1)
  and cleanup is not reached (K4 0, 789); `launch(killpg=…)` → launcher K4 0; `monkeypatch L.precheck = boom` raises before the probe;
  (나) argument/state rejections before the helper's first Popen site (probe 556) — launch prepare SystemExit 836–841, prepare exceptions 840 · 855,
  main argument checks 924–928;
- branches decided *after* a Popen site (precheck pass/fail, Git record success) are not reduced (upper bounds, not expected counts).

Helper values (⑤ `launcher_helpers`, launcher line refs = pin = disk):

| helper | K3 | K6 | K4 | basis |
|---|---|---|---|---|
| `_git` | 1 | 1 | 0 | test 125–128 (126 subprocess.run) |
| `_tree(git=True)` | 2 | 2 | 0 | test 158–188 (185–186); `git=False` → 0 |
| `_pre` run/identity | 1 | 0 | 0 | precheck 556 → probe 361 (python -c) |
| `_pre` fetch | 3 | 2 | 0 | + fetch_source_precheck 568 → 466–467 |
| `_launch` run/identity | 6 | 4 | 3 | probe 556/361 · start records 867–868 · child 876→786 · end records 882 · 884 / cleanup 746 · 758 · 767 |
| `_launch` fetch | 11 | 9 | 3 | above + pre-fetch 568→466–467 (2) + post-fetch 616→483–485 (3) |
| body `subprocess.run(["git",…])` | 1 | 1 | 0 | argv[0] git |
| `L.git_run` | 1 | 1 | 0 | launcher 410–419 (415) |
| `L.fetch_source_postcheck` | 3 | 3 | 0 | launcher 478–504 (483–485) |
| `L.postcheck` identity | 0 | 0 | 0 | 601–635 (615 is fetch only) |
| body `os.killpg` | 0 | 0 | 1 | R4 body call |

The 8 rule-S reductions (⑤ rows carry them as call sites with rule "규칙 S (가)/(나)"):
l12 433 (existing record files 429/431 → SystemExit 837–839) · l12 439 (existing pycache 437 → SystemExit 840–841) · l14 509 (main approval-section format
924–925) · l14 512 (main evidence folder 926–928) · l20 637 (L.precheck = boom 633–636 → pre ok false 863 → no start records/child 866) · l26 767 (work is a
file 766 → NotADirectoryError at 840 → phase prepare 890) · l26 778 (injected disk_usage OSError 772–777 → 855) · l26 794 (work is a file 790 → 840).

Per-function totals (K3 / K6 / K4; programs): l1 3/2/0 · l2 10/2/0 · l3 15/10/0 · l4 1/0/0 [probe] · l5 2/0/0 [probe] · l6 0 · l7 0 · l8 1/0/0 [probe] ·
l9 8/6/3 · l10 24/18/9 · l11 8/6/3 · l12 0 · l13 47/39/12 · l14 0 · l15 9/6/3 · l16 9/6/3 · l17 12/8/0 [git, probe] · l18 0 · l19 8/6/1 (killpg injected:
launcher 0 + body 622 = 1, as v4 455 says) · l20 17/14/3 · l21 6/4/3 · l22 0 · l23 51/42/9 · l24 39/33/9 · l25 18/16/3 · l26 6/6/0 [git] · l27 4/4/0 [git] ·
l28 0 · l29 17/15/3 · l30 38/34/6 · l31 0 · l32 0 · l33 3/2/0 [git, probe]. Unbracketed nonzero rows have programs [git, launcher_fake_run, launcher_probe]
except l1–l3 [git, launcher_probe]. These match my earlier hand derivation. Every call site (line, call text, per-call value, loop multiplier, rule) is in
⑤ `rows[].call_sites` and in Appendix A.

### 2.3 Self-check rows (22 functions — v4 451 "시험마다 그 시험이 일부러 내는 호출 수 그대로")

From `SELF_EXPECT` (test_c4a_callcount.py 54–…): each self-check's own deliberate real calls in the parent process; every self-check also asserts its own
ledger reserved/blocked/unfinished equal `SELF_EXPECT` and that `limits_for`/`programs_for` (i.e. the run table) equal it (`_check_mine` 434).
Block paths never happen in a parent self-check nodeid (a block fails that nodeid by design, v4 249–250); they run inside counted sub-pytests
(each sub-pytest = K3 1, program `subpytest`, own ledger). Appendix B lists all 22 rows. Sub-pytest launches in total: 37.

### 2.4 Programs (v4 456–457; ⑤ `programs`)

| name | class | identity | source |
|---|---|---|---|
| git | git | argv[0] basename `git` (K3+K6) | R5 |
| launcher_probe | python_c_suffix | suffix = PROBE bytes: 1432 B, sha ed181a72…; head fullmatch `BMS = "<json str>"\nLEAVES = ["reil_c4_e3a", "reil_c4_monitor", "reil_c5_pilot"]\n` | launcher 136–165 (PROBE) · 359 · 361 |
| launcher_fake_run | python_script | FAKE_RUN bytes 2818 B, sha d77e3c98… | launch test 60–110 (written by `_tree` 166 · 168) |
| selfcheck_python_c_pass | python_c | sha256(b"pass") | self-check |
| selfcheck_script_d | python_script | SCRIPT_D bytes 198 B, sha ae276e0e… | self-check 36–41 (T16d positive only — see ambiguity A7) |
| subpytest | python_m | module `pytest` + contiguous args `-p tests.c4a_callcount` | self-check `_sub` 490 |

Python programs must use the interpreter string `sys.executable` exactly (launcher tests use `PY = Path(sys.executable)` 46 → `str(py)` in `interp` 348);
`shell=True` or `executable=` → class other → blocked. Interpreter flags accepted: single-letter flags `bBdEhiIOPqsSuvVx`, `-X v`/`-Xv`, `-W v`/`-Wv`
(launcher uses `-I -B -X pycache_prefix=…`).

## 3. §6-3 diff (v4 467–474) — `tests/test_reil_c4_0b2.py`

```diff
@@ -205,7 +205,8 @@ def test_b0_1_phase_a_rows_are_unchanged_by_the_generalization(fake, monkeypatch
     want = {**BASE, "n_eval": 2, "n_nonfinite": 0, "warnings": [], **RET, "value": float(np.sqrt(1e-6)), "components": None,
             "reeval_error": None, "witness": "valid", "feasibility_class": "exact_feasible",
             "residuals": {"box": "0", "box_by_coord": ["0", "0", "0", "0"], "g": "0"}, "active": {"bounds": [], "g": False},
-            "n_out_PE": 0, "n_out_NE": 0, "state": "COMPLETED"}
+            "n_out_PE": 0, "n_out_NE": 0, "state": "COMPLETED",
+            "warnings_n_total": 0, "warnings_n_distinct": 0, "warnings_distinct_exact": True, "warnings_n_overflow": 0, "warnings_n_truncated": 0}
     assert {k: v for k, v in row.items() if k not in TIMES} == want
@@ -216,7 +217,8 @@
     assert {k: v for k, v in row.items() if k not in TIMES} == {**BASE, "n_eval": 1, "n_nonfinite": 0, "warnings": [], **nulls,
                                                                  "termination": "solver_error", "witness": "invalid:SOLVER_ERROR",
-                                                                 "state": "COMPLETED"}
+                                                                 "state": "COMPLETED", "warnings_n_total": 0, "warnings_n_distinct": 0,
+                                                                 "warnings_distinct_exact": True, "warnings_n_overflow": 0, "warnings_n_truncated": 0}
@@ -225,7 +227,8 @@
     part = {k: v for k, v in ei.value.partial.items() if k != "t_start"}
-    assert part == {**BASE, "n_eval": 2, "n_nonfinite": 0, "warnings": [msg], **RET, "stop_error": stop}
+    assert part == {**BASE, "n_eval": 2, "n_nonfinite": 0, "warnings": [msg], **RET, "stop_error": stop,
+                    "warnings_n_total": 1, "warnings_n_distinct": 1, "warnings_distinct_exact": True, "warnings_n_overflow": 0, "warnings_n_truncated": 0}
```

Values exactly as v4 470–472 (0·0·True·0·0, same, 1·1·True·0·0). No key or assertion removed, no partial-comparison relaxation, no comment added.
Verified by `check_0b2_edit.py` (AST of HEAD vs disk, rc 0). "Stage b → b0" in v4 467 is the renaming of the step, not a text in this file.
Because of the +3 lines, rows for this file in ⑤ have shifted `lines` (basis text keeps pin lines 307 · 320 · 455 · 497 · 772–776).

## 4. I7 requirement → counter implementation (`tests/c4a_callcount.py` line numbers)

| v4 | requirement | implementation | self-check |
|---|---|---|---|
| 216 | `-p` only, one option system, two modes, no default | `pytest_addoption` 1312 (`--c4a-mode` choices collect/run, `--c4a-allow[-sha256]`, `--c4a-table[-sha256]`, `--c4a-calls`) · `pytest_configure` 1329–1330 | J `no_mode` |
| 217–219 | collect mode: collect table = counting limits, function table only for mapping; outputs at collection end; not `--collect-only` → stop | `pytest_configure` 1345–1349 · 1366–1378 (`bucket_limits` = collect table buckets 1383–1384) · `pytest_collection_finish` 1415 → `_finish_collect` 1439 (`map_rows` 1242, NODEIDS_A.txt 1450–1451, ALLOW_A.json 1453–1461 only if no problems, B1_RECORD_A.json 1462–1472, `_write_new` O_EXCL 155) | T16j chain · J `collect_without_collect_only` |
| 220–221 | run mode limits from the run table | `pytest_configure` 1350–1354 · `validate_run_table` 1197 · `limits_for` 363 · `programs_for` 378 | T16 0 · all `_check_mine` |
| 222–224 ① | table bytes sha ↔ argument (both tables in collect mode), before parsing | `read_table` 1065 (hex format → regular file (lstat, no link) → sha → JSON) | J `allow_sha_mismatch`, `table_sha_mismatch` |
| ② | kind ↔ mode; table slot = `C4A_ALLOW_TABLE` | 1366–1368 · 1375–1376 | J `collect_with_run_table`, `run_with_collect_table`, `table_slot_wrong_kind` |
| ③ | collect table: all buckets K1–K7 = 0, no nodeid rows | `validate_collect_table` 1147 (no keys beyond kind · schema · kinds · buckets · rows · note) · `_bucket_problems` 1102 | J `collect_table_nonzero`, `collect_table_rows` |
| ④ | run mode: `--c4a-table` refused; `source_table_sha256` · `nodeids` · `nodeids_sha256` required, recomputed | 1351–1352 · `validate_run_table` 1200–1215 | J `run_with_table_arg`, `nodeids_sha_mismatch` |
| ⑤ | no mode → stop | 1329–1330 (`pytest.UsageError`, rc 4, before collection) | J `no_mode` |
| 225–227 | run mode after collection, before first test: collected == list (c) or same-relative-order subset (b2), else stop | `_finish_run` 1479 (`_is_subsequence` 1259; GREEN/RED/REJECTED) | J `nodeid_swap`, `nodeid_order` |
| 228–232 | K1–K7 definitions; K6 ⊂ K3; K5 fork only; K7 everywhere 0; wrappers don't alter args/returns/exceptions; Popen subclass | `_install` 789 · `_wrap_func` 675 (functools.wraps) · `CountedPopen` 711 (git → kinds K3+K6 at 718) · `_classify_popen` 427 · `_counted_start` 748 + `_start_method` 740 (spawn/forkserver → forced block) · `_check` 509 | T16a parent · T16a xlsx · T16g ×2 · T16h |
| 234–236 | install at plugin import (before conftest/collection), keep originals; target module already loaded → stop | module body `_install()` 824 · `_ORIG`/`originals` 833 · pre-install check 93–96 (`_TARGET` 84) · double-install guard 112 | T16 0 |
| 237–238 | early-bound defaults / from-imports point to wrappers | consequence of install-before-import; K7 same-object aliases also wrapped (A9) | T16b defaults |
| 239–240 | alias audit after collection, before first test; original object → session fail | `alias_audit` 843 (module globals, `__defaults__`, `__kwdefaults__`, class attrs, one-level containers, `functools.partial`) called in `pytest_collection_finish` 1422–1426 → stop | T16b alias |
| 241 | attribution (nodeid · phase · pid · ppid); `collect:<file>`; `session`; module/session fixtures → first nodeid's setup | `_enter`/`_leave` 193/200 · `pytest_make_collect_report` 1396 · setup/call/teardown wrappers 1502/1511/1520 · default bucket `session` (`_CUR` 175) · ledger fields in `_base` 256 | T16e ×3 |
| 243–247 | before the original: classify → lock (in-process + `fcntl.flock`) → check (kind, program, K5 fork, remaining K3 and K6) → `reserve` (one write) → unlock → original → `end` | `_before` 529 (`_PLOCK`, per-operation open O_APPEND|O_CLOEXEC, `flock LOCK_EX` 548, `parse_ledger` 307, `_check` 509, `_append` 249 single `os.write`) · `_after` 577 | T16a · T16g |
| 244 | fork child: new locks, reopen ledger (`os.register_at_fork`) | `_after_fork_child` 204 registered at 821 (new lock, aseq reset, new process token) · ledger reopened per operation everywhere | T16c fork |
| 248 | violation → `block` line, stop mark, `CallBlocked` (BaseException); original not run; block even if the ledger write fails | `_before` block branch · `CallBlocked(BaseException)` 167 · `_WRITE_FAILS` · `_PRE_BLOCKS` (calls before configure) | T16f · T16g |
| 249–250 | parent reads the nodeid ledger at every phase report; `block` → test failed + `session.shouldstop` even if swallowed | `pytest_runtest_makereport` 1529 → `_phase_end_reasons` 1016 → `_fail_report` 1048 · `_stop` 1041 | T16i |
| 251–252 | session-end reconciliation (attempts = reserved + blocked; reserved = returned + raised + unfinished; reserved ≤ limit; unfinished only for signal-ended fork children) | `pytest_sessionfinish` 1559 → `_session_record` 1577 → `reconcile_bucket` 901 · aseq contiguity per process token 1607–1612 · unknown ledger files 1585–1587 · exitstatus 0 → 1 if not ok | J `corrupt_line`, `end_without_reserve`, `session_end_gap` |
| 258 | pytest parent: collect/session buckets 0 | `_outside_item_attempts` 1296 (collect finish) · limits 0 for `collect:*`/`session` | T16e collect · T16e session |
| 260 | fork child: inherits bucket/ledger; `_bootstrap` start/end records; K5 record ↔ start record; missing end allowed only if exitcode < 0 (counted as run); alive at teardown → fail | `_counted_bootstrap` 770 · `_child_event` 594 · `_counted_start` 748 (`_PROCS`) · `_fork_checks` 994 · `reconcile_bucket` ("시작 기록" / "끝 없는 예약") | T16c ×4 |
| 261 | spawn/forkserver → block | `_counted_start` force cause | T16h |
| 262 | detached interpreter children: creation only, argv class, program sha, pid, group; must have ended (and `start_new_session` group empty, zombie = ended) at teardown and session end | `CountedPopen` end extra (child pid, pgid, starttime) · `_end_checks` 650 (`_proc_stat` 610, `_alive` 628, `_group_alive` 635) at teardown (1034) and session end (1613) | T16d ×3 |
| 263 | calls inside detached children/grandchildren not counted; listed as out of scope | `OUT_OF_SCOPE` 77 · per-bucket `out_of_scope` list in CALLS | T16d positive |
| 265–268 | static cross-check recorded in b0, stop if not 0 | not in the counter: `derive_allow_a.py static_crosscheck` → ⑤ `static_crosscheck` | negative controls in §0 |
| 269–270 | ledger per nodeid in `--c4a-calls`; `CALLS_<stage>_A.json` per run (counts per kind, causes, out-of-scope, alias audit, reconciliation) | `ledger_path` 223 (`ledger/<sha256(bucket)[:32]>.jsonl`) · `pytest_sessionfinish` 1559–1574 (also a `C4A_CALLCOUNT {…}` stderr line) | T16j chain |
| §7 b2 (486) | self-checks first; a self-check failure stops before targets | `_selfcheck_order_problems` 1270 (run mode require=False; collect mode require=True) · makereport 1542–1543 | J `run_selfcheck_not_first`, `collect_selfcheck_order`, `selfcheck_failure_stops` |
| §7 b1 (484) | mapping mismatch 0; skip = runner module only | `map_rows` unmatched rows → stop · `allowed_collect_skips` 1441–1443 | J `unmatched_row`, `disallowed_skip` |

Exit codes the self-checks rely on (read from the sealed pytest 9.1.1 source, `_pytest/main.py` 323–365, `config/__init__.py` 169–172, 204–245, 1230–1250):
`UsageError` from plugin import, configure or collection → "ERROR: …" on stderr, rc 4; `pytest_sessionfinish` runs only after `pytest_sessionstart`
(initstate ≥ 2), so a configure-time stop leaves no CALLS file while a collection-time stop writes `CALLS_COLLECT_A`/`CALLS_REJECTED_A`;
`session.shouldstop` → rc 2; session-end mismatch on an otherwise green run → rc 1. `Session.items` exists from `Session.__init__` (main.py 623).

## 5. Ambiguities in v4 and how I resolved them

| # | v4 lines | ambiguity | resolution |
|---|---|---|---|
| A1 | 235–236 | target modules named `tests.test_reil_c4*` · `tests.test_c4a*`, but `tests/` has no `__init__.py`, so pytest (prepend mode) imports them as bare `test_reil_c4…` | `_TARGET` 84 matches dotted and bare forms plus `scripts` / `scripts.*`; used by the pre-install check and the alias audit |
| A2 | 219, 484 | output folder for NODEIDS_A.txt / ALLOW_A.json / B1_RECORD_A.json not named | written into the `--c4a-calls` folder (must be absent or empty), O_EXCL; launcher copies/cites them |
| A3 | 269, 484, 487 | stage names only implied (`CALLS_COLLECT_A`, `CALLS_RED_A`, `CALLS_GREEN_A`) | stage derived by the counter: COLLECT · GREEN (collected == table list) · RED (proper same-order subset) · REJECTED (stopped before first test) · RUN (collection never finished). A "GREEN" run on a partial list is named RED — launcher should check the file name |
| A4 | 226–227, 484–486 | b2 needs self-checks first *and* the same relative order as NODEIDS_A, which is only possible if b1 collected the self-checks first | b1 must pass `tests/test_c4a_callcount.py` as the **first** path argument; the counter enforces self-check-first in b1 (stop) and run mode |
| A5 | 409 vs 454–455 | "max over test paths, not expected counts" vs "R5 helper upper bounds" for the launcher file | rule S (§2.2): helper maxima × static loop counts; only statically certain reductions (8, listed with lines) |
| A6 | 456 | "probe code sha" — the probe code embeds the tmp BMS path (359), so its whole sha cannot be fixed in b0 | `python_c_suffix`: PROBE suffix sha + length + fullmatch of the two head lines |
| A7 | 457 vs 396 | 457 lists self-check programs as `python -I -c pass` and sub-pytest only; T16d (396) needs a `python -I` child with a program sha that itself makes calls (git, grandchild) to show "out of scope" and the group check | added `selfcheck_script_d` (python_script, sha of SCRIPT_D) allowed only on the T16d positive nodeid. **Needs reviewer acceptance**; alternative = reuse FAKE_RUN or drop the in-child calls |
| A8 | 457 | identity of "하위 pytest" | `python_m` module `pytest` with contiguous `-p tests.c4a_callcount` (an uncounted sub-pytest is not allowed) |
| A9 | 231, 234–235 | K7 lists only `openpyxl.load_workbook` · `pandas.read_excel` | the same objects reachable as `openpyxl.open`, `openpyxl.reader.excel.load_workbook`, `pandas.io.excel.read_excel`, `pandas.io.excel._base.read_excel` are wrapped too (identity-checked at install) |
| A10 | 241 | hooks outside setup/call/teardown (e.g. `pytest_runtest_logstart`) and module-fixture teardown not specified | outside the three phases → `session` (limit 0 → block, T16e session); module/session fixture teardown → the last user's teardown phase |
| A11 | 260, 262 | no grace period for "child has ended" | detached (Popen) children/groups: poll up to 5 s (`END_GRACE_S` 71, `POLL_S` 0.05), zombie = ended, starttime guards pid reuse; fork children: no grace (`exitcode` at teardown) |
| A12 | 222–224 | `--collect-only` in run mode not addressed | refused before collection |
| A13 | 484 | what b1 writes when it stops | NODEIDS_A.txt always (record), ALLOW_A.json only with zero problems, B1_RECORD_A.json with `ok` false + problems, CALLS_COLLECT_A.json, rc 4 |
| A14 | 265–268 | name scope now also matches new b0 files (env tools `reil_c4_env_reseal_*`, `reil_c4a_env_gate.py`, agent A's `reil_c4a_run.py`, `reil_c4a_launch.py`, `tests/test_reil_c4a.py`) | included (28 files, 0 hits); counter files are outside the name scope and recorded separately (they deliberately use spawn/forkserver/os.kill/subprocess); **must re-run after the final merge** |
| A15 | 426–448 | v4 rows' numbers | transcribed, not re-derived (function existence and lines checked) |
| A16 | 406, 461–462 | where the allowed skip lives | `allowed_collect_skips: ["tests/test_reil_c4e1_runner.py"]` in ⑤; compared with skipped collect-report nodeids |
| A17 | 393 | T16a lists the xlsx block in the same item as the parent counts | split: the parent test has the allowed calls only; the xlsx block runs in a counted sub-pytest (a block in a parent nodeid would fail it by design) |
| A18 | 458 | rootdir | table keys assume nodeids `tests/…`, i.e. cwd = `bms-balancing` and no pytest config file above it (none found up to `/`) → rootdir = bms-balancing |

## 6. What could not be done within b0 rules / open risks

1. **The counter and the self-checks have never run.** No execution was allowed, so correctness is static reading only. The first real evidence is b1
   (collect mode) and b2 (self-checks first). Any failure there stops at that step by design.
2. `ALLOW_A.json`, `NODEIDS_A.txt`, `B1_RECORD_A.json` cannot exist before b1 (the counter writes them).
3. `BOOTSTRAP_A.json` (b0 seal) and the merge of `EXPECT_A_selfcheck.json` with `EXPECT_A_targets.json` into `EXPECT_A.json` are left to the launcher
   (task scope). Regenerate ⑤ ⑥ first if any source changed (§1 regeneration rule).
4. The cross-check result is valid only for the files on disk at 02:5x UTC; agent A's files were still in progress.
5. Time budget (v4 489–490: b2 ≤ 600 s, c ≤ 1,800 s): the self-checks start 37 counted sub-pytests (each imports scipy, pymoo, pandas, openpyxl
   through the counter), plus T16c/T16d sleeps (3 s, 10 s child, 5 s group grace). Not measured. A hung sub-pytest is waited for up to 180 s
   (`SUB_TIMEOUT_S` 32) and is not killed (killing would be an unplanned K4) — the nodeid then fails.
6. Exit-code and hook-order facts the self-checks rely on were read from the sealed pytest 9.1.1 source, not observed.
7. Run order for b1/b2/c: run with cwd `bms-balancing`, `env PYTHONPATH=<pytest_t> <venv>/bin/python -m pytest -p no:cacheprovider -p tests.c4a_callcount …`
   (sealed env gate first); self-check file first in b1. For c, adding `-x` would match "stop at the first unexpected result" (launcher decision).
8. I found no shadowing `tests` or `scripts` package in the sealed venv site-packages or pytest_t (needed for `-p tests.c4a_callcount`).

## Appendix A — launcher call sites (from ⑤ `rows[].call_sites`)

| function (lines) | K3 | K6 | K4 | call sites (line: call → per-call × times [loops] · rule) |
|---|---|---|---|---|
| l1 `test_l1_precheck_passes_only_with_fixed_list_exa…` (224–240) | 3 | 2 | 0 | 227: `_tree(tmp_path)` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>228: `_pre(t)` → K3=1 ×1 (R5 _pre run / identity 1) |
| l2 `test_l2_list_sha_schema_path_set_entry_format_an…` (243–259) | 10 | 2 | 0 | 245: `_tree(tmp_path)` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>256: `_pre(t, sources=p, sha=sha)` → K3=1 ×7 [for@255×7] (R5 _pre run / identity 1)<br>258: `_pre(t, sha='0' * 64)` → K3=1 ×1 (R5 _pre run / identity 1) |
| l3 `test_l3_changed_same_size_missing_symlinked_modu…` (262–284) | 15 | 10 | 0 | 265: `_tree(tmp_path / kind)` → K3=2 K6=2 ×5 [for@264×5] (R5 _tree(git=True) 2 (git 2))<br>283: `_pre(t)` → K3=1 ×5 [for@264×5] (R5 _pre run / identity 1) |
| l4 `test_l4_a_shadowing_scripts_package_module_zip_e…` (287–309) | 1 | 0 | 0 | 290: `_tree(tmp_path / 't', git=False)` → 0 ×1 (R5 _tree(git=False) 0)<br>309: `_pre(t)` → K3=1 ×1 (R5 _pre run / identity 1) |
| l5 `test_l5_interpreter_flags_fixed_argv_head_and_ru…` (312–329) | 2 | 0 | 0 | 315: `_tree(tmp_path, git=False)` → 0 ×1 (R5 _tree(git=False) 0)<br>326: `_pre(t, argv=argv[:2] + argv[3:])` → K3=1 ×1 (R5 _pre run / identity 1)<br>329: `_pre(t, argv=other)` → K3=1 ×1 (R5 _pre run / identity 1) |
| l6 `test_l6_stage_verdict_is_the_and_of_precheck_chi…` (332–339) | 0 | 0 | 0 | no K3/K4 sites |
| l7 `test_l7_child_result_reads_the_last_stdout_line_…` (342–351) | 0 | 0 | 0 | no K3/K4 sites |
| l8 `test_l8_identity_link_binds_the_run_import_paths…` (354–372) | 1 | 0 | 0 | 357: `_tree(tmp_path / 't', git=False)` → 0 ×1 (R5 _tree(git=False) 0)<br>358: `_pre(t)` → K3=1 ×1 (R5 _pre run / identity 1) |
| l9 `test_l9_a_failed_precheck_never_starts_the_child…` (375–383) | 8 | 6 | 3 | 378: `_tree(tmp_path)` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>379: `_launch(t, sources_sha256='0' * 64)` → K3=6 K4=3 K6=4 ×1 (R5 _launch run / identity 6 (git 4)) |
| l10 `test_l10_a_passing_precheck_runs_the_fixed_child…` (386–403) | 24 | 18 | 9 | 390: `_tree(tmp_path / 'ok')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>391: `_launch(t, extra_env={'FAKE_TOKEN_X': 'not-a-real-value',...` → K3=6 K4=3 K6=4 ×1 (R5 _launch run / identity 6 (git 4))<br>400: `_tree(tmp_path / mode)` → K3=2 K6=2 ×2 [for@399×2] (R5 _tree(git=True) 2 (git 2))<br>401: `_launch(t2, mode=mode)` → K3=6 K4=3 K6=4 ×2 [for@399×2] (R5 _launch run / identity 6 (git 4)) |
| l11 `test_l11_timeout_kills_the_whole_process_group_i…` (406–419) | 8 | 6 | 3 | 409: `_tree(tmp_path)` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>410: `_launch(t, mode='sleep', timeouts=dict(FAST, run=3.0))` → K3=6 K4=3 K6=4 ×1 (R5 _launch run / identity 6 (git 4)) |
| l12 `test_l12_refuses_to_overwrite_records_or_reuse_a…` (422–440) | 0 | 0 | 0 | 425: `_tree(tmp_path, git=False)` → 0 ×1 (R5 _tree(git=False) 0)<br>433: `_launch(t)` → 0 ×2 [for@427×2] (규칙 S (나))<br>439: `_launch(t)` → 0 ×1 (규칙 S (나)) |
| l13 `test_l13_postcheck_catches_a_module_changed_duri…` (443–458) | 47 | 39 | 12 | 446: `_tree(tmp_path / 'mutate')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>447: `_launch(t, mode='mutate')` → K3=6 K4=3 K6=4 ×1 (R5 _launch run / identity 6 (git 4))<br>450: `_tree(tmp_path / 'baddata')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>451: `_launch(t2, step='fetch', mode='baddata', data=t2.tmp / '...` → K3=11 K4=3 K6=9 ×1 (R5 _launch fetch 11 (git 9))<br>455: `_tree(tmp_path / 'fetch_ok')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>456: `_launch(t3, step='fetch', data=t3.tmp / 'fresh')` → K3=11 K4=3 K6=9 ×1 (R5 _launch fetch 11 (git 9))<br>457: `_tree(tmp_path / 'exists')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>458: `_launch(t4, step='fetch')` → K3=11 K4=3 K6=9 ×1 (R5 _launch fetch 11 (git 9)) |
| l14 `test_l14_independence_fixed_commands_constants_a…` (461–512) | 0 | 0 | 0 | 509: `L.main(['run', '--evidence', str(tmp_path), '--approval-s...` → 0 ×1 (규칙 S (나))<br>512: `L.main(['run', '--evidence', bad, '--approval-section', '...` → 0 ×3 [for@510×3] (규칙 S (나)) |
| l15 `test_l15_a_leaf_package_beside_an_approved_modul…` (515–527) | 9 | 6 | 3 | 518: `_tree(tmp_path)` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>522: `_pre(t)` → K3=1 ×1 (R5 _pre run / identity 1)<br>526: `_launch(t)` → K3=6 K4=3 K6=4 ×1 (R5 _launch run / identity 6 (git 4)) |
| l16 `test_l16_a_leaf_extension_module_beside_an_appro…` (530–539) | 9 | 6 | 3 | 533: `_tree(tmp_path)` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>536: `_pre(t)` → K3=1 ×1 (R5 _pre run / identity 1)<br>539: `_launch(t)` → K3=6 K4=3 K6=4 ×1 (R5 _launch run / identity 6 (git 4)) |
| l17 `test_l17_extra_executed_files_and_the_seal_lock_…` (542–558) | 12 | 8 | 0 | 545: `_tree(tmp_path / 'c6')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>547: `_pre(t)` → K3=1 ×1 (R5 _pre run / identity 1)<br>548: `_tree(tmp_path / 'env')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>550: `_pre(t)` → K3=1 ×1 (R5 _pre run / identity 1)<br>551: `_tree(tmp_path / 'lock')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>554: `_pre(t)` → K3=1 ×1 (R5 _pre run / identity 1)<br>556: `_tree(tmp_path / 'manifest')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>557: `_pre(t, man_sha='0' * 64)` → K3=1 ×1 (R5 _pre run / identity 1) |
| l18 `test_l18_process_observation_errors_stay_unknown…` (561–598) | 0 | 0 | 0 | no K3/K4 sites |
| l19 `test_l19_a_failed_kill_with_a_running_child_ends…` (601–624) | 8 | 6 | 1 | 609: `_tree(tmp_path)` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>611: `_launch(t, mode='sleep', timeouts=dict(FAST, run=2.0), ki...` → K3=6 K6=4 ×1 (R5 _launch run / identity 6 (git 4))<br>622: `os.killpg(m['child']['pgid'], signal.SIGKILL)` → K4=1 ×1 (R4 시험 본문의 os.killpg 1) |
| l20 `test_l20_exceptions_in_precheck_start_and_postch…` (627–653) | 17 | 14 | 3 | 630: `_tree(tmp_path / 'pre')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>637: `_launch(t)` → 0 ×1 (규칙 S (가))<br>645: `_tree(tmp_path / 'start')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>646: `_launch(t, popen=no_start)` → K3=5 K6=4 ×1 (R5 _launch run / identity 6 (git 4))<br>649: `_tree(tmp_path / 'post')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>651: `_launch(t)` → K3=6 K4=3 K6=4 ×1 (R5 _launch run / identity 6 (git 4)) |
| l21 `test_l21_a_failed_start_record_never_starts_the_…` (656–665) | 6 | 4 | 3 | 659: `_tree(tmp_path, git=False)` → 0 ×1 (R5 _tree(git=False) 0)<br>660: `_launch(t)` → K3=6 K4=3 K6=4 ×1 (R5 _launch run / identity 6 (git 4)) |
| l22 `test_l22_child_env_keeps_only_the_ca_among_git_v…` (668–680) | 0 | 0 | 0 | no K3/K4 sites |
| l23 `test_l23_user_level_rewrite_proxy_and_tls_off_se…` (683–717) | 51 | 42 | 9 | 695: `_tree(tmp_path / name)` → K3=2 K6=2 ×3 [for@694×3] (R5 _tree(git=True) 2 (git 2))<br>700: `subprocess.run(['git', 'config', '--list', '--show-origin...` → K3=1 K6=1 ×3 [for@694×3] (R5 본문의 subprocess.run)<br>702: `_pre(t, 'fetch', data=t.tmp / 'fresh', env_extra={'HOME':...` → K3=3 K6=2 ×3 [for@694×3] (R5 _pre fetch 3 (git 2))<br>715: `_launch(t, step='fetch', data=t.tmp / 'fresh', extra_env=...` → K3=11 K4=3 K6=9 ×3 [for@694×3] (R5 _launch fetch 11 (git 9)) |
| l24 `test_l24_fetch_postcheck_binds_the_received_repo…` (720–728) | 39 | 33 | 9 | 724: `_tree(tmp_path / mode)` → K3=2 K6=2 ×3 [for@723×3] (R5 _tree(git=True) 2 (git 2))<br>725: `_launch(t, step='fetch', mode=mode, data=t.tmp / 'fresh')` → K3=11 K4=3 K6=9 ×3 [for@723×3] (R5 _launch fetch 11 (git 9)) |
| l25 `test_l25_inherited_git_location_and_trace_variab…` (731–758) | 18 | 16 | 3 | 737: `_git('init', '-q', '--template=', str(other))` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>738: `_git('-C', str(other), *GITID, 'commit', '-q', '--allow-e...` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>739: `_git('-C', str(other), 'rev-parse', 'HEAD')` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>747: `_tree(tmp_path / 't')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>748: `_git('-C', str(t.repo), 'rev-parse', 'HEAD')` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>749: `_launch(t, step='fetch', data=t.tmp / 'fresh')` → K3=11 K4=3 K6=9 ×1 (R5 _launch fetch 11 (git 9))<br>757: `_git('-C', str(other), 'rev-parse', 'HEAD')` → K3=1 K6=1 ×1 (R5 _git 1 (git)) |
| l26 `test_l26_preparation_failures_are_recorded_as_ph…` (761–797) | 6 | 6 | 0 | 765: `_tree(tmp_path / 'work_file')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>767: `_launch(t)` → 0 ×1 (규칙 S (나))<br>775: `_tree(tmp_path / 'disk')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>778: `_launch(t)` → 0 ×1 (규칙 S (가))<br>789: `_tree(tmp_path / 'meta')` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>794: `_launch(t)` → 0 ×1 (규칙 S (나)) |
| l27 `test_l27_decode_failures_in_proc_reads_and_git_o…` (800–840) | 4 | 4 | 0 | 829: `_git('init', '-q', '--template=', str(repo))` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>832: `_git('-C', str(repo), 'hash-object', '-w', '--no-filters'...` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>833: `subprocess.run(['git', '-C', str(repo), 'cat-file', 'blob...` → K3=1 K6=1 ×1 (R5 본문의 subprocess.run)<br>839: `L.git_run(['-C', repo, 'cat-file', 'blob', sha], env=_git...` → K3=1 K6=1 ×1 (R5 git_run 1 (git)) |
| l28 `test_l28_fetch_env_drops_every_inherited_config_…` (898–913) | 0 | 0 | 0 | no K3/K4 sites |
| l29 `test_l29_a_conditional_config_matching_only_the_…` (916–954) | 17 | 15 | 3 | 921: `_tree(tmp_path)` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>932: `subprocess.run(argv, env=plain, capture_output=True, text...` → K3=1 K6=1 ×2 [for@931×2] (R5 본문의 subprocess.run)<br>934: `subprocess.run(['git', '-C', str(demo), 'ls-remote', '--g...` → K3=1 K6=1 ×1 (R5 본문의 subprocess.run)<br>935: `subprocess.run(['git', 'ls-remote', '--get-url', URL], en...` → K3=1 K6=1 ×1 (R5 본문의 subprocess.run)<br>938: `_launch(t, step='fetch', data=t.tmp / 'fresh', extra_env=...` → K3=11 K4=3 K6=9 ×1 (R5 _launch fetch 11 (git 9)) |
| l30 `test_l30_the_received_repository_may_hold_only_t…` (957–995) | 38 | 34 | 6 | 963: `_git('init', '-q', '--template=', str(up))` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>965: `_git('-C', str(up), 'add', '-A')` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>966: `_git('-C', str(up), *GITID, 'commit', '-q', '-m', 'fixture')` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>967: `_git('-C', str(up), 'rev-parse', 'HEAD')` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>968: `_git('-C', str(up), 'config', 'uploadpack.allowFilter', '...` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>969: `_git('-C', str(up), 'config', 'uploadpack.allowAnySHA1InW...` → K3=1 K6=1 ×1 (R5 _git 1 (git))<br>975: `subprocess.run(['git', *argv], env=fenv, capture_output=T...` → K3=1 K6=1 ×3 [for@973×3] (R5 본문의 subprocess.run)<br>978: `L.fetch_source_postcheck(env, data, url=str(up), commit=sha)` → K3=3 K6=3 ×1 (R5 사후 fetch 3 (git 3))<br>981: `_tree(tmp_path / mode)` → K3=2 K6=2 ×2 [for@980×2] (R5 _tree(git=True) 2 (git 2))<br>982: `_launch(t, step='fetch', mode=mode, data=t.tmp / 'fresh')` → K3=11 K4=3 K6=9 ×2 [for@980×2] (R5 _launch fetch 11 (git 9)) |
| l31 `test_l31_cleanup_starts_observations_only_before…` (998–1027) | 0 | 0 | 0 | 1011: `cleanup_group(p, timed_out, deadline=t0 + deadline_after,...` → 0 ×1 [case()@1015] (cleanup_group 에 killpg 주입 (가짜 /proc · 시계) → K4 0 · Popen 0)<br>1011: `cleanup_group(p, timed_out, deadline=t0 + deadline_after,...` → 0 ×1 [case()@1020] (cleanup_group 에 killpg 주입 (가짜 /proc · 시계) → K4 0 · Popen 0)<br>1011: `cleanup_group(p, timed_out, deadline=t0 + deadline_after,...` → 0 ×1 [case()@1022] (cleanup_group 에 killpg 주입 (가짜 /proc · 시계) → K4 0 · Popen 0)<br>1011: `cleanup_group(p, timed_out, deadline=t0 + deadline_after,...` → 0 ×1 [case()@1025] (cleanup_group 에 killpg 주입 (가짜 /proc · 시계) → K4 0 · Popen 0) |
| l32 `test_l32_an_exception_inside_cleanup_is_caught_a…` (1030–1050) | 0 | 0 | 0 | 1046: `cleanup_group(_P(4242, clk), True, deadline=t0 + 20.0, cl...` → 0 ×1 (cleanup_group 에 killpg 주입 (가짜 /proc · 시계) → K4 0 · Popen 0) |
| l33 `test_l33_postcheck_fails_the_stage_for_a_cleanup…` (1053–1075) | 3 | 2 | 0 | 1058: `_tree(tmp_path)` → K3=2 K6=2 ×1 (R5 _tree(git=True) 2 (git 2))<br>1059: `_pre(t, 'identity')` → K3=1 ×1 (R5 _pre run / identity 1)<br>1067: `L.postcheck('identity', t.ev, pre, prefix, {**base, **chi...` → 0 ×1 [post()@1070] (postcheck identity 단계)<br>1067: `L.postcheck('identity', t.ev, pre, prefix, {**base, **chi...` → 0 ×1 [post()@1071] (postcheck identity 단계)<br>1067: `L.postcheck('identity', t.ev, pre, prefix, {**base, **chi...` → 0 ×3 [for@1073×3,post()@1074] (postcheck identity 단계)<br>1067: `L.postcheck('identity', t.ev, pre, prefix, {**base, **chi...` → 0 ×1 [post()@1075] (postcheck identity 단계) |

## Appendix B — self-check expectations (⑥ / ⑤ self-check rows)

| id | test function (lines) | nodeids | reserved (nonzero K) | unfinished | programs |
|---|---|---|---|---|---|
| T16 | `test_t16_0_the_counter_is_active_in_run_mode_and_this_row_matches_the_table` (555–573) | 1 | 0 | - | - |
| T16a | `test_t16a_parent_paths_count_exactly` (577–610) | 1 | K1=1 K2=1 K3=2 K4=1 K5=1 K6=1 | - | git, selfcheck_python_c_pass |
| T16a | `test_t16a_xlsx_parsers_are_blocked_in_a_counted_subsession` (613–626) | 1 | K3=1 | - | subpytest |
| T16b | `test_t16b_late_imported_defaults_and_from_imports_point_to_the_wrappers` (630–645) | 1 | K3=1 K4=1 | - | selfcheck_python_c_pass |
| T16b | `test_t16b_an_alias_to_an_original_object_stops_the_subsession_before_any_test` (648–659) | 1 | K3=1 | - | subpytest |
| T16c | `test_t16c_fork_child_calls_go_to_the_parent_ledger_under_the_same_nodeid` (663–678) | 1 | K1=1 K3=1 K5=1 | - | selfcheck_python_c_pass |
| T16c | `test_t16c_a_sigkilled_child_reservation_without_an_end_counts_as_run` (681–695) | 1 | K1=1 K4=1 K5=1 | K1=1 | - |
| T16c | `test_t16c_a_child_without_a_start_record_fails_the_subsession_nodeid` (698–709) | 1 | K3=1 | - | subpytest |
| T16c | `test_t16c_a_child_alive_at_teardown_fails_the_subsession_nodeid` (712–720) | 1 | K3=1 | - | subpytest |
| T16d | `test_t16d_an_isolated_child_is_counted_by_creation_program_end_and_empty_group` (724–740) | 1 | K3=1 | - | selfcheck_script_d |
| T16d | `test_t16d_a_program_outside_the_allowed_set_is_blocked` (743–756) | 1 | K3=1 | - | subpytest |
| T16d | `test_t16d_a_group_member_left_alive_fails_the_subsession_nodeid` (759–774) | 1 | K3=1 | - | subpytest |
| T16e | `test_t16e_setup_call_teardown_and_module_fixture_attribution` (778–790) | 1 | K3=1 | - | subpytest |
| T16e | `test_t16e_a_call_during_collection_is_blocked_and_stops_before_any_test` (793–802) | 1 | K3=1 | - | subpytest |
| T16e | `test_t16e_a_call_outside_any_nodeid_is_blocked_in_the_session_bucket` (805–815) | 1 | K3=1 | - | subpytest |
| T16f | `test_t16f_a_disallowed_kind_is_blocked_before_the_original_runs` (819–836) | 1 | K3=1 | - | subpytest |
| T16g | `test_t16g_the_second_call_over_a_limit_and_git_without_k3_are_blocked` (840–856) | 1 | K3=1 | - | subpytest |
| T16g | `test_t16g_git_without_k6_is_blocked_even_with_k3_left` (859–870) | 1 | K3=1 | - | subpytest |
| T16h | `test_t16h_spawn_and_forkserver_starts_are_blocked` (874–885) | 1 | K3=1 | - | subpytest |
| T16i | `test_t16i_a_swallowed_block_still_fails_the_nodeid_and_stops_the_session` (889–898) | 1 | K3=1 | - | subpytest |
| T16j | `test_t16j_a_collect_then_run_chain_writes_and_accepts_the_run_table` (902–936) | 1 | K3=2 | - | subpytest |
| T16j | `test_t16j_bindings_tables_and_ledgers_fail_closed` (966–1074) | 21 | K3=1 each | - | subpytest |

J cases (T16j parametrized, 21): no_mode · allow_sha_mismatch · collect_with_run_table · run_with_collect_table · run_with_table_arg · table_slot_wrong_kind · collect_table_nonzero · collect_table_rows · table_sha_mismatch · nodeids_sha_mismatch · collect_without_collect_only · nodeid_swap · nodeid_order · run_selfcheck_not_first · unmatched_row · collect_selfcheck_order · disallowed_skip · selfcheck_failure_stops · corrupt_line · end_without_reserve · session_end_gap
