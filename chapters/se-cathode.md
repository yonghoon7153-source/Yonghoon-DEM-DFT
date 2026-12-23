# 양극 계면과 코팅

전해질 · 계면 · 장 `se-cathode` · 논문 50편 · 읽기 카드 50편

> 양극 활물질과 전해질 사이의 반응, 코팅 물질 선정, 고전압 구동.

## 장 서문 — 황화물 계면은 반응하고 코팅은 수송을 대가로 막는다

*읽기 카드 50편을 엮어 쓴 글 · 항목 30개 중 29개 검증 통과 · 2026-12-23*

산화물 양극과 황화물 고체전해질은 맞닿기만 해도 열역학적으로 강하게 반응한다. 이 반응을 무엇으로, 얼마나 두껍게 막을지가 여기 모인 논문들의 공통 질문이다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`); Xiao et al. 2019 (`xiao2019_cathode_coating_screening`)]

계산 스크리닝은 폴리음이온 산화물 쪽으로 후보군을 좁혔다. 실험은 LiNbO₃, LTO, 할라이드, 고분자 코팅이 여러 조건에서 수명을 늘린다는 것을 보였다. [근거: Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Kim et al. 2026 (`kim2026_hts_li3sc2po43_coating_midni_ncm`); Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`); Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`); Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`); Lee et al. 2026 (`lee2026_sbs_polymer_coated_lpscl_wet_milling_high_voltage_ncm`)]

아직 정량되지 않은 문제가 셋 남았다. 코팅이 수송을 얼마나 깎는지, 전해질 분해량이 성능과 어떻게 이어지는지, 공간전하층이 실제로 얼마나 큰지다. [근거: Hu et al. 2024 (`hu2024_amorphous_lif_coating_lco_lpscl_interface`); Zuo et al. 2023 (`zuo2022_chlorination_cathode_interface`); Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`); Chen et al. 2024 (`chen2024_space_charge_layer_ncm_linbo3_lpscl`)]

### 계면은 왜 반응하나

맨 계면의 반응 구동력은 어느 계산에서나 크게 나온다. Zhu 2016은 황화물과 LiCoO₂의 닫힌계 상호 반응 에너지를 −340 ~ −564 meV/atom으로 계산했다. 같은 계산에서 산화물 전해질과 LiCoO₂는 0 ~ −53 meV/atom이었고, 원문은 원인을 O와 S 음이온 화학퍼텐셜의 불일치로 보았다. Park 2026은 황화물 전해질 일곱 종과 양극 열 종의 코팅 없는 쌍에서 평균 −332 meV/atom을 얻었고, 반응성은 전해질보다 양극 화학이 좌우한다고 적었다. Nolan 2019는 탈리튬 양극이 병목이며 Li 함량이 높은 접촉물질과의 반응이 가장 큰 제약이라고 정리했다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`); Nolan et al. 2019 (`nolan2019_chemistries_stable_high_energy_cathodes`)]

원자 수준 계산은 같은 계면에서 Li 고갈과 양이온 교환이 에너지상 내리막임을 보였다. Haruyama 2014는 LCO(110)|β-Li₃PS₄ 계면 LP2 자리의 Li 공공 형성에너지를 1.44 eV로 계산했고, 이는 벌크의 3.2 eV보다 낮다. Haruyama 2017은 같은 계면에서 Co↔P 교환이 −2.18 eV로 발열이고, 두 벌크 사이에서는 +1.98 eV로 흡열이라고 보였다. Okuno 2020은 산화물 전해질과 LTO 버퍼가 이런 낮은 형성에너지 자리를 줄인다고 적었다. 검토 측은 이 결론을 방향까지만 믿을 수 있다고 본다. [근거: Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`); Haruyama et al. 2017 (`haruyama2017_cation_mixing_co_diffusion_lco_lps`); Okuno et al. 2020 (`okuno2020_sulfide_vs_oxide_electrolyte_cathode_interfaces`)]

### 코팅을 고르는 기준

스크리닝 논문들은 비슷한 반응에너지 식을 쓰지만 무대가 다르다. Aykol 2014와 Aykol 2016은 LiPF₆ 액체 전해질의 HF 포획을 기준으로 코팅을 골랐다. 그래서 그 추천 목록을 HF가 없는 황화물 계로 옮길 수 없다. Xiao 2019는 104,082종을 네 게이트로 걸러 184종을 남겼고, 끝까지 남은 산화물은 거의 전부 폴리음이온 산화물이었다. Park 2026도 O와 B/P/Si 폴리음이온 조성이 양극과 전해질 양쪽에 온건하다고 보아 같은 방향을 가리킨다. [근거: Aykol et al. 2014 (`aykol2014_cathode_coating_thermodynamics`); Aykol et al. 2016 (`aykol2016_ht_cathode_coating_design`); Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`)]

판정 문턱과 마지막 선택 기준은 논문마다 다르다. 문턱은 Fitzhugh 2019가 50 meV atom⁻¹, Park 2026이 −50 meV/atom, Kim 2026이 −100 meV/atom이다. Kim 2026에서는 LiNbO₃가 LPSCl 계면 문턱을 근소하게 넘어 탈락했다. 같은 논문에서 최종 선택을 가른 것은 계면 열역학이 아니라 Li 전도도였다. Nolan 2021은 선정에 이온전도도를 넣지 않았고, 검토 측은 후보 전도도가 10⁻⁷ S/cm 이하라고 지적한다. [근거: Fitzhugh et al. 2019 (`fitzhugh2019_ht_functionally_stable_interfaces_sulfide`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`); Kim et al. 2026 (`kim2026_hts_li3sc2po43_coating_midni_ncm`); Nolan et al. 2021 (`nolan2021_garnet_cathode_coating`)]

### 보호와 수송의 맞교환

코팅을 두껍게 하면 보호는 늘고 수송은 준다는 결과가 계산과 실험에서 함께 나왔다. Kim 2025의 분체 ALD LTO는 두께가 늘수록 유지율이 48 %에서 90 %로 올랐다. 같은 시료들의 첫 방전 용량은 179.8에서 136.6 mAh g⁻¹로 줄었다. Hu 2024의 MD에서 a-LiF는 두께에 따라 부반응을 억제했지만, 가장 두꺼운 층에서는 규칙 Li–F 사면체가 생겨 확산이 줄었다. LPSCl 껍질 두께를 다룬 Lee et al. 2026에서는 유효 이온전도도가 최대점을 보였고, 유효 전자전도도는 두께에 따라 단조로 줄었다. [근거: Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`); Hu et al. 2024 (`hu2024_amorphous_lif_coating_lco_lpscl_interface`); Lee et al. 2026 (`lee2026_lpscl_coating_thickness_ncm811`)]

코팅이 얼마나 얇아야 하는지는 카드끼리 엇갈린다. Nisar 2021은 코팅이 10 nm 아래여야 한다고 권고했지만, 검토 측은 그 권고가 원문 자신의 식에서 유도되지 않는다고 본다. Bong 2023은 가장 두껍고 고른 LiNbO₃ 코팅에서 300사이클 유지율이 26.5 %에서 85.1 %로 올랐다고 적었다. 검토 측은 이 결과에서 두께와 균일도가 한 공정 변수에 묶여 있다고 본다. Clausnitzer 2024는 가넷 복합양극에서 막의 Li 확산도가 용량 손실을 지배한다고 보고, 막 확산도 문턱을 1·10⁻¹² cm²/s로 제시했다. [근거: Nisar et al. 2021 (`nisar2021_cathode_coating_review_critical_thickness`); Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`); Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`)]

### 분해를 줄이면 좋은가

전해질 분해가 줄어야 셀 성능이 좋아진다는 관계는 여러 결과에서 성립하지 않는다. Bong 2023에서 부분 피복 시료는 무코팅보다 SE 분해산물이 많았는데도 수명이 길었다. Kang 2025는 LPSCl 건식 코팅이 기생반응을 더 많이, 그러나 고르게 일으켜 200 사이클 용량유지율을 15.0 % 높였다고 보고했다. 검토 측은 그 이로움이 보호막이 아니라 균일한 SOC 강하에서 온다고 본다. Zuo 2023에서 Li₅.₅PS₄.₅Cl₁.₅는 Li₆PS₅Cl보다 더 분해되었지만, 정전압 홀드 중 계면저항 증가율은 13.2에서 8.9 Ω h⁻⁰·⁵로 낮았다. [근거: Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`); Kang et al. 2025 (`kang2025_highvoltage_parasitic_reaction_benefit_sulfide_assb`); Zuo et al. 2023 (`zuo2022_chlorination_cathode_interface`)]

분해와 성능이 어긋나는 사례는 산화 안정성과 코팅의 전자 전도에서도 나온다. 할로겐-rich argyrodite를 다룬 Lee et al. 2026은 산화 안정성이 나쁜 조성이 기계 물성과 접착 덕분에 셀에서 가장 좋았다고 적었다. Nisar 2021은 전고체에서 코팅 요건이 전자 전도에서 전자 절연으로 뒤집힌다고 정리했다. Choi 2026에서는 절연성 WZO의 계면 저항이 192.9 Ω까지 컸고, 산소결핍 BZOx는 55.2 Ω로 저항을 유지하면서 초기 CE를 69.6에서 77.5 %로 올렸다. 다만 용량 유지율 자체는 WZO가 가장 높았다. [근거: Lee et al. 2026 (`lee2026_mechanical_halogen_argyrodite_drycoating`); Nisar et al. 2021 (`nisar2021_cathode_coating_review_critical_thickness`); Choi et al. 2026 (`choi2026_bzox_dry_zro2x_nmc_shell_coating`)]

### 고전압에서 깨지는 곳

충전 상한을 올리면 열화가 어디서 오는지가 바뀐다. Wei 2023에서 LiNbO₃ 코팅의 이득은 3.9 V(vs Li-In)에서 가장 컸다. 4.2 V에서는 LiCoO₂의 비가역 상전이가 열화를 지배해 코팅으로 막지 못했다. Qi 2025는 4.5 V에서 할라이드 셀은 장기에, 황화물 셀은 첫 사이클에 크게 무너진다고 보고했다. Du 2022는 LMRO 셀의 2.0 V 방전하한에서 충전 중 생긴 −S⁰−가 사라진다고 적었고, 검토 측은 가역인 것이 황 채널뿐이라고 본다. [근거: Wei et al. 2023 (`wei2023_linbo3_coating_cutoff_voltage_lco_argyrodite`); Qi et al. 2025 (`qi2025_high_voltage_limits_halide_sulfide_assb`); Du et al. 2022 (`du2022_lmro_lpscl_reversible_redox_assb`)]

고전압 처방은 전해질이 고전위에 닿지 않게 하는 쪽으로 모인다. Son 2025는 LiCl–4Li₂TiF₆ 차폐층으로 LNMO 양극을 구동했다. 다만 산화 안정 한계 >6.7 V는 계산값이고, CV로는 5.5 V까지만 확인했다. Cha 2024는 NCM, LPSCl 양쪽과 호환되는 Li₂ZrCl₆만 계면저항을 74.4에서 20.1 Ω·cm²로 줄였다고 적었다. Qian 2025의 LiPO₂F₂ 코팅에 대해 검토 측은 산화 개시 전압을 옮긴 것이 아니라 산화 경로를 막은 것으로 읽어야 한다고 본다. [근거: Son et al. 2025 (`son2025_fivevolt_assb`); Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`); Qian et al. 2025 (`qian2025_lipo2f2_coating_stable_cei`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 황화물–LCO 닫힌계 상호 반응 에너지 | −340 ~ −564 meV/atom | Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`) |
| 코팅 없는 황화물–양극 쌍 평균 반응에너지 | −332 meV/atom | Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`) |
| LCO\|LPS 계면 LP2 Li 공공 형성에너지 | 1.44 eV | Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`) |
| LCO\|LPS 계면 Co2↔P3 교환에너지 | −2.18 eV | Haruyama et al. 2017 (`haruyama2017_cation_mixing_co_diffusion_lco_lps`) |
| LiNbO₃ 코팅 NCM523 300사이클 유지율 | 85.1 % | Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`) |
| 10 nm LTO 코팅 NCA 첫 방전 용량 | 136.6 mAh g⁻¹ | Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`) |
| 가넷 복합양극 계면막 확산도 문턱 | 1·10⁻¹² cm²/s | Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`) |
| Li₂TiF₆ 산화 안정 한계(계산) | >6.7 V | Son et al. 2025 (`son2025_fivevolt_assb`) |

### 아직 열린 문제

- Li₃InCl₆의 판정이 두 논문에서 갈린다. Lu 2024는 Li₃InCl₆ catholyte 셀이 저온에서 가장 잘 버틴다고 판정했다. Cha 2024의 LIC 코팅은 100 사이클 유지율이 80.8 %로 맨 NCM의 83.1 %보다 낮았다. 우리는 LIC|LPSCl 접촉면적이 판정을 뒤집는다는 화해 가설을 두고 있으며, 이 가설은 아직 검증되지 않았다. [근거: Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`); Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`)]
- 0 K 반응 열역학은 계면상이 얼마나 빨리, 얼마나 두껍게 자라는지 말하지 못한다. Ncube 2026은 interphase가 하루 안에 μm 두께로 자란다고 적었지만, 검토 측은 정성적 서사까지만 받아들인다. Barai 2021의 박리 계산도 계 사이의 순서만 쓸 수 있다. Kim 2026에서는 Table S3이 분해 생성물을 적었는데 MD는 반응성이 무시할 만하다고 결론해, 열역학과 MD가 엇갈린다. [근거: Ncube et al. 2026 (`ncube2026_ionic_interdiffusion_lco_lgps_multiscale`); Barai et al. 2021 (`barai2021_delamination_cathode_llzo_multiscale`); Kim et al. 2026 (`kim2026_hts_li3sc2po43_coating_midni_ncm`); Guo 2025 (`guo2025_kinetic_cathode_se_interface`)]
- 복합양극 안의 고체전해질 입도는 최적값이 정해지지 않았다. Calpa 2019에서는 작은 Li₇P₃S₁₁의 첫 방전이 154 대 46 mAh g⁻¹로 높았지만 계면 저항도 컸다. Kawaguchi 2026은 큰 SE와 작은 SE의 우열이 SOC 20 % 근처에서 뒤집힌다고 보고했다. Tron 2023은 순수 전해질 펠릿의 이온 전도도만으로는 용량 순위를 설명할 수 없다고 적었다. [근거: Calpa et al. 2019 (`calpa2019_small_li7p3s11_liquid_phase_composite_cathode`); Kawaguchi et al. 2026 (`kawaguchi2026_se_size_soc_dependent_cathode_resistance`); Tron et al. 2023 (`tron2023_rational_cathode_composite_optimization_lpscl`)]

### 먼저 읽을 논문

1. Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`) — 황화물과 LiCoO₂ 계면이 왜 반응하는지를 음이온 불일치로 설명해 이후 계산 논문들이 기대는 기준 틀을 준다.
2. Xiao et al. 2019 (`xiao2019_cathode_coating_screening`) — 게이트를 차례로 거는 코팅 스크리닝의 원형이고, 폴리음이온 산화물이 남는 이유를 설명한다.
3. Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`) — 단일 계면 슬랩과 Li 공공 형성에너지라는 원자 수준 지표의 출발점이며, 공간전하층 주장이 어디까지 근거를 갖는지 보여 준다.
4. Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`) — 같은 코팅의 두께만 바꿔 보호 이득과 용량 손실을 함께 잰 실험이라 맞교환 문제를 구체적으로 보여 준다.
5. Wei et al. 2023 (`wei2023_linbo3_coating_cutoff_voltage_lco_argyrodite`) — 충전 상한을 바꾸면 코팅 이득이 커지다가 양극 상전이 때문에 무너지는 과정을 한 계에서 보여 준다.

## 이 장의 논문 (50편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `aykol2014_cathode_coating_thermodynamics` | Aykol et al. 2014 | Thermodynamic Aspects of Cathode Coatings for Lithium‐Ion Batteries | HF 포획 엔탈피와 불화물 전환전압으로 이원 산화물을 거르면 알려진 코팅이 재현되고 3가 전이금속 산화물이 새 후보로 나온다. |
| `haruyama2014_space_charge_layer_oxide_cathode_sulfide_se` | Haruyama et al. 2014 | Space–Charge Layer Effect at Interface between Oxide Cathode and Sulfide Electrolyte in All-Solid-State Lithium-Ion Battery | LCO(110)의 산소 능선이 황화물 쪽 Li을 끌어당겨 공공 형성에너지를 낮추고, LiNbO₃ 버퍼가 그 흡착 자리를 없앤다고 원문은 계산으로 보였다. |
| `aykol2016_ht_cathode_coating_design` | Aykol et al. 2016 | High-throughput computational design of cathode coatings for Li-ion batteries | 산물을 자동 결정하는 반응 모델로 약 13만 종을 역할별로 걸렀고, 양극과 평형된 코팅은 기능이 달라졌다. |
| `zhu2016_first_principles_interface_stability_assb` | Zhu et al. 2016 | First principles study on electrochemical and chemical stability of solid electrolyte–electrode interfaces in all-solid-state Li-ion batteries | 대부분의 고체전해질–전극 계면은 열역학적으로 불안정하고, 황화물–LiCoO₂ 계면이 가장 크게 반응한다. |
| `garcia2017_nmc111_surface_energy_wulff_dft` | Garcia et al. 2017 | Surface Structure, Morphology, and Stability of Li(Ni1/3Mn1/3Co1/3)O₂ Cathode Material | NMC111 저지수면 중 (104)의 표면 에너지가 가장 낮고, 산화성과 Li 화학퍼텐셜에 따라 (012)와 (001)의 비중이 바뀐다. |
| `haruyama2017_cation_mixing_co_diffusion_lco_lps` | Haruyama et al. 2017 | Cation Mixing Properties toward Co Diffusion at the LiCoO₂ Cathode/Sulfide Electrolyte Interface in a Solid-State Battery | LiCoO₂\|β-Li₃PS₄ 계면에서 Co↔P 교환은 계면 CoO₄ 준위 덕분에 발열이고, 두 벌크 사이에서는 흡열이다. |
| `calpa2019_small_li7p3s11_liquid_phase_composite_cathode` | Calpa et al. 2019 | Electrochemical performance of bulk-type all-solid-state batteries using small-sized Li7P3S11 solid electrolyte prepared by liquid phase as the ionic conductor in the composite cathode | 액상법 소립 Li₇P₃S₁₁은 펠릿 σ가 낮아도 NCM 사이로 고르게 퍼져 첫 방전이 높지만 계면 저항이 크다. |
| `fitzhugh2019_ht_functionally_stable_interfaces_sulfide` | Fitzhugh et al. 2019 | A High‐Throughput Search for Functionally Stable Interfaces in Sulfide Solid‐State Lithium Ion Conductors | 67,062개 물질을 LSPS와 짝지어 계산하니 양극 범위에서는 황화물, 셀레늄화물, 아이오딘화물이 주로 통과했다 |
| `nolan2019_chemistries_stable_high_energy_cathodes` | Nolan et al. 2019 | Solid-State Chemistries Stable with High-Energy Cathodes for Lithium-Ion Batteries | 리튬화와 탈리튬화 양쪽에서 E_d가 0인 고체는 드물다. 탈리튬 양극이 병목이고, 리튬 인산염과 리튬 삼원 불화물이 고전압 양극과 맞는다. |
| `xiao2019_cathode_coating_screening` | Xiao et al. 2019 | Computational Screening of Cathode Coatings for Solid-State Batteries | P–O 같은 강공유결합 골격을 가진 폴리음이온 산화물이 양극과 황화물 전해질 양쪽에 안정해 코팅 후보로 남는다. |
| `okuno2020_sulfide_vs_oxide_electrolyte_cathode_interfaces` | Okuno et al. 2020 | Comparative Study on Sulfide and Oxide Electrolyte Interfaces with Cathodes in All-Solid-State Battery via First-Principles Calculations | 황화물 LPS 계면은 산화물 계면보다 Li가 쉽게 빠지는 자리가 많고, 원문은 그 원인을 가전자대 오프셋으로 설명한다. |
| `barai2021_delamination_cathode_llzo_multiscale` | Barai et al. 2021 | Investigation of Delamination-Induced Performance Decay at the Cathode/LLZO Interface | 박리는 양극 SOC 변화에 따른 수축 하나로 생기고, 그 세기는 Li 부분몰부피와 전해질 영률이 정한다. |
| `fitzhugh2021_sei_design_constrained_ensemble` | Fitzhugh et al. 2021 | Solid–electrolyte-interphase design in constrained ensemble for solid-state batteries | 유리 코팅의 조성을 바꾸면 같은 양극 전압에서도 더 약한 국소 구속으로 계면의 추가 분해를 막을 수 있다고 예측했다. |
| `nisar2021_cathode_coating_review_critical_thickness` | Nisar et al. 2021 | Valuation of Surface Coatings in High-Energy Density Lithium-ion Battery Cathode Materials | 원문은 t = l²/D로 코팅이 10 nm 아래여야 한다고 권고한다. 검토 측은 그 권고가 자기 표에서 유도되지 않는다고 본다. |
| `nolan2021_garnet_cathode_coating` | Nolan et al. 2021 | Computation-guided discovery of coating materials to stabilize the interface between lithium garnet solid electrolyte and high-energy cathodes for all-solid-state lithium batteries | LLZO와 NMC는 Li 화학퍼텐셜 불일치로 반응하며, 둘 모두와 안정한 코팅은 Li₂O–MOₓ 타이라인 근처에만 있다. |
| `trevisanello2021_sc_pc_ncm_cracking_diffusion` | Trevisanello et al. 2021 | Polycrystalline and Single Crystalline NCM Cathode Materials—Quantifying Particle Cracking, Active Surface Area, and Lithium Diffusion | 다결정 NCM811의 겉보기 D̃_Li 상승은 균열로 액체가 침투해 표면적이 늘어난 결과이고, 본질 확산계수는 단결정과 같다. |
| `du2022_lmro_lpscl_reversible_redox_assb` | Du et al. 2022 | High-Energy and Long-Cycling All-Solid-State Lithium-Ion Batteries with Li- and Mn-Rich Layered Oxide Cathodes and Sulfide Electrolytes | LMRO의 2.0 V 방전하한에서 Li₆PS₅Cl의 폴리설파이드가 환원되고, 전도도를 높인 양극은 1000사이클 83 %를 유지했다. |
| `hikima2022_operando_band_structure_assb` | Hikima et al. 2022 | Operando analysis of electronic band structure in an all-solid-state thin-film battery | 박막 전고체전지를 반도체 소자로 보고 operando HAXPES로 재면, 충전 중 Li₂₋ₓMnO₃가 n형에서 p형으로 바뀌어 고전압 충전이 막힌다. |
| `bong2023_linbo3_thickness_uniformity_ncm523` | Bong et al. 2023 | Effect of thickness and uniformity of LiNbO3-coated layer on LiNi0.5Co0.2Mn0.3O2 cathode material on enhancement of cycle performance of full-cell sulfide-based all-solid-state batteries | LiNbO₃ 코팅을 두껍고 고르게 하면 300사이클 유지율이 26.5 %에서 85.1 %로 오르고, 성능은 양극 쪽 열화층 유무가 가른다. |
| `tron2023_rational_cathode_composite_optimization_lpscl` | Tron et al. 2023 | Rational Optimization of Cathode Composites for Sulfide-Based All-Solid-State Batteries | 고운 Li₆PS₅Cl은 고압 펠릿의 이온 전도도가 더 낮았지만, 전해질이 55 vol%인 양극에서는 큰 분말보다 첫 방전 용량이 컸다. |
| `wei2023_linbo3_coating_cutoff_voltage_lco_argyrodite` | Wei et al. 2023 | Unraveling the LiNbO3 coating layer on battery performances of lithium argyrodite-based all-solid-state batteries under different cut-off voltages | LiNbO₃ 코팅은 3.9 V(vs Li-In)에서 이득이 가장 크고, 4.2 V에서는 LiCoO₂의 비가역 상전이가 열화를 지배해 코팅으로 막지 못한다. |
| `zhang2023_cryotem_tm_interdiffusion_se_poisoning` | Zhang et al. 2023 | Transition-metal interdiffusion and solid electrolyte poisoning in all-solid-state batteries revealed by cryo-TEM | 방전용량이 대체로 유지됐지만 양극 입자에서 500 nm 넘게 떨어진 전해질에서는 Ni·Co·Mn이, 갈라진 양극 입계에서는 S가 검출됐다. |
| `zuo2022_chlorination_cathode_interface` | Zuo et al. 2023 | Impact of the Chlorination of Lithium Argyrodites on the Electrolyte/Cathode Interface in Solid‐State Batteries | Li₅.₅PS₄.₅Cl₁.₅는 Li₆PS₅Cl보다 더 많이 산화 분해되지만 NCM85 계면에서 고체 phosphate를 덜 만들어 정전압 홀드 중 저항 증가가 느리다. |
| `cha2024_dualcompatible_halide_ncm_lpscl_interface` | Cha et al. 2024 | Stabilizing the interface between high-Ni oxide cathode and Li6PS5Cl for all-solid-state batteries via dual-compatible halides | 할라이드 코팅의 성패는 이온전도도가 아니라 NCM과 LPSCl 양쪽과의 화학적 호환성이 가르고, LZC만 이를 만족한다. |
| `chen2024_space_charge_layer_ncm_linbo3_lpscl` | Chen et al. 2024 | Elucidating and Minimizing the Space‐Charge Layer Effect between NCM Cathode and Li₆PS₅Cl for Sulfide‐Based Solid‐State Lithium Batteries | 600 °C로 열처리한 결정성 LiNbO₃ 코팅이 가장 오래 버텼지만, 원문이 내세운 공간전하층은 측정도 계산도 되지 않았다. |
| `clausnitzer2024_degradation_mechanisms_cathode_llzo` | Clausnitzer et al. 2024 | Impact of degradation mechanisms at the cathode/electrolyte interface of garnet-based all-solid-state batteries | LCO\|LLZO 복합양극의 용량 손실은 옴 저항보다 계면 막 안의 낮은 Li 확산도가 지배한다. |
| `hu2024_amorphous_lif_coating_lco_lpscl_interface` | Hu et al. 2024 | Impact of Amorphous LiF Coating Layers on Cathode‐Electrolyte Interfaces in Solid‐State Batteries | a-LiF 코팅은 두께에 따라 계면 부반응을 억제하지만 20 Å에서 Li 확산이 크게 줄어, 원문은 최적 두께를 약 1 nm로 제안했다. |
| `liu2024_sc_ni90_sulfur_coating_sulfide_assb` | Liu et al. 2024 | High‐Capacity, Long‐Life Sulfide All‐Solid‐State Batteries with Single‐Crystal Ni‐Rich Layered Oxide Cathodes | 단결정 Ni90에 황 0.2 wt%로 만든 10–20 nm 황화물 피막이 55 °C 전고체 셀의 율속, 수명, 면용량을 모두 가장 크게 올렸다. |
| `lu2024_lowtemp_assb_li2zro3_interface` | Lu et al. 2024 | Superior Low-Temperature All-Solid-State Battery Enabled by High-Ionic-Conductivity and Low-Energy-Barrier Interface | −30 °C 성능은 양극 계면이 좌우하고, Li₃InCl₆로 계면을 고치면 율속이 전해질 입계로 넘어간다. |
| `guo2025_kinetic_cathode_se_interface` | Guo 2025 | Kinetic analysis of cathode-solid electrolyte interface in all-solid-state batteries | 범용 MLIP 분자동역학은 충전 양극 계면에서 세 가지 운동학 기전을 보였지만, 임피던스와 반응속도는 재지 않았다. |
| `kang2025_highvoltage_parasitic_reaction_benefit_sulfide_assb` | Kang et al. 2025 | High-voltage stability of sulfide-based all-solid-state batteries: benefit of the parasitic reaction | LPSCl 건식 코팅은 고전압 기생반응을 막지 않고 고르게 퍼뜨린다. 그 결과 NCM811의 SOC가 균일하게 낮아져 구조 붕괴가 늦춰진다. |
| `karanth2025_pil_li_pil_ion_conductive_polymer_coated_nmc82_sulfide_assb` | Karanth et al. 2025 | Multifunctional ion-conductive polymer coatings for high-performance sulfide solid-state batteries with Ni-rich cathodes | 무코팅 양극보다 두 고분자 코팅 모두 용량 유지율이 높았지만, 형성 뒤 첫 방전 용량까지 큰 쪽은 리튬염을 넣은 코팅이었다. |
| `kim2025_lto_pald_conformal_coating_nca` | Kim et al. 2025 | Effect of a conformal lithium titanate buffer layer deposited via powder atomic layer deposition on the performance of sulfide-based all-solid-state batteries | 분체 ALD로 입힌 비정질 LTO 막은 황화물 산화와 NCA 상전이를 함께 억제한다. 다만 두께가 늘면 초기 용량이 줄어든다. |
| `qi2025_high_voltage_limits_halide_sulfide_assb` | Qi et al. 2025 | Deciphering and overcoming the high-voltage limitations of halide and sulfide-based all-solid-state lithium batteries | 4.5 V에서 LZC 셀은 장기 붕괴, LPSC 셀은 첫 사이클 손실이 크고, LZPO 코팅이 둘 다 개선하지만 DFT 해석은 약하다. |
| `qian2025_lipo2f2_coating_stable_cei` | Qian et al. 2025 | Engineering Stable Decomposition Products on Cathode Surfaces to Enable High Voltage All‐Solid‐State Batteries | 분해산물이 안정한 LiPO₂F₂를 NCM85에 용액 코팅하면 LiF와 LiPₓOᵧF_z 계면층이 생겨 Li₆PS₅Cl 산화가 억제되고 수명이 는다. |
| `son2025_fivevolt_assb` | Son et al. 2025 | Five-volt-class high-capacity all-solid-state lithium batteries | LiCl–4Li₂TiF₆ 불소계 차폐층은 황화물, 할라이드, LiNbO₃가 버티지 못하는 5 V급 LNMO 양극을 안정하게 구동시킨다. |
| `choi2026_bzox_dry_zro2x_nmc_shell_coating` | Choi et al. 2026 | Dry‐Crafted Charge‐Conductive ZrO₂ − x Cathode Shell Coating for High‐Performance Sulfide‐Based Solid‐State Batteries | 건식 코팅한 black ZrO₂₋ₓ 셸은 NMC811의 전하 수송을 보존하면서 LPSCl 계면 부반응을 억제해 초기 CE를 69.6에서 77.5 %로 올렸다. |
| `hu2026_interphase_adaptive_yb_chloride_se` | Hu et al. 2026 | Interphase-Adaptive Chloride Solid Electrolyte Enables High-Performance All-Solid-State Lithium Batteries | 약 4 nm 탄화수소층을 입힌 LYZC@CH를 쓰면 전해질 10 wt% 복합양극의 1 C 400회 유지율이 61.92 %에서 90.67 %로 오른다. |
| `jang2026_halide_se_interfacial_stability_highv_na` | Jang et al. 2026 | Interfacial Stability and Design Strategies for Halide Solid Electrolytes in High‐Voltage All‐Solid‐State Sodium‐Ion Batteries | Na 할라이드 7종은 산화 창이 넓지만 양극과의 상호 분해 구동력이 작지 않고, NaB₃O₅ 같은 코팅이 그 구동력을 크게 낮춘다. |
| `jeong2026_llzo_lco_lacoo3_secondary_phase_mlp_metadynamics_ssneb` | Jeong · Wan 2026 | Exploring Secondary Phase Formation at the Solid-Electrolyte/Cathode Interface from Machine-Learning-Accelerated Atomistic Simulations | 무질서한 La–Co–O가 LaCoO₃로 바뀌는 경로에서는 출발점에서 안장점까지 부피 증가가 작을수록 장벽이 낮은 경향이 나타났다. |
| `kawaguchi2026_se_size_soc_dependent_cathode_resistance` | Kawaguchi et al. 2026 | Interface Engineering in Sulfide‐Based All‐Solid‐State Batteries: Insights from Resistance Analysis | LPSCl 복합양극에서 높은 SOC는 큰 SE가, 낮은 SOC는 작은 SE가 저항이 낮아 최적 입도는 SOC에 따라 다르다. |
| `kim2026_hts_li3sc2po43_coating_midni_ncm` | Kim et al. 2026 | High-throughput discovery of Li3Sc2(PO4)3 as a protective coating for stabilizing mid-Ni NCM interfaces in all-solid-state batteries | 17,230종 산화물을 걸러 Li₃Sc₂(PO₄)₃를 mid-Ni NCM 코팅으로 골랐고, 선택을 가른 것은 계면 열역학이 아니라 Li 전도도였다. |
| `lee2026_lpscl_coating_thickness_ncm811` | Lee et al. 2026 | Balancing Ionic and Electronic Conductivities in All‐Solid‐State Batteries: The Effect of LPSCl Coating Thickness on Cathode Active Materials | NCM811에 입힌 LPSCl 껍질은 317 nm에서 유효 이온전도도가 가장 높았고, 유효 전자전도도는 두께가 늘수록 계속 줄었다. |
| `lee2026_mechanical_halogen_argyrodite_drycoating` | Lee et al. 2026 | Beyond Electrochemistry: Tailoring Mechanical Properties of Halogen-Substituted Argyrodites for Conformal Dry Coating and Enhanced Battery Performance | 할로겐-rich argyrodite는 산화 안정성이 나쁜데도 기계 물성과 접착이 커서 NCM 건식 코팅이 잘 되고 셀 성능이 가장 좋다. |
| `lee2026_sbs_polymer_coated_lpscl_wet_milling_high_voltage_ncm` | Lee et al. 2026 | Polymer‐Modified Li₆PS₅Cl Solid Electrolyte for Stable High‐Voltage Operation of All‐Solid‐State Batteries | 전해질에 고분자 1 wt%를 입히자 Li 기준 4.5 V에서 둘째 회차 대비 100회 용량 유지율이 88.7 %에서 96.1 %로 높아졌다. |
| `liu2026_ccto_colossal_dielectric_interlayer_dry_lpscl` | Liu et al. 2026 | Colossal-dielectric cathode interface engineering enables interfacial stability in dry-processed Li6PS5Cl solid-state batteries | CCTO를 섞은 얇은 이온겔 중간층이 끝없는 충전을 없애지만, 격리 효과 대부분은 CCTO 없는 겔로도 나온다. |
| `merola2026_triple_phase_boundary_sulfide_oxyhalide_dual_electrolyte` | Merola et al. 2026 | Triple-phase boundary instability as a key degradation factor in sulfide\|(oxy)halide dual-electrolyte solid-state batteries | 황화물 분리막과 할라이드 복합 양극 사이에 할라이드 층을 넣자 여섯 조합 모두에서 100회째 용량 유지율이 높아졌다. |
| `ncube2026_ionic_interdiffusion_lco_lgps_multiscale` | Ncube et al. 2026 | Ionic interdiffusion at cathode\|solid-electrolyte interface: A machine learning–assisted multiscale investigation and mitigation strategies | LCO\|LGPS는 상온에서 Co·O가 넘어가 interphase를 만들고, LNTO는 이를 막지만 단단해서 계면 박리를 부른다. |
| `park2026_ml_framework_stable_interfaces_assb` | Park et al. 2026 | Machine‐Learning Framework for Designing Stable Interfaces in All‐Solid‐State Lithium‐Ion Batteries | 황화물 SE와 산화물 양극은 그대로 붙이면 강하게 반응하고, O 중심 폴리음이온 코팅이 양쪽 반응을 함께 낮춘다. |
| `wang2026_lirich_mn_cathode_solid_state_review` | Wang et al. 2026 | Recent progress and perspectives of lithium-rich manganese-based cathodes for high-energy-density solid-state batteries | LRM의 고용량은 격자산소 활성화에 기대고, 그 산소 화학이 전해질 족마다 다른 열화 경로로 계면을 무너뜨린다고 정리했다. |
