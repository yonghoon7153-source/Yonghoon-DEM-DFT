<!-- digest 2026-12-21 · 듀엣 세션 (litdb-curator 절차 · 대피 가지 claude/evac-2026-12-16) · status N-203 · 정독 출력 batch_258
     본 카드 (깊이 · 절 꼴) = taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode.md (같은 NMC811 + Li₆PS₅Cl 복합 양극 · 연속체 유한요소 · 계면 손상 · 2D) · 꼴 보조 = liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination.md (듀엣 §0-1 DFT/DEM 분류 · §0-2 의도 대조).
     원문 = 출판본 Adv. Eng. Softw. 224 (2027) 104279 · 10 쪽 · CC BY-NC-ND · 보충 자료 없음 (원문이 SI 를 말하지 않는다 · *"Data will be made available on request"* p.10).
     쪽 표기 = PDF 쪽 = 인쇄 쪽 번호 (p.1–10 · 참고문헌 p.10) — 하나 어긋남 없음 (쪽 아래 인쇄 번호 1–10 을 직접 확인).  크롭 파일 이름의 pN 과 figures.json 의 page 도 같은 번호.
     크롭 62 장 = 도구 12 (그림 9 · 표 3) 가운데 표 3 장 (도구가 쪽 전체를 잘랐다) · fig_5 (제목 · x 축 이름 · 캡션 잘림) 다시 자름 + 식 30 장 (400 dpi · 식 번호별 · 이웃 문단 세 곳은 임시 사본에서 글자를 지우고 다시 자름) + 근거 문장 20 장 (300 dpi · 첫 줄에 앞 문단 꼬리가 섞인 8 장은 다시 자름) — 62 장 전부 열어 봤다.
     판독: Fig. 1 · 2 · 4 · 5 · 7 · 8 = 벡터 · Fig. 3 · 6 · 9 = 박힌 래스터.  Fig. 4 · 7 · 8 은 PDF 벡터 경로의 꼭짓점 · 표지 중심을 인쇄 눈금 두 개로 보정해 읽었고 (재현 = litdb/figures/<slug>/digitized.csv 2572 행 · Fig. 4 · 7 · 8 · 9 · 3), Fig. 3 · 9 는 박힌 래스터의 화소를 셌다.  [판독] 값은 두 번 봤다 (벡터 눈금 간격 일정 확인 · Fig. 9 면적은 문턱 셋 230 / 245 / 250 으로 0.499 / 0.495 / 0.486).
     값 표지: [인쇄] = 본문 · 표 · 그림 안 글자 · [판독] = 그림에서 읽은 값 (방법 병기) · [카드 산술] = 이 카드가 계산한 값 (식 병기) · [카드 해석] = 원문에 말이 없어 카드가 읽은 뜻 · [다른 카드] = 정본 다른 카드의 값 (slug 병기) · [우리] = 우리 쪽 값 (출처 병기) · [미확인] = 본문 10 쪽 전수에 없음.
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). -->
# 2D 확률 연속체 (Gamma 무작위장 · KL 전개) + 결합 영역 (CZM) 계면 박리로 NMC811 | Li₆PS₅Cl 복합 양극의 사이클 용량 감소를 맞춘 MOOSE/EEL 유한요소 모델 — 18 × 18 µm² · 양쪽 고정 경계 · 실험 두 셀 (Li₀.₅In 반쪽 셀) 에 계면 매개변수 두 개를 맞춤 — Hu · Huang · Meng · Barua (Adv. Eng. Softw. 2027) · 원제 *A physics-based model explaining stress-induced degradation in composite cathode for all-solid-state batteries*

> slug `hu2027_stochastic_gamma_random_field_czm_interface_decohesion_nmc811_lpscl_cathode_stress_degradation` · DOI `10.1016/j.advengsoft.2026.104279` · type `FEM (2D continuum electro-chemo-thermo-mechanical · MOOSE/EEL · P1 quad · backward Euler) + CZM (bilinear traction–separation · mixed-mode · interior-penalty DG interface) + stochastic Gamma random fields (Gaussian translation · KL) · exp half-cell cycling (calibration) — DEM · DFT 없음` · PDF `litdb/inbox/I2_hu2027_main.pdf` (사용자 업로드 이름 "2. A physics-based model explaining stress-induced degradation in composite cathode for all-solid-state batteries.pdf" · md5 d1fd011b…) · SI 없음 · digested `2026-12-21` · status 🟡 (메인 세션 대조 전) · N-203

> elements: Li, Ni, Co, Mn, O, P, S, Cl, In, C
> methods: FEM · CZM (traction–separation · Benzeggagh–Kenane · power-law mixed mode) · stochastic random fields (Gamma marginal · Gaussian copula · Karhunen–Loève · Fredholm eigenproblem · SLEPc) · Butler–Volmer · large-deformation hyperelastic swelling (PK-1) · exp — galvanostatic half-cell cycling (dQ/dV · capacity vs cycle)

> **저자**: Tianchen Hu ᵇ (1저자) · Chen-Jui Huang ᵃ'ᵇ · Shirley Meng ᵃ'ᵇ · **Bipul Barua\*** ᵇ (교신 · barua@anl.gov) — ᵃ University of Chicago · ᵇ Argonne National Laboratory · *Adv. Eng. Softw.* **224** (2027) **104279** · 특집 'Multiphysics Modeling' · 접수 2026-01-31 · 수정 2026-07-16 · 승인 2026-07-29 · 온라인 2026-10-22 · CC BY-NC-ND 4.0 [인쇄 p.1]
> **이웃 카드 (링크만)**: 이 논문이 인용한 카드 = [`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode`](taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode.md) (ref [5] · 본 카드) · [`bucci2017_chemomech_failure_assb_cycling_czm`](bucci2017_chemomech_failure_assb_cycling_czm.md) (ref [7] · CZM 사이클 균열) · [`hong2025_assb_extreme_cold`](hong2025_assb_extreme_cold.md) (ref [3] · 서론 배경만) · 같은 질문의 이웃 = [`liu2024_grain_level_chemomechanics_composite_cathode_degradation`](liu2024_grain_level_chemomechanics_composite_cathode_degradation.md) (같은 ref Singh 2024 를 인용) · [`benhadjali2026_fully_coupled_chemomech_stress_3d_assb_cathode`](benhadjali2026_fully_coupled_chemomech_stress_3d_assb_cathode.md) · [`benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode`](benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode.md) · [`lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model`](lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model.md) · 실험 쪽 (스택압 · 부피 변화) = [`liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination`](liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination.md) (B1) · [`moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure`](moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure.md) (B2) · [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md)
> **이 카드에서 실제로 본 그림**: 크롭 62 장 전부 (그림 9 · 표 3 · 식 30 · 문장 20) + 쪽 그림 p.2 식 (4) · p.3 오른단 · p.4 식 (16)(17) 확대 렌더.  그림에서만 읽은 값은 전부 **[판독]** 이다.

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

**한 문장**: NMC811 입자 (반지름 평균 3 µm) 를 LPSCl + VGCF '매트릭스' 안에 둔 **18 × 18 µm² 2D 반쪽 셀** 을 MOOSE 기반 EEL 로 풀되, (i) 매트릭스의 영률 · 이온 전도도 · 확산도를 **SE 입자 원 쌓기 (반지름 0.5 / 1 / 1.5 µm) 에서 통계만 뽑은 Gamma 무작위장** 으로 바꾸고 (ii) NMC–매트릭스 계면에 **결합 영역 (bilinear traction–separation) 박리 D** 를 두어 D 가 Butler–Volmer 의 전위 도약 [[Φ]] 를 (1 − D) 로 깎게 했더니, **계면 매개변수 두 개 (T_n⁰ = 2200 MPa · n = 6) 를 실험 두 셀에 맞춘 뒤** 20 사이클 방전 용량 178 → 37 mAh g⁻¹ [판독] 과 dQ/dV 곡선 변화가 실험 평균을 따라간다 — 저자 결론은 "SE 성질의 불균일이 계면 박리를 키워 급격한 열화를 낸다" [인쇄 p.1 · p.10].

**DFT 는 없다 · DEM 도 없다.**  우리에게 쓸모는 ① **확률장 만드는 법 (식 18–28)** — 입자 쌓기의 경험 공분산 (식 28) → KL 전개 → Gamma 주변분포 · 가우스 copula · 1 % 잘라내기 규칙 (식 26) — 과 그 함정 (경험 공분산은 반지름 근처에서 0 을 지나 음의 골이 있는데 쓴 핵은 squared-exponential · 상관 길이 2r̄ [판독 · 카드 산술 · §3-4]) ② **혼합 모드 결합 영역 법칙 한 벌 (식 5–17)** — 차원이 다 맞고 (§4-2) 정적 응집 갱신 (식 17) 까지 있어 우리 후보 A′-0 (AM 자리 분리 · 미끄럼 규칙) 의 '분리 쪽' 꼴 참고 ③ **손상을 전기화학에 거는 방식의 반례** — 전위 도약을 깎으면 η = (1 − D)[[Φ]] − U 가 D 가 조금만 커져도 음으로 뒤집혀 **반응이 막히지 않고 거꾸로 흐를 수 있다** [카드 산술 · §5 ④] (taghikhani2025 는 i₀ 를 (1 − ξ)² 로 껐다) ④ **"맞춘 데이터로 검증" 의 실례** — 같은 실험 곡선으로 맞추고 맞았다고 했다 [인쇄 p.5].

**옮기지 않는 것**: 수치 전부 (2D · 단일 실현 · 맞춘 값 · 단위 불명 매개변수).  ⇒ **절대값 전이: 안 된다.**  계면 강도 2200 MPa · 계면 강성 '1 × 10⁷ MPa' 는 단위부터 어긋나 (§5 ②) 우리 접촉 원장 · MPM σ_y 0.30 GPa [우리 · CLAUDE.md] 옆에 놓지 않는다.

### 0-1. ★ DFT / DEM 분류 (사용자 요청 *"dft, dem 잘 분류해서 써줭"*)

| 분류 | 이 논문에 있는 것 | 우리 쪽 자리 | 판정 |
|---|---|---|---|
| **DFT · AIMD · MLIP** | **없음** — 계산 0 · 원자 단위 물성도 쓰지 않음 (NMC · LPSCl 값은 출처 없이 둥근 수 · §3-2) · 서론 ref [9] 는 β-Si₃N₄ 표면 DFT 논문인데 '입자 · 미세구조 해상 균열 계산' 으로 인용됨 (§5 ⑲) | — | `comparison_vs_ours.md` 에 행 없음 |
| **연속체 FEM (주)** | 2D 열-전기-화학-역학 결합 · 대변형 초탄성 + 화학 팽창 (식 1–4) · P1 사각 요소 · 후진 오일러 · 계면 = 끊은 요소쌍 + interior-penalty DG · MOOSE 자동 미분 야코비안 [인쇄 p.5] | DEM 축 (복합 양극 사이클 역학) · INDEX_DEM '화학-기계 열화 · 계면' | ✅ DEM 트랙 카드 (값은 소환값) |
| **CZM 계면 박리 (주)** | NMC–매트릭스 계면만 · bilinear · 혼합 모드 강도 포락선 (10) · 파괴 에너지 power-law / BK (12) · 비가역 D (Ḋ ≥ 0) · 점성 정규화 v · 압축 쪽은 손상 안 받음 (7) [인쇄 p.2–4] | 후보 A′-0 (분리 규칙) 의 참고 꼴 · 조건 R2 (분리) | ⚠ 재접촉 · 마찰 · 미끄럼 저항은 없다 |
| **확률장 (주)** | SE 입자 원 쌓기 (기하 알고리즘 · DEM 아님) → 입자별 E → 경험 공분산 (28) → KL (24–26) → Gamma 주변 · copula (19–23) · E · 이온 전도도 · 확산도 세 장은 서로 독립 (ρ_ij = δ_ij) [인쇄 p.4–7] | 흐름 밖: SE 물성 불균일을 연속체에 넣는 법 | ⚠ 공극은 사라진다 (§5 ⑦) |
| **DEM 과 닿는 것 (부)** | 입자 반지름 (SE 0.5 / 1 / 1.5 · NMC 3 µm · δ 0.1) · 원 쌓기 채움 ≈0.87–0.91 [판독 Fig. 3] · NMC 부피 팽창 (J^s 식 · 값 없음) · 실험 '일정 스택압' (값 없음) | `comparison_vs_ours_DEM.md` §C 블록 + §J 한 줄 | ⚠ **DEM 입력으로 쓰지 않는다** (§7) |
| **실험 (부)** | Li₀.₅In \| LPSCl 펠릿 \| NMC811 : LPSCl : VGCF = 80 : 17 : 3 wt% · 상온 · 일정 압력 · 2–3.65 V vs Li₀.₅In · 두 셀 (Fig. 7 · 8) [인쇄 p.5 · 9] | 문헌 소환값 | ⚠ 압력 · 전류 · 적재량 [미확인] |
| **DEM · MPM 입자 계산** | 없다 · DEM 한계 문장 없음 (정독 k = 말 없음) · '입자' 는 원 쌓기 기하뿐 | — | — |

### 0-2. ★ 고른 의도 대조

고른 의도 = 사용자 12-18 업로드 (파일 이름 "2." · 묶음 I2) + 프로토콜의 DFT / DEM 나눠 쓰기 + *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘"* + 코디네이터 지시 (DEM 축 — 입자 접촉 · 스택압 · 균열 — 과의 관계 · Moradi B2 / Liu–Bruce B1 과의 관계) (S8 후보 표 행 없음 · 사용자가 직접 올린 편).

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| 복합 양극의 응력 유도 열화를 설명하는 물리 모델 | **채움 (계면 박리 한 경로만)** | 식 (1)–(17) · p.2–4 · 열화 원인은 계면 D 하나 (*"a single, physically explicit source"* p.7) · SEI · 화학 반응 · NMC 내부 균열 · 상전이 없음 (p.9) |
| DFT 를 가려 적는다 | **없음** | 계산 0 |
| DEM 을 가려 적는다 — 입자 접촉 | **일부 (아님에 가깝다)** | NMC–SE '접촉' 은 처음부터 붙은 결합 영역 (*"rigid at its intact state"* p.7) · 떨어진 뒤 다시 닿는 규칙 · 마찰 없음 · SE–SE 입자 경계 없음 (연속 장) |
| DEM — 스택압 | **없음** | 모델 경계 = *"fully fixed at all external boundaries"* (p.7) · 압력 변수 0 · 실험 압력 값도 없음 (*"controlled stack pressure"* · *"constant pressure"* p.5) |
| DEM — 균열 | **일부** | 계면 박리만 (*"does not resolve bulk cracks"* p.4) · SE · NMC 몸체 균열 없음 |
| Liu–Bruce B1 · Moradi B2 와의 관계 | **비교 가능한 축 없음 (§7-3)** | 두 실험 카드는 스택압 (0.1–50 MPa · 0.2–5 MPa) 과 부피 변화 부호 · 크기를 바꿔 본 것 · 이 논문은 압력 · 부피 변화 크기를 바꾸지 않았다 |
| SI 누락 확인 | **SI 없음 (원문이 말하지 않음)** — 대신 **모델 매개변수가 빠졌다** | G_I,c · G_II,c · S · 어느 기준 (power-law / BK) · K 의 단위 · α^s · NMC 최대 Li 농도 · 점성 v · 정규화 ε · α^c · 전류 · 격자 · 시간 간격 · 실현 수 · 어느 r̄ 경우인지 [미확인] → 원 모델 논문 ref [15] (Hu 2023 J. Electrochem. Soc. 170, 123501) · 기술 보고서 ref [22] (ANL-22/67) 에 있을 수 있음 — **1저자에게 요청할 것** (§12) |

⇒ **의도 대조 결과: 일부** — 계면 박리 모델 · 확률장 방법은 채움, 접촉 · 스택압은 없음, 균열은 계면뿐, B1 · B2 와 같은 축의 숫자 없음.

---

## 1. 한 줄 요약

SE 입자 원 쌓기의 공분산으로 만든 2D Gamma 무작위장 (E · 이온 전도도 · 확산도) 위에 NMC811 원 다섯 개 (겹친 셋 + 겹친 둘 + 홀로 하나 [판독 Fig. 9]) 를 놓고 계면 결합 영역 박리를 전위 도약에 걸어, 양쪽 고정 경계에서 20 사이클 충방전을 돌려 실험 두 셀의 용량 감소 (≈ 22–23 % 남음 · 20 회 [판독]) 를 맞췄다 — 맞춘 데이터와 검증 데이터가 같다.

## 2. 메타

| 칸 | 값 |
|---|---|
| 서지 | Hu T, Huang C-J, Meng S, Barua B. A physics-based model explaining stress-induced degradation in composite cathode for all-solid-state batteries. *Adv. Eng. Softw.* **224** (2027) 104279 · DOI 10.1016/j.advengsoft.2026.104279 [인쇄 p.1] |
| 업로드 메모와 대조 | 코디네이터 메모 (저자 넷 · 학술지 · 권 · 논문 번호 · DOI · 10 쪽 · SI 없음) 와 **같다** |
| 종류 | 계산 (2D FEM + CZM + 확률장) + 실험 대조 (반쪽 셀 두 개) |
| 코드 | EEL (Argonne · MOOSE 위 · C++ · LGPL-3.0 · 원문이 코드 · 문서 주소를 적었으나 열지 않았다) · libMesh · PETSc · SLEPc (Krylov–Schur) [인쇄 p.5] |
| 차원 | **2D** (평면 변형 / 평면 응력 [미확인]) · 계산 영역 Ω = [0, 0.018 mm]² = 18 × 18 µm² [인쇄 p.5] |
| 재료 | NMC811 (입자) · LPSCl + VGCF (매트릭스 · 20 wt%) · Li₀.₅In 음극 (실험만) |
| 자료 공개 | *"Data will be made available on request."* [인쇄 p.10] |
| 우주 관점 | `space_reading_list.json` 에 없음 · 우주 · 극한 열환경 주장 없음 (ref [3] 저온 ASSB 는 서론 배경) → `## 우주 임무 관점` 절 해당 없음 |
| Jeff Sakamoto | 저자에 없음 |

## 3. 핵심 수치 (★ 전부 쪽 · 표지 병기)

### 3-1. ★ 계산 영역 · 미세구조 (p.5–7 · Fig. 2 · 3 · 9 · Table 3 · `txt_p5_domain_18um_2d_random_close_packing.png` · `txt_p7_nmc_placement_nonoverlapping_lumped.png`)

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 계산 영역 | 2D · 18 × 18 µm² RVE (Table 3 *"two-dimensional RVE"*) | [인쇄 p.5 · p.9 Table 3] |
| SE 입자 반지름 (확률장 통계용) | Gamma · 평균 0.5 · 1 · 1.5 µm · 변동계수 δ 0.1 (세 경우) · *"Monodisperse random close packings … hierarchical packing algorithm described in [26]"* | [인쇄 p.6] · ⚠ δ 0.1 은 단분산이 아니다 · ref [26] = 자료 시각화용 원 쌓기 (CHI '06) (§5 ⑥) |
| SE 입자 원 쌓기 채움 (2D) | f¹ 0.872 · f² 0.883 · f³ 0.911 (어두운 화소 · 윤곽선 포함) · 빈틈 0.117 · 0.103 · 0.068 | [판독 · 래스터 487 × 487 · 그린 틀 안] · f³ 0.911 은 2D 육방 최밀 π/(2√3) = 0.907 [카드 산술] 보다 크다 → 겹침 또는 윤곽선 두께 몫 |
| NMC811 입자 | 반지름 Gamma(3 µm, δ 0.1) · *"non-overlapping … randomly placed"* · 균질 탄성-팽창체 · 1 차 결정 (~100 nm) 비해상 | [인쇄 p.7] |
| NMC 입자 실제 (Fig. 9) | 원 **다섯 개가 세 덩어리** (왼쪽 셋 겹침 · 오른쪽 아래 둘 겹침 · 오른쪽 위 하나) · 홀로 선 입자 등가 반지름 ≈ 2.87 µm · 덩어리 면적 84.0 · 50.8 · 25.9 µm² · **NMC 면적 분율 ≈ 0.495** (문턱 230 / 245 / 250 → 0.499 / 0.495 / 0.486) | [판독 · 래스터 1481 × 541 · 18 µm = 494 화소 가정] · ⚠ '겹치지 않음' 과 어긋남 (§5 ⑤) |
| 실험 조성 ↔ 모델 | 실험 NMC 80 · LPSCl 17 · VGCF 3 wt% → 모델 NMC 80 wt% + 매트릭스 20 wt% (*"effective properties … already incorporate the electronic-conduction contribution of VGCF"*) | [인쇄 p.5] · 모델 면적 분율 · 부피 분율은 [미확인] (밀도 미기재) |
| KL 격자 | 50 × 50 P1 요소 · h^e = 0.36 µm · 51 × 51 = **N_dof 2601** | [인쇄 p.7] |
| 입자 지름 / 격자 | 1 / 0.36 = 2.8 · 2 / 0.36 = 5.6 · 3 / 0.36 = 8.3 격자 칸 | [카드 산술] |
| 남긴 KL 모드 (ε₀ = 1 %) | q₁ ≈ 420 · q₂ ≈ 115 · q₃ ≈ 56 (N_dof 의 16.1 · 4.4 · 2.2 % [카드 산술]) · 핵 모양에 따라 𝒪(10 %) 달라짐 | [인쇄 p.7–8 · Fig. 5] |
| 전기화학 계산 격자 · 요소 수 · 시간 간격 | **없음** — Fig. 9 의 원 경계가 다각형으로 보인다 (거친 격자 짐작) | [미확인] · [판독 · 정성] |
| 어느 SE 반지름 경우로 사이클을 돌렸나 | **없음** | [미확인] |
| 실현 수 (사이클 계산) | 한 실현으로 보인다 (Fig. 7–9 각 한 벌 · 앙상블 · 평균 · 띠 없음) | [카드 해석] |

### 3-2. ★ 재료 값 (p.7 · `txt_p7_parameters_interface_2200MPa_n6_ocp.png` · Table 1 = 기호 · 단위만 · `tab_1.png`)

| 상 | 값 [인쇄 p.7] | 이 카드 환산 [카드 산술] | 비고 |
|---|---|---|---|
| NMC811 | 'electrical conductivity' σ^e 0.1 S cm⁻¹ · 'ionic diffusivity' D 5 × 10⁻⁵ mm² s⁻¹ · E 1 × 10⁵ MPa · ν 0.3 · Ω 10 cm³ mol⁻¹ (Li 1 mol 당) | D = 5 × 10⁻⁷ cm² s⁻¹ · E = 100 GPa | 출처 인용 없음 |
| LPSCl 매트릭스 (평균) | σ^e **1 × 10⁻⁹ S cm⁻¹** ('electrical') · D 1 × 10⁻⁴ mm² s⁻¹ · E 1 × 10⁴ MPa · ν 0.25 · Ω 4 cm³ mol⁻¹ | D = 1 × 10⁻⁶ cm² s⁻¹ · E = 10 GPa | ⚠ Table 1 은 σ^e 를 *"Ionic conductivity"* 로 적는다 (§5 ③) · 무작위장 E 평균 1 × 10⁴ MPa · δ_E 0.1 (p.6) |
| 계면 | *"rigid at its intact state"* · normal stiffness **E = 1 × 10⁷ MPa** · shear stiffness **G = 5 × 10⁶ MPa** · *"reference traction T_n⁰ = 2200 MPa and the degradation power-law exponent n = 6 are calibrated to match experimental data"* | 식 (9) 의 K 는 하나뿐이고 단위가 응력/길이 · 'MPa' 이면 차원이 안 맞다 (§5 ②) · 만일 MPa mm⁻¹ 이면 [[u]]_n,c = N/K = 2200 / 10⁷ mm = **0.22 µm** · MPa µm⁻¹ 이면 0.22 nm | 맞춘 값 = 둘 (T_n⁰ · n) |
| 반응 | i₀ = 1 × 10⁻⁴ mA mm⁻² · OCP U(α) = 식 (30) · α = *"average Hermite interpolation of the lithium saturation in the neighboring cathode and electrolyte"* | i₀ = 0.01 mA cm⁻² = 0.1 A m⁻² | α^c (전하 이동 계수) · 온도 값 [미확인] |
| U(α) 값 | — | α 0.1 · 0.2 · 0.3 · 0.5 · 0.7 · 0.9 · 0.95 · 1.0 → 4.95 · 4.45 · 4.05 · 3.54 · 3.28 · 3.15 · 3.13 · 1.94 V | 기준 전극 (vs Li 인지 Li₀.₅In 인지) [미확인] (§5 ⑬) |
| 빠진 값 | G_I,c · G_II,c · S · 기준 (power-law / BK) · K · α^s · NMC 최대 농도 · c⋄ · μ⋄ · f± · t± · 점성 v · ε · ρ · c_p · κ · α^t · 전류 (C 율) | — | [미확인] — 원 논문 ref [15] · [22] 에 있을 수 있음 |

**함축 이온 전도도 [카드 산술]**: Nernst–Einstein σ = n e² D / (k_B T) · n_Li = 6 × (1.64 / 268.37) × N_A = 2.21 × 10²² cm⁻³ (랩 표준 LPSCl 진밀도 1.64 g cm⁻³ [우리] · Li₆PS₅Cl 268.37 g mol⁻¹ · 모든 Li 가 움직인다 · Haven 비 1 · 298 K) → D 1 × 10⁻⁶ cm² s⁻¹ ⇒ **σ ≈ 0.14 S cm⁻¹**.  거꾸로 σ 1.5 mS cm⁻¹ [우리 · 보고 기준 σ₀ · taghikhani2025 카드 §7-1 인용] 이면 D ≈ 1.1 × 10⁻⁸ cm² s⁻¹ — 원문 D 는 ≈ 90 배 크다.  이 논문 스스로는 LPSCl 이온 전도도 평균값을 **적지 않았다** (세 무작위장 가운데 하나인데).

### 3-3. ★ 확률장 (p.4–8 · Fig. 3–6 · Table 2)

| 항목 | 값 | 표지 |
|---|---|---|
| 장 | P(x) = (E, 이온 전도도, 확산도) · Gamma 주변 · 평균 p̲_i · 변동계수 δ_i | [인쇄 p.4 · 식 18–21] |
| 결합 | 가우스 copula (22) · Cholesky (23) — 그러나 이 예제는 **세 장이 서로 독립** (ρ_ij = δ_ij) | [인쇄 p.7] |
| 가우스 장 | 정상 · 공분산 R_Ξ(τ) · 잘린 KL (24) · Fredholm (25) Galerkin · 잘라내기 1 % (26) | [인쇄 p.5] |
| 경험 공분산 (Fig. 4 · 식 28) | 첫 0 지점 h ≈ **0.51 · 1.02 · 1.65 µm** (f¹ · f² · f³) · 첫 골 −0.114 @ 0.63 · −0.061 @ 1.27 · −0.042 @ 2.15 µm · 다음 마루 0.131 @ 1.14 · 0.080 @ 2.28 · 0.089 @ 3.55 µm | [판독 · 벡터 꼭짓점 98–100 개 · 눈금 보정 · x 축은 mm 숫자 · 이름표 없음] |
| 쓴 핵 | *"squared-exponential fit to the empirical covariance functions"* (p.7) ↔ Fig. 5 캡션 *"Correlation lengths of the squared-exponential kernel are set equal to the mean particle diameter 2r̄"* | [인쇄] · '맞춤' 인지 '정함' 인지 두 말 |
| 핵의 어긋남 | SE 핵은 늘 양수라 음의 골 (hole effect) 을 못 그린다 · ℓ = 2r̄ 이면 h = r̄ 에서 exp(−h²/ℓ²) = 0.78 (또는 exp(−h²/2ℓ²) = 0.88) ↔ 경험값 ≈ 0 | [카드 산술 · 핵 식은 원문에 없어 두 꼴 다 적음] |
| 장 실현 (Fig. 6) | E 색 막대 ≈ 8000–13000 (단위 표기 없음 · MPa 로 읽힘) · f¹ → f³ 로 얼룩이 커짐 | [판독 · 정성] |
| 굴곡도 (Table 2 · 식 29) | 평균 반지름 0.5 · 1 · 1.5 µm → τ (× 10⁻³) **0.254 ± 0.0159 · 0.461 ± 0.0328 · 0.494 ± 0.0159** · 최대 국소 τ (× 10⁻³) **3.73 ± 0.764 · 6.79 ± 2.15 · 6.96 ± 1.78** | [인쇄 p.7 · Table 2] · 평균 / 최대 = 0.068 · 0.068 · 0.071 [카드 산술] |
| 굴곡도 계산 조건 | 어떤 흐름 (전류 · 질량) · 경계 조건 · 실현 수 · '±' 의 뜻 | [미확인] |

### 3-4. ★ 수치 구현 (p.4–5 · `txt_p5_eel_moose_p1_backward_euler_dg_interface.png`)

- 공간 = P1 Lagrange · 사각 (2D) / 육면 (3D) 정합 격자 · 시간 = 후진 오일러 · 계면 = 미리 정한 sideset 의 요소쌍을 끊고 interior-penalty DG 로 다시 잇는다 · 결합 법칙 = MOOSE `InterfaceMaterial` · 야코비안 = 전진 모드 자동 미분 [인쇄 p.5].
- 손상 갱신: (16) 의 암시적 계는 손상이 문턱을 넘으면 불안정 → (17) 은 **바로 전 수렴 변위 ū** 로 손상을 먼저 풀고 (점성 v 로 정규화 · Ḋ ≥ 0) 그다음 견인력을 고치는 고정점 반복 [인쇄 p.4].  [카드 해석] 시간 간격에 따라 손상이 한 걸음 늦게 따라온다 — 시간 간격 · v 값이 없어 그 오차를 볼 수 없다.
- g(D) 정규화 = D = 1 에서 작은 ε (값 없음) [인쇄 p.3].
- 확률장 = 독립 유틸리티: libMesh 조립 → SLEPc Krylov–Schur → Gamma copula 샘플 → Exodus 로 써서 결합 계산이 읽음 [인쇄 p.5].
- 계산 비용 (시간 · 코어 · 메모리) · 검증 (해석해 대조) — 본문 없음 · 검증은 ANL-22/67 [22] 에 있다고만 [인쇄 p.5].

### 3-5. ★ 경계 · 하중 · 사이클 규약 (p.7 · `txt_p7_bc_fully_fixed_charging_protocol.png`)

| 항목 | 값 | 표지 |
|---|---|---|
| 역학 경계 | **RVE 바깥 경계 전부 고정** (압력 · 미끄럼 · 자유면 없음) | [인쇄 p.7] |
| 전기 | 한쪽 면에 정전류 (값 · 어느 면 없음) | [인쇄 · 값 미확인] |
| 충전 끝 / 방전 끝 | ΔΦ > 3.65 V 에서 충전 끝 → 바로 방전 → < 2 V 에서 끝 · 충방전이 안 될 때까지 되풀이 · 마지막 급락 = 방전 중 전위 상승 또는 충전 중 전위 하강 | [인쇄 p.7] |
| 초기 | T = T₀ · c = c₀ (값 없음) | [인쇄 p.2 · 값 미확인] |

### 3-6. ★ 실험 (p.5 · Fig. 2 · `txt_p5_experimental_composition_matrix_lumps_vgcf.png`)

- 셀: 집전체 \| Li₀.₅In \| LPSCl 펠릿 분리막 \| 복합 양극 \| 집전체 (Fig. 2a) · 양극 = NMC811 80 · LPSCl 17 · VGCF 3 wt% · 분말 균질화 · 일축 다이 · *"controlled stack pressure"* · 상온 · *"constant pressure"* 정전류 · 형성 사이클 (낮은 율) 뒤 ≈ 2–3.65 V vs Li₀.₅In (= 2.65–4.3 V vs Li/Li⁺) [인쇄 p.5].
- **없는 것**: 압력 값 · 성형압 · 전류 (C 율) · 적재량 · 면적 · 두께 · 형성 횟수 · 온도 숫자 · 재료 공급처 · 코팅 여부 · 셀 수 (Fig. 8 '두 trial' 뿐) [미확인].
- [판독 · 벡터] Fig. 7 실험 곡선은 **1.90 V** 까지 내려간다 (모의 표지는 2.01 V 부터) ↔ 본문 '2 V' (§5 ⑫).

### 3-7. ★ 결과 — Fig. 7 dQ/dV (p.8 · `fig_7.png` · digitized.csv Fig.7)

| 사이클 | 충전 마루 (V, mAh g⁻¹ V⁻¹) 실험 ↔ 모의 | 방전 골 실험 ↔ 모의 | 표지 |
|---|---|---|---|
| 5 | 3.246, 374 ↔ **3.332, 394** | 3.042, −296 ↔ 3.082, −232 | [판독 · 벡터] |
| 10 | 3.321, 200 ↔ 3.318, 197 | 3.202, −183 ↔ 3.187, −178 | [판독 · 벡터] |
| 15 | 3.575, 186 ↔ 3.585, 207 | 3.206, −154 ↔ 3.239, −137 | [판독 · 벡터] |
| 20 | (3.650 끝에서 185 · 마루 전에 끊김) ↔ 3.627, 198 | 3.213, −146 ↔ 3.200, −155 | [판독 · 벡터] |

- 실험: 사이클이 갈수록 충전 시작이 ≈ 3.2 → ≈ 3.45 V 로 밀리고 (분극 증가) 마루 높이가 반 아래로 [판독 · 정성].  모의도 같은 방향 · 5 사이클 충전 마루가 +0.09 V · 방전 골 크기가 22 % 작다 [카드 산술 (296 − 232)/296].
- 캡션: *"The cycle-to-cycle evolution of the simulated curves is driven entirely by the accumulation of interfacial decohesion damage D"* [인쇄 p.8].  전압 축의 기준 전극 표기 없음.

### 3-8. ★ 결과 — Fig. 8 방전 용량 (p.9 · `fig_8.png` · digitized.csv Fig.8)

| 사이클 | 실험 1 | 실험 2 | 모의 (점선) | 표지 |
|---|---|---|---|---|
| 0 | — | — | **178.2** | [판독 · 벡터] |
| 1 | 161.9 | 165.7 | 157.7 | 〃 |
| 3 | 155.0 | 110.2 | 116.2 | 〃 |
| 5 | 121.5 | 57.2 | 88.4 | 〃 |
| 7 | 117.6 | 45.0 | 67.2 | 〃 |
| 10 | 60.2 | 42.8 | 47.9 | 〃 |
| 15 | 38.3 | 40.6 | 39.7 | 〃 |
| 19 | 36.4 | 38.5 | **36.7** (마지막 점) | 〃 |
| 23 | 34.8 | **21.0** (끝) | — | 〃 |
| 65 → 66 | 29.8 → **0.0** | — | — | 〃 |

- 남은 비 (20 회 / 1 회): 실험 1 0.221 · 실험 2 0.232 · 모의 (19 / 0) 0.206 · (19 / 1) 0.233 [카드 산술].  모의 ≈ 두 실험의 평균 (5 회: 88.4 ↔ 평균 89.3) [카드 산술].
- 맞춤 오차 (사이클 1–19 · 같은 번호끼리): 실험 1 RMS 23.0 · 실험 2 14.8 mAh g⁻¹ · 번호를 하나 밀면 15.8 · 20.4 [카드 산술].
- y 축 = *"Discharge specific capacity (mAh/g)"* ↔ 캡션 · 본문 *"depth of discharge"* (§5 ⑪).  모의는 사이클 0–19 의 20 점 · Fig. 7 은 "Sim. cycle 20" 을 그렸다 → 번호 기준 [미확인].
- **모의는 급사 (실험 2 의 23 회 · 실험 1 의 66 회) 를 그리지 않는다** — 19 회에서 끝 · 본문은 *"catastrophic degradation"* 을 말한다 (p.10) [판독 · 인쇄].

### 3-9. ★ 결과 — Fig. 9 20 번째 충전 끝 (p.9 · `fig_9.png`)

- (a) 제1 주응력 (MPa) · 색 막대 **−200 … +200** · 가운데 두 덩어리 사이 좁은 틈에서 +200 끝으로 포화 · 아래 가장자리 입자 사이와 오른쪽 위 입자 아래에 +100–200 · 왼쪽 오목한 곳 −150 ~ −200 [판독 · 래스터].  본문: *"The normal traction attains its maximum between the two center cathode particles"* [인쇄 p.9] — 그림은 견인력이 아니라 매트릭스 주응력이다.
- (b) 이온 농도 (mmol mm⁻³) · 1 × 10⁻⁴ … 1 × 10⁻³ (= 0.1 … 1 mol L⁻¹ [카드 산술]) · 왼쪽 ≈ 1 × 10⁻³ (진한 적갈) · 오른쪽 위 ≈ 4.5–5 × 10⁻⁴ 로 고름 · 가운데 틈 ≈ 1 × 10⁻⁴ [판독].  본문: *"effectively blocking the ion transfer for the top right quarter of the RVE"* [인쇄 p.10].
- [카드 산술] LPSCl 의 Li 자리 농도 = 6 × 1.64 / 268.37 mol cm⁻³ = **36.7 mol L⁻¹** — 그림의 0.1–1 mol L⁻¹ 는 '고체 전해질 Li 농도' 가 아니라 이원 염 (μ = μ⋄ + 2RT ln(f±c/c⋄) · 식 4e) 의 액체형 농도다 [카드 해석 · §5 ㉔].
- 계면 강도 2200 MPa (맞춘 값) ↔ 그림의 매트릭스 응력 ≤ 200 MPa (색 막대 포화) — 손상이 어떻게 시작됐는지 (계면 견인력 크기) 는 그림 · 본문에 없다 [판독 · 카드 해석].

### 3-10. ★ 저자가 적은 한계 (원문 문장)

- *"the present continuum description does not resolve bulk cracks: the only damage variable is the interfacial D defined on the cathode–electrolyte sidesets"* (p.4 · `txt_p4_damage_feedback_interfacial_only_no_bulk_crack.png`)
- *"Other degradation mechanisms … – including solid-electrolyte-interphase (SEI) growth, interfacial (electro)chemical reactions that consume active material, and bulk cathode degradation such as NMC phase transitions or intra-particle cracking – are not resolved in the present formulation"* (p.7–9 · `txt_p9_other_mechanisms_not_resolved_consistent.png`)
- *"a more complete attribution across the co-occurring mechanisms would require additional experiments and a multi-mechanism model"* (p.9)
- *"Visual proportions are illustrative and do not reflect area or volume fractions."* (Fig. 2 캡션 p.6)
- 앞으로: 입자 해상 계산과의 다척도 결합 · phase-field 몸체 균열로 전도도 깎기 · 다른 화학 검증 (p.10).

---

## 4. ★ 방법 — 식 번호별 · 차원 점검 · 입자 처리

### 4-1. ★ 식 (1)–(30) — 하나씩 (크롭 = `eq_NN_….png` · 400 dpi)

| 식 | 내용 | 크롭 | 차원 점검 [카드 산술] |
|---|---|---|---|
| (1a)–(1d) | 에너지 · 질량 · 전하 · 운동량 보존 | `eq_01_…` | 각 항 W m⁻³ · mol m⁻³ s⁻¹ · A m⁻³ · N m⁻³ — 맞음 |
| (2a)–(2d) | 경계: h·n = h_n + h_BV · j·n = j_n · i·n = i_n + i_BV · Pn = t | `eq_02_…` | 맞음 |
| (3a)(3b) | T = T₀ · c = c₀ (t = 0) | `eq_03a_…` · `eq_03b_…` | — |
| (4a)–(4d) | h = −κ₀∇T · h_BV = i_BV η · r_int = ∇Φ·σ^e₀∇Φ (줄열) · j = −M₀∇μ | `eq_04_…` | W m⁻² · W m⁻² · W m⁻³ · mol m⁻² s⁻¹ (M 단위 mol² J⁻¹ m⁻¹ s⁻¹) — 맞음 |
| (4e) | μ = μ⋄ + 2RT ln(f±c/c⋄) + α^s Ω p^m | 〃 | J mol⁻¹ (Ω p = m³ mol⁻¹ × Pa) — 맞음 · ⚠ '2RT · f±' = **이원 염 (양이온 + 음이온) 꼴** — 단일 이온 전도체 LPSCl 의 꼴이 아니다 [카드 해석] |
| (4f) | i = −σ^e₀∇Φ − (1/F)σ^e₀(t₊∇μ₊ + t₋∇μ₋) | 〃 | A m⁻² — 맞음 · Table 1 은 σ^e = 이온 전도도 (§5 ③) |
| (4g) | η = g(D)[[Φ]] − U | 〃 | V — 맞음 · 물리 뜻은 §5 ④ |
| (4h) | i_BV = 2 i₀ sinh(α^c F η / RT) | 〃 | A m⁻² — 맞음 |
| (4i)(4j) | F^s = J^s^(1/3) I · J^s = 1 + α^s Ω (c − c⋄) · 열 팽창 같은 꼴 | 〃 | Ω c 무차원 — 맞음 |
| (4k) | P = [λ ln(I₃) F^m⁻ᵀ + G(F^m − F^m⁻ᵀ)] (F^s F^t)⁻¹ | 〃 | Pa — 차원은 맞음 · ⚠ 작은 변형 극한 λ ln I₃ = λ ln J² → 2λ tr ε → σ = 2λ tr ε I + 2G ε 가 되어 보통의 Lamé 꼴 (λ tr ε I + 2Gε) 과 **λ 에서 2 배** (λ/2 ln I₃ 가 보통) · 중간 배치에서 기준 배치로 옮길 때 J^s J^t 곱이 없다 · Table 1 은 λ 를 *"Bulk modulus"* 라 부른다 (λ = 첫 Lamé 상수 · K = λ + 2G/3) · §5.2 는 E · ν 만 준다 — 환산식 없음 [카드 산술 · 카드 해석] |
| (5a)–(6d) | 국소 기저 (e_n, e_s, e_t) 로 변위 도약 · 견인력 분해 | `eq_05a_…` · `eq_05c_…` | — |
| (7a)–(7c) | 능동 (⟨[[u]]_n⟩ · 미끄럼 · 손상 받음) / 비능동 (압축 쪽 법선 · 손상 안 받음) 분리 · Macaulay 괄호 | `eq_07_…` | — · 관통 방지 |
| (8) | g(D) = 1 − D | `eq_08_…` | 계산에서는 D = 1 에서 ε (p.3) |
| (9) | t = g(D) K [[u]]^(A) + K [[u]]^(I) | `eq_09_…` | K = Pa m⁻¹ 여야 t 가 Pa · **스칼라 K 하나** ↔ 매개변수는 법선 · 전단 두 강성 'MPa' (§5 ②) |
| (10a)(10b) | 시작 포락선 φ^t = ‖t‖² − (1 + β²)N²S²/(β²N² + S²) ≤ 0 · Ḋ ≥ 0 · φ^t Ḋ = 0 · β = √([[u]]_s² + [[u]]_t²)/⟨[[u]]_n⟩ | `eq_10_…` | Pa² — 맞음 · β = 0 → ‖t‖ = N · β → ∞ → S 확인 · ⚠ ⟨[[u]]_n⟩ = 0 (순수 전단 · 압축) 이면 β 정의 안 됨 (0 으로 나눔) — 원문에 처리 없음 |
| (11) | 변위 공간 포락선 · [[u]]_c = √(1 + β²) u_n,c u_s,c / √(β² u_n,c² + u_s,c²) · u_n,c = N/K · u_s,c = S/K | `eq_11_…` | m — 맞음 · β 극한 두 개 확인 · ⚠ φ^t 가 **전체 ‖[[u]]‖** (압축 성분 포함) 를 쓴다 → 눌린 계면도 손상 판정에 들어간다 [카드 해석] |
| (12) | 𝒢_c: power-law (1 + β²)[(1/G_I,c)ⁿ + (β²/G_II,c)ⁿ]^(−1/n) · BK G_I,c + (G_II,c − G_I,c)(β²/(1 + β²))ⁿ | `eq_12_…` | J m⁻² — 맞음 · β 극한 확인 · ⚠ power-law 는 n ≥ 2 에서 G_II,c 를 넘어 솟는다 (G_II/G_I = 2 · n = 2 · β = 2 → 2.236 [카드 산술] · Fig. 1 왼쪽 n = 4 ≈ 2.57 @ β ≈ 1.6 [판독]) — 본문은 이 넘침을 말하지 않는다 |
| (13a)(13b) | 선형 연화 가지 ‖t̂‖ = K u_c (u_f − ‖u‖)/(u_f − u_c) · ½ K u_c u_f = 𝒢_c | `eq_13_…` | Pa · J m⁻² — 맞음 · (9) 의 (1 − D)K‖u‖ 와 (14) 를 넣으면 (13a) 가 그대로 나온다 [카드 산술 · 대수 확인] |
| (14)(15) | D̂ = u_f(‖u‖ − u_c)/(‖u‖(u_f − u_c)) · u_f = 2𝒢_c/(K u_c) | `eq_14_15_…` | 무차원 · m — 맞음 · ‖u‖ = u_f 에서 D = 1 확인 |
| (16) | r_t = t − t̂(D, [[u]]) · r_D = v Ḋ − [D̂(‖[[u]]‖) − D] · Ḋ ≥ 0 | `eq_16_…` | v = 시간 차원 — 값 없음 |
| (17) | (16) 에서 손상 쪽만 이전 수렴 [[ū]] 로 | `eq_17_…` | — |
| (18)–(21) | P(x) 세 성분 · 번역 장 𝒯(Ξ(x), x) · 주변 법칙 · Gamma (평균 p̲, 변동 δ) | `eq_18_…`–`eq_21_…` | — |
| (22)(23) | P_i = F_𝒢⁻¹(Φ(Υ_i); (p̲_i, δ_i)) · Υ = L_Υᵀ Ξ | `eq_22_…` · `eq_23_…` | — · ⚠ copula 의 ρ_ij 는 '정규 점수' 상관이라 Gamma 공간의 Pearson 상관과 같지 않다 (본문은 *"Pearson correlation"* 라 부름) [카드 해석] — 이 예제는 ρ = δ 라 영향 없음 |
| (24)–(26) | KL · Fredholm · 잘라내기 ε_KL(q) = 1 − Σ^q λ / Σ^{N_dof} λ ≤ ε₀ | `eq_24_…`–`eq_26_…` | — |
| (27) | Ẽ(x) = Σ Ẽ_i 𝟙_i(x) | `eq_27_…` | 빈틈에서 Ẽ = 0 — 그러나 장 (Fig. 6) 은 빈틈 없이 연속 (§5 ⑦) |
| (28) | R̂(h) = (1/\|Ω\|) Σ_{i,j} Ẽ_i Ẽ_j \|V_i ∩ (V_j − h)\| − Ê² · Ê = (1/\|Ω\|) Σ Ẽ_i \|V_i\| | `eq_28_…` | 무차원 — 맞음 · Fig. 4 는 R̂(h)/R̂(0) 로 정규화돼 보인다 (첫 점 1.0 @ h = 0.13 µm [판독]) |
| (29) | τ = ∫_Ω (1 − j/‖j‖·d) dV | `eq_29_…` | ⚠ **면적 (2D) 차원** · Table 2 는 무차원 숫자 → 면적 µm² 이면 평균 국소 편차 1.5 × 10⁻⁶ ↔ 최대 7 × 10⁻³ (4600 배 차) · mm² 이면 평균 > 1 · 1/\|Ω\| 를 붙인 영역 평균이면 평균 / 최대 = 0.068–0.071 로 세 경우가 맞는다 → **인쇄된 식에 1/\|Ω\| 가 빠졌다** 로 읽는다 [카드 산술 · 카드 해석] |
| (30) | U(α) = 5.5826 − 6.9922α + 7.1062α² − 5.4549 × 10⁻⁵ exp(124.23α − 114.2593) − 2.5947α³ | `eq_30_…` | V · 값 표 §3-2 |

### 4-2. 풀이 사슬

SE 입자 원 쌓기 (기하) → 입자별 E 표본 (Gamma) → 경험 공분산 (28) → SE 핵 맞춤 · 상관 길이 → Fredholm (25) 50 × 50 격자 · SLEPc → KL 모드 q 개 → 독립 정규 ηₖ 표본 → Gamma 변환 (22) → E · 전도도 · 확산도 장 (Exodus) → NMC 원 배치 (Gamma 3 µm) → EEL 결합 계산 (열-전기-화학-역학 · CZM 계면) → 정전류 충방전 · 3.65 / 2 V 차단 → 계면 D 누적 → (4g) 로 반응 깎임 → 용량 · dQ/dV → 실험 두 셀에 T_n⁰ · n 맞춤.

### 4-3. 입자 처리 ★

- **NMC**: 균질 탄성-팽창 연속체 (1 차 결정 · 결정립 없음 · 이방 팽창 없음) · 원 · 반지름 Gamma(3 µm, 0.1) · '겹치지 않음' 이라 적었으나 Fig. 9 는 겹침 [인쇄 p.7 · 판독 p.9].
- **SE**: 입자가 없다 — 원 쌓기는 **공분산 통계를 얻는 데만** 쓰고, 계산에 들어가는 것은 빈틈 없는 연속 무작위장 [인쇄 p.6–7 · 카드 해석].  SE–SE 입계 · 공극 · 접촉 협착 없음.
- **VGCF**: 매트릭스 유효값에 녹였다고 함 (*"already incorporate the electronic-conduction contribution of VGCF"*) — 그런데 매트릭스 σ^e = 1 × 10⁻⁹ S cm⁻¹ (§5 ③).
- **계면**: NMC 둘레만 결합 영역 · 처음 접합 · 비가역 · 압축 쪽 비손상 · 떨어진 뒤 다시 닿는 규칙 · 마찰 없음 (능동 미끄럼 성분도 g(D) 로만 약해짐).

### 4-4. ★ 이 묶음의 네 질문 (원문 문장과 위치)

| 질문 | 원문 |
|---|---|
| (i) DEM (단단한 구 · 점접촉) 의 한계를 말한 문장 | **말 없음** — 'DEM' · 'discrete element' 낱말 0 회 · 서론의 *"discrete particle and microstructure-resolved simulations have provided insight into crack initiation and stress localization within polycrystalline electrolytes [9,10]"* (p.1) 은 장점만 · ref [9] 는 엉뚱한 논문 (§5 ⑲) · 연속체 쪽 한계는 *"continuum-level homogenizations … often fail to capture such stress localization, which leads to non-conservative predictions of interfacial failure"* (p.4 · `txt_p4_homogenization_fails_stress_localization.png`) |
| (ii) 입자 소성 · 큰 변형을 넣기 어려운 이유와 우회 | 소성 **없음** (낱말 plastic · yield · creep 0 회) · 대변형 초탄성 (4k) 은 있으나 SE 는 탄성 · 우회 = 소성 대신 'SE 성질의 무작위 불균일' 로 응력 국소화를 만든다 (p.4) — 이유 설명 없음 |
| (iii) 2D ↔ 3D | 코드는 3D 육면 요소도 된다 (p.5) · 계산은 2D · 2D 를 고른 이유 · 3D 와의 차이에 대한 말 없음 · 평면 변형 / 평면 응력 [미확인] |
| (iv) 압력을 뺄 때 | **다루지 않음** — 성형 · 탈압 · 잔류 응력 · 스택압 없음 · 경계 전부 고정 (p.7) |

### 4-5. 기법 미니 용어집

| 말 | 뜻 (이 카드에서) |
|---|---|
| 결합 영역 (cohesive zone · CZM) | 두 면 사이의 견인력–벌어짐 법칙 · 시작 강도 N · S · 파괴 에너지 𝒢_c · 다 벌어지면 D = 1 |
| 혼합 모드 계수 β | 미끄럼 크기 / 법선 벌어짐 (10b) |
| Benzeggagh–Kenane (BK) | 𝒢_c 를 G_I,c ↔ G_II,c 사이에서 β²/(1 + β²) 의 n 제곱으로 잇는 경험식 |
| Gamma 주변분포 | 양수 · 유한 분산 · 최대 엔트로피 근거 (p.4 · Jaynes [18,19]) |
| 번역 장 (translation field) | 가우스 장을 점마다 비선형 변환해 원하는 주변분포를 얻는 법 (Grigoriu [17]) |
| Karhunen–Loève (KL) | 공분산 연산자의 고유 함수로 무작위장을 펼침 · q 개만 남김 |
| hole effect | 공분산이 0 을 지나 음의 골을 갖는 것 — 입자 쌓기처럼 '자리 배척' 이 있는 구조의 표지 |
| EEL | Argonne 의 MOOSE 응용 (전기-화학-열-역학 고체 전지) |

---

## 5. Figure set ★ (전부 `litdb/figures/hu2027_…/` · 다시 자른 것은 figures.json 의 `recrop` · 손 크롭은 `manual_crop`)

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | 𝒢_c/G_I,c ↔ β · 왼쪽 power-law · 오른쪽 BK · G_II/G_I = 2 · 5 · n = 1 · 2 · 4 · power-law n ≥ 2 는 G_II 위로 솟음 (2 · n = 4 ≈ 2.57 @ β ≈ 1.6 · 5 · n = 4 ≈ 5.45 @ β ≈ 3 [판독]) · 오른쪽 범례는 지수를 η 로 적음 (식은 n) | 우리 분리 규칙에 혼합 모드를 넣을 때 기준 둘의 모양 차이 (넘침 유무) 를 결과 전에 고른다 |
| 2a,b | 반쪽 셀 층 그림 · 18 × 18 µm² RVE 모식 (NMC 주황 8 개 · 매트릭스 파랑 · VGCF 초록 선 · 5 µm 막대) · 캡션은 *"LPSCl solid-electrolyte particles (blue) … VGCF … (black lines)"* ↔ 그림은 파랑 = 매트릭스 · 초록 선 · 범례 *"Solid electrolyte matrix (LPSCl + VGCF)"* | 모식 — 계산 구조 아님 (캡션이 스스로 비율 무의미라 함) |
| 3a–c | SE 원 쌓기 세 실현 (r̄ 0.5 · 1 · 1.5 µm) · 그린 틀 밖으로 원이 넘침 · 채움 0.872 / 0.883 / 0.911 [판독] | DEM 쌓기와 견주지 않는다 (기하 알고리즘 · 역학 없음) |
| 4a–c | 경험 공분산 R̂(h) · x 축 이름 없음 (mm 숫자 0–0.0127) · 첫 0 지점 ≈ r̄ · 음의 골 · 진동 주기 ≈ 2r̄ [판독] | **우리 DEM 구조로 무작위장을 만들 때의 함정 근거** — SE 핵으로는 이 모양을 못 낸다 |
| 5 | KL 누적 분산 · q = 420 / 115 / 56 에서 99 % · 상관 길이 = 2r̄ (캡션) | 잘라내기 규칙의 보고 꼴 |
| 6a–c | E(x) 실현 세 개 · 색 막대 ≈ 8000–13000 (단위 없음) | — |
| 7 | dQ/dV 5 · 10 · 15 · 20 사이클 · 실험 선 · 모의 × · 전압 1.90–3.65 V (실험) [판독] | 맞춘 곡선 — 독립 검증 아님 |
| 8 | 방전 용량 ↔ 사이클 · 실험 두 셀 (66 · 23 회 급사) · 모의 0–19 회 (점선) · y 축 이름 ↔ 캡션 'depth of discharge' | 실험 두 셀의 차 (5 회: 121.5 ↔ 57.2) 가 모의 폭보다 크다 — 셀 간 편차를 결과 전 대조 항목에 적는 예 |
| 9a,b | 20 번째 충전 끝 · (a) 제1 주응력 ±200 MPa (포화) (b) 이온 농도 0.1–1 mol L⁻¹ · NMC 원 다섯 · 세 덩어리 · 면적 0.495 [판독] | '겹치지 않음' 과 어긋나는 증거 · 응력 크기는 고정 경계의 몫 [카드 해석] |
| Table 1 | IBVP 물성 기호 · 단위 (값 없음) · σ^e = Ionic conductivity · λ = Bulk modulus | §5 ③ · ⑮ 의 근거 |
| Table 2 | 굴곡도 · 최대 국소 굴곡도 (× 10⁻³) | 정의 (29) 의 차원 문제 · 흐름 · 경계 미기재 |
| Table 3 | 길이 척도 위계 (1 차 결정 비해상 · SE r̄ 세 값 · NMC 3 µm · 1-D CZM · h^e 0.36 µm · RVE 18 µm 2D) | — |

## 6. Post-processing ★

- dQ/dV (mAh g⁻¹ V⁻¹) · 사이클별 방전 비용량 (mAh g⁻¹) — 질량 기준 (NMC 질량으로 보임) [카드 해석 · 정의 미기재].
- 제1 주응력 · 이온 농도 등고선 (Fig. 9 · ParaView 풍).
- 굴곡도 (29) · 최대 국소 굴곡도 (Table 2) · KL 누적 분산 (Fig. 5).
- 실험 ↔ 모의 겹쳐 그리기 · 오차 지표 · 신뢰 구간 없음 · 실현 앙상블 통계 없음.

---

## 7. 우리 DEM + MPM 대비 → `our_dem_baseline.md` (우리 수치는 CLAUDE.md · 다른 카드 출처 병기)

### 7-1. 비교표 (모든 행에서 **차원 · 구성식 · 무엇을 계산하는지가 다르다**)

| 항목 | 이 논문 | 우리 [우리] | 같음 / 다름 · 왜 |
|---|---|---|---|
| 푸는 문제 | 주어진 2D 배치 위의 **충방전 · 계면 박리** | 분말을 **눌러** 구조를 만드는 압밀 (DEM · MPM) → 탈압 → 수송 | 이 논문은 우리 사슬의 **하류** (단계 7 뒤) |
| 차원 | 2D (18 µm) | DEM 3D · MPM 3D (2D 는 시험) | 2D 값은 3D 로 옮기지 않는다 |
| SE | 빈틈 없는 연속 무작위장 · 탄성 · E 평균 10 GPa · ν 0.25 | DEM: 탄성-이력 접촉 · E_eff 1.35 GPa (18 배 연화) / MPM: J2 · E 1.53 · σ_y 0.30 GPa · ν 0.49 [우리 · CLAUDE.md · COMMON.md] · DFT comp1 E_VRH 22.06 GPa [우리 · canonical_registry.json · canonical] | 이 논문 E 10 GPa 는 출처 없는 둥근 수 — 우리 DFT 의 약 절반 · 우리 연화 값의 7 배 · 어느 쪽과도 맞추지 않는다 |
| AM | 탄성-팽창 · E 100 GPa · ν 0.3 · Ω 10 cm³ mol⁻¹ (팽창 계수 α^s 값 없음) | DEM 입력 140 GPa [우리 · taghikhani2025 카드 §7-4] | 팽창 크기를 알 수 없어 사이클 응력 견적 불가 |
| 계면 | 처음 접합 CZM · 비가역 · 압축 비손상 · 재접촉 없음 | DEM 접촉 (겹침 · 면적) · 접촉 원장 (사이클 뒤처리 · 재습윤 forbid / partial / elastic) [우리 · taghikhani2025 카드 §7-3] | 이 논문 = 원장의 **forbid** 쪽 (깨지면 돌아오지 않음) |
| 공극 | **0** (장이 빈틈을 메운다) · 원 쌓기 빈틈 7–12 % [판독] 은 계산에 안 들어감 | 랩 표준 순수 SE 기공률 10–13 % · 진밀도 1.64 g cm⁻³ [우리 · 고정] | 견줄 값 없음 — 이 논문의 빈틈은 2D 그림의 면적이고 계산에서는 사라졌다 |
| 압력 | 없음 (경계 전부 고정) · 실험은 '일정 압력' (값 없음) | 성형 300 MPa → 탈압 · 운전압 시나리오 | 겹치지 않는다 |
| 이온 전도 | 매트릭스 무작위장 (평균값 미기재 · D 10⁻⁶ cm² s⁻¹ → σ ≈ 0.14 S cm⁻¹ [카드 산술]) | σ₀ 보고 기준 1.5 mS cm⁻¹ [우리 · taghikhani2025 카드 §7-1] | 이 논문 D 는 우리 σ₀ 로 되짚은 D 의 ≈ 90 배 [카드 산술] — 이 논문 값을 쓰지 않는다 |
| 검증 | 같은 데이터로 맞춤 + 비교 | 압밀: 실험 기공 · 수송: EIS 앵커 | 반면교사 |

### 7-2. 단계 6 (탈압) · 단계 7 (사이클) 에 주는 것

- **없다 (탈압)** — 출발 = 무응력 · 손상 0 · 고정 경계.  잔류 응력에 대한 말도 없다 (taghikhani2025 는 *"focus of ongoing studies"* 라고라도 적었다).
- 단계 7 뒤 사이클 열화를 우리가 계산하게 되면: ① 손상을 반응에 걸 때 **i₀ (실접촉 면적)** 을 깎고 전위 도약을 깎지 않는다 (§5 ④) ② 경계는 결과 전에 등록 (고정 · 압력 · 미끄럼) — 고정 경계는 팽창 응력을 키운다 [카드 해석 · benhadjali2026_fully 카드의 '진폭은 구속 방식의 몫' 과 같은 경고] ③ 맞춤과 검증 데이터를 나눈다.

### 7-3. ★ B1 (Liu–Bruce 2023) · B2 (Moradi 2025) 와의 관계 (코디네이터 질문)

| | B1 `liu2023_volume_change_…` | B2 `moradi2025_cathode_chemomechanics_…` | 이 논문 |
|---|---|---|---|
| 종류 | 실험 | 실험 | 모델 + 실험 맞춤 |
| 압력 변수 | 운전 스택압 0.1–50 MPa (문턱 ≥ 2 MPa · 부피 변화 3.8 % · Nb₂O₅) [다른 카드] | 0.2–5 MPa · 양극 응력 부호 +/0/− [다른 카드] | **없음** (고정 경계 · 실험 압력 값 없음) |
| 부피 변화 | 0 (LTO) ↔ +3.8 % | 결 방향 부호 | 식 (4i) 에 있으나 α^s 값이 없어 크기 미확인 |
| 접촉 상실 | 해체 단면 정성 (0.5 MPa 틈) | Li 쪽 공극 · CCD | 계면 D (정성 지도 없음 · Fig. 9 는 응력 · 농도만) |
| 셋을 잇는 것 | — | — | **방향만**: "양극 부피 변화가 계면을 벌리고 그것이 용량을 깎는다" 는 그림은 셋이 같다.  B1 의 '압력이 높으면 막힌다' 는 이 모델로 시험할 수 없다 (압력 0 변수) [카드 해석] |

⇒ 이 논문은 B1 · B2 의 **압력 축 질문에 답이 없다**.  B1 · B2 카드에 덧붙일 숫자도 없다 (남의 카드는 안 고침 · 어긋남 없음).

---

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 주는 것 | 못 주는 것 · 한정어 |
|---|---|---|
| 단계 0 (기공률 연산자) | 반례: 2D 원 쌓기의 빈틈 (7–12 % [판독]) 이 연속 장으로 옮기며 **0 이 된다** — '모델 구조의 기공' 은 넘김 연산자를 거치며 바뀔 수 있으니 넘김 전후 상별 면적 / 부피 보존표를 결과 전에 적는다 | 압력별 기공 · 진밀도 기준 없음 |
| 단계 1 (3D 메모리) | 없음 (2D · 비용 미기재) | — |
| 단계 2 (2D 코드 · 단위 시험) | CZM 식 (9)–(15) 의 차원 · 극한 확인이 다 맞는 한 벌 — 분리 단위 시험 (U4) 의 해석 기준 꼴 (선형 연화 · 𝒢_c 면적) | 이 논문은 단위 시험 결과를 싣지 않았다 (ANL-22/67 로 미룸) |
| 단계 3 (접촉 표현 비교) | 없음 | — |
| 단계 4 · 5 | 없음 (가압 계산 0) | — |
| 단계 6 (탈압) | 없음 | — |
| 단계 7 (형상 · 수송) | 손상 → 반응 결합의 **반례** (전위 도약 깎기 · §5 ④) · 무작위장 굴곡도 정의 (29) 의 차원 함정 | 피복률 · 유효 전도도 숫자 없음 |
| 후보 D0 (지금 DEM) | 없음 — DEM 낱말 0 · DEM 구조를 넘겨받지 않는다 | — |
| 후보 A′-0 (MPM 접촉 부품) | **분리 쪽 꼴**: 능동 / 비능동 분해 (7) 로 관통 막기 · 혼합 모드 포락선 (10)(11) · 정적 응집 갱신 (17) | 미끄럼 마찰 · 재접촉 · 분리 뒤 닫힘 없음 · β 0 나눔 처리 없음 |
| 후보 A · A′ · B · C · C′ · M0 | 없음 | — |
| U0–U6 | U4 (판 분리) 의 해석 기준: 선형 연화 법칙 (13)(14) 은 닫힌 꼴 — 우리 분리 시험의 기대 곡선으로 쓸 수 있다 | 이 논문 매개변수 (단위 불명) 는 쓰지 않는다 |
| R1 | 없음 | — |
| R2 (미끄럼 · 분리) | **일부** — 분리만 (혼합 모드 · 비가역) | 미끄럼 저항 · 마찰 · 틈 크기 보고 없음 |
| R3 (SE 입자 경계 기억) | 없음 — SE 입자는 통계에만 쓰고 계산은 연속 장 | — |
| R4 · R6 · R7 | 없음 (탈압 · SE 형상 · AM 파괴 없음) | — |
| R5 (맞추는 값은 하나) | 반면교사: 둘 (T_n⁰ · n) 을 맞추고 같은 데이터로 '정량 재현' 이라 함 · 나머지 계면 값은 적지도 않음 | — |
| 결과 전 대조 항목 | 후보 (방향만): 계면 박리가 쌓이면 dQ/dV 충전 마루가 높은 전압으로 밀리고 낮아진다 [판독 Fig. 7] · 셀 간 편차 (5 회 121.5 ↔ 57.2 mAh g⁻¹) 가 모델 차보다 크다 [판독 Fig. 8] | 크기는 대조에 쓰지 않는다 |

**재료 · 차원 · 조건 차이 (한눈에)**: 재료 = NMC811 + LPSCl (우리와 같은 계 · 단 값은 출처 없는 둥근 수) · 차원 = 2D ↔ 우리 3D · 조건 = 고정 경계 · 정전류 · 상온 ↔ 우리 성형 300 MPa · 탈압 · 구성식 = 초탄성 + 화학 팽창 + CZM ↔ 우리 접촉 이력 / J2 소성.

## 9. 적용 인사이트 (행동)

1. **무작위장 핵은 경험 공분산 모양을 보고 고른다** — 입자 쌓기 공분산은 반지름 근처에서 0 · 음의 골 (Fig. 4 [판독]) · SE 핵 (ℓ = 2r̄) 은 h = r̄ 에서 0.78–0.88 로 상관을 과대 [카드 산술].  우리 DEM 구조에서 SE 성질 장을 만든다면 구조를 직접 쓰거나 hole-effect 핵을 쓴다 (흐름 밖: 접촉망 수송 · 불균일 SE).
2. **손상을 반응에 걸 때 i₀ 를 깎는다** — η = (1 − D)[[Φ]] − U 는 D > ([[Φ]] − U)/[[Φ]] (≈ 0.1 V / 3.6 V → D ≈ 3 %) 에서 부호가 바뀐다 [카드 산술] → 우리 접촉 원장의 '떨어진 접촉' 은 접촉 면적 (i₀ · 전도 경로) 에서 뺀다.
3. **맞춤 · 검증 데이터 분리와 실현 앙상블** — 무작위장 모델의 결론 ('불균일이 키운다') 은 균질 대조 + 여러 실현이 있어야 선다 (이 논문은 둘 다 없음) → 우리 STEP3/4 의 DEM 실현 반복 보고에 같은 칸을 둔다.
4. 계면 매개변수를 문헌에서 가져올 때 **단위 (Pa vs Pa m⁻¹)** 와 **스칼라 K 하나인지 법선 · 전단 둘인지** 를 표에 칸으로 둔다.

## 10. ★ 원문 문제 (over-claim 방지 · 원문 그대로 · 카드가 고치지 않았다)

① **맞춘 매개변수 이름이 식에 없다** — *"reference traction T_n⁰ = 2200 MPa and the degradation power-law exponent n = 6"* (p.7) ↔ §2.3 의 매개변수는 N · S · G_I,c · G_II,c · n (혼합 모드 지수) · K.  T_n⁰ = N 인지 · n = 6 이 식 (12) 의 n 인지 [미확인] · G_I,c · G_II,c · S · 기준 (power-law / BK) 이 없다 → **재현 불가**.
② **계면 강성 단위 · 개수** — 식 (9) 의 K 는 스칼라 하나 (Pa m⁻¹) ↔ 매개변수 *"normal stiffness E = 1 × 10⁷ MPa and shear stiffness G = 5 × 10⁶ MPa"* (응력 단위 · 둘) [인쇄 p.3 · p.7] · 단위를 mm 로 읽으면 u_n,c 0.22 µm · µm 로 읽으면 0.22 nm [카드 산술].
③ **σ^e 의 뜻이 둘** — Table 1 *"Ionic conductivity σ^e"* ↔ §5.2 LPSCl *"electrical conductivity σ^e = 1 × 10⁻⁹ S cm⁻¹"* ↔ §4 *"effective properties … already incorporate the electronic-conduction contribution of VGCF"*.  LPSCl 이온 전도도 평균은 어디에도 없다 (무작위장 셋 가운데 하나인데).
④ **손상이 전위 도약을 깎는다** — η = g(D)[[Φ]] − U (4g).  [[Φ]] ≈ U + η₀ 에서 D 가 η₀/[[Φ]] 를 넘으면 η < 0 → 반응이 반대로 [카드 산술: U 3.6 V · D 0.1 → η ≈ −0.36 V · α^c 0.5 · 298 K 가정이면 i_BV ≈ −1100 i₀].  저자는 *"the reaction current is not driven identically to zero by damage alone … In the operating regime … where [[Φ]] dominates"* (p.3) 라고만 하고 그 영역을 숫자로 보이지 않았다 · taghikhani2025 (본 카드) 는 i₀ 를 (1 − ξ)² 로 껐다.
⑤ **'겹치지 않는' NMC 입자가 겹쳐 있다** — p.7 *"non-overlapping NMC811 cathode particles"* ↔ Fig. 9 원 다섯 개가 세 덩어리 [판독].
⑥ **'단분산' 인데 반지름 δ 0.1** · ref [26] = 자료 시각화용 계층 원 쌓기 (CHI '06) — 역학적 random close packing 이 아니다 · f³ 채움 0.911 > 2D 최밀 0.907 [판독 · 카드 산술].
⑦ **공극이 사라진다** — 식 (27) 은 빈틈에서 Ẽ = 0 인데 쓰인 장 (Fig. 6) 은 빈틈 없는 연속 · 원 쌓기 빈틈 7–12 % [판독] 이 계산 구조에 없다 · 원문은 이 점을 말하지 않는다.
⑧ **핵 선택** — 경험 공분산의 음의 골 · 첫 0 ≈ r̄ [판독] ↔ SE 핵 · ℓ = 2r̄ ('맞춤' p.7 ↔ '정함' Fig. 5 캡션 두 말) [카드 산술].
⑨ **'확률' 결론의 근거 부족** — 사이클 계산은 한 실현 · 어느 r̄ 경우인지 없음 · 균질 대조 없음 · 세 장 독립 (copula 미사용) → 초록의 *"revealing how heterogeneous electrolyte properties amplify interfacial failure"* · 결론의 *"localized fluctuations … significantly influence the evolution of interface damage"* 는 이 논문 안에서 비교로 보이지 않았다.
⑩ **맞춤 = 검증** — *"used to calibrate interfacial degradation parameters and to validate trends"* (p.5) · 초록 *"quantitatively captures"* · RMS 15–23 mAh g⁻¹ [카드 산술] · 실험 1 의 4–7 회 고원 (119–122) · 급사 (23 · 66 회) 는 모의에 없다 [판독].
⑪ **Fig. 8 축 이름 ↔ 캡션** — y = 방전 비용량 ↔ 'depth of discharge' · 모의 사이클 0–19 ↔ Fig. 7 'Sim. cycle 20' (번호 기준 미확인) [판독].
⑫ **전압 창** — 본문 2–3.65 V ↔ Fig. 7 실험 1.90 V 까지 [판독 · 벡터].
⑬ **U(α) 기준 전극** — 식 (30) 값 3.13–4.95 V (α 0.1–0.95) [카드 산술] ↔ 차단 3.65 / 2 V (Li₀.₅In 기준이라 적음) · 모의 dQ/dV 마루 3.32–3.63 V · U 가 vs Li 인지 vs Li₀.₅In 인지 · ΔΦ 와 어떻게 이었는지 [미확인].
⑭ **굴곡도 식 (29) 차원** — 면적 차원 ↔ Table 2 무차원 · 1/|Ω| 빠짐으로 읽힘 [카드 산술] · 흐름 · 경계 · 실현 수 · '±' 뜻 없음.
⑮ **PK-1 (4k)** — λ ln(I₃) (보통 λ/2 ln I₃ 또는 λ ln J) · J^s J^t 곱 없음 · Table 1 λ = 'Bulk modulus' (λ 는 Lamé 상수) · E · ν → λ · G 환산 없음 [카드 산술 · 카드 해석] — 고정 경계에서 팽창 응력 크기에 바로 들어가는 항.
⑯ **β 의 0 나눔 · 압축 성분의 손상 판정** — (10b) ⟨[[u]]_n⟩ = 0 처리 없음 · (11)(14) 는 압축 성분을 포함한 ‖[[u]]‖ 로 판정 [카드 해석].
⑰ **경계 · 차원** — 고정 경계 (압력 · 미끄럼 없음) · 2D 평면 변형 / 평면 응력 미기재 · 실험은 '일정 압력' 인데 값 없음.
⑱ **실험 정보 부족** — 압력 · 전류 · 적재량 · 면적 · 형성 · 온도 숫자 · 공급처 없음 · 셀 둘.
⑲ **잘못된 인용** — ref [9] (Lu 외 2018 Comput. Mater. Sci. 151, 296 · β-Si₃N₄ (200) 면 금속 흡착의 전자 · 광학 DFT) 가 *"discrete particle and microstructure-resolved simulations … crack initiation and stress localization within polycrystalline electrolytes [9,10]"* 의 근거로 쓰였다 [인쇄 p.1 · p.10].
⑳ **Fig. 2 캡션 ↔ 그림** — 'LPSCl 입자 (파랑)' · 'VGCF (검은 선)' ↔ 그림 파랑 = 매트릭스 · 초록 선.
㉑ **Fig. 1** — 오른쪽 범례 지수 η ↔ 식 n · power-law 넘침 미언급 [판독].
㉒ **그림 표기** — Fig. 4 x 축 이름 · 단위 없음 (mm 숫자) · Fig. 6 색 막대 단위 없음 · Fig. 9a 는 '견인력' 이 아니라 매트릭스 주응력.
㉓ **확산도 크기** — LPSCl D 1 × 10⁻⁶ cm² s⁻¹ → σ ≈ 0.14 S cm⁻¹ (Nernst–Einstein · 랩 진밀도 1.64 [우리]) [카드 산술] · NMC D 5 × 10⁻⁷ cm² s⁻¹ · 둘 다 출처 없음.
㉔ **SE 수송을 이원 염 꼴로** — μ = μ⋄ + 2RT ln(f±c/c⋄) · t₊ · t₋ (4e)(4f) · Fig. 9b 농도 0.1–1 mol L⁻¹ ↔ LPSCl Li 자리 36.7 mol L⁻¹ [카드 산술] — 단일 이온 고체 전도체를 액체 농축 용액 꼴로 다룬 듯하다 [카드 해석].
㉕ **계면 강도 2200 MPa ↔ 그림 응력 ≤ 200 MPa** — 손상 시작에 필요한 견인력이 그림 눈금의 10 배 · 계면 견인력 분포 · D 지도는 싣지 않았다 [판독 · 카드 해석].
㉖ **팽창 매개변수 없음** — α^s · NMC 최대 농도 · LPSCl Ω 4 cm³ mol⁻¹ 의 뜻 (SE 가 Li 로 부푸나?) [미확인].

⇒ 원문 쪽에서 이 카드가 확인한 것 (맞음): 식 (10)–(15) 의 극한 · 대수 일관성 · 식 (12) 의 두 극한 · 식 (1)–(4) 의 차원.

## 11. 인용 가능 문장 (deck / paper 용 — 표지 그대로)

- *"continuum-level homogenizations of the microstructure (e.g., treating electrolyte particles and conductive additives as lumped entities) often fail to capture such stress localization, which leads to non-conservative predictions of interfacial failure."* (Hu 2027, Adv. Eng. Softw., p.4) — 균질화 연속체의 한계 · **DEM 한계 문장은 아니다**.
- *"the present continuum description does not resolve bulk cracks: the only damage variable is the interfacial D"* (p.4).
- *"Cycle-to-cycle capacity fade in the present simulations arises from a single, physically explicit source: the accumulation of interfacial damage D"* (p.7) — 인용 시 '맞춘 매개변수 둘 · 같은 데이터로 검증' 을 함께 적는다.
- ⛔ *"quantitatively captures"* (초록) 는 그대로 인용하지 않는다 (§10 ⑩).

## 12. [미확인] 목록 (본문 10 쪽 전수에 없음) — ⚠ 사용자에게 받을 것

1. 계면 매개변수 전체 (G_I,c · G_II,c · S · 기준 · K 단위 · v · ε) 와 T_n⁰ · n 의 뜻 → **ref [15] Hu, Messner, Barai, Barua 2023 J. Electrochem. Soc. 170(12), 123501** 원문 (EEL 모델 원 논문 · 식 (1)–(4) 를 *"derived from variational principles following [15]"*) 과 **ref [22] ANL-22/67 기술 보고서** (검증 · 해석해 대조) — litdb 에 카드 없음.  저자 연락 (*"available on request"*) 은 사용자가 할 일.
2. 팽창: α^s · NMC c_max · c⋄ · LPSCl Ω 4 의 뜻.
3. 전류 (C 율) · 온도 · 격자 · 시간 간격 · 사이클 계산의 r̄ 경우 · 실현 수.
4. 실험: 스택압 · 성형압 · 적재량 · 면적 · 형성 · 공급처.
5. U(α) 와 ΔΦ 의 기준 전극.
6. 평면 변형 / 평면 응력.
7. Fig. 8 모의 사이클 번호 기준 (0 시작 ↔ Fig. 7 'cycle 20').

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄 · litdb 에 카드 없음 확인)

- [15] Hu Tianchen, Messner Mark C, Barai Pallab, Barua Bipul. A three-dimensional, thermodynamically and variationally consistent, fully coupled, electro-chemo-thermo-mechanical model of solid-state batteries. J Electrochem Soc 2023;170(12):123501. — **이 논문 식 (1)–(4) · 계면 처리의 원전 · 빠진 매개변수** (litdb grep '123501' · 'Messner' 0).
- [22] Hu T, Messner MC, Barai P, Barua B. EEL: A MOOSE-based Application for 3D Electro-Chemo-Thermo-Mechanical Modeling of Solid-State Batteries. Technical Report ANL-22/67, Argonne; 2022. — 검증 벤치마크 (litdb 0).
- [10] Singh Avtar, Song Jihun, Li Wei, Martin Trevor, Xu Hongyi, Finegan Donal P, Zhu Juner. Microstructure-chemomechanics relations of polycrystalline cathodes in solid-state batteries. Extrem Mech Lett 2024;69:102164. — 다결정 NMC 화학역학 (liu2024 카드도 인용 · 카드 없음).
- [13] Huang Chen-Jui, Oh Jin An Sam, … Hu Tianchen, … X-ray micro-computed tomography for structural analysis of all-solid-state battery at pouch cell level. ACS Energy Lett 2025;10(7):3459–70. — 같은 그룹의 미세구조 불균일 실측 (이 논문 동기 · 카드 없음).
- [16] Camanho Pedro P, Dávila Carlos G. Mixed-Mode Decohesion Finite Elements for the Simulation of Delamination in Composite Materials. Technical report, 2002. — 혼합 모드 CZM 원전 (식 10–15 의 뿌리 · 카드 없음).

## 14. 용어집 (이 카드에서 쓰는 말)

| 말 | 뜻 |
|---|---|
| 매트릭스 | 이 논문에서 LPSCl + VGCF 를 한 상으로 묶은 것 (p.5) |
| RVE | 대표 체적 요소 — 여기서는 18 × 18 µm² 2D 칸 |
| D (계면 손상) | 0 = 온전 · 1 = 완전 박리 · 늘기만 한다 |
| T_n⁰ · n | 저자가 맞춘 두 값 (뜻 §10 ①) |
| 굴곡도 τ (이 논문) | 흐름 방향이 기준 방향에서 벗어난 정도의 적분 (29) — 경로 길이비 τ 와 다른 정의 (comparison_vs_ours_DEM §J) |

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-21)

- 서지 · 저자 · 소속 · 날짜 · 라이선스: p.1 머리 · 꼬리 + PDF 메타데이터 (*"Advances in Engineering Software, 224 (2027) 104279. doi:10.1016/j.advengsoft.2026.104279"*).
- 식 (1)–(30): 400 dpi 크롭 30 장으로 하나씩 읽음 (글자 층은 분수 · 첨자를 잃어 렌더로 확인) · (16b) ↔ (17b) 차이는 [[ū]] 하나.
- 수치 표 §3-2: `txt_p7_parameters_interface_2200MPa_n6_ocp.png` 와 글자 층 두 번 대조.
- Fig. 7 · 8 · 4: 벡터 경로 · 표지 (Fig. 8 실험 1 표지 67 개 = 66 점 + 범례 1 · 실험 2 24 = 23 + 1) · 눈금 간격 일정 (Fig. 8 x 35.79 pt / 10 회 · y 24.13 pt / 25) 확인.
- Fig. 9 면적 · Fig. 3 채움: 박힌 래스터 원본 화소 (렌더 아님).
- 쪽 번호: PDF 쪽 = 인쇄 쪽 (1–10) 확인 · 인용 쪽은 전부 PDF 쪽.
- 원문 안 링크 (코드 저장소 · 문서 · CC 라이선스) 는 열지 않았다.

## 🔗 관련 카드

- 본 카드 · 같은 질문: `taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode` (손상 → i₀ · 확산 · 강성 (1 − ξ)² · 2D · 적층압 0/5/40 MPa) · `bucci2017_chemomech_failure_assb_cycling_czm` · `bucci2018_mechanical_instability_interface_delamination` · `liu2024_grain_level_chemomechanics_composite_cathode_degradation` · `benhadjali2026_fully_coupled_chemomech_stress_3d_assb_cathode` · `benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode` · `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` · `barai2021_delamination_cathode_llzo_multiscale` (Barai = ref [15][22] 공저).
- 실험 쪽 (스택압 · 부피 변화 · 접촉 상실): `liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination` (B1) · `moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure` (B2) · `koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb` · `koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`.
- 서론 배경: `hong2025_assb_extreme_cold` (ref [3]).

## 🗨️ Q&A 로그 (예상 질문 · 2026-12-21 작성 시점 답)

### Q1 · 2026-12-21 · "이 논문에 DFT 나 DEM 계산이 있나?"
둘 다 없다.  2D 연속체 FEM (MOOSE/EEL) + 계면 결합 영역 + 확률장이다.  'SE 입자' 는 원 쌓기 기하로 공분산 통계만 뽑고 계산에는 연속 장으로 들어간다 (§0-1 · §4-3).

### Q2 · 2026-12-21 · "SI 가 빠진 게 있나?"
SI 는 원래 없다 (원문이 말하지 않음 · 자료는 요청 시).  대신 **모델 매개변수가 본문에서 빠졌다** (G_I,c · G_II,c · S · K 단위 · α^s · 전류 등 · §12).  원 모델 논문 ref [15] (Hu 2023 JES 170, 123501) PDF 를 주면 대조해 이 카드를 채울 수 있다.

### Q3 · 2026-12-21 · "스택압 효과를 이 논문에서 가져올 수 있나? (B1 · B2 와 비교)"
없다.  경계를 전부 고정했고 압력 변수가 없다.  실험도 '일정 압력' 이라고만 하고 값이 없다 (§7-3).

### Q4 · 2026-12-21 · "계면 강도 2200 MPa 를 우리 접촉 원장 · MPM σ_y 0.30 GPa 와 견줘도 되나?"
안 된다.  T_n⁰ 의 뜻이 식에 없고 계면 강성 단위가 응력 단위로 적혀 차원이 안 맞는다 (§10 ①②).  맞춘 값이라 물성도 아니다.

### Q5 · 2026-12-21 · "'SE 불균일이 열화를 키운다' 는 결론을 인용해도 되나?"
이 논문 안에서는 균질 대조 · 여러 실현 비교가 없어 보이지 않았다 (§10 ⑨).  인용한다면 '저자 주장 · 비교 없음' 을 붙인다.

### Q6 · 2026-12-21 · "계면이 깨지면 반응이 막힌다는 모델 꼴이 맞나?"
이 논문 꼴 (전위 도약 × (1 − D)) 은 D 가 몇 % 만 넘어도 과전압 부호가 바뀌어 반응이 거꾸로 갈 수 있다 [카드 산술 · §10 ④].  막힘을 나타내려면 i₀ (실접촉 면적) 를 깎는 쪽 (taghikhani2025) 이 자연스럽다.

### Q7 · 2026-12-21 · "우리가 DEM 구조로 SE 성질 무작위장을 만든다면 무엇을 조심하나?"
경험 공분산의 음의 골 · 첫 0 ≈ 반지름 (Fig. 4 [판독]) 을 SE 핵이 못 그린다 → 구조를 직접 쓰거나 hole-effect 핵 · 그리고 빈틈 (공극) 이 장으로 옮기며 사라지지 않게 상별 보존표를 둔다 (§9 ① · §8 단계 0).

### Q8 · 2026-12-21 · "실험 데이터는 쓸 만한가?"
셀 둘 · 20 회에 77–78 % 용량을 잃은 셀이다 [판독 · 카드 산술] · 압력 · 전류 · 적재량이 없어 다른 실험과 나란히 놓을 수 없다 (§3-6).
