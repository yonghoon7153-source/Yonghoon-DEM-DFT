<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer`
본 카드 (꼴): chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 이 카드는 DEM 계산 논문이 아니라 분리막 쪽 실험 대조 카드다.
쪽 표기: 본문 PDF p.1–9 = 인쇄 2301341 (1 of 9)–(9 of 9). SI p.1은 Wiley 표지, SI PDF p.2–10 = 저자 SI 인쇄 p.1–9. 아래 SI 쪽은 PDF 기준.
[인쇄] = 본문·캡션·그림 안에 적힌 값. [판독] = 첨부 크롭에서 축 눈금 사이를 눈으로 보간한 근삿값(오차는 판독 폭이지 시편 산포가 아님). [카드 산술] = 출처 값과 식을 표시한 계산. [미확인] = 받은 본문+SI에 해당 정보 없음. [카드 판정]은 저자 주장이 아닌 이 카드의 판단.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S8.png, fig_S9.png.
안 본 크롭: fig_S10.png (첨부 용량 상한). 두 Li 셀이 40사이클 안에 단락했다는 값은 본문 p.6 [인쇄]. SI p.10의 쪽 그림으로는 10회 CE 98.7/90.1% (패널 c,d 글자), 단락 화살표 약 38/17회 (e, 5회 눈금, ±1회)를 읽을 수 있다 [판독 · 쪽 그림 (크롭 아님); 순서 BilayerSSE-1/2].
손 크롭·다시 자른 것 없음(크롭은 실행기 몫). 정본 파일 목록·중복·인용 카드 전문: 정본 확인 못 함 (API).
-->
# 건식 Li₆PS₅Cl 분리막은 PTFE를 더 넣지 않고도 반복 압연으로 강해지지만, 음극까지 이어진 섬유망은 환원 뒤 누설 경로가 될 수 있다 — 양극 쪽은 강하게, 음극 쪽은 덜 섬유화한 이중층의 이점은 Si 전지의 200회 용량보다 휴지 후 보존 전하에서 뚜렷하다 — Dong Ju Lee et al. (Advanced Functional Materials, 2023)

> slug `lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer` · DOI `10.1002/adfm.202301341` · type `실험 · 황화물 고체전해질 건식 분리막 · PTFE 섬유화/인장/수송/환원 · Li 및 Si 전지 · 이중층 대조` · PDF `45a3b6c0-96._Physio_electrochemically_durable_dry_processed_solid_state_electrolyte_films_for_all_solid_state_batteries.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Physio-Electrochemically Durable Dry-Processed Solid-State Electrolyte Films for All-Solid-State Batteries
> **저자 · 소속**: Dong Ju Lee, Jihyun Jang, Jung-Pil Lee, Junlin Wu, Yu-Ting Chen, John Holoubek, Kunpeng Yu, So-Yeon Ham, Yuju Jeon, Tae-Hee Kim, Jeong Beom Lee, Min-Sang Song, Ying Shirley Meng, and Zheng Chen* (*교신: zhengchen@eng.ucsd.edu). 첫 쪽 소속: University of California, San Diego (Department of NanoEngineering; Program of Materials Science and Engineering; Program of Chemical Engineering; Sustainable Power and Energy Center, La Jolla, CA 92093, USA); Department of Chemistry, Sogang University (35 Baekbeom-ro, Mapo-gu, Seoul 04107, Republic of Korea); LG Energy Solution, Ltd. (LG Science Park, Magokjungang 10-ro, Gangseo-gu, Seoul 07796, Republic of Korea); Pritzker School of Molecular Engineering, University of Chicago (Chicago, IL 60637, USA). *Advanced Functional Materials* **33** (2023), **2301341** (논문번호, 9쪽), DOI **10.1002/adfm.202301341** [인쇄 p.1].
> **이웃 카드 (링크만)**: [`lee2024_shear_force_dry_process_cathode_coverage`](lee2024_shear_force_dry_process_cathode_coverage.md) · [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md)
> **절대값 전이**: 안 된다 — 인장 값은 건식 복합막의 파단강도, 전도도는 특정 성형 이력·화학 상태의 유효값이다. LPSCl 입자의 압축 항복이나 복합 양극의 접촉전도도로 쓸 값이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**분리막에서 PTFE의 양, 섬유로 뽑힌 정도, 섬유가 어느 전극에 닿는지는 서로 다른 설계 변수다.** 같은 강도를 얻더라도 바인더 증량과 반복 압연의 이온 수송 비용이 다르고, 막 자체의 이온전도도가 유지되어도 음극 쪽 PTFE가 환원되면 전지가 전하를 보존하지 못한다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 바인더 양과 가공 이력을 구분할 수 있는가? | 0.5 wt%·30 loops 막은 288 kPa, 1.71 mS cm⁻¹; 2 wt%·5 loops 막은 314 kPa, 1.28 mS cm⁻¹. 비슷한 강도를 내는 두 경로 중 전자는 전도도 손실이 작다. | [인쇄] p.2, Fig. 2a,c (p.4) |
| 강한 막이면 좋은 분리막인가? | 아니다. 0.5 wt%·30 loops를 음극까지 동일하게 쓴 막은 Li와 Si 전지 모두 첫 충전 중 단락. Li 접촉 환원 시험에서는 막 반대 면의 **흑점**에서도 LiF와 탄소 신호를 검출했다. | [인쇄] p.3–5, Fig. 3d, Fig. 4a–c, Fig. S7d |
| 어느 쪽 섬유화를 낮춰야 하나? | 양극면 0.5 wt%·30 loops와 음극면 0.2 wt%를 고정하고 **음극면만 5 ↔ 30 loops**로 비교했다. Si 전지의 2일 휴지 뒤 정규화 방전용량은 0.93 ↔ 0.81이다. | [인쇄] p.5–6, Fig. 5a,g |
| 압밀 모델에 가져올 값인가? | 막 성형 이력과 작동 중 압력을 분리해 기록하는 선례, 수송 대조 실험을 준다. 압력–기공 곡선, 입자 접촉력, 탈압 회복은 주지 않는다. | [인쇄] p.8 Experimental Section; [카드 판정] |

⛔ **한정어:** 전지의 분리층은 가루를 바로 누른 순수 SE도, 낱장 하나도 아니다. 실제로는 막 세 장을 겹친다. 환원 분광·DC 전도 시편은 반응을 강조하기 위해 전지보다 PTFE를 많이 넣었다. 양면 XPS는 전파의 **종점 근거**이지 반응전선이 섬유를 타고 이동하는 영상을 찍은 것이 아니다.

## 0-1. ★ 고른 의도 대조

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| N-96 “건식막 — 건식 SE 막 (분리막 PTFE 축)” | **채움** | 분리막 재료는 as-received Li₆PS₅Cl(LPSCl)+PTFE. 건식 전단 혼합 → 접어 재압연. 함량·루프·온도·방향을 분리했고, 바인더 분리 SEM, Ar 중 자유막 인장, 성형막 EIS, 전지 시험으로 연결했다. 대표 비교는 90 °C·biaxial, 전도도용은 370 MPa·3 min 성형(측정 순간 유지압 미기재), 전지 작동압은 Li 5 / Si 75 MPa, 실온. 진밀도를 써서 기공을 구한 시험은 없음. [인쇄 p.2–4, 7–8; Fig. 1–3; Fig. S3–S4] |
| 가리킨 카드의 2차 인용 | **서지 일치, 수치 대조 보류** | 제공된 b24 L393·b27 L411의 출처 꼬리 및 후보 행은 D.J. Lee, 논문번호 2301341을 가리킨다. 원문 p.1과 일치. 두 줄의 앞뒤 해석·숫자는 제공되지 않아 일치한다고 판정하지 않는다. 정본 확인 못 함 (API). |

## 1. 한 줄 요약

압연으로 만든 PTFE 섬유가 입자 사이에서 힘을 전달하는 것은 유리하지만, 음극에서 탈불소화된 섬유가 전자까지 전달하는 것은 불리하다. 이 논문의 해법은 막 전체의 섬유화를 최대로 하는 대신 **두 면의 역할을 다르게 하는 것**이다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Dong Ju Lee 외, Zheng Chen 교신(전원 머리 상자) | *Adv. Funct. Mater.* 33 (2023) 2301341 | `10.1002/adfm.202301341` | 분리막 LPSCl/PTFE; 양극 boron-based coating NCM811/LPSCl/VGCF; 음극 Li 또는 Si | Research Article · 실제 막과 전지 실험, 입자 해석 없음 [인쇄 p.1–2, 7–8] |

p.8 [인쇄]: Received February 5, 2023; Revised March 4, 2023; Published online April 2, 2023. LG Energy Solution–U.C. San Diego Frontier Research Laboratory 지원. 저자들은 UC San Diego와 LG Energy Solution을 통한 관련 특허 출원을 밝혔다.

## 3. 핵심 수치

### 3-1. 막 자체: 함량, 섬유화 정도, 방향은 다른 축이다

아래는 **Fig. 2 (p.4)** 크롭 기준. 검은 점=파단 인장강도, 파란 점=이온전도도. 행의 조건은 그림 글자 [인쇄]. 판독은 점 중심을 각 축에 따로 투영했다. 서로 다른 단위의 두 곡선이 화면에서 교차하는 점은 물리적 임계점이 아니다.

| 패널·고정 조건 | 바꾼 것 | 값·형상과 그 뜻 |
|---|---|---|
| Fig. 2a,b · 5 loops, 90 °C, biaxial | PTFE 0.2 / 0.5 / 2 / 5 wt% | 강도 약 80 / 120 / **314** / 800 kPa, 전도도 약 2.1 / 1.9 / **1.28** / 0.84 mS cm⁻¹. 무바인더 전도도 점은 약 2.5, 이에 대응하는 자유막 인장점은 없다. **굵은 값 [인쇄 p.2]**, 나머지 [판독 Fig. 2a, 주눈금 200 kPa·1 mS cm⁻¹, 약 ±15 kPa·0.06 mS cm⁻¹]. b에서는 함량을 높여도 둥근 PTFE 덩어리가 남는다. |
| Fig. 2c,d · 0.5 wt%, 90 °C, biaxial | 2 / 5 / 10 / 15 / 30 loops | 강도 약 85 / 120 / 195 / 280 / **288** kPa; 전도도 약 1.8 / 1.9 / 1.8 / 1.7 / **1.71** mS cm⁻¹. **끝값 [인쇄 p.2]**; 나머지 [판독 Fig. 2c, 눈금 100 kPa·1 mS cm⁻¹, ±8 kPa·0.06 mS cm⁻¹]. 강도 상승 대부분이 15 loops까지 일어난다. d에서는 5 loops의 분말형 잔류물에서 30 loops의 섬유망으로 바뀐다. x축 중간에 생략 표시가 있다. |
| Fig. 2e,f · 0.5 wt%, biaxial | 각 온도에서 5 / 10 / 15 loops | 강도(kPa): 23 °C 약 **50/80/100**, 60 °C **105/150/220**, 90 °C **120/195/280**, 120 °C **145/240/320** [판독 Fig. 2e, 세로 100 kPa 눈금, ±8 kPa]. 같은 15 loops에서 낮은 온도 시편에는 둥근 잔류물이, 높은 온도 시편에는 길게 뽑힌 섬유가 보인다. 저자는 23·60 °C를 부분, 90·120 °C를 완전 섬유화로 해석한다 [인쇄 p.3]. 어느 90 °C 막이나 완전 섬유화됐다는 뜻은 아니다. |
| Fig. 2g,h · 0.5 wt%, 90 °C | 5 / 10 / 15 loops, 인장 방향 | biaxial 약 **120/195/280**, uniaxial·평행 인장 **115/200/260**, uniaxial·수직 인장 **70/90/100 kPa** [판독 Fig. 2g, 100 kPa 눈금, ±8 kPa]. 단축막은 나란히 뽑힌 굵은 다발, 이축막은 분산된 섬유. 단축막의 약한 방향을 빼고 평행 인장만 하면 차이를 놓친다. 이축막의 모든 면내 방향에서 등방성을 측정한 것은 아니다. |

[카드 산술, p.2 인쇄값] 0.5 wt%·30 loops 대 2 wt%·5 loops의 강도비는 288/314 = **0.92**, 이온전도도비는 1.71/1.28 = **1.34**, 바인더 질량분율비는 0.5/2 = **0.25**. 강도가 *같다*거나 차이가 통계적으로 유의하다고 한 것이 아니다. [카드 산술, Fig. 2g 판독] 단축막 15 loops에서 평행/수직 강도비는 약 260/100 = **2.6**.

### 3-2. 균일 조성막: Li와 Si에서 재현되는 성능 순서

조건 [인쇄 p.3, 8; Fig. 3, Fig. S7]: 90 °C·biaxial 막, 2.5 mAh cm⁻², 0.1C, 2.5–4.25 V, 실온. Si 전지만 N/P 1.2. ‘균일’은 세 장 모두 같은 배합·이력이라는 뜻이다. 아래 Q는 전압 곡선의 위·아래 끝을 각각 읽은 **충전/방전** 쌍(mAh g⁻¹, 1회 → 2회 → 3회). 검은 점선은 **첫 방전 끝**이지 충전 목표가 아니다. Q는 [판독 Fig. 3a–d p.5, Fig. S7a–d SI p.7; 가로 50 mAh g⁻¹, 세로 0.5 V 눈금, 약 ±3–5 mAh g⁻¹·0.03 V]. 3회 CE는 모두 막대 안 [인쇄].

| PTFE wt% / loops | Li 전지 Q; 3회 CE | Si 전지 Q; 3회 CE |
|---|---|---|
| 0.2 / 5 | 약 202/147 → 147/145 → 145/144; **99.2%** | 약 220/160 → 161/159 → 160/159; **99.9%** |
| 0.2 / 30 | 약 195/142 → 147/136 → 145/135; **93.5%** | 약 205/144 → 159/137 → 156/137; **87.9%** |
| 0.5 / 5 | 약 193/140 → 151/130 → 164/123; **74.6%** | 약 218/149 → 188/138 → 195/132; **67.7%** |
| 0.5 / 30 | 첫 충전이 약 3.6 V까지 급상승한 뒤 약 70–80 mAh g⁻¹에서 3.7–3.75 V, 200 mAh g⁻¹ 넘어도 상한에 못 닿음. 첫 충전 단락, CE **N/A**. | 약 35–40 mAh g⁻¹에서 3.15–3.2 V로 정점, 약 50 mAh g⁻¹에서 2.5 V로 하락. 첫 충전 단락, CE **N/A**. |

- **Fig. 3e / Fig. S7e** [판독, CE축 10%p 눈금, 막대 끝 ±1%p]: 표의 위 세 배합 순서로 Li의 1회 CE 약 73/73/72%, 2회 약 99/92/86%; Si의 1회 약 73/70/68%, 2회 약 99/86/73%. CE가 없는 배합을 0%로 평균내면 안 된다.
- **Fig. 3f** [판독, p.5, 가로·세로 20 Ω 눈금, ±2–3 Ω]: 사이클 **전** Li 셀의 고주파 쪽 Z′ 시작이 배합 순서대로 약 **33/47/50/60 Ω**. −Z″ 약 20 Ω 높이에서 Z′ 약 **48/63/82/93 Ω**. 마지막 계열에는 Z′ 약 65–75 Ω 부근의 낮은 호도 보인다. 전체 셀 곡선이 오른쪽으로 이동한다는 관측이다. 분리막 벌크 저항만을 분리한 값이 아니다.
- **Fig. S7f** [판독, SI p.7, 같은 눈금·오차]: Si에서는 시작 Z′가 약 **32/38/35/34 Ω**로 좁게 모이고, −Z″ 약 20 Ω에서도 대체로 **37–44 Ω** 범위, 약 60 Ω 높이에서도 **46–54 Ω** 부근이다. Li에서처럼 배합 순서대로 크게 벌어지지 않는다. 그럼에도 Si의 충방전 순서는 나빠진다. **조립 직후 EIS가 비슷한 것과 저전위 작동 중 화학적으로 안정한 것은 다르다.**
- [저자 해석 p.4–5] Li와는 접촉만으로 화학 환원이 가능하고 Si 전지에서도 낮은 전위에 도달하면 전기화학적 환원이 가능하다. 충전용량만 늘어나는 것은 활물질 이용률 개선이 아니라 누설 전류가 포함된 결과일 수 있다.

### 3-3. 환원의 증거: 어느 시편에서 무엇을 관측했나

**시편을 구분한다.** 양면 XPS·전자전도도는 Li와 접촉시킨 **복합막**, FT-IR·Raman의 reduced PTFE는 PTFE 분말을 Li 위에서 별도로 roll-press해 얻은 **검은 잔류물**이다 [인쇄 p.4–5, 8]. 같은 위치에서 화학·전도·형상을 동시에 맵핑한 측정이 아니다.

| 패널 (Fig. 4, p.6) | 관측값과 판독 근거 | 말할 수 있는 범위 |
|---|---|---|
| a C 1s | pristine PTFE C–F₂ 약 292 eV. 환원 Li면에서 이 피크가 약해지고 약 284.5 eV의 sp² C가 지배적; 288–289 eV에도 약한 성분. 반대 면에는 약 292 eV의 잔류 피크와 약 284.5 eV 피크가 함께 있다 [판독, 역방향 2 eV 눈금, ±0.3 eV]. | 사진의 양면 **검은 지점**에서 얻은 스펙트럼. 막 전면이 같은 정도로 반응했다는 증거가 아니다. |
| b F 1s | pristine C–F₂ 약 690 eV; Li면 LiF 약 685.5 eV 및 약한 C–F 약 689 eV; 반대 면은 약 690 eV가 여전히 크고 LiF 약 685.5 eV도 있다 [판독, 2 eV 눈금, ±0.3 eV]. | LiF 생성과 반대 면의 미반응 PTFE가 양립한다. |
| c S 2p | pristine LPSCl의 PS₄³⁻ 이중 구조 약 162·163 eV. Li면에 약 160.5 eV 쪽 Li₂S 성분이 생기며 반대 면에도 더 작게 보인다 [판독, 2 eV 눈금, ±0.3 eV]. | LPSCl도 국소적으로 환원된다. 성분 면적·막 전체 분해율은 인쇄되지 않았다. |
| e FT-IR | pristine의 CF₂ 흡수 골 약 1200·1150 cm⁻¹; reduced에서도 잔류하며 약 1650 cm⁻¹에 C=C 흡수가 생긴다 [판독, 역방향 500 cm⁻¹ 눈금, ±20–30 cm⁻¹]. | 탈불소화 뒤 불포화 탄소 결합의 증거. 세로축에서 농도를 읽을 수 없다. |
| f Raman | pristine에 CF₂ 약 300–400, 730 cm⁻¹ 및 C–C 약 1380 cm⁻¹의 좁은 피크. reduced는 약 1350–1430 cm⁻¹의 넓은 D 어깨와 약 1580–1600 cm⁻¹의 G 피크 [판독, 500 cm⁻¹ 눈금, 좁은 피크 ±25, D 어깨 ±50 cm⁻¹]. | FT-IR와 함께 sp² 탄소 해석을 지지. D/G 면적비를 정량한 것은 아님. |
| g DC polarization | **σₑ pristine 1.42×10⁻¹⁰ → reduced 3.19×10⁻⁵ S cm⁻¹** [인쇄, 패널 글자]. 전류는 약 100/300/600 s에서 pristine 약 8/6/5 ×10⁻⁹ A, reduced 약 0.9/1.0/1.0 ×10⁻³ A [판독, 100 s·로그 decade 눈금, ±0.1–0.2 decade]. 세로축에 생략 구간이 있다. | 막 유효 **전자**전도도가 증가. 3-1절의 **이온**전도도와 단위 접두사·측정 원리 모두 다르다. |

[카드 산술, Fig. 4g 인쇄값] σₑ 비 = (3.19×10⁻⁵)/(1.42×10⁻¹⁰) ≈ **2.25×10⁵**. 이 배율은 **5 wt%·5 loops·90 °C·biaxial**, Li 한 면 접촉 **3일**, 휴지 중 외압 없음인 증폭 시험의 값이다 [인쇄 p.4, 8]. 작동 중인 저함량막에 곱할 계수가 아니다.

**Fig. 4d,h는 측정이 아닌 제안 모식도다.** 저자 설명은 ① 음극에서 PTFE 탈불소화 → LiF와 전도성 탄소, ② 전자는 환원 섬유로, Li⁺는 주변 LPSCl로 공급되어 반응이 진행, ③ 주변 LPSCl의 환원·Li₂S 생성은 국소 이온 수송을 막고, 이어진 탄소는 전류를 누설시킨다는 것이다 [인쇄 p.5]. 양쪽 흑점 분석, σₑ 증가, 과잉 충전·휴지 손실은 이 설명과 들어맞는다. **반응전선 속도, 임계 섬유 연결률, 국소 Li⁺ 유속은 관측하지 않았다.**

### 3-4. 이중층: 배치를 뒤집은 실험이 아니라 음극면 루프 수를 바꾼 대조

[인쇄 p.5–6, 8; Fig. 5a] 양극 쪽 **0.5 wt%·30 loops 두 장**, 음극 쪽 **0.2 wt% 한 장**. BilayerSSE-1의 음극면은 **5 loops**, BilayerSSE-2는 **30 loops**. ‘bilayer’는 두 종류의 기능층이지 실제 투입한 시트가 두 장이라는 뜻이 아니다.

| Si∥NCM 관측량 (Fig. 5, p.7) | BilayerSSE-1 | BilayerSSE-2 | 근거 |
|---|---:|---:|---|
| 첫 충전/방전 Q; 2회; 3회 (mAh g⁻¹) | 약 206/152; 153/150; 152/150 | 약 211/157; 165/152; 167/150 | [판독 b,c, 50 mAh g⁻¹·0.5 V 눈금, ±3–5 mAh g⁻¹]. 상한에서 후속 충전 곡선이 검은 점선을 얼마나 넘는지 비교. |
| CE 1회 / 2회 / **3회** | 약 73 / 98.5 / **99.0%** | 약 74 / 91 / **89.9%** | [판독 d,e, 10%p 눈금, ±1%p]; 3회는 [인쇄 d,e]. 위 두 행은 0.1C. |
| 장기 평균 CE, 0.33C | **99.7%** | **97.9%** | [인쇄 p.6, f]. 약 200회 후 방전용량 보존율은 **양쪽 모두 ≈70%** [인쇄 p.6]. |
| 장기 방전용량 궤적 | 초반 약 120–125 → 100회 약 100 → 200회 약 85–90 mAh g⁻¹ | 초반 약 120–125 → 100회 약 100 → 200회 약 85–90 mAh g⁻¹ | [판독 f, 20회·50 mAh g⁻¹ 눈금, 약 ±4 mAh g⁻¹]. 채운 점=왼쪽 용량축, 빈 점=오른쪽 CE축(5%p 눈금). 초기 과도 뒤 빈 점은 각각 대략 99–101%, 97–99% 부근(±0.5%p). 일시적인 용량 요동은 캡션에서 주위 온도 변화로 설명. |
| 0일 / 1일 / **2일** 휴지 뒤 정규화 방전용량 (0.1C) | 약 1.00 / 0.98 / **0.93** | 약 1.00 / 0.88 / **0.81** | [판독 g, 2.5 V에서 실선·파선의 끝, 0.2 눈금, ±0.01]; 2일은 [인쇄 p.6]. |
| 휴지 0 / 5 / 10 / **20 h** 전압 | 약 4.18 / 4.09 / 4.06 / **4.04 V** | 약 4.18 / 4.02 / 3.98 / **3.92 V** | [판독 h, 5 h·0.1 V 눈금, ±0.01–0.02 V]; 20 h는 [인쇄 p.6]. 초기 급락 뒤에도 두 곡선이 벌어진다. |

[카드 산술, p.6 인쇄값] 평균 CE 차 **1.8%p** = 99.7−97.9; 2일 뒤 무휴지 대비 손실 **7% ↔ 19%** = 100(1−0.93) ↔ 100(1−0.81); 20 h 뒤 전압 차 **0.12 V** = 4.04−3.92. 따라서 이중층의 차이를 인용할 때 **200회 용량이 크게 향상됐다**고 쓰면 틀린다. 분별력이 큰 지표는 CE와 휴지 시험이다.

Li∥NCM 이중층에서도 -1의 초기 CE와 방전용량 보존이 낫지만 **양쪽 모두 40회 이내 단락**했다 [인쇄 p.6]. 저자는 이를 Li 금속의 덴드라이트 문제로 돌린다. 조성이 균일한 고섬유화 막의 첫 충전 단락과, 이중층 Li 셀의 장기 단락을 모두 같은 원인으로 묶지 않는다.

### 3-5. 보충 그림: 바인더 원료, 막 내부 형상, 저전위 대조

- **Fig. S1–S2 (SI p.3)**: 원료 PTFE는 서로 맞닿은 둥근 입자(SEM 축척 1 µm); 저자 기술 **입자 <500 nm, 결정성 높음** [인쇄 본문 p.2]. XRD 주피크 2θ 약 **18.1°**, 약한 피크 약 **31.7°, 37.0°, 41.4°** [판독 Fig. S2, 10° 눈금·첨두 중심, ±0.3–0.5°]. 피크로 입도 분포나 결정화도 백분율을 역산하지 않는다.
- **Fig. S3–S4 (SI p.4–5)**: 클립 사이 막을 일정 속도로 당기는 Ar 글러브박스 장치; 막을 carbon tape에 고정하고 LPSCl을 물에 녹인 뒤 실온 진공 건조하여 남은 PTFE를 SEM 관찰 [인쇄 캡션]. Fig. 2b,d,f,h는 이 **분리된 망**이고, Fig. S6는 LPSCl이 남아 있는 막 상면이다.
- **Fig. S5 (SI p.5)**: 저자는 **Tβ ≈30 °C, Tg >80 °C**를 높은 온도에서 섬유화가 쉬워지는 이유로 제시한다 [인쇄 본문 p.3]. [판독, 가로 50 °C, 왼쪽 0.5%, 오른쪽 0.2 mW mg⁻¹ 눈금, ±5–10 °C·0.04%·0.03 mW mg⁻¹] TGA는 시작 약 +0.05%, 100 °C 약 +0.15%, 300 °C 약 +0.2%로 큰 감량이 없다. DSC는 약 30–35 °C의 골 −0.45, 65–70 °C 부근 −0.31, 185–200 °C의 넓은 골 −0.60, 300 °C 약 −0.48 mW mg⁻¹. 넓은 골의 최저 온도를 저자의 Tg 값으로 바꾸지 않는다.
- **Fig. S6 (SI p.6)**: 0.2/0.5 wt% × 5/30 loops의 온전한 막 상면(각 축척 1 µm [인쇄]). 예컨대 0.2 wt%·30 loops 시야에는 큰 입자 사이를 건너는 가는 선이 보인다. 한 시야의 선 개수로 체적 섬유율·기공률의 순서를 정할 수는 없다.
- **Fig. S8a,b (SI p.8)**: AB/PTFE 대 AB-only CV. 약 **1.0 V vs Li/Li⁺** 신호를 PTFE 환원, 약 **2.5 V**의 작은 신호를 AB–LPSCl 계면에서의 LPSCl 산화로 배정 [인쇄 캡션·본문 p.4]. [판독, 주축 1 V·0.1 mA, ±0.03 V·0.02 mA; 확대축 0.1 V·0.01 mA, ±0.002 mA] 두 셀 모두 0 V 근처에서 1회 약 −0.41 mA, 후속 회차 약 −0.25 mA; 돌아오는 저전위 가지에는 약 +0.02–0.03 mA의 완만한 봉우리가 있다. **확대창**의 0.8/1.0/1.2 V에서 AB/PTFE 첫 환원 가지 약 −0.020/−0.012/−0.001 mA로 꺾이고, 2·3회는 대략 −0.010에서 −0.003 mA로 매끈해진다. AB-only 첫 가지는 약 −0.015/−0.009/−0.004 mA로 같은 꺾임이 뚜렷하지 않다. 0 V 근처의 큰 전류 전체를 PTFE 피크라 부르지 않는다.
- **Fig. S9 (SI p.9)**: pristine, Li 접촉면, 반대 면(축척 5 µm [인쇄]) 모두 섬유상 구조가 보인다. 저자는 환원 뒤에도 섬유 형상이 유지된다고 기술한다 [인쇄 p.4]. 형상이 남아 있는 것과 화학적으로 PTFE 그대로인 것은 다르다.

## 4. ★ 방법

### 4-1. 재료·가공·시험편

| 구분 | 원문 조건과 장치 |
|---|---|
| 분리막과 양극 재료 구별 | LPSCl(NEI Corporation, USA)과 PTFE는 분리막에 그대로 사용. **양극 복합체용 LPSCl만** Ar 밀봉 zirconia jar/balls, Retsch Emax 고에너지 볼밀로 입도를 줄였다. NCM811(LG Chem)은 boron-based coating, VGCF(>98%, Sigma–Aldrich) 사용. CV용 AB는 Strem Chemicals. Li chip(Canrd)은 표면 산화층을 긁어 제거; Si(99.9% metal basis, Alfa Aesar)는 isopropyl alcohol에 분산해 Cu foil 한 면에 drop-cast. ‘건식’은 **SSE 막 제조**에 관한 말이다. [인쇄 p.7–8] |
| 막 제조 | mortar/pestle에서 전단 혼합해 dough 형성 → 온도 제어 TMAXCN 압연기. 롤 간격 **600 → 300 µm**로 점차 좁힌다. 한 loop는 막을 떼어 **반으로 접고** 원하는 방향으로 다시 압연하는 과정. “the film is folded in half and calendared again which is defined as one calendar loop” [p.2]; “with the roller gap from 600 to 300 µm” [p.8]. 최종 막 두께나 단일 롤 회전수를 뜻하지 않는다. |
| 인장·분리 SEM | Ar에서 일정 속도로 클립을 벌림(Fig. S3). MARK-10 M5-05로 파단 힘을 재어 **막 단면적으로 나눔**. 막 고정 → 물로 LPSCl 제거 → 실온 진공건조(Fig. S4). SEM FEI Apreo 및 Scios Dual-beam. 속도 숫자, 표점 거리, 시편 폭·두께 [미확인]. [인쇄 p.2, 8; SI p.4–5] |
| 이온전도도 시편 | **10 mm PEEK die, Ti plungers, 370 MPa·3 min**. Bio-Logic VSP-300, **30 mV, 7 MHz–1 Hz**, Z-View fitting. “pressed at 370 MPa for 3 min with titanium plungers” [p.8]. 이 문장은 **성형 조건**; EIS 내내 같은 압력인지는 알 수 없다. |
| 환원 복합막 | **5 wt%, 5 loops, 90 °C, biaxial 한 장**, **13 mm PEEK die**, Ti plungers, **370 MPa·3 min**. 한쪽에 Li를 대고 Ti plunger와 적층, **외압 없이 3일** 휴지 후 Li를 떼어 관찰. 표면 분석을 위해 완전 밀착은 피했다. 별도 reduced PTFE 분광 시편은 PTFE를 Li 위에서 검어질 때까지 roll-press한 뒤 Li 제거, 검은 flakes를 회수·건조. [인쇄 p.4, 8] |
| 화학·전기 분석 | Kratos AXIS Supra XPS(C 1s, F 1s, S 2p; CasaXPS); Nicolet 6700 FT-IR; Renishaw inVia Raman **532 nm**; Rigaku MiniFlex II, Cu Kα XRD; NETZSCH STA 449 F3 Jupiter, QMS 403 D Aëolos 결합 TGA/DSC. DC: Solartron SI 1287, **0.5 V·10 min**. CV: AB:PTFE **8:2 질량비** 전극과 AB 대조, LPSCl/Li 상대, **0–4.3 V vs Li/Li⁺, 0.1 mV s⁻¹**. [인쇄 p.8] |
| 양극·초기 성형 | NCM811:ball-milled LPSCl:VGCF = **66:31:3 질량비**, mortar/pestle **30 min**. **10 mm PEEK die**, 막 **세 장 합계 ≈75 mg**, Ti plunger로 **310 MPa·10 s**. 한쪽에 복합 양극 **14.9 mg**를 펼침. [인쇄 p.8] |
| Li와 Si의 서로 다른 압력 이력 | Li: SSE+양극을 **370 MPa·3 min** 누른 뒤 반대편 Li를 **25 MPa·30 min** 접합. Si: Si/Cu를 반대편에 놓고 음극–SSE–양극 전체를 **370 MPa·3 min** 성형. 작동은 Neware, 실온, **2.5–4.25 V**, stack pressure **Li 5 MPa, Si 75 MPa**. Si 약 **0.85 mg cm⁻²**, NCM811 약 **12.5 mg cm⁻²**, **N/P 1.2**. [인쇄 p.8] |

### 4-2. 계산 방법과 이 묶음의 네 질문

이 논문에서 데이터를 처리한 계산은 파단강도 산출, 임피던스 fitting, 분광 성분 분해 등이다. **입자 운동·압밀·전도망을 푼 모델이 아니다.** 접촉 법칙·격자·요소·입자 수·시간적분·계산비용·기계 물성 피팅·수치 검증은 적용 대상이 아니다. 조립 압력은 재료 상수가 아니다.

| 질문 | 답 · 원문 근거와 위치 |
|---|---|
| (i) 단단한 구·점접촉 DEM 한계를 직접 말했나? | **아니오.** 인용할 DEM 한계 문장이 없다. 실제 연구 범위는 “the tensile strength of the films was measured” (p.2) 및 전지 평가다. SEM에서 섬유가 보인다고 점접촉 법칙의 유효범위를 측정한 것이 아니다. |
| (ii) 입자 소성·큰 변형의 계산 난점, 우회, 비용? | **없음.** 가하는 변형은 실제 압연이다: “SSE powder is shear-mixed with PTFE in a mortar and pestle until it forms a dough” (p.2). 섬유화는 관찰했지만 입자별 소성변형이나 계산 우회의 검증은 없다. |
| (iii) 2D인가 3D인가, 전이 경고는? | 유한 두께의 실제 막·적층 셀. 영상은 표면 투영: “Top-view SEM images of the SSE films are also shown in Figure S6” (p.3, 뒤에 SI 안내). **2D/3D 계산, 3D 재구성, 2D → 3D 환산은 없다.** |
| (iv) 탈압을 다뤘나? | 환원 시험의 “rested for 3 days without external pressure” (p.8)는 화학 노출 조건이다. 전지 시험은 “under stack pressures of 5 and 75 MPa for Li and Si anodes, respectively” (p.8). **제하 중 높이·기공 변화나 뺀 뒤 springback을 잰 시험은 없다.** |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.3, 전단 혼합–가열 롤–막, 조작 변수와 평가 항목 | 루프와 단순 회전 구별 |
| Fig. 2 · `fig_2.png` | p.4, 함량·루프·온도·방향별 강도/이온전도도와 분리 PTFE SEM | 같은 강도를 얻는 경로, 인장 방향 대조 |
| Fig. 3 · `fig_3.png` | p.5, Li 셀 초기 Q–V·CE·사이클 전 Nyquist | 누설 의심 충전 곡선과 단락 구분 |
| Fig. 4 · `fig_4.png` | p.6, 양면 XPS·FT-IR·Raman·DC 및 전파/고장 모식도 | 관측과 제안 기전 분리 |
| Fig. 5 · `fig_5.png` | p.7, 기능 이중층, Si 셀 초기·장기·휴지 | 음극면 루프만 바꾼 비교 |
| Fig. S1 · `fig_S1.png` | SI p.3, 원료 PTFE SEM | 분말형 잔류물의 기준상 |
| Fig. S2 · `fig_S2.png` | SI p.3, 원료 PTFE XRD | 결정성 근거, SEM과 혼동 방지 |
| Fig. S3 · `fig_S3.png` | SI p.4, Ar 글러브박스 클립 인장 장치 | 자유막 파단시험 정의 |
| Fig. S4 · `fig_S4.png` | SI p.5, carbon tape 고정·SSE 용해·건조 | 원막 상면과 분리망 영상 구분 |
| Fig. S5 · `fig_S5.png` | SI p.5, 원료 TGA/DSC | 가공 온도와 저자의 전이온도 해석 구분 |
| Fig. S6 · `fig_S6.png` | SI p.6, 네 균일 배합의 온전한 상면 | 섬유가 입자 사이를 건너는 위치 관찰 |
| Fig. S7 · `fig_S7.png` | SI p.7, 균일막 Si 셀 Q–V·CE·사이클 전 EIS | 초기 임피던스가 비슷해도 작동 결과가 갈리는 대조 |
| Fig. S8 · `fig_S8.png` | SI p.8, AB/PTFE와 AB-only CV 및 확대창 | 저전위 신호의 대조군 |
| Fig. S9 · `fig_S9.png` | SI p.9, 원막과 환원막 양면 SEM | 형상 보존과 화학 상태 보존 구분 |

## 6. Post-processing ★

1. **강도와 수송은 다른 시험편·분모를 쓴다.** 파단강도 = 파단 힘/막 단면적 [인쇄 p.8]. 이는 입자 접촉압도 응력–변형률 곡선의 항복점도 아니다. 이온전도도는 성형된 막의 EIS에서 얻었고, 사용한 등가회로·저항 성분·실측 두께는 [미확인]. 셀 Nyquist의 실수축 절편을 Fig. 2의 전도도로 바꾸지 않는다.
2. **단면이 아니라 면적을 확인할 수 있는 부분만 산술 검사한다.** [카드 산술, p.8] 10 mm die 면적 = π(0.5 cm)² = **0.785 cm²**. 양극 활물질 면적당 질량 = 14.9×0.66/0.785 = **12.5 mg cm⁻²**. 200 mAh g⁻¹을 적용하면 **2.50 mAh cm⁻²**로 그림의 명목 면적용량과 맞는다. Si 쪽은 0.85×3500/1000 ≈ **2.98 mAh cm⁻²**, N/P ≈ 2.98/2.50 = **1.19**로 인쇄 1.2와 맞는다. 세 장의 분리막 합계 면적질량은 ≈75/0.785 ≈ **95 mg cm⁻²**; 이 값만으로 층당 두께·기공률은 정해지지 않는다.
3. **CE와 용량을 분리한다.** 같은 회차 Q방전/Q충전과 곡선 끝이 일치하는지 보되, 막대에 숫자가 있으면 판독으로 덮어쓰지 않는다. 불완전 충전으로 단락한 셀의 CE는 N/A. 휴지 결과는 각 셀 무휴지 곡선의 정규화 용량에 대한 값으로 보고, 장기 사이클 유지율과 따로 둔다(Fig. 3, Fig. 5, Fig. S7).
4. **망의 화학 상태를 기록한다.** 분리 SEM은 배향과 섬유화의 관측, 양면 XPS는 흑점의 반응종, DC는 시편 전체 유효 전자전도에 대한 관측이다. 세 자료가 함께 있어도 정확한 섬유 길이분포나 두께 방향 반응률을 구할 수는 없다(Fig. 2, Fig. 4, Fig. S4, Fig. S9).

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 위치 · 조건 |
|---|---|
| 압연 막의 기계–이온 수송 대조 | 288 kPa·1.71 mS cm⁻¹(0.5 wt%·30 loops) ↔ 314 kPa·1.28 mS cm⁻¹(2 wt%·5 loops), 90 °C 이축 [인쇄 p.2, Fig. 2a,c]. |
| 상태별 전자 수송 | 1.42×10⁻¹⁰ → 3.19×10⁻⁵ S cm⁻¹, pristine ↔ Li 접촉 환원 복합막 [인쇄 Fig. 4g; 전처리 p.8]. |
| 성형압과 작동압 구별 | 세 장 초기 310 MPa·10 s; 조립 370 MPa·3 min; 작동 중 Li 5 / Si 75 MPa [인쇄 p.8]. 각 압력의 기공률 자료는 없음. |
| 외부 성능 지표 | Si 이중층 2일 휴지 후 0.93 ↔ 0.81, 20 h 전압 4.04 ↔ 3.92 V [인쇄 p.6; Fig. 5g,h]. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**랩 기준과의 경계.** 우리 고정 기준은 순수 SE 300 MPa 기공률 10–13%, LPSCl 진밀도 1.64 g cm⁻³이다. 논문은 LPSCl을 쓰지만 **그와 같은 순수 SE·압력·기공 정의의 값이 없다**. 우리 DEM의 18배 연화, E_eff 1.35 GPa는 재배열·입계 미끄럼·미세 파괴 등 빠진 기전을 흡수한 유효값이다. DEM Heckel P_y 138 MPa와 MPM E 1.53 GPa·σ_y 0.30 GPa·ν 0.49 모두 이 막의 인장강도와 직접 견줄 수 없다. 두 모델은 **각각 실험에만** 맞춘다. 독립 예측이 맞으면 교차검증이고 어긋나면 모델 한계의 정량이지, 한 모델을 다른 모델에 맞춰야 할 이유가 아니다.

| 계획의 자리 | 가져올 것 | 못 주는 것 |
|---|---|---|
| 단계 0 · 결과 전 대조 항목 | 압력에는 **성형/측정 중/휴지 중**, 전도에는 **이온/전자·pristine/환원**, 영상에는 **원막/분리 바인더**를 먼저 붙인다. 같은 소재명으로 다른 상태를 합치지 않는 규칙이다(p.8; Fig. 2, Fig. 4, Fig. S4). | 기공 연산자 자체와 진밀도 기준 |
| 단계 5 (복합 압밀, 간접) | 양극 조성, 조립 순서와 압력 이력은 시험 경계조건을 기록하는 예. 분리막 LPSCl과 양극용 ball-milled LPSCl이 같은 출발 분말 상태가 아님(p.7–8). | AM의 하중 몫·재밍·파괴, 복합 양극의 압력–기공 |
| 단계 7 · 후보 D0 (수송 결과 비교에 한함) | 바인더 증량과 같은 바인더의 섬유화를 구별한다. 기계적으로 이어진 망이 **pristine에서는 전자 누설망이 아니지만 환원 뒤에는 될 수 있다**. 이온 접촉망 계산의 검증 지표와 누설 지표를 분리할 실험적 이유(Fig. 2c,d; Fig. 4g). | DEM 접촉망, 퍼콜레이션 임계값, 섬유–입자 접촉저항. MPM 응력·변형률장도 없음. |
| 흐름 밖: 건식 분리막 PTFE 공정·열화 | 양극면과 음극면을 따로 기록하고 음극면만 바꾼 대조를 둔다. 평균 방전용량과 함께 휴지 후 정상화 용량·전압을 본다(Fig. 5). | 양극 내 AM 피복률의 검증 데이터로 바로 쓰지 못함 |
| **직접 자료 없음** | 단계 1·2·3·4·6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R7 | 3D 메모리·수렴·접촉 전환·순수 SE 압밀·제하·입자 형상 보존/변형·보정값 수·파괴 단위시험 없음. |

[카드 판정] DEM 분업 중 접촉망 수송과 **견줄 실험 반응**만 있다. 충전/Furnas dip·힘 사슬·파괴 계산은 없다. MPM의 부피 보존 소성 채움·입자 형상·응력장을 검증할 자료도, 양 모델 공통의 기공·Heckel 곡선도 없다.

## 9. 적용 인사이트

- **비교쌍을 두 종류로 둔다.** 같은 PTFE 함량에서 loops를 바꾸는 쌍(Fig. 2c)과, 비슷한 파단강도를 내도록 함량·loops를 달리한 쌍(p.2)을 따로 둔다. 전자는 가공 이력을, 후자는 **목표 강도를 달성하는 데 지불한 이온전도 손실**을 묻는다.
- **망을 관찰할 때 시편 처리법과 방향을 함께 남긴다.** 원막 상면 → 분리 PTFE 영상 → 단축 평행/수직 인장의 순서로 대조한다. 분리한 평면 영상만으로 원막의 두께 방향 연결망을 만들지 않는다(Fig. 2g,h; Fig. S4, Fig. S6).
- **누설 검출을 용량 보존율에만 맡기지 않는다.** 이중층의 음극면만 바꾼 뒤 같은 휴지시간에서 전압 및 회수 전하를 기록한다. Fig. 5f에서 겹치는 두 용량 곡선이 g,h에서는 갈린다. 이것이 사이클 중 접촉 손실과 충전 후 자기방전을 구별할 출발점이다.
- **전파 가설을 검증할 때는 국소와 벌크를 짝짓는다.** 접촉면/반대 면의 반응종과 별도 막의 전자전도도를 함께 보고, 관통 경로를 직접 보지 않았으면 ‘전파와 합치’라고 쓴다(Fig. 4). 흑점 신호를 면적 평균으로 취급하지 않는다.

## 10. 인용 가능 문장

아래 따옴표 안은 원문의 짧은 발췌다. 특히 *likely*, *proposed*, *suggest*의 강도를 보존한다.

| 위치 | 원문 | 인용할 때의 뜻 |
|---|---|---|
| p.1 | “the SSE layer must be ion conducting and electron insulating” | 분리막의 두 수송 요건 |
| p.2 | “SSE powder is shear-mixed with PTFE in a mortar and pestle until it forms a dough” | 분리막 출발 공정 |
| p.2 | “the film is folded in half and calendared again” | loop의 조작 정의 |
| p.2 | “The tensile strength was measured under Ar atmosphere” | 인장 환경 |
| p.2 | “most of the PTFE maintained its pristine spherical shape” | 적은 loops에서 분리 PTFE 관찰 |
| p.2 | “whereas the ionic conductivity remains similar” | 함량 고정·loops 증가에 대한 말 |
| p.3 | “a fibrillation temperature above Tg of PTFE likely increases the degree of fibrillation” | 전이온도에 기댄 해석 |
| p.3 | “aggregated 1D fibers are formed in uniaxial fibrillation” | 일축 인장 이방성의 설명 |
| p.3 | “randomly dispersed fibers are formed in biaxial fibrillation” | 이축막 SEM의 저자 해석 |
| p.3 | “the second and the third charge capacities were higher than the first discharge capacity” | 검은 점선의 비교 기준 |
| p.4 | “complete contact with Li metal was avoided” | 환원 실험의 접촉 조건 |
| p.4 | “the opposite side of the film, not in contact with Li metal, also appeared black” | 반대 면 관찰; 국소 흑점 |
| p.4 | “PTFE fibers remained intact after the chemical reduction” | 형상에 대한 말, 화학 상태에 대한 말이 아님 |
| p.5 | “electrons conduct through the reduced PTFE fibers” | 저자의 전파 설명 |
| p.5 | “lithium ions conduct through LPSCl” | 전파 설명의 다른 운반체 |
| p.5 | “degradation of LPSCl from reduced PTFE results in local blockage of lithium-ion transport” | 이온 차단 기전의 제안 |
| p.5 | “increased electron conductivity of reduced SSE film results in current leakage” | 전자 누설 기전의 제안 |
| p.6 | “both cells short-circuited within 40 cycles” | Li 이중층의 한계 |
| p.6 | “cannot be addressed simply with composite SSEs” | Li 장기 단락이 해결됐다는 해석을 배제 |
| p.6 | “the difference in their discharge capacities was negligible” | Si 장기 용량의 비교 |
| p.6 | “the current leakage issue became more apparent in charge storage capability” | 휴지 시험을 넣은 이유 |
| p.8 | “rested for 3 days without external pressure” | 화학 환원 휴지, 기계 제하 측정 아님 |
| p.8 | “by measuring a force at a fracture and dividing it by a cross-sectional area of the film” | 인장강도의 정의 |

## 11. 주의/한계

- **원문 내부 불일치 — 그림 참조.** p.2는 원료 입도·결정성에 처음에는 Fig. S1과 Fig. S2를 바르게 함께 들지만, 뒤에서 *“pristine spherical shape (Figure S2, Supporting Information)”*라고 한다. 원료 **형상 SEM은 Fig. S1**, Fig. S2는 XRD다. p.7 Experimental의 PTFE 안내도 Fig. S2이며, 거기서 입자 형상을 읽을 수 없다.
- **원문 내부 단위 표기.** p.8은 NCM과 Si에 각각 “1C = 200 mA h g⁻¹”, “1C = 3500 mA h g⁻¹”이라고 쓴다. 인쇄된 단위는 전류가 아닌 **비용량**이다. [카드 산술] 200 mAh g⁻¹ / 1 h = 200 mA g⁻¹, 3500 mAh g⁻¹ / 1 h = 3500 mA g⁻¹. §6의 면적용량·N/P는 비용량으로 계산하면 맞는다. 단위 표기를 별도의 질량 불일치로 확대하지 않는다.
- **서술 순서 주의.** p.6 휴지 결과 문장의 주어는 -2부터 나오지만 수치쌍은 Fig. 5g,h의 색과 맞추면 **-1/-2 = 0.93/0.81, 4.04/3.92 V**이다. 본문과 그림이 반대인 결과가 아니다. Si의 3회 CE(Fig. S7e)는 Li의 3회 CE(Fig. 3e)와 다른 전지 결과다.
- **시편·압력:** 롤 간격 ≠ 최종 두께; 인장강도 ≠ 입자 압축 항복; 성형압 ≠ 측정 중 압력 ≠ 작동압. Li와 Si 셀의 작동압 자체가 다르므로 두 계열의 절대 임피던스 차이를 음극 화학 하나에만 돌리지 않는다 [인쇄 p.8].
- **관측·인과:** XPS가 가리키는 것은 흑점의 표면 반응종이다. 과량 PTFE에서의 σₑ와 저함량 전지의 자기방전이 같은 크기로 일어났다는 검증은 없다. Li 장기 단락의 덴드라이트 귀속도 저자 해석이며, 덴드라이트를 직접 추적한 자료는 제시하지 않았다 [p.4–6].
- **범위:** 인장·전도도 점에 반복 수나 오차막대가 없고, Fig. 5f 캡션은 주위 온도에 의한 변동을 명시한다. 강도 포화의 정확한 loop, 연속 roll-to-roll 수율, 실용 박막의 문턱값을 정하는 데 쓰지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

원문 p.9 목록 그대로의 서지(제목·DOI 미수록). 용도는 이 논문이 해당 문헌을 인용한 맥락이지 그 원문을 확인한 결과가 아니다.

- [39] W. Ji, X. Zhang, D. Zheng, H. Huang, T. H. Lambert, D. Qu, *Adv. Funct. Mater.* 2022, **32**, 2202919. — p.2의 건식 SSE 선행·LiIn 음극 대조. 분리막 물성과 전지 검증 조건을 구분해 볼 후보.
- [42] Z. Zhang, L. Wu, D. Zhou, W. Weng, X. Yao, *Nano Lett.* 2021, **21**, 5233. — p.2의 interlayer 사용 선행, p.3의 저함량 PTFE 배합 근거. 층 설계 대조용.
- [43] G. Li, R. Xue, L. Chen, *Solid State Ionics* 1996, **90**, 221. — p.2, 4의 저전위 PTFE 불안정성 근거. 본 연구의 AB 대조 CV와 구분해 읽을 문헌.

## 13. [미확인] 목록

- 최종 낱장·성형 적층막의 실측 두께, 층별 질량/두께 분할, 금형 충전 높이, 진밀도·기공률과 압력별 변화, 탈압 뒤 높이·회복률.
- 롤 지름·표면 재료·회전속도/선속도·선압, 전단 혼합 시간/힘, 가공 분위기 상세, 인장 시편 폭·표점 거리·두께·속도의 숫자. 금형 재질과 plunger 재질은 명시됨.
- 분리막용 LPSCl 입도분포, PTFE grade·분자량, 섬유 길이·직경 분포·배향 텐서·3D 관통률. PTFE 원료 크기 상한에 대한 본문 기술은 있음.
- 막 단독 EIS 및 DC 측정 중의 유지압·실측 전도 거리, EIS 등가회로와 성분별 저항, 주파수별 원자료, 환원 면적률·전선 속도, 작동 중 저함량막의 σₑ.
- 독립 시편 수·재현 산포·통계 검정, 휴지 시험만으로 추출한 누설저항, 압력·온도별 장기 단락 확률.

## 🔗 관련 카드

- [`lee2024_shear_force_dry_process_cathode_coverage`](lee2024_shear_force_dry_process_cathode_coverage.md) — 후보 표 b24 L393. 양극 피복과 구분할 **분리막 PTFE 섬유화**의 원문.
- [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md) — 후보 표 b27 L411. 건식 분리막의 기계강도와 전기화학적 안정성이 갈리는 실험.
- [`hippauf2019_dry_film_ptfe_sulfide_cathode_sheet`](hippauf2019_dry_film_ptfe_sulfide_cathode_sheet.md) — 이 논문 ref [37]: 건식 PTFE 막이 바인더를 줄여 전자·이온 수송을 개선한 선행 (p.2) [메인 세션 연결 2026-11-30]
- [`zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane`](zhang2021_dry_ptfe_calendered_30um_sulfide_se_membrane.md) — 이 논문 ref [42]: interlayer 를 쓴 건식 PTFE 황화물 SE 막 · 0.2 % PTFE 배합의 근거 (p.2–3) [메인 세션 연결 2026-11-30]
- [`nam2018_dry_vs_slurry_mixed_electrode_binder_coverage_premixing_pouch`](nam2018_dry_vs_slurry_mixed_electrode_binder_coverage_premixing_pouch.md) — 이 논문 ref [24]: 바인더가 전자·이온 경로를 막는다는 근거 (p.1) [메인 세션 연결 2026-11-30]
- [`kato2016_high_power_assb_lsipscl_superionic`](kato2016_high_power_assb_lsipscl_superionic.md) — 이 논문 ref [6]: 전해질 재료 배경 (p.1 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`banerjee2020_interfaces_interphases_assb_review`](banerjee2020_interfaces_interphases_assb_review.md) — 이 논문 ref [2]: ASSB 배경 리뷰 (p.1 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`lee2020_silver_carbon_composite_anode_all_solid_state_li_metal`](lee2020_silver_carbon_composite_anode_all_solid_state_li_metal.md) — 이 논문 ref [10]: 음극 배경 (p.1 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb`](jung2019_cathode_electrolyte_chemical_reaction_sulfide_assb.md) — 이 논문 ref [14]: 양극–전해질 계면 배경 (p.1 · 서론 인용만) [메인 세션 연결 2026-11-30]
- [`wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode`](wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode.md) — 같은 묶음 (N-97): 음극 전위의 PTFE 환원 (탈불소 → LiF) 을 액체 LIB 흑연에서 보인 짝 · 이 논문의 환원 누설과 같은 반응 축 [메인 세션 연결 2026-11-30]
- [`han2024_fec_mitigates_ptfe_decomposition_dry_thick_graphite_anode`](han2024_fec_mitigates_ptfe_decomposition_dry_thick_graphite_anode.md) — 이 논문을 PTFE 분해 Raman (D · G) 의 출처로 인용 · 건식 PTFE 음극의 첫 리튬화 환원 분해 [메인 세션 연결 2026-11-30]
- [`lee2025_corolling_dryprocess_lpscl_ptfe`](lee2025_corolling_dryprocess_lpscl_ptfe.md) — 같은 재료 축: LPSCl + PTFE 건식 박막 SE (co-rolling · 저압 작동) [메인 세션 연결 2026-11-30]
- 카드 문제: 제공된 후보 서지에서 다른 논문을 가리키는 정황 없음. 인용 카드의 수치·동명이년·중복은 정본 확인 못 함 (API). 원문 자체의 참조·단위 문제는 §11.

<!-- 끝 보고
slug lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer · 카드 약 245줄 · 크롭 첨부로 본 14 / 안 본 1 · 손/재크롭 없음
INDEX_DEM 절 제안: 흐름 밖 실험 — 건식 SE 분리막 / PTFE 섬유화·누설
서지: 후보 제목·권·논문번호 일치; queue Author 공란을 첫 쪽 14인으로 보완, 쪽 범위 아닌 2301341
핵심: 0.5 wt%·30 loops 288 kPa/1.71 mS cm⁻¹; 환원막 σₑ 3.19×10⁻⁵ S cm⁻¹; 2일 휴지 0.93/0.81
카드 문제: 이웃 2차 값은 대조 불가; 원문 p.2 SEM 참조 S2→S1, p.8 1C 표기는 비용량 단위
남은 [미확인]: 최종 두께·기공률, EIS 중 유지압, 저함량 작동막의 환원 관통률
못 한 것: 정본 확인 못 함 (API); 파일·명령·크롭·INDEX·커밋·push 작업 없음
comparison_vs_ours_DEM: 막의 인장/이온전도 짝과 환원 전후 전자전도는 단계 7 외부 대조 전용; 압밀 보정 제외
남의 카드에 넣을 줄(두 이웃): [Lee 2023 건식 SSE 분리막](lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer.md) — 같은 PTFE 함량에서도 음극면 압연 이력이 휴지 손실을 가른다.
의도 대조: 채움
-->
