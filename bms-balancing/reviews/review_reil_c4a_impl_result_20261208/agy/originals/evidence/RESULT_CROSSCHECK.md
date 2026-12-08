# AGY Independent Static & Record Crosscheck Summary — `REIL-C4A-IMPL-RESULT`

- **Target branch / commit:** `claude/14-gate-code-review-9qkx05` @ `ede0168ec15e74263f500a6406f3073be8eda32d`
- **Ancestors verified:** `b0` bootstrap commit `204caeab6e90cbad725b881940b5ca32cf92be31` · `IMPL_FINAL` commit `1896b424de586135c2771c23a5721f9c5c3857dc`
- **Evidence tree:** `bms-balancing/evidence/reil_c4a_impl_20261208` — git tree SHA-1 `2f6ba6d9e961098d977eb5fe53005caac1f001ff` (244 files · 3,158,369 B; `-text` preserved in `bms-balancing/.gitattributes:319`)
- **Method & Boundary:** Read-only archive export from isolated bare mirror (`/tmp/agy_ro_ede0168e.git`; local working trees untouched) + fresh stdlib-only Python (`bytes`, `json`, `ast`, `hashlib`, `re`, `pathlib`) verification. **Zero** execution or import of any supplied repository/evidence script, test, plugin, gate, or draft (`NOT_RUN`).
- **Crosscheck mismatches:** **`0`**

## 1. Repository Preservation & `b0` → `c` → `d` Byte Integrity (`원자료 대조`)
- `b0/BOOTSTRAP_A.json` (`a0512f56…`): 14 frozen files (tests, callcount plugin, `reil_c4a_env_gate.py`, request v4, etc.) **byte-identical** between `b0` (`204caea`) and target `ede0168e`.
- 6 implementation skeletons at `204caea` match `BOOTSTRAP_A.json` and `c/IMPL_FINAL.json` `b0_sha256` (including `scripts/reil_c4_h.py` b0 = 69,234 B, `fa4c1277…`).
- 6 finalized implementation files at `ede0168e` match `c/IMPL_FINAL.json` (`0c315fe8…`, commit `1896b42`), `c/run.json` `impl_files`, `d/sources/SOURCES_A.json`, and `d/sources/SOURCES_A_FRAME.json` with **0 byte differences**:
  - `scripts/reil_c4a_run.py` — 137,867 B · `90319a15ad36d1ea90f884d23b6d06a6e4cc024f3a1cf0e9e35039e9a0851d4d`
  - `scripts/reil_c4_h.py` — 72,864 B · `7c614cd1a5d2e8e1720339385b63f235c4fa328a7b25a53e094c689a82e9209a`
  - `scripts/reil_c4a_launch.py` — 74,614 B · `69f996ae81fb1f469e1f7e1739e7a5f6f298f7c3f3ec62bb6cdd46a95c5c442d`
  - `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt` — 42,583 B · `609dbc4683e05dcdaae1fa48dc34443a492e16d44c558699d4cfe8f5f6405b4c`
  - `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` — 46,813 B · `7ba6551e58ca0e8a29a8388bf939fe9e1972b1ef2733fad7f0d9ea4f57841564`
  - `docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt` — 11,793 B · `bfe8c3f3448c029bd02293a8f01388a5861c13b8145d432b3de8793ef1dfc2cd`
- Sealed lists:
  - `d/sources/SOURCES_A.json`: 1,351 B · `a2f7169e5b3eb789d20b8b9878bd776826d87f83fa1b45c512f70ce3d3c5953e` (7 files; all 7 disk SHAs verified)
  - `d/sources/SOURCES_A_FRAME.json`: 1,070 B · `bf873b2d158de2fa224fe4b06bb9734ae54ea16c42db027e5e02999082404278` (4 files; all 4 disk SHAs verified)
- Zero protected-path edits (`evidence/reil_c4e1_20261106/`, `reil_c6_rebuild_20261124/`, `reil_c4_arrays_20261013/`, `scripts/reil_c4_{hb,monitor,e3a}.py`, `scripts/reil_c5_pilot.py`, `scripts/reil_p0.py`, `tests/*` unchanged from `b0`).
- All 37 SHA-256 prefixes cited in `docs/REIL_C4A_IMPL_RESULT_20261208.md` (`193a4cba…`, 20,799 B) matched actual files / records 37/37.

## 2. v4 §7 d SHA Chain & Stage `b1` / `b2` / `c` / `d` Ledger Crosscheck (`원자료 대조`)
- **v4 §7 d SHA chain (14 checkpoints, 0 mismatches):**
  - `ALLOW_A_TABLE.json` = `BOOTSTRAP_A` ⑤ = `B1_RECORD_A` input = `ALLOW_A.source_table` = `dd58887ffcf2b434398a9edcc58ee54629e75027b3f53db20b9dd8ccadbf6e76`
  - `ALLOW_COLLECT_A.json` = `BOOTSTRAP_A` ⑦ = `B1_RECORD_A` input = `ALLOW_A.source_collect` = `2433a8cd19d2b31a6b730b2089f81f3b9d1e4ce6cd31d3088333a8a0a5a5bc41`
  - `NODEIDS_A.txt` (352 lines) = recomputed = `B1_RECORD_A` = `ALLOW_A.nodeids_sha256` = `fe85bd735f209a9ab4c4c645e0f9258c8941aee4d58f5488ca88c7df64097378`
  - `ALLOW_A.json` = `B1_RECORD_A` result = `CALLS_COLLECT_A` result = `b2/run.json` arg = `CALLS_RED_A` head = `c/run.json` arg = `CALLS_GREEN_A` head = `END_RECORD_A` chain = `414750f00fa600b13ad705849cc111463330f56597713486928e3e6699a95178`
  - Plugin SHA across `COLLECT` / `RED` / `GREEN` = `d89160914b03fd4db6f875cba38253cc60495ab75c1d6669dc8dd5efa290c90a` (`tests/c4a_callcount.py`).
- **`b1` (COLLECT):** `rc=0`, `4.356 s`, 352 items, 0 buckets/ledgers, 0 blocks, `collect.errors=[]`, `collect.skips=["tests/test_reil_c4e1_runner.py"]`, `stderr.log` single `C4A_CALLCOUNT {"stage": "COLLECT", "ok": true, ...}` line.
- **`b2` (RED) & `try1` vs `try2` independent audit:**
  - `rc=1`, `61.505 s`, 133 items in exact filtered `NODEIDS_A` order, `91 failed, 42 passed in 60.47s`, `CALLS_RED_A` `ok=True`, 41/41 ledger SHAs & line counts verified, 0 blocks, 0 `aseq` gaps.
  - Independent AST crosscheck against `b0` (`204caea`) 6 skeleton files + `b0/EXPECT_A.json`: 42/42 selfcheck (including all 21 parameterized `T16j` cases) `passed` with exact expected counts; 91/91 targets failed with `NotImplementedError` at the exact AST `qualname` + `raise NotImplementedError("...")` statement + stdout message and 0 calls (54 `run.py`, 23 `launch.py`, 6 `h.py`, 5 `JUDGE_v3`, 2 `OUTER_v3`, 1 `END_WRITER_v3`).
  - `judge_try1_fnmatch_bug.json` confirmed as a judge-script `fnmatch` bug (`[*]` literal character class missing 21 `T16j` nodeids); `judge_try2.json` (`0f95d45f…`) `ok=True`; `mutation_judge_try2.json` 16/16 killed (including M08 proving `try2` catches line-moved `co_name` spoofing that `try1` missed).
- **`c` (GREEN):**
  - `rc=0`, `timed_out=False`, `120.638 s`, `352 passed, 1 skipped in 118.51s`, `CALLS_GREEN_A` `ok=True`, 352/352 `passed` across `setup`/`call`/`teardown` with 0 `c4a` reasons, `collect.errors=[]`, `collect.skips=["tests/test_reil_c4e1_runner.py"]`.
  - 90/90 ledger files independently parsed: 100% SHA-256 & line-count match, 0 blocks, 0 `aseq` gaps, every bucket `reserved ≤ ALLOW_A`, `K7=0`, `alias_audit=[]`, `pre_configure_blocks=[]`, `stopped=None`, `not_run=[]`.
  - Reserved totals: `K1=17, K2=3, K3=388, K4=15, K5=28, K6=275, K7=0`. Exactly 1 unfinished reservation (`tests/test_c4a_callcount.py::test_t16c_a_sigkilled_child_reservation_without_an_end_counts_as_run`, `K1=1`, matching `EXPECT_A.json`).
  - `fix_outcome/c4a_green.nsga2_synthetic_outcome.json` (`1f259a52…`, 206 B): `n_eval=5000, termination="returned", error=None`.
  - `c/judge.json` (`a353454f…`) `ok=True`; `c/mutation_judge_c.json` (`3e65389d…`) 16/16 killed.
- **`d` (`END_RECORD_A.json` `48fe4e9a…`):** All 22 internal SHA-256 references verified against disk; `validity == {"valid": true, "reasons": []}`.

## 3. AST, Constant Parity, RES-IF1 Gates & Secret Scan (`원자료 대조`)
- **Zero remaining `NotImplementedError`** in all 6 implementation files (`notimpl_lines: []`).
- **Import graph:** `scripts/reil_c4a_run.py` imports `scripts.reil_c4a_launch` ONLY lazily inside `seal_sources_a()` (`reil_c4a_run.py:500`), never on the `run-a` execution path; `reil_c4a_launch.py` and the 3 v3 drafts are stdlib-only.
- **Cross-file constant parity (0 mismatches):**
  - `run.py` == `launch.py`: `SOURCES_A_RELPATHS` (7), `SOURCES_A_SCHEMA`, `LIMITS_A` (`rss_gap=5.0, disk_gap=15.0, disk_new=1 GiB, disk_free=5 GiB, rss=4 GiB, grace=20.0`), `TIMES_S`, `N_WORKERS=4`, `TICK_S=1.0`, `DISK_EVERY_S=5.0`, `APPROVAL_SCOPE`, `APPROVAL_KEYS`, `BINDING_KEYS`, `SEAL_MANIFEST_SHA256`, `IMPL_REQUEST`.
  - `launch.py` == `OUTER_v3` == `JUDGE_v3`: `FRAME_RELPATHS` (exact 4 files), `FRAME_SCHEMA`.
  - `JUDGE_v3` `RUN_FILES_A` (12) == `{STORE_A_NAME, SUPERVISOR_NAME, *RECORD_FILES_A}` in `run.py`.
  - `OUTER_v3` `SLICE_S_A (6,600)` × `JUDGE_v3` `MAX_CALLS["phase_a"] (5)` = `33,000 ≥ ALLOW_S["phase_a"] (28,800) + START_WAIT_S (60) = 28,860`.
  - `P0_RESULT_SHA256`, `SEAL_MANIFEST_SHA256` (`44e7900e…`), `C6_LOCK_SHA256` (`d550457a…`), `EXTRA_EXECUTED` (`reil_c6_profile.py` `408afc4b…`, `env_profile.py` `83b0d836…` matching lock header), `ARRAYS_MANIFEST_SHA256` (`861c33ac…`), 4 `.npy` direct matches against both old (`4f120948…`) and new (`44e7900e…`) C6 MANIFESTs, 8 `E3A_RUN_FILES` matching disk & `evidence/reil_c4e1_20261106/05_run.stdout.log`, and `reil_c4a_env_gate.py` 4 `PINS` (`s0`, `r09a`, `checker`, `manifest`) all verified 100%.
  - **A7 (`selfcheck_script_d`):** `tests/test_c4a_callcount.py` AST `SCRIPT_D` = 198 B, `ae276e0e910b25b5ee31345da55ccfb67c5440ade6d06638cfd2a1dcae4d67af` == `b0/ALLOW_A_TABLE.json` `programs.selfcheck_script_d`.
  - **v2 vs v3 AST comparison (`OUTER`, `JUDGE`, `END_WRITER`):** E-step helpers preserved; `phase_a` added cleanly without altering v2 E-step paths.
- **RES-IF1 gates (`env_gate/real_check_0.json`, `gates/{pre_b1,pre_b2,pre_c,post_d}.json`):**
  - `env_gate` selftest: `red_selftest` 0/43, `green_selftest` 45/45, `mutation_final` 32/32 caught (0 invalid, control ok).
  - All 5 gate records: `tool_sha256 == ad0e38d5…`, `/usr/bin/python3.11` with `isolated=1, dont_write_bytecode=true`, 8/8 checks `ok`, `hashed_rows_checked=7657`, `unlisted=(0, 0)`, `seal.files=11`.
  - Strictly monotonic UTC chronology: `pre_b1` (`07:09:53Z`) < `b1` (`07:10:43Z`) < `pre_b2` (`07:12:43Z`) < `b2` (`07:12:53Z`) < `pre_c` (`09:23:12Z`) < `c` (`09:23:48Z`) < `d_seal` (`09:29:18Z`) < `post_d` (`09:29:28Z`) on consistent boot `2026-12-08T07:07:45Z` (`uname -r 6.18.44-fc-v1362`).
  - `mpl_cache/run.json`: `rc=0`, `5.748 s`, `-I -B`, wrote only `SP/c4a_mplconfig_20261208/fontlist-v3.11.0.json` (73,482 B, `92b1f12d…`) prior to `pre_b1`.
- **Secret scan:** 250 files scanned (all 244 files in `evidence/reil_c4a_impl_20261208/` + 6 impl files), **0 secret hits**.
