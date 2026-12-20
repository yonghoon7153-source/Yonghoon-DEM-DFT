<!-- digest 표준 양식 (paper-level STANDALONE).  본 = raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox.md (F2 BattMo · 같은 묶음 소프트웨어 논문 · §0-A 소프트웨어 분류 · 주장 ↔ 증거 표) + quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse.md (듀엣 머리 · 의도 대조 · 절별 결과 · 원문 문제 · Q&A) + tabakovic2026_mechanical_stress_eis_ica_drt_dfn.md (PyBaMM 연속체 카드 · 벡터 경로 판독 원장 §13 꼴).
     원문 = J. Open Source Softw. (JOSS) 10(116), 7874 · 2025-12-03 게재 · 10 쪽 = 본문 7 쪽 + 참고문헌 3 쪽 (p.8–10) · 쪽 = 인쇄 1–10 = PDF 1–10 (바닥 쪽 번호와 맞춤 확인 · 어긋남 없음) · SI 없음 (JOSS 는 보충 자료를 두지 않는다 · 본문도 SI 를 가리키지 않는다 · 예제 노트북 · 저장소 · 심사 · 보존본은 웹 링크로만 — 열지 않음).
     DFT / DEM 나눔 (1저자 12-18 "dft, dem 잘 분류해서 써줭"): **DFT = 없음** · **DEM = 없음** · 이 논문은 **소프트웨어 논문** (연속체 전지 모델 (PyBaMM) 의 매개변수 추정 · 설계 최적화 도구) — F2 BattMo (N-194) 와 같은 분류 (§0-A).
     값 표지: [인쇄] = 본문 · 그림 안 인쇄 글자 · [판독 벡터] = PDF 벡터 경로 좌표를 눈금 글자 좌표로 환산한 값 (그림 전부 벡터 · 래스터는 JOSS 로고 하나) · [판독 눈] = 그림을 보고 읽은 값 · [카드 산술] = 이 카드가 계산 (식 병기) · [카드 추론] = 원문에 말이 없어 카드가 읽은 뜻 · [우리] = 리포 기록 (판정 없음) · [미확인] = 원문 10 쪽 전수에 없음.
     크롭 34 장: 도구 그림 8 (그대로 · 잘림 없음) + 표 2 (도구가 쪽 전체를 잘라 손으로 다시 자름) + 식 4 (손) + 근거 문단 20 (손) · 전부 원해상도로 열어 봄 (`viewed: true`).
     우리 W · ΔW · σ̄ 수치 (DEM 03) 와 Li₂S 도핑 장벽 · 에너지 값은 싣지 않는다 (위치만). -->

# PyBOP — PyBaMM 전지 모델의 **매개변수 추정 (결정론 최적화 12 종 · 베이즈 표본추출 17 종) · 설계 최적화** 파이썬 패키지 (Simulator · Cost · Problem · Optimiser/Sampler 네 부품) — 합성 자료 SPM 두 매개변수 (음극 입자 확산계수 · 접점 저항) 되찾기 · EIS 주파수 영역 맞춤 · 사후분포 · SPMe 양극 두께 × 활물질 분율로 무게 에너지 밀도 339.2 → 381.9 Wh/kg — Planden · Courtier · Robinson · Khetarpal · Brosa Planella · Howey (JOSS 2025 · 소프트웨어 논문)

> slug `planden2025_pybop_battery_model_parameterisation_design_optimisation` · DOI `10.21105/joss.07874` · type `tool (continuum battery-model software · Python parameter identification + design optimisation on PyBaMM models (equivalent circuit · SPM · SPMe · DFN) · gradient / evolutionary / heuristic optimisers + PINTS MCMC samplers · EIS frequency-domain fitting · synthetic examples only · JOSS software paper · no SI)` · PDF `F1. PyBOP - A Python package for battery model optimisation and parameterisation.pdf` (1저자 업로드 F1 · `litdb/inbox/` · 10 쪽) · digested 2026-12-21 · status ✅
> elements: Li
> methods: parameter estimation, Bayesian inference, MCMC, BFGS, CMA-ES, PSO, Nelder–Mead, EIS, SPM, SPMe, DFN, equivalent circuit
> 작성: 듀엣 litdb-curator 세션 · 2026-12-21 · 1저자 12-18 업로드 F1 (N-193) · 정독 232
> **원제**: *PyBOP: A Python package for battery model optimisation and parameterisation* (p.1)
> **저자 · 소속 (p.1)**: Brady Planden¹* · Nicola E. Courtier¹²* · Martin Robinson³ · Agriya Khetarpal⁴ · Ferran Brosa Planella²⁵ · David A. Howey¹²¶ — ¹ Dept. of Engineering Science, Univ. of Oxford · ² The Faraday Institution · ³ Research Software Engineering Group, Univ. of Oxford · ⁴ Quansight · ⁵ Mathematics Institute, Univ. of Warwick · * 공동 1저자 · ¶ 교신 [인쇄 · `txt_p1_jos_metadata.png`].
> **서지**: *J. Open Source Softw.* **10**(116), **7874** (2025) · DOI 10.21105/joss.07874 · 투고 2025-01-06 · 게재 **2025-12-03** · 편집 Jeff Gostick · 심사 2 명 (GitHub 이름만) · CC BY 4.0 [인쇄 · p.1 옆줄 · 바닥 인용 줄].
> **코드 · 판**: PyBOP (Python) — **카드에 쓴 결과를 만든 PyBOP 판 번호 · 커밋 · 라이선스 이름을 본문이 안 적는다** [미확인] · 'Repository' · 'Archive' · 'Review' · 'example notebooks' 는 링크로만 있다 (p.1 · p.4) — **열지 않았다** (1저자가 주면 판 · 라이선스 · 예제 설정을 대조).
> **연구비 (p.8)**: Faraday Institution Multiscale Modelling (FIRG059) · UKRI Horizon Europe Guarantee (10038031) · EU IntelLiGent (101069765) [인쇄].
> **짝 카드**: [`raynaud2025_battmo_…`](raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox.md) (F2 BattMo · N-194) — BattMo 원문 ref [14] 가 이 PyBOP 이고, BattMo 는 "PyBaMM 의 보정 · 최적화는 외부 패키지 PyBOP" 로 자기 (내장 자동미분 · 수반) 와 대비한다 (F2 카드 §4-3).  같은 PyBaMM 을 쓴 이웃 카드: [`tabakovic2026_…`](tabakovic2026_mechanical_stress_eis_ica_drt_dfn.md).
> **그림 · 크롭**: `litdb/figures/planden2025_pybop_battery_model_parameterisation_design_optimisation/` 34 장 (그림 8 · 표 2 · 식 4 · 문단 20) · 전부 원해상도로 확인 · 그림 2 · 4 · 7 · 8 의 숫자는 벡터 좌표로 두 번 읽음 (§13).

---

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: PyBaMM 으로 만든 전지 모델 (등가회로 · SPM · SPMe · DFN · MSMR) 의 매개변수를 자료에서 찾는 일과 설계 변수를 고르는 일을 **같은 최적화 틀** (Eq. 5 ↔ Eq. 7) 로 묶은 파이썬 패키지의 소개문이다 — 부품은 Simulator (PyBaMM 모델을 만들고 · 이산화하고 · 풀고 · 가능하면 민감도까지) · Cost (오차 · 우도 · 설계 지표 · 가중 합) · Problem · Optimiser/Sampler 넷 (Fig. 1) 이고, 최적화기 12 종 (Table 1 · 기울기 4 · 진화 4 · 휴리스틱 4) 과 PINTS 의 MCMC 표본추출기 17 종 (Table 2) 을 같은 손잡이로 부른다; 시연은 **전부 합성 자료** (같은 모델로 만들고 같은 모델로 맞춤) 다.

**우리에게 한 줄**: 값은 하나도 안 옮긴다 (재료 값은 PyBaMM 예제 매개변수뿐이고 그 집합 이름도 원문에 없다) — 가져올 것은 **절차와 함정**이다: ① STEP4 의 PyBaMM 대조 (`scripts/step4_pybamm_anchor.py` [우리 · `REPORT_TO_COWORK.md:377`]) 를 '맞춘 매개변수와 그 불확도' 까지 넓힐 때 쓸 수 있는 PyBaMM 전용 도구 (BattMo 처럼 모델을 새로 짤 필요가 없다) ② M5 / T8 (P2D 파라미터 export [우리 · `kb/CODES.md:76` · `kb/open_items.md` M5]) 에 **"매개변수 추정값은 모델 구조에 달렸다"** (p.3 · `txt_p3_model_structures_estimates.png`) 를 그대로 옮겨 — 넘기는 값마다 **어느 모델로 맞췄는지 · 사후 구간이 있는지** 를 함께 적게 한다 ③ 비용 지형 그림 (Fig. 2 · 3 · 6) 은 우리 DEM 연화 E_eff · MPM σ_y 맞추기 (단계 4 · 조건 R5 '맞추는 값은 모델마다 하나') 의 **식별성 점검 꼴** 로 쓸 만하다.  단 원문은 **전고체 · 고체 전해질 · 적층압 · 입자 접촉을 한 번도 말하지 않고** (낱말 셈 0 회), **잡음 크기가 본문 (2 mV) 과 그림 (5 mV) 에서 다르다** (§10-1).

### 0-A. ★ DFT / DEM 나눔 (1저자 요청) — 소프트웨어 논문 분류 (F2 BattMo 와 같은 틀)

| 축 | 이 논문에 있나 | 내용 | 표지 · 쪽 |
|---|---|---|---|
| **DFT** (전자 구조 · 원자 계산) | **없음** | 원자 · 전자 계산 0 회 · 재료 이름도 없음 (리튬이온 전지 · 음극 · 양극만) | 원문 낱말 셈 (DFT · first-principles · atom 0 회) [인쇄] |
| **DEM** (입자 계산) | **없음** | 입자 하나하나를 푸는 계산 0 회 · 입자는 SPM/SPMe 의 '대표 구 입자 안 고체 확산' 으로만 (음극 입자 확산계수 = 맞추는 매개변수) | 낱말 셈 (DEM · discrete element · packing · particle contact 0 회) · [인쇄] p.4 |
| **연속체 전지 모델 (소프트웨어)** | **전부** | PyBaMM 모델 위의 매개변수 추정 (결정론 · 베이즈) · 설계 최적화 · EIS 주파수 영역 맞춤 | [인쇄] p.1–8 |

→ **분류 = 소프트웨어 논문 (도구) · DFT 0 · DEM 0.**  F2 BattMo 와 같은 자리: DFT 표 (`INDEX.md` · `comparison_vs_ours.md`) 에는 넣지 않고 (재료 · 원자 값 0), 생성 인덱스 `INDEX_DEM.md` (type `tool …` → DEM · 연속체 · 도구 트랙 · 절 '기타' — BattMo · TauFactor 와 같이) 에 자동으로 들며, `comparison_vs_ours_DEM.md` §F (우리가 아직 못 하는 것 / 흡수할 것) 에 '값 전이 0 · 위치만' 한 블록 [Plan25PyBOP].
→ **소프트웨어 논문 분류 규칙 (F1 · F2 공통으로 굳힘)**: ① 원자 계산 · 원자 값이 있으면 DFT 트랙 (MLIP · MD 도구 = `yoo2026_jet_mlips_…` 처럼 §J 블록) ② 그 밖의 연속체 · 셀 · 미세구조 도구는 type 을 `tool (…)` 로 시작해 DEM · 연속체 트랙 + `comparison_vs_ours_DEM.md` §F ③ 두 트랙 모두 '값 전이 0 · 위치 · 절차만' ④ 판 번호 · 라이선스 · 검증 숫자가 원문에 없으면 [미확인] 으로 적고 링크는 열지 않는다.
→ BattMo 카드 §0-A 끝 줄 ("F1 PyBOP 카드가 정본에 들어오면 이 분류와 맞는지 대조한다") 의 대조 결과: **같다** (DFT 0 · DEM 0 · 도구 · INDEX_DEM · §F).  BattMo 카드는 고치지 않았다 (남의 카드).

## 0-1. ★ 고른 의도 대조

1저자 업로드 (F1 · 후보 표 행 없음 · 12-18 직접 업로드 · F2 BattMo 와 한 묶음) · 요청 = "DFT / DEM 잘 분류해서" · "본문 읽고 sup 누락됐다 싶으면 얘기해줘" · 조정 세션 메모 = "소프트웨어 논문 · F2 에도 쓸 수 있는 분류" · 관례상 [DEM 우선] 묶음의 네 항목 (CURATOR_BRIEF 2-5) 도 본다.

| 의도 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT / DEM 나눠 쓰기 | **채움** | §0-A — DFT 0 · DEM 0 · 연속체 전지 모델 도구 |
| 소프트웨어 분류를 F2 에도 쓰게 | **채움** | §0-A 규칙 네 줄 · F2 BattMo 카드 분류와 대조해 같음 |
| SI 누락 확인 | **채움 (누락 없음)** | JOSS 는 SI 를 두지 않는다 · 본문이 'Supplementary' 를 한 번도 가리키지 않는다 · 예제 설정은 저장소 노트북으로만 (열지 않음 · §[미확인]) |
| (i) DEM (단단한 구 · 점접촉) 의 한계를 말한 문장 | **없음** | DEM 이 원문에 안 나온다 |
| (ii) 입자 소성 · 큰 변형을 넣기 어려운 이유와 우회 · 비용 | **없음** | 역학 모델 0 · 설계 예의 변수는 두께 · 활물질 부피 분율뿐 (p.8) |
| (iii) 2D / 3D 와 전이에 대한 말 | **없음** | 모델 차원 말 0 회 (DFN = '다공 전극 이론 바탕' 한 줄 · p.3) |
| (iv) 압력을 뺄 때의 거동 | **없음** | 압력 · 적층압 · 하중 0 회 |
| (덧) 가리킨 카드의 2 차 인용 | **해당 없음** | litdb 에서 PyBOP 을 인용한 카드는 F2 BattMo (ref [14] 를 '외부 보정 패키지' 로 · 원문 PyBOP 의 자기 설명 p.1 "leverages the open-source PyBaMM package" 와 어긋나지 않음) · 2026-12-21 전수조사: 옛 카드 `dahari2026_calendering_microstructure_rate_data_fused_imaging` L52 · L683 도 PyBOP (v26.10 · ref 30) 을 쓴다 — 둘째 인용 카드. |

## 1. 한 줄 요약

PyBaMM 위에 **최적화 · 표본추출 손잡이**를 얹은 패키지다: 사용자는 모델 · 매개변수 · 실험 절차 (Simulator) 와 맞출 자료 · 비용 (Cost) 을 Problem 으로 묶고, 그것을 Optimiser (점 추정 · 설계) 나 Sampler (사후분포) 에 넘긴다 (Fig. 1); 원문은 SPM 합성 자료에서 음극 입자 확산계수 3.3e-14 m²/s · 접점 저항 10 mΩ 을 BFGS · 12 최적화기 · Haario–Bardenet 표본추출로 되찾는 그림 (Fig. 2–7) 과, SPMe 로 양극 두께 · 활물질 분율을 Nelder–Mead 로 움직여 무게 에너지 밀도를 **339.2 → 381.9 Wh/kg** 로 올린 그림 (Fig. 8) 을 보인다 [인쇄].

## 2. 메타

| 항목 | 값 |
|---|---|
| 종류 | 소프트웨어 논문 (JOSS) · 동료 심사 (심사 2 명 · 편집 1 명) |
| 계산 대상 | PyBaMM 모델 — 등가회로 (Thévenin) · DFN · SPM · SPMe · MSMR (p.3 · p.8) |
| 실험 자료 | **0** — 모든 예가 합성 자료 (p.4) |
| 재료 · 매개변수 집합 | **이름 없음** — "PyBaMM's SPM with contact resistance" (p.4) · "PyBaMM single particle model with electrolyte (SPMe)" (p.8) 뿐 [미확인] |
| 의존 패키지 | PyBaMM [Sulzer 2021] · PINTS [Clerx 2019] · SciPy [Virtanen 2020] · pybamm-eis [Dhoot 2024] · SAlib (**참고문헌 목록에 없음** · §10-5) |
| 곁 도구 | liionpack (팩) · pybamm-eis (EIS) · BPX (매개변수 교환 표준) — "Identified PyBOP parameters are easily exported to other packages" (p.1) |
| 판 · 커밋 · 라이선스 | 원문에 없음 [미확인] |
| 계산 시간 · 하드웨어 | 원문에 없음 [미확인] |

## 3. 방법 ★ (소프트웨어 설계 · 원문이 말한 만큼만)

### 3-1. 네 부품 (p.1–2 · Fig. 1 · `fig_1.png` · `txt_p2_architecture_classes.png` · `txt_p2_sensitivities_hessian_sobol.png`)

| 부품 | 하는 일 | 원문 |
|---|---|---|
| **Simulator** | 모델 예측을 만든다 — `pybop.pybamm.Simulator` 가 PyBaMM 모델을 후보 매개변수 값마다 만들고 · 이산화하고 · 푼다 · **가능하면 민감도 (∂y/∂θ) 를 같이 돌려줘 기울기 최적화를 가능하게** | p.1–2 [인쇄] |
| **Cost** | 후보 값과 풀이 결과로 오차 · 우도 · 설계 지표를 낸다 · 여러 비용을 가중 합 | p.2 |
| **Problem** | Simulator 와 Cost 의 평가를 묶는다 | p.2 |
| **Optimiser / Sampler** | 최적화 (점 추정) 또는 몬테카를로 표본추출 (베이즈) · 결과에 후보 값 · 비용의 기록 | p.2 |
| 식별성 진단 | 수렴 정보 외에 **헤세 근사**와 **SAlib 의 Sobol 표본추출** — 원문에 시연 그림 없음 | p.2 [인쇄] · [미확인] 시연 |

- Fig. 1 의 흐름 [판독 눈]: Problem (초록 틀) 안에 model · model parameters · protocol → Simulator (solve) → Solution, target · cost parameters → Cost (evaluate) → Evaluation → Optimiser/Sampler (run · options) → Result, run 에서 Inputs (= 후보 매개변수 값 · PyBaMM 관례) 가 다시 Simulator 로 돈다.  캡션: *"'inputs' means candidate parameter values being optimised, following PyBaMM conventions"* [인쇄].
- 클래스 이름 표기가 한 곳에서 `pybop.pybamm.Simulator` (p.1–2) · 다른 곳에서 `pybamm.Simulator` (p.2 둘째 문단) 로 다르다 (§10-9).

### 3-2. 모델 일반형 (p.3 · Eq. 1–4 · `eq_01_04_dae_battery_model.png` · `txt_p3_model_structures_estimates.png`)

- 공간 이산화 뒤의 전지 모델 = 미분-대수 방정식계: dx/dt = f(t, x, θ) (1) · 0 = g(t, x, θ) (2) · y(t) = h(t, x, θ) (3) · x(0) = x₀(θ) (4) [인쇄].  x = 상태 · y = 출력 (예: 단자 전압) · θ = 매개변수 · **입력 (전류 등) 은 상태 벡터에 묻어 둔다** [인쇄].
- 모델 계보 (p.3): 등가회로 (Thévenin) · DFN (다공 전극 이론 · Doyle 1993 · Fuller 1994) · 그 축소판 SPM (Brosa Planella 2022 리뷰) · MSMR (Verbrugge 2017).  간단 모델은 BMS 에서 · 물리 모델은 물리 매개변수의 영향을 보려 할 때.
- ★ **원문 핵심 경고 한 문장**: *"However, different model structures will lead to different parameter estimates from the same dataset for parameters-in-common, such as diffusion time or series resistance."* [인쇄 · p.3] — 이 논문 안에서 시연은 없다 (주장만).

### 3-3. 점 추정 = 최적화 (p.4 · Eq. 5 · `eq_05_data_fitting_problem.png` · `txt_p4_cost_and_synthetic_setup.png` · `txt_p2_optimisation_tasks_eq5_eq7.png`)

- min_θ ℒ_(ŷᵢ)(θ) subject to Eq. (1)–(4) (5) · ℒ : θ ↦ [0, ∞) 는 모델 출력 y(t) 와 시각 tᵢ 의 관측 ŷᵢ 의 '맞음' · 기울기 최적화기는 ∂ℒ/∂θ (Jacobian) 로 걸음 크기 · 방향 [인쇄].
- 점 매개변수 추정과 설계는 둘 다 '최적화 과제' 로 부른다 (Eq. 5 ↔ Eq. 7) [인쇄 · p.2].
- 비용 (Fig. 4 범례에 나온 것): Minkowski · Sum Squared Error · Sum Of Power · Root Mean Squared Error · Gaussian Log Likelihood · … Known Sigma · Log Posterior … (두 가지) [인쇄 · 그림 범례] — 각 비용의 식 · Minkowski 차수 p · Sum of Power 지수는 원문에 없다 [미확인].
- **로그 변환**: 두 매개변수의 크기 차 (1e-14 m²/s ↔ 1e-2 Ω) 때문에 탐색 공간을 로그로 바꿔 공통 걸음 크기를 쓴다 → 수렴 개선 [인쇄 · p.5 · `txt_p5_log_transform_bfgs.png`].

### 3-4. 최적화기 12 종 (p.3 · Table 1 · `tab_1.png`)

| 기울기 | 진화 | (메타)휴리스틱 |
|---|---|---|
| AdamW (가중치 감쇠 Adam · PyBOP 자체 구현) | CMA-ES | 입자 떼 (PSO) |
| 경사 하강 (PyBOP 자체 · Cauchy 1847) | xNES | Nelder–Mead |
| SciPy minimize (기울기 · 비기울기 여러 방법 · 예에서는 BFGS) | sNES | 뻐꾸기 탐색 (PyBOP 자체 · Yang & Deb 2009) |
| iRProp−/+ | SciPy 차분 진화 | 담금질 기법 |

[인쇄 · 분류 그대로] — Nelder–Mead 는 결정론 직접 탐색인데 '(메타)휴리스틱' 칸에 있다 (§10-10).

### 3-5. 베이즈 표본추출 17 종 (p.3 · p.7 · Table 2 · Eq. 6 · `tab_2.png` · `eq_06_bayes_rule.png` · `txt_p7_mle_map.png` · `txt_p7_posterior_sampling_haario.png`)

| 기울기 | 적응 | 자르기 (slice) | 그 밖 |
|---|---|---|---|
| Monomial gamma · No-U-turn · Hamiltonian · Relativistic | 지연 거절 적응 · Haario–Bardenet · Haario · Rao–Blackwell | Rank shrinking · Doubling · Stepout | Metropolis-adjusted Langevin · Emcee hammer · Metropolis 무작위 걸음 · 차분 진화 |

- 모두 PINTS 에서 가져와 기본 sampler 클래스로 Problem 에 잇는다 [인쇄 · p.3].
- Bayes: P(θ|D) = P(D|θ)P(θ)/P(D) (6) · 최대 우도 = P(D|θ) 최대 · 최대 사후 (MAP) = P(θ|D) 최대 — 둘 다 Eq. 5 처럼 최적화로 푼다고 적는다 [인쇄 · p.7] (단 Eq. 5 의 ℒ 는 [0, ∞) 로 정의돼 음수 · 큰 양수가 되는 로그 우도와 정의역이 안 맞는다 · §10-11).
- 사후분포 전체는 표본추출로 · 분산 등 모멘트가 불확도 [인쇄 · p.7].  Langevin (MALA) 은 기울기를 쓰는데 '그 밖' 칸에 있다 (§10-10).

### 3-6. EIS 주파수 영역 (p.2 · p.4–5 · `txt_p2_eis_simulator.png` · `txt_p4_eis_pybamm_eis.png` · `txt_p5_eis_no_gradient.png`)

- `pybop.pybamm.EISSimulator` — EIS 정방향 모델을 **이산화 · 선형화**해 성긴 질량 행렬 꼴 + 자동미분 Jacobian 으로 · 결과는 주파수 영역 · 시간 영역과 같은 Cost 클래스를 쓴다 [인쇄].  방법 원전 = pybamm-eis (Dhoot 2024 · GitHub 판 0.1.4) [인쇄].
- **게재 시점에 EIS 시뮬레이터로는 기울기 최적화 · 표본추출이 안 된다** [인쇄 · p.5] → Fig. 3 의 맞춤 방법 (어느 최적화기) 은 원문에 없다 [미확인].
- 시간 · 주파수 영역을 함께 쓰면 매개변수화가 나아질 수 있다고만 적는다 (시연 없음) [인쇄 · p.5].

### 3-7. 설계 최적화 (p.7–8 · Eq. 7 · `eq_07_design_optimisation.png` · `txt_p7_design_metric.png` · `txt_p8_spme_design_setup.png` · `txt_p8_fig8_fixed_rate_nelder_mead.png`)

- min_{θ∈Ω} −ℒ(θ) subject to Eq. (1)–(4) (7) · Ω = 허용 매개변수 집합 · 최대화는 음수 비용 최소화로 [인쇄].
- 지표 예: **무게 에너지 (출력) 밀도 = 방전 에너지 (출력) 적분 / 셀 질량** · 1C 방전 · 주어진 온도에서 [인쇄 · p.7].
- 예: SPMe · 변수 = **양극 두께 · 양극 활물질 부피 분율** · 부피 분율 합 = 1 이라 양극 기공률은 활물질 분율에 묶어 정한다 · 1C 전류는 공칭 용량 매개변수로 최적화하거나 설계마다 매개변수의 함수로 정할 수 있다 [인쇄 · p.8] — **Fig. 8 에 어느 쪽을 썼는지는 왼쪽 그림 ('초기 설계에서 고른 고정 1C') 만 적혀 있고 오른쪽 지형은 [미확인]**.
- 셀 질량에 무엇이 들어가는지 (집전체 · 분리막 · 포장) · Ω 의 경계 · 바인더 · 도전재 분율은 원문에 없다 [미확인].

### 3-8. ★ 입자 처리 · DEM 한계 · 소성 · 차원 · 탈압 (CURATOR_BRIEF 2-5)

- 입자 = SPM/SPMe 의 대표 구 하나 (전극마다) · 맞추는 값 = 그 구 안 Li 확산계수 · 입자 접촉 · 형상 · 크기 분포 말 0 [인쇄 낱말 셈].
- DEM · 소성 · 2D/3D 전이 · 탈압 = 원문에 없음 (§0-1).

## 4. 결과 — 절별 (원문 순서 · 짧은 글이라 전부)

### 4-1. Summary (p.1 · `txt_p1_summary.png`)
- 결정론 · 확률 접근으로 매개변수 추정 · 최적화 · PyBaMM 의 전기화학 · 등가회로 모델 · 같은 접근으로 설계 최적화 · 최적화기 수렴 진단 · 찾은 매개변수는 예측 · 온라인 추정 · 제어 · 설계에 [인쇄].

### 4-2. Statement of need (p.1 · `txt_p1_statement_of_need.png`)
- 객체지향 손잡이 · PyBaMM 으로 모델을 세우고 푼다 · 학생 · 엔지니어 · 연구자 — *"without specialised knowledge of battery modelling, parameter inference, or software development"* [인쇄].
- PINTS · SciPy 연결 + 자체 구현 셋 (AdamW · 경사 하강 · 뻐꾸기 탐색) · liionpack · pybamm-eis · BPX 옆자리 [인쇄].
- 다른 매개변수 추정 도구와의 비교표 · 대조 계산 **없음** [미확인].

### 4-3. Architecture (p.1–3 · Fig. 1 · Table 1 · Table 2) — §3-1 · §3-4 · §3-5 에 다 적음.

### 4-4. Background — Battery models (p.3 · Eq. 1–4) — §3-2.

### 4-5. Examples — Parameterisation (p.4–7 · Fig. 2–7)

**(a) 문제의 어려움 (p.4 · `txt_p4_parameterisation_challenge.png`)**: 매개변수 수 ≫ 측정 가능 수 · 완전한 매개변수화는 여러 자극 · 자료로 부분 집합을 차례로 · 어떤 자극 · 자료에서는 식별성이 나빠 실험 설계 개선 · 불확도 방법이 필요 [인쇄 · 인용 Andersson 2022 · Miguel 2021 · Wang 2022 · Chen 2020 · Chu 2019 · Kirk 2023 · Lu 2021 · Aitio 2020].

**(b) 합성 시간 영역 문제 (p.4 · Fig. 2 · `fig_2.png` · `txt_p4_cost_and_synthetic_setup.png`)**

| 항목 | 값 | 표지 |
|---|---|---|
| 모델 | PyBaMM SPM + 접점 저항 | [인쇄] |
| 참값 | 음극 입자 확산계수 **3.3e-14 m²/s** · 접점 저항 **10 mΩ** (인쇄본에 단위 Ω 글자가 빠져 "10 m ]" 로 찍힘 · Fig. 2 · 7 축은 Ω) | [인쇄] · §10-2 |
| 자극 | 1C 로 SOC 100 → 0 % '한 시간' 방전 + 30 분 휴지 | [인쇄] |
| 실제 방전 길이 | **≈3460 s** 에 하한 **2.80 V** 도달 · 휴지 끝 ≈5260 s (휴지 ≈1800 s ✓) | [판독 벡터] · §10-3 |
| 시작 전압 · OCV | 단자 ≈4.01 V · OCV ≈4.18 V → 휴지 뒤 ≈3.14 V | [판독 벡터] |
| 잡음 | 평균 0 가우스 · **진폭 2 mV** (본문) — Fig. 4 · 7 은 σ ≈5 mV 와만 맞는다 | [인쇄] ↔ §10-1 |
| 자료 점 수 | **266** (Fig. 2 왼쪽 잡음 점 · 범례 점 1 개 뺌) | [판독 벡터 셈] |
| 초기 상태 | 안다고 둠 ("not generally necessary") | [인쇄] |
| 초기 추정 (Fig. 2 ✕) | 접점 저항 **0.0200 Ω** · 확산계수 **9.0e-14 m²/s** (참값의 2 배 · 2.7 배) | [판독 벡터] |
| 비용 지형 (오른쪽) | RMSE · 색 띠 0 → ≈1.3 (단위 없음) · **확산계수 방향으로 길게 열린 골짜기** (접점 저항 ≈0.007–0.013 Ω 에서 확산계수 0.2–1.2e-13 이 모두 가장 낮은 띠) | [판독 눈] · §10-4 |

**(c) EIS 주파수 영역 문제 (p.4–5 · Fig. 3 · `fig_3.png`)**: 모델 = SPM + 이중층 용량 + 접점 저항 · SOC 5 % · RMSE 비용 [인쇄].  Nyquist [판독 눈]: 고주파 절편 Z_re ≈0.010 Ω (= 접점 저항 10 mΩ 과 맞음) · 반원 꼭대기 −Z_im ≈0.022 Ω (Z_re ≈0.037) · 반원 끝 Z_re ≈0.058 Ω · 확산 꼬리가 Z_re ≈0.084 에서 −Z_im ≈0.14 Ω 까지 · 모델 (선) 과 기준 (빈 원) 이 겹침.  비용 지형 [판독 눈]: 색 띠 0.002–0.016 (Ω 로 읽힘) · **참값 둘레에 닫힌 최저 띠** (접점 저항 ≈0.008–0.012 · 확산계수 ≈0.25–0.5e-13) — 시간 영역 (b) 의 열린 골짜기보다 확산계수를 훨씬 좁게 묶는다 [카드 추론 · 원문은 이 차이를 말하지 않는다].  초기 ✕ 위치는 (b) 와 같음 (0.0200 Ω · 9.0e-14) [판독 벡터].

**(d) 비용 함수별 BFGS 수렴 (p.5 · Fig. 4 · `fig_4.png` · `txt_p5_log_transform_bfgs.png`)**: SciPy minimize BFGS · 로그 변환 [인쇄].  시작 → 끝 (평가 수) [판독 벡터 · 점 중심 좌표]:

| 비용 | 시작 | 끝 | 평가 수 |
|---|---|---|---|
| Minkowski | 0.611 | 0.0863 | 50 |
| Sum Squared Error | 0.373 | 0.0074 | 19 |
| Sum Of Power | 0.082 | 0.0007 | 15 |
| RMSE | 0.0375 | 0.0053 | 73 |
| Gaussian Log Likelihood (σ 추정) | +331 | +1018 | 75 |
| … Known Sigma | −6293 | +1017 | 50 |
| Log Posterior … Known Sigma | −6258 | +1046 | 58 |
| Log Posterior … (σ 추정) | −845 | +1050 | 74 |

→ ★ 끝값끼리의 산술 [카드 산술]: RMSE² × N = 0.0053² × 266 = 0.0075 ≈ SSE 끝값 0.0074 ✓ (N = 266 이 맞는 점 수) · **끝 RMSE 5.3 mV = 잡음 σ ≈5.3 mV** (참값에서 잔차 = 잡음).  가우스 로그 우도 끝값 = N[−½ln(2πσ²) − RMSE²/(2σ²)]: σ = 5 mV 로 넣으면 266 × (4.379 − 0.555) = **1017** (그림 1017 ✓) · σ = 2 mV 로 넣으면 266 × (5.295 − 3.47) = **486** (그림과 안 맞음) → 'Known Sigma' 에 쓴 σ 는 5 mV 다 (§10-1).

**(e) 12 최적화기 비교 (p.5–6 · Fig. 5 · 6 · `fig_5.png` · `fig_6.png` · `txt_p5_optimiser_comparison_mse.png` · `txt_p6_performance_depends.png`)**: 같은 모델 · 매개변수 · **MSE** 비용 [인쇄].  [판독 눈]:
- 기울기 넷 (가로축 0–90): SciPyMinimize ≈10 평가 안에 참값 둘레 · AdamW · iRprop− ≈20–30 · 경사 하강은 접점 저항을 먼저 (≈30) · 확산계수를 ≈40 평가에 · 넷 다 참값 (0.010 Ω · 0.33e-13) 에 닿음.
- 진화 넷 (0–250): CMA-ES · xNES · SNES · SciPy 차분 진화 ≈100–150 평가에 참값 둘레로 모임.
- 휴리스틱 넷 (0–250): Nelder–Mead 는 ≈20 평가부터 참값에 붙음 · **PSO · 뻐꾸기 탐색 · 담금질은 250 평가까지 흩어짐** (확산계수 0.2–1.2e-13 전 구간 · 담금질은 접점 저항 하한 0.005 경계에 점들) — 원문은 수렴 여부를 판정하지 않는다.
- Fig. 6 지형 12 칸: 기울기 넷의 출발 ✕ 는 모두 (0.020 Ω · 90f = 9e-14) 인데 **진화 · 휴리스틱 칸의 ✕ 는 칸마다 다른 자리** (CMA-ES ≈(0.0195 · 65f) · XNES ≈(0.019 · 97f) · SNES ≈(0.023 · 68f) · SciPyDE ≈(0.0157 · 57f) · 뻐꾸기 ≈(0.021 · 104f) · 담금질 ≈(0.025 · 118f)) [판독 눈] — 이유 없음 (§10-7).  세로축 눈금이 '20f–120f' (= ×1e-15 · plotly SI 접두어) 로 찍힘.
- 원문 결론 한 줄: *"Optimiser performance depends on the cost landscape, initial guess or prior for each parameter, and the hyperparameters for each problem."* [인쇄 · p.6] — 하이퍼파라미터 값 · 반복 실행 · 씨앗 · 계산 시간은 없다 [미확인].

**(f) 사후분포 (p.7 · Fig. 7 · `fig_7.png`)**: Haario–Bardenet 적응 공분산 표본추출 [인쇄] · 표본 수 · 사슬 수 · 버림 구간 · 사전분포 [미확인].  [판독 벡터 · 막대 무게 평균 · 음영 띠 끝]:

| 매개변수 | 참값 선 (검은 세로선) | 사후 평균 | 음영 '95 %' 구간 | 구간 폭 / 참값 |
|---|---|---|---|---|
| 접점 저항 | 1.000e-2 Ω | 1.004e-2 Ω | [0.987, 1.021]e-2 Ω | 3.4 % [카드 산술] |
| 음극 입자 확산계수 | 3.30e-14 m²/s | 3.36e-14 m²/s | [3.26, 3.47]e-14 m²/s | 6.3 % [카드 산술] |
| 관측 잡음 σ | **5.00e-3 V** | 5.33e-3 V | [4.91, 5.81]e-3 V | — |

→ 세 참값 모두 음영 구간 안 · 확산계수 사후 평균은 참값보다 ≈+1.8 % [카드 산술].  ★ **잡음 칸의 참값 선이 5.0 mV** — 본문 '2 mV' 와 다르다 (§10-1).  시간 영역 지형 (Fig. 2) 의 열린 골짜기와 달리 사후분포의 확산계수 폭은 6 % 로 좁다 — 지형 그림의 색 띠가 거칠어서 생긴 겉보기일 수 있다 [카드 추론].

### 4-6. Examples — Design optimisation (p.7–8 · Fig. 8 · `fig_8.png`)

| 항목 | 값 | 표지 |
|---|---|---|
| 모델 · 탐색 | SPMe · Nelder–Mead | [인쇄] |
| 무게 에너지 밀도 | 초기 **339.2** → 최적 **381.9 Wh/kg** (+12.6 %) | [인쇄 · 그림 범례] · [카드 산술] |
| 초기 설계 (✕) | 양극 두께 ≈**88.8 µm** · 활물질 분율 ≈**0.420** | [판독 벡터] |
| 최적 설계 (+) | 양극 두께 ≈**102.8 µm** (+16 %) · 활물질 분율 ≈**0.429** | [판독 벡터] · [카드 산술] |
| 평가 수 | 회색 점 ≈57 개 (회색 농도 = 순서) | [판독 벡터 셈] |
| 방전 (왼쪽 · 초기 설계에서 고른 고정 1C 전류) | 초기 ≈2950 s 에 하한 ≈2.5 V · 최적 ≈3540 s 에 2.50 V (같은 전류에서 1.20 배 길게 = 용량 +20 % [카드 산술]) · 최적 곡선이 전 구간 ≈+30–60 mV 높음 [판독 눈] | [판독 벡터] |
| 지형 (오른쪽) | 색 띠 ≤50 → ≥350 (단위 없음 · Wh/kg 로 읽힘) · 얇은 전극 (≤ 60 µm) 쪽이 낮고 · ≥350 노란 띠가 두께 ≈85–120 µm × 분율 ≈0.42–0.75 에 걸침 · 최적점은 노란 띠의 **아래 가장자리** (분율 축으로는 거의 안 움직임) | [판독 눈] |

→ 초기 설계가 자기 '1C' 에서 ≈2950 s 로 끝나는 것은 공칭 용량 대비 ≈82 % 만 나온다는 뜻이다 [카드 산술 · 2950/3600] — 초기 설계의 1C 정의 (공칭 용량) 가 원문에 없어 확인 불가 [미확인].
→ 에너지 밀도 +12.6 % 가 용량 +20 % 보다 작은 것은 두꺼운 양극의 질량 증가 때문으로 읽힌다 [카드 추론] — 질량 모델이 원문에 없다.

### 4-7. Acknowledgements · References (p.8–10)
- 연구비 셋 (§머리).  참고문헌 26 개 · 본문 인용 모두 목록에 있음 — **단 본문이 이름을 부른 SAlib 은 목록에 없다** (§10-5).

## 5. Figure set ★ (그림 8 · 표 2 · 식 4 · 문단 20 = 34 장)

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | PyBOP 네 부품과 흐름 (Problem 안 Simulator · Cost → Evaluation → Optimiser/Sampler → Result · Inputs 가 되돌아감) | STEP4 보정 스크립트를 짤 때 '모델 · 자료 · 비용 · 탐색기' 를 나누는 꼴 |
| 2 | SPM 합성 1C 방전 + 휴지 (잡음 점 266) · RMSE 비용 지형 (접점 저항 × 음극 확산계수 · 초기 ✕ · 참값 +) | 1C 방전 한 개로는 확산계수가 덜 묶인다는 (열린 골짜기) 시각 증거 [판독 눈] — 우리 DEM 연화 · MPM σ_y 맞추기 식별성 점검 꼴 |
| 3 | EIS Nyquist (모델 ↔ 기준) · SOC 5 % · RMSE 지형 (닫힌 최저 띠) | 시간 영역보다 EIS 가 확산계수를 좁게 묶는 예 [카드 추론] |
| 4 | BFGS 수렴 · 거리 비용 넷 (왼쪽) · 우도 넷 (오른쪽) | 끝값 산술로 잡음 σ ≈5 mV 확인 (§4-5 d) |
| 5 | 12 최적화기 매개변수 수렴 (위 접점 저항 · 아래 확산계수 · 열 = 기울기 / 진화 / 휴리스틱) | 휴리스틱 셋은 250 평가에도 안 모임 [판독 눈] — 단 1 회 실행 · 하이퍼파라미터 미기재 |
| 6 | 12 최적화기 탐색 자취 (MSE 지형 위) | 진화 · 휴리스틱의 출발 ✕ 가 칸마다 다름 (§10-7) |
| 7 | Haario–Bardenet 사후분포 (접점 저항 · 확산계수 · 관측 잡음) · 음영 95 % 구간 · 검은 선 = 참값 | 잡음 참값 선 5.0 mV (§10-1) · 3.4 % · 6.3 % 폭 |
| 8 | 초기 ↔ 최적 방전 곡선 · 무게 에너지 밀도 지형 (양극 두께 × 활물질 분율 · Nelder–Mead) | 설계 지형 꼴 — 우리 단계 7 결과를 셀 지표로 넘길 때의 한 그림 꼴 (값 전이 0) |
| Table 1 | 최적화기 12 종 (기울기 · 진화 · 휴리스틱) | — |
| Table 2 | 표본추출기 17 종 (기울기 · 적응 · 자르기 · 그 밖) | — |

크롭 색인 — `litdb/figures/planden2025_pybop_battery_model_parameterisation_design_optimisation/`:
- 그림: `fig_1.png` … `fig_8.png` (도구 · 잘림 없음 확인) · 표: `tab_1.png` · `tab_2.png` (도구가 쪽 전체를 잘라 캡션 + 표만 손으로 다시 자름)
- 식: `eq_01_04_dae_battery_model.png` · `eq_05_data_fitting_problem.png` · `eq_06_bayes_rule.png` · `eq_07_design_optimisation.png`
- 문단: `txt_p1_jos_metadata` · `txt_p1_summary` · `txt_p1_statement_of_need` · `txt_p2_architecture_classes` · `txt_p2_sensitivities_hessian_sobol` · `txt_p2_eis_simulator` · `txt_p2_optimisation_tasks_eq5_eq7` · `txt_p3_model_structures_estimates` · `txt_p4_parameterisation_challenge` · `txt_p4_cost_and_synthetic_setup` · `txt_p4_eis_pybamm_eis` · `txt_p5_eis_no_gradient` · `txt_p5_log_transform_bfgs` · `txt_p5_optimiser_comparison_mse` · `txt_p6_performance_depends` · `txt_p7_mle_map` · `txt_p7_posterior_sampling_haario` · `txt_p7_design_metric` · `txt_p8_spme_design_setup` · `txt_p8_fig8_fixed_rate_nelder_mead` (`.png`)

## 6. 주장 ↔ 원문 증거 (소프트웨어 논문이라 결과 대신)

| 원문 주장 | 증거가 원문에 있나 | 판정 |
|---|---|---|
| 결정론 · 확률 접근 모두 지원 | Table 1 · 2 · Fig. 4–7 | **있음** |
| 다양한 모델 구조 (등가회로 · 전기화학) | 시연은 SPM · SPMe 둘 (등가회로 · DFN 시연 0) | **일부** |
| 진단 · 수렴 · 식별성 지표 (헤세 · Sobol) | 수렴 그림 (Fig. 4–6) 있음 · 헤세 · Sobol 시연 0 | **일부** |
| EIS 로 매개변수 추론 | Fig. 3 (지형 · 맞춘 곡선) · 맞춤 방법 미기재 · 기울기 불가 | **일부** |
| 시간 + 주파수 영역 결합이 나음 | 시연 0 | **없음** |
| "different model structures will lead to different parameter estimates" | 시연 0 (인용도 0) | **없음 (주장만)** |
| 찾은 매개변수를 다른 패키지로 쉽게 내보냄 | 시연 0 · BPX 이름만 | **없음** |
| 설계 최적화로 에너지 밀도 개선 | Fig. 8 · 339.2 → 381.9 Wh/kg | **있음** (질량 모델 · 경계 미기재) |
| 연구 · 개발 가속 | 계산 시간 · 비교 0 | **없음** |

## 7. 우리 대비 → `comparison_vs_ours_DEM.md` §F (2026-12-21 추가 블록 [Plan25PyBOP])

### 7-1. 비교표 (값 전이 0 · 위치 · 방법만)

| 항목 | 이 논문 | 우리 [우리] | 견줄 수 있나 |
|---|---|---|---|
| 척도 | 셀 (SPM · SPMe = 전극마다 대표 구 하나) | DEM · MPM 입자 해상 + STEP3 복셀 수송 + STEP4 전기화학 시간전개 | ⛔ 다른 척도 — 위 · 아래 관계 |
| 전해질 | 액체 (SPMe 의 전해질 농도) · 고체 전해질 0 회 | 황화물 LPSCl | ⛔ |
| 셀 모델 코드 | PyBaMM (PyBOP 은 그 위의 손잡이) | STEP4 자체 코드 + PyBaMM 대조 `scripts/step4_pybamm_anchor.py` [`REPORT_TO_COWORK.md:377`] | ✅ **같은 바탕 (PyBaMM)** — PyBOP 을 그대로 얹을 수 있는 자리 |
| 매개변수 넘김 | BPX 로 내보냄 (주장만) | M5 / T8 = P2D 파라미터 export [`kb/CODES.md:76` · `kb/open_items.md` M5] | 꼴 후보 (BPX ↔ BattMo 의 JSON + BattINFO) |
| 매개변수 맞추기 · 불확도 | 점 추정 12 종 + MCMC 17 종 · 사후 구간 | DEM E_eff · MPM σ_y 는 실험 기공 하나에 한 값 (조건 R5) — 사후 구간 · 지형 그림 관례 없음 (이 카드가 찾은 범위) [카드 추론] | 절차만 (§8) |

### 7-2. 우리 계획에서의 자리

- 우리 계획 (DEM / MPM 으로 복합 양극을 누르고 · 빼고 · 그 구조의 수송을 재는 일) 의 **하류**: 단계 7 결과 (유효 이온 · 전자 전도 · 굴곡 · 접촉 면적) 를 셀 모델 (PyBaMM) 로 넘기고 실험 방전 · EIS 에 맞출 때 쓰는 도구 후보 — 단 **원문이 전고체 SPM/DFN 을 말하지 않는다** (고체 전해질 · 입자 접촉 저항 · 적층압 0 회) [인쇄 낱말 셈].
- BattMo (F2) 와의 차이 [카드 추론 · 두 원문 기준]: BattMo = 모델 자체를 새로 짜는 MATLAB 도구 (자동미분 + 수반 내장) · PyBOP = **이미 쓰는 PyBaMM 모델에 붙이는 탐색기** — 우리 STEP4 대조가 PyBaMM 이라 PyBOP 쪽이 들이는 품이 작다.  두 원문 모두 같은 문제의 대조 숫자는 없다.
- `kb/open_items.md` 의 '셀 스케일 FEM 은 하지 않기로' 와 어긋나지 않는다: PyBOP 은 만들 코드가 아니라 받는 쪽 도구 후보다 [카드 추론].

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나 (이름마다)

| 이름 | 이 논문이 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (기공 연산자 · 판정 기준을 결과 전에) | '참값을 아는 합성 문제로 먼저 되찾기' 를 판정 전에 돌리는 꼴 (Fig. 2–7) | 기공 · 밀도 말 0 |
| 단계 1–3 · 단계 5 · 6 | — | 입자 · 접촉 · 탈압 0 |
| 단계 4 (3D 순수 SE 를 실험 기공에 맞춰 σ_y 하나 정하기) | ① **지형 그림** (맞출 값 × 다른 손잡이의 비용 지도) 으로 '하나로 정해지나' 를 보이는 꼴 ② 맞춘 값에 **사후 구간** 을 다는 꼴 (Fig. 7 · 3.4 % · 6.3 % 폭) ③ 크기 차가 큰 두 값은 **로그 공간**에서 찾는다 (p.5) | 우리 값 · 재료 0 — 절차만 (조건 R5 '모델마다 하나' 와 같은 방향) |
| 단계 7 (형상 · 수송) | 하류 셀 모델에서 무엇을 맞추고 무엇을 넘길지의 틀 · 설계 지형 꼴 (Fig. 8) | 전고체 셀 모델 0 |
| 후보 D0 (지금 DEM · 무르게 맞춘 영률) | p.3 *"different model structures will lead to different parameter estimates … for parameters-in-common"* — 18 배 연화 E_eff 1.35 GPa 가 **물성이 아니라 모델에 묶인 맞춘 값** 이라는 우리 서술의 일반 근거 문장 (인용 가능 · 시연 없는 주장) | DEM 말 0 |
| 후보 A · A′ · B · C · C′ · M0 | — | — |
| U0–U6 | '합성 자료 되찾기' = 코드 검증 시험 꼴 (같은 모델로 만들고 맞추면 참값으로 돌아와야 한다) — 단 모델 꼴 오차는 못 잡는다 | — |
| 조건 R1–R7 | R5 (맞추는 값 하나) 쪽 절차 | R1–R4 · R6 · R7 0 |
| 결과 전 대조 항목 | 없음 (값 0) | — |
| 우리 랩 기준 (순수 SE 기공 10–13 % · LPSCl 진밀도 1.64 g/cm³) | 해당 없음 | — |
| DEM (E_eff 1.35 GPa · Heckel P_y 138 MPa) · MPM (E 1.53 · σ_y 0.30 · ν 0.49) | 숫자로 견줄 자리 없음 · 절차 (지형 · 사후 구간) 만 | — |

## 9. 적용 인사이트 (내 연구에 어떻게)

1. **M5 / T8 export 에 '어느 모델로 맞췄나' 칸을 둔다** — p.3 의 경고 그대로: 같은 자료라도 모델 구조가 다르면 공통 매개변수 (확산 시간 · 직렬 저항) 값이 달라진다.  우리 STEP3/MLIP 상한 σ 를 넘길 때도 '어느 모델에 넣을 값인지' 를 같이 적는다 [카드 추론 · 우리 쪽 결정은 1저자].
2. **맞춘 값의 식별성은 지형 그림 하나로 먼저 본다** — Fig. 2 (1C 방전 한 개 → 확산계수 방향으로 열린 골짜기) ↔ Fig. 3 (EIS → 닫힌 띠) 의 대비 [판독 눈] 는 '어느 자극이 어느 값을 묶나' 를 보여 준다.  우리 DEM E_eff · MPM σ_y 를 기공 곡선 한 점에 맞출 때도 '다른 손잡이 × 맞출 값' 지형을 한 장 그려 둘 만하다 [카드 추론].
3. **STEP4 PyBaMM 대조를 넓힐 때 PyBOP 이 가장 품이 작은 길** — 같은 PyBaMM 모델에 Problem · Cost 를 얹고 SciPy BFGS (기울기 · Fig. 4 기준 ≈20–75 평가) 나 Haario–Bardenet MCMC 로 사후 구간까지 — 단 원문 숫자는 합성 SPM 두 매개변수뿐이라 우리 문제의 평가 수 · 시간은 원문에서 알 수 없다 [미확인].
4. **'합성 자료 되찾기' 는 코드 검증이지 모델 검증이 아니다** — 원문 예는 모두 같은 모델로 만들고 같은 모델로 맞춘다 (모델 꼴 오차 0).  우리 쪽에서 이 꼴을 쓰면 '검증' 이 아니라 'U 시험 (코드 되찾기)' 으로 부른다.

## 10. 원문 안 어긋남 · 오탈자 · 빈 곳 (카드 문제 아님 · 원문 문제)

1. ★★ **잡음 크기: 본문 '진폭 2 mV' (p.4) ↔ 그림 5 mV.**  (a) Fig. 7 잡음 칸의 참값 세로선 = **5.00e-3 V** [판독 벡터 · 눈금 5.0 글자 중심 x 459.35 pt · 선 x 459.39 pt] · 사후 평균 5.33 mV · 구간 [4.91, 5.81] mV — 2 mV 는 구간 밖.  (b) Fig. 4 끝 RMSE 0.0053 V · SSE 0.0074 (N = 266 과 맞음) · 'Known Sigma' 로그 우도 끝값 1017 은 σ = 5 mV 로 계산한 1017 과 같고 σ = 2 mV 로는 486 [카드 산술 · §4-5 d].  → 적어도 Fig. 4 · 7 은 σ ≈5 mV 자료로 만들어졌다 · 본문 2 mV 는 낡은 값이거나 '진폭' 이 다른 뜻 [카드 추론].  **인용할 때는 그림 값 (≈5 mV) 과 본문 값 (2 mV) 을 함께 적는다.**
2. **단위 글자 빠짐**: 참값 *"[3.3e-14 m²/s, 10 m ]"* — 인쇄본에서 Ω 가 안 찍힘 (글자 층도 'm ' 뿐 · `txt_p4_cost_and_synthetic_setup.png`) · 그림 축은 Ω · 10 mΩ 로 읽는다.
3. **'한 시간' 방전 ↔ ≈3460 s** — Fig. 2 방전은 ≈3460 s 에 2.80 V 하한으로 끝난다 [판독 벡터] (SOC 0 % 까지 '한 시간' 이 아님 · 하한 전압 값 원문 없음).
4. **지형 색 띠의 크기가 비용 정의와 안 맞는다** — Fig. 4 RMSE 의 초기점 값 0.0375 V 인데 Fig. 2 지형에서 같은 초기 ✕ 는 ≈0.3–0.4 띠 · 띠 최대 ≈1.3 (RMSE 라면 1.3 V) · Fig. 6 (MSE) 띠 0.005–0.072 는 RMSE² (초기점 0.0014 V²) 와도 안 맞음 [판독 눈 · 카드 산술] — 지형의 정규화 · 단위가 원문에 없다.  색 띠 값은 인용하지 않는다.
5. **SAlib 인용 없음** — 본문 p.2 가 SAlib 을 이름으로 부르지만 참고문헌 목록에 없다 · pybamm-eis · BPX 는 GitHub 저장소로만 인용.
6. **재현 정보 없음** — PyBOP 판 · 커밋 · PyBaMM 판 · 매개변수 집합 이름 · 최적화기 하이퍼파라미터 · 씨앗 · 반복 · 계산 시간 · MCMC 표본 수 · 사전분포 · 설계 경계 Ω · 셀 질량 모델 모두 원문에 없다 (예제 노트북을 가리킬 뿐 · 열지 않음).  12 최적화기 비교는 방법마다 1 회 실행이라 순위로 읽지 않는다.
7. **Fig. 6 출발점이 칸마다 다름** — 기울기 넷은 모두 (0.020 Ω · 9e-14) 인데 진화 · 휴리스틱 칸의 ✕ 는 자리가 다르다 [판독 눈] · 본문은 "같은 모델과 매개변수" 라고만 적는다 (✕ 가 첫 표본 · 집단 평균인지 설명 없음).  Fig. 5 · 6 가로축 'Evaluation' 이 함수 평가인지 세대 (반복) 인지도 정의 없음 — 집단 방법은 한 세대에 여러 평가라 기울기 방법과 같은 눈금이 아닐 수 있다.
8. **Fig. 8 지형의 전류 정의 미기재** — 왼쪽은 '초기 설계에서 고른 고정 1C' 라고 적지만 오른쪽 지형이 고정 전류인지 설계마다 1C 인지는 없다 · 색 띠 단위 없음.
9. **클래스 이름 불일치** — `pybop.pybamm.Simulator` (p.1–2) ↔ `pybamm.Simulator` (p.2 둘째 문단).
10. **표 분류 어긋남 (경미)** — Nelder–Mead (결정론 직접 탐색) 가 '(메타)휴리스틱' 칸 · Metropolis-adjusted Langevin (기울기 사용) 이 '그 밖' 칸 · Table 1 의 'iRProp-/+' ↔ Fig. 5 의 'iRprop-' 만.
11. **Eq. 5 의 비용 정의역** — ℒ : θ ↦ [0, ∞) 로 정의하고 최대 우도 · MAP 를 "as per Equation 5" 로 푼다지만 Fig. 4 오른쪽 우도는 −6293 → +1050 (음수 · 최대화) — 부호 · 정의역 표기가 안 맞는다.
12. **Fig. 7 캡션 '95th percentile credible interval'** — 음영은 양쪽이 잘린 구간 (예: 잡음 [4.91, 5.81] mV) 이라 '95 % (중앙) 신용 구간' 이 맞는 말로 보인다 [카드 추론].

## 11. 인용 가능 문장 (deck / paper 용 · 원문 그대로)

- *"different model structures will lead to different parameter estimates from the same dataset for parameters-in-common, such as diffusion time or series resistance."* (p.3) — 시연 없는 주장 · 인용 근거 없음 표지와 함께.
- *"Battery model parameterisation is challenging due to the large number of parameters compared to the number of possible measurements"* (p.4 · Andersson 2022 · Miguel 2021 · Wang 2022 인용).
- *"Parameter identifiability can be poor for some excitations and datasets, requiring improved experimental design and uncertainty-capable identification methods"* (p.4 · Aitio 2020).
- *"Optimiser performance depends on the cost landscape, initial guess or prior for each parameter, and the hyperparameters for each problem."* (p.6).
- ⛔ 인용 금지: 잡음 '2 mV' (§10-1) · 지형 색 띠 값 (§10-4) · 12 최적화기의 순위 (1 회 실행 · §10-6).

## 12. 주의 / 한계 (over-claim 방지)

- **실험 자료 0** — 모든 숫자는 같은 모델로 만든 합성 문제의 되찾기다.  '참값으로 돌아왔다' 는 코드 · 최적화기의 동작 증거이지 SPM/SPMe 가 실제 전지를 잘 그린다는 증거가 아니다.
- **액체 전해질 리튬이온 모델** — 전고체 · 고체 전해질 · 입자 접촉 · 적층압 0 회 [인쇄 낱말 셈].  LPSCl 복합 양극에 쓸 수 있다는 근거는 원문에 없다.
- 재료 · 매개변수 집합 이름이 없어 Wh/kg · 확산계수 값은 **어떤 셀에도 묶이지 않는다** — 값 전이 금지.
- 지형 · 사후분포 그림의 숫자는 [판독] (§13) — 잡음 크기 어긋남 (§10-1) 이 있어 정량 인용은 그림 값 · 본문 값을 함께.

## 13. 🧮 파생 계산 원장 — 벡터 판독 + 산술

### 13-1. 그림 → 수치 (PyMuPDF 벡터 경로 · 눈금 글자 중심으로 축 보정 · 2026-12-21 두 번 읽음)
| 그림 | 대상 | 좌표 → 값 |
|---|---|---|
| Fig. 2 왼쪽 | 방전 끝 (최저점) | x 292.52 pt · y 631.25 pt → 3461 s · 2.80 V (x: 0 = 211.8 pt · 1000 s = 23.32 pt · y: 0.2 V = 17.3 pt) |
| Fig. 2 왼쪽 | 휴지 끝 · 점 수 | x 334.5 pt → 5262 s · 파란 채움 점 267 개 − 범례 1 = **266** |
| Fig. 2 오른쪽 | ✕ · + | (480.53, 544.30) → (0.0200 Ω, 9.00e-14) · (420.90, 620.82) → (0.0100 Ω, 3.30e-14) |
| Fig. 3 오른쪽 | ✕ · + | (479.0, 193.16) → (0.0199 Ω, 9.0e-14) · (420.39, 269.67) → (0.0100, 3.30e-14) |
| Fig. 4 | 점 중심 시작 · 끝 | §4-5 (d) 표 (x: 0 = 203.95 pt · 60 = 303.1 pt · 왼 y: 0 = 623.45 · 0.6 = 511.95 pt · 오른 y: 0 = 526.1 · 1000 = 510.65 pt) · 범례 점 뺌 |
| Fig. 7 | 참값 세로선 | 234.64 / 343.97 / 459.39 pt → 1.000e-2 Ω · 3.30e-14 · 5.00e-3 V (눈금 1.00 = 234.65 · 3.3 = 344.0 · 5.0 = 459.35 pt) |
| Fig. 7 | 음영 띠 (불투명도 0.1) · 막대 53–54 개 무게 평균 | §4-5 (f) 표 |
| Fig. 8 왼쪽 | 곡선 끝 | 파란 점 x 최대 321.9 pt (점 반지름 ≈1 pt) → ≈2946 s · 초록 선 끝 (342.53, 341.19) → 3544 s · 2.50 V (x: 0 = 213.7 · 1000 s = 36.35 pt · y: 0.2 V = 15.3 pt) |
| Fig. 8 오른쪽 | ✕ · + · 회색 점 | ✕ (455.18, 319.44) → (88.8 µm · 0.420) · + (480.20, 317.26) → (102.8 µm · 0.429) (x: 0.2e-4 m = 35.73 pt · y: 0.1 = 25.6 pt) · 회색 점 ≈57 |

### 13-2. 산술
- N = SSE / RMSE² = 0.0074 / 0.0053² = 263 ≈ 266 (점 셈) ✓.
- Gaussian 로그 우도 (N = 266 · RMSE 5.27 mV): σ = 5 mV → 266 × [−½ ln(2π·2.5e-5) − 5.27²/(2·5²)] = 266 × (4.379 − 0.555) = 1017 · σ 추정 (= RMSE) → 266 × (4.326 − 0.5) = 1018 · σ = 2 mV → 266 × (5.295 − 3.47) = 486.
- 에너지 밀도 381.9 / 339.2 − 1 = +12.6 % · 방전 시간 3544 / 2946 = 1.20 · 두께 102.8 / 88.8 − 1 = +16 %.
- 사후 구간 폭: (1.021 − 0.987)/1.000 = 3.4 % · (3.47 − 3.26)/3.30 = 6.3 %.

## 14. 🗨️ Q&A 로그 (1저자가 물을 법한 것)

- **Q. 이 논문은 DFT 야 DEM 이야?** — 둘 다 아니다.  PyBaMM 연속체 전지 모델의 매개변수 추정 · 설계 최적화 소프트웨어 논문이다 (§0-A).  F2 BattMo 와 같은 자리 (INDEX_DEM 생성 인덱스 '기타' · DEM 비교 문서 §F 블록) 에 넣었다.
- **Q. SI 가 빠졌어?** — 아니다.  JOSS 는 보충 자료가 없고 본문도 SI 를 가리키지 않는다.  예제 설정 (매개변수 집합 · 하이퍼파라미터) 은 저장소 노트북에만 있을 것 같은데 링크라 열지 않았다 — 필요하면 저장소 주소나 노트북 파일을 주면 대조한다.
- **Q. 우리 STEP4 에 바로 쓸 수 있어?** — 바탕이 같다 (STEP4 대조가 PyBaMM).  PyBOP 은 PyBaMM 모델에 그대로 얹는 탐색기라 품은 작다.  단 원문은 액체 전해질 모델 · 합성 자료뿐이라 전고체 셀에서 잘 되는지는 원문으로 알 수 없다.
- **Q. 2 mV 랑 5 mV 중 뭐가 맞아?** — 그림 쪽 (≈5 mV) 이 서로 맞는다: Fig. 7 참값 선 5.0 mV · Fig. 4 끝 RMSE 5.3 mV · 로그 우도 끝값 산술 (§13-2).  본문 2 mV 는 그림과 안 맞는다 (§10-1).
- **Q. 12 최적화기 중 뭐가 제일 좋아?** — 원문이 순위를 매기지 않고, 방법마다 한 번씩만 돌렸고, 하이퍼파라미터가 없다.  그림으로는 기울기 방법 (특히 SciPy BFGS) 이 가장 적은 평가로 닿고 PSO · 뻐꾸기 · 담금질은 250 평가에도 흩어져 있다 [판독 눈] — 이 문제 하나에서의 겉보기일 뿐이다.
- **Q. 시간 영역이랑 EIS 중 뭐가 확산계수를 더 잘 잡아?** — 지형 그림만 보면 EIS (Fig. 3) 가 참값 둘레에 닫힌 띠를 만들고 1C 방전 (Fig. 2) 은 확산계수 방향으로 열려 있다 [판독 눈].  원문은 이 비교를 말하지 않고, 지형 색 띠의 단위도 미심쩍다 (§10-4).
- **Q. 우리 DEM 연화 맞추기에 쓸 문장이 있어?** — p.3 의 *"different model structures will lead to different parameter estimates … for parameters-in-common"* 가 '맞춘 값은 모델에 묶인다' 의 일반 문장이다.  단 이 논문 안에서는 시연 · 근거 인용 없이 한 문장이다.

## [미확인] 목록

- PyBOP · PyBaMM 판 · 커밋 · 라이선스 이름 (원문 0 · 저장소 · 보존본 링크 미개봉).
- 예제의 PyBaMM 매개변수 집합 이름 · 하한 전압 · 공칭 용량 · 온도.
- 각 비용 함수의 식 (Minkowski p · Sum of Power 지수) · 사전분포 · MCMC 표본 수 · 사슬 · 버림 구간.
- 12 최적화기의 하이퍼파라미터 · 씨앗 · 반복 · 계산 시간 · 'Evaluation' 정의.
- Fig. 3 의 맞춤 최적화기 · Fig. 8 지형의 전류 정의 · 셀 질량 모델 · 설계 경계 Ω.
- 헤세 · Sobol 식별성 지표의 시연.
- 잡음 2 mV ↔ 5 mV 의 원인 (§10-1).

## 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 · litdb `papers/` 에 없음 확인 = 파일 이름 · 제1 저자 성 grep)

- Aitio, A., Marquis, S. G., Ascencio, P., & Howey, D. (2020). Bayesian parameter estimation applied to the li-ion battery single particle model with electrolyte dynamics. *IFAC-PapersOnLine*, 53(2), 12497–12504. — 식별성 · 사후분포의 SPMe 선례 (질문 m).
- Wang, A. A., O'Kane, S. E. J., Brosa Planella, F., … Foster, J. M. (2022). Review of parameterisation and a novel database (LiionDB) for continuum Li-ion battery models. *Progress in Energy*, 4(3), 032004. — 연속체 모델 매개변수 출처 표 (M5 export 꼴 대조).
- Brosa Planella, F., … Richardson, G. (2022). A Continuum of Physics-Based Lithium-Ion Battery Models Reviewed. *Progress in Energy*, 4(4), 042003. — SPM · SPMe · DFN 계보 원전.
- Sulzer, V., Marquis, S. G., Timms, R., Robinson, M., & Chapman, S. J. (2021). Python Battery Mathematical Modelling (PyBaMM). *J. Open Res. Softw.*, 9(1), 14. — STEP4 대조 바탕 도구의 원전.

## 🔗 관련 카드

- [`raynaud2025_battmo_…`](raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox.md) — F2 BattMo (같은 묶음 · 같은 분류 · 이 논문을 ref [14] 로 인용).
- [`tabakovic2026_mechanical_stress_eis_ica_drt_dfn`](tabakovic2026_mechanical_stress_eis_ica_drt_dfn.md) — PyBaMM DFN 위 역학 결합 (같은 바탕 코드).
- [`taufactor_tortuosity_factor_tomography_tool`](taufactor_tortuosity_factor_tomography_tool.md) — 연속체 · 미세구조 '도구' 카드 꼴.

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-21)

- 서지 · 날짜 · 라이선스: p.1 옆줄과 각 쪽 바닥 인용 줄 (JOSS 10(116), 7874) 일치.
- 쪽 번호: 바닥 1–10 = PDF 1–10.
- 'Ω 빠짐': 300 dpi 렌더 (`txt_p4_cost_and_synthetic_setup.png`) 와 글자 층 모두 'm ' — 추출 오류가 아니라 인쇄본 문제.
- 그림 1–8 은 벡터 (쪽마다 래스터는 JOSS 로고 하나) — §13 좌표는 벡터 경로 그대로.
