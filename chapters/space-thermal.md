# 극한 열환경 전지 거동

우주배터리 · 장 `space-thermal` · 논문 17편 · 읽기 카드 4편

> 저온 방치 뒤 회복, 열사이클, 고온 구동, 적층압, 열팽창 불일치 아래에서 전지가 어떻게 바뀌는가.

## 장 서문

*아직 없다 — 읽기 카드가 세 편 이상이면 센서가 자정 뒤에 쓴다.*

## 이 장의 논문 (17편)

제 축의 장(주 장)은 그대로 두고 이 장에도 실은 논문이다. 우주 표지는 digest 의 `space:` 주석 그대로다.

| digest | 저자 · 연도 | 제목 | 주 장 | 우주 표지 | 한 줄 결론 |
|---|---|---|---|---|---|
| `dem_mechanical_stresses_ssb_electrode_cycling` | Alabdali et al. | Understanding mechanical stresses upon solid-state battery electrode cycling using discrete element method | 화학-기계 열화와 계면 (`dem-degrade`) | scenario=B · hyp=H4 · claim=V16 | 황화물 복합양극에서 등방 1–5 MPa 압밀은 단축 375 MPa와 비슷한 전도도를 내면서 입자 응력을 크게 낮추고, 사이클 중 응력은 AM과 SE 사이를 오간다. |
| `jeio_tc3_me_065` |  | JEIO TECH TC3-ME-065 온도 챔버 공식 사양 — JEIO TECH | 분류 대기 (`unsorted`) | scenario= · hyp= · claim=V22 | (카드 없음) |
| `rustomji2017_liquefied_gas_electrolytes` | Rustomji et al. 2017 | Liquefied gas electrolytes for electrochemical energy storage devices | 분류 대기 (`unsorted`) | scenario=E · hyp= · claim=V27 | (카드 없음) |
| `spencerjolly2021_li_anode_voiding_temperature` | Spencer Jolly et al. 2021 | Temperature Dependence of Lithium Anode Voiding in Argyrodite Solid-State Batteries | 분류 대기 (`unsorted`) | scenario=C · hyp=H3,H4 · claim=V10 | (카드 없음) |
| `damore2022_lpscl_symmetry_breaking_surface_energy_wulff_pbe0` | D'Amore et al. 2022 | From symmetry breaking in the bulk to phase transitions at the surface: a quantum-mechanical exploration of Li₆PS₅Cl argyrodite superionic conductor | 접촉역학과 소성 (`dem-contact`) | scenario=B · hyp=H4 · claim=V14 | PBE0 계산에서 Li₆PS₅Cl은 P1 의사 입방으로 대칭이 깨지고, 세 면의 두 면 평균 표면 에너지는 0.29–0.34 J/m²로 서로 비슷하다. |
| `so2022_dem_compaction_coated_particles_assb` | So et al. 2022 | Simulation of the compaction of an all-solid-state battery cathode with coated particles using the discrete element method | 복합양극 미세구조 (`dem-micro`) | scenario= · hyp=H4 · claim=V16 | core-shell SE 코팅은 25 MPa에서도 SE percolation이 90 %를 넘지만, 저압에서는 AM-AM 전자 접촉을 차폐한다. |
| `zhang2023_cryotem_tm_interdiffusion_se_poisoning` | Zhang et al. 2023 | Transition-metal interdiffusion and solid electrolyte poisoning in all-solid-state batteries revealed by cryo-TEM | 분류 대기 (`unsorted`) | scenario= · hyp=H3 · claim=V17 | (카드 없음) |
| `aktekin2024_operando_xps_lpscl_decomposition` | Aktekin et al. 2024 | Operando Photoelectron Spectroscopy Analysis of Li₆PS₅Cl Electrochemical Decomposition Reactions in Solid-State Batteries | 분류 대기 (`unsorted`) | scenario= · hyp=H3 · claim=V17 | (카드 없음) |
| `lu2024_ligand_channel_ultrafast_li_conduction` | Lu et al. 2024 | Ligand-channel-enabled ultrafast Li-ion conduction | 분류 대기 (`unsorted`) | scenario=E · hyp= · claim=V27 | (카드 없음) |
| `lu2024_lowtemp_assb_li2zro3_interface` | Lu et al. 2024 | Superior Low-Temperature All-Solid-State Battery Enabled by High-Ionic-Conductivity and Low-Energy-Barrier Interface | 양극 계면과 코팅 (`se-cathode`) | scenario=C · hyp=H1,H3 · claim=V12 | −30 °C 성능은 양극 계면이 좌우하고, Li₃InCl₆로 계면을 고치면 율속이 전해질 입계로 넘어간다. |
| `hong2025_assb_extreme_cold` | Hong et al. 2025 | All-solid-state batteries designed for operation under extreme cold conditions | 분류 대기 (`unsorted`) | scenario=C,D,E · hyp= · claim=V11 | (카드 없음) |
| `kim2025_si_sulfide_ssb_energy_density` | Kim et al. 2025 | Pushing the Limits: Maximizing Energy Density in Silicon Sulfide Solid‐State Batteries | 분류 대기 (`unsorted`) | scenario=A,B · hyp=H3,H5 · claim=V26 | (카드 없음) |
| `pei2025_assb_abnormal_thermal_crack_dendrite` | Pei et al. 2025 | All-solid-state battery safety in abnormal thermal situations: Crack propagation and lithium dendrite growth | 그 밖의 문헌 (`dem-etc`) | scenario=B,C · hyp=H3,H4 · claim=V16 | (카드 없음) |
| `qin2025_self_pressure_sic_anode` | Qin et al. 2025 | Self-Pressure Silicon–Carbon Anodes for Low-External-Pressure Solid-State Li-Ion Batteries | 분류 대기 (`unsorted`) | scenario=A,B · hyp=H4,H5 · claim=V26 | (카드 없음) |
| `kim2026_agc_anodeless_lowtemp_pouch` | Kim et al. 2026 | Low-temperature operation of Ag—C based anodeless all-solid-state pouch cells | 분류 대기 (`unsorted`) | scenario=C · hyp=H1,H5 · claim=V13 | (카드 없음) |
| `wu2026_sulfide_assb_dual_stage_thermal_runaway` | Wu et al. 2026 | Electrochemical initiation and chemical reaction cascades in dual-stage thermal runaway in sulfide-based all-solid-state batteries | 분류 대기 (`unsorted`) | scenario=A,B,D · hyp=H3 · claim=V15 | (카드 없음) |
| `yan2026_lif_libo2_si_anode_no_external_pressure` | Yan et al. 2026 | LiF/LiBO₂ -Rich Silicon-Based Anode Enabling Stable Operation of Sulfide All-Solid-State Lithium-Ion Batteries without Extra External Pressure | 분류 대기 (`unsorted`) | scenario=A,B · hyp=H4,H5 · claim=V26 | (카드 없음) |
