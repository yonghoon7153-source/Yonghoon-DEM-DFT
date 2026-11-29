# AGY Independent Review — `MOOSE_LID4X_QUARTER4500_20261129`

- **Verdict**: **PASS** (`P1 0 · P2 0 · P3 2`)
- **Registered Disposition**: **`ENDPOINT_CONVERGED`** (`SOLVER_RC = 0`, `READER_RC = 0`, original schedule completed **`18 / 32`** [`4.500 mm`], **`7`** auxiliary positions, `26` saved rows total)
- **Three-Way Status Separation**:
  1. **Endpoint convergence**: **`ENDPOINT_CONVERGED`** — `0..4.375 mm` prefix reproduced byte-for-byte (`484/484` reactions, `484/484` nodal CSVs, `68/68` norms), and all 4 quarter-steps (`4.40625, 4.43750, 4.46875, 4.50000 mm`) converged in `3` Newton iterations each with `0` cutbacks and `0` retries.
  2. **Penetration limit over saved range (`0..4.500 mm`, `18,304` nodal records)**: **PASS** — `0` exceedances `> 0.100 um`, `0` negative normal forces, global max penetration **`0.087404 um`** (`0.8740x` limit) at `Step 24 (4.46875 mm)` `lid_1:node 251`.
  3. **Time-step / quasi-static sensitivity**: **OPEN** — lid normal force drops from `43,010.468 N/m` (`4.375 mm`) to an **actual converged `0.000 N/m`** (`4.40625 mm`, physical separation, NOT missing) before spiking to `298.913 -> 88,331.984 -> 100,104.682 N/m` (`4.43750 -> 4.46875 -> 4.50000 mm`) under NewmarkBeta transient dynamics; quasi-static pressure-curve interpretability remains open, `8.000 mm` completion and **49-disk verification remain on HOLD**.
- **Request**: `PROMPT_AGY_MOOSE_LID4X_QUARTER4500.txt` (0 new physics runs during review)
- **Independent Verifier**: `code/verify_moose_lid4x_quarter4500.cs` (C# / .NET Framework, compiled and executed strictly against `blind_inputs.zip` before opening `originals/` or `compare_after/`)

---

## 1. Pre-Unblinding Cryptographic Commitment (`tables/blind_pre_compare_sha256.txt`)

Recorded prior to opening `originals/` or `compare_after/`:

```text
60ede790d2a38378291f24e14792776896ce9ea28d9c1200ef8bd6bca7ab5d38  code/verify_moose_lid4x_quarter4500.cs
a428ae9d359fb8d4a3aac7429187934efdecafdbb3ba4f4b926046fa9241ba2e  tables/blind_quarter4500_deck_prefix.txt
1f95e7c56aec4b19052c2f4cd81528d0068b14ae76309880599e5a9fc1d8bcd2  tables/blind_quarter4500_new_steps_and_penetration.txt
58c571ffd548a14f6a961eca54f6da40fab365635a442b609d0da7dcee75e882  tables/blind_quarter4500_disposition.txt
```

---

## 2. Independent Verification Summary

### 2.1 Item ① — Deck Diff, Shared Settings & `0..4.375 mm` Prefix Reproduction (`tables/blind_quarter4500_deck_prefix.txt`)
- **Controlled deck changes (`1,722 L -> 1,731 L`)**:
  - `dtmin`: `6.1355877347823065e-05` (`0.49 dt`) → `1.5338969336955766e-05` (`0.1225 dt` = `98%` of quarter-step).
  - `num_steps`: `22 -> 25`; `time_sequence`: `23 -> 26` points (preserves exact `22` prefix points `0..4.375 mm`, inserts `4.40625, 4.43750, 4.46875 mm` before `4.50000 mm`).
  - `Terminator` guards: `21 -> 22`, adding `[hs_guard_21]` at `4.375 mm` with `0.06 dt` time window (no overlap with `4.40625 mm` at `+0.125 dt`).
- **Identical shared configuration**: `[Contact]` (22 penalty pairs: `lid 4e11`, other `18` pairs `1e11`, disk `mu=0.5`, wall frictionless), `[Materials]`, `[Functions]` (lid velocity `-1.9965487463499918*t`), mesh (`68,961 B`, `dc1f1585...`), solver (`6f52be1d...`), `input_check = Syntax OK`, `end_time`, `nl_max_its = 60`, `bt`, `nl_rel_tol = 1e-6`, `nl_abs_tol = 2e-7`, `abort_on_solve_fail = true`.
- **Run execution**: `SOLVER_INVOCATIONS = 1`, `RETRIES = 0`, `auto_cutbacks = 0`, `guard_trips = 0`, `CPU = 0`, wall time `21 s`, `SOLVER_RC = 0`, `25` attempted / `25` converged steps.
- **Prefix (`0..4.375 mm`, `22` rows)**: `max_time_diff = 0.0 s` (`<= 1e-14`), `max_lid_y_diff = 0.0 m` (`<= 1e-12`), `484/484` reactions exact `0.0` diff (`<= 1e-7 N/m`), `484/484` nodal CSVs byte-identical, `68/68` printed nonlinear norms (Steps `1..21`) exact character match.

### 2.2 Item ② — Four New Quarter-Steps & Full `26`-Row / `18,304`-Record Audit (`tables/blind_quarter4500_new_steps_and_penetration.txt`)

| Step | Drop (`mm`) | Iters / Final `\|R\|` | `lid` (`fn` / `fy`) | `floor` (`fn` / `fy`) | `inside` (`fn` / `fy`) | `left` / `right` (`fn`) | Step Max Pen (`um`) |
|---:|---:|---|---:|---:|---:|---:|---:|
| `22` | `4.40625` | `3` / `2.518883e-03` | **`0.000`** / `0.000` *(actual 0)* | `644.118` / `-644.118` | `31,497.356` / `-19.683` | `2,426.618` / `2,426.701` | `0.086384` (`inside_0_1:106`) |
| `23` | `4.43750` | `3` / `1.587550e-04` | `298.913` / `+298.913` | `812.042` / `-812.042` | `13,105.198` / `-5.663` | `2,840.466` / `2,840.404` | `0.051329` (`inside_2_3:573`) |
| `24` | `4.46875` | `3` / `9.945089e-05` | `88,331.984` / `+88,331.984` | `713.129` / `-713.129` | `18,003.520` / `-9.647` | `2,438.481` / `2,438.627` | **`0.087404`** (`lid_1:251`) |
| `25` | `4.50000` | `3` / `5.768100e-02` | `100,104.682` / `+100,104.682` | `938.261` / `-938.261` | `11,356.149` / `-7.612` | `2,799.470` / `2,799.359` | `0.062571` (`lid_1:249`) |

- **Step `22` (`4.40625 mm`) actual zero vs missing**: Step `22` converged in `3` iterations (`SOLVER_RC = 0`), saved its CSV row and all `22/22` nodal CSVs; `lid = 0.000000 N/m` is an **actual converged zero** (all lid-disk contacts physically open, `0` active lid nodes), strictly distinct from missing/non-converged data.
- **Full saved range (`26` rows, `572` pair-step files, `18,304` nodal records)**:
  - Max 32-node Kahan sum vs `mini.csv` diff: `3.637979e-12 N/m` (Step `18` `lid_1`; `0.0` on Steps `22..25`; decimal max in `comparison.json` `4.4e-12 N/m`, both `<< 1e-7 N/m`).
  - Negative nodal normal forces: **`0 / 18,304`**.
  - Penetration exceedances (`> 0.100 um`): **`0 / 18,304`**.
  - Global max penetration: **`0.087404 um`** (`0.8740x` limit) at `Step 24 (4.46875 mm)` `lid_1:node 251`.
  - Group peaks: `lid 0.087404 um` (`4.46875 mm lid_1:251`), `inside 0.086384 um` (`4.40625 mm inside_0_1:106`), `left 0.029008 um` (`2.750 mm left_1:267`), `right 0.029008 um` (`2.750 mm right_3:525`), `floor 0.004702 um` (`4.500 mm floor_2:428`).

### 2.3 Item ③ — Unblinding Reconciliation & Provenance (`tables/post_save_comparison.txt`)
- 100% match with `compare_after/{comparison.json, report.md}` on every reaction, penetration, iteration count, and disposition (`ENDPOINT_CONVERGED`, `18/32` original, `7` auxiliary).
- **Sanitized TAR audit**:
  - `baseline_sanitized.tar.gz` (`217,219 B`, `9ff7511b...`): `492/492` blind diff=0, `495/496` original member hash match (sole diff `solver.log`: `a60a635a... -> 063498cf...`; original TAR `2523d565...`).
  - `candidate_sanitized.tar.gz` (`229,991 B`, `08a50a42...`): `580/580` blind diff=0, `581/582` original member hash match (sole diff `solver.log`: `50110ed2... -> a53d2fd3...`; original TAR `0bd3fc81...`).

---

## 3. Findings Classification (`P1 0 · P2 0 · P3 2`)

- **P1 (Critical): 0**
- **P2 (Major): 0**
- **P3 (Minor / Informational): 2**
  1. **P3-1 (Sanitized TAR provenance & member-hash boundary)**: Both sanitized TARs match original member hashes on all physical, nodal, mesh, and deck files (`495/496` and `581/582`), differing strictly on path-redacted `solver.log` per `originals/PROVENANCE.txt`.
  2. **P3-2 (Dynamic lid unloading/re-impact signature & `Step 22` unprojected boundary node zero)**: Across `4.375 -> 4.500 mm`, lid force drops to an actual converged `0.000 N/m` at `4.40625 mm` while `inside` surges to `31,497 N/m` (`0.086384 um`), then rebounds to `88,332` / `100,105 N/m` (`lid_1:251` peaking at `0.087404 um` = `87.4%` of limit). *(At `Step 22`, `lid_1`/`lid_3` max `pen` printed `0.000000 um` in blind Table 2 solely due to unprojected lateral ring nodes `267`/`525` carrying `pen=0`, while all crown/shoulder nodes had negative penetration / open gap.)* This transient oscillation validates keeping quasi-static pressure-curve interpretability open and holding 49-disk qualification and 8 mm completion.
