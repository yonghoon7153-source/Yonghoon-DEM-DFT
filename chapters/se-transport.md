# 이온 수송 기구와 확산 해석

전해질 · 계면 · 장 `se-transport` · 논문 28편 · 읽기 카드 28편

> Li 이동 경로와 협동 운동, 그리고 MD에서 확산계수와 전도도를 믿을 수 있게 구하는 방법.

## 장 서문 — Li 전도는 전체 홉 수보다 경로의 연결과 이온 상관에 달려 있다

*읽기 카드 28편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-28*

여기 모인 논문들은 Li가 어떤 길로 멀리 가는지, 그리고 MD에서 얻은 확산계수와 전도도를 어디까지 믿을 수 있는지를 묻는다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`); Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

아지로다이트에서는 케이지 사이 이동이 병목이고 4a·4c 자리의 음이온 무질서가 그 문턱을 낮춘다는 쪽으로 계산이 모였지만, Poletayev et al. 2026은 케이지 사이 도약이 속도를 정한다는 데 반대했다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`); Poletayev et al. 2026 (`poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md`)]

음이온 회전의 몫, Nernst–Einstein 식이 빗나가는 방향, 확산계수의 오차를 내는 방식에서는 답이 갈린다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`); McCluskey et al. 2025 (`mccluskey2025_accurate_diffusion_coefficients_uncertainties`)]

### 장거리 확산의 병목

아지로다이트에서 장거리 확산의 병목이 황 이온 둘레의 케이지 사이를 건너는 이동이라는 답은 방법을 달리해도 거듭 나왔다. Rao · Adams 2011은 결합원자가(BV) 분석으로 Li₆PS₅Cl의 케이지 간 연결을 0.35 eV의 율속 장벽으로 꼽았다. Li et al. 2025는 S와 Cl이 섞이지 않은 질서 Li₆PS₅Cl의 MD에서 케이지 사이 이동에 더 넓은 통로나 더 높은 온도가 필요하다고 보았다. Liang et al. 2025의 준층상 모델도 같은 이동을 율속으로 보았으나, 검토 측은 0.12 eV라는 낮은 장벽을 다른 장벽과 직접 비교하면 위험하다고 본다. 가장 넘기 어려운 연결이 전체를 정한다는 그림은 Dyre 2004의 침투(percolation) 경로 병목과 de Klerk et al. 2018이 β-Li₃PS₄에서 찾은 면간 8d–8d 점프에도 나온다. 그러나 Poletayev et al. 2026의 Li₆PS₅Cl MD에서는 도약이 케이지 안이냐 사이냐보다 S와 Cl 가운데 무엇을 도느냐에 더 크게 갈렸고, 원문은 이 결과가 케이지 사이 도약이 속도를 정한다는 통설과 맞지 않는다고 적었다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Li et al. 2025 (`li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`); Dyre 2004 (`dyre2004_hopping_models_ion_conduction_noncrystals`); de Klerk et al. 2018 (`deklerk2018_diffusion_analysis_md_beta_li3ps4`); Poletayev et al. 2026 (`poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md`)]

장거리 확산을 여는 요인은 계마다 다르게 지목됐다. Li₆PS₅X에서는 S와 할로겐이 4a·4c 자리에 섞여 앉는 무질서가 꼽히고, Morgan 2021은 이를 필요조건으로 적었다. Ou et al. 2024의 계산에서도 Li₆PS₅Cl의 활성화 에너지는 질서 벌크 384 meV, 50 % 무질서 벌크 216 meV로 무질서한 쪽이 낮았다. 반면 Jeon et al. 2026의 Li₆₊ₓAs₁₋ₓSiₓS₅I는 음이온이 정렬된 계인데도 Si 치환으로 전도도가 올랐고, 원문은 전자가 많아진 S가 케이지 간 점프를 늘린다고 설명했다. 아지로다이트 밖에서는 운반이온 쪽에서 답을 찾아, Panahian Jand et al. 2017은 Li₂S의 틈새 Li 증가를, Ishikawa et al. 2025는 운반이온 자리가 침투망을 이루는 농도를 들었다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Panahian Jand et al. 2017 (`panahianjand2017_li2s_superionic_phase_transition_defect_thermo_aimd`); Ishikawa et al. 2025 (`ishikawa2025_site_percolation_cooperative_ion_conduction`)]

### 홉과 협동, 회전의 몫

홉이 잦거나 Li끼리 함께 움직인다고 해서 멀리 가는 것은 아니다. Yoo et al. 2026의 Cl 치환 Li₇P₃S₁₁에서는 틈새 Li 모델의 홉이 771회로 빈자리 모델의 711회보다 많았지만 확산은 더 느렸고, 원문은 짧은 왕복을 이유로 들었다. Gao et al. 2027이 같은 부피로 늘린 Li₆PS₅Cl에서도 교환 횟수는 비슷했으나, 직전 영역으로 덜 돌아간 ac면 인장의 확산계수가 ab면의 1.364배였다. Jeon et al. 2026의 아지로다이트에서는 총 점프 수가 거의 같은데도 케이지를 넘는 점프의 몫이 커지면서 전도도가 올랐다. Morgan 2021의 정렬계에는 협동 운동이 있었지만, 무질서계와 달리 그 끈이 짧게 닫혀 있고 확산은 나타나지 않았다. Poletayev et al. 2026도 닫힌 끈은 먼 거리 전도에 쓸모가 없다고 보았고, 353 K 아래에서 확산의 활성화 에너지가 커진 까닭을 느려진 도약이 아니라 서로 지워지는 도약에서 찾았다. [근거: Yoo et al. 2026 (`yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics`); Gao et al. 2027 (`gao2027_mechanical_strain_li_transport_lpscl_aimd_bif`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Poletayev et al. 2026 (`poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md`)]

다면체 회전이 Li를 끄는 원인인지 Li 이동에 따르는 반응인지는 답이 나뉘고, 내놓은 증거도 다르다. Fang · Jena 2022는 SH⁻나 BH₄⁻를 넣은 아지로다이트의 시계열에서 회전이 Li 변위의 도중이나 뒤에 나타난다며 회전을 반응으로 읽었다. 회전을 막아 본 Shin et al. 2026에서는 BH₄⁻ 치환 모델의 500 K Li⁺ 확산계수가 2.0 – 3.0배 줄었고, 원문은 회전이 도약과 맞물린다고 보았다. Kim et al. 2024에서도 PS₄를 고정하면 확산이 줄었지만, 무질서 배열이 질서 배열보다 빠른 순서는 그대로여서 원문은 순위를 배열이 정한다고 보았다. Ko et al. 2025는 LGPS(Li₁₀GeP₂S₁₂)의 Ge를 C나 Pb로 바꿀 때 회전각과 삼중 도약 비율이 함께 커진 것을 패들휠 기구로 해석했으나, 검토 측은 회전만 억제한 대조군이 없다고 지적한다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Ko et al. 2025 (`ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd`)]

### NE 식이 빗나가는 방향

이온 사이의 상관을 버린 Nernst–Einstein(NE) 식이 전도도를 낮게 잡는지 높게 잡는지는 계에 따라 반대였다. Marcolongo · Marzari는 LGPS에서 tracer 확산계수를 전하 확산계수로 나눈 Haven 비를 등방 평균 0.42로 얻어, NE 식이 전도도를 과소평가하지만 활성화 에너지는 두 경로가 같다고 적었다. Ishikawa et al. 2025의 무질서 rock-salt 모형에서도 NE 전도도는 실제 전도도보다 약 2 orders 작았다. 반대로 Zaby et al. 2026이 다룬 이온액체와 LiFSI/DME에서는 교차상관이 음수여서 NE 식이 참 전도도를 1.3–2.1× 과대평가했다. 원문은 계 두 종의 경향을 일반화하지 말라고 적었고, 검토 측은 과대라는 결론을 아지로다이트로 옮길 수 없다고 본다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Ishikawa et al. 2025 (`ishikawa2025_site_percolation_cooperative_ion_conduction`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

아지로다이트에서 보고된 Haven 비는 1의 위아래로 갈린다. Fang · Jena 2022는 Haven 비의 역수를 SH 계 1.3, BH₄ 계 1.5로 적고 Li의 집단성이 약하다고 보았다. Jeon et al. 2026이 한 온도에서 잰 Li₆₊ₓAs₁₋ₓSiₓS₅I의 Haven 비는 치환 전 1.83, 치환 후 0.53–0.77이었다. 검토 측은 두 보고 모두 오차가 없어 근거가 약하다고 본다. Poletayev et al. 2026의 Li₆PS₅Cl에서는 353 K 위에서 1보다 작았고, 상온에서 1을 넘는다는 말은 293 K 점 하나에 기대어 검토 측이 단단하지 않다고 본다. 우리도 σ를 Haven 비 1로 고정한 NE 식으로 내며, Jeon et al. 2026과 캐리어 규약이 같아 그 정의를 우리 궤적에 그대로 옮길 수 있다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Poletayev et al. 2026 (`poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md`)]

### 오차와 적합 창

MSD 직선 적합이 내는 오차를 그대로 쓰면 안 된다는 답은 같지만, 대신 무엇을 쓸지는 갈린다. Pranami · Lamm 2015, Maginn et al. 2019, Zaby et al. 2026은 독립 궤적 여러 개에서 오차를 내라고 했다. Zaby et al. 2026의 집단 전도도에서는 한 궤적을 나눠 얻은 표준오차가 1.33–1.52× 과소였다. McCluskey et al. 2025는 시간점 사이의 공분산을 모형에 넣으면 확산계수의 오차막대를 복제 없이 얻는다고 적었지만, 검토 측은 느리고 케이지에 갇힌 계에서는 확인되지 않았다고 본다. He et al. 2018은 적합의 R² 대신 유효 홉 수 N_eff로 AIMD의 오차를 매겼고, N_eff 50이면 상대표준편차가 52 %다. [근거: Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`); Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); McCluskey et al. 2025 (`mccluskey2025_accurate_diffusion_coefficients_uncertainties`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`)]

MSD의 어느 구간을 적합할지는 논문마다 규칙이 다르다. Maginn et al. 2019는 구간을 정하는 객관적 방법을 모른다며, 고른 방법과 그 선택이 D를 얼마나 바꾸는지 보고하라고 요구했다. He et al. 2018은 MSD가 0.5a²(a는 이웃 자리 간 평균 거리)를 넘는 시각부터 0.7 t_tot 안쪽까지로 잘랐다. Zaby et al. 2026은 로그 기울기가 1에 가까운 구간을 자동으로 잡았고, 후반부만 고정해 적합하면 집단 전도도가 최대 2.8× 낮아진다고 보고했다. 우리 도핑 σ 경로도 후반 절반을 적합해 과소라는 방향은 같지만, 2.8×는 집단 MSD에서 나온 값이라 그대로 가져올 수 없다. [근거: Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

### 입계와 실측의 간격

입계가 확산을 돕는지 막는지는 재료와 결정립 안의 음이온 배열에 따라 뒤집힌다. Ou et al. 2024의 세 입계는 질서 Li₆PS₅Cl 벌크보다 빠르고 무질서 벌크보다 느렸고, Ou et al. 2026이 구한 입계와 벌크의 확산계수 비도 질서 상태 8.79, 무질서 상태 0.44였다. Kim et al. 2024의 Σ5 입계에서는 Li가 쌓이며 확산이 벌크보다 느려졌지만, 검토 측은 입계 모델이 하나뿐이고 축적이 수렴하지 않았다고 지적한다. Na 전해질을 계산한 Dawson et al. 2019에서는 다결정의 전도도가 산화물 Na₃PO₄에서 줄고 황화물 Na₃PS₄에서는 줄지 않았다. 입계가 느려도 결정립이 커지면 그 몫은 작아져, Ou et al. 2026의 무질서 다결정은 입도 1 µm에서 확산 손실이 0.7 %였다. [근거: Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Dawson et al. 2019 (`dawson2019_grain_boundaries_na3ps4_na3po4_polycrystal_md`)]

계산한 전도도가 실측과 맞는지는 퍼텐셜과 견줄 실험을 무엇으로 고르느냐에 달려 있다. Ohno et al. 2020에서는 같은 배치의 Li₆PS₅Cl도 연구실에 따라 σ₂₅가 0.44–2.98 mS cm⁻¹로 흩어졌다. Kim et al. 2024에서는 같은 스냅샷을 써도 optB88-vdw로 학습한 퍼텐셜만 실험 전도도를 재현했다. Ou et al. 2026의 무질서 Li₆PS₅Cl 환산값 29.47 mS/cm는 준탄성 중성자 산란의 31.01 mS/cm에 가까웠고, 원문은 임피던스 값과 벌어진 까닭을 펠릿의 공극과 전극 접촉에서 찾았다. 검토 측은 Kim et al. 2024의 결정화도 보정이 경험식이고 Ou et al. 2026의 환산 계수가 문헌값에 맞춘 것이라며, 둘을 절대값 예측으로 읽지 않는다. [근거: Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 질서 Li₆PS₅Cl 벌크의 활성화 에너지 | 384 meV | Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`) |
| 50 % 무질서 Li₆PS₅Cl의 활성화 에너지 | 216 meV | Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`) |
| BH₄⁻ 치환계 회전 구속 시 D 감소, 500 K | 2.0 – 3.0배 | Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`) |
| LGPS의 등방 평균 Haven 비 | 0.42 | Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) |
| 이온액체와 LiFSI/DME의 NE 과대평가 배율 | 1.3–2.1× | Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`) |
| AIMD에서 N_eff 50일 때 D의 상대표준편차 | 52 % | He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) |
| 무질서 Li₆PS₅Cl 입계/벌크 D 비, 300 K | 0.44 | Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`) |
| 같은 배치 Li₆PS₅Cl의 실측 σ₂₅ 범위 | 0.44–2.98 mS cm⁻¹ | Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`) |

### 아직 열린 문제

- 클러스터 음이온의 회전이 전도도 향상의 주 원인인지 가려지지 않았다. 검토 측은 Fang · Jena 2022의 부정에는 상호상관 함수나 통계 검정이 없고, Shin et al. 2026의 주장에는 기여도 분해가 없다고 본다. PS₄를 두고도 Kim et al. 2024는 회전과 진동이 확산을 키운다고 적었고, Shin et al. 2026은 PS₄³⁻가 회전하지 않는다고 적었다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`)]
- 무질서 배열을 바꿨을 때 확산이 얼마나 흔들리는지 아직 알 수 없다. Morgan 2021과 Ou et al. 2024는 무질서 수준마다 배열을 하나만 썼고, Gao et al. 2027의 인장면 차이도 배열 하나에서 나왔다. Kim et al. 2024는 여섯 배열을 나눠 계산했지만, 검토 측은 이를 합치는 가중 방식의 통계 근거가 약하다고 본다. 확산이 가장 빠른 무질서 비율도 검토 측은 Ou et al. 2024의 비교만으로 정할 수 없다고 본다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`); Gao et al. 2027 (`gao2027_mechanical_strain_li_transport_lpscl_aimd_bif`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`)]
- 아지로다이트에서 NE 전도도를 얼마나 고쳐야 하는지 정해지지 않았다. 검토 측은 LGPS에서 얻은 Haven 비의 크기를 다른 계로 옮길 수 없다고 보고, Jeon et al. 2026의 값은 온도 한 점과 단일 궤적에서 나왔다고 지적한다. 여러 모델과 초기 속도를 쓴 Lynch 2026의 산화물 계산에서도 개별 모델의 Haven 비는 0.53 ~ 1.03으로 퍼졌고, Poletayev et al. 2026의 Li₆PS₅Cl에서는 데울수록 내려갔다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`); Poletayev et al. 2026 (`poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md`)]
- 상온 전도도를 어느 온도의 계산에서 끌어낼지 답이 엇갈린다. Lynch 2026은 상관을 넣은 전도도가 고온에서 수렴하지 않는다며 더 낮은 온도를 권했지만, 검토 측은 저온에서 모델 간 산포가 커진 것을 홉 통계를 잃은 결과로 읽는다. He et al. 2018도 AIMD 확산계수에서 같은 오차를 얻으려면 장벽이 높은 계일수록 더 높은 온도가 필요하다고 적었다. 외삽하는 직선도 온도 구간을 타서, Li et al. 2025의 질서 Li₆PS₅Cl은 겉보기 활성화 에너지가 800–1200 K에서 0.49 eV, 500–700 K에서 0.65 eV였다. 상온 쪽에서 기울기가 꺾이는 것은 검토 측이 다시 맞춘 Huang et al. 2022의 n-Li₂SiS₃ 실측에서도, Poletayev et al. 2026의 Li₆PS₅Cl 계산에서도 나타났다. [근거: D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`); Li et al. 2025 (`li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd`); Huang et al. 2022 (`huang2022_li2sis3_anomalous_conductivity_bvse`); Poletayev et al. 2026 (`poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md`)]

### 먼저 읽을 논문

1. Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`) — 합성과 임피던스 측정, 경로 분석이 한 편에 있어 할로겐별 실측 전도도와 케이지 간 병목을 함께 익힐 수 있다.
2. Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`) — 음이온 무질서가 어떤 자리 사이 경로를 잇고 끊는지를 전이행렬로 보여, 병목과 협동 운동을 다룬 다른 논문을 읽는 바탕이 된다.
3. He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) — 고체전해질 AIMD의 적합 창과 홉 수에 따른 오차를 함께 다뤄, 다른 논문의 D와 활성화 에너지를 어디까지 믿을지 가늠하게 한다.
4. Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) — tracer 확산계수와 전하 확산계수의 차이를 식과 LGPS 수치로 함께 보여, Haven 비가 나오는 논문들의 용어를 잡아 준다.
5. Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`) — 음이온 배열, 입계, 입도, 실측과의 격차를 한 계산 안에서 이어, 앞의 물음들이 다결정 값에서 어떻게 만나는지 보여 준다.

## 이 장의 논문 (28편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `marcolongo_ionic_correlations_failure_nernst_einstein` | Marcolongo · Marzari | Ionic correlations and failure of Nernst-Einstein relation in solid-state electrolytes | LGPS에서 Li끼리의 속도 상관으로 D_σ가 D_tr보다 커서 tracer 기반 NE 식은 σ를 과소평가하지만 Ea는 두 경로가 같다. |
| `dyre2004_hopping_models_ion_conduction_noncrystals` | Dyre 2004 | Hopping models for ion conduction in noncrystals | 장벽만 무질서한 random barrier model 하나로 무질서 고체 이온 전도의 네 가지 보편 사실이 percolation에서 함께 설명된다. |
| `rao2011_argyrodite_se_studies_bvse` | Rao · Adams 2011 | Studies of lithium argyrodite solid electrolytes for all‐solid‐state batteries | 짧은 밀링과 어닐로 만든 Li₆PS₅Cl, Li₆PS₅Br은 10⁻³ S/cm급이고 I만 3–4 자릿수 낮으며, dc 전도는 cage 간 hop이 율속한다. |
| `pranami2015_estimating_error_diffusion_coefficients_md` | Pranami · Lamm 2015 | Estimating Error in Diffusion Coefficients Derived from Molecular Dynamics Simulations | MSD 직선 적합이 주는 오차는 무효이고, D의 오차는 여러 독립 시뮬레이션의 D 표본에서 t-신뢰구간으로 낸다. |
| `panahianjand2017_li2s_superionic_phase_transition_defect_thermo_aimd` | Panahian Jand et al. 2017 | Theoretical study of superionic phase transition in Li2S | 원문은 벌크 Li₂S의 초이온 전이를 확산 속도의 급증보다 틈새 자리를 거쳐 전하를 나르는 Li의 증가로 설명한다. |
| `deklerk2018_diffusion_analysis_md_beta_li3ps4` | de Klerk et al. 2018 | Analysis of Diffusion in Solid-State Electrolytes through MD Simulations, Improvement of the Li-Ion Conductivity in β-Li3PS4 as an Example | MD 궤적 하나에서 점프별 활성화에너지를 뽑아 β-Li₃PS₄의 율속 점프를 찾았고, Li 공공으로 그 점프를 여는 처방을 냈다. |
| `he2018_statistical_variances_diffusional_aimd` | He et al. 2018 | Statistical variances of diffusional properties from ab initio molecular dynamics simulations | AIMD 확산계수의 상대표준편차는 적합의 R²가 아니라 유효 홉 수 N_eff가 정하며, RSD = 3.43/√N_eff + 0.04로 쓸 수 있다. |
| `dawson2019_grain_boundaries_na3ps4_na3po4_polycrystal_md` | Dawson et al. 2019 | Toward Understanding the Different Influences of Grain Boundaries on Ion Transport in Sulfide and Oxide Solid Electrolytes | 결정립이 몇 nm인 다결정을 계산하면 Na₃PS₄의 Na 전도도는 벌크와 비슷하거나 높고, Na₃PO₄의 전도도는 벌크보다 낮다. |
| `maginn2019_best_practices_transport_selfdiffusivity_viscosity` | Maginn et al. 2019 | Best Practices for Computing Transport Properties 1. Self-Diffusivity and Viscosity from Equilibrium Molecular Dynamics [Article v1.0] | D와 η의 EMD 계산은 표집 설계, 복제 부트스트랩, 적합 구간 선택의 보고를 갖출 때 재현 가능해진다. |
| `ohno2020_interlab_ionic_conductivity_argyrodite` | Ohno et al. 2020 | How Certain Are the Reported Ionic Conductivities of Thiophosphate-Based Solid Electrolytes? An Interlaboratory Study | 한 배치를 여덟 데이터셋이 재자 Li₆PS₅Cl의 σ₂₅는 0.44–2.98 mS cm⁻¹로 흩어졌고 Ea는 훨씬 덜 흩어졌다. |
| `morgan2021_anion_disorder_superionic_mechanism_li6ps5x` | Morgan 2021 | Mechanistic Origin of Superionic Lithium Diffusion in Anion-Disordered Li₆PS₅X Argyrodites | Li₆PS₅X의 빠른 Li 확산은 할로겐 종류가 아니라 4a·4c 자리의 S/X 무질서에서 온다고 원문은 적었다. |
| `fang2022_argyrodite_transport_beyond_paddlewheel` | Fang · Jena 2022 | Argyrodite-type advanced lithium conductors and transport mechanisms beyond paddle-wheel effect | SH⁻·BH₄⁻를 할로겐 자리에 넣은 argyrodite의 고전도는 paddle-wheel이 아니라 Li–Li 릴레이와 클러스터의 반응 이완에서 온다고 원문은 주장한다. |
| `huang2022_li2sis3_anomalous_conductivity_bvse` | Huang et al. 2022 | Anomalously High Ionic Conductivity of Li₂SiS₃ -Type Conductors | 고립 edge-shared 이량체로 된 n-Li₂SiS₃는 298 K에서 2.4 mS/cm로, 사슬형 e 상보다 3자릿수 높다. |
| `kim2024_mtp_argyrodite_disorder_gb` | Kim et al. 2024 | Highly reliable and large-scale simulations of promising argyrodite solid-state electrolytes using a machine-learned moment tensor potential | optB88-vdw로 학습한 MTP가 자리 무질서에 따른 전도도를 재현했고, 입계에서는 Li이 정전기적으로 쌓여 확산이 느려진다. |
| `ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning` | Ou et al. 2024 | Atomistic modeling of bulk and grain boundary diffusion in solid electrolyte Li 6 PS 5 Cl using machine-learning interatomic potentials | Li₆PS₅Cl의 300 K 외삽값에서 리튬은 세 입계 모두에서 질서 벌크보다 빠르게, 50 % 무질서 벌크보다 느리게 확산했다. |
| `ishikawa2025_site_percolation_cooperative_ion_conduction` | Ishikawa et al. 2025 | Cooperative ion conduction enabled by site percolation in random substitutional crystals | 무질서 치환 결정의 장거리 이온전도는 운반이온 자리 침투망 위의 협동 밀어내기가 맡고, 그 문턱은 격자의 site-percolation 임계와 같다. |
| `ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd` | Ko et al. 2025 | Li-ion transport kinetics of Li10GeP2S12 solid electrolyte and its response to isovalent cation substitutions: Density functional theory and machine-learning-assisted molecular dynamics study | 계산에서 Li₁₀GeP₂S₁₂(LGPS)의 Ge를 C나 Pb로 바꾸자 사면체 회전각과 리튬의 삼중 도약 비율, 확산계수가 함께 커졌다. |
| `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` | Li et al. 2025 | Mechanistic insights into temperature effects for ionic conductivity in Li 6 PS 5 Cl | 온도별 격자를 쓰면 고온의 Li 확산계수는 고정 격자 결과와 비슷하지만, 저온에서는 Li가 이웃 케이지로 건너가기 어려워진다. |
| `liang2025_quasilayered_argyrodite_li_migration` | Liang et al. 2025 | Unraveling Lithium‐Ion Migration Mechanisms in Novel Quasi‐Layered Argyrodite Solid Electrolyte for All‐Solid‐State Battery | 4a/4c 음이온 자리 50% 무질서가 만든 준층상 골격에서 약하게 결합한 4c 할라이드가 Li를 놓아주어 층별로 다른 전도가 생긴다. |
| `mccluskey2025_accurate_diffusion_coefficients_uncertainties` | McCluskey et al. 2025 | Accurate Estimation of Diffusion Coefficients and their Uncertainties from Computer Simulation | 자유확산의 해석적 공분산 Σ′과 베이지안 회귀를 쓰면 복제 궤적 없이 GLS급 정밀도의 D*와 오차막대를 얻는다. |
| `jeon2026_concerted_li_motion_argyrodite_assi` | Jeon et al. 2026 | Unraveling the concerted motion of Li ions in argyrodite Li 6+ x As 1− x Si x S₅I solid electrolytes | Si가 폴리음이온 S를 전자 부화시켜 케이지간 협동 점프 빈도를 높이고, 협동의 양상은 조성과 무관하다. |
| `lynch2026_greenkubo_mlip_conductivity_thesis` | D. Cory Lynch 2026 | A Computational Investigation of Solid Electrolyte Materials Using First Principles and Machine Learning Methodologies | Allegro MLIP-MD로 full Green-Kubo 전도도를 구하니 Haven 비가 1보다 작았고, tracer 근사만으로는 부족했다. |
| `ou2026_microstructural_multiscale_fast_ion_transport` | Ou et al. 2026 | Microstructural insights into fast ion transport in solid electrolytes via multiscale modeling | 300 K에서 50 % 무질서 Li₆PS₅Cl의 입계는 벌크보다 느리지만, 치밀한 다결정의 입도가 1 µm이면 확산 손실은 0.7 %다. |
| `poletayev2026_li6ps5cl_supercooled_fluid_correlated_hopping_mlip_md` | Poletayev et al. 2026 | Superionic lithium-ion transport in the argyrodite Li6PS5Cl resembles a supercooled fluid | MD 시뮬레이션에서 Li₆PS₅Cl의 활성화 에너지는 도약의 빈도보다 도약이 되돌아와 지워지는 몫이 온도에 따라 바뀌는 데서 더 많이 온다. |
| `shin2026_bh4_reorientation_li_transport_li6ps5x` | Shin et al. 2026 | Enhancing Li⁺ Ion Transport via Dynamic Coupling With Borohydride Reorientation in Li₆PS₅X Argyrodites | Li₆PS₅X의 4a·4d 자리에 넣은 BH₄⁻의 회전이 Li⁺ 수송에 기여함을 NMR과 AIMD로 보였으나, 주 원인인지는 가려지지 않았다. |
| `yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics` | Yoo et al. 2026 | Resolving conflicting interpretations of ionic conductivity in halogen-doped Li₇P₃S₁₁ solid electrolytes: atomistic insights from Li and polyhedral dynamics | 원문은 Li 빈자리를 따라 이동하는 할로젠이 주변 다면체를 바꾸면서 Li가 확산할 경로를 연다고 해석한다. |
| `zaby2026_reliable_conductivity_estimates_md` | Zaby et al. 2026 | Lessons Learned on Obtaining Reliable Conductivity Estimates From Molecular Dynamics Simulations | 전도도는 집단 물성이다. NE 근사나 단일 궤적 대신 독립 replica 여러 개와 자동 확산영역 검출로 구해야 값과 오차가 맞는다. |
| `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | Gao et al. 2027 | Mechanical strain-regulated lithium-ion transport in argyrodite Li6PS5Cl solid electrolyte: A first-principles study | 무치환 셀에 +2 % 이중축 인장을 가했을 때 리튬 교환 횟수는 비슷했지만 추적 확산계수는 ac면 조건이 ab면 조건의 1.364배였다. |
