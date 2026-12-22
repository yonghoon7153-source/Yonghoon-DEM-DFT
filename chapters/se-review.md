# 분야 지도와 리뷰

전해질 · 계면 · 장 `se-review` · 논문 26편 · 읽기 카드 26편

> 분야 전체를 한 번에 잡는 리뷰와 필독 문헌.

## 장 서문 — 고체전해질의 병목은 전도도에서 계면으로 옮겨 갔다

*읽기 카드 25편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

무기 고체전해질 리뷰들은 상온 전도도가 액체 전해질과 대등해졌고, 남은 병목은 계면과 역학이라는 데 대체로 모인다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Liang et al. 2026 (`liang2026_interface_bottleneck_solid_state_batteries`)]

황화물 전해질의 열역학 안정창은 좁고, 셀이 도는 것은 분해산물 계면상이 전자를 막기 때문이라는 설명도 공유된다. 그러나 계산한 창을 최악의 경우로 읽을지, 실제 창을 과소평가한 값으로 읽을지는 리뷰마다 갈린다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`); Fan 2026 (`fan2026_sulfide_assb_stability_review_ECERD2600097`)]

리뷰에 실린 수치는 거의 모두 2차 인용이고, 같은 조성에서도 값이 엇갈린다. 그래서 계산 결과를 셀 수준으로 넘기기 전의 검증 규율이 최근 리뷰들의 새 쟁점이 되었다. [근거: He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`); Kansara et al. 2026 (`kansara2026_experiment_computation_integration_assb_review`); Nosrati et al. 2026 (`nosrati2026_anion_engineering_sulfide_se_review`); Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`); Zhang et al. 2026 (`zhang2026_ai_cross_scale_simulation_li_battery_review`)]

### 병목은 계면이다

2019년 이후 리뷰들은 bulk 전도도를 올리는 경쟁이 사실상 끝났다고 본다. Famprikis et al. 2019는 상온 거시 전도도가 Li⁺에서 10 mS/cm 수준에 이르렀다고 적었다. 이 값은 액체 전해질의 ~10 mS/cm와 대등하다. 그런데 Kim et al. 2021이 인용한 β-Li3PS4 황화물 셀의 전체 저항은 350–450 Ω cm²로, 상용 LIB의 10–25 Ω cm²보다 한 자릿수 이상 크다. Banerjee et al. 2020은 고출력 전고체전지의 병목으로 양극 전하이동 저항을 꼽고, 새 SE는 전도도보다 전극 계면 성질로 먼저 걸러야 한다고 적었다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`)]

계면을 나누는 방식은 리뷰마다 다르다. Miao et al. 2023은 계면을 SE 내부 입계, 복합전극 내부, 전극과 분리막·집전체 사이의 세 층위로 나눴다. Wang et al. 2026은 결정립계, 입자 접촉, SEI와 CEI를 유한 폭으로 진화하는 경계 상간 하나로 묶었다. Liang et al. 2026은 계면 분해, 스트리핑 보이드, 양극 상호확산을 서로 이어진 파손 연쇄로 정리했다. 더 앞서 Janek & Zeier 2016은 큰 에너지 이득이 Li 금속 음극에서만 나온다고 어림했지만, 검토 측은 그 숫자들이 입력 없는 어림이라 과제 틀로만 인용할 수 있다고 본다. [근거: Miao et al. 2023 (`miao2023_role_of_interfaces_solid_state_batteries`); Wang et al. 2026 (`wang2026_boundary_interphases_ssb_review`); Liang et al. 2026 (`liang2026_interface_bottleneck_solid_state_batteries`); Janek · Zeier 2016 (`janek2016_solid_future_battery_development`)]

### 안정창은 얼마나 좁나

계산 리뷰들은 황화물 SE가 좁은 전압 구간에서만 열역학적으로 안정하다는 데 일치한다. 다만 인용한 한계값은 리뷰마다 조금씩 다르다. Nolan et al. 2018은 Li₃PS₄, Li₇P₃S₁₁, Li₆PS₅Cl의 창을 1.7 V에서 2.4 V까지로 정리했다. Li₆PS₅Cl의 산화 개시는 Banerjee et al. 2020에 2.3 V로, Kim et al. 2021에 2.01 V로 실렸다. 검토 측은 계산 창의 표에 grand-potential과 stoichiometry 방법이 섞여 있으므로 창을 단일 숫자가 아닌 범위로 인용해야 한다고 본다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`)]

창을 어떻게 읽을지는 값보다 크게 갈린다. Xiao et al. 2020은 grand-potential 창을 동역학 안정화가 없는 최악 시나리오로, topotactic 추출 전압을 최선 시나리오로 두었다. 같은 리뷰는 실험값이 그 두 값 사이에 떨어져야 한다고 적었다. Dutra et al. 2025는 Schwietert 2020과 2021을 들어 hull 기반 창이 관측을 과소평가할 수 있다고 적었다. 반대 방향으로 검토 측은 He et al. 2019의 HOMO/LUMO band-edge 창이 실제 분해창을 과대평가한다고 보며, Nolan et al. 2018과 Xiao et al. 2020은 보고된 넓은 CV 창을 반응면적이 작은 전극 배치의 산물로 보았다. [근거: Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`); He et al. 2019 (`he2019_dft_for_battery_materials_review`); Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`)]

### 계면 반응과 계면상

리뷰들은 황화물과 산화물 양극이 접촉만으로도 반응할 구동력이 크다는 데 일치한다. Xiao et al. 2020은 S와 O의 교환과 Li₃PO₄ 형성으로 >300 meV/atom의 구동력이 생긴다고 적었다. Nolan et al. 2018은 Zhu 2016 계산을 인용해 Li₃PS₄와 LiCoO₂의 ΔH_D를 −0.41 eV/atom으로 적었다. Banerjee et al. 2020도 같은 계산을 옮기며, 탈리튬된 Li₀.₅CoO₂와의 반응이 더 음으로 간다고 적었다. 우리 comp1|LiCoO₂ 값 −0.3227 eV/atom은 계와 hull 세대가 달라 −0.41과 나란히 비교하지 않으며, 대조는 원출처 Table S2의 −339 meV/atom으로 한다. [근거: Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`)]

리뷰들은 그런데도 셀이 도는 이유를 계면상의 전자 성격에서 찾는다. Nolan et al. 2018과 Xiao et al. 2020은 계면을 안정형, 혼합전도 계면상(MCI)을 만드는 유형, 전자를 막는 SEI를 만드는 유형의 셋으로 나눴다. Famprikis et al. 2019도 계속 자라는 MCI를 최악으로 분류했다. Fan 2026은 황화물의 전기화학 안정성을 고유 열역학이 아니라 계면반응이 지배하는 kinetic 안정성으로 정리했다. 같은 산물의 해석도 갈린다. 우리는 Li₃P를 전자 누설 산물로 판정해 왔지만, Xiao et al. 2020은 Li₃PO₄/Li와 LiPON/Li 계면에서 Li₃P를 부동태 산물로 쓴다. [근거: Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`); Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Fan 2026 (`fan2026_sulfide_assb_stability_review_ECERD2600097`)]

### 역학과 Li 침투

리뷰들은 탄성률 기준만으로는 Li 침투를 막을 수 없다는 쪽으로 모인다. Famprikis et al. 2019는 Monroe–Newman 기준이 무기 SE에는 적용되지 않는다고 판정했다. Alharbi 2026은 이 기준을 필요하지만 충분하지 않은 조건으로 보았다. 그 대신 실패를 핵생성, 전파, 손상 누적의 세 단계로 나눴다. 황화물의 탄성률도 출처마다 갈려, Bai et al. 2020은 argyrodite의 Young's modulus를 22.1–30.0 GPa로 실었다. 반면 검토 측은 Kim et al. 2021 SI의 E 92–100 GPa를 outlier로 보고, 그 표에서는 연성 결론만 가져다 쓸 수 있다고 본다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Alharbi 2026 (`alharbi2026_coupled_design_ultrathin_composite_se_review`); Bai et al. 2020 (`bai2020_argyrodite_review_progress`); Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`)]

임계전류밀도(CCD)는 목표에 한참 못 미치고, 시험 조건이 달라 리뷰끼리 견주기도 어렵다. Famprikis et al. 2019는 대부분의 무기 Li SE에서 CCD가 0.3 mA/cm² 이하이고 목표는 3–10 mA/cm²라고 적었다. Liang et al. 2026이 옮긴 Li/Li₆PS₅Cl/Li의 임계 스트리핑 전류는 0.2 mA cm⁻²다. Wang et al. 2026은 DPF로 처리한 LPSCl의 CCD가 3.4 mA cm⁻²를 넘었다고 적었다. 같은 리뷰는 온도, 적층압, 전류 계단, 전극이 제각각이어서 CCD끼리 직접 비교할 수 없다고 밝혔다. [근거: Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`); Liang et al. 2026 (`liang2026_interface_bottleneck_solid_state_batteries`); Wang et al. 2026 (`wang2026_boundary_interphases_ssb_review`)]

### 전도도 값과 검증

아지로다이트의 전도도는 음이온 자리 무질서가 켠다는 설명이 공유되지만, 같은 조성의 값은 리뷰마다 다르다. Bai et al. 2020과 He et al. 2023은 halide와 S²⁻가 4a와 4d 자리에 섞이면 inter-cage 점프가 켜진다고 적었다. Li₅.₅PS₄.₅Cl₁.₅는 Bai et al. 2020에 10 mS/cm로, He et al. 2023의 같은 논문 안 비교에 6.41×10⁻³ S cm⁻¹로 실렸다. Nosrati et al. 2026의 Table 1은 Li₅.₄PS₄.₄Cl₁.₆을 20.2 mS cm⁻¹로 실었다. 검토 측은 같은 명목 조성을 Adeli 2019가 LiCl 석출과 함께 3.3 mS cm⁻¹로 보고했다고 짚었다. [근거: Bai et al. 2020 (`bai2020_argyrodite_review_progress`); He et al. 2023 (`he2023_halogen_chemistry_solid_electrolytes`); Nosrati et al. 2026 (`nosrati2026_anion_engineering_sulfide_se_review`)]

계산과 셀을 잇는 최근 리뷰들은 MLIP 결과를 그대로 넘기지 말라는 규율을 세운다. Wu et al. 2026은 범용 uMLIP의 힘 RMSE를 40–80 meV/Å 수준으로 적었다. 같은 리뷰는 낮은 RMSE가 동역학 물성의 정확도를 보장하지 않는다고 못박았다. Zhang et al. 2026은 추적자 확산도와 화학 확산계수를 구분하라고 적었고, 어느 플랫폼도 모든 검증 단계를 마치지 않았다고 스스로 밝혔다. 검토 측은 Kansara et al. 2026이 제안한 닫힌 고리도 끝까지 돈 사례가 없다고 보며, 우리 UMA-MD의 D와 σ도 연속체 입력으로 그대로 넘길 수 없다. [근거: Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`); Zhang et al. 2026 (`zhang2026_ai_cross_scale_simulation_li_battery_review`); Kansara et al. 2026 (`kansara2026_experiment_computation_integration_assb_review`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li⁺ 고체전해질 상온 거시 전도도 | 10 mS/cm | Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`) |
| 황화물 SE 계산 산화 전위 | 2.4 V | Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`) |
| LPSCl 산화 개시 전압(grand potential) | 2.3 V | Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`) |
| β-Li3PS4 황화물 셀 전체 저항 | 350–450 Ω cm² | Kim et al. 2021 (`kim2021_review_oxide_sulfide_se_interfaces`) |
| 무기 Li SE 임계전류밀도(상온) | ≤ 0.3 mA/cm² | Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`) |
| argyrodite LPSX Young's modulus | 22.1–30.0 GPa | Bai et al. 2020 (`bai2020_argyrodite_review_progress`) |
| Li₅.₄PS₄.₄Cl₁.₆ 다른 보고 전도도 | 3.3 mS cm⁻¹ | Nosrati et al. 2026 (`nosrati2026_anion_engineering_sulfide_se_review`) |
| 범용 uMLIP 힘 RMSE | 40–80 meV/Å | Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`) |

### 아직 열린 문제

- 계산한 황화물 안정창을 최악 시나리오로 읽을지, 실제 창의 과소평가로 읽을지 정해지지 않았다. Xiao et al. 2020은 실험값이 grand-potential 창과 topotactic 창 사이에 떨어져야 한다고 보았다. Dutra et al. 2025는 간접 분해 경로 때문에 실제 창이 더 넓을 수 있다고 적었다. [근거: Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`); Dutra et al. 2025 (`dutra2025_atomistic_modelling_ml_se_review`)]
- 할라이드 치환이 산화 한계를 올리는지는 엇갈린다. Nosrati et al. 2026은 산화 한계가 above 4.8 V vs Li⁺/Li까지 오른다고 적었다. 그러나 같은 리뷰는 LPSCl 등의 열역학 상한을 ≈1.6–2.3 V로 적었다. 우리 grand-potential onset은 comp1과 modelc 모두 2.256 V이고 VBM도 모두 S 3p여서, 원문 서술과 맞지 않는다. [근거: Nosrati et al. 2026 (`nosrati2026_anion_engineering_sulfide_se_review`)]
- 계면상이 부동태로 멈추는지, 얼마나 빨리 자라는지는 계산으로 판정할 방법이 정해지지 않았다. 우리 0 K hull grand-potential 방법은 반응이 일어나는가에만 답한다. 검토 측은 Wang et al. 2025가 실은 분류에서 세 분류의 ΔE_rxn 범위가 겹친다고 본다. 그래서 열역학 반응에너지가 운동학 결과를 순서짓지 못한다고 읽는다. [근거: Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`); Wang et al. 2025 (`wang2025_ai_ecosystems_electrolyte_interface_ssb`)]
- 저온과 우주 환경에서 황화물 전고체 셀의 실증 자료는 비어 있다. 제트추진연구소 평가 보고서에는 가열 없이 방치한 Li₆PS₅Cl 전지를 다시 데웠을 때 용량이 얼마나 회복됐는지 보여 주는 자료가 없다. Yost et al. 2026이 인용한 국제우주정거장 434일 시험에는 셀 온도와 용량 유지율이 없다. [근거: Energy Storage Technologies for Future … (`nasa_jpl_d101146_energy_storage`); Yost · Kempa · Burkhard 외 2026 (`yost2026_nasa_smallsat_soa_power`)]

### 먼저 읽을 논문

1. Famprikis et al. 2019 (`famprikis2019_fundamentals_inorganic_sse`) — 수송, 안정성, 역학, 공정의 네 기둥으로 분야의 축을 정의하므로 다른 리뷰를 읽는 틀이 된다.
2. Nolan et al. 2018 (`nolan2018_computation_accelerated_design_review`) — AIMD와 grand-potential 열역학의 정의, 황화물 창, 계면 세 유형을 한곳에 모았다.
3. Xiao et al. 2020 (`xiao2020_interface_stability_ssb_review`) — 계산 모델을 최악과 최선 시나리오로 줄 세우고, 예측한 분해산물을 실험과 대조한다.
4. Banerjee et al. 2020 (`banerjee2020_interfaces_interphases_assb_review`) — 양극 계면 반응, CV 창의 과대평가, 코팅 요건을 실험 설계와 함께 정리했다.
5. Wu et al. 2026 (`wu2026_ml_driven_electrolyte_interface_design_review`) — MLIP 정확도 대역과 세 단계 검증, 열역학 너머의 계면 판정 쟁점을 다룬다.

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
