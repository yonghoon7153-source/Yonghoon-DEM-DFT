# 아지로다이트 조성 설계

전해질 · 계면 · 장 `se-argy` · 논문 28편 · 읽기 카드 28편

> 할로젠 조성, 이종 원소 치환, 자리 무질서가 전도도와 안정성을 어떻게 바꾸는가.

## 장 서문 — 음이온 자리 무질서가 전도도를 열고 공도핑은 계면을 산다

*읽기 카드 28편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-06*

할로젠 조성, 이종 원소 치환, 자리 무질서가 아지로다이트의 Li 전도도와 계면·대기 안정성을 어떻게 바꾸는지가 여기 묶인 논문들의 공통 질문이다. [근거: Deiseroth et al. 2008 (`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`); de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`)]

Cl을 늘리거나 할로젠을 4a/4d에 섞으면 전도도가 오른다는 방향은 계산과 실험이 함께 받친다. 그 기원이 무질서인지 Li 공공인지는 아직 갈리지 않았다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`)]

양이온과 음이온을 함께 넣는 공도핑은 Li 금속 계면과 대기 안정성을 높였다. F나 O가 들어간 조합은 대개 전도도를 내주었다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Park et al. 2026 (`park2026_oxygen_induced_li_intercage_conduction`); Shi et al. 2026 (`shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite`)]

### 무질서가 전도도를 여나

Deiseroth et al. 2008은 Li₆PS₅X가 Li를 48h와 24g에 무질서하게 부분점유하는 F-43m 구조임을 확립했고, 이 결과가 논의의 출발점이다. 같은 논문은 Cl과 Br에서 S²⁻와 할라이드가 자유 음이온 자리를 섞어 앉고, I에서는 질서를 이룬다고 보였다. de Klerk et al. 2016은 AIMD로 거시 전도의 율속이 케이지 간 점프라고 계산했다. 같은 계산에서 할로젠이 4a와 4c에 섞여 앉아야 그 점프가 켜졌고, Li₆PS₅I에서는 케이지 간 점프가 나오지 않았다. Kraft et al. 2017은 중성자로 Li₆PS₅Cl의 음이온 자리 무질서를 62 %로 정했고, 이 무질서는 I에서 사라졌다. 원문은 I 계의 낮은 전도도를 무질서 소멸과 prefactor 붕괴로 설명했다. [근거: Deiseroth et al. 2008 (`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`); de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`)]

무질서가 얼마일 때 전도도가 최대인지는 계산마다 다르다. de Klerk et al. 2016은 Li₆PS₅Cl에서 4c-Cl 75 %를 최적으로 계산했다. 검토 측은 이 결론이 단위셀과 분포당 단일 배열에 묶인다고 보며, 2024년 MTP-MLIP 연구는 25 %를 보고했다고 적었다. Jang et al. 2025는 Li₆AsS₅Br에서 반전 50 %에 전도도가 최대이고, 이 점이 배열 엔트로피 최대와 겹친다고 적었다. 검토 측은 ΔS_conf가 반전율의 결정론적 함수라 인과를 말하지 못한다고 본다. Kraft et al. 2017은 무른 격자가 E_A와 prefactor를 함께 낮춘다는 다른 축을 보탰고, 그래서 상온 최대가 중간 강성의 Li₆PS₅Cl₀.₅Br₀.₅에서 나왔다고 적었다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`)]

### Cl 과잉은 어디까지

Li₆₋ₓPS₅₋ₓCl₁₊ₓ 계열에서 Cl을 늘리면 전도도가 오른다는 결과는 실험마다 같지만, 그 이유로 지목하는 레버는 서로 다르다. Adeli et al. 2019는 x=0.5에서 9.4±0.1 mS/cm를 얻었다. 원문은 그 기작으로 정전 약화, Li 공공, 자리 무질서를 들었고, 할로겐을 늘려도 σ가 크게 바뀌지 않는다는 de Klerk MD의 결론을 실험으로 판정했다. Feng et al. 2020은 x = 0.7에서 17.3 mS cm⁻¹를 얻었다. 원문은 AIMD 세 모형으로 혼합이 Ea를 정하고 결핍이 σ의 크기를 정한다고 제시했다. Wang et al. 2020은 Br 계열에서 1S3Br 배치와 24g Li를 기원으로 들었다. 검토 측은 그 배치별 점프율이 de Klerk 2016의 Li₆PS₅Cl 값을 빌린 것이라 상관에 그친다고 본다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`); de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`)]

고용한계는 물질 상수가 아니라 공정을 따라 움직인다. Adeli et al. 2019의 550 °C 공정에서는 x=0.6에서 LiCl이 석출됐다. Feng et al. 2020은 소결 온도를 460 °C까지 낮추며 x = 0.7까지 단상을 얻었다. Liu et al. 2022는 Li₅.₅PS₄.₅Cl₁.₅의 순상 창이 450 °C로 좁고, 550 °C에서는 Cl-rich의 전도도 우위가 사라졌다고 적었다. Xu et al. 2026(다상)은 같은 명목 조성을 480 °C로 구우면 argyrodite 기지에 P₂S₆⁴⁻ 2차상과 LiCl이 더해진다고 보고했고, 이에 따라 우리 modelc의 단일상 가정은 공정 의존적이다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`); Xu et al. 2026 (`xu2026_offstoich_composite_lpsc_highvoltage`)]

### 공도핑의 맞바꿈

공도핑은 계면과 대기 안정성을 얻는 대신 전도도를 내주는 경우가 많고, 그 비용은 주로 F나 O에서 온다. 단일 도판트 대조군을 둔 두 연구가 F의 몫을 보였다. GaF₃ 공도핑 논문(연도 미기재)에서는 Ga-only가 6.4, F-only가 2.3 mS cm⁻¹였다. Li 2024에서는 In 단독이 7, F 단독이 4.3 mS cm⁻¹였다. O를 넣은 Jang et al. 2023, Yang et al. 2025, Park et al. 2026은 모두 σ가 줄었고, Shi et al. 2026은 Se를 함께 넣어 O 단독 치환의 전도도 손실을 메웠다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Park et al. 2026 (`park2026_oxygen_induced_li_intercage_conduction`); Shi et al. 2026 (`shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite`)]

얻는 쪽에서는 전자전도도가 낮은 조성일수록 CCD가 높다는 역상관이 여러 계에서 반복됐다. GaF₃, CuCl, CuBr₂ 도핑 연구가 모두 이 관계를 적었다. CCD는 GaF₃ 공도핑에서 1.8 mA/cm², Xu et al. 2026(Nd–O)에서 6.62 mA/cm²에 이르렀다. 다만 CCD를 무엇이 정하는지는 갈린다. Liu et al. 2022는 전도도가 CCD를 주로 정한다고 적었고, Yang et al. 2025는 CCD가 이온전도도와 상관없어 보인다고 적었다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Taklu et al. 2021 (`taklu2021_cucl_dualdoping_air_stability_argyrodite`); Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`)]

### 도펀트는 어디 앉나

3가와 4가 금속이 P 자리(4b)에 들어간다는 배정이 많지만, 직접 증거의 세기는 논문마다 크게 다르다. GaF₃ 공도핑 논문의 자리 배정은 같은 그룹의 InF₃ 선행 논문을 그대로 인용한 것이다. Xu et al. 2026(Nd–O)은 전도도와 CCD를 함께 올렸지만, Nd@P는 Rietveld나 EXAFS 없이 inferred라고 적었다. 검토 측은 Yang et al. 2025의 Rietveld가 La와 O를 명목 점유로 고정한 템플릿이라고 본다. 반면 Wu et al. 2026은 XANES와 EXAFS로 Ta⁵⁺의 TaS₄ 사면체를 보였고, Liu et al. 2024는 NPD로 Sb@4b와 O@16e를 정련했다. Jang et al. 2023은 Zn을 이온반경 근거로 Li 자리에 놓았다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Wu et al. 2026 (`wu2026_ta_argyrodite_selfpassivating`); Liu et al. 2024 (`liu2024_pband_center_sbo_dual_interface`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`)]

우리 스크리닝 규칙은 3가 도펀트를 모두 Li_24g에 두므로, Ga, In, Nd를 4b에 놓는 원문들과 갈린다. 그래서 우리는 두 자리의 형성에너지를 직접 비교해야 한다. Muy et al. 2025의 결함 계산은 Li 자리에서 Mg²⁺와 Zn²⁺가 Li를 쉽게 대체한다고 보았다. O의 자리는 Park et al. 2026과 Shi et al. 2026이 16e를 지목한다. 다만 Shi et al. 2026은 Li₂O 원료에서는 4d, P₂O₅ 원료에서는 16e로 O가 간다고 보고했고, 검토 측은 두 연구의 정련 모형이 다른 자리 조합을 시험하지 않았다고 본다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Muy et al. 2025 (`muy2025_li7ps6_dopant_engineering_conductivity`); Park et al. 2026 (`park2026_oxygen_induced_li_intercage_conduction`); Shi et al. 2026 (`shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite`)]

### 계산과 측정의 어긋남

계산 전도도는 대개 실험보다 크게 나오고, 실험과 맞아 보이는 경우에도 근거가 약하다. Jang et al. 2025의 계산 σ는 실험과 겹치는 두 조성에서 3.3배와 6.3배 컸다. Lee et al. 2024가 내세운 혼합 할로겐 값은 MTP가 실험과 맞은 0.001–14.8 mS/cm 구간 밖이다. Jiang et al. 2022의 호스트 σ가 실험값과 가까운 것을 검토 측은 낮은 Ea와 Haven 비 1 가정이 상쇄한 결과로 본다. Rao et al. 2025도 고온 AIMD 외삽이어서, 검토 측은 Ea와 비율 경향만 믿으라고 본다. [근거: Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Lee et al. 2024 (`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`); Jiang et al. 2022 (`jiang2022_se_doped_lpscl_high_throughput_dft`); Rao et al. 2025 (`rao2025_iodide_argyrodite`)]

실험값끼리도 측정 조건이 달라 그대로 나란히 놓기 어렵다. 전도도는 대부분 bulk와 입계를 가르지 않은 total 값이며, Adeli et al. 2019는 cold-press 펠릿을, Feng et al. 2020은 소결 펠릿을 쟀다. Cho et al. 2025의 A1은 측정 중 압력을 빼면 7.45 mS/cm, 유지하면 13.02 mS/cm로 갈렸다. 구조 정량도 방법마다 달라, Feng et al. 2020의 x = 0 시료에서 4d-Cl은 ³⁵Cl, ³¹P, X-선이 서로 다른 값을 냈고 중성자 문헌값은 ≈ 62 %다. Liu et al. 2022의 무질서 값은 오차 없는 lab XRD 정련값이라, 검토 측은 약한 근거로 본다. [근거: Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`); Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Cho et al. 2025 (`cho2025_multicompositional_argyrodite_experimental_active_learning`); Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₅.₅PS₄.₅Cl₁.₅ cold-press σ, 298 K | 9.4±0.1 mS/cm | Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`) |
| Li₆₋ₓPS₅₋ₓCl₁₊ₓ x = 0.7 σ, 25 °C | 17.3 mS cm⁻¹ | Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`) |
| Li₆PS₅Cl 음이온 자리 무질서(중성자) | 62 % | Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`) |
| 4c-Cl 75 %/50 % 제한 점프율 비, 450 K | 1.99× | de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`) |
| F 단독 대조군 σ (Li₅.₇PS₄.₇Cl 계) | 4.3 mS cm⁻¹ | Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`) |
| Nd–O 공도핑 CCD, x=0.025 | 6.62 mA/cm² | Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`) |
| A1 σ, 측정 중 압력 유지 | 13.02 mS/cm | Cho et al. 2025 (`cho2025_multicompositional_argyrodite_experimental_active_learning`) |
| MTP가 실험과 맞은 전도도 구간 | 0.001–14.8 mS/cm | Lee et al. 2024 (`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`) |

### 아직 열린 문제

- Li₆PS₅Cl에서 4c 할로젠 점유의 최적점은 정해지지 않았다. de Klerk et al. 2016의 75 %는 지표와 단일 배열에 묶여 있고, 2024년 MTP-MLIP 연구는 25 %를 보고했다. Jang et al. 2025는 As/Br 계에서 50 %를 냈지만 반전 준위마다 배열이 하나뿐이다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`)]
- Cl·Br 과잉이 전도도를 올리는 레버가 Li 공공인지 4d 배치인지는 갈리지 않았다. x 하나만 바꾼 계열에서는 공공, 4d 할로젠, 24g 분율이 함께 움직였고, 우리 데이터로도 아직 가르지 못한다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`)]
- 3가 도펀트가 4b에 앉는지 Li_24g에 앉는지는 직접 측정이 거의 없다. 원문들의 배정은 우리 스크리닝 규칙과 충돌한다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`)]
- 공도핑이 CCD를 올리는 계면 기구는 가설에 머문다. Yang et al. 2025의 LaCl₃ 층은 측정 없는 도식이다. Xu et al. 2026(Nd–O)의 Li–Nd 합금은 원문도 plausible이라고만 적었다. 검토 측은 Wu et al. 2026의 금속 Ta⁰가 전자 절연이라는 설계 원칙과 충돌한다고 본다. [근거: Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Wu et al. 2026 (`wu2026_ta_argyrodite_selfpassivating`)]

### 먼저 읽을 논문

1. Deiseroth et al. 2008 (`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`) — Li₆PS₅X의 구조, Li 자리, S/X 자리 섞임을 처음 정의해 이후 모든 논의의 기준이 된다.
2. de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`) — 케이지 간 점프와 4a/4c 무질서라는 틀을 세웠고, 뒤 논문들이 이 계산값을 인용하거나 반박한다.
3. Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`) — Cl 과잉 계열의 전도도, 중성자 점유율, 고용한계를 실험으로 정리한 기준점이다.
4. Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`) — 고용한계를 넘긴 조성과 측정법마다 갈리는 4d-Cl 정량을 함께 보여 준다.
5. Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`) — 단일 도펀트 대조군으로 공도핑에서 양이온과 F의 몫을 가른 드문 사례다.

## 이 장의 논문 (28편)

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
| `cho2025_multicompositional_argyrodite_experimental_active_learning` | Cho et al. 2025 | Discovering Multi‐Compositional Li‐Argyrodite Solid‐State Electrolytes via Experimental Active Learning | 대리모델 없이 PSO가 고르고 합성과 EIS로 확인하는 고리를 다섯 번 돌려 P-free Ge-Si-Sb argyrodite A1을 찾았다. |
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
