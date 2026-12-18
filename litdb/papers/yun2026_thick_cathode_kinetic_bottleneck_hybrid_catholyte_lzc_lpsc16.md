<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-170 · 정독 출력 batch_209
     크롭 57 장 = 본문 그림 6 + SI 그림 23 (도구) + SI 표 5 (손으로 다시 자름 — 자동 크롭이 tab_S2 좌우를 자르고 tab_S4 는 쪽 머리글을 잡았다 · tS1 · tS3 · tS5 는 아래 여백만 손봄) + 식 크롭 11 (본문 식 1–4 · SI 식 7) + 근거 문단 크롭 12 (손).
     원해상도로 본 것: 크롭 57 장 전부 (그림 · 표 · 식 · 문단). 그림 값은 원해상도 판독이다.
     표지: [인쇄] = 원문에 적힌 값 · [판독] = 그림 눈금에서 읽은 값 (figure-read ≈) · [카드 산술] = 식을 밝힌 환산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). -->

# ⭐우리-랩 — Deciphering and Mitigating Kinetic Bottlenecks in Thick Cathodes for All‐Solid‐State Batteries Via Hybrid Catholyte Design — Yun, Kang, Yoon, Lee, Yang, Lee (*EcoEnergy* **2026**, 00, e70201) · 두꺼운 복합양극의 effective ionic transport 한계

> slug `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` · DOI `10.1002/ece2.70201` · type `exp + 3D particle-resolved continuum electrochemical model + 1D Newman–Tobias porous-electrode δ (impedance TLM · KPFM · DC polarization · XPS · AFM modulus)` · PDF `litdb/inbox/7. Deciphering kinetic bottlenecks thick cathodes hybrid catholyte.pdf` (본문 13 쪽) + SI `litdb/inbox/7. Sup Deciphering kinetic bottlenecks thick cathodes hybrid catholyte.pdf` (본문이 부르는 원래 이름 `ece270201-sup-0001-suppl-data.docx` 의 PDF · 32 쪽 · 그림 S1–S23 · 표 S1–S5 · Supplementary Note 1) · digested `2026-12-18` · status ✅ · **[우리 랩]**

> elements: Li, Ni, Co, Mn, O, P, S, Cl, Zr, C
> methods: exp, continuum electrochemical model (Butler–Volmer · Ohm · Fick), porous-electrode theory (Newman–Tobias), EIS (TLM), DC polarization, AFM-KPFM, AFM force spectroscopy, XPS, SEM, TEM

> **저자**: **Jonghyeok Yun** (1저자) · Junhee Kang · Taeyoung Yoon · Yeokyung Lee · Soo Young Yang · **Jong‐Won Lee\*** (교신) · 우리 랩 (Hanyang University, Division of Materials Science and Engineering · Department of Battery Engineering) · *EcoEnergy* **2026**, 00, e70201 (조기 공개 · Wiley · 오픈 액세스 CC BY) · 접수 2026-07-15 · 수정 2026-11-07 · 승인 2026-11-28 · 참고문헌 63 + SI 참고문헌 S1–S4.
> **이웃 카드 (링크만)**: [`yun2023_deciphering_degradation_halide_vs_sulfide`](yun2023_deciphering_degradation_halide_vs_sulfide.md) (같은 1저자 · 할라이드 대 황화물 복합전극 · 참고 [40]) · [`cha2024_dualcompatible_halide_ncm_lpscl_interface`](cha2024_dualcompatible_halide_ncm_lpscl_interface.md) (랩 · 할라이드 · NCM \| LPSCl 계면 · 참고 [41]) · [`schlautmann2023_se_particle_size_composite_transport`](schlautmann2023_se_particle_size_composite_transport.md) (δ 계산에 쓴 σ_ion,eff · σ_e,eff 의 출처 · SI 참고 S1) · [`stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity`](stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity.md) (후막 두께 방향 리튬화 기울기 · 참고 [45]) · [`kato2018_thick_electrode_assb_cycle_tortuosity`](kato2018_thick_electrode_assb_cycle_tortuosity.md) (후막 율속 · 참고 [30]) · [`kim2025_impedance_decoupling_tlm_assb`](kim2025_impedance_decoupling_tlm_assb.md) (TLM 맞춤 · 참고 [57]) · [`bielefeld2019_microstructural_modeling_composite_cathode`](bielefeld2019_microstructural_modeling_composite_cathode.md) (참고 [32]) · [`minnmann2022_designing_cathodes_solidstate`](minnmann2022_designing_cathodes_solidstate.md) (참고 [34]) · [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) (참고 [35])
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로 (57 장 전부 원해상도). 그림에서만 읽은 값은 전부 **[판독]** 이다.

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

**우리 랩 논문**이다 (윤종혁 · 이종원). 두께 40 · 120 · 200 µm 의 NCM811 : Li₆PS₅Cl (LPSC) : Super C = 82 : 17 : 1 wt% 복합양극에서 **두께가 커질수록 율속이 무너지는 까닭을 '두께 방향 이온 수송'** 으로 가르고 (1D Newman–Tobias δ · 3D 입자 분해 연속체 전기화학 모델 · KPFM · XPS), 캐솔라이트를 Li₂ZrCl₆ (LZC · 0.51 mS cm⁻¹) 와 Cl 과잉 Li₅.₄PS₄.₄Cl₁.₆ (LPSC1.6 · 4.67 mS cm⁻¹) 로 바꿔 **'두께 방향 이온 전도 ↔ 계면 안정' 맞교환**을 보인 뒤, **NCM 에 LZC ≈17 nm 건식 코팅 + LPSC1.6 캐솔라이트** (하이브리드) 로 200 µm 전극 1C 89.7 mAh g⁻¹ 를 낸 실험 + 모델 논문이다.
**DFT 는 없다 · DEM 도 없다.** 우리에게 쓸모는 ① 두꺼운 복합양극의 '두께 방향 이온 수송 한계' 를 정량하는 틀 (δ 식 · 3D 모델 입력표 · KPFM ΔΦ) ② 압밀 조건 (분리막 100 MPa · 복합층 400 MPa · 운전 150 MPa) 과 진밀도 1.64 g cm⁻³ (랩 표준과 같음) ③ 코팅이 '압착 때 접촉을 넓힌다' 는 **검증 안 된 역학 주장** — 우리 DEM 대조 질문의 출발점. 절대값을 우리 DEM 입력으로 옮길 수 있는 것은 **없다** (§7-2).

### 0-1. ★ DFT / DEM 분류 (사용자 요청 *"dft, dem 잘 분류해서"* · *"7번 논문은 우리 랩실 꺼라서 잘 파악해놔줘"*)

| 분류 | 이 논문에 있는 것 | 우리 쪽 자리 | 판정 |
|---|---|---|---|
| **DFT · AIMD · MLIP** | **없음** (계산 화학 0) · 다만 캐솔라이트 LPSC1.6 = **Li₅.₄PS₄.₄Cl₁.₆ = 우리 DFT modelc 명목 조성과 같다** (실험 σ 4.67 mS cm⁻¹ · XRD 소량 Li₂S) | SE · DFT 축 — 값 대조 없음 (실험 펠릿 σ 는 문헌 소환값 · 우리 MLIP σ 와 같은 줄 금지) | ⚠ 조성 일치 표지만 · `comparison_vs_ours.md` 에 행 없음 |
| **연속체 전기화학 모델 (주)** | ① 1D Newman–Tobias 다공 전극 해석 δ (식 1 · SI Note 1 · 식 S1–S6) ② 3D 입자 분해 모델 — 무작위로 쌓은 4 µm NCM (80 면 icosphere) + 사이를 SE 로 채움 · Butler–Volmer · 이온 Ohm · Fick (식 2–4 · 표 S2) | DEM 축의 '수송 단계' (단계 7) 대조 틀 · `comparison_vs_ours_DEM.md` §B | ✅ 방법 · 비판 대상 · 접촉 저항 없는 CONTACT_FREE 부류 |
| **실험 (주)** | 두께별 율속 · ICE · EIS-TLM (R_ion · R_int) · KPFM 일함수 위아래 차 ΔΦ · Ni 2p / P 2p XPS · LZC 건식 코팅 (TEM ≈17 nm) · SEM 이진화 빈틈 4.0 → 2.8 % · AFM 탄성률 LZC 20.1 · LPSC1.6 17.2 GPa · DC 분극 σ_e,eff · 0.5C 100 사이클 | 문헌 소환값 | ✅ 값은 소환값 |
| **DEM 과 닿는 것 (부)** | 압착 100 / 400 MPa · 운전 150 MPa · 진밀도 1.64 · 계산 기공률 18.6 % · SEM 빈틈 % · AFM 탄성률 · '코팅이 압착 때 표면 요철을 받아 준다' 주장 (p.7) · '이산 SE 입자의 미리 만들어진 percolation 망' 서술 (p.2) | `comparison_vs_ours_DEM.md` §B 한 묶음 (입력 아님 위주) | ⚠ **DEM 입력으로 쓰지 않는다** (§7-2) |
| **DEM · MPM · FEM 역학 계산** | 없다 · 입자 접촉 · 변형 · 탈압 · 소성 얘기 없음 | — | 정독 k · l = 말 없음 |

### 0-2. ★ 고른 의도 대조

고른 의도 = 사용자 *"7번 논문은 우리 랩실 꺼라서 잘 파악해놔줘"* + 프로토콜의 DFT / DEM 나눠 쓰기 (2026-12-18 · S8 후보 표 행 없음 · 사용자가 직접 올린 편).

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| 랩 논문을 꼼꼼히 — 조건 · 수치 · 그림을 빠짐없이 | **채움** | 본문 13 쪽 · SI 32 쪽 전수 · 크롭 57 장 원해상도 · §3 · §4 · §10 (원문 어긋남 14 곳) |
| DFT 내용을 가려 적는다 | **없음** | DFT 계산 0 — 조성 일치 (LPSC1.6 = modelc 명목) 만 §7-1 에 표지 |
| DEM 내용을 가려 적는다 | **일부** | DEM 계산 0 · 압밀 조건 · 진밀도 · 기공률 · 탄성률 · 접촉 주장만 (§3-6 · §7-2) — 전부 '입력 아님' |
| SI 누락 확인 | **채움** | 본문이 부르는 그림 S1–S23 · 표 S1–S5 · Note 1 이 SI 에 다 있다 (누락 없음) |

---

## 1. 한 줄 요약

두꺼운 황화물 복합양극의 율속 한계는 계면 반응보다 **두께 방향 이온 수송 (effective ionic transport)** 이 먼저라는 것을 δ (식 1) · 3D 모델 · KPFM ΔΦ (40 µm 0.4 eV → 200 µm 1.1 eV) 로 보이고, 이온 전도가 빠른 LPSC1.6 과 산화 안정한 LZC 의 장점을 **LZC 나노 코팅 NCM + LPSC1.6 캐솔라이트** 로 묶어 200 µm (9.2 mAh cm⁻²) 전극의 0.1C → 1C 용량 차를 146.1 (LZC) → 116.7 (LPSC1.6) → 101.6 mAh g⁻¹ (하이브리드) 로 줄였다 (Fig. 5F [인쇄]).

---

## 2. 메타

| 항목 | 내용 |
|---|---|
| 활물질 | NCM811 (COSMO AM&T · SEM ≈4 µm · Fig. S1) · 코팅 NCM@LZC = NCM : LZC 97 : 3 wt 건식 (Pulverisette 7 · 5 g 묶음 · ZrO₂ 5 mm 20 g + 2 mm 25 g · 200 rpm 60 min · 손 혼합 뒤) · TEM 코팅 ≈17 nm [인쇄 p.7] |
| SE | LPSC = Li₆PS₅Cl (자체 합성 · 600 rpm 10 h · 0.98 mS cm⁻¹ · Fig. S4) · LPSC1.6 = Li₅.₄PS₄.₄Cl₁.₆ (같은 방법 · 4.67 mS cm⁻¹) · LZC = Li₂ZrCl₆ (LiCl + ZrCl₄ 700 rpm 12 h · 0.51 mS cm⁻¹) [인쇄 p.5 · p.10] |
| 복합양극 | NCM : SE : Super C = 82 : 17 : 1 wt% · vortex mixer (AVM-10) ZrO₂ 볼 1 개 30 min · 코팅 NCM 은 코팅 질량 뺀 NCM 기준으로 비율 맞춤 [인쇄 p.10] |
| 셀 | PEEK 몰드 · LPSC 100 mg 펠릿 **100 MPa** → 복합양극 (NCM 9.6–48.0 mg cm⁻²) 얹고 **400 MPa** → In · Li 박 → 운전 중 **150 MPa** 유지 · NCM \|\| Li–In [인쇄 p.10 · `txt_p11_cell_assembly_400_150MPa.png`] |
| 이름 | T(40) · T(120) · T(200) = 두께 ≈40 · 120 · 200 µm · `/` 뒤 = 캐솔라이트 · `@LZC` = 코팅 NCM |
| 연구 유형 | 실험 + 1D 다공 전극 해석 + 3D 입자 분해 연속체 전기화학 모델 (소프트웨어 [미확인]) |
| 질문 | 두꺼운 복합양극의 율속을 막는 것이 이온 수송인가 계면인가 · 둘을 한꺼번에 푸는 캐솔라이트 설계는 |
| 랩 이웃 | 같은 1저자 [Yun 2023 ESM] 이 할라이드 대 황화물 '계면 반응 대 이온 수송' 을 얇은 전극에서 갈랐고, 이 논문은 그 축을 **두께** 로 옮겼다 |

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. 두께 · 적재량 · 부피 분율 (표 S1 · Fig. 1A–C · SI Note 1)

| 항목 | 값 | 위치 · 표지 |
|---|---|---|
| 조성 | 82 / 17 / 1 wt% · NCM 200 mAh g⁻¹ (참고 S2) · ρ NCM 4.79 · SE **1.64** (참고 S3) · 탄소 2.1 g cm⁻³ (참고 S4) | 표 S1 [인쇄] |
| 기공률 | **18.6 % "Calculated"** (적재량 · 두께 · 조성 · 진밀도로 계산 · 잰 값 아님) | 표 S1 · p.4 [인쇄] |
| 고체 기준 부피 분율 | NCM **61.22** · SE **37.07** · 탄소 **1.70 vol%** (기공 뺀 고체만 100 %) | SI Note 1 · p.11 [인쇄] · 재현 61.22 / 37.07 / 1.70 [카드 산술] |
| 전체 부피 기준 | NCM ≈49.8 · SE ≈30.2 · 탄소 ≈1.4 · 기공 18.6 % | [카드 산술] = 고체 분율 × 0.814 |
| NCM 적재량 | T(40) 9.6 · T(120) ≈28.8 · T(200) 48.0 mg cm⁻² | 9.6 · 48.0 [인쇄 p.10] · 28.8 [카드 산술 = 5.76 mA cm⁻² ÷ 0.2] |
| 두께 (계산) | 40.2 · 120.6 · 201 µm | [카드 산술] L = m_NCM / (0.82 × ρ_bulk) · ρ_bulk = 고체 진밀도 혼합 × 0.814 ≈ 2.91 g cm⁻³ |
| 두께 (SEM 단면) | ≈39 · 121 · 201 µm | Fig. 1B [판독 · 그림 글자] |
| 이론 면 용량 (= 1C 전류) | 1.92 · 5.76 · 9.60 mAh cm⁻² | SI Note 1 [인쇄 j] · Fig. 1A |

### 3-2. 두께별 성능 — 캐솔라이트 LPSC (Fig. 1C–E · S5 · p.2–4)

| 항목 | T(40)/LPSC | T(120)/LPSC | T(200)/LPSC | 위치 · 표지 |
|---|---|---|---|---|
| 0.1C 첫 방전 면 용량 | ≈1.84 | ≈5.2 | ≈8.09 mAh cm⁻² | Fig. 1C [그림 글자 · 판독] |
| 첫 쿨롱 효율 | 75.3 % | 74.4 % | 73.1 % | p.2 [인쇄] |
| 0.1C − 1C 용량 차 | **88.8** | ≈119.0 | **130.7 mAh g⁻¹** | p.4 [인쇄] · 120 µm 는 Fig. 1E [판독] |
| 1C 방전 | — | — | **37.9 mAh g⁻¹** | 초록 [인쇄] |
| 0.1C 방전 (환산) | — | — | ≈168.6 mAh g⁻¹ | [카드 산술] = 37.9 + 130.7 · 8.09 ÷ 0.048 = 168.5 와도 맞음 |

### 3-3. δ (1D Newman–Tobias · 식 1 · SI Note 1 · Fig. 1F–G)

- 식 (1) **δ = L\|j\| (α n_e F / RT)(1/σ_e,eff + 1/σ_ion,eff)** · T 298.15 K · L (cm) · j (A cm⁻²) [인쇄 · `eq_01_delta_newman_tobias.png` · `eq_S01_delta.png`]
- 입력: **σ_ion,eff 0.25 mS cm⁻¹ · σ_e,eff 0.40 mS cm⁻¹ = 참고 S1 (Schlautmann 2023) 값** — 이 논문에서 잰 값이 아니다 · 입경 LPSC 1 µm · NCM 4 µm "recorded as microstructural inputs" (δ 식에는 안 들어간다) [인쇄 SI p.8 · `txt_pS8_sigma_inputs.png`]
- 점검값: δ = **0.972 · 8.744 · 24.288** (L = 40 · 120 · 200 µm · j = 1.92 · 5.76 · 9.60 mA cm⁻²) [인쇄 SI p.9 · `txt_pS9_delta_checkpoints.png`]
- 재현: α n_e = **0.5** 일 때 0.972 · 8.744 · 24.288 이 그대로 나온다 (F/RT = 38.92 V⁻¹ · 1/σ 합 6500 Ω cm) [카드 산술] — **α · n_e 값은 원문에 없다** [미확인]
- 분포 식: ε = Lj(αn_eF/RT)/σ_ion,eff · dj/dy = (2θ²/δ) sec²(θy − ψ) · ψ = tan⁻¹(ε/2θ) · tanθ − 2δθ/(4θ² − ε(δ − ε)) = 0 · y = 0 분리막 쪽 · y = 1 집전체 쪽 [인쇄 SI p.9 · `eq_S03`–`eq_S06`]
- 가정: 두께가 달라도 조성 · 겉보기 밀도가 같다 (SI p.8–9 [인쇄])

### 3-4. 3D 입자 분해 모델 (표 S2 · Fig. 2A–D · 3E · S6 · S7 · S14–S16 · p.4 · p.11)

| 입력 | 값 | 위치 · 표지 |
|---|---|---|
| 전극 상자 (L×W×H) | 20 × 20 × **40** · 20 × 20 × **200** µm | 표 S2 [인쇄] |
| 분리막 상자 | 20 × 20 × 60 µm | 표 S2 [인쇄] |
| NCM | 지름 **4 µm** · 80 면 icosphere · "SEM-informed particle sizes centered around approximately 4 µm" · 무작위 쌓기 → 사이를 SE 로 채움 | 표 S2 · p.4 · p.11 [인쇄] |
| 입자 수 | ≈238 · ≈1190 개 (전체 부피 NCM 49.8 % 일 때) · ≈292 · ≈1461 개 (기공 없이 고체 61.22 % 일 때) | [카드 산술] · 원문 없음 |
| i₀ | 양극 10 · 음극 100 A m⁻² | 표 S2 [인쇄] |
| D (NCM) | 5 × 10⁻¹³ m² s⁻¹ | 표 S2 [인쇄] |
| 전자 전도도 | **100 mS cm⁻¹** | 표 S2 [인쇄] — δ 의 0.40 · 측정 ≈3.0 과 다르다 (§10) |
| "Bulk ionic conductivity" | 2.7 mS cm⁻¹ | 표 S2 [인쇄] · 어느 상인지 [미확인] |
| 캐솔라이트 σ | 40 µm: LPSC 0.98 · 200 µm: LZC 0.51 · LPSC 0.98 · LPSC1.6 4.7 mS cm⁻¹ | 표 S2 [인쇄] |
| 지배식 | Butler–Volmer (식 2 · α_a) · i_ion = −σ_ion∇φ_SE (식 3) · Fick (식 4) | p.11 [인쇄 · `eq_02`–`eq_04`] |
| 경계 | 집전체 · Li 금속 음극 = 평면 경계 (실험 셀은 Li–In) | p.11 [인쇄] |
| 기공 | "incorporated an experimentally calculated porosity of 18.6 %" — 기하에 빈 상으로 넣었는지 [미확인] | p.11 [인쇄] |

| 결과 (1C 충전) | 값 | 위치 · 표지 |
|---|---|---|
| T(200)/LPSC c_Li 범위 | ≈1.7 × 10⁴ – 4.7 × 10⁴ mol m⁻³ (분리막 쪽이 더 많이 빠짐) | Fig. 2A [판독] |
| j_local 색 범위 | 0 – 1.5 A m⁻² | Fig. 2B [판독] |
| 위치별 전류 T(200)/LPSC | 분리막 쪽 (bottom) ≈4.9 A m⁻² 에서 시작 · 끝 ≈0.42 h | Fig. 2C [판독] |
| SE 전위 T(200)/LPSC | 한 곡선 ≈0.68 V 까지 오름 · 가운데 ≈0.54 · 다른 끝 ≈0.06 V (평탄) | Fig. 2D [판독] · 색 순서 문제 §10 |
| T(200)/LZC 위치별 전류 | bottom ≈23 A m⁻² 에서 시작 → ≈4 로 줄어듦 | Fig. S15 [판독] |
| T(200)/LPSC1.6 위치별 전류 | ≈2 A m⁻² 평탄 (위치 차 거의 없음) | Fig. S15 [판독] |
| T(200)/LZC SE 전위 | Top ≈0.64 · Middle ≈0.52 · Bottom ≈0.05 V | Fig. S16 [판독] |
| T(200)/LPSC1.6 SE 전위 | ≈0.2–0.25 V 평탄 | Fig. S16 [판독] |

### 3-5. 캐솔라이트 · 코팅 · 임피던스 (Fig. 3 · 5 · 표 S3–S5 · S11 · S12 · S19–S23)

| 항목 | 값 | 위치 · 표지 |
|---|---|---|
| σ (펠릿 EIS) | LPSC1.6 **4.67** · LZC **0.51** · LPSC 0.98 mS cm⁻¹ | p.5 · Fig. S4 [인쇄] · 측정 압력 · 두께 [미확인] |
| 산화 안정 | LZC ≈4.0 V · 황화물 < 3.0 V vs Li/Li⁺ (인용 [52, 53]) | p.5 [인쇄 · 문헌값] |
| 표 S3 — R_ion / R_int (Ω cm²) · CPE (mF s^η−1 cm⁻²) · η | LZC T(40) **4.0 / 18.2** / 0.3 / 0.61 · LZC T(200) **14.1 / 7.1** / 84.4 / 0.50 · LPSC1.6 T(40) **0.6 / 24.7** / 0.4 / 0.58 · LPSC1.6 T(200) **1.6 / 11.4** / 2.0 / 0.61 | 표 S3 [인쇄 · `tab_S3.png`] |
| 표 S4 — T(200)@LZC/LPSC1.6 | R_ion **1.5** · R_int **6.3** Ω cm² · CPE 2.0 · η 0.7 | 표 S4 [인쇄] |
| 표 S5 — 0.5C 100 사이클 뒤 (CPE 단위 µF) | LZC 18.8 / 28.1 / 224.3 / 0.5 · LPSC1.6 2.7 / **51.5** / 177.6 / 0.5 · 하이브리드 2.0 / **23.8** / 360.4 / 0.6 | 표 S5 [인쇄] |
| 0.1C (T(40)) | LZC **194.7** · LPSC1.6 **183.4 mAh g⁻¹** | p.6 [인쇄] |
| 하이브리드 T(200)@LZC/LPSC1.6 | 0.1C **191.3 mAh g⁻¹ (9.2 mAh cm⁻²)** · 1C **89.7** · 2C **49.4** | p.8 · Fig. S21 [인쇄] |
| 0.1C − 1C 차 | LZC 146.1 · LPSC1.6 116.7 · 하이브리드 101.6 mAh g⁻¹ | p.8 · Fig. 5F [인쇄] · 하이브리드 191.3 − 101.6 = 89.7 맞음 [카드 산술] |
| 0.5C 30 °C 수명 | 첫 방전 44.0 · 91.1 · 115.8 mAh g⁻¹ (LZC · LPSC1.6 · 하이브리드) · 하이브리드 100 사이클 유지 **73.8 %** (≈85.5 mAh g⁻¹) | p.8 · Fig. 5G [인쇄] · 85.5 [카드 산술] |
| σ_e,eff (DC 분극 · SS 차단) | T(200)/LPSC1.6 **3.02** · 코팅 **2.96 mS cm⁻¹** · 5 · 10 · 15 · 20 mV × 500 s | p.8 · p.10 · Fig. S20 [인쇄] |

### 3-6. 미세구조 · 역학 · KPFM (Fig. 2E–F · 3F–G · 4 · 5A–B · S17 · S18)

| 항목 | 값 | 위치 · 표지 |
|---|---|---|
| SEM 이진화 빈틈 | T(200)/LPSC1.6 **4.0 %** → 코팅 **2.8 %** (회색조 → 이진 지도 · 참고 [59]) | p.7 · Fig. S17 [인쇄] — 표 S1 18.6 % 와 정의가 다르다 |
| AFM 탄성률 (pinpoint force spectroscopy · Si 탐침) | LZC **20.1 ± 0.4** · LPSC1.6 **17.2 ± 0.2 GPa** · NCM811 120–150 GPa (인용 [60, 61]) | p.7 · Fig. S18 [인쇄 · `txt_p11_kpfm_modulus_method.png`] · 지도 색 축 1–100 GPa 로그 · 2 µm 막대 [판독] |
| ΔΦ (KPFM 위아래 일함수 차 · 충전 뒤) | T(40)/LPSC **0.4** · T(200)/LPSC **1.1** · T(200)/LPSC1.6 **0.6** · T(200)@LZC/LPSC1.6 **0.6 eV** | p.4 · p.6 · p.8 [인쇄] |
| 평균 Φ (top / bottom) | T(40) ≈5.5 / 5.9 · T(200)/LPSC ≈4.7 / 5.8 · T(200)/LPSC1.6 ≈5.0 / 5.6 · 하이브리드 ≈5.2 / 5.8 eV | Fig. 2F · 3G · 5B [판독] |
| KPFM 주사 크기 | 방법: 5 µm × 5 µm · Fig. 2E 축 0–5 µm · Fig. 3F · 5A 축 0–2 µm | p.10 [인쇄] · 그림 [판독] — §10 |
| XPS (충전 뒤) | T(200)/LPSC top 에 Ni²⁺ 몫 더 큼 (덜 탈리튬) · P 2p 분해물 (P₂Sₓ · PO₄³⁻) 은 위아래 차 없음 | Fig. S8 · S9 · p.4 [인쇄 서술] |
| 코팅 역학 주장 | *"During electrode pressing, the conformal coating accommodates local surface asperities and promotes continuous interfacial connectivity"* | p.7 [인쇄 · `txt_p7_modulus_pressing_claim.png`] — 시험 없음 |

---

## 4. 방법 ★ (p.10–11 · SI Note 1 · 표 S1 · S2)

- **재료 합성**: LPSC · LPSC1.6 = Li₂S + P₂S₅ + LiCl 600 rpm 10 h (Pulverisette 7 PL) · LZC 700 rpm 12 h · NCM@LZC 건식 코팅 (§2)
- **셀**: PEEK 몰드 · 100 MPa 분리막 · 400 MPa 복합층 · 150 MPa 운전 · Li–In 음극 · 2.5–4.3 V vs Li/Li⁺ · 충전 CC-CV · 방전 CC · 율 0.1–1C (하이브리드 2C 까지) · 수명 0.5C 30 °C (율 시험 온도 [미확인])
- **EIS**: VSP-300 · "7–5 mHz" (오기로 보임 · §10) · 5 mV · TLM 등가회로 (Fig. S12 · 인용 [57, 58]) → R_ion · R_int · CPE
- **DC 분극**: SS 이온 차단 · 5 / 10 / 15 / 20 mV 계단 각 500 s → σ_e,eff
- **KPFM · AFM**: 연마 단면 · 드라이룸 · 5 × 5 µm (방법) · 탄성률 pinpoint force spectroscopy (Si 탐침) · 맞춤 모형 [미확인]
- **δ**: §3-3 · 문헌 σ (참고 S1) 입력 · α n_e 미기재
- **3D 모델**: §3-4 · 입자 쌓기 알고리즘 · 소프트웨어 · 메시 · 수렴 · 경계 조건 상세 [미확인]

---

## 5. Figure set ★ (크롭 57 장 = `litdb/figures/yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16/`)

| Fig | 내용 | 우리 활용 |
|---|---|---|
| `fig_1` | (A) 적재량–두께–면 용량 (B) 단면 SEM 40 / 120 / 200 µm (C) 0.1C 첫 충방전 (D) 율 0.1–1C (E) 0.1C · 1C 용량 대 두께 (F) δ 별 반응 분포 (G) δ 지도 (두께 × 전류) | ★ δ 틀 · 두께 효과 |
| `fig_2` | 3D 모델 c_Li · j_local (0.1 · 1C · 40 / 200 µm) · 위치별 전류 · SE 전위 · KPFM 지도 · ΔΦ 막대 | ★ 두께 방향 기울기 · 2D 색 순서 문제 (§10) |
| `fig_3` | LZC · LPSC1.6 Nyquist · R_ion / R_int 막대 · 율 · 3D 모델 (LZC · LPSC1.6) · KPFM T(200)/LPSC1.6 | 맞교환의 근거 |
| `fig_4` | 건식 코팅 모식 · SEM–EDS · TEM ≈17 nm · 단면 SEM (빈틈) | 코팅 · 접촉 주장 |
| `fig_5` | KPFM 하이브리드 · R_ion / R_int 셋 비교 · 0.1C 충방전 · 율 · 0.1C / 1C 차 · 0.5C 수명 · XPS | 결과 본체 |
| `fig_6` | 세 설계 모식 | 개념도 |
| `fig_S1`–`fig_S4` | NCM SEM · LPSC SEM–EDS · XRD · LPSC Nyquist | 재료 확인 |
| `fig_S5` | T(40 / 120 / 200)/LPSC 율 충방전 곡선 | 두께 효과 |
| `fig_S6` | 3D 기하 T(40) · T(200) (구 기둥 + SE 채움) | ★ 모델 기하 — 압밀 · 접촉 없음 |
| `fig_S7` | 모델 충전 전압 0.1 · 1C | 모델 검증 (정성) |
| `fig_S8` · `fig_S9` | Ni 2p · P 2p 위아래 XPS | 두께 방향 SOC 차 |
| `fig_S10`–`fig_S13` | XRD · Nyquist · 등가회로 · 율 곡선 (LZC · LPSC1.6) | TLM 회로 |
| `fig_S14`–`fig_S16` | 모델 전압 · 위치별 전류 · SE 전위 (LZC · LPSC1.6) | Fig. 2D 와 색 순서 대조 |
| `fig_S17` | 단면 SEM 이진화 (4.0 · 2.8 %) | 빈틈 정의 |
| `fig_S18` | AFM 탄성률 지도 · 분포 (LZC · LPSC1.6) | DEM 입력 금지 (§7-2) |
| `fig_S19`–`fig_S23` | 하이브리드 Nyquist · DC 분극 · 하이브리드 율 · 100 사이클 뒤 Nyquist · R_ion / R_int | 결과 |
| `tab_S1`–`tab_S5` (손으로 다시 자름) | 계산 입력 · 3D 모델 입력 · TLM 맞춤 셋 | ★ 입력표 |
| `eq_01`–`eq_04` · `eq_S01`–`eq_S07` | δ · Butler–Volmer · Ohm · Fick · 부피 분율 · ε · dj/dy · ψ · θ · σ_e,eff | 정의 대조 |
| `txt_*` 12 장 | σ 문단 · δ 정의 · 빈틈 · 탄성률 · 압착 주장 · 168.5 문단 · KPFM 방법 · 셀 조립 · EIS 주파수 · 모델 기하 · 참고 [10] [11] 중복 · SI σ 입력 · δ 점검값 | 근거 문단 |

---

## 6. Post-processing ★

- **무엇**: 위치별 (top · middle · bottom) 전류 · SE 전위 시계열 (Fig. 2C–D · S15 · S16) · c_Li · j_local 3D 색 지도 · δ 등고선 지도 (두께 × 전류 격자) · KPFM 평균 Φ 와 위아래 차 ΔΦ · TLM R_ion · R_int · SEM 이진화 빈틈 % · AFM 탄성률 분포
- **'위치' 정의**: bottom = 분리막 쪽 · top = 집전체 쪽 (p.4 본문 · SI Note 1 의 y = 0 분리막) — 위치별 값을 뽑은 높이 · 평균 구역 [미확인]
- **도구**: 이진화 문턱 · 소프트웨어 [미확인] · KPFM 평균 영역 [미확인]

---

## 7. 우리 대비

### 7-1. 우리 DFT 대비 → `our_dft_baseline.md`

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 계산 | 없음 | — | DFT 값 대조 없음 |
| 조성 | 캐솔라이트 LPSC1.6 = **Li₅.₄PS₄.₄Cl₁.₆** (실험 · XRD 소량 Li₂S) | modelc Li₅.₄PS₄.₄Cl₁.₆ (명목 조성 같음 · 우리는 계산 구조) | 표지만: 실험 σ 4.67 mS cm⁻¹ 은 문헌 소환값 · 우리 MLIP-MD σ 와 같은 표에 넣지 않는다 (측정 조건 · 압력 · 두께 미기재) |
| 산화 안정 | LZC ≈4.0 V · 황화물 < 3.0 V (인용) | 우리 ESW (canonical_registry) | 값을 옮기지 않는다 — 인용 문헌값 · 우리 쪽 값은 위치만 |

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 · 옮기지 않는 이유)

| 이 논문 | 우리 DEM / MPM 의 자리 | 판정 |
|---|---|---|
| 분리막 100 MPa · 복합층 400 MPa · 운전 150 MPa | 우리 가압 계획 (단계 4–6) | 압착 조건 · 기공률 · 두께 측정이 따로 없다 → 대조값 아님 · '400 MPa 로 누른 복합층' 이라는 조건 꼬리표만 |
| 진밀도 SE **1.64 g cm⁻³** (참고 S3) | 랩 표준 1.64 g cm⁻³ | **같다** — 이 값으로 계산한 18.6 % 는 우리 정의와 같은 계산식 꼴 |
| 기공률 **18.6 % (계산 · 복합층)** | 랩 표준 순수 SE 기공률 10–13 % | **같은 양이 아니다** — 복합층 (NCM 82 wt%) · 겉보기 두께 기반 계산 · 순수 SE 측정 아님 · 같은 표 금지 |
| SEM 이진화 빈틈 4.0 → 2.8 % | 우리 기공률 연산자 (단계 0) | 단면 2D 영상 · 문턱 미기재 · 18.6 % 와 6 배 차 → 정의 묶음 사례로만 |
| AFM 탄성률 LZC 20.1 · LPSC1.6 17.2 GPa | 우리 DEM E_eff 1.35 GPa (18× 연화) · MPM E 1.53 GPa | **다른 양** — 국소 압흔 탄성률 (영 탄성률 근처) ↔ 우리 E_eff 는 압밀 곡선 맞춤용 연화값 · 옮기지 않는다 |
| 3D 모델 = 강체 구 무작위 쌓기 + SE 연속 채움 | 우리 STEP3 복셀 FV (CONTACT_FREE · CL-81) | 같은 가지 — 접촉 협착 · 입계 저항 없음 · 압밀 · 변형 없음 · 우리 DEM 접촉망 (Holm 간선) 이 내는 몫이 없다 |
| 코팅이 압착 때 요철을 받아 접촉을 넓힌다 (p.7) | 우리 접촉 법칙 R 축 (R2 미끄럼 · 소성 접촉) | **검증 안 된 주장** — 접촉 면적 · 압력 · 변형 측정 없음 · 우리가 시험할 질문으로만 |

**DEM 한계 문장 (i)–(iv)** — (i) DEM 한계 문장: 없음 (DEM 을 쓰지 않는다) · (ii) 소성 · 대변형이 어려운 이유: 없음 · (iii) 2D 대 3D · 2D → 3D: 없음 (모델은 처음부터 3D) · (iv) 탈압: 없음. 닿는 문장은 둘뿐: *"ionic transport in sulfide-based ASSBs is confined to pre-established percolation networks formed by discrete SE particles, increasing electrode thickness … magnifies tortuosity and contact heterogeneity"* (p.2 [인쇄]) · 위 p.7 압착 주장.

**절대값 전이성 (머리 요약)**: 전이 0 — 문헌 σ 입력 (δ) · 모델 입력은 인용 · 맞춤값 · 실험 값은 셀 하나씩 (반복 · 오차 없음, 탄성률만 ±) · 압착 조건만 꼬리표로 쓴다.

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 이 논문이 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (기공률 연산자 · 판정 기준) | 같은 셀에 두 기공 정의가 나란히 (계산 18.6 % ↔ SEM 이진화 4.0 %) — 연산자 정의를 같이 적어야 한다는 사례 | 순수 SE 기공률 · 압력별 곡선 없음 |
| 단계 1–3 (MPM 메모리 · 2D 코드 · 접촉 표현 시험) | — | 입자 역학 계산 없음 |
| 단계 4 (순수 SE 를 눌러 항복 세기 맞춤) | 분리막 100 MPa 한 점 · 진밀도 1.64 (랩 표준과 같음) | 압력–밀도 곡선 · 탈압 측정 없음 |
| 단계 5–6 (복합 가압 · 탈압) | 복합층 400 MPa · 82 : 17 : 1 wt% · 두께 40–200 µm · 계산 기공률 18.6 % · 코팅 뒤 SEM 빈틈 감소 4.0 → 2.8 % (방향) | 압밀 곡선 · 탈압 · 접촉 면적 · 탄성 회복 없음 |
| 단계 7 (눌린 구조의 수송) | ★ 두께 방향 이온 수송 정량 틀: δ (식 1) · 3D 모델 입력표 (표 S2) · R_ion (TLM) · ΔΦ — 우리 σ_ion 결과를 '두께 L 에서 반응이 고른가' 로 옮기는 다리 (δ 에 우리 σ_ion,eff 를 넣으면 같은 식으로 두께 한계를 말할 수 있다 [카드 해석]) | σ_ion,eff 를 이 논문이 직접 재지 않았다 (문헌값) · tortuosity 값 없음 |
| 후보 D0 (지금의 DEM) | 말 없음 · 다만 3D 모델 기하 (강체 구 + SE 채움) 가 '압밀 없는 침대' 의 한계 예 | — |
| 후보 A′-0 · A · A′ · B · C · C′ · M0 | 말 없음 | — |
| U0–U6 | — | — |
| R1–R7 | 코팅이 접촉을 넓힌다는 주장 → R 축 (부드러운 껍질 · 소성 접촉) 시험 질문 | 접촉 법칙 · 값 없음 |
| DEM 한계 (k) · 소성이 어려운 이유 (l) | **말 없음** | — |

랩 기준 숫자 (순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³) 중 **진밀도 1.64 는 이 논문 입력과 같고**, 기공률은 복합층 계산값 18.6 % 뿐이라 견줄 문헌 값이 **없다**.

---

## 9. 적용 인사이트 (행동)

- ① **우리 σ_ion,eff 결과를 δ 로 한 번 더 말한다** — δ = L\|j\|(αn_eF/RT)(1/σ_e + 1/σ_ion) 에 우리 압밀 구조의 σ 를 넣으면 '몇 µm · 몇 mA cm⁻² 까지 반응이 고른가' 가 나온다. α n_e (0.5) 와 σ_e 를 같이 밝혀야 한다 (이 논문은 둘 다 문헌 · 미기재).
- ② **3D 입자 분해 모델의 입력표 (표 S2) 는 압밀 없는 CONTACT_FREE 기하** — 우리 DEM 압밀 구조를 같은 전기화학 모델에 넣는 비교가 '접촉 · 압밀이 두께 방향 수송에 주는 몫' 을 가르는 실험이 된다 [카드 해석].
- ③ **기공률을 인용할 때 정의를 같이 싣는다** — 같은 논문 안에서 18.6 % (계산) 와 4.0 % (SEM 이진화) 가 나란하다.
- ④ **'코팅이 압착 때 접촉을 넓힌다' 는 우리 DEM / MPM 으로 시험할 수 있는 질문** — 부드러운 얇은 껍질 (E 20 GPa 대 NCM 120–150 GPa) 이 접촉 면적을 얼마나 바꾸는지. 이 논문은 증거가 SEM 빈틈 4.0 → 2.8 % 하나다.

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지)

1. **168.5 mAh g⁻¹ (8.1 mAh cm⁻²) — "uncoated T(200)/LPSC1.6" 값으로 적혔지만** (p.8 [인쇄 · `txt_p9_capacity_191_vs_168.png`]) T(200)/**LPSC** 의 0.1C (37.9 + 130.7 = 168.6 · 8.09 mAh cm⁻²) 와 같고, Fig. 5F · 3D 의 T(200)/LPSC1.6 0.1C 는 ≈165 mAh g⁻¹ 로 읽힌다 [판독] — 원문 대조 필요.
2. **Fig. 2D (T(200)/LPSC) 와 Fig. S16 (T(200)/LZC) 의 위치 색 순서가 반대** — 2D 에서는 bottom (분리막 쪽) 색 곡선이 ≈0.68 V 로 오르고 top 색이 ≈0.06 V 평탄, S16 에서는 Top 이 ≈0.64 V 로 오르고 Bottom 이 ≈0.05 V 평탄 [판독]. 본문 (p.4) 은 "separator-side region maintains a relatively high electrolyte potential" 로 2D 쪽 — 둘 중 하나는 범례가 뒤바뀌었다.
3. **ΔΦ 0.6 eV 가 코팅 전후 같다** — T(200)/LPSC1.6 0.6 (p.6) · T(200)@LZC/LPSC1.6 0.6 (p.8). 본문의 "substantially improved through-thickness uniformity … reduction of approximately 0.5 eV" 는 **LPSC 대비** 이고 코팅 효과는 KPFM 에서 안 보인다.
4. **KPFM 주사 크기** — 방법 5 µm × 5 µm (p.10) 인데 Fig. 3F · 5A 축은 0–2 µm [판독].
5. **EIS 주파수 범위 "7–5 mHz"** (p.10) — 위 끝이 빠진 오기로 보인다 (MHz 단위 [추정]).
6. **참고문헌 [11] 의 제목 · DOI 가 [10] 과 같다** (`aenm.202203841` · `txt_p12_ref10_11_duplicate.png`) — 하나는 다른 논문이어야 한다.
7. **참고문헌 [44] (Hartel 2026)** — 저널 이름은 *Angew. Chem. Int. Ed.* 인데 DOI `10.1002/ange.2890151` 는 독일어판 (*Angew. Chem.*) 접두어.
8. **참고문헌 [59] (Jung 2023 thioantimonate argyrodite 합성)** 를 SEM 이진화 빈틈 방법의 근거로 인용 — 방법 원전이 아닐 수 있다.
9. **σ_e 입력이 셋** — δ 0.40 mS cm⁻¹ (문헌 S1) · 3D 모델 100 mS cm⁻¹ · 이 논문 측정 3.02 mS cm⁻¹ (DC 분극). δ 의 저항 합 6500 Ω cm 중 전자 항이 2500 (38 %) 이라 결과가 σ_e 선택에 기댄다 [카드 산술] · 측정 3.02 를 넣으면 δ(200 µm, 1C) ≈ 24.3 → 16.2 [카드 산술].
10. **σ_ion,eff 0.25 도 문헌값** (Schlautmann 2023 · 다른 LPSC · 다른 조성 · 다른 압력) — 두께별 δ 는 이 논문 전극의 측정이 아니다 · α n_e = 0.5 미기재.
11. **3D 모델 음극 = Li 금속 평면 경계** 인데 실험 셀은 Li–In · "Bulk ionic conductivity 2.7 mS cm⁻¹" 이 어느 상인지 없다 · 기공 18.6 % 를 기하에 넣었는지 불명 · 소프트웨어 · 메시 · 입자 쌓기 방법 · 입경 분포 ("centered around approximately 4 µm" ↔ 표 S2 단일 4 µm) 미기재.
12. **표 S3 LZC T(200) CPE 84.4 mF** — 다른 셀 (0.3–2.0) 보다 40 배 이상 튄다 · 표 S3 · S4 는 mF, 표 S5 는 µF 단위.
13. **기공 · 빈틈 정의 둘** — 18.6 % (계산) ↔ 4.0 / 2.8 % (SEM 이진화 · 단면 한 장 · 문턱 미기재) · 코팅이 '접촉을 넓혔다' 는 근거가 이 2D 비율 하나다. 코팅 두께는 최적화하지 않았다고 원문이 밝힌다 (p.7).
14. **반복 · 오차 없음** — 율 · EIS · KPFM · 수명이 셀 하나씩으로 보인다 (탄성률만 ±) · 율 시험 온도 미기재 · 압력은 150 MPa 고정 (압력 의존 없음).

---

## 11. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- "In 82:17:1 wt% NCM811–Li₆PS₅Cl–carbon cathodes, increasing thickness from 40 to 200 μm widened the 0.1C–1C capacity gap from 88.8 to 130.7 mAh g⁻¹ and the KPFM top-to-bottom work-function difference from 0.4 to 1.1 eV (*EcoEnergy* 2026, e70201)."
- "Replacing the Li₆PS₅Cl catholyte with Li₅.₄PS₄.₄Cl₁.₆ and coating NCM with ≈17 nm Li₂ZrCl₆ gave 191.3 mAh g⁻¹ (9.2 mAh cm⁻²) at 0.1C and 89.7 mAh g⁻¹ at 1C for a 200 μm cathode (same study; 400 MPa pressing, 150 MPa stack pressure)." (값 = 문헌 소환값 · 우리 값과 같은 줄 금지)

---

## 12. [미확인] 목록 (본문 13 쪽 + SI 32 쪽 전수에 없음)

- α · n_e 값 (δ 재현은 α n_e = 0.5 일 때)
- 3D 모델: 소프트웨어 · 메시 · 수렴 · 입자 쌓기 알고리즘 · 입경 분포 · 기공을 기하에 넣었는지 · "Bulk ionic conductivity 2.7" 의 상 · 전자 전도도 100 의 근거
- 펠릿 σ 측정 압력 · 두께 · 온도 · 율 시험 온도
- KPFM 평균 영역 · 탐침 · 탄성률 맞춤 모형 · 압흔 깊이
- SEM 이진화 문턱 · 영상 수 · 면적
- 셀 반복 수 · 오차 · TLM 맞춤 오차
- 각 두께의 실측 기공률 · 압밀 뒤 두께 측정 방법

---

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄 · litdb 에 카드 없음 확인)

- [44] J. Hartel, L. Ketter, E. Schlautmann, et al., "On the Role of Reaction Current Distribution to Attain Competitive Solid-State Batteries," *Angewandte Chemie International Edition* 65, no. 20 (2026): e2890151. — δ 식을 황화물 복합양극에 옮긴 원전 · 우리 σ_ion,eff 를 두께 한계로 옮길 때 기준 (DOI 접두어 문제 §10)
- [33] H.-S. Kim, J. Y. Jung, K. Kim, et al., "Functionalized Electrode Additive for Simultaneously Reinforcing Chemo-Mechanical Properties of Millimeter-Thick Dry-Electrode for High-Energy all-Solid-State Batteries," *Advanced Energy Materials* 14 (2024): 2303965. — 57.7 mg cm⁻² 빈틈 없는 건식 후막 · 압력 균일 서술 (DEM 압밀 · 건식 공정 축)
- [58] M. S. R. Limon, C. W. Duffee, and Z. Ahmad, "Constriction and Contact Impedance of Ceramic Solid Electrolytes," *ACS Energy Letters* 10, no. 4 (2025): 1999–2006. — 협착 · 접촉 임피던스 (우리 Holm 간선 접촉망과 직접 닿음)
- [47] M. Otoyama, T. Yamaoka, H. Ito, et al., "Visualizing Local Electrical Properties of Composite Electrodes in Sulfide All-Solid-State Batteries by Scanning Probe Microscopy," *Journal of Physical Chemistry C* 125, no. 5 (2021): 2841–2849. — KPFM 으로 복합전극 국소 상태 읽기 (ΔΦ 해석의 근거)
- [53] J. S. Kim, S. Jung, H. Kwak, et al., "Synergistic Halide-Sulfide Solid Electrolytes for Ni-Rich Cathodes Design Guided by Digital Twin for all-Solid-State Li Batteries," *Energy Storage Mater* 55 (2023): 193–204. — 할라이드 + 황화물 혼합 설계 · 디지털 트윈 (`kim2024_digital_twin_acsenergyletters` 와 다른 편)

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 서지: 본문 첫 쪽 (저자 여섯 · 제목 · *EcoEnergy* 2026 · 00 · e70201 · DOI 10.1002/ece2.70201 · 접수 2026-07-15 · 수정 2026-11-07 · 승인 2026-11-28 · 교신 이종원) 확인.
- SI 완결: 본문이 부르는 그림 S1–S23 · 표 S1–S5 · Supplementary Note 1 이 SI 32 쪽에 다 있다 — 누락 없음.
- δ 점검값 0.972 · 8.744 · 24.288 을 α n_e = 0.5 로 재현 · 고체 부피 분율 61.22 / 37.07 / 1.70 재현 · 두께 40.2 / 201 µm 재현.
- 표 S1–S5 는 자동 크롭이 잘못 잘라 (tab_S2 좌우 잘림 · tab_S4 머리글) 다섯 장 모두 손으로 다시 잘라 값을 읽었다.
- 참고 [10] · [11] 의 제목 · DOI 같음 확인 · [44] DOI 접두어 확인.
- 중복 확인: `litdb/papers/` 에 ece2.70201 · hybrid catholyte · Yun 2026 없음.
