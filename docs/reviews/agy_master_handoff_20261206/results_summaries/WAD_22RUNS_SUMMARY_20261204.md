# W_ad 신규 19-CPU 팩 (22팔: Stage 7B z_p95 보완 4팔 + Stage 8 B1 탐색 18팔) 정밀 집계

- **회수 아카이브**: `<AGY_LOCAL_ROOT>\wad_stage8_b1_ibb_1203\returned\wad_s8b1_7bcomp_results.tar.gz` (`795 MB`, SHA-256 `OK`)
- **회수 일시 / 감사 지위**: 2026-12-04 · **Round 3G 통합 종결(`9a669a1ba`) 이후 추가 회수된 미감사 후속 자료** (전 22팔 `dup=0, nonfinite=0, malformed=0`; Stage 8 `code_git_sha=null`).
- **원칙**: 모든 통계·변화율은 원 JSON 정밀도에서 단일 반올림으로 산출.

## 1. Stage 7B `z_p95` 보완 4팔 (`out_stage7b_comp4/stage7b_p95_comp4_summary.json`)
| Case ID | P_fab (실측 MPa) | Seed | `ngrip` | `σ_max` (MPa) | `G_DEM / G_grip` (mJ/m²) | `A_real` (%) | `ΔF_AR` (%) | `p95 / max (δ/R)` | 파괴·QC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `S7B_plam50_B_s101_p95` | 50.0 (48.661) | 101 | 848 | **0.5490** (`+1.83%` vs 구 `0.5391`) | 23.22 / 59.11 | 4.65 | 1.89 | 0.225 / 0.521 | `intralayer_AgC` · `trunc=F` |
| `S7B_plam100_B_s101_p95` | 100.0 (96.250) | 101 | 775 | **0.5383** (`+6.32%` vs 구 `0.5063`) | 19.90 / 70.49 | 5.72 | 1.07 | 0.311 / 0.690 | `intralayer_AgC` · `trunc=F` |
| `S7B_plam150_B_s202_gentle_p95` | 150.0 (144.897) | 202 | 776 | **0.3599** | 15.32 / 45.78 | 6.76 | 2.26 | 0.372 / 0.784 | `intralayer_AgC` · `trunc=F` |
| `S7B_plam150_B_s303_gentle_p95` | 150.0 (144.634) | 303 | 734 | **0.5371** | 26.57 / 61.10 | 6.47 | 0.13 | 0.366 / 0.913 | `intralayer_AgC` · `trunc=F` |

- **`s101` 동일 `z_p95` 그립 교차검증**: 50 MPa (`+1.83%`)·100 MPa (`+6.32%`)에서 `z_p95` 그립 전환 자체가 피크를 낮추지 않음을 확인.
- **`150 MPa gentle (z_p95)` 3시드 완결 (`s101=0.4097, s202=0.3599, s303=0.5371`)**: 3시드 중앙값 **`0.4097 MPa`** (`[0.3599–0.5371]`), `G_DEM = 21.76`, `G_grip = 57.80 mJ/m²`, `A_real = 6.47%` (`3/3 intralayer_AgC`). `s303` 산포와 완속 제하(`v_p=0.12`)·고중첩(`p95 δ/R = 0.358–0.372`) 교락이 남아 반발 손상 단독 인과는 가설로 유지.

## 2. Stage 8 B1 탐색 18팔 (`out_stage8_b1/stage8_b1_multiseed_pack_summary.json`)
- **Mold 20 MPa `mode2_freez` (4/4 `PASS`)**:
  - 3시드(`v=0.05`) 중앙값 **`τ_max = 0.9415 MPa`** (`[0.9250–0.9526]`, `SD = 0.0139`), **`G_II,excess = 111.64 mJ/m²`** (`[106.60–113.90]`, `SD = 3.74`), `max|σ_zz|/τ_max = 2.75–3.47% < 5%`, `tail_flat_ok = True`.
  - 반속(`s101`, `0.05 → 0.025 m/s`): `τ_max = 0.9250 → 0.9080 MPa` (**`−1.84%`**), `G_II,excess = 113.90 → 114.61 mJ/m²` (**`+0.63%`**), `max|σ_zz|/τ_max = 3.67% < 5%` (**4/4 PASS**).
- **Pouch 1 MPa `mode2_freez` (0/4 `PASS` · `STRUCTURAL_HOLD_FINAL` 일관 재확인)**:
  - 4팔 모두 `max|σ_zz|/τ_max = 7.91–12.87% ≥ 5%` (`s202 v=0.05` `tail_flat_ok=False, trunc=True`), `v=0.05` 3시드 중앙 `τ_max = 0.1908 MPa`, `G_II,excess = 18.09 mJ/m²`.
- **45° 혼합모드 `mix45` (7/8 `PASS`, 1건 `FAIL`)**:
  - `pouch1` **4/4 `PASS`**: `v=0.05` 3시드 중앙 `T_eff = 0.1493 MPa` (`[0.1152–0.1984]`), `G_45 = 6.51 mJ/m²` (`s101 v=0.025`: `ΔT_eff = −3.43%`, `ΔG_45 = +30.01%`).
  - `mold20` **3/4 `PASS`**: `s202=0.6042`, `s303=0.6412`, `s101(v=0.025)=0.5845 MPa` (`G_45 = 90.13–122.76 mJ/m²`); `s101(v=0.05)` 1건 `truncated=True (end_T_eff=0.0210 MPa) → FAIL`.
- **`constz` 진단 대조 (`mold20`, 2/2 `DIAGNOSTIC_CONTROL_ONLY`)**:
  - `σ_comp/τ_max = 181.59% (v=0.05) / 172.35% (v=0.025)`, `τ_max = 2.4046 / 2.3284 MPa`, `G_raw = 1,574.9 / 1,603.8 mJ/m²` — 높이 고정 시 인위적 압축 구속 아티팩트 실증.
