# 디지털 트윈과 최적화

전극 미세구조 · 공정 · 장 `dem-twin` · 논문 11편 · 읽기 카드 11편

> 제조 사슬의 대리모형과 다목적 최적화.

## 장 서문 — 대리모형은 빠르지만 구조는 물리 계산이 다시 다듬는다

*읽기 카드 11편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-24*

제조 사슬의 물리 시뮬레이션을 대리모형으로 대신하고, 그 위에서 조성과 공정 조건을 고르는 방법이 이 장의 질문이다. 대상 공정은 슬러리, 건조, 압연, 압출이다. [근거: Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`); Sun et al. 2026 (`sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design`)]

구조체를 만드는 방법의 분류와 최적화 loop는 정리되었다. Duquesnoy et al. 2023은 합성데이터에서 실험 확인까지 사슬을 닫았다. [근거: Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Choi 2024 (`choi2024_digital_twin_review_echem`); Kim et al. 2024 (`kim2024_digital_twin_acsenergyletters`)]

시간 대리모형은 겹침을 푸는 물리 계산에 다시 기댄다. 검토 측은 가속 배수와 일반화 주장의 상당수를 원문 보고보다 약하게 본다. [근거: Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`); Sun et al. 2026 (`sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design`)]

### 구조체를 만드는 두 길

디지털 트윈 전극의 3D 구조는 하향식과 상향식으로 나뉜다. 하향식은 영상에서 구조를 재구성하고, 상향식은 설계 파라미터에서 구조를 생성한다. Kim et al. 2024와 Choi 2024는 같은 분류를 쓰고, 상향식 도구로 DEM과 FVM을 들었다. 검토 측은 두 총설의 상향식에 확률적 생성까지 들어 있어, 압축 물리로 구조를 만드는 방식과 구별해야 한다고 본다. 두 총설은 정량 수치를 새로 내지 않아 분류와 어휘의 근거로만 쓰인다. [근거: Choi 2024 (`choi2024_digital_twin_review_echem`); Kim et al. 2024 (`kim2024_digital_twin_acsenergyletters`)]

상향식 안에서도 구조를 만드는 물리의 깊이는 논문마다 다르다. Park et al. 2020은 압축을 계산하지 않고, GeoDict에서 규칙에 따라 NCM711, LPSCl, NBR 입자를 놓았다. 검토 측은 Duquesnoy et al. 2023의 캘린더링 DEM을 형상 소성이 없는 구 압축으로 본다. Galvez-Aranda et al. 2024는 압연 롤을 평면 프레스로 근사했고, 압축 정도를 압력이 아닌 두께 감소율 CD로 나타냈다. Wang et al. 2027은 BIB-SEM 영상의 질감을 학습한 생성기로 부피 하나를 재구성했다. [근거: Park et al. 2020 (`park2020_digitaltwin_assb_foundational`); Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`)]

### 프레임 건너뛰기의 실체

제조 단계의 시간 대리모형 세 편은 물리 궤적의 프레임을 건너뛴다. 건너뛴 구조는 물리 계산이 다시 다듬는다. Galvez-Aranda et al. 2024의 1D-CNN은 직전 세 프레임으로 다음 복셀 격자를 낸다. 이 모형에서 상 경계 접촉면적의 오차가 가장 컸고, 최대 16.76 %였다. Galvez-Aranda et al. 2025에서는 입자별 CNN이 이웃 좌표 없이 다음 좌표를 예측하고, 짧은 실제 DEM이 겹침을 푼다. [근거: Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`)]

검토 측은 구조를 실제로 만드는 쪽이 물리 계산이라고 본다. Galvez-Aranda et al. 2025의 Test I에서 porosity 오차는 nDEM 0에서 59.7 %였고, nDEM 5000에서 3.9 %였다. 검토 측은 이 결과를 근거로 물리 투영자가 구조를 만든다고 판단한다. Vijay et al. 2025의 예측 구조도 겹침 탓에 CGMD 평형화 한 스텝을 거쳐야 했다. 검토 측은 이 예측이 구조 완화가 아니라 아핀 축소를 재현했다고 본다. [근거: Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`)]

보고된 가속 배수는 셈에 넣는 비용에 따라 크게 줄어든다. Galvez-Aranda et al. 2025의 본문 배수는 14.25×다. 검토 측은 시드 프레임 DEM 비용을 넣은 end-to-end 가속을 4.77×로 계산했다. 검토 측은 Galvez-Aranda et al. 2024의 확산도와 τ에 별도 솔브가 필요하다고 지적하며, 채점 방식에 따라 가속 주장이 성립하지 않을 수 있다고 보지만 단정하지는 않는다. Vijay et al. 2025는 가속 배수를 제시하지 않았고, 검토 측이 유도한 상한은 사슬 전체 ≈1.10–1.13×다. [근거: Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`)]

### 조성과 층이 바꾸는 성능

복합양극 조성의 상한은 이온 경로가 끊기는 지점에서 정해진다. Park et al. 2020의 디지털트윈 전극에서는 NCM이 늘수록 유효 전자 전도도가 올랐다. 반대로 유효 이온 전도도와 접촉 면적은 떨어졌다. NCM 90 wt%에서는 LPSCl dead particle이 seed에 따라 6.16%에서 19.82%로 늘었고, 원문은 NCM 60–80 wt%를 적절한 설계 범위로 결론지었다. 검토 측은 tortuosity 값이 보고되지 않았고 LPSCl 고유 전도도 식의 출처가 불분명해, 이 결과를 추세와 자릿수 수준으로만 쓸 수 있다고 본다. [근거: Park et al. 2020 (`park2020_digitaltwin_assb_foundational`)]

Chouchane et al. 2024는 입자별 이용률을 학습한 모델로 바꿀 층을 골랐다. 대상은 액체 전해액으로 방전한 건식 NMC811 후막이다. SHAP에서는 전해액 경로의 굴곡도와 입자 부피가 가장 크게 기여했다. 집전체 쪽에만 분쇄 입자를 섞자 1C 평균 방전 비용량이 38 mAh/g에서 86 mAh/g로 늘었다. 계산에서 늘어난 폭은 11%였고, 검토 측은 계산이 방향은 맞혔지만 실험의 약 125% 증가 폭까지 재현하지는 않았다고 본다. [근거: Chouchane et al. 2024 (`chouchane2024_dry_thick_electrode_fem_ml_rate_capability`)]

### 대리모형 위의 역설계

제조 입력을 고르고 확인하는 닫힌 loop는 Duquesnoy et al. 2023에서 완성되었다. 이 연구는 CGMD 슬러리, 건조, DEM 캘린더링으로 174 제조조건의 합성데이터를 만들었다. 그 위에 SISSO 해석식을 세우고 베이지안 다목적최적화를 돌렸다. BO가 고른 최적조건은 AM% 90.4, CD% 28.4로, 범위의 끝이 아닌 균형점이었다. 대상이 액체 전해질 LIB 습식 양극이고 σ_e를 실험으로 재지 않았으므로, 옮겨 쓸 수 있는 것은 최적화 loop 방법론까지다. [근거: Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`)]

Sun et al. 2026은 같은 꼴의 사슬을 건식 전극 압출 DEM에 적용했다. 81 경우로 회귀 대리모형을 세웠고, 역설계 최적점을 DEM으로 다시 돌린 상대 오차는 1.10–8.08 %였다. 검토 측은 시험 집합이 독립으로 보이지 않고 검증 런이 목표마다 하나뿐이라고 본다. σ_BC 최대화의 최적점은 입력 상자의 꼭짓점이어서, 검토 측은 이 검증을 외삽 점의 검증으로 본다. 우리는 마지막 구간 평균, 출력별 IQR, 최적점 DEM 재검증의 사슬을 옮겨 쓰되 숫자는 옮기지 않는다. [근거: Sun et al. 2026 (`sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design`)]

### 기준선과 검증의 독립성

단순 기준선을 함께 둔 논문에서는 ML이 맡는 몫이 작게 드러난다. Wang et al. 2027에서 CBD-기공 분율 φ 하나의 이차식은 5 분할 평균 R² 0.905 ± 0.003이었다. 이는 GNN의 0.880 ± 0.013보다 높다. Vijay et al. 2025의 Slurry-NN은 RDF Fréchet 거리에서 아홉 칸 중 일곱 칸을 이겼다. 그러나 ASSB AM–AM에서는 거리가 0.564로 아핀 기준선 0.314보다 컸다. [근거: Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`); Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`)]

검증 자료가 학습 자료와 얼마나 떨어져 있는지는 여러 논문에서 확인되지 않았다. Wang et al. 2027의 1000개 조각은 모두 재구성 부피 하나에서 나왔고, 원문도 부피 사이 일반화를 보이지 않는다고 적었다. Chouchane et al. 2024는 검증 자료를 전극 단위로 분리했는지 확인되지 않아, 검토 측은 평균 상대오차 7.3%를 새 전극의 오차로 볼 수 없다고 본다. Sun et al. 2026의 시험 R²도 검토 측은 쓰지 않고 CV-R²만 쓴다. Hollmann 2025의 TabPFN은 10,000행·500특징 이하의 표 데이터에서 튜닝된 GBDT를 앞섰지만, 원문은 훈련 범위 밖 외삽이 여전히 취약하다고 적었다. [근거: Chouchane et al. 2024 (`chouchane2024_dry_thick_electrode_fem_ml_rate_capability`); Hollmann 2025 (`hollmann2025_tabpfn_tabular_foundation_model`); Sun et al. 2026 (`sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design`); Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LPSCl dead particle 최대, NCM 90 wt% | 19.82% | Park et al. 2020 (`park2020_digitaltwin_assb_foundational`) |
| BO 최적 AM%, NMC111 습식 양극 | 90.4 | Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`) |
| 이층 건식 후막 1C 평균 방전 비용량 | 86 mAh/g | Chouchane et al. 2024 (`chouchane2024_dry_thick_electrode_fem_ml_rate_capability`) |
| 압연 DL 접촉면적 최대 오차 | 16.76 % | Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`) |
| 건조 하이브리드 본문 가속 배수 | 14.25× | Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`) |
| ASSB AM–AM RDF Fréchet 거리, 예측 | 0.564 | Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`) |
| 압출 DEM V_f 역설계 재검증 오차 | 4.54 % | Sun et al. 2026 (`sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design`) |
| φ 이차식 기준선 5 분할 평균 R² | 0.905 ± 0.003 | Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`) |

### 아직 열린 문제

- 압력 축에서 복합양극 미세구조를 예측하는 대리모형은 아직 없다. Galvez-Aranda et al. 2024는 압축을 CD %로 나타냈고, Galvez-Aranda et al. 2025에는 압력이나 응력 변수가 없다. Vijay et al. 2025의 ASSB 계산은 슬러리 단계에서 멈춘다. Park et al. 2020도 압력 변화를 다루지 않았다. [근거: Park et al. 2020 (`park2020_digitaltwin_assb_foundational`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`)]
- 대리모형의 외삽과 일반화는 출판된 수치로 확인되지 않는다. 검토 측은 Galvez-Aranda et al. 2025의 94/6 heat map이 학습 조성 heat map의 행 치환 복사본이라고 본다. Wang et al. 2027의 결과는 부피 하나 안의 것이다. Sun et al. 2026의 σ_BC 최적점은 검토 측이 외삽 점으로 본다. [근거: Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Sun et al. 2026 (`sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design`); Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`)]
- 시뮬레이션과 실험의 일치가 어디까지 독립 검증인지 정해지지 않았다. Park et al. 2020은 tortuosity 값과 산출법을 적지 않았다. 검토 측은 LPSCl 고유 전도도 식이 자기 실측에 맞춘 것이라면 이온 쪽 일치가 일부 순환이라고 본다. Galvez-Aranda et al. 2024가 상속한 τ 실험 검증도, 검토 측은 µ-XCT τ에 맞춰 고른 후처리 인자 때문에 독립 검증이 아니라고 본다. [근거: Park et al. 2020 (`park2020_digitaltwin_assb_foundational`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`)]

### 먼저 읽을 논문

1. Kim et al. 2024 (`kim2024_digital_twin_acsenergyletters`) — 하향식과 상향식 분류, 숨겨진 미세구조 파라미터의 어휘를 동료심사 총설로 먼저 잡는다.
2. Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`) — 합성데이터, 대리모형, 다목적최적화, 실험 확인을 한 loop로 닫은 기준형이다.
3. Park et al. 2020 (`park2020_digitaltwin_assb_foundational`) — 우리 DEM+MPM과 같은 LiNbO₃ 코팅 NCM711, LPSCl, NBR 계이고 조성축도 같아 AM:SE sweep의 교차검증 대상이다.
4. Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`) — 프레임을 건너뛰고 짧은 DEM으로 되돌리는 구조와 가속 배수 셈법의 함정을 함께 보여 준다.
5. Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`) — 조성 하나의 이차식이 GNN을 앞서는 사례로, 기준선을 함께 두는 검증 규율을 보여 준다.

## 이 장의 논문 (11편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `park2020_digitaltwin_assb_foundational` | Park et al. 2020 | Digital Twin‐Driven All‐Solid‐State Battery: Unraveling the Physical and Electrochemical Behaviors | 규칙기반 3D 디지털트윈 전극으로 NCM 60–80 wt%가 적절하고 90 wt%에서는 LPSCl 이온 경로가 끊긴다는 것을 보였다. |
| `duquesnoy2023_ml_multiobjective_manufacturing_optimization` | Duquesnoy et al. 2023 | Machine learning-assisted multi-objective optimization of battery manufacturing from synthetic data generated by physics-based simulations | 제조 시뮬레이션 합성데이터에 SISSO 대리모델과 베이지안 다목적최적화를 얹어 NMC111 양극의 균형 제조조건을 찾고 실험으로 확인했다. |
| `choi2024_digital_twin_review_echem` | Choi 2024 | Choi 2024 (E.Chem 매거진 총설, Vol.16 No.1) — 디지털 트윈 모델링·시뮬레이션 우리 DEM+MPM의 top-down/bottom-up POSITIONING을 NAMING하는 framework 리뷰 | 배터리 디지털 트윈은 미세구조의 숨겨진 파라미터를 찾는 도구이고, 3D 구조체는 하향식과 상향식 두 방법으로 만든다. |
| `chouchane2024_dry_thick_electrode_fem_ml_rate_capability` | Chouchane et al. 2024 | Improved Rate Capability for Dry Thick Electrodes through Finite Elements Method and Machine Learning Coupling | 건식 후막의 집전체 쪽에만 분쇄 입자를 섞자 반쪽전지의 1C 평균 방전 비용량이 38 mAh/g에서 86 mAh/g로 늘었다. |
| `galvezaranda2024_time_dependent_dl_calendering_microstructure` | Galvez‐Aranda et al. 2024 | Time‐Dependent Deep Learning Manufacturing Process Model for Battery Electrode Microstructure Prediction | 직전 세 프레임으로 다음 복셀 격자를 내는 1D-CNN이 DEM 압연을 재현하지만, 계면 오차가 가장 크고 추론 방식은 적혀 있지 않다. |
| `kim2024_digital_twin_acsenergyletters` | Kim et al. 2024 | Digital Twin Battery Modeling and Simulations: A New Analysis and Design Tool for Rechargeable Batteries | 디지털 트윈의 3D 구조 생성을 top-down 재구성과 bottom-up 형성으로 나누고, 숨겨진 미세구조 파라미터와 성능의 연결을 정리한 총설이다. |
| `galvezaranda2025_paml_vgg16_dem_slurry_drying` | Galvez-Aranda et al. 2025 | Physics-Assisted Machine Learning for the Simulation of the Slurry Drying in the Manufacturing Process of Battery Electrodes: A Hybrid Time-Dependent VGG16-DEM Model | 입자별 CNN이 건조 DEM 프레임을 통째로 건너뛰고, 수천 step의 실제 DEM이 겹침을 풀어 구조를 만든다. |
| `hollmann2025_tabpfn_tabular_foundation_model` | Hollmann 2025 | Hollmann 2025 — TabPFN: 소데이터 표형(tabular) 파운데이션 모델 (Nature) | 합성 데이터셋으로 사전학습한 TabPFN은 경사하강 없이 한 번의 forward pass로 소규모 표 데이터에서 튜닝된 GBDT를 능가한다. |
| `vijay2025_hybrid_cgmd_dl_slurry_microstructure` | Vijay et al. 2025 | A hybrid modelling approach coupling physics-based simulation and deep learning for battery electrode manufacturing simulations | CGMD 슬러리 앞 10 프레임으로 평형 좌표를 예측하는 Slurry-NN을 넣어도 점도와 압연 공극률은 순수 물리 계산과 비슷했다. |
| `sun2026_ml_surrogate_dem_extrusion_lhs_inverse_design` | Sun et al. 2026 | Machine learning surrogate modeling of materials extrusion for lithium-ion battery electrode dry manufacturing | LHS로 뽑은 압출 DEM 81 경우에 회귀 대리모형을 세워 역설계했고 DEM 재검증 오차는 1.10–8.08 %였지만 검증 강도는 낮다. |
| `wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn` | Wang et al. 2027 | Accelerating NCM811 cathode effective bulk-modulus prediction for lithium-ion batteries: A geometry-reduction-based graph neural network | Mapper-DFS 그래프 GNN은 3D CNN보다 계산 시간을 크게 줄였지만, CBD-기공 분율 하나의 이차식이 GNN보다 K를 더 잘 맞췄다. |
