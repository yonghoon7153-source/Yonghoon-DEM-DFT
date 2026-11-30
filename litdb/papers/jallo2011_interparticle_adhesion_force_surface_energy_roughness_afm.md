<!-- digest 2026-11-30 · OpenAI API (3 순위 DEM 카드 기준) · slug `jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm`
본 카드 (꼴) = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md [E]. N-159 = queue 식별자. [F]에 따르면 후보 표 밖, p3_wishlist #84, 새 카드. SI 없음.
쪽 표기 p. = PDF 쪽. p.1 = Taylor & Francis 표지, p.2–19 = 인쇄 367–384쪽 (인쇄 쪽 = PDF 쪽 + 365).
[인쇄] = 본문·식·표·캡션·그림 글자, [판독] = 첨부 크롭 눈금에서 보간한 근삿값(오차는 판독 폭이지 실험 오차가 아님), [카드 산술] = 출처와 식을 밝힌 재계산, [카드 판정/제안] = 원문 결과와 구분한 해석/설계, [미확인] = 받은 원문에서 확인되지 않는 값·조건.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png. 안 본 크롭: tab_1.png, tab_2.png, tab_3.png. 표 값은 각각 PDF p.6, 12, 16의 인쇄 표 글에서 읽음. 참고문헌은 p.18–19의 제공 글 층 기준(해당 쪽 그림으로 재대조하지 못함).
손 크롭·다시 자른 것 없음. -->

# 입자 전체가 아니라 표면 돌기가 닿는다고 놓으면 IGC 분산 표면 에너지와 AFM 거칠기로 미압밀 분말의 점착 순위를 가늠할 수 있다 — 코팅 전분은 DMT 2.86 nN과 실측 2.6 ± 0.8 nN이 가깝지만 Al은 입경별 pull-off와 수 배 차이 나며 AM–SE 이종 접착일이나 판가름 수는 검증하지 않았다 — Jallo et al. (Journal of Adhesion Science and Technology, 2011)

> slug `jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm` · DOI `10.1163/016942410X525623` · type `실험 + 접촉 이론 (무한희석 IGC, AFM 지형·입자–입자 pull-off, SEM, DMT 분산 점착력, granular Bond 수, 안식각; DEM 계산 없음)` · PDF `ea48dd90-2._Prediction_of_inter-particle_adhesion_force_from_surface_energy_and_surface_roughness.pdf` · digested `2026-11-30` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 전
>
> **원제**: Prediction of Inter-particle Adhesion Force from Surface Energy and Surface Roughness
> **저자 · 소속**: Laila J. Jalloᵃ, Yuhua Chenᵃ, James Bowenᵇ, Frank Etzlerᶜ and Rajesh Daveᵃ,* — ᵃ New Jersey Center for Engineered Particulates, New Jersey Institute of Technology, 138 Warren Street, Newark, NJ 07102-1982, USA; ᵇ Department of Chemical Engineering, The University of Birmingham, Edgbaston, Birmingham, B15 2TT, UK; ᶜ Boeringer-Ingleheim Pharmaceuticals, Inc., 900 Ridgebury Road, Ridgefield, CT 06877, USA. *Journal of Adhesion Science and Technology* **25** (4–5), 367–384 (2011), DOI `10.1163/016942410X525623` [인쇄 p.1–2; * 교신 Rajesh Dave].
> **이웃 카드 (링크만)**: [[capece2015]]
> **절대값 전이**: 안 된다 — Al 산화막·실란·실리카·전분의 동종 표면 접촉을 측정했으며, LPSCl–NCM 계면 접착일·국소 곡률·환경도, 압밀로 커지는 접촉면도 측정하지 않았다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**SE 탐침 AFM에 가져올 것은 힘의 숫자가 아니라 대조 방법이다.** 두 표면의 화학과 돌기 기하로 예측한 힘을, 입경을 아는 입자 탐침의 분리력과 독립적으로 견준다. 이 논문은 그 방법이 분말군을 구분한 경우뿐 아니라 같은 처리 효과가 개별 입자에서는 분명하지 않은 경우도 보여준다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 입자 반지름 대신 무엇을 넣는가? | DMT 분리력 크기 \(F_{\rm ad}=2\pi R^*\omega\). \(R^*\)는 돌기 접촉의 유효 곡률 반지름이고 AFM 높이 RMS로 **추정**한다. 실접촉 면적이나 끝 곡률을 직접 잰 값이 아니다. | [인쇄] p.4–6 §1.1, §2.3; 수치 재구성 §3-2 |
| 예측과 AFM이 실제로 얼마나 맞는가? | A1 미처리 Al은 DMT 12.9 nN에 AFM 47.3 ± 1.8 nN(10 µm), 9.0 ± 0.3 nN(6 µm). 실리카 코팅 전분은 2.86 nN에 2.6 ± 0.8 nN(15 µm). | [인쇄] p.12 Table 2; 힘 측정 RH 50–60%, p.7 |
| \(\gamma_{\rm AM}/\gamma_{\rm SE}\)만 알면 이종 점착력을 정할 수 있는가? | **아니다.** 일반식은 \(\omega_{12}=\gamma_1+\gamma_2-\gamma_{12}\). 논문의 수치 계산은 같은 표면의 \(\omega^{d}=2\gamma^{d}\)이다. 이종 계면 에너지와 이종 돌기 반지름이 따로 필요하다. | [인쇄] p.4–5 §1.1, p.6 Table 1; [카드 판정] §6 |
| 단입자 힘을 벌크 유동과 어떻게 견주는가? | 힘을 대표 입자 **무게**로 나눈 \(Bo_g\)와 미압밀 안식각(AOR)을 견준다. 같은 A1도 수평균경을 쓰면 \(Bo_g\approx2.1\times10^4\), 체적평균경을 쓰면 \(\approx1.3\times10^3\)이다. | [인쇄] p.13–18; [판독] p.14 Fig. 6(a,b), 로그축 약 ±0.04 decade |
| D3에 인용할 수 있는 증거는? | **동종 입자**의 분산 표면 에너지·거칠기 → DMT 예측 → 선별 입자 AFM → 벌크 순위라는 실험 사슬. 이종 쌍의 혼합·피복 전환 경계는 아니다. | [인쇄] p.6–17 Tables 1–3, Figs. 3–8; [카드 판정] |

⛔ **돌기 가정의 실험적 선례이지, RMS 높이에서 유일한 곡률이 정해진다는 증명은 아니다.** `0.31`은 [F]의 우리 쪽 판가름 수다. 이 논문의 측정값·적합계수·임계비가 아니다. AFM에서 입자 둘을 떼는 일도 성형체의 탈압 시험과 다르다.

## 0-1. ★ 고른 의도 대조

[F]의 의도: “표면 에너지 + 거칠기 → 점착력 예측을 AFM 으로 검증 (돌기 가정 근거 · 우리 SE 탐침 AFM 설계) · 이종기술 γ 비 (판가름 수 0.31) · D3 앵커 근거 (capece2015 가 인용)”. 후보 표에는 N-159 행이 없으며, 아래 대조는 queue 메모와 제공 원문 사이의 대조다.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 표면 에너지와 거칠기로 점착력을 예측하고 AFM으로 검증 | **채움 — 정확도는 재료·입경별** | 무한희석 IGC 40 °C, AFM 지형 500 × 500 nm², 동종 분말의 DMT. 독립 pull-off는 Al A1·A6·A7과 코팅 전분만. A2–A5는 직접 측정값이 없다. Al 10 µm의 실측/예측은 약 3.7–8.4배다. [인쇄] p.6–7, 12 Table 2; [카드 산술] §3-3 |
| 돌기 가정의 근거 | **채움 — 모형 가정으로** | SEM에서 A1과 A7의 표면 모양은 다른데 \(R_{\rm rms}\)는 16.7, 17.1 nm로 비슷하다. A1–A6 예측력은 같은 크기 돌기 둘의 환산반지름 \(R^*\simeq R_{\rm rms}/2\)로 재현된다. A7은 같은 산술로 재현되지 않는다. [인쇄] p.5–6, 10, 12–13; [카드 산술] §3-2 |
| SE 탐침 AFM 설계 | **일부 — 입자 탐침의 선례** | 캔틸레버와 기판 양쪽에 입자를 붙여 접근–후퇴, \(F=kx\). 소수 입자의 선별·정렬이 한계. 원 실험은 공기 중 RH 50–60% Al이지 SE 탐침–AM 기판 실험이 아니다. [인쇄] p.7 §2.4, p.15–16 |
| 이종기술 γ 비 · 판가름 수 0.31 | **없음** | p.4에 일반 계면식은 있지만 p.5–6과 Table 2에는 AM–SE 힘, 이종 결합 규칙의 검증, 임계비가 없다. Fig. 8의 비는 동일 표면의 **염기성/산성** \(K_d/K_a\)다. |
| D3 앵커 · `capece2015`가 인용 | **일부** | 원문에서 확인되는 앵커는 Tables 1–2의 **동종 분말 비교**. 뒤 논문의 인용 관계는 [F]의 메인 세션 기록이며, 그 카드의 인용 문구·수치·정본 파일명은 이 호출에서 대조하지 못했다. |
| Bond 수·안식각·산염기까지 추출 | **채움** | \(Bo_g\)의 대표경을 바꾼 Fig. 6, 개별 AFM과 비교한 Fig. 7, 극성 탐침 \(\Delta G_{\rm sp}\)의 Table 3 및 하강 가로축의 Fig. 8. AOR은 ASTM D6393-99, 세 관측 평균. [인쇄] p.7, 13–18 |

공통 조건: 자유 분말과 국소 접촉 시험이다. 누른 채/뺀 뒤 성형체 기공률, 성형 압력, 진밀도 기준은 해당하지 않는다. IGC 온도와 힘 측정 습도는 서로 다른 시험의 조건이다.

## 1. 한 줄 요약

표면 처리로 Al 분말의 미압밀 안식각과 DMT 추정 점착력이 함께 낮아졌지만, **비슷한 거칠기에서도 표면 화학에 따라 힘이 다르고, 같은 분말에서도 어떤 크기의 입자를 탐침으로 골랐는지에 따라 실측 분리력이 다르다** [인쇄 p.6 Table 1, p.12 Table 2, p.13–16; 판독 p.11 Fig. 4].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Laila J. Jallo · Yuhua Chen · James Bowen · Frank Etzler · Rajesh Dave | *Journal of Adhesion Science and Technology* 25 (4–5), 367–384 (2011) | `10.1163/016942410X525623` | 평균 입경 약 8–10 µm의 Al 분말: A1 미처리, A2–A6 실란 처리, A7 소수성 나노실리카 R972 코팅. 별도 비교군 = R972 0.5 wt% 코팅 옥수수전분 | 입자·벌크 실험 + DMT 접촉 이론. 입자계 수치모사 아님 |
    
서지 [인쇄 p.1–2], 시료 [인쇄 p.5–6 Table 1, p.15]. 표지의 “Published online: 02 Apr 2012.”와 권호의 출판년 **2011**을 구분한다. 코팅 전분의 0.5 wt%를 Al A7의 투입량으로 읽지 않는다.

## 3. 핵심 수치

### 3-1. 입자 크기, 분산 표면 에너지, AFM 거칠기

다음 두 표는 **[인쇄] p.6 Table 1**이다. 원 표의 mean particle size와 \(D_{50}\)은 다른 열이다. 저자는 p.13에서 A1·A7의 mean 값을 체적평균경으로 설명한다.

| 시료 | 표면 | mean (µm) | \(D_{10}\) (µm) | \(D_{50}\) (µm) | \(D_{90}\) (µm) |
|---|---|---:|---:|---:|---:|
| A1 | 미처리 | 9.4 | 5.1 | 8.4 | 14.7 |
| A2 | 실란 | 9.7 | 5.5 | 8.8 | 14.2 |
| A3 | 실란 | 8.2 | 4.1 | 7.9 | 13.1 |
| A4 | 실란 | 9.2 | 4.6 | 8.6 | 14.3 |
| A5 | 실란 | 9.1 | 4.2 | 7.9 | 14.8 |
| A6 | 실란 | 8.7 | 3.7 | 7.5 | 13.9 |
| A7 | 나노실리카 | 8.7 | 4.6 | 8.0 | 13.9 |

| 시료 | LW 분산 성분 \(\gamma^d\) (mJ/m²) | 동종 접착일 \(\omega^d\) (mJ/m²) | \(R_{\rm rms}\) (nm) | 거칠기 표준편차 (nm) |
|---|---:|---:|---:|---:|
| A1 | 123.0 | 246 | 16.7 | 11.2 |
| A2 | 19.9 | 39.8 | 4.7 | 3.3 |
| A3 | 28.8 | 57.6 | 10.2 | 2.9 |
| A4 | 23.0 | 46.0 | 9.6 | 4.4 |
| A5 | 30.9 | 61.8 | 8.8 | 3.7 |
| A6 | 31.4 | 62.8 | 8.1 | 3.2 |
| A7 | 26.7* | 53.4* | 17.1 | 11.7 |

\* **A7의 별표가 중요하다.** “Surface energy and work of adhesion of nano-silica (R972) respectively.” [인쇄 p.6 Table 1 각주]. 코팅한 Al 표면 전체에서 직접 구한 두 값이라고 단정하면 안 된다.

**관측과 해석.** 미처리 A1과 A7은 RMS가 비슷하고 분산 성분은 크게 다르다. A2는 실란군 중 RMS와 \(\gamma^d\)가 모두 가장 낮다. 저자는 실란층의 매끈함을 더 균일한 피복과 연결하고, A1–A7 비교에서는 에너지 차이를 주된 요인으로 본다 [인쇄 p.11, 13]. 피복 면적분율을 정량 측정하거나 화학과 기하를 독립적으로 바꾼 인과 실험은 아니다.

### 3-2. 돌기 DMT — `R`을 무엇으로 읽어야 표가 재현되는가

- [인쇄 p.4 §1.1 식 (1)] 분자 간격 \(z\), 평형거리 \(z_0\)에 대해 \(p_a(z)=(8\omega/3z_0)[(z/z_0)^{-9}-(z/z_0)^{-3}]\). 일반 접착일은 \(\omega=\gamma_1+\gamma_2-\gamma_{12}\).
- [인쇄 p.5 식 (2) 및 뒤 문단] Tabor 수 \(\mu_T=[16R\omega^2/(9K^2z_0^3)]^{1/3}\); \(R\)은 여기서 돌기의 곡률 반지름, \(K\)는 탄성 항이다. 인용한 구분은 \(\mu_T<0.1\) DMT, \(\mu_T>5\) JKR. 작은 곡률 반지름·낮은 표면 에너지·높은 탄성률이 DMT 쪽이다. **시료별 \(\mu_T\) 계산은 없다.**
- [인쇄 p.5 §1.1, p.12] \(F_{\rm ad}=n\pi R^*\omega\), \(n=2\) (DMT), \(3/2\) (JKR). 이 논문은 DMT에서 **LW 분산력**을 예측했다. 동종 \(\omega^d=2\gamma^d\); 산염기 분석을 이 식에 더하지 않았다.
- 원문의 기하 설명: “The characteristic radius of the root-mean-square value of surface roughness measurement was used as the estimate for the contact radius \(R^*\)” [p.5]. 따라서 **RMS 높이 → 특성 곡률 → 두 표면의 환산반지름** 중 어느 단계에서 반을 취하는지 표와 함께 읽어야 한다.

**[카드 산술]** 같은 반지름 \(r\)의 구형 돌기 둘이라 놓으면 \(1/R^*=1/r+1/r\), 즉 \(R^*=r/2\). \(r=R_{\rm rms}\)를 대입할 때 \(F_{\rm ad}[\mathrm{nN}]=\pi R_{\rm rms}[\mathrm{nm}]\,\omega^d[\mathrm{mJ/m^2}]/1000\). 이것은 표를 설명하는 **재구성**이며 저자가 명시한 별도 환산식은 아니다.

| 확인 | [카드 산술] p.6 Table 1 → p.12 Table 2 | 판정 |
|---|---|---|
| A1 | \(2\pi(16.7/2)(246)/1000=12.91\) nN. 반을 취하지 않으면 25.81 nN | [인쇄] 12.9 nN은 전자와 일치 |
| A2–A6 | 같은 산술로 0.588, 1.846, 1.387, 1.709, 1.598 nN | [인쇄] 0.6, 1.8, 1.4, 1.7, 1.6 nN과 반올림 범위에서 일치 |
| A7 | \(\pi(17.1)(53.4)/1000=2.87\) nN. 보고한 3.2 nN을 같은 식으로 얻으려면 \(r\simeq19.1\) nm | [인쇄] 3.2 nN과 불일치. 실제 사용한 A7 돌기 입력은 [미확인] |

### 3-3. ★ 예측 ↔ AFM 실측: Table 2 전체

**[인쇄] p.12 Table 2**, 측정법 p.7 §2.4. 모두 분리력의 **크기(nN)**. `—`는 표에 값이 없다는 뜻이다. AFM의 `±`가 무엇의 산포인지, 독립 탐침 수가 얼마인지는 명시되지 않았다.

| 시료 | DMT | AFM, 입경 10 µm | AFM, 입경 6 µm | AFM, 입경 15 µm |
|---|---:|---:|---:|---:|
| A1 | 12.9 | 47.3 ± 1.8 | 9.0 ± 0.3 | — |
| A2 | 0.6 | — | — | — |
| A3 | 1.8 | — | — | — |
| A4 | 1.4 | — | — | — |
| A5 | 1.7 | — | — | — |
| A6 | 1.6 | 13.5 ± 2.3 | 8.1 ± 0.9 | — |
| A7 | 3.2 | 15.3 ± 3.3 | 9.6 ± 2.0 | — |
| Cornstarch + 0.5% R972 | 2.86 | — | — | 2.6 ± 0.8 |

- **10 µm Al:** [카드 산술, Table 2] \(F_{\rm AFM}/F_{\rm DMT}\)는 A1 \(47.3/12.9=3.67\), A6 \(13.5/1.6=8.44\), A7 \(15.3/3.2=4.78\). 중심값 순위 A1 > A7 > A6는 예측과 같지만 A6·A7의 `±` 범위가 겹친다.
- **6 µm Al:** [카드 산술, Table 2] 같은 비는 A1 \(9.0/12.9=0.70\), A6 \(8.1/1.6=5.06\), A7 \(9.6/3.2=3.00\). 여기서는 미처리 A1과 코팅 A7의 중심값 순서조차 DMT와 같지 않다. 분말군 순위와 단일 입경의 모든 접촉 순위를 구분해야 한다.
- **전분:** [카드 산술, Table 2] \(2.6/2.86=0.91\). DMT 값이 AFM의 인쇄된 `±` 범위 안에 든다. 저자의 표현도 Al에는 “within an order of magnitude”, 전분에는 “agree very well”이다 [p.13].
- **비교 단위:** DMT 한 열은 분말을 대표하는 에너지·거칠기의 곱이다. 나머지 열은 크기를 골라 붙인 개별 입자의 힘이다. 예측 열을 해당 AFM 접점의 지형으로 계산했다고 읽으면 안 된다.

### 3-4. IGC — 분산 성분과 산염기 특성을 어떻게 갈랐나

**분산 성분.** [인쇄 p.7–8 식 (3), Fig. 1] 순 보유부피 \(V_n\)로부터 n-알케인 탄소 수 대 \(RT\ln V_n\)의 기울기 \(\Delta G_a^{\rm CH_2}\)를 구한다.
\[
 \gamma_s^d=\frac{1}{4\gamma_{\rm CH_2}}
 \left(\frac{\Delta G_a^{\rm CH_2}}{N a_{\rm CH_2}}\right)^2,\qquad
 a_{\rm CH_2}=6\ {\rm Å}^2,\quad \gamma_{\rm CH_2}=36.8-0.058T(^{\circ}{\rm C}).
\]
\(N\)은 아보가드로 수. **[판독 p.8 Fig. 1]** C5·C6·C7·C8의 \(RT\ln V_n\)은 차례로 약 7.1, 9.3, 11.7, 13.6 kJ/mol(세로 큰 눈금 5 kJ/mol, 점 중심 보간 ±0.2 kJ/mol). 약 \( (13.6-7.1)/(8-5)=2.2\) kJ/mol/추가 탄소 [카드 산술]. 이 예시 직선을 특정 A 시료의 기울기로 지정하지 않았다.

**특이 상호작용.** [인쇄 p.8–9 식 (4)–(9)] 분자 그래프의 원자·결합 가중 거리행렬 → Wiener 지수 \(W\) → \(\chi_\tau(W)=1.8789W^{0.3271}\). 같은 지수에서 극성 탐침의 \(RT\ln V_n\)와 알케인 기준선 사이의 **수직 차**가 \(\Delta G_{\rm sp}\)다. Fig. 2 가로축의 “Topographical index”는 이 **분자 지수**이지 입자의 AFM 지형 지수가 아니다. Gutmann 전자수용수 \(AN^*\)·전자공여수 \(DN\)를 써서
\[
 \Delta G_{\rm sp}/AN^*=(DN/AN^*)K_a+K_d
\]
의 기울기로 산성도 \(K_a\), 절편으로 염기성도 \(K_d\)를 얻는다.

**[판독 p.9 Fig. 2]** \((\text{지수}, RT\ln V_n\,[\mathrm{kJ/mol}])\)는 DCM ≈(2.6, 7.0), DEE ≈(3.2, 9.1), chloroform ≈(4.8, 9.9), THF ≈(4.8, 11.8), toluene ≈(6.3, 13.0). 알케인 기준점은 C5 ≈(5.0, 7.1)에서 C8 ≈(8.0, 13.6)까지다. 양 축 눈금 간격 2, 보간 오차 각각 약 ±0.1, ±0.2 kJ/mol. DCM 위치의 기준선은 약 2 kJ/mol로 수직 차는 약 5 kJ/mol이다. Toluene은 그림에 표시되지만 Table 3의 정량 비교 탐침에는 없다.

**[인쇄 p.16 Table 3] 극성 탐침의 \(\Delta G_{\rm sp}\) (kJ/mol)**

| 탐침 | A1 | A2 | A3 | A4 | A5 | A6 | A7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| DCM | 10.67 | 2.79 | 6.33 | 5.90 | 6.80 | 6.57 | 5.84 |
| DEE | 10.50 | 0.58 | 1.94 | 0.71 | 2.51 | 1.34 | 0.87 |
| THF | 12.72 | 0.85 | 2.45 | 1.99 | 3.46 | 2.59 | 2.25 |
| Chloroform | 15.01 | 3.33 | 5.78 | 5.27 | 7.17 | 5.82 | 5.85 |

**관측:** 처리군은 A1보다 각 탐침의 특이 상호작용이 약하다. 처리군 안에서는 산성 탐침 DCM·chloroform에 대한 값이 염기성 탐침 DEE·THF보다 크다. **저자 해석:** 처리면은 Lewis 염기(전자 공여체) 쪽이고, A1은 표층 알루미나에 맞는 양쪽성이다 [인쇄 p.16–17]. \(\Delta G_{\rm sp}\)(kJ/mol)나 \(K_d/K_a\)(무차원)를 접촉일(mJ/m²)에 그대로 더할 수 없다.

### 3-5. 표면 관찰과 안식각 — 흐름 개선의 크기

- **[인쇄·관찰 p.10 Fig. 3]** (a) 미처리 표면의 간격 넓은 날카로운 특징, (b) 미세 실리카 입자가 분포한 표면, (c) 비교적 매끈한 실란 처리면, (d) 거의 구형인 원료 입자에 작은 입자들이 붙은 응집체. (a–c) 축척 100 nm·100.00 K X, (d) 1 µm·5.00 K X. (c)는 실란군의 대표 사진이라고만 하며 어느 A 시료인지 [미확인]. 이 사진만으로 접촉하는 돌기 수는 셀 수 없다.
- **[판독 p.11 Fig. 4]** A1 ≈60°, A2 ≈24.5°, A3 ≈28.5°, A4 ≈32.5°, A5 ≈29.3°, A6 ≈28.5°, A7 ≈51.5°(세로 20° 간격, 막대 윗변 보간 ±0.6°). 낮을수록 잘 흐른다. A1 → A7 → 실란군은 뚜렷하나 A3·A5·A6는 가깝다.
- **[인쇄 p.12 Table 2, Fig. 5]** DMT 힘의 가장 큰 값 A1 12.9 nN, 가장 작은 값 A2 0.6 nN, 중간 A7 3.2 nN. Fig. 5의 세로축은 로그(nN)다. 실란 중간군은 §3-3의 표 값으로 인용한다. A5·A6의 그림 막대 순서는 표와 다르다(§11).
- **[카드 산술]** A1/A7은 \(F_{\rm DMT}\)로 \(12.9/3.2=4.0\)배지만 안식각 차는 약 \(60-51.5=8.5^\circ\)다 [Table 2, Fig. 4]. **저자 해석:** A7의 처리 중 마모로 체적평균경 9.4 → 8.7 µm, 특히 수평균경 3.7 → 3.3 µm로 작아진 것도 유동 개선이 상대적으로 작은 이유일 수 있다 [인쇄 p.13]. 입경 감소는 보고값이고, 마모가 그 안식각 차이를 일으켰다는 것은 가능한 설명이다.

### 3-6. Bond 수 — 같은 힘이어도 어떤 무게로 나누는가

[인쇄 p.13–18] \(Bo_g=F_{\rm cohesion}/(mg)\). [카드 산술] 같은 밀도의 구형 대표 입자이면 \(mg=\rho\pi d^3g/6\); **분자는 돌기 척도, 분모는 입자 전체 척도**다. A1에서 수평균경과 체적평균경 사이의 분모 비는 \((9.4/3.7)^3=16.4\) [p.13]. \(D_{50}\)을 둘 중 하나로 임의 대체할 수 없다.

**[판독 p.14 Fig. 6]** 점 중심을 가로 로그축의 이웃 눈금 사이에서 보간(대략 ±0.04 decade), 세로 안식각은 20° 주눈금, 약 ±1°. `C`는 R972 코팅 전분. 예측력은 두 패널에서 같은 DMT 값이며 **분모만 바뀐다.**

| 시료 | (a) 수평균경 \(Bo_g\) ≈ | (b) 체적평균경 \(Bo_g\) ≈ | AOR ≈ |
|---|---:|---:|---:|
| C | 105 | 105 | 29° |
| A2 | 270 | 47 | 24.5° |
| A3 | 2,850 | 240 | 28.5° |
| A4 | 2,000 | 130 | 32.5° |
| A5 | 2,450 | 167 | 29° |
| A6 | 1,800 | 177 | 28.5° |
| A7 | 6,300 | 350 | 51.5° |
| A1 | 21,000 | 1,300 | 60° |

로그 추세선은 (a) \(Bo_g\sim10^2\)에서 ≈19°, A1의 가로 위치에서 ≈50°; (b) A2의 가로 위치에서 ≈19°, A1 위치에서 ≈57°다 [판독, 같은 눈금·오차]. **처리군 사이의 정성 순위**가 핵심이다. (b)에서 A4보다 A3의 \(Bo_g\)가 큰데 AOR은 더 낮다. 저자의 “one-to-one correspondence”를 시료별 엄밀한 단조 대응이나 다른 재료에도 통하는 AOR 환산식으로 인용하지 않는다.

**[판독 p.15 Fig. 7]** 세로 로그축 \(1\) decade 주눈금, 막대 윗변 보간 약 ±0.04 decade. 열 순서는 캡션의 범례와 본문 기준. 마지막 두 열은 한 분말의 평균경 두 가지가 아니라 **개별 입자 AFM**이다.

| 시료 | DMT 수평균경 | DMT 체적평균경 | AFM 작은 입자 | AFM 큰 입자 |
|---|---:|---:|---:|---:|
| A1 | ≈19,000 | ≈1,300 | ≈5,300 | ≈2,600 |
| A7 | ≈6,500 | ≈350 | ≈3,200 | ≈1,500 |
| A6 | ≈1,800 | ≈180 | ≈1,650 | ≈1,000 |
| 코팅 전분 | ≈110 | ≈110 | ≈95 | ≈100 |

전분은 수·체적평균경이 비슷하고 두 AFM 입자도 모두 약 15 µm여서 네 값이 약 \(10^2\)에 모인다 [인쇄 p.15–16; 판독 Fig. 7]. Al은 그렇지 않다. 저자는 벌크를 대표하고 큰 입자 AFM과 비교하기 위해 **체적평균경**을 권한다 [p.16–17]. 한편 Fig. 7의 Al AFM 막대에는 입경 표기와 무게 환산 문제가 남는다(§11). 힘을 인용할 때는 Fig. 7에서 역산하지 말고 Table 2를 쓴다.

### 3-7. 염기성/산성 비와 AOR

**[판독 p.17 Fig. 8]** 가로 눈금은 왼쪽부터 **12, 8, 4, 0으로 감소**, 세로축은 오른쪽 20° 간격이다. 점 중심의 \((K_d/K_a,\mathrm{AOR})\)는 A2 ≈(8.4, 24°), A4 ≈(3.8, 28°), A3 ≈(3.5, 29°), A5 ≈(3.2, 32.5°), A6 ≈(2.9, 28°), A7 ≈(2.5, 51.5°), A1 ≈(1.0, 60°); 보간 폭 약 ±0.15, ±1°. 가운데 시료명은 **Fig. 8의 근접 표지**를 따른 것으로 Fig. 4의 A4·A5와 대조할 때 주의한다. 그려진 선은 비 ≈8.4에서 ≈17°, 비 ≈1에서 ≈47°다. 즉 선이 오른쪽 위로 가도 **염기성/산성 비가 클수록 AOR이 낮은** 경향이다. 시료군 내 상관이지, 표면을 더 염기성으로 만들면 그 자체로 유동성이 개선된다는 단일 원인 검증이 아니다.

## 4. ★ 방법 — 무엇을 측정·계산했고 무엇을 하지 않았나

| 단계 | 시편 · 장치 · 조건 | 출력 · 근거 |
|---|---|---|
| 재료 구분 | Al 공급처 Naval Air Warfare Center, China Lake, California. A1 원료, A2–A6 methyltrichlorosilane 표면 처리, A7 Degussa 소수성 실리카 R972 건식 코팅. 전분은 Argo. 실란은 조건에 따라 한 번 또는 두 번 처리했으나 A 번호별 피복 횟수·피복률은 특정되지 않는다. | [인쇄] p.5–6 §2.1, p.15. A7의 에너지 대입값은 Table 1 각주 기준. |
| 형상 확인 | LEO 1530VP FESEM. Al stub에 양면 접착 carbon tape로 고정, **SEM용 시편에** 탄소 스퍼터 코팅. | [인쇄] p.6 §2.2, p.10 Fig. 3. 탄소 스퍼터층을 AFM 접촉면으로 읽지 않는다. |
| 거칠기 | MultiMode AFM / Nanoscope III, tapping mode, Veeco silicon probe. 입자를 양면 접착 carbon tape로 silicon wafer에 고정. “The root-mean-square surface roughness was obtained from the deviations from average height data over a 500 nm × 500 nm area.” | [인쇄] p.6 §2.3. 입자 전체 직경과 다른 **국소 창의 높이 RMS**. |
| 독립 분리력 | MultiMode AFM / Nanoscope IIIa. “The procedure involved mounting the aluminum particles onto a cantilever and a substrate using cyanoacrylate glue.” 접근–후퇴, 주변 RH 50–60%, 캔틸레버 휨 \(x\)와 스프링 상수 \(k\)로 \(F=kx\). | [인쇄] p.7 §2.4, p.12 Table 2. 실리콘 지형 탐침이 아닌 입자–입자 힘 측정. |
| 벌크 AOR | Hosokawa Powder Tester PT-N, ASTM D6393-99 “Bulk Solids Characterization by Carr Indices”. 180 s 운전, 시료에 맞는 진동률 선택, pin을 분말 사면에 평행하게 정렬. 각 값은 세 관측 평균. | [인쇄] p.7 §2.5. 진동률이 시료 간 동일했다고 단정할 수 없다. |
| IGC | Varian 3600, FID, 무한희석. 스테인리스 컬럼 길이 5 ft, 지름 2.16 mm, 충전량 약 5.0 g. He 약 20 ml/min, 250 °C에서 24 h 전처리, **측정은 40 °C**. methane, pentane–octane, DCM·DEE·THF·chloroform의 보유시간. | [인쇄] p.7 §2.6. 식 (3)과 Fig. 1은 분산 성분, 식 (4)–(9)와 Fig. 2는 산염기 특성. IGC 전처리를 다른 SE에 적용한 일이 아니다. |
| 계산·검증 | Table 1의 분산 성분·거칠기로 동종 DMT 힘을 계산. 선별 입자의 AFM 힘과 비교한 뒤 평균경별 \(Bo_g\)–AOR, \(K_d/K_a\)–AOR을 대조. | [인쇄] p.12–18. IGC 기울기·절편과 AOR 추세선 적합은 있으나, DMT의 힘을 AFM에 맞춰 역적합한 절차는 보고되지 않음. |

시편은 실제 입체 분말이다. 가압 금형, 충전 높이, 롤 지름, 벽 마찰 시편은 이 실험에 쓰이지 않았다. 계산은 접촉식 평가이지 운동 방정식을 푼 입자계가 아니다. 계산 입자 수, 격자·요소, 시간 간격, 병렬 비용은 해당하지 않는다.

**이 묶음의 네 질문**

1. **(i) 단단한 구·점접촉 DEM의 한계:** DEM을 수행하거나 그 한계를 직접 말한 문장은 **없다**. 인접하지만 다른 주장은 “real contact occurs only at the tips of the surface asperities” [p.4, 서론]이다. 이는 거친 분말의 **점착 길이 척도**에 관한 말이지 조밀 압축에서 DEM이 깨지는 겹침 기준이 아니다.
2. **(ii) 소성·큰 변형을 왜 계산하기 어려운가, 우회·비용은?** 설명·우회 계산 없음. “In the DMT zone of the spectrum, elastic deformation due to surface forces is negligible, whereas in the JKR zone of the spectrum, elastic deformation effects are significant” [p.5 §1.1]. 이 구분은 표면력에 의한 **탄성 변형**에 관한 것이다. 소성 압흔, 부피 보존 유동, 가공경화, 다접촉 계산비를 다룬 문장이 아니다.
3. **(iii) 2D인가 3D인가?** 실제 입자 표면의 높이 지도와 실제 입자 쌍·분말 더미를 측정했다. “Topographical images of the surface of the particles were obtained … in the tapping mode” [p.6 §2.3]. 지도 창은 면적을 갖지만 2D 압밀 모형이 아니다. 차원 간 전이에 관한 원문 주장은 없다.
4. **(iv) 압력을 뺄 때의 거동:** “The cantilever is approached and retracted from the substrate as described in [33].” [p.7 §2.4]. 후퇴 시 국소 pull-off는 측정했지만, 펀치 제거·성형체 springback·잔류 기공은 측정하지 않았다.

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.8, 알케인 탄소 수와 \(RT\ln V_n\); 기울기는 CH₂ 한 단위의 흡착 자유에너지 증분 | \(\gamma^d\)의 측정 근거. 힘에 맞춘 입력이 아님 |
| Fig. 2 · `fig_2.png` | p.9, 분자 지수에 대한 알케인 기준선과 탐침의 수직 편차 | 분산과 산염기 상호작용 분리. 지형 거칠기 축과 구분 |
| Fig. 3 · `fig_3.png` | p.10, 원료·실리카·실란 표면 확대 및 원료 응집체 SEM | 같은 RMS라도 표면 특징의 간격·모양이 다름 |
| Fig. 4 · `fig_4.png` | p.11, 미압밀 AOR. A1 최고, A7 중간, 실란군 낮음 | AFM과 독립인 벌크 관측량 |
| Fig. 5 · `fig_5.png` | p.12, 로그 세로축 DMT 분산 점착력. 실측 막대가 아님 | 시료군 순위와 Table 2 수치 대조 |
| Fig. 6 · `fig_6.png` | p.14, (a) 수평균경, (b) 체적평균경으로 계산한 \(Bo_g\)와 AOR | 힘을 바꾸지 않아도 분모가 무차원 수를 바꾸는 사례 |
| Fig. 7 · `fig_7.png` | p.15, 평균경별 DMT와 개별 입경별 AFM의 \(Bo_g\) | 입자 선별 효과·질량 환산을 Table 2와 함께 점검 |
| Fig. 8 · `fig_8.png` | p.17, 내림차순 \(K_d/K_a\) 가로축과 AOR | 산염기성 상관을 이종 물질 \(\gamma\) 비로 오인하지 않기 |

## 6. Post-processing ★

**원문의 처리 순서** [인쇄 p.5–9, 12–17]: 보유시간 → 순 보유부피 → 알케인 기울기 → \(\gamma^d\) → 동종 \(\omega^d\). 별도로 높이 지도 → \(R_{\rm rms}\) → 돌기 \(R^*\) 추정. 둘을 곱한 DMT 힘을 AFM 후퇴 시 캔틸레버 분리력과 비교한다. 힘을 대표 입자 무게로 나누고 나서 AOR에 대응시킨다. 극성 탐침 → \(\Delta G_{\rm sp}\) → \(K_d/K_a\) → AOR은 **별도의 분석 경로**다.

**우리 질문을 위한 식 — 어디까지가 논문이고 어디서부터 추가 가정인가?**

| 수준 | 관계식 | 필요한 정보 |
|---|---|---|
| 원문, 동종 분산 접촉 | \(F_{ii}^{d}=2\pi R_{ii}^*(2\gamma_i^d)\) | 같은 종류 표면의 분산 성분과 유효 돌기 반지름 [인쇄 p.5] |
| 일반 계면식의 적용 [카드 산술] | \(F_{\rm AS}/F_{\rm SS}=(R_{\rm AS}^*/R_{\rm SS}^*)\,\omega_{\rm AS}/\omega_{\rm SS}\), A = AM, S = SE. 같은 성분 체계에서 \(\omega_{\rm AS}=\gamma_{\rm A}+\gamma_{\rm S}-\gamma_{\rm AS}\) | DMT가 양 접촉에 적합해야 하고, 비를 만들려면 **비교할 접촉 쌍과 기하**를 먼저 지정해야 한다 [p.4–5] |
| 선택적 이종 분산 모형 [카드 제안, 원문에서 검증하지 않음] | 기하평균 결합 \(\omega_{\rm AS}^{d}=2\sqrt{\gamma_{\rm A}^{d}\gamma_{\rm S}^{d}}\)를 **별도 가설**로 채택할 때만 \(F_{\rm AS}^{d}/F_{\rm SS}^{d}=(R_{\rm AS}^*/R_{\rm SS}^*)\sqrt{\gamma_{\rm A}^d/\gamma_{\rm S}^d}\) | 서로 다른 표면의 돌기 반지름을 \(r_{\rm A},r_{\rm S}\)라 가정하면 \(R_{\rm AS}^*=r_{\rm A}r_{\rm S}/(r_{\rm A}+r_{\rm S})\). 높이 RMS를 각 \(r\)로 볼 수 있는지, 분산력만으로 충분한지는 이종 AFM으로 따로 검사 |

**[카드 판정]** 같은 \(\gamma_{\rm AM}/\gamma_{\rm SE}\)에도 돌기 기하나 계면 화학이 다르면 힘의 비가 다르다. 따라서 여기서 `0.31`을 도출하거나, \(\gamma\) 비·접착일 비·pull-off 비를 서로 같은 수로 간주할 수 없다. AFM 분리력에서 \(\omega_{\rm eff}=F/(2\pi R^*)\)를 역산할 수는 있지만, 그 값을 **같은 힘의 독립 예측 검증**으로 다시 쓰면 순환이다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 위치 · 조건 |
|---|---|
| 압밀 전 입자 접촉 입력 | [인쇄] Al \(\gamma^d\) 19.9–123.0 mJ/m², \(R_{\rm rms}\) 4.7–17.1 nm, p.6 Table 1. A7의 에너지는 R972 값. |
| 독립 힘 관측 | [인쇄] Al DMT 0.6–12.9 nN(전체 시료), AFM 중심값 8.1–47.3 nN(선별 시료·입경). p.7 §2.4, p.12 Table 2. |
| 벌크 결과 전 대조 후보 | 미압밀 AOR와 체적평균경 \(Bo_g\)의 시료군 순위. [판독] A2 ≈24.5°·47, A7 ≈51.5°·350, A1 ≈60°·1,300, p.14 Fig. 6(b), 판독 폭 §3-6. |
| 계산 분업에 해당하는 범위 | 단일 접촉의 분리력 추정과 분말 흐름 실험. 접촉망·퍼콜레이션·Furnas dip·힘 사슬·파괴 계산도, 소성 형상·부피 보존 공극 채움·변형률장·응력장 계산도 없음. 기공·Heckel도 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

아래 우리 수치의 출처는 **[B]의 랩 기준·계획**이고 논문 수치가 아니다. 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**는 고정 기준이다. 우리 DEM의 **18배 연화·\(E_{\rm eff}=1.35\) GPa**는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 포함한 유효값이지 입자 물성이 아니다. DEM Heckel \(P_y=138\) MPa, MPM \(E=1.53\) GPa·\(\sigma_y=0.30\) GPa·\(\nu=0.49\)와 나란히 놓을 Al 압밀·항복 값은 이 논문에 없다. 두 모델은 **각각 실험에만** 맞춘다. 이후 일치는 교차검증, 불일치는 모델 한계의 정량이다.

| 이름 | 이 논문이 주는 것 | 주지 않는 것 · 사용 경계 |
|---|---|---|
| 단계 0 · 결과 전 대조 항목 | 기공 연산자는 없지만, 접촉 측정에서는 **어떤 쌍·입경의 힘을 무엇으로 나눌지** 결과 전에 고정할 근거가 있다. A1의 \(Bo_g\)가 평균경 선택만으로 한 자릿수 이상 바뀐다 [p.13–14 Fig. 6]. | AOR을 기공률로 환산하지 않는다. 압밀 기공 판정 기준 없음. |
| 후보 D0 · 단계 5의 출발 분말 | 구형 입자 DEM의 점착 입력을 견줄 때, 입자 전체 반지름을 쓰는 예측과 국소 돌기 반지름을 쓰는 예측을 구분할 수 있다. 기준 관측은 독립 AFM pull-off [p.5, 12 Table 2]. | 미압밀 분말에 관한 간접 근거다. 복합 압밀 궤적·AM 하중 몫·가압 중 접촉면은 없다. |
| U3 · 조건 R2 중 **법선 분리만** | 접근–후퇴 시 개별 입자의 최대 인장 분리력이라는 관측량 [p.7 §2.4]. 힘 검증과 잔류 압흔 검증을 구분하는 데 쓴다. | 단단한 구–소성 블록 시험 자체가 아니다. 미끄럼 마찰·압흔·탄성 복원은 검증되지 않았다. |
| 흐름 밖: D3 · SE 탐침 AFM · 이종 점착 비교 | 같은 SE 탐침의 AM–SE와 SE–SE 분리력을 비교해 기하·표면 에너지에 기반한 예측 순위를 독립적으로 검사하는 설계 [카드 제안; 근거 p.5–7, 12, 16]. | 이종 \(\gamma\) 비의 임계값이나 피복·수송 결과는 원문에 없다. |
| **직접 근거 없음** — 단계 1·2·3·4·6·7; 후보 A′-0·A·A′·B·C·C′·M0; U0·U1·U2·U4·U5·U6; R1·R3·R4·R5·R6·R7 | 없음 | 메모리·해상도, 다물체 마찰, 큰 변형·항복, 가압/탈압, 압밀 보정값 수, 입자 경계 기억, 피복·수송·파괴를 다루지 않았다. |

## 9. 적용 인사이트

1. **분모가 있는 SE 탐침 시험을 설계한다.** [카드 제안] 같은 SE 탐침으로 AM 표면과 SE 대조 표면을 측정해 \(F_{\rm AM-SE}/F_{\rm SE-SE}\)를 정의한다. 탐침 지름, 두 표면의 국소 지형, 접근 하중·후퇴 속도, 환경을 짝별로 기록한다. 수분에 민감한 시료라면 호환되는 건조·불활성 조건을 사용하고 원 논문의 RH를 복사하지 않는다. 근거: 같은 A1도 선택한 입경에 따라 47.3과 9.0 nN이다 [인쇄 p.7, 12 Table 2].
2. **같은 접점 반복과 독립 입자 반복을 구분한다.** [카드 제안] 탐침별·기판 입자별·위치별 힘 분포를 보존하고 접착제 노출·정렬 이상을 기록한다. 한 탐침의 반복 곡선을 여러 독립 입자의 증거로 세지 않는다. 원문은 부착·정렬의 어려움과 소수 입자 선택을 명시한다 [p.15–16].
3. **예측과 측정을 분리한다.** [카드 제안] IGC의 \(\gamma^d\), 지형에서 정한 곡률 규칙, 이종 접착일 가정을 먼저 명시해 예측을 남긴다. 그 뒤 AFM과 힘의 비·순위·산포를 견준다. \(K_d/K_a\)는 분산 모델이 놓칠 수 있는 표면 화학을 살피는 별도 지표다 [p.5–9, Tables 1–3].
4. **힘과 무차원 수를 함께 보고한다.** [카드 제안] nN을 먼저 표로 두고 \(Bo_g\)에는 사용한 밀도·입경·평균 방식·어느 입자의 무게인지 적는다. 입경분포가 넓으면 수평균경과 체적평균경 결과를 병기한다. 이 절차라야 힘 자체의 변화와 무게 정의 변경을 구별할 수 있다 [p.13–17 Figs. 6–7].

## 10. 인용 가능 문장

다음은 원문 영어 문장 또는 그대로 떼어낸 구절이다. **주장과 증거 범위**를 함께 적었다.

| 위치 | 원문 | 인용할 때의 범위 |
|---|---|---|
| p.2 초록 | “For selected samples, the AFM was utilized for direct evaluation of the particle pull-off force.” | 모든 시료가 아니라 선별 시료 |
| p.3 서론 | “The deposits artificially generate nanoscale roughness, which can reduce the area of contact when two surfaces are in touch with each other.” | 기전 가설 |
| p.4 서론 | “real contact occurs only at the tips of the surface asperities” | 거친 표면의 국소 척도 |
| p.4 서론 | “The surface energy is considered to result from two components: a Lifshitz–van der Waals (LW) dispersion component and an acid–base component.” | 두 성분의 구별 |
| p.5 §1.1 | “The DMT model has been found to be valid for small particles, small surface energy, and high elastic modulus and the converse is true for the JKR model.” | 이론 선택 방향, 시료별 검정은 아님 |
| p.5 §1.1 | “In this work, the DMT model was employed to predict the LW dispersion force.” | 예측력의 성분을 한정하는 문장 |
| p.5 §1.1 | “In addition, the acid–base interactions were obtained using the topological indices of the probes.” | 산염기는 별도 분석 |
| p.7 §2.6 | “Inverse gas chromatography (IGC) at infinite dilution was used to obtain the surface energy of the powders.” | 무한희석 조건 |
| p.7 §2.6 | “All measurements were done at 40°C column temperature.” | IGC 컬럼 온도 |
| p.9 식 (9) 뒤 | “The values of \(K_a\) and \(K_d\) were obtained from the slope and intercept, respectively, of the plot of equation (9).” | 두 계수의 순서 |
| p.10 §3.1 | “The magnitude of the surface asperity will either increase or decrease the adhesion force depending on the true contact area between the particles.” | 거칠기 증가의 효과는 일방향이 아님 |
| p.11 §3.3 | “In other words, improved smoothness correlates with lower surface energy.” | 실란 처리군의 상관 |
| p.13 §3.3 | “although the visible surface roughnesses in Fig. 3(a) and 3(b) are very different, their \(R_{\rm rms}\) values are very comparable.” | RMS가 형상을 유일하게 정하지 않음 |
| p.13 §3.3 | “the surface roughness may be playing only a minor role in adhesion reduction while the dominating factor is the surface energies of these samples.” | A1–A7에 대한 저자 해석 |
| p.13 §3.3 | “the DMT as well as direct AFM measurements agree very well for the cornstarch powder, while they agree well within an order of magnitude for the aluminum powders.” | Al을 정밀 정량 일치로 인용하지 않음 |
| p.13 §3.3 | “the Bond number is defined as the ratio of cohesion force to the particle weight.” | 분모 정의 |
| p.15 §3.3 | “For the AFM measurements, few individual particles of 6 µm and 10 µm sizes were selected.” | 표본 대표성 |
| p.16 §3.3 | “there are difficulties involved with mounting a particle on a cantilever and substrate and making sure the particles are properly aligned during the AFM measurements.” | 부착·정렬 한계 |
| p.17 결론 | “the numerical values of the Bond numbers will differ over an order of magnitude depending on which average diameter is taken, the number average or volume average.” | 평균경 의존성 |
| p.17 결론 | “Therefore, it is suggested that the Bond number should be computed based on the volume average particle size.” | 저자의 벌크 비교 권고 |
| p.18 결론 | “the use of DMT model could provide a predictive rank ordering of the surface modified powders” | 결론의 대상은 처리군 순위 |

## 11. 주의/한계

**원문 내부 불일치·재현성 점검**

| 쟁점 | 대조 근거 | 카드에서 채택할 처리 |
|---|---|---|
| \(R^*\)의 해석과 A7 입력 | [카드 산술] p.5 설명과 Tables 1–2: A1은 \(R^*=R_{\rm rms}/2\)로 12.91 nN, A7은 같은 방법으로 2.87 nN인데 표는 3.2 nN(§3-2). | A7은 **보고값 3.2**를 인용하고 재계산과 구분. 실사용 돌기 크기를 추정값으로 덮어쓰지 않음. |
| A5·A6 예측력 순서 | [판독] Fig. 5 로그축 1–10 nN 사이 세눈금에서 A5 ≈1.6, A6 ≈1.75 nN(약 ±0.04 nN). [인쇄] Table 2는 각각 **1.7, 1.6** nN이고, Table 1 재계산도 1.709, 1.598 nN. | 정량 인용은 Table 2. 처리군의 큰 순위에는 영향 없음. |
| 큰 Al AFM 입경 표기 | [인쇄] Fig. 7 캡션 문장에는 “6 µm and 9 µm”, 같은 캡션의 범례 설명·p.15 본문·Table 2에는 6 µm와 **10 µm**. 약 9 µm는 별도로 DMT 체적평균경을 나타내기도 함. | 표의 힘은 **10 µm 열**로 기록. Fig. 7의 실제 질량 입력은 미확정. |
| AFM 힘 → \(Bo_g\) 환산 | [카드 산술] A1이 같은 밀도 구, Table 2 입경이라면 \(Bo_{10}/Bo_6=(47.3/9.0)(6/10)^3=1.14\). [판독] Fig. 7 막대는 약 \(2600/5300=0.49\) (§3-6). | 명목 입경·인쇄 힘만으로 AFM 막대가 재현되지 않는다. 실제 개별 질량·환산 내역 없이 원인을 확정하지 않음. |
| Fig. 8의 시료별 AOR | [판독] Fig. 4에서는 A4 ≈32.5°, A5 ≈29.3°; Fig. 8의 가까운 점 표지를 따르면 A4 ≈28°, A5 ≈32.5°(±약 1°). Fig. 6은 Fig. 4에 가깝다. | AOR은 전용 Fig. 4, \(K_d/K_a\) 경향은 Fig. 8 기준. 가운데 점의 이름을 임의 교정하지 않음. |
| 초록의 감소 배수·본문의 일대일 표현 | [인쇄] p.2 “two to three fold reductions in the Bond number.” [카드 산술·판독] Fig. 6(b)의 A1/A2는 약 \(1300/47\approx28\)배. A3–A4는 \(Bo_g\)와 AOR 순서도 엇갈림(§3-6). | 2–3배를 전 처리·전 분모에 적용하지 않는다. 벌크 결론은 **군별 정성 경향**. |

**전이의 한계.** DMT는 표면력에 의한 변형이 작은 극한이다. AFM은 주변 공기에서 측정했으며 모세관력 등 비분산력의 분리 실험은 없다. IGC 평균, 국소 높이 RMS, 소수 입자의 pull-off, 벌크 AOR은 서로 다른 표본을 본다. 동일한 수치 추세가 나와도 접촉면적이나 계면 자유에너지를 독립적으로 확인한 것은 아니다. AOR은 미압밀 유동 지표다. 압축 중 기공 폐쇄나 탈압 후 수송 성능의 대리값으로 사용할 수 없다.

## 12. 참고문헌 — 우리가 더 볼 것

아래 서지는 **[인쇄 p.19 참고문헌 글 층]** 그대로이며, 원문 목록에 없는 제목·DOI는 보충하지 않았다.

- [13] K. L. Johnson, K. Kendall and A. D. Roberts, Proc. Roy. Soc. London Series A 324, 301–313 (1971). — p.5의 JKR 분리력 계수와 탄성 접촉 가정.
- [14] B. V. Derjaguin, V. M. Muller and Y. P. Toporov, J. Colloid Interface Sci. 53, 314–325 (1975). — 이 카드의 DMT 분산 점착력 출발점.
- [20] Y. I. Rabinovich, J. J. Adler, A. Ata, R. K. Singh and B. M. Moudgil, J. Colloid Interface Sci. 232, 17–24 (2000). — p.4에서 거칠기로 실측력이 매끈한 접촉 예측보다 작아지는 근거로 인용.
- [31] V. M. Muller, V. M. Yushenko and B. V. Deryaguin, J. Colloid Interface Sci. 77, 91 (1980). — p.5의 Tabor 영역 구분이 의존하는 문헌.
- [33] M. Weth, M. Hofmann, J. Kuhn and J. Fricke, J. Non-Crystalline Solids 285, 236–243 (2001). — p.7에서 입자 AFM 접근·후퇴 절차를 위임한 원문.

## 13. [미확인] 목록

- A7 DMT 보고값에 실제 사용한 돌기 반지름·접촉 기하. 모든 시료의 개별 돌기 끝 곡률·간격 분포·접촉 수, RMS에서 곡률로 바꾸는 명시식.
- 시료별 \(K,E,\nu,z_0,\mu_T\) 실측값, 이종 \(\gamma_{12}\)·접착일·결합 규칙, AM–SE·SE–SE의 힘과 `0.31`의 원문 근거.
- AFM의 개별 탐침·기판 입경 짝, 독립 입자 수·접점 수·반복 곡선 수, \(k\) 값·보정법, 접근 최대 하중·속도·대기시간·후퇴 속도, 접착제 노출 점검, Table 2 `±`의 통계 정의. 주변 온도 수치.
- Fig. 7의 개별 무게·밀도·가중 방법, 모든 시료의 수평균경 표, AOR 추세선 계수·\(R^2\), 시료별 진동률과 Fig. 4 오차 막대 정의.
- A7의 코팅량·접촉점에서의 피복률, A2–A6 각각의 처리 조건 대응표, Fig. 1–2 예시 데이터의 시료명, Fig. 3(c)의 정확한 시료명.
- 금형·충전 높이·롤·벽 시편, 가압/탈압·진밀도 기준 기공·공극 채움·Heckel·압흔·수송은 연구 대상 밖. SI 없음.

## 🔗 관련 카드

- [[capece2015]] — [F]에서 이 논문을 인용하는 D3 이웃으로 지목. 연결 근거는 **Jallo의 Tables 1–2: 동종 분산 점착력과 AFM 분리력 대조**까지다. 뒤 카드의 2차 인용 문구는 제공되지 않아 일치·불일치 판정 보류.
- [F]의 중복 확인 기록에는 `mohammadijam2014`도 인용처로 적혀 있다. 후보 의도를 적은 이웃과는 구분한다. 같은 저자·같은 해의 다른 정본 카드 및 정본 목록 독립 확인: 정본 확인 못 함 (API).

<!-- 끝 보고
slug jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm · 카드 약 290줄 · 크롭 첨부로 본 8 / 안 본 3 · 손/재크롭 없음
INDEX_DEM 절 제안: 압밀 전 분말 점착 — 돌기 DMT·입자 탐침 AFM·granular Bond 수
서지: queue의 저자·제목·권호·쪽·DOI와 실질 차이 없음. 표지 온라인 2012, 권호 2011.
핵심: A1 DMT 12.9 nN ↔ AFM 47.3 ± 1.8 nN(10 µm); 코팅 전분 2.86 ↔ 2.6 ± 0.8 nN.
카드 문제: A7 산술, Fig. 5 중간 막대, Fig. 7 입경·질량 환산, Fig. 8 시료 표지, 초록의 감소 배수 범위. 이웃 카드 문구 미대조.
남은 [미확인]: A7 실사용 곡률·개별 AFM 질량/반복·이종 접착일. 못 한 것: 정본/참고문헌 쪽 그림 재대조·파일/git 작업.
comparison_vs_ours_DEM: 분리력은 접점 기하, Bond 분모는 전체 입경. Al 수치로 우리 모델을 맞추지 않음.
남의 카드 관련 줄 제안(capece2015): [[jallo2011_interparticle_adhesion_force_surface_energy_roughness_afm]] — 동종 돌기 DMT 예측 ↔ 선별 입자 AFM 원자료(Table 2).
의도 대조: 일부 (동종 예측·실측은 채움, 이종 판가름 수는 없음)
-->
- 이 논문을 인용한 카드 [메인 세션 연결 2026-11-30]: [`capece2015_multicomponent_granular_bond_number_cohesive_blend_flow_function`](capece2015_multicomponent_granular_bond_number_cohesive_blend_flow_function.md)
