# AGY Independent Review: MOOSE_SPLIT4750_20261127

- **Review verdict**: **PASS** (`P1 = 0 · P2 = 0 · P3 = 2`)
- **Pre-registered disposition**: **Row 3 — `FIRST_HALF_NOT_CONVERGED`**
- **Status & scope**:
  - **Prefix `0..4.500 mm`**: `21/21` rows (`252` reactions) byte-identical to reference; last converged position remains **`4.500 mm`** (original step `18/32`, `floor_sum = 915.3659203777762 N/m`).
  - **First half-step (`4.625 mm`, calc step `21`, `18.5*dt`)**: Attempted, **NOT CONVERGED** (`DIVERGED_MAX_IT` at `30` iters, final `|R| = 7.077314e+02`, converged reactions **MISSING**).
  - **Second half-step (`4.750 mm`, calc step `22`, `19.0*dt`)**: **UNATTEMPTED**, converged reactions **MISSING**.
  - **Original 32-step & 49-disk scope**: Reference 2x2 tangential penalty candidate remains **`18/32` original steps (`4.500 mm`)**; original all-kinematic model remains `5/32` (`+1.375 mm` aux); 49-disk production remains **ON HOLD**.

---

## 1. Blinding Protocol and Input Integrity

1. **Outer bundle (`AGY_MOOSE_SPLIT4750_20261127.zip`)**:
   - Size: `12,185,640 B`
   - SHA-256: `08dac90a9a8c4f2630854f6f976b313b2cc5da16b5f7caf690b450d2e7d559be`
   - Outer `SHA256SUMS`: `8/8 OK, 0 BAD`
2. **Strict blind execution (before opening `originals/` or `compare_after/`)**:
   - Opened only `scope/split4750_registration.md`, `REQUEST.txt`, and `blind_inputs.zip` (`4,170/4,170` internal `SHA256SUMS` OK: baseline `2,085`, observed `2,085`).
   - Executed independent C# 5.0 verifier (`code/verify_moose_split4750.cs`, `ucrtbase.dll` `strtod` + `decimal` summation) strictly on `blind_inputs.zip` to generate 3 raw audit tables.
   - Pre-unblinding SHA-256 lock (`tables/blind_pre_compare_sha256.txt`, sealed `2026-11-27T06:40:30Z`):
     - `code/verify_moose_split4750.cs`: `2edc23b82632a2e6732bf0549e484f1d7160ecb428c22a0be05de012101ddd8f`
     - `tables/blind_split4750_deck_prefix.txt`: `e47dd135fd38612119ba576be19a80aa24bddb6ecddc375fbf4d64d7f5532c12`
     - `tables/blind_split4750_nodes_halfsteps.txt`: `6ba8056caacdd51fd1e90d378f267e3f10521cfa3977a55d955abd62814cac25`
     - `tables/blind_split4750_disposition.txt`: `dca22f8e8d934dfb598ce5511055fd0ef3fee8278f16f900b9220f46acb585e3`
3. **Post-unblinding raw TAR verification (hashes only; raw TARs excluded from this ZIP)**:
   - Reference TAR (`tangential_penalty32_reference.tar.gz`, `3,012,050 B`): SHA-256 `efe8cf9b41e917b04d97b616d22fdf903c41b85ed28fb1936dd0851e5999aa36` — `2,085/2,085` blind files byte-identical (`0` diffs; 4 non-blinded meta files in TAR).
   - Candidate TAR (`split4750_observed.tar.gz`, `3,023,455 B`): SHA-256 `169d718f8fccdc0026a1e8bd2762d3616e21536c2310ce8818745a747f32d03d` — `2,085/2,085` blind files byte-identical (`0` diffs; 4 non-blinded meta files in TAR: `input_check.txt`, `prior.csv`, `source.tar.gz`, `split4750_result.json`).
   - `source.tar.gz` SHA-256 matches `8a497945c29719abc518ce3f6143a507bdd46f1b9e503d8885e6d5446c91995e`, `prior.csv` is byte-identical to `baseline/mini.csv`, and release pin is `c07ea06c3aab6d6526d144e122fc1b320fb816b2`.

---

## 2. Independent Verification Summary

### (1) Deck Preservation, Schedule, Guards, and `0..4.500 mm` Prefix
- **Mesh, solver, and physics core**:
  - `mini.msh` (`68,705 B`, `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f`) and `solver.sha256` (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`) are 100% identical.
  - All non-schedule and non-guard lines in `mini.i` (all 12 `[Contact]` blocks including `inside_1/3` `tangential_penalty` and `inside_2` `kinematic` + `normal_smoothing_distance = 0.1`, `mu = 0.5`, `penalty = 1e8`, materials, lid speed, `bt`, `dtmin = 0.49*dt`, `nl_rel_tol = 1e-6`, `nl_abs_tol = 2e-7`, `nl_max_its = 30`, `abort_on_solve_fail = true`, outputs) are 100% identical.
  - Schedule: `23` times / `22` intervals (`[0,1,2,3,3.5,4,5,5.5,6,...,18,18.5,19] * dt`, `max_err = 0.0 s`, `num_steps = 22`, `end_time = 19.0*dt = 0.0023791054481808946 s`).
  - Prefix guards: `21/21` `SPLIT4750_PREFIX_MISMATCH_0..20` (`fail_mode = HARD`, `error_level = INFO`, `0` triggers); `step_cuts = 0`, `RETRIES = 0`.
- **Prefix `0..4.500 mm` comparison (separated by artifact type)**:
  - `mini.csv` (`21` rows, `252` forces): **100% byte-identical** (`max_t = 0.0 s`, `max_y = 0.0 m`, `max_f = 0.0 N/m`).
  - Common individual trace & topology CSVs (`Steps 1..20` [`1,547`] + topology [`4`] = `1,551`): **`1,551/1,551` byte-identical** (`0` diffs).
  - Cumulative `trace/contact.csv` (`123` lines in both): leading **`92/92` lines** (header + `91` data rows covering `Steps 1..20`) byte-identical.
  - `Steps 1..20` `solver.log` printed `|R|`: **`91/91` exact string matches**.

### (2) Last Converged Row (`4.500 mm`) 9-Node Audit and Half-Step Breakdown
- **Last converged row (`4.500 mm`, row `20`, calc step `20`, orig step `18`, iter `9`, `|R| = 1.213827e-06`)**:
  - `time = 0.002253889371960847 s`, `lid_y = -0.004500000000000003 m`.
  - `floor_0 = 454.3945549011744 N/m`, `floor_1 = 460.9713654766018 N/m`, **`floor_sum = 915.3659203777762 N/m`** (lid `24,017.246023`, inside `21,488.049270`, left `2,642.191270`, right `2,648.252852 N/m`).
  - 12 reactions vs. `0020_0009` 9-node raw CSV sums: `0` malformed files, max `|mini.csv - 9-node sum| = 1.818989e-12 N/m` (exact decimal diff `2.3e-12 N/m`, well below `1e-7 N/m`).
- **Step-by-step status (`4.500 -> 4.625 -> 4.750 mm`)**:

| Target Position (mm) | Calc Step (`*dt`) | Attempted | Converged | Saved Row | Outcome / Floor Sum |
|---:|---:|:---:|:---:|:---:|---|
| `4.500` | `20` (`18.0`) | YES | YES | YES (row 20) | Last converged (`floor_sum = 915.365920 N/m`, `\|R\|=1.213827e-06`) |
| `4.625` | `21` (`18.5`, `dt=0.5*dt`) | YES | **NO** | **NO** | **`DIVERGED_MAX_IT` (30 iters)**, final `\|R\| = 7.077314e+02` (`rel_recon=1.35e-08`), reactions **MISSING** |
| `4.750` | `22` (`19.0`) | **NO** | **NO** | **NO** | **UNATTEMPTED**, reactions **MISSING** |

- Execution metadata: `CPU = 0`, wall time `22.0 s` (`06:17:30Z` to `06:17:52Z`, limit `300 s`), `RETRIES = 0`, `step_cuts = 0`, `SOLVER_RC = 1`, `READER_RC = 0`, abort message `Aborting as solve did not converge and input selected to abort`.

---

## 3. Findings (P1 / P2 / P3)

- **P1 (Critical / Blocking)**: `0`
- **P2 (Moderate / Methodological)**: `0`
- **P3 (Minor / Diagnostic & Numerical Notes)**: `2`
  - **P3-1 (Same `inside_2` residual localization reproduced at halved `4.625 mm` step)**: Consistent with the registration, this control tests displacement-increment halving (`0.250 -> 0.125 mm`) only and does not by itself establish a physical root cause. As an auxiliary diagnostic check on the saved `4.625 mm` final iteration (`21/30`, `|R| = 7.077314e+02`), assembled `||R||_2^2` concentrates `98.6941%` on the exact same `inside_2` pair (`n235 = 79.1647%`, `n557 = 19.5294%`) with `inside_2:557` slipping (`ms = 3`, `202/1`, `nf = 1,744.749 N/m`), confirming that halving the step did not bypass the `inside_2` stagnation.
  - **P3-2 (Cumulative `trace/contact.csv` prefix alignment and decimal rounding note)**: Beyond the `1,551/1,551` byte-identical individual/topology trace CSVs, cumulative `trace/contact.csv` (`123` lines) matches byte-for-byte on its leading `92` lines (header + `91` data rows for Steps `1..20`), diverging only at Step `21` (`4.625 mm` vs `4.750 mm`). The `4.500 mm` 9-node cross-check difference (`1.818989e-12 N/m` IEEE-754 double / `2.3e-12 N/m` exact decimal) is pure floating-point serialization rounding.
