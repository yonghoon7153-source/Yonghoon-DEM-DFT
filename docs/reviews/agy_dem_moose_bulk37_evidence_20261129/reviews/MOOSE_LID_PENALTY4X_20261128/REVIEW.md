# AGY Independent Review: MOOSE_LID_PENALTY4X_20261128

- **Overall Verdict**: `PASS` (`P1 0 · P2 0 · P3 2`)
- **Registered Disposition**: `TECHNICAL_INCOMPLETE` / `SCHEDULE_INCOMPLETE` (Registration Table Row 3: mid-run non-convergence at `4.250 mm`, `16/32` original steps complete; lid penetration reduction hypothesis **supported** on common `19` positions `-74.8154%`; penetration limit `1e-6 * D = 0.100 um` **satisfied on all saved rows** `0..4.000 mm`, unmeasured `4.250..8.000 mm` separated; `8.000 mm` not reached; `49`-disk on hold)
- **Scope**: 2x2 disk full-perimeter penalty contact control comparing uniform `1e11` (`baseline`) against `4x` moving-lid penalty (`candidate`: `penalty = 4e11` exclusively on `lid_0..3`, keeping `1e11` on all other `18` pairs, `formulation = penalty` and `normalize_penalty = false` on all `22` pairs, Coulomb `mu = 0.5` on `inside_*`, `frictionless` on walls) plus `TopResidualDebugOutput` (`num_residuals = 8`, `execute_on = NONLINEAR`).
- **Blinding Protocol**: All independent C# checks (`code/verify_moose_lid_penalty4x.cs`) executed strictly on `blind_inputs.zip` (`852` data files) and sealed in `tables/blind_pre_compare_sha256.txt` before opening `originals/` or `compare_after/`.
- **Execution Policy**: Read-only independent audit; zero new physics or WSL solver runs.

---

## 1. Archive Integrity, Provenance & Blind-to-Raw Fidelity

| Artifact | Size (B) | SHA-256 | Check |
|---|---:|---|---|
| `AGY_MOOSE_LID_PENALTY4X_20261128.zip` | 1,097,345 | `393b657ae7d64adb18da44a3b0e3d1ab42228c335348841ec7b0be90b5721ef4` | Outer `SHA256SUMS` `10/10 OK` |
| `originals/baseline_sanitized.tar.gz` | 209,918 | `c00a451775d92f340975b738aac636b5cba6738d96c111d9ec8b6d9891b06e8c` | `429` members; `426/426` blind baseline files byte-identical (`diff = 0`); `428/429` match `baseline_original_member_hashes.txt` (original TAR `72cd3fe3...`, sole diff `solver.log`: `dbef5fab...` -> `bb842387...` per `PROVENANCE`) |
| `originals/candidate_sanitized.tar.gz` | 183,051 | `4c8179f5929d1feda8d7c602b15937b1ceb8f03b937911e0291a729dd495e7b6` | `430` members; `426/426` blind candidate files byte-identical (`diff = 0`); `429/430` match `candidate_original_member_hashes.txt` (original TAR `b6eb1cea...`, sole diff `solver.log`: `c83db2fd...` -> `224d7a57...` per `PROVENANCE`) |
| `candidate/source.tar.gz` | 13,148 | `062bd39d580358c2e134bbef7fd488d0b4a940be02c8417024bf12e8f1ce546a` | Exact match to `SOURCE_SHA256` in `candidate/run.txt` and `comparison.json` |
| `solver.sha256` | 65 | `6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937` | Identical across baseline and candidate |
| `mini.msh` | 68,961 | `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b` | Byte-identical across baseline and candidate |

- `blind_inputs.zip` internal `SHA256SUMS`: `852/852 OK, 0 BAD` (`426` baseline + `426` candidate).
- Candidate metadata: `RELEASE = a72887d31c6033a70b008507ff82b1b32f260f03`, `PRIOR_SHA256 = 72cd3fe3...`, `CPU = 0`, `WALL_SECONDS = 1800`, `SOLVER_INVOCATIONS = 1`, `RETRIES = 0`, elapsed `26.0 s`, `SOLVER_RC = 1`, `READER_RC = 0`, `input_check.txt = Syntax OK`.

---

## 2. Independent Blind Audit Results (Items 1-3)

### 2.1 Deck Diff, Shared Assets & Step Classification
- **Exact deck diff (`baseline/mini.i` `1515` L -> `candidate/mini.i` `1523` L)**:
  - Exactly **`4` inline lines changed**: `L199, L207, L215, L223` (`lid_0, lid_1, lid_2, lid_3`): `penalty = 1e11` -> `penalty = 4e11`.
  - All other **`18` pairs** (`6` `inside_*` Coulomb `mu = 0.5`, `12` static walls `floor/left/right` frictionless) keep `penalty = 1e11`; all `22` pairs keep `formulation = penalty` and `normalize_penalty = false`; `0` other inline diffs; identical `35`-time (`34`-interval) schedule.
  - Exactly **`8` lines appended**: `[Outputs]/[wall_trial_residuals]` (`type = TopResidualDebugOutput`, `num_residuals = 8`, `execute_on = NONLINEAR`).
- **Step classification (`35` scheduled times = `1` init + `32` original + `2` aux [`0.875, 1.375 mm`])**:
  - **`baseline`**: `19` saved rows (`1` init + `2` aux + `16` original -> `16/32`), last converged `4.000 mm` (Step `18`), failed Step `19` (`4.250 mm`, `DIVERGED_MAX_IT/30`, missing), `4.500..8.000 mm` (`15` original) unattempted.
  - **`candidate`**: `19` saved rows (`1` init + `2` aux + `16` original -> **`16/32`**), last converged **`4.000 mm`** (Step `18`), failed Step `19` (**`4.250 mm`**, `DIVERGED_LINE_SEARCH/21`, `0` step-19 node CSVs, missing), `4.500..8.000 mm` (`15` original) unattempted.

### 2.2 Nodal Force Summations, Contact Groups, Floor Transition & Penetration
- **32-node `fn` sum vs `mini.csv` `NodalSum` & nodal sanity (`418` CSVs / `13,376` records each)**:
  - `baseline`: all finite, `0` negative `fn`, max sum diff `1.818989e-12 N/m` (Step `10 = 2.000 mm`, `lid_3`).
  - `candidate`: all finite, `0` negative `fn` (`min fn = 0.0`), max sum diff **`3.637979e-12 N/m`** (Step `18 = 4.000 mm`, `lid_1`); `time` error `0.0 s`, `lid_y` error `2.602e-18 m`.
- **Candidate positive reactions on original positions (`0.250..4.000 mm`)**: Observed in all three primary groups (and side walls): `lid` from `0.250 mm` (`7302.491767 N/m`), `inside` (`176.799352 N/m`) and `left`/`right` (`177.596493` / `177.598908 N/m`) from `1.000 mm`, and `floor` from `3.750 mm` (`135.259265 N/m`).

| Plate Drop | `baseline` `floor_fn` (N/m) | `candidate` `floor_fn` (N/m) | `candidate` `floor_fy` (MOOSE raw, N/m) |
|---:|---:|---:|---:|
| `3.500 mm` | `0.000000` | `0.000000` | `0.000000` |
| `3.750 mm` | `135.795444` | `135.259265` (`floor_0 67.540243 + floor_2 67.719022`) | `-135.259265` |
| `4.000 mm` | `243.358073` | `243.653447` (`floor_0 121.705834 + floor_2 121.947613`) | `-243.653447` |
| `4.250 mm` | Missing (`DIVERGED_MAX_IT/30`) | Missing (`DIVERGED_LINE_SEARCH/21`) | Missing |

*(Onset between `3.500` and `3.750 mm` is unmeasured and not interpolated.)*

- **Common-range (`19` saved positions, `0.000..4.000 mm`) lid max penetration**:
  - `baseline`: **`0.160245 um`** (`1.602451610e-6 D`, `1.6025x` limit) at `4.000 mm` (`lid_3:541`).
  - `candidate`: **`0.040357 um`** (`4.035717960e-7 D`, `0.4036x` limit) at `4.000 mm` (`lid_3:541`).
  - Relative change: **`-0.119888 um` (`-74.8154%`)** — lid penetration reduction hypothesis is **supported** across the `19` common saved positions.
- **Full saved-range penetration (`D = 0.100 m`, limit `1e-6 * D = 0.100 um`) — strictly separated from unmeasured `4.250..8.000 mm`**:
  - Candidate exceedances on `0.000..4.000 mm`: **`0` exceedances (`within_limit = True`)**.
  - Candidate **global maximum** (and `inside_*` maximum): Step `18` (`4.000 mm`), **`inside_0_1:106`**, **`0.052093 um`** (`5.209257489e-7 D`, **`0.5209x`** limit, `fn = 5209.2575 N/m`).
  - Group peaks (`candidate`): `inside` `0.052093 um` (`4.000 mm` `inside_0_1:106`), `lid` `0.040357 um` (`4.000 mm` `lid_3:541`), `left` `0.029008 um` (`2.750 mm` `left_1:267`), `right` `0.029008 um` (`2.750 mm` `right_3:525`), `floor` `0.001219 um` (`4.000 mm` `floor_2:428`).
  - Unmeasured `4.250..8.000 mm`: **NOT assessed** (`4.250 mm` failed; `4.500..8.000 mm` unattempted).

### 2.3 Candidate Failure Log Audit (Step `19`, `4.250 mm`) & Diagnostic Boundary
- **Termination**: `Nonlinear solve did not converge due to DIVERGED_LINE_SEARCH iterations 21`, `Solve Did NOT Converge!`, `Aborting as solve did not converge and input selected to abort`.
- **Printed finite nonlinear norms (`22` total, iters `0..21`)**: `0: 2.449853e+08` -> `1: 4.981465e+03` -> plateauing at **`4.981455e+03`** across iters `15..21` (last finite norm: `21 Nonlinear |R| = 4.981455e+03`, followed by linear solve `0..5` down to `3.543712e-02`).
- **Top-8 assembled residuals at iter `21` (`[DBG][0] Max 8 residuals`, all `disp_y`, accounting for `99.2976%` of `|R|^2`)**:
  - Lid-top nodes: `251` (`disk_1`, `+3402.797987`), `541` (`disk_3`, `+3402.719966`).
  - Vertical disk-disk interface nodes: `106` (`disk_0`, `+815.388987`), `573` (`disk_3`, `-773.349396`), `283` (`disk_1`, `-319.206259`), `396` (`disk_2`, `+311.521089`), `285` (`disk_1`, `+102.945408`), `281` (`disk_1`, `+102.921711`).
- **Scope & causal separation**: These residual entries are assembled non-converged iteration observations only; they do **not** establish a single causal mechanism (e.g., whether lid contact alone caused the line-search failure), and `4.250 mm` converged reactions remain **missing**.
- **Disposition & status**: Registered disposition = **`TECHNICAL_INCOMPLETE` / `SCHEDULE_INCOMPLETE`** (Registration Table Row 3); **`8.000 mm` completion: NO** (`16/32`, last converged `4.000 mm`); **`49`-disk pressure qualification: ON HOLD**.

---

## 3. Reconciliation Against `compare_after/` & Findings (P1 / P2 / P3)

Full item-by-item reconciliation is in `tables/post_save_comparison.txt`: every metric in `compare_after/comparison.json` and `report.md` matches the sealed blind C# audit **100%** (including `peak_sum_error = 3.637979e-12`, all `19` history rows, `common_lid` `-74.8154%`, `exceeds = []`, `group_peaks`, `finite_printed_norms`, and `top_debug`).

- **P1 (Critical): 0**
- **P2 (Substantive): 0**
- **P3 (Minor / Scope & Diagnostic Notes): 2**
  1. **Sanitized TAR provenance boundary**: Both `baseline_sanitized.tar.gz` (`428/429`) and `candidate_sanitized.tar.gz` (`429/430`) match their original member hash lists with only `solver.log` sanitized per `PROVENANCE`; unsanitized tarballs (`72cd3fe3...`, `b6eb1cea...`) are locally retained for path hygiene.
  2. **Full top-8 plateau breakdown**: `report.md` highlights the top-2 `disp_y` nodes (`251`, `541`); noting that the next 6 plateau nodes (`106, 573, 283, 396, 285, 281`, all `disp_y` on `inside_0_1`/`inside_2_3`) bring the top-8 share to `99.2976%` of `|R|^2` across iters `1..21` (strictly as a non-causal observation) rounds out the Step 19 diagnostic picture.

---

## 4. Pre-Unblinding Seal (`tables/blind_pre_compare_sha256.txt`)

- `dba7708199b3c3ae73e9c5e74998964b7f228b9b3c812d1f150aeafb0e4b094c  code/verify_moose_lid_penalty4x.cs`
- `cf093e0fd350dccf6a4c97bf08c41ed53e465e29c0d9433f24a2b85c448e4225  tables/blind_lp4x_decks_steps.txt`
- `d34699fe15d7df983f900c7b1ec3614c4583ffac93834db1f1f63489eba72a7e  tables/blind_lp4x_reactions_penetration.txt`
- `aeccdce62649dff8207f658f48a6b813da7859e31f3e41677fdf46e203af6b8d  tables/blind_lp4x_failure_disposition.txt`
