# 스크리닝 · 기술자 · 머신러닝

전해질 · 계면 · 장 `se-ml` · 논문 23편 · 읽기 카드 23편

> 고속 계산 스크리닝, 기술자 설계, 능동학습과 대리모형.

## 장 서문 — 싼 대리 계산은 값이 아니라 순위와 거르기까지 맡는다

*읽기 카드 19편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

고체전해질 후보를 계산으로 거르는 깔때기, 값싼 대리 계산과 구조 기술자, 능동학습 대리모형이 비싼 계산이나 실험을 얼마나 대신할 수 있는지가 이 묶음의 질문이다. [근거: Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`); Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`)]

지금까지의 답은 두 가지다. 싼 계산은 순위를 매기고 후보를 거르지만 절대값은 맞히지 못한다. 후보를 가장 많이 덜어내는 단은 전도도 예측이 아니라 안정성과 전기화학 창 게이트다. [근거: Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`); Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`)]

높게 보고된 예측 성능과 능동학습 절감은 무작위 분할이나 무작위 대조군 부재 같은 조건에 기대고 있다. 그래서 검토 측은 이 수치들이 새 화학계로 옮겨진다고 보지 않는다. [근거: Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`); Tu et al. 2027 (`tu2026_diffusion_descriptor_ml_li_sse_interface`); Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`); Ma et al. 2025 (`ma2025_active_learning_electrolyte_solvent_screening_anodefree`); Aqib et al. 2026 (`aqib2026_multifidelity_active_learning_alloy_design`)]

### 무엇이 후보를 거르나

여러 깔때기에서 후보를 가장 많이 줄인 단은 전도도 판정이 아니라 안정성과 전기화학 게이트였다. Sendek et al. 2017에서는 네 전제조건 게이트가 Li 화합물을 수만 단위에서 317종으로 줄였고, 분류기만 따로 걸면 훨씬 많은 후보가 남았다. Sjølin et al. 2023의 antiperovskite 깔때기에서는 hull 단이 가장 강한 필터였다. Jung et al. 2026에서는 DFT 전기화학 창 단계의 탈락률이 97.6 %였다. [근거: Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`)]

게이트의 순서와 문턱이 어떤 근거로 정해졌는지는 대부분 비어 있다. Jain et al. 2026은 여섯 단 깔때기의 순서 근거로 비용만 들었고, 검토 측은 리뷰가 옮긴 캠페인 대부분이 단별 입력 수와 통과 수를 밝히지 않았다고 본다. Honrao et al. 2021에서 LGPS는 E_hull 32 meV/atom으로 탈락했고, 아지로다이트 가운데서는 Li₆PS₅I만 통과했다. Kahle et al. 2020은 부분점유 구조를 입구에서 빼서 무질서 argyrodite와 큐빅 가넷 LLZO가 풀에 들어오지 못했다. Jung et al. 2026의 후보 21종과 pristine LGPS는 환원 한계가 모두 1.717 V로 같아, 창의 개선은 산화 쪽에서만 일어났다. [근거: Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`); Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`)]

### 싼 대리값의 쓸모

값싼 대리 계산은 절대값을 맞히지 못하고 순위만 지킨다는 결론이 서로 다른 방법에서 되풀이된다. Kahle et al. 2020의 pinball 모형은 FPMD 확산계수를 재현하지 못했다. 대신 pinball 상위 4분위의 FPMD 성공률이 71%여서 순위 분류기로는 쓸 수 있었다. Sjølin et al. 2023의 전하밀도 대리 NEB는 CI-NEB 대비 평균절대오차 73 meV를 냈고, 원문은 스케일 인자를 넣은 대가로 이 방법이 순위 매기기에 더 맞는다고 적었다. 검토 측은 이 오차가 같은 28종에 맞춘 적합잔차라고 본다. [근거: Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`)]

대리값으로 만든 예측도 등급 이상을 가르지 못한다는 판단이 붙어 있다. Fujimura et al. 2013은 고온 FPMD 기술자와 실험 전도도를 SVR로 이어 log σ 예측오차 0.373을 얻었다. 검토 측은 1위와 2위 차가 0.19 decade라 개별 순위는 분해되지 않는다고 본다. Honrao et al. 2021은 softBV 장벽을 이온전도도 추정에 쓰지 말라고 스스로 적었다. Tu et al. 2027은 전해질을 얼린 동결 계산이 완전 계산의 1/10 시간이면 된다고 적었고, 이 값을 기술자로 넣었다. [근거: Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`); Tu et al. 2027 (`tu2026_diffusion_descriptor_ml_li_sse_interface`)]

### 확산을 정하는 구조

확산을 좌우하는 1차 구조 인자로 논문마다 다른 기술자가 나왔다. Fujimura et al. 2013의 γ-LISICON 스크리닝에서 D₁₆₀₀은 격자 부피와 거의 무관했고 팔면체 Li 점유율 p_Oct가 1차 인자로 나왔다. Honrao et al. 2021의 장벽 회귀에서는 부격자 충전율 SPF가 PFI 0.31로 1위였다. Kim et al. 2025는 황화물 네 조성에서 준안정 edge-sharing 상이 가장 안정한 corner-sharing 상보다 600 K 확산계수가 크다고 적고, 그 차이를 dead volume으로 설명했다. 검토 측은 그 두 자릿수 차이가 네 조성 가운데 두 조성에서만 깨끗하다고 본다. [근거: Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`); Kim et al. 2025 (`kim2025_csp_metastable_edge_sharing_sse`)]

아지로다이트에서는 두 기술자가 서로 다른 라벨 위에서 나왔다. Zhao et al. 2021은 BVSE 라벨 50개를 회귀해 음이온 평균 반경을 1위로 꼽았고, Li 함량 관련 기술자는 모두 컷 아래였다. 검토 측은 BVSE가 Li⁺ 탐침 하나로 장벽을 구해 Li–Li 상관을 보지 못하므로, 이 결과가 물리가 아니라 라벨의 성질이라고 본다. Jun·Lee 2022는 AIMD로 케이지 반지름의 표준편차가 작을수록 전도도가 높다고 보였고, Cl 계열에서 할로겐 과잉으로 갈수록 σ가 3.82에서 29.04 mS/cm로 올랐다. 검토 측은 이 기술자가 조성 층위에서는 유효하지만 같은 조성 안의 배열 순위는 틀릴 수 있다고 본다. [근거: Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`); Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`)]

### 분할과 보고 성능

데이터를 어떻게 나누느냐가 보고 성능을 바꾼다는 규범이 이 묶음 전체에 깔려 있다. Kauwe 2021은 같거나 비슷한 데이터가 train과 test에 함께 들어가면 일반화 성능이 부풀려진다고 적었다. 같은 학위논문에서 학습에 없던 원소로 넘어가자 logistic 분류의 평균 PR-AUC가 0.79에서 0.54로 떨어졌다. Jain et al. 2026은 화학족을 통째로 빼는 LOGO-CV를 권고했지만, 검토 측은 이를 실제로 수행한 SSE 사례가 리뷰에 없다고 확인했다. [근거: Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`)]

높게 보고된 회귀 성능은 분할과 정의 조건을 붙여 읽어야 한다. Tu et al. 2027은 계면 형성에너지를 R² 0.99로 예측했다고 적었다. 검토 측은 이 값이 랜덤 분할, 잡음 없는 라벨, 입력에 든 라벨의 동결판 위에서 나왔다고 본다. Zhao et al. 2021의 시험 R² 0.820을 검토 측이 논문 정의대로 다시 계산하면 0.7661이다. 검토 측은 성분 선택에만 쓴 LOOCV Q² 0.65877을 가장 방어 가능한 일반화 수치로 본다. [근거: Tu et al. 2027 (`tu2026_diffusion_descriptor_ml_li_sse_interface`); Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`)]

### 능동학습의 이득

대리모형의 불확실도가 능동학습 성패를 가른다는 주장과 이를 흔드는 관찰이 함께 있다. Hu et al. 2026에서 TabPFN과 RF는 R²가 모두 0.18이었지만 평균 추가 평가 수는 39.9와 61.8로 갈렸고, 원문은 그 차이를 불확실도 보정에서 찾았다. Aqib et al. 2026에서는 GPR 사후분산과 실제 오차의 Spearman ρ가 −0.072였는데도 GPR 기반 능동학습이 RFV 기반보다 앞섰다. 검토 측은 Hu et al. 2026의 평균 절감이 TabPFN이 이긴 네 데이터셋의 값이고 랜덤 팔이 없다고 지적한다. [근거: Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`); Aqib et al. 2026 (`aqib2026_multifidelity_active_learning_alloy_design`)]

무작위 대조 없이 보고된 절감은 사람이 정한 설계 선택과 얽혀 있다. Ma et al. 2025는 일곱 라운드에 72개 화합물을 실측했고, 검토 측은 대리모델의 out-of-batch RMSE가 여섯 배치 모두 라벨 표준편차보다 컸다고 본다. 검토 측은 Aqib et al. 2026의 고정확도 평가 절감 대부분이 코드에 박힌 층 선택 확률 스케줄에서 나왔다고 본다. Basu 2026의 529후보 캠페인에서는 대리모델이 81%를 대신했지만, 8% 예산에서는 대리모델이 발동하지 않아 Random보다 나빴다. [근거: Ma et al. 2025 (`ma2025_active_learning_electrolyte_solvent_screening_anodefree`); Aqib et al. 2026 (`aqib2026_multifidelity_active_learning_alloy_design`); Basu 2026 (`basu2026_multifidelity_bandit_dopant_screening_funnel`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 전제조건 4게이트 통과 Li 화합물 수 | 317종 | Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`) |
| LGPS 이원도핑 DFT ECW 단 탈락률 | 97.6 % | Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`) |
| pinball 상위 4분위의 FPMD 성공률 | 71% | Kahle et al. 2020 (`kahle2020_ht_aimd_screening`) |
| S-NEB 대 CI-NEB 평균절대오차 | 73 meV | Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`) |
| γ-LISICON SVR log σ 예측오차 | 0.373 | Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`) |
| 아지로다이트 PLS 시험 R² 재계산 | 0.7661 | Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`) |
| Li 금속 계면 γf 예측 R², 랜덤 분할 | R² 0.99 | Tu et al. 2027 (`tu2026_diffusion_descriptor_ml_li_sse_interface`) |
| TabPFN 추가 평가 절감, GP 대비 | 평균 52% | Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`) |

### 아직 열린 문제

- 깔때기의 위음성은 어느 논문에서도 재지 않았다. Park et al. 2026은 MatterSim 문턱을 통과한 구조만 DFT로 돌렸고, Basu 2026은 수렴 실패가 만드는 거짓 음성을 감사하지 않았으며, Aqib et al. 2026의 저정확도 층은 아무 후보도 탈락시키지 않았다. 우리 1단계 깔때기도 UMA 문턱을 통과한 상위 후보만 DFT로 보므로 같은 약점을 진다. [근거: Park et al. 2026 (`park2026_mattergen_fluoride_ion_electrolyte`); Basu 2026 (`basu2026_multifidelity_bandit_dopant_screening_funnel`); Aqib et al. 2026 (`aqib2026_multifidelity_active_learning_alloy_design`)]
- 고온 계산에서 실온 전도도로 넘어가는 외삽이 믿을 만한지는 정해지지 않았다. Fujimura et al. 2013은 523 K 아래에서 실험 활성화에너지가 커지는 굴절을 질서화로 해석했고, 검토 측은 Jung et al. 2026의 Li₉P₃OS₁₁ 1위가 외삽에서만 생긴다고 본다. Jain et al. 2026은 확산 기구가 바뀌거나 상전이가 있으면 Arrhenius 외삽을 믿기 어렵다고 경고했고, Kim et al. 2025는 600 K 한 온도만 계산했다. [근거: Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`); Kim et al. 2025 (`kim2025_csp_metastable_edge_sharing_sse`)]
- 다면체 연결방식의 효과는 계열에 따라 엇갈린다. Kim et al. 2025의 edge-sharing 우위는 corner-sharing이 좋다는 Jun 2022 산화물 연구와 충돌한 채 남아 있어, 황화물 네 조성이라는 단서 없이는 일반화할 수 없다. [근거: Kim et al. 2025 (`kim2025_csp_metastable_edge_sharing_sse`)]
- 아지로다이트 기술자들은 우리 계에서 서로 다른 방향을 가리킨다. 우리 BVSE 실측에서는 comp1의 E_3D가 modelc보다 낮아 MD 순위와 정반대였다. 케이지 STD는 comp1에서 modelc로 갈 때 줄어 우리 F*와 같은 편에 서고 BVSE 채널 %와는 반대 방향이다. [근거: Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`); Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`)]

### 먼저 읽을 논문

1. Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`) — 전제조건 게이트와 소표본 분류기를 한 깔때기에 놓고 어느 쪽이 더 거르는지 보여 주는 출발점이다.
2. Kahle et al. 2020 (`kahle2020_ht_aimd_screening`) — MD 스크리닝의 확산계수 산정 규율과 대리 모형이 순위 분류기로만 쓰이는 이유를 함께 담고 있다.
3. Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`) — 분할과 누출의 규범, 처음 보는 원소 앞에서 무너지는 외삽을 정리해 뒤의 성능 수치를 읽는 기준이 된다.
4. Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`) — 아지로다이트 구조 기술자를 AIMD로 검증하면서 조성 층위와 배열 층위의 차이를 드러낸다.
5. Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`) — 능동학습 대리모형의 불확실도 논쟁과 랜덤 팔이 빠진 비교 설계의 한계를 한 번에 보여 준다.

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
