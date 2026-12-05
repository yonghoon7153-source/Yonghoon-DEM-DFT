# 다른 전해질 계열

전해질 · 계면 · 장 `se-family` · 논문 20편 · 읽기 카드 20편

> 할라이드, 가넷 산화물, LGPS 계, 안티페로브스카이트, Na 계.

## 장 서문 — 전도도와 안정성은 계열마다 다른 변수가 정한다

*읽기 카드 20편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-05*

할라이드, 가넷 산화물, LGPS 계, 안티페로브스카이트, Na 계 전해질에서 무엇이 이온 전도를 정하는지 묻는다. 또 그 전도를 유지한 채 전극 앞에서 버틸 수 있는지를 묻는다. [근거: Ong et al. 2013 (`ong2013_lgps_family_substitution`); Schlem et al. 2020 (`schlem2020_li3mcl6_cation_site_disorder`); Kim et al. 2025 (`kim2025_li3ycl6_new_crystal_structure`); Lin Li, …, Siwu Li\*, Chuang Yu\* 2026 (`li2026_na_sulfide_halide_interface_review`); Zeng et al. 2026 (`zeng2026_ga_llzto_site_specific_substitution`); Ziemke et al. 2026 (`ziemke2026_li3ocl_substitutional_defects`)]

전도도의 변수로는 음이온 골격, 확산 차원성, 양이온 자리무질서, 도펀트 자리가 드러났다. 다만 대표 수치 다수는 total σ나 고온 AIMD 외삽값이라 조건을 붙여야 한다. [근거: Ong et al. 2013 (`ong2013_lgps_family_substitution`); Kim et al. 2025 (`kim2025_li3ycl6_new_crystal_structure`); Schlem et al. 2020 (`schlem2020_li3mcl6_cation_site_disorder`); Zeng et al. 2026 (`zeng2026_ga_llzto_site_specific_substitution`); Kamaya et al. 2011 (`kamaya2011_lgps_lithium_superionic_conductor`); Kato et al. 2016 (`kato2016_high_power_assb_lsipscl_superionic`)]

안정성 쪽에서는 측정으로 본 겉보기 창과 열역학 창이 갈린다. 한 전해질로 양극과 음극을 다 감당하지 못해 역할을 나누는 셀 설계가 여러 계열에서 쓰였다. [근거: Kamaya et al. 2011 (`kamaya2011_lgps_lithium_superionic_conductor`); Lin Li, …, Siwu Li\*, Chuang Yu\* 2026 (`li2026_na_sulfide_halide_interface_review`); Hong et al. 2025 (`hong2025_assb_extreme_cold`); Kato et al. 2016 (`kato2016_high_power_assb_lsipscl_superionic`); Anderson et al. 2024 (`anderson2024_llzo_comprehensive_dopant_screening`)]

### 무엇이 전도도를 정하나

전도도를 가르는 변수로 카드들은 음이온 골격, 골격의 연결 방식, 양이온 자리무질서를 꼽는다. Ong et al. 2013의 AIMD에서 LGPS 골격의 양이온을 Ge, Si, Sn으로 바꾼 σ는 오차 안에서 같았고, 음이온을 O로 바꾸면 σ가 0.03 mS/cm로 떨어졌다. Kim et al. 2025는 Li₃YCl₆ 조성을 고정한 AIMD에서 골격 사이의 σ 차이를 Li 확산 차원성으로 설명했고, 2D 확산의 hcp_4가 가장 높았다. Huang et al. 2022는 고립 edge-sharing 이량체 골격의 n-Li₂SiS₃가 298 K에서 2.4 mS/cm를 낸다고 보고했다. Schlem et al. 2020은 볼밀로 Li₃ErCl₆의 M2–M3 자리무질서를 키울수록 σ가 오르고 Ea가 내린다고 보였다. [근거: Ong et al. 2013 (`ong2013_lgps_family_substitution`); Kim et al. 2025 (`kim2025_li3ycl6_new_crystal_structure`); Huang et al. 2022 (`huang2022_li2sis3_anomalous_conductivity_bvse`); Schlem et al. 2020 (`schlem2020_li3mcl6_cation_site_disorder`)]

계산 σ가 실험 σ와 어긋나는 원인을 두고 카드들이 갈린다. Kim et al. 2025는 hcp_1의 계산 σ 12.6 mS/cm가 실험 0.03–0.5 mS/cm보다 큰 이유를 Li–Y antisite가 1D 채널을 막기 때문이라고 설명했다. Schlem et al. 2020은 XRD Rietveld로 M-on-Li antisite를 배제했고, Kim et al. 2025의 검토 측은 이를 antisite 설명이 약한 근거로 든다. Ong et al. 2013의 검토 측은 Ea 오차 때문에 Si, Ge, Sn의 σ 순위가 의미가 없다고 본다. Ren et al. 2026의 검토 측은 인쇄된 Ea 0.163 eV가 Methods에 없는 500 K 잡음점에서 나왔다고 본다. [근거: Kim et al. 2025 (`kim2025_li3ycl6_new_crystal_structure`); Schlem et al. 2020 (`schlem2020_li3mcl6_cation_site_disorder`); Ong et al. 2013 (`ong2013_lgps_family_substitution`); Ren et al. 2026 (`ren2026_li2zrcl6_low_ion_potential_doping`)]

### 전도도 수치의 조건

LGPS 계의 대표 전도도는 시료 상태를 함께 적어야 같은 양으로 읽힌다. Kamaya et al. 2011의 12 mS cm⁻¹는 진공 가열한 소결 펠렛에서 bulk와 입계를 합친 total σ다. Kato et al. 2016의 LSiPSCl은 가열 펠렛에서 25.3 mS cm⁻¹, 압분 상태로 14.0 mS cm⁻¹였다. 검토 측은 이 시료가 LGPS형과 아지로다이트가 섞인 2상이며 본문이 이를 말하지 않는다고 본다. [근거: Kamaya et al. 2011 (`kamaya2011_lgps_lithium_superionic_conductor`); Kato et al. 2016 (`kato2016_high_power_assb_lsipscl_superionic`)]

다른 계열에서도 bulk와 입계를 나누지 못한 값이 대부분이다. Zhou et al. 2026의 13.24 mS/cm는 30 °C 데이터점의 열간가압 total σ이고, 검토 측은 pristine LGPS 열간가압 대조군이 없다고 지적한다. Schlem et al. 2020, Huang et al. 2022, Anderson et al. 2024의 σ도 total 값이다. Hong et al. 2025는 비정질 전해질 펠렛의 총저항에서 25 °C 5.91 mS cm⁻¹와 −60 °C 0.07 mS cm⁻¹를 구했고, 측정점들이 한 직선에 놓인다고 적었다. 검토 측은 결정질 전해질 대조가 없어 비정질 구조의 효과만 가려냈다고 보지는 않는다. [근거: Zhou et al. 2026 (`zhou2026_high_entropy_lgps_multicationic`); Schlem et al. 2020 (`schlem2020_li3mcl6_cation_site_disorder`); Huang et al. 2022 (`huang2022_li2sis3_anomalous_conductivity_bvse`); Anderson et al. 2024 (`anderson2024_llzo_comprehensive_dopant_screening`); Hong et al. 2025 (`hong2025_assb_extreme_cold`)]

### 겉보기 창과 열역학 창

같은 '창'이라는 말이 측정 방식에 따라 다른 양을 가리킨다. Kamaya et al. 2011은 Li/LGPS/Au 셀 CV에서 −0.5–5 V에 분해 전류가 없다고 적었다. 검토 측은 이를 mA 눈금에서 본 겉보기 창으로 보고, 열역학 창 1.71–2.14 V와 층이 다른 결과라고 본다. Ong et al. 2013은 두 전위의 평형상만 구해 onset 전압을 주지 않았고, Huang et al. 2022와 Zhou et al. 2026의 CV 창은 동역학적 창으로 읽힌다. Kato et al. 2016의 Li₉.₆P₃S₁₂ ∼0 V 안정은 단일 셀의 첫 사이클 쿨롱 효율에서 끌어낸 겉보기 지표다. [근거: Kamaya et al. 2011 (`kamaya2011_lgps_lithium_superionic_conductor`); Ong et al. 2013 (`ong2013_lgps_family_substitution`); Huang et al. 2022 (`huang2022_li2sis3_anomalous_conductivity_bvse`); Zhou et al. 2026 (`zhou2026_high_entropy_lgps_multicationic`); Kato et al. 2016 (`kato2016_high_power_assb_lsipscl_superionic`)]

가넷과 Na 계 카드는 창을 정하는 다른 축을 보탠다. Anderson et al. 2024에서 고전압 한계는 모든 도펀트에서 3.8–3.9 V로 거의 움직이지 않았고, 원문은 분해량 차이를 kinetic 보호로 해석했다. Peng et al. 2023은 LLZO 골격을 유지하며 Li를 빼는 계산 전위를 약 3.2/4.2 V로 냈지만, 검토 측은 이를 실측 셀 산화 전위로 보지 않는다. Li et al. 2026은 Na 황화물이 ≲2.5 V에서 산화되고 할라이드 산화 onset이 ≥3.8 V라고 정리했다. 이 전압은 vs Na⁺/Na 기준이라 Li 계 값과 비교할 수 없다. [근거: Anderson et al. 2024 (`anderson2024_llzo_comprehensive_dopant_screening`); Peng et al. 2023 (`peng2023_ebeam_charging_li_growth`); Lin Li, …, Siwu Li\*, Chuang Yu\* 2026 (`li2026_na_sulfide_halide_interface_review`)]

### 도펀트 자리 고르기

가넷 도펀트의 자리 예측은 같은 조건의 실험 전수 측정으로 대체로 확인됐지만, 계산 셀이 결함 형식을 갖추지 못하면 값을 쓸 수 없다. Miara et al. 2015는 LLZO 세 자리의 PBE 결함에너지로 도펀트 자리 선호를 가렸다. Anderson et al. 2024는 59종 원소를 세 자리에 각각 넣어 같은 조건에서 전수 측정했다. 검토 측 재계산에서 세 자리를 모두 읽을 수 있는 51종 중 49종은 예측 최적 자리의 cubic%가 가장 높았다. Li₃OCl을 다룬 Ziemke et al. 2026은 5원자 셀로 치환을 계산했고, 검토 측은 이를 33.3 % 치환 합금으로 보아 형성에너지와 순위를 인용할 수 없다고 본다. [근거: Miara et al. 2015 (`miara2015_llzo_cation_dopants_cathode_interphases`); Anderson et al. 2024 (`anderson2024_llzo_comprehensive_dopant_screening`); Ziemke et al. 2026 (`ziemke2026_li3ocl_substitutional_defects`)]

자리가 정해져도 물성마다 최선이 갈리고, 같은 도펀트라도 합성 조건이 자리와 고용을 바꾼다. Anderson et al. 2024에서 고전도 Ga, Fe, Al 도핑 시료는 CCD가 0.1–0.2 mA cm⁻²로 낮았고, 원문은 codoping을 제안했다. Ahmed et al. 2026은 Ar 소결이 Co를 LLZTO 입자 안에 녹여 이온전도도를 떨어뜨리고, 공기 소결은 Co를 LiCoO₂로 석출시켜 전자전도도를 올린다고 보고했다. Zeng et al. 2026은 250 °C 기상 교환으로 Ga³⁺를 팔면체 Li 자리에만 넣으면 전도도가 유지되고 Li⁺/H⁺ 교환이 끊긴다고 적었다. 고상반응으로 Ga를 사면체에 넣은 시료는 대기 1주 만에 Li₂CO₃가 나왔다. [근거: Anderson et al. 2024 (`anderson2024_llzo_comprehensive_dopant_screening`); Ahmed et al. 2026 (`ahmed2026_co_substituted_llzto_sintering_atmosphere`); Zeng et al. 2026 (`zeng2026_ga_llzto_site_specific_substitution`)]

### 계면과 역할 분담

한 전해질로 양극과 음극을 다 감당하기 어려워, 전해질을 역할별로 배치하는 설계가 여러 계열에서 쓰였다. Li et al. 2026은 Na 계에서 황화물은 양극에서, 할라이드는 음극에서 분해된다고 보고 기능 분할 구조를 제안했다. 검토 측은 이 리뷰 Table 2의 할라이드 셀 19행 가운데 음극 쪽에 중간층 없이 전해질만 쓴 행이 없다고 세어, 기능 분할을 이미 쓰이던 관행으로 본다. Hong et al. 2025는 양극 쪽에 비정질 전해질, 음극 쪽에 LGPS를 댄 이중층 셀로 −60 °C 챔버에서 첫 방전 51.94 mAh g⁻¹를 냈다. Kato et al. 2016은 전해질을 역할별로 배치했고, Ren et al. 2026은 Li–In 음극 쪽에 Li₆PS₅Cl 버퍼층을 넣었다. [근거: Lin Li, …, Siwu Li\*, Chuang Yu\* 2026 (`li2026_na_sulfide_halide_interface_review`); Hong et al. 2025 (`hong2025_assb_extreme_cold`); Kato et al. 2016 (`kato2016_high_power_assb_lsipscl_superionic`); Ren et al. 2026 (`ren2026_li2zrcl6_low_ion_potential_doping`)]

Li 금속 쪽 수명이 늘었다는 보고는 이어지지만, 원인 해석은 원문과 검토 측이 갈린다. Liu et al. 2026에서 In³⁺ 치환 LSPS의 Li 대칭셀 수명은 132 h에서 1100 h 이상으로 늘었다. 원문은 PBE 밴드갭이 넓어진 전자구조 조절로 설명했지만, 검토 측은 두 모델의 대칭이 다르고 측정 전자 전도도가 따르지 않아 이 인과가 서지 않는다고 본다. Zhou et al. 2026의 전도도와 CCD 상승도 검토 측은 엔트로피보다 Ge 유무와 치밀화로 설명한다. Anderson et al. 2024 원문은 CCD가 저전압 안정성과 상관하고 σ_e와는 상관하지 않는다고 적었지만, 검토 측은 일부 도펀트만 재고 액체 전해질을 적신 측정이라 일반화를 경계한다. [근거: Liu et al. 2026 (`liu2026_in_substituted_li10snp2s12_electronic_structure`); Zhou et al. 2026 (`zhou2026_high_entropy_lgps_multicationic`); Anderson et al. 2024 (`anderson2024_llzo_comprehensive_dopant_screening`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₁₀GeP₂S₁₂ 27 °C 소결 펠렛 total σ | 12 mS cm⁻¹ | Kamaya et al. 2011 (`kamaya2011_lgps_lithium_superionic_conductor`) |
| LGPS 열역학 창(검토 측 인용) | 1.71–2.14 V | Kamaya et al. 2011 (`kamaya2011_lgps_lithium_superionic_conductor`) |
| LSiPSCl 25 °C 2상 가열 펠렛 σ | 25.3 mS cm⁻¹ | Kato et al. 2016 (`kato2016_high_power_assb_lsipscl_superionic`) |
| Li₁₀GeP₂O₁₂ 300 K AIMD 외삽 σ | 0.03 mS/cm | Ong et al. 2013 (`ong2013_lgps_family_substitution`) |
| 볼밀 Li₃ErCl₆ 상온 total σ | 3.1×10⁻⁴ S cm⁻¹ | Schlem et al. 2020 (`schlem2020_li3mcl6_cation_site_disorder`) |
| n-Li₂SiS₃ 298 K 펠릿 σ | 2.4 mS/cm | Huang et al. 2022 (`huang2022_li2sis3_anomalous_conductivity_bvse`) |
| 도핑 LLZO 고전압 한계(59종 전부) | 3.8–3.9 V | Anderson et al. 2024 (`anderson2024_llzo_comprehensive_dopant_screening`) |
| 비정질 전해질 −60 °C 펠렛 σ | 0.07 mS cm⁻¹ | Hong et al. 2025 (`hong2025_assb_extreme_cold`) |

### 아직 열린 문제

- Li₃YCl₆ hcp_1의 계산 σ가 실험보다 큰 이유는 정해지지 않았다. Kim et al. 2025는 Li–Y antisite를 원인으로 들었지만, 검토 측은 1-antisite 총 MSD가 원본보다 낮지 않고 Schlem et al. 2020이 M-on-Li antisite를 기각했다는 점을 든다. hcp_4의 antisite 형성에너지와 상전이 장벽은 계산되지 않았다. [근거: Kim et al. 2025 (`kim2025_li3ycl6_new_crystal_structure`); Schlem et al. 2020 (`schlem2020_li3mcl6_cation_site_disorder`)]
- 할라이드가 음극에서 황화물보다 나쁘다는 대비는 양이온 족에 따라 갈린다. 검토 측은 Li et al. 2026의 Fig. 9d에서 3족과 란타나이드 염화물의 환원한계가 Na₃PS₄보다 낮게 그려져 있다고 본다. Na 계 황화물과 할라이드 이종계면의 직접 증거는 이중층 한 건이고 허용 면적비저항 기준도 없다. [근거: Lin Li, …, Siwu Li\*, Chuang Yu\* 2026 (`li2026_na_sulfide_halide_interface_review`)]
- 가넷과 양극의 반응성은 무엇을 세느냐에 따라 크기가 다르다. Miara et al. 2015는 혼합분만 세어 3 V에서 LLZO|LCO를 −33.37 meV/atom으로 냈고, 검토 측은 자체 분해분을 넣은 Richards 2016이 같은 쌍을 −0.23 eV/atom으로 낸다고 적었다. 원문이 출발점으로 삼은 LLZO|LCO 계면 저항 보고의 엇갈림은 실험 없이 0 K 열역학으로만 다뤄졌다. [근거: Miara et al. 2015 (`miara2015_llzo_cation_dopants_cathode_interphases`)]
- 극한 온도의 계면과 셀 결과는 대조 설계가 비어 있다. Park et al. 2026의 Ta 우위는 W_ad 평균 차가 시간 요동과 같은 크기이고, 조성마다 궤적과 배열이 하나뿐이다. Hong et al. 2025에는 결정질 전해질 대조와 저온 보관 뒤 상온 용량 회복 시험이 없다. [근거: Park et al. 2026 (`park2026_llzo_li13si4_dopant_interface_thermal_battery`); Hong et al. 2025 (`hong2025_assb_extreme_cold`)]

### 먼저 읽을 논문

1. Ong et al. 2013 (`ong2013_lgps_family_substitution`) — 상안정, 전기화학 안정성, 전도도 세 축과 음이온 대 양이온 치환의 구분을 먼저 잡아 준다.
2. Kamaya et al. 2011 (`kamaya2011_lgps_lithium_superionic_conductor`) — LGPS 계의 출발점이며 total σ와 겉보기 창을 열역학 창과 구분하는 검토 측 판단이 이 장 전체의 읽기 기준이 된다.
3. Anderson et al. 2024 (`anderson2024_llzo_comprehensive_dopant_screening`) — 도펀트를 같은 조건에서 전수 측정해 전도도, 창, CCD가 따로 움직이는 것을 보인 실험 대조군이다.
4. Schlem et al. 2020 (`schlem2020_li3mcl6_cation_site_disorder`) — 합성 경로가 자리무질서를 거쳐 할라이드 전도도를 바꾼다는 것을 실험과 정적 DFT로 함께 보인다.
5. Lin Li, …, Siwu Li\*, Chuang Yu\* 2026 (`li2026_na_sulfide_halide_interface_review`) — 황화물과 할라이드가 반대편 전극에서 무너진다는 틀과 기능 분할의 쟁점을 한데 정리한다.

## 이 장의 논문 (20편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `kamaya2011_lgps_lithium_superionic_conductor` | Kamaya et al. 2011 | A lithium superionic conductor | Li₁₀GeP₂S₁₂는 27 °C에서 12 mS cm⁻¹를 내지만, 원문의 '>5 V' 창은 측정 조건에 따른 겉보기 창이다. |
| `ong2013_lgps_family_substitution` | Ong et al. 2013 | Phase stability, electrochemical stability and ionic conductivity of the Li 10±1 MP₂X₁₂ (M = Ge, Si, Sn, Al or P, and X = O, S or Se) family of superionic conductors | LGPS 골격에서 양이온 치환은 안정성과 전도도를 거의 바꾸지 못하고, 음이온 치환이 지배 변수다. |
| `miara2015_llzo_cation_dopants_cathode_interphases` | Miara et al. 2015 | First-Principles Studies on Cation Dopants and Electrolyte\|Cathode Interphases for Lithium Garnets | PBE 결함에너지로 128개 이온종의 LLZO 자리 선호를 가렸고, 3 V 계면 계산에서는 LCO가 가넷과 가장 덜 반응한다고 결론 냈다. |
| `kato2016_high_power_assb_lsipscl_superionic` | Kato et al. 2016 | High-power all-solid-state batteries using sulfide superionic conductors | LSiPSCl의 높은 전도와 LPS의 Li 쪽 안정을 역할별로 써서 전고체 셀이 액체 셀보다 높은 출력을 냈다고 보고했다. |
| `schlem2020_li3mcl6_cation_site_disorder` | Schlem et al. 2020 | Mechanochemical Synthesis: A Tool to Tune Cation Site Disorder and Ionic Transport Properties of Li₃MCl₆ (M = Y, Er) Superionic Conductors | 볼밀로 키운 M2–M3 양이온 자리무질서는 Li₃ErCl₆의 전도도를 올리고 활성화 에너지를 낮춘다. |
| `huang2022_li2sis3_anomalous_conductivity_bvse` | Huang et al. 2022 | Anomalously High Ionic Conductivity of Li₂SiS₃ -Type Conductors | 고립 edge-sharing 이량체로 이뤄진 n-Li₂SiS₃는 부분점유 Li 자리 덕에 298 K에서 2.4 mS/cm를 보인다. |
| `peng2023_ebeam_charging_li_growth` | Peng et al. 2023 | Unraveling Li growth kinetics in solid electrolytes due to electron beam charging | 원문은 전자빔을 받은 가닛 표면이 국소적으로 양전하를 띠면서 모체 격자를 유지한 채 Li를 내놓는다고 해석했다. |
| `anderson2024_llzo_comprehensive_dopant_screening` | Anderson et al. 2024 | Comprehensive Dopant Screening in Li₇La₃Zr₂O₁₂ Garnet Solid Electrolyte | LLZO에 59종을 세 자리씩 넣어 같은 조건으로 재자 입방상과 전도도는 올랐으나 안정성과 CCD는 따로 움직여 원문은 codoping을 제안했다. |
| `hong2025_assb_extreme_cold` | Hong et al. 2025 | All-solid-state batteries designed for operation under extreme cold conditions | 양극 쪽에 비정질 전해질을, 음극 쪽에 황화물 전해질을 댄 펠릿 셀은 −60 °C 챔버에서 낮은 전류로 200 h 넘게 충방전했다. |
| `kim2025_li3ycl6_new_crystal_structure` | Kim et al. 2025 | New crystal structure of Li₃YCl₆ : structural relationship and ionic conductivity for solid‐state electrolytes | Li₃YCl₆ 조성을 고정한 AIMD 비교에서 ccp 골격이 최하위였고, CSP로 찾은 2D 확산 골격 hcp_4가 가장 높은 σ를 냈다. |
| `ahmed2026_co_substituted_llzto_sintering_atmosphere` | Ahmed et al. 2026 | The Impact of Cobalt Substitution on the Electrochemical Properties of Cubic Li 6.6 La₃Zr 1.6 Ta 0.4 O₁₂ Solid Electrolyte for All‐Solid‐State Li‐Ion Batteries | Ar 소결은 Co를 LLZTO 입자 안에 녹여 이온전도를 떨어뜨리고, 공기 소결은 Co를 LiCoO₂로 석출시켜 전자전도를 올린다. |
| `gao2026_sib_electrolyte_ai_review` | Gao et al. 2026 | Accelerating Electrolyte Discovery for Sodium-Ion Battery Through Property-Based Frameworks and Artificial Intelligence | Na-ion 전해질을 물성 다섯 축으로 재배치하고 ML을 핵심 동력으로 놓은 로드맵 리뷰이며, 계산 내용은 모두 인용 연구에서 왔다. |
| `li2026_na_sulfide_halide_interface_review` | Lin Li, …, Siwu Li\*, Chuang Yu\* 2026 | Interfacial Chemistry of Sulfide and Halide Solid Electrolytes in All Solid-State Sodium Batteries: From Single Electrolytes to Functionally Partitioned Architectures | 나트륨 전고체전지에서 황화물은 양극에서, 할라이드는 음극에서 분해되므로 기능을 서로 다른 상에 나눠 배치하자는 리뷰다. |
| `liu2026_in_substituted_li10snp2s12_electronic_structure` | Liu et al. 2026 | Modulating Electronic Structure of Li 10.2 SnP 1.9 In 0.1 S₁₂ Electrolyte via Partial In³⁺ Substitution Enables Long Cycling All‐Solid‐State Batteries | P 자리 일부를 In³⁺로 바꾼 Li₁₀SnP₂S₁₂는 Li 금속 계면 분해가 줄고 Li 대칭셀 수명이 132 h에서 1100 h 이상으로 늘었다. |
| `meng2026_pvdf_li2zrf6_phase_ordering` | Meng et al. 2026 | Phase ordering and interfacial stabilization enabling high-performance PVDF-based solid-state lithium metal batteries | m-Li₂ZrF₆ 2 wt%가 격자정합으로 β-PVDF를 늘리고 셀 수명을 높이지만, 계면 상변환 기전은 증명되지 않았다. |
| `park2026_llzo_li13si4_dopant_interface_thermal_battery` | Park et al. 2026 | Dopant-controlled early-stage stability of LLZO/Li13Si4 interfaces for thermal batteries | 773 K, 8 ps AIMD에서 Ta 도핑 LLZO 계면의 접착 감소가 가장 작았다. 다만 차이는 시간 요동 안에 있어 정성 경향에 그친다. |
| `ren2026_li2zrcl6_low_ion_potential_doping` | Ren et al. 2026 | Regulation of the Lattice dynamics of Li2ZrCl6 solid electrolytes via low-ion-potential element doping for all-solid-state batteries | 저-이온퍼텐셜 희토류 치환이 Li를 늘려 전도도를 올렸다고 보고하지만, 서술자와 계산 근거는 약한 프리프린트다 |
| `zeng2026_ga_llzto_site_specific_substitution` | Zeng et al. 2026 | Unlocking the naturally chemical stable garnet electrolytes via lithium site-specific decoupling substitution | 저온 기상 교환으로 LLZTO의 팔면체 Li 자리만 Ga³⁺로 막으면 Li⁺/H⁺ 교환이 끊기고 전도도는 유지된다. |
| `zhou2026_high_entropy_lgps_multicationic` | Zhou et al. 2026 | A high-entropy multicationic substituted Li10GeP2S12 solid electrolyte enabling stable all-solid-state batteries | 5원소 등몰 치환과 열간가압으로 LGPS의 전도도와 CCD가 올랐지만, 검토 측은 원인을 엔트로피보다 Ge 유무와 치밀화로 본다. |
| `ziemke2026_li3ocl_substitutional_defects` | Ziemke et al. 2026 | Ab initio Study of Substitutional Defects in Li₃OCl Solid Electrolyte for Li-ion Batteries | Li₃OCl의 Li 자리 치환 열 종을 5원자 셀로 계산했으나, 검토 측은 33.3 % 치환과 부호 반전 해석 때문에 결함 값으로 쓸 수 없다고 본다. |
