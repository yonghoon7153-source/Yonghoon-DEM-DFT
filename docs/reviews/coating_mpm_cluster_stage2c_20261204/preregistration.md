# Coating 2D MPM Stage 2C Preregistration — Grid (`12/18/24c`) × Timestep (`dt/2`) × Pinch-Depth (`0.25/0.40/0.55`) Convergence & Sensitivity Study

**Date**: 2026-12-04 · **Status**: PREREGISTERED (0 Stage 2C production executions; pending Codex pre-launch `DESIGN_GO`)
**Scope Tag**: **`DEVELOPMENT_DATA_ONLY`** · `study_scope: DEVELOPMENT_GRID_DT_DEPTH_CONVERGENCE` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
**Branch**: `agy/coating-1130` · **Parent Audited Pin**: `6c3ec041a` (Stage 2B Round 3G GO)
**Driver / Test Scripts**: `scripts/coating_mpm_cluster_stage2c.py` · `scripts/test_coating_mpm_cluster_stage2c.py`

---

## 1. Objective & Explicit Scope Boundaries

Stage 2B (`36` balanced arms + `S303_XSHIFT-30` companion at `cells = 12, grid = 200, pinch_frac = 0.40, dt_scale = 1.0`) established a 3-seed × 3-friction `S` vs `F` peak-load contrast at a single spatial resolution, single timestep, and single indentation fraction.

Stage 2C addresses the Codex pre-launch review findings (`B-01`, `B-02`, `X-01` from `audit_prelaunch_hit2_1203`) via a **self-contained, 36-arm balanced matrix** designed to answer three narrow, pre-declared development questions:

1. **Grid sensitivity (`cells ∈ {12, 18, 24}`, `grid ∈ {200, 300, 400}`)**: Holding continuous 7-SE + AM geometry and physical blade path strictly identical, are `S` peak, `F` peak, and `S/F` peak ratio (plus integrated `PINCH` impulse and fixed-window moving mean peak) stable and monotonically shrinking on observed grids across both asymmetric (`s202`) and symmetric (`s101`) layouts at `μ ∈ {0.0, 0.5}`?
2. **Spatial vs. temporal separation (`dt_scale = 1.0 vs 0.5`)**: On `s202` at **both `12c` and `24c`** (`μ ∈ {0.0, 0.5}`, `S` vs `F`), how sensitive are peak pressure, `PINCH` impulse, and fixed-window peak pressure to halving the timestep?
3. **Physical indentation depth sensitivity (`pinch_frac ∈ {0.25, 0.40, 0.55}`)**: On `s202` at `12c, μ = 0.5`, how do `PINCH` peak, pressure at target indentation depth, common-interval impulse, total `PINCH` work, contact arc, and post-release residual flattening respond when all three depths retract to a **common clearance height** followed by a **common contact-free observation duration**?

**Explicit non-claims (scope guardrails)**:
- Passing grid triplets justify **`PEAK_AND_ORDERING_STABLE_ON_OBSERVED_GRIDS`** only — NOT general mesh convergence in the asymptotic continuum limit.
- `s101` and `s202` constitute a **2-seed design-layout contrast** (mirror-symmetric vs. asymmetric); generalization to `s303` or random multi-grain packings is NOT claimed.
- `s101` timestep (`dt/2`) separation is **NOT measured** (`s101_dt_half_status = "NOT_MEASURED"`).
- All results remain 2D unconfined, non-adhesive model-contrast development data (`physics_result: false`, `stage3_go: false`, `three_dimensional_go: false`).

---

## 2. Geometry, Blade Path, and Observation Locks (`B-01` & `B-02` Resolution)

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
   - For each phase `P ∈ {PINCH, SHEAR, RELEASE, HOLD_FREE}` with physical duration `T_P`, step count `n_P = ceil(T_P / dt_nominal)` where `dt_nominal = dt_scale * dt_cfl`, and exact phase step size `dt_P = T_P / n_P <= dt_nominal`. Every arm arrives at the exact same physical time and blade coordinate at every phase boundary without CFL violation or tiny remainder-step division spikes.
   - `legacy_stage2b` parity at `dt_scale = 1.0, grid = 200, x_shift = 0` is verified to `< 1e-13` by unit tests before any Stage 2C run.
3. **Dual contact/coverage observation widths & separated snapshots**:
   - Every trace row and phase snapshot records BOTH:
     - **Fixed physical observation width `w_phys = 1.5 / 200 = 0.0075`** (`theta_cov_phys_deg`, `n_se_touch_phys`) — primary grid-independent contact/arc observable;
     - **Grid-scaled observation width `w_grid = 1.5 / grid`** (`theta_cov_grid_deg`, `n_se_touch_grid`) — legacy diagnostic companion.
   - Four distinct phase instants are recorded separately and never conflated: `@max_load`, `@whole_trace_max`, `@end_of_pinch`, `@end_of_release`, and `@final` (end of `HOLD_FREE`, with explicit `hold_free_max_p_blade_over_sy` and `hold_free_contact_free`).
   - Grain flattening is normalized by each grid's actual initial discrete minor diameter `d_minor0` (`flat_pct_vs_init_discrete`), with `mean_d_minor_initial`, `mean_d_minor_final`, and `flat_pct_vs_nominal_d_se` recorded alongside.
4. **Integrated & windowed load observables alongside instantaneous `J/dt` peak**:
   - `peak_p_blade_pinch_over_sy` (instantaneous normalized blade pressure peak in `PINCH`),
   - `pinch_impulse_total = sum_{PINCH} p_blade_n * dt_step` (exact integrated impulse over full `PINCH`),
   - `pinch_impulse_common_25` (exact integrated impulse over common physical indentation interval `[0, 0.25*H + 0.8*H_REF]`),
   - `pinch_work_norm = pinch_impulse_total * v_blade / D_SE` (exact normalized blade indentation work),
   - `max_p_blade_window_mean_over_sy` & `p_blade_pinch_tail_mean_over_sy` (exact piecewise-constant moving time-weighted mean over fixed physical window `W_win = (0.02 * H) / v_blade`),
   - `p_blade_at_pinch_end_over_sy` & `max_load_pinch_frac`.

---

## 3. Complete 36-Arm Execution Matrix & Resource Budget (`ibb` 20 CPUs)

| Block | Purpose | Seed | `cells` (`grid`) | `dt_scale` | `pinch_frac` | `μ` | Contact | Arms |
|---|---|---:|---|---:|---:|---|---|---:|
| `A1_GRID_S202` | Asymmetric 3-point grid ladder (self-contained `12/18/24c`) | `202` | `12 (200), 18 (300), 24 (400)` | `1.0` | `0.40` | `0.0, 0.5` | `S, F` | `12` |
| `A2_GRID_S101` | Symmetric layout grid ladder (incl. min `S/F=1.821` margin) | `101` | `12 (200), 18 (300), 24 (400)` | `1.0` | `0.40` | `0.0, 0.5` | `S, F` | `12` |
| `B1_DT_12C_S202` | Coarse-grid timestep separation (`dt/2`) | `202` | `12 (200)` | `0.5` | `0.40` | `0.0, 0.5` | `S, F` | `4` |
| `B2_DT_24C_S202` | Fine-grid timestep separation (`dt/2`) | `202` | `24 (400)` | `0.5` | `0.40` | `0.0, 0.5` | `S, F` | `4` |
| `C_DEPTH_12C_S202` | Indentation depth sensitivity (`0.25, 0.55` paired w/ `A1 0.40`) | `202` | `12 (200)` | `1.0` | `0.25, 0.55` | `0.5` | `S, F` | `4` |
| **Total** | **Self-contained Stage 2C matrix (`SHEAR`, `shear_over_d = 1.20`)** | `101, 202` | `12, 18, 24` | `1.0, 0.5` | `0.25, 0.40, 0.55` | `0.0, 0.5` | `S, F` | **36** |

- **Per-arm safety timeout (`--limit-s`)**: **`36,000.0 s` (`10.0 h`)** uniform across all 36 arms (locked in code `DEFAULT_ARM_LIMIT_S = 36000.0` and bound into `spec_sha256`).
- **Execution concurrency & threading**: `20` parallel CPU workers on `ibb` (1 CPU node, zero GPU usage) with LPT (longest-first) scheduling (`B2` 24c `dt/2` → `A1/A2` 24c → `A1/A2` 18c → `B1` 12c `dt/2` → `A1/A2/C` 12c) and enforced single-thread NumPy/BLAS (`OMP/OPENBLAS/MKL/VECLIB/NUMEXPR_NUM_THREADS=1`).
- **Estimated cost (`[extrapolated]`, wall-clock budget interpreted as machine elapsed time)**:
  - Based on archived `ibb` Stage 2B `12c` wall-times (`529–578 s` for `12,902–12,983` steps, `~43–45 ms/step`) and local WSL 30-step scaling (`18c/12c ≈ 1.95×`, `24c/12c ≈ 6.0×` per step):
    - `12c dt=1` (`~15,802` steps): `~11–13 min/arm`
    - `12c dt/2` (`~31,604` steps): `~22–26 min/arm`
    - `18c dt=1` (`~23,703` steps): `~35–42 min/arm`
    - `24c dt=1` (`~31,604` steps): `~1.9–2.5 h/arm`
    - `24c dt/2` (`~63,208` steps): `~3.9–5.0 h/arm` (`~5.5–6.5 h` with conservative `1.5×` node contention margin).
  - Total wall-clock on 20 CPUs: **`~4.5–6.5 h`** (`~2.4 GB` aggregate worker RSS; worker `ru_maxrss` recorded in every `receipt.json`).

---

## 4. Pre-Declared Development Convergence Criteria (`Q-B3`)

Applied identically to `peak_p_blade_pinch_over_sy`, `pinch_impulse_total`, and `max_p_blade_window_mean_over_sy`:
- **Numerical floor**: `DENOM_FLOOR = 1e-6`, precision floor `PREC_FLOOR = 1e-9`, relative tolerance `CONVERGENCE_REL_TOL = 0.05`.
- **Grid triplet `(12c, 18c, 24c)` per `(seed, mu)`**:
  1. All 6 arms (`S/F × 12/18/24c`) must have `pinch_complete == True` and finite values `> DENOM_FLOOR`.
  2. Strict ordering `S > F` must hold at all three grids (`12c, 18c, 24c`); otherwise `ORDERING_REVERSED`.
  3. **All three scalars** `X ∈ {S, F, S/F}` are checked independently: `|X24 - X18| / |X24| <= 0.05` AND `|X24 - X18| < |X18 - X12|` (monotone shrinkage). If `max(|X18-X12|, |X24-X18|) <= PREC_FLOOR`, that scalar is labeled `CHANGE_UNRESOLVED`.
  4. Joint verdict `PEAK_AND_ORDERING_STABLE_ON_OBSERVED_GRIDS` requires `S > F` at all 3 grids AND all three of `(S, F, S/F)` passing `STABLE_MONOTONE_LE_5PCT`. Simultaneous equal-percentage drift in `S` and `F` is rejected (`DRIFT_OR_UNCONVERGED`).
- **Timestep pair (`dt=1` vs `dt/2`) per `(cells, mu)` on `s202`**:
  - Requires `pinch_complete == True`, `S > F` at both timesteps, and `|X(dt/2) - X(dt)| / |X(dt/2)| <= 0.05` independently on `S`, `F`, and `S/F` → `DT_STABLE_ON_PAIR` vs `DT_SENSITIVE_ON_PAIR`.
- **`DOMAIN_EXIT_*` and `TIME_LIMIT` handling**:
  - Preserved with exact phase/step/bounds metadata and `endpoint_complete = False`; **strictly excluded** from residual endpoint comparisons. `TIME_LIMIT` arms are quarantined under `_preserved_incomplete/`, never reused as `COMPLETE`, and cause `RUN_ALL` to exit with `rc = 2`.

---

## 5. Resume, Atomic Publication, and Integrity Contract (`X-01`)

- Every arm binds an immutable **`spec_sha256`** covering all 7 byte-pinned source hashes, all 4 Python driver/observer hashes, continuous geometry `se_centers0_sha256`, physical path, phase step sizes/counts, observation widths, and `limit_s`.
- Per-arm publication follows **unique `.staging` → full trace/NPZ/metric self-verification → atomic two-rename publish** with crash recovery (valid `.staging`/`.stale` promoted; unverified crash residue quarantined to `_preserved_incomplete/` with `disposition = "INTERRUPTED_UNVERIFIED"` and SHA-256 manifest — never deleted or mislabeled).
- Exclusive `.stage2c_run.lock` prevents concurrent writes or offline analysis on active runs.
- `ANALYZE_ONLY` writes strictly to `stage2c_offline_analysis.json` (never mutates `stage2c_summary.json`), and its optional `--stage2b-archive` loader enforces strict path normalization and duplicate-path/arm-id conflict rejection (`rc = 1` on differing bytes, idempotent on identical bytes).
- Short-override API calls (`n_steps_override != None`) strictly refuse (`RuntimeError`) to overwrite any existing canonical arm directory regardless of contract or `limit_s`.
