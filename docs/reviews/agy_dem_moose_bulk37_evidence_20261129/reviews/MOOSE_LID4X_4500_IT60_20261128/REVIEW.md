# AGY Independent Review: MOOSE_LID4X_4500_IT60_20261128

- **Overall Verdict**: `PASS` (`P1 0 · P2 0 · P3 2`)
- **Registered Disposition**: `SCHEDULE_INCOMPLETE` (Registration Table Row 3: `0..4.250 mm` prefix reproduced byte-for-byte across all `21` rows / `462` reactions / `462` raw nodal CSVs / `62` printed nonlinear norms; `4.500 mm` matched iters `0..30` character-for-character and still failed at `DIVERGED_MAX_IT iterations 60`, `|R| = 3,316.580`, `-0.6129%` over iters `50..60`; `4.500 mm` reactions & penetration missing; `8.000 mm` incomplete [`17/32`]; `49`-disk on hold)
- **Scope**: Single-variable iteration-limit control on the `4x` moving-lid (`4e11`) / other `18` pairs (`1e11`) full-perimeter penalty deck, raising `nl_max_its` from `30` to `60` and truncating the schedule at `4.500 mm` (`22` times / `21` intervals) while preserving all `21` prefix `Terminator` guards (`0..4.250 mm`).
- **Blinding Protocol**: All independent C# checks (`code/verify_moose_lid4x_4500_it60.cs`) executed strictly on `blind_inputs.zip` (`940` data files) and sealed in `tables/blind_pre_compare_sha256.txt` before opening `originals/` or `compare_after/`.
- **Execution Policy**: Read-only independent audit; zero new physics or WSL solver runs.

---

## 1. Archive Integrity, Provenance & Blind-to-Raw Fidelity

| Artifact | Size (B) | SHA-256 | Check |
|---|---:|---|---|
| `AGY_MOOSE_LID4X_4500_IT60_20261128.zip` | 1,229,355 | `edced7641b86f3ab9944825abe9556b5f98a98cb384a39bc59d236b08d10721d` | Outer `SHA256SUMS` `10/10 OK` |
| `originals/baseline_sanitized.tar.gz` | 209,525 | `fa9a9237c4ac529682de977c659695893afc2e2b5ea04f9698f7a0213ca58fe7` | `474` members; `470/470` blind baseline files byte-identical (`diff = 0`); `473/474` match `baseline_original_member_hashes.txt` (original TAR `f82a1793...`, sole diff `solver.log`: `35ede693...` -> `37be06fa...` per `PROVENANCE`) |
| `originals/candidate_sanitized.tar.gz` | 215,739 | `b67fd7944be5a9fe5d362eb6563cf8c4c75572126c5c4469ef8016b70ddbb1d6` | `476` members; `470/470` blind candidate files byte-identical (`diff = 0`); `475/476` match `candidate_original_member_hashes.txt` (original TAR `83f2af7e...`, sole diff `solver.log`: `3921b792...` -> `700c76e7...` per `PROVENANCE`) |
| `candidate/source.tar.gz` | 15,972 | `d8af6ee9588e65e6ee257574fc3fe73ef104075bf8847c2634080c6710637619` | Exact match to `SOURCE_SHA256` in `candidate/run.txt` |
| `solver.sha256` | 65 | `6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937` | Identical across baseline and candidate |
| `mini.msh` | 68,961 | `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b` | Byte-identical across baseline and candidate |

- `blind_inputs.zip` internal `SHA256SUMS`: `940/940 OK, 0 BAD` (`470` baseline + `470` candidate).
- Candidate metadata: `RELEASE = 714c9d40d7ddbe7d2d8474e1548d33a3f716402f`, `PRIOR_SHA256 = f82a1793...`, `NL_MAX_ITS = 60`, `CPU = 0`, `WALL_SECONDS = 300`, `SOLVER_INVOCATIONS = 1`, `RETRIES = 0`, elapsed `45.0 s`, `SOLVER_RC = 1`, `READER_RC = 0`, `input_check.txt = Syntax OK`.

---

## 2. Independent Blind Audit Results (Items 1-3)

### 2.1 Deck Diff, Schedule & Byte-for-Byte Prefix Reproduction (`0..4.250 mm`)
- **Exact deck diff (`baseline/mini.i` `1722` L -> `candidate/mini.i` `1722` L)**:
  - Exactly **`4` lines changed** across the entire file (`0` tail diffs; all `21` `Terminator` guards byte-identical): `L651` (`nl_max_its = 30 -> 60`), `L653` (`end_time = 0.0022538893719608473` [`4.500 mm`]), `L655` (`num_steps = 35 -> 21`), `L658` (`time_sequence` truncated cleanly at `4.500 mm`, first `22` times identical to `baseline`).
  - All `22` contacts (`lid_0..3 = 4e11`, other `18 = 1e11`, `formulation = penalty`, `normalize_penalty = false`, `inside_*` Coulomb `mu = 0.5`, walls `frictionless`), plate speed, `bt`, tolerances (`1e-6`, `2e-7`), and `TopResidualDebugOutput` are **100% unchanged**.
- **Prefix reproduction (`0..4.250 mm`, rows `0..20`)**:
  - `mini.csv` is **byte-identical** to `baseline/mini.csv` (`21` rows, `462/462` reactions, `max_force_diff = 0.0 N/m`).
  - All **`462/462` raw nodal CSVs** are **byte-identical** (`diff = 0`); `0` step-21 nodal CSVs exist.
  - All **`62/62` prefix printed nonlinear residuals** (Steps `0..20`) match identically; `0` guard trips.

### 2.2 Step `21` (`4.500 mm`) Non-Converged Iteration Statistics *(Separate from Physical Reactions)*
- **Common iterations `0..30` match**: All **`31/31` printed nonlinear norms** (`0..30`) match `baseline/solver.log` **character-for-character** (`EXACT = True`).
- **Trajectory across `0..60`**: Strictly monotonically decreasing at every step (`61` norms `0..60`), terminating at `Nonlinear solve did not converge due to DIVERGED_MAX_IT iterations 60`, `Solve Did NOT Converge!`, `Aborting as solve did not converge and input selected to abort`.
  - Key norms: `iter 0 = 2.449569e+08`, `iter 30 = 3.916558e+03`, `iter 32 = 3.386975e+03`, `iter 40 = 3.350166e+03`, `iter 50 = 3.337031e+03`, `iter 59 = 3.316937e+03`, **`iter 60 = 3.316580e+03`**.
  - Reduction rates: **`30 -> 60`: `-15.3190%`** (`-599.978`), of which `30 -> 32` accounts for `-13.5216%`, followed by stagnation (`32 -> 60`: `-2.0784%`, `40 -> 50`: `-0.3921%`, **`50 -> 60`: `-0.6129%`** [`-20.451`]).
- **Terminal iter `60` top-8 assembled residuals (`62.9775%` of `|R|^2`)**: Largest component is **`node 281` (`disk_1`, `disp_y`, `+1,211.062592`)**, followed by `281 disp_x (+1041.52)`, `285 disp_x (-984.39)`, `398 disp_y (-930.29)`, `106 disp_y (+899.06)`, `571 disp_y (+863.92)`, `285 disp_y (+734.75)`, `108 disp_x (-668.51)` — all on vertical disk-disk interfaces (`inside_0_1`, `inside_2_3`).
- **`4.500 mm` endpoint data**: Reactions and penetration are **MISSING** (strictly separated from the non-converged iteration statistics above).

### 2.3 Saved Physical State (`0..4.250 mm`) & Registered Disposition
- **Row classification**: `21` saved rows = `1` initial (`0.000 mm`) + `3` auxiliary (`0.875, 1.375, 4.125 mm`) + **`17` original** (`0.250..4.250 mm`, **`17/32` complete**).
- **32-node sum & sanity (`462` CSVs / `14,784` records)**: All finite, `32` unique nodes/file, max `32`-node sum diff **`3.637979e-12 N/m`** (Step `18 = 4.000 mm` `lid_1`), **`0` negative nodal normal forces**, **`0` penetration exceedances** (`> 0.100 um`).
- **Last converged (`4.250 mm`, Step `20`) group sums (`fn` / raw MOOSE `fy`)**: `lid` `26,717.868251 / +26,717.868251`, `floor` `471.229350 / -471.229350`, `inside` `14,629.729630 / +1.358568`, `left` `2,218.592085 / 0.0`, `right` `2,218.628520 / 0.0 N/m` (first positive original floor: `3.750 mm`, `135.259265 N/m`).
- **Saved-range penetration peaks**: Global (`inside`) max **`0.062086 um`** (`4.250 mm` `inside_0_1:106`, `0.6209x` limit); `lid` max **`0.040357 um`** (`4.000 mm` `lid_3:541`, `0.4036x` limit); `left`/`right` `0.029008 um` (`2.750 mm`); `floor` `0.002357 um` (`4.250 mm`).
- **Disposition & status**: **`SCHEDULE_INCOMPLETE`** (Registration Table Row 3); **`8.000 mm`: NOT COMPLETED (`17/32`)**; **`49`-disk pressure qualification: ON HOLD**.

---

## 3. Reconciliation Against `compare_after/` & Findings (P1 / P2 / P3)

Full item-by-item reconciliation is in `tables/post_save_comparison.txt`: every metric in `compare_after/comparison.json`, `report.md`, and unblinded `result.json` matches the sealed blind C# audit **100%**.

- **P1 (Critical): 0**
- **P2 (Substantive): 0**
- **P3 (Minor / Scope & Diagnostic Notes): 2**
  1. **Sanitized TAR provenance boundary**: Both `baseline_sanitized.tar.gz` (`473/474`) and `candidate_sanitized.tar.gz` (`475/476`) match `originals/*_original_member_hashes.txt` and `originals/PROVENANCE` with only `solver.log` sanitized; unsanitized first-author tarballs (`f82a1793...`, `83f2af7e...`) remain locally retained for path hygiene.
  2. **Plateau onset inside `30..60`**: While `report.md` tabulates `30->50 (-14.80%)` and `50->60 (-0.61%)`, nearly all of the `30->60 (-15.32%)` drop occurred in just `30->32` (`3,916.558 -> 3,386.975`, `-13.52%`), followed by 28 near-stagnant iterations (`32->60`: `-2.08%`). This reinforces moving directly to the proposed `4.250 -> 4.375 -> 4.500 mm` half-step control after first-author GO.

---

## 4. Pre-Unblinding Seal (`tables/blind_pre_compare_sha256.txt`)

- `ce59a3ab16b3fafd055c9320596a3aca7f2492cca6cb4adcc21503119bca408b  code/verify_moose_lid4x_4500_it60.cs`
- `6855dd92b93e442e33659ae4ffe2df44da7446b6ee56854aeb48bcb3385c9912  tables/blind_it60_deck_prefix.txt`
- `2df2bb778fbf79deb16f3d1c85b24e1e9084f9691f10764430c9887a78c4a0f8  tables/blind_it60_step21_residuals.txt`
- `dddef54f19279b45c8d81eeec2b6f5de7acd9bdfdf1245e1271c74439c64448d  tables/blind_it60_physical_disposition.txt`
