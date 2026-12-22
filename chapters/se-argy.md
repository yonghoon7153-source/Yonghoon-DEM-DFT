# 아지로다이트 조성 설계

전해질 · 계면 · 장 `se-argy` · 논문 33편 · 읽기 카드 33편

> 할로젠 조성, 이종 원소 치환, 자리 무질서가 전도도와 안정성을 어떻게 바꾸는가.

## 장 서문 — 음이온 무질서가 전도를 열고 공도핑은 안정성을 얻는다

*읽기 카드 28편을 엮어 쓴 글 · 항목 30개 중 29개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

아지로다이트 Li₆PS₅X의 전도도는 할로젠이 S²⁻ 자리에 섞여 앉는 정도와 Li 공공에 크게 좌우된다. 이 점에서는 계산과 실험이 같은 방향을 가리킨다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`); Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`)]

Cl을 늘리는 길은 공정마다 다른 고용한계에서 막힌다. 이종 원소 공도핑은 전도도를 일부 내주거나 지키면서 Li 금속 계면과 대기 안정성을 얻는 쪽으로 옮겨 갔다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`); Xu et al. 2026 (`xu2026_offstoich_composite_lpsc_highvoltage`); Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`)]

도펀트가 어느 자리에 앉는지, 무질서가 어떤 기구로 전도도를 올리는지는 아직 대부분 간접 증거나 단일 배열 계산에 머물러 있다. [근거: Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`)]

### 무질서가 전도를 여나

할로젠이 S²⁻ 자리에 섞여 앉는 음이온 무질서가 케이지 사이 Li 이동을 연다는 데 계산과 실험이 함께 닿는다. de Klerk et al. 2016의 AIMD에서는 Cl을 모두 4a에 두면 케이지 간 점프가 사라졌다. Jang et al. 2025의 Li₆AsS₅Br에서도 자리반전이 없으면 Li 궤적이 고립된 고리에 갇혔다. Kraft et al. 2017의 중성자 회절에서 무질서는 Li₆PS₅Cl의 62 %에서 I 조성으로 가며 사라졌고, 원문은 I 계의 낮은 전도도를 무질서 소멸과 prefactor 붕괴로 설명했다. Adeli et al. 2019는 x=0.5에서 Cl이 4c 자리를 더 채우고 전도도가 2.5에서 9.4 mS/cm로 오른다고 적었다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`); Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`)]

무질서의 최적 정도와 그 값을 재는 방법은 카드마다 갈린다. de Klerk et al. 2016은 4c-Cl 75 %를 최적으로 예측했다. 검토 측은 MSD 기반 지표로는 600 K에서 50 %가 앞서고, 2024년 MTP-MLIP 연구는 25 %를 보고했다고 적었다. Jang et al. 2025는 전도도 최대가 배열 엔트로피 최대와 겹친다고 적었지만, 검토 측은 ΔS_conf가 반전율의 결정론적 함수라 인과를 말해 주지 않는다고 본다. 측정 쪽에서도 Feng et al. 2020 카드는 같은 Li₆PS₅Cl의 4d-Cl 값이 ³⁵Cl NMR, ³¹P NMR, X-선, 중성자 사이에서 크게 갈린다고 적었다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`)]

### Cl 과잉의 한계

Cl을 늘리고 Li를 빼는 Li₆₋ₓPS₅₋ₓCl₁₊ₓ 계열은 전도도를 올린다. 다만 단상으로 도달하는 Cl 양은 공정에 달려 있다. Adeli et al. 2019의 550 °C 공정에서는 x=0.5를 넘자 LiCl이 석출됐다. Feng et al. 2020은 조성에 따라 소결 온도를 낮춰 x = 0.7까지 단상을 얻었고, 실온 전도도는 17.3 mS cm⁻¹였다. 검토 측은 Feng et al. 2020의 계열에서 소결 온도와 조성이 함께 바뀌어 단일 변수 계열이 아니라고 본다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`)]

같은 명목 조성 Li₅.₅PS₄.₅Cl₁.₅도 열처리에 따라 단상이 되기도 하고 다상이 되기도 한다. Liu et al. 2022에서는 450 °C에서만 순상이었다. 550 °C에서는 LiCl이 다시 석출되고 두 조성의 전도도가 같아졌다. Xu et al. 2026(다상 전해질)은 480 °C에서 구워 argyrodite 기지, P₂S₆⁴⁻ 2차상, LiCl로 된 다상을 만들었다. 검토 측은 이 시료의 명목 조성이 상용 LPSC1.5와 같고 열처리도 달라 다상 고유의 몫이 분리되지 않았다고 본다. [근거: Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`); Xu et al. 2026 (`xu2026_offstoich_composite_lpsc_highvoltage`)]

### 공도핑의 맞바꿈

공도핑 논문들은 두 쪽으로 갈린다. 한쪽은 전도도를 일부 내주고 계면과 대기 안정성을 얻었고, 다른 쪽은 셋을 함께 올렸다고 보고했다. GaF₃ 공도핑 논문은 전도도가 4.5 mS cm⁻¹로 조금 줄었지만 CCD가 1.8 mA cm⁻²로 올랐다고 적었다. Yang et al. 2025의 La·O 공도핑은 σ를 6.23 mS/cm로 낮추고 CCD를 3.1 mA/cm²로 높였다. Jang et al. 2023의 ZnO 공치환에서는 전도도가 다섯 조성 내내 단조 감소했다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`)]

Cu, Ta, Nd–O를 넣은 연구들은 전도도와 계면 안정성이 함께 올랐다고 보고했다. Li et al. 2025의 CuBr₂ 도핑은 전도도를 5.3에서 10.3 mS/cm로 올렸고, Wu et al. 2026의 Br 혼합과 Ta⁵⁺ 치환은 12 mS/cm를 냈다. Xu et al. 2026(Nd–O 공도핑)은 CCD 6.62 mA/cm²를 보고했다. 검토 측은 이 논문의 수치에 오차막대와 셀 반복수가 없다고 본다. 여러 논문에서 전자전도도가 가장 낮은 조성의 CCD가 가장 높았지만, Yang et al. 2025에서는 전자전도도가 오히려 올랐는데도 CCD가 가장 높았다. [근거: Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`); Wu et al. 2026 (`wu2026_ta_argyrodite_selfpassivating`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Taklu et al. 2021 (`taklu2021_cucl_dualdoping_air_stability_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`)]

### 도펀트는 어디 앉나

3가 양이온과 O가 앉는 자리는 대부분 직접 측정으로 정해지지 않았다. GaF₃ 공도핑 논문의 Ga@4b 배정은 같은 그룹 InF₃ 논문에서 인용한 것이다. Xu et al. 2026(Nd–O 공도핑)은 Nd가 P 자리를 치환한다고 inferred라 적었다. 검토 측은 Yang et al. 2025의 Rietveld가 La와 O를 명목 점유로 고정한 템플릿이라고 본다. O는 Park et al. 2026과 Shi et al. 2026에서 PS₄ 꼭짓점 16e로 배정됐다. 검토 측은 두 논문 모두 O가 다른 자리에 들어가는 경우를 시험하지 않았다고 본다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Park et al. 2026 (`park2026_oxygen_induced_li_intercage_conduction`); Shi et al. 2026 (`shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite`)]

3가 도펀트의 4b 배정은 우리 스크리닝 규칙과 정면으로 갈린다. 우리 규칙은 3가 도판트를 모두 Li_24g에 둔다. 그래서 우리는 두 자리의 형성에너지를 DFT로 직접 비교해야 한다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`)]

### 계산과 실험의 간극

MLIP와 AIMD로 낸 전도도는 실험보다 크게 나오는 일이 잦다. Jang et al. 2025에서 x=0.5 조성의 계산 σ는 51.3 mS/cm였고, 실험값은 15.4 mS/cm였다. Lee et al. 2024의 최고 후보 62.93 mS/cm는 MTP가 실험과 맞는다고 확인된 0.001–14.8 mS/cm 구간 밖에 있다. Rao et al. 2025의 Li₅.₅PS₄.₅Cl₁.₅ 계산값에도 검토 측은 고온 외삽에 따른 과대를 의심한다. 그래서 검토 측은 경향과 비율만 쓰라고 본다. [근거: Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Lee et al. 2024 (`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`); Rao et al. 2025 (`rao2025_iodide_argyrodite`)]

실험과 맞아 보이는 계산값과 보고된 Ea도 검증으로 쓰기 어렵다는 지적이 이어진다. Jiang et al. 2022의 Li₆PS₅Cl 계산 σ 2.592 mS/cm는 실험 2.5 mS/cm에 가깝다. 검토 측은 이 일치를 낮은 Ea와 Haven 비 1 가정이 서로 상쇄한 결과로 본다. de Klerk et al. 2016의 Ea는 ν₀=10¹³ s⁻¹를 가정한 단일 온도 환산값이라 온도마다 달라진다고 검토 측은 지적한다. 우리는 Adeli et al. 2019의 Haven ratio를 근거로 Haven=1 가정 σ 환산을 절대값으로 인용하지 않는다. [근거: Jiang et al. 2022 (`jiang2022_se_doped_lpscl_high_throughput_dft`); de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₅.₅PS₄.₅Cl₁.₅ 냉간 펠릿 전도도 | 9.4±0.1 mS/cm | Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`) |
| x = 0.7 Cl 과잉 소결 펠릿 전도도 | 17.3 mS cm⁻¹ | Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`) |
| Li₆PS₅Cl 4c-Cl 75 %/50 % 점프율 비 | 1.99× | de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`) |
| Li₆PS₅Cl 음이온 자리 무질서(중성자) | 62 % | Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`) |
| MTP가 실험과 맞은 전도도 구간 | 0.001–14.8 mS/cm | Lee et al. 2024 (`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`) |
| GaF₃ 4 % 공도핑 임계전류밀도 | 1.8 mA/cm² | Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`) |
| Nd–O 공도핑 임계전류밀도 | 6.62 mA/cm² | Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`) |

### 아직 열린 문제

- 할로젠 자리 무질서의 최적값은 계산 지표와 조건에 따라 75 %, 50 %, 25 %로 갈린다. 실험 무질서 값도 측정법마다 크게 달라, 어느 정도의 무질서가 최적인지 정해지지 않았다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`)]
- Cl이나 Br 과잉 계열에서는 공공, 4d 할로젠, 24g 분율이 x 하나를 따라 함께 움직인다. 그래서 어느 것이 전도도를 정하는지 갈리지 않았다. 우리 원장의 공공 판정과 4d 배치 기원 주장도 서로 다른 레버를 지목하지만, 우리 데이터로도 가르지 못한다. [근거: Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`)]
- 3가 도펀트가 P 자리(4b)에 앉는지 Li_24g에 앉는지는 아직 답이 없다. 원문들의 4b 배정은 인용이나 추론에 기대고, 우리 스크리닝 규칙은 Li_24g를 택한다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`)]
- 대부분의 공도핑 논문에는 단독 치환 대조군이 없다. 그래서 Cu와 Br, Zn과 O, Cu와 Cl의 몫이 갈리지 않는다. 대조군을 둔 GaF₃ 공도핑 논문과 Li 2024에서는 전도도를 깎는 쪽이 F였다. [근거: Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`); Taklu et al. 2021 (`taklu2021_cucl_dualdoping_air_stability_argyrodite`); Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`)]

### 먼저 읽을 논문

1. Deiseroth et al. 2008 (`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`) — Li₆PS₅X의 F-43m 구조, Li 부분점유, S/X 자리 섞임을 처음 정의해 이후 모든 논의의 기준이 된다.
2. de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`) — 케이지 간 점프가 율속이고 할로젠 자리 무질서가 그 점프를 켠다는 계산 틀을 세웠다.
3. Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`) — Cl 과잉이 전도도를 올리는 실험 기준값과 550 °C 공정의 고용한계를 함께 보여 준다.
4. Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`) — Cl 과잉을 x = 0.7까지 밀어붙인 결과와 무질서 정량이 측정법마다 갈리는 문제를 한곳에서 볼 수 있다.
5. Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`) — 단일 도펀트 대조군으로 공도핑에서 전도도와 계면 안정성이 맞바뀌는 구조를 가장 분명하게 나눈다.

## 이 장의 논문 (33편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `liyaru_gaf3_codoping_argyrodite` |  | Dual-Functional Ga/F Co-Doped Argyrodite Sulfide Electrolytes for All-Solid-State Lithium Batteries | Li₅.₅PS₄.₅Cl₁.₅에 GaF₃를 4 % 넣으면 σ는 줄지만 F가 전자를 막아 CCD와 대기 안정성이 크게 오른다. |
| `deiseroth2008_li6ps5x_argyrodite_high_li_mobility` | Deiseroth et al. 2008 | Li₆PS₅X: A Class of Crystalline Li‐Rich Solids With an Unusually High Li⁺ Mobility | Li₆PS₅X를 단상 결정으로 확립했고, 구조와 ⁷Li NMR 선폭을 근거로 높은 Li⁺ 이동도를 주장했다 |
| `deklerk2016_diffusion_site_disorder_argyrodite` | de Klerk et al. 2016 | Diffusion Mechanism of Li Argyrodite Solid Electrolytes for Li-Ion Batteries and Prediction of Optimized Halogen Doping: The Effect of Li Vacancies, Halogens, and Halogen Disorder | Li₆PS₅X의 거시 전도는 intercage 점프가 율속이고, Cl을 4c에 75 % 두면 제한 점프율이 50 % 대비 약 두 배다. |
| `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` | Kraft et al. 2017 | Influence of Lattice Polarizability on the Ionic Conductivity in the Lithium Superionic Argyrodites Li₆PS₅X (X = Cl, Br, I) | 격자가 무르면 장벽과 전지수 인자가 함께 낮아져, 상온 전도도는 중간 강성인 Li₆PS₅Cl₀.₅Br₀.₅에서 가장 높다. |
| `adeli2019_halide_substitution_boosting_argyrodite` | Adeli et al. 2019 | Boosting Solid‐State Diffusivity and Conductivity in Lithium Superionic Argyrodites by Halide Substitution | Cl⁻/S²⁻ 비를 x=0.5까지 높이면 정전 약화, Li 공공, 자리 무질서가 겹쳐 전도도가 2.5에서 9.4 mS/cm로 오른다. |
| `zhou2019_solvent_engineered_argyrodite_li6ps5x_conductivity` | Zhou et al. 2019 | Solvent-Engineered Design of Argyrodite Li₆PS₅X (X = Cl, Br, I) Solid Electrolytes with High Ionic Conductivity | 볼밀 없이 THF와 에탄올로 만든 Li₆PS₅X는 냉간 펠릿에서 1.9–3.9 mS/cm를 보여 고상법과 같은 자릿수다. |
| `feng2020_li_deficient_argyrodite_cl_disorder` | Feng et al. 2020 | Enhanced ion conduction by enforcing structural disorder in Li-deficient argyrodites Li6−xPS5−xCl1+x | Li₆₋ₓPS₅₋ₓCl₁₊ₓ를 x = 0.7까지 단상으로 만들자 전도도가 오르고 Ea가 내려갔지만, 기전을 받치는 구조 정량은 측정법마다 갈린다. |
| `wang2020_br_rich_argyrodite_fast_ion_conduction_origin` | Wang et al. 2020 | Fast Ion Conduction and Its Origin in Li6–xPS5–xBr1+x | Br 과잉은 전도도를 올리고 4d의 Br 분율을 늘리지만, 1S3Br 배치와 24g가 그 원인이라는 주장은 가설 수준이다. |
| `zhang2020_al_substitution_li6ps5br_argyrodite` | Zhang et al. 2020 | Enhancing ionic conductivity of solid electrolyte by lithium substitution in halogenated Li-Argyrodite | 550 °C 소결 계열에서 명목 x = 0.20의 상온 이온전도도는 무치환 시료의 2.4배였고, x = 0.25부터는 둘째 상이 뚜렷했다. |
| `adeli2021_aliovalent_cation_substitution_mechanical_compression_argyrodite` | Adeli et al. 2021 | Influence of Aliovalent Cation Substitution and Mechanical Compression on Li-Ion Conductivity and Diffusivity in Argyrodite Solid Electrolytes | Ca 단독 치환으로 상온 전도도가 3.12에서 5.18 mS/cm로 올랐고, 최고값 10.2 mS/cm는 Cl까지 늘린 두 상의 펠릿에서 나왔다. |
| `taklu2021_cucl_dualdoping_air_stability_argyrodite` | Taklu et al. 2021 | Dual CuCl doped argyrodite superconductor to boost the interfacial compatibility and air stability for all solid-state lithium metal batteries | Li₆PS₅Cl에 CuCl을 x=0.1만큼 넣으면 전도도 4.34 mS/cm, CCD 3.0 mA/cm², H₂S 발생 절반을 함께 얻는다. |
| `choi2022_cl_al_codoping_li6ps5cl_argyrodite` | Choi et al. 2022 | Cl- and Al-Doped Argyrodite Solid Electrolyte Li6PS5Cl for All-Solid-State Lithium Batteries with Improved Ionic Conductivity | 25 °C에서 Cl 단독과 Al 단독의 최고 전도도를 모두 넘었다고 보고된 조성은 Li₅.₄Al₀.₁PS₄.₇Cl₁.₃뿐이다. |
| `jiang2022_se_doped_lpscl_high_throughput_dft` | Jiang et al. 2022 | Se-doped Li₆PS₅Cl and Li 5.5 PS 4.5 Cl 1.5 with improved ionic conductivity and interfacial compatibility: a high-throughput DFT study | Se 치환은 계산 전도도를 높이고 Ea를 낮추지만, 양극 계면 반응에너지와 밴드갭은 오히려 나빠진다. |
| `liu2022_cl_crystallization_interface_argyrodite` | Liu et al. 2022 | Revealing the Impact of Cl Substitution on the Crystallization Behavior and Interfacial Stability of Superionic Lithium Argyrodites | Li₅.₅PS₄.₅Cl₁.₅를 450 °C에서 어닐하면 4d 무질서가 커지고 전도도가 오르며, Li 금속과의 계면 분해도 느려진다. |
| `jang2023_zno_cosubstitution_argyrodite` | Jang et al. 2023 | Preparation of argyrodite Li6–2xZnxPS5−xOxCl with improved electrochemical performance and air stability for all-solid-state batteries | Li₆PS₅Cl에 ZnO로 Zn과 O를 함께 넣으면 CCD와 H₂S 발생은 개선되지만 이온전도도는 조성에 따라 단조 감소한다. |
| `hartel2024_transition_metal_substitution_argyrodite_structure_transport` | Hartel et al. 2024 | Investigating the Influence of Transition Metal Substitution in Lithium Argyrodites on Structure, Transport, and Solid-State Battery Performance | Zn은 두 아지로다이트 모두에서 Li의 T5 자리를 차지했고, 이온전도도는 낮아졌으며 기대한 양극 계면층 개선은 확인되지 않았다. |
| `lee2024_multicomponent_argyrodite_mixed_oxidation_mtp` | Lee et al. 2024 | Design of multicomponent argyrodite based on a mixed oxidation state as promising solid-state electrolyte using moment tensor potentials | Li₆PS₅I의 P 자리를 4가와 6가 양이온으로 함께 치환한 조합이 84개 구조 중 가장 높은 계산 전도도를 보였다. |
| `li2024_inf3_argyrodite_ultrathin_film` | Li 2024 | A Versatile InF₃ Substituted Argyrodite Sulfide Electrolyte Toward Ultrathin Films for All-Solid-State Lithium Batteries | InF₃ 공도핑은 σ를 크게 잃지 않고 Li 금속·대기·유기용매 내성을 높였지만, In과 F가 맡는 역할은 축마다 다르다. |
| `liu2024_pband_center_sbo_dual_interface` | Liu et al. 2024 | Regulating p‐Band Center of Sulfur in Li‐Argyrodite to Stabilize Dual Solid–Solid Interface for Robust All‐Solid‐State Lithium–Sulfur Battery | Sb와 O를 넣은 Li₆PS₅Cl은 리튬 금속 쪽에 보호층을 만들고 황 양극 쪽에서는 전해질 산화를 줄였다. |
| `ma2024_sb_doping_lpsc_conductivity` | Ma et al. 2024 | High performance P-based argyrodite sulfide electrolytes enabled by Sb-based argyrodite doping for all-solid-state lithium metal batteries | Sn⁴⁺·Sb⁵⁺·I⁻를 함께 넣은 LPSC-0.05는 5.2×10⁻³ S/cm 전도도를 냈고, 공기노출 뒤에도 셀이 돌았다. |
| `cho2025_multicompositional_argyrodite_experimental_active_learning` | Cho et al. 2025 | Discovering Multi‐Compositional Li‐Argyrodite Solid‐State Electrolytes via Experimental Active Learning | 대리모델 없이 PSO가 고르고 합성과 EIS로 확인하는 고리를 다섯 번 돌려 P-free Ge-Si-Sb argyrodite A1을 찾았다. |
| `jang2025_thioarsenate_argyrodite_mlip_mechanism` | Jang et al. 2025 | Mechanistic insights into superionic thioarsenate argyrodite solid electrolytes via machine learning interatomic potentials | Li₆AsS₅Br의 4a/4d 자리반전은 Li 전도도를 크게 올리지만 Ehull도 올려, 원문은 중간 반전의 설계창을 제안한다. |
| `li2025_cubr2_dualdoping_argyrodite` | Li et al. 2025 | Engineering high-performance argyrodite sulfide electrolytes via metal halide doping for all-solid-state lithium metal batteries | Cu가 P 자리를, Br이 4a/4d 자리를 채우면 σ가 10.3 mS/cm로 오르고 Li 계면과 대기 안정성도 좋아진다 |
| `muy2025_li7ps6_dopant_engineering_conductivity` | Muy et al. 2025 | Optimizing Ionic Conductivity of Lithium in Li₇PS₆ Argyrodite via Dopant Engineering | 결함열역학으로 도펀트를 고르고 DeePMD 지도와 합성으로 Cl은 높게, Mg/Si는 낮게라는 처방을 냈다. |
| `rao2025_iodide_argyrodite` | Rao et al. 2025 | Iodide substituted halide-rich lithium argyrodite solid electrolytes with improved performance for all solid-state batteries | Cl-rich 아지로다이트에 I를 넣으면 E_hull이 낮아지고, I/Cl 등량에서 계산 전도도가 23.5 mS/cm로 가장 높다. |
| `yang2025_lao_dualdoping_argyrodite_lacl3` | Yang et al. 2025 | Lanthanum and oxygen co-doping of lithium argyrodite for enhanced humid air stability and lithium metal compatibility | La₂O₃ 공도핑은 σ를 9.58에서 6.23 mS/cm로 낮추지만 습윤공기 안정성과 CCD를 크게 높인다. |
| `park2026_oxygen_induced_li_intercage_conduction` | Park et al. 2026 | Oxygen-induced lithium inter-cage conduction for enhanced performance in all-solid-state batteries | Li₆PS₅Cl에 Li₂SO₄로 O를 넣으면 σ는 조금만 줄고 NCM811 계면 열화가 줄지만, inter-cage 전도 활성화 기전은 근거가 약하다. |
| `shanbhag2026_zn_incorporation_li6ps5x_argyrodite` | Shanbhag et al. 2026 | Effect of Zinc Incorporation on the Structure, Conductivity and (Electro)chemical Stability of Li6–2 x Zn x PS5X (X = Br, Cl, I) Argyrodite Solid Electrolytes | Br계 계산에서는 Zn이 Li의 길을 막지만, x = 0.1에서는 Br과 황의 자리 섞임이 늘어나 Li가 더 멀리 이동했다. |
| `shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite` | Shi et al. 2026 | Function‐Decoupled Dual‐Anion Doping via Site‐Preferential Regulation Enables High‐Performance Lithium Argyrodite Electrolytes | 산소와 셀레늄을 함께 치환한 Li₆PS₅Cl은 실온 이온 전도도를 무도핑 수준으로 유지하면서 습한 공기에서 황화수소를 덜 방출했다. |
| `warren2026_liquid_phase_thiophosphate_lpscl_synthesis` | Warren et al. 2026 | Stable liquid-phase thiophosphate enables rapid reaction time for Li₆PS₅Cl sulfide electrolytes | 2:1 Li₂S–P₄S₁₀ 아세토니트릴 용액은 보관 가능한 전구체가 되고, 수 초 혼합과 550 °C 소결로 Li₆PS₅Cl을 낸다. |
| `wu2026_ta_argyrodite_selfpassivating` | Wu et al. 2026 | High‐Conductivity Argyrodite Electrolyte with Self‐Passivating Stability for Single‐Electrolyte All‐Solid‐State Lithium Batteries | Cl/Br 혼합과 Ta⁵⁺ 치환으로 σ 12 mS/cm를 얻었고, Ta 계면 산물이 실용 창을 0.1 – 4.3 V로 넓혔다. |
| `xu2026_ndo_codoping_argyrodite` | Xu et al. 2026 | High-air-stability lithium superionic conductor with excellent Li-metal compatibility for superior all-solid-state Li batteries | Li₅.₃PS₄.₃Cl₁.₇에 Nd–O를 x=0.025만큼 넣으면 전도도, CCD, 공기 안정성이 함께 오르지만 Nd 자리는 추정에 머문다. |
| `xu2026_offstoich_composite_lpsc_highvoltage` | Xu et al. 2026 | Locally off-stoichiometric composite-phase reconstruction of argyrodite sulfide electrolytes for high-voltage all-solid-state lithium batteries | Li₅.₅PS₄.₅Cl₁.₅ 명목 조성을 480 °C로 구우면 argyrodite 기지, P₂S₆⁴⁻ 2차상, LiCl의 다상이 되고 NCM811 셀 성능이 오른다. |
