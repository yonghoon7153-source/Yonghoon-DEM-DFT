<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-167
     크롭 25 장 = 본문 그림 5 + SI 그림 13 (도구) · 그중 fig_S9 다시 자름 (도구 크롭이 위쪽 a–d 표지 · 모형 이름을 잘랐다) + 식 크롭 2 (SI 식 1 · 2) + 근거 문단 크롭 5 (손).
     원해상도로 본 것: Fig. 2 · 3 · 4 · 5 · S2 · S5 · S7 · S9 (다시 자른 것) · S11 · 식 2 장 · 근거 문단 5 장.
     모음 그림 크기로만 본 것: Fig. 1 · S1 · S3 · S4 · S6 · S8 · S10 · S12 · S13 — 이 그림들에서는 값을 읽지 않았다.
     표지: [인쇄] = 원문에 적힌 값 · [판독] = 그림 눈금에서 읽은 값 (figure-read ≈) · [카드 산술] = 식을 밝힌 환산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). -->

# Synergistic Dual-Phase Li-Ga/LiI Interphase Decouples Ionic and Electronic Transport in Sulfide-Based All-Solid-State Lithium Batteries — Pang, Lu et al. (*Small* **2026**, 0, e76829)

> slug `pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode` · DOI `10.1002/smll.76829` · type `mixed (exp + DFT + AIMD · electrochemistry, XPS, HRTEM, AFM + VASP PBE-D3 formation energy, band gap, Li migration barrier CI-NEB, Li adsorption, interface energy / work of adhesion, interface AIMD 30 ps)` · PDF `litdb/inbox/paper3_main.pdf` (본문 10 쪽) + SI `litdb/inbox/paper3_SI.pdf` (원래 이름 `smll76829-sup-0001-SuppMat.pdf` · 19 쪽 · 그림 S1–S13 · 표 0) · digested `2026-12-18` · status ✅ · **[외부]**

> elements: Li, Ga, I, P, S, Cl, Ni, Co, Mn, O
> methods: DFT, AIMD, NEB, DOS, XPS

> **저자**: **Bo Pang** · **Menglu Lu** (공동 1저자) · Tianqi Yang\* · Zhan Wu\* · Haiyuan Zhang\* · Hongjie Wang · Qiang Sheng · Wenkui Zhang · Ruyi Fang · Yang Xia · Hui Huang · Xinhui Xia · Jun Zhang\* (교신 넷 · 소속은 첫 쪽 그대로 — 중국 저장 지역 대학 · 이 카드에 소속 전문은 옮기지 않았다) · *Small* **2026**, 0, e76829 (조기 공개 · 권 0 · 쪽 번호 대신 e 번호) · 접수 2026-08-12 · 수정 2026-09-25 · 승인 2026-10-27 · 참고문헌 42 (Wiley 양식 · 제목 있음).
> **이웃 카드 (링크만)**: [`tong2025_nondeposition_solid_solution_li_alloy_anode`](tong2025_nondeposition_solid_solution_li_alloy_anode.md) (같은 LiGa \| LPSCl 계면 · 고용체 음극 · AIMD) · [`baer2026_li_metal_argyrodite_interface_stability_transport`](baer2026_li_metal_argyrodite_interface_stability_transport.md) (Li \| Li₆PS₅Cl 계면 종결 훑기 · γ_inter) · [`lepley2015_modeling_interfaces_between_solids_li_battery_materials`](lepley2015_modeling_interfaces_between_solids_li_battery_materials.md) (계면 에너지 정의 · 변형항) · [`seymour2021_void_suppression_interfacial_adhesion_vacancy_transport`](seymour2021_void_suppression_interfacial_adhesion_vacancy_transport.md) (W_ad 판정식) · [`orlandi2025_li_li2o_interface_atomic_structure_dft`](orlandi2025_li_li2o_interface_atomic_structure_dft.md) (γ_int ≠ W_ad) · [`chaney2024_*`](INDEX.md) 류 SEI 시간축 카드 (INDEX.md 에서 찾는다).
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로. 그림에서만 읽은 값은 전부 **[판독]** 이다.

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

이 논문은 **Li 금속 표면에 GaI₃ 용액을 떨어뜨려 Li–Ga 합금 + LiI 를 만든 인공 SEI (저자 표기 ASEI)** 가 Li \| Li₅.₅PS₄.₅Cl₁.₅ (저자 표기 LPSC) 계면을 안정화한다는 실험 + DFT 논문이다.
값 하나하나보다 **"어떤 계산을 근거로 어떤 문장을 썼나"** 를 보는 용도가 크다. 계산 쪽 설정 (k 점 · 셀 크기 · 슬랩 두께 · AIMD 온도 · 열욕) 이 거의 다 빠져 있어서, 이 논문의 DFT 숫자는 **방향만** 쓴다.

### 0-1. ★ DFT / DEM 분류 (사용자 요청 *"dft, dem 잘 분류해서"*)

| 분류 | 이 논문에 있는 것 | 우리 쪽 자리 | 판정 |
|---|---|---|---|
| **DFT (주)** | Li–Ga 합금 형성 에너지 (Fig. 2b) · 띠틈 LiI 4.28 / LiGa 0 / LiCl 6.26 / Li₂S 3.39 eV (Fig. 4a) · Li 이동 장벽 0.03 / 0.09 / 0.10 / 0.17 eV (Fig. 4b) · Li 흡착 에너지 · 전하 이동 (Fig. 4c) · 계면 에너지 σ · 점착 일 W_adh (Fig. 4d · SI 식 1 · 2) · 층별 DOS (Fig. S10) · LPSC 와의 반응 에너지 (Fig. 4g) | SE · DFT 축 — `INDEX.md` Li 금속 음극 절 · `comparison_vs_ours.md` 머리 표 + §J-111 | ✅ 이 카드의 본체 |
| **AIMD (주)** | GaI₃ 분자 1 개가 Li 판 위에서 분해 (Fig. S2 · 2 ps) · LiGa / LPSC · LiI / LPSC 계면 298 K 30 ps (Fig. 4h–k · S11) | SE · DFT 축 (우리 MLIP-MD 와 다른 축 — 힘 계산이 DFT) | ✅ 방법 · 해석 비판 대상 |
| **실험 전기화학 (주)** | Tafel i₀ · CCD · Li \| Li 수명 · in situ EIS + DRT · NCM811 전전지 율 · 수명 | SE · DFT 축의 '실험 대조' | ✅ 값은 문헌 소환값 |
| **DEM 과 닿는 것 (부)** | ① 셀 조립 펠릿 **100 MPa · 30 s** (SE 120 mg · SI §1.4) ② AFM PeakForce QNM **DMT 탄성률** (Li 3.23 대 GaI₃@Li 14.29 GPa · 평균 · p.3) ③ W_adh (Fig. 4d) — 우리 DEM 결합 법칙의 '계면 입력' 과 이름이 같다 | `comparison_vs_ours_DEM.md` §I-40 (한 줄 · 옮기지 않는 이유 위주) | ⚠ **DEM 입력으로 쓰지 않는다** — ① 은 분리막 압착 한 점 (기공률 · 밀도 측정 없음) ② 는 얇은 막을 기판 위에서 잰 값 (기판 효과 · 음의 색 막대 = 맞춤 인공물 흔적) ③ 은 Li 금속 음극 쪽 계면이라 우리 NCM \| LPSCl 양극 DEM 과 계면이 다르다 |
| **DEM · MPM · FEM 계산** | 없다 | — | 이 논문은 입자 계산을 하지 않는다 · DEM 의 한계 · 소성 얘기도 없다 (정독 k · l = 말 없음) |

### 0-2. ★ 고른 의도 대조

고른 의도 = 사용자 *"첫번째 논문이고 dft, dem 잘 분류해서 써줭"* (2026-12-18 · S8 후보 표 행 없음 · 사용자가 직접 올린 편).

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT 내용을 가려 적는다 | **채움** | SI §1.6 (p.S5) 설정 · 본문 Fig. 2b · 4a–g · S9 · S10 — §3-4 · §4 에 다 옮겼다. 단 설정의 절반 (k 점 · 셀 · 두께 · AIMD 조건) 은 원문에 없다 (§12) |
| DEM 내용을 가려 적는다 | **일부** | DEM 계산은 **없음**. DEM 과 닿는 실험 조건 셋 (100 MPa 30 s 압착 · DMT 탄성률 · W_adh) 만 있다 — §0-1 · §7-2 |
| 둘을 섞지 않는다 | 채움 (카드 쪽 일) | DFT 값은 `comparison_vs_ours.md` · DEM 쪽 메모는 `comparison_vs_ours_DEM.md` 에 따로 · 우리 W 값은 어디에도 싣지 않았다 |

---

## 1. 한 줄 요약

GaI₃ 의 DME 용액을 Li 금속에 떨어뜨리면 `GaI₃ + 3Li → Ga + 3LiI` 다음 `Ga + xLi → LiₓGa` 로 **Li–Ga 합금 (HRTEM 에서 LiGa) + LiI** 층이 생기고, 이 층이 Li \| LPSC 계면에서 LiCl · Li₂S 생성을 줄이며 (XPS) 대칭 셀 CCD 를 0.6 → 7.5 mA cm⁻² 로, 0.9 mA cm⁻² 수명을 > 1,500 h 로, NCM811 전전지 1 C 100 사이클 유지율을 89.2 % 로 올렸다고 저자는 보고한다 [인쇄]. DFT 는 이를 "LiI = 전자 절연 (4.28 eV) · 이온 통로 (0.03 eV) / LiGa = 금속 · 친Li (−2.19 eV) · 큰 점착 (1.45 J m⁻²)" 의 **역할 분담 (수송 분리)** 으로 설명한다.
⚠ 그림을 직접 보면 대조군 (맨 Li) 의 수명 · 전전지 유지율이 본문 서술보다 좋아 보이는 곳이 여럿이다 (§10).

---

## 2. 메타

| 항목 | 내용 |
|---|---|
| SE | **Li₅.₅PS₄.₅Cl₁.₅** (Cl-rich argyrodite · 우리 modelc Li₅.₄PS₄.₄Cl₁.₆ 와 이웃 조성이지만 같지 않다) · 자체 합성 |
| 음극 | Li 금속 (지름 10 mm) · GaI₃@Li (GaI₃ 용액 5 µL 적하 · 50 °C 4 h 건조) |
| 양극 | NCM811 (75 wt %) · LPSC 15 · Super P 6 · ethyl cellulose 4 · 슬러리 (에탄올) · 탄소 코팅 Al 위 |
| 연구 유형 | 실험 (전기화학 · XPS · SEM · HRTEM · AFM) + DFT (VASP) + AIMD |
| 질문 | 합금 (친Li · 전자 전도) 과 할라이드 (전자 절연 · 이온 전도) 를 한 층에 섞으면 Li \| 황화물 계면의 이온 · 전자 수송을 '분리' 할 수 있나 |
| 계산 이웃 | 같은 LiGa \| LPSCl 계면을 다룬 `tong2025` (CASTEP LDA · 1 ps AIMD) — 이 논문은 VASP PBE-D3 · 30 ps 로 조건이 다르다 |

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. 재료 · 셀 조건 (SI §1 · p.S2–S3)

| 항목 | 값 | 위치 · 표지 |
|---|---|---|
| Li₂S 원료 | LiH + S (2 : 1) 볼밀 500 rpm · 12 h (철 용기) — 자체 합성 | SI p.S2 [인쇄] |
| LPSC 합성 | Li₂S : P₂S₅ : LiCl = 4 : 1 : 3 (몰) · 500 rpm 16 h · 석영관 봉입 520 °C (2 °C min⁻¹) 2 h | SI p.S2 [인쇄] · 화학량론 Li₁₁P₂S₉Cl₃ = 2 × Li₅.₅PS₄.₅Cl₁.₅ 로 맞음 [카드 산술] |
| GaI₃ 용액 | GaI₃ 9 mg / DME 0.867 g · 400 rpm 12 h 혼합 | SI p.S2 [인쇄] |
| GaI₃@Li | 10 mm Li 에 5 µL 적하 → 50 °C 4 h · 맨 Li 도 같은 열처리 | SI p.S2–S3 [인쇄] · 5 µL 안 Ga ≈ 0.0069 mg [카드 산술: 9 mg / 0.876 g 용액 × 5 µL × ρ_DME ≈ 0.867 g cm⁻³ × Ga 질량 분율 69.7/450.4 — 용액 밀도를 DME 로 둔 어림] |
| 양극 적재량 | 0.8–4.0 mg cm⁻² "N/P 에 따라" — 시험마다 어느 값인지 **안 적음** | SI p.S3 [인쇄] |
| 셀 조립 | LPSC 120 mg 을 **100 MPa · 30 s** 압착 · 2032 코인 셀 | SI p.S3 §1.4 [인쇄] · `txt_pS3_cell_assembly_100mpa.png` |
| 운전 압력 · 온도 | **안 적음** | [미확인] |
| 전압창 | 2.5–4.2 V (전전지) | SI p.S3 [인쇄] |
| EIS | 1 MHz–100 mHz · 10 mV · in situ 는 50 mA g⁻¹ 에서 10 mAh g⁻¹ 마다 | SI p.S3 [인쇄] |
| C 율 정의 (1 C = ? mA g⁻¹) | **안 적음** | [미확인] |

### 3-2. 표면 · 구조 · 기계 (본문 p.2–3 · Fig. 2 · S1–S3)

| 항목 | 값 | 위치 · 표지 |
|---|---|---|
| HRTEM 면간 거리 | LiGa (220) 0.219 nm · LiI (220) 0.213 nm · Li (110) 0.248 nm | Fig. 2 · p.3 [인쇄] |
| XPS Ga–Li | 본문 "around 18.5 eV" · 그림 Fig. 2h 의 봉우리는 ≈ 17 eV 근처 | p.3 [인쇄] · Fig. 2h [판독] — 어긋남 (§10) |
| AFM DMT 탄성률 (평균) | **맨 Li 3.23 GPa · GaI₃@Li 14.29 GPa** | p.3 [인쇄] · `txt_p3_afm_dmt_modulus.png` |
| 같은 그림의 분포 · 색 막대 | 막대그림 축 0–5 · 0–20 GPa · 색 막대 −761.5 MPa–4.6 GPa · −2.2–17.7 GPa (음의 탄성률 = 맞춤 인공물 흔적) | Fig. 2 [판독] |

### 3-3. 전기화학 (Fig. 3 · S4–S7 · 본문 p.4–5)

| 항목 | GaI₃@Li | 맨 Li | 위치 · 표지 |
|---|---|---|---|
| 교환 전류 i₀ (Tafel) | 2.16 mA cm⁻² | 0.54 mA cm⁻² | Fig. 3a [인쇄] |
| 석출 과전압 (Fig. 3b) | ≈ −0.021 V | ≈ −0.045 V | [판독] · ⚠ 범례가 GaI₃@**Cu**\|\|LPSC\|\|Li |
| CCD | **7.5 mA cm⁻²** (마지막 단계 ±0.75 V · 단락 없이 끝남) | **0.6 mA cm⁻²** (Fig. S5 · 흔적은 ≈ 1.4 mA cm⁻² 까지 가고 단락이 안 보인다) | Fig. 3c · S5 [인쇄] / [판독] |
| Li \| Li 0.9 mA cm⁻² | > 1,500 h | 본문 "premature short circuits" · 그림에서는 ≈ 1,340–1,400 h 까지 감 | Fig. 3d [인쇄] / [판독] |
| Li \| Li 1.5 mA cm⁻² | 500 h | ≈ 250–260 h 에서 실패 | Fig. 3e [판독] |
| 사이클당 면 용량 (mAh cm⁻²) | 안 적음 | 안 적음 | [미확인] |
| in situ EIS (첫 사이클) | 본문 "nearly constant · perfectly overlapping" · 그림 아크: 충전 ≈ 55–75 Ω · 방전 ≈ 120–130 Ω | — | Fig. 3g [판독] |
| R_CT2 (Fig. S7 맞춤) | 50 → 37 → 104 (충전 끝) → 155 Ω (방전 끝) | 70 → 145 → 580 Ω | Fig. S7 [판독] |
| 100 사이클 뒤 XPS | LiCl · Li₂S 봉우리 약함 | LiCl · Li₂S 뚜렷 | Fig. 3 · S8 (S8 은 시트 크기로만 봄) [인쇄 서술] |

### 3-4. ★ DFT 값 (Fig. 2b · 4a–g · S9 · S10 · 본문 p.2 · p.6)

| 양 | 값 | 위치 · 표지 | 한정어 |
|---|---|---|---|
| Li–Ga 합금 형성 에너지 | 대부분 ≈ −0.30 – −0.33 eV atom⁻¹ (최저 Li₅Ga₄ 근처 · LiGa ≈ −0.315 · Li₂Ga₇ ≈ −0.19) | Fig. 2b [판독] | 가로축 이름 "Ga fraction (%)" 인데 눈금 0–1 · 볼록 껍질 · 기준상 안 적음 |
| 띠틈 (PBE · TDOS) | **LiI 4.28 · LiGa 0 · LiCl 6.26 · Li₂S 3.39 eV** | Fig. 4a · p.6 [인쇄] · `txt_p6_dft_gap_lii_liga.png` | PBE 띠틈 = 과소 · k 점 · 판독법 (고유값인지 DOS 문턱인지) 안 적음 |
| Li 이동 장벽 (CI-NEB) | **LiI 0.03 · LiGa 0.09 · LiCl 0.10 · Li₂S 0.17 eV** | Fig. 4b · p.6 [인쇄] | 그림 제목 "on … surfaces" ↔ 본문 "within the LiI phase" — 표면인지 벌크인지 갈린다 · 이미지 7 점 · 결함 (공공 · 틈새) 종류 안 적음 |
| Li 흡착 에너지 (전하 이동) | **LiI −0.23 (0.28 e⁻) · LiCl −0.29 (0.25 e⁻) · Li₂S −0.77 (0.48 e⁻) · LiGa −2.19 eV (0.86 e⁻)** | Fig. 4c · p.6 [인쇄] | 식 E_a = E_total − E_slab − E_Li (SI) · E_Li 기준 (고립 원자인지 bcc 원자당인지) 안 적음 · 전하 계산법 (Bader?) 안 적음 · 표면 · 자리 · 덮임 안 적음 |
| 계면 에너지 σ / 점착 일 W_adh (J m⁻²) | **Li₂S(110)/Li(001) 0.34 / 0.65 · LiCl(001)/Li(001) 0.33 / 0.26 · LiI(001)/Li(001) 0.16 / 0.39 · LiGa(220)/Li(001) 0.40 / 1.45** | Fig. 4d · p.6 [인쇄] · `txt_p6_barriers_adsorption_adhesion.png` | SI 식 (1) σ = (E_AB − n_A E_A^C − n_B E_B^C)/2S (변형된 벌크 기준 · c 축만 이완) · 식 (2) W_adh = γ_A + γ_B − σ — **γ_A · γ_B 값은 안 실렸다** · 셀 · 변형률 · 종결 안 적음 |
| 계면 층별 DOS | LiGa/Li 계면 전 구간 금속 · Fig. 4f 삽입 띠구조는 **벌크 LiGa** (Γ–X–K–Γ–L–W) | Fig. 4f · S10 (S10 은 시트 크기) [판독] | 계면 띠구조가 아니다 |
| LPSC 와의 반응 에너지 (x 혼합비) | 최저 Li ≈ −0.59 eV atom⁻¹ (x ≈ 0.62) · LiGa ≈ −0.32 (x ≈ 0.58) · LiI 는 직선 (반응 없음) · 셋 다 x = 1.0 에서 ≈ −0.08 | Fig. 4g [판독] | x = 1 끝점이 셋 다 같으므로 그 끝은 LPSC 자체다 → 가로축 이름이 거꾸로이고 −0.08 은 LPSC 자신의 분해 에너지 (hull 위 거리) 일 수 있다 [추정] · 계산법 · 상 집합 안 적음 |

### 3-5. AIMD (Fig. 4h–k · S2 · S11)

| 항목 | 값 | 위치 · 표지 | 한정어 |
|---|---|---|---|
| GaI₃ 분해 | GaI₃ 분자 1 개 · 작은 Li 판 · 2 ps 안에 Ga–I 끊김 · "LiI 층" = I 원자 3 개 | Fig. S2 [판독] | 온도 · 열욕 · 판 크기 안 적음 · '층' 이 아니라 원자 셋 |
| LPSC/Li · LPSC/LiGa · LPSC/LiI 계면 | 298 K · 30 ps | Fig. 4h–k · S11 [인쇄] | 열욕 · 시간 간격 · 원자 수 안 적음 |
| 저자 해석 | 맨 Li 쪽 LPSC 는 "rapid breakdown" · LiGa · LiI 쪽은 "intact" | p.7 [인쇄] | 그림에서는 대조가 안 보인다: Fig. 4i · 4k 의 P–S 열지도가 사실상 같다 (≈ 2.0 Å 띠 · 시간축 5 ps 부터) · Fig. 4h 30 ps 에도 PS₄ 사면체가 남아 있다 · Fig. 4j (LiGa/LPSC 30 ps) 도 섞여 보인다 [판독] |
| Fig. S11 | LiI/LPSC 그림인데 열지도 제목이 **"LPSC/LiGa"** — Fig. 4k 를 다시 쓴 것으로 보인다 | Fig. S11 [판독] | 카드 문제 (§10) |

### 3-6. 전전지 (Fig. 5 · S12 · S13 · 본문 p.8)

| 항목 | GaI₃@Li | 맨 Li | 위치 · 표지 |
|---|---|---|---|
| 율 (0.1 / 0.5 / 1 / 2 / 5 C) | 본문 190 / 140 / 120 / 90 / 45 · 그림 ≈ 195 / 148 / 120 / 90 / 44 mAh g⁻¹ | 그림 ≈ 192 / 137 / 115 / 84 / 23 | p.8 [인쇄] · Fig. 5a [판독] — 뚜렷한 차이는 5 C 뿐 |
| 1 C 100 사이클 | 첫 156.9 · 유지 89.2 % (그림 ≈ 157 → ≈ 134 = ≈ 85 %) | ≈ 128 → ≈ 108 (≈ 84 %) | p.8 [인쇄] · Fig. 5d [판독] |
| 5 C 200 사이클 | ≈ 90 mAh g⁻¹ 유지 | ≈ 35 → 30 | Fig. 5e [판독] |
| 10 C 500 사이클 | ≈ 60 mAh g⁻¹ | — | Fig. 5f [판독] — 10 C 수명 용량 (60) 이 5 C 율 시험 용량 (45) 보다 크다 → 적재량이 다른 셀로 보인다 [추정] |
| 비교 그림 별 (Fig. 5g) | 1 C ≈ 135 @100 · 5 C ≈ 115 @200 (Fig. 5e 의 ≈ 90 과 다름) · 10 C ≈ 60 @500 | — | Fig. 5g [판독] · 비교 문헌 31–42 는 Zn 음극 · 레이저 가공 논문 (§10) |

---

## 4. DFT / 계산 방법 ★ (SI §1.6 · p.S5 · `txt_pS5_dft_aimd_settings.png` · `eq_S01` · `eq_S02`)

- **code / version**: VASP (판 안 적음)
- **functional + vdW**: PBE-GGA + **DFT-D3** (감쇠 꼴 안 적음)
- **pseudo**: PAW
- **ecut / 수렴**: ENCUT 500 eV · 에너지 1 × 10⁻⁴ eV · 힘 0.02 eV Å⁻¹ (이완) · 0.05 eV Å⁻¹ (CI-NEB)
- **k 점 · 초격자 · 원자 수 · 슬랩 두께 · 진공**: **안 적음** [미확인]
- **DFT+U**: 없음 (NCM 은 계산 안 함)
- **AIMD**: 298 K · 30 ps (계면) — 앙상블 · 열욕 · 시간 간격 · 원자 수 **안 적음** · GaI₃ 분해 (Fig. S2) 는 온도도 안 적음
- **NEB**: CI-NEB · 그림의 이미지 7 점 · 경로 종류 (공공 / 틈새) 안 적음
- **흡착**: E_a = E_total − E_slab − E_Li · Li 기준 안 적음
- **계면 에너지 · 점착 일**: SI 식 (1) σ = (E_AB − n_A E_A^C − n_B E_B^C)/2S · E^C = 계면 격자에 맞춰 늘린 벌크 (c 축만 이완) · 식 (2) W_adh = γ_A + γ_B − σ · 그림 Fig. S9 = Li₂S(110) · LiCl(001) · LiI(001) · LiGa(220) 각각 / Li(001) — LiGa 판은 약 3 층 · Li 쪽은 재구성 [판독]
- **시각화**: VESTA
- **⚠ SI 참고문헌 [1]–[3]** (VASP · PAW · PBE 자리) 이 Pan 2020 *Adv. Mater.* · Zhu 2021 *Adv. Funct. Mater.* · Fan 2018 *Sci. Adv.* 를 가리킨다 — 방법 원전이 아니다 (§10)

---

## 5. Figure set ★ (크롭 25 장 = `litdb/figures/pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode/`)

| Fig | 내용 | 우리 활용 |
|---|---|---|
| `Fig. 1` | ASEI 만드는 법 · 보호 기전 모식도 (시트 크기로만 봄) | 개념도 · 값 없음 |
| `Fig. 2` | (a) Li–Ga 상평형도 (출처 없음) · (b) 합금 형성 에너지 · SEM · HRTEM · XPS · AFM DMT 지도 · 막대그림 | 형성 에너지는 방향만 · DMT 는 DEM 입력 금지 (§7-2) |
| `Fig. 3` | Tafel i₀ · 석출 과전압 · CCD · Li \| Li 수명 (0.9 · 1.5 mA cm⁻²) · in situ EIS + DRT | 실험 대조 · 대조군 서술 비판 (§10) |
| `Fig. 4` | (a) 띠틈 (b) 이동 장벽 (c) 흡착 · 전하 (d) σ · W_adh (e–f) 계면 모형 · DOS (g) LPSC 반응 에너지 (h–k) AIMD 30 ps | ★ DFT 본체 — §3-4 · §3-5 · §J-111 |
| `Fig. 5` | 율 · 1 / 5 / 10 C 수명 · 비교 별 그림 | 실험 소환값 · 비교 문헌 오류 (§10) |
| `Fig. S1` | 광학 사진 · 표면 SEM (시트 크기) | — |
| `Fig. S2` | GaI₃ 분해 AIMD 2 ps | 분자 1 개 · 해석 한정 |
| `Fig. S3` | Li 1s XPS (시트 크기) | — |
| `Fig. S4` | Li \| Cu 충방전 (시트 크기) | — |
| `Fig. S5` | 맨 Li CCD | 0.6 서술 대 흔적 (§10) |
| `Fig. S6` | in situ EIS + DRT (충방전 깊이별 · 시트 크기) | — |
| `Fig. S7` | R₀ · R_CT1 · R_CT2 맞춤 | "거의 일정" 서술 반례 (§10) |
| `Fig. S8` | 맨 Li 100 사이클 뒤 Li 1s · S 2p (시트 크기) | — |
| `Fig. S9` (다시 자름) | 계면 초격자 넷 (Li₂S · LiCl · LiI · LiGa / Li) | 셀 크기 · 두께 판독 근거 |
| `Fig. S10` | 층별 DOS · 띠구조 (시트 크기) | — |
| `Fig. S11` | LiI/LPSC AIMD 0 · 30 ps | 열지도 제목 오류 (§10) |
| `Fig. S12` | dQ/dV 1 · 50 · 100 사이클 (시트 크기) | — |
| `Fig. S13` | 1 · 5 · 10 C 충방전 곡선 (시트 크기) | — |
| `eq_S01` · `eq_S02` | SI 식 (1) σ · (2) W_adh | 정의 대조 (§7-1) |
| `txt_*` 5 장 | DFT 설정 · 셀 조립 100 MPa · 띠틈 문단 · 장벽 · 흡착 · 점착 문단 · AFM 문단 | 근거 문단 |

---

## 6. Post-processing ★

- **무엇**: TDOS · 층별 DOS · 띠구조 (Fig. 4a · 4f · S10) · CI-NEB 장벽 · 흡착 에너지 + 전하 이동 (방법 안 적음) · 계면 에너지 · 점착 일 · 반응 에너지 혼합 곡선 (Fig. 4g · pymatgen 류 InterfacialReactivity 꼴로 보이나 안 적음 [추정]) · AIMD P–S 거리 열지도 (RDF 를 시간별로 쌓은 꼴)
- **도구**: VESTA (구조 그림) 만 적음 · 나머지 [미확인]
- **실험 쪽**: EIS 등가회로 맞춤 (R₀ · R_CT1 · R_CT2) · DRT (방법 · 정칙화 안 적음)

---

## 7. 우리 대비

### 7-1. 우리 DFT 대비 → `our_dft_baseline.md`

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 계 | Li₅.₅PS₄.₅Cl₁.₅ \| Li 금속 (음극 쪽 SEI) | comp1 Li₆PS₅Cl · modelc Li₅.₄PS₄.₄Cl₁.₆ (벌크 · 양극 쪽 CEI · ESW) | 조성 이웃 · 계면 다름 |
| 범함수 · 코드 | VASP PBE + D3 · ENCUT 500 eV | QE PBE (띠틈 fixed-occ nscf) | 코드 · 기저 다름 |
| 띠틈 | SEI 상 LiI · LiCl · Li₂S · LiGa (판독법 안 적음) | 우리 정본 띠틈은 LPSCl 벌크 넷뿐 (comp1 · modelc · +B₂O₃ · LPSOCl — 값은 `canonical_registry.json`) · SEI 산물 띠틈은 원장 CONDITIONAL (`HZ-sei-gaps-pre-20260913-nonground-polymorph`) | **같은 표에 놓지 않는다** — 물질이 다르고 판독법이 안 적혀 있다 |
| 이동 장벽 | LiI 0.03 · LiGa 0.09 · LiCl 0.10 · Li₂S 0.17 eV (표면 / 벌크 불명) | 우리 Ea 는 MLIP-MD 아레니우스 (LPSCl 벌크) · SEI 쪽 Li₂S NEB 는 원장 CONDITIONAL (`HZ-sei-neb-li2s-cc-cellconv`) — **값은 싣지 않는다 (위치만)** | NEB 장벽 ≠ MD Ea · 홉 수 검산은 아래 |
| 환원 쪽 반응 | Fig. 4g: LPSC + Li 가 가장 크게 반응 · LiI 는 반응 없음 | 우리 grand-potential 환원 쪽 라벨은 원장 CONDITIONAL (`HZ-esw-reduction-limit-label`) | 방향 (Li 와 만나면 분해) 은 같다 · 수치 대조 없음 |
| 계면 에너지 · 점착 | σ (변형 벌크 기준) · W_adh = γ_A + γ_B − σ · Li 음극 쪽 넷 | 우리 W_ad (DEM 03 · 양극 쪽) — **값 싣지 않음 · 위치: W_ad 보고서 · `db/properties/adhesion.json`** | 정의가 다르다: 이 논문 W_adh 는 '이완된 두 표면 + 변형 벌크 기준 σ' 이고 우리 W 는 강체 분리 W_sep 꼴 · 계면도 다르다 |

**홉 수 검산 (장벽을 인용할 때 같이 싣는 줄 · 결정 `D-2026-09-27-barrier-hop-count`)**: ν₀ = 10¹³ s⁻¹ **가정** · T = 298 K · Γ = ν₀ exp(−Ea/kT) → LiI 0.03 eV: Γ ≈ 3 × 10¹² s⁻¹ (대기 ≈ 0.3 ps) · Li₂S 0.17 eV: Γ ≈ 1.4 × 10¹⁰ s⁻¹ (대기 ≈ 70 ps) [카드 산술]. 둘 다 '빠르다' 와 차수에서 모순은 없다. 단 0.03 eV 는 kT (0.026 eV) 와 같은 크기라 장벽이라기보다 평탄한 경로다 — 벌크 LiI 의 실측 이온 전도도가 낮은 것 (문헌 통념) 과 어긋날 수 있어 "표면 경로" 일 가능성을 먼저 본다 [추정].

**AIMD 관측창 (짧은 MD 의 '반응 없음 · 안정' 서술에 같이 싣는 줄 · 결정 `D-2026-10-05-md-observation-window`)**: T 298 K · t 30 ps · n 1 (반응 기회 수는 원자 수를 몰라 1 로 둔다) · ν₀ 10¹³ s⁻¹ **가정** → 관측창 (298 K · 30 ps · n = 1): 기대 사건 1 ≈ Ea₁ = kT ln(ν₀ t n) ≈ 0.026 × ln(300) ≈ **0.15 eV** (검출 63 %) · 95 % 검출 ≈ kT ln(300/3.0) ≈ **0.12 eV** [카드 산술]. 즉 이 30 ps AIMD 의 'intact' 는 장벽 ≈ 0.1–0.15 eV 수준 반응의 부재까지만 말한다.

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 · 옮기지 않는 이유)

| 이 논문 | 우리 DEM / MPM 의 자리 | 판정 |
|---|---|---|
| 셀 조립 LPSC 120 mg · **100 MPa 30 s** (SI p.S3) | 우리 가압 계획 (≈ 300 MPa · 순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³ 랩 표준) | 압착 조건 한 점 · 기공률 · 밀도 · 두께 측정 없음 → 단계 4 대조값 아님 |
| AFM DMT 탄성률 Li 3.23 · GaI₃@Li 14.29 GPa (평균) | 우리 DEM E_eff 1.35 GPa (18 배 연화) · MPM E 1.53 GPa — **SE 입자 값** | 물질 (Li 금속 · SEI 막) 이 다르고 얇은 막을 기판 위에서 잰 값 · 음의 색 막대 → DEM · MPM 입력 금지 |
| W_adh 0.26–1.45 J m⁻² (Li 음극 쪽 SEI 상 \| Li) | 우리 DEM 결합 법칙의 계면 입력 (W_ad 갈래) — 값 싣지 않음 | 계면 (Li 음극) · 정의 (γ 기준) 가 다르다 → 결합 법칙 보정에 쓰지 않는다 · 부류 = DFT 점착 일 (G_c 아님) |

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 이 논문이 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (기공률 연산자 · 판정 기준) | — | 기공률을 안 쟀다 |
| 단계 1–3 (MPM 메모리 · 2D 코드 · 접촉 표현 시험) | — | 입자 계산 없음 |
| 단계 4 (순수 SE 를 눌러 항복 세기 맞춤) | 압착 조건 한 점 (100 MPa · 30 s · 120 mg) | 압력별 기공 곡선 · 진밀도 · 탈압 측정 없음 → 랩 표준 (10–13 % · 1.64) 과 나란히 놓을 숫자 없음 |
| 단계 5–6 (복합 가압 · 탈압) | — | 양극 압착 조건조차 안 적음 (슬러리 코팅) |
| 단계 7 (눌린 구조의 수송) | 흐름 밖: 계면 저항을 R_CT 둘로 나눠 충방전 깊이별로 추적한 꼴 (Fig. S7) — 우리 계면 저항 대조 실험의 보고 방식 참고 | 수송 계산 없음 · 맞춤 오차 · 회로 선택 근거 안 적음 |
| 후보 D0 (지금의 DEM) | 말 없음 | DEM 안 씀 |
| 후보 A′-0 · A · A′ · B · C · C′ · M0 | 말 없음 | — |
| U0–U6 | — | — |
| R1–R7 | R2 (미끄럼 · 분리) 와 이름이 닿는 W_adh 가 있으나 Li 음극 쪽 · 다른 정의 | 양극 쪽 계면 값 없음 |
| DEM 한계 (k) · 소성이 어려운 이유 (l) | **말 없음** | — |
| 우리 DFT 갈래 (흐름 밖) | ① 'SEI 상 역할 분담' 을 띠틈 · 장벽 · 흡착 · W 네 지표로 한 그림에 놓는 보고 꼴 ② 반응 에너지 혼합 곡선으로 '반응 안 함' 을 보이는 꼴 (LiI 직선) | 설정이 빠져서 값 재현 불가 · AIMD 대조가 그림에서 안 보인다 |

랩 기준 숫자 (순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³) 와 견줄 문헌 값은 이 논문에 **없다**.

---

## 9. 적용 인사이트 (행동)

- ① **'반응 없음' 을 보일 때 반응 에너지 혼합 곡선 (Fig. 4g) 을 같이 낸다** — 짧은 AIMD 의 'intact' 보다 단단한 근거다. 이 논문은 둘을 같이 냈는데 AIMD 쪽은 그림이 서술을 받치지 못했다. 우리 CEI · SEI 서술에서도 AIMD 단독 '안정' 은 관측창 한 줄과 함께만 쓴다.
- ② **점착 일 W 를 인용할 때 γ_A · γ_B 값과 σ 의 기준 (변형 벌크 · 어느 격자에 맞췄나) 이 있는지부터 본다** — 이 논문은 식만 있고 γ 가 없어서 W_adh 를 다시 낼 수 없다.
- ③ **흡착 에너지 −2.19 eV (LiGa) 류의 '친Li' 지표는 Li 기준 (고립 원자 대 bcc) 이 안 적혀 있으면 차수 비교만** — 고립 원자 기준이면 bcc Li 응집 에너지 (≈ 1.6 eV · 문헌 통념) 만큼 커 보인다 [추정].
- ④ 대조군 성능을 본문만 보고 옮기지 않는다 — 그림의 맨 Li 흔적이 본문보다 좋다 (§10).

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지)

1. **맨 Li 의 CCD 0.6 과 0.9 mA cm⁻² 수명의 모순** — CCD 0.6 (Fig. S5 · 그 흔적도 ≈ 1.4 까지 단락 없음) 이라면서 같은 셀이 0.9 mA cm⁻² 에서 ≈ 1,340–1,400 h 를 간다 (Fig. 3d [판독]). 본문은 "premature short circuits".
2. **GaI₃@Li CCD 7.5 는 '단락 전류' 가 아니라 '건 최대 전류' 로 보인다** — 마지막 단계에서도 단락이 안 보인다 (Fig. 3c [판독]).
3. **"nearly constant · perfectly overlapping" (in situ EIS)** — 그림의 충전 · 방전 아크가 ≈ 2 배 다르고 (Fig. 3g) R_CT2 는 37 → 155 Ω (Fig. S7) [판독].
4. **DRT 패널 h · i 의 세로축 이름이 그림 제목과 뒤바뀐 것으로 보인다** (Fig. 3h · 3i [판독]).
5. **Fig. 3b 범례 GaI₃@Cu** — 셀 구성 오기로 보인다.
6. **Fig. S11 (LiI/LPSC) 의 열지도 제목 "LPSC/LiGa"** — Fig. 4k 를 다시 쓴 것으로 보인다.
7. **AIMD 대조가 그림에서 안 보인다** — Fig. 4i · 4k 열지도가 사실상 같고 맨 Li 쪽 30 ps 에도 PS₄ 가 남아 있다 (§3-5). 30 ps · 298 K 관측창은 ≈ 0.15 eV 까지다 (§7-1).
8. **Fig. 4b 제목 (표면) ↔ 본문 (벌크 LiI 안)** 이 갈린다.
9. **Fig. 4f 삽입 띠구조는 계면이 아니라 벌크 LiGa** 다.
10. **Fig. 4g 가로축 이름이 뒤집혀 보이고** x = 1 끝점 −0.08 이 셋 다 같다 [추정].
11. **XPS Ga–Li 18.5 eV (본문) ↔ ≈ 17 eV (Fig. 2h)** [판독].
12. **DMT 탄성률** — 얇은 막을 Li 위에서 잰 값 (기판 효과) · 음의 색 막대 (맞춤 인공물) · "mechanical shield" 는 시험 안 함 (덴드라이트 관통 실험 없음).
13. **전전지** — 1 C 유지율은 맨 Li (≈ 84 %) 와 GaI₃@Li (그림 ≈ 85 %) 가 비슷하고 (Fig. 5d) 율 차이도 5 C 에서만 뚜렷하다 (Fig. 5a). 10 C 수명 용량 > 5 C 율 용량 → 적재량이 다른 셀 [추정] · 적재량은 시험별로 안 적음.
14. **Fig. 5g 비교 문헌 31–42 는 Zn 음극 · 레이저 가공 논문** — Li 합금 ASSLB 음극 비교가 아니다 (참고문헌 목록에서 확인).
15. **SI 참고문헌 [1]–[3]** (VASP · PAW · PBE) 이 응용 논문을 가리킨다 — 방법 원전 오인용.
16. **Fig. 2a 상평형도 출처 없음** · Fig. 2b 가로축 "%" 인데 눈금 0–1.
17. **운전 압력 · 온도 · C 율 정의 · 면 용량이 없다** — 대칭 셀 수명을 다른 논문과 견줄 수 없다.

---

## 11. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- "A GaI₃-derived Li–Ga/LiI interphase on Li metal raised the reported critical current density of Li\|Li₅.₅PS₄.₅Cl₁.₅\|Li cells from 0.6 to 7.5 mA cm⁻² (*Small*, 0, e76829 (2026)); the stack pressure and temperature were not reported."
- "PBE calculations in the same study gave band gaps of 4.28 eV (LiI) and 0 eV (LiGa), assigning electronic insulation to LiI and Li accommodation to the Li–Ga alloy." (값 = 문헌 소환값 · 우리 값과 같은 줄 금지)

---

## 12. [미확인] 목록 (본문 10 쪽 + SI 19 쪽 전수에 없음)

- k 점 · 초격자 크기 · 원자 수 · 슬랩 두께 · 진공 · D3 감쇠 꼴 · VASP 판
- AIMD 앙상블 · 열욕 · 시간 간격 · 원자 수 · Fig. S2 온도
- NEB 경로 종류 (공공 · 틈새 · 표면) · 흡착 Li 기준 · 전하 이동 계산법
- γ_A · γ_B (표면 에너지) 값 · 계면 변형률 · 종결
- Fig. 4g 반응 에너지 계산법 · 상 집합
- 운전 압력 · 온도 · C 율 정의 · 시험별 양극 적재량 · 대칭 셀 사이클당 면 용량
- EIS 맞춤 오차 · DRT 정칙화
- AFM 탐침 · 맞춤 모형 상세 · 막 두께

---

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄 · litdb 에 카드 없음 확인)

- [27] S. T. Luo, Z. Y. Wang, X. L. Li, et al., "Growth Of Lithium-Indium Dendrites In All-Solid-State Lithium-Based Batteries With Sulfide Electrolytes," *Nature Communications* 12 (2021): 6968. — 합금 음극도 황화물에서 덴드라이트를 낸다는 반례 · 이 논문의 '합금 = 친Li 균일 석출' 서술과 견줄 것
- [26] H. J. Choi, D. W. Kang, J. W. Park, et al., "In Situ Formed Ag-Li Intermetallic Layer for Stable Cycling of All-Solid-State Lithium Batteries," *Advanced Science* 9 (2022): 2103826. — in situ 합금 층 선례 · Ag/C 갈래와 연결
- [21] Z. X. Wang, Y. Jiang, J. Wu, et al., "Doping Effects Of Metal Cation On Sulfide Solid Electrolyte/Lithium Metal Interface," *Nano Energy* 84 (2021): 105906. — 황화물 \| Li 계면 DFT 선례 (설정 비교용)
- [14] W. Jiang, L. J. Yan, X. M. Zeng, et al., "Adhesive Sulfide Solid Electrolyte Interface for Lithium Metal Batteries," *ACS Applied Materials & Interfaces* 12 (2020): 54876–54883. — 황화물 \| Li 점착 서술의 선례
- [17] C. S. Wu, B. Emley, L. H. Zhao, et al., "Understanding the Chemo-mechanical Function of the Silver–Carbon Interlayer in Sheet-type All-Solid-State Lithium–Metal Batteries," *Nano Letters* 23 (2023): 4415–4422. — Ag–C 인터레이어 화학 · 역학 (우리 Li 금속 음극 절의 빈 칸)

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 서지: 본문 첫 쪽 (저자 · 제목 · *Small* 2026 · 0 · e76829 · DOI 10.1002/smll.76829 · 접수 · 수정 · 승인 날짜) 확인.
- SI §1.6 문단 (DFT 설정) · 식 (1) · (2) 크롭으로 확인 — 식 크롭 두 장은 눈으로 깨끗한지 봤다.
- 본문 p.6 띠틈 · 장벽 · 흡착 · 점착 문단 크롭으로 확인 — 값이 Fig. 4a–d 와 같다.
- 참고문헌 31–42 제목 확인 (Zn · 레이저 가공).
- Fig. S9 는 도구 크롭이 위쪽을 잘라서 다시 잘랐다 (bbox 84, 70, 514, 299 · SI p.14).
- 중복 확인: `litdb/papers/` 에 smll.76829 · GaI3 · Li-Ga/LiI · Pang 2026 없음.
