# 코팅 2D MPM 2단계 사전등록서 — 다입자 SE 클러스터(`N_SE = 7`) 곡면 AM(`6:1`) 끼임-전단 피복 (`S` vs `F`)

2026-12-02 · `[코팅 DEM S1-A → 다입자 탄소성 MPM 연결]` · **`DEVELOPMENT_DATA_ONLY`** · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · **결과 0 건 · 본 계산 0 건 · 1저자 승인 (`2026-12-02`)**

- **선행 정본**:
  - `docs/reviews/coating_dem_s1a_results_20261202.md` (`S1-A` 에서 `f_se_cluster = 36.7–40.7%` 로 연질 SE 의 상당수가 응집 클러스터 상태로 존재)
  - `docs/reviews/coating_mpm_impact_pilot_20261202/results.md` (`[SEQ-14]` 단일 SE 원판 `3:1` 파일럿: `35%` 끼임 + `60%` 마찰 전단에서 `AR = 1.66–1.70`, `θ_cov,end = 31–32°`)
  - `docs/reviews/suyoung_next_registrations_20261125/driver/driver.py` (바이트 핀 원천 7종 — **단 1바이트도 수정 금지**, 핀 고정 `3a` J2 소성 SE 및 `GapProjector` 읽기 전용 호출)

---

## 0. 핵심 질문 (단일장 `S` vs 입자별 다중장 `F`)
- `S1-A` 에서 관측된 응집 `SE` 클러스터(`N_SE = 7` 원판)가 곡면 강체 `AM` (`R_AM / R_SE = 6 : 1`) 위에서 끼임(`δ = 0.40 H_clust`) + 마찰 전단(`s = 1.2 D_SE`, `µ = 0.5`)을 받을 때:
  1. **단일 SE 속도장(`S`)** 은 클러스터 내부 `SE–SE` 를 영구 용접해 한 덩어리로 움직이게 만드는가?
  2. **입자별 다중장(`F`, 핀 고정 `GapProjector`, `µ = 0.5`)** 은 클러스터 해쇄·상대 미끄럼·소성 평탄화를 허용하여 **해제 후 잔류 곡면 피복호(`θ_cov,end`) · AM 접촉 SE 입자 수(`n_se_touch_end`) · 전체 클러스터 퍼짐 폭(`W_spread / D_SE`)** 을 얼마나 바꾸는가?

---

## 1. 실행 매트릭스 (`4` 팔, `grid = 200` = `12` 칸/`D_SE`, `R_SE = 0.03`, `R_AM = 0.18 = 6 R_SE`, `µ = 0.5`)

| 팔 ID | SE–SE 접촉 | 끼임 `δ / H_clust` | 전단 `s / D_SE` | `µ` | 격자 (`칸/D_SE`) |
|---|---|---:|---:|---:|---:|
| `CLUST7_S_NORM_MU05` | 단일장 `S` | `0.40` | `0.00` | `0.5` | `12` |
| `CLUST7_S_SHEAR_MU05` | 단일장 `S` | `0.40` | `1.20` | `0.5` | `12` |
| `CLUST7_F_NORM_MU05` | 다중장 `F` (`GapProjector`) | `0.40` | `0.00` | `0.5` | `12` |
| `CLUST7_F_SHEAR_MU05` | 다중장 `F` (`GapProjector`) | `0.40` | `1.20` | `0.5` | `12` |

- **사전등록 관측량 (블레이드 일방향 해제 후 잔류 상태 기준)**:
  - `theta_cov_peak_deg`, **`theta_cov_final_deg`** (곡면 AM `R_AM + 1.5/grid` 이내 SE 물질점 방위각 폭, deg)
  - **`n_se_touch_final`** (해제 후 AM 표면에 닿아 있는 개별 SE 원판 수, 최대 `7`)
  - **`cluster_ar_final`** (전체 7개 SE 점군 PCA 종횡비) 및 **`mean_grain_ar_final`** (개별 SE 원판 평균 영구 종횡비)
  - **`peak_p_blade_over_sy`** (최대 끼임 응력) 및 **`min_blade_n_over_sy ≥ 0.0`, `min_am_n_over_sy ≥ 0.0`** (무인장 일방향 해제 검증)
  - 전 4팔 `COMPLETE`, `dup_steps = 0`, 비유한값 `0`, 원시 `trace.csv` SHA-256 영수증 완비.
