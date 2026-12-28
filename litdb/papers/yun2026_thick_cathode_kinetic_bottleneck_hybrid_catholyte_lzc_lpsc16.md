<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-170 · 정독 출력 batch_209
     크롭 57 장 = 본문 그림 6 + SI 그림 23 (도구) + SI 표 5 (손으로 다시 자름 — 자동 크롭이 tab_S2 좌우를 자르고 tab_S4 는 쪽 머리글을 잡았다 · tS1 · tS3 · tS5 는 아래 여백만 손봄) + 식 크롭 11 (본문 식 1–4 · SI 식 7) + 근거 문단 크롭 12 (손).
     원해상도로 본 것: 크롭 57 장 전부 (그림 · 표 · 식 · 문단). 그림 값은 원해상도 판독이다.
     표지: [인쇄] = 원문에 적힌 값 · [판독] = 그림 눈금에서 읽은 값 (figure-read ≈) · [카드 산술] = 식을 밝힌 환산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만).
     쪽 표기: 이 PDF 는 인쇄 쪽 = PDF 쪽 (바닥글 'n of 13' 이 PDF 쪽 번호와 같다) · 크롭 이름 txt_pN 의 N 도 같은 쪽.
     2026-12-18 카드 고침 (듀엣 세션 · 내부 검수): 하나 어긋났던 쪽 인용 (88.8 · 130.7 = p.3 · 191.3 · 146.1 · 44.0 · σ_e = p.9 · 셀 조립 · KPFM · EIS 방법 = p.11) 바로잡음 · 대조 셀 T(200)@LZC/LZC (Fig. 5D–E) · Fig. 5H XPS · §3-7 절별 결과 · §4-1 용어집 · 관련 카드 절 · Q&A 로그 보탬 · 근거 문단 크롭 3 장 (p2 · p3 · p7_void) 을 문장 단위로 다시 자름 (글자 잘림은 없었다). -->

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
| 복합양극 | NCM : SE : Super C = 82 : 17 : 1 wt% · vortex mixer (AVM-10) ZrO₂ 볼 1 개 30 min · 코팅 NCM 은 코팅 질량 뺀 NCM 기준으로 비율 맞춤 [인쇄 p.11 · PDF p.11] |
| 셀 | PEEK 몰드 · LPSC 100 mg 펠릿 **100 MPa** → 복합양극 (NCM 9.6–48.0 mg cm⁻²) 얹고 **400 MPa** → In · Li 박 → 운전 중 **150 MPa** 유지 · NCM \|\| Li–In [인쇄 p.11 · PDF p.11 · `txt_p11_cell_assembly_400_150MPa.png`] |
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
| NCM 적재량 | T(40) 9.6 · T(120) ≈28.8 · T(200) 48.0 mg cm⁻² | 9.6 · 48.0 [인쇄 p.11] · 28.8 [카드 산술 = 5.76 mA cm⁻² ÷ 0.2] |
| 두께 (계산) | 40.2 · 120.6 · 201 µm | [카드 산술] L = m_NCM / (0.82 × ρ_bulk) · ρ_bulk = 고체 진밀도 혼합 × 0.814 ≈ 2.91 g cm⁻³ |
| 두께 (SEM 단면) | ≈39 · 121 · 201 µm | Fig. 1B [판독 · 그림 글자] |
| 이론 면 용량 (= 1C 전류) | 1.92 · 5.76 · 9.60 mAh cm⁻² | SI Note 1 [인쇄 j] · Fig. 1A |

### 3-2. 두께별 성능 — 캐솔라이트 LPSC (Fig. 1C–E · S5 · p.2–4)

| 항목 | T(40)/LPSC | T(120)/LPSC | T(200)/LPSC | 위치 · 표지 |
|---|---|---|---|---|
| 0.1C 첫 방전 면 용량 | ≈1.84 | ≈5.2 | ≈8.09 mAh cm⁻² | Fig. 1C [그림 글자 · 판독] |
| 첫 쿨롱 효율 | 75.3 % | 74.4 % | 73.1 % | p.2 [인쇄] |
| 0.1C − 1C 용량 차 | **88.8** | ≈119.0 | **130.7 mAh g⁻¹** | p.3 [인쇄] · 120 µm 는 Fig. 1E [판독] |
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
| 하이브리드 T(200)@LZC/LPSC1.6 | 0.1C **191.3 mAh g⁻¹ (9.2 mAh cm⁻²)** · 1C **89.7** · 2C **49.4** | p.9 · Fig. S21 [인쇄] |
| ★ 대조 셀 T(200)@LZC/LZC (같은 코팅 NCM · 캐솔라이트도 LZC) — 원문 말 | *"T (200)@LZC/LZC exhibited substantial capacity deterioration at higher C-rates, with no significant improvement over T (200)/LZC (Figures 5E and 3D). These results demonstrate that the LZC coating alone cannot overcome the ionic transport limitation of LZC"* · 원문에 이 셀의 숫자는 **하나도 인쇄돼 있지 않다** | p.9 [인쇄 서술] · Fig. 5D–E |
| T(200)@LZC/LZC 0.1C 첫 충방전 (면 용량) | 충전 끝 ≈9.3 · 방전 끝 ≈8.6 mAh cm⁻² (하이브리드: 충전 ≈10.1 · 방전 9.2 — 9.2 는 그림 글자) | Fig. 5D [판독 · ±0.1 mAh cm⁻² · x 축 0–12 눈금] · 첫 쿨롱 효율 ≈92 % (LZC/LZC) · ≈91 % (하이브리드) [카드 산술 · 판독값의 비] |
| T(200)@LZC/LZC 율 (사이클 1–15 · 각 율 3 사이클) | 0.1C ≈180 → 172 → 165 · 0.2C ≈114 → 108 · 0.33C ≈79 → 78 · 0.5C ≈56 · **1C ≈26** mAh g⁻¹ · 2C 는 시험 안 함 (곡선이 15 사이클에서 끝남) | Fig. 5E [판독 · ±2 mAh g⁻¹ · 같은 그림의 하이브리드 0.1C 첫 점 ≈191.6 · 1C 첫 점 ≈90.4 · 2C 첫 점 ≈50.2 가 인쇄값 191.3 · 89.7 · 49.4 와 맞아 눈금 검산] |
| 견줄 셀 T(200)/LZC (코팅 없음) | 0.1C ≈167 → 152 → 142 · 0.2C ≈109 → 97 · 0.33C ≈71 → 65 · 0.5C ≈46 · 1C ≈20 mAh g⁻¹ | Fig. 3D [판독 · ±2] · Fig. 5F 막대 0.1C ≈166 · 1C ≈20 (차 146.1 은 [인쇄]) |
| 코팅만의 몫 (LZC 캐솔라이트일 때) | 같은 율 첫 사이클끼리 +13 (0.1C) · +5 (0.2C) · +8 (0.33C) · +10 (0.5C) · +6 (1C) mAh g⁻¹ · 0.1C − 1C 차 ≈154 (LZC 146.1 [인쇄] 보다 오히려 크다) | [카드 산술 · 판독값끼리] — 원문의 'no significant improvement' 는 1C 값 (≈26 대 ≈20 · 하이브리드 89.7 의 3 할 미만) 을 두고 한 말로 읽힌다 · 반복 셀 · 오차 없음 (§10-15) |
| 0.1C − 1C 차 | LZC 146.1 · LPSC1.6 116.7 · 하이브리드 101.6 mAh g⁻¹ | p.9 · Fig. 5F [인쇄] · 하이브리드 191.3 − 101.6 = 89.7 맞음 [카드 산술] |
| 0.5C 30 °C 수명 | 첫 방전 44.0 · 91.1 · 115.8 mAh g⁻¹ (LZC · LPSC1.6 · 하이브리드) · 하이브리드 100 사이클 유지 **73.8 %** (≈85.5 mAh g⁻¹) | p.9 · Fig. 5G [인쇄] · 85.5 [카드 산술] |
| σ_e,eff (DC 분극 · SS 차단) | T(200)/LPSC1.6 **3.02** · 코팅 **2.96 mS cm⁻¹** · 5 · 10 · 15 · 20 mV × 500 s | p.9 · p.11 · Fig. S20 [인쇄] |

### 3-6. 미세구조 · 역학 · KPFM (Fig. 2E–F · 3F–G · 4 · 5A–B · S17 · S18)

| 항목 | 값 | 위치 · 표지 |
|---|---|---|
| SEM 이진화 빈틈 | T(200)/LPSC1.6 **4.0 %** → 코팅 **2.8 %** (회색조 → 이진 지도 · 참고 [59]) | p.7 · Fig. S17 [인쇄] — 표 S1 18.6 % 와 정의가 다르다 |
| AFM 탄성률 (pinpoint force spectroscopy · Si 탐침) | LZC **20.1 ± 0.4** · LPSC1.6 **17.2 ± 0.2 GPa** · NCM811 120–150 GPa (인용 [60, 61]) | p.7 · Fig. S18 [인쇄 · `txt_p11_kpfm_modulus_method.png`] · 지도 색 축 1–100 GPa 로그 · 2 µm 막대 [판독] |
| ΔΦ (KPFM 위아래 일함수 차 · 충전 뒤) | T(40)/LPSC **0.4** · T(200)/LPSC **1.1** · T(200)/LPSC1.6 **0.6** · T(200)@LZC/LPSC1.6 **0.6 eV** | p.4 · p.6 · p.8 [인쇄] |
| 평균 Φ (top / bottom) | T(40) ≈5.5 / 5.9 · T(200)/LPSC ≈4.7 / 5.8 · T(200)/LPSC1.6 ≈5.0 / 5.6 · 하이브리드 ≈5.2 / 5.8 eV | Fig. 2F · 3G · 5B [판독] |
| KPFM 주사 크기 | 방법: 5 µm × 5 µm · Fig. 2E 축 0–5 µm · Fig. 3F · 5A 축 0–2 µm | p.11 [인쇄] · 그림 [판독] — §10 |
| XPS (충전 뒤) | T(200)/LPSC top 에 Ni²⁺ 몫 더 큼 (덜 탈리튬) · P 2p 분해물 (P₂Sₓ · PO₄³⁻) 은 위아래 차 없음 | Fig. S8 · S9 · p.4 [인쇄 서술] |
| ★ XPS (사이클 뒤 · SE 쪽 영역 · 사이클 수는 적혀 있지 않다 [미확인]) — 원문 말 | T(200)/LPSC1.6 (코팅 없음): P 2p 에 P₂Sₓ · PO₄³⁻ · S 2p 에 Li₂Sₙ · P₂Sₓ 분해 성분이 뚜렷 / T(200)@LZC/LPSC1.6: 이 성분들이 PS₄³⁻ 대비 덜 뚜렷 → *"the conformal LZC coating mitigates interfacial side reactions by reducing direct contact between NCM and LPSC1.6"* · 면적 몫 · 원자 % 는 인쇄돼 있지 않다 | p.9 [인쇄 서술] · Fig. 5H |
| Fig. 5H 봉우리 자리 | P 2p: PS₄³⁻ 2p₃/₂ ≈131.9 · 2p₁/₂ ≈132.8 · P₂Sₓ ≈133.2 · PO₄³⁻ ≈134.3 eV / S 2p: PS₄³⁻ 2p₃/₂ ≈161.6 · 2p₁/₂ ≈162.8 · P₂Sₓ ≈163.1 · Li₂Sₙ ≈163.8–164.2 eV | Fig. 5H [판독 · ±0.2 eV · 성분 봉우리 꼭대기] |
| Fig. 5H 성분 높이 비 (PS₄³⁻ 2p₃/₂ 꼭대기 = 1) | 코팅 없음 → 코팅: S 2p Li₂Sₙ ≈1.0 → ≈0.2 · P 2p PO₄³⁻ ≈0.4 → ≈0.1 · P 2p P₂Sₓ ≈0.4 → ≈0.3 | Fig. 5H [판독 · 바탕선에서 잰 꼭대기 높이 · 면적 아님 · 세로 축 눈금 없음 · 정성] — 가장 크게 준 것은 Li₂Sₙ · PO₄³⁻ 이고 P₂Sₓ 는 조금만 줄었다 (§10-16) |
| 코팅 역학 주장 | *"During electrode pressing, the conformal coating accommodates local surface asperities and promotes continuous interfacial connectivity"* | p.7 [인쇄 · `txt_p7_modulus_pressing_claim.png`] — 시험 없음 |

### 3-7. ★ 절별 결과 — 원문 2 절 (Results and Discussion) 을 그림 순서대로 (2026-12-18 보탬)

원문 2 절에는 소절 번호가 없다. 저자가 나눈 세 단계 — *"Conventional LPSC was initially employed as a baseline catholyte"* (p.2) · *"the second stage focused on the 200 μm‐thick cathode configuration"* (p.4) · *"This final stage was designed to retain the highly conductive LPSC1.6 network"* (p.7) — 를 그림 단위로 따라간다. 쪽 = 인쇄 쪽 (= PDF 쪽). 숫자 표지는 §3-1–3-6 과 같다.

#### ① 1 단계 — 두께만 바꾼 LPSC 전극 (Fig. 1 · S1–S5 · p.2–4)

- **재료 확인**: NCM811 SEM ≈4 µm (S1) · LPSC XRD 에 잔류 Li₂S 의 작은 봉우리 (S3) · LPSC σ 0.98 mS cm⁻¹ (S4) [인쇄 p.2].
- **Fig. 1A–B**: 적재량에서 두께 · 면 용량을 계산 (표 S1 입력) 하고 40 · 120 · 200 µm 셋을 골랐다 · 단면 SEM 이 목표 두께와 *"closely matched … while maintaining comparable microstructures"* [인쇄 p.2] (그림 글자 ≈39 · 121 · 201 µm [판독]).
- **Fig. 1C**: 면 용량은 적재량을 따라 오르지만 계산 면 용량과 잰 방전 용량의 틈이 두께와 함께 벌어진다 · 첫 쿨롱 효율 75.3 → 74.4 → 73.1 % [인쇄 p.2–3].
- **Fig. 1D–E · S5**: 저율에서는 셋이 비슷하고 율이 오르면 갈라진다 · 0.1C − 1C 차 **88.8 → 130.7 mAh g⁻¹** (T(40) → T(200)) [인쇄 p.3] · T(120) ≈119 [판독].
- **Fig. 1F–G (δ)**: 식 (1) 의 δ 가 작으면 반응이 고르고 크면 분리막 쪽으로 몰린다 · δ 지도는 두께와 전류가 함께 클 때 빠르게 오른다 [인쇄 p.3–4] · SI 점검값 0.972 · 8.744 · 24.288 (§3-3).
- **뜻**: 두께 효과를 '두께 방향 이온 저항 → 반응 국소화' 하나로 설명하는 틀을 먼저 세운다. 다만 δ 의 σ 입력은 이 전극에서 잰 값이 아니라 문헌값 (§10-9 · 10).

#### ② 같은 전극의 국소 상태 — 3D 모델 · KPFM · XPS (Fig. 2 · S6–S9 · p.4)

- **3D 모델 (Fig. 2A · S6–S7)**: 0.1C 충전에서는 T(40) · T(200) 모두 c_Li 가 고르고, 1C 에서는 T(200)/LPSC 만 두께 방향 기울기 (분리막 쪽이 더 탈리튬 · 집전체 쪽에 리튬이 남음) [인쇄 p.4] · 색 범위 1.7–4.7 × 10⁴ mol m⁻³ [판독].
- **Fig. 2B–C**: 1C 에서 T(200) 의 국소 반응 속도가 위치에 강하게 달린다 · T(40) 은 top · middle · bottom 전류가 거의 같고 T(200) 은 크게 갈린다 [인쇄 p.4] (판독값 §3-4).
- **Fig. 2D**: SE 전위 — 분리막 쪽은 높게 남고 집전체 쪽은 전위 강하가 커진다 → 국소 과전압을 바꿔 Fig. 2C 의 전류 불균일을 만든다는 해석 [인쇄 p.4] (범례 색 순서 문제 §10-2).
- **Fig. 2E–F (KPFM)**: T(40)/LPSC 위아래 Φ 분포가 비슷 · ΔΦ **0.4 eV** / T(200)/LPSC **1.1 eV** (*"nearly three times"*) [인쇄 p.4] · 평균 Φ 판독값 §3-6.
- **S8 · S9 (XPS · 첫 충전 뒤)**: Ni 2p — T(40) 은 위아래 모두 Ni³⁺ 우세 · T(200) 은 top 에 Ni²⁺ 몫이 더 크다 / P 2p — P₂Sₓ · PO₄³⁻ 가 두 영역 모두에 있고 위아래 몫 차가 *"without pronounced differences"* [인쇄 p.4].
- **뜻**: '두께 방향 이온 분극 → 반응 국소화' 를 모델 · 측정 두 쪽에서 받친다. 분해 성분이 위아래 같다는 S9 가 '두께 효과의 1 차 원인은 계면 분해가 아니라 수송' 이라는 논증의 고리다.

#### ③ 2 단계 — 캐솔라이트를 바꾼 200 µm 전극 (Fig. 3 · S10–S16 · 표 S3 · p.4–7)

- **고른 까닭**: LZC = 산화 안정 ≈4.0 V vs Li/Li⁺ (황화물은 보통 3.0 V 아래 · 인용 [52, 53]) 이나 σ 낮음 · LPSC1.6 = Cl 과잉 argyrodite · σ 높으나 전기화학 안정 떨어짐 [인쇄 p.5] · XRD 소량 불순물 LPSC1.6 Li₂S · LZC ZrO₂ (S10) [인쇄 p.5].
- **Fig. 3A**: σ LPSC1.6 **4.67** · LZC **0.51** · LPSC 0.98 mS cm⁻¹ [인쇄 p.5].
- **Fig. 3B–C · S11–S12 · 표 S3**: 두 캐솔라이트 모두 두께가 늘면 R_ion 은 오르고 R_int 는 내려가는 경향 · T(200) R_ion **14.1 (LZC) 대 1.6 (LPSC1.6)** · R_int **7.1 대 11.4 Ω cm²** [인쇄 p.5–6].
- **Fig. 3D · S13**: T(40) 에서는 둘이 비슷 · 0.1C 는 LZC 가 높다 (**194.7 대 183.4 mAh g⁻¹** · 산화 안정이 첫 사이클 저항성 계면을 억제한다는 해석) · T(200) 에서는 고율에서 LPSC1.6 가 훨씬 높다 [인쇄 p.6] · T(200) 1C ≈20 (LZC) 대 ≈48 (LPSC1.6) mAh g⁻¹ [판독].
- **Fig. 3E · S14–S16**: LZC 는 c_Li 기울기 · 위치별 전류 차가 크고 LPSC1.6 는 고르다 [인쇄 p.6] (판독값 §3-4).
- **Fig. 3F–G**: ΔΦ 1.1 (T(200)/LPSC) → **0.6 eV** (T(200)/LPSC1.6) [인쇄 p.6].
- **대가**: LPSC1.6 는 R_int 가 높고 첫 CE 가 낮다 (산화 안정 한계) [인쇄 p.7 · CE 값은 인쇄 안 됨].
- **뜻**: 설계 차례 = '높은 유효 이온 전도가 1 순위 · NCM/SE 계면 안정이 보완' [인쇄 p.7].

#### ④ 3 단계 — LZC 나노 코팅 NCM (Fig. 4 · S17–S18 · p.7)

- **Fig. 4A–C**: 손 혼합 → 유성 볼밀 건식 코팅 (방법 §2) · SEM–EDS 의 Zr · Cl 이 입자 표면에 고르게 · TEM 연속층 **≈17 nm** [인쇄 p.7] · 코팅 두께는 *"rather than being systematically optimized"* [인쇄 p.7].
- **Fig. 4D · S17**: 단면 SEM 빈틈 **4.0 → 2.8 %** (이진화) [인쇄 p.7].
- **S18**: AFM 탄성률 LZC **20.1 ± 0.4** · LPSC1.6 **17.2 ± 0.2 GPa** · NCM811 120–150 GPa (인용 [60, 61]) [인쇄 p.7] → '압착 때 코팅이 표면 요철을 받아 준다' 는 주장 (역학 시험 없음 · §7-2).
- **뜻**: 코팅의 효과를 화학 (분해 억제) 과 접촉 (빈틈 감소) 둘로 주장한다. 접촉 쪽 증거는 2D 빈틈 비율 한 쌍뿐이다.

#### ⑤ 하이브리드 셀의 성능 (Fig. 5 · S19–S23 · 표 S4–S5 · p.8–9)

- **Fig. 5A–B (KPFM)**: ΔΦ **0.6 eV** · *"a reduction of approximately 0.5 eV compared with the T (200)/LPSC electrode"* [인쇄 p.8] — 코팅 없는 T(200)/LPSC1.6 도 0.6 이다 (§10-3).
- **Fig. 5C · S19 · 표 S4**: R_ion 1.5 (코팅) ≈ 1.6 (코팅 없음) → 17 nm 층의 추가 수송 저항은 무시할 만하다는 해석 · R_int **11.4 → 6.3 Ω cm²** [인쇄 p.8–9].
- **S20**: σ_e,eff 3.02 → 2.96 mS cm⁻¹ — 전자망은 거의 그대로 [인쇄 p.9].
- **Fig. 5D–E · S21**: 하이브리드 0.1C **191.3 mAh g⁻¹ (9.2 mAh cm⁻²)** · 1C **89.7** · 2C **49.4** · 0.1C 첫 세 사이클 감쇠가 거의 없다 [인쇄 p.9]. 대조 셀 **T(200)@LZC/LZC** 는 고율에서 크게 떨어지고 *"no significant improvement over T (200)/LZC"* [인쇄 p.9] — 판독값 (0.1C ≈180 · 1C ≈26 mAh g⁻¹ [판독]) 과 코팅만의 몫은 §3-5.
- **Fig. 5F**: 0.1C − 1C 차 **146.1 (LZC) → 116.7 (LPSC1.6) → 101.6 (하이브리드)** [인쇄 p.9].
- **Fig. 5G**: 0.5C · 30 °C 첫 방전 44.0 · 91.1 · 115.8 mAh g⁻¹ · 하이브리드 100 사이클 유지 **73.8 %** [인쇄 p.9].
- **Fig. 5H (사이클 뒤 · SE 쪽 XPS)**: 코팅 없는 셀에 P₂Sₓ · PO₄³⁻ (P 2p) · Li₂Sₙ · P₂Sₓ (S 2p) 이 뚜렷하고 하이브리드는 PS₄³⁻ 대비 덜하다 [인쇄 p.9] — 봉우리 자리 · 높이 비 판독은 §3-6.
- **S22–S23 · 표 S5 (100 사이클 뒤 EIS)**: R_int 11.4 → **51.5** (코팅 없음) · 6.3 → **23.8** (하이브리드) · R_ion 하이브리드 **2.0** 대 18.8 (LZC) · 2.7 (LPSC1.6) Ω cm² [인쇄 p.9].
- **뜻**: 두 단계 개선 (이온 수송 → 계면) 의 차례가 0.1C − 1C 차의 단계적 감소 (146.1 → 116.7 → 101.6) 로 정리된다. 대조 셀 (코팅 + LZC) 이 '코팅만으로는 부족하다' 를 받친다.

#### ⑥ Fig. 6 · 결론 (p.9–10)

- Fig. 6 = 세 설계 (LZC · LPSC1.6 · 하이브리드) 모식 · 결론: 단일 캐솔라이트로는 장거리 이온 전도와 국소 계면 안정을 함께 채울 수 없어 두 SE 에 공간적으로 나눠 맡겼다 · *"cathodes with exceptionally high areal capacities over 8 mAh cm−2"* 로 가는 길이라 맺는다 [인쇄 p.10].

---

## 4. 방법 ★ (p.10–11 · SI Note 1 · 표 S1 · S2)

- **재료 합성**: LPSC · LPSC1.6 = Li₂S + P₂S₅ + LiCl 600 rpm 10 h (Pulverisette 7 PL) · LZC 700 rpm 12 h · NCM@LZC 건식 코팅 (§2)
- **셀**: PEEK 몰드 · 100 MPa 분리막 · 400 MPa 복합층 · 150 MPa 운전 · Li–In 음극 · 2.5–4.3 V vs Li/Li⁺ · 충전 CC-CV · 방전 CC · 율 0.1–1C (하이브리드 2C 까지) · 수명 0.5C 30 °C (율 시험 온도 [미확인])
- **EIS**: VSP-300 · "7–5 mHz" (오기로 보임 · §10) · 5 mV · TLM 등가회로 (Fig. S12 · 인용 [57, 58]) → R_ion · R_int · CPE
- **DC 분극**: SS 이온 차단 · 5 / 10 / 15 / 20 mV 계단 각 500 s → σ_e,eff
- **KPFM · AFM**: 연마 단면 · 드라이룸 · 5 × 5 µm (방법) · 탄성률 pinpoint force spectroscopy (Si 탐침) · 맞춤 모형 [미확인]
- **δ**: §3-3 · 문헌 σ (참고 S1) 입력 · α n_e 미기재
- **3D 모델**: §3-4 · 입자 쌓기 알고리즘 · 소프트웨어 · 메시 · 수렴 · 경계 조건 상세 [미확인]
- **XPS**: ESCALAB 250Xi (Thermo Scientific) · 단색 Al Kα (1486.6 eV) [인쇄 p.11] · 봉우리 맞춤 방법 · 바탕선 · 결합 에너지 보정 · Fig. 5H 사이클 수 [미확인]

### 4-1. 기법 미니 용어집 (2026-12-18 보탬 · 이 논문에 나오는 말만)

- **캐솔라이트 (catholyte)**: 복합양극 안에서 활물질 사이를 채우는 SE — 여기서는 LPSC · LPSC1.6 · LZC 셋.  분리막 SE 펠릿 (LPSC 100 mg) 과는 다른 자리다.
- **T(L)/X · T(L)@LZC/X**: 두께 ≈L µm 복합양극 · 캐솔라이트 X · `@LZC` = LZC 코팅 NCM (이 논문의 이름 붙이기).
- **δ (Newman–Tobias 반응 분포 무차원수)**: 두께 방향 옴 전위 강하 (이온 + 전자) 와 계면 반응의 Tafel 전압을 견준 수 (식 1) — 작으면 반응이 두께 전체에 고르고 크면 분리막 쪽으로 몰린다 [인쇄 p.3].
- **ε · θ · ψ (SI Note 1)**: δ 식에서 이온 항만 떼어 낸 수 (ε) 와 반응 전류 분포 해 dj/dy = (2θ²/δ) sec²(θy − ψ) 의 매개변수 · y = 0 분리막 쪽 · y = 1 집전체 쪽.
- **TLM (transmission-line model)**: 다공 전극을 이온 저항 · 계면 저항 · 정전용량이 사다리꼴로 이어진 회로로 보는 임피던스 맞춤 — **R_ion** (면적당 이온 수송 저항) 과 **R_int** (면적당 계면 저항) 를 가른다 (Fig. S12 · 인용 [57, 58]).
- **CPE · η**: 이상적이지 않은 정전용량 (constant phase element) 과 그 지수 — η = 1 이면 이상 축전기 (표 S3–S5).
- **DC 분극 (전자 전도도)**: 이온 차단 스테인리스 전극 사이에 계단 전압 (5 · 10 · 15 · 20 mV × 500 s) 을 걸어 정상 전류 기울기에서 σ_e,eff = (L/A)(dI_ss/dV) (식 S7) [인쇄 p.11 · SI].
- **KPFM · Φ · ΔΦ**: 탐침–시료 접촉 전위차로 국소 일함수 Φ 를 지도처럼 재는 AFM 기법 · Ni-rich 양극은 충전 상태가 높을수록 Φ 가 오른다는 선행 결과 [46, 47] 를 받아 Φ 를 국소 c_Li 지표로 쓴다 · ΔΦ = 위 (집전체 쪽) 와 아래 (분리막 쪽) 평균 Φ 차 [인쇄 p.4].
- **pinpoint force spectroscopy**: AFM 탐침을 점마다 눌렀다 떼며 힘–거리 곡선에서 국소 탄성률을 뽑는 방식 (Si 탐침 [인쇄 p.11]) — 맞춤 모형 · 압흔 깊이는 원문에 없다.
- **건식 코팅**: 용매 없이 활물질과 코팅 분말을 기계적으로 섞어 (여기서는 손 혼합 → 유성 볼밀 200 rpm 60 min) 표면에 층을 입히는 공정.
- **80 면 icosphere**: 정이십면체를 잘게 나눠 구에 가깝게 만든 다면체 — 3D 모델의 NCM 입자 꼴.
- **Butler–Volmer · α_a · i₀**: 계면 반응 전류를 과전압 η 의 지수 두 항 차로 쓰는 식 (식 2) · α_a = 양극 방향 전하 이동 계수 · i₀ = 교환 전류 밀도 (표 S2: 양극 10 · 음극 100 A m⁻²).
- **XPS 성분 이름**: PS₄³⁻ = argyrodite 본체의 티오인산 단위 · P₂Sₓ · Li₂Sₙ (다황화물) · PO₄³⁻ = 황화물 SE 의 산화 · 분해 산물로 원문이 묶어 부르는 것 ("decomposition-related") [인쇄 p.4 · p.9].
- **Li–In 반쪽 셀 · CC-CV**: In · Li 박을 겹친 합금 음극 · 정전류로 충전한 뒤 정전압으로 마무리하는 충전 방식 (2.5–4.3 V vs Li/Li⁺ · 방전은 CC) [인쇄 p.11].

---

## 5. Figure set ★ (크롭 57 장 = `litdb/figures/yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16/`)

| Fig | 내용 | 우리 활용 |
|---|---|---|
| `fig_1` | (A) 적재량–두께–면 용량 (B) 단면 SEM 40 / 120 / 200 µm (C) 0.1C 첫 충방전 (D) 율 0.1–1C (E) 0.1C · 1C 용량 대 두께 (F) δ 별 반응 분포 (G) δ 지도 (두께 × 전류) | ★ δ 틀 · 두께 효과 |
| `fig_2` | 3D 모델 c_Li · j_local (0.1 · 1C · 40 / 200 µm) · 위치별 전류 · SE 전위 · KPFM 지도 · ΔΦ 막대 | ★ 두께 방향 기울기 · 2D 색 순서 문제 (§10) |
| `fig_3` | LZC · LPSC1.6 Nyquist · R_ion / R_int 막대 · 율 · 3D 모델 (LZC · LPSC1.6) · KPFM T(200)/LPSC1.6 | 맞교환의 근거 |
| `fig_4` | 건식 코팅 모식 · SEM–EDS · TEM ≈17 nm · 단면 SEM (빈틈) | 코팅 · 접촉 주장 |
| `fig_5` | (A–B) KPFM 하이브리드 · (C) R_ion / R_int 셋 비교 · (D–E) 0.1C 충방전 · 율 — 하이브리드 대 대조 셀 T(200)@LZC/LZC · (F) 0.1C / 1C 차 · (G) 0.5C 수명 · (H) 사이클 뒤 SE 쪽 P 2p · S 2p XPS | 결과 본체 · 대조 셀 판독 §3-5 · XPS 판독 §3-6 |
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

1. **168.5 mAh g⁻¹ (8.1 mAh cm⁻²) — "uncoated T(200)/LPSC1.6" 값으로 적혔지만** (인쇄 p.9 · PDF p.9 [인쇄 · `txt_p9_capacity_191_vs_168.png`]) T(200)/**LPSC** 의 0.1C (37.9 + 130.7 = 168.6 · 8.09 mAh cm⁻²) 와 같고, Fig. 5F · 3D 의 T(200)/LPSC1.6 0.1C 는 ≈165 mAh g⁻¹ 로 읽힌다 [판독] — 원문 대조 필요.
2. **Fig. 2D (T(200)/LPSC) 와 Fig. S16 (T(200)/LZC) 의 위치 색 순서가 반대** — 2D 에서는 bottom (분리막 쪽) 색 곡선이 ≈0.68 V 로 오르고 top 색이 ≈0.06 V 평탄, S16 에서는 Top 이 ≈0.64 V 로 오르고 Bottom 이 ≈0.05 V 평탄 [판독]. 본문 (p.4) 은 "separator-side region maintains a relatively high electrolyte potential" 로 2D 쪽 — 둘 중 하나는 범례가 뒤바뀌었다.
3. **ΔΦ 0.6 eV 가 코팅 전후 같다** — T(200)/LPSC1.6 0.6 (p.6) · T(200)@LZC/LPSC1.6 0.6 (p.8). 본문의 "substantially improved through-thickness uniformity … reduction of approximately 0.5 eV" 는 **LPSC 대비** 이고 코팅 효과는 KPFM 에서 안 보인다.
4. **KPFM 주사 크기** — 방법 5 µm × 5 µm (p.11) 인데 Fig. 3F · 5A 축은 0–2 µm [판독].
5. **EIS 주파수 범위 "7–5 mHz"** (p.11 · `txt_p11_eis_frequency.png`) — 위 끝이 빠진 오기로 보인다 (MHz 단위 [추정]).
6. **참고문헌 [11] 의 제목 · DOI 가 [10] 과 같다** (`aenm.202203841` · `txt_p12_ref10_11_duplicate.png`) — 하나는 다른 논문이어야 한다.
7. **참고문헌 [44] (Hartel 2026)** — 저널 이름은 *Angew. Chem. Int. Ed.* 인데 DOI `10.1002/ange.2890151` 는 독일어판 (*Angew. Chem.*) 접두어.
8. **참고문헌 [59] (Jung 2023 thioantimonate argyrodite 합성)** 를 SEM 이진화 빈틈 방법의 근거로 인용 — 방법 원전이 아닐 수 있다.
9. **σ_e 입력이 셋** — δ 0.40 mS cm⁻¹ (문헌 S1) · 3D 모델 100 mS cm⁻¹ · 이 논문 측정 3.02 mS cm⁻¹ (DC 분극). δ 의 저항 합 6500 Ω cm 중 전자 항이 2500 (38 %) 이라 결과가 σ_e 선택에 기댄다 [카드 산술] · 측정 3.02 를 넣으면 δ(200 µm, 1C) ≈ 24.3 → 16.2 [카드 산술].
10. **σ_ion,eff 0.25 도 문헌값** (Schlautmann 2023 · 다른 LPSC · 다른 조성 · 다른 압력) — 두께별 δ 는 이 논문 전극의 측정이 아니다 · α n_e = 0.5 미기재.
11. **3D 모델 음극 = Li 금속 평면 경계** 인데 실험 셀은 Li–In · "Bulk ionic conductivity 2.7 mS cm⁻¹" 이 어느 상인지 없다 · 기공 18.6 % 를 기하에 넣었는지 불명 · 소프트웨어 · 메시 · 입자 쌓기 방법 · 입경 분포 ("centered around approximately 4 µm" ↔ 표 S2 단일 4 µm) 미기재.
12. **표 S3 LZC T(200) CPE 84.4 mF** — 다른 셀 (0.3–2.0) 보다 40 배 이상 튄다 · 표 S3 · S4 는 mF, 표 S5 는 µF 단위.
13. **기공 · 빈틈 정의 둘** — 18.6 % (계산) ↔ 4.0 / 2.8 % (SEM 이진화 · 단면 한 장 · 문턱 미기재) · 코팅이 '접촉을 넓혔다' 는 근거가 이 2D 비율 하나다. 코팅 두께는 최적화하지 않았다고 원문이 밝힌다 (p.7).
14. **반복 · 오차 없음** — 율 · EIS · KPFM · 수명이 셀 하나씩으로 보인다 (탄성률만 ±) · 율 시험 온도 미기재 · 압력은 150 MPa 고정 (압력 의존 없음).
15. **대조 셀 T(200)@LZC/LZC 의 'no significant improvement over T (200)/LZC' (p.9)** — 이 셀의 숫자는 그림 (Fig. 5D–E) 에만 있다. 판독하면 같은 율 첫 사이클끼리 +5–13 mAh g⁻¹ 씩 높고 (0.1C ≈180 대 ≈167 · 1C ≈26 대 ≈20 [판독]) 0.1C − 1C 차는 ≈154 로 T(200)/LZC (146.1) 보다 오히려 크다 [카드 산술 · 판독값]. '코팅만의 몫은 작다 · 1C 한계는 그대로' 로 읽는 것이 맞고, '개선 0' 으로 인용하지 않는다 (셀 하나 · 오차 없음).
16. **Fig. 5H XPS 는 정성 비교 하나** — 성분 면적 % · 원자 % 가 없고 세로 축 눈금도 없다 · 사이클 수 · 'SE side' 영역을 어떻게 골랐는지 · 사이클 전 기준 스펙트럼 (같은 LPSC1.6 셀) 이 없다 (S9 는 LPSC 셀 · 첫 충전 뒤). 봉우리 높이로 보면 크게 준 것은 Li₂Sₙ (S 2p · ≈1.0 → ≈0.2) 와 PO₄³⁻ (P 2p · ≈0.4 → ≈0.1) 이고 P₂Sₓ (P 2p) 는 ≈0.4 → ≈0.3 으로 조금만 줄었다 [판독 · 높이 비 · 면적 아님].
17. **p.3 *"rapid capacity decay at rates above 1C"*** — 두께별 율 시험 (Fig. 1D · S5) 은 1C 까지다 · '1C 로 갈수록' 의 뜻으로 읽힌다 (표현 문제).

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
- Fig. 5H XPS: 사이클 수 · 측정 영역 고르는 법 · 성분 면적 몫 · 봉우리 맞춤 조건 (2026-12-18 보탬)
- 대조 셀 T(200)@LZC/LZC 의 인쇄 숫자 (용량 · 첫 CE · EIS) — 그림 (Fig. 5D–E) 에만 있다

---

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄 · litdb 에 카드 없음 확인)

- [44] J. Hartel, L. Ketter, E. Schlautmann, et al., "On the Role of Reaction Current Distribution to Attain Competitive Solid-State Batteries," *Angewandte Chemie International Edition* 65, no. 20 (2026): e2890151. — δ 식을 황화물 복합양극에 옮긴 논문 (Yun SI Note 1 의 말 · 원전은 아님: Hartel 원문 p.2 는 Bradbury 2023 · Bernges 2025 를 앞선 예로 듦) (12-28 고침) · 카드 있음 `hartel2026_reaction_current_distribution_high_loading_ncm83_argyrodite_operando_hexrd` · 우리 σ_ion,eff 를 두께 한계로 옮길 때 기준 (DOI 접두어 문제 §10)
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
- (2026-12-18 카드 고침 · 내부 검수) 쪽 번호: 바닥글 'n of 13' 이 PDF 쪽과 같음을 13 쪽 모두에서 확인 → 하나 어긋났던 인용 바로잡음 (§2 셀 조립 · 조성 p.11 · §3-2 0.1C − 1C 차 p.3 · §3-5 하이브리드 · 수명 · σ_e p.9 · §3-6 KPFM 방법 p.11 · §10-1 · 4 · 5).
- (같은 날) Fig. 5D–E · 3D 를 600 dpi 로 다시 렌더해 판독 — 눈금 검산: Fig. 5E 하이브리드 첫 점 ≈191.6 · 1C 첫 점 ≈90.4 · 2C 첫 점 ≈50.2 ↔ 인쇄 191.3 · 89.7 · 49.4 · Fig. 5D 하이브리드 방전 끝 ≈9.17 ↔ 그림 글자 9.2 · Fig. 3D T(200)/LPSC1.6 0.1C ≈164 ↔ §10-1 의 Fig. 5F 판독 ≈165. T(200)@LZC/LZC 0.1C 판독 ≈180 mAh g⁻¹ ↔ Fig. 5D 방전 끝 ≈8.6 mAh cm⁻² ÷ 0.048 g cm⁻² ≈180 [카드 산술] 로 두 그림이 서로 맞는다.
- (같은 날) Fig. 5H 를 500 dpi 로 다시 렌더해 봉우리 자리 · 높이 비를 판독 (세로 눈금 없음 · 정성) · XPS 장비 = p.11 · 본문 서술 = p.9.
- (같은 날) 근거 문단 크롭 12 장 · 식 크롭 11 장을 원해상도로 다시 열어 봄 — 글자가 잘린 크롭은 없다 (가장자리 어두운 화소 검사 · 위아래 여백 5–37 px). 문장이 끊겨 끝나거나 앞 문장 조각으로 시작한 3 장 (txt_p2 · txt_p3 · txt_p7_void) 만 한 줄씩 넓혀 같은 300 dpi · 같은 열 폭으로 다시 자름 (`figures.json` recrop 표지).

## 🔗 관련 카드

- **같은 1저자 · 우리 랩**: [`yun2023_deciphering_degradation_halide_vs_sulfide`](yun2023_deciphering_degradation_halide_vs_sulfide.md) — 이 논문 참고 [40] (윤종혁 1저자 · ESM 2023) · 얇은 전극에서 할라이드 대 황화물의 '계면 반응 대 이온 수송' 을 임피던스 분해 · SSRM/FS · FEM 으로 가른 편 · 이 논문은 그 축을 **두께** 로 옮기고 두 SE 를 한 전극에 나눠 맡겼다 (그 카드에 이 카드로 가는 줄 하나를 더했다).
- **우리 랩 · 이 논문이 인용**: [`cha2024_dualcompatible_halide_ncm_lpscl_interface`](cha2024_dualcompatible_halide_ncm_lpscl_interface.md) (참고 [41] · 할라이드로 NCM \| LPSCl 계면 안정 · 윤종혁 공저) · [`kim2025_impedance_decoupling_tlm_assb`](kim2025_impedance_decoupling_tlm_assb.md) (참고 [57] · 이 논문 R_ion · R_int 의 TLM 맞춤 원전) · [`kang2025_highvoltage_parasitic_reaction_benefit_sulfide_assb`](kang2025_highvoltage_parasitic_reaction_benefit_sulfide_assb.md) (참고 [62] · 코팅이 '이온 전도 다리' 라는 p.7 문장의 인용 둘 중 하나) · [`kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review`](kang2026_intertwined_electrochemo_mechanical_sulfide_assb_review.md) (참고 [14] · 랩 Feature Article).
- **우리 랩 · 인용 안 됨 (주제가 닿음)**: [`cho2024_conflicting_roles_conductive_additive`](cho2024_conflicting_roles_conductive_additive.md) (윤종혁 공저 · 도전재의 두 얼굴 — 이 논문 Super C 1 wt% · σ_e,eff 3.02 mS cm⁻¹ 과 견줄 자리) · [`lee2026_mechanical_halogen_argyrodite_drycoating`](lee2026_mechanical_halogen_argyrodite_drycoating.md) (할로겐 치환 argyrodite 의 역학 성질과 건식 코팅 — 이 논문의 '코팅이 압착 때 요철을 받는다' 주장 (p.7) 과 같은 질문).
- **두께 · 유효 수송 (이 논문이 인용)**: [`schlautmann2023_se_particle_size_composite_transport`](schlautmann2023_se_particle_size_composite_transport.md) (SI 참고 S1 · δ 의 σ_ion,eff 0.25 · σ_e,eff 0.40 출처) · [`stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity`](stavola2023_thick_nmc111_lpscl_lithiation_gradient_tortuosity.md) (참고 [45] · 후막 리튬화 기울기) · [`kato2018_thick_electrode_assb_cycle_tortuosity`](kato2018_thick_electrode_assb_cycle_tortuosity.md) (참고 [30]) · [`bielefeld2019_microstructural_modeling_composite_cathode`](bielefeld2019_microstructural_modeling_composite_cathode.md) (참고 [32]) · [`minnmann2022_designing_cathodes_solidstate`](minnmann2022_designing_cathodes_solidstate.md) (참고 [34]) · [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) (참고 [35]).
- ⚠ 이 카드의 값은 **우리 랩 논문의 문헌 소환값**이다 — 같은 랩이라는 것이 우리 db 값 (DFT · DEM · MPM) 의 독립 검증이 되지 않는다 (§0-1 · §7).

## 🗨️ Q&A 로그
<!-- "Q&A 작성해줘" 트리거 시 직전 질문/답 누적 · 2026-12-18 처음 다섯 쌍은 카드 고침 때 원문만으로 채움 -->

**Q. 코팅 NCM 에 LZC 캐솔라이트만 써도 (T(200)@LZC/LZC) 하이브리드만큼 나오지 않나?**
A. **아니다.**  원문은 이 대조 셀이 *"no significant improvement over T (200)/LZC"* 이고 *"the LZC coating alone cannot overcome the ionic transport limitation of LZC"* 라고 적는다 (p.9).  숫자는 그림에만 있다 — 0.1C ≈180 · 1C ≈26 mAh g⁻¹ [판독 Fig. 5E] 로 하이브리드 (191.3 · 89.7 [인쇄]) 의 1C 3 할도 안 된다.  다만 코팅 없는 T(200)/LZC 보다는 같은 율에서 +5–13 mAh g⁻¹ 씩 높게 읽힌다 [판독] — '개선 0' 이 아니라 '코팅만의 몫은 작고 1C 한계는 LZC 의 이온 수송이 정한다' 로 인용한다 (§3-5 · §10-15).

**Q. 이 논문의 기공률 18.6 % 를 우리 DEM 압밀 구조의 기공률과 나란히 놓아도 되나?**
A. **안 된다.**  18.6 % 는 적재량 · 두께 · 조성 · 진밀도 (SE 1.64 g cm⁻³) 로 **계산한 복합층 값**이고 (표 S1 · p.4 · p.11), 같은 논문 안의 SEM 이진화 빈틈 4.0 / 2.8 % (p.7) 와 6 배 차가 난다.  압밀 곡선 · 압력별 기공률 · 탈압 값은 없다 — 400 MPa 로 누른 복합층이라는 조건 꼬리표로만 쓴다 (§7-2).  진밀도 1.64 만 랩 표준과 같다.

**Q. δ 식에 우리 σ_ion,eff 를 넣어 '몇 µm 까지 반응이 고른가' 를 다시 낼 수 있나?**
A. **식은 그대로 쓸 수 있으나 두 가지를 우리가 정해야 한다.**  ① α · n_e — 원문에 값이 없고, SI 점검값 0.972 · 8.744 · 24.288 은 α n_e = 0.5 일 때 재현된다 [카드 산술] ② σ_e,eff — 원문 δ 는 문헌 0.40 mS cm⁻¹ (S1) 을 썼는데 저항 합의 38 % 가 전자 항이라 결과가 이 선택에 기댄다; 이 논문이 잰 3.02 mS cm⁻¹ 을 넣으면 δ(200 µm, 1C) 가 24.3 → 16.2 로 준다 [카드 산술] (§3-3 · §9-① · §10-9).

**Q. '코팅이 압착 때 요철을 받아 접촉을 넓힌다' (p.7) 는 측정으로 뒷받침되나?**
A. **간접 증거 둘뿐이다.**  ① 단면 SEM 이진화 빈틈 4.0 → 2.8 % (2D 한 쌍 · 문턱 미기재) ② AFM 탄성률 LZC 20.1 ± 0.4 · LPSC1.6 17.2 ± 0.2 GPa — 둘 다 NCM811 (120–150 GPa · 인용) 보다 훨씬 무르다는 논리다 (p.7).  하지만 **코팅 (LZC) 이 캐솔라이트 (LPSC1.6) 보다 조금 더 단단하다** — '더 무른 껍질이 요철을 받는다' 로는 설명되지 않는다.  접촉 면적 · 압력 · 변형 측정은 없다 → 우리 DEM / MPM 의 R 축 질문으로만 쓴다 (§7-2 · §9-④).

**Q. KPFM ΔΦ 로 코팅 효과가 보이나?**
A. **보이지 않는다.**  ΔΦ 는 T(200)/LPSC 1.1 → T(200)/LPSC1.6 0.6 (p.6) → T(200)@LZC/LPSC1.6 0.6 eV (p.8) — 줄어든 0.5 eV 는 캐솔라이트를 바꾼 몫이다 (본문의 *"reduction of approximately 0.5 eV"* 도 LPSC 대비).  코팅의 효과는 R_int (11.4 → 6.3 Ω cm²) · 율 (0.1C − 1C 차 116.7 → 101.6) · 100 사이클 뒤 R_int (51.5 대 23.8) · Fig. 5H XPS (정성) 에서 나온다 (§10-3 · §3-7 ⑤).
