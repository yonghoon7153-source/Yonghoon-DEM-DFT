# Coating 2D MPM Stage 2B Results — Balanced 36-Arm Friction (`μ ∈ {0.0, 0.25, 0.5}`) × 3-Seed Confirmatory Study (`S` vs `F`)

**Date**: 2026-12-03 *(Rev 2 — Codex Round 4A `4A-C01` & `4A-C02` corrections applied; zero reruns required)*
**Scope Tag**: **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
**Preregistration**: `docs/reviews/coating_mpm_cluster_stage2b_20261203/preregistration.md` (commit `4e6e78dfc`, handler commit `b5881b515`, original archive commit `ea804c02a`)
**Raw Trace Archives**:
- Stage 2B (32 new arms): `coating_stage2b_results.tar.gz` (`24,362,647 B`, SHA-256 `9108c24de41101555eec047b826a07f677f11b146c06577e10a24ceadb232de3`)
- Stage 2 baseline (4 `s101 μ=0.5` arms, raw `final_state.npz` SHA-256 recorded in `stage2b_summary.json`): local archive `coating_mpm_cluster_out_20261202.tar.gz` (`SHA-256: 3ae444ed4f42947d0212321cbc7bfc184852a5aa2b66eb9aa3a8b673bf8b149f`; identical 16 internal files to original cluster tarball `200800a3...1ae627e2`)

---

## 1. Independent Raw-Trace Integrity Audit (`32` Stage 2B Arms + `4` Stage 2 Baseline = `36` Designed Arms, `35` Complete Planned Endpoints)

- **SHA-256 verification**: **`32/32`** Stage 2B and **`4/4`** Stage 2 raw `trace.csv` hashes match `result.json` & `receipt.json` verbatim.
- **Total raw trace rows**: **`342,010`** rows across 32 Stage 2B arms + **`42,514`** rows across 4 Stage 2 arms = **`384,524`** combined rows (including initial step 0 row).
- **Numerical & unilateral contact integrity (recorded span)**: `dup_steps = 0`, `missing_steps = 0`, `nonfinite = 0`, `min(p_blade_n_over_sy) = 0.000000`, `min(f_am_n_over_syD) = 0.000000` (zero tensile pull across all 36 arms).
- **Honest domain-exit disclosure (`1/32` Stage 2B arm — `4A-C01` corrected)**:
  - **`CLUST7_S_SHEAR_MU00_S303`**: registered planned length is `4,657 (PINCH) + 4,549 (SHEAR) + 3,854 (RELEASE) = 13,060` steps. It completed `PINCH` and `SHEAR` cleanly (observed peak in `PINCH` at step **`1,691`**: `p_pk = 0.5783826`, `θ_cov@Pmax = 31.07066°`), recorded through step **`12,090`**, and stopped on step **`12,091`** (`970` `RELEASE` steps unobserved) when one material point crossed the right quadratic B-spline stencil support boundary `0.9975` (`x = 0.99751647`, still inside the `[0, 1]` box).
  - Accordingly, its `PINCH` peak observation is retained (with observation scope explicitly labeled `through step 12,090 of 13,060`), while its **uncompleted `RELEASE` endpoint is marked unobserved (`null`) and excluded from `RELEASE` endpoint medians** (`n_end = 2/3` for `S/SHEAR/μ=0.00`, carrying selection caveat). Claiming a full 36/36 planned-endpoint trajectory would require rerunning this single arm in a wider domain.

---

## 2. Complete Balanced 36-Arm Factorial Table (`n_peak = 3`, `n_end = 3` except `S/SHEAR/μ=0` `n_end = 2`)

*(Force normalization: `sigma_y * 3 * D_SE`; `flat%` = mean 7-grain `d_minor` reduction vs initial discrete disk `d_minor0 = 0.05923932`, including all 4 Stage 2 `s101 μ=0.5` arms restored directly from their raw `final_state.npz` per `4A-C02`. `θ_cov@Pmax` = angular span between extreme AM-adjacent material points at peak blade load — not a continuous bonded-area metric.)*

| Model | Mode | `μ` | `n_pk` | Peak Blade `p_pk / σ_y` med `[min..max]` | Angular Span `θ_cov@Pmax` med `[min..max]` | `n_end` | Grain AR `mean_grain_ar` med `[min..max]` | Flat vs Init med `[min..max]` | `n_se_touch` end `[s101,s202,s303]` |
|---|---|---:|---:|---|---|---:|---|---|---|
| `S` | `NORM` | `0.00` | `3` | **0.5962** `[0.5784..0.5992]` | **31.07°** `[30.45..32.82]` | `3` | **1.0914** `[1.0759..1.1692]` | **3.94%** `[3.32..6.09]` | `[0, 0, 0]` |
| `S` | `NORM` | `0.25` | `3` | **0.6141** `[0.5896..0.7159]` | **37.02°** `[33.16..42.06]` | `3` | **1.2426** `[1.1550..1.2553]` | **8.39%** `[6.05..8.72]` | `[0, 0, 0]` |
| `S` | `NORM` | `0.50` | `3` | **0.6491** `[0.6120..0.7277]` | **41.20°** `[41.07..42.33]` | `3` | **1.2724** `[1.2128..1.2764]` | **9.22%** `[7.76..9.25]` | `[0, 0, 0]` |
| `F` | `NORM` | `0.00` | `3` | **0.1161** `[0.1127..0.2680]` | **23.89°** `[20.90..24.91]` | `3` | **1.0003** `[1.0002..1.0004]` | **0.02%** `[0.01..0.02]` | `[2, 2, 1]` |
| `F` | `NORM` | `0.25` | `3` | **0.1611** `[0.1605..0.2710]` | **28.92°** `[23.89..30.18]` | `3` | **1.0007** `[1.0005..1.0008]` | **0.04%** `[0.03..0.04]` | `[1, 0, 2]` |
| `F` | `NORM` | `0.50` | `3` | **0.2613** `[0.2335..0.3565]` | **30.98°** `[28.91..31.01]` | `3` | **1.0037** `[1.0026..1.0123]` | **0.18%** `[0.13..0.57]` | `[0, 0, 0]` |
| `S` | `SHEAR` | `0.00` | `3`* | **0.5962** `[0.5784..0.5992]` | **31.07°** `[30.45..32.82]` | **`2`** | **1.1308** `[1.0922..1.1695]` | **5.03%** `[3.97..6.10]` | `[0, 0, unobserved]` |
| `S` | `SHEAR` | `0.25` | `3` | **0.6141** `[0.5896..0.7159]` | **37.02°** `[33.16..42.06]` | `3` | **1.2508** `[1.1564..1.2619]` | **8.64%** `[6.08..8.94]` | `[0, 0, 0]` |
| `S` | `SHEAR` | `0.50` | `3` | **0.6491** `[0.6120..0.7277]` | **41.20°** `[41.07..42.33]` | `3` | **1.2867** `[1.2407..1.2925]` | **9.55%** `[8.68..9.82]` | `[0, 0, 0]` |
| `F` | `SHEAR` | `0.00` | `3` | **0.1161** `[0.1127..0.2680]` | **23.89°** `[20.90..24.91]` | `3` | **1.0002** `[1.0001..1.0002]` | **0.01%** `[0.01..0.01]` | `[0, 0, 0]` |
| `F` | `SHEAR` | `0.25` | `3` | **0.1611** `[0.1605..0.2710]` | **28.92°** `[23.89..30.18]` | `3` | **1.0003** `[1.0003..1.0006]` | **0.02%** `[0.02..0.03]` | `[0, 0, 1]` |
| `F` | `SHEAR` | `0.50` | `3` | **0.2613** `[0.2335..0.3565]` | **30.98°** `[28.91..31.01]` | `3` | **1.0039** `[1.0025..1.0130]` | **0.20%** `[0.13..0.61]` | `[1, 0, 0]` |

*\*`S/SHEAR/μ=0.00` `s303` peak (`0.5783826` at step `1,691`) occurred during completed `PINCH`; final `970` `RELEASE` steps were unobserved due to stencil boundary stop at step `12,091`.*

---

## 3. Key Findings (`DEVELOPMENT_DATA_ONLY` — 2D Unconfined, Non-Adhesive Model Contrast)

1. **`S` vs `F` `PINCH` peak separation holds across ALL 3 frictions and ALL 3 seeds (zero overlap)**:
   - All 36 observed blade-load peaks occurred during `PINCH` (prior to `SHEAR`; the 18 `NORM`/`SHEAR` pairs share identical raw trajectories through the end of `PINCH`).
   - Full-precision `S / F` median peak blade pressure ratios (rounded once at final reporting): **`5.13×`** (`5.133936`) at `μ = 0.00`, **`3.81×`** (`3.811170`) at `μ = 0.25`, and **`2.48×`** (`2.484546`) at `μ = 0.50`. At every `μ`, the lowest `S` arm exceeds the highest `F` arm by `+0.310`, `+0.319`, and `+0.255` `p_pk/σ_y` respectively.
   - Asymmetric seeds (`s202`, `s303`) exhibit much lower `F` peaks at `μ = 0.00` (`0.1127–0.1161`) than mirror-symmetric `s101` (`0.2680`); lateral symmetry-lock breaking is the hypothesized mechanism (note that seed rotation, perturbation, and pinch stroke vary together across seeds).
2. **Condition-median friction amplification & corrected flattening upper bounds (`4A-C02`)**:
   - Under `F` (`GapProjector`), increasing `μ: 0.00 → 0.25 → 0.50` raises the 3-seed median `p_pk` by **`+125%`** (`0.116134 → 0.161136 → 0.261273`, exact `+124.98%`) and `θ_cov@Pmax` median by **`+7.1°`** (`23.89° → 28.92° → 30.98°`).
   - Under `F`, **all `μ`-condition medians of grain flattening stay `≤ 0.20%` (`0.01%–0.20%`), and `16/18` individual `F` arms stay `≤ 0.20%`**; the two exceptions are the symmetric `s101 μ = 0.50` arms (`F NORM 0.573%`, `F SHEAR 0.607%` — maximum individual `F` arm `0.6066%`, `mean_grain_ar ≤ 1.013`).
   - Under `S` (single-field), condition medians increase monotonically with `μ` in both modes (`NORM` `flat%`: `3.94% → 8.39% → 9.22%`, `AR`: `1.091 → 1.243 → 1.272`; `SHEAR` `flat%`: `5.03% [n=2] → 8.64% → 9.55%`, `AR`: `1.131 [n=2] → 1.251 → 1.287`). Individual-seed `S` peak pressure is not strictly monotonic (`s202`: `0.5992 → 0.5896 → 0.6120`), so monotonicity applies strictly to condition medians.
3. **Scope guardrail & Stage 0 / 3D boundary**:
   - Results remain strictly 2D unconfined, non-adhesive model-contrast development data (`physics_result: false`, `stage3_go: false`, `three_dimensional_go: false`).
   - Any downstream coupling to 3D `Stage 0` requires first aligning geometry, velocity, friction, pressure units, and identical observables; any 3D coating claim requires independent domain/boundary/grid/timestep convergence and post-`RELEASE` adhesion/retention verification.

---

## 4. Companion Addendum — Exact Integer-Cell Shift (`−30 dx`) Full `13,060`-Step Completion of `CLUST7_S_SHEAR_MU00_S303`

To verify the previously unobserved `970` `RELEASE` steps (`12,091..13,060`) of `CLUST7_S_SHEAR_MU00_S303` without altering `dx = 1/200`, `dt`, or initial discrete geometry, the single arm was rerun with an exact integer-cell horizontal offset `x_shift = −30 dx (−0.15)` (`CLUST7_S_SHEAR_MU00_S303_XSHIFT-30`, code commit `b8b776246`, raw archive `coating_s303_wide_results.tar.gz`, `811,607 B`, SHA-256 `f5352cfc7ae2b54d93029c6c46fff32f11b6c4ebd8bdce95ebb564d7803cf02e`, receipt/audit in `results/s303_wide_companion/`):

- **Full-trajectory common-span parity (`steps 0..12,090`, all `12,091` rows)**: `step_mismatch = 0`, `phase_mismatch = 0`, `max|Δp_blade| = 5.22×10⁻¹³`, `max|Δf_am| = 5.23×10⁻¹³`, `max|Δmean_grain_ar| = 1.03×10⁻¹³`, `max|Δn_se_touch| = 0`, `max|Δke_se| = 3.14×10⁻¹⁷`.
- **Previously unobserved tail (`steps 12,091..13,060`, `970` rows)**: `max(p_blade) = 0.000000`, `max(f_am) = 0.000000`, `nonfinite = 0` — confirming zero peak update and zero recontact during the final `970` `RELEASE` steps.
- **Completed `step 13,060` endpoint**: `status = COMPLETE`, `mean_grain_ar_final = 1.075350`, `flat_pct_vs_init_discrete = 3.298%`, `n_se_touch_final = 0` (yielding a complete 3-seed `S/SHEAR/μ=0.00` companion median of `AR = 1.0922 [1.0754..1.1695]`, `flat% = 3.97% [3.30..6.10]`, `touch = [0, 0, 0]`, while preserving Table 2's original `n_end = 2` record untouched).
