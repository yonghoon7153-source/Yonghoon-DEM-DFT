<!-- digest 표준 양식 (paper-level STANDALONE).  본 = hayakawa2022_high_shear_mixer_dry_mixing_ncm523_lpscl_composite_cathode.md (절 번호 · 머리 상자 · §0-1 의도 대조 · §8 자세한 분석 꼴).
     원문 = 출판본 16 쪽 (J. Appl. Fluid Mech. 20(2) 408–423 · 쪽 = 인쇄 408–423 · PDF 1–16) · SI 없음 (본문에 보충 자료 언급 없음 — 1저자에게 알림).
     DFT / DEM 나눔 (1저자 12-18 "dft, dem 잘 분류해서 써줘"): **DFT = 없음** (전자 구조 · 원자 계산 0 회) · **DEM = 전부** (CFD-DEM 2 방향 결합 · Fluent + EDEM).
     값 표지: [인쇄] = 본문 · 표 · 그림 안 글자 · [판독] = 그림에서 눈으로 읽은 값 (래스터 그림 · 축 눈금 맞춤 눈대중 · ±칸 반) ·
     [카드 산술] = 인쇄 · 판독 값으로 이 카드가 계산 (식 병기) · [카드 추론] = 원문에 말이 없어 카드가 읽은 뜻 · [다른 카드] = slug 병기 ·
     [우리] = CLAUDE.md 출처 랩 값 · [미확인] = 본문 16 쪽 전수에 없음.  본문은 글자 층 (PyMuPDF) 과 렌더 영상으로 전부 읽었다.
     크롭: 도구 26 (그림 18 · 표 8) 가운데 표 2 · 5 · 7 · 8 과 그림 10 은 도구 bbox 가 본문 · 옆 그림을 삼켜서 다시 잘랐다 · 손 크롭 13 (식 6 · 본문 7). -->
# 리튬이온 슬러리용 액–고 고전단 분산기 (wet slurry mixer · 프리믹싱 챔버만) 를 2 방향 CFD-DEM (Fluent k-ε + EDEM 구 입자 · 항력만) 으로 — 흡입 압력: 1000 r/min 결손 없음 (+7.54 kPa) · 2000 → 4000 r/min −1.83 → −23.94 % · 0.5 s 뒤 남은 입자 227 → 538 · 동력 0.17 → 14.7 kW · 3000 r/min 를 고르고 · 수치 입경 0.3–2 mm · 날개 네 꼴 (곡선 날개 = 흡입 최대 · 전단 · 동력은 15 % · 5 % 안) — 검증은 물 유량 하나 (상대 오차 12.5–17.3 %) · 입자는 실제 LFP 가 아닌 '등가 매개변수'

> slug `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` · DOI `10.47176/jafm.20.2.4808` · type `DEM (CFD-DEM two-way · Fluent + EDEM · Hertz-Mindlin no-slip + rolling friction · drag only · k-epsilon · MRF → sliding mesh · liquid-solid high-shear disperser · LFP powder in NMP · rotor speed / particle diameter / blade geometry · wet slurry mixing · flow-rate validation only)` · PDF `13. CFD-DEM high-shear disperser.pdf` (16 쪽 · 본문만) · digested 2026-12-18 · status ✅
>
> **원제**: *CFD-DEM Modeling, Characterization, and Structural Optimization of Particle Dynamics in a Liquid-solid High-shear Disperser* (p.408)
> **저자 · 소속 (p.408)**: X. Cao¹† · Y. Wu¹˒² · F. Zhong¹˒² · D. Liang² · L. Li² — ¹ School of Mechanical Engineering, Dongguan University of Technology (중국) · ² Guangdong Sophon Intelligent Technology Co., Ltd. († 교신 = X. Cao · caoxc@dgut.edu.cn) [인쇄 p.408 · 2026-12-18 검수에서 고침 — 앞 판은 L. Li 를 교신 · ¹ 소속으로 잘못 적었다] · *Journal of Applied Fluid Mechanics* **20(2)** 408–423 (2027) · 접수 2026-07-03 · 수정 2026-08-25 · 승인 2026-10-23 · 온라인 2026-12-09
> **연구비 · 이해 상충 (p.421–422)**: Dongguan SongShan Lake 과제 20234432-01KCJ-G · Anhui 박사후 2024C944 · 이해 상충 '없음' 선언 — ⚠ 공저자 넷 (Wu · Zhong · Liang · Li) 의 소속 회사 (Sophon) 가 원문이 인용한 슬러리 믹서 특허 CN202311622026.5 의 출원인이다 [인쇄 참고문헌] (선언과 함께 적어 둔다 · 판단 없음).
> **믹싱 축 이웃 (링크만)**: [`hayakawa2022_high_shear_mixer_dry_mixing_ncm523_lpscl_composite_cathode`](hayakawa2022_high_shear_mixer_dry_mixing_ncm523_lpscl_composite_cathode.md) (실험 · 건식 고전단) · [`frankenberg2024_dem_high_intensity_mixer_assb`](frankenberg2024_dem_high_intensity_mixer_assb.md) · [`lischka2025_dem_eirich_intensive_mixer_dry_mixing`](lischka2025_dem_eirich_intensive_mixer_dry_mixing.md) · [`hare2026_dem_pept_dry_mixing_nmc622_eirich`](hare2026_dem_pept_dry_mixing_nmc622_eirich.md) (건식 DEM) · [`jadidi2023_dem_batch_solid_mixers_review`](jadidi2023_dem_batch_solid_mixers_review.md) (총설).
> **그림 · 크롭**: `litdb/figures/cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport/` 39 장 (그림 18 · 표 8 · 식 6 · 본문 7) · 전부 눈으로 확인 (`viewed: true`).

---

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: Dongguan Univ. of Technology 그룹이 **LFP 분말 + NMP 슬러리**를 만드는 액–고 **고전단 분산기**의 **프리믹싱 챔버만** (분산 챔버 생략) 을 **Fluent (표준 k-ε · MRF 로 정상 해 → 슬라이딩 메쉬 과도) + EDEM (Hertz–Mindlin no-slip + 구름 마찰)** 의 2 방향 CFD-DEM 으로 풀고, **수치 입경 0.5 mm · E 10⁷ Pa 의 구 1000 개**를 0.5 s 동안 넣어 회전수 (1000–4000 r/min) · 입경 (0.3–2 mm) · 날개 꼴 (곡선 · 굽은 · 곧은 · 경사) 에 따른 흡입 압력 · 남은 입자 수 · 벽 전단 · 동력을 비교했다 — 검증은 **입자 없는 물 유량 세 점** (800–1200 r/min · 상대 오차 17.26 · 15.11 · 12.50 %) 뿐이고, 저자 스스로 결과를 *"comparative evaluation … not prediction of absolute industrial performance"* 로 묶었다.

### 0-A. ★ DFT / DEM 나눔 (1저자 요청)

| 축 | 이 논문에 있나 | 내용 | 표지 · 쪽 |
|---|---|---|---|
| **DFT** (전자 구조 · 원자 계산 · 분해 · 띠틈 · 장벽) | **없음** | 원자 · 전자 계산 0 회 · LFP 는 '분말 이름' 으로만 나온다 (결정 · 전기화학 값 0) | 원문 낱말 셈 (DFT · first-principles · VASP · QE 0 회) |
| **DEM** (입자 계산) | **전부** | CFD-DEM 2 방향 결합 · 구 입자 · Hertz–Mindlin no-slip + Standard Rolling Friction · 항력만 · 3D · 압축 · 탈압 없음 · 소성 없음 | [인쇄] p.410–412 · 식 (3) (4) · 표 3 |
| CFD (유체) | 있음 (DEM 의 짝) | 표준 k-ε · SIMPLE · PRESTO! · 1 차 상류 · 수렴 10⁻³ · 사면체 메쉬 · 프리믹싱 챔버만 | [인쇄] p.410–411 |
| 실험 | 물 유량만 | 800 / 1000 / 1200 r/min 유량 (측정 방법 [미확인]) | [인쇄] p.413 · 그림 4 |

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| ① 무엇을 (계 · 장치 · 조건) | LFP 분말 → NMP (μ 1.65×10⁻³ Pa·s · ρ 1028 kg m⁻³) · 분산기 D 140 · d1 97 · 회전자 d2 90 · d3 37 · H 161 · h1 104 mm · 분말 입구 2 m s⁻¹ · 슬러리 입구 0.5 MPa (게이지) · 출구 0.3 MPa | [인쇄] 표 1 · 표 3 · p.411–412 |
| ② 입자를 어떻게 | **구 · 지름 0.5 mm (수치 입경) · ρ 3600 · E 10⁷ Pa · ν 0.25 · 반발 0.3 · 정지 마찰 0.5 · 구름 마찰 0.01** · 벽 E 10⁹ Pa · ν 0.3 · 0.5 s 동안 1000 개 생성 · 접촉 계수는 Wang (2024 · 석사 논문 · 집진 엘보 관의 LFP) 에서 '등가 매개변수' 로 가져옴 | [인쇄] 표 3 · p.411–412 · `txt_p4_numerical_diameter.png` · `txt_p5_contact_parameters.png` |
| ③ 유체–입자 힘 | **항력만** (Fluent DPM 의 spherical drag law) · 압력 구배 · 가상 질량 · Saffman 양력 생략 | [인쇄] p.412 · `txt_p5_drag_only.png` |
| ④ 회전수 → 흡입 · 수송 · 동력 | 평균 압력 차 +7536 / −9162 / −50651 / −119709 Pa — **1000 r/min = 결손 없음 (+7.54 kPa · *"fails to establish a pressure deficit"*)** · 2000 / 3000 / 4000 r/min = −1.83 / −10.13 / −23.94 % · 0.5 s 남은 입자 227 / 394 / 471 / 538 · 동력 0.169 / 2.138 / 6.797 / 14.681 kW → **3000 r/min 선택** | [인쇄] 표 4 · 표 5 · p.414–416 |
| ⑤ 입경 | 3000 r/min 에서 0.3 / 0.5 / 1 / 2 mm → 384 / 471 / 595 / 930 개 (클수록 많이 남는다 · 관성) | [인쇄] p.416–417 · 그림 13 |
| ⑥ 날개 꼴 | 곡선 날개 흡입 압력 부족 −53,778 Pa (경사 대비 +6.2 % · 곧은 대비 +94 %) · 벽 전단 차 15 % 안 · 동력 차 5 % 안 | [인쇄] 표 6–8 · p.418–420 |
| ⑦ 검증 | 물 유량만 · 오차 12.5–17.3 % · MAPE 14.96 % · 시뮬이 세 점 모두 높음 · *"Other quantities … were not independently validated"* | [인쇄] p.413 · 그림 4 · `txt_p6_validation_limits.png` |
| ⑧ ★ DEM 한계 (저자 말) | 수치 입경은 일차 입자도 응집체도 아니다 · 응집체 공극 · 응집 (cohesion) · 변형 · 파쇄 없음 · 결과 = 상대 수송 · 체류이지 분산 품질이 아니다 | [인쇄] p.411–412 · p.416 · p.420 (§4.2) |
| ⑨ 소성 · 차원 · 탈압 | 소성 없음 (탄성 구 · E 를 10⁷ Pa 로 낮춤 · 근거 = Wang 2024 하나) · **3D** · 압축 · 탈압 없음 | [인쇄] 표 3 · [카드 추론] |

⛔ **한정어 (떼지 말 것)**: ① 재료 = **LFP + NMP 습식 슬러리** (우리 SE · NCM811 · 건식 아님) ② 입자 = **수치 입경 0.3–2 mm 의 탄성 구** (실제 LFP 는 서브마이크론–마이크로미터 · 저자가 '등가 매개변수' 라고 못박음) ③ **분산 챔버 생략** · 0.5 s 만 ④ 검증 = **입자 없는 물 유량 세 점** · 압력 · 전단 · 동력 · 입자 수는 검증 안 됨 ⑤ 입자 수 = '들어온 것 − 나간 것' 의 순 수지 (*"indicates transient transport rather than dispersion quality"* · p.415).
⇒ **절대값 전이: 0 건.**  전이되는 것은 **꼴** (회전수 · 입경 · 날개를 한 인자씩 · 흡입 ↔ 동력 맞교환 그림 · 검증 범위를 숫자로 밝힌 한계 절) 과 **DEM 한계 인용 문장** (§10) 뿐이다.

## 0-1. ★ 고른 의도 대조

후보 표 (S8_candidates) 줄 없음 — 의도 = 1저자 업로드 말 *"dft, dem 잘 분류해서 써줘"* + 큐레이터 지시서의 상시 항목 (i) DEM 한계 인용 (ii) 소성이 왜 어렵나 (iii) 2D ↔ 3D (iv) 탈압.

| 의도의 문장 | 판정 | 원문 위치 |
|---|---|---|
| DFT 와 DEM 을 나눠 쓴다 | **채움** — DFT 없음 · DEM 전부 (§0-A 표) | 원문 전수 |
| (i) DEM 한계를 저자 말 그대로 | **채움** — 수치 입경 = 등가 매개변수 · 조립화 아님 · 응집체 공극 · 응집 · 변형 · 파쇄 없음 · 항력만 · 검증은 유량만 (§10 에 원문) | p.411–412 · p.416 · p.420 §4.2 (1)–(4) |
| (ii) 소성이 왜 어렵나 | **없음** — 소성 · 항복 · 압밀 언급 0 · 탄성 구 E 를 10⁷ Pa 로 낮춘 이유도 Wang (2024) 인용 하나 | 표 3 · p.412 |
| (iii) 2D ↔ 3D | **일부** — 3D 만 (2D 비교 없음) | 그림 1–3 |
| (iv) 탈압 · 되돌아옴 | **없음** — 압축 · 탈압 장면 없음 (습식 분산) | — |

⇒ 의도 대조 결과: 나눔 요청과 (i) 은 채우고, (ii) (iv) 는 이 논문 종류 (습식 슬러리 믹싱) 에서 나올 수 없다 · (iii) 은 3D 하나 — **우리 흐름 밖 (습식 슬러리 믹싱)** 카드다.

## 1. 한 줄 요약
고전단 분산기 프리믹싱 챔버의 CFD-DEM 으로 회전수 · 입경 · 날개 꼴이 분말 흡입 · 체류 · 동력에 주는 '상대' 효과를 보였다 — 3000 r/min · 곡선 날개를 권하지만, 입자는 실제 LFP 가 아닌 탄성 구이고 검증은 물 유량뿐이다.

## 2. 메타
- 종류: 계산 (CFD-DEM) + 유량 실험 한 묶음 · 16 쪽 · 그림 18 · 표 8 · 식 6 · 참고문헌 약 40.
- 소프트웨어: Ansys Fluent + EDEM (판 · 하드웨어 · 계산 시간 [미확인]).
- 동기: 기존 분산기의 **분말 공급 속도 한계** (음압 흡입) — 흡입 압력과 입자 수송을 늘리는 구조 최적화 (p.408–409).
- SI: 없음 · 본문에 보충 자료 언급 없음.

## 3. 핵심 수치 (★ 전부 쪽 · 표지 병기)

### 3-1. ★ 장치 · 경계 · 시간 (p.410–412 · 표 1 · 표 3 · 그림 1 · 2 · `fig_1.png` · `fig_2.png` · `tab_1.png` · `tab_3.png`)
| 항목 | 값 | 표지 |
|---|---|---|
| 크기 | D 140 · d1 97 · d2 (회전자) 90 · d3 37 · H 161 · h1 104 mm | [인쇄] 표 1 |
| 계산 영역 | 프리믹싱 챔버만 (분산 챔버 생략) | [인쇄] p.410 |
| 경계 | 분말 입구 속도 2 m s⁻¹ · 슬러리 입구 압력 0.5 MPa · 출구 0.3 MPa (게이지) | [인쇄] p.411 |
| 유체 | NMP · μ 1.65×10⁻³ Pa·s · ρ 1028 kg m⁻³ (상수 · 뉴턴) | [인쇄] 표 3 |
| 난류 | 표준 k-ε (*"fully turbulent"* · Re = 3.19×10⁵ at 1000 r/min) — k-ε 식은 인쇄 안 됨 | [인쇄] p.411 · 식 (6) |
| 수치 | SIMPLE · PRESTO! · 1 차 상류 · 수렴 10⁻³ · MRF 정상 → 슬라이딩 메쉬 과도 | [인쇄] p.411 |
| 시간 간격 | 본문 = 과도 간격 Tr/100 · 표 3 = 유체 0.0003 s · 입자 3×10⁻⁶ s (유체 = 입자 × 100 · *"for numerical stability"*) | [인쇄] p.411 · 표 3 |
| 입자 | 1000 개 · 0.5 s 동안 생성 · 모사 시간 0.5 s | [인쇄] 표 3 · p.412 |
| 입자 물성 | 지름 0.5 mm · ρ 3600 · 반발 0.3 · 정지 마찰 0.5 · 구름 마찰 0.01 · ν 0.25 · **E 1×10⁷ Pa** · 벽 ν 0.3 · 벽 E 1×10⁹ Pa | [인쇄] 표 3 |
| 회전자 끝 속도 (3000 r/min) | 원문 *"~15 m/s"* · π × 0.09 × 50 = **14.1 m s⁻¹** | [인쇄] p.418 · [카드 산술] |

### 3-2. ★ 메쉬 독립성 (p.410 · 표 2 · 그림 2 · `tab_2.png`)
| 요소 (백만) | ΔP (Pa) | 최대 속도 (m s⁻¹) | 토크 (N·m) | ΔP 변화 (%) |
|---|---|---|---|---|
| 0.42 | 193,962.67 | 23.68 | 11.04 | 2.63 |
| 1.09 | 192,358.40 | 25.70 | 10.36 | 1.78 |
| 2.31 | 190,392.88 | 26.58 | 10.22 | 0.74 |
| 4.91 | 188,989.60 | 28.95 | 10.07 | 0 |

- [인쇄] GCI₂₁ (ΔP) = 2.34 % · 사면체 · 벽 근처 세분 (inflation 층 대신) · 최소 직교 품질 0.19.
- [카드 산술] 2.31 ↔ 4.91 M 사이 **최대 속도는 8.2 % 차** (26.58 → 28.95 · 아직 안 모임) · 토크 1.5 % · 고른 메쉬 수 [미확인] (본문 '독립' 판정은 ΔP 기준).

### 3-3. 검증 (p.413 · 그림 4 · `fig_4.png` · `txt_p6_validation_limits.png`)
- 조건: 800 / 1000 / 1200 r/min · 입구 / 출구 0.5 / 0.3 MPa · **입자 없음** (분말 입구는 대칭 경계).
- [인쇄] 상대 오차 17.26 / 15.11 / 12.50 % · MAE 0.15808 · RMSE 0.15841 (단위 인쇄 없음 · ×10⁻³ m³ s⁻¹ 와 맞음 [카드 추론]) · MAPE 14.96 % · 시뮬이 세 점 모두 높다.
- [판독 그림 4] 실험 ≈ 0.83 / 1.08 / 1.33 · 시뮬 ≈ 0.98 / 1.245 / 1.50 ×10⁻³ m³ s⁻¹.
- 저자 원인: 분산 챔버 기하 단순화. 유량 측정 방법 [미확인].

### 3-4. ★ 회전수 1000–4000 r/min (p.414–416 · 그림 5–11 · 표 4 · 5 · `fig_5.png`–`fig_11.png` · `tab_4.png` · `tab_5.png`)
| r/min | 평균 압력 (Pa) | 압력 차 (Pa · %) | 0.5 s 남은 입자 | 최대 벽 전단 (kPa) [판독 그림 9] | 동력 (kW) | 비에너지 (kJ kg⁻¹) | 입자당 에너지 (J) |
|---|---|---|---|---|---|---|---|
| 1000 | 507,536.36 | +7,536.36 (+1.51)¹ | 227 | ≈ 1.87 | 0.169 | 358.0 | 0.084 |
| 2000 | 490,837.94 | −9,162.06 (−1.83) | 394 | ≈ 2.06 | 2.138 | 4,536.4 | 1.069 |
| 3000 | 449,348.71 | −50,651.29 (−10.13) | 471 | ≈ 4.1 | 6.797 | 14,424.7 | 3.399 |
| 4000 | 380,291.32 | −119,708.68 (−23.94) | 538 | ≈ 6.2 | 14.681 | 31,154.0 | 7.340 |

¹ [카드 산술] 7,536.36 / 500,000 = +1.51 % — 표 4 에는 % 열이 없다 · 원문 % 는 본문 (p.413) 의 2000 / 3000 / 4000 r/min 세 값 (*"pressure reductions of approximately 1.83%, 10.13%, and 23.94%"*) 뿐이고, 1000 r/min 은 *"a +7.54‑kPa deviation that fails to establish a pressure deficit"* (결손 없음) 이다 [인쇄 p.413].
- [인쇄] 입자 수송 속도 452 / 786 / 942 / 1074 s⁻¹ · 1000 대비 +73.9 / +108.4 / +137.2 % · [카드 산술] 개수 ÷ 0.5 s = 454 / 788 / 942 / 1076 · 개수 비 +73.6 / +107.5 / +137.0 % (작은 어긋남 · 원문 율 계산 방식 [미확인]).
- [인쇄] 3000 · 4000 r/min 에서 회전자 가장자리 속도가 출구 속도보다 크다 · 3000 → 4000 은 동력 +116 % ✓ · 비에너지 14,424.7 / 31,154 = 46.3 % ✓ [카드 산술].
- [인쇄] 늘어난 흡입 ÷ 늘어난 동력: 2000→3000 = 41.49 kPa / 4.66 kW = **8.90 kPa kW⁻¹** · 3000→4000 = 69.06 / 7.88 = **8.76** (✓ [카드 산술]) → 3000 r/min 선택 (맞교환 그림 11).
- [판독 그림 9] 3000 r/min 최대 전단 ≈ 4.1 kPa = 표 7 경사 날개 4,124.7 Pa 와 맞음.
- [카드 산술] 입자 질량 = 3600 × π/6 × (5×10⁻⁴)³ = 2.356×10⁻⁷ kg · 공급 1000 개 / 0.5 s = 4.712×10⁻⁴ kg s⁻¹ · 169 W ÷ 공급 = 358.6 kJ kg⁻¹ (표 5 의 358.0 ✓ — 비에너지 = 동력 ÷ **넣은** 입자 질량 유속).
- [인쇄 p.415] *"Particle number, as a net inflow–outflow balance, indicates transient transport rather than dispersion quality."*

### 3-5. 입경 0.3–2 mm (3000 r/min · p.416–417 · 그림 12 · 13 · `fig_12.png` · `fig_13.png` · `txt_p9_sensitivity_not_coarse_graining.png`)
- [인쇄] 0.3 / 0.5 / 1 / 2 mm → 384 / 471 / 595 / 930 개 · 0.3 mm 대비 +22.7 / +54.9 / +142.2 % (✓ [카드 산술]).
- 저자 해석: 클수록 관성이 커서 덜 휩쓸려 나간다 · *"particle‑size sensitivity analysis, not a coarse‑graining or scale‑up method"*.
- ⚠ [카드 산술] **개수를 1000 으로 고정** → 넣은 질량이 d³ 로 바뀐다 (2 mm = 0.5 mm 의 64 배 · 0.3 mm = 0.216 배) — 원문 *"isolates inertia effects"* 와 엇갈린다 (질량 부하 · 입자–입자 충돌 빈도가 같이 변한다). 입경마다 시간 간격을 바꿨는지 [미확인].

### 3-6. ★ 날개 꼴 (3000 r/min · p.418–420 · 그림 14–18 · 표 6–8 · `fig_14.png`–`fig_18.png` · `tab_6.png`–`tab_8.png`)
| 날개 | 평균 압력 (Pa) | 압력 차 (Pa) | 최대 벽 전단 (Pa) | 동력 (W) | 0.5 s 남은 입자 [인쇄 그림 18b 막대 위 글자 · 461 은 본문에도] |
|---|---|---|---|---|---|
| 곡선 (curved) | 446,222.1 | −53,777.9 | 4,193.325 | 6,869.233 | 461 |
| 굽은 (bent) | 473,125.23 | −26,874.77 | 4,616.168 | 7,039.417 | 583 |
| 곧은 (straight) | 472,267.93 | −27,732.07 | 4,799.01 | 7,117.552 | 568 |
| 경사 (pitched · 기준) | 449,348.71 | −50,651.29 | 4,124.702 | 6,797.472 | 471 |

- [인쇄] 곡선 = 흡입 최대 (경사 대비 ~6.2 % · 곧은 대비 ~94 % ✓ [카드 산술] 1.062 · 1.939) · 벽 전단은 경사 −14.1 % · 곡선 −12.6 % (곧은 대비 ✓) · 셋의 차 15 % 안 · 동력 차 < 5 % ✓.
- [인쇄] 경사 날개 행 = 표 4 · 5 의 3000 r/min 행과 같은 런 (같은 값).
- [인쇄] 남은 입자: 곡선 −2.1 % (경사 대비 ✓) · 곧은 +20.6 % ✓ · **굽은 +21.7 %** → 573 개에 해당 [카드 산술 471 × 1.217] (그림 18a 굽은 날개 곡선 끝 ≈ 570–575 [판독 그림 18a · 600 · 500 눈금 사이 맞춤] 과 맞음) 인데 **그림 18b 막대 위 글자는 583** (+23.8 % [카드 산술]) [인쇄 그림 18b] — 원문 안 어긋남 (본문 % ↔ 그림 인쇄값).
- 저자 결론: 곡선 날개 = 흡입 최대 · 전단 · 동력 차는 작음 · 입자 수는 곧은 · 굽은 날개가 더 많다 (흡입과 체류가 다른 축이라는 것을 원문이 같이 보여 준다).

### 3-7. ★ 이 카드가 더 센 것 (원문에 없음 · [카드 산술])
- **고체 부피 분율**: 챔버 부피 ≈ π/4 × 0.14² × 0.161 ≈ 2.48×10⁻³ m³ · 538 개 × π/6 × (5×10⁻⁴)³ ≈ 3.5×10⁻⁸ m³ → **≈ 1.4×10⁻⁵** — 극히 묽다 · 입자–입자 접촉이 드물어 **DEM 접촉 계수 (반발 · 마찰 · E) 는 결과에 거의 안 들어간다** [카드 추론] — 실제 슬러리 (고형분 높음) 와 다른 영역.
- **Rayleigh 시간 간격**: G = E / 2(1+ν) = 4×10⁶ Pa · T_R = πR√(ρ/G) / (0.1631ν + 0.8766) ≈ 2.57×10⁻⁵ s (0.5 mm) → 입자 간격 3×10⁻⁶ s = **T_R 의 ≈ 11.7 %** (흔한 권고 10–40 % 안) · 0.3 mm 는 T_R ≈ 1.54×10⁻⁵ s → ≈ 19 %.
- **Re 재현 안 됨**: 식 (6) Re = ρND²/μ 를 1000 r/min (N = 16.67 s⁻¹) 에 넣으면 D = 0.09 m (회전자) → **8.4×10⁴** · D = 0.14 m (몸통) → 2.0×10⁵ · 원문 3.19×10⁵ 이 되려면 D ≈ 0.175 m — 어느 D 를 썼는지 [미확인].
- **유체 시간 간격**: Tr/100 = 0.0002 s (3000 r/min) · 0.0006 s (1000 r/min) ↔ 표 3 의 고정 0.0003 s — 본문과 표가 다르다.

### 3-8. 원문 안 어긋남 · 오탈자 (§11 에 다시)
1. 그림 18b 굽은 날개 583 ↔ 본문 +21.7 % (= 573).
2. Re 3.19×10⁵ 재현 안 됨 (위).
3. 본문 Tr/100 ↔ 표 3 0.0003 s.
4. 그림 1(c) 경계 이름이 본문과 반대 — 분말 입구에 'Pressure Inlet' · 아래 입구에 'Velocity Inlet' · 'Pressure Oulet' 오타 [판독].
5. 그림 8a 제목 '0.1–0.5 s' ↔ 축 0–0.5 s · 그림 17 의 날개 열 순서가 그림 14 와 다르다.
6. 식 (5) P = 2πNM/60 아래 *"d is the rotor diameter"* — 식에 d 가 없다 · 오타 'CFD-DEM0' · 'pi0tched'.

## 4. ★ 방법 — 결합 · 입자 · 해석

### 4-1. 결합 (그림 3 · 식 1–4 · `fig_3.png` · `eq_01_mass_conservation.png`–`eq_04_dem_rotational.png`)
- 유체: 연속 (식 1) · 운동량 + 입자 원천항 (식 2) · 표준 k-ε (식 미인쇄).
- 입자: 뉴턴 병진 (식 3 · 접촉 · 구름 마찰 · 유체 힘 · 중력) · 회전 (식 4 · 접선 · 구름 저항 토크).
- 2 방향: EDEM 이 입자 힘을 Fluent DPM 운동량 원천으로 넘기고 유동 반복마다 갱신 · 유체 간격 = 입자 간격 × 100.
- 동력 · Re: 식 (5) P = 2πNM/60 · 식 (6) Re = ρND²/μ (`eq_05_power.png` · `eq_06_reynolds.png`).

### 4-2. 해석 (저자 논리)
흡입 압력 부족이 클수록 분말이 잘 빨려 든다 → 남은 입자 수 = 순 수송 → 동력 · 비에너지와 맞교환 → 3000 r/min · 곡선 날개 권고. 품질 (분산 · 응집 풀림) 은 다루지 않는다고 저자가 적었다.

### 4-3. ★ 입자 처리 · DEM 한계 · 소성 · 차원 · 탈압
- **입자 = 등가 매개변수**: *"This diameter is not the true particle size but an equivalent parameter that effectively captures migration, residence, and flow interactions across different operating conditions."* (p.411–412) · 접촉 계수도 Wang (2024) 의 '등가 매개변수'.
- **조립화 (coarse-graining) 아님**: p.416 (아래 §10 ②).
- **응집 · 변형 · 파쇄 없음**: §4.2 (2) — 응집체 공극 · 응집력 · 변형 · 파쇄 생략 → 분산 품질을 말할 수 없다.
- **유체 힘 생략**: §4.2 (3) — 압력 구배 · 가상 질량 · Saffman 은 속도 구배 큰 곳 · 벽 근처 궤적에 영향 가능.
- **소성**: 없음 — 탄성 구 · E 를 10⁷ Pa 로 낮춤 (근거 = Wang 2024 하나 · 연화 배수 · 시간 간격 논리 미기술).
- **차원**: 3D 하나 (2D 비교 없음).
- **탈압 · 되돌아옴**: 없음 (압축 장면 자체가 없다).

## 5. Figure set ★
| 파일 | 내용 | 쪽 |
|---|---|---|
| `fig_1.png` | 분산기 내부 · 계산 영역 · 경계 (c 의 경계 이름 뒤바뀜 §3-8) | 410 |
| `fig_2.png` | 메쉬 · 메쉬별 속도 단면 | 411 |
| `fig_3.png` | 2 방향 CFD-DEM 흐름도 | 412 |
| `fig_4.png` | 유량 검증 (실험 ↔ 시뮬) | 413 |
| `fig_5.png` · `fig_6.png` | 회전수별 속도 · 압력 단면 | 414 |
| `fig_7.png` · `fig_8.png` | 회전수별 입자 운동 · 입자 수 시계열 · 최종 개수 | 414–415 |
| `fig_9.png` · `fig_10.png` · `fig_11.png` | 최대 벽 전단 · 동력 · 흡입 ↔ 동력 맞교환 (fig_10 다시 자름) | 416 |
| `fig_12.png` · `fig_13.png` | 입경별 입자 운동 · 입자 수 | 417 |
| `fig_14.png`–`fig_18.png` | 날개 네 꼴 · 속도 · 압력 · 입자 운동 · 입자 수 | 418–420 |
| `tab_1.png`–`tab_8.png` | 크기 · 메쉬 · 매개변수 · 압력 · 동력 · 날개별 압력 · 전단 · 동력 (표 2 · 5 · 7 · 8 다시 자름) | 410–420 |
| `eq_01_*`–`eq_06_*` | 식 (1)–(6) 손 크롭 | 410–411 |
| `txt_p4_numerical_diameter.png` · `txt_p5_equivalent_parameter.png` · `txt_p5_contact_parameters.png` · `txt_p5_drag_only.png` · `txt_p6_validation_limits.png` · `txt_p9_sensitivity_not_coarse_graining.png` · `txt_p13_limitations_2_3.png` | 한계 · 매개변수 문장 원문 | 411–420 |

(쪽 = 인쇄 쪽 · PDF 쪽 = 인쇄 − 407.)

## 6. Post-processing ★
- 흡입: 회전자 위 선 위의 평균 압력 − 0.5 MPa (표 4 · 6).
- 수송: 0.5 s 동안 챔버 안 입자 수 시계열 (그림 8a · 13a · 18a) · 최종 개수 막대 (8b · 13b · 18b).
- 전단: 최대 벽 전단 (그림 9 · 표 7) · 동력: 토크 × 각속도 (식 5 · 표 5 · 8) · 비에너지 = 동력 ÷ 넣은 질량 유속.
- 혼합 지수 (Lacey 등) · 체류 시간 분포 · 응집 풀림 지표 = **없음**.

## 7. 우리 DEM+MPM 대비
| 항목 | 이 논문 | 우리 [우리] |
|---|---|---|
| 공정 | 습식 슬러리 분산 (LFP + NMP) | 건식 복합 양극 압밀 (NCM811 + Li₆PS₅Cl · 300 MPa) |
| 입자 | 탄성 구 0.3–2 mm · E 10⁷ Pa | SE 연화 18 배 · E_eff 1.35 GPa · Heckel P_y 138 MPa |
| 연속체 | Fluent k-ε (유체) | MPM E 1.53 GPa · σ_y 0.30 GPa · ν 0.49 |
| 결과 | 흡입 · 순 수송 · 동력 | 기공 · 접촉 · 수송 (랩 기준 순수 SE 기공 10–13 % · 진밀도 1.64 g cm⁻³) |
- 판정 없이 나란히 놓는다 — 재료 · 공정 · 영역이 다르다.

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나
(우리 값 = CLAUDE.md: DEM 18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa / MPM E 1.53 · σ_y 0.30 · ν 0.49 / 랩 순수 SE 기공 10–13 % · 진밀도 1.64 g cm⁻³ — 고정 · 판정 없음.)

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 한정어 |
|---|---|---|
| **단계 0** (기공 연산자 · 판정 기준 결과 전 등록) | 반면교사 — 메쉬 독립을 ΔP 하나로 판정 (최대 속도 8.2 % 차는 덮음) · 검증 범위 (물 유량 세 점) 를 숫자로 밝힌 한계 절은 본받을 꼴 | 판정 기준을 결과 전에 정했다는 말 없음 |
| **단계 1 · 2 · 3** | 없음 | — |
| **단계 4** (3D 순수 SE) | 없음 | SE 아님 · 압축 없음 |
| **단계 5** (3D 복합 압밀) | 없음 — 습식 분산 (압밀 앞 공정) | — |
| **단계 6** (탈압 · 되돌아옴) | 없음 | — |
| **단계 7** (형상 · 피복 · 수송) | 없음 — '수송' 은 이온이 아니라 입자 유입 수지 | — |
| **후보 D0** (지금 DEM) | ★ **E 를 낮춘 탄성 구 (10⁷ Pa) 를 '등가 매개변수' 로 쓰고 그 한계를 문장으로 적은 사례** — 우리 18 배 연화 서술의 짝 (§10 인용) · Rayleigh 간격 대비 ≈ 12 % [카드 산술] | 연화 배수의 근거 · 민감도 없음 (Wang 2024 하나) |
| **후보 A′-0 · A · A′** (MPM 접촉 · 강체 AM) | 없음 | — |
| **후보 B** (입자별 FE) | 없음 | — |
| **후보 C · C′** (MDR · 항복 캡 DEM) | 없음 | 소성 없음 |
| **후보 M0** (균질화 압밀) | 없음 | — |
| **U0–U6** | 없음 | — |
| **R1–R7** | R7 (파괴) 에 해당하는 응집체 파쇄를 **일부러 뺐다**고 적음 (§4.2 (2)) — 그 밖 없음 | 정량 없음 |
| **결과 전 대조 항목** | (흐름 밖 표지로만) 한 인자씩 바꾼 비교 · 같은 런을 두 표에 기준으로 재사용 | 절대값 대조 불가 |
| **흐름 밖: 습식 슬러리 믹싱** | ★ CFD-DEM 2 방향 결합 꼴 (MRF → 슬라이딩 메쉬 · 항력만 · 유체 = 입자 간격 × 100) · 흡입 ↔ 동력 맞교환 · 비에너지 정의 · 날개 꼴 비교 · 검증 한계 문장 | LFP + NMP · 묽은 영역 (고체 분율 ~10⁻⁵) · 0.5 s · 분산 챔버 생략 |

- **재료 · 차원 · 조건 차이**: LFP + NMP 습식 ↔ 우리 NCM811 + Li₆PS₅Cl 건식 · 탄성 구 0.3–2 mm ↔ 우리 µm 입자 · 연화 + 소성 · 유체 결합 ↔ 우리 건식 압축 · 3D ↔ 3D · 0.5 s ↔ 압밀 준정적 · 묽은 흐름 ↔ 조밀 충전.

## 9. 적용 인사이트 (내 연구에 어떻게)
- DEM 한계 서술의 **문장 꼴**: '수치 입경은 실제 크기가 아니라 등가 매개변수 · 조립화가 아님 · 결과는 상대 비교' (§10) — 우리 연화 · 입경 서술과 견줄 자리.
- 검증이 한 양 (유량) 뿐일 때 **나머지 양을 '검증 안 됨' 으로 이름 붙여 적는** 꼴 (p.413) — 우리 결과 전 대조 항목 쓰기에 참고.
- 개수를 고정하고 입경을 바꾸면 질량 부하가 d³ 로 변한다 (§3-5) — 우리 입경 민감도 설계 때 '개수 고정' ↔ '부피 분율 고정' 을 먼저 정한다는 반면교사.

## 10. 인용 가능 문장 (deck/paper용 — 표지 그대로)
① *"This diameter is not the true particle size but an equivalent parameter that effectively captures migration, residence, and flow interactions across different operating conditions."* (p.411–412 · `txt_p5_equivalent_parameter.png`)
② *"The numerical particle diameters, substantially larger than practical LFP powder sizes, do not represent primary particles or agglomerates. … The study constitutes a particle‑size sensitivity analysis, not a coarse‑graining or scale‑up method, and therefore excludes agglomerate porosity, internal structure, and breakup (Leszczyński, 2023)."* (p.416 · `txt_p9_sensitivity_not_coarse_graining.png`)
③ *"The particle model uses spherical discrete elements with diameters of 0.3–2.0 mm for sensitivity analysis of inertia effects, not as physical representations of LFP primary particles or agglomerates. The model omits agglomerate porosity, cohesion, deformation, and breakup. Results therefore describe relative transport and retention, not practical dispersion quality."* (p.420 §4.2 (2) · `txt_p13_limitations_2_3.png`)
④ *"Other quantities, including local pressure distribution, particle transport behavior, wall shear stress, torque, and power consumption, were not independently validated because corresponding experimental measurements were unavailable."* (p.413 · `txt_p6_validation_limits.png`)
⑤ *"Results support comparative evaluation …, not prediction of absolute industrial performance."* (p.420 §4.2 (1))
인용 서지: X. Cao, Y. Wu, F. Zhong, D. Liang, L. Li, *J. Appl. Fluid Mech.* 20(2) 408–423 (2027). doi:10.47176/jafm.20.2.4808

## 11. 주의/한계 (over-claim 방지 · 원문 비판)
- 저자 한계 절 (§4.2) 이 넷: (1) NMP 상수 물성 (비뉴턴 · 고고형분 빠짐) · 유량만 검증 · 1000–4000 r/min 은 실험 뒷받침 없음 · 상대 비교용 (2) 구 입자 · 응집 · 변형 · 파쇄 없음 (3) 생략한 유체 힘 (4) 날개 네 꼴만 · 일반화 말 것.
- 카드가 더 짚는 것: ① 입경 비교에서 개수 고정 → 질량 d³ (§3-5) ② 고체 분율 ~10⁻⁵ → DEM 접촉 계수 영향 미미 (§3-7) ③ Re 재현 안 됨 ④ Tr/100 ↔ 0.0003 s ⑤ 메쉬 최대 속도 8.2 % ⑥ 그림 18b 583 ↔ 573 ⑦ 그림 1(c) 경계 이름 ⑧ 입자 수 율 계산 작은 어긋남 ⑨ 공저자 회사 = 인용 특허 출원인 (이해 상충 '없음' 선언과 나란히 적음).
- 우리 쪽 쓰기: 이 논문의 압력 · 동력 · 입자 수를 우리 계와 같은 축에 놓지 않는다 (문헌 소환값).

## 12. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄)
- Blais, B., Lassaigne, M., Goniva, C., Fradette, L., & Bertrand, F. (2016). *J. Comput. Phys.* 318, 201–221. doi:10.1016/j.jcp.2016.05.008 — 점성 현탁액의 미해상 CFD-DEM · 항력만 쓰는 근거.
- Leszczyński, J. S. (2023). *Nonlinear Dynamics* 111, 2591–2605. doi:10.1007/s11071-022-07973-8 — 미세 · 초미세 입자 DEM 민감도 · 한계 문장 ② 의 출처.
- Wenzel, V., Nirschl, H., & Nötzel, D. (2015). *Energy Technol.* 3(7), 692–698. doi:10.1002/ente.201402218 — LIB 슬러리 혼합의 과제.
- Nguyen, D. et al. (2014). *Powder Technol.* 258, 324–330. doi:10.1016/j.powtec.2014.03.041 — 고전단 믹서 입자 혼합 CFD.
- Yu, Y. et al. (2026). *Powder Technol.* 469, 121859. doi:10.1016/j.powtec.2025.121859 — CFD-DEM 응집체 파쇄 (이 논문이 뺀 것).
- (litdb 에 없음 — 다섯 다 slug · DOI 대조로 확인.)

## [미확인] 목록
- Fluent · EDEM 판 · 하드웨어 · 계산 시간 · 병렬.
- 고른 메쉬 수 (본문 독립 판정만).
- 유량 측정 방법 · 실험 장치 · 반복 수 · 오차 막대.
- Re 3.19×10⁵ 에 쓴 D.
- 입경별 시간 간격 · 입경별 생성 질량 보정 여부.
- 입자 수송률 (452 s⁻¹ 등) 계산 방식.
- k-ε 의 상수 · 벽 함수.
- SI (없음 · 언급 없음).

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)
- 표 1–8 숫자를 글자 층과 표 크롭 영상으로 대조 · 표 2 · 5 · 7 · 8 은 도구 크롭이 본문 문단까지 삼켜 다시 자름 · 그림 10 은 그림 9 와 한 장에 담겨 오른쪽만 다시 자름.
- 식 (3) (4) 는 DEM 뉴턴 병진 · 회전식이다 (k-ε 식 아님 · k-ε 식은 인쇄 안 됨).
- 백분율 · 비 (표 4–8 · 입경 · 날개 입자 수) 를 [카드 산술] 로 다시 셈 — 어긋남은 §3-8.
- 이해 상충 · 연구비 · 특허 인용을 p.421–422 에서 확인.

## 🔗 관련 카드
- 믹싱 (건식 · DEM): `frankenberg2024_dem_high_intensity_mixer_assb` · `lischka2025_dem_eirich_intensive_mixer_dry_mixing` · `hare2026_dem_pept_dry_mixing_nmc622_eirich` · `jadidi2023_dem_batch_solid_mixers_review` · `nadeem2023_gnn_mixing_index` (혼합 지수 — 이 논문에는 없음).
- 믹싱 (실험): `hayakawa2022_high_shear_mixer_dry_mixing_ncm523_lpscl_composite_cathode`.
- 슬러리 · 건조 DEM: `galvezaranda2025_paml_vgg16_dem_slurry_drying` · `lippke2023_dem_drying_structure_formation_lib`.
- LFP 전극: `eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell`.
