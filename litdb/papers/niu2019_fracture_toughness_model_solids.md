<!-- digest 2026-12-07 · Claude API (litdb-curator 절차) — 배치 batch_fracture 11 번. 공유 파일 (INDEX · comparison · properties · talks) 과 git 은 메인 세션이 맡는다.
     크롭 7 장 (그림 5 · 표 2) · 모두 도구 크롭 (tools/litdb/extract_figures.py) · 손 크롭 없음 · 다시 자른 것 없음.
     첨부로 본 그림 5 장: fig_1 = Fig. 1 · fig_2 = Fig. 2 · fig_3 = Fig. 3 · fig_4 = Fig. 4 · fig_5 = Fig. 5. 정량 그림 5 장은 모두 §5 · §9 에서 판독했다 (눈금 보간 · 오차 같이 표기 · 화소 도구는 쓰지 않음).
     안 본 크롭 2 장: tab_1 = Table 1 (원문 'TABLE I') · tab_2 = Table 2 (원문 'TABLE II'). 값은 PDF 글 층에서 읽고 PDF p.4 · p.5 쪽 그림으로 대조했다 (쪽 그림으로 봄 · 크롭 아님).
     글 층 깨짐을 쪽 그림으로 확인한 곳: Eq. 1 '(1  ν)' = (1 − ν) · 'B=G' = B/G · 'm1=2' = m^1/2 · '0:4' = 0.4 · '0:025 states eV1 A 3' = 0.025 states eV⁻¹ Å⁻³ · 'ε / (B=G) 2' = ε ∝ (B/G)² · Eq. 6 의 분수 · 근호 · 지수 γ 구조.
     쪽 표기: PDF p.1 = AIP 표지 (인쇄 쪽 없음) · PDF p.2–7 = 인쇄 065105-1 – 065105-6. 이 digest 의 'p.N' 은 인쇄 065105-N 이다 (= PDF p.N+1).
     SI 없음. 우리 수치 (W · γ · 탄성 · 부피 · 전도도) 는 싣지 않고 위치만 적는다 ([F] 값 규율). -->

# Simple and accurate model of fracture toughness of solids — Niu, Niu & Oganov (*J. Appl. Phys.* **2019**, 125, 065105)

> slug `niu2019_fracture_toughness_model_solids` · DOI `10.1063/1.5066311` · type `DFT 입력 (VASP-PBE-PAW 탄성 → VRH G·B · DOS) + 경험 회귀 모형 (K_IC) · 실측 K_IC 는 문헌 소환 · 실험 0` · PDF `litdb/inbox/batch_fracture/11. Simple and accurate model of fracture toughness of solids.pdf` (7 쪽 = AIP 표지 1 + 본문 065105-1–6 · SI 없음) · digested `2026-12-07` · status ✅ · 갈래 W_ad (DEM-DFT) · 🔨 취성 파괴 · 벽개 · 입계 분리
> elements: C, W, B, N, Ti, Si, Al, O, Mg, Th, Zn, Y, Ga, P, Ge, F, As, Ba, In, S, Se, Cd, Na, Cl, Cr, Fe, V, Ni, Ag, Au, Sn, Cu, Sc
> methods: DFT, elastic, DOS
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-07 · 메인 세션 대조 2026-12-07 — 숫자 (인쇄 줄) 10/12 — 0.025 는 글 층에서 '0:025' 로 깨짐 · 21.7 카드 판독 · 뜻 대조는 안 함

> **저자**: Haiyang Niu (1) · Shiwei Niu (2, 3) · Artem R. Oganov (4, 5, 6). 소속은 다음과 같다. 1 = Department of Geosciences and Center for Materials by Design, Institute for Advanced Computational Science, State University of New York, Stony Brook · 2 = College of Mining and Safety Engineering, Shandong University of Science and Technology, Qingdao · 3 = Mining Technology Institute, Taiyuan University of Technology · 4 = Skolkovo Institute of Science and Technology · 5 = Moscow Institute of Physics and Technology · 6 = International Center for Materials Discovery, Northwestern Polytechnical University, Xi'an. 세 저자 모두 전자우편 표지 a) · b) · c) 가 달려 있고, 교신 저자 표시는 따로 없다 (p.1). Jeff Sakamoto 는 저자가 아니고 참고문헌에도 없다.
> 접수 2018-10-14 · 수락 2018-11-27 · 온라인 2019-02-13 (p.1) · Special Topic: Ultra-Hard Materials (p.1) · 자금 = Russian Science Foundation (Grant No. 17-73-20038) (p.6) · 감사: Thomas Holvey (p.6).
> **계보**: 경도 쪽 선행인 'Chen 경도 모형' (Ref. 9 = X.-Q. Chen, H. Niu, D. Li, and Y. Li, *Intermetallics* 19, 1275 (2011)) 의 공저자에 H. Niu 가 있다. 이 모형도 G 와 B/G 를 조합하는데, 같은 발상 (G · Pugh 비 B/G) 을 인성으로 옮긴 것이 이 논문이다 (p.2). PDF 표지 (PDF p.1) 의 'Articles You May Be Interested In' 에 'A model of hardness and fracture toughness of solids · J. Appl. Phys. (September 2019)' 가 실려 있다. 저자 · 내용은 원문에 없어 후속 여부는 [미확인].
> 🎤 관련 발표: 확인하지 못했다 (talks 대기열을 볼 수 없음 · 메인 세션이 grep 한다).
> **부류 표지 (이 digest 전체)**: 🅰 = 실측 K_IC (상온 · 문헌 소환) · 🅱 = 경험식 추정 K_IC (Eq. 3/4 · DFT-PBE 0 K 입력) · 🅲 = 이론 K_g (Eq. 1 · 표면 에너지 γ_s 입력) 또는 DFT · MLIP 벽개 · 분리 에너지 (2γ · W_sep · W_ad) · 🅳 = 경도 Hv (인성이 아님). **이 논문에는 🅲 값이 하나도 없다.**

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| Q1 **식**: G · B · 부피로 K_IC 를 어떻게 어림하나 | 공유 · 이온 결정은 **K_IC = V0^(1/6) · G · (B/G)^(1/2)** (Eq. 3) 이다. V0 = 원자당 부피 (m³), G · B = MPa, K_IC = MPa·m^1/2. 출발식은 K_IC ∝ G·(B/G)^k (Eq. 2) 이고, 차원을 맞추려고 V0 를 붙인 뒤 Table I 에 맞춰 k ≈ 0.5 를 얻었다. 앞 계수는 따로 없다 (식에서 1). 다시 쓰면 K_IC = √(G·B) · V0^(1/6) = √(G·B·a) 이고 a = V0^(1/3) 은 원자 간격 규모의 길이다 | 식 [인쇄 p.2 · Eq. 2 · Eq. 3] · k ≈ 0.5 [인쇄 p.2] · 다시 쓴 꼴 [카드 산술 · 대수] |
| Q2 **적용 범위** (공유 · 이온 · 금속) | (a) 공유 · 이온 결정 → Eq. 3 (α = 0). (b) 금속 → Eq. 4: K_IC = (1+α) · V0^(1/6) · G · (B/G)^(1/2), α = 43 · g(E_F)_R^(1/4) (Eq. 5). (c) 금속간 화합물 A_mB_n → α = 43 · g(E_F)_R^(1/4) · f_EN (Eq. 7), f_EN 은 Eq. 6 (β = 0.3 · γ = 8). 저자는 이것을 '세 자릿수에 걸친' 보편 모형이라 부른다 | Eq. 4–7 [인쇄 p.3–5] · 'three orders of magnitude' [인쇄 p.2] · 표의 K_pre 범위 0.32 (NaCl) – 126.2 (Ni) = ≈394 배 ≈ 2.6 자릿수 [카드 산술 · Table 1 · Table 2] |
| Q3 **검증 표** | Table I (Table 1) = 34 결정 (실측 있는 28 + 예측 전용 6) · Table II (Table 2) = 18 금속 · 청동 · 금속간 화합물. 세라믹은 r = 0.97 · RMSE ≈ 0.4 MPa·m^1/2 이고, G 하나만으로는 r = 0.90. 금속은 통계 없이 'large spread' 를 들어 '좋은 일치' 라고만 적었다. 우리 셈으로는 범위가 있는 16 행 중 10 행이 범위 안이다. 맞춤에 쓴 자료로 검증했다 (in-sample · 따로 떼어 둔 시험 자료 없음) | r · RMSE [인쇄 p.2–3] · 행 수 · 범위 안 행 수 [카드 산술 · §3b] |
| Q4 **이온 전도체 · 황화물** | **원문에 Li 화합물 · 초이온 전도체 · 티오인산염 · argyrodite 는 0 개**이고, 이온 전도체에 쓸 때의 한계도 원문에 없다. 황화물은 ZnS · CdS 두 행 (셀렌화물 ZnSe · CdSe), 할로겐화물은 NaCl · MgF2 다. 우리 판단 (원문 아님): (i) 무른 끝 (G < 50 GPa) 에서 예측/실측 비가 ≈0.43–2.30 으로 흩어진다. (ii) NaCl 은 ×1.45–1.88 과대. (iii) B/G 가 크면 '연성 → 인성' 으로 읽는 Pugh 휴리스틱이 Li 부격자 이동 · 크리프 계에 맞는다는 근거가 없다. (iv) 입력이 결함 없는 단일 상 · 0 K 라서 다공 펠릿 · 입계 · 온도는 모형 밖이다 | 원문에 없음 · 비 [카드 산술 · Table 1 · §3c] · (iii)–(iv) = 우리 판단 |
| Q5 **DFT 벽개 에너지 (2γ · W_sep) 와의 관계** | Eq. 1 K_g = 2√(γ_s · G / (1 − ν)) 을 'theoretical fracture toughness' 라 부르고, 실측 K_IC 가 이보다 'considerably lower' 하다고 말한다. γ_s · K_g 값은 하나도 없다. 따라서 🅲 와 🅰 · 🅱 를 숫자로 잇는 근거가 원문에 없다. Eq. 1 은 평면변형 Griffith 식 √(2γ_s·E/(1−ν²)) 와 같다 (E = 2G(1+ν) 대입) | Eq. 1 [인쇄 p.2] · γ_s · K_g 값 = 원문에 없음 · 동치 [카드 산술 · 대수] |
| Q6 **입력을 만드는 조건** | VASP · PBE-GGA · PAW · Reuss-Voigt-Hill (VRH) 다결정 평균 G · B · 원자당 V0. 금속 DOS 는 스핀 합이고, 자유전자 기준 g(E_F)_FEG = 0.025 states eV⁻¹ Å⁻³ 로 나눈다. k-mesh · ecut · 변형 크기 · relaxed-ion 여부 · DFT+U · 수렴 기준은 원문에 없다 | [인쇄 Table I · II 캡션 p.3–4 · 본문 p.4] · 나머지 [미확인] |
| Q7 **온도 · 미세조직** | 실측은 'at room temperature' 이고, DFT 는 정적 계산이다 (온도 언급 없음). 입경 · 기공 · 결함 · 시험법 차이는 모형에 없고 'can be affected by many factors' 한 줄뿐이다 | [인쇄 Table 캡션 p.3–4 · 본문 p.5] · 나머지 원문에 없음 |
| Q8 **민감도** (우리 쪽 오차 예산) | 원문에 없다. 우리 셈: ∂lnK = ½∂lnG + ½∂lnB + ⅙∂lnV0 이므로 모듈러스가 10 % 흔들리면 K 는 5 %, V0 가 10 % 흔들리면 K 는 1.6 %. Table 1 안에서 V0^(1/6) 은 1.34–1.76 ×10⁻⁵ m^1/2 (×1.32) 로 거의 고정이고, √(G·B) 는 19.2–474 GPa (×25) 로 크게 움직인다. 결국 K 를 정하는 것은 √(G·B) 다 | [카드 산술 · Eq. 3 · Table 1 (diamond · CdSe · NaCl 행)] |

---

## 1. 한 줄 요약

DFT 로 얻는 **전단 · 부피 탄성률 G · B 와 원자당 부피 V0 만으로** 공유 · 이온 결정의 파괴 인성을 **K_IC = V0^(1/6)·√(G·B)** 로 어림하고 (k 하나만 맞춤 · 세라믹 28 종 r = 0.97 · RMSE ≈ 0.4 MPa·m^1/2), 금속 · 금속간 화합물은 **페르미 준위 DOS 와 Allen 전기음성도로 만든 증강 인자 α** 를 곱해 넓힌 경험 모형이다. 우리 쪽에는 탄성 결과에서 바로 뽑을 수 있는 **🅱 부류 '경험식 K_IC' 의 정의서**로 쓴다. 다만 Li 화합물이 하나도 없고 무른 끝의 상대 오차가 크며, 원문 표 · 그림 사이에 어긋남이 여럿 있다 (§14).

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| H. Niu · S. Niu · A. R. Oganov | *J. Appl. Phys.* 125, 065105 (2019) | 10.1063/1.5066311 | 공유 · 이온 결정 34 (Table 1) + 금속 · 청동 · 금속간 화합물 18 (Table 2) | DFT 입력 (VASP-PBE 탄성 · DOS) + 경험 회귀 · 실측은 문헌 소환 |

**동기** (p.1–2)
- K_IC 는 균열 진행에 대한 저항으로 '가장 중요한 기계 물성 중 하나'다. 굴착 비트 · 방탄 조끼처럼 경도와 인성이 함께 필요한 응용이 있고, diamond 는 비싸고 화학 · 열 안정성이 약하며, WC 는 무겁고 초경질이 아니라는 동기 서술 (p.1).
- 응집 에너지와의 상관 (Ref. 3) 은 금속이 응집 에너지가 더 낮은데도 K_IC 가 더 높아서 실패한다 → 'K_IC is not a function of just the scalar cohesive energy' (p.1).
- ideal strength · band gap · ionicity 를 넣은 시도 (Refs. 2, 4) 는 'still insufficient for actual applications' (p.1).
- 경도 쪽에서는 G 와 Pugh 비 B/G 를 조합한 Chen 모형 (Ref. 9) 이 '매우 믿을 만하다' 고 증명됐다고 저자는 본다. 결합 세기 개념의 공유 (Ref. 14) · 이온 (Ref. 15) 경도 모형, 그리고 G 와 unstable stacking energy 로 Mode II · III 인성을 계산한 Rice (Ref. 16) 를 들고 → '탄성 · 전자 물성으로 인성 모형을 만들 수 있나' 라는 질문으로 이어 간다 (p.2).

**질문**: (1) 공유 · 이온 결정의 K_IC 를 주로 탄성 물성으로 쓸 수 있나? (2) 금속이 1–2 자릿수 더 질긴 것을 DOS · 전기음성도로 담을 수 있나? (3) 모든 입력이 첫원리 계산으로 나오게 할 수 있나? (p.2)

**원문에서 확인한 핵심 참고문헌** (쪽 그림 p.6 = PDF p.7 로 권 · 쪽 · 연도 대조)
- Ref. 8 S. Pugh, *Philos. Mag.* 45, 823 (1954) — B/G · 연성 · 취성
- Ref. 9 X.-Q. Chen, H. Niu, D. Li, and Y. Li, *Intermetallics* 19, 1275 (2011) — Chen 경도 모형 (Hv_pre 의 출처)
- Ref. 16 J. R. Rice, *J. Mech. Phys. Solids* 40, 239 (1992)
- Ref. 17 A. A. Griffith and M. Eng, *Philos. Trans. R. Soc. Lond. A* 221, 163 (1921) · Ref. 18 G. R. Irwin, *J. Appl. Mech.* 24, 361 (1957) · Ref. 19 R. M. Thomson, *J. Phys. Chem. Solids* 48, 965 (1987) — Eq. 1 의 출처
- Ref. 20 R. G. Munro, S. W. Freiman, and T. L. Baker, *Fracture Toughness Data for Brittle Materials* (NIST, 1998) — Table 1 실측 K_IC 의 기본 출처
- Ref. 25 R. Hill, *Proc. Phys. Soc.* 65, 349 (1952) — VRH
- Ref. 36 L. C. Allen, *J. Am. Chem. Soc.* 111, 9003 (1989) — Allen 전기음성도
- Refs. 2–4 Z. Ding, S. Zhou, and Y. Zhao, *Phys. Rev. B* 70, 184117 (2004) · S. King and G. Antonelli, *Thin Solid Films* 515, 7232 (2007) · S. Ogata and J. Li, *J. Appl. Phys.* 106, 113534 (2009) — 선행 이론 시도
- Refs. 21–24 PBE (*Phys. Rev. Lett.* 77, 3865 (1996)) · PAW (P. E. Blochl, *Phys. Rev. B* 50, 17953 (1994)) · VASP (*Phys. Rev. B* 47, 558 (1993) · *Phys. Rev. B* 54, 11169 (1996))
- Refs. 38–41 금속간 화합물 실측 (Rigney & Lewandowski *Mater. Sci. Eng. A* 149, 143 (1992) · Specht & Neumann *Intermetallics* 3, 365 (1995) · Ast et al. *J. Mater. Res.* 31, 3786 (2016) · Gerberich et al. *Structural Intermetallics* (TMS, 1993))

---

## 3. 핵심 수치 총정리 ★

### 3a. 식 · 맞춤 상수

| 식 | 내용 | 맞춤 상수 · 기준값 | 표지 · 위치 |
|---|---|---|---|
| Eq. 1 | K_g = 2√(γ_s·G/(1 − ν)) — Mode I 이론 파괴 인성. 균열 끝 두 새 표면의 2γ_s 가 탄성 구동력과 맞선다 | 없음 (값 0 개) | [인쇄 p.2] · 🅲 |
| Eq. 2 | K_IC ∝ G·(B/G)^k | k | [인쇄 p.2] |
| Eq. 3 | K_IC = V0^(1/6)·G·(B/G)^(1/2) (V0 m³ · G, B MPa → MPa·m^1/2) | **k ≈ 0.5** ('about 0.5') · 앞 계수 = 1 | [인쇄 p.2] · 🅱 |
| Eq. 4 | K_IC = (1 + α)·V0^(1/6)·G·(B/G)^(1/2) | α | [인쇄 p.3] · 🅱 |
| Eq. 5 | α = 43·g(E_F)_R^(1/4) (순금속) | **43 · 지수 1/4** (Table 2 순금속에 맞춤) | [인쇄 p.4] |
| 기준 | g(E_F)_R = g(E_F)/g(E_F)_FEG · Al 원자 부피와 원자가 전자로 만든 자유전자 기체 | **g(E_F)_FEG = 0.025 states eV⁻¹ Å⁻³** | [인쇄 p.4] |
| Eq. 6 | f_EN = β / [1 + (C¹_m·C¹_n / C²_{m+n}) · √((χ_A − χ_B)² / (χ_A·χ_B))]^γ | **β = 0.3 · γ = 8** (Table 2 금속간 화합물에 맞춤) | [인쇄 p.5] |
| Eq. 7 | α = 43·g(E_F)_R^(1/4)·f_EN ('for pure metals and intermetallics') | — | [인쇄 p.5] |

**식 풀이 [카드 산술 · 대수]**
- Eq. 3 = √(G·B)·V0^(1/6). 차원은 MPa × (m³)^(1/6) = MPa·m^1/2 로 맞는다. 맞춘 것은 사실상 지수 k 하나뿐이다 (V0 의 지수 1/6 은 차원으로 강제됨).
- Eq. 1 에 E = 2G(1+ν) 를 넣으면 √(2γ_s·E/(1−ν²)) 가 된다. 곧 평면변형 Griffith 식과 같다.
- Eq. 6 의 조합 인자 C¹_m·C¹_n/C²_{m+n} = 2mn/((m+n)(m+n−1)) 는 모든 원자쌍 가운데 이종쌍의 비율이다. AB → 1, A₃B → 0.5. 근호 항은 |χ_A − χ_B|/√(χ_A·χ_B) 와 같다.
- χ_A = χ_B 이면 f_EN = β = 0.3 이다. 그러면 Eq. 7 은 순금속에서 Eq. 5 의 0.3 배가 되어 Eq. 5 와 어긋난다 (§14 불일치 ③).

**풀어 쓴 예 (NaCl · 단위 확인) [인쇄 Table 1 입력 · 카드 산술]**: V0 = 22.61 Å³ = 22.61×10⁻³⁰ m³ → V0^(1/6) = 1.68×10⁻⁵ m^1/2. G = 14.8 GPa = 14 800 MPa. B/G = 24.9/14.8 = 1.68 → (B/G)^(1/2) = 1.297. K = 1.68×10⁻⁵ × 14 800 × 1.297 = 0.323 → 인쇄값 0.32 와 같다.

### 3b. 검증 통계 — 원문이 준 것과 우리 셈

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| G 대 실측 K_IC 상관 계수 (세라믹) | 0.90 | [인쇄 p.2 · Fig. 1] |
| Eq. 3 예측 대 실측 상관 계수 (세라믹) | 0.97 | [인쇄 p.3 · Fig. 2] |
| RMSE (세라믹) | 'about 0.4 MPa m^1/2' | [인쇄 p.3] |
| 상관 계수 · RMSE 를 셀 때 한 물질의 실측값 여러 개 · 범위를 어떻게 다뤘나 · WC 포함 여부 | 원문에 없음 | [미확인] |
| Table 1 행 수 | 34 = 실측 있음 28 + 예측 전용 6 (WB3 · CrB4 · SiO2 (stishovite) · γ-B28 · B6O · Fe3C) | [인쇄 Table 1 · 카드 산술 셈] |
| Table 1 실측값 낱개 수 | 46 (여러 값 · 범위 포함) | [카드 산술 셈 · Table 1] |
| Eq. 3 재계산 ↔ 인쇄 K_pre | 34 행 중 33 행이 ±0.01 안 · **ZnO2 한 행만 어긋남** (1.24 대 1.39) | [카드 산술 · §3c] |
| Table 2 행 수 | 18 = 순금속 10 + 청동 2 + 금속간 화합물 6 | [인쇄 Table 2] |
| Table 2 재계산 ↔ 인쇄 K_pre | 18 행 모두 ±0.2 안 (Ag 0.2 · 나머지 ≤ 0.1) | [카드 산술 · §3d] |
| 금속 · 금속간 화합물이 실측 범위 안에 든 행 | 범위가 있는 16 행 중 10 행 (Al · V · Ni · Fe · Au · β-Sn · Cu · Cu-Sn 3 % · Cu-Sn 9 % · FeAl). 범위 밖 6 행: Mg +12 % · Ti +9 % · Ag −15 % · Ni3Al +2 % · Ti3Al −21 % · NiAl +27 % (가까운 한계 기준). 단일값 2 행: TiAl +7.5 % · Al3Sc +66 % | [카드 산술 · Table 2] |
| 맞춘 상수 수 | 세라믹 1 (k) · 순금속 2 (43 · 1/4) · 금속간 화합물 2 (β · γ). 모두 같은 표로 맞추고 같은 표로 검증했다 | [인쇄 p.2 · p.4 · p.5] · 셈 [카드 산술] |

**예측/실측 비의 형태 [카드 산술 · Table 1]**: 높은 K 쪽 (WC 0.72 · TiN 0.66–0.98 · α-Si3N4 0.79 · AlN 0.82) 은 낮게, 낮은 K 쪽 (GaAs 2.30 · Y2O3 2.04 · InP 1.62–2.05 · ThO2 1.88 · Ge 1.64–1.78 · Si 1.40–1.68 · NaCl 1.45–1.88) 은 높게 나온다. 동적 범위가 실측보다 좁다. K_pre < 1.5 인 실측 13 행 중 8 행은 모든 실측값보다 예측이 크다 (Y2O3 · Si · GaP · Ge · MgF2 · GaAs · InP · NaCl).

### 3c. Table 1 전사 (공유 · 이온 결정 · 원문 'TABLE I' · p.3) + Eq. 3 재계산

> 원문 Table I 을 그대로 옮겼다. 🅰 (실측 · 문헌 소환 · 상온) 와 🅱 (경험식 · VASP-PBE-PAW · VRH · 0 K 입력) 를 원문처럼 나란히 둔다 (원문의 검증 비교 그 자체이기 때문). 🅲 값은 원문에 없다. 'Eq. 3 재계산' 은 인쇄된 G · B · V0 로 [카드 산술], B/G 괄호는 인쇄된 B ÷ G 재계산이 인쇄값과 ≥ 0.01 다를 때만 적었다. 굵은 글씨 = 큰 어긋남.

| Material | G (GPa) | B (GPa) | V0 (Å³/atom) | B/G 인쇄 (재계산) | 🅰 K_exp (MPa·m^1/2) | 🅱 K_pre 인쇄 | Eq. 3 재계산 | 🅳 Hv_exp (GPa) | 🅳 Hv_pre (GPa) | 예측/실측 [카드 산술] |
|---|---|---|---|---|---|---|---|---|---|---|
| Diamond | 520.3 | 431.9 | 5.70 | 0.83 | 5.3, 6.6, 6.7 | 6.33 | 6.33 | 96 | 93.5 | 1.19 · 0.96 · 0.94 |
| WC | 301.8 | 438.9 | 10.61 | 1.46 (1.45) | 7.5 (Ref. 20) | 5.40 | 5.40 | 24, 30 | 29.3 | 0.72 |
| BN | 403.4 | 403.7 | 5.95 | 1.00 | 5 | 5.43 | 5.43 | 66 | 63.8 | 1.09 |
| TiN | 183.2 | 282 | 9.66 | 1.54 | 3.4, 4.28, 5.0 (Ref. 20) | 3.32 | 3.32 | 23 | 22.5 | 0.98 · 0.78 · 0.66 |
| TiC | 176.9 | 250.3 | 10.19 | 1.42 (1.41) | 2-3, 3.8 (Ref. 20) | 3.10 | 3.10 | 24.7 | 24.5 | 1.03–1.55 · 0.82 |
| SiC | 196.6 | 224.9 | 10.49 | 1.14 | 3.1, 3.3, 4.0 | 3.11 | 3.11 | 34 | 34.5 | 1.00 · 0.94 · 0.78 |
| Al2O3 | 164.3 | 254.2 | 8.75 | 1.55 | 3 (Ref. 28), 3-4.5 | 2.93 | 2.93 | 20 | 20.6 | 0.98 · 0.65–0.98 |
| B4C | 191.9 | 225.8 | 7.42 | 1.18 | 3.08, 3.2, 3.7 | 2.91 | 2.91 | 30 | 32.8 | 0.94 · 0.91 · 0.79 |
| AlN | 122.1 | 194.1 | 10.63 | 1.59 | 2.79 | 2.28 | 2.28 | 18 | 16.3 | 0.82 |
| TiO2 | 110.1 | 209.2 | 12.22 | 1.90 | 2.1 (Ref. 29), 2.8 | 2.30 | 2.30 | — | 11.7 | 1.10 · 0.82 |
| α-Si3N4 | 120.1 | 233.8 | 10.62 | 1.95 | 3.12 (Ref. 30) | 2.48 | 2.48 | — | 12.1 | 0.79 |
| MgO | 130.3 | 158.3 | 9.67 | 1.21 | 1.9, 2.0 | 2.09 | 2.10 | — | 24.5 | 1.10 · 1.05 |
| ThO2 | 88.1 | 187.7 | 14.79 | 2.14 (2.13) | 1.07 | 2.01 | 2.01 | — | 8.3 | 1.88 |
| MgAl2O4 | 96.1 | 180.2 | 9.73 | 1.88 | 1.83, 1.94, 1.97 | 1.92 | 1.92 | — | 10.8 | 1.05 · 0.99 · 0.97 |
| Y2O3 | 61.3 | 138.5 | 15.33 | 2.26 | 0.71 | 1.45 | 1.45 | 7.5 | 5.5 | 2.04 |
| ZnO2 (표기 그대로) | 62.1 | **113.8** | 10.15 | **2.32 (1.83)** | 1.6, 2.5 | **1.39** | **1.24** | — | 5.3 | 0.87 · 0.56 |
| Si | 66.3 | 98.2 | 20.41 | 1.48 | 0.79, 0.95 | 1.33 | 1.33 | 12 | 11.7 | 1.68 · 1.40 |
| GaP | 55.8 | 88.8 | 21.18 | 1.59 | 0.9 (Ref. 28) | 1.17 | 1.17 | 9.5 | 9.2 | 1.30 |
| Ge | 53.1 | 72.2 | 24.17 | 1.36 | 0.59-0.64 (Ref. 31) | 1.05 | 1.05 | 11.2 | 8.8 | 1.64–1.78 |
| MgF2 | 52.2 | 95.3 | 11.36 | 1.83 | 0.98 | 1.05 | 1.06 | — | 6.9 | 1.07 |
| GaAs | 46.7 | 75.5 | 23.92 | 1.62 | 0.44 (Ref. 32) | 1.01 | 1.01 | 7.5 | 7.8 | 2.30 |
| BaTiO3 | 45.1 | 94.9 | 13.15 | 2.11 (2.10) | 1.05 | 1.01 | 1.01 | — | 4.7 | 0.96 |
| InP | 34.3 | 72.5 | 26.99 | 2.11 | 0.42-0.53 (Ref. 34) | 0.86 | 0.86 | 5.4 | 3.6 | 1.62–2.05 |
| **ZnS** | 32.8 | 78.4 | 20.21 | 2.39 | 0.75, 1.0 | 0.84 | 0.84 | 1.8 | 2.5 | 1.12 · 0.84 |
| ZnSe | 28.1 | 58.4 | 23.60 | 2.07 (2.08) | 0.32 (Ref. 28), 1 (Ref. 28) | 0.68 | 0.69 | 1.4 | 2.9 | 2.13 · 0.68 |
| **CdS** | 18.6 | 61.1 | 26.07 | 3.28 | 0.33-0.76 (Ref. 33) | 0.58 | 0.58 | — | — | 0.76–1.76 |
| CdSe | 16.3 | 53.1 | 29.79 | 3.26 | 0.33-1.2 (Ref. 33) | 0.52 | 0.52 | — | — | 0.43–1.58 |
| NaCl | 14.8 | 24.9 | 22.61 | 1.69 (1.68) | 0.17-0.22 (Ref. 35) | 0.32 | 0.32 | 0.3 | 2.2 | 1.45–1.88 |
| WB3 | 220.1 | 307.2 | 8.79 | 1.40 | — | 3.73 | 3.74 | 28.1-43.3 (Ref. 27) | 28.8 | — |
| CrB4 | 261.0 | 265.3 | 7.45 | 1.01 (1.02) | — | 3.68 | 3.68 | — | 48 | — |
| SiO2 (stishovite) | 220.0 | 305.0 | 7.75 | 1.37 (1.39) | — | 3.64 | 3.64 | 33 | 30.4 | — |
| γ-B28 | 236.0 | 224.0 | 6.99 | 0.95 | — | 3.18 | 3.18 | 50 | 49.0 | — |
| B6O | 204.0 | 228.0 | 7.39 | 1.12 | — | 3.01 | 3.01 | 38 | 36.4 | — |
| Fe3C | 81.5 | 223.2 | 9.51 | 2.74 | — | 1.96 | 1.96 | — | 5.1 | — |

- 캡션 (p.3): 실측 K_IC 는 'obtained according to American Society for Testing and Materials (ASTM) standards is taken from Ref. 20 unless otherwise specified', Hv_exp 는 Refs. 9 · 14 에서, Hv_pre 는 Chen 모형 (Ref. 9) 으로 얻었다. Chen 경도 식 자체는 원문에 인쇄되어 있지 않다.
- Table 1 의 범위 [카드 산술 · 인쇄값]: G 14.8 (NaCl) – 520.3 (Diamond) GPa · B 24.9 (NaCl) – 438.9 (WC) GPa · V0 5.70 (Diamond) – 29.79 (CdSe) Å³/atom · B/G 0.83 (Diamond) – 3.28 (CdS).

### 3d. Table 2 전사 (금속 · 금속간 화합물 · 원문 'TABLE II' · p.4) + Eq. 4–7 재계산

> 입력은 VASP-PBE-PAW · VRH · 0 K 이고, Fe 는 강자성 상이다 (각주 a). f_EN · α 재계산 · K 재계산은 [카드 산술] 이다. K 재계산은 인쇄된 α 로 Eq. 4 를 다시 푼 값이고, α 재계산은 Eq. 5 (순금속 · 청동) 또는 Eq. 7 (금속간 화합물) 로 다시 푼 값이다. 🅰 (실측) 와 🅱 (경험식) 를 원문처럼 나란히 둔다.

| Material | G (GPa) | B (GPa) | V0 (Å³/atom) | α 인쇄 (재계산) | B/G 인쇄 (재계산) | g(E_F)_R | χ_A | χ_B | f_EN [카드 산술] | 🅰 K_exp | 🅱 K_pre 인쇄 | K 재계산 | 예측/실측 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mg | 24.3 | 44.6 | 22.87 | 35.3 (35.2) | 1.84 | 0.45 | … | … | — | 16-18 | 20.1 | 20.1 | 1.12–1.26 |
| Al | 27.6 | 75 | 16.47 | 44.2 | 2.72 | 1.12 | … | … | — | 30-35 | 32.8 | 32.8 | 0.94–1.09 |
| V | 37.1 | 179.2 | 13.41 | 65.9 | 4.84 (4.83) | 5.52 | … | … | — | 70-150 | 84.0 | 84.1 | 0.56–1.20 |
| Ti | 44.8 | 110.8 | 17.05 | 52.3 | 2.47 | 2.18 | … | … | — | 50-55 | 60.2 | 60.2 | 1.09–1.20 |
| Ni | 82.3 | 180.8 | 10.78 | 68.6 | 2.20 | 6.48 | … | … | — | 100-150 | 126.2 | 126.2 | 0.84–1.26 |
| Fe (강자성) | 94.1 | 193.9 | 11.97 | 59.2 | 2.06 | 3.60 | … | … | — | 120-150 | 123.1 | 123.0 | 0.82–1.03 |
| Ag | 29.6 | 103.8 | 17.67 | 36.9 | 3.51 | 0.54 | … | … | — | 40-105 | 34.1 | 33.9 | 0.32–0.85 |
| Au | 27.5 | 171.7 | 17.85 | 37.2 | 6.24 | 0.56 | … | … | — | 40-90 | 42.5 | 42.4 | 0.47–1.06 |
| β-Sn | 21.1 | 46.2 | 28.4 | 38.6 | **1.98 (2.19)** | 0.65 | … | … | — | 15-30 | 21.6 | 21.6 | 0.72–1.44 |
| Cu | 49.8 | 145.4 | 11.94 | 41.5 | 2.92 | 0.87 | … | … | — | 40-100 | 54.7 | 54.7 | 0.55–1.37 |
| Cu-Sn (3% Sn) | 56.1 | 135.2 | 12.25 | 42.3 (42.2) | 2.41 | 0.93 | … | … | — | 40-80 (tin bronze) | 57.1 | 57.3 | 0.71–1.43 |
| Cu-Sn (9% Sn) | 47.1 | 101.1 | 12.94 | 39.6 | 2.15 | 0.72 | … | … | — | 40-80 (tin bronze) | 42.9 | 42.9 | 0.54–1.07 |
| Ni3Al | 81.9 | 179.8 | 11.27 | 10.8 | 2.14 | 5.16 | 1.88 | 1.613 | 0.166 | 18.7-20.9 (Ref. 38) | 21.4 | 21.4 | 1.02–1.14 |
| FeAl | 95.0 | 174.9 | 11.78 | 8.4 | 1.84 | 4.98 | 1.80 | 1.613 | 0.130 | 16.6-25 (Ref. 39) | 18.2 | 18.3 | 0.73–1.10 |
| Ti3Al | 62.6 | 115.1 | 16.51 | 7.2 | 1.94 | 1.08 | 1.38 | 1.613 | 0.164 | 14-18 | 11.1 | 11.1 | 0.62–0.79 |
| NiAl | 72.1 | 162.5 | 12.02 | 4.5 | 2.25 | 1.43 | 1.88 | 1.613 | 0.096 | 6.4-7.1 (Ref. 40) | 9.0 | 9.0 | 1.27–1.41 |
| TiAl | 74.8 | 109.8 | 16.15 | 4.9 (4.95) | 1.46 | 2.26 | 1.38 | 1.613 | 0.094 | 8 | 8.6 | 8.5 (α 4.95 면 8.6) | 1.08 |
| Al3Sc | 65.8 | 82.1 | 17.32 | 3.8 (3.93) | 1.24 | 0.81 | 1.613 | 1.19 | 0.096 | 3.5 (Ref. 41) | 5.8 | 5.7 (α 3.93 면 5.8) | 1.66 |

- **Eq. 3 만 쓴 금속 K (α = 0) [카드 산술]**: Mg 0.55 · Ni 1.81 · Fe 2.04 MPa·m^1/2. 그래서 (1+α) = 4.8–69.6 이 금속 K 의 대부분을 만든다. 'If we use Eq. (3) directly … much lower' (p.3) 를 숫자로 확인한 셈이다.
- g(E_F)_R 이 0.45 → 6.48 로 ×14 커질 때 α 는 35.3 → 68.6 으로 ×1.94 만 커진다 (지수 1/4) [인쇄 · 카드 산술].
- 청동 (Cu-Sn) 의 α 는 Eq. 5 값과 같다 (f_EN 을 쓰지 않음) [카드 산술]. 고용체 합금을 '순금속 쪽' 으로 둔다는 규칙은 원문에 적혀 있지 않다.
- 청동 초격자: 'replacing 1 and 3 Cu atoms with Sn atoms in a 2 × 2 × 2 supercell of Cu FCC lattice' (각주 b · p.4). 이것이 3 % · 9 % 가 되려면 관용 단위포 (4 원자) 의 2×2×2 = 32 원자여야 한다. 1/32 = 3.1 % · 3/32 = 9.4 % [카드 산술]. 원시 단위포 (8 원자) 라면 12.5 % · 37.5 % 가 되어 이름과 맞지 않는다.

### 3e. 부류 표지 요약 — 이 논문의 값은 어느 부류인가

| 부류 | 이 논문에 있는 값 | 위치 |
|---|---|---|
| 🅰 실측 K_IC (상온 · 문헌 소환) | Table 1 46 개 · Table 2 18 행 | Table 1 · Table 2 · Fig. 1 · Fig. 2 · Fig. 4 의 가로축 |
| 🅱 경험식 K_IC (Eq. 3/4 · PBE 0 K 입력) | Table 1 34 · Table 2 18 | Table 1 · Table 2 · Fig. 2 · Fig. 4 의 세로축 · Fig. 5 세로축 |
| 🅲 이론 K_g · DFT 벽개 에너지 (2γ · W_sep · W_ad) | **0 개** (Eq. 1 의 꼴만) | p.2 |
| 🅳 경도 Hv (실측 · Chen 모형) | Table 1 열 2 개 | Table 1 · Fig. 5 가로축 (= Hv_pre) |

---

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부

### 4a. 데이터 (실측은 모두 문헌 소환 · 이 논문의 실험은 0)
- **Table 1 실측 K_IC**: 기본 출처는 Ref. 20 (NIST 1998 · 'ASTM standards'), 개별 출처는 Ref. 28 (Al2O3 의 3 · GaP · ZnSe) · Ref. 29 (TiO2 2.1) · Ref. 30 (α-Si3N4) · Ref. 31 (Ge) · Ref. 32 (GaAs) · Ref. 33 (CdS · CdSe) · Ref. 34 (InP) · Ref. 35 (NaCl) (Table 1 캡션 · p.3).
- 실측 시편 형태 (단결정 · 다결정), 시험법 (SENB · 압흔 등), 입경 · 기공률, 한 물질에 값이 여럿일 때 어느 것을 쓰는지는 원문에 없다 [미확인].
- **Table 2 실측 K_IC**: 금속간 화합물 Ni3Al (Ref. 38) · FeAl (Ref. 39) · NiAl (Ref. 40) · Al3Sc (Ref. 41). 순금속 10 · 청동 2 · Ti3Al · TiAl 은 출처 표기가 없다 [미확인]. 청동 실측은 'Tin bronze' 일반값이다 (각주 c).
- **경도**: Hv_exp 는 Refs. 9 · 14 (WB3 는 Ref. 27), Hv_pre 는 Chen 모형 (Ref. 9 · 식 미인쇄) (p.3).
- 재료 제조사 · 등급 · 입자 크기 · 조성 (wt%) · 공정 (압력 · 온도 · 시간 · 두께 · 면적) — 해당 없음 (계산 + 문헌 소환 논문).

### 4b. DFT 입력 (자세한 것은 §8)
- 'Elastic properties and volume per atom V0 of materials are calculated within the framework of density functional theory using the Perdew, Burke, and Ernzerhof (PBE) exchange-correlation functional … projector-augmented waves method … VASP' (Table I · II 캡션 · p.3–4).
- B · G 는 'determined with Reuss-Voigt-Hill approximation' (p.3–4).
- 금속 DOS: 'we sum up the spin-up and spin-down electron DOS for magnetic materials' (p.4).
- 청동은 FCC Cu 의 2×2×2 초격자에서 Sn 1 · 3 개 치환 (p.4).

### 4c. 맞춤
- k ≈ 0.5 ← Table 1 (p.2) · 43 과 지수 1/4 ← Table 2 순금속 (p.4) · β = 0.3, γ = 8 ← Table 2 금속간 화합물 (p.5).
- 맞춤 방법 (최소제곱 여부 · 로그 공간 여부 · 가중치 · 범위값 처리) 은 원문에 없다 [미확인]. k 를 맞출 때 앞 계수를 1 로 묶었는지도 원문에 없다 [미확인].

### 4d. 통계
- 상관 계수 0.90 (Fig. 1) · 0.97 (Fig. 2) · RMSE ≈ 0.4 MPa·m^1/2 (Fig. 2) — 모두 세라믹 (p.2–3). 금속 · 금속간 화합물은 통계가 없다.

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 이론 배경 — Eq. 1 (p.2)
- Mode I (하중이 벽개면에 수직) 에서 결합이 끊기며 새 표면이 생긴다. 균열 끝 두 표면의 표면장력 2γ_s 가 탄성 구동력과 맞선다 → K_g = 2√(γ_s·G/(1−ν)) [인쇄 Eq. 1].
- 저자: 실측 K_IC 는 K_g 보다 'considerably lower' 해서 Eq. 1 은 실용성이 없다. 다만 '파괴 인성과 탄성 물성의 물리적 상관' 이라는 실마리는 준다 (p.2).
- **관측 · 해석 구분**: 'K_IC ≪ K_g' 는 원문 안에서 숫자로 뒷받침되지 않는다 (K_g · γ_s 값 0 개). 우리 W_ad 갈래에 주는 것은 부류 구분의 근거뿐이다 (§7 · 포메이션 ①).

### 5.2 G 와 실측 K_IC — `Fig. 1` (p.2)
- **축**: 가로 Shear modulus G (GPa) · 0–550 (눈금 0 · 100 · … · 500). 세로 Experimental K_IC (MPa·m^1/2) · 0–8. 빨간 점, 맞춤선 없음.
- **점 수**: 판독 ≈34 점 (겹침 때문에 ±3) [판독]. Table 1 실측값 낱개 46 개 [카드 산술] 보다 적다. 어느 값을 골라 찍었는지는 원문에 없다.
- **특징점** [판독 · 가로 ±5 GPa · 세로 ±0.1]:
  - 가장 낮은 점 ≈(15, 0.2) → NaCl (14.8 · 0.17–0.22 [인쇄 Table 1]).
  - G ≈15–70 무리: K 대부분 ≈0.4–1.1, 이 구간 최고 ≈(62, 1.6) → ZnO2 (62.1 · 1.6 [인쇄]).
  - ≈(88, 1.07) ThO2 · ≈(96, 2.0) MgAl2O4 [인쇄 대응].
  - G ≈110–130: K ≈2.7–2.8 네 점.
  - G ≈155–200: K 3.0–5.0 아홉 점 · 최고 5.0 은 G ≈183 (TiN 5.0 [인쇄]).
  - **최고점 K = 7.5** (WC [인쇄 Table 1]) 은 G ≈280 (300 눈금 왼쪽 · ±10) [판독] 에 있다. Table 1 의 WC G 는 301.8 [인쇄] 이라 판독 오차보다 크게 어긋난다 (§14 ⑥).
  - ≈(403, 5.0) BN · ≈(520, 5.3) · ≈(520, 6.6) Diamond (6.7 은 겹침) [인쇄 대응].
  - ≈(105, 0.8) 처럼 Table 1 에서 짝을 바로 찾지 못한 점도 있다 [판독 · 불확실].
- **꺾임 · 포화**: G ≈200 GPa 까지는 K 가 오르다가 그 위에서는 흩어진다 (BN 403 GPa 의 5.0 < WC 의 7.5) [판독 · 인쇄 대응].
- **저자 해석**: 'not linear, but in general, K_IC increases with G … correlation coefficient … 0.90' → G 에 보정을 붙이면 된다 (p.2).

### 5.3 Pugh 비 · Eq. 2–3 · 세라믹 검증 — `Fig. 2` · `Table 1` (p.2–4)
- **논리 사슬** (p.2): Pugh (Ref. 8) — B/G 가 낮을수록 더 취성 · 파괴 임계 변형 ε ∝ (B/G)² → 인성 높은 재료는 높은 연성 · 높은 임계 변형 → 'we conclude that B/G is in positive correlation with fracture toughness'. B/G 단독 대 K_IC 그림이나 상관 계수는 원문에 없다 (해석 단계).
- Eq. 2 → 차원을 맞추려 V0 를 넣고 → Table I 맞춤으로 k ≈ 0.5 → Eq. 3.
- **`Fig. 2` 실독**:
  - 축: 가로 Experimental K_IC · 세로 Predicted K_IC, 모두 0–7 MPa·m^1/2. 보라 실선 y = x. 보라 점선 두 줄 = RMSE 띠 (캡션). 위 점선은 x = 0 에서 y ≈0.4, 아래 점선은 y = 0 에서 x ≈0.4 [판독 ±0.05] → y = x ± 0.4 로 본문 RMSE 0.4 와 맞는다.
  - 점 ≈33 개 [판독 ±3].
  - 띠 위로 벗어난 점 (좌표는 [인쇄 Table 1] 이고 그림에서 그 자리에 보임): ThO2 (1.07, 2.01) · Y2O3 (0.71, 1.45) · GaAs (0.44, 1.01) · Diamond (5.3, 6.33).
  - 띠 아래: α-Si3N4 (3.12, 2.48) · ≈(2.8, 2.24) [판독] (TiO2 2.8/2.30 또는 AlN 2.79/2.28 쪽).
  - 띠 밖 점은 ≈6–8 / ≈33 [판독].
  - 오른쪽 위: Diamond (6.6, 6.33) · (6.7, 6.33) 이 아래 점선 바로 위에, BN (5, 5.43) 이 실선 근처에 있다.
  - **Table 1 에 없는 좌표** [판독 ±0.05]: (≈4.28, ≈4.9) · (≈5.0, ≈4.9) 두 점과 (≈2.8, ≈2.56) 한 점. 가로값 4.28 · 5.0 은 TiN 의 실측값과 같지만 Table 1 TiN 의 K_pre 는 3.32 [인쇄] 다. K_pre ≈4.9 인 행은 Table 1 에 없다.
  - **WC (7.5, 5.40)** 는 가로축 (0–7) 밖이라 그림에 없다. 세라믹 중 가장 크게 빗나간 행이다 (−28 % [카드 산술]).
- **저자 결론**: 'The high correlation coefficient and small RMSE indicate the reliability and robustness of the proposed model' (p.3).

### 5.4 금속 · Eq. 4–5 (p.3–4)
- **동기**: 금속은 이온 · 공유 결정보다 1–2 자릿수 더 질기다. 'which is due to the lower crack sensitivity of metallic bonding' (인과 주장 · 근거 수치 없음). 금속 결합은 쉽게 끊기고 다시 생기지만 이온 · 공유 결합은 끊기 어렵고 끊기면 다시 생기기 어렵다 (p.3).
- Eq. 3 을 금속에 그대로 쓰면 K 가 실측보다 훨씬 낮다 → (1+α) 를 붙인 Eq. 4.
- α 는 '금속성 정도' 를 나타내야 한다 → 페르미 준위 DOS. 차원을 없애려고 부피당 DOS 를 자유전자 기체 (Al 의 원자 부피 · 원자가 전자) 기준 0.025 states eV⁻¹ Å⁻³ 로 나눈다 → g(E_F)_R (p.4).
- 순금속 맞춤 → α = 43·g_R^(1/4) (Eq. 5).
- **기준값 0.025 확인 [카드 산술]**: 자유전자 공식 g(E_F) = 3n/(2E_F) 에 n = 3/16.47 Å⁻³ (Table 2 Al V0), E_F = (ħ²/2m)(3π²n)^(2/3) ≈ 11.7 eV 를 넣으면 ≈0.023 states eV⁻¹ Å⁻³ 이다. 인쇄값보다 ≈7 % 작다. 원문은 계산 과정 (부피 · 정의) 을 적지 않았다. 기준값의 절대 크기는 상수 43 에 흡수되므로 모형 안에서는 문제가 없지만, **다른 계산에서 g(E_F)_R 을 만들 때는 반드시 같은 0.025 로 나눠야** 43 이 의미를 갖는다.

### 5.5 금속간 화합물 · Eq. 6–7 · `Fig. 3` (p.4–5)
- 금속간 화합물은 서로 다른 원소 사이의 상호작용을 넣어야 한다 → 전기음성도. 'describes the tendency of an atom to attract electrons and thus forming localized states' (p.4).
- Eq. 6 은 이온성 (전기음성도 차의 제곱) 과 결합 세기 (전기음성도의 곱) 를 함께 넣는다 (p.5). 맞춤 → β = 0.3 · γ = 8.
- 재계산한 f_EN [카드 산술]: Ni3Al 0.166 · Ti3Al 0.164 · FeAl 0.130 · NiAl 0.096 · Al3Sc 0.096 · TiAl 0.094 → α 10.8 · 7.2 · 8.4 · 4.5 · 3.93 · 4.95 (인쇄 10.8 · 7.2 · 8.4 · 4.5 · 3.8 · 4.9).
- **TiAl 사례** (p.5): g_R 과 탄성은 순금속과 비슷하다 (TiAl g_R 2.26 · G 74.8 [인쇄] 대 Ti 2.18 · 44.8 [인쇄]). 그런데 K 는 순금속보다 훨씬 낮다 (실측 8 대 Ti 50–55 [인쇄]) → f_EN 이 중요하다.
- **`Fig. 3` 실독**:
  - 축: 가로 Electronegativity factor f_EN 0–0.3 · 세로 Relative DOS g(E_F)_R 0–8 · 색 막대 α 0–25 (눈금 0 · 5 · 10 · 15 · 20 · 25 · 'dimensionless').
  - 특징점 [판독 · 색 막대 보간 ±2] — 비교값은 Eq. 7 [카드 산술]:
    - f_EN = 0 세로줄 전체가 보라 ≈0 → Eq. 7 = 0.
    - (0.3, 8) 주황 ≈20–22 → Eq. 7 = 43 × 8^0.25 × 0.3 = 21.7.
    - (0.3, 1) 연두 ≈12–14 → 12.9.
    - (0.2, 4) 초록 ≈11–13 → 12.2.
    - (0.1, 4) 파랑-청록 ≈5–7 → 6.1.
    - 그림 안 최댓값 ≈21–22 로 색 막대 상한 25 보다 낮다.
  - 같은 α 선은 g 가 커질수록 왼쪽으로 휜다 (f_EN ∝ g^(−1/4) · g = 1 → 8 에서 ×1.68) [카드 산술].
  - 맨 아래 줄 (g → 0) 이 오른쪽 끝에서 파랑-청록 ≈5–8 [판독] 인 것은 g^(1/4) 가 0 근처에서 가파르기 때문이다 (g = 0.1 → 0.56) [카드 산술].
  - 그림은 Eq. 7 을 그대로 그린 것이고 새 자료는 없다.
- **저자 해석**: 'α along the electronegativity factor axis decreases much faster than along the g(E_F)_R axis' (p.5). 이는 α ∝ f_EN (1 차) 대 g^(1/4) 라는 식의 꼴에서 바로 나온다.
- **눈여겨볼 점**: 순금속 α 는 35.3–68.6 [인쇄 Table 2] 으로 `Fig. 3` 의 색 범위 (0–25 · 실제 ≤ 21.7) 밖에 있다. `Fig. 3` 은 금속간 화합물 영역만 그린다. 그런데 Eq. 7 문장은 순금속까지 덮는다고 적었다 → §14 불일치 ③.

### 5.6 전체 검증 — `Fig. 4` · `Table 2` (p.5)
- **축**: 가로 Experimental K_IC · 세로 Predicted K_IC, 모두 0–≈160 (눈금 0 · 50 · 100 · 150) MPa·m^1/2. 파란 점. 금속의 실측 범위를 가로 점선 막대로 그렸다 (캡션). 표지 = Fe · Ni · Co · Ti.
- **특징점** [판독 · 가로 ±3–5 · 세로 ±3]:
  - 'Fe' 표지 점 ≈(125, 126) · 막대 ≈100–150.
  - 'Ni' 표지 점 ≈(135, 123) · 막대 ≈115–155.
  - 'Co' 표지 점 ≈(110, 84) · 막대 ≈70–150.
  - 'Ti' ≈(52, 60) · 막대 ≈50–55 → Ti 행 (60.2 · 50–55 [인쇄]) 과 맞다.
  - 표지 없는 긴 막대 세 점: ≈(70, 55.5) 막대 ≈40–100 → Cu (54.7 · 40–100 [인쇄]) · ≈(72.5, 34) 막대 ≈40–105 → Ag (34.1 · 40–105 [인쇄]) · ≈(75, 42) 막대 ≈40–110.
  - ≈(32.5, 33) 짧은 막대 ≈30–35 → Al (32.8 · 30–35 [인쇄]).
  - ≈(17.5, 26) 막대 ≈10–25 [판독 · 불확실].
  - ≈17–21 / ≈18–21 무리 (Mg · Ni3Al · FeAl 쪽) · ≈(16, 11) 짧은 막대 → Ti3Al (11.1 · 14–18 [인쇄]).
  - 원점 근처 빽빽한 점 = 세라믹 (K ≤ 7.5) + NiAl · TiAl · Al3Sc.
- **표와 어긋나는 것** (§14 ④ · ⑧):
  - (가) 'Co' 점의 좌표 · 막대가 **Table 2 의 V 행** (84.0 · 70–150 · 중앙 110) 과 같다. Table 2 에는 Co 행이 없다.
  - (나) 'Fe' 표지 점 (≈126 · 막대 ≈100–150) 은 **Table 2 Ni 행** (126.2 · 100–150) 과, 'Ni' 표지 점 (≈123 · 중앙 ≈135) 은 **Fe 행** (123.1 · 120–150 · 중앙 135) 과 맞는다 → 표지가 표와 엇갈려 보인다.
  - (다) ≈(75, 42) 의 예측값은 Au (42.5) · Cu-Sn 9 % (42.9) 와 맞지만, 막대 (≈40–110) 는 두 행의 실측 범위 (40–90 · 40–80) 와 맞지 않는다.
  - (라) 예측 ≈26 점은 Table 2 에 짝이 없다.
  - (마) Cu-Sn 3 % (57.1 · 40–80) · β-Sn 의 15–30 막대는 판독으로 찾지 못했다.
  - 캡션은 'all the materials listed in Tables I and II' 라고 적었다.
- **표현 문제**: 선형축이라 세라믹 34 종이 원점의 한 덩어리가 된다. '세 자릿수' 주장을 이 그림으로는 볼 수 없다 (로그축이 아님).
- **저자 해석**: 'Taking into account the large spread of experimental values, our predicted results of K_IC are in good agreement' (p.5). Ni · Fe 가 가장 높다는 것이 'explains why they are intrinsically suitable for mechanical applications' 이고, 석기 → 청동 → 철기 시대 서술로 'improvement of fracture toughness played a key role in the evolution of society' (p.5) 라고까지 쓴다 (수사적 주장).

### 5.7 경도–인성 지도 — `Fig. 5` (p.5–6)
- **축**: 가로 Hardness (GPa) 0–100 · 세로 Fracture toughness K_IC (MPa·m^1/2) 0–7. 초록 점 (표지 점은 진하고, 나머지는 옅음).
- **가로축 = Hv_pre (Chen 모형)** 이라고 본 근거: Hv_exp 가 빈 MgO (24.5, 2.09) · ThO2 (8.3, 2.01) · CrB4 (48, 3.68) · Fe3C (5.1, 1.96) 가 그림에 있고 [인쇄 Table 1 좌표 · 그림에서 그 자리에 보임], Diamond 가 ≈93–94 [판독] (Hv_pre 93.5 · Hv_exp 96) 에 있다. **세로축 = K_pre** (Eq. 3). 따라서 두 축 모두 모형값이다.
- **표지 점** (좌표 = [인쇄 Table 1] Hv_pre · K_pre · 그림에서 그 자리에 보임): Diamond (93.5, 6.33) · c-BN (63.8, 5.43) · WC (29.3, 5.40) · WB3 (28.8, 3.73) · SiO2 (30.4, 3.64) · CrB4 (48, 3.68) · γ-B28 (49.0, 3.18) · SiC (34.5, 3.11) · B6O (36.4, 3.01) · B4C (32.8, 2.91) · Fe3C (5.1, 1.96).
- **Table 1 과 어긋나는 점** [판독 ±1 GPa · ±0.05]: ≈(16, 2.56). Hv_pre 16.3 은 AlN 이지만 Table 1 AlN 의 K_pre 는 2.28 [인쇄] 이다. `Fig. 2` 의 (≈2.8, ≈2.56) 와 같은 값이다 → 두 그림이 AlN 에 같은 다른 값 (≈2.56) 을 쓴 것으로 보인다 (§14 ⑤).
- **저자 해석**: diamond · c-BN · WC 가 경도와 인성의 최상 조합이고, 이것이 그들의 기술적 역할을 설명한다. diamond 의 'counterintuitive high fracture toughness' (p.6).

### 5.8 결론 절 (p.6)
- 결정 구조 정보와 그로부터 얻은 물성으로 공유 · 이온 결정용 '간단하고 정확한' 모형을 만들었다. 금속은 α (상대 DOS = 금속성 · 전기음성도 인자 = 이온성 · 결합 세기) 로 넓혔다.
- 'all the parameters … can be calculated directly and accurately by first-principles calculations and can be obtained from experiment'.
- 한계 · 적용 경계 서술은 결론에 없다.

---

## 6. 기전 종합 — **측정한 것 · 추론한 것**

| 구분 | 내용 | 근거 |
|---|---|---|
| 측정 · 계산으로 보인 것 | G 와 실측 K_IC 는 비선형 양의 상관 (r 0.90) | `Fig. 1` · p.2 |
| 측정 · 계산으로 보인 것 | Eq. 3 이 세라믹 28 종을 r 0.97 · RMSE ≈0.4 로 맞춘다 (in-sample) | `Fig. 2` · p.3 |
| 측정 · 계산으로 보인 것 | Eq. 3 은 금속을 크게 과소평가한다 (숫자는 원문에 없음 · 우리 재계산 Ni 1.81 대 실측 100–150) | p.3 · [카드 산술] |
| 측정 · 계산으로 보인 것 | Eq. 5 · Eq. 7 로 Table 2 를 재현 · 범위 안 10/16 | Table 2 · `Fig. 4` · [카드 산술] |
| 저자 해석 (검증 그림 없음) | 'B/G is in positive correlation with fracture toughness' — Pugh 의 연성 기준에서 끌어냄. B/G 단독 상관은 보이지 않았다 | p.2 |
| 인과 주장 (근거 없음) | 금속의 높은 K 는 'due to the lower crack sensitivity of metallic bonding' · 결합이 다시 생기기 때문 | p.3 |
| 설계 근거 (해석) | DOS = 금속성의 척도 · 전기음성도 = 국재 상태 · 이온성 · 결합 세기 | p.4–6 |
| 수사적 주장 | Ni · Fe 가 '본질적으로' 기계 응용에 맞음 · 인성 향상이 문명 발전의 열쇠 | p.5 |
| 제목 주장 'accurate' | 맞춤 자료와 검증 자료가 같다 · 따로 떼어 둔 시험 없음 · 전이 가능성은 시험하지 않음 | §3b |

---

## 7. 우리 DFT · 원장과의 대조 ★★ (`our_dft_baseline.md` · 값은 싣지 않음 — 위치와 상대 비교만)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 대상 계 | 공유 · 이온 결정 34 · 금속 18 · **Li 화합물 0** · 황화물 ZnS · CdS | Li6PS5Cl (comp1) · Li5.4PS4.4Cl1.6 (modelc) | 검증 집합 밖이라 외삽이다. 진짜 차이를 따지기 전에 적용 범위부터 문제다 |
| 탄성 입력 | VASP-PBE-PAW · C_ij → VRH G · B (relaxed-ion 여부 [미확인]) | E_VRH (relaxed-ion · C_ij) · B₀ (EOS BM3) — [D] · `db/properties/elastic.json` | Eq. 3 에는 **같은 C_ij 세트의 G_VRH · B_VRH** 를 넣어야 한다. EOS B₀ 를 VRH G 와 섞으면 방법이 섞인다. G 는 [D] 표에 없다 |
| B 의 자리 | Table 1 의 B 범위 24.9 (NaCl) – 438.9 (WC) GPa [인쇄] | [D] 의 EOS B₀ 로 보면 두 조성 모두 NaCl 근처이고, modelc 는 그 아래다 | 우리 계는 **검증 집합의 가장 무른 끝 또는 그 바깥**에 있다. 그 구간은 예측/실측 비가 ×0.43–2.30 으로 흩어지는 곳이다 (§3c) |
| V0 의 자리 | 5.70–29.79 Å³/atom [인쇄] | 두 조성의 원자당 부피 ([D] V0/fu ÷ fu 당 원자 수 [카드 산술]) 가 범위 안쪽 · 값은 db | V0 축으로는 외삽이 아니다. 그리고 V0 는 K 에 ⅙ 승으로만 들어간다 |
| 조성 경향 | — | comp1 → modelc: B₀ ↓ · E_VRH ↑ (방향 반대) — [D] '핵심 발산' | Eq. 3 은 √(G·B) 라서 두 축이 반대로 움직이면 순위가 G_VRH 와 B_VRH 의 상대 변화에 달린다. **계산 전에는 어느 조성이 더 질기다고 쓰지 않는다** |
| g(E_F) · α | 금속에만 · 절연체는 α = 0 | 두 조성 모두 PBE gap > 0 — [D] | α = 0 → Eq. 3 만 쓴다. gap 의 절대값 (PBE 과소평가) 은 이 모형에서 상관없다 |
| γ_s · Eq. 1 | γ_s 값 없음 · 'K_IC considerably lower than K_g' | γ 대조 위치: `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` · W_ad: `db/properties/adhesion.json` | 우리 γ · W_sep 로 Eq. 1 을 풀면 🅲 (이론 K_g) 이다. 🅰 · 🅱 와 같은 줄에 두지 않는다 |
| Ea · D · ESW · ICOHP · gap | 없음 | [D] | n/a |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)
1. **🅱 (경험식)**: "Eq. 3 (Niu 2019) 으로 우리 탄성 결과에서 K_IC 를 어림할 수는 있다. 다만 검증 집합에 Li 화합물이 없고 우리 B 가 그 집합의 하한 근처이므로 자릿수 수준의 어림 이상으로 쓰지 않는다."
2. **🅲 (이론 K_g · DFT 벽개)**: "우리 γ · W_sep 에서 나온 K 는 Griffith 형 이론값이다. 이 논문 스스로 실측 K_IC 와 다르다고 경고한다 (숫자 근거는 원문에 없음)."
3. **조성 간 비교**: comp1 ↔ modelc 의 순위는 같은 방법 · 같은 C_ij 세트 안에서의 상대 비교로만 쓴다. 차이가 몇 % 수준이면 범함수 · relaxed-ion 같은 방법 차이 (G · B 10 % → K 5 %) 와 구분되지 않는다.

### 7c. 우리가 계산으로 답할 수 있는 것 (제안 · 계산하지 않음)
- ① `db/properties/elastic.json` 의 C_ij 에서 G_VRH · B_VRH (같은 세트) 와 원자당 V0 로 Eq. 3 → comp1 · modelc 의 🅱 값을 낸다. 표에 '부류 B · Niu 2019 Eq. 3 · 검증 범위 밖' 을 달아 따로 기록한다.
- ② 같은 입력으로 Pugh B/G 를 내서 Table 1 의 B/G 범위 (0.83–3.28 [인쇄]) 안에 드는지 본다.
- ③ γ (pustorino2025 대조) 로 Eq. 1 K_g → 🅲 별도 표를 만든다. ① 과 나란히 두지 않고 비만 적는다.
- ④ 민감도: 범함수 · relaxed-ion 차이로 G · B 가 흔들리는 폭 → K 오차 띠 (∂lnK = ½∂lnG + ½∂lnB).

---

## 8. DFT / 계산 방법 ★

- **code / version**: VASP (Refs. 23 · 24) [인쇄 Table I · II 캡션] · 버전 [미확인]
- **functional + vdW**: PBE-GGA (Ref. 21) [인쇄] · vdW 보정은 언급 없음 [미확인]
- **pseudo / PAW**: PAW (Ref. 22) [인쇄] · 데이터셋 (원자가 배치) [미확인]
- **k-points / ecut / supercell / nat**: [미확인]. 유일한 초격자 = 청동 2×2×2 FCC (32 원자 [카드 산술]) [인쇄 각주 b]
- **DFT+U**: 언급 없음 (ThO2 · BaTiO3 · Fe3C · Ni · Fe 포함) [미확인]
- **자기**: Fe 는 강자성 상 [인쇄 각주 a] · DOS 는 스핀 합 [인쇄 p.4] · Ni 의 자기 처리는 언급 없음 [미확인]
- **탄성**: C_ij 계산법 (응력-변형 · 에너지-변형) · 변형 크기 · relaxed-ion 여부 [미확인] · 다결정 평균 = VRH (Ref. 25) [인쇄]
- **AIMD / MLIP**: 없음
- **무질서 처리**: 청동만 단일 배열 (Sn 1 · 3 개 치환 · 자리 선택 [미확인])
- **온도**: 정적 DFT (0 K 로 보임 · 온도 언급 없음) ↔ 실측은 상온 [인쇄 캡션]
- **DOS**: g(E_F) 의 smearing · k-mesh 수렴 [미확인]. 금속의 g(E_F) 는 이 설정에 민감한 양인데 원문은 아무 말이 없다

---

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | G (0–550 GPa) 대 🅰 실측 K_IC (0–8) · 세라믹 ≈34 점 [판독] · r 0.90 [인쇄 p.2] · G ≈200 위에서 흩어짐 · WC (K 7.5) 가 G ≈280 [판독] 에 있음 (Table 1 301.8) | G 하나로는 모자란다는 근거 그림 · 무른 끝 (G < 70) 무리의 K ≈0.2–1.6 이 우리 계의 위치 감각을 준다 |
| 2 | 🅱 Eq. 3 예측 대 🅰 실측 (0–7) · y = x 실선 · ±0.4 점선 (RMSE) · ≈33 점 · 띠 밖 ≈6–8 [판독] · Table 1 에 없는 좌표 (≈4.28, ≈4.9) · (≈5.0, ≈4.9) · (≈2.8, ≈2.56) [판독] · WC 는 축 밖 | 경험식 정확도의 원 그림. 인용할 때는 in-sample 이고 WC 가 빠졌으며 표와 어긋나는 점이 있다는 것을 함께 적는다 |
| 3 | α(f_EN, g_R) 색 지도 = Eq. 7 · f_EN 0–0.3 · g_R 0–8 · α 0–25 · 판독값이 Eq. 7 재계산과 ±2 안 | 우리 계는 절연체 → α = 0 이라 쓸 일 없음 · 순금속 α (35–69) 가 그림 범위 밖이라는 점이 Eq. 7 ↔ Eq. 5 불일치의 증거 |
| 4 | 🅱 예측 대 🅰 실측 전체 (0–160) · 금속 실측 범위 = 가로 점선 · Fe · Ni · Co · Ti 표지 · 'Co' 점 = Table 2 V 행 · Fe/Ni 표지 엇갈림 · 예측 ≈26 점은 짝 없음 [판독] | 금속 쪽 검증 그림이지만 표지 오류 때문에 그림 자체는 인용하지 않는다 · 숫자는 Table 2 에서 가져온다 |
| 5 | 🅳 Hv_pre (Chen 모형) 대 🅱 K_pre · 표지 11 · Diamond · c-BN · WC 오른쪽 위 · AlN 점 (≈16, ≈2.56) 이 Table 1 (16.3, 2.28) 과 어긋남 [판독] | 두 축 모두 모형값 (실측 아님) · 우리 쪽 쓸 일 낮음 |
| Table 1 | 공유 · 이온 결정 34 (실측 28 + 예측 전용 6) · G · B · V0 · B/G · 🅰 K_exp · 🅱 K_pre · 🅳 Hv | Eq. 3 재계산으로 33/34 행이 ±0.01 안 · ZnO2 행 불일치 · 황화물 ZnS · CdS 행이 우리 계와 가장 가까운 화학 |
| Table 2 | 금속 · 청동 · 금속간 18 · α · g(E_F)_R · Allen χ | Eq. 4–7 재계산으로 ±0.2 안 재현 · β-Sn B/G 불일치 · Ag 행 (포메이션 ⑦) |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **검증이 in-sample 이다.** k · 43 · 1/4 · β · γ 다섯 상수를 모두 Table 1 · 2 로 맞추고 같은 표로 '정확하다' 고 판정했다. 세라믹 쪽은 맞춘 상수가 k 하나 (앞 계수 1) 라 과적합 걱정은 작지만, 금속간 화합물은 6 점에 2 상수다. 전이 가능성 (새 화학) 은 시험하지 않았다. 우리 계 (Li 황화물) 가 바로 그 '새 화학' 이다.
2. **RMSE 0.4 (절대값) 가 낮은 K 의 상대 오차를 감춘다.** 무른 끝은 K 자체가 0.2–1 이라 0.4 는 K 와 같은 크기다. 비로 보면 GaAs ×2.30 · Y2O3 ×2.04 · InP ×1.62–2.05 · NaCl ×1.45–1.88 이다 [카드 산술]. 높은 K 쪽은 낮게 나와 (WC ×0.72) 동적 범위가 압축된다.
3. **가장 크게 빗나간 WC 가 `Fig. 2` 에 없다** (축 0–7 · WC 실측 7.5). r 0.97 에 WC 가 들어갔는지 [미확인].
4. **α 를 켜는 경계가 정의되어 있지 않다.** 페르미 준위에 상태가 있는 화합물 (TiN · TiC · WC · 붕화물 · Fe3C — 금속성 전도체라는 것은 일반 지식이고, 원문은 이들의 g(E_F) 를 싣지 않음) 이 모두 Eq. 3 (α = 0) 으로 들어갔다. 청동은 Eq. 5, 금속간 화합물은 Eq. 7 로 들어갔다. 어떤 계에 어느 식을 쓰는지 규칙이 없다.
5. **Eq. 7 은 자기모순이다.** 순금속 극한 (χ_A = χ_B) 에서 f_EN = β = 0.3 이 되어 Eq. 5 의 0.3 배가 된다 (§14 ③). 또 Eq. 6 은 2 원 A_mB_n 만 정의한다 (3 원 이상은 정의 없음).
6. **물리 근거는 휴리스틱이다.** 'B/G 양의 상관' 은 Pugh 의 연성 기준에서 말로만 끌어냈고 (B/G 대 K 그림 없음), '금속 결합은 다시 생긴다' 는 인과 주장에 근거 자료가 없다. 미시 유도 (전위 · 소성 영역 · 균열 끝 차폐) 는 없다.
7. **실측 자료가 섞여 있다.** 같은 물질의 값이 ×2 이상 흩어지고 (TiN 3.4–5.0 · ZnSe 0.32–1 · CdSe 0.33–1.2), 시험법 · 시편 형태가 적혀 있지 않다. 금속은 범위가 ×2.6 까지 넓어 '범위 안' 판정이 약하다 (Ag 40–105).
8. **DFT 설정이 빠져 있다.** k-mesh · ecut · 변형 · relaxed-ion · g(E_F) 수렴 — 재현에 필요한 것이 원문에 없다. g(E_F) 는 smearing 에 민감한데 언급이 없다.
9. **표 · 그림 불일치가 여럿이다** (§14 ①–⑧). 특히 `Fig. 4` 의 'Co' (표에 없음) 와 Fe/Ni 표지는 그림을 만든 자료가 표와 다른 판본일 가능성을 시사한다 (추정).
10. **온도 · 미세조직 · 결함이 없다.** 상온 실측과 0 K 입력을 같은 줄로 맞춘다. 입경 · 기공 · 입계 · 잔류응력 · 환경 (수분) 은 모형 밖이다.
11. **수사적 과장**: 'Stone Age to Bronze Age to Iron Age … played a key role in the evolution of society' 는 표에서 나오지 않는 주장이다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

- **논문**: C_ij → VRH 다결정 G · B · 원자당 V0 · 페르미 준위 DOS (스핀 합 · 부피당 → 0.025 로 정규화) · Allen 전기음성도 (Ref. 36 표값) · 회귀 (방법 [미확인]) · 상관 계수 · RMSE · 산점도. 도구 (pymatgen · VASPKIT · 그림 소프트웨어) 는 원문에 없다 [미확인].
- **우리 (이 digest)**:
  - (a) Table 1 · 2 전 행 Eq. 3–7 재계산 (손 산술 · 자연로그로 V0^(1/6) 계산 · 반올림 0.01).
  - (b) 그림 5 장을 눈금 보간으로 판독 (화소 도구 없음 · 오차 표기).
  - (c) 그림 점 ↔ 표 행 대응 시도. 대응이 확실한 것만 [인쇄] 로 적고, 짝 없는 점은 [판독 · 불확실] 로 남겼다.
  - (d) 자유전자 기준값 0.025 확인 (≈0.023).
  - 메인 세션이 확대 대조할 곳: `Fig. 4` 의 Fe · Ni · 'Co' 와 예측 ≈26 점, `Fig. 2` 의 4.9 · 2.56 점, `Fig. 1` 의 WC 가로 위치.

---

## 12. 적용 인사이트 ★

- ① **🅱 한 줄을 공짜로 얻는다.** Eq. 3 = √(G·B)·V0^(1/6) 이므로 우리 탄성 결과 (G_VRH · B_VRH · V0) 만으로 '경험식 K_IC' 를 낼 수 있다. 부류 B 표지 · 검증 범위 밖 표지를 반드시 같이 단다.
- ② **오차 예산이 단순하다.** K ∝ G^½ · B^½ · V0^⅙ 이라서 범함수 · relaxed-ion 차이로 모듈러스가 10 % 흔들리면 K 는 5 % 흔들린다. comp1 ↔ modelc 차이가 이 안에 있으면 '조성 효과' 라고 쓰지 않는다.
- ③ **DFT 벽개 에너지는 Eq. 1 을 거쳐야만 K 꼴이 된다 (🅲).** 이 논문이 '실측은 K_g 보다 훨씬 낮다' 고 쓴 것 (숫자 근거 없음) 은 우리 W_ad · W_sep 를 실측 K_IC 옆에 두지 말아야 할 이유로 인용할 수 있다.
- ④ **황화물에 Pugh 를 쓰는 것은 경계한다.** Eq. 3 은 B/G 가 클수록 K 를 키운다. Li 부격자가 움직이는 무른 황화물의 높은 B/G 가 '연성 → 인성' 을 뜻한다는 근거는 이 논문에 없다. 검증 집합의 황화물 (ZnS · CdS) 은 Li 이 없는 II–VI 반도체다.

---

## 13. 인용 가능 문장 (원문 그대로 · 쪽 = 인쇄 065105-N)

- "Fracture toughness KIC measures the resistance of a material against crack propagation and is one of the most important mechanical properties of materials." (p.1) — [정의]
- "Apparently, KIC is not a function of just the scalar cohesive energy." (p.1) — [동기 · 관측]
- "the correlation between bonding properties and fracture toughness of materials is improved but still insufficient for actual applications." (p.1) — [선행 연구 평가]
- "In this work, we propose a simple and accurate model of fracture toughness for covalent and ionic crystals using mainly the elastic properties of materials." (p.2) — [핵심 주장]
- "Considering that the fracture toughness of metals is usually 1-2 orders higher than that of covalent and ionic crystals, we introduce an enhancement factor by combining the density of states at the Fermi level and electronegativity of the constituent atoms." (p.2) — [방법]
- "With that, we obtain a universal, simple, and physically transparent model, working across three orders of magnitude and applicable to covalent and ionic crystals, metals, and intermetallics." (p.2) — [범위 주장]
- "Kg is the so-called theoretical fracture toughness." (p.2) — [정의 · 🅲]
- "In practice, an experimentally measured fracture toughness KIC is considerably lower than Kg, making Eq. (1) not useful in practice." (p.2) — [저자 판단 · 🅲 ≠ 🅰 의 근거 · 숫자 없음]
- "However, the underlying physical correlation between fracture toughness and the elastic properties provides useful insight." (p.2) — [해석]
- "We can see that the correlation between KIC and G is not linear, but in general, KIC increases with G with the correlation coefficient between them of 0.90." (p.2) — [관측 · Fig. 1]
- "The lower the value of B/G is, the more brittle the material would be." (p.2) — [Pugh 인용]
- "Pugh also highlighted that the critical strain at fracture can be measured as ε ∝ (B/G)²." (p.2) — [Pugh 인용]
- "Therefore, we conclude that B/G is in positive correlation with fracture toughness KIC." (p.2) — [저자 해석 · 직접 검증 없음]
- "In order to have correct dimensionality of KIC (MPa·m^1/2), a length scale unit must be added. Here, we have added volume per atom V0 to the above relation, and by fitting to the data in Table I, we can get the value of k to be about 0.5." (p.2) — [방법]
- "By calculating the correlation coefficient between predicted and experimental values, we have found this value to be 0.97. Furthermore, the root mean square error (RMSE) is estimated to be about 0.4 MPa m^1/2." (p.3) — [관측 · Fig. 2 · in-sample]
- "The high correlation coefficient and small RMSE indicate the reliability and robustness of the proposed model of fracture toughness." (p.3) — [저자 판단 · 따로 떼어 둔 시험 자료 없음]
- "The fracture toughness of metals is usually 1-2 orders higher than that of ionic or covalent crystals, which is due to the lower crack sensitivity of metallic bonding compared with ionic and covalent bonds." (p.3) — [인과 주장 · 근거 자료 없음]
- "Metallic bonds can be easily broken and reformed, while ionic and covalent bonds are very hard to break, but once broken, they are very hard to reform." (p.3) — [저자 해석]
- "If we use Eq. (3) directly to calculate the fracture toughness of a metal, the resulting KIC is much lower than the experimental values." (p.3) — [관측 · 숫자는 원문에 없음 · §3d 에서 재계산]
- "The enhancement factor α shall distinguish between covalent and ionic crystals and metals and reflect the degree of metallicity." (p.3–4) — [설계 의도]
- "Importantly, we sum up the spin-up and spin-down electron DOS for magnetic materials to get the total DOS at the Fermi level." (p.4) — [방법 조건]
- "Here, we use free electron gas as the reference." (p.4) — [방법 조건 · 기준값 0.025 states eV⁻¹ Å⁻³]
- "Electronegativity is a promising factor for this purpose as it describes the tendency of an atom to attract electrons and thus forming localized states." (p.4) — [설계 근거 · 해석]
- "In the above expression, both the degree of ionicity (the squared difference of electronegativity) and the strength of bonding (product of electronegativities) are taken into consideration." (p.5) — [Eq. 6 해설]
- "The enhancement factor α along the electronegativity factor axis decreases much faster than along the g(EF)R axis." (p.5) — [Fig. 3 해석 · 식의 꼴에서 바로 나옴]
- "For instance, g(EF)R and elastic properties of TiAl are comparable with pure metals, but its fracture toughness is much lower than that of pure metals." (p.5) — [관측 · Table 2]
- "Experimental determination of fracture toughness can be affected by many factors." (p.5) — [원문이 인정한 유일한 한계 문장]
- "Taking into account the large spread of experimental values, our predicted results of KIC are in good agreement with experimental ones." (p.5) — [금속 검증 판단 · 통계 없음]
- "From Tables I and II, we can see that the improvement of fracture toughness played a key role in the evolution of society." (p.5) — [수사적 주장 · 인용하지 않는다]
- "We can see that diamond, c-BN, and WC possess the best combination of hardness and fracture toughness, which explains why they have played such an outstanding technological role." (p.6) — [Fig. 5 해석 · 두 축 모두 모형값]
- "The relative density of states at the Fermi level can measure the degree of metallicity, while the electronegativity factor takes into account the ionicity and strength of bonding." (p.6) — [결론 · 해석]
- "It is worth noting that all the parameters in the proposed fracture toughness model can be calculated directly and accurately by first-principles calculations and can be obtained from experiment, which makes the model applicable to a wide range of practical uses." (p.6) — [적용성 주장 · 전이 시험 없음]
- "The calculated bulk (B) and shear (G) moduli are determined with Reuss-Voigt-Hill approximation." (Table I · II 캡션 · p.3–4) — [방법 조건]
- "Cu-Sn (3% Sn) and Cu-Sn(9% Sn) bronze, which are constructed by replacing 1 and 3 Cu atoms with Sn atoms in a 2 × 2 × 2 supercell of Cu FCC lattice, respectively." (Table II 각주 b · p.4) — [방법 조건 · 유일한 초격자]

(원문 인용 34 개 · §13 앞부분 14 + 위 20)

### 13b. 우리 쪽에서 쓸 한 줄 초안 (영문 · 부류 표지 포함 · 랩 표기)
- "An empirical estimate of K_IC [class B] was obtained from the DFT elastic moduli via K_IC = V0^(1/6)·G·(B/G)^(1/2) (Niu et al., *J. Appl. Phys.* 125, 065105 (2019)); this relation was fitted in-sample to ceramics that contain no Li compounds, so we use it only as an order-of-magnitude estimate."
- "DFT cleavage/separation energies [class C] correspond to the theoretical toughness K_g of Eq. (1) in Niu et al. (2019), which the authors note is considerably higher than measured K_IC; we therefore do not tabulate them alongside experimental K_IC [class A]."
- "Within Eq. (3), K_IC scales as √(G·B)·V0^(1/6), so a 10 % uncertainty in the moduli propagates to ≈5 % in the estimate." — [카드 산술 · 원문에 없는 민감도]

---

## 14. 주의 / 한계 (인용 규율)

### 14a. 원문 내부 불일치 (확인한 산술 같이)

| 번호 | 어디 | 무엇이 안 맞나 | 확인한 산술 · 판정 |
|---|---|---|---|
| ① | Table 1 · ZnO2 행 (p.3) | 인쇄 B = 113.8 · G = 62.1 · B/G = 2.32 · K_pre = 1.39 | B ÷ G = 113.8 / 62.1 = **1.83** (인쇄 2.32 와 다름). Eq. 3 으로 풀면 B = 113.8 일 때 K = 1.471×10⁻⁵ × 62 100 × √1.833 = **1.24**, 인쇄된 B/G 2.32 일 때 K = 1.471×10⁻⁵ × 62 100 × √2.32 = **1.39** (= 인쇄 K_pre). 곧 B/G · K_pre 는 B ≈ 2.32 × 62.1 = **144** GPa 와 맞고, 인쇄 B 113.8 만 어긋난다. 어느 쪽이 맞는지는 [미확인]. 물질 표기 'ZnO2' 가 ZnO 를 뜻하는지도 원문에 설명이 없다 [미확인] |
| ② | Table 2 · β-Sn 행 (p.4) | 인쇄 B/G = 1.98 · G 21.1 · B 46.2 · K_pre 21.6 | B ÷ G = 46.2 / 21.1 = **2.19**. V0^(1/6) = (28.4×10⁻³⁰)^(1/6) = 1.747×10⁻⁵ m^1/2 · (1+α) = 39.6 → B/G 2.19 이면 K = 1.747×10⁻⁵ × 21 100 × 1.480 × 39.6 = **21.6** (= 인쇄), 1.98 이면 **20.5**. 인쇄 K_pre 는 B/G 2.19 와 맞고, B/G 열의 1.98 만 어긋난다 (B ≈ 41.8 에 해당) |
| ③ | Eq. 5 ↔ Eq. 7 (p.4–5) | Eq. 7 문장은 'α for pure metals and intermetallics' 이다. 그런데 순금속 극한 (χ_A = χ_B) 에서 f_EN = β/[1+0]^γ = **0.3** | Eq. 7 로 Ni 를 풀면 α = 43 × 6.48^0.25 × 0.3 = **20.6** 인데 Table 2 인쇄는 **68.6** (= Eq. 5 값). Table 2 순금속 · 청동 12 행은 모두 Eq. 5 (f_EN 없음) 로 재현된다 [카드 산술 · §3d]. 실제 규칙 = 순금속 · 고용체는 Eq. 5, 금속간 화합물은 Eq. 7 (원문에 이 규칙이 적혀 있지 않음) |
| ④ | `Fig. 4` 'Co' 표지 (p.5) | 그림에 'Co' 점이 있는데 Table 2 에는 Co 행이 없다 | 'Co' 점 ≈(110, 84) · 막대 ≈70–150 [판독] = **Table 2 V 행** (K_pre 84.0 · K_exp 70–150 · 중앙 110 [인쇄]). V 로 표지된 점은 그림에 따로 없다 → 'Co' 표지는 V 를 잘못 적은 것으로 보인다 (추정) |
| ⑤ | `Fig. 2` · `Fig. 5` ↔ Table 1 (p.3–6) | (가) `Fig. 2` 에 Table 1 에 없는 좌표 (≈4.28, ≈4.9) · (≈5.0, ≈4.9) [판독 ±0.05]. 가로값은 TiN 실측 4.28 · 5.0 과 같은데 TiN K_pre 는 3.32 [인쇄]. (나) `Fig. 2` (≈2.8, ≈2.56) · `Fig. 5` (≈16, ≈2.56) [판독] — Hv_pre 16.3 · K_exp 2.79 = AlN 인데 Table 1 AlN K_pre 는 **2.28** | (나) 는 두 그림이 같은 다른 값 ≈2.56 을 쓴다 (차이 2.56 − 2.28 = 0.28 · 판독 오차 ±0.05 보다 크다). TiO2 (2.8 · 2.30) 와 AlN (2.79 · 2.28) 은 표대로라면 `Fig. 2` 에서 거의 겹쳐야 하는데, 그림에는 ≈2.24 와 ≈2.56 두 점이 있다. (가) 는 `Fig. 5` 의 TiN 점 (22.5, 3.32) 이 표와 맞아 두 그림끼리도 어긋난다. 그림이 표와 다른 판본의 자료로 그려졌을 가능성 (추정) |
| ⑥ | `Fig. 1` WC (p.2) | K = 7.5 점 (= WC · Table 1 에서 7.5 는 WC 뿐) 이 G ≈280 [판독 ±10] 에 있다 | Table 1 WC G = **301.8** [인쇄] → 차 ≥ 12 GPa 로 판독 오차보다 크다. 그림의 G 가 표와 다른 계산값일 가능성 (추정) |
| ⑦ | 작은 숫자들 | (a) Table 2 α 반올림: Al3Sc 인쇄 α 3.8 인데 Eq. 7 재계산 3.93 이고 인쇄 K_pre 5.8 은 3.93 과 맞다 (3.8 이면 5.7). TiAl 인쇄 4.9 → 재계산 4.95 · K_pre 8.6 은 4.95 와 맞다 (4.9 면 8.5). Mg 35.3 ↔ 35.2 · Cu-Sn 3 % 42.3 ↔ 42.2. (b) Table 1 B/G 인쇄값이 B ÷ G 와 0.01–0.02 다른 행 9 개 (WC · TiC · ThO2 · BaTiO3 · ZnSe · NaCl · CrB4 · SiO2 · V) — 반올림 수준이라 K_pre 에는 영향 없음. (c) 자유전자 기준: Al V0 16.47 Å³ · 원자가 3 으로 g = 3n/(2E_F) ≈ **0.023** states eV⁻¹ Å⁻³ (E_F ≈ 11.7 eV) 인데 인쇄는 **0.025** (≈7 % · 과정 미기재 · 상수 43 에 흡수됨). (d) 'three orders of magnitude' (p.2) ↔ 표의 K_pre 범위 126.2 / 0.32 = **394 배 ≈ 2.6 자릿수**. 실측 범위로도 150 / 0.17 = 882 배 ≈ 2.9 자릿수. (e) `Fig. 1` 점 ≈34 [판독] ↔ Table 1 실측 낱개 46 [카드 산술] — 고른 기준 미기재 | 모두 [카드 산술] · (a)(b) 는 반올림 수준이라 결론에는 영향이 없다 |
| ⑧ | `Fig. 4` Fe · Ni 표지 · 남은 점 (p.5) | (가) 'Fe' 표지 점 ≈(125, 126) · 막대 ≈100–150 [판독] = Table 2 **Ni** 행 (126.2 · 100–150), 'Ni' 표지 점 ≈(135, 123) · 막대 ≈115–155 [판독] = **Fe** 행 (123.1 · 120–150 · 중앙 135). (나) 예측 ≈26 · 막대 ≈10–25 점은 Table 2 에 짝이 없다. (다) ≈(75, 42) 점의 막대 ≈40–110 은 Au (40–90) · Cu-Sn 9 % (40–80) 어느 쪽 실측 범위와도 맞지 않는다. (라) 캡션은 'all the materials listed in Tables I and II' 인데 Cu-Sn 3 % (57.1) · β-Sn (21.6 · 15–30) 은 판독으로 찾지 못했다 | 표지가 엇갈렸거나 그림 자료가 표와 다른 판본일 가능성 (추정). **금속 값은 그림이 아니라 Table 2 에서 인용한다** |

### 14b. 인용 규율
- **부류를 섞지 않는다.** 🅰 실측 K_IC (상온 · 문헌 소환) · 🅱 Eq. 3/4 추정 (PBE 0 K 입력) · 🅲 Eq. 1 K_g 또는 DFT · MLIP 벽개 · 분리 에너지 (2γ · W_sep · W_ad) · 🅳 경도는 다른 양이다. 같은 표의 같은 열 · 같은 줄에 두지 않는다. 이 논문의 Table 1 · 2 가 🅰 와 🅱 를 나란히 둔 것은 검증 비교라서 그렇다. 우리가 옮길 때는 열을 갈라 부류 표지를 단다.
- 🅱 값을 인용할 때는 '입력 = VASP-PBE-PAW · VRH · 0 K · 맞춤 = in-sample' 을 붙인다.
- 'accurate' · 'universal' 은 저자의 말이다. 우리 문장에서는 '세라믹 28 종 in-sample r 0.97 · RMSE ≈0.4 MPa·m^1/2' 처럼 숫자로 바꿔 쓴다.
- **Li 화합물 · 황화물 고체 전해질에 쓸 수 있다는 근거는 원문에 없다.** 쓰면 외삽이라고 적는다 (§0 Q4).
- 금속 쪽 숫자는 `Fig. 4` 가 아니라 Table 2 에서 가져온다 (§14a ④ · ⑧).
- 'K_IC ≪ K_g' 는 원문의 정성적 서술이다. 비율 · 숫자로 인용하지 않는다 (원문에 값 0 개).
- 우리 수치 (탄성 · γ · W · V0) 는 이 digest 에 싣지 않았다. 계산하면 그 결과는 db 쪽에 부류 표지를 달아 따로 둔다.

### 14c. 남은 [미확인]
- DFT 세부 (k-mesh · ecut · 변형 크기 · relaxed-ion · smearing · DFT+U · 자기 처리 (Ni)) — §8.
- 맞춤 방법 · 상관 계수 · RMSE 를 셀 때 범위값 · 복수값을 어떻게 처리했는지, WC 를 넣었는지.
- 실측 K_IC 의 시험법 · 시편 형태 · 미세조직 · 순금속 10 행 · Ti3Al · TiAl 의 출처.
- ZnO2 행의 정본 B (113.8 대 ≈144) · 'ZnO2' 표기의 뜻.
- 예측 전용 6 행 (WB3 · CrB4 · SiO2 · γ-B28 · B6O · Fe3C) 의 G · B 가 이 논문 자체 계산인지 문헌값인지 (일부는 0.0 으로 끝나는 둥근 값 — 출처 미기재).
- 후속 'A model of hardness and fracture toughness of solids · J. Appl. Phys. (September 2019)' (PDF 표지 p.1) 의 저자 · 내용과, 이 논문의 식 · 상수를 고쳤는지.

---

## 15. 기법 용어 미니사전

| 용어 | 뜻 (이 digest 에서) | 비고 |
|---|---|---|
| K_IC (Mode I 파괴 인성) | 하중이 균열면에 수직인 Mode I 에서 균열이 진행하기 시작하는 임계 응력 확대 계수 · MPa·m^1/2 | 원문 p.1–2 · 🅰 = 실측 · 🅱 = Eq. 3/4 |
| Mode I / II / III | 열림 · 미끄럼 (면내 전단) · 찢김 (면외 전단) 하중 형태 | 원문은 Mode I 을 정의하고, Rice (Ref. 16) 를 Mode II · III 로 인용 (p.2) |
| K_g (이론 파괴 인성) | Eq. 1 = 2√(γ_s·G/(1−ν)) · 새 표면 2γ_s 와 탄성 구동력의 균형 · 평면변형 Griffith 식과 같다 [카드 산술] | 🅲 · 원문 값 0 개 |
| γ_s (표면 에너지) | 단위 면적당 표면을 만드는 데 드는 에너지 · 벽개 에너지 = 2γ_s (이상 벽개) | **Eq. 6 의 지수 γ (= 8) 와 같은 글자이므로 섞지 않는다** |
| W_sep · W_ad | 계면 (또는 같은 물질) 을 두 면으로 떼는 데 드는 일 (분리 · 점착) · DFT · MLIP 로 계산 | 원문에 없음 · 🅲 부류 · 우리 W_ad 갈래 용어 |
| VRH (Voigt-Reuss-Hill) | 단결정 C_ij 로 만든 Voigt (상한) 와 Reuss (하한) 다결정 탄성률의 산술 평균 | Ref. 25 · 원문 G · B 의 정의 |
| Pugh 비 B/G | 부피 탄성률 / 전단 탄성률 · 크면 연성, 작으면 취성 쪽이라는 경험 기준 (Ref. 8) | 원문: 'The lower the value of B/G is, the more brittle' (p.2) |
| V0 | 원자당 부피 (Å³/atom · Eq. 3 에서는 m³) · Eq. 3 에서 길이 척도 V0^(1/3) 로 들어간다 | 원문 p.2 |
| g(E_F) · g(E_F)_R | 페르미 준위 상태 밀도 (부피당 · 스핀 합) · 자유전자 기체 기준 0.025 states eV⁻¹ Å⁻³ 로 나눈 상대값 | 원문 p.4 · 절연체는 0 → α = 0 |
| 자유전자 기체 (FEG) | 이온 퍼텐셜을 무시한 균일 전자 기체 · g(E_F) = 3n/(2E_F) | 일반 정의 · 원문은 Al 의 부피 · 원자가 전자로 기준을 만듦 |
| 증강 인자 α | Eq. 4 의 (1+α) · 금속성 정도 · 순금속은 Eq. 5, 금속간 화합물은 Eq. 7 | 무차원 (`Fig. 3` 캡션) |
| f_EN (전기음성도 인자) | Eq. 6 · 이온성 (Δχ²) 과 결합 세기 (χ_A·χ_B) · 이종쌍 비율 C¹_mC¹_n/C²_{m+n} · β 0.3 · γ 8 | 2 원 A_mB_n 만 정의 |
| Allen 전기음성도 χ | 원자가 껍질 전자의 평균 이온화 에너지로 정의한 전기음성도 척도 (Ref. 36) | 원문은 표값만 사용 (예: Al 1.613) |
| 상관 계수 r | 예측과 실측의 선형 상관 (원문 'correlation coefficient' · Pearson 여부 미기재) | 0.90 (Fig. 1) · 0.97 (Fig. 2) |
| RMSE | 예측 − 실측의 제곱 평균 제곱근 · 절대 오차라 낮은 K 의 상대 오차를 가린다 | ≈0.4 MPa·m^1/2 (세라믹) |
| in-sample 검증 | 맞춤에 쓴 자료로 정확도를 판정 · 일반화 성능을 보여 주지 않는다 | §10-1 |
| Chen 경도 모형 | G 와 B/G 로 다결정 Vickers 경도를 어림하는 경험식 (Ref. 9) · Table 1 Hv_pre 의 출처 | 식은 원문에 인쇄되지 않음 |
| ASTM 표준 | 미국 재료시험협회 표준 시험법 · Table 1 실측 K_IC 의 기준 (Ref. 20 경유) | 구체 시험법 번호는 원문에 없음 |
| unstable stacking energy | 전위가 생기려 할 때 넘어야 하는 일반화 적층 결함 에너지의 최대값 · Rice (Ref. 16) 의 Mode II · III 인성 | 원문 p.2 에 이름만 |

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- 이번 실행에서는 다른 digest 를 볼 수 없어 이 편을 인용한 litdb 카드 · 이 편이 인용한 litdb 카드를 확인하지 못했다. 메인 세션이 `10.1063/1.5066311` · `Niu` · `Oganov` · `fracture toughness model` 로 grep 한다.
- 걸리는 카드가 있으면 돌려줄 답:
  - (a) Eq. 3 의 정확한 꼴 = V0^(1/6)·G·(B/G)^(1/2) (V0 m³ · G · B MPa) 이고 앞 계수는 1 이다.
  - (b) 검증은 in-sample 이고 Li 화합물은 0 이다.
  - (c) 순금속은 Eq. 5 를 쓴다 (Eq. 7 문장 그대로 쓰면 0.3 배가 됨 · §14a ③).
  - (d) 표 · 그림 불일치 ①–⑧.
  - (e) 'K_IC ≪ K_g' 에는 숫자 근거가 없다.
- `pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament` 카드에 γ 와 K 를 잇는 서술이 있다면 → Eq. 1 은 🅲 (이론 K_g) 이고 이 논문은 γ_s 값을 하나도 주지 않는다는 점만 돌려준다 (그 카드의 내용은 이번에 보지 않았다).

---

## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳

| 트랙 (1저자) | 이 논문이 주는 것 (쪽 · 그림 · 표 · 식 번호) | 우리 쪽 위치 (파일 경로만) | 다음 / 사용자 결정 (권고 한 줄) |
|---|---|---|---|
| ① W_ad (DEM-DFT · 점착 · 사용자) | Eq. 1 K_g = 2√(γ_s·G/(1−ν)) (p.2) = 🅲 의 정의 · "experimentally measured fracture toughness KIC is considerably lower than Kg" (p.2) = 🅲 와 🅰 를 같은 줄에 두지 말아야 할 근거 · γ_s · K_g 값은 0 개 | `kb/projects/wad_*` · `db/properties/adhesion.json` | W_sep · W_ad 를 K 꼴로 바꿀 때는 Eq. 1 (🅲) 로만 하고, '🔨 취성 파괴 · 벽개 · 입계 분리' 절에서 🅰 · 🅱 와 열을 갈라 둔다 — 권고 |
| ② DEM (입자 파괴 · bonded-particle · 사용자) | Eq. 3 🅱 경험식 K_IC (p.2) · 무른 끝 행 (NaCl · ZnS · CdS · CdSe · Table 1) 의 예측/실측 비 ×0.43–2.30 [카드 산술] · 온도 · 미세조직 없음 | `litdb/INDEX_DEM.md` · `litdb/comparison_vs_ours_DEM.md` §I | 결합 파괴 기준을 K_IC 로 보정할 때 이 식의 값은 실측이 없을 때의 자릿수 초기값으로만 쓰고, 실측 (🅰) 이 있으면 그쪽을 쓴다 — 사용자 결정 |
| ③ 우리 DFT 기준선 (탄성 · 표면 에너지 · 사용자) | Eq. 3 = √(G·B)·V0^(1/6) (p.2) · VRH G · B 정의 (Table I 캡션) · Table 1 의 B · V0 · B/G 범위 · 민감도 ∂lnK = ½∂lnG + ½∂lnB + ⅙∂lnV0 [카드 산술] · Eq. 1 (γ 대조 쪽) | `db/properties/elastic.json` · `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` · `litdb/our_dft_baseline.md` | 같은 C_ij 세트의 G_VRH · B_VRH 로 comp1 · modelc 의 🅱 값과 B/G 를 낼지 사용자 결정 — 낸다면 '검증 범위 밖 · Niu 2019 Eq. 3' 표지를 달고, EOS B₀ 와 섞지 않는다 |
| ④ [혁주] LZO 코팅 NCA \| Li₆PS₅Cl 계면 (혁주 · 사용자 = 계산) | 계면 분리 · 코팅 균열은 원문에 없음 · 쓸 수 있는 것은 산화물 bulk 행 (Al2O3 · MgO · TiO2 · ThO2 · MgAl2O4 · Y2O3 · Table 1) 의 Eq. 3 정확도 (비 0.65–2.04) 뿐 · Li 산화물 0 | `kb/projects/hyeokju_lzo_interface_2026_11_16.md` | 계면 문제에는 이 논문을 쓰지 않는다. 코팅 bulk K 어림이 따로 필요할 때만 Eq. 3 🅱 를 쓴다 — 낮은 우선순위 |
| ⑤ 우주배터리 (극한 열환경 · 열 사이클 균열 · 사용자) | 실측은 상온, 입력은 정적 DFT · 온도 의존 · 열 피로 · 열팽창은 원문에 없음 | `kb/projects/space_battery_track_2026_11_29.md` | 열 사이클 균열 근거로는 쓰지 않는다 (상온 자릿수 어림만). 온도 의존 K 는 다른 원전을 찾는다 — 권고 |
| ⑥ CEI (Nd 계면 · 실험 쪽) | — (Nd · 계면 화학 · CEI 없음) | — | — |
| ⑦ Ag–C 인터레이어 과제 (균열) | Table 2 Ag 행 (p.4): G 29.6 · B 103.8 GPa · V0 17.67 Å³/atom · α 36.9 · 🅱 K_pre 34.1 · 🅰 K_exp 40–105 MPa·m^1/2 (예측이 범위 하한보다 15 % 낮음 [카드 산술]) · 탄소는 diamond 행뿐 (흑연 · 카본블랙 없음) · Ag–Li 합금 없음 | `litdb/papers/park2025_li_kinetics_agc_porous_interlayer_reservoir_free.md` | 층 균열은 다공 미세조직 · 합금화 부피 변화의 문제라 bulk K 경험식과 닿지 않는다 → 이 과제에는 인용하지 않는다 — 권고 |

<!-- 끝 보고
slug: niu2019_fracture_toughness_model_solids
크롭 7 장 (본 것 5 / 안 본 것 2): 본 것 = fig_1 · fig_2 · fig_3 · fig_4 · fig_5 (정량 그림 5 장 모두 패널별 판독) · 안 본 것 = tab_1 · tab_2 (PDF 글 층으로 읽고 쪽 그림 p.4 · p.5 로 대조).
핵심 값: Eq. 3 K_IC = V0^(1/6)·G·(B/G)^(1/2) (k ≈ 0.5 · 앞 계수 1) · 세라믹 in-sample r 0.97 · RMSE ≈0.4 MPa·m^1/2 (G 단독 r 0.90) · 금속 α = 43·g(E_F)_R^(1/4) (기준 0.025 states eV⁻¹ Å⁻³) · 금속간 화합물 × f_EN (β 0.3 · γ 8). Eq. 3 재계산으로 Table 1 33/34 행 · Table 2 18/18 행 재현.
원문 내부 불일치: ① ZnO2 행 B 113.8 ↔ B/G 2.32 · K_pre 1.39 (B ≈144 일 때만 맞음) · ② β-Sn B/G 1.98 ↔ 46.2/21.1 = 2.19 (K_pre 는 2.19 와 맞음) · ③ Eq. 7 순금속 극한에서 f_EN = 0.3 → Eq. 5 의 0.3 배 (표는 Eq. 5 사용) · ④ Fig. 4 'Co' 점 = Table 2 V 행 · ⑤ Fig. 2 · Fig. 5 의 AlN ≈2.56 ↔ Table 1 2.28 · Fig. 2 (≈4.28/5.0, ≈4.9) 표에 없음 · ⑥ Fig. 1 WC G ≈280 ↔ 301.8 · ⑦ α 반올림 (Al3Sc 3.8 ↔ 3.93 등) · 자유전자 기준 0.023 ↔ 0.025 · '세 자릿수' ↔ 2.6 자릿수 · ⑧ Fig. 4 Fe/Ni 표지 엇갈림 · 짝 없는 점.
남은 [미확인]: DFT 세부 (k-mesh · ecut · relaxed-ion · smearing · DFT+U) · 맞춤 · 통계 방법 (범위값 처리 · WC 포함 여부) · 순금속 실측 출처 · ZnO2 정본 B.
못 한 것: 화소 단위 그림 판독 (눈금 보간만) · talks 인입 대기열 grep · 다른 litdb 카드 (pustorino2025 등) 대조 · INDEX · comparison · git (메인 세션 몫) · 후속 2019 논문 확인.
INDEX 행 제안: | niu2019_fracture_toughness_model_solids | Niu · Niu · Oganov · J. Appl. Phys. 125, 065105 (2019) · K_IC 경험식 V0^(1/6)·√(G·B) (세라믹 in-sample r 0.97) + 금속 α (DOS · Allen χ) · 🅱 부류 정의 · Li 화합물 0 · 표/그림 불일치 8 | ✅ |
comparison_vs_ours 에 넣을 점: C 축 (기계) 에 '🔧 방법 원전' 블록으로 — 우리 G_VRH · B_VRH · V0 로 🅱 경험식 K_IC 를 낼 수 있으나 검증 집합에 Li 화합물이 없고 우리 B 가 집합 하한 근처 (외삽) · K ∝ √(G·B) 라 comp1 → modelc 의 B₀↓ · E_VRH↑ 반대 방향 때문에 순위는 계산 전 미정 · W_ad/W_sep (🅲) 와 실측 K_IC (🅰) 는 같은 줄 금지 (Eq. 1 · p.2 근거). 물성 4 축 표에는 넣지 않는다.
-->
