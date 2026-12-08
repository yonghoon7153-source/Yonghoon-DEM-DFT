# REIL C4-A b0 — independent static review before b1 / b2 (commit 204caea · read-only · 2026-12-08)

Reviewer stance: adversarial, read-only. No repo code was imported or executed (no pytest, no venv python, no repo scripts).
Method: full read of `tests/c4a_callcount.py`, `tests/test_c4a_callcount.py`, `tests/test_reil_c4a.py`, the skeletons
(`scripts/reil_c4a_run.py`, `scripts/reil_c4a_launch.py`, `scripts/reil_c4_h.py` 1012–1075, the three `docs/REIL_C4A_*_DRAFT_v3_*.py.txt`),
`tests/conftest.py`, the §6-3 diff of `tests/test_reil_c4_0b2.py`, the b0 tables and notes, v4 §3 I7 / §6 / §7 / §9 and the env-binding
correction; pytest 9.1.1 and pluggy 1.6.0 source read in `SP/reil_env18/pytest_t`. Own throwaway checks (system `python3 -I -B`, AST /
bytes only) are in `SP/c4a_review/` (`modlevel.py`, `rows_vs_tests.py`, `import_closure.py`, `pyc_fresh.py`). `ruff check --isolated
--no-cache --select F,E9,PLE --target-version py311` (parse-only) on the six Python files: all checks passed. `git status` stayed clean.
All b0 files match `BOOTSTRAP_A.json` byte-for-byte (0 mismatches).

`SP` = `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad`.

---------------------------------------------------------------------------------------------------------------------------------------

## 0. Verdict

The plugin, the self-checks and the targets are internally consistent. Tracing every self-check through pytest 9.1.1's real exit-code
paths (UsageError → 4, `Session.Interrupted` → 2, other BaseException → 3, TESTS_FAILED → 1, sessionfinish still runs at initstate 2)
produced no logic error, and every target reaches its expected skeleton before any `pytest.raises` or real call.

**What can still stop b1 / b2 is how they are invoked**, not the b0 code:

| # | Severity | Stops | One line |
|---|---|---|---|
| F1 | HIGH · CONFIRMED | the gate before b2 (and voids the env binding) | Without `-B`, pytest assertion-rewrites the `platformdirs` pytest11 plugin and writes `*-pytest-9.1.1.pyc` into the sealed venv's site-packages → RES-IF1 check 4 (RECORD 밖) fails before b2. The authors' run recipe omits `-B`. |
| F2 | HIGH · CONFIRMED | b1 at plugin load | `-p tests.c4a_callcount` only imports when run as `<venv>/bin/python -m pytest` from cwd `bms-balancing`. The `pytest` console script cannot import `tests`, and the bare `pytest` on this machine's PATH is an unrelated uv-tool pytest on Python 3.13. |
| F3 | MED-HIGH · CONFIRMED mechanism · conditional | b1 or b2, deterministically | Before `-p` plugins load, pytest treats the values of the not-yet-known `--c4a-*` options as paths when it picks rootdir. Any existing path outside `bms-balancing` (for example b2's `--c4a-allow` if b1's calls folder was under SP) makes rootdir `/`, so every nodeid gets a `home/user/…` prefix. |
| F4 | LOW-MED · process | b2 | b2 must not use `-x` / `--maxfail` (the first expected RED failure would end the session) or `--tb=no` (the EXPECT_A judgment needs the exception message). |

Forward risk for **c** (outside b1/b2, but deterministic): the first matplotlib import in GREEN, through the preserved util copy, runs
`fc-list` through `subprocess`. That is a K3 call in nodeids whose K3 limit is 0, so it is blocked and c stops (§5).

---------------------------------------------------------------------------------------------------------------------------------------

## 1. Findings that would stop b1 / b2 (ranked)

### F1 — `-B` is load-bearing for RES-IF1: the `platformdirs` pytest11 plugin is assertion-rewritten and cached into the sealed venv — HIGH · CONFIRMED

- **Evidence (environment):** `SP/reil_env18/venv/lib/python3.11/site-packages/platformdirs-4.12.3.dist-info/entry_points.txt` =
  `[pytest11] platformdirs = platformdirs.pytest_plugin`. `platformdirs/__pycache__/` currently holds only the pip-compiled
  `*.cpython-311.pyc`. There are no `-pytest-9.1.1.pyc` files, so no pytest has run in this venv without `-B`.
- **Evidence (pytest 9.1.1):** `_pytest/config/__init__.py` 1325–1369: `_consider_importhook` installs the rewrite hook and
  `_mark_plugins_for_rewrite` marks the top-level modules of **every distribution that has a `pytest11` entry point** (line 1364 →
  `hook.mark_rewrite("platformdirs")` at 1369). It does this before `consider_preparse` (1576) and before
  `load_setuptools_entrypoints("pytest11")` (1583) imports `platformdirs.pytest_plugin`. `_pytest/assertion/rewrite.py` 148–183:
  `exec_module` does `write = not sys.dont_write_bytecode` (164) and `_write_pyc(...)` (183) into `get_cache_dir(fn)` (1182) =
  `site-packages/platformdirs/__pycache__/`.
- **Why `-p no:platformdirs` is not enough:** the rewrite mark does not depend on loading the entry point, and `moocore/_datasets.py`
  line 16 does `from platformdirs import user_cache_path` at import. moocore is imported by `pymoo/util/nds/non_dominated_sorting.py`
  line 6, which the self-check T16a's NSGA2 imports pull in (and the util copy in c does too). So `platformdirs` is imported, and
  rewritten, inside the outer session anyway.
- **Consequence:** b1 itself succeeds. The RES-IF1 check run before b2 (env-binding correction "주의" + check 4;
  `scripts/reil_c4a_env_gate.py` `check_unlisted` 315–336 walks site-packages and reports every file not covered by a RECORD row) then
  finds about 5 new files (`__init__`, `api`, `unix`, `version`, `pytest_plugin` `.cpython-311-pytest-9.1.1.pyc`) → "RECORD 밖" ≠ 0 →
  (`check_unlisted` starts at line 315) →
  b2 is not entered. Per the correction doc, the binding and the R4 check acceptance become void and a new C4-ENV approval is needed
  (re-installing or cleaning to pass is forbidden).
- **Where the omission is:** `AGENT_B_NOTES.md` §6 item 7 gives the run order as
  `env PYTHONPATH=<pytest_t> <venv>/bin/python -m pytest -p no:cacheprovider -p tests.c4a_callcount …`, without `-B`. The v4 §7 b1 text
  has no `-B` either. (Agent A noted `-B` only for `docs/__pycache__`.)
- **Checked, so not a second vector:** all 5,271 pycs in site-packages and all 436 in `pytest_t` are fresh (header mtime/size =
  source stat) and every `.py` has one (`pyc_fresh.py`). Ordinary imports therefore write nothing even without `-B`; platformdirs is
  the specific trap. The sub-pytests already pass `-B` and set `PYTHONDONTWRITEBYTECODE=1` (`test_c4a_callcount.py` 497–500).
- **Fix (no code change):** for b1, b2 and c, run
  `env PYTHONPATH=$SP/reil_env18/pytest_t PYTHONDONTWRITEBYTECODE=1 $SP/reil_env18/venv/bin/python -B -m pytest …`.
  Add `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` or `-p no:platformdirs` only as optional extra defence.

### F2 — invocation form: `-p tests.c4a_callcount` needs `python -m pytest` from cwd `bms-balancing` — HIGH · CONFIRMED

- **Why:** `tests/` has no `__init__.py`, so `tests` resolves as a namespace package from `sys.path`. `-p` plugins are imported in
  `consider_preparse` (`config/__init__.py` 1576, `import_plugin` → `importlib.import_module`). That is before
  `pytest_load_initial_conftests`, so before `tests/conftest.py` line 32 adds `bms-balancing` to `sys.path`.
  - With `python -m pytest`, cwd is `sys.path[0]` → import OK.
  - With the console script `SP/reil_env18/pytest_t/bin/pytest` (shebang = the venv python), `sys.path[0]` is `pytest_t/bin` → the
    import fails with `ImportError: Error importing plugin "tests.c4a_callcount": No module named 'tests'` → b1 stops before
    collection.
  - The bare `pytest` on PATH resolves to `/root/.local/bin/pytest` (uv tool, `#!/root/.local/share/uv/tools/pytest/bin/python`,
    Python 3.13). That is not the sealed env at all. v4 §7's literal "`pytest --collect-only …`" would run it if typed as written.
- **Also required by the self-checks:** `_sub` launches `[sys.executable, "-B", "-m", "pytest", "-p", "tests.c4a_callcount", …]` with
  `cwd=BMS` and the parent environment minus `PYTEST_ADDOPTS` / `PYTEST_PLUGINS` (`test_c4a_callcount.py` 497–503). The child finds
  pytest only through the inherited `PYTHONPATH=<pytest_t>`, and finds `tests` only through `-m` + cwd. If the outer run gets pytest on
  `sys.path` any other way (a wrapper inserting it, `-I`, no `PYTHONPATH`), all 37 sub-pytests fail with "No module named pytest" →
  T16a-xlsx fails first → session stopped before the targets.
- I found no shadowing top-level `tests` or `scripts` package in the venv site-packages, in `pytest_t`, or in
  `/usr/lib/python3.11` (which only has `test`).
- **Fix:** use exactly the F1 form, cwd `/home/user/Yonghoon-DEM-DFT/bms-balancing`. Do not set `PYTHONSAFEPATH` or `-P`.

### F3 — rootdir can be taken over by `--c4a-*` option values (b1 or b2 stops; deterministic) — MED-HIGH · CONFIRMED mechanism, conditional on paths

- **Mechanism (pytest 9.1.1 on CPython 3.11.18):**
  1. `Config.parse` (`config/__init__.py` 1532–1538) calls `determine_setup(args=ns.file_or_dir)` **before** `consider_preparse`
     loads the counter.
  2. At that point `--c4a-mode` / `--c4a-allow` / `--c4a-calls` … are unknown options. For Python < 3.12.8,
     `Parser.parse_known_and_unknown_args` (`config/argparsing.py` 169–176) appends every unknown non-dash token to `file_or_dir`. So
     `collect`/`run`, the table paths, the hex shas and the calls path all become candidate paths.
  3. `findpaths.get_dirs_from_args` keeps the ones that exist; `determine_setup` (`findpaths.py` 278–339) takes their common ancestor
     with `tests/`.
  4. Nothing in the tree up to `/` has `pytest.ini`, `.pytest.ini`, `pytest.toml`, `pyproject.toml`, `tox.ini`, `setup.cfg` or
     `setup.py` (I checked `bms-balancing`, the repo root, `/home/user`, `/home`, `/`). If an existing path lies outside
     `bms-balancing`, the ancestor is `/`, `is_fs_root` → rootdir = `/`, and every nodeid becomes
     `home/user/Yonghoon-DEM-DFT/bms-balancing/tests/…`.
- **b1 observes:** "자체 검증 nodeid … 가 수집되지 않았다" (`_selfcheck_order_problems`, `require=True`) + "대응 없는 함수표 행 78" +
  "허용 밖 수집 건너뜀" for `tests/test_reil_c4e1_runner.py` → UsageError rc 4. This happens only if `--c4a-calls` already exists
  (empty) outside `bms-balancing`. The two b0 tables live inside `bms-balancing/evidence/…`, so they are harmless.
- **b2 observes:** `_finish_run` → "수집된 nodeid 가 실행용 표의 목록과 같지도 · 같은 상대 순서의 부분집합도 아니다" → rc 4,
  `CALLS_REJECTED_A.json`. This happens **whenever b1's `--c4a-calls` (hence `ALLOW_A.json`) was outside `bms-balancing`**, for
  example under SP, which is this project's usual work area (`SP/c4a`). b1 would succeed and b2 would then fail at "첫 시험 전".
- **The sub-pytests are immune:** they pass `-c inner/pytest.ini --rootdir inner`.
- **Fix (pick one, no code change):**
  - (a) Put both `--c4a-calls` folders under `bms-balancing/evidence/reil_c4a_impl_20261208/…` and do not pre-create them. This
    matches v4 §7's "기록 … 를 evidence/reil_c4a_impl_<D>/ 에".
  - (b) Add `--rootdir /home/user/Yonghoon-DEM-DFT/bms-balancing` to b1, b2 and c. `--rootdir` is a known option at that stage and
    wins in `determine_setup` (lines 331–335). With no config file, it gives the same rootdir and confcutdir as the default case.
  - Optional code hardening (needs a re-seal): fail closed in `pytest_configure` if `config.rootpath != invocation dir`.

### F4 — b2 command hygiene — LOW-MED · process

- `-x` / `--maxfail=N` in b2: `Session.pytest_runtest_logreport` sets `shouldfail` on the first target failure. In b2 that failure is
  the *expected* `NotImplementedError` of T01 → `Session.Failed` → the remaining 90 targets never run → RED incomplete. AGENT_B_NOTES
  §6-7 suggests `-x` for c only. Keep it out of b2.
- `--tb=no` (or `-qq` with no `-rA`) in b2 would drop the exception message that EXPECT_A requires (see Q1). Keep the default
  traceback style, or `--tb=short` / `--tb=line`, plus `-rA`, and save stdout.
- Put the self-check nodeids first. The simplest selection is `tests/test_c4a_callcount.py tests/test_reil_c4a.py` in that order: it
  collects exactly the 42 + 91 nodeids in NODEIDS_A order. pytest 9.1.1's `normalize_collection_arguments` (`main.py` 1190–1214) dedups
  and then re-sorts by `original_index`, and `Session.collect` yields per argument in order, so explicit nodeid lists also keep their
  order. If nodeids are typed in a shell, quote the `[...]` parametrised ones.
- BOOTSTRAP key names are easy to swap: `allow_collect_sha256` (`2433a8cd19d2b31a6b730b2089f81f3b9d1e4ce6cd31d3088333a8a0a5a5bc41`) goes
  to `--c4a-allow-sha256`, and `allow_table_sha256` (`dd58887ffcf2b434398a9edcc58ee54629e75027b3f53db20b9dd8ccadbf6e76`) goes to
  `--c4a-table-sha256`. A swap fails closed (rc 4, nothing created) but uses up the single b1 attempt.

---------------------------------------------------------------------------------------------------------------------------------------

## 2. Checked against b1 (collection) — no defect found

| Check | Result · evidence |
|---|---|
| Plugin import / install | Imports `openpyxl`, `pandas`, `pandas.io.excel`, `pymoo.optimize`, `scipy.optimize` (all runtime requirements installed: pandas needs numpy + dateutil; pymoo needs moocore, autograd, cma, matplotlib, alive_progress, Deprecated; openpyxl needs et_xmlfile). `_PRELOADED` (84–96) cannot match `tests.c4a_callcount` or `tests`. The double-install guard (111) only fires on a second copy. A UsageError at import propagates through `import_plugin` (not ImportError/Skipped) to `main()` → rc 4 (fail-closed). |
| Wrapped objects | `scipy.optimize.minimize` and `pymoo.optimize.minimize` are plain functions. `pandas.read_excel is pandas.io.excel._base.read_excel` (`set_module` returns the same function); `openpyxl.open`, `openpyxl.load_workbook` and `openpyxl.reader.excel.load_workbook` are the same object. `posix.kill` / `posix.killpg` are wrapped too. Pytest itself calls none of the wrapped functions. |
| Hooks vs pytest 9.1.1 / pluggy 1.6.0 | All 11 `pytest_*` names are valid specs, and their argument names are subsets of the spec arguments. The `wrapper=True` impls are generators returning `(yield)`. `pytest_make_collect_report` / `pytest_runtest_makereport` (firstresult) wrappers are fine. The `tryfirst` makereport wrapper is outermost, so it sees the report after skipping.py's handling. `--collectonly` is the first long option, so its dest is `collectonly`. |
| Pre-collection checks with the sealed tables | An independent re-validation (`rows_vs_tests.py`) of ALLOW_A_TABLE found 78 rows, keys exactly K1–K7, K6 ≤ K3, K7 = 0, programs ⊂ `programs`, K3 > 0 ⇒ programs non-empty, no duplicate rows, and all 6 program specs well-formed. ALLOW_COLLECT_A keys ⊂ allowed, schema/kinds OK, buckets all 0, rows []. File shas = BOOTSTRAP. |
| Module-level code of the 13 files + imported `scripts.*` | No K call at import (`modlevel.py`): only imports, constants and reads of `P0_RESULT.json`. `reil_c5_pilot` loads `reil_c6_profile` and `reil_p0` via `spec_from_file_location`, both stdlib-only. No yield or async test functions, no marks on fixtures, no deprecated APIs. No `indirect` / `params=` / scoped parametrisation, so `reorder_items` cannot reorder. |
| Table rows ↔ collected functions | Every one of the 78 `(file, function)` rows is a top-level `test*` function. There are no `Test*` classes, so the `Class::fn` form is never needed. |
| Allowed skip | The module-level skip of `tests/test_reil_c4e1_runner.py` (lines 36–38) is reported through `pytest_collectreport` with nodeid `tests/test_reil_c4e1_runner.py`, which equals `allowed_collect_skips` (rootdir = bms-balancing, see F3). |
| Alias audit (b1 and b2) | Every binding in target modules goes through the public path after install: function-local `from scipy.optimize import minimize` (h.py 811, c5 271) and kwdefaults such as `launch_a(popen=subprocess.Popen, killpg=os.killpg)`. No `__wrapped__` / `__bases__` tricks. `tests.c4a_callcount` itself is not a target (its `_ORIG` dict would otherwise be flagged). Expected result: 0 hits. |
| Files written | Only into `--c4a-calls`, x-mode: `NODEIDS_A.txt`, `ALLOW_A.json` (only when there are no problems), `B1_RECORD_A.json`, `CALLS_COLLECT_A.json`, plus an empty `ledger/`. |

## 3. Checked against b2 (RED) — no defect found

### 3.1 Self-checks (42 nodeids) traced against pytest 9.1.1

| Self-check | Traced outcome |
|---|---|
| T16_0 | All 8 labels are `_ORIG` keys and `__wrapped__` is the original. `integrity_problems() == []` (nothing replaces wrapped attributes before the first test). |
| T16a parent | COBYQA (scipy 1.17.1, vendored `scipy._lib.cobyqa`, its inner `minimize` is not the wrapped one) gives K1 = 1. NSGA2 gives K2 = 1. `-I -c pass` + `git --version` give K3 = 2 / K6 = 1. Fork `Process()` gives K5 = 1 with child_start + child_end. `os.kill(pid, 0)` hits a zombie or live child, never a reaped one, so K4 = 1. Static import closure of the NSGA2 chain reaches neither matplotlib nor any subprocess path; moocore loads an API-mode cffi `.so`, so no `find_library`. |
| T16a-xlsx | rc 2 (call report flipped to failed → `shouldstop` → `Session.Interrupted`), K7 (2, 0, 2). |
| T16b | Defaults / from-import bind the wrappers. The alias sub-session finds exactly 4 hits, with the expected `where` strings (the builtins dict and modules produce no false hits). |
| T16c | The fork child's K1/K3 land in the parent ledger under the same bucket/phase. Sigkill gives exit −9; the child K1 reserve has no end and is allowed at teardown (`_FORK_EXIT` filled by `_fork_checks`). no-start gives call passed, teardown failed ("시작 기록"). alive gives teardown failed (3 s window). |
| T16d | Script sha `ae276e0e…` = SCRIPT_D (198 B) recomputed from the AST. `pgid == pid`. Out-of-scope note present. The disallowed program cases (python_c other, `/bin/true`) give (0, 2), rc 2. The group case gives teardown failed after the 5 s grace, and the outer `_wait_gone` treats a zombie as gone. |
| T16e | phases: module fixture setup → first user, teardown → last user (teardown with `nextitem=None` runs module finalisers inside the `pytest_runtest_teardown` wrapper), rc 0 / GREEN. collect: CallBlocked during module import → failed collect report → `_notfound` UsageError, then the plugin's UsageError from `finally` → rc 4 / REJECTED / `collect:test_inner_e_collect.py` (0, 1). session: blocked in `pytest_runtest_logstart` → BaseException → INTERNAL_ERROR rc 3, no result for the item. |
| T16f / g / h / i | Causes start with `K3 상한 0` / `K4` / `K3` / `K6 상한 0` as asserted. `argv0 == sys.executable` (same string in parent and child). spawn/forkserver blocked before start (`pid` None). The swallowed block still fails the nodeid. All rc 2. |
| T16j | The collect → run chain writes and accepts the run table (rc 0, then 0). All 21 fail-closed cases match the plugin's exact message substrings (I checked each against `pytest_configure`, `validate_*`, `_finish_*`). `_pre_stop` asserts no calls folder (raised before `mkdir`). `nodeid_order` relies on arg-order preservation, which holds (see F4). `session_end_gap` gives aseq [1, 3] → rc 1 via `pytest_sessionfinish`. |

- **Counts ↔ table:** `SELF_EXPECT` = function-table rows = `_check_mine` (limits and programs) for all 22 functions (the 21 J_CASES
  params inherit K3 = 1).
- **Stderr substrings:** LANG is unset → CPython 3.11 runs in C-locale UTF-8 mode → Korean substrings in sub-pytest stderr match.
  `print_usage_error` writes `ERROR: <msg>` without wrapping.
- **Environment:** `git` at `/usr/bin/git`, `/bin/true`, `/proc` without `hidepid`, run as root, pid_max 32768. `_alive` guards against
  pid reuse with `starttime`.
- **Time:** 37 sub-pytests × about 2–3 s (pycs fresh) + about 20 s of deliberate waits (T16d 5 s + 5 s, T16c 3 s) + 91 fast targets.
  Rough estimate 150–250 s, against the 600 s limit. Not measured.

### 3.2 Targets (91 nodeids)

- **First skeleton call:** in every test it comes before any `pytest.raises`, and those only use `c4a.C4AStop`, `h.HStop`,
  `mon.Structural` or `SystemExit`, none of which catches `NotImplementedError`. Examples: T10/T14/T17 build `RunnerA` outside
  `pytest.raises(h.HStop)`; T14 `_tree_a` hits `L.measure_inputs` before the `pytest.raises(SystemExit)` of the pycache case; T15 calls
  the v3 draft on the left of `==`. EXPECT_A has 91 entries with 0 mismatches against the docstring markers, and the
  `<file>:<qualname>` messages equal the skeleton strings.
- **Pre-skeleton dependencies all exist / load:**
  - `c5.load_util` (the `monkeypatch` target, `raising=True`), `c4a.publish_store_a`.
  - Every unit name literal is in `h.units()` (`UNIT_KINDS`).
  - `hb.new_store()` keys.
  - The `arrays` module fixture: the four npy shas match the local MANIFEST, MANIFEST sha `861c33ac…`, dtype `<f8` (64, 4).
  - `P0_RESULT.json` sha `3875e650…`.
  - The v2 and v3 drafts import stdlib only, and `__name__ != "__main__"` under `SourceFileLoader`.
- **No real call before the skeleton:** the only `scipy.optimize.minimize` monkeypatch (T11 `_warning_minimize`) sits after
  `h._WarnBox()`, so `integrity_problems()` stays clean at RED.

---------------------------------------------------------------------------------------------------------------------------------------

## 4. Spec / quality items (for the result review; none stops b1 or b2)

| # | Item | Where | Suggestion |
|---|---|---|---|
| Q1 | **EXPECT_A's target rule needs data the counter does not record.** EXPECT_A `targets.match` requires `str(exc) == "<file>:<qualname>"` and "last frame `co_qualname == qualname`". `_RESULTS` stores only `exc_type` and `path:lineno:co_name`. In `scripts/reil_c4a_run.py` both `StopRule_A.__init__` (206) and `RunnerA.__init__` (253) show up as `…:__init__`, so only the line number tells them apart. | `c4a_callcount.py` 1544–1554 | Minimal: keep the b2 stdout with tracebacks (F4) and judge the message from it. Better (needs a re-seal): also record `str(call.excinfo.value)[:300]` and `tb[-1].frame.code.raw.co_qualname`. |
| Q2 | The stage is inferred (GREEN when collected == table, RED when it is a proper ordered subset), so a partial c run would be named RED instead of being refused. A *skipped* or xfailed self-check does not stop the session (only `rep.failed` does). Run mode does not check collect-level or item-level skips, although v4 c says "건너뜀은 runner 모듈만". | `_finish_run` 1479–1498 · makereport 1542 | The launcher should check the CALLS file name and the skip counts, or add a stage argument and treat any non-passed self-check as a stop (needs a re-seal). |
| Q3 | The `-I` children (`[sys.executable, "-I", …]` at `test_c4a_callcount.py` 38, 44, 179, 197, 256, 275, 541, 599, 643, 729) ignore `PYTHONDONTWRITEBYTECODE`. Harmless today (the stdlib and `_distutils_hack` pycs are present and fresh). | self-checks | Use `-IB`. It changes no program identity: flags are skipped by `_python_argv`, and python_c identity is the code sha. |
| Q4 | CALLS only lists buckets that have a ledger file, so nodeids with zero calls are absent rather than all-zero. | `_session_record` 1584–1606 | Readers must default to 0, or the plugin could emit every collected nodeid. |
| Q5 | The alias audit (per v4) covers target modules only. Third-party modules imported by the plugin *before* `_install()` could hold original aliases (for example `pandas/io/clipboard` binds `Popen`, though lazily). | `alias_audit` 843–897 | Informational; consistent with v4 §9-6. |
| Q6 | A `TypeError`-bound Popen call (bad kwargs) is classified `other` and blocked, instead of raising the original TypeError. | `_classify_popen` 430–432 | Fine for fail-closed; worth one line in the result §. |

---------------------------------------------------------------------------------------------------------------------------------------

## 5. Forward risk for c (GREEN) — not b1/b2, but deterministic and cheap to decide now

**matplotlib's font cache build is a K3 call inside nodeids with K3 = 0 → blocked → c stops at the first util load.** CONFIRMED mechanism.

1. The preserved util copy imports `matplotlib.pyplot`, `matplotlib.ticker` and `seaborn` at module level
   (`reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt` 9–11).
2. `c5.load_util` execs it in-process (`scripts/reil_c5_pilot.py` 775–789). It is used by:
   - `test_reil_c4_0a.py::test_07_the_preserved_util_copy_runs_one_nsga2_case_on_synthetic_curves` (row K2 1 · K3 0),
   - `test_reil_c4_0a_fix.py::test_out_the_synthetic_nsga2_outcome_is_kept_as_evidence` (K3 0),
   - the module fixture `util` in `test_reil_c4_0b1.py` 39–42 (the `test_08_*` rows have K3 0).
3. matplotlib 3.11.2: `pyplot` → `figure` → `text.py` 18 → `font_manager.py` 1852 `fontManager = _load_fontmanager()`. With no
   `fontlist-v*.json` cache (`~/.cache/matplotlib` does not exist, `MPLCONFIGDIR` is unset), `FontManager()` → `findSystemFonts` →
   `_get_fontconfig_fonts` (254–263) → `subprocess.check_output(['fc-list', '--help'])`.
4. In the counter that is `CountedPopen` → `cls other` → `CallBlocked`. CallBlocked is a BaseException, so the `except (OSError,
   CalledProcessError)` at 262 does not catch it → the util import fails and the nodeid's ledger carries a block → session stop.
5. b2 is not affected: no target or self-check imports matplotlib, and the T16a closure does not reach it.
6. Options (1저자 decision; any of them changes the plan, not the b0 bytes):
   - pre-build the font cache before c in an agreed, uncounted, recorded step (or point `MPLCONFIGDIR` at a pre-built cache), or
   - allow an `fc-list` program on the util-loading rows (table change → re-seal), or
   - accept the c stop as a v4 R5 gap (R5 counted only explicit Popen sites, not library-internal ones).

---------------------------------------------------------------------------------------------------------------------------------------

## 6. Command templates that avoid F1–F4 (cwd `/home/user/Yonghoon-DEM-DFT/bms-balancing`, after the RES-IF1 gate)

```text
# b1
env PYTHONPATH=$SP/reil_env18/pytest_t PYTHONDONTWRITEBYTECODE=1 \
  $SP/reil_env18/venv/bin/python -B -m pytest --collect-only -q -p no:cacheprovider -p tests.c4a_callcount \
  [--rootdir /home/user/Yonghoon-DEM-DFT/bms-balancing] \
  --c4a-mode collect \
  --c4a-allow evidence/reil_c4a_impl_20261208/b0/ALLOW_COLLECT_A.json \
  --c4a-allow-sha256 2433a8cd19d2b31a6b730b2089f81f3b9d1e4ce6cd31d3088333a8a0a5a5bc41 \
  --c4a-table evidence/reil_c4a_impl_20261208/b0/ALLOW_A_TABLE.json \
  --c4a-table-sha256 dd58887ffcf2b434398a9edcc58ee54629e75027b3f53db20b9dd8ccadbf6e76 \
  --c4a-calls evidence/reil_c4a_impl_20261208/b1/calls          # must not exist yet
  tests/test_c4a_callcount.py <the 11 regression files> tests/test_reil_c4a.py

# b2
env PYTHONPATH=$SP/reil_env18/pytest_t PYTHONDONTWRITEBYTECODE=1 \
  $SP/reil_env18/venv/bin/python -B -m pytest -rA -p no:cacheprovider -p tests.c4a_callcount \
  [--rootdir /home/user/Yonghoon-DEM-DFT/bms-balancing] \
  --c4a-mode run --c4a-allow evidence/reil_c4a_impl_20261208/b1/calls/ALLOW_A.json \
  --c4a-allow-sha256 <B1_RECORD_A.result_table.sha256> \
  --c4a-calls evidence/reil_c4a_impl_20261208/b2/calls          # must not exist yet; no -x / --maxfail / --tb=no
  tests/test_c4a_callcount.py tests/test_reil_c4a.py            # or the 133 NODEIDS_A lines, same order, quoted
```
