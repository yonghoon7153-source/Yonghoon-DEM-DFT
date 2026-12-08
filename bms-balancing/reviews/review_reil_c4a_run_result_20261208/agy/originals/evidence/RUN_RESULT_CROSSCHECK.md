# AGY Independent Forensic Crosscheck — `REIL-C4A-RUN-RESULT` (`e17047d25d3ea77b15cce80c16c2f4da5e304815`)

- **Method:** Read-only `git archive` & `git log`/`diff`/`ls-tree`/`show` from local `/home/yonghoon71/Yonghoon-BMS/.git` (zero `git fetch`/`clone`/network, zero repo edits), analyzed by standalone stdlib-only scripts (`agy_crosscheck_run_result.py`, `agy_deep_audit_run.py`).
- **Strict Boundary:** ZERO execution or import of any supplied repository/evidence/run_tools script, command, or test.

## 1. Commit Chain, Immutability & Evidence Tree Parity (`Q1`, `Q3`)
- Target commit: `e17047d25d3ea77b15cce80c16c2f4da5e304815` (11 commits after `d911240a4ad7f973838e96f4e94a12731c15a355`).
- Sealed code/test/seal/prior-evidence diff (`ede0168e..e17047d2`): **0 files changed** (`evidence/reil_c4a_impl_20261208/` tree `2f6ba6d9e961098d77eb5fe53005caac1f001ff` unchanged).
- Ledger immutability `a → r` (`12653e62..cd650f08`): **0 changes** to `docs/REIL_PREREQUISITES_STATUS_20261004.md`.
- `evidence/reil_c4a_20261208/`: **50 files**, **45,874,976 B**, git tree `a0e845ce621397e4a1073fa90a7c117325673942` identical at `cd650f08` and `e17047d2`, **50/50** git blob SHA-1s independently recomputed and matched.
- Evidence commits:
  - `b` (`8e6d1d074b60b5a25115663918e00f51424bfb78`): **14 files**, **117,683 B** (matches `list_b.txt` & §168)
  - `c` (`257ef74ee8d9e53d1f2bdd52b4173d39fac63526`): **29 files**, **45,726,537 B** (matches `list_c.txt` & §168)
  - `g` (`71f23dcc7b64522ef4663c43955ceed01a2bcf06`): **5 files**, **28,380 B** (matches `list_g.txt`)
  - `r` (`cd650f08f65f05986575fa2e9f4685a9c6fe141a`): **2 files**, **2,376 B** (`08_g3_return_1.txt`, `09_postrun.json`)
- Max single file: `run/STORE_A.json` (**13,224,168 B** < 50 MiB); max commit: `c` (**45,726,537 B** < 100 MiB).
- `.gitattributes`: both `evidence/reil_c4a_20261208/** -text` (commit `12653e62`) and `evidence/reil_c4a_run_tools_20261208/** -text` (commit `de4f7c76`) added BEFORE bytes.

## 2. SHA Chains, Restoration (`r4`–`r12`), Gates (`b9`, `g0`), Judge (57) & `h1` (`Q2`, `Q3`, `Q4`)
- `00_start.txt` (15 lines, 12 SHA-256 lines): **12/12 matched** against disk bytes & `v2 §1-1` (including `a`-commit ledger `15c698c9f79cc04b34b8dc496b92e48f38e3971875524c9c3d30af46cfdaef31`). `00_{outer,judge,end_writer}.py` match the 3 v3 FRAME drafts byte-for-byte.
- `06_end.json` SHAs, `END_RECORD.json.records_before_end.files` (10), `07_phase_a.stdout.log` (11), and all `outer`/`watch`/`STORE_A` cross-links: **0 mismatches**.
- `02_restore/02_git.txt`: `r5`–`r9` all `rc=0`; `REIL_C4A_GIT_PRECHECK` before `r7` reports `ok=true`, `problems=[]`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_COUNT=1` (`http.proxyAuthMethod=basic`), exact 6 local + 1 command config entries, and exact fixed `REIL-UConn` URL. `02_blobs.json`, `02_data.json`, and `02_data_launch.json` all `ok=true` matching pinned `LFP_Data.xlsx` (`10,841,377 B`, `fd50e095…`) and `util_LFP.py` (`33,754 B`, `3c19e45e…`).
- `b9` (`02_gate.json`) & `g0` (`08_gate_post.json`): both `ok=true`, **8/8** checks passed, `tool_sha256 = ad0e38d5…`, `rc = "0\n"`, `stderr = 0 B`.
- `07_phase_a.judge.json`: `verdict="MATCH"`, `execution_validity=true`, **57/57** ok, `failed=[]`; independent `check5` sum = **45,810,846 B** (exact match to `b_bytes + c_bytes - judge.json`).
- Timing chain (all ordered): `T_a 1796734170 <= launch_epoch 1796734354 <= S0 1796734354.283 <= launcher_exit 1796735398.297 <= end_snapshot 1796735398.297 <= watch_observed 1796735401.993 <= deadline 1796763154.283 <= T_end - R 1796768370`; `g3 return_epoch 1796735624 <= T_end 1796770170` (`T_a -> g3 = 1,454 s <= 36,000 s`).
- `h1` (`09_postrun.json`) independently recomputed from `ledger_at_a_12653e6.md`: `section_text(§167) = 995faa4590fbfccde3afc5b2703f7e9cc5fa3b7fd08fdf3663d3cec607f13d54` matches all 5 locations (`a`-commit slice, `HEADER.approval.section_sha256`, `IDENTITY.section_sha256` both keys present, `precheck.approval.section_sha256`, `judge.now`); `upper_bound_s = 15.728501 s` (`<= 300 s`, `basis="upper_bound"`), `diff_s = 0.876185 s`, `order_ok=true`, `ok=true`. Appending §168 added exact `\n` to §167 in the current ledger (`sec167_cur == sec167_a + b"\n"`).

## 3. Deep `run/` Experiment, 7,040-Row, `stderr.log` & Security Audit (`Q5`, `Q6`, `RUN-N1`, `RUN-N3`)
- `ROWS_A.json` (7,040 rows across 55 units, exact 128 rows/unit) == exact Python value equality with `STORE_A.json["phase_a"]` (55 units, 7,040 rows); **0 `NaN`/`Infinity`** tokens.
- `NOT_RUN:ENDPOINT_GATE`: exact **22 units** (`J_Vs|A0|0..10`, `J_Vs|A1|0..10`, 2,816 runs), confirmed against `HEADER.json["gates"]` (`accepted=false` for all 11 cells `0..10`).
- **Row termination breakdown (`RUN-N1`):**
  - `J_D|A0` (11 units): 1,408 `converged` (`valid`) / 0 `solver_error`
  - `J_V|A0` (11 units): 1,408 `converged` (`valid`) / 0 `solver_error`
  - `rho|A0` (11 units): 1,408 `converged` (`valid`) / 0 `solver_error`
  - `J_V|A1` (11 units): **458 `converged`** (`valid`, 40–42/unit) / **950 `solver_error`** (`invalid:SOLVER_ERROR`, 86–88/unit)
  - `J_V|A2` (11 units): **459 `converged`** (`valid`, 40–42/unit) / **949 `solver_error`** (`invalid:SOLVER_ERROR`, 86–88/unit)
  - All 1,899 `solver_error` rows are `util_LFP.py:184–185` (`_reshape_yi ValueError: cannot reshape array of size 0 into shape (0,newaxis)`), valid `COMPLETED` rows under `reil_c4_h.py:1095–1105` & `reil_c4a_run.py:143,1373,1548`.
- `ROW_INTEGRITY_A.json`: `ok=true`, 55/55 units `integrity_ok=true`, `structural=[]`. `STORE_A.json` events: 55/55 handoff units end with `phase_a_complete` (0 `phase_a_incomplete`).
- `SUPERVISOR_A.jsonl`: 12/12 waves `supervise_called=true`, `owned_alive_after=0`, `drain_ok=true`, `post_checks=[]`, 55/55 `p4_ok=true` and `p5="WITHIN_900"`.
- Measured interval `t_rec0 - t_run0 = 1556.971792 - 532.013733 = 1,024.958 s` (`1,024.96 s`), `prep_exceeded=false`, `IDENTITY.changed=[]`, `RULE_A` 0 stops, `RESOURCES` peak RSS `1,267,982,336 B` (< 4 GiB), max `disk_new` `13,847,158 B` (< 1 GiB), min `disk_free` `24,968,871,936 B` (> 5 GiB).
- `07_phase_a.stderr.log` (**9,526,048 B**, **72,128 lines**): 100% `numpy.gradient` `RuntimeWarning` pairs (`15,456` divide-by-zero + `15,456` invalid-divide + `5,152` invalid-add = `36,064` warnings + `36,064` source lines = `72,128` lines; **0 tracebacks/other lines**).
- `evidence/reil_c4a_run_tools_20261208/`: all 6 cited SHAs match §168/§169 (`expand.py` copy `79dbc912…`, `build_ledger167.py` `3ba01830…`, `build_ledger168.py` `ca216582…`, `list_b/c/g`), and `build_ledger168.py` `SEC` string matches ledger §168 verbatim.
- Security hygiene scan across **60 files** (50 evidence + 8 `run_tools` + ledger + v2): **0 secret/URL-account hits**, **0 raw-data SHA hits**, **0 disallowed `.xlsx`/`.py` files** in `<E>`.
