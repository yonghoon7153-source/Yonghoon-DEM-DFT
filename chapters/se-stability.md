# 전기화학 · 화학 안정성

전해질 · 계면 · 장 `se-stability` · 논문 20편 · 읽기 카드 20편

> 전기화학 창과 분해 반응, 열 · 수분 · 공기 안정성.

## 장 서문 — 황화물 전해질의 실제 안정성은 분해산물이 정한다

*읽기 카드 20편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

계산들은 Li₆PS₅Cl을 비롯한 황화물 고체전해질이 Li 금속과 고전압 양쪽에서 열역학적으로 분해된다고 본다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

실측 창이 이보다 넓은 이유로는 분해산물의 부동태화, 분해보다 앞선 자기 산화환원, 기계 구속이 따로 제시돼 아직 하나로 모이지 않았다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`)]

수분 열화는 PS₄ 사면체의 S에서, 충전한 셀의 첫 발열은 충전 중 생긴 계면 분해물에서 시작된다는 계산과 실험이 나왔다. [근거: Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 창은 어떻게 정하나

직접 분해를 경계로 잡은 계산은 황화물의 창을 좁게 본다. Zhu et al. 2015는 grand potential 상도로 Li₆PS₅Cl의 열역학 창을 1.71–2.01 V로 계산했고, Schwietert et al. 2021은 같은 정의의 분해 창이 문헌 계산과 일치한다고 적었다. Richards et al. 2016도 thiophosphate의 예측 안정창을 2–2.5 V 사이로 적었다. 검토 측은 Zhu et al. 2015와 Richards et al. 2016의 전압이 hull 세대에 따라 움직이고, 세대와 무관하게 가져다 쓸 수 있는 것은 분해산물의 화학이라고 본다. 우리 grand-potential ESW도 같은 construction을 pymatgen으로 구현한 것이라 창 정의와 Li₆PS₅Cl 분해산물 화학이 Zhu et al. 2015와 일치한다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

분해보다 먼저 일어나는 자기 산화환원을 경계로 잡으면 창이 넓어지고 실측에 가까워진다. Schwietert et al. 2020은 Li₆PS₅Cl이 골격을 유지한 채 먼저 (탈)리튬화된다고 보고, 그 전압이 만드는 1.16 V 창이 실측 1.25 V와 맞는다고 적었다. Schwietert et al. 2021은 이 틀을 열두 종으로 넓혀 대부분의 계에서 고유 창이 분해 창보다 넓다고 보고했지만, LLTO와 LATP는 반대였다. 검토 측은 두 논문 모두 직접 분해가 운동학적으로 억제된다는 중심 가정에 장벽 계산이 없다고 본다. 검토 측은 또 Schwietert et al. 2020의 산화 쪽 넓어짐이 Zhu et al. 2015의 직접값과 견줄 때만 나오고, 저자 자신의 평형 전압곡선을 기준으로 하면 성립하지 않는다고 본다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

### 분해를 멈추는 것

분해가 멈추는지는 분해산물이 전자를 막고 이온을 통하며 그 자리에 남는지로 갈린다. Zhu et al. 2015는 산물이 Li₂S, Li₃P, LiCl 같은 Li 이원 화합물이면 분해가 멈추고, Li–Ge 합금처럼 전자를 통하면 벌크로 이어진다고 보았다. Richards et al. 2016은 Li 금속 쪽에 생기는 Li₃P가 Li 이온 전도체라 분해를 멈추면서도 전도를 유지한다고 적었고, Sundar et al. 2025는 코팅 성능이 분해산물의 이온·전자 전도도로 가장 잘 예측된다고 보았다. Mistry et al. 2026에서 액체 전해질과 닿은 계면 저항은 에테르에서 ∼25에서 ∼2000 Ω cm²로 커졌고, 이온성 액체에서는 150–220 Ω cm²에 머물렀다. 원문은 이 차이를 분해물이 에테르에 녹아 빠지는지로 설명했지만, 침지한 액체는 분석되지 않아 용해가 직접 확인되지는 않았다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Sundar et al. 2025 (`sundar2025_oxide_coating_screening_lpscl`); Mistry et al. 2026 (`mistry2026_slei_argyrodite_ionic_liquid_quasi_solid_lis`)]

Gil-González et al. 2022는 창을 정하는 것이 전자 절연이 아니라 기계 구속이라고 결론지어, 분해층의 전자절연을 든 Zhu et al. 2015와 갈린다. 근거는 분해 interphase의 전자저항이 조성과 무관하게 비슷했다는 회로모델 결과와, 분해로 부피가 늘면 구속 아래에서 변형 페널티가 생긴다는 구속 앙상블 계산이다. 이 계산에서 LPSCl1.5의 창은 K_eff=20 GPa일 때 0.80–4.30 V까지 넓어졌다. Fitzhugh et al. 2021은 같은 틀로 K_crit가 낮은 코팅 조성을 대리모형으로 설계했지만, 검토 측은 모형대로라면 분해 개시 전압이 올라가야 하는데 측정된 프리피크는 내려가 방향이 반대라고 본다. 검토 측은 Gil-González et al. 2022의 저전압 변형률도 그림에서는 Li₇P₃S₁₁ 쪽이 더 커 본문 서술과 어긋난다고 본다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Fitzhugh et al. 2021 (`fitzhugh2021_sei_design_constrained_ensemble`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`)]

### 양극 계면과 코팅

양극과 섞이는 반응까지 넣으면 황화물 전해질은 산화물 양극과 가장 크게 반응한다. Richards et al. 2016은 PS₄기가 양극의 낮은 μ_Li와 산소에 함께 반응해 인산염과 전이금속 황화물을 만든다고 보았다. Wang et al. 2026의 pseudo-binary 계산에서 화학 반응에너지는 인산염·황화물 양극이 0.00 ~ −261 meV/atom, 산화물 양극이 −175 ~ −963 meV/atom이었다. Wang et al. 2026은 충전 상태가 방전 상태보다 늘 반응에너지가 더 음수라고 적었다. 검토 측은 두 논문 모두 조합별 값을 표 없이 그림으로만 주었다고 본다. [근거: Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Wang et al. 2026 (`wang2026_interface_stability_kinetics_sulfide_assb`)]

산화 개시 전위는 치환에도 코팅에도 거의 움직이지 않았다. Banik et al. 2022에서 P를 Si·Ge로, Cl을 I로 바꾼 조성은 VBM 위치와 실효 산화 onset이 모두 비슷했고, 원문은 비결합 S 3p 상태가 VBM을 차지하기 때문이라고 설명했다. Qian et al. 2026은 데칸산 코팅의 산화 안정성 이득을 창 확대가 아니라 전자 전달 차단으로 돌렸다. Deng et al. 2026도 개질층의 산화 억제 기구로 전자전도도 감소를 지목했다. 검토 측은 Deng et al. 2026의 LSV 개시전위가 개질 전후 거의 같아, 억제된 것은 산화의 시작이 아니라 전류 크기라고 본다. [근거: Banik et al. 2022 (`banik2022_substitutions_oxidative_stability_argyrodite`); Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`); Qian et al. 2026 (`qian2026_decanoate_coating_lpscl_moisture_interface`)]

### 수분과 공기 열화

수분 열화는 P–O 결합이 생기는 쪽으로 진행된다는 데 열역학과 표면 계산이 일치한다. Zhu · Mo 2020은 Li₃PS₄가 Li₃PO₄를 만들며 −0.608 eV/H₂O로 자발 분해한다고 계산했다. Kim et al. 2026은 첫 치환이 자유 S가 아니라 PS₄ 사면체 안의 S에서 일어나고, 그 구동력이 P–O, Li–O 결합 형성이라고 보았다. Hyun et al. 2025도 O가 P에 붙어 PS₃O 사면체를 만드는 경로가 유리하다고 계산했고, 속도를 정하는 H₂O 해리 단계의 ΔG_L을 0.534 eV로 적었다. Kim et al. 2026은 O 치환이 셋째 층에서 멈춘다고 보았지만, 그 층은 다공성이라 부동태가 되지 못하고 dry-room 3일 노출로 이온전도도가 36.1 % 떨어졌다. [근거: Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`)]

Cl을 늘린 아지로다이트는 수분과 건조 O₂ 모두에서 Li₆PS₅Cl보다 더 상한다. He, Zhang, Yue et al. 2026에서 Li₅.₅PS₄.₅Cl₁.₅는 수분 노출 30 min 뒤 투영 면적의 20.8–31.3 %만 아지로다이트로 남았다. Zhang et al. 2026에서도 건조 O₂를 흘린 뒤 σ 유지율은 Li₅.₄PS₄.₄Cl₁.₆가 49.4 %로 Li₆PS₅Cl보다 낮았다. 원인으로 He, Zhang, Yue et al. 2026은 표면 반응이 Cl⁻를 바깥으로 끌어내는 연쇄 붕괴를, Zhang et al. 2026은 PS₃Cl 단위의 약한 P–Cl 결합을 들었다. 검토 측은 앞의 Cl 이동 장벽이 관측 시간척도를 설명하지 못하고, 뒤의 PS₃Cl 단위에는 구조 근거가 없다고 본다. [근거: He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`)]

### 열폭주의 시작

충전한 황화물 셀의 첫 발열은 벌크 전해질보다 충전 중 생긴 계면 분해물에서 시작된다. Wu et al. 2026에서 4.5 V까지 충전한 셀은 평균 163.0 ± 8.5 °C에서 자기발열이 검출됐다. 원문은 첫 발열을 양극재가 내놓은 격자산소와 계면 분해물의 반응으로 해석했다. 근거는 미리 산화한 전해질을 탈리튬 양극재와 섞었을 때 새 전해질보다 첫 발열이 크고 SO₂ 신호가 뚜렷했다는 대조다. 반면 Wang et al. 2022의 밀봉관 XRD에서 Li₆PS₅Cl 단독은 800 °C까지 불순물 피크가 없었다. [근거: Wang et al. 2022 (`wang2022_sulfide_thermal_stability_th_descriptor`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

계면을 겨눈 처방은 열폭주를 늦췄지만 막지는 못했다. Ling et al. 2026은 양극 쪽 방아쇠를 산소 방출로 보고, CuO₁₋ₓ가 NCM이 내놓는 산소를 황화물보다 먼저 잡게 했다. FG 중간층까지 더한 셀의 ARC 런어웨이 개시는 174.6에서 196.0 °C로 늦어졌지만 최고 온도는 509.4와 509.2 °C로 같았다. Wu et al. 2026에서도 양극에 섞는 전해질을 Li₄GeS₄로 바꾸자 첫 발열은 줄었지만 셀은 여전히 열폭주했다. 검토 측은 Wu et al. 2026의 만충 양극 반응 순서로 방전한 셀의 열폭주까지 설명할 수는 없다고 본다. [근거: Ling et al. 2026 (`ling2026_dual_thermal_stabilization_fg_cuox`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₆PS₅Cl 열역학 창(MP-2015 hull) | 1.71–2.01 V | Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) |
| Li₆PS₅Cl 고유 창, (탈)리튬화 전압 | 1.11–2.19 V | Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`) |
| LPSC-C 전극 실용 창(dC/dV) | 1.25 V | Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`) |
| LPSCl1.5 구속 창(K_eff=20 GPa) | 0.80–4.30 V | Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`) |
| 산화물 양극/황화물 SE 화학 반응에너지 | −175 ~ −963 meV/atom | Wang et al. 2026 (`wang2026_interface_stability_kinetics_sulfide_assb`) |
| Li₃PS₄ 가수분해 에너지(0.1 % H₂O) | −0.608 eV/H₂O | Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`) |
| Cl1.5 H₂O 30 min 잔존 투영 면적 | 20.8–31.3 % | He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`) |
| 4.5 V 충전 셀 자기발열 개시(ARC) | 163.0 ± 8.5 °C | Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) |

### 아직 열린 문제

- 실측 창이 열역학 창보다 넓은 이유는 아직 정해지지 않았다. 검토 측은 Zhu et al. 2015의 부동태화 판정이 정성적이고, Schwietert et al. 2020과 Schwietert et al. 2021에는 장벽 계산이 없으며, Fitzhugh et al. 2021의 구속 모형은 측정된 프리피크와 방향이 반대라고 본다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Fitzhugh et al. 2021 (`fitzhugh2021_sei_design_constrained_ensemble`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]
- Cl을 늘린 조성이 구속 창에서 얻는 이득과 대기에서 잃는 안정성은 다른 논문의 다른 시료에서만 나왔다. Gil-González et al. 2022에서 LPSCl1.5는 cubic 상 가운데 구속 창이 가장 넓었지만, He, Zhang, Yue et al. 2026과 Zhang et al. 2026에서 Cl-rich 조성은 수분과 O₂에 더 약했다. [근거: Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`)]
- 수분과 환원에 함께 강한 Li 황화물은 아직 없다. Zhu · Mo 2020은 그런 조성을 찾지 못했고, Hyun et al. 2025가 수분 쪽으로 제안한 도펀트는 합성되지 않은 계산 후보이며, Sb⁵⁺ 결론은 Sb 도핑이 공기 안정성을 높인다는 실험 보고와 충돌한다. [근거: Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`)]
- 공기 중 O₂가 열화를 늦추는지 키우는지가 엇갈린다. Hyun et al. 2025는 먼저 앉은 O가 H₂O 해리를 어렵게 해 O₂가 H₂S 생성을 늦춘다고 보았지만, Zhang et al. 2026에서는 건조 O₂만 흘려도 Li₆PS₅Cl의 σ 유지율이 76.1 %에 그쳤다. 검토 측은 앞의 계산이 O₂ 분자의 흡착과 해리를 다루지 않았다고 본다. [근거: Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`)]

### 먼저 읽을 논문

1. Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) — 뒤 논문들이 받아 쓰는 grand potential 창과 분해층 부동태화의 틀을 세운다.
2. Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`) — Li₆PS₅Cl을 전극 활물질로 써서 실측 창과 계산 창을 한 논문에서 맞대 본다.
3. Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`) — 전해질 단독 창에 전극과 섞이는 반응을 더한 계산법이라 양극 계면과 코팅 논문을 읽는 기준이 된다.
4. Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`) — 수분 안정성을 같은 열역학 장치로 다뤄 수분에 강한 양이온이 환원에는 약한 한계를 보여 준다.
5. Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) — 충전 중 생긴 분해물이 열폭주의 첫 발열로 이어지는 경로를 보여 줘 전기화학 안정성과 열 안정성을 잇는다.

## 이 장의 논문 (20편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `zhu2015_esw_grand_potential_origin` | Zhu et al. 2015 | Origin of Outstanding Stability in the Lithium Solid Electrolyte Materials: Insights from Thermodynamic Analyses Based on First-Principles Calculations | 대부분의 고체전해질은 열역학적으로 Li 금속과 고전압에 불안정하고, 실험의 넓은 창은 분해 과전압과 전자절연 분해층의 부동태화 덕분이다. |
| `richards2016_interface_stability_pseudobinary` | Richards et al. 2016 | Interface Stability in Solid-State Batteries | 혼합 분율을 최소화한 열역학으로 보면 thiophosphate는 산화물 양극과 크게 반응하고, Li 금속과는 자가 passivation으로 버틴다. |
| `schwietert2020_redox_activity_vs_electrochemical_stability` | Schwietert et al. 2020 | Clarifying the relationship between redox activity and electrochemical stability in solid electrolytes | Li₆PS₅Cl은 골격을 유지한 (탈)리튬화로 먼저 산화·환원되고, 그 전압이 만드는 1.16 V 창이 실측 1.25 V와 맞는다. |
| `zhu2020_air_stable_se_design_principles` | Zhu · Mo 2020 | Materials Design Principles for Air‐Stable Lithium/Sodium Solid Electrolytes | Li₃PO₄ 형성 구동력이 thiophosphate 수분 민감성의 근원이고, Li 황화물 중 수분과 환원에 함께 안정한 조성은 없다. |
| `fitzhugh2021_sei_design_constrained_ensemble` | Fitzhugh et al. 2021 | Solid–electrolyte-interphase design in constrained ensemble for solid-state batteries | 계면상이 더 분해하지 않을 임계 유효 탄성률 K_crit를 정의하고, 대리모형으로 K_crit가 낮은 황화물 유리 코팅 조성을 제안했다. |
| `schwietert2021_intrinsic_vs_decomposition_window_sse` | Schwietert et al. 2021 | First-Principles Prediction of the Electrochemical Stability and Reaction Mechanisms of Solid-State Electrolytes | 대부분의 고체전해질에서 골격을 유지한 채 Li를 넣고 빼는 고유 창이 분해 창보다 넓고, hull 모양이 상분리와 고용체를 가른다. |
| `banik2022_substitutions_oxidative_stability_argyrodite` | Banik et al. 2022 | Can substitutions affect the oxidative stability of lithium argyrodite solid electrolytes? | P를 Si/Ge로, Cl을 I로 바꾸는 치환은 VBM을 황 상태가 차지하는 구조를 바꾸지 못해 아지로다이트의 산화 안정성을 거의 바꾸지 못한다. |
| `gilgonzalez2022_synergistic_cl_constricted_esw` | Gil-González et al. 2022 | Synergistic effects of chlorine substitution in sulfide electrolyte solid state batteries | Cl 분해산물의 큰 반응 변형이 구속 아래 분해를 억제해 창을 넓히고, 덴드라이트 억제에는 적당히 불안정한 LPSCl1.0이 낫다. |
| `wang2022_sulfide_thermal_stability_th_descriptor` | Wang et al. 2022 | Improving thermal stability of sulfide solid electrolytes: An intrinsic theoretical paradigm | 조성으로 가중한 결합에너지 서술자 Th′가 황화물 전해질의 열분해 서열과 P₂S₃ 치환·도핑의 개선 경향을 재현했다. |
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
