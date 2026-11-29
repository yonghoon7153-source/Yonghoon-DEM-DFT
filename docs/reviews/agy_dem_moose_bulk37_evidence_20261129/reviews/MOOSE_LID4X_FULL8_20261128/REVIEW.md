# AGY Independent Review: MOOSE_LID4X_FULL8_20261128

- **Overall Verdict**: `PASS` (`P1 0 · P2 0 · P3 2`)
- **Registered Disposition**: `SCHEDULE_INCOMPLETE` (Registration Table Row 3: `0..4.250 mm` prefix reproduced byte-for-byte across all `21` rows / `462` reactions / `462` raw nodal CSVs / `62` printed nonlinear norms; solver stopped at first new step `4.500 mm` [`DIVERGED_MAX_IT/30`, residuals still monotonically decreasing `4,509.068 -> 4,146.844 -> 3,916.558`]; `4.500 mm` missing; `4.750..8.000 mm` unattempted; `8.000 mm` incomplete; `49`-disk on hold)
- **Scope**: Full `8.000 mm` (`36` times / `35` intervals) extension of the `4x` moving-lid (`4e11`) / other `18` pairs (`1e11`) full-perimeter penalty model with `21` `Terminator` prefix guards (`1e-14 s`, `1e-12 m`, `1e-7 N/m`) covering `0..4.250 mm` (`462` reactions).
- **Blinding Protocol**: All independent C# checks (`code/verify_moose_lid4x_full8.cs`) executed strictly on `blind_inputs.zip` (`940` data files) and sealed in `tables/blind_pre_compare_sha256.txt` before opening `originals/` or `compare_after/`.
- **Execution Policy**: Read-only independent audit; zero new physics or WSL solver runs.

---

## 1. Archive Integrity, Provenance & Blind-to-Raw Fidelity

| Artifact | Size (B) | SHA-256 | Check |
|---|---:|---|---|
| `AGY_MOOSE_LID4X_FULL8_20261128.zip` | 1,205,182 | `c2ee49d5c976d42ea62dedd35a51749b639f094fabcf4d6c95a788269769eb9a` | Outer `SHA256SUMS` `10/10 OK` |
| `originals/baseline_sanitized.tar.gz` | 202,075 | `4f16904aae1c60701cca88a4b0f8be972cee4b4ffcce9a9667660899a015f22a` | `474` members; `470/470` blind baseline files byte-identical (`diff = 0`); `473/474` match `baseline_original_member_hashes.txt` (original TAR `20f429b0...`, sole diff `solver.log`: `bf909aa9...` -> `94c3de98...` per `PROVENANCE`) |
| `originals/candidate_sanitized.tar.gz` | 209,525 | `fa9a9237c4ac529682de977c659695893afc2e2b5ea04f9698f7a0213ca58fe7` | `474` members; `470/470` blind candidate files byte-identical (`diff = 0`); `473/474` match `candidate_original_member_hashes.txt` (original TAR `f82a1793...`, sole diff `solver.log`: `35ede693...` -> `37be06fa...` per `PROVENANCE`) |
| `candidate/source.tar.gz` | 15,121 | `e8344d10070701cda91d575169e5ff896c1fc68f5ee99ea477f651279d39756d` | Exact match to `SOURCE_SHA256` in `candidate/run.txt` |
| `solver.sha256` | 65 | `6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937` | Identical across baseline and candidate |
| `mini.msh` | 68,961 | `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b` | Byte-identical across baseline and candidate |

- `blind_inputs.zip` internal `SHA256SUMS`: `940/940 OK, 0 BAD` (`470` baseline + `470` candidate).
- Candidate metadata: `RELEASE = 650daeb69a801680ebe1737568481c96f25279f2`, `PRIOR_SHA256 = 20f429b0...`, `CPU = 0`, `WALL_SECONDS = 1800`, `SOLVER_INVOCATIONS = 1`, `RETRIES = 0`, elapsed `28.0 s`, `SOLVER_RC = 1`, `READER_RC = 0`, `input_check.txt = Syntax OK`.

---

## 2. Independent Blind Audit Results (Items 1-3)

### 2.1 Deck Body, Schedule, Prefix Guards & Exact `0..4.250 mm` Reproduction
- **Deck body diff (first `1523` lines)**: Exactly **`3` lines changed** (`L653 end_time = 0.0040069144390415066` [`8.000 mm`], `L655 num_steps = 35`, `L658 time_sequence` = `36` times / `35` intervals, `max_sched_err = 0.0 s`). All `22` contact pairs (`lid_0..3 = 4e11`, other `18 = 1e11`, `formulation = penalty`, `normalize_penalty = false`, `inside_*` Coulomb `mu = 0.5`, walls `frictionless`), plate speed, materials, `bt`, tolerances, and `TopResidualDebugOutput` are **100% unchanged**.
- **Prefix guards**: `21` `Terminator` guards (`LID4X_FULL8_PREFIX_MISMATCH_0..20`) covering all `21` rows / `462` reactions (`1e-14 s`, `1e-12 m`, `1e-7 N/m`); **`0` guard trips**.
- **Byte-for-byte prefix reproduction (`0..4.250 mm`, rows `0..20`)**:
  - `mini.csv` is **byte-identical** to `baseline/mini.csv` (`max_t_diff = 0`, `max_lidy_diff = 0`, `max_force_diff = 0.0 N/m` across all `462/462` reactions).
  - All **`462/462` raw nodal CSVs** (`mini_nodes_<pair>_0000..0020.csv`) are **byte-identical** (`diff = 0`); `0` step-21 nodal files exist.
  - All **`62/62` printed nonlinear residuals** across Steps `0..20` match `baseline/solver.log` identically (`steps_all_match = True`).

### 2.2 Saved Rows, Last Converged (`4.250 mm`) Reactions & Penetration Summary
- **Row classification**: `21` saved rows = `1` initial (`0.000 mm`) + `3` auxiliary (`0.875, 1.375, 4.125 mm`) + **`17` original** (`0.250..4.250 mm` -> **`17/32` original steps complete**).
- **Nodal verification (`462` CSVs / `14,784` records)**: `100%` finite, `32` unique nodes per file, `0` negative nodal normal forces (`min fn = 0.0`), `0` invalid `ms`, max `32`-node sum error **`3.637979e-12 N/m`** (Step `18 = 4.000 mm`, `lid_1`).
- **Last converged (`4.250 mm`, Step `20`, ORIG `17/32`) group sums**:
  - `lid`: `fn = 26,717.868251 N/m` (`raw fy = +26,717.868251 N/m`)
  - `floor`: `fn = 471.229350 N/m` (`raw fy = -471.229350 N/m`; first positive original floor remains `3.750 mm`, `135.259265 N/m`)
  - `inside`: `fn = 14,629.729630 N/m` (`raw fy = +1.358568 N/m`)
  - `left` / `right`: `fn = 2,218.592085` / `2,218.628520 N/m` (`raw fy = 0.0` / `0.0 N/m`)
- **Saved-range penetration (`0..4.250 mm`, `D = 0.1 m`, limit `0.100 um`)**:
  - Exceedances (`> 0.100 um`): **`0`**.
  - **Global max (`inside` max)**: Step `20` (`4.250 mm`), `inside_0_1:106`, **`0.062086 um`** (`6.208640e-7 D`, `0.6209x` limit).
  - **`lid` max**: Step `18` (`4.000 mm`), `lid_3:541`, **`0.040357 um`** (`4.035718e-7 D`, `0.4036x` limit).
  - Other group peaks: `left_1:267` / `right_3:525` `0.029008 um` (`2.750 mm`), `floor_2:428` `0.002357 um` (`4.250 mm`).

### 2.3 Failed Attempted Step (`4.500 mm`, Step `21`) & Disposition
- **Attempt & termination**: Step `21` (`4.500 mm`, `dt = 0.000125216 s = 1.00 * dt`), `Nonlinear solve did not converge due to DIVERGED_MAX_IT iterations 30`, `Solve Did NOT Converge!`, `Aborting as solve did not converge and input selected to abort`.
- **Printed nonlinear norms (`31` total, `0..30`)**: **Strictly monotonically decreasing** across all `30` updates from `0: 2.449569e+08` through the final three iterations: **`28: 4.509068e+03` -> `29: 4.146844e+03` -> `30: 3.916558e+03`**.
- **Terminal iter `30` top-8 assembled residuals (`61.7076%` of `|R|^2`)**: Largest single component is **`node 281` (`disk_1`, `disp_y`, `+1,560.310933`)**, followed by `281 disp_x (+1083.76)`, `575 disp_x (-1071.44)`, `285 disp_x (-1028.69)`, `285 disp_y (+1006.79)`, `106 disp_y (+976.32)`, `394 disp_x (+955.50)`, `571 disp_x (+877.77)` — all on vertical disk-disk interfaces (`inside_0_1`, `inside_2_3`). Observed monotone decrease does **not** prove convergence would occur if continued without running the control.
- **Missing & unattempted**: `4.500 mm` reactions and penetration are **MISSING**; `4.750..8.000 mm` (`14` original positions) are **UNATTEMPTED**.
- **Registered disposition & status**: **`SCHEDULE_INCOMPLETE`** (Registration Table Row 3); **`8.000 mm`: NOT COMPLETED** (`17/32`); **`49`-disk pressure qualification: ON HOLD**.

---

## 3. Reconciliation Against `compare_after/` & Findings (P1 / P2 / P3)

Full item-by-item reconciliation is in `tables/post_save_comparison.txt`: every single field in `compare_after/comparison.json`, `report.md`, and unblinded `result.json` matches the sealed blind C# audit **100%**.

- **P1 (Critical): 0**
- **P2 (Substantive): 0**
- **P3 (Minor / Scope & Diagnostic Notes): 2**
  1. **Sanitized TAR provenance boundary**: Both `baseline_sanitized.tar.gz` (`473/474`) and `candidate_sanitized.tar.gz` (`473/474`) match `originals/*_original_member_hashes.txt` and `originals/PROVENANCE` with only `solver.log` sanitized; unsanitized first-author tarballs (`20f429b0...`, `f82a1793...`) remain locally archived for path hygiene.
  2. **Next-step diagnostic nuance**: Raising `nl_max_its` from `30` to `60` at `4.500 mm` is a clean single-variable check of the observed monotone descent (`4,509 -> 4,147 -> 3,917`), though the descent rate over iters `20..30` (`5,344 -> 3,917`, ~`3%/iter`, with iter-30 top-8 concentrated on `inside_0_1`/`inside_2_3` at `61.71%` of `|R|^2`) is modest; if `60` iterations still hits the limit, splitting `4.250 -> 4.500 mm` into two `0.125 mm` half-steps remains a natural fallback.

---

## 4. Pre-Unblinding Seal (`tables/blind_pre_compare_sha256.txt`)

- `8f884dacd9a6a20bcedfebdb4c3ac63e158d87986dc3507084f2a6501852a1f5  code/verify_moose_lid4x_full8.cs`
- `02ba5c72bb3401e04a96b4bc6e79a135b13973b63445fe875b413855d6ea2adb  tables/blind_full8_deck_prefix.txt`
- `44a20b4dd77c850c9593478c485aed1573b4a60e99032d64d2cd2424ec56f157  tables/blind_full8_reactions_penetration.txt`
- `49693a6d1f1a023ca6a14fa97546af5a0a1885d83c43e578e6ac415e71d10e00  tables/blind_full8_failure_disposition.txt`
