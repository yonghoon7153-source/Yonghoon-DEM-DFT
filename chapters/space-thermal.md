# 극한 열환경 전지 거동

우주배터리 · 장 `space-thermal` · 논문 18편 · 읽기 카드 18편

> 저온 방치 뒤 회복, 열사이클, 고온 구동, 적층압, 열팽창 불일치 아래에서 전지가 어떻게 바뀌는가.

## 장 서문 — 영하의 용량 손실은 계면과 접촉이 가른다

*읽기 카드 18편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-23*

극한 열환경에서 전고체전지가 용량을 잃는 이유로, 여기 모인 논문들은 전해질 벌크보다 양극 계면, 음극 중간층, 압력에 따른 접촉을 더 자주 지목한다. 다만 영하에서 무엇이 율속 단계인지는 셀 설계에 따라 달라지며, 합의는 아직 없다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`); Lee et al. 2027 (`lee2027_low_temperature_assb_review_se_cathode_anode_strategies`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`)]

영하 셀 시험은 −60 °C까지 보고됐지만 대부분 저율이거나 짧은 사이클이다. 저온 보관 뒤 상온 회복과 열사이클은 직접 시험한 결과가 없다. [근거: Hong et al. 2025 (`hong2025_assb_extreme_cold`); Lee et al. 2027 (`lee2027_low_temperature_assb_review_se_cathode_anode_strategies`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`)]

고온 쪽에서는 충방전 중 계면 분해물이 쌓인다는 결과가 나왔다. 이 분해물은 열폭주의 첫 발열에도 참여한다. [근거: Zhang et al. 2023 (`zhang2023_cryotem_tm_interdiffusion_se_poisoning`); Aktekin et al. 2024 (`aktekin2024_operando_xps_lpscl_decomposition`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 영하의 율속 단계

영하 전고체전지의 병목은 한 곳에 고정되지 않고, 한 계면을 고치면 다른 곳으로 옮겨간다. Lu et al. 2024는 Ni90 양극과 Li₆PS₅Cl로 만든 세 셀에서 양극 계면만 바꿨다. 그 결과 계면 활성화에너지는 60.19에서 41.39, 25.79 kJ mol⁻¹로 낮아졌다. −30 °C 용량비도 같은 순서로 2.1, 11.8, 26.9 %였다. 원문은 계면을 고친 뒤에는 율속이 전해질 입계로 넘어간다고 적었다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`)]

Lee et al. 2027이 모은 사례에서는 병목이 반대 방향으로도 움직였다. 전해질층을 요오드계로 바꾼 셀에서는 병목이 양극 쪽 접촉으로 옮겨갔고, 리뷰는 율속 단계에 아직 합의가 없다고 적었다. 음극도 병목이 될 수 있다. Kim et al. 2026의 무음극 파우치는 첫 방전용량이 45 °C의 200 mAh/g에서 5 °C의 50 mAh/g로 줄었고, 용량을 제한한 쪽은 주로 음극이었다. 5 °C 첫 충전에서는 은이 합금화되지 않았고 리튬이 탄소층 안에 쌓이면서 골격이 갈라졌다. [근거: Lee et al. 2027 (`lee2027_low_temperature_assb_review_se_cathode_anode_strategies`); Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`)]

### 전도도와 셀 용량

전해질 전도도가 저온에서 유지돼도 셀이 꺼낼 수 있는 용량은 전류에 크게 좌우된다. Hong et al. 2025의 비정질 전해질은 25 °C에서 5.91 mS cm⁻¹, −60 °C에서 0.07 mS cm⁻¹였고, 그 사이에서 Arrhenius 직선을 이뤘다. 같은 −60 °C에서 셀의 첫 방전 용량은 18 mA g⁻¹에서 51.94 mAh g⁻¹였고, 7.2 mA g⁻¹에서는 100.77 mAh g⁻¹였다. 검토 측은 200 h 넘는 충방전 동안 용량이 ≈52에서 ≈20 mAh g⁻¹로 줄었다고 읽었다. 같은 조건의 결정질 전해질 대조가 없어, 검토 측은 비정질 구조만의 효과를 가려냈다고 보지 않는다. [근거: Hong et al. 2025 (`hong2025_assb_extreme_cold`)]

액체 기준점 두 편도 전해질 수송과 셀 성능을 구분한다. Rustomji et al. 2017의 액화가스 전지는 −60 °C, C/10에서 +25 °C 방전용량의 60.6%를 냈다. 그러나 율속을 높이자 용량이 거의 사라졌고, 저항 성분 R2가 579.00 Ω·cm²까지 커졌다. FAN 전해액을 쓴 Lu et al. 2024는 −70 °C에서 11.9 mS cm⁻¹를 보였고, 파우치는 −65 °C에서 0.62 Ah를 냈다. 두 결과 모두 같은 조건의 전고체 완전셀과 비교하지 않았다. 검토 측은 FAN 파우치의 장기 무감쇠가 −50 °C 결과라고 지적한다. [근거: Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`); Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`)]

### 압력과 접촉 유지

리튬 금속 계면에서는 온도와 운전 중 적층압이 함께 박리 한계를 정한다. Spencer Jolly et al. 2021에서 1 MPa, 25 °C 셀은 첫 단계인 0.25 mA cm⁻²에서 이미 분극이 커졌다. 반면 5 MPa, 80 °C 셀은 2.5 mA cm⁻²까지 안정했다. 100 MPa로 압착한 뒤 압력을 푼 셀은 실패했고, 5 MPa를 유지하자 안정했다. −20 °C에서 잰 값은 박리 전류가 아니라 휴지 계면의 저항이다. 검토 측은 저항 곡선이 평탄해지는 ≈12 MPa를 저온 운전의 문턱으로 보지 않는다. [근거: Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`)]

Si 음극에서 보고된 저압 운전은 전해질과 셀 형식에 따라 다르게 읽어야 한다. Qin et al. 2025가 0 MPa에서 700 cycle 후 79.2 %를 유지한 전셀은 황화물이 아니라 복합 고분자 전해질을 썼다. 황화물 반쪽셀의 최저압 결과는 2 MPa에서 8 cycle이었다. Yan et al. 2026의 코인 전셀은 외압 장치 없이 73.3 %를 유지했지만, 15 MPa 가압 전셀은 96.4 %를 유지했다. 검토 측은 코인셀 스프링이 가한 적층압을 0 MPa로 인용하지 말라고 본다. 400 Wh kg⁻¹급을 계산한 Kim et al. 2025도 30 MPa에서 시험했다. [근거: Qin et al. 2025 (`qin2025_self_pressure_sic_anode`); Yan et al. 2026 (`yan2026_lif_libo2_si_anode_no_external_pressure`); Kim et al. 2025 (`kim2025_si_sulfide_ssb_energy_density`)]

### 열팽창과 응력

전극 사이 온도차가 만드는 열팽창 응력은 적층압 없이도 균열을 키울 수 있다는 계산이 나왔다. Pei et al. 2025의 LLZO 모델에서는 등온과 +30 K일 때 균열이 20 MPa까지 거의 자라지 않았고, 30 MPa에서 자랐다. 음극이 더 뜨거운 −30 K에서는 적층압을 가하지 않아도 균열이 자랐다. 원문은 −40 K에서 덴드라이트 최전방 거리의 등온 대비 증가율을 +892 %로 적었다. 검토 측은 이 결과가 전극 경계 온도를 고정한 계산이므로 열사이클의 근거가 될 수 없다고 본다. 또 열팽창계수 같은 물성값이 제시되지 않아 재현하기 어렵다고 본다. [근거: Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`)]

입자 수준의 응력은 DEM 두 편이 다뤘지만, 둘 다 온도를 넣지 않았다. Alabdali et al.는 단축 375 MPa 압밀이 입자에 큰 응력을 주는 반면, 5 MPa 등방 압밀에서는 응력이 6–16 MPa에 머문다고 적었다. So et al. 2022는 SE 코팅 시 25 MPa에서 SE percolation이 90 %를 넘었고, 혼합 방식은 360 MPa가 필요하다고 적었다. 온도 쪽 물성으로는 D'Amore et al. 2022가 Li₆PS₅Cl의 298 K 부피 열팽창 계수를 6.55 × 10⁻⁵ K⁻¹로 계산했다. 우리는 이런 열팽창계수 계산으로 비등온 모델의 물성값을 마련할 수 있다. 또 입자 모형에 탈압 뒤 냉각 단계를 더해 수축 차이에 따른 접촉 손실을 물을 수 있다. [근거: Alabdali et al. (`dem_mechanical_stresses_ssb_electrode_cycling`); So et al. 2022 (`so2022_dem_compaction_coated_particles_assb`); D'Amore et al. 2022 (`damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0`); Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`); Lee et al. 2027 (`lee2027_low_temperature_assb_review_se_cathode_anode_strategies`)]

### 고온 열화와 발열

고온이나 고전압 구동에서는 계면 분해물이 계면 너머까지 퍼져 쌓인다. Zhang et al. 2023은 45 °C, 81 MPa에서 충방전한 셀에서 약 10 nm 두께의 분해층을 관찰했다. 같은 셀에서 양극 입자로부터 500 nm 넘게 떨어진 전해질에서도 Ni·Co·Mn이 검출됐다. Aktekin et al. 2024는 Li 석출 전인 1.75 V vs Li⁺/Li에서 이미 Li₂S 신호가 커졌다고 보고했다. 2–4 V에서는 이 환원물이 다시 산화됐다. 검토 측은 Zhang et al. 2023의 운전 온도가 45 °C 하나뿐이어서 온도가 금속 이동을 얼마나 가속했는지는 알 수 없다고 본다. [근거: Zhang et al. 2023 (`zhang2023_cryotem_tm_interdiffusion_se_poisoning`); Aktekin et al. 2024 (`aktekin2024_operando_xps_lpscl_decomposition`)]

Wu et al. 2026은 충전 중 생긴 분해물이 열폭주의 첫 발열을 시작한다고 결론지었다. 4.5 V 충전 셀의 자기발열은 163.0 ± 8.5 °C에서 검출됐다. 새 전해질 조합의 첫 발열량은 149.2 J/g이었고, 미리 산화한 전해질 조합은 495.8 ± 47.6 J/g이었다. 양극에 섞는 전해질을 Li₄GeS₄로 바꾸자 첫 발열은 줄었지만, 셀은 324.0 ± 9.1 °C에서 여전히 열폭주했다. 우리는 충전 상한 4.25 V와 4.5 V에서 생기는 산화 분해물의 양을 비교해, 상한을 낮출 때 첫 발열 원료가 줄어드는지 검토할 수 있다. [근거: Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LIC 셀 양극 계면 활성화에너지 | 25.79 kJ mol⁻¹ | Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`) |
| 비정질 전해질 −60 °C 이온전도도 | 0.07 mS cm⁻¹ | Hong et al. 2025 (`hong2025_assb_extreme_cold`) |
| FAN 전해액 −70 °C 총 이온전도도 | 11.9 mS cm⁻¹ | Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`) |
| 리튬 5 MPa, 80 °C 안정 박리 전류 | 2.5 mA cm⁻² | Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`) |
| Ag–C 활성화 셀 5 °C 250사이클 유지율 | 87 % | Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`) |
| Li₆PS₅Cl 298 K 부피 열팽창 계수 | 6.55 × 10⁻⁵ K⁻¹ | D'Amore et al. 2022 (`damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0`) |
| 4.5 V 충전 셀 자기발열 개시 온도 | 163.0 ± 8.5 °C | Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) |
| 0 MPa 고분자 전셀 700 cycle 유지율 | 79.2 % | Qin et al. 2025 (`qin2025_self_pressure_sic_anode`) |

### 아직 열린 문제

- 영하에서 어느 과정이 율속 단계인지는 셀마다 답이 다르다. Lu et al. 2024는 Li₃InCl₆를 가장 좋은 계면으로 판정했다. 반면 우리 그룹 cha2024에서는 LIC 나노코팅의 100사이클 유지율이 80.8 %로, 맨 NCM의 83.1 %보다 나빴다. 우리는 LIC|LPSCl 접촉면적이 이 판정을 뒤집는다는 화해 가설을 두고 있다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`); Lee et al. 2027 (`lee2027_low_temperature_assb_review_se_cathode_anode_strategies`)]
- 저온 보관 뒤 상온 회복은 어느 논문에서도 직접 시험하지 않았다. Hong et al. 2025에는 저온 보관 뒤 회복 시험이 없다. Kim et al. 2026의 활성화 효과는 보관 기간 없이 확인한 결과다. Spencer Jolly et al. 2021의 −20 °C 측정은 휴지 저항만 다뤘다. 장비 쪽에서도 JEIO TECH 사양표는 5 °C 미만 연속 운전 시간을 명시하지 않는다. 그래서 검토 측은 −20 °C 장기 방치를 공칭 범위만으로 정할 수 없다고 본다. [근거: Hong et al. 2025 (`hong2025_assb_extreme_cold`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`); JEIO TECH TC3-ME-065 온도 챔버 공식 사양 — JEIO … (`jeio_tc3_me_065`)]
- 황화물 셀이 저압에서 오래 버티는지는 아직 근거가 약하다. 2 MPa 결과는 대조 음극 없는 반쪽셀 8 cycle이다. 외압 장치 없는 코인셀은 실제 적층압이 밝혀지지 않았다. 검토 측은 산화물 모델에서 나온 10 MPa 권고를 황화물 셀 설계값으로 옮길 근거가 없다고 본다. [근거: Qin et al. 2025 (`qin2025_self_pressure_sic_anode`); Yan et al. 2026 (`yan2026_lif_libo2_si_anode_no_external_pressure`); Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`)]
- 열사이클 중 수축 차이와 사이클 응력이 접촉을 얼마나 잃게 하는지는 계산과 실험 모두 비어 있다. Pei et al. 2025는 경계 온도를 고정했을 뿐이다. 우리 DEM도 제조 시점의 압밀 응력장만 계산해 왔다. [근거: Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`); Alabdali et al. (`dem_mechanical_stresses_ssb_electrode_cycling`); Lee et al. 2027 (`lee2027_low_temperature_assb_review_se_cathode_anode_strategies`)]

### 먼저 읽을 논문

1. Lee et al. 2027 (`lee2027_low_temperature_assb_review_se_cathode_anode_strategies`) — 영하 전고체전지의 병목을 전하 수송, 부반응, 접촉으로 나눈 틀을 주고, 표가 어느 온도와 조건까지 닿는지 알려 준다.
2. Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`) — 같은 셀에서 계면만 바꿔 저온 율속이 양극 계면에서 전해질 입계로 옮겨가는 것을 DRT와 Arrhenius로 보여 준다.
3. Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`) — 온도와 운전 중 적층압이 리튬 접촉 유지를 어떻게 함께 정하는지 가장 직접적으로 측정했다.
4. Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`) — 저온 병목이 음극 중간층에 있을 수 있음을 보이고, 첫 충전 온도로 이를 피하는 운용안을 제시한다.
5. Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) — 고온 쪽 끝에서 계면 분해물이 열폭주 첫 발열으로 이어지는 순서를 분리해 보여 준다.

## 이 장의 논문 (18편)

제 축의 장(주 장)은 그대로 두고 이 장에도 실은 논문이다. 우주 표지는 digest 의 `space:` 주석 그대로다.

| digest | 저자 · 연도 | 제목 | 주 장 | 우주 표지 | 한 줄 결론 |
|---|---|---|---|---|---|
| `dem_mechanical_stresses_ssb_electrode_cycling` | Alabdali et al. | Understanding mechanical stresses upon solid-state battery electrode cycling using discrete element method | 화학-기계 열화와 계면 (`dem-degrade`) | scenario=B · hyp=H4 · claim=V16 | 황화물 복합양극에서 등방 1–5 MPa 압밀은 단축 375 MPa와 비슷한 전도도를 내면서 입자 응력을 크게 낮추고, 사이클 중 응력은 AM과 SE 사이를 오간다. |
| `jeio_tc3_me_065` |  | JEIO TECH TC3-ME-065 온도 챔버 공식 사양 — JEIO TECH | 인접 분야와 기초 이론 (`se-adjacent`) | scenario= · hyp= · claim=V22 | TC3-ME-065의 공칭 범위는 −20~100 °C지만 5 °C 미만의 연속 운전 허용 시간은 운전 환경에 따라 달라질 수 있다. |
| `rustomji2017_liquefied_gas_electrolytes` | Rustomji et al. 2017 | Liquefied gas electrolytes for electrochemical energy storage devices | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=E · hyp= · claim=V27 | 가압 액화가스 전해액을 쓴 리튬 금속 전지는 −60 °C에서 C/10으로 충전과 방전을 모두 수행해 +25 °C 방전용량의 60.6%를 냈다. |
| `spencerjolly2021_li_anode_voiding_temperature` | Spencer Jolly et al. 2021 | Temperature Dependence of Lithium Anode Voiding in Argyrodite Solid-State Batteries | 음극 · 리튬 금속 계면 (`se-anode`) | scenario=C · hyp=H3,H4 · claim=V10 | Li₆PS₅Cl과 맞닿은 리튬은 온도와 적층압이 높을수록 더 큰 박리 전류를 견뎠지만, −20 °C에서 확인한 것은 휴지 상태의 저항 변화다. |
| `damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0` | D'Amore et al. 2022 | From symmetry breaking in the bulk to phase transitions at the surface: a quantum-mechanical exploration of Li₆PS₅Cl argyrodite superionic conductor | 접촉역학과 소성 (`dem-contact`) | scenario=B · hyp=H4 · claim=V14 | 입방 Li₆PS₅Cl은 준안정하고, 화학량론 표면은 한쪽에 Li₂S와 LiCl이 드러나며 두 면 평균 표면 에너지는 0.29–0.34 J/m²다. |
| `so2022_dem_compaction_coated_particles_assb` | So et al. 2022 | Simulation of the compaction of an all-solid-state battery cathode with coated particles using the discrete element method | 복합양극 미세구조 (`dem-micro`) | scenario= · hyp=H4 · claim=V16 | core-shell SE 코팅은 25 MPa에서도 SE percolation이 90 %를 넘지만, 저압에서는 AM-AM 전자 접촉을 차폐한다. |
| `zhang2023_cryotem_tm_interdiffusion_se_poisoning` | Zhang et al. 2023 | Transition-metal interdiffusion and solid electrolyte poisoning in all-solid-state batteries revealed by cryo-TEM | 양극 계면과 코팅 (`se-cathode`) | scenario= · hyp=H3 · claim=V17 | 방전용량이 대체로 유지됐지만 양극 입자에서 500 nm 넘게 떨어진 전해질에서는 Ni·Co·Mn이, 갈라진 양극 입계에서는 S가 검출됐다. |
| `aktekin2024_operando_xps_lpscl_decomposition` | Aktekin et al. 2024 | Operando Photoelectron Spectroscopy Analysis of Li₆PS₅Cl Electrochemical Decomposition Reactions in Solid-State Batteries | 음극 · 리튬 금속 계면 (`se-anode`) | scenario= · hyp=H3 · claim=V17 | Li 석출 전인 1.75 V vs Li⁺/Li에서 이미 Li₂S 신호가 커졌고, 이후 2–4 V에서는 계면 환원물이 다시 산화됐다. |
| `lu2024_ligand_channel_ultrafast_li_conduction` | Lu et al. 2024 | Ligand-channel-enabled ultrafast Li-ion conduction | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=E · hyp= · claim=V27 | 1.3 M LiFSI/FAN은 −70 °C에서 11.9 mS cm⁻¹를 보였고, 흑연‖NMC811 파우치는 −65 °C에서 0.62 Ah를 냈다. |
| `lu2024_lowtemp_assb_li2zro3_interface` | Lu et al. 2024 | Superior Low-Temperature All-Solid-State Battery Enabled by High-Ionic-Conductivity and Low-Energy-Barrier Interface | 양극 계면과 코팅 (`se-cathode`) | scenario=C · hyp=H1,H3 · claim=V12 | −30 °C 성능은 양극 계면이 좌우하고, Li₃InCl₆로 계면을 고치면 율속이 전해질 입계로 넘어간다. |
| `hong2025_assb_extreme_cold` | Hong et al. 2025 | All-solid-state batteries designed for operation under extreme cold conditions | 다른 전해질 계열 (`se-family`) | scenario=C,D,E · hyp= · claim=V11 | 양극 쪽에 비정질 전해질을, 음극 쪽에 황화물 전해질을 댄 펠릿 셀은 −60 °C 챔버에서 낮은 전류로 200 h 넘게 충방전했다. |
| `kim2025_si_sulfide_ssb_energy_density` | Kim et al. 2025 | Pushing the Limits: Maximizing Energy Density in Silicon Sulfide Solid‐State Batteries | 음극 · 리튬 금속 계면 (`se-anode`) | scenario=A,B · hyp=H3,H5 · claim=V26 | 50 °C 설계의 specific energy는 재료 기준 400.69 Wh kg⁻¹, 포장까지 포함한 가상 단층 셀 기준 228.3 Wh kg⁻¹로 계산됐다. |
| `pei2025_assb_abnormal_thermal_crack_dendrite` | Pei et al. 2025 | All-solid-state battery safety in abnormal thermal situations: Crack propagation and lithium dendrite growth | 화학-기계 열화와 계면 (`dem-degrade`) | scenario=B,C · hyp=H3,H4 · claim=V16 | 음극이 양극보다 뜨거운 산화물 전해질 모델에서는 적층압을 가하지 않아도 음극 계면의 초기 결함에서 균열이 자랐다. |
| `qin2025_self_pressure_sic_anode` | Qin et al. 2025 | Self-Pressure Silicon–Carbon Anodes for Low-External-Pressure Solid-State Li-Ion Batteries | 음극 · 리튬 금속 계면 (`se-anode`) | scenario=A,B · hyp=H4,H5 · claim=V26 | 탄소망으로 감싼 음극은 대조 음극보다 덜 부풀었고, 외압 없이 장기 구동한 전셀은 황화물이 아닌 복합 고분자 전해질을 썼다. |
| `kim2026_agc_anodeless_lowtemp_pouch` | Kim et al. 2026 | Low-temperature operation of Ag—C based anodeless all-solid-state pouch cells | 음극 · 리튬 금속 계면 (`se-anode`) | scenario=C · hyp=H1,H5 · claim=V13 | 무음극 파우치에서 첫 충전만 45 °C로 해 은을 리튬과 합금화하면 이후 5 °C에서도 탄소층 손상 없이 리튬이 고르게 쌓인다. |
| `wu2026_sulfide_assb_dual_stage_thermal_runaway` | Wu et al. 2026 | Electrochemical initiation and chemical reaction cascades in dual-stage thermal runaway in sulfide-based all-solid-state batteries | 전기화학 · 화학 안정성 (`se-stability`) | scenario=A,B,D · hyp=H3 · claim=V15 | 가열하면 충전 중 생긴 계면 분해물이 양극의 격자산소와 먼저 반응하고, 뒤이어 벌크 전해질과 양극이 고체 상태로 반응해 더 큰 열을 낸다. |
| `yan2026_lif_libo2_si_anode_no_external_pressure` | Yan et al. 2026 | LiF/LiBO₂ -Rich Silicon-Based Anode Enabling Stable Operation of Sulfide All-Solid-State Lithium-Ion Batteries without Extra External Pressure | 음극 · 리튬 금속 계면 (`se-anode`) | scenario=A,B · hyp=H4,H5 · claim=V26 | LiF와 LiBO₂로 개질한 Si를 흑연과 섞은 황화물 전셀은 외압 장치 없이 작동했지만, 15 MPa에서 용량 유지율이 더 높았다. |
| `lee2027_low_temperature_assb_review_se_cathode_anode_strategies` | Lee et al. 2027 | Low-Temperature All-Solid-State Batteries | 분야 지도와 리뷰 (`se-review`) | scenario=C,D,E · hyp= · claim=V11,V12,V27 | 영하에서는 느린 이온 이동에 부반응층의 저항과 접촉 손실이 겹치므로, 고체전해질의 전도도만 높여서는 충분하지 않다. |
