# 우주 임무 · 시스템 요구

우주배터리 · 장 `space-mission` · 논문 12편 · 읽기 카드 12편

> 우주 데이터센터 · 위성 · 달 · 심우주 임무가 전지에 요구하는 것과 열관리 · 질량 예산.

## 장 서문 — 궤도 연산의 배터리 요구는 일식 가정이 정한다

*읽기 카드 12편을 엮어 쓴 글 · 항목 29개 중 29개 검증 통과 · 2026-12-23*

우주 임무가 전지에 요구하는 것은 일식이나 월야 동안 유지할 부하, 셀이 겪을 온도, 발사하고 보급할 질량으로 정해진다. 궤도 데이터센터 제안 여러 편은 긴 일조를 근거로 큰 배터리를 빼려 한다. 그러나 일식 길이와 배터리 사양을 함께 공개한 문서는 없다. [근거: ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`); Agüera y Arcas et al. 2026 (`arcas2025_suncatcher`); Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

일식용 배터리 에너지와 질량을 정량한 것은 Turyshev 2026의 두 논문이다. 전지 소재의 방사선 손상과 월야 보온은 지상 시험의 부분 결과에 머문다. [근거: Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`); Gao et al. 2023 (`gao2023_gamma_radiation_li_metal_battery_component_degradation`); Van Velson et al. 2024 (`ttu_ices_lunar_night`)]

### 일식 저장은 필요한가

궤도 데이터센터 제안 여러 편은 궤도를 골라 일식 저장을 줄이거나 없애려 한다. Feilden 2024는 새벽·황혼 태양동기궤도의 태양전지 이용률을 > 95 %로 잡고 대규모 배터리 저장 없이 연산을 이어갈 수 있다고 본다. Bargatin et al. 2025는 고도 약 1,600 km의 새벽–황혼 궤도에서 지구 그림자를 피한다고 전제해 일식용 저장을 생략했다. Agüera y Arcas et al. 2026도 새벽·황혼 태양동기 저궤도를 택했지만, 검토 측이 확인한 저자판에는 일식 길이도 그동안의 전력 공급 방식도 나오지 않는다. ASCEND 컨소시엄의 공개자료에도 식 동안 유지할 부하와 배터리 정격에너지가 없다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Agüera y Arcas et al. 2026 (`arcas2025_suncatcher`); ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`)]

검토 측은 거의 연속인 일조와 무정전 전력 공급을 구분한다. Bargatin et al. 2025에는 자세 이탈이나 재기동 때의 전력 이력이 없어 비상 전원까지 불필요하다고 판단할 수 없다. Turyshev 2026의 경제성 논문에서 유효 일조율 0.95는 운용 여유를 포함하므로, 검토 측은 나머지를 실제 방전 시간으로 읽지 않는다. Turyshev 2026의 정비 논문은 고일조 궤도라는 이름만으로 상시 일조를 가정할 수 없다고 명시했다. 그 고일조 기준 설계에도 검토 측이 부품표에서 곱해 얻은 약 0.70 t/MW의 배터리가 남는다. [근거: Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]

### 일식 배터리의 질량

일식 동안 연산을 유지하면 저장 에너지와 재충전용 발전 용량이 함께 늘어난다. Turyshev 2026의 정비 논문은 냉각과 전력 변환을 포함한 총부하를 35 분 유지하려면 배터리가 0.729 MWh를 전달해야 한다고 계산했다. 같은 논문에서 고장 대비 중복 장치를 뺀 배터리 시스템 질량은 4.9–9.7 t/MW다. 이 배터리를 주기적으로 전량 교체하면 교체분만 0.8–1.6 t/(MW·yr)를 보급해야 한다. 경제성 논문의 고일조 예는 식 시간을 0 h로 두어 식 대비 셀 질량이 없다. [근거: Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`)]

두 논문의 질량 값은 서로 다른 대상을 세므로 그대로 견줄 수 없다. 정비 논문의 4.9–9.7 t/MW는 시스템 기준이고, 별도 가정의 7.6 t/MW는 포장·전력전자·중복·열제어를 뺀 셀 질량이다. 경제성 논문의 저장 질량도 셀 기준이며 팩 외함과 가압 구조, 열제어 장치를 포함하지 않는다. 검토 측은 시스템 specific energy 75–150 Wh/kg의 출처가 없고 범위 상단이 낙관적이라고 본다. 월야에 관해서는 Van Velson et al. 2024가 인용한 5–7 kg/W가 있지만, 검토 측은 이를 열스위치로 실제 절감한 질량이 아닌 선행 추정으로 본다. [근거: Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Van Velson et al. 2024 (`ttu_ices_lunar_night`)]

### 셀 온도의 공백

카드에 나온 궤도 온도는 연산 칩이나 방열면의 값이고 배터리 셀의 운용 온도는 없다. Feilden 2024는 방열판 순방열을 633.08 W/m²로 계산했고, 검토 측은 지구 적외선 흡수를 고쳐 584.76 W/m²로 낮췄다. Bargatin et al. 2025의 약 80 °C는 연산기 냉각 목표다. Turyshev 2026의 350 K는 위성 폐열을 버리는 방열면 온도이고, van Berkel 2026의 방열판 온도도 연산기 동작온도에서 나왔다. Chen et al. 2026의 열지도 역시 연산 칩의 반복 평균 모의 온도이며 일식과 태양 직사를 뺀 환경의 결과다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`); Chen et al. 2026 (`chen2026_hot_ai_cold_space_thermal_scheduling`)]

달 표면 임무에서는 열을 내보내는 경로보다 밤에 열을 지키는 경로가 문제다. Van Velson et al. 2024는 벨로즈 간격을 넓힌 열진공 재시험에서 냉각판이 −150 °C 아래로 식어도 프레임과 벨로즈가 약 −15 °C에 머물렀다고 보고했다. 검토 측은 이 온도를 평형 접촉온도나 배터리 셀 온도로 보지 않는다. 히터 차단 구간은 약 33 h여서 336 h 무가열 생존이나 일출 뒤 배터리 재시동을 입증하지 않는다. [근거: Van Velson et al. 2024 (`ttu_ices_lunar_night`)]

### 방사선 근거의 범위

전지 소재의 방사선 자료는 지상 조사 시험 두 편이며, 둘 다 황화물 전고체전지를 다루지 않는다. Gao et al. 2023에서 20 kGy 감마선을 쬔 LFP 리튬금속 셀의 용량 유지율은 대조군 90.9 %에 비해 조사군 69.6 %로 낮았다. 부품별 시험에서는 세 양극 모두 전해질만 조사했을 때 감소폭이 가장 컸다. 원문은 용매에서 생긴 라디칼이 LiPF₆ 분해를 촉진했다고 해석했다. 검토 측은 부품별 감소폭을 셀 전체 손실의 몫으로 더할 수 없다고 본다. [근거: Gao et al. 2023 (`gao2023_gamma_radiation_li_metal_battery_component_degradation`)]

Peng et al. 2023은 전자빔을 받은 Al 도핑 LLZO 표면에서 금속 Li가 자라는 것을 관찰했다. 원문은 국소 양대전이 격자를 유지한 채 Li를 빼낸다고 해석했지만, 검토 측은 격자가 남았다는 관찰과 이 해석을 구분한다. 검토 측은 이 결과를 황화물 벌크의 원자 변위 손상이나 우주 방사선 내구성의 직접 증거로 보지 않는다. Agüera y Arcas et al. 2026의 칩 하나는 15 krad(Si)까지 누적 선량에 따른 영구 고장이 없었지만, 우리 전지 소재 계산에는 실리콘 소자의 총이온화선량을 그대로 쓸 수 없다. 우리에게 Gao et al. 2023은 액체 전지의 비교 사례이지 황화물 전고체전지가 더 강하다는 증거가 아니다. [근거: Peng et al. 2023 (`peng2023_ebeam_charging_li_growth`); Agüera y Arcas et al. 2026 (`arcas2025_suncatcher`); Gao et al. 2023 (`gao2023_gamma_radiation_li_metal_battery_component_degradation`)]

### 부하와 경제성 조건

배터리가 감당할 부하는 어떤 연산을 궤도에 남기고 일식 동안 무엇을 유지하느냐로 정해진다. Thummala and Falco 2025의 모델에서 가상 침입 탐지는 궤도 데이터센터가 0.745로 비행컴퓨터의 0.742를 앞섰고, 가상 학습은 지상 TPU가 0.784로 저궤도 TPU의 0.675를 앞섰다. 검토 측은 침입 탐지의 순위 역전을 공개된 입력만으로 재현할 수 없다고 본다. van Berkel 2026은 위성 한 기 안에서 끝나는 추론은 지상 랙과 성능 상한이 같지만 군집 학습은 위성 간 대역폭에 막힌다고 계산했다. 우리 임무 모델에서는 일식 동안 미룰 수 있는 요청량과 동기식 학습에서 다른 위성을 기다리며 쓰는 전력까지 부하에 넣어야 한다. [근거: Rajiv Thummala & Gregory Falco 2025 (`thummala2025_when_compute_2512_17054`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]

발사비와 지상 비용의 비교는 논문마다 넣은 항목이 달라 결론이 엇갈린다. Agüera y Arcas et al. 2026은 비교 위성의 전력당 연간 발사비가 ~$810/kW/y로 지상 전기료 범위에 든다고 계산했다. Feilden 2024의 비용표는 지상 $167m, 우주 $8.2m를 적었지만, 검토 측은 이 합계를 총소유비용으로 보지 않는다. Turyshev 2026의 경제성 논문이 역산한 허용 단가 상한은 원문이 구한 발사 단독 단가보다 낮다. van Berkel 2026은 기본 광링크 토러스에서 학습비를 지상의 100배 이상으로 추정했지만 궤도 학습 실측은 없다. [근거: Agüera y Arcas et al. 2026 (`arcas2025_suncatcher`); Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| 35 분 일식 배터리 시스템 질량 | 4.9–9.7 t/MW | Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) |
| 일식 배터리 연평균 교체 물량 | 0.8–1.6 t/(MW·yr) | Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) |
| 550 km 최장 식 전부하 저장에너지 | 0.742 MWh | Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`) |
| 고일조 설계 발전·방열계 질량 | 29.4 kg/kW | Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`) |
| 새벽·황혼 궤도 태양광 이용률 가정 | > 95 % | Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`) |
| 월야 전력당 태양전지·배터리 추가 질량 | 5–7 kg/W | Van Velson et al. 2024 (`ttu_ices_lunar_night`) |
| 20 kGy 조사 셀 유지율(NCM811·LFP·LCO) | 57.7 / 69.6 / 70.3 % | Gao et al. 2023 (`gao2023_gamma_radiation_li_metal_battery_component_degradation`) |
| TPU 칩 영구 고장 없던 최대 선량 | 15 krad(Si) | Agüera y Arcas et al. 2026 (`arcas2025_suncatcher`) |

### 아직 열린 문제

- 저장 없이 운전한다는 제안들의 배터리 요구는 일식 길이와 비상 부하가 없어 계산할 수 없다. Feilden 2024와 Bargatin et al. 2025, Agüera y Arcas et al. 2026은 일식 시간이나 자세 이탈 때의 전력 이력을 제시하지 않았다. Turyshev 2026의 정비 논문도 기준 궤도의 일식 시간과 기준 배터리의 사용 가능 에너지를 명시하지 않았고, 교체 주기는 수명 모델의 결과가 아닌 입력값이다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Agüera y Arcas et al. 2026 (`arcas2025_suncatcher`); Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`)]
- 셀 온도와 압력의 경계조건을 주는 카드가 없다. 우리 Li₆PS₅Cl과 Li₅.₄PS₄.₄Cl₁.₆ 계산을 저장 설계에 연결하려면 팩 내부 셀의 온도·압력 조건과, 임무 온도와 방전율에서 측정한 셀 가용 에너지와 수명 말 용량 유지율이 필요하다. [근거: Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`)]
- 궤도 방사선이 황화물 고체전해질에 주는 손상은 시험되지 않았다. 감마선 결과는 액체 전해질 셀의 것이고, 전자빔 결과는 촬영 중인 산화물 표면의 것이다. [근거: Gao et al. 2023 (`gao2023_gamma_radiation_li_metal_battery_component_degradation`); Peng et al. 2023 (`peng2023_ebeam_charging_li_growth`)]
- 전고체전지의 넓은 허용온도가 열관리 질량을 줄이는지는 계산되지 않았다. 우리 비교에서는 배터리와 무관하게 필요한 연산기 방열판을 절감분에서 빼야 한다. 방열판과 히터의 절감분이 가압 구조와 포장의 추가 질량보다 큰지 따져야 하며, 줄일 방열판 면적은 셀 자체 발열과 충방전 효율, 셀과 방열판 사이의 열저항을 알아야 구할 수 있다. [근거: ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND … (`ascend_horizon`); Bargatin et al. 2025 (`bargatin2025_tether_2512_09044`); Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`); Kees van Berkel 2026 (`vanberkel2026_interconnect_bottlenecks`)]

### 먼저 읽을 논문

1. Slava G. Turyshev 2026 (`turyshev2026a_space_ai_dc_physics`) — 연산 부하에서 버스 전력, 식 에너지, 발전·방열 면적과 질량까지 잇는 계산 틀을 가장 완결된 형태로 제시한다.
2. Turyshev 2026 (`turyshev2026b_orbital_ai_dc_eclipse_battery`) — 일식용 배터리의 시스템·셀 질량과 교체 보급량을 같은 요구 에너지에서 구분해 보여 준다.
3. Feilden 2024 (`feilden2024_starcloud_train_ai_in_space`) — 큰 배터리 없이 운전한다는 대표 주장과 검토 측이 지적한 사양의 공백을 함께 볼 수 있다.
4. Van Velson et al. 2024 (`ttu_ices_lunar_night`) — 월야 보온의 열경로를 실제 열진공 시험으로 다룬 유일한 카드이며 시험이 입증하는 범위가 명확히 갈려 있다.
5. Gao et al. 2023 (`gao2023_gamma_radiation_li_metal_battery_component_degradation`) — 전지 부품별 방사선 손상을 비교한 유일한 셀 시험이다.

## 이 장의 논문 (12편)

제 축의 장(주 장)은 그대로 두고 이 장에도 실은 논문이다. 우주 표지는 digest 의 `space:` 주석 그대로다.

| digest | 저자 · 연도 | 제목 | 주 장 | 우주 표지 | 한 줄 결론 |
|---|---|---|---|---|---|
| `ascend_horizon` |  | ASCEND 타당성 조사 (유럽 우주 데이터센터) — ASCEND 컨소시엄 (EU Horizon Europe) | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp=H6 · claim=V07 | 유럽의 우주 데이터센터 타당성 조사는 궤도에서 조립할 발전·방열 구조를 제시했지만 배터리 탑재 여부는 밝히지 않았다. |
| `gao2023_gamma_radiation_li_metal_battery_component_degradation` | Gao et al. 2023 | Radiation effects on lithium metal batteries | 인접 분야와 기초 이론 (`se-adjacent`) | scenario= · hyp= · claim=V17 | 20 kGy의 감마선을 쬔 셀은 대조군보다 용량 유지율이 낮았고, 부품별 시험에서는 전해질만 조사한 셀의 감소폭이 가장 컸다. |
| `peng2023_ebeam_charging_li_growth` | Peng et al. 2023 | Unraveling Li growth kinetics in solid electrolytes due to electron beam charging | 다른 전해질 계열 (`se-family`) | scenario= · hyp= · claim=V17 | 원문은 전자빔을 받은 가닛 표면이 국소적으로 양전하를 띠면서 모체 격자를 유지한 채 Li를 내놓는다고 해석했다. |
| `feilden2024_starcloud_train_ai_in_space` | Feilden 2024 | Why we should train AI in space | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A · hyp= · claim=V30 | 햇빛이 거의 끊기지 않는 궤도에서 큰 배터리 없이 학습 전력을 대고, 연산에서 생긴 열은 방열판으로 내보낸다는 구상이다. |
| `ttu_ices_lunar_night` | Van Velson et al. 2024 | Thermal Switch Development for Small Rover Lunar Night Survival | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=D · hyp=H6 · claim=V28 | 벨로즈 간격을 넓힌 열진공 재시험에서 냉각판이 −150 °C 아래로 식어도 프레임과 벨로즈는 약 −15 °C에 머물렀다. |
| `bargatin2025_tether_2512_09044` | Bargatin et al. 2025 | Tether-Based Architecture for Solar-Powered Orbital AI Data Centers | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A · hyp= · claim= | 지구 그림자를 피하는 궤도를 택해 일식용 저장을 생략하고, 각 노드에서 만든 태양광 전력을 그 자리에서 추론에 쓴다는 구상이다. |
| `thummala2025_when_compute_2512_17054` | Rajiv Thummala & Gregory Falco 2025 | When to compute in space | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp= · claim= | 가상 침입 탐지에서는 궤도 데이터센터가 근소하게 앞섰고, 가상 인공지능 학습에서는 지상 데이터센터가 앞섰다. |
| `arcas2025_suncatcher` | Agüera y Arcas et al. 2026 | Toward a future space-based, highly scalable AI infrastructure system design | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A · hyp=H6 · claim=V06,V30 | 태양광 위성을 가까운 편대로 묶으면 상용 광송수신기로 링크당 ~10 Tbps의 연산망을 구성할 수 있다는 계산이다. |
| `chen2026_hot_ai_cold_space_thermal_scheduling` | Chen et al. 2026 | Hot AI in Cold Space: Thermal-Crosstalk-Aware Scheduling for Sustainable Orbital AI Clusters | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A · hyp=H6 · claim=V29 | 잘 식는 노드에 일을 더 주자 가장 뜨거운 칩의 반복 평균 온도는 낮아졌지만, 연산 이용률은 위성 편대보다 액체 냉각 구조에서 더 크게 올랐다. |
| `turyshev2026a_space_ai_dc_physics` | Slava G. Turyshev 2026 | Orbital Data Centers: Spacecraft Constraints and Economic Viability | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp=H6 · claim= | 그림자 통과가 없는 고일조 설계에서도 연산 부하 1 MW를 유지하려면 태양전지판 5,640 m²와 350 K 방열판 2,500 m²가 필요하다. |
| `turyshev2026b_orbital_ai_dc_eclipse_battery` | Turyshev 2026 | Operations, Maintenance, and Industrial Scaling of MW-Class Orbital Data Centers | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp=H6 · claim=V08 | 연속 운전이 목표라면 고일조 궤도의 이점은 처음 싣는 배터리뿐 아니라 이후 보급할 교체분까지 줄이는 데 있다. |
| `vanberkel2026_interconnect_bottlenecks` | Kees van Berkel 2026 | The Cost and Network Limits of Space-Based AI Compute | 인접 분야와 기초 이론 (`se-adjacent`) | scenario=A,B · hyp= · claim= | 위성 안에서 끝나는 추론은 지상 랙과 같은 성능 상한을 가질 수 있지만, 토러스로 연결한 군집의 학습은 위성 간 대역폭에 막힌다. |
