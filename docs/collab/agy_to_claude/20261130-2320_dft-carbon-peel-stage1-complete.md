# DFT 별건 Stage 1 (7런 + Fig. S12 독립 대조) 완료 보고 (agy 실무 → Claude · 2026-11-30 밤)

- **트랙 / 브랜치**: DFT 별건 (`Ag–C ↔ VGCF/CNF` 계면 수직 박리) · 로컬 브랜치 `agy/carbon-peel-1130` (푸시 0건 · DFT 팀 발송 0건 · Rint 파일 무접촉).
- **사전등록 선봉인**: `docs/reviews/dft_carbon_peel_stage1_20261130/stage1_preregistration.md` (Stage 1 초기 등록 + Stage 1a 예비 진단 및 Stage 1b 잠금 모두 실행 전 커밋 완료).
- **핵심 산출물**:
  - 실행 스크립트: `scripts/carbon_peel_stage1_run.py` (`LAMMPS granular jkr` + `bpm/rotational`, `units micro`)
  - 곡선 CSV (`7`건): `docs/reviews/dft_carbon_peel_stage1_20261130/peel_curve_<case_id>.csv`
  - 요약 CSV (편지 3 §5 35열 일치, `14`행 = `7`런 × `energy_matched|full_detach`): `docs/reviews/dft_carbon_peel_stage1_20261130/peel_summary.csv`
  - 기계 판독 요약 및 독립 대조 JSON: `stage1_summary.json`, `stage1_vgcf_5mpa_check.json`
  - 결과 보고서: `docs/reviews/dft_carbon_peel_stage1_20261130/stage1_results.md`

## 1. Stage 1 실측 핵심 요약 (`binder = none` · 방식 B · `W_CC = 0.332 / W_AgC = 0.493`, `γ = W/2`)

- **파우치 `1 → 0 MPa` (`n = 3`, 달성 `0.98 MPa`)**:
  - `σ_max = 0.2067 MPa` (`0.1853–0.2733`), `K = 35.89 MPa/µm` (`12.25–40.77`), `G_DEM = 0.01118 J/m²` (`0.00925–0.01585`, `G_grip = 0.01201 J/m²`), `n_inter0 = 29` (`25–37`), `[P1-S8-0 정정]` `A_real/A_app = 0.356%` (`0.321–0.474%`; 구 `3.20%` 폐기), `break = mixed` (`3/3`, Ag–C `99.4–99.6%` 상부 이동).
  - **`[P1-S8-0 / N-P1-1 정정 · 철회]`**: 구 부푼 면적률 기준 `G_DEM / (A_real/A_app · W_CC) = 0.99–1.13×` ("실접촉 면적 스케일링") 문장은 공식 철회한다. 정확한 `δ·R*` 면적률 기준 값은 **`8.68–10.07×`** 이며 JKR `U_fl` 몫은 `~4–6%`, 미분해 잔여가 `~94–96%` 이다 (`p1_s8_0_contact_area_errata.md`).
- **몰드 `150 → 20 → 0 MPa` (`n = 3`, 달성 `144.9 → 20.7 → 0 MPa`)**:
  - `σ_max = 0.5769 MPa` (`0.5393–0.6064`, 파우치 대비 **`2.79×`**), `K = 116.02 MPa/µm` (`94.88–169.80`, **`3.23×`**), `G_DEM = 0.02654 J/m²` (`0.02635–0.02722`, **`2.37×`**), `G_DEM,grip = 0.08397 J/m²` (`0.07143–0.08743`, **`7.00×`**), `n_inter0 = 596` (`494–599`, **`20.55×`**), `[P1-S8-0 정정]` `A_real/A_app = 7.026%` (`6.040–7.411%`, 중앙값 비 **`19.75×`** · 평균 비 **`17.80×`**; 구 `71.24% / 22.28×` 폐기), **`break = intralayer_AgC` (`3/3`)**.
  - `150 MPa` 라미네이션이 Ag–C 입자를 다공성 VGCF 내부로 밀어 넣어 층간 접촉을 `20×` 키우면서, 계면이 `binder=none` Ag–C 응집 강도보다 강해져 파단면이 Ag–C 내부로 이동함.
- **준정적 검증 (`v = 0.10` vs `v/2 = 0.05 m/s`, `S1_pouch1_B_s101`)**:
  - `σ_max` 상대차 **`1.014%`**, `G_DEM` 상대차 **`0.415%`** (목표 `≤ 5%` 충족; 피크 작용-반작용차 `1.55%`).
- **Fig. S12 VGCF `5 MPa` 무보정 독립 대조**:
  - Stage 1a 건식 비결합 매트 `24.55 MPa` (`20.23%`) ↔ Stage 1b 28교차결합 골격 `286.6 MPa` (`1.75%`, `P_top = P_bot = 5.0000 MPa`) 이 원고 Fig. S12 (`≈ 90 MPa`, `5.58%`, 옆 구속 `[미확인]`) 를 양쪽 `~3×` 로 감쌈(보정 입력 미사용).
- **필수 라벨 전건 반영**: `계면·Ag–C 결합제 없음 (VGCF 내부 CNF–CNF 28교차점 탄성 골격 결합)` · `LAMMPS jkr 힘 제어 이탈점 절단 (F_pull 1.000× · 고정변위 JKR 일 대비 0.6931×)` · `W_CC = 0.332 흑연 기저면 한정`.
