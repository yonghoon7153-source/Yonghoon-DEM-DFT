# Suyoung 3D MPM Phase 1 v2 Results — Full 9/9 Production GPU Matrix (`ti.floor` Periodic Fix Verified)

**Date**: 2026-12-03 · **Branch**: `agy/suyoung-1130` · **Code Pin**: `9c3378361`
**Scope Tag**: **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`

---

## 1. Pre-Run Gate Verification (`3/3` GPUs PASS)

- **Pure-NumPy Unit Suite**: `15/15 PASS` (including periodic `x = 0` seam regression).
- **GPU `U9_CONTACT_UNIT` + Periodic Seam Regression**: **`3/3` GPUs `U9_3D_CONTACT_PASS`**.
- **15-Second `K=8` Bulk Stability Canary (`600` steps)**: **`3/3` GPUs `nf = 0`, `u4neg = 0`, `c3p = 0..4`, `187–195 st/s`**.
- **Raw Result Tarballs**:
  - `p1v2_g1_results.tar.gz` (`13,710 B`, SHA-256 `69e7aacac75f026a9a33d03d672b6a248431798a73abd81dcf681b449fb2f2e2`)
  - `p1v2_g2_results.tar.gz` (`22,272 B`, SHA-256 `ec68351208bfbc5966e4fc45e014dd7df1220806cf2a24347858bd2795525f89`)
  - `p1v2_g3_results.tar.gz` (`17,729 B`, SHA-256 `6b67b171f5c34aa7523f3a4910c149cfee86883923ab04399ece22824817771e`)

---

## 2. Full 9/9 Production 3D MPM Results (`9/9 nf = 0`, `9/9 P = 300 MPa`, `9/9 U4 Clean`)

| Case ID | Spheres | MPM Points | `K` | `nf` | `P_top` (GPa) | `FB%` | `Φ_tgt` (`300 MPa`) | `Φ_end` | `spr%` | `P_end` (GPa) | `det` | VRAM | Wall |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| `P1V2_S_REAL_15_8C_K1` | `7,220` | `15.23M` | `1` (`colfree`) | `0` | `0.311` | `3.8%` | **`0.7025`** | `0.6644` | `5.34%` | `0.00000` | `True` | `1.85 GB` | `711s` |
| `P1V2_F00_REAL_15_8C_K8` | `7,220` | `15.23M` | `8` (`colfree`) | `0` | `0.300` | `0.5%` | **`0.7078`** | `0.4825` | `46.43%` | `0.00136` | `False` | `2.88 GB` | `1980s` |
| `P1V2_F25_REAL_15_8C_K8` | `7,220` | `15.23M` | `8` (`colfree`) | `0` | `0.320` | `6.2%` | **`0.7025`** | `0.4811` | `45.48%` | `0.00087` | `False` | `2.88 GB` | `1986s` |
| `P1V2_S_SOFT_15_8C_K1` | `7,220` | `15.23M` | `1` (`colfree`) | `0` | `0.301` | `0.5%` | **`0.7264`** | `0.5989` | `20.78%` | `0.00000` | `True` | `1.85 GB` | `1642s` |
| `P1V2_F00_SOFT_15_8C_K8` | `7,220` | `15.23M` | `8` (`colfree`) | `0` | `0.305` | `4.0%` | **`0.7230`** | `0.5180` | `39.27%` | `0.00242` | `False` | `2.88 GB` | `3519s` |
| `P1V2_F25_SOFT_15_8C_K8` | `7,220` | `15.23M` | `8` (`colfree`) | `0` | `0.301` | `6.2%` | **`0.7123`** | `0.5111` | `38.83%` | `0.00216` | `False` | `2.88 GB` | `3476s` |
| `P1V2_S_REAL_15_12C_K1` | `7,220` | `51.59M` | `1` (`colfree`) | `0` | `0.303` | `1.5%` | **`0.7505`** | `0.7217` | `3.88%` | `0.00000` | `True` | `5.41 GB` | `3512s` |
| `P1V2_S_REAL_30_8C_K1` | `15,884` | `33.50M` | `1` (`colfree`) | `0` | `0.303` | `1.6%` | **`0.7009`** | `0.6770` | `3.63%` | `0.00000` | `True` | `3.63 GB` | `2692s` |
| `P1V2_F00_REAL_30_8C_K8` | `15,884` | `33.50M` | `8` (`colfree`) | `0` | `0.306` | `3.5%` | **`0.7035`** | `0.5826` | `20.95%` | `0.01068` | `False` | `5.57 GB` | `6424s` |

---

## 3. Key Findings & Honest Unloading Diagnostic

1. **Complete Resolution of v1 NaN Explosion (`9/9 nf = 0`, up to `51.59M` points and `15,884` 3D spheres)**:
   - Replacing `ti.cast(Xp - 0.5, ti.i32)` with `ti.cast(ti.floor(Xp - 0.5), ti.i32)` + safe periodic modulo + `pvol`-scaled cutoffs reduced `nonfinite_count` from `6M–145M` in v1 to **`0` across all 9 production runs** (`5/5 K=8` multifield runs + `4/4 K=1` single-field runs, VRAM `1.85–5.57 GB`).
2. **3D Loading Physics Confirmed (`300 MPa`, `FB = 0.4–6.2%`, `colfree = True` on all `7,220` and `15,884` spheres)**:
   - **S-real (`22.06 GPa`, `15 µm 8c`)**: At identical `z = 8.800 µm (Φ = 0.6873)`, `P(S) = 0.275 GPa > P(F25) = 0.271 GPa > P(F00) = 0.241 GPa` (**`−12.5%` frictionless softening**, `FB = 0.1%`), reaching **`Φ_tgt(F00) = 0.7078 > Φ_tgt(S) = 0.7025 ≈ Φ_tgt(F25) = 0.7025`**.
   - **S-soft (`2.0 GPa`, `15 µm 8c`)**: Friction `μ: 0.00 → 0.25` lowers density **`Φ_tgt: 0.7230 → 0.7123` (`−0.0107`)**.
   - **Height scaling (`15 µm → 30 µm`, `7,220 → 15,884` spheres)**: `Φ_tgt` converges cleanly (`S: 0.7025 → 0.7009`, `F00: 0.7078 → 0.7035`, `F00 > S` preserved at `30 µm`!).
   - **Grid refinement (`8c → 12c`, `51.59M` pts)**: `S-real` raises `Φ_tgt: 0.7025 → 0.7505` (`+0.0480`) and lowers `spr%: 5.34% → 3.88%` (`FB = 1.5%`).
3. **Honest `K=8` Unloading Finding (`5/5 K=8 det = False` vs `4/4 K=1 det = True`)**:
   - All `4/4` `K=1` (`S`) runs detached cleanly (`P_end = 0.00000`, `det = True`) because single-field velocity sharing numerically welds spheres into one block.
   - All `5/5` `K=8` (`F`) runs are genuinely separate, non-cohesive spheres in **zero gravity (`g = 0`) and zero kinetic damping**: elastic rebound energy converts into bouncing granular-gas kinetic energy pushing symmetrically on both top and bottom platens (`p_top ≈ p_bot`), expanding with the `+4.0 µm` rising lid (`+46%` on `15 µm`, `+21%` on `30 µm` — half the relative `%` for double the bed height, confirming lid-tracking granular gas expansion!).
   - **Phase 1B Remediation**: Add quasi-static local kinetic damping (`--damp-alpha`, paired `0.0` vs `0.05` comparison) + kinetic energy logging before claiming `K=8` unloaded springback.
