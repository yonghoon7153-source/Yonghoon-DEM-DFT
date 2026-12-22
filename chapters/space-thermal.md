# 극한 열환경 전지 거동

우주배터리 · 장 `space-thermal` · 논문 18편 · 읽기 카드 18편

> 저온 방치 뒤 회복, 열사이클, 고온 구동, 적층압, 열팽창 불일치 아래에서 전지가 어떻게 바뀌는가.

## 장 서문 — 극한 온도의 손실은 대개 계면과 접촉에서 생긴다

*읽기 카드 17편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-05 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

극한 열환경에서 전고체전지가 어디서 성능을 잃는지 물은 연구들은 대체로 벌크 전해질보다 전극 계면과 접촉을 지목한다. 저온에서는 양극 계면, 음극 중간층, 리튬 금속 계면이 차례로 병목으로 드러났다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`); Hong et al. 2025 (`hong2025_assb_extreme_cold`)]

−60 °C 부근의 작동은 보고됐지만 모두 낮은 전류에서 얻은 결과다. 저온 방치 뒤 상온 회복과 실제 열사이클은 이 장의 논문들이 아직 직접 시험하지 않았다. [근거: Hong et al. 2025 (`hong2025_assb_extreme_cold`); Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`); Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`)]

고온 쪽에서는 계면 분해물이 전극 안으로 퍼지고 가열 시 첫 발열을 일으킨다는 결과가 쌓였다. 적층압은 낮출수록 입증된 사이클 범위가 짧아진다. [근거: Zhang et al. 2023 (`zhang2023_cryotem_tm_interdiffusion_se_poisoning`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`); Qin et al. 2025 (`qin2025_self_pressure_sic_anode`); Yan et al. 2026 (`yan2026_lif_libo2_si_anode_no_external_pressure`)]

### 저온 병목의 위치

−30 °C 전고체전지에서 용량을 막는 곳은 양극 계면이라는 결과가 있다. Lu et al. 2024(전고체 셀)는 Ni90 양극과 Li₆PS₅Cl 사이 계면이 다른 세 셀을 30 °C에서 −30 °C까지 돌렸고, 옴 저항과 복합양극 저항의 활성화에너지는 세 셀이 거의 같았다. 계면 활성화에너지는 맨 셀 60.19 kJ mol⁻¹, LIC 셀 25.79 kJ mol⁻¹였고, −30 °C 용량비는 2.1 %와 26.9 %였다. 다만 원문은 세 셀의 차이가 계면 하나뿐이라고 적었지만 LIC 셀은 catholyte와 분리막까지 LIC로 바꿨다. 검토 측은 세 셀이 30 °C로 돌아오면 용량을 모두 회복하므로 저온 손실이 비가역 열화가 아닌 동역학 제약이라고 본다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`)]

무음극 파우치에서는 음극 중간층이 저온 병목이었다. Kim et al. 2026은 Ag–C 파우치의 첫 방전용량이 5 °C에서 50 mAh/g으로 떨어졌고, 양극만 따로 시험하면 감소가 작았다고 적었다. 5 °C 첫 충전에서는 은의 합금화가 느려져 리튬이 탄소층 안에 불균일하게 쌓이고 골격이 갈라졌다. 첫 충전만 45 °C에서 한 셀은 같은 저온에서 ≈ 173 mAh/g을 냈다. 검토 측은 두 단계 사이에 보관 기간이 없었으므로 장기 보관 뒤에도 이 효과가 남는다는 근거는 아니라고 본다. [근거: Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`)]

### 극저온 저율 작동

극저온 작동의 기준점은 액체 전해액에서 먼저 나왔고, 쓸 수 있는 용량은 전류에 따라 크게 갈렸다. Rustomji et al. 2017의 액화가스 리튬 금속 전지는 −60 °C에서 C/10으로 충방전해 +25 °C 방전용량의 60.6%를 냈다. 율속을 높이자 용량은 거의 사라졌고 C/10으로 되돌리자 다시 나타났다. Lu et al. 2024(FAN 전해액)의 LiFSI/FAN은 −70 °C에서 11.9 mS cm⁻¹를 보였고, 검토 측은 장기 무감쇠가 −50 °C 결과라는 점을 강조한다. 검토 측은 두 연구 모두 같은 조건의 전고체전지와 셀을 직접 비교하지 않았다고 본다. [근거: Rustomji et al. 2017 (`rustomji2017_liquefied_gas_electrolytes`); Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`)]

전고체 쪽에서는 Hong et al. 2025가 입계 없는 비정질 전해질로 −60 °C 충방전을 보였다. 전해질 펠릿의 전도도는 냉각할수록 줄었지만 저온에서 감소세가 갑자기 가팔라지지 않았다. −60 °C 셀의 첫 방전용량은 18 mA g⁻¹에서 51.94 mAh g⁻¹, 7.2 mA g⁻¹에서 100.77 mAh g⁻¹였다. 원문은 200 h 넘게 충방전했다고 보고했지만, 검토 측은 전압 곡선에서 읽은 용량이 끝 무렵 크게 줄었다고 본다. 이 온도는 챔버 설정값이고 셀 온도를 열전대로 직접 재지 않았다. [근거: Hong et al. 2025 (`hong2025_assb_extreme_cold`)]

### 적층압은 얼마나

리튬 금속 음극에서는 온도와 운전 중 적층압이 함께 박리 한계를 올렸다. Spencer Jolly et al. 2021에서 1 MPa, 25 °C 셀은 첫 단계인 0.25 mA cm⁻²에서 이미 분극이 커졌고, 5 MPa와 80 °C에서는 2.5 mA cm⁻²까지 안정했다. 형성 때 강하게 눌러도 운전 중 압력을 풀면 박리 중 접촉이 유지되지 않았다. −20 °C에서는 휴지 계면의 전하전달 저항이 압력을 높일수록 계속 줄었지만, 검토 측은 원문이 적은 평탄 지점을 저온 운전 문턱으로 보지 않는다. −20 °C 박리 시험은 하지 않았다. [근거: Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`)]

실리콘 음극 셀은 외압을 낮출수록 입증된 사이클 범위가 짧아졌다. Qin et al. 2025의 황화물 반쪽셀은 100 MPa에서 700 cycle을 기록했지만 2 MPa에서 보인 것은 8 cycle이었다. 외압 0 MPa에서 장기 구동한 전셀은 황화물이 아닌 복합 고분자 전해질을 썼다. Yan et al. 2026의 코인 전셀은 외압 장치 없이 100 cycle 뒤 73.3 %를 유지했고, 15 MPa 가압 전셀은 96.4 %를 유지했다. 검토 측은 코인셀의 스프링과 스페이서가 적층압을 가했으므로 이를 0 MPa로 인용하지 않는다. [근거: Qin et al. 2025 (`qin2025_self_pressure_sic_anode`); Yan et al. 2026 (`yan2026_lif_libo2_si_anode_no_external_pressure`)]

### 분해물과 발열

계면 분해물은 접촉면에 머물지 않고 전극 안쪽까지 흔적을 남겼다. Zhang et al. 2023은 45 °C에서 충방전한 무코팅 양극과 Li₆PS₅Cl 단면에서 약 10 nm 분해층을 보았고, 양극 이차입자에서 >500 nm 떨어진 전해질에서도 Ni·Co·Mn을 검출했다. 검토 측은 이 거리가 단면에 투영된 위치라서 이동 거리나 확산계수를 정할 수 없다고 본다. 환원 쪽에서는 Aktekin et al. 2024가 Li 석출 전인 1.75 V vs Li⁺/Li에서 이미 Li₂S 신호가 커졌다고 보고했다. 검토 측은 이 값을 평형 환원 한계가 아니라 전위 계단에서 환원이 검출된 값으로 본다. [근거: Zhang et al. 2023 (`zhang2023_cryotem_tm_interdiffusion_se_poisoning`); Aktekin et al. 2024 (`aktekin2024_operando_xps_lpscl_decomposition`)]

충전된 황화물 셀을 가열하면 첫 발열은 충전 중 생긴 계면 분해물에서 시작한다고 Wu et al. 2026은 결론지었다. 4.5 V 충전 셀은 163.0 ± 8.5 °C에서 자기발열이 검출됐고 231.7 ± 2.6 °C에서 열폭주 판정에 이르렀다. 미리 산화한 전해질을 섞은 탈리튬 양극에서 첫 발열이 더 컸고 SO₂ 신호가 뚜렷했다. 양극 쪽 전해질을 Li₄GeS₄로 바꾸자 첫 발열은 줄었지만 열폭주는 지연됐을 뿐 사라지지 않았다. 검토 측은 만충 양극에서 확인한 반응 순서로 방전한 셀의 열폭주까지 설명할 수는 없다고 본다. [근거: Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 계산이 닿는 범위

입자 모델 두 편은 압밀 방식이 응력과 수송 경로를 바꾼다는 추세를 냈지만 절대 전도도는 주지 않는다. Alabdali et al.은 LPSCl과 NMC532 복합양극에서 등방 압밀이 6–16 MPa 입자 응력으로 단축 375 MPa와 비슷한 전도도를 낸다고 적었다. So et al. 2022는 SE 코팅이 25 MPa에서 SE percolation >90 %를 내지만 저압에서는 AM끼리의 전자 접촉을 가린다고 보았다. 검토 측은 두 모델 모두 σ 절대값을 풀지 않았다고 보고, 앞의 모델은 소성과 균열이 없는 탄성 접촉이라 추세만 믿는다. [근거: Alabdali et al. (`dem_mechanical_stresses_ssb_electrode_cycling`); So et al. 2022 (`so2022_dem_compaction_coated_particles_assb`)]

열팽창 불일치와 계면 장벽을 다룬 계산은 입력값이나 정의에 빈칸이 있다. D'Amore et al. 2022는 Li₆PS₅Cl의 부피 열팽창 계수를 298 K에서 6.55 × 10⁻⁵ K⁻¹로 계산했지만, 검토 측은 이 구조가 무질서를 평균한 구조가 아니라고 본다. Pei et al. 2025는 음극이 더 뜨거운 LLZO 모델에서 적층압 없이도 균열이 자랐다고 보고했지만 열팽창계수와 열전도도 값을 제시하지 않았다. 검토 측은 전극 경계 온도를 고정한 이 계산을 저온 열사이클의 근거로 쓸 수 없다고 본다. Lu et al. 2024(전고체 셀)의 site-energy 장벽도 안장점을 넘지 않는 자리에너지 차이라서 검토 측은 활성화에너지로 옮기지 말라고 본다. [근거: D'Amore et al. 2022 (`damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0`); Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`); Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LIC 셀 −30 °C 용량비(30 °C 대비) | 26.9 % | Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`) |
| 비정질 전해질 펠릿 −60 °C 전도도 | 0.07 mS cm⁻¹ | Hong et al. 2025 (`hong2025_assb_extreme_cold`) |
| LiFSI/FAN 전해액 −70 °C 전도도 | 11.9 mS cm⁻¹ | Lu et al. 2024 (`lu2024_ligand_channel_ultrafast_li_conduction`) |
| Li 금속 5 MPa·80 °C 안정 전류밀도 | 2.5 mA cm⁻² | Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`) |
| Ag–C 파우치 첫 방전용량(45/25/5 °C) | 200 / 175 / 50 mAh/g | Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`) |
| 4.5 V 충전 셀 자기발열 개시 온도 | 163.0 ± 8.5 °C | Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) |
| 무가압 Si–흑연 코인 전셀 100 cycle 유지율 | 73.3 % | Yan et al. 2026 (`yan2026_lif_libo2_si_anode_no_external_pressure`) |
| Li₆PS₅Cl 부피 열팽창 계수(298 K) | 6.55 × 10⁻⁵ K⁻¹ | D'Amore et al. 2022 (`damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0`) |

### 아직 열린 문제

- 저온에 방치했다가 상온으로 되돌렸을 때 용량과 접촉이 회복되는지는 아직 시험되지 않았다. Hong et al. 2025는 저온 보관 뒤 상온 회복을 보지 않았고, Kim et al. 2026은 활성화와 저온 운전 사이에 보관 기간을 두지 않았다. Spencer Jolly et al. 2021의 −20 °C 결과는 휴지 계면의 저항 변화일 뿐 회복을 입증하지 않는다. 장비 쪽에서도 JEIO TECH 사양은 5 °C 미만 연속 운전을 제한하며 −20 °C에서의 허용 시간을 밝히지 않았다. [근거: Hong et al. 2025 (`hong2025_assb_extreme_cold`); Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`); Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`); JEIO TECH TC3-ME-065 온도 챔버 공식 사양 — JEIO … (`jeio_tc3_me_065`)]
- LIC 계면이 저온에 가장 좋다는 Lu et al. 2024(전고체 셀)의 판정은 우리 그룹 cha2024 결과와 갈린다. cha2024에서 LIC 나노코팅은 100사이클 유지 80.8 %로 맨 NCM 83.1 %보다 나빴고, 우리는 LIC|LPSCl 접촉면적이 판정을 뒤집는다는 화해 가설을 두고 있다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`)]
- 황화물 셀을 몇 MPa까지 낮춰 장기 운전할 수 있는지는 정해지지 않았다. Qin et al. 2025의 2 MPa 결과는 반쪽셀 8 cycle이고, Yan et al. 2026의 무가압 코인셀은 운전 중 적층압 값을 밝히지 않았다. 검토 측은 Pei et al. 2025의 10 MPa 권고가 리튬 소성과 크리프가 빠진 산화물 모델에서 나왔으므로 황화물 설계값으로 옮길 근거가 없다고 본다. [근거: Qin et al. 2025 (`qin2025_self_pressure_sic_anode`); Yan et al. 2026 (`yan2026_lif_libo2_si_anode_no_external_pressure`); Pei et al. 2025 (`pei2025_assb_abnormal_thermal_crack_dendrite`)]
- Kim et al. 2025의 장기 용량 감소를 지배한 전극이 어느 쪽인지는 원문과 검토 측이 엇갈린다. 원문은 양극 계면 반응과 입자 균열을 주원인으로 지목했다. 검토 측은 기준전극으로 두 전극을 나눈 임피던스에서 전하이동 피크가 실리콘 쪽에서 더 컸으므로 양극 지배를 단정할 수 없다고 본다. [근거: Kim et al. 2025 (`kim2025_si_sulfide_ssb_energy_density`)]

### 먼저 읽을 논문

1. Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`) — 저온 손실을 벌크와 계면으로 나눠 보는 실험 틀과 그 한계를 가장 분명히 보여 준다.
2. Spencer Jolly et al. 2021 (`spencerjolly2021_li_anode_voiding_temperature`) — 온도와 운전 중 적층압이 리튬 계면 안정성을 함께 정한다는 기준 데이터를 준다.
3. Kim et al. 2026 (`kim2026_agc_anodeless_lowtemp_pouch`) — 음극 중간층이 저온 병목이 되는 경우와 첫 충전 온도로 이를 바꾸는 운용안을 보여 준다.
4. Hong et al. 2025 (`hong2025_assb_extreme_cold`) — 전고체 셀의 −60 °C 작동 기준점과 그 증거가 닿는 범위를 보여 준다.
5. Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) — 고온 쪽 끝인 열폭주가 계면 분해물에서 시작한다는 반응 순서를 정리한다.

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
