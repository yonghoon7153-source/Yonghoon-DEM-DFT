# 극한 열환경 전지 거동

우주배터리 · 장 `space-thermal` · 논문 17편 · 읽기 카드 17편

> 저온 방치 뒤 회복, 열사이클, 고온 구동, 적층압, 열팽창 불일치 아래에서 전지가 어떻게 바뀌는가.

## 장 서문 — 극한 온도에서 전지를 가르는 것은 계면과 압력이다

*읽기 카드 17편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

극한 온도에서 전지 성능을 가른 곳은 전해질 벌크보다 전극 계면과 그 접촉이었다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`); Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`)]

온도와 적층압을 올리면 리튬 박리와 음극 활성화가 나아지지만, 충전 중 계면에 쌓인 분해물은 가열 때 첫 발열을 일으킨다. [근거: Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

작동하지 않은 채 저온에 두었다가 되돌린 회복과 반복 열사이클은 아직 직접 시험되지 않았다. [근거: Hong et al. 2025 (`hong2025_assb_extreme_cold`); Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`)]

### 저온 병목은 어디인가

저온 셀의 용량을 묶는 곳으로는 전해질 벌크보다 전극 쪽 계면이 지목됐다. Lu et al. 2024의 세 고체 셀은 계면 활성화에너지가 낮을수록 −30 °C 용량비가 높았고, 그 값은 맨 셀 2.1 %, Li₃InCl₆(LIC) 셀 26.9 %였다. 원문은 세 셀의 차이가 계면 하나뿐이라고 적었지만, LIC 셀은 복합양극 catholyte와 분리막까지 바꾼 셀이다. Kim et al. 2026의 무음극 파우치에서는 양극만 따로 시험하면 저온 손실이 작았고, Ag–C 중간층에서 리튬을 다시 꺼낼 때 용량이 크게 줄었다. 입계가 없는 비정질 전해질을 쓴 Hong et al. 2025에서도 원문은 −60 °C의 분극을 이중층 전해질과 양극 계면의 느린 이온 수송으로 해석했다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Hong et al. 2025 (`hong2025_assb_extreme_cold`)]

검토 측은 액체 전해액의 극저온 충방전을 전고체전지와 견줄 실험실 기준점으로 본다. Lu et al. 2024의 FAN 전해액은 −70 °C에서 총 이온전도도 11.9 mS cm⁻¹를 보였고, 이 값에는 양이온과 음이온이 함께 기여한다. 온도와 측정 대상이 다르지만 Hong et al. 2025의 비정질 고체전해질 펠릿은 −60 °C에서 0.07 mS cm⁻¹였다. Rustomji et al. 2017의 액화가스 전지도 극저온에서는 저율로만 용량을 냈고, 율속을 높이자 용량이 거의 사라졌다. 두 액체 연구 모두 같은 온도와 부하에서 전고체 완전셀을 돌린 대조가 없어 셀 성능의 우열은 정해지지 않았다. [근거: Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`); Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`); Hong et al. 2025 (`hong2025_assb_extreme_cold`)]

### 압력은 얼마나 필요한가

리튬 금속 계면에서는 성형 때 누른 압력보다 운전 중 걸린 압력이 접촉을 지켰다. Spencer Jolly et al. 2021에서 100 MPa로 압착한 뒤 압력을 푼 셀은 첫 반주기 끝에 전압이 치솟았지만, 재압착 뒤 5 MPa를 유지하자 같은 전류에서 안정했다. −20 °C에서는 쉬는 계면의 전하전달 저항이 압력을 높일수록 계속 줄었고, 원문은 ≈12 MPa에 이르러야 곡선이 평탄해진다고 적었다. 검토 측은 이 압력을 저온 운전의 문턱으로 보지 않는데, 높은 압력 쪽의 적합 오차막대가 겹치고 그 온도의 박리 시험도 없기 때문이다. 우리 리튬 접촉 모형은 압력의 역수에 따른 저온 전하전달 저항 변화와 박리 전류의 안정·실패 구간을 각각 재현하는지로 검증할 수 있다. [근거: Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`)]

외압 장치 없이 작동했다는 실리콘 음극 결과는 적층압이 필요 없다는 결론과 구별된다. Yan et al. 2026의 전셀은 스프링과 스페이서가 적층압을 가하는 코인셀이었고, 원문은 그 값을 밝히지 않았다. 같은 연구에서 15 MPa를 건 전셀은 같은 충방전율로 더 오래 돌고도 더 높은 비율의 용량을 남겼다. Qin et al. 2025에서 외압 없이 장기 구동한 전셀은 황화물이 아닌 복합 고분자 전해질을 썼다. 황화물 반쪽셀에서 가장 낮은 2 MPa로 보고된 것은 8 cycle이었고, 높은 외압 시험과는 전극 제조법도 달랐다. [근거: Yan et al. 2026 (`yan2026_lif_libo2_si_anode_no_external_pressure`); Qin et al. 2025 (`qin2025_self_pressure_sic_anode`)]

### 고온의 이득과 대가

높은 온도는 리튬 계면이 견디는 전류를 키웠고, 따뜻한 첫 충전 한 번은 이후 저온 용량까지 바꿨다. Spencer Jolly et al. 2021의 리튬 셀은 같은 적층압에서 온도까지 높였을 때 가장 큰 박리 전류를 견뎠다. 원문은 온도와 응력이 높을수록 크리프로 계면에 공급되는 리튬이 늘어난다고 해석했다. Kim et al. 2026에서 처음부터 5 °C로 충전한 파우치의 첫 방전용량은 48 mAh/g이었고, 첫 충전만 45 °C에서 한 셀은 같은 저온에서 ≈ 173 mAh/g을 냈다. 원문은 따뜻한 첫 충전에서 은이 리튬과 합금화해 이후 저온에서도 탄소층 손상 없이 리튬이 고르게 쌓인다고 보았다. [근거: Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`)]

고온 구동의 수송 이득과 비가역 열화를 가르는 대조는 아직 부족하다. Zhang et al. 2023은 45 °C에서 충방전한 셀의 양극 접촉면에서 약 10 nm 두께의 분해층을 보았다. Ni·Co·Mn은 그 층 너머, 양극 이차입자에서 500 nm 넘게 떨어진 전해질에서도 검출됐다. 검토 측은 충방전 온도가 하나뿐이라 온도가 금속 이동을 얼마나 가속했는지는 알 수 없다고 본다. Kim et al. 2025의 실리콘 셀에서도 검토 측은 고온에서 꺼내 쓴 용량이 함께 커졌으므로 낮은 유지율을 고온 부반응만으로 설명할 수 없다고 본다. [근거: Zhang et al. 2023 (`zhang2023_cryotem_tm_interdiffusion_se_poisoning`); Kim et al. 2025 (`kim2025_si_sulfide_ssb_energy_density`)]

### 첫 발열은 어디서

Wu et al. 2026은 충전한 황화물 셀의 첫 발열을 충전 중 생긴 계면 분해물과 양극 격자산소의 반응으로 해석했다. 4.5 V까지 충전한 셀은 평균 163.0 ± 8.5 °C에서 자기발열이 검출됐다. 리튬을 뺀 양극재에 미리 산화한 전해질을 섞으면 새 전해질보다 첫 발열이 컸고 SO₂ 신호도 뚜렷했다. 양극 속 전해질을 Li₄GeS₄로 바꾸자 첫 발열은 줄었지만 셀의 열폭주는 지연됐을 뿐 사라지지 않았다. 검토 측은 이 자기발열 개시 온도를 소형 셀의 단열 시험에서 처음 검출한 온도로 읽으며, 정상 운전 상한이나 팩의 폭주 온도로 보지 않는다. [근거: Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

계면 분해물은 셀이 거친 전위 이력에 따라 생기고, 다시 산화되기도 한다. Aktekin et al. 2024는 Li 석출 전인 1.75 V vs Li⁺/Li에서 이미 Li₂S 신호가 커진 것을 보았다. 전위를 다시 올리자 이미 생긴 환원물이 재산화됐고, Li를 다시 석출하자 Li₂S와 Li₂O 신호가 돌아왔다. Wu et al. 2026의 열 시험은 성능 시험보다 높은 충전 상한을 썼고, 검토 측은 낮은 상한에서도 같은 양의 분해물이 생긴다고 단정할 수 없다고 본다. 우리 셀의 충전 상한 4.25 V와 Wu et al. 2026의 4.5 V에서 예상되는 산화 분해물의 양을 비교하면, 상한을 낮출 때 첫 발열에 참여할 물질이 줄어드는지 열역학적으로 검토할 수 있다. [근거: Aktekin et al. 2024 (`aktekin2024_operando_xps_lpscl_decomposition`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 응력은 어디에 쌓이나

Pei et al. 2025의 위상장 모델에서는 음극이 양극보다 뜨거울 때 덴드라이트가 등온보다 빨리 뻗고 균열도 커졌다. 원문은 리튬 가지가 음극의 열을 성장 계면까지 옮기고, 리튬과 전해질의 열팽창 차이가 균열을 키운다고 설명했다. 온도차가 −30 K일 때는 적층압 없이도 균열이 자랐지만, 등온과 +30 K에서는 30 MPa에서야 자랐다. 검토 측은 전극 경계 온도를 고정한 계산이므로 외부 기온이나 저온 열사이클의 근거로 쓸 수 없다고 본다. D'Amore et al. 2022는 Li₆PS₅Cl의 열팽창을 PBE0 준조화 근사로 계산했고, 전지가 작동하는 압력과 온도 범위에서는 상전이를 예상할 수 없다고 적었다. [근거: Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`); D'Amore et al. 2022 (`damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0`)]

응력과 손상이 복합전극의 어디에 몰리는지는 두 DEM 연구에서 엇갈린다. Alabdali et al.의 단축 압밀에서는 작은 입자와 위아래 판에서 먼 내부가 더 큰 응력을 받았다. So et al. 2022에서는 활물질 손상이 집전체와 고체전해질층 경계에 해당하는 위아래 벽 근처에 몰렸다. 두 결과는 접촉응력과 융착결합 감소율이라는 다른 지표에서 나왔고 소재도 다르다. Alabdali et al.은 등방 저압 압밀이 단축 고압과 비슷한 전도도를 훨씬 낮은 입자 응력으로 낸다고 적었고, 검토 측은 이 결과를 추세까지만 믿는다. [근거: Alabdali et al. (`dem_mechanical_stresses_ssb_electrode_cycling`); So et al. 2022 (`so2022_dem_compaction_coated_particles_assb`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 비정질 전해질 펠릿의 −60 °C 이온전도도 | 0.07 mS cm⁻¹ | Hong et al. 2025 (`hong2025_assb_extreme_cold`) |
| Li₃InCl₆ 셀 −30 °C 용량비 | 26.9 % | Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`) |
| FM:CO₂ 전지 −60 °C C/10 용량 유지율 | 60.6% | Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`) |
| 리튬 박리 안정 전류밀도(5 MPa, 80 °C) | 2.5 mA cm⁻² | Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`) |
| 활성화 파우치 5 °C 250 사이클 유지율 | 87 % | Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`) |
| 4.5 V 충전 셀 자기발열 개시 온도 | 163.0 ± 8.5 °C | Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) |
| LLZO −40 K 덴드라이트 거리 증가율(원문) | +892 % | Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`) |
| 저압 황화물 반쪽셀의 외압별 시험 범위 | 10 MPa 200 cycle · 4 MPa 60 cycle · 2 MPa 8 cycle | Qin et al. 2025 (`qin2025_self_pressure_sic_anode`) |

### 아직 열린 문제

- 저온에 두기만 했다가 되돌린 뒤의 용량 회복은 아직 시험되지 않았다. Lu et al. 2024의 고체 셀이 30 °C에서 용량을 되찾았다는 검토 측 판단은 작동 중 냉각의 경우다. Hong et al. 2025와 Kim et al. 2026의 시험에는 보관 기간이 없었다. 우리 재가동 시나리오에서 Spencer Jolly et al. 2021의 −20 °C 결과는 정지 중 접촉 손실의 근거일 뿐이다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`); Hong et al. 2025 (`hong2025_assb_extreme_cold`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`)]
- 저온 셀 시험에서 설정값과 셀이 실제로 받은 온도와 압력의 차이는 비어 있다. Hong et al. 2025의 −60 °C는 챔버 설정값이고, 원문은 압력이 아니라 0.5 ton의 하중을 보고했다. 검토 측은 JEIO TECH 사양표만으로 −20 °C 장기 방치나 시료의 열평형 시점을 정할 수 없다고 본다. 우리 저온 셀 시험은 모의 지그로 냉각 중 압력 변화와 열평형 시간을 먼저 교정해야 한다. [근거: Hong et al. 2025 (`hong2025_assb_extreme_cold`); JEIO TECH TC3-ME-065 온도 챔버 공식 사양 — JEIO … (`jeio_tc3_me_065`); Qin et al. 2025 (`qin2025_self_pressure_sic_anode`)]
- 반복 열사이클 아래에서 열팽창 차이가 균열과 접촉 손실을 얼마나 키우는지는 아직 답이 없다. Pei et al. 2025는 전극 경계 온도를 고정해 계산했고, 열팽창계수와 열전도도 값을 제시하지 않았다. 우리 황화물 고체전해질 열팽창계수 계산은 비등온 모델에 필요한 온도별 물성값을 마련하는 데 쓰일 수 있다. [근거: Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`)]
- LIC가 저온 계면에 가장 낫다는 Lu et al. 2024의 판정은 아직 갈린다. 우리 그룹 cha2024에서는 LIC 나노코팅의 100사이클 유지가 80.8 %로 맨 NCM의 83.1 %보다 나빴다. 우리는 LIC와 LPSCl의 접촉면적이 판정을 뒤집는다는 화해 가설을 둔다. 원문이 음극 기여를 무시한 근거인 Fig. S2는 라벨이 캡션과 어긋난다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`)]

### 먼저 읽을 논문

1. Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`) — 세 셀을 −30 °C까지 돌리고 임피던스를 다섯 과정으로 나눈 연구라, 저온 병목을 계면에서 찾는 틀과 그 틀의 약점을 함께 보여 준다.
2. Hong et al. 2025 (`hong2025_assb_extreme_cold`) — −60 °C 챔버에서 충방전한 전고체 셀이라, 극저온 작동 증거가 어디까지인지 가늠할 기준이 된다.
3. Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`) — 온도와 적층압이 리튬 계면의 박리 한계를 함께 정한다는 것을 전압과 단층촬영으로 보이고, 저온에서 잰 것이 무엇인지도 가려 준다.
4. Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`) — 따뜻한 첫 충전이 저온 용량을 바꾸는 과정을 합금상과 단면으로 추적한 연구라, 고온과 저온을 잇는 운용안의 사례가 된다.
5. Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) — 충전된 황화물 셀의 첫 발열이 어디서 시작되는지를 열과 기체의 순서로 가려, 고온 안전 쟁점의 기준을 준다.

## 이 장의 논문 (17편)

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
| `lu2024_ligand_channel_ultrafast_li_conduction` | Lu et al. 2024 | Ligand-channel-enabled ultrafast Li-ion conduction | 이온 수송 기구와 확산 해석 (`se-transport`) | scenario=E · hyp= · claim=V27 | 전해액의 총 이온전도도는 −70 °C에서 11.9 mS cm⁻¹였고, 파우치는 −65 °C에서 0.1C로 충·방전해 0.62 Ah를 냈다. |
| `lu2024_lowtemp_assb_li2zro3_interface` | Lu et al. 2024 | Superior Low-Temperature All-Solid-State Battery Enabled by High-Ionic-Conductivity and Low-Energy-Barrier Interface | 양극 계면과 코팅 (`se-cathode`) | scenario=C · hyp=H1,H3 · claim=V12 | −30 °C 성능은 양극 계면이 좌우하고, Li₃InCl₆로 계면을 고치면 율속이 전해질 입계로 넘어간다. |
| `hong2025_assb_extreme_cold` | Hong et al. 2025 | All-solid-state batteries designed for operation under extreme cold conditions | 다른 전해질 계열 (`se-family`) | scenario=C,D,E · hyp= · claim=V11 | 양극 쪽에 비정질 전해질을, 음극 쪽에 황화물 전해질을 댄 펠릿 셀은 −60 °C 챔버에서 낮은 전류로 200 h 넘게 충방전했다. |
| `kim2025_si_sulfide_ssb_energy_density` | Kim et al. 2025 | Pushing the Limits: Maximizing Energy Density in Silicon Sulfide Solid‐State Batteries | 음극 · 리튬 금속 계면 (`se-anode`) | scenario=A,B · hyp=H3,H5 · claim=V26 | 50 °C 설계의 specific energy는 재료 기준 400.69 Wh kg⁻¹, 포장까지 포함한 가상 단층 셀 기준 228.3 Wh kg⁻¹로 계산됐다. |
| `pei2025_assb_abnormal_thermal_crack_dendrite` | Pei et al. 2025 | All-solid-state battery safety in abnormal thermal situations: Crack propagation and lithium dendrite growth | 화학-기계 열화와 계면 (`dem-degrade`) | scenario=B,C · hyp=H3,H4 · claim=V16 | 음극이 양극보다 뜨거운 산화물 전해질 모델에서는 적층압을 가하지 않아도 음극 계면의 초기 결함에서 균열이 자랐다. |
| `qin2025_self_pressure_sic_anode` | Qin et al. 2025 | Self-Pressure Silicon–Carbon Anodes for Low-External-Pressure Solid-State Li-Ion Batteries | 음극 · 리튬 금속 계면 (`se-anode`) | scenario=A,B · hyp=H4,H5 · claim=V26 | 탄소망으로 감싼 음극은 대조 음극보다 덜 부풀었고, 외압 없이 장기 구동한 전셀은 황화물이 아닌 복합 고분자 전해질을 썼다. |
| `kim2026_agc_anodeless_lowtemp_pouch` | Kim et al. 2026 | Low-temperature operation of Ag—C based anodeless all-solid-state pouch cells | 음극 · 리튬 금속 계면 (`se-anode`) | scenario=C · hyp=H1,H5 · claim=V13 | 무음극 파우치에서 첫 충전만 45 °C로 해 은을 리튬과 합금화하면 이후 5 °C에서도 탄소층 손상 없이 리튬이 고르게 쌓인다. |
| `wu2026_sulfide_assb_dual_stage_thermal_runaway` | Wu et al. 2026 | Electrochemical initiation and chemical reaction cascades in dual-stage thermal runaway in sulfide-based all-solid-state batteries | 전기화학 · 화학 안정성 (`se-stability`) | scenario=A,B,D · hyp=H3 · claim=V15 | 가열하면 충전 중 생긴 계면 분해물이 양극의 격자산소와 먼저 반응하고, 뒤이어 벌크 전해질과 양극이 고체 상태로 반응해 더 큰 열을 낸다. |
| `yan2026_lif_libo2_si_anode_no_external_pressure` | Yan et al. 2026 | LiF/LiBO₂ -Rich Silicon-Based Anode Enabling Stable Operation of Sulfide All-Solid-State Lithium-Ion Batteries without Extra External Pressure | 음극 · 리튬 금속 계면 (`se-anode`) | scenario=A,B · hyp=H4,H5 · claim=V26 | LiF와 LiBO₂로 개질한 Si를 흑연과 섞은 황화물 전셀은 외압 장치 없이 작동했지만, 15 MPa에서 용량 유지율이 더 높았다. |
