# Stage 7B Preregistration — `W_ad` Multiseed Closure (`P_fab` Mode Transition + `35 MPa` Bridge + 4-Sphere CB Clusters)

**Date**: 2026-12-03 · **Status**: PREREGISTERED (0 execution results)
**Branch**: `agy/carbon-peel-1130` · **Parent Baseline**: Stage 7 v2 (`docs/reviews/dft_carbon_peel_stage7_physics_20261201/`)

---

## 1. Scientific Motivation & Exact Scope

Stage 7 v2 established two key results on a single random seed (`s101`):
1. **Arm B (`P_fab` sweep, `1 → 5 → 20 → 50 → 100 → 150 MPa → 0 MPa` unload)**: fracture mode transitioned from interface-dominated / mixed (`1–20 MPa`) to internal Ag–C cohesive failure (`intralayer_AgC` at `50–100 MPa`), leaving two gaps:
   - Single-seed uncertainty (`s101` only) across the transition curve,
   - Wide gap between `20 MPa` (`mixed`, slight tail truncation `end_sigma = 0.0145 MPa`) and `50 MPa` (`intralayer_AgC`),
   - Ballistic 1-particle grip artifact on abrupt `150 → 0 MPa` unload (`S7_plam150_B_s101`).
2. **Arm A (4-sphere deformable/breakable BPM Denka CB clusters)**: confirmed Mold (`0.801 MPa`, `intralayer_AgC`) > Pouch (`0.356 MPa`, `mixed`) on `s101` only (`2.25×`).

**Stage 7B** closes ALL three gaps with **16 preregistered LAMMPS DEM runs** scheduled cleanly onto 14 serial CPU slots (Arm A 4 long runs first at `t = 0`, Arm B 12 runs in parallel):

| Group | Cases (`N = 16`) | Seeds | Purpose |
|---|---:|---|---|
| **Arm A (`cbcluster` multiseed)** | 4 | `s202`, `s303` (`pouch`, `mold`) | Upgrades 4-sphere Denka CB clusters to full **3-seed median** (`s101 + s202 + s303`) |
| **Arm B (`P_fab = 35 MPa` bridge)** | 3 | `s101`, `s202`, `s303` | Halves the `20 ↔ 50 MPa` transition bracket to ±15 MPa with full **3-seed median** |
| **Arm B (`P_fab ∈ {5, 20, 50, 100} MPa`)** | 8 | `s202`, `s303` | Upgrades the entire transition curve (`5, 20, 35, 50, 100 MPa`) to full **3-seed median** (`max_disp_um >= 1.20–1.50` so `truncated == False`) |
| **Arm B (`P_fab = 150 MPa` gentle unload)** | 1 | `s101` (`S7B_plam150_B_s101_gentle`) | Clean damped unload (`v_p = 0.12`, 50k damped hold) to recover `150 → 0 MPa` without the 1-atom grip flyer |

---

## 2. Locked Physics, Inputs & Guardrails

- **DFT 2-body inputs (unchanged, zero calibration)**: $W_{\text{CC}} = 0.332\text{ J/m}^2$, $W_{\text{AgC}} = 0.493\text{ J/m}^2$, $E_{\text{CB}} = 5.0\text{ GPa}$, $E_{\text{CNF}} = 20.0\text{ GPa}$, $\nu = 0.30$, $\mu = 0.30$, binder = `none`, box = `2 × 2 µm` ($A_{\text{app}} = 4\text{ µm}^2$).
- **Hard Hertz cap**: $P_{\text{form}} \le 150.0\text{ MPa}$ on all 16 cases (no `mdr` pair style).
- **Per-seed gravity-settled nonwoven VGCF mats**:
  - `s101` reuses Stage 6/7 `_settled_nonwoven_cnf_s101.json` (1:1 exact VGCF bed parity with Stage 7 `s101` runs).
  - `s202` and `s303` settle independent nonwoven VGCF mats via `s6.gravity_settle_nonwoven_cnf(lmp_bin, seed=...)`.
- **Mandatory QC & exact-geometry metrics on EVERY run**:
  - `exact_dR_peak_comp` and `exact_dR_step0` via exact $a^2 = \delta R^*$ (`compute_exact_contact_metrics`, `abs(fn) > 1e-12`, `method="nearest"`),
  - `dup_steps == 0` and `nonfinite_count == 0` verified directly on raw `peel_curve_*.csv`,
  - `n_top_grip` printed via `STATE_GRIP ngrip=$(count(top_grip))` and asserted `>= 100` (guards against single-atom flyer grips),
  - `truncated == False` target across all 16 runs (`max_disp_um = 1.40` for `20–50 MPa`, `1.50` for `100–150 MPa`),
  - Full raw snapshots (`pairs_peak_comp`, `atoms_peak_comp`, `pairs_step0`, `atoms_step0`, `peel_traj`) archived for independent verification.

---

## 3. Pre-Declared Acceptance / Falsification Criteria

1. **Multiseed mode-transition robustness**: Report raw per-seed `sigma_max`, `G_dem`, `G_grip`, `A_real/A_app (exact dR)`, and `break_location` at every pressure (`5, 20, 35, 50, 100, 150 MPa`) with 3-seed medians and `[min, max]` ranges. Any seed exhibiting a different mode at `20`, `35`, or `50 MPa` is reported transparently as part of the transition band (never suppressed).
2. **4-sphere CB cluster multiseed robustness**: Report 3-seed median Mold vs Pouch `sigma_max`, `G_dem`, `G_grip`, and `break_location`, including `nbonds_broken_comp` vs `nbonds_broken_peel`.
3. **Zero post-hoc filtering**: All 16 runs and their exact QC fields (`truncated`, `dup_steps`, `n_top_grip`, `action_reaction_diff_peak_pct`) are reported verbatim.
