# Suyoung 3D MPM Wave 1 Preregistration — Phase 1B Unloading Damping & Small 3D 3-Way Moving-AM Benchmark

**Date**: 2026-12-03 · **Branch**: `agy/suyoung-1130`
**Scope Tag**: **`DEVELOPMENT_DATA_ONLY`** (`physics_result: false`, `stage3_go: false`, `three_dimensional_go: false`)
**Hardware**: `ibb` `--qos=rtx3090-5 --partition=rtx3090 --gres=gpu:rtx3090:1` (5 independent 1-GPU parallel jobs)

---

## 1. Objectives & Falsifiable Hypotheses

1. **Part A — Phase 1B (`K=8` Quasi-Static Unloading Damping Closure, GPUs 1–2)**:
   - Phase 1 v2 (`503b40dec`) proved `9/9 nf = 0` and clean `300 MPa` loading on `K=8`, while diagnosing zero-gravity, zero-damping granular-gas rebound during unloading (`det = False`, `+46.4%` at `15 µm`, `+21.0%` at `30 µm`).
   - **Pre-registered checks**:
     - `P1B_F00_15_Z00_UL05` vs `P1B_F00_15_Z00_UL10`: verify `det = True`, `KE/W_ext < 1e-3`, loading `Φ_tgt` reproduces Phase 1 v2 `0.7078` (`ζ_load = 0`), and `spr%` stability between `ζ_ul = 0.05` and `0.10`.
     - `P1B_F00_15_DEV02_UL05`: verify affine-free loading deviation damping (`ζ_dev = 0.02`) causes `< 0.5%p` shift in `Φ_tgt` (`P_drag ≡ 0` analytical guarantee).
     - `P1B_F00_30_Z00_UL05`: verify `30 µm` tall `K=8` bed (`15,884` spheres, `33.5M` pts) detaches cleanly (`det = True`) and converges toward height-invariant intrinsic `spr%`.
     - `P1B_F25_15_Z00_UL05`: measure friction (`μ = 0.25`) effect on true unloaded `Φ_end` and `spr%`.

2. **Part B — Small 3D 3-Way Moving-AM Benchmark (`20×20×18 µm`, GPUs 3–5)**:
   - **Strictly paired geometry**: identical zero-overlap (`Z0 == 0`) 3D composite packing (`N_AM = 16`, `D_AM = 6.0 µm`; `N_SE ≈ 2,204`, `D_SE = 1.0 µm`; `80:20 wt%` AM:SE; `dx = 0.167 µm = 6c` SE; `E_SE = 22.06 GPa, ν_SE = 0.36, σ_y = 0.30 GPa`; `E_AM = 140 GPa, ν_AM = 0.25, ρ_AM/ρ_SE = 2.5508`; identical `pack_sha256` & identical physical `v_wall`).
   - **Three models**:
     - **Model 1 (`hard_rigid`, GPU 3)**: PGS unilateral rigid AM (`~0%` AM–AM overlap) + `A'-0` momentum/angular-momentum-conserving rigid-AM ↔ `K`-field SE contact.
     - **Model 2 (`hertz_rigid`, GPU 4)**: Rigid AM + `140 GPa` Hertz + Tsuji-Tanaka viscoelastic damping (`e = 0.25, 0.50`) AM–AM & AM–wall + `A'-0` rigid-AM ↔ `K`-field SE contact.
     - **Model 3 (`full_mpm`, GPU 5)**: Full 2-phase deformable MLS-MPM (`140 GPa` elastic AM + `22.06 GPa` J2 plastic SE, disjoint multi-field IDs `k_am + k_se`) serving as the ground-truth continuum oracle.
   - **Primary comparison observables (measured, not assumed)**:
     - Macroscopic compaction & springback: `Φ_tgt`, `Φ_end`, `spr%`, `det`, `FB%`, `u4_neg`, `nf`
     - AM load share: `f_AM_top`, `f_AM_bot`
     - AM coordinates & velocity dynamics: pairwise `RMS(Δx_AM)`, `max|v_AM|/v_wall`, `RMS(v_AM)/v_wall`, `RMS(|ω_AM|·R_AM)/v_wall`, `KE_AM/W_ext`, `KE_SE/W_ext`, `max_am_am_overlap_pct`
     - Quasi-static rate convergence: paired `platen_mach = 0.01` (`v_wall`) vs `0.005` (`v_wall/2`) on all three models
     - Microstructure & transport: 3D voxel `ε_voxel`, `ε(z)`, conformal `A_real / A_AM`, and 3D through-plane SE continuum tortuosity `τ²_bulk`.

---

## 2. 5-GPU Execution Matrix (`15` Production Runs + Mandatory Pre-Run Gates)

| GPU Job | Script | Pre-Run Gate | Production Arms | Est. VRAM | Est. Wall |
|---|---|---|---|---:|---:|
| `w1_g1_p1b_15` | `suyoung_3d_stage4_dev.py` | `U9` CUDA + `16/16` unittest | `P1B_F00_15_Z00_UL05`, `P1B_F00_15_Z00_UL10`, `P1B_F25_15_Z00_UL05` | `2.9 GB` | `~1.5 h` |
| `w1_g2_p1b_30` | `suyoung_3d_stage4_dev.py` | `U9` CUDA | `P1B_F00_15_DEV02_UL05`, `P1B_F00_30_Z00_UL05` | `5.6 GB` | `~2.2 h` |
| `w1_g3_am_m1` | `suyoung_3d_am_benchmark.py` | `U10` CUDA + `21/21` unittest | `AM3W_M1_MU00_V1`, `AM3W_M1_MU00_VHALF`, `AM3W_M1_MU25_V1` | `1.8 GB` | `~0.9 h` |
| `w1_g4_am_m2` | `suyoung_3d_am_benchmark.py` | `U10` CUDA | `AM3W_M2_E25_MU00_V1`, `AM3W_M2_E50_MU00_V1`, `AM3W_M2_E25_MU00_VHALF`, `AM3W_M2_E25_MU25_V1` | `1.8 GB` | `~1.2 h` |
| `w1_g5_am_m3` | `suyoung_3d_am_benchmark.py` | `U10` CUDA | `AM3W_M3_MU00_V1`, `AM3W_M3_MU25_V1`, `AM3W_M3_MU00_VHALF` | `2.6 GB` | `~2.0 h` |

---

## 3. Go/No-Go Passing Criteria (Pre-Registered)

- **Integrity**: `nf == 0`, `u4_neg == 0`, `reached_target == True` (`P_top >= 0.30 GPa`), `detached == True` on all damped arms.
- **Phase 1B**: `KE/W_ext < 1e-3` at unload end; `|Φ_tgt(DEV02) - Φ_tgt(Z00)| < 0.005`; `15 µm` vs `30 µm` `spr%` convergence (no lid-tracking gas rebound).
- **3-Way AM Selection Gate**: Model 1 or Model 2 is accepted for thick RVE scale-up only if its measured gap against Model 3 (`full_mpm`) satisfies `|ΔΦ_tgt| < 0.01`, `|Δf_AM| < 0.05`, `|ΔA_real/A_AM| < 0.03`, `|Δτ²/τ²| < 0.05`, and `v_wall` vs `v_wall/2` shift `< 1%`. Otherwise the exact discrepancy is reported and investigated before large-RVE deployment.
