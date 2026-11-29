<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `oguchi1986_contact_electrification_inorganic_binary_compounds`
본 카드 (꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 후보 표 N-119 · 정독 182.
쪽 표기: 이하 p. = PDF 쪽. p.1–7 ↔ 인쇄 pp.841–847 (인쇄 쪽 = 840 + PDF 쪽). p.1 위는 앞 논문의 참고문헌, p.7 아래 Technical Notes부터는 다음 논문이다. SI 없음.
값 표지: [인쇄] = 본문·표·캡션·그림 글자, [판독] = 첨부 크롭에서 인접 눈금 사이로 점 중심 또는 선을 보간한 근삿값(오차는 판독 폭이지 실험 오차가 아님), [카드 산술] = 명시한 식으로 계산, [미확인] = 받은 원문에 없음. [카드 판정]은 관측과 구분한 적용 판단이다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png, fig_9.png, fig_10.png.
첨부 안 되어 안 본 크롭: tab_1.png, tab_2.png. Table I·II의 재료명·입도·mesh는 PDF p.2·4의 인쇄 표와 쪽 그림으로 대조했다. 두 표는 전하 수치표가 아니다.
손 크롭·다시 자른 것 없음(크롭은 실행기 몫). 정본 확인 못 함 (API). -->

# 금속 황화물 13종에도 실측 대전열이 있다 — 표면 산화 철분말과 섞은 뒤 분리해 잰 전하는 양이온 전기음성도가 클수록 음으로 이동하지만, BaS는 양, FeS는 거의 0, CuS는 음이다. 황화물 회귀선은 중간 입도 10종의 비교척도이지 LPSCl의 전하나 믹서 접촉력은 아니다 — Oguchi · Journal of the Electrochemical Society · 1986

> slug `oguchi1986_contact_electrification_inorganic_binary_compounds` · DOI `[미확인]` · type `실험 — 이원 무기화합물 시약 분말–기준 분말 접촉 대전, Faraday cage blow-off, 조성·입도별 회귀` · PDF `83999766-119._Contact_electrification_in_inorganic_binary_compounds.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Contact Electrification in Inorganic Binary Compounds
> **저자 · 소속**: Toshihiko Oguchi and Masaaki Tamatani — Toshiba Corporation, Research and Development Center, Kawasaki 210, Japan · *Journal of the Electrochemical Society* **133**, No. 4, 841–847, April 1986 [인쇄 p.1 제목·저자·권호, p.2 머리글, p.7 끝 쪽] · DOI [미확인].
> **이웃 카드 (링크만)**: [`matsusaka2010_triboelectric_charging_powders_review`](matsusaka2010_triboelectric_charging_powders_review.md)
> **절대값 전이**: 안 된다 — 기준재와의 분리 후 얻은 분말 집단의 비중 보정 전하이다. 시약 조성·입도·습도·상대재가 지정된 값이며, 단일 접촉의 이동 전하, 부착력, LPSCl–NCM의 대전량 중 어느 것도 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**리뷰가 남긴 “황화물 자료가 있는가?”에는 ‘있다’가 답이다.** 증거는 황화물 이름만 열거한 초록이 아니라, **시료별 부호까지 읽을 수 있는 Fig. 10**, 회귀에 넣은 시료와 뺀 시료를 가르는 **Table II**, 식과 상관계수를 인쇄한 **p.5 본문**이다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 황화물에 대해서도 정확히 무엇이 “같은 경향”인가? | 한 음이온 계열 **안에서**, 금속 양이온의 일반화 전기음성도 χᵢ가 커지면 기준 철에 대한 시료의 평균적 대전 경향 Q₀가 음의 방향으로 이동한다. 황화물 중간 입도 적합은 **Q₀ = 160 − 23.1χᵢ**, r = **0.94**(원문 표기), Q₀ 단위 μC/g. | [인쇄] p.4 Table II, p.5 Fig. 8–10 및 왼쪽 본문 |
| 황화물이면 모두 음전하인가? | 아니다. 같은 철 기준에서 BaS ≈ +44, FeS ≈ 0, CuS ≈ −59, HgS ≈ −225 μC/g. FeS·HgS는 그림에 있지만 회귀에 넣지 않았다. | [판독] p.5 Fig. 10, 세로 주눈금 100 μC/g, 점 중심 ±4 μC/g; [인쇄] p.4 Table II, p.5 범례 |
| 음이온을 바꾸어도 같은 선인가? | 아니다. 산화물·불화물·황화물은 **각기 다른 선**이다. χᵢ = 10에서 산화물보다 불화물·황화물이 더 음이라는 방향은 본문·식이 일치한다. 차이의 크기는 본문 **80·135**와 인쇄 식 대입 **65·127 μC/g**가 다르다. | [인쇄] p.5 Fig. 8–10 본문; [카드 산술] §3-2 |
| 믹서에서 무엇을 먼저 확인할 수 있나? | 시료 부호를 어느 **상대재**에 대해 정했는지, 입도와 RH가 같은지부터 확인할 수 있다. 실제로 Ga₂O₃는 Al에 대해 **−16**, 철에 대해 **+25**, 석영에 대해 **+270 μC/g**이다. | [인쇄] p.3 Fig. 6, p.4 결과 본문 |

⛔ **한정어:** 질소는 **섞은 뒤 시료를 날려 분리하는 가스**다. 무수 질소 중 혼합, 황화물 전해질 실험, 믹서 벽 대전 실험, 압밀 또는 탈압 실험으로 인용하지 않는다. 주 측정 환경은 **약 60% RH**이고 흡습성 시료를 제외했다 [인쇄 p.3 「Humidity」].

## 0-1. ★ 고른 의도 대조

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| N-119: 믹서(대전) — 리뷰 카드의 “The same tendency is observed for metal fluorides and metal sulfides”에 황화물 자료가 있는지 원전에서 확인 | **채움** | p.1 초록·시료 절에 **36 oxides, 15 fluorides, 13 sulfides** [인쇄]. p.4 Table II에서 황화물 소·중·대 입도를 구별하고 p.5 Fig. 10에 전부 시료명과 점을 표시한다. ● 중간 입도 **0.3–0.5 μm**, ○ 그 밖의 입도 [인쇄 p.4–5]. 회귀는 중간 입도군, 상대재는 표면 산화 철분말, 응답은 Q/m 자체가 아닌 Q₀. |
| 가리킨 카드 b34 · L341(서지) · L33/L93(의도), 리뷰 p.5786의 “same tendency”가 원문과 같은가? | **채움 — 기울기의 방향이 같다는 뜻** | Fig. 9 불화물 **259 − 26.8χᵢ**, r = **0.89**; Fig. 10 황화물 **160 − 23.1χᵢ**, r = **0.94** [인쇄 p.5]. 두 계 모두 산화물처럼 하강하지만 절편·기울기·개별 부호가 같다는 뜻은 아니다. 제공된 2차 인용 문장에 원전과 충돌하는 수치는 없다. |
| 이 결과를 우리 믹서 재료에 쓸 수 있는 범위 | **측정·보고 방식은 쓸 수 있음; 대상 쌍의 값은 없음** | 마노 유발에서 분쇄한 시약 **40 mg**과 기준 Fe **20 g**을 섞고, 혼합물 **200 mg**에서 분리 후 전하를 읽었다 [인쇄 p.2]. 압분체 없음(누른 채/뺀 뒤 구분 해당 없음). 온도 수치·시료별 비중표·LPSCl·NCM·실제 벽과의 전하·부착력 [미확인]. |

## 1. 한 줄 요약

**분말 조성이 정하는 경향과 측정 조건이 정하는 값을 분리한 실험**이다. 같은 기준재·비슷한 입도에서는 양이온의 원자가까지 반영한 χᵢ로 대전열을 정리할 수 있지만, 한 분말의 전하 부호조차 접촉 상대를 명시하지 않고는 정할 수 없다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Toshihiko Oguchi and Masaaki Tamatani, Toshiba Corporation, Research and Development Center, Kawasaki 210, Japan | *Journal of the Electrochemical Society* 133(4), 841–847, April 1986 | [미확인] 첫 쪽·나머지 제공 쪽에 표기 없음 | 통상 실험실 조건에서 금속 이온 원자가가 안정한 이원 산화물·불화물·황화물 시약 분말. 표준 상대재 = 표면 산화 Fe; 추가 상대재 = Al 분말·석영사 | 실제 분말 접촉–분리 실험, 현미경 입도 분류, 최소제곱 경험식. DEM·MPM·입자별 역학 계산 아님 |

서지 근거 [인쇄]: p.1 논문 자체의 제목·저자·소속과 권호·첫 쪽, p.2의 *J. Electrochem. Soc.: Solid-State Science and Technology* 및 *April 1986*, p.7의 끝 쪽. 원고 제출 **July 12, 1985**, 수정본 접수 **Oct. 30, 1985**; 저자들은 이 연구를 Detroit 학회 **Paper 320**으로 발표했다고 적었다 [인쇄 p.7]. 큐의 `168C.tif`는 인쇄 논문명이 아니다. 후보 표의 저자·제목·학술지·권·쪽·해와 인쇄 서지는 일치한다.

## 3. 핵심 수치

### 3-1. ★ 황화물 원자료 — 전하의 부호, 회귀 포함 여부를 함께 읽기

아래 입도 분류는 **Table II [인쇄 p.4]**의 분쇄 후 일차입자 관찰 결과다. 소 = **0.1–0.3 μm**, 중 = **0.3–0.5 μm**, 대 = **>1 μm 입자를 포함**(전 입자의 하한이 아님). 수치 두 열은 모두 **[판독] p.5 Fig. 10**이다. 가로축 χᵢ의 0·10·20(사이 보조눈금 5), 세로축 Q₀의 +100·0·−100·−200 μC/g 사이에서 각 기호 중심을 보간했다. 대략 **χᵢ ±0.2, Q₀ ±4 μC/g**. 이는 원 논문의 수치표 또는 실험 오차 막대가 아니다.

| 황화물 | Table II 입도 / Fig. 10 기호 | χᵢ ≈ | 철에 대한 시료 Q₀ ≈ (μC/g) |
|---|---|---:|---:|
| BaS | 중 ● | 4.5 | +44 |
| SrS | 중 ● | 4.9 | +34 |
| CaS | 중 ● | 4.9 | +29 |
| Ag₂S | 중 ● | 5.6 | +7 |
| La₂S₃ | 중 ● | 7.7 | +29 |
| Ce₂S₃ | 중 ● | 8.2 | +10 |
| MnS | 중 ● | 7.3 | −22 |
| CuS | 중 ● | 10.0 | −59 |
| Ga₂S₃ | 중 ● | 11.0 | −111 |
| Sb₂S₃ | 중 ● | 13.2 | −173 |
| ZnS | 소 ○ | 7.9 | −108 |
| HgS | 소 ○ | 9.3 | −225 |
| FeS | 대 ○ | 8.9 | 약 0 |

**무엇을 포함한 선인가:** 전체 **13종** [인쇄 p.1] 중 **10종** [카드 산술: 13 − 소 2 − 대 1, p.4 Table II]만 실선 적합에 들어간다. Fig. 10의 파선은 황화물의 다른 적합이나 신뢰구간이 아니라 **산화물 선**이다 [인쇄 p.5 Fig. 8–10 캡션]. 소립 HgS와 ZnS는 실선보다 음의 쪽으로 멀리 떨어지고 대립 FeS는 0 근처다. 중간 입도 안에서도 La₂S₃·Ce₂S₃처럼 평균선보다 양의 쪽에 있는 점이 있다. **적합선의 영점은 개별 재료의 부호 판정선이 아니다.**

### 3-2. 세 계열의 회귀식 — 무엇을 회귀했으며 숫자가 어디까지 맞는가

- **종속변수 [인쇄 p.2]**: \(Q_0=(Q/m)\rho\). Q는 시료 쪽 전하(μC), m은 **시료** 질량(g), ρ는 문헌 [20]의 **specific gravity**. 저자의 Q₀ 표기 단위는 μC/g이다. 기공 계산용 진밀도를 보고한 것이 아니다.
- **독립변수 [인쇄 p.4–5, Fig. 7→8]**: 원소의 Pauling 전기음성도 χ₀에 금속 이온 원자가 Z를 반영한 \(\chi_i=[1+2(b/a)Z]\chi_0\). 이온화 퍼텐셜로 구한 b/a가 거의 모든 금속 이온에서 **0.7–1.3**이어서 저자들은 **1로 근사**했다. χᵢ는 접촉 실험에서 측정한 일함수가 아니다.
- **적합 [인쇄 p.5 Fig. 8–10]**: 같은 계열의 **중간 입도** 점에 최소제곱 직선을 맞춘다. r은 원문이 **양수로 인쇄한 값**을 그대로 적는다. 전하 변화의 방향은 r 표기의 부호가 아니라 **식의 음의 기울기**에서 읽는다.

| 계열 | 적합식 Q₀ (μC/g), r [인쇄 p.5] | χᵢ = 10에서 Q₀ [카드 산술, 왼쪽 식 대입] | 적합선의 Q₀ = 0인 χᵢ [카드 산술, 절편/기울기 크기] |
|---|---|---:|---:|
| 산화물, Fig. 8 | 427 − 37.1χᵢ, r = 0.93 | 427 − 371 = **+56** | 427/37.1 ≈ **11.51** |
| 불화물, Fig. 9 | 259 − 26.8χᵢ, r = 0.89 | 259 − 268 = **−9** | 259/26.8 ≈ **9.66** |
| 황화물, Fig. 10 | 160 − 23.1χᵢ, r = 0.94 | 160 − 231 = **−71** | 160/23.1 ≈ **6.93** |

**직접 검산:** 저자는 χᵢ = 10에서 산화물에 대한 음의 이동 크기를 불화물 **80**, 황화물 **135 μC/g**로 기술한다 [인쇄 p.5]. 인쇄 식으로는 각각 **56 − (−9) = 65**, **56 − (−71) = 127 μC/g** [카드 산술]. **순서는 같고 간격은 같지 않다.** 인용할 때 “본문의 이동량”과 “인쇄 회귀식의 차”를 구분한다. 기울기들도 다르므로 전 χᵢ 구간에 일정한 이동량을 더하거나 빼지 않는다.

### 3-3. Blow-off 시간·입도·습도 — 회귀 전에 확인할 세 가지

| 계열 | 특징점과 판독 방법 | 의미 |
|---|---|---|
| **Fig. 3, p.3** 시간–Q/m | [판독] 가로 0–10–20–30 s, 세로 10–20–30 μC/g 사이 선 보간(약 ±0.4 s, ±1 μC/g). 분사 시작 직후 급상승, **약 1 s에 21**, **약 3 s에 25**, **약 7 s부터 26 μC/g** 부근의 평탄부가 기록 끝 약 26 s까지 이어진다. | [인쇄 p.2] 판정은 **분사 20 s 후 포화값**. 이 그림의 세로축은 **Q/m**, Fig. 4–10은 **Q₀**다. ‘대표’ 시료명·평균에 대한 위치 [미확인]. 믹서에서 전하가 생기는 시간상수가 아니다. |
| **Fig. 4, p.3** 잘 분산한 α-Al₂O₃ | [인쇄 p.3] 실험 범위 **0.5–10 μm**. [판독] 가로 0–5–10 μm(작은 눈금 1), 세로 간격 20 μC/g, 점 중심 약 ±0.1 μm·±2 μC/g. 왼쪽 끝 **약 83**, **1 μm에서 38**, **2 μm에서 31**, **5 μm에서 6**, 오른쪽 끝 **약 3 μC/g**. | 대략 역비례. 같은 화학종도 미세 분말이 훨씬 큰 Q₀를 낸다. 모든 황화물에 공통인 입도 보정식을 구한 것은 아니다. |
| **Fig. 5, p.3** MgO | [판독] RH 약 **45 / 54 / 60 / 80%**에서 점이 각각 **+277 / +294 / +262 / +205 μC/g** (계열마다 8–9 점 중 네 RH 의 특징점 — 67 · 71 · 76 % 점과 TiO₂ 의 56 % 점은 이 표에 적지 않았다). 이하 세 계열 공통: RH 주눈금 10%p, Q₀ 주눈금 100 μC/g, 점 중심 약 ±1%p·±6 μC/g. | 중간 RH 근처 완만한 최대, 높은 RH에서 크기 감소. 양 부호 유지. |
| **Fig. 5, p.3** TiO₂ | [판독] 같은 RH에서 **−150 / −126 / −178 / −76 μC/g**. | 저습 쪽에 산포가 있고 고습 쪽으로 0에 접근한다. ‘전하 감소’는 음의 값이 더 작아진다는 뜻이 아니라 **절대량 감소**다. |
| **Fig. 5, p.3** V₂O₅ | [판독] 같은 RH에서 **−275 / −255 / −286 / −129 μC/g**. | 고습 쪽에서 0으로 향하는 변화가 크고, 부호는 바뀌지 않는다. |

[인쇄 p.3] 저자의 요약은 **60% RH 아래 거의 일정**, 그 위에서 크기가 줄어 **80% RH에서는 약 절반**, 본 측정은 **약 60% RH**다. 이는 세 시료에 똑같은 계수를 곱하는 보정식이 아니다(특히 MgO, §11). Fig. 5는 **산화물 세 종**뿐이다. 황화물 각각의 습도 곡선은 없다.

### 3-4. 상대재를 바꾸면 — Fig. 6은 황화물이 아니라 산화물 시험

Q₀ 단위 μC/g. [인쇄]는 p.4 첫 단의 본문값 우선. 나머지 [판독]은 p.3 Fig. 6에서 **Al·Iron·Quartz 세 세로선과 시료 선의 교점**을 세로 주눈금 100 μC/g 사이로 읽은 값(약 ±5, HfO₂ 철 교점은 ±8 μC/g)이다.

| 시료 | Al → Fe → Quartz에 대한 시료 Q₀ | 부호·순서에서 읽을 점 |
|---|---|---|
| MgO | **+240 → +270 → +340** [인쇄] | 줄곧 양. |
| Al₂O₃ | **≈+83 → +83 → +270** [판독] | Al과 철 사이에서 거의 수평. Al₂O₃ 시료와 Al 분말 표면을 동등하게 볼 수 없다. |
| Ga₂O₃ | **−16 → +25 → +270** [인쇄] | 같은 물질의 부호 반전. |
| HfO₂ | **−55 → +46 → +340** [인쇄]; Fig. 6 철 교점은 **≈+95** [판독] | 철에서의 숫자에 본문–그림 차이가 있다. 상대재 변경 시 서열도 크게 이동. |
| ZrO₂ | **≈−18 → −15 → +112** [판독] | 석영 상대에서 양으로 전환. |
| TiO₂ | **≈−275 → −128 → +135** [판독] | Al 상대에서는 SiO₂보다 음, 석영 상대에서는 ZrO₂보다 양. |
| SiO₂ | **≈−207 → −205 → 0** [판독] | 석영은 SiO₂ 위치와 거의 겹친다. |
| Nb₂O₅ | **−290 → −210 → 0** [인쇄] | 철에 대해 강한 음이지만 석영에 대해서는 거의 없다. |

저자는 HfO₂·TiO₂를 제외한 대체적 서열을 **(+) MgO–Al₂O₃–Ga₂O₃–ZrO₂–SiO₂–Nb₂O₅ (−)**로 적는다 [인쇄 p.4]. 0 위치로 본 상대재의 자리는 Al이 Al₂O₃와 Ga₂O₃ 사이, 철이 Ga₂O₃와 ZrO₂ 사이, 석영이 SiO₂ 자리다. **상대 순서가 대체로 보존된다는 관측과 절대 전하가 보존된다는 주장은 다르다.** 이 상대재 교체 시험을 황화물 전체에 대해 반복한 자료는 없다.

### 3-5. 왜 원소 χ₀가 아니라 이온 χᵢ인가 — Fig. 7–9를 Fig. 10과 같이 읽기

- **Fig. 7, p.4 — 산화물, χ₀.** [인쇄] 같은 원자가 안에서 대체로 하강하지만, χ₀가 **0.5** 증가할 때 변화 크기가 **100–400 μC/g**이고, χ₀ = **1.5**에서는 원자가 한 단계 상승에 **100–200 μC/g** 음의 이동이 겹친다. [판독] 가로 주눈금 0.5, 세로 100 μC/g, 약 ±0.03·±5 μC/g. 2가 계열의 ZnO **(1.6, +170)**, PbO **(1.8, +149)**, HgO **(1.9, +94)**; 3가 계열에서 Al₂O₃ **(1.5, +83)** → Fe₂O₃ **(1.9, −23)**; 4가 계열에서 ZrO₂ **(1.4, −17)** → TiO₂ **(1.5, −116)** → SnO₂ **(1.95, −145)**; 5가 계열에서 Ta₂O₅ **(1.5, −205)**, V₂O₅ **(1.6, −310)**. **χ₀ ≈ 1.5인 점들끼리도 부호가 갈린다.**
- **Fig. 8, p.5 — 산화물, χᵢ.** 같은 결과를 원자가 보정 가로축으로 다시 그리자 여러 원자가가 한 하강 경향에 모인다. [판독] 가로 주눈금 10(보조 5), 세로 100 μC/g, 약 ±0.3·±5 μC/g. 중간 입도 ●의 ZnO **(7.8, +170)**, PbO **(8.8, +147)**, TiO₂ **(13.4, −127)**, V₂O₅ **(17.5, −291)**. ○ 중 SnO₂ **(16.9, −145)**와 MoO₃ **(23.1, −257)**도 별도로 보인다. 가장 오른쪽 MoO₃까지 포함한 적합이 아니다. MgO의 높은 쪽 끝은 철 상대 **+270 μC/g** [인쇄 p.4]. Fig. 7→8 재도시의 세로값 차이는 §11.
- **Fig. 9, p.5 — 불화물, χᵢ.** [판독] 가로 주눈금 10(보조 5), 세로 100 μC/g, 약 ±0.2·±4 μC/g. 낮은 χᵢ 끝의 LiF **(3.1, +158)**, BaF₂ **(4.7, +157)**에서 MgF₂ **(6.2, +104)**, ZnF₂ **(8.1, +55)**, CdF₂ **(8.4, +17)**를 거쳐 FeF₂ **(9.1, −50)**, FeF₃ **(13.3, −172)** 쪽으로 내려간다. ○ DyF₃ **(8.5, +145)**는 그 부근의 ●보다 훨씬 양이고, ○ AlF₃ **(10.6, −39)**는 음이다. 실선은 불화물 중간 입도, 파선은 산화물. 교차 여부를 근거로 관찰 범위 밖의 서열을 정하지 않는다.
- **Fig. 10, p.5 — 황화물, χᵢ.** 전 점은 §3-1. 예컨대 **ZnO ≈ +170, ZnF₂ ≈ +55, ZnS ≈ −108 μC/g** [판독 p.5 Fig. 8–10, 위 판독 폭]로 같은 금속의 예에서도 음이온에 따라 부호가 달라진다. 다만 ZnS는 **소립**, 나머지 둘은 **중간 입도** [인쇄 p.4 Table II]이므로 이 세 점의 차이 전부를 음이온 효과량이라고 하지 않는다.

### 3-6. 관측과 기전 설명을 가르기

| 구분 | 논문이 말하는 내용 | 증거의 성격 |
|---|---|---|
| 분말 부착 | Fig. 1에 큰 철 입자의 표면에 분포한 작은 MgO 입자가 보인다. 두 사진 모두 **10 μm scale bar** [인쇄 p.2]. | 표면에 붙은 것은 관측. 그 부착의 원인이 접촉 대전력이라는 것은 저자의 **“presumably”** 해석이다. 전기력과 다른 부착력을 분해하지 않았다. |
| 입도·표면 | 큰 입자가 있는 시료는 작은 \|Q₀\| 쪽으로, 일부 소립 시료는 큰 \|Q₀\| 쪽으로 벗어난다. 저자는 접촉점 수·비표면적, 응집한 이차입자, 분쇄로 노출된 깨끗한 표면을 논의한다 [p.2–3, p.5]. | Fig. 4에 입도 효과 실측. 실제 접촉점 수, 이차입자 분포, 표면 오염 제거량은 측정하지 않았다. |
| 산화물의 산–염기 해석 | 큰 χᵢ 금속은 표면 산소의 전자를 끈다. 수산기·물층이 있으면 H가 양성자로 떠나기 쉬운 **Brønsted 산** 표면, 수산기가 없어도 전자 부족 표면이 전자를 받는 **Lewis 산**으로 음대전 경향을 설명한다 [인쇄 p.6]. 수중 영전하점 ZPC와 χᵢ의 관계는 문헌을 들어 비교한다. | 전하 운반자가 양성자인지 전자인지 구분한 실험이 아니다. ZPC도 이 시료들에서 새로 잰 값이 아니다. |
| 음이온 효과 | 수중 대응 산의 pKₐ는 H₂O **15.74**, H₂S **6.96**, HF **3.17**. 수중 산 세기는 H₂O < H₂S < HF여서 황화물이 불화물보다 더 음으로 가는 순서를 설명하지 못한다. 기상 염기 양성자 친화도는 OH⁻ **375**, F⁻ **367**, SH⁻ **346 kcal/mol**로, 짝산의 산 세기 H₂O < HF < H₂S는 대전 이동 순서와 같다 [인쇄 p.6, 원문 ref. 27]. | **순서의 일치**이지 기상 전하 이동을 검출한 것이 아니다. 저자는 산화물→황화물의 **기울기 변화 원인은 불명**이고 불화물·황화물의 ZPC 자료가 적다고 명시한다. |
| 복잡 조성으로의 확장 | 이원 화합물들의 경향 조합으로 더 복잡한 조성을 추정하자고 제안한다. Zn₂SiO₄·Zn₃(PO₄)₂가 ZnO보다 음 쪽이라는 예는 ref. 28. 나일론을 기준으로 한 시험에서는 MgO가 양, ZnO보다 χᵢ가 큰 산화물은 음이라 나일론을 MgO–ZnO 사이에 놓는다 [인쇄 p.6]. | 다성분 황화물의 혼합 규칙·계수·검증은 없다. 나일론 상대 시험도 실제 믹서 벽에 대한 정량식이 아니다. |

## 4. ★ 방법

### 4-1. 시료 준비에서 판독까지

| 순서 | 재료·장치·조건 [인쇄] | 원문 문장 · 위치 |
|---|---|---|
| 기준재 | 기본은 **표면 산화 철**, 200/300 mesh: 200 mesh 공칭 개구 **74 μm** 통과, 300 mesh **44 μm** 잔류. 추가로 Al **100/200 mesh (149–74 μm)**, 석영사 **20/60 mesh (840–250 μm)**. Fe는 전자사진용 carrier. Fe 공급처 Nippon Teppun, Al은 Kojundo Kagaku Kenkyusho, 석영사는 Wako Pure Chemical Industries. | “A standard reference to come into contact with the samples is a surface-oxidized iron powder having a 200/300 mesh particle size” (p.1–2, Table I). |
| 분쇄·혼합 | 시료 **40 mg**, 마노 유발에서 손분쇄. 여기에 철 **20 g**(또는 Al·석영 **10 g**)을 넣고 유봉으로 부드럽게 섞은 후 **100 ml polyethylene bottle**에서 **1 min 동안 40회** 흔든다. 용기는 PE이나, PE 자체를 기준재로 측정한 것이 아니다. | “A 40 mg sample powder is thoroughly hand ground in an agate mortar.” “This mixture is transferred into a 100 ml polyethylene bottle and shaken 40 times for 1 min for thorough mixing.” (p.2) |
| 입도·환경 | 분쇄 후 **×320** 현미경 관찰로 Table II의 세 입도군을 나눈다. 극단적으로 크고 단단한 입자 또는 극미세 시료는 제외. 통상 실험실 조건, 주 측정 약 **60% RH**. | “In the present study, measurement was performed under about 60% RH.” (p.3). 분급 근거 p.3–4 Table II. |
| 분리 | 혼합물 **200 mg**을 Faraday cage의 **400 mesh stainless steel filter** 위에 놓는다. 위 노즐에서 **1 kg/cm²**(원문 압력 표기) 압축 N₂를 분사하면 작은 시료가 망 아래로 나가고 굵은 상대재는 망 위에 남는다. 케이지가 전위계에 연결된다. | “Only the sample is blown-off through the filter, and the reference, with charge equivalent but opposite in polarity to that of the blown-off sample, is left in the cage.” (p.2 Fig. 2) |
| 부호·blank·반복 | 전위계는 잔류 쪽을 읽으므로 시료는 **반대 부호**. **20 s** 후 포화값. 상대재만 분사한 blank는 Fe **−0.008**, Al **+0.0005**, 석영사 **−0.02 μC**. 혼합물에서 통상 읽은 범위 **−0.03∼+0.03 μC**. 기준재의 미세분이 망을 통과해 blank를 남긴다고 설명. blank 보정, **적어도 3회** 평균. | “Charge polarity for a sample is opposite to that obtained by the electrometer” (p.2, Fig. 3 해설). “Reproducibility for the blow-off experiments for a sample was found to be within 10%.” (p.3) |
| 비교값 | 질량당 전하에 비중을 곱해 Q₀로 표시. 시료별 비중은 ref. 20에서 취했다. 중간 입도 내 차이만으로도 시료 간 blow-off 전하가 **factor of 2 이내**로 흔들릴 수 있다는 저자 추정은 반복 재현성 **10% 이내**와 다른 개념. | “The quantity Q₀ is proportional to a charge amount per unit surface area for the sample.” (p.2); 입도에 따른 산포 추정 p.3. |

**장치의 경계:** Fig. 2 [인쇄 p.2]의 번호는 **1** Faraday cage, **2** 혼합물, **3** mesh holder, **4** stainless steel mesh filter, **5** blown-off sample, **6** nozzle. 유발 재질·혼합 용기 재질과 용량·망 규격은 있으나 노즐 직경·시료층 높이·케이지 내경·기체 유량은 없다. **1 kg/cm²는 노즐 공급가스 압력이지 분말 성형압이 아니다.**

### 4-2. 이 묶음의 네 질문

| 질문 | 답 · 원문 위치 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말했나? | **아니다.** p.2의 “The blow-off charge is considered proportional to the number of contact points between the sample and reference surfaces”는 **전하와 실제 접촉점 수**에 대한 가정이다. 점접촉 법칙의 유효 겹침·상대밀도 한계에 대한 진술이 아니다. |
| (ii) 소성·큰 변형의 계산 난점, 우회·비용은? | **없음.** “Samples are reagent powders of 36 oxides, 15 fluorides, and 13 sulfides” (p.1). 실제 시약을 분쇄·혼합했다. 계산은 χᵢ 변환과 계열별 회귀뿐이다. 입자 수, 소성 접촉식·물성 맞춤·적분기·격자·계산시간은 해당하지 않는다. |
| (iii) 2D인가 3D인가, 전이에 대해 무엇을 말하나? | **실물 분말 집합의 실험**, 2D/3D 수치모델 없음. “Figure 1 shows scanning electron micrographs of the mixture.” (p.2). SEM 표면 사진과 입도 관찰로 3D 접촉망을 재구성하지 않았으며 2D→3D 전이에 대한 말 없음. |
| (iv) 탈압·되돌아옴을 다뤘나? | **없음.** “Compressed (1 kg/cm²) nitrogen gas spurts from the upper nozzle of the Faraday cage, and separates the mixture into sample and reference.” (p.2). 여기의 분리는 가스에 의한 시료–기준재의 분리이지 압분체의 하중 제거가 아니다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2 MgO 미분이 철 표면에 분포한 SEM, 서로 다른 시야에 10 μm 척도 [인쇄] | 부착의 관측과 원인·부착력의 추정을 구분 |
| Fig. 2 · `fig_2.png` | p.2 질소 노즐→혼합층→망→배출구, 전위계는 케이지 쪽 | 포집한 쪽과 보고할 시료 부호 확인 |
| Fig. 3 · `fig_3.png` | p.3 분사 시간에 따른 Q/m의 급상승과 포화 | 혼합 시간과 판독 시간을 분리(§3-3) |
| Fig. 4 · `fig_4.png` | p.3 α-Al₂O₃의 입도가 커질수록 Q₀ 감소 | 같은 재료의 입도 효과 대조(§3-3) |
| Fig. 5 · `fig_5.png` | p.3 MgO·TiO₂·V₂O₅의 습도별 Q₀, 세 계열 모두 부호 유지 | 고습에서의 절대량 감소를 시료별로 기록 |
| Fig. 6 · `fig_6.png` | p.3 산화물별 Al→Fe→Quartz 상대재 교체, 일부 부호 반전 | 믹서 벽 후보마다 별도 기준이 필요한 근거(§3-4) |
| Fig. 7 · `fig_7.png` | p.4 산화물 Q₀–χ₀; 원자가 II·III·IV·V에 따라 선이 갈림 | 원소 χ₀만 썼을 때 남는 차이 |
| Fig. 8 · `fig_8.png` | p.5 산화물 Q₀–χᵢ; ● 중간 입도, ○ 소·대 입도, 실선은 ● 적합 | 일반화 전기음성도와 회귀 표본의 정의 |
| Fig. 9 · `fig_9.png` | p.5 불화물 실선과 산화물 파선 | 리뷰 문장의 불화물 쪽 근거 |
| Fig. 10 · `fig_10.png` | p.5 황화물 실측점·황화물 실선·산화물 파선 | **채택의 직접 근거**. 시료별 양·음·0 근처를 Table II와 함께 사용(§3-1) |

## 6. Post-processing ★

1. **읽은 쪽 → 시료 쪽.** 같은 전위계 부호 관례의 혼합물 판독 \(C_\mathrm{mix}\)와 상대재 단독 \(C_\mathrm{blank}\)를 쓰면, 시료 쪽은 \(Q_\mathrm{sample}=-(C_\mathrm{mix}-C_\mathrm{blank})\)라는 뜻이다 [카드 산술: p.2의 blank 차감과 반대 부호를 한 식으로 씀]. 특히 석영 blank의 크기는 혼합물 통상 신호와 같은 자릿수이므로 0 근처 부호를 보정 전 신호로 판정하지 않는다.
2. **어느 질량으로 나눴나.** m은 망에 올린 혼합물 전체가 아니다. 균일 혼합·선택 손실 없음 가정에서 철 배합 aliquot의 시료는 \(200\,\mathrm{mg}\times0.040/(20+0.040)\simeq0.399\,\mathrm{mg}\), Al·석영 배합에서는 \(200\times0.040/(10+0.040)\simeq0.797\,\mathrm{mg}\) [카드 산술, p.2 배합량]. 이는 **명목 시료 질량**이며 실제 날아간 질량을 회수·계량한 값은 아니다.
3. **Q₀와 면전하밀도를 구분한다.** 저자는 비중 차이를 줄이기 위해 \(Q/m\)에 비중을 곱한다 [인쇄 p.2]. 예를 들어 지름 d의 균일한 구, 표면전하밀도 σ, 질량밀도 \(\rho_m\)를 가정하면 \(Q/m=6\sigma/(\rho_m d)\)이고 \(\rho=\rho_m/\rho_\mathrm{water}\)일 때 \(Q_0=6\sigma/(\rho_\mathrm{water}d)\) [카드 산술: 구의 면적/질량비]. **같은 d일 때** σ와 비례할 뿐 d 의존성은 남는다. 실측 비표면적으로 나눈 C/m²도, 개별 입자의 q도 아니다.
4. **적합 표본을 먼저 고정한다.** Table II에서 입도군을 정한 뒤 Fig. 8–10의 ●만 직선 적합에 쓴다 [인쇄 p.4–5]. ○는 이상치로 지워진 측정 실패가 아니다. 모든 점을 전사해 재적합한 식과 원문 식을 같은 것으로 취급하지 않는다.
5. **회귀→재료쌍은 예측 단계다.** 저자는 개별 점보다 계열 평균선을 고유 대전 경향에 가까운 것으로 보고, 계열 내 더 작은 χᵢ 쪽이 양이 되며 차이가 크면 이동량도 크리라고 제안한다 [인쇄 p.5–6]. 실제로 측정한 것은 **시료–기준 분말** 조합이다. 황화물–황화물의 모든 쌍을 측정한 전하 행렬도, Q₀ 차이를 한 번의 충돌당 Δq로 바꾸는 법칙도 없다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 위치 · 조건 |
|---|---|
| 분말 상태 | 분쇄한 이원 시약, 황화물 중간 입도 **0.3–0.5 μm** [인쇄 p.4 Table II]; 큰 표면 산화 Fe에 접촉한 뒤 분리. 압축 시편 없음. |
| 흐름 밖 대전 지표 | \(Q_0=(Q/m)\rho\) [인쇄 p.2]. 황화물 **160 − 23.1χᵢ**, r = **0.94** [인쇄 p.5 Fig. 10 문단]. 약 **60% RH** [인쇄 p.3]. |
| 구조·역학 | MgO–Fe 부착의 SEM [p.2 Fig. 1]. 접촉력·피복률·기공률·압력별 밀도·Heckel·탈압 변위·수송 [미확인]. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 가져갈 것 | 못 주는 것 · 견줄 조건 |
|---|---|---|
| **흐름 밖: 믹서 대전 / 결과 전 대조 항목** | 비교할 결과를 “해당 상대재·입도·RH에서 분리한 시료의 부호와 Q/m”로 미리 정의한다. 계열 서열과 단일 시료의 부호를 나눠 기록한다. Fig. 6의 Ga₂O₃ 부호 반전과 Fig. 10의 양·음 황화물이 그 이유다. | 문헌 회귀식은 화학 조성의 정성 비교용이다. 실제 믹서 벽 및 AM–SE, AM–AM, SE–SE 쌍의 부호·전하·부착력은 새 실험 대상. |
| **단계 0** | 관측량의 분모와 기준을 먼저 고정하는 보고 방식만 차용: 여기서는 시료 질량·잔류 전하의 부호·blank·상대재가 그것이다(§6). | 기공 연산자나 기공 판정 기준을 제시한 논문은 아니다. |
| **단계 5·7 / 후보 D0** | 간접: 압밀 전 배치에서 서로 다른 입자가 부착할 가능성을 검토할 때 비교할 *혼합 전후 분말 관측*을 준다(Fig. 1·10). DEM의 접촉망 수송·퍼콜레이션·충전(Furnas dip)·힘 사슬·파괴와는 구별한다. | 압밀 후 형상·피복·이온/전자 수송, 전하→쌍힘 변환식 없음. MPM의 소성 형상 변화·부피 보존 공극 채움·변형률/응력장도, 두 모델 공통의 기공·Heckel도 측정하지 않았다. |
| **랩 기준·모델 대조의 경계** | 우리 랩 고정 기준은 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**. 우리 DEM의 **18배 연화·E_eff 1.35 GPa·Heckel P_y 138 MPa**, MPM의 **E 1.53 GPa·σ_y 0.30 GPa·ν 0.49**는 [B]의 우리 값으로만 둔다. **나란히 놓을 이 논문의 역학 측정값은 없다.** | DEM의 유효 E는 재배열·입계 미끄럼·미세 파괴 등 빠진 기전을 묶은 값이지 물성이 아니다. DEM·MPM은 각각 실험에만 맞춘다. 상호 일치는 교차검증, 어긋남은 모델 한계의 정량이며, 이 논문의 대전 회귀는 어느 쪽의 보정 목표도 아니다. |
| **직접 근거 없음: 단계 1·2·3·4·6; 후보 A′-0·A·A′·B·C·C′·M0; U0·U1·U2·U3·U4·U5·U6; R1·R2·R3·R4·R5·R6·R7** | 없음. | 메모리·접촉장·해상도·가압/탈압·소성·하중 분담·압밀 파라미터에 대한 자료 없음. blow-off 분리를 역학의 미끄럼·분리 시험으로 세지 않는다. |

## 9. 적용 인사이트

- **상대재를 실험 요인으로 둔다.** “시료가 음이다” 대신 “어떤 표면 상태의 상대재에 대해, 어떤 쪽에서 읽은 전하가 음이다”라고 쓴다. 벽 재질이 바뀔 때는 같은 부호를 가정하지 말고 같은 시료를 다시 잰다(p.3–4 Fig. 6).
- **분말 실험 기록에 입도군·분쇄/응집 상태·RH·상대재 단독 blank·혼합량·분리 판독 시점을 남긴다.** 특히 배출된 미분과 남은 carrier 중 어느 쪽을 전위계로 읽었는지 기록해야 부호를 재현할 수 있다(p.2–4 Fig. 2–5, Table II).
- **비교 그림에는 회귀 제외점도 남긴다.** Fig. 10에서 HgS·ZnS·FeS를 지우면 “어떤 황화물의 부호와 양을 얼마나 믿을 수 있나?”에 답할 수 없다. 실선의 대상과 점의 모집단을 따로 밝히는 방식을 차용한다.
- **황화물 전해질의 전하나 코팅력을 이 식에서 생성하지 않는다.** 이원 시약의 결과는 실험할 이유를 주지만, 실제 분말 표면·벽·분위기가 다른 조건에서 필요한 비교는 **별도의 쌍 실험**이다. SEM에서 부착을 보는 것과 그 힘을 정량하는 것도 나눈다.

## 10. 인용 가능 문장

아래는 원문의 영어 문장 또는 문장 안 연속 구절이다. 쪽은 PDF 기준이며, 측정·해석·한계를 구분했다.

| 쓰임 | 원문 | 위치 |
|---|---|---|
| 대상 | “Samples are reagent powders of 36 oxides, 15 fluorides, and 13 sulfides, having stable valency of metal ions under ordinary laboratory conditions.” | [인쇄] p.1 |
| 실험 목적 | “In this paper, the charging tendency of many inorganic binary compounds is measured by using the blow-off apparatus.” | [인쇄] p.1 |
| 분쇄 | “A 40 mg sample powder is thoroughly hand ground in an agate mortar.” | [인쇄] p.2 |
| 혼합 | “This mixture is transferred into a 100 ml polyethylene bottle and shaken 40 times for 1 min for thorough mixing.” | [인쇄] p.2 |
| 관측 | “Sample particles adhere uniformly to the iron particle surface.” | [인쇄] p.2 Fig. 1 해설 |
| 부착 원인 **추정** | “This adherence strength originates presumably from electrostatic force induced by contact charging between the sample and reference particles.” | [인쇄] p.2 |
| 분사와 분리 | “Only the sample is blown-off through the filter, and the reference, with charge equivalent but opposite in polarity to that of the blown-off sample, is left in the cage.” | [인쇄] p.2 |
| 부호·읽는 시점 | “Charge polarity for a sample is opposite to that obtained by the electrometer, and its amount is determined from a saturation value after 20s of the blowing-off operation.” | [인쇄] p.2 |
| Q₀의 저자 해석 | “The quantity Q₀ is proportional to a charge amount per unit surface area for the sample.” | [인쇄] p.2 |
| 재현성 | “Reproducibility for the blow-off experiments for a sample was found to be within 10%.” | [인쇄] p.3 |
| 낮은 RH | “Below 60% relative humidity (RH), the value for each sample is almost constant.” | [인쇄] p.3 |
| 주 측정 환경 | “In the present study, measurement was performed under about 60% RH.” | [인쇄] p.3 |
| 시료 제외 | “Hygroscopic materials are not included in this study, because of the difficulty in sample handling, in addition to an expected large humidity effect on the charging.” | [인쇄] p.3 |
| 상대재 효과 | “In some samples polarity change is observed.” | [인쇄] p.4 |
| 서열의 예외 | “Their positions in the series differ, depending on the references.” | [인쇄] p.4, TiO₂·HfO₂ |
| χ₀만으로는 부족 | “This large valency dependence makes the charge to χ₀ correspondence poor.” | [인쇄] p.4 |
| 황화물 근거 위치 | “Figures 9 and 10 show the relations for fluorides and sulfides, respectively.” | [인쇄] p.5 |
| 입도의 영향 | “The main reason for the deviation from the average Q₀-χᵢ relations is the particle size effect as described in the preceding section.” | [인쇄] p.5 |
| 표면 해석 **가설** | “Hard hand grinding a sample in a mortar may break surface layers and expose underlying material that may be uncontaminated.” | [인쇄] p.5 |
| 설명의 한계 | “Origin of the slope change from oxides to sulfides is not clear yet.” | [인쇄] p.6 |
| 물층 설명의 한계 | “Accordingly the anion effect on the blow-off charge must be explained on the bases other than interface water layers.” | [인쇄] p.6 |
| 세 계열 내부 경향 | “The blow-off charge is found to shift linearly toward a negative direction with an increase in the electronegativity of metal cations χᵢ, within each of oxide, fluoride, and sulfide systems.” | [인쇄] p.6 결론 |
| 음이온 간 순서 | “The blow-off charge also shifts toward the negative direction in the order of oxides, fluorides, sulfides.” | [인쇄] p.6 결론 |

## 11. 주의/한계

**원문 내부 불일치 — 다음 값은 하나로 덮어쓰지 않는다.**

| 대조점 | 양쪽 근거 · 확인 | 카드 처리 |
|---|---|---|
| χᵢ = 10에서 계열 간 이동량 | [인쇄 p.5] 본문 불화물 **80**·황화물 **135 μC/g** 대 [카드 산술] 같은 쪽 식의 차 **65**·**127 μC/g**(§3-2). | 경향은 일치. 간격은 본문 기술인지 식 대입인지 병기. |
| HfO₂–Fe | [인쇄 p.4] **+46 μC/g**. [판독 p.3 Fig. 6] 철 세로선의 HfO₂ 선은 Al₂O₃의 약 +83보다 위인 **약 +95 ±8 μC/g**(0·100 눈금 사이). 반면 Fig. 8의 HfO₂ ○는 **약 +47 ±5 μC/g** [판독 p.5, 0·100 사이]로 본문 쪽에 가깝다. | Fig. 6만으로 세 상대재 수치를 정확한 표로 복원하지 않는다. 어느 경우에도 Al→Fe의 부호 반전은 같다. |
| TiO₂의 입도 설명 | p.4는 HfO₂와 TiO₂의 큰 상대재 효과를 “their small particle sizes” 때문일 수 있다고 하지만 [인쇄 p.4 Table II] HfO₂ = **Small**, TiO₂ = **Medium**이고 Fig. 8에서도 TiO₂는 ●. | 저자 추정과 실제 분류를 구분. 둘 다 소립군이라고 옮기지 않는다. |
| 은 황화물·La 산화물의 명명/목록 | [인쇄 p.2 Table I] 공급처 표에는 **AgS**, [인쇄 p.4 Table II, p.5 Fig. 10] 입도표와 데이터점은 **Ag₂S**. 또한 [인쇄 p.4–5 Fig. 7·8]에 **La₂O₃** 라벨이 있지만 Table I·II의 산화물 목록에서 그 항목을 확인할 수 없다. | 측정점은 Fig. 10·Table II의 이름으로 기록. 목록 밖 시료의 공급처·입도를 추정하지 않는다. |
| ‘재도시’한 산화물 세로 좌표 | p.5는 Fig. 7 값을 χᵢ에 대해 다시 그렸다고 한다. V₂O₅는 Fig. 7에서 **≈−310 ±5**, Fig. 8에서 **≈−291 ±5 μC/g** [판독 p.4–5, −200·−300 인접 눈금 기준]. 차 ≈ **19 μC/g** [카드 산술]. | 그림별 근삿값으로 유지. 두 그림을 합쳐 새 정밀 원자료로 만들지 않는다. |
| 고습에서 ‘약 절반’의 범위 | [인쇄 p.3] 80% RH에서 약 절반이라고 요약. [판독 Fig. 5] MgO는 저습 평탄부 약 **+280**에서 약 **+205 μC/g**(±6)로, 비는 **205/280 ≈ 0.73** [카드 산술]. TiO₂·V₂O₅가 절반에 더 가깝다. | 전 시료 공통 보정률로 쓰지 않는다. |
| χᵢ 문헌 번호 | [인쇄 p.5] “Tanaka and Ozaki (25)”로 쓴 직후 χᵢ 식에는 **(24)**. [인쇄 p.7] **24**가 K. Tanaka and A. Ozaki, **25**가 H. P. Boehm. | 저자명과 참고문헌 목록으로 연결하고 번호 혼동을 남긴다. |

그 밖의 한계:

- 반복 재현성·입도군 안의 시료 차이·그래프 판독 오차는 서로 다르다. **10% 이내** [인쇄 p.3]는 시료별 회귀 예측구간도, 개별 점의 표준편차도 아니다.
- 모든 그림의 부호는 **기준재에 상대적인 시료 부호**다. Fig. 6은 여러 상대재를 썼으나 **산화물 일부**에 한한다. 모든 황화물에 서열 불변성을 실증했다고 쓰지 않는다.
- 강성 큰 조립자·극미립자 및 흡습성 물질을 제외한 결과다 [인쇄 p.3]. 일반 실험실 공기에서 분쇄·혼합한 시료의 결과를 무수 공정의 복합 전해질 표면에 옮길 근거가 없다.
- 열역학적 산 세기의 서열은 전하의 **설명 후보**다. 표면 수분·산화층 두께·전위·일함수·전하 운반자를 시료별로 직접 측정하지 않았다. 특히 황화물의 기울기가 산화물과 달라지는 원인은 열린 문제다.

## 12. 참고문헌 — 우리가 더 볼 것

서지는 [인쇄 p.7 참고문헌 쪽 그림]대로다. 아래 논문 제목·DOI는 목록에 없어서 보충하지 않았다.

| 원문 목록 서지 | 볼 이유 |
|---|---|
| 16. T. Oguchi, T. Kubo, and H. Yoshida, Denshi-shashin (Electrophotography), 16, 52 (1977). | p.1에서 blow-off 장치가 전자사진 toner 평가를 위해 개발되었다고 가리킨 문헌. 측정기·시료 분리법의 선행 근거. |
| 17. T. Oguchi, M. Tamatani and M. Koishi, Nippon Kagaku Kaishi (J. Chem. Soc. Jpn.), 902 (1984). | p.1에서 표면 처리한 TiO₂·SiO₂의 공기 중 대전과 수중 거동 비교에 ref. 18과 함께 인용. 어떤 표면 처리·측정 쌍이었는지 원문 확인 대상. |
| 18. T. Oguchi and M. Koishi, Shikizai (J. Jpn. Soc. Color Material), 55, 8 (1982). | 같은 p.1의 공동 인용. 표면 처리 효과와 조성 경향을 분리해 볼 출발점. |
| 24. K. Tanaka and A. Ozaki, J. Catal., 8, 1 (1967). | p.5–6의 원자가 보정 χᵢ·산화물 영전하점 관계. blow-off 회귀를 이 논문이 측정한 역학적 재료상수로 오인하지 않기 위한 원전. |

## 13. [미확인] 목록

- 논문 DOI, 정확한 측정 온도, 혼합 중 수분량·산소 노출 이력, 황화물별 표면 산화·수산화 상태.
- 각 시료의 비중 수치·비표면적·입도분포 전부, 응집 이차입자 크기, 접촉점 수, 실제 분리·회수 질량과 분리 효율.
- Fig. 3의 대표 시료와 대표성, 시료별 반복수·분산·원전 수치 파일, 황화물별 RH 곡선 및 Al·철·석영 전체 교차 측정.
- 케이지·노즐 내경, 노즐–망 거리, 가스 유량, 혼합층 충전 높이·접촉 하중. 금형·롤·압밀 벽 시편의 치수는 해당 장치 자체가 없다.
- LPSCl–NCM·실제 벽 쌍의 대전 부호와 양, 단일 충돌당 Δq·전하 감쇠·부착력, 혼합도·피복률·기공·가압/탈압·수송과의 정량 연결.

## 🔗 관련 카드

- [`matsusaka2010_triboelectric_charging_powders_review`](matsusaka2010_triboelectric_charging_powders_review.md) — b34 · L341 · L33 · L93에 남은 황화물 원전 확인의 답: **p.4 Table II + p.5 Fig. 10과 회귀 문단**. 제공된 리뷰 문구와 방향 불일치 없음. N-119의 기존 확인 기록은 `ls oguchi* 없음 · “Oguchi” grep = matsusaka2010 뿐`이며, 이 API에서는 정본 확인 못 함 (API). → 메인 세션: 그 카드 L33 · L93 (리뷰 p.5786 'The same tendency is observed for metal fluorides and metal sulfides' · 자료 없음) · L341 (참고문헌 표 · 황화물 자료 여부) 전문 확인 = 이 카드의 Fig. 9–10 · p.5 회귀 문단이 그 답 · 2차 인용 오류 없음 [메인 세션 대조 2026-11-30].
- [`yoshida2003_toner_electrostatic_charge_distribution_metal_contact`](yoshida2003_toner_electrostatic_charge_distribution_metal_contact.md) — 금속 벽 접촉 대전과 입자끼리 주고받는 전하를 나눠 계산한 진동 용기 DEM (토너) — 이 논문의 blow-off 장치도 전자사진 토너 평가용으로 개발됐다 (ref. 16 · p.1). 이 논문은 기준 분말 쪽 분리 전하 Q₀ 만, 그쪽은 벽 · 입자 쌍별 전하 전달 식을 준다 (참고문헌 밖) [메인 세션 연결 2026-11-30]
- 정본 papers/에 이 논문 중복 카드 없음 (파일 목록 · 'Oguchi' · 제목 검색 — 인용 카드 matsusaka2010 L341 만 · 같은 저자의 1993 *Wear* 168 은 그 카드 L342 에 카드 없음) [메인 세션 대조 2026-11-30]

<!-- 끝 보고
slug oguchi1986_contact_electrification_inorganic_binary_compounds · 카드 약 250줄 · 크롭 첨부로 본 10 / 안 본 2 · 손/재크롭 0
INDEX_DEM 절 제안: 흐름 밖 — 믹서 / 분말 접촉 대전 / 황화물 실측
서지: 후보 표와 일치, 큐 Title 168C.tif는 문서 정보이며 원제 아님; DOI 원문 미표기
핵심: 황화물 13종, 중간 입도 Q₀ = 160 − 23.1χᵢ (r = 0.94), 표면 산화 철 기준
카드 문제: 리뷰 문장 일치; 원문 내부 식–이동량, HfO₂ 철 교점, TiO₂ 입도 설명, 재료 표기·재도시·습도 요약·인용 번호 차이 (§11)
남은 [미확인]: DOI, 시료별 표면 상태·실제 전하 운반자, LPSCl–상대재 전하
못 한 것: 정본 검색·파일 작업·도구 실행·외부 서지 확인·커밋/푸시 없음
comparison_vs_ours_DEM: 압밀 수치 대조 없음; 믹서 부록에서만 Q₀의 상대재·입도·RH·정규화 조건 대조
남의 카드 🔗 관련 카드: [oguchi1986_contact_electrification_inorganic_binary_compounds](oguchi1986_contact_electrification_in_inorganic_binary_compounds.md) — 금속 황화물 13종의 철 기준 blow-off 실측, Table II·Fig. 10
의도 대조: 채움 (이원 황화물 대전 자료)
-->
