# 분야 지도와 리뷰

전해질 · 계면 · 장 `se-review` · 논문 26편 · 읽기 카드 26편

> 분야 전체를 한 번에 잡는 리뷰와 필독 문헌.

## 장 서문 — 고체전지의 병목은 전도도에서 계면으로 옮겨 갔다

*읽기 카드 26편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-23*

황화물 고체전해질의 병목이 벌크 전도도에서 전극 계면으로 옮겨 갔다는 데 여러 리뷰가 합의한다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Liang et al. 2026 (`liang2026_interface_bottleneck_solid_state_batteries`)]

계산은 황화물의 산화전위가 약 2 V로 좁고, 셀이 도는 이유를 분해산물 계면층에서 찾는다. 그 계면층이 언제 스스로 멈추는지는 아직 예측하지 못한다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Fan 2026 (`fan2026_sulfide_assb_stability_review_ECERD2600097`); Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`)]

검토 측은 거의 모든 리뷰의 수치가 2차 인용이라고 본다. 그래서 값을 쓸 때는 원전으로 돌아가야 한다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`); Kansara et al. 2026 (`kansara2026_experiment_computation_integration_assb_review`); Liang et al. 2026 (`liang2026_interface_bottleneck_solid_state_batteries`)]

### 병목은 어디에 있나

여러 리뷰가 고체전지의 병목을 벌크 전도도에서 계면으로 옮겨 놓았다. Famprikis et al. 2019는 상온 Li⁺ 전도도가 10 mS/cm 수준에 이르러 액체와 대등해졌다고 적었다. Kim et al. 2021이 인용한 β-Li3PS4 셀의 전체 저항은 350–450 Ω cm²이고, 상용 LIB는 10–25 Ω cm²이다. Banerjee et al. 2020과 Xiao et al. 2020도 병목을 계면으로 진단했다. Banerjee et al. 2020은 그중에서도 양극 전하이동 저항을 꼽았다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`)]

에너지 이득과 저온 성능도 음극과 계면 설계에 묶여 있다. Janek and Zeier 2016은 액체만 고체로 바꾸면 무게 에너지가 −10 % 줄고, Li 금속 음극을 써야 부피 에너지가 +70 % 늘어난다고 어림했다. 검토 측은 이 숫자가 입력 없는 어림이라 과제 틀로만 인용할 수 있다고 본다. Lee et al. 2027은 영하 셀에서 병목이 옮겨 다닌 사례를 모았다. 전해질층을 고치면 양극 접촉이 병목이 됐고, 양극 계면을 고치면 전해질 입계가 병목이 됐다. Lee et al. 2027은 율속 단계에 아직 합의가 없다고 적었다. [근거: Janek · Zeier 2016 (`janek2016_solid_future_battery_development`); Lee et al. 2027 (`lee2027_low_temperature_assb_review_se_cathode_anode_strategies`)]

### 열역학 창은 얼마나 좁나

계산 리뷰들은 황화물 전해질의 열역학 창을 2 V 부근의 좁은 구간으로 모은다. Nolan et al. 2018은 Li₃PS₄, Li₇P₃S₁₁, Li₆PS₅Cl이 1.7 V에서 환원되고 2.4 V에서 산화된다고 정리했다. Banerjee et al. 2020은 grand potential로 계산한 Li₆PS₅Cl의 산화 개시를 2.3 V로 옮겼다. Kim et al. 2021은 같은 산화 개시를 2.01 V로 옮겼다. 검토 측은 Kim et al. 2021의 표에 grand-potential과 stoichiometry 방법이 섞여 있다고 본다. 그래서 창은 단일 숫자가 아니라 범위로 인용해야 한다고 본다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`)]

넓게 보고된 창이 측정 배치의 산물이라는 데 세 리뷰가 일치한다. Nolan et al. 2018, Banerjee et al. 2020, Xiao et al. 2020은 반응 면적이 작은 전극으로 잰 CV가 창을 과대평가한다고 적었다. 같은 세 편은 탄소를 섞은 복합전극으로 재면 계산과 맞는 분해가 보인다고 적었다. 반대 방향의 단서도 있다. Dutra et al. 2025는 hull 기반 창이 운동학과 간접 경로를 빼서 관측을 과소평가할 수 있다고 적었다. Kim et al. 2021은 중간상을 거치는 경로가 실험 창 ~1.25 V와 맞는다는 계산을 인용했다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`)]

### 계면상은 막는가 자라는가

Li 금속 계면의 운명은 계면상이 전자를 막는지에 따라 갈린다는 분류를 여러 리뷰가 공유한다. Nolan et al. 2018, Xiao et al. 2020, Miao et al. 2023은 계면을 세 유형으로 나눴다. 첫째는 안정 계면, 둘째는 혼합전도 계면상(MCI), 셋째는 자기제한 SEI다. Famprikis et al. 2019는 MCI를 계속 자라는 최악의 경우로 분류했다. Fan 2026은 황화물의 전기화학 안정성이 고유 열역학이 아니라 계면층이 주는 kinetic 안정성이라고 결론지었다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Miao et al. 2023 (`miao2023_role_of_interfaces_solid_state_batteries`); Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Fan 2026 (`fan2026_sulfide_assb_stability_review_ECERD2600097`)]

최근 리뷰들은 열역학 판정만으로 계면의 운명을 정할 수 없다고 지적한다. Wu et al. 2026은 열화의 속도와 최종 형태를 운동학 인자가 더 지배한다고 적었다. 검토 측은 원전 Guo가 열역학 예측만으로는 불충분하다는 데까지만 말했다고 본다. Wang et al. 2025가 소개한 연구는 열역학 판정이 물질을 불안정으로 오분류해 왔다고 결론지었다. Li₃P의 성격도 엇갈린다. 우리는 Li₃P를 전자 누설 산물로 판정해 왔지만, Xiao et al. 2020은 Li₃PO₄/Li와 LiPON/Li 계면에서 Li₃P를 부동태 산물로 다룬다. [근거: Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`); Wang et al. 2025 (`wang2025_ai_ecosystems_electrolyte_interface_ssb`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`)]

### 아지로다이트 조성과 값

아지로다이트의 빠른 전도를 4a/4d 자리의 음이온 무질서로 설명한다는 데 리뷰들이 일치한다. Bai et al. 2020과 He et al. 2023은 Cl과 Br이 S²⁻와 섞이면서 inter-cage 점프가 켜진다고 적었다. 두 편은 반경이 큰 I는 S²⁻와 섞이지 않는다고 적었다. Cl 과잉 조성 Li₅.₅PS₄.₅Cl₁.₅의 전도도는 Bai et al. 2020에서 10 mS/cm다. He et al. 2023이 옮긴 같은 논문 안 비교에서는 이 조성의 전도도가 6.41×10⁻³ S cm⁻¹다. [근거: Bai et al. 2020 (`bai2020_argyrodite_review_progress`); He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`)]

같은 조성의 값이 리뷰마다 크게 엇갈린다. Li₆PS₅I의 전도도는 Bai et al. 2020에서 ~10⁻⁷ S/cm이고, He et al. 2023의 Table S1에서는 2.2×10⁻⁴ S cm⁻¹이다. Li₅.₄PS₄.₄Cl₁.₆는 Nosrati et al. 2026의 Table 1에 20.2 mS cm⁻¹로 실렸다. Adeli 2019는 같은 명목 조성을 LiCl 석출과 함께 3.3 mS cm⁻¹로 보고했다. 탄성률에서도 검토 측은 Kim et al. 2021의 SI 표에 실린 아지로다이트 값을 outlier로 본다. [근거: Bai et al. 2020 (`bai2020_argyrodite_review_progress`); He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`); Nosrati et al. 2026 (`nosrati2026_anion_engineering_sulfide_se_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`)]

### 계산 도구의 한계

계산 리뷰들은 시간과 크기의 한계를 MLIP으로 넘기자고 권하지만, 검증 기준은 아직 느슨하다. Nolan et al. 2018은 AIMD가 보통 600 K 이상에서 돌아 실온 전도도 외삽 오차가 두 자릿수까지 커질 수 있다고 적었다. Dutra et al. 2025는 AIMD가 <500 ions에 머문다고 적었다. Kansara et al. 2026은 MLIP가 DFT보다 10³–10⁴배 저렴하다고 옮겼다. Wu et al. 2026은 낮은 RMSE가 동역학 물성의 정확도를 보장하지 않는다고 못박았다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`); Kansara et al. 2026 (`kansara2026_experiment_computation_integration_assb_review`); Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`)]

계산값을 다른 척도의 모델로 넘길 때는 그 값이 받는 쪽에서 쓸 수 있는 양인지도 따져야 한다. Zhang et al. 2026은 추적자 확산도와 화학 확산계수를 구분하라고 적었다. 같은 리뷰는 비상관 Nernst–Einstein 추정을 측정 전도도 대신 쓰지 말라고 적었다. Oginni et al. 2026은 ML 모델이 학습 범함수의 편향을 상속한다고 정리했다. He et al. 2019는 production 계산 전에 functional을 검증하라고 권했다. 검토 측은 He et al. 2019의 band-edge 창을 분해 전압의 근거로 쓰지 말라고 본다. [근거: Zhang et al. 2026 (`zhang2026_ai_cross_scale_simulation_li_battery_review`); Oginni et al. 2026 (`oginni2026_computational_design_review`); He et al. 2019 (`he2019_dft_for_battery_materials_review`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 상온 Li⁺ 전도도 도달 수준 | 10 mS/cm | Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`) |
| LPSCl 산화 개시(grand potential) | 2.3 V | Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`) |
| Li₆PS₅Cl DFT 산화 분해전위 | 2.01 V | Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`) |
| 무기 Li SE 임계전류밀도(상온) | ≤ 0.3 mA/cm² | Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`) |
| β-Li3PS4 황화물 셀 전체 저항 | 350–450 Ω cm² | Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`) |
| Li₃PS₄\|LiCoO₂ ΔH_D(닫힌계) | −0.41 eV/atom | Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`) |
| Li₅.₄PS₄.₄Cl₁.₆ 다른 보고 전도도 | 3.3 mS cm⁻¹ | Nosrati et al. 2026 (`nosrati2026_anion_engineering_sulfide_se_review`) |
| 전고체 셀 우주정거장 시험 기간 | 434일 | Yost · Kempa · Burkhard 외 2026 (`yost2026_nasa_smallsat_soa_power`) |

### 아직 열린 문제

- hull 기반 창을 하한으로 읽을지, 계산법마다 다른 비교 지표로만 읽을지 정리되지 않았다. Dutra et al. 2025는 이 창이 관측을 과소평가할 수 있다고 적었다. Kansara et al. 2026은 서술자가 다른 ESW를 서로 바꿔 쓸 수 없다고 정리했다. [근거: Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`); Kansara et al. 2026 (`kansara2026_experiment_computation_integration_assb_review`)]
- 계면상이 부동태로 멈출지, 얼마나 빨리 자랄지는 열역학 계산이 답하지 못한다. 우리 0 K hull grand-potential 방법은 반응이 일어나는지만 답한다. Xiao et al. 2020은 계면상 두께와 핵생성 속도를 원리적으로 맞추지 못한다고 적었다. [근거: Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`)]
- 황화물 입계가 이온 수송을 얼마나 막는지 자료가 거의 없다. Miao et al. 2023은 황화물 입계 효과에 관한 보고가 거의 없다고 적었다. Wang et al. 2026의 경계 표에서 sulfide 행은 하나뿐이다. [근거: Miao et al. 2023 (`miao2023_role_of_interfaces_solid_state_batteries`); Wang et al. 2026 (`wang2026_boundary_interphases_ssb_review`)]
- 영하에서 셀을 제한하는 단계와 극저온 방치 뒤의 회복은 아직 자료가 없다. Lee et al. 2027은 율속 단계에 합의가 없다고 적었다. 제트추진연구소 평가팀 보고서에는 가열 없이 방치한 Li₆PS₅Cl 전지의 회복 자료가 없다. Yost et al. 2026이 인용한 국제우주정거장 시험에는 셀 온도가 적혀 있지 않다. [근거: Lee et al. 2027 (`lee2027_low_temperature_assb_review_se_cathode_anode_strategies`); Energy Storage Technologies for Future … (`nasa_jpl_d101146_energy_storage`); Yost · Kempa · Burkhard 외 2026 (`yost2026_nasa_smallsat_soa_power`)]

### 먼저 읽을 논문

1. Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`) — 수송, 안정창, 역학, 공정의 네 축으로 분야의 기본 개념을 한 번에 세운다.
2. Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`) — AIMD와 grand-potential 창, 계면 반응에너지의 정의와 규약을 한곳에 모았다.
3. Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`) — 계면 계산을 네 층으로 나누고 각 층이 상한인지 하한인지 밝혀 다른 리뷰의 창 값을 읽는 틀이 된다.
4. Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`) — 황화물 전고체전지의 양극과 음극 계면 문제, 코팅 선정 요건을 실험 사례와 함께 정리했다.
5. He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`) — 아지로다이트의 4a/4d 무질서와 Cl 과잉 기전을 설명하고, 값이 리뷰마다 엇갈리는 이유도 드러낸다.

## 이 장의 논문 (26편)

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
| `sagagi2026_na_ssb_defect_interface_engineering_review` | Sagagi et al. 2026 | Defect and Interface Engineering for Enhanced Ion Transport and Stability in Solid State Sodium Batteries | Na 고체전지 성능은 결함, 결정립계, 계면, 기계의 결합이 정하며, 원문은 정량 값 없이 원리와 보고 체크리스트만 낸다. |
| `wang2026_boundary_interphases_ssb_review` | Wang et al. 2026 | Boundary Interphases in Solid‐State Batteries: From Structural Defects to Design Elements | 고체전지의 결정립계, 입자 접촉, SEI와 CEI를 진화하는 경계 상간 하나로 묶고, 해로운 상간을 기능성 상간으로 바꾸는 것을 설계 원리로 제안한 리뷰다. |
| `wu2026_ml_driven_electrolyte_interface_design_review` | Wu et al. 2026 | Machine Learning‐Driven Design of Electrolytes and Interfaces for Solid‐State Lithium Batteries: Progress and Outlook | 고체 리튬전지 전해질과 계면의 ML 연구를 정리하며, 정적 계면에너지만으로는 계면 품질을 판정할 수 없다고 주장한 리뷰다. |
| `yost2026_nasa_smallsat_soa_power` | Yost · Kempa · Burkhard 외 2026 | State-of-the-Art Small Spacecraft Technology | 상용 리튬이온 셀은 여러 임무에 쓰였지만, 보고서가 전고체전지의 비행 근거로 인용한 것은 국제우주정거장 시험 한 건이다. |
| `zhang2026_ai_cross_scale_simulation_li_battery_review` | Zhang et al. 2026 | AI-Driven Cross-Scale Simulation of Lithium Batteries | AI로 원자에서 셀까지 잇는 사례를 184 편으로 정리했고, 쓸모 있는 것은 사례보다 불확실도와 정의에 관한 규율이다. |
| `lee2027_low_temperature_assb_review_se_cathode_anode_strategies` | Lee et al. 2027 | Low-Temperature All-Solid-State Batteries | 영하에서는 느린 이온 이동에 부반응층의 저항과 접촉 손실이 겹치므로, 고체전해질의 전도도만 높여서는 충분하지 않다. |
