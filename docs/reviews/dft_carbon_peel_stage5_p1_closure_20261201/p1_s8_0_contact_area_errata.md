# Stage 1–5 `[P1-S8-0 · N-P1-1]` 정정(Errata): `jkr_contact_radius_lammps` 넷째 인자 `dR = δ·R*` 수정, Stage 5 원자료 재계산 및 "실접촉 면적 지배 법칙" 문장 철회

- **발견 출처**: Claude 내부 반박 리뷰 (`Stage 8`, `[P1-S8-0]`, 2026-12-01; 재확인 `[N-P1-1]`, 2026-12-02).
- **원인**: LAMMPS `pair_style granular jkr` 의 `jkr_contact_radius_lammps(Reff, Emix, gamma, dR)` 넷째 인자는 `dR = δ · R*` ($\mu\text{m}^2$) 이나, 기존 Stage 1 (`L546`), Stage 2 (`L174`), Stage 3 (`L256`), Stage 7 (`L391`), Stage 8 후처리 (`L240/L520`) 에서 겹침량 `δ` ($\mu\text{m}$) 만 전달했다.
- **물리 결과 영향 범위**:
  - **100% 무영향**: LAMMPS C++ 내부 커널(`GranSubModNormalJKR`)은 자체적으로 `dR = delta * R` 을 사용하므로, **`σ_max`, `G_DEM`, `G_grip`, `break_location`, `n_inter`, 힘-변위 곡선, 3D 궤적, 접촉 덤프는 100% 불변**이다 (새 LAMMPS 런 불필요).
  - **영향 항목 (후처리 면적률만)**: `contact_area_ratio_inter` / `contact_area_ratio_all` 가 약 `8.8–10.5×` 과대 산출되었다.
- **코드 수정 및 알려진 해(Known-Answer) 검증 (`T0`)**:
  - `stage1/2/3/7/8` 전 스크립트에서 `delta * Reff` 로 수정 완료 (`scripts/test_stage8_known_answers.py`).
  - 검증 (`R* = 0.05 µm, E* = 2 GPa, γ = 332 pg/µs²`): 이론 무하중 접촉 반경 `a0 = 22.724 nm` → 수정 전 `a(δ0) = 63.383 nm` (넓이 `7.78×` 과대) → 수정 후 `a(δ0·R*) = 22.724 nm` (**상대오차 `0.00e+00` PASS**).
- **독립 재현용 원자료 동봉**: 본 디렉터리 하위 `p1_s8_0_raw_pairs_zero/` 에 아래 6건의 원본 LAMMPS `pairs_zero.dump` 를 전수 수록했다(`mold_s101_pairs_zero.dump` .. `pouch_s303_pairs_zero.dump`).
  - **출처·라벨 해명**: `Stage 5 _preps` 는 Stage 1 과 동일한 시드(`101/202/303`)·동일 비결합 성형 프로토콜로 재생성한 제하 평형(`0 MPa`) 침대이며, 기존 Stage 1·5 기록과 `abs(fn) > 1e-12` 필터 기준에서 완전히 일치한다. (`mold_s101_pairs_zero.dump` 에는 `fn = 0.0` 인 1쌍 `id 1887–110, dist = 0.195457 µm > r1+r2 = 0.195 µm` 가 원파일 행으로 포함되어 있어 원행 `600`, 유효 접촉 `abs(fn) > 1e-12` 기준 **`599`** 이며 Stage 1·5 기록 `599` 와 정확히 일치한다.)

---

## 1. Stage 1 / Stage 5 (`pairs_zero.dump` 원자료, `abs(fn) > 1e-12`) 계면 실접촉 면적률 정정표

| 전처리 케이스 (Stage 1 = Stage 5 `_preps`) | `n_inter` (`abs(fn)>1e-12`) | 수정 전 `A_real/A_app` (`δ` 오입력, 폐기) | **수정 후 `A_real/A_app` (`δ·R*` 정확값)** | 과대 배수 (`old/new`) | 파우치 `G_DEM / ((A_real/A_app)·W_CC)` *(구 → **신**)* |
|---|---:|---:|---:|---:|---:|
| `mold_s101` | `599` *(원행 600, `fn=0` 1쌍 제외)* | `71.243%` | **`7.026%`** | `10.14×` | — |
| `mold_s202` | `494` | `63.403%` | **`6.040%`** | `10.50×` | — |
| `mold_s303` | `596` | `77.636%` | **`7.411%`** | `10.48×` | — |
| **Mold 평균 (`n = 3`, 표본 SD `ddof=1`)** | **`563.0`** | `70.761%` | **`6.826% ± 0.707%`** | `10.37×` | — |
| **Mold 중앙값 (`n = 3`)** | **`596`** | `71.243%` | **`7.026%`** | `10.14×` | — |
| `pouch_s101` | `37` | `4.217%` | **`0.474%`** | `8.90×` | `1.13×` → **`10.07×`** |
| `pouch_s202` | `25` | `2.817%` | **`0.321%`** | `8.78×` | `0.99×` → **`8.68×`** |
| `pouch_s303` | `29` | `3.198%` | **`0.356%`** | `8.99×` | `1.05×` → **`9.47×`** |
| **Pouch 평균 (`n = 3`, 표본 SD `ddof=1`)** | **`30.3`** | `3.411%` | **`0.384% ± 0.080%`** | `8.89×` | — |
| **Pouch 중앙값 (`n = 3`)** | **`29`** | `3.198%` | **`0.356%`** | `8.99×` | — |

---

## 2. 물리 결론 유지 범위 및 철회 항목 (`[N-P1-1]` 필수 정정)

1. **철회(Retracted) — "파우치 실접촉 면적 지배 법칙 (`G_DEM ≈ (A_real/A_app)·W_CC`)"**:
   - 수정 전 부푼 면적률로 계산한 파우치 `G_DEM / ((A_real/A_app)·W_CC)` 는 `0.99–1.13×` 였으나, 정확한 `δ·R*` 면적률로 재계산하면 **`10.07× (s101)`, `8.68× (s202)`, `9.47× (s303)`** 이다.
   - 즉 파우치 `binder = none` 에서도 순수 열역학 JKR 이탈일(`U_fl`) 몫은 `G_DEM` 의 약 **`4–6%`** 에 불과하며, 나머지 약 **`94–96%`** 는 국소 재배열·마찰·기하 맞물림 등 미분해 소산(`unattributed_residual`)이 차지한다.
   - 따라서 기존 `stage1_results.md` (L55–57), `stage3_results.md` (L104), `agy_to_claude/20261130-2320` (L16) 의 **"실접촉 면적 지배 법칙 (`G_DEM ≈ (A_real/A_app)·W_ad`)"** 및 **"면적 스케일링으로 `W_ad ≠ G_DEM` 분리 입증"** 주장은 **공식 철회**한다.
2. **질적 결론 유지 (범위 한정)**:
   - **Mold / Pouch 계면 실접촉 면적 급증 기전**은 질적으로 유지된다 (평균 비 `20.75× → 17.80×`, 중앙값 비 `22.28× → 19.75×`).
   - `σ_max`, `G_DEM`, `G_grip`, `n_inter`, 파단면 전환(`mixed → intralayer_AgC`)은 LAMMPS 내부 물리 커널과 무관하게 100% 불변이다.
3. **원고 반영 권장 문구 (Claude 재확인 가이드 일치)**:
   - 사용 가능: `"Contact-area ratios computed before the 2026-12-02 fix were overestimated 8.8–10.5× by a post-processing argument error (δ passed instead of δ·R*); peak stress, G_DEM, break location and trajectories are unaffected."`
   - 사용 금지: `"real-contact-area law (G_DEM ≈ (A_real/A_app)·W_ad)"`, `"W_ad ≠ G_DEM separation proven by area scaling"`.

---

## 3. 구(부푼) 면적률 값이 원파일에 남아 있는 범위 (전수 목록)

아래 기존 원자료 CSV·JSON 파일은 재실행 없이 보존되어 있으므로, 파일 내 `contact_area_ratio_*` 열은 **약 `8.8–10.5×` 과대 산출된 구(폐기) 값**이며 본 정정표가 대체(superseded)한다:
- `Stage 1–5` 요약 CSV (`peel_summary.csv`, `peel_summary_all_30runs.csv`) 및 결합제(`binder = bonds`)·방식 A(`Mode A`, 구 `'162.0%'`)·`4×4` 런의 `contact_area_ratio_*` 열.
- `Stage 1–5` 전 `46`개 `peel_curve_*.csv` 의 단계별 접촉면적 열.
- Stage 1–4 결과 문서(`stage1_results.md`, `stage2_results.md`, `stage3_results.md`, `stage4_results.md`) 및 `agy_to_claude` 쪽지 2편(`20261130-2320`, `20261201-0350`)의 구 면적률 인용에는 `[P1-S8-0 / N-P1-1 정정]` 표지를 모두 부착 완료했다.
- **Stage 6 (`380461`) · Stage 7 (`379660`) 후속 정정 연결 (`NSQ-DOC-01 · WAD17-04`)**: 두 원격 반환 자료의 `summary.json` · `peel_summary.csv` · `peel_curve_*.csv` 내 `contact_area_ratio_*` 열 역시 구 `δ`-단독 면적식 코드 산출임이 확인되어 **폐기**한다(역사적 원격 코드 배치 시점 자체는 `[미확인]`). Stage 7 은 원 접촉 덤프가 보존된 `step0` (`8.85–12.84×`) · `peak_comp` (`12.46–22.05×`) 두 시점에 대해 `docs/reviews/dft_carbon_peel_stage7_physics_20261201/stage7_dR_exact_recomp.json`, `stage7_A1_A3_postproc.json`, `stage7_results.md` (L6) 에서 `dR = δ·R*` 정확 복원을 완료했고, Stage 6 은 원 접촉 덤프 미저장으로 구 면적 열 폐기 및 Stage 6 자체 정확 실접촉 면적·과대 배수 모두 `[미확인]` 임을 `docs/reviews/dft_carbon_peel_stage6_bonus_20261201/stage6_results.md` 에 명시한다.
