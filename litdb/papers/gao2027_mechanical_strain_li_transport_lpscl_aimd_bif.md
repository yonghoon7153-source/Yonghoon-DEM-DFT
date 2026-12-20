<!-- digest 초판 2026-12-18 (litdb-curator · N-165 · 정독 NN 204 · git 미사용 — 커밋은 메인 세션).
     ① PDF 두 개 = 한 논문: 본문 11 pp `litdb/inbox/bd9518c0-main.pdf` (sha256 e25754c35ff5829dcce378b48413b68713dd270736f4f829ae4546caf84e21a3)
        + SI 30 pp `litdb/inbox/8d0b5dea-SI.pdf` (sha256 454ca37bda5f9f5c67771209f93f4fbda62b8231f1f83934f6527a3be69c7eec).
        텍스트 전문 정독 (본문 §1–§4 · 참고문헌 38 · SI Supporting Note S1–S8 · 표 S1–S56 · 그림 S1–S10 캡션).
     ② 크롭 99 장 = 그림 16 (본문 6 · SI 10) + 표 61 (본문 5 · SI 56) + 식 2 + 근거 문단 20.
        도구 표 크롭 58 장 전부 다시 자름 (본문 표 5 장은 bbox 가 페이지 전체 · SI 표는 위아래 본문 · 이웃 표 조각을 삼킴 · 두 쪽 걸친 표 6 개는 첫 쪽만 잡힘 → 이어 붙임: S2 · S13 · S17 · S37 · S50 · S53).
        추출기가 놓친 SI p20 표 3 개 (S54 · S55 · S56 — missing_labels) 손 크롭.  캡션 교정 4 (Fig. 1 끝에 본문 붙음 · Fig. 2 · 3 · 5 잘림 · Fig. 6 쪽 번호).
        전부 열어 봄: 그림 16 장 (본문 6 장 개별 · SI 10 장 접촉 시트) · 표 61 장 (접촉 시트 6 장) · 식 2 · 문단 20 (접촉 시트 2 장) · `Fig. 5c` 는 500 dpi 확대 판독.
     ③ 텍스트층 함정: 소프트 하이픈 (U+00AD) 이 줄끝마다 있음 · 'af­fine' 등 · SI 표 머리글 줄바꿈 ('Referen ce') · 본문 각 쪽 머리말 'X. Gao et al. / Journal of Energy Storage 187 (2027) 125563' 은 옮기지 않음.
     ④ 확인: talk 인입 대기열 미등재 (대기열 있는 talk = `talks/lee2026_skku_mlip_materials_design.md` 하나 · 이 편 행 없음) ·
        우주 읽기 목록 미등재 (`litdb/_curation/space_reading_list.json` — DOI · 제목 · slug 다 없음 · 3c 해당 없음) · Jeff Sakamoto 비공저.
     ⑤ 1저자 요청 (12-18): "dft, dem 잘 분류해서 써줘" → 계산 내용은 §3–§8 (DFT 트랙) · DEM 쪽은 §11 'DEM · 압밀 관점' 한 절에 따로 모음.
     ⑥ 2026-12-20 보강 (듀엣 세션 · 전수조사 뒤 1저자 '보강도 해'): 본문 §3.1–§4 · SI Note S4–S6 (표 S32–S47 · S51) 다시 정독 →
        §5 절별 결과 보탬 (5.2 MSD 성분 · B 성분 표 S45 · 5.3 연결성 · Morgan 대조 · 5.4 압축 큰 변형 교환 · Pback · Žguns 대조 · 5.5 표 S38 상태별 · 사상 · 문턱 · 표본 모형 민감도 · 5.6 창 B ab+2 % · RDF 한정 · 5.7 결론 절) ·
        Q&A 로그 7 쌍 (원문에서만 답) · §10 원문 내부 이상 1 (c −10 % 블록 구간이 점추정을 안 품음) · 참고문헌 17 → `hayashi2016_…` 카드 연결.
        [판독] 다시 봄: `Fig. 5c` 눈금 어긋남 판단 유지 (400 dpi 재판독 — 0 기준선 ≈+3.9 % 자리) · `Fig. 4a` '≈+0.1 높게' 는 일정한 치우침이 아니어서 고침 · `Fig. 5a` 판독 = `Table S51` ±0.0005 Å² 안 · `Fig. 5b` 판독 = `Table S51` ±0.001 Å 안.
        쪽 확인: 본문 인쇄 쪽 = PDF 쪽 (1–11) · SI 쪽 = PDF 쪽 (1–30) — 카드 쪽 인용 전부 맞음 (p2 · p3 · p4 · p5 · p7 · p8 · p10 · SI p3 · SI p16).
        근거 문단 크롭 20 장 + 식 2 장 다시 열어 봄: `txt_p8_ne_conductivity.png` 위 가장자리에 앞 줄 글자 꼬리가 걸려 있어 그 줄만 지움 (본문 글자 · 위첨자 e² 온전). 나머지는 글자 잘림 없음 (단 경계에서 앞뒤 문장 조각이 붙은 크롭 3 장 — p2 둘 · p5 bif — 은 줄 단위라 그대로 둠). -->

# Mechanical strain-regulated lithium-ion transport in argyrodite Li6PS5Cl solid electrolyte: A first-principles study — Gao et al. (*J. Energy Storage* 187 (2027) 125563)

> slug `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` · DOI `10.1016/j.est.2026.125563` · type `DFT+AIMD (VASP PBE · 정적 구속 일축 인장 응력–변형 + 1000 K 고정셀 AIMD · 208/210 원자 무질서 Li₆PS₅Cl · Bi/F + 2Li 대조 · 실험 0)` · PDF `litdb/inbox/bd9518c0-main.pdf` (본문 11 pp · 그림 6 · 표 5 · 식 2) + `litdb/inbox/8d0b5dea-SI.pdf` (SI 30 pp · 그림 S1–S10 · 표 S1–S56) · digested `2026-12-18` · status ✅ · 태그 **[외부 · SE · argyrodite · 변형률 ↔ 수송 · 정적 역학 + AIMD · DFT 트랙 주 · DEM 쪽은 §11 한 절]**

> elements: Li, P, S, Cl, Bi, F
> methods: DFT, AIMD, MD, elastic
> 🔗 **관련**: `morgan2021_anion_disorder_superionic_mechanism_li6ps5x` (ref 14 · 무질서 → superionic 기전 · 같은 '단일 무질서 배열' 한계) · `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` (ref 13 · 격자 무름 ↔ 전도) · `deiseroth2008_li6ps5x_argyrodite_high_li_mobility` (ref 12 · 원전 · a = 9.859 Å) · `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` (ref 22 · '치밀화 뒤 벌크 전도는 압력에 약하게 의존' 의 근거로 인용됨) · `doux2020_pressure_effects_sulfide_se_jmca` (ref 18) · `doux2020_stack_pressure_assb` (ref 27) · `sakuda2013_sulfide_mechanical_property` (ref 16) · `hayashi2016_sulfide_se_interface_formation_bulk_assb_li_na_review` (ref 17 · 황화물 성형성 · 영률 리뷰 · '황화물은 산화물보다 무르다' 근거로 인용됨) · `feng2020_li_deficient_argyrodite_cl_disorder` (ref 30) · `janek2016_solid_future_battery_development` (ref 2) · `xiao2020_interface_stability_ssb_review` (ref 21) · `banerjee2020_interfaces_interphases_assb_review` (ref 5) · `chen2024_space_charge_layer_ncm_linbo3_lpscl` (ref 24 · 계면 공간전하 — 이 논문이 배제한 계면 쪽) · `wang2024_hot_pressed_lpscl_pressure_invariant_conductivity` (인용 안 됨 · '압력에 둔한 벌크 σ' 실험 쪽 앵커) · `baer2026_li_metal_argyrodite_interface_stability_transport` (인용 안 됨 · 같은 1000 K 무질서 LPSCl 의 MLIP 확산)

> **저자**: **Xiang Gao** (a,b) · Sizheng Chen (a,b) · Lin Hong (a,b) · **Xi Zhang\*** (a,b) — a 上海交通大学 기계공학원 · b 국가 자동차 동력 · 지능제어 공정연구센터 (SJTU). 교신 Xi Zhang. CRediT: Gao = 개념 · 방법 · 검토 · Chen = 초고 · 방법 · 형식 분석 · Hong = 검토 · Zhang = 지도 · 개념.
>
> **서지 (본문 p1 표지 대조 — 브리프 서지와 차이 없음)**: *J. Energy Storage* **187** (2027) **125563** · 'Research papers' · 접수 2026-07-03 · 수정 2026-09-24 · 수리 2026-11-04 · 온라인 2026-12-08. 기금 NSFC 52507259 · SJTU 창업 WH220402052 · NSFC 52577237. 데이터 '요청 시 제공' (공개 저장소 없음). 참고문헌 38.
>
> **구성**: 본문 §1 서론 · §2 방법 (2.1–2.6) · §3 결과 (3.1 일축 역학 · 3.2 변형률 → 확산 · 3.3 지속 교환 · 3.4 큰 변형률 · 3.5 Bi/F · 3.6 창 · 배위 · 밀도) · §4 결론 / SI = Note S1 전자구조 설정 · S2 기준 상태 · 앙상블 · S3 정적 하중 · 접촉 · 국소 부피 · S4 확산 · 교환 · 불확실도 · S5 수송 결과 · S6 쌍 구조 · 밀도 · 창 · 연결성 · S7 분석 코드 · 자료 기록 · S8 그림.
>
> **본 digest 에서 실제로 본 그림**: 16 장 전부 (`Fig. 1`–`Fig. 6` · `Fig. S1`–`Fig. S10`) + 표 61 장 크롭 전부 + `Fig. 5c` 500 dpi 확대.

---

## 0. 이 digest 를 읽는 법 — DFT 트랙 / DEM 트랙 나눔 (먼저)

| 부분 | 어느 트랙 | 절 |
|---|---|---|
| 정적 DFT 구속 일축 인장 (응력 · 구간 강성 K · 접촉 재배열 · 국소 부피 η) | **DFT** (기계물성 축 C) | §3a · §5.1 · §8a |
| 1000 K AIMD — 이중축 ±2 % · ±10 % · 일축 ±10 · ±20 % 에서 Dtr · 지속 교환 · 창 · RDF | **DFT** (이온전도 축 A) | §3b–§3d · §5.2–§5.6 · §8b |
| Bi/F + 2Li 조성 효과 | **DFT** (도핑 축 F · 기전 탐침만) | §3e · §5.5 |
| 적층압 · 300 MPa 압밀 · 입자 · 접촉 · 기공 과의 관계 | **DEM** (A 압밀 축 · 결과 전 대조 항목) | **§11 'DEM · 압밀 관점'** 한 곳 |

- **이 논문은 순수 계산 논문이다 — 실험 0 · 입자 0 · 기공 0 · 입계 0.** 주기 경계 단결정 무질서 셀 하나 (조성마다) 의 벌크 응답만 본다. 저자 스스로 *"These homogeneous constrained-loading responses are distinct from a cell-level stack-pressure condition"* (p5 · `txt_p5_stress_peak_K_interval.png`) 와 *"designed to isolate bulk strain effects from extrinsic contact and densification effects"* (p2 · `txt_p2_isolate_bulk_strain.png`) 라 적었다.
- **정적 역학은 인장뿐이다** (SI p3 *"The mechanical dataset contains tensile states only"* · `txt_si_p3_tensile_only_reference_stress.png`). 압축 쪽 정적 강성은 없다. AIMD 는 압축 (−2 · −10 · −20 %) 도 있다.
- **기준 셀이 응력 0 이 아니다**: 정적 기준 V0 = 4344.859 Å³ 에서 평균 법선 응력 U 1.190–1.191 · B 1.080–1.081 GPa (인장 양수 · `Table S4`). 'Δσ' 는 이 값을 빼서 원점만 옮긴 것이다 (*"sets the plotted origin without making the reference cell stress-free"* · SI p3).
- **K 는 영률이 아니다**: 다른 두 격자 벡터를 고정한 '구속 일축' 구간 기울기다 (*"not a conventional Young's modulus"* · p2 · `txt_p2_strain_protocol_K_definition.png`).
- 숫자 표지: **printed** = 원문 인쇄값 · **[판독]** = 그림 읽음 · **[카드 산술]** = 이 카드가 원문 값으로 계산 · **[미확인]** = 원문으로 닫지 못함.

---

## 1. 한 줄 요약

무질서 Li₆PS₅Cl (Li₉₆P₁₆S₈₀Cl₁₆ · 208 원자) 와 Bi/F + 2Li 셀 (Li₉₈P₁₅BiS₈₀Cl₁₅F · 210 원자) 을 VASP PBE 로 [100] · [110] · [111] 구속 일축 인장 (0–20/25 %) 하고 1000 K AIMD 를 이중축 ±2 % 등에서 돌렸다 — **구간 강성은 방향 · 구간마다 다르고 (U 0–2 % 26.4–29.5 GPa → 2–4 % 11.9–18.5 GPa · `Table 2`) 응력 손실은 Li–Cl 접촉 재배열과 같이 가며 P–S 64 개는 끝까지 유지된다 (`Table 1`)**; 확산은 **U ac + 2 % 만 +37.27 % [9.77, 68.20] 로 '해상'** 되고 나머지 다섯 ±2 % 효과는 구간이 0 을 포함한다 (`Table S40`); +10 → +20 % 에서 교환 수는 2.3–2.5 배인데 Dtr 은 늘지 않는다 (§3.4). 모든 구간은 **궤적 하나 안의 Li 묶음 부트스트랩**이고 독립 반복이 아니다.

---

## 2. 메타 / 동기 / 질문

- **동기 (p2 · `txt_p2_bulk_vs_contact_pressure.png`)**: 황화물 ASSB 는 적층압 아래 운전 → 성능 이득이 계면 · 미세구조 효과인지 벌크 이온 수송의 고유 변화인지가 질문. Korjus 2025 (ref 22) 를 '고품질 접촉 · 치밀화가 이뤄진 뒤 벌크 수송은 압력에 비교적 약하게 의존' 의 근거로 인용 → 그래서 **'균일 정수압이 못 잡는 비정수압 국소 변형장' 이 Li 망을 어떻게 바꾸나** 로 질문을 옮김.
- **질문**: ① 방향별 정적 응답 (응력 · 강성 · 국소 재배열) ② ±2 % 이중축 변형이 Dtr 을 바꾸나 · 그 기전 (교환 빈도 대 되돌아옴) ③ Bi/F + 2Li 가 그 응답을 바꾸나.
- **틀**: β-Li₃PS₄ 변형률 민감도 (Žguns & Yildiz 2022 · ref 33) 의 argyrodite 판. 저자들의 위치 설정: *"an atomistic understanding of how elastic strain and defect chemistry jointly reorganize the Li migration network in anion-disordered LPSC remained limited"* (p2).

---

## 3. 핵심 수치 총정리 ★

### 3a. 정적 구속 일축 인장 (DFT · `Table 2` · `Fig. 3a,b` · `Table S4` · `Table S10`–`S27`)

| 양 | U [100] | U [110] | U [111] | B [100] | B [110] | B [111] | 위치 · 표지 |
|---|---|---|---|---|---|---|---|
| 기준 V0 (Å³) | 4344.859 | 4344.859 | 4344.859 | 4344.859 | 4344.859 | 4344.859 | `Table S4` printed |
| σnn(0) (GPa · 인장 +) | 1.1010 | 1.1593 | 1.3105 | 1.1500 | 1.1108 | 1.2395 | `Table S4` printed |
| 평균 법선 응력 (GPa) | 1.191 | 1.190 | 1.190 | 1.080 | 1.080 | 1.081 | `Table S4` printed |
| Δσ(+2 %) (GPa) | 0.5370 | 0.5906 | 0.5282 | 0.6209 | 0.6931 | 0.7067 | `Table S10` · `S13` · `S16` · `S19` · `S22` · `S25` printed |
| **K 0–2 % (GPa)** | **26.85** | **29.53** | **26.41** | **31.05** | **34.65** | **35.34** | `Table 2` printed |
| **K 2–4 % (GPa)** | **18.46** | **15.70** | **11.88** | **18.16** | **8.74** | **6.83** | `Table 2` printed |
| Δσ 최대 · 그 뒤 | 1.575 @12 % → 1.051 @14 % | ≈1.30 평탄 6–10 % | 1.295 @10 % → 0.733 @12 % | — | — | — | p5 printed (`txt_p5_stress_peak_K_interval.png`) |

- B 의 0–2 % K 는 U 보다 **15.6 · 17.3 · 33.8 %** 높고 ([100] · [110] · [111]) 2–4 % 에서는 [100] 비슷 · [110] **−44.3 %** · [111] **−42.5 %** (p5 printed · `txt_p5_bif_stiffness.png` · 검산 [카드 산술]: 31.05/26.85 = 1.156 · 34.65/29.53 = 1.173 · 35.34/26.41 = 1.338 · 8.74/15.70 = 0.557 · 6.83/11.88 = 0.575 — 일치).
- U [100] 0–25 % 전 점 (`Table S10`): K 26.85 (0–2) · 18.46 (2–4) · 16.76 (4–6) · **1.85 (6–8)** · … → 강성이 4 % 이후 이미 크게 꺾인다. U [110] 6–8 % K = **−0.13** (`Table S13`) · U [111] 4–6 % 6.13 · 6–8 % 7.94 (`Table S16`) — 단조가 아니다.
- 데이터 크기: U 39 상태 (0–20 % 2 % 간격 + 23 · 25 %) · B 36 상태 (0–22 % 2 % 간격) (p2 · SI p3). 그림 `Fig. 3a,b` 는 0–20 % 만 그림 (U 23 · 25 % 와 B 22 % 는 표에만).
- `Fig. 3a,b` 판독 [판독 · 축 눈금 비례 · 원해상도] = `Table S10`–`S25` 값과 맞음 (어긋남 없음).

### 3b. 접촉 재배열 · 국소 부피 (DFT 정적 · `Table 1` · `Table S7`–`S9` · `Table S11`–`S12` · `Fig. 3c,d` · `Fig. S2`–`S4`)

- 기준 접촉 수 (U 고유 컷오프): **Li–Cl 68 · Li–S 292 · P–S 64** · B: Li–Cl 65 · P–S 60 (`Table 1` · `Table S11` · `Table S20` printed).
- 컷오프 (`Table S7`): Li–Cl U 3.005 / B 3.095 · Li–S U 3.095 / B 2.905 · P–S U 2.305 / B 2.295 Å · 공통 3.005 / 2.905 / 2.295 Å · Li–F 2.455 · Bi–S 3.565 Å (B 만). ⚠ **U 와 B 의 '고유' 컷오프가 Li–S 에서 0.19 Å 다르다** — 접촉 수를 조성끼리 견줄 때는 공통 컷오프 표 (`Table S28`–`S29`) 만 쓸 것.
- U [100] (`Table 1`): 4 % 에서 Li–Cl 3 개 잃고 3 개 생김 (총 68 유지) · 12 % 총 66 · 14 % 65 · **P–S 64 는 전 변형률에서 유지**. 12 → 14 % 직접 비교: Li–Cl 2 잃고 1 얻음 · Li–S 14 잃고 5 얻음 · P–S 0/0 (p5 printed · `Table S9` · `txt_p5_li_cl_exchange_ps_intact.png`).
- 큰 변형률에서는 Li–S 쪽 재배열이 더 크다: U [100] Li–S 잃음/얻음 4/1 (4 %) → 26/11 (14 %) → 63/44 (23 %) · 같은 구간 Li–Cl 3/3 → 8/5 → 9/5 · P–S 는 U 세 경로 모두 25 % 까지 64 유지 (`Table S11` · `S14` · `S17` printed). ⇒ 저자 요약의 'Li–Cl 재배열' 은 기준 대비 Li–Cl 총수 기준이고, 끊기고 생기는 접촉 **개수**는 Li–S 가 훨씬 많다 (Li–S 기준 총수 292 대 Li–Cl 68).
- 응력 손실과의 관계는 **동반 (association)** 이다 — 저자도 *"Post-maximum stress loss denotes reduced load bearing under these constraints, without identifying a macroscopic crack"* (p2).
- 국소 부피 ηᵢ = Vᵢ(이완)/Vᵢ(affine) − 1 (Voronoi · SciPy/Qhull `Qbb Qc Qz` · SI Note S3): U [100] Q95 24.30 → 27.91 % (12 → 14 %) · 중앙값 −0.42 → −3.20 % · 20 % 에서 Q95 32.52 / 33.95 / 27.60 % ([100] / [110] / [111]) (`Table S12` · `S15` · `S18` printed). Q95 는 자리 백분위이고 신뢰구간이 아니다 (캡션 축자).
- 4 % 에서 Li–Cl 을 잃은 Li (3 개) 대 유지한 Li (53 개): η 중앙값 10.51 대 0.02 % · 비아핀 잔차 0.829 대 0.022 Å² ([100] · `Table S8` printed) → **접촉을 잃는 Li 가 국소 부피 · 비아핀 변위를 몰아서 받는다**.
- B [100] 8 % 공통 컷오프 Li–Cl 손실 16.92 % (11/65) 대 U 11.76 % (`Table S28` printed).

### 3c. 1000 K AIMD — Dtr (`Table 3` · `Table S35`–`S36` · `Table S40` · `Fig. 4a` · `Fig. S7`)

단위 10⁻⁵ cm² s⁻¹ · [ ] = 궤적 내부 Li 묶음 부트스트랩 95 % (1000 회 · 2.5/97.5 백분위).

| 상태 | U Dtr | U 구간 | B Dtr | B 구간 | U 효과 (자기 bulk 대비 · `Table S40`) |
|---|---|---|---|---|---|
| bulk | **6.383** | [5.623, 7.393] | 6.909 | [5.780, 8.058] | — |
| ab −2 % | 5.259 | [4.452, 6.292] | 7.297 | [6.101, 8.794] | −17.62 [−33.4, 5.0] |
| ab +2 % | 6.424 | [5.681, 7.557] | 7.633 | [6.499, 8.880] | +0.65 [−16.5, 24.3] |
| ac −2 % | 5.829 | [4.826, 6.868] | 6.823 | [5.387, 8.022] | −8.68 [−27.9, 11.8] |
| **ac +2 %** | **8.762** | **[7.505, 10.210]** | 8.251 | [7.045, 9.347] | **+37.27 [9.8, 68.2]** ← 유일하게 해상 |
| bc −2 % | 5.607 | [4.747, 6.479] | 6.096 | [5.177, 7.007] | −12.16 [−30.0, 5.9] |
| bc +2 % | 7.279 | [6.005, 8.596] | 7.246 | [6.359, 8.707] | +14.04 [−11.1, 40.9] |

- 본문 표기: *"Undoped ac + 2% increases Dtr by 37.27% relative to bulk, with a primary interval of [9.77%, 68.20%]"* (p7 · `txt_p7_acplus2_only_resolved.png`). 같은 문단: *"the remaining effects are unresolved rather than established as absent"*.
- **ab + 2 % 와 ac + 2 % 는 부피비가 같다** (이중축 +2 % → 1.0404 · `Table S3`) 그런데 Dtr(ac+2 %)/Dtr(ab+2 %) = **1.364 [1.078, 1.662]** (U) · B 는 **1.081 [0.881, 1.317]** (SI p16 Note S5 · 본문 p7 · `txt_p7_ab_ac_equal_volume_ratio.png`) → **같은 부피 변화에서 방향만 다른 두 상태의 차이** — 이 논문의 핵심 관찰.
- 큰 변형률 (U · `Table S36` · `Table 5`): ab +10 % 7.879 · ac +10 % 7.743 · bc +10 % 8.264 · **a +10 % 8.928 (×1.399)** · b +10 % 7.665 (×1.201) · c +10 % 8.690 · a +20 % 8.795 · b +20 % 6.011 · c +20 % 7.851 · **압축**: ab −10 % **2.922** · ac −10 % **2.461** · a −10 % 4.477 · b −10 % 4.891 · c −10 % 4.183 · a −20 % 2.831 · b −20 % 2.982 (구간 없음) · c −20 % 2.666 · **bc −10 % Dtr 미보고**.
  - [카드 산술] 자기 bulk 대비 비: ab −10 % 0.458 · ac −10 % 0.386 · a −10 % 0.701 · a −20 % 0.444 · ab +10 % 1.234. 압축 큰 변형은 Dtr 을 절반 아래로 떨어뜨리는 방향 — 단 저자는 이 상태들의 효과 구간을 따로 내지 않았다 (Li 묶음 구간끼리 겹치지 않는 것은 형식 검정이 아니다).
- 1 ps 시간원점 블록 구간 (민감도 · `Table S36` 셋째 열) 은 Li 묶음 구간보다 훨씬 좁다 (bulk [6.285, 6.643] 대 [5.623, 7.393]) — 저자는 Li 묶음을 주 구간으로 둔다 (§10 참고).
- NE 전도도 (1000 K · 상호상관 무시 · `Table S46`): U **2.588** S cm⁻¹ [2.280, 2.997] · B 2.795 [2.338, 3.259]. [카드 산술] n_Li = 96/4402.252 Å³ 로 σ = n e² D/(k_B T) 재계산 → 2.587 S cm⁻¹ (일치). 저자: *"supplies neither an independent collective-transport test nor a room-temperature extrapolation"* (p8 · `txt_p8_ne_conductivity.png`).

### 3d. 지속 교환 · 창 (`Table 4` · `Table S37` · `Table S51`–`S52` · `Fig. 5a,b` · `Fig. S5`–`S6`)

| U 상태 | 교환 수 | ν (ps⁻¹ Li⁻¹) | Pback (%) | C1 | 위치 |
|---|---|---|---|---|---|
| bulk | 363 | 0.1891 | 42.55 | −0.5732 | `Table 4` printed |
| ab +2 % | 405 | 0.2110 | 41.85 | −0.5779 | `Table 4` |
| ac +2 % | 403 | 0.2099 | 38.22 | −0.4894 | `Table 4` |

- ab + 2 % 와 ac + 2 % 는 교환 수가 거의 같고 (405 대 403) 평균 step ≈7.366 Å · D_RW,event 1.9083 대 1.8990 ×10⁻⁴ cm² s⁻¹ · 평균 창 반지름 1.17260 대 1.17376 Å · 창 MSF 0.005850 대 0.005919 Å² (`Table 4` · `Table S51` printed) — **활동 · 평균 기하가 같은데 Dtr 이 1.364 배** → 차이는 되돌아옴 (Pback 41.85 → 38.22 %) 과 인접 사건 반상관 (C1 −0.5779 → −0.4894) 쪽에 있다 (p7 · `txt_p7_ab_ac_equal_volume_ratio.png`). 저자는 Pback · C1 을 *기술 통계*로 한정 (*"remain descriptive statistics"*).
- 창 (bulk 대비): ab + 2 % · ac + 2 % MSF +18.43 · +19.81 % · 평균 반지름 +1.48 · +1.58 % (p8–9 · `Fig. 5a,b` · `Table S51`).
- 연결성: U ±2 % 여섯 상태 모두 16 cage 방문 · 최대 성분 16 · winding rank 3 (`Table S52`) — 망은 끊기지 않는다.
- +10 → +20 % (U · p8 · `txt_p8_large_strain_exchange_vs_dtr.png`): 교환 a 539 → 1235 (×2.29) · b ×2.28 · c ×2.45 · 그런데 Dtr a 8.928 → 8.795 · b 7.665 → 6.011 · c 8.690 → 7.851 · Pback a 45.54 → 50.92 % · C1 −0.5891 → −0.6650 → **교환이 많아져도 되돌아옴 · 반상관이 커져 순 수송은 안 는다**.

### 3e. Bi/F + 2Li 조성 효과 (`Table S38`–`S39` · `Table S44` · `Fig. S8` · `Fig. S10`)

- 같은 상태 Dtr 변화 (B 대 U · `Table S39`): bulk **+8.24 % [−13.60, 30.42]** (해상 안 됨) · **ab −2 % +38.77 % [6.50, 79.20]** (유일 해상) · ab +2 % +18.82 · ac −2 % +17.06 · ac +2 % **−5.83 % [−24.59, 16.05]** (p8 · `txt_p8_bif_composition_effect.png`).
- 1 Li 당 교환 빈도는 일곱 상태 모두 **+16.8 – +65.2 %** (`Table S38` · bulk 363 → 516 · ν 0.1891 → 0.2633 ps⁻¹).
- 상대 변형률 응답비 I(s) 여섯 구간 모두 1 포함 (`Table S41`) — **Bi/F 가 '변형률 민감도' 자체를 바꾼다는 증거 없음**.
- 구조: P–S 첫 피크 ≈2.07 Å · CN ≈4 · Bi–S 피크 2.59–2.65 Å · CN 3.77–4.79 · Li–F 1.79–1.83 Å (p9 · `Fig. 6` · `Table S47`).
- 저자 한정 (p3 · `txt_p3_bif_model_caveat.png` · p10): Bi³⁺ 형식 원자가 가정 · *"Its phase stability, defect-formation energies and synthesizability have not been established"* · *"mechanism-probe rather than a quantitative prediction"* · Bi · F · 추가 Li 효과는 분리 안 됨.

---

## 4. 재료 & 방법 — 우리가 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 모델 (§2.2 · §2.5 · SI Note S2 · `Fig. 1`)

- 2 × 2 × 1 관용 초격자 (관용 셀 4 f.u. × 4 = 16 f.u.) · **U = Li₉₆P₁₆S₈₀Cl₁₆ (208 원자)** · **B = Li₉₈P₁₅BiS₈₀Cl₁₅F (210 원자)** — P 하나를 Bi 로 · Cl 하나를 F 로 · Li 2 개 추가.
- 무질서: 명목 할라이드 (4a) 와 자유 S (4d) 자리 사이 부분 반자리 교환 · S:Cl 5:1 유지 · **배열은 하나** — *"The present work uses a single explicit disordered realization as a mechanistic representative of anion-disordered LPSC. Directional responses are therefore configuration-specific and establish neither disorder-averaged intrinsic anisotropy nor isotropy."* (p2 · `txt_p2_single_disorder_realization.png`). ⚠ 교환 분율 (%) 은 본문 · SI 어디에도 숫자로 없다 [미확인].
- ⚠ 자리 이름: 이 논문은 할라이드 자리 4a · 자유 S 4d 로 쓴다 (Wyckoff 원점 선택에 따라 4c/4d 로 쓰는 문헌과 다름 — morgan2021 카드는 4a/4c). 같은 물리 (자리 무질서) 이다.

### 4b. DFT 설정 (§2.1 · SI Note S1 · `Table S1` · `Table S6`)

- VASP · PAW · PBE · ENCUT 520 eV · **Γ 점 하나 (1 × 1 × 1)** · PAW: Li_sv (10 Sep 2004) · P · S · Cl (06 Sep 2000) · Bi_d (06 Sep 2000) · F (08 Apr 2002).
- 실행 파일: U = vasp.5.4.4.18Apr17 gamma-only · B bulk = vasp.6.5.1 gamma-only · **B NPT 실행 파일은 '식별 안 됨'** (`Table S1` 축자) → 조성 간 코드 판이 다르다.
- 정적: ISIF = 2 (셀 고정 · 이온만 이완) · EDIFFG −0.03 eV/Å · NSW 200 · IBRION 2 (기본) · 예외 `Table S6` (일부 EDIFF 10⁻⁶ · IBRION 1 · U [110] 16 · 18 % 는 ENCUT 600 · EDIFF 10⁻⁷) · B 정적 PREC Accurate · ALGO Normal.

### 4c. 정적 구속 일축 인장 (§2.3 · SI Note S3 · `Table S5`)

- 방향마다 셀을 재배향해 셋째 격자 벡터가 하중 축이 되게 하고 a₃(ε) = (1 + ε)a₃(0) · a₁ · a₂ 고정 (`Table S5`). 공학 변형률 ε = (L − L₀)/L₀ · 인장 양수.
- 응력: σ_tens = −0.1 σ_VASP(kB) (VASP OUTCAR 'in kB' 를 인장 양수 GPa 로) · σnn = nᵀσn · Δσnn = nᵀ[σ(ε) − σ(0)]n · **K = [Δσnn(ε_b) − Δσnn(ε_a)]/(ε_b − ε_a)** (p2 · SI p3).
- 국소 부피: affine 기준 셀 (분율 좌표 고정) 대 이완 · Voronoi · 비아핀 D²min 4.5 Å 이웃 (SI Note S3 · `Fig. S1`).

### 4d. AIMD (§2.4 · SI Note S2 · `Table S2`–`S3`)

- 조성마다 NPT (Langevin–Parrinello–Rahman · MDALGO 3 · ISIF 3 · 0 GPa · γ Li 10 · P 5 · S 5 · Cl 5 (Bi 3 · F 10) ps⁻¹ · LANGEVIN_GAMMA_L 10 · PMASS 1000) 로 1000 K 기준 부피를 정하고 → 격자 고정 → **NVT Nosé–Hoover (MDALGO 2 · SMASS 1.0) 1000 K · 20 ps · POTIM 2 fs · 10,000 프레임 (19.998 ps)** · EDIFF 10⁻⁵ (NVT) / 10⁻⁴ (NPT) · ISMEAR 0 · SIGMA 0.05 · LREAL Auto · LASPH (`Table S2`).
- 기준 부피: **U 4402.252 Å³ · B 4504.622 Å³** (`Table S3` · p3 · `txt_p3_aimd_protocol.png`). B bulk NVT 평균 T 997.188 K · 표준편차 56.863 K (`Table S2`).
- 상태: bulk + 이중축 ±2 % (ab · ac · bc) 두 조성 · U 이중축 ±10 % · U 일축 a/b/c ±10 · ±20 %. 부피비: 이중축 ±2 % 0.9604 / 1.0404 · ±10 % 0.81 / 1.21 · 일축 0.90 / 1.10 · 0.80 / 1.20 (`Table S3`).
- **상태마다 궤적 하나** (독립 속도 · 배열 반복 없음).

### 4e. 확산 · 불확실도 (§2.6 · SI Note S4 · `Table S30` · 식 (1) · (2))

- Dtr: 풀어 놓은 (unwrapped) 궤적 · 비-Li 산술평균 표류 제거 · **3D Li MSD 를 지연 2–8 ps 구간에서 자유 절편 OLS 기울기의 1/6** · 유효 원점 전부 (p4 · `txt_p4_dtr_estimator.png` · `Fig. 4b`).
- 구간: Li 이온 하나의 전 지연 기여 열을 통째 재추출 (Li 묶음 부트스트랩 · 1000 회 · 2.5/97.5 백분위) · 시간원점 블록 0.5 · 1 · 2 ps 는 민감도 · *"These intervals do not represent independent initial velocities or disorder realizations and are unadjusted for multiple comparisons."* (p5 · `txt_p5_interval_definition.png`).
- 지속 교환: 16 개 순간 음이온 중심 → 최근접 중심 분할 (cage) · 체류 문턱 · 사건 → ν · Pback · C1 · **식 (1) D_RW,event = ν⟨ℓ²⟩/6** · **식 (2) f = Dtr/D_cage,RW** (p5 · `eq_01_drw_event.png` · `eq_02_cage_ratio_f.png`).
- 사상 민감도: M0 (생산) · M1 · M2 (`Table S31`–`S34`) · B 체류 문턱 0.05/0.10/0.20 ps → 사건 776/516/356 · f 0.183/0.278/0.403 (SI Note S4).
- 창: 세 음이온 삼각 창 내접원 반지름 r_w = 2A_w/P_w (이온 반지름 안 뺌 · `Fig. 2a`) · U 261 · B 263 부모 창 (`Table S50`).
- 코드: Python 모듈 이름 · 함수만 (`Table S53` — `trajectory_io.py` · `msd_uncertainty.py` · `cage_transport_analysis_v6.py` 등) · 코드 공개 저장소 없음 · 데이터 '요청 시'.

---

## 5. 결과 — 섹션별 상세 (그림 실독 포함)

### 5.1 일축 인장 응답 (§3.1 · `Fig. 3` · `Table 1`–`2`)

- `Fig. 3a` (U) — [100] 이 12 % 에서 최고 (1.575 GPa) 뒤 14 % 에서 1.051 로 떨어지고 · [110] 은 6–10 % 평탄 (≈1.30) · [111] 은 10 % (1.295) 뒤 12 % 0.733 으로 급락. `Fig. 3b` (B) — 세 방향 모두 2 % 에서 U 보다 높지만 [100] 은 6 % 에서 U 보다 낮음 (*"higher stress increment than the undoped model at 2%, 4% and 8% strains, but a lower one at 6%"* · p5).
- `Fig. 3c` — U [100] η 중앙값은 0 근처 · Q95 는 변형률에 따라 단조 증가 (`Fig. S4` 세 방향 같음).
- `Fig. 3d` — +2 % → +4 % 사이 Li23–Cl3 접촉이 Li16–Cl3 로 바뀌는 국소 예 (Cl3 = 전역 원자 ID 195 · `Table S55`).
- 저자 해석: 응력 손실은 Li–Cl 재배열 · P–S 유지 · 국소 비아핀 수용과 같이 간다 → 'PS₄ 골격은 버티고 Li–할라이드 배위가 풀린다'. **동반 관계**이지 원인 분리 실험 (예: Li–Cl 고정 대조) 은 없다.

### 5.2 ±2 % 이중축 → Dtr (§3.2 · `Fig. 4` · `Table 3` · `Fig. 5c` · `Table S40`)

- `Fig. 4a` 점 = `Table 3` [판독 · 눈금 선형 맞춤 · 2026-12-20 다시 읽음]: U bulk ≈6.48 (표 6.383) · U ab −2 % ≈5.25 (5.259) · U ac +2 % ≈8.80 (8.762) · B ab −2 % ≈7.27 (7.297) — 차이 −0.03 ~ +0.10 으로 **한쪽 치우침 없이 판독 해상도 (±0.1) 안**. (앞 판의 '≈+0.1 높게' 는 bulk 한 점만 본 것이라 고침.)
- `Fig. 4b` 설명 (p7): bulk 에서도 MSD 의 방향 성분이 20 ps 창 안에서 *"can differ noticeably"* — 유한 시간 표본과 이 무질서 배열의 불균일 망 탓이라 저자는 **방향 성분을 고유 이방성으로 읽지 않고 평균 MSD 만** 쓴다고 밝힘. B 는 성분 표가 SI 에 있다 (`Table S45` printed): bulk Dx/Dy/Dz 7.460/6.688/6.578 (최대/최소 1.134) · ac +2 % 6.500/8.898/9.357 (1.440) · bc −2 % 5.058/5.625/7.604 (1.503) — 7 상태 최대/최소 1.070–1.503. U 성분 표는 SI 에 없다 [미확인].
- 맞춤 창 민감도 (B · `Table S34` printed): 2–6 · 2–8 · 2–10 · 4–10 ps 네 창에서 D 폭 3.10–10.18 % (ac +2 % 가 가장 큼 · 7.669–8.509). 저자: *"A high linear-fit R² alone does not establish the infinite-time diffusion limit."* (SI p13). U 의 맞춤 창 민감도 표는 SI 에 없다 [미확인].
- `Fig. 4b` MSD — 2–8 ps 맞춤 창 표시 · 세 곡선 (bulk · ab+2 · ac+2) 모두 직선 구간.
- `Fig. 5c` — 자기 bulk 대비 % 변화. 🔴 **축 눈금 문제 [판독]**: 인쇄된 y 눈금 (−40 · −10 · 20 · 50 · 80) 에 대해 0 기준선이 ≈+4 % 자리에 그려져 있고, 점들이 `Table S40` 값보다 3–7 %p 높게 읽힌다 (예: U ab −2 % ≈−11.6 대 표 −17.62 · U ac +2 % ≈40.5 대 표 37.27). 점들끼리는 0 기준선에 대해 자기 일관적 (≈5.07 px/단위) → **눈금 라벨 위치 오류로 보인다**. 정본 = `Table S40` 값.

### 5.3 지속 교환 · 변위 상쇄 (§3.3 · `Table 4` · `Fig. 2d` · `Fig. S5`)

- 같은 길이 step 여섯 개가 되돌아옴 모양에 따라 순 변위 0 또는 4ℓ 이 될 수 있다는 도식 (`Fig. 2d` — 저자: 도식이며 AIMD 에서 뽑은 것 아님).
- ab+2 대 ac+2: 활동 같고 Dtr 다름 → 차이는 사건 순서 통계. 저자 한정: *"Event return/direction differences are descriptive and do not carry the same joint-D uncertainty test."* (SI p16).
- 사상된 cage–cage 변위 (평균 ≈7.366 Å) 는 *"neither atomic path lengths nor elementary hops between crystallographic Li sites"* (p7) — cage 는 음이온 중심 하나의 최근접 영역이고 Li 자리가 아니다 (p4).
- 연결성 (p7 · `Table S52`): U ±2 % 여섯 망 모두 16 cage 방문 · 최대 연결 성분 16 · winding rank 3 → 대비는 **3 차원으로 이어진 망 안에서** 생긴 것. 저자: 같은 winding rank 라도 간선 · 가중치 · 경로 사용은 다를 수 있고, 평균 기하가 같다고 국소 구조 · 장벽이 같지는 않다.
- Morgan 2021 (ref 14 · `morgan2021_…`) 과의 관계 (p7): Morgan 은 S/할라이드 무질서 → 연결 경로 활성 · 줄 모양 협동 이동을 보였고, 이 논문은 **무질서 배열 하나를 고정한 채 하중 면만 바꿔** (같은 부피 팽창) 확산 차이를 본 것 — 무질서 정도 자체는 변수가 아니다.

### 5.4 큰 변형률 민감도 (§3.4 · `Table 5` · `Table S36`–`S37` · `Fig. S6`–`S7`)

- +10 % 일축 a 는 bulk 의 1.399 배 · 이중축 ab +10 % 는 1.234 배 (`Table 5` printed). +10 → +20 % 는 교환 ×2.3 인데 Dtr 평탄 · 하락 (§3d).
- 저자 한정 (p8 · `txt_p8_large_strain_not_service.png`): *"Because these large imposed strains, especially the ±20% uniaxial cases, extend well beyond typical operating elastic strains and may approach mechanical instability, they should be interpreted as large-deformation sensitivity tests rather than representative service conditions."*
- `Fig. S7` 판독 = `Table S36` 일치 (bc −10 % 빈칸 · b −20 % 구간 없음 · 캡션 축자).
- 일축 · 이중축 정의 (p8): 일축 V/V0 = 1 + ε · 이중축 (1 + ε)² · ab +10 % 는 a +10 % · b +10 % 를 더한 것이 아니라 **따로 돌린 궤적** (*"without assuming additive uniaxial diffusivities"*).
- b · c 도 같은 꼴 (p8 · `Table S37` printed): 교환 537 → 1224 (×2.28) · 520 → 1274 (×2.45) · Dtr 7.665 → 6.011 · 8.690 → 7.851 · Pback b 50.45 → 53.94 % · c 45.67 → 49.15 % · C1 더 음수. 저자 한정: 부피 · step 길이가 같이 변하므로 교환 수 비만으로 D_RW,event 변화를 정할 수 없고, *"without establishing diffusion saturation or a statistically resolved decrease"* (p8).
- **압축 큰 변형 쪽 사건 통계** (`Table S37` printed · 본문에는 서술 없음 — 표만): 교환 수가 bulk 363 보다 줄고 (ab −10 % 225 · ac −10 % 216 · a −20 % 216 · c −20 % 246) **Pback 이 크게 오른다** (ab −10 % 60.93 · ac −10 % 69.01 · a −20 % 64.54 · c −20 % **76.74 %** · C1 −0.71 ~ −0.79). [카드 판단] 큰 압축에서 Dtr 이 절반 아래로 떨어지는 것 (§3c) 은 '덜 뛰고 더 많이 되돌아옴' 과 같이 간다 — 저자는 압축 쪽 기전을 따로 논의하지 않았다.
- Žguns & Yildiz (ref 33 · β-Li₃PS₄) 와의 규약 차이 (p8): 그쪽은 **500–650 K** 이중축 AIMD 에서 횡 격자를 평균 응력 0 쪽으로 맞췄고 (c 축 소압축 → Li 자리 무질서 · 확산 증가), 이 논문은 **1000 K · 나머지 격자 벡터 고정** — 응력 상태가 다르므로 두 논문의 '변형률 민감도' 를 같은 양으로 견줄 수 없다.

### 5.5 Bi/F + 2Li (§3.5 · `Fig. S8` · `Table S38`–`S39` · `Table S44`)

- §3e 참고. 교환 빈도는 모든 상태에서 크게 오르는데 (+16.8 – +65.2 %) Dtr 은 ab −2 % 에서만 해상 → *"more frequent cage exchanges do not automatically guarantee faster net tracer diffusion"* (p10).
- `Table S44` cage RW 활동 B/U bulk 1.540 [1.217, 1.984] · f B/U 0.703 [0.525, 0.929] — B 는 '많이 뛰고 많이 돌아온다'.
- 사상 민감도 `Fig. S9` = `Table S32` (M1 대 M0 사건 −12.8 / −14.6 / −18.8 % 등 · 판독 일치).
- 정적 쪽 (p8 · `Table S28` · `S12` · `S21` printed): [100] 8 % 공통 컷오프에서 B 는 초기 Li–Cl 의 16.92 % (잃음/얻음 11/1) 를 잃어 U 11.76 % (8/5) 보다 많이 잃는데, η Q95 는 **10.92 대 14.12 %** · 누적 비아핀 Q95 **0.946 대 1.397 Å²** 로 더 작다 → 저자: '접촉 손실' 과 '공간 수용' 은 다른 양이다.
- 상태별 사건 (`Table S38` printed · 본문 p8 은 셋만):
  - bulk 363 → 516 · ν +39.25 % · Pback 42.55 → 42.65 % · C1 −0.573 → −0.565 · D +8.24 % (미해상).
  - **ab −2 %** 342 → 486 · ν +39.21 % · Pback **35.55 → 43.48 %** (오름) · D **+38.77 %** (유일 해상) → 저자: *"a lower Pback does not provide a universal transport ranking"* — §3.3 (활동 같음 · 순서만 다름) 과 달리 여기선 활동 · 순서가 함께 바뀐다.
  - ac +2 % 403 → 590 · ν +43.41 % · Pback 38.22 → 43.60 % · C1 −0.489 → −0.573 · D −5.83 % (미해상).
  - 나머지: ab +2 % ν **+65.20 %** (최대) · D +18.82 % · ac −2 % ν **+16.76 %** (최소) · D +17.06 % · bc −2 % +54.61 % · D +8.72 % · bc +2 % +29.69 % · D −0.45 % — 모두 D 구간 0 포함 (`Table S39`).
- B 의 자기 bulk 대비 변형률 효과 (`Table S40` B 열 printed): ab −2 % +5.62 · ab +2 % +10.49 · ac −2 % −1.24 · **ac +2 % +19.43 [−4.8, 48.7]** · bc −2 % −11.77 · bc +2 % +4.88 % — **B 에서는 여섯 모두 미해상** (U 의 ac +2 % 해상이 B 에선 안 나온다). 저자: *"A resolved response in U and an unresolved response in B do not by themselves prove that the two responses differ."* (SI p16) — 그래서 I(s) 로 직접 비교 (`Table S41` 0.870–1.282 · 모두 1 포함).
- **표본 모형이 결론을 바꾼다** (`Table S42`–`S43` printed): 시간원점 블록 (0.5 · 1 · 2 ps) 구간으로는 조성 효과가 bulk (0.5 ps [0.8, 11.8]) · ab +2 % · ac −2 % · bc −2 % 에서 **양수로**, ac +2 % 에서 **음수로** ([−12.4, −4.1]) 해상되고, I(s) 는 ab −2 % (>1) · ac +2 % (<1) 가 세 블록 길이 모두에서 해상된다. 저자는 Li 묶음을 주 구간으로 두고 *"sampling-model differences are retained rather than merged into one interval"* (SI p16) — 블록 길이 0.5–2 ps 가 최대 지연 8 ps 보다 짧아 장시간 의존을 덜 담는다는 이유 (SI p12).
- 사상 · 문턱 민감도 (`Table S32`–`S34` printed): M2 (0–10 · 10–20 ps 따로) 대 M0 에서 사상 D 는 최대 ≈4.05 % 바뀌는데 Pback 은 최대 ≈10 %p (bulk 10–20 ps −10.17 %p) 바뀐다 · B 체류 문턱 0.05/0.10/0.20 ps → 사건 776/516/356 · f ≈0.183/0.278/0.403 · 사상 D 폭 < 1 %. ⇒ **원자 Dtr 은 사상과 무관하고, 사건 수 · Pback · f 는 규약 의존** (저자 축자). B ab +2 % (Cl196) · bc −2 % (F210) 는 cage 중심이 장시간 자리를 옮겨 사건 통계가 기준 민감 (p8 · SI p13).

### 5.6 창 · 배위 · 밀도 (§3.6 · `Fig. 5a,b` · `Fig. 6` · `Fig. S10` · `Table S47`–`S51`)

- 평균 창 기하는 ab+2 와 ac+2 를 가르지 못한다 (§3d). B bulk 는 평균 반지름 · MSF 가 더 크다 (1.16783 대 1.15555 Å · MSF 0.008945 대 0.004940 Å² · `Table S51`) 인데 Dtr 이득은 미해상.
- Li 밀도: B 는 일곱 상태 모두 저문턱 점유 넓고 고밀도 핵 부피 분율은 작다 (5 %/20 % 문턱 bulk +1.117/−0.564 %p · ab +2 % +3.085/−1.512 %p · `Table S49`). 저자: 점유 부피 변화만으로 이동 이온 증가 · 연결 채널을 뜻하지 않음.
- 창 전체 표 (`Table S51` printed · 자기 bulk 대비 MSF 변화): U ab −2 % +2.33 · ac −2 % −9.81 · bc −2 % −10.91 · **bc +2 % +59.99 %** / B ab −2 % −8.15 · **ab +2 % +150.21 %** (MSF 0.022381 · 평균 반지름 1.21191 Å) · ac −2 % −31.95 · ac +2 % +7.72 · bc +2 % +35.04 %. U 는 −2 % 세 상태 평균 반지름이 모두 bulk 보다 작고 (1.138–1.140 대 1.156 Å) +2 % 세 상태는 크다 (1.173–1.178 Å).
- B ab +2 % 의 큰 MSF 는 **창 평균 자체가 천천히 옮겨 가는 것** 을 포함해 평형 진동으로만 볼 수 없다 (p9 · SI p18) — 같은 상태가 cage 사상 민감 상태이기도 하다 (Cl196 · §5.5). 개별 창 열림과 Li 통과는 짝지어 보지 않았다 (p9 · SI p18).
- `Fig. 5a,b` [판독 · 400 dpi · 2026-12-20]: (a) U bulk ≈0.0052 (표 0.004940) · U ab +2 % ≈0.0063 (0.005850) · B bulk ≈0.0092 (0.008945) · B ab +2 % ≈0.0220 (0.022381) — 차이가 +와 − 둘 다라 **판독 해상도 (±0.0005 Å²) 안 · 눈금 문제 없음** · (b) U bulk ≈1.1565 (1.15555) · U ab +2 % ≈1.1735 (1.17260) — ±0.001 Å 안. 눈금 어긋남은 (c) 패널만이다 (§5.2).
- RDF 한정 (p9): 피크 높이는 결합 세기가 아니고, P–S 배위 유지가 단단한 결정을 뜻하지 않는다. Bi–S CN 은 상태별 첫 최소까지 적분 (3.7667–4.7881 · BiS₄ 고정 안 함) · 분석 반지름 4.06 Å (Li–S · Li–Cl · Li–P · P–S) · B 만 5.00 Å 가지 (Li–F · Li–Bi · Bi–S) · 빈 0.02 Å · 가우스 평활 두 빈 (SI Note S6).

### 5.7 결론 (§4 · p9–10) — 저자 결론 문장과 카드 판정

| 저자 결론 | 카드 판정 |
|---|---|
| 구속 셀 규약에서 강성은 하중 방향 · 변형률 구간에 의존 · 응력 손실은 Li 이웃 재배열과 같이 가고 초기 P–S 는 유지 · 같은 순 접촉 수가 이웃 정체 교환 · 다른 국소 수용을 숨길 수 있다 | 원문 값과 맞음 (`Table 1`–`2` · `S8`–`S9`) · 인장 · 선응력 기준 한정 (§10 ③④) |
| Bi/F + 2Li 는 0–2 % 구속 강성을 세 방향 모두 올리지만 뒤 구간은 방향 의존 → '균일 강화' 로 나타낼 수 없다 | 맞음 (`Table 2`) |
| 1000 K AIMD 에서 변형이 Dtr 을 변형 모드 · 면 의존으로 바꾼다 · ab = ac 부피 · 창 · 활동이 같아도 Dtr 비 1.364 | 맞음 · 단 '해상' 은 U ac +2 % 하나 (§3c) · B 에선 비 1.081 미해상 |
| +10 → +20 % 교환 2 배 넘게 · Dtr 점추정 안 오름 | 맞음 (점추정 비교 · 형식 검정 아님 — 저자 축자) |
| Bi/F + 2Li 는 일곱 상태 모두 교환 빈도 ↑ · bulk 확산 이득 미해상 · ab −2 % +38.8 % · I(s) 여섯 모두 1 포함 · 교환 ↑ ≠ 순 확산 ↑ | 맞음 (`Table S38`–`S41`) · 블록 구간으로는 더 많이 해상 (§5.5) |
| 한계: 1000 K · 유한 셀 · 유한 궤적 · 무질서 · 결함 배열 의존 · B 는 '기전 탐침' · Bi · F · 추가 Li 효과 미분리 · 앞으로 배열 표본 · 긴 궤적 · 독립 반복 · 입계 · 계면 화학역학 연결 (p10 · `txt_p10_limitations.png`) | 저자 스스로 §10 의 ①⑤⑥ 을 인정 — 카드 비판과 같은 방향 |

---

## 6. 메커니즘 종합 — 저자 사슬과 고리별 증거

| 고리 | 저자 주장 | 증거 | 강도 |
|---|---|---|---|
| ① 정적 하중은 Li–할라이드 배위를 먼저 푼다 | 응력 손실 ↔ Li–Cl 재배열 · P–S 64 유지 | `Table 1` · `Table S8`–`S9` · `Fig. 3d` | 중 — 동반 관계 · 배열 하나 · 인장만 |
| ② 같은 부피 변화라도 방향이 수송을 가른다 | ab+2 대 ac+2 Dtr 비 1.364 [1.078, 1.662] | `Table 3` · SI p16 | 중 — 궤적 하나씩 · 궤적 내부 구간 · B 에선 재현 안 됨 (1.081) |
| ③ 차이는 활동이 아니라 사건 순서 (되돌아옴 · 반상관) | 교환 405 ≈ 403 · Pback · C1 다름 | `Table 4` | 약–중 — 기술 통계 (구간 없음) |
| ④ 교환 증가 ≠ 순 수송 증가 | +10 → +20 % 교환 ×2.3 · Dtr 평탄 | `Table S36`–`S37` | 중 — 큰 변형률 · 부피 · step 길이도 같이 변함 (저자 인정) |
| ⑤ Bi/F + 2Li 는 강성 · 교환 · 밀도 분포를 바꾸나 확산 이득은 상태 의존 | 0–2 % K +15.6–33.8 % · ab −2 % +38.77 % | `Table 2` · `Table S39` | 약 — 한 치환 배열 · 열역학 검증 0 · 조성 간 코드 판 다름 |

---

## 7. 우리 DFT 와의 대조 ★

### 7a. 우리 원장에 이 논문과 겹치는 값

| 양 | 이 논문 | 우리 (canonical_registry) | 같은 양인가 |
|---|---|---|---|
| 강성 | K 0–2 % U 26.41–29.53 GPa (구속 일축 · 인장 구간 · 기준 셀 인장 선응력 1.19 GPa) | comp1 **E_VRH 22.06 GPa** (0 K relaxed-ion stress–strain full C_ij · QE USPP) · comp1 **B₀ 26.233 GPa** (BM3 EOS) · modelc E_VRH 27.66 · B₀ 21.71 | **아니다.** K 는 C₁₁ 꼴 '구속 일축 (P파) 계수' 에 가깝고 영률 · 체적 계수와 정의가 다르다 (등방 근사에서 구속 계수 M = B + 4G/3 > E · 일반 탄성론). 자릿수 (수십 GPa) 만 같다. `HZ-elastic-cross-composition` (CONDITIONAL) — 우리 comp1 ↔ modelc 비교에도 조건이 붙는다. |
| 부피 | 정적 V0 4344.859 Å³ / 16 f.u. = **271.55 Å³ f.u.⁻¹** [카드 산술] · a = (V0/4)^(1/3) = **10.279 Å** [카드 산술] | comp1 BM3 V0 **254.16 Å³ f.u.⁻¹** (`our_dft_baseline.md`) → a ≈ 10.055 Å [카드 산술] | 이 논문 셀이 ≈6.8 % (부피) · ≈2.2 % (격자) 크다 [카드 산술]. 인장 선응력 1.19 GPa 와 방향이 맞다 (≈B₀ × ΔV/V ≈ 1.8 GPa — 선형 근사 · 방법 · 조성 · 무질서가 달라 자릿수만) [카드 산술]. 실험 a 9.859 Å (Deiseroth 2008 · 296 K) 보다 +4.3 % [카드 산술]. |
| D · Ea · σ | Dtr 1000 K 한 온도 · NE σ 1000 K | 우리 = **MLIP-MD (UMA)** · 1저자 정책 = 절대값 인용 안 함 · Ea 계간 비교 금지 (`HZ-cross-system-Ea` BLOCKED) | **비교하지 않는다.** 이 논문엔 아레니우스도 Ea 도 없다 (1000 K 한 점). |

### 7b. 방법 대조표

| 항목 | 이 논문 | 우리 |
|---|---|---|
| 코드 · 범함수 | VASP PAW PBE · 520 eV · Γ 하나 · 208 원자 | QE USPP PBE · ecut 52/520 Ry · k 4×4×4 (탄성) |
| 셀 | 무질서 (4a/4d 부분 교환 · 배열 1) | comp1 = 질서 배열 (deiseroth2008 카드: I 형 정렬 · 교환 0 %) · modelc = Cl 과잉 |
| 기준 상태 | **응력 0 아님** (평균 1.19 GPa 인장) | EOS · 탄성 = 이완된 0 압력 기준 |
| 강성 정의 | 구간 기울기 (인장 0–2 · 2–4 % …) | 작은 변형 선형 C_ij → VRH |
| MD | AIMD 1000 K NVT · 20 ps · 상태당 궤적 1 | MLIP-MD 다온도 · MSD 2–50 ps (값은 인용 안 함) |
| 불확실도 | 궤적 내부 Li 묶음 부트스트랩 | 단일 궤적 (오차 막대 없음 — `our_dft_baseline.md`) |

### 7c. 진짜 차이인가 방법 인공물인가

- 이 논문의 '0–2 % → 2–4 % 강성 급감' 은 **선응력 받은 셀의 비선형 구간** 이다. 0 압력 기준 선형 C_ij 와 견주려면 V0 를 PBE 평형으로 이완한 기준이 필요한데, 논문은 그러지 않았다 (SI p3). → 우리 E_VRH · B₀ 를 '검증' 하거나 '반박' 하는 데 쓸 수 없다.
- 우리 쪽에서 이 논문이 **새로 요구하는 것**: 변형률 ↔ 수송 축은 우리 원장에 없다 (§H 정직 목록 후보). 해 본다면 ① 기준 셀 응력 0 확인 ② 같은 부피비 · 다른 방향 쌍 (ab+2 대 ac+2 꼴) ③ 상태당 독립 궤적 여럿 (속도 · 무질서 배열) 이 최소 요건이다.

---

## 8. DFT / 계산 방법 ★

### 8a. 정적 역학 — 재현 체크리스트

| 항목 | 값 | 위치 |
|---|---|---|
| 셀 | 2×2×1 관용 · 208 (U) / 210 (B) 원자 · V0 4344.859 Å³ (둘 다) | §2.2 · `Table S4` |
| k · ENCUT | Γ · 520 eV (예외 600 eV · `Table S6`) | Note S1 |
| 이완 | ISIF 2 · EDIFFG −0.03 eV/Å · NSW 200 | Note S3 |
| 변형 | a₃ ← (1+ε)a₃ · a₁ a₂ 고정 · 0–20 (25) % 2 % 간격 | `Table S5` |
| 응력 부호 · 투영 | −0.1 × kB · nᵀσn · 기준 1 회 뺌 | p2 · SI p3 |
| 강성 | 인접 상태 차분 K | `Table 2` · `Table S10`–`S27` |
| 접촉 | 고유 컷오프 (`Table S7`) · 공통 컷오프 별도 | Note S3 |
| 국소 부피 | Voronoi (Qhull `Qbb Qc Qz`) · affine 기준 · D²min 4.5 Å | Note S3 · refs 36–37 |

### 8b. AIMD — 재현 체크리스트

| 항목 | 값 | 위치 |
|---|---|---|
| 기준 | NPT 1000 K 0 GPa (Langevin–PR) → 격자 고정 | `Table S2` |
| 생산 | NVT Nosé–Hoover 1000 K · 20 ps · 2 fs · 10,000 프레임 | `Table S2` · p3 |
| 기준 부피 | U 4402.252 · B 4504.622 Å³ | `Table S3` |
| D 추정 | 3D MSD 2–8 ps · 자유 절편 OLS · 1/6 · 비-Li 표류 제거 | p4 · Note S4 |
| 구간 | Li 묶음 부트스트랩 1000 · 2.5/97.5 % · 다중비교 보정 없음 | p5 · `Table S30` |
| 사건 | 16 음이온 중심 cage · 체류 문턱 · M0 사상 · 식 (1) · (2) | p5 · `Table S31` |
| 창 | r_w = 2A/P · 261/263 부모 창 | `Fig. 2a` · `Table S50` |
| 코드 | 모듈 · 함수 이름 (`Table S53`) · 공개 저장소 없음 | Note S7 |

### 8c. 식

- 식 (1) `eq_01_drw_event.png`: D_RW,event = ν⟨ℓ²⟩/6 — 무상관 3D step 가정 확산 척도 (p5).
- 식 (2) `eq_02_cage_ratio_f.png`: f = Dtr/D_cage,RW — 순 수송 대 cage 무작위보행 척도의 비 (상관인자 성격 · p5).
- 본문 식: K 정의 · σnn 정의 · NE 식 σ_NE = n_Li e² Dtr/(k_B T) (p2 · p8 — 번호 없음 · 문단 크롭 `txt_p2_strain_protocol_K_definition.png` · `txt_p8_ne_conductivity.png`).

---

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| `Fig. 1` | U · B 셀 · [100]/[110]/[111] 재배향 · Bi/F 치환 전후 | 셀 크기 · 재배향 방식 설명 (변형률 축 설계 시 그림 참고) |
| `Fig. 2` | 창 내접원 정의 · Li 밀도 모티프 · Li73 cage 이동 두 프레임 · 되돌아옴 도식 | 'cage 교환 ≠ 순 변위' 설명 그림 (도식) |
| `Fig. 3` | (a,b) Δσ–ε 세 방향 0–20 % · (c) η Q50/Q95 · (d) Li–Cl 접촉 교체 | DFT C 축: 구속 일축 인장 응답 · 선응력 기준 경고 사례 |
| `Fig. 4` | (a) Dtr 14 상태 + 구간 · (b) MSD 2–8 ps 맞춤 | DFT A 축: 1000 K 단일 궤적 D 보고 방식 |
| `Fig. 5` | (a) 창 MSF · (b) 평균 반지름 · (c) 자기 bulk 대비 Dtr % | ⚠ (c) 눈금 어긋남 [판독] — 값은 `Table S40` |
| `Fig. 6` | P–S · Bi–S · Li–F RDF | 치환 국소 구조 (도핑 축 F) |
| `Fig. S1` | affine 대 이완 국소 부피 정의 도식 | 국소 부피 연산자 정의 |
| `Fig. S2` | 4 % 에서 Li–Cl 잃은/유지 Li 의 η · 잔차 중앙값 | 접촉 손실 ↔ 국소 비아핀 집중 |
| `Fig. S3` | 최대 뒤 첫 구간 접촉 잃음/얻음 (세 방향) | — |
| `Fig. S4` | η Q95 대 변형률 (세 방향) | — |
| `Fig. S5` | U bulk · ab+2 · ac+2 교환 · Pback · C1 · Dtr | §3d 표의 그림판 |
| `Fig. S6` | ±10 · ±20 % 교환 빈도 · Dtr · Pback · C1 | '교환 ≠ 수송' 근거 |
| `Fig. S7` | 큰 변형률 Dtr 전부 (압축 포함) | 압축 큰 변형 Dtr 감소 (§11) |
| `Fig. S8` | B 대 U 같은 상태 Dtr · 교환 변화 · 상대 응답 | 도핑 축 |
| `Fig. S9` | 사상 기준 M1 대 M0 민감도 | 분석 규약 민감도 보고 방식 |
| `Fig. S10` | B − U Li 밀도 점유 분율 | — |
| `Table 1` | U [100] 접촉 정체성 대 변형률 | §3b |
| `Table 2` | K 0–2 · 2–4 % 두 조성 세 방향 | §3a 핵심 |
| `Table 3` | Dtr 14 상태 + 구간 | §3c 핵심 |
| `Table 4` | U bulk · ab+2 · ac+2 교환 통계 | §3d |
| `Table 5` | +10 % a · b · ab Dtr | §3c |
| `Table S1`–`S3` | 코드 판 · AIMD 매개변수 · 기준 부피 · 부피비 | 재현 조건 |
| `Table S4` | 기준 응력 (인장 선응력) | §10 핵심 비판 근거 |
| `Table S5`–`S9` | 변형 규약 · 설정 예외 · 컷오프 · 4 % 비교 · 최대 뒤 구간 | §3b · §8a |
| `Table S10`–`S27` | 경로별 응력 · K · 접촉 · η 전 점 | §3a 전 점 |
| `Table S28`–`S29` | 공통 컷오프 조성 비교 | §3b |
| `Table S30`–`S34` | 재추출 정의 · 사상 기준 · 맞춤창 · 체류 민감도 | §4e |
| `Table S35`–`S46` | Dtr · 교환 · 조성 효과 · 변형률 효과 · I(s) · 표본 민감도 · RW 비 · 성분 · NE σ | §3c–§3e |
| `Table S47`–`S52` | 쌍 구조 · 밀도 문턱 · 창 · 연결성 | §5.6 |
| `Table S53` | 분석 모듈 · 자료 기록 목록 | 코드 미공개 확인 |
| `Table S54`–`S56` | VESTA 그림 출처 · `Fig. 3d` 접촉 · `Fig. 2c` cage (손 크롭) | — |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **온도 한 점 (1000 K)**. 아레니우스 0 · Ea 0 · 상온 외삽 0 (저자도 금지). 1000 K 에서의 ±2 % 효과가 상온에서도 같은 부호 · 크기라는 근거가 없다. 상온 펠릿 · 적층압 조건과 잇는 고리가 비어 있다.
2. **작은 셀 · Γ 점 하나**. 208 원자 · Γ only 로 정적 응력 (σ_VASP) 을 수십 MPa 정밀도로 읽는 데 k 수렴 시험이 없다 [미확인]. 접촉 컷오프가 0.005 Å 단위로 '고유' 값이 다르다 (`Table S7`).
3. **기준 셀 인장 선응력 ≈1.19 GPa (U) · ≈1.08 GPa (B)**. V0 가 PBE 평형이 아니다 (`Table S4`). '0–2 % 강성' 은 이미 인장된 격자의 구간 기울기이고, '최대 뒤 응력 손실' 의 변형률 (6–12 %) 도 이 원점 이동에 묶여 있다. 저자는 이를 밝혔지만 (SI p3) 본문 그림 · 표만 보면 놓치기 쉽다.
4. **인장만**. 정적 압축 0 — 적층압 (압축) 쪽 정적 강성 · 접촉 재배열은 이 논문에서 얻을 수 없다.
5. **무질서 배열 하나 · 상태당 궤적 하나 · B 는 치환 배열 하나**. 방향 차 (ab vs ac) 가 '방향' 효과인지 '이 배열에서 그 방향' 효과인지 못 가른다 (저자 인정 · p2). U 의 1.364 가 B 에서 1.081 [0.881, 1.317] 로 사라지는 것 자체가 배열 · 조성 의존 경고.
6. **구간이 궤적 내부 Li 묶음 부트스트랩**. 독립 속도 · 배열 반복을 담지 않고 다중비교 보정도 없다 (저자 축자 인정 · p5). 여섯 효과 가운데 하나 (ac+2 %) 만 해상 — 보정 없는 95 % 구간 여섯 개에서 하나쯤 해상되는 것은 우연과 구분이 어렵다 [카드 판단 · 형식 검정 아님]. 시간원점 블록 구간은 더 좁아 '더 많이 해상' 되므로 (SI p16) 표본 모형 선택이 결론을 바꾼다.
7. **'K' 와 'Young's modulus' 의 혼동 위험**. 저자는 분명히 구분했지만, 표 제목 *"Constrained directional interval stiffness"* 를 다른 문헌이 '탄성률' 로 2 차 인용할 위험이 크다.
8. **`Fig. 5c` 눈금 어긋남** [판독]. 0 기준선과 인쇄 눈금이 ≈4 %p 어긋나 점이 `Table S40` 보다 3–7 %p 높게 읽힌다. 표 값이 정본.
9. **변형률 도달 가능성**. ±2 % 이중축 = 부피 ±4 % (`Table S3`) — 우리 comp1 B₀ 로 환산하면 ≈1.0–1.1 GPa 정수압에 해당 [카드 산술 · 선형 근사]. ±10 · ±20 % 는 저자 말대로 운전 탄성 변형률을 '훨씬 넘는다'. 실제 셀 조건과의 거리는 §11.
10. **B 모델 조성 간 코드 판 차이**. U = VASP 5.4.4 · B bulk = 6.5.1 · B NPT 실행 파일 '식별 안 됨' (`Table S1`) — 조성 효과 (+8.24 % 등) 에 코드 판 차이가 섞일 여지 [미확인 · 크기 모름].
11. **데이터 '요청 시'** — 궤적 · 구조 · 코드 공개 없음 → 재분석 불가.
12. **원문 내부 이상 (SI)** — `Table S36` 의 c −10 % 는 점추정 4.183 인데 1 ps 시간원점 블록 구간이 [3.983, **4.174**] 로 **점추정을 품지 않는다** (printed · 블록 구간이 있는 다른 16 상태 — bulk 포함 — 는 모두 점추정을 품음 [카드 확인]). 저자는 재추출 구현이 전 원점 점추정과 다르다고만 적었다 (p5 · SI Note S4) — 오탈자인지 구현 차이인지 [미확인]. 이 상태 값은 Li 묶음 구간 [3.444, 4.720] 만 쓸 것.
13. **'U 해상 · B 미해상' 비대칭** — 같은 ac +2 % 가 U 에선 +37.27 % 해상 · B 에선 +19.43 % [−4.8, 48.7] 미해상 (`Table S40`). 저자도 이것이 두 응답이 다르다는 증거가 아니라고 밝혔다 (SI p16) · I(s) 0.870 [0.646, 1.186]. ⇒ '도핑이 변형률 민감도를 없앤다' 로 읽으면 안 된다.

---

## 11. DEM · 압밀 관점 (DEM 트랙에 주는 것)

> 이 절의 숫자는 전부 **문헌 DFT 값** (단결정 벌크 · 주기 셀 · 0 K 정적 또는 1000 K) 이다. **DEM 입력이 아니다.** 우리 DEM (18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa) · MPM (E 1.53 GPa · σ_y 0.30 GPa · ν 0.49) 은 펠릿 공극에 맞춘 값이라 같은 양이 아니다.

### 11-1. 적층압 → 변형률 크기 — 300 MPa 에서 몇 % 인가

| 가정 | 계산 | 결과 | 표지 |
|---|---|---|---|
| 구속 일축 (측면 고정 · 다이 압밀의 단결정 근사) · K 0–2 % 를 압축에도 씀 | 0.3 GPa / K | U [100] 1.12 % · [110] 1.02 % · [111] 1.14 % · B 0.85–0.97 % | [카드 산술] (K = `Table 2` · 인장 구간을 압축에 씀 = 가정) |
| 정수압 | 0.3 GPa / B₀ | 부피 −1.14 % (comp1 26.233) · −1.38 % (modelc 21.71) → 선형 ≈0.4–0.5 % | [카드 산술] (우리 B₀ · 다른 방법 · 다른 조성) |
| 이 논문 ±2 % 이중축 | 부피비 0.9604 / 1.0404 | 부피 ∓4 % ≈ B₀ × 0.04 ≈ 1.0–1.1 GPa 정수압 상당 | [카드 산술] |

- ⇒ **300 MPa 매크로 압력이 단결정 벌크에 주는 탄성 변형률은 ≈0.4–1.1 % 자릿수** — 이 논문의 ±2 % 상태보다 작고 (부피로 ≈3.5 배 작음), ±10 · ±20 % 와는 한 자릿수 차이다 [카드 산술].
- ⚠ 펠릿 안에서는 입자 접촉 목 (neck) 에 하중이 몰려 국소 응력이 매크로 300 MPa 보다 훨씬 클 수 있다 — 그 국소 변형률 분포는 이 논문에 없다 (DEM/MPM 이 줄 수 있는 쪽). 즉 '±2 % 는 접촉 근처에서만 도달 가능할 수 있다' 는 **가설**이고 이 논문은 검증하지 않는다.

### 11-2. 방향별 강성 — DEM 에 넘어갈 수 있는 것과 없는 것

- 단결정 구속 일축 구간 강성 26–35 GPa (0–2 % · 인장) · 2–4 % 에서 7–18 GPa 로 급감 · 방향마다 다름 (`Table 2`). [카드 산술] 우리 DEM E_eff 1.35 GPa × 18 = **24.3 GPa** (연화 전 값) 과 같은 자릿수 — 단, K 는 영률이 아니고 (구속 · 선응력 · 구간) 단결정이므로 **'우리 연화 전 E 를 지지한다' 고 쓰면 안 된다**. 자릿수 대조만.
- 방향 이방성 (0–2 % 에서 U 26.41–29.53 = ±6 % · B 31.05–35.34 = ±7 % [카드 산술]) 은 다결정 무작위 배향 펠릿에선 평균된다 — DEM 구 입자 등방 접촉에 넣을 근거 없음. 게다가 배열 하나 결과라 '고유 이방성' 이 아니다 (저자 축자).
- 응력 최대 (U 1.30–1.58 GPa Δσ · 6–12 % 인장) 는 **항복 세기가 아니다** — 선응력 셀 · 인장 · 균열 없음 (저자). MPM σ_y 0.30 GPa 와 견주지 않는다.

### 11-3. 단결정 벌크 — 입자 · 접촉 · 기공 없음 (안 넘어가는 것)

- 입자 0 · 접촉 0 · 기공 0 · 입계 0 · 소성 0 · 탈압 0 → 질문 a (기공 곡선) · b (되돌아옴) · c (항복 · 경도) · d (하중 몫) · i (복합 기공) 에 줄 것 없음.
- 우리 랩 기준 (순수 SE 기공률 10–13 % · LPSCl 진밀도 1.64 g/cm³ 고정) 과 나란히 놓을 숫자 없음. 참고로 이 논문 셀 밀도는 계산 가능하지만 (질량/V0) 진밀도 '판정' 에 쓰지 않는다 — 셀이 인장 선응력 상태라 부피가 크다 (§7a).

### 11-4. 넘어가는 것 — 수송 쪽 결과 전 대조 항목 (단계 7)

- **압축 쪽 소변형 (−2 %) 효과는 세 방향 모두 미해상** (U −17.62 · −8.68 · −12.16 % · 구간 모두 0 포함 · `Table S40`). 해상된 것은 인장 ac + 2 % 하나뿐. ⇒ 300 MPa 압밀 펠릿의 **벌크** σ 를 압력 무관 상수로 두는 우리 수송 계산 가정 (σ₀ = 벌크 값) 과 **모순되지 않는다** — Korjus 2025 (ref 22 · '치밀화 뒤 벌크 약한 압력 의존') · wang2024 (열간 압착 · 압력 불변 σ) 와 같은 방향. 단 1000 K · 궤적 하나 · 미해상 ≠ 효과 0 (저자: *"unresolved rather than established as absent"*).
- **큰 압축은 Dtr 을 크게 깎는다** (ab −10 % ×0.458 · ac −10 % ×0.386 · a −20 % ×0.444 [카드 산술 · `Table S36`]) — 국소 접촉 목에서 수 GPa 급 압축이 실제로 생긴다면 '접촉 목 = 수송 병목' 가설의 벌크 쪽 근거 후보. 이 논문은 그 응력이 생긴다고 말하지 않는다.

### 11-5. 한 줄 판정

**DEM 입력값 0 · 결과 전 대조 항목 1 (벌크 σ 의 압력 무관 가정이 1000 K AIMD 소변형에서 미해상으로 남는다)** · 변형률 크기 환산 (300 MPa ↔ ≈0.4–1.1 %) 은 이 카드의 산술이며 논문 주장 아님.

---

## 12. 고른 의도 대조

의도 = 1저자 요청 ("dft, dem 잘 분류해서 써줘" + 브리프의 DEM 질문) + 논문 자기 주장 (초록 · 결론). 가리킨 카드 없음 (S8 후보 표 행 아님 · 2 차 인용 대조 해당 없음).

| 의도 문장 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| (논문) 구속 일축 계산이 방향 · 구간 의존 강성을 낸다 | **채움** | `Table 2` K 0–2 % 26.41–35.34 · 2–4 % 6.83–18.46 GPa · 0 K 정적 · 인장 · 선응력 기준 |
| (논문) 응력 손실은 Li 이동 재배열과 함께 가고 P–S 는 유지 | **채움 (동반)** | `Table 1` · `Table S9` · P–S 64 유지 · 원인 분리 실험 없음 |
| (논문) ac + 2 % 만 해상된 확산 증가 | **채움** | `Table S40` +37.27 % [9.8, 68.2] · 1000 K · 궤적 내부 구간 |
| (논문) 같은 교환 수 · 다른 Dtr — 활동 ≠ 순 수송 | **채움** | `Table 4` 405 대 403 · Dtr 비 1.364 [1.078, 1.662] · Pback · C1 기술 통계 |
| (논문) Bi/F + 2Li 는 강성 ↑ · ab −2 % 에서 Dtr +38.8 % | **채움** | `Table 2` · `Table S39` +38.77 % [6.50, 79.20] · 한 치환 배열 |
| (1저자) DFT 와 DEM 을 나눠 정리 | **채움 (카드 구조)** | §0 · §11 |
| (브리프 DEM) 적층압 → 변형률 크기 | **일부** | 논문은 '적층압과 다르다' 고만 적음 (p5) · 크기 환산 없음 → §11-1 [카드 산술] |
| (브리프 DEM) 방향별 강성 | **일부** | 인장 K 만 (`Table 2`) · 압축 정적 0 |
| (브리프 DEM) ±2 % · ±10 % 가 300 MPa 압밀에서 도달 가능한가 | **없음 (논문)** | 논문에 압밀 압력 환산 없음 · §11-1 이 카드 산술로만 답함 · ±20 % 는 '운전 탄성 변형률을 훨씬 넘음' (p8) |
| (브리프 DEM) 입자 · 접촉 · 기공 | **없음** | 단결정 벌크 주기 셀 (설계상 배제 · p2) |

---

## 13. 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 | — | 기공률 연산자 없음 |
| 단계 1–3 | — | MPM · 속도장 · 2D 접촉 시험과 무관 |
| 단계 4 (순수 SE 항복 하나 맞추기) | 단결정 구속 강성 자릿수 (26–35 GPa) 만 — 맞추는 값으로 쓰지 않음 | 항복 세기 · 소성 · 공극 0 |
| 단계 5–6 (복합 가압 · 탈압) | — | AM · 하중 몫 · 되돌아옴 없음 |
| **단계 7 (수송 계산)** | **결과 전 대조 항목**: 벌크 Dtr 의 소변형 (±2 %) 압축 효과는 1000 K 단일 궤적에서 미해상 · 인장 ac + 2 % 만 +37 % (§11-4) · 큰 압축 (−10 · −20 %) 은 ×0.39–0.77 [카드 산술 · 2026-12-20 b −10 % 0.766 을 넣어 고침] | 상온 값 · 입계 · 접촉 저항 · 펠릿 σ |
| 후보 D0 (지금 DEM) | 연화 전 E (24.3 GPa [카드 산술]) 와 같은 자릿수의 단결정 K — 자릿수 대조만 | 접촉 법칙 · 연화 근거 아님 |
| 후보 A′-0 · A · A′ · B · C · C′ · M0 | 없음 | — |
| U0–U6 | 없음 | — |
| R1–R7 | R6 (SE 입자 형상 변형) 에 대해 '단결정 수준에서 PS₄ 골격은 25 % 인장까지 결합 유지 (U 세 경로 `Table S11` · `S14` · `S17`) · Li–Cl 이 먼저 재배열' 이라는 원자 그림만 | 형상 변형 · 파괴 법칙 없음 |
| 흐름 밖: 우리 MLIP-MD 수송 규약 | ① D 를 2–8 ps 자유 절편 OLS 로 내고 Li 묶음 부트스트랩 구간을 붙이는 보고 방식 ② 같은 부피비 · 다른 방향 쌍으로 '부피 효과' 와 '방향 효과' 를 가르는 설계 ③ 교환 빈도와 순 확산을 따로 보고 (교환 ≠ 수송) | 절대값 · Ea |

---

## 14. 적용 인사이트 ★

1. **변형률 ↔ 수송 계산을 할 때 기준 셀 응력부터 0 인지 확인하라** — 이 논문은 1.19 GPa 인장 선응력 위에서 '0 %' 를 정의했다 (`Table S4`). 우리 원장 (EOS · 탄성) 은 0 압력 기준이라 그대로는 섞이지 않는다.
2. **'같은 부피 · 다른 방향' 쌍 (ab+2 대 ac+2)** 이 부피 효과와 방향 효과를 가르는 가장 싼 설계다. 우리 MLIP-MD 로 하면 상태당 독립 궤적 여럿으로 저자가 못 한 반복을 할 수 있다 (MLIP 의 비용 이점).
3. **'교환 수 ↑ = 확산 ↑' 로 읽지 말 것** — +10 → +20 % 에서 교환 ×2.3 · Dtr 평탄 (§3d). 우리 cage/사건 기반 지표를 쓸 때 순 MSD 를 항상 같이 보고한다.
4. **압밀 펠릿 벌크 σ 를 압력 무관으로 두는 가정** 은 이 논문 (1000 K · 미해상) 과 Korjus 2025 · wang2024 실험이 같은 방향이다 — 수송 계산 (단계 7) 의 '결과 전 대조' 문장 후보.

---

## 15. 인용 가능 문장 (영문 초안)

- "In a 208-atom anion-disordered Li₆PS₅Cl cell (PBE, Γ-only), the constrained uniaxial *interval* stiffness for 0–2% tension was 26.4–29.5 GPa and dropped to 11.9–18.5 GPa for 2–4% (Gao et al., J. Energy Storage 187 (2027) 125563, Table 2); note that the reference cell carried a ≈1.19 GPa mean tensile stress (Table S4) and that these values are not Young's moduli."
- "At 1000 K, only +2% ac biaxial tension produced a resolved change in Li tracer diffusivity (+37%, trajectory-internal 95% interval 9.8–68.2%); the five other ±2% effects, including all three compressive states, were unresolved (Gao et al. 2027, Table S40)."
- "More frequent cage exchanges did not translate into faster net diffusion: from +10% to +20% uniaxial tension, exchange counts increased ≈2.3-fold while Dtr point estimates did not increase (Gao et al. 2027, §3.4)."

---

## 16. 주의 / 한계 (인용 규율)

- ⛔ K (`Table 2`) 를 '영률' · 'Young's modulus' · 'elastic modulus' 로 인용 금지 — 구속 일축 구간 기울기 · 선응력 기준.
- ⛔ 응력 최대 (1.3–1.6 GPa) 를 '인장 강도' · '항복 세기' 로 인용 금지.
- ⛔ Dtr · NE σ (1000 K) 를 상온 값으로 · 우리 MLIP-MD D/Ea 옆에 같은 양으로 놓지 않는다.
- ⛔ '방향 이방성' 을 LPSCl 고유 성질로 인용 금지 — 무질서 배열 하나 (저자 축자).
- ⛔ `Fig. 5c` 에서 값을 읽지 말 것 — `Table S40` 사용.
- ⛔ ±10 · ±20 % 결과를 적층압 · 압밀 조건 결과로 인용 금지 (저자 p8).
- ⚠ Bi/F + 2Li = 한 치환 배열 · 열역학 검증 0 · 코드 판 다름 — 도핑 효과 크기로 인용 금지 (방향 · 기전 탐침만).
- 남은 [미확인]: ① 무질서 교환 분율 (%) 숫자 ② Γ 점 · 520 eV 에서 정적 응력 수렴 ③ B NPT 실행 파일 (원문이 '식별 안 됨').

---

## 17. 기법 용어 미니사전

- **구속 일축 변형 (constrained uniaxial strain)**: 한 격자 벡터만 늘리고 나머지 둘 고정 — 측면 변형 금지라 체적이 바뀐다 (Poisson 수축 없음). 작은 변형에서 기울기는 C₁₁ 꼴 계수에 가깝다.
- **구간 강성 K**: 인접 두 이완 상태의 Δσ 차분 / Δε. 맞춤 탄성률 아님.
- **Dtr (atomic tracer diffusivity)**: 개별 Li MSD 기울기 / 6 (자기 확산 · 상호상관 없음).
- **Li 묶음 부트스트랩**: Li 이온 하나의 전 지연 기여를 한 덩어리로 재추출 — 같은 궤적 안의 표본 산포만 담는다.
- **지속 교환 (persistent exchange)**: 체류 문턱을 넘겨 다른 cage 에 머문 이동 사건.
- **Pback**: 다음 사건이 바로 전 cage 로 되돌아갈 확률 · **C1**: 인접 사건 방향 코사인 평균 (음수 = 반상관).
- **η**: 국소 Voronoi 부피의 '이완 / affine' − 1 — 균일 변형에서 벗어난 국소 수용량.

---

## 18. 참고문헌 — litdb 연결

| ref | 서지 (원문 그대로) | litdb |
|---|---|---|
| 2 | Janek & Zeier, Nat. Energy 1 (2016) 16141 | `janek2016_solid_future_battery_development` |
| 5 | Banerjee et al., Chem. Rev. 120 (2020) 6878 | `banerjee2020_interfaces_interphases_assb_review` |
| 12 | Deiseroth et al., Angew. Chem. Int. Ed. 47 (2008) 755 | `deiseroth2008_li6ps5x_argyrodite_high_li_mobility` |
| 13 | Kraft et al., J. Am. Chem. Soc. 139 (2017) 10909 | `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` |
| 14 | Morgan, Chem. Mater. 33 (2021) 2004 | `morgan2021_anion_disorder_superionic_mechanism_li6ps5x` |
| 15 | Y. Wang et al., Cell Rep. Phys. Sci. 5 (2024) 102314 | 없음 (§n 후보) |
| 16 | Sakuda, Hayashi, Tatsumisago, Sci. Rep. 3 (2013) 2261 | `sakuda2013_sulfide_mechanical_property` |
| 17 | Hayashi, Sakuda, Tatsumisago, Front. Energy Res. 4 (2016) 25 | `hayashi2016_sulfide_se_interface_formation_bulk_assb_li_na_review` (같은 저자 · 권 · 쪽 · 그 카드 DOI 10.3389/fenrg.2016.00025 · 2026-12-20 연결) |
| 18 | Doux et al., J. Mater. Chem. A 8 (2020) 5049 | `doux2020_pressure_effects_sulfide_se_jmca` |
| 21 | Xiao et al., Nat. Rev. Mater. 5 (2020) 105 | `xiao2020_interface_stability_ssb_review` |
| 22 | Korjus et al., Energy Storage Mater. 82 (2025) 104589 | `korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens` |
| 24 | Y. Chen et al., Adv. Energy Mater. 14 (2024) 2304443 | `chen2024_space_charge_layer_ncm_linbo3_lpscl` (같은 권 · 쪽 · 그 카드 DOI 10.1002/aenm.202304443) |
| 27 | Doux et al., Adv. Energy Mater. 10 (2020) 1903253 | `doux2020_stack_pressure_assb` |
| 30 | Feng et al., Energy Storage Mater. 30 (2020) 67 | `feng2020_li_deficient_argyrodite_cl_disorder` |
| 33 | Žguns & Yildiz, PRX Energy 1 (2022) 023003 | 없음 (§n 후보 — 변형률 ↔ 수송 선행) |
| 34 | Dong et al., Natl. Sci. Rev. 12 (2025) nwaf217 | 없음 |
| 35 | Jiang et al., ChemSusChem 18 (2025) e202401664 | 없음 (§n 후보 — Bi/F 이중 도핑 실험 원전) |
| 38 | Morgan, R. Soc. Open Sci. 4 (2017) 170824 | 없음 |

---

## 🗨️ Q&A 로그
<!-- "Q&A 작성해줘" 트리거 시 직전 질문/답 누적 · 2026-12-20 보강에서 처음 일곱 쌍을 원문 (본문 · SI) 에서만 답해 심음 -->

**Q. 이 논문의 K 26–35 GPa 를 LPSCl 영률로 우리 값 (comp1 E_VRH 22.06 GPa) 옆에 놓아도 되나?**
A. **안 된다.**  K 는 다른 두 격자 벡터를 고정한 **구속 일축 구간 기울기**이고 저자가 *"not a conventional Young's modulus"* 라고 못 박았다 (p2 · SI p3).  게다가 기준 셀이 평균 ≈1.19 GPa (U) 인장 선응력 상태 (`Table S4`) 이고 인장 구간만 있다.  자릿수 (수십 GPa) 만 같다 — §7a 표.

**Q. 적층압 같은 압축이 벌크 Li 확산을 바꾼다는 증거가 이 논문에 있나?**
A. **작은 압축은 없다 (미해상).**  −2 % 이중축 세 상태의 U 효과는 −17.62 · −8.68 · −12.16 % 로 점추정은 모두 음수지만 구간이 모두 0 을 포함한다 (`Table S40`).  큰 압축 (−10 · −20 %) 은 Dtr 점추정이 bulk 의 0.39–0.77 배로 떨어지고 [카드 산술] Pback 이 60–77 % 로 오르지만 (`Table S36`–`S37`), 효과 구간은 따로 내지 않았고 저자는 이 변형률을 '운전 조건이 아니라 큰 변형 민감도 시험' 으로 한정했다 (p8).  300 MPa 매크로 압력은 단결정에 ≈0.4–1.1 % 탄성 변형만 준다 [카드 산술 §11-1].

**Q. ab +2 % 와 ac +2 % 의 Dtr 차이 (1.364 배) 는 LPSCl 의 고유 방향 이방성인가?**
A. **아니다.**  무질서 배열 **하나**의 결과이고 저자도 *"configuration-specific and establish neither disorder-averaged intrinsic anisotropy nor isotropy"* 라고 적었다 (p2).  같은 비교가 Bi/F + 2Li 셀에서는 1.081 [0.881, 1.317] 로 해상되지 않는다 (SI p16).  게다가 구간은 궤적 하나 안의 Li 묶음 부트스트랩이고 독립 속도 · 배열 반복이 아니다 (p5).

**Q. 같은 교환 수 (405 대 403) 인데 Dtr 이 다른 이유를 저자는 무엇으로 보나?**
A. **사건 순서 통계.**  ac +2 % 가 직접 되돌아옴이 적고 (Pback 41.85 → 38.22 %) 인접 사건 반상관이 약하다 (C1 −0.5779 → −0.4894 · `Table 4`).  평균 step (≈7.366 Å) · 창 평균 반지름 (1.17260 대 1.17376 Å) · 창 MSF 는 거의 같다.  단 Pback · C1 은 '기술 통계' 이고 Dtr 과 같은 결합 불확실도 검정을 거치지 않았다 (SI p16) — 그리고 Bi/F ab −2 % 처럼 Pback 이 **오르는데** Dtr 이 오르는 경우도 있어 *"a lower Pback does not provide a universal transport ranking"* (p8).

**Q. Bi/F + 2Li 도핑이 확산을 높인다고 인용해도 되나?**
A. **안 된다.**  bulk 이득 +8.24 % [−13.60, 30.42] 는 미해상이고, 해상된 것은 ab −2 % 의 +38.77 % [6.50, 79.20] 하나다 (`Table S39`).  교환 빈도는 일곱 상태 모두 +16.8 – +65.2 % 오르지만 순 확산과 같이 가지 않는다.  모델은 치환 배열 하나 · Bi³⁺ 형식 원자가 가정 · 상안정성 · 결함 형성 에너지 · 합성 가능성 검증 없음 (p3) · 조성 간 VASP 판이 다르다 (`Table S1`).  저자 표현 그대로 '기전 탐침' 이다 (p10).

**Q. 시간원점 블록 구간을 쓰면 결론이 달라지나?**
A. **달라진다.**  블록 (0.5 · 1 · 2 ps) 구간은 Li 묶음 구간보다 훨씬 좁아, 조성 효과가 ab +2 % · ac −2 % · bc −2 % 에서 양수로, ac +2 % 에서 음수로 해상되고 I(s) 는 ab −2 % (>1) · ac +2 % (<1) 가 해상된다 (`Table S42`–`S43`).  저자는 블록 길이가 최대 지연 8 ps 보다 짧아 장시간 의존을 덜 담는다고 보고 Li 묶음을 주 구간으로 둔다 (SI p12 · p16).  즉 '해상 개수' 는 표본 모형 선택에 달려 있다 — §10 ⑥.

**Q. 이 논문의 1000 K NE 전도도 2.588 S/cm 를 상온 σ (10⁻³ S/cm 자릿수) 와 이어서 Ea 를 낼 수 있나?**
A. **없다.**  온도가 1000 K 한 점뿐이라 아레니우스가 없고, NE 변환은 이온 사이 상호상관을 빼며 *"supplies neither an independent collective-transport test nor a room-temperature extrapolation"* (p8 · SI Note S5).  우리 쪽 원칙으로도 문헌 Ea 와 계간 비교는 막혀 있다 (`HZ-cross-system-Ea` BLOCKED · §7a).

