# 전기화학 · 화학 안정성

전해질 · 계면 · 장 `se-stability` · 논문 22편 · 읽기 카드 22편

> 전기화학 창과 분해 반응, 열 · 수분 · 공기 안정성.

## 장 서문 — 황화물 창은 좁고 실용 안정은 계면이 정한다

*읽기 카드 22편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-24*

Li₆PS₅Cl을 중심으로 황화물 고체전해질이 전압, 수분, 공기, 열에 얼마나 버티는지를 묻는 논문들이다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Wang et al. 2022 (`wang2022_sulfide_thermal_stability_th_descriptor`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

열역학 계산은 창이 좁고 Li 금속과 수분에 불안정하다는 데 모인다. 넓은 겉보기 안정성을 분해층의 전자 차단, 골격을 유지하는 간접 경로, 기계 구속 가운데 무엇으로 설명할지는 갈린다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`)]

코팅과 조성 설계는 산화가 시작되는 전압을 옮기지 못했다. 이들은 분해 전류, 수분 열화, 발열 개시를 줄이거나 늦추는 데까지 와 있다. [근거: Banik et al. 2022 (`banik2022_substitutions_oxidative_stability_argyrodite`); Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`); Qian et al. 2026 (`qian2026_decanoate_coating_lpscl_moisture_interface`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`); Ling et al. 2026 (`ling2026_dual_thermal_stabilization_fg_cuox`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 창은 어떻게 정하나

Li₆PS₅Cl의 열역학 분해 창은 계산한 논문마다 좁게 나온다. Zhu 2015는 MP hull 위 grand potential 상도로 1.71–2.01 V를 얻었다. Schwietert 2021은 같은 정의로 1.72–2.01 V를 다시 얻었고, Richards 2016은 thiophosphate의 예측 안정창을 2–2.5 V로 적었다. 검토 측은 이 값들이 hull 위에 없는 물질의 E_hull을 0으로 둔 규약과 MP hull 세대에 묶여 있다고 본다. 금속별 에너지 보정을 세운 Jain 2011도 조정값이 U와 O₂ 기준 에너지에 딸려 있다고 명시했고 황화물은 시험하지 않았다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Jain et al. 2011 (`jain2011_formation_enthalpies_mixing_gga_ggau_calibration`)]

골격을 유지한 채 Li를 넣고 빼는 전압을 경계로 잡으면 창이 넓어진다. Schwietert 2020은 이 간접 경로의 창 폭을 1.16 V로 계산했고, 원문은 이것이 LPSC-C 전극의 실측 1.25 V와 맞는다고 적었다. Schwietert 2021은 Li₆PS₅Cl의 고유 창을 1.11–2.19 V로 얻었고, 열두 계 가운데 열 계에서 고유 창이 분해 창보다 넓었다. LLTO와 LATP는 반대로 고유 창이 더 좁았다. 검토 측은 두 논문 모두 직접 분해가 억제된다는 장벽을 계산하지 않았다고 본다. [근거: Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

### 창을 넓힐 수 있나

분해 산물이 원래 전해질보다 부피가 크면 기계 구속이 분해를 늦춘다는 설명이 두 편에서 나왔다. Wu 2018은 Li₁₀SiP₂S₁₂ 계산에서 0 V 분해의 부피 증가율을 56.2 %로 얻고, 단위 부피당 구동력이 K_eff와 반응 변형률의 곱을 넘어야 분해가 시작된다는 식을 세웠다. Gil-González 2022는 이 생각을 변형 페널티로 넣어 LPSCl1.5의 창이 무구속 1.70–2.40 V에서 K_eff 20 GPa의 0.80–4.30 V로 넓어진다고 적었다. 검토 측은 Wu 2018의 셸이 팽창을 막는다는 점이 직접 관측되지 않았다고 본다. Gil-González 2022의 창 절대값은 변형 페널티 모델에 의존한다. [근거: Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`)]

치환과 코팅은 산화가 시작되는 전압을 거의 옮기지 못했다. Banik 2022는 P를 Si나 Ge로, Cl을 I로 바꿔도 VBM을 비결합 S 3p가 차지해 산화 onset이 비슷하다고 적었다. Wu 2018의 일곱 시료는 산화 시작 전압이 2.87–3.20 V로 비슷했지만, 450–470 °C 시료의 분해 전류 적분값은 수백 배 작았다. 검토 측은 Deng 2026의 LSV 개시전위가 개질 전후 거의 같다고 보고, 원문은 전자전도도 감소를 산화 억제 기구로 지목했다. Qian 2026도 산화 안정성 개선을 창 확대가 아니라 전자 전달 차단으로 돌렸다. [근거: Banik et al. 2022 (`banik2022_substitutions_oxidative_stability_argyrodite`); Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`); Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`); Qian et al. 2026 (`qian2026_decanoate_coating_lpscl_moisture_interface`)]

### 분해층이 버티는 조건

분해가 멈추는지는 분해 산물이 전자를 막고 Li⁺를 통하느냐로 판정된다. Zhu 2015는 Li₆PS₅Cl이 0 V에서 Li₃P, Li₂S, LiCl로 분해되고 그 E_D가 −0.96 eV/atom이라고 계산했으며, 산물이 Li 이원 화합물이면 분해가 멈추고 전자전도성이면 벌크로 이어진다고 설명했다. Richards 2016은 Li 금속과 반응해 생긴 Li₃P가 Li 이온 전도체여서 분해를 멈추면서 전도를 유지한다고 적었다. Sundar 2025는 코팅 성능을 분해산물 전도도로 가장 잘 예측했고, ZrO₂는 이온전도도가 0.1×로 줄었으며 MgO는 전자전도도 비가 0.11이었다. 검토 측은 Zhu 2015와 Richards 2016의 부동태 판정이 정성적이라고 본다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Sundar et al. 2025 (`sundar2025_oxide_coating_screening_lpscl`)]

양극 쪽 계면에서는 전해질이 무엇과 닿느냐가 반응 크기를 가른다. Richards 2016은 thiophosphate와 산화물 양극의 조합이 가장 불안정하고 인산염과 전이금속 황화물이 생긴다고 적었다. Wang 2026은 인산염·황화물 양극의 반응에너지를 0.00 ~ −261 meV/atom, 산화물 양극을 −175 ~ −963 meV/atom으로 계산했다. 검토 측은 Wang 2026이 값을 색으로만 제시하고 산물의 전자전도성을 판정하지 않았다고 본다. Mistry 2026은 액체 전해액과 닿은 황화물 분리막의 계면 저항이 에테르에서는 계속 커지고 이온성 액체에서는 거의 일정했다고 적었다. [근거: Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Wang et al. 2026 (`wang2026_interface_stability_kinetics_sulfide_assb`); Mistry et al. 2026 (`mistry2026_slei_argyrodite_ionic_liquid_quasi_solid_lis`)]

### 수분과 공기 열화

열역학과 표면 계산은 수분 열화의 출발점으로 PS₄의 황을 지목한다. Zhu·Mo 2020은 Li₃PS₄가 Li₃PO₄를 만드는 반응이 −0.608 eV로 자발적이라 thiophosphate가 수분에 약하다고 설명했다. 같은 계산에서 Li 황화물 가운데 수분과 환원에 함께 안정한 조성은 없었다. Hyun 2025는 LPSCl(001)에서 H₂O 해리가 律速 단계이고 그 ΔG_L이 0.534 eV이며, PS₄의 S가 가진 비결합 3p가 OH와 H를 받는다고 적었다. Kim 2026은 첫 S→O 치환이 자유 S(4d)보다 PS₄의 S(16e)에서 0.380 eV/O 유리하고, dry-room 3일 노출로 이온전도도가 36.1 % 떨어졌다고 보고했다. [근거: Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`)]

Cl을 늘린 아지로다이트는 수분과 건조 O₂에서 Li₆PS₅Cl보다 빨리 상한다. He 2026에서 1000 ppm H₂O 30 min 뒤 아지로다이트로 남은 투영 면적은 Cl1.5가 20.8–31.3 %, Cl1.0이 63.2–75 %였다. Zhang 2026에서 O₂ 1 h 뒤 σ 유지율은 Li₅.₄PS₄.₄Cl₁.₆가 49.4 %, Li₆PS₅Cl이 76.1 %였다. Zhang 2026은 S를 O로 바꾸고 LiCl을 함께 뺀 조성이 이 열화를 상당히 되돌린다고 적었다. 검토 측은 두 편 모두 원문이 제시한 계산 기전이 관측을 받치지 못한다고 본다. [근거: He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`)]

### 열 안정과 열폭주

전해질 단독의 열안정은 Li₆PS₅Cl이 가장 높다. Wang 2022는 밀봉 석영관에서 황 석출을 관찰해 Li₇P₃S₁₁이 ~300 °C부터 분해되고 Li₆PS₅Cl은 800 °C까지 불순물 피크가 없다고 보고했다. 원문은 결합에너지 서술자 Th′가 이 서열을 재현한다고 적었다. 검토 측은 Th′에 Li–Cl 항이 없어 Cl을 품은 Li₆PS₅Cl이 가장 안정한 이유를 설명하지 못한다고 본다. [근거: Wang et al. 2022 (`wang2022_sulfide_thermal_stability_th_descriptor`)]

충전된 전지의 첫 발열은 벌크 전해질이 아니라 충전 중 생긴 계면 분해물에서 시작된다. Wu 2026에서 탈리튬 NCM811과 섞은 새 LPSC의 첫 발열량은 149.2 J/g, 미리 산화한 LPSC는 평균 495.8 ± 47.6 J/g이었다. 양극의 전해질을 Li₄GeS₄로 바꾸자 첫 발열은 줄었지만 셀의 열폭주는 지연되었을 뿐 사라지지 않았다. Ling 2026의 FG 중간층과 CuO₁₋ₓ는 ARC 런어웨이 개시를 174.6에서 196.0 °C로 늦췄지만 최고 온도는 같았다. 두 편의 대책은 모두 개시를 늦출 뿐 발열을 없애지 못했다. [근거: Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`); Ling et al. 2026 (`ling2026_dual_thermal_stabilization_fg_cuox`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₆PS₅Cl 열역학 창 (MP-2015 hull) | 1.71–2.01 V | Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) |
| Li₆PS₅Cl 고유 창 (탈리튬화 전압) | 1.11–2.19 V | Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`) |
| LPSC-C 전극 실용 창 (dC/dV) | 1.25 V | Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`) |
| LPSCl1.5 구속 창 (K_eff 20 GPa) | 0.80–4.30 V | Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`) |
| Li₃PS₄ 가수분해 반응에너지 | −0.608 eV | Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`) |
| LPSCl(001) 무도핑 律速 ΔG_L | 0.534 eV | Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`) |
| Cl-rich 조성 O₂ 1 h 뒤 σ 유지율 | 49.4 % | Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`) |
| 만충 LPSC 복합양극 첫 발열량 | 381.8 ± 16.4 J g⁻¹ | Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) |

### 아직 열린 문제

- 겉보기 창을 넓히는 기구가 무엇인지는 정해지지 않았다. Zhu 2015는 전자절연 분해층의 부동태화와 분해 과전압을 들었다. Schwietert 2020과 2021은 골격을 유지하는 간접 경로를 들었지만, 검토 측은 그 낮은 장벽이 계산되지 않았다고 본다. Gil-González 2022는 분해 계면층의 전자저항이 조성과 무관하게 비슷하다는 결과를 들어 창을 정하는 것이 전자 절연이 아니라 기계 구속이라고 결론지었다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`)]
- Cl을 늘리는 설계의 득실은 축마다 엇갈린다. Gil-González 2022는 구속 아래 창과 AIMD 전도도가 x=1.5에서 가장 좋다고 적었다. He 2026과 Zhang 2026은 Cl-rich 조성이 수분과 건조 O₂에서 더 빨리 상한다고 보고했다. Wang 2022의 Th′는 Li–Cl 항이 없어 Cl의 열안정 효과를 다루지 못한다. [근거: Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`); Wang et al. 2022 (`wang2022_sulfide_thermal_stability_th_descriptor`)]
- 수분 열화의 속도를 정하는 장벽은 아직 계산되지 않았다. Hyun 2025의 ΔG_L은 전이상태 장벽이 아니고, 제안한 도펀트는 하나도 합성되지 않았다. Sb가 무효라는 Hyun 2025의 결론은 실험 보고와 충돌한다. Kim 2026의 3층 정지 결론은 0.139 eV 마진 위에 있다. Zhu·Mo 2020은 열역학만 다뤄 실험 H₂S 발생량과는 방향과 서열만 맞출 수 있다. [근거: Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`); Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`)]
- 코팅의 수분 내성 이득은 시험 조건이 달라 서로 견줄 수 없다. Deng 2026은 13 % RH 4 h, Fadillah 2026은 이슬점 −50 °C 드라이룸 24 h, Qian 2026은 39 % RH에서 2 h 노출 뒤 전도도 유지율을 쟀다. 검토 측은 Deng 2026에 H₂S 측정이 없고 Qian 2026의 수분 자료는 2 h가 최장이라고 본다. [근거: Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`); Fadillah et al. 2026 (`fadillah2026_li_opa_phosphonic_acid_coating_lpsclbr_humidity_li_metal`); Qian et al. 2026 (`qian2026_decanoate_coating_lpscl_moisture_interface`)]

### 먼저 읽을 논문

1. Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) — grand potential 창의 정의와 분해층 부동태화 논리를 세운 논문이라 뒤의 모든 비교가 이 틀을 기준으로 삼는다.
2. Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`) — 전극과 섞이는 반응까지 보는 계면 반응성 틀을 세워 양극 쪽 논문들을 읽는 바탕이 된다.
3. Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`) — 분해 창과 고유 창을 한 틀에서 나란히 계산해 창 수치가 왜 엇갈리는지 정리해 준다.
4. Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`) — 같은 grand potential 장치를 수분 축으로 돌려 가수분해 논문들의 열역학 기준선을 준다.
5. Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) — 충전 중 생긴 계면 분해물이 열폭주의 첫 발열로 이어지는 경로를 보여 전기화학 안정성과 열 안전을 잇는다.

## 이 장의 논문 (22편)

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
| `fadillah2026_li_opa_phosphonic_acid_coating_lpsclbr_humidity_li_metal` | Fadillah et al. 2026 | Molecular Surface Engineering of Sulfide Electrolytes with Enhanced Humidity Tolerance for Robust Lithium Metal All‐Solid‐State Batteries | Li-OPA 2 wt% 코팅은 LPSClBr의 드라이룸 내성과 CCD를 높이지만, 처음 이온 전도도는 낮춘다. |
| `he2026_cryo4dstem_chloride_migration_moisture_argyrodite` | He, Zhang, Yue et al. 2026 | Visualizing surface-reaction-driven chloride migration and cascading failure in sulfide solid electrolytes | 수분 노출에서 Cl1.5는 Cl이 표면으로 빠져나가고 Cl 결핍 내부가 비정질화되어 Cl1.0보다 빨리 열화한다고 원문은 보고한다. |
| `kim2026_moisture_surface_degradation_lpscl_dryroom` | Kim et al. 2026 | Moisture-induced surface degradation mechanism of argyrodite Li6PS5Cl under dry-room conditions | dry-room 수분은 PS₄의 S부터 O로 치환해 3층 깊이의 O-농화층을 만들고, 이 층이 부동태화에 실패해 열화가 이어진다. |
| `ling2026_dual_thermal_stabilization_fg_cuox` | Ling et al. 2026 | Dual Thermal Stabilization Toward Highly Safe and Durable All‐Solid‐State Lithium Metal Batteries Based on Sulfide Electrolytes | FG 중간층은 열을 옆으로 빼고 덴드라이트를 꺾으며, CuO₁₋ₓ는 방출 산소를 잡아 열폭주 개시를 늦추지만 최고 온도는 그대로다. |
| `mistry2026_slei_argyrodite_ionic_liquid_quasi_solid_lis` | Mistry et al. 2026 | Solid–liquid electrolyte interphases in quasi-solid-state lithium–sulfur batteries with argyrodite-type solid electrolyte separators | 250 h 동안 황화물 분리막의 계면 저항은 에테르 전해액에서 계속 커졌지만 이온성 액체 전해액에서는 150–220 Ω cm²에 머물렀다. |
| `qian2026_decanoate_coating_lpscl_moisture_interface` | Qian et al. 2026 | Enabling Moisture and Interfacial Stability in Sulfide Solid Electrolytes via a Processable Organic Coating Strategy for High‐Voltage All‐Solid‐State Batteries | 데칸산 25 nm 코팅 하나가 LPSCl의 수분 열화, 양극 쪽 산화, Li 금속 계면 불안정을 함께 줄인다. |
| `wang2026_interface_stability_kinetics_sulfide_assb` | Wang et al. 2026 | Interface Stability and Kinetics of Sulfide Electrolytes in all‐Solid‐State Batteries | 황화물 SE는 인산염·황화물 양극, 황화물 중간층과 가장 안정하고, a-Li_xSi/Li₆PS₅Cl 계면 구역은 벌크보다 Li 이동 장벽이 낮다. |
| `wu2026_sulfide_assb_dual_stage_thermal_runaway` | Wu et al. 2026 | Electrochemical initiation and chemical reaction cascades in dual-stage thermal runaway in sulfide-based all-solid-state batteries | 가열하면 충전 중 생긴 계면 분해물이 양극의 격자산소와 먼저 반응하고, 뒤이어 벌크 전해질과 양극이 고체 상태로 반응해 더 큰 열을 낸다. |
| `zhang2026_odoping_argyrodite_o2_co2_dry_air` | Zhang et al. 2026 | Argyrodite Sulfide Electrolytes with Dry Atmospheric Stability for All‐Solid‐State Lithium Batteries | Li₅.₄PS₄.₄Cl₁.₆는 건조 O₂·CO₂에 Li₆PS₅Cl보다 약하고, S를 O로 바꾼 조성이 이를 상당히 되돌린다. |
