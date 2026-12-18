# Unlocking a ternary sulfide superionic conductor with liquid-like dynamics via machine learning interatomic potential enabled structure search and phase diagram construction — Guan *et al.* (*Chem. Sci.* 2026)

> slug `guan2026_lips_ternary_dpgen_calypso_csp_superionic` · DOI `10.1039/d6sc07094a` · type `mixed (MLIP-CSP + DFT + AIMD)` · PDF `litdb/inbox/14. Ternary sulfide MLIP structure search.pdf` (본문 12 쪽) + `litdb/inbox/14. Sup Ternary sulfide MLIP structure search.pdf` (SI 12 쪽) · digested 2026-12-18 · status ✅
> elements: Li, P, S (+ 양극 대조: Co, Ni, Mn, Fe, O)
> methods: DFT, MLIP, CSP, AIMD, HSE06, ESW, elastic
>
> 🎤 **관련 발표**: 해당 없음 — 대기열이 있는 발표 카드는 `talks/lee2026_skku_mlip_materials_design.md` 하나뿐이고 그 대기열에 이 논문은 없다.
>
> 🏷 인용 태그 **`[Guan26LiPS]`** (⚠ `[Guan26FeCo]` = `papers/guan2026_feco_vs_in2s3_li2s_electrocrystallization.md` 는 **다른 저자 · 다른 논문**이다)
>
> 📌 **경위**: 1저자 (사용자) 가 2026-12-18 듀엣 세션에 올린 열넷째 편 (후보 표 N-173 · 정독 212). 우주 읽기 목록 · S8 표에는 없다. 사용자 요청은 *"dft, dem 잘 분류해서 써줭"* 과 *"sup 같은거 누락됐다 싶으면 얘기해줘"*. 이 논문은 **DFT · MLIP 결정 구조 탐색 + AIMD 수송** 논문이라 **SE 축 (INDEX.md · comparison_vs_ours.md) 이 본체**이고, DEM 쪽에는 탄성 상수 · Pugh 비 문장 하나만 닿는다 → `comparison_vs_ours_DEM.md` §A 에 *"문헌 DFT 값 · DEM 입력 아님"* 한 항목만 둔다.
> ⚠ **판**: 출판본 (Edge Article · 2026-12-10 · CC BY-NC 4.0) 이다. 권 · 쪽이 아직 없다 (*"Cite this: DOI"*). 이 카드의 쪽 번호는 **PDF 쪽** = 인쇄 쪽 (본문 p.1–12 · SI p.1–12) 이다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| Li–P–S 삼원 공간에서 *"새"* 상을 어떻게 찾았나? | DP-GEN 능동학습 (DeePMD · 모형 4 개 · 힘 편차 문턱 0.1 / 0.3 eV/Å · 77 반복 · DFT 라벨 13 816) 으로 만든 퍼텐셜 위에서 CALYPSO PSO 로 5 × 10⁵ 넘는 구조를 훑었다. **원자가 균형 제약을 일부러 뺐다.** | [인쇄] p.3–5 · §3-2 · §3-3 · §3.5 |
| 헤드라인 σRT (Li₇P₁S₆ 31.8 · Li₅P₃S₁₀ 26.0 mS/cm) 를 인용해도 되나? | 고온 AIMD (80 ps · Γ 점 · 400 eV) 다섯 점 아레니우스를 300 K 로 외삽한 값이다. Ea 오차 ±8–72 meV · 온도 범위는 SI Fig. S4 에만 있다. 실험 0. | σRT [인쇄] Table 1 · Ea ± · 온도 [판독] SI Fig. S4 · 외삽 폭 [카드 산술] §3-1 |
| 최종 12 상은 모두 그럴듯한 화합물인가? | 원자가로 세면 P³⁺ · P⁴⁺ · P⁶⁺ · Li₃P + Li₂S 혼합 조성이 섞인다. Li₁₆P₂S₅ 구조 그림에는 PS₄ 사면체가 없다. | [카드 산술] §3-1 · §8-① · [판독] Fig. 3c |
| *"시간 평균 서술자가 Ea 를 설명한다"* 는 얼마나 단단한가? | 12 점 · 상관 계수 미보고 · Fig. 5c 에서 0.44 eV 점 하나가 빠졌다. 0 K 정적 V · CSM 은 Ea 와 안 맞는다는 그림 (SI Fig. S6) 이 있다. | [인쇄] p.8–10 · [판독] Fig. 5b–c · §3-6 |
| DEM 에 넣을 탄성 · 소성 값이 있나? | 단결정 0 K E (42.4–84.4 GPa) · B/G 뿐이고 계산법이 없다. *"소성이 뛰어나다"* 는 Pugh 비에서 나온 해석이다. **DEM 입력 아님.** | [인쇄] p.7–8 · Table 1 · §3-5 · §11 |
| 전위창 · 양극 반응은 우리 ESW 와 견줄 수 있나? | 0 K grand-potential 류 창 (Fig. 4b) · E_rea (Fig. 4c) 다. 설정이 없고 Cl 없는 계라 **수치 대조 아님.** | 막대 라벨 [판독] · 본문 값 [인쇄] §3-4 |

이하 `[인쇄]` 는 이 논문 글 층 (본문 · 표 · SI 글) 에 적힌 값, `[판독]` 은 그림 래스터에서 읽은 값 (패널 안 글자 포함 · `pdftotext` 로 글 층에 없음을 확인), `[카드 산술]` 은 출발값과 식을 밝힌 재계산, `[미확인]` 은 받은 본문 + SI 로 확인할 수 없다는 뜻이다. 표 머리에 붙인 표지는 그 열 전부에 적용한다.

---

## 1. 한 줄 요약

**DP-GEN 능동학습 (DeePMD) + CALYPSO (PSO) 결정 구조 탐색**으로 Li–P–S 삼원 공간 (LiₓP_yS_z · 1≤x≤20 · 1≤y≤10 · 1≤z≤20 · **원자가 균형 제약 없음**) 을 훑어 볼록 껍질 위 47 + 0.1 eV/atom 안 준안정 81 = **128 개 '새' 상**을 찾고, **900 K · 40 ps AIMD** 로 동역학 안정 22 개 → **띠틈 > 1 eV** 12 개를 골라 Ea · σRT (AIMD 아레니우스 → 300 K 외삽) · HSE06 띠틈 · 0 K 전위창 · 양극 반응 에너지 · 탄성 · Pugh 비를 매긴 편이다. 헤드라인은 **Cm-Li₇P₁S₆ (Ea 0.20 eV · σRT 31.8 mS/cm)** 와 **P1-Li₅P₃S₁₀ (0.20 eV · 26.0 mS/cm)**, 그리고 시간 평균 Li–S 사면체 부피 · 뒤틀림 (CSM) · 2 체 과잉 엔트로피 S₂ · 저주파 VDOS 가 선형이라는 데서 *"액체 같은 (liquid-like) Li 동역학"* 을 읽는다.

**그러나 SI 표를 대조하면 깔때기 숫자와 헤드라인 문장 여러 개가 흔들린다.**
- 초록 · p.8 의 *"선별 상 대부분 / 선별 상이 1 mS/cm 를 넘는다"* — **Table 1 에서 12 개 중 4 개가 1 mS/cm 아래** (0.49 · 0.83 · 0.05 · 0.03) 다 · §10-1.
- 결론의 *"128 개가 열역학 볼록 껍질 위에"* — 본문 자신이 그 가운데 **81 개를 준안정 (껍질 위 0–0.1 eV/atom)** 이라 했다. SI Table S3 는 **131 줄** (47 + 84) 이다 · §10-2.
- Table S3 의 마지막 안정상 11 줄 (121–131) 은 σ900K 값이 **1–11 줄과 똑같이 되풀이**된다 (복사 오류로 보인다) · 최종 12 개 가운데 **6 개는 Table S3 에 그 식으로 없다** · §10-3.
- *"Pugh 비가 대부분 1.75 를 넘어 소성 변형이 뛰어나다"* — Table 1 에서 B/G 가 있는 10 개 중 **5 개만** 넘는다 · 소성은 계산하지 않았다 · 탄성 계산법은 본문 · SI 어디에도 없다 · §10-6.
- SI 그림 번호를 본문이 **넷이나 다르게** 부른다 (virial Fig. S1→실제 S2 · PDOS S1→S3 · 협동 이동 S2→S5 · 0 K V/CSM S3→S6 · 'Figure S4' 가 둘) · §10-9.

---

## 고른 의도 대조

이 편은 S8 표 · 읽기 목록에서 고른 편이 아니라 사용자가 직접 올린 편이다. 의도 문장은 사용자의 요청 둘이다.

| 의도 문장 (사용자 12-18) | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| *"dft, dem 잘 분류해서 써줭"* — DFT 쪽인지 DEM 쪽인지 나눠 적기 | **채움** | DFT 라벨 (VASP PBE 1000 eV · p.3) + DeePMD 능동학습 + CALYPSO (p.3–4) + AIMD (SI p.1) + HSE06 띠틈 · 0 K 전위창 · 반응 에너지 · 탄성 상수 (p.6–8) 다. **입자 · 압축 · 기공 · 접촉 계산은 0 건.** DEM 에 닿는 것은 단결정 탄성 상수 (E · B/G) 와 *"소성 변형이 뛰어나다"* 는 해석 문장뿐 (p.8) ⇒ SE 축 본체 + DEM 표에는 '문헌 DFT 값 · DEM 입력 아님' 한 항목 (§11) |
| *"sup 같은거 누락됐다 싶으면 얘기해줘"* | **누락 없음 (올려 주실 것 없음)** | 본문 Data availability (p.10) 가 *"SI 에 AIMD 방법 · 그림이 있다"* 고만 적었고 SI 12 쪽이 그 설명과 맞는다 (AIMD 방법 SI p.1 · Fig. S1–S7 · Table S1–S4). **저자가 처음부터 안 낸 것**: DP 모형 · 13,816 구조 DFT 자료 (p.4 는 *"database 를 제공한다"* 고 썼지만 링크 · 저장소가 없다) · HSE06 · 탄성 · 전위창 · 반응 에너지 계산 설정 · 128 개 상의 CIF. 사용자가 구할 수 있는 파일이 아니다 |
| (암묵) 우리 SE 축에 쓸 값 | **일부 · 상대값만** | Ea · σRT · 띠틈 · 전위창 · 탄성 (Table 1 · Fig. S4 · Fig. 4) 은 다 있다. 다만 Ea 오차 ±8–72 meV (Fig. S4 [판독]) 와 고온 외삽 · 기준 물질의 출처 혼합 (§10-5) 때문에 **같은 계산 안 순위로만** 읽을 수 있다 |

2 차 인용 대조: 이 논문을 인용하는 기존 카드는 없다 (`grep -rl "d6sc07094a\|Guan26LiPS" papers/` = 0). 이 논문이 인용한 [Deng16] (ref 30) 의 Li₃PS₄ · Li₇P₃S₁₁ 탄성값은 `papers/deng2016_elastic_superionic_electrolytes_dft.md` 와 맞다 (§3-5).

---

## 2. 메타

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Chaohong Guan, Yucheng Fu, Zhan Yu, Renyu Cai, **Hong Zhu\***, **Xiaoqin Zeng\*** (상하이교통대) | *Chem. Sci.* (Edge Article) 2026 · 접수 2026-09-16 · 수락 11-24 · 출판 12-10 · 권 · 쪽 없음 | 10.1039/d6sc07094a | Li–P–S 삼원 (LiₓP_yS_z) · 최종 12 상 + 기준 Li₃PS₄ · Li₇P₃S₁₁ | MLIP-CSP + DFT + AIMD (계산만 · 실험 0) |

- 그림: 본문 Fig. 1–5 · Table 1 · 식 (1) · SI Fig. S1–S7 (단 'Figure S4' 가 두 장) · Table S1–S4 · SI 식 (1).
- 감사의 글 (p.10): 그림 1 도식 일부를 **생성형 AI (Gemini 3.1) 로 만들었다**고 저자가 밝혔다 (`txt_p10_ai_schematic.png`).
- 같은 교신저자 (Hong Zhu) 의 선행: Xu *et al.*, *npj Comput. Mater.* 6 (2020) — fcc 음이온 골격의 Li 이동 (본문 ref 34 · litdb 카드 없음).

---

## 3. 핵심 물성 (수치)

모든 값은 원문 값이다. **Ea · σRT 는 고온 AIMD 를 300 K 로 외삽한 값**이고 (SI p.1), 기준 두 물질은 출처가 다르다 (§10-5). 같은 계산 안 순위로만 읽는다.

### 3-1. 최종 12 상 (Table 1 · p.6 · `tab_1.png`)

| 상 (공간군) | Ea (eV) | σRT (mS/cm) | HSE06 Eg (eV) | B/G | Fig. S4 Ea ± (meV · 아레니우스 온도 범위) [판독] | 원자가 셈 [카드 산술] |
|---|---|---|---|---|---|---|
| Li₇P₁S₆ (Cm) | 0.20 | **31.8** | 2.22 | 1.37 | 203.6 ± 27.1 (600–1000 K) | Li₃PS₄ + 2Li₂S (P⁵⁺) |
| Li₅P₃S₁₀ (P1) | 0.20 | **26.0** | 2.37 | 2.29 | 203.1 ± 29.4 (700–1100 K) | P⁵⁺ |
| Li₂P₁S₄ (P-1) | 0.22 | 12.21 | 2.32 | 1.69 | 228.3 ± 20.9 (600–1000 K) | **P⁶⁺ 가 필요** → S–S 결합 있어야 [미확인] |
| Li₄P₄S₁₂ (P1) | 0.22 | 10.85 | 1.77 | — (역학 불안정) | 215.3 ± 27.9 (500–1000 K) | = LiPS₃ (P⁵⁺) |
| Li₅P₁S₅ (P1) | 0.25 | 10.47 | 2.33 | 2.02 | 251.4 ± 15.7 (600–1000 K) | Li₃PS₄ + Li₂S |
| Li₅P₁S₄ (Pnma) | 0.25 | 8.64 | 1.48 | **0.79** | 253.2 ± 8.0 (600–1000 K) | P³⁺ (티오아인산) |
| Li₈P₂S₉ (R3m) | 0.25 | 8.3 | 1.97 | — (역학 불안정) | 250.8 ± 23.1 (600–1000 K) | 2Li₃PS₄ + Li₂S |
| Li₄P₁S₄ (P2) | 0.30 | 1.2 | 2.09 | 2.61 | 299.1 ± 43.7 (600–1000 K) | P⁴⁺ |
| Li₈P₂S₉ (P-1) | 0.35 | **0.49** | 2.78 | 1.65 | 355.8 ± 26.5 (600–1000 K) | 2Li₃PS₄ + Li₂S |
| Li₅P₃S₇ (P2) | 0.43 | **0.83** | 2.56 | 1.91 | 431.3 ± 43.7 (900–1300 K) | P³⁺ |
| Li₁₆P₂S₅ (C2/m) | 0.44 | **0.05** | 1.98 | 1.39 | 448.4 ± 25.0 (600–1000 K) | **2Li₃P + 5Li₂S** (P³⁻) |
| Li₃P₁S₃ (P2) | 0.43 | **0.03** | 2.41 | 1.83 | 432.0 ± 71.9 (1000–1400 K) | P³⁺ |
| *기준* Li₃P₁S₄ (Pnma) | 0.38 (ref 27 · 실험) | 0.1 | 2.43 | 2.04 | — | P⁵⁺ |
| *기준* Li₇P₃S₁₁ (P-1) | 0.25 (ref 28 · ML 논문) | 7.9 | 2.55 | 2.95 | — | P⁵⁺ |

- **Fig. S4 열은 전부 [판독]** — Ea ± 는 SI p.9 Fig. S4 각 패널 안의 글자 (그림이 래스터라 PDF 글 층에 없다 · `pdftotext` 로 '203.6' · '71.9' 등 0 건 확인) · 온도 범위는 각 패널 x 축 (1000/T) 의 다섯 점을 1000/x 로 바꾼 값 [판독] (Li₄P₄S₁₂ 만 500 K 까지 · Li₅P₃S₇ · Li₃P₁S₃ 만 고온 쪽). `fig_S4.png`. 나머지 열 (Ea · σRT · Eg · B/G) 은 Table 1 글 층 [인쇄].
- p.6 본문은 2.78 eV 상을 **"Li₈P₂S₉ (P2)"** 로 부른다 — 표는 P-1 (§10-9).
- Fig. S4 Ea [판독] 는 표의 반올림 값 [인쇄] 과 12 개 모두 맞는다 (예: 203.6 → 0.20 · 431.3 → 0.43 · 432.0 → 0.43). **Ea 오차 ±27 meV [판독] 를 ≈770 K (600–1000 K 다섯 점의 1/T 평균 [판독 · 카드 산술]) 에서 300 K 로 외삽하면 σRT 는 ≈×1.9 배 흔들린다** [카드 산술: 0.027 × (1/kT₃₀₀ − 1/kT₇₇₀) ≈ 0.64 → e^0.64]. Li₃P₁S₃ (±72 meV · 1000–1400 K [판독] 외삽) 은 그보다 훨씬 넓다.
- 홉 수 검산 (Γ = ν₀ exp(−Ea/kT) · ν₀ 10¹³ s⁻¹ **가정**): Ea 0.20 eV · 300 K → Γ ≈ 4 × 10⁹ s⁻¹ · 평균 대기 ≈ 0.2 ns · 900 K 40 ps 선별 창 안 N ≈ 30 / Li. Ea 0.44 eV · 900 K → Γ ≈ 3 × 10¹⁰ s⁻¹ · 40 ps 안 N ≈ 1.4 / Li [카드 산술] — **선별 AIMD (900 K · 40 ps) 는 장벽 높은 상의 수송을 거의 못 본다** (Fig. S4 를 보면 Li₅P₃S₇ 는 900–1300 K · Li₃P₁S₃ 는 1000–1400 K 로 올려 쟀다 [판독] — 다만 Ea 가 가장 높은 Li₁₆P₂S₅ (0.44 eV) 와 Li₈P₂S₉ (P-1 · 0.35 eV) 는 다른 상과 같은 600–1000 K 이고 [판독], 이 Fig. S4 맞춤은 SI 방법의 80 ps 궤적이다 (선별 40 ps 가 아님 · SI p.1)).

### 3-2. 깔때기 (p.4–6 · SI Table S3–S4)

| 단계 | 원문 수 | 대조 | 위치 |
|---|---|---|---|
| DP-GEN 반복 | 77 반복 × 반복마다 500 구조 · DFT 라벨 **13,816** · 77 회째 정확 > 98 % | Fig. S1 (조성 분포) | p.4 · `txt_p4_rmse_13816.png` |
| CALYPSO | PSO 60 % + 무작위 40 % · 초기 무작위 500 | — | p.3–4 |
| 안정 + 준안정 | **47 + 81 = 128** (본문) | SI Table S3 **131 줄** = Ehull 0 이 47 + 0 < E < 0.1 이 **84** [카드 산술 · `s3rows.json`] | p.6 · SI p.2–5 |
| AIMD 900 K 40 ps 통과 | 22 | Table S4 22 줄 ✓ | p.6 · SI p.5–6 |
| Eg > 1 eV | 12 | Table S4 에서 Eg > 1 인 줄 12 ✓ | p.6 |

- 관측창 ('900 K · 40 ps 동안 구조가 무너지지 않았다' = 동역학 안정 판정) · 반응 기회 n = 1 **가정**: 기대 사건 1 ≈ 0.47 eV (검출 63 %) · 95 % 검출 ≈ 0.38 eV [카드 산술: kT ln(ν₀ t n) · ν₀ 10¹³ s⁻¹ 가정]. 이 판정은 그 근처 장벽의 분해 · 재배열만 본다.

### 3-3. DP 모형 성능 (p.3–4 · SI Fig. S2)

| 항목 | 값 | 위치 |
|---|---|---|
| 서술자 · 망 | se_e2_a · rcut 7 Å (0.5 Å 부터 매끈) · embedding (25, 50, 100) · fitting (240, 240, 240) · 씨앗 다른 모형 4 개 · 반복마다 6 × 10⁵ 스텝 · 최종 8 × 10⁶ | p.3 · `txt_p3_dp_descriptor_training.png` |
| 모형 편차 | 식 (1): ε_f^max = max_i √⟨‖F_w,i − ⟨F_w,i⟩‖²⟩ · 문턱 0.1 / 0.3 eV/Å (정확 / 후보 / 실패) | p.3 · `eq_01_model_deviation.png` · `txt_p3_trust_thresholds.png` |
| 최종 RMSE (무작위 300 구조 시험) | 에너지 **38 meV/atom** · 힘 **298 meV/Å** · virial 203 meV/atom (σxx 0.31 · σyy 0.25 · σzz 0.35 eV/atom · 비대각 0.10–0.14) | p.4 · Fig. 2 · SI Fig. S2 |
| 격자 대조 (Table S1) | 평균 상대 편차 **1.1 %** · 최대 **4.4 %** (Li₄P₄S₁₂ b) | p.5 · SI p.1–2 |
| Ehull 대조 (Table S2) | MSE +10.5 · MAD ≈17 · 최대 |33| meV/atom | p.5 · SI p.2 |

- 힘 RMSE 298 meV/Å 는 흔한 DP 모형 (수십 meV/Å) 보다 한 자릿수 크다. 저자는 이것을 *"구조 탐색엔 충분"* 이라고만 쓴다 (p.4) · 같은 모형으로 MD 를 하지 않았다 (수송은 전부 AIMD).
- 격자 · Ehull 대조의 셈은 본문 문장과 안 맞는다 (§10-4).

### 3-4. 전위창 · 양극 반응 (Fig. 4 · p.6–7)

| 상 | 0 K 전위창 (V vs Li/Li⁺) [판독 · Fig. 4b 막대 위 라벨 — 그림이 래스터라 글 층에 없다] | 비고 (본문 글에도 있는 값은 [인쇄]) |
|---|---|---|
| Li₅P₃S₁₀ | 2.15–2.55 | p.6: *"산화 한계 2.5 V 까지"* [인쇄] (Li₂PS₄ 와 함께) |
| Li₄P₄S₁₂ | 2.17–2.56 | |
| Li₂P₁S₄ | 1.60–2.54 | |
| Li₅P₃S₇ | 1.60–2.17 | |
| Li₈P₂S₉ (P-1) · (R3m) | 1.60–2.08 · 1.60–2.08 | |
| Li₇P₁S₆ | 1.55–2.16 | ⚠ Fig. 4a 의 Li₇P₁S₆ 상도는 *"Stable window = 0.53 V"* [판독] · Fig. 4b 막대는 0.61 V [판독 · 카드 산술 2.16 − 1.55] (§10-9) |
| Li₅P₁S₅ | 1.61–2.08 | |
| Li₄P₁S₄ · Li₃P₁S₃ · Li₅P₁S₄ | 1.57–1.60 · 1.56–1.61 · 1.57–1.60 | p.6 *"extremely narrow (1.5–1.60 V)"* [인쇄] |
| Li₁₆P₂S₅ | **0.00–0.94** [인쇄 · p.6 · `txt_p6_esw_li16p2s5.png`] | p.6 *"Li 금속과 열역학 평형 가능"* — 원자가 셈으로 Li₃P + Li₂S 혼합 조성이라 당연한 결과 [카드 산술] |
| *기준* Li₃PS₄ · Li₇P₃S₁₁ | 1.71–2.31 · 2.28–2.31 [후자만 인쇄 · p.6] | |

- 양극 반응 에너지 E_rea (p.7 · Fig. 4c): LiCoO₂ 와 ≈ −500 meV/atom [인쇄] · 새 상 (Li₇P₁S₆ · Li₈P₂S₉ P-1 을 예로 듦) 도 ≈ −350 [인쇄 · p.7 *"still hover around −350 meV per atom"*] · Li₇P₃S₁₁–LiFePO₄ −133 meV/atom [인쇄] (`txt_p7_erea_cathodes.png`) · 칸별 값은 Fig. 4c 열지도에만 있어 이 카드는 옮기지 않았다 · *"LiFePO₄ 가 가장 잘 맞는다"*. 양극 식 *"Li₃NiMnCoO₆"* = NCM111 의 3 배 식 [카드 산술]. 그림 캡션은 'Erec' · 본문은 'Erea'.
- 전위창 · 반응 에너지 계산 설정 (참조 상 · 함수 · 상도 자료원) 은 **본문 · SI 어디에도 없다** [미확인]. 상도 방법은 ref 29 (Zhu · He · Mo 2015 · `papers/zhu2015_esw_grand_potential_origin.md`) 계열로 보인다 [미확인].

### 3-5. 탄성 (p.7–8 · Table 1)

| 상 | E (GPa · 본문) | B/G (표) | G · B · ν [카드 산술 · 등방 가정] |
|---|---|---|---|
| Li₇P₁S₆ | **84.4** | 1.37 | G ≈ 35.0 · B ≈ 47.9 · ν ≈ 0.21 |
| Li₁₆P₂S₅ | 65.4 | 1.39 | G ≈ 27.0 · B ≈ 37.6 |
| Li₅P₁S₄ | 42.4 | 0.79 | G ≈ 20.1 · B ≈ 15.9 · **ν ≈ 0.055** |
| *기준* Li₇P₃S₁₁ (ref 30) | 21.9 | 2.95 | [Deng16] 카드: B 23.9 · G 8.1 → 2.95 ✓ |
| *기준* β-Li₃PS₄ (ref 30) | 29.5 | 2.04 | [Deng16] 카드: B 23.3 · G 11.4 → 2.04 ✓ |

- 산술: E = 9BG/(3B + G) 에서 B/G = r 이면 G = E(3r + 1)/(9r). Pugh 1.75 ↔ ν ≈ 0.26.
- 새 상의 E 는 **기준 값 (Deng 2016 PBE 계열) 의 2–4 배**다. 탄성 상수를 어떻게 냈는지 (변형 크기 · 이온 이완 · 함수 · 컷오프) 는 적혀 있지 않다 [미확인] — 같은 축에 놓아도 되는지 판정할 수 없다.
- Li₄P₄S₁₂ (P1) · Li₈P₂S₉ (R3m) 는 탄성 행렬이 양정치가 아니라 *"역학적으로 불안정"* (p.7) — Table 1 에 B/G 가 없다. 이 둘은 AIMD 900 K 선별은 통과했다 (0 K 역학 불안정 ↔ 900 K 동역학 안정 · 저자는 논하지 않는다).

### 3-6. 서술자 (p.8–10 · Fig. 5 · SI Fig. S4_p11 · S5–S7)

| 서술자 | 원문 | 위치 |
|---|---|---|
| 시간 평균 Li–S 사면체 부피 V · 뒤틀림 CSM | Fig. 5b 800 K · 60 ps 분포 — *"작은 요동 · 큰 부피 · 뒤틀린 사면체"* 가 낮은 Ea | p.9 · Fig. 5a–b |
| 0 K 정적 V · CSM | Ea 와 상관이 약하다 (*"noticeably weak"*) | p.8–9 · SI Fig. S6 (본문은 'Fig. S2' · 'Fig. S3' 로 부름) |
| 2 체 과잉 엔트로피 S₂ | SI 식 (1): S₂ = −2πρk_B ∫ [g ln g − g + 1] r² dr · 800 K · Li₇P₁S₆ **S₂ = −0.26** [인쇄] (가장 덜 음수 [판독 · Fig. 5c]) | p.9–10 · Fig. 5c · `eq_S01_two_body_excess_entropy.png` |
| 저주파 VDOS | Li₇P₁S₆ 300 · 500 K 에서 **선형** (2 차 Debye 꼴에서 벗어남) → *"액체 같은"* · 비교로 Li₃PS₄ · Li₇P₃S₁₁ 는 2 차 꼴 [판독] | p.10 · Fig. 5d · SI 둘째 'Figure S4' (SI p.11 · `fig_S4_p11.png`) |
| Li–Li g(r) | 12 상 · 본문 인용 없음 · Li₁₆P₂S₅ 는 결정처럼 날카로운 봉우리 [판독] | SI Fig. S7 (SI p.12) |
| van Hove 자기 상관 | 800 K · 협동 이동 | SI Fig. S5 (본문은 'Fig. S2' 로 부름) |

- Fig. 5c 에는 파란 점 11 · 빨간 점 2 가 보인다 [판독] — 12 상 + 기준 2 이면 14 점이어야 한다. Ea 축 값으로 짝을 맞추면 0.20 ×2 · 0.22 ×2 · 0.25 ×3 · 0.30 · 0.35 · 0.43 ×2 는 다 있고 **0.44 eV 점 (= Li₁₆P₂S₅) 만 없다** [판독] — 축 위 끝이 0.45 라 축 밖으로 잘린 것도 아니다 [판독]. 빠진 까닭은 [미확인]. Li₇P₁S₆ 라벨 점의 S₂ ≈ −0.26 [판독] 은 본문 −0.26 [인쇄] 과 맞는다.
- *"Olivier's study"* (p.10) = ref 39 Ding *et al.*, *Nat. Phys.* 21 (2025) 118 (마지막 저자 Olivier Delaire 의 이름으로 부름) — 그 논문의 계를 이 카드는 확인하지 않았다 [미확인].

---

## 3.5 절별 결과 — 본문 순서대로 (그림 · 표 하나씩)

### 3.5-1. 서론 (p.1–2) — 왜 Li–P–S 삼원인가

- 저자의 동기: 황화물 SE 는 LGPS (상온 12 mS/cm) · 고엔트로피 LiSiGePSBrO (32 mS/cm) 처럼 **조성을 복잡하게 하고 비싼 원소 (Ge · W · Sn) 를 넣는 쪽**으로 성능을 올려 왔고, 그 사이 도핑 없는 Li–P–S 삼원 공간의 열역학 지형은 다 그려지지 않았다는 것 [인쇄 p.1–2].
- 걸림돌은 DFT CSP 의 계산량 → MLIP 로 우회한다는 것이 이 편의 틀 (*"MLIP-SSPDC"*). 서론이 미리 내건 주장은 *"1 mS/cm 를 넘는 놓친 삼원 상"* 과 *"요동이 작은 · 크고 뒤틀린 LiS₄ 분포가 액체 같은 Li 동역학을 낳는다"* 둘이다 [인쇄 p.2]. 앞의 것은 Table 1 에서 8/12 만 맞는다 (§10-1).

### 3.5-2. 방법 (p.3–4) · Fig. 1 — 능동학습 + PSO

- 초기 앙상블: CALYPSO 무작위 삼원 구조 500 개를 DFT 한 점 계산으로 라벨 [인쇄 p.4].
- 반복: CALYPSO 무작위 구조 생성 (대칭 · 원자 거리 제한) → 앙상블 가운데 대표 DP 하나로 이완 · 에너지 평가 → 4 모형의 편차 ε_f^max (식 (1)) 로 *정확 (< 0.1) · 후보 (0.1–0.3) · 실패 (≥ 0.3 eV/Å)* 세 무리 → 후보만 DFT (VASP PBE · 1000 eV · 0.16 Å⁻¹) → 재학습 [인쇄 p.3 · `txt_p3_trust_thresholds.png` · `eq_01_model_deviation.png`].
- 학습이 끝난 뒤의 CSP (Fig. 1 아래 판): 첫 500 구조 (공간군 대칭 · 원자 거리 제한) → MLIP 이완 → PSO 세대마다 낮은 에너지 60 % 를 부모로 · 40 % 는 새 무작위 [인쇄 p.3–4]. 원자가 균형은 *"CALYPSO 의 표준 설정"* 이라며 일부러 안 걸었다 [인쇄 p.4 · `txt_p4_no_valence_iterations.png`].
- Fig. 1 도식 일부는 생성형 AI 로 그렸다고 저자가 감사의 글에 밝혔다 [인쇄 p.10 · `txt_p10_ai_schematic.png`].

### 3.5-3. Fig. 2 · Table S1–S2 (p.4–5) — DP 모형 검증

- 77 반복 · 13 816 구조 · 77 회째 정확 비율 > 98 % · 최종 모형 시험 RMSE 에너지 38 meV/atom · 힘 298 meV/Å · virial 203 meV/atom [인쇄 p.4]. Fig. 2a–b 는 그 대각선이다.
- Fig. 2c: DP 격자 Li₃PS₄ (Pnma) a 6.11 · b 7.86 · c 13.35 Å · Li₇P₃S₁₁ (P-1) a 6.18 · b 12.60 · c 12.65 Å — *"DFT 와 맞는다"* [인쇄 p.5]. 그림에서 Li₃PS₄ 의 DFT c 막대는 ≈13.5 Å 로 DP 보다 조금 길다 [판독].
- Table S1 · S2: 격자 평균 편차 1.1 % · 최대 4.4 % · Ehull MSE +10.5 · MAD ∼17 · 최대 33 meV/atom [인쇄 p.5 · `txt_p5_lattice_ehull_check.png`]. 셈은 본문 문장 (*"8 compositions"* · *"ten systems"* · *"일관된 부호"*) 과 안 맞는다 (§10-4).
- Fig. 2d–e: Li₃PS₄ 조성을 고정한 PSO 시험에서 **25 단계째** 알려진 Pnma 구조를 다시 찾았다 [인쇄 p.5] — 표적 점은 ≈ −4.7 eV/atom [판독]. 검증된 탐색은 이 한 조성뿐이다 (Li₇P₃S₁₁ 같은 큰 셀 재현 시험은 없다).

### 3.5-4. Fig. 3 · Table S3–S4 (p.5–6) — 상도와 깔때기

- 총 5 × 10⁵ 넘는 구조로 삼원 볼록 껍질을 세웠다 [인쇄 p.5]. ΔE_hull = 0 이 47 · 0–100 meV/atom 이 81 → 128 [인쇄 p.5–6 · `txt_p6_128_aimd900_22.png`] (SI Table S3 은 131 줄 · §10-3).
- 128 개 모두 900 K · 40 ps AIMD → P · S 골격이 크게 움직인 상을 빼 22 개 (Table S4) → 띠틈 > 1 eV 로 12 개 [인쇄 p.6]. 띠틈 열의 함수가 섞였을 가능성은 §10-7.
- Fig. 3b: 가장 큰 띠틈 2.78 eV 상의 PDOS — VBM 은 S, CBM 은 P–S 반결합 상태, Li 기여는 무시할 만하다 → *"산화 · 환원 한계를 정하는 것은 P–S 골격"* [인쇄 p.6]. 본문 · 캡션 모두 이 상을 'P2' 로 부르지만 Table 1 은 P-1 (§10-9).
- Fig. 3c: 12 상 구조. 저자 분류 — 고립 PS₄ (Cm-Li₇P₁S₆ · P1-Li₅P₁S₅ · R3m-Li₈P₂S₉) · PS₃ 단위 (Pnma-Li₅P₁S₄ · P2-Li₄P₁S₄) · 다량체 P₃S₁₀ (P1-Li₅P₃S₁₀) · P₃S₇ (P2-Li₅P₃S₇) · 이어진 골격 (P1-Li₄P₄S₁₂) [인쇄 p.6]. Li₁₆P₂S₅ (C2/m) 그림에는 PS 다면체가 그려져 있지 않다 [판독] — 원자가 셈 (Li₃P + Li₂S) 과 맞는다 (§3-1).

### 3.5-5. Table 1 · SI Fig. S4 (p.6–8) — 수송

- Ea · σRT 는 SI 방법의 80 ps AIMD 다섯 온도 → 아레니우스 → 300 K [인쇄 SI p.1]. Ea ± 와 온도 범위는 Fig. S4 에만 있다 (§3-1 표 · [판독]).
- 본문 서술: Li₇PS₆ · Li₅P₃S₁₀ ≈0.20 eV · 31.8 · 26.0 mS/cm · Li₂P₁S₄ · Li₄P₄S₁₂ 0.22 eV · 12.2 · 10.8 mS/cm 가 기준 Li₃PS₄ (0.38 eV) · Li₇P₃S₁₁ (0.25 eV) 보다 낫다 [인쇄 p.8 · `txt_p8_sigma_rt_gt1.png`]. 기준 값의 출처가 실험 · ML 논문으로 섞였다 (§10-5).
- Li₇P₃S₁₁ 의 빠른 전도는 협동 이동 때문인데, 새 상들은 협동 상관이 *"눈에 띄게 약하다"* (SI Fig. S5 · 본문은 'Fig. S2') → 다른 기작을 찾으러 Fig. 5 로 간다 [인쇄 p.8].

### 3.5-6. Fig. 4 (p.6–8) — 전위창 · 양극 반응 · 탄성

- (a)–(b) 0 K 창: 대부분 좁고 (Li₄PS₄ · Li₃PS₃ · Li₅PS₄ 는 1.5–1.60 V), Li₅P₃S₁₀ · Li₂PS₄ 의 산화 한계는 2.5 V 까지, Li₁₆P₂S₅ 는 0.00–0.94 V [인쇄 p.6]. 막대별 값은 §3-4 [판독].
- (c) E_rea: 산화물 양극 (특히 LiCoO₂ ≈ −500 meV/atom) 과 강하게 반응 · 새 상도 ≈ −350 · LiFePO₄ 가 가장 잘 맞고 그중 Li₇P₃S₁₁ −133 meV/atom [인쇄 p.7].
- (d) E · B · G 열지도: Li₇PS₆ E 84.4 · Li₁₆P₂S₅ 65.4 · Li₅P₁S₄ 42.4 GPa vs 기준 21.9 · 29.5 GPa [인쇄 p.7–8]. Monroe–Newman 을 들어 *"덴드라이트를 막는다"* 고 하고, 곧이어 단단함과 계면 접촉 사이의 맞바꿈을 짚은 뒤 Pugh 비로 *"대부분 연성"* 을 말한다 [인쇄 p.8]. 셈과 해석의 문제는 §10-6.

### 3.5-7. Fig. 5 · SI Fig. S4 (둘째) · S5–S7 (p.8–10) — 서술자와 *"액체 같은"* 동역학

- Fig. 5b (800 K · 60 ps · 사면체마다 시간 평균 V · CSM): Li₇P₁S₆ 는 V ≈7.3–7.7 Å³ 로 가장 크고 한데 모여 있으며 CSM 색은 진한 빨강 (≈2–4 · 덜 뒤틀림) [판독]; Li₅P₃S₁₀ · Li₂P₁S₄ · Li₄P₄S₁₂ 는 V ≈6–6.5 Å³ 로 작지만 CSM 이 큰 흰색 (≈8–10) [판독]; Li₁₆P₂S₅ 는 V 분포가 ≈4–8.5 Å³ 로 가장 넓다 [판독]. 저자 해석은 *"부피와 뒤틀림의 맞바꿈 + 분포가 좁을수록 낮은 Ea"* [인쇄 p.9]. Li₇P₁S₆ 를 *"적당히 뒤틀린"* 상이라 부르지만 그림의 CSM 은 12 상 중 낮은 쪽이다 [판독] — '뒤틀림이 Ea 를 낮춘다' 는 서론 · 초록 문장과 한 상 안에서 엇갈린다.
- SI Fig. S6 (0 K 정적 V · CSM ↔ Ea): 예측 경향이 없다 [인쇄 p.9 · `txt_p9_static_0K_descriptor.png`].
- Fig. 5c (S₂ ↔ Ea · 800 K): 덜 음수인 S₂ ↔ 낮은 Ea, Li₇P₁S₆ S₂ = −0.26 [인쇄 p.10]. 점 13 개 · 0.44 eV (Li₁₆P₂S₅) 점이 없다 [판독 · §3-6].
- Fig. 5d · SI 둘째 Fig. S4: Li₇P₁S₆ 300 · 500 K 저주파 VDOS 가 선형 (VDOS ∝ ω) 에 맞고 2 차 (Debye) 에서 벗어난다 → *"순간 정규 모드 · 액체 같은"* [인쇄 p.10]. 맞춤 구간은 0–6 meV [판독]. 같은 AIMD 의 Li 확산 자체가 크면 저주파 VDOS 에 확산 성분 (ω → 0 에서 0 이 아닌 값) 이 섞이는데 그 분리 여부는 적혀 있지 않다 [미확인] — 그림의 500 K 곡선은 0 meV 에서 ≈1 로 0 이 아니다 [판독].
- SI Fig. S7 (Li–Li g(r)) 은 본문에서 인용하지 않는다.

### 3.5-8. 결론 (p.10)

- 다시 적은 주장: 128 상 *"볼록 껍질 위"* (실제 47 + 81 · §10-2) · 12 상 · Li₇P₁S₆ · Li₅P₃S₁₀ 의 빠른 전도 · 높은 E 와 *"우수한 소성"* · 시간 평균 서술자 · 비 Debye 선형 VDOS [인쇄 p.10]. 새로 더한 증거는 없다.

---

## 4. DFT/계산 방법 ★

- **DFT 라벨 (p.3)**: VASP · PAW · **PBE** · ENCUT **1000 eV** · k 간격 0.16 Å⁻¹ · 스핀 · 분산 보정 언급 없음. 격자 대조 (Table S1) · Ehull (Table S2) 도 이 설정으로 보인다 [미확인 · 명시 없음].
- **DP-GEN (p.3–4)**: DeePMD-kit · se_e2_a · rcut 7 Å · 모형 4 개 · 모형 편차 문턱 0.1 / 0.3 eV/Å · 조성 LiₓP_yS_z (1≤x≤20 · 1≤y≤10 · 1≤z≤20) · **원자가 균형 제약 없음 (명시 · `txt_p4_no_valence_iterations.png`)** · 77 반복.
- **CSP (p.3–4)**: CALYPSO PSO 60 % / 무작위 40 % · DP 로 이완 → 상도 (Fig. 3a) → 후보 DFT 재이완.
- **상도 기준 에너지**: Fig. 2a 의 에너지 축 −1.8…−0.1 eV/atom · Fig. 2d 는 −4.7 eV/atom 근처 — 둘이 다른 기준 (형성 에너지 대 전 에너지) 인데 적혀 있지 않다 [판독 · 미확인].
- **AIMD (SI p.1 · `txt_si_p1_aimd_methods.png`)**: NVT · Nosé–Hoover · 2 fs · **80 ps (40,000 스텝)** · ENCUT 400 eV · **Γ 점만** · 스핀 없음 · MSD → D → 아레니우스 → 300 K 외삽 · Nernst–Einstein (Haven 언급 없음 [미확인]). 본문의 선별 AIMD 는 **900 K · 40 ps** (p.6) · Fig. 5b 서술자는 **800 K · 60 ps** · SI Fig. S5 궤적 길이 ≈50–75 ps [판독] — 길이가 셋이다. 셀 크기 · 원자 수 · 시드 수 · MSD 창은 적혀 있지 않다 [미확인].
- **HSE06 (Table 1)**: 설정 없음. Table S4 의 띠틈 열은 함수가 적혀 있지 않고 절반이 HSE 값과 ≈0.5–0.6 eV 어긋난다 (§10-7).
- **탄성 · 전위창 · 반응 에너지**: 설정 없음 [미확인].
- **무질서 처리**: 해당 없음 (CSP 가 낸 질서 구조).

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| `Fig. 1` | DP-GEN × CALYPSO 흐름도 (일부 생성형 AI 도식 · 저자 밝힘) | 흐름 그림 양식만 |
| `Fig. 2` | (a) 에너지 (b) 힘 DP 대 DFT 대각선 (c) Li₃PS₄ · Li₇P₃S₁₁ 격자 상수 막대 (d) Li₃PS₄ (Pnma) PSO 탐색 에너지 진행 — 25 단계째 표적 (빨간 별) (e) Li₃PS₄ 구조 | (a) · (d) 에너지 축 기준이 다르다 [판독] |
| `Fig. 3` | (a) Li–P–S 삼원 상도 · 볼록 껍질 (색 = ΔE_hull 0–≈100 meV/atom [판독]) (b) 'Li₈P₂S₉ (P2)' PDOS (2.78 eV 상 · 표는 P-1) (c) 12 상 결정 구조 | 128 개 점 위치 · Li₁₆P₂S₅ 그림에 PS₄ 사면체가 없다 [판독] (§3-1 원자가 셈과 맞음) |
| `Fig. 4` | (a) Li₇P₁S₆ grand-potential 상도 *"0.53 V"* (b) 12 상 전위창 막대 (c) 양극 셋과 E_rea (캡션 'Erec') (d) E · B · G 열지도 (Li₄P₄S₁₂ · Li₈P₂S₉ R3m 은 '역학 불안정') | (a) ↔ (b) 0.53 / 0.61 V 불일치 [판독] |
| `Fig. 5` | (a) 사면체 도식 (b) 800 K V · CSM 분포 (c) S₂ ↔ Ea (d) Li₇P₁S₆ 저주파 VDOS 선형 · 2 차 맞춤 | 점 13 개 [판독] · §3-6 |
| `Table 1` | 12 상 + 기준 2 의 Ea · σRT · HSE Eg · B/G | 정본 값 (§3-1) |
| `SI Fig. S1` | 13,816 구조 조성 분포 | — |
| `SI Fig. S2` | virial 대각선 (본문은 'Fig. S1' 로 부름) | — |
| `SI Fig. S3` | 12 상 PDOS (본문은 'Fig. S1') | — |
| `SI Fig. S4` (SI p.9) | 12 상 아레니우스 · Ea ± | ⭐ 오차막대 출처 (§3-1) |
| `SI Fig. S4` (SI p.11 · 둘째) | Li₃P₁S₄ · Li₇P₃S₁₁ 저주파 VDOS 맞춤 | 번호 중복 |
| `SI Fig. S5` | van Hove · 800 K (본문 'Fig. S2') | — |
| `SI Fig. S6` | 0 K V · CSM ↔ Ea (본문 'Fig. S3') | 정적 서술자 약한 상관 |
| `SI Fig. S7` | 12 상 Li–Li g(r) (본문 인용 없음) | — |
| `SI Table S1–S4` | 격자 · Ehull 대조 · 131 상 목록 · 22 상 목록 | §10-3 · §10-4 의 근거 |

**직접 본 크롭**: 43 장 전부 (자르면서 하나씩 열어 확인 · 다시 자른 것 7 (표 다섯 tab_1 · tab_S1–S4 + 그림 둘 fig_S2 · fig_S6) · 손 크롭 22 (문단 20 · 식 2)). **12-18 카드 고침 때 손 크롭 22 장을 다시 다 열어 보고 8 장을 다시 잘랐다** (같은 200 dpi · 식은 300 dpi · `figures.json` 의 `recrop`): `txt_p5_lattice_ehull_check` (+10.5 에서 끊겨 MAD ∼17 · 최대 33 · '부호 일관' 이 빠졌다 → 5 쪽 오른단 첫 다섯 줄까지 이어 붙임) · `txt_p6_128_aimd900_22` (5 쪽 끝 *"we identified 47"* 를 위에 이어 붙임) · `eq_01_model_deviation` (윗줄 글자 조각 걸림) · `txt_p6_esw_li16p2s5` · `txt_p8_sigma_rt_gt1` · `txt_p10_ai_schematic` (문장 첫머리 잘림) · `txt_p8_modulus_monroe_newman` · `txt_p9_static_0K_descriptor` (문장 끝 잘림).

**값을 그림에서 읽은 것 ([판독] · 전부 이 표지를 달았다)**: ① SI 첫째 Fig. S4 (SI p.9) 의 Ea ± 12 개와 아레니우스 온도 범위 — '고른 의도 대조' 표 · §3-1 표 마지막에서 둘째 열 · §3-1 아래 오차 외삽 · 홉 수 문단 · §7 표 · ② Fig. 2a / 2d 에너지 축 (§4) · ③ Fig. 3a 색 막대 · Fig. 3c 구조 모양 (§5) · ④ Fig. 4a 0.53 V · Fig. 4b 막대 라벨 (§3-4 — 글 층에도 있는 Li₇P₃S₁₁ 2.28–2.31 · Li₁₆P₂S₅ 0.00–0.94 · '1.5–1.60' · '2.5 V' 는 [인쇄]) · ⑤ Fig. 5b 부피 · CSM 분포 · Fig. 5c 점 수 · 빠진 0.44 eV 점 · S₂ 위치 · Fig. 5d 주파수 구간 (§3-6 · §3.5) · ⑥ SI 둘째 Fig. S4 · Fig. S5 궤적 길이 · Fig. S7. E_rea 의 −500 · −350 · −133 은 본문 글 [인쇄] 이다 (종전 −350 의 [판독] 은 고침). 표 값은 PDF 글 층에서 읽었다 (Table S3 은 131 줄을 스크립트로 파싱).

## 6. Post-processing ★

- **MSD → D → Ea**: AIMD 고온 다섯 점 아레니우스 [판독 · Fig. S4 패널마다 5 점] · 300 K 외삽 (SI p.1 · Fig. S4) — MSD 맞춤 창 · 시간원점 평균 여부 [미확인].
- **사면체 V · CSM**: 시간 평균 (800 K · 60 ps) 과 0 K 정적을 나눠 견줌 · CSM 정의는 ref 36 (Waroquiers 2020 · 산화물 배위 환경 통계) 을 따름 [미확인 · 식 없음].
- **S₂**: SI 식 (1) · ρ = Li 수밀도 [인쇄 · SI p.1] · g(r) 은 'RDF' 로만 적혔다 — Li–Li 로 보인다 (SI Fig. S7 이 Li–Li) [미확인].
- **VDOS**: 속도 자기 상관의 푸리에 변환 [인쇄 · p.10 · `txt_p10_vdos_linear.png`] · 저주파 (0–6 meV [판독]) 구간에 선형 · 2 차 맞춤.
- **Pugh 비**: B/G · 문턱 1.75 (ref 32 — 이 인용은 BiFeO₃ 탄성 논문 · Pugh 원전 아님 · §10-6).

## 7. 우리 DFT 대비 (comp1 / modelc) → `litdb/our_dft_baseline.md`

| 항목 | [Guan26LiPS] | 우리 | 차이 · 판정 |
|---|---|---|---|
| 계 | Li–P–S 삼원 (Cl 없음) · CSP 질서 구조 | argyrodite Li₆PS₅Cl / modelc (F-43m · Cl-rich) | **다른 계** — Li₇PS₆ 은 argyrodite 의 Cl 없는 모체 조성이지만 이 논문의 Cm 상이 알려진 Li₇PS₆ 상의 왜곡판인지 새 상인지 [미확인] |
| 수송 | AIMD (PBE · Γ · 400 eV) 500–1400 K [판독 · Fig. S4] → 300 K 외삽 · Ea ±8–72 meV [판독] | UMA-s-1p1 · 600/800/1000 K · 멀티시드 (`our_dft_baseline.md` · 정본 원장) | **비교하지 않는다.** 우리 쪽도 절대값 비인용 (상대 차이 정책) |
| 띠틈 | HSE06 (설정 없음) | PBE fixed-occupation nscf (`canonical_registry.json`) | 함수가 다르다 — 수치 대조 금지 |
| 전위창 | 0 K grand-potential 류 (설정 없음) | 우리 ESW — `our_dft_baseline.md` ESW 절 | 계가 달라 수치 대조 아님 · 같은 잣대 계열로 보일 뿐 [미확인] |
| 탄성 | E · B/G (방법 없음) | comp1 relaxed-ion E_VRH · EOS B₀ (`canonical_registry.json`) | 방법 미기재 → 같은 축에 놓지 않는다 |

## 8. 적용 인사이트

- ① **원자가 균형 없이 훑은 CSP 결과는 원자가 셈으로 먼저 거른다** — 이 논문의 최종 12 상에는 P³⁺ (Li₅P₁S₄ · Li₃P₁S₃ · Li₅P₃S₇) · P⁴⁺ (Li₄P₁S₄) · P⁶⁺ (Li₂P₁S₄) · P³⁻ 가 든 Li₃P + Li₂S 혼합 조성 (Li₁₆P₂S₅) 이 섞여 있다 [카드 산술]. *"새 상"* 이라는 말 앞에 이 셈 한 줄을 둔다.
- ② **선별 AIMD 의 관측창을 숫자로 적는다** — 900 K · 40 ps 는 장벽 ≈0.4 eV 안팎의 분해만 본다 (§3-2) · Ea 0.44 eV 상은 그 창에서 Li 하나당 ≈1 번 뛴다 (§3-1). 우리 카드 규율 (홉 수 검산 · 관측창 한 줄) 을 문헌에 대 보는 사례.
- ③ **0 K 정적 서술자 (V · CSM) 는 Ea 와 상관이 약하고 시간 평균이 낫다**는 주장은 우리 BVSE · 채널 지표 (정적) 서술에 단 반론으로 쓸 수 있다 — 단 이 논문의 점은 12 개 · 오차막대 큼 · 상관 계수 미보고 [미확인].
- ④ **DP 힘 RMSE 298 meV/Å 모형은 구조 탐색에만 쓰고 수송은 AIMD 로 다시 쟀다** — 능동학습 모형의 쓰임새를 나눈 꼴 (값이 아니라 꼴).

## 9. 인용 가능 문장

- "An active-learning deep potential (DP-GEN) coupled with particle-swarm crystal structure prediction (CALYPSO) was used to map the Li–P–S ternary space without a charge-balance constraint, yielding 47 hull and 81 near-hull phases [Guan26LiPS]." — 방법 소개로만.
- "In that screening, time-averaged rather than static Li–S polyhedral descriptors were reported to correlate with AIMD activation energies [Guan26LiPS]." — 주장 소개로만. σRT · E 숫자를 붙이지 않는다.

## 10. 주의 / 한계 · 비판 ★

1. **"1 mS/cm 넘음"** — 초록 (p.1) *"most of these screened structures deliver ionic conductivities larger than 1 mS cm⁻¹"* · p.8 *"the screened candidates deliver room-temperature ionic conductivities larger than 1 mS cm⁻¹"* (`txt_p8_sigma_rt_gt1.png`). Table 1: 12 개 중 8 개만 > 1 · Li₈P₂S₉ (P-1) 0.49 · Li₅P₃S₇ 0.83 · Li₁₆P₂S₅ 0.05 · Li₃P₁S₃ 0.03. p.8 문장은 틀렸고 초록의 'most' 는 8/12 다.
2. **"128 개가 볼록 껍질 위"** — 초록 (*"128 uncharted phases on the thermodynamic convex hulls"*) · 결론 (p.10 · `txt_p10_conclusion_128_on_hull.png`). 본문 p.6 은 47 안정 + 81 준안정 (0–0.1 eV/atom) 이라고 스스로 나눴다. 또 *"uncharted"* 라 했지만 Li₇PS₆ · Li₃PS₄ 조성 계열은 잘 알려진 상이다 (litdb `muy2025_li7ps6_dopant_engineering_conductivity` · `thakur2026_ht_fast_li_conductors_first_principles`).
3. **SI Table S3 (SI p.2–5)** — 131 줄 (Ehull 0 이 47 · 0 < E < 0.1 이 84) 로 본문 81 과 3 개 차 [카드 산술]. σ900K 열은 본문 설명 없음. **121–131 줄 σ900K 가 1–11 줄과 똑같다** (1132.01 · 1811.19 · 1627.71 · 1754.79 · 2997.28 · 2695.69 · 1919.09 · 988.55 · 1504.38 · 953.06 · 1619.95) → 복사 오류로 보인다. 이상한 줄: Li₉P₂S₄ (공간군 'NULL(0)' · MSD Li 0 · P 0 · S 50.71 · σ 953.06) · Li₈P₈S₉ ('NULL(0)' · σ 1.48 · MSD Li 0) · Li₈P₁S₃ (Pm · σ 0.00) · Ehull 0 인데 원자가가 크게 안 맞는 Li₅P₉S₈ · Li₁₁P₈S₈ · Li₁₇P₄S₁₆ [미확인]. **최종 12 상 가운데 6 개 (Li₅P₃S₁₀ · Li₄P₄S₁₂ · Li₅P₁S₅ · Li₅P₁S₄ · Li₃P₁S₃ · Li₅P₃S₇) 는 Table S3 에 그 식으로 없다** · Li₄P₁S₄ 는 P2₁ (Ehull 0.098) 로만 있고 Table S4 는 P2 (0.02).
4. **격자 · Ehull 대조의 셈 (p.5 · `txt_p5_lattice_ehull_check.png`)** — 본문은 *"8 compositions"* · *"ten systems"* · *"nine of ten < 3 %"* · *"seven < 2 %"*. Table S1 은 **12 줄** · 계별 최대 편차 2.89 · 4.42 · 1.8 · 0.72 · 0.16 · 0.6 · 1.72 · 0.87 · 0.92 · 0.52 · 0.54 · 0.78 % → **11/12 < 3 % · 10/12 < 2 %** · 평균 |편차| 1.06 % (✓ 1.1) · 최대 4.42 % (✓) [카드 산술]. Table S2 (14 줄 · 기준 Li₃PS₄ · Li₇P₃S₁₁ 포함): MSE +10.5 · MAD 16.6 · 최대 |33| 는 **14 줄 전부로만 재현**되고 (본문은 '8 compositions'), 새 상 12 줄만으로는 MSE 13.0 · MAD 18.5 [카드 산술]. 음수 편차가 둘 (Li₃PS₄ −10 · Li₄P₁S₄ −33 = 최대) 이라 *"부호가 일관"* 이라는 서술도 틀렸다.
5. **기준 물질의 출처 혼합** — Li₃PS₄ Ea 0.38 eV = ref 27 (Kudu 2022 · 볼밀 Li₃PS₄ **실험**) · Li₇P₃S₁₁ 0.25 eV = ref 28 (Maevskiy 2025 · **ML 퍼텐셜 논문**) · 새 상 = 자체 AIMD 고온 외삽. 세 종류를 한 표에서 *"기준보다 낫다"* (p.8) 로 견줬다.
6. **역학 해석** — (i) *"majority exceed 1.75"* (p.8 · `txt_p8_pugh_plastic_claim.png`): B/G 가 있는 10 개 중 넘는 것은 Li₅P₃S₁₀ 2.29 · Li₅P₁S₅ 2.02 · Li₄P₁S₄ 2.61 · Li₅P₃S₇ 1.91 · Li₃P₁S₃ 1.83 의 **5 개** (절반). (ii) Pugh 비로 *"excellent plastic deformability"* 를 주장했지만 소성 · 항복 · 경도는 계산하지 않았다 — Pugh 비는 탄성 비다. (iii) Pugh 문턱 출처 ref 32 는 BiFeO₃ 탄성 논문 (Dong 2013) 이다. (iv) Monroe–Newman 기준 (전단 탄성률 기준) 을 **영률 E** 로 불렀다 (p.8 · `txt_p8_modulus_monroe_newman.png`). (v) 탄성 계산법이 없다. (vi) Li₅P₁S₄ 의 B/G 0.79 는 ν ≈ 0.055 [카드 산술] — 매우 드문 값인데 검토 없음.
7. **띠틈 두 벌** — Table S4 의 띠틈 열 (함수 미기재) 은 절반이 Table 1 HSE 와 ≤0.04 eV 로 맞고 (Li₃P₁S₃ 2.43/2.41 · Li₅P₃S₇ 2.56/2.56 · Li₄P₄S₁₂ 1.81/1.77 · Li₅P₃S₁₀ 2.38/2.37 · Li₅P₁S₅ 2.35/2.33 · Li₅P₁S₄ 1.5/1.48), 절반은 ≈0.5–0.6 eV 낮다 (Li₇P₁S₆ 1.23/2.22 · Li₈P₂S₉ R3m 1.39/1.97 · P-1 2.2/2.78 · Li₁₆P₂S₅ 1.44/1.98 · Li₂P₁S₄ 1.74/2.32 · Li₄P₁S₄ 1.35/2.09) — 한 열에 PBE 와 HSE 가 섞였을 가능성 [미확인]. 선별 문턱 'Eg > 1 eV' 가 어느 함수였는지에 따라 22 → 12 결과가 달라질 수 있다. Table S4 의 Li₉P₂S₂ 는 Ehull 0 · 띠틈 0.
8. **AIMD 길이 · 조건 셋** — 선별 900 K 40 ps (p.6) · 서술자 800 K 60 ps (p.9) · SI 방법 80 ps (SI p.1) · Fig. S5 ≈50–75 ps [판독]. 셀 크기 · 시드 · MSD 창 · Haven 비 미기재. Γ 점 · 400 eV 는 라벨 (1000 eV · 0.16 Å⁻¹) 보다 훨씬 거칠다.
9. **번호 · 표기** — 본문의 SI 인용: virial 'Fig. S1' (실제 S2) · PDOS 'Fig. S1' (S3) · 협동 이동 'Fig. S2' (S5) · 0 K V/CSM 'Fig. S3' (S6) · SI 에 'Figure S4' 가 둘 (p.9 아레니우스 · p.11 VDOS) · S7 은 본문 인용 없음. 2.78 eV 상을 p.6 에서 'Li₈P₂S₉ (P2)' (표는 P-1). Fig. 4a 0.53 V ↔ Fig. 4b 0.61 V. 'Erec' ↔ 'Erea'. 'Olivier's study' (성이 아니라 이름).
10. **자료 공개 (p.10 · `txt_p10_data_availability.png`)** — SI 만. p.4 는 *"this work provides a … first-principles calculation database for the Li–P–S system"* 이라 했지만 DP 모형 · 13,816 구조 · 128 상 CIF 의 저장소가 없다. 재현 · 재사용 불가.

## 11. DFT 대 DEM 나눔 · 자세한 분석 — 우리 계획에 무엇을 주나

**DFT 축 (본체)** — 이 편의 모든 계산. SE 축 `INDEX.md` · `comparison_vs_ours.md` (**축 A 수송 · 축 C 탄성 각 한 줄** · 수치 대조 없음). 축 B (산화 안정성) 에는 줄을 두지 않았다 — 이 편의 전위창 (§3-4) 은 Cl 없는 Li–P–S 가상 상의 0 K 값이고, 계산 설정이 없고, 칸 값 대부분이 Fig. 4b 판독이라 우리 LPSCl 산화 onset 과 같은 표에 놓을 근거가 없다. 전위창은 이 카드 §3-4 에만 둔다.

**DEM 축 (한 항목만)** — `comparison_vs_ours_DEM.md` §A 에 **"문헌 DFT 값 · DEM 입력 아님"**: 가상 상 (Li₇P₁S₆ 등) 의 단결정 0 K 탄성 (E 42–84 GPa · B/G) 과 *"소성이 좋다"* 는 해석 문장. 이유 넷 — (i) 실재가 확인 안 된 계산 상이다 (합성 0) (ii) 탄성 계산법 미기재 (iii) Pugh 비는 탄성 비로 소성 · 항복 · 접촉 변형을 주지 않는다 (iv) LPSCl 이 아니다.

정독 지시서 (READING_BRIEF §3) 의 이름 순서대로:

| 이름 | 주는 것 / 못 주는 것 |
|---|---|
| 단계 0–7 (DEM 압축 · 계면 · 수송 사슬) | **없음.** 입자 · 압력 · 기공률 · 접촉이 없다. 수송 단계에 넣을 계수도 없다 (다른 계 · 외삽 Ea) |
| 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 | **없음 (흐름 밖).** 소성 · 연화 · 계면 강도 계산이 없다. B/G 는 소성 지표가 아니다 |
| 단위 시험 U0–U6 · 조건 R1–R7 | **없음** |
| 랩 기준 (순수 SE 기공률 · LPSCl 진밀도) | 나란히 놓을 숫자 없음 (밀도 미보고) |
| 우리 DEM · MPM 입력 (연화 E · P_y · MPM E/σ_y — `comparison_vs_ours_DEM.md` 머리) | 견줄 자리 없음 — 가상 상 단결정 탄성 |
| 결과 전 대조 항목 | **방법 쪽 경고 하나** — 탄성 수치를 문헌에서 가져올 때 계산법 (변형 · 이온 이완 · 함수) 이 적혀 있는지 먼저 본다. 이 논문의 E 는 같은 계열 기준 값의 2–4 배인데 방법이 없다 (§3-5) |

## 12. 🔗 관련 카드

- `papers/kim2025_csp_metastable_edge_sharing_sse.md` [Kim25CSP] — MTP + USPEX 능동학습 CSP · 같은 꼴의 다른 도구 (준안정 상 수송)
- `papers/deng2016_elastic_superionic_electrolytes_dft.md` (본문 ref 30 · 기준 탄성값 확인 ✓)
- `papers/zhu2015_esw_grand_potential_origin.md` (본문 ref 29 · 전위창 방법 계열)
- `papers/muy2025_li7ps6_dopant_engineering_conductivity.md` · `papers/thakur2026_ht_fast_li_conductors_first_principles.md` (Li₇PS₆ · 기존 상)
- `papers/he2018_statistical_variances_diffusional_aimd.md` (짧은 AIMD 의 통계 · §10-8 맥락)
- `papers/ko2025_lgps_isovalent_cation_substitution_paddlewheel_mlmd.md` (같은 날 카드 · MLIP 수송 서술의 외삽 문제)

정독 출력: `_curation/reading/batch_212.tsv` · `batch_212_findings.md`.

## 13. 남은 [미확인]

- 탄성 · HSE06 · 전위창 · 반응 에너지 계산 설정 · Table S4 띠틈 열의 함수.
- AIMD 셀 크기 · 원자 수 · 시드 · MSD 창 · Haven 비.
- Table S3 131 줄 대 본문 128 의 차 · 121–131 줄 σ900K 복사 · 최종 12 상 중 6 개가 Table S3 에 없는 이유.
- Fig. 5c 에서 Li₁₆P₂S₅ (0.44 eV) 점이 빠진 까닭 · Fig. 2a 와 2d 의 에너지 기준.
- Cm-Li₇P₁S₆ 와 알려진 Li₇PS₆ 상의 관계 · Li₂P₁S₄ 의 S–S 결합 여부.
- ref 39 (Ding 2025 *Nat. Phys.*) 가 다룬 계.

## 🗨️ Q&A 로그

**Q. (2026-12-18 · 카드 고침 때 심음) Li₇P₁S₆ 31.8 mS/cm 를 발표에 '새 초이온 전도체' 로 쓸 수 있나?**
A. 아니다. ① 값은 600–1000 K [판독] 80 ps AIMD 다섯 점을 300 K 로 외삽한 것이고 (SI p.1), Ea 203.6 ± 27.1 meV [판독] 만으로도 σRT 는 ≈×1.9 배 흔들린다 [카드 산술 · §3-1]. ② 합성 · 측정 0. ③ 원자가로 세면 Li₃PS₄ + 2Li₂S 조성이고, Cm 상이 알려진 Li₇PS₆ 상의 왜곡판인지는 확인되지 않았다 [미확인]. 쓴다면 *"MLIP-CSP 로 찾은 가상 상의 AIMD 외삽값"* 이라고 출처 꼴을 함께 적는다 (§9).

**Q. *"Pugh 비 > 1.75 = 소성이 좋다"* 를 우리 DEM 의 연성 · 항복 가정의 문헌 근거로 쓸 수 있나?**
A. 아니다. B/G 는 탄성 비이고 이 논문은 소성 · 항복 · 경도를 계산하지 않았다 (§10-6). 셈도 틀렸다 — B/G 가 있는 10 상 중 5 상만 1.75 를 넘는다 [인쇄 Table 1 · 카드 셈]. 탄성 계산법이 없고 E 는 같은 계열 기준 값의 2–4 배다 (§3-5). `comparison_vs_ours_DEM.md` §A 에 '문헌 DFT 값 · DEM 입력 아님' 으로만 두었다.

**Q. '0 K 정적 서술자는 안 맞고 시간 평균이 맞는다' 를 우리 BVSE · 채널 지표에 대한 반론으로 써도 되나?**
A. 방향 제시로만. 점이 12 개 (Fig. 5c 는 0.44 eV 점이 빠져 11 + 기준 2 [판독]) 이고 상관 계수 · 오차가 없다. 게다가 Fig. 5b 에서 Ea 가 가장 낮은 Li₇P₁S₆ 는 CSM 이 낮은 쪽 (덜 뒤틀림) [판독] 이라 *"뒤틀림이 Ea 를 낮춘다"* 는 문장과 한 상 안에서 엇갈린다. 꼴 (시간 평균 vs 정적) 은 가져갈 만하지만 숫자 근거로는 약하다 (§8-③ · §3.5-7).

**Q. 이 DP 모형이나 13 816 구조 DFT 자료를 받아 우리 계산에 쓸 수 있나?**
A. 없다. Data availability 는 SI 만 가리키고 (p.10 · `txt_p10_data_availability.png`) 모형 · 자료 · CIF 저장소가 없다 (§10-10). 힘 RMSE 298 meV/Å 라 MD 용이 아니고, 저자도 수송은 AIMD 로 다시 쟀다 (§3-3).

**Q. Li₁₆P₂S₅ (0.00–0.94 V) 는 Li 금속에 안정한 SE 후보인가?**
A. 이 논문만으로는 아니다. 원자가로 세면 2Li₃P + 5Li₂S 혼합 조성 (P³⁻) [카드 산술] 이고, Fig. 3c 구조에 PS₄ 다면체가 없다 [판독]. 12 상 중 Ea 가 가장 높고 (0.44 eV) σRT 는 0.05 mS/cm [인쇄 Table 1] 다. 낮은 창은 Li₃P · Li₂S 가 Li 와 평형이라는 데서 오는 자연스러운 결과다 (§3-4).

## 용어집

| 용어 | 뜻 | 이 논문에서 |
|---|---|---|
| **DP-GEN** | DeePMD 퍼텐셜을 능동학습으로 키우는 순환 (탐색 → 편차로 고르기 → DFT 라벨 → 재학습) | 77 반복 · 13 816 라벨 |
| **se_e2_a** | DeePMD 의 매끈한 2 체 서술자 (거리 + 각 정보) | rcut 7 Å · 0.5 Å 부터 매끈 |
| **모형 편차 ε_f^max** | 씨앗이 다른 모형들의 원자 힘 표준편차의 최대값 — DFT 를 돌릴 구조를 고르는 잣대 | 식 (1) · 문턱 0.1 / 0.3 eV/Å |
| **CALYPSO · PSO** | 입자 떼 최적화 (particle swarm) 기반 결정 구조 예측 코드 | 부모 60 % · 무작위 40 % |
| **볼록 껍질 · ΔE_hull** | 조성 공간의 최저 형성 에너지 면과 그 위로 뜬 거리 | 0 = 47 상 · < 100 meV/atom = 81 상 |
| **아레니우스 외삽** | 고온 D(T) 의 ln D ↔ 1/T 직선을 300 K 까지 늘이는 것 | Ea · σRT 의 출처 (SI Fig. S4) |
| **Nernst–Einstein** | D 에서 σ 를 내는 식 (Haven 비 = 1 가정) | Haven 언급 없음 |
| **HSE06** | 혼성 함수 — PBE 보다 띠틈이 커진다 | Table 1 Eg |
| **grand-potential 전위창** | Li 화학 퍼텐셜 (= 전위) 을 바꿔 가며 분해 안 되는 구간을 찾는 0 K 열역학 창 | Fig. 4a–b |
| **E_rea** | SE–양극 혼합 반응의 최저 반응 에너지 (meV/atom) | Fig. 4c (캡션 'Erec') |
| **Pugh 비 B/G** | 부피 탄성률 / 전단 탄성률 — 1.75 위를 '연성' 으로 부르는 경험 문턱 | 탄성 비이지 소성 계산이 아니다 |
| **Monroe–Newman 기준** | 고체 전해질 **전단** 탄성률이 Li 의 약 2 배면 덴드라이트를 막는다는 선형 안정성 기준 | 본문은 영률 E 로 인용 |
| **CSM** | 실제 다면체가 이상 대칭 다면체에서 벗어난 정도 (0 = 완전 대칭) | Fig. 5b 색 |
| **2 체 과잉 엔트로피 S₂** | g(r) 로 낸 짝 상관 엔트로피 — 덜 음수일수록 무질서 | SI 식 (1) · Fig. 5c |
| **VDOS** | 속도 자기 상관의 푸리에 변환 = 진동 상태 밀도 | 저주파 선형 → '액체 같은' |
| **van Hove 자기 상관 G_s(r,t)** | 시각 t 에 같은 입자가 처음 자리에서 r 만큼 떨어져 있을 확률 | SI Fig. S5 (협동 이동) |
