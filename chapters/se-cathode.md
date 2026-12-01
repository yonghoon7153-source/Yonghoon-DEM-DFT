# 양극 계면과 코팅

전해질 · 계면 · 장 `se-cathode` · 논문 45편 · 읽기 카드 45편

> 양극 활물질과 전해질 사이의 반응, 코팅 물질 선정, 고전압 구동.

## 장 서문 — 코팅은 황화물 계면 반응을 줄이지만 수송을 대가로 치른다

*읽기 카드 45편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

산화물 양극과 황화물 전해질은 O와 S 음이온 화학이 어긋나 열역학적으로 반응하고, 계산들은 양극이 탈리튬될수록 그 반응이 커진다고 본다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Nolan et al. 2019 (`nolan2019_chemistries_stable_high_energy_cathodes`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`)]

계산 스크리닝은 인산염 같은 폴리음이온 산화물로 모였고, 실험은 LiNbO₃, LTO, 할라이드, 불소계 코팅으로 사이클 수명을 늘렸다. [근거: Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`); Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`); Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`); Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`); Son et al. 2025 (`son2025_fivevolt_assb`)]

코팅이 Li 이온과 전자의 수송을 얼마나 막는지, 분해산물이 보호막 구실을 하는지는 논문들 사이에서 아직 갈린다. [근거: Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`); Choi et al. 2026 (`choi2026_bzox_dry_zro2x_nmc_shell_coating`); Lee et al. 2026 (`lee2026_lpscl_coating_thickness_ncm811`); Kang et al. 2025 (`kang2025_highvoltage_parasitic_reaction_benefit_sulfide_assb`); Du et al. 2022 (`du2022_lmro_lpscl_reversible_redox_assb`)]

### 맨 계면의 열역학

황화물 전해질과 산화물 양극의 맨 계면은 열역학적으로 크게 반응하고, 계산은 그 원인을 음이온 화학의 불일치에서 찾는다. Zhu et al. 2016은 황화물과 LiCoO₂의 닫힌계 상호 반응 에너지를 −340 ~ −564 meV/atom으로, 산화물 전해질과의 값을 0 ~ −53 meV/atom으로 계산했다. 원문은 그 부적합이 Co가 아니라 O와 S 음이온 화학퍼텐셜의 불일치에서 온다고 적었고, Xiao et al. 2019는 P–O 결합이 P–S보다 강해 S와 O가 교환된다고 설명했다. Park et al. 2026이 황화물 일곱 종과 양극 열 종을 짝지은 계산에서도 반응성은 전해질보다 양극 화학이 좌우했다. 산화물과 불화물 접촉물질을 훑은 Nolan et al. 2019는 탈리튬 양극이 Li가 많은 물질과 반응해 병목이 된다고 정리했다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`); Nolan et al. 2019 (`nolan2019_chemistries_stable_high_energy_cathodes`)]

황화물은 양극 작동 전압보다 훨씬 낮은 전위에서 스스로 산화되기 시작한다. Zhu et al. 2016은 Li₃PS₄ 단독의 산화 개시를 2.31 V로 계산했고, Qian et al. 2025와 Son et al. 2025는 Li₆PS₅Cl의 한계를 2.5 V 안팎이나 그 아래로 적었다. 우리 grand-potential 계산의 산화 개시 2.256 V도 그 값들과 부합해, 작동창 전체가 산화 구간이라는 결론이 원문들과 같은 방향이다. Kim et al. 2025와 Wang et al. 2026은 고니켈 양극이나 리튬리치 양극이 내놓는 산소가 황화물을 직접 공격하는 화학 경로를 더했다. 우리 grand-potential ESW는 전압만 변수로 삼아, 양극에서 온 산소가 반응물로 들어오는 그 화학 채널을 보지 못한다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Qian et al. 2025 (`qian2025_lipo2f2_coating_stable_cei`); Son et al. 2025 (`son2025_fivevolt_assb`); Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`); Wang et al. 2026 (`wang2026_lirich_mn_cathode_solid_state_review`)]

### 코팅 후보의 수렴

출발 집합과 게이트가 달라도 고속 스크리닝은 인산염 같은 폴리음이온 산화물로 모였다. Xiao et al. 2019는 Li 함유 104,082종을 네 게이트로 걸러 184종을 남겼고, 산화물 쪽 생존은 거의 폴리음이온 산화물이었다. Park et al. 2026의 군집에서도 양쪽에 온건한 설계영역의 조성 지문은 O와 폴리음이온이었다. Li₃PO₄는 Zhu et al. 2016에서 네 상대와 모두 반응 에너지가 0이었고 Park et al. 2026에서도 양극 열 종과 모두 0이었으며, 검토 측은 Nolan et al. 2019의 데이터에서도 Li₃PO₄를 실질적 승자로 본다. Aykol et al. 2014의 추천 목록은 LiPF₆ 액체 전해질의 HF 포획을 기준으로 삼아 HF가 없는 황화물 계로 옮길 수 없고, Aykol et al. 2016도 액체 LiPF₆ 전지를 무대로 삼았다. [근거: Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`); Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Nolan et al. 2019 (`nolan2019_chemistries_stable_high_energy_cathodes`); Aykol et al. 2014 (`aykol2014_cathode_coating_thermodynamics`); Aykol et al. 2016 (`aykol2016_ht_cathode_coating_design`)]

스크리닝을 실제로 가르는 쪽은 양극보다 황화물이다. Kim et al. 2026에서 Li₂SO₄는 양극 쪽에서는 안정했지만 LPSCl 쪽은 −99.22 meV/atom이었다. Xiao et al. 2019도 기존 코팅인 Li₂ZrO₃, LiNbO₃, LiTaO₃가 양극과는 거의 반응하지 않고 황화물 전해질과 반응한다고 계산했다. 우리 앞선 판정도 코팅과 양극 반응만 계산해 게이트에 변별력이 없다고 나왔으므로, 우리는 코팅 대 Li₆PS₅Cl 축을 더해 재판정한다. 판정 문턱은 Fitzhugh et al. 2019의 50 meV atom⁻¹, Xiao et al. 2019의 100 meV/atom, Nolan et al. 2021의 |E_d| < 0.05 eV/atom으로 제각각이다. [근거: Kim et al. 2026 (`kim2026_hts_li3sc2po43_coating_midni_ncm`); Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Fitzhugh et al. 2019 (`fitzhugh2019_ht_functionally_stable_interfaces_sulfide`); Nolan et al. 2021 (`nolan2021_garnet_cathode_coating`)]

### 원자 단위 계면

공간전하층 가설은 계면 Li 자리의 공공 형성에너지라는 대리 지표로만 다뤄졌다. Haruyama et al. 2014가 계산한 LiCoO₂와 β-Li₃PS₄(LPS) 계면에서는 구조가 크게 변형된 자리의 값이 1.44 eV로, 벌크 LPS의 3.2 eV보다 훨씬 낮았다. 버퍼를 넣으면 LPS 쪽 값이 벌크 수준으로 돌아왔고, Okuno et al. 2020의 LTO 버퍼 뒤 값은 2.95–3.05 eV였다. Chen et al. 2024는 같은 지표를, Guo 2025는 MD에서 본 Li 고갈 영역을 공간전하층의 근거로 들었다. 검토 측은 Haruyama et al. 2014와 Chen et al. 2024 어디에서도 공간전하층의 두께와 전위가 계산되거나 측정되지 않았다고 본다. [근거: Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`); Okuno et al. 2020 (`okuno2020_sulfide_vs_oxide_electrolyte_cathode_interfaces`); Chen et al. 2024 (`chen2024_space_charge_layer_ncm_linbo3_lpscl`); Guo 2025 (`guo2025_kinetic_cathode_se_interface`)]

양극 금속이 전해질로 넘어가는 상호확산은 실험에서 관측되지만, 계산은 그 첫 걸음의 방향과 속도에서 갈린다. Zhang et al. 2023은 무코팅 NCM과 Li₆PS₅Cl 셀의 단면에서 약 10 nm 분해층 너머, 양극 입자에서 500 nm 넘게 떨어진 전해질에서도 Ni, Co, Mn을 검출했다. Haruyama et al. 2017에서 Co와 P의 자리 교환은 계면에서 −2.18 eV로 발열이고 두 벌크 사이에서는 +1.98 eV로 흡열이지만, 장벽은 계산되지 않았다. MLIP로 MD를 돌린 Hu et al. 2024의 궤적에는 그 교환 산물이 나오지 않았고, Ncube et al. 2026의 Li와 Co 치환에너지는 검토 측 판단으로 Haruyama et al. 2017과 부호가 어긋난다. 우리 hull 방법은 Li 고갈층과 양이온 상호확산을 원리적으로 보지 못하므로, 그 한계를 먼저 밝혀야 한다. [근거: Zhang et al. 2023 (`zhang2023_cryotem_tm_interdiffusion_se_poisoning`); Haruyama et al. 2017 (`haruyama2017_cation_mixing_co_diffusion_lco_lps`); Hu et al. 2024 (`hu2024_amorphous_lif_coating_lco_lpscl_interface`); Ncube et al. 2026 (`ncube2026_ionic_interdiffusion_lco_lgps_multiscale`); Guo 2025 (`guo2025_kinetic_cathode_se_interface`)]

### 코팅의 득과 실

코팅은 두꺼울수록 계면을 더 지키지만, 같은 두께가 용량과 수송을 깎는다. Kim et al. 2025의 분체 ALD LTO 막은 두께가 늘수록 유지율이 48 %에서 90 %로 올랐고, 첫 방전 용량은 179.8에서 136.6 mAh g⁻¹로 내려갔다. Hu et al. 2024의 MD에서는 가장 두꺼운 비정질 LiF가 질서화하며 Li 확산이 크게 줄었고, LPSCl 껍질을 입힌 Lee et al. 2026에서는 유효 이온전도도가 중간 두께에서 최대였지만 유효 전자전도도는 두께에 따라 단조로 줄었다. Nisar et al. 2021은 전고체 코팅의 요건을 전자 절연으로 정리했지만, Choi et al. 2026에서는 절연성 ZrO₂ 셸이 계면저항을 키웠고 원문은 그 병목을 이온이 아니라 전자전도로 해석했다. 우리 보호율 식에는 코팅의 수송 대가 항이 없는데, Lee et al. 2026이 그 대가를 이온과 전자로 나눠 잰 실측을 준다. [근거: Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`); Hu et al. 2024 (`hu2024_amorphous_lif_coating_lco_lpscl_interface`); Lee et al. 2026 (`lee2026_lpscl_coating_thickness_ncm811`); Nisar et al. 2021 (`nisar2021_cathode_coating_review_critical_thickness`); Choi et al. 2026 (`choi2026_bzox_dry_zro2x_nmc_shell_coating`)]

분해산물은 막아야 할 대상이면서, 되돌리거나 고르게 퍼뜨릴 대상으로도 다뤄진다. Du et al. 2022는 충전 때 생긴 −S⁰−가 2.0 V 방전 하한에서 사라졌다고 보고했지만, 검토 측은 가역인 것이 황 채널뿐이고 산소가 붙은 P와 S 종은 쌓인다고 본다. Kang et al. 2025에서 LPSCl을 건식 코팅한 NCM811은 기생반응이 더 많았는데도 계면 저항이 낮았고 200 사이클 유지율이 15.0 % 더 높았다. 검토 측은 그 산물 가운데 절연성인 것이 LiCl뿐이어서, 이득이 보호막이 아니라 균일한 SOC 강하에서 온다고 본다. Bong et al. 2023에서도 부분 피복 시료는 무코팅보다 SE 분해산물이 많았는데 수명이 길었고, 원문은 성능을 가른 것이 양극 쪽 열화층의 유무라고 해석했다. [근거: Du et al. 2022 (`du2022_lmro_lpscl_reversible_redox_assb`); Kang et al. 2025 (`kang2025_highvoltage_parasitic_reaction_benefit_sulfide_assb`); Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`)]

### 할라이드와 Cl 함량

할로겐을 늘린 아지로다이트는 더 쉽게 분해되는데도 셀에서는 더 나은 결과를 냈다. Zuo et al. 2023에서 Li₅.₅PS₄.₅Cl₁.₅는 Li₆PS₅Cl보다 더 많이 분해했지만 고체 phosphate를 덜 만들어, 정전압 홀드 중 계면저항 증가율이 13.2에서 8.9 Ω h⁻⁰·⁵로 낮았다. 검토 측은 그 저항이 이온전도도 차이를 품고 있어 계면 화학의 우열로 단정할 수 없다고 본다. Cl과 Br 비를 바꾼 Lee et al. 2026에서도 산화 onset이 더 이른 조성이 기계 물성과 접착이 커 건식 코팅이 잘 되고 셀 성능이 가장 좋았으며, 원문은 등각 코팅이 분해를 균질하게 만든다고 해석했다. 우리 계산의 열역학 산화 onset은 Cl 함량과 무관하게 2.256 V로 고정되어, Zuo et al. 2023이 두 조성의 피크 전위가 같다고 본 결과와 맞는다. [근거: Zuo et al. 2023 (`zuo2022_chlorination_cathode_interface`); Lee et al. 2026 (`lee2026_mechanical_halogen_argyrodite_drycoating`)]

할라이드는 산화에 강하지만 황화물과 맞닿는 면과 장기 사이클에서 따로 약점을 드러낸다. Cha et al. 2024에서는 Li₂ZrCl₆ 코팅만 NCM과 LPSCl 양쪽에서 분해하지 않아 계면저항을 74.4에서 20.1 Ω·cm²로 낮췄고, Li₃InCl₆와 Li₃YCl₆는 LPSCl과 섞어 두자 In₂S₃와 Y₂S₃ 같은 황화물이 생겼다. Qi et al. 2025에서 4.5 V까지 돈 Li₂ZrCl₆ catholyte 셀은 초기에 안정하다가 장기에 무너졌고, 원문은 그 양상을 할라이드의 무제한 열화로 불렀다. Lu et al. 2024는 Li₃InCl₆를 catholyte로 쓴 셀이 −30 °C에서 가장 잘 버틴다고 보고해, Li₃InCl₆ 코팅이 무코팅보다 나빴던 Cha et al. 2024와 판정이 갈린다. Lu et al. 2024의 셀은 Li₃InCl₆와 LPSC의 접촉을 분리막 평면으로 국한했고, 우리는 그 접촉면적이 판정을 뒤집는다는 화해 가설을 둔다. [근거: Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`); Qi et al. 2025 (`qi2025_high_voltage_limits_halide_sulfide_assb`); Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 황화물–LCO 닫힌계 상호 반응 에너지 | −340 ~ −564 meV/atom | Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`) |
| 코팅 없는 황화물–양극 쌍 평균 반응에너지 | −332 meV/atom | Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`) |
| Li₃PS₄ 단독 산화 개시 전압(계산) | 2.31 V | Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`) |
| LCO\|LPS 계면 Li 공공 형성에너지 최저 | 1.44 eV | Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`) |
| LCO\|LPS 계면 Co와 P 자리 교환에너지 | −2.18 eV | Haruyama et al. 2017 (`haruyama2017_cation_mixing_co_diffusion_lco_lps`) |
| 두꺼운 LiNbO₃ 코팅 300사이클 유지율 | 85.1 % | Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`) |
| 100 nm 막의 Li 확산도 문턱 | 1·10⁻¹² cm²/s | Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`) |
| Li₂ZrCl₆ 코팅 NCM 계면저항 | 20.1 Ω·cm² | Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`) |

### 아직 열린 문제

- 공간전하층이 계면 저항을 실제로 정하는지는 답이 없다. Haruyama et al. 2014와 Chen et al. 2024는 그 두께와 전위를 정량하지 않았고, 우리도 LiNiO₂|LPSCl 계면에서 Li 자리별 공공 형성에너지를 아직 계산하지 않았다. [근거: Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`); Chen et al. 2024 (`chen2024_space_charge_layer_ncm_linbo3_lpscl`)]
- 선정된 코팅과 Li가 없는 산물이 Li를 얼마나 통과시키는지는 비어 있다. Nolan et al. 2021의 후보 전도도는 10⁻⁷ S/cm 이하였고, Clausnitzer et al. 2024는 100 nm 막의 Li 확산도가 1·10⁻¹² cm²/s보다 크게 낮으면 안 된다고 적었으며, Li가 없는 우리 NdPO₄는 그 문턱과 부딪힌다. [근거: Nolan et al. 2021 (`nolan2021_garnet_cathode_coating`); Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`)]
- 화학적 차단과 기계적 순응을 함께 갖춘 중간층은 아직 없다. Ncube et al. 2026에서 LNTO는 상호확산을 막았지만 단단해 30 % 계면 박리를 넣어야 방전곡선이 맞았고, Barai et al. 2021은 중간층의 박리 계산을 후속 연구로 넘겼다. [근거: Ncube et al. 2026 (`ncube2026_ionic_interdiffusion_lco_lgps_multiscale`); Barai et al. 2021 (`barai2021_delamination_cathode_llzo_multiscale`)]
- 복합양극 SE 입도의 우열은 정해지지 않았다. Calpa et al. 2019와 Tron et al. 2023에서는 펠릿 전도도가 더 낮은 작은 SE가 첫 방전 용량은 더 컸고, Kawaguchi et al. 2026에서는 우열이 SOC 20 % 근처에서 뒤집혔다. [근거: Calpa et al. 2019 (`calpa2019_small_li7p3s11_liquid_phase_composite_cathode`); Tron et al. 2023 (`tron2023_rational_cathode_composite_optimization_lpscl`); Kawaguchi et al. 2026 (`kawaguchi2026_se_size_soc_dependent_cathode_resistance`)]

### 먼저 읽을 논문

1. Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`) — 황화물과 LiCoO₂의 반응을 음이온 불일치로 설명하고 코팅 요건을 세운 열역학 틀이며, 우리 닫힌계 계면 반응 계산과 같은 양을 쓴다.
2. Xiao et al. 2019 (`xiao2019_cathode_coating_screening`) — 네 게이트 깔때기와 폴리음이온 산화물이라는 답을 함께 제시했고, 우리 도판트 cascade가 그 깔때기를 원형으로 삼는다.
3. Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`) — 공간전하층 가설과 계면 Li 공공 형성에너지 지표의 출발점이며, 우리 v5 계면 계산이 단일 계면과 진공 기하의 1차 근거로 등록해 둔 논문이다.
4. Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`) — 두께와 피복을 바꾼 LiNbO₃ 실험에서 부분 피복이 SE 분해를 오히려 늘려, 피복 면적분율만 세는 우리 보호율 식의 가정을 시험한다.
5. Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`) — 계면 막의 허용 Li 확산도를 수치로 제시해, Li가 없는 우리 NdPO₄ 보호상이 그 문턱과 부딪힌다는 점을 먼저 알려 준다.

## 이 장의 논문 (45편)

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
| `kim2025_lto_pald_conformal_coating_nca` | Kim et al. 2025 | Effect of a conformal lithium titanate buffer layer deposited via powder atomic layer deposition on the performance of sulfide-based all-solid-state batteries | 분체 ALD로 입힌 비정질 LTO 막은 황화물 산화와 NCA 상전이를 함께 억제한다. 다만 두께가 늘면 초기 용량이 줄어든다. |
| `qi2025_high_voltage_limits_halide_sulfide_assb` | Qi et al. 2025 | Deciphering and overcoming the high-voltage limitations of halide and sulfide-based all-solid-state lithium batteries | 4.5 V에서 LZC 셀은 장기 붕괴, LPSC 셀은 첫 사이클 손실이 크고, LZPO 코팅이 둘 다 개선하지만 DFT 해석은 약하다. |
| `qian2025_lipo2f2_coating_stable_cei` | Qian et al. 2025 | Engineering Stable Decomposition Products on Cathode Surfaces to Enable High Voltage All‐Solid‐State Batteries | 분해산물이 안정한 LiPO₂F₂를 NCM85에 용액 코팅하면 LiF와 LiPₓOᵧF_z 계면층이 생겨 Li₆PS₅Cl 산화가 억제되고 수명이 는다. |
| `son2025_fivevolt_assb` | Son et al. 2025 | Five-volt-class high-capacity all-solid-state lithium batteries | LiCl–4Li₂TiF₆ 불소계 차폐층은 황화물, 할라이드, LiNbO₃가 버티지 못하는 5 V급 LNMO 양극을 안정하게 구동시킨다. |
| `choi2026_bzox_dry_zro2x_nmc_shell_coating` | Choi et al. 2026 | Dry‐Crafted Charge‐Conductive ZrO₂ − x Cathode Shell Coating for High‐Performance Sulfide‐Based Solid‐State Batteries | 건식 코팅한 black ZrO₂₋ₓ 셸은 NMC811의 전하 수송을 보존하면서 LPSCl 계면 부반응을 억제해 초기 CE를 69.6에서 77.5 %로 올렸다. |
| `hu2026_interphase_adaptive_yb_chloride_se` | Hu et al. 2026 | Interphase-Adaptive Chloride Solid Electrolyte Enables High-Performance All-Solid-State Lithium Batteries | 약 4 nm 탄화수소층을 입힌 LYZC@CH를 쓰면 전해질 10 wt% 복합양극의 1 C 400회 유지율이 61.92 %에서 90.67 %로 오른다. |
| `jang2026_halide_se_interfacial_stability_highv_na` | Jang et al. 2026 | Interfacial Stability and Design Strategies for Halide Solid Electrolytes in High‐Voltage All‐Solid‐State Sodium‐Ion Batteries | Na 할라이드 7종은 산화 창이 넓지만 양극과의 상호 분해 구동력이 작지 않고, NaB₃O₅ 같은 코팅이 그 구동력을 크게 낮춘다. |
| `kawaguchi2026_se_size_soc_dependent_cathode_resistance` | Kawaguchi et al. 2026 | Interface Engineering in Sulfide‐Based All‐Solid‐State Batteries: Insights from Resistance Analysis | LPSCl 복합양극에서 높은 SOC는 큰 SE가, 낮은 SOC는 작은 SE가 저항이 낮아 최적 입도는 SOC에 따라 다르다. |
| `kim2026_hts_li3sc2po43_coating_midni_ncm` | Kim et al. 2026 | High-throughput discovery of Li3Sc2(PO4)3 as a protective coating for stabilizing mid-Ni NCM interfaces in all-solid-state batteries | 계면 열역학으로 좁힌 8종 가운데 Li가 실제로 움직인 Li₃Sc₂(PO₄)₃가 mid-Ni NCM523 코팅으로 뽑혔다. |
| `lee2026_lpscl_coating_thickness_ncm811` | Lee et al. 2026 | Balancing Ionic and Electronic Conductivities in All‐Solid‐State Batteries: The Effect of LPSCl Coating Thickness on Cathode Active Materials | NCM811에 입힌 LPSCl 껍질은 317 nm에서 유효 이온전도도가 가장 높았고, 유효 전자전도도는 두께가 늘수록 계속 줄었다. |
| `lee2026_mechanical_halogen_argyrodite_drycoating` | Lee et al. 2026 | Beyond Electrochemistry: Tailoring Mechanical Properties of Halogen-Substituted Argyrodites for Conformal Dry Coating and Enhanced Battery Performance | 할로겐-rich argyrodite는 산화 안정성이 나쁜데도 기계 물성과 접착이 커서 NCM 건식 코팅이 잘 되고 셀 성능이 가장 좋다. |
| `liu2026_ccto_colossal_dielectric_interlayer_dry_lpscl` | Liu et al. 2026 | Colossal-dielectric cathode interface engineering enables interfacial stability in dry-processed Li6PS5Cl solid-state batteries | CCTO를 섞은 얇은 이온겔 중간층이 끝없는 충전을 없애지만, 격리 효과 대부분은 CCTO 없는 겔로도 나온다. |
| `ncube2026_ionic_interdiffusion_lco_lgps_multiscale` | Ncube et al. 2026 | Ionic interdiffusion at cathode\|solid-electrolyte interface: A machine learning–assisted multiscale investigation and mitigation strategies | LCO\|LGPS는 상온에서 Co·O가 넘어가 interphase를 만들고, LNTO는 이를 막지만 단단해서 계면 박리를 부른다. |
| `park2026_ml_framework_stable_interfaces_assb` | Park et al. 2026 | Machine‐Learning Framework for Designing Stable Interfaces in All‐Solid‐State Lithium‐Ion Batteries | 황화물 SE와 산화물 양극은 그대로 붙이면 강하게 반응하고, O 중심 폴리음이온 코팅이 양쪽 반응을 함께 낮춘다. |
| `wang2026_lirich_mn_cathode_solid_state_review` | Wang et al. 2026 | Recent progress and perspectives of lithium-rich manganese-based cathodes for high-energy-density solid-state batteries | LRM의 고용량은 격자산소 활성화에 기대고, 그 산소 화학이 전해질 족마다 다른 열화 경로로 계면을 무너뜨린다고 정리했다. |
