# 전기화학 · 화학 안정성

전해질 · 계면 · 장 `se-stability` · 논문 23편 · 읽기 카드 23편

> 전기화학 창과 분해 반응, 열 · 수분 · 공기 안정성.

## 장 서문 — 황화물 전해질의 안정성은 분해 전압보다 분해 뒤의 산물이 가른다

*읽기 카드 23편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-28*

여기 모인 논문 대부분은 황화물 고체전해질이 전압, 수분과 공기, 열 앞에서 어디부터 분해되고 무엇이 그 분해를 멈추는지 묻는다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`)]

측정한 산화 시작 전압은 치환이나 코팅으로 잘 움직이지 않았고, 그 뒤로 분해가 얼마나 이어지는지는 남은 산물의 전도도와 부피, 용해도에 달렸다는 설명이 쌓이고 있다. [근거: Banik et al. 2022 (`banik2022_substitutions_oxidative_stability_argyrodite`); Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`); Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); Mistry et al. 2026 (`mistry2026_slei_argyrodite_ionic_liquid_quasi_solid_lis`)]

수분 반응은 PS₄의 S에서, 충전한 셀의 발열은 양극 계면에서 시작한다는 근거가 나왔지만, 실측 창이 계산보다 넓은 까닭은 아직 갈리고 수분 반응의 장벽은 계산되지 않았다. [근거: Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`); Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`)]

### 전기화학 창을 정하는 것

실측 창은 열역학으로 계산한 분해 창보다 넓은데, 그 까닭을 분해층에서 찾는 설명과 첫 반응에서 찾는 설명이 갈린다. Zhu et al. 2015는 Li₆PS₅Cl의 분해 창을 1.71–2.01 V로 계산하고, 분해 과전압과 전자를 막는 분해층이 겉보기 창을 넓힌다고 설명했다. Schwietert et al. 2020은 분해에 앞서 골격을 둔 채 Li가 드나든다고 보았고, 이렇게 계산한 폭 1.16 V가 탄소를 섞은 전극의 실측 1.25 V와 맞는다고 적었다. 다만 맞는 것은 폭이고, 양쪽 가장자리는 같은 방향으로 0.2–0.3 V 어긋난다. Schwietert et al. 2021에서는 열두 종 가운데 LLTO와 LATP를 뺀 열 종에서 Li 출입으로 정한 창이 분해 창보다 넓었다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`)]

산화가 시작되는 전압(onset)은 치환하거나 표면층을 바꿔도 잘 움직이지 않고, 달라지는 것은 그 뒤에 흐르는 전류다. Banik et al. 2022는 P를 Si나 Ge로, Cl을 I로 바꿔도 onset이 비슷한 까닭을 가전자대 끝을 차지한 황의 비결합 3p 상태에서 찾았다. 검토 측은 이 결론이 할라이드를 늘리는 치환까지 미치지는 않는다고 보지만, 우리 grand-potential 계산에서는 Cl을 늘린 Li₅.₄PS₄.₄Cl₁.₆의 onset도 Li₆PS₅Cl과 같았다. Wu et al. 2018의 일곱 시료도 산화 시작 전압은 2.87–3.20 V로 비슷했지만, 셸에 규소가 많은 시료에서는 고전압 분해 전류의 적분값이 수백 배 작았다. Qian et al. 2026은 데칸산 코팅의 이득을 창 확대가 아니라 전자 전달 차단으로 돌렸고, 검토 측은 Deng et al. 2026의 고분자 막도 산화의 시작이 아니라 전류의 크기를 줄였다고 본다. [근거: Banik et al. 2022 (`banik2022_substitutions_oxidative_stability_argyrodite`); He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`); Qian et al. 2026 (`qian2026_decanoate_coating_lpscl_moisture_interface`); Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`)]

### 분해가 멈추는 조건

분해를 멈추는 요인을 두고 전자 절연과 기계적 구속이 맞선다. Zhu et al. 2015는 산물이 Li₂S나 Li₃P처럼 전자를 막으면 분해가 멈추고, Li–Ge 합금처럼 전자를 통하면 벌크까지 이어진다고 설명했다. Gil-González et al. 2022는 회로모델로 본 분해층의 전자저항이 조성과 무관하게 비슷하다는 점을 들어, 창을 정하는 것은 절연이 아니라 구속이라고 결론지었다. 이 계산에서 Cl이 많은 조성은 산물의 부피가 커서 구속의 덕을 더 보고, LPSCl1.5의 창은 구속이 없을 때의 1.70–2.40 V에서 유효 탄성계수 K_eff=20 GPa일 때 0.80–4.30 V로 넓어진다. Wu et al. 2018도 단단한 셸이 산물의 팽창을 제한한다고 해석했지만, 검토 측은 부피 변화나 내부 압력을 재지 않아 직접 관측된 결과는 아니라고 지적한다. [근거: Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`); Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); Wu et al. 2018 (`wu2018_core_shell_lsps_cl_mechanical_constriction_esw`)]

산물이 계면에 남는지, 전해질로 되돌아오는지는 맞닿은 액체와 방전 전압에 따라 달랐다. Mistry et al. 2026이 에테르 전해액에 담근 Li₅.₅PS₄.₅Cl₁.₅는 계면 저항이 ∼25 Ω cm²에서 ∼2000 Ω cm²로 커졌고, 이온성 액체에 담근 시료는 150–220 Ω cm²에 머물렀다. 원문은 에테르에서는 분해물이 녹아 나가 새 표면이 드러난다고 해석했지만, 담근 액체를 분석하지 않아 직접 확인되지는 않았다. Tan et al. 2019가 고전압에서 산화시킨 Li₆PS₅Cl은 1.3 V까지 방전해야 PS₄³⁻로 돌아왔고, 그마저 완전하지는 않았다. 원문은 전압 범위가 높은 Li 이온 셀에서는 분해가 비가역이라고 적었으나, 검토 측은 그런 셀에서 잰 결과가 아니라고 지적한다. [근거: Mistry et al. 2026 (`mistry2026_slei_argyrodite_ionic_liquid_quasi_solid_lis`); Tan et al. 2019 (`tan2019_li6ps5cl_reversible_electrochemical_redox_carbon_composite`)]

### 양극 반응과 코팅의 대가

황화물 전해질은 양극 가운데 산화물과 가장 크게 반응한다는 데서 Richards et al. 2016과 Wang et al. 2026의 계산이 일치한다. Wang et al. 2026의 반응에너지는 인산염과 황화물 양극에서 0.00 ~ −261 meV/atom, 산화물 양극에서 −175 ~ −963 meV/atom이다. 사이에 넣을 층은 전해질 쪽과 양극 쪽에 맞는 물질이 서로 달라, 이원 황화물은 전해질과 가장 안정하면서도 산화물 양극과는 반응성이 높았다. 검토 측은 이 계산이 산물의 전자전도성을 판정하지 않아 순위에 그 위험이 빠졌다고 본다. 산물의 이온과 전자 전도도까지 따진 Sundar et al. 2025에서는 MgO 코팅이 여러 면에서 가장 좋았고, ZrO₂ 코팅은 Li를 막는 산물 때문에 이온전도도가 한 자릿수 줄었다. [근거: Richards et al. 2016 (`richards2016_interface_stability_pseudobinary`); Wang et al. 2026 (`wang2026_interface_stability_kinetics_sulfide_assb`); Sundar et al. 2025 (`sundar2025_oxide_coating_screening_lpscl`)]

전해질 입자를 감싼 유기막은 수분 내성을 높이지만 이온전도도를 대가로 치른다. Fadillah et al. 2026에서 Li 염 포스폰산(Li-OPA)을 입힌 시료는 맨 시료와 달리 드라이룸에 하루 둔 뒤에도 전도도를 92 % 넘게 지켰지만, 처음 전도도는 5.7에서 2.4 mS/cm(보충 그림 판독값은 3.0 정도)로 내려갔다. Deng et al. 2026은 전해질을 반응물이 아니라 중합의 개시자로만 써서 이 대가를 줄였다. 검토 측은 Qian et al. 2026이 맨 시료의 전도도를 적지 않아 데칸산 코팅의 손실률을 셈할 수 없다고 지적한다. 노출한 습도와 시간이 시험마다 달라 유지율은 서로 견줄 수 없다. [근거: Fadillah et al. 2026 (`fadillah2026_li_opa_phosphonic_acid_coating_lpsclbr_humidity_li_metal`); Deng et al. 2026 (`deng2026_polysulfate_layer_moisture_oxidation_lpsc`); Qian et al. 2026 (`qian2026_decanoate_coating_lpscl_moisture_interface`)]

### 수분 반응의 시작과 조성

기존 설명은 반응성 높은 자유 S²⁻를 중심에 두었지만, Li₆PS₅Cl (001) 표면을 다룬 두 계산은 모두 PS₄의 S를 수분 반응의 첫 자리로 짚는다. Hyun et al. 2025는 이 S의 비결합 3p가 H₂O에서 갈라진 OH와 H를 받아 준다고 설명했고, Kim et al. 2026은 이 S가 자유 S보다 0.380 eV/O 유리하게 O로 바뀐다고 계산했다. Zhu · Mo 2020은 티오인산염이 수분에 약한 근원을 Li₃PO₄가 생기려는 구동력에서 찾았고, Li₃PS₄의 가수분해 반응에너지를 −0.608 eV/H₂O로 계산했다. Kim et al. 2026은 O 치환이 표면 세 층에서 멈춘다고 결론지었지만, 그 층이 보호막이 되지 못해 드라이룸에 3일 둔 분말의 이온전도도는 36.1 % 떨어졌다. 검토 측은 세 층에서 멈춘다는 결론이 좁은 에너지 마진 위에 있다고 본다. [근거: He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`); Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`); Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`)]

조성을 바꿔 얻은 이득에는 대개 다른 쪽의 손해가 따랐다. Cl을 늘린 아지로다이트는 자유 S²⁻가 적고 Gil-González et al. 2022의 구속 계산에서는 창도 넓었지만, 수분과 건조 O₂ 앞에서는 Li₆PS₅Cl보다 더 많이 상했다. He, Zhang, Yue et al. 2026이 입자 두 개씩을 본 결과, 30 min 수분 노출 뒤 아지로다이트로 남은 투영 면적은 Li₅.₅PS₄.₅Cl₁.₅가 20.8–31.3 %, Li₆PS₅Cl이 63.2–75 %였다. Zhu · Mo 2020이 0.1 % H₂O 조건에서 계산한 Li 황화물에는 수분과 환원에 함께 안정한 조성이 없었고, Hyun et al. 2025도 H₂O 해리를 어렵게 하는 V, Mo, W 도핑의 대가로 이온전도도가 떨어진다고 적었다. 예외로 Zhang et al. 2026이 S 일부를 O로 바꾼 조성은 전도도가 오르고 건조 O₂와 수분 앞의 열화도 줄었지만, 검토 측은 LiCl도 함께 빠져 O만의 효과로 볼 수 없고 유지율은 여전히 Li₆PS₅Cl보다 낮다고 지적한다. [근거: Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`); He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`); Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`)]

### 열폭주가 시작되는 곳

전해질이 혼자 견디는 온도와 충전한 셀이 스스로 뜨거워지는 온도는 크게 벌어진다. Wang et al. 2022가 밀봉한 석영관에서 가열한 황화물 가운데 Li₆PS₅Cl은 800 °C까지 불순물 피크 없이 가장 안정했다. 같은 전해질로 만든 Wu et al. 2026의 충전 셀에서는 단열 시험 중 평균 163.0 ± 8.5 °C에서 자기발열이 검출됐다. 탈리튬 양극재와 섞었을 때 첫 발열량은 새 전해질이 149.2 J/g, 미리 산화한 전해질이 평균 495.8 ± 47.6 J/g이었다. Wu et al. 2026은 충전 중 생긴 계면 분해물이 양극의 격자산소와 먼저 반응하고, 벌크 전해질은 그 뒤에 반응해 더 큰 열을 낸다고 보았다. [근거: Wang et al. 2022 (`wang2022_sulfide_thermal_stability_th_descriptor`); Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

여기 모인 처방은 열폭주를 늦췄을 뿐 없애지 못했다. Wu et al. 2026이 양극에 섞는 전해질을 Li₄GeS₄로 바꾸자 첫 발열량은 평균 381.8 ± 16.4 J g⁻¹에서 99.9 ± 9.3 J g⁻¹로 줄었지만, 셀은 더 높은 온도에서 여전히 폭주했다. Ling et al. 2026은 전해질 안에 불소화 그래핀 층을 넣고 양극 도전재를 산소를 잡는 CuO₁₋ₓ로 바꿔 폭주 개시를 174.6에서 196.0 °C로 늦췄지만, 최고 온도는 그대로였다. 두 연구는 모두 양극이 내놓는 산소를 발열의 출발에 두지만, Ling et al. 2026은 음극 쪽 덴드라이트도 방아쇠로 꼽았다. Wu et al. 2026은 탄소 도전재가 전해질의 산화를 부추기고 산소와도 반응해 첫 발열에 든다고 보았고, Tan et al. 2019에서는 비표면적이 작은 탄소로 바꾸자 전해질의 산화가 줄었다. [근거: Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`); Ling et al. 2026 (`ling2026_dual_thermal_stabilization_fg_cuox`); Tan et al. 2019 (`tan2019_li6ps5cl_reversible_electrochemical_redox_carbon_composite`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li₆PS₅Cl의 계산 분해 창 | 1.71–2.01 V | Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) |
| 탄소 섞은 Li₆PS₅Cl의 실측 창 | 1.25 V | Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`) |
| LPSCl1.5의 계산 창, 구속 20 GPa | 0.80–4.30 V | Gil-González et al. 2022 (`gilgonzalez2022_synergistic_cl_constricted_esw`) |
| 산화물 양극과 황화물 전해질 반응에너지 | −175 ~ −963 meV/atom | Wang et al. 2026 (`wang2026_interface_stability_kinetics_sulfide_assb`) |
| Li₃PS₄ 가수분해 반응에너지 | −0.608 eV/H₂O | Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`) |
| 드라이룸 3일 뒤 Li₆PS₅Cl 전도도 감소 | 36.1 % | Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`) |
| O₂ 1 h 뒤 Li₅.₄PS₄.₄Cl₁.₆ σ 유지율 | 49.4 % | Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`) |
| 4.5 V 충전 셀의 자기발열 개시 | 163.0 ± 8.5 °C | Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) |

### 아직 열린 문제

- 반응이 얼마나 빨리 일어나는지는 아직 계산으로 답하지 못한다. Schwietert et al. 2020과 2021은 직접 분해가 느려 Li 출입이 먼저 일어난다고 보았지만, 검토 측은 두 연구 모두 그 장벽을 계산하지 않았다고 지적한다. Hyun et al. 2025도 H₂O 해리의 활성화에너지는 구하지 않았다. [근거: Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`); Schwietert et al. 2021 (`schwietert2021_intrinsic_vs_decomposition_window_sse`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`)]
- Cl이 많은 조성이 수분과 건조 O₂ 앞에서 더 많이 상하는 까닭은 정해지지 않았다. He, Zhang, Yue et al. 2026은 Cl이 빠져나간 내부가 무너진다고 보았고, Zhang et al. 2026은 약한 P–Cl 결합을 들었다. 검토 측은 두 연구의 DFT가 모두 각자의 설명을 받치지 못한다고 본다. [근거: He, Zhang, Yue et al. 2026 (`he2026_cryo4dstem_chloride_migration_moisture_argyrodite`); Zhang et al. 2026 (`zhang2026_odoping_argyrodite_o2_co2_dry_air`)]
- 수분에 강한 도펀트는 잣대에 따라 달라진다. Zhu · Mo 2020은 가수분해 반응에너지로 As와 Sb를 수분에 강한 쪽에 두었지만, Hyun et al. 2025가 H₂O 해리 단계의 자유에너지로 보면 As⁵⁺와 Sb⁵⁺는 무도핑과 사실상 같았다. 검토 측은 Sb의 효과를 본 실험 보고와의 충돌도 풀리지 않았다고 본다. 우리는 가수분해를 아직 한 건도 계산하지 않았다. [근거: Zhu · Mo 2020 (`zhu2020_air_stable_se_design_principles`); Hyun et al. 2025 (`hyun_han_argyrodite_moisture_degradation_design_principles`)]
- 셀의 열폭주에는 설명되지 않은 몫이 남아 있다. Wu et al. 2026에서는 방전한 셀도 폭주했지만 어떤 반응 때문인지 밝히지 않았다. 열폭주 시험의 충전 상한이 4.5 V여서, 우리 셀의 상한인 4.25 V에서 첫 발열에 들 분해물이 얼마나 줄어드는지도 알 수 없다. [근거: Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`)]

### 먼저 읽을 논문

1. Zhu et al. 2015 (`zhu2015_esw_grand_potential_origin`) — 황화물의 분해 창이 좁은데도 겉보기 창이 넓은 까닭을 분해 과전압과 분해층의 부동태화로 설명해, 창 논의의 밑그림을 준다.
2. Schwietert et al. 2020 (`schwietert2020_redox_activity_vs_electrochemical_stability`) — 같은 물음에 골격을 둔 채 Li가 드나드는 첫 반응으로 답해, Zhu et al. 2015와 어디서 갈리는지 보여 준다.
3. Sundar et al. 2025 (`sundar2025_oxide_coating_screening_lpscl`) — 코팅을 반응에너지뿐 아니라 분해산물의 이온과 전자 전도도까지 따져 고르는 절차를 실측과 함께 보여 준다.
4. Kim et al. 2026 (`kim2026_moisture_surface_degradation_lpscl_dryroom`) — 드라이룸 수분이 PS₄의 S에서 시작해 전도도 손실로 이어지는 과정을 계산과 실험으로 함께 따라간다.
5. Wu et al. 2026 (`wu2026_sulfide_assb_dual_stage_thermal_runaway`) — 충전 중 생긴 계면 분해물이 첫 발열의 원인임을 새 전해질과 미리 산화한 전해질의 대조로 가려낸다.

## 이 장의 논문 (23편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` | Jain et al. 2011 | Formation enthalpies by mixing GGA and GGA + U calculations | 이원 산화물의 실험 생성엔탈피로 금속과 산화물의 에너지 기준을 맞추면 서로 다른 계산법의 결과를 한 상도에 쓸 수 있다. |
| `zhu2015_esw_grand_potential_origin` | Zhu et al. 2015 | Origin of Outstanding Stability in the Lithium Solid Electrolyte Materials: Insights from Thermodynamic Analyses Based on First-Principles Calculations | 대부분의 고체전해질은 열역학적으로 Li 금속과 고전압에 불안정하고, 실험의 넓은 창은 분해 과전압과 전자절연 분해층의 부동태화 덕분이다. |
| `richards2016_interface_stability_pseudobinary` | Richards et al. 2016 | Interface Stability in Solid-State Batteries | 혼합 분율을 최소화한 열역학으로 보면 thiophosphate는 산화물 양극과 크게 반응하고, Li 금속과는 자가 passivation으로 버틴다. |
| `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` | Wu et al. 2018 | Advanced sulfide solid electrolyte by core-shell structural design | 소성 온도를 바꿔도 산화 시작 전압은 비슷했지만, 규소가 풍부한 셸을 가진 시료에서는 고전압 분해 전류의 적분값이 수백 배 작았다. |
| `tan2019_li6ps5cl_reversible_electrochemical_redox_carbon_composite` | Tan et al. 2019 | Elucidating Reversible Electrochemical Redox of Li₆PS₅Cl Solid Electrolyte | Li₆PS₅Cl의 산화 분해가 되돌아오는지는 셀이 어느 전압까지 방전하느냐에 달렸고, 되돌아와도 완전하지는 않다. |
| `schwietert2020_redox_activity_vs_electrochemical_stability` | Schwietert et al. 2020 | Clarifying the relationship between redox activity and electrochemical stability in solid electrolytes | Li₆PS₅Cl은 골격을 유지한 (탈)리튬화로 먼저 산화·환원되고, 그 전압이 만드는 1.16 V 창이 실측 1.25 V와 맞는다. |
| `zhu2020_air_stable_se_design_principles` | Zhu · Mo 2020 | Materials Design Principles for Air‐Stable Lithium/Sodium Solid Electrolytes | Li₃PO₄ 형성 구동력이 thiophosphate 수분 민감성의 근원이고, Li 황화물 중 수분과 환원에 함께 안정한 조성은 없다. |
| `schwietert2021_intrinsic_vs_decomposition_window_sse` | Schwietert et al. 2021 | First-Principles Prediction of the Electrochemical Stability and Reaction Mechanisms of Solid-State Electrolytes | 대부분의 고체전해질에서 골격을 유지한 채 Li를 넣고 빼는 고유 창이 분해 창보다 넓고, hull 모양이 상분리와 고용체를 가른다. |
| `banik2022_substitutions_oxidative_stability_argyrodite` | Banik et al. 2022 | Can substitutions affect the oxidative stability of lithium argyrodite solid electrolytes? | P를 Si/Ge로, Cl을 I로 바꾸는 치환은 VBM을 황 상태가 차지하는 구조를 바꾸지 못해 아지로다이트의 산화 안정성을 거의 바꾸지 못한다. |
| `gilgonzalez2022_synergistic_cl_constricted_esw` | Gil-González et al. 2022 | Synergistic effects of chlorine substitution in sulfide electrolyte solid state batteries | Cl 분해산물의 큰 반응 변형이 구속 아래 분해를 억제해 창을 넓히고, 덴드라이트 억제에는 적당히 불안정한 LPSCl1.0이 낫다. |
| `wang2022_sulfide_thermal_stability_th_descriptor` | Wang et al. 2022 | Improving thermal stability of sulfide solid electrolytes: An intrinsic theoretical paradigm | 밀봉 석영관 황 석출 관찰로 Li₆PS₅Cl이 가장 안정함을 보였고, 조성 가중 결합에너지 서술자 Th′가 그 서열을 재현했다. |
| `hyun_han_argyrodite_moisture_degradation_design_principles` | Hyun et al. 2025 | Elucidation of degradation mechanism of a Li-argyrodite solid electrolyte against moisture and proposal of design principles for robust stability | LPSCl(001)의 H₂S 생성은 H₂O 해리가 속도를 정하고, S 비결합 3p를 지우는 V·Mo·W나 S–S를 만드는 Bi가 이 단계를 억제한다. |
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
