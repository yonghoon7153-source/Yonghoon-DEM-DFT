# 기계 · 열 물성과 막 공정

전해질 · 계면 · 장 `se-mech` · 논문 19편 · 읽기 카드 19편

> 탄성 상수, 압력에 따른 전도도, 열전도, 전해질 막 제조.

## 장 서문 — 황화물 전해질은 무르다는 데 모였지만 인성은 아직 어림에 머문다

*읽기 카드 19편을 엮어 쓴 글 · 항목 30개 중 29개 검증 통과 · 2026-12-24*

황화물 고체전해질이 얼마나 무르고 어떻게 부서지는지가 첫째 질문이다. 압력, 공정, 공극이 전도도와 열 전달을 어떻게 바꾸는지가 둘째 질문이다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`); Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`)]

탄성 상수는 여러 계산이 같은 무른 영역에 모였다. 파괴 인성은 경험식의 외삽, 이상 벽개 에너지, 궤적 하나의 MD로만 어림되어 있다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`); Mazhnik · Oganov 2019 (`mazhnik2019_hardness_fracture_toughness_model`); Niu et al. 2019 (`niu2019_fracture_toughness_model_solids`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`); Yuan et al. 2026 (`yuan2026_llzo_phase_instability_fracture_mlff`)]

전도도 쪽에서는 펠릿과 막의 값이 압밀, 공정, 보정 조건에 크게 기댄다. 그래서 이 값들은 결정 자체의 수송과 구분된다는 점이 드러났다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`); Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`); Li et al. 2026 (`li2026_sulfide_composite_membrane_interlayer`); Cox et al. 2026 (`cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse`)]

### 탄성은 얼마나 무른가

계산들은 황화물 전해질을 산화물보다 훨씬 무른 영역에 놓는 데 일치한다. Deng et al. 2016은 PBEsol로 초이온 전도체 스물세 종의 탄성텐서를 계산했고, thiophosphate가 가장 무르며 Li₆PS₅Cl의 Pugh G/B가 가장 낮다고 보였다. 그 Li₆PS₅Cl 값은 E=22.1, G=8.1 GPa다. 이 값은 우리 comp1 relaxed-ion 값과 거의 같아 우리 값의 외부 최근접 앵커가 된다. Torii et al. 2025는 PBE-D3로 E 27.4 GPa를 얻어 같은 무른 영역에 놓았고, 검토 측은 우리 relaxed-ion 값과의 남은 차이를 D3 보정의 계통적 강성 증가로 본다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

조성을 바꿀 때 강성이 어느 쪽으로 움직이는지는 계산마다 근거가 약하다. Deng et al. 2016은 Cl을 I로 바꾸면 E가 +36 % 단단해진다고 계산했다. 검토 측은 이 방향이 실험과 반대라고 보고, 24g 고정 배치를 유력한 원인으로 꼽는다. 우리 comp2는 Cl₀.₅Br₀.₅에서 E가 물러져 실험 방향을 재현했다. Jung et al. 2026은 Si와 O를 공치환하면 DFT B₀가 23.66에서 26.70 GPa로 오른다고 계산했지만, 계산 조성은 실험 조성과 다르고 네 모델 가운데 가장 단단한 것은 Si 단독이다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`)]

### 파괴 인성 어림법

탄성 상수나 DFT 에너지로 인성을 어림하는 방법들은 황화물 밖에서 보정되었거나 규약에 따라 값이 흔들린다. Mazhnik · Oganov 2019와 Niu et al. 2019의 경험식은 VRH 탄성과 원자당 부피를 입력으로 쓰고, 검토 측은 둘 다 같은 자료로 맞추고 같은 자료로 검증했다고 본다. 두 보정 자료에는 Li 화합물과 황화물 전해질이 없어서, 우리 계에 쓰면 외삽이 된다. Borgsmiller et al. 2022는 이상 강도 곡선의 면적을 파괴 에너지로 삼아 하한을 냈지만, 검토 측은 그 값이 셀 길이 규약에 비례한다고 본다. Xie et al. 2024는 Li₆PS₅Cl 쌍정 입계의 분리 일 최소 0.11 J m⁻²가 벽개 에너지 0.43 J m⁻²보다 훨씬 작아 입계가 균열 시작점이 될 수 있다고 적었다. [근거: Mazhnik · Oganov 2019 (`mazhnik2019_hardness_fracture_toughness_model`); Niu et al. 2019 (`niu2019_fracture_toughness_model_solids`); Borgsmiller et al. 2022 (`borgsmiller2022_lower_limit_fracture_toughness_ideal_strength`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`)]

원자 균열 모사는 Griffith 환산이 놓치는 거동을 보이지만, 결과가 궤적과 조건에 묶여 있다. Yuan et al. 2026(LLZO 균열)은 Griffith K_IC가 c-LLZO 0.525, t-LLZO 0.532 MPa m^0.5로 거의 같은데도 MD 순위는 갈렸다고 적었다. 검토 측은 변종마다 궤적이 하나뿐이고 양의 되먹임 기구는 도식에 그친다고 본다. Lin et al. 2025는 이붕화물에서 MLIP 외삽 인성이 Griffith 추정과 거의 일대일로 맞는다고 보고해, 물질은 다르지만 두 계산은 Griffith 환산을 믿을 수 있는지에서 갈린다. Torii et al. 2025는 Li₆PS₅Cl이 인장에는 변형률 0.2까지 선형으로 버티지만 전단에는 변형률 0.007에서 응력이 급락한다고 계산했다. [근거: Yuan et al. 2026 (`yuan2026_llzo_phase_instability_fracture_mlff`); Lin et al. 2025 (`lin2025_diboride_mlip_fracture_orientation_mode`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

### 펠릿과 막의 전도도

펠릿 전도도는 결정 성질보다 압밀 상태와 공정 이력을 먼저 반영한다. Cronau et al. 2021에서 비정질과 유리세라믹은 제작압으로 소결되었지만, 미세결정은 소결되지 않아 200–250 MPa 이상의 적층압이나 펠릿 어닐링이 있어야 평탄값에 닿았다. 소결되지 않은 µC-Li₆PS₅Br은 펠릿 어닐링으로 0.59에서 2.40 mS/cm로 올랐다. Cronau et al. 2022에서는 습식 밀링이 길어질수록 전도도가 떨어졌지만, 검토 측은 입경과 밀링 손상이 함께 움직였으므로 이를 입경별 전도도로 읽을 수 없다고 본다. 우리 σ_grain 3.0 mS/cm는 Cronau et al. 2021 SI의 µC-Li₆PS₅Cl 펠릿 고적층압 평탄의 하단으로 추적되어, 단결정이나 grain-interior라는 라벨을 빼야 한다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`)]

얇은 건식막의 전도도는 대조군과 보정 방식에 따라 다르게 읽힌다. Cao et al. 2026의 18 µm 막은 1.56 mS cm⁻¹로 PTFE만 넣은 전구막보다 낮았다. 그래서 검토 측은 전도성 바인더가 PTFE보다 덜 막는다는 수준까지만 인정한다. Li et al. 2026의 30 µm 막은 9.8 mS cm⁻¹을 보고했지만, 검토 측은 이 값이 배선과 접촉 저항을 뺀 결과이고 바탕상에는 같은 보정을 하지 않았다고 본다. 두 막은 모두 PTFE 건식 공정으로 만들었지만, 측정 셀과 압력이 적히지 않은 쪽과 보정에 기댄 쪽이라 숫자를 바로 견줄 수 없다. [근거: Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`); Li et al. 2026 (`li2026_sulfide_composite_membrane_interlayer`)]

### 공극과 접촉을 뺀 값

접촉을 지운 계산에서도 정수압은 결정 안의 Li 수송을 억제했다. Cox et al. 2026은 입자와 기공이 없는 주기 셀에 정수압을 걸어 자리 무질서 셀의 Li 전도도가 높은 압력에서 낮아진다고 계산했다. 상압 활성화 에너지는 0.14–0.16 eV였고, 10 GPa에서 네 조성은 0.22–0.26 eV였다. 검토 측은 Li₆PS₅Cl의 전도도가 일부 압력 구간에서 소폭 올라 감소가 단조롭지 않다고 본다. 우리 300 MPa 압밀 조건에서는 이 결과를 벌크 전도도를 압력과 무관하게 두는 가정과 정성적으로 대조하는 데만 쓴다. [근거: Cox et al. 2026 (`cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse`)]

공극을 빼도 황화물의 열전도도는 낮게 남는다. Böger et al. 2023은 밀도가 다른 펠릿에 멱법칙을 맞춰 Li₆PS₅Cl의 실온 치밀 외삽값 0.66 ± 0.06 W m⁻¹ K⁻¹를 얻었고, 공극 지수 2.9 ± 0.4는 구형 기공 이론값보다 가팔랐다. 조성 사이에서 이온전도도는 다섯 자릿수 넘게 달라졌지만 열전도도 차이는 약 50 %였다. 검토 측은 치밀 외삽값에도 입계 열저항이 남을 수 있어 단결정 값과 구분한다. 우리 접촉망과 복셀 모델의 고체상 입력 0.7 W m⁻¹ K⁻¹는 이 실온 치밀 외삽값을 출처로 적을 수 있다. [근거: Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`)]

### 셀 안의 응력

충방전 중 응력의 원천과 크기는 계산과 측정 모두에서 아직 간접적으로만 잡힌다. Tian et al. 2020은 LiPON 분해 계면층의 수축이 1.2 C 충전보다 큰 응력을 만든다고 계산했다. LiPON 최대 제1주응력은 fixed side, 계면층 50 nm 조건에서 26.8 GPa였다. 검토 측은 이 값을 가장자리 집중 값이자 선형 탄성이 깨진다는 신호로 읽는다. Zhou et al. 2025는 라만 지도로 충전 때 LPSC가 인장 쪽으로 가고 불균일해진다고 보였지만, 검토 측은 영점이 셀마다 갈리고 용량 손실의 주원인이라는 결론까지는 받쳐지지 않는다고 본다. [근거: Tian et al. 2020 (`tian2020_electrochemo_mechanical_stress_assb`); Zhou et al. 2025 (`zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode`)]

전해질을 단단하게 하면 셀 열화가 준다는 보고가 둘 있지만, 둘 다 강성의 효과만 떼어 내지는 못했다. Jung et al. 2026은 Si/O 공치환으로 AFM Young's modulus를 16.6에서 21.2 GPa로 올렸고, 용량유지율은 83.9에서 90.8 %로 높아졌다. 대가로 이온전도도가 떨어졌다. 검토 측은 분리층까지 각자의 SE를 썼으므로 셀 차이를 양극 속 SE 효과로만 돌릴 수 없다고 본다. Yuan et al. 2026(층상 막)은 SiO₂ 나노시트 고분자 막이 파우치 압력 증가를 줄였다고 보고했지만, 검토 측 재계산으로는 응력 분포의 변동계수가 두 막에서 거의 같았다. [근거: Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`); Yuan et al. 2026 (`yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₆PS₅Cl E와 G, PBEsol 질서 모델 | E=22.1 / G=8.1 GPa | Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`) |
| Li₆PS₅Cl 입계 분리 일 최소, {111} 쌍정 | 0.11 J m⁻² | Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`) |
| 어닐링 없는 µC 펠릿의 평탄 도달 적층압 | > 200–250 MPa | Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`) |
| Li₆PS₅Cl 치밀 외삽 열전도도, 실온 | 0.66 ± 0.06 W m⁻¹ K⁻¹ | Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`) |
| 무질서 셀 네 조성 활성화 에너지, 10 GPa | 0.22–0.26 eV | Cox et al. 2026 (`cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse`) |
| LiPON 최대 제1주응력, fixed side 50 nm | 26.8 GPa | Tian et al. 2020 (`tian2020_electrochemo_mechanical_stress_assb`) |
| LPSiSOCl 셀 500 사이클 용량유지율 | 90.8 % | Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`) |

### 아직 열린 문제

- 할라이드 치환과 Li 무질서가 아지로다이트 탄성을 어느 쪽으로 바꾸는지는 정해지지 않았다. Deng et al. 2016의 Cl에서 I로 가는 경향은 검토 측이 실험과 반대라고 본다. Deng et al. 2016 카드의 검토 측은 문헌에 무질서 탄성 계산이 없다고 확인했다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`)]
- 황화물 결정 전해질의 파괴 인성은 계산으로도 확정된 값이 없다. Xie et al. 2024의 Li₆PS₅Cl 입계 하한과 벌크 상한 0.038 / 0.105 MPa√m는 입계 영률 50 % 감소 가정을 넣은 추정이다. 우리 쪽에도 K_Ic나 G_c 계산이 없어, Sørensen et al. 2025가 유리에서 제시한 전도도와 인성의 맞바꿈을 아직 시험할 수 없다. [근거: Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`); Sørensen et al. 2025 (`sorensen2025_li_thiosilicate_glass_fracture_conductivity`)]
- Griffith 환산이 실제 파괴 저항을 대표하는지에서 계산들이 엇갈린다. Lin et al. 2025는 이붕화물에서 두 값이 거의 일대일로 맞는다고 보았다. Yuan et al. 2026(LLZO 균열)은 Li 부격자가 움직이는 LLZO에서 선형 탄성 가정이 부족하다고 보았다. [근거: Lin et al. 2025 (`lin2025_diboride_mlip_fracture_orientation_mode`); Yuan et al. 2026 (`yuan2026_llzo_phase_instability_fracture_mlff`)]
- 사이클 중 응력이 용량 손실을 얼마나 일으키는지는 아직 분리되지 않았다. 검토 측은 Zhou et al. 2025의 식이 주는 용량 이동이 관찰된 입자 차이를 설명하기에 8–50배 모자란다고 본다. Jung et al. 2026과 Yuan et al. 2026(층상 막)도 강성 외의 변수를 함께 바꿨다. [근거: Zhou et al. 2025 (`zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode`); Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`); Yuan et al. 2026 (`yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal`)]

### 먼저 읽을 논문

1. Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`) — 황화물이 산화물보다 무르다는 기준선과, 우리 Li₆PS₅Cl 탄성값의 외부 앵커를 준다.
2. Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`) — 펠릿 전도도가 적층압과 결정도에 따라 얼마나 달라지는지 알아야 이 장의 다른 전도도 숫자를 읽을 수 있다.
3. Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`) — Li₆PS₅Cl 입계와 벽개 에너지를 직접 계산한 논문이고, 인성 추정에 어떤 가정이 들어가는지 보여 준다.
4. Borgsmiller et al. 2022 (`borgsmiller2022_lower_limit_fracture_toughness_ideal_strength`) — DFT 에너지로 낸 인성 하한이 어떤 규약에 기대는지 보여 주어, 경험식과 균열 MD 논문을 읽을 기준이 된다.
5. Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`) — 전해질 강성과 셀 열화를 실험으로 잇는 시도이자, 그 연결이 어디서 약한지를 함께 보여 준다.

## 이 장의 논문 (19편)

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
| `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` | Xie et al. 2024 | Effects of Grain Boundaries and Surfaces on Electronic and Mechanical Properties of Solid Electrolytes | 쌍정 입계의 분리 일이 벌크 벽개 에너지보다 작아 입계가 균열 시작점이 될 수 있고, 표면과 입계는 밴드갭 안에 국소 상태를 만든다. |
| `lin2025_diboride_mlip_fracture_orientation_mode` | Lin et al. 2025 | Machine-learning potentials predict orientation- and mode-dependent fracture in refractory diborides | MLIP 균열판 모사에서 이붕화물의 개시 인성은 방위에 따라 1.74–2.89 MPa·√m로 달라지고, Mode-II 성분은 균열을 기저면이나 피라미드면으로 꺾는다. |
| `sorensen2025_li_thiosilicate_glass_fracture_conductivity` | Sørensen et al. 2025 | Balancing fracture toughness and ionic conductivity in lithium thiosilicate glassy electrolytes | 고전 MD에서 Li₂S가 늘면 망목이 끊겨 K_Ic는 내려가고 전도도는 오르지만, 둘의 관계는 조성을 따라 함께 움직이는 상관이다. |
| `torii2025_lpscl_mechanical_anisotropy_dft` | Torii et al. 2025 | First-Principles Investigation of Mechanical Properties and Anisotropy of Argyrodite Li₆PS₅Cl Crystal Electrolytes | Li₆PS₅Cl은 인장에는 변형률 0.2까지 선형으로 버티지만 전단에는 변형률 0.007에서 Li₄Cl 형성과 함께 파괴된다. |
| `zhou2025_nonambient_thermodynamics_raman_stress_heterogeneity_composite_cathode` | Zhou et al. 2025 | Nonambient Thermodynamics in Solid-State Batteries | 라만 지도로 본 LPSC는 충전 때 인장 쪽으로 간다. 그러나 활물질의 응력과 기계 전위의 몫은 재지 않았다. |
| `cao2026_dual_binder_18um_sulfide_electrolyte_film` | Cao et al. 2026 | Dual‐Binder‐Enabled 18‐µm‐Thick High‐Conductivity Sulfide Electrolyte Film for High‐Energy‐Density All‐Solid‐State Batteries | PTFE 전구막에 LiTFSI-PMEMA를 접어 넣어 18 µm, 1.56 mS cm⁻¹ 막을 얻었지만, DFT 기반 수송 기전은 근거가 약하다. |
| `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` | Cox et al. 2026 | Influence of pressure on structure, stability and ionic conductivity of lithium argyrodite solid electrolytes | 격자는 조성에 관계없이 비슷하게 수축했지만, 무질서 셀의 리튬 전도도가 낮아지는 폭은 Cl과 Br의 비율에 따라 달랐다. |
| `jung2026_sio2_cosubstitution_mechanical_argyrodite` | Jung et al. 2026 | Enhancing the Mechanical Properties of Solid Electrolytes for Crack‐Resistant Cathodes in All‐Solid‐State Batteries | Li₆PS₅Cl에 Si와 O를 공치환해 탄성률을 올리자 NCM 복합 양극의 접촉 손실과 용량 감소가 줄었고, 대가로 이온전도도가 떨어졌다. |
| `li2026_sulfide_composite_membrane_interlayer` | Li et al. 2026 | Ultra‐High Ionic Conductivity Sulfide‐Based Composite Membranes Paired With Stable Interfacial Layer Enables High‐Energy‐Density All‐Solid‐State Batteries | LPSCB에 PTFE 1 wt%를 섞은 30 µm 막과 TFPC로 만든 LiF 층을 묶어 Li 금속 전고체 셀의 단락 전류와 수명을 높였다. |
| `yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal` | Yuan et al. 2026 | Stress homogenization enabled by a layered composite electrolyte for high-performance all-solid-state lithium metal batteries | 층상 SiO₂ 나노시트 막은 셀 압력 증가를 줄이고 셀 수명을 늘렸다. 그러나 응력 분포가 고르게 된다는 것은 측정으로 보이지 않았다. |
| `yuan2026_llzo_phase_instability_fracture_mlff` | Yuan et al. 2026 | Phase instability-coupled fracture behavior in garnet LLZO solid electrolytes: a machine learning-enabled atomistic study | 입방 LLZO에서는 균열 옆 응력이 국부 입방-정방 변태와 Li 재정렬을 일으켜 파괴가 빨라지고, Li 결핍은 이를 늦춘다고 원문은 적었다. |
