# 우주 임무 · 시스템 요구

우주배터리 · 장 `space-mission` · 논문 12편 · 읽기 카드 12편

> 우주 데이터센터 · 위성 · 달 · 심우주 임무가 전지에 요구하는 것과 열관리 · 질량 예산.

## 장 서문 — 일조가 긴 궤도를 골라도 배터리 요구는 남는다

*읽기 카드 11편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-01 · 낡음: 그 뒤 이 장의 카드가 바뀌었다 (센서가 자정 뒤 다시 쓴다)*

궤도 데이터센터 구상들은 일조가 긴 궤도를 골라 일식에 대비할 배터리를 줄이려 한다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

Turyshev 2026의 경제성 분석과 정비 분석은 일식 동안 부하를 유지할 배터리 에너지와 질량을 해석식으로 구했다. [근거: Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

제시된 온도는 연산 칩과 방열판, 로버 프레임의 것이어서 배터리 셀이 놓일 온도는 비어 있다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Van Velson et al. 2024 (`ttu_ices_lunar_night`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Chen et al. 2026 (`chen2026_hot_ai_cold_space_thermal_scheduling`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]

### 저장을 빼는 근거

Agüera y Arcas et al., Feilden 2024, Bargatin et al. 2025는 모두 새벽·황혼 태양동기궤도를 골라 발전이 거의 끊기지 않게 했다. Feilden 2024의 백서는 이 궤도에서 우주 태양전지의 이용률을 > 95 %로 잡았다. 백서는 이 조건이면 대규모 배터리 저장 없이도 연산을 이어갈 수 있다고 본다. Bargatin et al. 2025는 고도 약 1,600 km에서 지구 그림자를 피한다고 전제하고 일식용 저장을 생략했다. 검토 측이 확인한 Agüera y Arcas et al.의 저자판에는 일식 길이도, 그동안의 전력 공급 방식도 나오지 않는다. [근거: Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`)]

검토 측은 배터리를 적지 않은 것과 배터리가 필요 없는 것을 구분한다. ASCEND 타당성 조사의 도식에 저장장치가 보이지 않아도 배터리를 배제한 설계라고 단정할 수 없다는 것이다. Bargatin et al. 2025의 정상 운용 설계만으로 비상 전원까지 불필요하다고 판단할 수도 없다. Turyshev 2026의 정비 분석에서는 고일조 기준 설계에도 배터리가 남는다. 검토 측이 부품표의 모듈 수와 단위 질량을 곱한 값은 약 0.70 t/MW다. [근거: ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`); Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

### 일식이 정하는 질량

일식 동안 연산을 계속하면 배터리 에너지와 재충전용 발전 용량이 함께 필요하다. 배터리가 받칠 부하는 연산 장비에 그치지 않고 냉각과 전력 변환까지 포함한다. Turyshev 2026의 정비 분석에서 35 분 일식 내내 총부하를 유지하려면 배터리가 0.729 MWh를 전달해야 한다. 검토 측은 경제성 분석의 부하를 550 km 궤도의 최장 식에 넣어 0.742 MWh를 얻었다. 검토 측은 정비 분석의 배터리 질량식에 방전·전력 분배 손실과 온도에 따른 용량 감소가 빠졌다고 지적한다. [근거: Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

같은 에너지에서 나온 질량값이라도 셀만 셌는지 팩과 열제어까지 셌는지에 따라 가리키는 대상이 다르다. 정비 분석은 수명 말 시스템 기준으로 중복 장치를 뺀 배터리 질량을 4.9–9.7 t/MW로 구했다. 별도 가정으로 구한 7.6 t/MW는 포장, 전력전자, 중복 장치, 열제어를 모두 뺀 셀만의 질량이다. 검토 측은 시스템 specific energy 범위에 출처가 없고 그 상단이 셀 예시보다 낙관적이라고 지적한다. 이 배터리를 6 년마다 전량 교체하면 교체분만 0.8–1.6 t/(MW·yr)를 보급해야 한다. [근거: Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

### 셀 온도라는 빈칸

궤도 연산 문헌이 제시한 온도는 배터리 셀이 아니라 연산 장비와 방열판의 온도다. Feilden 2024는 방열판의 평균 온도를 20 °C로 두고 순방열을 계산했다. Bargatin et al. 2025의 약 80 °C는 연산기의 냉각 목표다. Turyshev 2026의 경제성 분석이 쓴 350 K와 van Berkel 2026이 쓴 370 K도 방열면 온도다. 우리 셀 계산의 경계조건은 Feilden 2024의 백서에서도, Chen et al. 2026의 칩 반복 평균 온도에서도 가져올 수 없다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Chen et al. 2026 (`chen2026_hot_ai_cold_space_thermal_scheduling`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]

달 로버는 낮에는 열을 내보내고 밤에는 그 열을 지켜야 한다. Van Velson et al. 2024의 열스위치 재시험에서는 냉각판이 −150 °C 아래로 식어도 프레임과 벨로즈가 약 −15 °C에 머물렀다. 검토 측은 이 온도를 평형 접촉온도나 배터리 셀 온도로 보지 않는다. 재시험 기록도 336 h 동안의 무가열 생존이나 일출 뒤 배터리 재시동의 증거로 보지 않는다. 원문이 인용한 5–7 kg/W는 월야 전력을 대는 태양전지와 배터리의 추가 질량에 관한 선행 추정이다. [근거: Van Velson et al. 2024 (`ttu_ices_lunar_night`)]

### 질량과 비용의 셈법

궤도 연산의 비용 비교는 셈에 넣은 항목이 달라 결론이 엇갈린다. 검토 측은 우주 쪽이 싸게 나온 Feilden 2024의 비용표를 총소유비용으로 보지 않는다. Agüera y Arcas et al.은 발사 단가가 $200/kg이면 비교 위성의 전력당 연간 발사비가 지상 데이터센터 전기료 범위에 든다고 계산했다. Turyshev 2026의 경제성 분석이 예로 든 조건에서 통신·운영비를 넣기 전의 발사·제작 허용 단가는 1,000 $/kg으로, 원문이 구한 발사 단독 단가 약 3,360 $/kg보다 낮다. van Berkel 2026은 학습비를 지상의 100배 이상으로 추정했다. [근거: Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]

우리 전지의 열관리 이득을 비교할 때는 배터리 때문에 달라지는 열경로와 팩 구속·포장 질량만 따져야 한다. 배터리가 없어도 필요한 연산기 방열판은 절감분에서 제외해야 한다. 셀 허용온도 범위를 넓히는 설계라면 같은 부하·수명·신뢰성에서 방열판과 히터의 절감분이 가압 구조와 포장의 추가 질량보다 큰지 따져야 한다. 줄일 수 있는 방열판 면적을 계산하려면 셀 자체 발열과 충방전 효율, 셀과 방열판 사이의 열저항을 알아야 한다. 이렇게 얻은 배터리와 열관리 장치의 순질량 변화에 발사 단가를 곱하고 위성 전력과 수명으로 나누면 전력당 연간 발사비의 변화가 나온다. [근거: ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`); Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]

### 궤도 연산의 병목

Thummala & Falco 2025와 van Berkel 2026의 분석에서 학습은 모두 지상 쪽이 유리했다. Thummala & Falco 2025의 가상 학습 예제에서 최종 점수는 지상 TPU가 0.784, 저궤도 TPU가 0.675였다. van Berkel 2026에서는 위성들이 기울기를 모으는 학습이 위성 간 대역폭에 막혔다. 반면 위성 한 기 안에서 끝나는 추론은 지상 랙과 성능 상한이 같았다. 검토 측은 가상 침입 탐지에서 궤도 데이터센터가 비행컴퓨터를 앞선 점수 차이 0.003을 입증된 성능 차이로 보지 않는다. [근거: Rajiv Thummala & Gregory Falco 2025 (`thummala2025_when_compute_2512_17054`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]

위성을 가까이 모으면 링크 대역은 넓어지지만 이웃이 서로의 방열을 가린다. Agüera y Arcas et al.은 위성 간격을 좁혀 링크당 ~10 Tbps를 목표로 잡았다. van Berkel 2026은 위성 간 기본 광링크를 100 Gb/s로 두어 링크 가정에서 Agüera y Arcas et al.과 갈린다. Chen et al. 2026의 편대 모의에서 잘 식는 노드에 일을 더 주자 중심 칩의 반복 평균 온도는 84.1 °C에서 80.8 °C로 낮아졌지만 모서리 칩의 온도는 올랐다. 검토 측이 열지도 전체에서 구한 노드 평균 온도는 재배분 뒤에 더 높았다. [근거: Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); Chen et al. 2026 (`chen2026_hot_ai_cold_space_thermal_scheduling`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 35 분 일식에 총부하 1.25 MW를 댈 에너지 | 0.729 MWh | Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) |
| 일식용 배터리 시스템 질량(수명 말, 중복 제외) | 4.9–9.7 t/MW | Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) |
| 6년 주기 전량 교체 시 배터리 보급량 | 0.8–1.6 t/(MW·yr) | Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) |
| 연산 전력당 발전계·방열계 질량(고일조) | 29.4 kg/kW | Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`) |
| 백서의 방열판 순방열(평균 20 °C, 양면) | 633.08 W/m² | Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`) |
| 새벽·황혼 궤도 태양전지 이용률(백서 가정) | > 95 % | Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`) |
| 월야 전력당 태양전지·배터리 질량(선행 추정) | 5–7 kg/W | Van Velson et al. 2024 (`ttu_ices_lunar_night`) |
| TPU 칩 영구 고장 없던 최대 양성자 선량 | 15 krad(Si) | Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`) |

### 아직 열린 문제

- 우리 Li₆PS₅Cl과 Li₅.₄PS₄.₄Cl₁.₆ 계산을 저장 설계에 이을 셀 조건은 아직 정해지지 않았다. 팩 내부 셀의 온도와 압력, 그리고 임무 온도와 방전율에서 완성 셀이 내는 가용 에너지와 수명 말 용량 유지율이 필요하다. 밀도범함수이론 계산만으로는 질량식에 넣을 셀 specific energy나 허용 방전 깊이를 정할 수 없다. [근거: Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]
- 일식이나 비상 때 유지할 부하와 그 시간은 아직 정해지지 않았다. Turyshev 2026의 정비 분석은 일식 중 연산 부하를 낮췄을 때의 배터리 질량을 계산하지 않았다. Bargatin et al. 2025에는 임무 기간 전체의 일조 이력도, 자세 이탈이나 재기동 때의 전력 이력도 제시되지 않았다. 우리 임무 모델에서 독립 추론의 배터리 부하를 정하려면 일식 동안 미룰 수 있는 요청의 양부터 알아야 한다. [근거: Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]
- 반복되는 일식 방전과 열 사이클이 수명에 주는 영향은 아직 검증되지 않았다. Turyshev 2026의 정비 분석에서 배터리 교체 주기는 수명 모델의 결과가 아니라 입력값이다. 검토 측은 일식마다 주어진 방전 깊이로 쓴 뒤에도 가정한 수명 말 용량이 남는지 검증되지 않았다고 지적한다. Chen et al. 2026의 칩 수명 계산에도 온도 변동 폭과 반복 횟수가 빠졌다는 것이 검토 측의 판단이다. [근거: Chen et al. 2026 (`chen2026_hot_ai_cold_space_thermal_scheduling`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]
- 방사선과 전자빔을 다룬 두 결과는 모두 전지 소재의 우주 방사선 내구성을 직접 보여 주지 않는다. Agüera y Arcas et al.의 양성자 시험이 잰 것은 실리콘 연산 칩의 총이온화선량이어서, 우리 전지 소재의 방사선 손상 계산에 그대로 쓸 수 없다. 검토 측은 Peng et al. 2023이 관찰한 산화물 표면의 전자빔 대전도 황화물 벌크의 원자 변위 손상이나 우주 방사선 내구성의 직접 증거로 보지 않는다. [근거: Agüera y Arcas et al. 1946 (`arcas2025_suncatcher`); Peng et al. 2023 (`peng2023_ebeam_charging_li_growth`)]

### 먼저 읽을 논문

1. Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`) — 연산 장비에 전달할 전력을 기준으로 위성 질량, 지상 통신 한계, 고장에 따른 비용을 한 틀에서 계산해 나머지 논문을 읽는 기준이 된다.
2. Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) — 일식용 배터리의 에너지와 시스템 질량, 교체 물량을 함께 계산해 궤도 선택이 배터리 부담을 어떻게 바꾸는지 보여 준다.
3. Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`) — 큰 배터리 없이 연속 운전한다는 구상의 근거와 검토 측이 짚은 빈칸을 함께 볼 수 있다.
4. Van Velson et al. 2024 (`ttu_ices_lunar_night`) — 달의 밤에 열을 지키는 열스위치를 진공에서 시험해 궤도 연산과 다른 달 임무의 열 문제를 보여 준다.
5. Rajiv Thummala & Gregory Falco 2025 (`thummala2025_when_compute_2512_17054`) — 우리 배터리 설계에서 배터리가 감당할 연산 부하를 좁히는 데 쓸 작업 선택 절차를 제시한다.

## 이 장의 논문 (12편)

제 축의 장(주 장)은 그대로 두고 이 장에도 실은 논문이다. 우주 표지는 digest 의 `space:` 주석 그대로다.

| digest | 저자 · 연도 | 제목 | 주 장 | 우주 표지 | 한 줄 결론 |
|---|---|---|---|---|---|
| `ascend_horizon` |  | ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND 컨소시엄 (EU Horizon Europe) | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp=H6 · claim=V07 | 유럽의 우주 데이터센터 타당성 조사는 궤도에서 조립할 발전·방열 구조를 제시했지만 배터리 탑재 여부는 밝히지 않았다. |
| `arcas2025_suncatcher` | Agüera y Arcas et al. 1946 | Toward a future space-based, highly scalable AI infrastructure system design | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A · hyp=H6 · claim=V06,V30 | 태양광 위성을 가까운 편대로 묶으면 상용 광송수신기로 링크당 ~10 Tbps의 연산망을 구성할 수 있다는 계산이다. |
| `gao2023_gamma_radiation_li_metal_battery_component_degradation` | Gao et al. 2023 | Radiation effects on lithium metal batteries | 인접 분야와 기초 이론 (`se-adjacent`) | scenario= · hyp= · claim=V17 | 20 kGy의 감마선을 쬔 셀은 대조군보다 용량 유지율이 낮았고, 부품별 시험에서는 전해질만 조사한 셀의 감소폭이 가장 컸다. |
| `peng2023_ebeam_charging_li_growth` | Peng et al. 2023 | Unraveling Li growth kinetics in solid electrolytes due to electron beam charging | 다른 전해질 계열 (`se-family`) | scenario= · hyp= · claim=V17 | 원문은 전자빔을 받은 가닛 표면이 국소적으로 양전하를 띠면서 모체 격자를 유지한 채 Li를 내놓는다고 해석했다. |
| `feilden2024_starcloud_train_ai_in_space` | Feilden 2024 | Why we should train AI in space | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A · hyp= · claim=V30 | 햇빛이 거의 끊기지 않는 궤도에서 큰 배터리 없이 학습 전력을 대고, 연산에서 생긴 열은 방열판으로 내보낸다는 구상이다. |
| `ttu_ices_lunar_night` | Van Velson et al. 2024 | Thermal Switch Development for Small Rover Lunar Night Survival | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=D · hyp=H6 · claim=V28 | 벨로즈 간격을 넓힌 열진공 재시험에서 냉각판이 −150 °C 아래로 식어도 프레임과 벨로즈는 약 −15 °C에 머물렀다. |
| `bargatin2025_tether_2512_09044` | Bargatin et al. 2025 | Tether-Based Architecture for Solar-Powered Orbital AI Data Centers | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A · hyp= · claim= | 지구 그림자를 피하는 궤도를 택해 일식용 저장을 생략하고, 각 노드에서 만든 태양광 전력을 그 자리에서 추론에 쓴다는 구상이다. |
| `thummala2025_when_compute_2512_17054` | Rajiv Thummala & Gregory Falco 2025 | When to compute in space | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp= · claim= | 가상 침입 탐지에서는 궤도 데이터센터가 근소하게 앞섰고, 가상 인공지능 학습에서는 지상 데이터센터가 앞섰다. |
| `chen2026_hot_ai_cold_space_thermal_scheduling` | Chen et al. 2026 | Hot AI in Cold Space: Thermal-Crosstalk-Aware Scheduling for Sustainable Orbital AI Clusters | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A · hyp=H6 · claim=V29 | 잘 식는 노드에 일을 더 주자 가장 뜨거운 칩의 반복 평균 온도는 낮아졌지만, 연산 이용률은 위성 편대보다 액체 냉각 구조에서 더 크게 올랐다. |
| `turyshev2026a_space_ai_dc_physics` | Slava G. Turyshev 2026 | Orbital Data Centers: Spacecraft Constraints and Economic Viability | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp=H6 · claim= | 그림자 통과가 없는 고일조 설계에서도 연산 부하 1 MW를 유지하려면 태양전지판 5,640 m²와 350 K 방열판 2,500 m²가 필요하다. |
| `turyshev2026b_orbital_ai_dc_eclipse_battery` | Turyshev 2026 | Operations, Maintenance, and Industrial Scaling of MW-Class Orbital Data Centers | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp=H6 · claim=V08 | 연속 운전이 목표라면 고일조 궤도의 이점은 처음 싣는 배터리뿐 아니라 이후 보급할 교체분까지 줄이는 데 있다. |
| `vanberkel2026_interconnect_bottlenecks` | Kees van Berkel 2026 | The Cost and Network Limits of Space-Based AI Compute | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp= · claim= | 위성 안에서 끝나는 추론은 지상 랙과 같은 성능 상한을 가질 수 있지만, 토러스로 연결한 군집의 학습은 위성 간 대역폭에 막힌다. |
