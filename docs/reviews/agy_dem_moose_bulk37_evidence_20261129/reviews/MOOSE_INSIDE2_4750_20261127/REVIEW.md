# AGY Independent Review: MOOSE_INSIDE2_4750_20261127

- **Review verdict**: **PASS** (`P1 = 0 · P2 = 0 · P3 = 2`)
- **Pre-registered disposition**: **Row 2 — `PREFIX_NOT_REPRODUCED` (Different Loading History)**, halted cleanly after Step 5 (`1.000 mm`, row 5) before attempting Steps `6..21` (`4.750 mm` **UNATTEMPTED**)
- **Separate physical status & scope**:
  - **Candidate (`inside_2` `tangential_penalty`, `mu = 0.5`, `penalty = 1e8`, `smooth = 0.1`)**: Classified as a **different loading history** starting at `1.000 mm` (`inside_2` `+0.761330 N/m`, `5/12` reactions exceed `1e-7 N/m`); `4.750 mm` convergence and reactions are **UNMEASURED / UNATTEMPTED**.
  - **Reference 2x2 candidate (`tangential_penalty32`: `inside_1/3` `tangential_penalty`, `inside_2` `kinematic`)**: Last converged position remains **`4.500 mm` (`18/32` original steps)**; `4.750 mm` reactions remain **MISSING**.
  - **Original all-kinematic 2x2 model**: Remains `5/32` original steps (`1.250 mm`) + `1.375 mm` auxiliary midpoint; `1.500 mm` missing.
  - **49-disk production**: Remains **ON HOLD**.

---

## 1. Blinding Protocol and Input Integrity

1. **Outer bundle (`AGY_MOOSE_INSIDE2_4750_20261127.zip`)**:
   - Size: `6,805,387 B`
   - SHA-256: `10188a9653a019579b19be47e517582e68321031108b1f6269cafcde55116d85`
   - Outer `SHA256SUMS`: `8/8 OK, 0 BAD`
2. **Strict blind execution (before opening `originals/` or `compare_after/`)**:
   - Opened only `scope/inside2_4750_registration.md`, `REQUEST.txt`, and `blind_inputs.zip` (`2,402/2,402` internal `SHA256SUMS` OK: baseline `2,085`, observed `317`).
   - Executed independent C# 5.0 verifier (`code/verify_moose_inside2_4750.cs`, `ucrtbase.dll` `strtod` + `decimal` summation) strictly on `blind_inputs.zip` to generate 3 raw audit tables.
   - Pre-unblinding SHA-256 lock (`tables/blind_pre_compare_sha256.txt`, sealed `2026-11-27T06:11:46Z`):
     - `code/verify_moose_inside2_4750.cs`: `dd335c21bb62bbcdbf3929263ba4acc5639736f85ad9a315dfa48d2993f9469c`
     - `tables/blind_inside2_deck_prefix.txt`: `bed28274d90d74300d4e6b04496da2cc6c27d28f2d9e423ce56587d84509de95`
     - `tables/blind_inside2_mismatch_row5.txt`: `dd6c794196f5fc500822c303ebdc38ae6a1b9fde492a988c71240da91a1cfece`
     - `tables/blind_inside2_log_disposition.txt`: `b7d2576c46bd91cffc0f34946455a664edfd3834c9787ec33ffb72b0b8935cf2`
3. **Post-unblinding raw TAR verification (hashes only; raw TARs excluded from this ZIP)**:
   - Reference TAR (`tangential_penalty32_reference.tar.gz`, `3,012,050 B`): SHA-256 `efe8cf9b41e917b04d97b616d22fdf903c41b85ed28fb1936dd0851e5999aa36` — `2,085/2,085` blind files byte-identical (`0` diffs; 4 non-blinded meta files in TAR).
   - Candidate TAR (`inside2_4750_observed.tar.gz`, `370,804 B`): SHA-256 `504feb96427f8fd3cd41b06787f4f94d460f954d19d5c2f776bf0608f3282931` — `317/317` blind files byte-identical (`0` diffs; 4 non-blinded meta files in TAR: `input_check.txt`, `inside2_4750_result.json`, `prior.csv`, `source.tar.gz`).
   - `source.tar.gz` SHA-256 matches `fdad6429b4851e8b2d635603ed5a45ce211cbcf348052e842e67e1ec31134af3`, `prior.csv` is byte-identical to `baseline/mini.csv`, and release pin is `01e06f5a8f5a3350aba970477ae87f56d341cd40`.

---

## 2. Independent Verification Summary

### (1) Deck Audit, Schedule, Guards, and `0..0.875 mm` Prefix
- **Mesh, solver, and physics core**:
  - `mini.msh` (`68,705 B`, `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f`) and `solver.sha256` (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`) are 100% identical.
  - In `[Contact]`, ONLY `inside_2` (`104/114`) changed `formulation: kinematic -> tangential_penalty`, preserving `model = coulomb`, `mu = 0.5`, `penalty = 1e8`, `normal_smoothing_distance = 0.1`. All other 11 pairs (including `inside_1`, `inside_3` `tangential_penalty`) and all non-schedule/non-guard lines (materials, lid speed, `bt`, `dtmin = 0.49*dt`, tolerances, outputs) are 100% identical.
  - Schedule: `21` intervals / `22` times (`0..19` + aux `3.5, 5.5` x `dt`, `max_err = 0.0 s`, `end_time = 19.0*dt = 0.0023791054481808946 s`, `num_steps = 21`).
  - Guards: `21/21` `INSIDE2_4750_PREFIX_MISMATCH_0..20` (`fail_mode = HARD`, `error_level = INFO`; tolerances verified: `time <= 1e-14 s` [`21/21`], `lid_y <= 1e-12 m` [`21/21`], `12` forces `<= 1e-7 N/m` [`252/252`]).
- **Reproduced prefix (`0.000..0.875 mm`, rows `0..4`, `5` rows, `60` forces)**:
  - `mini.csv` header + `5/5` rows raw-line identical (`max_t = 0.0 s`, `max_y = 0.0 m`, `max_f = 0.0 N/m`).
  - Steps `0..4` trace CSVs: `208/208` byte-identical; Steps `1..4` `solver.log` printed `|R|`: `12/12` exact string matches.

### (2) Row/Step Counts, Row 5 (`1.000 mm`) Exceedance Audit, and 9-Node Cross-Check
- **Counts**: Scheduled `21` intervals (`22` times, `21` prefix rows) | Attempted `5` steps (`1..5`) | Converged `5` steps (`1..5`) | Saved `mini.csv` rows `6` (`0..5`) | Reproduced rows `5` (`0..4`, `0.000..0.875 mm`, `60` forces) | First exceeding row: **Row `5` (`1.000 mm`, calc step `5`, orig step `4`)**.
- **Row 5 (`1.000 mm`, `time = 0.0005008643048801883 s`, `lid_y = -0.001000000000000001 m`) — judged strictly by absolute tolerance (`1e-7 N/m`; `time` diff `0.0 s`, `lid_y` diff `0.0 m`)**:

| Contact Pair | Reference (N/m) | Candidate (N/m) | Signed Diff (`cand - ref`, N/m) | Exceeds `1e-7`? | Explanatory Rel. Diff |
|---|---:|---:|---:|:---:|---:|
| **`inside_2`** (1st & largest) | `133.6205564363768` | `134.3818864229882` | **`+0.7613299866114`** | **YES** | `+0.569770%` |
| `left_1` | `120.0016976318768` | `120.0016969167259` | `-7.151509e-07` | **YES** | `-0.000001%` |
| `lid_0` | `4757.02795387474` | `4757.029630125116` | `+1.676250e-03` | **YES** | `+0.000035%` |
| `lid_1` | `4757.027199240127` | `4757.029983722228` | `+2.784482e-03` | **YES** | `+0.000059%` |
| `right_1` | `120.0016497846549` | `120.0016480679671` | `-1.716688e-06` | **YES** | `-0.000001%` |
| Other 7 pairs (`floor_0/1`, `inside_0/1/3`, `left_0`, `right_0`) | `0` | `0` | `0` | NO | — |

- **9-node raw CSV cross-check at Row 5 (`0005_0005`, iter `5`, 9 unique nodes per pair)**:
  - `0` malformed files; candidate max `|mini.csv - 9-node sum| = 9.094947e-13 N/m` (exact decimal diff `5.0e-13 N/m`; `inside_2:n557` active sticking `ms=1`, `200/1`, `nf = 134.3818864229882 N/m`).

### (3) Solver Log Ordering, Termination, and Exit Codes
- `observed/solver.log` exact sequence at Step 5 (`1.000 mm`):
  1. `5 Nonlinear |R| = 2.914126e-03` (`rel_recon = 9.29e-08`), `Solve Converged!` at line `30671` (vs. baseline `8` updates, `|R| = 4.446625e-04`).
  2. `INSIDE2_4750_PREFIX_MISMATCH_5` fired at line `30676` (strictly **after** `Solve Converged!`).
  3. Zero attempts of Steps `6..21`; `step_cuts = 0`; wall time `4.0 s <= 300 s`; `RETRIES = 0`; `SOLVER_RC = 0`, `READER_RC = 0`; `4.750 mm` endpoint row **ABSENT / UNATTEMPTED**.

---

## 3. Findings (P1 / P2 / P3)

- **P1 (Critical / Blocking)**: `0`
- **P2 (Moderate / Methodological)**: `0`
- **P3 (Minor / Scope & Diagnostic Notes)**: `2`
  - **P3-1 (Equilibrium coupling of all 5 active reactions at `1.000 mm` and structural history divergence)**: Changing `inside_2` from `kinematic` to `tangential_penalty` (`penalty = 1e8`, `mu = 0.5`) shifts `inside_2` by `+0.761330 N/m` (`+0.569770%`) at its first active step (`1.000 mm`) and couples into all other 4 active contacts (`lid_0`, `lid_1`, `left_1`, `right_1`), causing `5/12` reactions to exceed `1e-7 N/m`. Because `inside_2` is active throughout `1.000..4.500 mm`, modifying it from `t = 0` cannot preserve the reference loading history within `1e-7 N/m`, supporting its non-adoption as a history-preserving extension.
  - **P3-2 (Saved 6 rows vs. reproduced 5 rows distinction)**: Because the guard triggers at `TIMESTEP_END` after Step 5 converges, `mini.csv` contains `6` saved rows (`0..5`, `accepted_rows = 6`) while only `5` rows (`0..4`, `0..0.875 mm`, `60` forces) reproduce the reference. Keeping "6 saved rows (5 converged steps)" distinct from "5 reproduced rows" avoids ambiguity in downstream citations.
