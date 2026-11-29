<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `shen2007_tortuosity_diffusion_critical_review`
본 카드 (꼴) = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md [E]. 후보 표 N-121 · 정독 184.
쪽 표기 = PDF p.1–8 ↔ Chemical Engineering Science 인쇄 3748–3755 (인쇄 쪽 = 3747 + PDF 쪽). SI 없음.
값 표지: [인쇄] = 본문·식·표·캡션·그림 안 글자, [판독] = 첨부 크롭의 선·점 중심을 인접 눈금으로 보간한 근삿값(오차는 판독 폭이지 실험 오차가 아님), [카드 산술] = 원문 값에서 식으로 얻은 값, [카드 판정] = 적용 범위에 대한 해석, [미확인] = 받은 원문 전체에 명시 없음. 식의 φ, τ, δ, Δl, Δx, 지수와 분모는 쪽 그림 대조.
첨부로 본 크롭 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png. 안 본 별도 크롭 = tab_1.png, tab_2.png, tab_3.png; Table 1·2 값은 PDF p.5, Table 3 값은 PDF p.6의 표 글·쪽 그림에서 읽음. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫).
중복 상태 = 정본 확인 못 함 (API). [F] 메인 세션 기록: DOI grep 0건, 3748은 ender2011·holzer2013의 인용, shenouda2020은 다른 논문. 독립 파일 목록 검색은 하지 않음. → 메인 세션: papers/ 파일 목록 · DOI · '3748' · 'Shen' 검색 — 중복 카드 없음, 인용 카드 ender2011 · holzer2013 · tjaden2018 [메인 세션 대조 2026-11-30] -->
# 굴곡도는 경로길이비이면 제곱으로, 이미 제곱한 인자이면 한 번만 나눈다 — 두 표기는 같은 분자확산계수를 주지만 공극률을 곱한 벌크 계수·목 좁아짐까지 포함한 수송인자는 구별해야 한다. 퇴적물 측정과 해석해로 보인 명명 근거이지 복합 양극 전도도의 측정 근거는 아니다 — Shen · Chen (Chemical Engineering Science 2007)

> slug `shen2007_tortuosity_diffusion_critical_review` · DOI `10.1016/j.ces.2007.03.041` · type `리뷰 · 이론식 비교 · 기존 퇴적물 측정자료 최소제곱 적합 · 정사각형 확산 문제의 해석해` · PDF `6a136e9a-121._Critical_review_of_the_impact_of_tortuosity_on_diffusion.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Critical review of the impact of tortuosity on diffusion
> **저자 · 소속**: Lihua Shenᵃ, Zhangxin Chenᵇ,* — ᵃ Department of Mathematics, Capital Normal University, Beijing 100037, PR China; ᵇ Department of Chemical and Petroleum Engineering, Schulich School of Engineering, University of Calgary, 2500 University Drive N.W. Calgary, Alta., Canada T2N 1N4. *교신 각주 주소: Department of Mathematics, Southern Methodist University, Box 750156, Dallas, TX 75275-0156, USA. *Chemical Engineering Science* **62** (2007) 3748–3755 · DOI `10.1016/j.ces.2007.03.041` [인쇄 p.1; 호수는 첫 쪽에 미표기].
> **이웃 카드 (링크만)**: [`ender2011_3d_reconstruction_composite_cathode`](ender2011_3d_reconstruction_composite_cathode.md)
> **절대값 전이**: 안 된다 — 해수·호수 퇴적물의 공극수 분자확산이며 전극 내 고체상의 이온·전자 전도, 접촉저항, 가압 상태를 측정하지 않았다. 옮길 것은 분모의 정의와 측정·정규화 방법이다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**단계 7에서 `τ`만 보고 제곱하지 말 것.** 이 논문은 \(t_L=\Delta l/\Delta x\)와 \(T=t_L^2\)를 모두 *tortuosity*라 부르는 문헌을 대조하여 \(d'_m=d_m/t_L^2=d_m/T\)임을 명시한다. 여기서 \(t_L,T\)는 **카드의 구별 기호**이고, 원문은 두 자리에 모두 \(\tau\)를 쓴다 [인쇄 p.2·3·6, 식 (3.1), (3.4), (3.14), (3.15)].

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 경로 길이는 무엇으로 나누나? | Fig. 1의 구불구불한 이동거리 \(\Delta l\)을 두 경계면 사이의 축방향 거리 \(\Delta x\)로 나눈다. 점 사이의 임의 직선거리나 전극 두께 자체를 tortuosity라고 부르지 않는다. | [인쇄] p.2–3, Fig. 1, 식 (3.4) |
| 수송식 분모가 \(\tau\)인가 \(\tau^2\)인가? | 경로비를 \(\tau\)로 정의한 식 (3.1)은 \(\tau^2\)로 나누고, 경로비의 제곱을 \(\tau\)로 정의한 식 (3.14)는 \(\tau\)로 나눈다. 분모가 같은 **정의 쌍**이다. | [인쇄] p.6 §3.4 |
| \(\sigma_{\rm eff}=(x/\tau)\sigma_i\) 같은 꼴과 어디서 닿나? | 비저항비 \(F\), 공극률 \(\phi\), 경로비 사이에 \(t_L^2=(F\phi)^n\)을 소개한다. \(n=1\)이고 \(F=\sigma_i/\sigma_{\rm eff}\)로 둘 수 있는 단일 전도상의 문제라면 \(\sigma_{\rm eff}/\sigma_i=\phi/t_L^2\). 이 변환의 조건까지가 근거다. | [인쇄] p.4·6, 식 (3.7), §3.4; 전도도 형태로 푼 줄은 [카드 산술] |
| 확산계수에 공극률을 또 곱해야 하나? | 공극수 농도 \(c\)의 시간 변화에 쓰는 \(d'_m=d_m/t_L^2\)와, 전체 단면 기준 플럭스에 쓰는 분자확산 항의 계수 \(\phi d_m/t_L^2\)가 다르다. 다른 문헌에는 \(\phi\) 또는 \(\phi\delta\)까지 포함한 식이 있다. | [인쇄] p.2·6–7, 식 (2.1), (3.13), (3.16)–(3.17), (4.1) |
| 공극률만 알면 경로도 정해지나? | 이상적 기하의 이론식은 두 퇴적물 자료를 정확히 재현하지 못했다. 저자도 낮은 공극률에서 연결성 문제를 제외했다고 명시한다. | [인쇄] p.3–4, Fig. 2–4, §3.1 |

⛔ **식 번호와 근거 수준을 나눈다.** 후보 행의 식 (2)·(5)는 **Ender 쪽 번호**다. Shen–Chen이 직접 뒷받침하는 것은 위 확산식의 명명과 그 등가성이다. 이 논문은 그 관례를 처음 창안한 논문도, 실제 전극에서 ‘영상 경로비의 제곱 = 전도도에서 역산한 인자’를 입증한 논문도 아니다.

## 0-1. ★ 고른 의도 대조

의도: “수송 명명 (단계 7 의 수송) — 식 (2) σ_eff = (x/τ)σ_i 와 식 (5) τ_geom 의 출처 · τ 와 τ² 관례가 갈리는 원 논의 → 수송 tortuosity 명명 규약의 1 차 근거” ([F] `b32 · ender2011_3d_reconstruction_composite_cathode · L259`, Ender 참고 [13]).

| 의도의 문장 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| “τ 와 τ² 관례가 갈리는 원 논의” | **채움** | p.3 식 (3.4) 직후에 제곱 정의도 소개하고, p.6 §3.4에서 (3.1)+(3.4)와 (3.14)+(3.15)가 등가라고 직접 적었다. 대상은 다공질의 분자확산이다. |
| “식 (5) τ_geom 의 출처” | **일부** | 길이비 정의와 그것의 제곱 정의는 p.2 Fig. 1, p.3 식 (3.4), p.6 식 (3.15)에 있다. `τ_geom`이라는 별도 전극 지표, Ender가 길이를 추출한 알고리즘·평균 방식, Ender 식 (5)의 전문은 여기 없다. |
| “식 (2) σ_eff = (x/τ)σ_i 의 출처” | **일부** | p.4 식 (3.7)의 \(n=1\) 특수형·비저항비 정의와 p.7 식 (4.1)의 \(\phi\) 가중은 이 꼴을 해석하는 근거다. **동일 전극 전도도 식의 직접 인쇄는 없음**. \(\phi\)는 유체가 차지하는 부피분율이며, \(x\)라는 임의 고체 전도상 분율을 사용한 실험이 아니다. |
| “단계 7 명명 규약의 1 차 근거” | **채움 (직접 문장에 한함)** | “We can easily see that the two definitions, (3.1) with (3.4) and (3.14) with (3.15), are equivalent.” [인쇄 p.6] 이 **리뷰 원문을 직접 인용**할 수 있다. 관례의 역사적 최초 출처라는 뜻은 아니다. |
| 가리킨 카드의 2차 인용과 대조 | **일부** | [F]에 적힌 저자 이니셜·연도·저널·권·첫 쪽은 p.1과 맞는다. 호수 (14)는 p.1에서 재확인 불가. L259의 문장 전문·Ender 식 자체는 받지 않아 기호·제곱·값의 일치까지 판정하지 않았다. |

공통 조건: 포화 공극 유체와 퇴적물 자료; 가압 압력·누른 채/뺀 뒤·온도별 측정·전극 조성·고체 진밀도 기준은 해당 없음. **종합 = 일부**. 명명에 관한 질문은 해소되지만 전극에서의 측정·식 적용은 Ender 원문 몫이다.

## 1. 한 줄 요약

일정한 공극률을 저장항과 플럭스 양쪽에 곱하기만 하면 공극수 농도의 확산 시간척도에서 공극률이 소거된다. Shen–Chen은 **분자확산계수 자체를 굴곡도로 보정**하고, 보정 계수의 두 명명법, 이상기하식과 퇴적물 적합식의 차이, 같은 시각의 농도 분포가 달라지는 해석 예를 제시한다 [인쇄 p.2–7, 식 (2.4)→(3.13), Fig. 2–8].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Lihua Shen · Zhangxin Chen* | *Chemical Engineering Science* **62** (2007) 3748–3755 | `10.1016/j.ces.2007.03.041` | 포화 다공질의 용질, 특히 해양·호수 퇴적물의 공극수 | 이론·경험 관계 리뷰 + 기발표 tracer 자료 대조·최소제곱 + 확산 민감도 해석해 |

[인쇄 p.1] Received 8 December 2006; accepted 30 March 2007; available online 13 April 2007. Keywords: Diffusion; Porosity; Tortuosity; Sensitivity tests; Calibration. 독자 실험으로 전극이나 퇴적물을 제작한 연구가 아니다.

## 3. 핵심 수치

### 3-1. 같은 물리량을 비교하기 위한 식 사전

| 양 | 식 · 뜻 | 근거 |
|---|---|---|
| 저장·플럭스 | \(\partial_t(\phi c\rho)=-\nabla\cdot(c\rho\mathbf u-\rho\mathbf D\nabla c)+q\). \(c\)는 **유체상 기준** 농도(부피분율), \(\phi\)는 대표부피 중 유체가 차지할 수 있는 분율, \(\mathbf u\)는 Darcy 속도. Darcy 식은 \(\mathbf u=-(\mathbf k/\mu)(\nabla p-\rho g\nabla z)\); 이 \(p\)는 유체 압력이다. | [인쇄] p.2 식 (2.1)–(2.2) |
| 보정 전 | \(\mathbf D=\phi\{d_m\mathbf I+\lvert\mathbf u\rvert(d_l\mathbf E+d_t\mathbf E^\perp)\}\). \(\mathbf E=\mathbf u\mathbf u^\top/\lvert\mathbf u\rvert^2,\ \mathbf E^\perp=\mathbf I-\mathbf E\); \(d_l,d_t\)는 종·횡 분산계수. 균질·일정 밀도·무유동·무원천의 순수확산이면 \(\partial_t c=d_m\Delta c\). | [인쇄] p.2 식 (2.3)–(2.4) |
| 길이비 관례 | \(\tau=\Delta l/\Delta x,\ d'_m=d_m/\tau^2\). \(d_m\)은 고체 기질이 없는 자유 유체에서 **같은 종**의 확산계수. \(\tau^2\ge1,\ \lim_{\phi\to1}\tau=1\); 저자는 \(\tau\to\infty\) iff \(\phi\to0\)도 요건으로 들되 연결성 예외를 명시한다. | [인쇄] p.2–3 식 (3.1)–(3.4) |
| 제곱 인자 관례 | \(\tau=(\Delta l/\Delta x)^2,\ d'_m=d_m/\tau\). 식 (3.1)의 \(\tau\)와 **숫자가 같은 것이 아니다**. 무작위 모세관 모델만 해도 처리에 따라 길이비 \(\sqrt2,\sqrt3\)가 나온다는 예가 있다. | [인쇄] p.3 식 (3.5)–(3.6), p.6 식 (3.14)–(3.15) |
| 비저항으로 간접 추정 | \(F=\rho_{\rm el,medium}/\rho_{\rm el,free}\) (여기서 \(\rho_{\rm el}\)은 질량밀도가 아닌 비저항), \(\tau^2=(F\phi)^n,\ F=A/\phi^m,\ \tau^2=(A\phi^{1-m})^n\). \(A,m,n\)은 암상 의존 경험변수. | [인쇄] p.4 식 (3.7)–(3.9) |
| 다른 분모·분자 | 식 (3.14)의 분모를 \(\phi^{-2/3}\)으로 둔 사례; \(d'_m=d_m\phi/\tau\) (Sherwood 등); \(d'_m=d_m\phi\delta/\tau\) (Boving–Grathwohl, \(\tau\)는 식 (3.15)). \(\delta\)는 종 크기가 공극과 비슷해질 때 중요한 무차원 *constrictivity*. | [인쇄] p.6 §3.4 식 (3.16)–(3.17) |
| 저자의 최종 선택 | 식 (2.3)의 **분자확산 항만** \(d_m/\tau^2\)로 교체. 바깥 \(\phi\)는 유지한다. 종·횡 분산에도 같은 보정을 곱할지는 결정하지 않았다. | [인쇄] p.7 식 (4.1), §4 |

[카드 산술 · p.2·6–7 식 (2.1), (3.13), (4.1)] 길이를 \(L\)로 고정하면 농도 완화 시간척도는 \(L^2/d'_m=t_L^2L^2/d_m\). 한편 전체 단면당 분자확산 플럭스의 농도구배 계수(밀도 인자 제외)는 \(D_{\rm bulk}=\phi d'_m\). 따라서 결과 파일에 `D_eff`만 적으면 **시간척도 계수인지 벌크 플럭스 계수인지** 구별되지 않는다.

### 3-2. 어느 관계식을 어떤 자료에 견주었나

**이론식** [인쇄 p.5 Table 1, 모두 좌변은 길이비 관례의 \(\tau^2\)]:

| \(\tau^2(\phi)\) | 기하·물리계 | 원문이 연결한 출처 |
|---|---|---|
| \((3-\phi)/2\) | 정렬 충전 | Akanni 등; Maxwell |
| \((3-\phi)/2\) | 무작위 균질 등방 구 충전 | Neale–Nader |
| \(2-\phi\) | 회전쌍곡면 | Petersen; Rayleigh |
| \(\phi^{-1/2}\) | 단일 크기 구에 대한 식이 아님 | Bruggemann |
| \(\phi^{-1/3}\) | 부분 포화, 균질 등방 단분산 구 충전 | Millington; van Brakel–Heertjes |
| \(1-(\ln\phi)/2\) | 겹치는 구 | Akanni 등; Ho–Strieder; van Brakel–Heertjes; Weissberg |
| \(1-\ln\phi\) | 자유로이 겹치는 원통의 무작위 배열 | Tomadakis–Sotirchos |
| \(\phi/[1-(1-\phi)^{1/3}]\) | 불균질 촉매 | Beekman |
| \([(2-\phi)/\phi]^2\) | 양이온 교환 수지막 | Mackie–Meares |

Fig. 2·4의 “first eight”은 **표의 행 수**다. 첫 두 행의 식이 같아 구별되는 범례 곡선은 일곱이다. 마지막 막 식은 작은 \(\phi\)에서 척도가 달라 Fig. 3에 따로 그렸다 [인쇄 p.3–5, Fig. 2–4, Table 1].

**경험식** [인쇄 p.4–6 식 (3.9)–(3.12), Table 2–3, Fig. 5–7]:

| 식 | 원 적용 계 | Table 3의 최소제곱 결과 | \(r^2\) |
|---|---|---|---|
| \(\tau^2=(A\phi^{1-m})^n\) | 모래·진흙 | \(A=n=1,\ m=2.14\pm0.02\); 그림 범례 \(\phi^{-1.14}\) | 0.54 |
| \(\tau^2=\phi+B(1-\phi)\) | 토양·촉매 | \(B=3.79\pm0.10\) | 0.63 |
| \(\tau^2=1-C\ln\phi\) | 세립 미고결 퇴적물 | \(C=2.02\pm0.09\) | 0.64 |

- **적합값과 시연값은 다르다.** 저자가 식 (3.12)에서 고른 기본값은 \(A=1,m=2,n=1\), 따라서 \(\tau^2=\phi^{-1}\), \(d'_m=\phi d_m\) [인쇄 p.5–6 식 (3.12), Fig. 7 범례; \(d'_m\) 치환은 카드 산술]. 이 값은 전극의 보편 지수나 Table 3의 최적값이 아니다.
- **측정 범위**: Iversen–Jorgensen 해양 자료는 \(\phi\ge0.275\), Sweerts 등 호수 자료는 \(\phi\ge0.4\)에서만 있다. Fig. 5가 \([0.1,1.0]\)까지 보여도 왼쪽은 외삽이다 [인쇄 p.5]. Table 3은 매개변수·통계 **한 벌**이며 Fig. 5·6은 같은 세 범례를 사용한다. 자료군별 별도 \(r^2\), 가중치, ±의 통계 정의는 [미확인].
- **모수 식별** [카드 산술 · p.4 식 (3.9), p.6 Table 3]: \(\ln(\tau^2)=n\ln A+n(1-m)\ln\phi\). \(\phi,\tau^2\)만으로 자유로운 \(A,m,n\) 모두를 따로 정할 수 없다. Table 3 첫 행에서는 둘을 고정하여 \(m\)만 추정했다.
- **고공극률에서 식이 비슷해지는 이유의 한 예**: 원문은 \(C=2\)일 때 \(1-2\ln\phi=1+\ln(1/\phi^2)\)를 \(1/\phi^2=1\) 주위에서 전개해 \(\tau^2\simeq1/\phi^2\)를 얻는다. \(A=n=1,m=3\)인 거듭제곱식과의 **국소 근사**이지 전 범위 등식이 아니다 [인쇄 p.4 §3.2].

### 3-3. Fig. 2–4 직접 판독 — 이상기하를 잘 골랐다는 것과 실측을 맞혔다는 것은 다르다

아래 두 열은 **[판독]**. 각 크롭에서 같은 가로 좌표의 선·마커 중심을 양옆 세로축 눈금 사이로 보간했다. Fig. 2 (p.3): \(\Delta\phi=0.1,\ \Delta y=0.5\), 읽기 폭 약 ±0.005, ±0.04. Fig. 4 (p.4): \(\Delta\phi=0.1,\ \Delta y=0.2\), 약 ±0.005, ±0.02. \(y=\tau^2\), 양 축 모두 무차원. 우측에서 겹치는 선들은 개별 곡선 간 차이까지 분해되지 않는다.

| 계열 (범례는 [인쇄]) | Fig. 2: \(\phi\simeq0.10/0.40/0.90\)에서 \(y\simeq\) | Fig. 4: \(\phi\simeq0.42/0.60/0.93\)에서 \(y\simeq\) |
|---|---|---|
| \((3-\phi)/2\) | 1.45 / 1.30 / 1.05 | 1.29 / 1.20 / 1.04 |
| \(2-\phi\) | 1.90 / 1.60 / 1.10 | 1.58 / 1.40 / 1.07 |
| \(\phi^{-1/2}\) | 3.16 / 1.58 / 1.05 | 1.54 / 1.29 / 1.04 |
| \(\phi^{-1/3}\) | 2.15 / 1.36 / 1.04 | 1.34 / 1.19 / 1.02 |
| \(1-(\ln\phi)/2\) | 2.15 / 1.46 / 1.05 | 1.44 / 1.26 / 1.04 |
| \(1-\ln\phi\) | 3.30 / 1.92 / 1.11 | 1.87 / 1.51 / 1.07 |
| \(\phi/[1-(1-\phi)^{1/3}]\) | 2.90 / 2.55 / 1.68 | 2.53 / 2.28 / 1.58 |

- **해양 측정점** [판독 p.3 Fig. 2, 같은 눈금·오차]: 왼쪽 점 \(y\simeq3.50\), \((\phi,y)\simeq(0.30,3.25)\) 다음에 **최고점** \((0.39,4.30)\)이 온다. \((0.54,2.54)\to(0.60,2.67)\)에서도 다시 오른 뒤 \((0.65,2.33)\), \((0.75,2.08)\), \((0.90,1.51)\)로 내려온다. 매끈하게 감소하는 곡선들이 놓치는 **산포**가 보인다.
- **수지막 식** [판독 p.3 Fig. 3]: \(\phi\) 눈금 0.1, \(y\) 눈금 50. 마커 중심 보간으로 \(\phi\simeq0.10/0.20/0.30/0.40/0.50\)에서 \(y\simeq360/81/32/16/9\) (±0.005, \(y\) 약 ±3). 끝에서는 선이 바닥 눈금에 가까워 \(0\)과 \(1\)을 판독으로 구분하기 어렵다. [카드 산술 · Table 1] 왼쪽 값은 \([(2-0.1)/0.1]^2=361\), \(\phi=1\)인 끝값은 \(1\). **Fig. 3 자체에는 실측점이 없다.**
- **호수 측정점** [판독 p.4 Fig. 4, 위 눈금·오차]: \((0.42,1.80)\)에서 \((0.44,2.10)\)으로 올라갔다가 \((0.52,2.00)\), \((0.56,1.70)\), \((0.60,1.70)\), \((0.81,1.60)\), \((0.90,1.40)\), \((0.93,1.30)\)까지 내려온다. 촉매식은 이 자료의 상부를 지나고 대부분의 다른 식은 중·고공극률 측정점 아래를 지난다.
- **관측 vs 해석**: 위는 점과 선의 위치다. 저자 해석은 “The problem is that these relations are based on mathematically idealized geometries (e.g., spherical or rectangular packings of some type, as shown in Table 1) of real sedimentary fabrics.” [인쇄 p.4]. 특정 입자 접촉 법칙이 오차의 원인임을 시험한 것은 아니다.

### 3-4. Fig. 5–7 직접 판독 — 적합 영역, 교차, 외삽을 분리

아래 Fig. 5–6 값은 **[판독]**. 가로 눈금 모두 0.1, 점·선 중심 \(\phi\) 약 ±0.005. Fig. 5 (p.5) 세로 눈금 2, \(y\) 약 ±0.1; Fig. 6 (p.5) 세로 눈금 0.2, \(y\) 약 ±0.02. 각 열에서 왼쪽·중간·오른쪽 같은 \(\phi\)의 높이를 인접 눈금으로 보간했다.

| 계열 (범례 [인쇄]) | Fig. 5: \(\phi\simeq0.10/0.40/0.60/0.90\), \(y\simeq\) | Fig. 6: \(\phi\simeq0.42/0.60/0.93\), \(y\simeq\) |
|---|---|---|
| \(\phi^{-1.14}\) | 13.8 / 2.9 / 1.8 / 1.1 | 2.69 / 1.79 / 1.09 |
| \(\phi+3.79(1-\phi)\) | 3.5 / 2.7 / 2.1 / 1.3 | 2.62 / 2.12 / 1.20 |
| \(1-2.02\ln\phi\) | 5.7 / 2.9 / 2.0 / 1.2 | 2.75 / 2.03 / 1.15 |

- [판독 p.5 Fig. 5] 거듭제곱식과 로그식이 \(\phi\simeq0.40\) 부근에서 만나지만 바로 근처 검은 점은 \(y\simeq4.3\)이다. 로그식과 선형식은 \(\phi\simeq0.50,\ y\simeq2.4\)에서 만난다(교차 \(\phi\) 약 ±0.02). 오른쪽 검은 점은 \(\phi\simeq0.90\)에서 \(y\simeq1.5\). 왼쪽 세 예측값의 큰 차이는 **측정점 없는 구간**에서 난다.
- [판독 p.5 Fig. 6] 왼쪽 검은 점은 \(y\simeq1.80\)로 세 식 모두보다 낮고, \(\phi\simeq0.60\)의 \(1.70\)은 거듭제곱식과 가깝다. 오른쪽 \(\phi\simeq0.93\)의 \(1.30\)은 세 식보다 높다. Table 3의 \(r^2\) 순위가 **모든 점에서 같은 오차 순위**라는 뜻은 아니다.
- [판독 p.6 Fig. 7] \(\phi\) 눈금 0.1, \(y\) 눈금 2, 마커 중심 보간(\(\phi\) ±0.005, \(y\) 약 ±0.1). \(\phi\simeq0.10/0.40/0.90\)에서 기본 \(\phi^{-1}\)은 \(y\simeq10.0/2.5/1.1\), \(\phi^{-1.2}\)는 \(15.8/3.0/1.1\), **범례의** \(1-(\ln\phi)/2\)는 \(2.2/1.5/1.1\), 선형식은 \(3.5/2.7/1.3\). 작은 \(\phi\)에서 거듭제곱 두 식이 가파르게 벌어지고 오른쪽 끝에서 모두 모인다. 저자의 “These relations seem matching well for \(\phi\)⩾0.4.” [인쇄 p.5]는 여기서 **곡선끼리의 비교**이지 새 자료에 대한 검증이 아니다. 로그 계수의 본문·범례 차이는 §11.

### 3-5. Fig. 8 직접 판독 — 큰 공극률에서 내부 농도가 더 낮은 이유

[인쇄 p.6 §3.3, 식 (3.13), Fig. 8] 초기에는 \(c=1\), 동·서단은 \(c=0\), 상·하단은 무플럭스다. 최종 시각 \(T=5000\,\mathrm{s}\), \(d_m=0.02\) (본문에 단위 미병기), \(\phi=0.05\)부터 \(0.5\)까지 \(0.05\) 간격. 가로축 Distance (meters), 세로축 Concentration. **경계는 공급원이 아니라 용질이 빠져나가는 곳**이다.

| 읽은 위치 | 농도 \(c\) [판독 p.6 Fig. 8] | 읽는 법과 의미 |
|---|---|---|
| 왼쪽에서 약 5 m | \(\phi=0.05\) 선 약 0.89, \(\phi=0.5\) 선 약 0.38 | 거리 눈금 5 m, 농도 눈금 0.1. 격자 세로선과 두 끝 계열의 교점 높이 보간. 거리 약 ±0.2 m, \(c\) 약 ±0.02. |
| 약 10 m | 작은 \(\phi\)에서 큰 \(\phi\) 순으로 대략 1.00, 0.98, 0.93, 0.89, 0.84, 0.80, 0.77, 0.74, 0.71, 0.68 | 같은 눈금·오차. 그림에서 개별 값을 표시한 것은 양끝 \(\phi\)뿐이며, 중간 선의 순서는 식 (3.9), (3.12)와 본문 증분으로 식별. 상단에 붙은 선은 정밀 분리 불가. |
| 가운데 약 25 m | 가장 큰 \(\phi\)에서도 약 0.98, 작은 \(\phi\) 선들은 약 1.00에서 겹침 | 같은 눈금·오차. 양단에서 비워지는 대칭 분포의 최대부. |
| 오른쪽 약 45 m | 두 끝 계열 약 0.89와 0.38 | 같은 눈금·오차. 왼쪽과 대칭이며 거리가 약 50 m인 끝에서 모든 선이 영 경계로 향한다. |

[카드 산술 · p.5–6 식 (3.9), (3.12)–(3.13)] \(d'_m=0.02\phi\)이므로 시험의 양끝 값은 \(0.001\)과 \(0.010\) (본문 \(d_m\)과 같은 단위). \(\phi\)가 크면 같은 시각에 **영 농도 경계의 영향이 더 멀리** 미친다. 이것은 가정한 식이 예상 방향의 시간척도를 생성한다는 확인이지, 낮은 \(\phi\)에서 퇴적물이나 전극에 그 식이 맞는다는 실험이 아니다.

## 4. ★ 방법

### 4-1. 측정 → 간접 추정 → 적합 → 해석해

1. **무엇을 모델링했나.** “We consider the transport of a species (e.g., a solute) in a fluid phase that occupies the entire void space in a porous medium.” [인쇄 p.2 §2] 반응·붕괴·생물학적 생성/소멸을 제외한다. 민감도 문제에서는 균질 매질, 일정한 유체 밀도, 원천·흡수항 없는 보통 분자확산만 남긴다.
2. **계수를 얻는 두 실험 경로.** 자유 용액과 공극률을 아는 퇴적물에서 같은 비반응성 종의 확산을 재거나, 자유 용액에 대한 매질의 비저항비 \(F\)를 측정한다. 후자는 resistivity probe가 필요하며 표층 퇴적물에는 microelectrode profile을 쓸 수 있다 [인쇄 p.1 서론, p.4 §3.2]. Shen–Chen이 자체 프로브를 제작해 두 방법을 같은 시편에서 검정했다는 뜻은 아니다.
3. **해양 자료의 시편·측정.** Iversen–Jorgensen: 덴마크 연안, 수심 **50 cm–200 m** [인쇄 p.3 §3.1; 시편 높이가 아니라 채취 수심]. 모래에서 세립 실트·점토까지, 대다수는 실트·점토; 해수와 접한 융기 해저 점토 사구 코어도 포함한다. 해수 중 sulfate·methane tracer, 순간원법으로 일차원 확산식 해에서 계수를 얻었다 [인쇄 p.3–4]. “This station cannot be classified as marine sediments” [p.3]라는 사구 시료 단서가 있다.
4. **호수 자료의 시편·측정.** Sweerts 등: 여러 호수에서 bioirrigation을 억제한 코어와 그렇지 않은 코어의 상등수에 \({}^3\mathrm H_2\mathrm O\)를 넣고 시간이 지난 후 공극수 농도 프로파일을 측정. 일정원 컴퓨터 모델·오차함수 방법을 사용했다 [인쇄 p.4 §3.1]. 두 자료는 종·시료·경계 조건이 다르다.
5. **맞춘 것.** Table 1의 이론식을 Fig. 2–4에서 비교한 뒤, 조절 가능한 Table 2의 세 식을 최소제곱으로 대조했다. Table 3의 각 행에서 실제 추정한 계수는 \(m,B,C\) 각각 하나다 [인쇄 p.4–6]. 기하를 재구성하거나 모세관 하나하나에 유동을 푼 것은 아니다. 입자 크기·형상·배위수를 입력으로 추정하지 않았다.
6. **검증과 비용.** 자료에 대한 적합도와 별도로 정사각형의 해석해를 제시한다. 가로축은 0–50 m [인쇄 p.6 Fig. 8 눈금]. “The boundary conditions on the east and west boundaries are of the homogeneous Dirichlet-type (i.e., \(c=0\)) and are of no flow-type on the top and bottom” [p.6 §3.3]. §3-5의 초기·경계 조건은 확산 솔버 회귀시험으로 재사용할 수 있다. 입자 수, 시간적분 알고리즘, 격자 수, CPU 시간으로 성능을 비교하는 연구는 아니다.
7. **장치·치수의 범위.** 재료는 위 해수·퇴적물·호수 코어·공극수다. 프로브 방식 외에 코어·프로브 치수, 정확한 측정 온도·시간, 용기·벽 재료는 [미확인]. 분말 시편·금형 지름·충전 높이·롤 지름·가압 장치는 이 연구의 설계에 없다. Fig. 1은 Boudreau의 **모식도**, Fig. 8은 **계산 조건**이다. 대표 시편 영상이나 평균·극단 시편의 선택으로 해석할 그림이 아니다.

### 4-2. 이 묶음의 네 질문

| 질문 | 직접 근거 · 위치 | 결론 |
|---|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 말했나? | “They have the advantage that they generally do not contain any adjustable parameter, but these relations are highly idealized.” [p.3 §3.1] 주어는 이론적 **굴곡도 관계식**. | DEM 비판 문장 **없음**. 구 충전식과 실측의 불일치를 접촉 모델의 유효밀도 한계로 쓰지 않는다. |
| (ii) 입자 소성·큰 변형의 어려움, 우회와 비용은? | “Theoretical approaches are based on a certain model of the structure of a porous medium.” [p.1] “These parameters are lithology-dependent.” [p.4 §3.2] | 소성이나 우회 모델 **없음**. 경험 적합은 구조–확산 관계에 대한 것이지 유효 영률·항복·재배열의 보정이 아니다. 비용 보고 없음. |
| (iii) 차원과 전이 | “The diffusion–dispersion tensor D in (2.1) in three space dimensions is defined by” [p.2 §2]; 민감도 문제는 “which we solve on a square domain.” [p.6 §3.3]. 해양 tracer 역산에는 일차원 해를 사용 [p.3–4]. | 일반 텐서는 3D, 민감도 예는 2D 정사각형, 균질·대칭 경계에서 프로파일은 한 축 방향. 2D 경로비→3D 충전·수송 전이 규칙이나 검증 **없음**. |
| (iv) 압력을 뺄 때? | “We consider a scenario where the species only diffuse within a constant density fluid in a homogeneous porous medium without a source or sink.” [p.2 §2] | 가압·탈압·되돌아옴 모두 **없음**. 식 (2.2)의 압력 구배는 Darcy 유동용이며 고체 골격의 가압 이력이 아니다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2, Boudreau (1996)의 퇴적물 경로 모식도. 곡선 \(\Delta l\), 두 점선 경계의 축방향 간격 \(\Delta x\). | 경로비의 분자·분모 그림. 최단경로 추출법이나 실측 영상으로 인용하지 않는다. |
| Fig. 2 · `fig_2.png` | p.3, 해양 tracer 검은 점 vs Table 1 앞 여덟 행. 식이 중복되어 일곱 곡선. | 실측의 국소 최대를 공극률 단일식이 놓치는 예(§3-3). |
| Fig. 3 · `fig_3.png` | p.3, 수지막 관계식 단독. 낮은 공극률의 세로 척도가 Fig. 2와 크게 다름. | 기하가 다른 식을 같은 재료식으로 쓸 때의 외삽 폭. |
| Fig. 4 · `fig_4.png` | p.4, 호수 코어 검은 점과 이론식. | 같은 관계식을 다른 퇴적물 자료와 따로 대조. |
| Fig. 5 · `fig_5.png` | p.5, 해양 자료 위 Table 3 경험식; 측정 구간 왼쪽까지 곡선을 연장. | 적합 구간과 외삽 구간을 그림에서 나누어 표시. |
| Fig. 6 · `fig_6.png` | p.5, 호수 자료 위 같은 매개변수의 세 곡선. | 전체 \(r^2\)와 국소 잔차의 구별. |
| Fig. 7 · `fig_7.png` | p.6, 기본 거듭제곱식과 문헌 관계식 비교. 로그 범례는 \(1-(\ln\phi)/2\). | 기본값 vs 적합값 vs 타 문헌값을 분리; 본문 \(C=2\)와 구별. |
| Fig. 8 · `fig_8.png` | p.6, 같은 최종 시각의 농도–거리 해석 프로파일. | 무플럭스 측벽·영 농도 양단에서 보정계수 적용 방향을 검산. |

## 6. Post-processing ★

- **측정값에서 무엇을 역산하는가.** 같은 종의 자유 확산계수와 공극수 농도 방정식의 확산계수를 비교하면 \(T_D=d_m/d'_m\). 반면 전체 단면당 계수만 있으면 식 (4.1) 기준 \(T_D=\phi d_m/D_{\rm bulk}\)다 [카드 산술 · p.2·6–7 식 (3.1), (3.13), (4.1)]. 자유 용액 기준, 시편 단면 기준, 농도 기준을 먼저 적어야 두 역산이 일치한다.
- **전기적 역산은 조건부다.** 같은 방향의 스칼라 비저항 역수 관계를 쓰고 \(n=1\)이라면 \(F=\sigma_i/\sigma_{\rm eff}\), \(T_F=\phi F\)다 [카드 산술 · p.4 식 (3.7), p.6 §3.4]. 원문은 \(n\)이 조절 가능하다고도 쓴다. 계면·접촉 저항까지 들어간 전극의 \(x\sigma_i/\sigma_{\rm eff}\)를 곧장 **영상에서 잰** \(t_L^2\)라 부르면 별개의 측정이 같다고 가정하게 된다.
- **빠뜨리기 쉬운 분자.** 식 (3.17)처럼 \(d'_m=d_m\phi\delta/T\)인 정의로 측정했다면 \(\phi d_m/d'_m=T/\delta\)다 [카드 산술 · p.6]. 이런 역산값의 증가는 길이 증가만의 증거가 아니다. 원문에 \(\delta\)의 퇴적물별 실측값은 없다.
- **관측과 저자 해석.** 관측: Fig. 2·4에서 이상기하 곡선군과 검은 점이 어긋나고 Fig. 5·6에서는 경험식마다 잔차가 다르다. 저자 해석: 단순화한 기하가 실제 퇴적물 조직을 대표하지 못하며 후자의 두 경험식이 첫째보다 잘 맞아 보인다는 것 [p.4–5]. **카드 판정:** 자료에 맞지 않는다는 사실만으로 constrictivity·연결성·특정 형상 중 무엇이 원인인지 분해할 수 없다.
- **재현의 경계.** 본 카드의 그래프 수치는 크롭 눈금 판독이지 원자료·벡터 추출·재적합이 아니다. 원문에는 Fig. 2–6 모든 점의 수표, 표본별 가중치, 적합 코드가 없다. Table 3의 \(r^2\)와 ±는 저자의 인쇄값으로 보존한다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 원문 위치 | 조건 |
|---|---|---|
| 기하 길이비와 수송 분모 | \(\Delta l/\Delta x\) vs \((\Delta l/\Delta x)^2\) [인쇄 p.3·6 식 (3.4), (3.15)] | 같은 확산식의 두 명명; 최단경로·전류 가중평균 알고리즘 없음 |
| 수송상 분율 | \(d_m/t_L^2\) vs \(\phi d_m/t_L^2\) [인쇄 p.6–7 식 (3.13), (4.1)] | 공극수 농도 시간척도 vs 전체 매질 플럭스 계수 |
| 전기적 간접 측정 | \(t_L^2=(F\phi)^n\), 특수형 \(n=1\) [인쇄 p.4·6] | 다공질 시편과 자유 용액의 비저항비; 고체 전극 시편 아님 |
| 공극률에 의한 경험 추정 | \(m=2.14\pm0.02\), \(r^2=0.54\) [인쇄 p.6 Table 3] | \(A=n=1\) 고정, 퇴적물 자료; 압밀 기공곡선 아님 |
| 연결성 | \(\phi>0\)이면 유한한 굴곡도를 가정하는 조건에서 낮은 공극률의 연결성을 제외 [인쇄 p.3 §3.1] | 끊어진 수송망에서의 임계점·전도도는 측정하지 않음 |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 사용 조건 |
|---|---|---|
| **단계 0** | 결과 전에 전체 공극률·방향별 관통 여부·수송상 분율의 정의를 따로 적을 근거. “This property skips the important topic of connectivity at low porosity.” [p.3] | 기공 계수 연산자·분할 임곗값이나 연결 공극률을 새로 제공한 논문은 아니다. |
| **단계 7; 후보 D0의 수송 후처리** | 같은 방향에 대해 `t_L`(길이비), `T_transport`(어떤 계수비에서 역산했는지), `x`(어느 상의 분율인지)를 따로 저장. DEM 접촉망의 전도도라면 \(\sigma_{\rm eff}\)의 전체 단면 기준도 병기한다. 근거 = §3.4의 정의 쌍, §4의 플럭스 식. | DEM 접촉 저항·퍼콜레이션 값, MPM 형상 변화, AM·SE 고체 경로값은 없다. 역산인자와 기하인자의 일치는 **검사할 결과**이지 전제조건이 아니다. |
| **결과 전 대조 항목** | 동일 기하·경계·자유상 계수에서 제곱 위치를 바꾸어 표기해도 농도 해가 같아야 한다. Fig. 8과 같은 영 농도 양단의 대칭 확산 프로파일은 단위·정규화 검산에 쓸 수 있다. | 해석 확산 벤치마크다. 접촉·소성·탈압 단위 시험을 통과했다는 증거는 아니다. |
| **직접 근거 없음** | 단계 1·2·3·4·5·6; 후보 D0의 가압 접촉법칙, A′-0·A·A′·B·C·C′·M0; U0·U1·U2·U3·U4·U5·U6; 조건 R1·R2·R3·R4·R5·R6·R7 | 입자별 장·메모리, 접촉 전환·마찰·분리, 소성 압밀, 항복 맞춤, 하중 분담, AM 파괴, 탈압·잔류량을 계산하지 않았다. 경험식 적합을 R5의 재료값 보정으로 세지 않는다. |

**랩 기준과 수치의 경계.** [계획 기준 B②, 논문값 아님] 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**는 고정 기준이다. 이 논문에 나란히 놓을 동일 조건의 압력별 기공·진밀도 측정은 없다. 우리 DEM의 **18배 연화·\(E_{\rm eff}=1.35\) GPa·Heckel \(P_y=138\) MPa**, MPM의 **\(E=1.53\) GPa·\(\sigma_y=0.30\) GPa·\(\nu=0.49\)**와 견줄 영률·항복값도 없다. DEM 연화는 재배열·입계 미끄럼·미세 파괴 등 생략 기전을 포함한 유효값이지 물성이 아니다.

**분업.** 이 논문이 가진 것은 **기공 공간의 분자확산을 평균화한 수송식**뿐이다. 우리 DEM의 접촉망 수송·퍼콜레이션에는 명명법을 쓸 수 있지만, 충전(Furnas dip)·힘 사슬·파괴의 직접 사례는 아니다. MPM의 소성 형상 변화·부피 보존 공극 채움·변형률·응력 장도, 양쪽의 압력–기공·Heckel도 없다. DEM과 MPM은 각각 실험에만 맞춘다. 같은 관측량으로 비교한 뒤의 일치는 교차검증, 불일치는 모델 한계의 정량이며 퇴적물 계수로 어느 쪽도 보정하지 않는다.

## 9. 적용 인사이트

1. **결과 표에 정의 열을 둔다.** `방향 | 전도상·분율 x | 관통 여부 | Δl의 산출법 | t_L | 계수의 기준 단면 | σ_eff/σ_i | T_transport`를 기록한다. 경로비와 제곱 인자를 같은 열에 넣지 않는다 [근거 p.3·6, 식 (3.4), (3.14)–(3.17)].
2. **공극률 계수를 한 번만 센다.** 같은 구조로 농도 완화와 전체 단면 플럭스를 비교하기 전, 저장항에 \(\phi\)가 있는지와 계수가 이미 \(\phi\)를 포함하는지를 적는다 [근거 p.2·7, 식 (2.1)→(2.4), (4.1)]. 이 구분 없이 서로 다른 논문의 `effective diffusivity` 비를 취하지 않는다.
3. **관통하지 않는 상을 그대로 보고한다.** 전체 분율이 양수라도 측정 방향에 관통 경로가 없으면 ‘관통 없음’으로 기록한다. \(\phi^{-1}\) 같은 유한한 경험값을 대입해 연결을 만들어내지 않는다 [근거 p.3 §3.1, p.5 식 (3.12)].
4. **확산 후처리의 독립 회귀시험.** Fig. 8의 초기·경계 조건에서 양단 대칭, 공극률 증가 시 고정 시각에서 경계 인근 농도 감소, 두 명명 쌍의 동일 해를 검사한다. 관측 가능한 농도장으로 검산하므로 단순히 기호 이름만 맞추는 것보다 이중 제곱·공극률 중복을 찾기 쉽다 [근거 p.6 §3.3–3.4].

## 10. 인용 가능 문장

다음은 원문 영어다. 각 문장의 주어(분자확산·이론식·퇴적물 자료)를 유지해야 한다.

| 용도 | 원문 | 위치 |
|---|---|---|
| 경로가 길어지는 대상 | “In sediments, or in any porous system, the presence of solid particles causes the diffusion paths of species to deviate from straight lines.” | p.1 초록 |
| 보정의 목적 | “To represent the role of porosity on diffusion, the diffusion coefficient must be scaled with tortuosity.” | p.1 초록 |
| 간접 측정 | “There exist at least two experimental approaches that lead to an indirect estimate of tortuosity.” | p.1 §1 |
| 비저항 장치 | “However, calculation of this factor requires specialized equipment (resistivity probes).” | p.1 §1 |
| 계산 대상 | “We consider the transport of a species (e.g., a solute) in a fluid phase that occupies the entire void space in a porous medium.” | p.2 §2 |
| 순수확산 조건 | “We consider a scenario where the species only diffuse within a constant density fluid in a homogeneous porous medium without a source or sink.” | p.2 §2 |
| 보정 전 시간척도 | “As anticipated by the evaluation of the governing equation, the solution of (2.4) does not depend on porosity since diffusion time and length scales are not functions of the porosity.” | p.2 §2 |
| 길이비 정의 | “Physically, tortuosity is defined as the ratio of the actual distance Δl travelled by the species per unit length Δx of the medium (see Fig. 1):” | p.3 식 (3.4) 앞 |
| 제곱 관례의 명시 | “It is sometimes defined by the square of this ratio (Dullien, 1979), which and (3.4) will lead to an equivalent diffusion coefficient (see Section 3.4).” | p.3 식 (3.4) 뒤 |
| 측정의 성격 | “Unlike φ, the parameter τ cannot be measured directly.” | p.3 §3.1 |
| 연결성의 공백 | “This property skips the important topic of connectivity at low porosity.” | p.3 §3.1 |
| 기하 이상화 | “They have the advantage that they generally do not contain any adjustable parameter, but these relations are highly idealized.” | p.3 §3.1 |
| 이론식 대조 결과 | “All the plots in Figs. 2–4 show that none of the theoretical relations in Table 1 accurately match the measured data.” | p.4 §3.1 |
| formation factor의 분모 | “The formation factor F is determined by measuring the resistivity of a porous medium, relative to that of the free solution.” | p.4 §3.2 |
| 매개변수 전이 제한 | “These parameters are lithology-dependent.” | p.4 식 (3.9) 뒤 |
| 측정 하한 | “The measured data from Iversen and Jorgensen (1993) were given only for φ⩾0.275.” | p.5 §3.2 |
| 적합에 대한 저자 표현 | “The latter two relations seem to give better fits than the first one.” | p.5 §3.2 |
| 해석해와 민감도 | “The analytical solution to (3.13) demonstrates the sensitivity of diffusivity to the tortuosity defined by (3.9); see Fig. 8, where the final time is T = 5000 s and the increment from φ = 0.05 to 0.5 is 0.05.” | p.6 §3.3 |
| **두 규약의 등가성** | “We can easily see that the two definitions, (3.1) with (3.4) and (3.14) with (3.15), are equivalent.” | p.6 §3.4 |
| 결론의 범위 | “The focus of our study is on the ordinary molecular diffusion.” | p.7 §4 |
| 분산에 대해서는 미해결 | “Future research is needed to determine how the tortuosity affects dispersion.” | p.7 §4 |

## 11. 주의/한계

- **원문 내부 불일치 — Table 1은 세 극한 요건을 모두 만족하지 않는다.** p.3은 “Table 1 is a collection of theoretical tortuosity–porosity relations that satisfy the above three requirements”라 소개한다. 그런데 \(\phi\to0\)에서 [카드 산술 · p.3 §3.1, p.5 Table 1] \((3-\phi)/2\to1.5,\ 2-\phi\to2\). 촉매식도 \(u=(1-\phi)^{1/3}\)라 두면 \(\phi/(1-u)=(1-u^3)/(1-u)=1+u+u^2\to3\). 모두 \(\tau^2\)가 유한하여 ‘\(\tau\to\infty\) iff \(\phi\to0\)’의 한쪽과 맞지 않는다. 세 요건은 저자의 요구, 표는 여러 계의 문헌식 목록으로 읽는다.
- **원문 내부 불일치 — 로그식의 계수.** p.4 §3.2의 Boudreau 예는 \(C=2\), 즉 \(1-2\ln\phi\); p.6 Fig. 7의 로그 범례와 선은 \(1-(\ln\phi)/2\)다. [카드 산술] \(\phi=0.1\)에서 각각 \(5.605\)와 \(2.151\); Fig. 7의 별표는 약 \(2.2\pm0.1\) [판독, §3-4]. Fig. 7을 본문 \(C=2\) 예의 플롯으로 인용할 수 없다. Fig. 5–6의 \(C=2.02\)는 Table 3 적합값으로 또 다른 항목이다.
- **\(\phi=0\)은 소거식의 엄밀한 대입점이 아니다.** p.2의 “0% or 100% porosity” 비교는 보정 전 식이 공극률에 둔감함을 설명하는 문장이다. [카드 산술 · 식 (2.1)–(2.4)] \(\phi\rho\,\partial_t c=\phi\rho d_m\Delta c\)에서 \(\phi\rho\)로 나누려면 \(\phi>0\)이어야 한다. 공극이 전혀 없는 매질에 공극수 농도가 실재한다는 결론은 아니다.
- **극한·적합·벤치마크의 역할이 다르다.** p.4 식 (3.10)도 \(\phi\to0\)에서 \(\tau^2\to B\) [카드 산술]이므로 측정 범위 내 선형 적합과 완전 차단 조건은 별개다. Fig. 8은 자료 하한 아래까지 계산했지만 실측으로 연장 검증하지 않았다. 반복·측정 오차에 대한 개별 점의 오차 막대는 없다.
- **명명 등가성이 물리적 동일성은 아니다.** 식 (3.15)는 한 문헌 관례 안의 정의다. 비저항 유래 인자·방향별 영상 최단 경로·공극목 효과가 있는 계의 유효 인자가 일반적으로 서로 같다는 증거는 없다. 이상화한 구·원통이 언급되어도 DEM 계산, 2D→3D 보정, 압밀·탈압 연구로 분류하지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

원문 목록의 서지로 한정한다. 아래 문헌의 DOI는 해당 목록에 없다.

- Boudreau, B.P., 1996. The diffusive tortuosity of fine-grained unlithified sediments. Geochimica et Cosmochimica Acta 60, 3139–3142. — Fig. 1과 극한 요건·로그식의 출처; Fig. 7 계수 대조 [p.7 목록].
- McDuff, R.E., Ellis, R.A., 1979. Determining diffusion coefficients in marine sediments: a laboratory study of the validity of resistivity techniques. American Journal of Science 279, 666–675. — \(F\phi\)를 확산인자로 연결하는 측정 근거 [p.7 목록].
- Boving, T.B., Grathwohl, P., 2001. Tracer diffusion coefficients in sedimentary rocks: correlation to porosity and hydraulic conductivity. Journal of Contaminant Hydrology 53, 85–100. — 식 (3.17)의 \(\phi,\delta,\tau\) 분리 [p.7 목록].
- Iversen, N., Jorgensen, B.B., 1993. Diffusion coefficients of sulfate and methane in marine sediments: influence of porosity. Geochimica et Cosmochimica Acta 57, 571–578. — Fig. 2·5 측정점의 일차 자료 [p.7 목록].
- Sweerts, J.-P., Kelly, C.A., Rudd, J.W., Hesslein, R., Cappenberg, T.E., 1991. Similarity of whole-sediment molecular diffusion coefficients in freshwater sediments of low and high porosity. Limnology Oceanography 36, 335–342. — Fig. 4·6 공극수 프로파일의 일차 자료 [p.8 목록 글 층].
- Dullien, F.A.L., 1979. Porous Media, Fluid Transport and Pore Structure. Academic Press, New York. — 제곱을 tortuosity라고 부르는 관례에 대해 저자가 직접 가리킨 책 [p.3·6, p.7 목록].

## 13. [미확인] 목록

- Ender 식 (2)·(5)의 원문, \(x\)의 구체적 정의, `τ_geom` 산출·평균법 및 L259 전문은 **이번 입력 범위 밖**이다. Shen–Chen에 전극별 \(\sigma_i,\sigma_{\rm eff}\)는 [미확인].
- 코어 지름·길이, 프로브 치수·재질, 퇴적물별 측정 온도·측정 지속시간, 개별 점의 불확도·원시 프로파일은 [미확인]. 금형·롤·충전 높이·벽 시편 재료·누름/탈압 상태는 적용 대상 없음.
- Table 3의 ± 정의, 자료군별 적합 통계·가중치, 세 집합 \(A,m,n\)의 독립 측정값, Fig. 7 로그 계수 차이가 난 이유는 [미확인].
- 저공극률 관통 임계점, 시편별 \(\delta\), 방향별 3D 경로 분포, 입자 수·격자/요소 수·계산 비용, \(d_m=0.02\)에 명시적으로 붙인 단위는 [미확인].
- 독립적으로 확인한 권호 중 **호수**는 [미확인]; 첫 쪽에는 권·해·쪽만 있다. 별도 SI 없음.

## 🔗 관련 카드

- [`ender2011_3d_reconstruction_composite_cathode`](ender2011_3d_reconstruction_composite_cathode.md) — [F] 후보 근거 L259, 참고 [13]. **인용 범위:** 경로비/그 제곱과 분모의 대응은 Shen–Chen p.3·6에 직접 있다. Ender의 전극식·기하 측정 절차를 이 리뷰 자체의 결과로 귀속하지 않는다. 가리킨 카드의 오기를 확인한 것은 아니다. → 메인 세션: 그 카드 L259 = 참고 [13] 'L. Shen, Z. Chen, Chem. Eng. Sci. 62 (14) (2007) 3748.' · 용도 '식 (2) · (5) 의 출처 — τ 와 τ² 관례가 갈리는 원 논의'. 권 · 해 · 첫 쪽은 이 논문 p.1 과 같고 호수 (14) 는 이 PDF 에 인쇄되지 않아 [미확인]. 그 줄은 Ender 원문이 [13] 을 인용한 자리를 적은 것이라 이 논문에 그 식 번호 · 형태가 있다는 뜻은 아니다 (Ender 원문은 대조 안 함) [메인 세션 대조 2026-11-30].
- [`holzer2013_constrictivity_effective_transport_porous_layers`](holzer2013_constrictivity_effective_transport_porous_layers.md) — 이 논문을 [26] 으로 인용: Boudreau 1996 [25] 와 나란히 τ_exp–ε 경험식 모음으로 든다 (그 카드 L375). 이 논문 식 (3.17) \(d'_m=d_m\phi\delta/\tau\) (τ = \((\Delta l/\Delta x)^2\), 식 (3.15) · p.6) 의 constrictivity δ 는 그 카드 Eq. 3 σ_eff/σ₀ = ε·δ/τ 의 δ 와 같은 이름이지만, 그 카드는 τ_geo (경로비) 를 1 승으로 둔다 (그 카드 L13 · L29 · L129) — 두 식을 옮겨 쓸 때 τ 의 지수가 다르다 [메인 세션 연결 2026-11-30]
- [`tjaden2018_tortuosity_review_calculation_approaches`](tjaden2018_tortuosity_review_calculation_approaches.md) — 이 논문을 [25] 로 인용: τ–ε 관계식 리뷰로 들고 그중 Bruggeman τ² = ε^(1−α) (α = 1.5) 가 전기화학에서 가장 널리 쓰인다고 적는다 (그 카드 L150 · [25] 서지 전문은 그 카드에 없음). 이 논문 Table 1 의 Bruggemann (1935) 행 \(\tau^2=\phi^{-1/2}\) ('Not for monosized spheres' · p.5) 과 같은 식 (α = 1.5) [메인 세션 연결 2026-11-30]
- [`landesfeind2016_tortuosity_eis_electrodes_separators`](landesfeind2016_tortuosity_eis_electrodes_separators.md) — 그 카드의 κ_eff = κ·ε/τ (τ = ε·N_M · 제곱 없음 · 그 카드 L9–10 · L27) 는 이 논문 식 (3.14)+(3.15) 쪽 표기 (τ 로 한 번만 나눔) 와 같은 관례다. 다만 그 τ 는 EIS 로 역산한 수송 인자이고 이 논문 식 (3.15) 의 τ 는 기하 경로비의 제곱이라 같은 양이라는 입증은 아니다 (참고문헌 밖) [메인 세션 연결 2026-11-30]
- 같은 저자·같은 해의 다른 카드 및 중복 여부: **정본 확인 못 함 (API)**. → 메인 세션: 정본 papers/에 이 논문 중복 카드 없음 · 같은 저자 다른 카드 없음 (파일 목록 · DOI `10.1016/j.ces.2007.03.041` · '3748' · 'Shen' 검색 — 인용 카드 ender2011 L259 · holzer2013 L375 · tjaden2018 L150 만; shenouda2020 · famprikis2019 의 Shen 은 다른 논문) [메인 세션 대조 2026-11-30].

<!-- 끝 보고
slug shen2007_tortuosity_diffusion_critical_review · 카드 약 270줄 · 크롭 첨부로 본 8 / 안 본 3 · 손/다시 자름 없음
INDEX_DEM 제안: 단계 7 / 수송 후처리 / tortuosity의 경로비·제곱 인자·벌크 정규화
서지: queue Title은 DOI 문자열·Author 공란 → p.1에서 실제 제목·두 저자·62 (2007) 3748–3755 확인; 후보의 (14)는 첫 쪽 미표기
핵심: d′m=dm/t_L²=dm/T (p.2·3·6); T=Fφ는 n=1 특수형(p.4·6); Table 3 r²=0.54/0.63/0.64(p.6)
카드 문제: Ender 식 번호 직접 귀속 주의; 원문 Table 1의 φ→0 요건 및 Fig. 7 로그 계수 불일치
남은 [미확인]: 자료군별 적합 통계·저공극률 연결 임계·Ender 식 전문 대조
못 한 것: 정본 확인 못 함 (API); 파일·도구·네트워크·커밋·INDEX 반영 없음
comparison_vs_ours_DEM: 단계 7의 길이비와 수송 역산인자, 공극수/벌크 계수 정의를 분리; 절대값 비교 없음
남의 카드에 넣을 🔗 관련 카드 줄: ender2011 → shen2007_tortuosity_diffusion_critical_review (식 (3.1)+(3.4) ↔ (3.14)+(3.15)의 명명 근거)
의도 대조: 일부 (관례는 채움, 전극식의 직접 출처는 아님)
-->
