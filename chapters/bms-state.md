# 셀 모델 · 상태 추정 · 안전

전지 진단 · BMS · 장 `bms-state` · 논문 17편 · 읽기 카드 17편

> P2D · SPM · 박막 셀 모델과 파라미터 식별, 상태 추정, 내부 단락 검출과 능동 BMS.

## 장 서문 — 맞는 곡선이 맞는 매개변수를 보장하지 않는다

*읽기 카드 17편을 엮어 쓴 글 · 항목 30개 중 30개 검증 통과 · 2026-12-07*

셀 모형의 매개변수를 측정 곡선에서 하나로 정할 수 있는지가 이 논문들의 공통 질문이다. 그 모형이 상태 추정과 안전 진단에 무엇을 넘기는지도 함께 묻는다. [근거: Danilov D. et al. 2011 (`danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit`); Bizeray et al. 2019 (`bizeray2019_spm-identifiability-parameter-estimation`); Kim Y. et al. 2019 (`kim2019_assb-ekf-soc-estimation-weak-observability`); Khalik Z. et al. 2021 (`khalik2021_dfn-grouping-sensitivity-parameter-estimation`); Lai et al. 2025 (`lai2025_balanced-capacity-isc-detection-modules`); Li et al. 2026 (`li2026_safety-aware-bms-active-intelligence`)]

여러 편이 곡선은 잘 맞춘다. 그러나 검토 측 재계산에서는 매개변수가 묶음으로만 정해지거나, 같은 곡선에 서로 다른 값이 맞는다. [근거: Danilov D. et al. 2011 (`danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit`); Kazemi N. et al. 2019 (`kazemi2019_thin-film-assb-model-accuracy-improvement`); Khalik Z. et al. 2021 (`khalik2021_dfn-grouping-sensitivity-parameter-estimation`); Lu D. et al. 2022 (`lu2022_nondestructive-eis-lumped-dfne-parameter-estimation`); Iwakiri et al. 2024 (`iwakiri2024_new-ssb-model-parameter-estimation-sensitivity`)]

팩 수준에서는 균등화 전하로 단락을 정량한 실측이 한 편 있다. 고체전지 BMS 요구는 1차 측정 없는 종설과 논평에 머문다. [근거: Lai et al. 2025 (`lai2025_balanced-capacity-isc-detection-modules`); Biçer et al. 2025 (`bicer2025_ssb-chemistry-bms-thermal-assembly-critical-review`); Li et al. 2026 (`li2026_safety-aware-bms-active-intelligence`); Liang et al. 2026 (`liang2026_pulse-excitation-active-bms-comment`)]

### 손실은 어디에 걸리나

같은 박막 모형 계보 안에서도 손실을 정하는 요인을 두고 답이 갈린다. Danilov et al. 2011은 고체전해질 수송이 전체 과전압의 적어도 절반이라고 적었다. 검토 측은 51.2C 전해질 몫의 시간 평균을 45 %로 읽고, 그 몫이 Li⁺ 운반률 0.15인 이원 전해질 가정에서 나온다고 본다. Raijmakers et al. 2020은 방전, 이완, 임피던스를 한 벌 매개변수로 맞춘 모형에서 LiPON 과전압을 가장 큰 손실로 보았다. 반면 Kazemi et al. 2019는 양극 확산계수를 율 성능의 주된 인자로 결론 냈고, Iwakiri et al. 2024는 양극 확산이 용량을 정한다고 적었다. [근거: Danilov D. et al. 2011 (`danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit`); Raijmakers L.H.J. et al. 2020 (`raijmakers2020_thin-film-assb-model-double-layer-dc-ac-joint-fit`); Kazemi N. et al. 2019 (`kazemi2019_thin-film-assb-model-accuracy-improvement`); Iwakiri et al. 2024 (`iwakiri2024_new-ssb-model-parameter-estimation-sensitivity`)]

이 분해는 모형 구조가 바뀌면 따라 움직인다. 같은 DNN 곡선을 Danilov et al. 2011 모형과 Kazemi et al. 2019 모형이 맞추면서 운반수 t₊가 0.15에서 0.99로 바뀌었다. 과전압을 확산 항과 이동 항으로 나누는 틀은 액체 LiPF₆ 전해질을 다룬 Danilov et al. 2008에서 왔다. 검토 측은 이 원전에 고체 전해질의 근거가 없고, 고체 모형들이 가져간 것은 식의 꼴이라고 본다. Ansah et al. 2021도 같은 해리 수송을 Li₆PS₅Cl 셀에 이식했는데, 검토 측은 인쇄된 기하로는 0.1 C 이용률 상한이 0.124 %에 그친다고 계산했다. [근거: Kazemi N. et al. 2019 (`kazemi2019_thin-film-assb-model-accuracy-improvement`); Danilov D. et al. 2011 (`danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit`); Danilov D. et al. 2008 (`danilov2008_liquid-electrolyte-transport-electroneutrality-dissociation`); Ansah S. et al. 2021 (`ansah2021_assb-fem-parametric-sweep-thickness-diffusivity`)]

### 무엇이 식별되나

식별성을 직접 따진 논문들은 개별 매개변수가 아니라 묶음이 정해진다는 데서 만난다. Bizeray et al. 2019는 전극 OCV를 안다는 전제에서 선형화 SPM의 τ_d⁺, τ_d⁻, R_ct 세 개만 식별되고, OCV가 평탄한 전극의 τ_d는 식별되지 않는다고 적었다. Khalik et al. 2021은 D̂_s = D_s/R_s² 같은 묶음으로 DFN 매개변수를 다시 매개화했다. 원문은 감도 순위 위쪽 12개만 맞춰도 출력 전압이 맞는다고 적었다. Lu et al. 2022는 소신호 전달함수에서 ψ̄, n̄e, κ̄D가 비로만 나타나고 R_c와 1/κ̄^s가 선형으로 갈리지 않는다고 스스로 밝혔다. [근거: Bizeray et al. 2019 (`bizeray2019_spm-identifiability-parameter-estimation`); Khalik Z. et al. 2021 (`khalik2021_dfn-grouping-sensitivity-parameter-estimation`); Lu D. et al. 2022 (`lu2022_nondestructive-eis-lumped-dfne-parameter-estimation`)]

박막 고체전지 적합에서도 같은 축퇴가 검토 측 계산으로 드러난다. 검토 측은 Kazemi et al. 2019 모형의 끝 용량이 D/M²와 c_max·M만 정하고, Iwakiri et al. 2024 모형의 양극 쪽은 D_M⊕·a_max / I 한 조합만 본다고 본다. Iwakiri et al. 2024의 전자 확산계수 적합값은 5.2400×10⁻³ m² s⁻¹로, 문헌값 5.06×10⁻¹³보다 10 자릿수 크다. 검토 측은 전자 확산의 둔감을 물리가 아니라 이 적합점의 성질로 읽는다. Danilov et al. 2011에서도 검토 측의 국소 Fisher 계산은 전해질 매개변수 넷이 상관 0.98 이상의 한 묶음으로만 정해진다고 보였다. [근거: Kazemi N. et al. 2019 (`kazemi2019_thin-film-assb-model-accuracy-improvement`); Iwakiri et al. 2024 (`iwakiri2024_new-ssb-model-parameter-estimation-sensitivity`); Danilov D. et al. 2011 (`danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit`)]

### 검증이 가리는 것

검증으로 제시된 일치는 상당수가 적합에 쓴 자료와의 일치다. Raijmakers et al. 2020이 측정과 대조한 자료는 모두 적합 자료였고 보류 자료는 없다. Kazemi et al. 2019의 정확도 개선은 정량 지표 없이 같은 자료의 상수 D와 견준 결과이고, 자료 간 이전 시험은 원문 스스로 실패로 적었다. Ansah et al. 2021은 평균 R² 0.96을 근거로 들었지만, 검토 측은 Pearson 상관이 상수 이동과 척도에 불변이라고 지적한다. Deng et al. 2021의 실험 대조는 Danilov et al. 2011의 곡선을 빌렸고, 검토 측은 모형도 같은 곡선에서 뽑은 외삽 EMF로 계산되었다고 읽는다. [근거: Raijmakers L.H.J. et al. 2020 (`raijmakers2020_thin-film-assb-model-double-layer-dc-ac-joint-fit`); Kazemi N. et al. 2019 (`kazemi2019_thin-film-assb-model-accuracy-improvement`); Ansah S. et al. 2021 (`ansah2021_assb-fem-parametric-sweep-thickness-diffusivity`); Deng Z. et al. 2021 (`deng2021_assb-reduced-order-model-pade-polynomial`); Danilov D. et al. 2011 (`danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit`)]

합성 시험도 모형 오차가 들어가면 매개변수 복원이 흔들린다. Khalik et al. 2021의 합성 셀에서 매개변수 RMSE 중앙값은 0.30이고 무작위 기준은 0.43이다. 확산 계수의 농도 의존이나 EMF 오차를 넣으면 이 값이 무작위 수준이 된다. Lu et al. 2022의 가상 셀은 펄스 매개변수를 참값으로 고정한 부분 집합에서만 잘 복원되었고, 전체 집합에서는 출력이 맞아도 여러 매개변수가 어긋났다. 검토 측은 Bizeray et al. 2019의 합성 시험을 같은 모델 무잡음 자료의 역범죄로 보고, Shao et al. 2022의 응력 항이 OCP의 Frumkin 항과 같은 꼴이라 곡선 일치가 역학 결합을 시험하지 못한다고 본다. [근거: Khalik Z. et al. 2021 (`khalik2021_dfn-grouping-sensitivity-parameter-estimation`); Lu D. et al. 2022 (`lu2022_nondestructive-eis-lumped-dfne-parameter-estimation`); Bizeray et al. 2019 (`bizeray2019_spm-identifiability-parameter-estimation`); Shao Y.-q. et al. 2022 (`shao2022_thin-film-assb-mechano-electrochemical-stress-partial-molar-volume`)]

### 축약과 상태 추정

축약 모형은 단자 전압을 가깝게 따라가면서도 내부 과전압의 오차를 숨길 수 있다. Deng et al. 2021의 3차 Padé ROM은 같은 매개변수의 PDE 대비 축척 UDDS에서 전압 RMSE 2.60 mV를 냈고, 같은 프로파일의 최대 오차는 40.5 mV였다. 같은 10C 실행에서 전압 최대 오차는 4.6 mV였고, 확산 과전압의 최대 오차는 76.3 mV였다. 검토 측은 전압이 표면 농도만 보기 때문에 이 오차가 평형 전위 오차와 상쇄된다고 해석한다. [근거: Deng Z. et al. 2021 (`deng2021_assb-reduced-order-model-pade-polynomial`)]

추정기와 식별 모형에서는 모형 불일치가 편향이나 구조 의존 해석으로 남는다. Kim et al. 2019는 전해질 농도를 상태에 넣은 EKF3가 OCV 평탄 구간의 SOC 오차를 9%에서 5%로 줄였다고 적었다. 검토 측 재현에서 그 9% 오차는 축약 모형의 출력 오차가 평탄 기울기로 증폭된 편향이었고, 근거는 합성 실행 하나다. Firouz et al. 2020은 양극층 고체전해질을 γ-Li₃PS₄로 바꾼 셀의 SINAD가 15 dB 아래로 떨어진 비선형을 블록 모형으로 맞췄다. 검토 측은 두 정적 블록 사이에 이득과 오프셋의 구조적 비식별이 있어, 블록별 물리 배정이 구조 선택에 달렸다고 본다. [근거: Kim Y. et al. 2019 (`kim2019_assb-ekf-soc-estimation-weak-observability`); Firouz Y. et al. 2020 (`firouz2020_hammerstein-wiener-multisine-bla-nonlinearity-assb`)]

### 팩 진단과 능동 BMS

팩 수준에서 결함을 심고 실측으로 정량한 연구는 Lai et al. 2025 한 편이다. 균등화 전하를 SoH로 정규화해 비교한 방법은 참 SoH를 넣으면 다섯 저항 조건 모두에서 누설 전류 오차가 ±1 mA 안에 들었다. 원문은 SoH 오차 2 %에 누설 전류 오차가 100 %를 넘을 수 있다고 적었다. 검토 측은 조건마다 한 번만 돌려 폭이 없고, 식에 자기방전 항이 없어 자기방전 편차와 단락이 갈리지 않는다고 본다. [근거: Lai et al. 2025 (`lai2025_balanced-capacity-isc-detection-modules`)]

고체전지 BMS가 무엇을 감시해야 하는지는 1차 측정 없는 종설과 논평에서만 다뤄진다. Biçer et al. 2025는 압력 센서와 EIS 기반 진단을 권했지만 유지와 추적 용도로만 제시했다. Li et al. 2026은 적층압이 상태이자 제어 변수가 된다고 적고, 접촉 손실을 보통 노화와 가르는 진단이 필요하다고 했다. 검토 측은 그 진단 요구의 첫 인쇄가 Li et al. 2026 자신이라고 정리한다. Liang et al. 2026은 OED로 펄스를 설계해 식별성을 높이자고 제안했지만, 검토 측은 곱으로만 출력에 들어가는 두 파라미터는 어떤 펄스로도 가르지 못한다고 본다. [근거: Biçer et al. 2025 (`bicer2025_ssb-chemistry-bms-thermal-assembly-critical-review`); Li et al. 2026 (`li2026_safety-aware-bms-active-intelligence`); Liang et al. 2026 (`liang2026_pulse-excitation-active-bms-comment`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| LCO 전자 확산계수 적합값 | 5.2400×10⁻³ m² s⁻¹ | Iwakiri et al. 2024 (`iwakiri2024_new-ssb-model-parameter-estimation-sensitivity`) |
| DFN 추정에 충분하다고 한 매개변수 수 | 12 out of all 22 | Khalik Z. et al. 2021 (`khalik2021_dfn-grouping-sensitivity-parameter-estimation`) |
| ROM 10C 확산 과전압 최대 오차 | 76.3 mV | Deng Z. et al. 2021 (`deng2021_assb-reduced-order-model-pade-polynomial`) |
| EKF4 SOC 오차(SOC 0.1–0.4, 합성) | 9% | Kim Y. et al. 2019 (`kim2019_assb-ekf-soc-estimation-weak-observability`) |
| 셀 2 SINAD 상한(γ-Li₃PS₄ 양극층) | 15 dB | Firouz Y. et al. 2020 (`firouz2020_hammerstein-wiener-multisine-bla-nonlinearity-assb`) |
| 구속 박막 셀 압축 응력(충전 끝) | approximately 0.6 MPa | Shao Y.-q. et al. 2022 (`shao2022_thin-film-assb-mechano-electrochemical-stress-partial-molar-volume`) |
| 참 SoH에서 누설 전류 추정 오차 | ±1 mA | Lai et al. 2025 (`lai2025_balanced-capacity-isc-detection-modules`) |
| 모형과 실험의 평균 R²(0.1 C) | 0.96 | Ansah S. et al. 2021 (`ansah2021_assb-fem-parametric-sweep-thickness-diffusivity`) |

### 아직 열린 문제

- Danilov et al. 2011의 k_r는 인쇄값으로 저자 그림이 재현되지 않고 ×100 해야 맞으며, 어느 쪽이 옳은지 지면으로 가르지 못한다. 이 값은 Deng et al. 2021의 r 항 무시가 싼 근사인지도 정한다. 검토 측 재계산으로는 k_r을 ×100 하면 r 항 제거만으로 10C RMS 14.85 mV가 생긴다. [근거: Danilov D. et al. 2011 (`danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit`); Deng Z. et al. 2021 (`deng2021_assb-reduced-order-model-pade-polynomial`)]
- 박막 셀의 율속이 고체전해질 수송인지 양극 확산인지는 아직 갈리지 않는다. 답이 모형 구조와 같은 자료 위의 적합에 매여 있기 때문이다. [근거: Danilov D. et al. 2011 (`danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit`); Kazemi N. et al. 2019 (`kazemi2019_thin-film-assb-model-accuracy-improvement`); Raijmakers L.H.J. et al. 2020 (`raijmakers2020_thin-film-assb-model-double-layer-dc-ac-joint-fit`); Iwakiri et al. 2024 (`iwakiri2024_new-ssb-model-parameter-estimation-sensitivity`)]
- 접촉 손실을 보통 노화와 가르는 진단은 요구만 있고 실현된 방법이 없다. 우리 쪽에서 보면 Shao et al. 2022의 응력이 만든 용량 손실도 전압 기반 분석에서 우리가 쓰는 LAM_PE와 같은 서명으로 보인다. [근거: Biçer et al. 2025 (`bicer2025_ssb-chemistry-bms-thermal-assembly-critical-review`); Li et al. 2026 (`li2026_safety-aware-bms-active-intelligence`); Liang et al. 2026 (`liang2026_pulse-excitation-active-bms-comment`); Shao Y.-q. et al. 2022 (`shao2022_thin-film-assb-mechano-electrochemical-stress-partial-molar-volume`)]
- 추정값의 불확실성 정량이 거의 비어 있다. Bizeray et al. 2019에는 신뢰구간이나 FIM 수치가 없고, Iwakiri et al. 2024는 점추정 한 번이며, Lai et al. 2025는 반복 시험이 없다. 검토 측이 Li et al. 2026의 Table 2를 세면 보정된 불확실성을 보고한 연구는 0 / 8이다. [근거: Bizeray et al. 2019 (`bizeray2019_spm-identifiability-parameter-estimation`); Iwakiri et al. 2024 (`iwakiri2024_new-ssb-model-parameter-estimation-sensitivity`); Lai et al. 2025 (`lai2025_balanced-capacity-isc-detection-modules`); Li et al. 2026 (`li2026_safety-aware-bms-active-intelligence`)]

### 먼저 읽을 논문

1. Bizeray et al. 2019 (`bizeray2019_spm-identifiability-parameter-estimation`) — 구조적 식별성과 OCV 기울기 조건을 가장 깔끔하게 세워 뒤 논문들을 읽는 기준이 된다.
2. Khalik Z. et al. 2021 (`khalik2021_dfn-grouping-sensitivity-parameter-estimation`) — 묶음, 감도 순위, 합성 시험에 모형 오차를 넣는 설계를 실셀까지 한 번에 보여 준다.
3. Danilov D. et al. 2011 (`danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit`) — 박막 고체전지 모형 계보의 출발점이며, 인쇄 표로 그림을 다시 풀어 보는 검사가 왜 필요한지 보여 준다.
4. Kazemi N. et al. 2019 (`kazemi2019_thin-film-assb-model-accuracy-improvement`) — 같은 DNN 곡선에 다른 모형을 맞춰 전해질 값이 자릿수로 움직인 사례다.
5. Lai et al. 2025 (`lai2025_balanced-capacity-isc-detection-modules`) — 이 장에서 유일하게 결함을 심은 실팩 자료로 진단을 정량한 논문이다.

## 이 장의 논문 (17편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `danilov2008_liquid-electrolyte-transport-electroneutrality-dissociation` | Danilov D. et al. 2008 | Mathematical modelling of ionic transport in the electrolyte of Li-ion batteries | LiPF₆ 액체 전해질의 두 이온 수송을 전기중성 조건으로 확산식 하나로 줄이고, 전해질 과전압을 확산 항과 이동 항으로 나눠 계산했다. |
| `danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit` | Danilov D. et al. 2011 | Modeling All-Solid-State Li-Ion Batteries | 약전해질 고체전해질을 넣은 1차원 모형을 박막 셀의 율별 곡선에 맞췄다. 전해질 몫이 절반을 넘는 것은 51.2C 방전 뒷 절반뿐이다. |
| `bizeray2019_spm-identifiability-parameter-estimation` | Bizeray et al. 2019 | Identifiability and Parameter Estimation of the Single Particle Lithium-Ion Battery Model | 선형화 SPM에서 정해지는 것은 두 확산 시간상수와 R_ct뿐이고, OCV가 평탄한 전극의 확산은 보이지 않는다. |
| `kazemi2019_thin-film-assb-model-accuracy-improvement` | Kazemi N. et al. 2019 | Modeling of all-solid-state thin-film Li-ion batteries: Accuracy improvement | LiCoO₂ 확산계수를 2상 경계에서 꺾이는 꺾은선으로 넣어 두 문헌 셀의 고율 방전을 맞췄으나, 비교는 같은 자료 안의 적합이다. |
| `kim2019_assb-ekf-soc-estimation-weak-observability` | Kim Y. et al. 2019 | On state estimation of all solid-state batteries | 전해질 농도를 상태로 넣은 EKF3가 OCV 평탄 구간의 SOC 오차를 9%에서 5%로 줄였지만, 근거는 합성 실행 하나다. |
| `firouz2020_hammerstein-wiener-multisine-bla-nonlinearity-assb` | Firouz Y. et al. 2020 | Block-oriented system identification for nonlinear modeling of all-solid-state Li-ion battery technology | 다중정현 BLA로 저전도 양극층 셀의 강한 비선형을 보이고 블록 모형으로 맞췄으나, 식별값과 불확실도는 인쇄되지 않았다. |
| `raijmakers2020_thin-film-assb-model-double-layer-dc-ac-joint-fit` | Raijmakers L.H.J. et al. 2020 | An advanced all-solid-state Li-ion battery model | 상용 0.7 mAh 박막 셀의 방전, 이완, 임피던스를 한 벌 매개변수로 맞춘 1D 모형은 LiPON 과전압을 가장 큰 손실로 본다. |
| `ansah2021_assb-fem-parametric-sweep-thickness-diffusivity` | Ansah S. et al. 2021 | A Comprehensive Parametric Study for Solid-state Lithium-ion Battery Through Finite Element Simulation | 1D 유한요소 모형의 한 손잡이씩 쓸기는 두께와 확산계수가 용량을 좌우한다고 보였지만, 검증과 입력값의 근거는 약하다. |
| `deng2021_assb-reduced-order-model-pade-polynomial` | Deng Z. et al. 2021 | A Reduced-Order Electrochemical Model for All-Solid-State Batteries | 박막 고체전지 PDE 모형을 Laplace 해, 3차 Padé, 다항식 근사로 줄인 ROM은 같은 매개변수의 PDE를 가깝게 따라가지만 식별성은 다루지 않는다. |
| `khalik2021_dfn-grouping-sensitivity-parameter-estimation` | Khalik Z. et al. 2021 | Parameter estimation of the Doyle–Fuller–Newman model for Lithium-ion batteries by parameter normalization, grouping, and sensitivity analysis | 35개 DFN 매개변수를 24개로 묶고 감도 순위 위쪽 12개만 추정해도 출력 전압은 맞지만, 추정값이 물리적으로 맞다는 보장은 없다. |
| `lu2022_nondestructive-eis-lumped-dfne-parameter-estimation` | Lu D. et al. 2022 | Nondestructive EIS Testing to Estimate a Subset of Physics-based-model Parameter Values for Lithium-ion Cells | 닫힌 꼴 전달함수를 EIS에 맞춰 집약 매개변수 열셋을 추정했으나, 소신호에서는 일부가 비로만 정해진다. |
| `shao2022_thin-film-assb-mechano-electrochemical-stress-partial-molar-volume` | Shao Y.-q. et al. 2022 | A Fully Coupled Mechano-Electrochemical Model for All-Solid-State Thin-Film Li-Ion Batteries with Non-Porous Electrodes: Effects of Chemo-Mechanical Expansions on Battery Performance and Optimization Strategies for Stress Evolution | 강체로 구속한 무공극 박막 고체전지에서 두 전극의 부분 몰 부피 불균형이 약 0.6 MPa 압축 응력을 만들고, 그 값을 바꾸면 용량이 달라진다. |
| `iwakiri2024_new-ssb-model-parameter-estimation-sensitivity` | Iwakiri et al. 2024 | Introducing a new model for solid-state batteries: Parameter estimation and sensitivity analysis on diffusion, concentration, and electrochemical kinetics | 박막 Li/LiPON/LCO 모델을 빌린 방전곡선에 맞추고 1C 스윕을 돌렸으나, 전자 확산계수는 10 자릿수 표류한 채 보고됐다. |
| `bicer2025_ssb-chemistry-bms-thermal-assembly-critical-review` | Biçer et al. 2025 | Solid-State Batteries: Chemistry, Battery, and Thermal Management System, Battery Assembly, and Applications—A Critical Review | SSB용 BMS에 압력 센서와 EIS 감시를 요구하지만, 접촉 손실을 보통 노화와 가르는 진단은 원문에 없다. |
| `lai2025_balanced-capacity-isc-detection-modules` | Lai et al. 2025 | Balanced capacity-based quantitative method for detecting internal short circuits in Lithium-ion battery modules | 균등화기가 셀마다 실어 보낸 전하를 SoH로 정규화해 비교하면 단락 셀을 찾고, 참 SoH 조건에서 누설 전류를 ±1 mA 안으로 추정한다. |
| `li2026_safety-aware-bms-active-intelligence` | Li et al. 2026 | From state estimation to active intelligence: safety-aware battery management for electric vehicles (Front. Chem. 14, 1960882) [Mini Review] | 상태 추정, 진단, 충전 제어를 결정론적 안전 감독기 아래 두는 계층형 BMS를 제안한 종설이며, 실린 수치는 모두 재인용이다. |
| `liang2026_pulse-excitation-active-bms-comment` | Liang et al. 2026 | Pulse excitation for active battery management systems (npj Clean Energy 2, 16) — Comment | 짧은 능동 펄스로 BMS의 관측성과 식별성을 높이자는 전망 논평이며, 데이터와 계산은 없다. |
