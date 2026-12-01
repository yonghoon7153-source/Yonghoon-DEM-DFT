# 이온 수송 기구와 확산 해석

전해질 · 계면 · 장 `se-transport` · 논문 20편 · 읽기 카드 20편

> Li 이동 경로와 협동 운동, 그리고 MD에서 확산계수와 전도도를 믿을 수 있게 구하는 방법.

## 장 서문 — Li 확산은 케이지 사이 hop이 막고 MD 값은 통계가 흔든다

*읽기 카드 20편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

장거리 Li 확산을 막는 곳은 자주 일어나는 국소 hop이 아니라 케이지나 층 사이를 건너는 드문 hop이라는 데 경로 분석, AIMD, NEB가 모인다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); de Klerk et al. 2018 (`deklerk2018_diffusion_analysis_md_beta_li3ps4`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`)]

그 병목을 여는 요인과 Li끼리의 상관이 전도도에 주는 몫은 계마다 다르게 나왔다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

MD에서 D와 σ를 내는 규약은 회귀 오차를 버리고 적합창을 보고하라는 데까지 모였지만, 그 근거는 주로 액체와 모델계에서 나왔다. [근거: Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`); Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`); McCluskey et al. 2025 (`mccluskey2025_accurate_diffusion_coefficients_uncertainties`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]

### 병목은 케이지 사이

dc 전도를 율속하는 것은 자주 일어나는 국소 hop이 아니라 케이지나 층 사이를 건너는 hop이다. Rao · Adams 2011의 bond-valence 분석에서는 Li₆PS₅X 세 조성 모두 케이지 사이 연결이 가장 높은 장벽이었고, Li₆PS₅Cl에서 그 값은 0.35 eV다. de Klerk et al. 2018은 β-Li₃PS₄의 AIMD에서 bc 면 사이를 잇는 점프를 율속으로 찾았고, 600 K 장벽은 0.40 ± 0.02 eV였다. Jeon et al. 2026에서도 점프 대부분은 케이지 안에서 일어났고, 전도도 상승은 케이지를 넘는 점프의 몫이 커진 데서 왔다. Liang et al. 2025도 준층상 Li₆PS₅Cl에서 케이지 사이 hop을 율속 단계로 보았다. [근거: Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`); de Klerk et al. 2018 (`deklerk2018_diffusion_analysis_md_beta_li3ps4`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`)]

병목이 하나의 활성화에너지로 드러나는 이유는 침투로 설명된다. Dyre 2004의 random barrier model에서는 장벽 분포가 넓을 때 침투가 병목 장벽 하나를 골라내고, 그 장벽이 dc 활성화에너지가 된다. Ishikawa et al. 2025는 LiₓPb₁₋₂ₓBiₓTe 모델 결정에서 Li 분율 x가 0.2 부근을 넘을 때 전도도가 급등하고, 그 문턱이 site-percolation 임계와 같다고 적었다. Morgan 2021은 음이온이 정렬되면 짧은 자리 사이 거리가 퍼콜레이션하지 않아 Li가 닫힌 궤도에 갇힌다고 적었다. 검토 측은 Dyre 2004에서 수치가 아니라 침투 병목이라는 개념만 결정질 재료로 옮길 수 있다고 본다. [근거: Dyre 2004 (`dyre2004_hopping_models_ion_conduction_noncrystals`); Ishikawa et al. 2025 (`ishikawa2025_site_percolation_cooperative_ion_conduction`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`)]

### 무엇이 병목을 여나

아지로다이트에서 병목을 여는 레버로 여러 논문이 음이온 자리 무질서를 든다. Morgan 2021의 500 K AIMD에서는 자리반전 50 % 배열만 장거리 확산을 보였다. Kim et al. 2024의 MTP 계산에서는 ordered와 disordered 배열의 σ가 3–4자릿수 벌어졌다. Jeon et al. 2026은 음이온이 정렬된 Li₆₊ₓAs₁₋ₓSiₓS₅I에서도 Si 치환이 폴리음이온 S를 전자 부화시켜 케이지 사이 점프 빈도를 높인다고 적었다. de Klerk et al. 2018은 β-Li₃PS₄의 Br 도핑 효과가 Br 자체가 아니라 Li 공공에서 온다고 결론지었다. [근거: Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); de Klerk et al. 2018 (`deklerk2018_diffusion_analysis_md_beta_li3ps4`)]

음이온 회전이 Li 도약을 이끄는지는 논문마다 엇갈린다. Fang · Jena 2022는 클러스터 회전이 Li 변위 뒤나 도중에 나타난다며 회전을 원인이 아니라 반응으로 읽었다. Shin et al. 2026에서는 BH₄⁻ 회전을 구속한 AIMD에서 Li⁺ 확산계수가 2.0 – 3.0배 줄었다. Kim et al. 2024에서는 600 K에서 PS₄를 고정하자 disordered 배열의 D가 50 % 줄었다. 고정해도 disordered가 ordered보다 빨라서, 원문은 확산 순위를 정하는 것이 배열이라고 보았다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`)]

### 협동과 Haven 비

Li의 협동 운동은 논문마다 다른 모양으로 그려진다. Jeon et al. 2026은 케이지 사이 점프 하나를 주변 Li가 뒤채우고 비켜주며 성사시킨다고 보았고, 참여 Li는 2–6개였다. Fang · Jena 2022는 Li–Li 반발로 운동에너지가 릴레이되는 billiard-ball 기전을 핵심 주장으로 냈다. Ishikawa et al. 2025의 모델 결정에서는 한 Li⁺가 이웃을 연속으로 밀어내는 연쇄가 나타났고, 원문은 이를 전기장이 유도한다고 적었다. Morgan 2021은 확산하지 않는 정렬계에도 협동 운동이 있다며, 확산 여부를 가르는 것은 끈 길이 분포의 모양이라고 적었다. [근거: Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Ishikawa et al. 2025 (`ishikawa2025_site_percolation_cooperative_ion_conduction`); Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`)]

Li끼리의 상관이 전도도를 키우는 쪽인지는 계에 따라 갈린다. Marcolongo · Marzari는 LGPS에서 골격 역류를 뺀 Haven 비를 등방 평균 0.42로 얻어, tracer 기반 NE 식이 σ를 과소평가한다고 적었다. Ishikawa et al. 2025의 모델 결정에서도 NE 식으로 구한 전도도가 실제 전도도보다 약 2 orders 작았다. 반대로 Zaby et al. 2026의 두 액체계에서는 이온 사이 cross 항이 음수여서 NE 식이 참 σ를 1.3–2.1× 과대평가했다. 전하 쪽 양은 수렴도 느려서, Lynch 2026에서는 tracer가 수렴한 궤적에서도 고온의 full 전도도가 수렴하지 않았다. [근거: Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`); Ishikawa et al. 2025 (`ishikawa2025_site_percolation_cooperative_ion_conduction`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); D. Cory Lynch 2026 (`lynch2026_greenkubo_mlip_conductivity_thesis`)]

### 오차막대의 출처

MSD 직선 회귀가 함께 내는 오차를 오차막대로 쓰면 안 된다는 데 방법론 논문들이 모인다. Pranami · Lamm 2015는 MSD 회귀가 정규성과 등분산성을 어겨 그 오차를 쓸 수 없다고 보였다. McCluskey et al. 2025도 OLS가 D 자체는 편향시키지 않지만 자기 오차막대를 크게 과소평가한다고 적었다. Zaby et al. 2026은 단일 궤적을 토막낸 표준오차가 1.33–1.52× 과소라며 독립 replica를 요구했다. AIMD에서는 He et al. 2018이 상대표준편차를 유효 홉 수 N_eff로 쓰는 경험식을 냈고, N_eff 50에서 그 값은 52 %다. [근거: Pranami · Lamm 2015 (`pranami2015_estimating_error_diffusion_coefficients_md`); McCluskey et al. 2025 (`mccluskey2025_accurate_diffusion_coefficients_uncertainties`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`)]

MSD 적합창과 온도점 선택은 같은 궤적에서도 값을 바꾼다. Zaby et al. 2026에서는 MSD 후반부를 고정 적합하는 관행이 σ를 낮게 만들었다. He et al. 2018의 LGPS에서는 두 온도 점을 빼자 Ea가 0.21 ± 0.01 eV에서 0.26 ± 0.02 eV로 바뀌었다. Maginn et al. 2019는 적합 구간을 정할 객관적 기준이 없다며 선택 방법과 그 영향을 보고하라고 요구했다. 우리 생산 MD의 Langevin NVT는 Maginn et al. 2019가 D를 크게 낮춘다고 경고한 강한 결합 대역에 든다. [근거: Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`); He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`); Maginn et al. 2019 (`maginn2019_best_practices_transport_selfdiffusivity_viscosity`)]

### 실험값과 맞대기

실험 σ부터 하나의 기준값이 아니다. Ohno et al. 2020에서 같은 배치의 Li₆PS₅Cl을 여덟 데이터셋이 재자 σ₂₅가 0.44–2.98 mS cm⁻¹로 흩어졌다. 검토 측 재계산으로 변동계수는 σ가 50 %, Ea가 9.0 %여서 활성화에너지가 덜 흩어졌다. Ou et al. 2026의 예측 전도도는 QENS 값과 가깝고 EIS 값보다 높았으며, 원문은 그 차이를 공극, 펠릿 가공, 전극 접촉으로 돌렸다. Lu et al. 2024에서 저온 액체 전해액이 Li₁₀GeP₂S₁₂보다 앞선 값도 양이온과 음이온이 함께 기여한 총 이온전도도다. [근거: Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`); Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`)]

입계가 확산을 막는지 돕는지는 벌크가 얼마나 빠른지에 달렸다. Ou et al. 2026에서 300 K 입계와 벌크의 D 비는 무질서 Li₆PS₅Cl에서 0.44×, 질서 Li₆PS₅I에서 59×였다. Kim et al. 2024의 단일 입계 모델에서도 입계 core의 D는 bulk의 약 0.3배였다. Ou et al. 2026은 µm 입도에서는 입계 효과가 벌크로 수렴한다고 보고 예측을 입도별 상한이라 불렀다. 검토 측은 이 입계 확산계수가 측정값이 아니라 GB 폭 가정에서 역산한 값이라고 본다. [근거: Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`); Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LGPS Haven 비, 등방 평균(골격 보정 후) | 0.42 | Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) |
| Li₆PS₅Cl BV 케이지 간 장벽 | 0.35 eV | Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`) |
| AIMD 확산계수 상대표준편차 경험식 | RSD = 3.43/√N_eff + 0.04 | He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) |
| 같은 배치 Li₆PS₅Cl σ₂₅, 여덟 데이터셋 | 0.44–2.98 mS cm⁻¹ | Ohno et al. 2020 (`ohno2020_interlab_ionic_conductivity_argyrodite`) |
| As/Si 아지로다이트 Haven 비, 1000 K | 1.83 (x=0) / 0.53–0.77 | Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`) |
| 입계/벌크 D 비(무질서 LPSCl, 300 K) | 0.44× | Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`) |
| BH₄ 회전 구속 시 Li D 감소(500 K) | 2.0 – 3.0배 | Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`) |
| NE의 σ 과대평가 배율(액체 두 계) | 1.3–2.1× | Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`) |

### 아직 열린 문제

- 아지로다이트의 Haven 비는 아직 정해지지 않았다. Jeon et al. 2026의 값은 1000 K 한 점의 단일 궤적에서 오차막대 없이 나왔고, Fang · Jena 2022의 두 값에는 온도와 오차가 없다. 두 논문의 헤드라인 σ는 Haven 비를 반영하지 않은 NE 값이다. Marcolongo · Marzari의 LGPS 값은 계 하나에서 나와 다른 계의 보정에 쓸 수 없다. [근거: Jeon et al. 2026 (`jeon2026_concerted_li_motion_argyrodite_assi`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`)]
- 음이온 회전이 σ 향상의 주 원인인지는 가려지지 않았다. 검토 측은 Fang · Jena 2022의 회전 부정에 상관 함수와 개입 실험이 없다고 보고, Shin et al. 2026의 주 원인 주장에는 기여도 분해가 없다고 본다. [근거: Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`)]
- 궤적 하나로 믿을 만한 오차막대를 낼 수 있는지는 엇갈린다. McCluskey et al. 2025는 MSD 공분산을 모델링해 복제 없이 오차막대를 얻는다고 적었고, Zaby et al. 2026은 집단 σ의 불확실도를 독립 replica 사이 산포가 지배한다고 보았다. McCluskey et al. 2025의 검증은 random walk와 700 K LLZO뿐이라 느리고 caged한 계에서는 확인되지 않았다. [근거: McCluskey et al. 2025 (`mccluskey2025_accurate_diffusion_coefficients_uncertainties`); Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`)]
- 계산 σ 절대값이 실험을 재현하는지는 열려 있다. Kim et al. 2024와 Shin et al. 2026의 일치는 결정화도 보정에, Ou et al. 2026의 Li₆PS₅I 값은 실험에서 정한 변환계수에 기댄다. 검토 측은 Fang · Jena 2022와 Liang et al. 2025의 σ 절대값도 그대로 쓰면 안 된다고 본다. [근거: Kim et al. 2024 (`kim2024_mtp_argyrodite_disorder_gb`); Shin et al. 2026 (`shin2026_bh4_reorientation_li_transport_li6ps5x`); Ou et al. 2026 (`ou2026_microstructural_multiscale_fast_ion_transport`); Fang · Jena 2022 (`fang2022_argyrodite_transport_beyond_paddlewheel`); Liang et al. 2025 (`liang2025_quasilayered_argyrodite_li_migration`)]

### 먼저 읽을 논문

1. Marcolongo · Marzari (`marcolongo_ionic_correlations_failure_nernst_einstein`) — tracer 확산과 전하 확산을 가르는 정의와 골격 역류 보정을 먼저 익혀야 뒤의 Haven 비 논의가 읽힌다.
2. Rao · Adams 2011 (`rao2011_argyrodite_se_studies_bvse`) — 아지로다이트에서 케이지 사이 연결이 dc를 율속한다는 경로 위계의 초기 출처다.
3. Morgan 2021 (`morgan2021_anion_disorder_superionic_mechanism_li6ps5x`) — 음이온 무질서가 Li 경로를 여는 기전을 전이행렬과 끈 분석으로 보여 주어 무질서를 다룬 뒤 논문들의 기준이 된다.
4. He et al. 2018 (`he2018_statistical_variances_diffusional_aimd`) — AIMD 확산계수의 오차를 유효 홉 수로 가늠하는 규칙을 주어 다른 논문의 수치를 얼마나 믿을지 판단하게 한다.
5. Zaby et al. 2026 (`zaby2026_reliable_conductivity_estimates_md`) — 독립 replica, 적합창, NE 식의 함정을 같은 계에서 실측으로 견준다.

## 이 장의 논문 (20편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `marcolongo_ionic_correlations_failure_nernst_einstein` | Marcolongo · Marzari | Ionic correlations and failure of Nernst-Einstein relation in solid-state electrolytes | LGPS에서 Li끼리의 속도 상관으로 D_σ가 D_tr보다 커서 tracer 기반 NE 식은 σ를 과소평가하지만 Ea는 두 경로가 같다. |
| `dyre2004_hopping_models_ion_conduction_noncrystals` | Dyre 2004 | Hopping models for ion conduction in noncrystals | 장벽만 무질서한 random barrier model 하나로 무질서 고체 이온 전도의 네 가지 보편 사실이 percolation에서 함께 설명된다. |
| `rao2011_argyrodite_se_studies_bvse` | Rao · Adams 2011 | Studies of lithium argyrodite solid electrolytes for all‐solid‐state batteries | 짧은 밀링과 어닐로 만든 Li₆PS₅Cl, Li₆PS₅Br은 10⁻³ S/cm급이고 I만 3–4 자릿수 낮으며, dc 전도는 cage 간 hop이 율속한다. |
| `pranami2015_estimating_error_diffusion_coefficients_md` | Pranami · Lamm 2015 | Estimating Error in Diffusion Coefficients Derived from Molecular Dynamics Simulations | MSD 회귀가 주는 오차는 가정 위반으로 무효다. 겹치지 않는 시간원점과 여러 독립 시뮬레이션의 D 표본으로 t-분포 신뢰구간을 내야 한다. |
| `deklerk2018_diffusion_analysis_md_beta_li3ps4` | de Klerk et al. 2018 | Analysis of Diffusion in Solid-State Electrolytes through MD Simulations, Improvement of the Li-Ion Conductivity in β-Li3PS4 as an Example | MD 궤적 하나에서 점프별 활성화에너지를 뽑아 β-Li₃PS₄의 율속 점프를 찾았고, Li 공공으로 그 점프를 여는 처방을 냈다. |
| `he2018_statistical_variances_diffusional_aimd` | He et al. 2018 | Statistical variances of diffusional properties from ab initio molecular dynamics simulations | AIMD 확산계수의 상대표준편차는 적합의 R²가 아니라 유효 홉 수 N_eff가 정하며, RSD = 3.43/√N_eff + 0.04로 쓸 수 있다. |
| `maginn2019_best_practices_transport_selfdiffusivity_viscosity` | Maginn et al. 2019 | Best Practices for Computing Transport Properties 1. Self-Diffusivity and Viscosity from Equilibrium Molecular Dynamics [Article v1.0] | D와 η의 EMD 계산은 표집 설계, 복제 부트스트랩, 적합 구간 선택의 보고를 갖출 때 재현 가능해진다. |
| `ohno2020_interlab_ionic_conductivity_argyrodite` | Ohno et al. 2020 | How Certain Are the Reported Ionic Conductivities of Thiophosphate-Based Solid Electrolytes? An Interlaboratory Study | 한 배치를 여덟 데이터셋이 재자 Li₆PS₅Cl의 σ₂₅는 0.44–2.98 mS cm⁻¹로 흩어졌고 Ea는 훨씬 덜 흩어졌다. |
| `morgan2021_anion_disorder_superionic_mechanism_li6ps5x` | Morgan 2021 | Mechanistic Origin of Superionic Lithium Diffusion in Anion-Disordered Li₆PS₅X Argyrodites | Li₆PS₅X의 빠른 Li 확산은 할로겐 종류가 아니라 4a·4c 자리의 S/X 무질서에서 온다고 원문은 적었다. |
| `fang2022_argyrodite_transport_beyond_paddlewheel` | Fang · Jena 2022 | Argyrodite-type advanced lithium conductors and transport mechanisms beyond paddle-wheel effect | SH⁻·BH₄⁻를 할로겐 자리에 넣은 argyrodite의 고전도는 paddle-wheel이 아니라 Li–Li 릴레이와 클러스터의 반응 이완에서 온다고 원문은 주장한다. |
| `kim2024_mtp_argyrodite_disorder_gb` | Kim et al. 2024 | Highly reliable and large-scale simulations of promising argyrodite solid-state electrolytes using a machine-learned moment tensor potential | optB88-vdw로 학습한 MTP가 자리 무질서에 따른 전도도를 재현했고, 입계에서는 Li이 정전기적으로 쌓여 확산이 느려진다. |
| `lu2024_ligand_channel_ultrafast_li_conduction` | Lu et al. 2024 | Ligand-channel-enabled ultrafast Li-ion conduction | 전해액의 총 이온전도도는 −70 °C에서 11.9 mS cm⁻¹였고, 파우치는 −65 °C에서 0.1C로 충·방전해 0.62 Ah를 냈다. |
| `ishikawa2025_site_percolation_cooperative_ion_conduction` | Ishikawa et al. 2025 | Cooperative ion conduction enabled by site percolation in random substitutional crystals | 무질서 치환 결정의 장거리 이온전도는 운반이온 자리 침투망 위의 협동 밀어내기가 맡고, 그 문턱은 격자의 site-percolation 임계와 같다. |
| `liang2025_quasilayered_argyrodite_li_migration` | Liang et al. 2025 | Unraveling Lithium‐Ion Migration Mechanisms in Novel Quasi‐Layered Argyrodite Solid Electrolyte for All‐Solid‐State Battery | 4a/4c 음이온 자리 50% 무질서가 만든 준층상 골격에서 약하게 결합한 4c 할라이드가 Li를 놓아주어 층별로 다른 전도가 생긴다. |
| `mccluskey2025_accurate_diffusion_coefficients_uncertainties` | McCluskey et al. 2025 | Accurate Estimation of Diffusion Coefficients and their Uncertainties from Computer Simulation | 자유확산의 해석적 공분산 Σ′과 베이지안 회귀를 쓰면 복제 궤적 없이 GLS급 정밀도의 D*와 오차막대를 얻는다. |
| `jeon2026_concerted_li_motion_argyrodite_assi` | Jeon et al. 2026 | Unraveling the concerted motion of Li ions in argyrodite Li 6+ x As 1− x Si x S₅I solid electrolytes | Si가 폴리음이온 S를 전자 부화시켜 케이지간 협동 점프 빈도를 높이고, 협동의 양상은 조성과 무관하다. |
| `lynch2026_greenkubo_mlip_conductivity_thesis` | D. Cory Lynch 2026 | A Computational Investigation of Solid Electrolyte Materials Using First Principles and Machine Learning Methodologies | Allegro MLIP-MD로 full Green-Kubo 전도도를 구하니 Haven 비가 1보다 작았고, tracer 근사만으로는 부족했다. |
| `ou2026_microstructural_multiscale_fast_ion_transport` | Ou et al. 2026 | Microstructural insights into fast ion transport in solid electrolytes via multiscale modeling | 아지로다이트 입계는 느린 질서 Li₆PS₅I의 확산을 크게 높이고 빠른 무질서 Li₆PS₅Cl은 조금 늦추며, µm 입도에서는 그 효과가 거의 사라진다. |
| `shin2026_bh4_reorientation_li_transport_li6ps5x` | Shin et al. 2026 | Enhancing Li⁺ Ion Transport via Dynamic Coupling With Borohydride Reorientation in Li₆PS₅X Argyrodites | Li₆PS₅X의 4a·4d 자리에 넣은 BH₄⁻의 회전이 Li⁺ 수송에 기여함을 NMR과 AIMD로 보였으나, 주 원인인지는 가려지지 않았다. |
| `zaby2026_reliable_conductivity_estimates_md` | Zaby et al. 2026 | Lessons Learned on Obtaining Reliable Conductivity Estimates From Molecular Dynamics Simulations | Nernst–Einstein은 집단 σ를 과대평가하고, 단일 궤적 분할은 오차를, MSD 후반부 적합은 값을 과소평가한다. |
