<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 쪽은 표지 포함 PDF p.1–12: p.1은 배포 표지, p.2가 논문 첫 쪽, p.12가 참고문헌 끝. 인쇄 식별자는 연속 쪽 번호가 아니라 JES 167, 120543. 별도 SI 없음.
[인쇄] = 본문·표·캡션·그림 안 글자, [판독] = 첨부 크롭의 눈금 사이에서 읽은 근삿값(오차는 판독 폭이지 통계 오차가 아님), [카드 산술] = 식과 입력을 밝힌 계산, [미확인] = 받은 원문에 명시되지 않은 값. 카드의 해석·제안은 저자 결과와 구별한다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png. 안 본 크롭: tab_1.png (Table I, p.8); 염 침투 길이와 용량의 관계는 PDF 글 층과 p.7–8 본문에서 읽었다. Table A·I는 p.11 쪽 그림·글로 확인. 손 크롭·다시 자른 것 없음(실행기 몫). -->
# 먼저 반응한 곳의 평형전위가 얼마나 떨어지는지가 다음 반응의 폭을 정한다 — 전도도 비는 초기 우세면을, OCV–SOC 기울기는 편재의 지속을 설명하지만, 방전 중간에 전극 중앙을 지나는 피크는 저전류 NMC811의 고정된 내부 최대를 입증하지 않는다 — Fan Wang · Journal of The Electrochemical Society · 2020

> slug `wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode` · DOI `10.1149/1945-7111/abb383` · type `이론 · Li 금속 반쪽전지 정전류 방전 P2D + 두 구역 등가회로 · 수송/반응 계산 (DEM·MPM·가압 실험 아님)` · PDF `70ef5bce-125._Thermodynamic_origin_of_reaction_non-uniformity_in_battery_porous_electrodes_and_its_mitigation.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Thermodynamic Origin of Reaction Non-Uniformity in Battery Porous Electrodes and Its Mitigation
> **저자 · 소속**: Fan Wang and Ming Tang · Department of Materials Science & NanoEngineering, Rice University, Houston, Texas 77005, United States of America · *Journal of The Electrochemical Society*, **167** (2020) **120543** (논문 번호) · DOI `10.1149/1945-7111/abb383` [인쇄 p.1 인용 줄·p.2 논문 첫 쪽].
> **이웃 카드 (링크만)**: [`kim2026_operando_neutron_thick_nmc811_interior_hotspot`](kim2026_operando_neutron_thick_nmc811_interior_hotspot.md)
> **절대값 전이**: 안 된다 — 액체가 기공을 채운 연속체 반쪽전지의 방전 계산이다. 가져올 것은 반응 위치·폭·시간을 구별하는 법과 OCV 피드백의 검정 방법이지, 고체 복합 양극의 전도도·접촉저항·기공률·피크 위치가 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**한 문장:** STEP4에서 “어느 면이 먼저 반응하는가”와 “그 편차가 다음 SOC에서도 남는가”를 따로 물어야 한다. 균일한 초기 SOC에서는 전자·이온 전위 강하가 먼저 반응할 면을 가르지만, 방전이 진행되면 이미 리튬이 들어간 곳의 \(U_{\rm eq}\) 하락이 그곳의 과전압을 낮추므로, 같은 전도도에서도 반응대가 좁게 이동할 수도, 전극 두께에 걸쳐 넓어질 수도 있다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 집전체 쪽 시작은 어떤 조건에서 가능한가? | 방전 전류 크기 \(I>0\)에서 \(\Delta U_{\rm ss}=IL_R(\sigma_{\rm eff}^{-1}-\kappa_{\rm eff}^{-1})/2\). 전자 수송이 더 어려우면 집전체 쪽, 이온 수송이 더 어려우면 분리막 쪽이 먼저 반응한다. 초기 \(U_{\rm eq}\)는 균일하다. | [인쇄] p.5–6, Fig. 3, 식 15–16 |
| 같은 전도도 비인데 왜 분포가 다른가? | 가상 재료에서 **다른 입력을 고정**하고 \(\Delta U_{\rm eq}\)만 0.001 → 0.01 → 1 V로 바꾸면 좁은 이동 전선 → 유한 폭 반응대 → 거의 균일 반응이 된다. 재료명이 다른 두 전극의 비교보다 강한 근거다. | [인쇄] p.4–5, 식 4, Fig. 2b–d; 200 µm, 0.5 C |
| 가운데 최대가 OCV의 증거인가? | 아니다. Fig. 5b의 높은 단일 피크는 평탄한 OCV·높은 전자전도도에서 **이동 전선을 DoD = 0.5에 잘라 본 것**이다. 전도도를 맞추면 그 시점에 두 피크, 공간 구배를 주면 낮고 넓은 전류가 나온다. | [인쇄] p.8–9, Fig. 5a–d; [판독] 단일 피크 \(\tilde X\simeq0.52\pm0.01\), §3 |
| 저전류일수록 열역학적 편재가 강해진다는 뜻인가? | 고정된 재료·두께·유효전도도에서 \(\lambda\propto\Delta U_{\rm eq}/I\). **전류만 줄이면 오히려 균일 반응 쪽**이다. 저전류에서 남는 피크라면 해당 SOC 구간의 OCV가 얼마나 평탄한지, 피크가 실제 이동하는지 따로 확인해야 한다. | [인쇄] p.6 식 18–19; 마지막 문장은 카드 적용 판단 |
| 계산이 예측하는 것의 범위는? | 반응 폭과 이용률. \(W_{\rm RZ}\)와 \(\lambda\)의 비교, 염 고갈 시 UR/MZR 양 극한 사이의 용량 보간까지 있다. \(\lambda\)는 **최대 위치를 주는 식이 아니다.** | [인쇄] p.6–8, Fig. 4, Table I, 식 19–21 |

⛔ **한정어:** 실험적 NMC811·저전류·집전체 시작·지속적인 가운데 최대를 한꺼번에 재현한 논문이 아니다. NMC111 계산은 **분리막에서 시작해** DoD 0.1 전에 거의 균일해진다 [인쇄 p.3–4, Fig. 1a–b]. 압밀 계획의 **단계 4**와 후보 표의 **STEP4 반응분포 해석**은 다른 일이다.

## 0-1. ★ 고른 의도 대조

고른 의도(N-125): **“STEP4 반응분포 해석 — 저전류 ‘집전체 쪽 시작 + 가운데 최대’ 가 벌크 유효 전도도 비로 설명되지 않을 때의 후보 기전 (OCV 열역학)”**. 근거 꼬리: b33 · `kim2026_operando_neutron_thick_nmc811_interior_hotspot` · L224 · L280.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| 전도도 비로 설명되지 않는 분포에 OCV 열역학을 후보로 둔다 | **채움** | \(\eta=\Phi_L-\Phi_S+U_{\rm eq}\). 먼저 반응한 곳의 \(U_{\rm eq}\)가 더 떨어져 국소 \(j_{\rm in}\)을 누른다. Fig. 2에서 모델 전극 200 µm, 액체 전해질, 0.5 C, 고정 \(\sigma_{\rm eff}=100\) S/m에서 OCV 기울기만 바꾼 대조 [인쇄 p.4–5, p.11 Table A·I]. |
| 저전류의 집전체 쪽 시작을 OCV로 설명한다 | **일부 — 시작 방향의 조건은 있으나 OCV 단독 원인은 없음** | 균일한 초기 SOC에서 \(\kappa_{\rm eff}>\sigma_{\rm eff}\)이면 집전체가 유리하다는 회로 해석 [인쇄 p.5–6]. 기울기는 SOC 차가 생긴 **뒤의 피드백**에 작용한다. 실제 재료 예인 NMC111과 LFP는 둘 다 분리막에서 시작 [인쇄 p.3–4, Fig. 1]. |
| 가운데 최대가 생긴다 | **일부 — 이동 중 순간 최대는 있음** | Fig. 1d의 LFP 피크가 분리막 → 집전체로 전극 내부를 통과한다. Fig. 5b의 빨강은 모델 재료, \(\Delta U_{\rm eq}=0.001\) V, DoD = 0.5일 때 가운데 부근의 **반응 전류**. Fig. 5d의 완만한 내부 최대는 **누적 Li 농도**로, 같은 양이 아니다 [인쇄 p.4, 8–9; 판독 §3]. |
| 한 저전류 NMC811 조건에서 ‘집전체 쪽 시작 + 가운데 최대’를 검증한다 | **없음** | NMC111·LFP·가상 전극의 Li 금속 반쪽전지 **방전**이다. 중성자 측정, NMC811의 국소 OCV, 해당 관측의 시간 순서·방향을 재현한 계산 없음. 모델 온도 298 K [인쇄 p.2 기호표]; 압력·누른 채/뺀 뒤·진밀도는 측정 조건이 아니다. |
| 가리킨 카드의 2차 인용과 일치하는가? | **서지는 보완, 기전은 위 범위에서만** | 후보 행의 저자·제목·학술지·권·논문 번호는 일치. DOI는 원문 p.2에 인쇄. L224·L280의 문장 자체는 첨부되지 않아 그 줄의 수치나 단정 여부는 직접 대조할 수 없다. |

## 1. 한 줄 요약

**반응할 쪽은 저항 차의 부호, 그쪽에 머물 수 있는 범위는 저항 차에 의한 전위 강하와 사용 가능한 OCV 변화폭의 비, 정상 분포에 접근하는 시간은 계면저항까지 포함한 시정수로 나뉜다** [인쇄 p.5–6 식 15–19]. 이 셋을 구별하면 “내부에서 빨리 반응했다”는 관측 하나에서 전자 수송 병목이나 평형전위 효과 하나를 역으로 단정하지 않게 된다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Fan Wang · Ming Tang (교신 Ming Tang, Rice University) | *Journal of The Electrochemical Society* 167 (2020) 120543 | `10.1149/1945-7111/abb383` | NMC111, LFP 및 \(U_{\rm eq}(f_{\rm Li})\)를 지정한 가상 양극 / 1 M LiPF₆ in EC/DMC 50:50 wt% / Li 금속 | 두께 방향 P2D 정전류 방전 + 두 구역 등가회로 해석 + 선행 염 침투 모델에 의한 용량 보간 |

서지는 [인쇄 p.1–2], 재료·방법은 [인쇄 p.3–5, 11–12]. 접수 2020-05-11, 수정본 접수 2020-08-26, 출판 2020-09-07, CC BY 4.0 [인쇄 p.2]. P2D는 전극 두께 방향과 입자 내부 반지름 방향을 결합한다. 실제 단면의 2D 입자 배치나 3D 접촉망을 푼 것이 아니다.

## 3. 핵심 수치

### 3-1. 같은 면전류에서 재료를 비교한 시험과 기울기만 바꾼 시험

| 설정·출력 | 값과 뜻 | 근거 |
|---|---|---|
| 실제 재료 비교 | NMC111 및 LFP, \(L_{\rm cat}=200\) µm, \(I=5\) mA/cm². NMC111은 DoD 0.1 전 초기 편재가 대부분 사라지고, LFP는 좁은 반응 피크가 이동한다. | [인쇄] p.3–4, Fig. 1 |
| 통제 비교 | \(f_{\rm Li}=1-\mathrm{SOC}\), \(U_{\rm eq}=3-(\Delta U_{\rm eq}/4)\ln[f_{\rm Li}/(1-f_{\rm Li})]\) V. \(f_{\rm Li}=0.5\)에서 기울기의 **크기**를 0.001, 0.01, 0.1, 1 V 등으로 바꾼다. 입자 내 확산은 빠르다고 둔다. | [인쇄] p.4 식 4, p.5 Fig. 2, p.12 Appendix A; 부호 주의 §11 |
| 전극 이용률 | \(\Delta U_{\rm eq}=0.001\to1\) V일 때 \(DoD_f\)의 **상대** 증가가 2 C에서 74%, 5 C에서 103%. 저율에서는 이용률이 비슷해도 깊이별 분포는 다를 수 있다. | [인쇄] p.4, Fig. 2b–f |
| 폭의 정의 | \(W_{\rm RZ}=(d\tilde X/d\tilde c_S)_{\tilde c_S=0.5,\,\mathrm{SOC}=0.5}\), \(\tilde c_S=c_S/c_{S,\max}\), \(\tilde X=X/L_{\rm cat}\). 농도 단면 접선의 역기울기이지 전류 피크의 반치폭이 아니다. 평탄한 농도에서는 1을 넘어 발산할 수 있다. | [인쇄] p.4–5, Fig. 2c,e |
| 모수와 폭 | \(\lambda=L_{R,\max}/L_{\rm cat}=2\Delta U_{\rm eq}/\{I L_{\rm cat}\lvert\kappa_{\rm eff}^{-1}-\sigma_{\rm eff}^{-1}\rvert\}\). \(\lambda\ll1\): 이동 반응대(MZR), \(\lambda\gg1\): 균일 반응(UR) 경향. \(W_{\rm RZ}\)와 약 0.1–100 범위에서 잘 맞는다고 저자가 보고한다. | [인쇄] p.6–7 식 18–19, Fig. 4a |
| 기하·전해질 기준 | \(\epsilon_{\rm cat}=0.25,\ L_{\rm sep}=25\) µm, \(\epsilon_{\rm sep}=0.55,\ \tau=\epsilon^{-0.5}\) (Table A·I 의 ‘Tortuosity’ · 기본 \(\tau_{\rm cat}=2\) [인쇄 p.7 Fig. 4 캡션]). 식 A·1–A·2 (및 A3·2–A3·3) 에 \(\epsilon_p/\tau_p\) 로 들어가므로 유효계수는 \(\epsilon/\tau=\epsilon^{1.5}\) [카드 산술] — 이 τ 는 우리 tau2 (수송 tortuosity = 문헌의 tortuosity factor) 자리이고 제곱근 값이 아니다 [메인 세션 대조 2026-11-30]. \(c_0=1000\) mol/m³, \(t_+=0.39,\ D_{\rm amb}=2.95\times10^{-10}\) m²/s, \(\kappa(c)=0.00233c\) S/m (\(c\) in mol/m³). | [인쇄] p.11 Table A·I |
| 전도도 정합 기준 | \(\kappa_{\rm eff}(1\,{\rm M})=\kappa_0\epsilon_{\rm cat}^{1.5}=0.291\) S/m. 이는 **다공성 양극 안 액체 경로의 유효값**이다. P2D 계산 중의 \(\kappa_{\rm eff}(c)\)는 일정하지 않다. | [인쇄] p.7–9, Fig. 5; p.11 Table A·I |

### 3-2. 크롭 판독 — 위치, 순간 반응률, 누적 상태

아래 수치의 출처는 각 행의 첨부 그림이다. **좌표 원점은 집전체, 오른쪽 끝은 분리막**이다 [인쇄 p.5 Fig. 2 캡션, p.11 Appendix A]. 조건·범례·DoD 표시는 [인쇄]; 곡선 높이·위치의 `≈`는 모두 **[판독]**이다. 선 중심을 가까운 주눈금 사이에서 보간했다. 로그 축은 눈금 간 거리의 비가 아니라 **로그 거리**로 읽었다.

| 패널 · 축과 판독 폭 | 곡선에서 읽은 특징 |
|---|---|
| **Fig. 1a–b**, p.4 · \(X\) 주눈금 50 µm, 위치 ±4 µm; \(a_{\rm cat}j_{\rm in}\) 주눈금 5, ±0.5 mol m⁻³ s⁻¹; \(c_S\) 주눈금 10,000, ±600 mol/m³ | **NMC111.** (a) DoD = 0의 체적 반응 플럭스는 \(X=0,100,200\) µm에서 각각 ≈0.5, 1, 14. 중간 DoD 곡선들은 ≈2.5–3에 모인다. DoD = 1의 좌·우 끝은 ≈5.6, 1로 약간 역전한다. (b) 초기 \(c_{S,0}=22392\) mol/m³ [인쇄 Table A·I]; DoD ≈0.5에서 좌·우 ≈35,000, 37,000, 마지막 ≈49,500로 접근. **플럭스가 거의 균일해도 농도 단면에는 이전 반응 이력이 남는다.** |
| **Fig. 1d–e**, p.4 · 같은 \(X\)축; 플럭스 ±0.6, 농도 주눈금 5,000, ±800 mol/m³ | **LFP.** (d) DoD 0.1, 0.5, 0.9 피크가 각각 \(X\) ≈186, 96, 17 µm; 높이 ≈22, 18, 19 mol m⁻³ s⁻¹. 가운데 피크 앞뒤에도 같은 방향 이동이 보인다. (e) DoD 0.5의 집전체 부근은 ≈1,000 이하, 급상승은 ≈100 µm, 분리막 쪽은 ≈22,000 mol/m³. DoD 0.9에는 이 급상승이 왼쪽 끝 가까이 온다. (c,f)는 각각 전체에 퍼진 화살표와 좁은 이동 화살표를 그린 이상화이지 추가 측정이 아니다. |
| **Fig. 2a**, p.5 · \(f_{\rm Li}\) 주눈금 0.2, 전위 주눈금 0.4 V(삽입도 0.02 V); 본도 ±0.03 V, 삽입도 ±0.003 V | 네 곡선이 \(f_{\rm Li}=0.5,\ U_{\rm eq}=3\) V에서 만난다(식 4). 1 V 계열은 \(f\approx0.1,0.5,0.9\)에서 ≈3.55, 3.00, 2.45 V; 0.1 V 계열의 양옆은 ≈3.06, 2.95 V. 0.01 V 계열은 삽입도에서 완만히 내려가고 0.001 V는 이 축에서 거의 수평. 서로 다른 상수 OCV를 준 시험이 아니다. |
| **Fig. 2b–d**, p.5 · \(\tilde X,\tilde c_S\) 주눈금 0.2, 위치·농도 ±0.02–0.04 | (b) 0.001 V: DoD 0.1, 0.5, 0.9의 농도 중간점이 오른쪽 ≈0.93, 중앙 ≈0.52, 왼쪽 ≈0.10으로 이동. 뒤는 거의 1, 앞은 거의 0. (c) 0.01 V: DoD 0.5에서 \(\tilde c_S=0.5\) 통과가 \(\tilde X\approx0.57\); 그림의 파란 접선을 \(\tilde c_S=0,1\)로 연장한 두 위치 ≈0.35, 0.80. 음영은 이 **접선 폭**이다. (d) 1 V에서는 DoD 0.1, 0.5, 0.9 단면이 각각 \(\tilde c_S\approx0.1,0.5,0.9\)에서 두께에 걸쳐 거의 수평이다. |
| **Fig. 2e–f**, p.5 · (e) 양축 decade, \(W_{\rm RZ}\) 판독 ±0.08 decade; (f) \(C\) 로그, \(DoD_f\) 주눈금 0.2, ±0.02 | (e) \(\Delta U_{\rm eq}=0.001,0.01,0.1,1\) V 순서로 폭 ≈0.045, 0.5, 5, 75. (f) 같은 계열 순서로 낮은 두 전류점은 모두 ≈1; 1 C에서는 ≈0.75, 0.78, 1, 1; 2 C에서는 ≈0.47, 0.49, 0.71, 0.82; 5 C에서는 ≈0.21, 0.22, 0.37, 0.43. **저율에서 용량 일치는 반응 분포 일치의 검정이 아니다.** |
| **Fig. 4a–b**, p.7 · (a) 양축 decade, 좌표 ±0.08 decade; (b) \(\Delta U_{\rm eq}\) decade, \(DoD_f\) 주눈금 0.2, ±0.015 | (a) \((\lambda,W_{\rm RZ})\approx(0.07,0.045),(1.5,1),(14,10),(75,75)\). 중간 점들은 대체로 대각선보다 조금 아래다. (b) 2/3/5 C 순서로 낮은 기울기 평탄부 ≈0.47/0.35/0.22, 0.1 V 부근 ≈0.71/0.54/0.37, 높은 기울기 평탄부 ≈0.82/0.62/0.44. 점선·일점쇄선은 각각 MZR·UR 해석 한계이지 오차대가 아니다. |
| **Fig. 4c–d**, p.7 · \(\lambda\) decade, 재척도 세로축 0–1 사이 보간, ±0.06; 겹친 기호는 군집 폭으로만 판독 | (c) 2/3/5 C 모두 \(\lambda\lesssim0.1\)에서 ≈0, \(\lambda\approx1\)에서 ≈0.4–0.5, \(\lambda\gtrsim10\)에서 ≈1. 5 C 삼각형 일부는 양 끝에서 ≈−0.06, ≈1.06까지 보인다. (d) \(D_{\rm amb},L_{\rm cat},\epsilon_{\rm cat},\tau_{\rm cat},L_{\rm sep}\) 다섯 기호군도 낮은 \(\lambda\)에서 ≈0, 1 부근에서 ≈0.4–0.6, 10 부근에서 ≈0.9–1.05. 기호 겹침만으로 어느 변수의 효과가 가장 큰지는 가를 수 없다. |
| **Fig. 5a–b**, p.9 · \(\tilde X,\tilde c_S\) 주눈금 0.2, ±0.02; \(i_{\rm in}\) 주눈금 0.1 A/m², 큰 피크 ±0.005, 낮은 선 ±0.003 A/m² | (a) 정합한 균일 \(\sigma_{\rm eff}=0.291\) S/m: 양단부터 차고 안쪽은 늦는다. DoD ≈0.5에 양측은 거의 1, 안쪽 바닥은 ≈0.05–0.08; DoD 0.9에도 \(\tilde X\approx0.40\) 부근에 ≈0.25의 골이 남는다. (b) DoD = 0.5: **100 S/m 빨강**은 \(\tilde X\approx0.52\)에서 ≈0.24 A/m² 한 피크. **0.291 S/m 파랑**은 ≈0.16, 0.74에서 ≈0.05, 0.11 A/m² 두 피크. **공간 구배 노랑**은 대부분 ≈0.005–0.011 A/m². 정합이 피크를 둘로 낮추지만 평탄하게 만들지는 않는다. |
| **Fig. 5c–d**, p.9 · (c) \(\sigma_{\rm eff}\) decade, \(DoD_f\) 주눈금 0.2, ±0.02; (d) 양축 주눈금 0.2, ±0.03 | (c) 1/2/3 C 순서로 100 S/m에서 ≈0.74/0.47/0.35, 정합 수직선에서 ≈0.99/0.65/0.51. 더 낮은 ≈0.08–0.1 S/m에서 ≈1/0.83/0.65이며, 3 C는 최좌측 점에서 ≈0.61로 다시 낮아진다. 정합점이 모든 전류의 정확한 용량 최적점은 아니다. (d) 구배 전극 DoD 0.5의 \(\tilde c_S\)는 집전체 ≈0.32, 넓은 내부 최대(\(\tilde X\approx0.74\)) ≈0.64, 분리막 ≈0.50. (a)의 좁은 두 전선과 다르며, (b)의 순간 전류와도 다르다. |
| **Fig. 6a–b**, p.10 · \(\tilde X,\tilde c_S\) 주눈금 0.2, ±0.04 | (a) \(k_0=10^{-11}\): 오른쪽이 앞선다. DoD 0.5에서 집전체 쪽 ≈0.05, 중간 ≈0.4–0.5, 분리막 쪽 거의 1; DoD 0.9에도 집전체 쪽 ≈0.38. (b) \(10^{-13}\): DoD 0.5에서 좌측 ≈0.28, 중간 ≈0.45, 우측 ≈0.8; DoD 0.9의 좌측 ≈0.75. 계면 반응을 늦추면 이전에 거의 참여하지 않던 깊이도 반응한다. 패널별 캡션은 0.5 C [인쇄]; 머리의 1 C와 충돌(§11). |
| **Fig. 6c**, p.10 · \(k_0\) 로그 눈금 \(10^{-14},10^{-12},10^{-10},10^{-8}\), \(DoD_f\) 주눈금 0.2, ±0.02 | 1/2/3 C 순서로 \(k_0=10^{-8}\)에서 ≈0.74/0.47/0.35, \(10^{-11}\)에서 ≈0.80/0.54/0.42, \(10^{-13}\)에서 ≈0.92/0.63/0.49. 더 작은 끝에서 이득은 포화한다. **그림 범위 밖**의 아주 작은 \(k_0\)에서 전압 컷오프 때문에 용량이 나빠질 수 있다는 것은 p.10의 해석이다. |
| **Fig. 7a**, p.10 · DoD 주눈금 0.2, 종점 ±0.01; 전위 주눈금 0.1 V, ±0.01 V | 1 C, 세로축 하단 2.6 V에서 빨강 기준/파랑 정합/노랑 구배/초록 느린 반응의 DoD ≈0.75/0.99/0.87/0.90. 기준은 ≈2.92 V에서 시작해 ≈0.7 DoD 이후 급락; 정합·구배는 초기에 ≈2.89 V이지만 더 오래 유지된다. 느린 반응은 시작 ≈2.74 V, 넓은 최대 ≈2.81 V, 이후 하강. 전압 강하와 용량을 별도로 읽어야 한다. |
| **Fig. 7b**, p.10 · DoD 주눈금 0.2, 에너지 손실 주눈금 1 J/cm², ±0.15 J/cm² | 모두 원점에서 출발. DoD ≈0.5에서 기준·정합·구배는 대략 1.2–1.6, 느린 반응은 ≈3 J/cm². 각 곡선 **자체의 끝**에서는 각각 ≈2.3/3.6/2.7/6.0 J/cm²이지만 끝 DoD가 다르다. 손실률 비교는 공통 DoD에서 자르는 것이 맞다. |

### 3-3. 관측과 기전의 경계

- **계산 관측:** Fig. 1에서는 재료에 따라 공간 분포가 다르다. 그러나 입자 반지름·고상 확산계수·초기 농도도 다르다. **기울기에 대한 인과 대조는 Fig. 2**다. “P2D simulations are performed with varied \(\Delta U_{eq}\) while all the other system properties are kept unchanged.” [인쇄 p.4]
- **저자 해석:** 초기 \(\nabla\Phi_L,\nabla\Phi_S\)가 만든 \(j_{\rm in}\)의 차이가 \(\nabla U_{\rm eq}\)를 만들고, 그 기울기가 후속 전류 차이를 줄인다. 넓은 평탄부에서는 이 피드백이 약해서 먼저 리튬이 들어간 구역이 차고 난 다음에야 다음 구역으로 전선이 간다 [인쇄 p.5]. 평탄부가 *처음부터 중앙을 선택한다*는 설명이 아니다.
- **완화의 대가:** 저자는 \(k_0\) 저하에 의한 1–3 C 용량 이득을 20–35%로 요약한다 [인쇄 p.9]. 1 C에서 전자전도도 저하·구배는 방전 전위 약 0.02 V 저하, 작은 \(k_0\)는 약 0.1 V 저하; 기준 대비 손실 증가를 전자는 15% 미만, 후자는 약 두 배로 서술한다 [인쇄 p.10]. Fig. 7의 네 종점 용량이 같은 비율로 증가하는 것은 아니다(§11).

## 4. ★ 방법

### 4-1. 전지·기하·재료 입력

**가상의 전지다.** Li 금속 | 분리막 | 액체 전해질이 채워진 다공성 양극 | 집전체. 계산 좌표는 반대로 집전체에서 시작하여 \(X=L_{\rm cat}\)이 양극/분리막 계면, \(X=L_{\rm cat}+L_{\rm sep}\)이 Li 금속이다 [인쇄 p.11 식 A3·1–A6·2]. 실험 금형·롤·판·벽·분말 충전 시편은 없다. 표지 p.1의 시험기 광고는 저자 장치나 압력 조건이 아니다.

| 물성 (순서 NMC / LFP / 가상 양극) | 입력 및 처리 [인쇄 p.11 Table A·I, p.12 Appendix A] |
|---|---|
| 입자 반지름 \(r_{\rm cat}\) | 1 / 0.1 / 0.1 µm. 반지름이며 지름이 아니다. 구형 비표면적 \(a=3(1-\epsilon_{\rm cat})/r_{\rm cat}\). |
| \(c_{S,\max}\); \(c_{S,0}\) (mol/m³) | 49761 / 22806 / 20000; 22392 / 228 / 200. 실제 재료의 출발점도 서로 다르다. |
| \(D_S\) (m²/s) | \(10^{-14}\) / \(10^{-16}\) / 표에 ‘—’. 처음 둘은 구형 입자 방사 확산, 마지막은 입자 내부 \(c_S\)가 균일하다는 가정이다. |
| \(\sigma_{\rm eff}\) (S/m); \(k_0\) (mol m⁻² s⁻¹ (mol m⁻³)⁻¹·⁵) | 10 / 10 / 100; \(3\times10^{-11}\) / \(3\times10^{-11}\) / \(10^{-8}\). LFP의 두 값은 표 각주 a) **assumed**. Fig. 5–7은 가상 양극의 기본값을 바꾼 시험. |
| 평형전위 | NMC는 ref. 40 Fig. 2, LFP는 ref. 41 Fig. 2에서 취한 곡선. 가상 양극은 식 4. \(\Delta U_{\rm eq}=1\) V를 NMC111이나 NMC811에 측정한 값으로 쓰면 안 된다. |
| 공통 계면·전해질 | 전하전달계수 \(\alpha=0.5\), Li 금속 \(i_0^{\rm Li}=20\) A/m², \(\Phi^{\rm Li}=0\). 양극·분리막 기하와 염 물성은 §3-1. 온도 \(T=298\) K [인쇄 p.2 기호표]. |

### 4-2. P2D 계산 사슬

1. **전해질:** 양극·분리막에서 \(\epsilon_p\partial_t c=\nabla\cdot[(\epsilon_p/\tau_p)D_{\rm amb}\nabla c]+\nabla\cdot[(1-t_+)\mathbf i/F]\). 이온 전류식은 \(\nabla\Phi_L\)에 의한 항과 \((2t_+-1)(1+\partial\ln f_\pm/\partial\ln c)\nabla c\)를 포함하는 농도 항을 함께 쓴다 [인쇄 p.11 식 A·1–2]. 집전체에서 염 농도 구배와 이온 전류는 0, 양극/분리막에서 확산 플럭스·이온 전류 연속, Li 금속에서 \(I(1-t_+)/F\)에 따른 염 경계와 \(-I\)의 전류 경계를 준다 [인쇄 p.11 식 A3·1–A4·3].
2. **고체 전자 수송:** \(\mathbf i_S=-\sigma_{\rm eff}\nabla\Phi_S\); 집전체에서 \(-I\), 분리막에서 0. \(\nabla\cdot\mathbf i=-\nabla\cdot\mathbf i_S=-Fa j_{\rm in}\)으로 표면 반응과 연결 [인쇄 p.11–12 식 A·5–A·7]. \(\sigma_{\rm eff}\)는 입자 접촉망에서 푼 출력이 아니라 **입력**이다.
3. **삽입 반응:** 방전 양의 부호에서 \(\eta=\Phi_L-\Phi_S+U_{\rm eq}\), Butler–Volmer의 순·역 지수항 차를 사용한다. \(i_0=Fk_0 c^{1-\alpha}c_S^\alpha(c_{S,\max}-c_S)^\alpha\) [인쇄 p.2–3 식 1, p.12 식 A·8]. 몰 플럭스와 전류의 단위 혼용은 §11 참조. NMC·LFP에서는 \(\partial_t c_S=r^{-2}\partial_r(r^2D_S\partial_r c_S)\), 중심 구배 0, 표면에서 \(D_S\partial_r c_S=j_{\rm in}\) [인쇄 p.12 식 A·9–A10·2]. P2D의 \(i_0(c,c_S)\)와 다음 회로의 **상수** \(i_0\)는 다르다.
4. **구현과 대조:** “All of the simulations are implemented in COMSOL Multiphysics® 5.3a.” [인쇄 p.12] 비교 대상은 P2D ↔ 회로·분석식이다. 추가 **100회** 계산에서 3 C 고정, \(D_{\rm amb},L_{\rm cat},\epsilon_{\rm cat},\tau_{\rm cat}\)를 각각 기본값의 0.7배·1.3배, \(L_{\rm sep}\)를 2배·3배로 바꾸어 용량 보간의 감도를 보았다 [인쇄 p.7 Fig. 4d 캡션, p.8]. 실험 반복이나 격자 수렴 시험 100회가 아니다.

### 4-3. 왜 두 구역 회로인가 — 방향, 폭, 과도시간의 분리

| 회로 단계 | 모델과 해석 [인쇄 p.5–6, Fig. 3, 식 5–19] |
|---|---|
| 단순화 | 폭 \(L_R\)의 반응대를 집전체 쪽 **II**, 분리막 쪽 **I**로 나눈다. 각 구역 안에서 SOC·고상/액상 전위·반응률은 공간적으로 균일. 활물질은 \(U_{\rm eq}(\mathrm{SOC})\)를 갖는 축전 요소, 고상 확산저항은 무시. \(R_S=L_R/\sigma_{\rm eff},\ R_L=L_R/\kappa_{\rm eff}\). |
| 반응·보존 | 작은 \(\eta\)에서 선형화한 \(I_k=(FaL_R i_0/2RT)\eta_k\). 각 구역 \(R_{\rm in}=2RT/(Fa i_0 L_R)\), \(I_1+I_2=I\). \(U_{\rm eq}\)는 SOC에 선형, \(\dot U_{{\rm eq},k}=-\xi I_k\), \(\xi=2\Delta U_{\rm eq}/[F(1-\epsilon_{\rm cat})L_R(c_{S,\max}-c_{S,0})]\). |
| 과도 → 정상 | 균일한 초기 전위에서 \(U_{{\rm eq},1}-U_{{\rm eq},2}=\Delta U_{\rm ss}(1-e^{-t/t_c})\), \(\Delta U_{\rm ss}=I(R_S-R_L)/2\), \(t_c=(R_L+R_S+2R_{\rm in})/(2\xi)\). **정상이라는 것은 \(I_1=I_2\)라는 뜻**으로, 두 SOC나 두 \(U_{\rm eq}\)가 같다는 뜻이 아니다. |
| 폭의 상한 | 가용한 평형전위 차이 \(\Delta U_{\rm eq}\)로 \(\lvert\Delta U_{\rm ss}\rvert\)를 지탱할 수 있어야 한다. 여기서 식 18–19와 §3-1의 \(\lambda\)가 나온다. 분모가 두 비저항의 **차의 절댓값**이다. 초기 방향에 필요한 **부호**는 여기서 없어지므로 식 16을 따로 쓴다. |
| 두 종류의 완화 | \(\sigma_{\rm eff}\approx\kappa_{\rm eff}\)는 저항 차를 줄이는 조작. \(k_0\downarrow\Rightarrow i_0\downarrow\Rightarrow R_{\rm in}\uparrow\)는 **\(t_c\)를 늘려** 방전 중 좁은 정상 전선이 발달할 시간을 줄이는 조작. \(k_0\)는 식 19의 분자나 분모에 직접 들어가지 않는다. |
| 국소 정합 | 평탄한 \(U_{\rm eq}\)에서 균일 과전압을 얻으려면 \(\nabla\eta=\nabla\Phi_L-\nabla\Phi_S+\nabla U_{\rm eq}=0\). 균일 반응 시 고상·액상 전류가 \(I(L_{\rm cat}-X)/L_{\rm cat},IX/L_{\rm cat}\)이므로 \(\sigma_{\rm eff}(X)=\kappa_{\rm eff}(L_{\rm cat}-X)/X\) [인쇄 p.8 식 22–24]. 집전체 쪽 높고 분리막 쪽 낮은 **전자**전도도다. 양 끝의 무한대·0은 이상해의 극한이며, P2D 시험에는 1 M 기준 \(\kappa_0\epsilon_{\rm cat}^{1.5}\)를 사용했다. |

전통적 Newman–Tobias 분석은 균일 전해질 농도·상수 \(U_{\rm eq}\)에서 두 상 비저항의 **합**을 포함한 비균일성 척도와 \(\sigma_{\rm eff}/\kappa_{\rm eff}\)에 따른 좌우 대칭성을 다룬다 [인쇄 p.3 식 2–3, ref. 6]. 여기의 **차**는 “두 구역의 정상 전류를 같게 하는 데 필요한 OCV 차”에서 나온다. 한 척도를 다른 척도의 오기로 고쳐 읽으면 안 된다.

### 4-4. 가압 모델 관점에서 확인한 네 질문

| 질문 | 원문의 범위와 위치 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말하는가? | **없음.** 입자가 구라는 말은 확산 기하에 관한 것이다: “lithium diffusion in active materials is simplified as a radial diffusion in spherical particles” [인쇄 p.12]. 겹침, 독립 접촉, 큰 변형 한계에 관한 인용문으로 바꿔 쓸 수 없다. |
| (ii) 입자 소성·큰 변형의 계산 난점, 우회, 비용은? | **없음.** “For the model electrode material, Li diffusion is assumed to be very facile so that \(c_S\) is constant within each electrode particle.” [인쇄 p.12] 이는 확산의 단순화이지 소성의 우회가 아니다. 전산 시설 TACC·NERSC와 코드명은 있지만 입자 수·격자 수·벽시계 시간·메모리·소성 보정값은 제시하지 않는다 [p.11 감사, p.12]. |
| (iii) 2D/3D 및 전이? | “The effect of the average slope of the \(U_{eq}\)(SOC) curve, or \(\Delta U_{eq}\), on the reaction distribution and rate capability is examined by both pseudo-two-dimensional (P2D) porous electrode simulation … and an equivalent circuit model.” [인쇄 p.3; 인용 중 참고번호 생략] 두께 \(X\)와 구 안 \(r\)이지, 입자 형상의 2D→3D 환산이 아니다. 전이 규칙 없음. |
| (iv) 탈압 거동? | **없음.** “For galvanostatic discharging, \(I_1\) and \(I_2\) are subject to the constraint:” [인쇄 p.5 식 6 앞]. 시간은 전기화학 방전 시간이다. 압력을 제거한 뒤의 복원·잔류 공극·압흔은 다루지 않는다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.4 · NMC111/LFP의 순간 체적 반응 플럭스, 입자 평균 농도, 이상화 모식도 | 최초 반응면·누적 상태·이동 방향을 서로 대조 |
| Fig. 2 · `fig_2.png` | p.5 · OCV 기울기만 바꾼 대조, 농도 접선 폭, 고율 이용률 | 전도도 효과와 열역학 피드백을 분리하는 핵심 그림 |
| Fig. 3 · `fig_3.png` | p.6 · 전자·이온·입자 확산·표면 반응 및 두 구역 회로 | 저항 차의 부호와 계면저항의 시간 효과를 구별 |
| Fig. 4 · `fig_4.png` | p.7 · \(\lambda\)와 P2D 폭, 양 극한 이용률, 재척도·감도 시험 | 위치가 아닌 폭·용량의 검증 범위를 명시 |
| Fig. 5 · `fig_5.png` | p.9 · 전자전도도 균일 정합과 공간 구배: 두 전선·순간 전류·용량·누적 농도 | **중앙 단일 피크/양측 두 피크/완만한 내부 농도 최대**의 구별 |
| Fig. 6 · `fig_6.png` | p.10 · \(k_0\)를 낮춘 농도 단면과 방전 용량 | 폭이 늘어난 원인이 열역학인지, 느린 계면 반응인지 분리 |
| Fig. 7 · `fig_7.png` | p.10 · 네 설계의 1 C 전압·에너지 손실 대 DoD | 용량 향상을 에너지 효율 향상으로 오독하지 않는 비교 |

## 6. Post-processing ★

1. **세로축을 먼저 고른다.** Fig. 1a,d는 \(a_{\rm cat}j_{\rm in}\) (mol m⁻³ s⁻¹), Fig. 5b는 표면 반응 **전류** \(i_{\rm in}\) (A/m²), Fig. 1b,e는 \(c_S\) (mol/m³), Fig. 2b–d·5a,d·6a,b는 무차원 \(\tilde c_S\)다 [인쇄 해당 그림·p.4 정의]. 같은 색의 봉우리라도 단위·면적 기준·시간 누적 여부가 다르다. 실험이 누적 삽입량을 준다면 순간 반응률과 비교하려면 동일 시간창의 **변화량**이 필요하다.
2. **폭과 위치를 따로 낸다.** Fig. 2c의 \(W_{\rm RZ}\)는 중간 충전 상태·중간 국소 농도에서 접선을 그은 값. 급한 한 전선에서는 폭을 잘 나타내지만, Fig. 5a처럼 양쪽에서 전선이 들어오면 같은 \(\tilde c_S\)를 두 위치에서 통과한다. 이 경우 카드 제안은 두 전선 위치·피크 수를 그대로 기록하는 것. 단면 전체에 단일 역기울기를 강제하지 않는다.
3. **염이 닿는 폭과 반응 폭을 구별한다.** 고율·후막에서 집전체 근방 염이 고갈될 수 있다. \(L_{\rm PZ}\)는 염 농도가 0이 아닌 구간. 선행 해석 모델(ref. 7)의 UR·MZR 양 극한에서 \(DoD_f=\min(1,L_{\rm PZ}/L_{\rm cat})\) [인쇄 p.7–8 Table I]. 고갈 시 식 19의 참조 길이를 **UR의 \(L_{\rm PZ}\)**로 바꾸고, 대표 \(\kappa_{\rm eff}\)는 1 M에서 취한다. 이는 공간·농도 의존 전도도를 푸는 P2D와 동일한 근사가 아니다.
4. **용량 보간의 분모를 밝힌다.** \(\widetilde{DoD}_f=(DoD_f-DoD_f^{\rm MZR})/(DoD_f^{\rm UR}-DoD_f^{\rm MZR})\). \(T(\lambda)=[1+\tanh(1.963\log_{10}\lambda-0.104)]/2\), \(DoD_f=DoD_f^{\rm MZR}+T(\lambda)(DoD_f^{\rm UR}-DoD_f^{\rm MZR})\) [인쇄 p.7–8 Fig. 4c,d, 식 20–21]. 계수는 P2D에 맞춘 **전이함수 계수**이지 실험에서 찾은 보편 물성은 아니다. 두 한계 용량이 모두 1이면 이 재척도의 분모는 0 [카드 산술, 식 20 앞 정의]; 저율의 완전 이용률만으로 기전을 가를 수 없다.
5. **손실의 비교점:** 저자 정의는 반쪽전지의 이온·전자·표면반응 저항에 의한 손실의 합 [인쇄 p.10 Fig. 7b 설명]. 동일 DoD에서의 J/cm²와 각기 다른 종점까지 전달한 용량을 따로 기록한다. 판독 폭은 §3-2에 명시했고 원시 수치 시계열이나 실험 오차막대로 취급하지 않았다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 원문 위치 · 조건 |
|---|---|
| 구조·수송 입력 | 고정 \(\epsilon_{\rm cat}=0.25,\ \tau=\epsilon^{-0.5}=2\) (식 A·1–A·2 의 \(\epsilon_p/\tau_p\) — 우리 tau2 자리 · 제곱근 아님); 전해질은 1 M LiPF₆ 용액. 압력이나 입자 구조에서 산출하지 않음 [인쇄 p.11 Table A·I]. |
| 전도도 정합 대조 | \(\Delta U_{\rm eq}=0.001\) V, 200 µm; 상수 100 S/m, 상수 0.291 S/m, 식 24의 전자전도도 구배. DoD = 0.5 전류 단면 [인쇄 p.8–9 Fig. 5b]. |
| 반응 분포 출력 | 초기 우세면(식 16), \(W_{\rm RZ}\)(Fig. 2c), \(\lambda\)(식 19), 시간별 \(c_S(X)\)와 순간 전류(Fig. 1, 5). 압력별 기공이나 접촉망별 수송 분해 없음. |
| 기계 비교 | 접촉 강성·항복·Heckel·힘 사슬·탈압 복원·입자 소성장 전부 해당 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 계획의 자리 | 가져올 것 | 못 주는 것 · 나란히 놓을 때의 조건 |
|---|---|---|
| **흐름 밖: STEP4 반응분포 해석** | 같은 \(I,L,\sigma_{\rm eff},\kappa_{\rm eff}\)에서 측정 OCV와 평탄화한 대조 OCV를 각각 사용하고, SOC 창마다 초기 우세면·이동·폭을 분리해 비교하는 설계. 근거는 Fig. 1의 재료 비교보다 Fig. 2의 단일 인자 시험이다. | NMC811 저전류 실험의 원인 판정은 별도. OCV는 수송 저항의 **대체물**이 아니라 전위 균형에 더해지는 항. |
| **단계 7 · 결과 전 대조 항목** | 눌린 구조에서 얻은 유효 이온/전자 수송을 입력한다면, 이후 반응 소모가 어떻게 깊이별로 나뉘는지 확인할 때 쓸 관측량을 준다: \(X_{\rm peak}(t)\), 피크 수, \(\tilde c_S(X,t)\), 단일 전선에서의 \(W_{\rm RZ}\). \(\lambda\)는 균일화 경향의 대조 척도 [p.4–9]. | 피복·퍼콜레이션·고체/고체 계면저항을 푼 것이 아니다. 액체의 염 고갈·\(L_{\rm PZ}\)를 고체전해질 접촉 단절로 치환하지 않는다. 기공의 판정 연산자도 없다. |
| **랩 기준·모델 분업** | 랩 고정 기준은 순수 SE 기공률 10–13%, LPSCl 진밀도 1.64 g/cm³. 우리 DEM의 18배 연화 \(E_{\rm eff}=1.35\) GPa는 재배열·입계 미끄럼·미세 파괴 등을 포함시킨 유효값, Heckel \(P_y=138\) MPa. MPM의 \(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)는 별도 모델 입력이다 [우리 기준 B/E, 논문값 아님]. | 이 논문에는 나란히 놓을 압력별 값이 없다. \(\epsilon_{\rm cat}=0.25\)는 **다른 재료의 액체 충전 양극 계산 입력** [인쇄 p.11]. DEM의 접촉망 수송·퍼콜레이션·충전(Furnas dip)·힘 사슬·파괴도, MPM의 소성 형상·부피 보존 공극 채움·변형률·응력장도, 공통 기공·Heckel 계산도 하지 않는다. DEM과 MPM은 **각각 실험에만** 맞추며, 둘의 일치는 교차검증, 차이는 모델 한계의 정량이다. |
| **직접 근거 없음(묶음)** | 단계 0·1·2·3·4·5·6; 후보 D0·A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R7 | 압밀·탈압·하중분담·AM 파괴·접촉 해상도·입자별 속도장·기계 모수 보정이 없다. 두 구역 **전기 회로**는 균질화 **압밀** 후보 M0가 아니다. |

## 9. 적용 인사이트

- **시작 검정:** 첫 관측 프레임에서 바로 “OCV 때문에 집전체부터”라고 적지 않는다. 초기 SOC가 균일한지, 방전인지 충전인지, 좌표 원점이 어디인지부터 기록한다. 균일 초기 조건의 방전에서는 식 16의 부호로 예상 초기 면을 적어 두고 실제 최초 반응면과 대조한다.
- **지속 검정:** 동일 구조·전류로 \(U_{\rm eq}(\mathrm{SOC})\)만 바꾼 대조 계산을 한다. 낮은 전류 또는 가파른 OCV 구간에서 반응대가 넓어지는지 본다. 기울기를 바꾸어도 저전류 중앙 피크의 위치·폭·수명이 그대로라면, 이 논문의 피드백만으로 설명한다는 가설에 불리한 결과다.
- **중앙 최대의 판별:** 한 시점의 중앙 최대 대신 DoD별 \(X_{\rm peak}\) 궤적, 양 끝의 누적 \(c_S\), 같은 시간창의 농도 증가량을 나란히 둔다. Fig. 5b 빨강처럼 전선이 중앙을 **지나는** 경우, 파랑처럼 두 전선이 **양끝에서 접근하는** 경우, 같은 위치에 최대가 **유지되는** 경우를 구별할 수 있다.
- **설계 평가:** 피크만 낮아져도 용량과 에너지 효율은 따로 움직인다. 동일 DoD에서 전압·면적당 손실을 함께 보고, 계면 반응 지연과 전자전도도 구배를 같은 “균일화 성공” 한 줄로 합치지 않는다 [Fig. 6–7].

## 10. 인용 가능 문장

다음은 저자의 영어 문장 또는 문장 중 연속된 구절이다. 수식은 같은 기호로 조판했다. **계산 결과·저자 해석·한계의 주어를 보존**한다.

| 용도 | 원문 | 위치 |
|---|---|---|
| 출발점 | “Reaction inhomogeneity in porous electrodes is usually attributed to the kinetic limitation of mass transport within the electrolyte and/or solid electrode phase.” | p.2 초록 |
| 주장의 범위 | “the electrode reaction becomes increasingly non-uniform when the slope of the equilibrium potential curve is reduced.” | p.2 초록 |
| 기존 모델과의 차이 | “In their analysis, Newman and Tobias treated the open-circuit potential \(U_{eq}\) of electrodes in Eq. 1 as a constant.” | p.3 |
| NMC111 초기 과도 | “a large intercalation flux develops near separator at the beginning of discharge but is soon spatially uniform across the electrode before the depth of discharge (DoD) reaches 0.1” | p.3, Fig. 1a 설명 |
| LFP 이동 방향 | “an intercalation flux peak first forms on the separator side and then migrates towards the current collector as discharging proceeds.” | p.3, Fig. 1d 설명 |
| 단일 인자 대조 | “P2D simulations are performed with varied \(\Delta U_{eq}\) while all the other system properties are kept unchanged.” | p.4 |
| 지배 조건 | “the discharging process is kinetically limited by electrolyte transport.” | p.4 |
| 피드백의 부호 | “Locations with higher \(j_{in}\) see a larger decrease in \(U_{eq}\), which in turn causes \(\eta\) and \(j_{in}\) to drop more significantly than locations receiving lower \(j_{in}\).” | p.5 |
| 기울기와 시간 | “The larger is the slope of \(U_{eq}\)(SOC), the stronger is such rectifying effect and the faster the electrode can establish a uniform reaction during discharging.” | p.5 |
| 이동 전선 | “When electrode particles near the separator are fully intercalated, the reaction front will move into the porous electrode like a traveling wave.” | p.5 |
| 회로 가정 | “Its internal resistance is neglected as solid diffusion is assumed to be facile.” | p.5, 일반화한 축전 요소 |
| 선형화 | “Assuming small surface overpotential \(\eta\), we use the linearized Butler-Volmer equation” | p.5 식 5 앞 |
| 시작 방향 | “For discharge limited by electronic transport (\(\kappa_{eff}>\sigma_{eff}\)), \(\Delta U_{ss}\) is positive and the reaction will first occur near the current collector.” | p.6 식 17 뒤 |
| \(\lambda\)의 의미 | “\(\lambda\) bears the physical meaning of the maximum normalized reaction zone width.” | p.6 식 19 뒤 |
| 대표 전해질 전도도 | “we use the electrolyte conductivity at \(c=1\) M for \(\kappa_{eff}\) although concentration-dependent \(\kappa_{eff}\) is used in simulations.” | p.7 Fig. 4a 설명 |
| 검증의 종류 | “we performed 100 additional simulations by varying different cell parameters” | p.8 식 20 뒤 |
| 회로 한계 | “the model oversimplifies the situation by dividing the reaction zone into only two blocks and neglecting the non-uniformity within each block.” | p.8 Fig. 5b 설명 |
| 정합 설계 | “There exists an optimal ratio of \(\sigma_{eff}\) and \(\kappa_{eff}\) around 1.” | p.8 |
| 공정 제안의 성격 | “Electrodes with graded electronic conductivity may be prepared via layer-by-layer deposition processes.” | p.9; 이 논문 자체의 제조 실험이 아님 |
| 계면 속도와 과도기 | “Eq. 17 shows that \(t_c\) can be increased by reducing \(i_0\).” | p.9 |
| 너무 느린 반응의 대가 | “having a too small \(k_0\) will lead to inferior discharge capacity because the induced large surface overpotential diminishes the capacity utilization before the cut-off potential is reached.” | p.10 |
| 효율을 포함한 저자 판단 | “Therefore, tailoring the electronic conductivity of the solid electrode phase is a more attractive strategy to enhance the discharge performance of thick electrodes.” | p.10 |
| 계산 구현 | “All of the simulations are implemented in COMSOL Multiphysics® 5.3a.” | p.12 |

## 11. 주의/한계

**모델 한계.** 식 19에서 \(\sigma_{\rm eff}=\kappa_{\rm eff}\)이면 분모가 0이지만, 이는 **두 구역 평균 사이**에 필요한 평형전위 보상이 사라지는 극한이다. 구역 *내부* 전류가 균일하다는 증명은 아니다. 실제 연속체 P2D는 정합에서도 두 전선을 낸다 [p.8–9 Fig. 5a,b]. 회로에는 농도에 따른 \(\kappa_{\rm eff}\) 변화가 없고 고상 확산이 충분히 빠르며, 선형 OCV와 작은 과전압 근사를 쓴다 [p.5–7]. 여러 평탄부가 있는 재료는 각 평탄부의 전위 변화에 대해 따로 분석하라는 것이 저자의 제안이다 [p.6–7]. 보간함수의 ‘universal’은 이 전해질 수송 제한 모형의 감도 시험에 근거하며, 실험 일반법칙이 아니다.

**원문 내부 불일치·판독 주의**

| 위치 | 대조 및 이 카드의 처리 |
|---|---|
| p.4 식 4와 바로 아래 기울기 정의 | 본문은 \(\Delta U_{\rm eq}\equiv dU_{\rm eq}/df_{\rm Li}\vert_{0.5}\)로 적지만 Fig. 2a 범례는 양의 값이고 기울기는 음이다. [카드 산술] \(dU/df=-(\Delta U_{\rm eq}/4)[1/f+1/(1-f)]\), \(f=0.5\)에서 **\(-\Delta U_{\rm eq}\)**. 식 19에는 양의 기울기 **크기**, 또는 SOC에 대한 양의 기울기를 사용한다. |
| p.3 서론 ↔ p.6 식 19 · p.10 결론 | 서론은 \(\lambda=2\Delta U_{eq}\lvert I L_{eq}(\kappa_{\rm eff}^{-1}-\sigma_{\rm eff}^{-1})\rvert^{-1}\) 로 길이를 \(L_{eq}\) 라 인쇄하지만, 식 19 와 결론은 양극 두께 \(L_{\rm cat}\) 를 쓴다 [인쇄 p.3 · p.6 · p.10 · [메인 세션 대조 2026-11-30]]. 이 카드는 식 19 의 \(L_{\rm cat}\) 로 읽는다 (§3). |
| p.2 기호표·식 1 ↔ p.11–12 Appendix A | \(j_{\rm in}\)은 mol m⁻² s⁻¹, \(i_0\)는 A/m²인데 식 1에는 \(j_{\rm in}=i_0[\cdots]\)로 인쇄. 식 A·7의 \(Faj_{\rm in}\), Fig. 1의 몰 플럭스, Fig. 5b의 전류를 구별해야 한다. [카드 산술] 몰 플럭스 × \(F\) = 면전류(단일 Li⁺). 또한 저항 기호표는 Ω m⁻², 실제 \(R_S=L_R/\sigma_{\rm eff}\) 등은 \({\rm m}/({\rm S/m})=\Omega\,{\rm m}^2\)인 **면적 정규화 저항**이다. |
| p.3–4 Fig. 1 패널 | 캡션은 평균 농도를 “(b) and (d)”라고 적지만 실제 세로축 \(c_S\)는 **b,e**, 플럭스는 a,d이다. p.3의 LFP 이상화 참조도 Fig. 1e로 적혔으나 그림은 **f**이다. |
| p.9–10 Fig. 6 | 캡션 첫 문장은 “at 1 C”, 같은 캡션의 (a,b)는 “during 0.5 C discharging”, (c)는 1/2/3 C. 또 비교·매개변수 출처로 지목한 Fig. 3b는 **두 구역 회로도**이지 농도 단면이 아니다. (a,b)의 속도에는 패널별 표기를 달고 모순을 남긴다. |
| p.10 Fig. 7a ↔ 본문 “30% more capacity” | 낮은 균일 전도도와 구배 전도도를 함께 묶은 본문 요약이다. [카드 산술 · Fig. 7a 판독] 축 하단 종점 기준으로 정합은 \(0.99/0.75-1\approx32\%\), 구배는 \(0.87/0.75-1\approx16\%\) (각 DoD ±0.01, 상대 증가 약 ±3%p). **두 설계 각각 30%**라고 인용하지 않는다. |
| p.8 재척도 설명 ↔ p.7 Fig. 4c,d | 본문은 “always varies between 0 and 1”이라 쓰지만 [판독 §3-2] 일부 기호 중심은 0 아래·1 위에 있다. 해석 모델의 두 용량을 기준으로 **P2D 결과**를 정규화했으므로 피팅 곡선의 범위와 개별 점의 범위를 구별한다. |

## 12. 참고문헌 — 우리가 더 볼 것

아래 서지는 **이 논문 p.12 References 글 층 표기**를 따랐다. 제공된 자료에 p.12 참고문헌의 별도 쪽 그림은 없어 권·쪽을 영상으로 이중 확인하지 못했다. → 메인 세션: p.12 쪽 렌더로 아래 네 항목의 권·쪽·해를 대조 — 같음 [메인 세션 대조 2026-11-30]. 제목·DOI를 추정해 채우지 않았다.

- **6.** J. S. Newman and C. W. Tobias, J. Electrochem. Soc., 109, 1183 (1962). — 상수 OCV에서 전류 분포와 대칭성을 가르는 기준. 이 논문의 식 2–3과 식 19의 비교 원문.
- **7.** F. Wang and M. Tang, Cell Reports Physical Science (2020). — **서지 일부만.** 염 침투 깊이와 UR/MZR의 용량 한계를 준 앞 논문. 이 JES 논문의 다른 표기가 아니다.
- **20.** J. W. Palko, A. Hemmatifar, and J. G. Santiago, J. Power Sources, 397, 252 (2018). — EDLC에서 공간 가변 전자저항으로 전해질 고갈을 고르게 하는 유사 설계. 배터리 실증과는 구분.
- **24.** Y. Y. Zhang et al., Angew Chem Int Edit, 56, 14847 (2017). — TiO₂(B)/RGO 층 배치의 실험 선례. 집전체 쪽 고전도층이 유리했다는 p.9의 2차 서술을 대조할 원문.

## 13. [미확인] 목록

- [미확인] NMC811의 SOC별 OCV 기울기·저전류 깊이별 반응 실측·집전체 시작 후 고정된 중앙 최대의 재현. 이 논문의 NMC 입력은 NMC111이다.
- [미확인] P2D 요소 수·격자 간격·시간 스텝·허용오차·격자 수렴·개별 계산 비용·원시 단면 수치표. 계산 코드와 시설명만으로 정밀도를 추정할 수 없다.
- [미확인] 모든 그림에 공통인 수치 방전 종료 판정. Fig. 7a의 그려진 하단 전위와 전체 계산의 컷오프 명세는 같다고 단정하지 않는다. Fig. 6a,b의 상충하는 C-rate에 대한 정오표 없음.
- [미확인] 가압 장치·금형 지름·충전 높이·롤 지름·벽 시편 재료·누른 채 또는 뺀 뒤의 기공률·진밀도·접촉 하중·잔류 변형. 이 연구의 실험·계산 대상이 아니다.
- [미확인] ref. 7의 제목·권·논문 번호·DOI. 이 논문의 참고문헌에 적힌 것 이상으로 보완하지 않았다.

## 🔗 관련 카드

- [`kim2026_operando_neutron_thick_nmc811_interior_hotspot`](kim2026_operando_neutron_thick_nmc811_interior_hotspot.md) — N-125의 출처 꼬리 b33 · L224 · L280. **후보 기전**은 직접 근거가 있으나, 저전류 NMC811의 집전체 시작·지속 중앙 최대가 본 논문의 결과라는 근거는 없다. 해당 줄 원문 미제공으로 2차 인용 오류 확정은 보류.
- 중복·동년 문헌: [F]의 메인 세션 기록은 DOI 검색 0건, 120543은 Kim 카드의 인용, 기존 `wang2020`은 Br-rich argyrodite 주제라고 한다. ref. 7은 같은 두 저자의 별도 논문이다. 어떤 경우도 파일명만으로 제1저자 동일인이나 정본 카드 유무를 확정하지 않는다. **정본 확인 못 함 (API)**. → 메인 세션: 정본 papers/에 이 논문 중복 카드 없음 (파일 목록 · DOI 10.1149/1945-7111/abb383 · 제목 검색 — 인용 카드 kim2026 [23] 만 · 다른 `wang2020*` 둘은 다른 논문) [메인 세션 대조 2026-11-30].
- [`adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model`](adam2026_operando_neutron_radiography_thick_ssb_cathode_transport_model.md) — 같은 Kim 관측 (중앙 우선 고갈) 을 τ 가중 거리로 설명하는 다른 후보 기전 (Kim 카드의 참고 [26]) — 이 논문의 OCV 기울기 · λ 설명과 나란히 놓을 자리 [메인 세션 연결 2026-11-30].
- [`ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode`](ji2025_operando_neutron_imaging_gradient_catholyte_high_loading_cathode.md) — 두꺼운 고체 양극에서 막 쪽부터 반응하는 operando 관측 + catholyte 경사 설계 — 이 논문 §9 의 구배 설계 제안과 대조할 실측 [메인 세션 연결 2026-11-30].
- [`stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity`](stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity.md) — 두꺼운 NMC111–LPSCl 양극의 깊이별 리튬화 기울기 실측 + tortuosity factor — \(\kappa_{\rm eff}\) 를 실측 τ 로 채울 때의 짝 [메인 세션 연결 2026-11-30].

<!-- 끝 보고
slug wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode · 카드 약 240줄 · 크롭 첨부로 본 7 / 안 본 1 · 손·재크롭 없음
INDEX_DEM 절 제안: 흐름 밖 — STEP4 반응분포·단계 7 수송 후처리 (OCV 기울기와 이동 전선)
서지: 후보 표 DOI 누락 → 10.1149/1945-7111/abb383; PDF 정보 Author Fan Wang 단독 → 논문 첫 쪽 Fan Wang and Ming Tang; 120543은 논문 번호
핵심: 모델 ΔUeq 0.001→1 V, DoDf 상대 증가 2 C 74%·5 C 103% (p.4); 1 M 정합 κeff 0.291 S/m에서도 두 피크 (Fig. 5)
카드 문제: 식 4 부호·식 1/저항 단위·Fig. 1/6 패널·조건·Fig. 7 용량 요약·재척도 범위; Kim 두 줄 전문 없어 오인용 확정 불가
남은 [미확인]: 저전류 NMC811 직접 검증·수치 격자/종료 조건·ref. 7 완전 서지
못 한 것: 정본 확인 못 함 (API); 파일·명령·인덱스·비교 문서·커밋·push 작업 없음
comparison_vs_ours_DEM: 압밀 절대값 비교 없음; 단계 7 뒤 초기 면/피크 이동/OCV 구간별 폭만 결과 전 대조 항목
남의 카드에 넣을 🔗 관련 카드: [Wang & Tang 2020](wang2020_thermodynamic_origin_reaction_nonuniformity_porous_electrode.md) — OCV는 반응 폭의 후보 기전, NMC811 저전류 내부 최대의 직접 재현은 아님
의도 대조: 일부 (OCV 피드백은 채움, 관측 조합 직접 재현은 없음)
-->
