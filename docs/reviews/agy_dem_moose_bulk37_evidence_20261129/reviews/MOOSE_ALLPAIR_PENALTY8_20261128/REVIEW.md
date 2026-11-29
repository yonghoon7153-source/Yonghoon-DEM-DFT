# AGY Independent Review: MOOSE_ALLPAIR_PENALTY8_20261128

- **Overall Verdict**: `PASS` (`P1 0 · P2 0 · P3 2`)
- **Registered Disposition**: `TECHNICAL_INCOMPLETE` (`16/32` original steps complete; registered penetration limit `1e-6 * D = 0.100 um` exceeded at `6` saved positions)
- **Scope**: 2x2 disk full-perimeter uniform penalty contact (`formulation = penalty`, `normalize_penalty = false`, `penalty = 1e11`, `patch_update_strategy = iteration`, no normal smoothing; all `6` unordered disk-disk pairs Coulomb `mu = 0.5`; all `16` disk-wall pairs frictionless) targeting `8.000 mm` compression (`35` times / `34` intervals including `0.875, 1.375 mm` auxiliary ticks).
- **Blinding Protocol**: All independent C# checks (`code/verify_moose_allpair_penalty8.cs`) executed strictly on `blind_inputs.zip` (`426` data files) and sealed in `tables/blind_pre_compare_sha256.txt` before opening `originals/` or `compare_after/`.
- **Execution Policy**: Read-only independent audit; zero new physics or WSL solver runs.

---

## 1. Archive Integrity, Provenance & Blind-to-Raw Fidelity

| Artifact | Size (B) | SHA-256 | Check |
|---|---:|---|---|
| `AGY_MOOSE_ALLPAIR_PENALTY8_20261128.zip` | 560,164 | `fe7d12c851b3c66700c340e54466b4e507f23c434e6df61022b7219099f17930` | Outer `SHA256SUMS` `8/8 OK` |
| `originals/observed_sanitized.tar.gz` | 209,918 | `c00a451775d92f340975b738aac636b5cba6738d96c111d9ec8b6d9891b06e8c` | `429` members; `426/426` blind files byte-identical (`diff = 0`; only `accepted_history.json`, `result.json`, `source.tar.gz` withheld from blind ZIP) |
| First-author original TAR (provenance) | - | `72cd3fe3d0e9badab6cf6bb22b3b6854709539cab0a7db9cb75a55ddbe501458` | `428/429` members match `originals/original_member_hashes.txt` byte-for-byte; sole difference is `solver.log` (`dbef5fabb5e6...` -> `bb8423874a5a...`, 1 input path sanitized to `<run>/mini.i` per `originals/PROVENANCE`) |
| `source.tar.gz` | 49,895 | `52349858ab04946469456999e0fdcb282eea50ab12bbde68116bf7f7e7e9d6dc` | Exact match to `SOURCE_SHA256` in `run.txt` and `report.md` |
| `solver.sha256` | 65 | `6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937` | Identical pinned MOOSE binary |
| `mini.msh` | 68,961 | `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b` | Merged closed-perimeter m13 mesh (`844` nodes, `640` elems) |

- `blind_inputs.zip` internal `SHA256SUMS`: `426/426 OK, 0 BAD`.
- Pinned release commit: `c031627b48cddcddb232040b747021e7bbb687f5`; `input_check.txt = Syntax OK`; `CPU = 0`, `SOLVER_INVOCATIONS = 1`, `WALL_SECONDS = 1800`, `RETRIES = 0`, elapsed `30.0 s`, `SOLVER_RC = 1`, `READER_RC = 0`.

---

## 2. Independent Blind Audit Results (Items 2-4)

### 2.1 Contact Setup, Full-Perimeter Sampling, Schedule & Step Classification
- **Contact pairs (`22` total)**: `6` unordered disk-disk pairs (`inside_0_1, inside_0_2, inside_0_3, inside_1_2, inside_1_3, inside_2_3`, including diagonals `inside_0_3` and `inside_1_2`) + `16` disk-wall pairs (`floor_0..3`, `lid_0..3`, `left_0..3`, `right_0..3`). All `22/22` pairs obey the registered primary/secondary rule (odd `row + col` primary, smaller ID on tie; walls `1000..1003` always primary).
- **Contact parameters**: `formulation = penalty`, `normalize_penalty = false`, `penalty = 1e11`, no normal smoothing, `patch_update_strategy = iteration`, `line_search = bt`, `abort_on_solve_fail = true` across all `22/22` pairs; Coulomb `mu = 0.5` on `6/6` `inside_*` pairs; `frictionless` on `16/16` wall pairs.
- **Schedule & registered limit**: `35` times (`34` intervals, max error `0.0 s` vs `ticks * dt`, `dt = 0.00012521607622004708 s`, `v = 1.9965487463499918 m/s`): `33` original positions (`0.000..8.000 mm` at `0.250 mm`) + `2` auxiliary positions (`0.875, 1.375 mm`). Diameter `D = 0.100 m`, registered penetration limit `1e-6 * D = 1e-7 m = 0.100 um`.
- **Full-perimeter sampling**: `418` nodal CSV files (`22` pairs x `19` saved steps `0000..0018`) = `13,376` nodal records; `32` unique consistent perimeter node IDs per disk across all steps/pairs; `100%` finite; `0` step-19 nodal files.
- **Step classification**:
  - **Initial row**: Step `00` (`0.000 mm`, all forces `0`).
  - **Converged saved rows (`19` total)**: `1` initial (`0.000 mm`) + `2` auxiliary (`Step 04 = 0.875 mm`, `Step 07 = 1.375 mm`) + `16` non-zero original positions (`0.250..4.000 mm` -> **`16/32` original steps complete**).
  - **Last converged position**: Step `18` (`4.000 mm`, `t = 0.0020034572195207533 s`, `lid_y = -0.004 m`).
  - **Failed attempted position**: Step `19` (`4.250 mm`, `t = 0.00212867 s`, `dt = 0.000125216 s`), `DIVERGED_MAX_IT` at `30` Newton updates (`31` printed norms `0..30`, final printed `|R| = 725.2120`, `Aborting as solve did not converge`) -> **`4.250 mm` endpoint reaction MISSING**.
  - **Unattempted positions**: `4.500..8.000 mm` (`15` original steps `18..32`, unmeasured / missing). **`8.000 mm` reached: NO**.

### 2.2 Nodal Force Summations, `mini.csv` Reconciliation & Floor Transition
- **32-node `fn` sum vs `mini.csv` `NodalSum`**: All `418/418` `(step, pair)` cells verified; maximum absolute difference `1.818989e-12 N/m` (at Step `10 = 2.000 mm`, `lid_3`). `mini.csv` time error `0.0 s`, `lid_y` error `2.602e-18 m`.
- **Nodal sanity (`13,376` records)**: `0` negative nodal normal forces (`min fn = 0.0`), `0` invalid `ms` codes, `0` non-zero `fn` at `ms = 0`.
- **Original-position contact groups (`0.250..4.000 mm`)**: Positive reactions observed in all three primary groups (and both side walls):
  - `lid`: first positive at `0.250 mm` (`fn = +7296.437837 N/m`, raw MOOSE `fy = +7296.437837 N/m`).
  - `inside`: first positive at `1.000 mm` (`fn = 181.342419 N/m`, raw MOOSE `fy = -0.000396 N/m`); `left`/`right` also first positive at `1.000 mm` (`182.156296` / `182.154442 N/m`).
  - `floor`: first positive at `3.750 mm` (`fn = 135.795444 N/m`, raw MOOSE `fy = -135.795444 N/m`).

| Step | Type | Plate Drop | `floor_0` (N/m) | `floor_2` (N/m) | `floor` Sum `fn` (N/m) | `floor` Sum `fy` (MOOSE raw, N/m) | Status |
|---:|---|---:|---:|---:|---:|---:|---|
| 16 | ORIG | `3.500 mm` | `0.000000` | `0.000000` | `0.000000` | `0.000000` | Last zero before first positive |
| 17 | ORIG | `3.750 mm` | `67.797326` | `67.998118` | `135.795444` | `-135.795444` | First positive on original positions (`floor_1 = floor_3 = 0`) |
| 18 | ORIG | `4.000 mm` | `121.557958` | `121.800114` | `243.358073` | `-243.358073` | Last converged position (`floor_1 = floor_3 = 0`) |
| 19 | ORIG | `4.250 mm` | Missing | Missing | Missing | Missing | Failed `DIVERGED_MAX_IT/30` |

*(First floor contact onset between `3.500` and `3.750 mm` is unmeasured and not interpolated.)*

### 2.3 Full-Perimeter Positive Penetration Analysis (`D = 0.1 m`, Limit `1e-6 * D = 0.100 um`)
- **First limit exceedance**: Step `05` (`1.000 mm`, ORIG), simultaneously at `lid_1:251` (`0.113927 um`, `1.139266e-6 D`, `1.1393x` limit) and `lid_3:541` (`0.113927 um`, `1.139266e-6 D`, `1.1393x` limit).
- **Complete exceedance set**: **`12` nodal exceedances across `6` saved positions**, ALL on the exact same `2` top-plate contacts (`lid_1:251` and `lid_3:541`):

| Step | Type | Plate Drop | `lid_1:251` (`um` / `pen/D` / ratio) | `lid_3:541` (`um` / `pen/D` / ratio) |
|---:|---|---:|---|---|
| 05 | ORIG | `1.000 mm` | `0.113927 um` (`1.139266e-6 D`, `1.1393x`) | `0.113927 um` (`1.139266e-6 D`, `1.1393x`) |
| 07 | AUX | `1.375 mm` | `0.157595 um` (`1.575950e-6 D`, `1.5759x`) | `0.157595 um` (`1.575950e-6 D`, `1.5759x`) |
| 09 | ORIG | `1.750 mm` | `0.117276 um` (`1.172758e-6 D`, `1.1728x`) | `0.117276 um` (`1.172758e-6 D`, `1.1728x`) |
| 11 | ORIG | `2.250 mm` | `0.100996 um` (`1.009958e-6 D`, `1.0100x`) | `0.100996 um` (`1.009958e-6 D`, `1.0100x`) |
| 16 | ORIG | `3.500 mm` | `0.129684 um` (`1.296835e-6 D`, `1.2968x`) | `0.129683 um` (`1.296834e-6 D`, `1.2968x`) |
| 18 | ORIG | `4.000 mm` | `0.160245 um` (`1.602450e-6 D`, `1.6025x`) | `0.160245 um` (`1.602452e-6 D`, `1.6025x`) |

- **Global maximum**: Step `18` (`4.000 mm`), `lid_3:541`, **`0.160245 um`** (`1.6024516102941533e-6 D`, **`1.6025x`** limit; `lid_1:251` nearly identical at `0.160245 um`, `1.6024500198996705e-6 D`).
- **Disk-disk (`inside_*`) maximum**: Step `18` (`4.000 mm`), `inside_0_1:106`, **`0.052215 um`** (`5.221539554630451e-7 D`, **`0.5222x`** limit; `inside_2_3` `0.052209 um`) — **strictly within limit** across the entire saved range. (Other walls: `left_1:267` / `right_3:525` max `0.029158 um` = `0.2916x`; `floor_2:428` max `0.001218 um` = `0.0122x`.)
- **Status & causality**: `8.000 mm` NOT reached; penetration limit EXCEEDED; **49-disk pressure qualification ON HOLD**. Because no failed-step (`4.250 mm`) nodal trace is exported, whether lid penetration caused the `4.250 mm` non-convergence is **undetermined**.

---

## 3. Reconciliation Against `compare_after/`

Detailed item-by-item reconciliation is in `tables/post_save_comparison.txt`: every metric in `compare_after/comparison.json` (`19` rows, `16` original completed, `418` CSVs, `13,376` records, `max_sum_error = 1.8189894035458565e-12`, `min_normal_force = 0.0`, `first_floor`, `last`, `first_exceedance`, all `6` `exceedance_positions` / `12` points, `max_penetration`, `peak_penetration_by_pair`, all `19` `history` entries, `failed_mm = 4.25`, `last_printed_residual = 725.212`) matches our sealed blind C# output **100%**. `compare_after/report.md` accurately frames scope, missing endpoints, non-interpolation, non-causal limit, and 49-disk hold.

---

## 4. Findings (P1 / P2 / P3)

- **P1 (Critical): 0**
- **P2 (Substantive): 0**
- **P3 (Minor / Scope & Reporting Notes): 2**
  1. **Sanitized TAR provenance boundary**: `originals/observed_sanitized.tar.gz` matches `428/429` hashes of `originals/original_member_hashes.txt` and differs solely in `solver.log` (one input path sanitized to `<run>/mini.i` per `originals/PROVENANCE`). The unsanitized first-author TAR digest (`72cd3fe3...`) is therefore verified via provenance + `428/429` exact member matches rather than direct hashing of the unsanitized tarball.
  2. **Signed `force_y` omitted from `report.md` table**: `comparison.json` records raw MOOSE `floor_y_N_per_m` (`-135.795444` at `3.750 mm`, `-243.358073` at `4.000 mm`), whereas `report.md` tabulates only compressive `fn` sums. Adding raw `force_y` alongside `fn` in `report.md` would directly mirror the registration (`Section 2`).

---

## 5. Pre-Unblinding Seal (`tables/blind_pre_compare_sha256.txt`)

- `cfe71c587d9c6df692e9903457b37659aecac686ec3d9bbe4ba69858565c998d  code/verify_moose_allpair_penalty8.cs`
- `65d28d43c95420e0dc5fdcb4c4f300be3d4e949de3a6737215e3ca549a1fb849  tables/blind_allpair_deck_steps.txt`
- `4eb70251c66186678730bd23b3d5f2c2ab5107356e509845ac009d73525b99c9  tables/blind_allpair_reactions.txt`
- `3080074ec0b4e01e9498c15a0ca20fba516e9ceda3cb29d43dd5ab06efdfb3ae  tables/blind_allpair_penetration_disposition.txt`
