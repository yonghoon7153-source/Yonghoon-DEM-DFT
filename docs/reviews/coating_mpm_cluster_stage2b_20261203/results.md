# Coating 2D MPM Stage 2B Results — Balanced 36-Arm Friction (`μ ∈ {0.0, 0.25, 0.5}`) × 3-Seed Confirmatory Study (`S` vs `F`)

**Date**: 2026-12-03 · **Scope Tag**: **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
**Preregistration**: `docs/reviews/coating_mpm_cluster_stage2b_20261203/preregistration.md` (commit `4e6e78dfc`, handler commit `b5881b515`)
**Raw Trace Archive**: `coating_stage2b_results.tar.gz` (`24,362,647 B`, SHA-256 `9108c24de41101555eec047b826a07f677f11b146c06577e10a24ceadb232de3`)

---

## 1. Independent Raw-Trace Integrity Audit (`32/32` Stage 2B Arms + `4/4` Stage 2 Baseline = `36` Arms)

- **SHA-256 verification**: **`32/32`** raw `trace.csv` hashes match `result.json` & `receipt.json` verbatim.
- **Total raw trace rows**: **`342,010`** rows across 32 Stage 2B arms (**`384,524`** combined across 36 arms).
- **Numerical & unilateral contact integrity**: `dup_steps = 0`, `nonfinite = 0`, `min(p_blade_n_over_sy) = 0.000000`, `min(f_am_n_over_syD) = 0.000000` (zero tensile pull across all 36 arms).
- **Honest domain-exit disclosure (`1/32` arm)**:
  - **`CLUST7_S_SHEAR_MU00_S303`**: completed `PINCH` and `SHEAR` cleanly (`max_load_step = 1691`, `p_pk = 0.5784`, `theta_cov_at_max_load_deg = 31.07°`), then recorded **`DOMAIN_EXIT_RELEASE`** at step **`12091 / 12,904`** (`x_bounds = [0.843144, 0.997516]`, frictionless right-shifted cluster rebounding out the right edge of the unconfined `[0, 1]` domain during `RELEASE`). No artificial boundary clamping was applied; all 31 other Stage 2B arms finished `COMPLETE`.

---

## 2. Complete Balanced 36-Arm Factorial Table (3-Seed Medians & `[min..max]`)

*(Combines Stage 2 `s101 μ=0.5` 4 arms with Stage 2B 32 arms; force normalization: `sigma_y * 3 * D_SE`; `flat%` vs initial discrete disk `d_minor`.)*

| Model | Mode | `μ` | Peak Blade `p_pk / σ_y` med `[min..max]` | Conformal Arc `θ_cov@Pmax` med `[min..max]` | Grain AR `mean_grain_ar` med `[min..max]` | Flat vs Init med | `n_se_touch` end `[s101,s202,s303]` |
|---|---|---:|---|---|---|---:|---|
| `S` | `NORM` | `0.00` | **0.596** `[0.578..0.599]` | **31.1°** `[30.4..32.8]` | **1.091** `[1.076..1.169]` | 3.94% | `[0, 0, 0]` |
| `S` | `NORM` | `0.25` | **0.614** `[0.590..0.716]` | **37.0°** `[33.2..42.1]` | **1.243** `[1.155..1.255]` | 8.39% | `[0, 0, 0]` |
| `S` | `NORM` | `0.50` | **0.649** `[0.612..0.728]` | **41.2°** `[41.1..42.3]` | **1.272** `[1.213..1.276]` | 8.49% | `[0, 0, 0]` |
| `F` | `NORM` | `0.00` | **0.116** `[0.113..0.268]` | **23.9°** `[20.9..24.9]` | **1.000** `[1.000..1.000]` | 0.01% | `[2, 2, 1]` |
| `F` | `NORM` | `0.25` | **0.161** `[0.161..0.271]` | **28.9°** `[23.9..30.2]` | **1.001** `[1.000..1.001]` | 0.04% | `[1, 0, 2]` |
| `F` | `NORM` | `0.50` | **0.261** `[0.234..0.356]` | **31.0°** `[28.9..31.0]` | **1.004** `[1.002..1.012]` | 0.15% | `[0, 0, 0]` |
| `S` | `SHEAR` | `0.00` | **0.596** `[0.578..0.599]` | **31.1°** `[30.4..32.8]` | **1.092** `[1.075..1.169]` | 3.97% | `[0, 0, 0]` |
| `S` | `SHEAR` | `0.25` | **0.614** `[0.590..0.716]` | **37.0°** `[33.2..42.1]` | **1.251** `[1.156..1.262]` | 8.64% | `[0, 0, 0]` |
| `S` | `SHEAR` | `0.50` | **0.649** `[0.612..0.728]` | **41.2°** `[41.1..42.3]` | **1.287** `[1.241..1.292]` | 9.12% | `[0, 0, 0]` |
| `F` | `SHEAR` | `0.00` | **0.116** `[0.113..0.268]` | **23.9°** `[20.9..24.9]` | **1.000** `[1.000..1.000]` | 0.01% | `[0, 0, 0]` |
| `F` | `SHEAR` | `0.25` | **0.161** `[0.161..0.271]` | **28.9°** `[23.9..30.2]` | **1.000** `[1.000..1.001]` | 0.02% | `[0, 0, 1]` |
| `F` | `SHEAR` | `0.50` | **0.261** `[0.234..0.356]` | **31.0°** `[28.9..31.0]` | **1.004** `[1.002..1.013]` | 0.16% | `[1, 0, 0]` |

---

## 3. Key Findings (`DEVELOPMENT_DATA_ONLY` — 2D Unconfined, Non-Adhesive Model Contrast)

1. **`S` vs `F` separation holds across ALL 3 frictions and ALL 3 seeds (zero overlap)**:
   - Peak blade pressure ratio `S / F` (3-seed medians): **`5.14×`** at `μ = 0.00` (`0.596 vs 0.116`), **`3.81×`** at `μ = 0.25` (`0.614 vs 0.161`), and **`2.49×`** at `μ = 0.50` (`0.649 vs 0.261`).
   - Breaking exact mirror symmetry (`s202`, `s303`) removes the artificial middle-disk symmetry lock present on `s101`, allowing lateral escape under `F` at low friction (`p_pk = 0.113–0.116` at `μ=0.0` vs `0.268` on `s101`).
2. **Monotonic friction amplification in BOTH models**:
   - Under `F` (`GapProjector`), increasing `μ: 0.00 → 0.25 → 0.50` raises 3-seed median `p_pk` by **`+125%`** (`0.116 → 0.161 → 0.261`) and `θ_cov@Pmax` by **`+7.1°`** (`23.9° → 28.9° → 31.0°`), while grain flattening remains **`≤ 0.2%`** (`gr_AR ≤ 1.013`) across all 18 `F` arms.
   - Under `S` (single-field), `μ: 0.00 → 0.25 → 0.50` raises `p_pk` (`0.596 → 0.614 → 0.649`), `θ_cov@Pmax` (`31.1° → 37.0° → 41.2°`), and grain flattening (`3.94% → 8.64% → 9.12%`, `gr_AR 1.092 → 1.251 → 1.287`).
3. **Scope guardrail**: Results remain strictly 2D unconfined, non-adhesive model-contrast development data (`physics_result: false`, `stage3_go: false`, `three_dimensional_go: false`).
