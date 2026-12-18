<!-- digest 표준 양식 (paper-level STANDALONE).  본 = singer2022_partitioned_mpm_dem_coupling_kratos.md (MPM–DEM 결합 · 절 꼴) + cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport.md (듀엣 머리 · §0-A 나눔 · §0-1 의도 대조 · 절별 결과 · Q&A).
     원문 = 학회 단편 4 쪽 (EPJ Web of Conferences 340, 09021 (2025) · Powders & Grains 2025 · 쪽 = 인쇄 1–4 = PDF 1–4 · 어긋남 없음) · SI 없음 (본문에 보충 자료 언급 없음 · 코드 저장소 [3] 만 가리킴).
     DFT / DEM 나눔 (1저자 12-18 "dft, dem 잘 분류해서 써줭"): **DFT = 없음** · **DEM = 전부** (2D MPM × 3 주기 3D DEM 셀 · 계층 FE²-꼴 결합).
     값 표지: [인쇄] = 본문 · 식 · 그림 안 인쇄 글자 · [판독] = 그림에서 눈으로 읽은 값 (래스터 · 화소 비 · 방법 병기) · [카드 산술] = 이 카드가 계산 (식 병기) ·
     [카드 추론] = 원문에 말이 없어 카드가 읽은 뜻 · [우리] = COMMON.md · CLAUDE.md 랩 값 (판정 없음) · [미확인] = 본문 4 쪽 전수에 없음.  본문은 글자 층 (PyMuPDF) + 300 dpi 렌더로 전부 읽었다.
     크롭: 도구 그림 5 가운데 그림 2–5 는 두 단 · 머리글을 삼켜 손으로 다시 잘랐다 (4) · 식 5 · 본문 17 (손) · 전부 눈으로 확인 (`viewed: true`). -->
# 2D MPM 물질점마다 3 주기 DEM 셀 (구 · 응집 결합) 을 하나씩 달아 응력을 '계산으로 균질화' (CHCL) 하는 이중 척도 MPM×DEM — 두 척도 모두 관성 (동적) 을 남기고, Δt^MPM = Σδt · δt ≤ Δt^MPM/Q_n · Δt^MPM = Q_h d_min/|ḣ_p|_sup 의 시간 걸음 맞춤 + 셀 응력 요동을 마지막 Q_σ 구간 선형 회귀로 골라 돌려줌 — 높이 2.4 m 응집 기둥 붕괴 (눈 같은 보정 · d 370 µm · 550 kg/m³) 에서 경사 전단띠 두 줄에 변형률 속도 · 결합 파괴 D 집중 · 셀 최소 치수가 입경에 닿으면 계산 멈춤 — 수치 검증 · 계산 비용 · 매개변수 값 0 (학회 4 쪽)

> slug `quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse` · DOI `10.1051/epjconf/202534009021` · type `MPM×DEM (hierarchical double-scale · FE²-type · 2D explicit MPM (MUSL · FLIP-PIC blend · cubic B-spline) + 3D tri-periodic DEM cells (rigid spheres · visco-damped frictional contact + elastic-fragile bonds) · Love–Weber + kinetic stress · computationally homogenized constitutive law (CHCL) · dynamic at both scales · cohesive granular column collapse · snow-like · no SI)` · PDF `E1_main.pdf` (= `epjconf_PnG2025_09021.pdf` · 같은 md5 · 4 쪽 · 본문만) · digested 2026-12-18 · status ✅
>
> **원제**: *Exploring inertial effects in the flow of granular media: double-scale approach MPM×DEM* (p.1)
> **저자 · 소속 (p.1)**: Viet Anh Quach¹ · Olivier Ozenda² · Guillaume Chambon² · Gaël Combe¹˒* · Vincent Richefeu¹˒** — ¹ Univ. Grenoble Alpes, CNRS, Grenoble INP, **3SR** · ² Univ. Grenoble Alpes, CNRS, INRAE, IRD, Grenoble INP, **IGE** (교신 * Combe · ** Richefeu) [인쇄 p.1]
> **서지**: *EPJ Web of Conferences* **340**, 09021 (2025) · *Powders & Grains 2025* (학회 논문 · 4 쪽) · © 저자 · EDP Sciences · CC BY 4.0 [인쇄 p.1 꼬리] · 연구비 ANR MiMESis-3D (ANR-19-CE01-0009) [인쇄 p.4]
> **코드**: 저자 자체 코드 *MPM×DEM* — 참고문헌 [3] `github.com/richefeu/mpmxdem` (2025) [인쇄 p.4] · DEM 쪽 원조 계열 = 같은 그룹 Richefeu 의 Rockable 계열 (`sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` §코드 언급 · 이 논문은 이름을 안 댄다 [카드 추론])
> **MPM 축 이웃 (링크만)**: [`singer2022_partitioned_mpm_dem_coupling_kratos`](singer2022_partitioned_mpm_dem_coupling_kratos.md) (분할 결합 · 공유 경계) · [`nezamabadi2022_mpm_cd_plastic_particle_compaction`](nezamabadi2022_mpm_cd_plastic_particle_compaction.md) (입자별 MPM + CD) · [`nguyen2017_mpm_bpm_deformable_particle_compaction`](nguyen2017_mpm_bpm_deformable_particle_compaction.md) (같은 EPJ WoC 학회 단편 꼴) · [`sulsky1994_mpm_particle_method_history_dependent_materials`](sulsky1994_mpm_particle_method_history_dependent_materials.md) (원문 ref [1]) · [`steffen2008_mpm_implementation_choices_gimp_bspline_boundary`](steffen2008_mpm_implementation_choices_gimp_bspline_boundary.md) (B-spline ↔ GIMP) · [`pycompact2025_dem_mpfem_workflow`](pycompact2025_dem_mpfem_workflow.md) (DEM → 연속체 인계 · 한 방향)
> **그림 · 크롭**: `litdb/figures/quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse/` 27 장 (그림 5 — 2–5 손으로 다시 자름 · 식 5 · 본문 17 · 그 가운데 1 장은 두 단 이어 붙임) · 전부 눈으로 확인.

---

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: Grenoble 3SR · IGE 그룹이 **2D 명시 MPM** (MUSL · FLIP–PIC 섞기 · 3 차 B-spline) 의 물질점마다 **3D 3 주기 DEM 셀** (강체 구 · 점성 감쇠 마찰 접촉 + 탄성-취성 결합) 을 하나씩 달고, 매 MPM 걸음에 셀을 ḣ = ∇v·h 로 아핀 변형시켜 **Love–Weber (+ 운동) 응력**을 돌려받는 계층 결합 (CHCL) 을 만들었다 — 새로운 점은 **두 척도 모두 동적** (MPM 관성 + DEM 관성) 이라서 생기는 **시간 걸음 세 조건 (식 3 · 4)** 과 **셀 응력 요동을 어떻게 한 값으로 줄이나 (마지막 Q_σ 구간 선형 회귀 · 그림 3)** 이고, 예제는 2.4 m 응집 기둥 붕괴 하나 (정성 대조만) 다.

**우리에게 한 줄**: 압밀 (준정적 · 300 MPa 급) 과 체제가 다르고 (중력 붕괴 · 지구물리 흐름 · 눈) 값은 하나도 안 옮긴다 — 가져올 것은 **"DEM 셀이 너무 일그러지면 (최소 치수 ≈ 입경) CHCL 이 대표성을 잃어 계산을 멈췄다"** 는 한계 문장 (p.3) 과 **DEM → MPM 응력 전달을 '셀 하나 = 물질점 하나' 로 하는 계층 꼴의 비용 구조** (우리 후보 B · A′ 와 다른 제 3 의 길 · 우리 계획에는 없음) 정도다.

### 0-A. ★ DFT / DEM 나눔 (1저자 요청)

| 축 | 이 논문에 있나 | 내용 | 표지 · 쪽 |
|---|---|---|---|
| **DFT** (전자 구조 · 원자 계산) | **없음** | 원자 · 전자 계산 0 회 · 재료는 '눈 같은 (snow-like)' 응집 입자뿐 | 원문 낱말 셈 (DFT · first-principles · ab initio 0 회) |
| **DEM** (입자 계산) | **전부** (MPM 과 짝) | 3D 3 주기 셀 · 강체 구 · 점성 감쇠 마찰 접촉 + 탄성-취성 결합 (Couture 2020 박사논문 [6] 의 단순판 · 결합 손상 뺌) · 상태 변수 Ψ_c · Ψ_b · 결합 항복면 · 힘 식은 **안 적음** | [인쇄] p.2 · 그림 1 |
| MPM (연속체) | 있음 (거시 해) | 2D · 명시 · MUSL · FLIP–PIC · 3 차 B-spline · 경계 = DEM 꼴 접촉 (물질점 = 원판) · Gracia 외 2019 [2] 알고리즘 | [인쇄] p.1 · 식 (1) |

→ DFT 표 (`comparison_vs_ours.md` · `INDEX.md`) 에는 넣지 않는다 · DEM 표 (`INDEX_DEM.md` MPM · 연속체 절 · `comparison_vs_ours_DEM.md` §C) 에만.

## 0-1. ★ 고른 의도 대조

1저자 업로드 (E1 · 후보 표 행 없음 · 12-18 직접 업로드) · 요청 = "DFT / DEM 잘 분류해서" · 관례상 [DEM 우선] 이 묶음의 네 항목 (CURATOR_BRIEF 2-5) 을 의도로 본다.

| 의도 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT / DEM 나눠 쓰기 | **채움** | §0-A — DFT 0 · DEM 전부 |
| (i) DEM (단단한 구 · 점접촉) 의 한계를 말한 문장 | **일부** | 단단한 구 자체의 한계는 안 말함 · 대신 **셀 일그러짐 한계**: *"the simulations were stopped once the smallest cell dimensions approached the grain size … since the mechanical response provided by the CHCL was no longer representative"* (p.3 · `txt_p3_cell_distortion_stop.png`) · 연속체 쪽: *"Traditional continuum approaches struggle to capture these effects accurately"* (p.1) |
| (ii) 입자 소성 · 큰 변형을 넣기 어려운 이유와 우회 · 비용 | **없음** (입자 소성) / **일부** (큰 변형) | 입자는 강체 구 (모양 불변) · 거시 큰 변형은 MPM 이 맡는다 (격자 고정 · 물질점 이동) · 셀의 큰 전단 일그러짐은 미래 과제 *"modular transformation techniques"* (p.4) · 계산 비용 숫자 **0** [미확인] |
| (iii) 2D / 3D 와 전이에 대한 말 | **일부** | 거시 MPM = **2D** (p.1) · DEM 셀 = **3 주기 (3D · 구 · h 9 자유도)** (p.1–2) — 2D 속도 기울기를 3D 셀에 어떻게 거는지 (면 밖 성분) 는 안 적음 [미확인] · 2D → 3D 전이 말 없음 |
| (iv) 압력을 뺄 때의 거동 | **없음** | 하중 · 제하 장면 없음 (자중 안정 → 붕괴) |

## 1. 한 줄 요약

물질점 하나 = 3 주기 DEM 셀 하나로 구성식을 그 자리에서 계산하는 MPM×DEM 에 **관성을 두 척도 모두 남기고**, 이를 위해 시간 걸음 세 조건과 응력 회귀 규칙을 넣은 학회 단편 — 응집 기둥 붕괴에서 경사 전단띠 · 결합 파괴 집중 · 위쪽 준강체 · 대칭 깨짐을 정성으로 보였다.

## 2. 메타

| 항목 | 값 | 표지 |
|---|---|---|
| 종류 | 학회 논문 (Powders & Grains 2025) · 4 쪽 · 방법 + 예제 하나 | [인쇄] |
| 거시 해 | MPM · 2D · 명시 · MUSL · FLIP–PIC (가중치 손잡이 · 값 없음) · 3 차 B-spline (GIMP 대신 · 격자 넘김 불안정 줄임) | [인쇄] p.1 |
| 미시 해 | DEM · 3D · 3 주기 셀 · 강체 구 · 결합 + 마찰 접촉 · 점성 감쇠 | [인쇄] p.2 |
| 결합 | 계층 (물질점마다 셀) · 두 방향 (MPM → 셀: ḣ · 셀 → MPM: σ_p) · 밀도 = 셀 부피 \|det h_p\| 따라 바뀜 | [인쇄] p.2 · 그림 2 |
| 예제 | 응집 기둥 붕괴 · 높이 2.4 m · 평균 입경 370 µm · 밀도 550 kg/m³ (입자 밀도인지 겉보기인지 안 적음) · 자중 안정 뒤 붕괴 | [인쇄] p.3 |
| 숫자로 안 적힌 것 | 물질점 수 · 격자 간격 · 셀당 입자 수 · k_n · k_s · μ · 결합 세기 (f_n⁰ · f_s⁰) · 감쇠 · Q_t · Q_n · Q_h · Q_σ · FLIP 비 · 기둥 폭 · 계산 시간 | [미확인] |
| 검증 | 해석해 · 수렴 · 실험 정량 대조 **없음** · Gans [7] 실험 · Abramian 외 [8] 연속 · 이산 계산과 *흐름 꼴이 비슷하다* (정성) | [인쇄] p.3 |

## 3. 방법 ★ (식 · 알고리즘)

### 3-1. MPM (거시 · p.1 · 식 (1) · `eq_01_mpm_weak_momentum.png` · `txt_p1_mpm_2d_gracia.png` · `txt_p1_mpm_musl_flip_bspline.png` · `txt_p1_mpm_boundary_stability.png`)

- 식 (1) 운동량 약형: ∫_Ω (ρ dv/dt · w*) dΩ = ∫_Ω (−ρσ : ∇w* + ρg · w*) dΩ [인쇄] — ⚠ 우변 첫 항에 ρ 가 곱해져 있다 (보통 꼴은 −σ : ∇w*) — σ 를 비응력 (단위 질량당) 으로 쓴 것인지 오타인지 원문이 안 밝힘 [카드 추론 · 원문 문제 §10-1].
- 시간 적분 **MUSL** (Modified Update Stress Last) · *"chosen for its stability over standard methods"* · 수치 소산 = **FLIP–PIC 섞기** (가중치 손잡이 · 값 [미확인]) · 격자 넘김 불안정 → **3 차 B-spline** (GIMP 대신) [인쇄].
- 경계: 강체 벽 ↔ 물질점 (원판으로 봄) 을 **DEM 꼴 탄성 · 마찰 접촉**으로 · 그 힘은 MPM 의 외부 경계력 [인쇄].
- 안정: 임계 걸음 = CFL · 물질점 겹침 · 강체 상호작용 여러 기준의 최소 [인쇄] (식 없음).

### 3-2. DEM 셀 (미시 · p.1–2 · 그림 1 · `fig_1.png` · `txt_p2_periodic_cell_h.png` · `txt_p2_interaction_law.png`)

- 3 주기 경계 → 가장자리 효과 최소 · 셀 = 행렬 **h** (세 벡터 · 9 자유도) — Allen & Tildesley [4] (MD) · Radjaï & Voivret [5] (라그랑주 입자) 꼴 [인쇄].
- MPM 이 준 변형 증분을 **아핀 변위장**으로 셀 입자에 건다 — *"unlike previous rigid boundary condition implementations"* (p.4 · `txt_p4_conclusion_novelty.png`) [인쇄].
- 상호작용 (Couture 2020 박사논문 [6] 의 단순판 · **결합 손상 뺌**): 점성 감쇠 마찰 접촉 + 탄성-취성 결합 · 상태 변수 Ψ_c (접촉) · Ψ_b (결합) 가 법선 · 접선 강성에 들어감 · 법선 = 탄성 + 점성 + 결합 · 접선 = Coulomb 마찰 + 결합 전단 · 결합 파괴 = 항복 함수 · 파괴 뒤에도 접촉 · 마찰은 남음 · **식은 *"For brevity … not detailed here"*** [인쇄 p.2].
- 그림 1 (힘 법칙 · 점성 뺀 그림 · 가중치 w_c = w_b = 1/2 [인쇄 캡션]) 판독 [판독 · 그림 안 기호를 300 dpi 크롭에서 읽음]:
  - (a) 법선: 접촉 반발 기울기 w^c k_n (검은 파선) + 결합 기울기 w^b k_n (빨강 파선 · u_n⁰ 를 상쇄) → 합 (파랑) 기울기 k_n · 인장 쪽에서 결합 끊김 (×) ;
  - (b)(c) 접선: 합 기울기 k_s · w^c k_s = w^b k_s · 마찰 상한 ±μ\|f_n\| · 결합 파괴 f_s^rupt 에서 힘이 뛴다 (파란 화살 파선) ;
  - 아래: (f_n, f_s) 평면에서 결합 항복면 Υ = 0 (빨강 · 왼쪽 꼭짓점 −f_n⁰ · 세로축 ±f_s⁰ 를 지나는 포물선꼴) + 마찰 원뿔 (검정 두 직선) · Υ < 0 안쪽 · Υ > 0 바깥.

### 3-3. 척도 사이 (p.2 · 식 (2)–(4) · 그림 2 · 3 · `fig_2.png` · `fig_3.png` · `eq_02_love_weber_kinetic_stress.png` · `eq_03_dem_timestep_qt_qn.png` · `eq_04_mpm_timestep_qh_defs.png` · `txt_p2_sec3_dt_sum.png` · `txt_p2_rate_density.png` · `txt_p2_stress_regression.png` · `txt_p2_stress_not_static.png`)

| 요소 | 원문 | 표지 |
|---|---|---|
| 질의 | 각 Δt^MPM 마다 셀을 속도 ḣ 로 변형 · CHCL 응력 회수 · **Δt^MPM = Σ δt** | [인쇄] p.2 |
| 셀 속도 | 그림 2: **ḣ = ∇v · h** (Δt 동안) · 캡션은 *"queried by ∇u"* (∇u ↔ ∇v 표기 어긋남 §10-3) | [인쇄 그림 안 글자] |
| 응력 식 (2) | σ_p = −1/\|det h_p\| ( Σ_k f_k ⊗ ℓ_k + Σ_n m_n ṙ_n ⊗ ṙ_n ) · 첫 항 Love–Weber · 둘째 항 운동 (아주 빠른 변형에서 커짐) | [인쇄] |
| 밀도 | 물질점 밀도가 셀 부피 \|det h_p\| 따라 바뀜 (물리 일관) | [인쇄] |
| 식 (3) | δt = Q_t π √(k_n / m_min) 그리고 δt ≤ Δt^MPM / Q_n — **인쇄된 꼴은 차원이 s⁻¹** (π√(k/m) = 각진동수) · 보통 꼴 δt ∝ √(m_min / k_n) [카드 산술 · 원문 문제 §10-2] | [인쇄] |
| 식 (4) | Δt^MPM = Q_h d_min / \|ḣ_p\|_sup · \|ḣ_p\|_sup = 셀 속도 성분 절댓값 최대 → **한 MPM 걸음에 셀이 d_min 의 Q_h 배 넘게 안 움직이게** (d_min = 최소 입경으로 읽힘 · 정의 안 적음 [카드 추론]) | [인쇄] |
| 응력 고르기 | 빠른 하중에서 셀 응력이 크게 요동 → **마지막 Q_σ Δt^MPM 구간 선형 회귀**의 끝값 (그림 3 빨강 원) 을 돌려줌 · *"not statically stabilized"* · 걸음 안 동역학 일부 잃음 · 예제에선 하중이 느려 (발사체 충격 같지 않아) 응력이 빨리 안정 | [인쇄] p.2 |
| 그림 3 | 검은 점 = 순간 DEM 응력 (δt 간격) · 빨강 선 = 마지막 Q_σΔt^MPM 회귀 · 빨강 원 = 돌려주는 값 · **파랑 원 = 마지막 순간 값 (캡션 설명 없음)** — 회귀 값이 마지막 순간 값보다 위 | [판독] |

### 3-4. ★ 입자 처리 · DEM 한계 · 소성 · 차원 · 탈압 (CURATOR_BRIEF 2-5)

- (i) DEM 한계: 점접촉 · 강체 구 자체를 한계로 말하지 않는다 · 한계는 **셀 일그러짐** (최소 치수 ≈ 입경 → 멈춤 · p.3) 과 **향후 다분산 · 비구형 · 느슨한 미세구조가 수치 안정을 해칠 수 있음** (p.4 · `txt_p4_future_work.png`) [인쇄].
- (ii) 소성: 입자 소성 없음 · 거시 '연화' 는 **결합 파괴의 누적** (D) 으로 나온다 — *"the model effectively captures the macroscopic softening behavior of the material through the progressive damage of its microstructure"* (p.3 · `txt_p3_shear_bands.png`) [인쇄].
- (iii) 차원: 2D 거시 × 3D 미시 · 면 밖 처리 [미확인].
- (iv) 탈압: 없음.
- 비용: 물질점마다 셀 하나 → 셀 수 = 물질점 수 · 숫자 [미확인] · 걸음 조건 셋이 모두 걸려 비용이 크다는 것은 [카드 추론].

## 4. 결과 — 절별 · 그림별 (원문 순서 · 짧은 논문이라 전부)

### 4-1. §1 Introduction (p.1 · `txt_p1_intro_inertial_novelty.png`)
응집 입자 (산사태 · 눈사태 · 분말 취급) 의 거동은 접촉 변화 · 결합 파괴 · 미세구조 변화로 복잡 · 연속체는 어렵다 · 새로움 = **거시 MPM 과 미시 DEM 둘 다 관성** · CHCL 을 계산과 함께 만든다 · *"Incorporating rate dependency into this law would further enhance its effectiveness"* (속도 의존은 아직 아님) [인쇄].

### 4-2. §2 Methodology (p.1–2) — §3-1 · §3-2 에 다 적음.

### 4-3. §3 Communication across scales (p.2–3) — §3-3 표.

### 4-4. §4 기둥 붕괴 (p.3 · 그림 4 · `fig_4.png` · `txt_p3_column_setup.png` · `txt_p3_cell_distortion_stop.png`)
- 조건 [인쇄]: 높이 2.4 m · 눈 같은 거동에 보정 · 평균 입경 370 µm · 밀도 550 kg/m³ · 자중 안정 뒤 붕괴 시작.
- 기둥 폭 ≈ 0.8 m [판독 · 그림 4 t = 0.05 s 칸 화소 비 폭/높이 ≈ 61/181 ≈ 0.34 → 0.34 × 2.4 m · 그림 5 첫 칸도 80/237 ≈ 0.34 · ±10 %] — 원문 폭 [미확인].
- 그림 4 (속도 크기 · 칸마다 색 눈금이 다름 [인쇄 그림 안 글자]):

| t | 색 눈금 ‖v‖ (m/s) | 셀 (위 · 아래 = 전단띠) | 표지 |
|---|---|---|---|
| 0.05 s | 0.34 – 0.54 | 둘 다 거의 그대로 · 파란 (결합) 관 많음 | [인쇄] · [판독] |
| 0.25 s | 2.04 – 2.07 | 아래 셀 기울며 납작 · 검은 (마찰) 관 늘어남 | [인쇄] · [판독] |
| 0.45 s | 3.01 – 3.19 | 아래 셀 얇게 늘어남 · 위 셀 검은 관 늘어남 | [인쇄] · [판독] |
| 0.65 s | 2.53 – 3.52 | 위 셀 납작 (주로 눌림) · 아래 셀 아주 얇은 띠 | [인쇄] · [판독] |

  - ⚠ 색 눈금 끝값은 **장의 최소 · 최대가 아니다** — t = 0.05 s 바닥 모서리는 거의 정지일 텐데 눈금 최소가 0.34 · t = 0.25 s 눈금 폭 0.03 m/s 로 거의 한 색 [카드 추론] → 속도 숫자로 쓰지 않는다.
  - 자유 낙하 대비 [카드 산술]: g t = 9.81 × 0.05 = 0.49 m/s (눈금 위 끝 0.54) · × 0.25 = 2.45 (2.07) · × 0.45 = 4.41 (3.19) · × 0.65 = 6.38 (3.52) — 초기 위쪽은 자유 낙하에 가깝고 뒤로 갈수록 크게 느림 (눈금 끝이 최대라는 가정 아래 · [카드 추론]).
- 셀: 전단띠 셀은 *"extreme distortion"* · 위 셀은 *"primarily flattens"* · 결합 수가 전단띠 셀에서 훨씬 빨리 줆 · 셀 변형이 기둥 전체 꼴과 오래 일관 (물질점 꼴 사이 틈 없음 · 그림 안 보임 *"not shown"*) → 정확도 지표인데 셀이 일그러질수록 나빠짐 → **최소 셀 치수 ≈ 입경에서 멈춤 · 덩어리가 다 서기 전** [인쇄].

### 4-5. 그림 5 · 식 (5)(6) (p.3–4 · `fig_5.png` · `eq_05_06_strain_rate_damage.png` · `txt_p3_shear_bands.png`)
- 식 (5) ε̇_q = √((∇v_xx − ∇v_yy)² + (∇v_xy + ∇v_yx)²) · 식 (6) D(t) = 1 − N_b(t)/N_b(0) (N_b = 결합 수 · *물질점 셀 안* 으로 읽힘 [카드 추론]) [인쇄].
- 색 눈금 [인쇄 그림 안 글자]: \|ε̇_q\| (s⁻¹) = 0.0052–3.7 (0.05 s) · 0.0027–13.8 (0.25 s) · 0.01–23.0 (0.45 s) · 0.086–30.0 (0.65 s) · D = 0.0–1.0 (공통).
- 판독 [판독 · 300 dpi 크롭 색 보기]: 0.05 s 바닥 양 모서리에서 안쪽 위로 휘는 띠 (ε̇_q) · D 거의 0 · 0.25 s 바닥 가운데 아치 (⋀ 꼴) 두 가지 · D 0.5–1 바닥 쪽 · 0.45 s 퍼진 발 아래쪽에 D ≈ 1 넓은 층 · 위쪽 덩어리 D 낮음 · 0.65 s 전체가 납작 · 위 두 모서리 남음 · 가운데 위로 D 높은 띠.
- 해석 [인쇄]: 두 경사 영역에 변형 · 손상 집중 = 전단띠 · 미세구조 손상으로 거시 연화 · 위쪽 초기 준강체 · t = 0.65 에 퍼지지만 두 위 모서리 구별됨 · Gans [7] 실험 · [8] 연속 · 이산 계산과 흐름 꼴 같음 (정성).

### 4-6. §5 Conclusion (p.3–4 · `txt_p3_conclusion_goal.png` · `txt_p4_conclusion_novelty.png` · `txt_p4_future_work.png`)
기반 논문 · 목표 = 흔히 넘어가는 구현 난점 · 자체 코드 · 3 주기 셀 + 아핀 변위 (강체 벽 구현과 다름) · 두 척도 관성 (FEM×DEM 은 거시 관성을 흔히 무시) · 안정 조건 · 걸음 비 조정 · *"Benchmark simulations … validated the method"* · 기둥 **바닥**에 변형 · 손상 집중 · 셀 미세구조의 독립 진화 → **자발 대칭 깨짐** · 향후: 다분산 · 비구형 · 느슨한 미세구조 (안정 문제 가능) · MPM 격자 크기 의존 · 큰 전단에서 셀 일그러짐 (modular transformation) [인쇄].

## 5. Figure set ★ (5 개 전부 + 식 5 · 본문 17)

| 그림 | 쪽 | 내용 | 파일 |
|---|---|---|---|
| Fig. 1 | p.2 | 결합 + 접촉 힘 법칙 (법선 · 접선 둘 · 항복면) | `fig_1.png` |
| Fig. 2 | p.2 | 물질점 ↔ 셀 (ḣ = ∇v·h · σ = Σf⊗ℓ / \|det h\|) · 강체 벽 (빨강 띠) | `fig_2.png` (다시 자름) |
| Fig. 3 | p.3 | 응력 회귀 도식 (δt · Q_σΔt^MPM · Δt^MPM) | `fig_3.png` (다시 자름) |
| Fig. 4 | p.3 | 기둥 붕괴 속도장 4 시각 + 두 셀 | `fig_4.png` (다시 자름) |
| Fig. 5 | p.4 | ε̇_q (위) · D (아래) 4 시각 | `fig_5.png` (다시 자름) |
| 식 (1) · (2) · (3) · (4)+정의 · (5)(6) | p.1–3 | §3 | `eq_01_…` – `eq_05_06_…` |

## 6. Post-processing ★

- 응력 = Love–Weber + 운동 항 (식 2) · 회귀로 한 값.
- 거시 지표 = ε̇_q (식 5 · 2D 속도 기울기) · D (식 6 · 결합 수 비).
- 미시 = 셀 그림 (관 지름 = 결합 · 마찰 힘 크기 · 파랑 = 응집 · 검정 = 마찰만 [인쇄 그림 4 캡션]).
- 정량 지표 (도달 거리 · 각 · 에너지 · 시간 곡선) **없음** [미확인].

## 7. 우리 DEM + MPM 대비 → `comparison_vs_ours_DEM.md` §C (2026-12-18 추가 블록)

### 7-1. 비교표 (값 전이 0 · 위치 · 방법만)

| 항목 | 이 논문 | 우리 [우리 · COMMON.md] | 견줄 수 있나 |
|---|---|---|---|
| 재료 | 응집 입자 (눈 같은 · 370 µm · 550 kg/m³) | LPSCl (SE) + NCM (AM) · 진밀도 1.64 g/cm³ (LPSCl · 랩 고정) | ⛔ 다른 재료 · 다른 척도 (µm 대 m) |
| 체제 | 중력 붕괴 · 동적 (관성) | 준정적 압밀 ≈ 300 MPa · 탈압 | ⛔ |
| DEM | 3 주기 셀 · 강체 구 · 결합 + 마찰 | 구 · 탄성-이력 · 18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa | 방법 축만 |
| MPM | 2D 명시 · MUSL · B-spline · 구성식 = 셀 (CHCL) | MLS-MPM (Taichi) · 입자를 해상 · E 1.53 · σ_y 0.30 · ν 0.49 (단위 = 우리 기록) | ⛔ 역할이 반대 (그쪽 MPM = 거시 연속체 · 우리 MPM = 입자 해상) |
| 결합 꼴 | 계층 (물질점마다 셀 · 동시) | 우리 계획 = DEM → MPM 한 번 인계 (scaffold) | 다른 꼴 (§7-2) |

### 7-2. 우리 계획에서의 자리

- 이 논문의 결합은 우리 후보 이름 (D0 · A′-0 · A · A′ · B · C · C′ · M0) 어디에도 바로 맞지 않는다 — 가장 가까운 것은 **후보 M0 (입자를 풀지 않는 균질화 압밀 모델)** 을 '닫힌 꼴 식 (캡 소성 · Heckel)' 대신 **DEM 셀 계산으로 바꾼 꼴** [카드 추론].
- 우리 계 (AM 4–12 배 큰 입자 · SE 무른 입자 · 펠릿 두께 ≈ 입경 수십 배) 는 척도 분리 (셀 ≪ 물질점 ≪ 시료) 가 약하다 — 셀이 대표 체적이 되려면 AM 입자 여럿이 들어가야 하고 그러면 셀이 시료 두께와 비슷해진다 [카드 추론 · 검증 전].
- 쓸 것: ① 셀 일그러짐 멈춤 기준 (최소 셀 치수 ≈ 입경) 을 **"계층 균질화가 어디서 깨지나"** 의 문헌 문장으로 · ② 응력 회귀 (Q_σ) 는 우리 DEM 압밀 출력의 **요동 응력을 한 값으로 줄이는 규칙** 을 결과 전에 적어 두는 일 (단계 0) 의 선례로 · ③ 식 (4) 꼴 (걸음당 셀 변위 ≤ Q_h d_min) 은 우리 MPM 걸음 상한 (입자 해상 · 걸음당 이동 ≤ 격자 칸 분수) 과 같은 생각 [카드 추론].

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나 (이름마다)

| 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (판정 기준 미리) | 응력 회귀 Q_σ (요동 → 한 값) · 멈춤 기준 (셀 최소 치수 ≈ 입경) 을 결과 전에 적는 꼴 | 수치 없음 |
| 단계 1 (3D 장 수 · 메모리) | 없음 | 비용 숫자 0 |
| 단계 2 (2D MPM 준비) | MUSL · FLIP–PIC 섞기 · 3 차 B-spline · 경계 = DEM 꼴 접촉 (물질점 원판) — 2D MPM 구현 선택 목록 | 매개변수 값 · 단위 시험 0 |
| 단계 3–6 | 없음 (압축 · 탈압 장면 없음) | — |
| 단계 7 | 없음 | — |
| 후보 D0 | 결합 + 마찰 구 셀 (결합 손상 뺀 Couture 법칙) — 우리 DEM 과 다른 접촉 꼴 (응집 결합) | 식 없음 |
| 후보 A′-0 | 경계 처리 = 강체 벽 ↔ 물질점을 원판으로 본 DEM 꼴 탄성 · 마찰 접촉 → MPM 외력 (p.1) — 벽 마찰 미끄럼 부품의 한 꼴 | 식 · 계수 0 |
| 후보 A · A′ · B · C · C′ | 없음 | — |
| 후보 M0 | 균질화 구성식을 **닫힌 식 대신 DEM 셀** 로 (CHCL) · 밀도 = 셀 부피 | 압밀 · 캡 · 탈압 없음 |
| U0–U6 | 없음 (단위 시험 0) | — |
| R1–R7 | R6 (입자 형상 변형) **없음** (강체 구) · R4 (탈압) 없음 · R3 (입자 경계 기억) = 셀 안 입자는 기억 · 거시는 아님 | — |
| 결과 전 대조 항목 | 없음 (우리 체제와 겹치는 값 0) | — |

- 랩 기준 (순수 SE 기공률 10–13 % · LPSCl 1.64 g/cm³) 과 나란히 놓을 숫자: **없음**.

## 9. 적용 인사이트 (내 연구에 어떻게)

1. 보고서 MPM 절의 **"DEM 과 MPM 을 잇는 세 꼴"** 문단에 한 줄: 분할 (공유 경계 · Singer 2022) · 인계 (DEM → 연속체 한 번 · PyCompact 2025 · 우리 scaffold) · **계층 (물질점마다 셀 · 이 논문)** — 계층 꼴은 척도 분리가 필요하고 셀이 입경까지 일그러지면 멈춘다 (p.3).
2. 우리 DEM 압밀의 응력 기록이 요동하면 '마지막 구간 회귀값' 같은 규칙을 **결과 전에** 적는다 (이 논문은 Q_σ 값을 안 적었으니 숫자는 우리 것).
3. 계층 꼴을 우리 압밀에 쓰자는 근거로는 **쓰지 않는다** — 체제 · 재료 · 척도 분리가 다르다 (§7-2).

## 10. 원문 안 어긋남 · 오탈자 · 빈 곳 (카드 문제 아님 · 원문 문제)

1. 식 (1) 우변 −ρσ : ∇w* — 응력 항에 ρ 가 곱해짐 (σ 가 비응력이 아니면 차원이 맞지 않음) [카드 산술].
2. 식 (3) δt = Q_t π √(k_n/m_min) — 단위 s⁻¹ · 시간 걸음이 되려면 √(m_min/k_n) [카드 산술].
3. 그림 2 캡션 *"queried by ∇u"* ↔ 그림 안 ḣ = ∇v · h (속도 기울기) [인쇄 둘 다].
4. 식 (4) 아래 정의 줄은 \|ḣ_p\|_sup (점 있음) 로 인쇄 — 글자 층에서는 점이 빠져 보임 (렌더로 확인 · 원문은 맞음).
5. 식 (2) 운동 항 ṙ_n 이 아핀 장을 뺀 '요동 속도' 인지 안 밝힘 · 부호 규약 (ℓ 방향 · 압축 양/음) 안 적음 [미확인].
6. d_min 정의 없음 (최소 입경으로 읽힘 [카드 추론]).
7. 그림 3 파랑 원 — 캡션에 설명 없음.
8. 기둥 폭 · 셀 입자 수 · 모든 계수 · 계산 시간 [미확인] · 밀도 550 kg/m³ 가 입자 밀도인지 겉보기인지 [미확인].
9. 결론 *"validated the method"* ↔ 본문 대조는 정성 (흐름 꼴) 뿐 · 수렴 · 정량 대조 0 [카드 추론 · over-claim 주의].
10. §4 *"two inclined regions"* ↔ 결론 *"at the column base"* — 같은 띠를 달리 부른 것으로 읽힘 (모순 아님 · 표현 차) [카드 추론].
11. 제목 '관성 효과 탐구' ↔ 예제에서 하중이 느려 응력이 빨리 안정 · 운동 항 크기 숫자 0 — 관성 효과의 정량은 이 논문에 없다 [카드 추론].

## 11. 인용 가능 문장 (deck/paper 용 · 원문 그대로)

- *"As a result, the simulations were stopped once the smallest cell dimensions approached the grain size, before the overall mass came to a complete halt, since the mechanical response provided by the CHCL was no longer representative."* (p.3)
- *"Consequently, some dynamic information within a single time step may be lost, but a certain level of dynamics is still preserved at the MPM scale."* (p.2)
- *"This differs from traditional hierarchical methods (e.g., FEM×DEM), where macroscopic computations often ignore inertia."* (p.4)
- *"Further improvements could also address mesh size dependence in MPM and excessive distortions in DEM cells under high shear by employing modular transformation techniques."* (p.4)

## 12. 주의 / 한계 (over-claim 방지)

- 학회 4 쪽 · 계수 · 비용 · 수렴 0 → **방법 서술의 출처로만** 인용 · 성능 · 정확도 주장의 출처로 쓰지 않는다.
- 2D 거시 · 3D 미시 · 면 밖 처리 미기재 → 차원 논의에 근거로 쓰지 않는다.
- 응집 결합 구 (눈 · 흙) — 우리 SE (무른 연성 입자) · AM (단단 · 깨짐) 의 접촉과 다르다 · 절대값 전이 0 건.

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄)

- [2] F. Gracia, P. Villard, V. Richefeu, *Comparison of two numerical approaches (dem and mpm) applied to unsteady flow*, Comput. Part. Mech. 6, 591 (2019) — 같은 흐름을 DEM · MPM 으로 따로 푼 대조 (MPM 알고리즘 원전) · litdb 없음.
- [5] F. Radjaï, C. Voivret, in *Discrete-element modeling of granular materials*, ed. F. Radjaï, F. Dubois (Wiley-Iste, London, 2011), pp. 181–198 — 주기 셀 h 의 라그랑주 판 · litdb 없음.
- [6] C.B. Couture, Ph.D. thesis, Université Grenoble Alpes (2020) — 결합 + 마찰 힘 법칙 원전 (식이 여기 있음) · litdb 없음.
- [8] A. Abramian, L. Staron, P.Y. Lagrée, *The slumping of a cohesive granular column: Continuum and discrete modeling*, J. Rheol. 64, 1227 (2020) — 같은 문제의 연속 · 이산 대조 · litdb 없음.

## [미확인] 목록

- 모든 계수 (k_n · k_s · μ · 결합 세기 · 감쇠 · Q_t · Q_n · Q_h · Q_σ · FLIP 비) · 물질점 수 · 격자 간격 · 셀당 입자 수 · 계산 시간
- 기둥 폭 (≈ 0.8 m [판독] 만) · 밀도 550 kg/m³ 의 정의
- 2D 속도 기울기를 3D 셀에 거는 면 밖 처리
- 식 (2) 부호 규약 · 운동 항의 속도 정의 · 힘 법칙 식 (Couture [6] 에 있다고만)

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-18)

- 4 쪽 전부 글자 층 + 300 dpi 렌더로 읽음 · 식 (1)–(6) 렌더로 확인 (글자 층은 근호 · 분수 · 점을 잃음 — 식 (3) 근호 안 순서 · 식 (4) 점은 렌더 기준).
- [판독] 값 (기둥 폭 비 · 그림 1 · 4 · 5 서술) 두 번 확인: 첫 판독 = 쪽 렌더 110 dpi · 둘째 = 300 dpi 크롭.
- 쪽 번호 = 인쇄 1–4 = PDF 1–4 (어긋남 없음) · 업로드 두 파일 (E1_main · epjconf_PnG2025_09021) md5 같음.
- SI 누락 없음 (원문에 보충 자료 언급 없음 · 코드 저장소만).

## 🔗 관련 카드

- `singer2022_partitioned_mpm_dem_coupling_kratos` — 분할 결합 (공유 경계) ↔ 이 논문 계층 결합 (물질점마다 셀).
- `nezamabadi2022_mpm_cd_plastic_particle_compaction` · `nguyen2017_mpm_bpm_deformable_particle_compaction` — 입자를 MPM 으로 해상 (우리 쪽 꼴) ↔ 이 논문은 MPM 이 거시 연속체.
- `sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` — 같은 3SR 그룹 (Richefeu) DEM 코드 계열 언급.
- `sulsky1994_mpm_particle_method_history_dependent_materials` (원문 ref [1]) · `steffen2008_mpm_implementation_choices_gimp_bspline_boundary` (B-spline ↔ GIMP 선택).

## 🗨️ Q&A 로그

- **Q. 이 논문의 MPM 은 우리 MPM 과 같은 역할인가?** — 아니다. 여기 MPM 은 2D 거시 연속체 (물질점 하나가 m 급 덩어리 · 구성식은 DEM 셀) · 우리 MPM 은 입자를 직접 해상한다 (§7-1).
- **Q. 관성 효과를 정량으로 보였나?** — 아니다. 예제는 하중이 느려 셀 응력이 빨리 안정됐고 운동 항 크기 · 속도 의존 숫자는 없다 (p.2 · §10-11).
- **Q. DEM 의 한계로 인용할 문장이 있나?** — 단단한 구의 한계는 없다 · 계층 균질화의 한계 (셀이 입경까지 일그러지면 대표성 잃음 · p.3) 는 있다 (§11).
- **Q. 압밀 · 탈압에 쓸 값이 있나?** — 없다 (중력 붕괴 · 눈 같은 재료 · 계수 0).
- **Q. 시간 걸음 식을 그대로 써도 되나?** — 식 (3) 은 인쇄 꼴의 차원이 틀려 √(m/k) 로 읽어야 한다 (§10-2) · Q 값은 안 적혀 있다.
- **Q. 2D 결과를 3D 로 옮겨도 되나?** — 원문에 말이 없다 · 거시 2D · 미시 3D 의 면 밖 처리도 안 적혀 있다 (§0-1 iii).
