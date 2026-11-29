# AGY Independent Review: MOOSE_TANGENTIAL_PENALTY32_20261127

- **Review verdict**: **PASS** (`P1 = 0 · P2 = 0 · P3 = 2`)
- **Overall status**: **`TECHNICAL_INCOMPLETE`** (Pre-registered disposition table Row 2: prefix reproduced, later non-convergence)
- **Separate verdicts (2x2 tangential penalty candidate only)**:
  - **8.000 mm (32 original steps) completion**: **NO** (`18/32` original steps converged; `20/34` total intervals incl. 2 auxiliary midpoints `0.875`, `1.375 mm`).
  - **3 contact groups positive reactions (lid / inside / floor)**: **YES (all 3 observed)** within the saved original positions through `4.500 mm` (lid from `0.250 mm`, inside from `1.000 mm`, floor from `3.750 mm`).
  - **Last converged position**: **`4.500 mm`** (original step `18/32`, calculation step `20/34`, `time = 0.002253889371960847 s`, `floor_sum = 915.3659203777762 N/m`).
  - **Failure / abort**: **FAILED & ABORTED** at **`4.750 mm`** (original step `19`, calculation step `21`, `DIVERGED_MAX_IT` at `30` iterations, final `|R| = 8.609917e+02`, converged reaction row **ABSENT**, `SOLVER_RC = 1`, `READER_RC = 2`).
  - **Attribution & 49-disk scope**: Strictly attributed to the 2x2 tangential penalty candidate (`inside_1`, `inside_3` `formulation = tangential_penalty`, Coulomb `mu = 0.5`, `penalty = 1e8`). Original kinematic model remains `5/32` (`+1.375 mm` aux, `1.500 mm` missing); 49-disk production remains **ON HOLD**.

---

## 1. Blinding Protocol and Input Integrity

1. **Outer bundle (`AGY_MOOSE_TANGENTIAL_PENALTY32_20261127.zip`)**:
   - Size: `7,527,463 B`
   - SHA-256: `b0b3d12b0510271215ed2d9a55cc8684c0437c2c39a248002fd56857b8b51c5e`
   - Outer `SHA256SUMS`: `8/8 OK, 0 BAD`
2. **Strict blind execution (before opening `originals/` or `compare_after/`)**:
   - Opened only `scope/tangential_penalty32_registration.md`, `REQUEST.txt`, and `blind_inputs.zip` (`2,691/2,691` internal `SHA256SUMS` OK: baseline `606`, observed `2,085`).
   - Executed independent C# 5.0 verifier (`code/verify_moose_tangential_penalty32.cs`, `ucrtbase.dll` `strtod` + `decimal` summation) strictly on `blind_inputs.zip` to generate 3 raw audit tables.
   - Pre-unblinding SHA-256 lock (`tables/blind_pre_compare_sha256.txt`, sealed `2026-11-27T05:41:59Z`):
     - `code/verify_moose_tangential_penalty32.cs`: `b61174ecde370b94693b4432faa51e3b0d161e0aabf549c88fc5bceeb3c88e9c`
     - `tables/blind_tp32_deck_prefix.txt`: `3fc767f62f4d01882ab34476ddc0c3b269aacb95f750b2f09f39f62b471d2990`
     - `tables/blind_tp32_floor_and_nodes.txt`: `b764eafa2f24d23a04709a94a5794bc8777684b11bbb6e2e775a5dee876e7c91`
     - `tables/blind_tp32_failure_disposition.txt`: `90dd0972d55604dcbd1d1f62312dd58eb287abd15b29f31cf8cfb46ac73e24a8`
3. **Post-unblinding raw TAR verification (hashes only; raw TARs excluded from this ZIP)**:
   - Baseline TAR (`tangential_penalty_reference.tar.gz`, `728,521 B`): SHA-256 `fe19d0574d7e14162c01aea06929a2f292c09f3014156b43f240fbde49f4c877` — `606/606` blind files byte-identical (`0` diffs; 4 non-blinded meta files in TAR: `input_check.txt`, `prior.csv`, `source.tar.gz`, `tangential_penalty_result.json`).
   - Candidate TAR (`tangential_penalty32_observed.tar.gz`, `3,012,050 B`): SHA-256 `efe8cf9b41e917b04d97b616d22fdf903c41b85ed28fb1936dd0851e5999aa36` — `2,085/2,085` blind files byte-identical (`0` diffs; 4 non-blinded meta files in TAR: `input_check.txt`, `prior.csv`, `source.tar.gz`, `tangential_penalty32_result.json`).
   - `source.tar.gz` SHA-256 matches `48a26bbb14585e62f9d3da7ede853d77a06bcbc0d66f66050237d491d1925a91`, `prior.csv` is byte-identical to `baseline/mini.csv`, and release pin is `22fff4df78c244c992a2ab200bea4564d2de7ee4`.

---

## 2. Independent Verification Summary

### (1) Deck Preservation, Schedule, Guards, and `0..1.500 mm` Prefix
- **Mesh, solver, and physics core**:
  - `mini.msh` (`68,705 B`, `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f`) and `solver.sha256` (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`) are 100% identical to baseline.
  - All 12 `[Contact]` blocks (including `inside_1`, `inside_3` `formulation = tangential_penalty`, `model = coulomb`, `mu = 0.5`, `penalty = 1e8`), materials, lid speed, `dtmin = 0.49*dt`, `line_search = bt`, `nl_rel_tol = 1e-6`, `nl_abs_tol = 2e-7`, `nl_max_its = 30`, `abort_on_solve_fail = true`, and outputs are 100% identical to baseline.
  - Schedule extended cleanly to 34 intervals / 35 times (`[0, 1, 2, 3, 3.5, 4, 5, 5.5, 6, 7, ..., 32] * dt`, `max_err = 0.0 s`, `end_time = 32.0*dt = 0.0040069144390415066 s`, `num_steps = 34`); 9 prefix guards `TP32_PREFIX_MISMATCH_0..8` (`fail_mode = HARD`, `error_level = INFO`, `0` triggers).
- **Prefix `0..1.500 mm` comparison (separated by artifact type)**:
  - `mini.csv` (9 rows, 108 reaction values): header + `9/9` rows raw-line identical (`max_t = 0.0 s`, `max_y = 0.0 m`, `max_f = 0.0 N/m`).
  - Common individual trace CSVs (`Steps 1..8` + 4 topology CSVs): `599/599` byte-identical (`0` byte diffs, `0` numeric diffs).
  - Cumulative trace CSV (`trace/contact.csv`): grew from `36` lines (header + `35` data rows) to `123` lines (header + `122` data rows); leading `36/36` lines exact (`max_abs_diff = 0.0`).
  - `solver.log` printed `|R|` (`Steps 1..8`): `35/35` exact string matches.

### (2) Original vs. Auxiliary Counts, First Positive Floor Discovery, and 9-Node Cross-Check
- **Counts (Total | Original | Auxiliary)**:
  - Scheduled intervals: `34` (`32` original | `2` auxiliary at `0.875`, `1.375 mm`); scheduled times: `35` (`33` | `2`).
  - Attempted intervals: `21` (`19` | `2`); converged intervals: `20` (`18` | `2`); failed intervals: `1` (orig step 19 / calc step 21).
  - Saved `mini.csv` rows: `21` (`19` original [initial + 18] | `2` auxiliary [rows 4, 7]).
  - Execution log: `CPU = 0`, wall time `25.0 s` (`05:33:33Z` to `05:33:58Z`, limit `1,800 s`), `RETRIES = 0`, `step_cuts = 0`, `log_row_consistent = True`.
- **Key Original Positions (no onset interpolation between `3.500` and `3.750 mm`; 2D unit thickness N/m)**:

| Original Step (Calc Step) | Time (s) | Lid Displacement (mm) | `floor_0` (N/m) | `floor_1` (N/m) | `floor` Sum (N/m) | Max `\|mini.csv - 9-node\|` (N/m) | Note |
|---:|---:|---:|---:|---:|---:|---:|---|
| 14 (16, iter 3) | `0.001753025067080659` | `3.500` | `0` | `0` | `0` | `3.637979e-12` | Last original row with floor `0` (lid `33,008.93`, inside `8,764.68`) |
| 15 (17, iter 2) | `0.001878241143300706` | `3.750` | `61.42087844940923` | `63.68117808517002` | `125.10205653457925` | `5.456968e-12` | **First positive floor row** (`floor_0:n138`, `floor_1:n428`, `ms=2`) |
| 18 (20, iter 9) | `0.002253889371960847` | `4.500` | `454.3945549011744` | `460.9713654766018` | `915.3659203777762` | `1.818989e-12` | **Last converged row** (lid `24,017.25`, inside `21,488.05`) |
| 19 (21, iter 30) | `0.00237911` (target) | `4.750` | `MISSING` | `MISSING` | `MISSING` | `N/A` | **`DIVERGED_MAX_IT`** (`\|R\|=8.609917e+02`, no saved row) |

- **Global 9-node audit across ALL 20 converged steps (`240` node CSVs, 9 unique nodes each)**:
  - `0` malformed files; global max `|mini.csv - 9-node sum| = 5.456968e-12 N/m` (at step 9 `lid_0` and step 17 `lid_1`, well below `1e-7 N/m`).

---

## 3. Findings (P1 / P2 / P3)

- **P1 (Critical / Blocking)**: `0`
- **P2 (Moderate / Methodological)**: `0`
- **P3 (Minor / Scope & Diagnostic Notes)**: `2`
  - **P3-1 (Unmeasured onset interval and strict candidate attribution)**: Exact floor contact onset between `3.500 mm` (floor `0`) and `3.750 mm` (floor `125.102057 N/m`) is unmeasured (no interpolation, matching `compare_after/report.md`). All positive contact-group observations and `4.500 mm` reactions belong exclusively to the 2x2 tangential penalty candidate (`inside_1/3`, `mu = 0.5`, `penalty = 1e8`), not to the original kinematic implementation or the held 49-disk model.
  - **P3-2 (Residual stagnation without facet alternation at `4.750 mm`)**: At failed calc step 21 (`4.750 mm`), printed `|R|` stagnated completely at `8.609917e+02` across the final 6 iterations (`25..30`) with `0` nodes changing contact state (`ms`) or target facet (`el/side`) over iterations `27..30`. This contrasts with the earlier facet-alternation failures at `1.000/1.500 mm` and provides a clear starting point for offline DOF-residual inspection of saved `4.500 mm` vs. `4.750 mm` data.
