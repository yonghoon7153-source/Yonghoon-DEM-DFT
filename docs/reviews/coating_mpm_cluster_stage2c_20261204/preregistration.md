# Coating 2D MPM Stage 2C Preregistration — Grid (`12/18/24c`) × Timestep (`dt/2`) × Pinch-Depth (`0.25/0.40/0.55`) Convergence & Sensitivity Study

**Date**: 2026-12-04 *(Rev 2 — Codex pre-launch R1 `S2C-01..S2C-07` closures applied; `B-01` already CLOSED)*
**Status**: PREREGISTERED (0 Stage 2C production executions; pending Codex pre-launch `DESIGN_GO`)
**Scope Tag**: **`DEVELOPMENT_DATA_ONLY`** · `study_scope: DEVELOPMENT_GRID_DT_DEPTH_CONVERGENCE` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
**Branch**: `agy/coating-1130` · **Parent Audited Pin**: `6c3ec041a` (Stage 2B Round 3G GO) · **Prior Review**: `audit_prelaunch_coating_stage2c_1204` (`003e87da1`)
**Driver / Test Scripts**: `scripts/coating_mpm_cluster_stage2c.py` · `scripts/test_coating_mpm_cluster_stage2c.py`

---

## 1. Objective & Explicit Scope Boundaries

Stage 2B (`36` balanced arms + `S303_XSHIFT-30` companion at `cells = 12, grid = 200, pinch_frac = 0.40, dt_scale = 1.0`) established a 3-seed × 3-friction `S` vs `F` peak-load contrast at a single spatial resolution, single timestep, and single indentation fraction.

Stage 2C executes a **self-contained, 36-arm balanced matrix** designed to answer three narrow, pre-declared development questions:

1. **Grid sensitivity (`cells ∈ {12, 18, 24}`, `grid ∈ {200, 300, 400}`)**: Holding continuous 7-SE + AM geometry and physical blade path strictly identical, are `S` peak, `F` peak, and `S/F` peak ratio (plus integrated `PINCH` impulse and exact continuous fixed-window maximum mean) stable and monotonically shrinking on observed grids across both asymmetric (`s202`) and symmetric (`s101`) layouts at `μ ∈ {0.0, 0.5}`?
2. **Spatial vs. temporal separation (`dt_scale = 1.0 vs 0.5`)**: On `s202` at **both `12c` and `24c`** (`μ ∈ {0.0, 0.5}`, `S` vs `F`), how sensitive are peak pressure, `PINCH` impulse, and exact continuous fixed-window peak pressure to halving the timestep?
3. **Physical indentation depth sensitivity (`pinch_frac ∈ {0.25, 0.40, 0.55}`)**: On `s202` at `12c, μ = 0.5`, how do `PINCH` peak, pressure at target indentation depth, common-interval impulse, total `PINCH` work, contact arc, and post-release contact-free residual flattening respond when all three depths retract to a **common clearance height** followed by a **common contact-free observation duration**?

**Explicit non-claims (scope guardrails)**:
- Passing grid triplets justify **`PEAK_AND_ORDERING_STABLE_ON_OBSERVED_GRIDS`** only — NOT general mesh convergence in the asymptotic continuum limit.
- `s101` and `s202` constitute a **2-seed design-layout contrast** (mirror-symmetric vs. asymmetric); generalization to `s303` or random multi-grain packings is NOT claimed.
- `s101` timestep (`dt/2`) separation is **NOT measured** (`s101_dt_half_status = "NOT_MEASURED"`).
- Free-residual shape/coverage statistics (`free_residual_*`) are populated **ONLY** for arms satisfying BOTH `endpoint_complete == True` AND `hold_free_contact_free == True`.
- All results remain 2D unconfined, non-adhesive model-contrast development data (`physics_result: false`, `stage3_go: false`, `three_dimensional_go: false`).

---

## 2. Geometry, Blade Path, and Observation Locks (`B-01` CLOSED; `S2C-01..S2C-03`)

1. **Continuous geometry locked at `GRID_REF = 200` (`H_REF = 1/200 = 0.005`)**:
   - `D_SE = 0.06`, `R_SE = 0.03`, `R_AM = 0.18` (`6:1`).
   - Exact physical horizontal offset `x_shift_phys = -0.15` (`x_shift_cells = -30 / -45 / -60` exact integer cells at `grid = 200 / 300 / 400`), placing `am_center = [0.35, 0.22]`.
   - All 7 SE disk centers `se_centers0` are generated at `GRID_REF = 200` via `build_7disk_se_cluster_seeded(..., grid=200, seed=seed)` and held **bit-for-bit identical** (`se_centers0_sha256` invariant) across `12c, 18c, 24c` and `dt_scale ∈ {1.0, 0.5}`:
     - `s101`: `min_am_surface_gap = 0.0030000`, `y_top0 = 0.5709483`, `H = 0.1709483`.
     - `s202`: `min_am_surface_gap = 0.0028500`, `y_top0 = 0.5726335`, `H = 0.1726335`.
   - Only MPM point seeding (`seed_cluster_disks(..., grid)`) and background grid spacing `h = 1/grid` vary with `cells`.
2. **Exact physical blade trajectory & phase-aligned sub-steps (zero step-ceiling drift)**:
   - Blade speed `v_blade = 0.03 * c_s` (material constant from byte-pinned 3a J2 model).
   - Fixed physical coordinates at `GRID_REF = 200`:
     - `y_blade0 = y_top0 + 0.5 * H_REF`
     - `u_pinch = pinch_frac * H + 0.8 * H_REF`, `y_pinch_end = y_blade0 - u_pinch`
     - `u_shear = 1.20 * D_SE = 0.072`
     - **Common release clearance height**: `y_rel_target = y_top0 + 0.15 * H` (`u_rel = y_rel_target - y_pinch_end > 0` for all `pinch_frac ∈ {0.25, 0.40, 0.55}`)
     - **Common contact-free observation phase (`HOLD_FREE`)**: stationary blade (`vx = vy = 0`) at `y_blade = y_rel_target` for `T_hold_free = (0.10 * H) / v_blade`.
   - For each phase `P ∈ {PINCH, SHEAR, RELEASE, HOLD_FREE}` with physical duration `T_P`, step count `n_P = ceil(T_P / dt_nominal)` where `dt_nominal = dt_scale * dt_cfl`, and exact phase step size `dt_P = T_P / n_P <= dt_nominal`.
   - `legacy_stage2b` parity at `dt_scale = 1.0, grid = 200, x_shift = 0` is verified over a finite 9-step CPU smoke comparison (`max|Δx| = 0`, positive peak match `< 1e-13`); full-stroke parity is not separately re-run.
3. **Dual contact/coverage widths, raw `mean_d_minor` trace logging, and phase-gated snapshots (`S2C-01`, `S2C-03`)**:
   - `trace.csv` logs 17 unique columns including **`mean_d_minor`** at every step alongside BOTH fixed physical observation width `w_phys = 1.5 / 200 = 0.0075` (`theta_cov_phys_deg`, `n_se_touch_phys`) and grid-scaled width `w_grid = 1.5 / grid` (`theta_cov_grid_deg`, `n_se_touch_grid`).
   - All five phase snapshots (`@max_load`, `@whole_trace_max`, `@end_of_pinch`, `@end_of_release`, `@final`) are recorded separately and verified directly against `trace.csv` (including `end_of_pinch`/`end_of_release` flattening via raw `mean_d_minor` and `max_load_pinch_frac` via raw `y_blade`).
   - **Strict phase-completion gating (`S2C-01`)**: completed-phase columns (`peak_p_blade_pinch_over_sy`, `p_blade_at_pinch_end_over_sy`, `p_blade_pinch_tail_mean_over_sy`, `pinch_impulse_total`, `pinch_work_norm`) are `null` whenever `pinch_complete == False`; `pinch_impulse_common_25` is `null` whenever `pinch_impulse_common_25_covered == False`; `end_of_release_snapshot` is `null` whenever `release_complete == False`; `*_final` endpoint columns are `null` whenever `endpoint_complete == False`; and `free_residual_*` columns are `null` unless BOTH `endpoint_complete == True` AND `hold_free_contact_free == True`. Partial prefix observations are preserved exclusively in separate `*_observed` columns.
4. **Integrated & exact continuous fixed-window load observables (`S2C-02`)**:
   - `peak_p_blade_pinch_over_sy` (instantaneous normalized blade pressure peak in completed `PINCH`),
   - `pinch_impulse_total = sum_{PINCH} p_blade_n * dt_step`, `pinch_impulse_common_25` over `[0, 0.25*H + 0.8*H_REF]`, `pinch_work_norm = pinch_impulse_total * v_blade / D_SE`,
   - **`max_p_blade_window_mean_over_sy`**: exact continuous supremum $\sup_{a \in [0, T_{\text{pinch}}-W]} \frac{1}{W} \int_a^{a+W} p(\tau)\,d\tau$ over fixed physical window $W = (0.02 \cdot H) / v_{\text{blade}}$, computed in $O(N)$ by evaluating BOTH right-aligned (`b = cum_t[k]`) and left-aligned (`a = cum_t[i]`) piecewise-linear vertices plus `{0, T - W}` (alongside `max_window_start_time`, `max_window_end_time`, and exact end-of-PINCH `p_blade_pinch_tail_mean_over_sy`).

---

## 3. Complete 36-Arm Execution Matrix, Exact Planned Steps & Resource Budget (`S2C-07`)

| Block | Purpose | Seed | `cells` (`grid`) | `dt_scale` | `pinch_frac` | `μ` | Contact | Arms |
|---|---|---:|---|---:|---:|---|---|---:|
| `A1_GRID_S202` | Asymmetric 3-point grid ladder (self-contained `12/18/24c`) | `202` | `12 (200), 18 (300), 24 (400)` | `1.0` | `0.40` | `0.0, 0.5` | `S, F` | `12` |
| `A2_GRID_S101` | Symmetric layout grid ladder (incl. min `S/F=1.821` margin) | `101` | `12 (200), 18 (300), 24 (400)` | `1.0` | `0.40` | `0.0, 0.5` | `S, F` | `12` |
| `B1_DT_12C_S202` | Coarse-grid timestep separation (`dt/2`) | `202` | `12 (200)` | `0.5` | `0.40` | `0.0, 0.5` | `S, F` | `4` |
| `B2_DT_24C_S202` | Fine-grid timestep separation (`dt/2`) | `202` | `24 (400)` | `0.5` | `0.40` | `0.0, 0.5` | `S, F` | `4` |
| `C_DEPTH_12C_S202` | Indentation depth sensitivity (`0.25, 0.55` paired w/ `A1 0.40`) | `202` | `12 (200)` | `1.0` | `0.25, 0.55` | `0.5` | `S, F` | `4` |
| **Total** | **Self-contained Stage 2C matrix (`SHEAR`, `shear_over_d = 1.20`)** | `101, 202` | `12, 18, 24` | `1.0, 0.5` | `0.25, 0.40, 0.55` | `0.0, 0.5` | `S, F` | **36** |

### Exact Machine-Verified Planned Step Counts (`CHECK_ONLY`, 0 MPM steps) & Extrapolated Wall-Times

*(Wall-clock estimates below are `[extrapolated]` from archived `ibb` Stage 2B `12c` runs [`529–578 s` for `12,902–12,983` steps, `~43–45 ms/step`] scaled by local 30-step ratios [`18c/12c ≈ 1.95×`, `24c/12c ≈ 6.0×`]. Actual 20-core simultaneous `ibb` throughput is `[unmeasured]`.)*

| Configuration `(seed, cells, dt_scale, pinch_frac)` | `grid` | `n_se_points` | `PINCH` | `SHEAR` | `RELEASE` | `HOLD_FREE` | **Exact Total Steps** | Single-Arm `[extrapolated]` | `1.5×` Contention `[extrapolated]` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `s101, 12c, dt=1.0, pf=0.40` | `200` | `3,087` | `4,573` | `4,549` | `6,035` | `1,080` | **`16,237`** | `~12 min` | `~18 min` |
| `s101, 18c, dt=1.0, pf=0.40` | `300` | `7,035` | `6,859` | `6,823` | `9,052` | `1,620` | **`24,354`** | `~35 min` | `~52 min` |
| `s101, 24c, dt=1.0, pf=0.40` | `400` | `12,551` | `9,145` | `9,098` | `12,069` | `2,160` | **`32,472`** | `~2.0–2.5 h` | `~3.0–3.8 h` |
| `s202, 12c, dt=1.0, pf=0.25` | `200` | `3,087` | `2,980` | `4,549` | `4,458` | `1,091` | **`13,078`** | `~10 min` | `~15 min` |
| `s202, 12c, dt=1.0, pf=0.40` | `200` | `3,087` | `4,616` | `4,549` | `6,094` | `1,091` | **`16,350`** | `~12 min` | `~18 min` |
| `s202, 12c, dt=1.0, pf=0.55` | `200` | `3,087` | `6,251` | `4,549` | `7,729` | `1,091` | **`19,620`** | `~14 min` | `~22 min` |
| `s202, 12c, dt=0.5, pf=0.40` | `200` | `3,087` | `9,231` | `9,098` | `12,187` | `2,182` | **`32,698`** | `~24 min` | `~36 min` |
| `s202, 18c, dt=1.0, pf=0.40` | `300` | `7,035` | `6,923` | `6,823` | `9,140` | `1,636` | **`24,522`** | `~35 min` | `~53 min` |
| `s202, 24c, dt=1.0, pf=0.40` | `400` | `12,551` | `9,231` | `9,098` | `12,187` | `2,182` | **`32,698`** | `~2.0–2.6 h` | `~3.0–3.9 h` |
| `s202, 24c, dt=0.5, pf=0.40` | `400` | `12,551` | `18,461` | `18,195` | `24,373` | `4,363` | **`65,392`** | `~4.0–5.2 h` | `~6.0–7.8 h` |

- **Per-arm safety timeout (`--limit-s`) vs. Slurm job wall-time (`S2C-07`)**:
  - Code default `DEFAULT_ARM_LIMIT_S = 32400.0` (**`9.0 h`** per arm, bound into `spec_sha256`).
  - Slurm job budget `#SBATCH --time=10:00:00` (**`10.0 h`**), reserving a full **`1.0 h`** margin for startup, pre-run unit tests, post-run `ANALYZE_ONLY`, and tarball archiving.
  - Even if `RUN_ALL` exits with `rc = 2` (`TIME_LIMIT` on any arm), the Slurm wrapper captures `RUN_RC`, runs `ANALYZE_ONLY`, archives all completed and `_preserved_incomplete/` partial receipts into `coating_stage2c_results.tar.gz` + `.sha256`, records `stage2c_run_status.json`, and exits with `$RUN_RC`.
- **Concurrency & threading**: `20` parallel CPU workers on `ibb` (1 CPU node, zero GPU usage), LPT (longest-first) scheduling, NumPy/BLAS 5-var single-thread lock (`= 1`) verified in `CHECK_ONLY` and logged with `ru_maxrss` in every `receipt.json`.

---

## 4. Pre-Declared Development Convergence Criteria (`Q-B3`, `S2C-05`)

Applied identically to `peak_p_blade_pinch_over_sy`, `pinch_impulse_total`, and `max_p_blade_window_mean_over_sy`:
- **Numerical tolerances**: `DENOM_FLOOR = 1e-6`, `PREC_FLOOR = 1e-9`, `CONVERGENCE_REL_TOL = 0.05`, closed-boundary slack **`BOUNDARY_EPS = 1e-12`** (`rel <= 0.05 + 1e-12` so exact decimal `5.0%` such as `2.10` vs `2.00` is classified inside the closed `[0, 0.05]` interval, while values strictly above `0.05 + 1e-12` are outside).
- **Grid triplet `(12c, 18c, 24c)` per `(seed, mu)`**:
  1. All 6 arms must have `pinch_complete == True` and finite values `> DENOM_FLOOR`.
  2. Strict ordering `S > F` must hold at all three grids (`12c, 18c, 24c`); otherwise `ORDERING_REVERSED`.
  3. **All three scalars** `X ∈ {S, F, S/F}` are checked independently: `|X24 - X18| / |X24| <= 0.05 + 1e-12` AND `|X24 - X18| < |X18 - X12|`. If `max(|X18-X12|, |X24-X18|) <= PREC_FLOOR`, that scalar is labeled `CHANGE_UNRESOLVED`.
  4. Joint verdict `PEAK_AND_ORDERING_STABLE_ON_OBSERVED_GRIDS` requires `S > F` at all 3 grids AND all three of `(S, F, S/F)` passing `STABLE_MONOTONE_LE_5PCT`. Simultaneous equal-percentage drift is rejected (`DRIFT_OR_UNCONVERGED`).
- **Timestep pair (`dt=1` vs `dt/2`) per `(cells, mu)` on `s202`**:
  - Requires `pinch_complete == True`, `S > F` at both timesteps, and `|X(dt/2) - X(dt)| / |X(dt/2)| <= 0.05 + 1e-12` independently on `S`, `F`, and `S/F` → `DT_STABLE_ON_PAIR` vs `DT_SENSITIVE_ON_PAIR`.
- **`DOMAIN_EXIT_*` and `TIME_LIMIT` handling**:
  - Preserved with exact phase/step/bounds metadata; incomplete phases are `null` in completed-phase tables (`*_observed` kept separately); `TIME_LIMIT` arms are quarantined under `_preserved_incomplete/`, never reused as `COMPLETE`, and cause `RUN_ALL` to exit with `rc = 2`.

---

## 5. Resume, OS Kernel Lock, and Integrity Contract (`X-01`, `S2C-03`, `S2C-04`, `S2C-06`)

- Every arm binds an immutable **`spec_sha256`** covering all 7 byte-pinned source hashes, all 4 Python driver/observer hashes, continuous geometry `se_centers0_sha256`, physical path, phase step sizes/counts, observation widths, and `limit_s`.
- `_try_load_verified_arm` verifies **every** contract-derived field (`y_blade0`, `y_pinch_end`, `y_rel_target`, travels, `dt_*`, `n_*`, `obs_width_*`, `sources`, `code_hashes`), **every** trace-derived scalar & snapshot (`max_load_pinch_frac`, `end_of_pinch`/`end_of_release` flattening via raw `mean_d_minor`, exact continuous window maximum, observed vs. completed-phase fields), and **every** NPZ-derived endpoint metric.
- **Cross-platform OS kernel exclusive file lock (`S2C-04`)**: `fcntl.flock(LOCK_EX|LOCK_NB)` on POSIX and `msvcrt.locking(LK_NBLCK, 1)` on Windows, acquired by **both `RUN_ALL` and `ANALYZE_ONLY`** across the full read → verify → publish lifecycle; never unlinks the lockfile and is automatically released by the OS kernel on abnormal owner exit (preventing both read/write overlap and post-crash deadlock).
- `ANALYZE_ONLY` writes strictly to `stage2c_offline_analysis.json` (never mutates `stage2c_summary.json`); optional `--stage2b-archive` loader enforces strict path/symlink/duplicate-path/`arm_id` conflict rejection and separates whole-trace vs. trace-verified PINCH peak comparisons (`S2C-06`).
- Short-override API calls (`n_steps_override != None`) strictly refuse (`RuntimeError`) to overwrite any existing canonical arm directory regardless of contract or `limit_s`.
