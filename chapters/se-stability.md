# 전기화학 · 화학 안정성

전해질 · 계면 · 장 `se-stability` · 논문 21편 · 읽기 카드 21편

> 전기화학 창과 분해 반응, 열 · 수분 · 공기 안정성.

## 장 서문 — 황화물 전해질의 겉보기 안정은 계면이 만든다

*읽기 카드 20편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

계산들은 황화물 고체전해질의 열역학 창이 좁고, 이 전해질이 Li 금속, 고전압, 수분과 만나면 분해된다고 본다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

실험에서 보이는 더 넓은 창과 긴 수명은 네 가지 설명으로 갈린다. 분해층 부동태화, 골격을 유지한 (탈)리튬화, 기계 구속, 전자를 막는 코팅이다. 어느 설명이 지배하는지는 장벽 계산과 직접 측정이 없어 아직 정해지지 않았다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`); Qian et al. 2026 (`qian2026_decanoate_coating_lpscl_moisture_interface`)]

수분과 건조 기체 열화에서는 Cl이 많은 아지로다이트가 더 빨리 무너진다는 실험이 나왔다. 검토 측은 이를 설명하는 DFT 기전이 관측을 받치지 못한다고 본다. [근거: He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`)]

### 창을 어떻게 정의하나

직접 분해를 가정한 열역학 계산은 황화물 전해질의 창을 좁게 본다. Zhu et al. 2015는 grand potential 상도로 Li₆PS₅Cl의 창을 1.71–2.01 V로 계산했다. Schwietert et al. 2021은 같은 정의의 분해 창을 1.72–2.01 V로 다시 얻었다. Richards et al. 2016은 thiophosphate의 예측 안정창을 2–2.5 V로 적었다. 검토 측은 Richards et al. 2016의 Li₆PS₅Cl 창이 Zhu et al. 2015와 양 끝 모두 ~0.3 V 어긋난다고 보고, 전압은 hull 세대를 따라 움직이며 산물의 큰 화학만 유지된다고 판단한다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`)]

Schwietert 연구진은 분해보다 먼저 골격을 유지한 (탈)리튬화가 일어난다고 보고, 이 경로로 더 넓은 창을 제시했다. Schwietert et al. 2020은 중간상 생성 전압이 만드는 1.16 V 창이 dC/dV 실측 1.25 V와 맞는다고 적었다. Schwietert et al. 2021은 Li₆PS₅Cl의 고유 창을 1.11–2.19 V로 계산했고, 대부분의 계에서 고유 창이 분해 창보다 넓었다. LLTO와 LATP에서는 반대로 고유 창이 더 좁았다. 검토 측은 두 논문 모두 직접 분해가 운동학적으로 억제된다는 가정에 장벽 계산이 없다고 본다. [근거: Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

### 겉보기 창을 넓히는 것

분해가 스스로 멈추는지는 분해산물이 전자를 통하는지에 달렸다는 설명이 먼저 나왔다. Zhu et al. 2015는 산물이 Li₂S, Li₃P, LiCl 같은 Li 이원 화합물이면 분해가 멈추고, Li–Ge 합금이나 환원된 티타네이트처럼 전자를 통하면 분해가 벌크로 이어진다고 적었다. Richards et al. 2016도 Li₃PS₄가 Li 금속과 반응해 Li₂S와 Li₃P 층을 만들고, 이온전도체인 Li₃P가 분해를 멈추면서 전도를 유지한다고 적었다. 두 논문 모두 산물의 전자절연성은 정성적으로 판정했다. Mistry et al. 2026은 분해물이 액체에 녹아 빠지면 반응이 이어진다고 해석했고, 에테르 전해액에서 계면 저항이 ∼25 Ω cm²에서 ∼2000 Ω cm²로 커졌다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Mistry et al. 2026 (`mistry2026_slei_argyrodite_ionic_liquid_quasi_solid_lis`)]

구속 앙상블 계산은 분해 부피 팽창에 드는 기계 에너지가 분해를 억제해 창을 넓힌다고 본다. Fitzhugh et al. 2021은 계면상이 더 분해하지 않는 임계 유효 탄성률 K_crit를 정의하고, 대리모형으로 K_crit가 낮은 코팅 조성을 제안했다. Gil-González et al. 2022는 LPSCl1.5의 창이 무구속 1.70–2.40 V에서 K_eff=20 GPa의 0.80–4.30 V로 넓어진다고 적었다. 원문은 분해 interphase의 전자저항이 조성과 무관하다는 근거로 창을 정하는 것이 전자 절연이 아니라 기계 구속이라고 결론지었고, 이 점에서 Zhu et al. 2015의 부동태화 설명과 갈린다. 검토 측은 Fitzhugh et al. 2021의 설계값이 직접 계산으로 확인되지 않았고 측정된 프리피크가 모형과 반대 방향으로 움직였다고 본다. [근거: Fitzhugh et al. 2021 (`fitzhugh2021_sei_design_constrained_ensemble`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`)]

### 산화와 양극 계면

산화 쪽 불안정이 황 음이온에서 시작한다는 데 계산과 실험이 모인다. Richards et al. 2016은 전해질의 산화 한계를 음이온이 지배하고, thiophosphate가 산화물 양극과 섞이면 인산염과 전이금속 황화물이 생긴다고 적었다. Banik et al. 2022는 Si·Ge 치환과 I 치환에서도 VBM 위치와 실효 산화 onset이 비슷했고, VBM을 비결합 S 3p 상태가 지배한다고 보였다. Wang et al. 2026은 황화물 전해질과의 화학 반응에너지를 인산염·황화물 양극에서 0.00 ~ −261 meV/atom, 산화물 양극에서 −175 ~ −963 meV/atom으로 계산했다. 검토 측은 Wang et al. 2026의 결과가 색으로만 제시되어 값이 아니라 산물 목록과 순위만 가져다 쓸 수 있다고 본다. [근거: Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Banik et al. 2022 (`banik2022_substitutions_oxidative_stability_argyrodite`); Wang et al. 2026 (`wang2026_interface_stability_kinetics_sulfide_assb`)]

코팅은 산화 개시 전위를 옮기지 않고 전자 전달을 막아 분해를 줄인다. Deng et al. 2026의 poly(sulfate) 층은 전자전도도를 5.69×10⁻⁹에서 7.84×10⁻¹⁰ S/cm로 낮췄지만, 검토 측은 LSV 개시전위가 개질 전후 거의 같다고 본다. Qian et al. 2026도 데칸산 코팅의 산화 안정성 개선을 창 확대가 아니라 전자 전달 차단으로 돌렸다. Sundar et al. 2025는 산화물 코팅의 성능을 분해산물의 이온·전자 전도도가 가장 잘 예측한다고 보았고, MgO 코팅의 전자전도도 비를 0.11로 적었다. 검토 측은 Deng et al. 2026의 장기 수명이 낮은 양극 로딩과 높은 스택압에서 나왔다고 본다. [근거: Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`); Qian et al. 2026 (`qian2026_decanoate_coating_lpscl_moisture_interface`); Sundar et al. 2025 (`sundar2025_oxide_coating_screening_lpscl`)]

### 수분과 공기 열화

계산들은 수분 열화의 출발점을 P–O 결합 형성과 PS₄의 S 상태에서 찾는다. Zhu · Mo 2020은 Li₃PS₄가 Li₃PO₄를 만들며 −0.608 eV로 자발 분해하는 반면, Li₂S는 기준 조건에서 +0.225 eV/H₂O로 버틴다고 계산했다. 같은 논문은 Li–M–S 조성 가운데 수분과 0 V 환원에 함께 안정한 조성이 없다고 적었다. Hyun et al. 2025는 Li₆PS₅Cl(001) 표면에서 H₂O 해리가 율속 단계이고 ΔG_L이 0.534 eV라고 계산했으며, PS₄의 S가 가진 비결합 3p를 원인으로 지목했다. Kim et al. 2026은 S를 O로 바꾸는 첫 치환이 자유 S(4d)가 아니라 PS₄의 S(16e)에서 일어나며 16e가 0.380 eV/O 더 유리하다고 보였다. [근거: Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`)]

Cl 함량이 높은 아지로다이트가 수분과 건조 기체에 더 약하다는 실험이 두 편 나왔다. He, Zhang, Yue et al. 2026은 1000 ppm H₂O에서 30 min 뒤 아지로다이트 잔존 투영 면적이 Cl1.5에서 20.8–31.3 %, Cl1.0에서 63.2–75 %라고 적었다. Zhang et al. 2026은 O₂ 1 h 뒤 σ 유지율이 Li₅.₄PS₄.₄Cl₁.₆에서 49.4 %, Li₆PS₅Cl에서 76.1 %라고 적었다. 두 논문은 기전을 다르게 댔다. He, Zhang, Yue et al. 2026은 표면 반응이 Cl을 바깥으로 끌어내 남은 공공이 격자를 무너뜨린다고 보았고, Zhang et al. 2026은 PS₃Cl 단위의 약한 P–Cl 결합을 원인으로 들었으나, 검토 측은 두 논문의 DFT 근거가 모두 관측을 받치지 못한다고 본다. [근거: He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`)]

### 열 안정과 열폭주

물질 단독의 열안정성은 Li₆PS₅Cl이 비교한 황화물 가운데 가장 높다. Wang et al. 2022는 밀봉 석영관 가열에서 Li₇P₃S₁₁이 ~300 °C부터 황을 석출했고, Li₆PS₅Cl은 800 °C까지 불순물 피크가 없었다고 적었다. 원문은 결합에너지 서술자 Th′가 이 서열을 재현한다고 보았다. 검토 측은 Th′의 식에 Li–Cl 항이 없어 Cl을 품은 Li₆PS₅Cl이 가장 안정하다는 실측을 설명하지 못한다고 본다. [근거: Wang et al. 2022 (`wang2022_sulfide_thermal_stability_th_descriptor`)]

셀 수준의 열폭주는 충전 중 생긴 계면 분해물에서 시작된다. Wu et al. 2026은 4.5 V까지 충전한 셀의 자기발열이 163.0 ± 8.5 °C에서 검출되며, 첫 발열이 계면 분해물과 양극 격자산소의 반응이라고 해석했다. 양극 안 전해질을 Li₄GeS₄로 바꾸자 첫 발열량은 381.8 ± 16.4 J g⁻¹에서 99.9 ± 9.3 J g⁻¹로 줄었지만 셀은 여전히 열폭주했다. Ling et al. 2026의 FG 중간층과 CuO₁₋ₓ도 ARC 런어웨이 개시는 늦췄지만 최고 온도는 바꾸지 못했다. 두 논문에서 계면 처방은 열폭주를 늦췄을 뿐 없애지 못했다. [근거: Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`); Ling et al. 2026 (`ling2026_dual_thermal_stabilization_fg_cuox`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₆PS₅Cl 열역학 창, MP-2015 hull | 1.71–2.01 V | Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) |
| Li₆PS₅Cl 고유 창, (탈)리튬화 전압 | 1.11–2.19 V | Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`) |
| LPSC-C 전극 실용 창, dC/dV | 1.25 V | Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`) |
| LPSCl1.5 구속 창, K_eff 20 GPa | 0.80–4.30 V | Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`) |
| Li₃PS₄ 가수분해 반응에너지 | −0.608 eV | Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`) |
| LPSCl(001) 무도핑 율속 ΔG_L | 0.534 eV | Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`) |
| Cl1.5 수분 30 min 잔존 면적 | 20.8–31.3 % | He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`) |
| 만충 LPSC 복합양극 첫 발열량 | 381.8 ± 16.4 J g⁻¹ | Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) |

### 아직 열린 문제

- 골격을 유지한 (탈)리튬화가 직접 분해보다 먼저 일어난다는 주장에는 장벽 계산이 없다. 검토 측은 Schwietert et al. 2020과 Schwietert et al. 2021 모두 NEB나 전이상태 계산이 없다고 보고, 실측 1.25 V가 동역학 창일 수 있다고 본다. [근거: Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]
- 겉보기 창을 정하는 것이 분해층의 전자절연인지 기계 구속인지는 카드 사이에서 갈린다. Zhu et al. 2015는 부동태화를, Gil-González et al. 2022는 구속을 지목했다. 검토 측 판단으로 Fitzhugh et al. 2021의 측정 프리피크는 모형과 반대 방향으로 움직였다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); Fitzhugh et al. 2021 (`fitzhugh2021_sei_design_constrained_ensemble`)]
- 수분 열화가 어느 S에서 시작하고 왜 Cl 함량에 따라 빨라지는지는 계산으로 정해지지 않았다. Kim et al. 2026은 PS₄의 S(16e)를 첫 자리로 보았고, He, Zhang, Yue et al. 2026은 Cl 이동을, Zhang et al. 2026은 P–Cl 결합을 원인으로 댔다. Hyun et al. 2025의 Sb 무효 결론은 실험 보고와 충돌한 채 남아 있다. [근거: Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`); He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`)]
- 방전한 셀이 열폭주하는 경로는 밝혀지지 않았다. Wu et al. 2026은 방전한 셀 안에서 어떤 반응이 폭주로 이어졌는지 밝히지 않았다. 분해물이 실제 전지에서 부동태층으로 남는지도 열려 있다. Mistry et al. 2026의 분해물 용해 해석은 침지한 액체를 분석하지 않아 직접 확인되지 않았다. [근거: Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`); Mistry et al. 2026 (`mistry2026_slei_argyrodite_ionic_liquid_quasi_solid_lis`)]

### 먼저 읽을 논문

1. Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) — grand potential로 창을 정의하고 부동태화로 겉보기 창을 설명한 출발점이라 다른 논문이 모두 이 값과 논리를 기준으로 삼는다.
2. Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`) — 분해 창과 고유 창을 한 틀에서 12종에 계산해 창 정의의 갈림을 한 번에 보여 준다.
3. Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`) — 혼합 분율 최소화로 양극, Li 금속과의 계면 반응을 다뤄 산화와 양극 계면 논의의 기반이 된다.
4. Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`) — grand potential 장치를 수분 축으로 돌려 황화물의 수분과 환원 안정성이 함께 성립하지 않음을 보인다.
5. Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) — 충전 중 생긴 계면 분해물이 열폭주의 첫 발열을 이끈다는 실험으로 전기화학 안정성과 열 안정성을 잇는다.

## 이 장의 논문 (21편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` | Jain et al. 2011 | Formation enthalpies by mixing GGA and GGA + U calculations | 이원 산화물의 실험 생성엔탈피로 금속과 산화물의 에너지 기준을 맞추면 서로 다른 계산법의 결과를 한 상도에 쓸 수 있다. |
| `zhu2015_esw_grand_potential_origin` | Zhu et al. 2015 | Origin of Outstanding Stability in the Lithium Solid Electrolyte Materials: Insights from Thermodynamic Analyses Based on First-Principles Calculations | 대부분의 고체전해질은 열역학적으로 Li 금속과 고전압에 불안정하고, 실험의 넓은 창은 분해 과전압과 전자절연 분해층의 부동태화 덕분이다. |
| `richards2016_interface_stability_pseudobinary` | Richards et al. 2016 | Interface Stability in Solid-State Batteries | 혼합 분율을 최소화한 열역학으로 보면 thiophosphate는 산화물 양극과 크게 반응하고, Li 금속과는 자가 passivation으로 버틴다. |
| `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` | Wu et al. 2018 | Advanced sulfide solid electrolyte by core-shell structural design | 소성 온도를 바꿔도 산화 시작 전압은 비슷했지만, 규소가 풍부한 셸을 가진 시료에서는 고전압 분해 전류의 적분값이 수백 배 작았다. |
| `schwietert2020_redox_activity_vs_electrochemical_stability` | Schwietert et al. 2020 | Clarifying the relationship between redox activity and electrochemical stability in solid electrolytes | Li₆PS₅Cl은 골격을 유지한 (탈)리튬화로 먼저 산화·환원되고, 그 전압이 만드는 1.16 V 창이 실측 1.25 V와 맞는다. |
| `zhu2020_air_stable_se_design_principles` | Zhu · Mo 2020 | Materials Design Principles for Air‐Stable Lithium/Sodium Solid Electrolytes | Li₃PO₄ 형성 구동력이 thiophosphate 수분 민감성의 근원이고, Li 황화물 중 수분과 환원에 함께 안정한 조성은 없다. |
| `schwietert2021_intrinsic_vs_decomposition_window_sse` | Schwietert et al. 2021 | First-Principles Prediction of the Electrochemical Stability and Reaction Mechanisms of Solid-State Electrolytes | 대부분의 고체전해질에서 골격을 유지한 채 Li를 넣고 빼는 고유 창이 분해 창보다 넓고, hull 모양이 상분리와 고용체를 가른다. |
| `banik2022_substitutions_oxidative_stability_argyrodite` | Banik et al. 2022 | Can substitutions affect the oxidative stability of lithium argyrodite solid electrolytes? | P를 Si/Ge로, Cl을 I로 바꾸는 치환은 VBM을 황 상태가 차지하는 구조를 바꾸지 못해 아지로다이트의 산화 안정성을 거의 바꾸지 못한다. |
| `gilgonzalez2022_synergistic_cl_constricted_esw` | Gil-González et al. 2022 | Synergistic effects of chlorine substitution in sulfide electrolyte solid state batteries | Cl 분해산물의 큰 반응 변형이 구속 아래 분해를 억제해 창을 넓히고, 덴드라이트 억제에는 적당히 불안정한 LPSCl1.0이 낫다. |
| `wang2022_sulfide_thermal_stability_th_descriptor` | Wang et al. 2022 | Improving thermal stability of sulfide solid electrolytes: An intrinsic theoretical paradigm | 밀봉 석영관 황 석출 관찰로 Li₆PS₅Cl이 가장 안정함을 보였고, 조성 가중 결합에너지 서술자 Th′가 그 서열을 재현했다. |
| `hyun_han_argyrodite_moisture_degradation_design_principles` | Hyun et al. 2025 | Elucidation of degradation mechanism of a Li-argyrodite solid electrolyte against moisture and proposal of design principles for robust stability | LPSCl(001)의 H₂S 생성은 H₂O 해리가 律速하고, S 비결합 3p를 지우는 V·Mo·W나 S–S를 만드는 Bi가 이 단계를 억제한다. |
| `sundar2025_oxide_coating_screening_lpscl` | Sundar et al. 2025 | Computationally‐Guided Development of Sulfide Solid Electrolyte Powder Coatings for Enhanced Stability and Performance of Solid‐State Batteries | LPSCl 산화물 코팅의 성능은 분해산물의 이온·전자 전도도로 가장 잘 예측되며, MgO가 여러 면에서 가장 좋았다. |
| `deng2026_polysulfate_layer_moisture_oxidation_lpsc` | Deng et al. 2026 | A Surface Non‐Destructive Modification Strategy Addressing Moisture and Oxidation Instabilities of Sulfide Solid‐State Electrolytes | LPSC 표면 S²⁻로 DTD를 개환중합해 얇은 poly(sulfate) 층을 입히면 이온전도도는 거의 유지되고 수분·산화 열화가 준다. |
| `he2026_cryo4dstem_chloride_migration_moisture_argyrodite` | He, Zhang, Yue et al. 2026 | Visualizing surface-reaction-driven chloride migration and cascading failure in sulfide solid electrolytes | 수분 노출에서 Cl1.5는 Cl이 표면으로 빠져나가고 Cl 결핍 내부가 비정질화되어 Cl1.0보다 빨리 열화한다고 원문은 보고한다. |
| `kim2026_moisture_surface_degradation_lpscl_dryroom` | Kim et al. 2026 | Moisture-induced surface degradation mechanism of argyrodite Li6PS5Cl under dry-room conditions | dry-room 수분은 PS₄의 S부터 O로 치환해 3층 깊이의 O-농화층을 만들고, 이 층이 부동태화에 실패해 열화가 이어진다. |
| `ling2026_dual_thermal_stabilization_fg_cuox` | Ling et al. 2026 | Dual Thermal Stabilization Toward Highly Safe and Durable All‐Solid‐State Lithium Metal Batteries Based on Sulfide Electrolytes | FG 중간층은 열을 옆으로 빼고 덴드라이트를 꺾으며, CuO₁₋ₓ는 방출 산소를 잡아 열폭주 개시를 늦추지만 최고 온도는 그대로다. |
| `mistry2026_slei_argyrodite_ionic_liquid_quasi_solid_lis` | Mistry et al. 2026 | Solid–liquid electrolyte interphases in quasi-solid-state lithium–sulfur batteries with argyrodite-type solid electrolyte separators | 250 h 동안 황화물 분리막의 계면 저항은 에테르 전해액에서 계속 커졌지만 이온성 액체 전해액에서는 150–220 Ω cm²에 머물렀다. |
| `qian2026_decanoate_coating_lpscl_moisture_interface` | Qian et al. 2026 | Enabling Moisture and Interfacial Stability in Sulfide Solid Electrolytes via a Processable Organic Coating Strategy for High‐Voltage All‐Solid‐State Batteries | 데칸산 25 nm 코팅 하나가 LPSCl의 수분 열화, 양극 쪽 산화, Li 금속 계면 불안정을 함께 줄인다. |
| `wang2026_interface_stability_kinetics_sulfide_assb` | Wang et al. 2026 | Interface Stability and Kinetics of Sulfide Electrolytes in all‐Solid‐State Batteries | 황화물 SE는 인산염·황화물 양극, 황화물 중간층과 가장 안정하고, a-Li_xSi/Li₆PS₅Cl 계면 구역은 벌크보다 Li 이동 장벽이 낮다. |
| `wu2026_sulfide_assb_dual_stage_thermal_runaway` | Wu et al. 2026 | Electrochemical initiation and chemical reaction cascades in dual-stage thermal runaway in sulfide-based all-solid-state batteries | 가열하면 충전 중 생긴 계면 분해물이 양극의 격자산소와 먼저 반응하고, 뒤이어 벌크 전해질과 양극이 고체 상태로 반응해 더 큰 열을 낸다. |
| `zhang2026_odoping_argyrodite_o2_co2_dry_air` | Zhang et al. 2026 | Argyrodite Sulfide Electrolytes with Dry Atmospheric Stability for All‐Solid‐State Lithium Batteries | Li₅.₄PS₄.₄Cl₁.₆는 건조 O₂·CO₂에 Li₆PS₅Cl보다 약하고, S를 O로 바꾼 조성이 이를 상당히 되돌린다. |
