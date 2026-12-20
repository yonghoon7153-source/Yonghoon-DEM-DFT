<!-- digest 초판 2026-12-18 (litdb-curator · N-182 · 정독 221 · 듀엣 세션 B7).
     ① PDF = 정식본 본문 12 pp `litdb/inbox/B7. Cox 2026 pressure argyrodite structure ionic conductivity npj Energy Mater.pdf` (sha256 bbc78779650dca9df01382b3c637fb4bbfe722e88929ada63e5df33738bf8068)
        + SI 3 pp `litdb/inbox/B7. Sup) Cox 2026 pressure argyrodite structure ionic conductivity npj Energy Mater.pdf` (sha256 637aed87d3f05ec0a8b2ba4b101262488053c6e2b7d96cf4985b6cc2deebc5f3).
        PDF 쪽 = 인쇄 쪽 (p1–p12 · 1:1 확인 · SI p1–p3 도 1:1).
        대조용 Research Square 프리프린트 (2026-01-14 게시 · DOI 10.21203/rs.3.rs-8404265/v1 · 23 pp) 는 1저자 업로드 사본으로 읽고 저장소에는 넣지 않음 — 차이는 §19.
     ② 크롭 30 장 = 그림 11 (본문 Fig. 1–8 · SI Fig. S1–S3) + 식 2 + 근거 문단 17. 캡션 교정 2 (Fig. 7 · Fig. S1 자동 캡션이 중간에서 잘림 → 전체 캡션).
        근거 문단 17 장은 첫 판에서 세로 단 오른쪽 끝 · 위아래 이웃 줄 조각이 걸려 전부 다시 자름 (단 경계 34–297 / 301–564 pt · 위 −0.5 · 아래 +0.8 pt) ·
        그다음 끝 문장이 다음 줄로 이어지는 셋 (p2 격자 · p5 VB 갈라짐 · p8 PBC) 을 한 줄 더 내려 다시 자름.
        전부 열어 봄: 그림 11 장 개별 (Fig. 2 · 3 · 5 · 6 · 7 · 8 은 마무리 전 두 번째로 다시 열어 [판독] 값 재확인) · 식 2 · 문단 17 (접촉 시트 3 장 + 다시 자른 3 장 개별).
     ③ 텍스트층 함정: 띄어쓰기가 사라진 덩어리가 있음 ('AIMDsimulationswereperformedinthecanonical(NVT)ensemble' · 'Atambientpressure') — 검색 · 크롭 시작 구절로 쓰지 말 것.
        식 (1) · (2) 는 텍스트층에서 기호가 깨짐 ('r2 i ðtÞ ¼ 6DLit ð1Þ') → 식은 크롭 이미지로만 읽음.
     ④ SI 누락 확인: 본문이 부르는 SI 항목 = Fig. S1 (p5) · Fig. S2 (p8 Fig. 7 캡션) · Fig. S3 (p7) — 셋 다 SI 에 있음 → 빠진 SI 없음.
     ⑤ 1저자 요청 (12-18): "dft, dem 잘 분류해서 써줭" · "6,7 정식본이니까 차이 보고 이걸로 해" → 계산 내용은 §3–§10 (DFT 트랙) · DEM 쪽은 §11 'DEM · 압밀 관점' 한 절에 모음 · 정식본 ↔ 프리프린트 차이는 §19. -->

# Influence of pressure on structure, stability and ionic conductivity of lithium argyrodite solid electrolytes — Cox et al. (*npj Energy Materials* (2026) 1:7)

> slug `cox2026_pressure_argyrodite_li6ps5x_halide_mixing_site_disorder_aimd_hse` · DOI `10.1038/s44456-026-00009-1` · type `DFT+AIMD+HSE06+phonon (VASP PAW PBEsol · 정수압 0 · 1 · 2 · 3 · 4 · 10 GPa 전 이완 · 52 원자 단위세포 AIMD 600–1050 K · Li₆PS₅X X = Cl · Br · 섞임 셋 · S/X 자리 교환 0 % · 75 % · 실험 0)` · PDF 본문 12 pp (그림 8 · 표 0 · 식 2) + SI 3 pp (그림 S1–S3) · digested `2026-12-18` · status ✅ · 태그 **[외부 · SE · argyrodite · 정수압 ↔ 구조 · 띠틈 · 수송 · DFT 트랙 주 · DEM 쪽은 §11 한 절]**

> elements: Li, P, S, Cl, Br
> methods: DFT, AIMD, MD, DOS, phonon
> 🔗 **관련**: `deng2016_elastic_superionic_electrolytes_dft` (ref 22 · 이 논문이 인용한 체적 계수 28.7 / 29.0 GPa 의 원전 — 이 논문이 직접 계산한 값 아님) · `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` (ref 34 · 격자 무름 ↔ 전도 · 'Br 이 더 무르다' 해석의 근거) · `morgan2021_anion_disorder_superionic_mechanism_li6ps5x` (ref 28 · 0 GPa RDF 비교 대상 · 무질서 → superionic) · `deklerk2016_diffusion_site_disorder_argyrodite` (ref 29 · 자리 무질서 ↔ 확산) · `feng2020_li_deficient_argyrodite_cl_disorder` (ref 30) · `famprikis2019_fundamentals_inorganic_sse` (ref 6) · `janek2016_solid_future_battery_development` (ref 7) · `dutra2025_atomistic_modelling_ml_se_review` (ref 9 · 같은 그룹) · `xiao2020_interface_stability_ssb_review` (ref 10) · `kamaya2011_lgps_lithium_superionic_conductor` (ref 12) · `kato2016_high_power_assb_lsipscl_superionic` (ref 13) · `sendek2017_ml_screening_12k_conductors` (ref 48 · Li–Li 거리 ↔ 수송) · `schwietert2021_intrinsic_vs_decomposition_window_sse` (ref 52 · 띠틈 ↔ 안정창) · `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` (인용 안 됨 · 같은 날 카드 · 같은 질문의 '변형률' 판 — 1000 K AIMD 소변형 압축 미해상) · `faka2026_particle_size_consolidation_strain_lpscl` (인용 안 됨 · 같은 Faka 그룹의 압밀 · 변형률 실험 — 이 논문 ref 43 · 44 는 카드 없음) · `jun2022_argyrodite_ion_cage_size_descriptor` (인용 안 됨 · cage 크기 기술자) · (2026-12-21 전수조사) `ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning` (평면파 PBE 격자 · 수송 · §J-126) · `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` (온도별 격자 · §J-121).

> **저자**: **Jemma L. Cox** (1) · Jack M. Hemingway (1) · James A. Quirk (1) · Erli Lu (2) · **James A. Dawson\*** (1) — 1 Newcastle University (Chemistry – School of Natural and Environmental Sciences) · 2 University of Birmingham (School of Chemistry). 교신 J. A. Dawson. 기여: Cox · Hemingway · Quirk 가 계산 전부 · Lu · Dawson 지도 · Dawson 이 연구 설계.
>
> **서지 (본문 p1 표지 대조 — 브리프 서지와 차이 없음)**: *npj Energy Materials* **(2026) 1:7** · Article · 접수 2025-12-19 · 수리 2026-05-04 · CC-BY 4.0. 기금 EPSRC (EP/S023836/1 ReNU CDT · EP/X035859/1 ARCHER2) · Leverhulme (RPG-2022-231) · Faraday Institution (FIRG026) · UKRI (EP/Z000254/1). 데이터 **'요청 시 제공'** (공개 저장소 없음 · 프리프린트에서는 '논문 · SI 안에 다 있음' 이었다 — §19). 참고문헌 68.
>
> **구성**: 서론 → 결과 (구조 · 안정성 [Fig. 2–3] → 전자구조 [Fig. 4–5 · S1] → Li 수송 [Fig. 6–7 · S2] → 격자 동역학 [Fig. 8 · S3]) → 논의 (요점 1–5) → 방법 (DFT · AIMD · 포논) / SI = Fig. S1 (0 % DOS) · Fig. S2 (섞임 조성 Ea) · Fig. S3 (포논 분산).
>
> **본 digest 에서 실제로 본 그림**: 11 장 전부 (`Fig. 1`–`Fig. 8` · `Fig. S1`–`Fig. S3`) + 식 2 + 근거 문단 17 + 프리프린트 그림 8 장 (대조용 · 저장소 밖).

---

## 0. 이 digest 를 읽는 법 — DFT 트랙 / DEM 트랙 나눔 (먼저)

| 부분 | 어느 트랙 | 절 |
|---|---|---|
| 정수압 0–10 GPa 전 이완 (격자 a · 생성 에너지) | **DFT** (구조 · 열역학 축) | §3a · §5.1 · §8a |
| 0 K Li–Li 거리 · 600 K AIMD RDF | **DFT** (국소 구조) | §3b · §5.2 |
| HSE06 DOS · 띠틈 | **DFT** (전자구조 · 안정창 축 B) | §3c · §5.3 |
| 52 원자 AIMD Arrhenius · σ(600 K) · Ea | **DFT** (이온전도 축 A) | §3d · §5.4 · §8b |
| 포논 g(ω) · PBC (0 · 10 GPa · 질서 Cl · Br) | **DFT** (격자 동역학 축 C) | §3e · §5.5 · §8c |
| 적층압 20–100 MPa · 우리 300 MPa 압밀 · 입자 · 접촉 · 기공과의 관계 | **DEM** (A 압밀 축 · 결과 전 대조 항목) | **§11 'DEM · 압밀 관점'** 한 곳 |

- 이 논문은 **입자 · 접촉 · 기공 · 입계 · 소성이 하나도 없는 주기 단위세포 계산**이다. '압력' 은 셀에 거는 **정수압 (등방 응력) 0–10 GPa** 이고, 펠릿 다이 압밀의 매크로 압력과 같은 양이 아니다 (저자도 *"far beyond the scope of typical device operation"* · p9).
- 값 표지: [인쇄] = 원문에 찍힌 수 · [판독] = 그림 읽음 (픽셀 눈금 맞춤 · 두 번 확인) · [카드 산술] = 원문 값으로 카드가 계산 · [미확인].

---

## 1. 한 줄 요약

Li₆PS₅X (X = Cl · Br · Cl₀.₂₅Br₀.₇₅ · Cl₀.₅Br₀.₅ · Cl₀.₇₅Br₀.₂₅) 를 S²⁻/X⁻ 자리 교환 0 % (질서) · 75 % (무질서) 로 만들고 VASP PBEsol 로 0 · 1 · 2 · 3 · 4 · 10 GPa 에서 전 이완했다 — **격자는 조성 · 무질서와 무관하게 10 GPa 에서 ≈7.5 % (부피 ≈21 %) 줄고 상전이는 없으며 ([인쇄] a · [카드 산술] 부피) · 생성 에너지는 압력에 0.505–0.568 eV/GPa 로 올라 5 GPa 아래에서만 음수 ([인쇄]) · HSE06 띠틈은 질서 3.19–3.27 eV / 무질서 2.85–2.87 eV (0 GPa · [인쇄]) 에서 압력에 0.2–0.4 eV 자릿수로 움직이고 · 52 원자 AIMD 의 600 K σ 는 75 % 무질서에서 0 GPa 0.70–1.05 S/cm [판독] → 10 GPa 0.12–0.24 S/cm [판독] 로 떨어지며 Ea 는 0.14–0.16 → 0.22–0.26 eV (Cl₀.₇₅Br₀.₂₅ 는 0.42 eV · [인쇄])** · 포논은 압력에 단단해지고 Li 의 PBC 가 가장 크게 오른다 (≈+2.4 THz [판독]). 질서 (0 %) 셀은 600 K 에서 Li 이동이 모자라 σ 를 못 냈다 (저자).

---

## 2. 메타 / 동기 / 질문

- **동기 (p2 · `txt_p2_stack_pressure_20_100mpa.png`)**: 고체전지는 고체–고체 접촉 유지에 **적층압 ~20–100 MPa** 가 보통 필요하다 (ref 41 Adjah 2025 인용). 그런데 압력이 SE 자체의 구조 · 전자구조 · 수송에 주는 영향은 원자 수준에서 거의 안 다뤄졌다 — 저자 표현 *"the role of pressure in these materials has been so far underexplored, particularly using atomistic modelling"* (p8 논의 · 초록에도 *"remains underexplored"*).
- **질문**: ① 압력이 격자 · 생성 에너지 (열역학 안정성) 를 어떻게 바꾸나 ② Li–Li · Li–X 국소 구조 ③ 띠틈 (안정창의 상한 대리값) ④ σ · Ea ⑤ 격자 동역학 (PBC) — 그리고 이것들이 **할라이드 섞기 · 자리 무질서**와 어떻게 얽히나.
- **설계 근거 (p9 · `txt_p9_pressures_far_beyond_device.png`)**: 0–10 GPa 는 운전 압력보다 훨씬 크지만 '내재 · 한계 거동' 을 보려는 것이라고 밝힘 · Faka 2024 (ref 43) 이 Li₆PS₅Br 을 10 GPa 까지 실험으로 눌렀다는 점을 근거로 듦.
- **결론의 실용 문장 (p8)**: Cl 은 상압에서 장벽이 낮지만 높은 압력에서 σ 를 더 잃고, Br 쪽 (특히 75 % 무질서) 은 더 버틴다 — '압력 · 할라이드 · 무질서는 서로 묶인 설계 변수'.

---

## 3. 핵심 수치 총정리 ★

### 3a. 격자 · 생성 에너지 (p2–p3 · `Fig. 2` · `txt_p2_lattice_params_bulk_moduli.png` · `txt_p3_formation_energy_slopes.png`)

| 조성 | 0 % a (0 → 10 GPa) Å [인쇄] | 75 % a (0 → 10 GPa) Å [인쇄] | 부피 변화 0 → 10 GPa [카드 산술] |
|---|---|---|---|
| Li₆PS₅Cl | 9.87 → 9.12 | 9.80 → 9.06 | 0 % −21.1 % · 75 % −21.0 % |
| Li₆PS₅Br | 9.96 → 9.21 | 9.89 → 9.13 | 0 % −20.9 % · 75 % −21.3 % |
| Li₆PS₅Cl₀.₅Br₀.₅ | 9.90 → 9.19 | 9.84 → 9.10 | 0 % −20.0 % · 75 % −20.9 % |

- 다른 두 섞임 조성 (Cl₀.₂₅Br₀.₇₅ · Cl₀.₇₅Br₀.₂₅) 은 본문에 숫자가 없고 `Fig. 2a` 에만 있다 — 0 % 0 GPa ≈9.90 · ≈9.88 Å [판독] · 10 GPa 둘 다 ≈9.19 Å [판독].
- 75 % 무질서는 같은 조성에서 a 가 0.06–0.07 Å 작다 [인쇄 차] — 저자: Li 전하 분포가 고르게 되어 정전 수축 (ref 44 Faka 2023 인용 · p2).
- 체적 계수 **28.7 (Cl) · 29.0 (Br) GPa** 는 **Deng 2016 (ref 22) 인용값** — 이 논문이 맞춘 값이 아니다. [카드 산술] 할선 체적 계수: 질서 Cl 0 → 1 GPa 에서 a 9.87 → ≈9.77 Å [판독] → ΔV/V ≈−3.0 % → B ≈33 GPa (a 판독 ±0.01 Å 이 B 를 ±10 % 흔듦) · 0 → 10 GPa 할선 = 10 / 0.211 ≈47 GPa (압력 경화 포함).
- 질서 셀 부피 [카드 산술]: Cl 962 Å³ (4 f.u. · 240.4 Å³/f.u.) · Br 988 Å³ (247.0 Å³/f.u.).
- **생성 에너지** (이성분 전구체 LiX · Li₂S · P₂S₅ 기준 · 단위 eV · 기준 (셀당 / f.u. 당) 과 E 인지 H = E + PV 인지 원문에 없음 [미확인]) — 평균 기울기 [인쇄]: 질서 **Br 0.520 · Cl 0.505 eV/GPa** · 75 % **Br 0.568 · Cl 0.545 eV/GPa**. *"All compositions exhibit negative formation energies below 5 GPa"* [인쇄].
- `Fig. 2b` [판독]: 질서 0 GPa Cl ≈−2.25 · Cl₀.₇₅Br₀.₂₅ ≈−2.6 · Cl₀.₅Br₀.₅ ≈−2.95 · Cl₀.₂₅Br₀.₇₅ ≈−3.45 · Br ≈−3.5 → 10 GPa Cl ≈2.8 · Cl₀.₇₅Br₀.₂₅ ≈2.2 · Cl₀.₅Br₀.₅ ≈1.95 · Cl₀.₂₅Br₀.₇₅ ≈1.9 · Br ≈1.7 eV. 75 % 0 GPa Cl ≈−2.1 · Cl₀.₇₅ ≈−2.3 · Cl₀.₅ ≈−2.45 · Cl₀.₂₅ ≈−2.7 · Br ≈−2.85 → 10 GPa Cl ≈3.35 · Cl₀.₇₅ ≈3.15 · Br ≈2.85 · Cl₀.₅ ≈2.55 · Cl₀.₂₅ ≈2.25 eV. [카드 산술] 인쇄 기울기 = (E₁₀ − E₀)/10 와 판독값이 맞음 (Cl (2.8 + 2.25)/10 = 0.505 · Br (1.7 + 3.5)/10 = 0.52). 곡선은 아래로 볼록 (기울기가 압력에 커짐) → '평균 기울기' 는 0–10 GPa 할선이다.

### 3b. 국소 구조 (p3–p5 · `Fig. 3` · `txt_p3_li_li_0k_intercage.png` · `txt_p5_li_x_contraction.png`)

- **0 K Li–Li (질서 Cl · Br · `Fig. 3a`)**: 압력에 **< 2.8 Å 짧은 쌍** (같은 cage 안 48h–24g–48h · 48h–48h) 과 **> 3.7 Å 긴 쌍** (이웃 cage 사이 48h–48h) 이 함께 생긴다 [인쇄]. [판독] Cl 0 GPa 막대 2.84–2.95 · 3.44–3.71 Å → 10 GPa 2.41–2.65 · 3.75–3.99 Å (그림 x 축이 4.0 Å 에서 끝남). 저자 논리: cage 사이 도약이 장거리 확산의 율속 (ref 20) → cage 사이 거리가 늘면 확산이 막힐 것. 75 % 는 분포가 넓어 같은 결론을 못 냈다 (저자 · p5).
- **600 K AIMD RDF (`Fig. 3b` · 0 % · 75 % × Cl · Br × 0 · 3 · 10 GPa)**: Li–Li 는 0 과 3 GPa 가 *"reasonably commensurate"* · 10 GPa 에서 첫 봉우리가 뚜렷이 짧아지고 Br 이 Cl 보다 더 줄어든다 [인쇄 서술] · [판독] Li–Li 첫 봉우리 ≈3.4 → ≈3.15 Å (Cl 0 %). 10 GPa 에서 > 5 Å Li–Li 비율이 커진다 (0 K 와 같은 꼴 · 그림에서는 6 Å 근처 g(r) 이 10 GPa 에서 높음 [판독]).
- **Li–X 첫 봉우리 [인쇄]**: Li–Br 2.67 → 2.43 Å (Δ −0.24) · Li–Cl 2.49 → 2.34 Å (Δ −0.15) (0 → 10 GPa). Li–S 첫 봉우리 ≈2.4 Å 은 거의 안 움직임 [판독]. Li–X 봉우리 높이는 압력에 커짐 [판독].

### 3c. 전자구조 · 띠틈 (HSE06 · p5 · `Fig. 4` · `Fig. 5` · `Fig. S1` · `txt_p5_bandgap_ordered_disordered.png` · `txt_p5_bandgap_disordered_drop_rise.png`)

| 조성 | 질서 0 % 띠틈 0 / 1 / 2 / 3 / 4 / 10 GPa (eV) [판독] | 75 % 띠틈 0 / 1 / 2 / 3 / 4 / 10 GPa (eV) [판독] |
|---|---|---|
| Li₆PS₅Cl | 3.25 / 3.23 / 3.15 / 3.11 / 3.07 / 2.95 | 2.86 / 2.86 / 2.86 / 2.87 / 2.93 / 2.68 |
| Li₆PS₅Br | 3.27 / 3.18 / 3.14 / 3.07 / 3.05 / 2.98 | 2.86 / 2.85 / 2.89 / 2.87 / 2.42 / 2.67 |
| Li₆PS₅Cl₀.₂₅Br₀.₇₅ | 3.19 / 3.16 / 3.12 / 3.09 / 3.06 / 2.82 | 2.86 / 2.89 / 2.39 / ≈2.45 / 2.40 / 2.97 |
| Li₆PS₅Cl₀.₅Br₀.₅ | 3.22 / 3.11 / 3.08 / 3.05 / 3.00 / 2.91 | 2.87 / 2.46 / 2.44 / 2.45 / ≈2.45 / 3.12 |
| Li₆PS₅Cl₀.₇₅Br₀.₂₅ | 3.24 / 3.21 / 3.13 / 3.09 / 3.08 / 3.03 | 2.85 / 2.86 / 2.50 / 2.44 / 2.45 / 2.63 |

- [인쇄] 0 GPa 질서 **3.19 (Cl₀.₂₅Br₀.₇₅) – 3.27 (Br) eV** · 75 % **2.85–2.87 eV** · 질서는 압력에 '~0.2–0.5 eV' 감소 (저자) — [카드 산술] 판독으로는 0 → 10 GPa **0.21–0.37 eV** (Cl₀.₇₅Br₀.₂₅ 0.21 · Br 0.29 · Cl 0.30 · Cl₀.₅Br₀.₅ 0.31 · Cl₀.₂₅Br₀.₇₅ 0.37).
- 75 % Br 포함 계: **~0.4 eV 뚝 떨어짐** (저자: '4 GPa 에서' · '압력은 Br 함량마다 다르다') — [판독] Cl₀.₅Br₀.₅ 1 GPa · Cl₀.₂₅Br₀.₇₅ · Cl₀.₇₅Br₀.₂₅ 2 GPa · Br 4 GPa. 10 GPa 에서 다시 **0.2–0.7 eV 오름** [인쇄] ([카드 산술] 4 → 10 GPa +0.18 · +0.25 · +0.57 · +0.67). 75 % Cl 은 4 GPa 까지 평탄하다가 10 GPa 2.68 (≈−0.2 eV · 원문 문장은 '감소' 낱말이 빠짐 — §10).
- DOS: VBM = S 3p · CBM = P 3s · 3p · 압력에 띠가 넓어짐 (궤도 겹침 ↑) [인쇄]. 75 % 는 압력에 VB 가 갈라져 **10 GPa 에서 VBM 에 고립된 띠** (`Fig. 4` · Br 은 4 GPa 행에서도 VBM 쪽 떨어진 봉우리 [판독]). 질서 0 % (`Fig. S1`) 는 10 GPa 에도 VB 가 한 덩어리로 이어지고 고립 띠가 없다 [판독] → 저자: '무질서가 만든 과정'.

### 3d. Li 수송 (AIMD · p5–p8 · `Fig. 6` · `Fig. 7` · `Fig. S2` · `txt_p5_sigma_ea_0gpa.png` · `txt_p6_monotonic_ea_10gpa.png` · `txt_p1_abstract_sigma_ea_range.png`)

**75 % 무질서 Ea (eV · `Fig. 6` 범례 [인쇄] · 0 / 1 / 2 / 3 / 4 / 10 GPa)**

| 조성 | Ea |
|---|---|
| Li₆PS₅Cl | 0.14±0.01 / 0.14±0.01 / 0.15±0.02 / 0.19±0.02 / 0.18±0.02 / 0.24±0.03 |
| Li₆PS₅Br | 0.15±0.01 / 0.16±0.02 / 0.16±0.02 / 0.17±0.01 / 0.16±0.01 / 0.22±0.02 |
| Li₆PS₅Cl₀.₂₅Br₀.₇₅ | 0.16±0.01 / 0.16±0.01 / 0.16±0.01 / 0.17±0.01 / 0.18±0.02 / 0.23±0.02 |
| Li₆PS₅Cl₀.₅Br₀.₅ | 0.16±0.01 / 0.16±0.01 / 0.16±0.02 / 0.20±0.02 / 0.22±0.02 / 0.26±0.02 |
| Li₆PS₅Cl₀.₇₅Br₀.₂₅ | 0.14±0.01 / 0.14±0.02 / 0.15±0.01 / 0.16±0.01 / 0.17±0.01 / **0.42±0.05** (온도 점 셋 — 600 K 점 없음 [판독]) |

**75 % 무질서 σ(600 K) (S/cm · `Fig. 7a` [판독] · 0 / 1 / 2 / 3 / 4 / 10 GPa)** — `Fig. 6` 의 1000/T = 1.667 점 (log σ) 과 교차 확인 (Cl 0 GPa log ≈0.02 → 1.05 · Br 0 GPa log ≈−0.155 → 0.70).

| 조성 | σ(600 K) | 10 GPa / 0 GPa [카드 산술] |
|---|---|---|
| Li₆PS₅Cl | 1.05 / 0.74 / 0.645 / 0.42 / 0.45 / 0.20 | 0.19 |
| Li₆PS₅Br | 0.70 / 0.695 / 0.655 / 0.54 / 0.32 / 0.18 | 0.26 |
| Li₆PS₅Cl₀.₅Br₀.₅ | 0.90 / 0.785 / 0.725 / 0.485 / 0.43 / 0.12 | 0.13 |
| Li₆PS₅Cl₀.₂₅Br₀.₇₅ | 0.795 / 0.745 / 0.54 / 0.595 / 0.41 / 0.235 | 0.30 |
| Li₆PS₅Cl₀.₇₅Br₀.₂₅ | 1.01 / 0.825 / 0.755 / 0.585 / 0.36 / — (10 GPa 점 없음) | — (4 GPa / 0 GPa 0.36) |

- **질서 0 %**: 600 K 에서 Li 확산 사건이 모자라 σ 를 못 냄 (`Fig. 7` 캡션) — 그런데 Ea 는 냈다 (높은 온도 점들로 맞춘 것으로 보임 [미확인]). `Fig. 7b` [판독] 0 % Cl ≈0.28 / 0.55 / 0.42 / 0.52 / 0.61 / 0.45 · Br ≈0.42 / 0.54 / 0.45 / 0.46 / 0.61 / 0.53 eV (오차 막대 ±0.02–0.11). `Fig. S2` [판독] 0 % Cl₀.₂₅Br₀.₇₅ ≈0.50 / 0.49 / 0.52 / 0.55 / 0.72 / 0.63 · Cl₀.₅Br₀.₅ ≈0.71 / 0.78 / 0.26 / 0.27 / 0.23 / 0.44 · Cl₀.₇₅Br₀.₂₅ ≈0.26 / 0.87 (막대 ≈0.54–1.20) / 0.54 / 0.69 / 0.48 / 0.65 eV · 75 % 는 `Fig. 6` 범례와 같은 값.
- 저자 문장 [인쇄]: 0 GPa *"all compositions exhibit high Li-ion conductivities (0.54–1.05 S cm⁻¹ at 600 K) and low activation energies in the range of 0.14–0.16 eV"* · Cl 이 Ea 가장 낮음 (0.14) · *"Upon compression, however, conductivity decreases monotonically across all systems, accompanied by a corresponding increase in Ea to 0.22–0.26 eV at 10 GPa"* · 초록 *"> 2 GPa … 0.15–0.42 eV … ~0.12–0.59 S cm⁻¹"*. → 숫자 · 그림 어긋남 셋은 §10 (0 GPa 하한 0.54 는 그림에서 0.70 · '단조' 아님 · 10 GPa Ea 범위가 0.42 를 뺌).

### 3e. 격자 동역학 (p7–p8 · `Fig. 8` · `Fig. S3` · `txt_p8_phonon_hardening_li_pbc.png`)

- 질서 Cl · Br 의 0 · 10 GPa 만 계산 · 허수 모드 없음 → *"dynamically stable"* (`Fig. S3` · 경로 Γ–X–S–Y–Γ–Z–U–R · 최고 주파수 0 GPa ≈17.5 → 10 GPa ≈19 THz [판독]).
- PBC (THz · `Fig. 8` 점선 [판독] · 0 → 10 GPa): Br 계 — Br 2.55 → 3.45 · S 6.6 → 7.7 · 전체 7.8 → 9.45 · **Li 9.0 → 11.4** · P 12.05 → 12.5 / Cl 계 — Cl 4.05 → 5.45 · S 6.6 → 7.7 · 전체 7.95 → 9.55 · **Li 8.9 → 11.3** · P 12.1 → 12.7. [카드 산술] 이동: Li +2.4 (둘 다) · 할라이드 +0.9 (Br) · +1.4 (Cl) · S +1.1 · 전체 +1.65 / +1.6 · P +0.45 / +0.6.
- 저자 해석: Li PBC 상승 (단단한 격자) = σ 감소와 같은 방향 (refs 60–62 Muy 등 · '낮은 PBC = 무른 격자 = 높은 σ').

---

## 4. 재료 & 방법 — 우리가 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 모델 (p2 · p9 · `Fig. 1` · `txt_p9_dft_pbesol_enumeration.png`)

- 단위세포 (입방 · F-43m 꼴 · 4 f.u. · 52 원자) · `Fig. 1a` 질서 셀 자리: Li 24g/48h · 할라이드 4a · P 4b · S 4d · S 16e · `Fig. 1b` 4d S²⁻ 둘레의 Li cage.
- Li 가 48h 를 부분 점유 → pymatgen 으로 배열을 늘어놓고 **정전 에너지 낮은 50 개를 DFT 전 이완 · 가장 낮은 하나**를 이후 모든 계산에 씀. 섞임 할라이드 · 자리 무질서 구조도 '비슷한 과정' (몇 개 골랐는지 숫자 없음 [미확인]).
- 자리 교환 75 % = 4 개 cage 가운데 3 개에서 S²⁻/X⁻ 교환 (단위세포 안 4a/4d 4 쌍 중 3 쌍 [카드 해석 — 52 원자 셀이라 0 · 25 · 50 · 75 · 100 % 만 가능]). 배열은 상태당 **하나**.

### 4b. DFT 설정 (p9)

- VASP PAW · **PBEsol** · 600 eV · **k 2×2×2** (정식본 · 프리프린트는 Γ 하나 — §19) · 에너지 10⁻⁵ eV · 힘 0.01 eV/Å · 원자 위치 · 셀 모양 · 부피 전 이완 · 정수압 **0 · 1 · 2 · 3 · 4 · 10 GPa** (5–9 GPa 비어 있음).
- **HSE06** DOS (sumo 후처리) — 어느 구조 (PBEsol 이완 구조로 보임) · k 메시는 원문에 없음 [미확인].

### 4c. AIMD (p9 · `txt_p9_aimd_52atom_finite_size.png` · 식 (1))

- NVT Nosé–Hoover · 400 eV · Γ 하나 · **단위세포 하나 (52 원자)** · 조합 > 240 ([카드 산술] 5 조성 × 2 무질서 × 6 압력 × 4 온도 = 240) · 200 ps (원문 *"a total duration of 200 ps at four temperatures"* — 온도당 200 ps 인지 네 온도 합인지 모호 [미확인]) · 600–1050 K 150 K 간격 (600 · 750 · 900 · 1050) · 2 fs.
- D_Li = MSD 기울기 / 6 (식 (1) ⟨r²(t)⟩ = 6Dt) → Nernst–Einstein σ (상관 무시 · Haven 비 1 가정 [카드 해석]). 맞춤 구간 · 평형 시간 · 반복 수 없음 [미확인]. Ea 오차 = 맞춤 오차로 보임 [미확인].
- 저자 단서 (축자): *"Although the use of this small cell may lead to an overestimation of absolute conductivities resulting from finite size effects, our focus is on trends rather than absolute values."*
- 셀은 각 압력의 0 K 이완 격자로 고정 (NVT) — 600–1050 K 열팽창은 빠짐 [카드 해석].

### 4d. 포논 (p9–p10 · 식 (2))

- 질서 Cl · Br · 0 · 10 GPa 만 · 힘 0.001 eV/Å · k 2×2×2 로 재이완 · phonopy 유한변위 · 2×2×2 초격자 (416 원자 [카드 산술]) Γ · NAC (Born 유효 전하 · 정적 유전 텐서 VASP) · g(ω) 10×10×10 메시 · PBC = ∫ω g(ω) dω / ∫g(ω) dω (식 (2)).

---

## 5. 결과 — 섹션별 상세 (그림 실독 포함)

### 5.1 구조 · 생성 에너지 (p2–p3 · `Fig. 2`)

- `Fig. 2a` (y 축 = **격자 상수 a (Å)** · 캡션은 *"Unit cell volume"* — §10): 0 % · 75 % 두 칸 · 다섯 조성 · 점 + 점선 맞춤. 10 GPa 질서 칸에서 Cl (9.12) 만 아래로 떨어지고 나머지 넷은 9.19–9.21 로 겹친다 [판독]. 상전이 · 불연속 없음 → 저자 요점 1 (*"structurally coherent under compression up to 10 GPa"*) · Faka 2024 실험 (Li₆PS₅Br 10 GPa 가역 · ref 43) 과 일치한다고 씀.
- `Fig. 2b` 생성 에너지: 두 칸 모두 Br 이 0 GPa 에서 가장 낮고 (Br ≈−3.5 · Cl ≈−2.25 [판독]) 압력에 볼록하게 오름. 0 % 칸에서 10 GPa 에는 **Cl 이 가장 높다** (≈2.8 · Br ≈1.7) — 저자 결론 'Cl 계가 압력 불안정화가 작다' 는 기울기 (0.505 대 0.520) 만의 말이고 절대값은 반대 (§10).
- 무질서 비용 [카드 산술 · 판독 차]: 0 GPa 에서 75 % − 0 % = Cl ≈+0.15 · Br ≈+0.65 eV (같은 기준 단위) — 저자는 이 차를 논하지 않음.

### 5.2 국소 구조 (p3–p5 · `Fig. 3`)

- `Fig. 3a` = 0 K 질서 셀의 Li–Li 거리 막대 (히스토그램 꼴 g(r) · 2.4–4.0 Å · 0 · 3 · 10 GPa · Cl · Br 두 칸). 0 GPa 는 2.84–3.0 · 3.40–3.71 Å 두 무리 [판독]. 3 GPa 부터 2.6 Å 근처 짧은 쌍이 생기고 10 GPa 는 2.41 Å 까지 내려간다 (Cl) [판독]. 4 Å 너머는 그림 밖이라 '> 3.7 Å 긴 쌍' 의 꼬리는 보이지 않는다.
- `Fig. 3b` = 600 K AIMD 시간평균 RDF 3 행 (Li–Li · Li–S · Li–X) × 4 열 (Cl 0 % · Cl 75 % · Br 0 % · Br 75 %) · 0–6 Å. 0 GPa 는 Morgan 2021 (ref 28) AIMD 와 *"excellent agreement"* 라고 씀. 무질서 (75 %) 는 Li–Li 첫 봉우리가 낮고 넓다 (Li 부격자 무질서).
- 저자 해석 사슬: 압력 → cage 안 Li–Li 짧아짐 (쿨롱 반발 ↑) + cage 사이 거리 늘어남 → 확산 억제 · Li₃PS₄ γ/β MD 에서도 같은 꼴 (ref 47 같은 그룹). Br 껍질이 더 무르고 분극이 커 더 많이 줄어든다 (Li–Br −0.24 대 Li–Cl −0.15 Å).

### 5.3 전자구조 (p5 · `Fig. 4` · `Fig. 5` · `Fig. S1`)

- `Fig. 4` = 75 % Cl · Br 의 원소 분해 DOS 6 행 (0 · 1 · 2 · 3 · 4 · 10 GPa) · −4 → 6 eV · VBM = 0. `Fig. S1` = 같은 꼴의 0 % 판.
- 저자 서술 (p5): 압력에 DOS 가 퍼지고 띠틈이 줄어 '높은 압력에서 전자 전도가 늘 가능성' · *"Li6PS5Br displays faster smearing of states and more rapid gap narrowing"* — [카드 산술] 질서 띠틈 감소는 Br 0.29 · Cl 0.30 eV 로 같다 (§10).
- `Fig. 5a` 질서 = 다섯 조성 모두 단조 감소 (2.82–3.03 eV @10 GPa) · `Fig. 5b` 무질서 = 계단꼴 (0.4 eV 뚝 → 10 GPa 반등) [판독].
- 저자 결론 (요점 3): 띠틈 2.8–3.3 eV · 할라이드에 둔함 · 무질서가 조금 좁힘 · 압력 변화는 '안정창에 크게 영향 없음'. 띠틈 = 안정창 상한의 대리값이라는 전제 (refs 46 · 51 · 52).

### 5.4 Li 수송 (p5–p8 · `Fig. 6` · `Fig. 7` · `Fig. S2`)

- `Fig. 6` = 다섯 조성 (75 %) 의 log σ – 1000/T Arrhenius 5 칸 · 6 압력 · 점 4 개 (1050 · 900 · 750 · 600 K) · 범례에 Ea ± 오차. [카드 산술] Cl 0 GPa 직선 기울기: Δlog σ ≈0.47 / Δ(1000/T) 0.714 → Ea ≈0.13 eV (범례 0.14 와 맞음 — σ 를 그대로 맞춘 꼴 · σT 아님으로 보임 [카드 해석]).
- `Fig. 7a` = 600 K σ – 압력 (75 % 만) · `Fig. 7b` = Ea – 압력 (Cl · Br 의 0 % · 75 %) · `Fig. S2` = 섞임 셋의 0 % · 75 % Ea.
- 저자 해석 (p5–p8): Cl 은 '더 촘촘한 골격이 48h 도약을 24g 경유로 돕는다' → 상압 Ea 최저 · 압밀 (densification) 에 더 민감 (3 GPa 에서 σ 손실이 큼) / Br 은 '격자 무름' 으로 국소 이완 · 전도망 보존 · Cl₀.₅Br₀.₅ · Cl₀.₂₅Br₀.₇₅ 가 *"the highest pressure resilience"*. [카드 산술] 10 GPa 유지율로는 Cl₀.₂₅Br₀.₇₅ 0.30 (최고) 이지만 **Cl₀.₅Br₀.₅ 는 0.13 으로 가장 나쁘고 Ea 도 0.26 으로 가장 높다** (§10).
- 3 GPa 까지 [카드 산술]: Cl 0.40 · Br 0.77 · Cl₀.₅Br₀.₅ 0.54 · Cl₀.₂₅Br₀.₇₅ 0.75 · Cl₀.₇₅Br₀.₂₅ 0.58 (σ₃/σ₀) — 'Cl 이 3 GPa 에서 더 잃는다' 는 그림과 맞다. Br 은 0–2 GPa σ 가 0.70 → 0.655 로 거의 평탄.
- 저자가 덧붙인 반대 방향 실험: 압력으로 만든 전위가 Li₆PS₅Br σ 를 올린다 (Faka 2024 · ref 43) — 계산은 전위 · 결함을 담지 않음.

### 5.5 격자 동역학 (p7–p8 · `Fig. 8` · `Fig. S3`)

- `Fig. 8` = 4 행 (0 GPa Br · 10 GPa Br · 0 GPa Cl · 10 GPa Cl) 의 부분 g(ω) (total · P · S · X · Li) 와 PBC 점선 · 0 → 10 GPa 점선을 사선으로 이음. 10 GPa 에서 스펙트럼 위 끝이 ≈17.7 → ≈19 THz [판독] · 16–17.5 THz PS₄ 내부 모드 무리가 위로 퍼짐.
- `Fig. S3` = 같은 네 상태의 분산 곡선 · 허수 없음.
- 저자 해석: 결합 거리 감소 → 복원력 ↑ → 경화 (FeSi · ThCoC₂ · 분자 고체 refs 57–59) · Li PBC 상승은 σ 감소와 '일치' (상관 근거 refs 34 · 60–62). **질서 셀만** 계산했으니 σ 를 낸 75 % 셀과 같은 계가 아니다 (§10).

---

## 6. 메커니즘 종합 — 저자 사슬과 고리별 증거

| 고리 | 저자 주장 | 증거 | 카드 평가 |
|---|---|---|---|
| ① 압력 → 격자 균일 수축 | 조성 무관 ≈7.5 % (a) | `Fig. 2a` · 인쇄 a | 강함 (전 이완 · 상전이 없음) |
| ② 압력 → cage 안 Li–Li ↓ · cage 사이 ↑ | 0 K 질서 셀 막대 · 600 K RDF | `Fig. 3` | 중간 — 질서 배열 하나의 0 K 거리 · 75 % 는 '불분명' (저자) |
| ③ ② → 확산 억제 | cage 사이 도약이 율속 (ref 20) | 문헌 인용 | 추론 — 이 논문은 cage 사이 도약 빈도를 세지 않음 |
| ④ 압력 → 격자 경화 (Li PBC ↑) | `Fig. 8` | 질서 Cl · Br · 0/10 GPa 두 점 | 방향은 맞지만 σ 를 낸 계 (75 %) 와 다른 계 |
| ⑤ 결과 σ ↓ · Ea ↑ | `Fig. 6–7` | 52 원자 AIMD · 600 K 최저 | 방향 강함 · 크기는 유한 크기 · 배열 하나 · 상온 외삽 없음 |
| ⑥ Br · 무질서 = 압력에 더 버팀 | 격자 무름 · 분극 (refs 34 · 56) | `Fig. 7a` 일부 | 혼재 — Br 0–2 GPa 평탄은 맞지만 Cl₀.₅Br₀.₅ 는 10 GPa 최악 |
| ⑦ 띠틈 변화는 안정창에 영향 작음 | HSE 2.4–3.3 eV | `Fig. 5` | 띠틈 = 안정창 상한 대리 (저자도 '근사 상한') · 실제 분해 반응 (schwietert2021) 과 다름 |

---

## 7. 우리 DFT 와의 대조 ★

### 7a. 우리 원장에 이 논문과 겹치는 값

| 양 | 이 논문 | 우리 (canonical_registry · `our_dft_baseline.md`) | 같은 양인가 |
|---|---|---|---|
| 격자 · 부피 (질서 Li₆PS₅Cl · 0 GPa) | a 9.87 Å [인쇄] (PBEsol · 600 eV · k 2×2×2) → 240.4 Å³/f.u. [카드 산술] | comp1 BM3 V0 **254.16 Å³/f.u.** → a ≈10.055 Å [카드 산술] (QE PBE) | 같은 양 (평형 격자) · **범함수가 다르다** — 우리가 +1.9 % (a) · +5.7 % (부피) 크다 [카드 산술]. PBE 의 과대 · PBEsol 의 축소 경향과 같은 방향. 실험 a 9.859 Å (deiseroth2008 카드) 에는 PBEsol 이 더 가깝다. `HZ-eos-v0-extensive` (CONDITIONAL) — f.u. 로 나눈 값끼리만 견줌. |
| 체적 계수 | 28.7 GPa (Cl) **인용** (Deng 2016 · ref 22) · 할선 ≈33 GPa (0–1 GPa · [카드 산술]) | comp1 **B₀ 26.23 GPa** (BM3) · modelc 21.71 | 인용값은 다른 논문 · 다른 설정 — `HZ-elastic-cross-composition` (CONDITIONAL). 이 논문 숫자로 우리 B₀ 를 '검증' 하지 않는다. 자릿수 (수십 GPa) 만 같다. |
| 띠틈 | HSE06 3.25 eV (질서 Cl · 0 GPa · [판독]) · 인쇄 범위 3.19–3.27 | comp1 **2.066 eV** (PBE · 고정 점유 nscf) | **비교하지 않는다** — 범함수 (HSE 대 PBE) 가 달라 절대값을 나란히 놓지 않는 것이 우리 규율. '넓은 띠틈 절연체' 수준만 같다. |
| D · Ea · σ | 52 원자 AIMD 600–1050 K (σ 600 K 0.70–1.05 S/cm · Ea 0.14–0.16 eV · 75 % · 0 GPa) | 우리 = MLIP-MD (UMA) 단일 시드 Ea 0.253 / 0.224 eV — 1저자 정책상 문헌 옆에 두지 않음 | **비교하지 않는다** (`HZ-cross-system-Ea` BLOCKED · `HZ-comp1-Ea-diffusive-gate` HOLD). 질서 / 무질서 · 셀 크기 · 온도 범위 · 방법 모두 다름. |

### 7b. 방법 대조표

| 항목 | 이 논문 | 우리 |
|---|---|---|
| 코드 · 범함수 | VASP PAW **PBEsol** · 600 eV · k 2×2×2 | QE USPP **PBE** · ecut 52/520 Ry · k 4×4×4 (탄성) |
| 셀 | 52 원자 단위세포 · 질서 0 % / 75 % 교환 · 배열 1 (정전 50 → DFT 최저) | comp1 = 질서 배열 · modelc = Cl 과잉 |
| 압력 | 정수압 전 이완 0–10 GPa (6 점) | EOS 맞춤 (BM3) · 탄성 C_ij (0 압력 기준) |
| 띠틈 | HSE06 | PBE (절대값 인용 안 함) |
| MD | AIMD 52 원자 · 600–1050 K 4 점 · NVT | MLIP-MD (값 인용 안 함) |
| 포논 | phonopy 2×2×2 · NAC · PBC | 없음 (원장에 격자 동역학 축 없음) |

### 7c. 진짜 차이인가 방법 인공물인가

- a 9.87 대 10.055 Å 의 1.9 % 차는 **범함수 인공물**로 설명되는 크기다 (PBEsol 은 고체 격자를 PBE 보다 작게 낸다는 일반 경향) — 우리 셀이 '틀렸다' 는 신호가 아니다. 우리 원장 쪽 문장은 '우리 PBE 격자는 PBEsol 문헌값보다 ≈2 % 크다' 까지만. ⚠ **해석 낮춤 (2026-12-21 전수조사)**: 평면파 VASP PBE 만으로도 Li₆PS₅Cl a = 9.940 (a+q P1 이완) – 10.246 Å (F-43m) 이 나온다 (`ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning` L39 · Table IV) — 격자 차는 기저 · 대칭 · 이완 차가 섞인 것이라 하나로 돌리지 않는다 (어느 몫이 큰지 [미확인]).
- 우리 쪽에서 이 논문이 **새로 요구하는 것**: 압력 ↔ 수송 · 압력 ↔ 띠틈 축은 우리 원장에 없다. 해 본다면 ① 0 압력 기준 확인 ② 52 원자보다 큰 셀 (유한 크기) ③ 무질서 배열 여럿 ④ 600 K 아래 온도 (상온 외삽 근거) 가 최소 요건이다. 우리 300 MPa 압밀 맥락에서는 0.3 GPa 한 점이 의미 있는 크기이고, 이 논문 최저 압력 (1 GPa) 은 그보다 3 배 크다 (§11).

- 판정 자리: `comparison_vs_ours.md` 열쇠 [Cox26Press] · §A · §C · §D 각 1 행 · **§J-119** / DEM 쪽 `comparison_vs_ours_DEM.md` §A 한 항목 (문헌 DFT 값 · DEM 입력 아님).

---

## 8. DFT / 계산 방법 ★

### 8a. 구조 · 생성 에너지 — 재현 체크리스트

| 항목 | 값 | 위치 |
|---|---|---|
| 셀 | 52 원자 단위세포 · 질서 / 75 % · 다섯 조성 | p2 · p9 · `Fig. 1` |
| 배열 고르기 | pymatgen 나열 → 정전 50 → DFT 전 이완 → 최저 1 | p9 |
| 범함수 · 기저 | PBEsol · PAW · 600 eV | p9 |
| k · 수렴 | 2×2×2 · 10⁻⁵ eV · 0.01 eV/Å | p9 |
| 압력 | 0 · 1 · 2 · 3 · 4 · 10 GPa · ISIF 전 이완 (원자 · 모양 · 부피) | p9 |
| 생성 에너지 기준 | LiX · Li₂S · P₂S₅ — 전구체의 압력 · 단위 (셀 / f.u.) · E 대 H 정의 없음 | `Fig. 2` 캡션 · p3 [미확인] |

### 8b. AIMD — 재현 체크리스트

| 항목 | 값 | 위치 |
|---|---|---|
| 앙상블 | NVT Nosé–Hoover · 셀 = 각 압력 0 K 이완 격자 | p9 |
| 설정 | 400 eV · Γ · 52 원자 | p9 |
| 길이 · 온도 | 200 ps (모호) · 600 / 750 / 900 / 1050 K · 2 fs | p9 |
| D · σ | MSD / 6t · Nernst–Einstein | p9 · 식 (1) |
| Ea | 4 점 Arrhenius 맞춤 · 범례 ± (맞춤 오차로 보임) | `Fig. 6` [미확인] |
| 빠진 것 | 평형 시간 · MSD 맞춤 창 · 독립 반복 · Haven 비 | [미확인] |

### 8c. 포논 · 식

| 항목 | 값 | 위치 |
|---|---|---|
| 계 | 질서 Cl · Br · 0 · 10 GPa | p9 |
| 재이완 | 0.001 eV/Å · k 2×2×2 | p9–p10 |
| 포논 | phonopy 유한변위 · 2×2×2 초격자 Γ · NAC (Born · ε) · g(ω) 10×10×10 | p10 |

- 식 (1) `eq_1.png`: ⟨r²(t)⟩ = 6 D_Li t — AIMD MSD 로 D (p9).
- 식 (2) `eq_2.png`: PBC = ∫ω g(ω) dω / ∫g(ω) dω — 전체 또는 원소 투영 g(ω) 의 1 차 모멘트 (p10).
- 본문 식 없음: Nernst–Einstein (이름만) · 생성 에너지 정의 (말로만).

---

## 9. Figure set ★

| Fig | 내용 (패널 · 축 실독) | 우리 활용 |
|---|---|---|
| `Fig. 1` (p2) | (a) 질서 단위세포 (Li 24g/48h · X 4a · P 4b · S 4d · S 16e) (b) 4d S²⁻ 둘레 Li cage 와 48h–24g–48h 경로 | argyrodite 자리 이름 설명 그림 |
| `Fig. 2` (p3) | (a) **격자 a (Å)** – 압력 (0 % · 75 % 두 칸 · 다섯 조성) — 캡션은 '부피' (b) 생성 에너지 (eV) – 압력 | DFT: 압력–격자 곡선 · 할선 B 대조 (§3a) · ⚠ 캡션 오류 |
| `Fig. 3` (p4) | (a) 0 K 질서 Cl · Br Li–Li 거리 막대 2.4–4.0 Å · 0 · 3 · 10 GPa (b) 600 K RDF 3 × 4 격자 (Li–Li · Li–S · Li–X × Cl/Br · 0 %/75 %) 0–6 Å | 압력에 cage 안 · 사이 Li–Li 가 반대로 움직이는 그림 |
| `Fig. 4` (p6) | 75 % Cl · Br 투영 DOS 6 행 (0–10 GPa) −4 → 6 eV | 무질서 + 압력의 VBM 고립 띠 |
| `Fig. 5` (p7) | (a) 질서 띠틈 – 압력 (b) 75 % 띠틈 – 압력 · 다섯 조성 | 띠틈 표 (§3c) · 계단꼴은 배열 하나 의존 |
| `Fig. 6` (p7) | 75 % 다섯 조성 Arrhenius (log σ – 1000/T) 5 칸 · 범례 Ea ± | Ea 원자료 (범례 [인쇄]) · Cl₀.₇₅Br₀.₂₅ 10 GPa 점 셋 |
| `Fig. 7` (p8) | (a) 600 K σ – 압력 (75 %) (b) Ea – 압력 (Cl · Br × 0 % · 75 %) | §3d σ [판독] · '단조' 반례 |
| `Fig. 8` (p9) | 질서 Br · Cl 0 / 10 GPa 부분 g(ω) 4 행 · PBC 점선 | Li PBC 이동 (+2.4 THz [판독]) |
| `Fig. S1` (SI p1) | 0 % Cl · Br 투영 DOS 6 행 | 질서 셀은 VBM 고립 띠 없음 [판독] |
| `Fig. S2` (SI p2) | 섞임 셋 Ea – 압력 (0 % · 75 %) | 0 % Ea 큰 오차 막대 (≈0.54–1.20) |
| `Fig. S3` (SI p3) | Br · Cl 0 / 10 GPa 포논 분산 · Γ–X–S–Y–Γ–Z–U–R | 허수 없음 = 동역학 안정 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **0 GPa σ 하한 0.54 S/cm 가 그림과 안 맞음** [판독 · 두 번]. 본문 p5 *"At ambient pressure (0 GPa) … 0.54–1.05 S cm⁻¹"* 인데 `Fig. 7a` · `Fig. 6` 의 0 GPa 최저는 Br ≈0.70 S/cm. 0.54 는 Cl₀.₂₅Br₀.₇₅ 의 **2 GPa** 값 (≈0.54) 이다 → 초록 · 결론의 '~2 GPa 까지 0.54–1.05' 는 맞고, 본문 '0 GPa' 문장만 범위를 잘못 붙였다.
2. **'conductivity decreases monotonically across all systems' 가 아님** [판독]. Cl 3 → 4 GPa 0.42 → 0.45 · Cl₀.₂₅Br₀.₇₅ 2 → 3 GPa 0.54 → 0.595 로 오른다 (`Fig. 7a`). Ea 도 Cl 3 GPa 0.19 > 4 GPa 0.18 · Br 3 GPa 0.17 > 4 GPa 0.16 ([인쇄] 범례) — 오차 안이지만 '단조' 라고 쓸 근거는 아니다.
3. **10 GPa Ea '0.22–0.26 eV' 가 Cl₀.₇₅Br₀.₂₅ 0.42±0.05 를 뺌** ([인쇄] `Fig. 6`). 그 값은 **600 K 점 없이 세 점**으로 맞춘 것 [판독] — 600 K 에서 확산이 모자랐을 가능성 (질서 셀과 같은 사정) 을 원문이 말하지 않는다. 초록의 '0.15–0.42' 는 이 점을 포함한다. 같은 이유로 `Fig. 7a` 에 Cl₀.₇₅Br₀.₂₅ 10 GPa 점이 없다 (설명 없음).
4. **'Cl₀.₅Br₀.₅ · Cl₀.₂₅Br₀.₇₅ 가 가장 압력에 강함' 과 그림이 반만 맞음**. 10 GPa 유지율 Cl₀.₅Br₀.₅ 0.13 (최저) · Ea 0.26 (최고) [카드 산술 · 판독 / 인쇄] — Cl₀.₂₅Br₀.₇₅ (0.30) 만 맞다.
5. **질서 0 % 의 σ 는 없는데 Ea 는 있다** (`Fig. 7b` · `Fig. S2`). 600 K 에서 사건이 모자라 σ 를 못 냈다면 600 K 점 없는 맞춤일 것 [미확인] · 오차 막대가 0.54–1.20 eV 까지 (Cl₀.₇₅Br₀.₂₅ 1 GPa [판독]) 이고 압력에 들쭉날쭉 (Cl₀.₅Br₀.₅ 0.71 → 0.78 → 0.26) — 압력 효과로 읽을 수 없는 잡음 수준. 저자도 0 % Ea 를 해석하지 않는다.
6. **생성 에너지 정의 · 해석**. ① 셀당인지 f.u. 당인지 · E 인지 H = E + PV 인지 · 전구체도 같은 압력에서 이완했는지 없음 [미확인]. ② 0.5 eV/GPa 는 PV 항이라면 ΔV ≈81 Å³ (1 eV/GPa = 160.2 Å³ [카드 산술]) 에 해당 — 52 원자 셀 부피 962 Å³ 의 ≈8 % 다. 정의를 모르면 '5 GPa 위에서 양수 = 불안정' 을 물리적으로 읽을 수 없다. ③ 'Cl 계는 불안정화가 작다' 는 기울기 차 0.505 대 0.520 (3 %) 의 말이고, 10 GPa 절대값은 Cl 이 가장 높다 (질서 2.8 대 Br 1.7 eV [판독]).
7. **`Fig. 2a` 캡션 '부피' ↔ 축 '격자 상수 a'** (프리프린트도 같음 · 정식본에서도 안 고쳐짐).
8. **띠틈 서술 셋**. ① 질서 '~0.2–0.5 eV' 감소 → 판독 0.21–0.37 eV. ② 75 % 의 '~0.4 eV 떨어짐 at pressures of 4 GPa' — 실제로는 1 · 2 · 4 GPa (조성마다 · 뒤 문장이 그렇게 덧붙임). ③ Li₆PS₅Cl *"with only a small ~0.2 eV at 10 GPa"* — '감소' 낱말이 빠짐 (75 % Cl 2.86 → 2.68). 또 *"Li6PS5Br displays faster … gap narrowing"* 은 질서 Br 0.29 · Cl 0.30 eV 감소로 보면 근거가 없다 [카드 산술].
9. **VB 갈라짐 문장 자기모순** (p5 · `txt_p5_vb_splitting_0pct_contradiction.png`): *"splitting of the valence band states occurs for the 0% and 75% site exchanged systems"* 다음 문장 *"this behaviour is not observed for the 0% site exchanged systems (Fig. S1)"*. `Fig. S1` 은 둘째 문장 쪽 (0 % 고립 띠 없음 [판독]) — 첫 문장의 '0% and' 가 잘못.
10. **결론 요점 4 'up to ~ GPa'** — 숫자가 빠짐 (프리프린트 'up to 2 GPa').
11. **52 원자 셀 · 배열 하나 · 600 K 최저**. 저자 인정 (유한 크기 → σ 과대). 무질서 배열 하나라 `Fig. 5b` 계단 (0.4 eV) 이 '압력 효과' 인지 '그 배열의 우연한 재배열' 인지 못 가른다 (저자도 '배열 의존 변동' 언급 · p5). 600 K 아래 점이 없어 상온 σ · Ea 외삽 근거 없음 (저자도 외삽 안 함).
12. **수송 (75 %) 과 포논 (0 %) 이 다른 계**. Li PBC ↑ 와 σ ↓ 를 '일치' 라고 엮지만 σ 를 낸 셀에서 PBC 를 계산하지 않았다.
13. **정수압만**. 실제 셀의 적층압 · 압밀은 비등방 · 국소 응력 (접촉 목) 이다 — 이 논문은 등방 응력에서의 벌크 응답만 준다 (§11).
14. **데이터 '요청 시'** — 프리프린트의 '전부 논문 · SI 안' 에서 바뀜. 궤적 · 구조 · 입력 공개 없음 → 재분석 불가.

---

## 11. DEM · 압밀 관점 (DEM 트랙에 주는 것)

> 이 절의 숫자는 전부 **문헌 DFT 값** (단결정 벌크 주기 셀 · 정수압 · 0 K 이완 또는 600–1050 K AIMD) 이다. **DEM 입력이 아니다.** 우리 DEM (18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa) · MPM (E 1.53 GPa · σ_y 0.30 GPa · ν 0.49) 은 펠릿 공극에 맞춘 값이라 같은 양이 아니다.

### 11-1. 압력 크기 — 이 논문의 압력과 우리 압력

| 비교 | 값 | 표지 |
|---|---|---|
| 적층압 (저자 인용 · ref 41) | ~20–100 MPa | [인쇄] p2 |
| 우리 다이 압밀 | 300 MPa (매크로) | [우리] |
| 이 논문 최저 0 아닌 압력 | 1 GPa = 우리 300 MPa 의 **3.3 배** · 적층압의 10–50 배 | [카드 산술] |
| 이 논문 최고 | 10 GPa — 부피 −21 % | [카드 산술] (§3a) |

- 1 GPa 에서 질서 Cl 부피 ≈−3.0 % [판독 + 카드 산술] → 선형으로 0.3 GPa 면 **≈−0.9 %** · 인용 B 28.7 GPa 로는 0.3/28.7 = **−1.05 %** · 우리 comp1 B₀ 26.23 으로는 −1.14 % [카드 산술]. ⇒ 300 MPa 매크로 압력이 단결정 벌크에 주는 부피 변형은 **≈1 % 자릿수** — 이 논문이 계산한 가장 약한 상태보다 3 배쯤 작다.
- ⚠ 펠릿 안 접촉 목에는 하중이 몰려 국소 응력이 매크로 300 MPa 보다 훨씬 클 수 있다 — 그 분포는 이 논문에 없다 (DEM/MPM 이 줄 수 있는 쪽). '접촉 근처에서는 GPa 급' 은 **가설**이고 이 논문은 검증하지 않는다.

### 11-2. 수송 쪽 — 결과 전 대조 항목 (단계 7)

- 0 → 1 GPa 600 K σ 변화 [판독 · 카드 산술]: Cl −30 % · Br ≈−1 % · Cl₀.₅Br₀.₅ −13 % · Cl₀.₂₅Br₀.₇₅ −6 % · Cl₀.₇₅Br₀.₂₅ −18 %. 선형으로 0.3 GPa 에 줄이면 **≈0–9 %** [카드 산술 · 선형 가정 · 52 원자 셀 하나 · 600 K].
- ⇒ 300 MPa 압밀 펠릿의 **벌크** σ 를 압력 무관 상수로 두는 우리 수송 계산 가정 (σ₀ = 벌크 값) 과 **크게 모순되지 않는다** — 다만 Cl 계에서는 한 자릿수 % 효과가 있을 수 있다는 상한 감각을 준다. 같은 날 카드 `gao2027_mechanical_strain_li_transport_lpscl_aimd_bif` (1000 K · −2 % 압축 미해상) · `wang2024_hot_pressed_lpscl_pressure_invariant_conductivity` (실험 · 압력 불변 σ) 와 같은 방향.
- 600 K · 52 원자 · 배열 하나 → **상온 펠릿 σ 의 압력 의존 숫자로 쓰지 않는다**. '방향 (누르면 벌크 σ 는 줄면 줄지 늘지 않는다) 과 크기 자릿수 (0.3 GPa 에서 10 % 안팎 이하)' 만.

### 11-3. 역학 쪽 — 넘어가는 것과 안 넘어가는 것

- 넘어가지 않음: 입자 0 · 접촉 0 · 기공 0 · 입계 0 · 소성 0 · 탈압 0 → 질문 a (기공 곡선) · b (되돌아옴) · c (항복 · 경도) · d (하중 몫) · i (복합 기공) 에 줄 것 없음. 체적 계수도 인용값이라 이 논문의 결과가 아니다.
- 자릿수 대조만: 할선 B ≈33 GPa (0–1 GPa · [카드 산술]) 와 우리 DEM 연화 전 E 24.3 GPa (1.35 × 18 [카드 산술]) 는 같은 자릿수 — 체적 계수 ≠ 영률이라 **'우리 연화 전 E 를 지지한다' 고 쓰면 안 된다**.
- 우리 랩 기준 (순수 SE 기공률 10–13 % · LPSCl 진밀도 1.64 g/cm³ 고정) 과 나란히 놓을 숫자 없음 — 이 논문 셀 밀도는 계산할 수 있지만 PBEsol 격자 (실험보다 약간 작음) 라 진밀도 판정에 쓰지 않는다.

### 11-4. 한 줄 판정

**DEM 입력값 0 · 결과 전 대조 항목 1 (압밀 펠릿 벌크 σ 의 압력 무관 가정: 0.3 GPa 로 줄인 선형 효과 ≈0–9 % · Cl 쪽이 큼 · 600 K 52 원자)** · 300 MPa ↔ 부피 ≈1 % 환산은 이 카드의 산술이며 논문 주장 아님.

---

## 12. 고른 의도 대조

의도 = 1저자 요청 ("dft, dem 잘 분류해서 써줭" · "정식본이니까 차이 보고 이걸로") + 논문 자기 주장 (초록 · 결론 요점 1–5). 가리킨 카드 없음 (후보 표 밖 · 2 차 인용 대조 해당 없음).

| 의도 문장 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| (논문 1) 10 GPa 까지 상전이 없이 연속 수축 | **채움** | `Fig. 2a` · a 인쇄값 · 0 K 전 이완 (상전이를 찾는 탐색은 아님 — 같은 상 이완) |
| (논문 2) Li–Br 이 Li–Cl 보다 더 줄고 · cage 안 Li–Li ↓ · 사이 ↑ | **채움** | p5 Li–Br −0.24 · Li–Cl −0.15 Å · `Fig. 3a` (질서 0 K) |
| (논문 3) 띠틈 2.8–3.3 eV · 할라이드에 둔함 · 무질서가 좁힘 | **채움 (단 75 % 는 2.39 까지)** | `Fig. 5` — 0 GPa 범위는 맞고 압력 포함 75 % 최저 2.39 eV [판독] 은 요점 3 범위 밖 |
| (논문 4) ~2 GPa 까지 σ 0.54–1.05 · Ea ~0.14–0.16 | **채움 (숫자 빠짐 'up to ~ GPa')** | `Fig. 6–7` · 0–2 GPa σ 0.54–1.05 [판독] · Ea 0.14–0.16 [인쇄] |
| (논문 5) 높은 압력에서 σ ↓ · Ea ↑ · Br · 무질서가 가장 버팀 | **일부** | 방향은 채움 · '가장 버팀' 은 Cl₀.₅Br₀.₅ 반례 (§10-4) |
| (논문) 압력에 따라 단조 감소 | **어긋남** | Cl 3 → 4 · Cl₀.₂₅Br₀.₇₅ 2 → 3 GPa 상승 [판독] |
| (1저자) DFT 와 DEM 을 나눠 정리 | **채움 (카드 구조)** | §0 · §11 |
| (1저자) 정식본으로 쓰고 프리프린트와 차이 기록 | **채움** | §19 |
| (브리프 DEM) 압력 크기 ↔ 우리 300 MPa | **일부** | 논문은 적층압 20–100 MPa 를 인용하고 '훨씬 넘는다' 고만 적음 · 환산은 §11-1 [카드 산술] |
| (브리프 DEM) 입자 · 접촉 · 기공 | **없음** | 주기 단위세포 (설계상 배제) |

---

## 13. 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 | — | 기공률 연산자 없음 |
| 단계 1–3 | — | MPM · 속도장 · 2D 접촉 시험과 무관 |
| 단계 4 (순수 SE 항복 하나 맞추기) | 단결정 압축 곡선 자릿수 (할선 B ≈33 GPa) 만 — 맞추는 값으로 쓰지 않음 | 항복 · 소성 · 공극 0 |
| 단계 5–6 (복합 가압 · 탈압) | — | AM · 하중 몫 · 되돌아옴 없음 |
| **단계 7 (수송 계산)** | **결과 전 대조 항목**: 벌크 σ 의 압력 효과 — 0 → 1 GPa 600 K 에서 −1 ~ −30 % (조성별) → 0.3 GPa 선형 ≈0–9 % [카드 산술] · 방향은 감소 | 상온 값 · 입계 · 접촉 저항 · 펠릿 σ |
| 후보 D0 (지금 DEM) | 연화 전 E (24.3 GPa) 와 같은 자릿수의 체적 계수 — 자릿수 대조만 | 접촉 법칙 · 연화 근거 아님 |
| 후보 A′-0 · A · A′ · B · C · C′ · M0 | 없음 | — |
| U0–U6 | 없음 | — |
| R1–R7 | 없음 (입자 형상 · 파괴 없음) | — |
| 흐름 밖: 우리 DFT 원장 | ① PBE 격자가 PBEsol 문헌값보다 ≈2 % 큰 범함수 차의 기준점 하나 ② 압력–격자 곡선 (6 점) 으로 우리 EOS 꼴 대조 (자릿수 · 조성 다름) | 띠틈 절대값 · Ea · σ |
| 흐름 밖: 우리 MLIP-MD 수송 규약 | ① 52 원자 셀 유한 크기 경고의 실례 ② 600 K 에서 질서 셀이 사건 부족으로 σ 를 못 낸 실례 → 우리도 최저 온도 · 사건 수 문턱을 적어 둘 것 ③ 점이 빠진 Arrhenius (3 점) 를 보고에서 따로 표시 | 절대값 |

---

## 14. 적용 인사이트 ★

1. **'압력이 벌크 σ 를 깎는다' 는 방향은 이 논문 · gao2027 · 실험 (wang2024) 이 같다** — 단 크기는 GPa 급에서야 수십 % 이고, 우리 300 MPa 에서는 선형 축소로 한 자릿수 % 이하 [카드 산술]. 수송 계산 (단계 7) 에서 벌크 σ 를 압력 무관으로 두는 가정의 '결과 전 대조' 문장 후보.
2. **Cl 과 Br 은 압력 민감도가 다르다** (0 → 1 GPa Cl −30 % · Br ≈−1 % [판독]) — LPSCl 만 다루는 우리에게는 Cl 쪽 (더 민감) 이 해당. 그러나 배열 하나 · 52 원자라 크기는 믿지 말 것.
3. **AIMD 보고 규약 교훈**: 사건이 모자란 온도 · 점이 빠진 맞춤 (Cl₀.₇₅Br₀.₂₅ 10 GPa 0.42 eV) 이 결론 범위 문장에서 조용히 빠지거나 섞인다 — 우리 MLIP-MD 표에서 '맞춤 점 수 · 최저 온도 · 사건 수' 칸을 둔다.
4. **범함수 차 기준점**: PBEsol 질서 Li₆PS₅Cl a 9.87 Å ↔ 우리 PBE 10.055 Å · 실험 9.859 Å — 우리 원장 격자 문장에 'PBE 는 ≈2 % 크다' 를 적을 때 쓸 문헌 하나.

---

## 15. 인용 가능 문장 (영문 초안)

- "PBEsol calculations on 52-atom Li₆PS₅X cells show a continuous lattice contraction from 9.87 Å (X = Cl) and 9.96 Å (X = Br) at 0 GPa to 9.12 and 9.21 Å at 10 GPa, with no phase transition (Cox et al., npj Energy Mater. 1, 7 (2026), Fig. 2a); the bulk moduli quoted there (28.7 and 29.0 GPa) are taken from Deng et al. (2016)."
- "In 75% S/X site-exchanged Li₆PS₅X, AIMD activation energies rise from 0.14–0.16 eV at 0 GPa to 0.22–0.26 eV at 10 GPa (0.42 eV for Li₆PS₅Cl₀.₇₅Br₀.₂₅, fitted without a 600 K point) (Cox et al. 2026, Fig. 6); absolute conductivities are from a single 52-atom cell and the authors caution that they are likely overestimated."
- "Hydrostatic pressure up to 10 GPa changes the HSE06 band gap of ordered Li₆PS₅X by only ~0.2–0.4 eV (3.19–3.27 eV at 0 GPa), whereas site-disordered cells show composition-dependent step changes of ~0.4 eV (Cox et al. 2026, Fig. 5)."

---

## 16. 주의 / 한계 (인용 규율)

- ⛔ 체적 계수 28.7 / 29.0 GPa 를 '이 논문이 계산한 값' 으로 인용 금지 — Deng 2016 (ref 22) 인용값.
- ⛔ σ(600 K) · Ea 를 상온 값으로 · 우리 MLIP-MD D/Ea 옆에 같은 양으로 놓지 않는다 (`HZ-cross-system-Ea` BLOCKED).
- ⛔ HSE06 띠틈을 우리 PBE 2.066 eV 옆에 절대값으로 놓지 않는다.
- ⛔ 0 GPa σ 범위를 '0.54–1.05' 로 인용 금지 — 0 GPa 는 0.70–1.05 [판독] · 0.54–1.05 는 0–2 GPa 범위.
- ⛔ '압력에 따라 단조 감소' 를 그대로 인용 금지 (§10-2).
- ⛔ 생성 에너지 '5 GPa 위 양수 = 불안정' 을 물리 결론으로 인용 금지 — 정의 미기재 (§10-6).
- ⛔ 0 % (질서) Ea (0.26–0.87 eV) 를 질서 argyrodite 의 장벽으로 인용 금지 — 600 K 사건 부족 · 큰 오차.
- ⛔ 1–10 GPa 결과를 적층압 · 압밀 조건 결과로 인용 금지 (저자 p9 · §11).
- ⚠ 무질서 75 % = 배열 하나 · 52 원자 — `Fig. 5b` 계단 · σ 순위는 배열 의존일 수 있음.
- 남은 [미확인]: ① 생성 에너지 기준 · 정의 ② HSE06 k 메시 · 구조 ③ AIMD 200 ps 가 온도당인지 ④ 0 % Ea 맞춤 점 ⑤ Ea ± 의 정의 ⑥ 섞임 조성 배열 고르기 수.

---

## 17. 기법 용어 미니사전

- **자리 교환 (S²⁻/X⁻ site exchange)**: argyrodite 의 4a (할라이드) 와 4d (S²⁻) 자리를 서로 바꾼 비율. 0 % = 질서 · 75 % = 4 쌍 중 3 쌍 교환.
- **cage 안 / cage 사이 도약 (intracage / intercage)**: 4d S 둘레 Li 무리 안의 48h–24g–48h · 48h–48h 이동과, 이웃 cage 로 넘어가는 48h–48h 이동. 장거리 확산은 cage 사이 도약이 율속.
- **PBC (phonon band centre)**: 진동 DOS 의 1 차 모멘트 (평균 주파수) — 낮을수록 '무른 격자'.
- **Nernst–Einstein σ**: σ = n q² D / (k_B T) — 이온 사이 상관을 무시한 tracer 기반 전도도.
- **HSE06**: 단거리 Hartree–Fock 섞은 혼성 범함수 — GGA 띠틈 과소를 줄임.
- **NAC (non-analytical correction)**: 극성 결정의 LO–TO 갈라짐을 Born 전하 · 유전 텐서로 넣는 보정.

---

## 18. 참고문헌 — litdb 연결

| ref | 서지 (원문 그대로) | litdb |
|---|---|---|
| 6 | Famprikis, Canepa, Dawson, Islam & Masquelier, Nat. Mater. 18, 1278 (2019) | `famprikis2019_fundamentals_inorganic_sse` |
| 7 | Janek & Zeier, Nat. Energy 1, 16141 (2016) | `janek2016_solid_future_battery_development` |
| 9 | Dutra, Goldmann, Islam & Dawson, Nat. Rev. Mater. 10, 566 (2025) | `dutra2025_atomistic_modelling_ml_se_review` |
| 10 | Xiao et al., Nat. Rev. Mater. 5, 105 (2020) | `xiao2020_interface_stability_ssb_review` |
| 12 | Kamaya et al., Nat. Mater. 10, 682 (2011) | `kamaya2011_lgps_lithium_superionic_conductor` |
| 13 | Kato et al., Nat. Energy 1, 16030 (2016) | `kato2016_high_power_assb_lsipscl_superionic` |
| 16 | Hanghofer et al., PCCP 21, 8489 (2019) | 없음 |
| 20 | Kraft et al., JACS 140, 16330 (2018) | 없음 (cage 사이 도약 율속의 근거 · §n 후보) |
| 22 | Deng, Wang, Chu, Luo & Ong, J. Electrochem. Soc. 163, A67 (2016) | `deng2016_elastic_superionic_electrolytes_dft` (체적 계수 인용 원전) |
| 28 | Morgan, Chem. Mater. 33, 2004 (2021) | `morgan2021_anion_disorder_superionic_mechanism_li6ps5x` |
| 29 | de Klerk, Rosłoń & Wagemaker, Chem. Mater. 28, 7955 (2016) | `deklerk2016_diffusion_site_disorder_argyrodite` |
| 30 | Feng et al., Energy Storage Mater. 30, 67 (2020) | `feng2020_li_deficient_argyrodite_cl_disorder` |
| 32 | Minafra et al., Inorg. Chem. 59, 11009 (2020) | 없음 |
| 34 | Kraft et al., JACS 139, 10909 (2017) | `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` |
| 41 | Adjah et al., Energy Storage Mater. 81, 104461 (2025) | 없음 (적층압 20–100 MPa 근거 · §n 후보) |
| 43 | Faka et al., JACS 146, 1710 (2024) | 없음 (압력 · 전위 · 10 GPa XRD · §n 후보) |
| 44 | Faka et al., Energy Adv. 2, 1915 (2023) | 없음 (무질서 Li₆PS₅Br σ 의 압력 의존 실험 · §n 후보) |
| 47 | Forrester, Quirk, Famprikis & Dawson, Chem. Mater. 34, 10561 (2022) | 없음 |
| 48 | Sendek et al., Energy Environ. Sci. 10, 306 (2017) | `sendek2017_ml_screening_12k_conductors` |
| 52 | Schwietert, Vasileiadis & Wagemaker, JACS Au 1, 1488 (2021) | `schwietert2021_intrinsic_vs_decomposition_window_sse` |
| 60–62 | Muy et al., EES 11, 850 (2018) · iScience 16, 270 (2019) · Krauskopf et al., JACS 140, 14464 (2018) | 없음 (PBC ↔ 수송 상관) |

---

## 19. 정식본 ↔ Research Square 프리프린트 (2026-01-14) 차이

| 항목 | 프리프린트 (23 pp) | 정식본 (이 카드) | 영향 |
|---|---|---|---|
| DFT k 메시 | Γ 하나 | **2×2×2** | 정식본 격자 · 생성 에너지가 다시 계산됐는지 원문에 없음 — 인쇄 a 값 · 기울기는 둘이 같다 → 값은 안 바뀜 |
| `Fig. 3` | 600 K RDF 한 칸 (캡션 '0, 1, 3 and 10 GPa') | (a) **0 K Li–Li 막대 신설** · (b) 0 · 3 · 10 GPa RDF | 본문에 0 K 문단 · '> 5 Å 비율' 문장 추가 · '0, 1 and 3 GPa remarkably commensurate' → '0 and 3 GPa reasonably commensurate' |
| `Fig. 6` 범례 | Ea 값만 | Ea **± 오차 추가** | 값은 같음 |
| `Fig. 7b` | 오차 막대 없음 | **오차 막대 추가** | 값은 같음 |
| `Fig. S2` | 프리프린트 SI (docx) 를 볼 수 없음 | SI Fig. S2 | 대조 못 함 |
| `Fig. 2` · `5` · `8` | 같은 값 (눈으로 대조) · Fig. 2 캡션 '부피' 오류 둘 다 | 같음 | — |
| 방법 문장 | — | '운전 압력보다 훨씬 큼' · '10 GPa 실험 (ref 43)' · AIMD Γ 명시 · '> 240 조합' · 유한 크기 단서 추가 | 한계 서술 보강 |
| 전자구조 문단 | — | DOS 퍼짐 · VB 갈라짐 문단 추가 (0 % 자기모순 문장 포함 · §10-9) | 새 오류 하나 들어옴 |
| 포논 | 'stable states' | 'dynamically stable' | 용어 정확해짐 |
| 체적 계수 | 단위 없음 | 'GPa' 붙음 | — |
| 초록 | — | 'thermodynamic stability' · 'approximate upper limits' · 'minimal electronic conductivity' 꼴로 표현 다듬음 | 숫자 같음 (0.54–1.05 · < 0.16 · 0.15–0.42 · 0.12–0.59) |
| 결론 요점 4 | 'up to 2 GPa' | **'up to ~ GPa'** (숫자 빠짐) | 정식본 오탈자 |
| 데이터 | '논문 · SI 안에 다 있음' | **'공개 안 함 · 요청 시'** | 재현성 후퇴 |
| `Fig. 8` 캡션 · 참고문헌 | — | 문구 다듬음 · 번호 다시 매김 (프리프린트 ref 45 = 정식본 ref 43 Faka 2024 등) | 인용 번호는 정식본 기준 |
| '0 GPa σ 0.54–1.05' | 같은 문장 | 같은 문장 | 두 판 모두 그림과 어긋남 (§10-1) |
| '단조 감소' · '0.22–0.26 eV' | 같은 문장 | 같은 문장 | 두 판 모두 (§10-2 · 3) |

---

## 🗨️ Q&A 로그
<!-- "Q&A 작성해줘" 트리거 시 직전 질문/답 누적 · 2026-12-18 초판에서 5 쌍 심음 (원문에서만 답) -->

**Q. 이 논문의 '압력' 은 우리 펠릿을 300 MPa 로 누르는 것과 같은 건가?**
A. **아니다.**  주기 단위세포 (52 원자) 에 거는 **등방 정수압**이고 최저가 1 GPa (우리 300 MPa 의 3.3 배) 다.  입자 · 접촉 · 기공이 없어서 펠릿 압밀의 매크로 압력 · 접촉 목 국소 응력과 같은 양이 아니다.  저자도 *"far beyond the scope of typical device operation"* 이라고 적었다 (p9).  300 MPa 가 벌크에 주는 부피 변형은 ≈1 % 자릿수다 [카드 산술 · §11-1].

**Q. 압력을 가하면 argyrodite 이온전도도가 떨어진다는 증거로 써도 되나?**
A. **방향만.**  75 % 무질서 다섯 조성 모두 10 GPa 에서 600 K σ 가 0 GPa 의 13–30 % 로 떨어지고 Ea 가 0.22–0.42 eV 로 오른다 ([판독] · [인쇄]).  그러나 52 원자 셀 하나 · 무질서 배열 하나 · 600 K 최저라 상온 · 펠릿 값으로는 못 쓰고, 1 GPa 이하에서는 Br 처럼 거의 안 변하는 조성도 있다 (0.70 → 0.695 S/cm [판독]).  '압력에 단조 감소' 는 그림과 안 맞는 곳이 둘 있다 (§10-2).

**Q. 왜 질서 (0 %) 셀은 전도도가 없나?**
A. 원문 `Fig. 7` 캡션 그대로 *"Insufficient Li-ion diffusion events were observed for the 0% S2−/X− site exchanged systems at 600 K so the corresponding conductivities could not be calculated."*  그런데 Ea 는 `Fig. 7b` · `Fig. S2` 에 있다 — 높은 온도 점으로 맞춘 것으로 보이지만 원문이 말하지 않는다 [미확인].  오차 막대가 크고 (최대 ≈0.54–1.20 eV [판독]) 압력에 들쭉날쭉해 압력 효과로 읽을 값이 아니다.

**Q. 체적 계수 28.7 GPa 를 우리 B₀ 26.23 GPa 와 비교해도 되나?**
A. **이 논문 값이 아니라 Deng 2016 (ref 22) 인용값**이라 이 카드를 근거로 비교하지 않는다.  이 논문 격자로 직접 내 보면 0–1 GPa 할선 B ≈33 GPa [판독 + 카드 산술 · a 판독 ±0.01 Å 에 ±10 % 흔들림] 이다.  범함수 (PBEsol 대 PBE) · 조성 · 맞춤 방법이 달라 `HZ-elastic-cross-composition` (CONDITIONAL) 에 걸린다 — 자릿수 (수십 GPa) 만 같다고 쓴다.

**Q. 정식본과 프리프린트 중 무엇을 인용해야 하나 · 숫자가 바뀌었나?**
A. **정식본** (npj Energy Mater. 1, 7 (2026)) 을 인용한다.  인쇄 숫자 (격자 · 기울기 · 띠틈 범위 · σ · Ea 범례) 는 두 판이 같고, 바뀐 것은 DFT k 메시 표기 (Γ → 2×2×2) · `Fig. 3` 0 K 패널 추가 · 오차 막대 추가 · 한계 문장 보강 · 데이터 공개 방침 (전부 공개 → 요청 시) 이다 (§19).  정식본에 새로 생긴 오류 둘 (결론 'up to ~ GPa' · VB 갈라짐 0 % 자기모순) 은 인용할 때 피한다.

---

## [미확인] 목록

1. 생성 에너지의 단위 기준 (셀 / f.u.) · E 대 H · 전구체 압력 (§3a · §10-6).
2. HSE06 DOS 의 k 메시 · 구조 (§4b).
3. AIMD 200 ps 가 온도당인지 네 온도 합인지 · 평형 시간 · MSD 맞춤 창 (§4c).
4. 0 % Ea 의 맞춤 온도 점 (§3d · §10-5) · Cl₀.₇₅Br₀.₂₅ 10 GPa 600 K 점이 빠진 이유 (§10-3).
5. Ea ± 의 정의 (맞춤 표준오차로 보임).
6. 섞임 조성 · 무질서 배열을 몇 개 중에서 골랐는지.
