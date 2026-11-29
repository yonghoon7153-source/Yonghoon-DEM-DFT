# AGY Independent Review — `MOOSE_LID4X_EIGHTH4500_20261129`

- **Verdict**: **PASS** (`P1 0 · P2 0 · P3 2`)
- **Three-Way Registered & Technical Verdicts**:
  1. **Endpoint Convergence**: **`ENDPOINT_CONVERGED`** (`SOLVER_RC = 0`, `29/29` attempted steps converged, `0` cutbacks, `0` retries, `0` guard trips; original schedule **`18 / 32`** [`4.500 mm`], **`11`** auxiliary positions, `30` saved rows).
  2. **Penetration Limit (`0.100 um` over saved range `0..4.500 mm`, `21,120` nodal records)**: **EXCEEDED (NOT MET)** — `2` disk-disk nodes at the eighth-only auxiliary step `Step 22 (4.390625 mm)` exceed `0.100 um`: `inside_0_1:node 106` (`0.101975 um`) and `inside_2_3:node 573` (`0.101968 um`). `0` negative normal forces.
  3. **Time-Step Sensitivity & Quasi-Static Scope**: **STRONG TIME-STEP SENSITIVITY CONFIRMED** — halving `dt` over `4.375..4.500 mm` flips the `4.500 mm` lid reaction from `100,104.682 N/m` to an **actual converged `0.000 N/m`** (`Delta = -100,104.682 N/m`, `-100.00%`) and increases the floor reaction at all 4 common positions (`+5.20%` at `4.500 mm`, up to `+32.14%` [`+229.219 N/m`] at `4.46875 mm`). A quasi-static pressure curve **cannot** be established from these transient NewmarkBeta plate reactions; `8.000 mm` full completion and **49-disk qualification remain on HOLD**.
- **Request**: `PROMPT_AGY_MOOSE_LID4X_EIGHTH4500.txt` (0 new physics runs during review)
- **Independent Verifier**: `code/verify_moose_lid4x_eighth4500.cs` (C# / .NET Framework, compiled and executed strictly against `blind_inputs.zip` before opening `originals/` or `compare_after/`)

---

## 1. Pre-Unblinding Cryptographic Commitment (`tables/blind_pre_compare_sha256.txt`)

Recorded prior to opening `originals/` or `compare_after/`:

```text
849eefc39262b2d924a8d72cd065febb225727e0b9e065f32eb5354b800cfcbc  code/verify_moose_lid4x_eighth4500.cs
e7440a2d993a19208083c564ceea81d64bc51cf329fdf4db9e8a1d2e31ad8e37  tables/blind_eighth4500_deck_prefix.txt
32845c9cef9de4eac006800cdc2e4c380d173077cf2147800da535092c8a5468  tables/blind_eighth4500_paired_4positions.txt
4f6d4b78234e6bd77e5bc204b26e3e9aa0ab5df9f292bef81933fa7066a03f32  tables/blind_eighth4500_penetration_disposition.txt
```

---

## 2. Independent Verification Summary

### 2.1 Item ① — Deck Diff, Shared Settings & `0..4.375 mm` Prefix Reproduction (`tables/blind_eighth4500_deck_prefix.txt`)
- **Single-purpose deck diff (`1,731 L -> 1,731 L`)**: exactly **3 lines** changed:
  - `dtmin`: `1.5338969336955766e-05` (`0.1225 dt`) → `7.6694846684778832e-06` (`0.06125 dt`).
  - `num_steps`: `25 -> 29`; `time_sequence`: `26 -> 30` points (exact `22` prefix points `0..4.375 mm`, followed by `8` uniform `0.015625 mm` steps to `4.50000 mm`).
- **Identical shared configuration**: all `22` `Terminator` guards (`UserObjects` byte-identical, including `hs_guard_21` with `0.06 dt < 0.0625 dt`), all `22` `[Contact]` pairs (`lid 4e11`, other `18` pairs `1e11`, disk `mu=0.5`, wall frictionless), `[Materials]`, `[Functions]` (lid velocity), mesh (`68,961 B`, `dc1f1585...`), solver (`6f52be1d...`), `end_time`, `nl_max_its = 60`, `bt`, `nl_rel_tol = 1e-6`, `nl_abs_tol = 2e-7`, `abort_on_solve_fail = true`.
- **Prefix (`0..4.375 mm`, `22` rows)**: `max_time_diff = 0.0 s`, `max_lid_y_diff = 0.0 m`, `484/484` reactions exact `0.0` diff, `484/484` nodal CSVs byte-identical, `68/68` printed nonlinear norms (Steps `1..21`) exact character match.
- **Run accounting**: `SOLVER_INVOCATIONS = 1`, `SOLVER_RC = 0`, `RETRIES = 0`, `auto_cutbacks = 0`, `guard_trips = 0`, wall time `31 s`, `29` attempted / `29` converged, last attempted = last converged = `4.50000 mm`.

### 2.2 Item ② — Direct Paired Comparison at the Four Common Positions (`tables/blind_eighth4500_paired_4positions.txt`)
- Eighth-only auxiliary steps (`4.390625, 4.421875, 4.453125, 4.484375 mm`) are excluded from paired comparison; `time_diff = 0.0` and `lid_y_diff = 0.0` at all 4 matched positions (`N/m`; `Delta = eighth - quarter`; `lid fy = +fn`, `floor fy = -fn`):

| Drop (`mm`) | Lid 4-split | Lid 8-split | Lid `Delta` (`%`) | Floor 4-split | Floor 8-split | Floor `Delta` (`%`) |
|---:|---:|---:|---:|---:|---:|---:|
| `4.40625` | `0.000` *(actual 0)* | `0.000` *(actual 0)* | `0.000` (`UNDEFINED`) | `644.118` | `791.107` | `+146.989` (`+22.82%`) |
| `4.43750` | `298.913` | `48,740.543` | `+48,441.630` (`+16,205.94%`) | `812.042` | `875.352` | `+63.311` (`+7.80%`) |
| `4.46875` | `88,331.984` | `23,254.171` | `-65,077.813` (`-73.67%`) | `713.129` | `942.347` | **`+229.219` (`+32.14%`)** |
| `4.50000` | `100,104.682` | **`0.000` *(actual 0)*** | **`-100,104.682` (`-100.00%`)** | `938.261` | `987.079` | `+48.818` (`+5.20%`) |

- **Max `|Delta|` by plate**:
  - **Lid**: `100,104.681722 N/m` (`-100,104.682 N/m`, `-100.00%`) at **`4.50000 mm`** (8-split converged in `5` Newton iterations with `|R| = 2.346e-4` and saved an actual `0.000 N/m` lid force — NOT missing).
  - **Floor**: `229.218666 N/m` (`+229.219 N/m`, `+32.1427%`) at **`4.46875 mm`**; floor increased at all 4 common positions (`+5.20%` at `4.50000 mm`).

### 2.3 Item ③ — Full `30`-Row / `21,120`-Record Penetration Audit & Provenance (`tables/blind_eighth4500_penetration_disposition.txt`, `tables/post_save_comparison.txt`)
- **Nodal sums & negative force**: across all `660` pair-step files (`21,120` nodal records), max 32-node Kahan sum vs `mini.csv` error = `3.638e-12 N/m` (Step `18` `lid_1`; decimal max `3.1e-12 N/m` in `comparison.json`, both `<< 1e-7 N/m`); negative nodal normal forces = **`0 / 21,120`**.
- **Penetration limit (`0.100 um`) exceedances**: **`2 / 21,120`**, both at eighth-only auxiliary `Step 22 (4.390625 mm)`:
  - `inside_0_1:node 106`: **`0.101975 um`** (`1.0197x` limit, `fn = 10,197.490 N/m`) — global peak.
  - `inside_2_3:node 573`: **`0.101968 um`** (`1.0197x` limit, `fn = 10,196.813 N/m`).
  - Group peaks: `inside 0.101975 um` (`4.390625 mm`), `lid 0.060927 um` (`4.43750 mm lid_3:541`), `left 0.029166 um` (`4.46875 mm left_1:267`), `right 0.029166 um` (`4.46875 mm right_3:525`), `floor 0.004955 um` (`4.50000 mm floor_2:428`).
- **Unblinding & sanitized TAR audit**: 100% match with `compare_after/{comparison.json, paired_plates.csv, report.md}`.
  - `baseline_sanitized.tar.gz` (`229,991 B`, `08a50a42...`): `580/580` blind diff=0, `581/582` original member hashes match (sole diff `solver.log`: `50110ed2... -> a53d2fd3...`; original TAR `0bd3fc81...`).
  - `candidate_sanitized.tar.gz` (`266,549 B`, `938d6182...`): `668/668` blind diff=0, `669/670` original member hashes match (sole diff `solver.log`: `0558e1d8... -> 5e5e97ff...`; original TAR `1a5a1e2b...`).

---

## 3. Findings Classification (`P1 0 · P2 0 · P3 2`)

- **P1 (Critical): 0**
- **P2 (Major): 0**
- **P3 (Minor / Informational): 2**
  1. **P3-1 (Sanitized TAR provenance & member-hash boundary)**: Both sanitized TARs match original member hashes on all physical, nodal, mesh, and deck files (`581/582` and `669/670`), differing strictly on path-redacted `solver.log` per `originals/PROVENANCE.txt`.
  2. **P3-2 (High-frequency transient bounce & nonlinear iteration surge in 8-split)**: Across `Steps 22..29`, lid force oscillates `0 -> 0 -> 0 -> 48,741 -> 81,182 -> 23,254 -> 5,650 -> 0 N/m` (`Step 23` requiring `17` Newton iterations), while `inside` surges to `44,640 N/m` at `4.390625 mm` (driving both `> 0.100 um` exceedances) and `55,768 N/m` (`0.093790 um`) at `4.50000 mm`. This decisively confirms transient NewmarkBeta time-step sensitivity and supports holding quasi-static pressure claims, 8 mm completion, and 49-disk qualification.
