# 기계 · 열 물성과 막 공정

전해질 · 계면 · 장 `se-mech` · 논문 9편 · 읽기 카드 9편

> 탄성 상수, 압력에 따른 전도도, 열전도, 전해질 막 제조.

## 장 서문 — 무른 황화물 전해질의 측정값은 압력과 공정이 정한다

*읽기 카드 9편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

황화물 고체전해질은 계산상 산화물보다 무르고 연성이어서 냉간가압만으로 치밀해진다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

그러나 펠릿과 막에서 재는 이온전도도와 열전도도는 같은 조성이라도 압력, 공극, 밀링, 바인더에 따라 달라진다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`); Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`); Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`)]

전해질을 단단하게 해 셀 수명을 늘렸다는 보고도 나왔지만, 검토 측은 그 이득의 원인이 아직 하나로 좁혀지지 않았다고 본다. [근거: Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`); Yuan et al. 2026 (`yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal`)]

### 얼마나 무른가

계산은 황화물 고체전해질을 산화물보다 무르고 연성인 쪽에 놓는다. Deng et al. 2016은 PBEsol로 Li계와 Na계 초이온 전도체의 전체 탄성텐서를 계산해 thiophosphate가 가장 무르다고 보였다. 그 가운데 Li₆PS₅Cl은 Pugh G/B가 0.28로 가장 낮아 가장 연성으로 나왔다. Torii et al. 2025는 PBE-D3로 같은 물질의 B/G를 3.46으로 얻어 연성 임계값 1.75보다 크다고 적었다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

절대값은 범함수와 이온 이완 여부에 따라 갈린다. Li₆PS₅Cl의 E는 Deng et al. 2016의 PBEsol 계산에서 22.1 GPa, Torii et al. 2025의 PBE-D3 계산에서 27.4 GPa다. 검토 측은 D3 보정이 절대 모듈러스를 D3 없는 PBE 값보다 계통적으로 높인다고 본다. 우리 comp1 relaxed-ion 값은 Deng et al. 2016의 E, G와 0.2, 0.4 % 차이로 맞지만, 검토 측은 이 일치가 Li 배치에 둔감하다는 증거는 아니라고 본다. 검토 측은 Torii et al. 2025의 값이 우리 relaxed-ion 값과 같은 영역에 있는 것을, clamped-ion이 argyrodite 탄성을 두 배 가까이 과대평가한다는 우리 진단의 외부 확증으로 본다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

### 공정이 정하는 전도도

황화물 펠릿의 이온전도도는 압력을 받은 입자끼리 소결되는지에 따라 달라진다. Cronau et al. 2021에서 비정질과 유리세라믹은 제작압으로 비가역 소결되어 낮은 적층압에서도 값이 평탄했다. 미세결정은 치밀해지기만 하고 서로 붙지 않아, 200–250 MPa 이상의 적층압이나 펠릿 어닐링이 있어야 평탄값에 닿았다. 원문은 리튬 금속 음극 전지가 낮은 적층압에서 운전되어야 하고 전지 안에서 고온 어닐링도 할 수 없어, 미세결정이 최대 전도도에 닿기 어렵다고 결론지었다. 우리 운전 적층압 40–70 MPa는 미세결정 기준으로 값이 아직 오르는 구간에 들어 평탄값을 기대할 수 없다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`)]

입자를 줄이거나 막을 만드는 공정도 전도도를 깎는다. Cronau et al. 2022에서 유리-세라믹 Li₅.₅PS₄.₅Cl₁.₅의 전도도는 습식 밀링 50 h 뒤 2.5에서 0.36 mS/cm로 떨어졌다. 검토 측은 입경이 멈춘 뒤에도 전도도가 계속 떨어진 점을 들어, 하락의 주된 원인을 입경이 아니라 밀링 손상으로 본다. Cao et al. 2026의 두 바인더 건식막도 1.56 mS cm⁻¹로 PTFE 전구막보다 낮았다. 검토 측은 전도성 바인더의 향상이 대조군 선택에서 나온다고 본다. [근거: Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`); Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`)]

### 고유값과 시료값

계산값, 치밀 외삽값, 펠릿 측정값은 같은 물성이라도 서로 다른 양이다. Deng et al. 2016은 DFT 탄성값이 다결정 LLZO, LLTO, LTP 실험값보다 모두 높은 까닭을 결정립과 porosity가 있는 다결정과 무결점 단결정의 차이, 조성 불일치로 적었다. Cronau et al. 2021의 전도도는 모두 입계를 포함한 압분체 펠릿 값이고 단결정 측정은 없다. 검토 측은 Böger et al. 2023의 치밀 외삽 열전도도도 입계 열저항이 남을 수 있어 단결정이나 결정립 내부 값과 구분한다. 우리 코드가 Cronau et al. 2022 출처로 적어 온 σ_grain 3.0 mS/cm는 Cronau et al. 2021 SI의 µC-Li₆PS₅Cl 펠릿 고적층압 평탄 하단으로 추적되어 결정 내부 값이 아니다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`); Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`)]

황화물 고체전해질의 열전도도는 공극을 빼도 탄산염계 액체 전해질과 비슷한 수준이다. Böger et al. 2023은 밀도가 다른 펠릿에 Bruggeman 멱법칙을 맞춰 Li₆PS₅Cl의 실온 치밀 외삽값을 0.66 ± 0.06 W m⁻¹ K⁻¹로 얻었다. Li₆PS₅Cl의 실온 공극 지수는 2.9 ± 0.4로, 공극이 구형 기공 모형의 예상보다 열전도도를 가파르게 낮췄다. 이온전도도가 높은 조성이 열도 잘 전하는 것은 아니었다. 공극을 따로 나타내는 우리 모델에 펠릿의 유효 열전도도를 고체상 값으로 넣으면 공극이 깎는 몫을 두 번 반영한다. [근거: Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`)]

### 응력과 파괴

셀 안의 응력은 충전 중 전극의 Li 농도 변화와 전해질 분해로 생긴 계면상의 부피 변화 양쪽에서 온다. Jung et al. 2026은 NCM이 충전 중 수축해 국소응력, 미세균열, 계면박리를 만든다고 적었다. Tian et al. 2020은 Si/LiPON/LiCoO₂ 박막 셀에서 LiPON 분해 계면층의 수축이 1.2 C 충전보다 큰 응력을 만든다고 계산했다. 검토 측은 선형 탄성으로 낸 10–27 GPa를 실제 응력이 아니라 선형 탄성이 깨진다는 신호로 읽는다. 검토 측은 Si 쪽 계면층의 −27 %도 전극 합금의 탈리튬화 수축이 섞인 반응식 전체의 부피 변화라 SE 고유 변형률이 아니라고 본다. [근거: Tian et al. 2020 (`tian2020_electrochemo_mechanical_stress_assb`); Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`)]

탄성 지표로는 연성이어도 Li₆PS₅Cl은 전단에 쉽게 부서진다. Torii et al. 2025에서 인장 응력은 변형률 0.2까지 변형률에 비례했지만, 전단에서는 변형률 0.007에서 응력이 급락했다. 검토 측은 이 파괴 변형률이 특정 전단 경로의 값이라고 지적하면서도, 인장이 전단보다 훨씬 잘 버틴다는 정성 결론은 강건하다고 본다. Deng et al. 2016은 Monroe–Newman 기준 4.2 GPa로 보면 계산한 초이온 전도체가 모두 덴드라이트를 막을 수 있다고 적었다. 그러나 원문은 덴드라이트가 균열을 따라 자란다는 Nagao의 관찰을 들어, 강성보다 치밀하고 균열 없는 상태가 관건이라고 결론지었다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

### 무를수록 좋은가

무른 전해질이 셀에 이로운지를 두고 계산 논문과 셀 실험의 답이 엇갈린다. Deng et al. 2016은 무른 전해질이 작동 중 양극의 격자 변화를 받아 주며 접촉을 유지한다고 적었다. Jung et al. 2026은 Si와 O를 공치환해 Li₆PS₅Cl을 단단하게 하자 사이클 용량유지율이 83.9 %에서 90.8 %로 올랐다고 보고했다. 대가로 이온전도도는 1.63에서 1.23 mS cm⁻¹로 떨어졌다. Deng et al. 2016은 물질군 사이를 견준 계산이고 Jung et al. 2026은 한 물질을 공치환한 셀 비교라, 두 답은 비교의 축이 다르다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`)]

검토 측은 경화 실험 두 편 모두 셀 이득의 원인을 하나로 좁히지 못했다고 본다. Jung et al. 2026은 상한 전압을 3.8 V로 낮춰 NCM 수축을 억제하면 두 셀이 거의 같아진다는 대조실험으로, 차이가 기계 열화에서 온다고 논증했다. 검토 측은 이 셀들이 분리층까지 각자의 SE를 써서 차이를 복합 양극 안 SE의 효과만으로 돌릴 수 없다고 본다. Yuan et al. 2026은 PEO-LiTFSI 막에 SiO₂ 나노시트를 층층이 넣어 나노압입 영률을 1.2에서 3.7 GPa로 올렸다. 검토 측은 원자료로 다시 잰 변동계수가 두 셀에서 거의 같아, 압력막 지도가 보인 것은 응력 균일화가 아니라 압력 증가량 감소라고 본다. [근거: Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`); Yuan et al. 2026 (`yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₆PS₅Cl E와 G(PBEsol, 질서 모델) | E=22.1 / G=8.1 GPa | Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`) |
| Li₆PS₅Cl 전단 파괴 변형률(PBE-D3) | 0.007 (0.7 %) | Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`) |
| µC 황화물 평탄 도달 적층압(어닐링 없음) | > 200–250 MPa | Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`) |
| Li₅.₅PS₄.₅Cl₁.₅ 전도도(밀링 50 h) | 0.36 mS/cm | Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`) |
| Li₆PS₅Cl 치밀 외삽 열전도도(실온) | 0.66 ± 0.06 W m⁻¹ K⁻¹ | Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`) |
| USF 건식막 전도도(LPSCl, 18 µm) | 1.56 mS cm⁻¹ | Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`) |
| LiPON 최대 제1주응력(fixed, 50 nm) | 26.8 GPa | Tian et al. 2020 (`tian2020_electrochemo_mechanical_stress_assb`) |
| LPSiSOCl 셀 용량유지율(500 사이클) | 90.8 % | Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`) |

### 아직 열린 문제

- 문헌에는 Li 무질서를 넣은 탄성 계산이 없다. Torii et al. 2025는 Deng et al. 2016을 SQS 모델로 소개했지만, 검토 측은 Deng et al. 2016에 SQS가 없고 완전 질서 모델이라고 확인했다. 검토 측은 Deng et al. 2016에서 Cl을 I로 바꿀 때 E가 +36 % 단단해지는 경향이 실험과 반대라고 본다. 우리 comp2는 Cl₀.₅Br₀.₅에서 E가 −9.2 % 물러져 실험 방향을 재현했다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]
- 전도도를 입자크기만의 함수로 잰 측정은 아직 없다. 검토 측은 Cronau et al. 2022에서 입경과 밀링 손상이 밀링 시간 하나로 함께 움직였고, 서브마이크론 입자의 전도도도 없다고 본다. Cronau et al. 2021도 미세결정에서 σ가 준다는 부호까지만 지지하고 입자 반경별 구간값은 재지 않았다. 그래서 우리 Cronau(r_SE) 인자의 구간값은 프로젝트 가정으로 남는다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`)]
- 전해질을 단단하게 하는 것이 양극 접촉에 이로운지는 아직 갈리지 않았다. Deng et al. 2016은 무른 전해질이 양극의 격자 변화를 받아 준다고 적었고, Jung et al. 2026은 단단하게 한 전해질에서 접촉 손실이 줄었다고 보고했다. 검토 측은 Jung et al. 2026과 Yuan et al. 2026 모두 대조 설계가 이득의 원인을 하나로 좁히지 못한다고 본다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`); Yuan et al. 2026 (`yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal`)]
- 황화물 전해질에서 분해 계면층이 만드는 응력과 실제 입자의 파괴 강도는 비어 있다. Tian et al. 2020은 LiPON 하나만 모델로 넣었고 황화물, 도펀트, 파괴 기준은 다루지 않았다. Torii et al. 2025는 단결정 계산 전단강도 76 MPa가 입자 micro-compression 강도보다 두 자릿수 높다고 스스로 적었다. [근거: Tian et al. 2020 (`tian2020_electrochemo_mechanical_stress_assb`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

### 먼저 읽을 논문

1. Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`) — 황화물이 산화물보다 무르다는 출발점과 Li₆PS₅Cl 탄성의 기준값을 함께 준다.
2. Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`) — 제작압과 적층압이 펠릿 전도도를 바꾸는 방식을 결정도별로 정리해, 뒤의 전도도 값을 읽는 틀이 된다.
3. Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`) — 펠릿 값에서 공극을 빼고 고체 자체의 값을 얻는 절차를 열전도도로 보여 준다.
4. Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`) — 같은 Li₆PS₅Cl을 다른 범함수로 다시 계산해, 연성 지표와 전단 취성이 어떻게 다른지 보여 준다.
5. Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`) — 황화물 전해질의 강성을 올린 이득과 대가를 한 셀 실험 안에서 보여 준다.

## 이 장의 논문 (9편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `deng2016_elastic_superionic_electrolytes_dft` | Deng et al. 2016 | Elastic Properties of Alkali Superionic Conductor Electrolytes from First Principles Calculations | PBEsol로 23종 초이온 전도체의 전체 탄성텐서를 계산해 thiophosphate가 가장 무르고 연성임을 보였다. |
| `tian2020_electrochemo_mechanical_stress_assb` | Tian et al. 2020 | Evaluation of The Electrochemo-Mechanically Induced Stress in All-Solid-State Li-Ion Batteries | Si/LiPON/LiCoO₂ 박막 셀에서 LiPON 분해 계면층의 부피 수축이 1.2 C 충전보다 큰 최대 제1주응력을 만든다고 계산했다. |
| `cronau2021_stack_pressure_ionic_conductivity` | Cronau et al. 2021 | How to Measure a Reliable Ionic Conductivity? The Stack Pressure Dilemma of Microcrystalline Sulfide-Based Solid Electrolytes | 비정질과 유리세라믹은 제작압으로 소결되지만 미세결정은 소결되지 않아, 측정 때의 적층압이 전도도를 좌우한다. |
| `cronau2022_wet_milling_particle_size_ionic_conductivity` | Cronau et al. 2022 | Ionic Conductivity versus Particle Size of Ball‐Milled Sulfide‐Based Solid Electrolytes: Strategy Towards Optimized Composite Cathode Performance in All‐Solid‐State Batteries | 저에너지 습식 밀링으로 SE 입자를 1 µm까지 줄이면 용량이 오르지만, 전도도 하락이 커져 2 h에서 용량이 최대가 된다. |
| `boger2023_thermal_conductivity_argyrodite_lgps` | Böger et al. 2023 | Thermal Conductivities of Lithium-Ion-Conducting Solid Electrolytes | 황화물 고체전해질 다섯 종의 실온 열전도도는 공극이 없는 상태로 외삽해도 0.53–0.66 W m⁻¹ K⁻¹로 탄산염계 액체 전해질과 비슷했다. |
| `torii2025_lpscl_mechanical_anisotropy_dft` | Torii et al. 2025 | First-Principles Investigation of Mechanical Properties and Anisotropy of Argyrodite Li₆PS₅Cl Crystal Electrolytes | Li₆PS₅Cl은 인장에는 변형률 0.2까지 선형으로 버티지만 전단에는 변형률 0.007에서 Li₄Cl 형성과 함께 파괴된다. |
| `cao2026_dual_binder_18um_sulfide_electrolyte_film` | Cao et al. 2026 | Dual‐Binder‐Enabled 18‐µm‐Thick High‐Conductivity Sulfide Electrolyte Film for High‐Energy‐Density All‐Solid‐State Batteries | PTFE 전구막에 LiTFSI-PMEMA를 접어 넣어 18 µm, 1.56 mS cm⁻¹ 막을 얻었지만, DFT 기반 수송 기전은 근거가 약하다. |
| `jung2026_sio2_cosubstitution_mechanical_argyrodite` | Jung et al. 2026 | Enhancing the Mechanical Properties of Solid Electrolytes for Crack‐Resistant Cathodes in All‐Solid‐State Batteries | Li₆PS₅Cl에 Si와 O를 공치환해 탄성률을 올리자 NCM 복합 양극의 접촉 손실과 용량 감소가 줄었고, 대가로 이온전도도가 떨어졌다. |
| `yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal` | Yuan et al. 2026 | Stress homogenization enabled by a layered composite electrolyte for high-performance all-solid-state lithium metal batteries | 층상 SiO₂ 나노시트 막은 셀 압력 증가를 줄이고 셀 수명을 늘렸다. 그러나 응력 분포가 고르게 된다는 것은 측정으로 보이지 않았다. |
