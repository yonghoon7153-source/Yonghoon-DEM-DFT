# 디지털 트윈과 최적화

전극 미세구조 · 공정 · 장 `dem-twin` · 논문 10편 · 읽기 카드 10편

> 제조 사슬의 대리모형과 다목적 최적화.

## 장 서문 — 제조 사슬 대리모형은 계산을 줄이지만 구조와 검증은 물리에 기댄다

*읽기 카드 10편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

디지털 트윈은 가상 미세구조에서 유효 전도도, 접촉 면적, 고립 입자처럼 실험으로 재기 어려운 구조물성을 계산한다. [근거: Kim et al. 2024 (`kim2024_digital_twin_acsenergyletters`); Park et al. 2020 (`park2020_digitaltwin_assb_foundational`)]

제조 사슬을 물리로 푸는 계산이 비싸서, 연구들은 그 계산이 만든 데이터로 대리모형을 학습해 공정 조건을 고르거나 궤적을 건너뛴다. [근거: Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`)]

대리모형으로 고른 설계는 실험에서 방향이 확인됐지만, 가속과 구조 재현의 주장은 검토 측 판단에서 줄어든다. [근거: Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Chouchane et al. 2024 (`chouchane2024_dry_thick_electrode_fem_ml_rate_capability`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`)]

### 구조를 만드는 길

Kim et al. 2024와 그 한국어 총설판인 Choi 2024는 3D 구조를 만드는 길을 영상에서 재구성하는 하향식과 설계 파라미터에서 생성하는 상향식으로 나눈다. 검토 측은 Choi 2024가 동료심사를 거치지 않은 매거진 총설이어서 분류와 어휘의 근거로만 쓴다고 본다. 두 총설은 10⁻⁴ m 수준의 전극 스케일에서 입자 사이 상호작용과 압축 하 형상 변화를 푸는 도구로 DEM과 FVM을 든다. 검토 측은 상향식에 확률적 생성도 들어가므로, 압축 역학으로 구조를 만드는 방식은 그 안의 한 하위유형으로 구별해야 한다고 본다. 우리 DEM+MPM은 이 분류에서 확률적 배치가 아니라 압축 역학으로 구조를 만드는 하위유형에 든다. [근거: Kim et al. 2024 (`kim2024_digital_twin_acsenergyletters`); Choi 2024 (`choi2024_digital_twin_review_echem`)]

구조를 직접 만든 연구들은 규칙 배치, 영상 기반 재구성, 공정 물리 사슬 가운데 하나를 쓴다. Park et al. 2020은 압축을 계산하지 않고 PSA와 SEM 자료로 입자를 규칙에 따라 놓았고, LPSCl은 NCM 사이 간극에 넣었다. Chouchane et al. 2024는 영상에서 추출한 실제 입자 형상을 배치했고, Wang et al. 2027은 BIB-SEM 영상에서 질감 손실로 학습한 생성기로 부피를 재구성했다. Duquesnoy et al. 2023과 Vijay et al. 2025는 슬러리 CGMD에서 압연 DEM까지 이어지는 물리 사슬에서 구조를 얻는다. Park et al. 2020의 방식은 porosity를 최소로 가정해, 우리가 압력에서 SE를 소성 유동시켜 porosity를 계산하는 접근과 구분된다. [근거: Park et al. 2020 (`park2020_digitaltwin_assb_foundational`); Chouchane et al. 2024 (`chouchane2024_dry_thick_electrode_fem_ml_rate_capability`); Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`); Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`)]

### 프레임 건너뛰기

세 편의 시간 대리모형은 압연, 건조, 슬러리 궤적의 프레임을 신경망으로 건너뛴다. Vijay et al. 2025의 Slurry-NN은 슬러리 궤적 앞 절반으로 평형 프레임의 좌표를 예측하지만, 그 구조는 CGMD 평형화 한 스텝을 거쳐야 NEMD에 들어갔다. Galvez-Aranda et al. 2025에서는 입자별 CNN의 예측에 겹침이 남아, 이어지는 실제 DEM step이 구조를 되돌린다. 그 학습 조성에서 porosity 오차는 nDEM 0에서 59.7 %, nDEM 5000에서 3.9 %였다. 검토 측은 이 모형에서 구조를 만드는 것이 물리 투영자라고 본다. [근거: Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`)]

보고된 가속은 대리모형 밖에서 돌려야 하는 물리 계산을 넣으면 줄어든다고 검토 측은 본다. Galvez-Aranda et al. 2025는 본문에서 14.25×를 보고했지만, 검토 측은 먼저 DEM으로 돌려야 하는 시드 프레임 비용을 넣으면 4.77×라고 계산했다. Vijay et al. 2025는 가속 배수를 제시하지 않았고, 검토 측이 유도한 상한은 사슬 전체 ≈1.10–1.13×다. Galvez‐Aranda et al. 2024의 CNN은 직전 세 프레임에서 다음 복셀 격자를 내지만, 검토 측은 추론 때 그 입력을 어디서 얻는지 적혀 있지 않다고 본다. 검토 측은 매 프레임 실제 DEM을 입력으로 먹였다면 그 가속이 대리모형 가속이 아니라고 보되, 단정하지는 않는다. [근거: Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`)]

### 기준선과 ML의 몫

단순 기준선과 견주면 신경망이 더한 정확도는 작거나 확인되지 않았다. Wang et al. 2027에서는 CBD-기공 분율 φ 하나의 이차식이 R² 0.905 ± 0.003으로 GNN의 0.880 ± 0.013을 앞섰다. GNN의 보탬은 같은 φ인데 K가 다른 조각을 가르는 데서 나왔다. Vijay et al. 2025의 Slurry-NN은 RDF 아홉 칸 중 일곱 칸에서 아핀 스케일 기준선을 이겼지만, 검토 측은 아핀 축소를 재현한 것으로 본다. Galvez-Aranda et al. 2025의 기준선은 DEM 보정을 걸지 않은 팔 하나뿐이었다고 검토 측은 지적한다. [근거: Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`)]

조성 기준선이 대부분을 설명하고 ML은 잔차만 보탠다는 결론은, σ는 법칙이 맡고 ML은 구조 입력을 맡는 우리 예측기의 분업과 같은 교훈이다. Wang et al. 2027도 이차식 위에 GNN 잔차를 얹는 구조를 미래 과제로 제안했다. Hollmann 2025의 TabPFN은 10,000행·500특징 이하의 표 데이터에서 튜닝한 GBDT보다 높은 점수를 몇 초 만에 냈다. 같은 논문은 TabPFN이 외삽에 취약하고 해석가능성을 보장하지 않는다고 적었다. 우리는 TabPFN을 물리 스케일링 법칙의 대체가 아니라 빠른 베이스라인과 물리식이 놓친 잔차 신호 탐색에 쓴다. [근거: Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`); Hollmann 2025 (`hollmann2025_tabpfn_tabular_foundation_model`)]

### 최적화가 고른 설계

두 편의 설계 계산은 한 물성을 올리면 다른 물성이 떨어져, 범위의 끝이 아닌 조건을 골랐다. Duquesnoy et al. 2023에서 한 물성만 극대화한 조건은 다른 물성을 잃어, 저-tortuosity 조건은 σ_e가 급락하고 고밀도 조건은 active surface가 급감했다. Park et al. 2020에서는 NCM이 늘수록 유효 전자 전도도가 오르고 유효 이온 전도도와 접촉 면적이 떨어졌다. NCM 90 wt%에서는 LPSCl 망이 끊겨 유효 이온 전도도를 계산할 수 없었다. 원문은 고립 입자를 최소로 하는 NCM 60–80 wt%를 적절한 설계 범위로 결론지었다. [근거: Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Park et al. 2020 (`park2020_digitaltwin_assb_foundational`)]

계산이 고른 설계로 실제 전극을 만든 두 편에서 실험은 방향을 확인했다. Duquesnoy et al. 2023에서 반올림한 최적조건으로 만든 전극의 tortuosity와 porosity는 모델 예측과 대체로 맞았다. Chouchane et al. 2024는 입자 이용률 예측에 가장 크게 기여한 굴곡도 대신 집전체 쪽 층의 입도를 바꿨다. 그 반쪽전지의 1C 평균 방전 비용량은 단층의 38 mAh/g에서 이층의 86 mAh/g로 늘었다. 같은 비교의 계산 증가 폭은 11%여서, 검토 측은 계산이 방향은 맞혔지만 실험의 증가 폭까지 재현하지는 않았다고 본다. [근거: Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Chouchane et al. 2024 (`chouchane2024_dry_thick_electrode_fem_ml_rate_capability`)]

### 고체전지로 옮기기

대리모형과 최적화 연구 대부분은 액체 전해질 LIB 전극을 다뤄, 값과 추세를 고체전지로 그대로 옮기지 못한다. Duquesnoy et al. 2023의 tortuosity는 pore 이온 proxy여서, 압밀에 따른 이온 수송 추세를 ASSB로 옮기면 부호가 반대가 된다. Chouchane et al. 2024가 쓴 전해액 경로의 굴곡도도 액체 기공의 양이어서, 전고체 양극에서는 고체전해질의 연결성과 활물질과의 접촉면을 따로 정의해야 한다. Park et al. 2020은 이온 경로를 LPSCl 망의 연결로 다뤘고, NCM 90 wt%에서 LPSCl 고립 입자는 seed에 따라 6.16%에서 19.82%까지 늘었다. Vijay et al. 2025는 ASSB 슬러리도 시험했지만 슬러리 단계에서 멈춰 압연 공극률이 없다. [근거: Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Chouchane et al. 2024 (`chouchane2024_dry_thick_electrode_fem_ml_rate_capability`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`); Park et al. 2020 (`park2020_digitaltwin_assb_foundational`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`)]

고체전지 성능을 가르는 접촉 면적은 압연 대리모형이 가장 부정확하게 낸 양이다. Choi 2024는 고체전해질이 입자 packing 제한으로 접촉 면적이 줄어 반응 표면적과 전자, 이온 연결성이 떨어진다고 적었다. Park et al. 2020은 NCM이 늘 때 저율에서도 비용량이 준 것을 접촉 면적 감소 탓으로 보았다. Galvez‐Aranda et al. 2024에서 상 경계 접촉면적은 최대 16.76 %의 오차로 가장 부정확했다. 우리가 재는 접촉면적과 협착도 계면 쪽 양이어서, 이 구조의 대리모형을 쓰면 우리 축에서 가장 크게 틀릴 수 있다. [근거: Choi 2024 (`choi2024_digital_twin_review_echem`); Park et al. 2020 (`park2020_digitaltwin_assb_foundational`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| NCM 90 wt% 전극 LPSCl 고립 입자 최대 | 19.82% | Park et al. 2020 (`park2020_digitaltwin_assb_foundational`) |
| NMC111 양극 BO 최적 AM% | 90.4 | Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`) |
| NMC811 이층 반쪽전지 1C 평균 비용량 | 86 mAh/g | Chouchane et al. 2024 (`chouchane2024_dry_thick_electrode_fem_ml_rate_capability`) |
| NMC111 압연 CNN 접촉면적 최대 오차 | 16.76 % | Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`) |
| NMC111 건조 하이브리드 가속(본문) | 14.25× | Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`) |
| NMC111 건조 시드 포함 가속(검토 측) | 4.77× | Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`) |
| ASSB 슬러리 AM–AM 예측 Fréchet 거리 | 0.564 | Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`) |
| NCM811 체적탄성률 φ 이차식 기준선 R² | 0.905 ± 0.003 | Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`) |

### 아직 열린 문제

- 압력 축에서 구조를 내는 대리모형은 아직 없다. Galvez‐Aranda et al. 2024와 Duquesnoy et al. 2023은 압축을 두께 감소율 CD로 나타냈고, Galvez-Aranda et al. 2025에는 압력이나 응력 변수가 없다. Park et al. 2020도 압력 변화를 다루지 않았다. 우리 압밀은 플래튼 정지 프레임이 물리가 아니어서, 대리모형의 축은 TF가 아니라 wallP여야 한다. [근거: Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Park et al. 2020 (`park2020_digitaltwin_assb_foundational`)]
- 학습 범위 밖에서 대리모형이 버티는지는 연구마다 다르게 나왔다. Vijay et al. 2025의 위치 MeanAE는 다른 화학계로 옮겨도 거의 나빠지지 않았다. Galvez-Aranda et al. 2025의 외삽 조성 RDF R²는 0.8 근처였고, 검토 측은 외삽 heat map이 복사 오류라 일반화를 검증할 수 없다고 본다. Galvez‐Aranda et al. 2024도 학습 범위 밖 외삽이 비물리적 거동을 낼 수 있다고 적었다. [근거: Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`); Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`)]
- 대리모형의 정확도는 대부분 다른 계산과 견준 값이어서, 독립된 실험 검증이 남아 있다. Galvez‐Aranda et al. 2024의 기준은 DEM이고, Wang et al. 2027의 K는 부피 하나에서 나온 복셀 FE 라벨이다. Duquesnoy et al. 2023의 σ_e는 실험으로 재지 않았다. 검토 측은 Park et al. 2020의 LPSCl 고유 전도도 식이 자기 실측에 맞춘 것이면 이온 쪽 일치가 일부 순환이라고 본다. [근거: Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`); Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`); Park et al. 2020 (`park2020_digitaltwin_assb_foundational`)]
- 시드 프레임, 물리 보정, 물성 솔브까지 넣은 손익분기는 아직 계산되지 않았다. Galvez-Aranda et al. 2025는 손익분기를 계산하지 않았고, Galvez‐Aranda et al. 2024의 확산도와 τ는 비용이 보고되지 않은 별도 솔브로 얻는다. Vijay et al. 2025는 가속 배수 자체를 제시하지 않았다. [근거: Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`); Galvez‐Aranda et al. 2024 (`galvezaranda2024_time_dependent_dl_calendering_microstructure`); Vijay et al. 2025 (`vijay2025_hybrid_cgmd_dl_slurry_microstructure`)]

### 먼저 읽을 논문

1. Kim et al. 2024 (`kim2024_digital_twin_acsenergyletters`) — 동료심사를 거친 총설로, 구조를 만드는 두 길과 숨겨진 파라미터의 어휘를 먼저 잡아 준다.
2. Park et al. 2020 (`park2020_digitaltwin_assb_foundational`) — 우리 DEM+MPM 계와 같은 LiNbO₃ 코팅 NCM711, LPSCl, NBR 계에서 고립 입자와 유효 전도도가 조성 설계 범위를 정하는 과정을 보여 준다.
3. Duquesnoy et al. 2023 (`duquesnoy2023_ml_multiobjective_manufacturing_optimization`) — 물리 합성데이터에서 SISSO와 베이지안 최적화를 거쳐 실험 확인까지 가는 닫힌 loop 하나를 끝까지 보여 준다.
4. Galvez-Aranda et al. 2025 (`galvezaranda2025_paml_vgg16_dem_slurry_drying`) — 신경망이 프레임을 건너뛰고 짧은 DEM이 구조를 되돌리는 분업과 검토 측의 가속 재계산을 한 논문에서 볼 수 있다.
5. Wang et al. 2027 (`wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn`) — 단순 조성 기준선이 GNN을 앞선 사례여서, 대리모형을 기준선과 견주는 법을 보여 준다.

## 이 장의 논문 (10편)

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
| `wang2027_ncm811_effective_bulk_modulus_mapper_dfs_gnn` | Wang et al. 2027 | Accelerating NCM811 cathode effective bulk-modulus prediction for lithium-ion batteries: A geometry-reduction-based graph neural network | Mapper-DFS 그래프 GNN은 3D CNN보다 계산 시간을 크게 줄였지만, CBD-기공 분율 하나의 이차식이 GNN보다 K를 더 잘 맞췄다. |
