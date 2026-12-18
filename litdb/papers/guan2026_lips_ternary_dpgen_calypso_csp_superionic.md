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
| (암묵) 우리 SE 축에 쓸 값 | **일부 · 상대값만** | Ea · σRT · 띠틈 · 전위창 · 탄성 (Table 1 · Fig. S4 · Fig. 4) 은 다 있다. 다만 Ea 오차 ±8–72 meV (Fig. S4) 와 고온 외삽 · 기준 물질의 출처 혼합 (§10-5) 때문에 **같은 계산 안 순위로만** 읽을 수 있다 |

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

| 상 (공간군) | Ea (eV) | σRT (mS/cm) | HSE06 Eg (eV) | B/G | Fig. S4 Ea ± (meV · 온도) | 원자가 셈 [카드 산술] |
|---|---|---|---|---|---|---|
| Li₇P₁S₆ (Cm) | 0.20 | **31.8** | 2.22 | 1.37 | 203.6 ± 27.1 (600–1000 K) | Li₃PS₄ + 2Li₂S (P⁵⁺) |
| Li₅P₃S₁₀ (P1) | 0.20 | **26.0** | 2.37 | 2.29 | 203.1 ± 29.4 (700–1100 K) | P⁵⁺ |
| Li₂P₁S₄ (P-1) | 0.22 | 12.21 | 2.32 | 1.69 | 228.3 ± 20.9 | **P⁶⁺ 가 필요** → S–S 결합 있어야 [미확인] |
| Li₄P₄S₁₂ (P1) | 0.22 | 10.85 | 1.77 | — (역학 불안정) | 215.3 ± 27.9 (500–1000 K) | = LiPS₃ (P⁵⁺) |
| Li₅P₁S₅ (P1) | 0.25 | 10.47 | 2.33 | 2.02 | 251.4 ± 15.7 | Li₃PS₄ + Li₂S |
| Li₅P₁S₄ (Pnma) | 0.25 | 8.64 | 1.48 | **0.79** | 253.2 ± 8.0 | P³⁺ (티오아인산) |
| Li₈P₂S₉ (R3m) | 0.25 | 8.3 | 1.97 | — (역학 불안정) | 250.8 ± 23.1 | 2Li₃PS₄ + Li₂S |
| Li₄P₁S₄ (P2) | 0.30 | 1.2 | 2.09 | 2.61 | 299.1 ± 43.7 | P⁴⁺ |
| Li₈P₂S₉ (P-1) | 0.35 | **0.49** | 2.78 | 1.65 | 355.8 ± 26.5 | 2Li₃PS₄ + Li₂S |
| Li₅P₃S₇ (P2) | 0.43 | **0.83** | 2.56 | 1.91 | 431.3 ± 43.7 (≈900–1300 K) | P³⁺ |
| Li₁₆P₂S₅ (C2/m) | 0.44 | **0.05** | 1.98 | 1.39 | 448.4 ± 25.0 | **2Li₃P + 5Li₂S** (P³⁻) |
| Li₃P₁S₃ (P2) | 0.43 | **0.03** | 2.41 | 1.83 | 432.0 ± 71.9 (1000–1400 K) | P³⁺ |
| *기준* Li₃P₁S₄ (Pnma) | 0.38 (ref 27 · 실험) | 0.1 | 2.43 | 2.04 | — | P⁵⁺ |
| *기준* Li₇P₃S₁₁ (P-1) | 0.25 (ref 28 · ML 논문) | 7.9 | 2.55 | 2.95 | — | P⁵⁺ |

- p.6 본문은 2.78 eV 상을 **"Li₈P₂S₉ (P2)"** 로 부른다 — 표는 P-1 (§10-9).
- Fig. S4 Ea 는 표의 반올림 값과 맞는다 (예: 203.6 → 0.20). **Ea 오차 ±27 meV 를 ≈770 K 에서 300 K 로 외삽하면 σRT 는 ≈×1.9 배 흔들린다** [카드 산술: 0.027 × (1/kT₃₀₀ − 1/kT₇₇₀) ≈ 0.64 → e^0.64]. Li₃P₁S₃ (±72 meV · 1000–1400 K 외삽) 은 그보다 훨씬 넓다.
- 홉 수 검산 (Γ = ν₀ exp(−Ea/kT) · ν₀ 10¹³ s⁻¹ **가정**): Ea 0.20 eV · 300 K → Γ ≈ 4 × 10⁹ s⁻¹ · 평균 대기 ≈ 0.2 ns · 900 K 40 ps 선별 창 안 N ≈ 30 / Li. Ea 0.44 eV · 900 K → Γ ≈ 3 × 10¹⁰ s⁻¹ · 40 ps 안 N ≈ 1.4 / Li [카드 산술] — **선별 AIMD (900 K · 40 ps) 는 장벽 높은 상의 수송을 거의 못 본다** (그래서 그 상들은 1000–1400 K 로 올려 쟀다).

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

| 상 | 0 K 전위창 (V vs Li/Li⁺) [Fig. 4b 인쇄 값] | 비고 |
|---|---|---|
| Li₅P₃S₁₀ | 2.15–2.55 | p.6: *"산화 한계 2.5 V 까지"* |
| Li₄P₄S₁₂ | 2.17–2.56 | |
| Li₂P₁S₄ | 1.60–2.54 | |
| Li₅P₃S₇ | 1.60–2.17 | |
| Li₈P₂S₉ (P-1) · (R3m) | 1.60–2.08 · 1.60–2.08 | |
| Li₇P₁S₆ | 1.55–2.16 | ⚠ Fig. 4a 의 Li₇P₁S₆ 상도는 *"Stable window = 0.53 V"* · Fig. 4b 막대는 0.61 V (§10-9) |
| Li₅P₁S₅ | 1.61–2.08 | |
| Li₄P₁S₄ · Li₃P₁S₃ · Li₅P₁S₄ | 1.57–1.60 · 1.56–1.61 · 1.57–1.60 | p.6 *"extremely narrow (1.5–1.60 V)"* |
| Li₁₆P₂S₅ | **0.00–0.94** | p.6 *"Li 금속과 열역학 평형 가능"* — 원자가 셈으로 Li₃P + Li₂S 혼합 조성이라 당연한 결과 [카드 산술] |
| *기준* Li₃PS₄ · Li₇P₃S₁₁ | 1.71–2.31 · 2.28–2.31 | |

- 양극 반응 에너지 E_rea (p.7 · Fig. 4c): LiCoO₂ 와 ≈ −500 meV/atom · 새 상 다수 ≈ −350 [판독] · Li₇P₃S₁₁–LiFePO₄ −133 meV/atom · *"LiFePO₄ 가 가장 잘 맞는다"*. 양극 식 *"Li₃NiMnCoO₆"* = NCM111 의 3 배 식 [카드 산술]. 그림 캡션은 'Erec' · 본문은 'Erea'.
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
| 2 체 과잉 엔트로피 S₂ | SI 식 (1): S₂ = −2πρk_B ∫ [g ln g − g + 1] r² dr · 800 K · Li₇P₁S₆ **S₂ = −0.26** (가장 덜 음수) | p.9–10 · Fig. 5c · `eq_S01_two_body_excess_entropy.png` |
| 저주파 VDOS | Li₇P₁S₆ 300 · 500 K 에서 **선형** (2 차 Debye 꼴에서 벗어남) → *"액체 같은"* · 비교로 Li₃PS₄ · Li₇P₃S₁₁ 는 2 차 꼴 | p.10 · Fig. 5d · SI 둘째 'Figure S4' (SI p.11 · `fig_S4_p11.png`) |
| Li–Li g(r) | 12 상 · 본문 인용 없음 · Li₁₆P₂S₅ 는 결정처럼 날카로운 봉우리 [판독] | SI Fig. S7 (SI p.12) |
| van Hove 자기 상관 | 800 K · 협동 이동 | SI Fig. S5 (본문은 'Fig. S2' 로 부름) |

- Fig. 5c 에는 파란 점 11 · 빨간 점 2 가 보인다 [판독] — 12 상 + 기준 2 이면 14 점이어야 한다. 한 점이 빠졌거나 겹쳤다 [미확인].
- *"Olivier's study"* (p.10) = ref 39 Ding *et al.*, *Nat. Phys.* 21 (2025) 118 (마지막 저자 Olivier Delaire 의 이름으로 부름) — 그 논문의 계를 이 카드는 확인하지 않았다 [미확인].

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
| `Fig. 2` | DP 대 DFT 대각선 (에너지 · 힘) · 반복별 정확도 | (a) · (d) 에너지 축 기준이 다르다 [판독] |
| `Fig. 3` | (a) Li–P–S 삼원 상도 · 볼록 껍질 (b–d) 대표 구조 | 128 개 점 위치 |
| `Fig. 4` | (a) Li₇P₁S₆ grand-potential 상도 *"0.53 V"* (b) 12 상 전위창 막대 (c) 양극 셋과 E_rea | (a) ↔ (b) 0.53 / 0.61 V 불일치 |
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

**직접 본 크롭**: 43 장 전부 (자르면서 하나씩 열어 확인 · 다시 자른 것 7 (표 다섯 tab_1 · tab_S1–S4 + 그림 둘 fig_S2 · fig_S6) · 손 크롭 22 (문단 20 · 식 2)). **값을 그림에서 읽은 것** ([판독]): Fig. 2a/d 에너지 축 · Fig. 4a 0.53 V · Fig. 4b 막대 라벨 · Fig. 4c E_rea · Fig. 5c 점 수 · SI 둘째 Fig. S4 · Fig. S5 궤적 길이 · Fig. S7. 표 값은 PDF 글 층에서 읽었다 (Table S3 은 131 줄을 스크립트로 파싱).

## 6. Post-processing ★

- **MSD → D → Ea**: AIMD 고온 3–5 점 아레니우스 · 300 K 외삽 (SI p.1 · Fig. S4) — MSD 맞춤 창 · 시간원점 평균 여부 [미확인].
- **사면체 V · CSM**: 시간 평균 (800 K · 60 ps) 과 0 K 정적을 나눠 견줌 · CSM 정의는 ref 36 (Waroquiers 2020 · 산화물 배위 환경 통계) 을 따름 [미확인 · 식 없음].
- **S₂**: SI 식 (1) · ρ = Li 수밀도 · Li–Li g(r) 사용으로 보임 (SI Fig. S7 이 Li–Li) [미확인].
- **VDOS**: 속도 자기 상관의 푸리에 변환으로 보임 [미확인] · 저주파 구간에 선형 · 2 차 맞춤.
- **Pugh 비**: B/G · 문턱 1.75 (ref 32 — 이 인용은 BiFeO₃ 탄성 논문 · Pugh 원전 아님 · §10-6).

## 7. 우리 DFT 대비 (comp1 / modelc) → `litdb/our_dft_baseline.md`

| 항목 | [Guan26LiPS] | 우리 | 차이 · 판정 |
|---|---|---|---|
| 계 | Li–P–S 삼원 (Cl 없음) · CSP 질서 구조 | argyrodite Li₆PS₅Cl / modelc (F-43m · Cl-rich) | **다른 계** — Li₇PS₆ 은 argyrodite 의 Cl 없는 모체 조성이지만 이 논문의 Cm 상이 알려진 Li₇PS₆ 상의 왜곡판인지 새 상인지 [미확인] |
| 수송 | AIMD (PBE · Γ · 400 eV) 600–1400 K → 300 K 외삽 · Ea ±8–72 meV | UMA-s-1p1 · 600/800/1000 K · 멀티시드 (`our_dft_baseline.md` · 정본 원장) | **비교하지 않는다.** 우리 쪽도 절대값 비인용 (상대 차이 정책) |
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

**DFT 축 (본체)** — 이 편의 모든 계산. SE 축 `INDEX.md` · `comparison_vs_ours.md` (축 A 수송 · 축 B 전위창 · 축 C 탄성 각 한 줄 · 수치 대조 없음).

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

## 12. 관련 카드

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
- Fig. 5c 의 빠진 한 점 · Fig. 2a 와 2d 의 에너지 기준.
- Cm-Li₇P₁S₆ 와 알려진 Li₇PS₆ 상의 관계 · Li₂P₁S₄ 의 S–S 결합 여부.
- ref 39 (Ding 2025 *Nat. Phys.*) 가 다룬 계.
