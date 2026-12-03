# Coating 2D MPM Stage 2B Preregistration — 7-SE Cluster Friction (`μ ∈ {0.0, 0.25, 0.5}`) × 3-Seed Confirmatory Matrix (`S` vs `F`)

**Date**: 2026-12-03 · **Status**: PREREGISTERED (0 execution results)
**Scope Tag**: **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
**Branch**: `agy/coating-1130` · **Parent Baseline**: `docs/reviews/coating_mpm_cluster_20261202/` (`s101`, `μ = 0.5`, 4 arms)

---

## 1. Motivation & Balanced 36-Arm Factorial Design

Stage 2 (`coating_mpm_cluster_20261202`) established a 4-arm (`S` vs `F`, `NORM` vs `SHEAR`) baseline on a single mirror-symmetric 7-SE cluster geometry (`s101`) at a single friction coefficient (`μ = 0.5`).

Stage 2B adds **32 new preregistered arms** to complete a **100% balanced 3-seed × 3-friction × 2-model × 2-mode = 36-arm factorial matrix**:
- **Seeds (`3`)**:
  - `s101`: exact bit-for-bit Stage 2 baseline symmetric cluster (`μ = 0.5` 4 arms already archived; Stage 2B adds `μ ∈ {0.0, 0.25}` = **8 new arms**).
  - `s202`, `s303`: deterministic off-symmetry geometric perturbations (small crown angular shift + bounded `±0.08 R_SE` jitter with strict non-overlap enforcement `d_am >= r_am + r_se + 0.55/grid`, `d_ij >= 2 r_se + 0.0022`, initial `Z0 == 0` strictly) across all 3 frictions `μ ∈ {0.0, 0.25, 0.5}` (**24 new arms**).
- **Friction (`3`)**: `μ ∈ {0.0, 0.25, 0.5}` applied consistently at blade–SE, AM–SE, and (for `F`) SE–SE `GapProjector` contacts.
- **Contact Model (`2`)**: `S` (single shared SE velocity field) vs `F` (`GapProjector` per-disk multi-field, unconfined, non-adhesive).
- **Loading Mode (`2`)**: `NORM` (`pinch_frac = 0.40`, `shear_over_d = 0.00`) vs `SHEAR` (`pinch_frac = 0.40`, `shear_over_d = 1.20`).

---

## 2. Locked Byte-Pinned Sources & Audit Metrics

- **Immutable 7 byte-pinned sources + `driver.py`**: verified untouched via `CHECK_ONLY` (`0` MPM steps) before any execution.
- **Material & Discretization (unchanged)**: byte-pinned 3a J2 plastic SE (`E = 1`, `nu = 0.45`, `sigma_y = 0.04`), `D_SE = 0.06`, `R_AM / R_SE = 6:1`, `cells = 12` (`grid = 200`), unilateral top blade and unilateral curved AM (`min_blade_n_over_sy >= 0`, `min_am_n_over_sy >= 0`).
- **Pre-declared primary & diagnostic observables recorded per arm (`result.json` + `trace.csv` + `final_state.npz`)**:
  1. `theta_cov_at_max_load_deg` (registered conformal contact arc at `max_load_step`) alongside `theta_cov_whole_trace_max_deg` and `theta_cov_final_deg`,
  2. `mean_grain_ar_initial`, `mean_grain_ar_final`, `mean_d_minor_initial`, `mean_d_minor_final`,
  3. Both flattening conventions explicitly reported: `flat_pct_vs_init_discrete` and `flat_pct_vs_nominal_d_se`,
  4. `pinch_travel_actual`, `shear_travel_actual`, `peak_p_blade_over_sy` (normalized by `sigma_y * 3 * D_SE`), `n_se_touch_final`,
  5. Integrity QC: `dup_steps == 0`, `nonfinite_count == 0`, `min_blade_n_over_sy >= 0`, `min_am_n_over_sy >= 0`, `trace_sha256`.

---

## 3. Pre-Declared Questions & Honest Reporting Rule

1. **Friction sensitivity (`μ = 0.0 → 0.25 → 0.5`)**: Quantify how blade/AM/inter-grain friction governs (a) peak blade pressure contrast `S` vs `F`, (b) `F`-model lateral spreading/escape (`n_se_touch_final`, `theta_cov_at_max_load_deg`), and (c) grain flattening (`mean_grain_ar_final`, `flat_pct`).
2. **Symmetry-breaking seed robustness (`s101` vs `s202, s303`)**: Report raw per-arm values plus 3-seed medians and `[min, max]` ranges; any seed-sensitive bifurcation or disk ejection under `F` is reported verbatim without filtering.
3. **Model-scope guardrail**: All comparisons remain strictly 2D unconfined, non-adhesive model-contrast development data (`DEVELOPMENT_DATA_ONLY`); no claim of 3D industrial calendering/coating behavior is made.
