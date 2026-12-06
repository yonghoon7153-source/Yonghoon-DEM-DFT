# 스크리닝 · 기술자 · 머신러닝

전해질 · 계면 · 장 `se-ml` · 논문 19편 · 읽기 카드 19편

> 고속 계산 스크리닝, 기술자 설계, 능동학습과 대리모형.

## 장 서문 — 싼 대리값은 순위를 맞히지만 값은 맞히지 못한다

*읽기 카드 19편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-06 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

싼 기술자, 대리모형, 능동학습으로 비싼 계산이나 실험 앞에서 후보를 얼마나 믿을 만하게 거를 수 있는지가 공통 질문이다. [근거: Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`); Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`)]

여러 논문이 같은 결과에 닿는다. 대리모형은 값보다 순위를 맞히고, 깔때기를 실제로 좁히는 것은 안정성과 전기화학 게이트다. [근거: Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`); Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`)]

새 화학계에 일반화되는지, 능동학습이 무작위보다 나은지, 고온 외삽 전도도가 맞는지는 아직 검증되지 않았다. 대부분 랜덤 분할이나 대조 없는 설계 위에 서 있기 때문이다. [근거: Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`); Tu et al. 2027 (`tu2026_diffusion_descriptor_ml_li_sse_interface`); Ma et al. 2025 (`ma2025_active_learning_electrolyte_solvent_screening_anodefree`); Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`)]

### 무엇이 후보를 거르나

깔때기에서 후보를 가장 많이 줄이는 것은 전도도 모델이 아니라 안정성과 전기화학 게이트다. Sendek et al. 2017에서는 네 전제조건 게이트를 통과한 것이 317종이었다. 분류기만 쓰면 1,408종이 남았다. Sjølin et al. 2023에서는 hull 단이 가장 강한 필터였다. Jung et al. 2026에서는 DFT 전기화학 창 단계의 탈락률이 97.6 %였다. [근거: Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`)]

걸러낸 끝에 새 물질이 남는지는 깔때기마다 다르다. Sjølin et al. 2023의 최종 후보는 모두 이미 알려진 물질이었다. Kahle et al. 2020은 신규 fast-ion conductor 다섯 종을 찾았지만, 부분점유 구조를 입구에서 빼서 무질서 argyrodite와 큐빅 LLZO는 들어오지 못했다. Park et al. 2026의 깔때기에는 이온 수송 단이 없고, Honrao et al. 2021의 장벽은 경험적 softBV 값이다. 검토 측은 Jain et al. 2026 리뷰가 옮긴 열세 건의 캠페인 가운데 한 게이트라도 입력과 통과 수를 밝힌 것이 두 건뿐이라고 본다. [근거: Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`); Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Park et al. 2026 (`park2026_mattergen_fluoride_ion_electrolyte`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`)]

### 대리값은 순위까지

싼 대리모형이 값보다 순위를 맞힌다는 결과는 여러 방법에서 되풀이된다. Kahle et al. 2020의 pinball은 FPMD 확산계수를 정량 재현하지 못했다. 그래도 최상위 분위 후보의 71%가 FPMD에서 D(1000 K)>1e-7 cm²/s였다. Sjølin et al. 2023의 S-NEB는 CI-NEB 대비 MAE 73 meV를 냈고, 원문도 스케일 인자를 넣은 뒤로는 순위 매기기에 더 맞는다고 적었다. 검토 측은 이 값을 같은 표본에서 적합한 잔차로 본다. 또 CI-NEB 첫째인 Li₃SI가 S-NEB에서는 여섯째로 밀린다고 본다. [근거: Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`)]

구조 기술자도 조성 층위의 경향은 잡지만 세밀한 순위에서는 틀린다. Jun · Lee 2022는 케이지 반지름 STD가 작을수록 전도도가 높다고 보고했다. 검토 측도 순위상관 −0.72로 상관은 실재한다고 본다. 그러나 할로겐 과잉 아홉 조성군 중 네 곳에서는 STD가 가장 작은 배열이 가장 빠르지 않았다. 검토 측은 Fujimura et al. 2013의 SVR 지도를 log σ 오차 0.373 때문에 대여섯 등급으로만 읽어야 한다고 보고, Zhao et al. 2021에서 Li 기술자가 낮게 나온 것도 BVSE 라벨의 성질로 본다. [근거: Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`); Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`); Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`)]

### 검증 분할과 외삽

이 장에 나온 높은 R²는 상당수가 랜덤 분할에서 얻은 값이라, 새 화학계에서의 성능을 말해 주지 않는다. Tu et al. 2027은 γf를 R² 0.99로 예측했다. 검토 측은 이 값이 랜덤 분할, 잡음 없는 라벨, 입력 속 동결값이라는 조건 위에 있다고 본다. Zhao et al. 2021의 시험 R² 0.820은 검토 측이 정의대로 다시 계산하면 0.7661이고, 검토 측은 LOOCV Q² 0.65877을 가장 방어 가능한 수치로 본다. Jain et al. 2026은 LOGO-CV를 권하지만, 검토 측은 group-out 검증을 실제로 수행한 SSE 사례를 찾지 못했다. [근거: Tu et al. 2027 (`tu2026_diffusion_descriptor_ml_li_sse_interface`); Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`)]

외삽에서는 값의 공백보다 처음 보는 원소가 더 어렵다. Kauwe 2021에서 logistic 분류의 PR-AUC는 가장 흔한 원소를 뺀 조건에서 0.79에서 0.54로 떨어졌고, 이 값은 그림 판독값이다. 같은 학위논문은 같거나 비슷한 데이터가 train과 test에 함께 들어가지 않게 하라고 규정했다. Fujimura et al. 2013의 라벨 95점은 가중 없이 모은 문헌값이어서, 검토 측은 측정되지 않은 계열에 일반화되는지 검증되지 않았다고 본다. Sendek et al. 2017은 실측 σ가 한 자릿수 이상 흔들린다는 이유로 회귀 대신 분류를 택했다. Kauwe 2021에서도 분류가 회귀보다 위양성이 적었다. [근거: Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`); Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`); Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`)]

### 능동학습의 이득

능동학습이 무작위 탐색보다 낫다는 대조는 이 장의 어느 논문에도 깔끔하게 없다. Ma et al. 2025는 일곱 라운드에 걸쳐 72개 화합물을 시험했지만 랜덤 대조 arm이 없다. 검토 측이 다시 계산하면 out-of-batch RMSE가 여섯 배치 모두 라벨 표준편차보다 컸다. Hu et al. 2026은 TabPFN이 GP 대비 평균 52% 추가 평가를 줄였다고 적었다. 그러나 이 평균은 TabPFN이 이긴 네 데이터셋만의 값이고, 랜덤 팔도 없다. [근거: Ma et al. 2025 (`ma2025_active_learning_electrolyte_solvent_screening_anodefree`); Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`)]

이득의 크기는 저정확도 층이 얼마나 독립적이고 정확한지에 달려 있다. Aqib et al. 2026의 저정확도 층은 같은 라벨 일부로 학습한 GPR이다. 검토 측은 그래서 계통오차가 비싼 층과 어긋날 위험이 원리적으로 없고, 고정확도 43.6%는 코드에 박힌 스케줄의 결과라고 본다. Basu 2026에서는 대리모델이 전향 캠페인의 81%를 대신했지만, 8% 예산에서는 발동하지 않아 Random보다 나빴다. Hu et al. 2026은 우위의 원인을 정확도가 아니라 불확실도 보정에서 찾는다. LTC 농도특징에서 TabPFN과 RF의 R²는 둘 다 0.18이었고, NLL은 TabPFN이 3.22로 RF보다 낮았다. [근거: Aqib et al. 2026 (`aqib2026_multifidelity_active_learning_alloy_design`); Basu 2026 (`basu2026_multifidelity_bandit_dopant_screening_funnel`); Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`)]

### 고온 외삽과 확산

고온 MD 결과를 실온으로 외삽하는 관행은 여러 카드에서 의심받는다. Fujimura et al. 2013 원문은 x=0.75 조성에서 523 K 아래로 내려가면 실험 활성화에너지가 커진다고 적었다. 원문은 이를 ML을 도입한 근거로 삼았다. Jung et al. 2026이 보고한 Li₉P₃OS₁₁의 17.28 mS/cm는 Arrhenius 외삽값이다. 검토 측은 확산계수 선들이 중간 온도에서 교차하므로 이 물질의 1위가 외삽에서만 생긴다고 본다. Sendek et al. 2017의 Li₅B₇S₁₃ 실온 σ도 900 K 한 점에서 외삽한 추정이다. [근거: Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`); Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`); Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`)]

확산계수를 그대로 전도도로 읽는 것도 조심해야 한다. Kim et al. 2025는 σ를 계산하지 않았고, 검토 측은 단일 궤적에서 남는 주장이 corner와 edge의 이분법뿐이라고 본다. 검토 측은 Kahle et al. 2020의 질서형 Li₆PS₅I가 두 온도에서 D_Li가 사실상 같다는 점을 들어, cage 안 rattling을 D로 읽은 것으로 본다. Jain et al. 2026 원문도 확산 기구가 바뀌거나 상전이가 있으면 Arrhenius 외삽을 믿기 어렵다고 경고했다. [근거: Kim et al. 2025 (`kim2025_csp_metastable_edge_sharing_sse`); Kahle et al. 2020 (`kahle2020_ht_aimd_screening`); Jain et al. 2026 (`jain2026_ml_pipelines_solid_state_electrolyte_design`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| MP Li 함유 스크리닝 대상 수 | 12,831종 | Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`) |
| pinball 최상위 분위의 FPMD 성공률 | 71% | Kahle et al. 2020 (`kahle2020_ht_aimd_screening`) |
| antiperovskite S-NEB 대 CI-NEB MAE | 73 meV | Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`) |
| γ-LISICON SVR log σ 예측오차 | 0.373 | Fujimura et al. 2013 (`fujimura2013_ml_conductivity_origin`) |
| argyrodite PLS 시험 R² 재계산 | 0.7661 | Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`) |
| Li/SSE 계면 γf 예측(랜덤 분할) | R² 0.99 | Tu et al. 2027 (`tu2026_diffusion_descriptor_ml_li_sse_interface`) |
| LGPS 이원도핑 DFT ECW 탈락률 | 97.6 % | Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`) |
| TabPFN 추가 평가 절감(GP 대비) | 평균 52% | Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`) |

### 아직 열린 문제

- 싼 수송 기술자들은 같은 조성 쌍에서도 서로 다른 방향을 가리킨다. 우리 BVSE 실측에서는 comp1의 E_3D 0.2734가 modelc의 0.4785보다 낮아 MD 순위와 정반대였다. comp1에서 modelc로 갈 때 케이지 STD는 줄어 우리 F*와 같은 편에 서고 BVSE 채널 %와는 반대 방향을 가리킨다. 어느 기술자를 믿을지는 아직 정해지지 않았다. [근거: Zhao et al. 2021 (`zhao2021_hecs_descriptors_argyrodite_activation_energy`); Jun · Lee 2022 (`jun2022_argyrodite_ion_cage_size_descriptor`)]
- 싼 층을 게이트로 쓸 때 생기는 위음성은 어느 논문도 감사하지 않았다. 검토 측은 Park et al. 2026의 MatterSim parity가 문턱을 통과한 구조만 그렸다고 지적하고, Basu 2026은 수렴 실패가 만드는 거짓 음성을 감사하지 않았다고 지적한다. 우리 1단계 깔때기도 UMA 문턱을 통과한 상위 후보만 DFT로 보므로 같은 약점을 진다. [근거: Park et al. 2026 (`park2026_mattergen_fluoride_ion_electrolyte`); Basu 2026 (`basu2026_multifidelity_bandit_dopant_screening_funnel`); Aqib et al. 2026 (`aqib2026_multifidelity_active_learning_alloy_design`)]
- Kim et al. 2025의 edge-sharing 우위는 corner-sharing이 좋다는 Jun 2022 산화물 연구와 충돌한 채 남아 있다. 이 우위는 황화물 네 조성에 한정되며, 2자릿수 차이가 깨끗한 것은 그중 두 조성이다. [근거: Kim et al. 2025 (`kim2025_csp_metastable_edge_sharing_sse`)]
- 환원 한계 1.717 V가 도펀트 고유의 값인지는 정해지지 않았다. Jung et al. 2026에서는 21종과 pristine LGPS의 V_red가 모두 1.717 V였고, 우리 아지로다이트 계산에서도 같은 값이 나와 Li–P–S 분해 화학의 공통 계단으로 보인다. Honrao et al. 2021의 정의로 재면 우리 cathodic limit이 이 값에 해당한다는 것은 아직 잠정 증거다. [근거: Jung et al. 2026 (`jung2026_scalable_ai_dual_doped_lgps`); Honrao et al. 2021 (`honrao2021_interpretable_ml_sse_anode_coatings`)]

### 먼저 읽을 논문

1. Sendek et al. 2017 (`sendek2017_ml_screening_12k_conductors`) — 전제조건 게이트와 소표본 분류기를 잇는 깔때기의 원형이고, 무엇이 실제로 후보를 거르는지를 개수로 보여 준다.
2. Kahle et al. 2020 (`kahle2020_ht_aimd_screening`) — 대리모형이 값은 틀리고 순위만 맞힌 사례이며, 부분점유 구조를 빼서 생긴 공백도 함께 드러낸다.
3. Steven K. Kauwe 박사학위논문 2021 (`kauwe2021_ml_materials_properties_dissertation_sparks`) — 분할과 누출 규범, 처음 보는 원소 앞에서 성능이 떨어지는 외삽 실험을 담아 다른 논문의 R²를 읽는 기준이 된다.
4. Sjølin et al. 2023 (`sjolin2023_accelerated_workflow_antiperovskite_sse`) — 싼 장벽 대리값에 오차예산을 붙이려 한 시도와 그 한계를 한 편에서 볼 수 있다.
5. Hu, Dong, Feng, Hu & Hu 2026 (`hu2026_foundation_model_surrogates_active_learning`) — 능동학습에서 대리모형의 불확실도 보정이 평가 수를 좌우한다는 주장과 그 비교 설계의 구멍을 함께 보여 준다.

## 이 장의 논문 (19편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `fujimura2013_ml_conductivity_origin` | Fujimura et al. 2013 | Accelerated Materials Design of Lithium Superionic Conductors Based on First‐Principles Calculations and Machine Learning Algorithms | 1600 K FPMD 확산계수, 전이온도 Tc, 부피를 실험 전도도 95점과 SVR로 묶어 γ-LISICON의 373 K 전도도 지도를 그렸다. |
| `sendek2017_ml_screening_12k_conductors` | Sendek et al. 2017 | Holistic computational structure screening of more than 12 000 candidates for solid lithium-ion conductor materials | 실측 40종으로 학습한 5특징 로지스틱 회귀와 네 가지 물리 게이트로 Li 화합물 12,831종을 21종으로 좁혔고, 전제조건 게이트가 더 많이 걸렀다. |
| `kahle2020_ht_aimd_screening` | Kahle et al. 2020 | High-throughput computational screening for solid-state Li-ion conductors | 실험 구조 4,963종을 pinball MD와 FPMD로 걸러 신규 fast-ion conductor 다섯 종을 찾았고, pinball은 값이 아닌 순위만 맞혔다. |
| `honrao2021_interpretable_ml_sse_anode_coatings` | Honrao et al. 2021 | Discovery of novel Li SSE and anode coatings using interpretable machine learning and high-throughput multi-property screening | softBV 장벽과 grand-potential 창으로 MP의 Li 화합물을 걸러 음극 코팅 26종을 뽑고, GB 회귀와 SHAP·PFI로 장벽을 좌우하는 특징을 짚었다. |
| `kauwe2021_ml_materials_properties_dissertation_sparks` | Steven K. Kauwe 박사학위논문 2021 | Machine Learning of Materials Properties | ML은 DFT 데이터 밖의 상위 1% 물질을 분류로 상당 부분 찾아내지만, 처음 보는 원소와 도핑 앞에서는 약하다. |
| `zhao2021_hecs_descriptors_argyrodite_activation_energy` | Zhao et al. 2021 | Machine learning prediction of activation energy in cubic Li-argyrodites with hierarchically encoding crystal structure-based (HECS) descriptors | BVSE 라벨 50개를 HECS 기술자 32개로 PLS 회귀하면 음이온 평균 반경이 Ea를 가장 잘 설명한다. |
| `jun2022_argyrodite_ion_cage_size_descriptor` | Jun · Lee 2022 | Designing a descriptor for the computational screening of argyrodite-based solid-state superionic conductors: uniformity of ion-cage size | free anion 주위 Li 케이지 반지름의 표준편차가 작을수록 아지로다이트의 Li⁺ 전도도가 높다. |
| `sjolin2023_accelerated_workflow_antiperovskite_sse` | Sjølin et al. 2023 | Accelerated Workflow for Antiperovskite‐based Solid State Electrolytes | 대리 NEB는 CI-NEB의 상위 후보 집합을 싸게 재현했다. 다만 1317 조성 스크리닝이 남긴 14종은 모두 이미 알려진 물질이었다. |
| `kim2025_csp_metastable_edge_sharing_sse` | Kim et al. 2025 | Machine Learning-Assisted Crystal Structure Prediction of Solid-State Electrolytes Reveals Superior Ionic Conductivity in Metastable Edge-Sharing Phases | MTP 기반 CSP로 찾은 황화물 네 조성에서 준안정 edge-sharing 상이 가장 안정한 corner-sharing 상보다 600 K Li 확산계수가 크다. |
| `ma2025_active_learning_electrolyte_solvent_screening_anodefree` | Ma et al. 2025 | Active learning accelerates electrolyte solvent screening for anode-free lithium metal batteries | 가우스 과정 네 개를 합친 대리모델과 기대 개선 획득으로 일곱 라운드를 돌려 F5DEE와 비슷한 용량의 에테르 용매를 찾았다. |
| `aqib2026_multifidelity_active_learning_alloy_design` | Aqib et al. 2026 | A multi-fidelity active learning framework for accelerated alloy design | 세 방법이 모두 같은 Invar 조성에 닿지만, MFAL의 고정확도 절감은 코드에 박힌 확률 스케줄에서 나온다고 검토 측은 본다. |
| `basu2026_multifidelity_bandit_dopant_screening_funnel` | Basu 2026 | Accelerated Dopant Screening in Oxide Semiconductors via Multi-Fidelity Contextual Bandits and a Three-Tier DFT Validation Funnel | MF-OFUL은 DFT 호출 상당 부분을 대리모델로 대신했고, PBE+U와 이온완화 재채점은 PBE 단독의 정성적 오분류를 드러냈다. |
| `hu2026_foundation_model_surrogates_active_learning` | Hu, Dong, Feng, Hu & Hu 2026 | Foundation-Model Surrogates Enable Data-Efficient Active Learning for Materials Discovery | TabPFN을 대리모형으로 쓰면 최적점 탐색에 드는 추가 평가 수가 줄고, 원문은 그 원인을 정확도보다 불확실도 보정에서 찾는다. |
| `jain2026_ml_pipelines_solid_state_electrolyte_design` | Jain et al. 2026 | Machine learning pipelines for the design of solid-state electrolytes | 원문은 SSE 발견의 ML 파이프라인을 네 단으로 정리했고, 검토 측은 깔때기의 성능 회계가 비어 있다고 본다. |
| `jung2026_scalable_ai_dual_doped_lgps` | Jung et al. 2026 | Scalable AI-accelerated design of dual-doped LGPS electrolytes for next-generation solid-state batteries | ML 대리모형, DFT 전기화학 창, AIMD로 LGPS 이원도핑 후보를 네 종까지 좁혔지만 환원 한계는 모든 후보에서 같았다. |
| `liu2026_ab_site_substitution_high_entropy_perovskite_al` | Liu 2026 | Substitutional Effects at A- and B-Sites in High-Entropy ABO₃ Perovskites: Insights from Machine Learning-Accelerated Simulations and Active Learning | LaCoO₃의 A자리와 B자리를 따로 5원 고엔트로피화해 MLIP 라벨과 BNN 능동학습으로 조성-물성 지도를 만들었지만, 상 존재 판정은 없다. |
| `park2026_mattergen_fluoride_ion_electrolyte` | Park et al. 2026 | Generative Inverse Design of Solid-State Fluoride-Ion Electrolyte Candidates in Data-Sparse Chemical Space | Ehull만 조건으로 건 MatterGen과 다단 선별로 F⁻ 전해질 후보 Ni 불화물 다섯 종을 얻었으나 이온 수송은 확인하지 않았다. |
| `sun2026_ml_sulfur_additive_lnmo_graphite_bdtt` | Sun et al. 2026 | Screening “Cathode-Stable and Anode-Reactive” Sulfur-Based Additives for LiNi0.5Mn1.5O4\|\|Graphite Pouch Cells via a Machine Learning Approach | ML로 S=O가 HOMO를 낮춘다는 원리를 얻고 DFT로 BDTT를 골라 45 °C 파우치 유지율을 크게 올렸다고 보고하지만, 산화 쪽 검증은 없다. |
| `tu2026_diffusion_descriptor_ml_li_sse_interface` | Tu et al. 2027 | A diffusion descriptor integrated machine learning approach toward the discovery of solid-state electrolytes for lithium metal batteries | 전해질을 얼린 싼 계산값을 기술자로 넣으면 계면 형성에너지와 장벽을 높은 R²로 맞히지만, 그 R²는 랜덤 분할 위의 값이다. |
