# AGY Independent Review — `MOOSE_LID4X_STRESS_INERTIA_20261129`

- **Verdict**: **PASS** (`P1 0 · P2 0 · P3 2`)
- **Pre-Registered Diagnostic Disposition**: **`SIGNED_SUM_REPRODUCED`** (window `iter 8..21`: `56/56` sign matches, `56/56` within magnitude tolerance, `max |E| = 5.002221e-12 N/m`; stress term negative `[-3,499.887, -3,499.823] N/m`, inertia term positive `[+6,909.312, +6,909.482] N/m`, `|I| > |S|` in `56/56` rows)
- **Physical Calculation Status**: Unchanged — `4.500 mm` converged physical reactions & penetration remain **MISSING** (`DIVERGED_LINE_SEARCH/21`); line-search failure cause remains **UNDETERMINED**; last converged position is auxiliary midpoint `4.375 mm` (`floor = 696.813632 N/m`, `lid = 43,010.467654 N/m`, max saved penetration `0.062086 um <= 0.100 um`); original schedule completed **`17/32`** (`4.250 mm`); 49-disk verification remains on **HOLD**.
- **Request**: `PROMPT_AGY_MOOSE_LID4X_STRESS_INERTIA.txt` (signed `StressDivergenceTensors` + `InertialForce` residual decomposition at `4.500 mm` on the moving-lid `4x` penalty `2x2` deck; 0 new physics runs during review)
- **Independent Verifier**: `code/verify_moose_lid4x_stress_inertia.cs` (C# / .NET Framework, compiled and executed strictly against `blind_inputs.zip` before unblinding `originals/` or `compare_after/`)

---

## 1. Pre-Unblinding Cryptographic Commitment (`tables/blind_pre_compare_sha256.txt`)

Recorded prior to opening `originals/` or `compare_after/`:

```text
2d1a2d04394b9956e39d70eaaa83af8b9763d87f5a9e06b07b41a08c6bd798bf  code/verify_moose_lid4x_stress_inertia.cs
0dc298980f91e1be6d84b12db51149b25f6057fde8eefdb7d009c9330936f593  tables/blind_stress_inertia_deck_invariance.txt
7a3662d6a490345858a6cff1269d80acc3667a63d8f972f6afbbac1d71f8addb  tables/blind_stress_inertia_88rows.csv
887270b91f37dbe9f571b70ece3a881c1d00c8617222d26ed084e42f61c727d5  tables/blind_stress_inertia_window_disposition.txt
```

---

## 2. Independent Verification Summary

### 2.1 Item 1 — Deck Diff, Instrumented Kernels & Full Trajectory Invariance (`tables/blind_stress_inertia_deck_invariance.txt`)
- **Deck changes (`1,815 L -> 1,845 L`)**: `[Contact]`, `[Executioner]`, `[UserObjects]` (21 `Terminator` guards), `[Materials]`, and `[BCs]` are 100% byte-identical. Only read-only instrumentation was added:
  - `kernel[stress_y]`: `type = StressDivergenceTensors`, `variable = disp_y`, `component = 1`, `use_displaced_mesh = true`, **`save_in = ry_stress`**.
  - `kernel[inertia_y]`: `type = InertialForce`, `variable = disp_y`, `block = 1`, **`save_in = ry_inertia`**.
  - `[AuxVariables]` `ry_stress`, `ry_inertia`; `[VectorPostprocessors]` `parts_lid_1` (`boundary = 2001`), `parts_lid_3` (`boundary = 2003`, `execute_on = NONLINEAR_CONVERGENCE`, `outputs = node_iterations`).
  - `[Outputs/wall_trial_residuals]` (`type = TopResidualDebugOutput`): `num_residuals = 8 -> 1688` (verified in log: `1,688` DOFs per `[DBG]` block on all `22` Step `22` iterations). *(Note: sealed Table 1 line 9 queried `[Debug]` rather than `[Outputs/wall_trial_residuals]`; the actual line 1522 change and `1,688`-DOF output were directly verified.)*
- **Shared pins & run metadata**: mesh (`68,961 B`, `dc1f1585...`), solver (`6f52be1d...`), `geometry.json`, `input_check = Syntax OK` all identical; `SOLVER_INVOCATIONS = 1`, `RETRIES = 0`, `CPU = 0`, `WALL_SECONDS = 300` (wall time `35.0 s`), `SOLVER_RC = 1`, offline `READER_RC = 0`.
- **Exact trajectory & prior-observation invariance**:
  - `mini.csv` (`22` rows, `484` reactions): byte-identical, max diff `0.0`.
  - Saved nodal CSVs: `484 / 484` byte-identical (`diff = 0`); `0 / 22` Step `22` nodal files.
  - Prior contact observer files (`trace/iter_observe_lid_{1,3}_*`): `180 / 180` byte-identical (`diff = 0`).
  - Full solver log across Steps `0..22`: `23 / 23` step statuses matched, `0` guard trips, **`90 / 90`** printed nonlinear norms exact character match (including `22 / 22` on Step `22`), identical `DIVERGED_LINE_SEARCH iterations 21`, and **`88 / 88`** baseline-printed signed target `disp_y` components across Step `22` match with `max_abs_diff = 0.0` (and `176 / 176` across all baseline top-8 Step `22` entries).

### 2.2 Item 2 & 3 — 88-Row Joined Table, Window `8..21` Decomposition & Iter `0` Cross-Check (`tables/blind_stress_inertia_88rows.csv`, `tables/blind_stress_inertia_window_disposition.txt`)
- **Sign convention (verified from deck & log)**: native MOOSE weak-form residual for `disp_y` (`+y` upward, units `N/m`): `R = S + I + F_contact_y`, where `S = ry_stress`, `I = ry_inertia`, `R` is the `[DBG]` signed `disp_y` residual at the same step/iteration/node, and `E = R - (S + I)`.
- **Registered open-plateau window (`iter 8..21`, `56` rows)**:
  - Open & zero contact force: `56 / 56` (`ms = 0`, `fn = 0.0 N/m`).
  - Sign reproduction (`sign(S + I) == sign(R)`): **`56 / 56`**.
  - Magnitude tolerance (`|E| <= 1e-7 + 1e-9 * max(|R|, |S| + |I|)` ≈ `1.051e-5 N/m`): **`56 / 56`**.
  - Maximum `|E|`: **`5.002221e-12 N/m`** (at `iter 13`, `lid_1`, `node 253`; `~2.1e6x` below tolerance).
  - Signed term ranges across `56` rows:
    - Stress term `S`: **`[-3,499.886543, -3,499.823040] N/m`** (`56/56` negative).
    - Inertia term `I`: **`[+6,909.311794, +6,909.482105] N/m`** (`56/56` positive).
    - Solver residual `R`: **`[+3,409.457892, +3,409.659065] N/m`** (`56/56` positive).
    - Dominant magnitude: **`|I| > |S|` in `56 / 56` rows** (`|I|/|S| ≈ 1.9742`).
- **Final recorded iteration (`iter 21`) four-node table (`N/m`)**:

| Pair | Node | `ms` | `fn` | Stress `S` | Inertia `I` | `S + I` | Solver `R` | `E = R - (S + I)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `lid_1` | `249` | `0` | `0.0` | `-3,499.823062` | `+6,909.482078` | `+3,409.659016` | `+3,409.659016` | `-2.2737e-12` |
| `lid_1` | `253` | `0` | `0.0` | `-3,499.849202` | `+6,909.320768` | `+3,409.471566` | `+3,409.471566` | `+1.8190e-12` |
| `lid_3` | `539` | `0` | `0.0` | `-3,499.853902` | `+6,909.311794` | `+3,409.457892` | `+3,409.457892` | `+4.5475e-12` |
| `lid_3` | `543` | `0` | `0.0` | `-3,499.886543` | `+6,909.348937` | `+3,409.462394` | `+3,409.462394` | `+4.0927e-12` |

- **Outside window**:
  - Open iters `1..7` (`28` rows): `28/28` open (`fn = 0`), `28/28` sign match, `28/28` mag pass, `max |E| = 5.002221e-12 N/m`.
  - **Active iter `0` (`4` rows, separate from open-window test)**: all 4 nodes in lid contact (`ms = 2`, `obs_fn ≈ +50,006,729.3 N/m`); `S ≈ -2,873.2 N/m`, `I ≈ +13,329.2 N/m`, `R ≈ +50,017,185.3 N/m`, so `E = R - (S + I) ≈ +50,006,729.3 N/m` matches `obs_fn` to **`|E - obs_fn| <= 3.7253e-8 N/m`** (`~7.45e-16` relative, IEEE-754 double precision limit).

### 2.3 Item 4 — Disposition, Physical Status & Provenance (`tables/post_save_comparison.txt`)
- **Registered disposition**: **`SIGNED_SUM_REPRODUCED`** (100% match with `compare_after/comparison.json`, `compare_after/report.md`, and `compare_after/terms.csv` [`88/88` rows `0.0` diff across `S`, `I`, `R`, `E`, `fn`, `ms`, `sign_matches`, `within_tolerance`]).
- **Physical status**: `4.500 mm` converged reaction & penetration remain **MISSING**; last converged position `4.375 mm` (auxiliary midpoint, `floor = 696.813632 N/m`); original schedule **`17/32`** (`4.250 mm`); 49-disk on **HOLD**; line-search failure sole cause remains **UNDETERMINED**.
- **Sanitized TAR provenance audit**:
  - `baseline_sanitized.tar.gz` (`528,798 B`, SHA-256 `d2c843117bc0913bbe8c4d9c3ccda2eb345dbe7d97de6d2c16c785ed1b819197`): `672/672` blind files `diff = 0`; `2,656/2,658` match `baseline_member_sha256.txt` (original TAR `155982ed...`; sole diffs `prior.log` and `solver.log` path redaction).
  - `observed_sanitized.tar.gz` (`2,520,257 B`, SHA-256 `2acf5dba408003c657f134ec8ef4cb9e0ba6a823ccb4b8910cc3bd2e0deb6abb`): `852/852` blind files `diff = 0`; `2,832/2,833` match `observed_member_sha256.txt` (original TAR `f51691e456d58c57b690788ba64f711eebe8be6d98827b4a669c3fc5fc6b9535`; sole diff `solver.log`: `703337b0... -> 5cec5ff4...`).

---

## 3. Findings Classification (`P1 0 · P2 0 · P3 2`)

- **P1 (Critical): 0**
- **P2 (Major): 0**
- **P3 (Minor / Informational): 2**
  1. **P3-1 (Sanitized TAR provenance & member-hash boundary)**: Both sanitized TARs match original member hashes on all physical, nodal, trace, and input files (`2,656/2,658` and `2,832/2,833`), differing strictly on path-redacted `solver.log` / `prior.log` as stated in `originals/PROVENANCE.txt`.
  2. **P3-2 (Crown-node `251`/`541` decomposition & iter-0 double-precision closure)**: Independent blind check confirms adjacent crown nodes (`251`, `541`) also satisfy `R = S + I` across `iter 8..21` (`28/28`, `max |E| = 4.55e-13 N/m`, iter 21 `S ≈ -6,962.6`, `I ≈ +7,305.3`, `R ≈ +342.7 N/m`), and iter `0` closes `E - obs_fn` to `<= 3.73e-8 N/m` (`7.45e-16` relative), cross-verifying the native equation sign convention in both open and active contact regimes while preserving the conclusion that the line-search failure mechanism itself remains undetermined.
