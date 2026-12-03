# Suyoung 2D Step A-2B Preregistration — 3-Seed Closure (`K10 g16`, `K10 g12`, `K02 g12` across `s101, s202, s303`)

**Date**: 2026-12-03 · **Status**: PREREGISTERED (0 execution results)
**Scope Tag**: **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `slim_3b_n64: true` · `full_memo32_stage3_complete: false` · `stage3_go: false` · `three_dimensional_go: false`
**Branch**: `agy/suyoung-1130` · **Parent Baseline**: `docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/` (`23/23` Step A-2 complete)

---

## 1. Purpose & 13-Arm Confirmatory Closure Matrix

Step A-2 (`23/23` complete) established two central findings that still had `< 3` seeds at key points:
1. **`K10 g16` (`κ = 1.0`, `16 cells / min D_SE`, `~80,436` SE points)**: `F(0.0) Φ_d = 0.9408` entered the `CB20 [0.94, 1.00]` band and preserved `P(S)/P(F0.5) = 1.628× (@ 0.86)`, but only on **`s101`** (1 seed).
2. **`K02 g12` (`κ = 0.2`, `μ = 0.0` & `μ = 0.5`)** and **`K10 g12`**: covered `s101` and `s202` (2 seeds), including an honest sign reversal on `K02 μ=0 s202` (`Δφ(F−A) = −0.00794`).

**Step A-2B** adds **13 preregistered arms** (0 duplicates with Step A-2) so EVERY core Step A-2 series achieves **full 3-seed medians (`s101, s202, s303`)**:

| Series | New Arms (`N = 13`) | Combined with Step A-2 |
|---|---:|---|
| **`K10 g16` (`S, F05, F00`)** | 6 (`s202`, `s303`) | Full **3-seed** fine-grid (`g16`) `S` vs `F05` vs `F00` (`9` arms) |
| **`K10 g12` (`S, F05, F00`)** | 3 (`s303`) | Full **3-seed** paired `g12 → g16` grid-refinement check (`9` arms) |
| **`K02 g12 μ=0` (`A00, F00`)** | 2 (`s303`) | Full **3-seed** evaluation of `Δφ(F−A)` at `κ = 0.2, μ = 0.0` (`6` arms) |
| **`K02 g12 μ=0.5` (`A05, F05`)** | 2 (`s303`) | Full **3-seed** evaluation of `Δφ(F−A)` at `κ = 0.2, μ = 0.5` (`6` arms) |

---

## 2. Locked Invariants & Integrity Gates

- **7 byte-pinned repo sources + `driver.py` + `suyoung_planA_step2_driver.py`**: verified untouched via `eng.verify()` before any execution.
- **Exact 100-step cross-machine parity gate (`_crosscheck_K02_F00_100`)**: executed first; requires `|ΔΦ_m|, |ΔΦ_d|, |Δ(p_bot/E)|, |ΔO10| <= 1e-12` against the canonical `REF_S100` anchor.
- **Per-arm time cap**: `limit_s = 43200.0` (12 h, raised from 8 h so `g16` arms never risk timeout).
- **Mandatory QC**: `u4_neg == 0`, `penetration == 0.0`, `dup_steps == 0`, `nonfinite == 0`, full `trace.csv` SHA-256 receipts, and honest verbatim reporting of all 13 arms without post-hoc filtering.
