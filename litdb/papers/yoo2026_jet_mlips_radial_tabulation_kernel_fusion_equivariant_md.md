<!-- digest 2026-12-18 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-183 · 정독 222
     업로드 파일 = C1 본문 PDF 하나 (85 쪽 · SI 가 같은 파일 p.49–85 에 붙어 있음 · 따로 온 SI 없음) + 1저자 '00. 읽기 노트' (2026-12-15 · 대조용 자료로만 읽음) + 코드 링크 txt (읽기만 · 아무것도 받거나 돌리지 않음). 서지는 PDF 첫 쪽에서 직접 확인했다.
     ⚠ 이 논문은 **등변 MLIP 추론을 GPU 에서 빠르게 하는 소프트웨어 방법 논문** 이다 (반경 MLP 를 표로 바꾸고 합성곱을 한 커널로 합침). DFT 계산 0 · 물성 4축 (A–D) 행 없음 · **DEM · MPM 내용 0**. 분류 = DFT 축 (MLIP · MD 도구) 의 🔧 방법 원전.
     쪽 번호: **본문은 PDF 쪽 = 인쇄 쪽** (p.1–48 · 바닥 번호와 맞춤 확인). **SI 는 인쇄 'SI p.n' = PDF p.(n+48)** (SI p.1 = PDF p.49 · … · SI p.37 = PDF p.85). 카드의 'p.N' = PDF 쪽 · SI 는 'p.N (SI p.N−48)' 로 함께 적었다.
     크롭 48 장 = 도구 26 (본문 Fig. 1–6 · Table 1–4 · SI Fig. S1–S9 · Table S1–S7) 중 13 장 다시 자름 (fig_2 · fig_S1 · tab_1 · tab_3 · tab_4 · tab_S1–S7) + 손 22 (식 3 · 알고리즘 2 · 근거 문단 17).
     원해상도로 본 것: 48 장 전부. 마무리 전에 Fig. 3 · 4 · 5 · S5 · S9 와 Table 2 를 다시 열어 [판독] · 인용 값을 대조했다 (§5b).
     표지: [인쇄] = 원문에 적힌 값 (그림 안에 인쇄된 숫자 포함) · [판독] = 그림 눈금에서 읽은 값 · [카드 산술] = 식을 밝힌 재계산 · [추정] = 원문이 말하지 않은 해석 · [미확인] = 원문 전수에 없음 또는 원문 밖.
     프리프린트 (arXiv · 동료 심사 전) — 숫자는 심사 뒤 바뀔 수 있다. 저자 이메일 · 감사 문구 세부는 싣지 않았다.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). 우리 MLIP (UMA) 값도 위치만 댄다. -->

# Accelerating Equivariant Interatomic Potentials for Molecular Dynamics through Radial Tabulation and Kernel Fusion — Jaekyun Yoo, Suyeon Ju (arXiv:2611.31865v1 [cond-mat.mtrl-sci], 2026-11-24)

> slug `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` · DOI 없음 (arXiv:2611.31865v1 · 프리프린트) · type `comp — 방법 · 소프트웨어: 등변 MLIP GPU 추론 백엔드 (JET-MLIPs · 반경 가중치 3차 Hermite 표 + 합성곱 커널 융합) · LAMMPS MD` · PDF `litdb/inbox/yoo2026_C1_main.pdf` (git 무시 자리 · 85 쪽 · SI 포함) · digested `2026-12-18`
> elements: Li, P, S, Cl, F, C, O, H, Co, Si
> methods: MLIP, MD, SevenNet, MACE, NequIP-OAM, Nequix, EquFlash, LAMMPS, Green–Kubo, MSD, Nernst–Einstein, GPU kernel
> 작성: 듀엣 litdb-curator 세션 · 2026-12-18 · 1저자 12-18 업로드 C1 (N-183)
> **저자**: **Jaekyun Yoo** · **Suyeon Ju** — 둘 다 'Independent Researcher' (소속 기관 없음) [인쇄 · p.1]. 저자 기여: 둘이 함께 구상 · Yoo 가 구현 · 측정 · 초고 (p.38–39 · 세부는 원문).
> **코드 · 자료 공개**: JET-MLIPs 코드 공개 (GitHub `yanselmo-jk/jet-mlips` · CC BY-NC-SA 4.0 · LAMMPS 에서 온 파일은 GPLv2) · 모델 가중치는 재배포 안 함 · 벤치마크 입력 · 스크립트 · 원자료는 '요청 시' · 모델 개발자와 독립으로 개발 [인쇄 · p.38 · `txt_p38_data_availability.png`]. 감사 문구: 외부 연구비 없음 · AI 도구 도움을 받았다고 저자가 밝힘 [인쇄 · p.39].
> **이웃 카드 (링크만)**: [`park2024_sevennet_parallel_gnn_md`](park2024_sevennet_parallel_gnn_md.md) (SevenNet 원전 · 이 논문 SI ref [18])
> **이 카드에서 실제로 본 그림**: 위 머리 주석 그대로 (48 장 전부 원해상도).

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

### 0-1. 판정 다섯

1. **분류 = DFT 축 (MLIP · MD 도구) 의 🔧 방법 원전 · DEM 0**. 새 물질 계산이 아니라 **이미 공개된 등변 MLIP 체크포인트 15 개 (다섯 계열) 를 다시 학습하지 않고 GPU 에서 더 빠르고 적은 메모리로 돌리는 백엔드** 를 낸 논문이다. argyrodite 물성 4축 · ESW · 우리 정본 값과 같은 줄에 놓을 숫자가 없다 (Li₆PS₅Cl 확산 값은 '응용 예' 이고 소환값 · §7-1). 입자 · 압착 · 기공 내용 0 → `comparison_vs_ours_DEM.md` · `INDEX_DEM.md` 행 없음.
2. **핵심 주장** = 등변 합성곱에서 **TP (텐서곱) 보다 반경 MLP 가 간선당 연산 · 메모리의 대부분을 차지** 한다 (7net-0: 반경 MLP 66,048 FMA 대 TP 6848 FMA / 간선 · W(r) 만 3765 MiB) [인쇄 · p.10–11 · Fig. 2]. 학습이 끝난 모델의 W(r) 은 거리 (와 원소쌍) 만의 고정 함수이므로 **3차 Hermite 표로 바꾸고** 합성곱 전체를 한 커널에 넣으면 시간 · 메모리가 함께 준다 (§2.3 p.11–13).
3. **성능** — 5632 원자 LiPF₆/EC/EMC 액체, H200 한 장, D3 없이: 각 계열의 기존 TP 가속 백엔드보다 **1.5–5.9× 빠르고 전체 실행 최대 메모리 2.4–24× 적다** (Table 2 · p.23) [인쇄]. 단일 호출로는 7net-nano 가 **2,883,584 원자** 까지 들어간다 (cuEquivariance 180,224) [인쇄 · p.31]. 12 GB 소비자 GPU 에서도 돈다 (p.31).
4. **정확도 판정 틀이 핵심 기여** — '정밀도 예산' (§2.4): 가속판의 편차를 **기존 fp32 백엔드 자신의 흔들림** (fp32 대 fp64 반올림 · 반복 호출 산포 · 혼돈 증폭) 에 견준다. fp64 로 떼어 본 표 오차는 fp32 반올림보다 9–55 배 (전해질) · 43–188 배 (고체 셋) 작다 [인쇄 · p.20]. 14 모델 rms 힘 오차 비 0.54–1.02 (Table 1). 예외는 NequIP-OAM L 의 에너지 상수 이동 (≈ 6 × 10⁻⁷ eV/atom · 힘 무관) 하나 [인쇄 · p.37].
5. **Li₆PS₅Cl 응용 (§3.6) 은 '도구가 쓸 만하다' 는 시연이지 검증 자료가 아니다** — 7net-nano-6.0 + D3 로 11,232 원자 · 최대 20 ns. 300 K x = 0.615 의 Nernst–Einstein σ 6.95 mS/cm 는 **측정 2–5 mS/cm 보다 크다** 고 원문 스스로 적는다 (Haven 1 가정) [인쇄 · p.34]. 1저자 읽기 노트의 경고 그대로 **우리 결과를 이 NE 값으로 검증하지 않는다** (§7-1 · §10).

### 0-2. ★ 고른 의도 대조 (1저자 말: "첫번째 논문이고 dft, dem 잘 분류해서 써줭" · "본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘" · 1저자 읽기 노트 2026-12-15)

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT 쪽으로 쓸 것이 있나 | **채움 (도구 · 방법) · 물성 값 대조는 없음** | MLIP MD 비용 · 메모리 한계를 줄이는 방법 (§2.2–2.5) · 정밀도 예산 판정 틀 (§2.4 · §3.1) · 수송 계산 비용 환산 (p.33) · DFT 계산은 0 (D3 는 경험 보정) |
| DEM 쪽으로 쓸 것이 있나 | **없음** | 입자 · 접촉 · 압착 · 기공 · 응력–변형 0. '고체' 는 LiCoO₂ · Si · a-SiO₂ 벤치마크 셀일 뿐 |
| 둘을 섞지 않고 나눠 쓰기 | **채움** (카드 판정) | DFT 표 (`comparison_vs_ours.md` §J-0 약칭 한 행 · **§J-118** 블록) 에만 · DEM 표 · `INDEX_DEM.md` 행 없음 |
| 읽기 노트: §3.6 Li₆PS₅Cl MD 전도도 | **채움 (값 있음) · 검증용 아님** | D(400 K) 9.17 / 7.54 / 7.09 × 10⁻⁷ cm²/s · Ea 0.24 / 0.28 / 0.29 eV (Table 4) · σ_NE(300 K, x = 0.615) 6.95 mS/cm > 측정 2–5 (p.34) |
| 읽기 노트: NE 값으로 우리 결과를 검증하지 말 것 | **맞음 (원문도 같은 방향)** | Haven 비 1 가정 · 측정보다 큼 · MSD 기울기 0.80–0.88 (갇힘 기여) → 소환값 · 비교 자리에 두지 않는다 |
| SI 누락 | **없음** | 본문이 부르는 SI 절 S1–S6 · Table S1–S7 · Fig. S1–S9 · Algorithm S1–S2 가 같은 PDF p.49–85 에 전부 있다. 원자료 · 입력은 '요청 시' 라 받을 수 없음 (누락 아님) |

---

## 1. 한 줄 요약

NequIP 계열 등변 MLIP 의 합성곱에서 반경 MLP 를 fp64 로 미리 계산한 3차 Hermite 표로 바꾸고 이웃 모음 · 구면조화 · TP · 힘 역전파를 한 GPU 커널에 합친 JET-MLIPs 를 내어, 공개 체크포인트 15 개를 재학습 없이 LAMMPS 에서 1.5–5.9× 빠르고 2.4–24× 적은 메모리로 돌리며, 그 편차가 기존 fp32 백엔드 자신의 흔들림 안에 든다는 것을 '정밀도 예산' 으로 보인 뒤, 10⁴ 원자 · 수 ns 의 점도 (Green–Kubo) 와 Li₆PS₅Cl Li 확산을 GPU 한 장으로 계산해 보인 소프트웨어 방법 논문.

---

## 2. 메타

- **서지**: arXiv:2611.31865v1 [cond-mat.mtrl-sci], 2026-11-24 [인쇄 · p.1 왼쪽 띠]. 학술지 게재 정보 없음 (프리프린트).
- **분량**: 85 쪽 = 본문 p.1–37 (Fig. 1–6 · Table 1–4 · 식 1–5) · 자료 공개 · 기여 · 감사 p.38–39 · 참고문헌 65 개 p.39–47 · TOC 그림 p.48 · SI p.49–85 (SI p.1–37 · 절 S1–S6 · 식 SI (1)–(5) · Algorithm S1–S2 · Table S1–S7 · Fig. S1–S9 · SI 참고문헌 19 개 p.84–85).
- **SI 완전성**: 본문이 부르는 SI 항목 (S1.1–S6 · Table S1–S7 · Fig. S1–S9 · Algorithm S1–S2) 을 하나씩 찾아 모두 있음을 확인. **SI 누락 없음.** 벤치마크 입력 · 원자료는 '요청 시' (p.38) — 파일로 없다.
- **계산 환경**: NVIDIA H200 NVL (141 GB · sm_90) 한 장 · AMD EPYC 9654 ×2 · Ubuntu 24.04 · PyTorch 2.7.1 · CUDA 12.6 · LAMMPS 22Jul2025 u6 (ML-IAP · Kokkos) · stable 2Aug2023 u3 (SevenNet e3gnn) · TF32 끔 · MPI 1 · OpenMP 1 [인쇄 · p.49–50 (SI p.1–2)]. 수송 계산은 H200 또는 RTX 2080 Ti (p.50).
- **모델 15 개 (다섯 계열)**: SevenNet (7net-nano-5.5 · nano-6.0 · 0 · omni) · MACE (MP-0 medium · MPA-0 medium · OMAT-0 medium · MP-0 large) · NequIP-OAM (S · M · L) · Nequix (mp-1 · oam-1) · EquFlash (V1 · V2). 매개변수 수로 small < 10⁶ · medium 10⁶–10⁷ · large > 10⁷ (p.15 · Table S2).
- **비교 상대 ('기존 TP 가속 백엔드')**: SevenNet · MACE = cuEquivariance (Kokkos ML-IAP) · NequIP-OAM = OpenEquivariance (ML-IAP) · EquFlash = GGNN ML-IAP 래퍼 + cuEquivariance · Nequix = nequix PyTorch + OpenEquivariance 를 JET-MLIPs CUDA graph 래퍼 안에서 [인쇄 · p.16].
- **오타 · 표기** (값에 영향 없음): Ea 를 본문은 '0.29(2)' (p.33) · Table 4 는 '0.29 ± 0.02' (같은 값 · 꼴만 다름).

---

## 3. 핵심 수치 (★ 전부 쪽 · 그림 표지 병기)

### 3-1. 병목의 크기 (§2.2 · p.9–11 · `fig_2.png` · `tab_S1.png`)

| 항목 | 값 | 표지 |
|---|---|---|
| 7net-0 반경 MLP 연산 / 간선 / 층 | N_B H + (n_h − 1)H² + H N_W = 8·64 + 1·64² + 64·960 = **66,048 FMA** | [인쇄 · p.10] |
| 7net-0 TP 연산 / 간선 / 층 | **6848 FMA** (반경 MLP 의 약 1/10) · 경로 (1,1,1) 하나는 6 FMA | [인쇄 · p.10] |
| W(r) 크기 / 간선 / 층 (7net-0) | 4 N_W B = **3840 B** | [인쇄 · p.10] |
| 7net-0 · 5632 원자: W 전체 | 다섯 층 합 **3765 MiB** · 한 층 최대 1036 MiB | [인쇄 · p.11 · Fig. 2a] |
| Fig. 2 막대 (7net-0 · 5632 원자) | B, Y 18.4 MiB · a1, a2 691 MiB · W 3765 · ∂E/∂W 3765 · kernel only 의 ∂E/∂a2 345 MiB · 표 (N′ = 2041 행) 108.6 MiB · 버퍼 (g_Y, g_r) 54.0 MiB | [인쇄 · Fig. 2 안 숫자] |
| 반경 MLP / TP FMA 비 (SevenNet) | 7net-nano-5.5 가운데 층 10.2 → 7net-omni 가장 넓은 층 4.1 · 첫 · 끝 층 18–39 | [인쇄 · p.24 · Table S1] |
| e3nn TP 비중 | 7net-l3i5 추론 시간의 89 % (ref 26) · cuEquivariance 로 바꾸면 합성곱 시간 89–91 % 제거 (Fig. S9a) | [인쇄 · p.3] |

### 3-2. 정확도 — Table 1 (p.19 · `tab_1.png`) · 정밀도 예산 (§2.4 · §3.1)

Table 1 = JET kernel + table 의 힘 오차 ÷ 기존 백엔드 힘 오차 (fp64 기준 · 전해질 MD 10 프레임 · SevenNet 기준 백엔드는 FlashTP) [인쇄]:

| 모델 (원자 수) | 기존 rms (10⁻⁶ eV/Å) | JET rms | rms 비 | max 비 |
|---|---|---|---|---|
| 7net-nano-5.5 (5632) | 1.42 | 1.42 | 1.01 [1.00, 1.01] | 0.89 |
| 7net-nano-6.0 (5632) | 1.51 | 1.48 | 0.98 | 0.89 |
| 7net-0 (5632) | 1.29 | 1.27 | 0.98 | 1.03 |
| 7net-omni (352) | 1.27 | 1.27 | 0.99 | 0.88 |
| MACE-MP-0 medium | 4.54 | 4.54 | 1.00 | 0.96 |
| MACE-MPA-0 medium | 6.77 | 4.80 | **0.71** | 1.01 |
| MACE-OMAT-0 medium | 8.96 | 4.86 | **0.54** | 0.95 |
| MACE-MP-0 large | 4.82 | 4.67 | 0.97 | 0.99 |
| NequIP-OAM S | 7.70 | 5.33 | **0.69** | 0.99 |
| NequIP-OAM M | 5.54 | 5.38 | 0.97 | 1.06 |
| NequIP-OAM L (352) | 3.50 | 3.58 | 1.02 | 1.07 |
| nequix-mp-1 · oam-1 | 4.64 · 4.63 | 4.59 · 4.57 | 0.99 · 0.99 | 1.02 · 0.99 |
| EquFlash V1 (352) | 1.77 | 1.81 | 1.02 | 0.88 |

- 비 < 1 인 셋 (OMAT 0.54 · OAM S 0.69 · MPA 0.71) = 반경 가중치를 fp64 로 미리 계산해 fp32 반올림을 피한 덕이라고 저자는 '아마도' 로 설명 [인쇄 · p.19].
- 같은 배치 반복 호출 산포: JET (1.1–5.5) × 10⁻⁶ 대 기존 (1.4–21) × 10⁻⁶ eV/Å · **15 모델 모두 JET 가 작다** (순전파가 원자적 덧셈 없이 결정적) [인쇄 · p.19–20 · Table S3].
- 표 격자 수렴: N 두 배 → W 오차 1/16 · W′ 오차 1/8 · 힘 오차가 fp32 바닥에 닿는 N = 1024–2048 (MACE-MP-0 medium 만 4096) → 기본 N = 2048 (MACE 4096) [인쇄 · p.20 · Fig. 3a,b · Fig. S3].
- SevenNet N = 2048: kernel + table 대 kernel only 최대 힘 차 1.0 × 10⁻⁵ eV/Å = fp32 바닥 · 표만 fp64 로 뗀 rms 오차는 fp32 바닥보다 9–55 배 (전해질 · Fig. S2) · 43–188 배 (LiCoO₂ · 다이아몬드 Si · a-SiO₂ · Table S4) 작다 · 전해질에서 표 때문의 최대 힘 성분 변화 ≤ 1.8 × 10⁻⁶ < FlashTP · e3nn 반복 산포 (3.1–6.4) × 10⁻⁶ eV/Å [인쇄 · p.20].
- 에너지: SevenNet · NequIP-OAM · Nequix rms 에너지 오차 ≤ 6.1 × 10⁻⁷ eV/atom (원자당 에너지의 약 10⁻⁷ · 총에너지 fp32 분해능의 2 배 안) · MACE · EquFlash 는 원자 에너지 fp32 합산이 바닥을 올려 JET 가 기존의 1.01 배 안 [인쇄 · p.18 · `txt_p18_energy_error_scope.png`].
- 혼돈 발산: 7net-nano-5.5 두 궤적 RMSD 가 e 배 되는 시간 = FlashTP 끼리 110 fs · JET 끼리 109 fs · 둘 사이 115 fs [인쇄 · p.20].
- NVE: 100 ps (7net-nano-5.5 · 7net-0 × FlashTP · kernel only · kernel + table) 표류 < 3 × 10⁻⁵ meV/atom/ps · 2 ns 로 늘려도 그 한도 안 (kernel + table 1.7 × 10⁻⁷ · kernel only −1.7 × 10⁻⁶ meV/atom/ps) [인쇄 · p.22 · p.59 (SI p.11)].

### 3-3. 속도 · 메모리 — Table 2 (p.23 · `tab_2.png` · 5632 원자 · NVE 0.5 fs · D3 없음 · 재빌드 없는 단계 시간 중앙값)

| 모델 | 기존 백엔드 ms/step · GiB | JET kernel + table ms/step · GiB | 속도비 | 같은 래퍼 속도비 | 메모리비 [카드 산술 = 기존 GiB ÷ JET GiB] |
|---|---|---|---|---|---|
| 7net-nano-5.5 | 19.9 · 2.67 | 3.5 · ≤1.04 | 5.7 | 3.2 | ≥ 2.6 |
| 7net-nano-6.0 | 21.1 · 3.39 | 4.1 · ≤1.06 | 5.2 | 3.4 | ≥ 3.2 |
| 7net-0 | 45.3 · 6.34 | 10.9 · ≤1.34 | 4.1 | 2.6 | ≥ 4.7 |
| 7net-omni | 187.9 · 29.4 | 63.4 · ≤3.88 | 3.0 | 2.4 | ≥ 7.6 |
| MACE-MP-0 medium | 60.3 · 18.4 | 10.3 · 0.76 | 5.9 | 4.1 | 24 |
| MACE-MPA-0 medium | 64.9 · 19.5 | 13.0 · 3.07 | 5.0 | 3.5 | 6.4 |
| MACE-OMAT-0 medium | 64.9 · 19.5 | 12.9 · 3.07 | 5.0 | 3.5 | 6.4 |
| MACE-MP-0 large | 64.2 · 14.6 | 13.4 · 1.49 | 4.8 | 3.1 | 9.8 |
| NequIP-OAM S | 6.9 · 0.71 | 2.0 · 0.29 | 3.5 | 1.9 | 2.4 |
| NequIP-OAM M | 44.8 · 5.92 | 11.7 · 0.73 | 3.8 | 3.2 | 8.1 |
| NequIP-OAM L | 139.6 · 15.3 | 37.9 · 1.47 | 3.7 | 3.3 | 10.4 |
| nequix-mp-1 · oam-1 | 74.0 · 11.8 | 25.0 / 24.9 · 1.21 | 3.0 | 3.0 | 9.8 |
| EquFlash V1 | 868.7 · 114.7 | 365.2 · 10.7 | 2.4 | – | 10.7 |
| EquFlash V2 | 1040.0 · 125.2 | 703.1 · 33.5 | 1.5 | – | 3.7 |

- 모든 값 [인쇄] (메모리비 칸만 [카드 산술] · Fig. 4b 의 인쇄 숫자 표지 ≥2.6 · ≥3.2 · ≥4.7 · ≥7.6 · 24 · 6.4 · 9.8 · 2.4 · 8.1 · 10 · 11 · 3.7 과 맞음). '≤' = SevenNet 은 e3gnn 이라 nvidia-smi 전체 GPU 상한 → 메모리비는 하한 (p.17 · p.30).
- 상류 (가속 안 한) 모델 ms/step: 7net-nano-5.5 112.8 · 7net-0 328.5 · 7net-omni OOM · MACE-MP-0 medium 318.1 · NequIP-OAM L 561.2 [인쇄]. 0.5 fs 에서 43.2 ms/step = 1 ns/day.
- 묶음별 (Fig. 4 · 묶음은 매개변수 수 기준 · **7net-0 은 small · NequIP-OAM L 은 medium** 에 든다): 속도 small 3.0–5.7 · medium 3.7–5.9 · large 1.5–4.8 · 메모리 small 2.4–9.8 · medium 6.4–24 · large 3.7–10.7 (본문 p.30) / '3.7–11' (Fig. 4b 반올림) [인쇄].
- 1 ns/day 넘는 모델 3 → 12 개 · 7net-nano-5.5 12.3 ns/day · 7net-0 4.0 · MACE-MP-0 medium 4.2 (5632 원자 · 0.5 fs) [인쇄 · p.22].

### 3-4. 시간 분해 (§3.3 · p.26–27 · Fig. S9 · `fig_S9.png`)

- **표의 몫 (SevenNet 만 직접 분리 가능)**: 합성곱 블록 시간 7.5 → 2.3 ms (7net-nano-5.5) · 27.3 → 8.0 ms (7net-0) · 약 70 % 제거 [인쇄 · p.26 · Fig. S9a]. 층 합산 합성곱 커널은 표로 3.4–4.7× (Fig. 3d) · 모델 호출 전체 1.7–3.2× [인쇄].
- 7net-omni 가장 넓은 층: 역전파 경로 묶음 kernel only 32 → table 8 (레지스터 여유) [인쇄 · p.26].
- **표 없이 (kernel only)**: e3gnn 경로로 cuEquivariance 대비 2.3 · 2.0 · 1.5 · **0.9×** (nano-5.5 · nano-6.0 · 0 · omni) — 이득은 주로 LAMMPS 통합 (GPU 간선 빌드가 가장 큼) [인쇄 · p.26 · Fig. S9c,g].
- **같은 래퍼 대조**: 커널만 다른 조건에서 1.9–4.1× (SevenNet · MACE · NequIP-OAM) 대 종단 3.0–5.9× · NequIP-OAM M 의 3.8× = 래퍼 1.2× × 커널 3.2× [인쇄 · p.27].
- 합성곱 블록 (Fig. S9a · ms · 인쇄 숫자): nano-5.5 e3nn 82.8 · FlashTP 18.7 · cuEq 9.0 · OEQ 11.0 · kernel only 7.5 · table 2.3 / 7net-0 270.4 · 58.2 · 23.0 · 28.8 · 27.3 · 8.0 / omni e3nn OOM · 338.8 · 104.5 · 255.2 · 185.8 · 39.4. 메모리 (Fig. S9b · MiB): nano-5.5 10783 · 1761 · 1696 · 1749 · 140.7 · 61.3 / 7net-0 12283 · 2506 · 2382 · 2376 · 151.8 · 92.6 / omni OOM · 15137 · 14351 · 14321 · 492.3 · 403.3 [인쇄].
- D3 포함 (Fig. S9d): cuEquivariance 대비 22.4 · 21.0 · 12.5 · 4.8× (nano-5.5 · nano-6.0 · 0 · omni) · FlashTP 대비 26.2 · 26.1 · 14.9 · 8.8× · JET-D3 는 2.6–2.7 ms/step 만 더함 (상류 D3 는 119–186) [인쇄 · p.62 (SI p.14)]. 응용 셀 (Fig. S9d 오른쪽 · ms/step · e3nn · FlashTP · JET): 전해질 10,040 원자 370.8 · 218.1 · 11.21 (**19.5×**) · Li₆PS₅Cl 11,232 원자 486.1 · 387.8 · 12.97 (**29.9×**) [인쇄] — 두 배율은 **FlashTP 대비** (218.1/11.21 = 19.5 · 387.8/12.97 = 29.9 [카드 산술]).

### 3-5. 크기 · 메모리 한계 (§3.4–3.5 · p.27–31 · Fig. 5 · 6 · S7 · S8)

- 크기 늘리면 SevenNet 속도비는 줄어든다: 전해질 5632 원자 5.8 · 5.2 · 4.1 · 3.0× → cuEquivariance 가 담는 가장 큰 크기에서 3.7 · 3.9 · 3.0 · 2.6× · 조밀 고체 셋에서 7net-nano-5.5 는 11.0–14.0× (70–360 원자) → 3.4–4.2× [인쇄 · p.27–28]. 까닭 = 기존 백엔드의 원자 수와 무관한 고정 비용 (≈ 14 ms · 호스트 런치 · ghost 교환) [인쇄 · p.28 · p.64 (SI p.16)].
- MACE-MP-0 medium 은 수천 원자 뒤 5.4–6.1× 평탄 (원인 '풀리지 않음') · nequix-mp-1 은 크기와 함께 2.9–3.4× 로 오름 [인쇄 · p.28]. 작은 셀 nequix ≈ 1.1× · EquFlash V2 ≈ 1.5–2× [판독 · Fig. 5g,i].
- 지수 맞춤 t ∝ N^α (N ≥ 4000): JET α = 0.87–0.98 · 기존 백엔드 SevenNet · OAM M 0.68–0.89 [인쇄 · p.28 · Fig. S8].
- **단일 호출 최대 크기 (H200 · 원자 수를 두 배씩 늘린 시험 = 정확한 한계 아님)**: JET 7net-nano 2,883,584 · 7net-0 1,441,792 · 7net-omni 360,448 · MACE-MP-0 medium 720,896 · NequIP-OAM M 360,448 · nequix-mp-1 720,896 · EquFlash V1 45,056 · V2 22,528 / cuEquivariance nano 180,224 · 7net-0 90,112 · omni 22,528 · 기존 MACE · OAM M 90,112 · Nequix 45,056 · GGNN 5632 [인쇄 · p.31].
- 5632 원자 단일 호출: JET nano-5.5 · 7net-0 · omni 0.21 · 0.42 · 1.92 GiB 대 FlashTP 2.22 · 5.48 · 26.1 · cuEq 2.16 · 5.35 · 25.3 GiB [인쇄 · p.30].
- 12 GB RTX 4070 SUPER (WSL2): JET 5632 원자 6.27 · 1.54 · 0.185 ns/day (nano-5.5 · 0 · omni) — H200 위 기존 백엔드 최고 (OEQ 2.24 · 0.86 · 0.132) 보다 높다 · 7net-omni 는 FlashTP · cuEq 모두 안 들어감 [인쇄 · p.31].

### 3-6. 수송 응용 (§3.6 · p.33–34 · Table 3 · 4 · `tab_3.png` · `tab_4.png`) — ⛔ 소환값

| 계 | 원자 | 값 | 표지 |
|---|---|---|---|
| EMC (순수) | 10,050 | η = 0.956 ± 0.014 mPa·s (298.15 K) | [인쇄 · Table 3] |
| 0.94 M LiPF₆ in EC/EMC | 10,040 | η = 3.17 ± 0.15 | [인쇄] |
| 2.02 M LiPF₆ in EC/EMC | 10,704 | η = 9.27 ± 0.33 | [인쇄] |
| Li₆PS₅Cl x = 0.25 | 11,232 | D (350 · 375 · 400 K) = 3.46 · 5.88 · 9.17 × 10⁻⁷ cm²/s · Ea 0.24 ± 0.02 eV | [인쇄 · Table 4] |
| x = 0.50 | 11,232 | 2.39 · 4.54 · 7.54 · Ea 0.28 ± 0.02 | [인쇄] |
| x = 0.615 | 11,232 | 2.13 · 4.17 · 7.09 · Ea 0.29 ± 0.02 | [인쇄] |
| x = 0.615 · 300 K · 20 ns | 11,232 | D = 4.33 × 10⁻⁸ (RSD 6.7 %) → σ_NE = 6.95 mS/cm (측정 2–5 · x 0.52–0.62) | [인쇄 · p.34] |

- Ea 재계산: x = 0.25 → ln(9.17/3.46) · k_B / (1/350 − 1/400) = 0.235 eV · x = 0.615 → 0.290 eV (두 끝점만) [카드 산술] — 표와 맞음.
- 비용 (0.94 M 셀 · D3 포함 단계 시간 기준): 한 액체 3 × 10 ns = e3nn 129 일 · FlashTP 76 일 · JET + JET-D3 3.9 일 · 세 액체 = 1 년 넘게 · 7 개월 넘게 · 12 일 [인쇄 · p.33]. 검산: 11.21 ms × 10⁷ 단계 (1 fs · 10 ns) × 3 = 3.9 일 · 370.8 ms 로는 129 일 [카드 산술].
- 2.02 M 실제 생산: 복제 셋이 H200 한 장을 나눠 써 복제당 2.87 ns/day → 3.5 일 [인쇄 · p.33].

---

## 4. ★ 절별 결과 (원문 절 순서)

- **1 서론 (p.2–5)**: 수송 성질은 수–수십 ns (10⁵–10⁸ 회 모델 평가) 가 필요하고, GPU 메모리가 셀 크기를 막아 다결정 · 계면 · 액체 전해질에 특히 불리하다 [인쇄 · p.2]. TP 가속 (cuEquivariance · FlashTP · OpenEquivariance) 은 W(r) 을 커널 밖 입력으로 받는다 → 반경 MLP 는 가속되지 않았다 (p.3). 표 방식의 선례 DP Compress 는 fp64 에서만 정확도를 확인했고 fp32 에서는 표를 촘촘히 해도 오차가 안 줄었다 · DPA4C 는 자기 구조 전용 (p.3–4). 이 논문의 물음 = '표 + 커널 융합이 이미 공개된 NequIP 계열 체크포인트에 통하나' (p.4).
- **2.1 NequIP 합성곱 (p.5–8 · Fig. 1 · 식 1–5)**: 식 (1) h_i = Conv_t({y_j, r_ij}) · (2) Bessel 기저 × f_cut · (3a) W(r) = MLP(B(r)) ∈ R^{N_W} (SiLU) · (3b) 원소쌍 의존 변환 r̃ = T(r; Z_i, Z_j) (MACE-MPA-0 · OMAT-0) · (4) 경로 p = (l₁, l₂, l₃) 마다 채널 u 마다 스칼라 가중치 하나 · (5) 이웃 합 ÷ ν [인쇄 · `eq_01_conv_operator.png` · `eq_02_05_bessel_radial_mlp_tp_message.png`]. 커널은 순전파와 힘 역전파 (F = −∂E/∂r) 를 바꾸고, 학습 (매개변수 미분) 은 범위 밖 (p.8).
- **2.2 병목 (p.8–11 · Fig. 2 · Table S1)**: §3-1. 기존 가속기가 반경 MLP 를 커널 밖에 두는 까닭을 저자는 둘로 본다 — 모델마다 다른 기저 · MLP 와 독립 · 레지스터 압박 (p.11).
- **2.3 JET 커널 (p.11–13 · Algorithm S1 · S2)**: 목적지 원자 i 의 이웃 간선을 돌며 출력을 레지스터에 누적 · 넓은 층은 경로 묶음으로 나눔. kernel only = MLP 를 커널 안에서 계산 (SevenNet · fp32 · fp64) · 역전파 두 방식 (split: ∂E/∂a2 를 간선마다 버퍼 · recompute: 묶음마다 MLP 재계산). kernel + table = 3차 Hermite 표 · W 와 W′ 을 같은 다항식에서 → 힘이 표 에너지의 정확한 음의 기울기 (비보존 힘 오차 없음) · 유일한 간선당 전역 메모리 = (g_Y, g_r) 버퍼 (l_max + 1)² + 1 값 [인쇄 · p.12–13 · `txt_p13_table_construction.png` · `alg_S1_fused_forward.png` · `alg_S2_fused_backward.png`].
- **2.4 정밀도 예산 (p.13–14)**: §0-1 ④ · 'MD 에서는 혼돈 때문에 모든 백엔드 궤적이 갈라지므로 NVE 보존과 열역학 · 구조 관측량을 반복 실행 산포와 견준다' · '통계적 동등성 검정이 아니라 시험한 배치 위의 경험적 수용 척도' [인쇄 · `txt_p13_precision_budget.png` · `txt_p14_precision_budget.png`].
- **2.5 어댑터 · MD 통합 (p.14–15)**: 체크포인트의 간선 임베딩 · 반경 MLP · TP · 이웃 모음만 바꾸고 나머지 (종 임베딩 · 선형 · 읽기) 는 그대로 · ASE 계산기 · LAMMPS (SevenNet e3gnn 또는 ML-IAP · 나머지 ML-IAP) · 이웃 목록은 재빌드 때만 GPU 로 올리고 매 단계 GPU 에서 간선 선택 · CUDA graph 재생 · GPU D3 (JET-D3) [인쇄].
- **2.6 계산 세부 (p.15–18)**: 벤치마크 셀 = 5632 원자 (LiPF₆ 64 · EC 128 · EMC 256 · L 38.74 Å · 1.361 g/cm³ · 1.83 mol/L · EC:EMC 질량 30:70) — '보통 1 M 보다 진하지만 공통 시험계' (p.15). 주 지표 = 50–500 단계 사이 10 단계 구간 45 개의 중앙값 (재빌드 영향 제외) (p.16). 수송 설정 §5-2.
- **3.1 정확도 · MD 검증 (p.18–22 · Table 1 · Fig. 3)**: §3-2. 결론 문장 — 15 모델 단일점 + 대조 백엔드가 있는 4 모델 MD 에서 기준 충족 · 예외 NequIP-OAM L 에너지 이동 (p.22).
- **3.2 15 모델 단계 시간 (p.22–24 · Table 2 · Fig. 4)**: §3-3. 매개변수 수는 비용의 척도가 아니다 — MACE-MP-0 large (15.8 M · 4.5 Å · 간선 35.5/원자) 13.4 ms 대 NequIP-OAM L (9.6 M · 6.0 Å · 88.2/원자) 37.9 ms [인쇄 · p.24]. SevenNet 비교는 e3gnn 대 ML-IAP 라 인터페이스 차이가 섞임 · 양쪽 ML-IAP 로 하면 5.1 · 4.7 · 3.8 · 2.9× (p.24). 넓은 모델일수록 속도비가 작다 (MLP/TP 비가 작아서 · MACE large 에서 합성곱이 GPU 시간의 44 % · medium 65 %) [인쇄 · p.24].
- **3.3 분해 (p.26–27)**: §3-4. 합성곱이 빨라지면 남은 시간은 합성곱 밖 모듈로 옮겨 가 '다음 한계' 가 된다 (p.27).
- **3.4 크기 스케일링 (p.27–30 · Fig. 5 · S8)**: §3-5. 작은 셀 속도비 = 런치 고정 비용 · 큰 셀 = 커널 처리량 · 한계 너머에서는 비교가 '속도' 에서 '되느냐' 로 바뀐다 (p.28–30).
- **3.5 메모리 (p.30–31 · Fig. 6 · S7 · Table S6 · S7)**: §3-5. 기존 백엔드는 JET 가 4–55 % 쓰는 크기에서 OOM 이거나 80–99 % 를 쓴다 (p.31 · Table S7).
- **3.6 수송 응용 (p.33–34 · Table 3 · 4)**: §3-6 · §5-2.
- **3.7 이식성 · 한계 (p.35–37)**: DP Compress 의 fp32 한계와 어긋나 보이는 것은 '판정 기준' 차이 — 그쪽은 압축 안 한 fp32 오차 · 기준 정밀도를 안 밝힘 → 그 한계는 유도 물성에서 증폭된 fp32 반올림으로 보인다 [인쇄 · p.35]. 표가 되는 조건 = 반경 가중치가 거리 · 원소쌍에만 의존 (GRACE · TACE 직접 · EquiformerV3 · eSEN · TECE 는 반경 함수만 · Prophet 은 안 됨) (p.35). 검증 범위 세 단계 · 한계 목록 §10 [인쇄 · `txt_p36_validation_scope.png` · `txt_p36_scope_limits.png`].
- **4 결론 (p.37)**: '반경 MLP 와 간선당 중간값을 없애는 것이 TP 만 가속하는 것보다 시간 · 메모리 병목을 함께 푼다' · DPA4C 는 구조를 함께 설계해 풀었고 JET 는 재학습 없이 기존 체크포인트에서 푼다 [인쇄 · `txt_p37_conclusion.png`].
- **SI S1 (p.49–51 · SI p.1–3)**: 시험계 (352 원자 축소 셀 · 크기 시험 복제 11,264–2,883,584 원자 · LiCoO₂ 360–39,936 · Si 216–262,144 · a-SiO₂ 70–70,000) · 하드웨어 · 실행 규약 (GPU 사용률 3 % 이하 3 초 뒤 시작 등).
- **SI S2 (p.52–56 · SI p.4–8)**: 경로 · 층 모양 (SevenNet 층 식 SI (1)–(5) · `eq_SI_01_05_sevennet_layer.png`) · 융합 전후진 커널 · 경로 묶음과 빌드 때 특수화 · **표 세부 (S2.4 · p.54–55)**: 노드마다 W_c(r_k) · W′_c(r_k) · 차분몫 · W′_c(r_{k+1}) 네 fp32 를 16 B 한 번에 읽음 · 안전장치 셋 = 차분몫 fp64 선계산 (안 하면 N = 8192 에서 최대 힘 오차 1.4 × 10⁻³ eV/Å) · r_on (5.0 · 4.5 · 5.5 Å) 에 노드 맞춤 → N = 2048 이 2047 · 2041 · 2041 · (N′ − 1)/r_c 를 fp32 둘의 합으로 (안 하면 간선 길이 상대 반올림 최대 6 × 10⁻⁸ · 에너지 계통 치우침) [인쇄]. LAMMPS 통합 (CUDA graph · GPU 간선 빌드가 LAMMPS 호스트 루프와 비트 단위로 같은 간선 집합 · ghost 원자 접어 넣기) (S2.5).
- **SI S3 (p.57–60 · SI p.9–12)**: 기준 시험 전체 표 (Table S3 · S4) · MD 검증 (Table S5 · Fig. S4 · S5): 혼합 백엔드 쌍도 같은 쌍과 같은 속도로 발산 (e 배 109–115 fs) · 100 ps 후반 세 백엔드 위치 에너지 1.5 × 10⁻⁴ eV/atom · 온도 1.1 K · 압력 0.4 % 안 · Li–O · Li–F RDF 첫 봉우리 한 칸 (0.025 Å) 안 · 배위수 0.06 안 · 큰 양의 압력 (12,500 · 8400 bar) 은 D3 를 빼고 D3 포함 부피에서 돌린 탓 · 100 ps Li MSD 는 낱 도약에 좌우돼 동등성 지표로 안 씀 [인쇄 · p.59 (SI p.11)]. 다른 계열 10 ps NVE 표류 범위가 기존 백엔드와 겹침 (씨앗 간 폭 1.2–4.1 × 10⁻⁴ meV/atom/ps = 비교 해상도) [인쇄 · p.59–60].
- **SI S4 (p.61–66 · SI p.13–18)**: 재빌드 비용 (S4.1) · JET-D3 (S4.2 · 상류 D3 와 |ΔF| ≤ 1.2 × 10⁻⁷ eV/Å · 단독 3.16 ms (5632) · 상류 92.2 · 45,056 원자에서 상류 D3 는 오류로 멈추고 JET-D3 는 360,448 원자 499 ms) · 단계 타임라인 (S4.3 · Fig. S6) · 모델 호출 스케일링 (S4.4 · Fig. S7) · 통합 절제 (S4.5 · GPU 간선 빌드 끄면 nano-5.5 table 6.24 → 11.07 ms) · 크기 · 고체 (S4.6 · α 맞춤 규칙) · 메모리 변형 (S4.7 · split 버퍼 256 B/간선 · 표 자체 17–227 MiB/모델) · 소비자 GPU (S4.8) [인쇄].
- **SI S5 (p.67 · SI p.19)**: 응용 세부 — 점도 계의 용매는 **EC:EMC 3:7 부피비 = EC 36 wt %** (측정 1 M 전해질은 30 wt % · SI ref [16]) · 밀도 1.179 · 1.280 g/cm³ · GK 적분 끊는 자리 50 · 100 · 150 ps · 1667 ps 블록 여섯 · PF₆⁻ 148 개 모두 온전 · 50 ps NVE 표류 2.8 × 10⁻⁴ meV/atom/ps (300.7 K) [인쇄 · `txt_p67_viscosity_composition.png`].
- **SI S6 (p.67–68 · SI p.19–20)**: 지원 범위 — l_max ≤ 4 · 채널 8 의 배수로 층당 128 까지 (넓은 층은 어댑터가 쪼갬) · kernel only 는 SevenNet Bessel(8) + 은닉 64 × 2 만 · 미리 컴파일한 층 모양만 · 그래프 재생은 MPI 1 랭크만 · 다중 GPU 미측정 · 원소쌍 표는 원소 s 개에 s(s+1)/2 개 (전해질 6 원소 → 21 쌍 · 2352 MiB = MPA · OMAT 3.07 GiB 의 대부분) [인쇄].

---

## 5. 방법 ★ (본문 p.5–18 · SI p.49–68)

### 5-1. 적힌 것

- 대상은 **추론 (MD · 단일점)** 만. 학습 · 미세조정은 범위 밖 (p.8). 재학습 없이 공개 체크포인트를 어댑터로 변환 (p.14).
- 정밀도: 실행은 fp32 · 표는 fp64 로 만들어 fp32 로 저장 · 기준은 fp64 평가 (p.13 · p.18).
- 판정: 정밀도 예산 (§2.4) — fp32 대 fp64 반올림 · 반복 호출 산포 · 표만 fp64 로 뗀 오차 · MD 는 NVE 표류 · 관측량을 반복 실행 산포와 견줌.

### 5-2. 수송 계산 설정 (p.17–18 · `txt_p17_viscosity_setup.png` · `txt_p17_li6ps5cl_setup.png` · `txt_p18_ne_haven.png`)

- **모델**: 7net-nano-6.0 + D3(BJ) · JET kernel + table + JET-D3 · LAMMPS [인쇄 · p.17].
- **점도**: EMC 670 분자 · 용액 EC 292 + EMC 440 + LiPF₆ 65 또는 148 · 298.15 K · 1 bar NPT 1 ns → 후반 평균 부피로 → NVT 100 ps → 독립 속도 10 ns NVT 복제 셋 (Nosé–Hoover · 1 fs) · 응력 자기상관 GK 적분의 평탄부 · 전단 성분 다섯 평균 · 2 fs 마다 · 오차 = 복제 셋 평균의 표준오차 [인쇄 · p.17].
- **Li₆PS₅Cl**: mp-985592 정렬 구조 6×6×6 (11,232 원자) · Cl 의 비율 x 를 P 에 안 붙은 'free S' 와 맞바꿈 (x = 0.25 · 0.50 · 0.615 · 0.615 = 중성자 회절 측정 무질서 · ref 50) · 600 K 50 ps 담금질 → 목표 온도 1 bar 등방 NPT 200 ps → 마지막 100 ps 평균 부피 고정 → NVT 4.5–20 ns · 300–400 K · 2 fs · Li 5184 개 MSD 를 '14 Å² 에 닿는 지연 시간부터 실행 길이 절반까지' 선형 맞춤 · RSD 는 He et al. (ref 51) 방식 · σ = n_Li e² D / (k_B T) · **Haven 비 1 가정** [인쇄 · p.17–18].

### 5-3. 안 적힌 것

- Li₆PS₅Cl 셀 부피 (격자 상수) 값 · 각 온도 실행 길이의 낱개 값 (4.5–20 ns 범위만) · NE 에 쓴 n_Li 값 [미확인]. (n_Li 를 a ≈ 9.8–9.9 Å 로 가정하면 σ ≈ 6.7–7 mS/cm 로 인쇄값과 같은 크기 [카드 산술 · 가정 a 는 원문 값 아님].)
- 7net-nano-6.0 의 Li₆PS₅Cl 에 대한 DFT 대비 정확도 (이 논문은 백엔드 사이 일치만 봄 · 모델 자체의 DFT 정확도는 시험 대상 아님) [원문 범위 밖].
- 다중 GPU · 다중 랭크 성능 (범위 밖 · SI S6).

---

## 5a. Figure set ★ (크롭 48 장 = `litdb/figures/yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md/`)

| 무엇 | 파일 (쪽) | 우리 활용 |
|---|---|---|
| Fig. 1 NequIP 구조 · 합성곱 블록 · 반경 MLP 두 꼴 (3a · 3b) | `fig_1.png` (p.6) | 등변 MLIP 합성곱의 그림 설명 (발표용 개념도 참고) |
| Fig. 2 간선당 메모리 흐름: (a) 기존 TP 가속 · (b) kernel only · (c) kernel + table (7net-0 · 5632 원자 MiB 표지) ★ | `fig_2.png` (p.9) | 반경 MLP 가 메모리 병목이라는 근거 |
| Fig. 3 SevenNet 표 크기 N 대 (a) 최대 · (b) rms 힘 오차 비 (fp32 e3nn = 1) · (c) table 대 kernel only 최대 |ΔF| · (d) 커널 속도비 ★ | `fig_3.png` (p.21) | '표 격자는 어디서 수렴하나' |
| Fig. 4 15 모델 (a) 속도비 · (b) 전체 실행 최대 메모리비 (숫자 표지) | `fig_4.png` (p.25) | Table 2 의 그림판 |
| Fig. 5 9 모델 × 4 물질 (전해질 복제 · LiCoO₂ · Si · a-SiO₂) 크기 대 속도비 (a–i) | `fig_5.png` (p.29) | 작은 셀 속도비가 부풀려지는 이유 |
| Fig. 6 9 모델 단일 호출 최대 메모리 대 원자 수 (H200 140.4 GiB 선 · JET 최대 크기 표지) | `fig_6.png` (p.32) | GPU 한 장의 셀 상한 |
| Fig. S1 CG 계수의 희소성 (경로 (1,1,1) · 27 칸 중 6 · 1/√6) | `fig_S1.png` (p.76 · SI p.28) | TP 가 싼 이유 |
| Fig. S2 fp64 로 뗀 표 오차 대 fp32 바닥 (전해질) | `fig_S2.png` (p.77) | 표 오차가 반올림보다 작다는 근거 |
| Fig. S3 다른 계열의 N 수렴 (MACE-MP-0 medium N = 256 비 ≈ 95 [판독]) | `fig_S3.png` (p.78) | MACE 가 N = 4096 인 이유 |
| Fig. S4 100 ps NVE · MSD · RDF · 배위수 (7net-nano-5.5 · 7net-0) | `fig_S4.png` (p.79) | MD 관측량 일치 |
| Fig. S5 2 ns NVE (7net-nano-5.5) 총에너지 변화 · 온도 | `fig_S5.png` (p.79) | 장시간 에너지 보존 (§5b) |
| Fig. S6 Nsight 타임라인 (D3 · TP · 기타 · 잔여) | `fig_S6.png` (p.80) | 가속 뒤 남는 시간이 어디 있나 |
| Fig. S7 모델 호출 시간 대 원자 수 (e3nn · FlashTP · cuEq · OEQ · JET split · table · × = 첫 OOM) | `fig_S7.png` (p.81) | 백엔드별 상한 |
| Fig. S8 9 모델 단계 시간 대 원자 수 + (j) 지수 α | `fig_S8.png` (p.82) | 선형 스케일링 근거 |
| Fig. S9 (a) 합성곱 블록 시간 · (b) 메모리 · (c) D3 없이 · (d) D3 포함 + 응용 셀 · (e) RTX 4070 · (f) MACE · OAM 같은 GPU · (g) 절제 ★ | `fig_S9.png` (p.83) | §3-4 숫자의 출처 (그림 안 인쇄 숫자) |
| Table 1 힘 오차 비 | `tab_1.png` (p.19) | §3-2 |
| Table 2 단계 시간 · 메모리 | `tab_2.png` (p.23 · 가로) | §3-3 |
| Table 3 점도 · Table 4 Li 확산 | `tab_3.png` · `tab_4.png` (p.34) | §3-6 (소환값) |
| Table S1–S7 (FMA 수 · 층 모양 · 오차 전체 · 고체 정확도 · MD 관측량 · 역전파 변형 · OOM 한계) | `tab_S1.png`–`tab_S7.png` (p.69–75 · SI p.21–27) | 세부 대조 |
| 식 (1) · (2)–(5) · SI (1)–(5) | `eq_01_conv_operator.png` · `eq_02_05_bessel_radial_mlp_tp_message.png` (p.7) · `eq_SI_01_05_sevennet_layer.png` (p.52) | 합성곱 정의 |
| Algorithm S1 (융합 순전파) · S2 (융합 역전파) | `alg_S1_fused_forward.png` (p.53) · `alg_S2_fused_backward.png` (p.54) | 구현 구조 |
| 근거 문단 17 장 | `txt_p01_…` – `txt_p67_…` | §12 인용 문장 |

## 5b. 그림 판독 표 (마무리 전 그림에서 다시 읽음)

| 그림 | 읽은 것 | 값 |
|---|---|---|
| Fig. 3a (p.21) | N = 256 최대 힘 오차 비 (fp32 e3nn = 1) | nano-5.5 ≈ 32 · 7net-0 ≈ 24 · omni ≈ 13 [판독] · N ≥ 1024 에서 ≈ 0.85–1.2 [판독] |
| Fig. 3b | N = 256 rms 비 | nano-5.5 ≈ 26 · omni ≈ 14 · 7net-0 ≈ 10 [판독] · N ≥ 1024 에서 ≈ 1 |
| Fig. 3c | table 대 kernel only 최대 |ΔF| | N = 256 ≈ 3.3 · 2.0 · 1.4 × 10⁻⁴ (nano-5.5 · 0 · omni) → N = 2048 ≈ 0.7–1.0 × 10⁻⁵ eV/Å [판독] (본문 인쇄 1.0 × 10⁻⁵) |
| Fig. 3d | 커널 속도비 | omni ≈ 4.7–4.9 · nano-5.5 · 7net-0 ≈ 3.3–3.6 (N ≤ 4096) · N = 8192 에서 omni ≈ 4.2 [판독] (본문 인쇄 3.4–4.7×) |
| Fig. 5g · i | 작은 셀 속도비 | nequix-mp-1 ≈ 1.1 (70 원자) → ≈ 3 · EquFlash V2 ≈ 1.5–2 [판독] |
| Fig. S3 (p.78) | MACE-MP-0 medium N = 256 오차 비 | ≈ 95 [판독] |
| Fig. S5a (p.79) | 2 ns 총에너지 변화 | kernel + table 은 대체로 ±2.7 × 10⁻⁶ eV/atom 띠 안 (몇 번 띠 아래로 살짝) · kernel only 는 ≈ −5 → 끝 ≈ −6 ~ −7 × 10⁻⁶ [판독] (인쇄: 누적 3.4 µeV/atom · rms 요동 2.7) |
| Fig. S5b | 온도 | ≈ 302 → 307–308 K [판독] (인쇄: 3–4 K 오름 · 구조 이완 탓) |
| Fig. S8j (p.82) | α | JET ≈ 0.9–1.0 · 기존 SevenNet ≈ 0.7–0.85 [판독] (인쇄: 0.87–0.98 · 0.68–0.89) |

---

## 6. Post-processing ★

- **점도**: 응력 자기상관의 GK 적분 → 평탄부 (EMC 30–75 ps · 0.94 M 50–100 ps) · 다섯 전단 성분 평균 · 복제 셋 표준오차 (p.17 · p.33). 적분 끊는 자리 50 · 100 · 150 ps (SI S5).
- **확산**: MSD 선형 맞춤 (14 Å² 지연부터 절반 길이까지) · 맞춤 창의 log–log 기울기 0.80–0.88 (약한 아선형 · 갇힘 기여) · 창 후반만 쓰면 D 가 ≈ 1 % 낮아짐 (통계 오차 안) · RSD He et al. 방식 (p.17–18 · p.34).
- **백엔드 교차 확인**: 400 K x = 0.615 를 FlashTP 로 다시 → D 7.07 대 7.09 × 10⁻⁷ (차 0.2 % · RSD 5.5 %) · 평형 부피 0.01 % 안 [인쇄 · p.34 · `txt_p34_ne_conductivity.png`].
- **전도도**: NE (Haven 1) — 상관된 Li 운동을 무시하는 상한 쪽 추정 [추정 · 일반론].

---

## 7. 우리 대비

### 7-1. 우리 DFT · MLIP 대비 → `our_dft_baseline.md` (도구 계보만 · 물성 4축 행 없음 · 표 = `comparison_vs_ours.md` §J-0 약칭 [Yoo26JET] · **§J-118**)

| 항목 | [Yoo26JET] | 우리 (방법만 · 값은 위치만) | 판정 |
|---|---|---|---|
| 모델 계열 | NequIP 계열 등변 MLIP 15 개 (SevenNet · MACE · NequIP-OAM · Nequix · EquFlash) | 우리 계산기 = UMA (`comparison_vs_ours.md` §J-0b) · 대조군으로 SevenNet 계열 (§J-7 · `park2024_sevennet_parallel_gnn_md`) | UMA 는 이 논문의 지원 목록에 없다 → **우리 계산기에 바로 쓸 수 없음**. 지원 조건 (반경 가중치가 거리 · 원소쌍만의 함수 · p.35) 을 UMA 가 채우는지 [미확인] |
| MD 비용 · 셀 크기 | 10⁴ 원자 · 10 ns × 3 을 H200 한 장 3.9 일 · 단일 호출 7net-0 140 만 원자 | 우리 MLIP MD 의 셀 · 길이 계획 (§J-2 '값이 아니라 스케일만') | 위치만 — SevenNet 대조 MD 를 크게 · 길게 돌릴 일이 생기면 후보 도구 |
| 정확도 판정 틀 | 가속판을 '기존 fp32 자신의 흔들림' 에 견줌 (정밀도 예산) | 우리가 백엔드 · 정밀도 · GPU 를 바꿀 때의 점검 규약 (미정) | ✅ 빌려 쓸 수 있는 규약 — 'fp64 기준 · 반복 산포 · NVE 표류 · 관측량 반복 산포' 넷 |
| Li₆PS₅Cl 확산 · 전도도 | 7net-nano-6.0 + D3 · D(400 K) 7.09 × 10⁻⁷ (x = 0.615) · Ea 0.29 · σ_NE(300 K) 6.95 mS/cm > 측정 2–5 | 우리 argyrodite 전도도 값 (`comparison_vs_ours.md` §A · 값은 여기 안 싣음) | ⛔ **검증 근거로 쓰지 않는다** (1저자 읽기 노트 · Haven 1 · 측정보다 큼 · 이 논문의 목적은 백엔드 일치이지 모델 정확도 아님). 다른 MLIP 문헌값과 나란히 '소환값' 으로만 |
| Cl/S 무질서 경향 | D 가 x = 0.25 → 0.615 로 감소 · 최대 x ≈ 0.25 인 선행 (ref 54) 과 맞고 x ≈ 0.5 인 선행 (refs 55, 56) 과 다름 | §A 'Cl-rich 가 빠르다' 축 | 위치만 — 무질서 비율 경향은 문헌 사이에 갈린다는 한 줄 근거 |

### 7-2. 우리 DEM · MPM 대비 → `our_dem_baseline.md` (분류 결과 = 해당 없음)

- 입자 · 접촉 · 압착 · 기공 · 응력 내용 0. DEM 표 · `INDEX_DEM.md` 행 없음.
- 'GPU 커널 융합 · 표 보간으로 간선 (쌍) 당 메모리를 없앤다' 는 생각은 DEM 접촉 계산과 닮았지만, 원문은 DEM 을 다루지 않는다 → 카드 판정으로 연결하지 않는다 [추정].

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

1. **'정밀도 예산' 은 우리가 바로 빌릴 수 있는 점검 규약이다** — 우리 MLIP 계산이 GPU · 정밀도 · 백엔드를 바꿀 때 '값이 같다' 를 무엇으로 판정할지 정해 둔 것이 없다. 이 논문의 네 층 (fp64 대비 반올림 · 반복 호출 산포 · 떼어 본 근사 오차 · NVE 표류와 관측량을 반복 실행 산포와 견줌) 은 우리 쪽에도 그대로 옮길 수 있는 판정 틀이다. 특히 'MD 궤적이 갈라지는 것 자체는 오류가 아니다 (혼돈 · 같은 백엔드끼리도 e 배 ≈ 110 fs)' 는 문장은 백엔드 비교 결과를 해석할 때 근거가 된다.
2. **우리 계산기 (UMA) 에는 직접 쓸 수 없다** — 지원 계열은 NequIP 계열 다섯뿐. UMA 의 반경 부분이 거리 · 원소쌍만의 함수인지 확인 전에는 '표로 바꿀 수 있다' 고 말하지 않는다 [미확인].
3. **SevenNet 대조 MD 의 비용 근거** — 우리 계획에 SevenNet 계열을 대조군으로 쓰는 자리 (§J-7) 가 있다. 큰 셀 (10⁴–10⁵ 원자) · 긴 궤적이 필요해지면, 이 논문의 Table 2 · Fig. 6 이 'GPU 한 장으로 어디까지' 의 출처다. 단 프리프린트 · 비상업 라이선스 (CC BY-NC-SA) 이므로 쓰기 전 라이선스 조건 확인 필요 [추정].
4. **Li₆PS₅Cl 수치는 '같은 모델 다른 백엔드' 일치의 증거이지 물성의 증거가 아니다** — 원문도 NE σ 가 측정보다 크다고 적는다. 우리 결과 검증에 쓰지 않는다 (1저자 노트와 같은 판정).
5. **물성 4축 · DEM 에는 말 없음**.

---

## 9. 적용 인사이트 (행동)

- **백엔드 · 정밀도 바꿀 때 점검표**: fp64 기준 단일점 힘 rms · max 비 · 같은 배치 반복 호출 산포 · NVE 100 ps 표류 · 반복 실행 산포 안의 관측량 일치 — 이 논문 §2.4 를 출처로 단다.
- **전도도 보고 규약**: NE 로 σ 를 낼 때 'Haven 비 1 가정' 과 MSD 맞춤 창 · log–log 기울기를 함께 적는다 (이 논문 p.18 · p.34 가 좋은 예).
- **도구 후보 목록**: SevenNet 큰 셀 MD 가 필요해지면 JET-MLIPs 를 후보로 둔다 (설치 · 실행은 1저자 결정 · 이 카드에서는 아무것도 받거나 돌리지 않았다).

---

## 10. 주의 / 한계 · 원문 비판 (over-claim 방지)

1. **프리프린트 · 독립 연구자 · 외부 재현 없음** — 숫자는 저자 측정 하나 (H200 한 노드). 원자료 · 입력은 '요청 시' (p.38).
2. **검증 범위가 계열마다 다르다** (p.36): SevenNet 만 예산 전부 (FlashTP 대조로 발산 · kernel only 대조로 표) · MACE-MP-0 medium · OAM M 은 단일점 + NVE 표류 · 나머지 MACE · OAM · Nequix · EquFlash V1 은 단일점만 · EquFlash V2 는 fp64 가 안 들어가 fp32 기존 백엔드와만 · Nequix · EquFlash V1 의 NVE 표류는 대조 없이 JET 만 · MD 발산은 SevenNet 만. 동역학 검증은 전해질 한 셀 · 고체 셋은 단일점만 (Table S4).
3. **에너지 '≤ 6.1 × 10⁻⁷ eV/atom'** 은 SevenNet · NequIP-OAM · Nequix 에만 해당 — MACE · EquFlash 는 원자 에너지 fp32 합산으로 바닥이 높아 '기존의 1.01 배 안' 으로만 말한다 (p.18).
4. **메모리비 '3.7–10.7×' (large · 본문 p.30) 대 '3.7–11×' (Fig. 4b)** — 같은 값의 반올림 차 (EquFlash V1 114.7/10.7 = 10.7 [카드 산술]).
5. **SevenNet 메모리는 하한** — JET 쪽은 e3gnn 이라 nvidia-smi 전체 GPU 값 (CUDA 문맥 · 캐시 포함) 이고 기존 쪽은 PyTorch 할당 값이라 측정법이 다르다 (p.17 · p.30).
6. **SevenNet 속도비에는 인터페이스 차이가 섞임** (e3gnn 대 ML-IAP · LAMMPS 판도 다름) — 양쪽 ML-IAP 면 5.1 · 4.7 · 3.8 · 2.9× (p.24). MACE 는 기존 쪽이 파이썬에서 eager 실행 · JET 쪽은 torch.compile + CUDA graph (p.27) → 종단 속도비 = 커널 × 배포 요인.
7. **작은 셀 속도비 (11–14×) 는 기존 백엔드의 고정 비용 탓** — 커널 효율이 아니다 (p.28). MACE-MP-0 medium 평탄의 원인은 원문도 '풀리지 않음'.
8. **점도 조성 어긋남** — 계산 용매 EC:EMC 3:7 **부피비** (EC 36 wt %) 대 비교 측정값 3.2 mPa·s 는 1 M LiPF₆ EC/EMC 3:7 **질량비** (30 wt %) · 계산은 0.94 M (SI S5 · p.33). 원문은 '비교' 로만 둔다 · 일치 주장으로 읽지 않는다. 벤치마크 셀 (1.83 M · 30:70 질량) 과도 조성이 다르다.
9. **Li₆PS₅Cl NE σ 6.95 > 측정 2–5 mS/cm** (원문 인정 · p.34) · Haven 1 · MSD 약한 아선형 · 7net-nano-6.0 + D3 의 DFT 대비 정확도는 이 논문에서 시험 안 함. 무질서 비율 경향은 선행 문헌끼리 갈림 (ref 54 대 55, 56).
10. **TOC 그림의 '≥ 704,000 원자'** (p.48) 는 본문 §3.5 · Fig. 6 의 상한 표기 (2,883,584 · 1,441,792 · 720,896 …) 와 어느 모델 · 조건인지 바로 맞지 않는다 [미확인].
11. **OAM M 메모리비 두 값** — 전체 실행 8.1× (Table 2 · Fig. 4b) 대 단일 호출 6.8× (p.30) — 측정 단위가 달라 둘 다 맞다 (섞어 인용 금지).
12. 7net-0 의 fp64 kernel only 대 FlashTP 차 (≈ 10⁻⁸ eV/Å 대 · SI S3.1) 원인을 원문이 하나로 짚지 않는다 [미확인 · 세부는 SI p.57–58].
13. **지원 밖**: 원소쌍별 컷오프 · NequIP-OAM XL · 7net-l3i5 층 구성 · Allegro 간선 특징 TP 미평가 · 다중 GPU 미측정 · 보편 속도비 없음 (p.36 · SI S6).

---

## 11. 🗨️ Q&A 로그 (1저자가 물을 법한 것)

- **Q1. 이 논문이 DFT 논문인가?** — 아니다. DFT 계산 0. 이미 학습된 MLIP 를 빨리 돌리는 소프트웨어 논문이다. 카드는 DFT 축 (MLIP · MD 도구) 의 방법 원전으로만 분류했다.
- **Q2. DEM 에 쓸 것이 있나?** — 없다. 입자 · 압착 내용 0.
- **Q3. 왜 빨라지나, 한 줄로?** — 간선마다 돌던 반경 MLP (7net-0 에서 TP 의 약 10 배 연산) 를 미리 만든 표 읽기로 바꾸고, 그 결과를 메모리에 쓰지 않고 한 커널 안에서 끝내기 때문 (p.10–13).
- **Q4. 표로 바꾸면 정확도가 떨어지지 않나?** — 표만 fp64 로 떼어 보면 오차가 fp32 반올림보다 9–188 배 작다. fp32 로 돌리면 결국 반올림이 지배해 기존 백엔드와 구별이 안 된다 (Table 1 비 0.54–1.02). 표 힘은 표 에너지의 정확한 기울기라 NVE 표류도 없다 (p.20–22).
- **Q5. DP Compress 는 fp32 에서 안 된다고 했는데?** — 저자 설명: 판정 기준 차이. DP Compress 는 압축 안 한 fp32 오차를 안 밝혔고, 그 한계는 반올림 증폭이지 표 탓이 아니라는 해석 (p.35). 원문 해석이다 — 재검은 없다.
- **Q6. 우리 UMA 에 쓸 수 있나?** — 지원 목록에 없다. 조건 (반경 가중치가 거리 · 원소쌍만의 함수) 을 UMA 가 채우는지 모른다 [미확인]. 채워도 커널 · 어댑터를 새로 만들어야 한다 (SI S6).
- **Q7. Li₆PS₅Cl 값을 우리 전도도 검증에 쓸 수 있나?** — 쓰지 않는다. 이 값은 '두 백엔드가 같은 D 를 준다' (7.07 대 7.09) 는 증거다. 모델 (7net-nano-6.0 + D3) 자체의 정확도 시험이 아니고, NE σ 는 측정보다 크다고 원문이 적었다.
- **Q8. 점도 3.17 mPa·s 가 측정 3.2 와 맞는다는 게 검증인가?** — 조성이 다르다 (부피비 36 wt % EC · 0.94 M 대 질량비 30 wt % · 1 M). 원문도 '비교' 로만 썼다 (§10-8).
- **Q9. 속도비 하나만 인용하라면?** — '5632 원자 전해질 · H200 · D3 없이 기존 TP 가속 백엔드 대비 1.5–5.9× · 최대 메모리 2.4–24×' (초록 · Table 2). 모델 · 셀 · 통합에 따라 달라 보편값이 없다는 원문 단서 (p.36) 를 함께.
- **Q10. GPU 한 장에 몇 원자까지?** — 단일 호출 기준 7net-nano 2.88 M · 7net-0 1.44 M · 7net-omni 36 만 · MACE-MP-0 medium 72 만 (두 배씩 늘린 시험의 마지막 성공 크기 · 정확한 한계 아님 · p.31). LAMMPS MD 에서는 ghost · 버퍼 때문에 더 작다 (SI S4.7).
- **Q11. SI 가 빠진 게 있나?** — 없다. 같은 PDF 에 SI 37 쪽이 다 있고 본문이 부르는 항목을 전부 찾았다. 원자료 · 입력은 '요청 시' 라 파일이 없다.
- **Q12. 코드를 써 봐도 되나?** — 카드 작업에서는 링크만 확인했고 아무것도 받거나 설치하지 않았다. 라이선스가 비상업 (CC BY-NC-SA) 이라는 점은 1저자 판단 사항.

---

## 12. 인용 가능 문장 (deck/paper 용 — 표지 그대로)

- 초록 (p.1 · `txt_p01_title_abstract.png`): 15 개 · 다섯 계열 · 5632 원자 전해질 · 기존 TP 가속 백엔드 대비 1.5–5.9× · 최대 메모리 2.4–24× (H200 한 장) · fp32 정확도와 동역학 안정성 유지 · GPU 한 장으로 10⁴ 원자 수 ns 수송 [인쇄].
- 표 구성 (p.13 · `txt_p13_table_construction.png`): 표를 fp64 로 계산해 fp32 로 저장 · 층마다 N′ × 4N_W fp32 · 원소쌍 모델은 쌍마다 표 [인쇄].
- 정밀도 예산 (p.13–14 · `txt_p13_precision_budget.png` · `txt_p14_precision_budget.png`): "We judge both modifications against the intrinsic numerical variations of the unmodified existing fp32 backends" · 경험적 수용 척도이지 통계적 동등성 검정이 아님 [인쇄].
- 수송 비용 (p.33 · `txt_p33_transport_cost.png`): 한 액체 3 × 10 ns = e3nn 129 일 · FlashTP 76 일 · JET 3.9 일 [인쇄].
- 점도 · 확산 결과 (p.33 · `txt_p33_viscosity_result.png` · `txt_p33_li_diffusion.png`) · NE 전도도와 측정 대비 (p.34 · `txt_p34_ne_conductivity.png`) — ⛔ 소환값 · 검증 근거 아님.
- 검증 범위 · 한계 (p.36 · `txt_p36_validation_scope.png` · `txt_p36_scope_limits.png`): "No single universal speed-up applies across workloads" [인쇄].
- 결론 (p.37 · `txt_p37_conclusion.png`): 반경 MLP 와 간선당 중간값을 없애는 것이 TP 만 가속하는 것보다 시간 · 메모리를 함께 푼다 [인쇄].
- 자료 공개 (p.38 · `txt_p38_data_availability.png`) · 점도 조성 (p.67 · `txt_p67_viscosity_composition.png`) · NE · Haven (p.18 · `txt_p18_ne_haven.png`) · 에너지 오차 범위 (p.18 · `txt_p18_energy_error_scope.png`) · 수송 설정 (p.17 · `txt_p17_viscosity_setup.png` · `txt_p17_li6ps5cl_setup.png`) · 조성 비교 (p.67) · 점도 조성 SI (p.67).

---

## 13. [미확인] 목록 (본문 37 쪽 + SI 37 쪽 전수에 없음 · 또는 원문 밖)

- Li₆PS₅Cl MD 셀 부피 · n_Li 값 · 온도별 실행 길이 낱개.
- 7net-nano-6.0 + D3 의 Li₆PS₅Cl 에 대한 DFT 대비 오차 (이 논문의 시험 대상 아님).
- TOC '≥ 704,000 원자' 가 가리키는 모델 · 조건 (p.48).
- UMA 가 표 조건을 채우는지 (원문 밖).
- 동료 심사판 존재 여부 (arXiv v1 만 받음).

### 본문이 가리키나 SI 에 없는 것

- 없음. (원자료 · 벤치마크 입력 · 스크립트는 '요청 시' · p.38 — SI 항목이 아님.)

---

## 14. 참고문헌 — 우리가 더 볼 것 (litdb 에 없음 · `ls` · grep 확인)

- DP Compress (본문 ref 30) — 불변 Deep Potential 표 압축 · fp32 한계 주장의 원전.
- DPA4C (ref 31) — 구조와 커널을 함께 설계한 등변 표 방식.
- FlashTP (ref 26) · cuEquivariance (ref 28) · OpenEquivariance (ref 29) — TP 가속기 원전.
- Li₆PS₅Cl Cl/S 무질서 MD: ref 54 (최대 x ≈ 0.25) · refs 55, 56 (최대 x ≈ 0.5) · 중성자 회절 무질서 ref 50 · 측정 전도도 refs 50, 54, 57, 58.
- He et al. (ref 51) — MSD 확산 계수 통계 오차 방식.
- (litdb 에 있음) SevenNet 원전 = SI ref [18] → `park2024_sevennet_parallel_gnn_md`.

---

## 15. 용어집 (이 카드를 자립시키기 위해 · 뜻은 원문 쓰임 그대로)

- **반경 MLP (radial MLP)**: 원자쌍 거리 r 를 TP 경로 · 채널마다 쓸 가중치 W(r) 로 바꾸는 작은 신경망 (식 3a).
- **TP (tensor product · 텐서곱)**: 이웃 특징과 결합 방향의 구면조화를 엮어 등변 메시지를 만드는 연산 (식 4). CG 계수가 대부분 0 이라 연산이 적다.
- **간선 (edge)**: 컷오프 안 원자쌍 하나 (방향 있음).
- **커널 융합 (kernel fusion)**: 여러 GPU 연산을 한 커널에 넣어 중간 결과를 전역 메모리에 쓰지 않는 것.
- **3차 Hermite 표**: 격자 노드마다 값과 도함수를 저장해 구간을 3차 다항식으로 보간 (W 오차 O(h⁴) · W′ 오차 O(h³)).
- **kernel only / kernel + table**: 반경 MLP 를 커널 안에서 계산 / 표에서 읽기.
- **기존 TP 가속 백엔드**: 각 계열 개발자가 내놓은 cuEquivariance · OpenEquivariance · GGNN 래퍼.
- **정밀도 예산 (precision budget)**: 가속판의 편차를 기존 fp32 백엔드 자신의 수치 흔들림에 견주는 판정 틀 (§2.4).
- **ML-IAP · e3gnn**: LAMMPS 의 MLIP 인터페이스 · SevenNet 전용 pair style.
- **CUDA graph**: 기록한 GPU 연산 순서를 한 번에 재생해 런치 비용을 줄이는 기능.
- **Haven 비**: 추적자 확산과 전하 확산의 비 · 1 이면 Li 운동 사이 상관을 무시.
- **Green–Kubo (GK)**: 평형 MD 의 응력 자기상관 적분으로 점도를 구하는 식.

---

## 🔗 관련 카드

- [`park2024_sevennet_parallel_gnn_md`](park2024_sevennet_parallel_gnn_md.md) — SevenNet 원전 · GNN-IP 공간분할 병렬화 (이 논문은 단일 GPU 쪽을, 그 논문은 다중 GPU 쪽을 다룸).
- [`lynch2026_greenkubo_mlip_conductivity_thesis`](lynch2026_greenkubo_mlip_conductivity_thesis.md) — MLIP + Green–Kubo 전도도 (NE 와 상관 전도도의 차이를 볼 자리).
- [`chang2026_performance_based_mlip_selection_sse`](chang2026_performance_based_mlip_selection_sse.md) — 고체 전해질용 MLIP 고르기 (정확도 쪽 · 이 논문은 속도 쪽).
- [`jang2025_thioarsenate_argyrodite_mlip_mechanism`](jang2025_thioarsenate_argyrodite_mlip_mechanism.md) — argyrodite MLIP MD 기전.
- [`ou2026_microstructural_multiscale_fast_ion_transport`](ou2026_microstructural_multiscale_fast_ion_transport.md) — 큰 셀 (입계) MLIP 수송 — 이 논문이 말하는 '메모리가 셀 크기를 막는' 자리의 예.
- [`alghamdi2026_finetuning_strategies_li_diffusion_mace`](alghamdi2026_finetuning_strategies_li_diffusion_mace.md) — MACE 로 Li 확산 (이 논문 MACE 계열과 같은 모델군).

---

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 쪽 번호: 본문 PDF 쪽 = 인쇄 쪽 (바닥 번호 확인) · SI 인쇄 쪽 = PDF − 48 (SI p.1 = PDF p.49 확인 · SI 절 쪽: S1 p.49–51 · S2 p.52–56 · S3 p.57–60 · S4 p.61–66 · S5 p.67 · S6 p.67–68).
- Table 2 는 가로 쪽이라 글 층이 뒤섞임 → `tab_2.png` 원해상도에서 15 행 전부 다시 읽음. Fig. 4 숫자 표지와 Table 2 비가 맞음을 셈 (메모리비 [카드 산술]).
- Fig. 4 묶음 구성 확인: 7net-0 = small · NequIP-OAM L = medium · large = MACE-MP-0 large · 7net-omni · EquFlash V1 · V2.
- Fig. S9 응용 셀 배율 19.5 · 29.9 = FlashTP 대비임을 막대 숫자로 셈.
- Table 4 Ea 두 끝점 재계산 · 수송 비용 3.9 일 · 129 일 재계산 · 점도 계 EC wt % (36) · 벤치마크 셀 (30) 재계산.
- [판독] 값은 Fig. 3 · 5 · S3 · S5 · S8 을 다시 열어 확인 (Fig. S5a: kernel + table 이 ±2.7 띠를 몇 번 살짝 벗어남을 반영해 문장 고침).
- 근거 문단 17 장 · 식 3 장 · 알고리즘 2 장을 한 장씩 열어 첫 · 끝 글자 잘림 없음 확인 (x02 · x03 은 문장 중간에서 시작 · 끝나 다시 자름 · x03 은 p.13 · p.14 두 장으로 나눔).
- 1저자 읽기 노트 (2026-12-15) 의 '§3.6 Li₆PS₅Cl MD 전도도' · 'NE 값으로 우리 결과 검증 금지' 를 원문 p.33–34 와 대조 — 원문 값 · 원문 자인 (측정보다 큼) 과 맞음.
- SI 완전성: 본문이 부르는 SI 항목 전수 대조 · 누락 없음.
