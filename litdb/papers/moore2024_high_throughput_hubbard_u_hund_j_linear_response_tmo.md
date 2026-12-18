<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-206 · 정독 245
     업로드 파일 = 'S2. High-throughput determination of Hubbard U and Hund J values for transition metal oxides via the linear response formalism.pdf' (본문 17 쪽) · 'S2. Sup) High-throughput determination of Hubbard U and Hund J values.pdf' (SI 10 쪽). 서지는 PDF 첫 쪽에서 직접 확인했다.
     1저자 말: 이 논문은 **SDCP 원고에 새로 들어간 참고문헌 묶음 (S1–S3) 의 하나** → 카드에 'SDCP 인용 맥락' (§7-3) 을 따로 둔다. 우리 값은 섞지 않는다 (위치만).
     ⚠ 이 논문은 **선형 응답 (linear response · Cococcioni 방식 · 스핀 분극판) 으로 전이금속 산화물의 Hubbard U · Hund J 를 고처리량 (atomate · VASP PAW) 으로 계산한 방법 · 데이터 논문** 이다. 황화물 · argyrodite 가 아니다 — 우리 물성 4축 (A–D) 에 행을 만들지 않는다. **DEM · MPM 내용은 0**.
     쪽 번호: 이 PDF 는 **PDF 쪽 = 인쇄 쪽** 이다 (본문 PDF N 쪽 바닥에 '014409-N'). SI 쪽은 SI PDF 쪽 (1–10 · SI 쪽 바닥의 인쇄 번호 2 · 3 · 4 … 도 PDF 쪽과 같다 · 2026-12-18 검수 확인). 카드의 'p.N' = 본문 · 'SI p.N' = SI.
     크롭 56 장 = 도구 20 (본문 Fig. 1–6 · Table I–V · SI Fig. S1–S4 · Table S1–S5) + 식 16 (손 · 본문) + 근거 문단 20 (손 · 본문 17 · SI 3).
     원해상도로 본 것: 56 장 전부. 마무리 전에 Fig. 1 · 2 · 3 · 5 · 6 · S1 의 [판독] 값을 그림에서 다시 읽었다 (§5b · Fig. 5b 영점 하나 고침).
     표지: [인쇄] = 원문에 적힌 값 · [판독] = 그림 눈금에서 읽은 값 · [카드 산술] = 식을 밝힌 환산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음 또는 원문 밖 지식.
     원문 저작권: ©2024 APS (CC 아님) — 카드는 우리 말로 쓰고 원문 인용은 짧게만 했다.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). 우리 DFT 쪽도 SDCP 원고가 이미 적어 둔 입력 설정 (Ni 3d U 6.2 · Dudarev) 말고는 값 없이 위치만 댄다. -->

# High-throughput determination of Hubbard U and Hund J values for transition metal oxides via the linear response formalism — G. C. Moore, M. K. Horton, E. Linscott, A. M. Ganose, M. Siron, D. D. O'Regan, K. A. Persson (*Phys. Rev. Materials* **8**, 014409, **2024**)

> slug `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo` · DOI `10.1103/PhysRevMaterials.8.014409` · type `comp — 방법 · 데이터: 스핀 분극 선형 응답 U · J (conventional = 'scaled' · constrained = 'simple') · atomate 작업 흐름 (HubbardHundLinRespSet) · VASP 6.2.1 · PBE · PAW (pymatgen 기본) · 50 k/Å⁻¹ · 520 eV · 섭동 9 점 · 주기율표 묶음 (> 800 물질 · Table V N 814) + 집중 묶음 (Mn · Fe · Ni · O) + LiNiPO₄ 비공선 · SOC · 캔팅 각 + NiO 초격자 · 전 행렬 역변환 (SI)` · PDF `litdb/inbox/S2. High-throughput determination … formalism.pdf` (+ `S2. Sup) …`) · digested 2026-12-18 · status ✅ · 태그 **[외부]**

> elements: Ni, Mn, Fe, Co, Cr, V, Ti, Cu, Zn, Mo, W, O, Li, P (주기율표 묶음은 3d · 4d · 5d 전이금속 29 종)
> methods: DFT+U, DFT+U+J, linear response, high-throughput, atomate, VASP, PAW, random forest, noncollinear, SOC

> **저자**: **Guy C. Moore** (UC Berkeley · LBNL · 현 주소 각주 있음) · **Matthew K. Horton\*** (LBNL · 교신) · Edward Linscott (EPFL THEOS · MARVEL) · Alexander M. Ganose (LBNL) · Martin Siron (UC Berkeley · LBNL) · David D. O'Regan (Trinity College Dublin) · **Kristin A. Persson** (UC Berkeley · LBNL Molecular Foundry) [인쇄 · p.1] · 접수 2022-01-11 · 수정 2023-05-01 · 수락 2023-09-29 · 게재 2024-01-29 [인쇄 · p.1] · ©2024 APS.
> **데이터 공개**: 주기율표 묶음 (§III A) 값의 **일부** 를 MPContribs 'Hubbard on-site corrections' 프로젝트에 올렸다고 적었다 (ref [38] · p.2) [인쇄]. 작업 흐름 코드는 atomate 저장소 (ref [50]) [인쇄 · p.4]. 이 카드는 두 곳 다 열어 보지 않았다 [미확인].
> **이웃 카드 (링크만)**: [`jain2011_formation_enthalpies_mixing_gga_ggau_calibration`](jain2011_formation_enthalpies_mixing_gga_ggau_calibration.md) (같은 SDCP 업로드 묶음 S1 · MP 혼합 보정 원전 · Ni U 6.0/6.4 · 6.2 없음) · [`park2026_mattergen_fluoride_ion_electrolyte`](park2026_mattergen_fluoride_ion_electrolyte.md) (Ni Ueff 6.2 = MP 관례로 씀) · [`han2025_icep_binder_ultrahigh_loading_ncm811`](han2025_icep_binder_ultrahigh_loading_ncm811.md) (Jain 2011 U 를 CASTEP 에 씀 · Ni 6.0) · [`xiao2019_cathode_coating_screening`](xiao2019_cathode_coating_screening.md) (MP 기반 고처리량 · U 관례) · [`he2019_dft_for_battery_materials_review`](he2019_dft_for_battery_materials_review.md) (DFT+U 개관) · [`haruyama2017_cation_mixing_co_diffusion_lco_lps`](haruyama2017_cation_mixing_co_diffusion_lco_lps.md) (전이금속 산화물 양극 쪽 DFT+U 사용 예).
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로 (56 장 전부 원해상도).

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

### 0-1. 판정 다섯

1. **분류 = DFT 쪽 EXTERNAL · 방법 · 데이터 원전 · DEM 0**. 전이금속 산화물의 U · J 를 선형 응답으로 '계산해서' 표로 낸 논문이다. argyrodite 물성 4축 · ESW · 우리 정본 값과 같은 줄에 놓을 숫자가 없다. 입자 · 압착 · 기공 · 탄성 내용은 전혀 없다 → `comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 에 행을 만들지 않는다 (§7-2).
2. **핵심 주장** = MP 기본 Ueff (Wang 2006 방식으로 생성 에너지에 맞춘 값 · 대부분 산화 환원 쌍 하나로 맞춤 [인쇄 · p.4]) 를 선형 응답 값으로 바꾸자는 것. 결과: 원소마다 U · J 는 **한 값이 아니라 분포** (주기율표 묶음 Ni U 5.849 ± 0.797 · J 0.682 ± 0.186 eV · N 31 [인쇄 · Table V · p.14]) 이고, MP 값은 Co · Fe · Mn · V 에서 1σ 안 · **Ni 는 살짝 밖** · Cr · Mo · W 는 크게 벗어난다 (Table I · p.6). O-p 에도 U ≈ 10 · J ≈ 1.4 eV 가 나온다 (Table II · p.8).
3. **SDCP 인용 맥락 (1저자 업로드 이유)** — 이 논문은 **'Ni 3d Ueff = 6.2 eV' 를 MP 기본값으로 표에 싣는다** (Table I 'MP Ueff' 칸 · Table II 'Reported MP [37]' 칸 · SI p.4 'MP default Ueff for Ni-d of 6.2 eV') [인쇄]. 그래서 SDCP 원고의 '6.2 = MP 기본값' 문장의 **출처 라벨로는 맞다**. 다만 ① 6.2 는 이 논문이 계산한 값이 아니다 (이 논문의 선형 응답 Ni **평균** 은 Ueff 5.22–5.26 · U 5.62–5.85 eV [인쇄 · Table I · II · V] · **낱개 값은 더 넓다** — 집중 묶음 Ni-d U ≈ 0.4–7.5 [판독 · Fig. 2c] · NiO Ni_pv 의사퍼텐셜 U 5.92–6.15 · Ni_GW 1.50–1.58 [인쇄 · SI Table S1] → 6.2 '근처' 값이 선형 응답에서 안 나온다는 뜻이 아니다) · ② 6.2 의 원 출처는 MP 문서 (ref [37] = S. P. Ong, 'GGA+U calculations', MP 웹 문서) 이고 맞춤 방법은 Wang 2006 (ref [59]) · ③ 원문은 MP Ni 값이 **산화 환원 쌍 하나** 로 맞춘 값이라 일반 용도에 '적절하지 않을 수 있다' 고 적었다 [인쇄 · p.4 · `txt_p4_mp_wang_redox.png`]. → 'U = 6.2 eV (Ni 3d), the Materials Project default [Moore 2024]' 꼴은 되고, '6.2 eV, determined by linear response [Moore 2024]' 꼴은 틀린다 (§7-3).
4. **QE 로 옮기면 안 된다는 원문 경고** — "이 값들은 다른 코드의 DFT+U+J 구현으로 옮길 수 없다. Quantum ESPRESSO 와 ABINIT 는 VASP PAW 와 다른 국소 투영을 쓴다" [인쇄 · p.6 · `txt_p6_not_transferable_qe.png`]. SDCP DFT 는 QE (`lda_plus_u` · Dudarev) 쪽이므로, 이 논문의 **선형 응답 값 (5.2–5.9 등)** 을 SDCP 의 U 로 가져오면 원문 경고를 어긴다. 6.2 '라벨' 인용은 이 경고와 별개다 (값을 옮기는 것이 아니라 관례의 출처를 대는 것).
5. **원문 안 불일치 · 주의** (§10): Table I 평균 Ueff ≠ Table V 의 U − J 평균 (Ni 5.258 대 5.167 · 8 원소 모두 0.04–0.46 eV 어긋남 · [카드 산술] · 원문 설명 없음) · 표본 수 '1000 넘게' (초록 · 결론) ↔ '800 넘게' (Fig. 1 캡션) ↔ Table V 합 814 · NiO 자기 일관 '두 번 만에 수렴' (p.10) ↔ SI '첫 번째에 이미 자기 일관' (SI p.4) · Appendix B 는 '오차 분석 결과 = Table V' 라는데 Table V 는 분포 σ 뿐.

### 0-2. ★ 고른 의도 대조 (1저자 말: "첫번째 논문이고 dft, dem 잘 분류해서 써줭" · "sdcp 논문에 새롭게 들어간 reference 논문들인데 이것도 진행해줘" · "sup 같은거 누락됐다 싶으면 얘기해줘")

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT 쪽으로 쓸 것이 있나 | **채움** (방법 · 데이터 · 값 대조는 없음) | 선형 응답 식 (식 6–11 · p.3–4) · U · J 분포 (Fig. 1 · Table V) · MP 대비 (Table I · II) · QE 비이전 경고 (p.6) · O-p 보정으로 기하 오차 1/3 (Table IV · p.11–12) |
| DEM 쪽으로 쓸 것이 있나 | **없음** | 입자 · 압착 · 기공 · 응력–변형 0 · '압력' 단어조차 없음 |
| 둘을 섞지 않고 나눠 쓰기 | **채움** (카드 판정) | DFT 표 (`comparison_vs_ours.md` Reference key · §I 한 행 · §J-115) 에만 · DEM 표 · `INDEX_DEM.md` 행 없음 |
| SDCP 원고 인용에 맞나 | **맞음 (라벨로) · 안 맞음 (계산값 근거로)** | 'Ni 3d U = 6.2 eV = MP 기본값' → Table I p.6 · Table II p.8 · SI p.4 에 6.2 가 [인쇄] · 이 논문 계산값 평균은 Ueff 5.22–5.26 · U 5.62–5.85 (Table I · II · V) · 낱개는 ≈ 0.4–7.5 [판독 · Fig. 2c] · QE 로 옮기지 말라 (p.6) |
| SI 누락 | **없음** | 본문이 부르는 SI (ref [77]: LiNiPO₄ 선형 응답 · NiO 역변환 방식 · 의사퍼텐셜 비교 · 기하 자기 일관 · ELF · BVM · +U+V 힘) 가 SI 10 쪽에 전부 있다 |

---

## 1. 한 줄 요약

atomate 로 스핀 분극 선형 응답 U · J 작업 흐름을 만들어 > 800 개 단일 전이금속 산화물 (주기율표 묶음) 과 Mn · Fe · Ni · O 집중 묶음에서 U · J 분포를 내고, MP 기본 Ueff 와 견주어 Ni 6.2 는 1σ 를 살짝 넘고 Cr · Mo · W 는 크게 어긋남을 보인 뒤, LiNiPO₄ 비공선 계산으로 J 가 캔팅 각을 키우고 O-p U+J 가 격자 오차를 1/3 로 줄임을 보인 방법 · 데이터 논문. 원문 스스로 값이 VASP PAW 투영에 딸려 QE 등으로 옮길 수 없다고 못 박는다.

---

## 2. 메타

- **학술지**: *Phys. Rev. Materials* **8**, 014409 (2024) · DOI 10.1103/PhysRevMaterials.8.014409 [인쇄 · p.1].
- **분량**: 본문 17 쪽 (Fig. 1–6 · Table I–V · 식 1–13 · 부록 A (역변환 · 식 A1–A5) · B (오차 전파 · 식 B1–B4) · C (VASP 정밀도 패치) · 참고문헌 88 개 (p.14–17)) · SI 10 쪽 (Fig. S1–S4 · Table S1–S5 · 식 S1–S13).
- **SI 완전성**: ref [77] (p.16) 이 SI 내용을 '선형 응답 LiNiPO₄ · NiO 역변환 방식 비교 · 의사퍼텐셜 비교 · …' 로 나열한다 → SI 에 모두 있다. **SI 누락 없음.**
- **코드**: VASP 6.2.1 (정밀도 패치판 · 부록 C) · atomate · pymatgen · scikit-learn · matminer [인쇄 · p.4 · p.9 · p.14].
- **오타 · 표기** (값에 영향 없음): p.10 'n↑ = ½(n+|m|) and **n↑** = ½(n−|m|)' (뒤쪽은 n↓) · p.13 'inversiooutlined' · SI p.4 'Lichtenstein' (Liechtenstein).

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. 계산 설정 (본문 p.4 · `txt_p4_methods_a.png` · `txt_p4_methods_b.png`)

- VASP · PBE · PAW (pymatgen 기본 세트) · k 점 50 개/Å⁻¹ 자동 · 절단 520 eV [인쇄 · p.4].
- 섭동 v = −0.2 … +0.2 eV · 9 점 (주기율표 묶음은 ±0.05 eV) [인쇄 · p.4].
- 기본 방식 = **conventional** (Linscott 2018 [5] 의 'scaled') — 이 논문 전체가 따로 말하지 않으면 이것 [인쇄 · p.4].
- 집중 묶음 · LiNiPO₄ 는 O-p 에도 섭동을 건다 (O-p U · J 를 같이 냄) [인쇄 · p.6 · Table II].
- 섭동 부호 규약은 VASP 와 반대 (식 8 의 χ 정의) [인쇄 · p.3].

### 3-2. Table I — 이 논문 평균 Ueff 대 MP Ueff (본문 p.6 · `tab_1.png` · `txt_p6_mp_vs_lr.png`)

| 원소 | 이 논문 평균 Ueff (eV) | MP Ueff (eV) | 차 (eV) |
|---|---|---|---|
| Co | 4.430 ± 1.474 | 3.32 | 1.110 |
| Cr | 2.425 ± 0.472 | 3.7 | −1.275 |
| Fe | 4.108 ± 1.322 | 5.3 | −1.192 |
| Mn | 4.135 ± 0.724 | 3.9 | 0.235 |
| Mo | 1.911 ± 0.318 | 4.38 | −2.469 |
| **Ni** | **5.258 ± 0.773** | **6.2** | **−0.942** |
| V | 3.060 ± 0.673 | 3.25 | −0.190 |
| W | 1.461 ± 0.218 | 6.2 | −4.739 |

전부 [인쇄]. 캡션 = 'MP 가 쓰는 값 [29,37] 과 비교'. 본문: Co · Fe · Mn · V 는 1σ 안 · **Ni 는 살짝 밖** · Cr · Mo · W 가 예외 [인쇄 · p.6]. W 는 새 Ueff 로 생성 에너지 보정이 −4.437 → 0.12 eV/atom 이 되어 '새 Ueff 가 생성 에너지에 더 맞다' 고 적었다 [인쇄 · p.6 · `txt_p6_w_correction.png`]. 차 칸은 이 논문 − MP 로 맞다 [카드 산술 · 8 행 다시 셈].

### 3-3. Table II — 집중 묶음 U · J · Ueff (본문 p.8 · `tab_2.png`)

| 종 | U (eV) | J (eV) | Ueff = U − J (eV) | MP [37] | Zhou 2004 범위 [29] |
|---|---|---|---|---|---|
| Mn-d | 4.953 ± 0.635 | 0.520 ± 0.156 | 4.433 ± 0.654 | 3.9 | 3.60–5.09 |
| Fe-d | 4.936 ± 0.700 | 0.177 ± 0.367 | 4.759 ± 0.790 | 5.3 | 3.71–4.90 |
| **Ni-d** | **5.622 ± 1.221** | **0.399 ± 0.434** | **5.223 ± 1.296** | **6.2** | 5.10–6.93 |
| O-p | 10.241 ± 0.910 | 1.447 ± 0.171 | 8.794 ± 0.926 | N/A | N/A |

전부 [인쇄]. U − J = Ueff 는 네 행 모두 맞다 [카드 산술]. 표본 수: Mn 285 · Fe 248 · Ni 149 · O 206 (Fig. 2 쪽 본문) [인쇄 · p.6–7]. MP Fe 5.3 은 Zhou 범위 (3.71–4.90) **밖** 이다 [카드 산술 · 원문은 말하지 않음].

### 3-4. Table V — 주기율표 묶음 (본문 p.14 · `tab_5.png` · Fig. 1 의 근거)

주요 행만 (전부 [인쇄] · U 평균 / σ · J 평균 / σ · N): V 4.123/0.471 · 0.599/0.162 · 84 — Mn 4.792/0.830 · 0.740/0.246 · 63 — Cu 7.773/1.251 · 1.366/0.932 · 61 — Fe 4.659/0.826 · 0.279/0.378 · 55 — Ti 4.907/0.481 · 0.635/0.185 · 53 — Cr 2.906/0.471 · 0.611/0.135 · 46 — Zn 1.917/0.564 · 1.790/0.456 · 40 — Co 5.159/0.608 · 0.560/0.292 · 31 — **Ni 5.849/0.797 · 0.682/0.186 · 31** — Mo 2.561/0.321 · 0.483/0.062 · 23 — W 1.844/0.252 · 0.423/0.043 · 42. 29 원소 합 N = 814 (Table V 'Total' 줄 [인쇄] · 29 행 다시 더해 맞음 [카드 산술]). Fig. 1 의 원소별 n 과 Table V 의 N 이 맞다 (그림 대조).

- **[카드 산술] 불일치**: Table V 의 (U 평균 − J 평균) ≠ Table I 평균 Ueff. Ni 5.167 대 5.258 · Co 4.599 대 4.430 · Fe 4.380 대 4.108 · Mn 4.052 대 4.135 · V 3.524 대 3.060 · Cr 2.295 대 2.425 · Mo 2.078 대 1.911 · W 1.421 대 1.461. 평균은 선형이므로, 두 표가 **다른 표본** 이거나 Ueff 를 다르게 셌다는 뜻이다. 원문은 Table I 의 표본을 밝히지 않는다 [미확인].

### 3-5. 화학적 경도 해석 (본문 p.6–8 · `eq_12.png` · `txt_p7_hardness.png` · `txt_p8_u_hardness.png`)

- 식 (12): 원자 하나의 E(N+1) + E(N−1) − 2E(N) = 기본 띠틈 = 화학적 경도 [인쇄 · p.7].
- 원자 O 11.2 eV · 전이금속 5.8 (Ti · Zr) – 8.0 (Mn) eV [인쇄 · p.7] · Zn 족 11.6 eV 까지 [인쇄 · p.8 첫 줄 — 문장이 쪽을 넘는다 · `txt_p7_hardness.png` 는 p.7 끝 'where it reaches' 에서 끝남] (ref [64] 값) → O-p U 가 TM-d U 보다 큰 까닭의 설명.
- 결론 문장: U 는 '부분공간에 투영되고 환경에 가려진 화학적 경도' 로 읽을 수 있다 [인쇄 · p.8 · `txt_p8_u_hardness.png`].

### 3-6. LiNiPO₄ (본문 p.10–12 · Table III · IV · Fig. 4–6)

- **Table III** (Ni-d · atomwise): 1×1×1 공선 U 5.43 ± 0.16 · J 0.38 ± 0.07 · 1×2×2 공선 U 5.44 ± 0.24 · J 0.54 ± 0.07 · 1×1×1 비공선 (SOC) U 5.09 ± 0.15 · J 0.42 ± 0.05 [인쇄 · p.10]. SOC 를 켜면 U 가 0.34 eV 낮다 [카드 산술].
- **캔팅**: 실험 7.8° (ref [79]) · 계산 안정 각은 모든 경우 그보다 **훨씬 작다** · 그래도 Pnm'a 자기 공간군 대칭은 지킨다 · J 가 클수록 각이 커지고 O-p U+J 는 각을 조금 줄인다 [인쇄 · p.11 · `txt_p11_canting.png`]. 수치는 Fig. 5 에서 [판독] (§5b).
- **Table IV** (격자 · Ni–O, 실험 대비 %): 실험 a 10.03 · b 5.85 · c 4.68 Å · V 274.93 Å³ · d 2.086 ± 0.044 Å — PBE V 282.09 (+2.6 %) — Ni Ueff 4 / O 0: V 283.71 (+3.2 %) — O-p Ueff 7.5 더함: 277.56 (+1.0 %) — Ni U 5 · J 1 / O 0: 284.19 (+3.4 %) · d 2.108 — O-p U 9 · J 1.5 더함: 277.86 (+1.1 %) · d 2.095 [인쇄 · p.12]. 본문: Ni-d 만 보정하면 PBE 보다 나빠지고, **O-p 보정을 더하면 오차가 세 배 줄어** 실험에 가장 가깝다 [인쇄 · p.11 · `txt_p11_geometry_op.png`]. 이완 힘 기준 10 meV/Å · 전부 SOC · 캔팅 7.8° 고정 [인쇄 · p.11].
- Table IV 의 Ueff 두 행에는 d 칸이 비어 있다 [인쇄].

### 3-7. SI — NiO 초격자 · 의사퍼텐셜 · 역변환 · 기하 자기 일관 (SI p.2–4 · `tab_S1`–`tab_S5` · `txt_si2_pseudopotential.png` · `txt_si3_full_inversion.png` · `txt_si4_mp_default_ni62.png`)

- **Table S1** (Ni-d U · atomwise · 초격자 1×1×1 → 4×4×4): Ni_pv 6.10 · 5.92 · 6.04 · 6.15 · 6.09 · 6.02 — Ni 5.27 · 5.21 · 5.24 · 5.19 — Ni_GW 1.50 · 1.58 · 1.57 · 1.56 eV [인쇄 · SI p.3]. **같은 계 · 같은 방식인데 의사퍼텐셜만 바꿔 U 가 1.5 ↔ 6.1 eV** — '값은 투영 · 의사퍼텐셜에 딸린다' 의 가장 센 근거 [카드 판정].
- **Table S2** (J): Ni_pv 0.846 → 0.707 · Ni 0.757 → 0.662 · Ni_GW 0.315 → 0.261 eV [인쇄 · SI p.3].
- **Table S3** (O-p): O U 9.19–9.78 · J 1.23–1.36 · O_GW U 8.52–8.78 · J 1.13–1.42 eV [인쇄 · SI p.3]. O J 는 1×1×1 과 2×1×1 이 값 · σ 까지 똑같다 (1.2290 ± 0.0345) — 복사 의심 [카드 판정].
- **Table S4** (전 행렬 역변환): 1×1×1 U 4.445 ± 0.134 · J 1.017 · 2×1×1 U 5.311 ± 0.095 · J 0.918 eV [인쇄 · SI p.3] → 초격자 하나 키우는 데 U 가 ≈ 0.9 eV 움직인다 ('전 역변환은 셀 크기에 훨씬 민감' · 결론 p.12) [인쇄].
- **Table S5** (기하 자기 일관 3 회): Ni U 5.831 → 5.884 → 5.881 · J 0.422 → 0.551 → 0.547 · O U 10.326 → 9.755 → 9.788 eV [인쇄 · SI p.4]. 첫 회 셀은 **'MP 기본 Ni-d Ueff 6.2 eV 로 이완한 원시 셀'** [인쇄 · SI p.4 · `txt_si4_mp_default_ni62.png`].

---

## 4. ★ 절별 결과 (원문 절 순서)

- **I. 서론 (p.1–2)**: DFT+U 는 비용 대비 정확도가 좋아 고처리량에 맞지만, U 를 맞춤으로 정하면 새 물질 예측에 안 맞고 **U 는 이전되지 않는다 — 표로 만들 수 없고 경우마다 정해야 한다** [인쇄 · p.2 · `txt_p2_not_transferable.png`]. 현 MP 기본 Ueff 는 선택한 산화 환원 반응의 실험 생성 에너지에 맞춘 값 [인쇄 · p.2 · `txt_p2_mp_ueff_fitted.png`] → 선형 응답 값으로 바꾸는 것이 목적. cRPA 대신 선형 응답을 고른 까닭 = 비용 [인쇄 · p.2].
- **II A. DFT+U+J 범함수 (p.2–3)**: 식 (1) 틀 · 식 (2)–(3) Liechtenstein 회전 불변 E_Hub · E_dc · 식 (4) Himmetoglu 꼴 · 식 (5) Dudarev (Ueff = U − J) [인쇄 · `eq_1` · `eq_2_3` · `eq_4` · `eq_5`]. 비공선 · SOC 로 넓힐 수 있음 (p.3).
- **II B. 선형 응답 (p.3–4)**: 식 (6) 섭동 범함수 · 식 (7) χ = ∂n/∂v · 식 (8) U = (χ₀⁻¹ − χ⁻¹) · 식 (9)–(11) 스핀 분극판 · conventional ('scaled') 대 constrained ('simple') 두 사상 [인쇄 · `eq_6`–`eq_11`].
- **II C. 작업 흐름 (p.4)**: atomate · HubbardHundLinRespSet · 설정 §3-1. Bennett 2019 [49] (초연성 퍼텐셜 고처리량) 를 PAW 로 보완한다고 자리매김 [인쇄 · p.4]. MP 기본값의 맞춤 경위 (Wang 2006 · 산화 환원 쌍 하나 또는 둘) [인쇄 · p.4 · `txt_p4_mp_wang_redox.png`].
- **III A. 주기율표 (p.5–6)**: ICSD ID 둘 넘는 · d 블록 원소 하나 (대칭 동등 자리 하나) · f 블록 없음으로 골라 > 800 물질 (Fig. 1 캡션) [인쇄]. Table I 비교 (§3-2) · W 보정 · QE 비이전 경고 [인쇄 · p.6].
- **III B. 집중 묶음 (p.6–10)**: O-p U ≈ 10 eV — 맞춤 방식이라면 '어마어마하게 큰' U 가 되었을 값 [인쇄 · p.6 · `txt_p6_op_u10.png`] → 경도 해석 (§3-5). 분포가 m_l · n_l 에 따라 뭉친다 (Fig. 2) · 그러나 m_l · n_l 만으로는 예측 못 함 → 랜덤 포레스트 (matminer 자리 기술자 · BVM 산화수 · OFM): 자리 자화 m_l 이 가장 중요 · 다음 Ewald · Voronoi 기술자 · '예측에 충분치 않음' [인쇄 · p.9 · `txt_p9_random_forest.png`]. conventional 대 constrained (Fe-d · Fig. 3): U 는 어떤 영역에서 1 eV 넘게 차이 [인쇄 · p.9–10 · `txt_p9_conv_vs_constr.png`]. 구조 · 자기 의존: NiO 는 MP U 로 이완한 셀에서 시작해 **두 번 만에 수렴** [인쇄 · p.10 · `txt_p10_nio_two_iter.png`] · U 는 기하와 자기 일관으로 계산해야 함 (refs [66,78]) [인쇄].
- **III C. LiNiPO₄ (p.10–12)**: §3-6. 캔팅 제약장 식 (13) (Ma–Dudarev) [인쇄 · p.11 · `eq_13`]. Ni–O 결합 길이도 셀과 같은 이야기 — Ni-d 보정만은 나빠지고 O-p 를 더하면 좋아진다 [인쇄 · p.11–12]. +U+V 힘 논의 (SI §4 로 미룸) [인쇄 · p.12].
- **IV. 결론 (p.12–13)**: '1000 개 넘는 전이금속 물질' 데이터베이스 · 분포는 m_l · n_l 로 뭉치나 그것만으로 예측 불가 · 전 역변환은 셀 크기에 훨씬 민감 · O-p +U+J 가 TM–O 결합을 바로잡는 데 중요 [인쇄 · p.12–13].
- **부록 A (p.13)**: 역변환 세 방식 — pointwise · atomwise (= conventional) · full (식 A1–A5) [인쇄 · `eq_A1_A2` · `eq_A5`].
- **부록 B (p.13–14)**: 선형 맞춤 기울기 → U · J 오차의 야코비 전파 (식 B1–B4) [인쇄 · `eq_B3` · `eq_B4`]. '결과는 Table V' 라 적었으나 Table V 에는 분포 σ 만 있다 (§10).
- **부록 C (p.14)**: VASP 6.2.1 의 점유수 출력 정밀도가 Zn-d 응답과 같은 크기라 패치로 자릿수를 늘림 → Zn-d U 2.3 ± 0.1 · J 1.7 ± 0.0 eV (패치 없으면 0) [인쇄 · p.14 · `txt_p14_vasp_precision.png`].
- **SI §1 (SI p.2)**: LiNiPO₄ Ni-d 2×2 응답 행렬 SCF · NSCF 선형 맞춤 (Fig. S1).
- **SI §2 (SI p.2–4)**: NiO AFM 원시 셀 (격자 벡터 성분 2.02 Å [인쇄 · SI p.2]) 초격자 · 의사퍼텐셜 (Ni_pv · Ni · Ni_GW · O · O_GW) · 전 역변환 · 기하 자기 일관 (§3-7).
- **SI §3 (SI p.5–6)**: NiO ELF 등위면 (Ni-d U 6.3 · J 0.8 / O-p U 10.0 · J 1.5 · Fig. S2) · Mn · Fe · Ni 의 BVM 산화수 대 m-d · n-d 산포 (Fig. S3) [인쇄].
- **SI §4 (SI p.7–10)**: 1 차원 α/β 사슬로 +U+V 힘 유도 (Fig. S4 · 식 S1–S13) [인쇄].

---

## 5. DFT / 계산 방법 ★ (본문 p.2–4 · p.10–11 · 부록 · SI p.2–4)

### 5-1. 적힌 것
- 코드 · 범함수 · 의사퍼텐셜 · k 점 · 절단 · 섭동 범위 · 점 수 (§3-1) · 비공선 · SOC (LiNiPO₄) · 캔팅 제약 λ (식 13) · 이완 힘 10 meV/Å (LiNiPO₄) · EDIFF 1e−4 · EDIFFG 1e−3 (SI NiO) [인쇄].
- U · J 를 내는 방식 (conventional 기본 · constrained 비교 · atomwise 기본 · full 비교) [인쇄].

### 5-2. 수준이 섞이는 자리 (카드 판정)
- **U 형식이 표마다 다르다**: Table I · II 의 'Ueff' 는 Dudarev 꼴 (U − J) 로 MP 와 견주려고 만든 값이고, 계산 자체는 U · J 를 따로 낸다 (Liechtenstein). MP 값은 처음부터 Dudarev Ueff 맞춤값이다. → MP 대비 '차' 는 형식이 같은 Ueff 끼리라 비교는 된다 [추정].
- **표본이 표마다 다르다**: Table I (표본 미기재) · Table II (집중 묶음 · Ni N 149) · Table V (주기율표 묶음 · Ni N 31). 같은 'Ni' 평균이 5.258 · 5.223 · 5.849 (U) 로 갈린다.

### 5-3. 안 적힌 것
- 섭동 v 의 Ueff 단위 기준 · 맞춤 R² 기준 · 버린 계산 (수렴 실패 · 비선형) 의 수와 기준 [미확인].
- 자기 배치를 고른 법 (주기율표 묶음은 MP 자기 순서를 따랐는지) [미확인].
- Table I 의 표본 정의 [미확인].

---

## 5a. Figure set ★ (크롭 56 장 = `litdb/figures/moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo/`)

| 무엇 | 파일 | 본 방법 |
|---|---|---|
| 본문 Fig. 1 (U · J 주기율표 · 평균 색 · 원소별 n) | `fig_1.png` (p.5) | 원해상도 |
| 본문 Fig. 2 (Mn · Fe · Ni-d 의 U · J 대 m_l · O-p 대 n_l · 주변 분포) ★ | `fig_2.png` (p.7) | 원해상도 · 마무리 전 다시 읽음 |
| 본문 Fig. 3 (Fe-d conventional 대 constrained · U · J) ★ | `fig_3.png` (p.9) | 원해상도 · 다시 읽음 |
| 본문 Fig. 4 (LiNiPO₄ 올리빈 · Bilbao MAGNDATA) | `fig_4.png` (p.10) | 원해상도 |
| 본문 Fig. 5 (캔팅 각 대 E − E₀ · H_x^eff) ★ | `fig_5.png` (p.11) | 원해상도 · 다시 읽음 |
| 본문 Fig. 6 (LiNiPO₄ PDOS 세 경우) | `fig_6.png` (p.12) | 원해상도 · 다시 읽음 |
| 본문 Table I–V | `tab_1`–`tab_5.png` (p.6 · 8 · 10 · 12 · 14) | 원해상도 |
| SI Fig. S1–S4 (S1 LiNiPO₄ χ 맞춤 · S2 NiO ELF · S3 BVM 산포 · S4 α/β 사슬) | `fig_S1`–`fig_S4.png` (SI p.2 · 5 · 6 · 8) | 원해상도 |
| SI Table S1–S5 | `tab_S1`–`tab_S5.png` (SI p.3 · 3 · 3 · 3 · 4) | 원해상도 |
| 식 16 (손 · 띠 자르기) | `eq_1` · `eq_2_3` · `eq_4`–`eq_9` · `eq_10` · `eq_11` · `eq_12` · `eq_13` · `eq_A1_A2` · `eq_A5` · `eq_B3` · `eq_B4` (.png) | 원해상도 · 머리글 안 들어감 확인 |
| 근거 문단 20 (손) | `txt_p2_not_transferable` · `txt_p2_mp_ueff_fitted` · `txt_p4_methods_a` · `txt_p4_methods_b` · `txt_p4_mp_wang_redox` · `txt_p6_mp_vs_lr` · `txt_p6_w_correction` · `txt_p6_not_transferable_qe` · `txt_p6_op_u10` · `txt_p7_hardness` · `txt_p8_u_hardness` · `txt_p9_random_forest` · `txt_p9_conv_vs_constr` · `txt_p10_nio_two_iter` · `txt_p11_canting` · `txt_p11_geometry_op` · `txt_p14_vasp_precision` · `txt_si2_pseudopotential` · `txt_si3_full_inversion` · `txt_si4_mp_default_ni62` (.png) | 원해상도 · 한 장씩 열어 첫 · 끝 글자 잘림 없음 확인 |

- 식 2 · 3 은 한 줄 띠에 붙어 있어 `eq_2_3` 하나로, A1 · A2 도 `eq_A1_A2` 하나로 잘랐다.
- 모음 그림 (검토용): `moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo_sheet_1.png` · `_sheet_2.png` (56 장 · 저장소 밖 · `/mnt/project-files/litdb_sheets/`).

## 5b. 그림 판독 표 (전부 [판독] · 마무리 전 그림에서 다시 읽음)

| 그림 · 패널 (축) | 읽은 것 |
|---|---|
| Fig. 1 (원소 칸 색 = 평균 U · J · eV) | U 색 눈금 위 끝 ≈ 7.8 (Cu 가장 밝음 = Table V 7.773 과 맞음) · J 는 Zn · Y · Cu 가 밝음 (Table V 1.790 · 1.694 · 1.366 과 맞음) |
| Fig. 2a Mn-d (x = m_l 2.4–4.5 · y = U · J eV) | U ≈ 3.4–6.5 · 세 무리 (m_l ≈ 2.6 · 3.5 · 4.3) · m_l 4.3 무리에서 U 가 아래로 퍼짐 · J ≈ −0.25 … 0.8 (대부분 0.4–0.7) |
| Fig. 2b Fe-d (x = m_l 2.25–4.1) | U ≈ 3.2–6.0 · J ≈ −1.05 … 0.7 · m_l 이 커질수록 J 가 음수로 내려감 (m_l ≈ 3.8–4.1 에서 −0.2 … −0.9) |
| Fig. 2c Ni-d (x = m_l 0–1.8) | 세 무리: m_l ≈ 0 (U ≈ 5.6–7.0) · ≈ 0.7 (U ≈ 5.8–7.0) · ≈ 1.5 (U ≈ 4.3–6.6) · 그 사이 m_l ≈ 1.25–1.4 에 U ≈ 5.7–7.5 몇 점 (가장 높은 점 ≈ 7.5 · m_l ≈ 1.28 · 검수 2026-12-18 다시 읽어 더함) · 외딴 점 U ≈ 0.4 (m_l ≈ 0.54) · U ≈ 1.0 · 1.7 (m_l ≈ 1.52) · J 대부분 0–1 · 외딴 점 ≈ 2.35 · −1.35 |
| Fig. 2d O-p (x = n_l 3.32–3.67) | U ≈ 8.2–11.8 · n_l 이 커질수록 U 내려감 · J ≈ 0.85–1.9 · n_l 이 커질수록 J 올라감 |
| Fig. 3a Fe-d U (x = constrained · y = conventional · eV) | 낮은 U 쪽에서 conventional 이 대각선 위 (constrained ≈ 2.8–3.5 → conventional 3.3–4.7) · 가장 큰 차 ≈ 1.4 eV ((3.35, 4.72)) · 높은 쪽은 대각선 근처 · 외딴 점 (6.6, 5.95) 은 아래 |
| Fig. 3b Fe-d J | conventional 이 대각선 아래로 퍼짐 · 가장 낮은 점 ≈ −1.05 (constrained ≈ −0.28) · (−0.45, −0.38) 한 점만 대각선 위 근처 |
| Fig. 5a (x = 캔팅 각 0–3.9° · y = E − E₀ · μeV) | 극소: Ni Ueff 4 ≈ −19 μeV (0.5–1°) · Ni U 5.4 / J 0.54 ≈ −25 μeV (≈ 1–1.2°) · Ni U 5 / J 1 ≈ −52 μeV (≈ 1.5–1.9°) · O-p U 9 / J 1.5 더함 ≈ −12 μeV (≈ 0.75°) |
| Fig. 5b (y = H_x^eff · μeV/μ_B) | 부호 바뀌는 각: O-p 더함 ≈ 0.9° · Ueff 4 ≈ 1.05° · U 5.4 / J 0.54 ≈ 1.25° · U 5 / J 1 ≈ 1.7° (5a 극소와 맞음 · 원문: 부호 바뀜 = 극소 [인쇄 · p.11]) |
| Fig. 6 (x = E − E_F −12 … 12 eV · 세 패널 제목 = 'all U, J = 0' · 'Ni-d U 5.0 · J 1.0 / O-p U, J = 0' · 'Ni-d U 5.0 · J 1.0 / O-p U 9.0 · J 1.5') | 빈 Ni-d 봉우리 ≈ 1.8 eV (PBE) → ≈ 4.1 eV (Ni U · J) → ≈ 4.5 eV (O-p 더함) · PBE 의 점유 Ni-d 날카로운 봉우리 (≈ −1.2 · 0) 가 보정 뒤 O-p 띠 (≈ −8 … 0) 안으로 섞여 내려감 |
| Fig. S1 (x = v −0.2 … 0.2 eV) | n↓ ≈ 4.705–4.723 · n↑ ≈ 3.14–3.21 · SCF · NSCF 모두 직선 |

- **Fig. 5 해석 주의**: 실험 7.8° 에 비해 계산 극소는 **0.75–1.9°** (실험의 ≈ 10–25 %) 다 [판독]. 원문은 본문에서 '훨씬 작다' (p.11) · 결론에서 '실험 캔팅 각의 50 % 보다 작다 (모든 Ni-d J 에서)' (p.12) 라고 적었다 [인쇄]. 에너지 깊이는 수십 μeV 로, 섭동 · 수렴 문턱과 견줘 얼마나 믿을지 원문이 밝히지 않는다 [미확인].
- 이 표의 Fig. 5b 영점 하나 (U 5 / J 1) 는 처음 읽을 때 1.6° 로 적었다가 다시 읽고 1.7° 로 고쳤다.

---

## 6. Post-processing ★

- U · J = 섭동 9 점 (또는 그 이상) 의 n · m 응답을 선형 맞춤한 기울기로 χ 행렬을 만들고 역변환 (식 8 · 11 · 부록 A) [인쇄].
- 오차 = 맞춤 기울기 오차를 야코비로 전파 (부록 B) [인쇄]. 표의 '±' 는 **Table I · II · V 에서는 표본 분포 σ** · **Table III · S1–S5 에서는 전파 오차** 다 (캡션 · 본문으로 구분) [카드 판정].
- 분포 그림 = 가우시안 커널 밀도 (Fig. 1 캡션 · Fig. 2 주변 곡선) [인쇄 · p.5].
- 랜덤 포레스트 = scikit-learn · 중요도 지표로 기술자 순위 (p.9) [인쇄]. 시험 정확도 수치는 적지 않았다 [미확인].
- **이 카드가 다시 한 것** [카드 산술]: Table I 차 칸 8 행 · Table II U − J = Ueff 4 행 · Table V 합 814 · Table V (U − J) 대 Table I 8 행 · Table IV % 칸 일부 · Table S5 격자 벡터 크기 (§10).

---

## 7. 우리 대비

### 7-1. 우리 DFT 대비 → `our_dft_baseline.md` (방법 계보만 · 물성 4축 행 없음 · 표 = `comparison_vs_ours.md` Reference key [Moore24HubU] · §I 한 행 · §J-115)

| 항목 | [Moore24HubU] | 우리 (방법만 · 값은 위치만) | 판정 |
|---|---|---|---|
| U 값 (Ni 3d) | MP 기본 Ueff 6.2 를 표에 실음 (Table I · II · SI p.4) · 자기 선형 응답 값 평균 Ueff 5.22–5.26 · U 5.62–5.85 (표마다) · 낱개 ≈ 0.4–7.5 [판독 · Fig. 2c] | SDCP DFT (QE · PBE+U · Dudarev) 의 Ni 3d U (`docs/manuscripts/sdcp_dft_methods_draft_2026_08_23.md` §7 · pymatgen MPRelaxSet O 묶음 = Co 3.32 · Mn 3.9 · Ni 6.2 · Fe 5.3) | MPRelaxSet 네 값이 **이 논문 Table I 'MP Ueff' 칸 넷과 같다** [대조] → '6.2 = MP 기본값' 의 논문 출처로 맞음 |
| U 형식 | 계산은 Liechtenstein U · J · MP 대비는 Dudarev Ueff | SDCP 쪽 Dudarev (QE simplified rot-inv) | 형식은 같은 Ueff 끼리 · J 를 따로 쓰지 않음 |
| 값 이전 | **VASP PAW 투영에 딸림 · QE · ABINIT 로 못 옮김** (p.6) · 의사퍼텐셜만 바꿔도 NiO U 1.5 ↔ 6.1 (SI Table S1) | SDCP 는 QE | ⛔ 이 논문의 계산값을 SDCP U 로 가져오지 않는다 |
| O-p 보정 | O-p U ≈ 10 · J ≈ 1.4 · LiNiPO₄ 격자 오차 1/3 | SDCP 쪽 O-p 보정 없음 (방법 초안에 Ni 만) | 위치만 — 원고가 기하를 실험과 견줄 일이 생기면 참고 |
| U 민감도 | 같은 원소 U 분포 σ ≈ 0.8 eV (Ni) · 환경 의존 | SDCP U 민감도 (4 대 6.2) 미실시 (`kb/open_items.md` §S · 방법 초안 §7) | 위치만 — 민감도 범위를 잡을 때 '선형 응답도 원소 안에서 ≈ ±0.8 eV 흩어진다' 는 근거 |

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 결과 = 해당 없음)

- 입자 · 접촉 · 압착 · 기공 · 응력 내용 0. DEM 표 · `INDEX_DEM.md` 행 없음.
- SDCP 원고 안에서 이 논문은 DFT 방법 문단 (¶101 근처) 에만 붙는다 — DEM 쪽 문단과 섞일 자리가 없다 [추정 · 12-08 점검 기록 기준].

### 7-3. ★ SDCP 인용 맥락 (1저자 업로드 이유 · 값은 섞지 않음)

- **기록된 경위** (`kb/papers/sdcp_v13_citation_check_dft_dem_2026_12_08.md` §7 · `docs/manuscripts/sdcp_dft_methods_draft_2026_08_23.md` §7 정정): SDCP v13 ¶101 "U = 6.2 eV (Ni 3d)" 에 [56] = Jain 2011 이 붙어 있었고 12-08 PDF 대조에서 안 맞음 (Jain Table I Ni 6.0 / 6.4) · 권고 대체 = 이 논문 (Table I Ni MP Ueff 6.2). 같은 업로드 묶음 S1 카드 `jain2011_…` §7-3 도 같은 판정.
- **이 카드의 PDF 확인** — 6.2 가 나오는 자리 셋: ① Table I Ni 'MP Ueff' 6.2 (p.6) · ② Table II Ni-d 'Reported MP [37] Ueff' 6.2 (p.8) · ③ SI p.4 'the MP default Ueff for Ni-d of 6.2 eV' [인쇄 · `tab_1.png` · `tab_2.png` · `txt_si4_mp_default_ni62.png`]. (W 도 MP Ueff 6.2 이다 — Table I · 인용할 때 원소 혼동 주의.)
- **뒷받침되는 문장**: 'Ni 3d 에 MP 기본 Ueff 6.2 eV 를 썼다' · 'MP 기본값은 생성 에너지 맞춤 (Wang 2006 방식) 값이다' · 'U 는 환경 · 투영에 딸려 이전되지 않는다' · '선형 응답으로 계산한 Ni Ueff **평균** 은 MP 값보다 조금 낮다 (평균 ≈ 5.2–5.3 · VASP PAW · 낱개 분포는 6.2 위까지 걸친다)'.
- **뒷받침되지 않는 문장**: '6.2 eV 는 선형 응답으로 정했다' · '6.2 가 이 계 (SDCP 물질) 에 옳다' · '이 논문의 U 를 QE 에 썼다'.
- **권고 꼴 (1저자 판단)**: "…with U = 6.2 eV for Ni 3d, the Materials Project default (Ref. [Moore 2024])" — 원출처까지 대려면 MP 문서 (ref [37] 이 대는 웹 문서) 를 함께. 'Ref. [56]' 자리에 이 논문이 들어갔는지 · 새 원고판 문장 꼴은 이 카드가 보지 못했다 [미확인].
- **이웃 카드 2차 확인**: `park2026_mattergen_…` "Ueff 6.2 (Ni 3d · MP 관례)" → 이 논문 Table I 과 맞음 · `jain2011_…` "6.2 의 논문 출처 = Moore 2024 Table I" → 맞음 (이 카드가 PDF 로 확인).

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

1. **SDCP 인용 하나를 닫는다** — 6.2 의 출처 라벨은 이 논문으로 맞다. 다만 이 논문은 6.2 를 '바꿔야 할 옛 맞춤값' 으로 다룬다 (p.2 · p.4). 리뷰어가 '왜 6.2 인가' 를 물으면 '고처리량 관례 (MP) 와 맞추려고' 가 답이 되고, '선형 응답 Ni 평균 (VASP) 은 Ueff ≈ 5.2–5.3 · U ≈ 5.6–5.8 이고 낱개는 넓게 흩어진다 (Fig. 2c)' 를 함께 알고 있는 편이 안전하다.
2. **U 민감도의 근거 범위** — SDCP 의 미실시 항목 (U 4 대 6.2) 을 할 때, 이 논문은 같은 원소 안에서도 U 가 ±0.8 eV 흩어진다는 것 (Ni Table V σ 0.797) 과 MP 값이 그 분포 위쪽 가장자리라는 것을 보여 준다. 값 자체는 QE 로 옮기지 않는다 (p.6).
3. **O-p 보정의 효과 근거** — Ni 만 보정하면 격자가 PBE 보다 나빠지고 O-p 를 더하면 1/3 로 준다 (LiNiPO₄ · VASP). 우리 원고가 Ni 화합물 격자 · 결합 길이를 실험과 견주는 문장을 쓴다면 이 한계를 단서로 달 자리다 [추정].
4. **물성 4축 · DEM 에는 말 없음**.

---

## 9. 적용 인사이트 (행동)

- **SDCP 원고**: 'U = 6.2 eV' 문장에 이 논문을 달 때 'Materials Project default' 를 문장에 넣어, 값이 이 논문의 계산값으로 읽히지 않게 한다. 1저자가 새 원고판 문장을 한 번 확인하면 닫힌다.
- **U 민감도 계획** (`kb/open_items.md` §S): 범위를 잡는 근거로 이 논문 Table V · I 분포를 위치로만 든다 (값 이전 금지 단서 함께).
- **DFT 보고 규약**: U 를 표에 적을 때 '형식 (Dudarev · Liechtenstein) · 코드 · 투영' 을 함께 적는다 — 이 논문 SI Table S1 이 왜 필요한지 보여 준다.

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지)

1. **Table I 대 Table V 불일치** [카드 산술]: 8 원소 모두 (U − J) 평균 ≠ 평균 Ueff (0.04–0.46 eV) · 표본 정의 없음 → Table I 값을 '주기율표 묶음 평균' 으로 인용하지 말 것.
2. **표본 수 세 가지**: '1000 넘게' (초록 p.1 · 서론 p.2 · III 절 첫 줄 p.4 · 결론 p.12) · '800 넘게' (Fig. 1 캡션 p.5) · Table V 합 814 [인쇄 · 카드 산술]. 집중 묶음 (Mn 285 · Fe 248 · Ni 149 · O 206) 을 더하면 1000 을 넘을 수 있으나 원문이 셈을 밝히지 않는다 [미확인].
3. **자기 일관 서술 엇갈림**: 본문 '두 번 만에 수렴' (p.10) ↔ SI '첫 번째에 이미 자기 일관' (SI p.4). Table S5 를 보면 Ni U 는 1 → 2 회 0.05 eV · J 0.13 eV · O U 0.57 eV 움직여 '첫 회 수렴' 이라 보기 어렵다 [카드 판정].
4. **Table S5 셀**: 1 회 격자 벡터 성분 2.34–2.37 Å (|a| ≈ 3.33 Å) → 2 · 3 회 2.23 Å (|a| ≈ 3.15 Å) [카드 산술]. SI §2.1 의 NiO AFM 원시 셀 성분 2.02 Å (|a| ≈ 2.86 Å) 과 다르고, 'MP U 6.2 로 이완한 셀' 이 왜 ≈ 16 % 큰지 설명이 없다 [미확인].
5. **Table S3 O J**: 1×1×1 · 2×1×1 이 값 · σ 까지 같음 (1.2290 ± 0.0345) — 복사 오류 의심 [카드 판정].
6. **부록 B ↔ Table V**: '오차 분석 결과는 Table V' 라 했으나 Table V 에는 분포 σ 만 있다 [인쇄 · p.13–14].
7. **Fig. 5 의 μeV 크기**: 캔팅 극소 깊이가 수십 μeV — 수렴 문턱 대비 신뢰도 언급 없음 · 실험 각의 10–25 % 만 재현 [판독] (원문: p.11 '훨씬 작다' · 결론 p.12 '50 % 보다 작다' [인쇄]) · 신뢰도 [미확인].
8. **오타**: p.10 n↑ 두 번 (뒤는 n↓) · p.13 'inversiooutlined' · SI p.4 'Lichtenstein'.
9. **이전성**: 원문 스스로 값이 VASP PAW 투영 · 의사퍼텐셜에 딸린다고 하고 (p.6 · SI Table S1), 랜덤 포레스트도 예측에 실패했다고 적었다 (p.9) → '원소별 표준 U' 로 쓰지 말 것.

---

## 11. 🗨️ Q&A 로그 (1저자가 물을 법한 것)

**Q1. 이 논문이 Ni U 6.2 eV 의 출처인가?** — '6.2 = MP 기본값' 의 논문 출처로는 맞다. Table I (p.6) · Table II (p.8) · SI p.4 에 MP Ni Ueff 6.2 가 [인쇄] 로 있다. 다만 이 논문이 계산한 값은 아니고, 원 출처는 MP 문서 (ref [37]) · 맞춤 방법은 Wang 2006 (ref [59]) 이다.

**Q2. 그럼 SDCP 에 'U = 6.2 eV [Moore 2024]' 로만 쓰면 되나?** — 그렇게만 쓰면 6.2 를 이 논문이 정한 값으로 읽을 수 있다. 'the Materials Project default' 를 문장에 넣는 편이 원문과 맞다 (§7-3).

**Q3. 이 논문의 Ni 선형 응답 값을 SDCP 에 써도 되나?** — 안 된다. 원문이 QE · ABINIT 로 옮길 수 없다고 적었다 (p.6 · `txt_p6_not_transferable_qe.png`). SDCP DFT 는 QE 다.

**Q4. 이 논문 기준으로 6.2 는 너무 큰가?** — 이 논문의 Ni 평균 Ueff (5.258 · Table I) 보다 0.94 eV 크고, 원문은 '1σ 를 살짝 넘는다' 고 했다 (p.6). Zhou 2004 범위 (5.10–6.93) 안이다 (Table II). 집중 묶음 낱개 Ni-d U 는 ≈ 0.4–7.5 eV 로 흩어져 6.2 위 점도 있다 [판독 · Fig. 2c] · NiO 에서 Ni_pv 의사퍼텐셜이면 U 5.92–6.15 (SI Table S1). '너무 크다' 고 판정하지는 않는다.

**Q5. 왜 MP 값이 덜 믿을 만하다고 하나?** — Ni 는 산화 환원 쌍 하나의 실험값으로만 맞췄기 때문 (p.4 · `txt_p4_mp_wang_redox.png`).

**Q6. J 는 SDCP 에 필요한가?** — SDCP 는 Dudarev (Ueff 하나) 라 J 를 따로 쓰지 않는다. 이 논문의 Ni J (≈ 0.4–0.7) 는 Ueff = U − J 로 이미 묶인다.

**Q7. O 에도 U 를 걸어야 하나?** — 이 논문은 LiNiPO₄ 에서 O-p U · J 가 격자 · 결합 길이를 실험에 가깝게 한다고 보였다 (Table IV). SDCP 의 관측량이 격자가 아니면 바로 이어지지 않는다. 판단은 1저자 몫 [추정].

**Q8. Table I 과 Table V 의 Ni 값이 왜 다른가?** — 원문이 말하지 않는다. (U − J) 평균과 Ueff 평균이 달라서 표본이 다른 것으로 보인다 [카드 산술 · §10-1].

**Q9. SI 가 빠진 것이 있나?** — 없다. ref [77] 이 나열한 SI 내용이 SI 10 쪽에 모두 있다.

**Q10. DEM 쪽에 쓸 것이 있나?** — 없다.

**Q11. '6.2' 는 원문 어디에 몇 번 나오나?** (검수 2026-12-18 · pdftotext 일반 · -layout 둘 다 본문 + SI 전수) — 숫자 6.2 는 본문 p.6 Table I 두 번 (Ni · **W** 의 MP Ueff) · p.8 Table II 한 번 (Ni-d 'Reported MP') · SI p.4 한 번 ('MP default Ueff for Ni-d of 6.2 eV') · p.14 'VASP version 6.2.1' (판 번호 · U 아님). 이 논문이 계산한 값으로서의 6.2 는 없다 [인쇄].

**Q12. 선형 응답 U 가 의사퍼텐셜 하나로 얼마나 바뀌나?** — 같은 NiO · 같은 atomwise 방식에서 Ni_pv 6.10 · Ni 5.27 · Ni_GW 1.50 eV (1×1×1 · SI Table S1) [인쇄]. 원문 결론: 같은 범함수라도 의사퍼텐셜이 다르면 옮길 수 없다 (SI p.2 · `txt_si2_pseudopotential.png`).

---

## 12. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- "U values … are not transferable: they cannot be tabulated, and must always be determined on a case-by-case basis." [인쇄 · p.2 · `txt_p2_not_transferable.png`]
- "We stress that these values are not transferable to studies that use DFT+U+J implementations in other codes." (QE · ABINIT 이름이 이어짐) [인쇄 · p.6 · `txt_p6_not_transferable_qe.png`]
- MP Ueff (Ni 6.2) 은 Wang *et al.* 방식으로 산화 환원 쌍 하나에 맞춘 값 [인쇄 · p.4 · `txt_p4_mp_wang_redox.png`] — 우리 말로 옮겨 쓸 것.
- 'O-p 보정을 더하면 LiNiPO₄ 격자 오차가 세 배 준다' [인쇄 · p.11 · `txt_p11_geometry_op.png`].
- ⛔ "Ni 3d U = 6.2 eV was determined by linear response (Moore *et al.* 2024)" — 쓰지 말 것.
- ⛔ 이 논문의 원소별 U · J 를 '표준 값' 으로 다른 코드에 옮겨 쓰는 문장.

---

## 13. [미확인] 목록 (본문 17 쪽 + SI 10 쪽 전수에 없음 · 또는 원문 밖)

- Table I 의 표본 정의 · Table V 와 어긋나는 까닭.
- '1000 넘게' 의 셈 (주기율표 + 집중 묶음 합인지).
- Table S5 첫 회 셀이 SI §2.1 셀보다 큰 까닭.
- MPContribs 에 올린 값의 범위 · atomate 작업 흐름 버전 (이 카드는 열어 보지 않음).
- SDCP 새 원고판에서 이 논문이 붙은 문장 · [56] 자리.
- 랜덤 포레스트 시험 정확도 수치.

### 본문이 가리키나 SI 에 없는 것

- 없음 (ref [77] 나열 항목 전부 SI 에 있음).

---

## 14. 참고문헌 — 우리가 더 볼 것 (litdb 에 없음 · `ls` · grep 확인)

- L. Wang, T. Maxisch, G. Ceder, *Phys. Rev. B* **73**, 195107 (2006) — ref [59] · MP Ueff 맞춤 방법 원전 (Jain 카드도 같은 원전을 가리킴).
- E. B. Linscott *et al.*, *Phys. Rev. B* **98**, 235157 (2018) — ref [5] · 스핀 분극 선형 응답 · 'scaled' / 'simple'.
- F. Zhou *et al.*, *Phys. Rev. B* **70**, 235121 (2004) — ref [29] · Table II 'Reported range'.
- M. Cococcioni, S. de Gironcoli, *Phys. Rev. B* **71**, 035105 (2005) — 선형 응답 원전 (본문 ref [4]).
- S. P. Ong, 'GGA+U calculations', MP 문서 — ref [37] · 6.2 의 원 출처 (웹 문서).

---

## 15. 용어집 (이 카드를 자립시키기 위해 · 뜻은 원문 쓰임 그대로)

- **Hubbard U · Hund J**: 국재 d (또는 O-p) 부분공간에 거는 보정의 두 매개변수 — U 는 같은 자리 전자끼리 밀어냄 · J 는 같은 스핀 교환 (식 2–4 · p.2–3).
- **Ueff (Dudarev 꼴)**: U − J 하나로 줄인 보정 (식 5). MP 기본값과 SDCP 의 QE 입력이 이 꼴이다.
- **Liechtenstein 꼴**: U · J 를 따로 두는 회전 불변 DFT+U+J (식 2–3). 이 논문의 계산은 이 꼴로 U · J 를 따로 낸다.
- **선형 응답 (LR)**: 자리 퍼텐셜 v 를 조금 바꿔 점유 n 의 응답 χ = ∂n/∂v 를 재고 U = χ₀⁻¹ − χ⁻¹ 로 얻는 법 (식 6–8 · Cococcioni 2005). χ₀ = 비자기 일관 (NSCF) 응답 · χ = 자기 일관 (SCF) 응답.
- **conventional ('scaled') · constrained ('simple')**: 스핀 분극 응답 행렬에서 U · J 를 뽑는 두 사상 (Linscott 2018 · p.4 · Fig. 3). 이 논문 기본 = conventional.
- **pointwise · atomwise · full 역변환**: 응답 행렬을 자리 · 스핀 단위로 얼마나 크게 묶어 뒤집느냐 (부록 A · 식 A1–A5). 기본 = atomwise.
- **m_l · n_l**: 자리 자화 (n↑ − n↓) 와 자리 점유 (n↑ + n↓) — Fig. 2 의 가로축.
- **MP 기본 Ueff**: Materials Project 가 Wang 2006 방식으로 실험 산화 생성 에너지에 맞춘 값 (Ni 6.2 · Co 3.32 · Fe 5.3 · Mn 3.9 …) (p.4 · Table I).
- **화학적 경도**: E(N+1) + E(N−1) − 2E(N) = 원자의 기본 띠틈 (식 12) — 원문은 U 를 '부분공간 투영 · 환경 가림을 받은 경도' 로 읽는다 (p.8).
- **캔팅 각**: LiNiPO₄ 반강자성 모멘트가 기울어진 각 (실험 7.8°) — 제약장 식 13 으로 각을 고정해 에너지를 셈 (Fig. 5).

---

## 🔗 관련 카드

- [`jain2011_formation_enthalpies_mixing_gga_ggau_calibration`](jain2011_formation_enthalpies_mixing_gga_ggau_calibration.md) — 같은 SDCP 업로드 묶음 S1 · MP GGA/GGA+U 혼합 보정 원전 (Ni 6.0 / 6.4 · 6.2 없음). ⚠ 그 카드 §🔗 의 'S2 카드는 아직 없다' 줄은 이 카드가 생기기 전 기록이다 (남의 카드라 고치지 않음 · 메인에 알림).
- [`park2026_mattergen_fluoride_ion_electrolyte`](park2026_mattergen_fluoride_ion_electrolyte.md) — Ni Ueff 6.2 를 MP 관례로 씀 (이 논문 Table I MP 칸과 같음).
- [`han2025_icep_binder_ultrahigh_loading_ncm811`](han2025_icep_binder_ultrahigh_loading_ncm811.md) — Jain 2011 U (Ni 6.0) 를 CASTEP 에 씀 → 코드 사이 U 이전의 실례 (이 논문 p.6 경고와 견줄 자리).
- [`xiao2019_cathode_coating_screening`](xiao2019_cathode_coating_screening.md) — MP 에너지 · U 관례 위의 고처리량 스크리닝.
- [`he2019_dft_for_battery_materials_review`](he2019_dft_for_battery_materials_review.md) — DFT+U 개관 (U 를 정하는 방법들의 맥락).
- [`haruyama2017_cation_mixing_co_diffusion_lco_lps`](haruyama2017_cation_mixing_co_diffusion_lco_lps.md) — 전이금속 산화물 양극 쪽 DFT+U 사용 예.

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 쪽 번호: PDF 쪽 = 인쇄 쪽 (본문 PDF 각 쪽 바닥 '014409-N' 과 맞춤 확인). SI 는 SI PDF 쪽.
- '6.2' 검색: 본문 Table I (p.6) · Table II (p.8) · SI p.4 — 세 곳 모두 MP 기본값으로서.
- Table I 차 칸 · Table II U − J · Table V 합 · Table I 대 V 어긋남 · Table S5 격자 벡터 크기를 다시 셈.
- [판독] 값은 Fig. 1 · 2 · 3 · 5 · 6 · S1 을 원해상도로 다시 열어 확인 (Fig. 5b U 5 / J 1 영점 1.6° → 1.7° 고침).
- 근거 문단 20 장 · 식 16 장을 한 장씩 열어 첫 · 끝 글자 잘림이 없음을 확인 (오른쪽 단 첫 글자 잘림 한 번 → x0 311 로 다시 자름 · `eq_A5` 머리글 들어감 → 다시 자름).
- **검수 (2026-12-18 · 크롭 · 값 다시 봄)**: 식 넷에 이웃 산문 조각이 들어가 있었다 — `eq_4` ('following') · `eq_6` ('then given by') · `eq_12` ('namely') · `eq_B4` ('propagation,') → 식 줄만 다시 자름. 글 둘은 인용 문장이 잘려 있었다 — `txt_p4_methods_a` (pymatgen 기본 세트 줄 빠짐) · `txt_si3_full_inversion` ('must be' 에서 끊김) → 문장 끝까지 다시 자름 (figures.json `recrop`). 같은 300 dpi.
- **검수 '6.2' · Ni U 전수** (pdftotext 일반 · -layout · 본문 + SI): §11 Q11. Ni 선형 응답 값의 '5.2–5.9' 꼴 서술을 '평균' 으로 좁히고 낱개 범위를 더함 (§0-1 · §0-2 · §7-1 · §7-3 · §8).
- **검수 쪽 고침**: Zn 족 11.6 eV = p.8 (p.7 아님) · 캔팅 '50 % 보다 작다' = 결론 p.12 · Table V 합 814 = 인쇄 'Total' 줄.
- SI 완전성: ref [77] 나열 대조 · 누락 없음.
