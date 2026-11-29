# AGY Independent Review: MOOSE_SPLIT4750_L2_20261127

- **Review verdict**: **PASS** (`P1 = 0 · P2 = 0 · P3 = 2`)
- **Pre-registered disposition**: **Row 4 — `PREFIX_NOT_REPRODUCED`** (halted cleanly after Step 1 [`0.250 mm`, row 1] when `lid_0` and `lid_1` exceeded `1e-7 N/m`; `l2` effect at `4.625 mm` and `4.750 mm` is **UNDETERMINED**)
- **Separate status & scope**:
  - **Target 1 (`4.625 mm`, step 21, `18.5*dt`)**: **UNATTEMPTED**, unsaved, **UNDETERMINED**.
  - **Target 2 (`4.750 mm`, step 22, `19.0*dt`)**: **UNATTEMPTED**, unsaved, **UNDETERMINED**.
  - **Reference 2x2 tangential penalty model (`split4750` / `tangential_penalty32`)**: Last converged position remains **`4.500 mm` (`18/32` original steps, `floor_sum = 915.365920 N/m`)**; `4.625` and `4.750 mm` reactions remain **MISSING**.
  - **Original all-kinematic 2x2 model**: Remains `5/32` original steps (`1.250 mm`) + `1.375 mm` aux midpoint; `1.500 mm` missing.
  - **49-disk production**: Remains **ON HOLD**.

---

## 1. Blinding Protocol and Input Integrity

1. **Outer bundle (`AGY_MOOSE_SPLIT4750_L2_20261127.zip`)**:
   - Size: `6,281,780 B`
   - SHA-256: `104d76dacf252097eb3415f2f0e85f32a4a1eaf5db9eeedeeb5674c2da7b6196`
   - Outer `SHA256SUMS`: `8/8 OK, 0 BAD`
2. **Strict blind execution (before opening `originals/` or `compare_after/`)**:
   - Opened only `scope/split4750_l2_registration.md`, `REQUEST.txt`, and `blind_inputs.zip` (`2,147/2,147` internal `SHA256SUMS` OK: baseline `2,085`, observed `62`).
   - Executed independent C# 5.0 verifier (`code/verify_moose_split4750_l2.cs`, `ucrtbase.dll` `strtod` + `decimal` summation) strictly on `blind_inputs.zip` to generate 3 raw audit tables.
   - Pre-unblinding SHA-256 lock (`tables/blind_pre_compare_sha256.txt`, sealed `2026-11-27T07:25:13Z`):
     - `code/verify_moose_split4750_l2.cs`: `68ded0bb9ebbbb36e85c11f0ad403d98ff98dbb25c259fae35f00cf75d0cdf51`
     - `tables/blind_l2_deck_integrity.txt`: `371bbce75c077d508656fe6ba86aafe6d5ddab40f3383f40b234ce7f23a0e4ee`
     - `tables/blind_l2_mismatch_row1.txt`: `14240df0d50b1b004bf527c4170a7b455fa391b6de5e2258aee5e8106ca543dc`
     - `tables/blind_l2_log_disposition.txt`: `92315e6db962527ae322886ef0334b2f399e9f81bd1a68e8d9da3f826eefa93a`
3. **Post-unblinding raw TAR verification (hashes only; raw TARs excluded from this ZIP)**:
   - Reference TAR (`split4750_reference.tar.gz`, `3,023,455 B`): SHA-256 `169d718f8fccdc0026a1e8bd2762d3616e21536c2310ce8818745a747f32d03d` — `2,085/2,085` blind files byte-identical (`0` diffs; 4 non-blinded meta files in TAR).
   - Candidate TAR (`split4750_l2_observed.tar.gz`, `96,153 B`): SHA-256 `4d6e20660a0a61fdb718c7281b800af3bf386ac1322dbf546d8a585e8c0099f7` — `62/62` blind files byte-identical (`0` diffs; 4 non-blinded meta files in TAR: `input_check.txt`, `prior.csv`, `source.tar.gz`, `split4750_l2_result.json`).
   - `source.tar.gz` SHA-256 matches `77a17b5733e87fda273f7860a5598bd2b5884833104cfb5421f50340869d7db0`, **`prior.csv` is byte-identical to `baseline/mini.csv`**, and release pin is `4d40da3d56d90e9210c34588bc51be6bb70523fc`.

---

## 2. Independent Verification Summary

### (1) Single-Line Deck Diff, Fixed Parameters, Schedule, and 21 Guards
- `mini.msh` (`68,705 B`, `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f`) and `solver.sha256` (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`) are 100% identical.
- `mini.i` (`1,553` lines in both): **exactly 1 single line changed** — `L404: line_search = bt -> line_search = l2`. All 12 `[Contact]` pairs (`inside_1/3` `tangential_penalty`, `inside_2` `kinematic` + `smooth=0.1`, `mu=0.5`, `penalty=1e8`), materials, lid speed, `dtmin=0.49*dt`, tolerances, `time_sequence` (`23/23`, `max_err=0.0 s`, `22` intervals), and `21` guards (`SPLIT4750_PREFIX_MISMATCH_0..20`, `HARD`/`INFO`, tolerances `1e-14 s` [`21/21`], `1e-12 m` [`21/21`], `1e-7 N/m` [`252/252`]) are byte-for-byte identical.

### (2) Row Counts, Row 1 (`0.250 mm`) Exceedance Audit, and 9-Node Cross-Check
- **Counts**: Planned prefix comparison `21` rows (`252` forces) / `22` scheduled intervals (`23` times) | Attempted `1` step (Step 1) | Converged `1` step (Step 1) | Saved `2` rows (Row 0 initial + Row 1 `0.250 mm`) | Reproduced `1` row (Row 0 initial only, `12` forces, raw-line identical).
- **Row 1 (`0.250 mm`, `time = 0.0001252160762200471 s`, `lid_y = -0.00025 m`, `time` diff `0.0 s`, `lid_y` diff `0.0 m`) — judged strictly by absolute tolerance (`1e-7 N/m`)**:

| Contact Pair | Reference `bt` (N/m) | Candidate `l2` (N/m) | Signed Diff (`l2 - bt`, N/m) | Exceeds `1e-7`? | Explanatory Rel. Diff |
|---|---:|---:|---:|:---:|---:|
| **`lid_0`** (1st) | `2336.8460181818541` | `2336.8463377489938` | **`+0.000319567140`** | **YES** | `+0.0000137%` |
| **`lid_1`** | `2336.8460181734908` | `2336.8463377407820` | **`+0.000319567291`** | **YES** | `+0.0000137%` |
| Other 10 pairs | `0` | `0` | `0` | NO | — |

- Total exceeding items on Row 1: **`2/12`** (`lid_0`, `lid_1`; first by column order: `lid_0`).
- **Row 1 (`0001_0002`, iter `2`) 9-node raw CSV cross-check**: `0` malformed files; max `|mini.csv - 9-node sum| = 4.547474e-13 N/m` (exact decimal diff `4.0e-13 N/m`; `lid_0:n251`, `lid_1:n541` active `ms=2`).

### (3) Solver Log Event Ordering, Exit Codes, and Wall Time
- Baseline (`bt`) Step 1 printed `|R|`: `0:3.371263e+04`, `1:5.371808e+01`, `2:3.962924e-03`.
- Candidate (`l2`) Step 1 printed `|R|`: `0:3.371263e+04`, `1:5.371808e+01`, `2:2.967462e-03` (`rel_recon <= 8.74e-08`).
- Event order: `Solve Converged!` (line `5153`) -> `SPLIT4750_PREFIX_MISMATCH_1` (line `5158`, strictly **after** convergence). Zero Step 2+ attempts.
- Execution metadata: `CPU = 0`, wall time `2.0 s` (`07:15:42Z` to `07:15:44Z`, limit `300 s`), `RETRIES = 0`, `step_cuts = 0`, `SOLVER_RC = 0`, `READER_RC = 0`.

---

## 3. Findings (P1 / P2 / P3)

- **P1 (Critical / Blocking)**: `0`
- **P2 (Moderate / Methodological)**: `0`
- **P3 (Minor / Numerical & Design Notes)**: `2`
  - **P3-1 (Relative Newton tolerance `1e-6` ball vs. strict `1e-7 N/m` absolute guard)**: At Step 1 (`0.250 mm`), both `bt` (`|R| = 3.962924e-03`) and `l2` (`|R| = 2.967462e-03`) converged in 2 Newton updates inside `nl_rel_tol = 1e-6` (`~1e-7` relative residual), producing a `+1.37e-7` relative (`+3.1957e-4 N/m`) shift on `lid_0/1`. While physically consistent with the `1e-6` nonlinear tolerance, it violates the pre-registered `1e-7 N/m` absolute identity gate, so halting under Row 4 (`PREFIX_NOT_REPRODUCED`) is strictly faithful to registration. Testing `l2` specifically on `4.625/4.750 mm` would require either a checkpoint restart at `4.500 mm` or a pre-registered prefix tolerance aligned with `nl_rel_tol`.
  - **P3-2 (Saved 2 rows vs. reproduced 1 row)**: Because the `TIMESTEP_END` guard fires after Step 1 converges (`SOLVER_RC=0`, `READER_RC=0`), `mini.csv` saves `2` rows (`0`, `1`) while only Row `0` (initial, `12` forces) reproduces the reference; both `4.625` and `4.750 mm` remain unattempted and undetermined.
