# AGY Independent Review: MOOSE_LID4X_SPLIT4250_20261128

- **Overall Verdict**: `PASS` (`P1 0 · P2 0 · P3 2`)
- **Registered Disposition**: `ENDPOINT_CONVERGED` (Registration Table Row 5: `4.000 mm` prefix reproduced byte-for-byte across all `19` rows / `418` reactions / `418` raw nodal CSVs; both `4.125 mm` [AUX midpoint] and `4.250 mm` [ORIG `17/32`] converged in `3` Newton updates each; `0` penetration exceedances and `0` negative nodal normal forces across all `21` saved rows / `14,784` records; `8.000 mm` open / not attempted; `49`-disk on hold)
- **Scope**: Local 2x2 interval-splitting control on the moving-lid `4x` (`4e11`) / other `18` pairs (`1e11`) full-perimeter penalty deck, splitting the previously failing `4.000 -> 4.250 mm` step into two `0.125 mm` (`0.50 * dt`) half-steps (`4.125 mm` and `4.250 mm`) with `19` `Terminator` prefix guards (`1e-14 s`, `1e-12 m`, `1e-7 N/m`).
- **Blinding Protocol**: All independent C# checks (`code/verify_moose_lid4x_split4250.cs`) executed strictly on `blind_inputs.zip` (`896` data files) and sealed in `tables/blind_pre_compare_sha256.txt` before opening `originals/` or `compare_after/`.
- **Execution Policy**: Read-only independent audit; zero new physics or WSL solver runs.

---

## 1. Archive Integrity, Provenance & Blind-to-Raw Fidelity

| Artifact | Size (B) | SHA-256 | Check |
|---|---:|---|---|
| `AGY_MOOSE_LID4X_SPLIT4250_20261128.zip` | 1,132,484 | `4850bd4f75e9ddd5453a33b84cadc6d8bc8643b735afd22d30257af65e9d92b5` | Outer `SHA256SUMS` `10/10 OK` |
| `originals/baseline_sanitized.tar.gz` | 183,051 | `4c8179f5929d1feda8d7c602b15937b1ceb8f03b937911e0291a729dd495e7b6` | `430` members; `426/426` blind baseline files byte-identical (`diff = 0`); `429/430` match `baseline_original_member_hashes.txt` (original TAR `b6eb1cea...`, sole diff `solver.log`: `c83db2fd...` -> `224d7a57...` per `PROVENANCE`) |
| `originals/candidate_sanitized.tar.gz` | 202,075 | `4f16904aae1c60701cca88a4b0f8be972cee4b4ffcce9a9667660899a015f22a` | `474` members; `470/470` blind candidate files byte-identical (`diff = 0`); `473/474` match `candidate_original_member_hashes.txt` (original TAR `20f429b0...`, sole diff `solver.log`: `bf909aa9...` -> `94c3de98...` per `PROVENANCE`) |
| `candidate/source.tar.gz` | 13,448 | `ccbada9c11595c48f30495e856c100d3e808e4cf35d0dbf3b9507352e37eb556` | Exact match to `SOURCE_SHA256` in `candidate/run.txt` |
| `solver.sha256` | 65 | `6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937` | Identical across baseline and candidate |
| `mini.msh` | 68,961 | `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b` | Byte-identical across baseline and candidate |

- `blind_inputs.zip` internal `SHA256SUMS`: `896/896 OK, 0 BAD` (`426` baseline + `470` candidate).
- Candidate metadata: `RELEASE = 26bac345c3f2efc486b7252a034d8bd66eedf6ba`, `PRIOR_SHA256 = b6eb1cea...`, `CPU = 0`, `WALL_SECONDS = 300`, `SOLVER_INVOCATIONS = 1`, `RETRIES = 0`, elapsed `17.0 s`, `SOLVER_RC = 0`, `READER_RC = 0`, `input_check.txt = Syntax OK`.

---

## 2. Independent Blind Audit Results (Items 1-3)

### 2.1 Deck Diff, Prefix Guards & Exact `0..4.000 mm` Reproduction
- **Exact deck diff (`baseline/mini.i` `1523` L -> `candidate/mini.i` `1704` L)**:
  - Exactly **`3` inline lines changed**: `L653` (`end_time = 0.0021286732957408005` = `4.250 mm`), `L655` (`num_steps = 20`), `L658` (`time_sequence` = `21` times / `20` intervals, retaining `0.875, 1.375 mm` and ending with `16.5 * dt = 4.125 mm` and `17 * dt = 4.250 mm`, max schedule error `0.0 s`).
  - Exactly **`181` lines appended**: `hs_clock` (`TimePostprocessor`) + **`19` `Terminator` guards** (`hs_guard_0..18`, `fail_mode = HARD`, checking `time <= 1e-14 s`, `lid_y <= 1e-12 m`, and all `22` reactions `<= 1e-7 N/m`).
  - All `22` contacts (`lid_0..3 = 4e11`, other `18 = 1e11`, `formulation = penalty`, `normalize_penalty = false`, `inside_*` Coulomb `mu = 0.5`, walls `frictionless`), plate speed (`-1.9965487463499918*t`), materials, `bt`, tolerances, `dtmin`, and `TopResidualDebugOutput` are **100% unchanged**.
- **Execution & row classification**: `20/20` steps converged (`0` failed, `0` guard trips, `0` aborts). Saved **`21` rows (`462` reactions)**: `1` initial (`0.000 mm`) + `3` auxiliary (`0.875, 1.375, 4.125 mm`) + **`17` original** (`0.250..4.250 mm` -> **`17/32` original steps complete**). `4.500..8.000 mm` (`15` original steps) are outside this local test.
- **Exact prefix reproduction (`0..4.000 mm`, rows `0..18`)**:
  - `candidate/mini.csv` header + first `19` rows match `baseline/mini.csv` **line-for-line (`max_t_diff = 0`, `max_lidy_diff = 0`, `max_force_diff = 0.0 N/m` across all `418/418` reactions)**.
  - All **`418/418` prefix raw nodal CSV files** (`mini_nodes_<pair>_0000..0018.csv`) are **byte-identical** to `baseline/` (`diff = 0`).

### 2.2 New Positions (`4.125 mm` & `4.250 mm`): Convergence, Reactions & 32-Node Check
- **Step `19` (`4.125 mm`, AUX midpoint, `dt = 6.2608e-05 s = 0.50 * dt`)**: Converged in **`3` Newton updates** (`1.225183e+08 -> 6.763789e+03 -> 4.900212e+02 -> 1.600362e-01`), `32`-node sum max error **`0.000e+00 N/m`**.
- **Step `20` (`4.250 mm`, ORIG `17/32`, `dt = 6.2608e-05 s = 0.50 * dt`)**: Converged in **`3` Newton updates** (`1.000070e+08 -> 8.340312e+07 -> 6.382365e+02 -> 8.914387e-02`), `32`-node sum max error **`0.000e+00 N/m`**.
- **All `21` rows (`462` CSVs / `14,784` nodal records)**: `100%` finite, `32` unique nodes per file, `0` negative nodal normal forces (`min fn = 0.0`), `0` invalid `ms`, overall max `32`-node sum error **`3.637979e-12 N/m`** (at Step `18 = 4.000 mm`, `lid_1`).

| Plate Drop | Type | `lid` `fn` / `fy` (N/m) | `floor` `fn` / raw `fy` (N/m) | `inside` `fn` / raw `fy` (N/m) | `left` / `right` `fn` (N/m) | Lid Max Pen (`um`) | Global Max Pen (`um`) |
|---:|---|---:|---:|---:|---:|---:|---:|
| `4.125 mm` | AUX | `8,676.323948` / `+8,676.323948` | `404.896416` / `-404.896416` | `11,829.777567` / `+0.558012` | `2,478.174244` / `2,478.166566` | `0.005423` (`lid_1:249`) | `0.046778` (`inside_0_1:106`) |
| `4.250 mm` | ORIG (`17/32`) | `26,717.868251` / `+26,717.868251` | `471.229350` / `-471.229350` | `14,629.729630` / `+1.358568` | `2,218.592085` / `2,218.628520` | `0.023078` (`lid_3:541`) | `0.062086` (`inside_0_1:106`) |

*(Full 22-pair table for both `4.125 mm` and `4.250 mm` is recorded in `tables/blind_s4250_new_steps_reactions.txt`. Original-position first positive floor reaction remains `3.750 mm` at `135.259265 N/m`.)*

### 2.3 Full Saved-Range Penetration Audit (`0.000..4.250 mm`, `D = 0.1 m`, Limit `0.100 um`)
- **Total exceedances (`> 1e-6 * D = 0.100 um`) across all `21` rows (`14,784` records)**: **`0` (`within_limit = True`)**.
- **Negative nodal normal forces**: **`0`**.
- **Peak penetration by contact group (full `0.000..4.250 mm` range)**:
  - **Global max (`inside` max)**: Step `20` (`4.250 mm`), `inside_0_1:106`, **`0.062086 um`** (`6.208640e-7 D`, **`0.6209x`** limit; `fn = 6208.6403 N/m`).
  - **`lid` max**: Step `18` (`4.000 mm`), `lid_3:541`, **`0.040357 um`** (`4.035718e-7 D`, **`0.4036x`** limit).
  - **`left` / `right` max**: Step `13` (`2.750 mm`), `left_1:267` / `right_3:525`, **`0.029008 um`** (`2.900814e-7 D`, **`0.2901x`** limit).
  - **`floor` max**: Step `20` (`4.250 mm`), `floor_2:428`, **`0.002357 um`** (`2.356985e-8 D`, **`0.0236x`** limit).
- **Disposition & Status**: Registered disposition = **`ENDPOINT_CONVERGED`** (Registration Table Row 5); **`8.000 mm`: OPEN / NOT ATTEMPTED** (`17/32` original steps verified); **`49`-disk pressure qualification: ON HOLD**.

---

## 3. Reconciliation Against `compare_after/` & Findings (P1 / P2 / P3)

Full item-by-item reconciliation is in `tables/post_save_comparison.txt`: every metric in `compare_after/comparison.json`, `report.md`, and unblinded `result.json` matches the sealed blind C# audit **100%**.

- **P1 (Critical): 0**
- **P2 (Substantive): 0**
- **P3 (Minor / Scope & Reporting Notes): 2**
  1. **Sanitized TAR provenance boundary**: Both `baseline_sanitized.tar.gz` (`429/430`) and `candidate_sanitized.tar.gz` (`473/474`) match `originals/*_original_member_hashes.txt` and `originals/PROVENANCE` with only `solver.log` sanitized; unsanitized first-author tarballs (`b6eb1cea...`, `20f429b0...`) remain locally retained for path hygiene.
  2. **Status field & lateral sums in summary**: `candidate/result.json` includes `"status": "MINI_CONTACT_OBSERVED"` alongside `"assessment": "ENDPOINT_CONVERGED"`, and `report.md` omits `left`/`right` wall sums (`2478.17`/`2478.17` at `4.125 mm`; `2218.59`/`2218.63 N/m` at `4.250 mm`) which are present in `comparison.json` and `result.json`.

---

## 4. Pre-Unblinding Seal (`tables/blind_pre_compare_sha256.txt`)

- `62f249d9ccf89db119c31d1548186de5b3639389f0acbec645745a588e0ad833  code/verify_moose_lid4x_split4250.cs`
- `8c01db93109942fe313e010dd007e7f910e1c6fd10911a557807ab239ee790e9  tables/blind_s4250_deck_prefix.txt`
- `ea00f0d01bff4fb657aaa3b8a27e1fcd62f8cc39fbe1003879277d4c3597f427  tables/blind_s4250_new_steps_reactions.txt`
- `f56cf338a7702c70dae47fcf51112a1497b913f8c82c07699b693b7127cafe09  tables/blind_s4250_penetration_disposition.txt`
