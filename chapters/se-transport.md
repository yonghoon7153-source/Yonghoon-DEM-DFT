# 이온 수송 기구와 확산 해석

전해질 · 계면 · 장 `se-transport` · 논문 26편 · 읽기 카드 26편

> Li 이동 경로와 협동 운동, 그리고 MD에서 확산계수와 전도도를 믿을 수 있게 구하는 방법.

## 장 서문 — Li 전도는 무질서 연결망과 이온 상관이 정한다

*읽기 카드 26편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-23*

황화물 고체전해질, 특히 아지로다이트에서 Li의 장거리 수송은 cage 안의 쉬운 hop이 아니라 cage 사이 연결이 정한다. 그 연결을 여는 레버로 음이온 자리 무질서를 지목하는 쪽으로 계산과 측정이 모인다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`)]

Li끼리의 상관 때문에 tracer 확산계수로 낸 Nernst–Einstein 전도도는 참 전도도와 어긋난다. 다만 어긋나는 방향과 크기는 계와 조건마다 다르게 보고됐다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

확산계수의 오차를 단일 궤적의 회귀가 아니라 독립 복제와 홉 수에서 내야 한다는 데는 방법론 문헌이 일치한다. 그러나 계산 σ를 맞춰 볼 실험값은 같은 배치에서도 크게 흩어져 있어 절대값의 기준은 아직 잡히지 않았다. [근거: Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`); Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); McCluskey et al. 2025 (`mccluskey2025_accurate_diffusion_coefficients_uncertainties`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`)]

### 장거리 확산의 병목

cage 안의 hop은 쉽고 cage 사이 연결이 dc 전도를 율속한다는 위계가 여러 방법에서 되풀이된다. Rao · Adams 2011은 bond-valence 경로 분석으로 Li₆PS₅Cl에서 hexagon 0.18 eV, cage 간 연결 0.35 eV의 순서를 얻었다. Dyre 2004는 장벽 분포가 넓을 때 percolation cluster 위의 가장 큰 병목 장벽이 dc 활성화에너지가 된다고 보였고, 검토 측은 이 개념만 결정질 재료로 옮길 수 있다고 본다. Jeon et al. 2026의 AIMD에서도 총 점프의 대부분은 케이지 안에서 일어났고, Si 치환으로 늘어난 것은 케이지 경계를 넘는 점프의 몫이었다. Li et al. 2025는 질서형 Li₆PS₅Cl의 400 K 계산에서 10.130 Å 격자일 때 10 ns 동안 케이지 사이 이동을 보지 못했다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); Dyre 2004 (`dyre2004_hopping_models_ion_conduction_noncrystals`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Li et al. 2025 (`li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`)]

이 병목을 여는 레버로는 4a·4c 자리의 S/X 음이온 무질서가 가장 넓게 지지된다. Morgan 2021은 500 K AIMD에서 50 % 배열만 장거리 확산을 보이고 0 %와 100 % 배열은 MSD가 평탄해진다고 적었다. Kim et al. 2024는 optB88-vdw로 학습한 MTP에서만 ordered는 느리고 disordered는 빠른 경향을 재현했다. Ou et al. 2024의 확산 활성화 에너지는 질서 벌크 384 meV, 50 % 무질서 벌크 216 meV였다. 다만 두 계산 모두 무질서 수준마다 배열을 하나씩만 써서, 검토 측은 구조 산포나 확산이 가장 빠른 무질서 비율을 이 결과로 정할 수 없다고 본다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`)]

### Haven 비와 NE 식

tracer 확산계수로 낸 NE 전도도가 참 전도도와 다르다는 것은 여러 계에서 직접 확인됐지만, 어긋나는 방향은 계마다 다르다. Marcolongo · Marzari는 LGPS에서 골격 역류를 뺀 Haven 비를 등방 평균 0.42로 얻어 NE 식이 σ를 과소평가한다고 적었다. 같은 계산에서 두 경로의 활성화에너지는 오차 안에서 같아, 원문은 상관이 전치인자에만 들어간다고 결론지었다. Lynch 2026은 산화물 Li₃.₂₅P₀.₇₅Si₀.₂₅O₄에서 개별 모델의 Haven 비가 0.53 ~ 1.03으로 나와 tracer 근사가 불충분하다고 적었다. 반대로 Zaby et al. 2026의 두 액체계에서는 cross 항이 음수여서 NE가 참 전도도를 1.3–2.1× 과대평가했다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

아지로다이트 계열에서 나온 Haven 비는 온도, 통계, 규약이 제각각인 소수의 값뿐이다. Fang · Jena 2022는 클러스터 치환 두 계에서 Haven 비의 역수를 1.3과 1.5로 적었지만 온도와 오차가 없고, 헤드라인 σ는 Haven 비를 1로 둔 NE 값이다. Jeon et al. 2026은 1000 K 단일 궤적에서 x=0의 1.83과 x=0.25–0.75의 0.53–0.77을 내어, 조성에 따라 1의 위아래가 뒤집혔다. Yoo et al. 2026은 Li₇P₃S₁₁ 두 결함 모델에서 Haven 비의 역수가 비슷하다고 가정했지만, 검토 측이 그림에서 읽은 집단 운동 지표는 두 모델에서 크게 달랐다. de Klerk et al. 2018도 Haven 비를 1로 가정만 하고 계산하지 않았다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Yoo et al. 2026 (`yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics`); de Klerk et al. 2018 (`deklerk2018_diffusion_analysis_md_beta_li3ps4`)]

### 협동 운동과 회전

Li 여럿이 함께 움직이는 협동 운동은 여러 계에서 관측됐지만, 협동이 있다는 것만으로 빠른 확산이 보장되지는 않는다. Morgan 2021은 확산하지 않는 정렬계에도 협동 운동이 있고, 확산 여부를 가르는 것은 끈이 닫힌 고리인지 열린 끈인지라고 적었다. Jeon et al. 2026은 케이지간 점프 하나에 2–6개 Li가 0.03–3.40 ps 동안 참여하며, 이 양상은 조성과 무관하고 빈도만 늘어난다고 적었다. Ishikawa et al. 2025의 rock-salt 미니멀 모델에서는 Li 자리 침투망이 생기는 x가 0.2 부근에서 전도도가 급등했고, 전도는 전기장이 유도한 연쇄 밀어내기가 맡았다. Yoo et al. 2026과 Gao et al. 2027은 홉이나 교환이 잦아도 순확산이 오르지 않는 사례를 보고했고, 두 원문 모두 직전 자리로 되돌아가는 왕복 이동을 함께 기록했다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Ishikawa et al. 2025 (`ishikawa2025_site_percolation_cooperative_ion_conduction`); Yoo et al. 2026 (`yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics`); Gao et al. 2027 (`gao2027_mechanical_strain_li_transport_lpscl_aimd_bif`)]

다원자 음이온의 회전이 Li 도약을 이끄는지는 논문마다 답이 갈린다. Fang · Jena 2022는 회전이 Li 변위 이후나 도중에 나타난다며 회전을 원인이 아닌 반응으로 읽었다. Shin et al. 2026은 BH₄⁻ 회전을 구속한 AIMD에서 500 K Li⁺ 확산계수가 2.0 – 3.0배 줄었다고 적었다. 검토 측은 이 결과가 회전의 기여를 보였을 뿐, 전도도 향상의 주 원인이라는 것은 기여도 분해가 없어 측정되지 않았다고 본다. Ko et al. 2025는 LGPS의 Ge를 C나 Pb로 바꾼 계산에서 사면체 회전각, 삼중 도약 비율, 확산계수가 함께 커진 것을 패들휠 기구로 해석했지만, 회전만 억제한 대조군은 없었다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Ko et al. 2025 (`ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd`)]

### 확산계수의 오차

MSD 직선 적합이 주는 회귀 오차를 확산계수의 오차막대로 쓰면 안 된다는 데 방법론 문헌이 일치한다. Pranami · Lamm 2015는 초기 속도만 다른 두 LJ 궤적이 신뢰구간이 겹치지 않는 MSD를 냈고, MSD 회귀가 정규성과 등분산성을 어긴다고 보였다. McCluskey et al. 2025는 OLS의 중심값은 편향되지 않지만 자기 오차막대를 크게 과소평가한다고 적고, 자유확산의 해석적 공분산으로 궤적 하나에서 오차막대를 얻는 방법을 냈다. He et al. 2018은 오차를 정하는 것이 R²가 아니라 유효 홉 수 N_eff라며 RSD = 3.43/√N_eff + 0.04를 제시했다. 이 식에서 N_eff 50의 RSD는 52 %이고, 검토 측은 큰 N_eff에서 이 식이 낙관적이라고 본다. [근거: Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`); McCluskey et al. 2025 (`mccluskey2025_accurate_diffusion_coefficients_uncertainties`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`)]

무엇을 독립 표본으로 삼느냐와 적합창을 어떻게 고르느냐에서 처방이 갈린다. Maginn et al. 2019는 복제 런 부트스트랩을 권하며 N_reps ≥ 20일 때 가장 신뢰할 만하다고 적었다. Zaby et al. 2026은 배열과 속도 시드가 모두 다른 replica를 썼고, 한 궤적을 토막 낸 표준오차는 1.33–1.52× 과소였다. Gao et al. 2027의 확산 구간은 같은 궤적에서 Li 이온별 변위를 다시 뽑은 것이어서 독립 반복 사이의 산포가 아니다. 적합창에는 객관적 기준이 없다고 Maginn et al. 2019는 밝혔고, He et al. 2018과 Zaby et al. 2026은 각각 고정 변위 하한과 log-log 기울기 자동 검출을 제안했다. [근거: Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); Gao et al. 2027 (`gao2027_mechanical_strain_li_transport_lpscl_aimd_bif`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`)]

### 실측 기준과 입계

계산 σ를 맞춰 볼 실험 기준값부터 넓게 흩어져 있다. Ohno et al. 2020에서 같은 배치 Li₆PS₅Cl을 여덟 데이터셋이 재자 σ₂₅는 0.44–2.98 mS cm⁻¹로 흩어졌고, Ea는 0.342–0.456 eV로 덜 흩어졌다. 최댓값은 측정 중 315 MPa로 누른 연구실에서 나왔지만, 검토 측은 여덟 연구실로는 압력의 인과를 가를 수 없다고 본다. 계산 쪽에서는 Kim et al. 2024가 같은 스냅샷에서 functional만 바꿔도 결정화도 보정 σ가 크게 갈린다고 보였다. Ou et al. 2026은 치밀한 다결정의 환산 전도도가 준탄성 중성자 산란 문헌값에 가깝고 임피던스 문헌값보다 높다며, 그 격차를 펠릿의 공극과 전극 접촉으로 돌렸다. [근거: Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`)]

입계가 Li 확산을 늦추는지 빠르게 하는지는 벌크의 음이온 배열에 달려 있다는 쪽으로 정리된다. Ou et al. 2024의 300 K 외삽에서 세 입계는 질서 벌크보다 빠르고 50 % 무질서 벌크보다 느렸다. Ou et al. 2026에서 300 K 입계와 벌크 확산계수 비는 질서 Li₆PS₅Cl의 8.79에서 50 % 무질서의 0.44로 바뀌었다. Kim et al. 2024는 Σ5 입계 core의 D가 bulk의 약 0.3배로 줄었다고 보고하고, 그 원인을 Li의 정전기적 축적으로 보았다. 두 Ou 논문은 입계 값을 셀 전체에서 역산하므로, 검토 측은 가정한 입계 폭에 따라 이 비가 바뀐다고 지적한다. [근거: Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LGPS Haven 비, 재규격화 후 등방 평균 | 0.42 | Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) |
| Li₆PS₅Cl σ₂₅, 같은 배치 8개 데이터셋 | 0.44–2.98 mS cm⁻¹ | Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`) |
| 결정질 Li₆PS₅Cl 전도도, 임피던스 | 1.9 × 10⁻³ S/cm | Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`) |
| Li₆PS₅Cl 확산 Ea, 음이온 질서 벌크 | 384 meV | Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`) |
| Li₆PS₅Cl 확산 Ea, 50 % 무질서 벌크 | 216 meV | Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`) |
| AIMD D의 RSD, N_eff 50 | 52 % | He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) |
| NE 전도도 과대평가 배율, 두 액체계 | 1.3–2.1× | Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`) |
| 무질서 Li₆PS₅Cl 1 µm 다결정 확산 손실 | 0.7 % | Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`) |

### 아직 열린 문제

- 아지로다이트의 Haven 비가 1보다 작은지, 얼마나 작은지는 아직 정해지지 않았다. 검토 측은 Marcolongo · Marzari의 LGPS 값을 다른 계로 옮길 수 없다고 보고, Fang · Jena 2022와 Jeon et al. 2026의 값은 온도가 없거나 한 점이며 오차 없는 단일 궤적에서 나왔다. 검토 측은 Zaby et al. 2026의 NE 과대 결론도 아지로다이트로 옮길 수 없다고 본다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]
- 다원자 음이온 회전이 Li 도약의 원인인지 반응인지는 엇갈린다. Fang · Jena 2022의 반응 해석에는 상호상관 함수나 통계 검정이 없다고 검토 측은 본다. Shin et al. 2026의 회전 구속 계산은 기여만 보였고, Ko et al. 2025에는 회전 억제 대조군이 없다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Ko et al. 2025 (`ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd`)]
- 고온 MD에서 300 K로 외삽한 값을 얼마나 믿을지는 열려 있다. Ou et al. 2024에서 300 K는 어느 모형도 정상 확산 조건을 채우지 못했고, Li et al. 2025는 저온 구간의 기울기가 고온 구간보다 가파르다고 보였다. Huang et al. 2022의 측정에서도 검토 측은 280 K 아래 가지의 Ea를 0.347 eV로 따로 읽었다. [근거: Ou et al. 2024 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning`); Li et al. 2025 (`li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd`); Huang et al. 2022 (`huang2022_li2sis3_anomalous_conductivity_bvse`)]
- 무질서 배열과 모델 시드를 바꾼 반복이 오차에 얼마나 더해지는지는 대부분 재지 않았다. Morgan 2021과 Gao et al. 2027은 배열 하나만 썼다. Lynch 2026에서는 검토 측 계산으로 350 K에서 모델 시드만 바꿔도 σ_full의 CV가 49.2 %였다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Gao et al. 2027 (`gao2027_mechanical_strain_li_transport_lpscl_aimd_bif`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`)]

### 먼저 읽을 논문

1. Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) — D_tr와 D_σ, Haven 비, 골격 역류 보정을 가장 엄밀하게 정의해 이후 Haven 비 논의의 기준이 된다.
2. He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) — AIMD 확산계수의 적합창과 오차를 홉 수로 정리해 나머지 계산 논문의 수치를 읽는 잣대를 준다.
3. Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`) — cage 안 hop과 cage 간 hop의 위계를 처음 세운 출처다.
4. Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`) — 음이온 무질서가 Li 경로의 연결을 여는 기전과 협동 운동의 판별 기준을 보여 준다.
5. Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`) — 계산값을 맞춰 볼 Li₆PS₅Cl 실험 전도도가 얼마나 흩어지는지 먼저 알아야 한다.

## 이 장의 논문 (26편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `marcolongo_ionic_correlations_failure_nernst_einstein` | Marcolongo · Marzari | Ionic correlations and failure of Nernst-Einstein relation in solid-state electrolytes | LGPS에서 Li끼리의 속도 상관으로 D_σ가 D_tr보다 커서 tracer 기반 NE 식은 σ를 과소평가하지만 Ea는 두 경로가 같다. |
| `dyre2004_hopping_models_ion_conduction_noncrystals` | Dyre 2004 | Hopping models for ion conduction in noncrystals | 장벽만 무질서한 random barrier model 하나로 무질서 고체 이온 전도의 네 가지 보편 사실이 percolation에서 함께 설명된다. |
| `rao2011_argyrodite_se_studies_bvse` | Rao · Adams 2011 | Studies of lithium argyrodite solid electrolytes for all‐solid‐state batteries | 짧은 밀링과 어닐로 만든 Li₆PS₅Cl, Li₆PS₅Br은 10⁻³ S/cm급이고 I만 3–4 자릿수 낮으며, dc 전도는 cage 간 hop이 율속한다. |
| `pranami2015_estimating_error_diffusion_coefficients_md` | Pranami · Lamm 2015 | Estimating Error in Diffusion Coefficients Derived from Molecular Dynamics Simulations | MSD 직선 적합이 주는 오차는 무효이고, D의 오차는 여러 독립 시뮬레이션의 D 표본에서 t-신뢰구간으로 낸다. |
| `panahianjand2017_li2s_superionic_phase_transition_defect_thermo_aimd` | Jand et al. 2017 | Theoretical study of superionic phase transition in Li2S | 원문은 벌크 Li₂S의 초이온 전이를 확산 속도의 급증보다 틈새 자리를 거쳐 전하를 나르는 Li의 증가로 설명한다. |
| `deklerk2018_diffusion_analysis_md_beta_li3ps4` | de Klerk et al. 2018 | Analysis of Diffusion in Solid-State Electrolytes through MD Simulations, Improvement of the Li-Ion Conductivity in β-Li3PS4 as an Example | MD 궤적 하나에서 점프별 활성화에너지를 뽑아 β-Li₃PS₄의 율속 점프를 찾았고, Li 공공으로 그 점프를 여는 처방을 냈다. |
| `he2018_statistical_variances_diffusional_aimd` | He et al. 2018 | Statistical variances of diffusional properties from ab initio molecular dynamics simulations | AIMD 확산계수의 상대표준편차는 적합의 R²가 아니라 유효 홉 수 N_eff가 정하며, RSD = 3.43/√N_eff + 0.04로 쓸 수 있다. |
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
| `shin2026_bh4_reorientation_li_transport_li6ps5x` | Shin et al. 2026 | Enhancing Li⁺ Ion Transport via Dynamic Coupling With Borohydride Reorientation in Li₆PS₅X Argyrodites | Li₆PS₅X의 4a·4d 자리에 넣은 BH₄⁻의 회전이 Li⁺ 수송에 기여함을 NMR과 AIMD로 보였으나, 주 원인인지는 가려지지 않았다. |
| `yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics` | Yoo et al. 2026 | Resolving conflicting interpretations of ionic conductivity in halogen-doped Li₇P₃S₁₁ solid electrolytes: atomistic insights from Li and polyhedral dynamics | 원문은 Li 빈자리를 따라 이동하는 할로젠이 주변 다면체를 바꾸면서 Li가 확산할 경로를 연다고 해석한다. |
| `zaby2026_reliable_conductivity_estimates_md` | Zaby et al. 2026 | Lessons Learned on Obtaining Reliable Conductivity Estimates From Molecular Dynamics Simulations | 전도도는 집단 물성이다. NE 근사나 단일 궤적 대신 독립 replica 여러 개와 자동 확산영역 검출로 구해야 값과 오차가 맞는다. |
| `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` | Gao et al. 2027 | Mechanical strain-regulated lithium-ion transport in argyrodite Li6PS5Cl solid electrolyte: A first-principles study | 무치환 셀에 +2 % 이중축 인장을 가했을 때 리튬 교환 횟수는 비슷했지만 추적 확산계수는 ac면 조건이 ab면 조건의 1.364배였다. |
