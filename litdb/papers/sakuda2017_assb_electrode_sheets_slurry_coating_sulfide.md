<!-- digest 2026-11-30 · OpenAI API (3 순위 DEM 카드 기준) · slug `sakuda2017_assb_electrode_sheets_slurry_coating_sulfide`
본 카드(꼴): [E] `chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md`. 대상은 DEM 논문이 아니라 시트 제조·압밀·전기화학 실험이다.
쪽 표기: PDF p.1 = IOP 표지(광고 포함, 실험 근거에서 제외), p.2–6 = 인쇄 A2474–A2478 순서. SI 없음.
[인쇄] = 본문·캡션·그림 안 글자로 명시, [판독] = 첨부 그림의 눈금 또는 스케일바로 읽은 근삿값(오차는 판독 폭이지 실험 표준편차가 아님), [카드 산술] = 식을 밝힌 환산·계산, [카드 판정] = 활용 범위에 대한 판단, [미확인] = 받은 원문에 명시되지 않음.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png. Fig. 1은 추출기 번호 공백 경고와 별개로 첨부 및 p.3 쪽 그림에서 확인.
안 본 크롭: sch_1.png. Scheme 1 공정 순서는 PDF p.3 쪽 그림(크롭 아님), 조성·건조·가압 수치는 p.2–3 본문에서 읽음. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫). -->
# Li₃PS₄–SBS 자립 시트를 330·410 MPa로 성형하면 상대밀도 80·85%, 25 °C 이온전도도 0.1·0.2 mS cm⁻¹ — 제조압 두 점은 수송의 결과 전 대조에 쓸 수 있지만 측정 중 스택압 곡선은 아니며, 양극 반쪽 셀의 결합제 임피던스와도 별개다 — Sakuda et al. (Journal of The Electrochemical Society, 2017)

> slug `sakuda2017_assb_electrode_sheets_slurry_coating_sulfide` · DOI `10.1149/2.0951712jes` · type `실험 · 황화물 유리 전해질/복합전극 슬러리 코팅 · 시트 성형압–상대밀도–이온전도도 · 반쪽 셀 EIS 및 시트형 전 셀` · PDF `29cc68f1-4._All-solid-state_battery_electrode_sheets_prepared_by_a_slurry_coating_process.pdf` · digested `2026-11-30` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 전
>
> **원제**: All-Solid-State Battery Electrode Sheets Prepared by a Slurry Coating Process
> **저자 · 소속**: Atsushi Sakudaᵃᶜᶻ, Kentaro Kurataniᵃᶻ, Mari Yamamotoᵇ, Masanari Takahashiᵇ, Tomonari Takeuchiᵃ*, and Hironori Kobayashiᵃ — ᵃ Research Institute of Electrochemical Energy, Department of Energy and Environment, National Institute of Advanced Industrial Science and Technology (AIST), Ikeda, Osaka 563-8577, Japan; ᵇ Osaka Research Institute of Industrial Science and Technology (ORIST), Joto-ku, Osaka 536-8553, Japan. ᶜ Present address: Department of Applied Chemistry, Graduate School of Engineering, Osaka Prefecture University, 1-1, Gakuen-cho, Naka-ku, Sakai, Osaka 599–8531, Japan. ᶻ 교신 Sakuda·Kuratani; * Electrochemical Society Member. *Journal of The Electrochemical Society*, **164 (12)**, A2474–A2478 (2017), DOI `10.1149/2.0951712jes` [인쇄 p.2].
> **이웃 카드 (링크만)**: [[hayakawa2022]] · [[zhang2021]]
> **절대값 전이**: 안 된다 — Li₃PS₄ 유리와 SBS의 코팅 시트에서 제조압을 바꾼 실험이다. 무결합제 LPSCl 또는 NCM 복합 양극의 물성도, 하중을 유지한 상태에서 잰 σ(P)도 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**같은 조성의 SE 시트에서 제조압을 높인 쪽이 더 조밀하고 이온전도도도 높다.** 결과가 나오기 전에 견줄 외부 항목으로는 **성형압–상대밀도–σ의 짝**을 등록하고, 측정압·전극·두께를 모르는 이 두 값으로 모델을 맞추거나 압력 법칙을 정하지 않는다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 압력에 붙일 원자료가 있는가? | SE:SBS = 97:3 질량비. 코팅 상태 상대밀도 61%; 330 MPa 성형 → 80%, 1×10⁻⁴ S cm⁻¹; 410 MPa 성형 → 85%, 2×10⁻⁴ S cm⁻¹. σ는 모두 25 °C. | [인쇄] p.2 Experimental, 마지막 문단 |
| 무엇을 눌렀고 언제 쟀는가? | anisole 슬러리를 이형용 Cu에 코팅, 25 °C 건조, 가압, 박리. 저자는 σ를 **가압 성형한 자립 시트의 전도도**로 보고한다. 측정 셀에서 가한 하중, 무하중 유지 시간, 전극·주파수·저항 추출법은 쓰지 않았다. | [인쇄] p.2–3, Scheme 1; 측정 세부 [미확인] |
| Fig. 4로 시트 σ 측정법을 보충할 수 있는가? | **없다.** Fig. 4의 분리층은 무결합제 분말 압축 펠릿이다. 비교 대상은 양극 결합제이며, 분리층 저항 \(R_\mathrm{SE}\)와 양극 귀속 저항 \(R_\mathrm{PE}\)를 구분했다. | [인쇄] p.3–5, Fig. 4 |
| 실제 전 셀에서도 시트가 작동하는가? | Al/양극/자립 SE/음극/Cu 적층. 초기 충·방전 159/114 mAh g⁻¹-NCM. 약 155 Wh kg⁻¹는 **양극층+SE층+음극층 질량 기준**으로 집전체·외장은 제외했다. | [인쇄] p.3, p.5–6, Fig. 7–8 |

⛔ **330·410 MPa는 서로 다른 성형 조건이다.** 같은 시편을 연속 가압한 궤적, 탈압 곡선, 전 셀 운전압, 순수 분말의 Heckel 곡선 중 어느 것으로도 바꿔 읽지 않는다. p.1 표지 광고의 압력 범위는 이 연구와 무관하다.

## 0-1. ★ 고른 의도 대조

후보 표 밖 N-161, `p3_wishlist #5`의 의도: “황화물 SE 시트 σ 0.1 (330 MPa) → 0.2 mS cm⁻¹ (410 MPa) = 시트 σ 의 압력 의존 … 결과 전 대조의 압력 축.” 아래의 ‘채움’은 원문이 그 문장을 뒷받침한다는 뜻이지, 우리 재료에 같은 수치를 적용할 수 있다는 뜻이 아니다.

| 의도의 문장·요청 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| “0.1 (330 MPa) → 0.2 mS cm⁻¹ (410 MPa)” | **채움** | p.2 [인쇄] 각각 1×10⁻⁴, 2×10⁻⁴ S cm⁻¹, 25 °C. [카드 산술] S→mS에 ×1000. 같은 p.2의 4×10⁻⁴ S cm⁻¹는 **분말 펠릿**이다. |
| “시트 σ의 압력 의존”을 결과 전 대조에 사용 | **채움 — 제조압 두 점으로 한정** | p.2 [인쇄] Li₃PS₄ 유리:SBS = 97:3, anisole, Cu에서 건조 후 가압·박리. 상대밀도 80→85%. 진밀도 분모, 측정 중 가압 여부, 오차 [미확인]. 방향과 시편 종류를 함께 보존한다. |
| 조건·측정법까지 같은 대조인가? | **일부** | 제조 이력·σ 측정 온도는 명시. 자립 시트 σ의 전극, 시편 기하, 임피던스 측정 조건, 탈압 직후인지 재가압 상태인지 [미확인]. p.3의 10 mV, 1 Hz–100 kHz는 **양극 반쪽 셀** 조건이다. |
| `hayakawa2022` · `zhang2021`의 2차 인용 | **제공된 숫자 일치 · 문맥 대조 보류** | [F]에 적힌 두 숫자·단위 환산은 p.2와 일치한다. 두 카드의 실제 문장·압력 정의·완전한 파일명은 제공되지 않아 개별 인용 정확성은 확인 못 했다. |
| 슬러리·두께·임피던스·반쪽/전 셀·분류도·공정도 | **조성·셀 결과·도식 채움 / 두께 일부** | 조성과 제조 p.2–3, Fig. 1 · Scheme 1; EIS·용량 p.3–6, Fig. 4–7. 독립 시트 정규 두께는 미기재. Fig. 7b의 10사이클 후 국소 단면 두께만 판독 가능(§3-5). |

## 1. 한 줄 요약

작은 Li₃PS₄ 유리 입자를 습식 밀링·체가름으로 얻어 전극과 자립 분리층을 따로 코팅했다. **분리층에서는 제조압에 따른 치밀화와 σ를**, **양극에서는 결합제–용매 조합에 따른 저항과 용량을** 비교한 뒤, SBS를 사용한 전 시트 적층 셀로 작동을 보였다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Atsushi Sakuda · Kentaro Kuratani · Mari Yamamoto · Masanari Takahashi · Tomonari Takeuchi · Hironori Kobayashi | *Journal of The Electrochemical Society* 164 (12), A2474–A2478 (2017) | 10.1149/2.0951712jes | 75Li₂S·25P₂S₅ (mol%) 유리(Li₃PS₄), LiNbO₃ 피복 LiNi₁/₃Co₁/₃Mn₁/₃O₂(NCM), 흑연, acetylene black(AB), 선형 SEBS·SBS | 실제 3차원 시편 제조·전기화학·단면 SEM; 입자 계산 없음 |

서지는 p.1 표지가 아닌 p.2 첫 논문 쪽의 제목·저자·머리글에서 확인 [인쇄]. 투고 2017-05-18, 수정본 접수 2017-08-07, 출판 2017-08-19. [F] 서지 메모와 실질적 차이 없음.

## 3. 핵심 수치

### 3-1. 자립 SE 시트: 제조압–밀도–전도도의 원자료

아래 상대밀도와 σ의 출처는 모두 **p.2 Experimental**이다. σ는 Fig. 4의 원호에서 역산한 값이 아니다.

| 시편·상태 | 제조압 | 상대밀도 \(D_\mathrm{rel}\) [인쇄] | 명목 공극분율 \(1-D_\mathrm{rel}\) [카드 산술] | σ(25 °C) [인쇄]; mS 단위는 [카드 산술] |
|---|---:|---:|---:|---|
| SE:SBS 97:3, as-coated | 프레스 전 | 61% | 100−61 = 39% | [미확인] |
| 같은 조성, pressed sheet | 330 MPa | 80% | 100−80 = 20% | 1×10⁻⁴ S cm⁻¹ = **0.1 mS cm⁻¹** |
| 같은 조성, pressed sheet | 410 MPa | 85% | 100−85 = 15% | 2×10⁻⁴ S cm⁻¹ = **0.2 mS cm⁻¹** |
| 같은 SE 분말의 압축 펠릿 | [미확인] | [미확인] | — | 약 4×10⁻⁴ S cm⁻¹ = **약 0.4 mS cm⁻¹** |

- [카드 산술, p.2] 두 성형 조건의 차는 **80 MPa**, 상대밀도 차는 **5%p**, σ의 비는 **2/1 = 2**. 펠릿 σ 대비 비는 각각 약 1/4, 1/2이나, 펠릿의 성형압·밀도가 없어서 같은 밀도에서 결합제만 뺀 효과가 아니다.
- \(1-D_\mathrm{rel}\)은 저자가 쓴 상대밀도의 여수다. SBS를 포함하는 골격의 기준 밀도와 산출 절차가 없으므로 **영상으로 분할한 기공 체적분율** 또는 **무결합제 SE의 기공률**과 같다고 판정하지 않는다. as-coated를 측정된 ‘0 MPa’ 점으로 만들지 않는다.
- **관측:** 성형압이 큰 시트의 \(D_\mathrm{rel}\)과 σ가 모두 높다. **저자 해석:** 결합제가 입자 사이 이온전도를 방해하고 실온 가압 소결도 방해해 충전밀도를 낮출 수 있다(p.3). **실험으로 분리하지 않은 것:** 접촉면적 증가, 결합제 분포 변화, 입자 변형 각각의 기여.

### 3-2. 슬러리·기재·활물질 로딩

고형분끼리의 **질량비**와 슬러리 전체의 **고형분 wt%**를 구분한다. [인쇄 p.2, Preparation of positive and negative electrodes and SE sheets; 로딩 p.5]

| 시트 | 건조 고형분의 질량비 | 결합제·용매 | 코팅 기재 · 로딩 |
|---|---|---|---|
| 양극 | NCM:SE:AB:결합제 = **70:30:3:3**; NCM에 LiNbO₃ 1 wt% 피복 | 선형 **SEBS + heptane** 또는 선형 **SBS + anisole**; 슬러리 고형분 약 65 wt% | Al 집전체; NCM 9.5 mg cm⁻² |
| 음극 | graphite:SE:AB:SBS = **58:42:1:3** | SBS + anisole; 고형분 약 65 wt% | Cu 집전체; 흑연 5.9 mg cm⁻² |
| 자립 SE | SE:SBS = **97:3** | SBS + anisole; 슬러리 고형분 [미확인] | **Cu 이형박**, 25 °C 건조 후 프레스·박리; Cu는 자립 시트에 남는 집전체가 아니다. |

SEBS = styrene ethylene butylene styrene copolymer; SBS = styrene butadiene styrene copolymer. 양극 비교에서는 **고분자와 용매가 함께 바뀐다**. 본문은 SEBS 시트가 취급하기 더 쉬웠다고 하나 인장강도 수치는 없다(p.4).

### 3-3. 양극 반쪽 셀 EIS — 판독할 원호와 판독하지 말아야 할 σ

**측정 대상 [인쇄 p.3–5, Fig. 4]:** 양극 시트/무결합제 SE 펠릿/Li–In. 최초 3.7 V vs. Li–In 충전 후(약 4.3 V vs. Li⁺/Li), 10 mV, 1 Hz–100 kHz. \(R_\mathrm{SE}\)는 분리층의 벌크+입계 저항, \(R_\mathrm{PE}\)는 양극에 귀속한 성분이다. 그림의 0, 1.5, 3 wt%는 **양극의 결합제 계열**이다.

**Fig. 4 판독법:** Nyquist 점의 시작·정점·다음 골을 가로축 \(Z'\), 세로축 \(Z''\)의 이웃 눈금 사이에서 읽었다. 원도는 위로 갈수록 \(Z''\)가 음수다. 아래 좌표는 **\((Z',Z'')\), Ω**. 원도 눈금 200 Ω, 삽입도 (a) 20 Ω, (b) 50 Ω. 오차는 원도 약 ±15–25 Ω, 삽입도 약 ±3–6 Ω [판독 p.5]. 등가회로 적합값이 아니다.

| 패널·계열 | 시작 → 원호 정점 → 골 또는 끝 [판독] | 의미 |
|---|---|---|
| Fig. 4a, 0 wt%, 삽입도 | 약 (152, 0) → (162, −7) → (173, −2); 꼬리가 \(Z'\) 약 187까지. 정점 부근 **10 kHz**는 [인쇄]. | \(R_\mathrm{SE}\) 뒤에 작은 원호만 있다. |
| Fig. 4a, SEBS 1.5 wt% | \(Z'\) 약 165에서 시작 → (350, −135) 부근 → (545, −40) 부근에서 다시 꼬리 | SEBS 투입 후 양극 성분이 수백 Ω 규모로 커진다. |
| Fig. 4a, SEBS 3 wt% | 약 (155, 0) → (390, −185) → (660, −60); 끝 약 (810, −115). 정점 부근 **1 kHz** [인쇄]. | 시작 절편의 이동보다 원호 폭 증가가 크다. |
| Fig. 4b, SBS 0 / 1.5 / 3 wt%, 삽입도 | 0%는 \(Z'\) 약 150→162(정점 \(Z''\) 약 −6)→175. 1.5%는 약 152→180(약 −16)→204. 3%는 약 148→180(약 −22)→210, 꼬리 끝 약 (253, −42). | SBS에서도 작은 원호 차이는 보이지만 같은 함량 SEBS에 비해 작다. ‘저항 0’이라는 뜻은 아니다. |

**저자 해석과 한계:** SEBS에서 무결합제와 정점 주파수까지 달라 NCM–SE 접촉면적 감소만으로 저항 증가를 설명하기 어렵다고 했다(p.4). \(R_\mathrm{PE}\)를 단일 계면의 고유 접촉저항으로, 약 150 Ω의 \(R_\mathrm{SE}\)를 자립 SE 시트 저항으로 대입할 근거는 없다.

### 3-4. 양극·음극 반쪽 셀과 전 셀 — 용량의 분모

| 대상 | 직접 보고한 용량·조건 | 검산·한정 |
|---|---|---|
| 양극 반쪽 셀, Fig. 5a,b | SEBS 121, SBS **158 mAh g⁻¹-NCM** 가역; SBS 약 **1.5 mAh cm⁻²**. 약 C/24, 30 °C [인쇄 p.4–5, Fig. 5]. | [카드 산술 p.5] 0.0095 g cm⁻² × 158 mAh g⁻¹ = 1.50 mAh cm⁻². 저자는 낮은 양극 저항과 더 높은 용량이 일관된다고 했다. |
| 흑연 음극 반쪽 셀, Fig. 6 | 초기 **방전(리튬 삽입) 322**, **충전(리튬 추출) 289 mAh g⁻¹-graphite**; 가역 면적용량 약 **1.7 mAh cm⁻²** [인쇄 p.5]. | [카드 산술 p.5] 0.0059 × 289 = 1.71 mAh cm⁻²; 추출/삽입 = 289/322 ≈ 89.8%. 이 비는 ‘이론용량 대비’가 아니다. |
| SBS 시트형 전 셀, Fig. 7a | 초기 **충전 159 / 방전 114 mAh g⁻¹-NCM**. 30 °C, 0.064 mA cm⁻²(약 C/24) [인쇄 p.5 본문·p.6 Fig. 7a]. | [카드 산술] 초기 방전/충전 = 114/159 ≈ 71.7%. 반쪽 셀의 가역용량 158을 전 셀 방전용량으로 쓰지 않는다. |
| 전 셀 질량당 에너지 | 평균 방전전압·용량 및 양극층+SE층+음극층 질량에서 **약 155 Wh kg⁻¹** [인쇄 p.5–6]. | 집전체·외장 제외. 셀 전체를 저울에 올린 질량당 에너지가 아니다. 각 층 실측 질량 및 평균 방전전압의 별도 숫자 [미확인]. |

**곡선 판독:** 아래는 각 첨부 크롭의 인접 눈금 사이 선형 보간 [판독]. 전압은 별도 표시가 없으면 **왼쪽 cell voltage**다. Fig. 5–6의 오른쪽 Li 기준 전위와 혼용하지 않는다. 용량 축 단위는 각 활물질당 mAh g⁻¹다.

| 곡선·위치 | 특징점 [판독] | 눈금·대략 오차 |
|---|---|---|
| Fig. 5a SEBS, p.5 | 충전은 초반 약 3.1 V에 올라가 완만해지고 1회 약 158, 2회 약 123에서 약 3.7 V에 닿는다. 방전은 약 3.6 V에서 시작, 100–110 부근부터 굽어 약 2.0 V로 끝난다. 두 방전선은 거의 겹친다(가역용량은 위 [인쇄] 값). | \(Q\) 눈금 50, ±3–5; 전압 1 V 눈금, ±0.05–0.1 V |
| Fig. 5b SBS, p.5 | 충전 끝 1회 약 179, 2회 약 160, 모두 약 3.7 V. 방전은 약 3.1 V의 완만한 구간이 SEBS보다 길며, 약 145 부근에서 굽어 약 2.0 V에서 끝난다. | 같은 눈금·오차 |
| Fig. 5b SBS 삽입도 | 약 1·5·6·20회에 각각 **155·145·126·116**. 5→6회 사이 전류를 0.064→0.13 mA cm⁻²(약 C/24→C/12)로 올렸다 [전류·율은 인쇄]. 같은 전류에서의 완만한 저하와 전류 변경 직후 단차가 구분된다. | 가로 2회, 세로 25, 용량 ±4 |
| Fig. 6 흑연, p.5 | 초기 삽입선은 약 1.7 V에서 출발, 용량 약 15에서 0 V 부근을 지나 약 −0.5 V의 긴 구간 뒤 약 −0.6 V로 끝난다. 추출선들은 약 260–280부터 급히 올라 약 0.85 V에서 끝난다. 1–3회 선이 저전위 구간에서 겹쳐 개별 분리는 어렵다. | 가로 50, ±5–8; 세로 1 V, ±0.07 V |
| Fig. 6 삽입도 | 1회 약 **275**, 2–3회 약 280, 5회 약 270–275, 6회 약 215, 20회 약 180. 0.064→0.13 mA cm⁻²(약 C/27→C/13) [인쇄]. 본문 초기 추출 289와 삽입도 첫 점의 관계는 §11. | 가로 2회, 세로 50, 용량 ±5–7 |
| Fig. 7a 전 셀, p.6 | 긴 충전선·짧은 충전선 모두 약 4.2 V에서 종료; 짧은 선의 끝은 약 115. 방전선은 약 4.1 V에서 시작해 \(Q\) 약 100에서 약 3.5 V로 굽고, 약 110–115에서 약 2.7 V에 닿는다. 충·방전선이 교차하는 범위는 약 40–55, 3.6–3.7 V. | **아래쪽** 용량 눈금 50, ±3–5; 전압 눈금 1 V, ±0.05–0.1 V. 초기 용량은 본문값 우선. |

### 3-5. 시트 두께 — 수치의 출처가 단면 한 장이다

- **[미확인]** 코팅 갭, 건조 직후 각 시트 두께, 330/410 MPa별 자립 SE 두께, σ 측정에 사용한 시편 두께. p.2의 “usually less than 10 μm”는 **박막형 전지 전극에 관한 서론**이다.
- **[판독 p.6, Fig. 7b]** 10사이클 후 단면의 100 µm 스케일바를 기준으로, 가운데 영역에서 층 경계 사이 수직 거리를 바 길이와 비교했다. Al·Cu 제외 **양극층 약 62 µm(±6), SE층 약 66 µm(±6), 음극층 약 90 µm(±7)**. 각각 바 길이의 약 0.62·0.66·0.90배다. 경계 굴곡과 위치 선택에 따른 판독 폭이며 평균±표준편차가 아니다.
- **관측과 해석:** Al/PE/SE/NE/Cu 층 구분은 남아 있고 단면은 비교적 조밀하다. 동시에 저자는 **전극 내부 활물질과 SE 분포는 여전히 불균일**하다고 명시했다(p.5–6). 국소 단면 두께를 압력별 독립 시트의 두께로 대체하거나 흑연층의 어두운 영역을 일괄 기공으로 세지 않는다.

## 4. ★ 방법

### 4-1. 입자 제조 → 세 종류 시트 → 두 종류 셀

| 공정 | 재료·장치·치수·조건 [인쇄] | 원문 위치·문장 |
|---|---|---|
| Li₃PS₄ 유리 분말 | Ar 글러브박스에서 배치당 결정 Li₂S 7.65 g(0.167 mol, Mitsuwa Chemicals), P₂S₅ 12.34 g(0.056 mol, Aldrich), 출발물질 약 20 g. heptane 용매·dibutyl ether 분산제; 밀봉 지르코니아 포트 500 mL, 지르코니아 볼 지름 2 mm·1000 g. 유성 볼밀 P-5, Fritsch, 250 rpm·20 h. | p.2 Experimental, p.4. “The solvent was heptane, and dibutyl ether was used as a dispersant.” (p.4) |
| 건조·체가름 | 용매 끓는점보다 높은 온도에서 건조. 100 mesh(개구 150 µm)로 회수할 때 수율 약 100%; SUS 25 µm 체 통과 후 약 90%. 기존 건식 밀링은 45 µm 체도 잘 통과하지 못하고 25 µm 체에서 수율 <10%. 평균 입도 <10 µm, SEM에서 대부분 <20 µm, 준구형(subglobular). | p.2–4, Fig. 2. “The SEM images show that most of the SE particles were smaller than 20 μm.” (p.3) 평균·‘대부분’·체 개구는 서로 다른 통계다. |
| 양·음극 | §3-2의 조성. 양극 slurry에 planetary centrifugal mixer 사용. 양극은 Al, 음극은 Cu에 슬러리를 코팅하고 건조. LiNbO₃ 피복 목적은 계면저항 저감. | p.2; Scheme 1a,b [판독 · 쪽 그림 (크롭 아님), p.3]. “Linear-type polymers were used as binders in this study.” (p.2) |
| 자립 SE | SE+SBS+anisole → 슬러리 → Cu 이형박 코팅 → 25 °C 건조 → 330 또는 410 MPa 가압 → 박리. 전극 시트 제조도와 달리 **가압·박리**가 공정에 명시된다. 자립 시트 성형 중 온도는 건조 온도와 따로 적지 않았다. | p.2; Scheme 1c [판독 · 쪽 그림 (크롭 아님), p.3]. “Anisole was used as the solvent.” (p.2) |
| 반쪽 셀 | 전극 시트+SE 분말 80 mg을 330 MPa·25 °C로 눌러 지름 10 mm 이층 펠릿. In 박·Li 박을 100 MPa로 부착, Li–In 상대전극. 양극 결합제 비교 시 분리층은 무결합제. | p.3–4. “Indium foil and lithium foil were then attached to the bilayer pellets by pressing at 100 MPa.” (p.3) |
| 전 셀 | 양극–자립 SE–음극을 적층하여 **330 MPa·25 °C**로 조립, 리드 부착·라미네이션 봉지. 전형적 flag cell의 양극/SE/음극은 탭 제외 각각 20×20/22×22/22×22 mm². 전기화학 시험용으로 각 층 지름 10 mm인 셀도 제작. | p.3. “The positive electrode, self-standing SE, and negative electrode sheets were stacked and pressed at 330 MPa and 25°C for cell construction.” |
| 표면·단면 | KEYENCE VE-9800 SEM, 자체 제작 기밀 챔버. 단면은 기밀 홀더가 달린 Ar ion beam cross-section polisher IB-9020CP(JEOL); Ar 글러브박스에서 이송, 약 8 h 연마, 6 또는 8 kV, Ar 3×10⁻³ Pa, 스테이지 ±30° 왕복. | p.3 Material characterization. “The stage was rocked by ±30° to ensure uniform etching.” |
| 전기화학 | 양극 EIS: Solartron SI 1260 또는 Hioki IM3590, §3-3의 최초 충전 후 측정. 충방전: Toyo System TOSCAT-3100 또는 Nagano BTS-2004, **30 °C**, 64 또는 127 µA cm⁻². 어떤 데이터에 어느 장비를 썼는지는 미지정. | p.3 Electrochemical characterization. “The applied voltage was 10 mV and the frequency range was from 1 Hz to 100 kHz.” |

**분류와 공정의 차이:** Fig. 1(p.3)은 무기 SE 전지를 **thin-film / bulk-type**, bulk-type을 **pellet-type / sheet-type**으로 나눈다. 이 연구의 *전 셀*은 sheet-type bulk cell이고, *전극 평가용 반쪽 셀*에는 펠릿 분리층을 썼다. Scheme 1은 셀 분류가 아니라 **각 시트를 만드는 순서**다. 두 도식을 함께 보면 Fig. 4와 Fig. 7이 같은 분리층의 시험이 아님을 알 수 있다.

### 4-2. 이 묶음의 네 방법 질문

| 질문 | 원문이 실제로 다룬 범위 |
|---|---|
| (i) DEM의 단단한 구·점접촉 한계를 말했나? | **아니다. 인용할 DEM 문장 없음.** “The morphology of the SE particle was thus subglobular.”(p.3)는 실험 입자의 형태 기술이지 구형 DEM의 가정이나 검증이 아니다. |
| (ii) 입자 소성·큰 변형의 계산 난점, 우회·비용은? | 계산하지 않았다. “They also reduce the packing density of the SE particles by disturbing the ‘room-temperature pressure sintering’ of the SE particles.”(p.3)의 주어는 결합제다. 이는 물리적 해석이며 소성 구성식·접촉법칙·수치 우회가 아니다. 입자 수·격자·시간 간격·맞춤값·계산 비용 해당 없음. |
| (iii) 2D인가 3D인가, 전이 근거는? | 실제 입체 시편의 전기화학 실험과 평면 SEM 단면이다. “A relatively dense cross-section is observed after such charge–discharge cycling.”(p.5). 한 단면을 3D 기공률·연결도로 바꾸는 연산자나 2D→3D 보정은 없다. |
| (iv) 압력을 뺄 때의 거동을 다뤘나? | “Upon coating the slurry on copper foil as the release sheet and drying at 25°C, the SE sheets were pressed at 330 MPa or 410 MPa and exfoliated from the release sheet.”(p.2). 박리·취급 가능한 시트는 얻었지만 탈압 경로, 스프링백, 탈압 전후 높이·잔류 기공을 측정하지 않았다. ambient-pressure 작동 언급(p.5)은 전 셀에 관한 별도 진술이다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.3 무기 SE 전지 분류: 박막형 대 벌크형, 후자를 펠릿형·시트형으로 구분 | 시트형을 박막형과 혼동하지 않고 전 셀·반쪽 셀의 기하를 명시 |
| Fig. 2 · `fig_2.png` | p.4 Li₃PS₄ 유리 입자의 저·고배율 SEM; 바 100·10 µm [인쇄] | 체가름한 준구형 분말의 출발 형태. 입도분포나 접촉면적 측정은 아님 |
| Fig. 3 · `fig_3.png` | p.4 (a–c) 가압 전 양극·음극·SE 광학상, (d–f) 대응 SEM(바 20 µm), (g,h) 펀칭·가압 후 원형·사각 자립 시트 | 표면과 자립성 확인. 사진만으로 두께·인장강도를 정하지 않음 |
| Fig. 4 · `fig_4.png` | p.5 (a) SEBS, (b) SBS 양극의 Nyquist 원도·삽입도; 결합제 0/1.5/3 wt% | \(R_\mathrm{SE}\)와 \(R_\mathrm{PE}\) 분리, 결합제–용매 조합 비교(§3-3) |
| Fig. 5 · `fig_5.png` | p.5 양극 반쪽 셀의 초기 두 사이클; (b) SBS 전류 변경·20사이클 삽입도 | 질량·면적 용량 대응 및 전류 변경 단차(§3-4) |
| Fig. 6 · `fig_6.png` | p.5 흑연/SBS 반쪽 셀 초기 곡선과 사이클 삽입도 | 삽입/추출 방향, 용량 분모, 전류별 구간을 분리 |
| Fig. 7 · `fig_7.png` | p.6 (a) 전 셀 전압–NCM 질량당 용량, (b) 10사이클 후 Al/PE/SE/NE/Cu 단면, 바 100 µm | 셀 수준 대조와 층별 국소 두께 판독(§3-4·3-5). 압력별 시트 두께는 아님 |
| Fig. 8 · `fig_8.png` | p.6 리드가 연결된 시트형 전 셀의 작동 사진 | 조립·작동 사례. 사진에 하중계·압력값·출력 측정은 없음 |

## 6. Post-processing ★

1. **밀도와 σ는 같은 행, 다른 열에 둔다.** 행 키는 `시편 / 결합제 / 제조압`; 측정 온도·측정압은 따로 둔다. p.2의 상대밀도에서 얻은 \(1-D_\mathrm{rel}\)에는 [카드 산술] 표지를 유지한다. σ의 압력 계수·임계압·Heckel 직선은 맞추지 않았다.
2. **저항 귀속을 유지한다.** Fig. 4의 가로 절편·원호 판독은 Ω 단위다. 자립 시트에 대해 \(σ=L/(RA)\)를 재현할 \(L,A,R\) 세트가 없다. 전극 반쪽 셀의 \(R_\mathrm{SE}\)와 10사이클 후 Fig. 7b의 \(L\)을 조합하면 시편이 바뀐다.
3. **곡선 분모·조건을 보존한다.** NCM 질량당, 흑연 질량당, 면적당, 세 층 질량당 값을 구분했다. Fig. 5b·6 삽입도에서 전류가 바뀌는 구간을 같은 율의 용량 열화로 세지 않는다. 본문 127 µA cm⁻² = 0.127 mA cm⁻² [카드 산술 p.3]; 삽입도의 0.13은 반올림 표기와 양립한다.
4. **단면 판독은 국소 길이까지다.** Fig. 7b의 인쇄된 스케일바와 층 경계로만 두께를 읽었다. 입자 상분할, 면적기공률→체적기공률, 토르투오시티 또는 압력별 접촉면 재구성은 하지 않았다. 사진·곡선이 반복 시료의 평균에 가까운지 극단인지 [미확인].

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 논문 쪽 비교 항목 | 값 · 원문 위치 · 조건 |
|---|---|
| 시작 상태 | 코팅·건조 SE:SBS 97:3, 상대밀도 61% [인쇄 p.2]. 느슨하게 부은 분말층 아님. |
| 압밀–수송 쌍 | (330 MPa, 80%, 0.1 mS cm⁻¹), (410 MPa, 85%, 0.2 mS cm⁻¹); 제조압·상대밀도·25 °C 시트 σ 순 [인쇄/단위환산 §3-1, p.2]. |
| 분말 참고선 | 펠릿 약 0.4 mS cm⁻¹, 25 °C [인쇄/단위환산 p.2]; 해당 펠릿의 압력·상대밀도 [미확인]. |
| 계면·구조의 간접 관측 | Fig. 4의 \(R_\mathrm{PE}\)는 양극 결합제–용매에 민감 [인쇄·판독 p.4–5]; Fig. 7b 단면은 10사이클 후에도 층이 유지되나 전극 내 분포 불균일 [인쇄 p.5–6]. |
| 압력 해제 | 제조 후 시트 박리 및 전 셀의 상압 작동 언급 [인쇄 p.2, p.5]. 탄성 회복량·하중 제거 중 전도도 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**비교의 기준:** 랩 기준은 순수 SE의 300 MPa 기공률 10–13%, LPSCl 진밀도 1.64 g cm⁻³로 고정한다([B]·[E], 이 논문의 값 아님). 문헌의 Li₃PS₄:SBS 시트는 330/410 MPa에서 명목 공극 20/15% [카드 산술 p.2]다. 재료·결합제·출발 충전 상태·밀도 분모·측정압이 달라 두 숫자로 랩 기준을 판정하지 않는다.

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 쓰는 경계 |
|---|---|---|
| **단계 0** | 결과 전 대조표에 `제조압`, `측정 중 스택압`, `박리 여부`, `밀도 기준`, `σ 측정 온도`를 분리할 실례. as-coated도 독립 상태로 보관(§3-1). | \(1-D_\mathrm{rel}\)를 3D 영상 기공 연산자의 검증값으로 쓰지 않는다. |
| **단계 4 · 후보 M0** | 결합제 함유 시트가 제조압과 함께 조밀해지는 두 종점. 동일 황화물 계열 안에서도 분말과 코팅체를 나눌 근거. | 느슨한 순수 SE 충전, 연속 압밀, Heckel 항복압 없음. 우리 DEM \(P_y=138\) MPa([B])와 대응하는 문헌 \(P_y\)가 없다. |
| **단계 5** | LiNbO₃-coated NCM/SE/AB/binder 복합 양극의 실물 조성 및 단면(§3-2·3-5). 조밀한 단면과 상의 불균일 분포가 공존할 수 있다. | 양극 자체의 압력별 기공률·AM 하중분담·재밍 없음. SE 단독 **층**의 80/85%를 양극에 붙이지 않는다. |
| **단계 6 · 조건 R4** | 성형→박리와 조립→운전을 구분해 기록하는 사례. 자립성은 탈압 뒤 취급 가능했다는 정성 근거. | 탈압량·잔류 변형·이력 곡선 없음. R4의 정량 시험으로는 못 쓴다. |
| **단계 7 · 후보 D0** | 접촉망 수송의 결과 전 대조: 같은 시트 조성에서 높은 제조압 쪽의 상대밀도·σ가 함께 증가. 별개 실험인 양극 \(R_\mathrm{PE}\)는 결합제 조합에 따라 크게 달라짐. | 접촉 수·면적·퍼콜레이션 지수·힘 사슬·파괴 미측정. σ로 접촉법칙이나 전도 계수를 역으로 맞추지 않는다. |
| **조건 R5 · DEM/MPM 분업** | DEM의 접촉망·수송 쪽에는 시트 σ 방향을, 두 모델 공통의 기공 쪽에는 상대밀도 방향을 외부 대조로 둔다. | 우리 DEM의 **18배 연화, \(E_\mathrm{eff}=1.35\) GPa**는 빠진 재배열·입계 미끄럼·미세 파괴를 묶은 유효값이다. MPM의 **\(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)**와 직접 비교할 입자 소성 형상·응력장·물성 자료도 없다([B], 문헌값 아님). 모델별로 실험에만 맞추고 서로에게 맞추지 않는다. 일치는 교차검증, 차이는 모델 한계의 정량이다. |
| **흐름 밖: 입도 설계·바인더 평가** | 목표 SE층 두께에 대해 최대입도를 제한한 뒤 체 통과 수율 확인; 같은 무결합제 분리층을 두고 양극 저항을 비교하는 시험 설계. | 입도 설계 지침은 해상도 규칙이 아니며, 고분자 효과는 용매 효과와 분리되지 않았다. |
| **직접 근거 없음** | 단계 1·2·3; 후보 A′-0·A·A′·B·C·C′; 단위 시험 U0–U6; 조건 R1·R2·R3·R6·R7 | 계산 메모리·접촉 회귀·격자 수렴·AM 운동/하중·미끄럼/분리 법칙·입자 경계 기억·소성 형상·AM 파괴 측정 없음. Furnas dip 및 MPM의 부피 보존 공극 채움도 검증하지 않았다. |

## 9. 적용 인사이트

1. **결과 전 대조 행을 두 줄로 고정한다.** `Li₃PS₄:SBS 97:3 | 제조압 | 상대밀도 | σ(25 °C) | 측정압 미상`으로 §3-1의 두 행을 그대로 기록한다. 압력 증가와 함께 밀도만 증가하고 계산 수송은 증가하지 않는다면, 접촉망이 밀도 변화를 어떻게 수송으로 연결하는지 점검할 수 있다. 수치 일치를 합격 기준으로 삼지는 않는다.
2. **저항 해석의 대조군은 한 층만 바꾼다.** Fig. 4처럼 분리층을 고정하고 양극 조합만 바꾸면 분리층 절편과 양극 원호를 구분할 수 있다. 단, 결합제 단독 효과를 알고 싶다면 이 논문에서 함께 바뀐 용매도 독립 통제해야 한다.
3. **얇은 층 설계에서는 평균 입도보다 큰 입자 꼬리를 먼저 본다.** 저자는 최대입도가 목표 SE층 두께 절반 미만이어야 한다고 제안했고, 25 µm 체에서 건식 <10% 대 최적화한 습식 약 90%의 수율 차이를 보였다 [인쇄 p.3–4]. 최대입도 기준·통과 수율·코팅 후 단면 두께를 별도 열에 둔다.
4. **박리 가능성·상압 작동·탈압 탄성회복을 별도 결과로 둔다.** Fig. 3g,h와 Fig. 8은 앞의 두 항목에 유용하다. 회복률을 구하려면 같은 시편의 가압 중 높이와 하중 제거 후 높이를 따로 재야 하는데 이 논문에는 없다.

## 10. 인용 가능 문장

다음은 관측·방법·해석·한계를 구분하는 짧은 원문 근거다. 단위·화학식의 위아래첨자와 PDF 줄바꿈만 정리했다.

| 용도 | 원문 | 위치 |
|---|---|---|
| 벌크셀의 구성 | “Bulk-type batteries consist of composite electrodes of an active material and SE particles with an SE separator layer.” | p.2 서론 |
| 펠릿형의 쓰임 | “Pellet-type batteries are useful to evaluate the performance of electrode materials and composite electrodes in all-solid-state cells.” | p.2 |
| 밀링 입자–펠릿 σ | “The lithium-ion conductivity of a powder-compressed pellet of the SE particles was ca. 4 × 10⁻⁴ S cm⁻¹ at 25°C.” | p.2 |
| 양극 배합 | “The weight ratio of NCM, SE, AB, and the binder was 70:30:3:3.” | p.2 |
| 음극 배합 | “The weight ratio for the graphite, SE, AB, and SBS was 58:42:1:3.” | p.2 |
| SE 배합 | “The slurry was prepared using the SE and SBS at a weight ratio of 97:3.” | p.2 |
| **밀도** | “The relative density of the as-coated SE sheet was 61%, increasing to 80% and 85% after pressing at 330 MPa and 410 MPa, respectively.” | p.2 |
| **전도도** | “The ionic conductivities of the self-standing SE sheets compressed at 330 MPa and 410 MPa were 1 × 10⁻⁴ S cm⁻¹ and 2 × 10⁻⁴ S cm⁻¹, respectively, at 25°C.” | p.2 |
| 저자 해석 | “Binders generally reduce the conductivity by hampering the ionic conduction between SE particles.” | p.3 |
| 해석의 한계 | “Binder effects are complex, and further detailed studies will be required on these.” | p.3 |
| 입도 설계 규칙 | “In order to obtain a homogeneous SE layer, the size of the largest SE particles should be less than half the target thickness of the SE layer.” | p.3 |
| 체가름 관측 | “Furthermore, ca. 90% of the SE particles passed through the 25 μm sieve.” | p.4 |
| EIS 대조군 | “A powder-compressed pellet prepared without a binder was used as a solid electrolyte separator to compare the effect of the binders on the impedance of the positive electrodes.” | p.4 |
| 저항 귀속 | “The resistance attributable to the SE separator layer was denoted as RSE, which includes the bulk resistance and grain boundary resistance of the solid electrolyte separator layer.” | p.4 |
| 저항–취급성 비교 | “In our process, the combination of SBS + anisole showed a lower resistance than that of SEBS + heptane, although the sheets prepared using SEBS binder were easier to handle than those prepared using SBS binder.” | p.4 |
| trade-off는 해석 | “It seems that the mechanical strength and ionic conductivity of the membrane are in a trade-off relationship.” | p.4 |
| 양극 면적용량 | “The areal loading of NCM was 9.5 mg cm⁻² and the areal reversible capacity of the sheet was ca. 1.5 mAh cm⁻².” | p.5 |
| 음극 면적용량 | “The areal loading of graphite was 5.9 mg cm⁻² and the areal reversible capacity of the sheet was ca. 1.7 mAh cm⁻².” | p.5 |
| 전 셀 용량 분모 | “The initial charging and discharging capacities were 159 and 114 mAh g⁻¹ per weight of NCM.” | p.5 |
| 운전압에 관한 한정 | “The cell was able to operate even at ambient pressure, although high pressures are currently necessary to achieve the optimum cell performance.” | p.5 |
| 잔류 불균일 | “The cross-sectional SEM image shows that the electrode and SE were still inhomogeneously distributed on the electrode sheets.” | p.6 |
| 두께 한계·후속 제안 | “Moreover, the solid electrolyte layer in our cell was not thin enough for optimal performance.” / “Over-coating the SE layer on the electrode sheets should be an effective approach to achieving thinner solid electrolyte layers.” | p.6 |

## 11. 주의/한계

- **제조압은 시험압이 아니다.** 자립 시트 성형, 반쪽 셀 이층 성형, Li/In 부착, 전 셀 적층, 전기화학 측정은 별도 단계다. 상압 작동이 가능했다는 문장만으로 Fig. 7a의 전 곡선이나 시트 σ가 상압 측정이라고 단정할 수 없다.
- **원문 내부 불일치 — 음극 초기값의 본문–삽입도 차이.** p.5 본문 초기 추출은 289 mAh g⁻¹ [인쇄], Fig. 6 삽입도 첫 가역점은 약 275±7 mAh g⁻¹ [판독, 250–300 눈금 사이]. [카드 산술] 중심값 차 \(289-275≈14\) mAh g⁻¹. 본곡선과 사이클 삽입도가 동일 시편·동일 런인지는 미기재이므로 오기로 단정하지 않는다. 초기값은 본문, 사이클 경향은 삽입도로 따로 인용한다.
- **결합제 함량 분모:** p.2 양극 70:30:3:3에서 전체 고형분을 분모로 잡으면 [카드 산술] \(3/(70+30+3+3)=2.83\%\). Fig. 4의 명목 “3 wt%” [인쇄]와 정확히 같은 정의라고 쓰지 않는다. 반올림 또는 기준질량 차이가 가능하다. 반면 자립 SE의 97:3은 고형분 합이 100이다.
- **서로 다른 성능 기준:** p.5의 음극 “ca. 90% of the theoretical capacity”에는 이론 기준값이 따로 적혀 있지 않다. §3-4의 추출/삽입 효율과 바꾸지 않는다. Fig. 5–6의 전류 변경 직후 감소분 전체를 열화로 보거나, 반쪽 셀 로딩을 전 셀 질량 산정에 그대로 재사용하지 않는다.
- **기전은 미분리:** 결합제의 이온 차단·충전 방해 및 강도–전도도 절충은 저자 해석이다. 동일 밀도에서 결합제 유무만 바꾼 σ, 인장강도, 접촉면적, 입자 항복 측정은 없다. 전 셀은 저율에서도 반쪽 셀보다 가역용량이 낮고, 저자는 율 성능·전극 내 불균일·지나치게 두꺼운 SE층을 후속 개선점으로 든다(p.5–6).
- **두께·밀도 오차:** 10사이클 후 한 단면은 제조 직후 시트 두께나 3D 기공의 통계가 아니다. 압력별 σ·상대밀도의 반복 수·오차막대가 없어 두 점의 관측 방향 이상으로 일반화하기 어렵다.

## 12. 참고문헌 — 우리가 더 볼 것

p.6(A2478) 참고문헌 쪽 그림 대조. 아래 항목은 원문 목록에 제목·DOI가 없어 그대로 생략했다.

| 원문 번호 · 서지 | 원문이 가리키는 이유 |
|---|---|
| 18. A. Sakuda, A. Hayashi, and M. Tatsumisago, Sci. Rep., 3, 2261 (2013). | p.3–4의 황화물 **room-temperature pressure sintering** 및 냉간 가압 저저항 펠릿 해석의 직접 출처. 압밀·접촉 측정이 실제로 무엇인지는 원 논문 확인 필요. |
| 9. A. Sakuda, A. Hayashi, T. Ohtomo, S. Hama, and M. Tatsumisago, J. Power Sources, 196, 6735 (2011). | p.3, p.6의 SE 입도와 복합전극 내 미세 SE 분산·치밀층 형성 근거. |
| 19. A. Sakuda, T. Takeuchi, and H. Kobayashi, Solid State Ionics, 285, 112 (2016). | p.6에서 ref. 9와 함께 인용한 미세 SE 분산·활물질 피복의 선례. 피복과 접촉망 수송의 직접 측정 여부는 미확인. |

## 13. [미확인] 목록

- 자립 SE σ의 측정 장치·AC/DC 방식·전극 재료·차단 여부·주파수·진폭·저항 추출법·유효 면적·두께·측정 중 스택압·탈압 후 경과 시간.
- 상대밀도의 기준 진밀도·결합제 포함 계산식·질량/부피 측정법·가압 중과 탈형 후의 구별. 시트 및 σ 참고 펠릿의 반복 수·표준편차, 참고 펠릿 제조압.
- 독립 전극·SE 시트의 도포 갭·건조 두께·성형압별 두께, 양·음극 건조 온도·시간, SE 슬러리 고형분 및 분산제 양.
- 시트 프레스 장치·금형/벽 재질·실제 내경·초기 충전 높이·속도·유지 시간·탈압 속도·스프링백. 명시 치수는 반쪽 셀 **시편** 지름 및 전 셀의 평면 치수다. 롤 프레스 사용이나 롤 지름은 보고되지 않았다.
- Fig. 7a의 운전압, flag형/원형 중 곡선·단면에 사용한 개별 시편, 대표성, Fig. 6 본곡선과 삽입도의 시편 동일성, 에너지 산출에 쓴 개별 층 질량.
- 이차 인용 카드의 전문·정확한 파일명·같은 저자/해의 다른 카드와의 직접 대조는 정본 확인 못 함 (API).

## 🔗 관련 카드

- `hayakawa2022` · `zhang2021` — [F]가 지목한 후속 인용. 연결할 때 **Li₃PS₄:SBS = 97:3의 제조압별 자립 시트 σ**라고 쓴다. 제공된 수치와 원문 사이에 차이 없음. 각 카드 문구의 측정압 정의는 정본 확인 못 함 (API).
- [F]의 `lee2024`는 중복 확인 메모에서만 언급된 인용이다. 이번 선정 근거 카드로 추가하지 않는다. 같은 Sakuda 이름의 다른 논문과 합치지 않는다.

<!-- 끝 보고
slug sakuda2017_assb_electrode_sheets_slurry_coating_sulfide · 카드 약 240줄
크롭 첨부로 본 8 / 안 본 1(Scheme 1은 p.3 쪽 그림); 손·재크롭 없음
INDEX_DEM 절 제안: 실험 대조 / 황화물 SE 시트 제조압–상대밀도–이온전도도
원문과 달랐던 서지 없음 · 핵심: 330 MPa→80%·0.1 mS cm⁻¹, 410 MPa→85%·0.2 mS cm⁻¹(25 °C); 전 셀 방전 114 mAh g⁻¹-NCM
카드 문제: 제공 2차 인용 숫자 일치, 카드 전문 미대조; 원문 Fig. 6 삽입도 첫 점과 본문 초기 추출값 차이
남은 [미확인]: σ 측정압·전극/기하, 상대밀도 분모, 독립 시트 두께 · 못 한 것: 정본 조회·파일 쓰기·재생성·커밋·push(API)
comparison_vs_ours_DEM: Li₃PS₄:SBS 97:3의 제조압 두 점을 외부 대조로만; 측정 중 스택압 미상
남의 카드에 넣을 줄: [Sakuda 2017](sakuda2017_assb_electrode_sheets_slurry_coating_sulfide.md) — 자립 시트 σ의 원출처(제조압별, 25 °C)
의도 대조: 채움 (성형압 두 점의 결과 전 대조에 한함)
-->
- 이 논문을 인용한 카드 [메인 세션 연결 2026-11-30]: [`hayakawa2022_high_shear_mixer_dry_mixing_ncm523_lpscl_composite_cathode`](hayakawa2022_high_shear_mixer_dry_mixing_ncm523_lpscl_composite_cathode.md)
- 이 논문을 인용한 카드 [메인 세션 연결 2026-11-30]: [`zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane`](zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane.md)
