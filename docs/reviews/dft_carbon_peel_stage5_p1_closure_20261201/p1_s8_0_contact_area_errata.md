# Stage 1–5 `[P1-S8-0]` 정정(Errata): `jkr_contact_radius_lammps` 넷째 인자 `dR = δ·R*` 수정 및 Stage 5 실접촉 면적률 재계산

- **발견 출처**: Claude 내부 반박 리뷰 (`Stage 8`, `[P1-S8-0]`, 2026-12-01).
- **원인**: LAMMPS `pair_style granular jkr` 의 `jkr_contact_radius_lammps(Reff, Emix, gamma, dR)` 넷째 인자는 `dR = δ · R*` ($\mu\text{m}^2$) 이나, 기존 Stage 1 (`L546`), Stage 2 (`L174`), Stage 3 (`L256`), Stage 7 (`L391`), Stage 8 후처리 (`L240/L520`) 에서 겹침량 `δ` ($\mu\text{m}$) 만 전달했다.
- **물리 결과 영향 범위**:
  - **100% 무영향**: LAMMPS C++ 내부 커널(`GranSubModNormalJKR`)은 자체적으로 `dR = delta * R` 을 사용하므로, **`σ_max`, `G_DEM`, `G_grip`, `break_location`, `n_inter`, 힘-변위 곡선, 3D 궤적, 접촉 덤프는 100% 불변**이다 (새 LAMMPS 런 불필요).
  - **영향 항목 (후처리 면적률만)**: `contact_area_ratio_inter` / `contact_area_ratio_all` 가 약 `8.8–10.5×` 과대 산출되었다.
- **코드 수정 및 알려진 해(Known-Answer) 검증 (`T0`)**:
  - `stage1/2/3/7/8` 전 스크립트에서 `delta * Reff` 로 수정 완료.
  - 검증 (`R* = 0.05 µm, E* = 2 GPa, γ = 332 pg/µs²`): 이론 무하중 접촉 반경 `a0 = 22.724 nm` → 수정 전 `a(δ0) = 63.383 nm` (넓이 `7.78×` 과대) → 수정 후 `a(δ0·R*) = 22.724 nm` (**상대오차 `0.00e+00` PASS**).

## Stage 5 (`pairs_zero.dump` 원자료 기반) 계면 실접촉 면적률 정정표 (새 런 0건)

| 전처리 케이스 (`Stage 5 _preps`) | `n_inter` (불변) | 수정 전 `contact_area_ratio_inter` (`δ` 오입력, 폐기) | **수정 후 `contact_area_ratio_inter` (`δ·R*` 정확값)** | 과대 배수 (`old/new`) |
|---|---:|---:|---:|---:|
| `mold_s101` | `600` | `71.243%` | **`7.031%`** | `10.13×` |
| `mold_s202` | `494` | `63.403%` | **`6.040%`** | `10.50×` |
| `mold_s303` | `596` | `77.636%` | **`7.411%`** | `10.48×` |
| **Mold 평균 (`n = 3`)** | **`563.3`** | `70.76%` | **`6.827% ± 0.704%`** | `10.36×` |
| `pouch_s101` | `37` | `4.217%` | **`0.474%`** | `8.90×` |
| `pouch_s202` | `25` | `2.817%` | **`0.321%`** | `8.78×` |
| `pouch_s303` | `29` | `3.198%` | **`0.356%`** | `8.99×` |
| **Pouch 평균 (`n = 3`)** | **`30.3`** | `3.41%` | **`0.384% ± 0.080%`** | `8.89×` |

- **물리적 결론 유지**: 수정 후에도 **Mold / Pouch 계면 실접촉 면적 비는 `6.827% / 0.384% = 17.8×`** 로, 압착에 의한 계면 실접촉 면적 급증 기전은 그대로 유지된다. 기존 Stage 1–5 요약 CSV 내 `contact_area_ratio_*` 열은 본 정정표로 대체(superseded)한다.
- **Stage 7 (`379660`) 반영 계획**: 원격 클러스터 실행 완료 후 `contacts/pairs_peak_comp_*.dump` 원자료에서 수정된 `delta * r_eff` 로 `area_ratio_inter_peak` 를 직접 재계산하여 반입한다.
