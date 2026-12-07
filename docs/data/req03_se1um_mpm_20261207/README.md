# Request 03 Option 1 — 1 µm Li₆PS₅Cl SE-Only 3D MPM Compaction & Unloading (10 / 100 / 400 MPa)

- **Date**: 2026-12-07 · **Cluster Job**: `398363` (`req03_se3p`, 3× RTX 3090)
- **Source archive SHA-256**: `11c15512c41eaad43fb560d3b96d4360210c35b2e632f1ed60a73461691ce558` (`req03_se1um_3p_results.tgz`)
- **Engine / Geometry**: `scripts/suyoung_3d_stage4_dev.py RUN_LOAD_UNLOAD`, `25×25×15 µm`, `8 cells/D` (`200×200×130`), `7,220` spheres (`1 µm`, `15,226,980` MPs), `n_fields=8`, `contact_mode=multifield`, `mu_contact=0.25`, `contact_sweeps=8`, `E=22.06 GPa`, `ν=0.356`, J2 `σ_y=0.30 GPa`, `W_ad=0` (non-cohesive), `platen_mach=0.0025` (`V/c_S=0.00529`), `hold_steps=1600`, `damp_load_dev=0.0`, `damp_unload=0.05`, `seed=101`.
- **Initial loose bed**: `z_0 = 14.5739 µm`, `por_0 = 0.58500` (`ρ_rel,0 = 41.50%`).

---

## 1. Run Summary (`2/3 PASS`, `1/3 PHASE1_INCOMPLETE`)

| Run | Target | Verdict | `p_top / p_bot` at target (MPa) | Force Balance | `hold_end` `p_top / p_bot` (MPa) | `ρ_rel` (load → unload) | Springback | Steps (`load / hold / ul`) | `c3p_frac` at target | `nf` | Wall time |
|---|---:|---|---|---:|---|---|---:|---|---:|---:|---:|
| `req03_se1um_p010mpa.json` | 10 MPa | **`PHASE1_PASS`** | `12.45 / 10.48` | `15.80%` | `5.71 / 11.06` | **`46.55% → 45.54%`** | `3.44%` | `25,280 / 1,600 / 7,660` | `0.18%` | `0` | `25.7 min` |
| `req03_se1um_p100mpa.json` | 100 MPa | **`PHASE1_PASS`** | `101.15 / 99.84` | **`1.29%`** | `89.52 / 88.36` | **`57.73% → 50.46%`** | `14.73%` | `65,560 / 1,600 / 25,140` | `15.25%` | `0` | `70.0 min` |
| `req03_se1um_p400mpa.json` | 400 MPa | **`PHASE1_INCOMPLETE`** | `400.36 / 380.59` | `4.94%` | `485.96 / 483.00` (**spontaneous growth**) | `70.16%` → *(INVALID)* | *(INVALID)* | `95,260 / 1,600 / 27,160` | **`44.24%`** | **`2,975`** | `295.9 min` |

---

## 2. Verified Physical Readout (`10 / 100 MPa` Complete Load–Unload + Loading Curve to `250 MPa`)

1. **Irreversible compaction & unloading stiffness (`100 MPa`, `PHASE1_PASS`)**:
   - Platen strain decomposition (`z_0 = 14.5739 → z_load = 10.4776 → z_det = 11.7151 µm`): total engineering strain `28.11%` = **irreversible plastic + rearrangement strain `19.62%`** + elastic recovery `8.49%` (bed springback `14.73%`).
   - Unloading tangent stiffness (`30–90% P_hold`, `n=12` trace points, periodic lateral zero-strain): constrained modulus **`M_tan = 1.96 GPa`** (equivalent Young's modulus **`E_tan ≈ 1.19 GPa`** at `ν = 0.356`; full-unload secant `M_sec = 0.76 GPa` / `E_sec ≈ 0.46 GPa`). This low effective modulus reflects the high residual porosity (`49.54%`) of a non-cohesive (`W_ad = 0`) loose-packed bed at `100 MPa`.
2. **Irreversible compaction (`10 MPa`, `PHASE1_PASS`)**:
   - Relative density increases `41.50% → 46.55%` under load and retains **`45.54%`** (`+4.04%p`) after full platen detachment (`spr = 3.44%`), driven primarily by particle rearrangement and localized contact plasticity.
3. **Deterministic loading trajectory milestones (shared seed `101`, before high-density instability onset)**:
   - `ρ = 45.0%`: `p_top = 6.7 MPa`, `p_bot = 5.1 MPa`
   - `ρ = 50.1%`: `p_top = 25.1 MPa`, `p_bot = 24.2 MPa` (`FB = 3.6%`)
   - `ρ = 55.0%`: `p_top = 70.6 MPa`, `p_bot = 69.1 MPa` (`FB = 2.1%`)
   - `ρ = 60.0%`: `p_top = 132.3 MPa`, `p_bot = 126.0 MPa` (`FB = 4.8%`)
   - `ρ = 65.1%`: `p_top = 178.9 MPa`, `p_bot = 184.1 MPa` (`FB = 2.9%`)
   - `ρ = 68.7%`: `p_top = 252.0 MPa`, `p_bot = 257.4 MPa` (`FB = 2.1%`, `ke = 8.8e-6`)

---

## 3. Root-Cause Diagnosis of `400 MPa` Failure (`PHASE1_INCOMPLETE`, `nf = 2,975`)

- **Strict fail-closed disposition**: `req03_se1um_p400mpa.json` is **INVALID for unloading** (`finite_ok = False`, `detach_ok = False`, `u4_real_load_verified = False`). Its `rho_ul = 58.27%` and `spr = 19.81%` MUST NOT be cited as valid physical results.
- **Exact mechanism observed in trace**:
  - Loading remained smooth and balanced (`FB <= 4.8%`) up to `~250 MPa` (`step 92,400`, `ρ = 68.7%`).
  - Between `step 93,000` and `95,260` (`ρ = 69.0% → 70.16%`), pressure accelerated steeply (`266 → 400 MPa`) as multi-field overlap surged to **`c3p_nodes = 903,484` (`c3p_frac = 44.24%` of all contact nodes)**.
  - During the stationary **hold** phase (`v_plate = 0`, `1,600` steps), both `p_top` and `p_bot` **spontaneously grew `+21%` (`400 → 486 MPa`)** rather than relaxing.
  - During **unloading** (platen moving upward), `p_top` and `p_bot` **diverged exponentially (`0.42 → 0.73 → 1.82 → 8.66 → 282 GPa`, `ke_step` `6.5e-6 → 0.49`)** until `abort_nonfinite_unload` triggered cleanly at `step 124,020` (`nf = 2,975`).
- **Implication for future `>300 MPa` 3D MPM runs**: With `K = 8` color fields on `7,220` spheres, reaching `ρ ≈ 70%` pushes 3+-field contact overlap past `~44%`, triggering a self-amplifying energy-pumping instability in pairwise Gauss–Seidel multi-field contact projection (`contact_sweeps=8`, `μ=0.25`) + `damp_unload` during hold/unload. Higher-pressure (`400 MPa`) SE-only compaction requires either more color fields (`K > 8`), smaller `dt` / modified multi-field contact damping, or capping at `≤ 300 MPa` where `c3p_frac` stays bounded.
