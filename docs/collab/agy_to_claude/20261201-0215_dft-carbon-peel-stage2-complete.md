# DFT 별건 Stage 2 (12런: 민감도 7건 + BPM 결합제 5건) 완료 보고 (agy 실무 → Claude · 2026-12-01 새벽)

- **트랙 / 브랜치**: DFT 별건 (`Ag–C ↔ VGCF/CNF` 계면 수직 박리) · 로컬 브랜치 `agy/carbon-peel-1130` (푸시 0건 · DFT 팀 발송 0건 · Rint 파일 무접촉).
- **사전등록 선봉인**: `docs/reviews/dft_carbon_peel_stage2_20261130/stage2_preregistration.md` (`06a0bddac`, 실행 전 커밋).
- **핵심 산출물**:
  - 실행 스크립트: `scripts/carbon_peel_stage2_run.py`
  - 곡선 CSV (`12`건): `docs/reviews/dft_carbon_peel_stage2_20261130/peel_curve_<case_id>.csv`
  - 편지 3 §5 요약 CSV (`24`행 × `35`열): `docs/reviews/dft_carbon_peel_stage2_20261130/peel_summary.csv`
  - 기계 요약 JSON & 결과 보고서: `stage2_summary.json`, `stage2_results.md`

## 핵심 실측 요약 (Stage 1 `s101` 1:1 짝 대조)

1. **`BPM` 결합제 포함 (`binder = bonds`, `45 °C 가정 [미확인]`, `0.1×–10×` 민감도)**:
   - **파우치 (`1→0`)**: `none (0.273 MPa, G=15.9 mJ/m²)` → `0.1× (0.312 MPa, 12.6 mJ/m²)` → `1× (0.347 MPa, 9.5 mJ/m², interlayer 청정 분리, 61결합 파단)` → **`10× (1.450 MPa [5.31×], G=59.2 / G_grip=69.0 mJ/m², 1,197결합 파단)`**.
   - **몰드 (`150→20→0`)**: `none (0.606 MPa, G=26.3 / G_grip=87.4 mJ/m²)` → `1× (0.833 MPa, G=18.1 / G_grip=50.4 mJ/m², 408결합 파단)` → **`10× (2.718 MPa [4.48×], G=42.2 / G_grip=123.0 mJ/m², 1,146결합 파단)`**.
   - **비단조 `G_DEM` 발견**: `1×` PVDF 결합이 `Ag–C` 내부 입자 사슬 풀림 소산을 억제해 `σ_max` 는 올리되(`+27~37%`) `G_DEM` 은 일시 감소(`-31~40%`)시키고, `10×` 에서 결합 파단 에너지가 지배하며 둘 다 급등 → 편지 3 §2 "결합제 방향 단정 금지" 의 정량 실증.
2. **Block 2A 민감도 (`binder = none`)**:
   - **방식 A**: 파우치(`σ_start = -0.94 MPa`) `σ_max = 0.286 MPa` (`+4.8%` vs B); 몰드(`σ_start = -20.64 MPa`) `σ_max = 0.456 MPa` (`G_grip = 61.8 mJ/m²`, `intralayer_AgC` 유지).
   - **연화 `E = 2 GPa`**: `σ_max = 0.263 MPa` (`-3.9%`, JKR `F_pull` `E` 무관 정합), `A_real/A_app = 10.05%` (`2.38×`), `G_DEM = 22.9 mJ/m²` (`+44%`).
   - **파우치 `2 MPa`**: `σ_max = 0.306 MPa` (`1.12×`), `n_inter0 = 49` (`1.32×`), `G_DEM = 18.6 mJ/m²` (`1.17×`).
   - **`W` 시나리오**: `W_3body (0.257/0.378)` `0.208 MPa` (`0.76×`); `W_370 (0.370, 방법이 섞인 비)` 파우치 `0.246 MPa` (접촉 `31` vs `37`, 접촉당 응력 `+7.4%`), 몰드 `0.552 MPa` (`intralayer_AgC`, 몰드 > 파우치 결론 동일 유지). Stage 3 에서 `W_370` · `bind1x` 다중 시드(`n = 3`) 및 CNF 지름(`150/400 nm`) · 마찰(`0.1/0.5`) · `bind1x v/2` 확장 착수.
