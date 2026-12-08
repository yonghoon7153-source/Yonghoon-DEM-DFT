# REQ03B-R2-1207 — Li₆PS₅Cl 1 µm Polycrystalline Pellet Track B DEM Suite (54/54 Runs)
> 12-08 · 1저자: 실행 GO 기록 없음 → 결과 = 봉인 전 개발 자료 · 덧붙임 = `docs/reviews/w_ad_req03_trackB_amendment_posthoc_20261208.md`

- **Date**: 2026-12-07 · **LAMMPS binary SHA-256**: `228499ff3f0e7efa6c12d0d0a7026bcd087cb0adb643d4549e89235969e6bb67` (B3 pin match)
- **Scope**: Preliminary literature-range grain-boundary sensitivity (`W_sep = 0.11–1.02 J m⁻²`, `Xie 2024`) prior to post-seminar Track A misorientation-resolved DFT direct-separation curves.
- **QC Summary (54/54 PASS)**:
  - `E_eff` invariance across all GB distributions per packing: `seed 101: 12.562 GPa (0.0000%)`, `seed 202: 12.718 GPa (0.0000%)`, `seed 303: 12.747 GPa (0.0000%)` (threshold `<= 0.5%`).
  - Lateral zero-stress control (`P2-01` sign-corrected virial): `max(|σ_lat|/|σ_zz|) = 0.95% <= 1.0%` (`54/54 PASS`).
  - `[정정 12-08 · REQ03B-XCHK-P1-01 · 1저자 Q7]` 위 줄은 상자 부피 분모 · 실행 창 값이다. 침대 부피 분모로는 실행 창 직접 초과 35/54 · 같은 파단 전 궤적으로 확정 초과 48/54 · 미확인 6/54 · 확인된 통과 0/54 (agy 판정 · 우리 재현 같음 · '같은 궤적' = [추론]) — `docs/reviews/agy_review_req03b_xchk_20261208.md` · `docs/reviews/req03b_xchk_fix_plan_20261208.md`.
  - Complete-separation runs with closed energy ledger (`residual < 2%`): `32/54`.
  - Rate-halving quasistatic check (`SENS_rateHalf_Cmean`): `ΔE_eff = -1.10%`, `Δσ_init = -2.07%`, `Δσ_peak = -3.19%`.
  - Load–unload linear-brittle check (`SENS_unload_Cmean`): `unload_residual_strain = 0.0`.

## Main 36-Run Arm Summary (3 independent `11.5–11.7%` porosity packings, `R = 0.5 µm`)
| Arm | n | `σ_init` median [range] (MPa) | vs `C-mean_A1` | `σ_peak` median [range] (MPa) | vs `C-mean_A1` | `G_eff` / `G_GB` (J m⁻²) | Weak-GB selectivity |
|---|---:|---|---:|---|---:|---|---:|
| `C-mean_A3` (Uniform all-11 mean (0.48)) | 3 | **31.49** [31.03–32.11] | `+22.5%` | **48.97** [47.25–49.83] | `+22.6%` | 1.22 / 0.489 (2/3) | — |
| `C-bulk` (Uniform cleavage (0.43)) | 3 | **29.75** [29.29–30.38] | `+15.7%` | **46.65** [44.83–47.52] | `+16.7%` | 1.111 / 0.352 (2/3) | — |
| `A2-` (Weak GBs transverse) | 6 | **27.61** [25.69–28.29] | `+7.4%` | **40.43** [40.08–41.72] | `+1.2%` | N/A (0/6) | 0.87× |
| `C-mean_A1` (Uniform stoich. mean (0.32)) | 3 | **25.71** [25.62–26.28] | `+0.0%` | **39.96** [38.90–41.35] | `+0.0%` | 0.861 / 0.296 (3/3) | — |
| `A3` (All-11 mixed (0.11–1.02)) | 6 | **24.19** [23.62–25.54] | `-5.9%` | **36.91** [36.37–37.40] | `-7.6%` | 0.909 / 0.258 (3/6) | 2.89× |
| `A1` (Stoichiometric random) | 9 | **19.13** [18.56–19.77] | `-25.6%` | **28.29** [27.98–29.00] | `-29.2%` | 0.559 / 0.26 (8/9) | 1.81× |
| `A2+` (Weak GBs axial) | 6 | **16.15** [15.55–16.45] | `-37.2%` | **24.37** [23.92–25.17] | `-39.0%` | 0.398 / 0.182 (3/6) | 2.23× |

## Paired Sensitivity Knock-Down Ratio (`A1 / C-mean_A1`)
| Sensitivity Axis | `σ_init` ratio | `σ_peak` ratio | `A1 / C-mean` peak (MPa) |
|---|---:|---:|---:|
| Baseline (22.1 GPa, 10.3 µm) | `0.762` | `0.700` | `27.98 / 39.96` |
| W_sep scaled ×0.5 | `0.789` | `0.695` | `20.08 / 28.88` |
| W_sep scaled ×2.0 | `0.780` | `0.699` | `39.30 / 56.23` |
| Modulus E = 27.4 GPa (PBE-D3) | `0.777` | `0.700` | `31.37 / 44.81` |
| Shear strength ratio 0.5 | `0.789` | `0.704` | `21.60 / 30.67` |
| Shear strength ratio 2.0 | `0.791` | `0.710` | `33.21 / 46.75` |
| Alt. stiffness law (E/d) | `0.849` | `0.689` | `25.06 / 36.36` |
| LEFM √2 strength form | `0.780` | `0.699` | `39.30 / 56.23` |
| 2× box size (20.7 µm, 8× vol.) | `0.769` | `0.696` | `27.41 / 39.38` |

> `[표지 12-08 · REQ03B 고침 계획 Q10]` 이 폴더의 req03_trackB_pellet_summary.json 은 같은 54 런의 **후처리 파생 요약** (최상위 칸 13) 이다.  러너가 직접 쓴 원 요약 (칸 8) 은 agy 원자료 묶음 ZIP 의 pellet_54/ 에만 있다 — 이름이 같아 혼동하기 쉽다 (값 차이 아님 · `docs/reviews/req03b_xchk_fix_plan_20261208.md` §4).
