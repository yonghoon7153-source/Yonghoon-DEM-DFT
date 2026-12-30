# 아지로다이트 조성 설계

전해질 · 계면 · 장 `se-argy` · 논문 39편 · 읽기 카드 39편

> 할로젠 조성, 이종 원소 치환, 자리 무질서가 전도도와 안정성을 어떻게 바꾸는가.

## 장 서문 — Cl 과잉과 무질서가 전도도를 올리고 치환은 안정성을 산다

*읽기 카드 39편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-28*

아지로다이트 Li₆PS₅X의 전도도는 할로젠이 음이온 자리에 얼마나 섞여 앉는지와 Li 공공이 얼마나 생기는지가 크게 좌우한다. 실험과 계산은 이 결론을 함께 받치고 있다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`); Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`)]

이종 원소 치환은 전도도를 올린 경우와 깎은 경우로 갈린다. 다수의 공도핑은 전도도를 조금 내주고 Li 금속 계면과 대기 안정성을 얻는 데 쓰였다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Taklu et al. 2021 (`taklu2021_cucl_dualdoping_air_stability_argyrodite`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`); Seol et al. 2023 (`seol2023_ga_substitution_li6ps5cl_moisture_stability`); Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`)]

치환 원소가 어느 자리에 들어가는지, 무질서의 최적점이 어디인지는 아직 열려 있다. 측정법과 계산 조건에 따라 답이 다르게 나온다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Hartel et al. 2024 (`hartel2024_transition_metal_substitution_argyrodite_structure_transport`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`)]

### 무엇이 전도도를 정하나

장거리 Li 수송은 케이지 사이를 건너는 점프가 정하고, 이 점프는 할로젠이 음이온 자리에 섞여 앉아야 일어난다. Deiseroth et al. 2008은 Li₆PS₅X를 Li가 48h와 24g를 부분점유하는 F-43m 구조로 확립했다. 같은 논문은 Cl과 Br에서는 S²⁻와 할라이드가 자리를 섞어 앉고, I에서는 질서를 이룬다고 보였다. de Klerk et al. 2016은 AIMD에서 intercage 점프가 율속이며, 할로젠을 모두 4a에 두면 이 점프가 사라진다고 계산했다. Kraft et al. 2017은 중성자 회절에서 황 자리의 할라이드 점유가 Li₆PS₅Cl 62 %, Li₆PS₅I 0 %로 나온 결과를 근거로, I에서 장벽이 다시 높아진 원인을 무질서가 사라진 데서 찾았다. [근거: Deiseroth et al. 2008 (`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`); de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`)]

Cl이나 Br을 늘리고 Li를 빼는 조성은 무질서와 Li 공공을 함께 키워 전도도를 올렸다. Adeli et al. 2019는 Li₆₋ₓPS₅₋ₓCl₁₊ₓ의 cold-press total σ가 x=0.5까지 2.5에서 9.4 mS/cm로 올랐다고 보고했다. Feng et al. 2020은 같은 계열을 x = 0.7까지 단상으로 만들었고, 25 °C 전도도가 7.1에서 17.3 mS cm⁻¹로 올랐다고 적었다. 검토 측은 Wang et al. 2020처럼 x 하나만 바꾼 계열에서는 공공, 4d 할로젠, 24g 분율이 함께 움직이므로 원인을 가를 수 없다고 본다. Shanbhag et al. 2026은 Br계 MLIP-MD에서 두 요인을 떼어 보았다. 자리 섞임만 늘리면 Li MSD가 커졌고, 자리 섞임을 고정하면 Zn을 넣은 모형과 공공만 만든 모형 모두에서 MSD가 줄었다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`); Shanbhag et al. 2026 (`shanbhag2026_zn_incorporation_li6ps5x_argyrodite`)]

### 무질서를 재는 방법

음이온 자리 무질서의 크기는 측정법에 따라 크게 달라진다. Kraft et al. 2017의 중성자 회절은 Li₆PS₅Cl의 황 자리 할라이드 점유를 62 %로 냈다. Feng et al. 2020의 무치환 시료에서는 ³⁵Cl NMR, ³¹P NMR, X-선이 4d-Cl을 서로 다른 값으로 냈고, 검토 측은 원문이 이 불일치를 다루지 않았다고 본다. Liu et al. 2022는 lab XRD Rietveld로 4d 무질서가 13.3 %에서 61.7 %로 늘었다고 보고했다. 검토 측은 S²⁻와 Cl⁻의 X선 대비가 거의 없고 표에 오차가 없으므로, 이 값을 중성자 정련값처럼 인용하면 안 된다고 본다. [근거: Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`)]

검토 측은 ⁶Li NMR의 24g와 48h 두 성분을 자리 분율로 읽은 해석도 받아들이지 않는다. Feng et al. 2020과 Wang et al. 2020은 24g 성분이 늘어난 것을 빠른 전도와 연결했다. 검토 측은 두 성분의 간격이 좁아서 Li가 빠르게 교환하면 한 선으로 합쳐져야 한다고 본다. de Klerk et al. 2016은 Li₆PS₅Cl에서 4c-Cl 75 %를 최적으로 예측했다. 그러나 검토 측은 MSD 기반 지표로는 50 %가 앞서는 온도가 있고, 2024년 MTP-MLIP 연구는 25 %를 보고했다고 적었다. Jang et al. 2025는 Li₆AsS₅Br에서 반전 50 %일 때 σ가 최대라고 보고했다. 검토 측은 배열 엔트로피가 반전율로 정해지는 값이라서 이 일치가 인과를 말해 주지 않는다고 본다. [근거: Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`); de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`)]

### Cl 과잉의 공정 한계

Cl 과잉의 상한은 물질 상수가 아니라 합성 공정에 묶인 값으로 보고되었다. Adeli et al. 2019의 고상 공정에서는 x=0.6에서 LiCl이 석출되고 σ가 3.3 mS/cm로 떨어졌지만, Feng et al. 2020은 조성에 따라 소결 온도를 낮추면서 x = 0.7까지 단상을 얻었다. Liu et al. 2022에서 Li₅.₅PS₄.₅Cl₁.₅는 450 °C 어닐에서만 순상이었고, 더 높은 온도에서는 LiCl이 다시 석출되었다. Xu et al. 2026의 다상 재구성 연구는 같은 명목 조성을 480 °C에서 구워 argyrodite 기지, P₂S₆⁴⁻ 2차상, LiCl이 섞인 다상을 얻었다. 원료 Li₂S를 Li₂O로 바꾼 Han et al. 2026의 Cl 1.5 시료에서는 아지로다이트 주상이 60.4 wt%에 그쳤다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`); Xu et al. 2026 (`xu2026_offstoich_composite_lpsc_highvoltage`); Han et al. 2026 (`han2026_low_cost_oxysulfide_argyrodite_li2o_li3po4_composite_moisture_ncm811`)]

같은 조성이라도 펠릿 처리와 측정 조건에 따라 전도도가 크게 갈린다. Adeli et al. 2019의 x=0.5 펠릿은 cold-press 상태에서 9.4 mS/cm였고, 짧게 소결하자 12.0 mS/cm가 되었다. Cho et al. 2025의 A1은 측정 중 압력을 빼면 7.45 mS/cm, 압력을 유지하면 13.02 mS/cm였다. 이 장의 실험 전도도는 대부분 bulk와 입계를 가르지 못한 total 값이다. 그래서 검토 측은 여러 논문에서 이 값을 bulk 전도도로 인용하지 말라고 적었다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Cho et al. 2025 (`cho2025_multicompositional_argyrodite_experimental_active_learning`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`)]

### 치환의 자리와 대가

치환 원소가 들어간 자리를 측정으로 정한 논문은 적고, 측정한 논문에서도 예상과 다른 자리가 나왔다. Hartel et al. 2024는 중성자와 X선을 함께 정련해 Zn이 두 계열 모두에서 Li 케이지의 T5 자리만 차지한다고 보였다. 원문은 Zn이 이 길목을 막아 전도도가 낮아졌다고 해석했다. Ga, In, Nd를 P 자리에 둔 논문들은 정련이나 분광 증거 없이 화학식과 선행 인용에 기댔다. 우리 스크리닝 규칙은 3가 도펀트를 Li_24g에 두므로 이 배정과 갈린다. Sn을 P 자리에 넣은 Kang et al. 2023과 Hwang et al. 2024는 같은 조성에서 σ와 격자의 변화 방향이 서로 반대로 나왔다. [근거: Hartel et al. 2024 (`hartel2024_transition_metal_substitution_argyrodite_structure_transport`); Seol et al. 2023 (`seol2023_ga_substitution_li6ps5cl_moisture_stability`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`); Kang et al. 2023 (`kang2023_sn_substituted_li6ps5cl_interfacial_atmospheric_stability`); Hwang et al. 2024 (`hwang2024_sn_substituted_argyrodite_air_stability_li_metal`)]

여러 공도핑은 이온전도도를 조금 내주고 Li 금속 계면과 대기 안정성을 얻었다. GaF₃ 공도핑 논문(저자, 연도 미기재)에서 σ는 5.6에서 4.5 mS cm⁻¹로 줄었고, CCD는 0.4에서 1.8 mA cm⁻²로 올랐다. Yang et al. 2025의 La·O 공도핑과 Jang et al. 2023의 ZnO 공치환도 σ를 낮추는 대신 CCD와 H₂S 발생을 개선했다. 원료 Li₂S를 모두 Li₂O로 바꾼 Han et al. 2026의 산황화물은 대가가 더 커서, σ가 9.36에서 2.87 mS/cm로 내려갔다. Taklu et al. 2021의 CuCl 도핑과 Li et al. 2025의 CuBr₂ 도핑은 전도도와 CCD를 함께 올렸다고 보고했지만, 검토 측은 두 논문 모두 양이온과 할로젠의 효과가 분리되지 않았다고 본다. GaF₃와 CuBr₂ 논문에서는 전자전도도가 낮을수록 CCD가 높았으나, La·O 공도핑에서는 전자전도도가 올랐는데도 CCD가 높아졌다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Yang et al. 2025 (`yang2025_lao_dualdoping_argyrodite_lacl3`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`); Han et al. 2026 (`han2026_low_cost_oxysulfide_argyrodite_li2o_li3po4_composite_moisture_ncm811`); Taklu et al. 2021 (`taklu2021_cucl_dualdoping_air_stability_argyrodite`); Li et al. 2025 (`li2025_cubr2_dualdoping_argyrodite`)]

### 계산이 앞서가는 곳

계산 전도도가 실험보다 높게 나오는 경향이 여러 카드에서 반복된다. Jang et al. 2025의 MLIP-MD σ는 실험값이 있는 두 조성에서 3.3배와 6.3배 컸다. Lee et al. 2024가 내세운 후보들의 σ는 MTP가 실험과 맞는다고 확인된 0.001–14.8 mS/cm 구간 밖에 있다. Rao et al. 2025의 Cl-rich 계산값도 일부 실험값보다 높아, 검토 측은 고온 외삽이 값을 부풀렸다고 의심한다. Jiang et al. 2022의 호스트 σ는 실험과 맞았지만, 검토 측은 낮은 Ea와 Haven 비 1 가정이 서로 상쇄한 결과로 본다. [근거: Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Lee et al. 2024 (`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`); Rao et al. 2025 (`rao2025_iodide_argyrodite`); Jiang et al. 2022 (`jiang2022_se_doped_lpscl_high_throughput_dft`)]

활성화에너지와 기전 설명도 계산 조건에 묶여 있다. de Klerk et al. 2016이 보고한 Ea는 아레니우스 기울기가 아니라 가정한 ν₀로 환산한 단일 온도 값이고, 검토 측이 세 온도로 다시 맞춘 값은 0.120 eV였다. 검토 측은 Muy et al. 2025가 결함 계산에서는 전하보상을 자기무결 Fermi 준위로 풀고 MD에서는 Li 제거 화학량을 고정해, 두 부분의 규약이 어긋난다고 본다. Wu et al. 2026의 DFT 셀 부피는 +22.8 % 커져 실험의 부피 팽창 +1.03 %와 맞지 않았고, 검토 측은 NEB 장벽 감소의 상당 부분이 이 인공 팽창에서 왔을 수 있다고 본다. 우리 MLIP-MD Ea도 Jiang et al. 2022의 DFT Ea처럼 실험보다 낮다. 그래서 우리는 이 결손을 힘 엔진보다 MD에서 Ea를 뽑는 프로토콜의 문제로 읽는다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Muy et al. 2025 (`muy2025_li7ps6_dopant_engineering_conductivity`); Wu et al. 2026 (`wu2026_ta_argyrodite_selfpassivating`); Jiang et al. 2022 (`jiang2022_se_doped_lpscl_high_throughput_dft`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₅.₅PS₄.₅Cl₁.₅ 냉간 펠릿 σ, 298 K | 9.4±0.1 mS/cm | Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`) |
| Cl 과잉 계열 x = 0.7 σ, 25 °C | 17.3 mS cm⁻¹ | Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`) |
| 4c-Cl 75/50 %의 점프율 비, 450 K | 1.99× | de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`) |
| Li₆PS₅Cl 황 자리 할라이드 점유, 중성자 | 62 % | Kraft et al. 2017 (`kraft2017_lattice_polarizability_argyrodite_Li6PS5X`) |
| MTP가 실험과 맞은 전도도 구간 | 0.001–14.8 mS/cm | Lee et al. 2024 (`lee2024_multicomponent_argyrodite_mixed_oxidation_mtp`) |
| GaF₃ 4 % 공도핑 CCD, Li 대칭셀 | 1.8 mA/cm² | Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`) |
| Nd–O 공도핑 x=0.025 CCD | 6.62 mA/cm² | Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`) |
| Li₂O로 만든 복합 전해질 σ, 25 °C | 2.87 mS/cm | Han et al. 2026 (`han2026_low_cost_oxysulfide_argyrodite_li2o_li3po4_composite_moisture_ncm811`) |

### 아직 열린 문제

- 할로젠 무질서의 최적점은 계산마다 다르게 나왔다. 전도도 상승이 Li 공공 때문인지 음이온 배치 때문인지도 실험 계열에서 가려지지 않았다. 우리 원장은 공공을 레버로 판정했고 Wang et al. 2020은 4d 배치를 기원으로 지목한다. 우리 데이터로도 둘 중 어느 쪽이 레버인지 가르지 못한다. [근거: de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`); Jang et al. 2025 (`jang2025_thioarsenate_argyrodite_mlip_mechanism`); Wang et al. 2020 (`wang2020_br_rich_argyrodite_fast_ion_conduction_origin`); Shanbhag et al. 2026 (`shanbhag2026_zn_incorporation_li6ps5x_argyrodite`)]
- 3가 도펀트가 P 자리에 들어가는지 Li 자리에 들어가는지는 열려 있다. 원문들은 P 자리를 택했지만 직접 정련 근거가 약하다. 우리 스크리닝 규칙은 Li_24g를 택하므로, 우리는 두 자리의 형성에너지를 직접 비교해야 한다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Seol et al. 2023 (`seol2023_ga_substitution_li6ps5cl_moisture_stability`); Li 2024 (`li2024_inf3_argyrodite_ultrathin_film`); Xu et al. 2026 (`xu2026_ndo_codoping_argyrodite`)]
- 우리 modelc Li₅.₄PS₄.₄Cl₁.₆은 Cl 과잉 계열의 x=0.6에 해당한다. 이 조성 근처는 공정에 따라 LiCl이나 P₂S₆⁴⁻ 2차상이 함께 나오므로, modelc의 단일상 가정은 공정에 따라 달라진다. [근거: Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`); Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`); Liu et al. 2022 (`liu2022_cl_crystallization_interface_argyrodite`); Xu et al. 2026 (`xu2026_offstoich_composite_lpsc_highvoltage`)]
- H₂S 발생량은 습도, 노출 시간, 장치가 논문마다 달라 공도핑들 사이의 순위를 정할 수 없다. 등시간 비교가 아닌 곡선, 상자 부피가 없는 ppm 값, 건조 공기에만 한정한 시험이 섞여 있다. Han et al. 2026의 산황화물에서는 O의 몫과 LiCl을 줄인 몫도 완전히 갈리지 않았다고 검토 측은 본다. [근거: Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`); Jang et al. 2023 (`jang2023_zno_cosubstitution_argyrodite`); Kang et al. 2023 (`kang2023_sn_substituted_li6ps5cl_interfacial_atmospheric_stability`); Seol et al. 2023 (`seol2023_ga_substitution_li6ps5cl_moisture_stability`); Ma et al. 2024 (`ma2024_sb_doping_lpsc_conductivity`); Han et al. 2026 (`han2026_low_cost_oxysulfide_argyrodite_li2o_li3po4_composite_moisture_ncm811`)]

### 먼저 읽을 논문

1. Deiseroth et al. 2008 (`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`) — Li₆PS₅X의 구조와 S/X 자리 섞임이라는 이 장의 기본 개념이 여기서 나온다.
2. de Klerk et al. 2016 (`deklerk2016_diffusion_site_disorder_argyrodite`) — 케이지 간 점프와 할로젠 무질서 최적점이라는 계산 틀을 세웠고, 후속 논문들이 이 틀과 수치를 빌려 쓴다.
3. Adeli et al. 2019 (`adeli2019_halide_substitution_boosting_argyrodite`) — Cl 과잉 계열의 실험 기준점과 중성자 정련 점유율을 준다.
4. Feng et al. 2020 (`feng2020_li_deficient_argyrodite_cl_disorder`) — Cl 과잉을 x = 0.7까지 넓혔고, 구조 정량이 측정법마다 갈리는 문제를 보여 준다.
5. Dual-Functional Ga/F Co-Doped … (`liyaru_gaf3_codoping_argyrodite`) — 단일 도판트 대조군을 갖춘 공도핑 논문으로, 전도도와 안정성의 맞바꿈을 가장 분명하게 보여 준다.

## 이 장의 논문 (39편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `liyaru_gaf3_codoping_argyrodite` |  | Dual-Functional Ga/F Co-Doped Argyrodite Sulfide Electrolytes for All-Solid-State Lithium Batteries | Li₅.₅PS₄.₅Cl₁.₅에 GaF₃를 4 % 넣으면 σ는 줄지만 F가 전자를 막아 CCD와 대기 안정성이 크게 오른다. |
| `deiseroth2008_li6ps5x_argyrodite_high_li_mobility` | Deiseroth et al. 2008 | Li₆PS₅X: A Class of Crystalline Li‐Rich Solids With an Unusually High Li⁺ Mobility | Li₆PS₅X를 단상 결정으로 확립했고, 구조와 ⁷Li NMR 선폭을 근거로 높은 Li⁺ 이동도를 주장했다 |
| `deklerk2016_diffusion_site_disorder_argyrodite` | de Klerk et al. 2016 | Diffusion Mechanism of Li Argyrodite Solid Electrolytes for Li-Ion Batteries and Prediction of Optimized Halogen Doping: The Effect of Li Vacancies, Halogens, and Halogen Disorder | Li₆PS₅X의 거시 전도는 intercage 점프가 율속이고, Cl을 4c에 75 % 두면 제한 점프율이 50 % 대비 약 두 배다. |
| `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` | Kraft et al. 2017 | Influence of Lattice Polarizability on the Ionic Conductivity in the Lithium Superionic Argyrodites Li₆PS₅X (X = Cl, Br, I) | 격자가 무르면 장벽과 전지수 인자가 함께 낮아져, 상온 전도도는 중간 강성인 Li₆PS₅Cl₀.₅Br₀.₅에서 가장 높다. |
| `adeli2019_halide_substitution_boosting_argyrodite` | Adeli et al. 2019 | Boosting Solid‐State Diffusivity and Conductivity in Lithium Superionic Argyrodites by Halide Substitution | Cl⁻/S²⁻ 비를 x=0.5까지 높이면 정전 약화, Li 공공, 자리 무질서가 겹쳐 전도도가 2.5에서 9.4 mS/cm로 오른다. |
| `zhou2019_solvent_engineered_argyrodite_li6ps5x_conductivity` | Zhou et al. 2019 | Solvent-Engineered Design of Argyrodite Li₆PS₅X (X = Cl, Br, I) Solid Electrolytes with High Ionic Conductivity | 볼밀 없이 THF와 에탄올로 만든 Li₆PS₅X는 냉간 펠릿에서 1.9–3.9 mS/cm를 보여 고상법과 같은 자릿수다. |
| `feng2020_li_deficient_argyrodite_cl_disorder` | Feng et al. 2020 | Enhanced ion conduction by enforcing structural disorder in Li-deficient argyrodites Li6−xPS5−xCl1+x | Li₆₋ₓPS₅₋ₓCl₁₊ₓ를 x = 0.7까지 단상으로 만들자 전도도가 오르고 Ea가 내려갔지만, 기전을 받치는 구조 정량은 측정법마다 갈린다. |
| `hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling` | Hikima et al. 2020 | High ionic conductivity of multivalent cation doped Li₆PS₅Cl solid electrolytes synthesized by mechanical milling | 열처리 없이 볼밀로 YCl₃ 등을 섞은 Li₆PS₅Cl은 50 °C 위에서 전체 전도도가 크게 올랐고, 원문은 금속이 입계에 남았다고 읽었다. |
| `wang2020_br_rich_argyrodite_fast_ion_conduction_origin` | Wang et al. 2020 | Fast Ion Conduction and Its Origin in Li6–xPS5–xBr1+x | Br 과잉은 전도도를 올리고 4d의 Br 분율을 늘리지만, 1S3Br 배치와 24g가 그 원인이라는 주장은 가설 수준이다. |
| `zhang2020_al_substitution_li6ps5br_argyrodite` | Zhang et al. 2020 | Enhancing ionic conductivity of solid electrolyte by lithium substitution in halogenated Li-Argyrodite | 550 °C 소결 계열에서 명목 x = 0.20의 상온 이온전도도는 무치환 시료의 2.4배였고, x = 0.25부터는 둘째 상이 뚜렷했다. |
| `adeli2021_aliovalent_cation_substitution_mechanical_compression_argyrodite` | Adeli et al. 2021 | Influence of Aliovalent Cation Substitution and Mechanical Compression on Li-Ion Conductivity and Diffusivity in Argyrodite Solid Electrolytes | Ca 단독 치환으로 상온 전도도가 3.12에서 5.18 mS/cm로 올랐고, 최고값 10.2 mS/cm는 Cl까지 늘린 두 상의 펠릿에서 나왔다. |
| `taklu2021_cucl_dualdoping_air_stability_argyrodite` | Taklu et al. 2021 | Dual CuCl doped argyrodite superconductor to boost the interfacial compatibility and air stability for all solid-state lithium metal batteries | Li₆PS₅Cl에 CuCl을 x=0.1만큼 넣으면 전도도 4.34 mS/cm, CCD 3.0 mA/cm², H₂S 발생 절반을 함께 얻는다. |
| `choi2022_cl_al_codoping_li6ps5cl_argyrodite` | Choi et al. 2022 | Cl- and Al-Doped Argyrodite Solid Electrolyte Li6PS5Cl for All-Solid-State Lithium Batteries with Improved Ionic Conductivity | 25 °C에서 Cl 단독과 Al 단독의 최고 전도도를 모두 넘었다고 보고된 조성은 Li₅.₄Al₀.₁PS₄.₇Cl₁.₃뿐이다. |
| `jiang2022_se_doped_lpscl_high_throughput_dft` | Jiang et al. 2022 | Se-doped Li₆PS₅Cl and Li 5.5 PS 4.5 Cl 1.5 with improved ionic conductivity and interfacial compatibility: a high-throughput DFT study | Se 치환은 계산 전도도를 높이고 Ea를 낮추지만, 양극 계면 반응에너지와 밴드갭은 오히려 나빠진다. |
| `liu2022_cl_crystallization_interface_argyrodite` | Liu et al. 2022 | Revealing the Impact of Cl Substitution on the Crystallization Behavior and Interfacial Stability of Superionic Lithium Argyrodites | Li₅.₅PS₄.₅Cl₁.₅를 450 °C에서 어닐하면 4d 무질서가 커지고 전도도가 오르며, Li 금속과의 계면 분해도 느려진다. |
| `jang2023_zno_cosubstitution_argyrodite` | Jang et al. 2023 | Preparation of argyrodite Li6–2xZnxPS5−xOxCl with improved electrochemical performance and air stability for all-solid-state batteries | Li₆PS₅Cl에 ZnO로 Zn과 O를 함께 넣으면 CCD와 H₂S 발생은 개선되지만 이온전도도는 조성에 따라 단조 감소한다. |
| `kang2023_sn_substituted_li6ps5cl_interfacial_atmospheric_stability` | Kang et al. 2023 | Sn-Substituted Argyrodite Li6PS5Cl Solid Electrolyte for Improving Interfacial and Atmospheric Stability | 액상법 Li₆₊ₓP₁₋ₓSnₓS₅Cl에서 Sn이 늘면 σ는 줄지만, x = 0.05는 대칭 셀에서, x = 0.075는 H₂S 발생에서 가장 나았다. |
| `seol2023_ga_substitution_li6ps5cl_moisture_stability` | Seol et al. 2023 | Enhancing the Moisture Stability and Electrochemical Performances of Li6PS5Cl Solid Electrolytes through Ga Substitution | Ga 치환은 Li₆PS₅Cl의 전도도를 낮춘다. 대신 x = 0.05에서 건조 공기, 양극, Li 금속에 대한 안정성이 높아졌다. |
| `hartel2024_transition_metal_substitution_argyrodite_structure_transport` | Hartel et al. 2024 | Investigating the Influence of Transition Metal Substitution in Lithium Argyrodites on Structure, Transport, and Solid-State Battery Performance | Zn은 두 아지로다이트 모두에서 Li의 T5 자리를 차지했고, 이온전도도는 낮아졌으며 기대한 양극 계면층 개선은 확인되지 않았다. |
| `hwang2024_sn_substituted_argyrodite_air_stability_li_metal` | Hwang et al. 2024 | Synergistic Effect of Sn-Substituted Argyrodite Solid Electrolyte with Enhanced Air Stability and Li Metal Compatibility for All-Solid-State Li Metal Batteries | Sn 치환 Li₆₊ₓP₁₋ₓSnₓS₅Cl은 x = 0.1에서 전도도, 수분, Li 금속 성능이 가장 좋았다. 다만 그 조성에는 Li₄SnS₄가 표시돼 있다. |
| `lee2024_multicomponent_argyrodite_mixed_oxidation_mtp` | Lee et al. 2024 | Design of multicomponent argyrodite based on a mixed oxidation state as promising solid-state electrolyte using moment tensor potentials | Li₆PS₅I의 P 자리를 4가와 6가 양이온으로 함께 치환한 조합이 84개 구조 중 가장 높은 계산 전도도를 보였다. |
| `li2024_inf3_argyrodite_ultrathin_film` | Li 2024 | A Versatile InF₃ Substituted Argyrodite Sulfide Electrolyte Toward Ultrathin Films for All-Solid-State Lithium Batteries | InF₃ 공도핑은 σ를 크게 잃지 않고 Li 금속·대기·유기용매 내성을 높였지만, In과 F가 맡는 역할은 축마다 다르다. |
| `liu2024_pband_center_sbo_dual_interface` | Liu et al. 2024 | Regulating p‐Band Center of Sulfur in Li‐Argyrodite to Stabilize Dual Solid–Solid Interface for Robust All‐Solid‐State Lithium–Sulfur Battery | Sb와 O를 넣은 Li₆PS₅Cl은 리튬 금속 쪽에 보호층을 만들고 황 양극 쪽에서는 전해질 산화를 줄였다. |
| `ma2024_sb_doping_lpsc_conductivity` | Ma et al. 2024 | High performance P-based argyrodite sulfide electrolytes enabled by Sb-based argyrodite doping for all-solid-state lithium metal batteries | Sn⁴⁺·Sb⁵⁺·I⁻를 함께 넣은 LPSC-0.05는 5.2×10⁻³ S/cm 전도도를 냈고, 공기노출 뒤에도 셀이 돌았다. |
| `toan2024_ac_conductivity_mechanochemical_li6ps5cl_multivalent` | Toan et al. 2024 | AC conductivity study of mechanochemically synthesized solid electrolytes of Li 6− a M a / n n PS₅Cl (M = Ca, Mg, Ba, Zn, Al, Y) | 열처리 없는 볼밀로 다가 양이온을 넣은 Li₆PS₅Cl에서 Al 0.02의 σ_DC가 가장 높았지만 격자 편입 근거는 약하다. |
| `cho2025_multicompositional_argyrodite_experimental_active_learning` | Cho et al. 2025 | Discovering Multi‐Compositional Li‐Argyrodite Solid‐State Electrolytes via Experimental Active Learning | 대리모델 없이 PSO가 고르고 합성과 EIS로 확인하는 고리를 다섯 번 돌려 P-free Ge-Si-Sb argyrodite A1을 찾았다. |
| `jang2025_thioarsenate_argyrodite_mlip_mechanism` | Jang et al. 2025 | Mechanistic insights into superionic thioarsenate argyrodite solid electrolytes via machine learning interatomic potentials | Li₆AsS₅Br의 4a/4d 자리반전은 Li 전도도를 크게 올리지만 Ehull도 올려, 원문은 중간 반전의 설계창을 제안한다. |
| `li2025_cubr2_dualdoping_argyrodite` | Li et al. 2025 | Engineering high-performance argyrodite sulfide electrolytes via metal halide doping for all-solid-state lithium metal batteries | Cu가 P 자리를, Br이 4a/4d 자리를 채우면 σ가 10.3 mS/cm로 오르고 Li 계면과 대기 안정성도 좋아진다 |
| `muy2025_li7ps6_dopant_engineering_conductivity` | Muy et al. 2025 | Optimizing Ionic Conductivity of Lithium in Li₇PS₆ Argyrodite via Dopant Engineering | 결함열역학으로 도펀트를 고르고 DeePMD 지도와 합성으로 Cl은 높게, Mg/Si는 낮게라는 처방을 냈다. |
| `rao2025_iodide_argyrodite` | Rao et al. 2025 | Iodide substituted halide-rich lithium argyrodite solid electrolytes with improved performance for all solid-state batteries | Cl-rich 아지로다이트에 I를 넣으면 E_hull이 낮아지고, I/Cl 등량에서 계산 전도도가 23.5 mS/cm로 가장 높다. |
| `yang2025_lao_dualdoping_argyrodite_lacl3` | Yang et al. 2025 | Lanthanum and oxygen co-doping of lithium argyrodite for enhanced humid air stability and lithium metal compatibility | La₂O₃ 공도핑은 σ를 9.58에서 6.23 mS/cm로 낮추지만 습윤공기 안정성과 CCD를 크게 높인다. |
| `han2026_low_cost_oxysulfide_argyrodite_li2o_li3po4_composite_moisture_ncm811` | Han et al. 2026 | Compositionally Engineered Low‐Cost Sulfide Electrolytes With Enhanced Moisture and Interfacial Stability for Long‐Life All‐Solid‐State Lithium Batteries | Li₂S를 Li₂O로 바꾼 복합 전해질은 원료비가 줄고 습기에 덜 상하며 전지가 오래 돌지만, 전도도는 2.87 mS/cm로 기준 시료의 3분의 1 아래다. |
| `park2026_oxygen_induced_li_intercage_conduction` | Park et al. 2026 | Oxygen-induced lithium inter-cage conduction for enhanced performance in all-solid-state batteries | Li₆PS₅Cl에 Li₂SO₄로 O를 넣으면 σ는 조금만 줄고 NCM811 계면 열화가 줄지만, inter-cage 전도 활성화 기전은 근거가 약하다. |
| `shanbhag2026_zn_incorporation_li6ps5x_argyrodite` | Shanbhag et al. 2026 | Effect of Zinc Incorporation on the Structure, Conductivity and (Electro)chemical Stability of Li6–2 x Zn x PS5X (X = Br, Cl, I) Argyrodite Solid Electrolytes | Br계 계산에서는 Zn이 Li의 길을 막지만, x = 0.1에서는 Br과 황의 자리 섞임이 늘어나 Li가 더 멀리 이동했다. |
| `shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite` | Shi et al. 2026 | Function‐Decoupled Dual‐Anion Doping via Site‐Preferential Regulation Enables High‐Performance Lithium Argyrodite Electrolytes | 산소와 셀레늄을 함께 치환한 Li₆PS₅Cl은 실온 이온 전도도를 무도핑 수준으로 유지하면서 습한 공기에서 황화수소를 덜 방출했다. |
| `warren2026_liquid_phase_thiophosphate_lpscl_synthesis` | Warren et al. 2026 | Stable liquid-phase thiophosphate enables rapid reaction time for Li₆PS₅Cl sulfide electrolytes | 2:1 Li₂S–P₄S₁₀ 아세토니트릴 용액은 보관 가능한 전구체가 되고, 수 초 혼합과 550 °C 소결로 Li₆PS₅Cl을 낸다. |
| `wu2026_ta_argyrodite_selfpassivating` | Wu et al. 2026 | High‐Conductivity Argyrodite Electrolyte with Self‐Passivating Stability for Single‐Electrolyte All‐Solid‐State Lithium Batteries | Cl/Br 혼합과 Ta⁵⁺ 치환으로 σ 12 mS/cm를 얻었고, Ta 계면 산물이 실용 창을 0.1 – 4.3 V로 넓혔다. |
| `xu2026_ndo_codoping_argyrodite` | Xu et al. 2026 | High-air-stability lithium superionic conductor with excellent Li-metal compatibility for superior all-solid-state Li batteries | Li₅.₃PS₄.₃Cl₁.₇에 Nd–O를 x=0.025만큼 넣으면 전도도, CCD, 공기 안정성이 함께 오르지만 Nd 자리는 추정에 머문다. |
| `xu2026_offstoich_composite_lpsc_highvoltage` | Xu et al. 2026 | Locally off-stoichiometric composite-phase reconstruction of argyrodite sulfide electrolytes for high-voltage all-solid-state lithium batteries | Li₅.₅PS₄.₅Cl₁.₅ 명목 조성을 480 °C로 구우면 argyrodite 기지, P₂S₆⁴⁻ 2차상, LiCl의 다상이 되고 NCM811 셀 성능이 오른다. |
