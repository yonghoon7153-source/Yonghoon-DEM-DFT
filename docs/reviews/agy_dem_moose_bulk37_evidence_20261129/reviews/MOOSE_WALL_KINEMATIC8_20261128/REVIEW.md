# AGY Independent Review: MOOSE_WALL_KINEMATIC8_20261128

- **Overall Verdict**: `PASS` (`P1 0 · P2 0 · P3 2`)
- **Registered Disposition**: `SCHEDULE_INCOMPLETE` / `TECHNICAL_INCOMPLETE` (Registration Table Row 3: mid-run non-convergence at `4.500 mm`, `17/32` original steps complete; common-range lid max penetration increased `+14.06%`, refuting the reduction hypothesis; penetration limit `1e-6 * D = 0.100 um` exceeded at `6` saved positions)
- **Scope**: 2x2 disk full-perimeter contact control comparing uniform penalty (`baseline`) against rigid-wall normal constraint (`candidate`: `formulation = kinematic` on the `16` frictionless wall pairs, keeping `penalty = 1e11`, `normalize_penalty = false`, and `formulation = penalty`, Coulomb `mu = 0.5` on the `6` disk-disk pairs) plus `TopResidualDebugOutput` (`num_residuals = 8`, `execute_on = NONLINEAR`).
- **Blinding Protocol**: All independent C# checks (`code/verify_moose_wall_kinematic8.cs`) executed strictly on `blind_inputs.zip` (`874` data files) and sealed in `tables/blind_pre_compare_sha256.txt` before opening `originals/` or `compare_after/`.
- **Execution Policy**: Read-only independent audit; zero new physics or WSL solver runs.

---

## 1. Archive Integrity, Provenance & Blind-to-Raw Fidelity

| Artifact | Size (B) | SHA-256 | Check |
|---|---:|---|---|
| `AGY_MOOSE_WALL_KINEMATIC8_20261128.zip` | 1,123,664 | `b7cb2c17bcfc707f15ff736b30829a095ff90afbbfc513d358bfe94fee4d4a80` | Outer `SHA256SUMS` `10/10 OK` |
| `originals/baseline_sanitized.tar.gz` | 209,918 | `c00a451775d92f340975b738aac636b5cba6738d96c111d9ec8b6d9891b06e8c` | `429` members; `426/426` blind baseline files byte-identical (`diff = 0`); `428/429` match `baseline_original_member_hashes.txt` (original TAR `72cd3fe3...`, sole diff `solver.log`: `dbef5fab...` -> `bb842387...` per `PROVENANCE`) |
| `originals/candidate_sanitized.tar.gz` | 191,700 | `b0dc23fcab0176cef036df831962c7379c33edcdc9d4a63ce795f63b16ecde53` | `452` members; `448/448` blind candidate files byte-identical (`diff = 0`); `451/452` match `candidate_original_member_hashes.txt` (original TAR `b51c429a...`, sole diff `solver.log`: `662ab548...` -> `fa9af048...` per `PROVENANCE`) |
| `candidate/source.tar.gz` | 12,398 | `885549ca060b09c75157ee40804d7e57e7e0d98ad15f1ab11cee57a07f4b690c` | Exact match to `SOURCE_SHA256` in `candidate/run.txt` and `comparison.json` |
| `solver.sha256` | 65 | `6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937` | Identical across baseline and candidate |
| `mini.msh` | 68,961 | `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b` | Byte-identical across baseline and candidate |

- `blind_inputs.zip` internal `SHA256SUMS`: `874/874 OK, 0 BAD` (`426` baseline + `448` candidate).
- Candidate metadata: `RELEASE = e551a022609e021927e402dcc406faabcdc7f5e7`, `PRIOR_SHA256 = 72cd3fe3...`, `CPU = 0`, `WALL_SECONDS = 1800`, `SOLVER_INVOCATIONS = 1`, `RETRIES = 0`, elapsed `16.0 s`, `SOLVER_RC = 1`, `READER_RC = 0`, `input_check.txt = Syntax OK`.

---

## 2. Independent Blind Audit Results (Items 1-3)

### 2.1 Deck Diff, Shared Assets & Step Classification
- **Exact deck diff (`baseline/mini.i` `1515` L -> `candidate/mini.i` `1523` L)**:
  - Exactly **`16` inline lines changed**: `formulation = penalty` -> `formulation = kinematic` exclusively on the `16` frictionless wall pairs (`floor_0..3`, `lid_0..3`, `left_0..3`, `right_0..3`), preserving `penalty = 1e11`, `normalize_penalty = false`, and `model = frictionless`.
  - All **`6` disk-disk pairs** (`inside_0_1..2_3`) unchanged (`formulation = penalty`, `penalty = 1e11`, `normalize_penalty = false`, `model = coulomb`, `friction_coefficient = 0.5`). `0` other inline diffs; identical `35`-time (`34`-interval) schedule.
  - Exactly **`8` lines appended**: `[Outputs]/[wall_trial_residuals]` (`type = TopResidualDebugOutput`, `num_residuals = 8`, `execute_on = NONLINEAR`).
- **Step classification (`35` scheduled times = `1` init + `32` original + `2` aux [`0.875, 1.375 mm`])**:
  - **`baseline`**: `19` saved rows (`1` init + `2` aux + `16` original -> **`16/32`**); last converged **`4.000 mm`** (Step `18`); failed Step `19` (`4.250 mm`, `DIVERGED_MAX_IT/30`, missing); `4.500..8.000 mm` (`15` original) unattempted.
  - **`candidate`**: `20` saved rows (`1` init + `2` aux + `17` original -> **`17/32`**); last converged **`4.250 mm`** (Step `19`); failed Step `20` (`4.500 mm`, `DIVERGED_FUNCTION_NANORINF/2`, `0` step-20 node CSVs, missing); `4.750..8.000 mm` (`14` original) unattempted.

### 2.2 Nodal Force Summations, Floor Transition & Penetration Comparison
- **32-node `fn` sum vs `mini.csv` `NodalSum` & nodal sanity**:
  - `baseline`: `418` CSVs / `13,376` records, all finite, `0` negative `fn`, max sum diff `1.818989e-12 N/m` (Step `10 = 2.000 mm`, `lid_3`).
  - `candidate`: `440` CSVs / `14,080` records, all finite, `0` negative `fn`, max sum diff `1.818989e-12 N/m` (Step `07 = 1.375 mm`, `lid_3`). Both `time` error `0.0 s`, `lid_y` error `2.602e-18 m`.
- **Floor reaction transition (original positions, `floor_1 = floor_3 = 0` throughout)**:

| Plate Drop | `baseline` `floor_fn` (N/m) | `baseline` `floor_fy` (N/m) | `candidate` `floor_fn` (N/m) | `candidate` `floor_fy` (MOOSE raw, N/m) |
|---:|---:|---:|---:|---:|
| `3.500 mm` | `0.000000` | `0.000000` | `0.000000` | `0.000000` |
| `3.750 mm` | `135.795444` | `-135.795444` | `114.484699` (`floor_0 57.155749 + floor_2 57.328950`) | `-114.484699` |
| `4.000 mm` | `243.358073` | `-243.358073` | `279.845839` (`floor_0 139.770716 + floor_2 140.075123`) | `-279.845839` |
| `4.250 mm` | Missing | Missing | `523.740445` (`floor_0 261.664794 + floor_2 262.075651`) | `-523.740445` |
| `4.500 mm` | Unattempted | Unattempted | Missing (`DIVERGED_FUNCTION_NANORINF/2`) | Missing |

- **Common-range (`19` saved positions, `0.000..4.000 mm`) lid max penetration**:
  - `baseline`: **`0.160245 um`** (`1.602451610e-6 D`, `1.6025x` limit) at `4.000 mm` (`lid_3:541`).
  - `candidate`: **`0.182777 um`** (`1.827773505e-6 D`, `1.8278x` limit) at `3.750 mm` (`lid_1:251`).
  - Change on common `19` positions: **`+0.022532 um` (`+14.0611%`)** — the hypothesis of reducing common-position lid max penetration is **not supported**.
- **Full-range penetration (`D = 0.100 m`, limit `1e-6 * D = 0.100 um`)**:
  - **First limit exceedance**: shifted from `1.000 mm` (`baseline`, `0.113927 um`) to **`1.750 mm`** (`candidate`, Step `09`, `lid_1:251` & `lid_3:541`, `0.115102 um` = `1.151020e-6 D`, `1.1510x`).
  - **Candidate complete exceedances**: `12` nodal records across `6` original positions (`1.750, 2.250, 2.750, 3.250, 3.750, 4.250 mm`), all on the same `2` top-plate contacts (`lid_1:251` and `lid_3:541`), alternating with `0.0000 um` on even original positions (`1.500, 2.000, 2.500, 3.000, 3.500, 4.000 mm`).
  - **Candidate global max**: Step `19` (`4.250 mm`), `lid_3:541`, **`0.200497 um`** (`2.004971729e-6 D`, **`2.0050x`** limit; `lid_1:251` `0.200497 um`, `2.004970789e-6 D`).
  - **Candidate disk-disk (`inside_*`) max**: Step `18` (`4.000 mm`), `inside_0_1:106`, **`0.052374 um`** (`5.237413805e-7 D`, **`0.5237x`** limit) — **strictly within limit** across the entire saved range. (Static walls dropped ~10x vs baseline: `floor_2:428` `0.000102 um`, `left_1:267` / `right_3:525` `0.002818 um`.)

### 2.3 Candidate Failure Log Audit (Step `20`, `4.500 mm`) & Diagnostic Boundary
- **Termination**: `Nonlinear solve did not converge due to DIVERGED_FUNCTION_NANORINF iterations 2`, `Solve Did NOT Converge!`, `Aborting as solve did not converge and input selected to abort`.
- **Printed finite nonlinear norms (`3` total)**: `0: 6.127960e+07` -> `1: 5.145838e+07` -> **`2: 7.293571e+04`** (last finite norm; followed by linear solve `0..18` down to `5.252559e-01`).
- **Top-8 assembled residual progression (`[DBG][0] Max 8 residuals`)**:
  - **Iter 0 (`6.127960e+07`)**: Top 6 on lid-contacting nodes of disks 3 & 1 (`541, 251, 249, 253, 543, 539` `disp_y` ~ `2.50e7`) + interior nodes `282, 572` (`~7.97e3`).
  - **Iter 1 (`5.145838e+07`)**: All 8 on vertical disk-disk interfaces (`disk_0` `108, 104`, `disk_1` `281, 285`, `disk_3` `575, 571`, `disk_2` `394, 398` `disp_y` ~ `±1.81e7`).
  - **Iter 2 (`7.293571e+04`)**: Concentrated in the disk 2 / disk 3 region (`394, 398, 400, 392, 391 [interior], 399 [interior], 573 [disk_3]` `disp_y` + `392` `disp_x`, max `43,585.90` at `394 disp_y`).
- **Exact error message**: `Cannot take square root of a number less than or equal to zero in the calculation of C3_test for the Rashid approximation for the rotation tensor. This zero or negative number may occur when elements become heavily distorted.`
- **What the log identifies vs cannot identify**:
  - *Identified*: Exact numerical exception (`C3_test <= 0` square root inside the Rashid incremental rotation tensor approximation) triggering `DIVERGED_FUNCTION_NANORINF` after Newton iter 2 (`7.293571e+04`), plus the pre-exception top-8 assembled residual DOFs at iters `0..2`.
  - *Not identifiable from log alone*: Exact element ID, quadrature point, or disk where `C3_test <= 0` occurred, and whether element distortion or a specific contact/constraint caused the failure.
- **Status**: Registered disposition = **`SCHEDULE_INCOMPLETE` / `TECHNICAL_INCOMPLETE`** (Registration Table Row 3); **`8.000 mm` reached: NO** (`4.250 mm`, `17/32`); **`49`-disk pressure qualification: ON HOLD**.

---

## 3. Reconciliation Against `compare_after/` & Findings (P1 / P2 / P3)

Full item-by-item reconciliation is in `tables/post_save_comparison.txt`: every metric in `compare_after/comparison.json` and `report.md` matches the sealed blind C# audit **100%** (including all `19` baseline and `20` candidate history rows, all `12 + 12` exceedances, `common_lid` `+14.0611%`, `group_peaks`, `finite_printed_norms`, all `3 x 8` `top_debug` entries, and `diagnostics`).

- **P1 (Critical): 0**
- **P2 (Substantive): 0**
- **P3 (Minor / Scope & Reporting Notes): 2**
  1. **Sanitized TAR provenance boundary**: Both `baseline_sanitized.tar.gz` (`428/429`) and `candidate_sanitized.tar.gz` (`451/452`) match their original member hash lists with only `solver.log` sanitized per `PROVENANCE`; unsanitized tarballs (`72cd3fe3...`, `b51c429a...`) are locally retained for path hygiene.
  2. **Status label alignment & lid odd/even alternation note**: `candidate/result.json` contains both `"status": "TECHNICAL_INCOMPLETE"` and `"assessment": "SCHEDULE_INCOMPLETE"` while `report.md`/`comparison.json` use `SCHEDULE_INCOMPLETE` (semantically aligned with Registration Table Row 3). Also noting the step-by-step alternation of `kinematic` lid penetration (`0.0000 um` on even original steps vs monotonically rising `0.1151..0.2005 um` on odd original steps, while static walls dropped ~10x) helps contextualize why `kinematic` did not lower the common-range lid peak.

---

## 4. Pre-Unblinding Seal (`tables/blind_pre_compare_sha256.txt`)

- `f483cf892ce07b6163ccd127345a88fc7a273ed3643f4ea8e095e04d4ef8f502  code/verify_moose_wall_kinematic8.cs`
- `e67b8faab1e62e1f0e30bb1d3d95f790971cc399467986758a44d6ff21b4503b  tables/blind_wk8_decks_steps.txt`
- `17b168fdb885e96afc980f79989828c2802401de01be6db729b74bf726e68d1a  tables/blind_wk8_reactions_penetration.txt`
- `f960dbf45769441d223729c19b81e2d4ce98585204e06c369fcc9629afff9c82  tables/blind_wk8_failure_disposition.txt`
