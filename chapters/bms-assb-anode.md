# 고체전지 압력 · 음극 · 셀

전지 진단 · BMS · 장 `bms-assb-anode` · 논문 25편 · 읽기 카드 25편

> 적층압, Si · Ag-C · Li-In · Li 금속 음극, 저압 구동과 셀 수준의 과제.

## 장 서문 — Li-In 영점과 운전 압력 요구치는 원전이 흐리다

*읽기 카드 21편을 엮어 쓴 글 · 항목 32개 중 32개 검증 통과 · 2026-12-28*

황화물 고체전지의 음극 연구는 Li-In 상대극의 전위를 상수로 두고, 운전 압력은 낮추는 쪽으로 움직여 왔다. [근거: Yanev et al. 2024 (`yanev2024_li-in-alloy-anode-kinetic-limitations`); Xu H. et al. 2024 (`xu2024_pressure-effects-countermeasures-ssb-review`); Zhang et al. 2025 (`zhang2025_low-pressure-assb-challenges-strategies-review`)]

상수로 쓰는 0.62 V는 재인용과 액체셀 측정에 기대고 있다. 3전극으로 잰 박 음극은 고율 방전에서 이 값을 크게 벗어났다. [근거: Jung Y.S. et al. 2015 (`jung2015_sulfide-assb-bulk-type-issues-challenges-review`); Santhosha et al. 2019 (`santhosha2019_indium-lithium-electrode-phase-formation-redox-potential`); Yanev et al. 2024 (`yanev2024_li-in-alloy-anode-kinetic-limitations`)]

운전 압력 요구치는 인용 없이 인쇄된 값이 대부분이다. 같은 셀에서 압력만 바꾼 비교도 이 장에는 없다. [근거: Xu H. et al. 2024 (`xu2024_pressure-effects-countermeasures-ssb-review`); Li Q. et al. 2025 (`li2025_stack-pressure-critical-importance-perspective`); Zhang et al. 2025 (`zhang2025_low-pressure-assb-challenges-strategies-review`); Oh et al. 2025 (`oh2025_mgsigr-overcharge-low-np-ratio-low-pressure-assb`); Zhang Z. et al. 2025 (`zhang2025_pressure-free-si-li21si5-double-layer-anode-assb`)]

### 상대극 전위와 손실 배정

Li-In 상대극의 0.62 V는 여러 편이 옮겨 썼지만, 고체셀에서 그 숫자를 인쇄한 원전은 이 장에 없다. Takada et al. 1996은 고체 셀 적정에서 전위가 거의 일정한 범위를 보였으나 평탄 전위의 숫자는 본문과 캡션 어디에도 적지 않았다. Jung et al. 2015 종설은 0.62 V를 Takada 1996과 Jung 2008에 함께 달았다. 같은 종설에 옮겨 실은 그림의 축 차는 검토 측 적합으로 0.600 V였다. Santhosha et al. 2019는 실온 액체셀에서 In과 InLi가 공존할 때 0.62 V를 쟀고, InLi 단상 구간에서 전위가 약 280 mV 떨어졌다. [근거: Takada K. et al. 1996 (`takada1996_oxysulfide-glass-solid-state-lithium-battery`); Jung Y.S. et al. 2015 (`jung2015_sulfide-assb-bulk-type-issues-challenges-review`); Santhosha et al. 2019 (`santhosha2019_indium-lithium-electrode-phase-formation-redox-potential`)]

Yanev et al. 2024는 Li 금속 기준극을 넣어 상대극이 평탄하다는 가정을 직접 시험했다. 충전 중 두 음극의 E_CE는 0.61 V로 일정했다. 정전위 방전에서 박 음극의 E_CE는 1.4 V와 1.3 V 사이에 머물렀고 방전이 일찍 끝났다. 같은 조건에서 Li-In-SE 복합 음극은 0.64 V로 빠르게 돌아왔다. 검토 측은 박 음극의 높은 전위가 옴 강하는 아니라는 데까지만 확실하다고 본다. 평형 전위인지는 이완 곡선이 없어 정하지 못한다고 본다. [근거: Yanev et al. 2024 (`yanev2024_li-in-alloy-anode-kinetic-limitations`)]

기준극 없는 2전극 셀에서는 손실을 어느 전극에 배정할지 정하지 못한다. Takada 1996 완전지의 첫 사이클 효율은 검토 측 판독으로 약 61.5 %이지만, 이 결손을 LLI, 양극, 상대극 어느 쪽으로도 배정할 수 없다. Oh 2025에도 기준극이나 dV/dQ가 없어, 검토 측은 방전 끝을 어느 전극이 내는지 정할 수 없다고 본다. 과리튬화된 박 음극 셀은 2전극만 보면 양극 활물질 손실처럼 보이지만 실제로는 기준 전위가 내려간 것이어서, 우리 열화 모드 판정에 그대로 걸린다. [근거: Takada K. et al. 1996 (`takada1996_oxysulfide-glass-solid-state-lithium-battery`); Oh et al. 2025 (`oh2025_mgsigr-overcharge-low-np-ratio-low-pressure-assb`); Yanev et al. 2024 (`yanev2024_li-in-alloy-anode-kinetic-limitations`)]

### 운전 압력의 근거

운전 압력 요구치로 인쇄된 값은 편마다 다르고, 원전이 확인된 값은 없다. Xu et al. 2024 초록의 < 1 MPa는 인용, 제조사, 셀 형식 없이 적혔다. Zhang et al. 2025 종설의 2 MPa 이하도 인용 없는 문장이다. Li Q. et al. 2025의 실용 요구치 <0.1 MPa에도 인용이 없다. Zheng et al. 2026은 <5 MPa를 저압 설계의 제안 문턱으로 냈고, 검토 측은 이를 실측으로 정한 공통 상한으로 볼 수 없다고 본다. [근거: Xu H. et al. 2024 (`xu2024_pressure-effects-countermeasures-ssb-review`); Zhang et al. 2025 (`zhang2025_low-pressure-assb-challenges-strategies-review`); Li Q. et al. 2025 (`li2025_stack-pressure-critical-importance-perspective`); Zheng et al. 2026 (`zheng2026_assb-grid-realistic-appraisal`)]

요구치의 원전으로 인용되던 편들에도 요구치가 없다. Wang et al. 2018의 ∼1 MPa는 ∼170 °C에서 건 제조 전처리 하중이고, 압력 요구 문장은 없다. Zhang Z. et al. 2025에도 요구치나 문턱을 적은 문장이 없고, 5 MPa는 문헌 비교표의 운전 조건 한 칸뿐이다. Shao et al. 2022의 0.4–1 MPa는 측정이 아니라 모형 출력이다. 검토 측은 이 눈금을 고분자 SE 탄성률 0.14 GPa가 정하며, 무기 SE 탄성률을 넣으면 같은 접촉 인자가 양극 쪽 33–60 MPa에서 난다고 계산했다. [근거: Wang M. et al. 2018 (`wang2018_li-metal-se-interface-resistance-adhesion`); Zhang Z. et al. 2025 (`zhang2025_pressure-free-si-li21si5-double-layer-anode-assb`); Shao Y.-q. et al. 2022 (`shao2022_coupled-electrochemical-mechanical-contact-loss-pressure-assb`)]

### 압력의 득과 실

충전 중 전극이 팽창하면 구속된 셀의 압력이 오르고, 그 크기는 음극이 크게 좌우한다. Zhang W. et al. 2017의 In/LGPS/LCO 셀은 첫 충전에 압력이 1.25 MPa 올랐다. LTO 음극 셀의 압력 변화는 이보다 20배 작았다. Zhang Z. et al. 2025의 Si 이중층 음극은 별도의 정변위 지그에서 첫 충전에 1.51 MPa 늘었다. 검토 측은 두 값 모두 지그, 기저선, 측정 셀이 본편 셀과 달라 다른 셀로 옮길 수 없다고 본다. [근거: Zhang W. et al. 2017 (`zhang2017_in-situ-pressure-electrochemical-expansion-assb`); Zhang Z. et al. 2025 (`zhang2025_pressure-free-si-li21si5-double-layer-anode-assb`)]

높은 압력은 Si 입자의 파괴를 누르지만, Li 금속 쪽에서는 단락을 앞당긴다. Li M. et al. 2025의 모형은 460 MPa에서 Si 파괴 임계 크기를 약 2 µm로 냈다. 검토 측은 460 MPa가 계측 없는 조립 명목값이라서, 실험은 압력이 문턱을 올린다는 방향까지만 받친다고 본다. Xu et al. 2024가 옮긴 Doux 실험에서는 5 MPa에서 단락이 없었고 75 MPa에서 즉시 기계 단락이 났다. Zhang et al. 2025 종설도 Li 금속 셀이 압력이 높을수록 빨리 단락했다는 원전을 옮겼다. [근거: Li M. et al. 2025 (`li2025_si-anode-fracture-size-threshold-stack-pressure-assb`); Xu H. et al. 2024 (`xu2024_pressure-effects-countermeasures-ssb-review`); Zhang et al. 2025 (`zhang2025_low-pressure-assb-challenges-strategies-review`)]

### Si 음극의 저압 운전

Si 계 음극 연구는 리튬이 든 합금을 섞어 접촉, 첫 효율, 팽창을 다루는 방향으로 이어졌다. Jin et al. 2015는 리튬 실리사이드를 추가 분쇄해 첫 방전 용량을 200 mAh g⁻¹로 올렸다. 같은 연구에서 집전체 쪽에 합금층을 따로 둔 구배 음극은 균일 복합 음극보다 용량이 컸다. Zhang Z. et al. 2024는 Li₂₁Si₅와 Si를 반씩 섞은 무첨가 음극에서 ICE 97.8 %와 팽창률 18.8 %를 적었다. 검토 측은 이 ICE가 Li₂₁Si₅ 저장고가 첫 사이클의 Li 소모를 대신 치른 값이라서 부반응 억제의 지표가 아니라고 본다. [근거: Jin et al. 2015 (`jin2015_lithium-silicide-anode-electrode-design-assb`); Zhang Z. et al. 2024 (`zhang2024_all-electrochem-active-si-li21si5-anode-assb`)]

외압을 낮춘 Si 셀은 실제로 돌았지만, 같은 셀의 압력 대조군은 없다. Zhang Z. et al. 2025의 이중층 음극 완전지는 외부 압력 없이 1000 사이클에 54.9 % 유지를 보고했다. 검토 측은 이 유지율의 기준이 2 사이클이라고 본다. Oh et al. 2025의 Mg 막 SiGr 음극은 3 MPa 완전지에서 75 사이클 뒤 64.7 %를 유지했다. 검토 측은 Oh 2025의 20 MPa 조건과 3 MPa 조건 사이에 양극 적재와 N/P가 함께 바뀌어 압력 효과로 읽을 수 없다고 본다. [근거: Zhang Z. et al. 2025 (`zhang2025_pressure-free-si-li21si5-double-layer-anode-assb`); Oh et al. 2025 (`oh2025_mgsigr-overcharge-low-np-ratio-low-pressure-assb`)]

### 접촉 손실의 분리

음극 계면 저항이 커졌을 때, 저항만으로는 그것이 물리 접촉 손실인지 계면 화학인지 갈리지 않는다. Wang et al. 2018은 Li | LLZO 대칭셀에서 계면 저항이 낮을수록 인장 접착 강도가 높다고 보고했다. 검토 측은 이 결과를 접촉과 화학을 가르지 못하는 상관 하나로 본다. Schlenker et al. 2020은 기준극을 넣어 박리 쪽 계면 저항이 ≈1.5 Ω에서 ≈8.8 Ω으로 커진 것을 따로 쟀다. 원문은 이를 접촉 손실로 설명했지만 이온을 막는 계면층의 영향을 배제하지 않았고, 검토 측은 계면 저항만으로 둘을 가를 수 없다고 본다. [근거: Wang M. et al. 2018 (`wang2018_li-metal-se-interface-resistance-adhesion`); Schlenker et al. 2020 (`schlenker2020_li6ps5cl-li-metal-lifetime-three-electrode`)]

정전용량을 함께 재면 저항과 따로 움직이는 신호가 보이지만, 그것이 접촉 면적을 그대로 따라가는지는 확인되지 않았다. Krauskopf et al. 2019는 LLZO 위에서 Li를 벗겨 내 고갈시키면 계면 정전용량이 Li 전극에서 처음의 2 %, Li₀.₉Mg₀.₁에서 40 % 남고, 이것이 현미경으로 본 접촉과 잘 맞는다고 적었다. 합금은 전류를 끊고 쉬게 하면 저항이 줄어도 정전용량은 거의 그대로였고, 원문은 합금의 저항 증가를 주로 계면의 Li 농도 감소에서 찾았다. 검토 측은 현미경으로 잰 면적의 숫자가 없어 잘 맞는다는 말을 비율로 확인할 수 없다고 본다. Miyahara et al. 2026은 하드 카본 입자를 15 µm에서 330 nm로 줄여도 정전용량이 약 10배만 늘어 작은 입자 쪽의 접촉이 나쁘다고 읽었지만, 접촉 면적을 따로 재지 않아 정전용량과 면적의 비례가 깨진 것인지는 가릴 수 없다. [근거: Krauskopf et al. 2019 (`krauskopf2019_li-mg-llzo-interface-capacitance-contact-loss`); Miyahara et al. 2026 (`miyahara2026_hard-carbon-particle-size-interfacial-capacitance-assb`)]

1D 모형이나 비율 하나로 접촉을 읽으면 다른 열화 항과 섞인다. 검토 측은 Shao 2022 모형에서 양극 접촉 인자가 활물질 손실 LAM_PE와 같은 용량 스케일로 작동한다고 본다. Davis et al. 2021의 흑연과 Li₆PS₅Cl 복합 음극에서는 리튬화가 벌크 SE 쪽에 쏠렸다. 검토 측 계산으로 그 모형은 접촉 면적과 j₀의 곱이 깊이 분포에 거의 드러나지 않는 옴 지배 영역이다. Okasinski et al. 2020의 코인셀에서는 바닥 전극이 가운데로 3.5–15.8 µm 휘었고, 검토 측은 측면 균일한 1D 모형이 가장자리 띠의 지연을 LAM이나 저항 파라미터로 흡수할 수 있다고 본다. [근거: Shao Y.-q. et al. 2022 (`shao2022_coupled-electrochemical-mechanical-contact-loss-pressure-assb`); Davis A.L. et al. 2021 (`davis2021_operando-microscopy-graphite-lpscl-composite-current-focusing`); Okasinski J.S. et al. 2020 (`okasinski2020_edxrd-profiling-coin-cell-uneven-compression-lateral-gradients`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| Li-In 평탄 전위, 실온 액체셀 | 0.62 V | Santhosha et al. 2019 (`santhosha2019_indium-lithium-electrode-phase-formation-redox-potential`) |
| 박 음극 E_CE, 정전위 방전 | between 1.4 V and 1.3 V vs Li⁺/Li | Yanev et al. 2024 (`yanev2024_li-in-alloy-anode-kinetic-limitations`) |
| In/LGPS/LCO 첫 충전 압력 변화 | 1.25 MPa | Zhang W. et al. 2017 (`zhang2017_in-situ-pressure-electrochemical-expansion-assb`) |
| Si 이중층 첫 충전 압력 증가, 지그 | 1.51 MPa | Zhang Z. et al. 2025 (`zhang2025_pressure-free-si-li21si5-double-layer-anode-assb`) |
| 초록의 산업 요구 압력, 인용 없음 | < 1 MPa | Xu H. et al. 2024 (`xu2024_pressure-effects-countermeasures-ssb-review`) |
| 1D 모형 최적 압축 압력 | 0.4–1 MPa | Shao Y.-q. et al. 2022 (`shao2022_coupled-electrochemical-mechanical-contact-loss-pressure-assb`) |
| Si 파괴 임계 크기, 460 MPa 모형 | 2 μm | Li M. et al. 2025 (`li2025_si-anode-fracture-size-threshold-stack-pressure-assb`) |
| MgSiGr 3 MPa 완전지 용량 유지 | 64.7 % | Oh et al. 2025 (`oh2025_mgsigr-overcharge-low-np-ratio-low-pressure-assb`) |

### 아직 열린 문제

- 운전 압력 요구치의 원전은 아직 확인되지 않았다. 인쇄된 값은 <0.1 MPa부터 <5 MPa까지 흩어져 있고, 원전으로 인용되던 Wang 2018과 Zhang Z. 2025에는 요구 문장이 없다. 그래서 우리 이식판의 운전 압력 입력은 가정으로 표시해야 한다. [근거: Li Q. et al. 2025 (`li2025_stack-pressure-critical-importance-perspective`); Zheng et al. 2026 (`zheng2026_assb-grid-realistic-appraisal`); Xu H. et al. 2024 (`xu2024_pressure-effects-countermeasures-ssb-review`); Zhang et al. 2025 (`zhang2025_low-pressure-assb-challenges-strategies-review`); Wang M. et al. 2018 (`wang2018_li-metal-se-interface-resistance-adhesion`); Zhang Z. et al. 2025 (`zhang2025_pressure-free-si-li21si5-double-layer-anode-assb`)]
- 고체셀 안에서 Li-In 상대극의 평형 전위가 얼마인지는 열려 있다. Santhosha 2019의 0.62 V는 액체셀 값이고, 같은 편의 대칭셀에는 기준극이 없다. Yanev 2024의 박 음극 고전위는 이완 곡선이 없어 평형 전위 이동인지 정하지 못한다. 권장된 49 at% 박 음극도 전극 분해로 검증되지 않았다. [근거: Santhosha et al. 2019 (`santhosha2019_indium-lithium-electrode-phase-formation-redox-potential`); Yanev et al. 2024 (`yanev2024_li-in-alloy-anode-kinetic-limitations`)]
- 접촉 손실을 계면 화학이나 활물질 손실과 숫자로 가른 관측은 아직 없다. 검토 측은 Wang 2018과 Schlenker 2020의 신호가 두 원인을 함께 반영한다고 본다. 또 Li Q. 2025의 CSP처럼 CE 하나로 압력 최적을 잡으면 여러 몫이 한 비로 합쳐진다고 본다. Krauskopf et al. 2019의 정전용량은 저항과 따로 움직이지만, 현미경으로 잰 면적의 숫자가 없어 면적을 얼마나 따라가는지 계산할 수 없다. [근거: Wang M. et al. 2018 (`wang2018_li-metal-se-interface-resistance-adhesion`); Schlenker et al. 2020 (`schlenker2020_li6ps5cl-li-metal-lifetime-three-electrode`); Li Q. et al. 2025 (`li2025_stack-pressure-critical-importance-perspective`); Shao Y.-q. et al. 2022 (`shao2022_coupled-electrochemical-mechanical-contact-loss-pressure-assb`); Krauskopf et al. 2019 (`krauskopf2019_li-mg-llzo-interface-capacitance-contact-loss`)]
- 같은 전극에서 운전 압력만 바꾼 스윕이 이 장에 없다. Zhang et al. 2025 종설의 Table 1은 행마다 압력 한 점과 용량 한 점이다. Xu 2024 표 2의 저압 사례도 대부분 낮은 압력 한 점에서 잰 성능이다. [근거: Zhang et al. 2025 (`zhang2025_low-pressure-assb-challenges-strategies-review`); Xu H. et al. 2024 (`xu2024_pressure-effects-countermeasures-ssb-review`); Oh et al. 2025 (`oh2025_mgsigr-overcharge-low-np-ratio-low-pressure-assb`)]

### 먼저 읽을 논문

1. Yanev et al. 2024 (`yanev2024_li-in-alloy-anode-kinetic-limitations`) — 상대극이 평탄하다는 가정을 3전극으로 직접 시험해, 이 장의 전위 논의에 기준을 준다.
2. Santhosha et al. 2019 (`santhosha2019_indium-lithium-electrode-phase-formation-redox-potential`) — 0.62 V를 직접 잰 액체셀 측정과 고체 대칭셀 해석의 한계를 함께 보여 준다.
3. Zhang W. et al. 2017 (`zhang2017_in-situ-pressure-electrochemical-expansion-assb`) — 충전 중 압력이 오르는 현상을 측정하고 음극을 바꾸어 음극의 몫을 가른다.
4. Zhang et al. 2025 (`zhang2025_low-pressure-assb-challenges-strategies-review`) — 제조 압력과 운전 압력의 구분, 저압 전략, 인용 없는 요구치 문제를 한 편에서 정리한다.
5. Schlenker et al. 2020 (`schlenker2020_li6ps5cl-li-metal-lifetime-three-electrode`) — 기준극으로 박리 쪽 계면 저항을 떼어 재고, 접촉 손실 해석이 어디서 멈추는지 보여 준다.

## 이 장의 논문 (25편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `takada1996_oxysulfide-glass-solid-state-lithium-battery` | Takada K. et al. 1996 | Solid state lithium battery with oxysulfide glass | Li₃PO₄–Li₂S–SiS₂ 유리 SE 위에서 In–Li 개회로 적정과 완전지 사이클을 보였고, In 평탄 전위는 숫자 없이 그림에만 있다. |
| `jin2015_lithium-silicide-anode-electrode-design-assb` | Jin et al. 2015 | Effect of electrode design on electrochemical performance of all-solid-state lithium secondary batteries using lithium-silicide anodes | 추가 분쇄한 단층 셀의 첫 방전 용량은 분쇄 전의 두 배를 넘었고, 구배 음극 셀의 용량은 균일한 복합 음극 셀보다 컸다. |
| `jung2015_sulfide-assb-bulk-type-issues-challenges-review` | Jung Y.S. et al. 2015 | Issues and Challenges for Bulk-Type All-Solid-State Rechargeable Lithium Batteries using Sulfide Solid Electrolytes | 황화물 bulk형 전고체전지의 과제를 정리한 종설이며, Li-In 0.62 V를 비롯한 수치는 모두 다른 논문에서 옮긴 값이다. |
| `zhang2017_in-situ-pressure-electrochemical-expansion-assb` | Zhang W. et al. 2017 | (Electro)chemical expansion during cycling: monitoring the pressure changes in operating solid-state lithium batteries | 고체전지는 충전에 두 전극이 팽창해 압력이 오르고 방전에 내려가며, 무변형 음극으로 바꾸면 그 변화가 크게 준다. |
| `wang2018_li-metal-se-interface-resistance-adhesion` | Wang M. et al. 2018 | Correlating the interface resistance and surface adhesion of the Li metal-solid electrolyte interface | Li \| LLZO 대칭셀에서 계면 저항이 낮을수록 인장 접착 강도가 높았지만, 이 상관은 접촉과 계면 화학을 가르지 못한다. |
| `krauskopf2019_li-mg-llzo-interface-capacitance-contact-loss` | Krauskopf et al. 2019 | Diffusion Limitation of Lithium Metal and Li-Mg Alloy Anodes on LLZO Type Solid Electrolytes as a Function of Temperature and Pressure | 완전히 고갈된 뒤 남은 계면 정전용량은 Li에서 처음의 2 %, Li–Mg 합금에서 40 %였고, 원문은 이것이 현미경으로 본 접촉과 맞는다고 적었다. |
| `masias2019_li_metal_elastic_plastic_creep_properties` | Masias et al. 2019 | Elastic, plastic, and creep mechanical properties of lithium metal | 실온 다결정 Li은 E 7.82 GPa, 항복 0.73–0.81 MPa이고, 인장 크리프 지수 6.56의 전위 상승 크리프를 보인다. |
| `santhosha2019_indium-lithium-electrode-phase-formation-redox-potential` | Santhosha et al. 2019 | The Indium-Lithium Electrode in Solid-State Lithium-Ion Batteries: Phase Formation, Redox Potentials, and Interface Stability | In과 InLi가 공존할 때 액체셀에서 잰 전극 전위는 Li 금속 대비 0.62 V였고, 고체셀에서는 Li 과잉 조성의 분극이 커졌다. |
| `doux2020_stack_pressure_assb` | Doux et al. 2020 | Stack Pressure Considerations for Room‐Temperature All‐Solid‐State Lithium Metal Batteries | LPSCl 펠릿에 남은 공극으로 Li가 creep해 단락이 생기므로, 작동 적층압은 5 MPa가 최적이다. |
| `lee2020_silver_carbon_composite_anode_all_solid_state_li_metal` | Lee et al. 2020 | High-energy long-cycling all-solid-state lithium metal batteries enabled by silver–carbon composite anodes | SUS 위 Ag–C 층은 Li를 집전체와 층 사이에 조밀하게 쌓게 해 0.6 Ah 무음극 파우치의 1,000 사이클을 가능하게 했다. |
| `okasinski2020_edxrd-profiling-coin-cell-uneven-compression-lateral-gradients` | Okasinski J.S. et al. 2020 | In situ X-ray spatial profiling reveals uneven compression of electrode assemblies and steep lateral gradients in lithium-ion coin cells | 오목한 캔 위 바닥 스페이서의 탄성 휨이 가장자리 간극을 좁히고, 흑연 가장자리 띠는 휴지 뒤에도 덜 리튬화된 채 남는다. |
| `schlenker2020_li6ps5cl-li-metal-lifetime-three-electrode` | Schlenker et al. 2020 | Understanding the Lifetime of Battery Cells Based on Solid-State Li6PS5Cl Electrolyte Paired with Lithium Metal Electrode | 시험한 두 전류밀도 모두 반주기마다 중간량의 Li를 옮겼을 때 전압 급락 전까지의 누적 이동량이 가장 컸다. |
| `davis2021_operando-microscopy-graphite-lpscl-composite-current-focusing` | Davis A.L. et al. 2021 | Rate Limitations in Composite Solid-State Battery Electrodes: Revealing Heterogeneity with Operando Microscopy | 흑연과 Li₆PS₅Cl 복합 전극에서도 전류가 분리막 쪽에 몰리고, 율과 흑연 분율이 높을수록 이 쏠림이 커진다. |
| `shao2022_coupled-electrochemical-mechanical-contact-loss-pressure-assb` | Shao Y.-q. et al. 2022 | An all coupled electrochemical-mechanical model for all-solid-state Li-ion batteries considering the effect of contact area loss and compressive pressure | 접촉 인자 κ를 Persson 접촉 역학으로 압력에 사상한 1D 모형은 0.4–1 MPa를 최적으로 냈지만, 그 눈금은 고분자 SE 탄성률이 정한다. |
| `spencerjolly2023_ag_graphite_interlayer_operando_xrd` | Spencer-Jolly et al. 2023 | Structural changes in the silver-carbon composite anode interlayer of solid-state batteries | Li는 흑연에 먼저 들어간 뒤 Ag와 화학적으로 합금되며, Ag는 CCD를 올리지 않고 집전체 쪽 석출층을 균일하게 만든다. |
| `xu2024_pressure-effects-countermeasures-ssb-review` | Xu H. et al. 2024 | Pressure Effects and Countermeasures in Solid-State Batteries: A Comprehensive Review | 고체전지 압력의 이득과 해를 제조, 조립, 운전 세 단계로 정리하고 압력 둔감 SSB를 제안하나, 초록의 < 1 MPa 요구치에는 인용이 없다. |
| `yanev2024_li-in-alloy-anode-kinetic-limitations` | Yanev et al. 2024 | Editors' Choice: Alleviating the Kinetic Limitations of the Li-In Alloy Anode in All-Solid-State Batteries | 황화물 반쪽 전지에서 Li-In 박 음극은 기준 전위가 크게 움직여 고율 데이터를 지배하고, Li-In-SE 복합 음극은 기준 전위를 지킨다. |
| `zhang2024_all-electrochem-active-si-li21si5-anode-assb` | Zhang Z. et al. 2024 | An all-electrochem-active silicon anode enabled by spontaneous Li–Si alloying for ultra-high performance solid-state batteries | 용융 Li로 만든 Li₂₁Si₅를 Si와 반씩 섞은 무첨가 음극은 ICE와 팽창률이 좋았다고 적혔으나, 운전 압력과 셀 면적은 적히지 않았다. |
| `li2025_si-anode-fracture-size-threshold-stack-pressure-assb` | Li M. et al. 2025 | Stack Pressure Enhanced Size Threshold of Si Anode Fracture in All-Solid-State Batteries | 황화물 전고체전지에서 스택 압력이 Si 입자의 파괴 임계 크기를 액체 전지의 150 nm에서 µm 수준으로 올린다고 원문은 주장한다. |
| `li2025_stack-pressure-critical-importance-perspective` | Li Q. et al. 2025 | The critical importance of stack pressure in batteries | 배터리 스택 압력은 자릿수가 다른 범위에 흩어져 있다. 원문은 CE가 최대인 최소 압력을 CSP로 잡자고 제안하지만 수치 근거는 없다. |
| `oh2025_mgsigr-overcharge-low-np-ratio-low-pressure-assb` | Oh et al. 2025 | All-Solid-State Batteries with Extremely Low N/P Ratio Operating at Low Stack Pressure | SiGr 음극 밑 Mg 막이 과충전 Li를 SiGr 아래로 모아, 3 MPa 완전지가 단락 없이 75 사이클을 돈다. |
| `zhang2025_low-pressure-assb-challenges-strategies-review` | Zhang et al. 2025 | Challenges and Strategies of Low-Pressure All-Solid-State Batteries | 제조 압력과 운전 압력을 가르고 저압 전략을 모았으나, 압력과 접촉, 용량 감쇠의 정량 관계는 담지 않은 종설이다. |
| `zhang2025_pressure-free-si-li21si5-double-layer-anode-assb` | Zhang Z. et al. 2025 | Silicon-based all-solid-state batteries operating free from external pressure | 냉간압착 소결한 Li₂₁Si₅/Si–Li₂₁Si₅ 이중층 음극으로 외압 없이 1000 사이클을 돌렸으나, 압력 대조군과 셀의 기계 경계조건은 없다. |
| `miyahara2026_hard-carbon-particle-size-interfacial-capacitance-assb` | Miyahara et al. 2026 | The effects of carbonization temperature and particle size on the structure of hard carbon anodes for sulfide-based all-solid-state lithium-ion batteries | 하드 카본 입자를 15 µm에서 330 nm로 줄여도 전고체 대칭 셀의 정전용량은 약 10배만 늘었고, 원문은 작은 입자 쪽의 접촉이 나쁜 탓으로 읽었다. |
| `zheng2026_assb-grid-realistic-appraisal` | Zheng et al. 2026 | All-solid-state batteries for the grid: A realistic appraisal of challenges and opportunities | 낮은 압력에서 계면 접촉을 오래 유지하도록 재료와 운전 방식을 정하는 것이 그리드용 전고체전지의 비용 절감 전략이다. |
