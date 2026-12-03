# Suyoung 3D MPM Phase 1 v2 Results — Full 9/9 Production GPU Matrix (`ti.floor` Periodic Fix Verified)

**Date**: 2026-12-03 *(Rev 2 — Codex Round 3A `3A-1V01..1V04` 공식 처분·물성·예산 정정 반영)* · **Branch**: `agy/suyoung-1130` · **Code Pin**: `9c3378361`
**Scope Tag**: **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
**Official Phase 1 v2 Disposition (`3A-1V01` / `3A-1V03`)**: **Loading 9/9 Confirmed (`GO`) · Preregistered Gate `G2` = `HOLD` (`4/9` detached: `4/4 K=1 PASS`, `5/5 K=8 INCOMPLETE`) · Mesh Convergence `P3` (`8c→12c`: `+4.802%p > 3%p`) = `UNCONVERGED`**.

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

## 2. Full 9/9 Production 3D MPM Results (`9/9 nf = 0`, `9/9 ≥ 300 MPa First Threshold Events (300.13–319.69 MPa)`, `9/9 U4 Clean`)

| Case ID | Spheres | MPM Points | `K` | `nf` | `P_top` (GPa) | `FB%` | `Φ_tgt` (`≥ 300 MPa`) | `Φ_end` | `spr%` | `P_end` (GPa) | `det` | VRAM | Wall |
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

## 3. Key Findings, Official Dispositions & Honest Unloading Diagnostic (`3A-1V01..1V04`)

1. **Resolution of v1 Position Non-Finite Divergence (`9/9 nf = 0`, up to `51.59M` points and `15,884` 3D spheres)**:
   - Jointly replacing `ti.cast(Xp - 0.5, ti.i32)` with `ti.cast(ti.floor(Xp - 0.5), ti.i32)`, safe periodic modulo, `pvol`-scaled mass cutoffs, low-mass node handling, and pre-contact wall BCs reduced reported position `nonfinite_count` from `6M–145M` in v1 to **`0` across all 9 runs** (note: `nonfinite_count` checks periodic-wrapped/clamped position components, not full velocity/stress tensors; improvement is attributed to the full v2 patch set, not `floor` alone).
2. **3D Loading Threshold Events (`300.13–319.69 MPa`, `FB = 0.45–6.22%`, `colfree = True` on initial packing) & Honest Counterexamples (`3A-1V03`, `3A-1V04`)**:
   - **S-real (`E = 22.06 GPa, ν = 0.36`, `15 µm 8c`)**: At identical `z = 8.8001 µm (Φ = 0.6873)`, two-platen mean pressure is `P_mean(S) = 0.275 GPa > P_mean(F25) = 0.271 GPa > P_mean(F00) = 0.241 GPa` (top-platen alone: `0.27387 / 0.26712 / 0.24085 GPa`), reaching threshold events `Φ_tgt(F00) = 0.7078 > Φ_tgt(S) = 0.7025 ≈ Φ_tgt(F25) = 0.7025` (`+0.534%p` for `F00 − S`).
   - **S-soft (`E = 1.53 GPa, ν = 0.49` — corrected from typo `2.0 GPa`, `3A-1V04`, `15 µm 8c`)**: Friction `μ: 0.00 → 0.25` lowers `Φ_tgt: 0.7230 → 0.7123` (`−0.0107`). **Material counterexample to preregistered prediction `P1` (`3A-1V03`)**: unlike `S-real` (`+0.534%p` at 15 µm, `+0.260%p` at 30 µm), `S-soft` gave `Φ_tgt(F00) − Φ_tgt(S) = 0.7230 − 0.7264 = −0.340%p`.
   - **Height comparison (`15 µm → 30 µm`, `7,220 → 15,884` spheres)**: `S: 0.7025 → 0.7009 (−0.157%p)`, `F00: 0.7078 → 0.7035 (−0.431%p)` at respective threshold events (not identical steady-state pressure).
   - **Grid refinement (`8c → 12c`, `51.59M` pts — OFFICIAL DISPOSITION: `UNCONVERGED`, `3A-1V03`)**: `S-real` shifted `Φ_tgt: 0.70250 → 0.75052` (**`+4.802%p > 3%p` preregistered `P3` threshold**; `spr%: 5.34% → 3.88%`, `FB = 1.5%`).
3. **Honest `K=8` Unloading Finding & Official `G2 = HOLD` (`3A-1V01`, `3A-1V02`)**:
   - All `4/4` `K=1` (`S`) runs met the pressure-detachment criterion (`P_end = 0.00000`, `PHASE1_PASS`), whereas **all `5/5` undamped `K=8` (`F`) runs failed to reach the pressure-detachment criterion before the step budget ended** (`P_end = 0.869–10.676 MPa`, `PHASE1_INCOMPLETE`). Consequently, **preregistered Gate `G2` (requiring 9/9 detach) is `HOLD`**.
   - **Step-budget disclosure (`3A-1V02`)**: `K=8 REAL` arms ran the registered `16,000` unload steps (`+4.00 µm`), whereas **`K=8 SOFT` arms ran `24,000` unload steps (`~+3.361 µm`, exceeding the preregistered `16,000`-step cap)**; their minimum `p_top` remained `1.659 / 1.483 MPa > 0.1 MPa`, so the extra budget did not alter the `det = False` verdict.
   - **Causal attribution guardrail (`3A-1V02`)**: Undamped granular-gas rebound (vs single-field numerical welding) is a **working hypothesis** supported by height/pressure scaling, not causally proved by Phase 1 v2 alone; free springback and causal decomposition require paired damped vs undamped Phase 1B runs (executed in Wave 1).
