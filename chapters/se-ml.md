# 스크리닝 · 기술자 · 머신러닝

전해질 · 계면 · 장 `se-ml` · 논문 23편 · 읽기 카드 23편

> 고속 계산 스크리닝, 기술자 설계, 능동학습과 대리모형.

## 장 서문 — 싼 대리 계산은 후보의 순위까지만 맞혔다

*읽기 카드 23편을 엮어 쓴 글 · 항목 30개 중 29개 검증 통과 · 2026-12-23*

고체전해질 후보를 계산으로 거를 때 어떤 싼 계산과 기술자를 믿을 수 있는지가 이 묶음의 질문이다. 논문들은 데이터베이스 물성 게이트, 대리 분자동역학, 기술자 회귀, 생성과 능동학습을 이어 붙인 깔때기로 이 질문에 답했다. [근거: Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`); Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`); Park et al. 2026 (`park2026_mattergen_fluoride_ion_electrolyte`); Peng et al. 2026 (`peng2026_ht_ml_magus_phonon_screening_li2y8br9_li_conductor`)]

pinball MD, 전하밀도 대리 NEB, softBV 같은 대리 계산은 후보의 순위를 가르는 데까지 쓰였고, 확산계수나 장벽의 절대값은 재현하지 못했다. [근거: Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Thakur et al. 2026 (`thakur2026_ht_fast_li_conductors_first_principles`)]

모델의 일반화를 재는 그룹 분할과 무작위 대조군은 대부분 빠져 있다. 상온 전도도는 고온 확산의 외삽값으로 남아 있다. [근거: Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`); Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`); Therrien et al. 2026 (`therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark`); Thakur et al. 2026 (`thakur2026_ht_fast_li_conductors_first_principles`); Guan et al. 2026 (`guan2026_lips_ternary_dpgen_calypso_csp_superionic`)]

### 무엇이 전도도를 가르나

기술자 연구들은 서로 다른 구조 특징을 전도도의 1차 인자로 내세웠다. Fujimura et al. 2013은 γ-LISICON 92조성에서 D₁₆₀₀이 무질서 구조 평균 부피와 거의 무관하고 팔면체 Li 점유율이 1차 인자라고 적었다. Honrao et al. 2021의 장벽 회귀에서는 부격자 충전율 SPF가 순열 중요도 0.31로 1위였다. Zhao et al. 2021은 아지로다이트 BVSE 장벽에서 음이온 평균 반경을 VIP 1위로 꼽았다. Jun·Lee 2022는 Li 케이지 반지름의 표준편차가 작을수록 AIMD 전도도가 높다고 보고했다. [근거: Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`); Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`); Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`)]

기술자의 결론은 라벨을 얻은 방법과 비교 층위에 묶여 있다. Zhao et al. 2021에서 Li 함량 기술자가 컷 아래로 나온 것을 검토 측은 Li–Li 상관을 보지 못하는 BVSE 라벨의 성질로 본다. 검토 측은 Jun·Lee 2022의 케이지 균일도가 조성 층위에서는 순위상관 −0.72로 남지만 같은 조성 안의 배열 순위는 틀린다고 본다. Kim et al. 2025는 황화물 네 조성에서 준안정 edge-sharing 상의 600 K 확산계수가 corner-sharing 상보다 크다고 적었다. 이 결론은 corner-sharing이 좋다는 Jun 2022 산화물 연구와 충돌한 채 남아 있다. [근거: Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`); Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`); Kim et al. 2025 (`kim2025_csp_metastable_edge_sharing_sse`)]

### 대리 계산이 맞히는 것

싼 대리 계산은 값보다 순위를 맞혔다. Kahle et al. 2020의 pinball MD는 FPMD 확산계수를 재현하지 못했다. 대신 pinball 4분위별 FPMD 성공률은 상위 71%에서 최하위 21%로 단조 감소했다. Sjølin et al. 2023의 전하밀도 대리 NEB는 CI-NEB 대비 평균절대오차 73 meV를 냈고, 원문은 스케일 인자를 넣은 대가로 순위 매기기에 더 맞게 됐다고 적었다. Honrao et al. 2021은 softBV 장벽으로 이온전도도를 바로 추정하지 말라고 스스로 적었다. [근거: Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`)]

대리 계산의 오차 방향과 크기는 같은 방법 안에서도 엇갈린다. Thakur et al. 2026은 pinball이 FPMD보다 확산을 대체로 과대평가한다고 적었지만, 검토 측은 같은 논문 Table 2의 다수 행에서 FPMD 값이 더 크다고 본다. 검토 측은 Sjølin et al. 2023의 평균절대오차를 내부 이미지 1개짜리 CI-NEB 기준에 같은 표본으로 맞춘 적합잔차로 본다. Peng et al. 2026에서 Li₂Y₈Br₉의 800 K 확산계수는 SevenNet이 0.041 ± 0.015 Å²/ps, AIMD가 0.088 Å²/ps였다. 검토 측은 기울기 구간이 밝혀지지 않아 이 차이를 SevenNet 오차로 판정하기 어렵다고 본다. [근거: Thakur et al. 2026 (`thakur2026_ht_fast_li_conductors_first_principles`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Peng et al. 2026 (`peng2026_ht_ml_magus_phonon_screening_li2y8br9_li_conductor`)]

### 깔때기에서 무엇이 거르나

후보를 가장 많이 걸러낸 것은 수송이 아니라 안정성과 전기화학 조건이었다. Sendek et al. 2017에서는 상안정성 하나만으로 12,831종이 1,472종으로 줄었다. Sjølin et al. 2023에서도 hull 단이 가장 강한 필터였다. Jung et al. 2026의 LGPS 이원도핑 깔때기에서는 DFT 전기화학 창 단계의 탈락률이 97.6 %였다. 남은 스물한 종의 환원 한계는 pristine LGPS와 같은 1.717 V였고, 검토 측은 개선이 산화 쪽에서만 일어났다고 본다. [근거: Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`)]

입구의 규칙과 게이트 설계가 알려진 고전도체를 빼거나 후보를 거르지 못했다. Kahle et al. 2020과 Thakur et al. 2026은 부분점유 구조를 입구에서 제외해 무질서 아지로다이트가 풀에 들어오지 못했다. Honrao et al. 2021에서는 Li₆PS₅Br과 Li₆PS₅Cl이 E_hull로 빠졌고, LGPS는 E_hull 32 meV/atom으로 탈락했다. 검토 측은 Sendek et al. 2017의 안정상 조건이 Li₇P₃S₁₁을 뺐고, Basu 2026의 3단 재채점은 후보를 탈락시키지 않고 재라벨만 한다고 본다. 검토 측은 Jain et al. 2026 리뷰가 옮긴 캠페인 열세 건 가운데 게이트의 입력과 통과 수를 밝힌 것이 두 건뿐이라고 본다. [근거: Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Thakur et al. 2026 (`thakur2026_ht_fast_li_conductors_first_principles`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`); Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`); Basu 2026 (`basu2026_multifidelity_bandit_dopant_screening_funnel`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`)]

### 검증 분할과 비교 기준

보고된 성능은 분할 방식과 비교 기준에 따라 크게 달라진다. Kauwe 2021은 같거나 비슷한 데이터가 학습과 시험에 함께 들어가면 일반화 성능이 부풀려진다고 규정했고, 학습에 없던 원소로 넘어가면 성능이 크게 떨어진다고 보고했다. Therrien et al. 2026은 같은 논문과 같은 조성이 학습과 시험에 걸치지 않게 나눴다. 이 조건의 CIF 항목 시험에서 랜덤 포리스트 MAE는 1.85로 학습 중앙값 예측의 2.81보다 작았고, 그래프 신경망은 2.52–3.08이었다. [근거: Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`); Therrien et al. 2026 (`therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark`)]

랜덤 분할 위의 수치나 무작위 대조군 없는 이득은 옮겨 쓰기 어렵다. 검토 측은 Tu et al. 2027의 계면 형성에너지 R² 0.99가 랜덤 90/10 분할과 입력 속 동결값에서 나온 값이라고 본다. Zhao et al. 2021의 시험 R² 0.820은 검토 측이 논문의 정의대로 다시 계산하면 0.7661이다. Ma et al. 2025와 Hu et al. 2026에는 무작위 탐색 대조 arm이 없고, Aqib et al. 2026은 무작위 탐색 대조군을 보충 자료에만 실었다. [근거: Tu et al. 2027 (`tu2026_diffusion_descriptor_ml_li_sse_interface`); Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`); Ma et al. 2025 (`ma2025_active_learning_electrolyte_solvent_screening_anodefree`); Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`); Aqib et al. 2026 (`aqib2026_multifidelity_active_learning_alloy_design`)]

### 고온 외삽과 상온 전도도

상온 전도도는 대부분 고온 확산의 아레니우스 외삽에서 나왔고, 여러 논문이 그 외삽의 한계를 스스로 적었다. Fujimura et al. 2013은 523 K 아래에서 실험 활성화에너지가 커지는 굴절을 팔면체 Li 질서화로 해석했고, 단순 고온 외삽이 저온에서 부정확하다는 점을 ML 도입의 근거로 삼았다. Jain et al. 2026 리뷰도 확산 기구가 바뀌거나 상전이가 있으면 고온 AIMD의 Arrhenius 외삽을 믿기 어렵다고 경고했다. 우리 MLIP-MD가 600/800/1000 K 3점 아레니우스만 쓰고 400/500 K를 빼는 규율은 Tc 아래 외삽을 막는 같은 이유에서 나왔다. [근거: Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`)]

외삽값은 실측이나 같은 방법의 기준과 맞대면 어긋났다. Thakur et al. 2026은 Li₇NbO₆의 상온 ∼5 mS/cm를 초록에 내세웠지만, 다른 상을 잰 유일한 실측은 0.008 mS cm⁻¹다. 검토 측은 Jung et al. 2026의 Li₉P₃OS₁₁ 17.28 mS/cm가 외삽에서만 1위가 되고, 같은 방법의 LGPS 기준값도 없다고 본다. 검토 측은 Jun·Lee 2022의 PBE AIMD 전도도 절대값이 실험보다 크게 과대라고 보아 인용하지 않는다. Kim et al. 2025는 전도도를 한 번도 계산하지 않았고, 제목의 전도도 우위는 600 K 확산계수 기준이다. [근거: Thakur et al. 2026 (`thakur2026_ht_fast_li_conductors_first_principles`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`); Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`); Kim et al. 2025 (`kim2025_csp_metastable_edge_sharing_sse`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| pinball 상위 4분위의 FPMD 성공률 | 71% | Kahle et al. 2020 (`kahle2020_ht_aimd_screening`) |
| S-NEB 대 CI-NEB 평균절대오차 | 73 meV | Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`) |
| Sendek 전제조건 통과 후보 수 | 317종 | Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`) |
| LGPS 이원도핑 DFT ECW 단계 탈락률 | 97.6 % | Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`) |
| 아지로다이트 PLS 시험 R² 재계산 | 0.7661 | Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`) |
| OBELiX RF 시험 MAE(CIF 항목) | 1.85 | Therrien et al. 2026 (`therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark`) |
| 반복 측정 평균 절대 편차(log₁₀ σ) | 0.41 | Therrien et al. 2026 (`therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark`) |
| Li₇NbO₆ 유일한 실측 σ(다른 상) | 0.008 mS cm⁻¹ | Thakur et al. 2026 (`thakur2026_ht_fast_li_conductors_first_principles`) |

### 아직 열린 문제

- 정적 기술자와 동역학 결과가 같은 계에서 반대 순위를 낸다. 우리 BVSE 실측에서는 comp1 E_3D 0.2734가 modelc 0.4785보다 낮아 MD 순위와 정반대였다. 케이지 STD는 comp1에서 modelc로 갈 때 줄어 BVSE 채널 %와 반대 방향을 가리킨다. Guan et al. 2026은 0 K 구조의 사면체 지표보다 움직이는 Li 주변 배위 환경의 시간 평균이 장벽과 더 잘 맞는다고 설명했다. [근거: Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`); Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`); Guan et al. 2026 (`guan2026_lips_ternary_dpgen_calypso_csp_superionic`)]
- 다면체 연결방식의 효과가 계마다 반대로 보고됐다. Kim et al. 2025의 edge-sharing 우위는 황화물 네 조성의 600 K 확산계수에 한정되고, 깨끗한 차이는 두 조성에서만 나왔다. 이 결론은 corner-sharing이 좋다는 Jun 2022 산화물 연구와 충돌한 채 남아 있다. [근거: Kim et al. 2025 (`kim2025_csp_metastable_edge_sharing_sse`)]
- 문턱에서 떨어진 후보를 기준 계산으로 다시 보지 않아 위음성률을 잰 깔때기가 없다. Park et al. 2026은 MatterSim 문턱을 통과한 구조만 DFT로 계산했고, 검토 측은 Peng et al. 2026이 포논 탈락 구조를 DFT로 다시 확인하지 않았다고 본다. Aqib et al. 2026은 예측값으로 후보를 탈락시키는 경우를 시험하지 않았다. Thakur et al. 2026도 실제 거짓 음성이 그림보다 훨씬 많을 것이라고 인정했다. [근거: Park et al. 2026 (`park2026_mattergen_fluoride_ion_electrolyte`); Peng et al. 2026 (`peng2026_ht_ml_magus_phonon_screening_li2y8br9_li_conductor`); Aqib et al. 2026 (`aqib2026_multifidelity_active_learning_alloy_design`); Thakur et al. 2026 (`thakur2026_ht_fast_li_conductors_first_principles`)]
- 화학족을 통째로 빼는 검증을 실제로 수행한 고체전해질 사례가 없다. Jain et al. 2026은 LOGO-CV를 권고했지만 검토 측은 SSE 사례가 없다고 확인했다. 우리 cascade ML predictor는 랜덤 KFold를 기본 분할로 써서 같은 도펀트 행이 fold를 가로질러 섞이고, 쌍 LOOCV 0.0892는 LODO에서 −0.1805로 떨어졌다. [근거: Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`); Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`)]

### 먼저 읽을 논문

1. Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`) — 안정성과 절연성 게이트가 전도도 분류보다 후보를 더 좁힌다는 깔때기 구조를 가장 단순한 형태로 보여 준다.
2. Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`) — 분할, 누출, 외삽의 규범을 정리해 다른 논문이 보고한 R²와 오차를 읽는 잣대를 준다.
3. Therrien et al. 2026 (`therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark`) — 그룹 분할 시험과 반복 측정 산포를 함께 제시해 전도도 예측 오차를 실험 쪽 기준과 견주게 한다.
4. Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`) — 아지로다이트 기술자를 AIMD로 검증한 사례로, 조성 층위와 배열 층위에서 기술자 성능이 갈리는 지점을 보여 준다.

## 이 장의 논문 (23편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `fujimura2013_ml_conductivity_origin` | Fujimura et al. 2013 | Accelerated Materials Design of Lithium Superionic Conductors Based on First‐Principles Calculations and Machine Learning Algorithms | 1600 K FPMD 확산계수, 전이온도 Tc, 부피를 실험 전도도 95점과 SVR로 묶어 γ-LISICON의 373 K 전도도 지도를 그렸다. |
| `sendek2017_ml_screening_12k_conductors` | Sendek et al. 2017 | Holistic computational structure screening of more than 12 000 candidates for solid lithium-ion conductor materials | 전도도 분류만 적용하면 1,408종이 남았지만, 안정성과 절연성 조건까지 만족한 고체전해질 후보는 21종이었다. |
| `kahle2020_ht_aimd_screening` | Kahle et al. 2020 | High-throughput computational screening for solid-state Li-ion conductors | 동결 격자 pinball 모형은 확산계수 값은 못 맞혔지만 순위는 맞혔고, FPMD 검증으로 신규 fast-ion conductor 다섯 종이 나왔다. |
| `honrao2021_interpretable_ml_sse_anode_coatings` | Honrao et al. 2021 | Discovery of novel Li SSE and anode coatings using interpretable machine learning and high-throughput multi-property screening | softBV 장벽과 grand-potential 창으로 MP의 Li 화합물을 걸러 음극 코팅 26종을 뽑고, GB 회귀와 SHAP·PFI로 장벽을 좌우하는 특징을 짚었다. |
| `kauwe2021_ml_materials_properties_dissertation_sparks` | Steven K. Kauwe 박사학위논문 2021 | Machine Learning of Materials Properties | ML은 DFT 데이터 밖의 상위 1% 물질을 분류로 상당 부분 찾아내지만, 처음 보는 원소와 도핑 앞에서는 약하다. |
| `zhao2021_hecs_descriptors_argyrodite_activation_energy` | Zhao et al. 2021 | Machine learning prediction of activation energy in cubic Li-argyrodites with hierarchically encoding crystal structure-based (HECS) descriptors | BVSE 라벨 50개를 HECS 기술자 32개로 PLS 회귀하면 음이온 평균 반경이 Ea를 가장 잘 설명한다. |
| `jun2022_argyrodite_ion_cage_size_descriptor` | Jun · Lee 2022 | Designing a descriptor for the computational screening of argyrodite-based solid-state superionic conductors: uniformity of ion-cage size | free anion 주위 Li 케이지 반지름의 표준편차가 작을수록 아지로다이트의 Li⁺ 전도도가 높다. |
| `sjolin2023_accelerated_workflow_antiperovskite_sse` | Sjølin et al. 2023 | Accelerated Workflow for Antiperovskite‐based Solid State Electrolytes | 대리 NEB는 CI-NEB의 상위 후보 집합을 싸게 재현했다. 다만 1317 조성 스크리닝이 남긴 14종은 모두 이미 알려진 물질이었다. |
| `kim2025_csp_metastable_edge_sharing_sse` | Kim et al. 2025 | Machine Learning-Assisted Crystal Structure Prediction of Solid-State Electrolytes Reveals Superior Ionic Conductivity in Metastable Edge-Sharing Phases | MTP 기반 CSP로 찾은 황화물 네 조성에서 준안정 edge-sharing 상이 가장 안정한 corner-sharing 상보다 600 K Li 확산계수가 크다. |
| `ma2025_active_learning_electrolyte_solvent_screening_anodefree` | Ma et al. 2025 | Active learning accelerates electrolyte solvent screening for anode-free lithium metal batteries | 가우스 과정 네 개를 합친 대리모델과 기대 개선 획득으로 일곱 라운드를 돌려 F5DEE와 비슷한 용량의 에테르 용매를 찾았다. |
| `aqib2026_multifidelity_active_learning_alloy_design` | Aqib et al. 2026 | A multi-fidelity active learning framework for accelerated alloy design | 모형 예측을 섞은 탐색은 원자료를 덜 조회하고도 기준값만 쓴 탐색과 같은 인바 계열 조성을 찾았다. |
| `basu2026_multifidelity_bandit_dopant_screening_funnel` | Basu 2026 | Accelerated Dopant Screening in Oxide Semiconductors via Multi-Fidelity Contextual Bandits and a Three-Tier DFT Validation Funnel | MF-OFUL은 DFT 호출 상당 부분을 대리모델로 대신했고, PBE+U와 이온완화 재채점은 PBE 단독의 정성적 오분류를 드러냈다. |
| `guan2026_lips_ternary_dpgen_calypso_csp_superionic` | Guan et al. 2026 | Unlocking a ternary sulfide superionic conductor with liquid-like dynamics via machine learning interatomic potential enabled structure search and phase diagram construction | Li₇P₁S₆에서 빠른 확산과 함께 나타난 저주파 진동을 원문은 액체 같은 리튬 운동의 징후로 해석했다. |
| `hu2026_foundation_model_surrogates_active_learning` | Hu, Dong, Feng, Hu & Hu 2026 | Foundation-Model Surrogates Enable Data-Efficient Active Learning for Materials Discovery | TabPFN을 대리모형으로 쓰면 최적점 탐색에 드는 추가 평가 수가 줄고, 원문은 그 원인을 정확도보다 불확실도 보정에서 찾는다. |
| `jain2026_ml_pipelines_solid_state_electrolyte_design` | Jain et al. 2026 | Machine learning pipelines for the design of solid-state electrolytes | 원문은 SSE 발견의 ML 파이프라인을 네 단으로 정리했고, 검토 측은 깔때기의 성능 회계가 비어 있다고 본다. |
| `jung2026_scalable_ai_dual_doped_lgps` | Jung et al. 2026 | Scalable AI-accelerated design of dual-doped LGPS electrolytes for next-generation solid-state batteries | ML 대리모형, DFT 전기화학 창, AIMD로 LGPS 이원도핑 후보를 네 종까지 좁혔지만 환원 한계는 모든 후보에서 같았다. |
| `liu2026_ab_site_substitution_high_entropy_perovskite_al` | Liu 2026 | Substitutional Effects at A- and B-Sites in High-Entropy ABO₃ Perovskites: Insights from Machine Learning-Accelerated Simulations and Active Learning | LaCoO₃의 A자리와 B자리를 따로 5원 고엔트로피화해 MLIP 라벨과 BNN 능동학습으로 조성-물성 지도를 만들었지만, 상 존재 판정은 없다. |
| `park2026_mattergen_fluoride_ion_electrolyte` | Park et al. 2026 | Generative Inverse Design of Solid-State Fluoride-Ion Electrolyte Candidates in Data-Sparse Chemical Space | Ehull만 조건으로 건 MatterGen과 다단 선별로 F⁻ 전해질 후보 Ni 불화물 다섯 종을 얻었으나 이온 수송은 확인하지 않았다. |
| `peng2026_ht_ml_magus_phonon_screening_li2y8br9_li_conductor` | Peng et al. 2026 | High-Throughput Discovery of Lithium-Ion-Conducting Solid Electrolytes through Machine Learning-Accelerated Structure Prediction and Phonon Screening | SevenNet으로 고른 세 후보 중 Li₂Y₈Br₉만 800 K 제일원리 분자동역학에서도 골격을 유지하며 Li 확산을 보였다. |
| `sun2026_ml_sulfur_additive_lnmo_graphite_bdtt` | Sun et al. 2026 | Screening “Cathode-Stable and Anode-Reactive” Sulfur-Based Additives for LiNi0.5Mn1.5O4\|\|Graphite Pouch Cells via a Machine Learning Approach | ML로 S=O가 HOMO를 낮춘다는 원리를 얻고 DFT로 BDTT를 골라 45 °C 파우치 유지율을 크게 올렸다고 보고하지만, 산화 쪽 검증은 없다. |
| `thakur2026_ht_fast_li_conductors_first_principles` | Thakur et al. 2026 | Novel fast Li-ion conductors for solid-state electrolytes from first-principles | Li 함유 실험 DB 항목을 구조 규칙, 밴드갭, pinball MD, FPMD 순으로 걸러 아홉 종을 냈지만 대리모형 검증과 저온 점은 약하다. |
| `therrien2026_obelix_li_sse_experimental_rt_conductivity_cif_dataset_ml_benchmark` | Therrien et al. 2026 | OBELiX: a curated dataset of crystal structures and experimentally measured ionic conductivities for lithium solid-state electrolytes | 원자 위치가 알려진 시험 항목에서도 조성·공간군·격자상수만 쓴 랜덤 포리스트가 그래프 신경망보다 실온 이온전도도를 더 잘 예측했다. |
| `tu2026_diffusion_descriptor_ml_li_sse_interface` | Tu et al. 2027 | A diffusion descriptor integrated machine learning approach toward the discovery of solid-state electrolytes for lithium metal batteries | 전해질을 얼린 싼 계산값을 기술자로 넣으면 계면 형성에너지와 장벽을 높은 R²로 맞히지만, 그 R²는 랜덤 분할 위의 값이다. |
