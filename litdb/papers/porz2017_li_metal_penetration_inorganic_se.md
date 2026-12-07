<!-- digest 표준 양식 (paper-level STANDALONE) — digest 2026-12-07 · Claude API (litdb-curator 절차) · 단일 호출 (파일 · 명령 · 인터넷 없음).
     공유 표 (INDEX · comparison · properties · talk) 와 git 은 메인 세션이 한다.
     그림 크롭 12 장 = 본문 그림 10 + SI 그림 2 · 표 0 (원문에 표가 없다). 전부 실행기의 tools/litdb/extract_figures.py 가 잘랐고 손 크롭은 없다.
     첨부로 본 그림 (크롭을 직접 봄) 3 장: Fig. 1 · Fig. 2 · Fig. 4.
     안 본 그림 (크롭 미첨부 · 사유 = 크기 상한 6 MB) 9 장: Fig. 3 · Fig. 5 · Fig. 6 · Fig. 7 · Fig. 8 · Fig. 9 · Fig. 10 · Fig. S1 · Fig. S2.
       → 이 9 장의 값은 캡션 · 본문 글과 document 블록의 쪽 그림 (본문 p.4–10 · SI p.2–3) 에서 읽었다. 그렇게 읽은 값에는 '쪽 그림으로 봄 (크롭 아님)' 을 붙였다.
         정량 그래프 (Fig. 8a–c · Fig. 10 · Fig. S1 · Fig. S2) 는 쪽 그림 해상도로 읽어서 판독 오차를 크게 잡았다. 크롭으로 다시 볼 것 (§14).
     Video S1 (부속 '9. Sup2) …mp4') 은 안 봤다. API 는 영상을 볼 수 없다. 본문 p.6 의 설명 한 문장만 옮겼다 (SI PDF 에는 영상 설명이 없다).
     쪽 표기: 본문 PDF 쪽 = 인쇄 쪽 (1701003 (n of 12)). SI PDF p.1 = 표지 (번호 없음), SI PDF p.2–4 = 인쇄 1–3 → digest 의 'SI p.n' 은 PDF 쪽이다.
     우리 수치 (W · γ · 탄성 · 전도도) 는 싣지 않는다. 위치 (파일 경로) 만 적는다. 문헌 수치는 모두 소환값이다. -->

# Mechanism of Lithium Metal Penetration through Inorganic Solid Electrolytes — Porz et al. (*Adv. Energy Mater.* **2017**, 7, 1701003)

> slug `porz2017_li_metal_penetration_inorganic_se` · DOI `10.1002/aenm.201701003` · type `exp + 해석 연속체 모형 (마찰 구속 Li 필라멘트 응력식 · 선형 탄성 파괴역학 그리피스 판정) · 원자 단위 계산 0` · PDF `litdb/inbox/batch_fracture/9. Mechanism of lithium metal penetration through inorganic solid electrolytes.pdf` (본문 12 pp = 1701003 (1–12 of 12)) + `litdb/inbox/batch_fracture/9. Sup) Mechanism of lithium metal penetration through inorganic solid electrolytes.pdf` (SI 4 pp · p.1 표지 · `Fig. S1`–`S2` · SI 참고문헌 2) + 영상 `9. Sup2) Mechanism of lithium metal penetration through inorganic solid electrolytes.mp4` (= Video S1 · 안 봄) · digested `2026-12-07` · status ✅ (메인 세션 대조 전) · 태그 **[외부]** · 분류 🔨 취성 파괴 · 벽개 · 입계 분리 (W_ad 갈래)
> elements: Li, P, S, La, Zr, Ta, O
> methods: —  (목록 기법 해당 없음. 실험 = 정전류 Li 도금 · in situ 광학 현미경 · SEM (SE/BSE) · AFM · 레이저 주사 현미경 · EIS · XRD. 모형 = 해석적 마찰 필라멘트 응력식 + LEFM (Griffith). 원자 단위 계산 0)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-07 · 메인 세션 대조 2026-12-07 — 숫자 (인쇄 줄) 38/53 — 나머지 = 흠 크기별 산술 4 + 그림 축 · 라벨 11 · 뜻 대조는 안 함

> **저자**: Lukas Porz (1, 2) · Tushar Swamy (3) · Brian W. Sheldon (4) · Daniel Rettenwander (1) · Till Frömling (5) · Henry L. Thaman (1) · Stefan Berendts (6) · Reinhard Uecker (7) · W. Craig Carter (1) · Yet-Ming Chiang\* (1)
> 소속 (원문 표기 그대로): 1 = Department of Material Science and Engineering, Massachusetts Institute of Technology · 2 = Institute of Materials Science, Technische Universität Darmstadt · 3 = Department of Mechanical Engineering, MIT · 4 = School of Engineering, Brown University · 5 = Institute of Material Science, Technische Universität Darmstadt · 6 = Department of Chemistry, Technische Universität Berlin · 7 = Leibniz Institute for Crystal Growth (IKZ), Berlin.
> 교신 = Y.-M. Chiang (ychiang@mit.edu). L. Porz 와 T. Swamy 는 공동 1 저자다 ('contributed equally' · p.11). 이해충돌 없음 (p.11).
> 접수 2017-04-11 · 수정 2017-05-10 · 온라인 2017-07-06 (p.11). 7 권 20 호 (쪽 가장자리 내려받기 띠의 '16146840, 2017, 20').
> 자금: U.S. DOE Office of Basic Energy Science, Award DE-SC0002633 (J. Vetrano) · B.W.S. 추가 지원 DE-FG02-10ER46771 · D.R. Austrian Science Fund (P 30660-N36) · MIT Nanomechanical Technology Laboratory (A. Schwartzman) 시설 사용.
> 키워드: critical current density, defects, dendrites, Li-ion batteries, solid electrolytes. 본문 머리 분야 띠는 'Lithium-Ion Batteries' (p.1).
> SI p.2 저자 줄은 'Harry Thaman' 이다. 본문과 SI 표지는 'Henry L. Thaman' 이다 (§14 불일치 ⑩).
> Jeff Sakamoto 는 저자가 아니다. 참고문헌 [26] · [33] · [34] · [54] 에만 나온다.
>
> **계보 (원문이 스스로 밝힌 것만)**
> - 같은 그룹 선행 = [45] F. P. McGrogan, T. Swamy, … Y.-M. Chiang, K. J. Van Vliet, *Adv. Energy Mater.* 2017, 7, 1602011. glassy LPS 의 K_IC 0.23 MPa m^½ · 이온전도도 0.3 mS cm⁻¹ · 비정질 XRD 의 출처다.
> - 같은 그룹 선행 = [44] 무산소 이송 상자 (K. Simon, L. Porz, T. Swamy, Y. Chiang, A. Slocum, Open Science Framework, https://osf.io/2bnjs).
> - 시험하는 가설 = [34] Sharafi et al. 2016 의 '임계 전류밀도' 제안, [21,22] Monroe–Newman 전단 탄성률 기준.
> - 기전의 선례 = 1970–80 년대 Na 이온 고체 전해질의 단락 문헌 [35]–[42] ('molten sodium metal plating into cracks').
>
> litdb 안의 인용 · 피인용 카드: 이 호출에서는 다른 digest 를 볼 수 없다. 메인 세션이 INDEX 로 잇는다 (§16 에 후보 참고문헌을 원문 표기대로 적었다).
> 🎤 관련 발표: 이 호출에서 `litdb/talks/*` 를 볼 수 없다. 메인 세션이 인입 대기열을 grep 한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

읽는 목적 ([F]): Griffith 관점의 Li 금속 침투.
- 흠 크기 · 균열 끝 압력 · 임계 전류밀도 식 · 시편과 표면 흠 · K_IC 값의 출처를 모은다.
- 【분류】 '🔨 취성 파괴 · 벽개 · 입계 분리' 절. 원문 값은 모두 **실측 K_IC (문헌 인용) 부류** 다. DFT · MLIP 의 2γ · W_sep · W_ad 는 원문에 **없다**. 두 부류를 같은 줄에 두지 않는다.

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **Q1 흠 크기 — 시편별 표면 흠 (최대 흠)** | **glassy LPS** 갓 벽개 면: 'mirror-like finish' · 관측 흠 없음 ('most defect-free surface').<br>**glassy LPS** 다이아몬드 긁힘: 흠 깊이 **≈25 µm** (laser scanning microscopy).<br>**단결정 LLZTO 400 grit**: rms **200 nm** · SEM 특징 **≈10 µm** 규모 · 최대 흠 **30–50 µm 가정** (근거: ANSI 400 grit D50 **22 µm**, 문헌 [48] '최대 손상 깊이 = 평균 입경의 1–수 배').<br>**단결정 LLZTO 50 nm 연마**: rms **4 nm** · 연마 흠 폭 **≈0.4 µm** ('but possibly deeper') · 최대 흠 **0.4–1 µm 가정**.<br>**β-Li₃PS₄** (700 MPa 냉간 압축): 표면 **≈200 nm** 규모 기공/균열 (SEM, Fig. 6e) · 깊이 **≈1 µm 가정** · 'continuous multigrain junctions' 가능성 언급.<br>**다결정 LLZTO** 의 흠: **원문에 없음** | [인쇄] p.2 · p.3 · Fig. 3 캡션 (p.4) · Fig. 6 캡션 (p.6) · p.10.<br>다결정 LLZTO 흠 = [미확인] |
| **Q2 균열 끝 압력** | Eq. 1–3: 필라멘트 안 축 응력 σ_xx = σ_o e^(−2µν x / h). 끝 (x = 0) 에서 최대이고 뒤로 지수 감쇠한다.<br>특성 길이 λ ≈ h/2µν = **1 µm** (h **≈300 nm** · µ **0.5** · ν **0.3**, 앞 둘은 '관측', 뒤 둘은 'typical values').<br>Eq. 4: 열역학 상한 σ_o,max ≅ −(F/V_m^Li)·ΔΦ, V_m^Li = **13 cm³ mol⁻¹**. 예: ΔΦ = **10 mV → σ_o,max ≈ 75 MPa**.<br>glassy LPS 25 µm 흠의 균열 진전 응력 **>25 MPa** (Eq. 5 산술로는 23 MPa — §14 ④).<br>Li 항복 강도 **0.5 MPa** [46] 와 대비된다. 정수압 한계라 편차 응력이 0 이고 Li 소성 흐름은 무관하다 (p.10) | [인쇄] p.9 Eq. 1–4 · p.10.<br>[카드 산술] F/V_m = 96485 / 13×10⁻⁶ = **7.42 MPa mV⁻¹** |
| **Q3 임계 전류밀도 식** | **닫힌 꼴 CCD 식은 원문에 없음.**<br>원문이 주는 것은 '임계 **과전압** ↔ 흠 크기' (Eq. 4 + Eq. 5 → Fig. 10) 뿐이다. 과전압 ↔ 전류밀도를 잇는 관계 (계면 저항 · 전달 계수 · Butler–Volmer) 는 없다. 연결은 정성적이다 ('above a critical current density, the Li plating overpotentials … reach values sufficiently large', p.10).<br>**실측 임계 전류**:<br>· 단결정 LLZTO 계단 시험 (0.01 → 5 mA cm⁻², 15 min/단계) 에서 13 셀 모두 **1 또는 5 mA cm⁻²** 단계에 단락.<br>· 전류 경사 시 음의 편차 **≈9 · ≈15 µA** (어느 쪽이 어느 물질인지 본문 ↔ 캡션 뒤바뀜, §14 ①).<br>· ±2 µA 순환에서 **7 번째 사이클 (14 h)** 에 단락.<br>glassy LPS · β-Li₃PS₄ 의 계단 CCD 값은 **원문에 없음** (p.2 는 '계단 시험으로 정했다' 고만 씀) | [인쇄] p.4 · p.7 · p.8 · p.10.<br>[카드 산술] Eq. 4 + 5 결합: **ΔΦ_c = V_m K_IC / (F γ √(πa))** → LPS 15.6 mV·(a/1 µm)^−½ · LLZTO 84.8 mV·(a/1 µm)^−½ |
| **Q4 시편** | ① amorphous 70/30 mol% Li₂S–P₂S₅ (glassy LPS)<br>② 다결정 β-Li₃PS₄<br>③ 다결정 Li₆La₃ZrTaO₁₂ (LLZTO)<br>④ 단결정 LLZTO (Czochralski)<br>**LLZO (무도핑 · Al 도핑) 는 시편이 아니다.** K_IC 1.25 의 출처 [54] 'polycrystalline LLZO' 와 형태 비교 문헌 [26] 'Al-doped LLZO' 로만 나온다.<br>**LLTO 는 원문에 없음** | [인쇄] p.1 초록 · p.2 · p.10–11 |
| **Q5 K_IC 값의 출처** | glassy LPS **≈0.23 MPa m^½** ← [45] McGrogan et al. 2017 (같은 그룹). p.6 에서는 [46] 으로 잘못 달렸다 (§14 ⑤).<br>polycrystalline LLZO **≈1.25 MPa m^½** ← [54] Wolfenstine et al., *Mater. Lett.* 2013, 96, 117.<br>형상 계수 **γ = 1.12** ('From theory', 출처 없음).<br>**β-Li₃PS₄ · 단결정 LLZTO 의 K_IC 는 원문에 없음.** 산술을 되짚으면 β-Li₃PS₄ 에는 glassy LPS 값을, 단결정 LLZTO 에는 다결정 LLZO 값을 그대로 썼다 (16 mV · 12–16 mV · 135–85 mV 가 그렇게 맞는다).<br>두 K_IC 의 측정법은 **원문에 없음** (원 논문 [45] · [54] 확인 필요) | [인쇄] p.2 · p.6 · p.10.<br>[카드 산술] 검산 §3c.<br>측정법 = [미확인] |
| **Q6 부류 표지** | 원문 값 = **실측 K_IC (인용) 부류** + **연속체 모형 응력**.<br>2γ · W_sep · W_ad · G_c 는 **원문에 없음**. §3d 의 G_c 는 우리 환산 참고값이다 (부류 = 실측 K_IC 의 탄성 환산 · 원문 밖 가정 포함) | — |
| **Q7 Sup2 영상 (Video S1)** | **안 봤다** (API 가 영상을 못 본다).<br>본문 p.6 의 유일한 설명: 'the majority of lithium deposition occurred within the bulk of the β-Li₃PS₄ pellet and not on the surface, as can be seen in Video S1'. 시험 조건은 4 µA (≈50 mA cm⁻²) · 2 min 실험 (Fig. 6) 에 딸린 것으로 읽힌다.<br>SI PDF 에는 영상 설명 글이 **없다** | [인쇄] p.6.<br>영상 내용 = [미확인] |
| **Q8 침투 형태 · 경로** | glassy LPS (흠 있음): 단일 균열이 열리며 자란다 (Fig. 2e–h).<br>단결정 LLZTO: Au 전극 밑에서 여러 균열이 바깥으로 자란다 (Fig. 4 · Fig. 5).<br>β-Li₃PS₄: 내부 가지 망 (Fig. 6d) · 세포형 망이 다결정 응집체를 감싼다 ('along pore channels, grain boundaries, or both', Fig. 7) | [인쇄] p.3 · p.5 · p.6.<br>Fig. 2 · Fig. 4 = 크롭 봄. Fig. 5–7 = 쪽 그림으로 봄 |
| **Q9 Monroe–Newman 시험** | 전단 탄성률 G: Li **4.2 GPa** [34] · LPS **8.3 GPa** [49] · garnet **61 GPa** [34].<br>G 가 7 배 넘게 다른 두 계가 모두 침투했다 → '전단 탄성률 기준은 결정 인자가 아니다' | [인쇄] p.8 · p.10 |

---

## 1. 한 줄 요약

**고체 전해질 표면의 기존 흠 (균열 · 기공 · 연마 자국) 에 Li 가 전기도금되면, 과전압 ΔΦ 만큼의 정수압 (≈7.4 MPa mV⁻¹) 이 흠 안에 쌓인다. 이것이 Griffith 균열 진전 응력 K_IC/(γ√(πa)) 를 넘으면 Li 이 채운 균열이 고체 전해질을 뚫고 단락시킨다.**

- 시험한 네 계는 glassy LPS · β-Li₃PS₄ · 다결정 LLZTO · 단결정 LLZTO 로, G 가 8.3–61 GPa 에 걸친다. 흠이 있는 면은 모두 이렇게 무너졌다.
- 따라서 Monroe–Newman 전단 탄성률 기준은 결정 인자가 아니다. 침투 저항은 **K_IC 와 최대 흠 크기 a** 로 정해진다.
- 모형은 '흠 ≥ ~1 µm 이면 수–수십 mV 로 충분하다' 를 주는 해석식이다. 과전압 자체는 재지 않았다. 흠 크기도 대부분 가정이다 (§10).

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Porz, Swamy (공동 1저자) … Carter, Chiang\* | *Adv. Energy Mater.* 7, 1701003 (2017) | 10.1002/aenm.201701003 | 70Li₂S–30P₂S₅ 유리 · β-Li₃PS₄ · Li₆La₃ZrTaO₁₂ (다결정 · 단결정) | 실험 (in situ 광학 + ex situ SEM/AFM · 정전류 전압 감시) + 해석 모형 |

**동기 (p.1–2)**
- Monroe–Newman [21,22] 기준대로라면 G 가 Li 의 약 두 배를 넘는 무기 고체 전해질은 덴드라이트를 막아야 한다. 그런데 세라믹 고체 전해질 단락 보고가 잇따랐다 [23–27].
- 박막 (LiPON) 전지만 예외다 [32]. 그 이유는 'not understood' 라고 적었다.
- Na 계에서는 1970–80 년대에 '용융 Na 이 균열에 도금되며 생기는 응력' 으로 단락을 설명했다 [35–42]. 이 논문은 같은 그림이 Li 무기 전해질에서도 맞는지 묻는다.

**질문과 답**

| 질문 | 원문의 답 | 근거 위치 |
|---|---|---|
| Li 침투는 무엇에 좌우되나 | 전류 집전체와 표면 흠 사이 거리, 그리고 전류밀도 | 초록 p.1 · Fig. 2 |
| 흠 없는 면은 어떻게 되나 | glassy LPS 갓 벽개 면은 표면 도금만 일어난다 (≈10 mA cm⁻², ≈20 h, 단락 없음) | p.3 · Fig. 2a–d |
| 흠 있는 면은 | 표면 도금 없이 균열이 열리며 자란다 | p.3 · Fig. 2e–h |
| G 가 큰 garnet 은 막나 | 못 막는다. 4 nm rms 연마 단결정도 1–5 mA cm⁻² 에서 균열 침투 · 단락 | p.4–5 · Fig. 4 · Fig. 5 |
| 다결정은 | 표면이 아니라 내부로 가지 친 망 (세포형) | p.6 · Fig. 6 · Fig. 7 |
| 임계 전류밀도는 실재하나 | 정전류에서 전압이 안정되면 (가지가 국소 전류를 낮춘다는 해석) 전류를 올려야 다시 전진한다. 순환은 임계를 낮춘다 | p.7–8 · Fig. 8 |
| 왜 이런가 (모형) | ΔΦ → 정수압 (Eq. 4) · Griffith (Eq. 5) → 흠이 수–수십 µm 면 수 mV, 1 µm 면 16 mV (LPS)–85 mV (LLZTO) | p.9–10 · Fig. 9 · Fig. 10 |

---

## 3. 핵심 수치 총정리 ★

### 3a. 시편 — 합성 · 형상 · 전도도 · 표면 흠 · K_IC (★ Q1 · Q4 · Q5)

| 시편 | 합성 · 형상 | 이온전도도 (EIS) | 표면 상태 · 최대 흠 | 계산에 쓴 K_IC (출처) | 상대 전극 / 도금 전극 |
|---|---|---|---|---|---|
| **glassy LPS** (70/30 mol% Li₂S–P₂S₅) | 750 °C 2 h · 얼음물 급랭 (p.11). 모양이 불규칙하다. β-Li₃PS₄ 분말 기지에 묻고 그 분말에 Li 원판을 붙였다 (p.11) | **0.3 mS cm⁻¹** — 다른 연구 [45] 의 값이고 이 시료로 잰 것이 아니다 (p.2) | 갓 벽개 면 (거울면, 관측 흠 없음) / 다이아몬드 긁힘 **≈25 µm 깊이** [인쇄 p.2] | **0.23 MPa m^½** [45] [인쇄 p.2 · p.10] | Li 원판 / 황동 끝 (≈50 µm 반경) |
| **β-Li₃PS₄** 다결정 | 습식 [55] · 분말 ≈200 mg · **700 MPa** 1 축 냉간 압축 · **Ø10 mm × ≈1 mm** (p.11) · 반투명 (p.6) · 상대 밀도 [미확인] | **0.2 mS cm⁻¹** [인쇄 p.5 · SI p.3 · Fig. S1] | 광학으로는 매끈하다. SEM 에서 **≈200 nm** 규모 기공/균열 (Fig. 6e) · 깊이 **≈1 µm 가정** (p.10) | 원문에 명시 없음. 산술상 0.23 [카드 산술 §3c] | Li 원판 / 황동 끝 |
| **다결정 LLZTO** | 고온 소결 [56] (p.11) · 크기 · 두께 · 밀도 [미확인] | **0.16 mS cm⁻¹** [인쇄 p.7 · SI p.3 · Fig. S1] | 표면 준비: p.11 의 'LLZTO samples … lapped using 400 grit' 이 다결정에도 해당하는지 불분명 → [미확인] · 흠 크기 [미확인] | 1.25 [54] (p.10 · 다결정 LLZTO 의 판정 계산은 원문에 없음) | Li 원판 / 황동 끝 |
| **단결정 LLZTO** | Czochralski (Ir 도가니 · N₂ · 1.5 mm h⁻¹ · 10 rpm) · **3 × 3 × 3 mm** 육면체 (p.11) | **0.2 mS cm⁻¹** [인쇄 p.3 · SI p.3 · Fig. S1] | **400 grit**: rms 200 nm · ≈10 µm 특징 · 흠 **30–50 µm 가정**.<br>**50 nm 연마**: rms 4 nm · 자국 폭 ≈0.4 µm · 흠 **0.4–1 µm 가정** [인쇄 p.3 · Fig. 3] | **1.25 MPa m^½** — 다결정 LLZO 값 [54] [인쇄 p.10] | Li 원판 / 스퍼터 Au + W 선 (p.11) |

### 3b. 도금 실험 — 조건 · 전하 · 부피 · 결과 (★ Q3 · Q8)

전류밀도는 모두 **'초기 · 명목'** 값이다. 황동 끝은 끝 면적, 단결정은 스퍼터 Au 면적으로 나눴다 (p.2 · p.4).

[카드 산술] 변환 기준:
- 끝 면적 = π(50 µm)² = **7.85×10⁻⁵ cm²**.
- 석출 속도 = I·V_m/F = **125 µm³ s⁻¹ per µA**.
- 전하 → 부피: **1 µAh → 4.85×10⁵ µm³**.

| # | 시편 · 전극 | 전류 (명목 j · 석출 속도) | 시간 · 전하 · Li 부피 | 결과 | 산술 확인 | 위치 |
|---|---|---|---|---|---|---|
| 1 | glassy LPS 갓 벽개 면 · 황동 | **0.8 µA** (≈10 mA cm⁻² · ≈100 µm³ s⁻¹) | ≈20 h · **16 µAh** · **≈8×10⁶ µm³** | 표면 도금 · 옆으로 퍼짐 · 균열 없음 · 단락 없음 | 0.8 µA / 7.85×10⁻⁵ cm² = 10.2 mA cm⁻² ✓ · 108 µm³ s⁻¹ ✓ · 16 µAh → 7.8×10⁶ µm³ ✓ | [인쇄] p.2–3 · Fig. 2a–d |
| 2 | glassy LPS 긁힌 면 · 황동 | 같음 (0.8 µA) | 같음 (≈20 h) | 표면 축적 없음 · 균열 형성 · 확장 · 열림 | — | [인쇄] p.3 · Fig. 2e–h |
| 3 | 단결정 LLZTO (400 grit 4 개 · 50 nm 연마 9 개) · Au | 0.01 → 0.1 → 0.5 → 1 → 5 mA cm⁻² (단계 15 min) | — | **전부 1 또는 5 mA cm⁻² 단계에서 단락** · 거칠기와 상관 없음 | — | [인쇄] p.4 |
| 4 | 단결정 LLZTO 50 nm 연마 · Au | **5 mA cm⁻²** | 15 min · **2 µAh** · **≈1×10⁶ µm³** | 중간쯤 (0.9 µAh) 균열이 전극 밖으로 보이고 이어서 자란다 | 2 µAh → 9.7×10⁵ µm³ ✓.<br>전극 면적과는 어긋남 (§14 ⑦) | [인쇄] p.4 · Fig. 4 |
| 5 | 단결정 LLZTO 50 nm 연마 · Au | **1 mA cm⁻²** → 단락까지 | 시간 · 전하 [미확인] | 균열이 보인다. 두께 3 mm 를 반으로 연마해도 Li 찬 균열이 남는다 | — | [인쇄] p.4–5 · Fig. 5 |
| 6 | β-Li₃PS₄ · 황동 | **4 µA** (≈50 mA cm⁻² · ≈500 µm³ s⁻¹) | 2 min · **≈0.13 µAh** · **≈6×10⁴ µm³** | 석출 대부분이 펠릿 **내부** · 가지 친 망 | 4 µA × 2/60 h = 0.133 µAh ✓ · 500 × 120 s = 6×10⁴ ✓ | [인쇄] p.6 · Fig. 6 · Video S1 (안 봄) |
| 7 | β-Li₃PS₄ · 다결정 LLZTO · 황동 | **2 µA** (≈25 mA cm⁻² · ≈250 µm³ s⁻¹) | ≈5 min (0.16 µAh · 8×10⁴ µm³) 에 전압 안정.<br>15 min (0.48 µAh · 24×10⁴ µm³) · **24 h (46 µAh · 1.15×10⁷ µm³)** 까지 단락 없음 | 처음 수 분 전압 급강하 ↔ 망 급성장 (광학) 동시 | 5 min ✓.<br>15 min 은 0.50 µAh 가 맞다 (반올림).<br>24 h 는 48 µAh 이고 부피는 ≈2.2×10⁷ 이어야 한다 (§14 ②) | [인쇄] p.7 · Fig. 8a |
| 8 | 같은 두 종류 새 셀 | 2 µA 2 h → **0.025 µA s⁻¹** 로 2 → 17 µA 경사 | 경사 시간 (17−2)/0.025 = **600 s** [카드 산술] | 직선 (일정 저항) 대비 **음의 편차 ≈9 µA · ≈15 µA** | 9 µA → 명목 ≈115 mA cm⁻² · 15 µA → ≈191 mA cm⁻² [카드 산술 · 끝 면적 기준] | [인쇄] p.7 · Fig. 8b |
| 9 | 다결정 LLZTO · 황동 | **±2 µA** 순환 (≈25 mA cm⁻²) | **7 사이클 (14 h)** 에 단락 · 순 석출 **5 µAh = 2.5×10⁶ µm³** | 단방향 24 h (단락 없음) 보다 훨씬 빨리 망이 자란다 | 구간 합: + (2+6×1) = 8 h, − (0.5+0.5+1.5+1.5+1+0.5) = 5.5 h → 순 2.5 h × 2 µA = **5 µAh ✓** · 총 13.5 h [카드 산술 · 그림 안 구간 글자] | [인쇄] p.7–8 · Fig. 8c |

### 3c. 모형 숫자 (★ Q2 · Q3 · Q5)

| 양 | 값 | 표지 · 위치 | 검산 |
|---|---|---|---|
| 필라멘트 두께 h | **≈300 nm** ('observed … for extended cracks') | [인쇄] p.9 · Fig. 9 캡션 · 측정 그림 없음 → 근거 [미확인] | — |
| 마찰 계수 µ · Poisson 비 ν | **0.5 · 0.3** ('typical values') | [인쇄] p.9 · 측정값 아님 | — |
| 특성 길이 λ ≈ h/2µν | **1 µm** | [인쇄] p.9 | 300 nm / (2×0.5×0.3) = 1.0 µm ✓ |
| V_m^Li | **13 cm³ mol⁻¹** | [인쇄] p.9 | — |
| σ_o,max per mV | — | [카드 산술] | 96485 / 13×10⁻⁶ = **7.42 MPa mV⁻¹** |
| ΔΦ = 10 mV → σ_o,max | **≈75 MPa** | [인쇄] p.9 | 74.2 MPa ✓ |
| γ (표면 균열 형상 계수) | **1.12** | [인쇄] p.10 ('From theory') | — |
| glassy LPS · a ≈ 25 µm | **>25 MPa · >3.1 mV** | [인쇄] p.10 | Eq. 5: 0.23 / (1.12 √(π·25×10⁻⁶)) = **23.2 MPa** → Eq. 4: **3.1 mV**.<br>3.1 mV 는 맞고 25 MPa 는 3.4 mV 에 해당 (§14 ④) |
| 전체 전압강하 (1 mA cm⁻²) | **≈0.4 V** (대부분 고체 전해질 저항) | [인쇄] p.10 · 어느 시편 · 셀인지 [미확인] | 3.1 mV / 0.4 V = 0.8 % ('≈1%') ✓ |
| 단결정 LLZTO · a = 30–50 µm | **12–16 mV** | [인쇄] p.10 | a = 50 µm: 89 MPa → 12.0 mV · a = 30 µm: 115 MPa → 15.5 mV ✓ |
| 단결정 LLZTO · a = 0.4–1 µm | **135–85 mV** | [인쇄] p.10 | a = 0.4 µm: 996 MPa → 134 mV · a = 1 µm: 630 MPa → 84.8 mV ✓ |
| β-Li₃PS₄ · a ≈ 1 µm 가정 | **≈16 mV** | [인쇄] p.10 | K_IC 0.23 (glassy LPS 값) 으로 116 MPa → **15.6 mV** ✓.<br>β-Li₃PS₄ 고유 K_IC 는 쓰지 않았다 |
| 결합식 (Fig. 10 곡선) | ΔΦ_c(a) = V_m K_IC / (F γ √(πa)) | [카드 산술] (Eq. 4 · Eq. 5 를 원문이 결합한 그대로) | LPS: **15.6 mV · (a/1 µm)^−½ ↔ 116 MPa · (a/1 µm)^−½**.<br>LLZTO: **84.8 mV · (a/1 µm)^−½ ↔ 630 MPa · (a/1 µm)^−½** |
| K_IC 비 LLZTO/LPS | 'five times' (Fig. 10 캡션) | [인쇄] p.10 | 1.25/0.23 = **5.4** |

### 3d. 문헌에서 가져온 값 (소환값 — 이 논문이 잰 것이 아님) · 부류 표지

| 값 | 수치 | 원문 인용 | 부류 | 위치 |
|---|---|---|---|---|
| Li 비용량 · 밀도 | 3869 mA h g⁻¹ · 0.534 g cm⁻³ | (인용 없음) | 물성 상수 | p.1 |
| Li 항복 강도 | **0.5 MPa** | [46] R. Schultz, Fermilab Technical Memo 2002 | 실측 (인용) | p.3 · p.9 |
| Li 전단 탄성률 | **4.2 GPa** | [34] Sharafi et al. 2016 | 실측/문헌 (인용) | p.8 |
| LPS 전단 탄성률 | **8.3 GPa** (어느 LPS 인지 원문에 없음) | [49] Sakuda, Hayashi, Takigawa 2013 | 실측 (인용) | p.8 |
| garnet 전단 탄성률 | **61 GPa** | [34] | 실측/문헌 (인용) | p.8 |
| glassy LPS K_IC | **≈0.23 MPa m^½** | [45] (p.6 은 [46] 오기) | **실측 K_IC (인용)** | p.2 · p.6 · p.10 |
| polycrystalline LLZO K_IC | **≈1.25 MPa m^½** | [54] Wolfenstine et al. 2013 | **실측 K_IC (인용)** | p.10 |
| glassy LPS 이온전도도 | 0.3 mS cm⁻¹ | [45] | 실측 (다른 시료) | p.2 |
| ANSI 400 grit D50 | 22 µm | (인용 없음) | 규격값 | p.3 |
| 최대 연삭 손상 깊이 | 평균 입경의 1–수 배 | [48] Suratwala et al. 2006 | 문헌 경험칙 | p.3 |

**참고 환산 — G_c (원문에 없음).**
- 부류 = **실측 K_IC 의 탄성 환산**. DFT 2γ 와 같은 줄에 두지 않는다.
- [카드 산술] 평면변형 G_c = K_IC²(1−ν²)/E, E = 2G(1+ν). ν = 0.3 은 원문이 *필라멘트 모형* 에 쓴 전형값을 빌린 **가정** 이다. K_IC 와 G 는 서로 다른 출처다.
- LPS: E = 2×8.3×1.3 = 21.6 GPa → G_c ≈ (0.23 MPa m^½)² × 0.91 / 21.6 GPa ≈ **2.2 J m⁻²**.
- LLZTO: E = 2×61×1.3 = 159 GPa → G_c ≈ (1.25)² × 0.91 / 159 ≈ **9.0 J m⁻²**.
- 이 두 값은 '실측 K_IC 를 에너지 단위로 옮기면 이 자릿수' 라는 감만 준다. 인용 · 표 등재 금지.

### 3e. 전기화학 (EIS · 전압 감시)

| 양 | 값 | 표지 · 위치 |
|---|---|---|
| β-Li₃PS₄ | 0.2 mS cm⁻¹ · SS/β-Li₃PS₄/SS · RT · Solartron 1400/1470E · 10 mV · 1 MHz–100 Hz | [인쇄] p.5 · p.11 · SI p.2–3 |
| 단결정 · 다결정 LLZTO | 0.2 · 0.16 mS cm⁻¹ · Ti 10 nm + Pt 200 nm 전극 · Novocontrol Alpha · 10 mV · 5 MHz–100 Hz · 온도 [미확인] | [인쇄] p.3 · p.7 · p.11 · SI p.2–3 |
| 전도도 정의 | 'the highest frequency intercept with the x-axis, or the projected intercept from fitting to an equivalent circuit model' | [인쇄] SI p.2 |
| 셀 임피던스 | 'dominated by the solid electrolyte layer' → 옴 저항 감소 = 망 전진 지표 | [인쇄] p.6 |

---

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 합성 (p.11)
- **glassy LPS**:
  - 원료: Li₂S (Alfa Aesar, 99.9%) · P₂S₅ (Sigma Aldrich, 99%) · 70/30 mol%.
  - Ar 장갑함에서 섞어 탄소 코팅 석영 앰플에 'house vacuum' 으로 봉입했다.
  - 예열로에서 **750 °C 2 h** 가열 후 **얼음물 급랭**.
  - 입자 크기 · 앰플 크기 [미확인].
- **β-Li₃PS₄**:
  - 습식 합성 (ref [55] 절차 · 용매 · 열처리 조건은 이 논문에 없음 → [미확인]).
  - 분말 **≈200 mg** → **Ø10 mm · ≈1 mm** 펠릿 · **700 MPa** 1 축 냉간 압축 (가압 시간 [미확인]).
- **다결정 LLZTO**: 고온 소결 (ref [56]). 소결 조건 · 밀도 · 입경 [미확인].
- **단결정 LLZTO**:
  - 원료: Li₂CO₃ (99%, Merck) · La₂O₃ (99.99%, Aldrich) · ZrO₂ (99.0%, Aldrich) · Ta₂O₅ (99.99%, Aldrich). 건조 후 화학량론 + **Li₂CO₃ 10 wt% 과잉**.
  - 가압 후 **850 °C 4 h** (승온 **5 °C min⁻¹**) 소결.
  - Ir 도가니에서 RF 유도 가열 (**25 kW** microwave generator) 로 용융. Ir 막대 종자 · **N₂** 분위기 · 인상 **1.5 mm h⁻¹** · 회전 **10 rpm**.
  - 투명 결정을 **3 × 3 × 3 mm** 육면체로 잘랐다. 결정 방위 [미확인].
  - XRD 확인은 [47] (Stanje et al., *Ann. Phys.*, unpublished) 에 미뤘다 (p.3).

### 4b. 표면 준비 (p.2–3 · p.11)
- glassy LPS:
  - '갓 벽개' 면 (도금 직전 벽개 · 거울면).
  - 'diamond-tipped tool' 로 긁은 면 (흠 ≈25 µm 깊이 · laser scanning microscopy · 장비명 [미확인]).
- 단결정 LLZTO:
  - **400 grit SiC lapping** 으로 거친 면을 만든다.
  - 고연마 면: SiC **400 → 1000 → 2000 → 4000 grit** → 알루미나 페이스트 **1 µm → 50 nm**.
  - 모두 탈이온수에서 **5 min** 초음파 세척 후 Au 스퍼터.
  - Au 두께 · 면적 [미확인].
- β-Li₃PS₄: 압축한 그대로의 면 (추가 연마 없음 · Fig. 6e).

### 4c. 셀 · 도금 (p.2 · p.11)
- 셀 구성 = Li 원판 (상대 전극 · Li 원천) / 고체 전해질 / 황동 끝 (또는 Au).
- **스프링 황동 끝 · ≈50 µm 반경 · ≈1 N 하중**.
  - [카드 산술] 명목 접촉 압력 = 1 N / π(50 µm)² ≈ **127 MPa**. 실제 접촉 면적은 원문에 없다.
- 단결정 + 스퍼터 Au 의 경우 W 선으로 접촉했다.
- 극성: 크롭 Fig. 1 에서 galvanostat '−' 가 끝, '+' 가 Li 원판에 이어진다 [크롭 봄 · 그림 안 글자].
- 장갑함 O₂ **<1 ppm** · H₂O **<5 ppm** (p.2).
- 정전류 기기: Solartron 1400/1470E.
- 시험 온도 [미확인] (장갑함 상온으로 추정되나 원문에 없음).
- Li 원판에 걸린 적층압 [미확인] ('pressed into contact' 만, p.11).
- 반복 수: 단결정 계단 시험만 **4 + 9** 개. 나머지는 [미확인] (단일 실험으로 읽힌다).

### 4d. 분석 (p.11)
- in situ 광학 현미경: Firefly Global GT825 (Belmont, MA).
- AFM: Asylum Research Cypher · 주사 10 × 10 µm · 끝 반경 7 nm (Fig. 3 캡션).
- SEM: Merlin GEMINI II (Carl Zeiss) · **15 kV · 215 pA** · SE + BSE. Li 은 BSE 에서 검거나 투명하게 보인다.
- 무산소 이송 상자 [44]: Ar 1 atm 에서 봉하고 SEM 진공이 임계에 이르면 저절로 열린다 (p.6).
- XRD: PANalytical X'Pert Pro (β-Li₃PS₄) · Siemens D8 (다결정 LLZTO) · Cu Kα.
- EIS: §3e.

### 4e. 모형 (p.8–10 · 상세 §5.7–5.8)
- 2D 평면변형 · 1D 평형식 (Eq. 1).
- 고체 전해질 강체 · 마찰 τ_s = µσ_yy (Eq. 2) · Poisson 구속 σ_yy = νσ_xx → Eq. 3.
- 열역학 상한 Eq. 4 · LEFM Eq. 5 (γ = 1.12).
- 계산은 손 계산이다. 코드 · 소프트웨어 [미확인].

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 장치 (Fig. 1 · p.2) — 크롭 봄
- 그림 안 글자: 'microscope' · 'spring loaded contact to a brass or gold electrode' · 'insulated tip holder' · 'plating lithium on tip' · 'solid electrolyte' · 'lithium' · 'galvanostat' · 'galvanostatic experiments'.
- 현미경은 비스듬히 끝 주변을 본다. 그래서 Fig. 2 · Fig. 4 · Fig. 6 의 사진은 경사 시야다 (축척 막대가 깊이 방향에선 정확하지 않다 — 우리 주의).
- 원문 가정 (p.2): 'electrodeposition at this interface first fills any defects (cracks and voids) at the surface of the SSE'.
- 원문의 관심사 (p.2): 흠 채우기가 아니라 'the propagation of lithium metal into a dense SSE, which requires opening of cracks against mechanical resistance'.

### 5.2 glassy LPS — 흠 없음 vs 흠 있음 (Fig. 2 · p.2–3) — 크롭 봄
**조건 [인쇄]**: 황동 끝 · **0.8 µA** · ≈10 mA cm⁻² · ≈100 µm³ s⁻¹ · ≈20 h · 16 µAh · ≈8×10⁶ µm³ (p.2).

**그림 안 글자 [인쇄]**: a–d 위 띠 '0 µAh / 0 µm³ Li' · '1 µAh / 3×10⁵ µm³ Li' · '4 µAh / 2×10⁶ µm³ Li' · '16 µAh / 8×10⁶ µm³ Li'. 모든 칸에 '1 mm' 축척 막대가 있다.

**a–d (갓 벽개 면)**
- [판독 · 크롭 · 각 칸의 1 mm 막대와 눈으로 비교 · 경사 시야 · ±0.2 mm]:
  - a: 끝이 면에 닿았을 뿐 석출물이 없다.
  - b: 끝 바로 밑에 **≈0.1–0.2 mm** 의 작은 밝은/어두운 점.
  - c: 끝 둘레 어두운 덩어리 **≈0.4–0.5 mm**.
  - d: **≈0.7–0.9 mm** 로 끝 둘레에 넓게 퍼진 어두운 덩어리. 확대 삽입 상자 안에서도 덩어리가 상자를 거의 채운다.
- [카드 산술 · 참고]: 8×10⁶ µm³ 를 지름 0.8 mm 원판으로 펴면 평균 두께 ≈8×10⁶ / (π·400²) ≈ **16 µm**. 원문에 두께 값은 없다.
- 관측 (원문): 'lithium metal deposits on the surface of the LPS and gradually propagates laterally from the electrode contact point. No cracking or surface degradation of the LPS was evident, and the cell did not short-circuit' (p.3).

**e–h (긁힌 면)**
- e–h 칸에는 전하 · 부피 글자가 **없다**. 각 칸의 시점은 [미확인] (본문은 두 실험 모두 ≈20 h · 16 µAh 라고만 쓴다).
- [판독 · 크롭]:
  - e: 끝 둘레 **≈1 mm** 폭의 서리 낀 듯 흰 영역 ('area with precracks').
  - f: 끝에서 오른쪽 아래로 뻗은 점선 상자 'silhouette of crack' 가 길이 **≈1.5 mm** · 폭 **≈0.6 mm** (±0.3 mm).
  - g · h: 'crack tip' 화살표 (끝 왼쪽 위) 와 'crack opening' / 'ongoing crack opening' 양방향 표지. 열림 폭은 글자 · 눈금이 없어 판독 불가.
  - e–h 왼쪽 위의 은빛 덩어리는 캡션대로 앞 실험의 Li 석출물이다. 크롭에서 보이고 캡션과 맞는다.
- 관측 (원문): 'there is no evidence of lithium accumulation on the surface of the LPS under the same galvanostatic conditions (0.8 µA). Instead, … cracks formed and extended into the sample as the experiment progressed' (p.3).
- 저자 해석: 'We interpret that the progressive crack opening is driven by the electroplating of lithium metal into one or more sharp flaws (Griffith flaws)' (p.3) — '**driven by**' 는 인과 주장이다. 균열 안 Li 을 직접 확인한 SEM/BSE 는 glassy LPS 에 대해서는 **제시되지 않았다** (§10).
- 라벨 산술: '1 µAh / 3×10⁵ µm³' 는 원문 자체 환산 (1 µAh → 4.85×10⁵ µm³) 과 어긋난다. 나머지 세 라벨은 맞다 (§14 ③).

### 5.3 단결정 LLZTO 표면 (Fig. 3 · p.3–4) — 쪽 그림으로 봄 (크롭 아님)
- a · b AFM 3D 그림 안 글자 [인쇄]: 'Roughness = 200 nm' · 'Roughness = 4 nm'. 색 막대 −0.3 · 0.2 · 0.6 · 1.1 · 1.6 µm, 평면 축 0–10 µm.
- c–f SEM 축척 막대 [인쇄]: c 10 µm · d 20 µm · e 5 µm · f 400 nm.
- [판독 · 쪽 그림]:
  - a 는 계곡 · 판 모양 파편이 섞인 거친 면이다.
  - b 는 평평한 면에 점 몇 개뿐이다.
  - c · e (400 grit) 는 한 방향 긁힘 줄과 깨진 조각이 덮는다.
  - d (50 nm 연마) 는 거의 무늬가 없고 가는 직선 자국 하나가 보인다.
  - f 는 그 자국 하나를 확대한 것으로, 폭이 400 nm 막대와 비슷하다. 캡션의 '≈0.4 µm in width' 와 맞는다.
- 원문 논리 (p.3): 평균 거칠기보다 '**of greater importance are the largest flaws**'. 400 grit (D50 22 µm) → 연삭 손상은 평균 입경의 1–수 배 [48] → 표면 균열 30–50 µm '가정'. 연마 면은 0.4 µm 폭 자국 'but possibly deeper' → 0.4–1 µm '가정'.
- **깊이는 어느 면에서도 재지 않았다.** AFM 은 10 × 10 µm 창 · 7 nm 끝이라 µm 깊이의 좁은 균열을 못 본다 (우리 주의).

### 5.4 단결정 LLZTO 도금 — 계단 시험 · Fig. 4 · Fig. 5 (p.4–5)
**계단 시험 (p.4)**
- 0.01 · 0.1 · 0.5 · 1 · 5 mA cm⁻² (Au 면적 기준) 를 15 min 씩 걸었다.
- 거친 면 4 개 · 매끈한 면 9 개 모두 **1 또는 5 mA cm⁻² 단계에서 단락** · 'no apparent correlation … with surface roughness'.
- 저자 해석: 'both surfaces contain defects of sufficient severity to be "supercritical"'.
- Au 를 쓴 이유: 'Because gold readily alloys with lithium metal, it has a negligible nucleation barrier (overpotential)' [43] → 균열 성장 단계만 시험한다 (p.3–4).

**Fig. 4 (50 nm 연마 · 5 mA cm⁻²) — 크롭 봄**
- 그림 안 글자 [인쇄]: '0 µAh / 0.0 µm³ Li' · '0.7 µAh / 0.35×10⁶ µm³ Li' · '0.9 µAh / 0.45×10⁶ µm³ Li' · '2 µAh / 1.0×10⁶ µm³ Li' · 'W wire' · 'Au electrode' · 'crack silhouette' · 'crack growth' · 각 칸 '1 mm' 막대.
- [판독 · 크롭 · 1 mm 막대 비교 · 경사 시야 · ±0.2 mm]:
  - a: Au 사각 전극 ≈**1.2–1.3 mm × 1.2–1.3 mm**. 금빛 · 결이 보인다. W 선이 왼쪽 위에서 닿는다.
  - b (0.7 µAh): 전극이 금빛에서 **탁한 회색** 으로 바뀐다 (원문 서술 없음 · 해석하지 않는다). 균열은 안 보인다.
  - c (0.9 µAh): 전극 오른쪽 아래 모서리에서 쐐기 모양 흰 '실루엣' 이 **≈0.8–0.9 mm** 뻗는다 (뿌리 폭 ≈0.25 mm, ±0.1).
  - d (2 µAh): 같은 균열이 전극 모서리에서 **≈1.2–1.4 mm** 로 길어진다 (뿌리 폭 ≈0.3 mm). 끝이 여러 갈래로 갈라져 보인다.
  - → 균열은 **0.7–0.9 µAh 사이** 에 전극 밖으로 나왔다 [인쇄 라벨]. 캡션 'Uniform plating behavior appears to take place until a crack is observed to propagate' 와 맞는다.
- 흰 실루엣은 투명 결정 안에서 비스듬한 균열 면이 반사되는 것으로 읽힌다 (원문 'white silhouette'). 보이는 폭은 균열 열림이 아니라 면의 투영이다 (우리 주의).
- 전하-면적 산술 (§14 ⑦ · 의심):
  - 2 µAh / 0.25 h = 평균 **8 µA** → 5 mA cm⁻² 면 전극 **1.6×10⁻³ cm² (0.16 mm²)** [카드 산술].
  - 판독한 전극 ≈1.5 mm² 와 약 10 배 다르다.
  - Au 면적은 원문에 없다 → 확정하지 않는다.

**Fig. 5 (50 nm 연마 · 1 mA cm⁻² 로 단락까지) — 쪽 그림으로 봄**
- 그림 안 글자 [인쇄]: 'Gold electrode' · 'Cracks' · 'Sample polished to half its original thickness' · 두 칸 모두 '100 µm' 막대.
- a 는 도금 전 Au 막이다. 막 위 긁힘은 '접촉 탐침 위치 맞추기 탓' (캡션).
- b 는 단락 후 전극 밖으로 뻗은 여러 균열이다. 삽입 그림은 3 mm 를 반으로 연마한 뒤에도 보이는 균열이다. → [카드 산술] 균열이 **적어도 두께 절반 (≈1.5 mm) 평면까지** 있다. 어느 면을 갈아냈는지는 [미확인].
- 'The dark background in (b) is the reflection of lithium metal filling the cracks' (캡션).
- 원문: 'Since multiple cracks were created under the sputtered gold electrode, the specific crack responsible for the short circuit was not identified' (p.5).
- 결론 문장 (p.5): 'lithium metal penetration can occur … with starting defect size as small as ≈1 µm'. 여기서 1 µm 은 **가정한 흠 크기 상한** 이다 (§10).

### 5.5 다결정 β-Li₃PS₄ — 내부 가지 망 (Fig. 6 · Fig. 7 · p.5–6) — 쪽 그림으로 봄
**조건 [인쇄]**: 황동 끝 · **4 µA** · ≈50 mA cm⁻² · ≈500 µm³ s⁻¹ · 2 min · ≈0.13 µAh · ≈6×10⁴ µm³ (p.6).

**Fig. 6**
- a–c: 'brass tip' · 'plated Li' · '1 mm' 막대 [인쇄]. [판독 · 쪽 그림] 끝 밑 밝은 영역이 b → c 로 넓어진다. c 에서는 끝 크기 (≈1 mm) 와 비슷한 판 모양 영역.
- d: 투과 광학상. 'Li' · 'LPS' · '1 mm' [인쇄]. [판독 · 쪽 그림 · ±50 %] 어두운 가지 망이 1 mm 막대의 두세 배 너비로 퍼진다. 수지상처럼 갈라진다.
- e: 압축한 그대로의 표면 SEM · '1 µm' 막대 [인쇄]. 캡션 '≈200 nm length scale' 의 가는 균열/기공이 고르게 깔려 있다.
- 관측 (p.6): 'the majority of lithium deposition occurred within the bulk of the β-Li₃PS₄ pellet and not on the surface, as can be seen in Video S1' (영상은 안 봄).

**Fig. 7 (펠릿을 깨서 본 파면)**
- a · b · d 는 SE, c 는 BSE. 막대 [인쇄]: a 5 µm · b 2 µm · c 2 µm · d 1 µm. 그림 안 글자: 'β-Li₃PS₄' · 'Li' · 'Filament tip' · 'Filament after ductile fracture'.
- a–c 는 공기 **<1 min** 노출, d 는 이송 상자로 옮겼다.
- 원문의 Li 판별 근거 두 가지 (p.6):
  - ① SE 상의 늘어나 끝이 가늘어진 필라멘트 = 연성 파괴 → 'This ductile phase must be lithium metal rather than LPS, given the low measured fracture toughness of LPS'.
  - ② BSE 대비가 아주 낮다 (가벼운 원소).
- [판독 · 쪽 그림]:
  - b 에서 Li 벽이 수 µm 크기 (2 µm 막대의 1–3 배) 의 둥근 β-Li₃PS₄ 응집체를 감싸는 벌집 모양.
  - d 에서 필라멘트 끝이 µm 이하로 가늘어진다.
- a–c 의 둥근 모양은 '**we attribute to** volume-expansive surface reactions that occurred upon exposure to air' (p.6). d 에 그 특징이 없는 것을 이송 상자가 작동한 증거로 썼다.
- 경로 해석: 'propagated in a cellular manner, along pore channels, grain boundaries, or both' (p.6).
- 비교: Al-doped LLZO [26] 는 'appears to follow most grain boundaries rather than isolating polycrystalline aggregates'.

### 5.6 전압으로 본 망 전진 · 임계 전류 · 순환 (Fig. 8 · p.6–8) — 쪽 그림으로 봄 (크롭 아님 · 판독 오차 큼)
원리 (p.6): 셀 임피던스는 고체 전해질이 지배한다. 'there is typically a decrease in cell resistance as the lithium metal network advances'.

**Fig. 8a — 2 µA 정전류 (≈25 mA cm⁻² · 250 µm³ s⁻¹)**
- 축 [인쇄]: x Time /min 0–15 · 위 x Volume of plated Li [10⁴ µm³] 0 · 8 · 16 · 24 · y Cell voltage /V 0.0–0.5. 그늘 영역 'Li filament network growth'. 'Galvanostatic current = 2 µA'.
- 계열 = poly-LPS (진한 선) · poly-LLZTO (주황 선).
- [판독 · 쪽 그림 · y ±0.03 V · x ±0.5 min]:
  - poly-LPS:
    - 시작 ≈0.35–0.38 V 에서 1 min 안에 ≈0.2 V 아래로 급강하.
    - ≈3 min 부터 **≈0.17 V** 로 평탄 · 15 min 까지 유지.
  - poly-LLZTO:
    - 시작 ≈0.35 V 에서 ≈0.21 V 평탄부로 떨어진다.
    - ≈2–3 min 에 **계단식 하강** 으로 ≈0.15 V.
    - 이후 서서히 줄어 15 min 에 **≈0.13 V**.
  - 그늘 영역은 0–**≈3.5 min**.
- 본문 대조:
  - 본문은 '≈5 min (0.16 µAh, 8×10⁴ µm³)' 에 안정화, 'sharp stepwise decrease … at about 4 min' 이라고 썼다.
  - 쪽 그림에서는 계단 ≈2–3 min · 그늘 끝 ≈3.5 min 으로 보인다. 쪽 그림 해상도 한계로 확정하지 않는다 (§14 ⑥).
- 저자 해석 (p.7):
  - 안정화 = 'the lithium metal network branching during growth decreases the local current density at the filament tips to a value below a critical current density necessary for propagation' ('**A plausible interpretation**').
  - 계단 = '**attributed to** preferential Li plating inside a newly formed crack aligned with the thickness direction of the LLZTO crystal'. 다결정 시편인데 'crystal' 이라 썼다.
- 24 h 연장 (그림 없음, 'data not shown'): 46 µAh · 1.15×10⁷ µm³ · 단락 없음 (부피 산술 어긋남, §14 ②).

**Fig. 8b — 2 µA 2 h 뒤 0.025 µA s⁻¹ 경사 (2 → 17 µA)**
- 축 [인쇄]: x Applied current /µA 2–17 (눈금 2 · 7 · 12 · 17) · 위 x Li plating rate [µm³ s⁻¹] 250 · 1250 · 2250 · y Cell voltage /V 0.0–1.2 (눈금 0.3 간격). 'Ramped current = 0.025 µA s⁻¹' · 'Advancement of lithium network' 화살표 두 개.
- 점선 = 경사 시작 때 저항이 그대로라면의 직선. 실선 = 측정.
- [판독 · 쪽 그림 · y ±0.05 V · x ±1 µA]:
  - poly-LLZTO 점선: 2 µA 에서 ≈0.12 V → 17 µA 에서 ≈1.0 V.
  - poly-LLZTO 실선:
    - ≈9 µA 이전은 점선과 거의 겹친다 (약간 위로 떠 보이나 해상도로 확정 못 함).
    - **≈9–10 µA (≈0.62 V)** 에서 점선 아래로 벌어진다.
    - **≈15.5–16 µA 에서 최대 ≈0.78 V** 뒤 갑자기 ≈0.6 V 로 떨어져 17 µA 까지 ≈0.6 V.
  - poly-LPS 점선: ≈0.03–0.05 V → ≈0.45 V. 실선: 거의 겹치다가 **≈14–15 µA** 부근에서 아래로 벌어져 17 µA 에서 ≈0.42 V.
  - 화살표 하나는 주황 (LLZTO) 곡선의 ≈9–10 µA 지점, 다른 하나는 진한 (LPS) 곡선의 ≈14–15 µA 지점을 가리킨다.
- **본문 ↔ 캡션 충돌** (§14 ①):
  - 본문 p.7: '≈9 µA for the polycrystalline LPS sample and ≈15 µA for the polycrystalline LLZTO'.
  - 캡션 p.8: '≈9 and ≈15 µA for the polycrystalline LLZTO and β-Li₃PS₄, respectively'.
  - 쪽 그림은 **캡션 쪽 (LLZTO ≈9 · LPS ≈15)** 과 맞아 보인다.
- [카드 산술] 경사 시간: 9 µA 까지 (9−2)/0.025 = 280 s · 15 µA 까지 520 s · 전체 600 s. 명목 j: 9 µA ≈ 115 · 15 µA ≈ 191 mA cm⁻² (끝 면적).
- 저자 해석 (p.7): '**We attribute this behavior to** renewed penetration … as the current density at the leading asperities of the lithium metal network reaches a critical value, although the specific local value of current density is not easily established given the extensive crack branching'.
- LLZTO 의 ≈16 µA 급락은 원문에서 다루지 않았다.

**Fig. 8c — 다결정 LLZTO · ±2 µA 얕은 순환**
- 축 [인쇄]: x Time /h 0–14 · y Cell voltage /V −0.6–0.6 (눈금 0.3 간격). 'Galvanostatic cycling - 2 µA/-2 µA' · 'decreasing cell resistance' · 'short circuit' 띠 · 'Net Li electrodeposition = 5 µAh'.
- 구간 글자 [인쇄]: 양 '2 h · 1 h · 1 h · 1 h · 1 h · 1 h · 1h' / 음 '0.5 h · 0.5 h · 1.5 h · 1.5 h · 1 h · 0.5 h'. [카드 산술] 순서대로 이으면 단락 시작 ≈13.5 h.
- [판독 · 쪽 그림 · y ±0.03 V · x ±0.3 h]:
  - 첫 +2 µA 2 h: ≈0.2 V 에서 ≈0.1 V 로 감쇠.
  - 이후 양 구간: ≈0.05–0.1 V. 구간 끝에 잡음 같은 톱니 (≈7 h · ≈9.5 h · ≈12–13.5 h) 가 커진다.
  - 음 구간: 대부분 ≈−0.05 ~ −0.08 V. **10–11 h 음 구간 끝에서 ≈−0.45 V 로 급락**.
  - 11 h 양 구간 시작에 **≈0.28 V** 의 뾰족한 튐.
  - 단락 띠는 ≈13.5–14 h.
- 원문 (p.7–8):
  - 7 사이클 (14 h) 에 단락 · 순 석출 5 µAh = 2.5×10⁶ µm³ · 'about an order of magnitude smaller compared to the unidirectional deposition case'.
  - 'galvanostatic cycling has lowered the critical current density … since short-circuiting occurs in Figure 8c under only 2 µA'.
  - 원인 후보 (시험 안 함): 'localized thermodynamic and kinetic effects,[33,34] stress distribution in the solid electrolyte, and subcritical mechanical damage ahead of the filament tip'.
- 음 구간 (끝에서 Li 을 빼는 쪽) 의 −0.45 V 급락 · 양 구간의 튐 · 톱니는 원문에서 해석하지 않았다.

### 5.7 전기화학-역학 모형 ① — 마찰로 구속된 필라멘트 (Fig. 9 · Eq. 1–3 · p.8–9) — 쪽 그림으로 봄
**출발점 (p.8–9)**
- Monroe–Newman 은 'phenomena other than that proposed by Monroe and Newman' 이 지배한다고 본다.
- '"dendrite" 라는 말이 맞는지도 불분명' 하다. 야금학의 덴드라이트는 계면 섭동의 동역학적 증폭이기 때문이다 [50–52].

**가정 (p.9)**
- Li 도금은 전자 원천 (금속 전극) 에서 시작해 빈틈을 채운다.
- 흠이 있으면 먼저 흠을 채운다. 이유는 'because the overpotential is low, needing to only overcome surface and interfacial energies, and because the electric field concentration is increased at any asperity penetrating into the SSE'.
- 흠이 다 차면 'mechanical stresses within the metal and SSE are expected to rise'.

**기하**: 두께 h (y) 일정 **≈300 nm** · 길이 (x) · 너비 (z) ≫ h · 평면변형.

**식**
- Eq. 1: ∂σ_xx/∂x ≅ −2τ_s/h.
- Eq. 2: 강체 고체 전해질 + τ_s = µσ_yy → ∂σ_xx/∂x = −(2µ/h)σ_yy.
- Poisson 구속: 'Li is only plated at the filament tip (x = 0)' · 끝 뒤 압축의 Poisson 팽창을 고체 전해질이 막아 σ_yy = νσ_xx (둘 다 압축).
- Eq. 3: σ_xx = σ_o e^(−2µνx/h) · λ ≈ h/2µν = 1 µm.

**유효 범위**
- 'The analysis leading to Equation (3) assumes that the filament length significantly exceeds λ'.
- 관측 균열은 λ 보다 훨씬 길다.
- 얕은 흠에서는 경계조건이 깨진다. 끝 압력이 'displace Li metal out of the flaw … in an extrusion-like process' 할 수 있다.

**Fig. 9 [판독 · 쪽 그림]**
- 왼쪽 'lithium' · 'e⁻' 에서 오른쪽 둥근 끝 (Li⁺ 도착) 으로 뻗은 필라멘트다.
- 옆면 'shear force' 화살표 · 'compressive force' · 'volume element' 상자 · 'h' 화살표.
- 위 σ_xx 곡선이 끝 쪽으로 가파르게 오른다.
- 캡션: 'the actual filaments … have a much higher aspect ratio than what is shown here, and … the crack extension model is based on an atomically sharp tip'.

### 5.8 모형 ② — 열역학 상한 + Griffith 판정 (Eq. 4–5 · Fig. 10 · p.9–10)
**Eq. 4 · Eq. 5**
- Eq. 4: σ_o,max ≅ −(F/V_m^Li)·ΔΦ · 'even a relatively small overpotential can lead to substantial stress' · 10 mV ≈ 75 MPa.
- Eq. 5: σ ≥ K_Ic / (γ√(πa)) · K_IC: glassy LPS ≈0.23 [45] · polycrystalline LLZO ≈1.25 [54] · γ = 1.12.
- 한계 사례: σ_o,max = σ (균일 내압 = 최대 정수압). 'there is no deviatoric component … and thus the low yield stress of lithium metal is not relevant (i.e., plastic flow will not occur)'.
- 단서: 'this simplification is not valid for the initial stress build-up at the tip … continuing lithium addition to a static crack should cause the internal stress to approach the hydrostatic limit as long as the aspect ratio is high enough'.

**Fig. 10 (쪽 그림으로 봄)**
- 축 [인쇄]: x Defect size /µm 로그 0.01–100 · 왼 y Li plating overpotential /mV 0–1000 · 오른 y σ_0,max /GPa 0–7.
- 범례: glassy LPS (빨강) · LLZTO (파랑).
- 세로 띠 · 선 [인쇄]: 위 '0.4 · 1' 띠 = 'Largest flaws (Polished LLZTO)' · '30 · 50' 띠 = 'Largest flaws (Ground LLZTO)' · 빨간 점선 '25' = 'Induced flaw (glassy LPS)'.
- 영역 글자: 'Li filament growth regime' · 'Conformal plating regime'. 곡선 아래 칠한 쪽이 conformal, 위가 filament growth.
- [판독 · 쪽 그림 · 선형 y 라 ±30 mV]:
  - LLZTO: 0.01 µm 에서 **≈850 mV** · 0.1 µm 에서 **≈270 mV** · 1 µm 부근 ≈80–90 mV · 10 µm 이상은 바닥에 붙어 판독 불가.
  - glassy LPS: 0.01 µm 에서 **≈150 mV** · 0.1 µm 에서 **≈50 mV** · 1 µm 이상은 판독 불가.
  - [카드 산술 검산] Eq. 4 + 5 로 LLZTO 848 · 268 · 85 mV, LPS 156 · 49 · 16 mV → 판독과 맞는다.
  - 오른 축 7 GPa ↔ 왼 축 ≈945 mV (= 7 GPa / 7.42 MPa mV⁻¹) [카드 산술]. 두 축이 같은 곡선을 가리킨다.
- 캡션: 'Measured fracture toughness of LLZTO is five times that of glassy LPS'. LLZTO 값은 이 연구가 잰 것이 아니다 (§14 ⑨).

**실험과 비교 (p.10)**

| 사례 | 가정 흠 a | 임계 ΔΦ (원문) | 원문 판단 |
|---|---|---|---|
| glassy LPS 긁힘 | ≈25 µm (측정) | >3.1 mV (>25 MPa) | 전체 0.4 V 의 ≈1 % → 'should be easily reached' |
| 단결정 LLZTO 400 grit | 30–50 µm (가정) | 12–16 mV | 쉽게 닿음 |
| 단결정 LLZTO 연마 | 0.4–1 µm (가정) | 135–85 mV | 'also plausible … quite possible that the actual threshold value is somewhat lower' |
| 다결정 β-Li₃PS₄ | ≈1 µm (가정) | ≈16 mV | 쉽게 닿음 |

- 'for three of the four experimental cases considered here the predicted overpotentials are relatively small and easily reached … at current densities above the values of 1–5 mA cm⁻²' (p.10).
- 한계 고백: 'Precise measurement of the plating overpotential is experimentally challenging since there are several potential drops within the cells to be resolved' (p.10).
- 다결정 LLZTO 는 판정 표에 없다.

### 5.9 SI (Fig. S1 · Fig. S2) — 쪽 그림으로 봄
**Fig. S1 (EIS · Nyquist · SI p.2)**
- 축 [인쇄]: x ρ_Re /Ω·cm 0–40000 · y −ρ_Im /Ω·cm 0–40000. 범례: sc-LLZTO (빨간 □) · pc-LLZTO (초록 ○) · Fit sc-LLZTO (실선) · Fit pc-LLZTO (점선) · β-Li₃PS₄ (파란 △). 삽입 글자 σ_sc-LLZTO = 0.2 · σ_pc-LLZTO = 0.16 · σ_β-Li₃PS₄ = 0.2 mS.cm⁻¹ [인쇄].
- [판독 · 쪽 그림 · ±500 Ω·cm]:
  - sc-LLZTO: ρ_Re ≈1500 에서 ≈5000 까지 작은 호 (꼭대기 −ρ_Im ≈1800) 뒤, ≈(9500, 6000) 까지 꼬리.
  - β-Li₃PS₄: ρ_Re ≈5000 에서 거의 수직으로 ≈(7800, 18000) 까지 오른다.
  - pc-LLZTO: 첫 점부터 이미 −ρ_Im ≈3500 위 (ρ_Re ≈4000–5000) 에서 시작한다. ≈22000 까지 납작한 호 (−ρ_Im ≈6000–7000) 뒤, ≈(39000, 36500) 까지 직선 꼬리.
- [카드 산술] 0.2 mS cm⁻¹ ↔ 5000 Ω·cm (sc-LLZTO · β-Li₃PS₄ 의 절편 ≈5000 과 맞다). 0.16 mS cm⁻¹ ↔ 6250 Ω·cm 는 pc-LLZTO 에서 실축 절편이 그림에 직접 보이지 않는다. SI 문장대로 등가회로 맞춤의 투영 절편이다 (회로 · 맞춤값 원문에 없음 → [미확인]).

**Fig. S2 (XRD · Cu Kα · SI p.3)**
- 축 [인쇄]: x 2θ /deg 10–60 · y Intensity /a.u. 빨강 = 측정, 파랑 막대 = 기준.
- [판독 · 쪽 그림 · ±0.3–0.5°]:
  - (a) β-Li₃PS₄: 최강 ≈29.8° · 다음 ≈29.0° · ≈17.5° (≈18.0° 와 쌍). 그 밖에 ≈26.0 · ≈27.4 · ≈31.2 · ≈39.5 · ≈47.6 · ≈56.8°. 측정 봉우리가 모두 기준 막대 위에 놓인다 → 캡션 'only reflections characteristic of orthorhombic β-Li₃PS₄' [SI ref 1] 과 맞다.
  - (b) 다결정 LLZTO: 최강 ≈16.8° · 다음 ≈34.0° · ≈30.9°. 그 밖에 ≈19.4 · ≈25.8 · ≈27.6 · ≈38.2 · ≈43.4 · ≈53.1°. 캡션 'cubic garnet phase' [SI ref 2] 와 맞다.
- 단결정 · glassy LPS 의 XRD 는 SI 에 없다 ([47] · [45] 에 미룸).

---

## 6. 기전 종합 — **측정한 것 · 추론한 것** (관측과 저자 해석 분리)

| 단계 | 관측 (측정 · 사진) | 저자 해석 · 인과 표현 | 근거 강도 (우리 판단) |
|---|---|---|---|
| ① 흠 없는 면 | glassy LPS 갓 벽개 면: 표면 도금 · 균열 없음 · 단락 없음 (≈10 mA cm⁻² · 20 h) | 흠이 없으면 Li 이 면 위로 퍼진다 | 사진 1 계열 · n = 1 |
| ② 흠 있는 면 | 긁힌 면: 표면 축적 없음 · 균열 성장 | '**We interpret that** the progressive crack opening is **driven by** the electroplating of lithium metal into … sharp flaws' (p.3) | 균열 속 Li 직접 확인 없음 (glassy) · n = 1 |
| ③ G 무관 | G 8.3 (LPS) · 61 GPa (garnet) 모두 침투 | 'These results do not depend on the electrolytes shear modulus' (p.1) · 'not the determining factor' (p.10) | 강함 (서로 다른 두 계에서 같은 결과) |
| ④ 거칠기 무관 | 400 grit vs 50 nm 연마: 단락 전류 단계 같음 (4 + 9 셀) | '**suggests that** both surfaces contain defects … "supercritical"' (p.4) | 흠 크기 의존성을 **판별하지 못한** 결과를 모형과 양립시킨 해석 (§10) |
| ⑤ 다결정 경로 | 내부 세포형 망 · 연성 필라멘트 (SE) · 낮은 BSE 대비 | 'propagated … along pore channels, grain boundaries, or both' (p.6) | 형태는 강함 · 기공인지 입계인지는 미결 (원문도 'or both') |
| ⑥ 자기 정지 | 2 µA 에서 수 분 뒤 전압 평탄 · 망 성장 멈춤 (광학) | '**A plausible interpretation** … branching … decreases the local current density at the filament tips … below a critical current density' (p.7) | 국소 전류 측정 없음 → 가설 |
| ⑦ 재개 | 전류 경사 중 음의 편차 (≈9 · ≈15 µA) | '**We attribute** this behavior to renewed penetration' (p.7) | 전압만 · 사진 동시 기록 언급 없음 · 물질 표기 충돌 |
| ⑧ 순환 가속 | ±2 µA 순환 7 사이클 단락 vs 단방향 24 h 무단락 | 'cycling has lowered the critical current density' · 원인 후보 셋 (시험 안 함) (p.8) | 셀 1 개씩 |
| ⑨ 응력 생성 | (측정 없음) | Eq. 4: ΔΦ → 정수압 · 10 mV ≈ 75 MPa | 열역학 상한 · 실제 응력은 측정 안 함 |
| ⑩ 균열 진전 | (측정 없음) | Eq. 5 Griffith · 'the prevailing failure mechanism in brittle solid electrolytes is Griffith-like' (p.10) | 흠 크기 대부분 가정 · 과전압 미측정 → '양립' 수준 |
| ⑪ 임계 전류밀도 | 단계/경사/순환 전압 거동 | 'above a critical current density, the Li plating overpotentials … reach values sufficiently large' (p.10) | ΔΦ ↔ j 관계식 없음 (닫힌 꼴 CCD 없음) |

---

## 7. 우리 DFT · 원장과의 대조 ★★ (`../our_dft_baseline.md`)

### 7a. 항목별 대조

| 항목 | 이 논문 (소환값 · 계 · 방법) | 우리 (위치만 · 수치 싣지 않음) | 차이 / 이유 |
|---|---|---|---|
| 시편 계 | 70Li₂S–30P₂S₅ 유리 · β-Li₃PS₄ · Li₆La₃ZrTaO₁₂ (실험) | comp1 = Li₆PS₅Cl · modelc = Li₅.₄PS₄.₄Cl₁.₆ (`our_dft_baseline.md`) | **같은 물질 0** → 수치 직접 대조 불가. 황화물 대 산화물이라는 계 간 상대 위치만 쓴다 |
| 전단 탄성률 G | Li 4.2 [34] · LPS 8.3 [49] · garnet 61 GPa [34] (실측 인용) | 우리 C_ij · E_VRH · B₀ (PBE · relaxed-ion) → `our_dft_baseline.md` · `db/properties/elastic.json` | 우리 argyrodite 탄성은 황화물 묶음 (garnet 61 GPa 보다 훨씬 낮은 쪽) 이다. **이 논문이 G 는 침투 결정 인자가 아님을 보였다** → 우리 탄성 값으로 'Li 침투 억제' 를 주장하지 않는다 |
| 파괴 인성 | K_IC LPS 0.23 · LLZO 1.25 MPa m^½ (**실측 K_IC 부류** · 인용) | 우리 K_IC 없음. DFT 표면 · 벽개 에너지는 `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` 의 γ 대조 · W_ad 쪽 `db/properties/adhesion.json` | **부류가 다르다** (실측 K_IC ↔ DFT 2γ · W_sep). 같은 줄 금지. 이어 쓰려면 이상 취성 가정 (G_c ≈ 2γ) + 미세구조 · 흠 분포가 필요하다 |
| 이온전도도 | β-Li₃PS₄ 0.2 · LLZTO 0.2 / 0.16 mS cm⁻¹ (EIS · RT 또는 [미확인]) | 우리 D · Ea = **MLIP-MD** (UMA-s-1p1) → `our_dft_baseline.md` | 다른 물질 · 다른 방법 (EIS ↔ MLIP-MD) → 비교 안 함 |
| 산화 · ESW · gap | 원문에 없음 | `our_dft_baseline.md` ESW 절 | 해당 없음 |
| Li 금속 쪽 (항복 · V_m) | 0.5 MPa [46] · 13 cm³ mol⁻¹ | [D] 에 없음 | 우리 db 에 대응 값 없음 (지어내지 않음) |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)
1. **탄성 축 ≠ 침투 저항 축.** 이 논문은 G 가 7 배 넘게 다른 두 계가 모두 흠에서 뚫린다는 직접 증거다. 우리 E/B/G 는 '기계적 순응 · 접촉' 축이고, Li 침투 저항 축이 아니다.
2. **침투 저항 = K_IC × √a × (γ · V_m/F).** 재료 상수 (K_IC) 와 공정 상수 (최대 흠 a) 가 곱으로 들어간다. DFT 하나로는 정해지지 않는다. a 는 공정 · 표면 처리가 정한다.
3. **DFT γ → K_IC 는 부류 변환이다.** 2γ 는 이상 벽개 (원자 단위, 결함 · 소성 0) 이고, K_IC 는 실측 (미세구조 · 공정 포함) 이다. 표에서 다른 열 · 다른 표지로 둔다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)
- (a) **β-Li₃PS₄ · argyrodite 의 K_IC 부재.** 원문은 β-Li₃PS₄ 에 glassy LPS 값을 그대로 썼다. 우리 DFT 벽개 2γ + 탄성 E' 로 '이상 취성 K_I,ideal = √(2γE')' 를 만들면 Eq. 5 에 넣는 **비교용** 값이 된다. 부류 표지는 'DFT 이상 벽개'. 실측 K_IC 와 섞지 않는다.
- (b) **Eq. 2 의 마찰 µ (0.5 '전형값').** Li | 고체 전해질 계면 미끄럼 저항을 MLIP 슬라이딩으로 추정하면 λ 의 근거가 생긴다 (W_ad 갈래와 같은 계면 · 다른 양).
- (c) **입계 · 기공 경로 (Fig. 7).** DEM bonded-particle 에서 입계 결합을 약하게 둔 모형이 세포형 망을 재현하는지 본다 (§용훈 포메이션 ②).

---

## 8. DFT / 계산 방법 ★

- **code / version**: 없음. 원자 단위 계산 0. 해석식 손 계산 (코드 · 소프트웨어 [미확인]).
- **functional / vdW / pseudo / k-points / ecut / supercell / DFT+U**: 해당 없음.
- **AIMD / MLIP**: 해당 없음.
- **무질서 처리**: 해당 없음 (glassy LPS 는 비정질 실험 시료).
- **연속체 모형** (p.8–10):
  - 2D 평면변형 · 1D 평형 (Eq. 1) · 강체 고체 전해질 + Coulomb 마찰 (Eq. 2) · Poisson 구속 (Eq. 3) · 열역학 정수압 상한 (Eq. 4) · LEFM 표면 균열 (Eq. 5, γ = 1.12).
  - 입력 h 300 nm · µ 0.5 · ν 0.3 · V_m 13 cm³ mol⁻¹ · K_IC 0.23 / 1.25 MPa m^½.
  - 출력 Fig. 10 (임계 ΔΦ · σ vs a).
- **특이사항**: Eq. 3 (마찰 구속 응력 분포) 은 Fig. 10 계산에 **쓰이지 않는다**. Fig. 10 은 Eq. 4 = Eq. 5 의 한계 사례만 쓴다. Eq. 3 은 '긴 필라멘트에서 끝 응력이 뒤로 새지 않는다' 는 정성 근거다.

---

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | 장치 도식: 고체 전해질 펠릿 아래 Li 박, 위 스프링 황동/Au 끝 (≈50 µm 반경 · ≈1 N), 비스듬한 현미경, galvanostat (− = 끝) — 크롭 봄 | 국소 도금 · 실시간 광학 침투 시험의 표준 배치. 명목 j 는 끝 면적 기준 · 접촉압 ≈127 MPa [카드 산술] 이 걸린다는 점을 함께 기억 |
| 2a–d | glassy LPS 갓 벽개 면 · 0.8 µA (≈10 mA cm⁻²) · 0 → 16 µAh · 표면 도금이 0.1 → ≈0.8 mm 로 퍼짐 · 균열 없음 — 크롭 봄 | '흠 없으면 면 위 도금' 대조군. b 라벨 (1 µAh / 3×10⁵ µm³) 은 산술 어긋남 |
| 2e–h | 같은 조건 · 다이아몬드 긁힘 (≈25 µm) 영역 · 표면 축적 없이 균열 실루엣 (≈1.5 mm) · 열림 — 크롭 봄 · 칸별 전하 표기 없음 | Griffith 시나리오의 대표 사진. 흠 깊이 25 µm 은 원문에서 유일한 측정 흠 크기 |
| 3a,b | 단결정 LLZTO AFM: 400 grit rms 200 nm · 50 nm 연마 rms 4 nm (10×10 µm) — 쪽 그림으로 봄 | rms 는 최대 흠을 대표하지 않는다는 예 (원문 스스로 강조) |
| 3c–f | 같은 면 SEM: 400 grit ≈10 µm 특징 · 연마 자국 폭 ≈0.4 µm — 쪽 그림으로 봄 | 흠 '폭' 만 보이고 '깊이' 는 가정 (30–50 · 0.4–1 µm) — 입력 불확실성 표지 |
| 4a–d | 단결정 LLZTO (4 nm rms) · Au · 5 mA cm⁻² · 0 → 2 µAh · 0.7–0.9 µAh 사이 균열 출현 · ≈0.9 → ≈1.3 mm 성장 — 크롭 봄 | G = 61 GPa 계도 1 µm 급 흠에서 뚫린다는 증거. 전하 ↔ 전극 면적 산술 의심 (§14 ⑦) |
| 5a,b | 단결정 LLZTO · 1 mA cm⁻² 단락 뒤 여러 균열 · 반 두께 연마 후에도 Li 찬 균열 — 쪽 그림으로 봄 | 단락 경로 특정 실패 ('not identified') — 사후 단면의 한계 |
| 6a–c | β-Li₃PS₄ · 4 µA (≈50 mA cm⁻²) · 2 min · 끝 밑으로 퍼지는 석출 — 쪽 그림으로 봄 | 냉간 압축 황화물은 고전류에서 표면보다 내부로 간다 |
| 6d | 투과 광학상 — 내부 가지 망 (1 mm 막대의 두세 배 너비) — 쪽 그림으로 봄 | DEM · 상장 모형의 형태 대조 표적 |
| 6e | 압축 표면 SEM — ≈200 nm 규모 기공/균열 — 쪽 그림으로 봄 | 700 MPa 냉압 황화물의 표면 흠 규모 (깊이 미측정) |
| 7a–d | β-Li₃PS₄ 파면 SEM (SE/BSE) — Li 세포형 망이 응집체를 감쌈 · 연성 필라멘트 · 이송 상자 효과 — 쪽 그림으로 봄 | 입계 · 기공 경로 → DEM 입계 약결합 가정의 정성 근거 |
| 8a | 2 µA 정전류 전압: 수 분 급강하 뒤 평탄 (LPS ≈0.17 V · LLZTO ≈0.13 V) · LLZTO 계단 — 쪽 그림으로 봄 | '전압 = 망 전진 감시' 방법 · 자기 정지 가설. 시점 표기 어긋남 (§14 ⑥) |
| 8b | 0.025 µA s⁻¹ 경사 · 직선 대비 음의 편차 ≈9 · ≈15 µA — 쪽 그림으로 봄 | 임계 전류 재개 지표. **어느 물질이 9 인지 본문 ↔ 캡션 충돌** — 인용 시 그림 · 캡션 쪽을 따르고 충돌을 밝힌다 |
| 8c | ±2 µA 얕은 순환 · 7 사이클 (14 h) 단락 · 순 5 µAh — 쪽 그림으로 봄 | 순환이 임계를 낮춘다는 관측 → 열 · 전기 순환 손상 누적 논의의 문헌 근거 (가설 수준) |
| 9 | 마찰 구속 Li 필라멘트 도식 — 끝 최대 σ_xx · 옆면 전단 · h ≈300 nm — 쪽 그림으로 봄 | Eq. 1–3 의 기하. 마찰 τ = µσ 가 Li 항복으로 상한 걸리지 않은 점 주의 (§10) |
| 10 | 임계 ΔΦ · σ_0,max vs 흠 크기 (a^−½) · glassy LPS · LLZTO 곡선 · 시편별 흠 띠 (0.4–1 · 25 · 30–50 µm) — 쪽 그림으로 봄 | **핵심 그림.** ΔΦ_c = V_m K_IC/(Fγ√(πa)) 지도. 우리 계 (K_IC 미상) 에 쓰려면 K_IC 부류 표지가 필요 |
| S1 | EIS Nyquist: sc-LLZTO 0.2 · pc-LLZTO 0.16 · β-Li₃PS₄ 0.2 mS cm⁻¹ — 쪽 그림으로 봄 | 시편 전도도 확인. pc-LLZTO 는 투영 절편 (맞춤 상세 없음) |
| S2 | XRD: β-Li₃PS₄ (사방정) · 다결정 LLZTO (입방 garnet) 단상 — 쪽 그림으로 봄 | 시편 상 확인 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **과전압을 재지 않았다.** 모형의 핵심 입력 ΔΦ 는 측정되지 않았다. 원문도 'experimentally challenging' 이라 인정한다 (p.10). 검증은 '임계 ΔΦ 가 전체 전압강하 (≈0.4 V) 보다 훨씬 작다 → 쉽게 닿는다' 는 **양립성 논증** 뿐이다. 이 논증은 흠 크기를 몇 배 틀려도 깨지지 않는다. 그래서 모형을 반증할 수 없다.
2. **흠 크기 대부분이 가정이다.**
   - 측정한 것은 glassy LPS 긁힘 깊이 (≈25 µm) 하나다.
   - 400 grit 30–50 µm 은 문헌 경험칙 [48], 연마 0.4–1 µm 은 폭 + 'possibly deeper', β-Li₃PS₄ 1 µm 은 'Assuming'.
   - Fig. 10 의 비교는 가정 위의 계산이다.
3. **거칠기 대조가 흠 크기 의존성을 판별하지 못했다.** 모형은 400 grit (12–16 mV) 와 연마 (85–135 mV) 사이에 약 7 배 차이를 예측한다 [카드 산술]. 실험 (13 셀) 은 단락 단계가 같았다. 원문은 '둘 다 supercritical' 로 정리했다. 그러나 이것은 모형을 **시험하지 못한** 결과다. 계단이 0.5 → 1 → 5 mA cm⁻² 로 거칠어서 차이를 가릴 해상도가 없었을 수 있다 (우리 추론).
4. **K_IC 를 빌려 썼다.**
   - β-Li₃PS₄ 는 glassy LPS 값 (0.23) 을 쓴 것으로 산술이 맞는다.
   - 단결정 LLZTO 는 다결정 LLZO 값 [54] (1.25) 을 썼다. 단결정은 입계 강인화가 없고 벽개면 방위 의존이 있을 수 있다 (우리 추론).
   - 'Measured fracture toughness of LLZTO' (Fig. 10 캡션) 라는 표현은 이 연구가 잰 것처럼 읽힌다.
5. **Eq. 2 의 마찰이 Li 항복으로 상한 걸리지 않았다 (우리 추론).**
   - τ_s = µσ_yy 는 σ_yy 가 수십 MPa 면 τ_s 가 수 MPa 이상이 된다. 그러나 Li 의 항복 강도는 원문 스스로 0.5 MPa 라 적는다 (전단 항복 ≈0.25 MPa 수준).
   - [카드 산술 · 참고] τ_s 를 0.25 MPa 로 묶으면 Eq. 1 에서 dσ/dx ≈ −2×0.25 MPa / 0.3 µm ≈ −1.7 MPa µm⁻¹. 75 MPa 가 줄어드는 거리는 ≈45 µm 다. λ = 1 µm 보다 수십 배 길다.
   - 원문은 이 상한을 'For simplicity' 로 넘겼다. Fig. 10 은 정수압 한계라 직접 영향은 없다. 그러나 '긴 필라멘트에서 끝 응력이 새지 않는다' 는 Eq. 3 의 정성 근거는 약해진다.
6. **'강체 고체 전해질' (Eq. 2) 과 'LEFM 균열 진전' (Eq. 5) 이 한 모형 안에서 서로 다른 가정이다.** 앞은 고체 전해질 변형 0, 뒤는 탄성 균열 열림이다. 결합 해석 (고체 전해질 컴플라이언스 · 균열 열림과 Li 부피의 정합) 은 없다.
7. **h ≈ 300 nm 의 근거 그림이 없다.** 'was observed' 라고만 썼다. Fig. 7 은 β-Li₃PS₄ 망이고, Fig. 2 · Fig. 4 · Fig. 5 는 mm 척도 광학상이다.
8. **기계적 하중이 통제되지 않았다.** 황동 끝 ≈1 N 이 ≈50 µm 반경에 걸리면 명목 ≈127 MPa [카드 산술] 다. glassy LPS 25 µm 흠의 균열 진전 응력 (≈23 MPa, Eq. 5) 보다 크다. 같은 끝으로 흠 없는 면은 안 깨졌고 균열은 도금과 함께 자랐다. 그래도 접촉 응력이 흠 근처 균열 진전을 거들었을 가능성은 원문에서 다뤄지지 않는다.
9. **명목 전류밀도.** 모든 j 는 '초기' 끝 면적 · Au 면적 기준이다. Li 이 퍼지거나 가지 치면 국소 j 는 알 수 없다 (원문도 인정, p.7). '임계 전류밀도' 수치가 물질 간에 비교 가능한 형태로 나오지 않는다.
10. **반복 수와 통계.** 단결정 계단 시험 (4 + 9) 외에는 n 이 적혀 있지 않다. Fig. 8a–c 는 셀 하나씩으로 읽힌다. 온도 · Li 박 적층압 · Au 면적 · 두께도 없다.
11. **CCD 를 설명하겠다고 했으나 (p.9) 식으로는 설명하지 않았다.** ΔΦ ↔ j 연결 (계면 저항 · 동역학) 이 빠져 '임계 전류밀도' 는 정성 연결로 남는다.
12. **본문 · 캡션 · 산술의 어긋남이 여럿 있다** (§14). 특히 Fig. 8b 의 물질 뒤바뀜은 '어느 계가 더 높은 전류에서 재침투하나' 라는 결론 자체를 흔든다.
13. **다루지 않은 대안 기전.** 고체 전해질 내부의 전자 전도에 의한 Li 석출 · 계면 반응층 · 국소 가열은 원문에서 논의되지 않는다. 순환 가속의 원인 후보 셋도 시험되지 않았다.
14. **Monroe–Newman '불일치' 의 범위.** 원문 결론 (p.10) 은 'not the determining factor for typical high modulus, brittle inorganic electrolytes' 로 절제돼 있다. 초록의 'not consistent with the Monroe–Newman model' 은 '흠이 있는 취성 고체에서는 다른 기전이 지배한다' 로 읽어야 한다. 'M–N 이 틀렸다' 로 읽으면 안 된다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**논문이 쓴 분석**
- **EIS**: 최고 주파수 실축 절편 또는 등가회로 맞춤 투영 절편 → 전도도 (SI p.2). 회로 · 맞춤 소프트웨어 [미확인].
- **AFM**: rms 거칠기 (10 × 10 µm · 끝 반경 7 nm).
- **레이저 주사 현미경**: 긁힘 깊이 ≈25 µm (장비 [미확인]).
- **SEM SE/BSE 대비**: Li 판별 (연성 필라멘트 + 낮은 BSE).
- **전압 → 저항 감시**: 경사 시작 저항으로 그은 직선 (Fig. 8b 점선) 과 측정의 음의 편차 = 망 전진.
- **전하 → Li 부피 환산**: Q·V_m/F (본문 · 그림 라벨 전부).
- **해석식**: Eq. 3–5 · Fig. 10 은 Eq. 4 = Eq. 5 의 곡선.

**우리가 한 판독 (이 digest)**
- 크롭 Fig. 1 · Fig. 2 · Fig. 4: 칸마다 1 mm 막대와 눈으로 비교 (±0.2 mm · 경사 시야라 깊이 방향 오차 더 큼).
- 쪽 그림 Fig. 8a–c · Fig. 10 · Fig. S1 · Fig. S2: 가장 가까운 두 눈금으로 보간. 쪽 그림 해상도라 오차를 크게 잡았다 (V ±0.03–0.05 · µA ±1 · min ±0.5 · mV ±30 · Ω·cm ±500 · 2θ ±0.3–0.5°).
- [카드 산술] 전부: 끝 면적 · 석출 속도 · 부피 환산 · Eq. 4–5 재계산 · 순환 구간 합 · 경사 시간 · 접촉압 · G_c 참고 환산.

---

## 12. 적용 인사이트 ★

- ① **'1 mV ≈ 7.4 MPa'** (Eq. 4 · V_m 13 cm³ mol⁻¹ [카드 산술]). 갇힌 Li 도금이 만드는 압력의 열역학 상한을 과전압 하나로 잡는 식이다. 우리 DEM · FEM 하중 경계, Ag–C 인터레이어 기공 속 압력의 상한 산정에 바로 쓴다. 단 ΔΦ 가 '어느 두 점 사이 전위차인가' 를 정의해야 한다 (원문도 측정 못 함).
- ② **흠 1 µm 기준 임계값: 황화물급 (K_IC 0.23) ≈16 mV · garnet 급 (1.25) ≈85 mV** [카드 산술 · Eq. 4–5]. a^−½ 로만 줄어든다. 공정이 남기는 최대 흠이 µm 급이면 정상 셀 과전압 안에서 대부분 초임계다. '재료를 바꾸는 것보다 최대 흠을 줄이는 것' 이 같은 무게라는 원문 결론 ('scrupulous attention to minimize interfacial defects') 의 정량 근거다.
- ③ **argyrodite 의 K_IC 는 이 논문에도 없다.** 우리 DFT 는 2γ · 탄성까지만 준다. Fig. 10 같은 지도를 우리 계로 그리려면 'DFT 이상 벽개 부류' 로 표지한 K_I,ideal 을 쓰고, 실측 K_IC 와 같은 열에 두지 않는다.
- ④ **망의 자기 정지 (Fig. 8a) 와 순환 가속 (Fig. 8c).** 단방향보다 순환이 위험하다는 관측은 DEM 손상 누적 모형에서 '하중 반전마다 결합 손상 누적' 을 넣을 근거 (가설 수준) 가 된다.
- ⑤ **입계 · 기공 경로 (Fig. 7).** 냉간 압축 황화물 (우리 argyrodite 펠릿과 같은 공정군) 에서 Li 은 입자 응집체를 감싸며 간다. bonded-particle DEM 의 '입자 사이 결합 = 약한 고리' 가정과 형태가 맞는다.

---

## 13. 인용 가능 문장 (원문 그대로 · 쪽 표기)

1. "The nature of lithium plating depends on the proximity of the current collector to defects such as surface cracks and on the current density." (p.1)
2. "Lithium plating penetrates/infiltrates at defects, but only above a critical current density." (p.1)
3. "These results do not depend on the electrolytes shear modulus and are thus not consistent with the Monroe–Newman model for “dendrites.”" (p.1)
4. "The observations suggest that Li-plating in pre-existing flaws produces crack-tip stresses which drive crack propagation, and an electrochemomechanical model of plating-induced Li infiltration is proposed." (p.1)
5. "The onset of Li infiltration depends on solid-state electrolyte surface morphology, in particular the defect size and density." (p.1)
6. "Only in thin film batteries have Li metal negative electrodes paired with inorganic solid electrolytes (e.g., LiPON) been able to avoid dendrite penetration over extended cycling." (p.2)
7. "In these cases, the short circuit event was attributed to stresses created by molten sodium metal plating into cracks within the solid electrolyte bulk, resulting in crack propagation and eventual failure." (p.2)
8. "It is instead the propagation of lithium metal into a dense SSE, which requires opening of cracks against mechanical resistance, that is of interest." (p.2)
9. "Due to the low fracture toughness of LPS, measured to be only 0.23 MPa m1/2 in recent work,[45] atomically sharp surface flaws are undoubtedly produced." (p.2)
10. "No cracking or surface degradation of the LPS was evident, and the cell did not short-circuit during the experiment." (p.3)
11. "We interpret that the progressive crack opening is driven by the electroplating of lithium metal into one or more sharp flaws (Griffith flaws) at the surface of the SSE, despite the low yield strength of lithium metal (0.5 MPa),[46] which might otherwise suggest that it should be able to flow and deposit on the surface." (p.3)
12. "Since the ANSI 400 grit specification corresponds to a D50 particle size of 22 µm, it is reasonable to assume that LLZTO surfaces ground with this grit size have surface cracks extending 30–50 µm into the SSE." (p.3)
13. "The cells reached a short-circuit state in all cases during the 1 or 5 mA cm−2 steps, with no apparent correlation in short-circuit conditions with surface roughness." (p.4)
14. "The absence of any clear differentiation in the current density at which crack propagation occurs for the rough and smooth suggests that both surfaces contain defects of sufficient severity to be “supercritical” under present electrodeposition conditions." (p.4)
15. "Since multiple cracks were created under the sputtered gold electrode, the specific crack responsible for the short circuit was not identified." (p.5)
16. "These results conducted on the polished LLZTO show at practical current densities (1 and 5 mA cm−2), lithium metal penetration can occur from an electrode–SSE interface with starting defect size as small as ≈1 µm." (p.5)
17. "Upon inspection, it was clear that the majority of lithium deposition occurred within the bulk of the β-Li3PS4 pellet and not on the surface, as can be seen in Video S1 (Supporting Information)." (p.6)
18. "The electrodeposited lithium metal has propagated in a cellular manner, along pore channels, grain boundaries, or both." (p.6)
19. "Before a short-circuit occurs due to complete lithium metal penetration, there is typically a decrease in cell resistance as the lithium metal network advances through the solid electrolyte." (p.6)
20. "A plausible interpretation of the cell voltage stabilization is that the lithium metal network branching during growth decreases the local current density at the filament tips to a value below a critical current density necessary for propagation." (p.7)
21. "We attribute this behavior to renewed penetration of the solid electrolyte occurring as the current density at the leading asperities of the lithium metal network reaches a critical value, although the specific local value of current density is not easily established given the extensive crack branching." (p.7)
22. "Perhaps more critically, a comparison of the results in Figure 8b,c indicates that galvanostatic cycling has lowered the critical current density at which metal deposition advances through the solid electrolyte, since short-circuiting occurs in Figure 8c under only 2 µA." (p.8)
23. "Indeed, it is unclear whether the term “dendrite” applies to such metal penetration structures, given the metallurgical definition of a dendrite as originating from the kinetically determined amplification of an interfacial perturbation." (p.9)
24. "For simplicity, however, it is assumed that the solid electrolyte is rigid and the shear stress at the surface is proportional to the normal force, such that τs = µ σyy, where µ is the friction coefficient." (p.9)
25. "The analysis leading to Equation (3) assumes that the filament length significantly exceeds λ (i.e., by setting the stress to zero far away from the tip)." (p.9)
26. "This relationship shows that even a relatively small overpotential can lead to substantial stress. For example, an overpotential of ΔΦ = 10 mV corresponds to σo,max ≈ 75 MPa." (p.9)
27. "In this situation note that there is no deviatoric component to the stress tensor and thus the low yield stress of lithium metal is not relevant (i.e., plastic flow will not occur)." (p.10)
28. "The higher overpotential for the polished LLZTO specimen is also plausible, and here it is quite possible that the actual threshold value is somewhat lower because of the inherent challenges associated with estimating the maximum flaw size for the polished surface." (p.10)
29. "Precise measurement of the plating overpotential is experimentally challenging since there are several potential drops within the cells to be resolved." (p.10)
30. "Thus, the prevailing failure mechanism in brittle solid electrolytes is Griffith-like, and differs from the amplification of kinetic perturbations at the metal interface that results in dendrite growth in liquid electrolytes." (p.10)
31. "The results suggest that the shear-modulus criterion proposed by Monroe and Newman for prevention of dendrites is not the determining factor for typical high modulus, brittle inorganic electrolytes." (p.10)
32. "It is suggested that stabilization of inorganic solid electrolyte interfaces against lithium metal penetration will require scrupulous attention to minimize interfacial defects." (p.10)

**랩 표기 초안 (영문 · 우리 문장 · 인용 시 [Porz17])**
- "Porz et al. showed that Li penetration through glassy LPS, β-Li₃PS₄ and garnet LLZTO is governed by pre-existing surface flaws rather than shear modulus, and estimated via a Griffith criterion that ~10⁰–10² mV of plating overpotential suffices to extend µm-scale flaws [Porz17]. The overpotential itself was not measured, and most flaw sizes were assumed."

---

## 14. 주의 / 한계 (인용 규율)

**인용 규율**
- 이 논문의 '임계 과전압' 은 **계산값** (Eq. 4–5) 이다. 측정값처럼 인용하지 않는다.
- K_IC 0.23 · 1.25 는 **다른 논문의 실측값** ([45] · [54]) 이다. 이 연구가 잰 것으로 쓰지 않는다. 단결정 LLZTO · β-Li₃PS₄ 고유 값이 아니다.
- '흠 1 µm 에서도 침투' (p.5) 의 1 µm 은 **가정한 최대 흠** 이다.
- 전류밀도는 **명목 · 초기** 값이다 (끝 면적 · Au 면적).
- 우리 탄성 값 (E/B/G) 으로 Li 침투 억제를 말하는 데 이 논문을 끌어오지 않는다. 오히려 반대 근거다.
- 실측 K_IC 부류와 DFT 2γ · W_sep · W_ad 부류를 같은 줄에 두지 않는다. §3d 의 G_c 는 참고 환산이며 표 등재 금지다.
- Video S1 은 안 봤다. 영상 내용을 인용할 때는 본문 p.6 문장만 쓴다.
- 쪽 그림으로 읽은 Fig. 8 · Fig. 10 · Fig. S1 · Fig. S2 판독값은 크롭으로 다시 확인하기 전까지 '±' 를 빼지 않는다.

**원문 내부 불일치 (확인한 산술과 같이)**
- ① **Fig. 8b 임계 전류의 물질 뒤바뀜.**
  - 본문 p.7: '≈9 µA for the polycrystalline LPS sample and ≈15 µA for the polycrystalline LLZTO'.
  - 캡션 p.8: '≈9 and ≈15 µA for the polycrystalline LLZTO and β-Li₃PS₄, respectively'.
  - 쪽 그림 (크롭 아님): 'Advancement of lithium network' 화살표가 poly-LLZTO 곡선 ≈9–10 µA, poly-LPS 곡선 ≈14–15 µA 를 가리킨다 → 그림은 캡션 쪽이다.
- ② **24 h 단방향의 전하 ↔ 부피.**
  - 원문 p.7: '46 µA h charge passed, 1.15 × 10⁷ µm³'.
  - 원문 자체 환산: 16 µAh ↔ 8×10⁶ · 2 µAh ↔ 1.0×10⁶ · 5 µAh ↔ 2.5×10⁶ → ≈0.5×10⁶ µm³ µAh⁻¹.
  - 그 환산으로 46 µAh ≈ **2.2–2.3×10⁷ µm³** [카드 산술] → 약 2 배 차이.
  - 2 µA × 24 h = **48 µAh** (원문 46).
  - p.8 'about an order of magnitude smaller' 는 전하로 46/5 = 9.2 배 (맞음) 다. 인쇄된 부피로는 1.15×10⁷ / 2.5×10⁶ = 4.6 배다.
- ③ **Fig. 2b 라벨.** '1 µAh / 3×10⁵ µm³' 는 1 µAh × V_m/F = 3.6 mC / 96485 × 13 cm³ mol⁻¹ = **4.85×10⁵ µm³** 와 어긋난다. 같은 그림의 4 µAh / 2×10⁶ · 16 µAh / 8×10⁶ 은 맞다.
- ④ **glassy LPS 25 µm 흠.** p.10 '>25 MPa … >3.1 mV'. Eq. 5: 0.23 MPa m^½ / (1.12 × √(π × 25×10⁻⁶ m)) = **23.2 MPa** → Eq. 4: 23.2 MPa / 7.42 MPa mV⁻¹ = **3.1 mV**. 25 MPa 이면 3.4 mV. 3.1 mV 는 산술과 맞고 25 MPa 는 반올림 또는 오기로 보이나 단정하지 않는다.
- ⑤ **참고문헌 번호.**
  - §2.1 (p.8) 'Monroe and Newman,[12,13]' — [12] = Takada (*Acta Mater.* 2013), [13] = Jung et al. (*Isr. J. Chem.* 2015). 서론의 Monroe–Newman 은 [21,22].
  - p.6 'fracture toughness of LPS (0.23 MPa m1/2).[46]' — [46] 은 Schultz Fermilab memo (Li 항복). p.2 · p.10 은 [45].
  - [28] 과 [53] 은 같은 문헌 (Ishiguro et al., *J. Electrochem. Soc.* 2013, 160, A1690) 의 중복. 참고문헌 쪽 그림 p.12 에서 대조했다.
- ⑥ **Fig. 8a 시점.**
  - 본문 p.7: 안정화 '≈5 min' · 계단 'at about 4 min'.
  - 쪽 그림 (크롭 아님): 그늘 영역 ('Li filament network growth') 끝 ≈3.5 min · LLZTO 계단 ≈2–3 min. 해상도 한계로 확정하지 않는다.
  - 같은 문장의 'LLZTO crystal' 은 다결정 시편이다.
- ⑦ **Fig. 4 전하 ↔ 전극 면적 (의심 · 확정 아님).**
  - 5 mA cm⁻² × 15 min 에 2 µAh → 평균 8 µA → 전극 면적 **1.6×10⁻³ cm² (0.16 mm²)** [카드 산술].
  - 크롭 판독 Au 전극 ≈1.2–1.3 mm 각 (≈1.5 mm²) → 약 10 배 차이.
  - 경사 시야 · Au 면적 미기재라 오기로 단정하지 않는다.
- ⑧ **결론의 전류 범위.** p.10 'For current densities up to 5 mA cm⁻², only the as-fractured surface of glassy LPS has lithium metal deposition at the surface alone'. 그러나 glassy LPS 시험은 ≈10 mA cm⁻² (p.2 · Fig. 2 캡션) 였다.
- ⑨ **'Measured fracture toughness of LLZTO'** (Fig. 10 캡션). 이 연구가 잰 값이 아니고 다결정 LLZO 문헌값 [54] 이다. 'five times' 는 1.25/0.23 = 5.4.
- ⑩ **저자명 · 판권 연도.** 본문 · SI 표지 'Henry L. Thaman' ↔ SI p.2 'Harry Thaman'. SI p.2 판권 '2016' ↔ SI 표지 · 본문 '2017'.
- ⑪ **β-Li₃PS₄ 표면 흠.** Fig. 6e 캡션 '≈200 nm length scale' ↔ p.10 '≈0.2 µm width'. 길이와 폭 표현이 다르다.
- ⑫ **15 min 전하.** 2 µA × 0.25 h = 0.50 µAh (원문 0.48). 반올림 수준이다.
- ⑬ p.9 'The growing cracks in the experiments, as seen in Figures 2, 3, 4, 5, 6, 7'. Fig. 3 은 도금 전 표면 (AFM/SEM) 으로 자라는 균열이 없다.

**남은 [미확인]**
- 시험 온도.
- Li 원판 적층압.
- Au 전극 면적 · 두께.
- β-Li₃PS₄ · 단결정 LLZTO 의 K_IC.
- h ≈ 300 nm 측정 근거.
- 다결정 LLZTO 의 흠 · 표면 준비 · 크기.
- glassy LPS · β-Li₃PS₄ 의 계단 CCD 값.
- EIS 등가회로.
- Video S1 내용.
- K_IC 측정법 ([45] · [54]).
- Fig. 2e–h 각 칸의 시점.

---

## 15. 기법 용어 미니사전

- **Griffith flaw (그리피스 흠)**: 끝이 원자 단위로 날카로운 기존 균열. 응력 확대로 낮은 외력에서도 진전한다.
- **LEFM (선형 탄성 파괴역학)**: 균열 끝 응력장을 K (응력 확대 계수) 로 나타내는 이론. K ≥ K_IC 면 진전한다.
- **K_IC (파괴 인성, mode I)**: 재료가 버티는 임계 K (MPa m^½). 실측량이며 미세구조 · 공정을 포함한다. DFT 2γ (이상 벽개 에너지) 와 부류가 다르다.
- **γ (형상 계수, 이 논문)**: 표면 균열 형상 보정 1.12 (Eq. 5). 표면 에너지 γ 와 기호가 같으니 주의.
- **G_c (임계 에너지 해방률)**: K_IC²(1−ν²)/E (평면변형). 원문에 없음.
- **Monroe–Newman 기준**: 고체 전해질 G 가 Li 의 약 두 배 이상이면 계면 섭동 성장이 억제된다는 선형 안정성 결과 [21,22].
- **임계 전류밀도 (CCD)**: 그 이상에서 Li 침투 · 단락이 시작되는 전류밀도. 이 논문에서는 계단 · 경사 · 순환 시험으로만 다룬다.
- **정전류 (galvanostatic)**: 전류를 고정하고 전압을 기록하는 시험.
- **과전압 ΔΦ**: 평형 대비 도금 구동 전위차. Eq. 4 로 정수압과 이어진다.
- **정수압 · 편차 응력**: 응력 텐서의 등방 성분과 나머지. 편차가 0 이면 금속도 소성 흐름하지 않는다.
- **평면변형**: 한 방향 (z) 변형률 0 가정.
- **Poisson 비 ν**: 축 압축 시 옆 팽창 비율 (가정 0.3).
- **마찰 계수 µ**: 계면 전단/수직 응력 비 (가정 0.5).
- **rms 거칠기**: 높이 편차의 제곱평균제곱근. 최대 흠을 대표하지 않는다.
- **Czochralski 법**: 용융물에서 종자를 회전 인상하며 단결정을 기르는 법.
- **SE / BSE**: SEM 이차전자 (형상) / 후방산란전자 (원자번호 대비 · Li 는 어둡다).
- **supercritical (초임계) 흠**: 주어진 조건에서 이미 진전 판정을 넘는 크기의 흠.
- **세포형 (cellular) 망**: Li 이 입계 · 기공을 따라 응집체를 감싸는 벌집 모양 침투.

---

## 16. 인용 카드에 돌려줄 답 (이 호출에서는 남의 카드를 못 본다 · 메인이 반영)

- 이 논문이 인용한 문헌 가운데 litdb 에 카드가 있을 법한 것 (원문 표기 그대로 · 메인 세션이 INDEX 대조):
  - [26] E. J. Cheng, A. Sharafi, J. Sakamoto, *Electrochim. Acta* 2017, 223, 85.
  - [33] R. D. Schmidt, J. Sakamoto, *J. Power Sources* 2016, 324, 126.
  - [34] A. Sharafi, H. M. Meyer, J. Nanda, J. Wolfenstine, J. Sakamoto, *J. Power Sources* 2016, 302, 135.
  - [45] F. P. McGrogan, T. Swamy, S. R. Bishop, E. Eggleton, L. Porz, X. Chen, Y.-M. Chiang, K. J. Van Vliet, *Adv. Energy Mater.* 2017, 7, 1602011.
  - [54] J. Wolfenstine, H. Jo, Y.-H. Cho, I. N. David, P. Askeland, E. D. Case, H. Kim, H. Choe, J. Sakamoto, *Mater. Lett.* 2013, 96, 117.
  - [21] C. Monroe, J. Newman, *J. Electrochem. Soc.* 2004, 151, A880.
  - [22] *J. Electrochem. Soc.* 2005, 152, A396.
  - [32] J. Li, C. Ma, M. Chi, C. Liang, N. J. Dudney, *Adv. Energy Mater.* 2015, 5, 1401408.
- 위 [26] · [33] · [34] · [54] 는 Jeff Sakamoto 공저 문헌이다. 이 논문 자체는 Sakamoto 공저가 아니다 (🏷 배지 붙이지 않음).
- 이 논문을 인용한 litdb 카드는 이 호출에서 확인할 수 없다.

---

## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳

| 트랙 (1저자) | 이 논문이 주는 것 (쪽 · 그림 · 표 · 식 번호) | 우리 쪽 위치 (파일 경로만) | 다음 / 사용자 결정 (권고 한 줄) |
|---|---|---|---|
| ① W_ad (DEM-DFT · 점착 · 1저자 사용자) | Eq. 5 LEFM 판정 (p.10) · K_IC glassy LPS 0.23 [45] · polycrystalline LLZO 1.25 [54] (**실측 K_IC 부류** · 인용값) · 2γ · W_sep · W_ad 는 **없음** | `kb/projects/wad_*` · `db/properties/adhesion.json` | W_ad 표에 넣지 말고 '🔨 취성 파괴 · 벽개 · 입계 분리' 절에 실측 K_IC 부류로만 둔다. DFT 2γ 와 같은 줄 금지 |
| ② DEM (입자 파괴 · bonded-particle · 1저자 사용자) | Fig. 7 세포형 망 (입계 · 기공 경로) · Fig. 6d 가지 망 · Eq. 3 (µ 0.5 · ν 0.3 가정 · λ 1 µm) · Li 항복 0.5 MPa (p.3) · Eq. 4 압력 · Fig. 8c 순환 가속 | `litdb/INDEX_DEM.md` · `comparison_vs_ours_DEM.md` §I | 결합 파괴 판정 검증에 Eq. 5 (a^−½) 를 쓰되 흠 크기 · K_IC 를 입력으로 밝힌다. µ · ν 는 가정값이라 보정 근거로 쓰지 않는다 |
| ③ 우리 DFT 기준선 (탄성 · 표면 에너지 · 1저자 사용자) | 전단 탄성률 Li 4.2 · LPS 8.3 · garnet 61 GPa (p.8) → 'G 는 침투 결정 인자가 아님' (p.10) · 표면 에너지 γ 값 없음 | `db/properties/elastic.json` · `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` (γ 대조) | comparison C 축에 '우리 탄성 값으로 Li 침투 억제를 주장하지 않는다 (Porz17)' 문구를 넣을지 결정 |
| ④ [혁주] LZO 코팅 NCA \| Li₆PS₅Cl 계면 (1저자 혁주 · 사용자 = 계산) | — (음극 Li 침투 논문 · 양극 코팅 계면은 원문 범위 밖) | `kb/projects/hyeokju_lzo_interface_2026_11_16.md` | — |
| ⑤ 우주배터리 (극한 열환경 · 열 사이클 균열 · 1저자 사용자) | 열 사이클 · 온도 의존은 **원문에 없음** (시험 온도도 [미확인]). 흠 크기 판정식 Eq. 5 만 일반 도구로 닿는다 | `kb/projects/space_battery_track_2026_11_29.md` | 열 균열의 근거로 인용하지 않는다 (원문에 없음). 판정식 차용만 메모 |
| ⑥ CEI (Nd 계면 · 1저자 실험 쪽) | — | — | — |
| ⑦ Ag–C 인터레이어 과제 (균열) | Eq. 4 (갇힌 Li 도금 압력 · 10 mV ≈ 75 MPa · p.9) · 'gold readily alloys with lithium … negligible nucleation barrier' (p.3–4) · 순환이 임계 전류를 낮춤 (Fig. 8c · p.8) | `litdb/papers/park2025_li_kinetics_agc_porous_interlayer_reservoir_free.md` | 인터레이어 기공 속 Li 압력 상한 산정에 Eq. 4 를 쓰되 ΔΦ 의 정의 (어느 두 점 사이 전위차) 를 먼저 정한다 |

<!-- 끝 보고
slug: porz2017_li_metal_penetration_inorganic_se
크롭 12 장 (그림 12 · 표 0) — 본 것 3 (Fig. 1 · Fig. 2 · Fig. 4) / 안 본 것 9 (Fig. 3 · 5 · 6 · 7 · 8 · 9 · 10 · S1 · S2 — 크기 상한).
  안 본 9 장은 document 블록의 쪽 그림으로 봤고 '쪽 그림으로 봄 (크롭 아님)' 으로 표지했다. Video S1 (mp4) 안 봄.
핵심 값:
  ① Eq. 4: ΔΦ 10 mV → σ_o,max ≈ 75 MPa (= 7.42 MPa mV⁻¹ · V_m 13 cm³ mol⁻¹).
  ② Eq. 4+5 임계 과전압: glassy LPS 25 µm 흠 3.1 mV · 단결정 LLZTO 30–50 µm 12–16 mV · 0.4–1 µm 135–85 mV · β-Li₃PS₄ 1 µm 16 mV (K_IC 0.23 [45] / 1.25 [54] · γ 1.12).
  ③ 단결정 LLZTO 13 셀 모두 1 또는 5 mA cm⁻² 단계에서 단락 (거칠기 무관) · ±2 µA 순환 7 사이클 (14 h) 단락 vs 단방향 24 h 무단락.
원문 내부 불일치 (13 건, §14):
  · Fig. 8b 본문 ↔ 캡션 물질 뒤바뀜 (9/15 µA · 그림은 캡션 쪽).
  · 46 µAh ↔ 1.15×10⁷ µm³ (환산상 ≈2.2×10⁷).
  · Fig. 2b 1 µAh/3×10⁵ µm³ (환산상 4.85×10⁵).
  · 25 MPa ↔ 3.1 mV (Eq. 5 는 23 MPa).
  · 참고문헌 번호 오기 ([12,13] · [46]) · [28]=[53] 중복.
  · Fig. 8a 시점 (판독 의심).
  · Fig. 4 전하 ↔ 전극 면적 (판독 의심).
  · 결론 '5 mA cm⁻²' ↔ glassy 10 mA cm⁻².
  · 'Measured' K_IC of LLZTO.
  · Henry/Harry Thaman · SI 판권 2016.
남은 [미확인]: 시험 온도 · Li 박 적층압 · Au 전극 면적/두께 · β-Li₃PS₄ 와 단결정 LLZTO 고유 K_IC · h ≈300 nm 근거.
못 한 것:
  · Video S1 시청.
  · 크롭 9 장 직접 확인 (특히 Fig. 8 · Fig. 10 판독 재확인 · Fig. 8b 화살표 위치).
  · [45] · [54] 원문의 K_IC 측정법 대조.
  · INDEX · comparison · talk 대기열 확인 · git (메인 세션 몫).
INDEX 행 제안:
  | porz2017_li_metal_penetration_inorganic_se | Porz · … · Chiang (Adv. Energy Mater. 2017) — 표면 흠에 도금된 Li 의 정수압 (ΔΦ·F/V_m, 10 mV≈75 MPa) 이 Griffith 판정을 넘어 LPS 유리 · β-Li₃PS₄ · LLZTO (단 · 다결정) 를 뚫는다 · G 무관 · 임계 과전압 vs 흠 크기 (Fig. 10) · 과전압 미측정 · 흠 크기 대부분 가정 | exp + 해석 모형 | ✅ |
comparison_vs_ours 에 넣을 점 (C 기계 축):
  · Monroe–Newman 전단 탄성률 기준은 침투 결정 인자가 아니다 (G 8.3 vs 61 GPa 모두 침투). 우리 E/B/G 로 Li 침투 억제를 주장하지 않는다.
  · 침투 저항 = K_IC (실측 부류) × √(최대 흠). DFT 2γ 와 부류가 달라 같은 줄에 두지 않는다.
-->
