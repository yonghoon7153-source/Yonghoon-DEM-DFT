# 열화 모드 진단

전지 진단 · BMS · 장 `bms-degmode` · 논문 19편 · 읽기 카드 19편

> LLI · LAM 같은 열화 모드를 OCV · ICA · 반쪽 전지 곡선 맞춤으로 가르는 방법과 그 식별성 · 편향.

## 장 서문 — 곡선을 잘 맞춰도 열화 모드 분해는 유일하지 않다

*읽기 카드 19편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07*

열화 모드 진단은 셀 전압 곡선이나 그 미분을 반쪽전지 곡선으로 재구성해 LLI와 LAM을 가르는 일이다. 이 분야의 질문은 그 분해가 유일한지, 그리고 편향이 없는지다. [근거: Dubarry et al. 2012 (`dubarry2012_synthesize-degradation-modes`); Birkl et al. 2017 (`birkl2017_degradation-diagnostics-ocv`); Li et al. 2026 (`li2026_half-cell-fitting-multiobjective-benchmark`)]

정방향 합성과 Fisher 정보 계산은 두 가지를 보인다. 서로 다른 모드 조합이 같은 곡선을 내는 축퇴 방향이 있고, LFP의 평탄한 전위가 식별을 막는다. 식별성은 전극 전위의 기울기와 데이터 창에 달려 있다. [근거: Dubarry et al. 2012 (`dubarry2012_synthesize-degradation-modes`); Lin et al. 2024 (`lin2024_ocv-degradation-mode-identifiability`); Lee et al. 2020 (`lee2020_estimation-error-bound-limited-data-window`); Mohtat et al. 2019 (`mohtat2019_electrode-soh-estimability-expansion`)]

곡선 형상 변화, 옴 강하와 이력, 리튬 도금이 모드 배분을 옮긴다는 보고가 쌓였다. 그러나 대부분의 검증은 독립 참값이 아니라 다른 적합값이나 구성 사이의 차이에 머문다. [근거: Schmitt et al. 2022 (`schmitt2022_sic-ocp-shape-change-degradation-modes`); Asheruddin N et al. 2025 (`asheruddin2025_phantom-lam-lli-ir-hysteresis-dma`); Wang et al. 2025 (`wang2025_aging-induced-rate-independent-li-plating`); Sun et al. 2025 (`sun2025_dl-eis-degradation-mode-diagnostics`); Cui et al. 2026 (`cui2026_direct-diagnosis-lfp-degradation-modes`); Navidi et al. 2024 (`navidi2024_piml-degradation-diagnostics-comparison`)]

### 같은 곡선, 여러 분해

전압 곡선 하나를 맞춰 열화 모드를 읽는 방법은 서로 다른 모드 조합이 같은 곡선을 내는 축퇴를 안고 있다. Birkl et al. 2017은 순수 LLI와 LAM_NE,de의 조합이 같은 양의 LAM_NE,li와 같은 OCV를 만든다고 적었다. 그래서 이 논문은 LLI를 lithiated LAM 속 리튬까지 포함한 total로 추정한다. Dubarry et al. 2012의 식 (8')에서는 LAM_liNE, LAM_dePE, LLI 세 모드가 하나의 스칼라 OFS에 더해진다. 원문은 이를 masking으로 읽었고, 검토 측은 축퇴가 대수적으로 들어 있다고 본다. [근거: Birkl et al. 2017 (`birkl2017_degradation-diagnostics-ocv`); Dubarry et al. 2012 (`dubarry2012_synthesize-degradation-modes`)]

검토 측 계산은 축퇴 방향이 닫힌 형태로 존재함을 보인다. 검토 측은 Marongiu et al. 2016의 다섯 모드 매개화에서 총용량과 평탄역 길이를 전혀 바꾸지 않는 방향 두 개를 확인했다. Lin et al. 2024는 SOC 기반 OCV 곡선이 N/P비와 Li/P비 두 값으로만 정해진다고 적었다. 검토 측은 이 모델에서 pristine에서 출발하면 LLI = LAM_PE = LAM_NE = x인 모든 x에서 곡선이 같다고 본다. 원문은 이 사실을 축퇴가 아니라 표기의 중복으로만 다뤘다. [근거: Marongiu et al. 2016 (`marongiu2016_lfp-onboard-capacity-halfcell`); Lin et al. 2024 (`lin2024_ocv-degradation-mode-identifiability`)]

### 평탄한 LFP의 벽

LFP 양극의 평탄한 전위 때문에 LAM_PE와 LLI를 가르기 어렵다는 데 여러 논문이 모인다. Dubarry et al. 2012는 LAM_liPE와 LLI가 DV로는 거의 갈리지 않는다고 적었다. IC에서도 peak ⑤의 이동 속도로만 갈리며, 원문은 원인을 LFP의 평탄 plateau로 돌렸다. Li et al. 2026도 LFP의 전위 평탄부 때문에 반쪽전지 모델이 LAM_PE와 LLI를 가르지 못한다고 적었고, 검토 측은 MSE_QV 하나로 맞추면 설계상 LLI가 LAM_PE로 읽힌다고 본다. Lin et al. 2024는 전체 OCV 곡선 변동폭이 LFP/MCMB에서 60–100 mV, NMC111/MCMB에서 200–400 mV라며 식별성이 NMC에서 훨씬 높다고 적었다. [근거: Dubarry et al. 2012 (`dubarry2012_synthesize-degradation-modes`); Li et al. 2026 (`li2026_half-cell-fitting-multiobjective-benchmark`); Lin et al. 2024 (`lin2024_ocv-degradation-mode-identifiability`)]

LFP에서 나온 성공 사례들은 모드 값보다 용량이나 다른 적합값을 재현했다. Marongiu et al. 2016은 평탄역 두 개로 충전 평균 용량 오차 0.78 %를 얻었다. 그러나 검증된 것은 용량뿐이다. Cui et al. 2026은 IC 봉우리 면적으로 LLI와 LAM_NE를 읽어 OCV 적합값과 최대 1.79 %, 1.62 % 차이를 보였다. 검토 측은 이 정답이 참값이 아니라 OCV 적합값이고, 가혹 조건에서는 같은 절차가 LAM_PE를 LLI로 읽을 것이라고 본다. [근거: Marongiu et al. 2016 (`marongiu2016_lfp-onboard-capacity-halfcell`); Cui et al. 2026 (`cui2026_direct-diagnosis-lfp-degradation-modes`)]

### 식별성은 어디서 오나

Fisher 정보로 하한을 계산한 세 편은 식별성이 전극 전위의 기울기와 데이터 창에 달려 있다고 답한다. Lee et al. 2020은 NMC/graphite에서 NMC 양극 전위가 더 가팔라 양극 파라미터가 더 잘 식별된다고 적었다. 같은 폭의 창이라도 위치에 따라 보이는 전극이 바뀐다고도 적었다. Mohtat et al. 2019는 graphite/LFP에서 팽창 관측을 더하면 필요한 DOD가 30%로 줄고, 전압만으로는 70%를 넘는 깊은 방전이 필요하다고 적었다. Lin et al. 2024는 낮은 SOC의 OCV가 더 많은 정보를 준다고 적었다. [근거: Lee et al. 2020 (`lee2020_estimation-error-bound-limited-data-window`); Mohtat et al. 2019 (`mohtat2019_electrode-soh-estimability-expansion`); Lin et al. 2024 (`lin2024_ocv-degradation-mode-identifiability`)]

세 계산은 모두 참값 한 점에서 구한 국소 하한이고, 열화 모드 좌표의 오차는 내지 않았다. 검토 측은 Mohtat et al. 2019의 숫자가 음극 파라미터의 것이라고 본다. 전압만 쓸 때 C_p는 98 % DOD까지 5% 기준을 넘지 못하기 때문이다. Lee et al. 2020에서는 시작점 100개 중 55개만 같은 해로 수렴했다. 검토 측은 이 다봉성이 CRB 막대에 반영되지 않는다고 지적한다. [근거: Mohtat et al. 2019 (`mohtat2019_electrode-soh-estimability-expansion`); Lee et al. 2020 (`lee2020_estimation-error-bound-limited-data-window`); Lin et al. 2024 (`lin2024_ocv-degradation-mode-identifiability`)]

### 곡선 밖의 편향

반쪽전지 곡선이 노화 중에도 변하지 않는다는 전제나 pOCV를 OCV로 보는 전제가 깨지면 모드 배분이 달라진다. Schmitt et al. 2022는 Si가 graphite보다 먼저 열화해 SiC 음극 곡선의 모양이 바뀐다고 적었다. 이를 고려하면 486 EFC에서 LAM_an이 15.5 %에서 13.1 %로 낮아진다. 세 음극 곡선의 OCV RMSE는 비슷해서 적합도로는 이 차이가 드러나지 않는다. Asheruddin N et al. 2025는 IR 미보정, 충·방전 가지, 전압 창 하한이 유령 LAM·LLI를 만든다고 적었고, 가지 선택만으로 Si-LAM이 최대 +14.38 pp 달라졌다. [근거: Schmitt et al. 2022 (`schmitt2022_sic-ocp-shape-change-degradation-modes`); Asheruddin N et al. 2025 (`asheruddin2025_phantom-lam-lli-ir-hysteresis-dma`)]

음극 곡선을 바꾸거나 LAM 값을 흔드는 다른 원인도 보고됐다. Wang et al. 2025는 Q_NE가 Q_Li 밑으로 떨어지면 0.05 C에서도 리튬이 도금된다고 적었다. 이 논문은 음극 곡선을 다섯 구간으로 나눠 따로 스케일하는 8-파라미터 적합을 썼고, 검토 측은 자유도를 늘리면서 유일성을 묻지 않았다고 본다. Oney G. et al. 2025는 노화 흑연의 비활성 분율이 율속을 올릴수록 늘어난다고 보고했다. 이는 LAM_NE가 점검 전류에 따라 달라질 수 있음을 보인다. Zhang W. et al. 2026의 Si active 손실 지표에도 동역학 몫이 섞인다고 검토 측은 본다. [근거: Wang et al. 2025 (`wang2025_aging-induced-rate-independent-li-plating`); Oney G. et al. 2025 (`oney2025_dead-slow-overworked-graphite-operando-microxrd`); Zhang W. et al. 2026 (`zhang2026_si-anode-interphase-calendar-ageing`)]

### 정답은 어디서 오나

모드 추정을 검증할 독립 근거는 드물다. 많은 논문에서 정답은 또 다른 적합값이다. Navidi et al. 2024의 정답은 사람이 손으로 맞춘 반쪽전지 창 모델의 값이다. Sun et al. 2025는 EIS로 LLI와 LAM_PE를 RMSE 3 %p 미만으로 따라갔다고 보고했지만, 그 라벨도 반쪽전지 곡선 맞춤값이다. Huo et al. 2025는 ε_p 하나만 맞췄고, 검토 측은 잔차가 모두 ε_p로 가므로 양극 활물질 손실 판정이 모델 설계로 미리 정해졌다고 본다. [근거: Navidi et al. 2024 (`navidi2024_piml-degradation-diagnostics-comparison`); Sun et al. 2025 (`sun2025_dl-eis-degradation-mode-diagnostics`); Huo et al. 2025 (`huo2025_assb-cathode-lampe-coupled-aging-model`)]

적합 밖의 근거를 쓴 논문들은 서로 다른 채널을 택했다. Buchberger I. et al. 2015는 방전 양극의 c/a를 Li 함량으로 바꿨다. 이 방법으로 4.6 V 셀의 ∼120–130 mAh/gNMC 손실 가운데 ∼54–59 mAh/gNMC만 활성 Li 손실로 돌렸고, 검토 측은 이 값을 상한으로 본다. Cui et al. 2026은 코인 반쪽전지 용량과 음극 XRD를 재료 라벨로 썼다. Natterer et al. 2026은 기준전극으로 피팅 없이 전극별 모드를 얻었고, LAM을 빼면 음극 전위가 과대평가된다고 적었다. Oh et al. 2025는 OCV의 온도·압력 미분을 더하는 Maxwell 프로토콜을 내놓았지만, 검토 측은 기계적 열화와 화학적 열화를 가른다는 주장이 교차 실험 없이 방법의 정의에 기댄다고 본다. [근거: Buchberger I. et al. 2015 (`buchberger2015_graphite-nmc111-aging-xrd-ca-li-loss-pgaa-impedance`); Cui et al. 2026 (`cui2026_direct-diagnosis-lfp-degradation-modes`); Natterer et al. 2026 (`natterer2026_re-halfcell-anode-potential-aging`); Oh et al. 2025 (`oh2025_maxwell-protocol-nondestructive-assb-health`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LFP/MCMB OCV 곡선 변동폭 | 60–100 mV | Lin et al. 2024 (`lin2024_ocv-degradation-mode-identifiability`) |
| NMC111/MCMB OCV 곡선 변동폭 | 200–400 mV | Lin et al. 2024 (`lin2024_ocv-degradation-mode-identifiability`) |
| 팽창 추가 시 필요 DOD, graphite/LFP | 30% | Mohtat et al. 2019 (`mohtat2019_electrode-soh-estimability-expansion`) |
| 평탄역 IA 하나만 쓴 LFP 용량 오차 | 14.46% | Marongiu et al. 2016 (`marongiu2016_lfp-onboard-capacity-halfcell`) |
| SiC 형상 변화 고려 LAM_an, 486 EFC | 13.1 % | Schmitt et al. 2022 (`schmitt2022_sic-ocp-shape-change-degradation-modes`) |
| P45B 방전과 충전의 Si-LAM 차 | +14.38 pp | Asheruddin N et al. 2025 (`asheruddin2025_phantom-lam-lli-ir-hysteresis-dma`) |
| 4.6 V NMC111 셀 활성 Li 손실 | ∼54–59 mAh/gNMC | Buchberger I. et al. 2015 (`buchberger2015_graphite-nmc111-aging-xrd-ca-li-loss-pgaa-impedance`) |
| LFP IC 법 LLI 최대 편차 | 1.79 % | Cui et al. 2026 (`cui2026_direct-diagnosis-lfp-degradation-modes`) |

### 아직 열린 문제

- LFP 셀에서 LAM_PE와 LLI를 가를 관측은 아직 없다. 여러 논문이 평탄한 전위를 원인으로 들었고, 팽창 같은 추가 관측은 fresh 셀의 전극 파라미터에서만 시험됐다. [근거: Dubarry et al. 2012 (`dubarry2012_synthesize-degradation-modes`); Li et al. 2026 (`li2026_half-cell-fitting-multiobjective-benchmark`); Cui et al. 2026 (`cui2026_direct-diagnosis-lfp-degradation-modes`); Mohtat et al. 2019 (`mohtat2019_electrode-soh-estimability-expansion`)]
- Fisher 정보 계산들은 전극 파라미터 좌표의 막대에서 멈췄다. LLI·LAM 좌표로 오차와 상관을 전파한 결과는 없다. 추정기를 실제로 돌려 하한에 닿는지도 확인되지 않았다. [근거: Lee et al. 2020 (`lee2020_estimation-error-bound-limited-data-window`); Lin et al. 2024 (`lin2024_ocv-degradation-mode-identifiability`); Mohtat et al. 2019 (`mohtat2019_electrode-soh-estimability-expansion`)]
- 편향 연구들은 참값이 아니라 구성 사이의 차이만 쟀으므로 어느 구성이 유령인지 정해지지 않았다. 검토 측은 Asheruddin N et al. 2025의 기준 구성이 틀리면 유령의 방향이 뒤집힌다고 보고, Schmitt et al. 2022의 더 타당하다는 주장도 모델 선택 논증에 머문다고 본다. [근거: Asheruddin N et al. 2025 (`asheruddin2025_phantom-lam-lli-ir-hysteresis-dma`); Schmitt et al. 2022 (`schmitt2022_sic-ocp-shape-change-degradation-modes`)]
- 흑연 LAM의 크기는 방법과 점검 전류에 따라 갈린다. Oney G. et al. 2025 안에서도 완전지 DVA ≈20 %와 operando 34–57 %가 맞서며, 율속을 되돌린 사이클이 없어 율속 효과와 순서 효과가 갈리지 않는다. [근거: Oney G. et al. 2025 (`oney2025_dead-slow-overworked-graphite-operando-microxrd`)]

### 먼저 읽을 논문

1. Dubarry et al. 2012 (`dubarry2012_synthesize-degradation-modes`) — LR과 OFS로 열화 모드가 곡선을 어떻게 움직이는지 정방향으로 보여 주어 이후 논문들의 창 매개화와 축퇴 논의의 출발점이 된다.
2. Birkl et al. 2017 (`birkl2017_degradation-diagnostics-ocv`) — 세 모드를 실험으로 모사하고 컷오프 등식으로 자유도를 줄인 OCV 맞춤 절차이며, li/de 축퇴를 원문 스스로 인정한다.
3. Lin et al. 2024 (`lin2024_ocv-degradation-mode-identifiability`) — 곡선 형상이 두 비로 정해진다는 정리와 LFP와 NMC의 식별성 차이를 한 틀로 보여 준다.
4. Lee et al. 2020 (`lee2020_estimation-error-bound-limited-data-window`) — 데이터 창의 위치와 전압 제약이 어느 전극 파라미터를 식별하게 하는지 CRB로 보인다.
5. Asheruddin N et al. 2025 (`asheruddin2025_phantom-lam-lli-ir-hysteresis-dma`) — 옴 강하, 가지, 창 선택이 모드 값을 얼마나 옮기는지 상용 셀로 보여 곡선 밖 편향을 가늠하게 한다.

## 이 장의 논문 (19편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `dubarry2012_synthesize-degradation-modes` | Dubarry et al. 2012 | Synthesize battery degradation modes | graphite\|\|LFP 셀의 열화 모드를 LR과 OFS로 합성하면 LAM_deNE는 갈리지만 LAM_liPE와 LLI는 거의 갈리지 않는다. |
| `buchberger2015_graphite-nmc111-aging-xrd-ca-li-loss-pgaa-impedance` | Buchberger I. et al. 2015 | Aging Analysis of Graphite/LiNi1/3Mn1/3Co1/3O2 Cells Using XRD, PGAA, and AC Impedance | in situ 교정식으로 노화 NMC111 양극의 c/a를 Li 함량으로 바꿨고, 4.6 V 셀은 용량 손실의 절반 정도만 활성 Li 손실이었다. |
| `marongiu2016_lfp-onboard-capacity-halfcell` | Marongiu et al. 2016 | On-board capacity estimation of LFP batteries by means of half-cell curves | 신선 반쪽전지 곡선을 열화 모드로 옮겨 평탄역 길이에 맞추면 LFP 용량을 약 1% 오차로 구하지만, 모드 값 자체는 검증되지 않았다. |
| `birkl2017_degradation-diagnostics-ocv` | Birkl et al. 2017 | Degradation diagnostics for lithium ion cells | 열화를 공학적으로 모사한 코인셀로 LLI, LAM_PE, LAM_NE가 OCV에 남기는 효과를 실험으로 보이고, 3-파라미터 OCV 맞춤으로 이를 추정했다. |
| `mohtat2019_electrode-soh-estimability-expansion` | Mohtat et al. 2019 | Towards better estimability of electrode-specific state of health: Decoding the cell expansion | 제약 CRB 계산에서 팽창 관측을 더하면 graphite/LFP 셀의 전극 파라미터가 약 30% DOD에서 추정 가능해진다. |
| `lee2020_estimation-error-bound-limited-data-window` | Lee et al. 2020 | Estimation Error Bound of Battery Electrode Parameters With Limited Data Window | 반쪽전지 전위의 국소 기울기 때문에 OCV 데이터 창의 폭과 위치에 따라 전극 파라미터의 오차 한계가 크게 달라진다. |
| `schmitt2022_sic-ocp-shape-change-degradation-modes` | Schmitt et al. 2022 | Degradation modes considering aging-induced changes in the Si/graphite half-cell OCP curve | Si가 graphite보다 빨리 열화해 SiC 음극 OCP 모양이 바뀌며, 이를 무시하면 LAM_an은 과대, LAM_cat과 LLI는 과소 추정된다. |
| `lin2024_ocv-degradation-mode-identifiability` | Lin et al. 2024 | Identifiability study of Li-ion capacity fade using degradation mode sensitivity | SOC 기반 OCV는 N/P비와 Li/P비 두 값으로 정해지고, Fisher 정보로 본 식별성은 NMC가 LFP보다 훨씬 높다. |
| `navidi2024_piml-degradation-diagnostics-comparison` | Navidi et al. 2024 | 열화 진단용 PIML 네 방법 비교 | 물리 손실항을 넣은 PINN이 열화 상태 예측을 개선하지만, 정답이 사람의 적합이어서 비교가 말해 주는 범위는 좁다. |
| `asheruddin2025_phantom-lam-lli-ir-hysteresis-dma` | Asheruddin N et al. 2025 | Phantom LAM and LLI: Resistance and Hysteresis Bias in Voltage-Curve Degradation Mode Analysis | pOCV에 남은 옴 강하와 충·방전 이력이 가지와 전압 창 선택을 거쳐 열화가 아닌 LAM·LLI로 읽힌다. |
| `huo2025_assb-cathode-lampe-coupled-aging-model` | Huo et al. 2025 | Characterization of cathode degradation and development of a coupled electrochemical-aging model for sulfide-based all-solid-state batteries | 황화물 전고체전지의 1C 노화를 양극 활물질 손실로 보고, ε_p 하나를 PSO로 맞춘 결합 모델로 SOH를 재현했다. |
| `oh2025_maxwell-protocol-nondestructive-assb-health` | Oh et al. 2025 | Maxwell Protocol for Non-Destructive Health Diagnosis of All-Solid-State Batteries | 정지 상태 OCV를 온도와 압력으로 미분해 양극의 탈리튬화 비균질과 복합전극 void를 해체 없이 읽는 Maxwell 프로토콜을 제안했다. |
| `oney2025_dead-slow-overworked-graphite-operando-microxrd` | Oney G. et al. 2025 | Dead, Slow, and Overworked Graphite: Operando X-Ray Microdiffraction Mapping of Aged Electrodes | 노화 흑연에는 느린 율속에서도 안 돌아오는 dead 입자와 고율에서만 멈추는 slow 입자가 있고, 둘 다 분리막 쪽에 몰린다. |
| `sun2025_dl-eis-degradation-mode-diagnostics` | Sun et al. 2025 | A deep learning approach for enhanced degradation diagnostics of NMC lithium-ion batteries via impedance spectra | 시뮬레이션 사전학습을 더한 DNN은 EIS만으로 적합 열화 모드 라벨을 RMSE 4 %p 안으로 따라간다. 다만 모드를 서로 가른다는 것은 보이지 않았다. |
| `wang2025_aging-induced-rate-independent-li-plating` | Wang et al. 2025 | Aging-induced, rate-independent Lithium plating: A complete mechanism analysis throughout the battery lifecycle | LFP/graphite 셀은 노화로 Q_NE가 Q_Li 밑으로 떨어지면 0.05 C에서도 리튬이 도금되고, 그 시점이 용량 감소의 변곡점과 겹친다. |
| `cui2026_direct-diagnosis-lfp-degradation-modes` | Cui et al. 2026 | A direct diagnosis method for degradation modes of LiFePO4 batteries based on mechanism analysis | LFP 셀에서 Peak B 면적 감소는 LAM_NE를, Peak C 면적의 절대 감소는 LLI를 가리킨다. 두 값은 OCV 적합값과 최대 1.79 % 안에서 맞는다. |
| `li2026_half-cell-fitting-multiobjective-benchmark` | Li et al. 2026 | Benchmarking half-cell model fitting approaches for lithium-ion battery degradation diagnostics (eTransportation 29, 100593) — REIL 외부 검증의 C1-core 원전 | 반쪽전지 모델 맞춤에 끝점과 dV/dQ 목적을 더하면 곡선 정렬이 나아지지만, LFP 평탄부에서는 LAM_PE와 LLI를 가르지 못한다. |
| `natterer2026_re-halfcell-anode-potential-aging` | Natterer et al. 2026 | Modeling and half-cell-resolved measurement of the influence of cell degradation on the anode potential of high-energy lithium-ion cells | 기준전극 셀의 1000 사이클 half-cell 데이터로 맞춘 DFN 열화 모델에서 LAM은 음극 전위에 중요했고, 저항 증가는 주로 양극에서 왔다. |
| `zhang2026_si-anode-interphase-calendar-ageing` | Zhang W. et al. 2026 | Mechanistic understanding of interphase-driven ageing in silicon anodes | 정전위 유지 시험에서 LiF-rich SEI가 Si 음극의 달력 손실을 가장 줄였고, 그 순위는 사이클 쿨롱 효율 순위와 같았다. |
