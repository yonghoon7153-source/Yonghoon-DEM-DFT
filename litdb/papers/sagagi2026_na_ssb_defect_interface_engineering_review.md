<!-- digest 2026-12-06 · Claude API (litdb-curator 절차) · 단일 호출 · 공유 파일 (INDEX · comparison · properties · talk) 과 git 은 메인 세션이 맡는다.
     그림 크롭 17 장 (본문 그림 10 + 본문 표 7) · 모두 실행기 도구 (tools/litdb/extract_figures.py) 로 잘랐다 · 손 크롭 없음 · SI 없음 (inbox 의 ':Zone.Identifier' 는 내려받기 표지 파일이고 부속 자료가 아니다).
     첨부로 본 그림 6 장: fig_1 (p.328) · fig_2 (p.330) · fig_3 (p.332) · fig_4 (p.335) · fig_5 (p.337) · fig_6 (p.337).
     크롭을 보지 않은 그림 4 장 (크기 상한 6 MB 로 첨부 제외): fig_7 (p.339) · fig_8 (p.341) · fig_9 (p.343) · fig_10 (p.346) — 본문 PDF 의 쪽 그림 (document 블록) 과 캡션 · 본문 서술로 읽었다. 이 넷의 서술에는 '쪽 그림으로 봄 (크롭 아님)' 을 붙인다.
     표 7 장 (tab_1–tab_7) 은 크롭을 보지 않고 PDF 글 층으로 읽었다. 글 층에서 줄바꿈 하이픈이 빠진 곳 (assembled-cell · Electrochemical-mechanical · Multi-objective · machine-learning · configuration-dependent · ion-conducting · temperature-dependent) 은 쪽 그림으로 확인해 하이픈을 살려 인용했다.
     정량 그림 0 장 — 그림 10 장이 모두 개념도 (축 · 눈금 없음) 라서 [판독] 수치가 없다. 본문 · 표에도 소환할 물성 수치가 없다 (§3).
     참고문헌 번호 · 권 · 쪽 · 연도는 PDF p.23–32 (인쇄 347–356) 쪽 그림과 대조했다 — 글 층과 다른 곳은 없었다.
     쪽 표기: PDF p.n = 인쇄 p.(324+n) · PDF 1–32 = 인쇄 325–356. 이 digest 의 'p.' 는 인쇄 쪽이다 (절 지도 §2 에 PDF 쪽을 같이 적었다). -->

# Defect and Interface Engineering for Enhanced Ion Transport and Stability in Solid State Sodium Batteries — Sagagi et al. (*Indian Journal of Multidisciplinary Research and Studies* **2026**, 2(4), 325–356)

> slug `sagagi2026_na_ssb_defect_interface_engineering_review` · DOI `10.70558/IJMRS.2026.v2.i4.301269` · type `review (원문 자기 규정 = 'critical narrative review' · 자체 계산 0 · 자체 측정 0 · 정량 값 0)` · PDF `litdb/inbox/batch_20261206/4. Defect and Interface Engineering for Enhanced Ion Transport and Stability in Solid State Sodium Batteries.pdf` (32 pp = 인쇄 325–356 · SI 없음) · digested `2026-12-06` · status ✅
> elements: Na, O, S, P, Cl, Zr, Si
> methods: —  (해당 없음 — 서술형 리뷰라 직접 쓴 기법이 0 이다 · 본문이 개념으로만 다룬 기법: DFT · NEB · MD · MLIP · EIS · PFG-NMR · XPS/XAS · Raman · phase-field/FEM — 태그로 달지 않는다)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-06 · 메인 세션 대조 2026-12-06 — 로컬 PDF 글 숫자 (인쇄 표지 줄) 15/15 · 뜻 (해석) 대조는 안 했다 (기계 숫자 대조 + 그림 크롭 표본만)

> **저자** (p.325 머리 · 원문 표기 그대로): Mukhtar Bashir Sagagi (1\*) · Hamza Mustapha Umar (2, 3) · Huzaifa Ali Saleh (3) · Abba Nura (1) · Abdul'aziz Muhammad Usman (1) · Kabiru Auwal Saleh (1) · Ibrahim ibrahim Sadiq (1) — 1 = Department of Chemistry, Mewar University, Chittorgarh, India · 2 = Department of Physics Northwest University, Kano, Nigeria (Maitama Sule University, Kano, Nigeria) · 3 = Department of Physics, Mewar University Chittorgarh, India.
> 교신: 표지 (\*) 는 Sagagi 에 붙었다 · 'Corresponding Author Email: [메일 생략]' (p.325 상자). 원문은 이 메일이 어느 저자의 것인지 적지 않는다 — §14 ⑥.
> 발행: 'Published: 24 November 2026' · ISSN 3108-1681 · Volume 2, Issue 4, October–December 2026 · CC BY 4.0 (p.325). 접수 · 수정 · 수락 날짜와 심사 (peer review) 표기는 원문에 **없다**. 발행처 이름도 'IJMRS · www.ijmrs.com' (쪽 바닥글) 밖에 적혀 있지 않다.
> 선언 (p.346–347): 외부 자금 없음 ('This research received no external funding.') · 이해충돌 없음 · 자료 'Not applicable' (새 자료 없음) · 윤리 'Not applicable'.
> 기여 (p.347 · 원문 그대로): Huzaifa Ali Saleh = Conceptualization, methodology, literature search, data curation and original drafting · Hamza Mustapha Umar = Supervision, validation, reviewing and editing · Abba Nura = Investigation, resources, reviewing and editing · Mukhtar Bashir Sagagi = Supervision, formal analysis, reviewing and editing · Abdulaziz Usman = Resources, validation and reviewing and editing · Kabiru Auwal Saleh = formal analysis, validation · Ibrahim Ibrahim Sadiq = conceptualization, methodology.
> **Jeff Sakamoto 는 저자가 아니다.** 'J. Sakamoto' 는 참고문헌 [30] (M. Kimura, K.-T. Tseng, J. Wolfenstine, and J. Sakamoto · NASICON 열간 가압 · *Solid State Ionics* 411, 116561, 2024) 에만 나온다 — 원문이 이름을 줄여 적어서 동일인인지는 원문만으로 정할 수 없다. [68] 의 'T. Sakamoto' 는 머리글자가 다르다. → INDEX 🏷 배지 대상 아님.
> 혼동 주의: 참고문헌 [7] 'D. Zuo et al., *Energy Environ. Sci.* 19, 3401–3445, 2026' 은 litdb 의 깊이 기준 카드 `zuo2022_chlorination_cathode_interface` 와 **다른 논문**이다.
> 🎤 관련 발표: 확인 못 함 (talks 인입 대기열 grep 은 메인 세션 몫).

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

읽는 목적 ([F]): *Na 고체전지 결함 · 계면 공학의 설계 원리 중 Li 황화물 (LPSCl 계열 도핑 · 코팅 · 계면층) 로 옮길 수 있는 것 — 수송 · 안정성 개선 주장마다 근거가 계산인지 실험인지 · 인용한 원 논문이 무엇인지 · 수치는 원 출처와 조건을 붙여서만.*

먼저 결론부터 적는다. **이 리뷰 본문에는 소환할 물성 수치가 0 개다** (전도도 · Ea · CCD · ASR · 계면층 두께 · 전위창 어느 것도 숫자가 없다). Li 아지로다이트 (Li₆PS₅Cl) 는 한 번도 나오지 않는다. 따라서 이 논문에서 가져올 수 있는 것은 ① 일반 설계 원리, ② 보고 체크리스트 (Table 7), ③ 원 논문으로 거슬러 올라갈 참고문헌 번호 세 가지뿐이다.

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **Q1. 결함 공학 (도핑 · 빈자리) — LPSCl 도핑으로 옮길 원리** | (i) **생성 ≠ 활용**: 빈자리가 결합체 (complex) 에 붙잡히면 움직이지 않는다 — 'provided the vacancies are not trapped in stable defect complexes' (p.327 §3.3) · 'Defect creation differs from defect utilization' (p.331 §5.2). (ii) **형성 에너지와 이동 장벽은 역할이 다르다**: 'Formation energy governs defect generation, whereas the migration barrier governs participation in long-range transport' (p.327). (iii) **도핑 효과는 흔히 비단조다**: 낮은 농도에서는 쓸모 있는 빈자리를 만들고, 높은 농도에서는 그 빈자리를 붙잡거나 무질서 · 2차상을 만든다 (p.337 §8.1 · [22], [31]). (iv) 전도도 최대점은 '구조 · 화학 증거' 로 받쳐야 한다 (p.337). (v) Table 3 (빈자리 · 이가 치환 · 반자리 무질서 · 결정립계 · 기공의 수송 효과 ↔ 파손 효과) · Table 5 (Bulk doping ↔ 'Defect association or secondary phases'). **구체적 도펀트 원소 · 농도 · 전도도는 본문에 없다** — 도펀트 이름은 참고문헌 제목에만 나온다: Ca [22] · Mg²⁺ [31] · Sb [73] · Tb³⁺ [74] · Zn²⁺/F⁻ [75] · W + B [92] · Nb⁵⁺/Ti⁴⁺/Y³⁺/Zn²⁺ [93]. 이 중 황화물 도핑은 0 편이다 (제목 기준 · [92] 는 제목에 계열이 없다). LPSCl · Li 아지로다이트: **원문에 없음**. | 정성 · 수치 0 → 값은 모두 [미확인] · p.327 · p.331 · p.337 · Table 3 (p.333) · Table 5 (p.338) · Fig. 7a (p.339 · 쪽 그림으로 봄) |
| **Q2. 코팅 · 인공 계면층 (양극 쪽) — 옮길 원리** | 코팅 종류만 나열한다: 'oxides, phosphates, halides, sulfides, polymers and composites' — 조건은 'must be stable over the relevant potential range and sufficiently Na⁺-conductive not to dominate resistance' (p.338 §8.3). 할라이드 계열의 장점을 'Promising oxidative/cathode compatibility' 로 적는다 (Table 2, p.331). CEI 를 좌우하는 인자는 'composition, surface chemistry, particle size, residual species and voltage' (p.333 §6.2 · [6]). 대가는 'Added ionic resistance' (Table 5). 계면 5 조건: 'conduct Na⁺, block electrons, resist decomposition, tolerate strain and maintain contact' — 'No single strategy achieves all five' (p.334 §6.7). 코팅 두께 · 이온 전도도 · 전위창 값 · 코팅 물질 이름은 **본문에 없다** (코팅 이름은 [22] 'graphite coating' · [77] 'Na₃Zr₂Si₂PO₁₂ nano-coating layer on O3-type cathodes' 제목에만). | 정성 · 수치 0 · [미확인] · p.333 · p.334 · p.338 · Table 2 · Table 5 |
| **Q3. 금속 음극 쪽 계면층 (Na\|황화물 ↔ Li\|LPSCl)** | 핵심 문장은 한 줄이다: 'For sulfide electrolytes, a NaCl-rich interphase has been shown to improve stability against sodium metal [20].' (p.334 §6.3) · 'NaCl-rich reaction-derived interphases can stabilize sulfide electrolytes against sodium metal, showing that controlled reactivity can create protective transport layers [20]. [23]' (p.338 §8.3). 원 논문 [20] 의 조성은 **참고문헌 제목에만** 있다: Na₂.₈₅Sb₀.₉₅W₀.₀₅S₃.₉Cl₀.₁ (p.349). [21]: 'interfacial reactions can be redirected into functional interphases that homogenize ion flux and improve high-current sodium cycling' (p.334). 좋은 계면은 'becomes self-limiting early in cycling' (p.336 §7.1). 보호 계면 3 조건: 'conduct Na⁺, block electrons and remain mechanically and chemically compatible during cycling' (p.334). NaCl 층의 두께 · 비율 · 저항 · CCD · 전류 · 온도는 **본문에 없다**. Li\|LPSCl 로 옮기는 것은 **원문 밖 우리 추론**이다 (Cl 함유 황화물이 알칼리 할로겐화물 계면 산물을 낸다는 같은 계열이라는 점 · §7). | 정성 · 수치 0 · 조성은 [인쇄 · p.349 ref [20] 제목] · 나머지 [미확인] |
| **Q4. 결정립계 · 기공 · 전류 집중 · 기계 (DEM 축)** | 결정립계는 'resistive barriers, fast pathways or sites of secondary-phase accumulation' (p.327–328 §3.4 · [3], [12]) · 'high-resistance barriers or, less commonly, preferential pathways' (p.332 §5.4 · [4], [12]). 기공은 'interrupts ionic pathways, reduces effective cross-section and amplifies local current' → 상대 밀도는 구조 변수 (p.332 §5.5 · **인용 없음**). 결함 → 전류 집중 → Na 침투 (p.332 §5.6 · **인용 없음**). 'true contact area can be far smaller than geometric area' (p.333 §6.1). 탄성률 · 파괴인성 · 열팽창 · 전기화학 변형 차이가 응력을 만든다 (p.336 §7.2 · [6], [7]). 'Preventing sodium penetration requires more than a harder electrolyte' (p.345 §11.3). 기공률 · 밀도 · 압력 · 탄성률 값은 **없다**. | 정성 · 수치 0 · [미확인] · Fig. 4 (p.335) · Fig. 5c,d (p.337) · Table 3 · Table 4 |
| **Q5. 주장마다 근거가 계산인가 실험인가 · 인용한 원 논문은 무엇인가** | 원문은 주장별로 근거의 종류를 **밝히지 않는다**. 있는 것은 §2.3 의 일반 가중 원칙뿐이다 ('atomistic calculations identify plausible mechanisms … full cells give the strongest test of practical relevance', p.326–327). 아래는 참고문헌 **제목**으로 우리가 나눈 것이다 (원 논문은 보지 않았다). **실험 원 연구로 보이는 인용**: [20] NaCl 계면 · [21] 반응성 → 안정 · [22] Ca 도핑 NASICON + 흑연 코팅 · [23] 제자리 생성 계면 · [24] 결정립계와 덴드라이트 · [25] 형광 단층 촬영 덴드라이트 영상 · [30] 열간 가압 결정립계 저항 · [31] Mg²⁺ 첨가 · [32] Ga 로 만든 결정립계 유리상 · [33] 비정질 NASICON 자기 재구성. **계산 원 연구**: [26] MLIP 양극 \| 고체전해질 점착 — 본문이 계산 결과를 구체적으로 옮긴 **유일한 곳**이다 (p.340 §9.1). [62] · [63] (제일원리 계면 안정성 · 반응) · [87] (NaSICON MD) 은 인용 덩어리 안에만 들어 있고 문장과 짝지어져 있지 않다. **핵심 일반론 대부분**은 리뷰 인용 [3]–[19] 이다 ([12] 만 원 연구로 보인다). 주장별 대조는 §6 표. | 근거 분류 = 제목 판정 (원 논문 안 봄) · p.326–327 §2.3 · §5 · §6 |
| **Q6. 수치 — 원 출처 · 조건과 함께 (소환값)** | **본문에 소환할 수치 0.** 크기를 나타내는 표현은 하나뿐이다: Na₃PS₄ 계 · Na₁₁Sn₂PS₁₂ 계 일부가 'millisiemens-per-centimeter conductivity at room temperature' 에 이른다 (p.329 §4.3 · [8], [18], [52], [53], [89], [90]) — 화합물별 값 · 정확한 온도 · 밀도 · 측정 배치가 없다. 그 밖의 숫자 표현은 요구 수준 'hundreds or thousands of cycles' (p.345 §11.2) 뿐이다. 참고문헌 **제목**에 든 숫자 (initial coulombic efficiency 95 % [89] · '4 V room-temperature' [64] · '3 V-class cathodes' [86]) 는 리뷰 본문이 쓰지 않은 숫자이고, 조건을 알 수 없어 소환값으로도 쓰지 않는다. | 'ms cm⁻¹' = [인쇄 · p.329] (자릿수 표현 · 값 아님) · 나머지 [미확인] |
| **Q7. 계산 방법론에 대해 리뷰가 요구하는 것 (우리 DFT · MLIP-MD 의 정직성 점검)** | 'Density functional theory separates formation from migration energetics, nudged elastic band calculations identify hopping pathways, and molecular dynamics probes collective diffusion at finite temperature' (p.331 §5.3) · MD 는 'self-diffusion coefficients from mean-square displacement' (p.340 §9.2) — **같은 MD 를 '집단' 과 '자기' 확산으로 번갈아 부른다** (§14 ⑤). 한계: 'DFT interfaces are small, defect-poor and periodic; MD is limited by timescale and potential accuracy' (p.340 §9.5). 'Computed descriptors are valuable only when linked to experiments' (p.340 §9.4). 보고 요구: 'simulation cells, computational settings' (p.340). Table 6 (DFT · MD · phase-field/FEM 의 정보 · 한계). 범함수 · 기저 · k-점 · 무질서 처리 같은 설정 값은 **원문에 없다** (자체 계산 0). | 정성 · p.331 · p.340 · Table 1 (p.329) · Table 6 (p.341–342) · Fig. 8 (p.341 · 쪽 그림으로 봄) |
| **Q8. 비교 · 보고 기준 (문헌과 우리 값을 맞댈 때 쓸 체크리스트)** | Table 7 (p.343–344) 6 항목: Bulk ionic conductivity · Transport activation energy · Interfacial resistance/ASR · CCD · Stable sodium-metal cycling · Full-cell performance — 항목마다 최소 정량 필드 · 시험 맥락 · 이유. Fig. 9 (p.343 · 쪽 그림으로 봄) 4 층 (Material · Interface · Cell · Reporting). §10.2 (수송 측정 최소 보고) · §10.3 (CCD 최소 보고 + 누적 안정 전하). **계산 결과 행은 Table 7 에 없다** (§9.5 가 계산 설정 보고를 요구하면서도 표에는 넣지 않았다) — 우리가 덧붙일 행 (§12 ③). | 정성 · Table 7 · Fig. 9 · p.342–343 |

---

## 1. 한 줄 요약

Na 고체전지에서 **'벌크 전도도가 높다 ≠ 셀이 안정하다'** 는 간극을 결정 구조 · 점결함 · 결정립계 · 고체 \| 고체 계면 · 기계의 결합으로 설명하는 **서술형 리뷰**다. 새 자료 · 계산 · 정량 값이 0 이고, 그림 10 장은 모두 개념도, 표 7 장은 정성 틀이다. 쓸모 있는 것은 보고 체크리스트 (Table 7) 와 몇 가지 일반 원리 ('결함 생성 ≠ 활용' · '도핑은 비단조' · '계면 5 조건 · 하나의 전략으로 다 못 한다' · '임피던스는 처음 값보다 변화가 정보다' · 'CCD 는 고유 상수가 아니다') 다. Li 황화물로 옮기는 일은 원문이 다루지 않으므로 **우리 추론으로만** 할 수 있다. 근거로 인용하려면 원 논문 ([20] · [21] · [24] · [25] · [26] 등) 으로 거슬러 올라가야 한다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| M. B. Sagagi\* · H. M. Umar · H. A. Saleh · A. Nura · A. M. Usman · K. A. Saleh · I. I. Sadiq (7 명 [카드 산술 · p.325 저자 줄]) | *Indian Journal of Multidisciplinary Research and Studies* 2(4), 325–356 · 발행 2026-11-24 | 10.70558/IJMRS.2026.v2.i4.301269 | 특정 조성 연구 없음 — 예시로 Na₃Zr₂Si₂PO₁₂ · Na₃PS₄ · Na₃InCl₆ · β/β″-alumina (Fig. 2) · Na₁₁Sn₂PS₁₂ (p.329) · NaCl 계면층 (p.334) | 서술형 리뷰 ('critical narrative review', p.326) |

**동기** (p.325–326): Na 는 풍부하고 기존 공정을 옮겨 쓸 수 있어 이동 · 정치형 저장 후보로 평가된다 [1], [2]. 고체전해질은 누액 · 가연성을 줄이고 Na 금속 음극을 가능하게 하지만, Na⁺ 를 잘 나르고 분해에 버티며 전극 접촉을 유지해야 한다 [5], [6]. 'Many studies report high bulk conductivity without equivalent full-cell gains, because grain boundaries, porosity, microcracks, reaction layers, space-charge regions and contact loss add resistance not captured by bulk values.' (p.326) Na⁺ 는 Li⁺ 보다 커서 'interconnected sites and sufficiently open bottlenecks' 를 요구한다 (p.326).

**질문 · 접근** (p.326): 'This review therefore adopts a descriptor-centred approach' — 네 가지를 한다고 쓴다. ① 결정 구조 · 결함 화학 · 미세구조를 Na⁺ 수송과 잇는다. ② 계면 화학을 기계적 열화 · 전류 집중 · Na 침투와 잇는다. ③ 전략을 'by the mechanism they modify (defect population, grain-boundary chemistry, interphase composition, contact mechanics or ion-transfer kinetics) rather than by coating or dopant name' 으로 평가한다. ④ 'minimum descriptor set' 로 계산 · 분석을 재현 가능한 전기화학 측정에 잇는다.

**절 지도** (인쇄 쪽 · PDF 쪽):

| 절 | 인쇄 p. | PDF p. | 그림 · 표 |
|---|---|---|---|
| Abstract · 1 Introduction | 325–326 | 1–2 | — |
| 2 Review Methodology (2.1–2.3) | 326–327 | 2–3 | — |
| 3 Fundamental Physics and Performance Descriptors (3.1–3.6) | 327–328 | 3–4 | Fig. 1 (p.328) · Table 1 (p.328–329) |
| 4 Solid Electrolyte Families and Na⁺ Transport (4.1–4.5) | 329–330 | 5–6 | Fig. 2 (p.330) · Table 2 (p.331) |
| 5 Defect Chemistry, Grain Boundaries and Microstructure (5.1–5.6) | 331–332 | 7–8 | Fig. 3 (p.332) · Table 3 (p.333) |
| 6 Electrode–Solid Electrolyte Interfaces (6.1–6.7) | 333–334 | 9–10 | Fig. 4 (p.335) · Table 4 (p.335) |
| 7 Coupled Failure Mechanisms (7.1–7.5) | 335–336 | 11–12 | Fig. 5 · Fig. 6 (p.337) |
| 8 Interface and Defect Engineering Strategies (8.1–8.6) | 337–338 | 13–14 | Table 5 (p.338–339) · Fig. 7 (p.339) |
| 9 Computation and Advanced Characterization (9.1–9.5) | 339–340 | 15–16 | Fig. 8 (p.341) · Table 6 (p.341–342) |
| 10 Standardized Comparison and Descriptor Framework (10.1–10.5) | 342–343 | 18–19 | Fig. 9 (p.343) · Table 7 (p.343–344) |
| 11 Critical Challenges and Future Research Directions (11.1–11.6) | 344–345 | 20–21 | Fig. 10 (p.346) |
| 12 Conclusions · Declarations | 346–347 | 22–23 | — |
| References [1]–[100] | 347–356 | 23–32 | — |

---

## 3. 핵심 수치 총정리 ★

### 3a. 원문에 인쇄된 숫자 · 식 · 크기 표현 — 전부

| 무엇 | 원문 | 값 표지 · 위치 | 비고 |
|---|---|---|---|
| 이온 전도도 식 | 'σ = nqμ' (n = 이동 운반자 농도 · q = 기본 전하 · μ = 이동도) | [인쇄 · p.327 §3.1 · 식 번호 없음 · [11], [12]] | 교과서 식 |
| 온도 의존 | 'σT = A exp(−Ea/kBT)' — 'disordered or glassy electrolytes may deviate' · 'Ea is an apparent activation energy' | [인쇄 · p.327 §3.1 · [12], [13]] | σT 꼴 Arrhenius (D 꼴과 다름 · §7) |
| 황화물 전도도 자릿수 | 'some reaching millisiemens-per-centimeter conductivity at room temperature' (Na₃PS₄ 계 · Na₁₁Sn₂PS₁₂ 계) | [인쇄 · p.329 §4.3 · [8], [18], [52], [53], [89], [90]] | 화합물별 값 · 온도 · 밀도 없음 → 소환값으로 쓰지 않는다 |
| 수명 요구 | 'Interfaces must remain stable for hundreds or thousands of cycles.' | [인쇄 · p.345 §11.2] | 요구 수준 (측정 아님) |
| 방법 지침 | 'PRISMA 2020 guidance informed transparency principles' | [인쇄 · p.326 · [28], [29]] | 체계적 검토 흐름 · 선별 건수 없음 |
| 그림 · 표 · 참고문헌 수 | Figure 1–10 · Table 1–7 · 참고문헌 [1]–[100] | [인쇄 · 캡션 번호 · p.356 마지막 번호 [100]] | — |
| 쪽 범위 | 325–356 | [인쇄 · 바닥글] → 32 쪽 [카드 산술 · 356 − 325 + 1 = 32] | PDF 32 쪽과 일치 |

**전도도 · Ea · D · CCD · ASR · 전위창 · 탄성률 · 계면층 두께 · 압력 · 온도 — 어느 것도 숫자로 적혀 있지 않다** [미확인 = 받은 원문 전체에 없음].

### 3b. 정성 표 7 장 (PDF 글 층으로 읽음 · 원문 영어 그대로)

**Table 1. Key descriptors used in solid-state sodium batteries** (p.328–329)

| Descriptor | What it measures | Primary method | Main limitation |
|---|---|---|---|
| Ionic conductivity, σ | Macroscopic Na⁺ transport | Impedance spectroscopy / DC | Temperature, density and microstructure dependent |
| Diffusion coefficient, D | Na⁺ self-diffusion | PFG-NMR / molecular dynamics | Not identical to collective conductivity |
| Activation energy, Eₐ | Temperature sensitivity | Arrhenius or related fit | Model dependent |
| Interfacial resistance, ASR | Electrode/electrolyte transport barrier | EIS | Pressure, area and conditioning dependent |
| Critical current density | Threshold before unstable deposition/failure | Symmetric-cell testing | Protocol and geometry dependent |
| Areal capacity | Charge delivered per area | Galvanostatic cycling | Strongly affected by loading and architecture |

**Table 2. Solid-electrolyte family comparison framework** (p.331)

| Family | Representative class | Primary strength | Key limitation |
|---|---|---|---|
| Oxides | NASICON; β/β″-alumina | Chemical and thermal robustness | Grain-boundary and contact resistance |
| Sulfides | Thiophosphate and related phases | High conductivity; compliant contact | Chemical/moisture sensitivity |
| Halides | Na-halide solid electrolytes | Promising oxidative/cathode compatibility | Transport, moisture tolerance, maturity |
| Polymers | PEO-type and related electrolytes | Flexibility and processability | Lower room-temperature conductivity |
| Hybrids | Ceramic–polymer composites | Combined transport/mechanical properties | Complex phase connectivity |

**Table 3. Defect and microstructure analysis framework** (p.333)

| Feature | Transport effect | Potential failure effect | Useful evidence |
|---|---|---|---|
| Na⁺ vacancy | Can increase available hopping sites | May modify local chemical stability | NMR + DFT/MD + composition |
| Aliovalent substitution | Changes carrier concentration and migration landscape | Defect association or secondary phases | XRD/XPS + DFT |
| Antisite disorder | May open or block pathways | Local transport heterogeneity | STEM/EELS + computation |
| Grain boundary | Can be resistive or fast | Current focusing / segregation | EIS + microscopy |
| Pore/crack | Reduces effective transport area | Stress concentration and Na penetration | CT/SEM/TEM |

**Table 4. Interface failure and diagnostic framework** (p.335)

| Process | Mechanism | Observable signature | Diagnostic |
|---|---|---|---|
| Interphase growth | Electrolyte decomposition | Increasing ASR | XPS/XAS + EIS |
| Space-charge polarization | Na⁺ depletion/enrichment | Interfacial resistance | EIS + modeling |
| Contact loss | Void formation / delamination | Rising polarization | X-ray/CT + microscopy |
| Current focusing | Non-uniform Na⁺ flux | Localized deposition | Operando imaging/tomography |
| Cracking | Electrochemical-mechanical stress | Loss of continuity | Operando imaging + cross-sectional microscopy |

**Table 5. Engineering strategies and principal trade-offs** (p.338–339)

| Strategy | Primary target | Expected benefit | Potential trade-off |
|---|---|---|---|
| Bulk doping | Defect population / migration barrier | Higher Na⁺ transport | Defect association or secondary phases |
| Grain-boundary engineering | Boundary chemistry | Lower boundary resistance | Processing complexity |
| Surface coating | Interfacial reaction | Higher chemical stability | Added ionic resistance |
| Artificial interphase | SEI/CEI behavior | More uniform Na⁺ flux | Growth/thickness penalty |
| Buffer/graded layer | Chemical/mechanical mismatch | Lower local stress | More complex fabrication |
| Composite architecture | 3D transport topology | Better phase connectivity | Lower active-material fraction |
| Mechanical reinforcement | Crack/void evolution | Improved contact stability | Possible stiffness/processing penalties |

**Table 6. Computation and characterization toolkit** (p.341–342)

| Method | Scale | Main information | Main limitation |
|---|---|---|---|
| DFT | Atomic | Defect energies; migration barriers; interface energetics | Small/idealized models |
| Molecular dynamics | Atomic–nanoscale | Collective Na⁺ diffusion and dynamic pathways | Timescale/potential accuracy |
| Phase-field / FEM | Micro–cell | Stress and current distributions | Parameterization |
| XRD / synchrotron | Bulk–nanoscale | Phase and structural evolution | Limited local chemical sensitivity |
| XPS / XAS | Surface/local | Chemical state and coordination | Depth and measurement constraints |
| NMR | Atomic–microscopic | Na⁺ dynamics and local environment | Instrumentation/interpretation |
| SEM/TEM/STEM | Nano–micro | Defects, morphology and interfaces | Sampling/sample preparation |
| Operando methods | Real time | Dynamic interface evolution | Experimental complexity |

**Table 7. Minimum reporting checklist for quantitative comparison of solid-state sodium-battery studies** (p.343–344)

| Evidence item | Minimum quantitative fields | Required test/configuration context | Why it matters |
|---|---|---|---|
| Bulk ionic conductivity | Composition and crystal phase; conductivity σ; temperature; sample thickness and area; density/relative density; bulk and grain-boundary contributions where resolvable | Blocking/electrode configuration; impedance-frequency range; equivalent-circuit/data-analysis method | Prevents direct comparison of conductivity values measured under materially different conditions |
| Transport activation energy | Activation energy Eₐ; temperature interval; fitting equation; conductivity–temperature data | Arrhenius or appropriate non-Arrhenius model | Makes temperature-dependent transport comparisons reproducible |
| Interfacial resistance / ASR | Interfacial resistance or area-specific resistance; electrode loading; temperature; measured area | Stack pressure; interface-conditioning history; cell configuration | Separates intrinsic electrolyte transport from contact- and interface-controlled losses |
| Critical current density (CCD) | CCD value; electrolyte thickness and density; sodium thickness; temperature | Surface condition; stack pressure; current-step protocol; capacity or duration per step; failure criterion | Avoids treating CCD as an intrinsic electrolyte constant |
| Stable sodium-metal cycling | Current density; areal capacity per half-cycle; cycles/time; cumulative transferred charge; failure criterion | Symmetric-cell geometry; pressure; temperature; electrolyte thickness | Distinguishes sustained stability from a short-lived peak-current result |
| Full-cell performance | Areal capacity; active-material loading; current density; cycle count; electrolyte thickness | Cathode composition/electrolyte fraction; stack pressure; temperature; cycling protocol | Shows whether an interface or electrolyte advantage transfers to realistic cell operation |

### 3c. 참고문헌 제목에만 있는 숫자 · 조성 (리뷰 본문은 쓰지 않음 · 소환값 아님)

| 참고문헌 | 제목 속 숫자 · 조성 | 표지 | 쓰임 |
|---|---|---|---|
| [20] Feng et al., *Chem. Sci.* 17, 6773–6781, 2026 | Na₂.₈₅Sb₀.₉₅W₀.₀₅S₃.₉Cl₀.₁ (NaCl interphase) | [인쇄 · p.349 ref 제목] | Q3 의 원 논문 — 거슬러 올라갈 1 순위 |
| [89] Wan et al., *ACS Appl. Mater. Interfaces* 10, 12300–12304, 2018 | 'ultrahigh initial coulombic efficiency of 95%' (FeS₂/Na · nanoscaled Na₃PS₄) | [인쇄 · p.355 ref 제목] | 조건 미상 — 쓰지 않음 |
| [64] Asakura et al., *Energy Environ. Sci.* 13, 5048–5058, 2020 | '4 V room-temperature' (hydroborate 고체전해질 · 부동태 양극 계면) | [인쇄 · p.353 ref 제목] | 쓰지 않음 |
| [86] Remhof et al., *ACS Appl. Mater. Interfaces* 13, 55319–55328, 2021 | '3 V-class cathodes' (hydroborate) | [인쇄 · p.355 ref 제목] | 쓰지 않음 |
| [50] De la Torre Gamarra et al., *J. Power Sources* 383, 157–163, 2018 | Na₃Si₂Y₀.₁₆Zr₁.₈₄PO₁₂-ionic liquid hybrid | [인쇄 · p.351 ref 제목] | 쓰지 않음 |

### 3d. 참고문헌 구성 [카드 산술 · p.347–356 의 100 편 연도를 셈]

| 연도 | 편수 | 연도 | 편수 |
|---|---|---|---|
| 2026 | 22 | 2020 | 6 |
| 2025 | 13 | 2019 | 4 |
| 2024 | 16 | 2018 | 7 |
| 2023 | 9 | 2017 | 2 |
| 2022 | 8 | 2016 | 2 |
| 2021 | 10 | 1981 | 1 ([51] Dell & Moseley · β-alumina) |

합계 100 · 2025–2026 = 35 편 [카드 산술 · 22 + 13]. 본문 §1–§7 의 일반론이 기대는 [3]–[19] 는 [12] (NASICON 과잉 Na 확산 · *ACS Appl. Mater. Interfaces* 8, 27814–27824, 2016) 를 빼면 **제목 · 쪽수로 보아 리뷰 · 특집 성격**이다 (제목 판정 · 원 논문 안 봄).

---

## 4. 방법 — 이 리뷰가 어떻게 만들어졌나 ★

### 4a. 검색 (§2.1, p.326)
'searched iteratively using terms covering solid electrolytes, sodium-ion transport, NASICON, sulfide and halide electrolytes, grain boundaries, electrode–electrolyte interfaces, sodium-metal deposition, interphases, critical current density, operando characterization and atomistic modelling.'
- 데이터베이스 (Scopus · Web of Science 등): **원문에 없음** [미확인]
- 검색 기간 · 날짜: **원문에 없음** [미확인]
- 검색 건수 · 선별 건수: **원문에 없음** — 'no formal systematic-review flow or screening count is claimed because this is a critical narrative review [28], [29].' (p.326)

### 4b. 선정 (§2.2, p.326)
'Peer-reviewed primary studies and recent specialist reviews were prioritized when they reported enough information to interpret transport, interface behavior or failure, or provided testable mechanisms. Lithium-only studies were used only for general methodology when transferability to sodium was explicit.'
→ Li 연구는 '방법 일반론' 에만 썼다고 한다. 실제 참고문헌 100 편의 제목에서 Li 전용 연구로 보이는 것은 PRISMA 2 편 ([28], [29] · 의학 지침) 을 빼면 찾지 못했다 (제목 판정). 즉 **Li → Na, Na → Li 이전 논의는 본문에 없다.**

### 4c. 근거 가중 (§2.3, p.326–327)
'Evidence was weighted by measurement strength: atomistic calculations identify plausible mechanisms, ex situ characterization establishes structural or chemical states, operando measurements show temporal evolution, symmetric cells isolate interface processes, and full cells give the strongest test of practical relevance. Reported temperature, pressure, thickness, density, loading and cycling protocol were retained wherever available.'
→ 절 제목은 'Evidence weighting and **quantitative comparison**' 이지만 본문 어디에도 정량 비교표 · 조건 값이 없다 (§14 ⑦).

### 4d. 재료 · 조성 · 공정 · 측정 조건
**해당 없음 (자체 실험 · 계산 0).** 재료 (제조사 · 등급 · 입자 크기) · 조성 (wt% · 부피 %) · 공정 (압력 · 온도 · 시간 · 두께 · 면적) · 측정 조건 모두 [미확인 — 원문에 없음]. 인용한 원 연구의 조건도 옮겨 적지 않았다.

### 4e. 그림의 출처
그림 10 장 모두 출처 · 'adapted from' · 'reproduced with permission' 표기가 **없다**. 어떻게 만들었는지 (자체 작도 여부) 도 적혀 있지 않다 [미확인]. Fig. 4 의 'Porosity / cracks' 칸은 전자현미경 사진처럼 보이지만 축척 막대 · 출처가 없다 (§5.6 · §10).

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

> 리뷰라서 '결과' 는 저자들의 서술 · 틀이다. 각 절에서 **주장 → 인용 → 근거 성격** 순으로 적는다. 근거 성격은 참고문헌 제목으로 판정했다 (원 논문 안 봄).

### 5.1 Introduction (p.325–326)
- 문제 설정: 'Many studies report high bulk conductivity without equivalent full-cell gains' (p.326) — 원인 목록: grain boundaries · porosity · microcracks · reaction layers · space-charge regions · contact loss. 'Recent reviews have therefore shifted attention to transport across the complete electrode–electrolyte architecture [3], [4], [5], [6].' (리뷰 인용)
- Na⁺ 특유: 'the larger Na⁺ ion changes the structural requirements for fast transport relative to Li⁺, demanding interconnected sites and sufficiently open bottlenecks.' (p.326 · 인용 없음 · 일반론)
- 결함 농도의 양면성: 'vacancies or aliovalent substitutions may open pathways, whereas excessive disorder, secondary phases or segregation can obstruct transport or destabilize interfaces. The task is to control defect type, distribution and energetics, not simply to maximize defect number [3], [18].' (p.326 · 리뷰 인용)
- Fig. 1 을 '구조 · 결함 · 미세구조 · 계면이 이어진 층' 의 그림으로 소개한다 (p.325).

### 5.2 Review Methodology (p.326–327) — §4 참고.

### 5.3 Fundamental Physics and Performance Descriptors (§3 · p.327–329 · `Fig. 1` · `Table 1`)
- **§3.1 수송**: 열 활성화 도약 · 이동 장벽 → σ = nqμ [11], [12]. 'conductivity rises with carrier number, mobility, or both.' 뒤에 [34]–[40] 이 덧붙어 있다 (7 편 모두 Na 고체전지 총론 리뷰 — 문장과 직접 관계 없음 · §10 ②). Arrhenius 꼴 σT = A exp(−Ea/kBT) [12], [13]. **'A low Ea alone is not a quality measure, since few mobile carriers can still give modest conductivity.'** (p.327 · 인용 없음)
- **§3.2 구조와 경로**: 서술자 = 'site connectivity, bottleneck size, coordination number, lattice polarizability and site-energy differences' · NASICON 이 예시 [8], [14]. 'Lattice dynamics matter as much as static bottleneck size, because vibrations can transiently widen bottlenecks and lower effective barriers' · 'Density functional theory and molecular dynamics help distinguish geometric bottlenecks from dynamically accessible pathways [15], [26].' — [15] 는 리뷰, [26] 은 제목상 **양극 \| 고체전해질 점착 MLIP 논문**이라 '병목의 동역학' 주장의 근거로 보기 어렵다.
- **§3.3 결함 화학**: 빈자리 기구 · 이가 치환 → 빈자리 증가 '(provided the vacancies are not trapped in stable defect complexes) [15], [18]' (리뷰). 'high conductivity requires a suitable combination of defect concentration, mobility and weakly correlated motion rather than the minimum of either descriptor. This justifies using computational defect analysis to explain conductivity trends instead of treating dopant concentration empirically.' (p.327 · 인용 없음 · 저자 해석)
- **§3.4 결정립계**: 'resistive barriers, fast pathways or sites of secondary-phase accumulation. Their net effect depends on grain size, boundary density, chemistry and connectivity [3], [12].'
- **§3.5 CCD**: 'not an intrinsic constant: it depends on thickness, density, surface preparation, stack pressure, temperature, sodium contact, cycling protocol and failure criterion [3], [5].' (리뷰 인용)
- **§3.6**: 'An electrolyte can thus be excellent in bulk yet poor in a cell' · 'Selection by conductivity alone overlooks the failure mechanisms that set lifetime.' → 보고 항목 나열: conductivity + T 의존 · Ea · density · thickness · interface resistance · stability window · stack pressure · current density · cycling + (Na 금속계) CCD · stable-cycling duration · 미세구조/계면 분석 (p.328 · 인용 없음).
- **`Fig. 1` (p.328 · 크롭 직접 봄)**: 아래에서 위로 네 층 — 'Atomic scale (Crystal structure; point defects)' → 'Microstructure (Grains; grain boundaries; pores)' → 'Interface (Interphase; contact; space charge)' → 'Cell scale (Polarization; cycling; safety)'. 층 사이 위쪽 화살표 3 개. 오른쪽 'Key descriptors' 상자 4 칸: 'Migration barrier' · 'Defect population' · 'Interfacial resistance' · 'Current density'. 아래 띠: 'Structure → defects → transport → interfaces → cell performance'. 축 · 눈금 없음. **판독 메모 (정성)**: 서술자 4 칸을 층 높이에 맞춰 읽으면 'Migration barrier' 가 Cell scale 옆, 'Current density' 가 Atomic scale 옆에 와서 짝이 거꾸로 된다. 층과 짝지은 것이 아니라 그냥 목록으로 읽어야 한다. 원자층 그림에는 청록 구 (치환 원자로 보임) 하나와 작은 붉은 · 흰 구가 있지만 범례는 없다.
- **`Table 1`**: §3b 전사.

### 5.4 Solid Electrolyte Families and Na⁺ Transport (§4 · p.329–331 · `Fig. 2` · `Table 2`)
- **§4.1 산화물**: 'Oxide electrolytes offer good thermal stability and better moisture and oxidation resistance than many sulfides.' NASICON 은 'sodium occupancy, framework substitution and polyhedral distortion controlling the number and connectivity of low-energy pathways [11], [13].'
- **§4.2 NASICON**: 'a corner-sharing polyhedral framework creates interconnected sodium sites' · 치환은 격자 치수 · 점유 · 무질서를 거쳐 간접적으로 작용한다 [11], [13], [14]. **'Because high conductivity does not guarantee stability against sodium metal, recent NASICON work uses coatings, modified surfaces and controlled processing to limit interfacial reactions and impedance growth [14].'** (리뷰 [14] 한 편)
- **§4.3 황화물**: 'a softer, more flexible sublattice that supports rapid Na⁺ motion and deforms under modest pressure, improving contact.' Na₃PS₄ 계 · Na₁₁Sn₂PS₁₂ 계 일부가 'millisiemens-per-centimeter conductivity at room temperature' [8], [18] + [52], [53], [89], [90]. 약점: 전극 반응성 · 양극/Na 금속 안정성 제한 · 수분 민감 → **'fresh-sample conductivity may not describe transport through the interphase formed in a cell [8], [18].'** + [54], [56].
- **§4.4 계열 비교**: Ea · 밀도 · 두께 · 결정립계 기여 · 안정성 · 기계 반응 · 계면 저항을 함께 보라고 한다. '[8], [10]' 뒤에 붙은 [41]–[50] 은 제목상 고분자 · 하이브리드 전해질 10 편이다 — 문장 ('oxides, sulfides and halides') 과 맞지 않는다 (§10 ②).
- **§4.5**: 'Grain boundaries, contact resistance, interphases, space-charge layers, voids, electrode tortuosity and non-uniform current separate isolated-electrolyte conductivity from assembled-cell resistance, so similar bulk conductivities can yield very different polarization.' 실용 지표: 정해진 압력 · 온도에서의 ASR · 대칭 셀의 CCD 와 안정 사이클 시간 · 완전 셀의 면적 용량 · 로딩 · 전해질 두께 · 압력 · 온도 · 전류 · 사이클 수. 'Poor solid–solid contact and unstable interfaces remain major obstacles to commercialization [8], [10].'
- **`Fig. 2` (p.330 · 크롭 직접 봄)**: 네 칸 결정 골격 개념도 · 주황 화살표 = 'Na⁺ path'.
  - (a) 'NASICON-type oxide (e.g. Na₃Zr₂Si₂PO₁₂)' — 범례 Na⁺ (주황) · O (빨강) · Zr/Si/P (파란 다면체). 파란 다면체가 모두 같은 모양으로 그려져서, Zr 다면체와 Si/P 다면체가 구별되지 않는다 (원문은 'corner-sharing polyhedral framework' 라고만 한다). 일반 결정화학 지식 (원문 밖) 으로 보면 단순화가 크다.
  - (b) 'Sulfide electrolyte (e.g. Na₃PS₄)' — 범례 Na⁺ · S (노랑) · P (보라 다면체). 노란 다면체 사이에 **범례에 없는 회색 다면체** 하나가 있다.
  - (c) 'Halide electrolyte (e.g. Na₃InCl₆)' — 범례 Na⁺ · Cl (초록) · In (회색 다면체). 맨 위에 **범례에 없는 노란 구** 하나가 있다 (노랑은 (b) 에서 S 의 색이다).
  - (d) 'β/β″-alumina (Na⁺ conduction planes)' — 스피넬 블록 (파랑 · 빨강 띠) 사이의 평면을 Na⁺ 가 가로지른다. 흰 구가 범례에 없다.
  - 격자 상수 · 축척 · 출처 표기 없음. 본문 §3.1 은 이 그림을 'multiscale transport picture' 라고 부르지만 캡션 · 내용은 계열별 골격이다 (§14 ①).
- **`Table 2`**: §3b 전사. 할라이드 = 'Promising oxidative/cathode compatibility' 는 Q2 의 유일한 단서지만 근거 인용은 표 자체에 없다 (문장 p.329 이 [8], [9], [10], [17], [19], [39], [40], [51] 을 단다).

### 5.5 Defect Chemistry, Grain Boundaries and Microstructure (§5 · p.331–333 · `Fig. 3` · `Table 3`)
- **§5.1 내재 결함**: 빈자리 · 틈새 · 반자리 결함이 쓸 수 있는 Na 자리와 국소 정전 퍼텐셜을 바꾼다. 'Their equilibrium concentration follows formation free energy and component chemical potentials, but abundant defects do not guarantee transport if they are bound in complexes or blocking regions [14], [16], [18].' (리뷰)
- **§5.2 이가 치환**: 전하 보상 = 'sodium vacancies, interstitials, oxidation-state changes or other defects' [14], [16]. **'Defect creation differs from defect utilization: strong association can immobilize vacancies, whereas moderate concentrations on a connected sublattice may conduct efficiently. The optimum composition reflects the whole defect landscape, not a universal dopant level.'** (p.331 · 두 번째 문장 이하 인용 없음)
- **§5.3 계산**: 'Density functional theory separates formation from migration energetics, nudged elastic band calculations identify hopping pathways, and molecular dynamics probes collective diffusion at finite temperature [8], [26].' 'A map of formation energy versus migration barrier is useful, but carrier number, correlation and disorder also control conductivity. Calculations are most informative when linked to measured conductivity, activation energy, spectroscopic coordination or NMR self-diffusion.' (p.332) — 이런 지도의 실제 예시 · 값은 없다.
- **§5.4 결정립계**: 'impurities, altered sodium content, distortion or secondary phases, making them high-resistance barriers or, less commonly, preferential pathways [4], [12].'
- **§5.5 기공 · 균열 · 상대 밀도**: 'Porosity interrupts ionic pathways, reduces effective cross-section and amplifies local current, so relative density is a structural variable affecting both transport and failure.' (**인용 없음**)
- **§5.6 결함 = Na 침투 통로**: **'Defects promote sodium penetration through current focusing: a pore, crack or distinct grain boundary changes local resistance, concentrating current, and where sodium flux exceeds the local deposition capacity, metal can accumulate and enter the defect.'** 'Not every defect forms a dendrite; geometry, surface chemistry, electronic leakage, pressure, temperature and mechanical response all matter.' (**인용 없음** — 인과 주장인데 근거가 없다. 관련 원 연구 [24] · [25] 는 §7.3 에서야 인용된다.)
- **`Fig. 3` (p.332 · 크롭 직접 봄)**: 네 칸 이동 기구 개념도 · 모든 'Host ion' 이 같은 크기 · 색의 파란 구로 그려져 양이온 · 음이온 구분이 없다.
  - (a) 'Vacancy mechanism' — 점선 원 (Vacancy) 에서 출발한 주황 화살표가 아래 오른쪽 Na⁺ 를 **가리킨다** (화살촉이 Na⁺ 쪽). 본문 'Na⁺ hops into neighboring vacancies' (p.327) 의 이온 이동 방향과 반대로 읽힌다 — 빈자리가 움직이는 방향으로 읽으면 맞다 [판독 · 정성]. 그 Na⁺ 는 아래 호스트 이온과 겹쳐 그려졌다.
  - (b) 'Interstitial mechanism' — Na⁺ (interstitial) 가 호스트 줄 사이에서 오른쪽으로 화살표를 따라간다. 화살촉은 오른쪽 호스트 이온 바로 앞에서 끝나고, Na⁺ 아래에 더 작은 호스트 구 하나가 있다.
  - (c) 'Interstitialcy mechanism' — 위의 Na⁺ 하나에서 아래 왼쪽 · 오른쪽 Na⁺ 두 개로 화살표가 갈라진다. 밀어내기 (knock-on) 순서는 그림에서 읽히지 않는다.
  - (d) 'Grain-boundary transport' — Grain 1 · 'Grain boundary' (어긋난 두 열 · 회색 음영) · Grain 2. Grain 1 아래의 Na⁺ 에서 결정립계 안의 작은 주황 점 · Na⁺ 를 거쳐 Grain 2 의 Na⁺ 로 꺾인 화살표가 이어진다. Grain 1 에 점선 빈자리 하나가 있다. 결정립계를 '지나가는' 그림만 있고, 막는 경우 (본문이 더 흔하다고 한 쪽, p.332) 는 그리지 않았다.
- **`Table 3`**: §3b 전사. 'Useful evidence' 칸이 증거 조합 (예: 'NMR + DFT/MD + composition') 을 처음 제시한다 — 우리 계산을 어떤 측정과 짝지을지 정하는 데 쓸 만하다.

### 5.6 Electrode–Solid Electrolyte Interfaces (§6 · p.333–335 · `Fig. 4` · `Table 4`)
- **§6.1**: 'Solid–solid contact depends on crystallographic mismatch, roughness, elastic deformation and chemical-potential differences. Because asperities carry most of the load, true contact area can be far smaller than geometric area.' + 인용 덩어리 [57]–[64] (제목상 Na₃PS₄ 합성 · 비정질 황화물 · Na\|Na₃PS₄ 전기화학-기계 결합 · 열 유발 양극 계면 · 고체전해질\|Na 금속 계면 · 제일원리 계면 안정성 · 반응 · hydroborate — 접촉 면적 주장에 직접 맞는 것은 [59], [61] 정도). **'Interface engineering must simultaneously sustain Na⁺ transport, suppress electronic transport and preserve contact; improving only one can mislead.'**
- **§6.2 화학 호환성**: 'Electrodes and electrolytes are rarely in equilibrium, so decomposition can form interphases. Thin, ion-conducting layers may protect the interface, whereas electronically conducting or poorly ion-conducting layers increase polarization [5], [6]. [55]' — [55] = Na₃BS₃ 유리의 부동태 계면 (원 연구로 보임). 양극 쪽: CEI 가 활물질을 소비하거나 Na⁺ 이동을 막는다 — 'depending on composition, surface chemistry, particle size, residual species and voltage [6].'
- **§6.3 전기화학 안정성**: **'Practical stability windows differ from thermodynamic ones because kinetics and passivation control the observed interface; limited initial decomposition may form a stable passivating layer.'** (인용 없음) · 보호 계면 3 조건 · **NaCl-rich interphase [20]**.
- **§6.4 접촉 손실 · 공극 · 기계 불일치**: 'Contact loss can deactivate a chemically stable interface. Differences in modulus, fracture toughness and chemical expansion determine whether ceramics crack or softer materials deform; the key criterion is whether deformation preserves the ionic pathway.' (인용 없음)
- **§6.5 복합 전극 · 침투 (percolation)**: 'Too little electrolyte isolates particles and raises tortuosity; too much lowers energy density and may weaken electronic connectivity.' (인용 없음)
- **§6.6 저항의 변화**: **'Impedance evolution is more informative than initial impedance: gradual growth suggests interphase growth or contact loss, while abrupt growth suggests cracking, delamination or a new reaction pathway, which can be distinguished by measurements at several states of charge or cycle numbers.'** (인용 없음 · 진단 규칙으로 쓸 만하지만 원 근거가 없다)
- **§6.7 안정 계면의 조건**: 5 조건 · 'No single strategy achieves all five: coatings may add resistance, compliant layers may conduct electrons, and conductive interfaces may still react with sodium. Design should target the dominant failure mechanism.' 보고: 온도 · 압력 · 로딩 · 컨디셔닝 이력 · 계면 화학 · 두께 · 장기 시험. 'Recent 2026 work shows that interfacial reactions can be redirected into functional interphases that homogenize ion flux and improve high-current sodium cycling [21].'
- **`Fig. 4` (p.335 · 크롭 직접 봄)**: 네 칸 · 칸마다 그림 속 문장이 있다.
  - 'Point defects' — 파란 호스트 구 사이에 점선 빈자리 하나 · 붉은 선으로 이웃과 이어진 주황 구 하나 · 오른쪽 아래 떨어진 주황 구 하나. 문장: 'Vacancies, substitutions and disorder control Na⁺ concentration and migration barriers.'
  - 'Grain boundaries' — 회색 육각 결정립 · 한 경계를 따라 붉은 점선과 주황 Na⁺ 사슬. 문장: 'Grain-boundary chemistry can either enhance or block transport.' 그림은 '빠른 길' 쪽만 보여 준다.
  - 'Porosity / cracks' — 회색 알갱이 덩어리와 검은 공극. **전자현미경 사진처럼 보이지만 축척 막대 · 출처 · 물질 이름이 없다.** 문장: 'Pores and microcracks increase tortuosity and local current focusing.'
  - 'Interfaces' — 위 파란 구 층 · 가운데 베이지 'Interphase' · 아래 주황 구 층. 문장: 'Interfacial reactions form resistive layers that affect transport and stability.'
  - 캡션은 '…porosity, and microstructure' 라고 하지만 넷째 칸은 'Interfaces' 다 (§14 ③). §6.1 은 이 그림을 '계면 과정 요약' 이라고 부르는데 계면은 네 칸 중 한 칸뿐이다 (§14 ②).
- **`Table 4`**: §3b 전사. 'Space-charge polarization' 의 진단이 'EIS + modeling' 뿐이다 — 공간 전하를 직접 재는 방법은 제시하지 않는다.

### 5.7 Coupled Failure Mechanisms (§7 · p.335–337 · `Fig. 5` · `Fig. 6`)
- **§7.1 화학 열화 · 계면 성장**: 반응 생성물은 'insulating, ion-conducting, mixed-conducting or inert' — 영향은 'composition, thickness, continuity and growth rate [5], [7].' 뒤에 덩어리 [65]–[72] (제목상 계면 Na⁺ 이동 · 계면 동역학 · COF 분리막 SEI 와 함께 NZSP 소결 · 전도도 향상 논문들이 섞여 있다). 'At sodium metal, a thin SEI can block electrons while transmitting Na⁺, whereas continuous reduction consumes electrolyte and raises resistance' · **'A useful interface becomes self-limiting early in cycling.'**
- **§7.2 기계 불일치 · 응력**: 'Differences in modulus, fracture toughness, thermal expansion and electrochemical strain generate stresses during cycling; cracks or delamination form when these exceed elastic or plastic accommodation [6], [7].'
- **§7.3 전류 집중 · 덴드라이트 핵생성**: 'Variations in contact area, interphase thickness, grain-boundary resistance and surface chemistry concentrate current locally' · 'observations link their initiation and propagation to defects and interfaces [5], [25]. [24]' — 관찰 근거 = [25] (형광 단층 촬영 영상 · *Sci. Adv.* 10, eadr0676, 2024) · [24] (NZSP 결정립계로 덴드라이트 제어 · *Adv. Energy Mater.* 14, 2304488, 2024). 둘 다 산화물 (NASICON) 계로 보인다 — 황화물 근거는 아니다 (제목 판정).
- **§7.4 결합 파손**: **'Failure is best viewed as feedback: heterogeneity concentrates current, altering sodium activity and reactions; new interphases change transport and mechanics; stress or contact loss further concentrates current. The loop can accelerate until penetration, severe resistance growth or short-circuiting occurs.'** 'Pathways differ between cells' (인용 없음 · 저자 해석).
- **§7.5 실험실 → 완전 셀**: 'Symmetric Na|electrolyte|Na cells isolate plating and stripping but omit cathode phase transitions, tortuosity, cathode–electrolyte reactions, utilization and volume change.'
- **`Fig. 5` (p.337 · 크롭 직접 봄)**:
  - (a) 'Chemical decomposition' — 'Electrode' (어두운 판) 와 'Electrolyte' (하늘색) 가 **옆으로 나란히** 놓였고, 그 경계 위에서 'Reaction products' (주황 · 빨강 구 무더기) 가 위로 쌓이며 작은 파란 구가 튀어 나간다. 문장: 'Parasitic reactions form resistive interphases.' 적층 계면이 아니라 맞닿은 모서리에서 생성물이 위로 자라는 모양이라 기하가 현실 셀과 다르다.
  - (b) 'Space-charge layer' — 왼쪽 어두운 쪽에 '+' 원 5 개 · 주황 경계 띠 · 오른쪽 하늘색에 '−' 3 열. 문장: 'Space-charge regions deplete mobile Na⁺.' 두께 (Debye 길이) · 퍼텐셜 곡선 · 축 없음.
  - (c) 'Mechanical contact loss' — 물결진 회색 위 · 아래 두 면 사이에 파란 틈과 밝게 빛나는 점 두 개 · 표지 없음 (빛나는 점이 무엇인지 설명 없음).
  - (d) 'Dendrite penetration' — 어두운 구 무더기 바닥에서 은빛 나뭇가지 모양이 위쪽 하늘색 영역으로 솟는다. 어느 쪽이 전극이고 어느 쪽이 전해질인지 표지가 없다.
- **`Fig. 6` (p.337 · 크롭 직접 봄)**: 고리 다섯 칸 + 가운데 'Coupled processes'. 'Defects (e.g. vacancies, impurities)' → 'Modified ion transport (e.g. local current focusing)' → 'Interface reactions (e.g. resistive interphase)' → 'Mechanical degradation (e.g. cracks, contact loss)' → 'Cell failure (e.g. polarization, short circuit)' → 다시 'Defects'. **'Modified ion transport' 아이콘은 지질 이중막의 이온 채널 그림이고, 'Na⁺' 와 'K⁺' 표지가 붙어 있다. 'Cell failure' 아이콘은 세포 소기관이 보이는 생물 세포 모양에 폭발 표시가 있다.** 캡션은 '…electrochemical, mechanical and **electronic** pathways' 라고 하지만 그림에 전자 (누설) 노드는 없다 (§14 ④). 크롭 맨 위 'evolution.' 은 Fig. 5 캡션의 꼬리 (자르기 흔적) 다.

### 5.8 Interface and Defect Engineering Strategies (§8 · p.337–339 · `Table 5` · `Fig. 7`)
- **§8.1 벌크 도핑**: NASICON 에서는 골격 치환이 격자 치수 · Na 점유 · 경로 연결성을 바꾼다 [14], [16]. 'in sulfides and other conductors, compositional disorder modifies local coordination and migration energetics.' 뒤의 덩어리 [73]–[80] 은 제목상 NZSP 도핑 · 소결 · 코팅 5 편과 리뷰 3 편이다 — **황화물 원 연구는 0 편** (§10 ②). **'Doping effects are often non-monotonic: dopants may create useful vacancies at low levels but trap them, increase disorder or form secondary phases at higher levels. Conductivity maxima reflect carrier concentration, mobility and defect interaction and should be supported by structural and chemical evidence. [22], [31]'** — [22] Ca 도핑 NASICON + 흑연 코팅 · [31] Mg²⁺ 첨가 NZSP (원 연구 · 산화물). 비단조성의 실제 곡선 · 최대 농도 값은 옮기지 않았다.
- **§8.2 결정립계 공학**: 'through sintering control, boundary modifiers, impurity suppression and grain-size control aims to reduce boundary resistance, not merely boundary number. [24], [30], [32], [33]' (원 연구 4 편 · 모두 NZSP 계로 보인다).
- **§8.3 코팅 · 인공 계면층**: 코팅 6 종류와 조건 (Q2). 'Artificial interphases mimic protective SEI or CEI functions by redistributing flux, blocking electrons and accommodating strain.' NaCl-rich [20] · [23].
- **§8.4 공정 · 미세구조**: 'Sintering temperature and atmosphere are critical for oxides because of sodium volatility and secondary phases, while handling and compaction conditions are critical for moisture-sensitive sulfides. [30], [58] [94]'
- **§8.5 전류 · 셀 구조**: 'Even stable interfaces fail under excessive or non-uniform current. Thinner electrolytes, larger contact area, smoother sodium and controlled pressure reduce polarization and separate material from architecture limitations. [59], [60]'
- **§8.6 기구로 비교**: 'Strategies act through different mechanisms (dopants increase carriers, coatings suppress reactions, grain-boundary treatments lower resistance, compliant layers preserve contact, and gradients spread mismatch) and should be compared against the initial failure mechanism rather than ranked globally.' · 판정 기준 4 개: 'the variable it changes, the feedback loop it interrupts, the limitation it introduces, and whether its benefit survives realistic cycling' (인용 없음).
- **`Table 5`**: §3b 전사.
- **`Fig. 7` (p.339 · 쪽 그림으로 봄 · 크롭 아님)**: (a) 'Defect engineering' — 파란 격자 속 초록 치환 이온 · 작은 주황 구 · 점선 빈자리 · 붉은 화살표. 목록: Aliovalent doping · Controlled vacancies · Anion/cation disorder · Defect complexes. '+' 표시. (b) **'Space-charge layer'** — Fig. 5b 와 같은 꼴의 그림 (왼쪽 '+' 원 · 주황 띠 · 오른쪽 '+ − −' 열). 그런데 목록은 Surface coatings · Artificial interphases · Composition grading · Mechanical buffering 이다. 제목과 내용이 맞지 않는다 (§14 ⑤). 아래 화살표 → 'Improved Na⁺ transport, interfacial stability and long-term cell performance.' 캡션의 'the physical variables they target' 은 그림에 따로 표시되지 않는다.

### 5.9 Computation and Advanced Characterization (§9 · p.339–342 · `Fig. 8` · `Table 6`)
- **§9.1 DFT**: 'can compare the energies of sodium vacancies, interstitials, substitutions and antisite defects under varying chemical potentials to identify likely defect configurations.' 뒤에 덩어리 [81]–[88] — 제목상 리뷰 1 · NVP 제자리 원자 관찰 1 · NVP 양극 2 · 강유전 고분자 계면 1 · hydroborate 1 · MD 1 · Si/P 비 NZSP 1 이다. **DFT 결함 에너지 원 계산은 0 편이다** (§10 ②). 'Atomistic interface models examine adhesion, charge redistribution, reaction energies and reconstruction.' **'Machine-learning interatomic potentials have enabled screening of cathode/solid-electrolyte adhesion and identified anion repulsion, lattice distortion and reconstruction as sources of poor contact [26].'** — 본문이 계산 원 연구의 결론을 구체적으로 옮긴 유일한 문장이다 (점착 값 · 계면 목록 · MLIP 종류는 옮기지 않았다).
- **§9.2 MD**: 'follows collective atomic motion, yielding self-diffusion coefficients from mean-square displacement and Na⁺ pathways from probability maps, and is especially useful for disordered, amorphous or high-temperature systems.' (인용 없음)
- **§9.3 operando**: 'Static characterization cannot reveal when defects form or interfaces fail.' — 방사광 회절 · XAS · Raman · 광학 현미경 · 고급 임피던스. 'Operando XPS is emerging for cathode/electrolyte, electrolyte/electrolyte and anode/electrolyte interfaces, although geometry and irradiation can affect binding energies [27].' (리뷰)
- **§9.4 계산 ↔ 측정**: **'Computed descriptors are valuable only when linked to experiments: migration barriers to measured activation energies or diffusion coefficients, and adhesion energies to contact retention, fracture or impedance growth.'** (인용 없음)
- **§9.5 한계 · 재현성**: **'Models simplify reality: DFT interfaces are small, defect-poor and periodic; MD is limited by timescale and potential accuracy; continuum models depend on assumed parameters.'** 보고 요구: 'data, simulation cells, computational settings, pressure and temperature history, preparation, conditioning and analysis' (인용 없음).
- **`Fig. 8` (p.341 · 쪽 그림으로 봄 · 크롭 아님)**: 네 상자가 고리를 이룬다 — 'Computations' (DFT (defect energetics) · MD (ion transport) · Phase stability) → 'Characterization' (XRD / TEM / SEM · Spectroscopy (XPS, ToF-SIMS) · Electrochemical analysis) → 'Validation in cells' (Symmetric cells · Full cells · Long-term cycling) → 'Modeling & design' (Descriptor development · Machine learning · Materials screening) → 다시 Computations. 가운데 'Structure – defect – interface – property relationship'. 'Modeling & design' 안의 작은 산점도는 축 이름 'Property' · 'Descriptor' 만 있고 눈금이 없다 → 판독할 값 없음. 셀 그림에 'Cathode · Separator · Anode' 표지가 있다 (고체전지 그림에 'Separator').
- **`Table 6`**: §3b 전사. MD 의 'Main information' 을 'Collective Na⁺ diffusion' 이라고 적었다 — Table 1 · §9.2 의 'self-diffusion' 과 다르다 (§14 ⑤).

### 5.10 Standardized Comparison and Descriptor Framework (§10 · p.342–344 · `Fig. 9` · `Table 7`)
- **§10.1**: 'Conductivity depends on temperature, density, geometry, frequency range, electrodes and analysis method, and polycrystalline samples may contain separable bulk and grain-boundary contributions. Reporting only total conductivity can conceal the limiting mechanism [3], [4], [8], [9], [10], [17].' 'CCD is even more configuration-dependent, varying with thickness, roughness, pressure, sodium thickness, temperature, current waveform and failure definition, so the same material can give different values in different laboratories.'
- **§10.2 수송 측정 최소 보고**: 조성 · 상 · 두께 · 면적 · 밀도 · 전극 배치 · 온도 · 임피던스 주파수 범위 · 등가 회로 방법 · 가능하면 벌크와 결정립계 분리 · 온도 의존 연구는 맞춤식과 온도 범위.
- **§10.3 CCD · 덴드라이트 시험 최소 보고**: 전해질 두께 · 밀도 · Na 두께 · 표면 상태 · 온도 · 압력 · 전류 단계 규약 · 전류 밀도 정의 · 단계당 용량/시간 · 파손 기준 + 사후 분석 (계면 · 결정립계 · 기공 · 균열 · 화학 변성 영역 중 어디서 파손됐나). **'CCD should be accompanied by cumulative stable charge, because peak current alone can hide short-lived tolerance'**.
- **§10.4 증거 품질 위계**: 'Computation captures idealized mechanisms but not full microstructure, whereas ex situ characterization may miss transient processes or alter air-sensitive interfaces.'
- **§10.5**: 'Literature reviews should preserve the conditions behind each quantitative result … and normalize only when this does not hide important differences.' — **이 리뷰 자신은 정량 결과를 하나도 보존 · 제시하지 않는다** (§10 ①).
- **`Fig. 9` (p.343 · 쪽 그림으로 봄 · 크롭 아님)**: 제목 'Standardized descriptor framework for fair comparison'. 네 층이 위에서 아래로 화살표로 이어진다 — 'Material level' (Ionic conductivity (σ) · Crystal phase / composition · Activation energy (Eₐ) · Stability window) → 'Interface level' (Interfacial resistance (ASR) · Contact quality · Interphase composition · Stack pressure / conditioning) → 'Cell level' (Temperature · Areal capacity / loading · Cycle number · Current density · Electrolyte thickness) → 'Reporting level' (Measurement method · Data-analysis procedure · Sample thickness / density · Reproducibility / uncertainty) → 'Compare like-with-like: preserve test conditions before ranking performance.' 숫자 없음.
- **`Table 7`**: §3b 전사 — 이 논문에서 가장 직접 쓸 수 있는 산출물이다.

### 5.11 Critical Challenges and Future Research Directions (§11 · p.344–346 · `Fig. 10`)
- **§11.1**: 하이브리드 전해질 · 안정 NASICON · 건식 필름 · 결정립계 공학 · 양극 최적화 예시 [95]–[100]. 'Multi-objective optimization of transport, stability and mechanics is therefore required.' 'Materials and cell architecture must be designed together, because thickness, cathode loading and stack pressure determine whether intrinsic properties remain advantageous in practical cells [4], [6].'
- **§11.2**: 'hundreds or thousands of cycles' · 'long tests at realistic current density and areal capacity are needed to distinguish passivation from progressive degradation.'
- **§11.3**: **'Preventing sodium penetration requires more than a harder electrolyte: rigid materials can fail at flaws, while compliant ones may preserve contact.'** [5], [7] · 코팅 · 유연층 · 경사층 · 결정립계를 'compared under similar current density and pressure, ideally combining operando observation with post-mortem defect and interphase mapping.'
- **§11.4**: 'Symmetric cells should be complemented by composite-cathode cells at meaningful loading' · **'excess electrolyte can artificially improve ionic connectivity at the expense of energy density'** [91].
- **§11.5**: 'Realistic rough, defective and heterogeneous interfaces remain costly to model. DFT, machine-learning potentials and continuum methods can bridge scales from local energetics to cell-level predictions [26].'
- **§11.6**: 'Laboratory cells often depend on controlled powders, polished interfaces and high pressure.' — 'since processing changes defects and interfaces, scale-up must be part of materials design.'
- **`Fig. 10` (p.346 · 쪽 그림으로 봄 · 크롭 아님)**: 길 모양 단계 — 'Fundamental understanding (defects, interfaces, mechanics)' → 'Advanced characterization and modelling' → 'Rational materials and interface design' → 'Cell integration and scale-up' → 'Practical solid-state sodium batteries'. 'Key goals' 확인 목록 6 개: Higher ionic conductivity · Stable interfaces · Suppress dendrites · Mechanical robustness · Standardized reporting · Realistic full-cell validation. 숫자 없음.

### 5.12 Conclusions (p.346) · Declarations (p.346–347)
- 'performance is governed by the coupled behavior of crystal structure, point defects, grain boundaries, solid–solid interfaces, mechanical stress and cell architecture rather than bulk Na⁺ conductivity alone.' · 'Defect engineering can increase mobile-carrier concentration or lower migration barriers, but excessive disorder, defect association, secondary phases and electronic leakage may offset these gains, while pores, cracks and grain boundaries interrupt transport and concentrate current.' · 'A mechanism-based strategy is therefore needed … treating defect engineering, coatings, grain-boundary control, compliant interlayers and cell-architecture design as complementary rather than universal solutions.' · 표준 보고로 'separate intrinsic materials advances from configuration-dependent performance.'
- 선언: 앞 머리말 참조. 'Clinical trial number: not applicable.' 같은 상투 문구가 들어 있다.

---

## 6. 기전 종합 — 관측 · 인용된 결과 · 저자 해석 · 인용 없는 인과 주장 (★ Q5)

이 리뷰에는 저자 자신의 **관측이 0** 이다. 아래는 주장을 '근거의 층' 으로 가른 것이다.

| # | 주장 (요지) | 위치 | 인용 | 성격 | 근거 종류 (제목 판정) |
|---|---|---|---|---|---|
| 1 | σ = nqμ · σT Arrhenius | p.327 | [11], [12], [13] | 교과서 일반론 | 리뷰 2 + 원 연구 1 — 원 근거 불필요한 정의 |
| 2 | 격자 진동이 병목을 넓혀 장벽을 낮춘다 · DFT/MD 가 구별 | p.327 | [15], [26] | 일반론 + 계산 언급 | 리뷰 1 + 점착 MLIP 1 (주제 불일치) |
| 3 | 이가 치환이 빈자리를 늘린다 (갇히지 않으면) | p.327 | [15], [18] | 일반론 | 리뷰 |
| 4 | 형성 E = 생성 · 이동 장벽 = 참여 | p.327 | 없음 | 저자 해석 (일반론) | — |
| 5 | CCD 는 고유 상수가 아니다 | p.328 | [3], [5] | 일반론 | 리뷰 |
| 6 | 고전도 NASICON 도 Na 금속에 불안정 → 코팅 · 표면 개질 | p.329 | [14] | 인용된 연구 동향 | 리뷰 1 |
| 7 | 황화물 일부 RT 에서 mS cm⁻¹ | p.329 | [8], [18], [52], [53], [89], [90] | 인용된 결과 (값 없음) | 리뷰 2 + 실험 원 연구 4 |
| 8 | 새 시료 전도도 ≠ 셀 속 계면을 지나는 수송 | p.330 | [8], [18], [54], [56] | 인용된 결과 + 해석 | 리뷰 2 + 실험 2 |
| 9 | 결합체가 빈자리를 묶는다 · 생성 ≠ 활용 | p.331 | [14], [16] | 일반론 | 리뷰 |
| 10 | 결정립계 = 장벽 (주로) · 길 (드물게) | p.332 | [4], [12] | 일반론 | 리뷰 1 + 실험 1 |
| 11 | 기공 → 단면 감소 · 국소 전류 증폭 | p.332 | **없음** | 인용 없는 인과 주장 | — |
| 12 | 결함 → 전류 집중 → Na 침투 | p.332 | **없음** | 인용 없는 인과 주장 | — (관련 [24], [25] 는 p.336) |
| 13 | 실제 접촉면적 ≪ 기하면적 | p.333 | [57]–[64] 덩어리 | 일반론 | 덩어리 · 직접 맞는 것 소수 |
| 14 | 얇은 이온 전도 계면은 보호 · 전자 전도 계면은 분극↑ | p.333 | [5], [6], [55] | 일반론 + 인용된 결과 | 리뷰 2 + 실험 1 |
| 15 | 실제 창 ≠ 열역학 창 (동역학 · 부동태) | p.334 | **없음** | 저자 해석 | — |
| 16 | NaCl-rich 계면이 황화물의 Na 금속 안정성 개선 | p.334 · p.338 | [20] (+[23]) | **인용된 원 연구 결과** | 실험으로 보임 ([20] 제목 'enables stable … all-solid-state sodium batteries') |
| 17 | 임피던스 증가가 점진이면 계면 성장/접촉 손실, 급변이면 균열/박리 | p.334 | **없음** | 저자 해석 (진단 규칙) | — |
| 18 | 계면 반응을 기능 계면으로 돌려 플럭스 균일화 · 고전류 | p.334 | [21] | **인용된 원 연구 결과** | 실험으로 보임 |
| 19 | 덴드라이트 시작 · 전파가 결함 · 계면과 이어진다 | p.336 | [5], [25], [24] | **인용된 관찰** | 실험 2 (영상 · NZSP 결정립계) + 리뷰 1 |
| 20 | 파손 = 되먹임 고리 | p.336 | **없음** | 저자 해석 (틀) | — |
| 21 | 도핑 효과는 비단조 | p.337 | [22], [31] | 인용된 원 연구 + 해석 | 실험 2 (산화물) |
| 22 | 결정립계 공학 = 경계 저항을 낮추는 것 | p.338 | [24], [30], [32], [33] | 인용된 원 연구 | 실험 4 (산화물) |
| 23 | 얇은 전해질 · 넓은 접촉 · 압력 제어 → 분극↓ | p.338 | [59], [60] | 인용 · 맞는 정도 약함 | 실험 2 (Na₃PS₄ 계) |
| 24 | MLIP 점착 선별 → 음이온 반발 · 격자 뒤틀림 · 재구성이 접촉 불량 원인 | p.340 | [26] | **인용된 계산 원 연구 결과** | 계산 (MLIP) |
| 25 | 계산 서술자는 실험과 이어질 때만 가치 | p.340 | **없음** | 저자 규범 | — |
| 26 | 더 단단한 전해질만으로는 침투를 못 막는다 | p.345 | [5], [7] | 일반론 | 리뷰 |
| 27 | DFT · MLIP · 연속체로 척도 잇기 | p.345 | [26] | 전망 | 계산 1 |

**층별 집계** [카드 산술 · 위 27 행]: 인용 없는 행 8 (#4, #11, #12, #15, #17, #20, #25 + #4 의 짝 문장 포함 기준 7–8) · 원 연구 결과를 명시적으로 옮긴 행 = #16, #18, #19, #24 정도. 그중 **계산 결과는 #24 하나**다. '인과' 로 쓴 문장 중 근거가 없는 것: #11 · #12 ('Defects promote sodium penetration through current focusing') · #17.

> 절 단위로도 셌다 [카드 산술]: §3–§11 의 소절 51 개 중 인용이 하나도 없는 소절 18 개 — §3.6 · §5.5 · §5.6 · §6.4 · §6.5 · §6.6 · §7.4 · §7.5 · §8.6 · §9.2 · §9.4 · §9.5 · §10.2 · §10.3 · §10.4 · §10.5 · §11.2 · §11.6. 대부분은 규범 · 틀 절이라 이해할 수 있지만, §5.5 · §5.6 · §6.6 · §7.4 는 기구 · 인과 주장이다.

---

## 7. 우리 DFT 대비 ★★ (`../our_dft_baseline.md`)

> 이 리뷰에는 **비교할 값이 하나도 없다**. 그래서 이 절은 '값 비교' 가 아니라 '리뷰의 일반 원리가 우리 계산 해석 규칙과 맞는가' 를 대조한다. 우리 값은 [D] 에 있는 계 간 상대 관계로만 적는다 (절대값 없음). 계도 다르다 (리뷰 = Na 계 · 우리 = Li 아지로다이트).

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 ([D]) | 차이 / 이유 |
|---|---|---|---|
| 이온 전도 — Ea 해석 | 'A low Ea alone is not a quality measure' (p.327) · Ea 는 'apparent' · 'Model dependent' (Table 1) · 수치 0 | comp1 → modelc 에서 Ea↓ 와 D↑ (2.6×) 가 **같이** 나온다 · MLIP-MD (UMA-s-1p1) · 온도당 단일 궤적 | 비교값 없음. 리뷰 원리로 보면 우리 주장은 'Ea 가 낮아서' 가 아니라 'D 도 크다' 로 서야 한다 — 현재 기준선은 이 형태를 만족한다. 멀티시드 비교는 [D] 의 modelc 3-seed 를 쓴다. |
| 이온 전도 — D 의 뜻 | D = 'Na⁺ self-diffusion … Not identical to collective conductivity' (Table 1) · MD → 'self-diffusion … from mean-square displacement' (§9.2) · 반면 Table 6 · §5.3 은 MD = 'collective diffusion' | D(600 K) = MSD 2–50 ps 에서 얻은 값 (자기확산) | 리뷰 Table 1 의 단서가 그대로 걸린다: 우리 D 로 σ 를 환산하면 Haven 비 (자기 ↔ 집단 상관) 가정이 끼어든다. 리뷰는 같은 MD 를 '자기' 와 '집단' 으로 번갈아 불러 이 구분을 흐렸다 (§14 ⑤) — 이 리뷰를 근거로 'MD = 집단 확산' 이라고 쓰지 않는다. |
| 이온 전도 — Arrhenius 꼴 | σT = A exp(−Ea/kBT) (p.327) · Table 7 은 '맞춤식 · 온도 구간 · σ–T 자료' 를 요구 | 'MLIP-MD Arrhenius' ([D] — D(T) 기반인지 σT 기반인지는 [D] 에 적혀 있지 않다) | D 꼴과 σT 꼴의 Ea 는 정의가 같지 않다 (운반자 농도 · 상관의 온도 의존이 들어갈 수 있다). 실험 Ea 와 맞댈 때는 맞춤식을 밝힌다 (Table 7 요구와 같다). |
| 산화 안정 (ESW) | 'Practical stability windows differ from thermodynamic ones because kinetics and passivation control the observed interface' (p.334 · 인용 없음) · 수치 0 | grand-potential 산화 onset — 두 조성 같다 (S²⁻-limited · 층① = 분해 onset) | 방향이 같다: 우리 값은 열역학 창의 가장자리이고 실제 창 (부동태 · 동역학) 이 아니다. 리뷰는 원 근거를 대지 않았으므로 우리 원고에서 이 문장을 근거로 인용하지 않는다. |
| 환원 쪽 산물 · 음극 계면층 | 'a NaCl-rich interphase has been shown to improve stability against sodium metal [20]' (p.334) | 첫 환원 평탄 반응 산물에 LiCl 이 Li₂S · P 와 함께 나온다 (`+5Li → 5Li₂S + LiCl + P` · [D] 주석) | **정성 유사만**: Cl 함유 황화물에서 알칼리 할로겐화물이 환원 산물에 든다는 같은 계열이다. 우리 계산은 그 층의 Li⁺ 전도 · 전자 차단 · 두께 · 기계 호환 (리뷰의 보호 계면 3 조건) 을 다루지 않는다 → '우리 계산이 LiCl 보호층을 보였다' 고 쓰지 않는다. |
| 기계 | 탄성률 · 파괴인성 · 화학/열 팽창 차이 (p.334 · p.336) · 'more than a harder electrolyte' (p.345) · 수치 0 | comp1 → modelc 에서 B₀↓ 와 E_VRH↑ — 방향이 반대 | 비교값 없음. 리뷰 원리는 우리 쪽 E_VRH↑ 를 '덴드라이트 억제에 유리' 로 곧장 해석하지 말라는 경고로만 쓴다. |
| 전자구조 | 'electronic leakage' · 'block electrons' (정성) · gap 없음 | PBE gap — 두 조성 거의 같다 (wide-gap 수준) | 비교 불가. 전자 차단은 계면층 성질이고 벌크 gap 과 같은 양이 아니다. |
| 계면 점착 | MLIP 로 Na 양극 \| 고체전해질 점착 선별 [26] — 원인 = 음이온 반발 · 격자 뒤틀림 · 재구성 (p.340) | [D] 에 점착 값 없음 | 비교 불가. [26] 은 우리 MLIP 계면 작업의 방법 대조용 원 논문 후보다 (§16). |
| 무질서 처리 · 계산 설정 | 'DFT interfaces are small, defect-poor and periodic' (p.340) · 설정 값 0 | PBE · fixed-occ nscf · relaxed-ion C_ij · MLIP-MD 등 ([D]) | 리뷰의 한계 문장은 우리 방법에도 그대로 해당한다 (작은 주기 셀 · 퍼텐셜 정확도). |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)
1. **값 층**: 이 리뷰에서 우리 값과 맞댈 숫자는 **0** 이다. comparison_vs_ours 물성 4 축 표에 넣을 행이 없다.
2. **원리 층**: 리뷰의 원리 넷이 우리 해석 규칙과 같은 방향이다 — ① 낮은 Ea 만으로 우월하다고 말하지 않는다. ② MD 의 D 는 자기확산이고 집단 전도와 다르다. ③ 열역학 창 ≠ 실제 창. ④ 강성이 크다고 침투를 막는 것은 아니다. 이 넷은 **일반론**이므로 우리 원고에서는 각 원리의 원 논문을 따로 찾아 인용해야 한다.
3. **근거 층**: 리뷰 문장을 근거로 인용하지 않는다. 쓸 만한 원 연구 ([20] · [21] · [24] · [25] · [26] · [62] · [63]) 는 litdb 에 원 논문을 넣은 뒤에 인용한다.

### 7c. 우리가 계산으로 답할 수 있는 이 리뷰의 '주장' (제안 · 계산 안 함)
- **'생성 ≠ 활용' (p.331) 의 Li 아지로다이트판**: 도펀트–Li 빈자리 결합 에너지 (DFT 초격자 · 가까운/먼 배치 비교) 와, MLIP-MD 궤적에서 빈자리 · 도펀트 이웃 체류 시간을 본다. modelc 의 Li 빈자리가 Cl 자리 근처에 묶이는지 확인한다.
- **'D ≠ 집단 전도' (Table 1)**: 이미 있는 MLIP-MD 궤적에서 질량 중심 (집단) MSD 를 따로 계산해 Haven 비를 추정한다. 단 통계 잡음이 크므로 멀티시드가 필요하다.
- **'도핑 비단조' (p.337)**: 조성 몇 점 (Cl 함량 또는 도펀트 농도) 에서 D · Ea 를 찍어 최대점이 있는지 본다. 리뷰 요구대로 구조 증거 (RDF · 점유) 를 같이 둔다.
- **'NaCl-rich interphase' (p.334) 의 Li판**: grand-potential 환원 반응식을 modelc 에 대해서도 뽑아 LiCl 몫이 Cl 함량과 함께 느는지 본다 (산화 쪽은 [D] 에서 이미 modelc 쪽 LiCl 몫이 크다). 계면층의 수송 · 전자 차단은 별도 계산이다.

---

## 8. DFT / 계산 방법 ★

이 리뷰는 **자체 계산이 0** 이다. 틀의 칸은 모두 '원문에 없음' 이다.

- **code / version**: 원문에 없음 (해당 없음)
- **functional + vdW**: 원문에 없음
- **pseudo / PAW**: 원문에 없음
- **k-points / ecut / supercell / nat**: 원문에 없음
- **DFT+U**: 원문에 없음
- **AIMD**: 원문에 없음 (MD 일반론만 — §9.2 · Table 6)
- **MLIP**: 원문에 없음 (원 연구 [26] 을 인용만 — 모델 이름 · 훈련 자료 없음)
- **무질서 처리**: 원문에 없음
- **리뷰가 계산에 대해 하는 말 (정성 · 전부)**:
  - DFT: 결함 형성 · 이동 에너지 분리 · 화학 퍼텐셜에 따른 결함 에너지 비교 (p.331 · p.339–340) · 계면 모델 = 점착 · 전하 재분배 · 반응 에너지 · 재구성 (p.340) · 한계 'small, defect-poor and periodic' (p.340) · Table 6 'Small/idealized models'.
  - NEB: 'identify hopping pathways' (p.331) — 그 밖의 언급 없음.
  - MD: '집단 확산' (p.331 · Table 6) 과 'MSD 자기확산 · 확률 지도' (p.340 · Table 1) — 둘을 구별하지 않는다. 한계 'timescale and potential accuracy'.
  - MLIP: 점착 선별 [26] (p.340) · 척도 잇기 (p.345).
  - Phase-field / FEM: 'Stress and current distributions' · 한계 'Parameterization' (Table 6) · 'continuum models depend on assumed parameters' (p.340).
  - 결함 지도 (형성 E vs 이동 장벽): 'useful, but carrier number, correlation and disorder also control conductivity' (p.332).

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1 | 네 층 다중 척도 틀 (Atomic → Microstructure → Interface → Cell) + 'Key descriptors' 4 칸 + 'Structure → defects → transport → interfaces → cell performance' 띠 · 크롭 직접 봄 · 개념도 (축 없음) · 서술자 칸은 층과 짝이 아닌 목록 | 발표의 '왜 벌크 값만으로는 안 되나' 도입 개념도로 참고만 (우리 축 = 이온 · 산화 · 기계 · 전자에 대응하는 층을 직접 다시 그린다) · 인용 그림으로는 약하다 |
| 2a–d | 계열별 골격 · Na⁺ 경로 개념도: NASICON (Na₃Zr₂Si₂PO₁₂) · 황화물 (Na₃PS₄) · 할라이드 (Na₃InCl₆) · β/β″-alumina · 크롭 직접 봄 · 범례에 없는 회색 다면체 (b) · 노란 구 (c) · 흰 구 (d) · (a) 다면체 모양 구별 없음 | 구조 근거로 쓰지 않는다 (격자 · 출처 없음) · 우리 구조 그림은 VESTA 로 직접 그린다 |
| 3a–d | 이동 기구 개념도: 빈자리 · 틈새 · 밀어내기 · 결정립계 · 크롭 직접 봄 · (a) 화살촉이 Na⁺ 쪽 (빈자리 이동 방향) · (c) 밀어내기 순서 안 보임 · (d) 결정립계를 '지나가는' 경우만 | MLIP-MD 궤적에서 기구를 판정할 때의 용어 정리용 · 그림 자체는 인용하지 않는다 |
| 4 | 점결함 · 결정립계 · 기공/균열 · 계면 네 칸 + 칸별 한 줄 주장 · 크롭 직접 봄 · 기공 칸은 사진처럼 보이나 축척 · 출처 없음 · 캡션 'microstructure' ↔ 넷째 칸 'Interfaces' | DEM 축 (기공 · 접촉) 동기 설명의 개념 참고만 · 기공 칸 '사진' 은 자료로 쓰지 않는다 |
| 5a–d | 계면 파손 네 방식: 화학 분해 · 공간 전하 · 기계적 접촉 손실 · 덴드라이트 침투 · 크롭 직접 봄 · 표지 · 축척 부족 ((c) 빛나는 점 · (d) 전극/전해질 표지 없음) | 우리 산화 축 (분해 onset) 과 기계 축 (접촉 손실) 이 서로 다른 파손 칸임을 보여 줄 때 개념 참고 |
| 6 | 결합 파손 되먹임 고리 (Defects → Modified ion transport → Interface reactions → Mechanical degradation → Cell failure → Defects) · 크롭 직접 봄 · 이온 채널 (Na⁺ · K⁺) · 생물 세포 아이콘 · 캡션의 'electronic' 노드 없음 | 고리 순서만 참고 (발표에서는 우리가 다시 그린다) · 이 그림은 아이콘 내용이 전지와 맞지 않아 인용 · 재사용하지 않는다 |
| 7a,b | (쪽 그림으로 봄 · 크롭 아님) (a) 결함 공학 목록 (Aliovalent doping · Controlled vacancies · Anion/cation disorder · Defect complexes) + (b) 제목 'Space-charge layer' 아래 코팅 · 인공 계면층 · 조성 경사 · 기계 완충 목록 → 'Improved Na⁺ transport…' | 전략 분류어 (결함 쪽 4 · 계면 쪽 4) 만 참고 · (b) 는 제목 ↔ 내용 불일치 |
| 8 | (쪽 그림으로 봄 · 크롭 아님) 계산 → 분석 → 셀 검증 → 모델링 · 설계 → 계산 고리 · 가운데 'Structure – defect – interface – property relationship' · 산점도는 눈금 없음 | 우리 DFT/MLIP → 실험 대조 흐름을 설명할 때의 일반 틀 (참고만) |
| 9 | (쪽 그림으로 봄 · 크롭 아님) 공정 비교 서술자 4 층 (Material · Interface · Cell · Reporting) + 'Compare like-with-like' | 문헌 값을 litdb 에 옮길 때의 조건 칸 점검표 (Table 7 과 같이) |
| 10 | (쪽 그림으로 봄 · 크롭 아님) 연구 로드맵 다섯 단계 + Key goals 6 | 쓸 곳 없음 (일반 로드맵) |
| Table 1 | 서술자 6 개의 측정 대상 · 방법 · 한계 — D = 'Not identical to collective conductivity' | 우리 D (MLIP-MD 자기확산) 를 σ 와 섞지 말라는 일반 근거 (원 근거는 따로 찾는다) |
| Table 2 | 계열 5 개의 장점 · 한계 — 할라이드 = 'Promising oxidative/cathode compatibility' | Li 쪽 할라이드 양극 코팅 동기의 일반 서술 (원 근거는 [19] · [79] · [80] 쪽) |
| Table 3 | 결함 · 미세구조 5 개의 수송 효과 · 파손 효과 · 유용한 증거 | 계산 결과와 짝지을 측정 (NMR · XRD/XPS · STEM/EELS · EIS · CT) 고르기 |
| Table 4 | 계면 파손 5 과정의 기구 · 신호 · 진단 | 실험 협업 때 '어떤 신호면 어떤 기구' 대조표 |
| Table 5 | 전략 7 개의 목표 · 이득 · 대가 | 도핑 · 코팅 · 계면층 제안서의 '대가' 칸 점검표 |
| Table 6 | 계산 · 분석 방법 8 개의 척도 · 정보 · 한계 | 우리 방법 한계 서술의 일반 틀 (MD 를 '집단' 으로 적은 점은 따르지 않는다) |
| Table 7 | 정량 비교 최소 보고 체크리스트 6 항목 | ★ 문헌값 소환 · 우리 값 비교 때 조건 칸으로 쓴다 + '계산 결과' 행을 우리가 덧붙인다 (§12 ③) |

---

## 10. 비판 — 이 논문의 약한 곳 ★

① **정량 0 — 스스로 요구한 기준을 스스로 지키지 않는다.** 이 리뷰는 '조건을 붙인 정량 비교' 를 핵심 제안으로 내세운다 (§2.3 제목 'Evidence weighting and quantitative comparison' · §10 · Table 7 · Fig. 9). 그러면서 본문에 전도도 · Ea · CCD · ASR 값을 **하나도** 싣지 않았고 조건도 옮기지 않았다. '…were retained wherever available' (p.327) 이라는 문장과 맞지 않는다.

② **인용 덩어리가 문장과 맞지 않는 곳이 많다** (참고문헌 제목 기준 · 원 논문 안 봄).
- p.327: σ = nqμ 문장 뒤 [34]–[40] = Na 고체전지 총론 리뷰 7 편.
- p.330: '산화물 · 황화물 · 할라이드로 분류' 문장 뒤 [41]–[50] = 고분자 · 하이브리드 전해질 10 편.
- p.337: 'in sulfides and other conductors' 문장 뒤 [73]–[80] = NZSP 도핑 · 소결 · 코팅 5 편 + 리뷰 3 편 — 황화물 원 연구 0.
- p.339–340: 'DFT 로 결함 에너지 비교' 문장 뒤 [81]–[88] = NVP 양극 · 강유전 계면 · hydroborate · MD · Si/P 비 등 — DFT 결함 계산 원 연구 0.
- p.335–336: 계면 생성물 문장 뒤 [65]–[72] 에 NZSP 소결 · 전도도 향상 논문 ([68], [69], [72]) 이 섞여 있다.
- 단일 원 연구 [26] (Na 양극 \| 고체전해질 점착 MLIP) 이 병목 동역학 (p.327) · DFT/NEB/MD 일반론 (p.331) · 점착 (p.340) · 다목적 최적화 (p.345) · 척도 잇기 (p.345) 다섯 곳에 쓰였다.
- 많은 인용이 문장 마침표 뒤에 따로 붙어 있다 (예: '[8], [18]. [52], [53], [89], [90]' p.329 · '[5], [25]. [24]' p.336). 나중에 덧붙인 덩어리로 보인다 — 어느 문장을 받치는지 독자가 알 수 없다.

③ **핵심 인과 주장에 근거가 없다.** 'Defects promote sodium penetration through current focusing' (p.332 §5.6) · 기공의 전류 증폭 (§5.5) · 임피던스 진단 규칙 (§6.6) · 되먹임 고리 (§7.4) 가 모두 인용 없이 서술된다 (§6 표).

④ **리뷰의 리뷰에 기댄다.** §1–§7 의 일반론은 대부분 [3]–[19] (리뷰 · 특집) 를 인용한다. 원 연구에서 결과를 옮긴 곳은 [20] · [21] · [24]/[25] · [26] · [22]/[31] 정도다.

⑤ **그림이 기술적으로 부정확하거나 출처가 없다.** Fig. 6 의 이온 채널 (K⁺) · 생물 세포 아이콘 · Fig. 3a 의 화살표 방향 · Fig. 2 의 범례에 없는 원자 · Fig. 4 의 축척 없는 '사진' · Fig. 7b 의 제목 불일치. 10 장 모두 출처 표기가 없다. 우리 발표 · 원고에 재사용하지 않는다.

⑥ **범위 주장과 실제 범위가 다르다.** 초록은 'oxide, NASICON-type, sulfide, halide, polymer and hybrid electrolytes were evaluated' 라고 하지만, 할라이드 · 고분자 · 하이브리드는 Table 2 한 줄씩 · §4.4 한 문장 · 인용 덩어리뿐이고 독립된 절이 없다.

⑦ **Li ↔ Na 이전을 다루지 않는다.** §2.2 는 Li 연구를 '이전이 명시적일 때만' 쓴다고 했지만, 실제로는 Li 와 Na 의 차이 (Na⁺ 가 크다 · p.326) 외에 이전 가능성 논의가 없다. 우리 읽는 목적 (LPSCl 로 옮기기) 에 대한 답은 원문 밖 추론이 된다.

⑧ **방법 재현성이 없다.** 데이터베이스 · 기간 · 건수가 없다 (§4a). '비판적 서술형' 이라고 밝혔으니 정직하긴 하지만, 문헌 선택 편향을 점검할 수 없다.

⑨ **출판 맥락.** 심사 표기 · 접수/수락 날짜 · 발행처 이름이 원문에 없다 (§2 머리). 교신 표지와 메일이 엇갈린다 (§14 ⑥). 인용 무게를 낮게 둔다.

⑩ **좋은 점도 적는다.** Table 7 · §10.3 의 'CCD + 누적 안정 전하' · §11.4 의 '과잉 전해질이 연결성을 부풀린다' · §6.6 의 '처음 값보다 변화' · §6.7 의 '5 조건 · 대가' 는 짧고 정확한 일반 원리다. 원 근거를 다른 데서 찾는다는 전제 아래 점검표로 쓸 만하다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

- **논문이 쓴 분석**: 없음 (리뷰 · 정량 종합 · 메타 분석 0 · 그림은 개념도).
- **도구**: 원문에 없음.
- **우리가 한 것** (이 digest):
  - 첨부 크롭 6 장 (fig_1–6) 을 직접 보고 칸 · 표지 · 범례 · 화살표를 정성 판독했다 (정량 축이 없어 [판독] 수치는 0).
  - fig_7–10 은 본문 PDF 쪽 그림으로 읽었다 (크롭 아님).
  - 표 7 장은 PDF 글 층으로 전사했다 · 줄바꿈 하이픈은 쪽 그림으로 확인했다.
  - 참고문헌 100 편의 연도를 셌다 (§3d) · 인용 덩어리와 문장의 맞음 정도를 **제목**으로 판정했다 (§10 ②) · 소절별 인용 유무를 셌다 (§6).
  - 원 논문 대조는 하지 않았다 (받은 자료 밖).

---

## 12. 적용 인사이트 ★

① **'결함 생성 ≠ 활용' 을 우리 도핑 계산의 기본 점검 항목으로.** 도핑으로 Li 빈자리가 늘었다는 것만으로는 부족하다. 결합 에너지 · 체류 시간으로 '움직이는 빈자리' 인지 보여야 한다 (§7c). 리뷰는 Na · 산화물 맥락의 일반론이고, LPSCl 근거는 따로 세운다.

② **도핑 효과는 비단조로 기대하고 조성 몇 점을 찍는다.** 한 조성 (modelc) 만으로 'Cl-rich 가 낫다' 를 일반화하지 않는다. 리뷰의 '최대점은 구조 · 화학 증거로' (p.337) 를 따라 RDF · 점유 분석을 같이 둔다.

③ **Table 7 을 litdb 소환 칸으로 쓰고 '계산 결과' 행을 덧붙인다.** 실험 값 소환 때는 Table 7 의 필드 (온도 · 밀도 · 두께 · 결정립계 분리 · 맞춤식 · 압력 · 파손 기준) 를 칸으로 둔다. 우리 쪽에는 Table 7 에 없는 행을 더한다: 범함수 · 셀 크기/원자 수 · 무질서 처리 · MD 시간 · MSD 구간 · 시드 수 · 자기/집단 구분 · Arrhenius 맞춤 대상 (D 인지 σT 인지).

④ **'열역학 창 ≠ 실제 창' 을 우리 ESW 표기 규칙과 같은 방향의 일반론으로만 쓴다.** 우리 onset 은 층① (분해 onset) 이다. 이 리뷰를 근거로 인용하지 않는다 (인용 없음).

⑤ **음극 계면층: NaCl-rich [20] → LiCl 은 '같은 계열' 까지만.** 원 논문 [20] (Na₂.₈₅Sb₀.₉₅W₀.₀₅S₃.₉Cl₀.₁) 과 [21] 을 litdb 에 넣어 조건 · 기구를 직접 확인하기 전에는 Li\|LPSCl 의 LiCl 보호 주장에 쓰지 않는다.

⑥ **계면 5 조건 · '하나로 다 못 한다' 를 Ag–C 같은 중간층 논의의 점검표로.** 'compliant layers may conduct electrons' (p.334) — 전자 전도 중간층의 대가를 적는 칸.

⑦ **MLIP 점착 [26] 은 방법 대조 후보.** 우리 MLIP 계면 계산과 같은 방향의 원 연구이므로, 원 논문을 litdb 에 넣어 MLIP 종류 · 계면 모델 · 검증 방식을 비교한다.

---

## 13. 인용 가능 문장

### 13a. 원문 그대로 (영어 · 인쇄 쪽) — 일반론 인용용 · 원 근거 아님

1. "This review examines how crystal structure, defects, microstructure and solid–solid interfaces jointly determine ion transport and failure in solid-state sodium batteries, focusing on the gap between high bulk electrolyte conductivity and stable cell operation." (p.325, Abstract)
2. "Defect engineering can increase ionic transport but may promote chemical instability or current focusing, and interface modification can reduce parasitic reactions yet add ion-transfer resistance." (p.325, Abstract)
3. "Many studies report high bulk conductivity without equivalent full-cell gains, because grain boundaries, porosity, microcracks, reaction layers, space-charge regions and contact loss add resistance not captured by bulk values." (p.326)
4. "The task is to control defect type, distribution and energetics, not simply to maximize defect number [3], [18]." (p.326)
5. "PRISMA 2020 guidance informed transparency principles, but no formal systematic-review flow or screening count is claimed because this is a critical narrative review [28], [29]." (p.326)
6. "Lithium-only studies were used only for general methodology when transferability to sodium was explicit." (p.326)
7. "Evidence was weighted by measurement strength: atomistic calculations identify plausible mechanisms, ex situ characterization establishes structural or chemical states, operando measurements show temporal evolution, symmetric cells isolate interface processes, and full cells give the strongest test of practical relevance." (p.326–327)
8. "A low Ea alone is not a quality measure, since few mobile carriers can still give modest conductivity." (p.327)
9. "Lattice dynamics matter as much as static bottleneck size, because vibrations can transiently widen bottlenecks and lower effective barriers; structurally similar materials can therefore transport differently." (p.327)
10. "Formation energy governs defect generation, whereas the migration barrier governs participation in long-range transport" (p.327)
11. "Critical current density (CCD), the current tolerated before unstable deposition or shorting, is not an intrinsic constant" (p.328)
12. "Selection by conductivity alone overlooks the failure mechanisms that set lifetime." (p.328)
13. "Because high conductivity does not guarantee stability against sodium metal, recent NASICON work uses coatings, modified surfaces and controlled processing to limit interfacial reactions and impedance growth [14]." (p.329)
14. "so fresh-sample conductivity may not describe transport through the interphase formed in a cell [8], [18]." (p.330)
15. "Grain boundaries, contact resistance, interphases, space-charge layers, voids, electrode tortuosity and non-uniform current separate isolated-electrolyte conductivity from assembled-cell resistance, so similar bulk conductivities can yield very different polarization." (p.330)
16. "Defect creation differs from defect utilization: strong association can immobilize vacancies, whereas moderate concentrations on a connected sublattice may conduct efficiently." (p.331)
17. "Calculations are most informative when linked to measured conductivity, activation energy, spectroscopic coordination or NMR self-diffusion." (p.332)
18. "Defects promote sodium penetration through current focusing: a pore, crack or distinct grain boundary changes local resistance, concentrating current, and where sodium flux exceeds the local deposition capacity, metal can accumulate and enter the defect." (p.332 · 인용 없음)
19. "Because asperities carry most of the load, true contact area can be far smaller than geometric area." (p.333)
20. "Interface engineering must simultaneously sustain Na⁺ transport, suppress electronic transport and preserve contact; improving only one can mislead." (p.333)
21. "Practical stability windows differ from thermodynamic ones because kinetics and passivation control the observed interface; limited initial decomposition may form a stable passivating layer." (p.334 · 인용 없음)
22. "For sulfide electrolytes, a NaCl-rich interphase has been shown to improve stability against sodium metal [20]." (p.334)
23. "Impedance evolution is more informative than initial impedance: gradual growth suggests interphase growth or contact loss, while abrupt growth suggests cracking, delamination or a new reaction pathway" (p.334 · 인용 없음)
24. "No single strategy achieves all five: coatings may add resistance, compliant layers may conduct electrons, and conductive interfaces may still react with sodium." (p.334)
25. "A useful interface becomes self-limiting early in cycling." (p.336)
26. "Failure is best viewed as feedback: heterogeneity concentrates current, altering sodium activity and reactions; new interphases change transport and mechanics; stress or contact loss further concentrates current." (p.336 · 인용 없음)
27. "Doping effects are often non-monotonic: dopants may create useful vacancies at low levels but trap them, increase disorder or form secondary phases at higher levels." (p.337)
28. "Coatings, including oxides, phosphates, halides, sulfides, polymers and composites, must be stable over the relevant potential range and sufficiently Na⁺-conductive not to dominate resistance." (p.338)
29. "NaCl-rich reaction-derived interphases can stabilize sulfide electrolytes against sodium metal, showing that controlled reactivity can create protective transport layers [20]." (p.338)
30. "Machine-learning interatomic potentials have enabled screening of cathode/solid-electrolyte adhesion and identified anion repulsion, lattice distortion and reconstruction as sources of poor contact [26]." (p.340)
31. "Computed descriptors are valuable only when linked to experiments: migration barriers to measured activation energies or diffusion coefficients, and adhesion energies to contact retention, fracture or impedance growth." (p.340)
32. "Models simplify reality: DFT interfaces are small, defect-poor and periodic; MD is limited by timescale and potential accuracy; continuum models depend on assumed parameters." (p.340)
33. "CCD should be accompanied by cumulative stable charge, because peak current alone can hide short-lived tolerance" (p.342)
34. "Preventing sodium penetration requires more than a harder electrolyte: rigid materials can fail at flaws, while compliant ones may preserve contact." (p.345)
35. "…since excess electrolyte can artificially improve ionic connectivity at the expense of energy density." (p.345)
36. "Laboratory cells often depend on controlled powders, polished interfaces and high pressure." (p.345)
37. "Defect engineering can increase mobile-carrier concentration or lower migration barriers, but excessive disorder, defect association, secondary phases and electronic leakage may offset these gains, while pores, cracks and grain boundaries interrupt transport and concentrate current." (p.346)

### 13b. 우리 영문 초안 (랩 표기 · 이 리뷰를 근거로 쓰지 않는 형태)
- "A recent narrative review on solid-state sodium batteries frames conductivity, interfacial stability and mechanical integrity as coupled descriptors and proposes a minimum reporting checklist; we adopt its reporting fields for literature comparison but cite primary studies for any mechanistic claim." (Sagagi et al., 2026 — 틀만 인용)
- "Following the distinction between defect creation and defect utilization, we do not equate a higher Li-vacancy content with faster transport without diffusion-coefficient evidence." (원리 표현 · 근거는 우리 계산)

---

## 14. 주의 / 한계 (인용 규율) — 원문 내부 불일치 포함

**인용 규율**
- 이 리뷰는 **정량 값의 출처가 될 수 없다** (본문에 값 0). 'ms cm⁻¹ at RT' (p.329) 도 화합물 · 조건이 없으므로 소환값으로 쓰지 않는다.
- 일반 원리를 인용할 때는 이 리뷰를 '틀 · 체크리스트' 로만 쓰고, 기구 주장에는 원 논문을 인용한다.
- 근거 분류 (§0 Q5 · §6 · §10 ②) 는 **참고문헌 제목 판정**이다. 원 논문을 보지 않았다.
- Na 계 원리를 Li 아지로다이트로 옮긴 것은 모두 **우리 추론**이다 (원문에 LPSCl 없음).

**원문 내부 불일치** (확인한 대조)
① **본문 ↔ 그림 번호**: §3.1 'the multiscale transport picture is illustrated in Fig. 2' (p.327) ↔ Fig. 2 캡션 'Schematic representations of crystal frameworks and Na⁺ transport pathways in major solid-electrolyte families' (p.330). 다중 척도 그림은 Fig. 1 (캡션 'Multiscale framework…', p.328) 이다.
② **본문 ↔ 그림 내용**: §6.1 'These interfacial processes are summarized in Fig. 4' (p.333) ↔ Fig. 4 는 점결함 · 결정립계 · 기공/균열 · 계면 네 칸 중 계면이 한 칸이다. 계면 과정 넷 (화학 분해 · 공간 전하 · 접촉 손실 · 덴드라이트) 은 Fig. 5 에 있다.
③ **캡션 ↔ 그림 칸**: Fig. 4 캡션 '…defects, grain boundaries, porosity, and microstructure…' ↔ 넷째 칸 제목 'Interfaces' (p.335).
④ **캡션 ↔ 그림 노드**: Fig. 6 캡션 'Coupled chemical, electrochemical, mechanical and electronic pathways' ↔ 그림 다섯 노드에 전자 (누설) 노드가 없다. 'Modified ion transport' 아이콘에 전지와 관계없는 K⁺ 표지가 있다 (p.337 · 크롭 직접 봄).
⑤ **그림 제목 ↔ 내용 · 같은 양의 이름 엇갈림**: Fig. 7b 제목 'Space-charge layer' ↔ 목록 = 코팅 · 인공 계면층 · 조성 경사 · 기계 완충 (p.339 · 쪽 그림으로 봄). 또 MD 가 주는 확산을 Table 1 (p.329) · §9.2 (p.340) 은 'self-diffusion', §5.3 (p.331) · Table 6 (p.341) 은 'collective diffusion' 이라고 부른다 — 둘은 같은 양이 아니다 (Table 1 이 직접 'Not identical to collective conductivity' 라고 적는다).
⑥ **저자 정보**: 교신 표지 (\*) 는 Sagagi (p.325) 에 붙었는데, 교신 메일 계정명은 'alihuzaifahsaleh' 다 (p.325). 원문은 어느 저자의 메일인지 밝히지 않으므로 오기로 단정하지 않는다. 저자 이름 표기가 머리와 기여 칸에서 다르다: 'Abdul'aziz Muhammad Usman' ↔ 'Abdulaziz Usman' · 'Ibrahim ibrahim Sadiq' ↔ 'Ibrahim Ibrahim Sadiq' (p.325 ↔ p.347).
⑦ **방법 서술 ↔ 본문**: §2.3 'Reported temperature, pressure, thickness, density, loading and cycling protocol were retained wherever available' (p.327) ↔ 본문 · 표 어디에도 조건 · 값이 없다. 초록의 범위 ('halide, polymer and hybrid electrolytes were evaluated') ↔ 해당 독립 절 없음.
⑧ **그림 ↔ 본문 방향 (정성 판독)**: Fig. 3a 화살촉이 빈자리에서 Na⁺ 쪽을 가리킨다 ↔ §3.3 'Na⁺ hops into neighboring vacancies' (p.327). 빈자리 이동 방향으로 읽으면 일치한다.
⑨ **참고문헌 표기 꼴 [미확인]**: [21] 의 'art. no. e5003701 · doi: 10.1002/anie.5003701' 은 같은 목록의 다른 Wiley 항목 (예: [41] '10.1002/anie.202319427' · [59] 'e06260 / 10.1002/aenm.202506260') 과 DOI 꼴이 다르다. 원문 오기인지는 확인하지 못했다 (검색 안 함).

**우리 판독의 한계**
- fig_7–10 은 크롭이 아니라 쪽 그림으로 봤다 — 작은 글자 (Fig. 8 의 색 막대 표지) 는 읽지 못했다.
- 그림 판독은 모두 정성이다 (정량 축 없음).

---

## 15. 기법 용어 미니사전 (원문 용어 · 원문 뜻)

- **CCD (critical current density)**: 'the current tolerated before unstable deposition or shorting' — 고유 상수가 아니며 두께 · 밀도 · 표면 · 압력 · 온도 · 규약 · 파손 기준에 따라 달라진다 (p.328).
- **ASR (area-specific resistance)**: 전극 \| 전해질 수송 장벽 · EIS 로 잼 · 압력 · 면적 · 컨디셔닝에 의존 (Table 1).
- **EIS**: 임피던스 분광 — 벌크 · 결정립계 · 계면 저항 분리 (Table 1 · Table 4 · §10.2 '등가 회로 방법을 밝힐 것').
- **PFG-NMR**: 펄스 장 기울기 NMR — 자기확산 D 측정 (Table 1).
- **NASICON**: Na super-ionic conductor — 'corner-sharing polyhedral framework creates interconnected sodium sites' (p.329) · 예 Na₃Zr₂Si₂PO₁₂.
- **β/β″-alumina**: Na⁺ 가 스피넬 블록 사이 전도 평면을 따라 움직이는 산화물 (Fig. 2d).
- **Vacancy / interstitial / interstitialcy mechanism**: 빈자리로 도약 · 틈새 자리 사이 도약 · 틈새 이온이 격자 이온을 밀어내는 협동 도약 (Fig. 3).
- **Aliovalent substitution**: 원자가가 다른 이온으로 치환 → 빈자리 · 틈새 · 산화수 변화로 전하 보상 (p.331).
- **Defect association / complex**: 빈자리가 도펀트 등과 묶여 움직이지 못하는 상태 — '생성 ≠ 활용' 의 원인 (p.331).
- **Space-charge layer**: 계면에서 Na⁺ 가 고갈 · 축적되어 생기는 전하층 — 'Space-charge regions deplete mobile Na⁺' (Fig. 5b · Table 4).
- **SEI / CEI**: 음극 · 양극 쪽 계면층 (solid-electrolyte interphase · cathode–electrolyte interphase) — 좋은 SEI 는 전자를 막고 Na⁺ 를 통과시키며 일찍 자기 제한된다 (p.336).
- **Current focusing**: 접촉 · 계면층 두께 · 결정립계 저항 · 표면 화학의 불균일이 국소 전류를 몰리게 하는 것 (p.336) · Na 침투의 출발 (p.332).
- **Tortuosity**: 이온 경로의 굴곡도 — 기공 · 미세균열 · 전해질 부족이 키운다 (Fig. 4 · p.334).
- **Percolation**: 복합 전극에서 활물질 · 전해질 · 전자 망이 이어지는 것 (§6.5).
- **NEB (nudged elastic band)**: 도약 경로 · 장벽 계산 (p.331).
- **MLIP (machine-learning interatomic potential)**: 기계학습 원자간 퍼텐셜 — 점착 선별에 쓰였다 [26] (p.340).
- **PRISMA 2020**: 체계적 문헌 검토 보고 지침 [28], [29] — 이 리뷰는 '투명성 원칙' 만 참고했다고 밝힌다 (p.326).
- (원문 용어 아님 · 우리 보충) **Haven 비**: 자기확산 D 로 계산한 전도도와 실측 (집단) 전도도의 비 — 리뷰 Table 1 의 'Not identical to collective conductivity' 를 정량화하는 양.

---

## 16. 원 논문으로 거슬러 올라갈 참고문헌 (다음 배치 후보 · 메인 세션 판단)

> 서지는 원문 참고문헌 쪽에 적힌 그대로다 (권 · 쪽 · 연도는 p.347–356 쪽 그림과 대조함). 내용 설명은 **제목에서 읽은 것**이다.

| 우선 | 번호 | 서지 (원문 그대로 요약) | 왜 (우리 축) |
|---|---|---|---|
| ★1 | [20] | Z. Feng, L. Zhu, E. Qin, Z. Weng, J. Wu, Y. Li, X. Yao, 'NaCl interphase enables stable Na₂.₈₅Sb₀.₉₅W₀.₀₅S₃.₉Cl₀.₁-based all-solid-state sodium batteries,' *Chem. Sci.* 17, 6773–6781, 2026, doi 10.1039/D5SC09154C | Cl 함유 황화물의 알칼리 할로겐화물 계면층 — LiCl (Li\|LPSCl) 대조 (산화 · 환원 축 · 계면) |
| ★2 | [26] | W. Shin, K. Min, 'Machine learning interatomic potential enables interface-level insights into cathode/solid electrolyte adhesion in sodium-ion batteries,' *J. Energy Storage* 154 (pt. B), 121104, 2026, doi 10.1016/j.est.2026.121104 | MLIP 계면 점착 방법 대조 (우리 MLIP 계면 작업) |
| ★3 | [21] | L. Xiang et al., 'Transforming interfacial reactivity into stability for durable high-current solid-state sodium batteries,' *Angew. Chem. Int. Ed.* 65, e5003701, 2026, doi 10.1002/anie.5003701 (DOI 꼴 [미확인] · §14 ⑨) | 반응 유도 기능 계면 — 계면층 설계 원리 |
| 4 | [62] | V. Lacivita, Y. Wang, S.-H. Bo, G. Ceder, 'Ab initio investigation of the stability of electrolyte/electrode interfaces in all-solid-state Na batteries,' *J. Mater. Chem. A* 7, 8144–8155, 2019, doi 10.1039/C8TA10498K | 제일원리 계면 안정성 — 우리 grand-potential 방법 대조 |
| 5 | [63] | H. Tang, Z. Deng, Z. Lin et al., 'Probing solid–solid interfacial reactions in all-solid-state sodium-ion batteries with first-principles calculations,' *Chem. Mater.* 30, 163–173, 2018, doi 10.1021/acs.chemmater.7b04096 | 같은 이유 · 카드 있음 `tang2018_solid_solid_interface_reactions_na_assb_first_principles_three_approaches` |
| 6 | [24] | Z. Gao, Y. Bai, J. Feng et al., 'Controlling sodium dendrite growth via grain boundaries in Na₃Zr₂Si₂PO₁₂ electrolyte,' *Adv. Energy Mater.* 14, 2304488, 2024, doi 10.1002/aenm.202304488 | 결정립계 ↔ 침투 (기계 · DEM 축) |
| 7 | [25] | S. Yang, N. Li, E. Zhao et al., 'Imaging dendrite growth in solid-state sodium batteries using fluorescence tomography technology,' *Sci. Adv.* 10, eadr0676, 2024, doi 10.1126/sciadv.adr0676 | 결함 ↔ 덴드라이트 관찰 근거 |
| 8 | [59] | Y. Zhang, W. Wang, J. Ju, S. Zhang et al., 'Addressing electro-chemo-mechanical coupling failure at the sodium\|Na₃PS₄ interface towards durable all-solid-state sodium metal batteries,' *Adv. Energy Mater.* 16(10), e06260, 2026, doi 10.1002/aenm.202506260 | 황화물 \| 금속 전기화학-기계 결합 (기계 축) |
| 9 | [54] | S. Wenzel et al., 'Interfacial reactivity benchmarking of the sodium ion conductors Na₃PS₄ and sodium β-alumina…,' *ACS Appl. Mater. Interfaces* 8(41), 28216–28224, 2016, doi 10.1021/acsami.6b10119 | 황화물 계면 반응성 기준 |
| 10 | [87] | J. Schuett, S. Neitzel-Grieshammer, S. Takimoto, R. Kobayashi, M. Nakayama, 'A comprehensive exploration of Na⁺ ion transport in NaSICONs using molecular dynamics simulations,' *RSC Adv.* 15, 18224–18236, 2025, doi 10.1039/D5RA01549A | MD 수송 방법 대조 (자기 · 집단 구분 확인) |
| 참고 | [30] | M. Kimura, K.-T. Tseng, J. Wolfenstine, J. Sakamoto, 'The use of hot-pressing to reduce grain boundary resistance in NASICON of nominal composition Na₃Zr₂Si₂PO₁₂,' *Solid State Ionics* 411, 116561, 2024, doi 10.1016/j.ssi.2024.116561 | 'J. Sakamoto' 공저 원 연구 (동일인 여부 원문으로 미확정) — 결정립계 공정 |

litdb 안의 다른 카드와 겹치는지는 이번 실행에서 INDEX 를 못 봐 확인하지 못했다.

<!-- 끝 보고
slug: sagagi2026_na_ssb_defect_interface_engineering_review
크롭: 17 장 (그림 10 + 표 7) — 본 것 6 (fig_1–fig_6 첨부) / 안 본 것 11 (fig_7–fig_10 = 크기 상한 · 내용은 본문 PDF 쪽 그림으로 봄 (크롭 아님) · tab_1–tab_7 = PDF 글 층으로 읽음). 정량 그림 0 — 10 장 모두 개념도.
핵심 값: ① 본문 전체에 소환할 물성 수치 0 (전도도 · Ea · CCD · ASR · 창 · 두께 모두 없음) ② 유일한 크기 표현 'millisiemens-per-centimeter conductivity at room temperature' (p.329 · Na₃PS₄ 계 · Na₁₁Sn₂PS₁₂ 계 일부 · 화합물별 값 · 조건 없음) ③ 참고문헌 100 편 중 2025–2026 = 35 편 · §3–§11 소절 51 개 중 인용 없는 소절 18 개 [카드 산술].
원문 내부 불일치: (1) §3.1 이 Fig. 2 를 'multiscale transport picture' 라 부르나 Fig. 2 = 계열별 결정 골격 (다중 척도는 Fig. 1) · (2) §6.1 'interfacial processes … Fig. 4' ↔ 계면 과정 넷은 Fig. 5 · (3) Fig. 4 캡션 'microstructure' ↔ 넷째 칸 'Interfaces' · (4) Fig. 6 캡션 'electronic pathways' ↔ 전자 노드 없음 + K⁺ 이온 채널 · 생물 세포 아이콘 · (5) Fig. 7b 제목 'Space-charge layer' ↔ 내용 = 코팅 · 계면층 전략 · MD 를 Table 1/§9.2 는 자기확산, §5.3/Table 6 은 집단 확산으로 부름 · (6) 교신 표지 (*) Sagagi ↔ 교신 메일 계정명 'alihuzaifahsaleh' · 저자 이름 표기 2 곳 다름 · (7) §2.3 '조건을 남겼다' ↔ 본문 조건 · 값 0 · 초록 범위 ↔ 할라이드/고분자/하이브리드 독립 절 없음 · (8) Fig. 3a 화살표 방향 ↔ §3.3 이온 도약 방향 (정성).
남은 [미확인]: 검색 데이터베이스 · 기간 · 건수 (원문에 없음) · 심사 여부 · 발행처 이름 (원문 표기 없음) · ref [21] DOI 꼴 · 그림 출처 (10 장 모두 표기 없음) · Fig. 8 색 막대 작은 글자.
못 한 것: 원 논문 (참고문헌) 대조 0 — 근거 분류 · 인용 덩어리 판정은 제목 기준 · talks 인입 대기열 grep · INDEX/comparison/properties 반영 · git.
INDEX 행 제안: | sagagi2026_na_ssb_defect_interface_engineering_review | Na 고체전지 결함·계면 공학 서술형 리뷰 (IJMRS 2(4) 325–356, 2026-11-24 발행 · 심사 표기 없음) · 원자료·계산·정량 값 0 · 개념도 10 · 정성 표 7 · 쓸 것 = Table 7 보고 체크리스트 + 일반 원리 (결함 생성≠활용 · 도핑 비단조 · 계면 5조건 · 임피던스 변화 진단) · Li 황화물 이전은 원문 밖 · 원 논문 후보 [20] NaCl 계면 · [26] MLIP 점착 · 인용 근거 약함 (인용 덩어리 불일치) | ✅ |  — Jeff Sakamoto 비저자 (ref [30] 에만 'J. Sakamoto') → 🏷 없음.
comparison_vs_ours: 없음 (값 0 · 물성 4축 표에 넣을 행 없음). 넣는다면 §A 이온 축 주석 한 줄 — 'MD 자기확산 D ≠ 집단 전도 (리뷰 Table 1 일반론 · 같은 리뷰가 MD 를 집단 확산으로도 불러 근거로는 약함 · Haven 비 계산 제안)'.
-->
