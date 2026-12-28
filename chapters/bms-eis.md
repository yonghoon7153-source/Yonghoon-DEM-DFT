# 임피던스 · DRT · 기준전극

전지 진단 · BMS · 장 `bms-eis` · 논문 23편 · 읽기 카드 23편

> 고체전지 임피던스 해석과 DRT, 3전극 · 기준전극 셀, 확산계수 측정.

## 장 서문 — 3전극은 상대극 몫을 가르나 기준 전위는 빌린 값이다

*읽기 카드 23편을 엮어 쓴 글 · 항목 31개 중 31개 검증 통과 · 2026-12-28*

2전극 임피던스와 충방전 곡선에는 Li–In 상대극의 몫이 크게 섞인다. 3전극 셀은 그 몫을 전극별로 갈라내는 데까지 왔다. [근거: Nam et al. 2018 (`nam2018_three-electrode-assb-failure-modes-li-in-depletion`); Ikezawa et al. 2020 (`ikezawa2020_lto-reference-electrode-assb-three-electrode-eis`); Dugas et al. 2021 (`dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer`); Hertle et al. 2023 (`hertle2023_micro-reference-electrode-lithiated-gold-wire-assb`); Yoshida et al. 2024 (`yoshida2024_four-electrode-assb-cell-li-transport`); Ramanayagam et al. 2026 (`ramanayagam2026_stack-pressure-three-electrode-assb-impedance`)]

그러나 고체셀 기준극의 Li 대비 전위는 대부분 문헌이나 다른 셀에서 들여온 값이다. [근거: Zaghib K. et al. 1999 (`zaghib1999_lto-negative-electrode-spe-polymer-li-ion`); Ikezawa et al. 2020 (`ikezawa2020_lto-reference-electrode-assb-three-electrode-eis`); Fukunishi et al. 2023 (`fukunishi2023_graphite-three-electrode-impedance-cyclability`); Fukunishi et al. 2023 (`fukunishi2023_ncm523-three-electrode-impedance-degradation`); Sedlmeier et al. 2023 (`sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode`); Dugas et al. 2021 (`dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer`)]

호에 붙인 이름과 확산계수의 절대값은 측정법과 가정에 따라 갈린다. 검토 측은 여러 결과가 조건당 셀 하나에서 나왔다고 본다. [근거: Xie J. et al. 2008 (`xie2008_lco-thin-film-orientation-diffusion-gitt-pitt-eis`); Vadhva et al. 2021 (`vadhva2021_eis-for-assb-theory-methods`); Fukunishi et al. 2023 (`fukunishi2023_ncm523-three-electrode-impedance-degradation`); Yu et al. 2024 (`yu2024_drt-time-resolved-aging-sulfide-assb-fullcell`); Truong T.K. et al. 2025 (`truong2025_calendar-vs-cycle-aging-protocols-drt-assb`); Ramanayagam et al. 2026 (`ramanayagam2026_stack-pressure-three-electrode-assb-impedance`)]

### 2전극이 가리는 상대극

2전극 측정에서는 상대극이 만든 손실이 작업극의 손실처럼 보인다. Nam et al. 2018은 Sn 반쪽전지의 방전이 Sn이 아니라 Li–In 상대극에서 끝난다고 적었고, 상대극에 SE를 섞자 첫 방전 용량이 689 mAh g_Sn⁻¹까지 올랐다. Chang et al. 2020은 매립 In 기준극으로 첫 사이클의 충방전 격차 ~122 mAh g⁻¹을 TiS₂ 양극이 아니라 Li-Si 음극에 돌렸다. Hertle et al. 2023은 양극 전위로 컷오프를 걸자 양극의 실제 율 특성이 2전극 평가보다 33% 높다고 적었다. 반대로 Dugas et al. 2021은 argyrodite에서 상대극 전위 창이 ±20 mV로 좁아 2전극을 써도 되는 조건을 제시했다. [근거: Nam et al. 2018 (`nam2018_three-electrode-assb-failure-modes-li-in-depletion`); Chang et al. 2020 (`chang2020_embedded-in-reference-electrode-assb-limiting-factors`); Hertle et al. 2023 (`hertle2023_micro-reference-electrode-lithiated-gold-wire-assb`); Dugas et al. 2021 (`dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer`)]

임피던스에서도 상대극 몫은 양극 호를 부풀린다. Ikezawa et al. 2020은 1 kHz 이상의 Li-In 임피던스 때문에 2전극 해석이 LiCoO₂의 R2, R3를 과대평가한다고 적었다. Dugas et al. 2021은 2전극 재구성 스펙트럼을 한 전극 모형으로 만족스럽게 적합했지만, 중주파 호 저항이 3전극 값 139 대신 307 Ω cm²로 나왔다. Yoshida et al. 2024는 4전극 셀로 상대극 분극을 측정 전위에서 뺐고, Li-In 반원이 계면 성분의 대역과 겹친다고 보였다. Sedlmeier et al. 2023은 셀 스펙트럼의 저주파 꼬리가 InLi-(In) 작업극에서 온다고 적었다. [근거: Ikezawa et al. 2020 (`ikezawa2020_lto-reference-electrode-assb-three-electrode-eis`); Dugas et al. 2021 (`dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer`); Yoshida et al. 2024 (`yoshida2024_four-electrode-assb-cell-li-transport`); Sedlmeier et al. 2023 (`sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode`)]

### 기준 전위의 출처

고체전지 3전극 논문 다수는 기준극 전위를 자기 셀에서 Li 대비로 재지 않았다. Ikezawa et al. 2020과 Fukunishi et al. 2023의 흑연 논문, NCM523 논문은 R-LTO를 1.55 V vs Li/Li⁺로 가정했고, Ikezawa et al. 2020의 그 값은 액체셀 문헌에서 인용한 것이다. 이 값의 원전으로 인용되어 온 Zaghib et al. 1999는 고온 SPE 2전극 셀의 부하 전압으로 'approximately 1.5 V'만 인쇄했고, 검토 측 집계로 1.55라는 숫자는 지면에 없다. Li–In의 0.62 V도 Nam et al. 2018에서 문헌 인용값이고, Dugas et al. 2021은 Li 대비 영점으로 인용값 622 mV 하나만 썼다. [근거: Ikezawa et al. 2020 (`ikezawa2020_lto-reference-electrode-assb-three-electrode-eis`); Fukunishi et al. 2023 (`fukunishi2023_graphite-three-electrode-impedance-cyclability`); Fukunishi et al. 2023 (`fukunishi2023_ncm523-three-electrode-impedance-degradation`); Zaghib K. et al. 1999 (`zaghib1999_lto-negative-electrode-spe-polymer-li-ion`); Nam et al. 2018 (`nam2018_three-electrode-assb-failure-modes-li-in-depletion`); Dugas et al. 2021 (`dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer`)]

기준극 검증으로 쓰인 검사들은 기준극의 DC 전위나 위치 오차를 직접 보지 못한다고 검토 측은 본다. Hertle et al. 2023과 Ikezawa et al. 2020은 두 반쪽 임피던스의 합이 2전극과 맞는 것으로 분리를 검증했지만, 검토 측은 이 일치가 기준극 위치 인공 신호가 있어도 성립한다고 본다. Solchenbach et al. 2016의 리튬화 금선은 ∼0.311 V를 500 h 넘게 지켰으나 모두 액체셀 결과다. Sedlmeier et al. 2023은 이 금선을 황화물 파우치셀에 넣어 전위가 3 mV 안에서 움직였다고 적었지만, 검토 측은 기준 전위가 압력이 다른 교정 셀에서 옮겨 온 값이라고 본다. Hertle et al. 2023이 Solchenbach et al. 2016을 출처로 단 134 / 215 mV 평탄값은 그 지면에 없다. [근거: Hertle et al. 2023 (`hertle2023_micro-reference-electrode-lithiated-gold-wire-assb`); Ikezawa et al. 2020 (`ikezawa2020_lto-reference-electrode-assb-three-electrode-eis`); Solchenbach et al. 2016 (`solchenbach2016_gold-wire-micro-reference-electrode-liquid-t-cell`); Sedlmeier et al. 2023 (`sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode`)]

### 호 이름의 근거

임피던스 호의 이름은 대개 측정이 아니라 가정, 소거, 문헌으로 붙는다. Vadhva et al. 2021은 등가회로 해가 유일하지 않고 원소를 더하면 적합이 좋아진다며, 가장 단순한 회로와 K–K 검증, 조건 변화, 대칭셀 비교를 권했다. Illig et al. 2012는 활성화 에너지 0.45 eV인 호를 전하이동으로, 0.06 eV인 호를 집전체 접촉으로 나눴지만, 검토 측은 그 이름이 가정과 소거, 문헌으로 붙었다고 본다. 검토 측은 인용된 ASSB 연구에서 Al과 복합체 사이 전자 계면 호의 활성화 에너지가 41–70 kJ mol⁻¹로 전하이동 호와 겹쳐, 온도 무관이면 접촉이라는 규칙이 고체전지에서 서지 않는다고 본다. Ikezawa et al. 2020은 37 ± 2 kJ mol⁻¹인 R3를 전하이동으로, Ea가 더 큰 R2를 계면 저항으로 배정했다. [근거: Vadhva et al. 2021 (`vadhva2021_eis-for-assb-theory-methods`); Illig et al. 2012 (`illig2012_charge-transfer-contact-resistance-lfp-drt-ecm`); Ikezawa et al. 2020 (`ikezawa2020_lto-reference-electrode-assb-three-electrode-eis`)]

DRT 설정과 정전용량 검산은 배정의 약한 고리를 드러낸다. 검토 측은 Fukunishi et al. 2023의 NCM523 논문에서 DRT 정규화 파라미터가 두 전해질계 사이 70배 달라, 봉우리 개수가 데이터가 아니라 설정으로 정해졌다고 본다. Yu et al. 2024는 P1–P5 주파수 지도를 내놓았지만, 검토 측은 배선만 바꿔도 봉우리가 −15 % ~ +69 % 움직였다고 지적한다. 검토 측은 Chang et al. 2020의 R_ct와 Truong et al. 2025의 P_A가 유효 정전용량이 이중층 수준을 크게 넘어 전하이동이라는 이름이 서지 않는다고 본다. 우리 검산에서도 Yoshida et al. 2024의 P2 용량을 기하 면적으로 나누면 전형적 이중층의 200–480 배다. [근거: Fukunishi et al. 2023 (`fukunishi2023_ncm523-three-electrode-impedance-degradation`); Yu et al. 2024 (`yu2024_drt-time-resolved-aging-sulfide-assb-fullcell`); Chang et al. 2020 (`chang2020_embedded-in-reference-electrode-assb-limiting-factors`); Truong T.K. et al. 2025 (`truong2025_calendar-vs-cycle-aging-protocols-drt-assb`); Yoshida et al. 2024 (`yoshida2024_four-electrode-assb-cell-li-transport`)]

### 노화, 압력, 접촉 면적

노화 저항을 어느 계면에 돌릴지는 논문마다 다른 수단으로 정했다. Fukunishi et al. 2023의 흑연 논문은 333 K 가속 열화 뒤 R_X가 ×8.87 늘어 SE 분해 표면층을 가장 심각한 원인으로 적었다. Orue Mendizabal et al. 2023은 기준극 없이 대칭 셀을 빼서 완전지 노화가 CAM/SE 계면에서만 온다고 결론지었지만, 검토 측은 원문의 자기 기준이 R2 배정을 기각한다고 본다. Truong et al. 2025는 48 h 정전위 유지가 1C 사이클보다 용량을 더 잃는다고 보고했고, 검토 측은 두 프로토콜이 명목 시간만 맞췄다고 본다. Fukunishi et al. 2023의 NCM523 논문에서는 두 전해질계의 R3이 함께 늘었지만 용량 손실은 LPSI 계에만 있었다. [근거: Fukunishi et al. 2023 (`fukunishi2023_graphite-three-electrode-impedance-cyclability`); Orue Mendizabal A. et al. 2023 (`oruemendizabal2023_multiconfiguration-geis-drt-nmc622-lpscl-li-interfaces`); Truong T.K. et al. 2025 (`truong2025_calendar-vs-cycle-aging-protocols-drt-assb`); Fukunishi et al. 2023 (`fukunishi2023_ncm523-three-electrode-impedance-degradation`)]

압력은 저항을 바꾸지만 무엇을 바꾸는지는 아직 갈리지 않는다. Ramanayagam et al. 2026은 3전극으로 갈라 두 전극 모두 고압에서 저항이 낮았고, 양극 TLM 적합의 j₀가 0.74에서 1.33 A m⁻²로 커졌다고 적었다. 검토 측은 접촉 면적을 고정한 적합이어서 j₀ 증가가 면적 변화와 갈리지 않는다고 본다. Yoshida et al. 2024는 압력이 R₁과 R₂를 줄이되 Ea는 바꾸지 않는다고 적었다. 검토 측은 Yu et al. 2024의 재가압이 P3만이 아니라 스펙트럼 전체를 줄였다고 본다. [근거: Ramanayagam et al. 2026 (`ramanayagam2026_stack-pressure-three-electrode-assb-impedance`); Yoshida et al. 2024 (`yoshida2024_four-electrode-assb-cell-li-transport`); Yu et al. 2024 (`yu2024_drt-time-resolved-aging-sulfide-assb-fullcell`)]

정전용량이 접촉 면적을 따라간다는 전제는 고체전지 계면에서 아직 확인되지 않았다. Burton et al. 2026은 금속 집전체와 Li₆PS₅Cl의 접촉 면적을 정전용량으로 읽어, 니켈을 펠릿에 직접 입히면 300배 넘게 늘어난다고 적었다. 같은 셀에서 리튬 전위에 이르는 시간은 10배만 늘었는데, 검토 측은 접촉 면적을 따로 재지 않았고 시간도 면적만 따라가는 양이 아니어서 어느 쪽이 틀렸는지 가려지지 않는다고 본다. Doppler et al. 2016은 면적을 광학 현미경으로 따로 재어 정전용량이 면적에 곧게 비례함을 보였지만, 800 °C의 니켈과 YSZ 계이고 그 크기는 이중층 기대값보다 거의 한 자릿수 컸다. 우리 검산에서 Fukunishi et al. 2023 NCM523 논문의 유효 용량은 입자 크기를 바꿨을 때 면적처럼 변하지 않았다. [근거: Burton et al. 2026 (`burton2026_contact-area-from-cpe-capacitance-ctta-argyrodite`); Doppler et al. 2016 (`doppler2016_ni-ysz-pattern-electrode-capacitance-area`); Fukunishi et al. 2023 (`fukunishi2023_ncm523-three-electrode-impedance-degradation`)]

### 확산계수와 측정 창

확산계수는 같은 물질에서도 측정법에 따라 자릿수로 갈린다. Xie et al. 2008은 액체 전해질 3전극 셀에서 스퍼터 LiCoO₂ 박막을 네 방법으로 재어 6.4×10⁻¹⁴–6.0×10⁻⁹ cm² s⁻¹의 범위를 얻었고, EIS 값이 GITT, PITT보다 거의 두 자릿수 컸다. 원문은 PITT를 가장 믿을 만하다고 판정했지만, 검토 측은 σ 환산의 기준이 어긋나 그 판정이 서지 않는다고 본다. Chien et al. 2023은 ICI와 GITT의 D 상대차가 평균 0.15라고 적었으나, D의 절대값은 BET 면적 선택에 제곱으로 묶여 있다. 우리 계산으로는 BET 면적 대신 D50 구 기하를 쓰면 같은 데이터에서 D가 ×2.52 움직인다. [근거: Xie J. et al. 2008 (`xie2008_lco-thin-film-orientation-diffusion-gitt-pitt-eis`); Chien et al. 2023 (`chien2023_ici-rapid-solid-state-diffusion-coefficient`)]

고체셀에서 잰 동역학 값과 저항 성분에는 상대극과 측정 창이 함께 들어간다. Park 2024는 산화 b 0.76과 환원 b 0.58의 차이를 양극 내부 확산의 비대칭으로 해석했지만, 검토 측은 기준전극이 없어 리튬 금속 계면의 몫이 분리되지 않았다고 본다. Barai et al. 2018은 측정 시간 척도를 t = 1/f로 맞추면 방법 간 총저항이 맞는다고 적었지만, 검토 측은 R₀, R_CT, R_p 성분 값은 창 경계 선택이 정한다고 본다. 우리는 Chang et al. 2020이 Barai et al. 2018을 저항 분해의 근거로 인용했지만, 원전의 경계는 시점 규약이라 그대로 옮겨지지 않는다고 본다. [근거: Park 2024 (`park2024_asymmetric-kinetics-low-mass-loading-nmc111-latp-li-metal`); Barai et al. 2018 (`barai2018_measurement-timescale-internal-resistance-methods`); Chang et al. 2020 (`chang2020_embedded-in-reference-electrode-assb-limiting-factors`)]

### 이 장의 값

| 값 | 표기 | 근거 |
|---|---|---|
| R-LTO 기준 전위(액체셀 문헌값) | 1.55 V vs. Li\|Li⁺ | Ikezawa et al. 2020 (`ikezawa2020_lto-reference-electrode-assb-three-electrode-eis`) |
| 리튬화 금선 개방회로 전위(액체 Li\|Li) | ∼0.311 V | Solchenbach et al. 2016 (`solchenbach2016_gold-wire-micro-reference-electrode-liquid-t-cell`) |
| 2전극 재구성 중주파 호 저항(LTFS) | 307 Ω cm² | Dugas et al. 2021 (`dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer`) |
| 3전극으로 본 양극 율 특성 향상 | 33% higher | Hertle et al. 2023 (`hertle2023_micro-reference-electrode-lithiated-gold-wire-assb`) |
| LiCoO₂ 박막 D̃Li 전체 범위 | 6.4×10⁻¹⁴–6.0×10⁻⁹ cm² s⁻¹ | Xie J. et al. 2008 (`xie2008_lco-thin-film-orientation-diffusion-gitt-pitt-eis`) |
| 배선만 바꾼 DRT 봉우리 변동 | −15 % ~ +69 % | Yu et al. 2024 (`yu2024_drt-time-resolved-aging-sulfide-assb-fullcell`) |
| 333 K 가속 열화 뒤 흑연 R_X 증가 | ×8.87 | Fukunishi et al. 2023 (`fukunishi2023_graphite-three-electrode-impedance-cyclability`) |
| 양극 교환전류밀도 j₀(389 MPa) | 1.33 A m⁻² | Ramanayagam et al. 2026 (`ramanayagam2026_stack-pressure-three-electrode-assb-impedance`) |

### 아직 열린 문제

- 기준극 누설을 재고 같은 고체셀 안에서 Li 대비 영점을 정한 3전극 논문은 이 장에 없다. R-LTO와 Li–In의 영점은 인용값이고, 금선의 영점은 액체셀이나 다른 교정 셀에서 왔다. [근거: Ikezawa et al. 2020 (`ikezawa2020_lto-reference-electrode-assb-three-electrode-eis`); Fukunishi et al. 2023 (`fukunishi2023_graphite-three-electrode-impedance-cyclability`); Fukunishi et al. 2023 (`fukunishi2023_ncm523-three-electrode-impedance-degradation`); Dugas et al. 2021 (`dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer`); Sedlmeier et al. 2023 (`sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode`); Solchenbach et al. 2016 (`solchenbach2016_gold-wire-micro-reference-electrode-liquid-t-cell`)]
- 전하이동 저항의 증가가 j₀ 변화인지 접촉 면적 손실인지 가를 수단이 정해지지 않았다. Ramanayagam et al. 2026의 적합은 둘을 한 곱으로만 본다. C_dl을 접촉 면적의 대리로 쓰는 전제는 우리 검산으로 Yoshida et al. 2024에서 깨지고, Burton et al. 2026은 그 전제를 확인하지 않고 가정했다. 우리 해석으로는 ICI가 한 차단에서 내는 R과 k의 비가 면적이 약분되는 후보지만 원자료가 필요하다. [근거: Ramanayagam et al. 2026 (`ramanayagam2026_stack-pressure-three-electrode-assb-impedance`); Yoshida et al. 2024 (`yoshida2024_four-electrode-assb-cell-li-transport`); Burton et al. 2026 (`burton2026_contact-area-from-cpe-capacitance-ctta-argyrodite`); Chien et al. 2023 (`chien2023_ici-rapid-solid-state-diffusion-coefficient`); Fukunishi et al. 2023 (`fukunishi2023_ncm523-three-electrode-impedance-degradation`)]
- 노화와 압력 효과가 셀 간 산포보다 큰지 판단할 근거가 없다. 검토 측은 Truong et al. 2025에서 신품 셀 사이 저주파 저항 산포가 cycle 노화 변화와 같은 크기라고 지적하고, Yu et al. 2024, Ramanayagam et al. 2026도 조건당 셀 하나다. [근거: Truong T.K. et al. 2025 (`truong2025_calendar-vs-cycle-aging-protocols-drt-assb`); Yu et al. 2024 (`yu2024_drt-time-resolved-aging-sulfide-assb-fullcell`); Ramanayagam et al. 2026 (`ramanayagam2026_stack-pressure-three-electrode-assb-impedance`); Fukunishi et al. 2023 (`fukunishi2023_ncm523-three-electrode-impedance-degradation`)]
- 확산계수의 측정 기준이 정해지지 않았다. Xie et al. 2008의 방법 간 판정, Chien et al. 2023의 면적 가정, Park 2024의 Randles–Ševčík 적용이 각각 검토 측의 반론을 받는다. [근거: Xie J. et al. 2008 (`xie2008_lco-thin-film-orientation-diffusion-gitt-pitt-eis`); Chien et al. 2023 (`chien2023_ici-rapid-solid-state-diffusion-coefficient`); Park 2024 (`park2024_asymmetric-kinetics-low-mass-loading-nmc111-latp-li-metal`)]

### 먼저 읽을 논문

1. Vadhva et al. 2021 (`vadhva2021_eis-for-assb-theory-methods`) — 등가회로 해가 유일하지 않다는 원칙과 K–K, 대칭셀, 조건 변화라는 점검 목록을 먼저 잡아 준다.
2. Dugas et al. 2021 (`dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer`) — 같은 셀, 같은 상태에서 좋은 2전극 적합이 전극 식별을 뜻하지 않음을 보인 표본이다.
3. Zaghib K. et al. 1999 (`zaghib1999_lto-negative-electrode-spe-polymer-li-ion`) — 여러 3전극 논문이 기대는 R-LTO 1.55 V의 인용 사슬이 원전에서 어떻게 끊기는지 보여 준다.
4. Sedlmeier et al. 2023 (`sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode`) — 0.62 V를 보이는 Li–In 전극도 Li를 내지 못할 수 있고 기준 전위가 교정 셀에서 옮겨 온 값임을 함께 다룬다.
5. Xie J. et al. 2008 (`xie2008_lco-thin-film-orientation-diffusion-gitt-pitt-eis`) — 한 물질의 확산계수가 측정법에 따라 자릿수로 갈리는 출발점이다.

## 이 장의 논문 (23편)

| digest | 저자 · 연도 | 제목 | 한 줄 결론 |
|---|---|---|---|
| `zaghib1999_lto-negative-electrode-spe-polymer-li-ion` | Zaghib K. et al. 1999 | Electrochemical study of Li₄Ti₅O₁₂ as negative electrode for Li-ion polymer rechargeable batteries | LTO 음극은 무용매 SPE 셀에서 약 1.5 V 평탄과 155, 157 mA h g⁻¹를 냈지만, 하류가 인용한 1.55 V라는 숫자는 지면에 없다. |
| `xie2008_lco-thin-film-orientation-diffusion-gitt-pitt-eis` | Xie J. et al. 2008 | Orientation dependence of Li–ion diffusion kinetics in LiCoO2 thin films prepared by RF magnetron sputtering | 스퍼터 LiCoO₂ 박막의 D̃Li는 (104) 배향이 (003)보다 크고 방법마다 자릿수가 갈리며, 원문은 PITT를 가장 믿을 만하다고 보았다. |
| `illig2012_charge-transfer-contact-resistance-lfp-drt-ecm` | Illig et al. 2012 | Separation of Charge Transfer and Contact Resistance in LiFePO4-Cathodes by Impedance Modeling | DRT, 대칭셀, 온도와 SOC 지도로 LFP 양극의 열활성 호는 전하이동, 온도 무관 호는 집전체 접촉으로 이름 붙였다. |
| `doppler2016_ni-ysz-pattern-electrode-capacitance-area` | Doppler et al. 2016 | The Capacitance of Nickel Pattern Electrodes on Zirconia Electrolyte | YSZ 단결정 위 니켈 박막 전극의 정전용량은 면적에 곧게 비례하지만, 그 크기는 이중층 모형이 예상한 값보다 거의 한 자릿수 크다. |
| `solchenbach2016_gold-wire-micro-reference-electrode-liquid-t-cell` | Solchenbach et al. 2016 | A Gold Micro-Reference Electrode for Impedance and Potential Measurements in Lithium Ion Batteries | 150 nA로 1 h 리튬화한 금 미세 기준극은 액체셀에서 Li 대비 ∼0.311 V를 500 h 넘게 지켜 표류 없는 3전극 임피던스를 준다. |
| `barai2018_measurement-timescale-internal-resistance-methods` | Barai et al. 2018 | A study of the influence of measurement timescale on internal resistance characterisation methodologies for lithium-ion cells | 내부 저항 값은 측정 방법보다 측정 시간 척도가 정하고, 시간 척도를 맞추면 방법 간 총저항이 맞는다. |
| `nam2018_three-electrode-assb-failure-modes-li-in-depletion` | Nam et al. 2018 | Diagnosis of failure modes for all-solid-state Li-ion batteries enabled by three-electrode cells | 전고체 3전극 셀로 보면 Sn 반쪽전지 방전은 Li–In 상대극이 끝내고, 얇은 SE 완전지는 Li 관통으로 연성 단락된다. |
| `chang2020_embedded-in-reference-electrode-assb-limiting-factors` | Chang et al. 2020 | Characterization of limiting factors of an all-solid-state Li-ion battery using an embedded indium reference electrode | 매립 In 기준극을 넣은 완전지에서 첫 충전의 큰 용량 손실은 TiS₂ 양극이 아니라 Li-Si 음극에서 온 것으로 갈렸다. |
| `ikezawa2020_lto-reference-electrode-assb-three-electrode-eis` | Ikezawa et al. 2020 | Performance of Li4Ti5O12-based reference electrode for the electrochemical analysis of all-solid-state lithium-ion batteries | 화학 환원 LTO 메시 기준극으로 LCO\|LGPS\|Li-In 셀의 전극 전위와 임피던스를 나눴고, 2전극 해석이 양극 저항을 과대평가함을 보였다. |
| `dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer` | Dugas et al. 2021 | Engineered Three-Electrode Cells for Improving Solid State Batteries | 셀 단면을 덮는 Li₀.₅In:SE 기준층으로 3전극 측정을 하면, 2전극에서는 섞여 버리는 양극과 상대극의 임피던스를 따로 볼 수 있다. |
| `vadhva2021_eis-for-assb-theory-methods` | Vadhva et al. 2021 | Electrochemical Impedance Spectroscopy for All-Solid-State Batteries: Theory, Methods and Future Outlook | 전고체전지 EIS는 회로 해가 유일하지 않으므로 K–K 검증, 조건 변화, 대칭셀 비교로 회로를 세워야 한다. |
| `chien2023_ici-rapid-solid-state-diffusion-coefficient` | Chien et al. 2023 | Rapid determination of solid-state diffusion coefficients in Li-based batteries via intermittent current interruption method | ICI는 GITT와 같은 식으로 D를 훨씬 짧은 시간에 얻지만, D와 활성 면적의 곱을 가르지는 못한다. |
| `fukunishi2023_graphite-three-electrode-impedance-cyclability` | Fukunishi et al. 2023 | Impedance Analysis and Cyclability Evaluation of Graphite Composite Electrodes with All-Solid-State Three-Electrode Cells | 3전극 고체셀로 흑연 복합전극 저항을 성분별로 나눴고, 333 K 열화는 SE 분해 표면층의 저항 증가로 배정했다. |
| `fukunishi2023_ncm523-three-electrode-impedance-degradation` | Fukunishi et al. 2023 | AC impedance analysis of NCM523 composite electrodes in all-solid-state three electrode cells and their degradation behavior | 3전극 셀로 NCM523 복합양극 임피던스를 다섯 성분으로 나눴고, 사이클 뒤 두 전해질계 모두 전하이동 저항 R3이 크게 늘었다. |
| `hertle2023_micro-reference-electrode-lithiated-gold-wire-assb` | Hertle et al. 2023 | Miniaturization of Reference Electrodes for Solid-State Lithium-Ion Batteries | 지름 10 µm 금 도금 텅스텐 선에 Li를 도금해 0 V 기준극을 만들고, 2전극에서 섞이던 양극과 음극 기여를 나눴다. |
| `oruemendizabal2023_multiconfiguration-geis-drt-nmc622-lpscl-li-interfaces` | Orue Mendizabal A. et al. 2023 | Understanding Interfaces at the Positive and Negative Electrodes on Sulfide-Based Solid-State Batteries | 네 구성의 황화물 셀을 전류 인가 중 EIS와 DRT로 비교해, Li 계면 void는 가역적이고 완전지 노화는 양극 계면에서 온다고 결론지었다. |
| `sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode` | Sedlmeier et al. 2023 | A Micro-Reference Electrode for Electrode-Resolved Impedance and Potential Measurements in All-Solid-State Battery Pouch Cells and Its Application to the Study of Indium-Lithium Anodes | 같은 Li-In 전극도 Li 박 면이 분리막을 향할 때만 Li 원천이 되고, 0.62 V 개방회로 전위로는 그 차이를 가를 수 없다. |
| `park2024_asymmetric-kinetics-low-mass-loading-nmc111-latp-li-metal` | Park 2024 | Unraveling Asymmetric Electrochemical Kinetics in Low-Mass-Loading LiNi1/3Mn1/3Co1/3O2 (NMC111) Li-Metal All-Solid-State Batteries | 검토 측은 충방전 비대칭이 셀 전류에는 나타나지만 양극 내부의 확산과 리튬 금속 계면의 영향은 분리되지 않았다고 본다. |
| `yoshida2024_four-electrode-assb-cell-li-transport` | Yoshida et al. 2024 | An all-solid-state electrochemical four-electrode cell: application to Li-ion transport between two sulfide solid electrolytes | 4전극 셀로 황화물\|황화물 계면의 Li⁺ 수송 저항을 분리했고, 그 Ea는 전도도가 낮은 쪽 전해질의 벌크값과 비슷했다. |
| `yu2024_drt-time-resolved-aging-sulfide-assb-fullcell` | Yu et al. 2024 | Time-resolved impedance spectroscopy analysis of aging in sulfide-based all-solid-state battery full-cells using distribution of relaxation times technique | 황화물 NMC/graphite 완전지 EIS를 DRT로 풀어 P1–P5 지도를 내놓았으나, 정규화와 재현성 폭이 보고되지 않았다. |
| `truong2025_calendar-vs-cycle-aging-protocols-drt-assb` | Truong T.K. et al. 2025 | Probing solid-state battery aging: evaluating calendar vs. cycle aging protocols via time-resolved electrochemical impedance spectroscopy | 같은 48 h에서 정전위 유지는 1C 사이클보다 용량을 더 잃고, 원문은 그 원인을 양극–전해질 계면 저항 증가로 본다. |
| `burton2026_contact-area-from-cpe-capacitance-ctta-argyrodite` | Burton et al. 2026 | Methodological Optimisation and Interpretation of Coulometric Titration Time Analysis | 니켈을 Li₆PS₅Cl 펠릿에 직접 입히면 정전용량으로 읽은 접촉 면적은 300배 넘게 늘지만, 리튬 전위에 이르는 시간은 10배만 는다. |
| `ramanayagam2026_stack-pressure-three-electrode-assb-impedance` | Ramanayagam et al. 2026 | Elucidating the Influence of Stack Pressure on Anode and Cathode Impedance of All-Solid-State Batteries via Three-Electrode Measurements | 3전극 측정으로 양극과 In–Li 음극을 갈라 보니 두 전극 모두 389 MPa에서 저항이 낮았고, 양극의 차이는 j₀ 변화로 적합됐다. |
