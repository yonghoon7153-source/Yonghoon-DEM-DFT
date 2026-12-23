# 전기화학 · 화학 안정성

전해질 · 계면 · 장 `se-stability` · 논문 21편 · 읽기 카드 21편

> 전기화학 창과 분해 반응, 열 · 수분 · 공기 안정성.

## 장 서문 — 황화물 창은 좁고 겉보기 안정은 분해 경로가 정한다

*읽기 카드 21편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-23*

Li grand potential 상도로 계산하면 Li₆PS₅Cl을 비롯한 황화물 고체전해질은 Li 금속 쪽과 고전압 쪽 모두에서 분해되고, 안정한 창은 좁다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

실험에서 보이는 더 넓은 창은 세 가지로 설명된다. 전자절연 분해층의 부동태화, 골격을 유지한 (탈)리튬화, 분해 팽창을 막는 기계적 구속이다. 이 설명들은 서로 갈린다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`); Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`)]

수분, 공기, 열 안정성은 계산과 실험이 첫 반응 자리와 발열 순서를 좁혀 가는 단계에 있다. Cl-rich 조성이 더 빨리 열화하는 이유는 아직 정해지지 않았다. [근거: Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`); He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 열역학 창의 크기

Li grand potential 상도로 계산한 황화물의 창은 좁다. Zhu et al. 2015는 Li₆PS₅Cl의 창을 1.71–2.01 V로, Li₇P₃S₁₁의 창을 0.03 V로 계산했다. Schwietert et al. 2021은 같은 방식으로 Li₆PS₅Cl의 분해 창을 1.72–2.01 V로 다시 얻었다. Richards et al. 2016은 thiophosphate의 예측 안정창을 2–2.5 V로 적었다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`)]

이 창의 수치는 계산 규약과 hull 세대에 묶여 있다. Jain et al. 2011은 금속은 GGA로, 전이금속 산화물은 GGA+U로 계산하고 이원 산화물 실험값으로 둘의 에너지 기준을 맞추는 혼합 보정을 세웠다. 원문은 이 조정값을 U나 O₂ 기준 에너지가 바뀌면 다시 맞춰야 한다고 명시했다. 검토 측은 Zhu et al. 2015의 창이 E_hull을 0으로 둔 규약에서 나왔다고 본다. 또 산화 쪽에서는 S²⁻가 산화되어 음이온 보정이 상쇄되지 않으므로 hull 세대에 민감하다고 본다. 검토 측은 Richards et al. 2016의 Li₆PS₅Cl 창이 Zhu et al. 2015와 양 끝 모두 ~0.3 V 어긋난다고 보며, 세대가 바뀌어도 유지되는 것은 분해산물의 큰 화학이라고 판단한다. [근거: Jain et al. 2011 (`jain2011_formation_enthalpies_mixing_gga_ggau_calibration`); Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`)]

### 넓은 겉보기 창의 근원

겉보기 창이 계산 창보다 넓은 이유를 두고 원문들의 설명이 갈린다. Zhu et al. 2015는 분해산물이 전자절연인 Li 이원 화합물이면 계면층이 분해를 멈추고, 여기에 분해 과전압이 더해진다고 적었다. Schwietert et al. 2020은 Li₆PS₅Cl이 분해 전에 골격을 유지한 채 먼저 (탈)리튬화된다고 적었다. 원문은 이 과정이 만드는 1.16 V 폭의 창이 실측 1.25 V와 맞는다고 보았다. Schwietert et al. 2021은 이 방식을 열두 종으로 넓혀 Li₆PS₅Cl의 고유 창을 1.11–2.19 V로 얻었다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

Wu et al. 2018과 Gil-González et al. 2022는 분해산물의 부피 팽창을 막는 기계적 구속을 창이 넓어지는 요인으로 든다. Gil-González et al. 2022는 LPSCl1.5의 창이 무구속에서 1.70–2.40 V이고 K_eff=20 GPa에서 0.80–4.30 V라고 적었다. 원문은 분해층의 전자저항이 조성과 무관하게 비슷하다는 점을 들어, 창을 정하는 것은 전자 절연이 아니라 구속이라고 결론지었다. 이 결론은 전자절연 부동태화를 근원으로 둔 Zhu et al. 2015와 갈린다. 검토 측은 Schwietert et al. 2020과 2021의 간접 경로 주장에 장벽 계산이 없고, Wu et al. 2018의 셸 팽창 억제도 직접 관측되지 않았다고 본다. [근거: Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

### 치환과 코팅의 효과

치환은 산화 시작 전압보다 그 뒤에 흐르는 분해 전류를 바꾼다. Banik et al. 2022는 P를 Si나 Ge로, Cl을 I로 바꿔도 VBM을 비결합 S 3p 상태가 차지하므로 산화 onset이 비슷하다고 적었다. Wu et al. 2018에서 소성 온도가 다른 일곱 시료의 산화 시작 전압은 2.87–3.20 V로 비슷했다. 반면 2.5–5 V 구간의 분해 전류 적분값은 0.25–188 VA g⁻¹로 크게 갈렸다. [근거: Banik et al. 2022 (`banik2022_substitutions_oxidative_stability_argyrodite`); Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`)]

유기 코팅을 다룬 두 편은 산화 억제를 창의 확대가 아니라 전자 전달 차단으로 설명한다. Deng et al. 2026은 전자전도도가 7.84×10⁻¹⁰ S/cm로 낮아진 것을 산화 억제의 기구로 보았다. 검토 측은 이 논문의 LSV 개시전위가 개질 전후 거의 같고, 헤드라인 수명이 낮은 양극 로딩과 180 MPa에서 나왔다고 지적한다. Qian et al. 2026도 데칸산 코팅의 이득을 전자 절연성 층에 돌렸고, 150 사이클 유지율 96 %를 얻었다. Sundar et al. 2025는 산화물 코팅의 성능이 계면 분해산물의 이온과 전자 전도도로 가장 잘 예측된다고 보았으며, MgO 코팅의 전자전도도 비는 0.11이었다. [근거: Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`); Qian et al. 2026 (`qian2026_decanoate_coating_lpscl_moisture_interface`); Sundar et al. 2025 (`sundar2025_oxide_coating_screening_lpscl`)]

### 수분과 공기 반응

수분 열화의 구동력과 첫 반응 자리는 계산으로 상당히 좁혀져 있다. Zhu · Mo 2020은 Li₃PO₄ 형성 구동력을 thiophosphate 수분 민감성의 근원으로 보았다. 원문은 Li₃PS₄의 가수분해가 −0.608 eV로 자발적이고, Li 황화물 가운데 수분과 환원에 함께 안정한 조성은 없다고 적었다. Hyun et al. 2025는 Li₆PS₅Cl(001)에서 율속 단계가 H₂O 해리이고 ΔG_L이 0.534 eV라고 계산했으며, 원인으로 PS₄의 S가 가진 비결합 3p를 지목했다. Kim et al. 2026은 S를 O로 바꾸는 첫 치환이 PS₄의 S(16e)에서 일어나고 4d보다 0.380 eV/O 유리하다고 계산했다. 같은 논문은 dry-room 3일 노출에서 이온전도도가 36.1 % 떨어진 것을 확인했다. [근거: Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`)]

Cl을 늘린 아지로다이트가 수분과 건조 기체에 더 약하다는 실험 방향은 두 편이 같지만, 기전 설명은 다르다. He et al. 2026에서 수분 노출 뒤 아지로다이트로 남은 투영 면적은 Cl1.5가 20.8–31.3 %, Cl1.0이 63.2–75 %였다. 원문은 Cl이 표면으로 빠져나가고 Cl 결핍 내부가 무너진다고 해석했다. Zhang et al. 2026에서는 O₂ 노출 뒤 Li₅.₄PS₄.₄Cl₁.₆의 σ 유지율이 49.4 %로 Li₆PS₅Cl보다 낮았다. 원문은 그 원인을 PS₃Cl 단위의 약한 P–Cl 결합으로 돌렸다. 검토 측은 He et al. 2026의 DFT 장벽이 관측 시간척도를 설명하지 못하고, Zhang et al. 2026의 P–Cl 기전에도 구조 근거가 없다고 본다. [근거: He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`)]

### 열과 전지 속 분해

열안정은 전해질 단독보다 충전된 양극 계면에서 먼저 무너진다. Wang et al. 2022의 밀봉 석영관 가열에서 Li₆PS₅Cl은 800 °C까지 불순물 피크 없이 결정구조를 유지했고, 비교한 황화물 가운데 가장 안정했다. Wu et al. 2026에서 4.5 V로 충전한 셀은 163.0 ± 8.5 °C에서 자기발열을 시작했다. 원문은 첫 발열을 충전 중 생긴 계면 분해물이 양극 격자산소와 반응한 결과로 해석했다. 미리 산화한 전해질을 쓰면 첫 발열이 새 전해질보다 컸다. [근거: Wang et al. 2022 (`wang2022_sulfide_thermal_stability_th_descriptor`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

계면을 바꾼 처방은 열폭주를 늦추었지만 없애지는 못했다. Ling et al. 2026의 FG 중간층과 CuO₁₋ₓ를 쓴 셀은 ARC 런어웨이 개시를 174.6에서 196.0 °C로 늦췄다. 그러나 최고 온도는 509.4와 509.2 °C로 같았다. Wu et al. 2026에서 양극에 섞는 전해질을 Li₄GeS₄로 바꾸자 첫 발열량은 줄었지만, 셀은 여전히 열폭주했다. [근거: Ling et al. 2026 (`ling2026_dual_thermal_stabilization_fg_cuox`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₆PS₅Cl 열역학 창 (MP-2015 hull) | 1.71–2.01 V | Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) |
| Li₆PS₅Cl 고유 창 ((탈)리튬화) | 1.11–2.19 V | Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`) |
| LPSC-C 전극 실용 창 (dC/dV) | 1.25 V | Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`) |
| LPSCl1.5 구속 창 (K_eff 20 GPa) | 0.80–4.30 V | Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`) |
| Li₃PS₄ 가수분해 반응에너지 | −0.608 eV | Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`) |
| LPSCl(001) 무도핑 율속 ΔG_L | 0.534 eV | Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`) |
| Cl1.5 30 min 잔존 투영 면적 | 20.8–31.3 % | He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`) |
| 4.5 V 충전 셀 자기발열 개시 | 163.0 ± 8.5 °C | Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) |

### 아직 열린 문제

- 겉보기 창을 넓히는 것이 부동태화인지, 골격을 유지한 (탈)리튬화인지, 기계적 구속인지를 가를 측정이 없다. 검토 측은 간접 경로의 장벽이 NEB나 전이상태로 계산되지 않았고, 셸의 팽창 억제도 직접 관측되지 않았다고 본다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`); Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`)]
- 분해산물의 전자전도성 판정은 정성적이다. 검토 측은 Zhu et al. 2015와 Richards et al. 2016의 부동태화 판정이 정성적이라고 보고, Wang et al. 2026이 Ni₃S₂나 금속 Ni 같은 산물의 전자전도성을 판정하지 않았다고 지적한다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Wang et al. 2026 (`wang2026_interface_stability_kinetics_sulfide_assb`)]
- Cl 함량의 득실은 안정성 축마다 다르다. Gil-González et al. 2022는 구속 아래에서 Cl 치환이 창을 넓힌다고 보았다. He et al. 2026과 Zhang et al. 2026은 Cl-rich 조성이 수분과 O₂에 더 약하다고 보고했다. 그 기전은 검토 측이 어느 쪽도 받아들이지 않았고, Hyun et al. 2025의 ΔG_L도 전이상태 장벽이 아니다. [근거: Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`)]
- 방전한 셀 안에서 어떤 반응이 열폭주로 이어지는지는 Wu et al. 2026에서 밝혀지지 않았다. 계면 처방은 개시를 늦췄지만 최고 온도를 낮추지는 못했다. [근거: Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`); Ling et al. 2026 (`ling2026_dual_thermal_stabilization_fg_cuox`)]

### 먼저 읽을 논문

1. Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) — grand potential 창의 정의, Li₆PS₅Cl 분해산물, 부동태화 논리가 뒤의 모든 논문의 기준점이다.
2. Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`) — 전해질과 전극의 혼합 분율을 최소화하는 계면 반응성 틀을 세워 양극 조합과 코팅 논의의 출발점이 된다.
3. Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`) — 골격을 유지한 (탈)리튬화로 계산 창과 실측 창의 차이를 설명하는 대안을 실험과 함께 제시한다.
4. Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`) — 분해 창과 고유 창을 열두 종에서 나란히 계산해 두 설명의 적용 범위를 보여 준다.
5. Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`) — 수분 안정성을 같은 열역학 장치로 전수 계산해 수분과 공기 갈래를 읽는 기준이 된다.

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
