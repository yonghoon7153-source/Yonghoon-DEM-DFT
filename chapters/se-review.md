# 분야 지도와 리뷰

전해질 · 계면 · 장 `se-review` · 논문 23편 · 읽기 카드 23편

> 분야 전체를 한 번에 잡는 리뷰와 필독 문헌.

## 장 서문 — 고체전지의 병목은 전도도에서 계면으로 옮겨 갔다

*읽기 카드 23편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01*

여러 리뷰는 고체전해질의 bulk 전도도가 충분히 올라왔고 남은 병목이 계면이라고 본다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Liang et al. 2026 (`liang2026_interface_bottleneck_solid_state_batteries`)]

황화물의 열역학 창이 좁다는 데는 계산 리뷰들이 대체로 일치하지만, 계산 창과 계면 반응에너지를 실제 셀에서 어떻게 읽을지는 아직 갈린다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`); Wang et al. 2025 (`wang2025_ai_ecosystems_electrolyte_interface_ssb`); Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`)]

실린 글의 대부분은 자체 계산이나 실험 없이 문헌을 엮은 리뷰라서, 검토 측은 수치를 원전에서 다시 확인해야 한다고 본다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Kansara et al. 2026 (`kansara2026_experiment_computation_integration_assb_review`); Zhang et al. 2026 (`zhang2026_ai_cross_scale_simulation_li_battery_review`)]

### 무엇이 남은 병목인가

리뷰들은 bulk 전도도를 올리는 경쟁이 사실상 끝났고 이제 계면이 병목이라고 본다. Famprikis et al. 2019는 Li⁺ 상온 전도도가 10 mS/cm 수준에 이르러 액체 전해질과 대등해졌다고 적었다. Kim et al. 2021이 인용한 황화물 셀의 전체 저항은 350–450 Ω cm²로, 상용 LIB의 10–25 Ω cm²보다 한 자릿수 이상 크다. Banerjee et al. 2020은 고출력 전고체전지의 병목을 양극 전하이동 저항으로 진단했다. Liang et al. 2026은 이제 과제가 Li를 통하는 물질을 찾는 것이 아니라 수천 사이클을 견디는 계면을 설계하는 것이라고 본다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Liang et al. 2026 (`liang2026_interface_bottleneck_solid_state_batteries`)]

큰 에너지 이득은 Li 금속 음극을 전제로 하지만, Li 성장을 막는 기준의 평가는 리뷰마다 다르다. Janek · Zeier 2016은 흑연을 둔 채 액체만 바꾸면 무게 에너지가 −10 %로 줄고, Li 금속 음극을 써야 부피 에너지가 +70 % 늘어난다고 어림했다. Famprikis et al. 2019는 대부분의 무기 Li 고체전해질에서 임계전류밀도가 0.3 mA/cm² 이하이고 목표는 3–10 mA/cm²라고 적었다. 전단탄성률로 Li 성장을 막는다는 Monroe–Newman 기준을 Famprikis et al. 2019는 무기 고체전해질에 적용되지 않는다고 판정했고, Alharbi 2026은 필요하지만 충분하지 않다고 적었다. Kim et al. 2021은 LiPON을 빼면 거의 모든 무기 SE에서 dendrite가 관찰됐다고 적었다. [근거: Janek · Zeier 2016 (`janek2016_solid_future_battery_development`); Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Alharbi 2026 (`alharbi2026_coupled_design_ultrathin_composite_se_review`)]

### 좁은 창은 무엇을 뜻하나

황화물 고체전해질의 열역학 창이 좁다는 데는 계산 리뷰들이 일치한다. Nolan et al. 2018은 Li₃PS₄, Li₇P₃S₁₁, Li₆PS₅Cl이 1.7 V에서 환원되고 2.4 V에서 산화된다고 정리했다. Banerjee et al. 2020은 LPSCl이 2.3 V부터, Kim et al. 2021은 Li₆PS₅Cl이 2.01 V에서 산화 분해한다는 계산을 옮겼다. Nolan et al. 2018, Banerjee et al. 2020, Xiao et al. 2020은 CV로 보고된 넓은 창을 반응 면적이 작은 전극에서 분해 전류가 작게 잡힌 결과로 본다. Nolan et al. 2018과 Fan 2026은 그런데도 셀이 도는 이유를 분해산물이 만든 계면층에서 찾는다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Fan 2026 (`fan2026_sulfide_assb_stability_review_ECERD2600097`)]

계산 창이 실제 셀의 한계와 맞는지는 리뷰마다 답이 다르다. Xiao et al. 2020은 실험을 제대로 쟀을 때 전압 한계가 계산과 정량으로도 맞았다고 채점했다. 반면 Dutra et al. 2025와 Kim et al. 2021은 분해가 (탈)리튬화 중간상을 거치는 간접 경로라서 실제 창이 더 넓다는 결과를 옮겼다. He et al. 2019의 검토 측은 Schwietert 2020을 들어 band-edge 창은 반대로 분해창을 2–3배 과대평가한다고 본다. Kansara et al. 2026은 계산법이 다르면 ESW를 서로 바꿔 쓸 수 없고 비교용 지표로 읽어야 한다고 정리했다. [근거: He et al. 2019 (`he2019_dft_for_battery_materials_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`); Kansara et al. 2026 (`kansara2026_experiment_computation_integration_assb_review`)]

### 계면은 무엇으로 버티나

리뷰들은 계면이 버티는지를 이온은 통하고 전자는 막는 층이 생기는가로 판정한다. Nolan et al. 2018, Xiao et al. 2020, Miao et al. 2023은 계면을 본질적으로 안정한 것, 혼합전도 층이 계속 자라는 것, 자기제한되는 SEI형의 세 유형으로 나눴다. He et al. 2023은 Li 금속과 만난 Li₃MX₆ 할라이드는 M⁰로 환원되어 혼합전도 계면이 계속 자라고, Li₆PS₅X는 자기제한 SEI를 만든다고 정리했다. Banerjee et al. 2020은 산화물 양극과 황화물 SE가 접촉만으로도 반응한다고 적었다. Xiao et al. 2020은 황화물과 산화물 양극의 반응 구동력을 >300 meV/atom으로 정리했다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`); Miao et al. 2023 (`miao2023_role_of_interfaces_solid_state_batteries`)]

코팅이 효과를 내는 이유를 리뷰들은 높은 이온 전도보다 분해 억제와 낮은 전자 전도에서 찾는다. Nolan et al. 2018은 코팅의 역할을 공간전하층 억제가 아니라 계면 분해 억제로 다시 해석했다. Banerjee et al. 2020은 대부분의 산화물 코팅이 4 V 위에서 불안정한데도 오래 버티는 이유를 낮은 전자 전도에서 찾았다. Liang et al. 2026은 Li₃PO₄의 σ가 ~10⁻⁶ S cm⁻¹이지만 5–10 nm 두께라서 저항 기여가 작다고 적었다. Pandey et al. 2026의 검토 측은 금속성 MXene 인터레이어는 전자 차단층이 될 수 없다고 보고, 유일한 황화물 성공 사례에서 MXene이 절연성 Li₂TiO₃로 바뀐 점을 같은 방향으로 읽는다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Liang et al. 2026 (`liang2026_interface_bottleneck_solid_state_batteries`); Pandey et al. 2026 (`pandey2026_mxene_ion_conducting_interfaces_ssb_review`)]

### 무엇이 전도도를 정하나

아지로다이트의 빠른 전도를 할라이드와 S²⁻가 자리를 섞는 음이온 무질서로 설명하는 데는 리뷰들이 일치한다. Bai et al. 2020과 He et al. 2023은 무질서가 cage 사이 점프를 켜고, S²⁻보다 큰 I⁻는 섞이지 않는다고 적었다. He et al. 2023은 de Klerk 2016을 따라 Cl이 두 자리에 1:3으로 나뉠 때 전도도가 가장 높다고 옮겼고, 검토 측은 중간 무질서에 최적이 있다는 데까지만 인용하라고 본다. Wu et al. 2026이 옮긴 MLIP 연구는 Li₆PS₅Cl의 음이온 무질서 최적창을 37.5 – 50 %로 제시했다. Nosrati et al. 2026은 Kraft 2017을 따라 분극률이 큰 음이온이 Ea를 낮추지만 전지수 σ₀도 함께 낮춘다며, 강성을 최소화하지 말고 최적화해야 한다고 정리했다. [근거: Bai et al. 2020 (`bai2020_argyrodite_review_progress`); He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`); Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`); Nosrati et al. 2026 (`nosrati2026_anion_engineering_sulfide_se_review`); Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`)]

같은 조성의 전도도가 출처마다 다르게 실려 있다. Nosrati et al. 2026의 비교표는 우리 modelc와 같은 명목 조성인 Li₅.₄PS₄.₄Cl₁.₆을 20.2 mS cm⁻¹로 실었지만, 검토 측은 Adeli 2019가 같은 조성을 LiCl 석출과 함께 3.3 mS cm⁻¹로 보고했다고 짚었다. Li₆PS₅I는 Bai et al. 2020에 ~10⁻⁷ S/cm로, He et al. 2023의 SI 표에는 2.2×10⁻⁴ S cm⁻¹로 실렸다. Famprikis et al. 2019도 임피던스로 얻은 σ와 Ea가 연구그룹 사이에서 약 한 자릿수 벌어진다고 경고했다. He et al. 2023의 검토 측은 압력 조건이 세 행에만 적힌 SI 표에서는 같은 원 출처 안에서만 값을 비교하라고 본다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Bai et al. 2020 (`bai2020_argyrodite_review_progress`); He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`); Nosrati et al. 2026 (`nosrati2026_anion_engineering_sulfide_se_review`)]

### 계산을 어디까지 믿나

MLIP은 AIMD의 크기와 시간 한계를 넘게 해 주지만, 학습 오차가 낮다고 수송값이 검증되지는 않는다. Nolan et al. 2018은 AIMD가 보통 600 K 이상에서 돌아 실온 전도도 외삽 오차가 두 자릿수까지 커질 수 있다고 적었다. Dutra et al. 2025는 AIMD가 보통 <500 ions와 수백 ps에 머문다고 적었다. Wu et al. 2026은 범용 uMLIP의 힘 RMSE를 40–80 meV/Å 수준으로 옮기면서도, 낮은 RMSE가 동역학 물성의 정확도를 보장하지 않는다고 못박았다. Oginni et al. 2026은 ML 모델이 학습 범함수의 편향을 상속한다고 적고, 최근 연구가 힘 오차보다 이온전도도 같은 관측량으로 검증한다고 정리했다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`); Kansara et al. 2026 (`kansara2026_experiment_computation_integration_assb_review`); Oginni et al. 2026 (`oginni2026_computational_design_review`); Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`)]

원자 계산을 셀 거동까지 잇는 고리는 아직 구현이 아니라 제안 단계다. Wang et al. 2025는 SSB 분야에 AI, 계산, 실험을 잇는 폐루프 인프라가 아직 없다고 적었다. Zhang et al. 2026은 MLP 결과를 상위 모델로 넘길 때 불확실도와 민감도를 함께 보고하고 추적자 확산도와 화학 확산계수를 구분하라고 적었지만, 어느 플랫폼도 모든 검증 단계를 마치지 않았다고 스스로 밝혔다. Kansara et al. 2026의 검토 측도 닫힌 고리가 실제로 구현됐다는 주장의 근거가 약하다고 본다. Zhang et al. 2026의 구분에 따르면 우리 UMA-MD의 D와 σ도 연속체 입력으로 그대로 넘길 수 없다. [근거: Wang et al. 2025 (`wang2025_ai_ecosystems_electrolyte_interface_ssb`); Kansara et al. 2026 (`kansara2026_experiment_computation_integration_assb_review`); Zhang et al. 2026 (`zhang2026_ai_cross_scale_simulation_li_battery_review`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 무기 Li SE의 상온 Li⁺ 전도도 수준 | 10 mS/cm | Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`) |
| 황화물 전고체 셀의 전체 저항 | 350–450 Ω cm² | Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`) |
| 황화물 SE의 계산 환원 전위(Li₆PS₅Cl 등) | 1.7 V | Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`) |
| LPSCl의 계산 산화 개시 전압 | 2.3 V | Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`) |
| 황화물과 산화물 양극의 반응 구동력 | >300 meV/atom | Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`) |
| 무기 Li SE의 임계전류밀도(상온) | ≤ 0.3 mA/cm² | Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`) |
| Li 금속 음극 SSB의 부피 에너지 변화(어림) | +70 % | Janek · Zeier 2016 (`janek2016_solid_future_battery_development`) |
| 범용 uMLIP의 힘 RMSE(분포 안 시험셋) | 40–80 meV/Å | Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`) |

### 아직 열린 문제

- 열역학 반응에너지가 계면이 부동태로 멈출지, 얼마나 빨리 자랄지까지 순서짓는지는 답이 없다. Wang et al. 2025의 검토 측은 세 분류의 반응에너지 범위가 겹친다고 보고, Wu et al. 2026은 열화의 속도와 최종 형태를 운동학 인자가 지배한다고 적었다. [근거: Wang et al. 2025 (`wang2025_ai_ecosystems_electrolyte_interface_ssb`); Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`)]
- 할라이드 치환이 황화물의 산화 한계를 올리는지는 정리되지 않았다. Nosrati et al. 2026은 above 4.8 V vs Li⁺/Li까지 오른다고 적었지만 같은 리뷰의 다른 쪽은 열역학 상한을 ≈1.6–2.3 V로 적었다. 우리 grand-potential onset은 comp1과 modelc 모두 2.256 V로, 할라이드 치환이 산화 한계를 올린다는 서술과 맞지 않는다. [근거: Nosrati et al. 2026 (`nosrati2026_anion_engineering_sulfide_se_review`)]
- Monroe–Newman 기준을 대신할 Li 성장 판정 지표는 정해지지 않았다. Alharbi 2026은 풀셀 CCD를 주된 서술자로 쓰자고 제안했고, Kim et al. 2021은 입계, 기공, 전자전도, 파괴인성을 실제 변수로 꼽았다. 검토 측은 Famprikis et al. 2019가 파괴인성을 결정 인자로 올려놓고 값은 하나도 주지 않았다고 본다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Alharbi 2026 (`alharbi2026_coupled_design_ultrathin_composite_se_review`)]
- 우주 임무 조건에서 전고체전지가 얼마나 버티는지는 비행 자료로 확인되지 않았다. 제트추진연구소 평가팀은 2017년 전고체를 장기 개발 대상으로 분류했고, Yost 외 2026은 국제우주정거장 시험 기간을 434일로 적었지만 셀 온도나 용량 유지율은 제시하지 않았다. [근거: Energy Storage Technologies for Future … (`nasa_jpl_d101146_energy_storage`); Yost · Kempa · Burkhard 외 2026 (`yost2026_nasa_smallsat_soa_power`)]

### 먼저 읽을 논문

1. Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`) — 이온수송, 전기화학 안정성, 역학, 공정의 네 기둥으로 분야의 축을 세운 리뷰라서, 수치 출처가 아니라 틀로 먼저 읽는다.
2. Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`) — 계면 계산의 네 층이 각각 무엇의 상한과 하한인지 밝히고 실험과 대조해, 계산 창과 분해산물을 읽는 기준을 준다.
3. Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`) — 황화물 전고체전지의 양극과 음극 계면을 화학, 전기화학, 물리 접촉, 기계의 네 갈래로 나누고 코팅 요건까지 한곳에 모았다.
4. He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`) — 아지로다이트 전도도를 자리 무질서로 설명하는 계보를 정리했고, 검토 측이 원전과 대조해 옮김이 정확하다고 확인한 대목이 있다.
5. Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`) — 원자단위 계산 문헌을 이온전도 기전, 상형성과 안정성, 계면의 세 축으로 정리한 분야 지도라서 계산 쪽 문헌의 자리를 잡아 준다.

## 이 장의 논문 (23편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `nasa_jpl_d101146_energy_storage` |  | Energy Storage Technologies for Future Planetary Science Missions | 외행성 착륙선에는 순항 끝에 남은 에너지가, 화성 궤도선에는 반복 수명이, 헬리콥터에는 이륙할 때의 출력이 전지 선택 기준이 된다. |
| `janek2016_solid_future_battery_development` | Janek · Zeier 2016 | A solid future for battery development | 고체 전지는 다섯 과제를 넘어야 하며, 에너지보다 빠른 동역학이 먼저 개발을 이끌 수 있다고 원문은 내다봤다. |
| `nolan2018_computation_accelerated_design_review` | Nolan et al. 2018 | Computation-Accelerated Design of Materials and Interfaces for All-Solid-State Lithium-Ion Batteries | 황화물 전해질의 열역학적 창은 1.7–2.4 V로 좁고, 전지가 도는 것은 분해산물 계면층이 전자를 막기 때문이라고 정리한 리뷰다. |
| `famprikis2019_fundamentals_inorganic_sse` | Famprikis et al. 2019 | Fundamentals of inorganic solid-state electrolytes for batteries | 상온 전도도는 액체 수준에 이르렀고, 남은 과제는 다중스케일 수송, 계면 안정성, 역학, 공정이라고 정리한 리뷰다. |
| `he2019_dft_for_battery_materials_review` | He et al. 2019 | Density Functional Theory for Battery Materials | 배터리 재료 DFT를 다섯 축으로 정리하고, 에너지 계산에는 PBE보다 SCAN이나 HSE06을 권한다. |
| `bai2020_argyrodite_review_progress` | Bai et al. 2020 | Research progress in Li-argyrodite-based solid-state electrolytes | Li₆PS₅X는 전도도와 연성의 균형이 좋지만, 수분, 고전압 산화, 합성 편차의 약점은 다중 치환과 공정 최적화로 함께 풀어야 한다. |
| `banerjee2020_interfaces_interphases_assb_review` | Banerjee et al. 2020 | Interfaces and Interphases in All-Solid-State Batteries with Inorganic Solid Electrolytes | 황화물 ASSB의 병목을 계면으로 진단하고, 양극과 음극 계면 문제와 코팅 선정 요건을 341편의 문헌으로 정리한 리뷰다. |
| `xiao2020_interface_stability_ssb_review` | Xiao et al. 2020 | Understanding interface stability in solid-state batteries | 계면 안정성은 네 층의 계산 모델로 상한과 하한을 괄호쳐야 하며, 2015–2019년 실험이 그 예측을 상 수준에서 거의 따라잡았다. |
| `kim2021_review_oxide_sulfide_se_interfaces` | Kim et al. 2021 | Solid‐State Li–Metal Batteries: Challenges and Horizons of Oxide and Sulfide Solid Electrolytes and Their Interfaces | 고체전해질 자체 성능은 충분히 올라왔고, 전고체 Li 금속 전지의 성패는 양극과 음극 계면의 분해와 dendrite 제어에 달려 있다. |
| `he2023_halogen_chemistry_solid_electrolytes` | He et al. 2023 | Halogen chemistry of solid electrolytes in all-solid-state batteries | 할로겐 고체전해질 100년 계보를 정리하고, argyrodite의 빠른 전도를 4a/4d 자리 S²⁻/X⁻ 무질서로 설명한 개관 리뷰다. |
| `miao2023_role_of_interfaces_solid_state_batteries` | Miao et al. 2023 | Role of Interfaces in Solid‐State Batteries | 계면을 세 층위로 나누고 접촉, 안정성, 부피변화 문제를 코팅, 버퍼층, 압력 해법과 짝지은 비계산 리뷰다. |
| `dutra2025_atomistic_modelling_ml_se_review` | Dutra et al. 2025 | Understanding solid-state battery electrolytes using atomistic modelling and machine learning | 고체전해질 원자단위 계산 문헌을 세 축으로 정리했고, 분해산물 기반 전기화학 창이 관측을 과소평가할 수 있다고 명시했다. |
| `wang2025_ai_ecosystems_electrolyte_interface_ssb` | Wang et al. 2025 | Toward AI ecosystems for electrolyte and interface engineering in solid-state batteries | SSB 전해질·계면 설계의 AI 활용을 세 양식으로 정리했지만, AI 생태계는 제안 단계이고 CEI 조건 대부분에는 측정량이 없다. |
| `alharbi2026_coupled_design_ultrathin_composite_se_review` | Alharbi 2026 | Coupled Design Principles for Ultrathin Composite Solid Electrolytes: Reconciling Transport, Mechanics, and Interfacial Chemistry in All-Solid-State Lithium Batteries | 초박형 복합 전해질은 수송, 역학, 계면, 제조가 서로 묶여 따로 최적화할 수 없다는 틀을 세운 미심사 리뷰다. |
| `fan2026_sulfide_assb_stability_review_ECERD2600097` | Fan 2026 | Stability Issues in Sulfide-Based All-Solid-State Batteries: From Material Properties to Electrode Interfaces | 황화물 전고체전지의 안정성 문제는 단일 재료 결함이 아니라 화학, 전기화학, 열, 기계 인자의 결합 효과이고, 해법은 고유 안정성과 동적 계면 조절에 있다. |
| `kansara2026_experiment_computation_integration_assb_review` | Kansara et al. 2026 | Integration of experimental insights and computational modeling for all-solid-state batteries | 계산과 실험을 닫힌 고리로 묶는 방법 지도이며, 실린 수치는 원 논문으로 거슬러 확인해야 한다. |
| `liang2026_interface_bottleneck_solid_state_batteries` | Liang et al. 2026 | Overcoming the Interface Bottleneck in Solid‐State Batteries: Electrolyte Design, Interface Engineering, and Computational Discovery | 세 계열 무기 고체전해질을 계면이라는 렌즈로 다시 정리하고, 계산 도구는 소개에 그친 종설이다. |
| `nosrati2026_anion_engineering_sulfide_se_review` | Nosrati et al. 2026 | Anion Engineering of Sulfide Solid Electrolytes: From Fundamentals to High‐Performance All‐Solid‐State Batteries | 단일 음이온 치환은 한 성질을 올리고 다른 성질에서 손해를 보며, 기능을 나눠 맡기는 공도핑이 그 손해를 피한다고 원문은 정리했다. |
| `oginni2026_computational_design_review` | Oginni et al. 2026 | Computational design of quantum and functional materials for next generation electronic and energy technologies | DFT, beyond-DFT, MD·MC, ML, 양자컴퓨팅을 정확도와 비용의 계층으로 묶었지만 정량 비교와 방법 파라미터는 없는 개관 리뷰다. |
| `pandey2026_mxene_ion_conducting_interfaces_ssb_review` | Pandey et al. 2026 | Two‐Dimensional MXenes for Ion‐Conducting Interfaces in Solid‐State Energy Storage Systems | MXene을 고분자 전해질 충전재, 금속 음극 계면층, 다가 이온 숙주로 묶은 리뷰지만 무기 SSE의 1차 근거는 얇다. |
| `wu2026_ml_driven_electrolyte_interface_design_review` | Wu et al. 2026 | Machine Learning‐Driven Design of Electrolytes and Interfaces for Solid‐State Lithium Batteries: Progress and Outlook | 고체 리튬전지 전해질과 계면의 ML 연구를 정리하며, 정적 계면에너지만으로는 계면 품질을 판정할 수 없다고 주장한 리뷰다. |
| `yost2026_nasa_smallsat_soa_power` | Yost · Kempa · Burkhard 외 2026 | State-of-the-Art Small Spacecraft Technology | 상용 리튬이온 셀은 여러 임무에 쓰였지만, 보고서가 전고체전지의 비행 근거로 인용한 것은 국제우주정거장 시험 한 건이다. |
| `zhang2026_ai_cross_scale_simulation_li_battery_review` | Zhang et al. 2026 | AI-Driven Cross-Scale Simulation of Lithium Batteries | AI로 원자에서 셀까지 잇는 사례를 184 편으로 정리했고, 쓸모 있는 것은 사례보다 불확실도와 정의에 관한 규율이다. |
