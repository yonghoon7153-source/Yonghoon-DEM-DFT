# 기계 · 열 물성과 막 공정

전해질 · 계면 · 장 `se-mech` · 논문 18편 · 읽기 카드 18편

> 탄성 상수, 압력에 따른 전도도, 열전도, 전해질 막 제조.

## 장 서문 — 황화물 전해질의 기계 물성 숫자는 모형과 측정 조건에 묶여 있다

*읽기 카드 17편을 엮어 쓴 글 · 항목 30개 중 29개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

모인 논문들은 세 가지를 묻는다. 황화물 고체전해질이 얼마나 무르고 어떻게 부서지는지, 그리고 압력, 밀링, 바인더 같은 공정 조건이 전도도와 셀 수명을 어떻게 바꾸는지다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`); Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`)]

Li₆PS₅Cl이 산화물보다 무르다는 계산은 범함수가 달라도 같은 방향으로 나왔다. 파괴 인성은 황화물 실측과 맞춰 본 값이 없다. 경험식, DFT 에너지, 원자 모사가 서로 다른 가정으로 어림한 값만 있다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`); Niu et al. 2019 (`niu2019_fracture_toughness_model_solids`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`); Sørensen et al. 2025 (`sorensen2025_li_thiosilicate_glass_fracture_conductivity`)]

전도도와 셀 성능 숫자는 적층압, 밀링 시간, 대조군, 저항 보정에 크게 기댄다. 그래서 조건을 함께 붙여 읽어야 한다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`); Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`); Li et al. 2026 (`li2026_sulfide_composite_membrane_interlayer`)]

### 기준이 될 벌크 물성

계산들은 Li₆PS₅Cl이 산화물보다 무르다는 데 일치하지만, 절대값은 범함수에 따라 갈린다. Deng et al. 2016은 PBEsol로 23종을 계산해 thiophosphate가 가장 무르다고 보였다. 같은 계산에서 Li₆PS₅Cl의 Pugh G/B는 0.28로 23종 중 최저였다. Li₆PS₅Cl의 탄성률은 Deng et al. 2016에서 E=22.1 / G=8.1 GPa였고, PBE-D3를 쓴 Torii et al. 2025에서는 E 27.4, G 10.0 GPa였다. 검토 측은 Torii et al. 2025 값이 D3 보정 때문에 계통적으로 높다고 본다. 두 계산 모두 Li 무질서를 평균하지 않은 질서 모델이다. 우리 comp1 relaxed-ion 값은 Deng et al. 2016 값과 0.2, 0.4 % 차이로 맞아, 이 값이 우리 계산의 외부 최근접 앵커가 된다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

황화물 전해질은 공극을 빼도 열을 잘 전하지 못한다. Böger et al. 2023은 밀도가 다른 펠릿에 멱법칙을 맞췄다. 그 결과 Li₆PS₅Cl의 실온 치밀 외삽 열전도도는 0.66 ± 0.06 W m⁻¹ K⁻¹였다. 공극은 구형 기공 모형의 예상보다 열전도도를 가파르게 낮췄고, Li₆PS₅Cl의 실온 공극 지수는 2.9 ± 0.4였다. 233–333 K에서 조성 사이의 이온전도도는 다섯 자릿수 넘게 달랐지만 열전도도 차이는 약 50 %였다. 검토 측은 치밀 외삽값이 단결정이나 결정립 내부 값이 아니고, 입계 열저항이 남을 수 있다고 본다. [근거: Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`)]

### 인성을 어림하는 방법

탄성만으로 파괴 인성을 어림하는 경험식이 두 갈래 나와 있다. Niu et al. 2019는 G, B, 원자당 부피로 세라믹 인성을 맞췄다. 예측과 실측의 상관 계수는 0.97, RMSE는 about 0.4 MPa m^1/2였다. Mazhnik · Oganov 2019는 E와 ν를 변수로 인성식을 세웠다. 검토 측은 이 식에서 결합 부류에 따라 상수 α0를 고르는 선택만으로 K가 66.5배 달라진다고 지적한다. 검토 측은 두 식 모두 같은 자료로 맞추고 검증했다고 본다. 보정 자료에 Li 화합물과 황화물 전해질이 없어 황화물에 쓰면 외삽이라는 것도 검토 측의 판단이다. [근거: Mazhnik · Oganov 2019 (`mazhnik2019_hardness_fracture_toughness_model`); Niu et al. 2019 (`niu2019_fracture_toughness_model_solids`)]

DFT 에너지로 파괴 에너지를 내는 방법들은 어떤 에너지를 넣느냐에서 갈린다. Borgsmiller et al. 2022는 Griffith 근사를 쓰지 않았다. 대신 가장 약한 방향의 이상 응력–변형 곡선 면적을 파괴 에너지로 삼아, 단결정 실측과 같은 자릿수의 하한을 얻었다. Xie et al. 2024는 쌍정 입계의 분리 일을 Griffith 꼴 식에 넣어 Li₆PS₅Cl 입계 K_IC 하한을 0.038 MPa√m로 추정했다. 검토 측이 계산한 적분 G와 슬랩 2γ_s의 비는 0.58–4.1이고, 어느 쪽이 큰지도 일정하지 않다. 검토 측은 적분 G가 셀 길이 규약에 비례한다고 본다. Xie et al. 2024의 하한은 LLZO 한 사례에서 온 영률 50 % 감소 가정에 기댄다고 본다. [근거: Borgsmiller et al. 2022 (`borgsmiller2022_lower_limit_fracture_toughness_ideal_strength`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`)]

### 균열을 원자로 모사

균열을 원자 모사로 직접 키우면 Griffith 환산과 맞는 계도 있고 어긋나는 계도 있다. Lin et al. 2025는 MLIP 균열판으로 이붕화물 세 계의 Mode-I 외삽 인성을 1.74–2.89 MPa·√m로 얻었다. 검토 측 산술로 이 값과 Griffith 추정의 비는 0.80–1.43이다. Yuan et al. 2026(LLZO)에서는 Griffith K_IC가 세 변종에서 거의 같았지만, 균열 MD의 순위는 t-LLZO, c-Li6.3La3Zr2O12, c-LLZO 순으로 갈렸다. 원문은 원인을 균열 옆 국부 정방 변태와 Li 재정렬로 적었다. 검토 측은 이 결과가 궤적 하나와 전하 보상 없는 Li 제거에 기댄다고 본다. 우리 W_ad와 γ에서 환산한 Griffith 값은 이상 벽개 부류로만 적어야 하고, Li 부격자가 움직이는 전해질에서는 실제 저항을 과대평가할 수 있다. [근거: Lin et al. 2025 (`lin2025_diboride_mlip_fracture_orientation_mode`); Yuan et al. 2026 (`yuan2026_llzo_phase_instability_fracture_mlff`)]

황화물의 원자 수준 파괴 계산은 아직 쓸 만한 절대값을 주지 못한다. Torii et al. 2025는 Li₆PS₅Cl이 인장에는 변형률 0.2까지 선형으로 버티지만, {001} 면에 평행한 전단에서는 변형률 0.007에서 응력이 급락한다고 보였다. 원문은 단결정 계산 전단강도 76 MPa가 입자 micro-compression 강도보다 두 자릿수 높다고 적었다. Sørensen et al. 2025는 티오실리케이트 유리에서 Li₂S가 늘면 K_Ic는 내려가고 전도도는 오른다고 보고했다. 그러나 x = 50의 시뮬 E ~60 GPa가 실측의 약 두 배여서, 검토 측은 추세의 방향만 쓸 수 있다고 본다. 우리는 Lin et al. 2025와 Sørensen et al. 2025의 균열 모사 절차를 UMA 균열 MD의 본보기로 삼는다. 다만 UMA는 파단 배치를 학습하지 않았으므로, 균열에 쓰기 전에 DFT와 대조한 표를 먼저 만들어야 한다. [근거: Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`); Sørensen et al. 2025 (`sorensen2025_li_thiosilicate_glass_fracture_conductivity`); Lin et al. 2025 (`lin2025_diboride_mlip_fracture_orientation_mode`)]

### 전도도를 바꾸는 조건

황화물 펠릿의 전도도는 결정도, 측정 압력, 밀링 이력에 따라 달라진다. Cronau et al. 2021에 따르면 미세결정 시료는 > 200–250 MPa의 적층압이나 펠릿 어닐링이 있어야 평탄값에 닿는다. 원문은 미세결정 입자가 비정질이나 유리세라믹과 달리 압력으로 소결되지 않는다는 점을 원인으로 들었다. Cronau et al. 2022에서는 습식 밀링 뒤 전도도가 2.5 mS/cm에서 50 h 후 0.36 mS/cm로 떨어졌다. 검토 측은 이 실험에서 입경과 밀링 손상이 함께 움직여, 입경 효과만 따로 떼어 볼 수 없다고 본다. 우리 σ_grain 3.0 mS/cm는 Cronau et al. 2021 SI에 실린 미세결정 Li₆PS₅Cl 펠릿의 고적층압 평탄 하단에서 온 값이다. 그래서 단결정이나 grain-interior라는 라벨은 빼야 한다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`)]

건식 PTFE 막의 전도도 보고값은 대조군과 저항 보정 방식에 기댄다. Cao et al. 2026의 막은 1.56 mS cm⁻¹로, 1 wt% PTFE 전구막의 2.67 mS cm⁻¹보다 낮았다. 그래서 검토 측은 전도성 바인더가 Li⁺ 수송을 가속한다는 주장은 받쳐지지 않는다고 본다. 받쳐지는 것은 PTFE보다 덜 막는다는 수준까지다. Li et al. 2026의 막 전도도 9.8 mS cm⁻¹은 접촉 저항을 뺀 뒤의 값이다. 검토 측은 보정하지 않으면 ≈1.7 mS cm⁻¹이라고 본다. [근거: Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`); Li et al. 2026 (`li2026_sulfide_composite_membrane_interlayer`)]

### 단단함과 셀 응력

전해질이 단단해야 하는지 물러야 하는지에 대해 논문마다 강조점이 다르다. Deng et al. 2016은 무른 전해질이 양극의 격자 변화를 받아 주며 접촉을 유지한다고 적었다. 단단한 산화물은 외부 충격에 유리해 트레이드오프가 있다는 것이 원문의 정리다. Jung et al. 2026은 Li₆PS₅Cl에 Si와 O를 공치환해 단단하게 만들었다. 그러자 500 사이클 용량유지율이 83.9에서 90.8 %로 올랐고, 이온전도도는 1.63에서 1.23 mS cm⁻¹로 떨어졌다. 검토 측은 이 실험이 분리층까지 각자의 전해질을 썼다고 지적한다. 그래서 셀 차이를 양극 안 전해질의 효과만으로 돌릴 수 없고, DFT 모델도 실험 조성과 다르다고 본다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`)]

셀 안의 응력을 계산하거나 잰 결과는 보여 준 범위가 좁다. Tian et al. 2020은 LiPON 분해 계면층의 수축이 충전보다 큰 응력을 만든다고 계산했다. LiPON의 최대 제1주응력은 fixed side, 계면층 50 nm 조건에서 26.8 GPa였다. 검토 측은 이 값을 가장자리 집중 값으로 읽고, 실제 응력이 아니라 선형 탄성이 깨진다는 신호로 본다. Yuan et al. 2026(층상 막)은 SiO₂ 나노시트 고분자 막이 파우치 압력 증가를 줄였다고 보고했다. 검토 측 재계산으로 압력 증가는 layered가 +0.020 MPa, bare가 +0.075 MPa였다. 그러나 변동계수가 거의 같아, 검토 측은 응력이 고르게 퍼진다는 근거는 없다고 본다. [근거: Tian et al. 2020 (`tian2020_electrochemo_mechanical_stress_assb`); Yuan et al. 2026 (`yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₆PS₅Cl 영률과 전단탄성률, PBEsol | E=22.1 / G=8.1 GPa | Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`) |
| Li₆PS₅Cl 입계 K_IC 추정 하한 | 0.038 MPa√m | Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`) |
| 이붕화물 Mode-I 외삽 인성, MLIP | 1.74–2.89 MPa·√m | Lin et al. 2025 (`lin2025_diboride_mlip_fracture_orientation_mode`) |
| 미세결정 펠릿 평탄 도달 적층압 | > 200–250 MPa | Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`) |
| Li₆PS₅Cl 실온 치밀 외삽 열전도도 | 0.66 ± 0.06 W m⁻¹ K⁻¹ | Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`) |
| 18 µm 이중 바인더 막 전도도 | 1.56 mS cm⁻¹ | Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`) |
| LPSCB 30 µm 막 전도도, 보정 뒤 | 9.8 mS cm⁻¹ | Li et al. 2026 (`li2026_sulfide_composite_membrane_interlayer`) |

### 아직 열린 문제

- 할라이드 치환과 Li 무질서가 Li₆PS₅X의 탄성을 어떻게 바꾸는지는 아직 계산으로 정해지지 않았다. Deng et al. 2016은 Cl에서 I로 바꾸면 E가 +36 % 단단해진다고 계산했다. 검토 측은 이 방향이 실험과 반대라고 보며, 무질서 탄성 계산은 문헌에 없다고 확인했다. Torii et al. 2025도 단일 ordered 모델만 다뤘다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]
- 황화물 전해질의 파괴 인성은 실측과 맞춰 본 값이 없다. 경험식의 보정 자료에는 황화물이 없다. Xie et al. 2024의 입계 하한은 영률 감소 가정에 기댄다. Sørensen et al. 2025는 Li 티오실리케이트 유리의 파괴를 실험으로 잰 예가 없다고 적었고, 검토 측은 그 K_Ic 절대값이 E 과대로 부풀었을 수 있다고 본다. [근거: Mazhnik · Oganov 2019 (`mazhnik2019_hardness_fracture_toughness_model`); Niu et al. 2019 (`niu2019_fracture_toughness_model_solids`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`); Sørensen et al. 2025 (`sorensen2025_li_thiosilicate_glass_fracture_conductivity`)]
- 전해질을 단단하게 만드는 것이 셀에 유리한지는 정리되지 않았다. Deng et al. 2016은 무른 전해질의 접촉 유지를 장점으로 들었다. Jung et al. 2026은 경화로 접촉 손실이 줄었다고 보고했지만, 분리층 교란과 반복수 부재가 남아 있다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`)]
- 입자크기 자체가 전도도를 얼마나 바꾸는지는 측정되지 않았다. Cronau et al. 2022에서는 밀링 시간과 입경이 함께 움직였고, 서브마이크론 입자의 데이터가 없다. 입자 반경에 따른 breakpoint 수치도 측정된 적이 없다. [근거: Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`); Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`)]

### 먼저 읽을 논문

1. Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`) — 황화물이 산화물보다 무르다는 기준값과 물질군 비교, 덴드라이트 기계 차단 논의가 여기서 시작한다.
2. Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`) — 황화물 전도도 숫자를 읽기 전에 적층압과 결정도가 값을 어떻게 바꾸는지 먼저 익힐 수 있다.
3. Borgsmiller et al. 2022 (`borgsmiller2022_lower_limit_fracture_toughness_ideal_strength`) — 계산한 파괴 에너지가 어떤 조건에서 하한이 되고 어디서 깨지는지를 보여 준다.
4. Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`) — Li₆PS₅Cl의 벽개 에너지, 입계 분리 일, 인성 추정값을 한곳에 모아 준다.
5. Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`) — 전해질 강성을 셀 수명과 미세구조 변화까지 이어 본 실험이다.

## 이 장의 논문 (18편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `deng2016_elastic_superionic_electrolytes_dft` | Deng et al. 2016 | Elastic Properties of Alkali Superionic Conductor Electrolytes from First Principles Calculations | PBEsol로 23종 초이온 전도체의 전체 탄성텐서를 계산해 thiophosphate가 가장 무르고 연성임을 보였다. |
| `mazhnik2019_hardness_fracture_toughness_model` | Mazhnik · Oganov 2019 | A model of hardness and fracture toughness of solids | E와 ν, 인성은 원자당 부피 V0까지 넣는 경험식이 결정과 금속 유리의 경도, 결정과 금속의 인성을 문헌 실측에 맞춘다. |
| `niu2019_fracture_toughness_model_solids` | Niu et al. 2019 | Simple and accurate model of fracture toughness of solids | K_IC = V0^(1/6)·G·(B/G)^(1/2)로 세라믹 인성을 맞추고, 금속은 페르미 준위 DOS와 전기음성도로 만든 증강 인자 α로 넓혔다. |
| `tian2020_electrochemo_mechanical_stress_assb` | Tian et al. 2020 | Evaluation of The Electrochemo-Mechanically Induced Stress in All-Solid-State Li-Ion Batteries | Si/LiPON/LiCoO₂ 박막 셀에서 LiPON 분해 계면층의 부피 수축이 1.2 C 충전보다 큰 최대 제1주응력을 만든다고 계산했다. |
| `cronau2021_stack_pressure_ionic_conductivity` | Cronau et al. 2021 | How to Measure a Reliable Ionic Conductivity? The Stack Pressure Dilemma of Microcrystalline Sulfide-Based Solid Electrolytes | 비정질과 유리세라믹은 제작압으로 소결되지만 미세결정은 소결되지 않아, 측정 때의 적층압이 전도도를 좌우한다. |
| `borgsmiller2022_lower_limit_fracture_toughness_ideal_strength` | Borgsmiller et al. 2022 | Estimating the lower-limit of fracture toughness from ideal-strength calculations | 가장 약한 방향의 DFT 이상 응력–변형 곡선을 변위로 바꿔 적분하면 K_IC 하한이 되고, 이 값은 단결정 실측과 같은 자릿수다. |
| `cronau2022_wet_milling_particle_size_ionic_conductivity` | Cronau et al. 2022 | Ionic Conductivity versus Particle Size of Ball‐Milled Sulfide‐Based Solid Electrolytes: Strategy Towards Optimized Composite Cathode Performance in All‐Solid‐State Batteries | 저에너지 습식 밀링으로 SE 입자를 1 µm까지 줄이면 용량이 오르지만, 전도도 하락이 커져 2 h에서 용량이 최대가 된다. |
| `boger2023_thermal_conductivity_argyrodite_lgps` | Böger et al. 2023 | Thermal Conductivities of Lithium-Ion-Conducting Solid Electrolytes | 황화물 고체전해질 다섯 종의 실온 열전도도는 공극이 없는 상태로 외삽해도 0.53–0.66 W m⁻¹ K⁻¹로 탄산염계 액체 전해질과 비슷했다. |
| `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` | Xie et al. 2024 | Effects of Grain Boundaries and Surfaces on Electronic and Mechanical Properties of Solid Electrolytes | 고체전해질 쌍정 입계의 분리 일은 벌크 벽개 에너지보다 작고, 표면과 입계는 밴드갭 안에 국소화된 상태를 만든다. |
| `lin2025_diboride_mlip_fracture_orientation_mode` | Lin et al. 2025 | Machine-learning potentials predict orientation- and mode-dependent fracture in refractory diborides | MLIP 균열판 모사에서 이붕화물의 개시 인성은 방위에 따라 1.74–2.89 MPa·√m로 달라지고, Mode-II 성분은 균열을 기저면이나 피라미드면으로 꺾는다. |
| `sorensen2025_li_thiosilicate_glass_fracture_conductivity` | Sørensen et al. 2025 | Balancing fracture toughness and ionic conductivity in lithium thiosilicate glassy electrolytes | 고전 MD에서 Li₂S가 늘면 망목이 끊겨 K_Ic는 내려가고 전도도는 오르지만, 둘의 관계는 조성을 따라 함께 움직이는 상관이다. |
| `torii2025_lpscl_mechanical_anisotropy_dft` | Torii et al. 2025 | First-Principles Investigation of Mechanical Properties and Anisotropy of Argyrodite Li₆PS₅Cl Crystal Electrolytes | Li₆PS₅Cl은 인장에는 변형률 0.2까지 선형으로 버티지만 전단에는 변형률 0.007에서 Li₄Cl 형성과 함께 파괴된다. |
| `cao2026_dual_binder_18um_sulfide_electrolyte_film` | Cao et al. 2026 | Dual‐Binder‐Enabled 18‐µm‐Thick High‐Conductivity Sulfide Electrolyte Film for High‐Energy‐Density All‐Solid‐State Batteries | PTFE 전구막에 LiTFSI-PMEMA를 접어 넣어 18 µm, 1.56 mS cm⁻¹ 막을 얻었지만, DFT 기반 수송 기전은 근거가 약하다. |
| `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` | Cox et al. 2026 | Influence of pressure on structure, stability and ionic conductivity of lithium argyrodite solid electrolytes | 격자는 조성에 관계없이 비슷하게 수축했지만, 무질서 셀의 리튬 전도도가 낮아지는 폭은 Cl과 Br의 비율에 따라 달랐다. |
| `jung2026_sio2_cosubstitution_mechanical_argyrodite` | Jung et al. 2026 | Enhancing the Mechanical Properties of Solid Electrolytes for Crack‐Resistant Cathodes in All‐Solid‐State Batteries | Li₆PS₅Cl에 Si와 O를 공치환해 탄성률을 올리자 NCM 복합 양극의 접촉 손실과 용량 감소가 줄었고, 대가로 이온전도도가 떨어졌다. |
| `li2026_sulfide_composite_membrane_interlayer` | Li et al. 2026 | Ultra‐High Ionic Conductivity Sulfide‐Based Composite Membranes Paired With Stable Interfacial Layer Enables High‐Energy‐Density All‐Solid‐State Batteries | LPSCB에 PTFE 1 wt%를 섞은 30 µm 막과 TFPC로 만든 LiF 층을 묶어 Li 금속 전고체 셀의 단락 전류와 수명을 높였다. |
| `yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal` | Yuan et al. 2026 | Stress homogenization enabled by a layered composite electrolyte for high-performance all-solid-state lithium metal batteries | 층상 SiO₂ 나노시트 막은 셀 압력 증가를 줄이고 셀 수명을 늘렸다. 그러나 응력 분포가 고르게 된다는 것은 측정으로 보이지 않았다. |
| `yuan2026_llzo_phase_instability_fracture_mlff` | Yuan et al. 2026 | Phase instability-coupled fracture behavior in garnet LLZO solid electrolytes: a machine learning-enabled atomistic study | 입방 LLZO에서는 균열 옆 응력이 국부 입방-정방 변태와 Li 재정렬을 일으켜 파괴가 빨라지고, Li 결핍은 이를 늦춘다고 원문은 적었다. |
