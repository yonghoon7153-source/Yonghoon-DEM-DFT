<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-205 · 정독 244
     업로드 파일 = 'S1. Formation enthalpies by mixing GGA and GGA+U calculations.pdf' (본문 10 쪽 · sha256 42c8efe8575528ac3a85a9d3d55a58469edb74dda101396fd1ab8d63fe7a6a70 — 12-08 SDCP 인용 점검 때 쓴 사용자 PDF 와 같은 파일). 서지는 PDF 첫 쪽에서 직접 확인했다.
     SI 없음 — 본문 · 부록 (Table III) 어디에도 'Supplemental Material' 부름이 없다 (전문 검색). → SI 누락 보고할 것 없음.
     ⚠ 이 논문은 **DFT 방법 원전** 이다 — Materials Project (MP) 의 'GGA/GGA+U 혼합 보정' (뒤의 MP2020Compatibility 계보) 이 여기서 나왔다. 계는 전이금속 **산화물** (V · Cr · Mn · Fe · Co · Ni · Cu · Mo) + Fe-P-O + LiFeF₃. 황화물 argyrodite 값은 없다.
       **DEM · MPM 내용은 0** — 입자 · 압착 · 기공 · 응력 없음.
     1저자 말: 이 논문은 **SDCP 원고에 새로 들어간 참고문헌 묶음 (S1–S3) 의 하나** → 카드에 'SDCP 인용 맥락' (§8-3) 을 따로 둔다. 우리 값은 섞지 않는다 (위치만).
     크롭 33 장 = 도구 그림 5 (Fig. 1–5) + 손 표 3 (Table I–III · 도구가 쪽 전체로 잘라 다시 자름) + 손 식 6 + 근거 문단 19 (전부 300 dpi).
     원해상도로 본 것: 그림 · 표 8 장은 한 장씩 · 식 6 장 · 글 19 장은 모음 띠로 전부 (첫 줄 · 끝 줄 잘림 없음 · 가장자리 흰 행 기계 확인).
     표지: [인쇄] = 원문에 적힌 값 · [판독] = 그림 눈금에서 읽은 값 · [카드 산술] = 식을 밝힌 환산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음 또는 원문 밖 지식.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). 우리 DFT 쪽도 값 없이 위치만 댄다. -->

# Formation enthalpies by mixing GGA and GGA + U calculations — A. Jain, G. Hautier, S. P. Ong, C. J. Moore, C. C. Fischer, K. A. Persson, G. Ceder (*Phys. Rev. B* **84**, 045115, **2011**)

> slug `jain2011_formation_enthalpies_mixing_gga_ggau_calibration` · DOI `10.1103/PhysRevB.84.045115` · type `comp — 방법 원전 (VASP PBE / PBE+U (Dudarev) · PAW · ICSD 구조 · AFLOW · O₂ 1.36 eV 보정 (Wang 2006) · 이원 산화물 생성엔탈피로 금속별 에너지 조정 ΔE_M 맞춤 → 49 삼원 산화물 시험 · Fe-P-O 상도 · LiFeF₃ 전환 전압)` · PDF `litdb/inbox/S1. Formation enthalpies by mixing GGA and GGA+U calculations.pdf` · digested 2026-12-18 · status ✅ · 태그 **[외부]**

> elements: V, Cr, Mn, Fe, Co, Ni, Cu, Mo, O, P, Al, Li, F (시험 셋 상대 양이온: Ba, Ca, Mg, Na, K, Cs, Sr, Zn, Ti)
> methods: DFT, GGA, GGA+U, Dudarev, PAW, VASP, AFLOW, formation enthalpy, phase diagram, convex hull, energy correction

> **저자**: **Anubhav Jain** · Geoffroy Hautier · Shyue Ping Ong · Charles J. Moore · Christopher C. Fischer · Kristin A. Persson · **Gerbrand Ceder\*** (MIT 재료공학 · 교신 gceder@mit.edu) [인쇄 · p.1 · p.10] · 접수 2011-04-13 · 게재 2011-07-12 [인쇄 · p.1] · PACS 71.15.Dx · 65.40.G− · 81.30.Bx · ©2011 APS (CC 아님 — 카드는 우리 말로 쓰고 원문 인용은 짧게만).
> **이웃 카드 (링크만)**: [`zhu2015_esw_grand_potential_origin`](zhu2015_esw_grand_potential_origin.md) (refs 18–19 로 이 보정 스킴을 씀 · 우리 ESW 원전) · [`zhu2016_first_principles_interface_stability_assb`](zhu2016_first_principles_interface_stability_assb.md) (refs 16–17) · [`richards2016_interface_stability_pseudobinary`](richards2016_interface_stability_pseudobinary.md) (ref 36) · [`xiao2019_cathode_coating_screening`](xiao2019_cathode_coating_screening.md) · [`fitzhugh2019_ht_functionally_stable_interfaces_sulfide`](fitzhugh2019_ht_functionally_stable_interfaces_sulfide.md) (ref 33) · [`wang2026_interface_stability_kinetics_sulfide_assb`](wang2026_interface_stability_kinetics_sulfide_assb.md) · [`peng2023_ebeam_charging_li_growth`](peng2023_ebeam_charging_li_growth.md) · [`han2025_icep_binder_ultrahigh_loading_ncm811`](han2025_icep_binder_ultrahigh_loading_ncm811.md) (이 논문의 U 를 CASTEP 에 씀) · [`park2026_mattergen_fluoride_ion_electrolyte`](park2026_mattergen_fluoride_ion_electrolyte.md) (Ni 6.2 = MP 관례) · [`aykol2016_ht_cathode_coating_design`](aykol2016_ht_cathode_coating_design.md) · [`nolan2019_chemistries_stable_high_energy_cathodes`](nolan2019_chemistries_stable_high_energy_cathodes.md) · [`he2019_dft_for_battery_materials_review`](he2019_dft_for_battery_materials_review.md) — ⚠ 이름이 같은 [`jain2026_ml_pipelines_solid_state_electrolyte_design`](jain2026_ml_pipelines_solid_state_electrolyte_design.md) 는 **다른 논문** (2026 리뷰).
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로 (33 장 전부).

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

### 0-1. 판정 다섯

1. **분류 = DFT 쪽 EXTERNAL · 방법 원전 · DEM 0**. 산화물 생성엔탈피의 **에너지 보정 방법** 논문이다. argyrodite 물성 4축 (A–D) 에 놓을 수치가 없다. 입자 · 압착 · 기공 · 탄성 · 응력 측정이나 계산이 전혀 없다 → `comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 에 행을 만들지 않는다 (§8-2).
2. **핵심 주장** = 금속 (GGA) ↔ 전이금속 산화물 (GGA+U) 을 잇는 반응에서만 큰 오차가 생기므로, **이원 산화물 실험 생성엔탈피로 금속마다 하나의 에너지 조정값 ΔE_M** 을 맞춰 GGA+U 에너지에서 빼면 (식 (6)), 두 수준의 에너지를 한 상도에 섞을 수 있다. ΔE_M 은 순수 GGA+U 반응 안에서는 상쇄되므로 '다리' 반응만 바뀐다 [인쇄 · p.5 · `txt_p5_eq6_cancel.png`].
3. **성과 셋** — ① 49 삼원 산화물 MAE: 순수 GGA+U (Wang O₂) **464** → O₂ 재맞춤 **172** → 혼합 **≈ 45 meV/atom** [인쇄 · p.5–6] (Table III 로 다시 셈: 464 · 172 · **44** meV/atom · MARE 21.5 · 7.7 · 1.9 % [카드 산술] — 원문과 맞음). ② Fe-P-O 상도: GGA 는 Fe–O · Fe-P-O 상을, GGA+U 는 Fe–P 상 (FeP · FeP₂) 을 놓치는데 혼합은 둘 다 잡는다 [인쇄 · p.6 · Fig. 5]. ③ LiFeF₃ 전환 전압: 혼합 **2.60 V** · 실험 ≈ 2.5 V · 순수 GGA+U 3.46 V [인쇄 · Table II].
4. **수치를 그대로 옮기면 안 되는 이유 셋** — ① ΔE_M 은 **이 논문의 U 값 · O₂ 에너지 (Wang 1.36 eV) 에 딸린 값** 이라 U 나 O₂ 를 바꾸면 다시 맞춰야 한다 (원문 스스로 · p.8). MP2020 등 뒤 세대 보정값과 같은 숫자가 아니다 [추정 · 원문 밖]. ② 0 K · 0 atm · 영점 에너지 무시 [인쇄 · p.2]. ③ 원문 안 불일치 넷 (MARE 7.7 ↔ 7.5 % · 'eV' ↔ 'eV/atom' · O₂ 재맞춤 '0.166 eV/atom' ↔ 표에서 나오는 0.8375 eV/O · Table III CuAl₂O₄ 실험값이 CoAl₂O₄ 와 똑같음) — §11.
5. **SDCP 인용 맥락 (1저자 업로드 이유)** — 이 논문으로 뒷받침되는 것은 **GGA/GGA+U 혼합 · ΔE_M 보정 · Dudarev 회전 불변 +U · Wang O₂ 보정 1.36 eV · U 맞춤 방법 (Wang 2006 따름)** 이다. **Ni 3d U = 6.2 eV 는 이 논문에 없다** — Table I 의 Ni 는 **6.0 eV (이 논문) · 6.4 eV (Wang 맞춤)** [인쇄 · p.2 · `tab_1.png`]. 6.2 는 MP 기본값이고 그 출처로는 Moore *et al.* *Phys. Rev. Mater.* **8**, 014409 (2024) Table I 이 맞다 (12-08 SDCP 점검 · 같은 업로드 묶음의 S2). SDCP 원고가 Jain 2011 을 'U = 6.2 eV' 문장에 다시 달면 틀린 인용이 된다 (§8-3).

### 0-2. ★ 고른 의도 대조 (1저자 말: "첫번째 논문이고 dft, dem 잘 분류해서 써줭" · "sdcp 논문에 새롭게 들어간 reference 논문들인데 이것도 진행해줘" · "sup 같은거 누락됐다 싶으면 얘기해줘")

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT 쪽으로 쓸 것이 있나 | **채움** (방법 원전 · 값 대조는 없음) | 계산 설정 (p.2 · `txt_p2_methods.png`) · Table I U · ΔE_M · 식 (1) · (6) · 49 시험 (Table III) · Fe-P-O (Fig. 5) |
| DEM 쪽으로 쓸 것이 있나 | **없음** | 입자 · 압착 · 기공 · 기계 물성 0 |
| 둘을 섞지 않고 나눠 쓰기 | **채움** (카드 판정) | DFT 표 (`comparison_vs_ours.md` Reference key · §I) 에만 행 · DEM 표 · `INDEX_DEM.md` 행 없음 |
| SDCP 원고 인용에 맞나 | **반만** — 방법 인용으로는 맞음 · Ni U 6.2 근거로는 안 맞음 | Table I Ni 6.0 / 6.4 · '6.2' 는 10 쪽 어디에도 없음 (본문 추출 검색 0 건) |
| SI 누락이 있나 | **없음** | 본문이 SI 를 부르지 않는다 · 부록 Table III 는 본문 p.9 에 있다 |

---

## 1. 한 줄 요약

금속 · 비국재 화합물은 GGA 로, 국재 d 전자를 가진 전이금속 산화물은 GGA+U 로 계산하고, 둘을 잇는 이원 산화물 생성 반응의 오차를 금속마다 하나의 상수 ΔE_M (실험 이원 생성엔탈피에 원점을 지나는 직선으로 맞춤) 으로 GGA+U 에너지에서 빼서, 두 수준을 한 상도에 섞는 법을 세우고 49 삼원 산화물 · Fe-P-O 상도 · LiFeF₃ 전압으로 시험한 방법 논문.

---

## 2. 메타

- **학술지**: *Phys. Rev. B* **84**, 045115 (2011) · 10 쪽 (045115-1 … -10) [인쇄].
- **분량 · 구성**: I. 서론 · II. 계산 방법 · III. 이론 틀 (A. 바탕 · B. 전이금속 맞춤) · IV. 결과 (A. 49 삼원 산화물 · B. Fe-P-O · C. Li 전환 전압) · V. 논의 · VI. 결론 · 부록 (Table III) · 참고문헌 49 개. 그림 5 · 표 3 · 식 8.
- **SI**: 없음 (부름 0 건).
- **계산 코드**: VASP (refs 27–28) · AFLOW (ref 37 · 구조 이완 2 회) · ICSD (refs 35–36) [인쇄 · p.2].
- **실험 자료**: Kubaschewski 표 (ref 41) — 이원 · 삼원 산화물 생성엔탈피 [인쇄 · p.5].
- **데이터 · 코드 공개 문단**: 없음 [미확인 · 본문 전수]. 다만 이 방법은 뒤에 MP · pymatgen 보정 (`MaterialsProjectCompatibility` → `MaterialsProject2020Compatibility`) 으로 들어갔다 [미확인 · 원문 밖 지식].

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. 계산 설정 (본문 p.2 · `txt_p2_methods.png` · `txt_p2_o2_dudarev.png` · `txt_p2_ufit_0k.png`)

| 양 | 값 | 위치 |
|---|---|---|
| 범함수 | GGA-PBE (refs 29–30) · PAW (ref 31) [인쇄] | p.2 |
| 평면파 컷오프 | VASP 퍼텐셜 최대 컷오프의 **1.3 배** [인쇄] (eV 값은 안 적음) | p.2 |
| k 점 | **500/n** 점 (n = 단위세포 원자 수) · 육방은 Γ 중심 · 나머지 Monkhorst–Pack [인쇄] | p.2 |
| 구조 | ICSD 초기 구조 · AFLOW 로 **두 번 연속 이완** [인쇄] | p.2 |
| 수렴 | 전자 **5 × 10⁻⁵ eV × n** · 이온 그 10 배 [인쇄] | p.2 |
| 자성 | 이원 산화물은 여러 자기 배열을 자동 시험 · **삼원 산화물은 강자성 (FM) 만** [인쇄] | p.2 |
| O₂ 보정 | **1.36 eV** (Wang *et al.* ref 15 · GGA 결합 · 상관 오차) [인쇄] | p.2 |
| +U 형식 | Dudarev 회전 불변 (식 (1) · ref 38) · U−J 만 들어감 [인쇄] | p.2 · `eq_1.png` |
| U 맞춤 | Wang *et al.* 방법 · 여러 반응 평균 [인쇄] | p.2 |
| 온도 · 압력 | **0 K · 0 atm · 영점 무시** · Lany: ΔH²⁹⁸ᴷ − ΔH⁰ᴷ 보통 < **0.03 eV/atom** [인쇄] | p.2 |
| 비용 | HSE06 은 GGA+U 보다 **≈ 40 배** 비쌈 (Chevrier · ref 25 인용) [인쇄] | p.2 · `txt_p2_hse_cost.png` |

### 3-2. Table I — U 와 ΔE_M (본문 p.2 · `tab_1.png`)

| 원소 | U (이 논문 · 산화물 · eV) | U (Wang 맞춤 · eV) | 평균 ΔE_M (eV) |
|---|---|---|---|
| V | 3.1 | 3.0, 3.1, 3.3 | 1.764 |
| Cr | 3.5 | 3.5 | 2.067 |
| Mn | 3.9 | 3.5, 3.8, 4.0 | 1.687 |
| Fe | 4.0 | 3.9, 4.1 | 1.723 |
| Co | 3.4 | 3.3 | 1.751 |
| **Ni** | **6.0** | **6.4** | 2.164 |
| Cu | 4.0 | 4.0 | 1.156 |
| Mo | 3.5 | N/A | 2.668 |

전부 [인쇄]. 'Wang 맞춤' 칸에 값이 여럿인 것은 서로 다른 반응에 맞춘 값이다 (캡션). **6.2 는 표에 없다.**

### 3-3. FeAl₂O₄ 보기 — 왜 섞어야 하나 (본문 p.3 · `eq_2.png` · `eq_3_5.png` · `txt_p3_feal2o4_errors.png` · `txt_p3_subreaction_errors.png`)

| 양 | 값 | 위치 |
|---|---|---|
| 반응 [2] FeAl + Al + 2O₂ → FeAl₂O₄ 실험 ΔH | **−19.861 eV** (refs 41–43) [인쇄] | p.3 |
| 순수 GGA 오차 | **0.930 eV** 과소 [인쇄] = 7 원자로 나누면 0.133 eV/atom [카드 산술] | p.3 |
| 순수 GGA+U (Fe U = 4.0 · FeAl 에도 U) 오차 | **0.984 eV** 과소 [인쇄] = 0.141 eV/atom [카드 산술] | p.3 |
| 나눈 부분반응 | [3] FeAl → Fe + Al (GGA) · [4] Fe + ¾O₂ → ½Fe₂O₃ (다리) · [5] ½Fe₂O₃ + 2Al + ⁵⁄₄O₂ → FeAl₂O₄ (GGA+U) [인쇄] | p.3 |
| [3] 오차 (GGA) | **0.126 eV** 과대 [인쇄] | p.3 |
| [5] 오차 (GGA+U) | **0.012 eV/atom** 과소 [인쇄] | p.3 |
| [4] 를 오차 0 으로 두면 합 | **≈ 0.114 eV** [인쇄] | p.3 |
| Table III 의 FeAl₂O₄ (원소에서) 실험 | 20.381 eV/f.u. (크기) [인쇄 · p.9] — 반응 [2] 의 19.861 과 차 **0.520 eV = FeAl 생성엔탈피** 몫 [카드 산술 · 출발물이 FeAl 이라 생기는 차 · 불일치 아님] | p.9 |

### 3-4. Fig. 2 — ΔE_M 맞춤 (본문 p.4–5 · `fig_2.png` · `txt_p5_fit_slope.png`)

- 정의: 각 금속 M 에 대해 식 (7) M(GGA) + x/2 O₂ → MOₓ(GGA+U) 의 (실험 − 계산) 을 원자당으로 나누어 **금속 분율** 에 대해 그리고, **원점을 지나는 최소제곱 직선의 기울기 = ΔE_M** [인쇄 · p.5]. 같은 문단은 ΔE_M 을 '반응들의 평균 차 (금속당)' 라고도 적는다 — 두 정의는 가중이 달라 같은 수가 아닐 수 있다 [추정 · §11].
- 그림에서 읽은 값 (재확인 3 회 · 패널 (a)–(h) = V · Cr · Mn · Fe · Co · Ni · Cu · Mo · y축 'Expt. − Calc. ΔH (eV/atom)' · x축 'Fraction M in compound' · Ni 패널만 y 0–1.2) — 전부 **[판독]** · 직선값은 [카드 산술] (ΔE_M × 분율):

| 패널 | 이원 산화물 점 | 직선값 | 판정 |
|---|---|---|---|
| (a) V | VO (0.5) ≈ 0.98 | 0.882 | VO 가 선 위로 ≈ 0.1 eV/atom · V₂O₅ (0.286) ≈ 0.45 는 선 (0.504) 아래 |
| (d) Fe | FeO (0.5) ≈ 0.80 | 0.862 | FeO 는 선 아래 · Fe₂O₃ (0.4) ≈ 0.74 는 선 (0.689) 위 |
| (f) Ni | NiO (0.5) ≈ 1.08 | 1.082 | 이원 점이 NiO 하나뿐 → 직선이 NiO 를 그대로 지남 = ΔE_Ni 는 사실상 NiO 한 반응값 [카드 산술] |
| (g) Cu | Cu₂O (0.667) ≈ 0.80 · CuO (0.5) ≈ 0.54 | 0.771 · 0.578 | **삼원 (파란) 점이 없다** — Table III 에 CuAl₂O₄ 가 있는데 그림에 빠짐 |
| (h) Mo | MoO₂ (0.333) ≈ 0.90 | 0.889 | |

- 파란 점 (삼원) 은 Table III 의 '순수 GGA+U (Wang O₂)' 열과 맞는다: FeAl₂O₄ (20.381 − 18.525)/7 = 0.265 @ 1/7 · NiAl₂O₄ 0.338 @ 1/7 [카드 산술] — 그림 ≈ 0.27 · ≈ 0.34 [판독]. 같은 식으로 CuAl₂O₄ 는 **0.403 @ 1/7 (직선 0.165)** 에 찍혀야 한다 [카드 산술] — 선에서 크게 벗어날 점이 그림에 없다 (캡션은 "ternary oxides are also well represented by this line" [인쇄]).
- 패널별 삼원 점 수 [판독 · 원해상도 재확인]: V **8** (Table III 의 V 행은 9 — 한 점은 겹쳐 안 보이는 것으로 보임 [추정]) · Cr 7 · Mn 3 · Fe 8 · Co 2 · Ni 2 · Cu **0** · Mo 7 = 37 (Table III 단일 금속 39 행) — 표와 맞지 않는 패널은 V (겹침 가능) 와 Cu (CuAl₂O₄ 점 자체가 없음) [카드 산술].

### 3-5. 49 삼원 산화물 시험 (본문 p.5–6 · Table III p.9 · `fig_3.png` · `tab_3.png` · `txt_p5_testset.png` · `txt_p6_mae_results.png`)

| 방법 | 원문 MAE · MARE [인쇄] | Table III 로 다시 셈 [카드 산술] |
|---|---|---|
| 순수 GGA+U · Wang O₂ | **464 meV/atom** · MARE > 21 % | 464 meV/atom · 21.5 % · 부호 평균 −3.215 eV/f.u. (전부 과소) · 최대 926 (NiCr₂O₄) |
| 순수 GGA+U · O₂ 재맞춤 | **172 meV/atom** · ≈ 7.7 % | 172 meV/atom · 7.7 % · 최대 447 (NiCr₂O₄) |
| 혼합 GGA/GGA+U (이 논문) | **≈ 45 meV/atom** · < 2 % | **44 meV/atom** · 1.9 % · 최대 **238 (CuAl₂O₄)** · 다음 110 (BaV₂O₆) |

- 다시 셈 방법: 부록 Table III 49 행 (V 9 · Cr 7 · Mn 3 · Fe 8 · Co 2 · Ni 2 · Cu 1 · Mo 7 · 혼합 금속 10) 을 PDF 글자로 읽어, |계산 − 실험| / (f.u. 원자 수) 의 평균 · |계산 − 실험| / 실험 의 평균 (Python).
- 표 안 관계 [카드 산술]: '혼합' 열 = 'Wang O₂' 열 + Σ n_M ΔE_M (Table I) — 49 행 모두 **0.024 eV/f.u. 안** 에서 맞는다 (어긋남은 Mo · Ni · Cr 행에서 금속당 ≤ 0.012 eV → 계산에 쓴 ΔE_M 이 Table I '평균' 값과 셋째 자리에서 조금 다르다 [추정]). 'O₂ 재맞춤' 열 = 'Wang O₂' 열 + **0.8375 ± 0.0002 eV × n_O** (49 행 모두) — 본문의 "0.166 eV/atom higher" 와 안 맞는다 (§11-③).
- 시험 셋 규칙: **다중음이온 (인산 · 황산 · 붕산염 등) 은 뺐다** ("other systematic errors in GGA may be present" [인쇄 · p.5]) · ΔE_M 은 이원 산화물에만 맞췄고 시험 셋에는 안 맞췄다 [인쇄 · p.5].
- Fig. 3 [판독]: 가장 큰 점 Ca₃V₂O₈ (실험 39.15) 에서 빨간 원 ≈ 39.1 · 노란 삼각 ≈ 42.3 · × ≈ 35.6 — Table III (39.115 · 42.287 · 35.587) 과 맞다. 축은 **양수 크기** (eV/f.u.) 로 찍혀 있다 — 생성엔탈피 부호를 뺀 값.

### 3-6. Fe-P-O 상도 (본문 p.6 · Fig. 4 · Fig. 5 · `txt_p6_fepo_gga_ggau.png` · `txt_p6_fepo_mixed.png`)

| 상도 | 잡은 것 | 놓친 것 |
|---|---|---|
| (a) 순수 GGA | Fe–P 선 FeP₄ · FeP₂ · FeP · Fe₂P · Fe₃P [인쇄] · Fe₂O₃ · Fe₃O₄ · FePO₄ · Fe(PO₃)₃ · Fe(PO₃)₂ · Fe₃(P₂O₇)₂ [판독 · 라벨] | FeO 근처 상 · **Fe₂P₂O₇ · Fe₃(PO₄)₂** [인쇄] · FeP₄O₁₁ [판독 · (b)(c) 와 비교] |
| (b) 순수 GGA+U | Fe₁₄O₁₅ (FeO 근처) · Fe₂P₂O₇ · Fe₃(PO₄)₂ [인쇄] · FeP₄O₁₁ [판독] | **FeP · FeP₂** [인쇄] |
| (c) 혼합 | 위 두 쪽의 상을 **모두** [인쇄] | — |

- 혼합 규칙 (Fig. 4): Fe 와 O 를 **둘 다** 가진 영역만 GGA+U · 나머지 (Fe–P · P–O · 원소) 는 GGA · O₂ 는 Wang 맞춤 [인쇄 · 캡션].
- 라벨 하나 [판독]: (a) 의 'FeP₂O₅' 화살표가 (b) · (c) 의 'Fe₂PO₅' 와 같은 자리를 가리킨다 — (a) 라벨 오타로 보인다 [추정 · 원문이 말하지 않음].

### 3-7. LiFeF₃ 전환 전압 (본문 p.7 · Table II p.8 · `eq_8.png` · `tab_2.png` · `txt_p7_lifef3.png`)

| 실험 | Doe GGA | Doe GGA · Fe 맞춤 | 혼합 (이 논문) | 순수 GGA+U |
|---|---|---|---|---|
| ≈ 2.5 V | 2.91 V | 2.62 V | **2.60 V** | 3.46 V |

전부 [인쇄]. 반응 [8] LiFeF₃ + 2Li → Fe + 3LiF · 전압 ≈ ΔH/2 [인쇄]. **불화물인데 산화물용 U 와 ΔE_Fe 를 그대로 썼다** [인쇄 · p.7] — 불화물 자료로 맞춘 것이 없다는 점이 요지. 실험값은 충방전 평균 · 분극 0.1 V 이상 모호 [인쇄 · p.7].

---

## 4. ★ 절별 결과 (원문 절 순서)

| 절 | 무엇을 했나 | 결과 (표지) | 근거 크롭 |
|---|---|---|---|
| I. 서론 (p.1–2) | GGA 의 자기 상호작용 오차 · GGA+U 의 한계 (GGA+U 도 국재/비국재 사이 에너지 차를 못 맞춤) · 혼합 아이디어 · HSE06 대안과 비용 | GGA+U 는 상도 · 전환 전압을 틀린다 [인쇄] · HSE06 ≈ 40 배 비쌈 [인쇄] | `txt_p1_ggau_failure.png` · `txt_p2_hse_cost.png` |
| II. 방법 (p.2) | VASP · PBE · PAW · k 500/n · AFLOW · O₂ 1.36 eV · Dudarev · U 맞춤 · 0 K | §3-1 · Table I | `txt_p2_methods.png` · `txt_p2_o2_dudarev.png` · `txt_p2_ufit_0k.png` · `eq_1.png` · `tab_1.png` |
| III-A. 바탕 (p.2–3) | 반응을 (a) GGA 로 충분 · (b) GGA+U 로 충분 · (c) 표에 실린 생성 반응으로 나눔 · FeAl₂O₄ 보기 | 부분반응 오차 0.126 eV · 0.012 eV/atom · 합 0.114 eV vs 통째 0.930 · 0.984 eV [인쇄] | `eq_2.png` · `eq_3_5.png` · `txt_p3_*` |
| III-A. 식 (6) (p.3, 5) | E_renorm = E_GGA+U − Σ n_M ΔE_M | 순수 GGA+U · 순수 GGA 반응에서는 보정이 상쇄 / 없음 · 다리 반응만 바뀜 [인쇄] | `eq_6.png` · `txt_p5_eq6_cancel.png` |
| III-B. 전이금속 맞춤 (p.5) | 8 금속 이원 산화물 (Kubaschewski) 로 ΔE_M | 원점 직선 · 금속 분율에 선형 · 삼원 점도 같은 선 [인쇄] (Cu 삼원 점은 그림에 없음 · §3-4) | `eq_7.png` · `fig_2.png` · `txt_p5_fit_slope.png` |
| IV-A. 49 삼원 산화물 (p.5–6) | 세 방법 비교 | MAE 464 → 172 → ≈ 45 meV/atom [인쇄] · 다시 셈 일치 [카드 산술] | `fig_3.png` · `tab_3.png` · `txt_p5_testset.png` · `txt_p6_mae_results.png` |
| IV-B. Fe-P-O (p.6–7) | 세 상도 | 혼합만 전 영역 재현 [인쇄] | `fig_4.png` · `fig_5.png` · `txt_p6_fepo_*` |
| IV-C. 전환 전압 (p.7–8) | LiFeF₃ | 2.60 V vs 실험 ≈ 2.5 V [인쇄] | `eq_8.png` · `tab_2.png` · `txt_p7_lifef3.png` |
| V. 논의 (p.7–8) | 한계 · 확장 | ΔE_M 은 U · O₂ 에 딸림 → 바꾸면 재맞춤 · 금속당 U 하나 가정 · Fe 산화물 U 4.0 / 황화물 U 1.9 따로 맞추기 · 더 비싼 계산으로 다리 반응 대체 가능 · HSE06 이원 TM 산화물 평균 오차 0.35 eV/O₂ (Chevrier) [인쇄] | `txt_p8_refit_singleu.png` · `txt_p8_fe_sulfide.png` · `txt_p8_hse_error.png` |
| VI. 결론 (p.8) | 요약 | MARE "7.5–21 % → < 2 %" [인쇄] (초록은 7.7–21 %) | `txt_p8_conclusion.png` · `txt_p1_abstract.png` |

---

## 5. DFT / 계산 방법 ★ (본문 p.2 · p.3 · p.5)

### 5-1. 적힌 것
§3-1 표 그대로. 덧붙여 — 삼원 산화물은 강자성 초기화만 (p.2) · 반응 엔탈피 = 0 K 총에너지 차 (p.2) · U 는 d 궤도에만 (Table I 의 원소) (p.2–3).

### 5-2. 수준이 섞이는 자리 (카드 판정)
- **어떤 화합물을 GGA+U 로 하나** = "Table I 의 원소를 가진 **산화물**" (Fig. 1 캡션) [인쇄]. 황화물 · 불화물도 GGA+U 영역이 '될 수 있다' 고만 적었고 (Fig. 1 캡션), LiFeF₃ 에는 실제로 그렇게 했다 (p.7).
- **FeAl 보기에서는 FeAl 에도 U 를 걸었다** (순수 GGA+U 비교 · p.3) — 금속간 화합물에 U 를 거는 것이 문제의 원인이라는 것이 논지.
- **같은 원소라도 상도 영역마다 수준이 다르다** (Fe-P-O: Fe–P 선 GGA · Fe–O 영역 GGA+U · Fig. 4).

### 5-3. 안 적힌 것
- 컷오프 eV 값 (1.3 배 규칙만) · 스미어링 · PAW 판 (어느 전자를 가전자로) [미확인].
- 이원 산화물 자기 배열 목록 (자동 알고리즘이라고만) [미확인].
- ΔE_M 맞춤에 쓴 이원 산화물의 개별 수치 (그림뿐 · 표 없음) [미확인].
- O₂ 재맞춤의 실제 값 (본문 0.166 eV/atom 과 표가 안 맞음 · §11) [미확인].
- 데이터 · 코드 공개 [미확인].

---

## 6. Figure set ★ (크롭 33 장 = `litdb/figures/jain2011_formation_enthalpies_mixing_gga_ggau_calibration/`)

| 파일 | 내용 | 쪽 | 비고 |
|---|---|---|---|
| `fig_1.png` | 혼합 방법 모식 (원소 · 비국재 = GGA / 국재 = GGA+U / 가상 반응) | 3 | 도구 |
| `fig_2.png` | 8 금속 (실험 − 계산) vs 금속 분율 · ΔE_M 직선 | 4 | 도구 · §3-4 [판독] |
| `fig_3.png` | 49 삼원 산화물 계산 vs 실험 (세 방법) | 5 | 도구 |
| `fig_4.png` | Fe-P-O 혼합 전략 삼각형 | 6 | 도구 |
| `fig_5.png` | Fe-P-O 상도 (a) GGA · (b) GGA+U · (c) 혼합 | 7 | 도구 |
| `tab_1.png` | Table I U · ΔE_M | 2 | **손 재크롭** (도구는 쪽 전체) |
| `tab_2.png` | Table II LiFeF₃ 전압 | 8 | 손 재크롭 · 캡션 꼬리의 표 몸통 글 잘라냄 |
| `tab_3.png` | Table III 49 삼원 산화물 | 9 | 손 재크롭 · 캡션 꼬리 잘라냄 |
| `eq_1.png` | 식 (1) Dudarev | 2 | 손 |
| `eq_2.png` | 식 (2) FeAl₂O₄ 반응 | 3 | 손 |
| `eq_3_5.png` | 식 (3)–(5) 부분반응 | 3 | 손 |
| `eq_6.png` | 식 (6) 에너지 조정 | 3 | 손 |
| `eq_7.png` | 식 (7) 이원 생성 반응 | 5 | 손 |
| `eq_8.png` | 식 (8) LiFeF₃ 전환 | 7 | 손 |
| `txt_p1_abstract.png` · `txt_p1_ggau_failure.png` | 초록 (7.7–21 %) · GGA+U 실패 서술 | 1 | 손 · 둘째는 왼단에서 이어지는 문장으로 시작 |
| `txt_p2_hse_cost.png` · `txt_p2_methods.png` · `txt_p2_o2_dudarev.png` · `txt_p2_ufit_0k.png` | HSE06 40 배 · 계산 설정 · O₂ 1.36 · U 맞춤 · 0 K · 0.03 eV/atom | 2 | 손 |
| `txt_p3_feal2o4_errors.png` · `txt_p3_subreaction_errors.png` | 0.930 · 0.984 · 0.126 · 0.012 · 0.114 · 'eV/atom' | 3 | 손 |
| `txt_p5_eq6_cancel.png` · `txt_p5_fit_slope.png` · `txt_p5_testset.png` | 상쇄 · 원점 기울기 · 시험 셋 · 464 | 5 | 손 · 뒤 둘은 다음 단 · 쪽으로 이어짐 |
| `txt_p6_mae_results.png` · `txt_p6_fepo_gga_ggau.png` · `txt_p6_fepo_mixed.png` | 0.166 · 172 · 45 · Fe-P-O | 6 | 손 |
| `txt_p7_lifef3.png` | LiFeF₃ | 7 | 손 |
| `txt_p8_refit_singleu.png` · `txt_p8_fe_sulfide.png` · `txt_p8_hse_error.png` · `txt_p8_conclusion.png` | 한계 · U 1.9 · HSE06 0.35 eV/O₂ · 결론 7.5–21 % | 8 | 손 |

손 크롭 규칙: PyMuPDF 글줄 안쪽 두 점에서 위 · 아래로 흰 픽셀 행까지 넓히고 흰 틈 절반 이내 여백 (300 dpi) — 줄 중간에서 잘리거나 이웃 줄 조각이 들어가지 않는다 (가장자리 3 행 흰색 기계 확인 33/33).

---

## 7. Post-processing ★

- ΔE_M = (실험 − 계산) / 원자 를 금속 분율에 대해 원점 직선 최소제곱 (Fig. 2) [인쇄].
- 혼합 에너지 = GGA+U 총에너지 − Σ n_M ΔE_M (식 (6)) · 금속 원소 · 비국재 화합물은 GGA 그대로 [인쇄].
- 상도 = 0 K 볼록 껍질 (convex hull) (Fe-P-O) [인쇄 · 그림].
- 오차 지표 = MAE (meV/atom) · MARE (%) [인쇄 · p.5–6].
- **이 카드가 다시 한 것** [카드 산술]: Table III 전 49 행으로 MAE · MARE · 최댓값 · 부호 평균 다시 셈 · 열 사이 관계 (혼합 = Wang + Σ n_M ΔE_M · 재맞춤 = Wang + 0.8375 × n_O) 확인 · Fig. 2 파란 점과 Table III 의 대응 확인 · 반응 [2] ↔ Table III FeAl₂O₄ 차 (0.520 eV) 확인.

---

## 8. 우리 대비

### 8-1. 우리 DFT 대비 → `our_dft_baseline.md` (방법 계보만 · 물성 4축 행 없음 · 표 = `comparison_vs_ours.md` Reference key [Jain11Mix] · §I)

| 항목 | 이 논문 | 우리 (위치만) | 차이 / 이유 |
|---|---|---|---|
| 상도 · 볼록 껍질 에너지 | GGA/GGA+U 혼합 + ΔE_M (산화물 · 2011 세대) | MP 엔트리 + pymatgen 보정 (MP2020 · `thermo_types ['GGA_GGA+U']`) 을 쓰는 우리 hull · ESW · 계면 반응성 (`db/properties/cathode_cei_decomposition_estimand_2026_09_16.json` · `nd_q2_decomp_estimand_2026_10_23.json` 의 보정 표기) | 이 논문은 그 보정 계보의 **원전** 이다. 다만 우리 hull 이 쓰는 값은 MP2020 세대 (음이온 보정 · 다른 U · 다른 O₂) 라 **이 논문의 ΔE_M 숫자로 우리 값을 설명하면 안 된다** [추정 · 원문 밖] |
| 황화물 | 이 논문의 시험 셋은 산화물뿐 · 다중음이온 제외 · 황화물은 'U 1.9 따로 맞출 수 있다' 는 제안만 (p.8) | 우리 hull 은 황화물 · 할로겐화물 · 산화물이 섞인 계 (comparison §B 의 MP2020 황 음이온 보정 논의) | 이 논문은 **황화물–산화물 혼합 hull 을 검증하지 않았다** — 우리 cathode CEI 추정량 카드의 '산화물 · 불화물로 맞춘 보정을 황화물 혼합에 검증 안 함' 경고와 같은 방향 |
| U 값 (Ni) | Table I Ni 6.0 (이 논문) · 6.4 (Wang) | SDCP DFT (QE · PBE+U · Dudarev) 의 Ni 3d U (`docs/manuscripts/sdcp_dft_methods_draft_2026_08_23.md` §7) | 값 대조는 하지 않는다 — **출처 라벨** 만 판정 (§8-3) |
| U 형식 | Dudarev 회전 불변 (U−J) | SDCP 쪽도 Dudarev (QE simplified rot-inv) | 형식 인용으로는 맞다 (이 논문은 형식의 원전이 아니라 사용자 · 원전은 Dudarev 1998 = ref 38) |
| 0 K | 0 K · 0 atm · ZPE 무시 · 0.03 eV/atom 논거 | 우리 hull 도 0 K | 같은 근사 — 우리 쪽 근거 문장으로 Lany (ref 22) 를 직접 볼 것 |

**비교하면 안 되는 것**: 이 논문의 ΔE_M · MAE (meV/atom) 를 우리 MP2020 hull 의 보정값 · 오차 막대로 · 산화물 49 개 오차를 우리 황화물 ESW · 계면 반응성의 불확실도로 (계 · 보정 세대 · O₂ 기준 다름).

### 8-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 결과 = 해당 없음)

| 이 논문 | 우리 DEM / MPM 의 자리 | 판정 |
|---|---|---|
| 0 K 생성엔탈피 · 상도 | 입자 접촉 · 압착 · 기공 · 응력 | 넣을 것 없음 |
| 'atm' 은 0 atm 근사 표기뿐 | 가압 (MPa) | 압력 물리 없음 |

`comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 에는 행을 만들지 않았다.

### 8-3. ★ SDCP 인용 맥락 (1저자 업로드 이유 · 값은 섞지 않음)

- **기록된 경위** (`kb/papers/sdcp_v13_citation_check_dft_dem_2026_12_08.md` §7 · `docs/manuscripts/sdcp_dft_methods_draft_2026_08_23.md` §7 정정): SDCP v13 원고 ¶101 "U = 6.2 eV (Ni 3d)" 에 [56] = 이 논문이 붙어 있었고, 12-08 PDF 대조에서 **안 맞음** 으로 판정됐다 (Table I Ni 6.0 / 6.4 · 6.2 없음). 6.2 는 pymatgen MPRelaxSet · MP 문서 값이고, 권고 대체 = Moore *et al.* *Phys. Rev. Mater.* 2024 (Table I Ni MP Ueff 6.2). 12-08 인계본 확인 기록에는 [56] = Moore 2024 로 바뀌었고 Jain 2011 은 목록에 없다고 적혀 있다.
- **이번 업로드** — 1저자는 이 논문을 'SDCP 원고에 새로 들어간 참고문헌' 으로 올렸다. 저장소에는 그 뒤 원고판이 없어 **이 논문이 원고의 어느 문장에 붙었는지는 이 카드가 확인하지 못했다** [미확인].
- **이 논문으로 뒷받침되는 문장** (방법 인용으로 맞음): ① 'MP 의 GGA/GGA+U 혼합 에너지 보정' (식 (6) · Fig. 1) · ② '+U 를 Dudarev 회전 불변 형식으로' (식 (1) · p.2 — 형식 원전은 Dudarev) · ③ 'O₂ 결합 오차 1.36 eV 보정' (p.2 — 원전은 Wang 2006) · ④ 'U 를 산화물 생성 에너지에 맞춤' (p.2 — 방법 원전은 Wang 2006) · ⑤ '0 K 생성엔탈피 근사' (p.2).
- **뒷받침되지 않는 문장**: 'Ni U = 6.2 eV' · 'MP 기본 U 값 표' (이 논문에는 2011 년 산화물 U 만 · Ni 6.0).
- **이웃 카드 2차 확인** (그 카드들이 이 논문에 대해 쓴 것): `han2025_…` :199 "Ni 6.0 · Co 3.4 · Mn 3.9 eV (SI ref [6] = Jain 2011)" → Table I 과 **맞음** · `xiao2019_…` :225 "k-grid ≥ 500/n_atom · Jain 2011 혼합 보정" → **맞음** (ecut 520 eV 는 xiao 쪽 값 · 이 논문은 1.3 배 규칙) · `richards2016_…` :50 "Jain 스킴으로 절연체/금속 혼재 반응 처리" → **맞음** · `park2026_mattergen_…` :138 "U_eff 6.2 (Ni 3d · MP 관례)" → 6.2 를 이 논문에 돌리지 않음 · **맞음**.

---

## 9. ★ 자세한 분석 — 우리 계획에 무엇을 주나

1. **'보정이 어디서 작동하나' 를 가르는 규칙** — 식 (6) 의 보정은 GGA 와 GGA+U 를 잇는 반응에서만 남고, 양변이 모두 GGA+U 인 반응에서는 0 이 된다 (p.5). 우리 계면 반응성 · 분해 에너지에서 '보정이 결과를 바꾸나' 를 물을 때, **반응 양변의 전이금속이 같은 수준 (GGA+U) 으로 계산됐으면 ΔE_M 은 상쇄된다** 는 판정 규칙으로 쓸 수 있다 (예: NCM 산화물 → 다른 산화물). 반대로 금속 · 황화물 (GGA) 과 산화물 (GGA+U) 을 잇는 반응에서는 보정이 그대로 결과에 들어간다 [추정 · 이 논문의 논리를 우리 계에 옮긴 것].
2. **음이온 · 화학 부류마다 따로 맞춰야 한다는 경고는 원문에 이미 있다** — 금속당 U 하나 가정의 한계 · Fe 황화물 U 1.9 따로 맞추기 (p.8). 우리 황화물–산화물 혼합 hull 의 보정 민감도 (comparison §B 의 MP2020 S 보정 · 산화측 전압 민감도 논의 — 값은 그 행에서만 읽고 이 카드에 옮기지 않는다) 를 설명할 때, '보정은 부류별로 맞춘 것이다' 의 1차 근거로 이 쪽을 인용할 수 있다.
3. **오차를 '금속 분율에 비례' 로 본 것이 핵심 가정** — Fig. 2 가 그 가정의 그림 근거다. 다만 V (VO 가 선 위 · V₂O₅ 아래) · Fe (FeO 아래 · Fe₂O₃ 위) 는 산화수에 따라 선에서 같은 방향으로 벗어난다 [판독] — 원문은 이를 '산화수별 U · 보정' 확장 제안으로만 적었다 (p.8). 우리가 산화수가 바뀌는 반응 (탈리튬 · 산화) 에 MP 보정 에너지를 쓸 때 남는 계통 오차의 원전 그림으로 쓸 수 있다.
4. **'MAE 45 meV/atom' 의 범위** — 49 개 모두 산화물 · 다중음이온 없음 · 강자성만. 이 숫자를 'MP 형성 에너지 정확도' 로 일반화해 인용하면 넘친다.

---

## 10. 적용 인사이트 (행동)

- **SDCP 원고**: 이 논문은 '혼합 보정 · Dudarev · O₂ 1.36 · U 맞춤 방법' 문장에만 달고, 'Ni U 6.2 eV' 에는 Moore 2024 를 단다 (12-08 권고 그대로). 새 원고판에서 [56] 자리 · Jain 2011 이 붙은 문장을 1저자가 한 번 확인하면 닫힌다.
- **우리 hull 보고 규약**: MP 에너지를 쓸 때 '어느 보정 세대 (2011 혼합 · MP2020)' 를 한 줄로 적는다 — 이 논문 값과 MP2020 값은 같은 숫자가 아니다.
- **인용할 때 같이 적을 것**: 0 K · 0 atm · ZPE 무시 · 산화물 전용 · 금속당 U 하나.

---

## 11. 주의 / 한계 · 원문 비판 (over-claim 방지)

① **MARE 범위 불일치** — 초록 "7.7–21 %" (p.1) ↔ 결론 "7.5–21 %" (p.8) [인쇄 · `txt_p1_abstract.png` · `txt_p8_conclusion.png`]. 본문 p.6 은 "approximately 7.7 %" · Table III 다시 셈도 7.7 % [카드 산술] → **7.5 는 결론의 오기** 로 보인다 [추정].
② **단위 섞임** — 같은 문단에서 [3] 오차 "0.126 eV" · [5] 오차 "0.012 eV/atom" · 합 "0.114 eV" · 다시 "error of 0.930 eV/atom" · "0.984 eV/atom" [인쇄 · p.3]. 앞 문단은 0.930 · 0.984 를 'eV' 로 적었다 → 'eV/atom' 은 오기로 보인다 (eV/atom 이면 반응 [2] 7 원자로 6.5 eV 오차가 된다) [카드 산술 · 추정]. 그러면 0.012 eV/atom 도 반응당인지 원자당인지 불분명하다 [미확인].
③ **O₂ 재맞춤 값 불일치** — 본문 "O₂ energy to be 0.166 eV/atom higher than the energy fit by Wang" [인쇄 · p.6] ↔ Table III '재맞춤' 열 − 'Wang' 열 = **0.8375 eV × n_O** (49 행 모두 ± 0.0002) [카드 산술] = O₂ 분자당 1.675 eV. 0.166 과 5 배 차 — 어느 쪽이 맞는지 원문만으로는 못 가린다 [미확인]. MAE 172 · MARE 7.7 % 는 표 값으로 재현되므로 **표 쪽이 계산에 쓰인 값** 이다 [추정].
④ **CuAl₂O₄ 실험값** = 20.177 eV/f.u. 이 CoAl₂O₄ 와 **소수점 셋째 자리까지 같다** [인쇄 · Table III] — 혼합 방법의 최대 오차 (238 meV/atom) 가 바로 이 행이고, Fig. 2 (g) 에는 Cu 삼원 점이 빠져 있다 [판독]. 실험값 옮겨 적기 오류일 수 있다 [추정 · 원문이 말하지 않음 · Kubaschewski 원표 미확인].
⑤ **ΔE_M 정의 두 개** — "average difference … normalized per metal" ↔ "slope of the least-squares regression line that passes through the origin" [인쇄 · p.5]. 원자당 · 분율 축의 원점 기울기와 금속당 평균은 가중이 달라 일반적으로 다른 수다 [카드 산술 · 일반론]. Table I 은 "Average ΔE_M" 이라 적었다.
⑥ **삼원 산화물 강자성만** — 반강자성 바닥상태인 계 (예: NiO 계열 스피넬) 에서 에너지가 높게 나올 수 있는데, 그 몫이 MAE 에 섞여 있다 [추정].
⑦ **Ni 는 이원 산화물 하나 (NiO)** 로 ΔE_Ni 를 정했다 [판독 · Fig. 2f] — 맞춤이라기보다 한 점 보정이다.
⑧ **표 · 그림의 부호** — Table III · Fig. 3 은 생성엔탈피를 양수 크기로 적었다 [인쇄] · 반응 [2] 는 음수 (−19.861 eV) [인쇄]. 옮길 때 부호를 밝혀야 한다.
⑨ **불화물 적용은 한 반응** — LiFeF₃ 하나로 '산화물 너머로 일반화' 를 보였다고 하기는 좁다 (원문도 "some evidence" [인쇄 · p.8]).

---

## 🗨️ Q&A 로그

(§12 자리 · 1저자가 물을 법한 것 · 답은 원문에서만)

**Q1. 이 논문이 Ni U 6.2 eV 의 출처인가?** — 아니다. Table I Ni = 6.0 (이 논문) · 6.4 (Wang 2006) 이고 10 쪽 어디에도 6.2 가 없다 [인쇄 · `tab_1.png`]. 6.2 의 논문 출처로는 Moore *et al.* *Phys. Rev. Mater.* 8, 014409 (2024) Table I (MP Ueff) 이 맞다 (12-08 점검).

**Q2. 그럼 SDCP 원고에 이 논문을 달아도 되나?** — '혼합 보정 · Dudarev 형식 · O₂ 1.36 eV 보정 · U 맞춤 방법' 문장에는 된다 (§8-3). 'U = 6.2' 문장 바로 뒤에 달면 그 값의 출처로 읽힌다.

**Q3. DEM 쪽에 쓸 것은?** — 없다. 0 K 원자 에너지 보정 논문이다.

**Q4. SI 를 더 받아야 하나?** — 아니다. 원문이 SI 를 부르지 않고, 부록 Table III 가 본문 p.9 에 다 있다.

**Q5. 'MAE 45 meV/atom' 을 MP 형성 에너지 정확도로 인용해도 되나?** — 아니다. 49 개 산화물 · 다중음이온 제외 · FM 만 · 2011 년 U · O₂ 기준의 숫자다. 다시 세면 44 meV/atom (Table III) 이다 [카드 산술].

**Q6. 우리 MP2020 hull 의 보정값과 이 논문의 ΔE_M 이 같은가?** — 같다고 보면 안 된다. 원문 스스로 U · O₂ 가 바뀌면 다시 맞춰야 한다고 적었다 (p.8). MP2020 의 실제 값은 이 카드가 확인하지 않았다 [미확인].

**Q7. 황화물에도 이 보정을 쓸 수 있나?** — 원문은 황화물을 시험하지 않았고, Fe 황화물은 U 1.9 로 따로 맞출 수 있다는 제안만 했다 (p.8). 시험 셋에서 다중음이온도 뺐다 (p.5).

**Q8. Fe-P-O 결과에서 무엇이 가장 쓸모 있나?** — 'GGA 는 산화물 쪽, GGA+U 는 금속간 (Fe–P) 쪽을 틀린다' 는 대칭 실패 그림 (Fig. 5 a · b) 이다. 혼합 보정을 왜 쓰는지 한 장으로 보여 준다.

**Q9. 원문에서 고쳐 읽어야 할 곳은?** — §11 ①–④ (7.5 % 오기 · eV/atom 오기 · O₂ 0.166 ↔ 0.8375 · CuAl₂O₄ 값).

**Q10. 계산 비용 근거로 쓸 문장은?** — "HSE06 이 GGA+U 보다 약 40 배 비싸다" 는 Chevrier (ref 25) 의 값을 옮긴 것이다 (p.2) — 인용하려면 Chevrier 원문을 직접 본다.

---

## 13. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- "금속 (GGA) 과 전이금속 산화물 (GGA+U) 을 잇는 반응의 오차를 금속마다 하나의 에너지 조정 ΔE_M 으로 빼면, 49 삼원 산화물 생성엔탈피의 MAE 가 464 에서 약 45 meV/atom 으로 준다 (Jain *et al.* 2011, p.5–6)." [인쇄]
- "이 보정은 순수 GGA+U 반응에서는 상쇄되고 두 수준을 잇는 반응에만 작동한다 (Jain *et al.* 2011, p.5)." [인쇄]
- "보정값은 사용한 U 와 O₂ 에너지에 딸려 있어 그 값을 바꾸면 다시 맞춰야 한다 (Jain *et al.* 2011, p.8)." [인쇄]
- ⛔ "Ni 3d U = 6.2 eV (Jain *et al.* 2011)" — 쓰지 말 것.

---

## 14. [미확인] 목록 (본문 10 쪽 전수에 없음 · 또는 원문 밖)

- 컷오프 eV · 스미어링 · PAW 판 · 이원 산화물 자기 배열.
- ΔE_M 맞춤에 쓴 이원 산화물 개별 수치 · 각 금속 이원 산화물 목록 (그림 라벨뿐).
- O₂ 재맞춤의 참값 (0.166 eV/atom vs 표의 0.8375 eV/O).
- CuAl₂O₄ 실험값의 원표 (Kubaschewski) 확인.
- 이 방법이 MP · pymatgen 보정으로 들어간 경위 · MP2020 값과의 관계 (원문 밖).
- SDCP 새 원고판에서 이 논문이 붙은 문장.

---

## 15. 참고문헌 — 우리가 더 볼 것 (litdb 에 없음 · `ls` · grep 확인)

- L. Wang, T. Maxisch, G. Ceder, *Phys. Rev. B* **73**, 195107 (2006) — ref 15 · O₂ 1.36 eV 보정 · U 맞춤 방법의 원전 (litdb 카드 없음 · `wang2006` 파일 없음).
- S. L. Dudarev *et al.*, *Phys. Rev. B* **57**, 1505 (1998) — ref 38 · +U 형식 원전 [서지는 원문 목록 그대로 · 내용 미확인].
- A. Jain *et al.*, *Comput. Mater. Sci.* **50**, 2295 (2011) — ref 18 · 고속 계산 기반 · U 1.9 (Fe 황화물) · 정확도 자료 (banerjee2020 카드가 ref 78 로만 적음).
- V. L. Chevrier, S. P. Ong, R. Armiento, M. K. Y. Chan, G. Ceder, *Phys. Rev. B* **82**, 075122 (2010) — ref 25 · HSE06 40 배 · 0.35 eV/O₂ [서지는 원문 목록 그대로].
- S. Lany, *Phys. Rev. B* **78**, 245207 (2008) — ref 22 · ΔH²⁹⁸ − ΔH⁰ < 0.03 eV/atom.
- R. E. Doe, K. A. Persson, Y. S. Meng, G. Ceder, *Chem. Mater.* **20**, 5274 (2008) — ref 47 · LiFeF₃ GGA · Fe 맞춤 [서지는 원문 목록 그대로 · 내용 미확인].
- G. C. Moore *et al.*, *Phys. Rev. Mater.* **8**, 014409 (2024) — 같은 SDCP 업로드 묶음 S2 (N-206 · 따로 카드) · Ni MP Ueff 6.2 의 논문 출처.

---

## 16. 용어집 (이 카드를 자립시키기 위해 · 뜻은 원문 쓰임 그대로)

- **GGA (PBE)**: 일반화 기울기 근사 교환상관 범함수. 이 논문에서는 금속 원소 · 비국재 (금속성 · 공유성) 화합물에 쓴다 (Fig. 1 캡션).
- **GGA+U (Dudarev)**: d 궤도에 현장 쿨롱 벌점을 더한 GGA. Dudarev 회전 불변 형식이라 U 와 J 가 U−J 하나로만 들어가고, 원문은 이를 그냥 'U' 라 부른다 (식 (1) · p.2).
- **ΔE_M (에너지 조정값)**: 금속 M 마다 하나인 상수. 이원 산화물 실험 생성엔탈피와 계산값의 차를 금속 분율에 대해 원점 직선으로 맞춘 기울기 (Fig. 2 · p.5). GGA+U 총에너지에서 n_M ΔE_M 을 뺀다 (식 (6)).
- **다리 (bridge) 반응**: 한쪽은 GGA (금속), 다른 쪽은 GGA+U (산화물) 인 반응 — 예 반응 [4] Fe + ¾O₂ → ½Fe₂O₃. 보정이 실제로 결과를 바꾸는 곳은 여기뿐이다 (p.5).
- **O₂ 보정 (Wang)**: GGA 의 O₂ 결합 · 상관 오차를 메우는 1.36 eV 조정 (ref 15 · p.2). '재맞춤 O₂' 는 49 삼원 산화물 MARE 를 최소로 한 다른 O₂ 에너지 (p.6 · §11 ③).
- **MAE · MARE**: 평균 절대 오차 (meV/atom) · 평균 절대 상대 오차 (%) — 49 삼원 산화물 시험의 지표 (p.5–6).
- **상도 (0 K 볼록 껍질)**: 0 K · 0 atm 총에너지로 그린 안정상 그림 (Fig. 5 캡션). 껍질 위의 상만 '안정' 으로 나온다.
- **자기 상호작용 오차**: GGA 가 국재 d 전자의 에너지를 틀리게 주는 원인으로 원문이 든 것 (서론 · p.1). +U 가 이를 줄이지만 국재 ↔ 비국재 사이 에너지 차는 못 맞춘다는 것이 이 논문의 출발점.

---

## 🔗 관련 카드

- [`zhu2015_esw_grand_potential_origin`](zhu2015_esw_grand_potential_origin.md) — 이 혼합 보정 스킴을 refs 18–19 로 쓴 ESW grand-potential 원전 (우리 ESW 형식의 원전).
- [`zhu2016_first_principles_interface_stability_assb`](zhu2016_first_principles_interface_stability_assb.md) · [`richards2016_interface_stability_pseudobinary`](richards2016_interface_stability_pseudobinary.md) — 계면 반응성 계산에서 이 스킴으로 절연체 / 금속 혼재 반응을 처리 (§8-3 2차 확인: 맞음).
- [`xiao2019_cathode_coating_screening`](xiao2019_cathode_coating_screening.md) · [`fitzhugh2019_ht_functionally_stable_interfaces_sulfide`](fitzhugh2019_ht_functionally_stable_interfaces_sulfide.md) · [`aykol2016_ht_cathode_coating_design`](aykol2016_ht_cathode_coating_design.md) · [`nolan2019_chemistries_stable_high_energy_cathodes`](nolan2019_chemistries_stable_high_energy_cathodes.md) · [`wang2026_interface_stability_kinetics_sulfide_assb`](wang2026_interface_stability_kinetics_sulfide_assb.md) — MP 에너지 (혼합 보정 계보) 로 hull · 코팅 · 계면을 고른 고속 스크리닝 카드들.
- [`han2025_icep_binder_ultrahigh_loading_ncm811`](han2025_icep_binder_ultrahigh_loading_ncm811.md) — 이 논문의 U (Ni 6.0 · Co 3.4 · Mn 3.9) 를 CASTEP 에 씀 (Table I 과 맞음).
- [`park2026_mattergen_fluoride_ion_electrolyte`](park2026_mattergen_fluoride_ion_electrolyte.md) — Ni U_eff 6.2 를 MP 관례로 적음 (이 논문에 돌리지 않음 · 맞음).
- [`he2019_dft_for_battery_materials_review`](he2019_dft_for_battery_materials_review.md) · [`peng2023_ebeam_charging_li_growth`](peng2023_ebeam_charging_li_growth.md) — 이 논문을 인용하는 이웃 카드.
- ⚠ [`jain2026_ml_pipelines_solid_state_electrolyte_design`](jain2026_ml_pipelines_solid_state_electrolyte_design.md) — 이름만 같은 **다른 논문** (2026 리뷰).
- [`moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo`](moore2024_high_throughput_hubbard_u_hund_j_linear_response_tmo.md) — 같은 SDCP 업로드 묶음 S2 (N-206) · Ni MP U_eff 6.2 가 인쇄된 곳 (MP 기본값으로만 · Table I · II · SI). 선형응답 Ni 값은 그 카드 참조.

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 서지: PDF 첫 쪽 (제목 · 저자 7 · 소속 · 접수 · 게재 · DOI · PACS) · 끝쪽 교신 주소.
- 중복: `litdb/papers/` 812 파일 · DOI `045115` · 제목 · 'Jain' grep — 이 논문 카드 없음 (jain2026 은 다른 논문). 인용하는 카드 9 개 확인 (§8-3).
- SI: 본문 전수에서 'Supplemental' · 'SI' · 'supporting' 부름 0 건 → SI 누락 없음.
- PDF sha256 = 12-08 SDCP 점검의 사용자 PDF 와 같다 (`kb/papers/sdcp_v13_citation_check_dft_dem_2026_12_08.md` §7).
- '6.2' 검색: 본문 글자 추출 전수 0 건 (Table I Ni 6.0 · 6.4).
- Table III 49 행 · MAE · MARE · 열 관계: Python 으로 PDF 글자를 읽어 다시 셈 (§3-5 · §11 ③ ④).
- Fig. 2 · 3 · 5 의 [판독] 값 · 패널 내용 · 축: 원해상도로 다시 봄 (Fig. 2 는 Table III 대응으로 교차 확인 · V 패널 삼원 점 8 개로 정정).
- 쪽 번호: PDF 쪽 = 인쇄 쪽 (045115-1 … -10 · 쪽마다 바닥글 기계 대조) · 카드의 그림 · 표 · 식 · 인용 쪽 (Table I p.2 · Fig. 1 p.3 · Fig. 2 p.4 · Fig. 3 · 식 (7) · 464 p.5 · Fig. 4 · 0.166 · 45 p.6 · Fig. 5 · 식 (8) p.7 · Table II · 7.5–21 % · U 1.9 · 0.35 eV p.8 · Table III p.9) 을 PDF 글자로 확인.
- 크롭 33 장: 그림 · 표 한 장씩 · 식 · 글은 모음 띠로 전부 · 표 3 장 손 재크롭 (도구가 쪽 전체로 자름) · 표 캡션 꼬리 2 개 잘라냄 (figures.json `recrop` · `caption_fix`).
