---
title: "SPM 파라미터 묶음과 식별 집합 — 용량 스케일은 입력이고, LAM 과 입자 비연결은 같은 묶음에 든다"
description: "Bizeray et al. 2019 reduce the single particle model to six parameter groups and, after linearisation, to three identifiable ones (two diffusion time constants and a lumped charge-transfer resistance); electrode capacity and initial stoichiometry - the degradation-mode axes - are assumed known through measured OCV slopes, so in this model class whole-particle disconnection enters exactly like active material loss and partial contact loss disappears into a lumped resistance"
created: 2026-09-23
updated: 2026-12-24
type: concept
tags: [battery, degradation, research]
sources: [raw/papers/shao2022_coupled-electrochemical-mechanical-contact-loss-pressure-assb.md, raw/papers/kazemi2019_thin-film-assb-model-accuracy-improvement.md, raw/papers/neumann2020_interfacial-effects-thiophosphate-assb-model.md, raw/papers/ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte.md, raw/papers/barai2021_cathode-llzo-delamination-lattice-spring-capacity-fade.md, raw/papers/ansah2021_assb-fem-parametric-sweep-thickness-diffusivity.md, raw/papers/shao2022_thin-film-assb-mechano-electrochemical-stress-partial-molar-volume.md, raw/papers/xie2008_lco-thin-film-orientation-diffusion-gitt-pitt-eis.md, raw/papers/danilov2008_liquid-electrolyte-transport-electroneutrality-dissociation.md, raw/papers/deng2021_assb-reduced-order-model-pade-polynomial.md, raw/papers/kim2019_assb-ekf-soc-estimation-weak-observability.md, raw/papers/raijmakers2020_thin-film-assb-model-double-layer-dc-ac-joint-fit.md, raw/papers/lu2022_nondestructive-eis-lumped-dfne-parameter-estimation.md, raw/papers/khalik2021_dfn-grouping-sensitivity-parameter-estimation.md, raw/papers/danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit.md, raw/papers/yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode-si.md, raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd-si.md, raw/papers/miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb.md, raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd.md, raw/papers/li2024_assb-composite-cathode-model-contact-area-edl.md, raw/papers/chien2023_ici-rapid-solid-state-diffusion-coefficient.md, raw/papers/bizeray2019_spm-identifiability-parameter-estimation.md, raw/papers/park2024_asymmetric-kinetics-low-mass-loading-nmc111-latp-li-metal.md, raw/papers/iwakiri2024_new-ssb-model-parameter-estimation-sensitivity.md, raw/papers/sinzig2024_p2d-validity-ssb-global-sensitivity.md, raw/papers/yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode.md]
confidence: low
explored: false
verificationStatus: verified
verifiedAt: 2026-12-24
verifiedBy: agent
claimType: theoretical
evidenceScope: multi-source-primary
---

# SPM 파라미터 묶음과 식별 집합

> **도구 페이지다 — ASSB 근거가 아니다.** 원전은 액체셀(Bizeray, Kim, Duncan, Howey 2019, *IEEE TCST* 27(5) 1862,
> `raw/papers/bizeray2019_spm-identifiability-parameter-estimation.md`). SCHEMA 규칙대로 `assb` 태그를 달지 않는다.
> ASSB 쪽 쓰임은 [[assb-contact-loss-vs-lampe]] Q4 와 [[assb-sensitivity-sweep-vs-identifiability]] 의 셋째 줄에서 한다.
> 수치의 정본은 원문 PDF 이고 여기 값은 사본이다.

## 정의 — 14 → 6 → 5 → 3

| 단계 | 남는 것 | 무엇이 사라지나 | 근거 |
|---|---|---|---|
| 물리 파라미터 | 전극마다 `R · D · k · ε · δ · c_max` + 공통 `A · c_e` (14) | — | 원문 식 1–9 |
| **묶음** | 전극마다 `τ_d = R²/D` · `τ_k = R/(2k√c_e)` · `Q_th = ∓ε δ c_max F A`(양극 `Q_th⁺` 는 음수 규약) (**6**) | 곱으로만 들어가는 조합 | `[인쇄]` 식 17–19 · 26–27, 전제 `x⁰` · `U(x)` 를 안다 |
| **선형화(한 DoD)** | `τ_d⁺` · `τ_d⁺/(3Q_th⁺)` · `τ_d⁻` · `τ_d⁻/(3Q_th⁻)` · `R_ct` (6 → 합쳐서 **5**) | 두 전극 동역학 `θ₃`·`θ₆` 가 `R_ct` 하나로 — `[인쇄]` "infinite number of pairs" | 식 50 |
| **OCV 를 용량으로 재면** | **`θ̃ = (τ_d⁺, τ_d⁻, R_ct)` (3)** | `Q_th` 가 `β = dU/dQ = α/Q_th` 안으로 들어가 따로 안 남는다 — `β` 는 기준극/반쪽전지로 **입력** | 식 53–58 |

구조적 식별성(전달함수 유일성)은 일반적으로 성립하고, 예외 둘: **`β_i = 0`(평탄 OCV) → 그 전극 `τ_d` 비식별** · **`β₊ = −β₋` → 두 전극 맞바꿈**. `[인쇄]` 처방 = 각 전극이 번갈아 기울기를 갖는 **상보적 DoD** 를 합친다.

## 왜 중요한가 — 식별 집합에 모드 축이 없다

`[해석]` 열화 모드 언어로 옮기면 `Q_th,i` 는 **전극 용량 스케일(LAM)**, `x_i⁰` 은 **전극 정렬(LLI)** 이다. 원전은 둘 다 **입력으로 가정**하고 동역학 축만 식별했다.
⇒ "식별성을 잰 원전" 이 있다는 것과 "모드 분해의 유일성을 잰 편" 이 있다는 것은 **다른 문장**이다 ([[mode-identifiability-unmeasured-lineage]] 의 논지와 충돌하지 않는다).

### 카드 물음을 묶음에 올리면 (`[해석]` — 대수, 원문 명제 아님)

| 기구 | 묶음에서 | 선형화 EIS 파이프라인에서 |
|---|---|---|
| 진짜 LAM (`ε ↓`) | `Q_th ↓` | `β ↑` — 입력 |
| **입자 통째 비연결** (`ε_eff = uε`) | `Q_th ↓` — **LAM 과 항등** (`ε` 는 `Q_th` 에만 있다) | 같음 |
| 표면 일부 접촉 손실 (`a_eff = A_eff·3ε/R`) | `τ_k/(3Q_th)` 안의 `k·A_eff` 곱 | `R_ct` → `R0`(옴·접촉·피막과 합침) — 파라미터로 안 남는다 |
| 크기 선택적 비연결 | 유효 `R` 이동 → `τ_d` | 식별 집합 안 — 후보 채널 `[추론]`, 판별력 미정 |

⇒ SPM 판에서 "접촉 손실 ↔ LAM" 은 **근사적 축퇴가 아니라 같은 파라미터**다(입자 통째의 경우). 가를 정보는 모델 밖 관측(DEM `θ` · 회절 상 분율 · 기준극)이 줘야 한다.

## 이 위키에서의 적용 — 다른 논문의 비식별 방향을 이 표에 맞춰 본다

| 논문 | 방향 | 이 페이지의 대응 |
|---|---|---|
| 26호 Iwakiri 2024 | `k₁ ≡ k₂` | 식 50 — **같은 구조**(두 계면 동역학의 한 소신호 저항). 치료도 같다: 전극별 SOC 의존 차이 |
| 26호 | `D_e⁻` 0 열 | 예외 1(`β = 0`)과 **같은 부류, 다른 기구** — 관측 이득 0(작동점으로 풀림) ↔ 모델 구조 포화(안 풀림) |
| 26호 | `D·a_max` 한 조합 | `θ₂ = τ_d/(3Q_th)` — 용량 스케일이 동역학만으로는 안 보인다(짝은 다름) |
| 27호 Sinzig 2024 | P2D 오프셋 `1 − u` ≈ 0.07 | `Q_th` 손잡이 — 27호 처방 `A_el-c` 용량 깎기와 같은 자리 |
| 원전 자신 | 시간 영역 사후 보정 ×0.78 | `β₊` ×0.78 ≡ `Q_th⁺` ×1.28 — 식별 집합에서 뺀 용량 스케일을 검증 데이터로 돌렸다 |
| 29호 Yanev 2024 (ASSB 실험) | GITT `D_app` (식 3, `A` = BET) | `D_app ∝ 1/A²` 라 데이터가 보는 것은 `D·(A_eff/V)²` = **`1/τ_d`**(`L = V/A`). 29호는 **`D_LIB` 수입**으로 `D` 와 면적을 쪼개 "피복률 `φ`" 를 만든다 — 묶음을 푸는 것은 가정이다 |
| 29호 | 율 곡선 `Q_M` ↔ `α` | `Q_M` 은 `Q_th` 자리(용량 스케일)를 **적합**했다. 저율 평탄이 창 밖이면 `Q_M·α⁻ⁿ` 한 조합 — `[인쇄]` dependency ≈1. 28호의 비식별 조건(`β = 0`)과 같은 부류: **여기(excitation)가 그 방향을 안 건드린다** |
| 29호 | 표면 피복 `φ` | 이 표의 "표면 일부 접촉 → `R_ct`" 를 29호는 **확산 묶음의 면적**으로 읽는다 — 같은 물리량이 모델에 따라 다른 묶음에 배정된다 |
| 29호 SI 보강 (2026-09-28) | Tab. S2 dependency · S3 입도 · S6 형성 | `[인쇄]` `Q_M`–`α` dependency ≥0.95 는 sc90 · sc84 · sc90-BM — `[재현]` 순위는 창 끝 평탄 도달률과 ρ −0.991: 위 행 **"여기(excitation)가 그 방향을 안 건드린다" 의 실측 수치판**. 1 에 붙은 두 `Q_M`(sc84 · sc90-BM)은 자기 형성 첫 충전을 넘는다(용량 스케일 칸의 **물리 상한 검사**). `τ_d` 묶음을 쪼갠 면적 입력은 BET ↔ 구 면적(S3, ×1.65–4.3) 선택만으로 `D` 를 ×2.7–18 움직인다 |
| 30호 Park 2024 (ASSB 실험, LATP 펠릿) | CV Randles–Ševčík `D` | 기울기 `I_p/ν^½ ∝ A·C·√D` ⇒ `D_app ∝ 1/(A·C)²` — 29호 GITT 와 **같은 `τ_d` 부류 묶음의 CV 판**. `A`·`C_Li` 미인쇄라 재현되는 것은 방향 간 비뿐(`[재현]` 기울기 비² 1.94 ↔ 인쇄 1.97). 액체 대비 10.9 배를 **전부 `D`** 에 배정 — 29호(면적에 배정)와 **반대 방향으로 같은 묶음을 쪼갰다** |
| 30호 | Dunn `k₁ν + k₂ν^½` | 용량성/확산 비 `∝ c_s/(C√D)` — **면적이 약분되는 조합**(이 표의 `R_ct·C_dl` 류). 묶음을 푸는 도구가 아니라 묶음 **밖**의 비교 축 후보 |
| 31호 Chien 2023 (⚠ 액체, ICI 방법 원전) | ICI `D` (식 19, `A` = BET 상수) | 관측 비 `k·I/(dE_OC/dt) ∝ (V/A)/√D` = **`√τ_d` 묶음 그 자체**(`L = V/A`). GITT 와 같은 묶음을 1–5 s 차단창에서 본다 — 묶음을 푸는 것은 **상수 입력**이고 저자가 그것을 고지(`[인쇄]` "BET … may differ from the electrochemically active surface area") |
| 31호 | 입자 통째 비연결 `u` · 표면 피복 `φ` | `[해석]` `u` 는 `V`·`A` 를 같이 줄여 **약분**(이 표의 "통째 비연결 → `Q_th`" 와 정합 — `τ_d` 묶음에는 안 들어간다) · `φ` 는 `D_app = φ²D` 로 `τ_d` 묶음에 들어간다. 이 표 "표면 일부 접촉 → `R_ct`" 행의 **확산 판** |
| 31호 | ICI `R` ↔ `k` | `R` = EIS `R0+R1+R2`(이 표 선형화 행의 `R_ct` + `R0` 합) · `k ∝ 1/(A√D)`. `[해석]` 표면형 `R ∝ 1/(A·j₀)` 라 **`R/k` 에서 면적 약분** — 묶음 밖 비교 축 후보(30호 Dunn 비와 같은 부류) |
| 37호 Li 2024 (ASSB 복합양극 P2D/SPM 혼성, 9호의 원형) | `A_eff ↔ k_p` | `[해석]` 원형 모델 식 (8) 에서 `A_eff` 는 BV 분모에만 있어 **`k·A_eff` 가 이 표 `τ_k`(`R_ct`) 묶음의 한 인자**로만 산다 — 이 표 "표면 일부 접촉 → `R_ct`" 행이 ASSB 모델에 **정확한 항등**으로 선다. 이 모델은 확산 BC(식 15)에 `A_eff` 를 넣지 않는다(29 · 31호 "확산 판" 과 다른 배정) |
| 37호 | `R_s` ("Measured with SEM" 9.315 µm ↔ SI SEM ≈0.5–1.5 µm) | 확산에서는 `τ_d = R_s²/D_p`, 동역학에서는 `k·ε/R_s` 로만 보인다 ⇒ `D_p` · `k_p` 를 PSO 로 풀면 **틀린 `R_s` 를 둘이 흡수**하고 적합은 안 깨진다. 이 표의 묶음이 "반경 오기 검출 불가" 를 예측한다 |
| 38호 Conforto 2021 (ASSB 실험, NCM811 PC/SC · In/InLi, 40 사이클) | 이완 OCP 두 점 활성 질량 `m_act = ΔQ/(Δx·q)` | 이 표의 **용량 스케일(`Q_th` 자리)을 측정**했다 — 평탄 상대극이라 음극 곡선 · 오프셋이 없어 두 점으로 정해진다. 그러나 `[인쇄]` "disconnected … cannot contribute to the OCP … inactive" ⇒ 이 표 "입자 통째 비연결 → `Q_th`" 행 그대로 **`ε`·`θ` 한 묶음**. 이완 1 h 가 `τ_d` 보다 짧으면(`[재현]` PC 후반 ≈13–17 h) `τ_d` 묶음이 이 값으로 샌다(`[추론]`) |
| 38호 | EIS-PSD 유한공간 꼬리 `L_diff`(원통 앙상블, 빈 16 개) | 빈마다 `τ_d = L²/D̃` 묶음 — `L` 은 `D̃`(신품 Warburg + BET 면적) 고정으로만 나온다. 반무한 영역(`ωτ ≫ 1`, 저자 한계 `√(D̃/f_min)` = 1.8 µm @ 25 °C 밖)에서는 `L/(C_diff√D̃)` 하나 — `C_diff` 를 위 행(OCP 질량)에서 **고정 입력**으로 받아 두 행이 곱으로 묶인다. 용량성 극한에 닿으면 `C_diff` 단독이 위 행의 **독립 교차 검사**(이 편은 안 닿았다) |
| 38호 SI 보강 (2026-09-28) | S3 기준 곡선 · S8 다중 시작 · S2 | 용량 스케일 행의 게이지 눈금(액체 PC-NCM · 충전 가지 · 2 h 휴지)은 **4.19 V 에서 끝** — high-V 초기 사이클은 외삽이고, S3 재료로 Fig. 6 은 N ≥ 20 만 재현된다. 기준 곡선의 3.77 V 기울기(≈0.53 V)가 `C_diff/m` 520 을 준다(`[재현]`). `τ_d` 묶음 행의 폭: SC low-V N40 `L_diff,50` 1.70–3.84 µm(25 적합, PC 0). S2 — **SC 셀도** 0.6 mHz 에서 용량성 극한 밖 ⇒ 위 행의 독립 교차 검사는 SC 에서도 없다 |
| 50호 Miß 2022 (ASSB 실험, LCO · NMC83 \| LPSI \| In, TLM 두께 4 점) | TLM 두 극한 | `[해석]` 계면은 `Z_loc/(a_v d)` 로만 보인다 ⇒ 얇은 쪽 `j₀·a_v`(= `k·A_eff` 자리, 이 표 `τ_k` 묶음) · 두꺼운 극한 `j₀·a_v/τ`(수송 τ 와 한 묶음). NMC 는 두께가 전이를 가로질러 두 묶음이 갈리고, LCO 는 네 두께 전부 두꺼운 극한이라 한 묶음만 — 두께 스윕이 이 표의 "여기(excitation)" 역할을 할 때와 못 할 때 |
| 50호 | 면적 규약 `a_v·τd → a_v·d` | `[재현]` `(j₀, Q_DL, dU/dc) → (j₀/s, Q_DL/s, s·dU/dc)` 정확한 재척도 — 저주파 화학 용량 `F·ε·d/\|dU/dc\|` 는 이 표 `β = dU/dQ` 입력 자리(원전처럼 OCV 기울기로 고정하면 s 가 선다). 50호는 `dU/dc` 를 가변으로 두어(시작 대비 ×1.31 · ×1.07) 닻을 반쯤 풀었다. 용량성 극한 밖(반무한)이면 위 38호 행과 같은 `√D` 곱으로 약해진다 |
| 91호 Danilov 2011 (ASSB 박막 원형 모형 · 26호 계보 첫 표) | 전해질 넷 `k_r` · `δ` · `D_Li⁺` · `D_n⁻` | `[재현·가정]` 우리 국소 CRB(재풀이 모형 · σ_V 1 mV · 여섯 율) — \|ρ\| ≥ 0.98 · 가장 약한 방향(`δ` ↑ · `D_Li⁺` · `D_n⁻` · `k_r` ↓) · 조건수 9.5×10⁵. SPM 은 전해질을 버리므로 이 표에 대응 묶음이 없다(한계 셋째 줄) — 박막 모형에서 26호 §5-2 ④ "전도도형 한 조합" 의 수치판 |
| 91호 | `a_max` = 셀 용량 ÷ (F·Δx·M·A) | 이 표 `Q_th` 자리(용량 스케일)를 **셀 용량으로 고정**했다(각주 c "maximal capacity" · `[재현·가정]` 공칭 10 µAh · Δx 0.5 로 23.32 kmol m⁻³) — 원전(Bizeray)과 같은 "용량 스케일은 입력" 선택이고, 그래서 26호 `D·a_max` 한 조합(위 26호 행 · `θ₂`)이 이 편에서는 깨져 `D_Li` 가 국소적으로 선다(CRB ×1.005). 대가: 활성 분율 · 접촉 몫이 이 입력 하나에 섞인다 |
| 95호 Khalik 2021 (⚠ 액체 DFN · 정규화 · 묶음 35 → 24) | `D̂_s = D_s/R_s²` · `k̂₀ = k₀c_e,o^α_a/(R_sF)` · `3Q = ĉ^max(s_100% − s_0%)` | 이 표 `τ_d` · `τ_k` · `Q_th` 묶음의 **DFN 판** — `[인쇄]` "by decreasing the diffusion coefficient D_s and increasing the particle size R_s accordingly, the diffusion dynamics in the solid phase remain unchanged … one of these parameters is redundant". `k̂₀` 는 반응 면적 `3ε_s/R_s` · `A` · `δ` 가 정규화에서 약분된 꼴인데, 그 약분은 `α_c = 1 − α_a`(표 1(b) 식 12a · b 에만 · 본문 0)가 있어야 정확하다(`[재현·대수]`). 용량 스케일은 Q(측정) + 창 폭으로 갈라 들어간다(식 14) — 원전과 달리 **창(정렬 · 이용 범위)이 식별 집합 안**에 있다 |
| 95호 | 창 넷 `s_n,0%` · `s_n,100%` · `s_p,0%` · `s_p,100%`(경우 1 — 셀 EMF 만 앎) | `[인쇄]` "the same EMF-SOC relation can be reached with any choice between 0 and 1" — 한 전극 곡선을 빌리고 다른 쪽을 `U_EMF + U_n` 으로 **정의**하면 평형 채널이 창에 무정보다. 이 표 예외 1(`β = 0`)의 **구성판** — 관측 이득이 아니라 정의가 0 을 만든다. 남은 인쇄 경로는 (12b) 교환 전류의 SOC 모양 하나 · 0 % 끝 둘은 감도 순위 15–21 위(10^−3.6 … 10^−4.4 `[도표·벡터]`) · Cell 1 다중 시작에서 셋이 범위 끝 · 합성 모형 오차 1.2 mV 에서 `s_p,100%` 가 범위 하한 |
| 95호 | `D̂_e` · `κ̂` · `p̂_n` · `p̂_p` · `p̂_sep` | `[재현·대수]` (9a) `D̂_e p̂` · (11a) `κ̂ p̂` 로만 쓰여 `(D̂_e/λ, κ̂/λ, λp̂)` 가 정확한 척도 대칭 — 이 표 식 50(두 전극 동역학 → `R_ct` 하나)과 같은 "곱으로만 들어가는 조합" 이 묶은 뒤에도 하나 남았다(식별 가능한 조합 ≤23) · 사전 상자(`κ̂` ×2.86)가 자를 뿐 없애지 않는다 |
| 96호 Lu 2022 (⚠ 액체 EIS · DFNe 의 집약 모형(LPM) · 닫힌 꼴 소신호 TF) | `n̄e^r/ψ̄` · `κ̄D/ψ̄`(ψ̄ · n̄e^r · κ̄D 는 비로만) | `[인쇄]` "parameters ψ̄, n̄e^r, and κ̄D never appear alone; they always occur as ratios" — `[재현·대수]` 부록 계수(μ₁ ∝ 1/ψ̄ · μ₂ · τ₂ · Λ₃^s 는 비만)에서 (n̄e, ψ̄, κ̄D) → λ(·) 가 상쇄 · 이 표 식 50(곱으로만 들어가는 조합)과 같은 부류의 Plett 계보판(위 95호 셋째 행 `κ̂ p̂` 척도 대칭과 같은 꼴) — 저자는 비선형 시험(PSS 방전[7])으로 ψ̄ 를 따로 잡는다("nonlinearly identifiable but not linearly identifiable" — 증명은 인용 Ref. 2) |
| 96호 | `R_c` ↔ `1/κ̄^s`(옴 직렬 합) | `[인쇄]` "the impact of R_c and 1/κ̄^s on the full-cell impedance are identical; i.e., they cannot be separated in any linear way" — 곱이 아니라 **합** 축퇴 · `[해석]` R̄f^n 도 같은 직렬 골짜기(같은 모형 합성 전체 집합에서 R_c +0.64 ↔ R̄f^n −≈0.6 mΩ `[도표·화소]` · 판독 폭 ±0.3) · 예외 1(`β = 0`)과 달리 관측 이득이 아니라 회로 위치가 0 을 만든다 |
| 96호 | 입력 `Q` · `θ0^r` · `θ100^r`(OCV · 방전 시험[4 · 5]) · 출력 `C̄dl^r` · `k̄0,j^r` | 원전(28호)과 **같은 쪽 끝** — 용량 스케일 · 창은 입력이고 소신호 EIS 는 그 위에서 동역학 · 이중층을 읽는다. 다만 LPM 의 `C̄dl^r`(a_sALC_dl — 식 [1]) · `k̄0,j^r`(전극 전체 교환율 — R̄ct = RT/(F²Σṅ̄0,j))가 **둘 다 활성 계면 면적에 비례** — `[해석·대수]` 면적 손실은 둘을 같은 비율로(`k̄0/C̄dl` 불변) · 순수 k₀ 손실은 `k̄0` 하나 — 아래 DFN 판 표의 `k̂₀ × A_eff` · `R̂_f ÷ A_eff` 와 같은 "둘째 서명" 이 소신호 채널에 있다(단 전극 배정 = τ 순서 가정 · C̄dl = CPE 계수 n_dl 0.90–0.92 · 노화 0) |
| 98호 Raijmakers 2020 (ASSB 박막 · 91호 계보 2020 판 · DC + AC 한 벌 적합) | ρ_Pt ↔ ρ_Li(직렬 옴 합) | `[인쇄]` "Since ρPt and ρLi cannot be separately identified, they are replaced by ρs = ρPt + ρLi" — 96호 R_c ↔ 1/κ̄^s 와 같은 **합** 축퇴를 저자가 스스로 묶은 계보 첫 문장 · 회로 위치가 0 을 만든다(예외 1 과 다른 기구) |
| 98호 | D⁰_Li⊕ · D⁰_e⁻(공통 β(x) — 비 상수) | `[재현·대수]` 모형이 보는 것은 D⁰_p = 2D_Li⊕D_e⁻/(D_Li⊕+D_e⁻)(벌크)와 경계 분배 t_e = D_e⁻/(D_Li⊕+D_e⁻)(식 30.3 · 30.4) 두 조합 · t_e 를 보는 관측(η^p_mt · 농도 단면)은 작은 몫(4C ≈−4 mV `[도표·화소]`) — 26호 `D_e⁻` 10 자릿수 표류(위 26호 행 '0 열')가 이 편 값(5.06×10⁻¹³ · t_e 0.807)에서 t_e → 1 극한으로 간 자리 |
| 98호 | 숨은 면적 인자 × (k₁ˢ · k₂ˢ) · × (c^p_dl · c^n_dl) | 전류 · 축전기 모두 **기하 면적당** — `[해석·대수]` 면적 인자 f_A 가 k(→ i₀)와 c_dl 에 같은 배수로 곱해져 R_ct·C_dl 면적 불변 · 소신호 EIS 에서 '면적 채널' 이 둘째 서명이 되려면 c_dl 이 실제 계면에 비례한다는 truth 전제가 필요(96호 셋째 행 · DFN 판 `k̂₀ × A_eff` 와 같은 꼴 · 이 편은 면적 하나 · 열화 0) |
| 98호 | c_max = EMF 용량 ÷ (F·A·M·Δx 0.5) | 이 표 `Q_th` 자리(용량 스케일)를 **같은 율 묶음 외삽 EMF 의 용량으로 고정**(각주 d · `[재현]` 3.222×10⁴) — 91호 a_max 와 같은 "용량 스케일은 입력" 선택 · 26호가 이것을 적합 변수로 바꿔 ×1.05(위 26호 `D·a_max` 행) |
| 99호 Kim 2019 (ASSB 박막 · 91호 모형 위 상태 추정 · 실험 0) | L · δc₀ · (D_Li⁺ + D_n⁻) → 식 (28) 옴 상수 하나(모형 4 · EKF4) | `[인쇄]` η_mt,k = −LRT/(c_Li⁺F²A(D_Li⁺ + D_n⁻))u_k — 균일 농도 가정이 전해질 둘을 **합 (D_Li⁺ + D_n⁻)** 하나로 묶는다 · `[재현]` 같은 합이 모형 1 의 켜는 순간 η_mt(0⁺)(−6.15 ↔ 그림 −6.21 mV)를 정해 표 1 D_n⁻ 2.1 ↔ 그림 5.1 을 가른다 — 순간값은 합만 본다 |
| 99호 | A · k_pos(식 17 F·A·k_pos) | 면적 · 속도 상수 **한 곱** · A 는 같은 값이 플럭스 경계(식 3 · 4 · 11)에도 — `[재현·대수]` 인쇄 단위로 차원 불일치(C m⁵ mol⁻² s⁻¹) · 수치 i₀ 0.28–0.88 mA · 접촉 손실(A_eff)의 자리는 k_pos 이름 · 추정기에서는 상태도 매개변수도 아님 → SOC 편향 통로(A_eff ×0.5 → 평탄 −0.040 `[재현·가정]`) |
| 99호 | c_max − c_min · M · A(용량 스케일 — c_max · c_min 은 미인쇄) | 이 표 `Q_th` 자리를 **고정 입력**으로(91호 a_max 2.33×10⁴ — 그림 4 폐합) · SOC 정의의 분모 — 상태 추정기가 용량을 모른다(LAM 은 모형 불일치로만) · 원전(28호)과 같은 쪽 끝 |
| 100호 Deng 2021 (ASSB 박막 · 99호 계열 축약 모형(ROM) · Laplace → 3차 Padé · 실험 인용) | 양극 전달함수 묶음 K_s = 1/(A·F·L_p) · τ_s = L_p²/D_Lis + 교환 전류 A·k_pos | `[재현·대수]` 표 II · 식 (7) · (25) 의 양극 출력은 이 셋(+ c_max · c_min · α)으로만 쓰여 **(A, L_p, D_Lis, k_pos) → (λA, L_p/λ, D_Lis/λ², k_pos/λ) 가 정확한 축척 대칭** — 이 표 `τ_d`(L_p²/D_Lis) · 용량 스케일(A·L_p) · `R_ct` 자리(A·k_pos)가 한 방향으로 묶인다: 면적 손실(A ↓)과 두께 · 활물질 손실(L_p ↓)은 서명이 다르지만 D_Lis · k_pos 를 모르면 양극 출력에서 갈리지 않는다 |
| 100호 | 전해질 묶음 K_e = L_e/(4A·F·D_Li⁺) · τ_e = L_e²/D_amb · 비 (D_Li⁺ − D_n⁻)/(D_Li⁺ + D_n⁻) | 위 축척 방향을 고정하는 자리는 A·D_Li⁺ 곱(직류 이득)뿐이다 — 전해질 수송을 따로 알아야 면적이 정해진다(91호: 전해질 넷 \|상관\| ≥ 0.98 한 묶음 — 91호 digest 전사) · `[재현]` 그림이 쓴 τ_e 의 D 는 인쇄 정의(식 21 D_e)의 2 배(D_amb 1.535×10⁻¹⁵ — 1차 표지 −45° @8.19×10⁻³ rad/s) |
| 100호 | c_max − c_min · A · L_p(용량 스케일 — 표 I 인쇄) | 이 표 `Q_th` 자리를 **고정 입력**으로(c_max 2.33×10⁴ · c_min 1.165×10⁴ = 91호 a_max · a_max/2 → Q 9.99 µAh `[재현]`) · 원전(28호)과 같은 쪽 끝 · 축약 모형에 θ · ε_p 손잡이 0 — 용량 변화는 A · L_p · (c_max − c_min) 로만 쓸 수 있다 |
| 101호 Danilov & Notten 2008 (⚠ 액체 전해질 모형 원전 · ASSB 아님 — 26 · 91 · 98 · 100호 SE 수송 식의 유도처) | 정상 묶음 x = I·L/(4F·A·c₀·D₊)(식 37 — η_ss 는 x 하나 · "independent on DPF6−" 인쇄) · 켜는 순간 η₀ ∝ I·L/(A·c₀·(D₊ + D₋))(식 32 — 전도도 묶음) · 비 η_down/η_ss = t₊ = D₊/(D₊ + D₋)(식 42) · 과도 시간 L²/D_amb | `[재현·대수]` 완전 해리 모형의 모든 출력은 I/(A·c₀) · L · D₊ · D₋ 로만 → **면적(전류 밀도) ↔ 염 농도 정확 대칭**(시간 영역으로도 안 깨짐) · 정상만 보면 x 하나(면적 ↔ 두께 ↔ 염 ↔ D₊) · 세 관측(η₀ · η_ss · η_down)이면 c₀ · L · A 를 알 때 D₊ · D₋ 를 가른다 |
| 101호 | 같은 x(0.9017)를 주는 한 매개변수 변경 넷(L · I/A · c₀ · D₊) ↔ 지면 그림 11(C)(해리 δ 0.70) 시간 경과 | `[재현]` L 만 RMS 0.83 mV(I/A 5.49 · c₀ 6.92 · D₊ 5.86) — 시간 척도 L²/D 가 정상 묶음을 깬다 · 이 편 지면의 두 매개변수 상태(표 1 L 2.8×10⁻⁴ ↔ x 0.9017)를 가른 것도 정상 값이 아니라 시간 경과 · 해리 판에서는 평형 k_d ∝ c₀ 가 A ↔ c₀ 대칭을 조금 깬다 |
| 102호 Xie 2008 (⚠ 액체 셀 LCO 박막 확산계수 측정 · ASSB 아님 — 26호 '독립 대조' · 98호 [31]) | GITT · EIS · CV 의 D̃ = 원시 관측 × (Vm/S)²(식 1 · 2 · 5) ↔ PITT 의 D̃ = −(d ln I/dt)·4L²/π²(식 4) | `[재현·대수]` 측정이 정하는 것은 **D̃·(S/Vm)²**(면적 곱 — 29 · 86호 `D·S²`)와 **D̃/L² ∝ 1/τ**(이 표의 `τ_d` 자리) — 둘 다 가정 기하(S 0.64 cm² · L = 질량/이론 밀도 · 미인쇄)로 D̃ 에 환산 · 배향 비 ×12–212 중 PITT 의 ×19 = (1.35/0.31)² · 원시 τ = L²/D̃ 비 ×2.4–4.7 |
| 102호 | 같은 막(#120) · 같은 전위(4.08 V)의 두 τ — EIS(무릎 · R_D·C_lf) ↔ GITT · PITT(L²/D̃) | `[재현·가정]` ≈8–30 s ↔ 1400–3400 s — 한 확산 과정 · L = 두께로는 동시에 안 닫힘 → '측정 τ_d' 가 방법 라벨 · 이 표의 `τ_d` 를 측정값으로 고정하려면 방법 · 창 · 성분(Z′ ↔ −Z″ ×3.1)을 같이 적어야 한다 |
| 103호 Shao 2022 *JES*(무공극 박막 ASSB 역학–전기화학 결합 모형 · 실험 0 — 26호 [14]) | 응력 → 평형 전위 항 V_str = (Ω_c σ_c^h − Ω_a σ_a^h + …)/F(식 26–27 · 64) | `[재현·대수]` 면내 구속 아래 σ_α^h ≈ −2E_α ε_α/(3(1−μ_α)) · ε_α = Ω_α Δc_α/3 → **V_str = A·Δx · A = (2/9F)[E_c Ω_c² c_c^m/(1−μ_c) + E_a Ω_a² c_a^m (dy/dx)/(1−μ_a)] = 0.1858 V**(표 I · 전 SOC 상수) — 기계 매개변수 여섯이 전압에 보이는 묶음 하나 · OCP 정규 용액 항과 같은 꼴(`[재현]` [45] 곡선에서 진폭 ×2.17 로 rms 35.6 → 11.7 mV) |
| 103호 | 두께 방향 응력 σxx = −K(Δl_c + Δl_a)(식 54–56) · '0.6 MPa' | `[재현]` 직렬 컴플라이언스의 99.87 % 가 SE(고분자형 E 0.14 GPa · 2 µm) → σxx ≈ −K_SE × 순 팽창(7.30 nm) · 전압 몫 −0.008 / +0.016 mV — 헤드라인 응력은 관측 이득 ≈0(위 26호 `D_e⁻` 0 열 · 예외 1 과 같은 부류) · 전압에 보이는 것은 면내 반력(σ_h,c 3.16 GPa) |
| 104호 Ansah 2021 *Electron. Mater. Lett.*(InLi \| Li₆PS₅Cl \| LiCoO₂ 1D FEM 매개변수 쓸기 · 자기 측정 0 — 26호 [9]) | 양극 확산 쓸기 D_Lis 10⁻¹⁸–10⁻¹¹ m² s⁻¹ × 0.1 · 1 C(그림 8) ↔ 두께 쓸기 L_c 100–600 µm(그림 3–5) | `[재현·대수]` 평면 정전류 확산의 출력은 τ = 3600·D/(n·L²) 하나(이 표의 `τ_d` 자리 — D ↔ L² ↔ 율 한 묶음) · 그림 8 은 그 꼴(0.1 C 저 D 구간 용량 ∝ D · 1 C 곡선은 ≈한 자릿수 오른쪽)이고 역산 길이 **≈1.0 µm**(0.1 C 네 점 0.96–1.04 — `[재현·가정]` 포화 = 완전 이용) ↔ 인쇄 L_c 200 µm 면 이용률 0.12 % · 같은 묶음이면 두께 쓸기는 용량 ∝ 1/L 인데 그림 3 은 ∝ L — **두 쓸기가 같은 묶음 위에 있지 않다**(저자 구조 미인쇄) |
| 104호 | 고상 최대 농도 쓸기 C_max(그림 7) ↔ 그림 2 사이클별 모형 곡선 | `[도표·화소]` 용량 = 0.0436·(C_max − 218) · 처음 ≈10 mAh g⁻¹ 전압 불변 → C_max = 이 표의 `Q_th`(용량 스케일) 자리 · 그림 2 사이클별 곡선은 Q 5 mAh g⁻¹ 에서 60–130 mV 낮아 `Q_th` 하나로 안 나는 꼴 — 동역학 · 수송 묶음이 같이 움직였다(맞춘 것 인쇄 0) |
| 105호 Barai 2021 *Chem. Mater.*(NMC622 · LCO \| LLZO 2D 격자 스프링 + 계면 BV · 자기 측정 0 · 실험 대조 = 그림 5 한 곡선(Wang 2019 추출) — 53 · 75 · 83 · 94호 지목) | 박리 분율(입도 · 상한 · 공극 쓸기 — 역학이 계산) ↔ i₀ 쓸기 0.2–5.25 A m⁻²(그림 S4) | `[인쇄]` 식 (1) R_ct = (A₀/A_f)·R_gT/(i₀F) — 계면 박리가 **위 '카드 물음' 표 셋째 줄(표면 일부 접촉 손실 · `k·A_eff` 곱)** 자리에 그대로 들어간다: 전기화학 출력은 `A_f·i₀` 하나(`[재현·대수]` BV 의 전류 밀도는 I/A_f — 박리 d 와 i₀ 는 (1 − d)·i₀ 로만 보인다) · `[인쇄]` 그림 S4 캡션 "interfacial delamination is independent of the exchange current density" — i₀ ×26 동안 분율 불변 · 감쇠만 움직임 = 두 손잡이가 따로 보인 것은 역학이 분율을 계산했기 때문이지 출력이 가른 것이 아니다 · NMC 는 Tafel 영역(i/i₀ 5–35)이라 박리 몫이 Δη ≈ (2RT/F)·ln(A₀/A_f) — 율과 무관한 상수 이동(`[도표·화소]` 분율 0.820 · 0.614 · 0.658 · 0.574 → `[재현·대수]` 86.8 · 49.0 · 55.4 · 44.1 mV · 1 · 3 · 5 · 7 A m⁻²) · 입자 · 고립 · `Q_th` 항 0 — LAM 손잡이 자체가 없다(접촉 손실 = `R_ct` 묶음 안에서만) |
| 107호 Ruess 2020 *JES*(NCM811 LEB ↔ ASSB 실험 — 18 · 29 · 38 · 56 · 82 · 87 · 93호 지목) | 정전류 이완 · EIS 겉보기 D(A₀ = BET) | 데이터가 보는 것은 A√D̃ — `D·(A_eff/A₀)²`(= 이 표의 `1/τ_d` 자리 · L = V/A). 저자 정의식은 지수 1(`[인쇄]` D̃·A/A₀ — Z_W 로는 2). 29호 `D_LIB` 수입의 원형(액체 ↔ 고체 D 차 = 면적)이고, 같은 지면이 액체 기준 면적의 균열 성장을 경고한다 |
| 107호 | 유한 ↔ 반무한 이완(식 5 ≡ 6 꼴) | `[인쇄]` "one could not reliably differentiate between a finite and a semi-infinite relaxation even from a good fit" — `τ_d` 가 펄스 길이로만 여기되는 방향(28호 비식별 조건 `β = 0` 과 같은 부류: 여기가 그 방향을 안 건드린다) · 설계(t_pol 쓸기)로 판정 → ASSB 는 100 h 까지 하한(τ > 200 h)만 |
| 109호 Neumann 2020 *ACS AMI*(β-Li₃PS₄ \| 무탄소 NMC622 \| Li 금속 3D 해상 BEST + CT · 자기 실험 — 27 · 53 · 56 · 73 · 94호 지목) | (활성 면적 × i00) — i00 를 첫 사이클 뒤 EIS(R_Ca 66 Ω cm²)에 θ = 1 로 손 맞춤 · 면적 = 기하 표면 복셀 비활성(시나리오 0–75 %) | `[인쇄]` 저자가 축퇴를 문장으로 — "the formation of passivating phases has a similar influence on the impedance as the loss of particle contact area" · `[재현·가정]` 3D 면적 효과는 균일 곱(R_ct ∝ 1/θ)의 1/5–1/19 — 이 표 묶음의 '항등' 이 해상 모형에서 '같은 꼴 · 다른 크기' 로 바뀐다(같은 11 사이클 호에 θ 라벨 ≈40 ↔ ≈80 %) · 식별 실행 0 · `j₀` 대조 0 |
| 115호 Kazemi 2019 *SSI*(ASSB 박막 · 91호 계보 가운데 편 · 문헌 자료 둘에 따로 적합) | 양극 D_Li(x)(마디 넷) ↔ 두께 M ↔ c_max | `[재현·대수]` 끝 용량 분율 = f(G) · G = j·M/(F·c_max·D) · EMF 용량이 c_max·M 고정 ⇒ 자료가 보는 것은 **D/M²**(이 표의 `τ_d` 자리) · NDB 두께가 지면 안에서 1.8 ↔ 3 µm → D ×2.78 · `[재현·가정]` 끝 용량 열둘 근사 재풀이 폐합(1.8 µm) · DNN 은 끝 용량 기준 상수 D 로도 남(x 의존의 정보는 NDB 에만) |
| 115호 | c_max = 같은 자료 용량 ÷ (F·M·Δx 0.5) · 고립 면적 분율 f | 이 표 `Q_th` 자리를 **같은 자료 EMF 용량으로 고정**(91 · 98호와 같은 선택 · `[재현]` 23,437 · 48,546 ↔ 표 23,300 · 48,760) · `[재현·대수]` 1D 평면에서 고립 면적 f 는 c_max·f 로 정확히 흡수 — 'packing density · electro-activity' 해석이 이 한 수의 이름 |
| 115호 | 전해질 넷 δ · c₀ · D_Li⁺ · D_n⁻ | `[재현]` t₊ 0.990(D_n⁻ = D_Li⁺/100 두 열 같은 비)에서 농도 몫 −0.2 mV(DNN 51C — NDB 5 mA 는 −0.9) → **σ ∝ δc₀(D_Li⁺ + D_n⁻) 하나**(99호 식 (28) 옴 상수 행과 같은 합) · σ 는 BV 둘(k 인쇄 0)과 직렬 합으로만 · 같은 자료 91호 표와 이름 값 ×0.012–×6.7 · σ ×0.22 |
| 116호 Shao 2022 *Energy*(ASSB 1D 박막 결합 모형 · 접촉 인자 κ · Persson 사상) | 양극 κ_x1 ↔ c^m_c(정규화 확산 κ·c^m/I) | `[재현·대수]` 유속 ×1/κ(이 지면 인쇄 0)면 양극 부분계는 κ·c^m/I 하나 — 이 표 `Q_th` 자리(용량 스케일)와 같은 꼴 · 깨는 항 = 응력 Ω E c^m · i₀ ∝ c^m(수 mV) · 용량 t_end = 556.4κ − 49 s(그림 6(a) · 8) |
| 116호 | κ ↔ k(BV) · σ₀ ↔ 1/E* ↔ θ^−1.23 ↔ A₀^0.615 | `[재현·대수]` 식 (25) i₀/κ ∝ k/κ — 식 50 꼴의 한 소신호 저항에 κ 와 k 가 한 몫(원전 106호 식 (17) 은 곱 γ·k) · κ(σ₀) = erf(√(σ₀/s)) · s = π·E*·I 한 묶음 — 압력 · 탄성 · 스펙트럼 · 명목 면적이 한 열 |

## ★ DFN 판 (2026-10-02, 95호 Khalik 2021 — ⚠ 액체 · 도구)

`raw/papers/khalik2021_dfn-grouping-sensitivity-parameter-estimation.md` (Khalik · Donkers · Sturm · Bergveld 2021 *J. Power Sources* 499, 229901 — 27호 [27] · 4차 묶음 파일 55).
원전(28호 SPM)과 같은 계보의 **DFN 묶음**이다 — 원 35(표 2 "a" 표시 34 + `A`) → 24(Q + 창 4 + 19) `[인쇄]` · `[재현]`.
출력은 24 묶음의 함수다(구성 증명). 24 의 식별성은 증명되지 않았다(위 적용 표 95호 셋째 행의 척도 대칭 · `α_c = 1 − α_a` 가정).

### 카드 물음을 DFN 묶음에 올리면 (`[해석·대수]` — 원문 명제 아님 · 이 편은 열화 · 접촉 0)

| 기구 | 정규화 DFN 묶음에서 | 위 SPM 표와 |
|---|---|---|
| 표면 접촉 손실 `A_eff` | `k̂₀ × A_eff` · `R̂_f ÷ A_eff`(막 저항은 국소 플럭스에 걸림) — **`k̂₀R̂_f` 불변** | SPM 은 `τ_k` 하나 · DFN 은 두 묶음에 같이 — 원리상 "곱 일정으로 같이 움직임" 이 둘째 서명 |
| 순수 `k₀` 손실 · 막 성장 | `k̂₀` 하나 · `R̂_f` 하나 | — |
| 입자 통째 비연결 `u`(= `ε_s` 형 LAM) | 창 폭(전극 용량 `3Q/Δs`) · `R̂_f`(÷u) · `σ̂`(×u) | SPM 은 `Q_th` 와 항등 · DFN 은 `R̂_f` · `σ̂` 가 붙는다 |
| `c^max` 형 LAM(입자는 남고 자리만 줄어듦) | 창 폭 하나 | `ε_s` 형과 `R̂_f` · `σ̂` 두 서명만큼 다르다 |
| **양극**(이 편 `R̂_f,p` 범위 [0, 0]) | `A_eff` 는 `k̂₀,p` 하나 · `u` 는 창 폭 + `σ̂_p`(감도 Cell 1 17 위 · 10^−3.79 `[도표·벡터]`) | **`u` ≈ `LAM_PE`** — SPM 판 항등이 범위 선택 덕에 거의 그대로(음극은 `R̂_f,n` 이 자유라 근사 축퇴) |

⇒ 묶음은 곱을 **선언**한다: 곱을 한 매개변수로 바꾸면 그 묶음은 식별 대상이 되지만 곱의 두 인자(`D ↔ R²` · `k₀ ↔ A_eff`)는 입력 쪽으로 넘어간다 — 카드 물음(`A_eff` · `u` ↔ `LAM_PE`)은 그 넘어간 쪽에 있다([[assb-lampe-contact-product-degeneracy]] 일흔여덟 번째 적용).

### 원전(28호)과 반대쪽 끝 — 식별 집합에 모드 좌표가 있다

28호는 용량 스케일 · 정렬을 입력으로 뺐다(위 "왜 중요한가"). 95호는 창 네 끝점을 식별 집합 안에 넣었고, 그 좌표가 약한 쪽이었다 — 경우 1(셀 EMF 만) 평형 채널 무정보(인쇄) · 0 % 끝 둘은 감도 순위 12 개 밖 · Cell 1 범위 끝 셋 · 합성 모형 오차에서 `s_p,100%` 0.418 → 0.22(범위 하한) `[도표·벡터]`.
경우 2(분해 OCP 고정 + 창 맞춤)는 우리 α·β 와 같은 연산이다 — [[halfcell-ocp-shape-invariance]] · [[halfcell-window-parametrization-lineage]] 여덟 번째 축.

## 한계 (이 페이지가 주장하지 않는 것)

- **비선형 SPM 의 식별성은 원전에 없다** — 모든 결론이 DoD 한 점 근방 선형화 위다(`[인쇄]` 비선형 동역학은 향후 과제).
- 원전의 실제적 식별성은 **등고선 그림**이다 — FIM · CI · 프로파일 수치 0. 정량 도구는 [[constrained-crb-identifiability]] · [[near-optimal-set-width-measurement]] 쪽에 있다.
- **ASSB 에 SPM 이 맞는다고 하지 않는다** — SPM 은 전해질 수송을 무시한다. ASSB 복합양극은 고체전해질 이온 수송이 지배 인자일 수 있다(27호).
- 입자 비연결 ≡ LAM 은 **묶음 대수**다. 비연결 입자가 느리게라도 방전되는 부분 연결은 이 표 밖이다.
- **DFN 판(95호)의 `u` ≈ `LAM_PE` 는 범위 선택(`R̂_f,p` [0, 0]) 위의 묶음 대수다** — 이 편은 열화 · 접촉을 다루지 않고, 남은 척도 대칭 · `α_c` 가정은 인쇄 식 위의 `[재현·대수]` 이다(저자 툴박스 이산화 미확인).
- **96호의 `C̄dl` · `k̄0` 면적 서명도 모형 정의(식 [1] · 그림 1) 위의 대수다** — 그 편은 노화 · 접촉을 다루지 않았고, 전극 배정이 τ 순서 가정이며 C̄dl 이 CPE 계수라 면적 비례가 n_dl 과 섞인다. 비 구조의 척도 불변은 부록 계수 위의 `[재현·대수]` 다.
- **98호의 행들은 인쇄 식 위의 대수다** — 그 편은 식별성 계산을 하지 않았고(ρ 문장 하나), 면적 인자는 모형에 없는 변수(우리 `[해석·대수]`)이며, 경계 분배의 관측 감도는 판독 몫(η^p_mt ≈−4 mV `[도표·화소]`) 수준의 근거다.
- **99호의 행들은 인쇄 식 위의 대수와 우리 재풀이다** — 그 편은 식별성 계산을 하지 않았고(관측성은 평탄 논증), 손잡이 편향 예시(A_eff ×0.5)는 i₀ 한 점(10C · 중간 SOC) 위의 `[재현·가정]` 이다.
- **100호의 행들은 인쇄 식 · 표 위의 우리 대수다** — 그 편은 묶음 목록 · 식별성 계산을 하지 않았고('lumped-parameter model' 이름만), 축척 대칭은 양극 출력만 본 것이며 전해질 쪽 고정은 수송 계수를 따로 안다는 가정 위다.
- **101호 행은 액체 전해질 모형 원전의 닫힌 꼴과 우리 재풀이다** — 그 편은 식별성을 말하지 않았고(식 (42) 't₊ 를 재는 도구' · 식 (37) 'D₋ 무관' 두 문장), 묶음 가르기는 그림 화소 판독(±0.9 mV/px) 위의 한 매개변수 변경 넷 비교다(동시 변경 · 해리 선택 값 미시험) · 전극 · 접촉 0 이라 이 표의 양극 묶음과 직접 겹치지 않는다.
- **102호 행은 액체 셀 측정 편의 닫힌 꼴 위 우리 대수 · 재현이다** — 그 편은 묶음 · 식별성을 말하지 않았고(방법 비교 · σ 대조만), 시간 상수 대조는 화소 판독 · 반사 경계 유한 Warburg · L = 두께 가정 위의 `[재현·가정]` 이다.
- **103호 행은 모형 편의 인쇄 식 위 우리 대수 · 층 평균 닫힌 꼴 재현이다** — 그 편은 묶음 · 식별성을 말하지 않았고, 저자 그림은 T 298 K · i₀ 의 c_Li⁺ mol L⁻¹ 로만 닫힌다(인쇄 T 333 K · SI 면 rms 58 mV — 우리 재현) · 열화 · 접촉 0 · 묶음 A 의 크기는 면내 강체 구속 가정에 매달린다.
- **104호 행은 FEM 쓸기 편의 인쇄 식 위 우리 대수 · 래스터 화소 판독 · 해석 급수 역산이다** — 그 편은 묶음 · 식별성을 말하지 않았고(`sensitiv*` 0), 평면 정전류 · 표면 포화 차단 · 포화 = 완전 이용 가정 위의 `[재현·가정]` 이며, 저자 COMSOL 구현(≈1 µm 길이의 정체 · 사이클별로 바꾼 것)은 미인쇄다.
- **105호 행은 인쇄 식 (1) 위 우리 대수 · 래스터 화소 판독이다** — 그 편은 박리 ↔ i₀ 를 묶음이나 식별성으로 말하지 않았고(`identif*` · `sensitiv*` 0), Δη 는 대칭 BV · 남은 면 균일 · 인쇄 i₀ 0.2 A m⁻² 가정 위의 `[재현·대수]` 다. 보충 자료가 인쇄한 i₀(NMC 0.2 · LCO 2.0 A m⁻²)와 R_ct 역산값(0.1034 · 1.034 — ×1.934)이 어긋나므로(105호 digest ★(e) · 재현 R1) 절대 mV 는 그 가정 하나만큼 흔들린다.
- **107호 행은 실험 편 인쇄 식 · 그림 위 우리 대수다** — 이 편은 묶음 · 식별성을 말하지 않았고(`identif*` 1 — 초록 일반 낱말 · 이 셈은 요약본에 없어 2026-12-24 대조에서 다시 못 셌다), 겉보기 D 지수는 Z_W 정의에서 유도한 것이다.
- **115호 행 셋은 양극 · 전해질 부분계의 대수와 끝 용량 근사 재풀이(표면 차단 — `[재현·가정]`)다** — 이 편은 묶음 · 식별성을 말하지 않았고(`identif*` 0 회), 저자 모형 전체(전압 곡선)는 k₁ˢ · k₂ˢ · E_eq 가 인쇄되지 않아 풀지 않았다.

## 관련

- [[assb-contact-loss-vs-lampe]] — Q4 의 도구 칸(28호).
- [[assb-sensitivity-sweep-vs-identifiability]] — 세 줄 표의 셋째 줄 원전.
- [[assb-lampe-contact-product-degeneracy]] — `A_eff·k` 곱의 액체 SPM 판 원형(식 18 · 26).
- [[fitting-degeneracy]] — flat valley 일반형. 원전 Fig. 2 가 그 2 차원 그림이다.
- [[constrained-crb-identifiability]] — 모드 축(`β`·`x⁰` 쪽)의 식별성을 수치로 재는 틀.
