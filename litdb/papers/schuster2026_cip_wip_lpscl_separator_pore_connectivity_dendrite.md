<!-- digest 표준 양식 확장 (paper-level STANDALONE). ★ = 사용자가 특히 원한 항목. 깊이 · 형식 기준 = korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens.md (같은 재료 · 순수 LPSCl 치밀화 실험 · 계산 없음) ·
     형식 이웃 = yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16.md (같은 날 · 1저자 업로드 · DFT / DEM 분류 표).
     쪽 표기 = **PDF 쪽** (p.1 = ChemRxiv 표지 · p.3 부터 본문 · PDF 쪽 = 원고 인쇄 쪽 + 1 · 예: 인쇄 '9' = p.10).  SI 는 **올라오지 않았다** (본문이 그림 S1–S21 · 주석을 가리킨다 · §12).
     값 표지: [인쇄] = 본문 · 그림 안 글자 · 캡션 · [판독] = 그림에서 읽은 값 (방법 병기 — 축 눈금 화소 보정 + 표지 무게중심, 300 dpi 크롭 `fig_*.png`) ·
     [카드 산술] = 인쇄 · 판독 값으로 이 카드가 계산한 값 (식 병기) · [카드 추론] · [추정] = 이 카드의 해석 · [미확인] = 본문 45 쪽 전수에 없음 (SI 에 있을 수 있음).
     본문은 텍스트 층 (PyMuPDF) 과 300 dpi 렌더 이미지로 다 읽었다. -->
# 상용 Li₆PS₅Cl (d50 5 µm) 분리막을 **등방 가압 (isostatic densification)** — CIP 130–400 MPa (45 분) · WIP 500 MPa (25 · 40 · 80 °C) — 하고 펠릿 (무바인더 · ≈1–2 mm) 과 시트 (PIB 바인더 · ≈100 µm) 의 σ_eff · 상대밀도 · 기공 연결성 (SEM + SliceGAN 3D) · 덴드라이트 CCD 를 잇는다 — 펠릿: σ 1.3 → 3.8 mS/cm · ρ_rel 73 → 85 % · 연결 기공 90 → 55 % · 중앙 기공 0.5 → 0.1 µm · 실패가 '기공 따라 점진 침투' 에서 '파괴 · hard short' 로 (≈80 %) · 시트는 0.25–0.5 mA/cm² 에서 모두 실패 · WIP 고온은 밀도 조금 ↑ · σ ↓ (추가 저항 Ea 0.63 eV) — **DFT 0 · DEM 0 · 연속체 역학 계산 0** (전기 RC 망 2D-EIS 시뮬레이션 하나) — Schuster · Hubl · … · Eckhardt · Janek (ChemRxiv 2026 프리프린트)

> slug `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` · DOI `10.26434/chemrxiv.15013741/v1` · type `experiment (isostatic densification CIP / WIP · porosity · pore connectivity · microstructure SEM segmentation + SliceGAN 3D reconstruction · impedance PEIS / DRT · 2D voxel RC-network impedance simulation · dendrite critical current density · ToF-SIMS — DFT 0 · DEM 0 · MPM / FEM 0)` · PDF `21. Cold and Warm Isostatic Pressing of Li6PS5Cl Separators.pdf` (본문 45 쪽 · SI 미업로드) · digested `2026-12-18` · status ✅ (본문만 — SI 들어오면 §12 를 채운다)
>
> **저자**: **Luca Schuster**∆\* · **Johannes Hubl**∆\* (∆ 공동 1저자 · \* 교신) · René Rekers · Felix Schug · Sahin Cangaz · Pascal Dippell · Daniel Wagner · Johannes Westphal · Anugraha Mohan · Johannes Schubert · Sascha Kremer · Marcus Rohnke · Holger Althues · Christian Heiliger · Anja Bielefeld · Janis K. Eckhardt · **Jürgen Janek**\* — JLU Giessen 물리화학연구소 (IPC) · 재료연구센터 (ZfM) · 이론물리 (ITP) · Fraunhofer IWS Dresden · TU Braunschweig [인쇄 p.1–2] · *ChemRxiv* 프리프린트 **2026-12-10 게시** · **동료 심사 전** · **CC BY-NC-ND 4.0** · 연구비 = BMFTR 과제 (DELFIN 03XP0562D 등) · DFG · **BMW Group** (p.38) · AI 사용 선언 = ChatGPT · DeepL Write (문장 다듬기, p.37) · 참고문헌 76.
> **이웃 카드 (링크만)**: [`korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens`](korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens.md) (이 논문 ref 10 · 순수 LPSCl 치밀화 · 누른 채 μ-CT) · [`dixit2022_isostatic_pressing_ssb_large_scale_manufacturing_review`](dixit2022_isostatic_pressing_ssb_large_scale_manufacturing_review.md) (ref 9 · 등방 가압 리뷰) · [`thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography`](thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography.md) (ref 62 · GPa LPSCl 결정 안정) · [`faka2026_particle_size_consolidation_strain_lpscl`](faka2026_particle_size_consolidation_strain_lpscl.md) (ref 63 · XRD 밀도 · 입경) · [`hayashi2025_wip_temperature_void_xct_wet_process_ncm111_lpscl_cathode`](hayashi2025_wip_temperature_void_xct_wet_process_ncm111_lpscl_cathode.md) (ref 21 · WIP 복합 양극) · [`cho2026_pore_network_homogeneity_powder_compacted_se_separator`](cho2026_pore_network_homogeneity_powder_compacted_se_separator.md) · [`lin2024_solid_electrolyte_pore_arrangement_filament_failure`](lin2024_solid_electrolyte_pore_arrangement_filament_failure.md) (같은 질문 — 기공 배치 ↔ 단락) · [`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`](becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free.md) (같은 1저자 Schuster · 같은 연구실) · [`doux2020_pressure_effects_sulfide_se_jmca`](doux2020_pressure_effects_sulfide_se_jmca.md) (진밀도 분모 묶음).
> **본 그림 · 크롭 (27 장)**: `litdb/figures/schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite/` — 그림 8 (도구 크롭 · fig_4 · fig_8 은 위에 붙은 본문 한 줄을 잘라 다시 자름) · 식 3 (Eq 1–3 · 손 크롭) · 근거 문장 16 (`txt_p*` · 손 크롭) — `figures.json`.  모음 그림 = `schuster2026_…_sheet.png` (저장소 밖).

---

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: POSCO JK Argyrodite_CMP5 Li₆PS₅Cl (d50 5 µm) 을 ⌀10 mm 로 손 예압한 뒤 진공 파우치에 넣어 **CIP 130 · 200 · 267 · 333 · 400 MPa (45 분)** 로 누르면 (기하 밀도 · 분모 = XRD 결정밀도 **1.87 g/cm³**) **ρ_rel 73.5 → 85.1 %** · σ_eff **1.31 → 3.80 mS/cm** [판독 · 끝점 인쇄] 로 오르고, SEM 단면 (24.4 nm 화소) → SliceGAN 3D 재구성으로 본 기공은 **열린 (연결) 기공 → 닫힌 기공** (연결 분율 인쇄 90 → 55 % · 중앙 지름 0.5 → 0.1 µm · 130 / 400 MPa 두 점만) 으로 바뀌며, 그에 맞춰 덴드라이트 실패가 **'기공 따라 점진 침투 (soft · 저항이 서서히 내려감)' → '파괴 뒤 hard short (저항 일정하다가 0)'** 로 바뀐다 (≈80 % · "> 250 MPa") — **바인더 (PIB) 시트는 같은 밀도에서도 0.25–0.5 mA/cm² 에서 모두 실패**, WIP 고온 (80 °C) 은 밀도 조금 ↑ · CCD 3 mA/cm² 이지만 새 저항 (Ea 0.63 eV · 미량 수분 가수분해 추정) 으로 σ ↓.  ⇒ **우리 계획에는 계산 입력이 아니라 '순수 SE 등방 가압의 기공 곡선 (5 점 · 기하 밀도 · 1.87 분모)' 과 '연결 기공 ↔ 실패 기전' 의 정성 근거를 준다.**  DFT · DEM · MPM · FEM 계산은 없다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| ① 순수 LPSCl 의 압력별 기공 · 상대밀도 · 진밀도 분모 | **CIP (등방 · 뺀 뒤 · 연마 뒤) 5 점**: ρ_rel 73.5 · 76.5 · 79.4 · 82.6 · 85.1 % (133 · 200 · 267 · 333 · 400 MPa) → 기공 26.5 · 23.5 · 20.6 · 17.4 · 14.9 % · 300 MPa 보간 ρ 81.0 % (기공 19.0 %) · 측정 = **기하 밀도** (질량 · 지름 · 두께, 원문: *"underestimates the SE density"*) · 분모 = **XRD 격자 → 1.87 g/cm³** (Fig S14 · ref 63) | Fig 3b [판독] · p.10 [인쇄 끝점] · p.31 · §3-2 |
| ② 같은 겉보기 밀도를 랩 표준 분모로 읽으면 | 겉보기 1.374 → 1.591 g/cm³ (= ρ_rel × 1.87) · ÷1.64 → 83.8 → 97.0 % (기공 16.2 → 3.0 % · 300 MPa ≈7.6 %) [카드 산술] — **분모만 바꾼 산술 · 판정 아님** (§7-2) | [카드 산술] |
| ③ 기공 구조 (연결성 · 크기 · 이방성) | 연결 분율 90 → 55 % [인쇄] (그림 3g 판독 ≈0.89 → ≈0.59) · 중앙 지름 0.5 → 0.1 µm · 이방성 (일축 예압 흔적 · 400 MPa 에서 줄지만 남음) · **해상도 경고**: 25 → 50 nm 복셀이면 연결성 · 이방성이 크게 준다 (S4) · *"absolute values … should be interpreted with caution"* | p.10–11 · Fig 3g–h |
| ④ 덴드라이트 실패 ↔ 밀도 | CCD (hard short) ≈1.75 · 1.5 · 1.5 · 2.0 · 3.0 mA/cm² [판독 · 400 MPa 3.0 인쇄] · 셀 하나씩 · 저밀도 = 저항이 처음부터 서서히 감소 (점진 침투) · 고밀도 = 일정 → 급락 (파괴) · 전이 ≈80 % ρ_rel | Fig 5 · p.16–17 |
| ⑤ 일축 ↔ 등방 | 일축 (S7): 밀도 · σ 가 130 MPa 에서 포화 · 높은 압력에서 CCD 감소 (취화 추정) · 수십 µm 기공 — 등방은 *"nearly stress-free compaction"* (저자 해석) | p.16 [인쇄 · 그림은 SI] |
| ⑥ 바인더 시트 | σ ≈0.15 → 0.52 mS/cm · ρ_rel ≈75 → 83 % [판독] (본문 "75 → 85 %") · 펠릿 대비 σ 5–9 배 낮음 [카드 산술] · 전부 0.25 / 0.5 mA/cm² 실패 · 80 °C WIP 뒤 PIB 피브릴 사라지고 취화 | Fig 6 · p.19–22 · p.27 |
| ⑦ 온도 (WIP 500 MPa) | σ ≈4.45 · 4.15 · 3.55 mS/cm · ρ_rel ≈82.5 · 82 · 85.5 % (25 · 40 · 80 °C) [판독] · 새 저항 150 kHz · Ea 0.63 eV (SE 0.39) · XRD 비정질화 없음 · ToF-SIMS 가수분해 조각 조금 ↑ · CCD 2.25 (25 °C) · 3 (80 °C) · ⚠ CIP 와 장치가 달라 밀도 직접 비교 금지 (저자) | Fig 7–8 · p.23–26 |
| ⑦′ Li\|SE 계면 | 등방 0.1 → 75 MPa 에서 R_MF 500 → ≈0 Ω cm² · Eq 1 (단일 접촉점 수축 저항) 띠 아래 · F^−0.5 선형 (고압) | Fig 1 · p.6–8 |
| ⑧ 모델 | **2D 전기 RC 망 EIS 시뮬레이션 (역학 아님)**: SEM 단면 50 × 37.5 µm · 24.42 nm 복셀 · LPSCl = 병렬 RC (σ 3.0 mS/cm · ε 50 ε₀) · 기공 = 순수 축전 (ε₀) · 전극 이상적 → 130 / 400 MPa 임피던스 ≈2 배 차 (a_CPE 0.96 / 0.99) · 절대값은 실험과 안 맞음 (2D · 패시베이션 · 미세 기공 없음) | Fig 4 · p.14–15 · p.34 |
| ⑨ 하중을 뺀 뒤 · 되돌아옴 | **모든 밀도가 뺀 뒤 · 연마 뒤 값** · 누른 채 값 · 되돌아옴 숫자 없음 · 감압 속도만 (CIP 10–20 s · WIP 100 MPa 계단 5 분) | p.31 · [미확인] |

⛔ **한정어 (떼지 말 것)**: ① **등방 (CIP · 파우치 습식 백) · 뺀 뒤 · 연마 뒤** — 우리 일축 · 누른 채와 상태가 다르다 ② 밀도 = **기하 밀도 (과소평가 · 저자 명시)** · 분모 1.87 (XRD) ③ 3D 기공 = **SEM 2D 한 장 → SliceGAN 생성 3D** (실측 3D 아님 · 130 / 400 MPa 두 압력 · 압력당 25 부피) · 해상도 의존 강함 ④ CCD = **압력당 셀 하나** (저자 명시) ⑤ 프리프린트 · SI 없음 — 그림 S1–S21 근거 (일축 비교 S7 · 이방성 S3–S4 · Arrhenius S13 · XRD S14 등) 은 이 카드에서 확인 못 함 ⑥ 시트 바인더 = PIB (원문 이름만 · 함량 [미확인] · 시트 제조는 ref 69 를 가리킴).
⇒ **절대값 전이**: 기공 곡선은 '등방 · 뺀 뒤 · 기하 밀도 · 1.87 분모' 표지와 함께 **문헌 대조 점** 으로만 (랩 표준 10–13 % 옆에 판정 없이) · σ(ρ) 와 '≈80 % 에서 실패 기전 전이' 는 **정성 · 결과 전 대조 항목 후보** · 시뮬레이션 매개변수 (σ 3.0 · ε 50 ε₀) 는 이 논문의 펠릿 σ 3.8 · WIP 4.45 보다 낮아 **입력으로 옮기지 않는다** (§10).

---

## 0-1. ★ DFT / DEM 분류 (사용자 요청 *"dft, dem 잘 분류해서 써줭"*)

| 축 | 이 논문에 있나 | 내용 · 위치 | 우리 쪽 자리 |
|---|---|---|---|
| **DFT** (전자 구조 · AIMD · MLIP) | **없음 (0)** | 원자 척도 계산 없음.  XRD 격자 → 결정밀도 1.87 (실험 · S14) · Ea 0.39 / 0.63 eV 는 **실험 Arrhenius** (S13) — DFT 장벽 아님 | `our_dft_baseline.md` 비교 없음 · SE-DFT 비교표 행 없음 |
| **DEM** (입자 접촉 · 압밀) | **없음 (0)** | 입자 계산 없음.  치밀화는 실험 (CIP / WIP) 으로만 | `our_dem_baseline.md` — **실험 대조 점** (순수 SE 기공 곡선 · σ(ρ)) 으로만 (§7) |
| **MPM / FEM** (연속체 역학) | **없음 (0)** | 응력 · 변형률 · 소성 계산 없음.  기전 문장 (*"nearly stress-free compaction"* · *"overpressurization … embrittlement"*) 은 실험 해석 | 단계 4 (σ_y 맞춤) 의 **표적 아님** (등방 · 뺀 뒤 · 기하 밀도) |
| **전기 수송 미세구조 시뮬레이션** | **있음 (하나)** | 2D 복셀 RC 망 (Eckhardt 2021 · ref 75) · 수송만 · 역학 없음 · 2D | 우리 STEP3 복셀 FV (CONTACT_FREE · CL-81) 와 **같은 부류** — 접촉 저항 항 없음 · 기공 = 절연 (여기선 축전) |
| **영상 → 3D 생성 (데이터 기반)** | **있음** | SliceGAN (ref 38) 768³ 복셀 · Dahari 대표성 (ref 39) · PoreSpy · SNOW 망 · 구조 텐서 (Eq 2–3) | 기공 연산자 (단계 0) 의 '해상도 · 분할' 칸 사례 |
| **실험** | **전부** | CIP / WIP · 기하 밀도 · PEIS · DRT · CCD · SEM (Ar 이온 밀링 −100 °C) · XRD · ToF-SIMS | 대조 점 |

⇒ **분류 결론: DFT 0 · DEM 0 (MPM · FEM 0) · 실험 + 전기 망 시뮬레이션 1** — litdb 에서는 **DEM · MPM 축 (INDEX_DEM · `comparison_vs_ours_DEM.md`)** 의 '압밀 / 기공' (A) · '전달' (B) 절에 실험 대조 점으로 들어가고, SE-DFT 축 (`comparison_vs_ours.md`) 에는 들어가지 않는다.  `INDEX.md` 에는 'LPSCl 펠릿 밀도 · 진밀도 분모' 묶음 한 줄 (분모 1.87 · 기하 밀도) 만.

---

## 0-2. ★ 고른 의도 대조 (1저자 12-18 직접 업로드 · 논문 21)

의도 원문 (1저자 메시지): *"첫번째 논문이고 dft, dem 잘 분류해서 써줭"* · *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘 내가 먹여줄게"*.  후보 표 밖 직접 업로드라 '왜' 칸은 없다 — 프로토콜 정독 질문 (a–n) 을 기준으로 대조.

| 의도 · 질문 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| DFT / DEM 나눠 쓰기 | **채움** | §0-1 — DFT 0 · DEM 0 · MPM / FEM 0 · 전기 망 시뮬 1 · 실험 전부 |
| SI 누락 확인 · 알림 | **채움 (알림 보냄)** | 본문이 그림 S1–S21 · Supplementary Note 1–4 를 가리킨다 (p.35 목록) · 이 카드 근거에 걸리는 것 = **S3 / S4 (기공 · 이방성 · 해상도)** · **S7 (일축 비교)** · **S13 (Arrhenius)** · **S14 (XRD 결정밀도)** · S12 (시트 CCD) · S20–S21 (WIP 기공 · 시트) — §12 |
| a 순수 SE 압력별 기공 | **채움 (등방 · 뺀 뒤)** | Fig 3b 5 점 [판독] · 1.87 분모 · 기하 밀도 |
| b 탈압 되돌아옴 | **없음** | 뺀 뒤 값만 · 감압 속도만 |
| c 항복 · 경도 · 크리프 | **일부 (Li 만)** | Li Vickers 2–8 MPa (Eq 1 띠 가정 · 인용) · Li 크리프 피하려 조립 압착 5 분 < 치밀화 45 분 (p.8) · SE 항복 · 경도 값 없음 |
| d 단단 / 무른 하중 분담 | **없음** | — |
| e 점접촉 법칙의 한계 | **일부 (전기 접촉)** | Eq 1 단일 접촉점 수축 저항 → 실측이 띠 아래 (다중 접촉점) · 저압 F^−1 (ref 36) |
| f MPM 접촉 · 해상도 | **없음** (해상도 교훈만 — 영상 25 ↔ 50 nm) | p.11 |
| g 2D → 3D | **일부** | 2D-EIS 시뮬 vs 3D 실험: *"additional degree of freedom for ion transport in the experimental three-dimensional system"* (p.14) · SliceGAN 2D → 3D 생성 |
| h DEM → FE / MPM 선례 | **없음** | — |
| i 복합 양극 압력별 기공 | **없음** (분리막만) | — |
| j 가압 · 탈압 저자 한계 | **채움** | 기하 밀도 과소평가 · CIP ↔ WIP 밀도 비교 불가 · 셀 하나 · 해상도 의존 · 펠릿 결과를 시트로 옮길 수 없음 |
| k DEM 한계 직접 말함 | **없음** (DEM 안 씀) | — |
| l 소성 · 큰 변형 계산이 어려운 이유 | **없음** | — |
| m 받아들일 통찰 | **채움** | §9 |
| n 참고문헌 후보 | **채움** | §13 |

⇒ **의도 대조 결과: 채움 (분류 · SI 알림) · 정독 질문은 a · j · m · n 채움, c · e · g 일부, 나머지 없음** — 실험 논문이라 계산 쪽 질문 (d · f · h · k · l) 은 비어 있다.

---

## 1. 한 줄 요약
등방 가압 (CIP 130–400 MPa · WIP 500 MPa 25–80 °C) 한 Li₆PS₅Cl 분리막에서 **밀도 → 기공 연결성 → σ_eff · 덴드라이트 실패 기전** 의 사슬을 실험 (기하 밀도 · PEIS · CCD · SEM + SliceGAN) 과 2D 전기 망 시뮬레이션으로 보이고, 같은 사슬이 **바인더 시트에서는 끊긴다** (PIB 가 입자 사이 저항 · 약한 길) 고 결론 — 계산 역학 없음.

## 2. 메타
- 종류: 실험 + 미세구조 분해 전기 망 시뮬레이션 (2D) · 프리프린트 (ChemRxiv · 동료 심사 전 · 2026-12-10 게시).
- 재료: Li₆PS₅Cl (POSCO JK Solid Solution · Argyrodite_CMP5 · d50 5 µm) · 시트 = 같은 SE + PIB 바인더 (ref 69 방법).
- 장치: CIP = 자체 등방 프레스 (Δp ≤ 10 MPa) · WIP = Quintus MIB 실험실 배터리 프레스 · 셀 = 자체 케이스 + 스프링 틀 15 MPa.
- 기법: 기하 밀도 · PEIS (10 mV · 3 / 7 MHz → 100 mHz · RelaxIS 3) · DRT (시트만) · CCD (계단 0.25 mA/cm² · 1.5 mAh/cm² 석출 · 0.1 mA/cm² 박리 · 단계마다 PEIS) · Ar 이온 밀링 (−100 °C · 6 kV) + 진공 전달 SEM (5 kV · 24.4 nm 화소 · 50 µm 시야 이어 붙임) · 분할 → SliceGAN 3D · PoreSpy (local thickness · SNOW) · 구조 텐서 · XRD (LaB₆ 기준) · ToF-SIMS (Bi₃⁺ 30 keV).
- 같은 연구실 이웃: Eckhardt (RC 망 모델 · ref 24 · 75) · Kremer (SEI 임피던스 · ref 27) · Schubert (파우치 ↔ 프레스 셀 · ref 69) · Becker (같은 1저자 Schuster · `becker2026_…`).

## 3. 핵심 수치 (★ 전부 쪽 · 표지 병기)

### 3-1. 재료 · 공정 · 측정 상수 (p.30–34)
| 항목 | 값 | 표지 · 쪽 |
|---|---|---|
| SE | Li₆PS₅Cl · Argyrodite_CMP5 · d50 = 5 µm | [인쇄] p.31 |
| 펠릿 성형 | ⌀10 mm 다이 손 예압 → 진공 파우치 → 등방 (WIP 은 파우치 세 겹) | [인쇄] p.31 |
| CIP | 130–400 MPa (Δp ≤ 10 MPa) · 45 분 · 가압 1 분 (손) · 감압 10–20 s | [인쇄] p.31 · `txt_p31_cip_wip_conditions.png` |
| WIP | 500 MPa · 25 · 40 · 80 °C · 25 분 램프 + 30 분 유지 · ≈100 MPa 계단 감압 5 분 · 펠릿 · 시트 각 3 개 | [인쇄] p.31 |
| 밀도 | 기하 (질량 · 지름 · 두께 · Δm 0.1 mg · Δh 10⁻⁴ cm · Δd 10⁻³ cm) · SiC P1500 연마 뒤 · 시트 = ⌀12 mm 디스크 3 장 | [인쇄] p.31 |
| 이론 밀도 | **1.87 g/cm³** (XRD 격자상수 · S14 · ref 63 과 일치) · *"Geometrical density underestimates the SE density"* | [인쇄] p.31 · `txt_p31_density_method_187.png` |
| 두께 | 펠릿 *"about 1 mm or above"* (p.19) ↔ *"≈ 2 mm"* (p.21) · 시트 ≈100 µm | [인쇄] — 두 곳이 다르다 (§10) |
| Li 전극 | 막대에서 잘라 표면 벗김 · 파우치 사이 손 압착 ≈100 µm · ⌀6 mm · 조립 = 등방 130 MPa 5 분 | [인쇄] p.31 |
| 셀 운전 | 15 MPa 스프링 틀 · 25 °C ≥ 2 h 안정화 | [인쇄] p.32 |
| 3D 재구성 | 분할 (임계 + 모폴로지 닫기) · Dahari 대표성 95 % 신뢰 · 부피 분율 흔들림 ≤ 5 % · SliceGAN **768³** 복셀 · 압력당 25 부피 (FA · 퍼콜레이션) · 연결망은 부피 하나 | [인쇄] p.33–34 · `txt_p33_reconstruction.png` |
| 2D-EIS 시뮬 | SEM 50 × 37.5 µm · 24.42 nm (→ 2048 × 1536 복셀 [카드 산술]) · LPSCl 병렬 RC σ **3.0 mS/cm** · ε **50 ε₀** · 기공 ε₀ (순수 C) · 전극 이상 가역 · 저주파 확산 무시 · 100 GHz → 0.1 Hz | [인쇄] p.10 · p.34 · `txt_p34_sim_params.png` |

### 3-2. ★ 펠릿 CIP — σ_eff · ρ_rel (Fig 3b) [판독]
판독법: `fig_3.png` (300 dpi) — x 축 100 MPa = 화소 1369 · 400 MPa = 1708 · y 틀 위 105 (σ 5 / ρ 100) · 아래 502 (σ 0 / ρ 70) · 붉은 (σ) · 푸른 (ρ) 표지 무게중심.

| p_iso (MPa) | σ_eff (mS/cm) | ρ_rel (%) | 기공 = 100 − ρ_rel (%) [카드 산술] | 1/σ (Ω cm) [카드 산술] |
|---|---|---|---|---|
| ≈133 | 1.31 [판독] | 73.5 [판독] | 26.5 | 763 |
| ≈200 | 1.92 [판독] | 76.5 [판독] | 23.5 | 521 |
| ≈267 | 2.25 [판독] | 79.4 [판독] | 20.6 | 444 |
| ≈333 | 3.39 [판독] | 82.6 [판독] | 17.4 | 295 |
| ≈400 | 3.80 [판독 · 인쇄 3.8] | 85.1 [판독 · 인쇄 85] | 14.9 | 263 |
- 인쇄 끝점: *"σ … increases from 1.3 mS cm⁻¹ to 3.8 mS cm⁻¹ while the relative density increases from 73 % to 85 %"* (p.10 · `txt_p10_sigma_density_pellet.png`) — 판독과 일치.
- σ 는 **전극–SE 지름 비 수축 보정** (ref 32) 을 한 값 (*"To avoid overestimation"*, p.9) · R_UHF + R_HF 에서 (offset + 5–7 MHz 반원).  고주파 저항 ≈400 Ω cm (130 MPa) → < 50 Ω cm (400 MPa) [인쇄 p.9].
- [카드 산술] 선형 맞춤 σ = 0.2206·ρ_rel − 14.98 (R² 0.974) → σ = 0 절편 ρ_rel ≈ 67.9 % · 저자: *"ionic conductivity increases approximately linearly with relative density"* (p.18).
- [카드 산술] 300 MPa 보간: ρ_rel 81.0 % · 기공 19.0 % · σ 2.82 mS/cm.
- [카드 산술] Heckel 꼴 ln[1/(1 − D)] vs P (5 점 · D = ρ_rel): K = 2.18 × 10⁻³ MPa⁻¹ → **P_y ≈ 459 MPa** · A = 1.02 · R² 0.995 — ⚠ 등방 · 뺀 뒤 · 기하 밀도 · 한 장치 5 점 (130 MPa 부터) · 일축 다이 · 누른 채 Heckel (우리 DEM 138 MPa · lee2025) 과 같은 양 아님 (§7-1).
- [카드 산술] σ 3.80 (85 %) 는 시뮬레이션의 벌크 σ_LPSCl 3.0 · Fig 1 띠 가정 3 mS/cm 보다 크다 → 그 3.0 은 이 논문 안에서 '벌크 상한' 이 아니다 (§10).

### 3-3. ★ 기공 구조 — 130 ↔ 400 MPa (Fig 3c–h · p.10–11)
| 양 | 130 MPa | 400 MPa | 표지 |
|---|---|---|---|
| 연결 기공 분율 | 90 % | 55 % | [인쇄 p.10] |
| 같은 양 (Fig 3g 상자 그림) | ≈0.89–0.90 | ≈0.585 | [판독 · 눈금 눈대중] — **인쇄 55 % 와 ≈4 %p 어긋남** |
| 중앙 기공 지름 | 0.5 µm | 0.1 µm | [인쇄 p.10] |
| 누적 분율 (Fig 3h) 끝 | ≈0.86 (≈1.2 µm 까지 · ≈0.9 µm 부터 거의 평탄) | ≈0.92 (≈0.28 µm 까지 · ≈0.2 µm 부터 거의 평탄) | [판독] — 1 에 닿지 않는다 (정규화 정의 [미확인]) · 검수 12-18: 두 압력 값이 뒤바뀌어 있던 것을 고침 |
| 이웃 기공 수 · 군집 부피 | ↓ | — | S3b · S3c (SI) |
| 이방성 (FA) | 뚜렷 | 줄지만 남음 | S3a (SI) · 일축 예압 기원 (저자 해석) |
- 문장: *"After densification at 130 MPa, highly connected pore clusters percolate through the microstructure, whereas after densification at 400 MPa the connected pore fraction decreases from 90% to 55%"* (p.10 · `txt_p10_pore_connectivity_90_55.png`).
- ★ 해상도: *"Increasing the voxel size from 25 to 50 nm significantly reduces apparent pore connectivity (Figure S4a-c) and structural anisotropy (Figure S4d) … absolute values from the reconstructed models should be interpreted with caution"* (p.11 · `txt_p11_resolution_caution.png`).
- [카드 산술] 3D 기공 부피 분율 (재구성) 은 본문에 숫자로 없다 → 기하 밀도 기공 (26.5 / 14.9 %) 과 영상 기공을 대조할 수 없다 [미확인 · S3?].

### 3-4. ★ CCD · 실패 기전 (Fig 5 · p.16–18)
판독법: `fig_5.png` (a) 표지 무게중심 · 눈금 보정.
| p_iso (MPa) | CCD (hard short, mA/cm²) | 5c 저항 거동 |
|---|---|---|
| ≈133 | ≈1.75 [판독] | 처음부터 서서히 감소 · *"decreases significantly at 1.75 mA cm⁻² but does not reach 0 Ω cm"* (p.17) |
| ≈200 | ≈1.5 [판독] | 서서히 감소 |
| ≈267 | ≈1.5 [판독] | 일정 → 급락 |
| ≈333 | ≈2.0 [판독] | 일정 → 급락 |
| ≈400 | **3.0** [인쇄 p.17 · 캡션] | 일정 → 급락 (*"hard short"*) |
- 저자 결론: *"CCD increases with densification pressure above 300 MPa"* (p.16) · *"As a transition from gradual to sudden failure is observed at densification pressures above 250 MPa, a transition from lithium penetration through percolating pores to brittle fracture mechanics is expected at relative densities exceeding 80 %"* (p.17 · `txt_p17_ccd_transition_80pct.png`) · Fig 5d 표지 = '≤ 200 MPa / > 200 MPa'.
- 저자 한정: *"CCD measurements were performed with the primary aim to explore the correlation … for an individual cell at each densification pressure"* (p.16) — 반복 없음.
- 일축 비교 (S7 · SI): 일축은 130 MPa 에서 밀도 · σ 포화 · 고압에서 CCD 감소 · 단면에 수십 µm 기공 → *"embrittlement at higher pressures is assumed"* · 등방은 *"nearly stress-free compaction, enabling high pressures with reduced risk of overpressurization"* (p.16 · `txt_p16_overpressurization.png` — 12-18 검수에서 단락 전체로 다시 자름).

### 3-5. 바인더 시트 (Fig 6 · p.19–22) [판독]
판독법: `fig_6.png` (b) — 왼축 σ 0.6 (y≈85) → 0 (y≈481) · 오른축 ρ 100 → 70 · 붉은 표지 무게중심 · 푸른 표지는 오차 막대 때문에 중심 판독이 흔들린다 (±1 %p).
| p_iso (MPa) | σ_eff (mS/cm) | ρ_rel (%) | 펠릿 σ / 시트 σ [카드 산술] |
|---|---|---|---|
| ≈133 | 0.15 [판독] | ≈75.1 [판독] | 8.7 |
| ≈200 | 0.28 [판독] | ≈78.9 [판독] | 6.8 |
| ≈267 | 0.42 [판독] | ≈82.7 [판독] | 5.4 |
| ≈333 | 0.48 [판독] | ≈82.1 [판독] | 7.1 |
| ≈400 | 0.52 [판독] | ≈83.1 [판독] | 7.3 |
- 본문: *"while relative density increases from 75 % at 130 MPa to 85 % at 400 MPa, all separators fail at either the first or second current load applied (0.25 or 0.5 mA cm⁻²)"* (p.20 · `txt_p20_sheet_failure.png`) — **그림은 ≈83 %** (어긋남 · §10).
- DRT: 1 MHz 봉우리 + 100 kHz–1 MHz 추가 과정 (S9) · 바인더 바꾸면 고주파 저항 변화 (S8) · InLens 에 PIB 막 (Fig 6e) · 분할 안 함 (바인더 대비 낮음).
- 저자 해석: 바인더가 입자 사이 층 → 계면 저항 · 약한 길 · *"particles are primarily bonded to the binder rather than directly to each other"* · 바인더가 탄성으로 부피 변위를 일부 상쇄할 수 있다 (ref 57) (p.19).

### 3-6. WIP 500 MPa (Fig 7–8 · p.23–28) [판독]
| ϑ_iso | σ_eff (mS/cm) | ρ_rel (%) | CCD (mA/cm²) |
|---|---|---|---|
| 25 °C | ≈4.45 [판독] | ≈82.5 [판독] | **2.25** [인쇄] |
| 40 °C | ≈4.15 [판독] | ≈82 [판독] | — |
| 80 °C | ≈3.55 [판독] (오차 막대 ≈2.6–4.45) | ≈85.5 [판독] | **3** [인쇄] |
- 판독법: `fig_7.png` (b) 눈금 눈대중 (축 0–5 mS/cm · 75–100 %) — ±0.1 mS/cm · ±0.5 %p.
- 새 과정 ≈150 kHz · *"Arrhenius plots … reveal an activation energy of E_a = 0.63 eV, significantly higher than that of the intrinsic SE conduction mechanism (E_a,SE = 0.39 eV)"* (p.23 · `txt_p23_activation_energy.png`) · XRD 비정질화 없음 (`txt_p23_no_amorphization.png`) · ToF-SIMS P₂OH⁻ · PS₂O⁻ · PSOH⁻ 80 °C 에서 조금 ↑ · 인산염 · 다황화물 차이 없음 · XPS 변화 없음 (S17) → *"partial hydrolyzation … with a trace moisture"* (저자 추정 · 파우치 진공 건조 1 주 이상에도).
- 기공: 대부분 < 0.5 µm (S20e) · 연결성 · 군집 부피 조금 ↓ — 재구성 불확도 안 (저자).
- ⚠ *"relative densities obtained by CIP and WIP cannot be directly compared"* (p.23) — WIP 25 °C σ ≈4.45 (ρ ≈82.5 %) [판독] > CIP 400 MPa σ 3.80 (85.1 %) [판독] 의 역전은 장치 · 시료 차이로 읽는다 [카드 추론].
- 시트 WIP: 80 °C 에서 PIB 피브릴 사라짐 · 조립 중 취화 (S21) · HNBR 시트는 취화 없음 (ref 18 인용).

### 3-7. Li|SE 계면 (Fig 1 · p.6–8)
- 등방 0.1 → 75 MPa: R_MF 500 → ≈0 Ω cm² · 오프셋 · MHz 반원은 그대로 [인쇄 p.6] · R_CT < 1 Ω cm² (인용).
- Eq 1 (`eq_1_constriction_resistance.png`): R_int = 1/(2σ_Li⁺) · √(π H_Li / F) — 단일 원형 접촉 · 강체 SE · SE 전도만 (ref 32 Slade).  띠 = σ 3 mS/cm · H_Li 2–8 MPa [인쇄 캡션].
- Fig 1b [판독]: 점 x = F^−0.5 ≈0.022 · 0.030 · 0.042 · 0.060 N^−0.5 · R ≈12 · 28 · 58 · 100 Ω cm² · 파선 맞춤은 x ≈0.016 에서 R = 0 (원점을 지나지 않음) · 띠 x = 0.06 에서 ≈177–333 Ω cm².
- [카드 산술] F = p × Li ⌀6 mm 면적 (0.283 cm²) 이면 점 x 는 ≈73 · 39 · 20 · 10 MPa 에 해당 (75 MPa → x 0.0217 ✓) · 같은 면적으로 Eq 1 을 Ω cm² 로 바꾸면 x = 0.06 에서 71–142 Ω cm² → 그림 띠 (≈177–333) 가 ≈2.3 배 높다 · ⌀10 mm 면적이면 197–394 (≈0.85–1.2 배) — **띠의 면적 정규화 정의 [미확인]**.
- 저자 한정: F^−0.5 는 고압에서만 · 저압은 F^−1 (ref 36) · SEI 저항 증가는 몇 분 사이 안 보임 → *"constriction resistance to negligible values above approximately 75 MPa"* (p.29 · `txt_p29_constriction_75mpa.png`).

### 3-8. 2D-EIS 시뮬레이션 (Fig 4 · p.13–15)
- 저주파 (0.1 Hz) 전류 지도: 130 MPa = 기공에 막힌 큰 입자 (파란) · 접촉점에 전류 몰림 (빨강) · 400 MPa = i₀,hom 에 가까움.  고주파에서는 기공 변위 전류로 덜 막힘 (S5).
- Fig 4d [판독]: 실수축 절편 130 MPa ≈770 · 400 MPa ≈400 arb. u. → 비 **1.93** [카드 산술] (캡션 *"twofold"*) · 실험 σ 비 3.80 / 1.31 = **2.90** [카드 산술] → 2D 시뮬이 변화 폭을 ≈2/3 만 낸다.  a_CPE 0.96 (130) · 0.99 (400) [인쇄 p.14].
- 저자 한정: 절대값 불일치 — 3D 자유도 · 패시베이션 층 · 미세 기공 없음 (p.14–15 · `txt_p15_sim_limits.png` — 12-18 검수에서 단락 끝까지 다시 자름) · 기공 이완 시간 대부분이 벌크보다 짧고 범위 밖 · 온도로 둘을 가를 수 없다 (S6).

### 3-9. 인쇄값끼리 · 그림과 어긋남 (원문 비판 — §10 에 다시)
1. 연결 기공 400 MPa: 본문 55 % [인쇄] ↔ Fig 3g ≈0.585 [판독].
2. 시트 ρ_rel 400 MPa: 본문 85 % [인쇄] ↔ Fig 6b ≈83 % [판독].
3. CCD 정의: Fig 5a = *"onset of hard short circuits"* 인데 130 MPa 셀은 *"does not reach 0 Ω cm"* (p.17) — 1.75 의 근거 [미확인].
4. 전이 압력: 'CCD 증가 > 300 MPa' (p.16) · '전이 > 250 MPa' (p.17) · Fig 5d '> 200 MPa' · CCD 는 200 · 267 MPa (≈1.5) < 130 MPa (≈1.75) [판독 Fig 5a] 로 단조 아님.
5. 펠릿 두께 ≈1 mm (p.19) ↔ ≈2 mm (p.21).
6. 시뮬 σ_LPSCl 3.0 [인쇄] < 실측 σ_eff 3.80 (CIP · [판독] · 인쇄 3.8) · ≈4.45 (WIP 25 °C · [판독]).
8. '굴곡도 (tortuosity) 감소' 는 초록 · 결론의 핵심 낱말인데 본문에 굴곡도 숫자 · 계산이 없다 (정성 해석).
9. 서론은 시트로 옮기는 일을 *"in future work"* 라 하면서 같은 원고에서 첫 시트 결과를 낸다 — 시트 절은 예비 결과로 읽는다.
10. 표기: 'W cm' (= Ω cm 글꼴 깨짐 · p.6 · p.9 · p.17) · *"whetherthe"* (p.20) · *"PTFE is reaction"* (p.21) · *"Dahari et el."* (p.10).

### 3-10. ★ 결과 — 절별 상세 (원문 절 순서 · PDF 쪽)
원문 '결과 및 논의' 는 소제목 여섯 개다.  절마다 [무엇을 보였나 → 근거 그림 · 값 → 저자 해석 → 이 카드의 한 줄].

**서론 (p.4–6) — 문제 설정**
- 저자 전제 (인용 11–13): σ_eff 와 ρ_rel 은 고밀도에서 선형, **70 % 아래에서는 지수적으로 떨어진다** · 덴드라이트 저항은 이론밀도 가까이가 필요 · 전체 기공보다 **기공 크기 · 연결성** 이 중요 (ref 14).
- 일축 냉간 가압은 보통 < 90 % · 퍼콜레이션 기공 · 불균일 압력의 내부 변형 → 취화 · 파괴 위험 (ref 12 · 13 · 19 · 20) · 300 °C 이상 일축 가압은 > 99 % 이지만 작은 펠릿만.
- 목표: 무바인더 펠릿에서 압력 의존 관계를 먼저 세우고 → 시트로 옮겨 본다 (*"in future work"* 라고 적지만 이 원고 안에서도 시트를 한다).
- 이 카드: 이 논문 펠릿 선형 맞춤의 σ = 0 절편 ρ_rel ≈67.9 % [카드 산술] 는 저자 전제 '70 % 아래 지수 감소' 와 같은 자리 — 73.5 % 가 최저 점이라 그 아래는 이 논문이 보이지 않는다.

**절 1 · Li 음극 계면 저항 (p.6–8 · Fig 1)**
- 보인 것: 같은 대칭 셀을 0.1 → 75 MPa 로 차례로 등방 가압 · 상압 PEIS → 중주파 저항 500 → ≈0 Ω cm² · 오프셋 · MHz 반원은 그대로 (= SE 몫은 변하지 않음).
- 근거: Fig 1b — R_MF 를 **둘로 나눈 값** (계면 둘) vs F^−0.5 · 오차 막대 = 압력계 불확도 (F) · 독립 셀 두 개 차이 (R) [인쇄 캡션 p.8] · 점 판독 §3-7.
- 저자 해석: Eq 1 (단일 접촉점 · 강체 SE) 보다 *"slightly below"* — 실제는 여러 접촉점에 흐름이 나뉘어서 · SEI 저항 증가는 분 단위 사이 안 보임.
- 이 카드: 띠의 면적 정의가 인쇄 매개변수로 재현되지 않는다 [카드 산술 · §3-7] · 이 절의 역할은 '조립 130 MPa 면 계면 몫은 무시' 를 세우는 것 → 뒤 절의 σ 는 SE 만의 값.

**절 2 · 등방 가압 압력이 SE 치밀화에 주는 영향 (p.8–15 · Fig 2–4)**
- 보인 것: (가) σ_eff · ρ_rel 이 함께 오름 (5 점 · §3-2) (나) 130 ↔ 400 MPa 미세구조 — 연결 → 닫힌 기공 · 중앙 지름 0.5 → 0.1 µm · 이방성 감소 (§3-3) (다) 2D 시뮬 — 기공이 전류를 막고 접촉점에 몰리게 함 · 임피던스 ≈2 배 (§3-8).
- 근거: Fig 3b [판독] · Fig 3g–h [판독 · 인쇄] · Fig 4d [판독] · 저온 측정 (S6) 에서 저항 기여 하나뿐 (벌크 · 입계 겹침).
- 저자 해석: 접촉이 늘어 **전도에 참여하는 부피가 늘 뿐** 벌크 · 입계 비저항은 그대로 (p.9) · 남은 기공이 굴곡도 (tortuosity) 를 키운다.
- 이 카드: 굴곡도는 **숫자로 계산하지 않았다** (본문 · 결론 모두 정성 낱말) [카드 추론 · 본문 전수 검색] · 2D 시뮬이 실험 변화 비 2.90 중 1.93 만 낸다 [카드 산술].

**절 3 · 미세구조가 덴드라이트 억제에 주는 영향 (p.16–18 · Fig 5)**
- 보인 것: CCD (hard short) vs 압력 · 400 MPa 3.0 mA/cm² [인쇄] · 나머지 [판독] · 단계별 R_SE — 저압 = 처음부터 서서히 감소 · 고압 = 일정하다 급락.
- 근거: Fig 5a [판독] · 5c (곡선 모양) · 셀 하나씩 (p.16) · 일축 대조 (S7 · SI).
- 저자 해석: 저밀도 = Li 가 연결 기공을 따라 점진 침투 · 고밀도 = 입자 결합 · 강성 ↑ + 닫힌 기공 → 파괴로 hard short · 전이 ≈80 % · 일축은 과가압 취화 (S7).
- 이 카드: 전이 압력 표현이 셋 (200 · 250 · 300 MPa) · 130 MPa 의 1.75 가 hard short 인지 불분명 · '밀도 ↑ → CCD ↑' 은 위 두 점 (2.0 · 3.0) 에 기댄다 (§3-9 · §10 ②).

**절 4 · 등방 가압이 시트형 분리막에 주는 영향 (p.19–22 · Fig 6)**
- 보인 것: σ_eff ≈0.15 → 0.52 mS/cm · ρ_rel ≈75 → 83 % [판독] · 모든 시트 0.25 / 0.5 mA/cm² 에서 실패 (S12) · DRT 추가 과정 (100 kHz–1 MHz) · InLens 에 PIB 막.
- 저자 해석: 입자가 서로가 아니라 **바인더에** 붙는다 → 입자 사이 저항 · 약한 길 · Li 가 바인더 없는 계면으로만 지나 굴곡도 ↑ · 바인더 탄성이 압밀을 일부 상쇄할 수 있음 · 같은 불안정이 HNBR 바인더에서도 보고됨 (ref 58).
- 이 카드: 시트 두께 (≈100 µm) 가 펠릿 (1–2 mm) 보다 훨씬 얇아 CCD 직접 비교는 어렵다고 저자도 적는다 (p.19 · p.21) · 바인더 함량 [미확인].

**절 5 · 온간 등방 가압 — 펠릿 (p.23–27 · Fig 7–8)**
- 보인 것: 500 MPa · 25 / 40 / 80 °C · σ ≈4.45 / 4.15 / 3.55 mS/cm · ρ_rel ≈82.5 / 82 / 85.5 % [판독] · 새 저항 ≈150 kHz (Ea 0.63 eV · SE 0.39 eV · S13) · XRD 비정질화 없음 (S14) · ToF-SIMS 가수분해 조각 조금 ↑ · 인산염 · 다황화물 · XPS 변화 없음 · 기공 대부분 < 0.5 µm · CCD 2.25 (25 °C) → 3 (80 °C).
- 저자 해석: 고온은 밀도를 조금 더 올리지만 기공 모양은 거의 그대로 · 잔류 미량 수분에 의한 부분 가수분해가 새 저항 (추정) · CIP 와 WIP 의 밀도는 직접 비교 금지.
- 이 카드: 80 °C σ 의 오차 막대가 ≈2.6–4.45 로 넓어 25 → 80 °C σ 감소는 한 시료 묶음 (3 개) 의 퍼짐 안일 수 있다 [판독 · 카드 추론].

**절 6 · 온간 등방 가압 — 시트 (p.27–28 · S21)**
- 보인 것: 고온에서 PIB 피브릴 사라짐 · 조립 때 취화 · σ · 밀도 표 (S21b — SI) · HNBR 시트는 취화 없음 (ref 18).
- 이 카드: 값은 전부 SI 에 있다 [미확인].

**결론 (p.29–30)**
- 저자 결론 네 줄: ① 계면 수축 저항은 ≈75 MPa 위에서 무시 ② 압력 ↑ → 연결 기공망이 닫힌 기공으로 · 굴곡도 ↓ · σ ↑ · 실패 기전 변경 ③ 무바인더 관계는 시트로 그대로 옮겨지지 않는다 — 바인더 · 바인더|SE 상호작용 최적화가 필요 ④ WIP 고온은 이득이 작고 잔류 반응종 · 바인더 열안정이 제약.
- 다음 일 (저자): 압력을 더 올리기보다 입자 사이 · 바인더|입자 계면 최적화 · 열안정 바인더 · 잔류 반응종 관리.

## 4. ★ 방법 — 장치 · 측정 사슬 · 해석

### 4-1. 측정 사슬 (Fig 2 · p.8)
SE 등방 치밀화 (130–400 MPa) → 연마 · 기하 밀도 → Li 붙여 **조립 등방 130 MPa** (5 분 · 치밀화보다 짧게 · Li 크리프에 의한 추가 치밀화 최소화) → 15 MPa · PEIS (상압) · CCD → (130 · 400 MPa 만) 파단 · Ar 이온 밀링 · SEM 대면적 → 분할 → SliceGAN 3D · 2D-EIS 시뮬.
- ⚠ 130 MPa 펠릿은 조립 때 130 MPa 를 한 번 더 받는다 (5 분) — 저자 언급 없음 [카드 추론].

### 4-2. 해석 사슬
| 무엇 | 방법 | 표지 |
|---|---|---|
| σ_eff | 등가 회로 R + (R‖CPE) × 2 (계면 R-CPE 는 조립압 충분 → 뺌) · R_UHF + R_HF · 두께 · 면적 정규화 · 지름 비 수축 보정 | [인쇄] p.8–9 |
| 시트 σ | DRT (λ 10⁻² · RBF 0.5 · 1 차 미분 정칙화 · 직렬 인덕턴스) → 고주파 과정 중 가장 큰 저항 | [인쇄] p.19 · p.32 |
| 기공 크기 | PoreSpy local thickness | [인쇄] p.33 |
| 연결성 | SNOW → regions_to_network → network 분석 | [인쇄] p.33 |
| 이방성 | 구조 텐서 (Gaussian σ 1) Eq 2 → 고유값 → FA Eq 3 (`eq_2_structure_tensor.png` · `eq_3_fractional_anisotropy.png`) | [인쇄] p.32–33 |
| 맞춘 값 | 등가 회로 매개변수 · DRT · (시뮬은 맞춤 없음 — 문헌 매개변수) | [인쇄] |

### 4-3. ★ 입자 처리 · DEM 한계 · 소성 · 차원 · 탈압
- **(i) DEM 한계 진술 = 말 없음** — 입자 계산을 쓰지 않는다.
- **(ii) 소성 · 큰 변형을 계산에 넣는 어려움 = 논의 없음** — 치밀화는 측정만.  기전 낱말: *"overpressurization, leading to embrittlement and facilitating fracture"* (일축 · ref 48 인용) · *"nearly stress-free compaction"* (등방) · *"stronger interparticle bonding increases SE mechanical strength and stiffness"* (p.17) — 모두 실험 해석이고 응력 · 변형률 값은 없다.  Li 쪽만 '소성 변형으로 SE 에 맞춘다' 는 통념을 적고 *"partial deformation of LPSCl may be considered"* (p.7).
- **(iii) 차원**: 실험 3D (재구성은 2D 한 장 → 생성 3D) · 시뮬 **2D** — *"Besides the additional degree of freedom for ion transport in the experimental three-dimensional system …"* (p.14) 가 2D 시뮬 절대값 불일치의 첫 이유.  [카드 산술] 2D 가 변화 비를 1.93 (실험 2.90) 으로 낮게 낸다.
- **(iv) 탈압**: CIP 10–20 s · WIP ≈100 MPa 계단 5 분 · 모든 값은 뺀 뒤 · 되돌아옴 (두께 · 밀도) 숫자 없음.

### 4-4. 기법 미니 용어집
- **CIP / WIP**: 냉간 / 온간 등방 가압 — 유체 (습식 백) 로 사방에서 같은 압력.  WIP = 가열 유체.
- **CCD**: 임계 전류 밀도 — 단락이 나는 최소 전류.  이 논문은 **hard short** (전압 ≈0 V · 저항 0) 를 기준으로 삼고 단계마다 PEIS 로 soft short (저항 서서히 감소) 를 본다.
- **SliceGAN**: 2D 단면 한 장으로 학습해 통계가 같은 3D 부피를 생성하는 GAN (ref 38).
- **FA (fractional anisotropy)**: 구조 텐서 고유값 퍼짐 (0 = 등방 · 1 = 한 방향).
- **i₀,hom**: 기공 없는 균질 SE 의 전류 밀도 (지도 색의 기준).

## 5. Figure set ★
| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 (a · b) | Li\|LPSCl\|Li 조립 등방 0.1 → 75 MPa Nyquist · R_MF vs F^−0.5 + Eq 1 띠 (`fig_1.png`) | 계면 수축 저항 ↔ 접촉 압력 (접촉망 Holm 1/(2σa) 와 같은 꼴의 실측 사례) |
| 2 | 실험 흐름 (치밀화 → 조립 130 MPa → 전기 → 단면) | 측정 상태 (뺀 뒤 · 재조립) 표지 근거 |
| 3a–b | ★ 펠릿 Nyquist · **σ_eff · ρ_rel vs p_iso** 5 점 | ★ 순수 SE 등방 기공 곡선 · σ(ρ) — 대조 점 |
| 3c–f | 130 / 400 MPa SEM 단면 + SliceGAN 3D (가장 큰 연결 기공 군집 빨강) | 열린 → 닫힌 기공 정성 그림 |
| 3g–h | ★ 연결 기공 분율 상자 그림 · 기공 크기 분포 | 기공 연산자 (단계 0) · 연결성 관측량 사례 |
| 4 | 2D-EIS 시뮬 전류 지도 · 확대 · 시뮬 Nyquist | STEP3 복셀 수송과 같은 부류 (CONTACT_FREE) |
| 5 | ★ CCD vs p_iso · 400 MPa 전압 곡선 · R_SE vs i · 실패 기전 그림 | 연결 기공 ↔ 실패 기전 (정성) |
| 6 | 시트 Nyquist · σ · ρ_rel · SEM · InLens 바인더 · 바인더 그림 | 바인더 상의 영향 (STEP3 PTFE 상 해석 옆) |
| 7 | WIP 25 / 40 / 80 °C Nyquist · σ · ρ_rel · ToF-SIMS | 온도 축 (우리 계획 밖) |
| 8 | WIP 3D 재구성 · R_SE vs i (2.25 · 3 mA/cm²) | — |

## 6. Post-processing ★
- **무엇을 (원문)**: 기하 밀도 → ρ_rel (1.87) · PEIS → R → σ (보정) · DRT (시트) · CCD + 단계 PEIS → R_SE(i) · SEM → 분할 → SliceGAN → PoreSpy · SNOW · 구조 텐서 · RC 망 시뮬 → 전류 지도 · Nyquist · Arrhenius (S13) · XRD · ToF-SIMS 상자 그림.
- **안 한 것**: 누른 채 밀도 · 되돌아옴 · 3D 기공 부피 분율 숫자 · 반복 CCD · 시트 분할 · 3D 시뮬 · 역학 계산.
- **이 카드의 후처리**: Fig 3b · 5a · 6b 표지 무게중심 판독 · 7b · 3g · 1b 눈금 판독 · σ(ρ) 선형 맞춤 · Heckel 꼴 · 300 MPa 보간 · 분모 바꾼 산술 (1.87 → 1.64) · 펠릿 / 시트 σ 비 · 시뮬 / 실험 변화 비 · Eq 1 단위 환산 · 시뮬 복셀 수.

---

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` (값은 소환값 — 우리 db 절대값과 섞지 않는다)

### 7-1. 비교표
| 항목 | 이 논문 | 우리 | 같음 / 다름 · 왜 |
|---|---|---|---|
| 재료 · 입경 | Li₆PS₅Cl · d50 5 µm (POSCO JK) | Li₆PS₅Cl · DEM SE ⌀≈1 µm 구 · MPM SE 연속체 | 같은 화학 · 입경 5 배 |
| 압력 · 상태 | 등방 130–400 MPa · 45 분 · **뺀 뒤 · 연마 뒤** | 일축 판 300 MPa · **가압 중** | 하중 경로 · 상태 모두 다르다 |
| 기공 (300 MPa) | 19.0 % (보간 · 기하 밀도 · 분모 1.87) [카드 산술] | 랩 표준 10–13 % (분모 1.64) · MPM 10.0 % (σ_y 0.30 · 보정 표적) · DEM ε_union ≈10 % | §7-2 — 판정 안 함 |
| Heckel | P_y ≈459 MPa (등방 · 뺀 뒤 · 5 점) [카드 산술] | DEM 순수 SE P_y 138 MPa | 같은 양 아님 (경로 · 상태 · 압력 범위 130 MPa 부터) |
| σ 체계 | σ_eff 1.31 → 3.80 mS/cm (ρ 73.5 → 85.1 %) [판독] · 선형 · 절편 ≈67.9 % [카드 산술] | σ_grain 3.0 (펠릿 · CL-91) · 보고 σ₀ 1.5 · 복셀 CONTACT_FREE (CL-81) · 접촉망 Holm | §7-3 |
| 수송 시뮬 | 2D RC 망 · 기공 = 축전 · 접촉 저항 0 | STEP3 3D 복셀 FV (CONTACT_FREE) · DEM 접촉망 (Holm) | 같은 부류 (복셀) · 우리 쪽이 3D |
| 탈압 | 숫자 없음 | DEM 언로딩 키트 (진행) · MPM 제하 없음 | 표적 못 준다 |

### 7-2. ★ 랩 기준과 나란히 (판정 없이)
| 출처 | 재료 · 입경 | 압력 · 상태 | 진밀도 분모 | 기공 |
|---|---|---|---|---|
| **랩 표준** | LPSCl | 300 MPa | **1.64** (고정) | **10–13 %** |
| 이 논문 Fig 3b (원문 · 판독) | LPSCl CMP5 · d50 5 µm | 267 / 300 (보간) / 333 MPa · **등방 · 뺀 뒤** | **1.87** (XRD · 원문) · 기하 밀도 (과소평가) | 20.6 / 19.0 / 17.4 % [판독 · 300 MPa 는 카드 산술 보간] |
| 같은 겉보기 밀도 ÷ 1.64 (카드 산술) | 같음 | 같음 | 1.64 | 9.5 / ≈7.6 / 5.8 % [카드 산술] |
| korjus2025 (정본 카드) | LPSCl NEI · 응집체 | 255–382 MPa · 일축 · 누른 채 | 없음 (영상 앵커) | 10.2–9.5 % (S11 · 재현 안 됨) · 재계산 18.0–9.5 % |
| 우리 MPM 순수 SE | LPSCl | 300 MPa · 가압 중 | MPM 관례 | 10.0 % (σ_y 0.30) — 보정 표적 · 외부 앵커 아님 (`CL-94`) |
| 우리 DEM 순수 SE | LPSCl ⌀1 µm | 300 MPa · 가압 중 | 구 부피 합 | ε_union ≈10 % |
- 이 표는 **"랩 표준과 다른 문헌 값"** 의 자리다.  분모 줄 둘 (1.87 ↔ 1.64) 사이 폭 (19.0 ↔ 7.6 % @300 MPa) 이 기공의 **분모 의존** 을 보여 줄 뿐이고, 어느 분모가 맞는지는 이 카드가 정하지 않는다 (랩 표준은 고정).  원문 자체도 기하 밀도가 밀도를 과소평가한다고 적어 이 줄은 기공의 **위쪽 값** 쪽이다 [카드 추론].
- 등방 · 뺀 뒤 · 연마 뒤 (탄성 회복 포함) 라서 '가압 중 · 일축' 우리 값과 같은 상태가 아니다.

### 7-3. σ — 접촉 · 연결성 해석 (CL-81 · CL-91)
- 저자: 밀도가 오르면 입자 사이 접촉이 늘어 *"a larger fraction of the SE volume contributes to ionic conduction. Apart from the increased conduction volume, intrinsic bulk and grain boundary resistivity should not be affected by densification"* (p.9) — korjus2025 의 '압력은 입계 (접촉) 몫을 바꾸고 벌크는 둔하다' 와 같은 그림 → 우리 σ_grain (펠릿 값) 을 압력 무관 상수로 두는 관례 쪽 정성 증거 [카드 추론].
- σ(ρ) 선형 · σ = 0 절편 ρ_rel ≈67.9 % [카드 산술] — 접촉망 · 퍼콜레이션 결과 (σ_eff vs 충전율) 를 놓을 **결과 전 대조 곡선 후보** (표지: 등방 · 뺀 뒤 · 상압 측정 · 15 MPa 운전 · 기하 밀도 · 1.87).
- 2D RC 망: 접촉 저항 항 없이 기하 (기공 막힘 · 수축) 만으로 130 ↔ 400 MPa 차이의 ≈2/3 (1.93 / 2.90) 를 낸다 [카드 산술] — 남는 몫이 3D 자유도인지 접촉 (입계) 저항인지는 이 논문이 가르지 않는다.  우리 STEP3 (CONTACT_FREE) ↔ 접촉망 (Holm) 비교의 같은 질문.
- ⚠ 시뮬의 σ_LPSCl 3.0 · ε 50 ε₀ 를 우리 입력으로 옮기지 않는다 (§10 ①).

### 7-4. frame[5] — 어느 반쪽을 가졌나
- **가진 것**: 같은 재료 펠릿의 밀도 · σ · 기공 연결성 · 실패 기전 사슬 (실험) + 수송 시뮬 (2D).
- **없는 것**: 역학 (응력 · 변형률 · 하중 분배) · 누른 채 값 · 되돌아옴 · 3D 수송 · DEM / MPM.  ⇒ 역학 쪽에는 '등방 가압 기공 5 점' 과 '일축 과가압 취화' 정성, 수송 쪽에는 'σ(ρ) 선형 · 연결 기공 ↔ 실패' 를 준다.

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나
(이름 = 정독 지시서 3 절.  우리 값 = CLAUDE.md: DEM 18 배 연화 · E_eff 1.35 GPa · 순수 SE Heckel P_y 138 MPa / MPM E 1.53 GPa · σ_y 0.30 GPa · ν 0.49 / 랩 표준 = 순수 SE 300 MPa 기공 10–13 % · 진밀도 1.64 g/cm³ — 고정 · 판정 대상 아님.)

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 한정어 |
|---|---|---|
| **단계 0** (기공 연산자 · 판정 기준 결과 전 등록) | ★ (1) **분모 · 측정법 칸**: 같은 겉보기 밀도가 1.87 이면 300 MPa 기공 19.0 %, 1.64 면 7.6 % [카드 산술] — 기공을 적을 때 분모 · 측정법 (기하 / 영상 / 질량) 을 같이 적는다 (2) **영상 연결성 관측량의 해상도 의존**: 25 → 50 nm 복셀에서 연결성 · 이방성이 크게 준다 (S4) — 계산 기공의 '연결 분율' 도 격자 크기 · 분할 규칙을 등록 (3) 연결 분율 (퍼콜레이션 군집 / 전체 기공) 의 정의 사례 (SNOW · 가장 큰 군집) | 3D 기공 부피 분율 숫자 · 누른 채 값 |
| **단계 1** (3D 메모리 · 장 수) | 크기 감각: SliceGAN 768³ ≈4.5 × 10⁸ 복셀 · 2D 시뮬 2048 × 1536 [카드 산술] | 계산 비용 · 메모리 숫자 없음 |
| **단계 2** (2D MPM 코드 · 단위 시험) | 없음 | — |
| **단계 3** (2D 접촉 표현 비교) | 2D 수송이 3D 보다 변화 폭을 작게 낸다 (1.93 ↔ 2.90) — 2D 결과를 3D 로 옮길 때의 방향 경고 [카드 산술] | 역학 2D ↔ 3D 없음 |
| **단계 4** (3D 순수 SE · σ_y 를 실험 기공에 맞춤) | (1) **맞춤 표적으로는 쓰지 않는다** — 등방 · 뺀 뒤 · 기하 밀도 · 1.87 분모 (랩 표준이 표적 그대로) (2) 기공 곡선 모양 (130 → 400 MPa · 기공 26.5 → 14.9 % [판독] · 선형에 가까움) = 결과 전 대조 항목 후보 (3) **일축 ↔ 등방 경고**: 일축은 130 MPa 에서 포화 · 취화 (S7 · 저자) — 우리 일축 판 모의에서 고압 포화가 나오면 실험 쪽 근거가 있는 현상 [카드 추론 · SI 확인 필요] | 누른 채 · 일축 기공 숫자 (S7 은 SI) |
| **단계 5** (3D 복합 압밀) | 바인더 시트: 같은 압력에서 ρ_rel 조금 낮고 (≈83 % @400 [판독]) 포화 · σ 5–9 배 낮음 [카드 산술] — 바인더가 부피 변위를 탄성으로 일부 상쇄 (저자 추정 · ref 57) | 복합 양극 없음 · 바인더 함량 [미확인] |
| **단계 6** (탈압 · 되돌아옴) | 없음 — 감압 속도만 | 되돌아옴 숫자 [미확인] |
| **단계 7** (형상 · 피복 · 수송) | ★ (1) σ(ρ) 선형 (R² 0.974 · 절편 67.9 %) = 접촉망 / 복셀 σ_eff(φ) 의 대조 곡선 후보 (2) 연결 기공 ↔ 전류 몰림 (Fig 4 저주파 지도) = 접촉점 전류 집중의 실험 + 시뮬 사례 (3) 바인더 막 = 입자 사이 추가 저항 (STEP3 PTFE 절연 상과 다른 기전 — 막 저항) | 3D 수송 · 접촉 저항 값 |
| **후보 D0** (지금 DEM) | 정성: 큰 기공 · 열린 기공이 저밀도의 실패 길 — DEM 압밀 구조의 '연결 기공 분율' 출력이 실패 기전과 닿는다 [카드 추론] | 접촉 · 하중 · E 값 없음 |
| **후보 A′-0** (판 · 벽 · AM 자리 접촉 규칙) | 없음 | — |
| **후보 A · A′** (MPM 강체 AM / 입자별 속도장) | 없음 (AM 없음) | — |
| **후보 B** (입자별 FE) | 없음 | — |
| **후보 C · C′** (MDR · 항복 캡 DEM) | 없음 — '고밀도 = 입자 결합 · 강성 ↑ → 파괴형 실패' 는 결합 법칙 (W_ad · G_c) 쪽 정성 | 결합 세기 값 없음 |
| **후보 M0** (균질화 압밀 · Heckel · 캡) | Heckel 꼴 5 점: P_y ≈459 MPa · A 1.02 · R² 0.995 [카드 산술 · 등방 · 뺀 뒤] — 일축 · 누른 채 P_y (DEM 138 · lee2025 294–344) 와 다른 양 | 누른 채 · 일축 곡선 |
| **U0–U6** | **U6** (작은 조밀 충전의 해상도 수렴) 쪽 교훈: 영상 연결성이 복셀 크기에 강하게 의존 (25 ↔ 50 nm) — 계산 관측량도 해상도 수렴을 따로 보인다 | 시험 설계 자체는 없다 |
| **R1–R7** | **R4** (탈압) 없음 · **R6** (SE 형상) 정성: 400 MPa 에서도 기공이 남고 닫힌 기공으로 바뀐다 · **R7** 없음 (파쇄 관측 없음) | R1 · R2 · R3 · R5 없음 |
| **결과 전 대조 항목** | σ(P) · ρ(P) 5 점 · 연결 분율 2 점 · 중앙 기공 2 점 · CCD 5 점 (셀 하나) — 전부 '등방 · 뺀 뒤 · 기하 밀도 · 1.87' 표지 · 판독 | 기공 절대값을 랩 표준 옆 판정에 쓰지 않는다 |

- **재료 · 차원 · 조건 차이**: 같은 화학 · d50 5 µm ↔ 우리 SE ⌀1 µm · 등방 ↔ 일축 · 뺀 뒤 ↔ 가압 중 · 3D (생성) 실험 + 2D 시뮬 ↔ 우리 3D · 순수 SE 펠릿 + 바인더 시트 ↔ 우리 복합 (단계 5 이후).

## 9. 적용 인사이트 (내 연구에 어떻게)
1. **기공을 적을 때 분모 · 측정법을 같은 줄에** — 같은 겉보기 밀도가 1.87 / 1.64 분모로 19.0 / 7.6 % (300 MPa) [카드 산술] · 기하 밀도는 과소평가 (저자) → 단계 0 등록 카드의 칸.
2. **'연결 기공 분율' 을 출력 관측량으로** — 저밀도 실패 길 = 퍼콜레이션 기공 (이 논문 · cho2026 · lin2024 같은 방향) · DEM 압밀 구조에서 쉽게 뽑을 수 있는 값 (단계 0 · 7).
3. **σ(ρ) 대조 곡선** — 선형 · 절편 ≈68 % [카드 산술] · 등방 · 뺀 뒤 표지 (단계 7 결과 전 대조 후보).
4. **2D 수송은 변화 폭을 줄여 낸다** (1.93 ↔ 2.90) — 2D 결과를 3D 결론으로 옮기지 않는다 (단계 3).
5. **일축 과가압 취화 · 등방 무응력 압밀** 은 저자 해석 (S7 근거 · SI 없음) — 인용은 '저자 해석' 표지로만.

## 10. 주의/한계 (over-claim 방지 · 원문 비판)
① **시뮬 σ_LPSCl 3.0 mS/cm 가 실측보다 낮다** — 같은 논문 펠릿 σ_eff 3.80 (85 %) [판독 · 인쇄 3.8] · WIP 25 °C ≈4.45 [판독] · 결론 *"approaching the bulk ionic conductivity"* (p.30 · `txt_p30_approach_bulk.png`) 와 함께 읽으면 3.0 은 벌크가 아니다 (원문은 3.0 을 *"as well as the determined conductivities within this work"* 와 맞춘 값이라 적는다 · p.34 · `txt_p34_sim_params.png`) → 시뮬 절대값 불일치의 한 원인일 수 있다 [카드 추론] · 이 값을 입력으로 옮기지 않는다.
② **CCD = 셀 하나 · 정의 흔들림** — 130 MPa 1.75 는 hard short 가 아닌 듯 (본문) · 전이 압력 200 / 250 / 300 MPa 세 표현 · 200 · 267 MPa CCD (1.5) < 130 MPa (1.75) — '밀도 ↑ → CCD ↑' 은 300 MPa 위 두 점 (2.0 · 3.0) 에 기댄다.
③ **연결 분율 · 시트 밀도 인쇄 ↔ 그림** — 55 % ↔ ≈0.585 [판독] · 85 % ↔ ≈83 % [판독].
④ **3D 기공 = 생성 구조** — SliceGAN 은 2D 한 장의 통계를 3D 로 늘린다 (실측 3D 아님) · 이방성이 있는 시료에서 한 방향 단면만 학습했는지 [미확인] · 해상도 의존 (저자).
⑤ **밀도 = 기하 · 연마 뒤 · 뺀 뒤** — 저자 스스로 과소평가라 적었다 · 분모 1.87 (XRD) 는 랩 표준 1.64 와 다르다 (판정하지 않는다).
⑥ **CIP ↔ WIP 비교 불가** (저자) — WIP σ 가 CIP 보다 높아 보이는 것은 장치 · 시료 차이.
⑦ **Eq 1 띠 재현 안 됨** — 인쇄 매개변수 (σ 3 · H 2–8 MPa · Li ⌀6 mm) 로는 그림 띠보다 ≈2.3 배 낮다 [카드 산술] · 면적 정의 [미확인].
⑧ 프리프린트 · SI 없음 · 연구비에 BMW Group (사실 기록 · 판단 없음).
⑩ **굴곡도 숫자 없음** — 초록 · 결론의 *"reducing tortuosity"* 는 계산값 없이 미세구조 해석 (본문 전수 검색) · 인용할 때 '정성' 표지.
⑨ 두께 1 mm ↔ 2 mm (p.19 ↔ p.21) · 'W cm' 글꼴 깨짐 · 오타 (*"whetherthe"* · *"PTFE is reaction"*).

## 11. 인용 가능 문장 (deck/paper용 — 표지 그대로)
- *"After densification at 130 MPa, highly connected pore clusters percolate through the microstructure, whereas after densification at 400 MPa the connected pore fraction decreases from 90% to 55%"* — p.10 [인쇄 · 그림 3g 는 ≈59 % [판독]].
- *"Although general trends remain consistent for all studied properties, absolute values from the reconstructed models should be interpreted with caution"* — p.11.
- *"a transition from lithium penetration through percolating pores to brittle fracture mechanics is expected at relative densities exceeding 80 %"* — p.17 (셀 하나씩).
- *"isostatic pressing is considered to provide nearly stress-free compaction, enabling high pressures with reduced risk of overpressurization"* — p.16 (저자 해석 · S7 근거).
- *"While isostatic pressing significantly improves dendrite suppression and reduces interparticle resistance in binder-free systems, its effect on these properties is limited in binder-containing separators."* — p.21.
- *"It has to be noted, that Geometrical density underestimates the SE density"* — p.31.

## 12. [미확인] 목록
- **SI 전체** (그림 S1–S21 · Supplementary Note 1–4) — 특히 S3 (기공 이웃 수 · 군집 부피 · 이방성 FA 값) · S4 (해상도 25 ↔ 50 nm 값) · S6 (저온 σ) · **S7 (일축 비교: 밀도 · σ · CCD · 단면)** · S12 (시트 CCD 곡선) · **S13 (Arrhenius · Ea)** · **S14 (XRD 격자상수 → 1.87)** · S20 (WIP 기공) · S21 (시트 WIP σ · 밀도).  ⇒ 1저자에게 SI 업로드를 요청했다 (12-18).
- 3D 재구성의 기공 부피 분율 숫자 (기하 밀도 기공과 대조할 값).
- PIB 바인더 함량 · 시트 제조 상세 (ref 69).
- Fig 1b 띠의 면적 정규화 · F 의 정의 면적.
- Fig 3h 누적 분율이 1 에 닿지 않는 이유.
- 130 MPa CCD 1.75 의 판정 근거 (hard short 인가).
- 누른 채 값 · 되돌아옴 · 펠릿 실제 두께.
- 반복 측정 (CCD · σ · 밀도의 오차 막대 의미 — 밀도 오차는 측정 오차 전파인지 시료 간 퍼짐인지).

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄)
- (11) Diallo, M. S.; Shi, T.; Zhang, Y.; Peng, X.; Shozib, I.; Wang, Y.; Miara, L. J.; Scott, M. C.; Tu, Q. H.; Ceder, G. Effect of solid-electrolyte pellet density on failure of solid-state batteries. Nature communications 2024, 15, 858. — 펠릿 밀도 ↔ 실패 (CCD 가 밀도에 비선형) · 카드 있음 `diallo2024_lps_pellet_density_li_filament_percolating_pores`.
- (14) Shen, F.; Dixit, M. B.; Xiao, X.; Hatzell, K. B. Effect of Pore Connectivity on Li Dendrite Propagation within LLZO Electrolytes Observed with Synchrotron X-ray Tomography. ACS Energy Lett. 2018, 3, 1056–1061. — 기공 연결성 ↔ 덴드라이트 원전 · litdb 카드 없음.
- (13) Tran, Q.-A.; Agrawal, M.; Häusler, M.; Hörmann, J.; Moqadam, M. S.; Redhammer, G. J.; Sellæg Ellingsen, I.; Din, M. M. U.; Vullum, P. E.; Zettl, R.; et al. Uni-Axial Densification of Slurry-Casted Li₆PS₅Cl Tapes: The Role of Particle Size Distribution and Densification Pressure. Advanced materials 2025, 37, e2501592. — LPSCl 테이프 일축 치밀화 · 입도 · litdb 카드 없음.
- (12) Melvin, D. L. R.; Siniscalchi, M.; Spencer-Jolly, D.; Hu, B.; Ning, Z.; Zhang, S.; Bu, J.; Marathe, S.; Bonnin, A.; Ihli, J.; et al. High plating currents without dendrites at the interface between a lithium anode and solid electrolyte. Nat Energy. DOI: 10.1038/s41560-025-01847-0. — 고밀도 · 열처리와 CCD · litdb 카드 없음.
- (75) Eckhardt, J. K.; Burkhardt, S.; Zahnow, J.; Elm, M. T.; Janek, J.; Klar, P. J.; Heiliger, C. Understanding the Impact of Microstructure on Charge Transport in Polycrystalline Materials Through Impedance Modelling. J. Electrochem. Soc. 2021, 168, 90516. — 2D RC 망 모델 원전 (STEP3 복셀 수송과 같은 부류) · litdb 카드 없음.
- (18) Agrawal, M.; Serna Malmer, M.; Sadeqi-Moqadam, M.; Tran, Q.-A.; Zettl, R.; Hennige, V.; Rettenwander, D. Pressing Mode Determines Densification Uniformity and Dimensional Stability in Sulfide Solid-State Batteries. Advanced materials. DOI: 10.1002/adma.75998. — 일축 ↔ 등방 균일성 · litdb 카드 없음.
- 이미 카드 있음: (9) dixit2022 · (10) korjus2025 · (21) hayashi2025 · (62) thompson2026 · (63) faka2026.

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)
- 서지 · 저자 · 소속 · 게시일 · 라이선스 · 연구비 · AI 선언: p.1–2 · p.37–38 렌더로 확인.
- 수치 인쇄값: p.6–8 (계면) · p.9–10 (σ · ρ 끝점 · 연결 90 → 55 · 중앙 0.5 → 0.1) · p.14 (a_CPE) · p.16–17 (CCD · 전이) · p.20 (시트 75 → 85) · p.23 (Ea) · p.26 (WIP CCD) · p.30–34 (방법) — 텍스트 층 + 근거 문장 크롭 16 장.
- 판독: Fig 3b · 5a · 6b (표지 무게중심 · 화소 보정) · 7b · 3g · 1b · 4d (눈금 눈대중).
- 중복 확인: litdb/papers 파일 목록 · DOI · 제목 · 저자 grep — 기존 카드 없음.

## 🔗 관련 카드
- [`korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens`](korjus2025_lpscl_densification_multiscale_insitu_xct_eis_qens.md) — 순수 LPSCl 일축 · 누른 채 (이 논문은 등방 · 뺀 뒤)
- [`dixit2022_isostatic_pressing_ssb_large_scale_manufacturing_review`](dixit2022_isostatic_pressing_ssb_large_scale_manufacturing_review.md) — 등방 가압 리뷰 (ref 9)
- [`hayashi2025_wip_temperature_void_xct_wet_process_ncm111_lpscl_cathode`](hayashi2025_wip_temperature_void_xct_wet_process_ncm111_lpscl_cathode.md) — WIP 온도 · 복합 양극 (ref 21)
- [`cho2026_pore_network_homogeneity_powder_compacted_se_separator`](cho2026_pore_network_homogeneity_powder_compacted_se_separator.md) · [`lin2024_solid_electrolyte_pore_arrangement_filament_failure`](lin2024_solid_electrolyte_pore_arrangement_filament_failure.md) — 기공 배치 ↔ 단락
- [`thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography`](thompson2026_high_pressure_densification_lps_lpscl_xrd_tomography.md) · [`faka2026_particle_size_consolidation_strain_lpscl`](faka2026_particle_size_consolidation_strain_lpscl.md) — LPSCl 고압 결정 안정 · XRD 밀도 (ref 62 · 63)
- [`doux2020_pressure_effects_sulfide_se_jmca`](doux2020_pressure_effects_sulfide_se_jmca.md) — 진밀도 분모 묶음
- [`becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free`](becker2026_electrodeposited_li_microstructure_metal_interlayers_anode_free.md) — 같은 1저자 (Schuster) · 같은 연구실

## 🗨️ Q&A 로그
- (2026-12-18) 1저자: *"dft, dem 잘 분류해서 써줭"* → §0-1 (DFT 0 · DEM 0 · MPM / FEM 0 · 전기 망 시뮬 1 · 실험 전부).
- (2026-12-18) 1저자: *"sup 같은거 누락됐다 싶으면 얘기해줘"* → SI 미업로드 확인 · 근거에 걸리는 그림 (S3 · S4 · S7 · S13 · S14) 을 알렸다 · §12.
- (2026-12-18 · 예상 질문 — 세미나 · 랩 미팅용, 답은 이 카드 근거만)
  - **Q. 이 논문 300 MPa 기공 19 % 는 랩 표준 10–13 % 와 왜 다른가?** → 분모 (1.87 XRD ↔ 1.64) · 측정 (기하 · 연마 뒤 · 과소평가라고 저자 명시) · 상태 (등방 · 뺀 뒤 ↔ 가압 중) 가 다 다르다.  같은 겉보기 밀도를 1.64 로 나누면 ≈7.6 % [카드 산술].  어느 쪽이 맞는지 판정하지 않는다 (§7-2).
  - **Q. 등방이 일축보다 나은가?** → 저자 근거는 SI 그림 S7 (일축: 130 MPa 포화 · 고압 CCD 감소 · 수십 µm 기공) 뿐이고 SI 가 없어 이 카드에서 확인 못 했다.  본문 표현은 '취화가 추정된다' · '거의 무응력 압밀로 여겨진다' (p.16).
  - **Q. '밀도 80 % 에서 실패 기전이 바뀐다' 는 얼마나 단단한가?** → 압력당 셀 하나 · 전이 압력 표현이 200 / 250 / 300 MPa 로 흔들림 · 130 MPa 의 1.75 가 hard short 인지 불분명 → 정성 가설 수준 (§10 ②).
  - **Q. 2D 시뮬은 무엇을 증명하나?** → 기공 막힘 · 접촉점 전류 집중이라는 **기하 효과만으로** 130 ↔ 400 MPa 임피던스 차의 ≈2/3 (1.93 / 2.90) 를 낸다 [카드 산술].  절대값은 안 맞고 (2D · 패시베이션 · 미세 기공 없음), 입력 σ 3.0 은 이 논문 실측 σ_eff 3.8 보다 낮다.
  - **Q. 우리 DEM / MPM 에 바로 쓸 숫자가 있나?** → 맞춤 표적은 없다 (등방 · 뺀 뒤 · 기하 밀도).  결과 전 대조 항목으로 σ(ρ) 선형 (절편 ≈68 % [카드 산술]) · 기공 5 점 [판독] · 연결 분율 두 점을 표지와 함께 등록할 수 있다 (§8).
  - **Q. 바인더 시트는 왜 다 실패했나?** → 저자 해석: 입자가 서로가 아니라 PIB 에 붙어 입자 사이 저항 · 약한 길이 생긴다.  같은 밀도 (≈83 %) 에서 σ 가 펠릿의 1/5–1/9 [카드 산술].  분할 · 바인더 함량이 없어 기공 쪽 근거는 약하다.

- 검수 (2026-12-18 · 읽기 전용 검수 뒤 작은 고침): 숫자 15 개 원문 대조 (σ 1.3 → 3.8 · ρ 73 → 85 % · 연결 90 → 55 % · 중앙 0.5 → 0.1 µm · 1.87 · Ea 0.63 / 0.39 · CCD 3 · 2.25 · 1.75 · 시뮬 σ 3.0 · 50 ε₀ · 768³ · 24.42 nm · 45 분 · Δp ≤ 10 MPa · 시트 75 → 85 %) 모두 일치 · Fig 3b · 3g · 5a · 7b 판독 다시 봄 (일치) · **Fig 3h 누적 분율 끝값 두 압력이 뒤바뀌어 있던 것** 고침 (§3-3) · 쪽 고침 (R_MF 500 p.5 → p.6 · AI 선언 p.38 → p.37) · 그림 판독값에 [판독] 표지 보탬 (§3-6 · §3-9 · §10 · §11 · Q&A) · 글 크롭 둘 다시 자름 (`txt_p16_overpressurization` · `txt_p15_sim_limits` — 인용 문장이 크롭 밖).
