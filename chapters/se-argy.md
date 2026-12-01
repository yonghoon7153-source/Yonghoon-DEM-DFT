# 아지로다이트 조성 설계

전해질 · 계면 · 장 `se-argy` · 논문 27편 · 읽기 카드 27편

> 할로젠 조성, 이종 원소 치환, 자리 무질서가 전도도와 안정성을 어떻게 바꾸는가.

## 장 서문 — 음이온 무질서가 전도를 열고, 이종 원소 치환은 안정성을 올린다

*읽기 카드 27편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

S²⁻와 할라이드가 음이온 자리를 섞어 앉는 무질서가 케이지 사이 Li 점프의 조건이라는 데는 구조 실험과 계산이 모인다. [근거: Deiseroth et al. 2008 (`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`); de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`)]

할로젠을 늘리고 Li를 빼는 조성은 전도도를 거듭 올렸지만, 공공, 무질서, Li 자리 가운데 무엇이 레버인지는 가려지지 않았다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`)]

이종 원소 치환은 Li 금속 계면과 대기 안정을 개선했으나, 원소별 몫을 대조군으로 가른 연구는 일부이고 치환 자리는 추론에 기댄 경우가 많다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Shi et al. 2026 (`shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite`); Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`)]

### 무질서와 할로젠 과잉

음이온 자리 무질서는 Li가 케이지 사이로 건너가는 조건으로 나온다. Deiseroth et al. 2008은 Cl과 Br에서 S²⁻와 할라이드가 자리를 섞어 앉고 I에서는 질서를 이룬다고 보였다. de Klerk et al. 2016의 AIMD에서 율속인 케이지 간 점프는 Cl을 모두 4a에 두면 사라졌다. Kraft et al. 2017은 무질서가 Cl 62 %에서 I 0 %로 사라진다고 측정했다. 같은 논문은 I 계의 낮은 전도도를 격자 무름이 아니라 무질서 소멸과 prefactor 붕괴로 설명했다. [근거: Deiseroth et al. 2008 (`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`); de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`)]

할로젠을 늘리고 Li를 빼는 조성은 실험에서 전도도를 거듭 올렸다. Adeli et al. 2019는 x=0.5의 냉간압착 펠릿에서 9.4 mS/cm를, Feng et al. 2020은 x = 0.7의 소결 펠릿에서 17.3 mS cm⁻¹를 보고했다. Adeli et al. 2019의 결과는 할로젠을 늘려도 σ가 크게 바뀌지 않는다는 de Klerk et al. 2016의 MD 예측과 엇갈린다. 레버로 Adeli et al. 2019는 정전 약화, Li 공공, 자리 무질서를, Feng et al. 2020은 AIMD로 4d 혼합과 Li 결핍을, Wang et al. 2020은 1S3Br 배치와 24g Li를 지목했다. 검토 측은 Wang et al. 2020의 계열에서 공공, 4d-Br, 24g 분율이 함께 움직여 기원을 가르지 못했다고 본다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`)]

### 고용한계와 공정

할로젠 과잉의 단상 상한은 합성 공정에 따라 달라진다. Adeli et al. 2019에서는 x=0.5를 넘으면 LiCl이 석출됐다. 검토 측은 x=0.5 상한을 고상 공정의 결과로 보고 열역학 상수로 읽지 않는다. Feng et al. 2020은 조성에 따라 소결 온도를 460 °C까지 내리면서 x = 0.7까지 단상을 얻었다. 다상 재구성을 다룬 Xu et al. 2026에서는 Cl 과잉 전구체를 480 °C로 구우면 단상이 아니라 argyrodite 기지, P₂S₆⁴⁻ 2차상, LiCl의 다상이 됐다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Xu et al. 2026 (`xu2026_offstoich_composite_lpsc_highvoltage`)]

조성 비교에는 열처리 차이가 자주 섞여 있다. Liu et al. 2022의 Li₅.₅PS₄.₅Cl₁.₅는 450 °C 어닐에서 전도도가 가장 높았지만 550 °C에서는 Li₆PS₅Cl과 같았다. 검토 측은 Feng et al. 2020의 계열도 x와 함께 소결 온도가 바뀌어 단일 변수 계열이 아니라고 본다. 다상 재구성을 다룬 Xu et al. 2026에서는 최적 시료의 명목 조성이 상용 Cl-rich 제품과 같은 Li₅.₅PS₄.₅Cl₁.₅이고 열처리도 달라, 검토 측은 다상 고유의 몫이 분리되지 않았다고 본다. 우리 modelc(Li₅.₄PS₄.₄Cl₁.₆)는 Adeli et al. 2019 공정에서 LiCl이 석출되는 x=0.6에 해당하므로, 우리는 단상 가정에 LiCl과 P₂S₆⁴⁻를 2차상 후보로 붙인다. [근거: Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Xu et al. 2026 (`xu2026_offstoich_composite_lpsc_highvoltage`); Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`)]

### 치환의 전도도 득실

단일 도판트 대조군을 둔 세 편은 양이온이나 Se가 전도도를 올리고 F나 O가 깎는다는 같은 그림을 보였다. GaF₃ 공도핑 연구에서 σ는 모체가 5.6, Ga 단독이 6.4, F 단독이 2.3 mS cm⁻¹였다. Li 2024에서도 In 단독은 모체보다 높고 F 단독은 낮았다. Shi et al. 2026은 O만 넣으면 전도도가 낮아지고 Se를 함께 넣으면 무도핑 수준으로 돌아온다고 보고했다. Li₂SO₄로 O를 넣은 Park et al. 2026에서도 σ는 조금 줄었다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Shi et al. 2026 (`shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite`); Park et al. 2026 (`park2026_oxygen_induced_li_intercage_conduction`)]

대조군 없이 두 원소를 한 염으로 넣은 연구에서는 전도도의 방향부터 갈린다. CuBr₂를 넣은 Li et al. 2025는 5.3에서 10.3 mS/cm로 올랐다. La₂O₃를 넣은 Yang et al. 2025는 9.58에서 6.23 mS/cm로 내려갔다. 검토 측은 Taklu et al. 2021, Jang et al. 2023, Li et al. 2025에서 두 원소의 효과가 분리되지 않았다고 본다. 치환 자리도 직접 증거가 약해, Jang et al. 2023의 Zn@Li와 Nd–O 공도핑을 다룬 Xu et al. 2026의 Nd@P는 Rietveld 정련 없이 세운 배정이다. [근거: Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Taklu et al. 2021 (`taklu2021_cucl_dualdoping_air_stability_argyrodite`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`)]

### 계면과 대기 안정

Li 금속 쪽에서는 전자전도도가 낮은 조성일수록 임계전류밀도(CCD)가 높다는 관찰이 반복됐다. GaF₃ 공도핑 연구, Li 2024, Li et al. 2025가 모두 같은 역상관을 보고했다. Yang et al. 2025에서는 전자전도도가 오히려 올랐는데도 CCD가 0.9에서 3.1 mA/cm²로 커졌다. 같은 논문은 CCD가 이온전도도와 상관없어 보인다고 적었지만, Liu et al. 2022는 전도도가 CCD를 주로 정한다고 해석했다. CCD와 대칭셀 수명은 셀 형상과 압력에 의존해 논문끼리 절대 비교할 수 없다는 단서도 붙는다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`); Liu et al. 2024 (`liu2024_pband_center_sbo_dual_interface`)]

대기 안정 쪽에서는 두 갈래의 논리가 H₂S 발생 감소를 설명한다. Li et al. 2025와 Ma et al. 2024는 soft acid인 Cu, Sn, Sb가 S와 강하게 결합해 가수분해를 막는다는 HSAB 논리를 들었다. Jang et al. 2023과 Yang et al. 2025는 O가 만든 P–O 결합이 P–S보다 강해 사면체를 지킨다고 보았다. Nd–O 공도핑을 다룬 Xu et al. 2026은 30 % RH 60 min에서 H₂S를 1.55에서 0.67 cm³/g로 줄였다. 검토 측은 Shi et al. 2026에서 O가 든 사면체의 다음 가수분해 단계도 계산상 자발적이라, H₂S 감소를 열역학적 차단으로 읽지 않는다. [근거: Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`); Ma et al. 2024 (`ma2024_sb_doping_lpsc_conductivity`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Shi et al. 2026 (`shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite`)]

### 계산과 실험의 거리

계산 전도도는 경향은 맞아도 절대값을 실험과 나란히 놓기 어렵다. Muy et al. 2025는 높은 Cl과 낮은 Mg/Si 쪽 경향을 실험이 재현했다고 적었지만, 검토 측은 계산 σ와 Ea의 절대값 인용을 금한다. Jang et al. 2025의 계산 σ는 실험과 겹치는 두 조성에서 3.3배와 6.3배 컸다. Rao et al. 2025의 Li₅.₅PS₄.₅Cl₁.₅ 계산값 18.86 mS/cm도 일부 실험값보다 높아, 검토 측은 고온 외삽 과대를 의심한다. Jiang et al. 2022의 호스트 σ가 Adeli et al. 2019의 실험값과 맞은 것도, 검토 측은 낮은 Ea와 Haven 비 1 가정이 상쇄한 결과로 본다. [근거: Muy et al. 2025 (`muy2025_li7ps6_dopant_engineering_conductivity`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Rao et al. 2025 (`rao2025_iodide_argyrodite`); Jiang et al. 2022 (`jiang2022_se_doped_lpscl_high_throughput_dft`); Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`)]

검토 측이 계산 절대값을 믿지 않는 이유는 배열 수, 셀 설정, 검증 범위에 모인다. Jiang et al. 2022, Rao et al. 2025, Jang et al. 2025는 조성이나 반전 준위마다 배열 하나만 썼다. Wu et al. 2026의 DFT 셀은 Ta 치환으로 부피가 +22.8 % 커져 실험의 +1.03 %와 어긋났다. Liu et al. 2024의 DFT 모델도 실험보다 2.5배 과도핑된 단일 배열이었다. Lee et al. 2024의 대표 전도도는 MTP가 실험으로 확인된 구간 밖에 놓인다. [근거: Jiang et al. 2022 (`jiang2022_se_doped_lpscl_high_throughput_dft`); Rao et al. 2025 (`rao2025_iodide_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Wu et al. 2026 (`wu2026_ta_argyrodite_selfpassivating`); Liu et al. 2024 (`liu2024_pband_center_sbo_dual_interface`); Lee et al. 2024 (`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₅.₅PS₄.₅Cl₁.₅ 냉간압착 σ | 9.4±0.1 mS/cm | Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`) |
| Cl 과잉 x = 0.7 소결 σ, 25 °C | 17.3 mS cm⁻¹ | Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`) |
| Li₆PS₅Cl 음이온 자리 무질서(중성자) | 62 % | Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`) |
| Li₆PS₅Cl 4c-Cl 75 %/50 % 점프율비 | 1.99× | de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`) |
| Ta 치환 Cl/Br 혼합 σ (30 °C) | 12 mS/cm | Wu et al. 2026 (`wu2026_ta_argyrodite_selfpassivating`) |
| Nd–O 공도핑 CCD (Li 대칭셀) | 6.62 mA/cm² | Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`) |
| CuCl 도핑 전자전도도 (DC 분극) | 1.49×10⁻⁹ S/cm | Taklu et al. 2021 (`taklu2021_cucl_dualdoping_air_stability_argyrodite`) |
| MTP가 실험과 맞은 σ 구간 | 0.001–14.8 mS/cm | Lee et al. 2024 (`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`) |

### 아직 열린 문제

- 무질서의 최적 수준은 정해지지 않았다. de Klerk et al. 2016은 Li₆PS₅Cl 4c-Cl 75 %를, Jang et al. 2025는 Li₆AsS₅Br 반전 50 %를 최적으로 냈고, 검토 측이 든 2024년 MTP-MLIP 연구는 25 %를 보고했다. 실측 무질서도 Feng et al. 2020의 x = 0 시료에서 측정법마다 갈린다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`)]
- GaF₃ 공도핑 연구, Li 2024, Nd–O 공도핑을 다룬 Xu et al. 2026은 Ga, In, Nd를 P 자리에 두어, 3가 도판트를 모두 Li_24g에 두는 우리 스크리닝 규칙과 갈린다. Ga 배정은 같은 그룹 선행 논문의 인용이고 Nd 배정은 정련 없는 추론이라, 우리는 두 자리의 형성에너지를 직접 비교해야 한다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`)]
- Cl 과잉의 단상 상한이 열역학 한계인지 공정의 산물인지는 가려지지 않았다. Adeli et al. 2019는 x=0.5, Feng et al. 2020은 x = 0.7까지 단상을 얻었고, 다상 재구성을 다룬 Xu et al. 2026은 480 °C에서 다상을 얻었다. x=0.6인 우리 modelc의 단상 가정은 공정에 달려 있다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Xu et al. 2026 (`xu2026_offstoich_composite_lpsc_highvoltage`)]
- CCD를 정하는 인자는 논문끼리 엇갈린다. GaF₃ 공도핑 연구와 Li et al. 2025는 낮은 전자전도도를 들지만, Yang et al. 2025는 전자전도도가 올라도 CCD가 커졌고 Liu et al. 2022는 전도도를 주인자로 본다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`)]

### 먼저 읽을 논문

1. Deiseroth et al. 2008 (`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`) — Li₆PS₅X를 처음 확립한 논문으로, Li의 48h와 24g 부분점유와 Cl, Br의 S²⁻/할라이드 자리 섞임이라는 구조의 기준을 준다.
2. de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`) — 케이지 간 점프가 율속이고 할로젠이 두 자리에 섞여 앉아야 그 점프가 켜진다는 틀을 세웠다.
3. Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`) — Cl 과잉의 실험 기준점으로, 중성자로 정한 자리 점유와 x=0.5 상한을 함께 준다.
4. Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`) — x = 0.7까지 넓힌 전도도와 함께, 무질서 정량이 측정법마다 갈린다는 문제를 보여 준다.
5. Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`) — 단일 도판트 대조군과 DC 분극으로 Ga는 전도도를 올리고 F는 전도도를 깎되 전자를 막는다는 역할 분담을 보여 준다.

## 이 장의 논문 (27편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `liyaru_gaf3_codoping_argyrodite` |  | Dual-Functional Ga/F Co-Doped Argyrodite Sulfide Electrolytes for All-Solid-State Lithium Batteries | Li₅.₅PS₄.₅Cl₁.₅에 GaF₃를 4 % 넣으면 σ는 줄지만 F가 전자를 막아 CCD와 대기 안정성이 크게 오른다. |
| `deiseroth2008_li6ps5x_argyrodite_high_li_mobility` | Deiseroth et al. 2008 | Li₆PS₅X: A Class of Crystalline Li‐Rich Solids With an Unusually High Li⁺ Mobility | Li₆PS₅X를 단상 결정으로 확립했고, 구조와 ⁷Li NMR 선폭을 근거로 높은 Li⁺ 이동도를 주장했다 |
| `deklerk2016_diffusion_site_disorder_argyrodite` | de Klerk et al. 2016 | Diffusion Mechanism of Li Argyrodite Solid Electrolytes for Li-Ion Batteries and Prediction of Optimized Halogen Doping: The Effect of Li Vacancies, Halogens, and Halogen Disorder | Li₆PS₅X의 거시 전도는 intercage 점프가 율속이고, Cl을 4c에 75 % 두면 제한 점프율이 50 % 대비 약 두 배다. |
| `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` | Kraft et al. 2017 | Influence of Lattice Polarizability on the Ionic Conductivity in the Lithium Superionic Argyrodites Li₆PS₅X (X = Cl, Br, I) | Li₆PS₅X에서 할라이드가 무거워질수록 격자가 물러져 E_A와 prefactor가 함께 낮아지고, 전도도는 중간 강성인 Li₆PS₅Cl₀.₅Br₀.₅에서 가장 높다. |
| `adeli2019_halide_substitution_boosting_argyrodite` | Adeli et al. 2019 | Boosting Solid‐State Diffusivity and Conductivity in Lithium Superionic Argyrodites by Halide Substitution | Cl⁻/S²⁻ 비를 x=0.5까지 높이면 정전 약화, Li 공공, 자리 무질서가 겹쳐 전도도가 2.5에서 9.4 mS/cm로 오른다. |
| `zhou2019_solvent_engineered_argyrodite_li6ps5x_conductivity` | Zhou et al. 2019 | Solvent-Engineered Design of Argyrodite Li₆PS₅X (X = Cl, Br, I) Solid Electrolytes with High Ionic Conductivity | 볼밀 없이 THF와 에탄올로 만든 Li₆PS₅X는 냉간 펠릿에서 1.9–3.9 mS/cm를 보여 고상법과 같은 자릿수다. |
| `feng2020_li_deficient_argyrodite_cl_disorder` | Feng et al. 2020 | Enhanced ion conduction by enforcing structural disorder in Li-deficient argyrodites Li6−xPS5−xCl1+x | Li₆₋ₓPS₅₋ₓCl₁₊ₓ를 x = 0.7까지 단상으로 만들자 전도도가 오르고 Ea가 내려갔지만, 기전을 받치는 구조 정량은 측정법마다 갈린다. |
| `wang2020_br_rich_argyrodite_fast_ion_conduction_origin` | Wang et al. 2020 | Fast Ion Conduction and Its Origin in Li6–xPS5–xBr1+x | Br 과잉은 전도도를 올리고 4d의 Br 분율을 늘리지만, 1S3Br 배치와 24g가 그 원인이라는 주장은 가설 수준이다. |
| `taklu2021_cucl_dualdoping_air_stability_argyrodite` | Taklu et al. 2021 | Dual CuCl doped argyrodite superconductor to boost the interfacial compatibility and air stability for all solid-state lithium metal batteries | Li₆PS₅Cl에 CuCl을 x=0.1만큼 넣으면 전도도 4.34 mS/cm, CCD 3.0 mA/cm², H₂S 발생 절반을 함께 얻는다. |
| `jiang2022_se_doped_lpscl_high_throughput_dft` | Jiang et al. 2022 | Se-doped Li₆PS₅Cl and Li 5.5 PS 4.5 Cl 1.5 with improved ionic conductivity and interfacial compatibility: a high-throughput DFT study | Se 치환은 계산 전도도를 높이고 Ea를 낮추지만, 양극 계면 반응에너지와 밴드갭은 오히려 나빠진다. |
| `liu2022_cl_crystallization_interface_argyrodite` | Liu et al. 2022 | Revealing the Impact of Cl Substitution on the Crystallization Behavior and Interfacial Stability of Superionic Lithium Argyrodites | Li₅.₅PS₄.₅Cl₁.₅를 450 °C에서 어닐하면 4d 무질서가 커지고 전도도가 오르며, Li 금속과의 계면 분해도 느려진다. |
| `jang2023_zno_cosubstitution_argyrodite` | Jang et al. 2023 | Preparation of argyrodite Li6–2xZnxPS5−xOxCl with improved electrochemical performance and air stability for all-solid-state batteries | Li₆PS₅Cl에 ZnO로 Zn과 O를 함께 넣으면 CCD와 H₂S 발생은 개선되지만 이온전도도는 조성에 따라 단조 감소한다. |
| `lee2024_multicomponent_argyrodite_mixed_oxidation_mtp` | Lee et al. 2024 | Design of multicomponent argyrodite based on a mixed oxidation state as promising solid-state electrolyte using moment tensor potentials | Li₆PS₅I의 P 자리를 4가와 6가 양이온으로 함께 치환한 조합이 84개 구조 중 가장 높은 계산 전도도를 보였다. |
| `li2024_inf3_argyrodite_ultrathin_film` | Li 2024 | A Versatile InF₃ Substituted Argyrodite Sulfide Electrolyte Toward Ultrathin Films for All-Solid-State Lithium Batteries | InF₃ 공도핑은 σ를 크게 잃지 않고 Li 금속·대기·유기용매 내성을 높였지만, In과 F가 맡는 역할은 축마다 다르다. |
| `liu2024_pband_center_sbo_dual_interface` | Liu et al. 2024 | Regulating p‐Band Center of Sulfur in Li‐Argyrodite to Stabilize Dual Solid–Solid Interface for Robust All‐Solid‐State Lithium–Sulfur Battery | Li₆PS₅Cl에 Sb와 O를 함께 넣어 SbS₄ 사면체를 만들면 S-p 밴드중심이 내려가 Li 금속 쪽과 S₈ 쪽 계면이 동시에 안정해진다고 원문은 주장한다. |
| `ma2024_sb_doping_lpsc_conductivity` | Ma et al. 2024 | High performance P-based argyrodite sulfide electrolytes enabled by Sb-based argyrodite doping for all-solid-state lithium metal batteries | LPSC에 LSSSI를 녹여 Sn·Sb·I를 치환하면 전도도가 오르고 Li 금속 계면과 공기 안정성이 함께 좋아진다. |
| `jang2025_thioarsenate_argyrodite_mlip_mechanism` | Jang et al. 2025 | Mechanistic insights into superionic thioarsenate argyrodite solid electrolytes via machine learning interatomic potentials | Li₆AsS₅Br의 4a/4d 자리반전은 Li 전도도를 크게 올리지만 Ehull도 올려, 원문은 중간 반전의 설계창을 제안한다. |
| `li2025_cubr2_dualdoping_argyrodite` | Li et al. 2025 | Engineering high-performance argyrodite sulfide electrolytes via metal halide doping for all-solid-state lithium metal batteries | Cu가 P 자리를, Br이 4a/4d 자리를 채우면 σ가 10.3 mS/cm로 오르고 Li 계면과 대기 안정성도 좋아진다 |
| `muy2025_li7ps6_dopant_engineering_conductivity` | Muy et al. 2025 | Optimizing Ionic Conductivity of Lithium in Li₇PS₆ Argyrodite via Dopant Engineering | 결함열역학으로 도펀트를 고르고 DeePMD 지도와 합성으로 Cl은 높게, Mg/Si는 낮게라는 처방을 냈다. |
| `rao2025_iodide_argyrodite` | Rao et al. 2025 | Iodide substituted halide-rich lithium argyrodite solid electrolytes with improved performance for all solid-state batteries | Cl-rich 아지로다이트에 I를 넣으면 E_hull이 낮아지고, I/Cl 등량에서 계산 전도도가 23.5 mS/cm로 가장 높다. |
| `yang2025_lao_dualdoping_argyrodite_lacl3` | Yang et al. 2025 | Lanthanum and oxygen co-doping of lithium argyrodite for enhanced humid air stability and lithium metal compatibility | La₂O₃ 공도핑은 σ를 9.58에서 6.23 mS/cm로 낮추지만 습윤공기 안정성과 CCD를 크게 높인다. |
| `park2026_oxygen_induced_li_intercage_conduction` | Park et al. 2026 | Oxygen-induced lithium inter-cage conduction for enhanced performance in all-solid-state batteries | Li₆PS₅Cl에 Li₂SO₄로 O를 넣으면 σ는 조금만 줄고 NCM811 계면 열화가 줄지만, inter-cage 전도 활성화 기전은 근거가 약하다. |
| `shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite` | Shi et al. 2026 | Function‐Decoupled Dual‐Anion Doping via Site‐Preferential Regulation Enables High‐Performance Lithium Argyrodite Electrolytes | 산소와 셀레늄을 함께 치환한 Li₆PS₅Cl은 실온 이온 전도도를 무도핑 수준으로 유지하면서 습한 공기에서 황화수소를 덜 방출했다. |
| `warren2026_liquid_phase_thiophosphate_lpscl_synthesis` | Warren et al. 2026 | Stable liquid-phase thiophosphate enables rapid reaction time for Li₆PS₅Cl sulfide electrolytes | 2:1 Li₂S–P₄S₁₀ 아세토니트릴 용액은 보관 가능한 전구체가 되고, 수 초 혼합과 550 °C 소결로 Li₆PS₅Cl을 낸다. |
| `wu2026_ta_argyrodite_selfpassivating` | Wu et al. 2026 | High‐Conductivity Argyrodite Electrolyte with Self‐Passivating Stability for Single‐Electrolyte All‐Solid‐State Lithium Batteries | Cl/Br 혼합과 Ta⁵⁺ 치환으로 σ 12 mS/cm를 얻었고, Ta 계면 산물이 실용 창을 0.1 – 4.3 V로 넓혔다. |
| `xu2026_ndo_codoping_argyrodite` | Xu et al. 2026 | High-air-stability lithium superionic conductor with excellent Li-metal compatibility for superior all-solid-state Li batteries | Li₅.₃PS₄.₃Cl₁.₇에 Nd–O를 x=0.025만큼 넣으면 전도도, CCD, 공기 안정성이 함께 오르지만 Nd 자리는 추정에 머문다. |
| `xu2026_offstoich_composite_lpsc_highvoltage` | Xu et al. 2026 | Locally off-stoichiometric composite-phase reconstruction of argyrodite sulfide electrolytes for high-voltage all-solid-state lithium batteries | Li₅.₅PS₄.₅Cl₁.₅ 명목 조성을 480 °C로 구우면 argyrodite 기지, P₂S₆⁴⁻ 2차상, LiCl의 다상이 되고 NCM811 셀 성능이 오른다. |
