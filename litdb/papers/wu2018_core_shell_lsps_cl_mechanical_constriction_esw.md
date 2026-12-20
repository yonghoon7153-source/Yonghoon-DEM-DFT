<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-179 · 정독 218
     업로드 파일 = 'B4. Advanced sulfide solid electrolyte by core-shell structural design.pdf' (본문 11 쪽) + 'B4. Sup) Advanced sulfide solid electrolyte by core-shell structural design.pdf' (SI 24 쪽 · 인쇄 쪽 번호 없음 → 카드의 'SI p.N' 은 PDF 쪽). 서지는 본문 첫 쪽에서 직접 확인했다.
     SI 누락 없음 — 본문이 부르는 SI 항목 (Supp. Fig. 1–6 · 9–17 · Supp. Table 1 · SI 식 (11)) 이 전부 SI 안에 있다. Supp. Fig. 7–8 · Table 2–3 · 유도 식 전체는 본문이 부르지 않지만 SI 에 있다. ⚠ SI 안의 상호 참조 오류 셋은 §11 ⑧.
     ⚠ 분류: **SE · DFT 축** — DFT (MP 기준 VASP · 압력별 엔탈피) + Li 열린계 grand potential 껍질 + 코어-셸 부피 구속 연속체 식 + 합성 · STEM-EDS · CV · 전지 실험. **DEM · MPM 내용은 0** (입자 집단 · 압착 · 기공 · 접촉 없음 · '셸' 은 한 입자의 껍질이고 입자 사이 힘은 없다).
     이 논문은 우리 `tools/oxidation/constrained_esw.py` 계보 (Xin Li 그룹 구속 앙상블) 의 **첫 원전** 이다 — ε_RXN 식 (1) · (10) · K_eff 판정식 (9) 이 여기서 처음 활자로 나온다.
     크롭 72 장 = 그림 23 (본문 Fig. 1–6 · SI Fig. 1–17) + 표 3 (SI Table 1–3 · Table 1 · 3 재크롭 · Table 2 손 크롭) + 식 26 (본문 1–10 · SI 1–3 · 6–18) + 근거 문단 20 (전부 300 dpi). 도구 크롭 Fig. 3 · 6 · SI Fig. 1 · SI Table 1 은 잘못 잘려 다시 잘랐다.
     원해상도로 본 것: 그림 · 표 26 장은 한 장씩 · 식 26 장 · 글 20 장은 모음 띠로 전부 (첫 줄 · 끝 줄 · 이웃 줄 조각 확인 · 초록 · p.5 전지 문단은 문장 끝까지 다시 자름). Fig. 6 · SI Fig. 15 · 16 은 [판독] 값을 다시 읽으려고 한 번 더 열었다.
     표지: [인쇄] = 원문에 적힌 값 · [판독] = 그림 눈금에서 읽은 값 · [카드 산술] = 식을 밝힌 환산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음 또는 원문 밖 지식.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). 우리 구속 ESW 쪽도 값 없이 위치만 댄다. -->

# Advanced sulfide solid electrolyte by core-shell structural design — F. Wu, W. Fitzhugh, L. Ye, J. Ning, X. Li (*Nat. Commun.*)

> slug `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` · DOI `10.1038/s41467-018-06123-2` · type `mixed — exp (Li₉.₅₄Si₁.₇₄P₁.₄₄S₁₁.₇Cl₀.₃ 볼밀 40 h + 400–500 °C 8 h 소성 7 조 · XRD · SEM · TEM · STEM-EDS · CV · LTO 반고체 / 전고체 전지 · EIS) + DFT 구속 열역학 (MP 기준 VASP PAW 520 eV · 0–1 GPa 압축률 · 압력별 엔탈피 H(p) · pymatgen Li 열린계 grand potential 껍질 · 코어-셸 부피 구속 식 (1)–(10) · SI 유도 식 (1)–(18))` · PDF `litdb/inbox/B4. Advanced sulfide solid electrolyte by core-shell structural design.pdf` (+ `B4. Sup) …pdf`) · digested 2026-12-18 · status ✅ · 태그 **[외부]**

> elements: Li, Si, P, S, Cl (+ Ge · LGPS 압력 계산 · Ti · O · LTO 양극)
> methods: DFT, VASP, PAW, Materials Project, pymatgen, grand potential, convex hull, electrochemical stability window, reaction strain, compressibility, core-shell, mechanical constriction, STEM-EDS, cyclic voltammetry, EIS

> **저자**: **Fan Wu**¹ · **William Fitzhugh**¹ (공동 1저자 — *"These authors contributed equally"*) · Luhan Ye · Jiaxu Ning · **Xin Li\*** (Harvard SEAS · 교신 lixin@seas.harvard.edu) [인쇄 · p.1] · 접수 2018-02-09 · 수락 2018-08-16 · 게재 2018-10-02 [인쇄 · p.1 · p.10] · ©CC-BY 4.0 (원문 짧은 인용 가능 · 카드는 우리 말로 씀).
> **이웃 카드 (링크만)**: [`fitzhugh2019_ht_functionally_stable_interfaces_sulfide`](fitzhugh2019_ht_functionally_stable_interfaces_sulfide.md) (같은 그룹 · 계면판 전편) · [`fitzhugh2021_sei_design_constrained_ensemble`](fitzhugh2021_sei_design_constrained_ensemble.md) (refs 11–13 = 이 논문 포함 · 부피 회계 원전 질문) · [`wang2022_two_parameter_space_dendrite_constriction`](wang2022_two_parameter_space_dendrite_constriction.md) (ref 13 = 이 논문 · 'K_eff ≈ 20 GPa' 근거로 부름) · [`gilgonzalez2022_synergistic_cl_constricted_esw`](gilgonzalez2022_synergistic_cl_constricted_esw.md) (같은 틀의 Cl 계열판 · 우리 `constrained_esw.py` 가 따르는 논문) · [`kato2016_high_power_assb_lsipscl_superionic`](kato2016_high_power_assb_lsipscl_superionic.md) (같은 조성 Li₉.₅₄Si₁.₇₄P₁.₄₄S₁₁.₇Cl₀.₃ 의 25 mS cm⁻¹ 원전 = 이 논문 ref 13) · [`doux2020_pressure_effects_sulfide_se_jmca`](doux2020_pressure_effects_sulfide_se_jmca.md) (ref 14 = 이 논문 · '적층압 σ 효과' 로 부름) · [`zhu2015_esw_grand_potential_origin`](zhu2015_esw_grand_potential_origin.md) · [`ong2013_lgps_family_substitution`](ong2013_lgps_family_substitution.md) (ref 26) · [`schwietert2021_intrinsic_vs_decomposition_window_sse`](schwietert2021_intrinsic_vs_decomposition_window_sse.md) · [`jain2011_formation_enthalpies_mixing_gga_ggau_calibration`](jain2011_formation_enthalpies_mixing_gga_ggau_calibration.md) (MP 기준 에너지의 보정 원전). · **대조 문서**: `comparison_vs_ours.md` [Wu18CS] · §J-116 · §B② 행 (2026-12-21).
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로 (72 장 전부).

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

### 0-1. 판정 다섯

1. **분류 = SE · DFT 축 (§B② 기계 구속 창) · 방법 원전 · DEM 0**. 같은 조성 LSPS-Cl 을 소성 온도만 바꿔 코어-셸 미세구조를 만들고 CV 창을 잰 실험 + '분해하면 부피가 늘고, 셸이 그 팽창을 막으면 분해에 일이 든다' 는 구속 열역학. 입자 집단 · 압착 · 기공 · 접촉 · DEM 매개변수가 하나도 없다 → `comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 에 행을 만들지 않는다 (§8-2).
2. **우리에게 주는 핵심 = 식 셋의 원전**. ① 반응 변형 **ε_RXN = (V_d − V_SE)/V_SE** (식 (1) · p.2 · `eq_1.png`) ② 판정식 **|Δφ(p,μ)|/V > K_eff · ε_RXN · K_eff = (β_SE + β_shell)⁻¹** (식 (9) · p.7 · `eq_9.png` · SI 식 (17)–(18) · SI p.24) ③ 포장 효율 η 를 넣은 **ε_RXN = (V_d η⁻¹ − V_SE)/V_SE** (식 (10) · p.7). 우리 `constrained_esw.py` 의 '분해 구동력 + K_eff·ΔV' 꼴은 식 (9) 의 양변에 V 를 곱한 것과 같다 [카드 산술 · §8-1]. fitzhugh2021 · wang2022 카드가 '[추정] 을 떼려면 여기' 라고 남긴 그 원전이다.
3. **그러나 부피 회계의 빈칸은 이 논문으로도 안 메워진다** — V_d 에 Li 저장소의 Li 를 넣는지 · 휘발 산물 (S 등) 을 어떻게 두는지 · V 의 정규화 (원자당 · 화학식당) 가 본문 · SI 어디에도 없다 [미확인 · 전문 검색]. Li 열린계 grand potential (식 (3)) 을 쓰므로 Li 는 저장소와 주고받고 V_d 는 고체 산물 부피일 것이라는 읽기는 [추정] 으로 남는다. **'K_eff ≈ 20 GPa' 도 이 논문에 없다** — 인쇄된 GPa 값은 a-Si 쌍축 탄성률 ~140 · 셸 탄성률 ~75 · 코어 20–30 GPa 와 β_shell 3×10⁻² · ~10⁻¹ GPa⁻¹ 뿐이다 (p.8 · p.9 · §11 ⑥).
4. **실험 결과의 크기** — 7 조 모두 산화 시작 ≈ 3.1 V (2.87–3.20 V) · 환원 봉우리 ≈ 0.7 V (0.66–0.71 V) [인쇄 · Fig. 3f · SI Table 1] 로 창은 **같고**, 차이는 3.1 V 위 분해 전류의 **크기** 다 — 2.5–5 V 적분 450 · 460 · 470 °C 는 0.25–0.41 VA g⁻¹ (가벼움) · 400 °C 4.8 (중간) · 480–500 °C 70–188 (심함) [인쇄 · p.5 · Fig. 3f]. 셸의 Si 가 많을수록 (450 °C ~40 at% → 500 °C <10 at%) 분해가 적다 [인쇄 · p.3 · Fig. 2c]. 그래서 '0.7–3.1 V 안정 · 5 V 까지 준안정' (초록).
5. **수치를 그대로 옮기면 안 되는 이유 넷** — ① 계산 창 '0.7–3.1 V (Fig. 6b · β_shell 3×10⁻²)' 의 아래 가장자리를 그림에서 다시 읽으면 ≈ 0.2–0.3 V 다 [판독 · §11 ①] — 실험 창과 같은 숫자를 계산이 '재현' 했다고 읽지 않는다. ② β_shell 값은 구형 코어-셸 모델에서 왔다는데 셸 두께 · 반경 · 식이 없다 [미확인]. ③ 계산 조성 (Li₁₀SiP₂S₁₂ · Li₁₀Si₁.₅P₁.₅S₁₁.₅Cl₀.₅ · Li₁₀Si₁.₅P₁.₅S₁₂) ≠ 실험 조성 (Li₉.₅₄Si₁.₇₄P₁.₄₄S₁₁.₇Cl₀.₃) (p.8 Fig. 6 캡션). ④ σ 는 **1 MPa 한 압력에서만** 쟀고 (3.1 mS cm⁻¹ · 460 °C) '더 높은 압력이면 더 높을 수 있다' 고만 적었다 (p.5–6 · SI Fig. 10) — 적층압 효과를 잰 논문이 아니다 (doux2020 인용과 다름 · §8-3).

### 0-2. ★ 고른 의도 대조 (1저자 말: "첫번째 논문이고 dft, dem 잘 분류해서 써줭" · "본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘" · 목록 근거 = `_curation/wishlist.md` 12 행 · fitzhugh2021 · wang2022 · fitzhugh2019 카드의 '다음에 읽을 것')

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT 쪽으로 쓸 것이 있나 | **채움** (방법 원전 · 값 대조는 위치만) | 식 (1)–(10) (p.2 · p.7) · SI 유도 (SI p.23–24) · DFT 설정 (p.10 · `txt_p10_dft_methods.png`) · Fig. 6 · SI Fig. 15–17 · Table 2 |
| DEM 쪽으로 쓸 것이 있나 | **없음** | 입자 집단 · 압착 · 기공 · 접촉 0 · '셸' 은 한 입자의 껍질 |
| ε_RXN · 기준 부피의 식 (fitzhugh2021 ⑦ · wang2022 ⑤) | **채움** | 식 (1) ε = (V_d − V_SE)/V_SE · 식 (10) η 판 · 값 56.2 % (0 V) · 21.5 % (3.5 V) [인쇄 · p.6] |
| Li 를 부피에 세나 · 휘발 산물을 어떻게 두나 | **없음** | 전문 검색 0 건 → [미확인] (§14) · 0 V 산물 Li₃P · Li₂₁Si₅ · Li₂S · 3.5 V 산물 P₂S₅ · SiS₂ · S 만 적힘 |
| 'K_eff ≈ 20 GPa' 의 근거 (wang2022 ref 13) | **없음** | GPa 값 전수: 140 · 75 · 20–30 (코어 탄성률) · β 두 값뿐 — 20 GPa 를 K_eff 로 적은 곳 0 |
| 적층압이 σ 에 주는 효과 (wishlist · doux2020 ref 14) | **없음** | σ 는 1 MPa 에서만 · '더 높은 압력이면 더 높을 수 있다 (ref 27) · 우리는 안 걸었다' (p.5–6 · `txt_p6_pressure_not_applied.png`) |
| SI 누락 | **없음** | 본문이 부르는 SI 항목 전부 있음 · SI 안 상호 참조 오류 3 (§11 ⑧) |

---

## 1. 한 줄 요약

같은 조성 LSPS-Cl 을 400–500 °C 에서 구워 Si 많은 비정질 셸 + 결정 코어를 만들면 산화 분해 전류가 수백 배 줄어 '0.7–3.1 V 안정 · 5 V 까지 준안정' 이 되고, 그 까닭을 '분해 산물이 부피가 커서 (ε_RXN 최대 56 %) 단단한 셸 안에서는 남은 전해질을 눌러야 분해할 수 있다 → |Δφ|/V > K_eff ε_RXN 일 때만 분해' 라는 구속 열역학으로 설명한다.

---

## 2. 메타

| 항목 | 값 |
|---|---|
| 서지 | F. Wu, W. Fitzhugh, L. Ye, J. Ning, X. Li, *Nat. Commun.* **9**, 4037 (2018) · DOI 10.1038/s41467-018-06123-2 [인쇄 · p.1] |
| 분량 | 본문 11 쪽 (Fig. 1–6 · 식 (1)–(10) · refs 40) · SI 24 쪽 (Supp. Fig. 1–17 · Table 1–3 · Notes · 유도 식 (1)–(18)) |
| 계 (실험) | Li₉.₅₄Si₁.₇₄P₁.₄₄S₁₁.₇Cl₀.₃ (LSPS-Cl · Kato 2016 조성) · 소성 400 · 450 · 460 · 470 · 480 · 490 · 500 °C · 각 8 h · 천천히 식힘 [인쇄 · p.9 Methods] |
| 계 (계산) | Li₁₀SiP₂S₁₂ (LSPS) · Li₁₀Si₁.₅P₁.₅S₁₁.₅Cl₀.₅ (LSPSC) · Li₁₀Si₁.₅P₁.₅S₁₂ (LS+PS) · LGPS (압력 0 · 1 · 10 · 20 GPa) [인쇄 · Fig. 6 캡션 · SI Fig. 15–16] |
| 역할 분담 | 저자 기여 문단: 실험 (F. Wu · L. Ye · J. Ning) · 이론 · 계산 (W. Fitzhugh) · 기획 (X. Li) [인쇄 · p.10 — 세부 문장은 원문 그대로 확인 못 함 → [미확인]] |
| 같은 그룹 후속 | fitzhugh2019 (계면 HT) · fitzhugh2021 (구속 앙상블 계면판 · K_crit) · wang2022 (Li 금속 쪽 E_hull · K\*) · gilgonzalez2022 (Cl 계열 구속 ESW) |
| 분류 | SE · DFT 축 · 방법 원전 · DEM 0 |

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. 합성 · 구조 (본문 p.3 · p.9 · Fig. 1 · Fig. 2 · SI Fig. 1–4 · `fig_1.png` · `fig_2.png` · `txt_p3_shell_si_s_content.png`)

| 양 | 값 | 표지 · 위치 |
|---|---|---|
| 원료 · 공정 | Li₂S · P₂S₅ · SiS₂ · LiCl → ZrO₂ 유성 볼밀 40 h (Ar) → 유리관 밀봉 · 소성 8 h · 서랭 | [인쇄 · p.9] |
| XRD | 7 조 모두 P4₂/nmc (137) 로 지수 매김 · 소성 온도에 따라 분말 색이 바뀜 | [인쇄 · Fig. 1 캡션] |
| 미세구조 | SEM · TEM 으로 450 · 460 · 480 · 500 °C 모두 코어-셸 | [인쇄 · Fig. 2a–b] |
| 셸 상 | 비정질 (TEM 회절 · LSPS460) · 셸 안에 단결정 입자 박힘 (HRTEM · LSPS450) | [인쇄 · SI Fig. 1 · 2] |
| 셸 Si · S | 450 → 500 °C 에서 셸 Si **~40 → <10 at%** · S **~40 → ~80 at%** | [인쇄 · p.3] |
| 코어 조성 | 변화 작음 · 본문 p.8 은 '코어 Si <10 at%' | [인쇄 · p.3 · p.8] |
| 코어 Si (그림) | 480 °C ≈ 12.3 · 500 °C ≈ 16.7 at% 로 읽힘 — 본문 '<10' 과 어긋남 | [판독 · Fig. 2c · §11 ④] |
| 셸 안 입자 Si | 450 ≈ 60 · 460 ≈ 36 · 480 ≈ 45 · 500 ≈ 21 at% | [판독 · SI Fig. 4] |
| Li | EDS 로 안 보임 (조성은 Si · P · S · Cl 만) | [인쇄 · SI Fig. 4 캡션] |
| 셸 두께 · 입자 크기 | 본문 숫자 없음 (SI Fig. 3 눈금 막대 0.8 µm 뿐) | [미확인] |

### 3-2. CV — 창과 분해 크기 (본문 p.4–5 · Fig. 3 · SI Fig. 5–6 · SI Table 1 · `fig_3.png` · `tab_S1.png` · `txt_p5_cv_onsets.png` · `txt_p5_integrated_current.png`)

셀: Li / 유리섬유 / LSPS-Cl + C / Au · 0.1–2 V 와 1–5 V 따로 · 0.1 mV s⁻¹ · 전류는 LSPS-Cl 1 g 당 [인쇄 · p.9].

| 소성 °C | 환원 봉우리 (V) | 산화 시작 (V) | 2.5–5 V 적분 (VA g⁻¹) | 원문 분류 |
|---|---|---|---|---|
| 400 | 0.66 | 3.15 | 4.776 | 중간 |
| 450 | 0.66 | 3.16 | 0.249 | 가벼움 |
| 460 | 0.68 | 2.87 | 0.376 | 가벼움 |
| 470 | 0.71 | 3.09 | 0.414 | 가벼움 |
| 480 | 0.69 | 3.04 | 69.633 | 심함 |
| 490 | 0.67 | 3.20 | 105.195 | 심함 |
| 500 | 0.68 | 3.06 | 187.983 | 심함 |

[인쇄 · Fig. 3f 그림 안 숫자 · SI Table 1 · p.5]. 시작 전압은 바닥선과 전류 곡선의 접선 교점 (SI Fig. 5 캡션), 적분은 곡선 아래 넓이 (SI Fig. 6 캡션). 가벼움 셋과 심함 셋의 적분 비는 ≈ 170–750 배 [카드 산술 · 69.6/0.414 … 188/0.249] — 원문 'several hundred times smaller'.

- 3.1 V 위 450–470 의 전류는 3.1–3.5 V 의 봉우리 둘 (≈ 0.5 A g⁻¹) 뒤 5 V 까지 낮게 유지 [판독 · Fig. 3c · 3e 가운데]. 원문은 이를 '분해가 억눌려 5 V 까지 준안정' 으로 읽는다 (p.5).
- 1–10 V 로 넓힌 LSPS460 의 적분 4.91562 VA g⁻¹ 도 LSPS500 의 1–5 V 값 (187.98299) 보다 훨씬 작다 [인쇄 · SI p.22 Notes c · SI Fig. 13].

### 3-3. 전지 (본문 p.5–6 · Fig. 4 · Fig. 5 · SI Fig. 7–9 · 11–14 · `fig_4.png` · `fig_5.png` · `txt_p5_battery_480_500_fail.png` · `txt_p6_allsolid_4V.png`)

| 셀 | 결과 | 표지 |
|---|---|---|
| 반고체 LTO+LSPS-Cl+C / LSPS-Cl 막 / 유리섬유 (+ LiPF₆ EC/DMC 한 방울) / Li · 1–5 V | 400 · 450 · 460 · 470 은 5 V 까지 충전 · 여러 사이클 · 400 은 첫 충전 4 V 에서 불룩 | [인쇄 · p.5] |
| 같은 셀 · 480 · 490 · 500 | 4 V 위로 충전 못 함 · 첫 사이클 안에 실패 | [인쇄 · p.5] |
| 20 번째 사이클 | 1.5 V 충전 평탄부가 450 · 460 · 470 은 평평 · 400 은 크게 일그러짐 · 용량도 400 이 빨리 감소 | [인쇄 · p.5 · Fig. 4c–d] |
| dQ/dV | 고전압 봉우리는 LSPS 에서 · 0.7 V 봉우리는 액체 전해질 탓 아님 | [인쇄 · SI Fig. 7 · 8 캡션] |
| 전고체 LTO+LSPS460+C / LGPS / LPS 덮은 Li · 0.1 C | 4 V 까지 충전 | [인쇄 · p.6 · Fig. 5a] |
| 같은 셀 · LSPS500 | ~3.6 V 에서 실패 · 고체 CV 에서 ~3.5 V 부터 분해 | [인쇄 · p.6 · Fig. 5b · d] |
| 분리막 색 | 1–5 V CV 뒤 460 은 거의 흰색 · 500 은 검음 · 검은 곳 EDS 에 Si · P · S · Cl | [인쇄 · SI p.22 · SI Fig. 11 · 14 · Table 3] |

### 3-4. 이온 전도도 (본문 p.5–6 · SI Fig. 10 · p.9 Methods · `fig_S10.png` · `txt_p5_conductivity.png` · `txt_p6_pressure_not_applied.png` · `txt_SIp11_impedance_1MPa.png` · `txt_p9_impedance_method.png`)

| 양 | 값 | 표지 |
|---|---|---|
| σ (실온) | 460 °C **3.1** · 400 °C 2.28 · 480 °C 2.39 mS cm⁻¹ | [인쇄 · p.5] |
| 측정 압력 | **1 MPa** (낮은 압력) · 셀 두께 800–900 µm · 탄소-LSPS 층은 두께의 ~2 % | [인쇄 · SI Fig. 10 캡션] |
| 펠릿 성형 | 0.6 ton · 0.316 cm² 냉간 압착 → **≈ 186 MPa** | [인쇄 · p.9] · [카드 산술 · 0.6 × 1000 × 9.81 N / 0.316 cm²] |
| EIS | Solartron 1470E + 1455 FRA · 100 Hz – 1 MHz · 10 mV | [인쇄 · p.9] |
| 압력 | '더 높은 압력이면 더 높은 σ 를 얻을 수 있다 (ref 27) — 우리는 걸지 않았다' | [인쇄 · p.5–6] |
| 비교 | 같은 조성의 보고값 25 mS cm⁻¹ (ref 13 = Kato 2016) | [인쇄 · p.2] — 이 논문 측정값은 그 ~1/8 [카드 산술] |

### 3-5. 이론 — 반응 변형 · 구속 판정 (본문 p.2 · p.6–7 · SI p.23–24 · `eq_1.png`–`eq_10.png` · `eq_S1.png`–`eq_S18.png` · `txt_p2_reaction_strain_56pct.png` · `txt_p2_beta_shell_geometry.png` · `txt_p6_reaction_strain_56_21.png` · `txt_p7_rigid_shell_inequality.png` · `txt_p7_isobaric_isovolumetric_limits.png`)

| 식 | 내용 | 위치 |
|---|---|---|
| (1) | ε_RXN = (V_d − V_SE)/V_SE > 0 — 분해 산물 부피 V_d · 처음 전해질 부피 V_SE | p.2 |
| (2) | β_shell = (1/V_core) ∂V_core/∂p — 셸 재료의 압축률이 아니라 코어-셸 구조의 **유효** 압축률 (곡률 · 두께 포함) | p.2 |
| (3) | Φ(p, μ_Li) = H(p) − μ_Li N_Li — Li 열린계 grand potential (H 는 DFT 엔탈피) | p.6–7 |
| (4) | Δφ_V(μ) = x_SE φ_SE(p,μ) + x_d φ_d(p,μ) − φ_SE(0,μ) — 완전 강체 셸 안 분해 에너지 | p.7 |
| (5) | x_d V_d(p) + x_SE V_SE(p) = V_SE(p=0) = V_core — 부피 보존 | p.7 |
| (6) | Δφ_V ≈ (pβ_SE/ε_RXN)[Δφ(p,μ)] + [φ_SE(p,μ) − φ_SE(0,μ)] — 분해 시작 (x_d ≪ 1) 에서 x_d(p) = pβ_SE ε_RXN⁻¹ | p.7 |
| (7) | 강체 셸: \|Δφ(p,μ)\| > ε_RXN/(pβ_SE) · [φ_SE(p,μ) − φ_SE(0,μ)] | p.7 |
| (8) | 탄성 셸: 분모가 p(β_SE + β_shell) — β_shell → ∞ 등압 (셸 없음) · → 0 등부피 (이상 셸) | p.7 |
| (9) | p → δp 극한 · V = ∂_p φ: **\|Δφ(p,μ)\|/V > K_eff ε_RXN · K_eff = (β_SE + β_shell)⁻¹** — '응력-변형률 꼴' | p.7 |
| (10) | 산물 포장 효율 η: ε_RXN = (V_d η⁻¹ − V_SE)/V_SE — 다결정 산물은 꽉 안 차므로 식 (1) 은 과소 | p.7 |
| SI (1)–(11) | V_core(p) ≈ V⁰ + β_shell V⁰ p · V_i(p) ≈ V_i⁰ − β_i V_i⁰ p 대입 · x_d ≪ 1 에서 **x_d(p) ≈ p(β_shell + β_SE)/ε_RXN** (SI 식 (11)) | SI p.23 |
| SI (12)–(18) | 분해 조건 · δφ_SE/δp = V_core · **\|Δφ(δp,μ)\|/V_core ≈ \|Δφ(0,μ)\|/V_core > K_eff ε_RXN** (SI 식 (18)) | SI p.23–24 |

값 [인쇄 · p.2 · p.6]: LSPS 는 Li 금속 대비 **0 V 에서 Li₃P · Li₂₁Si₅ · Li₂S 로 ε = 56.2 %** · **3.5 V 에서 P₂S₅ · SiS₂ · S 로 ε = 21.5 %**. LGPS 와 도핑 유도체도 비슷하다고만 적음.

### 3-6. 계산 결과 — Fig. 6 (본문 p.7–8 · `fig_6.png` · `txt_p8_amorphous_si_beta_shell.png` · `txt_p8_window_shell_modulus_core_si.png` · `txt_p9_si_rich_strain.png`)

| 패널 | 원문 | 다시 읽은 값 |
|---|---|---|
| 6a 등압 0 GPa 분해 에너지 (LSPS · LS+PS · LSPSC) | 도핑 · 조성과 상관없이 좁은 창 · LGPS 와 비슷 | LSPS 최저 ≈ −0.01 eV/atom 이 μ ≈ −2.05 … −1.75 eV 에서만 → 창 ≈ 1.75–2.05 V · LS+PS · LSPSC 는 최저가 0 을 살짝 넘음 (≈ +0.02) [판독] |
| 6b 창 vs β_shell (10⁻³ – 10⁰ GPa⁻¹) | 왼끝 = 완전 강체 (등부피) · 오른끝 = 셸 없음 (등압) | 10⁻³ 에서 ≈ 0–3.7/3.9 V · ≈ 2×10⁻² 까지 위 가장자리 0 · 오른끝 ≈ 1.6–2.15 V [판독] |
| 6b · β_shell ≈ 3×10⁻² (원문 추정값) | '0.7–3.1 V' (p.8) | 위 가장자리 μ ≈ −0.1 … −0.3 · 아래 ≈ −3.1 … −3.2 → **≈ 0.2–0.3 V – 3.1 V** [판독 · §11 ①] |
| 6b · β_shell ≈ 10⁻¹ (셸 탄성률 ≈ 코어 20–30 GPa) | '셸 없음보다 여전히 훨씬 넓다' | ≈ 1.2–2.65 V (셸 없음 ≈ 1.6–2.15 V 와 대비) [판독] |
| 6c 포장 효율 η = 100 · 90 · 75 % | η 가 작을수록 창이 더 열림 · 0–5 V 만 고려 | η 75 % 는 아래 가장자리가 ≈ 3×10⁻² 까지 −5 eV (5 V) 에 붙음 [판독] |
| Si 많은 쪽 | Li₁₀Si₁.₅P₁.₅S₁₂ 가 Li₁₀SiP₂S₁₂ 보다 ε 2.3–3.6 % 큼 | [인쇄 · p.9] |
| β_shell 추정 | 구형 코어-셸 모델 · 셸 탄성률 ~75 GPa (Si ~40 at% · SI Fig. 17 관계) → β_shell ~3×10⁻² GPa⁻¹ · a-Si 쌍축 탄성률 ~140 GPa (refs 29–30) | [인쇄 · p.8] |

[카드 산술] K_eff = (β_SE + β_shell)⁻¹ ≤ 1/β_shell 이므로 β_shell 3×10⁻² 면 **K_eff ≤ 33 GPa**, 10⁻¹ 이면 **≤ 10 GPa**. β_SE 값은 원문에 없어 K_eff 자체는 못 정한다. 또 75 GPa 셸 → β_shell 3×10⁻² (= 1/33) · 20–30 GPa 셸 → ~10⁻¹ 이므로 유효 압축률이 재료 압축률 (1/75 · 1/25) 의 ≈ 2–2.5 배 — 얇은 셸 기하가 들어간 값으로 보인다 [카드 산술 · 기하는 원문에 없음].

### 3-7. 계산 결과 — LGPS 직접 가압 (SI p.16–17 · 20 · SI Fig. 15–16 · SI Table 2 · `fig_S15.png` · `fig_S16.png` · `tab_S2.png`)

| 압력 | SI Fig. 15 캡션 창 | 그림에서 다시 읽은 창 |
|---|---|---|
| 0 GPa | 1.75–2.2 V | ≈ 1.75–2.0 V (SI Fig. 16 위 가장자리 ≈ 2.0) [판독] |
| 1 GPa | 1.7–2.28 V | 캡션과 대체로 맞음 [판독] |
| 10 GPa | 위 > 2.5 · **아래 1.75 V** | 안정 구간 μ ≈ −2.5 … −1.15 → **아래 ≈ 1.15 V** (SI Fig. 16 도 ≈ 1.15–1.2) [판독 · §11 ②] |
| 20 GPa | 0.495 V – > 2.5 V | μ ≈ −0.5 까지 안정 · 단 바닥 분해 에너지가 0 이 아니라 ≈ 0.05 eV [판독] |

SI Table 2 = 계마다 H(p) (0 · 1 · 10 · 20 GPa) · LGPS −108.0921 · −105.0711 · −81.32142 · −58.76544 eV [인쇄 · SI p.20] — 단위 기준 (화학식당?) 은 안 적힘 [미확인]. 원문 결론: '큰 압력을 걸면 황화물 창이 상당히 넓어진다' (p.7).

---

## 4. ★ 절별 결과 (원문 절 순서)

| 절 (쪽) | 원문이 보인 것 | 근거 | 카드 판정 |
|---|---|---|---|
| 초록 (p.1) | 합성 변수 → 코어-셸 조성 → 창 0.7–3.1 V · 준안정 5 V · 이전 예측 1.7–2.1 V 보다 넓음 · 부피 구속으로 설명 | `txt_p1_abstract_window.png` | 실험 창 (CV) 과 계산 창이 같은 숫자로 쓰임 → §11 ① |
| 서론 (p.1–2) | 황화물 = 높은 σ · 낮은 기계 강성 · 좁은 창 (refs 23–26 · LGPS 1.7–2.1 V) · LSPS-Cl 25 mS cm⁻¹ (ref 13) | 본문 | '1.7–2.1 V' 는 LGPS 계산 · 측정 창 (LSPS-Cl 아님) [추정 · refs 23–26 = Han · Mo · Ong] |
| 이론 근거 (p.2) | 식 (1) ε_RXN · LSPS 최대 56 % · 식 (2) β_shell = 구조의 유효 압축률 · 셸 압축률이 낮으면 분해가 억눌림 · 'a-Si 의 높은 Young 률' | `txt_p2_reaction_strain_56pct.png` · `txt_p2_beta_shell_geometry.png` | 원전 ✅ · Young 률 ↔ p.8 쌍축 탄성률 낱말 어긋남 (§11 ⑤) |
| 특성 분석 (p.3) | 7 조 XRD 같은 상 · 코어-셸 · 셸 Si ~40 → <10 % · S ~40 → ~80 % (450 → 500 °C) | Fig. 1–2 · SI Fig. 1–4 | 수치 ✅ · 코어 Si 그림 ↔ 본문 (§11 ④) |
| CV (p.4–5) | 창 ≈ 0.7–3.1 V 모두 같음 · 분해 크기만 다름 → 가벼움 / 중간 / 심함 세 무리 | Fig. 3 · SI Fig. 5–6 · Table 1 | 표 ✅ · Fig. 3 캡션 · 축 오류 셋 (§11 ③) |
| 반고체 전지 (p.5) | 가벼움 · 중간 무리만 5 V 까지 여러 사이클 · 심함 무리는 4 V 못 넘김 | Fig. 4 · SI Fig. 7–9 | ✅ · Fig. 4a 캡션 (§11 ③) |
| σ (p.5–6) | 460 °C 3.1 mS cm⁻¹ 최고 · 1 MPa · 고압 안 걸음 | SI Fig. 10 | ✅ · 적층압 연구 아님 |
| 전고체 전지 (p.6) | LSPS460 양극 4 V · LSPS500 ~3.6 V 실패 · 반고체와 같은 경향 | Fig. 5 · SI Fig. 11–14 | ✅ |
| 이론 계산 (p.6–7) | ε 56.2 % (0 V) · 21.5 % (3.5 V) · LGPS 직접 가압 창 확대 · 식 (4)–(9) 강체 → 탄성 셸 → K_eff ε 판정 | 식 · SI Fig. 15–16 · SI 유도 | 식 ✅ · SI Fig. 15 캡션 10 GPa 값 (§11 ②) |
| Fig. 6 · 식 (10) (p.7–8) | 등압은 좁음 · 셸이 단단하면 크게 넓어짐 · η 가 작으면 더 넓어짐 | Fig. 6 | 경향 ✅ · 3×10⁻² 의 아래 가장자리 (§11 ①) |
| 고찰 — 세 조건 (p.7) | ① 셸 유효 압축률 낮게 ② 전해질 압축률 낮게 ③ ε_RXN 크게 · ②③ 은 전해질 고유 · ① 은 미세구조 | `txt_p7_three_conditions.png` | 설계 규칙 ✅ (우리 축 후보와 닿음 · §9) |
| 고찰 — Si (p.7–8) | MP Li-Si-P-S 쌍축 탄성률은 Si ↑ 로 ↑ · S · P ↑ 로 ↓ (SI Fig. 17) → Si 과잉이 유리 · β_shell ~3×10⁻² → 0.7–3.1 V | SI Fig. 17 · p.8 | 모델 기하 없음 (§11 ⑦) |
| 고찰 — 부동태막 (p.9) | 기존 '부동태막' 도 같은 코어-셸일 수 있음 · 화학적 부동태로는 Li 화학 퍼텐셜이 그대로라 효과 적음 · 단단하면 기계적 안정화 | 본문 | 주장 · 계산 없음 [인쇄] |
| 고찰 — 에너지 항 (p.9) | 창 안에서는 δU_strain ≥ \|δΔG_reaction\| 이라 실제 분해 · 내부 압력 · 부풂이 0 · Li 배열 엔트로피 · 결함 · 표면 · 동역학 항도 가능 | 본문 | 엔트로피 항은 추측 (계산 없음) |
| 고찰 — 설계 (p.9) | 셸 βshell 은 두께 · 곡률 · 코어 부피의 복잡한 함수 · 실제 분말은 β_shell 분포 · 셸 σ 가 낮으면 얇고 단단한 셸 · 압력을 거는 셀 설계도 같은 원리 | 본문 | 위치만 |
| Methods (p.9–10) | 합성 · CV · 전지 · EIS · DFT (MP 기준 · VASP PAW 520 eV · k 1000/atom · 압축률 0–1 GPa 평균 · 외부 응력으로 H(p)) · pymatgen 껍질 · 등부피 = lim x_d → 0 | `txt_p10_dft_methods.png` | §5 |

---

## 5. DFT / 계산 방법 ★ (본문 p.10 · `txt_p10_dft_methods.png`)

### 5-1. 적힌 것

- Materials Project 와 비교되도록 **MP 기준 (ref 31)** 으로 모든 DFT 계산 · VASP · 권장 PAW 의사퍼텐셜 · 컷오프 **520 eV** · k 점 **1000 / atom** [인쇄].
- 압축률 = **0–1 GPa 사이 평균** 압축률을 이산 계산 · 엔탈피는 이완 · SCF 의 응력 텐서에 외부 응력을 더해 여러 압력에서 [인쇄].
- pymatgen 상도 모듈로 원소계마다 볼록 껍질 · Li 빼기 (산화) · 넣기 (환원) 반응을 식 (3) 의 자유에너지로 (ref 38 = Ong 2008 Li-Fe-P-O₂) [인쇄].
- 등압 계산 (SI Fig. 15–16): 모든 압력에서 LGPS 와 분해 산물의 H(p) 를 계산 → 식 (3) 으로 껍질 [인쇄].
- 등부피 계산: 분해 시작 (lim x_d → 0 · p = 0) 만 본다 [인쇄]. MP API (ref 39) 로 결정 자료 · 쌍축 탄성률은 Poisson 비와 K_VRH 로 (ref 40 = de Jong 2015) [인쇄].

### 5-2. 수준이 섞이는 자리 (카드 판정)

- **Fig. 6 의 창은 직접 가압 DFT 가 아니다** — 0 GPa 등압 분해 에너지 + 압축률 (0–1 GPa 평균) + 식 (8)–(9) 의 1 차 근사로 그린 것 [추정 · 본문 p.7 '아래 형식에 따른 추가 분석']. 직접 가압 (H(p)) 은 LGPS (SI Fig. 15–16) 에만 있다.
- **β_SE (코어 압축률) 값 · ε_RXN 의 전압별 값 · Δφ/V 의 정규화** 는 그림 밖으로 나오지 않는다 → 같은 식을 다시 돌려도 원문 숫자와 맞춰 볼 수 없다.
- MP 기준 = GGA/GGA+U 혼합 보정 (jain2011 계보) 을 따른다는 뜻이지만, 원소가 Li-Si-P-S-Cl 이라 +U 항은 들어가지 않는다 [추정 · 원문 밖].

### 5-3. 안 적힌 것

- 교환상관 범함수 이름 (MP 기준이면 PBE [추정]) · vdW · 스미어링 · 수렴 기준 · 셀 크기 · Li/Si/P 무질서 처리 (LSPS 부분 점유) [미확인].
- Cl 도핑 조성 (LSPSC) 의 구조 모델 · 몇 개 배열 중 최저인지 [미확인].
- V 의 기준 (원자당 · 화학식당) · Li 저장소 Li 의 부피 회계 · 휘발 산물 (S) 처리 [미확인].
- 구형 코어-셸 모델의 식 · 셸 두께 · 반경 · 셸 Poisson 비 [미확인].
- MP 자료 판 (2018 이전 스냅샷) [미확인 · 우리 도구도 스냅샷 판을 남기지 않음 → citation_hazards 항목 위치].

---

## 6. Figure set ★ (크롭 72 장 = `litdb/figures/wu2018_core_shell_lsps_cl_mechanical_constriction_esw/`)

| 크롭 | 쪽 | 내용 (패널은 실제 그림 대조) | 쓰임 |
|---|---|---|---|
| `fig_1.png` | p.3 | 7 조 분말 색 사진 + XRD 7 줄 (P4₂/nmc) | 같은 상 확인 |
| `fig_2.png` | p.3 | a SEM · b TEM (450 · 460 · 480 · 500) · c STEM-EDS 셸 · 코어 Si · S at% 막대 | 셸 조성 · §11 ④ |
| `fig_3.png` | p.4 | a 0.1–2 V CV (축은 0–2.5 V) · b 1–5 V CV · c b 의 확대 (세로 0–0.6) · d 400 · 470 · 500 접선과 넓이 · e 같은 셋의 2.5–5 V 넓이 · f 온도별 막대 (환원 봉우리 · 산화 시작) + 적분 선 | §3-2 · §11 ③ |
| `fig_4.png` | p.5 | a 400 · 450–470 첫 사이클 · b 480–500 첫 사이클 · c 20 번째 · d 20 사이클 용량 | §3-3 · §11 ③ |
| `fig_5.png` | p.6 | a · c LSPS460 전고체 전지 · CV · b · d LSPS500 | §3-3 |
| `fig_6.png` | p.8 | a 등압 0 GPa 분해 에너지 · b 창 vs β_shell · c 창 vs η | §3-6 · §11 ① |
| `fig_S1.png` – `fig_S4.png` | SI p.2–5 | 셸 회절 (비정질) · 셸 안 단결정 · EDS 채취 자리 그림 · EDS 막대 (400 · 450 · 480 · 500) | 구조 |
| `fig_S5.png` · `fig_S6.png` | SI p.6–7 | 7 조 시작 전압 접선 · 적분 넓이 | §3-2 |
| `fig_S7.png` – `fig_S9.png` | SI p.8–10 | dQ/dV (LTO 대조 · LGPS/LSPS470 대조 · 1–5 · 0.1–2 V) | 봉우리 출처 |
| `fig_S10.png` | SI p.11 | 임피던스 · σ (1 MPa) | §3-4 |
| `fig_S11.png` – `fig_S14.png` | SI p.12–15 | 분리막 사진 · LSPS460 / 500 CV · LSPS500 1–3.5 V · LSPS460 1–10 V · 검은 곳 SEM-EDS | §3-3 · §11 ⑧ |
| `fig_S15.png` · `fig_S16.png` | SI p.16–17 | LGPS 0 · 1 · 10 · 20 GPa 분해 에너지 · 창 vs 압력 | §3-7 · §11 ② |
| `fig_S17.png` | SI p.18 | MP Li-Si-P-S 쌍축 탄성률 vs Si · S · P 몰분율 (캡션은 Poisson 비도 말하지만 그림은 탄성률만) | β_shell 추정 근거 |
| `tab_S1.png` – `tab_S3.png` | SI p.19–21 | 창 · 분해 정도 표 · H(p) 표 · 검은 곳 EDS 표 | §3 |
| `eq_1.png` – `eq_10.png` | p.2 · p.7 | 본문 식 | §3-5 |
| `eq_S1.png` – `eq_S18.png` (S4 · S5 없음) | SI p.23–24 | 유도 (번호가 (3) 다음 (6) — 원문 번호 그대로) | §3-5 · §11 ⑧ |
| `txt_*` 20 장 | p.1–10 · SI p.11 | 인용 문단 (머리 주석 · §3 각 행에 이름) | 근거 |

---

## 7. Post-processing ★

- **창 정의 (실험)**: 산화 시작 = 바닥선 접선 교점 · 환원 = CV 봉우리 위치 (≈ 0.7 V) · 분해 크기 = 2.5–5 V 전류 적분 (VA g⁻¹) [인쇄 · SI Fig. 5–6]. '창' 의 위아래가 서로 다른 기준이다 (시작 vs 봉우리) [카드 판정].
- **창 정의 (계산)**: Fig. 6b 는 '분해 에너지 > 0 이 되는 μ 범위' 의 위아래 가장자리 [추정 · 축 이름 'Upper · Lower'] · 0–5 V 범위만 (Fig. 6 캡션).
- **전압 ↔ μ**: 그림의 μ (eV) 를 Li 금속 기준 −V 로 읽었다 [추정 · 축 이름 'Li Chemical potential'].
- **ε_RXN 값**: 0 V 와 3.5 V 두 점만 [인쇄]. 전압별 ε 곡선 · 계산 조성 셋의 값은 없음.
- **적분 · 비**: Fig. 3f 그림 안 숫자로 다시 셈 (§3-2) · 186 MPa 환산 · K_eff 상한 33 · 10 GPa 는 카드 산술.

---

## 8. 우리 대비

### 8-1. 우리 DFT 대비 → `our_dft_baseline.md` (방법 계보 · 위치만 · 표 = `comparison_vs_ours.md` Reference key [Wu18CS] · §B② 한 행 · §J 블록)

| 항목 | [Wu18CS] | 우리 (위치만 · 값 없음) | 판정 |
|---|---|---|---|
| 판정식 | 식 (9) \|Δφ\|/V > K_eff ε_RXN → 양변에 V 를 곱하면 \|Δφ\| > K_eff (V_d − V_SE) | `tools/oxidation/constrained_esw.py` 머리 주석: 'Fitzhugh Eq.1' · ΔG_chem + K_eff·ΔV · 가장자리 φ_ox(K) = φ_ox0 + K_eff ΔV_ox / n_e | ✅ 같은 1 차 꼴 [카드 산술] · 우리 주석의 원전 표기는 Fitzhugh · Gil-González — 이 논문이 더 앞선 원전 |
| ΔV 회계 | ε = (V_d − V_SE)/V_SE · Li 열린계 · V_d 의 Li · 휘발 산물 처리 안 적힘 | ΔV = V_products(고체) − V_SE · Li 는 저장소 (세지 않음) | 🟡 같은 회계로 보이나 [추정] — 원문 확인 불가 |
| 단위 | V = ∂_p φ (SI 식 (17)) · eV/Å³ ↔ GPa 환산 적힘 없음 | `GPA_A3_TO_EV` 6.2415×10⁻³ | 위치만 |
| 포장 효율 | 식 (10) η · η 75 % 면 창이 훨씬 넓음 | η = 1 (꽉 찬 산물) 로 쓰는 셈 [추정] | 위치만 — 민감도 축 후보 |
| 압력 대상 | 코어 하나 + 셸 (β_SE + β_shell) · 실제 분말은 β_shell 분포 (p.9) | K_eff 를 0 · 10 · 20 GPa 로 훑음 (사용법 예) | ⚠ K_eff 의 물리적 크기는 이 논문으로 못 정함 (β_SE 없음 · '20 GPa' 없음) |
| 가장자리 판정 | 그림 (Fig. 6b) 만 | `citation_hazards.json` 의 `constrained_esw.py:91-94` off-by-one 항목 (고쳐짐 · 기록 위치만) | 위치만 |

⛔ 이 논문의 창 값 (0.7–3.1 V · LGPS 압력별 창) 을 우리 comp1 · modelc 구속 창 옆에 숫자로 두지 않는다 — 계가 다르다 (LSPS · LGPS ↔ argyrodite) · Fig. 6 은 1 차 근사 그림 · 아래 가장자리 판독이 원문과 어긋난다.

### 8-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 결과 = 해당 없음)

- 입자 집단 · 압착 · 기공 · 접촉 · 탄소성 · 응력 전달 · 탈압 되돌림 측정 0. '셸' 은 한 입자의 비정질 껍질이고, 압력은 분해 팽창이 만드는 **입자 속** 압력이다 (외부 압력 0 GPa 에서 실제 압력 · 부풂 없음 · p.9).
- 186 MPa 냉간 압착 · 1 MPa 측정은 EIS 셀 조건일 뿐 압력-기공 · 압력-σ 곡선이 아니다 → DEM 표 · `INDEX_DEM.md` 행 없음.
- 연구실 상수 (순수 SE 기공 10–13 % · LPSCl 참밀도 1.64 g cm⁻³ · DEM 18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa · MPM E 1.53 · σ_y 0.30 · ν 0.49) 와 겹치는 양 0.

### 8-3. ★ 이 논문을 부르는 이웃 카드의 인용 맞춤 (값은 섞지 않음)

| 부르는 곳 | 그 카드가 이 논문에 돌린 것 | 원문 대조 |
|---|---|---|
| `wang2022_two_parameter_space_dendrite_constriction` (ref 13 · 같은 그룹) | '황화물 셀 K_eff^max ≈ 20 GPa' 의 근거 (refs 7 · 8 · 10 · 13 함께) | ❌ 이 논문에 K_eff = 20 GPa 없음 · 가장 가까운 문장은 '셸 탄성률이 코어와 같아도 (20–30 GPa)' (p.8 · p.9) — 탄성률이지 K_eff 가 아님 |
| `fitzhugh2021_sei_design_constrained_ensemble` (refs 11–13 · 이 논문 = ref 12) | 부피 회계 (Li · 휘발 산물) 원전 후보 · 그 카드 321 행 '결정 LSPS (ref 12) 의 K_eff 상한은 계산–실험 대조로 15–20 GPa 쯤' | 🟡 ε_RXN 식은 있음 · Li · 휘발 산물 회계는 없음 · ❌ 15–20 GPa 라는 K_eff 값도 이 논문에 없다 (β_shell 3×10⁻² → 상한 ≤ 33 GPa [카드 산술] 이 가장 가까움) |
| `doux2020_pressure_effects_sulfide_se_jmca` (ref 14) | '적층압이 σ 에 주는 효과도 따져야 한다' 의 근거 | 🟡 이 논문은 1 MPa 한 점에서만 쟀고 '고압이면 더 높을 수 있다 (ref 27)' 고만 씀 — 효과를 잰 논문이 아님 |
| `_curation/wishlist.md` 12 행 | a · j 질문 (적층압 σ) | 위와 같음 — 채우지 못함 |
| `kato2016_high_power_assb_lsipscl_superionic` (같은 조성 원전) | 25 mS cm⁻¹ | 이 논문 측정 3.1 mS cm⁻¹ (460 °C · 1 MPa) — 같은 조성을 다시 만들면 1/8 [카드 산술] · kato2016 카드의 '25 mS 시료는 2 상' 경고와 함께 읽을 것 |

---

## 9. ★ 자세한 분석 — 우리 계획에 무엇을 주나

1. **구속 ESW 원전 표기 바로잡기 (위치)**: 우리 `constrained_esw.py` 와 보고서는 이 꼴을 'Fitzhugh Eq.1 · Gil-González' 로 적는다. 판정식이 처음 활자로 나온 곳은 이 논문 식 (9) (+ SI 식 (18)) 이다. 방법 문장의 1 차 인용은 Wu 2018 + Gil-González 2022 둘로 두는 것이 맞다 [카드 판정 · 고치는 일은 tools/ 쪽이라 이 세션 범위 밖 → §10].
2. **K_eff 를 '20 GPa' 하나로 쓰지 말 것**: 이 논문의 그림 축은 β_shell (10⁻³ – 1 GPa⁻¹) 이고 K_eff 상한은 1/β_shell 뿐이다. 원문 추정 β_shell 3×10⁻² · 10⁻¹ 은 K_eff ≤ 33 · ≤ 10 GPa 에 해당한다 [카드 산술]. 우리가 K_eff 를 0 · 10 · 20 으로 훑는 것은 이 범위와 겹치지만, '20 GPa = 문헌 값' 으로 쓰면 근거가 Gil-González 의 가정 (그리고 wang2022 의 인용 문장) 뿐이다.
3. **식 (10) 의 η 는 우리 쪽에 없는 민감도 축**: 산물이 꽉 차지 않으면 (η < 1) ε 가 커지고 창이 더 열린다 (Fig. 6c · η 75 % 면 5 V 까지). cascade 산화 안정성 축 후보 ④ '기계적으로 묶인 안정창' (`kb/open_items.md` 350 행 위치) 에 보고량 옆 매개변수로 붙일 수 있다 — 값은 위치만.
4. **세 조건 (p.7) = 도펀트 순위의 기계 쪽 기준**: ② 전해질 압축률 낮게 · ③ ε_RXN 크게 — 둘 다 전해질 고유량이라 우리 DFT (탄성 · 분해 산물 몰부피) 로 조성별 표를 만들 수 있는 칸이다. fitzhugh2021 · wang2022 판정 (§J-70 · §J-71) 의 '도펀트별 숫자 표 0' 갭과 같은 칸이고, 이 논문도 계산 조성 3 개 · ε 두 점뿐이라 갭을 깨지 않는다.
5. **실험 쪽 교훈 — '창이 같고 분해 크기가 다르다'**: CV 창 (시작 전압) 은 7 조 모두 ≈ 3.1 V 로 같고 차이는 적분 전류다. 우리 '산화 onset' 하나로 조성을 순위 매기는 축은 이 실험이 보여 준 차이를 놓친다 — 우리 B① 'Cl 은 onset 을 안 옮긴다' 판정과 같은 결 (onset 고정 · 크기 차) [추정 · 계가 다름].
6. **DEM 과의 접점은 없다** — 입자 속 압력 개념은 DEM 의 입자 간 힘과 다른 축이다. DEM 팀에 넘길 것 없음.

---

## 10. 적용 인사이트 (행동)

- 구속 ESW 방법 문장 · 보고서 B② 를 쓸 때 원전으로 **Wu 2018 식 (1) · (9) · (10)** 을 함께 단다 (값은 안 옮김). `tools/oxidation/constrained_esw.py` 머리 주석 보강은 tools/ 쪽 일이라 1저자 결정 → 이 카드는 제안만.
- 'K_eff ≈ 20 GPa (Wu 2018)' 꼴 문장이 생기면 막는다 — 이 논문에 그 값 없음 (§8-3 · §13 ⛔).
- 부피 회계 (Li · 휘발 산물 · 정규화) 의 [추정] 을 떼려면 남은 원전은 Fitzhugh *J. Mater. Chem. A* 7, 23604 (2019) · Fitzhugh *Small* 15, 1901470 (2019) — litdb 없음 (§15).
- 적층압-σ 질문 (wishlist a · j) 은 이 논문이 아니라 doux2020 본문 · ref 27 (Xu 2017 *Chem. Eur. J.*) 쪽으로 찾는다.

---

## 11. 주의 / 한계 · 원문 비판 (over-claim 방지)

① **계산 창 '0.7–3.1 V' 의 아래 가장자리** — p.8 은 β_shell ≈ 3×10⁻² 에서 Fig. 6b 로 0.7–3.1 V 라 하지만, 300 dpi 로 다시 읽으면 그 자리의 LSPS 위 곡선 (환원 쪽) 은 μ ≈ −0.1 … −0.3 eV (≈ 0.2–0.3 V) 다 [판독]. μ ≈ −0.7 이 되는 자리는 β_shell ≈ 5–6×10⁻² 다 [판독]. 위 가장자리 3.1 V 는 맞는다. 실험 창 (0.7–3.1 V) 과 같은 숫자가 계산에서도 나왔다는 서술은 그림으로 확인되지 않는다.
② **SI Fig. 15 캡션 10 GPa** '아래 1.75 V' ↔ 그림 (μ ≈ −1.15 까지 안정) 과 SI Fig. 16 (≈ 1.15–1.2 V) [판독]. 0 GPa 위 가장자리도 캡션 2.2 V ↔ 그림 ≈ 2.0 V [판독]. 20 GPa 바닥 분해 에너지 ≈ 0.05 eV 가 0 이 아니어서 '안정 구간' 정의가 흐림 [판독].
③ **Fig. 3 · 4 표기** — Fig. 3 캡션 a '0.1–2.0 V' ↔ 축 0–2.5 V · 본문 'Fig. 3c 는 3b 를 ~500 배 확대' ↔ 축 200 vs 0.6 → ≈ 330 배 [카드 산술] · 캡션 d · e 'LSPS-CL 400, 470, 500 … minor, medium, severe' 순서 ↔ 실제 400 = 중간 · 470 = 가벼움 · Fig. 3f 가로축 'Temperature (°)' 단위 빠짐. Fig. 4 캡션 a 'First and 20th-cycle' ↔ 패널 a 는 첫 사이클만 (20 번째는 c).
④ **코어 Si** — 본문 p.8 '코어 Si <10 at%' ↔ Fig. 2c 에서 480 ≈ 12.3 · 500 ≈ 16.7 at% 로 읽힘 [판독]. 셸 ~40 at% 와의 차이 (β_shell 추정의 근거) 는 그대로지만 '<10' 은 그림과 다르다.
⑤ **탄성률 낱말** — p.2 'a-Si 의 높은 Young 률' ↔ p.8 '쌍축 탄성률 ~140 GPa' · SI Fig. 17 도 쌍축. β_shell 추정에 어느 탄성률을 넣었는지 모호.
⑥ **'K_eff' 값 부재** — 본문 · SI 의 GPa 값 전수: 140 · 75 · 20–30 (탄성률) · 3×10⁻² · 10⁻¹ GPa⁻¹ (β_shell). β_SE 값 · K_eff 값 0 건. wang2022 의 '20 GPa (ref 13)' 은 이 논문으로 뒷받침되지 않는다 [원문 전수 검색].
⑦ **모델 기하 부재** — '구형 코어-셸 모델' 의 식 · 셸 두께 · 반경 · Poisson 비가 없다 (p.8). 유효 β_shell (3×10⁻²) 이 재료값 1/75 의 ≈ 2.3 배라는 것만 역산된다 [카드 산술].
⑧ **SI 상호 참조 오류** — SI Fig. 3 캡션 '본문 Figure 2 c and d' (본문 Fig. 2 는 a–c) · SI Table 2 캡션 'Supplementary Figure 11' (값이 쓰인 그림은 SI Fig. 15–16) · SI Table 3 캡션 'Supplementary Figure 15 … Figure 12' (실제 SI Fig. 14 · 11) · SI Fig. 12 라벨 '1 and 3V' ↔ 축 · SI Notes '1 and 3.5 V' · SI 유도 식 번호 (3) 다음 (6) (4 · 5 없음).
⑨ **계산 ↔ 실험 조성 불일치** — 계산은 Li₁₀ 계열 3 조성 · 실험은 Li₉.₅₄Si₁.₇₄P₁.₄₄S₁₁.₇Cl₀.₃. p.8 은 이상 원자가로 Li₉.₅₄Si₀.₈₄P₂.₁₆S₁₁.₇Cl₀.₃ 를 유도하고 실험 조성의 Si 과잉이 비정질 Si 셸을 만들 수 있다고 [추정] 한다.
⑩ **σ 1 MPa 한 점** — 같은 조성의 25 mS cm⁻¹ (ref 13) 과 비교하면 3.1 mS cm⁻¹ 은 1/8. 측정 압력 · 2 상 여부 (kato2016) 차이일 수 있으나 원문은 따지지 않는다.
⑪ **분해 크기의 정규화** — CV 전류는 LSPS-Cl 1 g 당 · '같은 면적' (p.9) · 탄소 비율 · 전극 두께 없음 [미확인]. 적분 (VA g⁻¹) 비교는 같은 셀 구성일 때만.
⑫ **'창 안에서는 실제 분해 · 부풂 0' (p.9)** 은 식의 귀결이지 측정이 아니다 (입자 부피 · 내부 압력 측정 0).

---

## 🗨️ Q&A 로그

**Q1. 이건 DFT 논문인가 DEM 논문인가?**
A. SE · DFT 축이다. DFT (MP 기준 VASP) 로 압력별 엔탈피와 압축률을 구하고 Li 열린계 껍질로 창을 그리는 계산 + 실험이다. 입자 집단 · 압착 · 접촉이 없어 DEM 표에는 행이 없다 (§0-1 ① · §8-2).

**Q2. 우리 `constrained_esw.py` 와 같은 식인가?**
A. 1 차 꼴은 같다. 식 (9) 양변에 V 를 곱하면 \|Δφ\| > K_eff (V_d − V_SE) 이고, 우리 도구의 '구동력 + K_eff ΔV' 와 같은 판정이다 [카드 산술]. 다만 우리 주석은 원전을 Fitzhugh · Gil-González 로 적는다 (§8-1 · §9 ①).

**Q3. ε_RXN 에서 Li 부피를 세나?**
A. 원문에 없다. Li 열린계 grand potential 이라 Li 는 저장소와 주고받고 V_d 는 고체 산물 부피일 것이라는 읽기는 [추정] 이다. 휘발 산물 · V 정규화도 없다 (§14).

**Q4. 'K_eff ≈ 20 GPa' 가 이 논문에 있나?**
A. 없다. 20–30 GPa 는 '코어와 같은 셸 탄성률' (p.8 · p.9) 이다. 원문 β_shell 추정 3×10⁻² GPa⁻¹ 은 K_eff ≤ 33 GPa 에 해당할 뿐 [카드 산술] β_SE 가 없어 K_eff 는 못 정한다.

**Q5. 실험 창 0.7–3.1 V 는 무엇으로 정했나?**
A. 위는 CV 산화 시작 (접선 교점 · 7 조 2.87–3.20 V), 아래는 저전압 CV 봉우리 (0.66–0.71 V) 다 (Fig. 3f · SI Table 1). 기준이 서로 다르다 (§7).

**Q6. 소성 온도가 창을 바꾸나?**
A. 창 (시작 전압) 은 거의 같고, 3.1 V 위 분해 전류 크기가 수백 배 다르다 — 450–470 °C 가 가장 작다 (§3-2).

**Q7. 계산이 실험 창을 재현했나?**
A. 위 가장자리 3.1 V 는 Fig. 6b 와 맞지만 아래 0.7 V 는 그 β_shell 에서 그림상 ≈ 0.2–0.3 V 다 [판독 · §11 ①]. 계산 조성도 다르다 (§11 ⑨).

**Q8. 압력을 직접 건 계산은?**
A. LGPS 만 0 · 1 · 10 · 20 GPa (SI Fig. 15–16 · Table 2). 20 GPa 에서 ≈ 0.5 V 이상까지 넓어진다고 하지만 10 GPa 캡션 값은 그림과 어긋난다 (§11 ②).

**Q9. σ 와 압력의 관계를 잰 논문인가 (doux2020 인용)?**
A. 아니다. σ 는 1 MPa 에서만 쟀고 '고압이면 더 높을 수 있다 · 안 걸었다' 가 전부다 (§3-4 · §8-3).

**Q10. SI 가 빠진 것은?**
A. 없다. 본문이 부르는 항목은 전부 있다. 대신 SI 안 상호 참조 오류 셋과 식 번호 건너뜀이 있다 (§11 ⑧).

**Q11. 우리 보고서에서 이 논문을 어떻게 인용하나?**
A. 방법 원전으로 — 'ε_RXN = (V_d − V_SE)/V_SE 와 K_eff ε_RXN 판정 (Wu *et al.* 2018 식 (1) · (9))'. 창 숫자 · K_eff 숫자는 인용하지 않는다 (§13).

---

## 13. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- "분해 산물이 원래 전해질보다 부피가 크면 (ε_RXN = (V_d − V_SE)/V_SE > 0), 단단한 셸 안에서는 남은 전해질을 압축할 일이 들어 \|Δφ\|/V > K_eff ε_RXN 일 때만 분해가 진행된다 (Wu *et al.* 2018, 식 (1) · (9))." [인쇄]
- "LSPS 는 0 V 에서 ε_RXN 56.2 %, 3.5 V 에서 21.5 % 로 계산됐다 (Wu *et al.* 2018, p.6)." [인쇄]
- "소성 온도만 바꾼 LSPS-Cl 7 조는 산화 시작 ≈ 3.1 V 로 같았지만 2.5–5 V 분해 전류는 0.25–188 VA g⁻¹ 로 수백 배 달랐다 (Wu *et al.* 2018, Fig. 3)." [인쇄]
- "산물의 포장 효율 η 를 넣으면 ε_RXN = (V_d η⁻¹ − V_SE)/V_SE 로 커져 창이 더 열린다 (Wu *et al.* 2018, 식 (10) · Fig. 6c)." [인쇄]
- ⛔ "K_eff ≈ 20 GPa (Wu *et al.* 2018)" — 쓰지 말 것 (원문에 없음).
- ⛔ "DFT 가 0.7–3.1 V 창을 재현했다 (Wu 2018)" — 아래 가장자리가 그림과 어긋난다 (§11 ①).
- ⛔ "적층압이 σ 를 높인다 (Wu 2018)" — 측정 없음.

---

## 14. [미확인] 목록 (본문 11 쪽 · SI 24 쪽 전수에 없음 · 또는 원문 밖)

- V_d 의 Li 회계 · 휘발 산물 (S) 처리 · V 정규화 (원자당 · 화학식당).
- β_SE (코어 압축률) 값 · 0–1 GPa 평균 압축률의 조성별 값.
- 구형 코어-셸 모델 식 · 셸 두께 · 반경 · Poisson 비.
- 교환상관 범함수 이름 · vdW · 셀 · 무질서 모델 · LSPSC 배열 · MP 스냅샷 판.
- SI Table 2 H(p) 의 단위 기준.
- 셸 두께 · 입자 크기 (숫자) · CV 전극의 탄소 비율 · 두께.
- 저자 기여 문단의 세부 문장 (원문 대조 못 함).
- refs 23–26 의 '1.7–2.1 V' 가 어느 논문 어느 값인지 (원문은 묶어 인용).

---

## 15. 참고문헌 — 우리가 더 볼 것 (litdb 에 없음 · `ls` · grep 확인)

- W. Fitzhugh, L. Ye, X. Li, *J. Mater. Chem. A* **7**, 23604 (2019) — 구속 앙상블 벌크판 · 부피 회계 원전 후보 (이 논문 뒤 · fitzhugh2021 ref 11 · litdb 없음).
- W. Fitzhugh, F. Wu, L. Ye, H. Su, X. Li, *Small* **15**, 1901470 (2019) — 같은 그룹 · LGPS 계 구속 (fitzhugh2021 ref 13 · litdb 없음).
- R. Xu *et al.*, *Chem. Eur. J.* **23**, 13950 (2017) — ref 27 · 같은 조성 · '고압이면 σ 더 높음' 근거 (litdb 의 `xu2017_*` 는 다른 논문).
- F. Han, Y. Zhu, X. He, Y. Mo, C. Wang, *Adv. Energy Mater.* **6**, 1501590 (2016) — ref 24 · LGPS 창 실측 (litdb 없음).
- Y. Mo, S. P. Ong, G. Ceder, *Chem. Mater.* **24**, 15 (2012) — ref 25 · LGPS 제일원리 (litdb 없음).
- S. P. Ong *et al.*, *Chem. Mater.* **20**, 1798 (2008) — ref 38 · Li 열린계 상도 방법 (litdb 없음).
- M. de Jong *et al.*, *Sci. Data* **2**, 150009 (2015) — ref 40 · MP 탄성 자료 (litdb 없음).
- A. Witvrouw, F. Spaepen, *J. Appl. Phys.* **74**, 7154 (1993) — ref 29 · a-Si 탄성 (litdb 없음).
- (있음) ref 13 Kato 2016 → `kato2016_high_power_assb_lsipscl_superionic` · ref 16 Kamaya 2011 → `kamaya2011_lgps_lithium_superionic_conductor` · ref 26 Ong 2013 → `ong2013_lgps_family_substitution`.

---

## 16. 용어집 (이 카드를 자립시키기 위해 · 뜻은 원문 쓰임 그대로)

- **LSPS-Cl**: Li₉.₅₄Si₁.₇₄P₁.₄₄S₁₁.₇Cl₀.₃. 'LSPS-Cl 460' 처럼 뒤 숫자는 소성 온도 (°C). 본문은 'LSPS 460' 으로도 쓴다.
- **코어-셸**: 결정 LSPS 코어를 Si 많은 비정질 껍질 (셸) 이 둘러싼 한 입자 구조 (Fig. 2 · SI Fig. 1–3).
- **반응 변형 ε_RXN**: 분해 산물 부피와 처음 전해질 부피의 상대 차 (식 (1)). 양수면 분해가 팽창.
- **β_shell (유효 압축률)**: 코어 내부 압력에 대한 코어 부피의 상대 변화율 (식 (2)). 셸 재료 성질 + 곡률 · 두께. 0 = 완전 강체 셸 (등부피) · ∞ = 셸 없음 (등압).
- **K_eff**: (β_SE + β_shell)⁻¹ — 코어-셸 구조의 유효 체적탄성률 (식 (9) · SI 식 (17)).
- **grand potential Φ**: H(p) − μ_Li N_Li — Li 를 저장소와 주고받는 계의 자유에너지 (식 (3)).
- **등압 · 등부피 분해**: 외부 압력이 일정한 분해 (셸 없음) · 전체 부피가 일정한 분해 (강체 셸).
- **포장 효율 η**: 다결정 분해 산물이 차지하는 부피 비율 (식 (10)). η < 1 이면 유효 ε 가 커진다.
- **쌍축 (biaxial) 탄성률**: E/(1 − ν). SI Fig. 17 · a-Si ~140 GPa (p.8).
- **분해 정도 (가벼움 · 중간 · 심함)**: 2.5–5 V CV 전류 적분 크기로 나눈 원문 분류 (Fig. 3f · SI Table 1).

---

## 🔗 관련 카드

- [`gilgonzalez2022_synergistic_cl_constricted_esw`](gilgonzalez2022_synergistic_cl_constricted_esw.md) — 같은 틀 (K_eff · ε) 을 argyrodite Cl 계열에 쓴 후속 · 우리 `constrained_esw.py` 의 재현 대상 · K_eff = 20 GPa 는 거기의 가정.
- [`fitzhugh2021_sei_design_constrained_ensemble`](fitzhugh2021_sei_design_constrained_ensemble.md) — 계면판 · K_crit · 이 논문을 refs 11–13 으로 부름 (§8-3).
- [`wang2022_two_parameter_space_dendrite_constriction`](wang2022_two_parameter_space_dendrite_constriction.md) — Li 금속 쪽 K\* · '20 GPa (ref 13)' 인용 (§8-3 · ❌).
- [`fitzhugh2019_ht_functionally_stable_interfaces_sulfide`](fitzhugh2019_ht_functionally_stable_interfaces_sulfide.md) — 같은 그룹 LSPS 계면 HT · 부피는 무시 (ΔG ≈ ΔE).
- [`kato2016_high_power_assb_lsipscl_superionic`](kato2016_high_power_assb_lsipscl_superionic.md) — 같은 조성 25 mS cm⁻¹ 원전 (ref 13).
- [`doux2020_pressure_effects_sulfide_se_jmca`](doux2020_pressure_effects_sulfide_se_jmca.md) · [`doux2020_stack_pressure_assb`](doux2020_stack_pressure_assb.md) — 적층압 쪽 (이 논문은 그 질문을 채우지 않음).
- [`zhu2015_esw_grand_potential_origin`](zhu2015_esw_grand_potential_origin.md) · [`schwietert2021_intrinsic_vs_decomposition_window_sse`](schwietert2021_intrinsic_vs_decomposition_window_sse.md) — 등압 (0 GPa) ESW 의 원전 · 창 정의 비교.
- [`ong2013_lgps_family_substitution`](ong2013_lgps_family_substitution.md) · [`kamaya2011_lgps_lithium_superionic_conductor`](kamaya2011_lgps_lithium_superionic_conductor.md) — LGPS 족 원전 (refs 16 · 26).
- [`jain2011_formation_enthalpies_mixing_gga_ggau_calibration`](jain2011_formation_enthalpies_mixing_gga_ggau_calibration.md) — 'MP 기준' 에너지의 보정 원전.

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 서지: 본문 p.1 (제목 · 저자 5 · 공동 1저자 표시 · 소속 · 교신 · 접수 · 수락 · DOI) · p.10 (저자 기여 · 경쟁 이익).
- 중복: `litdb/papers/` 에 wu2018* 없음 · '4037' · DOI grep = 인용만 (fitzhugh2021 · doux2020 jmca) · wang2022 는 ref 13 으로 부름.
- SI: 본문의 'Supplementary' 부름 전수 (Fig. 1–6 · 9–17 · Table 1 · 식 (11)) ↔ SI 목차 대조 → 누락 0.
- 쪽: 본문 PDF 쪽 = 인쇄 쪽 (바닥글 'www.nature.com/naturecommunications N' 대조) · SI 는 인쇄 쪽 번호 없음 → PDF 쪽 (SI p.N+1 = Supp. Fig. N · Table 1–3 = SI p.19–21 · Notes p.22 · 유도 p.23–24).
- GPa 값 전수 검색 (본문 · SI 글자 추출): 140 · 75 · 20–30 · 3×10⁻² · 10⁻¹ · 0–1 GPa (압축률 범위) · 0/1/10/20 GPa (LGPS) — K_eff 값 0 건.
- 'lithium volume' · 'volatile' · 'gas' · 'per atom' · 'per formula' 검색: ε_RXN 회계 문장 0 건.
- Fig. 3f 숫자 · SI Table 1 · SI p.22 적분값: 그림 · 표 글자와 대조 (일치).
- Fig. 6 · SI Fig. 15 · 16 · Fig. 2c · SI Fig. 4 의 [판독] 값: 300 dpi 크롭을 원해상도로 두 번 봄 (Fig. 6 은 카드 쓰는 중 한 번 더).
- 패널 설명: Fig. 1–6 · SI Fig. 1–17 각 패널을 크롭과 대조 (Fig. 3a 축 · 3c 배율 · 3 캡션 순서 · 4a 캡션 · SI Fig. 17 Poisson 비 미표시를 그때 찾음).
- 크롭 72 장: 도구 크롭이 다른 카드의 `_sources.json` 항목을 고쳐 써서 되돌리고 이 카드 항목만 손으로 넣음 · 식 26 · 글 20 은 PyMuPDF 글줄 좌표로 손 크롭 (위아래 여백 0.4/0.2 pt) · 초록 · p.5 전지 문단은 문장 끝까지 다시 자름.
