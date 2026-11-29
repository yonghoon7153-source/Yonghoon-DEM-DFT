<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `abdullah1999_bulk_density_flowability_indicators`
본 카드(꼴): [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed. 대상은 DEM 계산이 아니라 분체 충전 실험이다.
쪽 표기: p. = PDF 쪽. 인쇄 쪽 = 150 + PDF 쪽(p.1 = 151, p.15 = 165). 본문 15쪽, SI 없음.
값 표지: [인쇄] = 본문·표·캡션·그림 안의 글자로 적힌 값. [판독] = 첨부 크롭에서 눈금 사이의 점 중심 또는 곡선을 보간한 근삿값(눈금·오차는 해당 표에 병기; 실험의 표준편차가 아님). [카드 산술] = 출처 값으로 식을 적어 계산. [카드 판정] = 원문 관측과 구별한 활용 판단. [미확인] = 받은 원문에 해당 정보가 없거나 해당 조판을 확인할 수 없음.
첨부로 본 크롭(18): fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png, fig_9.png, fig_10.png, fig_11.png, fig_12.png, fig_13.png, fig_14.png, fig_15.png, fig_16.png, fig_17.png, fig_18.png.
안 본 크롭(5): tab_1.png, tab_2.png, tab_3.png, tab_4.png, tab_5.png. Table 1–2는 p.3–4의 표 글·쪽 그림, Table 3–5는 p.10의 표 글에서 읽었다. 참고문헌은 p.15의 글 층 기준(해당 쪽 그림에 의한 별도 조판 대조는 못 함).
손 크롭·다시 자른 것 없음(크롭은 실행기 몫). -->

# Hausner 비의 분모는 분산시킨 가루를 중력으로 가라앉힌 층의 벌크 밀도다 — 같은 응집성 FRF 혼합물도 컵과 탭 장치를 바꾸면 판정 경계를 넘고, 탭 밀도가 최대인 조성은 처음 가장 조밀하게 부어진 조성과 다르다 — Abdullah · Powder Technology · 1999

> slug `abdullah1999_bulk_density_flowability_indicators` · DOI `[미확인]` · type `실험 · 3D 분체층의 자유 침강 충전 및 탭 충전 · Hosokawa/Copley 비교 · 이원 입도 충전식과 대조` · PDF `6352dfa6-116._The_use_of_bulk_density_measurements_as_flowability_indicators.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: The use of bulk density measurements as flowability indicators
> **저자 · 소속**: E.C. Abdullah\*, D. Geldart — Department of Chemical Engineering, University of Bradford, Bradford, West Yorkshire BD7 1DP, UK. \*교신 각주: Department of Chemical Engineering, University of Malaya, 50603 Kuala Lumpur, Malaysia. *Powder Technology* **102** (1999) 151–165. 첫 쪽 식별자는 PII `S0032-5910(98)00208-3`; DOI [미확인].
> **이웃 카드 (링크만)**: [`geldart2006_powder_flowability_angle_of_repose_tester`](geldart2006_powder_flowability_angle_of_repose_tester.md)
> **절대값 전이**: 안 된다 — 다공성 촉매와 비다공성 난연 충전재를 공기 중에서 붓고 두드린 값이다. 옮길 것은 두 층의 제조법·밀도 분모·조성 축을 함께 보고하는 방법이지, 황화물의 압력별 기공률이나 접촉 물성이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**믹서 D3에서 HR을 인용할 때는 “무슨 가루인가”뿐 아니라 “어떻게 만든 두 층의 밀도를 나눴는가”를 적어야 한다.** FRF 40이 80 wt%인 같은 가루에서, 같은 규격 컵으로 만든 시작 밀도는 거의 같지만 탭 장치만 바꾸면 HR이 **1.78 → 1.33**이 된다([인쇄] p.10 Table 3, 방법 1·3, 180탭).

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| HR의 정확한 분모는? | \(HR=\rho_{BT}/\rho_{BA}\). \(\rho_{BA}\)는 분산된 분말이 중력으로 느슨하게 가라앉은 **층**의 질량/부피. 가스를 계속 흘리는 유동층의 순간 밀도도, 입자 한 알의 겉보기 밀도도 아니다. | [인쇄] p.1–2 §1, p.4 §4.1, Fig. 3 |
| 무엇이 응집성 판정을 바꾸나? | FRF 40 80 wt%에서 \(\rho_{BA}/\rho_{BT}\)를 **두 밀도의 순서쌍**으로 쓰면 Hosokawa는 (751.6, 1338.0), 같은 방식으로 채운 컵을 Copley에서 두드리면 (747.7, 991.3) kg/m³. 작은 낙하거리에서 구조가 덜 무너진다. | [인쇄] p.5 §4.2, p.8 §5.3, p.10 Table 3. 힘에 대한 설명은 저자 해석 |
| 단계 4 출발 침대에는 어느 쪽을 견주나? | 탭 **전**의 \(\rho_{BA}\)와 \(\epsilon_A=1-\rho_{BA}/\rho_p\). 같은 가루에서 얻은 탭 **후**의 \(\rho_{BT},\epsilon_T\)는 별도 상태다. 다공성 입자의 \(\rho_p\)는 입자 내부 기공을 포함한 외곽부피 기준이어야 층의 **입자 사이** 기공을 센다. | [인쇄] p.11–12 Fig. 13–14·§5.6, p.14 식 (A5)–(A6) |
| 미분이 많을수록 조밀한가? | 탭 후 최대는 순수 미분이 아니라 FRF 40 **20–40 wt%**, FCC 미분 **약 38 wt%**. 반면 FRF의 탭 전 밀도는 미분이 많아질수록 대체로 낮아진다. | [인쇄] p.13–14 §5.8·결론; [판독] p.12 Fig. 15–16, §3-5 |

⛔ **HR은 응집력의 단위 있는 측정치도, 정적 전단강도도, 믹서 혼합속도도 아니다.** 탭 수는 압력이 아니다. 이 논문에는 가압 중·탈압 후 시편, 복합 양극, DEM 또는 MPM 계산이 없다.

## 0-1. ★ 고른 의도 대조

후보 표 N-116의 의도: “믹서 D3 (· 단계 4 출발 침대 밀도 대조 겸) — 벌크 밀도 (HR) 지표의 원전 · geldart2006 의 HR 분모 ‘통기 밀도’ 와 grey1969 의 ‘겉보기 밀도’ 차이를 가를 자리.”

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 믹서 D3의 벌크 밀도·HR 지표 원전 | **채움 — 직접 측정 연구라는 뜻에서** | 진동 체로 분산·침강시킨 100 cm³ 컵과 탭 후 같은 규격 컵의 질량으로 밀도를 정한다. Hosokawa 기본 조건은 180탭/6분, 시료당 5회, ambient conditions([인쇄] p.4 §4.1). HR 명명의 최초 논문이라는 뜻은 아니다. 저자는 실험의 선행을 Hausner [5], 명명을 Grey and Beddow [2]에 돌린다(p.1–2). |
| 단계 4 출발 침대 밀도 대조 | **일부** | 시작 상태의 정의와 느슨한 충전 대 탭 충전의 대조는 있다. 예: 굵은 FCC의 탭 전·후 763·853 kg/m³, 굵은 FRF 5는 1201·1480 kg/m³([인쇄] p.3–4 Table 1–2). 자체 무게로 침강한 상태와 두드린 뒤의 상태다. LPSCl 출발 밀도·가압값은 없다. |
| ‘통기 밀도’와 ‘겉보기 밀도’ 구분 | **이 논문 안의 정의는 채움, 다른 원전 간의 동일성은 일부** | p.1의 *aerated bulk density*는 느슨한 층의 벌크 밀도이며, 같은 문단은 *low apparent bulk density*라고도 쓴다. 반면 p.12의 *envelope (or apparent) density of the particles*는 한 입자의 외곽 밀도다. **apparent라는 낱말만으로 분모를 고를 수 없다.** Grey 원문의 apparent가 어떤 충전법인지까지 이 논문이 실측·대조한 것은 아니다. |
| 가리킨 카드의 2차 인용 대조 | **정의 방향 일치, 줄별 대조 미완** | 제공된 출처 꼬리 `b32 · geldart2006_powder_flowability_angle_of_repose_tester · L49 · L195`와 ‘통기 밀도’라는 설명은 p.1의 HR 정의와 양립한다. 두 줄의 전문·Grey 원문은 미제공. 이 논문의 ref [2] 표기는 **1968**, 후보 설명의 식별명은 `grey1969`다. 동일 판본·연도 오류 여부는 단정하지 않는다. → 메인 세션: 그 카드 L49 (선행 연구로 이 논문 인용) · L195 (참고문헌 표) 전문 확인 = 오인용 없음 · 정본 `grey1969_hausner_ratio_metal_powders` 의 서지 = *Powder Technol.* 2 (1968/69) · 접수 1969-01-28 이라 1968 과 1969 는 같은 권이다 [메인 세션 대조 2026-11-30]. |

## 1. 한 줄 요약

구형에 가까운 다공성 FCC와 각진 비다공성 FRF에서 미분 비율을 바꿔 보니, 느슨한 층과 탭 층의 **밀도비**는 평균 입도가 작을수록 컸지만, **밀도 자체**는 어느 방식으로 채우고 어느 정도로 두드렸는지에 따라 달랐다. 두 밀도를 보존해야 비의 의미를 복원할 수 있다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| E.C. Abdullah, D. Geldart | *Powder Technology* 102 (1999) 151–165 | [미확인]; PII `S0032-5910(98)00208-3` [인쇄 p.1] | 다공성 Fluid Cracking Catalyst(FCC); 비다공성 Al(OH)₃ Fire Retardant Filler(FRF) [인쇄 p.3 §3] | 실제 분체층의 3D 벌크 실험, 문헌 조사, 이원 충전 근사 및 압력강하에 의한 입자밀도 추정. 입자 시뮬레이션 아님 |
 
[인쇄 p.1] Received 31 March 1998; accepted 28 August 1998. Keywords: Bulk density; Flowability; Critical size range. 호수는 첫 쪽에 없다. queue의 자동 추출 `Title: PII: …`는 서명이 아니다. 후보 표의 저자·제목·권·쪽·연도는 첫 쪽과 일치한다.

## 3. 핵심 수치

### 3-1. 분모를 정하는 실험과 네 끝성분

[인쇄 p.3–4 Table 1–2] \(d_{sv}\)는 Sauter 지름(µm), 밀도는 kg/m³. BA = aerated bulk, BT = tapped bulk. 표의 HR은 원문 보고값이다.

| 성분 | \(d_{sv}\) | BA | BT | HR | 안식각 | 입자밀도에 대한 원문 정보 |
|---|---:|---:|---:|---:|---:|---|
| FCC 미분 | 6.96 | 448 | 797 | 1.78 | 43.9° | 미분 gas-flow 값 없음 |
| FCC 조분 | 78.85 | 763 | 853 | 1.12 | 27.3° | gas-flow \(\rho_p=1242\) |
| FRF 40 **미분** | 6.6 | 654 | 1217 | 1.86 | 54.4° | He absolute 2447; gas-flow 값 없음 |
| FRF 5 **조분** | 63.1 | 1201 | 1480 | 1.23 | 29.1° | He absolute 2425; gas-flow 2449 |

Table 1–2 각주 [인쇄]: 안식각 **40° 초과**를 cohesive로 본다. 안식각과 HR은 서로 다른 관측량이다. 예컨대 FCC 미분은 BA가 낮고 탭을 주면 크게 치밀해진다. 이것을 “다공성 입자 자체의 밀도가 탭으로 증가했다”로 읽으면 안 된다.

[인쇄 p.2 §2] 저자가 Geldart et al. [13]에서 가져온 구분은 **HR < 1.25: A**, **1.25–1.4: 전이 AC**, **> 1.4: C**. 따라서 1.4 아래를 전부 자유 유동 A로 부르는 것도 틀린다. “It must be stressed that Hausner ratio reflects the friction conditions in a moving mass of powder rather than in a static situation [2].”

### 3-2. 평균 입도 축 — 느슨한 층의 평탄화, 탭 층의 최대, HR의 감소는 서로 다른 특징이다

아래 [판독]은 각 크롭의 선형 축에서 인접한 두 주눈금 사이로 점 중심을 보간했다. ±는 판독 폭이며, 각 행 전체에 적용한다. 인쇄된 끝성분과 극값은 판독으로 대체하지 않았다.

| 그림 · 눈금 | FRF 계열 | FCC 계열 |
|---|---|---|
| Fig. 5, p.6, BA 대 \(d_{sv}\); 주눈금 10 µm·200 kg/m³, [판독] ±1 µm·±12 kg/m³ | 시작 654, 끝 1201 [인쇄 Table 2]. [판독] 약 (14, 1000) → (23, 1125) → (34, 1160); 이후 1200 부근으로 완만해진다. | 시작 448, 끝 763 [인쇄 Table 1]. [판독] 약 (16, 675) → (26, 725) → (52, 790), 조분 끝에서는 조금 내려온다. |
| Fig. 6, p.6, BT 대 \(d_{sv}\); 10 µm·200 kg/m³, [판독] ±1 µm·±15 kg/m³ | 1217에서 시작하여 약 (14, 1620)까지 급상승 [판독]. 정상은 약 1650 kg/m³ [인쇄 p.11 §5.5], 23 µm 부근; 이후 약 (34, 1590) [판독], 끝 1480 [인쇄 Table 2]. | 797에서 시작하여 약 (10, 940) [판독], 15 µm 부근에서 약 1040 [인쇄 p.11·13 §5.5·5.9], 이어 약 (26, 1005), (52, 910) [판독], 끝 853 [인쇄 Table 1]. |
| Fig. 7, p.7, 180탭 HR; 10 µm·0.1, [판독] ±1 µm·±0.015 | 1.86 → 약 (23 µm, 1.47), (34 µm, 1.37), (44 µm, 1.30) → 1.23. 끝성분 [인쇄 Table 2], 중간점 [판독]. | 1.78 → 약 (16 µm, 1.54), (26 µm, 1.39), (39 µm, 1.24), (52 µm, 1.17) → 1.12. 끝성분 [인쇄 Table 1], 중간점 [판독]. |

- [인쇄 Fig. 7, p.7, 그림 안 화살표] FRF: \(HR=2.65d_{sv}^{-0.19}\), \(R^2=1.00\); FCC: \(HR=2.77d_{sv}^{-0.21}\), \(R^2=0.99\). 지름 수치는 **µm**로 넣은 경험식이다. 시험한 두 조성 계열에 한한다.
- [인쇄 p.6 §5.1] 약 **25 µm** 이상에서 BA의 추가 증가는 작다. [인쇄 p.13 §5.7] HR에는 뚜렷한 단일 임계점이 없다. HR 전이띠에 대응한다고 저자가 읽은 범위는 **FCC 25–42 µm, FRF 30–54 µm**. BA 평탄화 시작, BT 최대, HR 전이띠를 하나의 ‘임계 지름’으로 합치지 않는다.
- **관측:** FRF의 BA·BT 절대값은 FCC보다 높지만, 두 계열의 HR은 모두 입도가 커지면서 낮아진다. **저자 해석:** 작은 입자에서는 van der Waals 힘이 침강 중의 느슨한 구조를 지탱하고 입도가 커지면 그 영향이 상대적으로 작아진다(p.6). 부착력 자체를 재지는 않았다. 미분 배합을 바꾸어 \(d_{sv}\)를 바꿨으므로 입도 효과와 조성 효과를 독립적으로 분리한 실험도 아니다.

### 3-3. 같은 가루를 다른 방법으로 재면 분자와 분모가 각각 얼마나 달라지는가

[인쇄 p.10 Table 3] 각 칸은 **BA, 180탭 BT (kg/m³); HR**. M1 = Hosokawa 컵·Hosokawa 탭, M2 = 눈금 실린더·Copley 탭, M3 = Hosokawa 컵·Copley 탭. FRF 40은 첨가 미분 등급의 질량분율이다.

| FRF 40 | M1 | M2 | M3 |
|---|---|---|---|
| 70 wt% | 808.1, 1401.4; **1.73** | 734.9, 1006.7; **1.37** | 800.4, 1034.3; **1.29** |
| 80 wt% | 751.6, 1338.0; **1.78** | 673.6, 910.3; **1.35** | 747.7, 991.3; **1.33** |
| 90 wt% | 691.9, 1268.1; **1.83** | 602.7, 861.0; **1.43** | 696.1, 949.0; **1.36** |

**가장 식별력 있는 짝은 M1 대 M3**다. 충전법과 컵을 유지하고 탭 장치를 바꿨다. 80 wt%에서 [카드 산술 · Table 3] BA 차이는 \(751.6/747.7-1=0.52\%\), BT 차이는 \(1338.0/991.3-1=35.0\%\)다. **M2 대 M3**는 같은 탭 장치지만 용기·벽·충전 단면·부피 판독·보충분의 이력이 달라서 강도만의 비교가 아니다. p.8 본문이 M2·M3를 모두 HR < 1.4라고 한 문장에는 Table 3의 **1.43**이라는 예외가 있다.

### 3-4. 탭 수를 늘린 실험 — ‘표준 횟수’는 ‘무한 탭 한계’가 아니다

[인쇄 p.7 §5.2] M1에서 180 → 1150탭으로 늘리면 BT 증가는 FRF 40 70·80·90 wt% 순으로 **6.0·5.8·7.3%**. 저자들은 적은 증가량을 들어 180탭을 비교용으로 쓰되, 1150탭에서도 M1의 일정한 밀도를 확인하지 못했다고 보고한다.

| 그림 · 판독 기준 | 계열별 특징점 |
|---|---|
| Fig. 8, p.7, M1; 주눈금 200탭·50 kg/m³. [판독] \(n\) ±15탭, BT ±5 kg/m³ | 180탭의 표 값은 §3-3. 약 550탭 → 1150탭의 점은 70% ≈1460 → 1485, 80% ≈1393 → 1416, 90% ≈1320 → 1362. 세 계열 다 말단까지 완만한 증가. [인쇄 그림 안] \(\rho_{BT}=a\ln n+b\)의 \((a,b,R^2)\)는 순서대로 (46.3, 1160.6, 0.99), (45.8, 1099.6, 0.98), (51.9, 993.8, 0.99). |
| Fig. 9, p.8, HR; 주눈금 0.5 µm·0.1. [판독] ±0.05 µm·±0.01 HR | 왼쪽부터 \(d_{sv}\approx7.25,8.0,9.0\) µm, 즉 90·80·70% 순. **1150탭** M1 ≈1.96·1.89·1.84, M2 ≈1.96·1.86·1.79, M3 ≈1.64·1.60·1.56. M1 **180탭** 별표는 약 1.85·1.79·1.74(Table 3의 인쇄값은 1.83·1.78·1.73). M2가 M1에 가까워 보이는 것은 **HR**에서다. BT가 같아진 것이 아니다. |
| Fig. 10, p.8, 70%; 주눈금 200탭·100 kg/m³. [판독] ±20탭·±10 kg/m³ | 시작과 180탭의 인쇄값은 Table 3. 약 400탭에서 M1 ≈1435, M2·M3 ≈1190–1200. 1150탭에서 M1·M2·M3 ≈1485·1315·1260. 초기에 높은 M3를 M2가 추월한다. |
| Fig. 11, p.9, 80%; 같은 눈금·오차 | 약 550탭에서 M1 ≈1395, M2·M3 ≈1170. 1150탭에서 ≈1415·1250·1195. M1은 처음부터 가장 높고, 말단에서 M2가 M3보다 높다. 시작·180탭은 Table 3. |
| Fig. 12, p.9, 90%; 같은 눈금·오차 | 약 550–600탭에서 M2·M3 ≈1110–1125, M1 ≈1320. 1150탭에서 ≈1360·1185·1140. 시작·180탭은 Table 3. 캡션의 반대쪽 성분 표기에 주의(§11). |

[인쇄 p.8–9 §5.3] 저자의 M2/M3 교차 횟수는 70·80·90% 순으로 **400·580·600탭**. 저자가 ‘일정’하다고 본 횟수는 M2 **640·740·760**, M3 **560·540·520**. 판정 허용폭은 [미확인]. 세 조성 모두 Copley **1150**탭의 BT가 Hosokawa **180**탭의 BT보다 낮다. M1–M3 밀도 차이는 180탭에서 약 **35%**, 1150탭에서 약 **19%**라는 것이 저자의 요약이다. 긴 시간의 비슷한 HR, 같은 탭 수, 겉보기 포화 중 어느 것도 동일한 충전 상태를 보증하지 않는다.

### 3-5. 기공률·조성 축 — 가장 조밀하게 탭된 층과 가장 잘 흐르는 가루는 다르다

| 그림 · 판독 기준 | BA 또는 \(\epsilon_A\) | BT 또는 \(\epsilon_T\) |
|---|---|---|
| Fig. 13, p.11, FRF; 10 µm·0.1, [판독] ±1 µm·±0.01 | 미분 끝 ≈0.73 → 23 µm에서 ≈0.54 → 조분 끝 ≈0.50 | ≈0.50 → **최소 0.32, 약 23 µm** [인쇄 p.13 §5.9] → 조분 끝 ≈0.39 |
| Fig. 14, p.11, FCC; 같은 눈금·오차 | ≈0.68 → 15 µm에서 ≈0.53 → 52 µm에서 ≈0.45 → 조분 끝 ≈0.46 | ≈0.44 → **최소 0.27, 약 15 µm** [인쇄 p.13 §5.9] → 52 µm에서 ≈0.36 → 조분 끝 ≈0.40 |
| Fig. 15, p.12, FRF; 20 wt%·200 kg/m³, [판독] ±2 wt%·±12 kg/m³ | 0%의 1201 → 20% ≈1125 → 40% ≈1000 → 100%의 654. 양 끝 [인쇄 Table 2]. | 1480 → 약 1650 → 1217. 넓은 최대 **20–40 wt%** [인쇄 p.11·13–14]; 40% 점도 ≈1620, 60% 점은 ≈1480 [판독]. |
| Fig. 16, p.12, FCC; 20 wt%·100 kg/m³, [판독] ±2 wt%·±8 kg/m³ | 0%의 763 → 약 5%에서 ≈790 → 40%에서 ≈675 → 100%의 448. 양 끝 [인쇄 Table 1]. 미분을 조금 넣은 구간의 BA는 단조 감소하지 않는다. | 853 → 20%에서 ≈1000 → 40% 점 부근의 정상 → 60%에서 ≈980 → 797. 저자가 보고한 정상은 **약 38%·1040 kg/m³** [인쇄 p.11·13]; 38%를 개별 제조 조성으로 기록하지 않는다. |

**입자밀도를 어디에 썼는가.** [인쇄 p.11–12 §5.5–5.6] 층의 입자 사이 기공률에는 \(\epsilon=1-\rho_B/\rho_p\). Fig. 14의 FCC에는 공급받은 원분말의 gas-flow 외곽 밀도 **1418 kg/m³**를 썼다. 한편 충전 모델 식 (3)에서 FCC 미분 밀도는 직접 못 재어 **조분 1242 kg/m³와 같다고 가정**했다. FRF의 기공률에는 He pycnometer 밀도를 썼다. 다공성 FCC에 비다공성 FRF의 밀도 측정법을 그대로 적용하지 않았다.

**이원 충전식.** [인쇄 p.11 식 (3)] \(PD_{\max}=f_c\rho_c+(1-f_c)f_f\rho_f\). 조분이 자기 탭 상태의 골격을 유지하고 그 빈 공간에 미분이 자기 탭 상태의 충전분율로 들어간다는 가정이다. \(f_c,f_f\)는 각 성분만 있을 때의 충전분율이지 배합 wt%가 아니다.

| 재료 | [인쇄] 식 (3)의 입력·예측과 관측(p.11–13) | 무엇이 검증됐나 |
|---|---|---|
| FRF | \(f_c=0.61,f_f=0.50\); 계산 **1956** 대 실험 **1650 kg/m³**, 계산이 **18.5%** 높음. 조/미 Sauter 지름비 **9.6:1**. | 각진 미분이 조분 사이로 구르기 어렵다는 것이 저자의 설명. 구름 운동 추적은 없음. |
| FCC | \(f_c=0.60,f_f=0.56\); 계산 **1023** 대 실험 **1040 kg/m³**. 지름비 **11.3:1**. | 수치가 가까운 것은 관측이나, 분율과 밀도에 서로 다른 FCC 밀도 기준이 들어간다(§11). 구형성 하나만의 검증은 아니다. |

**Fig. 17–18은 이 논문의 새 측정점이 아니다.**
- Fig. 17(p.13, after German [25]): 가로축은 **조분 %**. 양 끝의 \(f_S,f_L\), 조분이 많은 쪽의 \(X^*,f^*\), 양 끝을 직접 잇는 혼합 직선이 구별된다. [판독] 양 끝 0·100% 사이의 전체 폭으로 보간하면 도식의 \(X^*\)는 약 **75±5% large**; 세로축 수치 눈금 없음. 왼쪽 미분 골격 → 중간의 공극 채움 → 오른쪽 조분 골격의 다섯 단면은 개념도다. 이 위치를 FCC나 FRF의 실험 최적값으로 쓰지 않는다.
- Fig. 18(p.13, after Furnas [22]): [인쇄] 각 단독 분말 충전분율 0.5를 가정, 가로축 **percent large powder**, 세로축 **porosity, %**. 모든 계열은 조분 0·100%에서 50% 기공으로 만나고 중간에서 최소가 된다. [판독] 주눈금 조분 20%p·기공 10%p 사이 보간, 최소 위치 ±4%p·기공 ±1%p: 지름비 **2** ≈(55,47), **2.5** ≈(59,44), **3.3** ≈(62,41), **5** ≈(64,37), **10** ≈(65,33), **20** ≈(66,31), **50** ≈(66,27), **∞** ≈(67,25). 저자는 약 10:1에서 문헌 예측 미분 **35%**와 FCC의 **약 38%**를 비교한다([인쇄] p.13 §5.8). Fig. 15–16은 **미분** 축이므로 Fig. 18과 좌우 방향이 반대다.

### 3-6. 미분이 바닥으로 빠졌는가 — 첨가 등급과 회수 체분율을 구분

[인쇄 p.10 §5.4, Table 4–5] 마지막 탭 층을 상·중·하로 나누어 각각 약 30 g을 취했다. 첨가 조성은 **FRF 40 등급의 wt%**, 회수한 fines는 **체를 통과한 질량%**다. §5.4의 체는 **45 µm** [인쇄 p.10].

| 첨가 FRF 40 | 상: 통과/합계 (g), % | 중 | 하 |
|---|---|---|---|
| 2 wt% | 6.11/30.75, 19.9 | 6.08/31.40, 19.4 | 5.97/31.35, 19.0 |
| 20 wt% | 11.85/36.63, 32.4 | 11.46/35.64, 32.2 | 10.78/34.51, 31.2 |

[카드 산술 · Table 4–5] 회수 시료 전체의 체 통과율은 \(18.16/93.50=19.4\%\), \(34.09/106.78=31.9\%\). 이를 조제 때 넣은 FRF 40의 회수율로 해석할 수 없다. **관측:** 어느 조성도 하층에서 체 통과분이 농축되지 않았다. **저자 해석:** 미분이 큰 입자를 피복하고 붙어 있어 탭으로 떨어지지 않았을 수 있다. 층별 측정만으로 부착을 직접 관찰하거나 국소적 이동까지 배제한 것은 아니다. **FCC에는 이 층별 체분석을 하지 않았다**(p.10).

## 4. ★ 방법

### 4-1. 재료와 조성

- [인쇄 p.3 §3.1, Fig. 1] 원 FCC \(d_{sv}=43.5\) µm. 목표 분획 경계 45 µm, 분급 장치는 Hosokawa Micron의 Tumbler Screening Machine ATS 600, bouncing balls와 **61 µm 체**. 최초 분리 미분은 HR **1.16**, 안식각 **29.2°**로 충분히 응집성이 아니었다. FCC **30 kg**을 분쇄해 \(d_{sv}\) 약 7 µm의 응집성 끝성분을 얻었다. 즉 단순히 체를 통과한 미분만의 실험이 아니다.
- [인쇄 p.3 §3.2, Fig. 2] 비다공성 백색 결정성 Al(OH)₃, 또는 Al₂O₃·3H₂O. FRF 5가 조분, FRF 40이 미분. Malvern Autosizer 2600C 건식법으로 Sauter 지름을 측정했다. Fig. 1의 둥근 외곽과 Fig. 2의 모서리 있는 외곽은 정성 비교이며, 사진에 구형도 수치나 대표성 통계는 없다.
- [인쇄 p.3 §3] 각 재료 안에서 조분에 미분을 섞었다. 열거한 미분 wt%는 **1, 2, 5, 10, 20, 40, 50, 60, 70, 80, 90, 100**; 단독 조분도 Table 1–2·Fig. 15–16에 있다. FCC와 FRF를 서로 섞은 것이 아니다. 입도분포를 가진 두 성분이지 두 지름의 단분산 구 집합이 아니다.

### 4-2. 충전·탭·계량 사슬

| 방법 | 용기·운동·시료 이력 | 실제 읽는 양 · 중요한 조건 |
|---|---|---|
| M1: Hosokawa PT-D | [인쇄 p.4–5 §4.1–4.2, p.9 §5.3, Fig. 3] 진동 체 → 진동 슈트 → 고정 슈트 → 미리 무게를 잰 **100 cm³ 강철 컵, 내경 5 cm**. 체 개구·진폭을 맞춰 컵이 차는 데 **적어도 30 s**. 컵 가장자리 위의 가루를 누르지 않고 밀어낸다. 연장통과 여분 분말을 올려 **25 mm** 낙하거리로 탭. 기본 **180탭/6 min**. | BA·BT 모두 정해진 컵 부피의 **내용물 질량**으로 정한다. 탭 중 표면이 컵 가장자리 아래로 내려가지 않게 하고 연장통을 제거하여 다시 평탄화·칭량한다. 연속 탭 시험은 측정 뒤 분말을 보충하므로 나중에 들어온 입자는 탭 이력이 짧다. |
| M2: Copley 실린더 | [인쇄 p.4–5 §4.2, p.9 §5.3, Fig. 4] 내경 **3.5 cm 유리 눈금 실린더**, 그림 눈금 상단 **250 ml**. 제조사 지정 BA 충전법이 없어 Hosokawa 체로 **약 100 ml**를 채운다. 바닥 고무 슬리브, 캠·축·받침, **60 W**, 출력 **250 rpm**, 승강 **3 mm**(도면 **3 ± 0.1 mm**). | **일정 질량**의 층이 차지하는 눈금 부피를 탭 전후에 읽는다. 저울에 옮길 필요가 없고 모든 분말이 같은 탭 수를 받는다. 표면이 수평이 아니면 BA·BT 모두 눈금 오차가 난다. ‘Copley filling’이라는 그림 범례가 전용 표준 충전법을 뜻하지 않는다. |
| M3: Hosokawa 충전·Copley 탭 | [인쇄 p.5 §4.2, p.9–10 §5.3] M1의 **100 cm³ 컵·연장통·평탄화·칭량**, M2의 **3 mm** 탭 장치. 다음 측정 구간 전에 다시 보충. | 실린더 눈금을 읽지 않아도 약한 탭에서 BT가 낮다. 눈금 오차와 탭 강도 효과를 구분하는 대조군이다. M2에 대한 말단 밀도 역전의 후보 원인은 용기 단면 차이, 유리/강철 벽 마찰 차이, 보충분의 짧은 이력. 이 셋을 독립 측정하지 않았다. |

[인쇄 p.4] “These experiments were carried out at ambient conditions.” “Five runs were conducted on each sample for aerated density and tapped density.” 각 시료의 BA·BT 평균과 독립 HR 추정이 있다고 설명한다. 개별 반복값·표준편차, 정확한 온습도, 압축 금형·롤·하중 제어는 없다. 정용적 컵을 원통으로 보면 [카드 산술 · p.4,9] 유효 높이는 \(100/[\pi(5/2)^2]\simeq5.09\) cm이나, 이는 **명목 부피와 내경에서 계산한 값**이지 직접 보고된 층높이가 아니다.

### 4-3. 계산과 검증의 범위

[인쇄 p.2 §2] 탭 수 \(n\)에 대한 **선행연구** Yu and Hall [7]의 Heckel형 \(\rho_n=\rho_\infty-(\rho_\infty-\rho_{BA})e^{-n/T}\)와 단순화한 Kawakita형 \(\rho_n=\rho_{BA}/[1-nb(\rho_\infty-\rho_{BA})/\{(1+nb)\rho_\infty\}]\)을 식 (1)–(2)로 소개한다. 여기서 독립변수는 압력 \(P\)가 아니다. 본 실험의 Fig. 8은 \(\ln n\) 회귀이며, 식 (1)의 \(T\)나 Heckel 항복압을 얻지 않았다.

[인쇄 p.14–15 Appendix A] gas-flow법은 별도의 고정층 실험이다. 먼저 유동화해 섞은 뒤 저절로 가라앉힌 층의 높이 \(L_A\), 이후 탭한 층의 \(L_T\)를 구한다. 적어도 **네 겉보기 가스 속도**에서 \(\Delta p\)를 재어 각 \(\Delta p\)–\(U\) 기울기 \(S_A,S_T\)를 구한다. 이 부록의 침대 제조법을 Fig. 3의 **체 낙하 컵** 제조법과 구별한다.
- 식 (A1)–(A3): Ergun의 점성항 \(\Delta p/L=K\mu U(1-\epsilon)^2/(d_{sv}^2\epsilon^3)\). 식 (A4)–(A6): \(L_A/L_T=\rho_{BT}/\rho_{BA}\), \(1-\epsilon_{A,T}=\rho_{BA,BT}/\rho_p\).
- 식 (A8)–(A9): \(y=(S_A/S_T)(\rho_{BT}/\rho_{BA})\), \(\rho_p=(\rho_{BT}-y^{1/3}\rho_{BA})/(1-y^{1/3})\). [카드 산술 · (A2)–(A6)] 기울기 비를 정리하면 \(y=[(\rho_p-\rho_{BT})/(\rho_p-\rho_{BA})]^3\). 인쇄된 (A7)은 대괄호에 지수가 없다 [인쇄 p.15] — (A2)–(A6)과 (A9)의 \(y^{1/3}\)이 함께 성립하려면 그 괄호가 세제곱이어야 한다(§11).
- 필요한 것은 **고정층 전체에 걸린 가스 압력강하**다. 프레스에서 고체에 가한 압력이 아니다. 채널이 생기는 응집성 FCC 미분에는 이 방법을 쓸 수 없었다. 실측 기울기·원시 \(\Delta p,U,L\) 표는 [미확인].

### 4-4. 이 묶음의 네 질문

| 질문 | 원문이 실제로 말한 것 · 범위 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계 문장 | **없음. DEM을 쓰지 않았다.** p.2의 “without introducing long-range order or deformation”은 *random dense packing* 정의의 일부이지 DEM의 유효 상대밀도 범위가 아니다. |
| (ii) 입자 소성·큰 변형이 어려운 이유, 우회·비용 | **없음.** p.1은 “the particles rearrange and thus tapping results in improved packing conditions”라고 설명한다. 계산은 조분 골격 공극을 미분이 채우는 식 (3)뿐이다. 접촉 법칙·입자별 격자·맞춘 접촉계수·입자 수·해석 시간은 해당하지 않는다. |
| (iii) 2D/3D와 전이 | 측정은 실제 3D 컵·실린더에서 했다. p.13 Fig. 17 캡션은 “Two-dimensional structures are shown for five possible compositions”라고 명시한다. 도식 단면이지 2D 계산의 3D 검증이 아니다. 전이 규칙 없음. |
| (iv) 탈압 거동 | **없음.** p.4에서 탭 종료 후 “the extension piece was removed”라고 한 것은 계량용 연장통을 떼었다는 뜻이다. 가압판 분리, 잔류 압흔, 탄성 회복을 재지 않았다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.3 FCC 입자의 둥근 외곽·여러 입자의 군집 | 구형에 가까운 재료라는 정성 근거; 형상계수 추출용 아님 |
| Fig. 2 · `fig_2.png` | p.3 FRF의 각지고 불규칙한 외곽 | Fig. 1과 충전 차이를 해석하는 근거; 마찰계수 측정 아님 |
| Fig. 3 · `fig_3.png` | p.4 (a) 체–슈트–정용적 컵, (b) 연장통·탭 장치 | HR 분모·분자 제조법 복원 |
| Fig. 4 · `fig_4.png` | p.5 눈금 실린더·고무 슬리브·캠의 승강 거리 | 일정 질량의 부피 판독과 일정 부피의 칭량 구별 |
| Fig. 5 · `fig_5.png` | p.6 BA 대 Sauter 지름 | 탭 전 밀도의 완만한 평탄화 |
| Fig. 6 · `fig_6.png` | p.6 BT 대 Sauter 지름 | 재료별 정상 뒤 하락; Fig. 5와 구분 |
| Fig. 7 · `fig_7.png` | p.7 180탭 HR의 두 경험식과 AC 경계 | 단일 임계지름 대신 전이 범위 |
| Fig. 8 · `fig_8.png` | p.7 M1, 세 조성의 BT 대 탭 수 | 표준 탭 수와 점근 밀도를 구분 |
| Fig. 9 · `fig_9.png` | p.8 세 방법 1150탭 HR 및 M1 180탭 HR | 다른 BA가 분자의 차이를 가리는 사례 |
| Fig. 10 · `fig_10.png` | p.8 70% FRF 40의 M1–M3 밀도 궤적 | M2/M3의 초기 순서와 말단 순서 역전 |
| Fig. 11 · `fig_11.png` | p.9 80% FRF 40의 세 궤적 | 같은 충전법에서 탭 장치만 바꾼 짝 |
| Fig. 12 · `fig_12.png` | p.9 90% FRF 40의 세 궤적 | M2의 낮은 시작 밀도·캡션 조성 점검 |
| Fig. 13 · `fig_13.png` | p.11 FRF의 \(\epsilon_A,\epsilon_T\) | 느슨한 층의 평탄화와 탭 층 최소 분리 |
| Fig. 14 · `fig_14.png` | p.11 FCC의 \(\epsilon_A,\epsilon_T\) | 다공성 입자 외곽 밀도 분모 명시 |
| Fig. 15 · `fig_15.png` | p.12 FRF 40 wt%에 따른 BA·BT | 넓은 최적 조성 구간과 느슨한 시작층 |
| Fig. 16 · `fig_16.png` | p.12 FCC 미분 wt%에 따른 BA·BT | 소량 미분의 BA 최대와 BT 최대가 다름 |
| Fig. 17 · `fig_17.png` | p.13 German의 조분 조성–충전 개념도 | 직선 혼합칙과 공극 채움 구분; 2D는 설명도 |
| Fig. 18 · `fig_18.png` | p.13 Furnas 지름비 계열의 기공 최소 | 조분 축·미분 축 뒤집힘 방지; 관측과 이론 구분 |

## 6. Post-processing ★

1. **층의 제조법을 밀도 기호에 붙인다.** M1/M3에서는 \(\rho_B=(m_{\rm filled}-m_{\rm cup})/V_{\rm cup}\), M2에서는 \(\rho_B=m/V_{\rm read}\). 두 상태에서 같은 물리량을 쓰되 같은 실험 오차가 생기지 않는다([인쇄 근거] p.4–5). M2는 일정 질량이므로 [카드 산술] \(HR=V_A/V_T\); 보충하는 M1·M3에 이 단축식을 쓰지 않는다.
2. **비를 만들기 전에 양쪽을 보존한다.** 예: [카드 산술 · Table 3] 80% M1 \(1338.0/751.6\simeq1.78\), M3 \(991.3/747.7\simeq1.33\). HR 자체는 [인쇄]. 다섯 반복 각각의 비를 평균하는 것과 두 평균 밀도의 비는 일반적으로 다르다. 보고표의 반올림값으로 개별 반복을 복원할 수 없다.
3. **기공 연산자를 명시한다.** 층 부피 = 입자의 외곽부피 합 + 입자 사이 빈 공간. \(\epsilon_{A,T}=1-\rho_{B(A,T)}/\rho_p\) [인쇄 p.12·14]. [카드 산술 · Table 1, §5.6] FCC 조분의 BA 763을 Fig. 14 기준으로 바꾸면 \(1-763/1418=0.462\), 조분 자체 gas-flow 밀도로 바꾸면 \(1-763/1242=0.386\). **동일한 실측 BA도 분모 선택으로 7.6%p 차이**가 난다. 둘은 같은 그림값이 아니다.
4. **배합·체분석·이상충전의 분율을 별도 열로 둔다.** 첨가 등급 wt%, 회수층의 체 통과 wt%, \(f_c,f_f\) 고체 체적분율, Fig. 18 가로축 조분 %를 섞지 않는다. Fig. 15–16의 BT 최대와 Fig. 13–14의 \(\epsilon_T\) 최소는 같은 상태에서 밀도와 기공을 다르게 표현한 것이지 독립 검증 두 건이 아니다.
5. **불확실성을 나눈다.** 이 카드의 그림 오차는 눈금 판독 폭이다. 원문에 반복 간 산포, 임계점의 신뢰구간, 표면 기울기에 따른 실린더 부피 오차량은 없다. \(R^2\)는 경험식 적합도이며 장치의 정확도나 물리적 임계점의 증거가 아니다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 조건 · 원문 위치 |
|---|---|
| 느슨한 시작층 | FCC 미분/조분 BA 448/763, FRF 40/5 BA 654/1201 kg/m³ [인쇄 p.3–4 Table 1–2]; 분산 후 중력 침강, 누르는 판 없음 |
| 충전 이력 민감도 | FRF 40 80 wt%, M1/M3 BA 751.6/747.7, BT 1338.0/991.3 kg/m³, HR 1.78/1.33 [인쇄 p.10 Table 3]; 같은 규격 컵, 180탭, 다른 탭 장치 |
| 입자 사이 기공 최소 | FCC 0.27 @ 약 15 µm, FRF 0.32 @ 약 23 µm [인쇄 p.13 §5.9]; 탭 후, 각각 FCC 원분말 gas-flow·비다공성 FRF He 밀도 기준 |
| 입도 이원 충전 | \(PD_{\max}\) 예측/관측 FRF 1956/1650, FCC 1023/1040 kg/m³ [인쇄 p.11 식 (3)·§5.5]; FCC 가정 밀도 주의 |
| 수직 퍼콜레이션 대조 | FRF 두 배합에서 탭 후 하층의 체 통과분 농축 없음 [인쇄 p.10 Table 4–5]; 입자 궤적·피복률·접촉망 미측정 |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**비교 기준은 고정한다.** 우리 랩 기준은 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**다. 문헌의 FCC 최소 0.27·FRF 최소 0.32는 다른 재료의 **탭 층**이므로 이 기준의 합격·불합격 자료가 아니다. 우리 DEM의 **18배 연화, \(E_{\rm eff}=1.35\) GPa**는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 묶은 유효값이지 물성이 아니다. DEM Heckel \(P_y=138\) MPa 및 MPM \(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)에 대응하는 측정값은 이 논문에 없다(우리 값의 출처: 지시 [B]·[E]).

| 이름 | 바로 쓸 수 있는 것 | 넘지 말아야 할 선 |
|---|---|---|
| **흐름 밖: 믹서 D3** | HR 옆에 BA·BT·용기·충전법·낙하거리·탭 수를 붙인다. p.10 Table 3의 M1/M3는 같은 가루와 비슷한 BA에서 **분자만 크게 달라지는** 대조다. | HR을 믹서 속도, 부착력, 혼합 균일도 또는 전단셀 강도로 치환하지 않는다. |
| **단계 0** | 입자 사이 기공인지 입자 내부까지 포함하는지, 밀도 분모가 어느 시료에서 나온 값인지 먼저 기록한다. p.11–12에서 FCC 1242와 1418은 **용도가 다르다**. | 영상의 연결 기공 판정이나 voxel 해상도 시험은 없다. |
| **단계 4** | 처음 부은 층은 탭 전 BA·침대 부피로 자체 실험과 비교한다. Fig. 3(a)의 비압착 평탄화는 시작 상태를 문서화하는 예다. | 이 논문은 순수 SE를 누르지 않았다. 탭 밀도를 압축 전 목표값이나 항복 맞춤값으로 지정하지 않는다. |
| **후보 D0 · 결과 전 대조 항목** | DEM의 **재배열·퍼콜레이션·Furnas형 기공 최소**에 해당하는 외부 실험 패턴: 단독 양 끝과 중간 조성의 탭 밀도, 층별 체분율을 따로 비교할 수 있다(Fig. 13–16, Table 4–5). | 실제 접촉망 수송·힘 사슬·파괴는 측정하지 않았다. 실험 가루의 구형성만으로 DEM의 구 접촉을 검증한 것도 아니다. |
| **단계 5** | 간접: 이원 입도 때문에 생긴 **가압 전** 충전 차이를 가압 중 형상변형으로 잘못 돌리지 않도록, 시작 조성과 침대 상태를 보존할 근거. | 경·연 이종재료 혼합, AM 하중 몫, 가압 중 재밍 없음. |
| **후보 M0** | 명칭 혼동 방지: p.2 식 (1)의 Heckel은 **탭 횟수에 대한 밀도**를 소개한 것이다. | 압력–기공 곡선도, \(P_y\)도, 연속체 캡 소성 계산도 아니다. |
| **단계 1·2·3·6·7; 후보 A′-0·A·A′·B·C·C′; U0–U6; R1–R7** | **직접 근거 없음.** | 메모리·접촉 구현·수렴·응력장·입자 소성 형상·누른 뒤 수송·판 분리·파괴를 다루지 않는다. |

**분업 판정:** 이 논문이 가진 쪽은 DEM이 다룰 **충전·재배열의 결과를 본 실험**이다. MPM이 다룰 입자 소성 형상 변화·부피 보존 소성 유동·변형률장 측정은 없다. 두 모델의 공통 대조량인 기공도 여기서는 **부은 층과 탭한 층**에만 있다. DEM과 MPM은 각각 자체 실험에만 맞춘다. 양 모델의 일치는 교차검증, 차이는 모델 한계의 정량화이며, 이 논문의 HR로 두 모델을 서로 맞추지 않는다.

## 9. 적용 인사이트

1. **믹서 D3 기록 양식:** `시료·미분 wt% | 충전법·용기 | BA | 탭 장치·거리·횟수 | BT | HR`. HR 하나만 남기면 Fig. 9의 M2처럼 낮은 분모 때문에 높은 BT를 얻은 것처럼 보일 수 있다.
2. **출발 침대 대조:** 탭하지 않은 실험과 탭한 실험의 라벨을 분리한다. 특히 “겉보기 밀도”를 받으면 **분자 질량과 분모 부피가 층 전체 것인지 입자 외곽 것인지**부터 묻는다. 전자는 HR 분모 후보, 후자는 층 기공 계산의 분모 후보다.
3. **이원 입도 설계:** 순수 양 끝과 중간 조성을 함께 보고, BA 최대·BT 최대·HR 최저를 서로 다른 질문으로 둔다. FCC의 BA 최대는 소량 미분 쪽, BT 최대는 미분 약 38% 쪽이다(Fig. 16). 최대 탭 밀도를 목표로 잡았다는 이유로 유동성까지 최적이라고 쓰지 않는다.
4. **분리 여부의 반증 시험:** 하층에 미분이 모였다는 기전을 제시하려면 상·중·하 시료에서 같은 체 기준으로 확인한다. ‘첨가 미분 등급’과 ‘체 통과분’을 구분하고 그 차이를 추적한다(Table 4–5). 수직 농도차가 없다는 결과는 피복 기전의 직접 증명보다 약하다.

## 10. 인용 가능 문장

다음은 원문 영어다. **정의·방법**, **결과**, **저자 해석·한계**를 구별해 인용한다.

| 용도 | 원문 · PDF 쪽 |
|---|---|
| 벌크 밀도의 비고유성 | “Therefore there is no unique value for a given powder.” (p.1) |
| 분모 제조 상태 | “The aerated bulk density (random loose packing) of a powder is determined by allowing the dispersed powder to settle in a container under the influence of gravity.” (p.1) |
| 정착 후의 뜻 | “However, most workers interpret it as the bulk density after the powder has been aerated and allowed to settle gently, which means the most loosely packed bulk density.” (p.1) |
| HR 정의·명명 귀속 | “The ratio of the tapped bulk density to aerated bulk density is called the Hausner ratio, a term coined by Grey and Beddow [2], which is a useful measure of cohesion.” (p.1) |
| 탭 상태 정의 | “The tapped bulk density (random dense packing) is obtained by tapping the container holding the aerated sample.” (p.1) |
| 충전 | “The aerated bulk density is measured by pouring powder through a vibrating sieve into a cup.” (p.4) |
| 충전 시간 | “The combination of vibration amplitude together with sieve aperture size should be such that the time taken for the powder to fill the 100 cm³ cup is not less than 30 s.” (p.4) |
| 평탄화 | “The excess powder is scraped from the top of the cup using a ruler, without disturbing or compacting the loosely settled powder.” (p.4) |
| 기본 탭 수 | “However, for this work a standardised number of 180 taps over a period of 6 min, was used in all cases.” (p.4; 추가 탭 실험은 §5.2–5.3) |
| 반복의 뜻 | “This leads to five independent estimates for the Hausner ratio for each sample.” (p.4) |
| 실린더 판독 한계 | “The tapped density is obtained by reading the volume of the powder from the scale, but this is difficult since the powder surface is seldom horizontal.” (p.5) |
| BA 평탄화 | “However, beyond the size of about 25 µm, further increase in particle size shows no significant increase in the aerated densities for both powder mixtures.” (p.6) |
| 탭 이력 | “It should be emphasised that in the process of increasing to higher numbers of taps the same powder in the container is used but with the more powder added.” (p.7) |
| 장치 비교 결과 | “In both Methods 2 and 3, after 1150 taps the tapped densities are still smaller than those of the 180 taps of Hosokawa tester for all the three mixtures.” (p.8) |
| 강도에 대한 저자 해석 | “This is almost certainly because of the smaller dropping distance of the Copley volumeter.” (p.8) |
| 충전법을 맞춘 비교 | “Methods 1 and 3 differ only in the manner in which the powder is tapped.” (p.8) |
| 교차 관측 | “At low numbers of taps Method 3 registered higher tapped densities for all the three powder mixtures, however at higher number of taps Method 2 would pack the mixtures in a denser state.” (p.9) |
| 피복은 저자 해석 | “It is believed that the fine particles in these mixtures coated the larger particles, and the repeated tapping simply could not dislodge the fine particles from the larger particles.” (p.10) |
| FCC 층별 시험의 부재 | “However, no test was carried out on the FCC mixtures, as there were only limited amounts of fines and coarse components of FCC available, and at the time this test was performed most of the two components of FCC powders were used up for fluidisation tests.” (p.10) |
| apparent의 다른 대상 | “In order to calculate bed voidages, it is essential to know the envelope (or apparent) density of the particles.” (p.12) |
| 임계점 한계 | “However, from the data of FRF and FCC mixtures as shown in Fig. 7, a critical size for either mixture cannot be categorically determined.” (p.13) |
| 가스법 한계 | “As this method depends greatly on measuring the pressure drop across a fixed bed, it is not suitable for cohesive powders in which channelling is likely to occur.” (p.14) |

## 11. 주의/한계

**원문 내부 불일치 또는 기준 차이 — 결론에 영향을 주는 순서.**

1. **분류의 실제 예외.** p.8 §5.3 “the Hausner ratios for all the three mixtures are less than 1.4 as measured by Methods 2 and 3” ↔ [인쇄 p.10 Table 3] M2·90%는 **1.43**. [카드 산술] \(861.0/602.7=1.429\). Copley가 M1보다 낮은 HR을 준다는 관측은 유지되지만, M2가 시험한 세 조성을 **모두** 경계 아래로 내렸다는 결론은 성립하지 않는다.
2. **어느 방법의 시작 밀도를 비교했나.** p.9는 M3의 BA가 M2보다 **10.0·11.6·14.8%** 높다고 쓴다. [카드 산술 · Table 3] M3/M2로 \(100(\rho_{BA,3}/\rho_{BA,2}-1)\)을 계산하면 **8.9·11.0·15.5%**. 반면 M1/M2는 **10.0·11.6·14.8%**로 본문 수치와 맞는다. M1·M3의 시작 밀도는 비슷하지만 같은 측정값은 아니다.
3. **Fig. 12 조성.** [인쇄 p.9 캡션] “90% FRF 40/0% FRF 5”는 합계 90%. [카드 산술 · §3·§5.2·Table 3] 이원 혼합에서 \(100-90=10\%\)이므로 본문 계열명 **90% FRF 40**을 식별자로 쓰고, 나머지 **10% FRF 5**는 질량수지상 해석으로만 둔다.
4. **FCC 식 (3)의 밀도 기준 혼용.** [카드 산술 · Table 1, p.11–12] \(853/1418=0.602,\ 797/1418=0.562\)가 저자의 \(f_c=0.60,f_f=0.56\)에 대응한다. 그런데 식 (3)은 \([0.60+0.40(0.56)]\times1242=1023.4\) kg/m³로 계산한다. 같은 둥근 분율에 Fig. 14의 기준 1418을 쓰면 **1168.4** kg/m³다. 후자는 ‘수정 정답’이 아니라 **분모 민감도**다. 미분의 실제 \(\rho_p\)가 없으므로 1023 대 1040의 근접을 구형 입자 모델의 정밀 검증으로 삼지 않는다.
5. **탭 밀도 정상 위치.** p.6 §5.1은 두 재료 모두 “beyond a mean particle size of about 15 µm” 뒤 완만한 감소로 묶는다. Fig. 6, 13–14 및 p.13 §5.9의 재료별 값은 FCC 약 **15 µm**, FRF 약 **23 µm**이다. Fig. 16의 FCC **38%**도 저자의 정상 추정이지 시험 목록의 38 wt% 점이 아니다.
6. **추가 탭에 따른 HR 증가의 반올림.** p.7의 BT 증가는 **6.0·5.8·7.3%**, HR 설명은 세 조성에 대해 “only about 5.8%”로 요약한다. [카드 산술] 같은 BA를 유지하면 \(HR_{1150}/HR_{180}=\rho_{BT,1150}/\rho_{BT,180}\)다. 한 숫자를 세 조성의 정확한 증가율로 전재하지 않는다. Fig. 9의 180탭 점도 Table 3과 소폭 차이가 있어 표와 그림 판독을 분리했다.
7. **관측과 설명의 거리.** Table 4–5는 탭 후 FRF 두 조성에 대한 층별 체분율이다. FCC의 같은 시험은 없고, 부착·피복·van der Waals 힘·벽 마찰을 각각 측정하지 않았다. FRF와 FCC는 형상뿐 아니라 다공성·밀도·지름비도 다르다. FCC의 **절대 BT가 더 크다**는 결론도 틀린다. 저자가 말한 더 좋은 충전은 주로 **더 작은 기공률**이다.
8. **‘정확하다’의 범위.** 정용적 컵은 비수평 표면의 눈금 판독을 없앤다는 구체적 장점이 있다. 절대 오차의 독립 표준이나 장치 간 교정 성적까지 제시한 것은 아니다. Copley의 부적합 판정은 이 실험의 충전법·탭 조건에서 응집성 분말을 HR로 분류하는 데 관한 것이다.
9. **부록 식 (A7)의 지수.** [인쇄 p.15] (A7)은 \(S_A/S_T=(\rho_{BA}/\rho_{BT})[(\rho_p-\rho_{BT})/(\rho_p-\rho_{BA})]\)로 대괄호에 지수 없이 인쇄돼 있다. [카드 산술 · (A2)–(A6)] Ergun 점성항의 \((1-\epsilon)^2/\epsilon^3\)에서 기울기 비는 \((\rho_{BA}/\rho_{BT})[\cdots]^3\)이 되고, (A8)–(A9)의 \(y^{1/3}\)도 이 세제곱을 전제한다. 입자밀도 계산식은 (A9)를 따른다.

## 12. 참고문헌 — 우리가 더 볼 것

서지는 원문 p.15 목록에 있는 범위만 옮겼다. 아래 학술지 항목에는 원제와 DOI가 적혀 있지 않다(서지 일부만).

| 원문 목록 표기 | 직접 볼 이유 |
|---|---|
| [2] R.O. Grey, J.K. Beddow, Powder Technology 2 (1968) 323–326. | HR 명명 및 *apparent* 분모의 실제 제조법. 연도·용어를 이 원문으로 확인할 대상. |
| [5] H.H. Hausner, International Journal of Powder Metallurgy 3 (4) (1967) 7–13. | 이 논문이 돌린 HR 선행 실험; 형상·표면 조건과 벌크 밀도비. |
| [7] A.B. Yu, J.S. Hall, Powder Technology 78 (1994) 247–256. | 깔때기 충전·수동 탭과 식 (1)–(2)의 독립변수. |
| [13] D. Geldart, N. Harnby, A.C. Wong, Powder Technology 37 (1984) 25–37. | A/AC/C 분류 경계의 원 측정 조건. |
| [14] S. Rastogi, S.V. Dhodapkar, F. Cabrejos, M. Weintraub, G.E. Klinzing, W.C. Yang, Powder Technology 74 (1993) 47–59. | 미분의 장시간 탭 비포화, HR과 다른 유동성 지표의 비교. |
| [22] C.C. Furnas, Industrial and Engineering Chemistry 23 (9) (1931) 1052–1058. | 지름비에 따른 이상 충전의 기공 최소, Fig. 18의 출처. |
| [25] R.M. German, Advances in Powder Metallurgy 3 (1992) 1–15. | Fig. 17 균질 이원 입도 충전과 조분 조성축의 출처. |

## 13. [미확인] 목록

- DOI, 권 안의 호수; PII는 확인되지만 DOI로 변환해 확정하지 않았다.
- FCC 미분의 직접 외곽 밀도, 각 FCC 조성별 외곽 밀도; Table 4–5에 대응하는 FCC의 상·중·하 체분율.
- HR용 충전 체의 시료별 개구·진폭, 슈트 출구–컵 표면 낙하높이, 실측 충전 높이, 정확한 온습도·분말 수분, M1 탭 충격력·시간 파형, 보충 질량. 캠 출력 회전수만으로 입자에 가한 응력은 정해지지 않는다.
- 각 반복의 원자료·오차막대, 포화 판정 허용폭, 층별 체분율 산포, 부착력·벽 마찰계수, 사진의 배율·대표성.
- Grey와 Beddow 자신의 *apparent* 측정 절차, 가리킨 카드 L49·L195 전문. 해당 원전과 이 논문이 같은 분모를 **같은 실험법으로** 얻었다는 증거 없음. → 메인 세션: L49·L195 전문 확인 (🔗 절) · Grey 쪽 절차는 정본 grey1969 카드 L29 (눈금 실린더 · 벤치에 두드림 · 150 회 탭) 로 이 논문 M1 (Hosokawa 컵 · 25 mm 낙하 · 180 탭) 과 다르다 — 남는 미확인 = 두 분모의 수치 동등성 [메인 세션 대조 2026-11-30].
- 고압 금형·롤·압축 시편·탈압 후 높이·압력별 기공·항복값·소성 형상 및 DEM/MPM 해석 비용은 이 연구의 측정·계산 대상이 아니다.

## 🔗 관련 카드

- [`geldart2006_powder_flowability_angle_of_repose_tester`](geldart2006_powder_flowability_angle_of_repose_tester.md) — 후보 표의 연결(L49·L195). 이 논문의 p.1·4 Fig. 3이 ‘통기 밀도’를 **가라앉은 층의 벌크 밀도**로 해석할 직접 근거다. Grey 쪽 분모와의 동등성은 별도 확인. 후속 카드의 오인용은 제공된 정보만으로 확정하지 않았다. → 메인 세션: 그 카드 L49 (선행 연구로 이 논문 인용) · L76 (HR = 탭 벌크 밀도 ÷ 통기 벌크 밀도, Grey & Beddow 1969) 은 이 원문 p.1 정의와 맞아 오인용 없음 · L195 '카드 없음' 은 이 카드가 생기기 전 기록 [메인 세션 대조 2026-11-30].
- [`grey1969_hausner_ratio_metal_powders`](grey1969_hausner_ratio_metal_powders.md) — 이 논문 ref [2]: HR 명명 원전 (p.1 · 목록 표기 1968 = 그 카드 *Powder Technol.* 2 (1968/69) 같은 권). 그 카드 L29 의 측정 = 눈금 실린더 · 벤치에 두드림 · 150 회 탭 — 이 논문 M1 (Hosokawa 100 cm³ 컵 · 체 충전 · 25 mm 낙하 · 180 탭, p.4–5) 과 다른 절차라 HR 값끼리 바로 견주지 않는다 [메인 세션 연결 2026-11-30]
- [`kawaguchi2018_dry_coating_model_se_particle_powtec`](kawaguchi2018_dry_coating_model_se_particle_powtec.md) — 건식 코팅 · 혼합 NCM–Na₂SO₄ 분말 셋의 HR 1.37–1.59 [그 카드 산술] — 탭 조건 미기재 (그 카드 L318) 라, 같은 FRF 40 80 wt% 에서 탭 장치만 바꿔 HR 1.78 → 1.33 (p.10 Table 3) 이 된 이 논문의 장치 의존성 때문에 다른 실험의 HR 과 견줄 수 없다 (참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`onoda1990_random_loose_packing_uniform_spheres_dilatancy_onset`](onoda1990_random_loose_packing_uniform_spheres_dilatancy_onset.md) — 균일 유리 구 무작위 느슨 충전의 하한 0.555 ± 0.005 (유효 중력 → 0) — 단계 4 출발 침대의 '느슨' 기준; 이 논문 FCC 조분 통기 층 고체 분율 763/1418 ≈ 0.538 [카드 산술 · p.3 Table 1 · p.11–12] 과 견줄 때 쓰되 다분산 · 다공 · 공기 중 분체라 같은 계가 아니다 (참고문헌 밖) [메인 세션 연결 2026-11-30]
- 중복·동저자 동년 카드: 후보 표에는 당시 `abdullah*` 미발견·Abdullah 언급은 Geldart 카드뿐이라고 기록되어 있다. **정본 확인 못 함 (API)**. → 메인 세션: 정본 papers/에 이 논문 중복 카드 없음 (파일 목록 · PII `S0032-5910(98)00208-3` · 'Abdullah' · 제목 검색 — 인용 카드 geldart2006 L49 · L195 만) [메인 세션 대조 2026-11-30].

<!-- 끝 보고
slug abdullah1999_bulk_density_flowability_indicators · 카드 약 250줄 · 크롭 첨부로 본 18 / 안 본 5 · 손 크롭·재크롭 없음
INDEX_DEM 절 제안: 흐름 밖 믹서 D3 — HR·벌크 밀도 측정법 / 단계 4 출발층 교차 참조
서지: 후보 표 일치; queue Title은 PII, 실제 제목은 첫 쪽 확인. PII만 인쇄, DOI 미확인
핵심: FRF 40 80 wt%·180탭 HR 1.78(M1)/1.33(M3); 탭 기공 최소 FCC 0.27·FRF 0.32
카드 문제: M2 90% HR 1.43 예외, M3/M2 백분율, Fig. 12 조성, FCC 밀도 기준 혼용 등 §11; Grey 연도·이웃 카드 원문 재대조
남은 [미확인]: DOI·FCC 미분 외곽 밀도·반복 산포
못 한 것: 정본 확인 못 함 (API); 파일·명령·인덱스·비교문서·커밋·push 작업 없음
comparison_vs_ours_DEM: 탭 전/후 기공을 갈라 적고 입자밀도 분모와 탭 이력을 대조
남의 카드에 넣을 줄: 🔗 [Abdullah & Geldart 1999](abdullah1999_bulk_density_flowability_indicators.md) — HR의 통기 분모·180탭 분자와 장치 의존성
의도 대조: 일부 (이 논문의 HR 정의·측정은 채움, Grey 원전과의 절차 동일성 미확인)
-->
