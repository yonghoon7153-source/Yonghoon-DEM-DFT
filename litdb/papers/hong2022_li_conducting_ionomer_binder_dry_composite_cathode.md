<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `hong2022_li_conducting_ionomer_binder_dry_composite_cathode`
본 카드([E], 형식·깊이): chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 대상은 DEM 논문이 아니라 건식 복합 양극 실험이다.
쪽: 본문 PDF p.1–9 = 인쇄 1092–1100 (1091 + PDF 쪽); SI PDF p.1–20 = 인쇄 S1–S20. 아래 p.는 본문 PDF 쪽, S쪽은 SI 인쇄 쪽이다.
[인쇄] = 본문·SI·표·캡션·그림 안 글자; [판독] = 첨부 크롭에서 눈금 사이를 눈으로 보간한 근사값(방법·오차는 해당 표); [카드 산술] = 식을 밝힌 환산; [미확인] = 받은 본문·SI에 보고되지 않은 항목. 관측, 저자 해석, 카드 판단을 구별한다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S8.png, fig_S9.png, fig_S10.png, fig_S11.png, fig_S12.png (17장).
안 본 크롭: tab_S1.png (1장); Table S1은 SI S16의 PDF 표 글에서 읽었다. 추출기 번호 공백 경고와 달리 Fig. S5·Fig. S10은 각각 S10·S15에 있고 첨부 크롭도 보았다. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫).
-->
# 건식 NCM–Li₆PS₅Cl 양극에서 PTFE를 같은 질량의 Li⁺ 전도성 이오노머로 바꾸면 저율 용량 차이는 작지만 300회 후 접촉과 용량의 차이는 크다 — 단면·절삭력·이온 수송을 함께 본 실험이지 압밀·탈압 곡선은 아니다 — Seung-Bo Hong 외 · ACS Energy Letters · 2022

> slug `hong2022_li_conducting_ionomer_binder_dry_composite_cathode` · DOI `10.1021/acsenergylett.1c02756` · type `실험 · 무용매 건식 혼합/냉간 성형 · 황화물계 전고체전지 복합 양극 · 전기화학/단면/기계 시험` · PDF `3cc6fc5c-98._All-Solid-State_Lithium_Batteries_Li_Conducting_Ionomer_Binder_for_Dry-Processed_Composite_Cathodes.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: All-Solid-State Lithium Batteries: Li⁺-Conducting Ionomer Binder for Dry-Processed Composite Cathodes
> **저자 · 소속**: Seung-Bo Hong, Young-Jun Lee, Un-Hyuck Kim, Cheol Bak, Yong Min Lee, Woosuk Cho, Hoe Jin Hah, Yang-Kook Sun*, and Dong-Won Kim* (p.1 순서). Hong·Y.-J. Lee·Kim* = Department of Chemical Engineering, Hanyang University; U.-H. Kim·Sun* = Department of Energy Engineering, Hanyang University; Bak·Y. M. Lee = Department of Energy Science and Engineering, Daegu Gyeongbuk Institute of Science and Technology (DGIST); Cho = Advanced Batteries Research Center, Korea Electronics Technology Institute; Hah = Battery R&D, LG Energy Solution (소속은 p.7·SI S1, *교신). *ACS Energy Letters* **7**, 1092–1100 (2022), DOI `10.1021/acsenergylett.1c02756` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`lee2026_unveiling_ptfe_dry_electrode_digital_twin`](lee2026_unveiling_ptfe_dry_electrode_digital_twin.md) · [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md)
> **절대값 전이**: 안 된다 — 붕소계 코팅 NCM·황화물·탄소섬유·바인더의 성형체 및 Li–In 셀에서 잰 값이다. 펠릿 전도도, 셀 저항, 복합체 국소 압입 회복률 중 어느 것도 입자 접촉 하나의 물성이나 분말층의 탈압률이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**같은 양의 바인더를 쓴 건식 양극끼리 비교하면, 가장 잘 갈리는 관측량은 성형 직후의 밀착 여부가 아니라 충방전 뒤 NCM–전해질 접촉이 남는지, 그리고 그 접촉이 Li⁺ 수송에 기여하는지다.**

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 건식 공정에서 무엇을 무엇으로 바꿨나? | NCM:Li₆PS₅Cl:carbon nanofiber:바인더 = 70:25:3:2 질량비에서 PTFE ↔ Aquivion 리튬염. 80 °C 막자 혼합 1 h → flake → 430 MPa 성형. 무바인더 대조는 70:27:3으로 **빠진 바인더를 SE로 대체**했다. | [인쇄] p.2, SI S2 |
| 기계적 접촉 유지의 근거는? | 초기에는 세 전극 모두 밀착. 300회 후 무바인더·PTFE 단면에는 NCM 둘레의 큰 빈틈, 이오노머 단면에는 적은 빈틈. 이오노머 전극의 내부 절삭·박리력도 더 크고, 압입 회복률은 PTFE 0.47 대비 0.66이다. | [인쇄·영상 관찰] p.5–6, Fig. 3, Fig. 4, Fig. S12 |
| 이온이 지나가는 바인더라는 별도 근거는? | 완전 건조 이오노머 자체는 25 °C에서 1.6 × 10⁻⁵ S cm⁻¹. SE:바인더 = 25:2인 펠릿에서도 이오노머 쪽이 PTFE보다 전도도가 높고, ⁶Li 대칭셀 순환 뒤 SE와 이오노머 양쪽의 ⁷Li NMR 신호가 줄었다. | [인쇄] p.2, Fig. S1–S3, SI S2–S4 |
| 이 차이가 전지에서 언제 보이나? | 이오노머/PTFE 방전용량은 0.1 C에서 180.7/176.7, 2 C에서 123.4/76.2 mAh g⁻¹(NCM 기준). 25 °C, 0.5 C, 300회 유지율은 **90/24%**. PTFE의 큰 하락은 약 150회부터다. | [인쇄] p.3–4·7, Fig. 1, Fig. S10 |

⛔ **한정어**: 430 MPa는 제조 압력, 11 N m는 최종 셀 체결 토크다 [인쇄 SI S2–S3]. 운전 중 압력(MPa), 압력별 기공률, 탈형 직후의 두께 회복은 [미확인]. 단면에 빈틈이 줄었다는 관측만으로 압밀 법칙이나 절대 접촉면적을 얻지는 못한다.

## 0-1. ★ 고른 의도 대조

후보 표 N-98의 의도: **“건식 공정 — 건식 양극 이오노머 바인더 (Table S3 · Table S1 #7)”**.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 건식 공정 — 건식 양극 이오노머 바인더 | **채움** | 용매 없이 가열 막자 혼합한 뒤 압착한 복합 양극이다. SE의 d₅₀ = 1 µm, NCM 입도 4·10 µm, NCM 로딩 16.9 mg cm⁻², 바인더 2 wt%, 양극 두께 110 µm. 전지 비교는 25 °C. 진밀도 기준 기공 측정 없음. [인쇄 p.2–3, SI S2–S4] |
| 그 바인더가 PTFE와 다른 이유를 건식 양극의 근거로 쓸 수 있는가? | **채움** | PTFE의 섬유상 결합과 이오노머의 더 분산된 분포(Fig. S8·S9), 바인더를 넣은 전해질 펠릿의 이온 수송(Fig. S1–S3), 가공 양극의 내부 응집·압입 회복(Fig. 4·S12), 순환 전후 단면(Fig. 3)을 **서로 다른 시편·시험**으로 확인했다. |
| “Table S3 · Table S1 #7”의 출처 대조 | **외부 표 위치는 대조 보류** | 후보 표가 가리킨 곳은 b18 `lee2026…` L468 및 b27 `schmitt2026…` L431. 두 카드의 해당 표·행 자체는 미제공. **Hong의 SI에는 Table S3가 없고**, Table S1(S16)의 Hong 데이터는 **‘This work’** 행이다. 그 표의 Ref. S7은 Sakuda 등이지 Hong이 아니다. 이웃 카드의 표 번호를 Hong의 원문 표 번호로 옮기지 않는다. |
| 2차 서지·값 | **제공된 서지는 일치** | 후보 행의 Hong, 제목, 저널, 권, 해, 쪽은 p.1과 일치. 이웃 카드가 인용한 개별 수치까지 일치한다고 판정할 자료는 없다. |

## 1. 한 줄 요약

PTFE와 이오노머 모두 냉간 성형 직후에는 양극을 만들지만, 이오노머 셀에서는 반복 충방전 뒤에도 계면 임피던스의 증가가 작고, 단면의 입자 둘레 공극이 적으며, 고율·장기 방전용량이 더 크다. **Li⁺ 전도와 접촉 유지가 함께 달라진 비교**이므로 둘 중 하나만으로 성능 향상분을 설명할 수는 없다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Seung-Bo Hong, Young-Jun Lee, Un-Hyuck Kim, Cheol Bak, Yong Min Lee, Woosuk Cho, Hoe Jin Hah, Yang-Kook Sun*, Dong-Won Kim* | *ACS Energy Lett.* 2022, **7**, 1092–1100, Letter. Received December 17, 2021; Accepted February 22, 2022 [인쇄 p.1] | `10.1021/acsenergylett.1c02756` [인쇄 p.1] | LiNi₀.₇Co₀.₁Mn₀.₂O₂(NCM), Li₆PS₅Cl, carbon nanofiber, PTFE 또는 poly(tetrafluoroethylene-co-perfluoro(3-oxa-4-pentenesulfonic acid)) lithium salt | 실물 성형체·전지 실험. 전기화학, 동위원소 치환 NMR, 단면 지도, 절삭·압입. 입자 시뮬레이션 없음. |

본문 p.1의 **“Cite This”** 줄과 DOI 하단이 서지 근거다. PDF 문서정보의 `manuscript 1..9`는 논문 제목이 아니다. SI S1에서 제목·저자 순서를 다시 확인했다.

## 3. 핵심 수치

### 3-1. 시편과 측정 단위를 먼저 구별한다

| 시편 | 조성·전처리·조건 | 얻은 양 |
|---|---|---|
| 바인더 단독 | PTFE와 Aquivion 리튬염을 진공 80 °C, 12 h 건조. 이오노머 당량 790 g mol⁻¹ SO₃Li; XRF로 얻은 tetrafluoroethylene:설폰산 리튬염 공단량체 몰비 5:1. [인쇄 p.2, SI S2] | 건조 **이오노머 자체**의 이온전도도 1.6 × 10⁻⁵ S cm⁻¹, 25 °C [인쇄 p.2]. |
| 전도도용 펠릿 | SUS 양쪽 차단 전극, 순수 SE 또는 SE:바인더 = 25:2 질량비, 310 MPa 냉간 성형 [인쇄 p.2, SI S2]. | 25 °C에서 순수 SE 4.1, SE+PTFE 2.9 mS cm⁻¹ [인쇄 p.2]; SE+이오노머 약 3.5 mS cm⁻¹ [판독 Fig. S1c, 1 mS cm⁻¹ 눈금, ±0.05]. 순수 SE보다 좋아진 것이 아니라 **PTFE 첨가에 따른 손실보다 작다**. |
| 동위원소 시험용 펠릿 | ⁶Li/SE–이오노머/⁶Li, ⁶Li 원료 95%, 복합체 면적질량 약 122 mg cm⁻². 0.1 mA cm⁻², 2 h, 20회, 전압 창 −1.0~1.0 V [인쇄 p.2, SI S2–S4]. | 1회 통전 구간의 면적용량 0.2 mAh cm⁻², SE/이오노머의 ⁷Li 피크 중심 2.5/−0.2 ppm [인쇄 p.2]. 치환은 부분적이다. |
| 복합 양극 | 붕소계 코팅 NCM 및 탄소섬유 진공 100 °C, 12 h. 바인더 유무와 관계없이 NCM 16.9 mg cm⁻². 바인더가 있는 두 전극은 70:25:3:2, 없는 전극은 70:27:3 [인쇄 SI S2]. | 두 바인더 사이의 조성 대조가 가장 깨끗하다. 무바인더 대조에는 SE 질량분율 차이도 있다. |
| 적층 셀 | Li₆PS₅Cl 100 mg을 310 MPa로 먼저 성형 → 양극을 얹고 430 MPa로 함께 압착. 최종 SE/양극 두께 800/110 µm, Li–In 음극, Al/Cu 집전체, 최종 체결 11 N m [인쇄 SI S2–S3]. | 전지 전압·용량·저항. 면적용량과 질량당 용량의 분모는 각각 전극 면적과 **활물질** 질량이다. |
| 기계 시험 | 복합 양극 내부 100 µm까지 SAICAS 절삭 후 같은 깊이에서 박리; 나노압입 최대 0.5 mN [인쇄 SI S3–S4]. | 칼날에 걸리는 힘(N)과 국소 하중–깊이 곡선. 단일 NCM–SE 접착력이나 전극 전체 스프링백이 아니다. |

### 3-2. 전지 성능 — 저율 차이와 장기 차이

| 시험 | 무바인더 | PTFE | 이오노머 | 근거 |
|---|---:|---:|---:|---|
| 세 번째 conditioning 방전, 0.1 C, mAh g⁻¹ | 약 163 | 176.7 | 180.7 | 무바인더 [판독 Fig. 1a, 가로 20 눈금, 끝점 ±2]; 나머지 [인쇄 p.3·7]. 이오노머 3.05 mAh cm⁻² [인쇄 p.3]. |
| conditioning 후 첫 0.5 C 방전, mAh g⁻¹ | 약 131 | 약 148 | 159.0 | 앞 둘 [판독 Fig. S10b,c, 가로 20 눈금, ±2]; 이오노머 [인쇄 Table S1, SI S16]. |
| 0.5 C 300회 후 방전, mAh g⁻¹ | 약 5 | 약 35 | 약 143 | [판독 Fig. S10b–d, 2.4 V 끝점, 가로 20 눈금, ±2]. 300회 유지율 PTFE/이오노머 = 24/90% [인쇄 p.7]. |
| 2 C 방전, mAh g⁻¹ | 약 23(구간 첫 점) | 76.2 | 123.4 | 무바인더 [판독 Fig. 1f, 세로 40 눈금, ±3]; 나머지 [인쇄 p.4·7]. |
| 쿨롱 효율 | 장기 용량 감소 | 장기 용량 감소 | 순환 평균 >99.5% | [인쇄 p.3]. Fig. 1b의 열린 기호는 **오른쪽 효율 축**, 용량은 왼쪽 축. |

[카드 산술, p.3·7] 저율 용량 이득은 `(180.7−176.7)/176.7 ≈ 2.3%`; 2 C 이득은 `(123.4−76.2)/76.2 ≈ 62%`; 장기 유지율은 `90−24 = 66%p` 차이다. 서로 다른 율속의 초기 용량을 분모로 섞지 않는다.  
[카드 산술, SI S2·S16, p.3] `0.0169 × 180.7 = 3.054 mAh cm⁻²`는 인쇄값 3.05와 일치한다. `0.0169 × 159.0 = 2.687 mAh cm⁻²`는 **0.5 C 초기**의 대응 면적용량이다. 300회 이오노머 방전용량은 `159.0 × 0.90 ≈ 143 mAh g⁻¹`로 그림과 맞는다.

### 3-3. 본문 정량 그림 판독 기록

아래 값은 별도 표시가 없는 한 **[판독]**이다. 크롭의 인쇄 눈금에 수평·수직으로 투영해 읽었다. `±`는 그림을 읽는 폭이지 반복 실험의 표준편차가 아니다. 계열 순서는 **무바인더 / PTFE / 이오노머**다.

| 패널 · 위치 | 곡선의 특징점과 판독 조건 |
|---|---|
| Fig. 1a, p.3 | 세 방전선은 약 3.65–3.7 V에서, 충전선은 약 3.0–3.1 V에서 시작한다. 충·방전선은 약 80–90 mAh g⁻¹, 3.2–3.25 V 부근에서 만나고 2.4 V 부근 급강하 끝점에서 §3-2의 차이를 보인다. 충전 끝은 약 173/182/185 mAh g⁻¹. 축 20 mAh g⁻¹·0.5 V, ±2–4 mAh g⁻¹·0.03 V. |
| Fig. 1b, p.3 | 약 100회에 65/121/151, 150회에 33/110/149, 300회에 5/35/143 mAh g⁻¹. PTFE는 150회 부근의 꺾임 뒤 약 160회에 90 안팎으로 급락하지만 파란 선은 완만하다. 효율점은 대체로 오른쪽 축 상단 100% 부근에 겹치므로 색별 작은 차이는 분해하지 않는다. 축 50회·50 mAh g⁻¹·10%p, ±3회·4 mAh g⁻¹·1–2%p. |
| Fig. 1c, p.3, 첫 회 후 EIS | 세 실수축 절편 모두 약 40 Ω. 눌린 호의 꼭대기 `(Z_Re, Z_Im)`는 약 (70,15)/(61,11)/(55,8) Ω, 뒤쪽 저점의 실수부는 약 100/86/74 Ω. 가로·세로 20 Ω 눈금, 가로 ±3·세로 ±2 Ω. 뒤쪽 상승 꼬리를 호 지름에 포함하지 않는다. |
| Fig. 1d, p.3, 300회 후 EIS | **축이 1c와 다르다.** 왼쪽 시작은 여전히 수십 Ω, 큰 호 꼭대기는 약 (380,210)/(195,40)/(85,15) Ω, 뒤쪽 저점 실수부는 약 720/270/120 Ω, 표시 데이터의 오른쪽 끝은 약 840/355/140 Ω. 양 축 200 Ω 눈금, 가로 ±15–30·세로 ±5–15 Ω. 피팅 저항의 인쇄값은 아니다. |
| Fig. 1e, p.3 | 이오노머 0.1/0.2/0.5/1/2 C 방전. 초기 전압은 약 3.65/3.63/3.58/3.48/3.30 V, 2.4 V 끝점은 대략 182/174/160/146 mAh g⁻¹ 및 **123.4** mAh g⁻¹(마지막은 [인쇄 p.4]). 고율일수록 곡선 전체가 낮아진다. 가로 20, 세로 0.5 눈금; ±2–3 mAh g⁻¹·0.03 V. |
| Fig. 1f, p.3 | 5회씩 0.1 → 0.2 → 0.5 → 1 → 2 → 0.1 C [그림 내 율속 인쇄]. 각 구간 **첫 점→끝 점**(mAh g⁻¹, 약값): 무바인더 162→153, 140→135, 108→104, 72→69, 23→20, 147→139; PTFE 176→174, 168→166, 150→148, 127→125, 76.2[인쇄 p.7]→68, 174→173; 이오노머 181→180, 173→171, 159→159, 145→144, 123.4[인쇄 p.4]→121, 179→178. 세로 40 눈금, ±2–4. 저율 복귀는 별도 구간이지 300회 회복 시험이 아니다. |
| Fig. 2a,b, p.4 | 3.1 V 충전 상태에서 C/40부터 1 C까지 양·음 펄스[그림 내 인쇄]. 휴지 뒤 바탕은 PTFE 약 3.05 V, 이오노머 약 3.08 V. PTFE의 C/2 충·방전 피크 약 3.20/2.78 V → 1 C 약 3.33/2.40 V; 이오노머는 C/2 약 3.15/3.02 → 1 C 약 3.21/2.93 V. 2.4 V 근처의 큰 PTFE 방전 낙폭이 특히 눈에 띈다. 가로 5,000 s, 세로 0.2 V, 폭 좁은 피크 ±0.02–0.03 V. |
| Fig. 2c,d, p.4 | **회귀식은 [인쇄]**. PTFE 충전 `y=0.116x+0.009`, 방전 `y=−0.296x−0.040`; 이오노머 충전 `y=0.055x+0.002`, 방전 `y=−0.068x−0.003`. x=mA, y=V. 저전류점은 원점 근처, 약 1.15 mA 크기에서 충·방전 ΔV는 PTFE 약 0.15/0.27, 이오노머 약 0.07/0.08 V; 약 2.3 mA에서는 약 0.27/0.65 및 0.13/0.16 V. 눈금 1 mA·0.2 V, ±0.05 mA·0.02 V. 음의 기울기는 음의 방전 전류를 그렸기 때문이다. |
| Fig. 2e,f, p.4 | GITT 중간 용량 구간 분극은 약 0.19/0.10/0.06 V. 끝부분에서 각각 약 0.7/0.65/0.65 V로 올라가며 2.4 V 도달 용량은 약 130/158/170 mAh g⁻¹. 가로 20 mAh g⁻¹, 아래 세로 0.5 V, ±3 mAh g⁻¹·0.02–0.04 V. **Fig. 2f의 1.0 S / 1.52 S / 2.17 S는 [인쇄] 상대 유효면적**이며 S는 siemens가 아니다(재구성 §6). |
| Fig. 4c, p.6 | 수평력. 녹색 깊이는 약 0→100 µm(약 500 s)→일정. PTFE/이오노머는 약 250 s에 모두 0.1 N, 절삭 끝에 약 0.24/0.60 N, 이후 500–800 s 박리에서 약 0.23–0.30/0.60–0.65 N. 200 s·0.2 N·50 µm 눈금, ±10 s·0.02 N·3 µm. |
| Fig. 4d, p.6 | 수직력. 시작은 모두 거의 0, 400 s 부근 PTFE/이오노머 약 0.11/0.55 N, 깊이 100 µm 전환에서 약 0.11/1.0 N, 800 s에서 약 0.11/0.84 N. 이오노머는 수평력과 달리 박리 중 수직력이 내려간다. 같은 눈금, ±0.03–0.05 N. |

### 3-4. SI 정량 그림과 단면 — 무엇을 실제로 보았나

| 패널 · 위치 | 읽은 값·형태 · 해석의 경계 |
|---|---|
| Fig. S1a,b, S6: FT-IR | [인쇄 p.2] 이오노머에 추가된 **970 cm⁻¹ (C–O–C), 1060 cm⁻¹ (SO₃⁻)**. [판독] PTFE는 약 1200·1140 cm⁻¹의 깊은 이중 골, 약 640·550·500 cm⁻¹의 골; 이오노머도 약 1200·1145의 골을 유지하나 별도의 에테르·설폰산염 골과 약 630·510의 넓은 골이 보인다. 가로 200 cm⁻¹ 눈금, ±10–20 cm⁻¹. 투과율 축에 숫자가 없어 농도비를 읽지 않는다. |
| Fig. S1c,d, S6: 전도도·NMR | 전도도 막대 세 개는 §3-1. [판독 S1d] ⁷Li 스펙트럼은 큰 양의 ppm 주피크, 0 ppm 근처의 작은 어깨, 약 −5 ppm 부근의 바닥 순서. 순환 뒤 주피크 높이가 전보다 낮다(같은 패널 바닥 대비 약 0.7배, ±0.05; **면적 적분값 아님**). 가로 2.5 ppm 눈금, 세로 수치 없음. 피크 배정은 p.2의 인쇄값을 따른다. |
| Fig. S2, S7: 펠릿 임피던스 | [판독] 순수 SE/SE+PTFE/SE+이오노머의 `Z_Re`는 `−Z_Im≈0`에서 약 26/36/31 Ω, 40 Ω에서 약 31/43/37 Ω, 80 Ω에서 약 36/51/45 Ω. 양 축 20 Ω 눈금, 직선 하단과 수평선 교점 ±1–2 Ω. **순수 SE < 이오노머 복합 < PTFE 복합** 저항 순서가 Fig. S1c와 맞는다. |
| Fig. S3a,b,c, S8: ⁷Li 성분 분해 | [인쇄 p.2, 그림 범례] 빨강 SE 2.5 ppm, 파랑 이오노머 −0.2 ppm, 검정 합성 스펙트럼. [판독] 전·후 모두 약 10 ppm·−5 ppm 쪽은 바닥이고, 큰 좁은 SE 피크와 작은 넓은 어깨가 겹친다(가로 5 ppm 눈금, 어깨 위치만 눈으로는 ±0.5–1 ppm). 양 성분의 감소는 p.2 및 공통 축인 Fig. S1d와 함께 읽는다. (c)는 치환 설명도이며 세로 강도·⁶Li 치환율·상별 전류 분율을 주지 않는다. |
| Fig. S4, S9 | [인쇄 p.2, S9] 55 °C, 제조 직후/2/4/6일. [판독] 네 계열 실수축 절편 모두 약 15 Ω, `−Z_Im≈50 Ω`에서 `Z_Re≈24–25 Ω`, 90 Ω에서 약 36/35/34/33 Ω. 축 20 Ω 눈금, ±1–2 Ω. 벌크 절편이 거의 그대로라는 결과이지 모든 주파수에서 완전히 동일하거나 반응 생성물이 전혀 없다는 직접 분석은 아니다. |
| Fig. S5a,b, S10 | [인쇄 SI S4·S10] Pt 작업전극, Li–In 기준/상대, 1.0–3.9 V vs Li–In, 1.0 mV s⁻¹, 25 °C, 첫~세 번째 주사. [판독] PTFE·이오노머 각각 1.0·약 2.5·3.9 V에서 세 선이 모두 0 µA cm⁻² 부근에 겹친다(0.5 µA cm⁻² 눈금, 선 두께 약 ±0.01–0.02). p.2의 환산 상한은 4.5 V vs Li/Li⁺ [인쇄]. 감도 이하의 전류까지 영이라는 뜻은 아니다. |
| Fig. S6, S11 | [인쇄 p.2] NCM은 4·10 µm 입자 혼합, [인쇄 영상] 스케일 바 5 µm. 영상에는 큰 이차입자 사이에 작은 입자들이 보인다. 입도별 혼합비나 전체 PSD는 없다. |
| Fig. S7a,b, S12 | [인쇄] 제조 직후와 10일 보관 후의 XRD. [판독] 두 패턴 모두 NCM 표지 피크 약 19·37·44·65°, SE 표지 약 15·26·30–32°(2θ, 10° 눈금, ±0.5–1°)가 남는다. 세로는 a.u.이고 정량 눈금 없음. 뚜렷한 새 결정상 표지는 없지만 미량·비정질 계면반응을 배제하지 않는다. |
| Fig. S8a,b, S13 | [영상 관찰] PTFE 쪽은 화살표가 가리키는 섬유와 F 지도의 선상·덩어리 신호가 보인다. 이오노머 쪽 F 신호는 더 넓게 흩어져 있으나 밝은 국소 점도 있다. Ni·S·F·C 지도를 함께 제시한다. SEM 바 10 µm, 지도 바 20 µm [인쇄 그림 안]. 모든 입자의 표면이 같은 두께로 피복됐다는 측정이 아니다. |
| Fig. S9, S14 | [인쇄 SI S3] SO₃⁻ TOF-SIMS, 100 × 100 µm². [판독] 지도 왼쪽·가운데·오른쪽 모두 신호가 있으나 바탕은 주로 어둡고 국소적으로 밝다(예: x,y 약 20,36 및 52,84 µm 부근; 가로 표기 0·40·80 µm, 세로 20 µm 눈금, 위치 ±3 µm). 색 눈금은 0·2·…·10; 농도 단위 없음. 면내 분산의 근거이지 두께 방향의 연결 경로 측정은 아니다. |
| Fig. S10a, S15 | [인쇄] 첫 0.05 C conditioning, 25 °C. [판독] 무바인더/PTFE/이오노머의 방전 끝 약 172/175/182, 충전 끝 약 223/219/233 mAh g⁻¹. 세 곡선의 충·방전 교차는 약 100 mAh g⁻¹·3.16 V. 축 50 mAh g⁻¹·0.5 V, ±3 mAh g⁻¹·0.03 V. Fig. 1a와 **서로 다른 회차**다. |
| Fig. S10b–d, S15 | [인쇄] 0.5 C, 표시 회차 1/10/50/100/200/300. [판독] 2.4 V 방전 끝점(mAh g⁻¹): (b) 무바인더 약 131/119/95/63/14/5; (c) PTFE 약 148/141/130/122/61/35; (d) 이오노머 **159.0**[인쇄 Table S1]/약 155/153/151/147/143. x축 20, ±2–3. 충전에서 3.7 V 평탄부가 보인다. 후기 무바인더는 이 전압에 거의 바로 닿고 이오노머는 용량축 폭이 오래 남는다. |
| Fig. S11a–c, S17 | [인쇄 그림 안] 두 GITT 펄스의 표기 전압(V): 무바인더 상단 3.453→3.444, 하단 표지 3.293→3.243; PTFE 3.487→3.478, 3.398→3.365; 이오노머 3.477→3.468, 3.417→3.394. [판독] 아래 ΔV 선은 각각 약 0.20/0.11/0.07 V(0.5 V 눈금, ±0.02 V). 이 ΔV를 그대로 역비로 만든 것이 Fig. 2f가 아니다(§6). |
| Fig. S12a,b, S18 | [인쇄 SI S4] 최대 하중 0.5 mN. [판독] PTFE/이오노머의 최대 깊이 약 22,000/15,400 nm, 하중 제거 후 잔류 깊이 약 11,600/5,200 nm, 파란 화살표의 회복 깊이는 양쪽 모두 약 10,000 nm. 가로 5,000 nm·세로 0.1 mN 눈금, 끝점 ±300–500 nm. [인쇄 p.5] 회복 깊이/최대 깊이 = 0.47/0.66. **절대 회복 거리보다 최대 압입 깊이의 차이가 비율에 중요하다.** |

### 3-5. 단면과 개념도는 같은 증거가 아니다

- **Fig. 3a–c, p.5**: 성형한 세 전극 모두 NCM 둘레에 SE가 붙어 있다. 초기 이오노머 전극의 공극이 다소 적다는 것이 저자 관찰이며, 정량 기공률은 인쇄되지 않았다. **Fig. 3d–i**: 300회 뒤 무바인더의 넓은 검은 영역, PTFE 입자 둘레를 따라 벌어진 틈, 이오노머 입자의 비교적 연속적인 경계가 대비된다. 이오노머에도 `Void` 화살표가 있다. 앞 두 줄 스케일 바 10 µm, 확대 줄 5 µm [인쇄 Fig. 3]. 입자 **내부**의 어두운 부위와 NCM–SE **계면**의 빈틈을 같은 종류의 기공으로 세면 안 된다.
- **저자 해석(p.5–6)**: NCM의 반복 팽창·수축이 접촉을 손상하고, 이오노머가 더 강한 응집·더 큰 탄성 회복으로 이를 완화한다. 초기 공극 감소도 이오노머의 가압 중 pore filling으로 해석했다. **입자의 소성 유동이나 시간별 접촉 소실을 직접 촬영한 것은 아니다.**
- **Fig. 5a,b, p.7**: PTFE 섬유가 있는 계면에서 수송 화살표가 끊기는 경우와 이오노머가 분산된 계면에서 화살표가 남는 경우를 그린 **저자의 설명도**. Fig. 3의 실측 단면이나 계산한 3D 이온 경로로 인용하지 않는다.

## 4. ★ 방법

**제조 사슬.** SI S2–S3 [인쇄]: 상용 argyrodite Li₆PS₅Cl(Jeong Kwan), 붕소계 코팅 NCM(L&F), 탄소나노섬유·PTFE·Aquivion(Sigma-Aldrich)을 사용했다. 코팅 목적은 NCM과 황화물의 계면 부반응 억제다. 건조 조건·입도·질량비는 §3-1과 같다. 고순도 Ar 글러브박스(MBRAUN) 안에서 80 °C 막자사발로 1 h 손 혼합, 생긴 flake를 430 MPa로 눌렀다. 별도로 만든 310 MPa SE 펠릿에 양극을 얹어 다시 430 MPa로 압착했다. Li–In 포일을 반대쪽에 놓고 Al(양극)/Cu(음극) 집전체를 붙여 최종 11 N m로 조였다. Table S1의 음극 표기는 Li₀.₅In이다. **롤 압연 실험이 아니다.** 금형·펠릿 지름, 충전 높이, 벽 재료와 마찰, 시트 면적, 압력 유지시간, 탈형 이력은 [미확인].

**전기화학.** SI S4–S5, p.3–4 [인쇄]:

- PNE Solution cycler; conditioning은 0.05 C 두 번 → 0.1 C 한 번. 이후 0.5 C 정전류로 3.7 V까지, 정전압에서 전류가 0.05 C가 될 때까지 충전, 0.5 C로 2.4 V까지 방전(vs Li–In). 1 C = 3.0 mA cm⁻². 시험 온도 25 °C. 0.1 C conditioning 용량을 0.5 C 장기 유지율의 분모로 쓰지 않는다.
- EIS: CH Instruments 600D, 10 mHz–1 MHz, 진폭 10 mV. **SUS/시편/SUS의 전도도**와 **Li–In 적층 셀의 순환 후 계면 임피던스**는 별개다. CV: Pt 작업전극, Li–In 기준·상대, 1.0 mV s⁻¹.
- DC-IR: 먼저 0.05 C 충방전, 3.1 V까지 충전, 1 h 휴지. 0.025–1 C에서 10 s 충전–20 min 휴지–10 s 방전–20 min 휴지. ΔV 대 전류의 **충전·방전 별도 회귀**.
- GITT: WBCS 3000, 1.5 mA cm⁻²(0.5 C)로 60 s 방전, 2 h 휴지의 반복, 2.4 V까지. 단시간 전압변화와 완화 후 전압변화를 구별한다. 상별 전도 기여를 보는 시험은 이와 별도의 ⁶Li 대칭셀 및 ⁷Li MAS NMR이다.

**구조·기계 시험.** SI S2–S4 [인쇄]: FT-IR Nicolet iS50, 400–1600 cm⁻¹. ⁷Li MAS NMR Avance(Bruker), 10 kHz 회전, LiCl = 0 ppm 기준. TOF.SIMS 5(ION-TOF), 60 keV Bi₃⁺, 100 × 100 µm². FE-SEM Nova NanoSEM 450 + EDS; 단면 가공 IB-19520CCP. SAICAS(Daipla Wintes)는 폭 1 mm 다이아몬드 칼날, shear/rake/clearance 각 45°/20°/10°. 수직 0.2, 수평 2.0 µm s⁻¹로 깊이 100 µm까지 진입하고 이 깊이에서 수평 2.0 µm s⁻¹로 박리; 시편별 적어도 세 번 반복. Fig. 4a의 받침은 OHP film. NanoTest NTX(Micro Materials) 최대 0.5 mN; 압입자 끝 형상·접촉면적 함수는 [미확인].

| 이 묶음의 네 질문 | 원문이 실제로 한 일 · 위치 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말했나? | **아니다. 인용할 DEM 문장 없음.** p.2의 “However, the ability of PTFE to conduct lithium ions is limited, and it is unable to ensure sufficient interfacial adhesion between the active material, solid electrolyte, and conducting carbon.”은 **PTFE의 한계**다. |
| (ii) 소성·큰 변형 계산이 어려운 이유, 우회, 비용은? | **계산하지 않았다.** “Subsequently, the obtained flake was pressed under a constant load of 430 MPa to obtain the composite cathode.” (SI S2). 황화물의 연성으로 초기 밀착을 설명하지만 항복 법칙, 접촉 법칙, 격자·입자 수, 계산 비용, 맞춘 재료값·검증 범위는 없다. GITT 환산식은 압밀 모델이 아니다. |
| (iii) 2D인가 3D인가, 전이에 대한 경고가 있나? | 실물은 입체 전극, 영상은 절단면·면내 지도. “Cross-sectional morphologies of composite cathodes were examined by SEM images before and after 300 cycles to investigate the effect of binder on the interfacial contact after long-term cycling (Figure 3).” (p.5). 2D/3D 수치 모델도, 단면으로부터 체적 기공이나 3D 연결성을 얻는 규칙도 없다. |
| (iv) 압력을 뺄 때 거동을 다뤘나? | **국소 압입 하중 제거는 예, 성형체 탈압은 아니오.** p.5가 정의한 양은 “their restored depths divided by their penetrated depths”. Fig. S12는 복합 양극 압흔의 하중–깊이 고리다. 430 MPa에서 압력을 줄일 때의 거시 응력–두께·기공 이력은 없다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | conditioning, 장기 용량·효율, 초기/후기 EIS, 율속 | 저율 초기·고율·장기 응답을 분리; EIS 축 범위 주의 |
| Fig. 2 · `fig_2.png` | PTFE/이오노머 DC-IR, 세 전극 GITT와 상대 유효면적 | 접촉·수송 비교에서 기하학적 면적과 전기화학적 면적 구별 |
| Fig. 3 · `fig_3.png` | 초기와 300회 후 세 전극의 단면 SEM | 내부 기공과 입자 둘레 틈의 판정 예 |
| Fig. 4 · `fig_4.png` | SAICAS 칼날·사진·수평력·수직력·깊이 | 복합층 내부 응집 시험의 하중·위치 정의 |
| Fig. 5 · `fig_5.png` | PTFE 섬유/분산 이오노머의 순환 후 모식도 | 해석도와 관측 증거 구별 |
| Fig. S1 · `fig_S1.png` | FT-IR·구조식, 펠릿 전도도, ⁷Li 전후 중첩 | 바인더 화학과 전도 기여의 독립 근거 |
| Fig. S2 · `fig_S2.png` | 차단 전극 펠릿 EIS | 전도도 순서의 원 관측량 |
| Fig. S3 · `fig_S3.png` | 상별 NMR 성분 및 ⁶Li 치환도 | 이오노머도 Li 교환에 참여; 분율 정량은 아님 |
| Fig. S4 · `fig_S4.png` | 55 °C 시간별 펠릿 EIS | 벌크 절편의 보관 안정성 |
| Fig. S5 · `fig_S5.png` | PTFE/이오노머 복합체 CV | 전위 기준과 측정 감도를 명시한 안정성 대조 |
| Fig. S6 · `fig_S6.png` | 두 입도의 NCM SEM | 초기 충전 설계의 입도 근거, 혼합비는 없음 |
| Fig. S7 · `fig_S7.png` | 제조 직후/보관 후 XRD | 결정상 유지와 계면 부반응 부재를 구별 |
| Fig. S8 · `fig_S8.png` | 단면 SEM과 Ni·S·F·C 지도 | 바인더 분포와 PTFE 섬유의 관찰 |
| Fig. S9 · `fig_S9.png` | SO₃⁻ 면내 지도 | 이오노머 표지의 분산; 3D 관통 경로는 아님 |
| Fig. S10 · `fig_S10.png` | 첫 conditioning과 회차별 충·방전선 | Fig. 1의 용량 감소를 방전 끝점으로 교차 확인 |
| Fig. S11 · `fig_S11.png` | GITT 두 펄스의 표기 전압 | 상대면적비 재구성 |
| Fig. S12 · `fig_S12.png` | 복합체 압입·제하 깊이 | 잔류 깊이와 회복 거리를 혼동하지 않는 예 |

## 6. Post-processing ★

1. **벌크 전도도와 전지 계면 저항.** Fig. S2는 같은 종류의 차단 전극에서 실수축 절편을 비교한다. 전도도 환산에는 두께와 단면적이 필요하므로, 적층 전지 SE의 두께를 별도 전도도 시편에 대입하지 않는다. Fig. 1c,d에서는 실수축 왼쪽 절편이 비슷하고 호의 성장이 바인더에 따라 다르다. 저자는 이 호를 NCM–Li₆PS₅Cl 전하 전달을 **포함한** 계면 저항으로 배정한다(p.3–4). 특정 접촉 한 개의 저항이나 유일한 등가회로 피팅값이 아니다.
2. **DC-IR 환산.** [카드 산술, Fig. 2c,d 인쇄 회귀식] `1 V/mA = 1000 Ω`. 기울기의 절댓값으로 PTFE의 충/방전 셀 저항은 **116/296 Ω**, 이오노머는 **55/68 Ω**. 전류축은 전류밀도가 아니므로 단위는 Ω cm²가 아니다. 방전 기울기가 더 큰 이유를 저자는 NCM의 Li 삽입이 탈리보다 느린 것으로 해석한다(p.4). 이 시험만으로 NCM 자체의 확산계수를 분리한 것은 아니다.
3. **GITT 유효면적의 재현.** [인쇄 SI S5, 번호 없는 식] `D = [4/(πτ)] [m_NCM V_M/(M_NCM S)]² (ΔE_s/ΔE_t)²`. `τ=60 s`, `V_M=20.17 cm³ mol⁻¹`, `M_NCM=93.81 g mol⁻¹`(SI 표기 그대로), `S`는 유효 활성면적, `ΔE_s`는 정상상태, `ΔE_t`는 과도 전압변화. 같은 NCM, 같은 확산계수·로딩·펄스시간으로 **상대 비교**할 때 `S ∝ |ΔE_s/ΔE_t|`.
   - [카드 산술, Fig. S11의 인쇄 전압, SI S17] 상단 전압의 차는 세 전극 모두 `0.009 V`. 펄스의 하단 표지 사이 변화는 무바인더 `3.293−3.243=0.050 V`, PTFE `3.398−3.365=0.033 V`, 이오노머 `3.417−3.394=0.023 V`.
   - 따라서 PTFE/무바인더 `=(0.009/0.033)/(0.009/0.050)≈1.52`, 이오노머/무바인더 `=0.050/0.023≈2.17`. **1.0:1.52:2.17 자체는 [인쇄 Fig. 2f, p.5]**. 순간 전압 점프 전체를 `ΔE_t`로 넣지 않아야 인쇄된 비가 재현된다. 이는 전기화학적으로 이용되는 면적의 비이지 SEM에서 분할한 접촉면적·피복률이 아니다.
4. **절삭과 압입의 분모.** [카드 산술, SI S3–S4] `100 µm/(0.2 µm s⁻¹)=500 s`가 Fig. 4c,d의 절삭→정깊이 박리 전환과 맞는다. 보고량은 힘이며 단일 계면의 파괴에너지로 환산할 파괴면 형상·모드는 없다. 압입은 `회복률=(h_max−h_res)/h_max`. [카드 산술, Fig. S12 판독 깊이] PTFE `(22.0−11.6)/22.0≈0.47`, 이오노머 `(15.4−5.2)/15.4≈0.66`(깊이 µm). 본문 인쇄값과 그림이 일치한다.
5. **기공 산술의 정지점.** [카드 산술, SI S2–S3] 바인더 있는 양극의 총 면적질량 `16.9/0.70≈24.1 mg cm⁻²`. 110 µm가 같은 시편의 대표 두께라면 겉보기 밀도 `0.0241/0.0110≈2.19 g cm⁻³`. **여기서 멈춘다.** 각 상 진밀도와 두께 측정 하중 상태가 없으므로 상대밀도·기공률·Heckel 값은 얻지 못한다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 위치 · 조건 |
|---|---|
| 제조 이력 | 순수 SE 펠릿 310 MPa; 건식 flake와 양극–SE 적층의 성형 430 MPa; 최종 셀 체결 11 N m [인쇄 SI S2–S3]. 압력 축의 연속 측정 아님. |
| 가공 후 계면 상태 | NCM 16.9 mg cm⁻², 양극 110 µm; 초기와 300회 후 NCM–SE 주위의 단면 void 비교 [인쇄 p.3·5, Fig. 3, SI S2–S3]. |
| 국소 기계 응답 | 최대 0.5 mN 복합 양극 압입, PTFE/이오노머 회복률 0.47/0.66 [인쇄 p.5, SI S4, Fig. S12]; 전극 전체 탈압률 없음. |
| 수송 관련 실험 | 순수 SE/SE+PTFE/SE+이오노머 펠릿 전도도 4.1/2.9/약 3.5 mS cm⁻¹ [앞 둘 인쇄 p.2, 마지막 판독 Fig. S1c]; 복합 양극 GITT 상대면적 1/1.52/2.17 [인쇄 Fig. 2f]. 서로 다른 시편. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**분업 기준**: DEM은 접촉망 수송·퍼콜레이션·충전(Furnas dip)·힘 사슬·파괴, MPM은 입자 소성 형상 변화·부피 보존 공극 채움·변형률·응력장, 기공·Heckel은 양쪽의 대조량이다. Hong은 이 중 **실험으로 본 접촉 상태와 수송의 대응**을 준다. 접촉망 계산, 입도별 Furnas dip, 힘 사슬, 소성장, Heckel 측정 중 어느 것도 하지 않았다.

| 계획의 자리 | 가져올 것 | 못 주는 것 · 비교 경계 |
|---|---|---|
| 단계 0 | Fig. 3처럼 공극 위치를 적는다: NCM 내부 / NCM–SE 둘레 / 전극 내 기타 빈 공간. 표본 시점도 ‘성형 후’와 ‘순환 후’로 먼저 나눈다. | 원문에는 픽셀 임계값·통계적 단면수·3D 기공률이 없다. ‘적게 보임’은 기공률 수치가 아니다. |
| 단계 4 · 랩 기준 | 순수 LPSCl 성형압 **310 MPa**와 전도도 **4.1 mS cm⁻¹**는 존재한다 [인쇄 SI S2, p.2]. | 랩의 고정 기준 **순수 SE 기공률 10–13%, LPSCl 진밀도 1.64 g cm⁻³**와 나란히 놓을 Hong의 순수 SE 기공률·진밀도는 없다. 랩 표준을 이 논문으로 판정하지 않는다. |
| 단계 5 | 4·10 µm의 NCM과 d₅₀ 1 µm SE, 질량비·혼합 이력·성형압을 명시한 복합체 사례 [인쇄 p.2, SI S2]. 초기조건에 바인더 유무와 보충한 SE 양까지 기록할 근거다. | 단일 성형조건, 탄소·바인더가 있는 시편. 입자별 하중 몫, AM 파괴 통계, 압력별 기공이 없다. |
| 단계 6 · U3 · R4 | Fig. S12처럼 하중 제거 후 **남은 깊이**와 **되돌아온 깊이**를 따로 기록하는 방법. | 복합체 국소 압입이다. U3의 구–소성 블록 접촉·분리 시험이나 전극 전체의 탈압 검증값은 아니다. |
| 단계 7 · 후보 D0 · 결과 전 대조 항목 | 초기/순환 후 단면, 벌크 절편/계면 호, GITT 상대면적을 서로 다른 열로 미리 정한다. 접촉이 보인다고 곧바로 전도한다고 판정하지 않는다. | 상별 전도도와 상간 접촉저항은 구별해야 한다. DEM 접촉망의 결합 강도나 엣지 저항을 이 논문의 셀 저항에 맞출 수 없다. |
| 모델별 실험 대조 · R5 | 우리 DEM의 **18배 연화, E_eff 1.35 GPa**는 재배열·입계 미끄럼·미세 파괴 등 생략한 입상 기전을 모은 유효값이다. DEM의 Heckel P_y **138 MPa**, MPM의 E **1.53 GPa**, σ_y **0.30 GPa**, ν **0.49**와 직접 비교할 Hong의 영률·항복·Heckel 값은 없다. | 각 모델은 **각각 실험에만** 맞춘다. 서로에게 맞추지 않으며, 일치하면 교차검증, 어긋나면 생략한 기전과 모델 한계의 정량이다. Hong의 값은 맞춤값이 아니라 조건이 붙은 외부 대조 항목이다. |
| 흐름 밖: 건식 바인더 선정·열화 시험 | 같은 2 wt%의 PTFE/이오노머 대조에서, 분포(F·SO₃⁻), 응집(SAICAS), 수송(펠릿 EIS·동위원소), 전지(S10)의 독립 증거를 연결한 설계를 가져온다. | 전도 효과만 바꾸고 접착을 고정한 대조 또는 그 역대조는 없다. |
| 직접 근거 **없음** | 단계 1–3; 후보 A′-0·A·A′·B·C·C′·M0; U0–U2·U4–U6; R1–R3·R6–R7 | 메모리·해상도·장 분리·다물체 접촉·강체 결합·압밀 구성식·벽 분리·하중 분담·SE 경계 기억·입자 형상 유동·AM 파괴 모델을 다루지 않는다. |

## 9. 적용 인사이트

1. **건식 바인더 비교표에 두 개의 대조군을 둔다.** 동일 질량의 PTFE↔이오노머가 바인더 종류의 주 대조이고, 무바인더는 ‘SE로 2 wt% 보충’한 별도 조성 대조로 표시한다 [인쇄 SI S2]. 이를 빼면 SE를 더 넣고도 장기 성능이 나빴던 결과의 뜻이 사라진다.
2. **결과 전 대조는 ‘접촉 유지’와 ‘전도 참여’ 두 열로 나눈다.** 앞 열은 Fig. 3의 입자 둘레 void와 Fig. 4의 내부 절삭력, 뒤 열은 Fig. S1–S3의 차단 전극·동위원소 교환이다. Fig. 1의 용량은 두 효과가 합쳐진 최종 응답으로 둔다.
3. **국소 회복률 보고 시 최대·잔류·회복 깊이를 함께 남긴다.** Fig. S12에서 절대 회복 깊이는 비슷해도 최대 깊이가 달라 회복률 순위가 갈린다. 시험 종류와 길이척도를 붙이면 이를 거시 탈압률로 잘못 옮기는 일을 막을 수 있다.
4. **율속과 회차를 용량의 일부로 저장한다.** Table S1의 3.05 mAh cm⁻²에는 ‘0.1 C conditioning’, 159.0 mAh g⁻¹에는 ‘첫 0.5 C’, 90%에는 ‘0.5 C 300회 / 첫 0.5 C 대비’를 붙인다 [인쇄 p.3, SI S16]. 같은 표 행이라고 같은 운전점은 아니다.

## 10. 인용 가능 문장

아래 영어는 원문의 문장 또는 연속된 구절이다. **‘저자 해석’은 원인이 독립적으로 입증됐다는 뜻이 아니다.**

| 용도 | 원문 | 위치 |
|---|---|---|
| 건식 공정의 목적 | “Herein, we develop a composite cathode fabricated using a solvent-free (dry) process.” | p.1 |
| PTFE의 역할 | “A representative polymer binder for the dry process is polytetrafluoroethylene (PTFE), which forms fibrous linear binding and enables the manufacture of sheet-type composite cathodes.” | p.2 |
| 건조 바인더 전도도 | “The ionic conductivity of the ionomer in the fully dry state was measured to be 1.6 × 10⁻⁵ S cm⁻¹ at 25 °C.” | p.2 |
| 동위원소 증거의 범위 | “It should be noted that the large amount of ⁷Li still remains in the Li₆PS₅Cl−ionomer composite after cycling.” | p.2 |
| 바인더 분포 — 저자 해석 | “The uniformly dispersed ionomer provides continuous pathways for the conduction of Li⁺ ions and enhances the interfacial contact between the components of the composite cathode.” | p.2 |
| NCM 표면 조건 | “NCM was protected by a boron-based coating to prevent the interfacial side reactions with Li₆PS₅Cl.” | SI S2 |
| 전도도 펠릿 | “Both the solid electrolyte and the composites were cold-pressed at 310 MPa.” | SI S2 |
| 건식 혼합 | “The mixture was hand-mixed in a mortar and pestle at 80 °C for 1 h to ensure the homogeneity of the components.” | SI S2 |
| 전극 제조 | “Subsequently, the obtained flake was pressed under a constant load of 430 MPa to obtain the composite cathode.” | SI S2 |
| 두께의 대상 | “The resulting thicknesses of the solid electrolyte and composite cathode were 800 and 110 μm, respectively” | SI S2–S3 |
| 제조 분위기 | “All the processes were performed in a glove box (MBRAUN) filled with highly pure argon gas.” | SI S3 |
| SAICAS 반복 | “The measurements were repeated at least three times for each sample to ensure the reliability of the results.” | SI S4 |
| GITT 휴지 | “The cells were subjected to repeated discharge pulses (60 s) interrupted by 2 h of rest until the potential decreased to 2.4 V (vs. Li-In).” | SI S4 |
| 장기 성능 관측 | “The cell featuring a cathode without binder suffers severe capacity loss during cycling while the cell featuring a composite cathode prepared with PTFE demonstrates fair capacity retention up to the 150th cycle, before suffering large capacity fading.” | p.3 |
| 延遲 열화 — 저자 해석 | “The delayed capacity loss is ascribed to the limitation of adhesion strength through fibrous binding during the repeated expansion and contraction of the active NCM materials.” | p.3 |
| 계면 호의 배정 | “including charge-transfer resistance between NCM and Li₆PS₅Cl” | p.3 |
| EIS의 관측 차이 | “not only exhibits the lowest interfacial resistance but also experiences the lowest increase in the interfacial resistance after 300 cycles” | p.4 |
| DC-IR 추정법 | “The internal resistance of each cell during charge and discharge is determined by the linear regression analysis of plots of the change in voltage vs current (ΔV−i)” | p.4 |
| 단면 비교 시점 | “Cross-sectional morphologies of composite cathodes were examined by SEM images before and after 300 cycles to investigate the effect of binder on the interfacial contact after long-term cycling (Figure 3).” | p.5 |
| 저자가 제시한 열화 설명의 강도 | “The loss of the electrical conduction pathway due to the presence of large voids in these electrodes is likely the main cause of large capacity fading during cycling” | p.5 |
| 회복률 정의 | “their restored depths divided by their penetrated depths” | p.5 |
| 비교표의 추정값 주의 | “Data were estimated from published images or information because exact values are unavailable.” | Table S1 각주, SI S16; 별표 붙은 문헌값에 해당 |

## 11. 주의/한계

- **원문 내부 불일치 — 성형압 단위.** p.5에 “during pressing at 430 Ma”라고 인쇄되어 있다. SI S2의 flake 성형 및 적층 압착 방법은 두 번 모두 **430 MPa**이다. 카드의 공정 단위는 SI를 따랐다. 이 값을 운전 압력으로 옮기지 않는다.
- **원문 내부의 표 범위와 최상급.** Table S1 제목은 “Cycling performance of sulfide-based all-solid-state lithium batteries.”이나 S5 행의 전해질은 **Li₃YCl₆** [인쇄 S16]. p.3의 “the best cycling stability even at the highest areal capacity”는 표에 모은 서로 다른 조건의 비교다. 표에는 96.8%/200회, 95%/20회 등 90%보다 큰 유지율도 있고 율속·온도·음극·회차가 다르다. **300회와 높은 면적용량의 조합**으로 읽되, 같은 조건에서 모든 타 문헌을 이겼다고 쓰지 않는다.
- **원문 내부의 율속 혼동 여지.** Table S1 ‘This work’ 행에 3.05 mAh cm⁻²와 159.0 mAh g⁻¹ @ 0.5 C가 나란히 있으나, 로딩을 곱하면 각각 0.1 C와 0.5 C에 해당한다(§3-2 산술). 열 정의를 살리면 모순이 아니고, 같은 율속의 쌍으로 옮기면 수치가 맞지 않는다.
- p.5 일부 문장에서 **NMC**라 부르지만 시료 조성과 일관된 약칭은 **NCM**(LiNi₀.₇Co₀.₁Mn₀.₂O₂, p.1–2·SI S2)이다. 다른 조성 시료로 세지 않는다.
- **관측과 인과의 경계.** Fig. 3은 전·후 단면이고, Fig. 5는 설명도다. 접촉망 붕괴의 실시간 임계점, 기공 체적분율, 상별 힘이나 변형은 측정하지 않았다. PTFE가 약 150회에서 급락했다는 사실과 그때 섬유가 임계 접착력에 이르렀다는 해석은 다른 진술이다.
- **순환 전후·가압/탈압을 분리한다.** 순환 뒤의 void에는 전기화학적 부피 변화와 계면 변화의 영향이 들어간다. SEM 시편의 잔류 압력은 명시되지 않았고, 체결 토크만으로 운전 압력을 알 수 없다. 국소 압입 회복, 전극 탈형 후 회복, 충방전 수축은 서로 다른 시험이다.
- **외삽 제한.** 황화물 양립성은 55 °C·6일 EIS, 전기화학 안정성은 Pt 전극 CV, 상 안정성은 10일 보관 XRD 범위에서의 관찰이다 [인쇄 p.2, Fig. S4·S5·S7]. SAICAS의 반복수는 전지 반복수나 용량 오차막대가 아니다. 면내 F/SO₃⁻ 신호만으로 모든 계면의 연속 막 형성까지 판단하지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

서지는 Hong의 본문·SI 참고문헌 목록 기준이다. 다음 문헌의 결과를 Hong의 측정값으로 사용하지 않았다.

- **건식 시트 비교 [25], p.8**: Hippauf, F.; Schumm, B.; Doerfler, S.; Althues, H.; Fujiki, S.; Shiratsuchi, T.; Tsujimura, T.; Aihara, Y.; Kaskel, S. Overcoming Binder Limitations of Sheet-Type Solid-State Cathodes Using a Solvent-Free Dry-Film Approach. Energy Storage Mater. 2019, 21, 390–398.
- **부피변화와 접촉 열화 [35], p.9**: Koerver, R.; Zhang, W.; de Biasi, L.; Schweidler, S.; Kondrakov, A. O.; Kolling, S.; Brezesinski, T.; Hartmann, P.; Zeier, W. G.; Janek, J. Chemo-Mechanical Expansion of Lithium Electrode Materials − on the Route to Mechanically Optimized All-Solid-State Batteries. Energy Environ. Sci. 2018, 11, 2142–2158.
- **미세구조와 계면 저항 배정 [36], p.9**: Zhang, W.; Weber, D. A.; Weigand, H.; Arlt, T.; Manke, I.; Schröder, D.; Koerver, R.; Leichtweiss, T.; Hartmann, P.; Zeier, W. G.; et al. Interfacial Processes and Influence of Composite Cathode Microstructure Controlling the Performance of All-Solid State Lithium Batteries. ACS Appl. Mater. Interfaces 2017, 9, 17835–17845.
- **응집과 계면 접착 측정 구분 [46], p.9**: Byun, S.; Yu, J.-H.; Choi, J.; Yun, S.; Roh, Y.; Dzakpasu, C. B.; Park, S. H.; Oh, J.-G.; Hong, B. K.; Lee, Y. M. Unraveling the Cohesive and Interfacial Adhesive Strengths of Electrodes for Automotive Fuel Cells. J. Power Sources. 2020, 455, 227928.
- **황화물 압력 효과 [S12], SI S20**: Doux, J.-M.; Yang, Y.; Tan, D. H. S.; Nguyen, H.; Wu, E. A.; Wang, X.; Banerjee, A.; Meng, Y. S. Pressure Effects on Sulfide Electrolytes for All Solid-State Batteries. J. Mater. Chem. A. 2020, 8, 5049-5055.

## 13. [미확인] 목록

- 순수 SE 및 복합체의 압력별 기공률, 상별 진밀도, 기공 연산자, in-die/out-of-die별 두께, 탈형 직후 및 시간 경과 후 회복.
- 금형 지름·벽 재료·윤활·충전 높이, 양극 면적, 압력 상승률·유지시간·제하 속도, 11 N m 체결에 해당하는 실제 운전 압력. 롤 지름·롤 간극은 보고된 제조법의 항목이 아니다.
- 입도별 NCM 질량비, 바인더의 피복 두께·3D 연결성, PTFE 섬유 길이분포, 입자쌍별 접착력·마찰계수, 순수 SE의 압입·영률·항복·크리프.
- NMR에서 상별 Li 전류 분율, 절대 유효면적, GITT에서 독립 측정한 NCM 확산계수, 셀 EIS의 고유 등가회로 및 계면별 분리 저항, 단면 void의 정량 통계.
- 전지 수명 시험의 독립 셀 수·분산, 압입자 형상·하중 속도·유지시간. 외부 두 카드의 표 행 및 동일 제1저자·동년 카드 존재 여부는 **정본 확인 못 함 (API)**.

## 🔗 관련 카드

- [`lee2026_unveiling_ptfe_dry_electrode_digital_twin`](lee2026_unveiling_ptfe_dry_electrode_digital_twin.md) — b18 L468. PTFE 섬유와 건식 전극을 비교할 때 Hong의 **비섬유상 이오노머 대조군**을 연결한다.
- [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md) — b27 L431. 건식 시트의 기계적 안정성과 Hong의 **순환 뒤 NCM–SE void·내부 응집**을 연결한다.
- [`hippauf2019_dry_film_ptfe_sulfide_cathode_sheet`](hippauf2019_dry_film_ptfe_sulfide_cathode_sheet.md) — 이 논문 ref [25]: 건식 PTFE 시트 양극의 선행 · Fig. S8b PTFE 섬유 관찰의 비교 대상 · 입도 혼합 근거 (p.2) [메인 세션 연결 2026-11-30]
- [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) — 이 논문 ref [35]: NCM 반복 부피 변화 → PTFE 전극의 지연 용량 감소 해석의 근거 (p.3) [메인 세션 연결 2026-11-30]
- [`nam2018_dry_vs_slurry_mixed_electrode_binder_coverage_premixing_pouch`](nam2018_dry_vs_slurry_mixed_electrode_binder_coverage_premixing_pouch.md) — 이 논문 ref [20]: 습식 공정 · 절연 바인더 (NBR) 로 인한 성능 저하의 근거 (p.2) [메인 세션 연결 2026-11-30]
- [`sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking`](sakuda2016_se_particle_size_electrode_morphology_ncm111_li2s_p2s5_cracking.md) — 이 논문 ref [30]: 4 · 10 µm NCM 혼합으로 NCM–SE 접촉을 넓히는 입도 설계 근거 (p.2) [메인 세션 연결 2026-11-30]
- [`strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation`](strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation.md) — 이 논문 ref [31]: 같은 입도 설계 근거 (p.2) [메인 세션 연결 2026-11-30]
- [`zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane`](zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane.md) — 이 논문 ref [37] · SI [S14]: NCM–Li₆PS₅Cl 전하 이동을 포함한 계면 저항 배정 (p.3) · Table S1 비교 행 [메인 세션 연결 2026-11-30]
- [`doux2020_pressure_effects_sulfide_se_jmca`](doux2020_pressure_effects_sulfide_se_jmca.md) — 이 논문 SI [S12]: Table S1 의 문헌 비교 행 하나 (제조압 ↔ 운전압 구분의 원문) [메인 세션 연결 2026-11-30]
- [`janek2016_solid_future_battery_development`](janek2016_solid_future_battery_development.md) — 이 논문 ref [9]: ASSB 배경 (p.1 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`kato2016_high_power_assb_lsipscl_superionic`](kato2016_high_power_assb_lsipscl_superionic.md) — 이 논문 ref [10]: ASSB 배경 (p.1 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`zhou2019_solvent_engineered_argyrodite_li6ps5x_conductivity`](zhou2019_solvent_engineered_argyrodite_li6ps5x_conductivity.md) — 이 논문 ref [12]: 고체전해질 개발 배경 (p.1 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`adeli2019_halide_substitution_boosting_argyrodite`](adeli2019_halide_substitution_boosting_argyrodite.md) — 이 논문 ref [18]: 황화물 고이온전도 배경 (p.1 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`lee2020_silver_carbon_composite_anode_all_solid_state_li_metal`](lee2020_silver_carbon_composite_anode_all_solid_state_li_metal.md) — 이 논문 ref [26]: 무용매 (건식) 공정이 고려된 예 (p.2 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`hong2026_sulfide_cathode_binder_digitaltwin`](hong2026_sulfide_cathode_binder_digitaltwin.md) — 같은 재료 축 (LPSCl + NCM 복합 양극): 건식 PTFE ↔ 습식 NBR 바인더의 열화 비교 [메인 세션 연결 2026-11-30]
- [`lee2024_shear_force_dry_process_cathode_coverage`](lee2024_shear_force_dry_process_cathode_coverage.md) — 같은 공정 축: 건식 PTFE 공정의 ASSB 양극 SE 피복 (단면 둘레) [메인 세션 연결 2026-11-30]
- [`mun2025_dry_electrode_technology_assb_review`](mun2025_dry_electrode_technology_assb_review.md) — ASSB 건식 전극 (PTFE 섬유화 · 바인더) 종합 리뷰 [메인 세션 연결 2026-11-30]
- 제공된 메인 세션 기록에서 DOI 검색 0건, 쪽수 검색은 위 두 인용이지만, 독립 카드·동년 카드 존재 여부는 **정본 확인 못 함 (API)**. 제공된 후보 서지와 원문 사이의 실질적 차이는 없다. 외부 표 번호·2차 인용 수치는 확인 전이다.

<!-- 끝 보고
slug hong2022_li_conducting_ionomer_binder_dry_composite_cathode · 카드 약 230줄 · 크롭 첨부로 본 17 / 안 본 1(표는 SI 글로 읽음)
INDEX_DEM 절 제안: 흐름 밖 — 건식 복합 양극 / 바인더·계면 접촉·수송의 실험 대조
서지: 후보 서지 일치; queue 문서 제목 ‘manuscript 1..9’와 빈 저자란은 p.1 인쇄 서지로 대체
핵심 값: 이오노머/PTFE 300회 유지 90/24%; 국소 압입 회복률 0.66/0.47; 이오노머 180.7 mAh g⁻¹ @ 0.1 C
카드 문제: p.5의 430 Ma ↔ SI 430 MPa; Table S1의 혼합 율속·할라이드 포함·최상급 주의; 외부 표 번호 대조 보류
남은 [미확인]: 운전 압력, 압력별 기공·탈형 회복, 입자쌍 접착력
못 한 것: 정본 중복·동년 카드 확인, 파일 작업·크롭·INDEX 재생성·커밋·push (API)
comparison_vs_ours_DEM: 430 MPa 성형과 체결 토크 분리; 국소 압입 회복과 전극 탈압 구별; 접촉 유지와 이온 전도 기여 별도 대조
남의 카드에 넣을 줄: [Hong 2022 — 건식 이오노머/PTFE 양극의 접촉 유지·수송 대조](hong2022_li_conducting_ionomer_binder_dry_composite_cathode.md) (b18·b27)
의도 대조: 채움 (건식 이오노머 양극 실험; 이웃 표 위치는 대조 전)
-->
