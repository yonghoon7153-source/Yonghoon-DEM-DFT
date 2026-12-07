# 건강 예측과 머신러닝

전지 진단 · BMS · 장 `bms-health` · 논문 12편 · 읽기 카드 12편

> SOH · RUL 추정, 형성 데이터와 EIS로 수명 예측, 확률적이고 해석 가능한 ML.

## 장 서문 — 건강 예측 ML은 용량을 맞히지만 열화 모드는 가르지 못한다

*읽기 카드 12편을 엮어 쓴 글 · 항목 30개 중 28개 검증 통과 · 2026-12-07*

여기 모은 연구들은 충방전 곡선, EIS, 형성 데이터에서 SOH와 수명을 얼마나 맞히는지 묻는다. 그 예측을 얼마나 믿고 해석할 수 있는지도 함께 묻는다. [근거: Zhang et al. 2020 (`zhang2020_eis-gpr-capacity-rul`); Roman et al. 2021 (`roman2021_ml-pipeline-soh-estimation-uncertainty`); Kim et al. 2023 (`kim2023_graphite-heterogeneity-lifetime`); Su et al. 2024 (`su2024_drt-soh-health-features`); Rhyu et al. 2025 (`rhyu2025_systematic-feature-design-formation`); Thelen et al. 2024 (`thelen2024_probabilistic-ml-battery-health-review`)]

용량과 수명 예측은 셀 단위나 프로토콜 단위로 나눈 시험에서도 성과를 보고했다. [근거: Zhang et al. 2020 (`zhang2020_eis-gpr-capacity-rul`); Roman et al. 2021 (`roman2021_ml-pipeline-soh-estimation-uncertainty`); Rhyu et al. 2025 (`rhyu2025_systematic-feature-design-formation`)]

검토 측은 어느 논문도 LLI와 LAM 같은 열화 모드를 가르거나 그 불확실성을 내지 않았다고 본다. [근거: Zhang et al. 2020 (`zhang2020_eis-gpr-capacity-rul`); Roman et al. 2021 (`roman2021_ml-pipeline-soh-estimation-uncertainty`); Thelen et al. 2024 (`thelen2024_probabilistic-ml-battery-health-review`); Tao et al. 2025 (`tao2025_nondestructive-degradation-decoupling`); Wang et al. 2025 (`wang2025_interpretable-ml-battery-prognosis`); Sadegh Kouhestani et al. 2022 (`kouhestani2022_phm-solid-state-batteries-perspective`)]

### 무엇을 입력으로 쓰나

EIS를 입력으로 쓴 두 연구는 같은 공개 데이터에서 스펙트럼을 줄이는 방법이 갈린다. Zhang et al. 2020은 등가회로 맞춤의 해가 흔히 유일하지 않다고 보았다. 그래서 스펙트럼 전체를 GPR에 넣고 ARD가 주파수를 고르게 했으며, ARD는 17.80 Hz와 2.16 Hz만 골랐다. Su et al. 2024는 같은 데이터의 다섯 셀에서 DRT feature를 뽑았다. 그 평균 RMSE 0.873 %는 원시 스펙트럼 입력의 0.573 %보다 나빴다. [근거: Zhang et al. 2020 (`zhang2020_eis-gpr-capacity-rul`); Su et al. 2024 (`su2024_drt-soh-health-features`)]

충방전 곡선과 형성 데이터를 쓴 연구들은 진단 사이클을 줄이는 쪽으로 입력을 골랐다. Roman et al. 2021은 IC/DV 분석이 잡음을 키운다고 보고, 미분하지 않은 충전 곡선 상단 구간에서 특징 30개를 만들었다. Kim et al. 2023은 첫 RPT의 dV/dQ stage II ridge 높이 하나를 썼고, 수명과의 Pearson 상관계수는 ρ = 0.82였다. Rhyu et al. 2025는 추가 진단 사이클 없이 형성 마지막 방전 Q^B(V)의 두 차분만으로 fold 평균 MAPE 9.84를 냈다. Tao et al. 2025는 다단 충전의 저전류 단 특징과 고전류 단 특징을 함께 써서, 초기 사이클만으로 다른 온도의 전 수명 궤적을 예측했다. [근거: Roman et al. 2021 (`roman2021_ml-pipeline-soh-estimation-uncertainty`); Kim et al. 2023 (`kim2023_graphite-heterogeneity-lifetime`); Rhyu et al. 2025 (`rhyu2025_systematic-feature-design-formation`); Tao et al. 2025 (`tao2025_nondestructive-degradation-decoupling`)]

### 분할이 성능을 정한다

보고된 오차는 시험 셀을 학습에서 얼마나 떼어 놓았는지에 따라 다르게 읽어야 한다. Zhang et al. 2020과 Roman et al. 2021은 셀 단위로 나눴다. Roman et al. 2021은 보정 셀을 학습에도 시험에도 쓰지 않았다. Su et al. 2024는 각 셀 데이터를 무작위로 섞어 40 %를 학습에, 60 %를 시험에 썼으므로 검토 측은 그 RMSE를 셀 안 보간 성능으로 본다. 검토 측은 Rhyu et al. 2025의 검증 설계를 이 계열에서 가장 엄격하다고 보는데, group 단위가 프로토콜이고 feature 설계가 outer 학습셋 안에서 일어나기 때문이다. [근거: Zhang et al. 2020 (`zhang2020_eis-gpr-capacity-rul`); Roman et al. 2021 (`roman2021_ml-pipeline-soh-estimation-uncertainty`); Su et al. 2024 (`su2024_drt-soh-health-features`); Rhyu et al. 2025 (`rhyu2025_systematic-feature-design-formation`)]

기준선과 견주면 우위가 줄어드는 결과가 여럿이다. Tao et al. 2025의 공개 코드에서는 시험 셀의 앞부분 사이클이 학습에 들어간다. 대상 셀 초기 용량에 맞춘 직선 외삽은 35 °C에서 1.45 %로 원문의 1.4 %와 비슷했다. 검토 측은 Kim et al. 2023의 13.5 (2.4)와 Var(ΔQ₁₀₀₋₁₀) 모델의 15.6 (2.8)이 산포 안에 든다고 본다. Zhang et al. 2020의 방전곡선 기준선은 타깃 범위보다 큰 RMSE를 내서, 검토 측은 이 비교를 인용에 쓸 수 없다고 본다. [근거: Tao et al. 2025 (`tao2025_nondestructive-degradation-decoupling`); Kim et al. 2023 (`kim2023_graphite-heterogeneity-lifetime`); Zhang et al. 2020 (`zhang2020_eis-gpr-capacity-rul`)]

### 불확실성은 어디에 붙나

불확실성 구간은 용량과 수명 같은 스칼라 예측에만 붙었고, 보정 검사도 연구마다 다르다. Roman et al. 2021은 보정 전용 셀과 isotonic regression으로 예측 분포를 재보정했다. 그 결과 Group II에서 dNNe의 90 % 구간 적중률은 91.02%였다. 같은 연구의 Group I에서 RF는 54.70%에 그쳤고, 검토 측은 이를 과대 확신으로 읽는다. Zhang et al. 2020의 ±1σ 구간은 coverage 검사가 없고, Fig. 3에서 측정값이 계통적으로 구간 밖으로 벗어난다. [근거: Roman et al. 2021 (`roman2021_ml-pipeline-soh-estimation-uncertainty`); Zhang et al. 2020 (`zhang2020_eis-gpr-capacity-rul`)]

Thelen et al. 2024는 불확실성을 aleatory와 epistemic으로 나누고 구간을 CI, PI, TI로 정의했지만, 그 대상은 SOH 스칼라와 수명 예측이다. 원문은 열화 모드 진단을 LLI, LAM_PE, LAM_NE 세 파라미터의 추정으로 정의했다. 그러나 해당 원전들은 점 추정과 평균 오차로만 요약했다. 검토 측은 데이터를 늘려도 사후가 능선으로 남는 구조적 비식별을 넣을 칸이 이 분류에 없다고 본다. 원문이 말하는 사후분포는 ML 가중치의 사후이고, 물리 파라미터의 사후가 아니다. [근거: Thelen et al. 2024 (`thelen2024_probabilistic-ml-battery-health-review`)]

### 계수와 feature 해석

모델이 고른 계수나 feature에 붙인 물리 해석은 대부분 측정으로 확인되지 않았다. Schaeffer et al. 2024는 설계행렬의 영공간 때문에 모양이 전혀 다른 계수가 같은 예측을 낸다고 보였다. 계수의 모양은 데이터가 아니라 정칙화가 정한다. 그런데 원문은 참계수가 없는 실측 수명에서 fused lasso 봉우리를 철 anti-site 결함과 연결했고, 검토 측은 이것이 원문 자신의 경고와 충돌한다고 본다. Rhyu et al. 2025도 fused lasso로 전압축을 나눴다. 검토 측은 그 설계 feature 구간에서 β 부호가 fold마다 뒤집힌다고 지적한다. [근거: Schaeffer et al. 2024 (`schaeffer2024_nullspace-regularization-interpretation`); Rhyu et al. 2025 (`rhyu2025_systematic-feature-design-formation`)]

전극 수준 귀속은 선행문헌이나 문헌 유비에 기대는 경우가 많다. 검토 측은 Kim et al. 2023이 ridge 높이를 흑연 불균일성에 귀속한 근거가 선행문헌과 n = 2 구조 관찰뿐이라고 본다. Su et al. 2024의 peak 귀속은 기준전극 없이 선언되었다. 게다가 γ(lnτ_p₂)의 SOH 상관은 cell1에서 −0.6874, cell2에서 +0.9341로 부호가 바뀐다. Wang et al. 2025는 물리적 의미가 있는 feature가 모델 타당성을 보장한다고 적었으나, 검토 측은 이를 논리적 비약으로 본다. 공선이거나 여러 모드에서 같은 방향으로 움직이는 feature는 모드를 가르지 못한다는 이유다. [근거: Kim et al. 2023 (`kim2023_graphite-heterogeneity-lifetime`); Su et al. 2024 (`su2024_drt-soh-health-features`); Wang et al. 2025 (`wang2025_interpretable-ml-battery-prognosis`)]

### 열화 모드와 고체전지

열화 모드를 직접 예측 target으로 삼은 연구는 이 장에 없다. Zhang et al. 2020과 Roman et al. 2021의 라벨은 용량과 그로부터 유도한 값뿐이다. 검토 측은 같은 용량 감소를 내는 모드들이 모델에게는 같은 정답이라고 본다. Tao et al. 2025는 열역학 손실 79 %를 보고했지만, LLI와 양극 LAM, 음극 LAM을 모두 열역학 한 칸에 묶었다. 검토 측은 이 값을 특징 그룹의 중요도 점유율로 보며, Wang et al. 2025도 전극 수준 LLI나 LAM을 target으로 삼은 사례를 싣지 않았다고 확인했다. [근거: Zhang et al. 2020 (`zhang2020_eis-gpr-capacity-rul`); Roman et al. 2021 (`roman2021_ml-pipeline-soh-estimation-uncertainty`); Tao et al. 2025 (`tao2025_nondestructive-degradation-decoupling`); Wang et al. 2025 (`wang2025_interpretable-ml-battery-prognosis`)]

고체전지에서는 실측 열화 데이터로 SOH나 RUL을 추정한 연구가 특정되지 않는다. Sadegh Kouhestani et al. 2022는 SSB PHM 기법이 주로 SOC 추정에 쓰였고 대부분 시뮬레이션에 기반한다고 결론지었다. 검토 측이 그 표 1 참고문헌을 대조하니 해당 항목은 0 / 28이었다. Rahman et al. 2024는 SSB의 RUL을 늘리는 전략을 개괄했지만, RUL 정의와 데이터셋, 정확도 수치가 없다. 검토 측은 두 글 모두에서 복합양극 AM|SE 접촉 손실을 따로 물을 자리가 없다고 본다. [근거: Sadegh Kouhestani et al. 2022 (`kouhestani2022_phm-solid-state-batteries-perspective`); Rahman et al. 2024 (`rahman2024_sbms-rul-solid-state-batteries`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LiCoO₂/graphite 코인셀 EIS 스펙트럼 수 | 20,000 | Zhang et al. 2020 (`zhang2020_eis-gpr-capacity-rul`) |
| Group II dNNe 90 % 구간 적중률 | 91.02% | Roman et al. 2021 (`roman2021_ml-pipeline-soh-estimation-uncertainty`) |
| LFP/Gr Peak_S2와 수명 상관 | ρ = 0.82 | Kim et al. 2023 (`kim2023_graphite-heterogeneity-lifetime`) |
| NMC532 고전류 형성 평균 수명 증가 | 50% | Cui et al. 2024 (`cui2024_electrode-utilization-formation-cycle-life`) |
| DRT IHF 입력 SOH RMSE, 셀 내 분할 | 0.873 % | Su et al. 2024 (`su2024_drt-soh-health-features`) |
| 형성 Q^B(V) 두 feature fold 평균 MAPE | 9.84 | Rhyu et al. 2025 (`rhyu2025_systematic-feature-design-formation`) |
| NCM811 다단충전 열역학 손실 점유율 | 79 % | Tao et al. 2025 (`tao2025_nondestructive-degradation-decoupling`) |
| SSB 실측 열화 SOH/RUL 표 1 항목 | 0 / 28 | Sadegh Kouhestani et al. 2022 (`kouhestani2022_phm-solid-state-batteries-perspective`) |

### 아직 열린 문제

- 같은 용량에서 다른 열화 모드를 곡선이나 임피던스 feature로 가를 수 있는지는 어느 논문도 답하지 않았다. 우리가 PyBaMM으로 같은 용량에 다른 모드인 합성 쌍을 만들어 Roman et al. 2021의 특징에 넣는 시험은 아직 실행하지 않았다. [근거: Roman et al. 2021 (`roman2021_ml-pipeline-soh-estimation-uncertainty`); Thelen et al. 2024 (`thelen2024_probabilistic-ml-battery-health-review`); Wang et al. 2025 (`wang2025_interpretable-ml-battery-prognosis`)]
- 같은 SOH에서 Peak_S2가 갈리는 것이 공간 불균일성 차이인지 열화 모드 조합 차이인지는 모드를 재지 않아 구분되지 않는다고 검토 측은 본다. 검토 측은 LFP/Gr의 음극 단일 귀속이 NCM 같은 다른 화학에 일반화되지 않는다고도 본다. [근거: Kim et al. 2023 (`kim2023_graphite-heterogeneity-lifetime`)]
- 형성 조건이 수명을 바꾼다는 인과는 강하게 지지되지만, 그 기구는 아직 열려 있다. Cui et al. 2024의 55°C 형성 효과는 SEI 조성에 귀속한 postulate다. Rhyu et al. 2025의 입자 저항 불균일성 해석은 검토 측이 보기에 시각적 유사성에 머문다. [근거: Cui et al. 2024 (`cui2024_electrode-utilization-formation-cycle-life`); Rhyu et al. 2025 (`rhyu2025_systematic-feature-design-formation`)]
- 고체전지의 실측 열화 데이터로 SOH와 RUL을 추정한 연구는 아직 특정되지 않는다. 재인용된 0.4–1 MPa는 같은 인용 번호가 두 저자에 붙어 있어 출처가 확정되지 않았다. [근거: Sadegh Kouhestani et al. 2022 (`kouhestani2022_phm-solid-state-batteries-perspective`); Rahman et al. 2024 (`rahman2024_sbms-rul-solid-state-batteries`)]

### 먼저 읽을 논문

1. Thelen et al. 2024 (`thelen2024_probabilistic-ml-battery-health-review`) — 불확실성의 분류와 구간 어휘를 정하고, 모드 진단이 점 추정에 머문다는 이 장의 공백을 먼저 보여 준다.
2. Schaeffer et al. 2024 (`schaeffer2024_nullspace-regularization-interpretation`) — 같은 예측을 내는 계수가 여럿일 수 있다는 원리를 알아야 뒤 논문들의 feature 해석을 가려 읽을 수 있다.
3. Sadegh Kouhestani et al. 2022 (`kouhestani2022_phm-solid-state-batteries-perspective`) — 고체전지 PHM에 실측 열화 데이터가 비어 있다는 현황을 정리한다.

## 이 장의 논문 (12편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `zhang2020_eis-gpr-capacity-rul` | Zhang et al. 2020 | EIS + GPR로 용량·RUL 예측 (Nat. Commun. 11:1706); 우리 EIS 데이터셋의 원전 | EIS 스펙트럼 전체를 GPR에 넣어 셀 단위 분할에서 용량과 RUL을 예측했으나, 열화 모드는 다루지 않는다. |
| `roman2021_ml-pipeline-soh-estimation-uncertainty` | Roman et al. 2021 | Machine learning pipeline for battery state-of-health estimation | 충전 곡선 상단 구간 특징과 보정 전용 셀의 재보정으로 용량 예측과 그 구간을 내지만, 열화 모드는 가르지 않는다. |
| `kouhestani2022_phm-solid-state-batteries-perspective` | Sadegh Kouhestani et al. 2022 | Prognosis and Health Management (PHM) of Solid-State Batteries: Perspectives, Challenges, and Opportunities | 고체전지 PHM 기법은 액체셀 방법을 옮겨 온 것이고, SSB 실측 열화 데이터로 SOH·RUL을 추정한 연구는 특정되지 않는다. |
| `kim2023_graphite-heterogeneity-lifetime` | Kim et al. 2023 | 흑연 음극 불균일성으로 수명 예측 | 흑연 stage II의 dV/dQ ridge 높이 하나로 첫 RPT에서 LFP/Gr 셀 수명을 가늠하고 등급을 나눌 수 있다. |
| `cui2024_electrode-utilization-formation-cycle-life` | Cui et al. 2024 | 형성이 전극 이용상태를 정해 수명을 바꾼다 | 형성 충전 전류와 온도가 수명을 정하며, 고전류 형성은 Li 재고를 줄여 전극 이용범위를 옮김으로써 수명을 늘린다. |
| `rahman2024_sbms-rul-solid-state-batteries` | Rahman et al. 2024 | Enhancing Remaining Useful Life in Solid-State Batteries: Smart Battery Management System Strategies | 학회 회의록 개괄이 ANN과 적응 퍼지를 SSB 수명 관리 전략으로 소개하지만 측정, 정확도 수치, SSB 데이터 기반 RUL 인용이 없다. |
| `schaeffer2024_nullspace-regularization-interpretation` | Schaeffer et al. 2024 | Interpretation of high-dimensional linear regression: effects of nullspace and regularization | 설계행렬의 영공간 때문에 모양이 전혀 다른 계수가 같은 예측을 내므로, 계수 해석은 정칙화에 넣은 사전지식만큼만 믿을 수 있다. |
| `su2024_drt-soh-health-features` | Su et al. 2024 | DRT 유래 health feature와 GPR SOH 추정 | 공개 EIS 데이터에서 DRT feature를 뽑아 SOH를 추정했으나, 원시 스펙트럼 입력보다 정확도가 낮고 셀 간 일반화는 시험되지 않았다. |
| `thelen2024_probabilistic-ml-battery-health-review` | Thelen et al. 2024 | Probabilistic machine learning for battery health diagnostics and prognostics: review and perspectives | 배터리 확률적 ML 종설은 예측 불확실성의 분류와 구간 정의를 세웠지만, 열화 모드 진단에는 불확실성을 붙이지 않았다. |
| `rhyu2025_systematic-feature-design-formation` | Rhyu et al. 2025 | 형성 데이터로 cycle life 예측하는 체계적 feature 설계 | 형성 마지막 방전 Q^B(V)에서 설계한 두 feature만으로 추가 진단 없이 cycle life를 평균 9.87% 오차로 예측했다. |
| `tao2025_nondestructive-degradation-decoupling` | Tao et al. 2025 | Non-destructive degradation pattern decoupling | 다단 충전 특징과 노화율 비 전이로 초기 사이클에서 전 수명 용량 궤적을 예측하지만, 손실 분해는 LLI와 LAM을 가르지 않는다. |
| `wang2025_interpretable-ml-battery-prognosis` | Wang et al. 2025 | Interpretable ML for Battery Prognosis | 해석 가능한 배터리 예후 ML을 해석 가능성이 들어오는 자리에 따라 네 갈래로 정리했으나, 식별 가능성과 불확실성은 다루지 않는다. |
