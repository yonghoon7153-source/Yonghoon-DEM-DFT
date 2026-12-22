# 양극 계면과 코팅

전해질 · 계면 · 장 `se-cathode` · 논문 49편 · 읽기 카드 49편

> 양극 활물질과 전해질 사이의 반응, 코팅 물질 선정, 고전압 구동.

## 장 서문 — 양극 코팅은 반응을 막는 만큼 수송을 내준다

*읽기 카드 45편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

황화물 고체전해질과 산화물 양극은 맞붙이면 열역학적으로 크게 반응한다. 그 원인은 O와 S 음이온의 불일치와 탈리튬된 양극 쪽으로 모인다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Nolan et al. 2019 (`nolan2019_chemistries_stable_high_energy_cathodes`); Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`)]

계산 스크리닝은 양쪽에 안정한 코팅으로 폴리음이온 산화물, 특히 Li₃PO₄ 계열을 거듭 골랐다. 실험은 LiNbO₃, LTO, 할라이드, 산소결핍 ZrO₂ 코팅으로 수명과 계면 저항이 나아지는 것을 보였다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`); Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`); Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`); Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`)]

그러나 보호층이 두꺼워지면 이온과 전자의 수송을 잃는다. 자주 기전으로 불리는 공간전하층은 아직 어느 논문에서도 정량되지 않았다. [근거: Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`); Lee et al. 2026 (`lee2026_lpscl_coating_thickness_ncm811`); Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`); Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`); Chen et al. 2024 (`chen2024_space_charge_layer_ncm_linbo3_lpscl`)]

### 맨 계면은 왜 반응하나

코팅 없이는 황화물과 산화물 양극이 크게 반응한다는 데 닫힌계 열역학 계산들이 일치한다. Zhu et al. 2016은 황화물–LCO 상호 반응 에너지를 −340 ~ −564 meV/atom으로, 산화물 전해질–LCO 값을 0 ~ −53 meV/atom으로 적었다. 원문은 그 원인을 Co가 아니라 O와 S 음이온 화학퍼텐셜의 불일치로 보았다. Park et al. 2026은 황화물 일곱 종과 양극 열 종의 평균을 −332 meV/atom으로 계산했다. 원문은 반응성을 전해질보다 양극 화학이 좌우한다고 적었다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`)]

충전된 양극일수록 제약이 커진다는 데서도 계산들이 같은 방향을 가리킨다. Zhu et al. 2016에서 Li₃PS₄–LCO 값은 −405 meV/atom이었고, 충전 상태 Li₀.₅CoO₂와의 값은 −564 meV/atom이었다. Nolan et al. 2019는 접촉 고체 236종을 양극 여덟 상태와 맞댔다. 원문은 탈리튬 양극이 Li가 많은 물질과 반응하는 것을 가장 큰 제약으로 정리했다. Nolan et al. 2021은 가넷 LLZO와 NMC의 반응도 Li 화학퍼텐셜 불일치에서 온다고 보았다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Nolan et al. 2019 (`nolan2019_chemistries_stable_high_energy_cathodes`); Nolan et al. 2021 (`nolan2021_garnet_cathode_coating`)]

### 코팅을 고르는 기준

계산 스크리닝은 양극과 전해질 양쪽과의 반응 에너지를 거름망으로 쓰고, 그 끝에는 폴리음이온 산화물이 거듭 남는다. Xiao et al. 2019는 104,082종을 네 게이트로 걸러 184종을 남겼고, 산화물 생존자는 거의 폴리음이온 산화물이었다. Park et al. 2026은 반응성 프로파일로 군집을 나눈 뒤 O와 B, P, Si 폴리음이온 조성을 설계영역으로 골랐다. Zhu et al. 2016에서 Li₃PO₄는 네 상대와의 반응 에너지가 모두 0이었다. 검토 측은 Nolan et al. 2019 데이터에서도 Li₃PO₄를 실질적 승자로 본다. [근거: Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`); Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Nolan et al. 2019 (`nolan2019_chemistries_stable_high_energy_cathodes`)]

표준 코팅인 LiNbO₃는 이 거름망에서 황화물 쪽 반응 때문에 걸린다. LiNbO₃와 Li₃PS₄의 반응 에너지를 Zhu et al. 2016은 −155 meV/atom으로, Xiao et al. 2019는 −164 meV/atom으로 계산했다. Kim et al. 2026은 LiNbO₃가 LPSCl 계면 문턱을 근소하게 넘어 탈락했다고 적었고, 구속이 양극보다 황화물 전해질 쪽에 있다고 보았다. 판정 문턱은 논문마다 다르다. Fitzhugh et al. 2019는 50 meV atom⁻¹을, Xiao et al. 2019는 100 meV/atom을 썼다. [근거: Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`); Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Kim et al. 2026 (`kim2026_hts_li3sc2po43_coating_midni_ncm`); Fitzhugh et al. 2019 (`fitzhugh2019_ht_functionally_stable_interfaces_sulfide`)]

### 원자 단위 계면 기전

정적 DFT 계면 계산은 황화물 쪽 Li가 쉽게 빠지는 자리와 Co↔P 교환을 기전 후보로 내놓았다. Haruyama et al. 2014에서 LCO|LPS 계면 LP2 자리의 Li 공공 형성에너지는 1.44 eV였고, 벌크 LPS 값은 3.2 eV였다. Haruyama et al. 2017은 계면 Co↔P 교환이 조사한 열여섯 조합 모두에서 발열이라고 계산했다. 같은 교환은 벌크끼리 일어나면 +1.98 eV로 흡열이었다. Okuno et al. 2020은 산화물 전해질과 LTO 버퍼가 형성에너지가 낮은 자리를 줄인다고 적었다. [근거: Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`); Haruyama et al. 2017 (`haruyama2017_cation_mixing_co_diffusion_lco_lps`); Okuno et al. 2020 (`okuno2020_sulfide_vs_oxide_electrolyte_cathode_interfaces`)]

MLIP 분자동역학은 같은 계면을 시간축으로 보았지만, 정적 계산과 어긋나는 지점이 있다. Hu et al. 2024의 LCO/Li₆PS₅Cl 궤적에서는 S–O 교환이 즉시 일어났지만 Co↔P 교환 산물은 나오지 않았다. 원문은 그 반응을 운동학적으로 불확실하다고 해석했다. Ncube et al. 2026은 Li↔Co 치환에너지를 LGPS에서 −1.109 eV로 적었다. 검토 측은 이 값이 정의가 있는 Haruyama 2017과 부호가 어긋난다고 본다. Guo 2025는 범용 MLIP로 충전 계면의 Li 고갈과 양이온 상호확산을 보였지만, 검토 측은 남는 것이 정성 기전의 존재 증명이라고 본다. [근거: Hu et al. 2024 (`hu2024_amorphous_lif_coating_lco_lpscl_interface`); Haruyama et al. 2017 (`haruyama2017_cation_mixing_co_diffusion_lco_lps`); Ncube et al. 2026 (`ncube2026_ionic_interdiffusion_lco_lgps_multiscale`); Guo 2025 (`guo2025_kinetic_cathode_se_interface`)]

### 보호와 수송의 맞교환

코팅을 두껍게 하면 수명은 늘지만 초기 용량이나 전자 전도를 잃는 경향이 여러 편에서 반복된다. Kim et al. 2025에서 분체 ALD LTO 막이 두꺼워지자 100사이클 유지율은 48 %에서 90 %로 올랐고, 첫 방전 용량은 줄었다. LPSCl 껍질 두께를 바꾼 Lee et al. 2026에서는 유효 이온전도도가 317 nm에서 가장 높았다. 같은 논문에서 유효 전자전도도는 두께가 늘수록 계속 줄었다. Choi et al. 2026에서는 화학양론 ZrO₂ 코팅이 전자 절연 장벽이 되어 계면 저항이 192.9 Ω까지 커졌다. [근거: Kim et al. 2025 (`kim2025_lto_pald_conformal_coating_nca`); Lee et al. 2026 (`lee2026_lpscl_coating_thickness_ncm811`); Choi et al. 2026 (`choi2026_bzox_dry_zro2x_nmc_shell_coating`)]

두께 효과를 따로 떼어 낸 실험은 아직 없다. Bong et al. 2023에서 300사이클 유지율은 무코팅 26.5 %에서 가장 두껍고 고른 LiNbO₃ 코팅의 85.1 %로 올랐다. 다만 두께와 균일도가 코팅 횟수 하나에 묶여 함께 바뀌었다. 검토 측은 이득의 대부분이 무코팅에서 가장 얇은 코팅으로 가는 첫 단계에서 나온다고 본다. Clausnitzer et al. 2024는 용량 손실을 정하는 것이 막의 옴 저항보다 Li 확산도라고 보았고, 100 nm 막의 확산도가 1·10⁻¹² cm²/s보다 크게 낮으면 안 된다는 문턱을 제시했다. [근거: Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`); Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`)]

### 고전압과 전해질 산화

고전압에서 황화물 전해질의 산화는 코팅으로 없앤다기보다 경로를 바꾸거나 고르게 만든다고 해석된다. Kang et al. 2025에서 LPSCl 건식 코팅 쪽은 기생반응이 더 많았지만 더 균일했고, 200 사이클 유지율이 15.0 % 더 높았다. 검토 측은 Qian et al. 2025의 LiPO₂F₂ 코팅이 산화 개시 전압을 옮긴 것이 아니라 산화 경로를 막았다고 읽는다. Du et al. 2022는 2.0 V 방전하한에서 충전 때 생긴 −S⁰−가 사라졌다고 보고했다. 검토 측은 그중 가역인 것이 황 채널뿐이라고 본다. [근거: Kang et al. 2025 (`kang2025_highvoltage_parasitic_reaction_benefit_sulfide_assb`); Qian et al. 2025 (`qian2025_lipo2f2_coating_stable_cei`); Du et al. 2022 (`du2022_lmro_lpscl_reversible_redox_assb`)]

코팅이 지킬 수 있는 범위는 양극 자체의 안정성과 코팅 물질의 화학적 궁합이 정한다. Wei et al. 2023에서 LiNbO₃ 코팅의 이득은 3.9 V 창에서 가장 컸다. 4.2 V 창에서는 LiCoO₂의 비가역 상전이가 열화를 지배했다. Cha et al. 2024에서는 NCM, LPSCl과 모두 호환된 Li₂ZrCl₆만 계면저항을 20.1 Ω·cm²로 낮췄다. Qi et al. 2025는 4.5 V에서 할라이드 셀은 장기에, 황화물 셀은 첫 사이클에 무너진다고 적었다. [근거: Wei et al. 2023 (`wei2023_linbo3_coating_cutoff_voltage_lco_argyrodite`); Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`); Qi et al. 2025 (`qi2025_high_voltage_limits_halide_sulfide_assb`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 황화물–LCO 닫힌계 상호 반응 에너지 | −340 ~ −564 meV/atom | Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`) |
| 황화물 SE–양극 70쌍 평균 반응에너지 | −332 meV/atom | Park et al. 2026 (`park2026_ml_framework_stable_interfaces_assb`) |
| LiNbO₃–Li₃PS₄ 닫힌계 반응 에너지 | −155 meV/atom | Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`) |
| LCO\|LPS 계면 LP2 Li 공공 형성에너지 | 1.44 eV | Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`) |
| LCO\|LPS 계면 Co2↔P3 교환에너지 | −2.18 eV | Haruyama et al. 2017 (`haruyama2017_cation_mixing_co_diffusion_lco_lps`) |
| 100 nm 계면 막 Li 확산도 문턱 | 1·10⁻¹² cm²/s | Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`) |
| LiNbO₃ 코팅 NCM523 300사이클 유지율 | 85.1 % | Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`) |
| Li₂ZrCl₆ 코팅 NCM 계면저항 | 20.1 Ω·cm² | Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`) |

### 아직 열린 문제

- 공간전하층은 여러 편이 기전으로 부르지만, 그 두께, 전위, Debye 길이를 정량한 논문은 없다. 검토 측은 Haruyama et al. 2014와 Chen et al. 2024 모두에서 SCL이 한 번도 측정되거나 계산되지 않았다고 본다. 검토 측은 Wang et al. 2026 리뷰의 공간전하층 서술에 부호 오류가 있다고도 본다. [근거: Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`); Chen et al. 2024 (`chen2024_space_charge_layer_ncm_linbo3_lpscl`); Wang et al. 2026 (`wang2026_lirich_mn_cathode_solid_state_review`)]
- Li₃InCl₆가 양극 계면에 이로운지에 대한 판정이 엇갈린다. Cha et al. 2024에서 Li₃InCl₆ 코팅은 LPSCl과 분해해 100 사이클 유지율이 무코팅보다 낮았다. Lu et al. 2024에서는 Li₃InCl₆를 코팅과 catholyte로 겸한 셀이 저온에서 가장 좋았다. 우리는 LIC|LPSCl 접촉면적이 판정을 뒤집는다는 화해 가설을 두고 있다. [근거: Cha et al. 2024 (`cha2024_dualcompatible_halide_ncm_lpscl_interface`); Lu et al. 2024 (`lu2024_lowtemp_assb_li2zro3_interface`)]
- 0 K 열역학이 예측한 분해가 MD 궤적에서 나타나지 않는 경우가 있다. Kim et al. 2026은 같은 Li₃Sc₂(PO₄)₃‖NCM523 계면에 대해 표에는 분해 생성물을 적었지만, MD에서는 반응성이 무시할 만하다고 결론지었다. 검토 측은 MD에서 깨지지 않은 것이 열역학 예측을 반증하지 않는다고 본다. Hu et al. 2024의 궤적에도 Haruyama et al. 2017이 계산한 Co↔P 교환 산물은 나오지 않았다. [근거: Kim et al. 2026 (`kim2026_hts_li3sc2po43_coating_midni_ncm`); Hu et al. 2024 (`hu2024_amorphous_lif_coating_lco_lpscl_interface`); Haruyama et al. 2017 (`haruyama2017_cation_mixing_co_diffusion_lco_lps`)]
- 양쪽에 안정한 코팅이 Li를 충분히 나르는지는 비어 있다. Nolan et al. 2021의 후보 코팅은 문헌 전도도가 10⁻⁷ S/cm 이하였다. Xiao et al. 2019는 V_ox가 5 V 이상이려면 Li 분율이 0.20 이하여야 한다는 맞교환을 적었다. Kim et al. 2026이 고른 코팅도 전도도 신뢰구간이 0.01에서 2.4 mS/cm로 넓다. [근거: Nolan et al. 2021 (`nolan2021_garnet_cathode_coating`); Xiao et al. 2019 (`xiao2019_cathode_coating_screening`); Kim et al. 2026 (`kim2026_hts_li3sc2po43_coating_midni_ncm`)]

### 먼저 읽을 논문

1. Zhu et al. 2016 (`zhu2016_first_principles_interface_stability_assb`) — 황화물과 LCO의 반응을 음이온 불일치로 설명하고, 닫힌계와 전위 아래 계산 틀을 함께 세운 출발점이다.
2. Xiao et al. 2019 (`xiao2019_cathode_coating_screening`) — 황화물 고체전지용 코팅을 네 게이트로 거른 깔때기의 원형으로, 폴리음이온 산화물이 왜 남는지를 보여 준다.
3. Haruyama et al. 2014 (`haruyama2014_space_charge_layer_oxide_cathode_sulfide_se`) — Li 공공 형성에너지와 단일 계면 슬랩이라는 원자 단위 지표가 여기서 시작되고, SCL 정량의 공백도 함께 드러난다.
4. Bong et al. 2023 (`bong2023_linbo3_thickness_uniformity_ncm523`) — LiNbO₃ 코팅 두께와 수명, 계면 저항을 황화물 풀셀에서 연결한 실험이고, 두께와 균일도가 묶이는 함정도 보여 준다.
5. Clausnitzer et al. 2024 (`clausnitzer2024_degradation_mechanisms_cathode_llzo`) — 계면 막의 옴 저항과 Li 확산도를 갈라 코팅과 열화층에 공통으로 쓸 정량 문턱을 준다.

## 이 장의 논문 (49편)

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
| `ncube2026_ionic_interdiffusion_lco_lgps_multiscale` | Ncube et al. 2026 | Ionic interdiffusion at cathode\|solid-electrolyte interface: A machine learning–assisted multiscale investigation and mitigation strategies | LCO\|LGPS는 상온에서 Co·O가 넘어가 interphase를 만들고, LNTO는 이를 막지만 단단해서 계면 박리를 부른다. |
| `park2026_ml_framework_stable_interfaces_assb` | Park et al. 2026 | Machine‐Learning Framework for Designing Stable Interfaces in All‐Solid‐State Lithium‐Ion Batteries | 황화물 SE와 산화물 양극은 그대로 붙이면 강하게 반응하고, O 중심 폴리음이온 코팅이 양쪽 반응을 함께 낮춘다. |
| `wang2026_lirich_mn_cathode_solid_state_review` | Wang et al. 2026 | Recent progress and perspectives of lithium-rich manganese-based cathodes for high-energy-density solid-state batteries | LRM의 고용량은 격자산소 활성화에 기대고, 그 산소 화학이 전해질 족마다 다른 열화 경로로 계면을 무너뜨린다고 정리했다. |
