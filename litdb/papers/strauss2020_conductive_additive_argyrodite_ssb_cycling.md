<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `strauss2020_conductive_additive_argyrodite_ssb_cycling`
본 카드(꼴) = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 본문 p.1–6 = 인쇄 1114–1119 (인쇄 쪽 = 1113 + PDF 쪽). SI p.1–4는 보충 PDF의 순서로 표기한다. SI 바닥의 ESI-1 표기는 쪽 식별자로 쓰지 않는다.
값 표지: [인쇄] = 본문·캡션·그림 안 글자, [판독] = 첨부 크롭에서 이웃 눈금 사이를 눈으로 보간한 근삿값(오차는 판독 폭이지 실험 표준편차가 아님), [카드 산술] = 출처 값으로 한 계산, [미확인] = 받은 본문+SI에서 확인되지 않음. [카드 판정]은 저자의 관측과 구별한 이 카드의 해석이다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S8.png. 안 본 크롭 없음. 수치 출처는 본문·SI의 글과 이 13장으로 구분했다. 손 크롭·다시 자른 것 없음(크롭은 실행기 몫). -->

# 같은 1 wt% 도전재라도 LiNbO₃ 코팅 NCM622–Li₆PS₅Cl 펠릿에서 Super C65는 무첨가보다 방전용량과 율특성을 높이고, Ketjenblack은 첫 효율 78%·50회 유지율 73%·가장 큰 계면저항을 보인다 — 탄소의 전도 이득과 전해질 분해를 구별하는 실험이지 압밀 모델은 아니다 — Strauss et al. (RSC Advances, 2020)

> slug `strauss2020_conductive_additive_argyrodite_ssb_cycling` · DOI `10.1039/C9RA10253A` · type `실험 · 냉간 압축 펠릿 전고체전지 · 양극 도전재 대조 · 충방전/EIS/SEM–EDS/XPS/XRD` · PDF `049fa3fd-109._Influence_of_electronically_conductive_additives_on_the_cycling_performance_of_argyrodite-based_all-solid-state_batteries.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Influence of electronically conductive additives on the cycling performance of argyrodite-based all-solid-state batteries
> **저자 · 소속**: Florian Strauss\* (a), Dominik Stepien (a,b), Julia Maibach (b,c), Lukas Pfaffmann (b), Sylvio Indris (b,d), Pascal Hartmann (a,e), Torsten Brezesinski\* (a). a: Battery and Electrochemistry Laboratory, Institute of Nanotechnology, Karlsruhe Institute of Technology (KIT), Hermann-von-Helmholtz-Platz 1, 76344 Eggenstein-Leopoldshafen, Germany; b: Institute for Applied Materials-Energy Storage Systems (IAM-ESS), KIT, 같은 주소; c: Karlsruhe Nano Micro Facility (KNMF), KIT, 같은 주소; d: Helmholtz Institute Ulm (HIU) Electrochemical Energy Storage, Helmholtzstr. 11, 89081 Ulm, Germany; e: BASF SE, Carl-Bosch-Str. 38, 67056 Ludwigshafen, Germany. \*교신: florian.strauss@kit.edu, torsten.brezesinski@kit.edu. *RSC Advances* **10** (2020) 1114–1119 · DOI `10.1039/c9ra10253a` [인쇄 p.1].
> **이웃 카드 (링크만)**: [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md)
> **절대값 전이**: 안 된다 — 같은 계열의 재료여도 여기서 잰 것은 특정 코팅·혼합·가압 이력·전압창을 가진 셀의 용량과 임피던스다. 입자 접촉 하나의 저항, 압력별 기공률, 소성 물성으로 바꿔 쓸 수 없다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**같은 양극에서 같은 질량의 도전재를 바꿨을 때, C65의 이득은 ‘초기부터 더 많이 꺼내 쓰는 용량’에 있고, Ketjenblack(KB)의 손실은 ‘충전한 만큼 돌아오지 않는 전하’에서 이미 시작한다.** 이를 수송망만의 차이로 설명하지 않게 해 주는 것이 이 논문의 가치다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| C65를 넣을 이유가 있는가? | 첫 방전 173 mAh g_NCM⁻¹, 첫 쿨롱 효율(CE) 약 86%. 양극 무첨가는 첫 방전 162–165 범위에 든다. C65와 무첨가 모두 50회 유지율은 약 85%다. C65의 장점은 유지율 자체의 증가와 다르다. | [인쇄] p.3, Fig. 3; p.5 결론 |
| 같은 양의 다른 탄소는? | KB는 첫 방전량만 보면 무첨가와 비슷하나 첫 CE 78%, 50회 유지율 73%. CNF(탄소 나노섬유)는 81%. 50회 후 피팅 계면저항은 C65·무첨가 약 100 Ω, CNF 120 Ω, KB 170 Ω. | [인쇄] p.3–4, Fig. 3, Fig. S6 |
| 어떤 열화 증거가 있는가? | 무첨가에서도 황화물 고체전해질(SE) 분해 신호가 생긴다. 첨가군에는 산소를 포함한 황 종이 나타나며, KB에서는 sulfate와 추가 thiophosphate 성분을 배정했다. 단면에서 층 구조가 대체로 보존된 것과 화학적 열화는 양립한다. | [인쇄] p.4–5, Fig. 4–5, Fig. S5–S7 |
| 기계 계산에서 쓸 숫자는? | SE 선압축, 양극 성형, 사이클 중 유지압을 분리해 기록할 실례다. 압력에 따른 기공·복원·파괴량은 주지 않는다. | [인쇄] p.2 방법; [미확인] 본문·SI |

⛔ **한정어**: 고정 질량 첨가, LiNbO₃ 코팅 소입경 NCM622, Li₆PS₅Cl, LTO 음극, 펠릿 셀의 비교다. **BET 비표면적이 작을수록 항상 좋다는 결과가 아니다.** CNF의 BET는 C65보다 작지만 성적은 낮다. 또한 “무첨가”는 **양극 무첨가**다. 음극에는 모든 셀에서 C65가 들어간다 [인쇄 p.1–3].

## 0-1. ★ 고른 의도 대조

후보 표 N-109: **도전재 · 열화 — “같은 그룹의 도전재 영향 (C65 ↔ 다른 탄소) · §8-2 다음 독서”**. 가리킨 곳: b27 · `schmitt2026_chemomech_stability_dry_cathode_separator_sheets` · L417.

| 의도의 문장 | 판정 | 값 · 측정 조건 · 원문 위치 |
|---|---|---|
| “도전재 영향 (C65 ↔ 다른 탄소)” | **채움** | 양극 NCM622:SE = 7:3 질량비에 도전재 1 wt%를 더해 C65·KB·CNF를 비교했다. 무첨가와 비탄소 대조재 TiC도 있다. BET는 각각 C65 65, KB 1400, CNF 24 m² g⁻¹. 25 °C, 측정 중 55 MPa, Fig. 3은 조건별 독립 셀 두 개 평균 [인쇄 p.1–3]. |
| “열화” | **채움** | 50회 후 방전 상태 OCV에서 EIS, 해체한 펠릿 양극 쪽에서 XPS·단면 SEM/EDS. KB는 C65보다 유지율이 낮고, SE/양극 계면 기여로 배정한 저항이 크며, S 2p의 분해종도 다르다. 진밀도·기공을 기준으로 한 비교는 아니다 [인쇄 p.2–5, Fig. 3–5, Fig. S5–S8]. |
| “같은 그룹 … §8-2 다음 독서” | **채움(다음 독서의 내용)** | Strauss·Brezesinski 등 KIT/BASF 저자·소속은 p.1에서 확인했다. 시트 연구에서 사용한 도전재를 펠릿의 무첨가·다른 도전재와 대조하는 데 적합하다. 두 논문의 저자 중첩이나 시트에서의 효과 크기까지 이 원문으로 확인한 것은 아니다. |
| L417의 2차 인용 | **주어진 서지 일치** | [F]가 옮긴 저자 축약·제목·학술지·권·해·쪽은 p.1과 일치한다. [F]에 별도 2차 인용 수치는 없다. 가리킨 카드 전문과 같은 저자·같은 해 별도 카드 유무는 **정본 확인 못 함 (API)**. |

## 1. 한 줄 요약

C65는 이 셀에서 전해질 분해를 **없애지 않고도** 무첨가보다 유용한 방전용량을 늘렸고, KB는 큰 첫 비가역 용량·낮은 고율 방전량·큰 사이클 후 계면저항을 함께 보였다 [인쇄 p.3–5; Fig. 3, Fig. 5, Fig. S6].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Florian Strauss, Dominik Stepien, Julia Maibach, Lukas Pfaffmann, Sylvio Indris, Pascal Hartmann, Torsten Brezesinski | *RSC Advances* **10** (2020) 1114–1119 | `10.1039/c9ra10253a` | LiNbO₃ 코팅 Li₁₊ₓ(Ni₀.₆Co₀.₂Mn₀.₂)₁₋ₓO₂ / argyrodite Li₆PS₅Cl / Li₄Ti₅O₁₂; C65·KB·CNF·TiC | 고로딩 펠릿 전지 실험, 전기화학과 사후 계면 분석. 입자 역학 계산 없음. |

서지 [인쇄 p.1]: 접수 2019-10-16, 승인 2019-12-17, 출판 2020-01-07. 본문 첫 쪽에 CC-BY 3.0 표시. SI p.1의 저작권 연도 2019는 본 논문의 발행연도가 아니다.

## 3. 핵심 수치

### 3-1. 양극 첨가군별로 분리해서 볼 성능

아래 용량은 **NCM 질량당 방전용량**이다. BET [인쇄 p.1]; 첫 방전·첫 CE·유지율 [인쇄 p.3]; R₃ [인쇄 p.4, Fig. S6은 스펙트럼]. 첫 방전의 범위와 CE의 범위는 본문이 묶어 보고한 대로 두었다.

| 양극 첨가재 | BET (m² g⁻¹) | 첫 방전 (mAh g_NCM⁻¹) | 첫 CE | 50회 유지율 | 50회 후 R₃ |
|---|---:|---:|---:|---:|---:|
| 무첨가 | 해당 없음 | 162–165군 | 85–86%군 | 약 85% | 약 100 Ω |
| Super C65 (Timcal carbon black) | 약 65 | **173** | 약 86% | 약 85% | 약 100 Ω |
| CNF (conical carbon nanofibers) | 약 24 | 162–165군 | 85–86%군 | 81% | 120 Ω |
| KB (Ketjenblack EC-600JD) | 약 1400 | 162–165군 | **78%** | **73%** | **170 Ω** |
| TiC nanopowder | [미확인] | **159** | 85% | 약 85% | 약 100 Ω |

- [인쇄 p.5 결론] C65 셀은 50회 후 C/10에서 약 **1.5 mAh cm⁻²**. TiC는 유지율이 무첨가와 비슷해도 출발 방전량이 작다. 같은 유지율을 같은 최종용량으로 읽지 않는다.
- [카드 산술, p.1, p.4] KB/C65의 BET비는 1400/65 ≈ **21.5**, 사이클 후 R₃비는 170/100 ≈ **1.7**. 전자는 분말 질량당 흡착 표면적의 비, 후자는 같은 규격 셀의 피팅 저항비다. 두 비로 실제 SE–탄소 접촉면적이나 면적당 반응속도를 역산할 수 없다.
- [카드 산술, p.2–3, Fig. 3b] 지름 10 mm의 명목 단면적은 π(0.5 cm)² ≈ **0.785 cm²**. `7:3 plus 1 wt%`를 기본 혼합물 100 질량부에 첨가재 1부로 읽으면 양극 11 mg 중 NCM ≈ 11×0.7/1.01 = **7.62 mg**, NCM 로딩 ≈ **9.7 mg cm⁻²**. Fig. 3b 끝점 약 145 mAh g_NCM⁻¹를 곱하면 약 **1.4 mAh cm⁻²**. 이는 명목 질량·판독 용량으로 확인한 규모이며 저자의 “about 1.5”를 대체하는 실측값이 아니다.

### 3-2. Fig. 3 — 충전량, 율 전환, 효율을 함께 읽기

**Fig. 3a 첫 충방전.** [판독 p.3, 첨부 크롭] 가로 큰 눈금 50 mAh g_NCM⁻¹, 세로 0.5 V, 선 끝·교차 보간 오차 약 ±2–3 mAh g_NCM⁻¹, ±0.03 V. 전압 기준은 Li₄Ti₅O₁₂/Li₇Ti₅O₁₂다.

- 다섯 충전 곡선은 저용량 쪽에서 약 2.1 V로 급히 올라온다. 각 방전 곡선과 충전 곡선이 그림상 모이는 곳은 대략 **80–85 mAh g_NCM⁻¹, 2.2 V**. 같은 SOC에서 충·방전 전압이 같다는 뜻은 아니다. 각 가지의 가로축 원점이 다르다.
- 상한 전압의 충전 끝점: **KB ≈212**, **C65 ≈202**, **무첨가·CNF ≈189–191**(서로 가까움), **TiC ≈187 mAh g_NCM⁻¹**. KB는 충전 끝점이 가장 오른쪽이지만 방전 끝점은 C65보다 왼쪽이다. KB의 낮은 충전 기울기와 낮은 첫 CE를 저자는 초기 SE 부반응의 징후로 해석했다. 분해 전류를 따로 실측한 것은 아니다.
- [카드 산술, p.3, Fig. 3a] TiC의 **159/0.85 ≈187**, C65의 **173/0.86 ≈201 mAh g_NCM⁻¹**. CE와 그림 양쪽에 맞으려면 TiC의 159는 **방전**에 붙여야 한다(§11).

**Fig. 3b 방전용량.** [판독 p.3, Fig. 3b] 가로 눈금 10회, 기호 하나가 한 회; 세로 큰 눈금 50 mAh g_NCM⁻¹, 기호 중심 보간 약 ±2, 겹친 기호 약 ±3. 조건별 두 셀 평균 [인쇄 캡션]. 첫 구간 C/10 → C/5 → 1C → C/10 복귀 순서다.

| 계열 | 첫 C/10 구간 끝(5회 부근) | C/5 끝(10회) | 1C 구간(11–15회) | C/10 복귀 직후 → 50회 (mAh g_NCM⁻¹) |
|---|---:|---:|---:|---:|
| 무첨가 | ≈158 | ≈145 | ≈90–93 | ≈156 → 139 |
| Super C65 | ≈168 | ≈153 | ≈100–102 | ≈164 → 145 |
| CNF | ≈156–158 | ≈140–142 | ≈82–85 | ≈151 → 132 |
| KB | ≈157–159 | ≈135–137 | **≈63–66** | ≈150 → 122 |
| TiC | ≈151–153 | ≈138–140 | ≈83–85 | ≈148–150 → 134 |

[인쇄 p.3] 저자는 KB의 1C 용량이 약 20 mAh g_NCM⁻¹ 낮다고 요약한다. **무엇과 비교하는지**가 중요하다. [카드 산술, Fig. 3b] 구간 말 KB–CNF의 격차는 약 85−66 = **19**, C65–KB의 격차는 약 102−66 = **36 mAh g_NCM⁻¹**다. 저율 복귀 후에도 KB는 다른 군보다 빨리 낮아진다. 따라서 고율에서 일시적으로 못 꺼낸 용량과 장기 손실은 같은 관측량이 아니다.

**Fig. 3c CE.** [판독 p.3, Fig. 3c] 세로축 **97–100%** 확대, 큰 눈금 1%p, 보간 오차 약 ±0.05–0.1%p. 첫 회 CE는 축 밖에 있으므로 §3-1의 본문값을 사용한다.

| 계열 | 처음 보이는 점(약 2회) | 1C 구간 안 낮은 점 → 구간 말 | 50회 부근 |
|---|---:|---:|---:|
| 무첨가 | ≈98.7% | ≈99.3 → 99.9% 이상 | ≈99.7% |
| C65 | ≈98.3% | ≈98.9 → 99.9% | ≈99.8% |
| CNF | ≈98.4% | ≈99.3 → 99.9% 부근 | ≈99.7% |
| KB | **≈97.2%** | **≈97.7 → 99.7%** | ≈99.6% |
| TiC | ≈98.5% | ≈99.2 → 99.9% 부근 | ≈99.8% |

KB는 C/10 복귀 초반에도 약 **98.7%**, CNF는 약 **99.0%**로 다시 낮아졌다가 올라간다 [판독, 같은 축]. 끝에서 CE가 서로 가까운 것은 앞서 잃은 용량이 회복됐다는 뜻이 아니다.

### 3-3. 출발 재료와 단면 — ‘고르게 보임’이 보장하는 범위

- **Fig. 1** [인쇄 p.2, 그림 글자·본문]: Li₆PS₅Cl argyrodite, 공간군 \(F\bar{4}3m\), 정련 격자상수 **9.85049(12) Å**, R_wp = **6.4**, GoF = **1.5**. 본문의 **9.859(2) Å**는 Deiseroth 등의 **550 °C** 합성 비교값이지 이 시편 값이 아니다. 이 시편의 열처리는 **300 °C**. 소량 불순물 중 Li₂S 언급.
- [판독 p.2, Fig. 1] 가로 2θ 큰 눈금 10°, 피크 중심 약 ±0.3°. 저각 피크 **≈15.6, 18.0°**, 강한 세 피크 **≈25.5, 30.0, 31.4°**(가장 높은 것은 ≈30.0°), 고각 쪽 **≈45, 48, 52.5°**에서도 실험점과 계산선이 대체로 겹친다. 별표는 **≈27, 35, 50°** 부근. 잔차선은 주피크 근처에서 요동한다. 별표 각각의 상·함량은 정해 주지 않는다. 세로 강도 수치 눈금 없음. 삽입 SEM(스케일 10 µm [인쇄])의 SE는 형상·크기가 일정하지 않다.
- **Fig. 2a,b / Fig. S3** [인쇄 p.1–3, SI p.2]: NCM622 이차입자 d₅₀ **2.9 µm**, d₉₀ **6.0 µm**, LiNbO₃ 코팅 **1 wt%**. 표면 SEM에서 둥근 이차입자와 그 표면의 일차입자 윤곽이 보인다(스케일 5·1 µm). S3의 Nb 신호가 입자 위치를 따라 분포한다(10 µm). **Nb 존재**를 보인 것이지 코팅의 나노미터 두께·무결점 피복률을 잰 것은 아니다. 산 적정으로 구한 Li₂CO₃ 함량은 **0.3 wt%** [인쇄 p.3].
- **Fig. 2c,d / Fig. S4** [인쇄 p.3, SI p.3]: 초기 양극층 두께 **60–90 µm**. C65 단면과 C 지도(스케일 20 µm); CNF·KB·TiC 단면과 원소지도(25 µm). S4 열은 단면 / Ni,Co,Mn,O / S,P,Cl / C 또는 Ti. 점선 위 양극·아래 분리층에서 원소군의 대비가 다르다. 지도 색 눈금 **0–100 at.%**는 원소 분율이다. 기공분율·도전망 연결률이 아니다.
- **Fig. 4 / Fig. S5** [인쇄 p.4, SI p.3]: 사이클 후 C65 양극/분리층 단면과 원소지도(50 µm); 무첨가·CNF 양극의 고배율 단면(2 µm); 네 첨가군의 국소 단면(5 µm). 전체 층과 성분 분포는 대체로 유지된다는 것이 저자 관찰이다. S5c의 KB 시야에는 가로로 긴 어두운 틈도 보인다. 그 기원·빈도·사이클 전후 증가량은 측정하지 않았다. **“큰 구조 변화가 주원인 같지 않다”와 “어느 입자도 깨지지 않았다”를 구별**한다.

### 3-4. 임피던스 — 순수 SE와 사이클 후 셀은 다른 시편이다

| 출처 | 관측 | 가능한 해석과 한계 |
|---|---|---|
| Fig. S2, SI p.2 / 본문 p.2 | [인쇄] 냉간 압축 순수 SE, **250 MPa에서 1.8 mS cm⁻¹**, 실온. [판독] Z′, −Z″ 양축 큰 눈금 20 Ω, 좌표 오차 약 ±2–4 Ω. 왼쪽 첫 점 ≈(42,7), 바닥 ≈(47,2–3), 우상향 가지 실험점 ≈(68,57)·(74,77), 끝 ≈(82,104) Ω. | 실험점과 fit. 벌크 시편의 이온전도도다. 그림의 저항 한 값만으로 전도도를 재현할 전극 간 거리와 해당 시편 규격 세트는 [미확인]. |
| Fig. S6a, SI p.4 | [판독] 축 큰 눈금 50 Ω, 좌표 오차 약 ±3–5 Ω. 모든 군이 ≈(55–60, 3–6) Ω 부근의 낮은 −Z″를 지난다. Z′≈150 Ω에서 KB는 −Z″≈54–55 Ω로 넓은 봉우리, CNF ≈35 Ω, 무첨가·TiC·C65는 대략 25–30 Ω. KB는 이후 ≈(235,29)로 내려가 다시 오른다. | 같은 Z′에서의 높이나 마지막 실험점의 가로좌표가 R₃인 것은 아니다. Fig. 3과 S6의 계열 기호도 다르므로 각 범례를 따랐다. |
| Fig. S6a 오른쪽 끝 | [판독, 같은 눈금·오차] (Z′,−Z″) Ω: CNF ≈(278,115), KB ≈(274,42), TiC ≈(250,74), 무첨가 ≈(217,55), C65 ≈(205,42). | 끝점 Z′만 줄 세우면 KB보다 CNF가 커 보인다. **피팅한 계면 성분**의 순위는 KB > CNF > 나머지다. |
| Fig. S6b, SI p.4 / 본문 p.4 | [판독, 같은 눈금·오차] KB의 색칠 영역은 Z′로 대략 **0–50**, **50–73**, **73–235 Ω**; 마지막 호 정점 ≈(150,53) Ω. [인쇄 p.4] R₁ = SE bulk, R₂ = SE grain boundary, R₃ = SE/cathode **including SE/additive**. | 대표 피팅은 **KB 셀**이다. S6b의 색 반원은 *“for eye guidance only”*. 숫자는 p.4 피팅 보고값을 우선한다. KB의 170 Ω은 ‘KB–SE 접점 하나’ 또는 ‘막만의 저항’이 아니다. |

### 3-5. XPS — 원래 PS₄³⁻, 사이클 후 새 성분, 그 배정을 분리

**측정 위치**는 펠릿의 양극 쪽이다. 공기 노출을 피했고 C 1s 기준을 공통 적용했다. 아래 결합에너지는 피크가 겹친 **전체 곡선의 꼭대기**와 피팅된 **2p₃/₂ 성분 위치**를 구분한다.

| 코어 준위 | 초기 또는 공통 변화 | 첨가군별 차이 |
|---|---|---|
| S 2p | [인쇄 p.4–5, Fig. 5, Fig. S7] 초기 PS₄³⁻ **161.4–161.5 eV**. 50회 뒤 **163.6 eV** 성분을 –S–S– 결합(예: polysulfides, elemental sulfur)에 배정. | KB에는 **163.2 eV** 성분도 있어 P₂Sₓ (x > 5) 형성을 시사. C65·CNF·TiC에는 **약 167.5 eV** sulfite, KB에서는 그보다 **1.5 eV 높은** sulfate 배정. 무첨가에는 이 SOₓ 신호를 보고하지 않는다. |
| S 2p 낮은 결합에너지 쪽 | [인쇄 p.5] **약 160.6 eV** Li₂S 성분은 무첨가·C65·CNF에서 보인다. 이때 PS₄³⁻ 피크가 초기보다 **0.4–0.5 eV** 높은 쪽으로 이동. | 저자는 절연성 Li₂S에 따른 측정 중 charging 또는 전자적 계면 효과 가능성을 들었다. 초기 SE 분말 XRD에도 미량 Li₂S가 언급된다(p.2). 분말의 불순물 함량과 양극 표면에서 사이클 후 분리한 XPS 성분을 동일한 정량값으로 취급하지 않는다. |
| P 2p | [인쇄 p.5, Fig. 5, Fig. S7] 초기 PS₄³⁻ **131.8 eV**. 사이클 후 높은 결합에너지 쪽으로 넓어지고 **약 133.1 eV** 성분을 P–S–P 결합 종에 배정. | KB에서 고결합에너지 어깨가 특히 잘 보인다. 저자는 POₓ 형성이 억제됐다고 해석했다. 이 연구 안에 같은 조건의 무코팅 NCM 대조군은 없다. |
| Ti 2p | [인쇄 p.5, Fig. S8] TiC군에서 사이클 전후 이동. | TiOₓCᵧ 형성 **가능성**이라는 저자 배정이다. 조성 x,y나 전환율을 피팅한 결과는 없다. |

**스펙트럼 직접 판독**(각각 첨부 크롭):

- **Fig. S1, SI p.2** [인쇄 p.2 방법] C–C/C–H 기준 **285.0 eV**. [판독] 가로 큰 눈금 4 eV, 국소 최대/어깨 판독 약 ±0.2–0.3 eV. 무첨가·C65·TiC의 주봉은 기준선 부근, CNF는 ≈284.9 eV 부근; KB의 넓은 봉우리는 기준선에서 낮은 쪽 **≈284.2 eV**까지 이어진다. 다섯 계열 모두 높은 쪽 **≈288.8–289 eV** 부근에 작은 굴곡이 보인다. 수직 오프셋과 무눈금 강도이므로 높이를 탄소 질량비로 읽지 않는다.
- **Fig. S7a,b, SI p.4** [판독] 가로 4 eV 큰 눈금, 약 ±0.2–0.3 eV. 초기 **C65** 양극의 P 2p 전체 봉우리는 ≈132 eV, 높은 쪽 어깨 ≈133 eV, ≈135–138 eV는 바닥에 가깝다. S 2p는 ≈161.5 eV 주봉의 높은 쪽 ≈162.5–163 eV에 어깨, ≈166–170 eV에서는 거의 바닥이다. 두 패널 모두 **한 화학종의 spin–orbit doublet**으로 설명된다. 초기부터 두 분해종이 있다는 뜻이 아니다.
- **Fig. 5, p.4, S 2p 다섯 행** [판독] 가로 큰 눈금 4 eV, 포락선 극값 약 ±0.3 eV. 무첨가는 ≈163.5와 ≈162 eV 부근 두 봉우리가 뚜렷하고, C65는 ≈162 eV 주봉·≈163 eV 어깨·낮은 에너지 쪽 꼬리, CNF도 비슷한 주봉에 높은 에너지 쪽 SOₓ 봉우리가 더 잘 보인다. KB는 ≈163.5 eV의 넓은 봉우리와 ≈161.5 eV 부근 봉우리, TiC는 ≈163.4와 ≈161.6 eV 부근 두 봉우리를 보인다. **P 2p 다섯 행**은 모두 포락선 주봉 ≈132–132.5 eV와 ≈133–134 eV 쪽 어깨; KB의 어깨가 C65·CNF보다 두드러진다. 양 열 모두 행별 피크 면적·오차·절대 강도 눈금은 없다. 종별 정량 순위를 만들지 않는다.
- **Fig. S8, SI p.4** [판독] 가로 큰 눈금 5 eV, 잡음과 봉우리 폭을 고려한 판독 오차 약 ±0.3 eV. 초기 예리한 봉우리 ≈454.4 eV(점선), 사이클 후 꼭대기 ≈455.0 eV로 높은 결합에너지 쪽 이동·넓어짐. 두 곡선 모두 ≈459–461 eV 부근에 폭넓은 구조, ≈450–453 eV는 주봉 아래로 떨어진다. [카드 판정] 이 이동 방향은 저자 해석과 맞지만 고유 화합물의 단독 증명은 아니다.

## 4. ★ 방법 — 장치·시편·판독 사슬과 네 질문

### 4-1. 시편을 만든 순서

| 순서 | 재료·장치·조건 | 근거 |
|---|---|---|
| 출발 분말 | BASF 소입경 NCM622에 1 wt% LiNbO₃ 코팅. C65 (Timcal), KB EC-600JD (AkzoNobel), conical CNF **100 nm × 20–200 µm** (Sigma Aldrich), TiC **<200 nm** (Sigma Aldrich). 재료를 **300 °C 진공 overnight** 건조, Ar glovebox에서 [O₂], [H₂O] < **0.1 ppm** 보관. | [인쇄 p.1–2 Materials; µm는 p.1 쪽 그림] |
| SE | Li₂S (99.9%), P₂S₅ (99%), LiCl (>99%). Li₂S는 화학량론보다 **10 mol% 적게**, LiCl은 미리 진공 건조. 고에너지 밀링 후 회수 분말을 **300 °C, 5 h 진공** 열처리. | [인쇄 p.2 Materials] |
| 양극 혼합 | NCM622:Li₆PS₅Cl **7:3 질량비**, 해당 군에 도전재 **1 wt%**. Fritsch planetary mill, Ar, **140 rpm, 30 min**, 지름 **10 mm** zirconia ball **10개**. 같은 조건의 양극 무첨가 대조. | [인쇄 p.2 Electrode preparation] |
| 음극 혼합 | 같은 혼합법. Carbon-coated Li₄Ti₅O₁₂ (NEI Corporation):Super C65:Li₆PS₅Cl = **3:1:6 질량비**. | [인쇄 p.2] |
| 성형 | **stainless steel die 두 개 + PEEK sleeve**, 원형 **지름 10 mm**. Li₆PS₅Cl **100 mg**을 먼저 **125 MPa**로, 양극 복합체 **11 mg**을 그 위에 **375 MPa**로 압축, 반대쪽에 음극 복합체 **65 mg**. 음극만의 별도 압력 수치는 명시하지 않는다. | [인쇄 p.2 Cell assembly] |
| 작동 | MACCOR, 충전 전 **OCV 1 h**, **25 °C**, 측정 중 **55 MPa 유지**. **1C = 180 mA g_NCM⁻¹**, **1.35–2.85 V vs. Li₄Ti₅O₁₂/Li₇Ti₅O₁₂**(약 **2.9–4.4 V vs. Li⁺/Li**). 방법의 기준율은 C/10; 실제 율 순서는 Fig. 3b 참조. | [인쇄 p.2–3] |

성형압·작동압·순수 SE 전도도 측정압은 서로 대체할 수 없다. 금형 충전 높이·성형 유지시간·가압 및 감압 속도·분리막 최종 두께·벽마찰은 [미확인]. 롤·롤 간극·벽 쿠폰 마찰시험은 없는 펠릿 공정이다.

### 4-2. 분석 장치와 맞춘 대상

- **XRD** [인쇄 p.2]: 내경 **0.48 mm**, 벽 **0.01 mm** borosilicate capillary, STADI P (STOE), Cu-Kα, curved Ge(111) monochromator, MYTHEN 1K. Moving PSD, 2θ **10–70°**, step **0.012°**, **6 s/step**, TOPAS-Academic V5 Rietveld 정련. 맞춘 대상은 결정 회절 패턴이지 기계 물성이 아니다.
- **EIS** [인쇄 p.2, p.4]: VMP3 (BioLogic), 방전 상태 OCV, **100 mHz–7 MHz**, 진폭 **10 mV**. 방법에는 세 (RQ) 요소 직렬, 결과에는 **(R₁Q₁)(R₂Q₂)(R₃/Q₃)Q₄**로 표기. 뒤의 Q₄까지 포함한 표기를 남긴다. R₃의 차이와 전기화학 결과를 비교했으나 성분별 저항을 독립 전극에서 분리 검증하지 않았다.
- **SEM/EDS** [인쇄 p.2]: MERLIN (Carl Zeiss), **30 kV, 20 nA**. Ar에서 해체하고 C 지도에 불필요한 탄소 신호를 줄이기 위해 **conductive Cu tape**로 고정, 맞춤 홀더로 불활성 이송. 시야는 해체 후이며 작동압 아래의 3D 영상이 아니다.
- **XPS** [인쇄 p.2]: Ar에서 해체한 양극층 일부를 Cu tape로 고정·불활성 이송. Thermo Fisher K-Alpha, monochromatic Al-Kα, spot **400 µm**, **180°** hemispherical energy analyzer, pass energy **50 eV**. Thermo Avantage, Voigt profile(s), smart background, C 1s **285.0 eV** 기준. 관찰은 양극 쪽 표면이고 각 개별 SE/첨가재 접점을 선택 측정한 것이 아니다.
- **기계 계산**: DEM/MPM/FEM, 입자 접촉 법칙, 시간적분·격자·입자수·계산비용·기계 물성 맞춤 모두 해당 없음. 회절·임피던스·스펙트럼 피팅을 입자 모델 검증으로 세지 않는다.

### 4-3. 이 묶음의 네 질문 — 문장이 있는 것과 없는 것

| 질문 | 답과 원문 근거 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말했나? | **없음.** 실험 목적은 “The purpose of this study is to examine the possibility of further increasing the cycling performance of pelletized SSB cells by addition of an electronically conductive additive (1 wt%) to the cathode composite layer.” (p.1). DEM을 쓰거나 그 신뢰 범위를 논한 문장은 없다. |
| (ii) 입자 소성·대변형을 넣기 어려운 이유·우회·비용은? | **없음.** “SSB cells made of (high-loading) pellet stacks, with Li₆PS₅Cl and Li₄Ti₅O₁₂ serving as the separator and anode, respectively, were prepared by cold pressing.” (p.3). 실제로 눌렀다는 방법 설명이며, 소성 계산이나 우회 접촉법이 아니다. |
| (iii) 2D/3D 및 전이는? | **실물 3D 원형 펠릿, 관찰은 표면·단면.** “For the preparation of circular pellets of 10 mm diameter, Li₆PS₅Cl (100 mg) was compressed first at a pressure of 125 MPa.” (p.2). 2D 계산·3D 재구성·2D→3D 전이 주장은 없다. |
| (iv) 탈압 거동은? | **측정하지 않았다.** “Note that a pressure of 55 MPa was maintained during the measurements.” (p.2). “To this end, the cells after 50 cycles were disassembled, followed by transfer to the microscope without exposure to laboratory air.” (p.3). 눌러 작동시킨 셀과 해체 후 시야는 있지만 같은 위치의 탈압 전후 길이·기공·하중 이력은 없다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2, SE XRD 실험·정련·잔차·반사 위치, 불순물 별표, 분말 SEM | 결정상 확인과 실제 분말의 비균일 형상을 구분 |
| Fig. 2 · `fig_2.png` | p.3, 코팅 NCM622 표면 (a,b), 초기 C65 양극 단면/C 지도 (c,d) | 코팅 입자와 초기 분산의 기준 영상 |
| Fig. 3 · `fig_3.png` | p.3, 초기 충방전 (a), 율별 방전용량 (b), 확대 CE (c) | 첫 CE·고율·복귀·장기 유지율을 다른 지표로 기록 |
| Fig. 4 · `fig_4.png` | p.4, 사이클 후 C65 층·원소지도 (a–d), 무첨가·CNF 고배율 단면 (e,f) | 사후 층 보존과 국소 입자 관찰의 구별 |
| Fig. 5 · `fig_5.png` | p.4, 다섯 양극의 사이클 후 S 2p/P 2p 스펙트럼·피팅 | 계면 분해종 배정; 접촉면적 측정 아님 |
| Fig. S1 · `fig_S1.png` | SI p.2, 초기 양극별 C 1s, 기준선 | 결합에너지 보정과 KB 선형 차이 확인 |
| Fig. S2 · `fig_S2.png` | SI p.2, 순수 SE 실온 Nyquist 점·fit | SE 전도도와 셀 R₃ 구분 |
| Fig. S3 · `fig_S3.png` | SI p.2, 코팅 입자 SEM/Nb 지도 | Nb 존재의 근거; 피복률로 환산 금지 |
| Fig. S4 · `fig_S4.png` | SI p.3, 초기 CNF (a–d), KB (e–h), TiC (i–l) 단면·원소지도 | 조립 직후 양극·분리층의 원소 대비 |
| Fig. S5 · `fig_S5.png` | SI p.3, 사이클 후 C65·CNF·KB·TiC 국소 단면 | 균열 무발생을 선언하지 않을 근거 |
| Fig. S6 · `fig_S6.png` | SI p.4, 다섯 셀 EIS (a), KB 대표 fit·저항 기여 도식 (b) | R_bulk, R_GB, R₃ 구분; 색 반원은 안내용 |
| Fig. S7 · `fig_S7.png` | SI p.4, 초기 C65의 P 2p (a), S 2p (b) | 초기 PS₄³⁻ doublet을 Fig. 5와 대조 |
| Fig. S8 · `fig_S8.png` | SI p.4, TiC 양극 Ti 2p 전후 | Ti가 불변인 대조재라는 가정 점검 |

## 6. Post-processing ★

1. **비교 분모를 먼저 고정한다.** Fig. 3a,b의 g은 양극 복합체 g이 아니라 g_NCM이다. CE는 같은 회차 방전/충전이고 유지율은 회차 사이 방전용량의 비다. [카드 산술 p.3, Fig. 3] C65 끝점/처음 ≈145/173 ≈ **84%**, KB ≈122/165 ≈ **74%**로 인쇄된 약 85%, 73%와 판독 폭에서 가깝다. 각 셀 자료·분산은 없다. 두 셀 평균의 비를 각 셀의 비의 평균과 같다고 가정하지 않는다.
2. **압력 태그를 시편에 붙인다.** 순수 SE 전도도 / 분리층 선압축 / 양극 성형 / 셀 작동 / 해체 후 표면 분석을 따로 적는다(§3-4, §4). 해체 후 단면 두께와 조립 질량만으로 가압 중 유효 밀도나 기공을 만들지 않는다.
3. **EIS와 XPS를 독립된 관측으로 나란히 둔다.** EIS는 방전 상태 셀 전체의 주파수 응답을 분해한 모델값, XPS는 양극 쪽의 표면 결합 상태다. 두 자료와 CE·용량 순위가 함께 변하는 데까지가 증거다. SOₓ, P₂Sₓ, Li₂S 각각에 Ω을 배분하거나 R₃를 전자전도도·접점저항으로 역산할 근거는 없다 [인쇄 p.2, p.4–5].
4. **영상과 분광의 기준을 보존한다.** 초기 Fig. 2/S4 ↔ 사이클 후 Fig. 4/S5는 같은 입자를 추적한 영상쌍이 아니다. XPS는 Fig. S1로 에너지 기준, S7로 초기 doublet, Fig. 5로 사이클 후 새 성분을 확인한다. 면적 분율·3D 피복·파괴 개수 통계는 보고하지 않았다.
5. **대표성 표기.** Fig. 3만 독립 셀 둘의 평균이라고 명시했다 [인쇄 p.3 캡션]. S6b는 KB의 피팅 예, S7은 C65 초기 예다. 대표 SEM 시야가 평균 또는 극단인지, 동일 셀을 모든 사후 분석에 썼는지는 [미확인].

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 논문 쪽 비교 항목 | 값 · 위치 · 조건 |
|---|---|
| 성형 조건 | NCM622:Li₆PS₅Cl 7:3 질량비 + 도전재 1 wt%; 분리층 선압축 125 MPa, 양극 375 MPa, 작동 유지 55 MPa [인쇄 p.2]. 압력 스윕 없음. |
| 순수 SE 수송 | Li₆PS₅Cl 냉간 압축 펠릿, 250 MPa, 실온, 1.8 mS cm⁻¹ [인쇄 p.2, Fig. S2]. 기공률·진밀도 없음. |
| 복합 구조 | 초기 양극 60–90 µm [인쇄 p.3]; 초기·사이클 후 단면 SEM/EDS. 접촉망·기공의 3D 수치 없음. |
| 열화 후 수송 비교 | 방전 OCV의 R₃: 무첨가/C65/TiC 약 100, CNF 120, KB 170 Ω [인쇄 p.2, p.4, Fig. S6]. SE/양극 계면 기여의 셀 피팅값. |
| 기계적 손상 | 50회 후 구조 대체로 보존 [인쇄 p.4, Fig. 4, Fig. S5]. AM 하중 몫·파괴율·SE 소성 형상·탈압량 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**랩 기준과의 관계**: 우리 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g cm⁻³**는 고정 랩 기준([B]); 이 논문은 두 양을 보고하지 않아 나란히 놓을 문헌값이 없다. 우리 DEM의 **18배 연화, E_eff 1.35 GPa, Heckel P_y 138 MPa**, MPM의 **E 1.53 GPa, σ_y 0.30 GPa, ν 0.49**도 우리 설정([B])이지 Strauss의 수치가 아니다. 연화 영률은 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 한데 담은 유효값이다. 이 논문의 성형압이나 작동압과 영률·항복압을 등치하지 않는다.

| 계획의 자리 | 이 논문이 주는 것 | 못 주는 것 · 비교 한계 |
|---|---|---|
| 단계 0 · 결과 전 대조 항목 | 기공을 보고할 때 **어느 시편을 언제, 누른 채인지 해체 후인지**를 먼저 선언할 이유. 같은 논문 안에서도 순수 SE 전도도, 셀 작동, 단면 촬영의 상태가 다르다 [p.2–4]. | 기공 연산자·진밀도·분할 문턱은 없다. |
| 단계 4 | 순수 3D SE 펠릿 수송의 조건부 외부값은 있다(§7). | 압력별 기공도 항복세기 맞춤점도 아니다. |
| 단계 5 | 실제 3D AM+SE를 누른 조성·압력·층 두께·출발 AM 입도·첨가재 종류를 비교 조건으로 둘 수 있다 [p.1–3]. | 압력 한 조건의 제조법이다. 힘 사슬·재밍·입자별 하중 자료가 없다. |
| 단계 7 · 후보 D0의 접촉망 수송 해석 | 양극 무첨가 ↔ C65 ↔ KB를 대조군으로 고르면 **기하학적 연결**과 **사이클 후 계면 열화**를 한 효과로 오인할 위험을 검사할 수 있다 [Fig. 3, Fig. 5, Fig. S6]. | DEM 접촉망 자체를 푼 논문이 아니다. R₃는 네트워크 저항의 직접 정답도 국소 접촉 법칙도 아니다. |
| 조건 R7 | 사이클 후 AM·층의 단면을 남기는 **정성 확인**의 예 [Fig. 4e,f, Fig. S5]. | AM 파괴 발생률·파괴응력·성형 직후 대비 증가량을 검증할 수 없다. |
| 흐름 밖: 도전재·열화 / §8-2 | 같은 질량의 탄소라도 초기 CE와 사후 계면 화학을 별도 기록한다. C65보다 BET가 낮은 CNF와 훨씬 높은 KB를 함께 두어 BET 한 변수 가설을 점검한다. | 섬유 형상, 비표면적, 전기전도성, 실제 접촉면적을 독립적으로 바꾼 설계가 아니다. |
| **직접 근거 없음**: 단계 1·2·3·6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R6 | 없음 | 메모리·접촉 알고리즘·단위 시험·하중 분담·미끄럼/분리·입자 경계 기억·탈압·단일 파라미터 맞춤·SE 소성변형 측정 없음. |

**분업 판정**: DEM 쪽의 접촉망 수송·퍼콜레이션에는 **해석용 외부 실험**만 있고, 충전(Furnas dip)·힘 사슬·파괴 계산은 없다. MPM 쪽의 입자 소성 형상·부피 보존 공극 채움·변형률/응력장도 없다. 공통 관측량인 기공·Heckel도 없다. 두 모델은 각각 실험에만 맞춘다. 결과가 일치하면 교차검증, 다르면 각 모델 한계의 정량이며 이 논문의 Ω이나 용량으로 서로를 맞추지 않는다.

## 9. 적용 인사이트

- **도전재 실험의 최소 대조를 무첨가–C65–KB로 잡는다.** 첫 방전만 재면 KB와 무첨가가 비슷해 보인다. 첫 충전량·CE, 고율 방전, 저율 복귀 후 유지율을 함께 기록하면 가역적으로 접근 가능한 용량과 비가역 전하를 구별할 수 있다 [p.3, Fig. 3].
- **전도망 계산의 출력과 전기화학 검증의 열을 분리한다.** 계산 열에는 연결률·경로·접촉면적, 실험 열에는 측정 시점과 회로 정의를 붙인 R₃, 별도 열에는 S/P 분해종을 둔다. KB의 높은 R₃를 접촉 부족으로만 설명하는 오류를 피한다 [p.4–5, Fig. 5, Fig. S6].
- **비표면적 가설에는 형태가 다른 반례를 남긴다.** KB–C65만 보면 BET 설명이 그럴듯하다. CNF까지 보면 BET 최솟값이 최적 성능은 아니다. 질량분율을 맞춘 것과 전도재 부피·반응 가능 면적·분산 형태를 맞춘 것을 구별한다 [p.1, p.3–4].
- **가압 시험 기록에 시편·상태 열을 둔다.** 순수 SE/복합 양극/완성 셀과 성형압/작동 유지압/해체 뒤 중 무엇인지 모르면 같은 MPa·Ω 단위라도 물리적으로 비교할 수 없다 [p.2, Fig. S2, Fig. S6].

## 10. 인용 가능 문장

아래 영어는 원문 문장 또는 문장 안의 직접 인용 구절이다. 특히 *presumably*, *does not seem*, *suggesting*, *appears*를 지우면 저자의 주장이 달라진다.

| 성격 | 원문 | 위치 |
|---|---|---|
| 배경 | “Electronically conductive additives in the positive electrode may have a positive or negative impact on cyclability.” | p.1 초록 |
| 수송 요건 | “In general, cathode composites for SSBs must offer sufficient percolation pathways for effective electronic and lithium ion transport.” | p.1 서론 |
| 저자의 연결 주장 | “Differences in capacity fading can be linked directly to differences in interfacial degradation, as revealed by electrochemical impedance spectroscopy and X-ray photoelectron spectroscopy.” | p.1 서론 |
| 작동 전 휴지 | “Prior to charge, the cells were kept at an open-circuit voltage (OCV) for 1 h.” | p.2 방법 |
| 작동압 | “Note that a pressure of 55 MPa was maintained during the measurements.” | p.2 방법 |
| 초기 분말 | “particles of various shapes and non-uniform size” | p.2 Results, Fig. 1 |
| 코팅 확인 | “EDS mapping confirmed the presence of niobium” | p.2, Fig. S3 |
| 반복수 | “All data are averaged from two independent cells.” | p.3 Fig. 3 캡션 |
| KB 첫 비가역성에 대한 **해석** | “hints at more pronounced side reactions during the course of the first cycle, presumably because of SE decomposition.” | p.3 Results |
| KB 율특성에 대한 **해석** | “most probably because of accelerated degradation at the interface between SE and KB” | p.3 Results |
| 사후 영상 관측 | “the separator and cathode microstructures were preserved quite well and the different electrode constituents were still uniformly distributed.” | p.4 Results |
| 파괴에 대한 **한정된 판단** | “Hence, chemomechanical degradation (i.e., particle fracture, crack formation etc.) does not seem to be the primary factor causing the capacity fading.” | p.4 Results |
| R₃ 정의 | “the interfacial SE/cathode (including SE/additive) resistance.” | p.4 Results |
| KB·CNF의 R₃ | “The cells with CNF showed slightly higher interfacial resistance of 120 Ω and for KB, it even increased to 170 Ω.” | p.4 Results |
| 측정면 | “The data were acquired from the cathode side of the pellet stacks.” | p.4 Fig. 5 캡션 |
| 산소화 분해종 **가설** | “the addition of electronically conductive additives either triggers or enhances the formation of oxygenated decomposition products” | p.5 Results |
| 경로 한계 | “Nevertheless, the distinct mechanisms leading to Li₂S and SOₓ formation are yet to be resolved.” | p.5 Results |
| Ti 배정 강도 | “which appears to be indicative of TiOₓCᵧ formation” | p.5 Results |
| 코팅에 대한 저자 해석 | “Notably, POₓ formation was prevented from occurring.” | p.5 Results |
| 개별 종의 효과에 대한 한계 | “However, defining the effect of individual degradation mechanisms and products on impedance buildup, for example, is very challenging and needs further study.” | p.5 Results |
| 실용 관측 | “Such cells were still capable of delivering areal capacities of about 1.5 mA h cm⁻² at a C/10 rate after 50 cycles.” | p.5 Conclusions, C65 |
| 첨가 없는 경우까지의 결론 | “decomposition of the solid electrolyte occurs during cell operation, irrespective of whether or not an additive is being used” | p.5 Conclusions |
| 미해결점 | “However, several open questions remain regarding the degradation pathways, the effect of the additive composition or the main functions of the protective coating layer, to name a few, and warrant further examination.” | p.5 Conclusions |
| 회로 그림 읽기 | “The semicircles shown in (b) are for eye guidance only” | SI p.4 Fig. S6 캡션 |

## 11. 주의/한계

1. **원문 내부 불일치 — TiC 초기 용량 문구.** p.3은 “The lowest initial charge and discharge capacities (159 mA h g_NCM⁻¹) were found for the cells using TiC additive, corresponding to a coulombic efficiency of 85%.”라고 쓴다. 괄호값을 충전과 방전 양쪽에 붙이면 [카드 산술] 159/159 = **100%**로 같은 문장의 85%와 맞지 않는다. Fig. 3a의 TiC는 충전 ≈187, 방전 159로 [카드 산술] 159/187 ≈ **85%**다. 충전 159를 별도 데이터로 등록하지 않는다.
2. **원문 내부 기술 범위 차이 — 율 이력.** p.2 방법은 “at a C/10 rate”라고 쓰지만 Fig. 3b에는 **C/10 → C/5 → 1C → C/10**이 인쇄돼 있고 p.3도 고율 시험을 설명한다. 전체 50회를 일정 C/10으로 처리하면 안 된다. Fig. 3c는 첫 CE가 보이지 않는 확대축이다.
3. **회로·범례의 범위.** p.2의 세 (RQ) 요소는 p.4 상세식에서 끝 Q₄까지 적힌다. SI p.4의 R_SE/CAM 그림 글자와 p.4 본문의 **SE/cathode (including SE/additive)**를 함께 읽는다. Fig. 3과 Fig. S6a에서 같은 첨가재의 기호 모양이 다르다. 이는 군이 바뀌었다는 증거가 아니다.
4. **관측과 인과의 거리.** 분해 신호·R₃·CE가 함께 변했다. BET 표면적 자체가 모든 차이를 일으켰는지, 특정 분해종이 저항의 얼마를 차지하는지는 입증하지 않았다. 코팅의 POₓ 억제는 저자의 해석이며, 코팅이 SE 분해 전부를 막았다는 결론과는 반대다.
5. **정량 역학으로 확대 금지.** 해체 후 몇 시야에서 층이 보존됐다는 관찰은 가압 중 형상장, 탈압률, 균열 밀도, 파괴가 전혀 없다는 증거가 아니다. Fig. S5c의 국소 틈 하나를 KB 열화의 주원인이라고 할 수도 없다.
6. **반복과 전이.** Fig. 3은 두 셀 평균이나 개별값·오차막대·유의성 검정은 없다. 첨가재의 투입량은 한 수준, 작동 온도·유지압도 고정이다. 이 펠릿의 순위를 건식 시트, 다른 코팅, 다른 압력·사이클 이력에 그대로 옮기지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

원문 목록에는 다음 항목의 제목·DOI가 없다. 기재된 저자·저널·권·쪽·연도만 옮겼다(서지 일부만; p.6은 제공된 글 층 기준).

- **[10]** F. Strauss, T. Bartsch, L. de Biasi, A.-Y. Kim, J. Janek, P. Hartmann and T. Brezesinski, *ACS Energy Lett.*, 2018, **3**, 992–996. — p.1이 NCM 이차입도와 복합 양극 수송을 연결할 때 인용. 탄소 종류 효과와 입도 효과를 분리할 다음 독서.
- **[25]** W. Zhang, T. Leichtweiß, S. P. Culver, R. Koerver, D. Das, D. A. Weber, W. G. Zeier and J. Janek, *ACS Appl. Mater. Interfaces*, 2017, **9**, 35888–35896. — p.4–5가 SE 분해·SOₓ와 도전재의 관계에 인용. 탄소 유무와 산소화 종의 대조 조건 확인용.
- **[26]** F. Walther, R. Koerver, T. Fuchs, S. Ohno, J. Sann, M. Rohnke, W. G. Zeier and J. Janek, *Chem. Mater.*, 2019, **31**, 3745–3755. — p.4–5의 계면 열화 및 무코팅 산화물 CAM에서의 POₓ 논거. 코팅 해석의 외부 비교 원문.
- **[27]** J. Auvergniot, A. Cassel, J.-B. Ledeuil, V. Viallet, V. Seznec and R. Dedryvère, *Chem. Mater.*, 2017, **29**, 3883–3890. — p.4–5가 P₂Sₓ·황 산소종·P–S–P 배정에 인용. 스펙트럼의 화학종 배정 근거 확인용.

## 13. [미확인] 목록

- 순수 SE·복합 양극의 진밀도, 압력별 기공률, 같은 펠릿의 가압 중·탈압 후 밀도쌍, 되돌아온 두께 또는 부피.
- SE 항복·경도·크리프·영률, AM 하중 몫·파괴율, 접촉망·배위수·3D 접촉면적·피복률.
- 금형 충전 높이·성형 유지시간·가감압 속도·벽마찰, 음극만의 별도 성형압, 최종 분리층 두께, 순수 SE 전도도용 펠릿의 전체 치수.
- SE 고에너지 합성 밀링의 회전수·시간, SE 입도 분포의 정량값, 코팅 두께, 각 첨가재의 **실제 SE 접촉면적**, TiC BET와 복합 양극 자체의 전자전도도.
- EIS의 군별 초기 R₃ 및 증가분, 전 회로 요소의 수치·피팅 불확도. XPS의 성분별 절대량·피크 면적 오차·개별 종의 저항 기여.
- 셀별 원자료·반복 분산, SEM 시야 선정 기준·동일 위치 전후 추적·기공/균열 분할 기준. 해당 자료가 없어 ‘유의한 차이’, ‘무파괴’를 판정하지 않는다.

## 🔗 관련 카드

- [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md) — [F] b27 L417에서 가리킨 §8-2 다음 독서. 시트의 결과와 이 펠릿의 측정값은 분리한다. 제공된 2차 서지와 원문 간 차이 없음. [F]의 기존 점검은 DOI 검색 0건·쪽수 검색은 해당 인용뿐이라는 기록이며, 신규 카드나 같은 저자·동년 별도 카드의 존재 여부는 **정본 확인 못 함 (API)**.
- 정본 papers/에 이 논문 중복 카드 없음(파일 목록 · DOI `10.1039/c9ra10253a` · 쪽 1114 · ‘Strauss’ 검색 — 인용 카드 schmitt2026 L417 · walther2020 (15) 만) [메인 세션 대조 2026-11-30]
- [`strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation`](strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation.md) — 이 논문 ref 10: 복합 양극의 전자 · 이온 퍼콜레이션 경로 요건(refs 8–10 · p.1)과 같은 BASF 소입경 NCM622 의 출처(refs 10 · 17 · p.1) — 같은 그룹의 CAM 입경 · 비활성 NCM622 전자 퍼콜레이션 [메인 세션 연결 2026-11-30]
- [`bielefeld2019_microstructural_modeling_composite_cathode`](bielefeld2019_microstructural_modeling_composite_cathode.md) — 이 논문 ref 9: 같은 퍼콜레이션 경로 요건의 근거(refs 8–10 · p.1) — 3D 복합 양극 미세구조 모델 [메인 세션 연결 2026-11-30]
- [`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`](deiseroth2008_li6ps5x_argyrodite_high_li_mobility.md) — 이 논문 ref 21: 550 °C 합성 Li₆PS₅Cl 격자상수 9.859(2) Å 비교값(p.2) — 이 시편 정련값 9.85049(12) Å 의 짝 [메인 세션 연결 2026-11-30]
- [`janek2016_solid_future_battery_development`](janek2016_solid_future_battery_development.md) — 이 논문 ref 1: 전고체전지가 Li 이온 전지를 대신할 후보라는 서론 근거(p.1) [메인 세션 연결 2026-11-30]
- [`kato2016_high_power_assb_lsipscl_superionic`](kato2016_high_power_assb_lsipscl_superionic.md) — 이 논문 ref 12: 상온 고전도 · 낮은 입계 저항의 thiophosphate SE(refs 11–12 · p.1) [메인 세션 연결 2026-11-30]
- [`walther2020_carbon_additive_decomposition_thiophosphate_cathode`](walther2020_carbon_additive_decomposition_thiophosphate_cathode.md) — 이 논문을 (15)로 인용(그 카드 §12 (15)) — 같은 해 thiophosphate 복합 양극에서 탄소 첨가재가 SE 분해를 키우는지 본 짝 [메인 세션 연결 2026-11-30]

<!-- 끝 보고
slug: strauss2020_conductive_additive_argyrodite_ssb_cycling · 카드 약 270줄 · 크롭 첨부로 본 13 / 안 본 0
INDEX_DEM 절 제안: §8-2 흐름 밖 — 복합 양극 도전재·계면 열화(실험)
원문과 달랐던 서지: 없음. 첫 쪽의 7인 저자 확인; DOI 대소문자만 다름.
핵심: C65 첫 방전 173 mAh g_NCM⁻¹; KB 첫 CE 78%; 사이클 후 R₃ C65 약 100 ↔ KB 170 Ω.
카드 문제: 알려진 이웃 서지 오류 없음. 원문 TiC 159의 충·방전 문구, 방법의 C/10 약기와 Fig. 3b 율 이력 구분.
남은 [미확인]: 압력별 기공·되돌아옴, 실제 SE–첨가재 접촉면적, 분해종별 저항.
못 한 것: 정본·중복·동년 카드 재검색, 참고문헌 p.6 쪽 그림 재대조, 파일/크롭/INDEX/비교 문서 쓰기·커밋·push.
comparison_vs_ours_DEM: 성형압/작동 유지압/사후 분석을 분리하고 R₃는 기하 접촉저항과 구분.
남의 카드에 넣을 줄: [Strauss et al. 2020](strauss2020_conductive_additive_argyrodite_ssb_cycling.md) — C65·KB·CNF·TiC·무첨가 펠릿의 율특성/계면 열화 대조.
의도 대조: 채움 (코팅 NCM622–Li₆PS₅Cl 펠릿에 한정)
-->
