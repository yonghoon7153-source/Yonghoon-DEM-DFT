<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차) · 후보 표 N-181
     크게 본 그림: 본문 Fig. 1–8 전부 · SI Fig. S1–S17 전부 (원 해상도 300 dpi 크롭). fig_S11 은 옆 그림 캡션 꼬리가 들어와 다시 잘랐다.
     글 · 식 크롭 24 장 (txt_* 20 · eq_S01–S04) 전부 눈으로 열어 봄 — 문장 경계 밖 글자는 흰색으로 가렸고, 잘린 것 · 아래 쪽 꼬리글이 낀 것은 다시 잘랐다.
     쪽 표기: p. = 정식본 PDF 쪽 (인쇄 쪽 = PDF 쪽 + 18877) · SI p. = SI PDF 쪽 (꼬리글 "Page N / 30" 과 같다). -->

# Resolving conflicting interpretations of ionic conductivity in halogen-doped Li₇P₃S₁₁ solid electrolytes: atomistic insights from Li and polyhedral dynamics — Yoo *et al.* (*J. Mater. Chem. A* 2026)

> slug `yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics` · DOI `10.1039/d5ta10403c` · type `mixed (DFT + MLIP-MD)` · PDF `litdb/inbox/yoo2026_main.pdf` (정식본 13 쪽) + `litdb/inbox/yoo2026_SI.pdf` (SI 30 쪽) · digested 2026-12-18 · status ✅
> elements: Li, P, S, F, Cl, Br, I, Ge
> methods: DFT, MLIP, MD, convex hull, van Hove, Haven ratio
>
> 🎤 **관련 발표**: 해당 없음 — 대기열이 있는 발표 카드는 `talks/lee2026_skku_mlip_materials_design.md` 하나뿐이고 그 대기열에 이 논문은 없다.
>
> 🏷 인용 태그 **`[Yoo26LPSX]`** (⚠ `papers/yoo2026_porosity_gradient_dry_electrode.md` 는 성이 같은 **다른 논문** 이다 · Ge 는 SI Fig. S5 의 LGPS 비교와 PAW 원자가 목록에만 나온다)
>
> 📌 **경위**: 1저자 (사용자) 가 2026-12-18 듀엣 세션에 직접 올린 편 (후보 표 N-181 · 본문 · SI · 수락 원고 세 파일). 사용자 요청: *"dft, dem 잘 분류해서 써줭"* · *"6,7 정식본이니까 차이 보고 이걸로 해"* · *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘"*. 이 논문은 **DFT + 보편 MLIP-MD 벌크 이온 수송** 논문이라 **SE 축 (INDEX.md · comparison_vs_ours.md) 에만** 싣고 DEM 표에는 싣지 않는다.
> ⚠ **판**: 카드는 **정식본 (J. Mater. Chem. A 2026, 14, 18878–18890 · 2026-03-24 출판)** 으로 썼다. 같은 내용의 수락 원고 (35 쪽 · 본문 쪽 번호가 다름) 와 대조한 결과는 §14a. 숫자 · 그림 값은 둘이 같다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| 무엇을 풀려는 논문인가? | 할로젠 도핑 Li₇P₃S₁₁ (LPS) 의 실험 전도도 순서가 두 갈래다 — Zhou 계열 (Li₇.₃P₂.₉S₁₀.₇₅X₀.₃: **I > Br > Cl > F**) 과 Zhao 계열 (90Li₇P₃S₁₁–10LiX: **Cl · Br 높음**). 이 차이를 *"도펀트가 Li 빈자리를 동반하느냐 (X 도핑) · Li 를 더 얹느냐 (LiX 도핑)"* 로 가르려 한다 | [인쇄] p.1–2 서론 · `txt_p5_lix_model_zhou16_p2s7_preference` |
| 어느 자리에 무엇을 넣었나? | 42 원자 LPS (mp-641703 · P-1) 의 S 자리 11 개 중 하나를 X 로. X 도핑 = S → X + Li 하나 제거 (Li₆.₅P₃S₁₀.₅X₀.₅) · LiX 도핑 = S → X + Li 하나 추가 (Li₇.₅P₃S₁₀.₅X₀.₅). 가장 안정한 자리는 **P₂S₇ 모서리 (edge)** | [인쇄] p.2–3 · SI p.24–25 · `txt_si_p25_26_x_lix_construction_voronoi` |
| 무엇으로 움직였나? | **M3GNet 보편 퍼텐셜 (미세조정 언급 없음)** · [6×3×2] 초셀 1,476 원자 · Berendsen NVT · 300–400 K (25 K 간격) · 1 fs · **20 ps** (X 도핑만 60 ps 대조) | [인쇄] SI p.26 · `txt_si_p26_mlmd_m3gnet_6x3x2_20ps_60ps` |
| 헤드라인 주장은? | ① X 도핑 (빈자리 동반) 이 LiX 도핑보다 Li D 가 높다 (최대 Cl 2.96 × 10⁻⁵ 대 LiX 2.35 × 10⁻⁵ cm²/s). ② 도펀트가 빈자리로 옮겨 다니며 P₂S₆X 다면체를 PS₃ · P₃S₁₀ 로 바꾸고 그 비율이 D 를 결정한다. ③ LiX 는 hop 수는 많지만 제자리 흔들림 (rattling) 이라 D 가 낮다 | [인쇄] p.5 · p.6–7 · p.9–10 · §5a |
| 그대로 믿을 수 있나? | **아니다.** 결론의 LiX 순서 (F < Cl < Br < I) 가 자기 그림 (LiBr ≥ LiI) 과 어긋나고, 그림 속 장벽 라벨은 eV 로 읽으면 기울기의 ≈ 11 배, Nernst–Einstein σ 는 실험의 ≈ 10³ 배다. X · LiX 를 한 축에 놓는 근거인 "Haven 비가 비슷하다" 는 가정은 SI Fig. S13 과 맞지 않는다 | §10 |
| 우리에게 쓸 것은? | 값이 아니라 **방법 경고** (보편 MLIP 절대 수송값 · 단위 없는 장벽 라벨 · 전하 균형 안 맞는 셀 · Haven 정의 뒤집힘) 와 **후처리 꼴** (다면체 변환 비율 · P–X 끊김 컷오프 · hop 세는 규칙) | §8 · §11 |

이하 `[인쇄]` 는 원문 (본문 · SI · 그림 안 숫자 라벨 포함) 에 적힌 값, `[판독]` 은 크롭 눈금 보간 (허용 오차는 §5b), `[판독, 그림 안 인쇄 라벨]` 은 그림 안에 숫자로 찍힌 값, `[카드 산술]` 은 출발값과 식을 밝힌 재계산이다. `[미확인]` 은 **받은 자료 (정식본 · SI · 수락 원고) 에서** 확인할 수 없다는 뜻이다.

---

## 1. 한 줄 요약

LPS 의 S 자리 하나를 할로젠 (F · Cl · Br · I) 으로 바꾸고 **Li 하나를 빼거나 (X 도핑) 더한 (LiX 도핑)** 두 모델을 **M3GNet 보편 MLIP 로 1,476 원자 · 300–400 K · 20 ps** 돌려서, *"실험 전도도 순서가 갈리는 것은 도펀트가 빈자리를 따라 움직이며 P₂S₆X 를 PS₃ · P₃S₁₀ 로 바꾸는 정도가 다르기 때문"* 이라고 주장하는 편이다 (+ DFT 상대 에너지 · 볼록 껍질 · Madelung 자리 선호).

**그러나 본문 · 그림 · SI 를 맞대면 핵심 숫자 몇 개가 흔들린다.**
- 결론 (p.11) 의 *"LiX: F < Cl < Br < I"* 는 그들 자신의 Fig. 4b · SI Fig. S14b 에서 **LiBr ≥ LiI** 로 깨진다. 본문 p.5 의 *"최대 2.35 × 10⁻⁵ (LiI)"* 도 ln 으로 바꾸면 −10.66 = **LiBr 점** 이다 — [카드 산술] · §10-1.
- 그림 속 장벽 라벨 (Base 1.06 · Cl 0.51 …) 은 eV 라면 **기울기에서 다시 낸 Ea (≈ 0.09–0.10 eV) 의 ≈ 11 배** 다. 라벨은 ln D 대 1000/T 기울기 (kK) 로 보인다 — [카드 산술] · §10-2.
- Cl 도핑 변환 비율이 본문 **36.79 %** · Fig. 5b **36.39 %** 로 다르고, 36.79 는 **LiCl 값과 똑같다** (복사 오류로 보임) — §10-3.
- D 를 Nernst–Einstein 으로 바꾸면 300 K σ ≈ **3 S/cm**, 실험 (≈ 1–3 mS/cm) 의 ≈ 10³ 배 — [카드 산술] · §10-4. 절대 수송값은 쓸 수 없다.
- X · LiX 를 한 기준으로 놓는 근거 *"Haven 비가 둘 다 비슷하다"* 는 SI Fig. S13 의 C(t) (X ≈ 2.3–3.0 · LiX ≈ 0.6–0.9 [판독]) 와 맞지 않는다. Haven 비 정의도 표준과 거꾸로다 — §10-5.
- LiX 모델 셀 Li₇.₅P₃S₁₀.₅X₀.₅ 는 전하가 화학식당 +1 남는다 [카드 산술] (실험 조성 Li₇.₃P₂.₉S₁₀.₇₅X₀.₃ 는 맞는다) — §10-6.

---

## 고른 의도 대조

이 편은 S8 표 · 읽기 목록에서 고른 편이 아니라 사용자가 직접 올린 편이다. 의도 문장은 사용자 요청 셋이다.

| 의도 문장 (사용자 12-18) | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| *"dft, dem 잘 분류해서 써줭"* — DFT 쪽인지 DEM 쪽인지 나눠 적기 | **채움** | DFT (VASP PAW PBEsol · 550 eV · SI p.24) + MLIP-MD (M3GNet · 1,476 원자 · 300–400 K · 20 ps · SI p.26) 뿐. **DEM · 입자 · 압축 · 기계 물성 내용 없음** (기공률 · 탄성 · 압력 0 건 · "sintering" 은 볼록 껍질 문턱 문장 한 곳). ⇒ SE 축 (INDEX.md · comparison_vs_ours.md 축 A) 에만 싣고 DEM 표 · `comparison_vs_ours_DEM.md` 에는 싣지 않았다 |
| *"6,7 정식본이니까 차이 보고 이걸로 해"* — 정식본으로 쓰고 수락 원고와 차이 적기 | **채움** | 숫자 · 그림 값은 같다. 문장 몇 곳 (모델 구성 설명 · 0.2 eV 문턱에서 /atom 빠짐 · Keywords/ToC ↔ Data availability) 과 Fig. 7 배치만 다르다 — §14a |
| *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘"* | **채움 — 빠진 것 없음** | 본문이 가리키는 SI Fig. S1–S17 · Additional Notes · Methods 가 SI 30 쪽에 다 있다. 다만 S5 (LGPS) 캡션이 "LPS" 라 적었고, S16 캡션 · 본문 SI 목록은 "AIMD" 인데 SI Methods 는 ML-MD 라 적었다 — §14 |
| (암묵) 이온 수송 축에 쓸 값 | **일부** | D · 장벽 라벨 · 변환 비율 · hop 수가 본문 · 그림에 있다. 절대값은 검증 밖 (§10-4) 이고 단일 궤적 · 오차막대 없음이라 같은 계산 안 상대 순서로만, 그것도 몇 % 차이는 가리지 못한다 (§10-14) |

2 차 인용 대조: 이 논문을 인용하는 기존 카드는 없다 (`grep -rl "d5ta10403c\|Yoo26LPSX" papers/` = 이 카드뿐).

---

## 2. 메타 · 동기 · 자료 범위

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Seung-Won Yoo, David O. Scanlon, Hee Jung Park\*, Yong-Seok Choi\* (\* 교신) | *J. Mater. Chem. A* **14**, 18878–18890 (2026) · 접수 2025-12-22 · 수락 · 출판 2026-03-24 | 10.1039/d5ta10403c | Li₇P₃S₁₁ (P-1 · 42 원자) · X 도핑 Li₆.₅P₃S₁₀.₅X₀.₅ · LiX 도핑 Li₇.₅P₃S₁₀.₅X₀.₅ (X = F, Cl, Br, I) · SI Fig. S5 에 할로젠 도핑 LGPS | DFT + MLIP-MD (계산만, 실험 없음 · 실험값은 문헌) |

- 소속 (p.1): 단국대 신소재공학과 (Yoo · Park · Choi) · 단국대 수소연구센터 (Park) · University of Birmingham 화학과 (Scanlon). 지원: NRF RS-2023-00236572 · RS-2026-25479694 · 단국대 2025 연구비.
- **같은 그룹 선행**: 본문 ref 43 = `papers/ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd.md` (같은 교신저자 · 같은 M3GNet · 같은 20 ps · 같은 hop 세는 틀). 0.2 eV 합성 문턱을 이 자기 선행 논문으로 댄다 (§10-21).
- 그림: 본문 Fig. 1–8 (표 없음) · SI Fig. S1–S17 · SI Additional Notes (p.22–24) · SI Methods (p.24–28). **본문에는 Methods 절이 없고** (*"see Methods"* 로 SI 를 가리킴) Data availability 는 *"supplementary information 에 포함"* 이라 적었다 — 궤적 · 입력 파일은 SI 에 없다.
- SI 제목은 본문과 다르다 (*"Resolving the conductivity puzzle …"*) — 같은 논문의 SI 임은 그림 번호 · 내용으로 확인.
- **동기 (p.1–2 서론)**: LPS 는 최대 17 mS/cm 로 LGPS (12) 보다 높고, Si/Cl 공도핑 LGPS 25 mS/cm (ref 8) 처럼 원소 도핑으로 더 올릴 수 있다는 기대. 그러나 할로젠 도핑 LPS 의 실험 순서가 Zhou (ref 16 · I 최고) 와 Zhao (ref 13 · Cl · Br 최고) 로 갈리고, 합성 조건 · 부차상 때문에 실험만으로는 원인을 못 가른다 → 이상적 결정 LPS 를 계산으로 본다. Fig. 1 은 문헌 실험값 (ref 6–32) 의 치환 전후 전도도 비교 막대다.

---

## 3. 핵심 물성 (수치)

모든 값은 원문 값이다. **절대 수송값은 실험과 10³ 배 어긋나므로** (§10-4) 같은 계산 안 상대 비교로만 읽는다. 단일 궤적 · 오차막대 없음.

### 3-1. 자리 선호 · 볼록 껍질 (DFT · p.3–5 · Fig. 2 · SI Fig. S10 · S17) [인쇄]

| 물성 | 값 | 조건 · 위치 |
|---|---|---|
| 치환 후보 자리 | S 자리 11 개 (P₂S₇ 모서리 · P₂S₇ 가운데 다리 S · PS₄ 꼭짓점) · Li 자리 7 개 | SI p.24 · SI Fig. S1 |
| 상대 DFT 에너지 | P₂S₇ 모서리 치환이 가장 낮다 (본문). 그림 축은 "eV/atom" 0–6 — F ≈ 0.5–1.4 · Cl ≈ 3.0–3.7 · Br ≈ 3.6–4.3 · I ≈ 4.2–5.0 [판독] | Fig. 2b · 2c · 축 단위가 원자당이면 비현실적 (§10-9) |
| E_hull (P₂S₆X 모델 · eV/atom) | 순수 LPS **0.002** · F **0.021** · Cl **0.005** · Br **0.017** · I **0.002** | p.5 · SI Fig. S10 · `txt_p5_hull_values_0p2_threshold_ref43` |
| 합성 문턱 | *"0.2 eV 보다 훨씬 아래"* (단위 /atom 빠짐 · 수락 원고는 "~0.2 eV/atom") · ref 43 (자기 선행 Ko 2025) | p.5 · §10-21 · §14a |
| Madelung 자리 선호 (SI Fig. S17) | (a) 자리 평균 Madelung 전위 PS₄ 꼭짓점 ≈ 22.5 · P₂S₇ 모서리 ≈ 22.7 · P₂S₇ 가운데 ≈ 21.5 [판독] · (b) 치환 벌점 가운데 자리가 가장 큼 (F 0.88 · Cl 0.67 · Br 0.74 · I 0.81 eV [판독, 그림 안 인쇄 라벨]) · PS₄ 꼭짓점 0.03–0.75 | 본문은 *"모서리가 가장 낮다"* — 그림 (a) 평균과 순서가 다름 (§10-16) |

### 3-2. Li 확산 (MLIP-MD · p.3–5 · Fig. 3 · Fig. 4 · SI Fig. S14 · S16)

**X 도핑 (Li₆.₅P₃S₁₀.₅X₀.₅)**

| 자리 | 장벽 라벨 (그림 안 · 단위 없음) Base / F / Cl / Br / I | 300 K D (10⁻⁵ cm²/s) | 위치 |
|---|---|---|---|
| PS₄ 꼭짓점 (PS₃X) | 1.06 / 0.92 / 0.73 / 0.92 / 0.94 [판독, 그림 안 인쇄 라벨] | 가장 낮은 것 I **2.02** [인쇄] | Fig. 3a · 3c · `txt_p4_ps3x_p2s6x_lowest_D` |
| P₂S₇ 모서리 (P₂S₆X · 본 모델) | 1.06 / 0.76 / **0.51** / **0.51** / 0.59 [판독, 그림 안 인쇄 라벨] | 가장 낮은 것 F **2.12** · 가장 높은 것 Cl **2.96** [인쇄] | Fig. 3b · 3d · p.4–5 · `txt_p5_max_D_cl_2p96_lii_2p35` |

- 300 K ln D (SI Fig. S14a 가로 좌표 · [판독, ±0.01]): 순수 −10.83 · F −10.76 · I −10.58 · Br −10.48 · Cl −10.43 → **Cl > Br > I > F > 순수**. 본문 2.96 (= e^−10.43) · 2.12 (= e^−10.76) 와 맞는다 [카드 산술].
- 60 ps 대조 (SI Fig. S16b): 라벨 순수 1.02 · F 0.68 · Cl 0.52 · Br 0.52 · I 0.69 [판독, 그림 안 인쇄 라벨] · 300 K ln D Cl −10.42 > Br −10.48 > I −10.69 ≈ F −10.72 > 순수 −10.81 [판독]. 20 ps 와 순서가 대체로 같다 (I · F 는 거의 겹침). **SI Fig. S16a 는 본문 Fig. 3b 와 같은 그림** 이다.

**LiX 도핑 (Li₇.₅P₃S₁₀.₅X₀.₅)**

| 자리 | 장벽 라벨 Base / LiF / LiCl / LiBr / LiI | 300 K D | 위치 |
|---|---|---|---|
| PS₄ 꼭짓점 | 1.06 / 0.93 / 0.89 / 0.91 / 0.87 [판독, 그림 안 인쇄 라벨] | — | Fig. 4a · 4c |
| P₂S₇ 모서리 | 1.06 / **0.84 / 0.83 / 0.81 / 0.80** [판독, 그림 안 인쇄 라벨] | 최대 **2.35 × 10⁻⁵ "(LiI)"** [인쇄] — ln = −10.66 = LiBr 점 [카드 산술] | Fig. 4b · 4d · p.5 |

- 300 K ln D (SI Fig. S14b · [판독, ±0.01]): 순수 −10.83 · LiF −10.775 · LiCl −10.738 · LiI −10.697 · **LiBr −10.65** → **LiBr > LiI > LiCl > LiF**. 본문 p.5 *"LiI · LiBr 가 높다"* 는 둘을 묶어 맞지만, 결론 p.11 의 *"F < Cl < Br < I"* 와 *"최대 LiI"* 는 그림과 다르다 (§10-1).
- 장벽 라벨 순서 (F > Cl > Br > I) 는 본문 *"장벽이 F, Cl, Br, I 순으로 낮아진다"* 와 같다 (라벨 차이 0.01–0.02 · 단일 궤적이라 가릴 수 없음).
- **실험 대조 (Fig. 3c · 3d · 4c · 4d · 왼 축 = 실험 log σ (mS/cm) · 오른 축 = 계산 ln D (cm²/s) · [판독, ±0.03])**: X 계열 (90Li₇P₃S₁₁–10LiX · refs 11–13) log σ — 순수 0.12 (ref 11) / −0.70 · F −0.50 / −0.57 · Cl 0.44 · Br 0.37 · I −0.20. LiX 계열 (Li₇.₃P₂.₉S₁₀.₇₅X₀.₃ · refs 11 · 12 · 16) — LiF 0.23 · LiCl 0.31 · LiBr 0.40 · LiI 0.45. 순수는 두 문헌 값 (ref 11 0.12 · refs 12–13 −0.70) 이 겹쳐 그려져 있다. 오른 축 (ln D) 범위를 실험 막대에 맞춰 잡은 이중 축 그림이라 "추세 일치" 는 축 선택에 기댄다 (§10-8).

### 3-3. 다면체 변환 비율 (마지막 5 ps 평균 · p.6–7 · Fig. 5 · Fig. 6) [인쇄]

| 계 | PS₃ + P₃S₁₀ 비율 (%/ps) | 비고 |
|---|---|---|
| F | 24.54 | |
| Cl | **36.79** (본문) · **36.39** (Fig. 5b 그림 안 라벨) | Fig. 7e 점 ≈ 36.4 [판독] — 그림 쪽 값. 36.79 = LiCl 값 (§10-3) |
| Br | 28.86 | Fig. 7e ≈ 28.8 [판독] |
| I | 21.72 | |
| LiF | 39.12 | 본문: 가장 높지만 전도도는 낮은 "예외" (F⁻–Li⁺ 강한 결합) |
| LiCl | 36.79 | |
| LiBr | 38.57 | |
| LiI | 40.26 | |

- PS₄ 사면체 비율은 모든 계에서 약 50 % 로 거의 그대로다 (Fig. 5 · 6 · [판독]) — 바뀌는 것은 P₂S₇ 쪽.
- `txt_p6_ps3_p3s10_fraction_cl_36p79` · `txt_p7_lix_fractions_lif_exception`.

### 3-4. 할로젠 자체 확산 · hop 수 (p.7–10 · Fig. 7 · Fig. 8)

- **할로젠 D 순서** (Fig. 7a · 본문): X 도핑 **Cl > Br > I > F** · LiX 도핑은 Fig. 7b 에서 넷이 좁은 구간에 몰린다.
- **Fig. 7e 점** (ln D_X, 변환 비율 %) [판독, ±0.02 · ±0.3 %]: LiF (−12.48, 39.1) · LiI (−12.26, 40.3) · LiBr (−12.32, 38.6) · LiCl (−12.34, 36.8) · Cl (−11.75, 36.4) · Br (−11.89, 28.8) · F (−12.30, 24.6) · I (−12.20, 21.7). 색 축 (실험 log σ) −0.52 … 0.40. Fig. 7b 의 LiCl 300 K 점은 ≈ −12.40 [판독] 으로 7e 의 −12.34 와 조금 다르다.
- **Li hop 수 (Fig. 8 · 300 K · 20 ps · 그림 안 숫자)** [판독, 그림 안 인쇄 라벨]: 

| 계 | 전체 | 단일 / 2 중 / 3 중 |
|---|---|---|
| F | 668 | 409 / 200 / 59 |
| Cl | 711 | 464 / 206 / 41 |
| Br | 682 | 429 / 225 / 28 |
| I | 682 | 446 / 207 / 29 |
| LiF | 716 | 343 / 259 / 114 |
| LiCl | 771 | 381 / 312 / 78 |
| LiBr | 772 | 405 / 280 / 87 |
| LiI | 778 | 404 / 298 / 76 |

- 본문 (p.9 · `txt_p9_hop_definition_counts_711_682`): *"Cl · Br 가 711 · 682 로 가장 많다"* — **I 도 682** 다 (§10-18). LiX 가 hop 수는 더 많은데 D 는 낮다 → *"rattling (제자리 왕복)"* 해석 (p.10 · `txt_p10_rattling_lix_more_hops_lower_D`). 범례 철자 "Tripple".

### 3-5. 검증 · 상관 (SI)

| 물성 | 값 | 위치 |
|---|---|---|
| 정적 기하 (SI Fig. S11) | (a) 클러스터 부피 R² **0.993** · RMSE 0.210 Å³ · (b) 결합 길이 R² **0.928** · RMSE 0.021 Å [판독, 그림 안 인쇄 라벨] | (b) 축 라벨은 "P-S bond length" 2.03–2.30 Å · 캡션은 "P–X" (§10-17) |
| 계산 D ↔ 실험 σ (SI Fig. S14) | (a) X 계열 R² **0.983** · RMSE 0.061 · (b) LiX 계열 R² **0.648** · RMSE 0.272 [판독, 그림 안 인쇄 라벨] · 캡션이 "계통적 과대평가" 를 인정 | 본문은 (b) 의 낮은 R² 를 말하지 않는다 |
| 집단 운동 C(t) (SI Fig. S13 · 5–10 ps 평탄부) | F 2.51 · Cl 2.33 · Br 3.03 · I 2.46 · LiF 0.89 · LiCl 0.61 · LiBr 0.73 · LiI 0.81 [판독, ±0.05] | X 와 LiX 가 약 3 배 다름 (§10-5) |
| P–X RDF 첫 봉우리 (SI Fig. S6) | F ≈ 1.65 · Cl ≈ 2.05 · Br ≈ 2.25 · I ≈ 2.45 Å [판독] · 끊김 컷오프 3.0 Å | 본문 서술 *"첫 봉우리 2 Å 근처"* (SI p.28) |
| 할로젠 도핑 LGPS (SI Fig. S5) | van Hove 비교만 (GeS₄ 자리) · 수치 없음 | 본문 논의 거의 없음 (§10-20) |

---

## 4. DFT/계산 방법 ★

- **DFT (SI p.24 · `txt_si_p25_26_x_lix_construction_voronoi` 앞 쪽)**: VASP · PAW · **PBEsol** · 원자가 Li (1s² 포함) · Ge 4s²4p² · P · S · F · Cl · Br · I · ecut **550 eV** · k 점은 0.001 eV/atom 수렴으로 정함 (격자 미기재) · 힘 0.01 eV/Å. 스핀 · vdW 보정 언급 없음.
- **구조**: Materials Project mp-641703 Li₇P₃S₁₁ (P-1 · 42 원자). S 자리 11 개 · Li 자리 7 개를 모두 따져 (본문 p.2–3) 가장 낮은 에너지 배치를 고름 (Fig. 2b · 2c). 자리 이름: S1 = P₂S₇ 모서리 선호 · S2 = PS₄ 꼭짓점 선호 (SI Fig. S1).
  - **X 도핑** Li₆.₅P₃S₁₀.₅X₀.₅: S 하나를 X 로 바꾸고 X 가까운 Li 하나를 뺀다 → 41 원자 · 전하 중성.
  - **LiX 도핑** Li₇.₅P₃S₁₀.₅X₀.₅: X 로 바꾸고 Li 하나를 틈새에 더한다 (본문) — 그런데 화학식은 X 도핑보다 Li 가 둘 많다 (43 원자). [카드 산술] 양이온 Li 7.5 + P 3 × 5 = **+22.5** · 음이온 S 10.5 × 2 + X 0.5 = **−21.5** → 화학식당 **+1** 남음. 전자 도핑된 셀이거나 캡션 화학식 오기다 [미확인] (§10-6).
  - **농도**: 모델 X 0.5/f.u. 대 실험 90Li₇P₃S₁₁–10LiX ≈ 0.11 X/f.u. — **약 4.5 배 진하다** [카드 산술]. 실험 90:10 조성은 Li 를 더하는 쪽 (P₃ 당 Li 7.11) 인데 저자는 이를 "빈자리 동반 (X 도핑)" 에 대응시킨다 — 대응 자체가 저자 해석이다 (§10-6).
- **MLIP-MD (SI p.26)**: **M3GNet 보편 퍼텐셜** (SI ref 13 · 미세조정 · 재학습 언급 없음 [미확인]) · [6×3×2] 초셀 (본문 *"~1000 원자"* · 실제 41 × 36 = **1,476** [카드 산술]) · 300 K NVT 3 ps 평형 + 격자 이완 → **300 / 325 / 350 / 375 / 400 K** Berendsen NVT · Verlet · **1 fs · 20 ps** · X 도핑만 60 ps 대조 (SI Fig. S16). 시드 · 반복 수 언급 없음 (단일 궤적으로 읽힌다). SI p.26 은 M3GNet 을 *"cation-substituted"* 계에 쓴다고 적었다 (선행 논문 문장 복사로 보임 · §10-19).
- **D**: MSD 기울기 (구간 · 원점 처리 미기재). 장벽은 5 점 아레니우스 (그림 안 라벨 · 단위 없음 · §10-2).
- **σ 환산 (SI Additional Notes · p.22–23 · `txt_si_p22_23_nernst_einstein_haven_assumption` · `eq_S01_nernst_einstein_sigma` · `eq_S02_haven_ratio_definition`)**: σ = nq²/(k_BT) · D · H_R 로 적고, **H_R = D_charge / D_self** 로 정의한다 (표준 Haven 비 H = D_self / D_σ 의 역수). 본문은 *"σ 가 D 에 선형 비례"* (p.4 · `txt_p4_nernst_einstein_linear_proportional`) 라며 H 가 X · LiX 에 비슷하다고 가정한다 (SI p.24 · `txt_si_p24_ct_similar_H_comparable`).
- **특이사항**: 본문에 Methods 절이 없다 — 모든 설정이 SI p.24–28 에만 있다.

### 4a. 후처리 정의 (SI p.24–28) [인쇄]

| 양 | 정의 | 크롭 |
|---|---|---|
| hop | **SI**: 1.0 ps 간격에서 Li 가 2.6 Å 넘게 움직이면 hop · 앞뒤로 4 Å 안에 있는 Li 둘 · 셋이 함께 hop 하면 2 중 · 3 중. **본문 p.9**: *"2.6 Å 거리 안에서 움직이면"* · 2 중 · 3 중은 *"같은 컷오프 안"* — 두 정의가 다르다 (§10-11) | `txt_si_p27_hop_rule_2p6_4A` · `txt_p9_hop_definition_counts_711_682` |
| van Hove | G_d(r, t) (i ≠ j · distinct) · GROMACS | `eq_S04_van_hove_Gd` |
| 집단 운동 C(t) | C(t) = ⟨\|Σ_i Δr_i(t)\|²⟩ / Σ_i ⟨\|Δr_i(t)\|²⟩ — 그들 H_R 과 같은 양 · C > 1 = 같은 방향 (양의 상관) | `eq_S03_correlation_function_Ct` · `txt_si_p17_S13_caption_ct_labels` |
| P–X 결합 끊김 | P–X 거리 3.0 Å 넘으면 끊김 (*"첫 봉우리 2 Å 근처 · 둘째 4 Å 근처"* 근거) | `txt_si_p28_px_cutoff_3A` |
| 다면체 변환 비율 | PS₄ · P₂S₇ · PS₃ · P₃S₁₀ 를 P–S/P–X 결합으로 세어 1 ps 마다 비율 · 마지막 5 ps 평균 | p.6 · Fig. 5–6 |
| 할로젠 D_X | 할로젠 MSD 로 낸 D · 아레니우스 (Fig. 7a · 7b) | p.7–8 |
| 배위수 지도 | X–Li · X–P 배위수 시간 지도 (SI Fig. S12) | SI p.15 |
| Madelung 전위 | 자리별 전위 · 치환 벌점 (SI Fig. S17) | SI p.21 |

---

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| `Fig. 1` | 문헌 실험값 (refs 6–32) 으로 본 황화물 SE 치환 전후 이온 전도도 막대 | 실험 문헌 지도 (값은 원 문헌에서) |
| `Fig. 2` | (a) LPS 단위 셀 + 치환 후보 세 자리 (안쪽 그림) · (b) P₂S₇ · (c) PS₄ 치환 상대 DFT 에너지 (축 "eV/atom") · (d) P₂S₇ · (e) PS₄ 치환 초셀. **본문은 초셀을 "Fig. 2c and d" 로 가리킨다 — 실제 (d) · (e)** (§10-22) | 자리 선호 그림 양식 · 축 단위 의심 (§10-9) |
| `Fig. 3` | X 도핑 아레니우스 (a) PS₄ 꼭짓점 · (b) P₂S₇ 모서리 · (c) · (d) 문헌 실험 log σ (왼 축 · mS/cm) 와 300 K 계산 ln D (오른 축) 막대 | 라벨 값 §3-2 · 라벨 단위 (§10-2) |
| `Fig. 4` | LiX 도핑 같은 꼴 (a–d) | LiBr ≥ LiI (§10-1) |
| `Fig. 5` | X 도핑 다면체 비율 시간 변화 (a) F · (b) Cl · (c) Br · (d) I · 마지막 5 ps 음영 · 평균 라벨 | Cl 36.39 대 본문 36.79 (§10-3) |
| `Fig. 6` | LiX 도핑 같은 꼴 | — |
| `Fig. 7` | (a) X · (b) LiX 할로젠 D_X 아레니우스 · (c) · (d) P₂S₆X 안 할로젠 궤적 · (e) 실험 σ 를 D_X × 변환 비율 위 등고선으로 | 8 점 · 두 실험 자료 섞은 등고선 (§10-12) |
| `Fig. 8` | 300 K 누적 hop 수 (a–h) · 단일/2 중/3 중 | hop 세는 규칙 양식 (§4a) |
| `Fig. S1` | 도핑 자리 · 자리 번호 | 자리 이름 정본 |
| `Fig. S2` | PSₓ 다면체를 지나는 Li 경로 (MD 그림) | 정성 |
| `Fig. S3` | Li₄X³⁺ 복합체 형성 | 정성 |
| `Fig. S4` | 할로젠 · LiX 도핑 LPS 의 Li van Hove | 정성 |
| `Fig. S5` | **할로젠 도핑 LGPS** 의 van Hove (캡션 본문은 "LPS solid electrolyte" 라 적음) | 비교 대상 · 본문 논의 거의 없음 (§10-20) |
| `Fig. S6` | P–X RDF (봉우리 §3-5) | 컷오프 3.0 Å 근거 |
| `Fig. S7` | 다른 계 (비정질 Li₃PS₄ · LATP) 의 협동 이동 — 문헌 그림 재수록 (장벽 라벨 0.21 · 0.13 · 0.35 · 0.22 eV [판독, 그림 안 인쇄 라벨]) | 이 논문 계산 아님 |
| `Fig. S8–S9` | F · Cl / Br · I 도핑 단면 전하 밀도 | 정성 (수치 없음) |
| `Fig. S10` | Li–P–S · Li–P–S–X 볼록 껍질 상도 | E_hull 출처 |
| `Fig. S11` | DFT ↔ M3GNet 부피 · 결합 길이 평행 그림 (R² §3-5) — 다시 자름 | 축 P–S 대 캡션 P–X (§10-17) |
| `Fig. S12` | X–Li · X–P 배위수 시간 지도 | 정성 |
| `Fig. S13` | C(t) (§3-5) — 캡션이 C > 1 을 "anticorrelated" 라 적음 | §10-5 |
| `Fig. S14` | 계산 ln D ↔ 실험 log σ 평행 그림 (a) X · (b) LiX | LiX R² 0.648 (§3-5) |
| `Fig. S15` | LPS P–S RDF (가로 축 라벨 없음 · 봉우리 2.0–2.2 Å [판독]) | — |
| `Fig. S16` | 20 ps · 60 ps 아레니우스 — 캡션 "AIMD" (SI Methods 는 ML-MD) | (a) = Fig. 3b |
| `Fig. S17` | Madelung 자리 선호 (§3-1) | 본문 서술과 순서 다름 (§10-16) |

**직접 크게 본 그림**: 본문 Fig. 1–8 · SI Fig. S1–S17 전부 원 해상도로 열었다.

**글 · 식 크롭 (근거 문단 · 24 장)**: `txt_p4_nernst_einstein_linear_proportional` · `txt_p4_ps3x_p2s6x_lowest_D` · `txt_p4_zhao42_vacancy_model_fig3cd` · `txt_p5_hull_values_0p2_threshold_ref43` · `txt_p5_lix_model_zhou16_p2s7_preference` · `txt_p5_max_D_cl_2p96_lii_2p35` · `txt_p6_ps3_p3s10_fraction_cl_36p79` · `txt_p7_lix_fractions_lif_exception` · `txt_p9_hop_definition_counts_711_682` · `txt_p10_rattling_lix_more_hops_lower_D` · `txt_p11_conclusion_orders` · `txt_p11_si_list_s11_px_s16_aimd` · `txt_si_p17_S13_caption_ct_labels` · `txt_si_p20_S16_caption_aimd` · `txt_si_p22_23_nernst_einstein_haven_assumption` · `txt_si_p24_ct_similar_H_comparable` · `txt_si_p25_26_x_lix_construction_voronoi` · `txt_si_p26_mlmd_m3gnet_6x3x2_20ps_60ps` · `txt_si_p27_hop_rule_2p6_4A` · `txt_si_p28_px_cutoff_3A` · `eq_S01_nernst_einstein_sigma` · `eq_S02_haven_ratio_definition` · `eq_S03_correlation_function_Ct` · `eq_S04_van_hove_Gd`. 각 크롭의 쪽 · 주장은 `figures/<slug>/figures.json` 캡션에 있다.

### 5a. 절별 결과 — 본문 순서대로

#### 5a-0. 서론 (p.1–2)

- LPS 17 mS/cm > LGPS 12 · Li₉.₅₄Si₁.₇₄P₁.₄₄S₁₁.₃Cl₀.₃ 25 mS/cm (ref 8) [인쇄] — 원소 도핑의 기대치.
- 할로젠 도핑 실험 두 갈래: Zhou 등 (ref 16) I > Br > Cl > F · Zhao 등 (ref 13) Cl · Br 가 높다. 실험은 합성 · 부차상이 섞여 원인을 못 가른다 → 결정 LPS 를 계산으로 보겠다는 동기.

#### 5a-1. §2.1 모델 구조 (p.2–3 · Fig. 2 · SI Fig. S1 · S10 · S17)

- S 자리 11 개 · Li 자리 7 개 조합 중 가장 낮은 에너지 배치를 고름. **P₂S₇ 모서리 (P₂S₆X) 치환이 PS₄ 꼭짓점 (PS₃X) 보다 안정** — 이후 대부분의 분석은 P₂S₆X 모델 [인쇄].
- E_hull: 순수 0.002 · F 0.021 · Cl 0.005 · Br 0.017 · I 0.002 eV/atom [인쇄] → *"0.2 eV 문턱보다 훨씬 아래라 합성 가능"*.
- Fig. 2b · 2c 의 상대 에너지는 축 "eV/atom" 으로 0–6 범위 [판독] — 41 원자 셀의 원자당 수 eV 는 비현실적이라 셀당 (eV) 값으로 보인다 (§10-9).
- SI Fig. S17 Madelung: (b) 벌점은 가운데 자리가 가장 큼 (모서리 선호와 맞음) · (a) 평균 전위는 모서리 ≈ 22.7 > 꼭짓점 ≈ 22.5 [판독] — 본문 *"모서리 전위가 가장 낮다"* 와 순서가 다르다 (§10-16).

#### 5a-2. §2.2 Li 확산 (p.3–5 · Fig. 3 · Fig. 4 · SI Fig. S14 · S16)

- **X 도핑**: P₂S₆X 에서 Cl > Br > I > F > 순수 [S14a 판독 · 본문]. PS₃X 쪽은 모두 낮다 (최저 I 2.02 × 10⁻⁵). P₂S₆X 최저 F 2.12 · 최대 Cl 2.96 × 10⁻⁵ cm²/s [인쇄].
- **LiX 도핑**: 장벽 라벨 F 0.84 > Cl 0.83 > Br 0.81 > I 0.80 → 본문 *"LiI · LiBr 높음"* · *"장벽이 F, Cl, Br, I 순으로 낮아진다"*. 최대 *"2.35 × 10⁻⁵ (LiI)"* 는 LiBr 점이다 [카드 산술] (§10-1).
- **결론 문장**: *"빈자리를 동반한 할로젠 도핑이 더 높은 확산을 준다"* — 300 K 최대값 2.96 대 2.35 로 근거를 댄다 (단일 궤적 · 차이 26 % [카드 산술]).
- **실험 대조**: X 계열을 Zhao (ref 13 · 90Li₇P₃S₁₁–10LiX) 에, LiX 계열을 Zhou (ref 16 · Li₇.₃P₂.₉S₁₀.₇₅X₀.₃) 에 대응. *"Zhao 등 42"* 로 적은 곳 (p.4) 의 ref 42 는 Lee/Jun/Ouyang/Ceder (Chem. Mater. 2023) 다 — 번호 오기 (§10-13) · `txt_p4_zhao42_vacancy_model_fig3cd`.
- SI Fig. S14: X 계열 R² 0.983 · LiX 계열 0.648 [판독, 그림 안 인쇄 라벨] — LiX 쪽 상관은 약하다.

#### 5a-3. §2.3 구조 변환 비율 (p.6–7 · Fig. 5 · Fig. 6 · SI Fig. S2 · S3 · S12)

- 20 ps 동안 P₂S₆X 가 P–X 결합을 끊고 붙이며 PS₃ · P₃S₁₀ 로 바뀐다 (SI Fig. S12 배위수 지도가 0–1 사이를 오감). PS₄ 비율은 ≈ 50 % 그대로 [판독].
- 마지막 5 ps 비율: Cl 36.79 (그림 36.39) · Br 28.86 > F 24.54 · I 21.72 — **D 순서 (Cl > Br > I > F) 와 대체로 같이 간다** (I · F 는 순서가 바뀜: 비율 F > I · D I > F).
- LiX: LiI 40.26 · LiF 39.12 · LiBr 38.57 · LiCl 36.79 — 본문은 LiF 를 *"비율은 높지만 F⁻–Li⁺ 결합 때문에 전도도 낮음"* 예외로 처리 (p.7).
- 실험 XAS · XPS (refs) 에서 PS₃ 같은 단위가 보고된 것을 근거로 든다 — 이 논문 실험 아님.

#### 5a-4. §2.4 할로젠 자체 확산 (p.7–8 · Fig. 7)

- X 도핑: D_X Cl > Br > I > F · 할로젠이 Li 빈자리로 옮겨 가며 P₂S₆X 를 바꾼다는 것이 주장의 중심 (궤적 Fig. 7c). LiX: 할로젠이 덜 움직인다 (Fig. 7b · 7d).
- Fig. 7e: 실험 σ 를 (ln D_X, 변환 비율) 평면의 등고선으로 그려 *"D_X 와 변환 비율이 둘 다 높은 곳이 전도도가 높다"* 고 읽는다 — 점 8 개 · 두 실험 자료 (Zhao · Zhou) 를 한 색 축에 섞은 내삽 (§10-12).

#### 5a-5. §2.5 협동 hop (p.9–10 · Fig. 8 · SI Fig. S4 · S5 · S7 · S13)

- hop 수 (§3-4): LiX 716–778 > X 668–711. 3 중 hop 은 LiX 76–114 > X 28–59.
- 해석: LiX 는 틈새 Li 가 많아 hop 은 잦지만 **제자리 왕복 (rattling)** 이라 MSD · D 로 이어지지 않는다 (p.10). LGPS 에서는 틈새 Li 가 협동 확산을 돕는다는 선행 보고와 대조하며, LPS 는 P₂S₆X 변환이 새 경로를 만드는 쪽이 중요하다고 결론.
- SI Fig. S13 C(t): X ≈ 2.3–3.0 · LiX ≈ 0.6–0.9 [판독] — SI 캡션은 *"LiX 가 집단 운동을 키운다"* 와 반대 방향으로 읽히는데, Notes 는 *"틈새 Li 가 상관 이동을 깨뜨린다"* 고 적어 두 SI 문장이 서로 긴장한다 (§10-5).

#### 5a-6. §3 결론 (p.10–11 · `txt_p11_conclusion_orders`)

- *"X 도핑 Cl > Br > I > F · LiX 도핑 F < Cl < Br < I"* [인쇄] — LiX 순서는 그림과 다름 (§10-1).
- 실험 두 갈래의 차이를 *"빈자리 동반 여부 → 할로젠 이동 → P₂S₆X 변환"* 으로 설명했다고 정리. 인과 시험 (할로젠 고정 대조 런 등) 은 없다.

#### 5a-7. SI Additional Notes (SI p.22–24)

- Nernst–Einstein + Haven 정의 (§4) · C(t) 정의 · *"H 는 X · LiX 에 비슷하다"* 가정 (SI p.23–24) — 근거는 각 계열 **안** 의 C(t) 가 비슷하다는 것뿐 (계열 안 편차도 30–46 % [카드 산술]) 이고, 계열 **사이** 차이 (≈ 3 배) 는 다루지 않는다.
- rattling · 비정질 Li₃PS₄ · LATP 의 협동 이동 비교는 문헌 그림 (SI Fig. S7) 으로.

### 5b. 그림 판독 표 — 허용 오차와 대조

| 그림 | 판독 | 오차 (눈금) | 원문 값과 대조 |
|---|---|---|---|
| Fig. 2b · 2c | 상대 에너지 막대 F ≈ 0.5–1.4 · Cl ≈ 3.0–3.7 · Br ≈ 3.6–4.3 · I ≈ 4.2–5.0 | ±0.1 | 본문 수치 없음 · 축 "eV/atom" 의심 (§10-9) |
| Fig. 3a · 3b · 4a · 4b | 장벽 라벨 20 개 (§3-2) | 라벨 그대로 | 기울기 재계산과 ≈ 11 배 (§10-2) |
| Fig. 3c · 3d · 4c · 4d | 실험 log σ (왼 축 · mS/cm) 13 점 · 같은 문헌 F 값이 3c −0.50 · 3d −0.57 로 읽힘 | ±0.03 | 문헌 원값 [미확인] |
| Fig. 5 · 6 | 평균 라벨 8 개 · PS₄ ≈ 50 % | 라벨 그대로 · ±2 % | **Cl 36.39 대 본문 36.79** |
| Fig. 7a · 7b | ln D_X 점 · LiCl ≈ −12.40 (7b) | ±0.02 | 7e 의 LiCl −12.34 와 다름 |
| Fig. 7e | 8 점 (§3-4) · 색 축 −0.52 … 0.40 | ±0.02 · ±0.3 % | 비율은 본문과 맞음 (Cl 은 36.4) |
| Fig. 8 | hop 수 32 개 (§3-4) | 라벨 그대로 | 본문 711 · 682 와 같음 · I 도 682 |
| SI Fig. S6 | P–X 봉우리 4 개 | ±0.05 Å | 본문 "2 Å 근처" 와 F · I 차이 |
| SI Fig. S11 | R² · RMSE 4 개 · (b) 범위 2.03–2.30 Å | 라벨 그대로 | P–F (≈ 1.6 Å) 가 범위 밖 → P–S 길이 |
| SI Fig. S13 | C(t) 평탄부 8 개 | ±0.05 | 본문 수치 없음 |
| SI Fig. S14 | 점 10 개 (§3-2) · R² · RMSE | ln D ±0.01 · log σ ±0.03 | 본문 2.96 · 2.12 · 2.35 와 대조 |
| SI Fig. S16 | 라벨 10 개 · 60 ps ln D 5 개 | ±0.02 | (a) = Fig. 3b |
| SI Fig. S17 | 평균 전위 3 개 · 벌점 라벨 | ±0.1 · 라벨 그대로 | 본문 "모서리 최저" 와 다름 |

---

## 6. Post-processing ★

- **MSD → D** (구간 미기재) · **다면체 변환 비율** (P–S/P–X 결합 수로 PS₄ · P₂S₇ · PS₃ · P₃S₁₀ 분류 · 1 ps 평균 · 마지막 5 ps) · **P–X 끊김** 3.0 Å · **hop** 1.0 ps · 2.6 Å · 4 Å 이웃 (SI) · **van Hove** distinct · **C(t)** 집단 변위 비 · **Madelung** 전위 · **볼록 껍질** (pymatgen 계열 · Materials Project) · **Nernst–Einstein** (H 가정). 정의는 §4a.
- **관측과 해석의 경계**: 관측은 변환 비율 · D_X · hop 수가 Li D 와 같이 움직인다는 것 (8 계 · 단일 궤적). *"할로젠이 빈자리로 옮겨 다면체를 바꿔 Li 를 돕는다"* 는 인과는 시험 없이 해석으로만 붙어 있고, I · F 에서는 변환 비율과 D 순서가 엇갈린다.

## 7. 우리 DFT 대비 (comp1 / modelc) → `litdb/our_dft_baseline.md`

| 항목 | [Yoo26LPSX] | 우리 | 차이 · 판정 |
|---|---|---|---|
| 계 | Li₇P₃S₁₁ (P-1) · X / LiX 도핑 · X 0.5/f.u. | argyrodite Li₆PS₅Cl / modelc (F-43m) | **다른 구조족** — 값 1:1 대응 금지. Cl 이 들어가는 자리 성격도 다르다 (argyrodite 는 결정학적 할로젠 자리 · LPS 는 S 치환) |
| 힘 모델 | M3GNet (보편) · Berendsen · 20 ps · 300–400 K | UMA-s-1p1 · Langevin · 200 ps · MSD 창 2–50 ps · 600/800/1000 K (`our_dft_baseline.md` 상단 절) | 모델 · 열욕 · 길이 · 온도가 다 다르다 |
| D · 장벽 | 300 K D 2.0–3.0 × 10⁻⁵ cm²/s · 라벨 0.5–1.06 (단위 없음) | 우리 값은 `our_dft_baseline.md` · 정본 원장 위치만 | **비교하지 않는다.** 그들 D 는 NE 로 실험의 10³ 배 (§10-4) |
| σ 환산 | NE · H 를 X · LiX 에 같다고 가정 · H 정의 뒤집힘 | NE · Haven = 1 (`our_dft_baseline.md` "## 비교 시 주의 (방법 의존성)") | 둘 다 H = 1 계열이지만 그들은 C(t) 를 재고도 안 썼다 — 우리 서술에 *"H = 1 가정"* 을 명시하는 근거로만 |
| 오차 | 단일 궤적 · 오차막대 없음 | 결정계 600 K 3 시드 | 우리 규율이 더 엄격 |
| E_hull | 0.002–0.021 eV/atom | 우리 안정성 값은 `our_dft_baseline.md` 위치만 | 계가 달라 수치 비교 아님 |

## 8. 적용 인사이트

- ① **도펀트가 동반하는 결함 (빈자리 대 틈새) 을 모델에서 분리** 해 본 꼴은 우리 도핑 서술에 *질문* 으로 쓸 수 있다 — "Cl 이 들어갈 때 Li 가 빠지는가 더해지는가" 를 셀 조성에서 먼저 밝힌다. 다만 그들 LiX 셀은 전하가 안 맞으므로 (§10-6) 꼴만 빌린다.
- ② **다면체 변환 비율 · P–X 끊김 컷오프 (RDF 첫 골 근거)** 는 MD 후처리 양식으로 쓸 만하다. 컷오프는 원소마다 RDF 에서 다시 정한다 (그들은 3.0 Å 하나로 F–I 를 묶었다).
- ③ **장벽 라벨에 단위를 붙이고, 기울기에서 다시 낸 Ea 와 맞는지 본다** — 이 논문은 라벨이 eV 로 읽히면 11 배 어긋난다. 우리 아레니우스 그림의 검산 항목.
- ④ **Haven 비를 쟀으면 쓴다** — 재고도 "같다고 가정" 하면 X · LiX 처럼 결함 종류가 다른 계 사이 비교가 무너진다. 정의 방향 (D_self/D_σ 대 그 역수) 을 문장에 적는다.
- ⑤ 보편 MLIP 절대 D 를 실험 σ 와 **이중 축으로 겹쳐 "추세 일치"** 를 보이는 그림은 피한다 (§10-8).

## 9. 인용 가능 문장

- "A universal-MLIP (M3GNet) MD study of halogen-doped Li₇P₃S₁₁ attributed the conflicting experimental conductivity trends to whether halogen doping is accompanied by Li vacancies or Li interstitials [Yoo26LPSX]." — 주장 소개로만. 순서 · 숫자를 붙이지 않는다.
- "In that study, interstitial-rich (LiX-doped) models showed more Li hops but lower diffusivity, interpreted as rattling [Yoo26LPSX, Fig. 8]." — 해석 소개로만.

## 10. 주의 / 한계 · 비판 ★

1. **LiX 순서가 자기 그림과 어긋남** — 결론 (p.11) *"LiX: F < Cl < Br < I"* · 본문 p.5 *"최대 2.35 × 10⁻⁵ (LiI)"* [인쇄]. 그런데 ln(2.35 × 10⁻⁵) = −10.66 [카드 산술] 은 Fig. 4b · SI Fig. S14b 의 **LiBr 점** (−10.65 [판독]) 이고, LiI 는 −10.68–−10.70 [판독] 이다. 그림대로면 **LiBr > LiI > LiCl > LiF**. 실험 (Zhou) 은 LiI > LiBr 이라 저자가 계산 순서를 실험 쪽으로 적은 것으로 보인다. 차이 자체는 0.03–0.05 (ln) 라 단일 궤적으로는 가릴 수 없다.
2. **장벽 라벨 단위** — 그림 안 라벨 (Base 1.06 · Cl 0.51 · LiI 0.80 …) 에 단위가 없고 SI Fig. S16 캡션은 *"activation energies"* 라 부른다. Base 의 300→400 K Δln D ≈ 0.93 [판독] · Δ(1000/T) = 0.833 → 기울기 1.12 kK → Ea = 1.12 × 10³ × 8.617 × 10⁻⁵ ≈ **0.097 eV** [카드 산술]. 라벨 1.06 은 이 기울기 (kK) 와 비슷하다 (1.06 × 0.0862 ≈ 0.091 eV). **eV 로 읽으면 ≈ 11 배 과대** — 인용 금지.
3. **Cl 변환 비율 36.79 / 36.39** — 본문 p.6 36.79 % · Fig. 5b 라벨 36.39 % · Fig. 7e 점 ≈ 36.4 [판독]. 36.79 는 LiCl (p.7) 값과 똑같아 **본문 복사 오류** 로 보인다. Fig. 7e 는 그림 값을 썼다.
4. **Nernst–Einstein 로 바꾸면 실험의 10³ 배** — Cl D 2.96 × 10⁻⁵ cm²/s · Li 수밀도 ≈ 1.7 × 10²⁸ m⁻³ (밀도 2.0 g/cm³ **가정** · M 494.15 g/mol · Li 7/f.u.) → σ₃₀₀ = nq²D/(k_BT) ≈ **3 S/cm** [카드 산술] 대 실험 Cl 도핑 ≈ 2.8 mS/cm (Fig. 3d 왼 축 log σ (mS/cm) 0.44 [판독]) → **≈ 10³ 배**. 저자는 S14 캡션에서 "계통적 과대평가" 만 인정한다. 원인은 M3GNet 연화 · 20 ps · 온도 구간 등 [미확인] (`papers/wang2026_umlff_review_softening_forgetting_longrange.md`).
5. **Haven 비 — 정의 뒤집힘 · 가정이 자기 자료와 어긋남** — SI 는 H_R = D_charge/D_self (표준 H = D_self/D_σ 의 역수 · `papers/marcolongo_ionic_correlations_failure_nernst_einstein.md`) 로 정의하고 σ = nq²D·H_R/(k_BT) 로 적는다 — 식끼리는 맞다. 그러나 *"H 가 작을수록 상관 이동"* 은 역상관 (back-correlation) 에서만 맞는 말이다. C(t) = ⟨\|ΣΔr_i\|²⟩/Σ⟨\|Δr_i\|²⟩ 는 그들 H_R 과 같은 양이고 C > 1 이 **양의 상관** 인데, SI Fig. S13 캡션은 C > 1 을 *"anticorrelated"* 라 적었다 (뒤집힘). 그리고 S13 C (5–10 ps) 는 X 2.33–3.03 · LiX 0.61–0.89 [판독] — **약 3 배 차이** 로, *"H 는 X · LiX 에 비슷하다"* (SI p.23–24) 가정과 맞지 않는다. C ≈ H_R 로 놓고 D · C 를 다시 내면 [카드 산술 · 예시만] X: Br > Cl > I > F · LiX: LiF > LiI > LiBr > LiCl — 본문 순서가 모두 바뀐다. 이 재계산은 C(t) 를 H 로 쓸 수 있다는 가정에 기대므로 값으로 인용하지 않는다.
6. **LiX 모델 셀의 전하 · 농도** — Li₇.₅P₃S₁₀.₅X₀.₅: +22.5 대 −21.5 → 화학식당 **+1 과잉** [카드 산술] (X 도핑보다 Li 가 둘 많음 · 본문은 *"틈새 Li 하나 추가"*). 실험 Li₇.₃P₂.₉S₁₀.₇₅X₀.₃ 는 중성. 캡션 화학식이 오기인지, 셀이 정말 전자 도핑인지 [미확인]. 농도는 실험의 ≈ 4.5 배 (§4). 실험 90:10 조성은 Li 가 더해지는 쪽인데 "빈자리 동반 (X 도핑)" 에 대응시킨 것도 저자 해석이다.
7. **X 와 LiX 를 실험 두 갈래에 짝지은 방식** — Zhao (90Li₇P₃S₁₁–10LiX) 와 Zhou (Li₇.₃P₂.₉S₁₀.₇₅X₀.₃) 는 합성 · 조성 · 측정이 다르다. 두 자료를 계산 두 모델에 하나씩 맞추고 "일치" 라 하므로, 일치는 짝짓기 선택에 기댄다.
8. **이중 축 그림 (Fig. 3c · 3d · 4c · 4d)** — 실험 log₁₀ σ (왼 축 · −2 … 2) 와 계산 ln D (오른 축 · 3c–3d 는 눈금 0.3 간격으로 약 1.3 폭 · 4c–4d 는 −11.55 … −10.15 = 1.4 폭 [판독]) 의 축 범위를 따로 잡아 겹쳤다. 왼 축 4 decade 는 ln 으로 9.2 이므로 계산 차이가 약 7 배 부풀려 보인다 [카드 산술]. Fig. 4d 에서도 계산 막대는 LiBr 이 LiI 보다 높다 (§10-1). 순위만 비교 가능하고 크기 일치는 보이지 않는다 (§10-4).
9. **Fig. 2 상대 에너지 "eV/atom"** — 0–6 eV/atom [판독] 은 41 원자 셀에서 비현실적 (원자당 수 eV 차이면 E_hull 0.002–0.021 과 양립 불가). 셀당 eV 로 보인다 [미확인].
10. **원자 수** — 본문 *"~1000 원자"* · [6×3×2] × 41 = 1,476 (X) · × 43 = 1,548 (LiX) [카드 산술].
11. **hop 정의 두 가지** — SI: *"2.6 Å 넘게"* · 본문 p.9: *"2.6 Å 거리 안에서"* · 2 중 · 3 중도 SI 는 4 Å 이웃 · 본문은 *"같은 컷오프"*. 수치 (Fig. 8) 는 SI 정의로 센 것으로 보인다 [미확인].
12. **Fig. 7e 등고선** — 8 점 (서로 다른 실험 자료 둘) 으로 2 차원 색 지도를 내삽했다. "높은 D_X · 높은 변환 비율 = 높은 σ" 는 점 8 개의 상관이고 등고선 모양은 내삽 방식에 달렸다.
13. **"Zhao et al., 42"** (p.4) — ref 42 는 Lee/Jun/Ouyang/Ceder (Chem. Mater. 2023). Zhao 는 ref 13 (Fig. 3 캡션은 11–13 을 인용). 수락 원고에도 같은 오기.
14. **통계** — 20 ps · 단일 궤적 · 오차막대 없음 · 300–400 K 다섯 점. 계 사이 차이가 ln D 0.03–0.4 · 비율 몇 % 라 대부분 잡음 안일 수 있다. 60 ps 대조 (S16b) 는 X 도핑에만 했다.
15. **S16 캡션 "AIMD"** — SI Methods (p.26) 는 같은 대조를 ML-MD 라 적고, 본문 SI 목록 (p.11) 도 "AIMD" 라 적었다. S16a 는 Fig. 3b 와 같은 그림이다. 실제 계산 종류 [미확인 · ML-MD 로 보임].
16. **Madelung 순서** — SI Fig. S17a 평균 전위 모서리 ≈ 22.7 > 꼭짓점 ≈ 22.5 > 가운데 ≈ 21.5 [판독] 인데 본문은 *"모서리가 가장 낮다"*. (b) 벌점으로는 가운데가 가장 불리해 모서리 선호와 맞는다 — (a) 해석이 어긋난다.
17. **SI Fig. S11 (b)** — 캡션 "P–X bond lengths" · 축 라벨 "P-S bond length" · 범위 2.03–2.30 Å. P–F ≈ 1.6 Å (S6) 가 범위 밖이므로 실제로는 P–S 길이다. P–X 결합의 MLIP 검증은 없는 셈이다.
18. **hop 수 서술** — *"Cl · Br 가 711 · 682 로 가장 많다"* · I 도 682. 또 F 668 과 차이 2–6 % 다.
19. **"cation-substituted"** (SI p.26) — 이 논문은 음이온 치환이다. 선행 논문 (Ko 2025) 문장을 옮긴 흔적으로 보인다. M3GNet 미세조정 여부는 적혀 있지 않다.
20. **할로젠 도핑 LGPS (SI Fig. S5)** — van Hove 비교만 있고 조성 · 설정 · 본문 논의가 거의 없다. 캡션 끝은 *"in LPS solid electrolyte"* 라 적었다.
21. **0.2 eV 문턱** — 근거로 든 ref 43 은 같은 그룹의 Ko 2025 다. 정식본은 단위 "/atom" 을 뺐다 (§14a). 흔히 쓰는 준안정 문턱 (수십 meV/atom) 보다 큰 값이라 "합성 가능" 판정이 느슨하다 [카드 판단].
22. **그림 패널 참조** — 초셀을 *"Fig. 2c and d"* 로 가리키지만 캡션상 (d) · (e). Fig. 3b 와 Fig. 4b 의 순수 (Base) 점 위치가 조금 다르다 [판독] (같은 계산이면 같아야 함).
23. **전하 밀도 그림 (S8 · S9)** — 정성 단면만 · 수치 · 등치면 값 없음.
24. **SI Fig. S15** — 가로 축 라벨 없음. **SI Fig. S6** — 본문 *"첫 봉우리 2 Å 근처"* 지만 F 1.65 · I 2.45 Å [판독].

## 11. 자세한 분석 — 우리 계획에 무엇을 주나

정독 지시서 (READING_BRIEF §3) 의 이름 순서대로. 이 편은 **DFT · MLIP 벌크 수송** 논문이라 DEM 계획 이름 대부분에 줄 것이 없다 — 그대로 적는다.

| 이름 | 주는 것 / 못 주는 것 |
|---|---|
| 단계 0–7 (DEM 압축 · 계면 · 수송 사슬) | **없음.** 입자 · 압력 · 기공률 · 접촉 내용이 없다. 수송 단계에 넣을 *계수* 도 줄 수 없다 (절대값 10³ 배 · §10-4) |
| 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 | **없음 (흐름 밖).** 기계 물성 · 연화 · 소성 · 계면 강도가 없다 |
| 단위 시험 U0–U6 | **없음** |
| 조건 R1–R7 | **없음** |
| 랩 기준 (순수 SE 기공률 10–13 % · LPSCl 진밀도 1.64 g/cm³) | 나란히 놓을 숫자 없음 (LPS · 계산 밀도 미보고) |
| 우리 DEM (18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa) · MPM (E 1.53 · σ_y 0.30 · ν 0.49) | 견줄 자리 없음 |
| 결과 전 대조 항목 | 줄 것은 **방법 쪽 경고 넷** — ① 아레니우스 라벨 단위와 기울기 검산 (§10-2) ② 셀 조성의 전하 균형 (§10-6) ③ Haven 비 정의 방향 · 가정을 자료로 확인 (§10-5) ④ 보편 MLIP 절대 D 를 실험 σ 와 겹치지 않기 (§10-4 · §10-8) |

## 12. 관련 카드

- 같은 그룹 · 같은 방법: `papers/ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd.md` (본문 ref 43 · M3GNet 20 ps · hop 규칙 · 검증 구간 밖 경고 — 같은 꼴의 문제)
- Haven 비 · NE: `papers/marcolongo_ionic_correlations_failure_nernst_einstein.md` (표준 H = D_tr/D_σ) · `papers/chang2026_performance_based_mlip_selection_sse.md` (NE Haven = 1 관례)
- 확산 통계: `papers/mccluskey2025_accurate_diffusion_coefficients_uncertainties.md` · `papers/he2018_statistical_variances_diffusional_aimd.md`
- 보편 MLIP 연화: `papers/wang2026_umlff_review_softening_forgetting_longrange.md` · `papers/grasselli2025_uncertainty_era_ml_atomistic.md`
- Li₇P₃S₁₁ · 할로젠: `papers/wang2025_pretrained_deep_potential_sulfide_sse.md` (Li₇P₃S₁₁ 볼록 껍질) · `papers/nosrati2026_anion_engineering_sulfide_se_review.md` · `papers/adeli2019_halide_substitution_boosting_argyrodite.md` · `papers/morgan2021_anion_disorder_superionic_mechanism_li6ps5x.md` · `papers/fang2022_argyrodite_transport_beyond_paddlewheel.md`
- 이름만 비슷한 다른 논문: `papers/yoo2026_porosity_gradient_dry_electrode.md`

정독 출력: `_curation/reading/batch_220.tsv` · `batch_220_findings.md`.

비교 표: `comparison_vs_ours.md` 축 A 머리 행 · 주장 행 · **§J-117** (방법 원전). DEM 표에는 싣지 않았다.

## 13. 남은 [미확인]

- M3GNet 미세조정 여부 · 시드 수 · MSD 회귀 구간.
- LiX 셀 화학식 (캡션 오기인지 전자 도핑 셀인지) · LiX 셀 원자 수.
- 장벽 라벨의 단위 (기울기 kK 로 보임).
- Fig. 2 상대 에너지 축 단위 (셀당으로 보임).
- Fig. 8 hop 수를 센 정의 (SI · 본문 중 어느 쪽).
- SI Fig. S16 이 AIMD 인지 ML-MD 인지.
- 실험 log σ 축 값 (Fig. 3–4 오른 축) 의 원 문헌 값과의 일치.
- 할로젠 도핑 LGPS (S5) 의 조성 · 설정.

## 14. 본문이 가리키나 SI 에 없는 것

| 본문 위치 | 가리키는 곳 | SI 에 실제로 있는 것 | 판정 |
|---|---|---|---|
| p.2–5 · *"see Methods"* | SI Methods | SI p.24–28 Methods (DFT · 모델 · ML-MD · hop · van Hove · P–X 컷오프) | 있음 |
| p.4 NE · Haven | SI Additional Notes | SI p.22–24 (식 · C(t) · 가정) | 있음 — 가정 근거는 약함 (§10-5) |
| p.5 볼록 껍질 | Fig. S10 | 상도 그림 | 있음 |
| p.6 PSₓ 진화 | Fig. S2 | Li 경로 그림 | 있음 |
| p.9–10 LGPS 비교 | Fig. S5 | van Hove — 캡션은 "LPS" | 있음 · 캡션 오기 (§10-20) |
| p.11 SI 목록 *"Fig. S16 AIMD"* (`txt_p11_si_list_s11_px_s16_aimd`) | Fig. S16 | 20 · 60 ps 아레니우스 — SI Methods 는 ML-MD | 있음 · 계산 종류 표기 어긋남 (§10-15) |
| Data availability | *"supplementary information"* | 그림 · 설정뿐 · 궤적 · 입력 없음 | 원 자료 없음 |

**사용자에게 받을 SI 는 없다** — 본문이 인용하는 Fig. S1–S17 · Notes · Methods 가 SI 30 쪽에 다 있다.

## 14a. 정식본 ↔ 수락 원고 대조

`b6_accepted.pdf` (35 쪽 · 수락 원고) 와 정식본 본문 · 그림을 단어 단위 diff 와 그림 대조로 맞댔다.

| 항목 | 수락 원고 | 정식본 | 판정 |
|---|---|---|---|
| 숫자 (D · 비율 · E_hull · hop 수 · 장벽 라벨) | — | — | **모두 같다** |
| 그림 1–8 | — | — | 값 · 라벨 같음. Fig. 7 배치 · 가로세로비만 조금 다름 (1.739 → 1.685) · F 도핑 라벨 색 |
| 모델 구성 문장 (§2.1) | *"11 · 7 개 S · Li 빈자리 자리를 모두 고려해 만들었다"* | *"11 · 7 개 중 … S 하나를 바꾸고 Li 하나를 뺀다"* | 정식본이 X 도핑 구성을 더 분명히 적음 |
| 합성 문턱 | *"~0.2 eV/atom 아래 … 쉽게 합성 가능"* | *"0.2 eV 보다 훨씬 아래 (rough threshold)"* | **정식본에서 /atom 빠짐** (§10-21) |
| 표현 | *"cooperative hopping"* | 몇 곳에서 *"hopping"* 으로 다듬음 | 문장 다듬기 |
| 앞뒤 부속 | Keywords · ToC 그림 | Data availability · Conflicts of interest | 출판 형식 |
| 오기 | *"Zhao et al., 42"* · 36.79/36.39 · LiX 순서 | 그대로 | 출판에서 고쳐지지 않음 |

나머지는 편집 교정 (관사 · 쉼표 · 하이픈) 이다. **카드의 값은 정식본 기준이고 수락 원고와 같으므로, 어느 판을 인용해도 숫자는 같다.**

## 15. 🗨️ Q&A 로그

**Q. 이 논문은 DFT 쪽인가 DEM 쪽인가?**
A. **DFT (+ 보편 MLIP-MD) 쪽이다.** VASP PBEsol 로 자리 · 볼록 껍질을 보고 M3GNet 으로 1,476 원자 MD 를 돌렸다. 입자 · 압축 · 기계 물성은 없다. 그래서 SE 표에만 싣고 DEM 표에는 싣지 않았다.

**Q. "할로젠 도핑 순서는 X 도핑 Cl > Br > I > F · LiX 도핑 F < Cl < Br < I" 를 인용해도 되나?**
A. **X 쪽만, 조건을 붙여서.** X 도핑 순서는 그림 (S14a) 과 맞는다. LiX 쪽은 그림에서 LiBr ≥ LiI 라 결론 문장과 다르다 (§10-1). 둘 다 단일 궤적 20 ps 의 작은 차이라 *"이 계산에서는"* 이라고 붙인다.

**Q. 그림의 장벽 (Cl 0.51 등) 을 Ea 로 인용할 수 있나?**
A. **안 된다.** 라벨에 단위가 없고, eV 로 읽으면 같은 그림의 기울기에서 다시 낸 Ea (≈ 0.09–0.10 eV) 의 11 배다 (§10-2). 라벨은 기울기 (kK) 로 보인다.

**Q. D 나 σ 를 우리 LPSCl 계산과 나란히 놓을 수 있나?**
A. **아니다.** 구조족이 다르고, NE 로 바꾸면 실험의 10³ 배다 (§10-4). 같은 계산 안 상대 순서만 읽는다.

**Q. "빈자리 동반 도핑이 더 좋다" 는 결론은 믿을 만한가?**
A. **약하다.** 근거는 300 K 최대값 2.96 대 2.35 (26 %) 와 변환 비율인데, LiX 셀은 전하가 안 맞고 (§10-6), X · LiX 의 Haven 비가 3 배쯤 달라 D 만으로 σ 를 비교할 수 없다 (§10-5). 단일 궤적이라 오차도 모른다.

**Q. 정식본과 수락 원고 중 무엇을 인용하나? 차이가 있나?**
A. **정식본을 인용한다.** 숫자 · 그림 값은 같고, 모델 구성 문장 · 0.2 eV 문턱 단위 · 부속 (Keywords · Data availability) 만 다르다 (§14a).

**Q. SI 가 빠진 것이 있나?**
A. **없다.** Fig. S1–S17 · Notes · Methods 가 다 있다. 다만 S5 캡션 ("LPS" ↔ LGPS) 과 S16 ("AIMD" ↔ ML-MD) 표기가 어긋난다 (§14).

**Q. 우리 연구에 가져올 것은?**
A. **값이 아니라 방법 경고와 후처리 꼴.** 아레니우스 라벨 단위 검산 · 셀 전하 균형 · Haven 비 정의 방향 · 이중 축 그림 피하기 (§8) — 그리고 다면체 변환 비율 · P–X 끊김 컷오프 · hop 세는 규칙은 우리 MD 후처리 꼴로 쓸 수 있다 (온도 · 창 · 시드를 함께 적을 것).

**Q. 같은 그룹의 Ko 2025 LGPS 카드와 무엇이 같나?**
A. **방법 틀이 같다** (M3GNet 보편 · 20 ps · Berendsen · hop 규칙 · 실험 σ 와의 상관 그림). 문제도 같은 꼴이다 — 절대 수송값이 검증 밖이고, 본문 순서 서술과 자기 그림이 어긋나는 곳이 있다. 두 카드를 같이 읽으면 이 그룹 MLIP-MD 값을 인용할 때의 기준이 선다.
