# 기계 · 열 물성과 막 공정

전해질 · 계면 · 장 `se-mech` · 논문 18편 · 읽기 카드 18편

> 탄성 상수, 압력에 따른 전도도, 열전도, 전해질 막 제조.

## 장 서문 — 무른 황화물 전해질의 성능은 압력과 입계가 가른다

*읽기 카드 18편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-23*

아지로다이트 Li₆PS₅Cl은 계산으로 보면 산화물보다 무르고 탄성 지표로는 연성이다. 그러나 전단과 입계에서는 쉽게 부서질 수 있다는 계산이 나와 있다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`)]

펠릿과 막에서 잰 이온전도도는 적층압, 결정도, 밀링, 바인더, 보정 방식에 따라 크게 달라진다. 그래서 결정 고유값과 펠릿 값을 가려 읽어야 한다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`); Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`); Li et al. 2026 (`li2026_sulfide_composite_membrane_interlayer`)]

파괴 인성은 경험식, DFT 에너지, 원자 균열 모사로 어림한다. 그러나 황화물 전해질에 쓰면 외삽이거나 가정이 붙은 추정에 머문다. [근거: Mazhnik · Oganov 2019 (`mazhnik2019_hardness_fracture_toughness_model`); Niu et al. 2019 (`niu2019_fracture_toughness_model_solids`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`); Sørensen et al. 2025 (`sorensen2025_li_thiosilicate_glass_fracture_conductivity`)]

### 아지로다이트 강성

계산으로 본 Li₆PS₅Cl은 범함수가 달라도 무른 영역에 놓인다. Deng et al. 2016은 PBEsol 질서 모델로 E=22.1, G=8.1 GPa를 얻었다. 같은 계산에서 thiophosphate는 23종 가운데 가장 무른 물질군이었다. Torii et al. 2025는 PBE-D3로 E=27.4, G=10.0 GPa를 얻었고, 검토 측은 D3 보정 때문에 이 절대값이 D3 없는 PBE보다 계통적으로 높다고 본다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

탄성 지표는 연성을 가리키지만, 전단을 직접 건 계산은 취성을 보인다. Deng et al. 2016에서 Li₆PS₅Cl의 G/B=0.28은 23종 중 최저였고, Torii et al. 2025의 B/G도 3.46으로 연성 판정이었다. 그러나 Torii et al. 2025에서 {001} 면에 평행한 전단은 변형률 0.007에서 응력을 급락시켰다. 원문은 Cl이 Li 쪽으로 끌려가 Li₄Cl 단위를 만드는 것을 그 원인으로 적었다. 검토 측은 이 값이 특정 전단 경로와 Li 무질서를 평균하지 않은 질서 모델의 값이라고 본다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`)]

### 인성을 어림하는 법

인성 어림식은 탄성률에서 출발하든 DFT 에너지에서 출발하든 황화물 전해질에 쓰면 외삽이거나 가정이 붙은 추정이다. Niu et al. 2019와 Mazhnik · Oganov 2019의 경험식은 보정 자료에 Li 화합물과 황화물 전해질이 없고, 검토 측은 둘 다 표본 내 맞춤이라고 본다. Borgsmiller et al. 2022는 이상 강도 곡선의 면적으로 K_IC 하한을 냈지만, 검토 측은 그 G가 셀 길이 규약에 비례한다고 본다. Xie et al. 2024는 Li₆PS₅Cl 쌍정 입계의 분리 일 최소 0.11 J m⁻²가 벽개 에너지 0.43 J m⁻²보다 작아 입계가 균열 시작점이 될 수 있다고 적었다. 그 K_Ic 추정에는 입계 영률 50 % 감소 가정이 들어 있어, 검토 측은 상한과 하한의 비가 가정으로 정해진다고 본다. [근거: Mazhnik · Oganov 2019 (`mazhnik2019_hardness_fracture_toughness_model`); Niu et al. 2019 (`niu2019_fracture_toughness_model_solids`); Borgsmiller et al. 2022 (`borgsmiller2022_lower_limit_fracture_toughness_ideal_strength`); Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`)]

원자 균열 모사는 Griffith 환산이 놓치는 거동을 보이지만, 대상은 황화물 결정이 아니라 이붕화물, 티오실리케이트 유리, LLZO다. Yuan et al. 2026의 LLZO 연구에서 Griffith 환산 K_IC는 c-LLZO 0.525, t-LLZO 0.532 MPa m^0.5로 거의 같았지만 균열 MD에서는 t-LLZO만 응력이 떨어지지 않았다. 검토 측은 변종마다 궤적이 하나뿐이라 입방 두 변종 사이의 지연은 판단할 수 없다고 본다. Sørensen et al. 2025는 Li₂S가 늘면 K_Ic가 내려가고 전도도가 오른다고 보고했지만, 검토 측은 시뮬 E가 실측의 약 두 배라 방향만 쓸 수 있다고 본다. Lin et al. 2025는 이붕화물의 개시 인성이 균열 방위에 따라 1.74–2.89 MPa·√m로 달라진다고 보였다. [근거: Lin et al. 2025 (`lin2025_diboride_mlip_fracture_orientation_mode`); Sørensen et al. 2025 (`sorensen2025_li_thiosilicate_glass_fracture_conductivity`); Yuan et al. 2026 (`yuan2026_llzo_phase_instability_fracture_mlff`)]

### 펠릿 값과 고유값

황화물 펠릿의 이온전도도는 결정도, 적층압, 밀링 이력에 따라 달라진다. Cronau et al. 2021은 비정질과 유리세라믹은 제작압으로 소결되지만 미세결정은 소결되지 않는다고 보였다. 그래서 어닐링하지 않은 미세결정 펠릿은 200–250 MPa 이상의 적층압에서야 평탄값에 닿았다. Cronau et al. 2022에서는 습식 밀링을 길게 할수록 전도도가 2.5에서 0.36 mS/cm까지 떨어졌다. 검토 측은 입경과 밀링 손상이 밀링 시간과 함께 움직여, 이 결과로 전도도를 입자크기의 함수로 말할 수 없다고 본다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cronau et al. 2022 (`cronau2022_wet_milling_particle_size_ionic_conductivity`)]

공극과 접촉을 빼고 고유값을 보려는 시도는 외삽이나 작은 계산 셀에 기댄다. Böger et al. 2023은 밀도가 다른 펠릿에 멱법칙을 맞춰 Li₆PS₅Cl의 실온 치밀 열전도도를 0.66 ± 0.06 W m⁻¹ K⁻¹로 외삽했다. 같은 연구에서 이온전도도는 조성에 따라 다섯 자릿수 넘게 달라졌지만 열전도도 차이는 약 50 %였다. Cox et al. 2026은 기공 없는 결정 셀에 정수압을 걸어, 무질서 셀의 활성화 에너지가 상압 0.14–0.16 eV보다 10 GPa에서 높다고 계산했다. 원문은 작은 셀이 전도도를 과대평가할 수 있다고 보아 절대값보다 압력에 따른 변화에 무게를 둔다. [근거: Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`); Cox et al. 2026 (`cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse`)]

### 얇은 막과 바인더

건식 자립막은 얇게 만들 수 있지만 바인더가 전도도를 깎는다. Cao et al. 2026의 18 µm 막은 1.56 mS cm⁻¹로, PTFE 전구막의 2.67 mS cm⁻¹보다 낮았다. 검토 측은 전도성 바인더의 향상이 5 wt% PTFE 대조막과 비교할 때만 나타난다고 본다. 원문의 DFT 장벽 서열도 검토 측은 같은 논문의 실측과 차수가 맞지 않는다고 본다. [근거: Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`)]

Li et al. 2026의 막 전도도는 보정 조건에 크게 기댄다. 원문은 배선과 접촉 저항 1.86 Ω을 뺀 뒤 9.8 mS cm⁻¹을 보고했다. 검토 측은 이 보정이 원값의 83 %에 해당하고, 보정하지 않으면 ≈1.7 mS cm⁻¹이라고 본다. 두 연구 모두 대칭셀 임계전류밀도가 대조보다 높았다고 보고했다. [근거: Li et al. 2026 (`li2026_sulfide_composite_membrane_interlayer`); Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`)]

### 셀 속 응력과 강성

전해질에 걸리는 응력은 전극 부피 변화와 계면 분해에서 생기고, 그 계산값과 측정값에는 조건이 강하게 붙는다. Tian et al. 2020은 LiPON 분해 계면층의 수축이 1.2 C 충전보다 큰 응력을 만든다고 계산했다. LiPON의 최대 제1주응력은 fixed side, 계면층 50 nm에서 26.8 GPa였고, 검토 측은 이를 가장자리 집중 값이자 선형 탄성이 깨진다는 신호로 읽는다. Yuan et al. 2026의 층상 SiO₂ 고분자 막 연구는 파우치 셀의 압력 증가를 줄였다고 보고했다. 검토 측은 원자료로 다시 잰 변동계수가 두 셀에서 거의 같아 응력 균질화는 보이지 않는다고 본다. [근거: Tian et al. 2020 (`tian2020_electrochemo_mechanical_stress_assb`); Yuan et al. 2026 (`yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal`)]

전해질을 단단하게 하면 양극 열화가 줄지만 이온전도도를 잃는다는 보고가 있다. Jung et al. 2026에서 Si/O 공치환 전해질의 AFM 영률은 16.6에서 21.2 GPa로 올랐다. 같은 전해질을 쓴 NCM 셀의 장기 사이클 용량유지율은 83.9에서 90.8 %로 높았다. 대가로 이온전도도는 떨어졌다. 검토 측은 분리층까지 각자의 SE를 써서 셀 차이를 복합 양극 안 SE의 효과로만 돌릴 수 없다고 본다. [근거: Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₆PS₅Cl E와 G, PBEsol 질서 모델 | E=22.1 / G=8.1 GPa | Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`) |
| Li₆PS₅Cl 전단 파괴 변형률, PBE-D3 | 0.007 (0.7 %) | Torii et al. 2025 (`torii2025_lpscl_mechanical_anisotropy_dft`) |
| Li₆PS₅Cl 입계 분리 일 최소, {111} 쌍정 | 0.11 J m⁻² | Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`) |
| µC 펠릿 평탄 도달 적층압, 어닐링 없음 | > 200–250 MPa | Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`) |
| Li₆PS₅Cl 치밀 외삽 열전도도, 실온 | 0.66 ± 0.06 W m⁻¹ K⁻¹ | Böger et al. 2023 (`boger2023_thermal_conductivity_argyrodite_lgps`) |
| USF 건식막 이온전도도, 18 µm | 1.56 mS cm⁻¹ | Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`) |
| HICCM 막 전도도, 1.86 Ω 보정 뒤 | 9.8 mS cm⁻¹ | Li et al. 2026 (`li2026_sulfide_composite_membrane_interlayer`) |
| LiPON 최대 제1주응력(fixed, 50 nm) | 26.8 GPa | Tian et al. 2020 (`tian2020_electrochemo_mechanical_stress_assb`) |

### 아직 열린 문제

- 할라이드 치환이 탄성을 어느 방향으로 바꾸는지 정리되지 않았다. Deng et al. 2016의 계산에서는 Cl을 I로 바꾸면 E가 +36 % 단단해지지만, 검토 측은 이 방향이 실험과 반대라고 본다. Cox et al. 2026의 원문은 Br 격자가 더 무르다고 해석했다. [근거: Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`); Cox et al. 2026 (`cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse`)]
- Li₆PS₅Cl의 파괴 인성은 입계 에너지에 가정을 얹은 추정뿐이다. 경험식은 황화물에 쓰면 외삽이고, 원자 균열 모사는 다른 물질에서만 이루어졌다. [근거: Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`); Mazhnik · Oganov 2019 (`mazhnik2019_hardness_fracture_toughness_model`); Niu et al. 2019 (`niu2019_fracture_toughness_model_solids`); Lin et al. 2025 (`lin2025_diboride_mlip_fracture_orientation_mode`); Sørensen et al. 2025 (`sorensen2025_li_thiosilicate_glass_fracture_conductivity`); Yuan et al. 2026 (`yuan2026_llzo_phase_instability_fracture_mlff`)]
- 펠릿 실험은 MPa 단위 적층압을, 결정 계산은 GPa 단위 정수압을 다룬다. 운전 압력에서 결정 내부 전도도가 얼마나 바뀌는지는 두 연구 사이에서 비어 있다. [근거: Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`); Cox et al. 2026 (`cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse`)]
- 강성과 전도도가 맞바뀌는지는 정해지지 않았다. Sørensen et al. 2025의 유리 MD와 Jung et al. 2026의 공치환 실험은 같은 방향을 보였지만, 검토 측은 유리의 관계를 네 점의 상관으로만 본다. 우리 두 조성에서는 E_VRH가 전도도와 같은 방향으로 움직여 유리 계의 방향을 옮겨 쓰지 않는다. [근거: Sørensen et al. 2025 (`sorensen2025_li_thiosilicate_glass_fracture_conductivity`); Jung et al. 2026 (`jung2026_sio2_cosubstitution_mechanical_argyrodite`)]

### 먼저 읽을 논문

1. Deng et al. 2016 (`deng2016_elastic_superionic_electrolytes_dft`) — 황화물을 포함한 23종의 탄성텐서를 한 방법으로 계산해 이 장의 강성 비교 기준점이 된다.
2. Cronau et al. 2021 (`cronau2021_stack_pressure_ionic_conductivity`) — 펠릿 전도도가 제작압과 적층압에 어떻게 묶이는지 보여 주어 이후의 전도도 수치를 읽는 조건을 준다.
3. Xie et al. 2024 (`xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes`) — Li₆PS₅Cl 입계와 벽개 에너지를 직접 계산해 황화물 파괴 논의의 출발점이 된다.
4. Borgsmiller et al. 2022 (`borgsmiller2022_lower_limit_fracture_toughness_ideal_strength`) — DFT 에너지로 낸 인성이 하한으로 무엇을 뜻하고 어떤 규약에 기대는지 보여 준다.
5. Cao et al. 2026 (`cao2026_dual_binder_18um_sulfide_electrolyte_film`) — 건식 막 공정에서 바인더와 대조군 선택이 전도도 해석을 어떻게 바꾸는지 보여 준다.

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
| `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` | Xie et al. 2024 | Effects of Grain Boundaries and Surfaces on Electronic and Mechanical Properties of Solid Electrolytes | 쌍정 입계의 분리 일이 벌크 벽개 에너지보다 작아 입계가 균열 시작점이 될 수 있고, 표면과 입계는 밴드갭 안에 국소 상태를 만든다. |
| `lin2025_diboride_mlip_fracture_orientation_mode` | Lin et al. 2025 | Machine-learning potentials predict orientation- and mode-dependent fracture in refractory diborides | MLIP 균열판 모사에서 이붕화물의 개시 인성은 방위에 따라 1.74–2.89 MPa·√m로 달라지고, Mode-II 성분은 균열을 기저면이나 피라미드면으로 꺾는다. |
| `sorensen2025_li_thiosilicate_glass_fracture_conductivity` | Sørensen et al. 2025 | Balancing fracture toughness and ionic conductivity in lithium thiosilicate glassy electrolytes | 고전 MD에서 Li₂S가 늘면 망목이 끊겨 K_Ic는 내려가고 전도도는 오르지만, 둘의 관계는 조성을 따라 함께 움직이는 상관이다. |
| `torii2025_lpscl_mechanical_anisotropy_dft` | Torii et al. 2025 | First-Principles Investigation of Mechanical Properties and Anisotropy of Argyrodite Li₆PS₅Cl Crystal Electrolytes | Li₆PS₅Cl은 인장에는 변형률 0.2까지 선형으로 버티지만 전단에는 변형률 0.007에서 Li₄Cl 형성과 함께 파괴된다. |
| `cao2026_dual_binder_18um_sulfide_electrolyte_film` | Cao et al. 2026 | Dual‐Binder‐Enabled 18‐µm‐Thick High‐Conductivity Sulfide Electrolyte Film for High‐Energy‐Density All‐Solid‐State Batteries | PTFE 전구막에 LiTFSI-PMEMA를 접어 넣어 18 µm, 1.56 mS cm⁻¹ 막을 얻었지만, DFT 기반 수송 기전은 근거가 약하다. |
| `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` | Cox et al. 2026 | Influence of pressure on structure, stability and ionic conductivity of lithium argyrodite solid electrolytes | 격자는 조성에 관계없이 비슷하게 수축했지만, 무질서 셀의 리튬 전도도가 낮아지는 폭은 Cl과 Br의 비율에 따라 달랐다. |
| `jung2026_sio2_cosubstitution_mechanical_argyrodite` | Jung et al. 2026 | Enhancing the Mechanical Properties of Solid Electrolytes for Crack‐Resistant Cathodes in All‐Solid‐State Batteries | Li₆PS₅Cl에 Si와 O를 공치환해 탄성률을 올리자 NCM 복합 양극의 접촉 손실과 용량 감소가 줄었고, 대가로 이온전도도가 떨어졌다. |
| `li2026_sulfide_composite_membrane_interlayer` | Li et al. 2026 | Ultra‐High Ionic Conductivity Sulfide‐Based Composite Membranes Paired With Stable Interfacial Layer Enables High‐Energy‐Density All‐Solid‐State Batteries | LPSCB에 PTFE 1 wt%를 섞은 30 µm 막과 TFPC로 만든 LiF 층을 묶어 Li 금속 전고체 셀의 단락 전류와 수명을 높였다. |
| `yuan2026_layered_composite_electrolyte_stress_homogenization_li_metal` | Yuan et al. 2026 | Stress homogenization enabled by a layered composite electrolyte for high-performance all-solid-state lithium metal batteries | 층상 SiO₂ 나노시트 막은 셀 압력 증가를 줄이고 셀 수명을 늘렸다. 그러나 응력 분포가 고르게 된다는 것은 측정으로 보이지 않았다. |
| `yuan2026_llzo_phase_instability_fracture_mlff` | Yuan et al. 2026 | Phase instability-coupled fracture behavior in garnet LLZO solid electrolytes: a machine learning-enabled atomistic study | 입방 LLZO에서는 균열 옆 응력이 국부 입방-정방 변태와 Li 재정렬을 일으켜 파괴가 빨라지고, Li 결핍은 이를 늦춘다고 원문은 적었다. |
