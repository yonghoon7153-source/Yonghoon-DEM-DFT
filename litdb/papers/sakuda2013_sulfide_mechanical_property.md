# 황화물 SE의 "유리한 기계적 물성" — 상온 가압소결·Young's modulus·이온전도도 — Sakuda (Sci. Rep. 2013)

> slug `sakuda2013_sulfide_mechanical_property` · DOI `10.1038/srep02261` · type `DEM` · digested `2026-07-28` · status ✅
>
> ⓘ **정본 승격 2026-07-28** — 원본 `claude/stoic-knuth-NObVQ:docs/lit_sakuda2013_sulfide_mechanical_property.md`.
> 단일-서랍 규칙(CLAUDE.md)에 따라 이관 — 그전까지 DFT webapp 목록에 안 떴다.


> slug `sakuda2013_sulfide_mechanical_property` · DOI `10.1038/srep02261` · type `exp` (압축시험 + 초음파 E + EIS + 셀) ·
> PDF `48827b6a-05._Sulfide_Solid_Electrolyte_with_Favorable_Mechanical_Property_for_AllSolidState_Lithium_Battery.pdf` ·
> digested `2026-06-26` · SI 보강 `2026-12-06` · status ✅ (본문 5쪽 전체 · SI 4 쪽 = Supplementary Fig. S1–S3 원문 대조 → 맨 끝 'SI 보강' 절 ·
> 옛 표기 "SI 는 PDF 에 미첨부 — 본문 인용만" 은 12-06 해소)
>
> 🔎 **원문 대조 2026-10-21** — 사용자가 PDF 를 다시 올렸다 (`1852c758-05._Sulfide_…_All-Solid-State_Lithium_Battery.pdf` · 5 pp ·
> sha256 `cc61f8c0…68dd3182`). 본문 전체를 이 digest 와 대조했다 — **ρ = 1.88 g/cm³ 는 75Li₂S·25P₂S₅ 를 약 200 ℃ 로 열간프레스한
> 투명 *유리* 펠릿의 밀도다 (결정 아님 · p.2 · p.5)** · digest 오기 정정 · 원문 오식 2 건 → **§13**.
>
> ★ **이 논문은 우리의 두 가지 토대 앵커의 원전(原典)이다:**
> (1) "황화물 SE는 **상온 냉간가압만으로 치밀화**(room-temperature pressure sintering)" — 우리 cold-press @300 MPa +
>     MPM 소성 void-fill 의 물리적 근거.
> (2) **황화물 유리의 Young's modulus ≈ 18–25 GPa** (75Li₂S·25P₂S₅ = **24 GPa**) — 우리 real-bulk E_SE ≈ 22–24 GPa
>     앵커의 원전. 우리 E_eff 1.35(DEM)/1.53(MPM)은 이 24 GPa의 *연화된 프록시*.
>
> ⚠⚠ **PROVENANCE 핵심 정정 (먼저 읽을 것):** 우리가 인용해 온 "**87 % 상대밀도 @ 300 MPa (= porosity 13 %)**"는
> **이 논문 본문에 stated 되어 있지 않다.** 본문이 명시하는 밀도 앵커는 "**relative density가 350 MPa 초과 압력에서 90 %를
> 넘는다(exceeds 90 % at over 350 MPa)**" 뿐이다. "87 % @ 300 MPa"는 **Fig 2a 곡선에서 눈으로 읽은(digitized) 추세값**으로,
> ±몇 %p 오차의 **추세(TREND)** 일 뿐 정밀 stated 값이 아니다. + 소재는 **75Li₂S·25P₂S₅ glass** (Li₃PS₄ 조성의 *유리*,
> glass-ceramic 아님), **우리 LPSCl argyrodite(Li₆PS₅Cl) 아님.** 자세한 판정은 §11.



> elements: Co Li O P S Zr
> methods: elastic

---

## 1. 한 줄 요약
황화물 유리 SE(Li₂S–P₂S₅ 계, 대표 75Li₂S·25P₂S₅)가 **상온 냉간가압만으로** 산화물(LLZO)과 달리 치밀한 펠릿이 되고
(Fig 2a: 압력↑ → 상대밀도↑, >350 MPa서 >90 %), 그 **Young's modulus가 18–25 GPa** (산화물 ~50 GPa과 유기폴리머 사이의
"중간값")로 **계면응력 완화에 유리**함을 처음으로 정량 제시한 황화물-기계물성의 고전. 치밀화 기구를 "room-temperature
pressure sintering"(Li⁺·PS₄³⁻ 이온이 입계로 확산·회전)으로 명명하고, 이것이 우리 DEM/MPM 냉간압밀·소성흐름 모델링의 물리적 토대.

## 2. 메타
| 저자 | 저널/년 | DOI | 소재 (SE/CAM) | 연구유형 |
|---|---|---|---|---|
| **A. Sakuda, A. Hayashi, M. Tatsumisago** (Osaka Prefecture University, Dept. Applied Chemistry; 제1저자 현 AIST) | **Sci. Rep. 3, 2261 (2013)**, OPEN (CC BY-NC-ND 3.0) | 10.1038/srep02261 | **Li₂S–P₂S₅ glass SE** (xLi₂S·(100−x)P₂S₅, x=50–80; 대표 **75Li₂S·25P₂S₅** = Li₃PS₄ 조성 *유리*) + 비교용 산화물 **Li₇La₃Zr₂O₁₂ (LLZO)**; 셀 CAM = **LiCoO₂**, 음극 graphite | **실험**: 압축시험(밀도-압력) + 초음파 펄스 E + EIS(σ-압력) + 단면 SEM + ASSB 셀. 시뮬레이션 없음 |
| 접수/수리/게재 | 2013-03-27 접수 / 2013-07-03 수리 / 2013-07-23 게재 | | ⚠ **NOT LPSCl, NOT NMC** | |

## 3. 핵심 물성 (수치) — 전부 추출
| 물성 | 값 | 조건 (P, 소재) | stated/digitized | 비고 |
|---|---|---|---|---|
| ★ 상대밀도 vs 압력 (본문 stated) | **"exceeds 90 % at over 350 MPa"** | 75Li₂S·25P₂S₅ glass, 상온 단축압축, 10 mm 몰드, 500 mg | **stated (본문)** | **유일한 stated 밀도 앵커**; "thus … remarkably high relative density … without heat treatment" |
| ★ 상대밀도 @ 300 MPa | **≈ 85–88 % (≈87 %)** → porosity **≈ 12–15 %** | 동상 (Fig 2a 곡선 읽음) | **digitized (Fig 2a)** ⚠ **추세만** | **본문에 300 MPa 정밀값 없음**; 곡선이 ~80 %대 plateau에서 350+서 90 % 교차 |
| 상대밀도 vs 압력 (Fig 2a 곡선 전체) | ~0 MPa near 0 → ~30 %(저압) → ~50 %(~30 MPa) → ~60–65 %(~75 MPa) → ~75 %(~150) → ~80 %(~200) → ~85–88 %(~300) → ~90 %(~350) → ~93–95 %(~450) | 동상 | **digitized** | 전형적 가압 치밀화 곡선(저압 급상승→고압 수확체감), Heckel류 |
| 상대밀도 기준 밀도(분모) | **ρ_glass = 1.88 g/cm³** | **75Li₂S·25P₂S₅ 투명 유리 펠릿** — 약 200 ℃ (Tg 근처) 열간프레스 (방법 = Fig 3b · Ref 9) | **stated (p.2 · 원문 확인 2026-10-21)** | rel.density = ρ_coldpress / ρ_hotpress (완전치밀 유리 근사). ⛔ **결정 밀도가 아니다** — Methods p.5: bulk 유리를 만들 수 없어 열간프레스 펠릿으로 대신 · "결정 밀도로 추정한 값과 거의 같다" (결정상·값 미기재) · 측정법 미기재 → §13 |
| ★ Young's modulus (범위) | **18–25 GPa** | xLi₂S·(100−x)P₂S₅ glass, x=50–80 mol% | **stated** | Li₂S 함량↑ → E↑; **산화물(~50 GPa)과 유기폴리머 사이 "중간값"** |
| ★ E (75Li₂S·25P₂S₅) | **24 GPa** | Li 티오포스페이트 유리(우리 LPSCl과 같은 sulfide계) | **stated (본문)** | ★ **우리 real-bulk E_SE 24 의 원전** ⚠ **값 의심 (2026-12-21 전수조사 · 판정 안 함)**: 같은 그룹 JCSJ 2013 (`sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` L57 · L91) 표 1 은 75Li₂S 열간 190 °C = **23** GPa [인쇄] — 다른 논문이고 두 그림의 50 · 70 · 80 mol% 점은 0.02 GPa 안에서 같으며 75 mol% 만 24 ↔ 23 → 출처를 적을 때 어느 논문인지 밝힌다. |
| E (50Li₂S·50P₂S₅) | **18 GPa** | sulfide glass | **stated** (⚠ 원문 p.3 인쇄는 **'18 Pa'** — 오식 · §13-5) | cf. 50Li₂O·50P₂O₅ 산화물 = **50 GPa** (≈1/3) |
| E (75Na₂S·25P₂S₅) | **18 GPa** | Na 티오포스페이트 유리 | **stated** | Na(큰 이온반경) < Li(24) — 큰 이온 → E↓ |
| Young's modulus (Fig 5 점들) | **~17.5 / ~22 / ~23.5 / ~25 GPa** @ Li₂S **50 / 70 / 72 / 80 mol%** | hot-press 고밀도 펠릿, 각 Tg서 | **digitized (Fig 5)** | 4점 단조증가; 25 GPa(x=80)이 최고 ⚠ **원문과 다름 (2026-12-21 전수조사 · 이 줄의 주장은 그대로 두고 표시만 함)**: 같은 크롭 `fig_5.png` 를 화소로 다시 읽으면 셋째 점은 x = **75** mol% · ≈**24.0** GPa (17.49 · 21.87 · 23.99 · 25.29 @ 50 · 70 · 75 · 80) — 확인: `sakuda2013_jcsj_…` L57. |
| E 측정법 | **초음파 펄스(ultrasonic pulse) 법** | Tg서 열간프레스한 *고밀도 펠릿*(공극영향 배제) | **stated (Methods, Ref 15 McSkimin — 원문 참고문헌엔 'McSram' 으로 인쇄 · §13-5)** | 시료 10 mm φ × 수 mm, **비닐 봉투 안**에서 측정 (공기 차단 · 원문 "plastic bags") |
| ★ 이온전도도 (75Li₂S·25P₂S₅, 냉간프레스) | **3.1 × 10⁻⁴ S/cm = 0.31 mS/cm** @ **360 MPa**, 상온 | 냉간프레스 펠릿 | **stated (본문)** | bulk(열간프레스) **3.4 × 10⁻⁴ = 0.34 mS/cm**에 근접 |
| σ vs 압력 (Fig 4) | ~10⁻⁵서 시작 → **70 MPa서 ~10⁻⁴로 급상승** → 360 MPa서 3.1 × 10⁻⁴로 점진 | 75Li₂S·25P₂S₅, 상온 EIS | **digitized + stated** | "increases dramatically to 10⁻⁴ at 70 MPa then gradually" — σ-vs-P가 밀도-vs-P와 같은 형태 |
| bulk σ (열간프레스, 점선) | **3.4 × 10⁻⁴ S/cm** | hot-pressed 투명 펠릿 | **stated** | Fig 4 점선 기준 |
| LLZO(산화물) σ (냉간프레스) | "측정 어려울 만큼 낮음(GB저항 매우 큼)" | Li₇La₃Zr₂O₁₂, 상온 가압 | **stated (정성)** | 황화물과 대비 — 산화물은 1000 ℃+ 소결 필요 |
| ASSB 셀 용량 | **133 mAh g⁻¹** | LiCoO₂(SE-코팅) / graphite / Li₂S–P₂S₅, 11 mA g⁻¹, 360 MPa 셀 | **stated** | "relatively good cycle performance"(SI Fig S3) · ⚠ **SI Fig. S3 는 이 풀셀이 아니라 반쪽 셀 둘이다** (SI p.4 캡션): (a) SE 코팅 LiCoO₂ ‖ In 박 · 유지율 1 → 10 사이클 ≈ 100 → **96.0 %** · (b) SE 코팅 graphite ‖ Li–In · 1 → 50 사이클 ≈ 100 → **95.6 %** (SE = 80Li₂S·20P₂S₅ · 점 값 = PDF 벡터 좌표 판독 · 전류 · 전압창은 SI 에 없음) · 이 행의 LiCoO₂/graphite 풀셀 사이클 자료는 **SI 에도 없음** · 용량 분모 = **양극 복합체 질량(전해질 포함)** (p.4) |
| 셀 시험 조건 | 0.13 mA cm⁻² (≈11 mA g⁻¹), 2.8–4.6 V, 상온, Ar | 셀 = 360 MPa 가압 3층 펠릿 | **stated (Methods)** | 양극=PLD로 80Li₂S·20P₂S₅ 코팅한 LiCoO₂ |
| PSD (입자크기) | 유리 분말 **수 µm–10 µm** ("several to ten micrometers" · 이전 판 '수~수십 µm' 정정) | 75Li₂S·25P₂S₅ glass powder | **stated (정성)** | D10/D50/D90 수치 **없음** — 정성만 |
| porosity / coverage / Z / Heckel P_y | **n/a** | — | — | 이 논문은 porosity·coordination·coverage·Heckel **수치 안 줌**(밀도 곡선만) |

## 4. 시뮬레이션 방법 ★
**시뮬레이션 없음 — 순수 실험 논문.** (우리 DEM/MPM의 frame[4] **외부 실험 앵커** + 물리 토대.) 실험 방법:
- **분말 제조**: Li₂S–P₂S₅, Na₂S–P₂S₅ 유리를 **유성볼밀**(Fritsch P7, ZrO₂ 45 mL 용기 + 500개 4 mmφ ZrO₂ 볼, 510 rpm, 10 h)
  = mechanochemical milling. 75Na₂S·25P₂S₅는 Na₂S(Nagao)로 별도 제조. 전 과정 dry Ar.
- **압밀(밀도-압력 곡선)**: 상온 **단축 냉간프레스** 또는 ~200 ℃ 열간프레스, **10 mm φ 몰드**, 75Li₂S·25P₂S₅ **500 mg**.
  bulk(분모) 밀도 = 각 조성의 **열간프레스 투명 유리 펠릿** 밀도 — "Li₂S–P₂S₅ bulk 유리는 만들기 매우 어렵고 보고된 적이 없어서" ·
  그 값은 "결정 밀도로 추정한 값과 거의 같았다" (결정상·값 미기재) · 75Li₂S·25P₂S₅ = **1.88 g/cm³** (p.2). rel.density = ρ_coldpress / ρ_hotpress (p.5).
  (⚠ 이전 판 "측정 어려워 *유리 결정 추정밀도*" 는 원문을 뭉갠 표현이라 2026-10-21 정정 — '결정 1.88' 오기와 같은 혼동을 부른다)
- **E 측정**: **초음파 펄스법**(McSkimin Ref 15), Tg서 열간프레스한 **고밀도 펠릿**(공극 영향 제거) 10 mmφ × 수 mm, 비닐 봉투 안 (공기 차단).
  (Japan Fine Ceramics Center 기술지원.)
- **σ 측정**: 임피던스 분석기(Solartron 147055BEC), 10 Hz–1 MHz, ~10 mV, dry Ar.
- **셀**: LiCoO₂(D-10, Toda Kogyo) + 80Li₂S·20P₂S₅ + graphite(Timrex SLP50, Timcal). LiCoO₂·graphite 둘 다 **PLD로 80Li₂S·20P₂S₅ 박막 코팅**
  (Ref 14). **무탄소** · 양극 LiCoO₂ : SE 막 ≈ **90 : 10** · 음극 graphite : SE ≈ **90 : 10** (wt · 이전 판 '양극 80:20' 오기 정정 2026-10-21).
  전극 10 mg + SE 80 mg 을 10 mm 폴리카보네이트 관에서 **360 MPa** 상온 가압한 3층 펠릿 · 스테인리스 봉 집전체 · dry Ar 글러브박스.
- **단면 SEM**: JEOL JSM-6610A · Ar 이온밀링(E-3500, Hitachi — dry Ar 안에서, 공기 노출 차단)으로 매끈 단면 또는 파단면.
- **입자 처리** ★ (우리 DEM판 "무질서 처리"에 해당하는 항목): **해당 없음(실험).** 단, *물리적 결론*이 우리 모델의
  입자 처리와 직결 — Sakuda는 입자가 가압 시 **"서로 자라나 입자크기 증가, 입계·공극 감소"**(Fig 2c→2d, Fig 3)를 SEM으로
  관찰. 이는 **rigid-sphere가 아니라 진짜 SHAPE 소성/유합(coalescence)** 임을 보여줌 → 우리 **MPM 소성 void-fill / SEM
  코어보존+경계평탄화** morphology가 모사하려는 *바로 그 현상*. (우리 DEM 강체 구는 이를 못 잡아 18× 연화 프록시로 럼핑.)

## 5. Figure set ★ (각 그림 수치와 함께)
| Fig | 내용 (무엇을 보여주나) | 수치 | 우리가 참고할 점 |
|---|---|---|---|
| **1** | 상온 펠릿화한 **산화물 LLZO**(a) vs **황화물 80Li₂S·20P₂S₅ glass**(b) 파단면 SEM 대비 | 둘 다 20 µm scale; LLZO는 입자 간 공극·각진 입계 뚜렷, 황화물은 상대적으로 치밀 | **산화물=가압만으로 안 치밀(소결 필요) / 황화물=가압만으로 치밀** — 우리 cold-press 가정의 시각적 근거 |
| **2a** | ★ **75Li₂S·25P₂S₅ glass 상대밀도 vs 몰딩 압력** (핵심 앵커 그림) | x축 0–500 MPa, y축 0–100 %; ~30 %(저압)→~50 %(~30)→~65 %(~75)→~80 %(~200)→**~87 %(~300, 읽음)**→**>90 %(>350, stated)**→~95 %(~450) | ★ **우리 "87 %@300 / >90 %@350" 앵커의 원천 곡선** — 단 300값은 digitized(추세), 350+ 90 %만 stated |
| **2b/c/d** | 75Li₂S·25P₂S₅ glass 분말 SEM: **가압 전(b)** / **74 MPa(c)** / **360 MPa(d)** 파단면 | 입자 수~수십 µm; **압력↑ → 입자크기 증가**(유합) | **가압이 입자를 *물리적으로 합친다*(SHAPE 변화)** = 우리 MPM void-fill / 강체 구 한계의 시각 증거 |
| **3a/b** | **80Li₂S·20P₂S₅ glass, 360 MPa 가압** 매끈 단면(이온밀링) @ **25 ℃(a, 냉간)** vs **200 ℃(b, 열간 · Tg 근처)** | "**입계 거의 안 보임**(grain boundaries hardly visible), 입자 유합, 공극 매우 적음"; inset = 펠릿 사진 — (a) 불투명 노란 원판 · (b) 갈색 반투명 원판 (crop figure-read 2026-10-21 · 본문 "transparent") | **상온 가압만으로 입계가 사라질 만큼 치밀** — "room-temperature pressure sintering" 직접 증거; 200 ℃(≈Tg)는 더 치밀(투명). ⚠ p.2 의 1.88 문장 "see Fig. 3b" 는 이 (b) — **열간프레스 방법의 예시**이고 조성이 80:20 이라 1.88 펠릿 자체가 아니다 |
| **4** | ★ **75Li₂S·25P₂S₅ σ vs 몰딩 압력** | ~10⁻⁵서 시작 → **70 MPa서 ~10⁻⁴로 급상승** → 360 MPa서 **3.1 × 10⁻⁴**; 점선 = 열간프레스 bulk **3.4 × 10⁻⁴** | ★ **σ-vs-P가 밀도-vs-P와 같은 무릎 형태**(저압 급상승→고압 포화) = 우리 Heckel knee / Bazzoun σ-포화@400 / Doux 접촉포화@~25 MPa 와 같은 계열 |
| **5** | ★ **Li₂S–P₂S₅ glass Young's modulus vs Li₂S 함량** | x축 30–100 mol% Li₂S, y축 0–30 GPa; **4점 ~17.5/~22/~23.5/~25 GPa @ x=50/70/72/80**; 본문: 50→18, 75→**24**, Na 75→18 | ★ **우리 real-bulk E_SE 24 의 원천** + "Li₂S↑→E↑" 추세 + 산화물(50) 대비 ~½ ⚠ **원문과 다름 (2026-12-21 전수조사 · 표시만 함)**: 셋째 점 = x 75 mol% · ≈24 GPa (화소 판독 · `sakuda2013_jcsj_…` L57). |
| **6a** | 복합 양극 모식: SE-코팅 전극입자 | 회색=전극입자, 노랑=SE 코팅; 부피변화 시 SE가 *버퍼*로 균열억제 | 우리 CBD/계면 morphology 개념(SE가 AM을 감싸 응력완화) |
| **6b** | **LiCoO₂ + 80Li₂S·20P₂S₅ PLD코팅** 양극 단면 SEM | "매우 치밀, 공극 거의 없음", SE가 LiCoO₂와 밀착 | SE-코팅 = 계면접촉↑ = 우리 coverage 개념의 정성 근거 |
| **6c** | 셀 충방전 곡선(LiCoO₂/graphite/Li₂S–P₂S₅, 11 mA g⁻¹) | **133 mAh g⁻¹**, 1–5 V 영역 | 황화물 SE 셀이 상온 가압 제작만으로 동작 — 우리 소재계 동작성 |

## 6. Post-processing ★
- **무엇**: (1) **상대밀도** = ρ_coldpress / ρ_glass(완전치밀 근사 = 열간프레스 투명 유리 펠릿 1.88 g/cm³ · 결정 아님) vs 압력 — *Heckel·porosity convention*의
  실험판(공극 = 1 − rel.density). (2) **초음파 펄스 E** (McSkimin). (3) **EIS σ** (Nyquist → bulk σ). (4) **Raman**(SI S1: 가압
  전후 국소환경 거의 불변 — SI p.2 · 75Li₂S·25P₂S₅ 미가압 분말 · **370 MPa** · **480 MPa** 펠릿 세 스펙트럼의 주 피크가 모두 ≈ 420 cm⁻¹
  · 위치 차 < 1 cm⁻¹ (PDF 벡터 판독 · 피크 귀속 문장은 SI 에 없음) · ⚠ 이 그림의 캡션은 'Supplementary Figure **S3**' 로 오식 인쇄)
  + **XRD**(SI S2: 가압 후 비정질 유지 = 저온 소결, Tg보다 훨씬 낮은 온도서 치밀화 — SI p.3 · 같은 분말 가압 전 · **370 MPa** 가압 후 ·
  2θ 10–80° (CuKα) 에 넓은 halo 둘 (≈ 17° · ≈ 30° · PDF 벡터 판독 · 넓어서 ±1°) 뿐 · 결정 피크 없음). (5) **단면 SEM**(이온밀링).
  ⚠ SI 의 가압 370 · 480 MPa 는 본문 σ · 셀 압력 (360 MPa) 과 다른 값이다.
- **도구**: Fritsch P7 볼밀, Solartron 147055BEC, 초음파 장비(JFCC), Hitachi E-3500 이온밀, PLD(양극 코팅).
- **수치화·플롯**: 밀도-vs-P / σ-vs-P / E-vs-Li₂S% 3개 곡선. **porosity·coordination·coverage·tortuosity·Heckel-fit 수치 없음**
  (우리가 이 논문에서 가져올 수 있는 *직접* 수치는 **밀도-vs-P 곡선 + E 18–25/24 + σ 0.31/0.34 mS/cm** 뿐).

## 7. 핵심 메커니즘·논증 흐름 (논문 전체 서사 — paper-level)
1. **문제**: ASSB는 안전하나, SE의 *이온전도도*뿐 아니라 *기계물성*(탄성률·치밀화 거동)이 실용성에 결정적인데 그간 황화물의
   기계물성이 정량화 안 됨(측정 어려움 — 대기 불안정 → inert 취급 필요).
2. **현상**: 황화물 Li₂S–P₂S₅ glass는 **상온 냉간가압만으로** 치밀 펠릿이 됨(Fig 1·2). 산화물 LLZO는 1000 ℃+ 소결 필요. →
   저자들이 이를 **"room-temperature pressure sintering(상온 가압소결)"**으로 명명.
3. **치밀화 기구**: 가압 시 **Li⁺와 PS₄³⁻ 이온이 입계로 확산·회전**하여 인접입자가 유합(coalesce) → 입계·공극 감소(Fig 2b→d,
   Fig 3 입계 소멸). XRD(가압 후 비정질 유지)·Raman(국소환경 불변)이 *상전이가 아닌* 물리적 치밀화임을 확인.
4. **왜 황화물만 되나(결합에너지 논증)**: Li–S 결합에너지 < Li–O → 결합이 약하고 **공유결합성(covalent)**이 강함 → 정전반발↓ →
   응력 하에 Li⁺·PS₄³⁻가 **회전·확산하기 쉬움**(small-scale plasticity) → 상온 소결 가능. 유리구조(큰 자유부피, 낮은 Tg)도 유리.
5. **탄성률(Fig 5)**: 황화물 E = **18–25 GPa**, 산화물(~50)의 절반·유기폴리머보다 높은 **중간값**. 이것이 ASSB에 **유리**한 이유 —
   너무 단단하면(산화물) 충방전 부피변화 시 SE가 균열을 못 메워 응력집중·파단; 너무 무르면 구조유지 실패. **중간 E = 부피변화에
   탄성적으로 대응 + 계면접촉 유지**. (Li₂S↑→E↑; 큰 이온 Na→E↓.)
6. **이온전도도(Fig 4)**: 냉간프레스 σ = 3.1 × 10⁻⁴ S/cm @360 MPa, 열간프레스 bulk(3.4 × 10⁻⁴)에 근접 = **상온 가압만으로 거의
   bulk 수준 전도** 달성. σ-vs-P가 밀도-vs-P와 같은 무릎(70 MPa서 급상승→포화) = **밀도(접촉)↑가 σ↑를 견인**.
7. **응용(Fig 6)**: SE-코팅 복합양극(PLD) → 계면 밀착 → 상온 가압 제작 셀이 133 mAh g⁻¹ 동작. SE가 부피변화 *버퍼*.
8. **결론**: 황화물 SE = 높은 σ + (낮은 결합E·유리구조 덕의) **상온 가공성** + **중간 E** → ASSB에 이상적.

## 8. 기술 미니용어집
- **Room-temperature pressure sintering(상온 가압소결)**: 가열 없이 가압만으로 입자가 유합·치밀화하는 현상(이 논문 명명). 이온
  확산/회전이 입계서 일어나 입계·공극 감소. = 우리 cold-press @300 MPa 의 물리 명칭.
- **Relative density(상대밀도)**: ρ_실측 / ρ_완전치밀. = 1 − porosity. 이 논문은 열간프레스 유리 펠릿 ρ_glass=1.88 로 정규화 (결정 밀도 아님 · §13).
- **초음파 펄스법(ultrasonic pulse method)**: 종/횡파 음속 → 탄성계수. 공극이 음속을 왜곡하므로 **고밀도(열간프레스) 시료**서 측정.
- **Small-scale plasticity(소규모 소성)**: 약한 결합·공유성 덕에 응력 하에 이온이 국소적으로 재배열 → 황화물의 "무름". = 우리
  σ_y 0.05–0.30 GPa(soft sulfide) / E_eff 연화의 물리 근원.
- **글래스 vs 글래스세라믹**: 이 논문 밀도/σ는 **glass**(비정질). glass-ceramic(결정화)은 별개 — 여기 밀도-vs-P는 *유리* 기준.

## 9. 우리 DEM+MPM 대비 → `our_dem_baseline.md`
| 항목 | 이 논문 (Sakuda 2013) | 우리 | 차이 / 이유 (same-family vs LPSCl / 실험 vs 모델) |
|---|---|---|---|
| **밀도-vs-P 앵커** | "**>90 % @ >350 MPa**" (stated) + ~87 %@300(digitized 추세) | DEM pure-SE ~10 % porosity(=90 %) @300; real_14 15.6 % | **같은 황화물-유리 family 거동(가압 치밀화)**; 단 소재·압력 조건 다름 → §11 판정 |
| **E_SE** | **18–25 GPa**, 75Li₂S·25P₂S₅ = **24 GPa** (초음파, stated) | real-bulk **22–24** / E_eff **1.35**(DEM)·**1.53**(MPM) | ★ **우리 real 24의 원전.** 1.35/1.53 = 이 24의 *연화 프록시*(granular 재배열 럼핑) — Sakuda가 real E가 뻣뻣함을 *측정*으로 확정 |
| **냉간 치밀화 물리** | "상온 가압소결"(이온 확산·유합, Fig 2·3 입계소멸) | DEM cold-press @300 + MPM 소성 void-fill·morphology | ★ **우리 모델 전제의 실험 토대.** Sakuda SEM(입자 유합)= 우리 MPM SHAPE 소성이 모사하려는 현상 |
| **입자 거동** | 가압 시 입자 *유합·성장*(SHAPE 변화, SEM) | DEM=강체 구(형상 불변, δ 프록시) / MPM=진짜 SHAPE 소성 | **Sakuda는 진짜 SHAPE 변화를 관찰** → 우리 강체-구 DEM 한계를 *실험이 직접 지적* → MPM이 메우는 것이 옳음(frame[5]) |
| **σ** | 냉간 0.31 / bulk 0.34 mS/cm (75Li₂S·25P₂S₅) | σ_grain **3.0 mS/cm**(Cronau LPSCl 단결정) | **소재가 다름**: Li₃PS₄ glass σ(~0.3) ≪ LPSCl(~1–3) — σ는 argyrodite가 ~10× 높음. **σ 절대값 전이 금지**, σ-vs-P *형태*만 |
| **σ-vs-P 형태** | 70 MPa 급상승→포화(Fig 4) | Heckel knee P_y 138; Bazzoun σ-포화@400; Doux 접촉@~25 MPa | **같은 계열**(접촉↑→σ↑→수확체감) — frame[4] 추세 교차검증 |
| **porosity floor / Heckel 수치** | n/a (밀도곡선만, fit·floor 수치 없음) | rigid-sphere floor ~20 %; Heckel R²0.965 | Sakuda는 fit 안 함 — 곡선 자체가 우리 Heckel/DPC 타깃 *형태* 제공 |

## 10. 적용 인사이트 (내 연구에 어떻게)
- ① ★ **E_SE 24 GPa의 1차 출처로 인용**: 우리 "real-bulk E_SE ≈ 22–24 GPa, E_eff 1.35/1.53은 연화 프록시" 서사의 **literature
  origin**. Sakuda(24, 초음파 측정) + Bazzoun(22.1, LPSCl)이 우리 24를 양쪽에서 고정. "E_eff는 임의가 아니라 *측정된* 24의
  연화"라는 frame[2] 논거를 **measurement로 뒷받침**.
- ② ★ **"황화물은 상온 가압만으로 치밀화"의 1차 출처**: 우리 DEM cold-press @300 + MPM 소성 void-fill 전제의 **물리적
  정당화**(산화물처럼 소결 불필요). Fig 2·3(입자 유합·입계소멸 SEM) = 우리 MPM morphology(코어보존+경계평탄화)가 모사하는
  바로 그 현상의 실험 증거 → MPM이 frame[5]의 "역학/morphology 절반"을 정당하게 소유.
- ③ **밀도-vs-P 곡선을 우리 Heckel/DPC 타깃 *형태*로**: Fig 2a(저압 급상승→고압 포화)는 우리 Heckel `ln(1/(1−D))=K·P+A` /
  homogenized-REV DPC가 재현해야 할 곡선 형태. 단 **소재가 Li₃PS₄ glass라 절대 porosity는 LPSCl과 다름** → *형태/추세*만
  (`docs/data/densification_porosity_db.csv`에 same-family 데이터점으로 추가, precision=trend_digitized).
- ④ **σ-vs-P 무릎**: Fig 4(70 MPa 급상승→포화)를 Bazzoun(σ@400 포화)·우리 P_y 138 과 같은 계열로 묶어 "압력↑→접촉↑→σ↑→
  수확체감"의 소재-일반성 증거로.

## 11. ★ DENSITY / E-MODULUS ANCHOR-PROVENANCE 판정 (먼저 봐야 할 §)
**A. "87 % 상대밀도 @ 300 MPa (= porosity 13 %)" — 부분 정정.**
- 본 논문 PDF 본문에 **stated 되어 있는 밀도 앵커는 단 하나**: *"The relative density … exceeds 90 % when the 75Li₂S·25P₂S₅
  glass powder is compressed by a pressure of **over 350 MPa**."* (p.2). → **stated = ">90 % @ >350 MPa"** (porosity <10 %).
- **"87 % @ 300 MPa"는 본문에 없다.** Fig 2a 곡선을 **눈으로 읽은(digitized) 추세값**이며, 300 MPa 지점은 곡선상 대략 **85–88 %**
  (porosity ≈ 12–15 %)에 해당. ±몇 %p 오차의 **TREND** 로만 인용 가능, **stated 정밀값으로 인용 금지.**
- **소재 확정**: 밀도-vs-P 곡선(Fig 2a)의 소재 = **75Li₂S·25P₂S₅ (mol%) glass** (= Li₃PS₄ 조성의 *유리*, glass-ceramic 아님).
  단면 SEM(Fig 3)은 **80Li₂S·20P₂S₅ glass**. **둘 다 우리 LPSCl argyrodite(Li₆PS₅Cl) 아님.**
- **압력 확정**: 곡선 x축 0–500 MPa, 본문 명시 압력 = **350 MPa(>90 %), 360 MPa(σ·셀), 74 MPa(SEM), 70 MPa(σ 급상승)**.
  **300 MPa는 본문에 특정값으로 등장하지 않음.**
- ⇒ **판정**: 우리 "87 %@300 (porosity 13 %)"는 **이 논문 Fig 2a에서 digitized 한 추세값이며, stated 앵커는 ">90 %@>350 MPa"**.
  Minnmann/Trevisanello provenance 엄밀성과 동일하게: **"Sakuda 2013 Fig 2a (75Li₂S·25P₂S₅ glass, digitized): rel.density ~87 %
  @ ~300 MPa (TREND); stated: >90 % @ >350 MPa"** 로 표기. (우리 DEM pure-SE 90 %는 **>350 MPa stated 와 정합** — 300 MPa
  digitized 87 %와도 추세 일치하나, *압력이 다름*에 주의.)

**B. Young's modulus ~20 GPa — 확정(stated).**
- **18–25 GPa** (초음파, x=50–80 mol% Li₂S) **stated**, **75Li₂S·25P₂S₅ = 24 GPa stated**, 50Li₂S·50P₂S₅ = 18 stated,
  산화물 50Li₂O·50P₂O₅ = 50 GPa. → ★ **"sulfide E ~18–25 GPa, 우리 real 24"는 *이 논문이 정확한 1차 출처*. 확정.**
- 매핑: 우리 real-bulk **22–24 GPa** = Sakuda 24(이 논문) ∩ Bazzoun 22.1(LPSCl). 우리 **E_eff 1.35(DEM)/1.53(MPM)**는 이
  24의 **18× 연화 프록시**(강체-구/단상-연속체가 못 잡는 granular 재배열·GB-slide·micro-fracture 럼핑) — Sakuda가 **real E가
  뻣뻣함을 측정으로 확정**해 줌으로써 "1.35는 임의 아니라 *측정된 24의 연화*"라는 우리 논거가 성립.

**C. "Three-way agreement" 재서술(정직).**
- 우리가 말해 온 "DEM ~13–17 % ↔ Sakuda ↔ Minnmann" 3-way porosity 일치는 **압력·소재가 각기 다름**을 명시해야 정직:
  - **DEM/우리**: LPSCl, **300 MPa**, pure-SE ~10 % / composite 15.6 %.
  - **Minnmann 2021 JES**: NCM622+LPSCl 복합, 압밀 **380 MPa**, porosity **13–17 %**(복합, *pure-SE 아님*).
  - **Sakuda 2013**: 75Li₂S·25P₂S₅ **glass**(≠LPSCl), **stated >90 %(porosity<10 %)@>350 MPa** / digitized ~87 %@~300.
- ⇒ 세 값은 **"황화물-유리계가 수백 MPa 냉간가압서 porosity ~10–17 %로 치밀화"**라는 **거동(추세)의 3중 정합**이지,
  **같은 소재·같은 압력의 byte-identical 수치 일치가 아니다.** Sakuda의 기여 = **same-family 거동·E·물리** 앵커 (절대 porosity의
  소재-특정 정밀값은 LPSCl 쪽 Minnmann/Doux/우리 DEM이 소유).

## 12. 주의/한계 (over-claim 방지)
- ⚠ **소재가 LPSCl argyrodite 아님**: 75/80Li₂S·25/20P₂S₅ **glass**(= Li₃PS₄ 조성 유리). 우리 Li₆PS₅Cl과 **다른 황화물.**
  → **σ 절대값(0.3 mS/cm) 전이 절대 금지**(LPSCl는 ~1–3으로 ~10× 높음); **밀도 절대값도 소재-특정**. **기계물성·치밀화 물리·
  E 추세는 same sulfide family 라 전이 가능**(soft, 상온 치밀, 중간 E).
- ⚠ **밀도 "87 %@300"은 digitized(추세)** — stated 는 ">90 %@>350 MPa"뿐(§11). 정밀 cite 금지.
- ⚠ **glass ≠ glass-ceramic**: 밀도/σ는 *유리* 기준. 결정화(glass-ceramic)는 σ 더 높을 수 있으나 이 곡선과 별개.
- ⚠ **E는 hot-press 고밀도 펠릿서 초음파 측정**(공극 배제) = *재료 고유 E*. 우리 *압밀용 E_eff* (granular bed의 유효강성)와는
  **층위가 다름**(real-material E vs effective-bed E) — Sakuda 24는 우리 *real-bulk* 칸에만 매핑, E_eff 1.35와 직접 동일시 금지.
- ⚠ **porosity·coordination·coverage·tortuosity·Heckel-fit 수치 없음** — 우리가 가져올 직접 수치는 밀도-vs-P 곡선 + E + σ 뿐.
- ⚠ **2013년 초기 황화물 논문** — PSD(D10/50/90) 수치 없음(정성 "수~수십 µm" → §13-4 에서 "수 µm–10 µm" 로 정정), SI(S1–S3) =
  정성 그림 셋 (Raman · XRD · 반쪽 셀 유지율 · 12-06 원문 대조) — 밀도 · E · PSD · porosity 수치는 **SI 에도 없음**.
- ⚠ **시뮬레이션 없음** — frame[4] **외부 실험/물리 앵커**로만(우리 Kirchhoff/Holm·삼중항·MPM 변형장 우위 유지).
- ⚠ **ρ_glass 1.88 은 열간프레스 *유리 펠릿* 밀도** — "결정 Li₃PS₄ 밀도" 로 인용 금지 (§13).

## 13. 🔎 원문 대조 (2026-10-21 · 사용자 PDF) — ρ = 1.88 g/cm³ 의 정체 + digest 정정
**왜**: li2s 소셀 유리 트랙(외부 1저자 회신 CX Q-CX-3d ②)이 밀도 이탈 기준 *"결정 Li₃PS₄ 1.88 g/cm³"* 의 상 이름·출처를 요구했다.
저장소에서 이 값이 stated 로 있는 곳은 이 digest §3 하나였고, 10-19 에 *"유리 밀도를 결정으로 잘못 적은 것 — 추정"* 으로 적어 뒀다
(`db/properties/lpscl_glass_control_li3ps4_runlog_2026_10_05.json` `✅_밀도_기준_1.88_상과_출처_2026_10_19`). 이번에 원문으로 확인했다.

- **PDF**: `1852c758-05._Sulfide_Solid_Electrolyte_with_Favorable_Mechanical_Property_for_All-Solid-State_Lithium_Battery.pdf`
  (5 pp · sha256 `cc61f8c0a3693f52266810b7f5351e66f15bc75a6950dae4be5faffa68dd3182` · repo 에 안 넣음 — `litdb/inbox/` .gitignore 관례).
  처음 digest 때의 파일은 `48827b6a-05._…AllSolidState…pdf` — 같은 논문 (제목·5 pp).
- **대조 범위**: 본문 텍스트 전체 (pdftotext) + `figures/<slug>/fig_3.png` (Fig 3 과 같은 쪽 본문). **Fig 2a · Fig 5 의 digitized 값은 다시 안 읽었다.**

### 13-1. 1.88 이 나오는 원문 두 곳 (verbatim)
- **p.2 (Results · Fig 2a 단락)**: *"The total relative density was determined using 75Li₂S·25P₂S₅ transparent glass prepared by hot
  pressing at about 200 °C (see Fig. 3b and Ref. 9); the density of the glass was 1.88 g cm⁻³."*
- **p.5 (Methods)**: *"The bulk density of the sulfide solid electrolytes was determined from the density of the respective transparent
  glasses prepared by hot pressing because preparing Li₂S–P₂S₅ bulk glass is quite difficult and has not been reported. The density of
  hot press glass was almost the same as that estimated from the density of the crystal. The relative density was calculated by dividing
  the density of the cold-pressed pellet by the density of the hot-pressed pellet."*

### 13-2. 읽는 법
| 질문 | 원문이 주는 답 | 원문에 없는 것 |
|---|---|---|
| 무슨 상인가 | **75Li₂S·25P₂S₅ (= Li₃PS₄ 조성) 유리** — 유성볼밀 10 h 분말을 약 200 ℃ (Tg 근처) 로 열간프레스한 **투명 펠릿** | — |
| 결정과의 관계 | "결정 밀도로 추정한 값과 **거의 같다**" 한 줄 (p.5) | **어느 결정상인지 · 그 값** (β/γ 구분 없음) |
| 어떻게 쟀나 | — | 밀도 측정법 (아르키메데스 · 치수 · 기체 치환 중 무엇인지) |
| 참 bulk 유리 밀도인가 | 아니다 — bulk 유리를 못 만들어 **펠릿**으로 대신 (투명 = 공극 적음) | 남은 공극 몫 |
| "see Fig. 3b and Ref. 9" | **열간프레스 방법**을 가리킨다 — Fig 3b 시료는 **80Li₂S·20P₂S₅** · Ref 9 = Kitaura 외, *J. Mater. Chem.*, 21, 118 (2011) (유리 전해질의 과냉각 액체 상태로 계면 형성) | — (1.88 이라는 **수는 이 논문 p.2 의 것**이다 · Ref 9 의 값이 아니다) |

⇒ **"결정 Li₃PS₄ 1.88 g/cm³" 는 오기다.** 정확한 라벨: *75Li₂S·25P₂S₅ 유리 · 약 200 ℃ 열간프레스 투명 펠릿 · 1.88 g cm⁻³
(Sakuda 외, Sci. Rep., 3, 2261 (2013), p.2)*.
- ⚠ 남은 공극만 따지면 참 유리 밀도 ≥ 1.88 — 이 기준으로 잰 이탈의 절대 크기는 줄어드는 쪽이 아니다 (몫의 크기는 원문에 없다).
- ⚠ 같은 조성이어도 **준비 경로가 다르다** — 실험 = 기계화학 밀링 분말의 열간프레스 / 우리 = UMA 용융–담금질. 비교는 *"같은 조성의 실험 유리"* 까지다.
- ⚠ β/γ 결정 밀도는 이 논문에 없다 — 결정값이 필요하면 결정 구조 원전 PDF 로만 넣는다 (기억값 금지 · 10-19 runlog ⚠ 그대로).

### 13-3. 우리 기록에 미친 것 (li2s 소셀 유리 · 외부 1저자 트랙)
- B (a-Li₃PS₄) 밀도 이탈 기준 = **같은 조성의 실험 유리** → 이탈 숫자는 그대로 (B 중앙 −17.67 % · A −16.73 %), 바뀌는 것은 기준의 이름.
- A (a-Li₄PS₄Cl) 기준 1.91347 = Li₃PS₄ **유리** 1.88 + LiCl **결정** 2.07 의 1:1 부피가법 → 상이 섞인 기준.
- 고친 곳: runlog `✅_밀도_기준_1.88_원문_확인_2026_10_21` · 편지 DA 초안 1.88 문단 · 모델 검증 카드 '나머지' 문장 · `comparison_vs_ours.md` §I 행.

### 13-4. 이 digest 의 오기 정정 (원문 대조로 걸린 것)
| 자리 | 이전 판 | 원문 | 조치 |
|---|---|---|---|
| §4 압밀 · 분모 | "측정 어려워 *유리 결정 추정밀도 ≈ 열간프레스 펠릿 밀도*" | 열간프레스 투명 유리 펠릿 밀도를 bulk 로 · 그 값이 결정 추정값과 거의 같다 (p.5) | 문장 교체 |
| §3 ρ_glass 행 | "투명유리(~200 ℃ 열간프레스, Ref 9)" | 수는 p.2 · Ref 9 는 방법 | 라벨 · 출처 쪽 명시 |
| §4 셀 | "무탄소 양극(80:20)" | 양극 LiCoO₂ : SE 막 ≈ **90/10** (p.5) | 정정 |
| §3 PSD | "수~수십 µm" | "several to ten micrometers" (p.2) | "수 µm–10 µm" |
| §3·§4 E 측정 | "dry Ar" | 초음파 측정은 **plastic bags** 안 (p.5) | 정정 |
| §5 Fig 3 | "360 MPa 냉간프레스 … 200 ℃(b)" | (b) = 200 ℃ 가압 = 열간 (캡션) | 정정 |
| 메타 `methods:` | `dft, elastic` | 계산 없음 (실험 논문) | `elastic` (`dft` 는 머리말 "DFT webapp" 단어에서 백필된 오탐) |
| 메타 날짜 | 접수 · 게재 | Accepted 2013-07-03 (p.1) | 보탬 |

### 13-5. 원문 자체의 오식 (인용할 때 고쳐 읽는다)
- p.3: *"the Young's modulus of 50Li₂S·50P₂S₅ sulfide glass (**18 Pa**)"* → **18 GPa** (범위 18–25 GPa · Fig 5 와 맞춤).
- 참고문헌 15: *"**McSram**, H. J. Pulse Superposition Method for Measuring Ultrasonic Wave Velocities in Solids. J. Acoust. Soc. Am. 33, 12–16 (1961)"*
  → 저자는 **McSkimin** (같은 제목 · 권 · 쪽).

## SI 보강 (12-06 · 원문 SI 대조)
**파일**: `99c9e1f6-41598_2013_BFsrep02261_MOESM1_ESM.pdf` (1저자 12-06 업로드 · 4 쪽 · sha256
`f0211bccc18cf94ac1d6f4b41c1591e53155d43dc42a1edda33e64ba82567533` · 리포에 안 넣음) — PowerPoint 를 인쇄한 PDF (메타 제목
"Supplementary figures" · 2013-06-27). 글 본문 · 표 · 수치 표는 없고 **그림 셋 + 캡션**뿐이다.

### SI 구성
| 쪽 | 무엇 | 크롭 |
|---|---|---|
| p.1 | 표지 — 논문 제목 · 저자 셋 · 소속 (오사카부립대 · 제1저자 현 AIST) · 교신 | — |
| p.2 | **Fig. S1** Raman — 75Li₂S·25P₂S₅ (a) 미가압 유리 분말 · (b) 370 MPa · (c) 480 MPa 가압 펠릿 · 700–200 cm⁻¹ · ⚠ 캡션 인쇄는 "Supplementary Figure **S3**" (오식 — p.4 도 S3 · 쪽 순서와 본문 인용 §6 = Raman S1) | `fig_S1.png` |
| p.3 | **Fig. S2** XRD — 같은 유리 분말 가압 전 · 370 MPa 가압 후 · 2θ 10–80° CuKα | `fig_S2.png` |
| p.4 | **Fig. S3** 용량 유지율 — **반쪽 셀** (a) SE 코팅 LiCoO₂ ‖ In 박 (10 사이클) · (b) SE 코팅 graphite ‖ Li–In 합금 (50 사이클) · SE = 80Li₂S·20P₂S₅ 유리 | `fig_S3.png` |

### 그림에서 읽은 것 (값은 원문 그림에서만 · 판독 방법 표기)
| 그림 | 값 | 어떻게 |
|---|---|---|
| S1 | 세 스펙트럼 주 피크 ≈ **420 cm⁻¹** · 위치 차 < 1 cm⁻¹ · 작은 어깨 ≈ 385 cm⁻¹ · 넓은 띠 ≈ 270 cm⁻¹ 도 셋이 같은 모양 | PDF 벡터 좌표 (주 피크) · 그림 판독 (어깨 · 띠) · 피크 귀속 (PS₄³⁻ 등) 은 **SI 에 없음** |
| S2 | 넓은 halo ≈ 17° · ≈ 30° 둘뿐 · 결정 피크 없음 · 가압 전후 모양 같음 | PDF 벡터 좌표 · 넓어서 ±1° |
| S3 (a) | 유지율 1 사이클 ≈ 100 → 10 사이클 **96.0 %** (10 점 단조 감소) | PDF 벡터 점 중심 (축 눈금 80 · 60 % 로 환산) |
| S3 (b) | 유지율 1 사이클 ≈ 100 → 50 사이클 **95.6 %** | 같은 방법 |
| — | 유지율의 기준 (첫 방전 용량?) · 전류 · 전압창 · 셀 압력 | **SI 에도 없음** |

### 우리 모델에 쓸 값
- **새 수치 앵커 없음.** 밀도-압력 · E · σ · PSD 는 SI 에도 없다 — 우리가 이 논문에서 가져오는 수치는 그대로 본문 셋 (밀도 곡선 ·
  E 18–25 / 24 GPa · σ 0.31 / 0.34 mS/cm) 이다.
- **정성 근거 하나를 SI 가 직접 받친다**: 480 MPa 까지 상온 가압해도 국소 구조 (Raman) 와 비정질 (XRD) 이 그대로 = 치밀화가
  상전이 · 결정화가 아니라 물리적 변형 · 유합이라는 §7-3 논지. 우리 DEM / MPM 이 SE 를 "가압 중 상이 바뀌지 않는 한 재료" 로 두는
  가정과 같은 쪽이다 (⚠ 소재는 75Li₂S·25P₂S₅ 유리 · LPSCl 결정이 아니다 — §12 그대로).
- S3 유지율은 반쪽 셀 · 80Li₂S·20P₂S₅ 유리 · 10 / 50 사이클이라 우리 R_int(N) · 사이클 트랙의 앵커로 쓰지 않는다.

### 고친 자리 (이 보강에서)
1. 머리말 — "SI = Fig S1–S3 PDF 미첨부 · 본문 인용만" → SI 4 쪽 대조 · 이 절로 연결.
2. §3 셀 용량 행 — "(SI Fig S3)" 가 가리키는 것 = **반쪽 셀 둘** (풀셀 아님) · 유지율 값 · 풀셀 사이클 자료는 SI 에도 없음.
3. §6 Raman (SI S1) — 시료 · 압력 370 / 480 MPa · 주 피크 위치 · 캡션 오식 'S3'.
4. §6 XRD (SI S2) — 압력 370 MPa · halo 두 자리 · 결정 피크 없음 · SI 압력 ≠ 본문 360 MPa.
5. §12 한계 — "SI 미첨부" → SI 내용 · 밀도 · E · PSD · porosity 수치는 SI 에도 없음.

크롭 (`litdb/figures/sakuda2013_sulfide_mechanical_property/`): `fig_S1.png` · `fig_S2.png` · `fig_S3.png` — 셋 다 손 크롭 (추출기는
'S3' 를 두 번 잡고 p.3 XRD 를 그래픽 없음으로 버렸다 · figures.json `manual_crop` · Raman 은 `printed_label: S3`).

## 🗨️ Q&A 로그
<!-- "Q&A 작성해줘" 트리거 시 직전 질문/답 누적 -->
