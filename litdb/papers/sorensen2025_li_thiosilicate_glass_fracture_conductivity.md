<!-- digest 표준 양식 (paper-level STANDALONE) — digest 2026-12-07 · Claude API (litdb-curator 절차) · API 1 회 호출로 작성 · 파일 · 명령 · 인터넷 없음 · 공유 파일 (INDEX · comparison · properties · talk · git) 은 메인 세션이 한다.
     크롭 20 장 (본문 그림 8 · 본문 표 2 · SI 그림 10 · SI 표 0) · 전부 실행기 (tools/litdb/extract_figures.py) 크롭 · 손 크롭 없음.
     첨부로 본 그림 (16 장): fig_1 · fig_2 · fig_3 · fig_4 · fig_5 · fig_6 · fig_7 · fig_8 · fig_S1 · fig_S2 · fig_S3 · fig_S4 · fig_S5 · fig_S6 · fig_S7 · fig_S9.
       ⚠ fig_S3 크롭에는 아래 줄 두 칸만 있다 ((c) S removal · (d) Li removal · 라벨 · 면적 글자 없음). 위 줄 (a)(b) 와 면적 글자 (4900 · 4900 · 5042 · 5186 Å²) 는 SI p.4 쪽 그림과 글 층으로 읽었다.
     안 본 크롭 (4 장): fig_S8 · fig_S10 (크기 상한 6 MB 로 첨부되지 않음) → SI p.9 · p.11 쪽 그림으로 봤다 (크롭 아님 · 저해상이라 판독 오차를 크게 적었다).
       tab_1 · tab_2 → 본문 p.2 의 PDF 글 층으로 읽고, 부호 (−) 와 위첨자는 쪽 그림으로 대조했다.
     글 층 깨짐 (쪽 그림으로 확인한 글자로 적었다): '~' → 'B' · 지수의 '−' 빠짐 (10⁻⁴ → '104' · 10⁻⁵ → '105' · ps⁻¹ → 'ps1') · ρ → 'r' · ν → 'n' · σ → 's' · α₂ → 'a2' · ΔA∞ → 'DA1/DAN' ·
       Table 1 전하 S⁻¹·² → 'S1.2' · 중성자 산란 길이 −2.220 → '2.220'.
     쪽 표기: 본문 PDF p.1–11 = 인쇄 10331–10341 (p.n ↔ 10330+n) · SI PDF p.1–11 = SI 인쇄 쪽 1–11 (같다). 아래 'p.n' 은 본문 PDF 쪽, 'SI p.n' 은 SI 쪽이다.
     판독 = 눈금 보간 (가장 가까운 두 눈금) 만 했다 · 화소 단위 측정은 하지 않았다.
     우리 수치 (W · γ · 탄성 · 전도도 · Ea) 는 싣지 않는다 — 위치만 적는다 ([F] 값 규율). 코드 저장소 (github.com/soe-2912/LiSiS_study) 는 보지 못했다 — 병합 때 대조한다. -->

# Balancing fracture toughness and ionic conductivity in lithium thiosilicate glassy electrolytes — Sørensen et al. (*Phys. Chem. Chem. Phys.* **2025**, 27, 10331–10341)

> slug `sorensen2025_li_thiosilicate_glass_fracture_conductivity` · DOI `10.1039/d5cp00285k` · type `MD (고전 Buckingham + Coulomb · LAMMPS) — DFT · AIMD · MLIP 0 · 실험 0 (비교 실험값은 모두 인용)` · PDF `litdb/inbox/batch_fracture/7. Balancing fracture toughness and ionic conductivity in lithium thiosilicate glassy electrolytes.pdf` (본문 11 pp = 10331–10341) + `litdb/inbox/batch_fracture/7. Sup) Balancing fracture toughness and ionic conductivity in lithium thiosilicate glassy electrolytes.pdf` (SI 11 pp · Fig. S1–S10 · SI 표 0) · digested `2026-12-07` · status ✅ · 태그 **[외부]**
> elements: Li, Si, S
> methods: MD, elastic  (목록 밖 — 파괴 MD (Brochard 예비균열 · Irwin K_Ic) · S(Q) · Qⁿ · 결합 전환 (bond switching) · OVITO 표면 메시 · MSD · α₂ · Nernst–Einstein · non-affine displacement)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-07 · 메인 세션 대조 2026-12-07 — 숫자 (인쇄 줄) 35/36 (산술 1) · 코드 저장소 대조 (LAMMPS 입력) · 뜻 대조는 안 함

> **저자**: Søren S. Sørensen (a) · Daniel Boysen‡ (a) · Esben R. Lindbjerg‡ (a) · Helle N. Mortensen‡ (a) · Kaja T. Lippert‡ (a) · Sisse M. Diget‡ (a) · Zuzanna Konieczna‡ (a) · Matthieu Micoulaut (b) · Morten M. Smedskjaer\* (a). a = Department of Chemistry and Bioscience, Aalborg University, DK-9220 Aalborg, Denmark · b = Laboratoire de Physique Théorique de la Matière Condensée, Sorbonne Université, CNRS UMR 7600, 4 Place Jussieu, 75252 Paris Cedex 05, France. ‡ = 같은 기여 · \* 교신 (mos@bio.aau.dk) — p.1.
> 접수 2025-01-21 · 수리 2025-04-17 · 온라인 2025-04-18 (p.1). 라이선스 종류는 [미확인] — p.1 에 'Licence and permissions' 링크만 있다. 자금: Independent Research Fund Denmark (1127-00003) (SSS · MMS) · 계산 자원 CLAAUDIA · BioCloud (Aalborg University) · MM: Fondation MAIF · Chaire d'Excellence (Sorbonne Université–UNAM) · CNRS · Sorbonne Université (p.10). 이해충돌 없음 (p.10). 자료: "Examples of glass structures and analysis scripts may be found online at Github at https://github.com/soe-2912/LiSiS_study." (p.10).
> J. Sakamoto 는 저자가 아니다 — 참고문헌 [55] (Rangasamy · Wolfenstine · Sakamoto, *Solid State Ionics* 2012) 에만 나온다. INDEX 배지는 달지 않는다.
> 분류: litdb **W_ad (DEM-DFT) 갈래 · 🔨 취성 파괴 · 벽개 · 입계 분리** 절. 이 논문의 파괴 값 부류는 **고전 MD 파괴 계산** (K_Ic · σ_max · 역산 G_c) 이다. DFT · MLIP 벽개 · 분리 에너지 (2γ · W_sep · W_ad) 와도, 실측 G_c · K_IC 와도 부류가 다르다 (§0c).
> 🎤 관련 발표: 이 실행에서 확인하지 못했다 (`litdb/talks/*` 를 볼 수 없다 — 메인 세션이 grep 한다).

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ① 티오실리케이트 유리 조성 계열 MD — **힘장 출처** | Poitras & Micoulaut 의 Buckingham 꼴 쌍 퍼텐셜 (ref 21 = *Phys. Rev. B* 2023, **107**, 214205). "fitting of a Buckingham potential form to a number of crystalline lithium thiosilicate structures" (p.2). "parameterized to replicate two Li2S–SiS2 crystalline structures, in the present work we have used the force field in an extended composition range" (p.4). 식 (1) U_ij = A_ij e^(−r/ρ_ij) + q_i q_j / r_ij − C_ij / r_ij⁶. 매개변수는 Table 1 (§3a). | [인쇄] p.2 식 1 · Table 1 · p.4 |
| ① — **전하** | Si **+2.4** · S **−1.2** · Li **+0.6** (Table 1 위첨자 — 쪽 그림으로 부호 확인). 형식 전하 (+4 · −2 · +1) 에 0.6 을 곱한 값이다 [카드 산술]. 모든 x 에서 전기 중성: 2x·0.6 + (100−x)·2.4 − (200−x)·1.2 = 0 [카드 산술]. | [인쇄] Table 1 · p.2 |
| ① — **컷오프 · 장거리** | 단거리 컷오프 **8.0 Å** · Coulomb = PPPM ("practically with a shift from real- to inverse space calculations at 12 Å") · 정확도 **10⁻⁵** · 시간 간격 **1 fs** | [인쇄] p.2 §2.1 |
| ① — **원자 수 · 셀** | 구조 · 탄성 · 확산 계산은 **3000 원자** 입방 상자. 파괴 계산은 1 × 3 × 2 로 복제한 **18 000 원자**. 조성별 원자 수는 §3a 표 [카드 산술]. | [인쇄] p.2 §2.2 · p.3 §2.5 |
| ① — **조성 · 밀도** | x = **30 · 40 · 50 · 60** (xLi₂S–(100−x)SiS₂). 실험 밀도로 상자를 고정했다 (Table 2: 2.29 · 2.01 · 1.89 · 1.81 g cm⁻³ → 한 변 38.44 · 39.33 · 39.31 · 38.94 Å). 밀도와 상자는 서로 맞는다 (±0.002 g cm⁻³ · §3a) [카드 산술]. | [인쇄] Table 2 · refs 13, 27 |
| ① — **담금질 온도 · 냉각 속도 · 앙상블** | 1.4 Å 안에 원자가 없게 무작위 배치 → 최소화 → 300 K 10 ps → 100 ps 동안 2000 K 로 가열 → 2000 K 에서 100 ps 섞기 → **1 K ps⁻¹** 로 300 K 까지 냉각 (= 1.7 ns [카드 산술]) → 300 K 100 ps. "All steps were performed in the NVT ensemble using a Nosé–Hoover thermostat." 온도조절기 감쇠 상수 · 난수 시드 · 조성당 독립 시료 수는 [미확인]. | [인쇄] p.2 §2.2 |
| ② **파괴 인성 계산법** | Brochard 법 (ref 31). 18 000 원자 상자 한가운데에 **타원 예비균열**을 판다 (폭 = 상자의 5/24 · 높이 = 균열 폭의 1/5 = 상자 폭의 1/24) → 300 K NVT 1 ns + 최소화 → zz 방향으로 **1 % 씩 110 단계** 늘림 (매 단계 최소화 + NVT 10 ps → 10⁻³ ps⁻¹). 식 (9) G_c = (L_x L_y / ΔA∞) ∫ σ_z dL_z (ΔA∞ = OVITO 표면적) → γ = G_c / 2 → 식 (10) Irwin K_Ic = √(2γE / (1−ν²)) (E · ν 는 시뮬 값). 변형 속도 10⁻⁴ ps⁻¹ 대조 계산 = Fig. S1. | [인쇄] p.3 §2.5 · 식 9–10 |
| ② **강도 계산법** | 평균 응력-변형 곡선의 최댓값 = σ_max ("Ultimate strength", Fig. 3c). 값은 2.70 · 2.64 · 2.26 · 1.90 GPa (x = 30–60). 여러 시료의 평균인지, 시료 수는 몇인지는 [미확인]. | [판독] Fig. 3c (±0.02 GPa) · p.5 |
| ② **K_IC 값** | ≈0.258 · ≈0.170 · ≈0.134 · ≈0.124 MPa m^0.5 (x = 30–60). 본문 표현은 "~0.25 … to ~0.12". | [판독] Fig. 4 · Fig. S9 (±0.003) · [인쇄] p.6 · p.10 |
| ② **K_IC 판독식에 쓰인 G_c · γ** | 원문에는 G_c · γ 수치가 **인쇄되어 있지 않다**. K_Ic · E · ν 판독값으로 거꾸로 셈 (G_c = K²(1−ν²)/E): **0.41 · 0.31 · 0.26 · 0.27 J m⁻²** · γ = G_c/2 = 0.21 · 0.16 · 0.13 · 0.13 J m⁻² (§3d). | [카드 산술] (판독 → 역산) |
| ③ **이온 전도도와 파괴 인성의 맞바꿈** | Fig. S9: K_Ic vs σ_300K (로그축) 네 점 — (4.1×10⁻¹⁰, 0.258) · (3.2×10⁻⁸, 0.170) · (9.1×10⁻⁷, 0.134) · (5.2×10⁻⁶, 0.124). 본문은 "negative proportional relation … (−K_Ic ∝ log(σ))" 라고 쓴다. 인과 시험은 Fig. 8 (NAD vs MSD^1/2) 이고 결론은 "decoupling … two separate mechanisms". | [판독] Fig. S9 · [인쇄] p.9 |
| ④ **Li₂S–P₂S₅ 유리로 옮길 수 있는 것 / 없는 것** | 원문이 Li₂S–P₂S₅ 에 대해 주는 것은 인용 실측 K_Ic 둘 뿐이다: "0.2–0.3 MPa m^0.5" (ref 17 · p.2) · "0.23 MPa m^0.5 … from the length of indentation-induced radial cracks" (ref 44 · p.6). **P 힘장 매개변수 · P 계 시뮬레이션 · P 계 조성 추세는 원문에 없음.** 나누어 적으면 §0b. | [인쇄] p.2 · p.6 |
| ⑤ 계산 설정 — **균열 모양 · 변형 단계 · 온도** | 타원 예비균열 (위) · 단계당 1 % · 단계마다 최소화 + 10 ps NVT · 300 K · 110 단계 (결과 절은 "140%" · Fig. 3b 축은 0.4 → §14a 불일치 ③). 균열면 · 균열 길이 방향은 원문에 명시되지 않았다 — Fig. 3a 의 상자 가로세로비 (≈1.5) 로 보아 y (×3) 가 가로, z (×2) 가 당김 방향인 듯하다 [판독 · 추정]. | [인쇄] p.3 · p.5 · [판독] Fig. 3a |
| ⑤ — **탄성 계산 설정** | xx 를 0.05 % 씩 70 단계 (최대 3.5 % [카드 산술]) 늘려 C11. xy 전단을 0.1 Å 씩 70 단계 (최대 7 Å ≈ 공학 전단 변형 0.18 [카드 산술]) 줘서 C44 (선형 회귀). C12 = C11 − 2C44 (등방 가정) · 식 (5)–(8). 변형 중 온도 · 이완 여부 · 변형 속도는 [미확인]. | [인쇄] p.3 §2.4 |
| ⑤ — **확산 · 전도도 설정** | 온도마다 MSD 10 ns · 300 · 600 · 800 · 1000 · 1200 · 1400 · 1600 K. 600 K 미만은 "breakdown of ergodicity" 로 D · σ 를 내지 않음. D = MSD 기울기 / 6 (식 12) · Nernst–Einstein (식 13 · 교차상관 무시) · Arrhenius 로 Ea · 300 K 선형 외삽 (Fig. 7c). 식 13 의 Z_i 값 (부분 전하 0.6 인지 형식 전하 1 인지) 과 고온 런의 앙상블 · 부피는 [미확인]. | [인쇄] p.3 §2.6 · p.7–8 |
| ⑥ **부류 표지 (W_ad 갈래)** | 이 논문 = 고전 MD 계산값뿐이다 (K_Ic · σ_max · 역산 G_c). DFT 2γ · W_sep · W_ad 는 **원문에 없음**. 실측 K_Ic 는 Li₂S–P₂S₅ 인용값뿐이다 (§0c). | — |

### 0b. Li₂S–P₂S₅ (황화물 유리) 로 옮길 수 있는 것 · 없는 것

| 구분 | 내용 | 근거 |
|---|---|---|
| **옮길 수 있다 (절차)** | 예비균열 MD (타원 · 상자 1/24 높이 · 1 % 계단 + 최소화 + 10 ps) · 식 9 의 G_c 적분 · 식 10 Irwin · 변형 속도 대조 (×0.1) · 결합 전환 4 분류 · '종 제거 후 표면적 증가' 시험 · MSD → D → σ → Ea · α₂ · NAD-vs-MSD 2D 히스토그램 | p.3 · p.6–7 · p.9 |
| **옮길 수 있다 (점검 항목)** | 힘장의 E 가 실측보다 ×2 큰지 먼저 본다 (K_Ic ∝ √(G_c E) → E ×2 이면 같은 G_c 에서 K_Ic 는 ×√2 ≈ 1.41 [카드 산술]) · 최저 온도 MSD 가 한 번 뛰는 거리² 를 넘는지 · 300 K 외삽 폭 (1/T 가 두 배) | p.5 · p.8 · §10 |
| **옮길 수 없다** | 힘장 매개변수 (P 항 없음 · Li–Si–S 만 · 결정 2 개에 맞춤) · Si 중심 Qⁿ 정의 (P 망목의 Qⁿ 은 원문에 없음) · 이 논문의 K_Ic · σ 숫자 (다른 계 · E 과대) | Table 1 · p.4 |
| **원문에 없음** | Li₂S–P₂S₅ 에서도 Li₂S 를 늘리면 K_Ic 가 내려가는가 · P 계 탄성률 · 결합 전환 | — |
| **겉보기 일치 주의** | 시뮬 K_Ic 0.12–0.26 (Fig. 4) 은 Li₂S–P₂S₅ 실측 0.2–0.3 (ref 17) · 0.23 (ref 44) 과 범위가 겹친다. 그러나 시뮬 E 가 ×2 과대이고 계가 다르다 → **우연 일치일 수 있다**. 같은 줄에 두지 않는다. | p.2 · p.5 · p.6 |

### 0c. 부류 표지 — 이 digest 에 나오는 파괴 · 표면 값

| 부류 | 이 digest 의 값 | 위치 |
|---|---|---|
| 고전 MD 파괴 계산 (Buckingham · 300 K · 18 000 원자) — **K_Ic** | 0.258 · 0.170 · 0.134 · 0.124 MPa m^0.5 | [판독] Fig. 4 |
| 고전 MD 파괴 계산 — **σ_max** (나노 크기 극한 강도) | 2.70 · 2.64 · 2.26 · 1.90 GPa | [판독] Fig. 3c |
| 고전 MD 역산 — **G_c · γ** (원문 미인쇄) | G_c 0.41 · 0.31 · 0.26 · 0.27 J m⁻² / γ 0.21 · 0.16 · 0.13 · 0.13 J m⁻² | [카드 산술] §3d |
| 고전 MD — 변형 10 % 균열 내부 표면적 (30Li₂S 한 장면) | 4900 · 4900 · 5042 · 5186 Å² | [인쇄] Fig. S3 |
| **실측 (인용)** K_Ic — Li₂S–P₂S₅ 유리 | 0.2–0.3 (ref 17) · 0.23 (ref 44, 압입 방사 균열) MPa m^0.5 | [인쇄] p.2 · p.6 |
| **실측 (인용)** K_Ic — 산화물 유리 | 0.5–1.0 (ref 18 · p.2) · 0.6–0.9 (refs 18, 43 · p.6) MPa m^0.5 | [인쇄] |
| DFT · MLIP 벽개 · 분리 에너지 (2γ · W_sep · W_ad) | **원문에 없음** | — |

---

## 1. 한 줄 요약

고전 Buckingham 힘장 (Poitras–Micoulaut) MD 로 xLi₂S–(100−x)SiS₂ 유리 (x = 30–60) 를 담금질해 탄성률 · 예비균열 파괴 (K_Ic) · Li 확산 (σ · Ea) 을 같은 계에서 계산했다. 결과: **Li₂S 가 늘면 망목이 끊기며 (Qⁿ ↓) 탄성률 · σ_max · K_Ic (≈0.26 → ≈0.12 MPa m^0.5) 는 내려가고 σ 는 올라간다.** 저자는 이를 "전도도–인성 맞바꿈" 으로 제시한다. 다만 (i) 시뮬 E 는 실측의 약 2 배이고, (ii) K_Ic 하락의 상당 부분은 E 하락에서 온다 (역산 G_c 는 x = 50 → 60 에서 거의 그대로). (iii) 300 K 전도도 외삽 (Fig. 7c) 은 같은 논문의 Fig. 7a + 7b 와 x = 40–60 에서 1–1.5 자릿수 어긋난다 [판독 산술]. 그래서 **'추세 (방향)' 만 쓸 수 있고 숫자 · 맞바꿈의 기울기는 인용하지 않는다.**

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| S. S. Sørensen, … M. Micoulaut, M. M. Smedskjaer\* (9 인) | *Phys. Chem. Chem. Phys.* 2025, 27, 10331–10341 | 10.1039/d5cp00285k | xLi₂S–(100−x)SiS₂ 유리, x = 30 · 40 · 50 · 60 | 고전 MD (LAMMPS · Buckingham + Coulomb) · 비교 실험값은 인용 (refs 16 · 27) |

- **동기 (p.1)**: 고체 전해질 (SSE) 은 전도도와 균열이 걸림돌이다. "This is because cracking can occur due to the repeated cycling of lithium ions through the SSE, causing repetitive stress, possible material fracture, and ultimately short circuiting of the battery." (p.1). 황화물은 산화물보다 탄성률 · 항복강도가 2–3 배 낮다 (refs 14–16 · p.1). Li 티오실리케이트 유리의 파괴를 실험으로 잰 예는 없다 (p.1–2).
- **왜 고전 MD 인가 (p.2)**: "since the cost of ab initio molecular dynamics prohibit studies of especially fracture behavior." 최근 이 계 전용 고전 힘장 (ref 21) 이 나왔다.
- **질문**: 조성 (Li₂S 함량) 이 구조 → 탄성 → 파괴 → 이온 이동을 어떻게 바꾸나? 전도도와 인성 사이에 관계가 있나? 있다면 인과인가?
- **답 (저자)**: 음의 관계가 있다 (Fig. S9). 다만 NAD 시험 (Fig. 8) 으로 보면 열 이동과 변형 이동은 "decoupled" 다.

## 3. 핵심 수치 총정리 ★

### 3a. 계산 입력 — MD 설정 (★ 읽기 목적 ①⑤)

**힘장 매개변수 (Table 1 · p.2 · [인쇄] · ref 21 에서 가져옴 · 단위 = 원문 그대로)**

| i | j | A_ij (kJ mol⁻¹) | ρ_ij (Å) | C_ij (kJ mol⁻¹ Å⁶) |
|---|---|---|---|---|
| Si⁺²·⁴ | Si⁺²·⁴ | 200 678 290.92765 | 0.072 | 0 |
| Si⁺²·⁴ | S⁻¹·² | 7 718 820.0 | 0.178 | 0 |
| Si⁺²·⁴ | Li⁺⁰·⁶ | 528 220 069.276 | 0.076 | 0 |
| S⁻¹·² | S⁻¹·² | 10 613 383.8 | 0.284 | 96 485.0 |
| S⁻¹·² | Li⁺⁰·⁶ | 9 648 530.75 | 0.182 | 0 |
| Li⁺⁰·⁶ | Li⁺⁰·⁶ | 677 340 912.466 | 0.080 | 0 |

- 단위 환산 [카드 산술 · 1 eV = 96.485 kJ mol⁻¹]: A(Si–S) ≈ 8.000×10⁴ eV · A(S–Li) ≈ 1.000×10⁵ eV · C(S–S) ≈ 1000 eV Å⁶ — 원래 eV 로 정한 값을 환산한 것으로 보인다. LAMMPS `metal` 단위로 옮길 때 대조할 것 (코드 저장소 확인은 병합 때).
- 분산 항 (C) 은 S–S 에만 있다. 나머지 쌍은 지수 반발 + Coulomb 뿐이다 [인쇄].

**조성별 상자 (Table 2 [인쇄] + [카드 산술])** — 한 식 단위당 원자 3 개 (Li₂S · SiS₂ 모두) → 3000 원자 = 식 단위 1000 개. 몰질량은 Li 6.94 · Si 28.086 · S 32.06 g mol⁻¹ 로 셈.

| x | Li | Si | S | 밀도 (g cm⁻³) [인쇄] | 한 변 (Å) [인쇄] | 밀도 재계산 [카드 산술] | n_Li (Å⁻³) [카드 산술] | 18 000 원자 상자 Si 수 [카드 산술] |
|---|---|---|---|---|---|---|---|---|
| 30 | 600 | 700 | 1700 | 2.29 | 38.44 | 2.290 | 0.01056 | 4200 |
| 40 | 800 | 600 | 1600 | 2.01 | 39.33 | 2.012 | 0.01315 | 3600 |
| 50 | 1000 | 500 | 1500 | 1.89 | 39.31 | 1.888 | 0.01646 | 3000 |
| 60 | 1200 | 400 | 1400 | 1.81 | 38.94 | 1.812 | 0.02032 | 2400 |

- 밀도 간격 [카드 산술]: 30 → 40 은 −0.28, 40 → 50 은 −0.12, 50 → 60 은 −0.08 g cm⁻³. x = 30 이 추세에서 튄다. Table 2 의 출처는 "ref. 13 and 27" 로 묶여 있어, 조성마다 어느 문헌 값인지는 [미확인]. Fig. 1 의 실험 S(Q) (ref 27) 에는 x = 40–60 만 있다.

**나머지 설정**

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 코드 | LAMMPS (판 [미확인]) | [인쇄] p.2 §2.1 |
| 단거리 컷오프 · PPPM | 8.0 Å · 12 Å 에서 실공간/역공간 전환 · 정확도 10⁻⁵ | [인쇄] p.2 |
| 시간 간격 | 1 fs ("always") | [인쇄] p.2 |
| 초기 배치 | 무작위 · 원자 간 1.4 Å 이내 금지 | [인쇄] p.2 §2.2 |
| 담금질 순서 | 최소화 → 300 K 10 ps → 2000 K 로 100 ps 가열 → 2000 K 100 ps → 1 K ps⁻¹ 로 300 K → 300 K 100 ps | [인쇄] p.2 |
| 냉각 시간 · 담금질 총시간 | 1700 ps · ≈2.01 ns (10 + 100 + 100 + 1700 + 100 ps) | [카드 산술] |
| 앙상블 · 온도조절 | NVT · Nosé–Hoover (refs 28, 29) · 감쇠 상수 [미확인] | [인쇄] p.2 |
| 조성당 독립 담금질 수 | [미확인] (Fig. 8 캡션에만 "three independent 40Li2S–60SiS2 simulations") | [인쇄] p.10 Fig. 8 |
| 파괴 상자 | 1×3×2 복제 = 18 000 원자 · "similar in size to that of related studies" | [인쇄] p.3 §2.5 |
| 예비균열 | 타원 · 폭 = 상자의 5/24 · 높이 = 폭의 1/5 (= 상자 폭의 1/24). 균열 길이가 y (×3 방향, 30Li 에서 115.3 Å) 라고 보면 폭 ≈24.0 Å · 높이 ≈4.8 Å · 두께 방향 x = 38.4 Å 관통 (방향은 추정) | [인쇄] p.3 · [카드 산술 · 추정] |
| 예비균열 이완 | 300 K NVT 1 ns + 구조 최소화 | [인쇄] p.3 |
| 당김 | zz · 단계당 1 % · 110 단계 · 단계마다 최소화 + NVT 10 ps → 10⁻³ ps⁻¹ (= 10⁹ s⁻¹ [카드 산술]) | [인쇄] p.3 |
| 변형 속도 대조 | 10⁻⁴ ps⁻¹ (Fig. S1 · 30Li₂S) | [인쇄] p.3 |
| 탄성 변형 | 늘림 0.05 % × 70 (최대 3.5 %) · 전단 0.1 Å × 70 (최대 7 Å ≈ γ 0.18) | [인쇄] p.3 · [카드 산술] |
| MSD 런 | 10 ns × 7 온도 × 4 조성 = 28 런 [카드 산술] · 앙상블 · 부피 [미확인] | [인쇄] p.7 |
| NAD 런 | 예비균열 없는 단축 당김 · ε = 10 % 에서 NAD · 비교용 MSD 는 1200 K 30 ps (본문) / 1 ns (SI) | [인쇄] p.9 · Fig. 8 · Fig. S10 |

### 3b. 구조 — Qⁿ (Fig. 1c · [판독] 20 % 눈금 보간 · ±1 %)

| x | Q⁰ | Q¹ | Q² | Q³ | Q⁴ | 합 | ⟨n⟩ [카드 산술] | 이상 망목 ⟨n⟩ = 2(200−3x)/(100−x) [카드 산술] |
|---|---|---|---|---|---|---|---|---|
| 30 | ≈0.3 | ≈2.5 | ≈17.3 | ≈44.7 | ≈35.5 | ≈100.3 | 3.12 | 3.14 |
| 40 | ≈0.7 | ≈8.5 | ≈30.8 | ≈42.0 | ≈17.8 | ≈99.8 | 2.68 | 2.67 |
| 50 | ≈4.0 | ≈24.8 | ≈38.9 | ≈26.1 | ≈6.2 | ≈100.0 | 2.06 | 2.00 |
| 60 | ≈22.4 | ≈40.6 | ≈28.8 | ≈7.9 | ≈0.7 | ≈100.4 | 1.24 | 1.00 |

- 이상 망목 ⟨n⟩ 은 "Si 가 모두 4 배위 · S 가 모두 Si 1–2 개에 붙음" 을 가정했다 (가교 S = 200 − 3x · 비가교 S = 2x). x = 30–50 은 ±0.06 안에서 맞는다. **x = 60 은 +0.24 높다** — Si 에 붙지 않은 S 가 있거나 (Li 에만 둘러싸인 S), Si 배위가 4 가 아닌 몫이 있다는 뜻일 수 있다. 원문은 이 차이를 다루지 않는다 (원문에 없음).
- 본문 해석: "the glasses change from being highly polymerized for x = 30 and dominated by Q3 and Q4 units to a very depolymerized structure dominated by Q0, Q1, and Q2 units for x = 60." (p.4).

### 3c. 탄성 (Fig. 2 · [판독] 50 GPa · 0.05 눈금 보간 · ±2 GPa · ±0.003)

| x | E (GPa) | G (GPa) | B (GPa) | ν | 2G(1+ν) [카드 산술] | E/[3(1−2ν)] [카드 산술] |
|---|---|---|---|---|---|---|
| 30 | ≈143 | ≈53 | ≈151 | ≈0.343 (±0.005) | 142.4 | 151.8 |
| 40 | ≈84 | ≈32.5 | ≈68 | ≈0.294 (±0.008) | 84.1 | 68.0 |
| 50 | ≈62.5 (본문 "~60") | ≈24.5 | ≈51 (막대 ≈44–58) | ≈0.294 (막대 ≈0.264–0.324) | 63.4 | 50.6 |
| 60 | ≈52.5 | ≈20.5 | ≈41.5 | ≈0.290 (±0.005) | 52.9 | 41.7 |
| **실측 x = 50 (Kato, ref 16 · 압축 펠릿)** | **31.0** | **11.9** | **26.1** | **0.302** | 31.0 | 26.1 |

- 실측 행은 [인쇄] p.5 (Fig. 2 의 × 표). 판독값끼리 등방 관계를 ±1 GPa 안에서 만족한다 → 판독이 서로 맞는다.
- 시뮬/실측 (x = 50) [카드 산술]: E 2.0 · G 2.06 · B 1.95 → 본문 "overestimated, likely by a factor of ~2" (p.5) 와 맞는다.
- 오차 막대 정의 · 시료 수는 [미확인]. x = 50 만 B · ν 막대가 유난히 크다 [판독]. ν 의 큰 막대는 시뮬 원 (0.294) 에 붙어 있는 것으로 보인다 — 캡션에 설명이 없다.

### 3d. 파괴 (Fig. 3 · Fig. 4 · Fig. S9 · [판독] + [카드 산술])

| x | σ_max (Fig. 3c) GPa | 곡선 봉우리 ε (Fig. 3b) | σ(ε = 0.01) (Fig. 3b) GPa | K_Ic (Fig. 4 · S9) MPa m^0.5 | G_c = K²(1−ν²)/E [카드 산술] J m⁻² | γ = G_c/2 [카드 산술] J m⁻² |
|---|---|---|---|---|---|---|
| 30 | ≈2.70 (막대 2.55–2.85) | ≈0.07 | ≈0.65 | ≈0.258 (±0.005) | 0.41 | 0.21 |
| 40 | ≈2.64 (2.54–2.74) | ≈0.08 | ≈0.55 | ≈0.170 (0.161–0.178) | 0.31 | 0.16 |
| 50 | ≈2.26 (2.19–2.34) | ≈0.08 | ≈0.50 | ≈0.134 (±0.003) | 0.26 | 0.13 |
| 60 | ≈1.90 (±0.02) | ≈0.07 | ≈0.45 | ≈0.124 (±0.004) | 0.27 | 0.13 |

- 판독 오차: σ ±0.05 GPa · ε ±0.005 · K ±0.003. G_c 역산에는 §3c 의 E · ν 판독값을 썼다 (합성 오차 ≈±10 %).
- **G_c 가 x = 50 → 60 에서 거의 그대로다 (0.26 → 0.27).** 그런데 K_Ic 는 0.134 → 0.124 로 내려간다. 이 구간의 K_Ic 하락은 E 하락 (62.5 → 52.5) 에서 온다 [카드 산술]. x = 30 → 40 은 G_c (0.41 → 0.31) 와 E (143 → 84) 가 함께 내려간다.
- σ_max/E [카드 산술]: 0.019 (x = 30) → 0.036 (x = 60).
- 본문 인쇄값: "a significant decrease of KIc from ~0.25 MPa m^0.5 for 30Li2S–70SiS2 glass to ~0.12 MPa m^0.5 for 60Li2S–40SiS2 glass" (p.6) · 같은 값이 결론 (p.10) 에도 있다.

### 3e. 이온 (Fig. 6 · Fig. 7 · Fig. S7 · Fig. S9)

| x | Ea 시뮬 (Fig. 7b) kJ mol⁻¹ (eV [카드 산술]) | Ea 실험 (Fig. 7b · ref 27) | σ_300K 시뮬 (Fig. S9) S cm⁻¹ | σ_300K 실험 (Fig. 7c) | 실험/시뮬 [카드 산술] | σ 시뮬 1600 K (Fig. 7a) | σ 시뮬 600 K (Fig. 7a) |
|---|---|---|---|---|---|---|---|
| 30 | ≈49.7 (막대 46.1–53.3) (0.515) | — (실험 없음) | ≈4.1×10⁻¹⁰ | — | — | ≈7×10⁻³ | ≈1.3×10⁻⁵ |
| 40 | ≈38.7 (±1.2) (0.401) | ≈43.0 (±2) (0.446) | ≈3.2×10⁻⁸ | ≈5×10⁻⁶ | ≈170 | ≈0.12 | ≈9×10⁻⁴ |
| 50 | **30.5** [인쇄 p.8] (0.316) | ≈40.8 (±2) (0.423) | ≈9.1×10⁻⁷ | ≈4.6×10⁻⁵ | ≈50 | ≈0.35 | ≈7×10⁻³ |
| 60 | ≈26.0 (0.269) | ≈35.6 (±1.4) (0.369) | ≈5.2×10⁻⁶ | ≈1.6×10⁻⁴ | ≈31 | ≈0.65 | ≈0.03 |

- 판독 오차: Fig. 7a ±0.15 자릿수 · Fig. 7b ±0.7 kJ mol⁻¹ · Fig. S9 x축 ±0.05 자릿수 · Fig. 7c ±0.1 자릿수.
- 같은 힘장 · 같은 조성의 다른 연구 (ref 23): x = 50 에서 33.8 kJ mol⁻¹ (0.350 eV) [인쇄 p.8].
- 본문: 시뮬 σ 는 "generally underestimated by a factor of ~10²" (p.9) → 위 판독상 실험/시뮬 = 31–170 [카드 산술]. 다만 §14a ④ (Fig. 7c 가 Fig. 7a + 7b 와 어긋남) 을 같이 본다.
- 결론의 "up to ~10⁻⁵ S cm⁻¹ at 300 K" (p.10) 는 시뮬 x = 60 (≈5×10⁻⁶) 을 가리킨다.

### 3f. 문헌에서 가져온 값 (소환값 — 이 논문이 잰 것 아님)

| 값 | 계 · 조건 | 원문이 단 출처 | 위치 | 부류 |
|---|---|---|---|---|
| K_Ic 0.2–0.3 MPa m^0.5 | Li₂S–P₂S₅ glass (측정법은 이 원문에 없음) | ref 17 (Kalnaus et al., *J. Mater. Res.* 2021, 36, 787–796) | [인쇄] p.2 | 실측 (인용) |
| K_Ic 0.23 MPa m^0.5 | melt-quenched Li₂S–P₂S₅ glassy electrolyte · 압입 방사 균열 길이 | ref 44 (McGrogan et al., *Adv. Energy Mater.* 2017, 7, 1602011) | [인쇄] p.6 | 실측 (인용) |
| K_Ic 0.5–1.0 MPa m^0.5 | 산화물 유리 전형값 | ref 18 | [인쇄] p.2 | 실측 범위 (인용) |
| K_Ic 0.6–0.9 MPa m^0.5 | 산화물 유리 | refs 18, 43 | [인쇄] p.6 | 실측 범위 (인용) |
| E 31.0 · B 26.1 · G 11.9 GPa · ν 0.302 | 50Li₂S–50SiS₂ 유리 압축 펠릿 (펠릿 밀도 · 측정법은 이 원문에 없음) | ref 16 (Kato et al., *J. Ceram. Soc. Jpn.* 2018, 126, 719–727) | [인쇄] p.5 · Fig. 2 | 실측 (인용) |
| σ ≈10⁻³ S cm⁻¹ | Li 티오실리케이트 유리 ("highest ionic conductivity") | refs 6, 11–13 | [인쇄] p.1 | 인용 |
| σ ≈10⁻⁴ S cm⁻¹ (RT) | 산화물 Li 규소 · 인산 · 게르마늄 유리 · 세라믹 | refs 4–7 | [인쇄] p.1 | 인용 |
| σ ≈10⁻² S cm⁻¹ (RT) | Li₁₀GeP₂S₁₂ · 액체 전해질 ≈10⁻² | refs 4, 6–8 | [인쇄] p.1 | 인용 |
| 탄성률 · 항복강도 2–3 배 낮음 | 황화물 대 산화물 | refs 14–16 | [인쇄] p.1 | 인용 |
| Ea 33.8 kJ mol⁻¹ | x = 50 · 같은 힘장 | ref 23 | [인쇄] p.8 | MD (인용) |
| 실험 S(Q) · σ(T) · Ea | x = 40 · 50 · 60 | ref 27 (Mori et al., *Solid State Ionics* 2020, 344, 115141) | Fig. 1 · Fig. 7 | 실측 (인용) |

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 실험 재료 — 없음
- 이 논문은 **실험을 하지 않았다**. 제조사 · 등급 · 입자 크기 · 공정 압력 · 온도 · 시간 · 두께 · 면적은 모두 해당 없음이다. 비교 실험값 (Kato 펠릿 · Mori 유리) 시료의 제조 조건은 이 원문에 없다 → [미확인] (원전 refs 16 · 27 을 따로 봐야 한다).

### 4b. 계 · 셀 · 힘장 (p.2)
- 식 (1) Buckingham + Coulomb · Table 1 (§3a) · 컷오프 8.0 Å · PPPM 10⁻⁵ (12 Å 전환) · dt 1 fs · LAMMPS.
- 3000 원자 · 실험 밀도 고정 상자 (Table 2) · 조성 x = 30/40/50/60.
- [미확인]: LAMMPS 판 · `pair_style` 이름 · 1–4 배제 · 꼬리 보정 · 혼합 규칙 (Table 1 에 모든 쌍이 있어 필요 없음).

### 4c. 담금질 (p.2 §2.2)
- 무작위 (1.4 Å 배제) → 최소화 → 300 K 10 ps → 2000 K 가열 100 ps → 2000 K 100 ps → 1 K ps⁻¹ 냉각 → 300 K 100 ps · 모두 NVT Nosé–Hoover.
- 상자가 실험 밀도로 고정이므로 **유리에 남는 압력은 보고되지 않았다** [미확인].
- [미확인]: 조성당 독립 시료 수 · 시드 · 감쇠 상수.

### 4d. 산란 (p.2–3 §2.3)
- 부분 g_ij(r) → 식 (2) S_ij(Q) = 1 + ρ_a ∫₀^rmax 4πr² (g_ij(r) − 1) [sin(Qr)/(Qr)] [sin(πr/r_max)/(πr/r_max)] dr. r_max = 상자의 절반 (≈19.2–19.7 Å [카드 산술]) · Lorch 창 함수.
- 식 (3) S_N(Q) = (Σ c_i c_j b_i b_j)⁻¹ Σ c_i c_j b_i b_j S_ij(Q). 중성자 결맞음 길이 ⁷Li **−2.220** · ^nat Si **2.847** · ^nat S **4.149** (단위는 원문에 없음 — fm 로 보이나 [미확인]).
- X선 가중치 = 전자 수 (Li 3 · Si 14 · S 16) — Q 에 따른 원자 형상 인자는 쓰지 않았다 [인쇄 p.3].

### 4e. 탄성 (p.3 §2.4)
- xx 늘림 0.05 % × 70 → C11 · xy 전단 0.1 Å × 70 ("away from a cubic and into a monoclinic shape") → 전단 응력-변형 선형 회귀로 C44.
- 식 (4) C12 = C11 − 2C44 (등방 가정) · (5) E = (C11−C12)(C11+2C12)/(C11+C12) · (6) G = C44 · (7) B = (C11+2C12)/3 · (8) ν = C12/(C11+C12).
- 응력 = LAMMPS 표준 압력 텐서 P_IJ = (1/V) Σ m_k v_kI v_kJ + (1/V) Σ r_kI f_kJ.
- [미확인]: 변형 중 온도 (0 K 최소화인지 300 K MD 인지) · 단계별 이완 시간 · 회귀에 쓴 변형 구간.

### 4f. 파괴 (p.3 §2.5 · p.5)
- §3a 표 그대로. G_c 식 (9) 의 ΔA∞ = "created crack surface area during fracture (as obtained using the surface area estimation implemented in OVITO)".
- [미확인]: ΔA∞ 가 한 면인지 두 면 (위 · 아래) 합인지 · OVITO 메시 탐침 반경 · 적분 상한 L_z,max (110 단계 끝인지 완전 분리 시점인지) · 평균에 쓴 시료 수 · 균열면 방향.

### 4g. 확산 · 전도도 (p.3 §2.6 · p.7–9)
- 식 (11) MSD_i(t) = ⟨(1/N_i) Σ_j |r_j(t) − r_j(0)|²⟩ · 식 (12) D_i = (1/6) lim d⟨r_i²⟩/dt · 식 (13) σ(T) = Σ_i N_i Z_i² e² D_i / (V k_B T) ("under the assumption that cross correlations are negligible").
- Arrhenius σ(T) ∝ exp(−Ea k_B⁻¹ T⁻¹) (p.8) · 300 K 는 "linear extrapolation from the high-temperature data" (Fig. 7c 캡션).
- [미확인]: Z_i 값 · 10 ns 런의 앙상블 · 부피 · D 를 맞춘 시간 구간.

### 4h. 후처리 분석 (p.6–10)
- **결합 전환** (refs 34, 42, 45): Si 의 최근접 이웃을 변형에 따라 4 분류 — (I) 같은 배위수 · 같은 이웃 · (II) 같은 배위수 · 다른 이웃 (swapping) · (III) 배위수 증가 · (IV) 감소. 이웃 컷오프는 [미확인].
- **표면 메시** (Krone et al., ref 47 · OVITO): ε ≈ 10 % 에서 전체 원자 / Si · S · Li 를 하나씩 뺀 구조의 균열 표면적을 비교한다.
- **α₂** 식 (14) α₂(t) = 3⟨r⁴(t)⟩ / (5⟨r²(t)⟩²) − 1 (ref 48).
- **NAD** = "the displacements of the atoms which are not directly explained by the uniaxial stretch" (p.9). 정의식 (기준 이웃 · 아핀 변환 맞춤법) 은 [미확인]. 원자 수 (3000 인지 18 000 인지) 도 [미확인].

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 구조 — S(Q) · Qⁿ (`Fig. 1` · `Fig. S2` · p.3–4)

- **Fig. 1a (X선 · 크롭 봄)**: 세 조성 (40 · 50 · 60) 의 시뮬 (빨강) 과 실험 (검정 · ref 27). 기준선 ≈1 · 2 · 3 = 캡션의 '+1 이동' 과 맞는다 [판독].
  - 주봉 Q ≈ 2.1 · ≈3.7 Å⁻¹ 위치는 세 조성 모두 겹친다. 60Li₂S 의 2.1 Å⁻¹ 봉우리는 실험 ≈3.47 / 시뮬 ≈3.70, 3.7 Å⁻¹ 봉우리는 실험 ≈3.42 / 시뮬 ≈3.63 (오프셋 포함 · ±0.05) [판독].
  - 고 Q 진동 (≈6.1 · 9.6 · 12.9 · 15.6 Å⁻¹) 은 위치 · 크기가 겹친다.
  - Q < 2 Å⁻¹: 40Li₂S 실험의 Q ≈ 1.1 Å⁻¹ 작은 봉우리 (≈0.55) 를 시뮬은 Q ≈ 1.6 쪽 어깨로 그린다 [판독 · 위치 ±0.1 Å⁻¹].
- **Fig. 1b (중성자)**: 60Li₂S 실험은 Q ≈ 1.25 · 2.05 Å⁻¹ 에 큰 두 봉우리 (≈17.7 · ≈22.7), 시뮬은 ≈15.9 · ≈18.9 로 낮다. Q ≳ 4 Å⁻¹ 부터 겹친다. 50Li₂S: 실험 ≈8.4 · ≈9.7 / 시뮬 ≈8.1 · ≈9.4. 40Li₂S: 실험 ≈2.3 · ≈2.1 / 시뮬 ≈1.9 · ≈1.9 [판독 ±0.3].
  - 고 Q 기준선은 40 · 50 · 60 에서 ≈1 · ≈7 · ≈13 → 이동 폭 ≈+6. 캡션의 '+1' 과 다르다 (§14a ⑥).
- 원문 판정: "We find overall good structural agreement … especially at Q-values above 2 Å⁻¹ while the peak at the lowest Q-values in the S(Q) (the so-called first sharp diffraction peak, FSDP) is rather poorly predicted, although it is present." (p.4) · "This agreement at high Q suggests that the short-range structure is well-described for the glasses, whereas the medium-range order likely features some deviations" (p.4) · "This seems to be especially pronounced for the glasses with lowest Li2S content … and these do not have a special interest for fast-ion applications." (p.4).
- **Fig. S2 (크롭 봄 · 모식도)**: 가교 S 4 개를 가진 SiS₄ 사면체 + Li₂S (빨간 S) ⇌ 비가교 S⁻ 를 하나씩 가진 사면체 둘 + Li⁺ 둘. 망목 끊김 (modification) 개념도이고 수치는 없다.
- **Fig. 1c (Qⁿ · 크롭 봄)**: §3b 표. Q⁴ 는 35.5 → 0.7 %, Q³ 는 44.7 → 7.9 % 로 떨어지고, Q² 는 x = 50 에서 최대 (≈38.9 %), Q¹ · Q⁰ 는 x = 60 에서 40.6 · 22.4 % [판독]. 교차점: Q²–Q⁴ 는 x ≈ 36, Q²–Q³ 는 x ≈ 46, Q¹–Q³ 는 x ≈ 50, Q¹–Q² 는 x ≈ 55 [판독 · 점선 안내선 기준 ±1 mol%].
- 원문의 단서: "While no experimental data exist for validation of the simulation results, it is generally believed that sulfide glasses tend to share the same method of "modification" as the oxide glasses" (p.4) — **Qⁿ 는 실험으로 검증되지 않았다.**

### 5.2 탄성 (`Fig. 2` · p.4–5)

- **Fig. 2a (크롭 봄)**: E (빨강) · G (파랑) · B (초록) 원 + Kato 실측 × (x = 50). 값은 §3c.
  - 30 → 40 에서 크게 떨어진다 (E −41 % · B −55 % [카드 산술]). 40 → 60 은 완만하다.
  - x = 30 에서 B > E (151 vs 143) 이고, x ≥ 40 에서는 E > B [판독].
- **Fig. 2b (크롭 봄)**: ν 는 0.343 → 0.294 → 0.294 → 0.290. 실측 × = 0.302 [인쇄 p.5].
- 본문 서술: "E and B decrease from ~140 to ~50 GPa, while G decreases from ~50 to ~20 GPa when the Li2S content increases from 30 to 60 mol%." (p.5) — 그림의 B 는 ≈151 → ≈41.5 (§14a ⑨ · 작은 차).
- 과대 평가: "we find a value of E for 50Li2S–50SiS2 glass to be ~60 GPa, suggesting that the simulated elastic moduli herein are overestimated, likely by a factor of ~2. This overestimation may arise because the potential was parameterized to reproduce structure and not mechanical properties." (p.5).
- 해석 (저자): "the observed qualitative trend of decreasing moduli with Li2S content is expected from the network depolymerization (Fig. 1c), as in the archetypical alkali silicates, effectively lowering the network rigidity, making deformation easier." (p.5).
- ν 해석: "previous works have linked increasing depolymerization with increasing Poisson's ratio for e.g. oxide network glasses, but that this relation does not seem to be strictly transferable to the sulfides." (p.5). "these results might be regarded as benchmark values for upcoming experimental or theoretical studies." (p.5) — 다만 E 가 ×2 과대인 힘장의 ν 를 기준값으로 쓰는 데는 주의가 필요하다 (§10).

### 5.3 파괴 — 응력-변형 · 강도 · K_Ic (`Fig. 3` · `Fig. 4` · `Fig. S1` · p.3, 5–6)

- **Fig. 3a (크롭 봄)**: ε = 0 · 10 · 20 · 30 · 40 % 스냅숏. 어느 조성인지 캡션에 없다 [미확인].
  - 0 %: 가운데 가로로 긴 타원.
  - 10 %: 타원이 커지고 끝이 무뎌진다.
  - 20 %: 균열 끝이 좌우로 뻗고, 가장자리에 원자 다리 (necking · bridging) 가 보인다.
  - 30–40 %: 상자 폭을 거의 가로지르는 열린 틈과 남은 다리.
  - 상자 높이는 0 % 대비 40 % 에서 ≈1.40 배 [판독 · 화면 비율] — "140%" 서술과 맞는다.
- **Fig. 3b (크롭 봄)**: 조성별 평균 곡선 4 개, ε = 0.01 부터 시작한다.
  - 30Li₂S (파랑): ε = 0.01 에서 ≈0.65 → 봉우리 ≈2.66 GPa @ 0.07 → 0.08–0.09 에 ≈2.53–2.54 어깨 → ≈0.5 @ 0.19 → 0.24–0.25 에 ≈0.23 → ≈0.1 @ 0.3 → ≈0 @ 0.4. **꼬리가 가장 길다.**
  - 40Li₂S: ≈0.55 → 봉우리 ≈2.63 @ 0.08 → ≈0.5 @ ≈0.13 → ≈0 @ ≈0.3.
  - 50Li₂S: ≈0.5 → ≈2.25 @ 0.08 → ≈0.5 @ ≈0.13 → ≈0.1 @ 0.2.
  - 60Li₂S (빨강): ≈0.45 → ≈1.90 @ 0.07 → 0.08–0.10 에 1.80–1.62 의 평평한 어깨 → ≈0.55 @ 0.14 → ≈0.12 @ 0.2 → ≈0.05 @ 0.25.
  - 판독 ±0.05 GPa · ±0.005.
- **Fig. 3c (크롭 봄)**: σ_max 2.70 · 2.64 · 2.26 · 1.90 GPa. 30 → 40 은 거의 같고, 40 → 60 에서 −28 % [카드 산술].
- 원문: "the fracture process at the nanoscale occurs over a relative broad range of strain (0–40%), with the majority of stress concentration at ~10% of strain for all glasses" (p.5) — 그림의 봉우리는 ε ≈ 0.07–0.08.
- 원문: "Clear necking and the formation of molecular bridged is observed upon opening the crack (Fig. 3a), resulting in the tailing of the stress–strain curve (Fig. 3b)." · "The tailing is generally perceived to be a signature of the stress dissipation … ultimately a form of microscopic plasticity although the glass is still macroscopically brittle." (p.5).
- 원문: "we observe decreasing maximum stress as a function of Li2S content (Fig. 3c). This is followed by a slight widening of the main peak, especially apparent in the 60Li2S–40SiS2 glass (Fig. 3b), likely caused by the high modifier content creating a largely depolymerized and flexible network structure." (p.5) — 그림상 60Li₂S 는 봉우리 꼭대기가 평평하고 넓지만, 전체 꼬리는 30Li₂S 가 가장 길다 [판독].
- **Fig. 4 (크롭 봄)**: K_Ic 0.258 → 0.170 → 0.134 → 0.124. 30 → 40 에서 −34 %, 40 → 60 에서 −27 % [카드 산술]. 비교: "oxide glasses typically feature KIc values in the range of 0.6–0.9 MPa m^0.5" · Li₂S–P₂S₅ 0.23 (p.6).
- 저자 평가: "The herein observed decrease in KIc with increasing modifier content is a notable drawback, given how larger lithium contents are generally desired as it creates higher conductivities" (p.6).
- **Fig. S1 (크롭 봄 · 30Li₂S)**:
  - 10⁻³ ps⁻¹ (실선) 봉우리 ≈2.66 @ 0.07 · 10⁻⁴ ps⁻¹ (점선) 봉우리 ≈2.40 @ ≈0.08 → **느린 쪽이 ≈10 % 낮다** [판독 · 카드 산술].
  - 꼬리 (0.18–0.35) 는 느린 쪽이 조금 높다 (ε = 0.2 에서 ≈0.6 vs ≈0.45 · ε = 0.3 에서 ≈0.18 vs ≈0.12).
  - 원문: "finding only a minor effect on the obtained stress–strain response and no significant difference in the overall characteristics (tailing, area under curve, etc.)" (p.3). K_Ic 를 두 속도로 낸 숫자는 원문에 없다.

### 5.4 결합 전환 · 균열 경로 (`Fig. 5` · `Fig. S3` · p.6–7)

- **Fig. 5 (크롭 봄 · 네 칸 · 0–40 %)**. 판독 오차: (a) ±0.2 % · (b) ±0.1 % · (c,d) ±0.02 %.

| ε | 30Li₂S | 40Li₂S | 50Li₂S | 60Li₂S |
|---|---|---|---|---|
| (a) 변하지 않음 @10 % | ≈93.3 | ≈98.0 | ≈99.2 | ≈99.6 |
| (a) 변하지 않음 @40 % | ≈90.4 | ≈96.6 | ≈98.5 | ≈99.2 |
| (b) 교체 @10 % | ≈5.2 | ≈1.8 | ≈0.75 | ≈0.38 |
| (b) 교체 @40 % | ≈8.4 | ≈3.05 | ≈1.55 | ≈0.85 |
| (c) 배위 증가 (최대 · 40 %) | ≈0.76 @11 % · ≈0.66 | ≈0.13 · ≈0.12 | ≈0.02 | ≈0.01 |
| (d) 배위 감소 (최대 · 40 %) | ≈0.73 @6–7 % · ≈0.53 | ≈0.24 · ≈0.23 | ≈0.05–0.07 (요동) | ≈0.02–0.04 (요동) |

- 네 범주 합 [카드 산술]: 30Li₂S @40 % = 90.4 + 8.4 + 0.66 + 0.53 = 99.99 · 40Li₂S = 96.6 + 3.05 + 0.12 + 0.23 = 100.0 → 판독이 서로 맞는다.
- 원자 수로 환산 [카드 산술 · 18 000 원자 상자 가정]: 30Li₂S 교체 8.4 % ≈ 353 Si (/4200) · 60Li₂S 0.85 % ≈ 20 Si (/2400).
- 대부분의 변화가 ε ≈ 10 % 안에서 일어나고 그 뒤 포화한다 — 응력 봉우리 (ε ≈ 0.07) 와 같은 구간이다 [판독].
- 원문: "Overall, we find that the Si coordination states largely remain unchanged or swapped (Fig. 5a and b) and rarely change coordination state (Fig. 5c and d)." · "there is a clear trend of fewer swapping events in glasses with higher Li2S content … may be because the larger amount of Li2S allows for more structural rearrangement in the modifier-rich regions of the glass under the applied strain. In turn, this allows the crack to propagate through the modifier-rich regions … thus breaking less bonds of the [SiS4] tetrahedra." (p.6–7).
- **Fig. S3 (크롭 봄 = (c)(d) 만 · (a)(b) 와 면적 글자는 SI p.4 쪽 그림 · 30Li₂S · ε = 10 %)**: 표면적은 제거 없음 **4900** · Si 제거 **4900** · S 제거 **5042** · Li 제거 **5186 Å²** [인쇄 SI p.4]. 증가율 [카드 산술]: S +2.9 % (본문 "3%") · Li +5.8 % (본문 "~6%").
  - 크롭에서 보이는 것: S 제거 칸 (노랑 · 파랑 점) 과 Li 제거 칸 (빨강 · 파랑 점 + 균열 오른쪽의 작은 조각). 점이 무엇을 뜻하는지 (어느 원자인지) 는 캡션에 없다 [미확인].
- 원문 결론: "Li atoms occupy the voids of crack growth and thus their removal leaves a void behind, effectively increasing the surface area in the vicinity of the crack." · "Finally, Li removal gives rise to the largest increase in surface area (~6%), indicating the initiation of cracking in the Li-rich regions of the structure." (p.7). **다른 조성의 값과 통계는 원문에 없다** (한 장면 예시).

### 5.5 Li 운동 — MSD · α₂ (`Fig. 6` · `Fig. S4`–`S8` · p.7–8)

- **Fig. 6a (크롭 봄 · 30Li₂S Li · 7 온도)**: t ≲ 30–50 fs 는 기울기 2 (탄도). 그 뒤 평탄 구간 (t ≈ 10²–10³ fs) 은 ≈0.1 (300 K) – ≈0.7 Å² (1600 K). 판독 오차 ±0.2 자릿수.

| T (K) | MSD @ t = 10⁷ fs (Å²) |
|---|---|
| 300 | ≈0.18 |
| 600 | ≈1.0 |
| 800 | ≈6 |
| 1000 | ≈27 |
| 1200 | ≈90 |
| 1400 | ≈2.4×10² |
| 1600 | ≈5.4×10² |

  - **600 K 의 MSD 는 10 ns 동안 평탄 구간 위로 ≈0.8 Å² 만 더 오른다** [카드 산술]. 자리 사이 한 번 뛰는 거리² (수 Å²) 에 못 미친다 → 30Li₂S 600 K 점은 확산 영역이라 보기 어렵다 (§10 ⑤).
  - 원문: "at short times (<10² fs), we observe ballistic motion of atoms, followed by a plateau around MSD of 10⁻¹–10⁰ Å. This is a fingerprint of the Li atoms rattling in 'cages' constituted by the polymerized Si–S network. Notably, the size of this cage is larger as the amount of Li2S increases." (p.7) — 단위는 축이 Å², 본문이 Å (§14a ⑦).
- **Fig. S4 (크롭 봄 · Li · 40/50/60)**: 300 K 평탄 ≈0.15–0.2 Å². 300 K 끝값 (10⁷ fs) 은 40Li₂S ≈0.8 · 50Li₂S ≈2 · 60Li₂S ≈4 Å² 로 Li₂S 가 많을수록 크다. 1600 K 곡선은 t ≈ 2×10⁵ (60Li₂S) – ≈8×10⁵ fs (40Li₂S) 에서 축 꼭대기 (≈10³ Å²) 를 넘는다 [판독 ±0.2 자릿수].
- **Fig. S5 (크롭 봄 · S)**: 300 K 평탄 ≈0.03 · 0.05 · 0.07 · 0.1 Å² (30 → 60). 1600 K 끝값 ≈0.6 · ≈7 · ≈1×10² · ≈5.6×10² Å² [판독].
- **Fig. S6 (크롭 봄 · Si)**: 300 K 평탄 ≈0.03 · 0.04 · 0.05 · 0.07 Å². 1600 K 끝값 ≈5 · ≈30 · ≈2×10² · ≈6×10² Å² [판독].
  - → **x = 50 · 60 에서는 1200–1600 K 에 망목 (S · Si) 자체가 10²–10³ Å² 흐른다 = 액체 영역** [판독 해석]. 원문도 "activation barriers in low-temperature systems are systematically higher than in the liquid state" (p.8) 로 액체를 언급한다.
  - 원문: "We find this behavior for all atom types (S, Si, Li) but the slope is significantly steeper for Li … This confirms that Li is the main charge carrier across the studied compositional and temperature span." (p.8).
- **Fig. S7 (크롭 봄 · D, 600–1600 K)**: 축을 그대로 읽은 값 (±0.15 자릿수).
  - Li — 30Li₂S ≈1.35×10⁻¹² (1600 K) → ≈1×10⁻¹⁵ (600 K) · 40Li₂S ≈1.8×10⁻¹¹ → ≈6×10⁻¹⁴ · 50Li₂S ≈4×10⁻¹¹ → ≈3.6×10⁻¹³ · 60Li₂S ≈6×10⁻¹¹ → ≈9×10⁻¹³ m² s⁻¹.
  - S (1600 K) ≈5.5×10⁻¹⁵ (30) – ≈9×10⁻¹³ (60) · Si (1600 K) ≈1×10⁻¹⁵ (30) – ≈9×10⁻¹³ (60).
  - ⚠ Li 의 절대값은 Fig. 6a · S4 의 MSD 기울기 · Fig. 7a 의 σ 보다 약 두 자릿수 낮다 (§14a ⑤). 조성 · 온도에 따른 상대 추세는 Fig. 7a 와 맞는다 [카드 산술].
- **Fig. 6b (크롭 봄 · α₂ @1600 K · 10 ns)**: 모든 조성이 t ≈ 30 fs 에서 오르기 시작한다. 판독 ±0.05.

| 조성 | 최대 α₂ | 최대 위치 (fs) | ≈0 으로 돌아오는 시점 (fs) |
|---|---|---|---|
| 30Li₂S | ≈1.65 | ≈3×10³ (≈8×10³ 에도 뾰족점 ≈1.62) | ≈0.1 @ 10⁷ |
| 40Li₂S | ≈0.97 | ≈2×10³ | ≈10⁶ |
| 50Li₂S | ≈0.74 | ≈7×10² | ≈3×10⁵ |
| 60Li₂S | ≈0.55 | ≈3×10² | ≈10⁵ |

  - 원문: "we find a decrease in α2 with increasing Li2S content, i.e., Li atoms in Li2S-rich glasses tend to move more diffusive-like than in glasses with less Li2S. This can be attributed to the decreasing network polymerization" (p.8).
- **Fig. S8 (안 봄 · SI p.9 쪽 그림으로 봄 · 크롭 아님 · 저해상 · ±0.5)**: 세로축 0–10 (Fig. 6b 는 0–2).
  - 300 K: 네 조성 모두 10⁷ fs 까지 오르기만 한다 (≈4–9 · 40Li₂S 가 ≈8.7 로 가장 높음) — 돌아오지 않음 = 비에르고드.
  - **600 K: 30Li₂S 는 10⁷ fs 에서도 ≈5.5 로 오르는 중이다.** 40Li₂S 는 ≈3.3 @ ~10⁵ 에서 정점을 찍고 ≈1 로 내려온다. 50 · 60Li₂S 는 ≈2.4 · ≈2.2 @ ~10⁴ 에서 정점 → ≈0.2–0.4.
  - 800 K: 30Li₂S ≈4.3 @ ~10⁵ (끝 ≈2.2) · 40 ≈2.7 · 50 ≈1.8 · 60 ≈1.5.
  - 1000 K: 30 ≈2.9 (끝 ≈1.2) · 40 ≈2 · 50 ≈1.6 · 60 ≈1.1.
  - 1200 K: 30 ≈3.2 · 40 ≈1.6 · 50–60 ≈0.9–1.0.
  - 1400 K: 30 ≈2.5 · 나머지 ≈0.8–1.0.
  - → **원문 자신의 Fig. S8b 가 30Li₂S @600 K 를 비-Fick 이라고 보여 준다.** 그런데 이 점이 D · σ · Ea · σ_300K 계산에 들어갔다 (§10 ⑤).

### 5.6 전도도 · Ea · 300 K 외삽 (`Fig. 7` · p.8–9)

- **Fig. 7a (크롭 봄)**: 시뮬 닫힌 원 (total) · 열린 원 (Li) · 실험 네모 (ref 27 · 40/50/60 만). 시뮬 값은 §3e 에 정리. 1000/T = 1.67 (600 K) 의 원은 조성 라벨 ('60Li' 등) 을 겸한 자료점이다 — 30Li 점에서 열린 원과 닫힌 원이 겹쳐 보이는 것으로 확인 [판독].
  - 시뮬 조성별 (1600 → 1400 → 1200 → 1000 → 800 → 600 K, S cm⁻¹ · ±0.15 자릿수):

| x | 1600 K | 1400 K | 1200 K | 1000 K | 800 K | 600 K |
|---|---|---|---|---|---|---|
| 30 | ≈7×10⁻³ | ≈3.4×10⁻³ | ≈1.2×10⁻³ | ≈3.3×10⁻⁴ | ≈1.1×10⁻⁴ | ≈1.3×10⁻⁵ |
| 40 | ≈0.12 | ≈0.07 | ≈0.04 | ≈0.015 | ≈5×10⁻³ | ≈9×10⁻⁴ |
| 50 | ≈0.35 | ≈0.25 | ≈0.15 | ≈0.08 | ≈0.03 | ≈7×10⁻³ |
| 60 | ≈0.65 | ≈0.5 | ≈0.33 | ≈0.2 | ≈0.09 | ≈0.03 |

  - 실험 네모 (1000/T ≈ 2.5 → 3.4): 60Li₂S ≈6×10⁻³ → ≈1.6×10⁻⁴ · 50Li₂S ≈1×10⁻³ → ≈4.5×10⁻⁵ · 40Li₂S ≈3×10⁻⁴ → ≈6×10⁻⁶ [판독 ±0.15 자릿수].
  - 30Li₂S 의 800 · 600 K 에서는 열린 원 (Li) 이 닫힌 원보다 조금 아래다 (≈0.1 자릿수). 나머지는 겹친다 — 캡션 "overlapping for nearly all values" 와 맞는다.
  - 판독 산술 검산 [카드 산술]: 30Li₂S 1600 → 600 K 의 기울기로 Ea ≈ 2.303 × 8.314 × (2.73 / 1.042×10⁻³) ≈ 50 kJ mol⁻¹ (Fig. 7b ≈49.7 ✓). 60Li₂S 는 ≈26 kJ mol⁻¹ (✓). 실험 60Li₂S (2.55 → 3.37) 는 ≈35.5 (Fig. 7b 실험 ≈35.6 ✓).
- **Fig. 7b (크롭 봄)**: §3e. 원문: "While there is a minor discrepancy between experiments and simulations, both feature Ea values in the same range (25–40 kJ mol⁻¹), with experimental (low temperature) values of Ea being slightly larger." (p.8) — 그림상 시뮬 x = 30 은 ≈49.7, 실험 x = 40 은 ≈43.0 으로 범위 밖 (§14a ⑧).
- **Fig. 7c (크롭 봄)**: §3e. 원문: "As described above, the simulated conductivities are generally underestimated by a factor of ~10². However, we observe a similar trend of increasing conductivity with increasing lithium content in both simulations and experiments." (p.9).
  - ⚠ 외삽 검산 [카드 산술]: σ_300K = σ_600K × 10^(−Ea / (2.303 R) × (1/300 − 1/600)) 에 Fig. 7a 600 K 값과 Fig. 7b Ea 를 넣으면 다음과 같다.

| x | 외삽 σ_300K [카드 산술] | Fig. 7c · S9 시뮬 값 | 외삽 / 그림 |
|---|---|---|---|
| 30 | ≈6×10⁻¹⁰ | ≈4.1×10⁻¹⁰ | ≈1.5 ✓ |
| 40 | ≈3.9×10⁻⁷ | ≈3.2×10⁻⁸ | ≈12 |
| 50 | ≈1.5×10⁻⁵ | ≈9.1×10⁻⁷ | ≈17 |
| 60 | ≈1.4–1.6×10⁻⁴ | ≈5.2×10⁻⁶ | ≈27–31 |

    → x = 40–60 에서 Fig. 7c 는 Fig. 7a + 7b 와 맞지 않는다 (§14a ④). 외삽값을 쓰면 x = 60 은 실험 (≈1.6×10⁻⁴) 과 거의 같아진다 — **'×10² 과소' 결론이 Fig. 7c 하나에 기대고 있다.**
- 저자 가설: "The lower conductivity in the simulations may be inherently coupled to the overestimation of the mechanical moduli given the (too) rigid networks allows for less internal adaption to moving ions – effectively better trapping Li ions in their bound cages, restricting their diffusion, and ultimately conductivity." (p.9) — 검증 계산은 없다.

### 5.7 K_Ic–σ 관계와 NAD 시험 (`Fig. S9` · `Fig. 8` · `Fig. S10` · p.9–10)

- **Fig. S9 (크롭 봄)**: 네 점 (§0 ③). 점 사이 기울기 [카드 산술 · ΔK/Δlog₁₀σ] = −0.046 (30 → 40) · −0.025 (40 → 50) · −0.013 (50 → 60) → **한 직선이 아니다** (기울기가 3.5 배 변함). 원문의 "negative proportional relation … (−KIc ∝ log(σ))" 는 단조 감소 이상을 말하지 못한다 (§10 ⑦).
- 인과 질문 (원문): "The question is whether this relation is causal, i.e., if there is a relation between the dynamics of the strain- and temperature-induced dynamics. We provide a simple test of this by performing a forced stretch simulation similar to the one performed to estimate KIc (Fig. 3), but this time without a precrack to avoid possible effects of stress concentration." (p.9).
- **Fig. 8 (크롭 봄 · 40Li₂S · 독립 3 시료의 모든 Li)**: 가로축 NAD 0–5 Å · 세로축 MSD^1/2 0–15 Å · 색 = 원자 수 0–8.
  - 가장 진한 띠: MSD^1/2 ≈0.3–1.2 Å · NAD ≈0.2–2 Å (최대 ≈7–8 원자/칸).
  - 두 번째 무리: MSD^1/2 ≈2.5–5 Å · NAD ≈0.5–1.5 Å.
  - 그 위는 ≈13 Å 까지 드문드문.
  - 두 무리 사이에 성긴 구간이 보이는데, 위치는 판독상 ≈1.5–2.5 Å 이다. 본문은 "a band of depletion in the MSD^1/2 range of 2–3 Å" 라고 쓴다 — ±0.5 Å 안에서 맞출 수 없어 [판독 불확실].
- 원문 결론: "We find no clear correlation between the displacement from the temperature-induced … and strain-induced … NAD, even though both displacement mechanisms are found to be enhanced by the increasing amount of Li atoms. … In turn, this points toward a decoupling of the temperature- and strain-induced displacements and thus two separate mechanisms." (p.9). 상관계수 같은 정량 지표는 **원문에 없다**.
- 원문 해석: "This suggests that if two atoms share similar local environments, they feature similar displacement response." · "We attribute this to the temperature-induced 'hopping' of Li ions in the Si–S backbone from their initial position to the next cage, in opposition to the smoother non-affine displacement upon stretching the cavities in which ions reside in the structure." (p.10).
- **Fig. S10 (안 봄 · SI p.11 쪽 그림으로 봄 · 크롭 아님)**:
  - (a) 30Li₂S: 색 최대 15 · MSD^1/2 < ≈1 Å, NAD < ≈1.5 Å 에 몰림.
  - (b) 40Li₂S: = Fig. 8 (색 0–8).
  - (c) 50Li₂S: 색 최대 5 · MSD^1/2 ≈0–15 Å 에 넓게, 진한 곳 ≈3–8 Å.
  - (d) 60Li₂S: 색 최대 5 · 진한 곳 ≈5–8 Å · NAD ≈0–3 Å.
  - 캡션의 시간은 **"after 1 ns"** 로 Fig. 8 의 "after 30 ps" 와 다르다 (§14a ①).
  - 산술 참고 [카드 산술 · Fig. S4c]: 60Li₂S 의 1200 K MSD 는 10⁶ fs 에서 ≈20–50 Å² (√ ≈5–7 Å), 3×10⁴ fs 에서 ≈3–5 Å² (√ ≈2 Å). (d) 의 진한 곳 (≈5–8 Å) 은 1 ns 쪽에 더 맞는다 — 단정하지 않는다.

### 5.8 마무리 · 결론 (p.10)

- 원문: "Ultimately, in real-life battery applications, the solid electrolyte material has the crucial role of absorbing and releasing ions, thus constantly being forced to change local dimensions in response to the local Li concentration in the material. This change of the lithium content is related to the change of Li-to-Si ratio in the studied glasses, providing insights to the in operando change of glass properties during battery cycling." (p.10) — **유비 (analogy)** 다. 단일 이온 전도체의 조성은 전하 중성으로 고정된다. 조성 x 를 바꾸는 것과 충방전 중 국소 Li 농도 변화가 같다는 근거는 원문에 없다 (§10 ⑭).
- 원문: "Ultimately, this means that we cannot provide specific optimization strategies for battery design" (p.10).
- 결론 요약 (p.10): 힘장이 구조와 Qⁿ 감소를 "accurately describe" 한다 · Li 가 주 전하 운반체이며 "significant degree of caging" · σ 는 실험과 "fair agreement" (x = 60 시뮬 ≈10⁻⁵ S cm⁻¹ @300 K) · K_Ic ≈0.25 → ≈0.12 · "ascribed to … Si–S bond swapping".

## 6. 기전 종합 — 계산으로 본 것 · 추론한 것 (관측 vs 저자 해석 vs 인과 주장)

| # | 주장 | 근거 (이 논문 안) | 성격 | 우리 판정 |
|---|---|---|---|---|
| 1 | Li₂S ↑ → 망목 끊김 (⟨n⟩ 3.1 → 1.2) | Fig. 1c | **계산 관측** (실험 검증 없음 — p.4 명시) | 방향은 믿을 만하다 · x = 60 은 이상 망목보다 ⟨n⟩ 가 +0.24 (§3b) |
| 2 | 망목 끊김이 탄성률 하락을 "explains" | Fig. 1c + Fig. 2 동시 변화 | **인과 주장** (결론 p.10 "The latter explains") · 본문은 "is expected from" (p.5) | 상관만 있다 · x = 30 은 밀도도 튄다 (§3a) — 두 원인을 가를 수 없다 |
| 3 | K_Ic ↓ (0.26 → 0.12) | Fig. 4 | 계산 관측 | 방향은 인정한다 · 절대값은 E ×2 과대를 물려받는다 · 50 → 60 하락은 E 몫 (§3d) |
| 4 | K_Ic 차이는 Si–S 결합 교체 때문 | Fig. 5 와 Fig. 4 의 같은 방향 | **인과 주장** ("This is ascribed to" · p.10) | 시험되지 않았다 · 교체 ≤ 8.4 % · G_c 의 어느 몫인지 정량이 없다 |
| 5 | 균열은 Li-rich 영역에서 시작 · 진행 | Fig. S3 (30Li₂S 한 장면 · 표면적 +5.8 %) | **해석** ("indicating") | 통계가 없다 · 다른 조성이 없다 · 메시 탐침 반경에 의존할 수 있다 |
| 6 | 꼬리 = 나노 소성 · 에너지 소산 | Fig. 3a 다리 · Fig. 3b 꼬리 | 해석 (문헌 통념 "generally perceived") | 그림과 모순은 없다 |
| 7 | Li 가 주 운반체 | Fig. 7a 열린/닫힌 원 · Fig. S4–S7 | 계산 관측 | 인정 |
| 8 | Li 'cage' 가 Li₂S 와 함께 커진다 | Fig. 6a (30Li₂S 300 K 평탄 ≈0.1 Å²) · Fig. S4 (≈0.15–0.2 Å²) | 계산 관측 | 판독상 차이가 작다 (≈×1.5–2) — 방향만 쓴다 |
| 9 | α₂ 감소는 망목 끊김 때문 ("can be attributed to") | Fig. 6b · Fig. S8 | 해석 | 방향은 그림과 맞다. 다만 1600 K 에서 x ≥ 50 은 망목 (S · Si) 도 흐른다 (Fig. S5–S6) — '유리 속 Li' 끼리의 비교가 아니다 |
| 10 | Ea 감소 (≈49.7 → ≈26.0 kJ mol⁻¹) · 실험과 같은 범위 | Fig. 7b | 계산 관측 + 비교 | 감소는 인정한다. '같은 범위 25–40' 이라는 서술은 그림과 다르다 (§14a ⑧) |
| 11 | 시뮬 σ 는 실험보다 ×10² 작다 | Fig. 7c | 계산 (외삽) | Fig. 7c 가 Fig. 7a + 7b 와 x = 40–60 에서 12–31 배 어긋난다 (§14a ④) → 단정할 수 없다 |
| 12 | 과소의 원인은 너무 단단한 망목 (E ×2) 이 Li 를 가두는 것 | 동시 관측 (E ×2 · σ 작음) | **가설** ("may be inherently coupled") | 시험이 없다. 고온 시뮬 Ea 는 실험보다 오히려 낮다 — '가둔다' 는 해석과 방향이 꼭 맞지는 않는다 |
| 13 | −K_Ic ∝ log σ (음의 비례) | Fig. S9 (4 점) | **상관** | 두 값 모두 x 하나로 움직인다 = 공통 원인. 구간 기울기가 3.5 배 변한다 (§10 ⑦) |
| 14 | 열 이동과 변형 이동은 별개 기전 ("decoupling") | Fig. 8 · Fig. S10 | 해석 (정성 · 정량 지표 없음) | 상관계수가 없다. 캡션의 시간이 서로 다르다 (§14a ①) |
| 15 | 조성 x 의 변화 ≈ 충방전 중 국소 Li 농도 변화 | 없음 | **유비** | 근거가 없다 (§10 ⑭) |

**인과 사슬 정리 (이 논문 안에서 닿는 것만)**
- 계산으로 직접 본 것:
  - Li₂S ↑ → Qⁿ 평균 ↓ (Fig. 1c)
  - 탄성률 ↓ (Fig. 2)
  - σ_max ↓ (Fig. 3c) · K_Ic ↓ (Fig. 4)
  - Si 결합 교체 ↓ (Fig. 5b)
  - Li MSD · σ ↑ · Ea ↓ (Fig. 6–7)
- 모두 **같은 변수 x 에 대한 동시 변화**다. 이 사이의 화살표 (망목 끊김 → 탄성률, 결합 교체 → K_Ic, 망목 → 전도) 는 저자 해석이고, 별도의 조작 실험 (예: 밀도만 바꾸기 · 전하만 바꾸기) 은 없다.
- 탄성률 하락에는 밀도 하락 (2.29 → 1.81 g cm⁻³ · Table 2) 이 같이 섞여 있다. 망목 효과와 밀도 효과를 가를 수 없다.
- K_Ic 의 x = 50 → 60 하락은 역산 G_c 로 보면 E 하락의 몫이다 (§3d · [카드 산술]). 이 구간에서는 '결합 교체' 설명이 필요하지 않다.

---

## 7. 우리 DFT 대비 (comp1 / modelc) → `../our_dft_baseline.md`

> [F] 값 규율에 따라 우리 수치 (W · γ · 탄성 · 전도도 · Ea) 는 싣지 않는다 — 위치만 적는다. 대조는 계 간 상대 비교 (방향 · 자릿수) 로만 한다.
> 계부터 다르다: 이 논문은 **Li–Si–S 유리 (무정형 · 고전 힘장)**, 우리는 **아지로다이트 결정 Li₆PS₅Cl / Li₅.₄PS₄.₄Cl₁.₆ (DFT PBE · MLIP-MD UMA-s-1p1)** 이다. P · Cl 은 이 논문에 없다.

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 (위치) | 차이 / 이유 |
|---|---|---|---|
| 계 · 상 | xLi₂S–(100−x)SiS₂ 유리 · x = 30–60 · 3000 / 18 000 원자 | comp1 · modelc 결정 (`our_dft_baseline.md`) | 계 · 상이 다르다 → 숫자 비교 금지 |
| 힘 계산 | 고전 Buckingham + Coulomb (부분 전하 Si +2.4 · S −1.2 · Li +0.6) · 결정 2 개에 맞춤 (Table 1 · p.4) | DFT PBE (탄성 · EOS · ESW) · MLIP-MD UMA-s-1p1 (Ea · D) | 힘 계산 축이 다르다. 이 힘장은 역학에 맞추지 않았다 (E ×2 과대 · p.5) |
| 탄성 E · G · B · ν | 시뮬 E ≈143 → ≈52.5 GPa · ν ≈0.34 → ≈0.29 (Fig. 2) · 실측 (Kato, x = 50 펠릿) E 31.0 · B 26.1 · G 11.9 GPa · ν 0.302 | E_VRH (relaxed-ion C_ij) · B₀ (EOS BM3) — `our_dft_baseline.md` · `db/properties/elastic.json` | 자릿수만 보면 우리 DFT E 는 이 논문의 시뮬 E 보다 **Kato 실측 유리 값 쪽에 가깝다**. 다만 결정 vs 유리 · DFT 0 K vs FF 300 K · 펠릿 실측이라 '일치' 로 쓰지 않는다 |
| 탄성의 조성 방향 | Li₂S ↑ → E · G · B 가 모두 ↓ (Fig. 2a) | comp1 → modelc (Cl ↑): **E_VRH ↑ · B₀ ↓ (방향 반대)** — `our_dft_baseline.md` '핵심 발산' | '전도 ↑ = 탄성률 전부 ↓' 는 우리 두 조성에서 성립하지 않는다 (E_VRH 는 전도와 같은 방향). 계 · 조성 축이 달라 반례로 쓰지 말고 '옮겨지지 않는다' 로만 쓴다 |
| Ea | 시뮬 ≈0.27–0.52 eV (600–1600 K · 고전 MD · Fig. 7b [카드 산술 환산]) · 실험 (ref 27) ≈0.37–0.45 eV | MLIP-MD Arrhenius (단일 궤적 · 멀티시드는 modelc 3-seed) — `our_dft_baseline.md` | 우리 두 조성의 Ea 는 이 논문 시뮬 범위의 **아래쪽 바깥**에 있다. 결정 vs 유리 · MLIP vs 고전 FF · 온도 구간 · 단일 궤적 차이가 있어 '실제 차이' 로 쓰지 않는다 |
| D (600 K) | Fig. S7a Li D — 절대값이 MSD 기울기와 ≈2 자릿수 어긋남 (§14a ⑤) | `our_dft_baseline.md` D(600 K) (MSD 2–50 ps) | **비교 금지** — 이 논문의 D 그림 자체가 내부적으로 맞지 않는다. 더구나 30Li₂S 600 K 는 비-Fick (Fig. S8b) |
| 이온–기계 맞바꿈 | 4 조성에서 σ ↑ · K_Ic ↓ (Fig. S9) | 우리 K_Ic · G_c 계산 없음 (n/a) | 우리 쪽에는 파괴 값이 없다 → 맞바꿈을 시험할 수 없다 |
| 파괴 · 표면 에너지 (**부류: 고전 MD 파괴**) | 역산 G_c ≈0.26–0.41 J m⁻² · γ = G_c/2 (§3d · [카드 산술]) | — | 아래 줄과 같은 줄에 두지 않는다 |
| 파괴 · 표면 에너지 (**부류: DFT 벽개 · 2γ**) | 원문에 없음 | 우리 γ 대조는 `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` · W_ad 는 `db/properties/adhesion.json` | MD G_c (소산 포함 · 유리 · 300 K) 와 DFT 2γ (0 K · 결정면 · 이완 표면) 는 부류가 다르다 |
| band gap · ESW | 원문에 없음 | `our_dft_baseline.md` | n/a |
| 무질서 처리 | 용융-담금질 (2000 K → 300 K · 1 K ps⁻¹) · 무작위 초기 배치 | 결정 + 점유 배열 (baseline 참조) | 무정형 vs 부분 무질서 결정 |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)
- **방법 층**: 예비균열 MD + Irwin K_Ic 절차 (p.3 식 9–10) 는 우리 MLIP (UMA) 로 아지로다이트에 옮길 수 있다 — `comparison_vs_ours.md` 의 **🔧 방법 원전** 감이다. 물성 4축 표에는 넣지 않는다.
- **물성 층**: 이 논문의 K_Ic · E · σ · Ea 숫자는 우리 계와 같은 줄에 두지 않는다 (계 · 힘 계산 · E 과대).
- **방향 층**: '전도도 ↑ ↔ 탄성률 ↓' 는 이 유리 계에서 조성 x 를 따라 성립한다 (계산). 우리 두 조성에서는 E_VRH 가 전도와 같은 방향으로 움직이므로 **이 방향이 옮겨진다고 쓰지 않는다**.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)
- **E 과대가 K_Ic 에 주는 몫**: 같은 계를 MLIP 로 담금질해 E · G_c 를 따로 내면 √(G_c E) 의 두 인자를 가를 수 있다. 우선순위는 낮다 — 우리 계가 아니다.
- **아지로다이트에서 맞바꿈이 있는가**: comp1 vs modelc 에 Brochard 법을 같은 셀 · 같은 변형 속도로 적용해 σ_max · G_c · K_Ic 를 낸다 (UMA-s-1p1). E 는 우리 DFT relaxed-ion 값과 먼저 대조한다.
- **G_c (MD) ≥ 2γ (DFT) 인가**: 같은 물질 · 같은 면에서 두 부류 값을 함께 내면 소산 몫 (꼬리 · 다리 형성) 을 정량할 수 있다. W_ad 갈래의 '🔨 취성 파괴' 절에 부류 차이의 실증 예로 쓸 수 있다.

---

## 8. DFT / 계산 방법 ★

- **code / version**: LAMMPS (판 [미확인]) · 분석 OVITO (ref 35 · 표면 메시 = Krone et al., ref 47) · 스크립트는 GitHub `soe-2912/LiSiS_study` (이 실행에서 못 봄 — 병합 때 대조).
- **functional (+vdW)**: **해당 없음 — DFT 0.** 고전 쌍 퍼텐셜 식 (1) Buckingham (지수 반발 + r⁻⁶ 분산 (S–S 만)) + Coulomb (부분 전하 = 형식 전하 × 0.6).
- **pseudo / PAW**: 해당 없음.
- **k-points / ecut / supercell / nat**: k 점 · 에너지 컷 없음. 구조 · 탄성 · 확산은 3000 원자 입방 상자 (한 변 38.44–39.33 Å · Table 2), 파괴는 1×3×2 = 18 000 원자. 단거리 컷오프 8.0 Å · PPPM 10⁻⁵ (12 Å 전환).
- **DFT+U**: 해당 없음.
- **AIMD**: 없음 ("the cost of ab initio molecular dynamics prohibit studies of especially fracture behavior" · p.2). 고전 MD 조건: NVT Nosé–Hoover · dt 1 fs · 담금질 2000 K → 300 K (1 K ps⁻¹) · MSD 10 ns × 7 온도 (300–1600 K) · 파괴 300 K.
- **MLIP**: 없음.
- **무질서 처리**: 무작위 초기 배치 (1.4 Å 배제) → 용융-담금질 유리. 조성당 독립 시료 수 [미확인] — Fig. 8 에만 "three independent". 부피는 실험 밀도로 고정했다.
- **특이사항 / 튜닝**:
  - 힘장은 결정 2 개에 맞춘 것을 조성 범위로 넓혀 썼다 (p.4).
  - 역학 물성은 맞춤 대상이 아니다 → E ≈ 실측 ×2 (p.5).
  - K_Ic 는 시뮬 E · ν 로 Irwin 식을 써서 냈다.
  - 600 K 미만은 D · σ 를 내지 않았다 (비에르고드 · p.8).

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리가 참고할 점 |
|---|---|---|
| 1a,b | X선 · 중성자 S(Q) — 시뮬 (빨강) vs 실험 (검정 · ref 27) · x = 40 · 50 · 60. Q > 2 Å⁻¹ 은 일치, FSDP 는 약하게 재현. (b) 의 세로 이동 폭이 캡션 (+1) 과 다르다 (≈+6) | 힘장 검증의 표준 비교 (단거리 구조만 보증). 우리가 MLIP 유리를 만들 때 같은 대조를 한다 |
| 1c | Qⁿ (Q⁰–Q⁴) 분율 vs x — Q⁴ 35.5 → 0.7 % · Q¹ 2.5 → 40.6 % 등 (§3b) | 망목 끊김 지표. 실험 검증이 없다. x = 60 의 ⟨n⟩ 가 이상 망목보다 +0.24 |
| 2a | E · G · B vs x + Kato 실측 × (x = 50) | 힘장 E ×2 과대의 근거. 우리 탄성과 직접 비교하지 않는다 |
| 2b | ν vs x (0.343 → 0.290) + 실측 × 0.302 | 'benchmark' 주장은 E 과대 FF 의 값이라 보류 |
| 3a | 예비균열 파괴 스냅숏 ε = 0–40 % (조성 미기재) | 다리 (bridging) · necking 그림 예 |
| 3b | 조성별 평균 σ–ε 곡선 (봉우리 ε ≈ 0.07–0.08 · 30Li₂S 꼬리가 가장 김) | G_c 적분 대상. 꼬리 = 소산 |
| 3c | σ_max vs x (2.70 → 1.90 GPa) | 나노 크기 '이상 강도' 다 — DEM 결합 강도로 쓰지 않는다 |
| 4 | K_Ic vs x (≈0.258 → ≈0.124 MPa m^0.5) | 고전 MD 부류 K_Ic — 추세만 쓴다 |
| 5a–d | Si 결합 전환 4 분류 vs ε (교체 ≤ 8.4 % · 배위 변화 ≤ 0.76 %) | 분석법은 P 망목 · 아지로다이트 PS₄ 에도 옮길 수 있다 |
| 6a | 30Li₂S Li MSD · 7 온도 (탄도 → 평탄 → 확산) | 에르고드 점검 예 — 600 K 는 확산 영역이 아니다 |
| 6b | Li α₂ @1600 K · 4 조성 (최대 1.65 → 0.55) | 비-Fick 지표 · 최대 위치가 x 와 함께 앞당겨진다 |
| 7a | σ(T) 시뮬 (총 · Li) + 실험 (ref 27) | Arrhenius 원자료. 판독으로 Fig. 7c 를 검산했다 |
| 7b | Ea vs x — 시뮬 (49.7 → 26.0) · 실험 (43.0 → 35.6) kJ mol⁻¹ | 원문의 '같은 범위' 서술은 그림과 다르다 |
| 7c | σ_300K 외삽 vs 실험 | ⚠ Fig. 7a + 7b 와 맞지 않는다 (x = 40–60) — 인용 금지 |
| 8 | 40Li₂S Li 의 NAD (ε = 10 %) vs MSD^1/2 (1200 K) 2D 히스토그램 · 3 시료 | 'decoupling' 의 근거 — 정량 지표가 없다 |
| S1 | 30Li₂S 변형 속도 10⁻³ vs 10⁻⁴ ps⁻¹ (봉우리 ≈2.66 vs ≈2.40 GPa) | 속도가 느리면 봉우리 −10 %. 우리 계산에서도 같은 점검을 한다 |
| S2 | Li₂S 첨가 → 비가교 S⁻ 생성 모식도 | 개념도 |
| S3 | 30Li₂S ε = 10 % 균열의 원소별 제거 표면적 (4900 · 4900 · 5042 · 5186 Å²) | 한 장면 · 한 조성 — 'Li-rich 균열' 근거로는 약하다 |
| S4 | Li MSD (x = 40 · 50 · 60) | 300 K 는 비확산 · 고온은 축 위로 넘는다 |
| S5 | S MSD 4 조성 | x ≥ 50 은 고온에서 액체 영역 |
| S6 | Si MSD 4 조성 | 같다 |
| S7 | D (Li · S · Si) vs 1000/T | ⚠ 절대값이 MSD 기울기와 ≈2 자릿수 어긋난다 |
| S8 | Li α₂ 300–1400 K (쪽 그림으로 봄 · 크롭 아님) | 30Li₂S 600 K 가 비-Fick 이라는 원문 자체의 증거 |
| S9 | K_Ic vs σ_300K (로그축) · 4 점 | 법칙이 아니라 4 점 상관 |
| S10 | NAD vs MSD^1/2 · 4 조성 (캡션 1 ns · 쪽 그림으로 봄) | Fig. 8 과 캡션 시간이 다르다 |
| Table 1 | 힘장 매개변수 · 부분 전하 | 재현 입력 (§3a) |
| Table 2 | 실험 밀도 · 상자 한 변 | 재현 입력 (§3a) |

## 10. 비판 — 이 논문의 약한 곳 ★

① **힘장 전이성.** 결정 2 개에 맞춘 힘장을 x = 30–60 유리에 썼다 (p.4). 역학은 맞춤 대상이 아니어서 E 가 ×2 과대다 (p.5). 그런데도 ν 를 "benchmark values" 로 내놓는다 (p.5). E 가 두 배인 힘장의 ν 를 기준값으로 쓰는 것은 근거가 약하다.

② **K_Ic 절대값.** Irwin 식에서 K ∝ √(G_c E) 이다.
- E 만 ×2 과대이고 G_c 가 맞다면 K_Ic 는 ×√2 ≈ 1.41 과대다.
- G_c 도 결합 강성과 함께 커졌다면 ×2 까지 과대일 수 있다.
- 따라서 실측에 대응하는 값은 이 그림 값의 0.5–0.71 배일 수 있다 [카드 산술 · 시나리오 — 인용 금지].
- 18 000 원자 상자 (한 변 수십–백여 Å) · 균열 폭 ≈2.4 nm [추정] 에서 LEFM (K 장 지배) 이 성립하는지 원문은 다루지 않는다.
- Li₂S–P₂S₅ 실측 (0.2–0.3 · 0.23) 과 범위가 겹치는 것은 **우연 일치일 수 있다**.

③ **변형 속도.**
- 10⁻³ ps⁻¹ = 10⁹ s⁻¹ [카드 산술] 이다.
- 10 배 느린 속도에서 30Li₂S 의 봉우리가 ≈10 % 낮았다 (Fig. S1). 그런데도 "only a minor effect" 라고 썼다.
- K_Ic 를 두 속도로 낸 값이 없다. 대조는 30Li₂S 한 조성뿐이다.
- 수렴 (더 느린 속도) 은 보이지 않았다.

④ **G_c 정의의 2 배 모호성.**
- ΔA∞ (OVITO 표면적) 가 위 · 아래 두 면의 합인지 한 면인지 원문에 없다.
- 두 면 합이라면 식 (9) 의 값은 이미 '표면 단위 면적당 에너지 = γ' 다. 그 경우 γ = G_c/2 는 γ 를 절반으로 줄이고 K_Ic 를 √2 배 작게 만든다.
- OVITO 메시는 거친 실제 면적을 재므로, 투영 면적 기준보다 G_c 가 작게 나온다.
- 적분 상한 (L_z,max) 도 [미확인] 이다.

⑤ **30Li₂S 600 K 점은 확산 영역이 아니다.**
- 10 ns 동안 MSD 가 평탄 구간 위로 ≈0.8 Å² 만 오른다 (Fig. 6a · §5.5).
- α₂ 는 10⁷ fs 에서도 오르는 중이다 (Fig. S8b).
- 이 점이 Ea (≈49.7 kJ mol⁻¹) · σ_300K (≈4×10⁻¹⁰) · Fig. S9 의 왼쪽 끝 점을 만든다. 맞바꿈 곡선의 가장 큰 구간 (30 → 40) 이 이 점에 기대고 있다.

⑥ **외삽 구간에 영역이 섞였다.**
- 1600–1200 K 에서 x = 50 · 60 은 S · Si 도 10²–10³ Å² 흐른다 (Fig. S5–S6) = 액체.
- Arrhenius 직선이 액체 · 과냉 · 유리 영역을 함께 묶는다.
- 그 직선을 1/T 로 두 배 (600 → 300 K) 늘려 RT 값을 낸다. 원문도 "activation barriers in low-temperature systems are systematically higher than in the liquid state" (p.8) 라고 인정한다.

⑦ **"−K_Ic ∝ log σ" 는 관계식이 아니다.**
- 점이 4 개다 (Fig. S9).
- 구간 기울기는 −0.046 · −0.025 · −0.013 (ΔK/Δlog σ · [카드 산술]) 으로 3.5 배 변한다.
- 두 값 모두 x 가 움직이는 공통 원인 구조다.
- 저자도 인과를 시험하려 했고 (Fig. 8) 결론은 "decoupling" 이었다. 그런데 초록 · 결론은 여전히 "negative relation" 을 앞세운다.

⑧ **Fig. 7c 가 같은 논문의 Fig. 7a + 7b 와 맞지 않는다** (§14a ④). "×10² 과소" 결론과 x = 60 의 "~10⁻⁵ S cm⁻¹" 이 이 한 그림에 기댄다. 7a + 7b 로 외삽하면 x = 60 은 실험과 거의 같다. 그렇다면 "너무 단단한 망목이 Li 를 가둔다" 는 가설 (p.9) 자체가 필요 없어질 수 있다.

⑨ **NAD 시험의 설계.**
- 상관계수 같은 정량 지표가 없다.
- 본문 (30 ps) 과 SI (1 ns) 의 시간이 다르다.
- NAD 의 정의식 (기준 이웃 · 아핀 맞춤) · 당김 온도 · 원자 수가 [미확인] 이다.
- 무엇보다 Fig. S9 의 음의 관계는 '조성 간' 관계이고, Fig. 8 은 '한 조성 안 원자 간' 상관을 본다. 원자 간 무상관이 조성 간 관계의 인과를 부정하지도 긍정하지도 않는다.

⑩ **결합 교체 → K_Ic 의 인과.**
- 교체된 Si 는 최대 8.4 % (30Li₂S) 다.
- 이것이 G_c 의 어느 몫을 차지하는지 정량이 없다.
- 백분율은 Si 수로 나눈 값이다. x 가 크면 Si 자체가 적고 (4200 → 2400 · [카드 산술]) Q⁰ · Q¹ 단위가 많아 교체할 이웃이 원래 적다.
- 역산 G_c 로 보면 x = 50 → 60 의 K_Ic 하락은 E 몫이다 (§3d).

⑪ **Fig. S3 '균열이 Li-rich 영역에서 시작' 의 근거.**
- 한 조성 (30Li₂S · 가장 Li 가 적은 유리) · 한 장면 · 한 변형뿐이다.
- 표면을 덮고 있는 종을 빼면 메시 면적이 느는 것은 당연하다. 이 결과는 'Li 가 균열면을 장식한다' 는 뜻일 수 있지만, '균열이 Li-rich 영역에서 시작한다' 는 것까지 보이지는 않는다.
- 통계 · 다른 조성 · 탐침 반경 민감도가 없다.

⑫ **고정 부피 (NVT) 와 측면 구속.**
- 모든 단계가 NVT 이고, 상자는 실험 밀도로 고정했다. 유리 담금질 뒤 남은 압력이 보고되지 않았다.
- 파괴 당김 때 x · y 가 고정이라면 응력 상태는 일축 응력이 아니라 **일축 변형**이다. σ_max 는 측면 구속 아래의 강도로 읽어야 한다 [미확인 — 측면 이완 여부가 원문에 없다].

⑬ **통계.** 오차 막대 정의 · 조성당 시료 수 · 시드가 없다. Fig. 2 의 x = 50 만 막대가 유난히 크고, 그 이유가 설명되지 않는다.

⑭ **조성 ≠ 충방전 중 Li 농도.**
- 결론의 "providing insights to the in operando change of glass properties during battery cycling" (p.10) 은 유비다.
- 고체 전해질은 Li⁺ 단일 이온 전도체라서 벌크 조성은 전하 중성으로 묶인다. Li₂S:SiS₂ 비가 충방전으로 바뀐다는 근거는 원문에 없다.
- 저자도 "the simulations do not directly take this migration of lithium ions into account" (p.5) 라고 적었다.

⑮ **Qⁿ 는 검증되지 않았다.** "no experimental data exist for validation" (p.4). FSDP (중범위 질서) 는 잘 재현되지 않는다. x = 60 의 ⟨n⟩ 이 이상 망목보다 높다 (§3b). 'Q⁰ · Q¹ 지배' 서술은 이 힘장에서의 결과다.

⑯ **Nernst–Einstein 과 Z_i.**
- 교차상관을 무시했다 (Haven 비 = 1).
- Z_i 값이 없다. x = 60 의 1600 K σ 는 MSD 기울기 + Z = 0.6 일 때 맞는다 (§14a ⑤ · [카드 산술]).
- 부분 전하를 쓰면 형식 전하 (Z = 1) 기준보다 σ 가 Z² = 0.36 배 (≈0.44 자릿수) 작게 나온다. 이것만으로 '시뮬 σ 과소' 의 일부가 설명될 수 있다 [가설 · 미확인].

⑰ **탄성 계산 절차의 빈칸.**
- 늘림 최대는 3.5 % 다.
- 회귀 구간 · 온도 (0 K 최소화인지 300 K MD 인지) 가 없다.
- C12 는 등방 가정 (식 4) 으로 낸 파생값이다. 따라서 B · ν 는 C11 · C44 두 측정의 조합이다. x = 30 에서 B > E (ν ≈ 0.34) 는 이 조합에 민감하다.

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**논문이 쓴 분석**
- 구조: 부분 g_ij(r) → S_ij(Q) (Lorch 창 · 식 2) → 중성자 · X선 가중 합 (식 3 · 전자 수 가중) · Qⁿ (Si 중심 가교 S 수 · Si 수로 정규화).
- 응력: LAMMPS 압력 텐서 (운동 + 비리얼 · p.3). 탄성은 응력-변형 선형 회귀 (C11 · C44) → 식 4–8.
- 파괴:
  - 평균 σ_z–ε 곡선 (Fig. 3b) · 최댓값 σ_max (Fig. 3c)
  - 곡선 아래 넓이 → G_c (식 9 · ΔA∞ 는 OVITO 표면 메시)
  - γ = G_c/2 → Irwin K_Ic (식 10)
- 결합 전환: Si 최근접 이웃 목록을 변형 단계마다 비교해 4 분류한다 (Fig. 5).
- 표면 메시: Krone et al. (ref 47 · OVITO) · 원소별 제거 후 면적 (Fig. S3).
- 동역학: MSD (식 11) → D (식 12) → Nernst–Einstein σ (식 13) → Arrhenius Ea → 300 K 선형 외삽 (Fig. 7c). α₂ (식 14 · Fig. 6b · S8).
- NAD: 단축 당김 ε = 10 % 에서 원자별 비아핀 변위 vs 1200 K MSD^1/2 → 2D 히스토그램 (색 = 원자 수 · Fig. 8 · S10).
- 플롯: MATLAB 형식으로 보인다 [판독 · 추정]. 도구 이름은 원문에 없다.

**우리가 한 판독 (이 digest)**
- 가장 가까운 두 눈금 사이를 선형 보간했다. 로그축은 자릿수 단위로 보간했다. 화소 측정은 하지 않았다.
- 판독값끼리 교차 검산했다:
  - 등방 관계 E = 2G(1+ν) = 3B(1−2ν) (§3c)
  - Qⁿ 합 100 % · ⟨n⟩ vs 이상 망목 (§3b)
  - 결합 전환 4 분류 합 100 % (§5.4)
  - Fig. 7a 기울기 → Ea vs Fig. 7b (§5.6)
  - Fig. 7a + 7b → σ_300K vs Fig. 7c (§14a ④)
  - MSD 기울기 → D vs Fig. S7 (§14a ⑤)
  - K · E · ν → G_c 역산 (§3d)

## 12. 적용 인사이트 ★

- ① **방법 원전으로 쓴다.** 예비균열 MD + 식 (9) G_c 적분 + Irwin K_Ic 는 우리 MLIP (UMA) 로 아지로다이트 (comp1 · modelc) 에 그대로 옮길 수 있다. 옮길 때 이 논문의 빈칸을 미리 채운다:
  - ΔA 가 한 면인지 두 면인지
  - 측면 이완 여부
  - 변형 속도 수렴 (최소 3 단계)
  - 시료 수 · 오차 정의
  - G_c 와 γ 를 따로 보고
- ② **E 를 먼저 확인한다.** K_Ic 는 √E 로 따라간다. MLIP 의 E 가 우리 DFT relaxed-ion E_VRH (`db/properties/elastic.json`) 와 어긋나면 K_Ic 도 그만큼 흔들린다. 이 논문이 E ×2 과대를 K_Ic 해석에 반영하지 않은 것이 반면교사다.
- ③ **부류를 섞지 않는다 (W_ad 갈래).** MD 의 G_c (소산 포함) · DFT 의 2γ · W_sep · W_ad · 실측 K_Ic 는 서로 다른 부류다. 이 논문에서 역산한 G_c 0.26–0.41 J m⁻² 를 DFT γ 표에 넣지 않는다.
- ④ **DEM 입력에는 이 논문의 숫자를 쓰지 않는다.** bonded-particle 의 파괴 매개변수는 실측 (이 논문이 인용한 Li₂S–P₂S₅ 0.2–0.3 · 0.23 MPa m^0.5 — 원전 refs 17 · 44 를 따로 digest) 에서 가져오고, 이 논문은 '조성 추세' 의 참고로만 쓴다. σ_max (GPa 급 나노 강도) 는 결합 강도에 쓰지 않는다.
- ⑤ **우리 쪽 맞바꿈은 따로 시험한다.** 우리 두 조성은 전도 ↑ 와 E_VRH ↑ 가 같은 방향이다 (`our_dft_baseline.md`). '황화물 전해질 = 전도 ↑ 이면 인성 ↓' 를 일반화해 원고에 쓰지 않는다.
- ⑥ **Ea · 외삽의 점검 항목** (우리 MLIP-MD 에도):
  - 최저 온도 MSD 가 한 번 뛰는 거리² 를 넘는가
  - α₂ 가 돌아오는가
  - 액체 영역이 섞이지 않았는가 (망목 원자 MSD)
  - Z_i 를 어떻게 썼는가
- ⑦ **NAD vs MSD 2D 히스토그램**은 변형 중 Li 응답 분석에 쓸 수 있다 (예: 균열 끝 · 계면 근처 Li 재배치). 쓸 때는 상관계수를 같이 낸다.

## 13. 인용 가능 문장

### 13a. 원문 그대로 (영어 · 쪽 표기) — 33 개

1. "Interestingly, we find a decreasing fracture toughness and increasing ionic conductivity with increasing Li2S content." (p.1 초록)
2. "We ascribe this to the depolymerization of the glassy network with increasing Li2S content and a decoupled activation mechanism of thermal diffusion and movement under mechanical strain." (p.1 초록)
3. "This is because cracking can occur due to the repeated cycling of lithium ions through the SSE, causing repetitive stress, possible material fracture, and ultimately short circuiting of the battery." (p.1)
4. "While the sulfide-based electrolytes feature higher ionic conductivities than the oxide counterparts, both their elastic moduli and yield strengths are generally lower than oxides (typically by a factor of 2–3) as caused by the lower strength of the Si–S compared to the Si–O bond." (p.1)
5. "To our knowledge, no experimental probing of the fracture behavior of lithium thiosilicate glasses exists, but the fracture toughness of Li2S–P2S5 glass has been found to be in the range of 0.2–0.3 MPa m^0.5, i.e., lower than the typical value of oxide glasses (0.5–1.0 MPa m^0.5)." (p.1–2)
6. "This has opened opportunities for studying the atomic scale ion dynamics and fracture of this glass family, since the cost of ab initio molecular dynamics prohibit studies of especially fracture behavior." (p.2)
7. "Here, we identify a negative relation between ionic conductivity and fracture toughness, highlighting the complex interplay between performance and stability in glassy SSEs." (p.2)
8. "While the employed force field parameters were parameterized to replicate two Li2S–SiS2 crystalline structures, in the present work we have used the force field in an extended composition range." (p.4)
9. "This agreement at high Q suggests that the short-range structure is well-described for the glasses, whereas the medium-range order likely features some deviations compared to experimental glasses as recently discussed." (p.4)
10. "While no experimental data exist for validation of the simulation results, it is generally believed that sulfide glasses tend to share the same method of "modification" as the oxide glasses" (p.4)
11. "In the present simulations, we find a value of E for 50Li2S–50SiS2 glass to be ~60 GPa, suggesting that the simulated elastic moduli herein are overestimated, likely by a factor of ~2." (p.5)
12. "This overestimation may arise because the potential was parameterized to reproduce structure and not mechanical properties." (p.5)
13. "This effect of stretching mimics, to some extent, the volume changes associated with charging/discharging processes as caused by the inhomogeneous distribution of lithium ions in the electrolyte during battery cell operation. However, the simulations do not directly take this migration of lithium ions into account." (p.5)
14. "Rather, our simulations provide the bulk fracture-properties of the electrolyte materials and as such, an estimation of their local mechanical performance in the electrolyte." (p.5)
15. "The tailing is generally perceived to be a signature of the stress dissipation happening in the regions near the crack, allowing the sample at the nanoscale to dissipate energy and avoid crack opening, ultimately a form of microscopic plasticity although the glass is still macroscopically brittle." (p.5)
16. "The estimated values of KIc are presented in Fig. 4, showing that increasing Li2S content results in a significant decrease of KIc from ~0.25 MPa m^0.5 for 30Li2S–70SiS2 glass to ~0.12 MPa m^0.5 for 60Li2S–40SiS2 glass." (p.6)
17. "A recent study reported a value of 0.23 MPa m^0.5 for melt-quenched Li2S–P2S5 glassy electrolyte as determined from the length of indentation-induced radial cracks." (p.6)
18. "The herein observed decrease in KIc with increasing modifier content is a notable drawback, given how larger lithium contents are generally desired as it creates higher conductivities" (p.6)
19. "Overall, we find that the Si coordination states largely remain unchanged or swapped (Fig. 5a and b) and rarely change coordination state (Fig. 5c and d)." (p.6)
20. "In other words, Li atoms occupy the voids of crack growth and thus their removal leaves a void behind, effectively increasing the surface area in the vicinity of the crack." (p.7)
21. "Finally, Li removal gives rise to the largest increase in surface area (~6%), indicating the initiation of cracking in the Li-rich regions of the structure." (p.7)
22. "We note that we do not estimate the diffusivity nor the conductivity at room temperature due to the breakdown of ergodicity at the timescales explored for the lowest temperature simulations (<600 K)." (p.8)
23. "However, a slight mismatch is found between extrapolations of the simulated values into the temperature range of the experiments (max T of experiments ~400 K while minimum T of simulations ~600 K), showing higher conductivities for the experiments." (p.8)
24. "We also note that the calculated Ea for the x = 50 glass (30.5 kJ mol−1) agrees well with that of another study using the same potential and composition (33.8 kJ mol−1)." (p.8)
25. "As described above, the simulated conductivities are generally underestimated by a factor of ~10²." (p.9)
26. "When comparing the mechanical and ionic properties, we interestingly find a negative proportional relation between fracture toughness and ionic conductivity (−KIc ∝ log(σ)), i.e., glasses with high conductivity feature low toughness and vice versa (Fig. S9, ESI†)." (p.9)
27. "In turn, this points toward a decoupling of the temperature- and strain-induced displacements and thus two separate mechanisms." (p.9)
28. "Ultimately, this means that we cannot provide specific optimization strategies for battery design but rather our work stresses how battery material design may require a balance between ionic and mechanical properties to ensure both good electrochemical properties as well as reliability of the batteries." (p.10)
29. "This is ascribed to the observation that low-Li2S glasses feature a significant amount of Si–S bond swapping, that is, S atoms swap between different Si atoms while the Si atoms retain their coordination number." (p.10 결론)
30. "In addition to the strain rate of 10−3 ps−1, we tested a strain rate of 10−4 ps−1 (Fig. S1, ESI†), finding only a minor effect on the obtained stress–strain response and no significant difference in the overall characteristics (tailing, area under curve, etc.)." (p.3)
31. "Now, under the assumption that cross correlations are negligible (e.g., see discussion in ref. 20), the ionic conductivity (σi) of a system at a given temperature (T) is given by the Nernst–Einstein equation" (p.3)
32. "Calculated internal surface areas in the cases of removal of (a) none, (b) all silicon, (c) all sulfur, and (d) all lithium atoms for a 30Li2S-70SiS2 glass (at a strain of 10%)." (SI p.4 · Fig. S3 캡션)
33. "Note that panel (b) is shown in the main text as Figure 8 but included here for easy comparison." (SI p.11 · Fig. S10 캡션)

### 13b. 우리 영문 초안 (방어 가능한 한 줄 · 랩 표기)
- "Classical-MD (Buckingham) fracture simulations of xLi2S–(100−x)SiS2 glasses (x = 30–60) predict a monotonic decrease of K_Ic with Li2S content (≈0.26 → ≈0.12 MPa m^0.5, figure-read), while the same force field overestimates E by ≈2× relative to experiment [Sørensen et al., PCCP 2025, 27, 10331]."
- "In that study, the K_Ic–conductivity anticorrelation is a four-composition correlation driven by a common variable (Li2S content); the authors' own non-affine-displacement test indicates decoupled thermal and strain-induced Li motion."
- "Back-calculated from the reported K_Ic, E and ν (our arithmetic on figure-read values), the MD critical energy release rate is ≈0.26–0.41 J m⁻² — a classical-MD fracture quantity, not a DFT cleavage or adhesion energy."
- "The simulated 300 K conductivities in their Fig. 7c are not reproduced by Arrhenius extrapolation of their Fig. 7a/7b data for x = 40–60; we therefore do not cite the reported ~10² underestimation."

## 14. 주의 / 한계 (인용 규율)

### 14a. 원문 내부 불일치 (산술 확인 포함)

① **Fig. 8 vs Fig. S10 — 같은 패널, 다른 시간.** Fig. 8 캡션 · 본문 p.9 는 "after 30 ps of simulation at 1200 K", Fig. S10 캡션은 "after 1 ns of simulation at 1200 K" 이다. S10 캡션은 "(b) is shown in the main text as Figure 8" 이라고 적었다. 30 ps 와 1 ns 는 33 배 차이다 [카드 산술]. MSD 그림 (Fig. S4) 은 1600 · 300 K 곡선만 라벨이 있어 1200 K 곡선을 색 순서로만 가릴 수 있다. 그래서 히스토그램이 어느 시간에 맞는지는 판정하지 않는다.

② **응력 봉우리의 변형.** 본문은 "majority of stress concentration at ~10% of strain for all glasses" (p.5) · 표면적 분석은 "near the strain of crack propagation (ε ≈ 10%)" (p.7) 라고 쓴다. Fig. 3b 의 봉우리는 ε ≈ 0.07 (30 · 60Li₂S) · ≈0.08 (40 · 50Li₂S) 이다 [판독]. 작은 차다 ('~' 범위 안).

③ **당김 길이.**
- §2.5 는 "110 steps each of 1% strain" (p.3) 이다. 초기 길이 기준이면 변형 110 % → 최종 상자 2.10 L_z0 [카드 산술].
- §3.2 는 "elongation (in steps of 1%) of the simulation box to 140% of its initial size" (p.5) 이고, Fig. 3a · 3b 축도 0–40 % 다.
- 매 단계 1 % 를 복리로 곱하면 40 단계 = 1.01⁴⁰ = 1.489 (149 %), 140 % 는 34 단계 [카드 산술].
- 시간은 110 단계 × 10 ps = 1.1 ns 이거나 40 × 10 ps = 0.4 ns 다.
- G_c 적분에 미치는 영향: Fig. 3b 에서 ε = 0.4 의 σ ≈ 0 이므로 적분값 차이는 작을 것이다 [판독 기반 추론].

④ **Fig. 7c 가 Fig. 7a + 7b 와 맞지 않는다.** log₁₀(σ_600/σ_300) = Ea / (2.303 R) × (1/300 − 1/600) = Ea[J mol⁻¹] / 19.147 × 1.667×10⁻³ 로 셈했다 [카드 산술].

| x | Ea (Fig. 7b) | 자릿수 | σ_600 (Fig. 7a) | 외삽 σ_300 | Fig. 7c · S9 | 비 |
|---|---|---|---|---|---|---|
| 30 | 49.7 | 4.33 | 1.3×10⁻⁵ | 6.1×10⁻¹⁰ | 4.1×10⁻¹⁰ | 1.5 |
| 40 | 38.7 | 3.37 | 9×10⁻⁴ | 3.9×10⁻⁷ | 3.2×10⁻⁸ | 12 |
| 50 | 30.5 | 2.66 | 7×10⁻³ | 1.5×10⁻⁵ | 9.1×10⁻⁷ | 17 |
| 60 | 26.0 | 2.26 | 0.03 | 1.6×10⁻⁴ | 5.2×10⁻⁶ | 31 |

- 1600 K 점에서 외삽해도 같다 (x = 60: 0.65 / 10^3.68 = 1.4×10⁻⁴ · x = 40: 0.12 / 10^5.47 = 4.0×10⁻⁷).
- 판독 오차 (±0.15 자릿수 · ±1 kJ mol⁻¹ → ±0.1 자릿수) 로는 12–31 배 (1.1–1.5 자릿수) 를 설명할 수 없다.
- 원인 (다른 맞춤 구간 · 다른 외삽 변수) 은 [미확인].
- 결과: x = 60 의 외삽 σ_300 ≈1.6×10⁻⁴ 은 실험 (Fig. 7c ≈1.6×10⁻⁴) 과 같은 크기다. 원문의 "×10² 과소" (p.9) 와 결론의 "up to ~10⁻⁵ S cm⁻¹ at 300 K" (p.10) 가 흔들린다.

⑤ **Fig. S7 의 D 절대값이 MSD · σ 와 ≈2 자릿수 어긋난다.** 1 Å² fs⁻¹ = 10⁻⁵ m² s⁻¹ 로 환산했다 [카드 산술].
- 30Li₂S · 1600 K: MSD ≈5.4×10² Å² @ 10⁷ fs (Fig. 6a) → D ≈ MSD/(6t) ≈ 9×10⁻¹¹ m² s⁻¹. Fig. S7a 는 ≈1.35×10⁻¹² → 비 ≈67.
- 60Li₂S · 1600 K: MSD 10³ Å² @ ≈2.3×10⁵ fs (Fig. S4c) → D ≈7×10⁻⁹ m² s⁻¹. Fig. S7a 는 ≈6×10⁻¹¹ → 비 ≈120.
- Nernst–Einstein 검산 (x = 60 · n_Li = 2.03×10²⁸ m⁻³ · 1600 K):
  - MSD 기울기 D 를 쓰면 Z = 1 일 때 ≈1.7 S cm⁻¹, Z = 0.6 일 때 ≈0.6 S cm⁻¹ → Fig. 7a ≈0.65 와 맞는다.
  - Fig. S7 D 를 쓰면 (Z = 1) ≈0.014 S cm⁻¹ → Fig. 7a 와 ≈1.7 자릿수 차이다.
- 따라서 Fig. 7a 는 MSD 기울기 (와 Z ≈ 0.6) 와 맞고, Fig. S7 의 절대값 (단위 · 정의) 이 맞지 않는다. 원인은 [미확인]. 30Li₂S 는 Z = 0.6 → ≈4×10⁻³, Z = 1 → ≈1.1×10⁻² 로 Fig. 7a ≈7×10⁻³ 이 그 사이에 있다. 그래서 Z_i 도 [미확인] 으로 둔다.

⑥ **Fig. 1b 의 세로 이동 폭.** 캡션은 "Spectra in both panels (a) and (b) are shifted vertically in steps of +1". Fig. 1a 는 고 Q 기준선이 ≈1 · 2 · 3 이라 맞는다. Fig. 1b 는 ≈1 · 7 · 13 → 이동 +6 · +12 다 [판독 ±0.3].

⑦ **MSD 평탄 구간 단위.** 본문은 "a plateau around MSD of 10⁻¹–10⁰ Å" (p.7) 이고, 축 단위는 Å² 다 (Fig. 6a).

⑧ **Ea '같은 범위'.** 본문은 "both feature Ea values in the same range (25–40 kJ mol⁻¹), with experimental (low temperature) values of Ea being slightly larger" (p.8) 이다. 그림 [판독] 은 다음과 같다.
- 시뮬 x = 30 ≈49.7 · 실험 x = 40 ≈43.0 · x = 50 ≈40.8 → 범위 밖이다.
- 실험 − 시뮬 = +4.3 · +10.3 · +9.6 kJ mol⁻¹ = +11 · +34 · +37 % [카드 산술] → "slightly" 보다 크다.

⑨ **B 범위 서술.** 본문은 "E and B decrease from ~140 to ~50 GPa" (p.5) 이고, 그림의 B 는 ≈151 → ≈41.5 GPa 다 [판독]. 작은 차다.

⑩ **밀도 출처 표기.** Table 2 캡션은 "ref. 13 and 27", §3.1 은 "the densities reported in the literature.27" (p.3) 이다. 조성마다 어느 문헌 값인지는 [미확인].

⑪ **ν '단조 감소'.** 본문은 "Poisson's ratio also monotonically decreases" (p.5) 이고, 그림은 x = 40 · 50 이 같다 (≈0.294) [판독]. x = 50 은 막대가 ±0.03 이다. 작은 차다.

⑫ **Fig. 8 의 빈 띠 위치.** 본문은 MSD^1/2 "2–3 Å" (p.10) 이고, 판독상 성긴 구간은 ≈1.5–2.5 Å 다. 판독 해상도 한계 (±0.5 Å) 안팎이라 **불일치로 단정하지 않는다**.

⑬ **표현의 긴장.**
- 결론의 "A recently developed pair potential can accurately describe the structure of experimental glasses" (p.10) ↔ 본문의 "FSDP … rather poorly predicted" · "medium-range order likely features some deviations" (p.4).
- 결론의 "Estimations of ionic conductivity are in fair agreement with experimental data" (p.10) ↔ 본문의 "underestimated by a factor of ~10²" (p.9).

### 14b. 인용 규율
- 이 논문의 K_Ic · σ_max · G_c 는 **'고전 MD 파괴 (Buckingham · E ×2 과대 · 300 K · 10⁹ s⁻¹)'** 부류 표지를 붙여서만 쓴다. DFT 2γ · W_sep · W_ad · 실측 K_Ic 와 같은 줄에 두지 않는다.
- Fig. 4 의 K_Ic 를 Li₂S–P₂S₅ 실측 (0.2–0.3 · 0.23) 옆에 두고 '일치' 라고 쓰지 않는다 (§10 ②).
- "×10² 과소" 와 σ_300K 시뮬 값 (Fig. 7c · S9) 은 §14a ④ 를 밝히지 않고 인용하지 않는다.
- Fig. S7 의 D 절대값은 쓰지 않는다 (§14a ⑤).
- "−K_Ic ∝ log σ" 를 관계식 · 법칙으로 옮기지 않는다 — '4 조성 상관' 으로만 쓴다.
- '균열은 Li-rich 영역에서 시작' 은 '30Li₂S 한 장면의 표면적 산술' 로만 쓴다.
- Qⁿ 분율은 '이 힘장 · 실험 검증 없음' 을 붙인다.
- Fig. 3b 의 30Li₂S 곡선과 Fig. S1 의 10⁻³ ps⁻¹ 곡선은 모양이 같다 (봉우리 ≈2.66 @0.07 · 어깨 ≈2.53) [판독] — 같은 자료로 보인다. 10⁻⁴ ps⁻¹ 곡선이 몇 시료의 평균인지는 [미확인].
- [미확인] 목록 (병합 때 코드 · 원전으로 채울 것):
  - LAMMPS 판 · pair_style · 온도조절기 감쇠
  - 조성당 시료 수 · 시드 · 오차 막대 정의
  - 탄성 변형 온도 · 회귀 구간
  - ΔA∞ 정의 (한 면 / 두 면) · L_z,max · 측면 구속
  - 균열면 · 균열 길이 방향 · Fig. 3a 의 조성
  - 식 13 의 Z_i · MSD 런 앙상블 · D 맞춤 구간
  - NAD 정의식 · 당김 온도 · 원자 수
  - 결합 전환 이웃 컷오프 · OVITO 탐침 반경
  - 중성자 결맞음 길이 단위
  - 라이선스 종류

## 15. 기법 용어 미니사전

| 용어 | 뜻 (이 논문에서의 쓰임) |
|---|---|
| Buckingham 퍼텐셜 | 쌍 에너지 = A e^(−r/ρ) (반발) − C/r⁶ (분산) + Coulomb. 여기서는 부분 전하 (형식 × 0.6) 를 쓴다 |
| PPPM | 입자-입자 입자-격자 Ewald 합. 장거리 Coulomb 을 실공간 / 역공간으로 나눠 계산한다 (정확도 10⁻⁵) |
| Nosé–Hoover NVT | 입자 수 · 부피 · 온도를 고정하는 결정론적 온도조절 |
| 용융-담금질 (melt-quench) | 고온 액체를 정해진 속도 (여기 1 K ps⁻¹) 로 식혀 유리를 만드는 MD 절차 |
| Qⁿ | 망목 양이온 (Si) 하나에 붙은 가교 S 의 수 n (0–4) 별 분율. 작을수록 망목이 끊겼다 |
| 가교 / 비가교 S | 두 Si 를 잇는 S / 한 Si 에만 붙고 Li⁺ 로 전하를 맞춘 S⁻ (Fig. S2) |
| S(Q) · FSDP | 구조 인자 · 가장 낮은 Q 의 봉우리 (first sharp diffraction peak) — 중범위 질서의 지문 |
| Lorch 함수 | sin(πr/r_max)/(πr/r_max). 유한 r 절단에서 오는 푸리에 변환 잔물결을 줄이는 창 |
| Brochard 법 | 상자 한가운데에 예비균열을 파고 계단식으로 당겨 σ–ε 곡선 아래 넓이로 G_c 를 내는 MD 파괴 절차 (ref 31) |
| G_c (임계 에너지 해방률) | 균열이 단위 면적 자랄 때 드는 에너지. 여기서는 식 (9) 의 일 / ΔA∞ |
| Irwin 식 | 평면 변형 K_Ic = √(G_c E / (1−ν²)) (여기서는 2γ = G_c 로 쓴 꼴 · 식 10) |
| K_Ic | 모드 I (열림) 임계 응력 확대 계수 — 파괴 인성 (MPa m^0.5) |
| σ_max (ultimate strength) | 예비균열 상자의 응력-변형 곡선 최댓값. 나노 크기 강도라 거시 강도가 아니다 |
| 꼬리 (tailing) · 다리 (bridging) · necking | 봉우리 뒤 천천히 줄어드는 응력 · 균열 사이에 남는 원자 사슬 · 가늘어짐 — 나노 소성 · 소산의 징표 |
| 결합 전환 (bond switching) | 변형 전후 Si 최근접 이웃을 비교해 '같음 · 교체 · 배위 증가 · 감소' 로 나눔 |
| 표면 메시 (Krone et al.) | OVITO 의 원자 집합 표면 재구성 (탐침 구 기반) 으로 빈 공간의 면적을 잰다 |
| MSD | 평균 제곱 변위. 탄도 (∝t²) → 평탄 (cage) → 확산 (∝t) |
| α₂ (비가우스 매개변수) | 3⟨r⁴⟩ / (5⟨r²⟩²) − 1. 0 이면 가우스 (Fick), 크면 cage 갇힘 · 이질 운동 |
| 에르고드성 붕괴 | 시뮬 시간 안에 계가 위상 공간을 충분히 돌지 못함. 여기서는 600 K 미만 |
| Nernst–Einstein | σ = Σ N_i Z_i² e² D_i / (V k_B T). 교차상관 무시 (Haven 비 1) |
| Arrhenius Ea | σ ∝ exp(−Ea / k_B T) 의 기울기 (1 eV = 96.485 kJ mol⁻¹) |
| 비아핀 변위 (NAD) | 거시 변형 (아핀 변환) 으로 설명되지 않는 원자 변위 |

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- 이 실행에서는 litdb 의 다른 카드를 볼 수 없다. 이 논문을 인용하는 카드 · 이 논문이 인용한 원전의 카드 유무는 메인 세션이 확인한다.
- 이 논문이 인용한 원전 중 우리 축에 걸리는 것 (서지는 원문 참고문헌 쪽 그림 p.10–11 에서 대조했다 · litdb 에 있는지는 [미확인]):
  - [9] Z. Ning, D. S. Jolly, G. Li, R. De Meyere, S. D. Pu, Y. Chen, J. Kasemchainan, J. Ihli, C. Gong, B. Liu, D. L. R. Melvin, A. Bonnin, O. Magdysyuk, P. Adamson, G. O. Hartley, C. W. Monroe, T. J. Marrow and P. G. Bruce, *Nat. Mater.*, 2021, **20**, 1121–1129.
  - [16] A. Kato, M. Nose, M. Yamamoto, A. Sakuda, A. Hayashi and M. Tatsumisago, *J. Ceram. Soc. Jpn.*, 2018, **126**, 719–727. (실측 탄성 x = 50)
  - [17] S. Kalnaus, A. S. Westover, M. Kornbluth, E. Herbert and N. J. Dudney, *J. Mater. Res.*, 2021, **36**, 787–796. (Li₂S–P₂S₅ K_Ic 0.2–0.3)
  - [21] L.-M. Poitras and M. Micoulaut, *Phys. Rev. B*, 2023, **107**, 214205. (힘장 원전)
  - [23] M. Micoulaut, L. M. Poitras, S. S. Sørensen, H. Flores-Ruiz and G. G. Naumis, *J. Am. Ceram. Soc.*, 2024, **107**, 7711–7726.
  - [26] S. Kalnaus, N. J. Dudney, A. S. Westover, E. Herbert and S. Hackney, *Science*, 2023, **381**, eabg5998.
  - [27] K. Mori, K. Iwase, Y. Oba, K. Ikeda, T. Otomo and T. Fukunaga, *Solid State Ionics*, 2020, **344**, 115141. (실험 S(Q) · σ · Ea)
  - [31] L. Brochard, G. Hantal, H. Laubie, F. J. Ulm and R. J.-M. Pellenq, *Poromechanics V*, 2013, **5**, 2471–2480. (파괴 MD 방법 원전)
  - [36] R. Zhou, K. Luo, S. W. Martin and Q. An, *ACS Appl. Mater. Interfaces*, 2024, **16**, 18874–18887.
  - [44] F. P. McGrogan, T. Swamy, S. R. Bishop, E. Eggleton, L. Porz, X. Chen, Y. M. Chiang and K. J. Van Vliet, *Adv. Energy Mater.*, 2017, **7**, 1602011. (Li₂S–P₂S₅ K_Ic 0.23 · 압입)
  - [55] E. Rangasamy, J. Wolfenstine and J. Sakamoto, *Solid State Ionics*, 2012, **206**, 28–32.
- refs 17 · 44 를 digest 한 카드가 있으면 그 카드의 K_Ic 실측값이 DEM 입력 후보다. 이 카드는 그 값을 '이 논문이 인용한 소환값' 으로만 담았다.

## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳

| 트랙 (1저자) | 이 논문이 주는 것 (쪽 · 그림 · 표 · 식 번호) | 우리 쪽 위치 (파일 경로만) | 다음 / 사용자 결정 (권고 한 줄) |
|---|---|---|---|
| ① W_ad (DEM-DFT · 점착 · 1저자 사용자) | 고전 MD 파괴의 G_c 정의 · γ = G_c/2 (p.3 식 9–10) · 역산 G_c ≈0.26–0.41 J m⁻² (§3d [카드 산술] · Fig. 4 · Fig. 2) · 원소별 제거 표면적 (Fig. S3) | `kb/projects/wad_*` · `db/properties/adhesion.json` | '🔨 취성 파괴' 절에 **부류 '고전 MD 파괴 (유리 · Li–Si–S)'** 로만 등록하고 W_ad · 2γ 표와 같은 줄에 두지 않는다 |
| ② DEM (입자 파괴 · bonded-particle · 1저자 사용자) | K_Ic 추세 ≈0.258 → ≈0.124 MPa m^0.5 (Fig. 4) · σ_max 2.70 → 1.90 GPa (Fig. 3c · 나노 강도) · E · ν (Fig. 2 · ×2 과대) · 인용 실측 Li₂S–P₂S₅ K_Ic 0.2–0.3 (p.2) · 0.23 (p.6) | `litdb/INDEX_DEM.md` · `comparison_vs_ours_DEM.md` §I | 파괴 매개변수는 원전 refs 17 · 44 를 따로 digest 해서 쓰고, 이 논문은 '조성 추세 · 방법' 참고로만 쓴다 (σ_max 를 결합 강도로 쓰지 않는다) |
| ③ 우리 DFT 기준선 (탄성 · 표면 에너지 · 1저자 사용자) | 탄성 절차 (p.3 식 4–8 · 등방 가정) · Kato 실측 x = 50 (p.5) · Brochard 절차 (p.3) · 역산 γ (부류: 고전 MD) | `db/properties/elastic.json` · `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` | `comparison_vs_ours.md` C 축에 **🔧 방법 원전** 블록으로만 넣는다. 물성 4축 표 · γ 대조에는 넣지 않는다 |
| ④ [혁주] LZO 코팅 NCA \| Li₆PS₅Cl 계면 (1저자 혁주 · 사용자 = 계산 담당) | — (계면 · 코팅 · 산화물 계산 없음. 산화물 유리 K_Ic 인용 범위 0.5–1.0 (p.2) · 0.6–0.9 (p.6) 뿐) | `kb/projects/hyeokju_lzo_interface_2026_11_16.md` | — |
| ⑤ 우주배터리 (극한 열환경 · 열 사이클 균열 · 1저자 사용자) | 온도별 σ · MSD 300–1600 K (Fig. 7a · Fig. S4–S7) 뿐 · 열 사이클 · 열응력 · 저온 파괴 없음 (K_Ic 는 300 K 한 점) | `kb/projects/space_battery_track_2026_11_29.md` | 닿음이 약하다 — 열 사이클 균열의 근거로 쓰지 않는다. 읽기 목록 추가 여부는 사용자가 결정한다 |
| ⑥ CEI (Nd 계면 · 1저자 실험 쪽) | — | — | — |
| ⑦ Ag–C 인터레이어 과제 (균열) | '균열이 Li-rich 영역에서 시작' (Fig. S3 · p.7 — 한 장면 · 근거 약함) · 예비균열 MD 절차 (p.3) | (경로 미지정 — [F] 에 없음) | 인용하지 않기를 권고한다. 쓴다면 방법 (예비균열 MD) 만 쓴다 |

<!-- 끝 보고
slug: sorensen2025_li_thiosilicate_glass_fracture_conductivity
크롭 20 장 (본 것 16 / 안 본 것 4): 첨부로 본 것 fig_1–8 · fig_S1–S7 · fig_S9. 안 본 것: fig_S8 · fig_S10 (6 MB 상한 — SI p.9 · p.11 쪽 그림으로 봄 · 크롭 아님) · tab_1 · tab_2 (PDF 글 층 + 쪽 그림으로 부호 대조). fig_S3 크롭은 (c)(d) 두 칸뿐이라 (a)(b) 와 면적 글자는 SI p.4 쪽 그림 · 글 층으로 읽음.
핵심 값: K_Ic ≈0.258 → ≈0.124 MPa m^0.5 (x = 30 → 60 · [판독] Fig. 4 · 본문 '~0.25 → ~0.12') · 시뮬 E ≈143 → ≈52.5 GPa (실측 x = 50 E 31.0 대비 ×2) · Ea 시뮬 ≈49.7 → ≈26.0 kJ mol⁻¹ (x = 50 = 30.5 [인쇄]) · 역산 G_c ≈0.26–0.41 J m⁻² ([카드 산술] · 고전 MD 부류).
원문 내부 불일치: ① Fig. 8 (30 ps) vs Fig. S10 (1 ns) 같은 패널 · ③ 110 단계 × 1 % vs '140%' · Fig. 3 축 0.4 · ④ Fig. 7c 가 Fig. 7a + 7b 외삽과 x = 40–60 에서 12–31 배 어긋남 · ⑤ Fig. S7 D 가 MSD 기울기 · Fig. 7a 와 ≈2 자릿수 어긋남 · ⑥ Fig. 1b 이동 폭 +6 vs 캡션 +1 · ⑦ MSD 평탄 단위 Å vs Å² · ⑧ Ea '같은 범위 25–40' vs 49.7 · 43.0 · ⑨ B 범위 · ⑩ 밀도 출처 · ⑪ ν 단조 · ⑬ 결론 표현 (정확 · fair agreement) vs 본문.
남은 [미확인]: 식 13 의 Z_i (x = 60 은 Z = 0.6 과 맞음) · ΔA∞ 한 면 / 두 면 · 측면 구속 · 조성당 시료 수 · 오차 정의 · NAD 정의식 · 탄성 변형 온도.
못 한 것: GitHub 스크립트 대조 · 인용 원전 (refs 16 · 17 · 21 · 27 · 31 · 44) 확인 · litdb talk 대기열 grep · 다른 카드 대조 · 화소 단위 판독.
INDEX 행 제안: | sorensen2025_li_thiosilicate_glass_fracture_conductivity | 고전 MD (Buckingham · LAMMPS) xLi₂S–(100−x)SiS₂ 유리 x = 30–60 · K_Ic ≈0.26 → ≈0.12 MPa m^0.5 (fig-read · E ×2 과대) · σ ↑ / K_Ic ↓ 4 조성 상관 · Fig. 7c 내부 불일치 · 🔨 취성 파괴 (고전 MD 부류) | ✅ | (Jeff Sakamoto 저자 아님 — 배지 없음)
comparison_vs_ours 에 넣을 점: C (기계) 축 '🔧 방법 원전' 블록 — Brochard 예비균열 MD + 식 9 G_c + Irwin K_Ic 절차와 빈칸 (ΔA 정의 · 측면 구속 · 속도 수렴) · 물성 4축 표에는 넣지 않음. A (이온) 축 메모 — '전도 ↑ ↔ 탄성률 ↓' 는 이 유리 계 (조성 x) 결과이며 우리 comp1 → modelc 는 E_VRH 가 전도와 같은 방향 (방향만 · 수치 없이).
-->

## 코드 저장소 대조 (메인 세션 · 2026-12-07)

> `litdb/_curation/batch_fracture/github_notes.md` 키 7 절을 옮긴다 — 메인 세션이 저장소를 직접 읽은 사실이고 논문 본문과 섞지 않는다.

- 판: 커밋 `27d0d0883d77014ec066d4c2b6f1e71a452fe5b1` (2025-04-24 · README 고침) · 파일 올림 2025-03-31 (`999822119a27…`) · 전체 4.3 MB.
- README: 논문 DOI 10.1039/D5CP00285K 의 LAMMPS 파일 · 힘장 출처 = *Phys. Rev. B* 107, 214205 (DOI 10.1103/PhysRevB.107.214205).
- 힘장 (세 폴더 같은 값): `buck/coul/long 8.0 12.0` · `kspace pppm 1e-5` · 고정 부분 전하 **S −1.2 · Si +2.4 · Li +0.6** (Li₂S · SiS₂ 단위 전하 중성) ·
  Buckingham (A eV · ρ Å · C eV·Å⁶): S–S 110000 · 0.284 · 1000 / S–Si 80000 · 0.178 · 0 / S–Li 100000 · 0.182 · 0 /
  Si–Si 2079884.45214 · 0.072 · 0 / Si–Li 5474616.633 · 0.076 · 0 / Li–Li 7020145.65763 · 0.080 · 0.
- 유리 만들기 (`Glass_preparation/input.txt`): 3000 원자 (S 1700 · Si 700 · Li 600 = 30Li₂S–70SiS₂) · 상자 38.44 Å 고정 · **전 과정 NVT** (부피 고정 — 밀도는 처음 상자가 정한다) ·
  dt 1 fs · 최소화 → 300 K 10 ps → 300→2000 K 100 ps → 2000 K 100 ps → **2000→300 K 1.7 ns (≈ 1 K/ps)** → 300 K 1 ns · 열욕 감쇠 0.5 ps.
  ⚠ 어긋남: 이 입력은 `file_data_300.dat` 를 쓰는데 저장소의 결과 파일은 `file_data_2300.dat` 다 (원자 수 · 상자 같음 · timestep 2,910,862 = 위 과정 합 2,910,000 + 최소화 862).
  이름의 2300 이 무엇인지 (용융 온도?) 저장소로는 모른다 — 논문 방법 절의 용융 온도로 확인한다.
- 탄성 (`Mechanics/`): LAMMPS 탄성 예제 틀을 고친 것 — 상자 배율 · 기울기 변수가 파일 안에서 1 · 0 이라 **변형 크기를 손으로 넣는 틀로 보인다 (추정)** · 최소화 뒤 MD 2000 걸음 둘 ·
  `init.mod` 가 읽는 `file_restart_2300.dat` 는 저장소에 없다.
- 파괴 (`Fracture_toughness/fracture.in` · `data.dat`): 17,268 원자 (S 9782 · Si 4026 · Li 3460 — 조성 30.1 % Li₂S) · 상자 39.89 × 119.27 × 79.20 Å ·
  원자 종류 5 개 선언 중 4 · 5 (질량 1 · 상호작용 0) 는 원자가 없다.
  (추정) 3000 원자 유리 6 개분 (18,000) 에서 **전하 중성으로 732 원자 (Li 140 · Si 174 · S 418) 를 뺀 노치** — 노치 모양 · 위치는 파일로 확인하지 않았다.
  절차: 최소화 → 300 K NVT 100 ps → **z 로 처음 길이의 1 % 씩 110 번 늘림** (매번 `change_box … remap` → 최소화 → 300 K NVT 10 ps) → 단계마다 원자 응력 덤프 ·
  평균 변형 속도 ≈ 1 %/10 ps = **10⁹ s⁻¹** (계단식) · 열욕 감쇠 0.1 ps.
  ⚠ 어긋남: 끝 줄이 `jump frac-kopi.in loop` 인데 파일 이름은 `fracture.in` 이다 — 이름을 맞추지 않으면 첫 바퀴 뒤 멈춘다.
  ⚠ 저장소에는 **K_IC 를 뽑는 후처리가 없다** (응력 · 궤적만 쓴다) — 판독식은 논문 · SI 에서 가져온다.
- 우리 쪽 의미: 고정 전하 Buckingham 고전 힘장이다 (우리 MLIP · DFT 와 다른 부류) · 부피 고정 담금질 · 10⁹ s⁻¹ 계단 변형 — 이 셋을 같이 적지 않고 이 논문의 K_IC 를
  우리 황화물 유리 값과 나란히 두지 않는다.
