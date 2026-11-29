# AGY Independent Review — `MOOSE_LID4X_SPLIT4500_20261128`

- **Verdict**: **PASS** (`P1 0 · P2 0 · P3 2`)
- **Registered Disposition**: **`MIDPOINT_ONLY`** (original schedule completed **`17/32`**, last original converged `4.250 mm`; auxiliary midpoint `4.375 mm` converged and added; target endpoint `4.500 mm` did not converge — reactions and penetration missing; 49-disk verification remains on **HOLD**)
- **Request**: `PROMPT_AGY_MOOSE_LID4X_SPLIT4500.txt` (half-step `4.250 -> 4.375 -> 4.500 mm` control on moving-lid `4x` penalty `2x2` deck; 0 new physics runs)
- **Independent Verifier**: `code/verify_moose_lid4x_split4500.cs` (C# / .NET Framework, compiled and executed strictly against `blind_inputs.zip` before unblinding `originals/` or `compare_after/`)

---

## 1. Pre-Unblinding Cryptographic Commitment (`tables/blind_pre_compare_sha256.txt`)

Recorded prior to opening `originals/` or `compare_after/`:

```text
c1b1fca30e2bedae83cb5bd959f9fc8fd51e74d950fb3fd319fa569efd06f47f  code/verify_moose_lid4x_split4500.cs
c4bfaf79b4e0769db96e1c1ed1bafc5f2051002eb1ca307ebbc413b1d42f3ccf  tables/blind_split4500_deck_prefix.txt
2f6f3f425227ceee73d38cf155d0dd398152e7d0b52dd98c4bb0979bf4272d0f  tables/blind_split4500_physical_state.txt
a416ac380b215537064b6d18b5790a204833291d9b1bf2a9da0c0ec50121a2c7  tables/blind_split4500_endpoints_disposition.txt
```

---

## 2. Independent Verification Summary

### 2.1 Item ① — Deck Diff, Shared Settings, Schedule & Common Prefix (`tables/blind_split4500_deck_prefix.txt`)
- **Single-variable deck diff** (`baseline/mini.i` vs `candidate/mini.i`, both `1,722` lines): exactly **2 lines** changed:
  - `L655`: `num_steps = 21` → `num_steps = 22`
  - `L658`: `time_sequence` inserts one midpoint `t = 0.0021912813338508239 s` (`4.375 mm`, tick `17.5`) between `4.250 mm` (`0.0021286732957408005 s`) and `4.500 mm` (`0.0022538893719608473 s`).
- **Identical shared settings**: mesh (`68,961 B`, SHA-256 `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b`), solver (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`), `input_check = Syntax OK`, `nl_max_its = 60`, `end_time = 0.0022538893719608473`, `nl_rel_tol = 1e-6`, `nl_abs_tol = 2e-7`, `line_search = bt`, `abort_on_solve_fail = true`, all `21` `Terminator` guard blocks byte-identical, and all `22` `[Contact]` blocks identical (`penalty`, `normalize_penalty = false`, `lid_* = 4e11` [4/4], other `18` pairs `= 1e11` [18/18], `coulomb` `0.5` / `frictionless`). Both runs executed on `CPU=0`, `WALL_SECONDS=300`, `SOLVER_INVOCATIONS=1`, `RETRIES=0`, `SOLVER_RC=1`, `READER_RC=0` (candidate wall time `28.0 s`).
- **Schedules and counts**:
  - Common prefix: `21` positions (`0.000 .. 4.250 mm` = 1 initial + 3 baseline auxiliary `[0.875, 1.375, 4.125 mm]` + 17 original `17/32`).
  - Candidate auxiliary positions: `4` (`0.875, 1.375, 4.125, 4.375 mm`).
  - Baseline: `21` attempted, `20` converged, `21` CSV rows saved (`0..20`), `462` nodal CSVs, `0` guard trips.
  - Candidate: `22` attempted, `21` converged, `22` CSV rows saved (`0..21`), `484` nodal CSVs, `0` guard trips.
- **Common prefix reconciliation (`0..4.250 mm`)**: `max_time_diff = 0.0 s` (`<= 1e-14`), `max_lid_y_diff = 0.0 m` (`<= 1e-12`), `462/462` reactions exact zero diff (`<= 1e-7 N/m`), `462/462` raw nodal CSVs byte-identical, `62/62` printed nonlinear norms (Steps `1..20`) exact character match.

### 2.2 Item ② — Saved Physical State (`0..4.375 mm`) vs Missing `4.500 mm` (`tables/blind_split4500_physical_state.txt`)
- **Saved range (`22` rows, `484` pair-step files, `15,488` nodal records)**:
  - Max 32-node `fn` sum vs `mini.csv` difference: `3.637979e-12 N/m` (Step `18` `lid_1` and Step `21` `lid_1`; well within `1e-7 N/m`).
  - Negative nodal normal forces: **`0 / 15,488`** (`min = 0.0 N/m`).
  - Penetration exceedances (`> 0.100 um` = `1e-6 * D`): **`0 / 15,488`**.
  - Global max penetration over saved range: **`0.062086 um`** (`0.6209x` limit) at Step `20` (`4.250 mm`, `inside_0_1:node 106`).
  - Lid max penetration over saved range: **`0.040357 um`** (`0.4036x` limit) at Step `18` (`4.000 mm`, `lid_3:node 541`).
  - Group peaks: `inside 0.062086 um` (`4.250 mm`, `inside_0_1:106`), `lid 0.040357 um` (`4.000 mm`, `lid_3:541`), `left 0.029008 um` (`2.750 mm`, `left_1:267`), `right 0.029008 um` (`2.750 mm`, `right_3:525`), `floor 0.003488 um` (`4.375 mm`, `floor_2:428`).
- **Added converged midpoint (`Step 21`, `4.375 mm`, tick `17.5`, auxiliary)**:
  - Converged in **5 nonlinear iterations** (`|R|`: `1.224843e+08 -> 1.424857e+07 -> 1.663714e+04 -> 1.550221e+04 -> 5.083815e+02 -> 5.764651e-02`), `20` active pair-node combinations.
  - 5-group sums (`fn` / signed `fy`, in `N/m`):
    - `lid`: `43,010.467654` / `+43,010.467654` (`lid_1 = 21,505.269188`, `lid_3 = 21,505.198466`)
    - `floor`: `696.813632` / `-696.813632` (`floor_0 = 348.033410`, `floor_2 = 348.780221`)
    - `inside`: `18,210.638013` / `+4.747054` (`inside_0_1 = 7,697.572505`, `inside_2_3 = 7,691.747418`, `inside_1_3 = 2,363.147008`, `inside_0_2 = 458.171082`)
    - `left`: `2,824.030132` / `0.000000` (`left_0 = 459.394278`, `left_1 = 2,364.635854`)
    - `right`: `2,824.017092` / `0.000000` (`right_2 = 459.302163`, `right_3 = 2,364.714929`)
  - Step `21` max penetration: overall `0.057942 um` (`inside_0_1:node 106`), lid `0.020117 um` (`lid_1:node 251`).
- **Last attempt (`Step 22`, `4.500 mm`, tick `18`)**: `0` CSV row saved (22 total rows `0..21`), `0/22` nodal CSVs (`*_0022.csv`) — **reactions and penetration are missing** and strictly separated from converged physical results.

### 2.3 Item ③ — Endpoint Termination & Candidate Step 22 Non-Converged Diagnostic (`tables/blind_split4500_endpoints_disposition.txt`)
- **Baseline Step `21` (`4.500 mm`)**: `DIVERGED_MAX_IT iterations 60` (`|R|`: `2.449569e+08 -> 3.916558e+03 [iter 30] -> 3.316580e+03 [iter 60]`), no CSV row or nodal CSVs saved.
- **Candidate Step `22` (`4.500 mm`)**: `DIVERGED_LINE_SEARCH iterations 21`, `22` printed nonlinear norms (`iter 0..21`):
  - Drops from `1.225145e+08` (iter `0`) to `6.856301e+03` (iter `1`), then `6.856232e+03 .. 6.856211e+03` (iters `2..7`), and remains **identical at printed precision (`6.856210e+03`) from iter `8` through iter `21`** (`14` consecutive printed norms).
  - Terminal `[DBG]` top-4 residual components (preceding iter `21`, all `disp_y`):
    - `node 249`: `+3,409.65901608225` (`24.731683%` of `|R|_21^2`)
    - `node 253`: `+3,409.47156583432` (`24.728964%`)
    - `node 543`: `+3,409.46239386934` (`24.728831%`)
    - `node 539`: `+3,409.45789231822` (`24.728766%`)
  - Combined top-4 squared-norm share: `46,499,107.898884 / 47,007,615.564100 = 0.98918244` (**`98.9182%`** ≈ `98.92%`); top-8 share `99.6428%`.
  - **Prior converged (`4.375 mm`, Step `21`) lid contact state of the 4 nodes**: all 4 were active in lid contact (`ms = 2`):
    - `lid_1`: `node 249` (`fn = 6,729.378788 N/m`, `pen = 0.016823 um`), `node 253` (`fn = 6,729.278512 N/m`, `pen = 0.016823 um`)
    - `lid_3`: `node 539` (`fn = 6,729.293678 N/m`, `pen = 0.016823 um`), `node 543` (`fn = 6,729.371660 N/m`, `pen = 0.016823 um`)
  - Note on self-audit of blind Table 3 line 60: the automated table printed `at_4.250mm=4/4, at_4.375mm=4/4` alongside an inaccurate static parenthetical `(all 4 newly entered lid contact at 4.375 mm)`. The table's own numerical rows (lines 54–59) prove all 4 nodes were already in lid contact at `4.250 mm` (`ms = 2`, `fn ≈ 2,063.9 N/m`, `pen ≈ 0.005160 um`) and jumped ~3.26x in force at `4.375 mm` while adjacent crown nodes (`251`, `541`) unloaded slightly (`9,231 -> 8,047 N/m`). The sealed blind table is preserved unmodified; this clarification is logged here and in `tables/post_save_comparison.txt`.
  - Failure cause at `4.500 mm` and contact state at `4.500 mm` remain undetermined, matching the author report.

---

## 3. Unblinding Reconciliation & Provenance (`tables/post_save_comparison.txt`)

- Every metric in `compare_after/comparison.json`, `compare_after/report.md`, and `candidate/result.json` matches our independent blind computation with **0 numerical discrepancies** and **0 disposition discrepancies**.
- **Sanitized TAR audit**:
  - `baseline_sanitized.tar.gz` (`215,739 B`, SHA-256 `b67fd7944be5a9fe5d362eb6563cf8c4c75572126c5c4469ef8016b70ddbb1d6`): `470/470` blind files `diff = 0`; `475/476` match `baseline_original_member_hashes.txt` (original TAR `83f2af7ed498dd2f72972b9bc20645ce4175a31778d0c4d0396da6c3e637486f`; sole difference `solver.log`: `3921b792... -> 700c76e7...`).
  - `candidate_sanitized.tar.gz` (`217,219 B`, SHA-256 `9ff7511b38ee80dddb4b6a71ca8c6f5c2d709fab705a150e7d54d03ff9db0a13`): `492/492` blind files `diff = 0`; `495/496` match `candidate_original_member_hashes.txt` (original TAR `2523d565083a20f96f7a49fd0d10bc9a34a5aa6d6aadf0825ed670bb48a696fb`; sole difference `solver.log`: `a60a635a... -> 063498cf...`).
  - `candidate/source.tar.gz` (`15,275 B`): SHA-256 `e55fd65df84908f3e99284c104508441c1e10b87effec36365a017d6eec2f437` matches `run.txt` `SOURCE_SHA256` and original member hashes.

---

## 4. Findings Classification (`P1 0 · P2 0 · P3 2`)

- **P1 (Critical): 0**
- **P2 (Major): 0**
- **P3 (Minor / Informational): 2**
  1. **P3-1 (Sanitized TAR provenance boundary)**: Both `originals/*_sanitized.tar.gz` repacks match original member hashes on all physical/config files (`475/476` and `495/496`), with only `solver.log` differing due to local path redaction (`<run>/mini.i`) as documented in `originals/PROVENANCE`.
  2. **P3-2 (Sub-digit drift on Step 22 plateau & prior `4.250 -> 4.375 mm` lid load shift)**: Across candidate Step `22` iters `8..21`, the printed global norm stays flat at `6.856210e+03` while the top `[DBG]` component (`node 249 disp_y`) drifts by only `-3.898e-4` (`3409.6594059 -> 3409.6590161`) before `DIVERGED_LINE_SEARCH` at iter `21`. The four dominant shoulder nodes (`249, 253, 539, 543`) were already active on the lid at `4.250 mm` (`~2,064 N/m`) and jumped ~3.26x (`~6,729 N/m`) at `4.375 mm` while the two crown nodes (`251, 541`) unloaded from `9,231` to `8,047 N/m`; nevertheless, the `4.500 mm` contact state and failure mechanism remain unconfirmed without converged data.
