# AGY Independent Review: MOOSE_BT_RECOVER4500_20261127

- **Review verdict**: **PASS** (`P1 = 0 · P2 = 0 · P3 = 2`)
- **Pre-registered disposition**: **Row 1 — `BT_RECOVERY_4P500_REPRODUCED`**
- **Scope & status separation**:
  - **Proved by this run**: Explicit MOOSE checkpoint save at `4.250 mm` (step `19`) and recovery replay of Step `20` (`4.500 mm`) under the same `bt` solver reproduces all `12` reactions within **`5.746188e-09 N/m`** (`<= 1e-7 N/m` registered tolerance), all **`108/108`** contact states, and all **`20/20`** active contact facets; verified `4.500 mm` checkpoint (`0020-*`, `6` files) is archived.
  - **Beyond `4.500 mm` & 49-disk scope**: Convergence scope remains **`4.500 mm` (`18/32` original steps)**; `4.625 mm` and alternative line searches (`bt` vs `l2` 1-step comparison from `4.500 mm`) are out of scope for this run and require separate GO; 49-disk production remains **ON HOLD**.

---

## 1. Blinding Protocol and Input Integrity

1. **Outer bundle (`AGY_MOOSE_BT_RECOVER4500_20261127.zip`)**:
   - Size: `15,279,870 B`
   - SHA-256: `badd730a196b9d10d3203c8a282ba0b96b06b1424728dc2d9e994fa2cc649eda`
   - Outer `SHA256SUMS`: `8/8 OK, 0 BAD`
2. **Strict blind execution (before opening `originals/` or `compare_after/`)**:
   - Opened only `scope/bt_recover4500_registration.md`, `REQUEST.txt`, and `blind_inputs.zip` (`3,871/3,871` internal `SHA256SUMS` OK: baseline `2,085`, observed `1,786`).
   - Executed independent C# 5.0 verifier (`code/verify_moose_bt_recover4500.cs`, `ucrtbase.dll` `strtod` + `decimal` summation) strictly on `blind_inputs.zip` to generate 3 raw audit tables.
   - Pre-unblinding SHA-256 lock (`tables/blind_pre_compare_sha256.txt`, sealed `2026-11-27T09:29:40Z`):
     - `code/verify_moose_bt_recover4500.cs`: `ba9f0e0a38feb0ca98fdb0303b460c46d91ed10eb00790e5487b0cf146a3018a`
     - `tables/blind_recover_decks_direct.txt`: `debfcb822c8e43b8d4ad3d55b5af1ad9c816abb3b89fa3959dc1516a9896f46e`
     - `tables/blind_recover_checkpoints_log.txt`: `efa0013362349fe6452b4a5f7309b12a8514dfdcfaaceb235983b54472a97285`
     - `tables/blind_recover_reactions_states.txt`: `92016d3b583b7e28298cf0b1e6483ef9d62cb353edc0b4ad09524b448aa331ce`
3. **Post-unblinding raw TAR verification (hashes only; raw TARs excluded from this ZIP)**:
   - Reference TAR (`split4750_reference.tar.gz`, `3,023,455 B`): SHA-256 `169d718f8fccdc0026a1e8bd2762d3616e21536c2310ce8818745a747f32d03d` — `2,085/2,085` blind files byte-identical (`0` diffs; 4 non-blinded meta files in TAR).
   - Observed TAR (`bt_recover4500_observed.tar.gz`, `4,669,313 B`): SHA-256 `ad2346ad7b88c98030d854e8483fffc146593d98e8732d54a215c144a568add3` — `1,786/1,786` blind files byte-identical (`0` diffs; non-blinded meta files in TAR verified: `source.tar.gz` SHA-256 `a9afedd4ff69bc5b6d5a34c7c687f3b776d97117df7749a195c0a3d89e5305f9`, `result.json`, release pin `2cad1528e6bbecd3e07077b2027464f9c404c0ee`).

---

## 2. Independent Verification Summary

### (1) Reference vs. Direct vs. Replay Identity and Continuous Run (`0..4.500 mm`)
- `mini.msh` (`68,705 B`, `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f`) and `solver.sha256` (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`) are 100% identical across reference, direct, and replay.
- `direct/mini.i == replay/mini.i` (byte-identical). Compared to `split4750` reference `mini.i`, all physics, contacts (`inside_1/3` `tangential_penalty`, `inside_2` `kinematic` + `smooth=0.1`, `mu=0.5`, `penalty=1e8`), materials, lid speed, `bt`, tolerances, and `21` guards (`SPLIT4750_PREFIX_MISMATCH_0..20`) are 100% preserved; ONLY the schedule was truncated to `20` steps / `21` times (`0..4.500 mm`, `max_err = 0.0 s`) and `[Outputs]/[saved_state]` (`type = Checkpoint`, `file_base = state`, `start_step = 19`, `end_step = 20`, `num_files = 2`, `padding = 4`, `execute_on = TIMESTEP_END`) was appended.
- `direct/mini.csv` vs. reference `mini.csv` (`21` rows, `252` reactions): **100% byte-identical** (`max_t = 0.0 s`, `max_y = 0.0 m`, `max_f = 0.0 N/m`); `observed/reference/mini.csv` also byte-identical.

### (2) Checkpoint Manifest, Byte Audit, Recovery Command, and Single-Step Replay
- **Checkpoint 19 (`4.250 mm`, `6` files)**: `6/6` manifest SHA-256 hashes verified in `direct/state_cp/`, `6/6` verified in `replay/input_cp/`, `6/6` byte-identical between source and replay input; `replay/input_cp/` contains ONLY those 6 files (`contains_0020 = False`).
- **Checkpoint 20 (`4.500 mm`, `6` files)**: `6/6` manifest SHA-256 hashes verified in `direct/state_cp/`.
- **Explicit recovery verification**:
  - `replay/command.json`: explicitly passes `--recover input_cp/0019` under `taskset -c 0` and `300s` timeout.
  - `replay/solver.log`: confirms `Using input_cp/0019 for recovery.` and solves **ONLY Step `20`** (`time = 0.00225389`, `dt = 0.000125216`, `9` Newton updates `0..9`, final `|R| = 1.216602e-06` [direct `1.213827e-06`], `rel_recon = 9.59e-08`, `Solve Converged!`, `0` guard triggers, `0` step cuts).
  - `replay/trace/`: `171` files (`contact.csv` + `170` Step 20 files, `0` non-Step-20 trace files).
  - `replay/mini.csv` (`21` rows): rows `0..19` (`0..4.250 mm`) are `20/20` raw-line identical to `direct/mini.csv` (inherited cumulative prefix); row `20` (`4.500 mm`) is freshly solved by recovery (`raw_line_identical = False`).
  - Combined wall time: `18.0 s` (`09:03:49Z` to `09:04:07Z`, limit `300 s/invocation`), `RETRIES = 0`, `COMMAND_RC = 0`.

### (3) Endpoint `4.500 mm` 12-Reaction Diff, 108-Slot Contact Audit, and 9-Node Sums
- `time` diff = `0.0 s` (`<= 1e-14 s`), `lid_y` diff = `0.0 m` (`<= 1e-12 m`).
- **12 reactions direct vs. replay (`tol = 1e-7 N/m`)**:
  - Maximum absolute difference: **`5.746188e-09 N/m`** at **`inside_3`** (`9309.182916878115 -> 9309.182916872369`, signed `-5.746188e-09 N/m`); `0/12` exceed `1e-7 N/m`.
  - Floor sum (`floor_0 + floor_1`): direct **`915.3659203777762 N/m`**, replay **`915.3659203779835 N/m`** (diff `2.072511e-10 N/m`; both `915.365920 N/m`).
- **12 pairs x 9 nodes (`108` slots) ID, state, and active facet comparison**:
  - Ref vs. Direct Step 19 (`0019_0003`): `108/108` IDs, `108/108` states, `16/16` active elem/side (`0` open-node diffs).
  - Ref vs. Direct Step 20 (`0020_0009`): `108/108` IDs, `108/108` states, `20/20` active elem/side (`0` open-node diffs).
  - Direct vs. Replay Step 20 (`0020_0009`): `108/108` IDs, `108/108` states, `20/20` active elem/side (`0` open-node diffs).
- **9-node raw CSV normal force sum cross-checks**:
  - Direct Step 19 (`0019_0003`): `max_diff = 3.637979e-12 N/m` (`dec 5.0e-12`).
  - Direct Step 20 (`0020_0009`): `max_diff = 1.818989e-12 N/m` (`dec 2.3e-12`).
  - Replay Step 20 (`0020_0009`): `max_diff = 3.637979e-12 N/m` (`dec 4.8e-12`).

---

## 3. Findings (P1 / P2 / P3)

- **P1 (Critical / Blocking)**: `0`
- **P2 (Moderate / Methodological)**: `0`
- **P3 (Minor / Methodological & Scope Notes)**: `2`
  - **P3-1 (Sub-1e-8 N/m recovery perturbation confirms necessity of paired `bt` control in follow-up)**: Although direct and recovered Step 20 converge in identical 9 Newton updates with `108/108` contact states and `20/20` active facets matching, checkpoint serialization/recovery introduces a `5.75e-09 N/m` max force difference (`|R| = 1.216602e-06` vs `1.213827e-06`, also reflected in `replay/state_cp/0020-restart-0.rd`). Running a paired `bt` recovery baseline alongside `l2` from the same `4.500 mm` checkpoint (as proposed in `compare_after/report.md`) is therefore essential to separate recovery effects from line-search effects.
  - **P3-2 (Inherited cumulative prefix vs. newly solved Step 20 and scope boundary)**: Rows `0..19` (`0..4.250 mm`) of `replay/mini.csv` are inherited verbatim from the cumulative CSV, whereas Step 20 (`4.500 mm`) is genuinely solved fresh (`170/170` step trace files are `0020_*`). This review validates `4.500 mm` checkpoint recovery only; `4.625 mm+` convergence (`18/32` unchanged) and 49-disk production remain separate decisions.
