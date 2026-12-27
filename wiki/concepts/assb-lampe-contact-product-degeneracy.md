---
title: "복합양극 동역학 항의 곱 축퇴 — LAM_PE 와 접촉 손실이 A_eff·ε_p/R_s 한 조합으로만 들어간다"
description: "In a published composite-cathode ASSB P2D model the Butler-Volmer denominator sees only the product A_eff x eps_p / R_s, so active-material loss, contact-area loss and particle radius are not separately identifiable from a discharge curve; a second, experimental paper (three-electrode EIS + transmission-line model) stands on the same product and assigns all of it to the exchange current density; a third one prints both the resistance and the capacitance and so lets the product be broken - by us, not by its authors"
created: 2026-09-22
updated: 2026-12-27
type: concept
tags: [assb, battery, degradation, research]
sources: [raw/papers/wang2018_li-metal-se-interface-resistance-adhesion.md, raw/papers/shao2022_coupled-electrochemical-mechanical-contact-loss-pressure-assb.md, raw/papers/kazemi2019_thin-film-assb-model-accuracy-improvement.md, raw/papers/jung2020_ni-rich-compliant-microstructure-ncm-assb.md, raw/papers/han2021_single-vs-polycrystalline-nca-sulfide-halide-se.md, raw/papers/kim2017_infiltration-solution-processable-se-conventional-electrodes.md, raw/papers/kasemchainan2019_critical-stripping-current-void-dendrite-li-anode.md, raw/papers/zhang2017_carbon-additives-lgps-ssb-decomposition.md, raw/papers/neumann2020_interfacial-effects-thiophosphate-assb-model.md, raw/papers/takada1996_oxysulfide-glass-solid-state-lithium-battery.md, raw/papers/ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte.md, raw/papers/tian2017_contact-area-loss-assb-simulation.md, raw/papers/barai2021_cathode-llzo-delamination-lattice-spring-capacity-fade.md, raw/papers/ansah2021_assb-fem-parametric-sweep-thickness-diffusivity.md, raw/papers/shao2022_thin-film-assb-mechano-electrochemical-stress-partial-molar-volume.md, raw/papers/xie2008_lco-thin-film-orientation-diffusion-gitt-pitt-eis.md, raw/papers/danilov2008_liquid-electrolyte-transport-electroneutrality-dissociation.md, raw/papers/deng2021_assb-reduced-order-model-pade-polynomial.md, raw/papers/kim2019_assb-ekf-soc-estimation-weak-observability.md, raw/papers/raijmakers2020_thin-film-assb-model-double-layer-dc-ac-joint-fit.md, raw/papers/koerver2018_chemo-mechanical-expansion-molar-volume-ocv-pressure-stress.md, raw/papers/lu2022_nondestructive-eis-lumped-dfne-parameter-estimation.md, raw/papers/khalik2021_dfn-grouping-sensitivity-parameter-estimation.md, raw/papers/schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode.md, raw/papers/bielefeld2023_useful-models-ssb-simplicity-perspective.md, raw/papers/firouz2020_hammerstein-wiener-multisine-bla-nonlinearity-assb.md, raw/papers/danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit.md, raw/papers/truong2025_calendar-vs-cycle-aging-protocols-drt-assb.md, raw/papers/zhang2024_all-electrochem-active-si-li21si5-anode-assb.md, raw/papers/li2025_si-anode-fracture-size-threshold-stack-pressure-assb.md, raw/papers/minnmann2022_designing-cathodes-cam-ssb-perspective.md, raw/papers/kim2023_argyrodite-coated-ncm-normal-pressure-assb.md, raw/papers/wang2024_fast-kinetics-hierarchical-catholyte-anode-design-ssb.md, raw/papers/oruemendizabal2023_multiconfiguration-geis-drt-nmc622-lpscl-li-interfaces.md, raw/papers/jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm.md, raw/papers/schlautmann2023_lpscl-particle-size-distribution-composite-transport.md, raw/papers/xu2024_pressure-effects-countermeasures-ssb-review.md, raw/papers/okasinski2020_edxrd-profiling-coin-cell-uneven-compression-lateral-gradients.md, raw/papers/li2020_synchrotron-operando-depth-profiling-soc-gradients-thick-nmc811.md, raw/papers/buchberger2015_graphite-nmc111-aging-xrd-ca-li-loss-pgaa-impedance.md, raw/papers/shi2020_particle-size-ratio-cathode-utilization-assb.md, raw/papers/davis2021_operando-microscopy-graphite-lpscl-composite-current-focusing.md, raw/papers/naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map.md, raw/papers/park2021_fictitious-phase-separation-electro-autocatalysis-layered-oxides.md, raw/papers/minnmann2021_charge-transport-bottlenecks-tlm-ncm622-lpscl.md, raw/papers/ishidzu2016_ncm-ni-fraction-lattice-volume-change-cycle-fade.md, raw/papers/jung2015_sulfide-assb-bulk-type-issues-challenges-review.md, raw/papers/zaghib1999_lto-negative-electrode-spe-polymer-li-ion.md, raw/papers/kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking.md, raw/papers/chen2013_sofc-miec-composite-electrode-percolation-theory.md, raw/papers/kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft.md, raw/papers/debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density.md, raw/papers/nam2018_dry-vs-slurry-mixed-electrodes-binder-gitt-coverage.md, raw/papers/yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode-si.md, raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd-si.md, raw/papers/koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps.md, raw/papers/zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb.md, raw/papers/zhang2017_in-situ-pressure-electrochemical-expansion-assb.md, raw/papers/masias2019_elastic-plastic-creep-mechanical-properties-lithium-metal.md, raw/papers/zhang2025_pressure-free-si-li21si5-double-layer-anode-assb.md, raw/papers/li2025_stack-pressure-critical-importance-perspective.md, raw/papers/asheri2023_data-driven-multiscale-ssb-delamination-surrogate.md, raw/papers/bielefeld2020_effective-ionic-conductivity-binder-composite-cathode.md, raw/papers/bielefeld2022_voids-kinetics-morphology-composite-cathode-fem.md, raw/papers/hlushkou2018_void-space-ion-transport-composite-cathode.md, raw/papers/neumann2021_garnet-3d-structure-grain-boundary-transport.md, raw/papers/ren2023_oxide-ssb-composite-cathode-architecture-perspective.md, raw/papers/oh2025_mgsigr-overcharge-low-np-ratio-low-pressure-assb.md, raw/papers/illig2012_charge-transfer-contact-resistance-lfp-drt-ecm.md, raw/papers/miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb.md, raw/papers/barai2018_measurement-timescale-internal-resistance-methods.md, raw/papers/dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer.md, raw/papers/solchenbach2016_gold-wire-micro-reference-electrode-liquid-t-cell.md, raw/papers/schlenker2020_li6ps5cl-li-metal-lifetime-three-electrode.md, raw/papers/hertle2023_micro-reference-electrode-lithiated-gold-wire-assb.md, raw/papers/jin2015_lithium-silicide-anode-electrode-design-assb.md, raw/papers/fukunishi2023_graphite-three-electrode-impedance-cyclability.md, raw/papers/santhosha2019_indium-lithium-electrode-phase-formation-redox-potential.md, raw/papers/nam2018_three-electrode-assb-failure-modes-li-in-depletion.md, raw/papers/ikezawa2020_lto-reference-electrode-assb-three-electrode-eis.md, raw/papers/sakka2022_pressure-3d-structure-composite-cathode-xct.md, raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd.md, raw/papers/li2024_assb-composite-cathode-model-contact-area-edl.md, raw/papers/thelen2024_probabilistic-ml-battery-health-review.md, raw/papers/roman2021_ml-pipeline-soh-estimation-uncertainty.md, raw/papers/liang2026_pulse-excitation-active-bms-comment.md, raw/papers/zhang2025_low-pressure-assb-challenges-strategies-review.md, raw/papers/bicer2025_ssb-chemistry-bms-thermal-assembly-critical-review.md, raw/papers/chien2023_ici-rapid-solid-state-diffusion-coefficient.md, raw/papers/park2024_asymmetric-kinetics-low-mass-loading-nmc111-latp-li-metal.md, raw/papers/yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode.md, raw/papers/bizeray2019_spm-identifiability-parameter-estimation.md, raw/papers/huo2025_assb-cathode-lampe-coupled-aging-model.md, raw/papers/ramanayagam2026_stack-pressure-three-electrode-assb-impedance.md, raw/papers/vadhva2021_eis-for-assb-theory-methods.md, raw/papers/kouhestani2022_phm-solid-state-batteries-perspective.md, raw/papers/yanev2024_li-in-alloy-anode-kinetic-limitations.md, raw/papers/fukunishi2023_ncm523-three-electrode-impedance-degradation.md, raw/papers/yoshida2024_four-electrode-assb-cell-li-transport.md, raw/papers/chang2020_embedded-in-reference-electrode-assb-limiting-factors.md, raw/papers/sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode.md, raw/papers/strauss2018_cathode-particle-size-inactive-fraction-assb.md, raw/papers/koerver2017_capacity-fade-interphase-chemomechanical-ncm811-lps.md, raw/papers/stavola2023_lithiation-gradients-tortuosity-thick-nmc111-argyrodite.md, raw/papers/zhou2025_tailored-cathode-microstructure-low-pressure-assb.md, raw/papers/iwakiri2024_new-ssb-model-parameter-estimation-sensitivity.md, raw/papers/sinzig2024_p2d-validity-ssb-global-sensitivity.md]
confidence: medium
explored: false
verificationStatus: verified
verifiedAt: 2026-12-24
verifiedBy: agent
claimType: theoretical
evidenceScope: multi-source-primary
---

# 복합양극 동역학 항의 곱 축퇴 (`A_eff · ε_p / R_s`)

> `assb` 축의 **일곱째** 개념 페이지다 (`index.md` 순서). 닻은 [[assb-contact-loss-vs-lampe]].
> 앞 여섯 중 접촉 · 압력을 다루는 넷: [[composite-cathode-percolation-utilization]] (`θ_AM`) ·
> [[assb-apparent-capacity-decomposition]] (3 항 분해) ·
> [[assb-pressure-reapplication-separation-test]] (압력 되돌림) ·
> [[assb-stack-pressure-operating-window]] (압력 창).
>
> ★ **이 페이지가 앞 넷과 다른 점**: 앞 넷은 *현상*(접촉 손실이 존재한다)을 다룬다.
> 이 페이지는 *역문제*(그 존재량이 유일하게 정해지는가)를 다루고,
> **그 답이 "아니다" 라는 것을 출판된 모델의 인쇄된 식에서 손으로 보인다.**

## 어디서 왔나

Huo et al. 2025 (*J. Power Sources* **627**, 235830, raw:
`raw/papers/huo2025_assb-cathode-lampe-coupled-aging-model.md`) 는 이 계보에서
**실험과 파라미터 식별을 한 논문 안에서 잇는 첫 편**이고, 그래서 처음으로
**열화 모드의 지분 자체를 적합으로 정한다** (`ε_p` 하나를 푼다).
그 논문의 Table 1 · Table 3 만으로 아래가 나온다.

> ★ **2026-09-23 정정 (37호 — 9호가 위임한 원전)**: 9호의 모델 · PSO · `A_eff` 정의는 Li et al. 2024 (*eTransportation* 20, 100315,
> `raw/papers/li2024_assb-composite-cathode-model-contact-area-edl.md`) 에서 왔다. 그 편 Table 1 의 `A^p_eff` 0.4938 · `A^n_eff` 0.4095 는 **출처 각주가 없고**
> 복합양극 조성이 다른(38 ↔ 56 wt%) 9호 값과 **네 자리 같다** — 아래 "9 배" 표의 `A^p_eff` 는 적합값이 아니라 **"출처 없는 상속값"** 으로 읽는다.
> 그리고 아래 "9 배" 의 `R_s` ≈9.4 µm 도 두 편에 공통이다(37호 SI SEM 도 입자 반경 ≈0.5–1.5 µm). 원형 모델의 식으로는 곱이 **`A_eff · k_p · ε_p / R_s`** 이고 그중 `A_eff ↔ k_p` 는 정확한 항등이다(아래 §스무 번째 적용).

## 정의 — 데이터가 보는 조합

원전 Table 1 의 **인쇄된 식**을 그대로 옮기면 (`[인쇄]`):

```
BV 전류밀도    j^p_ct = (I − I^p_dl) / ( A^p_eff · a_{s,p} · A · L_p )
비표면적       a_{s,p} = 3 · ε_p / R_s
```

따라서 (`[해석]`, 이 조합은 원전이 쓰지 않는다):

```
            ★  과전압 η^p_ct 가 보는 것은   A^p_eff · ε_p / R_s   한 조합뿐이다  ★
```

`A^p_eff`(유효 접촉 면적비) · `ε_p`(활물질 부피분율) · `R_s`(입자 반경)
**셋이 동역학 항에서 완전히 축퇴한다.** 세 값을 각각 `c`·`1/c`·`1` 배 해도,
또는 `1`·`k`·`k` 배 해도 계면 동역학은 **정확히 같다**.

## 축퇴를 깨는 채널은 셋뿐이고, 하나만 강하다

| # | 채널 | `ε_p` 가 들어가는 방식 | 세기 |
|---|---|---|---|
| ① | **용량** `Q_max = ε_p·A·L_p·c^p_max·F·Δθ_p` | `ε_p` 단독 (× `c^p_max`·`Δθ_p`) | **압도적** — 방전곡선의 길이 |
| ② | 고체확산 BC `D_p·∂c_p/∂r\|_{R_s} = −I/(a_{s,p}·A·L_p·F)` | `ε_p / R_s` (**`A_eff` 없음**) | 약함 — 농도 분극에만 |
| ③ | `κ_eff = κ_se · ε_se^brug`, `ε_se = 1 − ε_p` | `ε_p` 단독 | 약함 + **정의가 모호**(아래 ⚠) |

`[해석]` **그러므로 방전 V–Q 곡선 하나를 맞추는 절차에서 식별되는 것은 사실상
"용량 ÷ 신품 용량" 이다.** `ε_p` 에 붙은 "positive active material 의 부피분율"
이라는 물리 이름은 **모델이 붙여 준 것**이지 데이터가 가른 것이 아니다.
용량을 같은 만큼 줄이는 어떤 기구든 — 접촉 손실, 균열에 의한 고립, 구조 열화,
코팅 열화, 리튬 재고 손실 — **같은 `ε_p` 를 낸다.**

이것은 [[fitting-degeneracy]] 의 **flat valley** 를 1 차원에서 본 형태다.
액체셀의 `(α_PE, β_PE)` 축퇴와는 **자리가 다르다**: 저쪽은 *용량축 좌표끼리*,
여기는 **용량축 스케일 ↔ 동역학 면적**이다.

## ★ 원전 안에서 이미 9 배로 흔들린다 (`[재현]`)

원전이 인쇄한 값과 원전의 SEM 이 서로를 배반한다.

| | 값 | 출처 |
|---|---:|---|
| `A^p_eff` | **0.4938** | `[인쇄]` Table 3 |
| `ε_p` (fresh) | **0.321** | `[인쇄]` Table 3 · Eq. (2) |
| `R_s` | **9.466 µm** | `[인쇄]` Table 3 |
| `a_{s,p} = 3ε_p/R_s` | **1.017e5 m⁻¹** | `[인쇄]` Table 3 (✓ `[재현]` 검산 일치) |
| **SEM 의 NCM 입자 반경** | **≈1.05 µm** | `[재현]` Fig. 5a 픽셀 계측, 스케일바 0.8 µm = 40 px |

```
표의 조합            A_eff · a_{s,p} = 0.4938 × 1.017e5 = 5.02e4 m⁻¹
SEM 의 R_s 를 쓰면   a_{s,p} = 3×0.321/1.05e-6       = 9.17e5 m⁻¹
같은 곱을 맞추려면   A_eff = 5.02e4 / 9.17e5         = ★ 0.055
```

→ **"유효 접촉 면적비" 가 `0.055` 와 `0.494` 사이를 9 배로 움직인다.**
어느 쪽도 데이터가 배제하지 않는다. 원전은 `[인쇄]` "retaining the **actual
physical significance** of the parameters" 라고 쓴다.

⚠ **한계**: 입자 경계는 저자가 그린 초록 원으로 잡았고 SEM 은 표면 투영이라
최대 단면이 아닐 수 있다. 9 배를 뒤집으려면 원이 실제 입자의 1/9 이어야 한다.
단결정 NCM811 의 통상 크기(2–5 µm)도 SEM 쪽과 일치한다.

## ★ 두 번째 결과 — 열화를 한 노브로 돌리면 LAM 과 율 손실이 섞인다

원전은 노화 단계마다 **`ε_p` 하나만** 다시 적합한다. 그런데 `ε_p` 가 줄면
`a_{s,p} = 3ε_p/R_s` 도 같이 줄어 **분극이 커지고 컷오프에 더 일찍 닿는다.**

`[재현]` (원전 Eq. (2) + Fig. 7c/8c 판독):

| 셀 | `Δε_p/ε_p` | `ΔSOH` | **증폭** |
|---|---:|---:|---:|
| A (125 cyc) | 14.28 % | `[도표]` 22.9 % | **1.60** |
| B (140 cyc) | 7.44 % | `[도표]` 9.8 % | **1.32** |

`[해석]` **원전이 "활물질 손실" 이라 부르는 용량 감소의 ≈37 %(A 기준)는
모델 안에서조차 활물질 손실이 아니라 같은 노브가 만든 율 특성 저하다.**
그리고 증폭이 상수가 아니다(1.60 vs 1.32) — 동작점에 의존한다.

이것은 [[assb-apparent-capacity-decomposition]] 의 3 항 분해
(`Q_apparent = θ_AM · η(i) · Q_material`) 에서 **`θ_AM` 과 `η(i)` 가 한 파라미터에
묶여 버린** 경우다. 2호(Clausnitzer)에서 세운 **율 스윕 분리 시험**이 그대로
처방이 된다: **같은 데이터를 `i → 0` 으로 한 번 더 돌리면 `η` 성분이 사라진다.**

## ⚠ 세 번째 — `ε_se` 의 처리가 어느 쪽이든 모델이 깨진다

원전 신품에서 `ε_p + ε_se = 0.321 + 0.679 = 1.000` (정확). 노화 중 `ε_p` 가 줄 때:

- **`ε_se = 1 − ε_p` 를 유지하면**: `[재현]` `ε_p = 0.2752` → `κ_eff` 가
  `0.3985 × 0.7248^3.67 = 0.1223 S/m` → **신품 0.0963 대비 +27 %**.
  **모델이 "늙을수록 복합양극 이온전도가 좋아진다" 고 말한다** — 원전 자신의
  `[인쇄]` "cracking … **increases the tortuosity** … and **reduces the effective
  conductivity**" 와 정반대다.
- **`ε_se` 를 고정하면**: `ε_p + ε_se = 0.954` → **4.6 vol% 의 유령 공극**.

**원전은 어느 쪽을 택했는지 적지 않는다.** 그리고 어느 쪽이든 ③ 채널이
축퇴를 깨는 데 쓸 수 없게 된다.

## 무엇을 재면 깨지는가 (처방)

축퇴는 **여기(excitation) 부족**에서 온다. 곱을 가르려면 `A_eff` 와 `ε_p` 가
**다르게 반응하는** 자극이 필요하다.

| 처방 | 무엇을 가르나 | 값 |
|---|---|---|
| **율 스윕** (최소 2 율, `i → 0` 포함) | `η(i)` 를 지워 `θ_AM·Q_material` 만 남긴다 | ★ 2호 논지의 재사용 |
| **HPPC / 펄스** | 과전압을 용량과 독립으로 읽는다 → `A_eff·ε_p/R_s` 를 직접 | ★★ **원전이 수집하고 버렸다** |
| **다중 SOC EIS** | 같은 곱의 주파수 분해 | ★ 원전이 100/50/0 % 를 재고 100 % 만 썼다. ⚠⚠ **단독으로는 못 쓴다 — 아래 §"EIS 는 대가를 받는다"** |
| **압력 되돌림** | `θ_AM` 만 (부분) 복원 → 진짜 재료 손실과 분리 | [[assb-pressure-reapplication-separation-test]] |
| **`J^T J` 최소 고유벡터** | 이 곱이 실제로 null 방향인지 수치 확인 | [[fitting-degeneracy]] 의 "그리는 법" |
| ★★★ **`R_CT · C_dl` 짝** (2026-09-22 신설, 16호에서) | **`R_CT·C` 는 접촉 면적이 소거되는 조합**(고유 시상수), **`C` 단독은 접촉 면적에 비례** ⇒ **둘을 같이 보면 `θ` 와 `j₀` 가 갈린다** | ★★ **16호가 두 값을 다 인쇄해 놓고 조합을 안 만든다** (아래 §16호) · ★★★★ **18호에서 실제로 갈렸다 — 단, 전제 `C∝θ` 를 먼저 검증해야 한다** (아래 §18호) · ❌ **19호에서 전제가 두 번째로 깨졌다** (아래 §19호) |
| ★★★★ **`Ea`(노화 전후) — 면적-불변 채널** (2026-09-22 신설, **19호에서**) | `R(T) = A(θ)·exp(Ea/RT)` 에서 **`Ea` 는 접촉 면적과 직교한다** ⇒ **`Ea` 불변 + `R` 증가 = 면적 쪽과 양립 · `Ea` 증가 = 화학/장벽 쪽**. ★ **`C_dl ∝ θ` 라는 (두 번 깨진) 전제를 쓰지 않는다** | ★★★★ **19호가 실측으로 준다**: `[도표]` 압력 560→840 kPa 에서 `R₂` **−26 %** 인데 `[인쇄]` "the **physical state of the interface does not affect the Ea** but the resistance values … **Ea as the essential parameter**". ⚠ **충분조건은 아니다**(`A` 에 면적 외 항) — 19호 자신이 반례다(아래 §19호 검사 B). ★ **18호는 `Ea` 를 노화 전후로 쟀다**(Table 1) — `Ea(R3)` LPSI 49 ± 6 → 54 ± 1(구간이 겹친다) · LPSCl 50 ± 2 → 63 ± 5(구간이 갈린다) kJ mol⁻¹. LPSCl 은 화학 쪽이라는 검사 B 와 방향이 같지만, 이 값으로 검사 B 를 다시 계산하지는 않았다 |
| ★★★ **SOC 추종 상 분율** (2026-09-23 신설, **22호에서**) | 회절 2상 정련으로 **쓰이지 않은 부피(`θ·ε_p`)를 구조로** 잰다 ⇒ 곱에서 `ε_p·θ` 를 떼고 `A_eff·j₀` 만 남긴다 | ★★★ **22호가 신품에서 준다**: `[인쇄]` 불활성 2 / 27 / 31 %, 용량 독립 대조 ±7 %. ⚠ 반사 기하 = 한쪽 면 표층(`[재현]` ≈3–15 µm) · 열화 판은 **두 SOC** 가 필요 · `A_eff` ↔ `j₀` 는 여전히 안 갈린다 (아래 §22호) |
| ★★★ **무전류 이완 = 전제 양성 대조** (2026-09-23 신설, **23호에서**) | 같은 셀·같은 복합체에서 **전류 없이** 기계 이완만 일어날 때(화학 불변을 XPS 로 확인) `R·C` 가 보존되는지 본다 ⇒ 보존되면 **그 호에 대해서는 `C ∝ 면적` 이 이 복합체에서 작동**한다 | ★★★ **23호 SI Fig. S3**: `[도표]` (`R₂`,`C₂`) ×1.6 ↔ ×0.65, `R₂·C₂` **+5 %** (면적 서명 통과) · (`R₃`,`C₃`) ×2.4 ↔ ×1.35 (실패). ⚠ 호 정체·셀 조건 미상, 판 a↔c 크기 ≈8 배 불일치 (아래 §23호) |
| ★★ **상대극 교체 대조의 조건** (2026-09-23, **23호에서**) | In ↔ LTO 처럼 상대극을 바꿔 호의 전극 배정을 검사할 때 **두 상대극이 같은 결함(무 Li 조립 · 방전 끝 평탄 이탈)을 공유하지 않아야** 용량 배정까지 대조가 된다 | ⚠ **23호는 저항 배정만 검사** — 두 상대극 모두 방전 끝 `C_anode` 두 자릿수 붕괴 |
| ★★★ **코팅 유무 쌍 = 화학 대조** (2026-09-23 신설, **24호에서**) | 계면 **화학만** 바꾸고(코팅이 계면층 경로를 막는다) 수축·접촉·수송은 그대로 둔 쌍 ⇒ 코팅으로 **안 변하는 몫**이 면적·수송·상대극 쪽의 상한 — **면적 대조(2단계)의 여집합** | ★★★ **24호**(70 %, LLSTO 15–20 nm): 첫 사이클 비가역 `[도표]` **−14 %** 만 · 충전 1 구배 `[인쇄]` "did not change the nature" · 이봉 약화. ⚠ n = 1 씩, 코팅 행이 표끼리 안 맞는다(24호 D17) — 코팅이 접촉 형태를 안 바꾼다는 전제 위 |
| ★★ **두 영역 대조(4단계)의 시편 조건** (2026-09-23, **24호에서**) | 주파수 영역(EIS) 값과 시간 영역(operando/DC) 값을 비교할 때 두 시편은 **같은 제조 압력·같은 두께**여야 한다 | ⚠ **24호**: EIS 차단 셀 50 / 150 MPa ↔ operando 100 MPa — "굴곡도 진화" 가 압력 이력과 교락 |
| ★★★ **SE 입도 쌍 + 분말 BET = 한쪽 상의 면적 대조** (2026-09-23 신설, **25호에서**) | 계면의 **SE 쪽 비표면적만** 바꾼 쌍(CAM·조성·공정 고정)에 **독립 면적 측정(BET)** 을 붙인다 ⇒ 면적 가설의 예측(`C` 비 = 1/`R` 비 ≈ BET 비)을 **자기 데이터 밖에서** 검사 | ★★★ **25호 신품 P4**: `R_ct` ×0.57 · τ ×1.41 ⇒ `C` ×1.7–2.5 ↔ 1/`R` 1.75 · BET 1.53 — **방향·자릿수 통과**(18호 검사 A 의 **CAM** 입도 쌍은 실패). ⚠ BET 는 SE **분말** 면적이지 CAM\|SE 접촉 면적이 아니다 · 25호는 SE 벌크 σ ×0.66 · 밀도 0.77 → 0.90 가 같이 변했다(고주파 호 교락) |
| ★★ **추정 논문의 스윕 그림 겹치기 = 공짜 `J^T J`** (2026-09-23 신설, **26호에서**) | 적합과 OAT 스윕을 같이 인쇄한 모델 편에서 **같은 모양의 스윕 그림 쌍(평행 열) · 반응 없는 그림(0 열)** 을 찾고, 그 파라미터의 **적합값 ÷ 문헌값**을 본다 — 위 "`J^T J` 최소 고유벡터" 줄의 비용 0 판 | ★★★ **26호**: Fig. 5a `D_e⁻` 0 열 → 적합값 **10 자릿수** 표류 · Fig. 12a≡b `k₁`↔`k₂` · Fig. 3≡15 `D_M⊕`↔`a_max`. ⚠ 대역·단일 율 스윕이라 방향 **후보**일 뿐 폭은 안 준다 ([[assb-sensitivity-sweep-vs-identifiability]]) |
| ★★★ **외부 액체 기준 수입** (2026-09-23 신설, **29호에서**) | 곱의 한 인자를 **같은 분말의 액체 반쪽전지**로 고정한다 — GITT `D·(A_eff/V)²` 에서 `D_LIB` 를 들여와 나머지를 접촉 면적(피복률 `φ = √(D/D_LIB)`)으로 | ★★★ **29호**: `φ` 53.3 → 18.0 %(gran) · 85.2 → 3.1 %(sc). ⚠ **기준도 곱을 진다** — 같은 조성인데 `D_LIB` gran/sc **2.7 배**(액체가 균열 내면을 적신다, 저자 서술). 22호의 "LIB 대조" 와 같은 부류 |
| ↳ **율 스윕 줄의 실패 조건** (2026-09-23, **29호에서**) | 첫 줄("`i → 0` 포함")은 **종료 율에서 곡선이 평탄할 때만** `θ·Q` 를 `η` 에서 뗀다. 평탄이 창 밖이면 외삽 용량 `Q_M` 과 동역학 시간척도 `α` 가 한 조합(`Q_M·α⁻ⁿ`) | ★★★★ **29호 저자 진단**: `[인쇄]` sc90 dependency ≈1. ⚠ 같은 문제의 sc84 는 외삽 ≈236 ↔ 실측 177 로 해석에 쓰였다 · **SI 보강(2026-09-28)**: Tab. S2 dependency ≥0.95 는 sc90 · sc84 · sc90-BM **셋** — `[재현]` 순위는 창 끝의 평탄 도달률과 ρ −0.991; sc84 · sc90-BM `Q_M` 은 **자기 형성 첫 CCCV 충전(≈209 · ≈158 mAh g⁻¹)을 넘는다** ⇒ 조건이 **검사**가 된다: 외삽 용량은 그 셀이 충전에서 뽑은 전하를 넘을 수 없다 |
| ↳ **율 스윕 줄의 두 번째 실패 조건** (2026-09-23, **30호에서**) | 외삽 용량은 **스윕 시간 동안 정적 용량이 움직이지 않을 때만** 정적이다 — 블록당 수십 사이클의 율 시험은 표류와 율을 섞는다. 29호 조건(종료 율 평탄)과 **별개** | ★★★ **30호**: `[재현]` 29호 식을 Fig. 2a 에 걸면 평탄이 창 안이라 `Q_M` ≈63 이 식별(`Q_M`–`α` 상관 0.24–0.34)되지만, 그 값은 0.1 C 블록에서만 85 → 63(−26 %) 표류한 **뒤**의 용량 · `n` ≈2.5(29호 해석 범위 밖) |
| ↳ **외부 액체 기준 줄의 경고** (2026-09-23, **30호에서**) | 액체 기준은 곱의 **어느 인자를 고정할지 정하지 않는다** — 저자가 고른다 | ⚠ **30호**: CV Randles–Ševčík `D_app ∝ 1/(A·C)²` 의 고체/액체 10.9 배를 **전부 `D` 에** 배정(29호는 같은 구조를 **면적**에). 30호의 액체 대조는 다공 전극 전체가 젖고 고체는 펠릿 한 면만 닿는 **면적이 정의상 다른 대조** — `[재현]` 유효 면적 ≈3.3 배면 `D` 가 같아도 된다 |
| ★★ **Dunn 비 `k₁/k₂` — CV 의 면적 소거 조합** (2026-09-23 후보, **30호에서**) | `k₁ = A·c_s` · `k₂ ∝ A·C·√D` ⇒ 용량성/확산 비 `∝ c_s/(C√D)` — **`A` 약분**. 16호 `R·C` 의 CV 판 | ⚠ **30호**: 1.0 mV s⁻¹ 비 액체 1.78 ↔ 고체 1.38 ⇒ 저자 `D` 배정이 맞으려면 면적당 표면 용량이 액체에서 **≈4.3 배**여야 한다(`[재현]`). 전제(두 성분이 같은 면적을 본다 · 면적당 `c_s` 비교 가능)가 약해 **후보**만 |
| ↳ **외부 기준 줄의 세 번째 배정 — 상수 입력** (2026-09-23, **31호에서**) | 기준 없이 `A` 를 **BET 상수**로 넣어 곱 전체를 `D` 에 준다. ★ 저자가 **고지**하고 비교 주장(두 방법 일치)을 `A` 약분 형태로 한정한 첫 표본 | ⚠ **31호**: 봉인은 사이클 추적 · operando 의 절대 주장에서 풀린다. `[재현]` BET ↔ D50 구 선택만으로 `D` ×2.52 — 방법 간 불일치 SD 0.56 보다 크다. 29호 `D_LIB` 가 바로 이런 액체 측정이다 ⇒ 29호 `φ` 는 **두 유효 면적의 비** |
| ★★ **ICI `R/k` — 한 차단의 면적 소거 조합** (2026-09-23 후보, **31호에서**) | 정전류 중 짧은 차단의 절편 `R`(표면형 `∝ 1/A`) 과 √t 기울기 `k`(`∝ 1/(A√D)`) ⇒ `R/k ∝ √D/j₀` — **`A` 약분**. 면적 손실 = `R`·`k` 동배수(`R/k` 불변) · `D` 손실 = `k` 만 · `j₀` 손실 = `R` 만. 16호 `R·C` 의 **시간 영역 · 확산 판**, 처방 1단계를 `C` 없이 | ⚠ **31호는 비를 만들지 않았고 사이클 추적(Fig. 7·8)에 `k` 를 인쇄하지 않았다** — 지면에서 계산 불가(zenodo 원자료에는 있음). 조건: `R` 에서 면적 무관 `R0` 제거(31호 액체 ≈4–5 Ω ≪ 50 Ω; ASSB 는 SE 벌크 + 상대극이라 크다 → 3전극 전제) · 반무한 창 유효(31호 `[재현]` 창이 경계). **후보** |
| ↳ **온보드 번역 — 한 펄스 이완이 1·4단계 + `R/k` 의 공통 입력** (2026-09-23, **34호에서**, `[해석]`) | 전류 계단 한 번의 응답 `R₀ + R_p(1−e^{−t/τ}) + k√t` 에서 `τ ∝ c_dl/j₀`(면적 약분) · `C = τ/R_p ∝ A`(면적 서명, 1단계 τ 형 = 21호) · `C` 상한 검사(4단계 = 20호) · `R_p/k ∝ √D/j₀`(31호). 능동 펄스 BMS 는 이 처방의 **자연 하드웨어** | ⚠ **34호(Comment)는 이것을 쓰지 않는다** — 대역 이름표 셋만, `C`·시상수 0, 등가 EIS 는 신경망 재구성. 조건 넷: τ ≫ 샘플 간격(계면 대역 τ ≈0.16 ms–0.16 s → kHz 급) · 단자 = 양극 + 상대극 합(17·20·25호) · `C ∝ A` 전제(18·19호에서 깨짐) · √t 창 분리(31호). **재구성 · 온도 불변 학습은 1단계 `C` 와 3-a `Ea` 를 지우는 방향** |
| ↳ ⚠ **경고 — 목표 주도 특징 선택은 처방 입력을 버린다** (2026-09-23, **35호에서**, `[해석]`) | 용량(SOH)을 목표로 한 특징 선택(RFE · 중요도)은 **용량과 직교하는 채널**(저항 · 용량성 · 시상수)을 먼저 버린다 — 곱의 두 인자를 가르는 정보가 바로 그 방향이다 | 35호: 30 특징 중 유일한 저항 채널 `Lagged Pseudo Resistance`(`ΔV/I`)가 세 그룹 **모두** 탈락(`[인쇄]` SI Tables 3–5). 데이터 기반 BMS 에서 처방 입력을 찾을 때는 **선택 전 특징 목록**을 본다. 34호(사상이 지운다)에 이은 두 번째 경로 |
| ↳ **율 스윕 줄의 세 번째 실패 조건** (2026-09-23, **37호에서**) | 모델이 **율마다 다시 정하는 파라미터**를 가지면(37호 `D_p = D_p,ref(C-rate)·trD_p(x)`), 율에 따른 잔여 손실 — 계면 · 접촉 · SE 수송 — 이 그 파라미터로 먼저 들어간다. 29호(종료 율 평탄) · 30호(스윕 중 표류)와 **별개** | ⚠ **37호**: `[도표]` `D_p,ref` 0.4 → 2 C ≈4.3 배, 검증 율(0.6 · 1.6 C)에도 꺾임 — 7 율이 있는데도 곱을 가를 정보가 `D_p,ref` 에 쓰였다. 율 스윕을 처방으로 쓸 때 **모델의 율 무관 파라미터 목록**을 먼저 확인한다 |
| ★★★ **`A_eff ↔ k` 항등 — 표면 접촉 손실의 쌍둥이는 `LAM` 이 아니라 반응 상수** (2026-09-23, **37호 — 원형 모델의 식에서**) | 원형 모델에서 `A_eff` 는 BV 분모에만 있다(`[인쇄]` 균일 표면 전류 가정 — 용량 · 확산에 없다) ⇒ `η_ct` 는 `A_eff·k·ε_p/R_s` 로만 보고 `A_eff → cA_eff, k → k/c` 가 **모든 출력에서** 같다. 1단계(`R·C`)가 가르려는 쌍이 바로 이것이다 | ⚠ **37호 모델은 `c_dl` 을 F(전극 전체)로 고정해 면적과 떼어 놓았다** — 이 모델로 truth 를 만들면 `A_eff` 변화가 `R·C` 를 바꾸고 `C` 는 그대로다(처방 전제의 반대). 처방을 채점할 truth 에는 **면적에 비례하는 이중층**이 먼저 필요하다 |
| ★★★ **이완 OCP 두 점 = 연결 질량 (`ΔQ/Δx`)** (2026-09-23 신설, **38호에서**) | 평탄 상대극 셀에서 방전 전후 **이완 OCP** 를 기준 OCP–x 에 대 `Δx` 를 얻고 `m_act = Q/q(Δx)` — 곱에서 **`η` 를 율과 무관하게** 뗀다(율 스윕 줄의 대체). **`θ` 와 `ε_p` 는 한 칸으로 남는다** | ★★★ **38호**: 40 사이클 × 4 조건, `[도표]` PC N = 40 ≈0.63 · SC ≈0.91. ⚠ 조건 셋 — (i) 이완 ≥ `L²/D̃`(38호 1 h ↔ `[재현]` PC 후반 ≈13–17 h ✗, 편향 방향 `[추론]` 질량 손실 과대) (ii) 상대극 평탄 폭 ≪ 분해능(±10 mV ≈ ±4 %) (iii) 기준 곡선이 같은 계면계(38호는 액체셀에서 수입) · **SI 보강(2026-09-28)**: 이완은 충 · 방전 뒤 둘 다 **1 h**, 기준 곡선(PC-NCM 액체 · **충전 가지** · 0.02 C 2 h / 휴지 **2 h**)은 x 0.26–0.97 · **4.19 V 에서 끝** — high-V 첫 6 사이클은 곡선 밖(외삽) ⇒ **(iv) 이완 전위가 기준 범위 안** 을 더한다. `[재현]` S3 재료로 Fig. 6 은 N ≥ 20 ±0.02 · N ≤ 10 −0.04…−0.08. (ii) 의 크기 정정: 기준 곡선 끝점 기울기(충전 끝 ≈1.2–1.3 · 방전 끝 ≈0.7 V)로 **공통 모드 10 mV ≈ 활성 질량 1–1.6 %**(두 끝이 같이 움직여 Δx 에서 상쇄) · 끝마다 독립 10 mV ≈3.3–3.9 % |
| ↳ ⚠ **저주파 꼬리의 반무한 곱 `L/(C_diff·√D̃)`** (2026-09-23, **38호에서**, `[해석]`) | 유한공간 Warburg 가 용량성 극한에 닿지 않으면(`ωτ ≫ 1`) 꼬리가 정하는 것은 `L/(C_diff√D̃)` 하나 — `C_diff/L ∝` 접촉 면적이므로 **면적 × √D̃** 이다. `C_diff` 를 다른 채널(OCP 질량)에서 고정하면 두 채널이 곱으로 거래한다. 용량성 극한에 닿으면 `C_diff` 단독 = **OCV 독립 활성 질량** | ⚠ **38호**: 저자 신뢰 한계 `√(D̃/f_min)` = 1.8 µm(25 °C) ↔ `[도표]` PC `L_diff,50` 4.8–5.6 µm · `C_diff` 를 OCP 질량으로 **고정**. 37호 `A_eff ↔ k` 의 확산 판, 30호 Randles–Ševčík · 31호 ICI 와 같은 부류의 **사이클 해상판** · **SI 보강(2026-09-28)**: S2 — **SC 셀도** 0.6 mHz 에서 용량성 극한 밖(10 mV 환산 전하 `∝ f^−0.8`) ⇒ 교차 검사는 SC 에서도 없다 · S8 — 사이클 다중 시작 폭은 SC low-V 만(N40 `L_diff,50` 1.70–3.84 µm), PC 0 |
| ★★★ **영상 면적 → `R·φ` 검사 — 면적을 재고도 곱이 남는가** (2026-09-23 신설, **39호에서**) | 압력 · 공정 등으로 면적이 바뀐 상태들에서 **영상으로 잰 피복 `φ`** 와 **`R_ct`** 를 같이 얻으면 `R_ct·φ` 를 본다 ⇒ 일정하면 면적 채널, 변하면 **곱의 나머지**(`k_p` · 영상 해상도 아래 실접촉 · 상대극)가 그만큼을 가져간다. **영상의 길이 척도(화소)를 같이 적는다** — `A_eff = φ_영상 × (해상도 아래 실접촉 몫)` | ★★★★ **39호**(CT 0.5 µm, 신품, 압력 4 점): `[도표]` `φ` ×1.10 ↔ `R_ct` ×14 ⇒ `[재현]` `R_ct·φ` **×13** — **2단계를 측정된 면적으로 건 첫 표본이고, 면적 가설이 CT 척도에서 기각된다**(로그 변화의 ≈4 % 만 면적). ⚠ 2전극 · n = 1 · 분할 질량수지 ×2 · 고압 `R_ct` 가 Nyquist 호와 ×2–3 |
| ★★ **3전극 옴 몫은 기준극 위치가 정한다 — 분리막 질량비 검사** (2026-09-23 신설, **40호에서**) | 3전극으로 나눈 전극 저항 · DC 과전압에는 **기준극 위치가 정한 분리막 몫**이 들어 있다. 양 전극 스펙트럼의 고주파 끝 비를 **기준극 양쪽 SE 의 질량(두께) 비**와 대조하고, `R·C` · `Ea` 는 R1 을 뗀 호에, **DC 과전압 비교는 그 몫을 뺀 뒤에** 한다. 그리고 **2전극 "양극 호" 의 상대극 몫**을 같은 셀에서 잰다 | ★★ **40호**(LCO\|LGPS\|Li-In, 신품, 210 MPa): `[도표]` 고주파 끝 LCO ≈12–13 : Li-In ≈33–35 Ω ↔ LGPS 50 : 160 mg — `[재현]` 1 : 2.7 ↔ 1 : 3.2 ✓ · 2전극 적합이 LCO R2 ×2.7 · R3 ×1.67 과대(1 kHz 이상 호의 ≈절반이 상대극). ⚠ 21호가 이 편의 Li-In 과전압을 인용하며 분리막 몫(≈26–27 Ω cm²)과 충–방 폭(×2)을 함께 넣었다 — 이 줄이 없으면 생기는 오류의 실례 |
| ★★★ **면적 서명 ↔ 저율 용량 비 대조 — 반쪽전지 음극** (2026-09-23 신설, **43호에서**) | 1단계가 어떤 호에 면적 서명(`C` 비 ≈ 1/`R` 비, τ 불변)을 주면 그 면적 비를 **같은 셀 저율 용량 비**와 댄다. 반쪽전지(Li 저장소 상대극)는 `LLI` 를 지워 WE 용량을 `(1−LAM)(1−u)` 한 곱으로 만든다 ⇒ **면적 비 < 용량 비 이면 면적 손실의 일부는 연결된 입자의 피복(`A_eff`, 37호 `k` 쌍둥이)이지 통째 고립(`u`)이 아니다.** `LAM` ↔ `u` 는 여전히 한 곱 | ★★★ **43호**(흑연\|LPSI, 333 K 가속): `[재현]` `R_CT` `C_eff` ×0.43 ± 0.2 ≈ 1/`R` ×0.47 · τ ×0.92 ↔ 0.05 C 용량 `[도표]` ×0.75–0.78. ⚠ 같은 호의 `C_eff`(20–46 mF)가 이중층 상한의 ×270–3,200 라 `C ∝ A` 전제가 약하고, 3-a(`Ea` 22 → 27.5)는 반대 방향 · n = 1 |
| ↳ **외부 기준 줄의 네 번째 배정 — 같은 계의 "면적 기지" 대조 셀 (GITT Weppner–Huggins)** (2026-09-23, **44호에서**) | GITT 식이 주는 것은 `√D · S / θ` 한 조합이다(θ = 참여 분율, 식의 `m_B` 에 숨어 있다). 한 셀에서 `S`(또는 `D`)를 고정하는 **근거를 적고, 그 근거가 비교 셀에도 참인지** 본다 — 참이면 쪼개기는 결과가 아니라 선택이다. 그리고 (i) **계단별 값**을 다 적고 (ii) 참여 용량 비로 **`θ` 민감도**를 적고 (iii) 입자 `r²/D` 를 펄스 길이와 댄다 | ⚠ **44호**(Li₄.₄Si 단층, 신품, 2015 — 29 · 30 · 31호보다 이르다): Case 1 "전해질 없음 → `S` 기하" 로 `D` 를 뽑고 Case 2 차이를 전부 `S` 에 — Case 2 도 전해질 없음. `[재현]` 인쇄 `S` 3.19 = 셋째 계단(4.13 / 3.67 / 3.18) · BET ×8.7 ↔ ×2.07 · `θ` 를 GITT 참여 비(≈×2.75)로 두면 ×4.7–5.7 · r²/D ≈9 s ≪ 600 s |
| ★★ **합 일치는 분배를 검증하지 않는다 — 반쪽에만 있는 고주파 호는 3-b(`C` 상한)로 먼저 거른다** (2026-09-23 신설, **45호에서**) | 3전극 반쪽 합 = 완전지(`Z_CR + Z_RA = Z_CA`)는 같은 셀이면 항등식이라 **기준극 위치 artifact(재분배)가 상쇄**되고 DC 전위도 안 보인다. 그러므로 곱을 가르기 전에 (i) **두 반쪽의 분배**는 합이 아니라 기준극 위치 · 분리막 질량비(40호 줄)로 검사하고 (ii) **반쪽 하나에만 있는 호**는 `C = τ/R` 를 분리막 기하 용량과 대 넘치면 물리 성분으로 적합하지 않는다. 부수: **2전극 적합의 전극 간 비유일성은 같은 셀 3전극 반쪽이 고른다** — 곱 앞에 분배를 고정하는 순서 | ★★ **45호**(NCM851005\|Li₆PS₅Cl\|In/InLi, μ-RE ∅10 µm, 신품): `[인쇄]` 합 잔차 Re <1 % · Im <10 % 로 "validating … concept and construction" · 양극 반쪽 호 #1("SE separator") `[재현]` τ ≈0.6 µs · R ≈57 Ω(가정) ⇒ **C ≈10 nF ↔ 기하 10–100 pF(×100–1000)** · 2E 두 적합(`R_Anode` 14 ↔ 3.9 Ω cm², `[인쇄]` "equally well") ↔ S7 음극 반쪽 호 ≈12–13 ⇒ Fit 1(우리 판독). ⚠ 반쪽 · 전체 주파수 끝점 미인쇄 · 검증 셀 ≠ 분석 셀 |
| ↳ **외부 기준 줄의 다섯 번째 배정 — 연구 간 비교: 남의 논문의 로딩 · BET 추정으로 면적을 고정** (2026-09-23, **47호에서**, ⚠ 액체) | 다른 연구실 셀과 `R_CT` 를 비교할 때 면적(거칠기 인자 = 로딩 × BET)을 **그쪽 다른 논문에서 추정**해 넣고, `R` 비를 면적 비로 설명한다. **여러 점(첨가제 량 · SOC 등)에서 비가 일정한지** 먼저 본다 — 일정하지 않으면 면적 하나로 안 닫힌다 | ⚠ **47호**: `[재현]` 거칠기 비 295/70 = 4.2(인쇄 "∼5") ↔ Burns/자기 `R_CT` 비 6.0 · 3.75 · 3.2(×1.9 퍼짐). 저자는 "only an estimate" 로 고지하고 BET 규격화 축을 병기 |
| ★★ **호 제거 검정 + 2전극 합 재구성 — 적합 품질이 귀속을 알리지 않는다는 것의 같은 셀 시연** (2026-09-23 신설, **48호에서**) | 곱을 가르기 전에 두 검사: (i) **한 호를 빼도 적합 품질이 같으면** 그 호의 `R` 은 지표로만 쓴다(값을 곱의 입력으로 쓰지 않는다) (ii) 3전극 반쪽 합(상대극 쪽 분리막 몫 제거)을 **한 전극 모형으로 적합해 '만족' 이 나오면** 2전극의 그 호는 전극 귀속이 불가하다 — 2전극 셀에서 곱을 가르려는 시도는 거기서 멈춘다 | ★★★ **48호**(LTFS\|β-LPS\|Li₀.₅In 전면 기준층\|β-LPS\|Li₀.₅In): `[인쇄]` 재구성 2전극을 WE 3 요소 회로로 적합 "satisfactory" · 중간 호 **139 → 307 Ω cm²(×2.2)** · Warburg 표지 14 → 16 Ω s⁻¹ᐟ²(`[도표]` · 본문에 인쇄된 말은 "20% discrepancy") · "cannot be decorrelated" · "no way to identify which electrode" · TiS₂ `R_CT` "only indicative … fit is not altered upon removal". ⚠ 폭(근최적 집합) 0 · 상태 하나 · n 산포 0 |
| ★★ **역방향 반쪽 짝 — 한 셀 두 반쪽에서 박리 · 도금(양극이면 충 · 방)을 동시에** (2026-09-23 후보, **46호에서**, `[해석]`) | 면적(형태) 가설은 두 반쪽 계면 저항의 **부호가 반대**, 단조 계면층 성장은 **같은 부호**를 예측한다 — 곱 `A_geom × f_pass` 의 두 인자를 방향으로 가른다 | ⚠ **46호**: 박리 쪽 R3 ↑(`[도표]` ≈1.5 → 8.8 Ω) · 도금 쪽 전체 ↓ — 그러나 도금 쪽은 유도성으로 성분 분리 실패(`[인쇄]` "separation … impossible"), 짝이 반쪽만 남았다. 한 반쪽에만 이상 특징이 있으면 45호 3-b 거름망부터 · ⚠ **111호**(DC 판 · 2026-11-17): 3전극 박리 끝 ×7.1 ↔ 도금 ≤ +3.4 mV(7 사이클 `[도표·벡터]`) · S4 동시 기록 박리 쪽만 반 사이클 안 상승 — 짝이 둘 다 남고 부호가 갈림(면적 쪽으로 읽힘 · '도금이 접촉을 되돌린다' 가 전제) |
| ↳ **창 규약 줄 — 시간 영역 성분은 창 경계 · 대역 끝 · 대응 규약 · 진폭과 함께 적는다** (2026-09-23, **49호에서**, ⚠ 액체) | 4단계(시간 ↔ 주파수) · 20호 번역 · 34호 온보드 펄스에서 `R₀`/`R_CT`/`R_p` 를 쓸 때 (i) **각 성분이 몇 초(몇 Hz)에서 몇 초까지의 차분인지** (ii) **대역 위쪽 끝**(샘플 간격 · 여기 최고 주파수 — 직렬 R 이 그보다 빠른 모든 과정을 흡수한다) (iii) **대응 규약**(t = 1/f · 1/(2πf))과 그 대역의 \|Z\| 기울기(일치 판정의 분해능) (iv) **전류 진폭** (v) ECM 총량이면 최저 여기 주파수 밖 **외삽**인지를 값 옆에 적는다. 1단계(`R·C`) · 3-b(`C = τ/R`)의 τ 도 이 창에서 나온다 | ★★ **49호**(상용 20 Ah LFP/흑연, 한 상태): `[재현]` 총량 5 C `ΔV/ΔI(t)` ↔ EIS \|Z\|(1/t) −6 … +11 % · 규약을 1/(2πf) 로 옮기면 −13 … −23 % · 같은 이름 `R₀` ×2.0 · `R_CT` ×2.9 · `R_p` ×13 · EIS `R_p` 경계만 ×3.9 · 0.1 s `R₀` = \|Z\|(10 Hz) +43 % · 다중사인 `R₀` = \|Z\|(1 Hz) · 10 s 창 진폭 ×1.46 · 다중사인 총 2.83 = ω→0 외삽(최저 여기 ≈1.98). ⚠ 액체 · 셀 수 미인쇄 · 그림 판독 |
| ★★★ **면적 정규화 규약 — 모형 수정 하나가 곱을 정확히 재척도한다** (2026-09-23 신설, **50호에서**) | TLM 계면 항은 `Z_loc/(a_v·ℓ)` 로만 들어가므로 `ℓ = τd ↔ d` 같은 교체는 `(j₀, Q_DL, dU/dc) → (j₀/s, Q_DL/s, s·dU/dc)` 와 **같은 스펙트럼**이다. 보고 `j₀` 옆에 (i) 면적 규약(구 기하 `3ε/r` · BET · τ 포함 여부) (ii) 비교 대상 편의 규약 (iii) **적합 `dU/dc` ÷ OCV 기울기**(저주파 화학 용량 `F·ε·d/\|dU/dc\|` 이 모형 안 면적 척도의 유일한 닻 — **용량성 극한에 닿을 때만**, 반무한이면 38호 줄의 `s·√D/\|dU/dc\|` 로 약해진다)를 적는다. 규약이 다른 편끼리의 `j₀` 비교는 방향까지만. ★ **1단계를 편 사이로 걸 때**(같은 분말 · 같은 규약 · 다른 SE) `C ∝ θ` 전제가 SE 교체로 약해진다는 것을 같이 적는다 | ★★★ **50호**(LCO · NMC83 \| LPSI \| In, 389 MPa, 두께 4 점): `[인쇄]` 수정 (ii) "should be better described by `a_v d`" — `[재현]` 식 (1)이면 `j₀` LCO 25.8 → 4.2 · NMC 0.11 → 0.016 A m⁻², "almost 2 orders" 의 ×6.1 이 이 줄 · `dU/dc` 적합/시작 ×1.31 · ×1.07 · 같은 지면 LCO ↔ NMC τ_CT ×106(면적 아님) ↔ 16호 ↔ 50호 NMC τ ×1.28(`1/R` ×12.1 · `C_eff` ×15.4 — **면적 서명**). ⚠ n 미인쇄 · Brug 근사 · NMC 비교 창 0.01 Hz 는 반무한(ωτ ≈10³) |
| ★★ **`C` 의 자리 — 저항과 같은 계면인가, 여집합인가 · 그리고 `Ea` 판별값은 계 고유** (2026-09-23 신설, **51호에서**, ⚠ 액체) | 1단계의 "τ 보존 = 면적" 은 `C` 가 **저항과 같은 계면**(접촉 면의 이중층)에 있을 때만 선다. 전자 접촉 호(집전체 \| 전극층)처럼 `C` 가 **비접촉 면(여집합)** 에 있으면 접촉 증가는 `R` ↓ · `C` ↓ 로 τ 를 두 인자로 줄인다 — 같은 규칙이 면적 변화를 면적 아님으로 판정한다. 호에 1단계를 걸기 전 (i) **`C` 가 어느 면에 있는지** 적고 (ii) 3-a 로 호에 정체를 붙일 때는 판별 문턱을 **같은 계의 대조**(18호 Al\|복합체\|Al 대칭셀 같은)로 잰다 — 액체의 "`Ea` ≈ 0 = 접촉" 을 옮기지 않는다 | ★★ **51호**(LFP\|LiPF₆\|Li, 한 셀): `[인쇄]` P1C 0.45 · P2C 0.06 eV · 식 (9) 한 줄 · `[재현]` Table I → `C` P2C ≈1 µF · P1C ≈3 mF cm⁻²(두 호 ×≈3,000, 각 호 온도 불변 — 표 주파수 열을 뒤집어야) · `[도표]` 캘린더링 τ P1C ×≈3.5 · P2C ×≈1/6 · Fig. 15 도식 P2C CPE → 비접촉 집전체. ↔ 18호 ASSB R2(전자 계면) `Ea` 41–70 kJ mol⁻¹ 가 R3(전하이동) 49–63 과 겹침. ⚠ 이상 RC · `n` 미인쇄 · 도식은 문장 아님 · 캘린더링은 네 원인 동시 |
| ★★ **누적 충–방 결손 ↔ Li 재고 상한 — 2전극 CE 를 `LLI` 로 쓰기 전의 검사** (2026-09-23 신설, **52호에서**, `[재현]`) | 곱을 가르기 **전 단계**: 2전극 용량 손실을 `LAM_PE` · `θ` · `LLI` 로 나눌 때 흔히 CE 결손을 `LLI` 로 고정한다. Σ(Q_ch − Q_dis) 를 ① 양극 이론 Li 재고 ② 형성 때 음극에 남은 저장소 + 관측 용량 손실의 합과 따로 대조하면(어느 쪽이든 넘은 만큼) **CE 결손 중 재고 손실일 수 없는 몫**(누설 · 부반응)의 하한이 나온다. 조건 간 비교는 **면적당 결손**으로, 끝 전극 모드(양극이 방전 끝을 내면 `LLI` 는 CE 에 안 보인다)를 먼저 | ★★★ **52호**(Oh 2025 *AEM*, NCM811 \| LPSCl \| MgSiGr 과충전, N/P < 1): 20 MPa 평균 CE 99.2 %(`[인쇄]`) ↔ 유지율 83.7 % — 결손 ≈95 ↔ 손실 ≈27 mAh g⁻¹ · **3 MPa `[도표]` CE ≈85–97 %, 누적 결손 ≈575 mAh g⁻¹ > NCM811 재고 ≈275** · 면적당 ×≈1.8(CE ×≈7 은 적재 20 ↔ 6 mg). 44호 "Li 재고 수지"(한 사이클, 방전 > 충전)의 **다중 사이클 · 반대 부호 판**. ⚠ 셀 1 · 화소 판독 |
| ★★ **전류 진폭(선형 ↔ 로그) — 직렬 `R_SP` ↔ `R_CT` 를 가르고, 면적은 둘 다에 남는다** (2026-09-23 신설, **53호에서**, 식 + `[재현]`) | 계면 과전압이 `f_BV(i/(a·i₀))` + `(i/a)·R_SP` 로 들어가는 모델 · 셀에서 소신호 EIS 는 두 칸을 **합**으로만 본다(선형화 영역에서 둘 다 옴). 전류 진폭(펄스 여러 크기 · 대진폭 EIS)에 대한 과전압의 **선형 ↔ 로그** 의존이 두 칸을 가른다 — 49호 진폭 줄의 계면 판. 면적 `a`(접촉)는 두 칸 **모두의 분모**라 이 채널로는 안 떨어진다(1 · 2단계가 여전히 필요). 그리고 **입경 손잡이 경고**: `a = 3ε/r` 규약이면 `d50` 스윕은 확산 길이와 면적을 같이 움직인다 | ⚠ **53호**(Ren · Danner 2023, P2D 사례 계산): `[인쇄]` "close to linear dependence of the overpotential on the current density … in this case the overpotential depends logarithmically on the current" 를 적고도 "Deconvolution … is challenging … we assume" 로 한쪽에 몰았다(표는 `R_CT` = `R_SP` = 2600 두 칸). `[재현]` `a·L` ≈22.5(구 기하 가정) · 10 mA: 옴 ≈1.2 V ↔ BV ≈0.20 V; improved(`a·L` ≈2250)에서는 ≈0.7 mV 이고 `a` 반감에도 ≈1.3 mV — **면적형 접촉 손실이 전압에 안 보이는 체제가 있다** |
| ★★ **벌크 특성 주파수 ↔ 측정 대역 상한 — SE 벌크 · 입계(또는 SE · 계면) 합을 나누기 전의 검사** (2026-09-23 신설, **54호에서**, `[인쇄]` + `[재현]`) | 직렬 두 저항(벌크 옴 + 입계 · 계면 호)의 합을 나눈 값을 쓰기 전에 `f_C,B = σ/(2πε₀ε_r)` 를 장비 상한과 비교한다. `f_C,B` ≳ 상한이면 **고주파 절편(벌크 저항)은 관측되지 않고**, 벌크 몫은 추정이 아니라 **입력**이다 — 모델 안에서는 벌크 `σ` 가 절편을 옮기고 입계 `i₀₀` 는 안 옮겨 두 파라미터가 갈리지만, 그 채널이 대역 밖이다. 곱 `σ⁰·ε/τ²` 은 **구조 계산**(3D 재구성 굴곡도)으로 뗄 수 있어도 이 합은 안 떨어진다. 대안 채널: 온도(`Ea`) · 입도만 바꾼 시리즈 · 대진폭(벌크 옴 ↔ 입계 sinh). 49호 "창 규약" 줄의 **위쪽 끝**을 SE 에 적용한 판 | ⚠ **54호**(Neumann 2021, LLCZNO 다공층 + BEST): `[인쇄]` 25 % `f_C,B` 1.40 × 10⁷ ↔ 상한 "around 1.5 × 10⁷ Hz" · "the bulk polarization process is not fully resolved" · "an exact deconvolution of both contributions via EIS is unfeasible"; `[도표]` 교정 펠릿 실험 호 시작 Re ≈12 ↔ 모델 벌크 절편 ≈28 Ω cm²; `[재현]` 치밀 `f_C,B` ≈1.8 × 10⁷. 입력 `σ⁰` = 문헌 범위 윗끝(7.69e-4). ★ 1단계 `C` 판독 전제 추가 — 교정된 `C_DL^GB` 9.75e-9 의 벽돌층 등가 두께 `[재현]` ≈6.8 µm(물리 입계의 10²–10³ 배) ⇒ **호 위치 맞춤값은 두께 · 면적 서명이 아니다** |
| ★★ **두 경로(측정 ↔ 구조 계산) 대조는 관측 곱 `σ_eff/σ⁰` 로, 같은 시편 · 같은 `ε` 로** (2026-09-23 신설, **55호에서**, `[재현]`) | 측정(EIS `σ_eff`)과 구조 계산(영상 `ε` + 모의 `τ`)을 비교할 때 **`τ` 끼리 비교하면 각 경로가 고른 `ε` 가 판정을 정한다** — 관측 곱 `ε/τ` 로, 구조가 측정 시편의 것일 때만 곱이 풀린다. 24호 "두 영역 대조의 시편 조건" 줄의 구조 판 | ⚠ **55호**: `τ` 1.6 ↔ 1.74(9 %, "close") · `[재현]` 곱 0.406 ↔ 0.309(31 %) · EIS `ε` 미인쇄(역산 ≈0.65) · 두 시편 수지 · 충전 상태 · 압착 · 두께 차 — 차를 "수지" 하나에 배정 |
| ★★ **`φ` 고정 분포 스윕 — 3D 모델에서 `A_eff ↔ k` 항등의 파괴 검사** (2026-09-23 신설, **56호에서**, 모델 명제 + `[재현]`) | 표면 피복을 넣은 해상 모델에서 (i) 피복률 스윕 (ii) **같은 피복률에서 피복 크기 · 분포 스윕** (iii) **`j₀` 균일 축소(같은 `A·j₀`)** 를 나란히 돌린다. (ii) 가 과전압을 움직이고 (iii) 이 (i) 과 어긋나면 그 계에서 접촉 손실은 `j₀` 의 쌍둥이가 아니다 — 곡선에 **분포의 서명**(입자 내부 확산의 공간 불균일)이 남는다. 37호 줄(식 항등)의 해상판 검사 | ⚠ **56호**: (i) · (ii) 만 — `[도표]` `φ` 70 % 고정에서 크기 비 1.2 → 10 이 0.2 C @50 ≈50 → ≈19 mV(×2.6) · @100 ≈65 → ≈14.5(×4.5); `[재현]` BV 면적 몫은 `A` ≈53 % 에서 ≈21 ↔ 47 mV(≈44 %). (iii) 은 입자형 모델에서만(상수 `j₀` 두 값) — 같은 모델 안 대조 0. 그리고 **"비적합" 선언 옆 이산 선택**(PSD 절단이 면적 0.113–0.173 m² g⁻¹ 를 정함)이 곱의 면적 인자를 실험 일치로 골랐다 |
| ★★ **한 공정 손잡이가 두 곱을 같이 깎을 때 — 면적 비와 수송 비를 같은 모델에서 따로 보고, 실험 쪽 GITT "면적" 은 곱으로 적는다** (2026-09-23 신설, **57호에서**, 모델 명제 + `[재현]`) | 바인더 · void · 압착처럼 `A_eff`(면적)와 `σ_eff`(수송) — 그리고 SE 고립(`θ_SE`) — 를 **동시에** 움직이는 조작을 대조군으로 쓸 때: (i) 같은 구조에서 `A_spec,a` 비 · `τ²` 비 · `θ_SE` 를 나란히 보고 (ii) `A_spec,a` 감소 안의 **피복 몫 ↔ SE 고립 몫**을 가르고 (iii) 실험 쪽 "접촉 면적" 이 GITT 유래면 `D·(A/V)²` 곱으로 적고 `D` 불변 가정을 명시하고 (iv) 모델이 퍼콜레이션 문턱 아래인 점(분모 ≈0)은 비 대조에서 뺀다. 그리고 **검증 일치 폭 ↔ 가정 손잡이 폭**: 모르는 입력을 가정한 한 점 대조는 그 입력의 영향이 일치 폭보다 크면 검증이 아니다(55호 줄의 반대편 끝) | ⚠ **57호**(Bielefeld 2020, 정상 전도 모델): 바인더 0.10(부피비) · 70:30 에서 `[도표]` `A_spec,a` ×≈0.50 · `τ²` 4.2 → 10(×2.4) · `θ_AM` 불변(구성상) · `θ_SE` ε_AM 68 에서 ≈55 % — 피복 ↔ 고립 미분리. Nam 2018 GITT 비 대조의 작은 AM 점은 `p_c` 아래(≈0 ÷ ≈0). Kato 검증 곱 비 1.07(void 15 % 가정) ↔ 같은 지면 void 5 → 20 % 가 `σ_eff` ×≈2 |
| ★★★ **박리 변수의 거시 자리는 미세 경계조건이 정한다 — 질량 보존 검사 + 저율 극한 손실로 `ε_p` 자리 ↔ `A_eff·k` 자리를 가른다** (2026-09-23 신설, **58호에서**, 모델 명제 + `[코드]` + `[재현]`) | 미세(입자) 문제와 거시(셀) 식을 잇는 모델에서 손상 · 박리 · 피복 변수가 `a` 에 곱해지면 (i) **미세 입자의 유입 총량이 그 변수와 무관한지** 본다 — 무관하면 거시 `a·(1−⟨d⟩)` 는 입자 분율을 통째로 떼는 것(`ε_s(1−⟨d⟩)`, `LAM_PE` 동어반복)이고, 유입도 같이 줄면 37호 `A_eff ↔ k` 쪽이다 (ii) **저율 극한 용량 손실**이 `∫⟨d⟩dSOC` 인지 ≈0 인지로 확인한다. 이름표("활성 계면 면적")가 아니라 결합으로 판정한다 | ★★★ **58호**(Asheri 2023): `[인쇄]` 식 (32) `a = (S/V)(1−ε_e)(1−⟨d⟩)` · "uniform ion flux … at the surface of the particles" · `[코드]` 학습 자료 12,304 행 `soc_dot/(2\|j\|)` 0.9987–1.0013 ⇒ `ε_p` 자리; `[재현]` 저율 손실 8.9 · 3.9 % ↔ `[도표]` 1 C 셀 8.7 · 3.1 %. ⚠ MOOSE 입력 미열람 — 결합 판정은 인쇄 식 + 자료 + 그림 위 |
| ↳ ⚠ **압력 축 벤치마크가 CE 한 스칼라일 때 — 52호 줄과 D5 가 먼저다** (2026-09-28, **59호에서**, `[해석]`) | 오름 압력 스윕에서 "CE 최대의 최소 압력"(59호 CSP 측정법)은 CE 결손을 Li 재고 · 양극 접근(`θ`) · 누설로 나누지 않은 채 압력의 최적을 정한다 — 저압 쪽 CE 결손이 누설이면(41 · 52호) 그 "최적" 은 접촉 복원이 아니라 누설 억제의 문턱일 수 있다. 곱을 가르기 전에 52호 줄(누적 결손 ↔ Li 재고 상한)로 CE 를 거르고, 압력 조작의 출력은 채널별로 신고한다([[assb-pressure-reapplication-separation-test]] D5). 분기(가압 ↔ 감압)도 같이 적는다(5호 이력) | ⚠ **59호**(Li Q. 2025 *Nat. Energy*, Perspective): 수치 0 · 적합 0 · CE–압력 짝 원자료 미공개(Fig. 5) — 처방의 입력이 아니라 경고 |
| ↳ ⚠ **상대극 Li 재고 ≫ 양극 재고인 셀에서 CE 의 방향 — 52호 줄 앞에 재고비(M2)를 적는다** (2026-09-28, **60호에서**, `[재현]` + `[데이터]`) | 프리리튬화 합금 · Li 금속 과잉 상대극에서 CE 결손은 Li 재고가 아니라 **양극 접근(`θ` · `η`) · 누설 · 음극 SEI** 의 합이고, 방전 시 저장고가 양극이 준 것보다 더 돌려줄 수 있어 **CE > 100 %** 가 나온다. 누적 결손 ↔ 재고 상한(52호 줄)은 재고가 크면 무조건 통과해 검사력이 0 이다 — 곱을 가르기 전에 재고비를 적고, CE 를 `LLI` 대리로 쓰지 않는다 | **60호**(Zhang 2025 *Nat. Commun.*): `[재현]` 음극 Li₂₁Si₅ 15 mg → 29.5 mAh cm⁻² = 양극 2.8 의 **10.5×** · `[데이터]` 1–1000 사이클 중 **145 사이클 CE > 100 %**(최대 107.9 % 는 1002 사이클째) · 누적 결손 1.39 mAh cm⁻² = 재고의 4.7 % |
| ↳ ⚠ **압력 · 두께 진폭을 활성 분율(`θ·ε_p`)의 대리로 쓸 때 — `k_eff(N)` · 기저선 규약 · 음극 몫이 먼저** (2026-09-28, **62호에서**, `[도표]` + `[재현]` + `[해석]`) | 운전 중 압력은 `ΔP = k_eff · Σ Δh_e` 이고 `Δh_e ∝ (Δx 를 겪은 활성 부피) · Δx` 다 — 입자 고립(`θ`)과 `LAM_PE` 는 둘 다 Δx 를 멈추므로 **같은 서명**이고, 압력이 용량과 다르게 보는 것은 Δx 없는 전하와 강성 `k_eff(N)` 뿐이다 ⇒ 압력 채널은 관측 하나와 미지수 하나를 같이 더한다(순 식별 이득 0 — `k_eff` 를 따로 재기 전에는). 진폭을 쓰기 전에 (i) 원시 신호(기저 포함) (ii) 기저선 규약 (iii) 상대극 몫을 적는다([[assb-operando-pressure-signal-attribution]]) | **62호**(Zhang W. 2017 *JMCA*): `[도표]` 보정 진폭 1.267 → 1.152 MPa ↔ 용량 116.7 → 93.2 mAh g⁻¹ — 비 **+14 %** · 원시 충전 상승 0.1 C 에서 평탄(+1.07 → +1.13 → +1.10) · 음극(In) 몫 `[재현]` ≈90–95 % · 운전 기저 ≈61.8 MPa 는 ESI 축에만 |
| ↳ ★★ **SOC 축 1단계 — 한 충전 안의 `R`·`C` 궤적으로 구간별 기구 종류를 가른다** (2026-09-28 신설, **63호에서**, `[도표]` + `[재현]`) | 노화 전후 두 상태 대신 **한 충전(또는 방전) 안 SOC 점마다** 같은 호의 `R` · `C` 를 보고 구간마다 τ 보존(면적형) ↔ `C` 불변 · `R` 증가(저항형)를 판정한다 — 노화 셀에 같은 SOC 해상 EIS 를 반복하면 노화 몫도 같은 규칙으로 분류된다. 조건: CPE α 를 SOC 별로 인쇄 · 호 형성 직후 첫 점 분리 · 호의 `C` 가 이중층 크기(3단계-b) | ★★★ **63호**(In ‖ LGPS ‖ LNTO-LCO, Fig. 5 · 6): `[도표]` MF 첫 충전 앞 절반(명목 SOC ≈10 → 60 %) `R` ×1.18 · `C` ×0.83 · τ ×0.98(면적형) · 뒤 절반 `R` ×1.76 · `C` ×1.03 · τ ×1.82(저항형) — 저자 · 10호의 "접촉 손실 + 분해층 동시 귀속" 을 구간으로 가른다. LF(방전 `R` ×23.8 · `C` ×3.5)는 `C` 가 이중층 ×80–600 이라 불가. ⚠ 셀 1 · α 의 SOC 의존 미인쇄 · 픽셀 판독 |
| ↳ ⚠ **율 스윕으로 "확산 길이" 를 읽을 때 — 곱 `d²/D` 에서 `D` 고정은 가정이고, 기울기 단위(h) ↔ `D` 단위(s) 환산을 값 옆에 적는다** (2026-09-28, **63호에서**, `[재현]`) | 용량–전류 기울기(`Q = Q_1c − (1/3)(d²/D)·j`)가 주는 것은 `d²/D` 한 조합이다. `D` 를 문헌 한 값으로 모든 조성에 두면 이온 경로(SE 분율) · 전하이동 · 고체 확산의 율 손실이 전부 `d` 로 간다 — 29 · 30호 율 스윕 줄의 세 번째 실패 조건 | ⚠ **63호** Fig. 8b: A 53 · B 53 · C 62 · D 101 nm 는 기울기(h)를 s 로 넣은 값(`[재현]` ≤1 nm; D 는 그림에 없는 0.1 C 점 포함) — 교정 3.1 · 3.2 · 3.7 · 6.0 µm. 캡션의 `D` 는 m² s⁻¹(본문 cm² s⁻¹) |
| ↳ ★★ **사이클 축 1단계 — 같은 SOC 두 점(충 · 방)을 사이클마다: 노화분과 가역 SOC 분을 같은 호에서 따로 판정한다** (2026-09-28 신설, **64호에서**, `[도표]` + `[재현]`) | 같은 호의 `R` · `C` 를 사이클 축(같은 SOC)에서 보면 **노화분**, 같은 사이클의 충 ÷ 방에서 보면 **가역 SOC 분**이다 — 두 몫에 1단계 규칙(τ 보존 = 면적형 · `C` 불변 = 저항형)을 따로 건다. 63호 SOC 축(한 충전 10 점)의 사이클 판. 조건: 호 정체 검사(아래 줄) 먼저 · CPE α 인쇄 · 같은 휴지 시간 | ★★★ **64호**(NCM811 \| β-LPS \| In, 컷오프 넷 × 25, Fig. 4 + S7): 노화분 4.6 V `R` ×4.5–4.9 · `C` ×1.04 · 5.0 V `R` ×4.9–5.5 · `C` ×1.9 ⇒ **저항형**(23 · 63호와 같은 방향) / 가역분 4.6 V τ ×1.10–1.24(**면적형 쪽**) · 5.0 V τ ×2.2–2.4(**저항형**) · 4.0 V `R` ×0.20(부호 반대). ⚠ n = 2 "representative" · 환산식 미인쇄 · 로그 축 판독 |
| ↳ ⚠ **호 정체 검사 — 같은 이름의 호를 셀 · 조건 사이에서 비교하기 전에 `C` 의 자릿수와 τ 대역을 본다** (2026-09-28, **64호에서**, `[도표]`) | 컷오프 · 온도 · 조성 계열에서 "양극 호" 라는 같은 이름이 같은 과정을 가리키는지는 적합이 정하지 않는다 — `C` 가 자릿수로 뛰거나 τ 가 다른 호의 대역에 들어가면 1단계 비교에서 뺀다 | ❌ **64호 4.0 V**: "양극 호" `C` 0.1–0.85 mF = 4.3–5.0 V 셀(0.4–1.1 µF)의 ×250–700 · `C_anode/SE` "~0.3 mF" 자릿수 · τ 7–57 Hz(원문이 음극에 둔 "10–1 Hz") — S7 이 그 패널만 10⁻⁵–10⁻² F 축에 그렸다. 4.3 V 1 사이클 방전 9.8 µF 도 같은 경고 |
| ↳ ⚠ **위치 — "양극 호" 의 저항이 CAM \| SE 계면인지 집전체 쪽 층인지를 적는다** (2026-09-28, **64호에서**, `[인쇄]` + `[해석]`) | 집전체 \| SE 는 Li⁺ 차단 계면이라 그 면의 분해층이 셀 저항에 들어가려면 전자 경로(집전체 \| 복합체 접촉)에 걸려야 한다 — 그러면 `θ` 도 `A·j₀`(CAM \| SE)도 아닌 **직렬 · 전자 접촉 항**이고, `C` 가 저항과 다른 면(여집합)에 있을 수 있어(51호 줄) 1단계 규칙이 뒤집힌다 | ⚠ **64호**: `[인쇄]` "the electrolyte oxidation takes place predominantly in close proximity to the current collector" · "The interphase formed at the CC on the other hand has therefore a significant contribution to the cell resistance" — XPS 는 집전체 쪽 면 한 분화구 · EIS 는 한 호. 분리막 쪽 면 · 단면 XPS 와 쌍이 있어야 위치가 갈린다 |
| ↳ **외부 기준 줄의 여섯 번째 배정 — 액체 `D` 수입 + BET 분모: 피복률은 펄스 비 × 상수(질량 · 통째 고립 약분)** (2026-09-28, **65호에서**, `[재현]`) | GITT 식(Weppner–Huggins)을 `S` 로 풀어 분말 BET 로 나누면 `φ = [(V_m/M)/BET]·[2/√(πτD_ref)]·(ΔE_s/ΔE_t)` — 질량이 약분되고, 통째 고립은 `m_B`(식은 전체 질량) · ΔE_s(`1/θ` 배)에서 약분되어 **`φ` 는 연결 입자의 부분 피복**이다(44호 `√D·S/θ` 의 BET 판). 절대값은 `√D_ref` · BET · `V_m` 이 정하고, 전극 간 비는 **같은 SOC 펄스 · 같은 상대극 분극**일 때만 ΔE_s/ΔE_t 비로 선다 — 상수 셋과 펄스 SOC 를 값 옆에 적는다 | ⚠ **65호**(Nam 2018 *JPS* — 29호보다 6 년 이르다): `D_LE` 1.72 × 10⁻¹¹ cm² s⁻¹(NCM622/Li 액체 GITT) · BET 0.64 m² g⁻¹ · `V_m` NCM111 20.29 · `M` 90.13 ⇒ `[재현]` 상수 **1.2355**(피복률 25.2 % = ΔE_s/ΔE_t 0.204). BET 등가 구 1.97 µm ↔ S1 2차 입자 ≈8 µm(외면 = BET 의 24.7 %) — 최고 피복률이 외면 몫과 같은 자릿수. 펄스 SOC · IR 처리 · 액체셀에 쓴 면적 미인쇄. 57호 Fig. 5d 실험 점의 원전 |
| ↳ ★★ **39호 `R·φ` 줄의 GITT 판 — 같은 전극의 두 면적 채널 곱** (2026-09-28, **65호에서**, `[재현]`) | 공정 대조군(바인더 유무 · 조성 · 예비혼합)의 같은 전극에서 EIS `R`(반원, ∝ 1/(`j₀`·S))과 GITT `φ`(∝ S, 연결 입자)를 같이 가지면 **`R·φ` 가 일정해야 면적 설명이 선다**. 어긋나면 손잡이가 `j₀` · 전자 · 수송 · 상대극 중 무엇을 같이 움직였다 — 두 채널 모두 곱이라 어느 인자인지는 이 검사로 안 정해진다 | ❌ **65호**: `R2·φ` = 2.93–11.34 Ω g %(×3.9; 건식 평균 3.6 ↔ 슬러리 7.3) — 80 wt% 쌍 `R2` ×4.26 ↔ `1/φ` ×1.10 · 70 wt% ×1.61 ↔ ×1.44 · 85 wt% ×3.54 ↔ ×2.22 · GITT 분극 ×1.74–2.44 |
| ★★★ **첫 충전 상한 — 공정 · 열화 대조군 용량 차의 통째 고립 몫** (2026-09-28 신설, **65호에서** · **정식 줄 — 2026-11-17 §3-b (저)**, `[도표]` + `[재현]`) | 통째 고립(`θ`)은 신품 첫 충전(완전 리튬화 상태에서 탈리튬)과 첫 방전을 **같은 비율로** 깎고, 방전 쪽 동역학(`η` — 재리튬화 말단 · 계면 · 수송)은 방전만 깎는다 ⇒ 대조군 사이 첫 충전 비 `ΔQ_ch/Q_ch` 는 `θ` 변화의 **상한**(충전 쪽 분극이 섞일수록 과대)이고, 첫 방전 결손 중 `θ` 몫 ≤ `Q_dis·(ΔQ_ch/Q_ch)/ΔQ_dis`. 29호 SI 새 제약 3(방향 비대칭)의 공정 대조판 | ✅ **65호**: 바인더(건식 → 슬러리) 70L ≤19 % · 80L ≤21 % · 85L ≤42 % · 70H ≈0 % · 80H ≤16 % · 예비혼합 이득 ≤29 % — 나머지는 방전 쪽 `η`. 조건: 같은 충전 컷오프 · 같은 율 · SE 산화 전하(가역 몫은 64호 덧셈 항)가 충전에 다르게 섞이지 않을 것 · 판독 ±1 mAh g⁻¹ · 셀 하나씩 · **적용 조건 (정식 — 2026-11-17 §3-b (저))**: ① 같은 율 · 같은 컷오프 쌍 — CCCV 로 충전 SOC 를 맞추면 검사 불가(105호) ② 누설 · 미세 단락 셀 제외 — CE · 전압 요동 먼저(88호) ③ 음극 Li 저장고 셀에서는 힘이 없다(89호) ④ 이론 용량 대비 '무조건 통과' 는 그렇게 표시(89 · 90호) ⑤ 조립 상태 · 압력 궤적 표기 — 비대칭이 θ 없이 조립 상태에서 생길 수 있다(94호 모형) ⑥ 충전 쪽 율 의존 · 자촉매 지연(74 · 107호) · SE 산화 · 부반응(112 · 113호 LPSX)은 상한을 느슨하게 ⑦ 전자 경로를 바꾼 대조(탄소)는 θ_전자 상한으로 읽지 않는다(110호) · 표본: 112호(침투 ↔ 건식 첫 충전 164.3 ↔ 179.6 · 방전 141 ↔ 135 → 정적 이득 상한 ≤0) · 113호(LYC 쌍 첫 충전 비 1.031 ↔ 첫 방전 비 0.950 → 상한 ≈8 %p) · 114호(SE 첫 충전 ≈ LE — 신품 정적 결손 ≈0 · 회수 시험과 짝) |
| ↳ ⚠ **"SOC 추종 상 분율" 줄의 교정 조건 — 격자 ↔ `x` 교정 곡선의 축은 교정 셀에서 전하로 센 평균 `x`(θ_ref = 1 · 부반응 0 · 전처리 결손 규약)이고, 상 분율(교정 비의존)과 `x_active`(교정 의존)를 따로 적는다** (2026-09-28, **66호에서**, `[인쇄]` + `[재현]`) | 22호 방법은 곱에서 `θ·ε_p` 를 **상 분율**로 뗀다(교정 불필요) — 그러나 활성 상의 `x` · `η` · 용량 닫힘은 액체 교정 곡선의 역함수다. `[인쇄]`(66호) "The lithium content was calculated from the electrochemical data" · "we assumed that Coulombic efficiencies of less than 100% are a result of Li loss from the cathode material only" — 22호 교정 캡션도 같은 문장 | ★★ **66호 원자료(NCM 여섯 × δ, 101 행)**: `[재현]` 같은 연구망 두 NCM622 교정이 x ≈0.067 **가로 이동**(22호 인쇄 오차 ±0.02 의 ×3 · 22호 닫힘 ±7 % → L · M +11…+16 %) · `c` 꼭짓점 δ ≈0.45(여섯 조성) — `a` · `V` 로 읽는다 · esd ≠ 산포(×14–37) · c/a 식은 조성 특이. [[nmc-lattice-li-content-calibration]] · ★★ **67호 보강**(`[재현]`): 같은 연구망 세 규약(22호 1.02 · 66호 1.02 − 결손 · 67호 전처리 셀 1.00) — 두 교정이 **모두 전처리 셀**이면 **전압 맞춤 이동 = 규약 항**(NCM811 +0.10 ✓) · **격자 맞춤 − 전압 맞춤 = 시편 항**(붕괴 구간 0 … +0.03 · 초반은 격자 맞춤 자체가 채널마다 +0.07…+0.17 로 갈림) · 첫 충전 교정(22호)에는 서지 않는다(전압 맞춤 +0.157 → +0.033) · ★★ **69호 보강**(`[재현]`): 같은 셀 첫 ↔ 둘째 충전(결손 이월 축) = **사이클 번호 항** — NCM811 첫 충전 앞머리 Δx ≈0.12–0.18 격자 무응답 · 같은 격자 −0.07…−0.10 → +0.03…+0.09 → **x ≤0.45 에서 0 ± 0.01** · 전압 +0.15(3.78 V) → +0.01(≥4.0 V); NCM111 +0.03…+0.05 → x ≤0.6 에서 0 ⇒ 22 ↔ 66 NCM622 이동의 **고 SOC 몫은 사이클 항이 아니다**(전압 맞춤의 x 의존만 사이클 항 모양) — 첫 충전 교정을 옮길 때 사이클 항은 저 SOC 값에만 · ⚠ **평균 순서** — 두 상(이봉) 조각은 상별로 먼저 x 로 옮기고 그다음 무게 분율로 평균한다(79호 · 2026-11-17 §3-b (으)) |
| ↳ ★★ **두 차단 셀 교차 대입 — 한 셀에서 버린 '덜 중요한 저항' 을 다른 셀의 주 저항으로 넣어 호 배정을 검사한다** (2026-09-28 후보 · 2026-11-17 격상 안 함 — §3-b (구), **73호에서**, `[도표]` + `[재현]`) | 차단 셀 TLM 의 한 셀 스펙트럼은 특성점 셋(고주파 절편 · 두 호 사이 평탄 · 직류 끝)을 주고, 고주파 호를 **레일 안 분산**(입자 간 전자 계면 `r_el,2`)으로 두는 배정과 **레일 밖 직렬 접촉**(집전체 \| 복합체)으로 두는 배정이 셋 다 맞춘다(미지수 셋) ⇒ 그 셀에서 버리는 다른 운반자 저항을 **다른 셀의 주 저항으로 대입**해 평탄(`R_el ‖ R_ion`) · 저주파 호 폭(`R_el²/(R_el + R_ion)` · `R_ion²/(R_el + R_ion)`)이 두 셀에서 함께 재현되는지 본다 | ⚠ **73호**: 저자 인쇄 0(Q4 0/73) · `[재현]` 42 vol% 인쇄 쌍(`R_el` 107 · `R_ion` 360 Ω)이 이온 차단 평탄 82.4(↔ 82.5) · 저주파 호 폭 24.6(↔ 24.5) · 전자 차단 저주파 호 ≥266(50 mHz 미폐합 ↔ 277.5)을 함께 재현 · 직렬 접촉 대안(`R_c` 58.6 · `R_el′ = R_ion′` 47.6 Ω)은 이온 차단을 똑같이 맞추고 전자 차단 호 폭(23.8)에서 모순 — 24호 SI "the less-important resistance was allowed to vary freely" 관행이 **버리는 값이 판별값**. 45호 "합 일치는 분배를 검증하지 않는다" · 48호 "호 제거 검정" 의 차단 셀 판 · 50호의 "Minnmann 방법"(호를 금속\|양극 계면으로 빼기)은 반대 배정 — 같은 이름의 방법 안에서 σ_el ≈×2.2 |
| ↳ ★★ **SOC 축 신품 `j₀(x)` 기준선 — SOC 축 1단계의 '저항형' 은 열화 없이 교환전류의 조성 의존만으로도 나온다** (2026-09-28 후보 → **2026-11-17 정식** · §3-b (루), **74호에서**, `[인쇄]` + `[도표]` + `[재현]`, ⚠ 액체) | 63호 틀(한 충전 안 SOC 점마다 같은 호의 `R` · `C`)로 구간을 '저항형'(`C` 불변 · `R` 변화)으로 분류하기 전에, 같은 물질 · 같은 셀 형식의 **신품 `R_ct(x)`(∝ 1/(`j₀(x)`·면적))** 를 빼 둔다 — 층상 산화물은 신품에서도 완전 리튬화 근처 `j₀` 가 두 자릿수 움직인다. ASSB 에서는 접촉 면적 `S(x)` 도 SOC 로 움직이므로(64호 가역 면적형) `C(x)` 로 `S(x)` 를 먼저 뗀다 | ⚠ **74호**(Park 2021 *Nat. Mater.*): 신품 NMC111 액체 EIS `j₀` Li 0.95 → 0.65 **×97(ED4) · ×100(Fig. 5c)** · 0.65 → 0.50 ×0.76 · `C` 인쇄 0 · 측정량 = `i₀·S/C`(식 S60 · S61) · 조성 의존 옴 접촉 저항도 같은 모집단 서명(Fig. 4d — 전류–과전압 모양으로 가름). ASSB 신품 `j₀(x)` 기준선은 이 위키에 0 (→ 2026-11-17 §3-b (루): ASSB 107호 첫 충전 R̂(x) 한 셀(x(V) = LEB OCP · 고전위 계면층 몫 섞임) · 84호 신품 R3 SOC 축(저 SOC 조건부) — 기준선은 측정으로 세우고 모형 기본 √ 꼴로 세우지 않는다(75 · 105호)) |
| ↳ ⚠ **상태 이름표 대조 — 1단계 입력(`R` × `C`)을 상태 이름표로 짝짓기 전에 같은 상태가 그림 · 표 사이에서 같은 값인지 본다** (2026-09-29 후보, **84호에서**, `[도표·화소]` + `[재현]`) | 적합 `R`(그림 막대)과 `C`(표)가 다른 매체에 같은 이름표로 인쇄될 때, 막대 값을 다른 그림(사이클 궤적 · 대칭 셀 궤적 · SOC 축)의 같은 상태와 대조한다 — 이름표가 교차하면 짝이 바뀌고 1단계 판독이 뒤집힌다 | ⚠ **84호**: 그림 4b '1st discharge' 막대 = 그림 4c 10 사이클 · 그림 2c 10 사이클 양전류 9 h(성분별 ±3 Ω·cm²) — 인쇄 이름표로 짝지으면 τ ×1.94(화학형) · 막대 대조로 짝지으면 τ ×0.85(면적형) |

★ **`J^T J` 줄이 우리가 바로 할 수 있는 것이다.** 필요한 입력은 두 가지뿐:
반쪽전지 OCP 두 곡선(원전이 출처를 안 적었다)과 비공개 6 개 파라미터.

★★★ **2026-09-22 정련 (19호)**: 처방이 **세 단계로 자랐다.**
**16호** "두 값을 같이 보고하라" → **18호** "두 값 **+ 면적을 아는 대조군**" →
**19호** "두 값 + 면적을 아는 대조군 **+ `C` 의 절대 크기가 물리 상한 안인지**
**+ 면적-불변 채널 `Ea` 를 같이 재라**".
그리고 **대조군의 형태**도 19호가 보여 준다 — **"같은 재료 · 같은 공정 · 계면 하나만
추가"**(SE 펠릿 한 장 ↔ 두 장 적층). 복합양극 판으로 옮기면 **같은 활물질·SE·공정에서
계면 수/면적만 바꾼 전극 쌍**이다.

## ⚠⚠ EIS 는 대가를 받는다 — 두 번째 축퇴가 따라 들어온다 (2026-09-22, `assb` 10호)

위 처방표의 "다중 SOC EIS" 는 **곱을 주파수로 가르자**는 것이었다. 그런데
`assb` 10호(Vadhva et al. 2021, *ChemElectroChem* 8, 1930 — 이 계보의 **첫 EIS
방법론 리뷰**)를 넣고 보면 **그 통로에 다른 축퇴가 이미 앉아 있다.**

**(가) 같은 저항에 두 기구가 귀속된다.** In|LGPS|LCO 완전지의 SoC 분해 EIS 에서
중주파 **양극 계면 저항**의 증가를 리뷰가 이렇게 옮긴다 (원전 = 63호 — 원인 셋을 모두 "may" 로 적었다):

> `[인쇄]` "attributed to **loss of interfacial contact in the composite cathode
> due to volumetric expansion** **and** the **formation of a decomposition layer
> on exposed LCO**"

`[해석]` **접촉 손실**(우리의 `θ_AM`)과 **계면상 성장**(진짜 화학 열화)이
**하나의 `R_MF` 안에서 합쳐진다.** 가르는 관측은 원전에도 리뷰에도 없다 (→ 2026-09-28 63호: 저자의
대조는 0 이지만 본문 그림 5 · 6 의 `R·C` SOC 궤적으로 우리가 구간별로 갈랐다 — 아래 63호 절).

**(나) 그리고 EIS 의 역문제도 유일하지 않다.** 같은 리뷰 §2.3 (`[인쇄]`):
- "**As no solution to an EIS spectrum is unique**"
- "**the inclusion of more elements will tend to improve the fit** of the
  equivalent circuit model" → **적합 잔차는 모델 선택의 근거가 못 된다**
- "it is often challenging to **decipher how many time constants are present** …
  their assignment can be **highly subjective**"
- DRT 로 개수를 정하려 해도 `[인쇄]` "data inversion is **mathematically
  ill-posed, requiring regularization methods**" 이고 "**very sensitive to
  experimental errors**"

**(다) 분해 가능한 원소의 개수 자체가 조건의 함수다.** 같은 리뷰가 다섯 곳에서
따로 보인다 — `[도표]` 황화물 5 종 중 **3 종만** 입계가 분해되고(−130 °C · 하나는 −140 °C),
LGPS 는 **실온에서 원호가 0 개**이며, Li|LLZO|Li 는 **400 MPa 에서 `R_int` 가
사라져야 `GB` 가 보이고**, 폴리머는 **60 °C 위에서 상경계 임피던스가 소멸**하며,
`[인쇄]` LiPON 박막은 **노화가 RQ 를 3 → 4 개로 바꾼다**(새 RQ 의 귀속은
`[인쇄]` "Li|LiPON interface **and/or** in the LCO bulk").

```
        시간·용량 영역 축퇴  ×  주파수 영역 축퇴  =  실제로 풀어야 할 문제
        (A_eff·ε_p/R_s)         (R_MF = 접촉 + 계면상)
```

★ **그러므로 처방표의 EIS 항목은 이렇게 고쳐 읽는다**: **EIS 단독으로는 안 되고,
"한 기구만 되돌리는 개입" 과 짝지어야 한다** — [[assb-pressure-reapplication-separation-test]]
의 `P↑`(접촉만 복원) 또는 상보 **대칭셀 쌍**(전극별 분리). 10호가 드는 유일한
"전극 귀속을 실제로 확정한" 사례도 주파수 추론이 아니라 **대칭셀 둘을 같은 조건으로
잰 것**이다(He 2017, LFP|PEM|LFP ↔ Li|PEM|Li).

★★ **보너스 — `P↑` 는 분해능 연산자이기도 하다.** `[도표]` 400 MPa 에서 `R_int` 가
사라지자 그 뒤에 숨어 있던 `GB` 원호가 드러난다. **압력은 `θ_AM` 을 되돌릴 뿐
아니라 관측 가능한 시상수의 개수를 바꾼다** → [[assb-stack-pressure-operating-window]].

⚠ **10호는 리뷰다** — 1차 측정 0, `contact loss` 0 회(위 인용구가 전부),
`identifiab*`·`uncertaint*` 전수 0 회. **재지 않았다.** 위에서 쓰는 것은 수치가
아니라 **방법론적 주장**이다.

## ★ 이 모델 형태는 9호 고유가 아닐 수 있다 — `A_eff` 의 계보 입구 (2026-09-22, `assb` 12호)

`assb` 12호(Sadegh Kouhestani et al. 2022, *Energies* 15, 6599 — ⚠ **PHM 종설, 1차 측정 0**,
`raw/papers/kouhestani2022_phm-solid-state-batteries-perspective.md`) §3.1.1 이 한 문장으로
같은 형태를 소개한다:

> `[인쇄]` "Tian et al. [60] and Shao et al. [60] introduced **a parameter to describe the
> contact area, which adjusts the current density in the 1-D Newman model**. They found
> that **the capacity drop was correlated with the loss of contact area**, and the optimal
> charging performance could be obtained under medium compressive pressures (0.4–1 MPa)."

`[해석]` "접촉 면적을 기술하는 파라미터가 1D Newman 모델의 **전류밀도를 조정**한다" 는
위 §정의의 `j^p_ct = (I − I^p_dl) / (A^p_eff · a_{s,p} · A · L_p)` 와 **자리가 같다** —
BV 분모의 유효 면적 인자. 즉 이 페이지가 손으로 보인 `A_eff · ε_p / R_s` 곱 축퇴는
**Huo 2025 가 만든 형태가 아니라 2017 년(Tian & Qi, *JES* 164, E3512)부터 있던 형태**일
가능성이 높고, Shao 2022 (*Energy* 239, 121929) 가 거기에 **압력 의존**을 얹었다.

**이것이 이 페이지에 뜻하는 것 둘**:
1. `evidenceScope: single-source` 는 **이때는 유지했다** — 12호는 식을 인쇄하지 않았고,
   원전 둘을 우리가 읽지 않았다. 다만 §"주장하지 않는 것" 의 "P2D 계열에 널리 반복될
   가능성" 이 **한 문장의 문헌 근거**를 얻었다.
   → **2026-09-22 늦게 `multi-source-primary` 로 승격**했다. 근거는 12호가 아니라
   **16호(식을 인쇄한 두 번째 1차 문헌)** 다 — 아래 §"두 번째 출처".
2. ★ Shao 2022 가 정말 `A_eff = A_eff(P)` 를 넣었다면, **압력 되돌림 연산자**
   ([[assb-pressure-reapplication-separation-test]])가 **모델 안에 이미 들어 있는** 첫 사례다
   — 그러면 곱 축퇴를 깨는 "다른 반응을 하는 자극" 이 그 모델에서는 **압력**이 된다.
   확인 전이다. (→ 2026-11-17 116호: 압력 의존 접촉 인자 `κ(σ₀)` 는 모델 안에 있다. 다만 106호(2017)가 먼저이고,
   동역학에는 `i₀/κ` — 접촉 손실이 과전압을 **줄이는** 반대 부호 — 로 들어간다. 아래 아흔아홉 번째 적용.)

⚠ **단서**: 12호는 두 저자에 **같은 인용번호 [60]** 을 붙였다(Shao 는 [63] 이어야 한다).
그래서 `0.4–1 MPa` 가 어느 쪽 결과인지 **그 지면으로는 확정되지 않는다.** 이 절의 수치는
쓰지 않고 **형태**만 쓴다. 9호(Huo 2025)가 Tian & Qi 를 인용하는지도 **확인하지 않았다**.

> ★ **2026-11-17 확인 (106호 — Tian & Qi 2017 원문)**: 12호가 옮긴 앞 두 문장(접촉 파라미터가 1D Newman 의 전류밀도를 조정 · 용량 감소가 접촉 손실과 상관)은 원문에 있다(식 16–18 · 초록). 그러나 ① 그 γ 는 `A^p_eff` 처럼 BV 분모에만 있는 것이 아니라 **용량 채널에도 들어가**('최악의 경우 물질 손실' — 식 18) 면적형 LAM_PE 와 항등이다(아래 여든아홉 번째 적용) — '형태가 같다' 는 동역학 곱 쪽만 맞다 ② **'0.4–1 MPa · 최적 충전' 은 이 편에 없다**(충전 0 · 압력 19 · 20 · 60 · 228/230 MPa) — 12호 문장 뒤 절반의 남은 후보는 Shao 2022 *Energy* 239(→ 116호에서 ✅ — 모형 출력 · 고분자 SE) ③ **압력 의존(γ(σ) — Persson)은 이 편에 이미 있다** — 위 "Shao 2022 가 거기에 압력 의존을 얹었다" 의 '첫 자리' 는 이 편이고, 이 편에서 압력 사상과 전기화학은 수치로 이어지지 않는다. 9호(Huo 2025)가 이 편을 인용하는지는 여전히 확인 안 함.

## ★★★ 두 번째 출처, 그리고 **실측 판** — 16호가 같은 곱 위에 서서 한쪽 끝을 고른다 (2026-09-22)

`assb` 16호 (Ramanayagam, Miß, Leier, Duncker, Kirczek, Roling 2026, *Batteries & Supercaps*
**9**, e70315, `raw/papers/ramanayagam2026_stack-pressure-three-electrode-assb-impedance.md`)
는 **3전극 실측 + TLM 적합**이다. 9호가 **모델 논문**이었다면 16호는 **실험 논문**이고,
**같은 구조가 EIS 쪽에서도 나타난다**는 것을 보인다.

### 정의 — 같은 자리, 다른 이름

원전의 **인쇄된 식** (`[인쇄]`):

```
식 (4)   a_V = 3·ε_CAM / r_CAM        캡션: "The area of the CAM particles in CONTACT with the SE
                                       normalized to the cathode volume"   ← 접촉 분율 인자가 없다
식 (5)   R_CT = R·T / (F · j₀)
극한 (i) 얇은 전극:  R_semicircle = R_CT / (a_V · d)
```

`[해석]` 합치면:

```
      ★  측정량이 보는 것 =  R·T·r_CAM / ( 3·F · j₀ · ε_CAM · d )
         ⇒ 식별되는 조합은   j₀ · ε_CAM / r_CAM   하나  ★
```

**9호의 `A_eff · ε_p / R_s` 와 같은 자리다.** 다른 점은 **`A_eff` 가 아예 없다는 것** —
16호는 접촉 분율을 **변수로 두지 않고 1 로 못 박는다.** 그러면서 **그 양에 "접촉 면적"
이라는 이름을 붙인다.**

### ★★★ 배정의 자유 — 같은 데이터, 반대 결론

논문의 배정(`ε_CAM`·`r_CAM` 고정): **`j₀` 0.74 → 1.33 A m⁻² (1.80 배 증가)**
(97 → 389 MPa). 그런데 **같은 Table 2 가 이중층 CPE 계수도 준다**:
**`Q_DL` 0.18 → 0.54 (3.0 배)**, `β` 0.81 → 0.89.

접촉 분율 `θ` 를 넣으면 — **두 양이 같은 가정 면적 `a_V` 로 정규화되므로**:

```
R_CT^meas = R_CT^true / θ         C^meas = θ · C^true
⇒ R_CT^meas · C^meas = R_CT^true · C^true      (★ θ 가 소거된다)
⇒ C^meas 단독은 θ 에 비례                        (★ θ 를 직접 준다)
```

| 배정 | `θ(389)/θ(97)` | `j₀^true(389)/j₀^true(97)` | 원전의 **말**과 |
|---|---:|---:|---|
| **논문 (`θ ≡ 1`)** | 1.0 | **1.80 (증가)** | 수치 결론 |
| **`Q_DL` 을 면적으로 읽음** | **3.0** | `[재현]` **0.60 (감소)** | `[인쇄]` "pressure improves the **interfacial contacts** between SE particles and CAM particles **considerably**" 와 정합 |

`[재현]` 둘째 행: `j₀^true ∝ 1/(θ · R_CT^meas)` ⇒ `(1/3.0) × 1.797 = 0.60`.

★★★ `[해석]` **같은 데이터가 `j₀` 의 증가와 감소를 둘 다 허용한다.** 그리고 원전의
**문장은 둘째 배정을 말하고 숫자는 첫째 배정을 쓴다.** 이것이 이 페이지가 9호에서
**식으로** 보인 것의 **실물**이다.

★ **단서 셋 (전부 우리가 붙인다)**:
1. `β` 가 0.89 ↔ 0.81 로 달라 **두 `Q` 는 엄밀히 차원이 다르다**(F sᵝ⁻¹ m⁻²).
   `[재현]` Brug 류 유효용량(`C = Q^{1/β}·R^{(1−β)/β}`)으로 고치면 비가 **3.0 → ≈5.6** —
   **방향은 그대로이고 세진다.**
2. 이중층 **비용량**이 압력에 무관하다는 가정이 필요하다.
3. `[재현]` **`R_CT·Q` 가 두 압력에서 같지 않다**(1.67 배; 유효용량으로는 3.1 배)
   ⇒ **순수 면적 효과만으로도 설명되지 않는다.** 즉 **세 번째 배정**(면적도 변하고
   고유 동역학도 변한다)이 가장 그럴듯하고, **원전은 세 배정 중 어느 것도 고를 관측을
   갖고 있지 않다.**

### ★★ 그래서 나오는 처방 — `R_CT · C_dl` 채널

> **`R_CT·C_dl` 은 접촉 면적이 소거된 고유 시상수이고, `C_dl` 단독은 접촉 면적에 비례한다.
> 둘을 같이 보고하면 `θ` 와 `j₀` 가 갈린다.**

이것이 위 §처방표의 새 행이다. **원전은 두 값을 다 갖고 있으면서 그 조합을 만들지 않는다.**
⚠ 우리도 **아직 재지 않았다** — 여기 적는 것은 **설계**다. 그리고 CPE(β<1)가 개입하면
변환이 **모형 의존적**이어서, 이 채널을 쓰려면 **`β` 를 압력 간에 고정하거나 유효용량
변환을 명시**해야 한다. 원전 데이터는 `[인쇄]` "available **on request**" 라 재적합 불가.

### ★ 같은 논문 안에서 서사가 전극마다 바뀐다

`[도표]` 16호 **Figure 5**(음극 모식도)는 압력이 바꾸는 것을 **"interphase 를 통하는 칸의
개수"** 로 **그림으로 명시**한다 (저압 통함 3/8 ↔ 고압 5/8). 즉 **음극에서는 면적 서사**다.
그런데 같은 논문의 **양극 TLM 은 면적을 고정**하고 `j₀` 를 움직인다 — **동역학 서사**.
`[해석]` **전극이 바뀌면 같은 현상의 이름이 바뀐다.** 이것은 저자의 실수라기보다
**두 배정이 관측상 구별되지 않기 때문에 생기는 자유**다 — 이 페이지의 논지 그 자체.

### 이 절이 페이지의 `evidenceScope` 에 하는 일

`single-source` → **`multi-source-primary`**. 근거 둘:
① 9호 Huo 2025 — **P2D 모델의 인쇄된 식**(`A_eff·ε_p/R_s`, 방전곡선 적합)
② 16호 Ramanayagam 2026 — **TLM/EIS 의 인쇄된 식**(`j₀·ε_CAM/r_CAM`, 임피던스 적합)
**다른 모델족 · 다른 관측 · 다른 그룹 · 다른 나라**인데 **같은 자리에서 축퇴한다.**
⚠ `confidence` 는 **medium 유지**다 — **두 편 다 축퇴를 재지 않았고**(`identifiab*` 0/0),
우리도 아직 폭을 재지 않았다. 근거 폭이 늘었을 뿐 **측정은 여전히 0 편**이다.

## ★★ 처방의 첫 적용 (2026-09-22, `assb` 17호) — **적용 불가, 그리고 그 이유가 정보다**

`raw/papers/yanev2024_li-in-alloy-anode-kinetic-limitations.md`
(Yanev et al. 2024, *JES* 171, 020512, Editors' Choice — 3전극 Li-In/NCM811).

### 판정: 입력이 없다

| 처방 입력 | 17호에 있나 |
|---|---|
| `R_CT` | **없다** (`fit*` **0 회**) |
| `C_dl` / `Q_DL` / `CPE` | **없다** (`capacitance`·`CPE` **0 회**) |
| 등가회로 | **없다** (`equivalent circuit`·`ECM`·`DRT` **0 회**) |
| 면적 인자 `a_V` / `θ` | **없다** (기하 계산 0) |

> `[인쇄]` "Detailed quantitative analyses and **modelling of the impedance spectra are
> beyond the scope of this study**."

⇒ **세 편의 실패 양식이 전부 다르다**:
**9호 = 곱을 적합했다** · **16호 = 곱 위에 서서 한쪽 끝을 골랐다(`θ ≡ 1`)** ·
**17호 = 곱을 만들지 않았다.**
`[해석]` **역설적으로 17호가 가장 안전하다** — 배정하지 않았으므로 잘못 배정할 수 없고,
그 편의 결론은 적합이 아니라 **세 번째 전극의 전압계 판독**에서 나온다.
대신 **정량이 0 이라 이 페이지가 가져갈 숫자도 없다.**

### ★★ 그래도 17호에 곱 축퇴가 있다 — 다른 자리에서, 문장으로

논문의 인과 주장이 **같은 조작을 두 이름으로** 부른다:

> ① `[인쇄]` "the Li depletion is primarily a function of the **contact surface between
>    the SE and LiIn**"
> ② `[인쇄]` "a … well-percolated composite anode with **high effective contact area**
>    to the separator"
> ③ `[인쇄]` "By increasing the sulfide content from 20 wt% to 40 wt% a further slight
>    performance increase is observed, which **confirms that the effective ionic
>    conductivity of the Li-In anode plays an important role**"

**SE 분말을 넣는 조작 하나가 (i) LiIn↔SE 접촉 면적과 (ii) 음극 유효 이온전도도를 동시에
올린다.** 둘을 따로 움직인 실험이 **없다.** 곱은 아니지만 **공변(co-varying) 두 인자**이고
데이터는 그 둘의 어떤 조합만 본다 — **이 페이지의 구조와 같다.**

★★★ **그리고 그 배정이 숫자로도 안 받쳐진다** `[재현]`:
- 2전극 총 임피던스 `[도표]` SE **20 % ≈36 Ω → 40 % ≈27 Ω**, **Δ ≈9 Ω (−25 %)**
- 그런데 `[도표]` Fig. 5b 에서 **40 % SE 복합 음극의 임피던스 전체가 ≈6 Ω** 이다
⇒ **Δ 9 Ω 을 음극에 다 줄 수 없고, 3전극은 40 % 쪽만 쟀다.**
남는 통로는 **양극/분리막의 셀 간 산포**인데, 같은 논문의 두 3전극 셀에서
`[재현]` **분리막 저항 배분이 30.5 : 69.5 ↔ 69.4 : 30.6 으로 뒤집힌다**
(총합은 41–43 Ω 로 5 % 안에서 같다 — RE 를 `[인쇄]` "roughly through the middle" 에
두었다는 진술의 실측값이다). ⇒ ③의 "confirms" 는 **전극 분해 근거가 0 이다.**

### ★★★ 17호가 이 페이지에 더하는 항 — **음극 오염**

> `[인쇄]` "**the deconvolution of half-cell impedance spectra** e.g., when
> characterizing **cathodic charge transfer phenomena**, could be **severely
> complicated by overlapping anode impedance**."

★★★ `[해석]` **이것은 9호·16호의 양극 적합이 딛는 자리에 대한 직접 경고다.**
16호가 `j₀ · ε_CAM / r_CAM` 를 **양극의 것**으로 읽을 때, 그 스펙트럼에 음극이 얼마나
섞였는지는 **인쇄돼 있지 않다** — `j₀` 를 뽑은 것은 2전극 두께 열 셀이고, 16호가 음극 몫을 잰 것은 3전극 두 셀뿐이다(`[인쇄]` ≈4 ↔ ≈9 Ω cm², 389 ↔ 97 MPa). 17호가 보여 주는 크기는 작지 않다 —
`[재현]` **foil 셀에서 음극의 실축 기여가 ≥58 Ω 이고 양극 전체(≈31 Ω)의 2 배 가까이**이며,
**2전극 스펙트럼에서 그 둘은 한 곡선이다.**
⇒ **처방표에 한 줄 더**: **다중 SOC EIS 를 쓰려면 3전극(또는 상보 대칭셀)으로 음극
기여를 먼저 빼야 한다.** 16호는 3전극 두 셀로 분해를 쟀지만
`j₀` 적합(TLM)은 2전극 두께 열 셀에 음극을 경험적 `R‖CPE` 로 얹은 것이고(⚠), **9호는 2전극이었다**(✗).
⚠ 단 3전극에도 값이 있다 — 17호 `[재현]` 합산 검사가 **2 Hz 에서 1 % 안**으로 맞지만
**고주파 절편은 foil 셀에서 7 % 어긋난다**(음극 임피던스가 거대할수록 아티팩트가 크다).

★ **그리고 그 음극이 얼마나 움직이는가는 이제 별도 페이지가 있다** —
[[assb-li-in-reference-potential-window]] (같은 공칭 조성의 두 Li-In 음극이 전류 ≈0 에서
`E_CE` 0.61 ↔ 1.35 V). **음극 임피던스뿐 아니라 음극 전위도 배정을 오염시킨다.**

## ★★★★ 처방의 두 번째 적용 (2026-09-22, `assb` 18호) — **첫 성공, 그리고 전제의 발견**

`raw/papers/fukunishi2023_ncm523-three-electrode-impedance-degradation.md`
(Fukunishi et al. 2023, *J. Power Sources* **564**, 232864 — 3전극 NCM523/Li-In,
LPSI·LPSCl 두 전해질, **1.0 C × 50 사이클 열화**).

### 입력이 처음으로 다 있다

| 처방 입력 | 9호 | 16호 | 17호 | **18호** |
|---|---|---|---|---|
| `R_CT` | 적합 1 개 | Table 2 | **없다** | ✅ **Table S1(신품 3 온도 × 2 입경) + Fig. 5(노화 전후 × 2 계)** |
| `C_dl`/`Q`/CPE | **없다** | Table 2 | **없다** | ✅ **Table S1 `CPE2-C` + Fig. 5 의 `τ`** |
| CPE 지수 `p` | — | β 0.89/0.81 | — | ✅ Table S1 (⚠ **노화 후는 없다**) |
| 면적을 바꾼 조작 | **없다** | 압력 2 점 | **없다** | ✅ **입자 크기 2 점** + ✅ **노화 전후** |
| **판정** | 곱을 적합했다 | 한쪽 끝을 골랐다(`θ≡1`) | 곱을 만들지 않았다 | ★ **우리가 곱을 만들었다** |

### ★★★★ 검사 B (열화 축) — 저자가 인쇄한 "or" 가 갈린다

18호는 우리 물음을 **문장으로 인쇄하고 가르지 않는다**:

> `[인쇄]` LPSI 의 R3 6 배 증가를 두고 "These results suggest that the
> **chemical composition at the interface or the contact area** between the NCM523 and
> electrolyte particles **changed**."

**면적만 잃으면** `R ∝ 1/θ` · `C ∝ θ` ⇒ **`C` 비 = 1/(R 비)**.
**고유 동역학만 나빠지면** `C` 비 = **1.00**.
`[재현]` (`C ≡ τ/R`, Fig. 5 로그 막대 판독 ±0.04 ⇒ `C` 비 상대오차 ≈±18 %):

| 계 · 항 | `R` 비 | `τ` 비 | **`C` 비** | 순수 면적 | 순수 동역학 | 판정 |
|---|---:|---:|---:|---:|---:|---|
| **LPSI · R3** | 6.5 | 2.4 | **0.37 ± 0.07** | 0.15 | 1.00 | **둘 다** — 유효 면적 ≈2.7 배 감소 + 고유 `R_ct` ≈2.4 배 증가 |
| **LPSCl · R3** | 7.4 | 7.9 | **1.07 ± 0.19** | 0.13 | 1.00 | ★ **면적 손실 없음 — 전부 고유 동역학** |
| LPSI · R4 | 9.3 | 5.3 | 0.56 ± 0.10 | 0.11 | 1.00 | 둘 다 |
| LPSCl · R4 | 3.4 | 21 | **6.3** | 0.30 | 1.00 | ⚠ 비물리 — `R4` 가 2.8 Ω 로 작아 안 정해진다 |

★★★★ **그리고 이 분해가 같은 논문의 독립 관측과 일치한다**: `[인쇄]` **LPSI 에만**
2차 입자를 두르는 **O·P 퇴적층(2 µm)**이 생겼고 LPSCl 에는 `[인쇄]` "**not apparent**".
**덮으면 면적이 준다** ⇒ LPSI 0.37 ✔ · LPSCl 1.07 ✔.
⇒ **처방이 실제로 무언가를 갈랐다 — 그리고 두 번째 관측이 그 결과를 지지한다.**
★ 요점은 **새 실험이 아니라 같은 표의 두 열을 곱한 것**이라는 데 있다.

### ⚠⚠ 검사 A (신품, 입자 크기 축) — **처방의 전제가 흔들린다**

18호의 신품 논증: `R3` 비 0.5 = 접촉 면적 비 2.0–2.4 의 역수 ⇒ `[인쇄]` "uniform
physical contact". **면적이 유일한 차이라면 `C_dl` 도 2.0–2.4 배여야 한다.**
`[재현]` (`C_eff = Q^{1/p} R^{(1-p)/p}`):

| T | `R3(11.2)/R3(5.0)` | **`C_eff(5.0)/C_eff(11.2)`** | `p` 가 같나 |
|---|---:|---:|---|
| 283 K | 1.88 | **2.26** | ❌ 0.57 ↔ 0.76 |
| **293 K** | 2.10 | **0.68** | ✅ |
| **303 K** | 2.05 | **1.10** | ✅ |
| 면적 설명의 예측 | 2.0–2.4 | **2.0–2.4** | |

⇒ **`p` 가 같은 두 온도에서 2–3 배 어긋난다.** 맞는 유일한 온도는 **`p` 가 달라 두 `Q` 의
차원이 애초에 다른** 온도다.
⚠ **"반증" 으로 적지 않는 이유**: `[재현]` **같은 계면의 `C_eff` 가 283/293/303 K 에서
5.82 / 1.32 / 1.49 µF 로 4.4 배 움직인다.** 이중층 용량이 20 K 에 4 배 변하는 물리는 없다
⇒ **`Q` 는 이 적합에서 잘 안 정해지는 파라미터**이고, **Table S1 에서 ± 가 빠진 유일한
열이 `CPE2-C`·`τ3`** 다.

★★★ **그래서 처방이 한 단계 정련된다**:

> **`R_CT·C_dl` 채널을 쓰려면 `C_dl ∝ 접촉 면적` 을 먼저 검증해야 한다.**
> 검증 수단은 **면적을 아는 조작**(입자 크기·로딩)이고, 18호는 그것을 갖고 있으면서
> **우리 계산으로는 통과하지 못한다**. 즉 **처방은 "두 값을 보고하라" 가 아니라
> "두 값 + 면적을 아는 대조군을 같이 보고하라" 여야 한다.**

→ **2026-12-27**: 이 검증을 해 둔 논문이 있는지 찾았다. 활물질과 고체 전해질의 면에서는 찾지 못했다 — 찾은 것 가운데 면적과 용량을 둘 다 적은 편은 18호뿐이고, 면적과 임피던스를 재고도 용량 값이 (우리가 읽은 범위에) 없는 편이 적어도 넷이다. 목록과 비례가 깨지는 자리 여덟은 [[assb-double-layer-capacitance-vs-contact-area]].

⚠ **세 가지 대안을 18호는 검토하지 않는다**: (ㄱ) 두 입경 시료의 **고유 전하이동 속도가
다르다**(코팅 두께·표면 상태), (ㄴ) `C_dl` 이 접촉 면적의 대리가 아니다(**LiNbO₃ 유전층**이
용량을 지배), (ㄷ) **적합이 `R`–`Q` 를 교환한다**.

### 부수 결과 — 절대 스케일 (⚠ 가정 위, 인용하지 않는다)

`[재현]` 이중층 비용량을 **10 µF cm⁻²** 로 놓으면 293/303 K 의 `C_eff` 는 **실면적
0.13–0.15 cm²** 에 해당하고, 같은 전극의 NCM 기하 표면적은 18호 자신의 식 (4)
`S_w = 3M/(dr)` 로 **7.5 cm²** 다 ⇒ **활성 접촉이 입자 표면의 ≈2 %.**
⚠⚠ **이 숫자를 쓰지 않는다** — 비용량은 우리 가정이고 `C_eff` 가 4 배 흔들린다.
**다만 방향은 분명하다**: `[인쇄]` "completely immersed" · "uniform physical contact" 와
자기 용량 데이터가 맞지 않는다. ⇒ [[composite-cathode-percolation-utilization]] 의
`θ_AM` 이 **1 에 가깝다는 가정이 실측 지면 안에서 근거를 잃는 첫 자리**다.

## ★★★★ 처방의 세 번째 적용 (2026-09-22, `assb` 19호) — **부분 적용 + 전제 반증 + 대체 채널 획득**

`raw/papers/yoshida2024_four-electrode-assb-cell-li-transport.md`
(Yoshida, Ikezawa, Okajima, Arai, *Electrochim. Acta* **497** (2024) 144523, **CC BY**).
★ **18호와 같은 연구실**이고, **4전극 셀로 SE\|SE 계면 하나만** 잰다 — **전극이 없다.**

### 입력이 18호에 이어 다 있다

| 처방 입력 | 9호 | 16호 | 17호 | 18호 | **19호** |
|---|---|---|---|---|---|
| `R` | 적합 | Table 2 | 없다 | Table S1 + Fig. 5 | ✅ **Table 2**(3 셀 × 2–3 성분) |
| `C` / CPE `Q` | 없다 | Table 2 | 없다 | Table S1(± 없음) | ✅ **Table 2 — 저자가 Brug 식 [27]로 직접 계산해 인쇄** |
| CPE 지수 `p` | — | 0.89/0.81 | — | Table S1 | ✅ **0.55 – 0.96** |
| 면적을 바꾼 조작 | 없다 | 압력 2 점 | 없다 | 입자 크기 2 점 + 노화 | ✅ **압력 2 점 · 단면적 3 점 · 계면 유무 대조** |
| **면적을 아는 대조군** | 없다 | 없다 | 없다 | ⚠ **실패** | ⚠ **있다(`S` 3 점 · 계면 유무) — `C` 가 그 축에 안 붙어 있다** |
| **판정** | 곱을 적합 | 곱 위에서 골랐다 | 곱을 안 만들었다 | ★ 갈랐다 | ★ **부분 + 전제 반증 + 대체 채널** |

`[재현]` **식 검산**: 저자의 식 (1) `C = (Q·R)^{1/p}/R` 로 (a) P1 → **2.35×10⁻¹⁰ F**
(인쇄 2.3×10⁻¹⁰), (a) P2 → **3.6×10⁻³ F**(인쇄 3.8×10⁻³). **`C` 열은 재현된다.**

### ❌ 검사 A — **절대 크기**: 전제 `C_dl ∝ 접촉 면적` 이 두 번째로 깨진다

`[재현]` 계면 반원 `P2` 의 용량 = **1.6 – 3.8 mF**. 기하 단면(φ10 mm = 0.785 cm²)으로
나누면 **2.0 – 4.8 mF cm⁻² = 2000 – 4800 µF cm⁻²**.
이중층 비용량을 **10 µF cm⁻²** 로 놓으면 실면적/기하면적 = **200 – 480 배**.

★★★★ **접촉 면적은 기하 면적을 넘을 수 없다.**
⇒ **`P2` 의 `C` 는 접촉 면적의 대리가 될 수 없다.** 남는 해석 셋을 논문은 검토하지 않는다:
(ㄱ) 화학용량/공간전하 (ㄴ) 거칠기가 아니라 **분포형 요소**(`p` = 0.55–0.61 은 극단적으로
눌린 CPE) (ㄷ) **Brug 변환이 이 `p` 에서 물리 용량을 주지 않는다.**

⇒ ★★★ **전제가 같은 방향으로 두 번 연속 깨졌다.**
**18호 검사 A** = "예측(면적 비 2.0–2.4)보다 **2–3 배 빗나감**" →
**19호 검사 A** = "**물리 상한을 2–3 자릿수 초과**".
`[해석]` **`C_dl` 채널은 "쓰려면 검증하라" 가 아니라 "기본값은 실패" 로 내려간다.**

### ⚠ 검사 B — **셀 간 축**: `C` 채널과 `Ea` 채널이 **70 배 충돌**한다

`[재현]` `P2` 세 셀:

| 셀 | `R₂`/Ω | `C₂`/mF | `τ₂ = R·C`/ms | `Ea(R₂)`/kJ mol⁻¹ |
|---|---:|---:|---:|---:|
| LGPS \| LPSI | **12** | **3.8** | 46 | **27 ± 3** |
| LPSI \| LPSCl | **21.5** | **1.7** | 36 | **41 ± 3** |
| LGPS \| LPSCl | **29.3** | **1.6** | 46 | **42 ± 1** |

- **`C` 채널이 말하는 것**: `τ` 가 **36–46 ms, ±13 % 안**. `R` 비 2.44 ↔ `C` 비 2.375
  (**3 % 안에서 일치**) ⇒ **"세 계면은 유효 면적만 다르다"**(면적 차 **2.4 배**).
  ★ 논문도 같은 관찰을 `[인쇄]` "similar fitting parameters … including the time
  constant … **not different among the three cells**" 로 적는다.
- **`Ea` 채널이 말하는 것**: 장벽이 **15 kJ mol⁻¹** 갈린다.
  `[재현]` 298 K 에서 `A = R·exp(−Ea/RT)` ⇒ **2.21×10⁻⁴ / 1.40×10⁻⁶ / 1.27×10⁻⁶**
  ⇒ **전지수 인자 비 158 – 174 배.**

★★★★ **면적 차 2.4 배 ↔ 158 배 — 두 진단이 70 배 어긋난다.**
⚠ **단서(중요)**: 이것은 **노화 축이 아니라 재료 축**이다. 세 계면은 **물리적으로 다른
계면**이라 "면적만 다르다" 가 애초에 성립할 이유가 없고, **동일 계면의 두 상태**를
비교한 18호 검사 B 와 성질이 다르다. 그래도 **검사 A 가 `C` 쪽을 의심할 이유를 준다.**

### ⚠ 검사 C — **압력 축**: 적용 불가, **18호와 정반대의 결손**

`[도표]` Fig. 8(b) 560 → 840 kPa: `R₁` **−6.5 %**, `R₂` **−26 %**.
**그런데 `C`·`Q`·`p` 가 두 압력에서 인쇄되지 않는다.**
⇒ **면적을 바꾼 조작이 있는데 `C` 가 그 축에 없다.**
(18호는 반대였다 — `C` 는 있고 면적을 아는 조작이 실패했다.)
⚠ 그리고 `[재현]` **조립 기본값 420 kPa 의 `R₂`(21.5 Ω, Table 2)가 560 kPa 의
`R₂`(≈24.7 Ω, Fig. 8b)보다 작다 — 압력 추세와 반대** ⇒ **셀 간 산포가 압력 효과보다
크거나 같은 셀이 아니다. 논문은 둘 다 확인하지 않는다.**

### ★★★★ 대신 얻은 것 — **면적-불변 채널 `Ea`**

> `[인쇄]` "the Ea values of both R1 and R2 **do not show pressure dependence** …
> **the physical state of the interface does not
> affect the Ea but the resistance values**. It is thus proposed **Ea as the essential
> parameter** to describe the nature of the ion transport in this measurement system."

⇒ **`R(T) = A(θ) · exp(Ea/RT)` 에서 `Ea` 는 `θ` 와 직교하고 `A` 만 `θ` 를 탄다.**

| 관측 | 해석 |
|---|---|
| `Ea` 불변 + `R` 증가 | **면적/기하 쪽**과 양립 |
| `Ea` 증가 | **화학/장벽 쪽** — 면적만으로 설명 불가 |

★★ **이 채널의 장점**: `C_dl ∝ θ` 라는 (두 번 깨진) 전제를 **쓰지 않는다.**
⚠ **충분조건은 아니다** — `A` 에 면적 외의 항(시도 빈도·엔트로피)이 있고,
**검사 B 의 158 배 보상이 그 반례다.**
⚠⚠ **그리고 19호의 `Ea` 불변 근거 자체가 약하다**: **2 점 · n = 1 · 범위 1.5 배**,
그리고 같은 편이 드러낸 `Ea` 산포(아래)를 쓰면 **3 kJ mol⁻¹ 변화는 못 본다.**

★★★ **처방으로서의 값은 18호로 되돌아갈 때 나온다**: 18호는 `Ea` 를 신품(두 전해질계 · 네 항)뿐
아니라 **노화 전후로도 쟀다**(Table 1 — 네 항 × 두 계). `Ea(R3)` 는 LPSI 49 ± 6 → 54 ± 1(구간이
겹친다) · LPSCl 50 ± 2 → 63 ± 5(구간이 갈린다) kJ mol⁻¹ 로, 검사 B 의 결론(LPSI = 면적 ≈1/2.7 +
화학 ≈2.4 배, LPSCl = 화학만)과 방향이 같다. `[해석]` 이 값으로 검사 B 를 `C` 없이 다시 계산하지는
않았다 — 독립 확인으로 세지 않는다.

### ★★★★ 그리고 **대조군의 형태**를 보여 준다 — 18호 검사 A 의 대안

`[도표]` Fig. 7: **LPSCl 펠릿 한 장 안에 RE 둘을 함께 성형한 셀에는 `P2` 가 없고**
(Z′ 72→162 Ω, P1 + P3 만), **같은 LPSCl 펠릿 두 장을 포갠 셀에는 `P2` 가 생긴다**(≈8 Ω).
⇒ **같은 재료 · 같은 공정 · 계면 하나만 다른 두 셀.**
`[해석]` **접촉 손실 연구가 원하는 "접촉을 아는 대조군" 의 교과서적 모양**이고,
복합양극 판으로 옮기면 **같은 활물질·SE·공정에서 계면 수/면적만 바꾼 전극 쌍**이다.
⚠ 단서 셋: 두 셀의 `R₁` 이 **162 ↔ 291 Ω** 로 1.8 배 달라 `d`·`S` 가 다르고(값 미인쇄),
`P3` 가 양쪽에 다 있으며 크기가 다르고, **n = 1**.
⚠⚠ **그리고 논문은 이것을 1 차 근거로 쓰지 않는다** — 1 차 근거는 4 점 중 하나가
4.5 배 이상치인 `R₂`–`d` 그림이다(닻 카드 §19호 절 7).

### ★★★ 부수 — 이 편이 주는 **적합 파라미터 산포의 하한**

`[도표]` LPSCl\|LPSCl 셀의 `Ea(R₁)` = **45.5 ± 0.1** kJ mol⁻¹. `R₁` 은 정의상
**LPSCl 벌크뿐**인데 같은 물질의 Table 1 값은 **40.5 ± 0.3** 이다.
⇒ **5.0 kJ mol⁻¹ = 인쇄된 ± 의 12–50 배. 논문 무언급.**
★ 저자 스스로 `[인쇄]` **성형법(냉간↔열간)이 `Ea` 를 11 kJ mol⁻¹ 움직인다**고 적는다.
다른 둘: **Li-In 전극 임피던스 39 ↔ 172 Ω (4.4 배, n = 3 · 셀마다 전해질 쌍이 다르다)** ·
`[인쇄]` **`P3` 가 셀마다** — **Table 2 4.8 Ω ↔ `[도표]` ≈35 Ω (7 배)**.
⇒ `[해석]` **등가회로 파라미터를 점추정으로 보고하는 관행의 야생 눈금**이고,
**18호 검사 B 의 단서 (ㄹ)(셀 간 산포 ±20 % 추정)에 붙는 실측 상한**이다.

## ★★★★ 처방의 네 번째 적용 (2026-09-22, `assb` 20호) — **주파수 영역이 없는 편, 그리고 처방이 시간 영역으로 번역된다**

`raw/papers/chang2020_embedded-in-reference-electrode-assb-limiting-factors.md`
(Chang 외 2020, *Ionics* 26, 1555–1561). **2019년 접수 — 흡수 당시 기준극 편(16–20호) 가운데 시간이 가장 이르다.**

### 입력 점검 — 1·2단계는 적용 불가

| 처방 단계 | 필요한 입력 | 20호 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R_CT` **와** `C_dl` 을 같이 | `equivalent circuit`·`capacitance`·`C_dl` **0회**, 본문 `impedance` **0회**(5회 전부 참고문헌), `EIS`·`Nyquist`·`DRT` **0회** | ❌ **주파수 영역이 통째로 없다** |
| **2단계** (18호) | + 면적을 아는 대조군 | 셀 **1 개**, 면적 축 없음 | ❌ |
| **3단계-a** (19호) | `Ea` 를 면적-불변 채널로 | 본문 `Ea`·`Arrhenius`·`temperature` **0회** (정규식 2건은 참고문헌 저자 이니셜 "Suslov EA" 오검출, 확인함) | ❌ |
| **3단계-b** (19호) | `C` 가 물리 상한 안인가 | ★ **시간 영역으로 번역하면 있다** | ✅ **적용** |

### ★★★★ 3단계-b 의 번역 — `C = τ / R`, 그리고 즉시 실패한다

20호는 EIS 대신 **단일 정전류 스텝의 3시상수 분해**를 쓴다:
`[인쇄]` `R₀` = 순간 강하 / I · `R_ct` = 이어지는 **비선형** 강하 / I ·
`R_p` = 그 뒤 **~1 h 의 선형** 강하 / I.
⇒ **비선형 구간의 지속이 곧 그 성분의 시상수다.** 따라서 19호의 상한 검사가
그대로 걸린다:

| 양 | 값 | 근거 |
|---|---|---|
| `R_ct`(Cell, 방전) | **670 Ω** | `[인쇄]` Table 1 |
| 비선형 구간 지속 | **≈0.8–1.2 h** (합류 ≈3–5 τ 로 보면 τ ≳ 300 s) | `[도표]` Fig. 4a |
| ⇒ `C = τ / R_ct` | **≈1.5 F = ≈1 F cm⁻²** (A = 1.539 cm²) | `[재현]` |
| 이중층 상한 | **≈10⁻² F cm⁻²** | 20호 digest 기준 (19호 절은 10 µF cm⁻²) |
| **초과 배수** | **10² – 10³ 배** | `[재현]` |

⇒ **`R_ct` 라 이름 붙은 성분은 전하이동이 아니다.** 19호가 `P2` 에서 찾은
**200–480 배** 초과보다 **한 자릿수 더 크다** — 그리고 이번에는 그 위에
**기구 서사**가 얹혀 있다(`[인쇄]` *"the de-alloying reaction is known to be
faster than the alloying reaction"*). **서사는 이름표를 잃는다.**

### ⇒ 처방에 **4단계**를 더한다

> **4단계**: *"**시간 영역 분해에도 같은 검사를 건다.** 성분의 시상수 τ 와
> 저항 R 로 `C = τ/R` 을 만들어 물리 상한 안인지 본다. 주파수 영역 분해가
> 없다고 해서 이 검사를 면제받지 않는다."*

계보: "두 값을 같이"(16호) → "+ 면적을 아는 대조군"(18호) →
"+ `C` 가 물리 상한 안인지 + `Ea` 를 면적-불변 채널로"(19호) →
**"+ 시간 영역에도 같은 상한 검사"(20호)**.

### ★★★ 그리고 이 편에 곱 축퇴가 있다 — **음극에서, 방정식 없이**

20호는 식을 한 줄도 쓰지 않는데도 곱에 걸린다. **진단 → 처방 사이**가 그 자리다:

| | 20호가 말한 것 | 어느 인자 |
|---|---|---|
| 진단 | `[인쇄]` *"**sluggish kinetics**"* — 음극 합금화 쪽 (근거: 음극 `R_ct` 135→340, `R_p` 60→170) | **`j₀`** |
| 처방 | `[인쇄]` *"refine the particle size and optimize the morphology **for larger interface areas**"* | **`A`** |

`[재현]` 그리고 두 인자가 실제로 갈리지 않는다: 음극은 **8.4배 과잉**
(Li₄.₄Si 2011 mAh g⁻¹ × 0.06 g = 120.7 mAh vs 양극 14.34 mAh)이고 사이클된
DOD 는 **11.2 %** 인데, 그 11 % 에서 음극 전위가 **0.29 V** 움직여 충전을 끊는다.
설명은 둘 중 하나다 — **(a) 극심한 분극** 또는 **(b) 접근 가능한 음극 분율
≈1/9 이하**. **`R₀`·`R_ct`·`R_p` 세 수로는 가를 수 없다.**
⇒ **이 페이지의 곱이 양극(`A_eff·ε_p/R_s`)뿐 아니라 음극에도 같은 모양으로
있다**는 첫 표본이고, **모델 없이 문장만으로도 걸린다**는 것을 보인다.

### ⚠ 부수 — 뺄셈으로 만든 "접촉 저항" 의 이름표

`[인쇄]` σ = 1.8×10⁻⁴ S cm⁻¹ ⇒ SE **448 Ω**, 측정 `R₀`(Cell) **810 Ω**, 차
**362 Ω** 을 *"layer-to-layer … contact resistance"* 로 배정한다.
`[재현]` 448 Ω 은 **정확히 재현된다**(L = 1240 µm, A = 1.539 cm²). 그러나 뺀 것은
**분리막 SE 슬래브뿐**이고, 남은 값에 `[도표]` **388 µm 양극 · 438 µm 음극
복합체 내부의 이온 경로**가 통째로 들어 있다 — ε_SE = 0.4 · 굴곡도 2 · 평균 경로
가정에서 **양극 복합체만 ≈350 Ω** 이다.
⇒ **뺄셈 잔차에 물리 이름을 붙이려면 뺀 항의 완전성을 먼저 보여야 한다.**
이 페이지의 곱 축퇴와 **같은 병**의 옴 판이다.

## ★★★★ 처방의 다섯 번째 적용 (2026-09-23, `assb` 21호) — **`C` 없이 τ 로: 한 쌍 통과 · 한 쌍 기각, 그리고 "전하이동" 이 세 번째로 상한을 넘는다**

`raw/papers/sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode.md`
(Sedlmeier 외 2023, *J. Electrochem. Soc.* 170, 030536, CC BY). 리튬화 금선 미세 기준극으로 **Li|Li** 와
**InLi|InLi** 대칭형 파우치의 두 전극 임피던스를 따로 잰다. **양극이 없다** — 곱의 자리는 **음극 계면**이다.

### 입력 점검

| 처방 단계 | 필요한 입력 | 21호 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | `capacitan*`·`equivalent circuit`·`fit*` **0 회** — `C` 는 없다. **그러나 꼭짓점 주파수가 인쇄되고(712 Hz · 0.5 Hz · 720 Hz · 1 Hz) 그림에 같은 주파수 마커가 있다** | ✅ **τ 형으로 적용** |
| **2단계** (18호) | + 면적을 아는 대조군 | 4.0 cm² 공칭, 정렬 어긋남은 `[인쇄]` "cannot be excluded" | ❌ |
| **3단계-a** (19호) | `Ea` | 25 °C 한 점 | ❌ |
| **3단계-b** (19호) | `C` 가 물리 상한 안인가 | `C = 1/(2π f_apex R)` | ✅ **반원마다 판정이 갈린다** |
| **4단계** (20호) | 시간 영역에도 같은 검사 | 6단계 소전하의 "이중층 충전" 설명 | ✅ **실패** |

### ★★★ 1단계를 τ 로 — `C` 가 없어도 된다

면적만 바뀌면 `R ∝ 1/A`, `C ∝ A` 라 **τ = RC 가 보존**되고, 동역학만 바뀌면 `C` 는 두고 `R` 만 움직여
**τ 가 바뀐다.** ⇒ **같은 주파수 마커가 두 스펙트럼의 같은 자리(꼭짓점)에 있는가** 만 보면 된다.

| 쌍 | `R` | τ | ⇒ `C` 비 | 면적 가설 | 판정 |
|---|---|---|---|---|---|
| **Li\|Li 계면 반원 WE ↔ CE** | `[도표]` ≈5.5 ↔ ≈2.5 kΩ cm² | `[인쇄]` 공통 **712 Hz** | 1/2.2 | 1/2.2 | ✅ **면적 서명** |
| **InLi-(Li) CE ↔ InLi-(In) WE 저주파 호**(8단계) | `[인쇄]` ≈320 ↔ ≈90 Ω cm² | CE `[인쇄]` **1 Hz** · WE `[도표]` **1 Hz 에서 이미 Im ≈ 0** ⇒ 꼭짓점 **≳5 Hz**(이상 RC) | `[재현]` **≳1.4** | **0.28** | ❌ **정렬 어긋남 기각(≥5배)** |

- 쌍 ①: 저자의 두 설명 — 스트리핑 **거칠어짐** · **정렬 어긋남** — 은 **둘 다 면적**이라 처방과 맞는다.
  ⚠ **처방은 면적 ↔ 동역학을 가르지, 면적의 두 원인은 못 가른다.** `[재현]` 스트리핑 3 µAh 는 4 cm² 에
  균일 **3.6 nm** — 거칠어짐으로 2.2배는 크기가 모자라 보인다(`[추론]`).
- 쌍 ②: 저자는 경쟁 설명 셋(① 정렬 어긋남 ② SEI ③ 계면 Li 고갈)을 **인쇄하고 가르지 않는다.**
  τ 가 **면적 가설을 지운다** — **18호 검사 B 에 이어, 논문 안에 가를 입력이 있었던 두 번째 사례**다.
  ⚠ CPE 형 분포 호면 꼭짓점 하한 ≈5 Hz 가 흔들린다.

### ★★★ 3단계-b — "전하이동" 이 세 번째로 상한을 넘는다

| 반원 | `[인쇄]` 배정 | `[재현]` `C` | 10 µF cm⁻² 대비 | 판정 |
|---|---|---:|---|---|
| Li\|Li 712 Hz | SEI + 물리 접촉 | 0.04 / 0.09 µF cm⁻² | 10⁻² | 막·수축형과 **양립** |
| InLi-(Li) 720 Hz | 물리 접촉 + SEI | ≈1 µF cm⁻²(R ≈235 추정) | 10⁻¹ | **양립** |
| **InLi-(Li) 1 Hz** | **전하이동** | **≈0.50 mF cm⁻²** | **≈50배** | ❌ |
| **Li\|Li 0.5 Hz** | **전하이동** | **≳0.64 mF cm⁻²** | **≳64배** | ❌ |

⇒ 계보: **19호 `P2`(200–480배) → 20호 `R_ct`(시간 영역) → 21호 저주파 호(50–64배)**. 금속 박이라 실면적 ≈
기하면적 — 거칠기로 50배를 채울 수 없다. `[추론]` **2상 평탄(In/In₁Li₁)의 dQ/dE 가 커서 화학용량이
크다** ⇒ 이 호는 **Li 저장과 결합된 과정**이고, 저자의 ③(계면 Li 고갈)과 같은 쪽이다.

⚠⚠ **기준값 정리(이 페이지의 부채)**: 19호 절은 이중층 **비용량 10 µF cm⁻²** 로 200–480배를 냈고, 20호 절의 표는
**"이중층 상한 ≈10⁻² F cm⁻²"** 로 적고 1 F cm⁻² 를 **10²–10³배**라 했다 — **두 값은 10³ 배 다르다**(10 µF 기준이면
20호는 10⁵배). **결론(20호 `R_ct` 는 전하이동이 아니다)은 어느 기준으로도 안 바뀐다.** 그러나 **21호의 0.5 mF cm⁻²
는 관대한 상한(10⁻² F cm⁻²)으로는 통과한다** ⇒ **판정이 기준에 걸린다.** 이 절은 **비용량 10 µF cm⁻² × 거칠기
(금속 박 ≲ 수 배)** 를 기준으로 쓴다.

### 4단계 — "이중층 충전" 설명이 실패한다

`[인쇄]` 6단계에서 InLi-(In) 0.39 µAh cm⁻²(ΔV 1.38 V) · 순수 In 0.32 µAh cm⁻²(ΔV ≈0.1 V) 의 출처 후보로
"simple capacitive currents (i.e., double-layer charging)". `[재현]` `C = Q/ΔV` = **≈1.0 mF cm⁻²** · **≈11.5–23 mF cm⁻²**
(분리막 IR 49 mV 를 빼면 뒤쪽) = **10²–10³배** ⇒ **실패.** 남는 것은 저자의 다른 둘(Li 불순물 · 고용체 Li).

### 부수 — AC = DC 일치는 값이지 배정이 아니다

`[인쇄]` 과전압 75 mV ↔ 375 Ω cm² vs 임피던스 365 · 150 mV ↔ 750 vs 800 ⇒ `[재현]` **3 % / 6 %** —
시간↔주파수 영역 **값** 일치(19호는 셀 셋 중 둘이 5 % 안에서 맞고 하나가 CV 114 ↔ Nyquist 183 Ω 로 어긋났다). 저자는 이것으로 *"reliable values"* 를
말하지만 **경쟁 설명 셋은 그대로 남긴다** — Q4 열네 번째 성질. ⚠ `[재현]` 두 값 모두 **분리막 절반 ≈245 Ω cm²**
(33–65 %)를 품는다.

### 음극 판 곱 축퇴(20호)와의 연결

20호는 진단(동역학) ↔ 처방(면적)이 어긋났다. 21호는 **높은 절대 저항**을 `[인쇄]` *"the low fabrication (∼70 MPa)
and the low applied stack pressure (∼20 MPa)"* — **접촉 면적 쪽** — 으로 돌리고, **CE ↔ WE 의 차이**는 (정렬 어긋남과 나란히) SEI · 고갈
(**화학·농도 쪽**)으로 돌린다. **τ 처방은 뒤쪽(차이)에서 면적을 기각했고, 앞쪽(절대 크기)은 대조군이 없어 시험되지
않는다.** ⇒ 같은 논문 안에서 **"면적" 과 "동역학" 이 다른 비교에 각각 배정**된다 — 처방이 걸 수 있는 곳은 **비교가
있는 곳뿐**이다.

## ★★★★ 처방의 여섯 번째 적용 (2026-09-23, `assb` 22호) — **주파수 영역 없음 · 대신 구조 채널이 곱의 한 인자를 뗀다**

`raw/papers/strauss2018_cathode-particle-size-inactive-fraction-assb.md` (Strauss 외 2018, *ACS Energy Lett.* 3, 992−996).
입자 크기(d₅₀ 4.0 / 8.3 / 15.6 µm)를 바꾸면 **면적(∝1/d)·접촉 분율·확산 길이가 같이** 움직인다 — 곱 축퇴의 교과서 설계다.

### 입력 점검

| 처방 단계 | 필요한 입력 | 22호 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` | `impedan*`·`capacitan*` **본문·SI 0 회** | ❌ |
| **2단계** (18호) | + 면적을 아는 대조군 | LIB 대조(같은 CAM, 크기 효과 없음) + **M ↔ L 같은 로트 체 분리 쌍**. ⚠ BET·밀링 후 입도 0; 액체는 2차 입자 기공을 적셔 SE 접촉 면적의 대조가 아니다 | ⚠ 부분 |
| **3단계-a** (19호) | `Ea` | 25 °C 한 점 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | `C` 없음 | ❌ |
| **4단계** (20호) | 시간 영역 상한 검사 | 전자 차단 DC 분극(Fig. S6b): `[도표]` τ ≈5–10 h · `[재현]` R ≈60 kΩ ⇒ **C ≈0.4–0.8 F cm⁻²** | ✅ **계면 아님** — 혼합전도체의 화학량 분극; `[도표]` 60 h 에도 전류 감소 ⇒ **σ_ion 은 상한** |

### ★★★ 처방 표에 없던 채널 — "SOC 추종 상 분율"

ex situ XRD 2상 Rietveld 가 **`ε_p` 쪽(쓰이는 부피)을 구조로 직접** 잰다(`[인쇄]` 불활성 2 / 27 / 31 %).
곱 `A_eff · ε_p / R_s` 에서 `ε_p·θ` 가 떨어져 나가고, `R_s` 는 d₅₀ 로 알려져 있으므로 **남는 것은 `A_eff · j₀`** 다.
그 나머지는 갈리지 않는다: `[도표]` 분극(dQ/dU 봉우리, LIB 대비) **+80 / +130 / +190 mV** ↔ `[재현]` 활성 CAM
면적당 전류 비(∝ d/θ) **1 / 2.8 / 5.5** — 선형 동역학이면 면적 설명이 과잉, Tafel 영역이면 부족하지 않다.
저자는 `[인쇄]` "deterioration of kinetics" + "insulating layer increases the kinetic barrier" 로 **`j₀` 쪽 끝**을 고른다
(16·20호와 같은 한쪽 끝 선택, 식 없이).

⇒ **처방 표에 한 줄을 더한다**: *"SOC 추종 상 분율(ex situ/operando 회절) — `θ·ε_p` 를 뗀다. 열화 판에서는 **두 SOC 에서**
찍어 **SOC 를 따라가지 않는 상**의 분율을 쓴다(고립 당시 SOC 에 얼어붙은 상은 pristine 이 아닐 수 있다). 반사 기하의
정보 깊이(수–수십 µm)와 측정 면(집전체/분리막)을 함께 적는다."*

### 원인 배정도 곱 위에 있다

`[인쇄]` 불활성의 원인 = "lack of **electronic** contact", 근거 = 별도 펠릿의 벌크 부분 전도도(Fig. 4). `[도표]`
σ_e/σ_ion ≈550 / ≈50 / ≈1.5 인데 불활성은 M ≈ L; L 에서 σ_e ≈ σ_ion. ⇒ **전자 ↔ 이온 고립도 이 자료로 갈리지 않는다** —
그리고 Fig. 4 의 두 y 축 자릿수 간격이 달라(5 ↔ 3) **그림 인상이 값과 반대**다.

## ★★★★ 처방의 일곱 번째 적용 (2026-09-23, `assb` 23호) — **1단계가 상태축 위 연속 곡선으로 완전 적용된다 · 결과는 화학 형**

`raw/papers/koerver2017_capacity-fade-interphase-chemomechanical-ncm811-lps.md` (Koerver 외 2017, *Chem. Mater.* 29, 5574−5582 — "접촉 손실의
실험 원전"). 원전은 **계면층(CEI)** 과 **탈리튬 수축 접촉 손실**을 둘 다 주장하고 **가르지 않는다** — 그런데 SI 가 양극 호의 `R` 과 `C` 를
**두 셀(In · LTO 상대극) × 네 구간(1·2 차 충·방전)** 으로 인쇄한다. 이 곱의 두 인자(`A_eff` ↔ `j₀`)가 바로 두 기구다
([[assb-interphase-vs-contact-loss-attribution]]).

### 입력 점검

| 처방 단계 | 필요한 입력 | 23호 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | Fig. 4 + **S2**(In) · S6 + **S7**(LTO) — OCV 위 연속 | ✅ **계보 첫 연속 곡선** |
| **2단계** (18호) | + 면적을 아는 대조군 | 면적 대조 없음. **S3 무전류 기계 이완**(S4 XPS 로 화학 불변) | ⚠ **전제 양성 대조 — 한 호 통과, 한 호 실패** |
| **3단계-a** (19호) | `Ea` | 25 °C 한 점 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | 양극 호 기하 2.3–3.3 µF cm⁻² · `[추론]` 실면적(입자 ∅6–9 µm `[도표]`) ≈0.10–0.15 µF cm⁻² | ✅ **양극 호 통과(DL 의 ≈1–2 %)** — 19·20·21호 연속 실패와 다르다 |
| 〃 | 〃 | 음극 호 0.5–6.4 mF cm⁻² | ❌ **DL 의 50–640 배** — "R_SE/Anode" 는 합금 화학 용량 (`[추론]`) |
| **4단계** (20호) | 시간 영역 | DC 과전압 ~100 mV ↔ EIS 25 mV | ⚠ 4 배 불일치, 그리고 **충전만 이동**(S1a) ⇒ DC 쪽은 옴이 아니라 **창 이동** (`[추론]`) |

### ★★★★ 1단계 결과 — 여섯 비교 중 다섯이 동역학 끝

| 셀 · 구간 | `R` 비 | 면적 예측 `C` 비 | 관측 `C` 비 `[도표]` |
|---|---|---|---|
| In · 첫 충전 3.25 → 3.53 V | ×2.45 | ×0.41 | **×1.05** |
| In · 둘째 충전 | ×1.5 | ×0.66 | **×1.0** |
| LTO · 첫 충전 | ×1.7 | ×0.59 | **×1.0** |
| LTO · 첫 방전 | ×1.8 | ×0.54 | **×0.96** |
| In · 첫 충전 전체 3.00 → 3.53 V | ×3.0 | ×0.33 | ×1.7 (면적과 반대 방향) |
| In · 첫 방전 끝 | ×1.65 | ×0.61 | ×3.0 — ⚠ **호 혼합**(같은 구간 `C_anode` ≈20 µF 로 붕괴, 두 호 주파수 비 ≈6 배) |

⇒ **EIS 창 안의 양극 저항 증가는 `j₀`(화학) 형**이다. 원전 **본문**의 CEI 배정은 원전 SI 로 지지되고, **초록**의 "contact loss … further
increasing the interfacial resistance" 는 지지되지 않는다. 16호(한쪽 끝을 골랐다) · 18호(`or` 를 남겼다)와 달리 23호는 **양쪽을 다 주장했고,
SI 가 한쪽만 남긴다.**

### ⚠ 이것이 곱을 푼 것은 아니다

- 푼 것은 **`R` 의 변화분**이다. **용량**의 분할(`θ` ↔ `η` ↔ `Q_material` ↔ 상대극)은 **0** 이다 — `[재현]` 원전 숫자로 계면층의 패러데이 몫 ≈4 %,
  옴 몫 ≲3 % 이고 나머지 ≳85 % 는 미배정([[assb-apparent-capacity-decomposition]] §23호).
- **완전히 고립된 입자는 호에서 빠진다.** 고립 분율 `f` 는 `R/(1−f)`, `C(1−f)` 로 역시 면적 서명을 내야 하므로 `C` 평탄은 **첫 충전 중 새 고립이
  ≲10–20 %** 라는 **약한 상한**이다(`[추론]`, 판독 분해능).
- 전제 `C ∝ 면적` 은 **18·19호에서 깨졌고** 23호 양성 대조는 **한 호**뿐이다. 그리고 CPE → C 환산식이 인쇄되지 않았다.

## ★★★★ 처방의 여덟 번째 적용 (2026-09-23, `assb` 24호) — **수송 곱 `σ_bulk·ε/τ²` 에서 4단계가 적용되고, 상태축 R·C 는 없다**

`raw/papers/stavola2023_lithiation-gradients-tortuosity-thick-nmc111-argyrodite.md` (Stavola 외 2023, *ACS Energy Lett.* 8, 1273−1280). 이 편의 곱은 **두 층**이다 —
전극 척도 **수송** `σ_eff = σ_bulk·ε/τ²`(이 페이지 ③ 채널의 본체, 상세 [[assb-tortuosity-factor-effective-conductivity-split]]) · 입자 척도 **동역학** `A_eff·j₀`(봉우리 이봉 해석).

### 입력 점검

| 처방 단계 | 필요한 입력 | 24호 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | TLM `R1`·`Q1,a1`(+`Q2` / `Qp`) — **조성축**(40–95 %), 신품 차단 셀만. CPE 지수 `[인쇄]` 0.02–0.89 · Q 단위 "ohm cm" | ❌ **상태축 0** — 23호의 "같은 상태축 위 R·C" 를 적용할 궤적이 없다 |
| **2단계** (18호) | + 면적을 아는 대조군 | 면적 대조 없음 · ★ **코팅 쌍 = 화학 대조**(계보 첫 통제 쌍) · 두께 쌍 50 ↔ 110 µm(한 셀, 정량 0) | ⚠ 여집합만 |
| **3단계-a** (19호) | `Ea` | 실온 한 점 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | C 환산 불가 | ❌ |
| **4단계** (20호) | 시간 영역 | ★ **같은 `σ_eff` 를 두 영역에서** — EIS(주파수, 신품 펠릿) ↔ operando 리튬화 구배 역적합(시간, DC) | ✅ `[재현]` LPSC **70 % 0.93(통과) · 80 % 0.34(실패)**; 옴 강하 차수로도 80 % 만 ≈3–5 배 부족 |

### ★★★ 4단계 실패분의 배정 — 곱의 모든 인자 + 처방 표 밖의 하나

80 % 셀의 ≈3 배는 `ε`(가정 14 % ↔ `[재현]` 두께 함의 21–38 %) · `τ²`(저자 선택 — "evolved") · 접촉(`[인쇄]` 정의상 `τ²` 안의 "point contacts") · **제조 압력(50/150 ↔ 100 MPa)**
어느 쪽에도 들어간다. 원전은 **`τ²` 끝**을 고르고 기구로는 **접촉**("NMC shrinks … rearrangement of particle contacts")을 댄다 — **16·20·22호의 "한쪽 끝 선택" 이 수송 곱에서 반복된다.**
⇒ 처방 표에 **"두 영역 대조의 시편 조건"** 줄을 더했다.

### ★★ 23호 원칙("R·C 를 같은 상태축에서")의 자리 — 다른 채널로 나타난 같은 문제

상태축 EIS 가 없어 R·C 분류는 못 한다. 그러나 **봉우리 이봉**(입자 모집단 이질성)의 원인이 `j₀`(계면층, `[인쇄]` 저자 배정) ↔ `A_eff`(접촉) ↔ 자촉매 동역학(원전 ref 51)으로
같은 곱 위에 있고, **코팅 쌍이 첫째를 떼는 대조군**이다: `[인쇄]` 코팅에서 이봉이 약하다 ⇒ **이봉의 코팅 의존분은 화학 형** — 23호 SI 판정("양극 저항 증가는 화학 형")과 같은 방향.
⚠ n = 1 씩, 코팅 행 내부 불일치(24호 D17).

### ⚠ 이것이 곱을 푼 것은 아니다

- 수송 곱의 **분할**(`ε` ↔ `τ²` ↔ 접촉)은 0 이다 — 원전 Table S8 이 **같은 `σ_eff` 에서 `ε` 규약만으로 반대 추세**를 낸다(24호 D1).
- 동역학 곱(`A_eff·j₀`)은 이봉 해석에서 **코팅 의존분만** 화학으로 가고, 나머지는 안 갈린다.
- 용량의 분할(`θ` ↔ `η` ↔ `Q_material` ↔ 상대극)도 0 — 첫 사이클 비가역 ≈0.2 Δx 는 70 · 80 % 셀에서 깊이 균일이라 `η(z)` 는 아니라는 것까지다.

## ★★★★ 처방의 아홉 번째 적용 (2026-09-23, `assb` 25호) — **신품 쌍의 2단계가 처음 통과하고, 열화 쪽 1단계는 그림 자료 때문에 막힌다**

`raw/papers/zhou2025_tailored-cathode-microstructure-low-pressure-assb.md` (Zhou 외 2025, *ACS Energy Lett.* 10, 966−974). NCM811–Li₆PS₅Cl–VGCF 복합양극에서 **SE 입도만** 바꾼 쌍(coarse ↔ fine)을
운전 압력 30 · 10 · 2 MPa 에서 100 사이클 — 2전극, Li 금속.

### 입력 점검

| 처방 단계 | 필요한 입력 | 25호 | 판정 |
|---|---|---|---|
| **1단계** (16호 · 23호) | 같은 상태축 위 `R`·`C` | `R` 은 1·100 사이클 × 3 압력 × 2 조성(S19 막대) · **`C`(CPE) 미인쇄** · τ 대리(DRT 회색 창)는 **12 곡선 중 5 개가 2 개의 곡선**(`[재현]` ≤0.21 Ω) | ❌ 깨끗한 1↔100 짝은 10 MPa 하나이고, 그 짝의 조성 배정이 범례 모순에 걸려 `C` ×**0.77**(면적 형) ↔ ×**1.20**(화학 형)으로 **판정이 뒤집힌다** |
| **2단계** (18호) | + 면적을 아는 대조군 | ★ **SE 입도 쌍 + BET**(6.02 → 9.24 m² g⁻¹) | ✅(부분) — 아래 |
| **3단계-a** (19호) | `Ea` | 온도 한 점 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | 신품 P4 `C` = τ/`R` | ✅ CAM 면적당 ≈2–27 µF cm⁻² (입도 1–5 µm 가정) |
| **4단계** (20호) | 시간 영역 | GITT(100 뒤) — 펄스·휴지 미기재 | ❌ |

### ★★★ 2단계 — 신품 쌍에서 면적 서명이 통과한다

`[인쇄]` `R_ct` 17.3 → 9.9 Ω(×0.572), `[도표]` Fig. 1f P4 τ ≈2.9 → ≈4.1 ms(×1.41) ⇒ `[재현]` `C` ×**2.47**(DRT 높이 비 0.84 를 `R` 비로 쓰면 ×**1.68**).
면적만 바뀌었다면 `C` 비 = 1/`R` 비 = **1.75**, 독립 측정 BET 비 = **1.53**. ⇒ **방향과 자릿수가 맞는다.** 18호 검사 A(**CAM** 입도 쌍)에서는 `C` 가 면적 설명을 따르지 않았다 —
`[추론]` **어느 상의 입도를 바꾸느냐**가 전제 `C ∝ 면적` 의 성립을 가른다(CAM 을 바꾸면 2차 입자 내부 호가 같이 바뀐다 — 18호 R4).
⚠ ECM 과 DRT 가 `R` 비를 다르게 준다(0.57 ↔ 0.84) · BET 는 SE 분말 면적 · SE 벌크 σ(×0.66)·밀도가 같이 변했다.

### ★★★ 저자가 `C ∝ 면적` 을 스스로 인쇄했다 — 그러나 다른 봉우리에

`[인쇄]` P1(입계) "the increase in time constant indicates a rise in the capacitance … **capacitance is positively correlated with the electrochemical surface area** … attributed to the increased
interfacial area". **계보 첫 저자 자신의 `C ∝ 면적` 추론**이다. ⚠ `[추론]` 직렬 입계(벽돌층 모형)의 용량은 **결정립 크기에 비례**(`C_gb ∝ D/δ`)해 입자가 작아지면 **줄어야** 한다 —
P1 에서는 방향이 반대다. 같은 추론을 **P4(양극 전하이동)** 에 걸면 위처럼 양립한다 ⇒ **맞는 추론을 틀린 봉우리에 걸었다.**

### ⚠ 열화 쪽 — 원전이 스스로 "못 가른다" 고 적는다

`[인쇄]` "`R_SSE/NCM` contains both the charge transfer resistance … and the CEI resistance … **indistinguishable because there is only one semicircle**". 우리도 가를 입력(`C(N)`)이 없다.
그리고 그 위에 **17호 함정**이 얹힌다 — `[도표]` S19 에서 `ΔR_anode` 가 `ΔR_NCM` 의 ≈4 배(2 MPa coarse 2020 ↔ 535 Ω), `[재현]` 방전 전압 하강 ≈0.30–0.37 V 의 ≈80 % 가 Li 계면(↳ 2026-11-17 §3-b (티): ref 23 = 84호 — 두 전극 CT 를 같은 τ 에 겹쳐 인쇄 · 회로로 못 가름 · 양극 몫은 대칭 셀 빼기 · 자기 결론은 양극 지배 → ≈80 % 는 25호 회로 이름표 조건부 · 25호 본문 ref 23 문장 대조 전).
⇒ **양극 곱을 풀기 전에 상대극 몫을 빼야 한다** — 2전극에서는 뺄 수 없다.

### 처방 표에 한 줄

**"SE 입도 쌍 + 분말 BET"**(위 표). 조건: SE 벌크 전도도·밀도가 같이 변하면 고주파 호가 교락된다 — 25호는 둘 다 변했다.

## ★★★ 처방의 열 번째 적용 (2026-09-23, `assb` 26호) — **모델 편 · 빌린 데이터: 1–4단계 전부 막히고, 곱은 다른 모양으로 나타난다**

`raw/papers/iwakiri2024_new-ssb-model-parameter-estimation-sensitivity.md` (Iwakiri 외 2024, *Electrochim. Acta* 508, 145202). 박막 Li/LiPON/LCO 1차원 모델을
**남의 4 율 방전곡선**(Raijmakers 2020)에 Nelder–Mead 로 맞춘 편. 실험 데이터가 있으므로(빌린 것) 처방을 적용한다.

### 입력 점검

| 처방 단계 | 필요한 입력 | 26호 | 판정 |
|---|---|---|---|
| **1단계** (16호 · 23호) | 같은 상태축 위 `R`·`C` | EIS 0 · **모델이 이중층을 가정으로 배제**(`[인쇄]` 가정 2) | ❌ 모델 수준 봉쇄 |
| **2단계** (18호) | + 면적 대조군 | 셀 1 개 | ❌ |
| **3단계-a** (19호) | `Ea` | 293 K | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | `C` 없음 | ❌ |
| **4단계** (20호) | 시간 영역 | CC 방전만 | ❌ |
| 표 "율 스윕" | 여러 율 | **0.2 · 2 · 4 · 6 C** | ⚠ 데이터는 있고 손실 하나에 합쳤다 |
| 표 "`J^T J`" | 적합점 야코비안 | 스윕 곡선(열)은 인쇄 — 대역 · 1C | ⚠ 곱은 안 만들었다 → 위 표 새 줄 |

### ★★★ 이 모델에서 곱이 서는 자리 — `A_eff·ε_p/R_s` 가 아니라

박막이라 `ε_p`·`R_s`·`a_s` 가 **없다**(확산 길이 = 측정된 막 두께). 그래도 같은 두 자리에 조합이 선다(`[재현]`/`[추론]`, 상세 digest §5-2):
- **동역학 면적**: 식 (3)–(6) 의 전류는 기하 `A`(고정)로 나눈 밀도 ⇒ **실제 계면 면적 비는 `k¹_s` 에 흡수** — `A_eff·j₀` 의 박막판. `[도표]` Fig. 12a≡b 로 `k₁`·`k₂` 는 몸통에서 합만 보인다.
- **용량 스케일 ↔ 수송**: `x` 좌표에서 양극 부분계가 (`D_e⁻ ≫ D_M⊕` 일 때) `D_M⊕·a_max/I` 한 조합만 본다 — `[도표]` Fig. 3(확산 ×K) ≡ Fig. 15(`a_max` ×K, 전류 고정). 9호의 ① 채널(용량이 `ε_p` 를 단독으로 고정)이
  **정규화 용량 축에서는 사라진다** — 절대 용량 축과 `I⁺₀ ∝ a_max` 만 남는다.

### ⚠ 이것이 곱을 푼 것은 아니다

26호는 열화 · 접촉을 다루지 않는다. 기여는 **처방 표의 새 줄 하나**와 **"모델 편에서도 같은 두 자리에 조합이 선다"** 는 두 번째 모델 표본(9호 P2D 다음)이다.

## ★★★ 27호 — **처방 적용 대상 아님(모델 편, 데이터 0)** · 그러나 곱의 모델 쪽 세 번째 표본: **`A_el-c` 한 손잡이가 면적 · 용량 · 연결 분율을 함께 진다** (2026-09-23, `assb` 27호)

`raw/papers/sinzig2024_p2d-validity-ssb-global-sensitivity.md` (Sinzig, Schmidt, Wall 2024, *JES* 171, 120519). 3차원 입자 분해 모델 ↔ 균질화 P2D, NMC622/LPS/Li. **실험 · 빌린 데이터 모두 0** ⇒ 1–4단계를 걸 입력이 없다.

**이 편이 주는 것** (`[인쇄]` + `[재현]`):
- P2D 반응원 `A_el-c N̄_q`(식 10–11) + BV `i₀` 상수 ⇒ **`A·i₀` 는 정확한 곱**(9호 `A_eff·j₀` 의 같은 자리).
- 그런데 `A` 가 **세 겹 짐**을 진다: 면적 `6ε_c/d̄` = 0.329 → **용량을 맞추려** 0.344(`[인쇄]` "such that the capacity … is exactly the same") → **연결 분율 `u` = 0.93 을 넣으려** 0.320(`[재현]` 0.320/0.344 = 0.930).
  `[인쇄]` "The utilization could be included within the P2D model by artificially reducing the available capacity of the cathode by a modification of the specific interface area".
- ⇒ **P2D 에서 접촉(연결) 손실이 들어갈 곳은 용량(= `LAM_PE` 의 자리)과 면적을 함께 깎는 손잡이 하나뿐**이다 — 이 페이지의 곱이 모델 설계 수준에서 **처방으로 인쇄**된 첫 편.
- `[재현]` 로그정규 구의 실제 비표면적 `6ε_c/d₃₂` = 0.216 ⇒ P2D 의 `A` 는 그 ≈1.5 배(개수 평균 `d̄` 를 썼기 때문). 면적 과대가 곱 안에 숨어 있다.

### ⚠ 이것이 곱을 푼 것은 아니다

데이터가 없고 `i₀` 를 흔들지 않았다. 기여는 **"축약 모델에는 `θ` 의 독립된 자리가 없다"** 는 구조 사실과, 그것을 `[재현]` 한 크기(비연결 7 % → `SOC_end` 바닥 0.07 ↔ 큰 `κ` 오프셋 0.068)다.
**ASSB 판 합성 truth 를 P2D 로 만들면 접촉 손실과 `LAM_PE` 가 truth 단계에서 같은 파라미터가 된다** — 시험이 동어반복이 된다(`[추론]`, 27호 digest §7).

## ★★★ 처방의 열한 번째 적용 (2026-09-23, `assb` 28호) — **액체셀 식별성 원전: 1–4단계가 파이프라인 입구에서 막히고, 대신 곱의 구조적 원형이 식으로 있다**

`raw/papers/bizeray2019_spm-identifiability-parameter-estimation.md` (Bizeray, Kim, Duncan, Howey 2019, *IEEE TCST* 27(5) 1862 — **액체셀 SPM**, ASSB 아님). 묶음 표는 [[spm-grouped-parameter-identifiability]].

### 입력 점검 — 데이터는 있다, 채널은 버렸다

실험 EIS(Kokam NMC 740 mAh, 9 DoD, 5 kHz–200 µHz) · 기준극 전극 OCV · 시간 영역 한 구간이 있다. 그러나:
- **1단계** ❌ — `[인쇄]` 고주파 반원(`R_ct ∥ C_dl`)은 "ignored", 이중층은 "beyond the scope". **`C` 가 설계로 없다.** `R0(DoD)` 9 점(`[도표]` ≈62 → ≈123 mΩ, 셀 이력 미기재)은 있으나 `R_ct` · 옴 · **접촉** · 피막의 합이다.
- **2단계** ❌ 셀 하나 · 면적 변화 없음 · **3단계** ❌ 20 °C 한 온도(`Ea` 없음) · **4단계** ❌ 시간 영역 성분 분해 없음.

### ★★★ 곱의 원형 — `a = 3ε/R` 과 `k` 는 한 묶음 안에서만 만난다

`[인쇄]` 식 (4) `j = I/(aδFA)`, `a = 3ε/R` · 식 (18) `τ_k = R/(2k√c_e)` · 식 (26) `θ₃ = τ_k⁺/(3Q_th⁺)`. `[해석]` 표면 일부 접촉 손실을 `a_eff = A_eff·a` 로 넣으면 `θ₃ ∝ 1/(k·A_eff·ε δ c_max A)` —
**`k·A_eff` 가 이 페이지의 곱(`A_eff·ε_p/R_s` 의 동역학 쪽)과 같은 모양**이다. 그리고 `θ₃` 는 선형화에서 `θ₆`(음극)와 `R_ct` 하나로 합쳐지고(`[인쇄]` "infinite number of pairs"), `R_ct` 는 다시 `R0` 로 합쳐진다.
**입자 통째 비연결은 `ε` 에만 곱해져 `Q_th` 로 가고, 그것은 LAM 과 같은 묶음이다**(`[해석]`).

### ⇒ 이 적용이 처방에 더하는 것

`[해석]` **식별성 원전의 파이프라인을 그대로 ASSB 에 옮기면 1단계가 설계로 막힌다** — 이 처방이 가장 많이 쓴 채널(`R_CT · C_dl`, 16·18·19·21·23·25호)을 원전은 입구에서 버린다.
ASSB 에 식별성 도구를 들여올 때 **반원을 버리지 않는 판**(이중층을 모델에 넣은 SPM/P2D 임피던스)이 필요하다. 원전 참고문헌의 [33] Alavi 2016(Randles 회로 식별성)이 그 방향의 후보다.

## ★★★★ 처방의 열두 번째 적용 (2026-09-23, `assb` 29호) — **율 스윕 줄의 첫 실적용 · GITT 가 곱 자체 · 2단계 부분 통과**

`raw/papers/yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode.md` (Yanev et al. 2024, *JES* 171, 050530 — NCM811 gran/sc × LPSCl/BM × AM 51–90 wt%, 14 복합체, 신품, 2전극 Li-In).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 대칭 셀 EIS 를 TLM 으로 적합했으나 **인쇄는 `σ_eff` 뿐**(계면 요소 · `C` 는 SI Fig. S1, 미열람) | ❌ |
| **2단계** (18호·25호) | + 면적을 아는 대조군 | SE 입도 쌍(BET 2.25 ↔ 8.36 m² g⁻¹, ×3.7) · CAM 형상 쌍(0.570 ↔ 0.696) · 같은 분말 LIB | ✅ **부분** — `[재현]` BM/비BM `φ` 비 **1.02–2.29** < BET 비 3.7: 방향 통과 · 크기는 상한 안. 25호 "SE 입도 쌍 + BET" 줄의 **두 번째 표본** |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 30 °C 한 점 · `C` 없음 | ❌ |
| **4단계** (20호) | 시간 영역에도 같은 검사 | CA `α`(h) ↔ GITT `L²/D`(`L = V/A_BET`) | ✅ **자릿수 양립**(`[재현]` gran51 0.06 ↔ 0.05 h · 나머지 ×1.6–16) — 단 둘이 **같은 곱**을 보므로 검사가 아니라 일관성 |

### ★★★★ 이 편의 GITT 가 곱 자체다

`[인쇄]` 식 (3) `D = (4/π)(m·V_M/(M·A))²·(ΔE_S/(t·dE/d√t))²` — `A` 가 **제곱**. 진짜 활성 면적이 `φ·A_BET` 이면 `D_app = D·φ²`. `[인쇄]` "The knowledge or assumption of A is necessary when quantifying diffusive phenomena."
⇒ 이 페이지의 곱 `A_eff·ε_p/R_s` 와 **같은 부류의 곱**(면적 × 수송)이 **확산 쪽**에 선다. 저자는 `D_LIB` 수입(위 새 줄)으로 풀고, 남는 차이를 전부 면적(`φ`)으로 배정한다 — 이 편의 결론 "확산성 한계는 작은 접촉 면적에서 온다" 는 **그 배정의 다른 이름**이다(`φ ≡ √(D_app/D_LIB)`).

### ★★★★ 처방 첫 줄의 실적용 — 그리고 그 줄이 언제 실패하는지

이 페이지 처방 표 첫 줄("율 스윕, `i → 0` 포함 — `η(i)` 를 지워 `θ_AM·Q_material` 만 남긴다")을 **계보에서 처음 실제로 한 편**이다: CA 한 번을 `Q(R) = Q_M/(1+2(Rα)ⁿ)` 로 적합해 `Q_M`(= `θ·Q`) 을 외삽한다.
`[재현]` 고율 극한 `(Q_M/2)(Rα)⁻ⁿ` ⇒ 저율 평탄이 창 밖이면 `Q_M·α⁻ⁿ` 한 조합 — `[인쇄]` sc90 dependency ≈1 과 정합. `[도표]` 그런데 **어느 셀도 0.02 C 에서 평탄하지 않고**, `Q_M` 은 평탄이 보이면 과소(gran51 ≈185 ↔ 194) · 안 보이면 과대(sc84 ≈236 ↔ 177)다.
⇒ 첫 줄에 조건을 붙였다(위 표 "↳ 율 스윕 줄의 실패 조건").

### 원인 배정도 곱 위에 있다
균열이 **두 칸에 동시에** 배정된다 — `[인쇄]` "detach from the electronic percolation network and remain unutilized" (→ `Q_M`, 용량) · "particle delamination and contact loss" (→ `φ`, 동역학). 몫을 가르는 관측은 없다.

### ↳ 29호 SI 보강 (2026-09-28)

`raw/papers/yanev2024_resistive-diffusive-limitations-thiophosphate-composite-cathode-si.md`.
- **1단계 ❌ 확정** — Fig. S1 은 gran 네 셀의 Nyquist 와 RelaxIS TLM 회로뿐이고 계면 요소는 **CPE 하나**(`[인쇄]` "the charge transfer resistance is assumed to be very high") · 값 0. 이 측정에서 `R_ct` 는 원리상 안 나온다.
- **`ε` 와 공극** — `[인쇄]` 두께는 계산값("assuming 15% porosity"); `[재현]` 식 (4) 의 `ε` = Tab. S1 SE 부피비 × 0.85(12/13 셀 ±2.2 %) ⇒ `τ ∝ (1−p)²` — 공극 가정 ±10 %p 가 `τ` 를 ×0.78–1.25 움직인다([[assb-tortuosity-factor-effective-conductivity-split]]).
- **GITT 곱의 면적 인자에 크기** — `[도표]` Fig. S3 입도(D50 sc 3.3 · gran 10.4 µm) → `[재현]` 구 가정 외부 면적 ≈0.42 · 0.13 m² g⁻¹ ↔ BET 0.696 · 0.570(×1.65 · ×4.3) ⇒ `A` 선택 하나로 `D` ×2.7 · ×18. "외부 액체 기준 수입" 줄이 쪼갠 곱이 입력 면적 선택만으로 이만큼 흔들린다.
- **율 스윕 줄의 실패 조건이 검사가 됐다** — 위 표 행 참조(dependency 순위 ↔ 평탄 도달률 · 상한 밖 두 값). 그리고 sc90 은 첫 충전 ≈103 ↔ `Q_M` 60 — 외삽 `θ·Q` 칸이 **재리튬화 쪽 `η`** 를 품는 반대 방향 표본이다([[assb-apparent-capacity-decomposition]] 29호 절).

## ★★★ 처방의 열세 번째 적용 (2026-09-23, `assb` 30호) — **SE 없는 슬러리 양극: 1–3단계가 막히고, 대조군이 곱을 가르지 않고 한 인자를 바꾼다**

`raw/papers/park2024_asymmetric-kinetics-low-mass-loading-nmc111-latp-li-metal.md` (Park 2024, *Materials* 17, 5014 — Li \| 소결 LATP 펠릿 \| NMC111 슬러리 전극, 2전극, 셀 1 개씩).
⚠ **이 셀에는 복합양극이 없다** — 양극 안 SE 0, 이온 경로는 펠릿 한 면. 곱 `A_eff·ε_p/R_s` 의 `A_eff` 는 **평면 계면 한 장의 점접촉 면적**이 된다.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 양극 셀 EIS **0**. Li/LATP/Li 대칭셀 Nyquist 한 장(적합 · 회로 · 주파수 표지 0) | ❌ |
| **2단계** (18호·25호) | + 면적을 아는 대조군 | 액체 대조 — **면적이 정의상 다른 대조**, 면적 측정 0 | ❌ — 대조가 곱을 가르지 않고 **곱의 한 인자를 바꾼다** |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 온도 0 · `C` 0 | ❌ |
| **4단계** (20호) | 시간 영역에도 같은 검사 | Dunn `k₁/k₂`(면적 소거 조합)가 Table 1 에 있다 | ⚠ **부분** — 저자 `D` 배정은 면적당 표면 용량 ≈4.3 배를 요구(`[재현]`). 판정이 아니라 긴장 |

### ★★★ 같은 곱, 반대 배정 — 29호와 30호

29호 GITT 식 (3) `D_app ∝ 1/A²` 과 30호 Randles–Ševčík `D_app ∝ 1/(A·C)²` 는 **같은 구조**다. 둘 다 액체 반쪽전지를 기준으로 들여온다. 그리고 **정반대로 배정한다**: 29호는 "`D_true` 는 액체와 같다" 를 가정하고 차이를 면적(피복률 `φ`)에 넣고, 30호는 면적이 같다고 암묵 가정하고 차이(10.9 배)를 `D` 에 넣는다. 두 편 모두 고른 쪽을 측정하지 않았다 ⇒ 위 표의 "외부 액체 기준 수입" 줄에 경고 행을 붙였다.

### ★★★ 율 스윕 줄의 두 번째 실패 조건

29호가 준 조건은 "종료 율에서 곡선이 평탄할 것" 이었다. 30호는 그 조건을 **통과**한다(0.1–1 C 가 63 → 58, `[재현]` `Q_M`–`α` 상관 0.24–0.34 — 29호의 dependency ≈1 과 대조). 그런데 그 `Q_M` ≈63 은 0.1 C 첫 블록이 85 → 63 으로 떨어진 **뒤**의 값이고, 0.5 · 1 C 블록 안에서도 사이클당 ≈−0.09 mAh g⁻¹ 표류가 이어진다. ⇒ **율 스윕이 길면 "`i → 0` 극한" 이 시간에 따라 움직이는 양의 한 시점 값이 된다.** 처방 표에 두 번째 조건 행을 붙였다.
`n` ≈2.5 는 29호의 해석 범위 [0.5, 1] 밖이다 — `[해석]` 정전류 + 전압 창에서 옴 강하(`[재현]` 직렬 ≈0.6 kΩ, 1 C 를 150 mA g⁻¹ 로 가정하면 10 C 에서 ≈0.9 V)가 창을 넘는 **절벽형 손실**의 모양이다. CA 용 식의 `n` 을 여기로 옮기지 않는다.

### 원인 배정도 곱 위에 있다
"율 한계" 는 `[인쇄]` 낮은 `D` 에, "비대칭" 은 LATP/NMC111 공간전하층에 배정된다. 둘 다 **상대극 Li\|LATP 계면 + SE 직렬 저항**(`[재현]` 대칭셀 호 기반 ≈0.5–0.86 kΩ ↔ CV 봉우리 이동 ≈0.54–0.65 kΩ)과 양립하고, 이를 가를 관측은 없다.

## ★★★ 처방의 열네 번째 적용 (2026-09-23, `assb` 31호) — **액체셀 방법 원전: 곱을 가르지 않고, 가를 재료 반쪽을 같은 차단에서 이미 뽑는다**

`raw/papers/chien2023_ici-rapid-solid-state-diffusion-coefficient.md` (Chien et al. 2023, *Nat. Commun.* 14, 2289 — NMC811 | Li 링 기준극 | Li, 1 M LiPF₆ 3전극 파우치 ×2, ⚠ **액체셀**).
⚠ **이 셀에는 접촉 손실의 자리가 없다**(액체가 적신다). 곱은 `A_eff·ε_p/R_s` 가 아니라 **확산 쪽 곱 `D·(A/V)²`**(29호 GITT 와 같은 자리)로 선다.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 등가회로(R0 · R1‖CPE1 · R2‖CPE2 · W0) 적합 — **값 미인쇄**. ICI 는 `R` · `k` | ❌ (`C`) · ★ 대체 후보 `R/k` (위 표 새 줄) |
| **2단계** (18·25호) | + 면적을 아는 대조군 | BET 한 값(공급사), 면적을 바꾼 쌍 0 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 온도 미통제 한 점 · `C` 없음 | ❌ |
| **4단계** (20호) | 시간 영역에도 같은 검사 | ICI(시간) ↔ EIS(주파수): `k = σ√(8/π)` · `R_ICI ≈ R0+R1+R2` 가 3.8 V 위에서 일치 | ✅ **양립** — `σ ∝ 1/(A√D)` 도 같은 곱이라 **일관성**이지 검사가 아니다(29호와 같은 성질) |

### ★★★ 같은 곱, 세 번째 배정 — 그리고 첫 고지

`[인쇄]` 식 (19) `D = (4/π)(V/A)²((ΔE_OC/Δt_I)/(Ik))²` · `A` = BET 1.5 m² g⁻¹ · `[인쇄]` "The BET-surface area may differ from the electrochemically active surface area. However, … both of which are equally affected by this factor."
29호(차이 → 면적) · 30호(차이 → `D`) 에 이어 31호는 **상수 입력 → 전부 `D`**. 셋 중 유일하게 저자가 **자기 주장의 어느 부분이 배정에 기대는지를 적었다** — "ICI ≈ GITT" 는 `A` 가 약분되는 비라 배정과 무관하다. ⚠ 그러나 같은 논문의 **사이클 `D` 감소(Fig. 7) · operando "한 자릿수 급락"(Fig. 8) · 결론**은 절대값이고 신품 BET 를 55 사이클 뒤에도 쓴다 — 거기서는 29·30호와 같은 무고지 배정이다.

### ★★★ `[해석]` 확산 곱은 LAM 형 손실에 눈멀었다

식 19 의 관측 비는 `(V/A)/√D` 이다. 입자 통째 비연결(활성 분율 `u`)은 `V`·`A` 를 같이 줄여 **약분**되고, 표면 피복 `φ` 는 `A` 만 줄여 `D_app = φ²D`. ⇒ **이 페이지의 곱이 확산 쪽에 설 때, 그 곱은 `ε_p`(LAM 형)를 보지 않고 `A_eff`(피복형)만 본다** — 용량 축과 `D_app` 축이 두 접촉 손실을 **나눠 받는다**(29호 `Q_M` ↔ `φ`). 곱 안에서 `A_eff` ↔ `D` 는 여전히 한 조합이다.

### 원인 배정도 곱 위에 있다

사이클 `D` 감소 · `R` 증가를 저자는 c 격자 비가역성 · 두 상(fatigued) 분리에 배정한다. `[재현]` operando 극값에서 한 면적 인자는 충전 끝(`R` ×3.3 ↔ `D` ×≈0.17, 예측 ×0.09)에서만 자릿수 양립하고 방전 4.1 h(`R` ×1.7 ↔ `D` ×0.075)에서는 어긋난다. 그리고 그 구간은 `[인쇄]` 상속 가정 "single-phase solid solution" 이 자기 XRD(두 상)로 깨진 곳이다. 가를 `k` 는 인쇄되지 않았다.

## ★★ 처방의 열다섯 번째 적용 (2026-09-23, `assb` 32호) — **적용 불가, 대상 없음 · 대신 BMS 센서 목록이 처방 단계의 입력 채널과 겹친다**

`raw/papers/bicer2025_ssb-chemistry-bms-thermal-assembly-critical-review.md` (Biçer et al. 2025, *Batteries* 11, 212 — ⚠ **Review 49 쪽, 1차 측정 0, 식 0 개**).
곱이 설 모델도, 가를 데이터도 없다. 기록하는 이유는 둘이다: 계보에서 **"대상 없음" 도 한 번의 적용으로 센다**는 원칙, 그리고 이 편이 **SSB BMS 에 요구하는 센서 목록**이 처방의 입력 채널과 겹친다는 관찰.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 를 `[인쇄]` "tracking dynamic internal resistance changes" 로만 권고 — **EIS 대목에 `C` 는 없다**(낱말은 OCV 문장의 "polarization capacitance" 한 곳) | ❌ |
| **2단계** (18·25호) | + 면적을 아는 대조군 | 0 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | `Arrhenius` 0 · 열화 `Ea` 0 — 온도는 안전 감시(DSC/ARC) 와 BMS 입력뿐 | ❌ |
| **4단계** (20호) | 시간 영역에도 같은 검사 | 0 | ❌ |

### ★★ `[해석]` BMS 센서 ↔ 처방 단계 — 채널은 있고 물음이 없다

| 이 편이 SSB BMS 에 요구하는 것 (`[인쇄]`) | 처방의 자리 | 빠진 것 |
|---|---|---|
| "impedance-based diagnostics (e.g., EIS)" | 1단계 | `R` 만 추적 — **`C` 를 같이 보고**해야 면적 서명이 선다 |
| "high-resolution current and thermal monitoring at the cell and sub-cell levels" · Table 6 "enhanced temperature and pressure monitoring" | 3단계-a | 운전 온도 분포 위의 `R(T)` 를 모으면 `Ea` — **안전 감시가 아니라 진단으로** 써야 |
| "pressure sensors and feedback control ... maintain optimal stack pressure" | [[assb-pressure-reapplication-separation-test]] 의 `P` 축 | 압력을 **일정하게 유지**하면 그 축은 닫힌다 — 되돌림 시험은 **압력을 바꿔야** 한다 |
| "high-resolution current ... monitoring at the cell and sub-cell levels" | (처방 표 밖) | 면적 분포의 대리량 후보 — 확인 안 됨 |

처방 네 단계 중 두 단계(1 · 3-a)와 압력 축의 **센서는 BMS 요구 목록에 이미 있다.** 빠진 것은 "그 채널로 무엇을 가를지" 의 물음이고, 셋째 줄(압력)은 **유지 제어가 진단 채널을 닫는 방향**으로 설계돼 있다. 번역은 우리가 한 것이다 — 이 편은 곱도, 모드도, 면적도 말하지 않는다.

## ★★ 처방의 열여섯 번째 적용 (2026-09-23, `assb` 33호) — **적용 불가, 대상 없음 · 대신 압력 축에 상대극 교란의 크기가 붙는다**

`raw/papers/zhang2025_low-pressure-assb-challenges-strategies-review.md` (Zhang et al. 2025, *Adv. Mater.* 37, 2413499 — ⚠ **Review 22 쪽, 1차 측정 0**, 식 1 개 = Li/Cu 계면 응력).
곱이 설 모델도, 가를 데이터도 없다. 32호처럼 **"대상 없음" 도 한 번으로 센다.** 기록하는 이유는 이 편이 **압력 축**(처방이 아니라 [[assb-pressure-reapplication-separation-test]] 의 조작 변수)에 붙는 교란의 크기를 재수록 원자료로 준다는 것이다.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | `EIS` 0 회 · 무음극 `R_tot`(Fig. 5A 재수록)는 저항만 | ❌ |
| **2단계** (18·25호) | + 면적을 아는 대조군 | Sakka 2022 [120] 를 인용하되 "3D 접촉 · 압력 방향" 명제로, 면적값 0 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | `Arrhenius` 0 — 온도는 "80 °C 면 2 MPa" 한 문장(출처 번호 둘로 갈림) | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 0 | ❌ |

### ★★ `[해석]` 압력 축의 교란 — 상대극 ΔP 가 조작 변수와 같은 크기

| 재수록 원자료 (33호 그림, `[도표]`) | 사이클당 ΔP | 기저 |
|---|---|---|
| [58] LCO · NCM 양극 (Fig. 7A — 혼합 양극은 ≈0) | ≈0.05–0.07 MPa | 미기재 |
| [59] 흑연 ± LGPS (Fig. 3D) | ≈0.7–0.8 MPa | 미기재 |
| [88] μ-Si ‖ LTO (Fig. 4D) | ≈0.5–1.0 MPa | ≈45 MPa |
| [90] Sb ‖ Li (Fig. 4G) | ≈1.2–2.3 MPa | ≈20 MPa |

곱 `A_eff·ε_p/R_s` 의 `A_eff` 를 **압력으로 흔들어** 가르려면(되돌림 시험), 양극 `A_eff(P)` 에 들어가는 압력은 **지그 압력 + 상대극 ΔP(SOC)** 다. 산업 운전 압력(이 편 `[인쇄]` ≤2 MPa)에서 상대극 ΔP 는 **조작 변수와 같은 자릿수**이고, 양극 자신의 ΔP 는 위 표로 ≈7–46 배 작다. ⇒ 되돌림 시험의 설계 입력에 **"상대극 ΔP(SOC) 를 먼저 재거나 정압 지그로 누른다"** 가 붙는다. ⚠ 진동은 고압 기저 · 정변위 지그에서 잰 것이다(저압 기저에서 크기 미상). 이 편은 곱도 분리도 말하지 않는다 — 번역은 우리 것.

## ★★★ 처방의 열일곱 번째 적용 (2026-09-23, `assb` 34호) — **적용 불가(데이터 0) · 대신 처방이 온보드로 번역된다: 한 펄스의 이완이 1·4단계와 `R/k` 의 공통 입력이다**

`raw/papers/liang2026_pulse-excitation-active-bms-comment.md` (Liang et al. 2026, *npj Clean Energy* 2, 16 — ⚠ **Comment 5 쪽, 1차 측정 0, 데이터 0, ASSB 0** — 도구 칸).
32 · 33호의 "대상 없음" 과 성질이 다르다: 이 편은 처방이 서는 **입력 채널(능동 펄스)** 을 BMS 에 넣자고 제안한다. 그러나 처방 단계를 명제로 쓰지는 않는다.

### 입력 점검

| 단계 | 요구 | 이 편 (`[인쇄]`) | 판정 |
|---|---|---|---|
| **1단계** (16호; τ 형 21호) | `R` 과 `C`(또는 τ) | 대역 이름 "interfacial polarization (10⁰ − 10³ Hz)" · Fig. 1c 모식도의 휘어진 상승 — `capacitan*` · `time constant` · `relaxation` **0** | ❌ 명제 없음 · `[해석]` 입력은 선다 |
| **2단계** (18·25호) | + 면적을 아는 대조군 | 0 | ❌ |
| **3단계-a** (19호 `Ea`) | 여러 온도의 `R` | **반대** — 온도 의존을 "transient, condition-dependent signals (e.g., temperature-sensitive voltage or resistance)" 로 불변 학습이 **지울 대상**에 둔다 | ❌ (채널 폐기 방향) |
| **3단계-b · 4단계** (19 · 20호) | `C = τ/R` 상한 | 0 | ❌ 명제 없음 · `[해석]` 펄스는 4단계의 본래 영역 |
| **31호 `R/k`** | 같은 차단의 `R` · √t `k` | "onset of transient diffusion (< 10⁻¹ Hz)" — 대역을 **자기 창("ms–s") 밖**에 적는다(D2) | ❌ 명제 없음 |

### ★★★ `[해석]` 한 펄스의 대수

```
V(t) − V₀ ≈ I·[R₀ + R_p(1 − e^{−t/τ})] + I·k·√t
R_p ∝ 1/(A·j₀) · C = c_dl·A · k ∝ 1/(A·√D)
⇒ τ ∝ c_dl/j₀ (A 약분) · C = τ/R_p ∝ A · R_p/k ∝ √D/j₀ (A 약분)
```

면적 손실은 `R_p` · `k` 를 같은 배수로 올리고 τ · `R_p/k` 를 두며 `C` 를 줄인다 · `j₀` 손실은 `R_p` 와 τ 를 올리고 `C` 를 둔다 · `D` 손실은 `k` 만. **세 서명이 한 펄스에 동시에 있다.**

### ★★★ OED 는 이 곱을 입력으로 풀지 못한다

이 편은 `[인쇄]` "FIM or D-optimality … ensures maximum parameter identifiability" 를 처방한다. `[해석]` 출력이 `A·j₀` 로만 의존하는 모델(이중층 · √t 항 없는 BV)에서는 **모든 입력에서 FIM 이 특이**해 D-optimality 가 0 이다. 곱을 가르는 것은 입력의 풍부함이 아니라 **(ⅰ) 곱과 다르게 반응하는 항이 모델에 있고 (ⅱ) 그 항의 대역이 샘플링된다**는 두 조건이다. 그 둘이 서면 OED 는 **실제적** 비식별(조건수)을 줄이는 도구로 쓸모가 있다 — 구조적 비식별은 위 약분표가 먼저 가른다.

### ⚠ 이 편의 두 권고가 입력을 지운다

① **재구성 경로**(펄스 → 신경망 → 등가 EIS, refs 21·22) — 처방은 적합된 `R_p` · τ 를 요구한다. ref 21 제목 "10 Hz sampling" 이면 나이퀴스트 5 Hz 위 계면 대역은 **사전이 채운다**. ② **불변 학습** — 온도(→ 3단계-a `Ea`) · 열화(→ α·β 화학량론 한계)를 지우는 사상이다.

## ★★ 처방의 열여덟 번째 적용 (2026-09-23, `assb` 35호) — **적용 불가(물리 모델 0) · 대신 데이터 기반 BMS 가 처방 채널을 잃는 두 번째 경로: 선택**

`raw/papers/roman2021_ml-pipeline-soh-estimation-uncertainty.md` (Roman et al. 2021, *Nat. Mach. Intell.* 3, 447 — ⚠ **ML 방법 논문, 1차 실험 0, 액체 상용 셀 179 개(공개 데이터), ASSB 0** — 도구 칸).
목표는 용량(Ah) 스칼라 하나이고, `A_eff·ε_p/R_s` 가 들어갈 식이 없다. 입력 채널만 점검한다.

### 입력 점검

| 단계 | 요구 | 이 편 (`[인쇄]`) | 판정 |
|---|---|---|---|
| **1단계** (16호; τ 형 21호) | `R` 과 `C`(또는 τ) | `Lagged Pseudo Resistance [Ω]` = 방전 개시 `ΔV/I`(합) — `C` · τ 0. **그리고 세 그룹 모두 특징 선택에서 탈락** | ❌ |
| **2단계** (18 · 25호) | 면적을 아는 대조군 | 0 | ❌ |
| **3단계-a** (19호 `Ea`) | 여러 온도의 `R` | 온도 입력 0(`[인쇄]` 향후 과제) | ❌ |
| **3단계-b · 4단계** | `C = τ/R` | 0 | ❌ |
| **31호 `R/k`** | 같은 차단의 `R` · √t `k` | CV 전류 꼬리의 **모양 통계**(왜도 · 첨도 · 엔트로피 · Fréchet)는 있으나 √t 해석 0 | ❌ |

### ★★ `[해석]` 선택이 지우는 이유

RF-RFE-CV 의 점수는 **용량 예측 MSE** 다. 곱의 두 인자(면적 ↔ 활물질)가 **같은 용량 감소**를 낼 때 그 둘을 가르는 정보는 용량을 예측하는 데 쓸모가 없다 —
정의상 목표와 직교하는 방향이다. 그러니 용량 목표의 특징 선택은 **분리 채널을 가장 먼저 버리도록** 설계돼 있다. 34호가 "재구성 · 불변 학습이 입력을
**지운다**(사상)" 였다면, 35호는 "선택이 입력을 **버린다**" 다. 두 경로 모두 BMS 의 **정확도를 올리는 방향**으로 작동한다는 점이 같다.

### 그리고 불확실성도 곱을 못 본다

이 편은 계보에서 불확실성을 가장 제대로 다룬다(보정 전용 셀 · isotonic 재보정 · 90 % 적중률). 그러나 곱 축퇴 방향에서 **용량 예측은 변하지 않으므로**
예측 구간은 그 방향의 폭을 볼 수 없다. **"보정된 SOH 구간이 좁다" 는 곱이 갈렸다는 근거가 되지 않는다** — 근최적 집합의 폭은 따로 잰다
([[near-optimal-set-width-measurement]]).

## ★★ 처방의 열아홉 번째 적용 (2026-09-23, `assb` 36호) — **적용 불가 · 대상 없음(종설) · 대신 확률 도구가 곱 방향의 폭을 지우는 두 경로**

`raw/papers/thelen2024_probabilistic-ml-battery-health-review.md` (Thelen et al. 2024, *npj Mater. Sustain.* 2, 14 — ⚠ **Review 33 쪽, 1차 측정 0, 액체셀 중심, ASSB 0** — 도구 칸).
확률적 ML(GPR · RVM · BNN · 앙상블 · 배깅) 종설이고 `A_eff·ε_p/R_s` 가 들어갈 식이 없다. 입력 채널은 전부 ❌(EIS 특징은 입력으로만 · `C` · τ 0 · 면적 대조군 0 · 온도는 조건 인식 입력 · `R/k` 0).

### ★★ `[해석]` 곱 방향의 폭은 이 편의 분류에 없다

이 편은 불확실성을 aleatory(비가역) ↔ epistemic(`[인쇄]` "reducible" — 데이터를 더 모으면 준다)으로 가르고, CI 는 `[인쇄]` "collapses to the true value" 로 정의한다.
곱 축퇴에서는 FIM 이 **모든 데이터량에서** 특이하므로 곱 방향의 폭은 데이터를 늘려도 줄지 않는다 — 사후가 점이 아니라 **능선**으로 수렴한다. 이 폭을 이 편의 분류로 읽으면
"데이터 부족(epistemic)" 으로 오독되고, 처방은 "더 모아라" 가 된다. 처방 표의 답은 **다른 종류의 관측**(1–4단계)이다.

### ★★ 확률적 추정이 곱을 가리는 두 경로

| 경로 | 이 편의 `[인쇄]` | 곱에 미치는 것 (`[해석]`) |
|---|---|---|
| **평균장 VI** | "a mean-field approach cannot capture parameter correlations and tends to under-predict the uncertainty" (BNN 맥락) | 곱 축퇴는 사후의 **음의 상관(능선)**으로 나타난다. 평균장은 그 상관을 지우고 좁은 주변분포 둘을 낸다 — 곱이 갈린 것처럼 보인다 |
| **상관된 학습 사전** | Ruan 2022 재인용: "the degradation modes are inherently correlated, and these correlations can be exploited to improve diagnostic accuracy" | 데이터가 못 가르는 방향을 사전의 상관이 정한다 — 같은 분포의 시험 셀에서는 정확도가 오르고, 다른 노화 경로에서는 그 몫이 사전이었음이 드러난다 |

→ 처방 표에 더하는 경고 한 줄: **"확률적 추정 결과를 처방의 입력으로 받을 때는 공분산(또는 능선)을 먼저 요구한다 — 주변분포만 좁으면 곱이 갈렸다는 근거가 아니다."** 34호(사상이 지운다) · 35호(선택이 버린다)에 이어 **세 번째 경로(추론 근사 · 사전이 가린다)** 다.

## ★★★★ 처방의 스무 번째 적용 (2026-09-23, `assb` 37호) — **처방의 원천 모델에 처방을 건다: 곱은 `A_eff·k_p·ε_p/R_s` 이고, 모델 구조가 1단계를 막는다**

`raw/papers/li2024_assb-composite-cathode-model-contact-area-edl.md` (Li, Fan, Zhang et al. 2024, *eTransportation* 20, 100315 — 9호가 해법을 위임한 [27]). NCM811/LPSCl/Li₄.₄Si, 신품만, 7 율 + 동적 사이클, PSO.

### 입력 점검

- **1단계 `R_CT·C_dl`** — ⚠ **모델 구조가 막는다.** `[인쇄]` `c^p_dl` = 5.1×10⁻⁶ **F**(각주 없음, 면적 무관 상수). `R_ct` 미인쇄 — `[재현]` 인쇄 파라미터로 중간 SOC **285 Ω**, `τ` = **1.5 ms**(x 0.99 에서 7 ms). 이 모델에서 `A_eff` 를 바꾸면 `R_ct ∝ 1/A_eff`, `C` 불변 ⇒ `τ` 가 **움직인다** — 처방 전제(면적 변화 ⇒ `R·C` 불변)의 반대가 모델에 박혀 있다. 실측 EIS 0(차단 셀만).
- **2단계 면적 대조군** — 모델 안에서만: `[도표]` Fig. 11b/e(`A_eff` 1.0 ↔ 0.3) = "면적만 바꾼 쌍" 의 모델판 ⇒ **용량 끝점 불변 · 전압 평행 이동**(`[재현]` +61 / −37 mV, 0.4 C). 실측 대조군 0.
- **3단계 `Ea`** ❌ 301.15 K 한 점.
- **4단계 `C` 상한** — `[재현]` `c^p_dl` ÷ 모델 접촉 면적(1.81 cm²) = **2.8 µF cm⁻²** ✓ 통과. ⚠ 그러나 `[도표]` Fig. 9c/f 의 `η^p_ct` 이완은 ≈**10² s** — 이 `C` 로 나올 수 없는 시상수(4–5 자릿수). **4단계를 거꾸로 건 첫 표본**: 파라미터는 상한 안인데 그 파라미터가 만들었다는 그림이 상한 밖이다(원인 미상 — `Ts` 1 s 이산화 · 다른 파라미터 · 다른 정의).
- **율 스윕 줄** — 7 율(0.4–2 C)이 있다. 그러나 `D_p,ref(C-rate)` 가 율마다 다시 정해진다 ⇒ **세 번째 실패 조건**(위 표).
- **외부 기준 줄** — GITT 식 (51) `D_p ∝ (V/S)²` 의 `S` = `[인쇄]` "total contact area between the electrolyte and the electrode"(값 미인쇄) — 31호 "상수 입력" 부류. ★ 모델은 `A_eff` 를 확산에서 빼는데 모델에 넣을 `D_p` 는 접촉 면적의 **제곱**을 품은 측정에서 온다 — 곱의 면적 인자가 **측정(확산)과 모델(BV)에서 다른 자리**에 있다.

### ★★★★ 원형 모델의 곱 — `A_eff` 는 `LAM` 이 아니라 `k` 의 쌍둥이

`[인쇄]` 식 (8) `j^p_ct = (I − I^p_dl)/(A^p_eff·a_{s,p}·A·L_p)` · (9) `a_{s,p} = 3ε_p/R_s` · (15) 표면 플럭스에 `A_eff` 없음 · (5) `j^p_0 = k_p F √c_SE √(c_max − c_sur) √c_sur`.
`[해석]` ⇒ `η^p_ct` 가 보는 것은 **`A^p_eff · k_p · ε_p / R_s`**. 9호 절(위 §정의)의 곱에 `k_p` 가 붙은 형이고, **`A_eff ↔ k_p` 는 정확한 스케일 대칭**이다(용량 · 확산 · 전해질 · 이중층 어디에도 `A_eff` 가 없다).
`ε_p` 는 용량(식 18 의 적분 극 `1/(ε_pAL_pF)`)과 확산에서 따로 붙잡힌다 — 그래서 **표면 피복형 접촉 손실은 이 모델에서 `LAM_PE` 와 구별되는 손잡이이지만, 계면 화학(`k_p`)과는 구별되지 않는다.** 18호가 `[인쇄]` "the chemical composition at the interface **or** the contact area" 로 남긴 선택지가 **식의 항등**이다.
그리고 **입자 통째 비연결에는 `ε_p` 말고 자리가 없다** — 27호(`A_el-c` 세 겹 짐) · 28호(`ε` 는 `Q_th` 에만)의 결론을 원형 모델이 그대로 갖는다.
`[재현]` 부수: 인쇄된 `k_p` 2.263×10⁻¹² 는 `[도표]` Fig. 5d 측정 11 점(≈0.7–7.2×10⁻¹¹) **밖**이다 — 항등 쌍의 한쪽(`A_eff`)을 출처 없이 고정하고 다른 쪽(`k_p`)을 PSO 로 풀면, `k_p` 가 측정과 어긋나는 만큼을 `A_eff` 의 선택이 정한다.

### ⇒ 이 적용이 처방에 더하는 것

1. **`A_eff ↔ k` 항등** (위 표 새 줄) — 처방 1단계가 가르려는 쌍이 원형 모델에서 정확한 항등이고, 그 모델은 `C` 를 면적과 떼어 놓아 1단계의 신호를 truth 에서 지운다.
2. **율 스윕 줄의 세 번째 실패 조건** (위 표 새 줄) — 율별 재적합 파라미터.
3. `[추론]` **ASSB 합성 truth 의 요구** — 이 모델로 truth 를 만들면 접촉 손실은 `A_eff(N)`(OCV 에 안 보이고 `k_p(N)` 와 같다) 또는 `ε_p(N)`(정의상 `LAM_PE`) 둘 중 하나다. 어느 쪽이든 카드 물음을 **시험하지 못하고 미리 답한다** — 27호 경고의 원형이 이 편이다. 요구 목록은 [[assb-contact-loss-vs-lampe]] §새 제약(37호).

### ⚠ 이것이 곱을 푼 것은 아니다

신품 데이터뿐이고 `A_eff` 도 `k_p` 도 흔들어 적합하지 않았다. 기여는 **곱의 원형 식**(`A_eff·k_p·ε_p/R_s`)과 **그 곱의 한쪽이 출처 없이 운반되었다는 사실**(9호와 네 자리 일치)이다.

## ★★★ 처방의 스물한 번째 적용 (2026-09-23, `assb` 38호) — **사이클마다 두 채널로 잰 첫 편: 곱을 `θ·ε_p` ↔ `η_diff` 로 가르고, 카드의 곱은 한 채널 안에 남긴다**

`raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd.md` (Conforto, Ruess, … Janek 2021, *JES* 168, 070546 — 9호 ref [30], 큐의 마지막 편). NCM811 PC/SC | Li₆PS₅Cl | In/InLi, ≈70 MPa, 40 사이클 × 4 조건, 조건당 셀 1 개.

### 입력 점검

- **1단계 `R_CT·C_dl`** — ⚠ 재료는 있고 값이 없다: 회로(Fig. 7a)에 `R_int ∥ C_int` 가 있고 매 사이클 적합됐으나 **인쇄 0**.
- **2단계 면적 대조군** — SC ↔ PC 가 입도(면적)를 바꾸지만 BET 는 PC 만(0.2 m² g⁻¹), SC 는 재소성(750 °C O₂) 시편 ❌.
- **3단계 `Ea`** — 25 · 60 °C 가 **신품 `D̃`** 에만(10⁻¹¹ ↔ 6 × 10⁻¹¹ cm² s⁻¹) ❌.
- **4단계 `C` 상한** — `C_diff/m` 520 mAh V⁻¹ g⁻¹(`[재현]` 자기 정의로는 725, ×0.72), `C_dl` 0 ❌.
- **율 스윕 줄** — 0.1 C ↔ 0.3 C 가 컷오프(4.25 ↔ 4.5 V)와 교락 ❌. 대신 **이완 OCP 두 점** 이 율 무관 게이지(위 표 새 줄).
- **SOC 추종 상 분율(22호 줄)** — `[인쇄]` 대안으로 **언급만**(ref 47 operando XRD, "requires expensive … equipment") ❌.
- **외부 액체 기준 줄** — 곱의 인자가 아니라 **게이지의 눈금**(OCP–x 기준 곡선)을 액체셀에서 수입 — 29호(`D_LIB`) · 30호(액체 대비 `D`) 와 다른 자리의 수입.

### ★★★ 두 채널이 가르는 것과 못 가르는 것

`[인쇄]` 식 (7) `m_act = Q_meas/q_act` + "disconnected … cannot contribute to the OCP any longer and can be considered inactive" · EIS-PSD `L_diff`(식 5, GA) · Fig. 9 "loss of active mass" + "increased length of the pathway" (이 문구는 요약본에 없어 2026-12-24 대조에서 다시 확인하지 못했다).
`[해석]` ⇒ 채널 ① 은 `θ·ε_p`(카드의 곱 **그 자체**), 채널 ② 는 `L²/D̃`(유한공간) 또는 `L/(C_diff√D̃)`(반무한). 이 편은 곱을 **`θ·ε_p` ↔ `η_diff`** 로 가르고 — 그것이 채움표 Q2 반 칸이다 — **`θ` ↔ `ε_p` 는 채널 ① 안에 그대로 둔다.**
그리고 두 채널은 독립이 아니다: EIS 적합이 `C_diff ∝ m_act` 를 **고정 입력**으로 받고, 반무한 영역에서 `L ∝ C_diff` 이므로 질량 손실을 과대로 읽으면 `L` 이 작게 맞는다(§위 표 경고 줄).

### ⇒ 이 적용이 처방에 더하는 것

1. **이완 OCP 두 점 줄**(위 표) — 율 스윕 없이 `η` 를 떼는 두 번째 싼 채널(첫째는 29호 율 외삽 `Q_M`). 둘 다 `θ`+LAM 한 칸을 준다.
2. **반무한 꼬리 곱 경고**(위 표) — 저주파 EIS 로 면적 · 경로를 읽는 모든 편에 거는 전제 검사: 용량성 극한 도달 여부.
3. `[해석]` **평탄 상대극 설계의 의미** — 이 설계는 우리 degeneracy(음극 곡선 · 오프셋)를 지워 `α_PE` 를 두 점으로 식별하게 하지만, **카드의 곱은 `α_PE` 안**이라 그대로 남는다. "우리 축퇴가 없는 셀에서도 카드의 축퇴는 있다" 의 첫 실측 표본이다.

### ⚠ 이것이 곱을 푼 것은 아니다

조건당 셀 1 개 · SI 미열람 · 닫힘이 두 패널에서 어긋난다 — N = 40 잔차가 그 조건 전체 감쇠의 ≈18 % · ≈34 %(`[도표]` Fig. 9a 늘 위로 ≈+2…+29, N = 40 에서 +14 · 9d N = 1 에서 −28, N = 40 에서 −14, 그 사이는 ≈−15…+12 — mAh g⁻¹). 기여는 **두 채널의 설계**와 **그 설계의 조건(이완 시간 · 용량성 극한)** 이다.

### ↳ 38호 SI 보강 (2026-09-28)

`raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd-si.md`.
- **결합은 한 방향** — S3: 질량 채널은 이완 전위 둘 + 액체 기준 곡선 + 용량만 쓴다(EIS 입력 0). EIS 채널만 질량을 받는다(위 "두 채널은 독립이 아니다" 의 모양).
- **`θ·ε_p` ↔ `η` 가름은 질량 채널 안에서 이미 일어난다** — `[재현]` PC high-V N 1 → 40: 용량 ×0.474 = 창(Δx) ×0.684 × 질량 ×0.693(로그 몫 ≈반반; 기준 곡선 안쪽 N 7 → 40 이면 48 : 52). EIS 는 창 몫에 확산 경로라는 이름을 붙인다.
- **EIS 채널의 폭** — S8(SC low-V, 25 적합): N40/N1 `L_diff,50` 비 0.98–3.0(중앙 1.36) · S7 사이클 산포 6–12 % · S5 검증은 중앙값만(r90 ×1.5–2.3, 60 °C). S9 구성(`√(t_c·D̃)` 안쪽 부피)에 S8 폭을 대면 N = 40 접근 분율 0.72–0.99 ⇒ 닫힘 점이 −15…+16 %.
- **4단계 입력의 정정** — S3(b) 기준 곡선의 3.77 V 기울기 ≈0.53 V 가 `C_diff/m` 520 을 재현한다(`[재현]` 485–523). 위 입력 점검의 "725, ×0.72" 는 본문이 인용한 0.38 V(ref 19)에서 나온 값이다.
- 1단계(`R_int` · `C_int` 사이클 값) — S6 에도 값 0 ❌ 그대로.

## ★★★★ 처방의 스물두 번째 적용 (2026-09-23, `assb` 39호) — **곱의 한 인자를 영상으로 직접 쟀다: 면적은 ×1.10, `R_ct` 는 ×14 — 곱의 나머지가 ×13 을 가져간다**

`raw/papers/sakka2022_pressure-3d-structure-composite-cathode-xct.md` (Sakka, Yamashige, … Orikasa 2022, *J. Mater. Chem. A* 10, 16602 — 원장 최상위, 25호 ref 12 · 33호 ref [120]). NCM111(LiNbO₃) | LGPS | In–Li, 신품, **제조 가압 0 → 단조 가압 0 · 6 · 12 · 50 · 100 MPa**, SPring-8 CT(화소 0.5 µm) + 동시 EIS, 2전극.

### 입력 점검

- **1단계 `R_CT·C_dl`** — 회로(SI Fig. S16)에 C 둘, **값 인쇄 0**, Nyquist 주파수 표지 0 ❌.
- **2단계 면적 대조군** — ★ **측정된 면적을 가진 첫 대조군.** `[인쇄]` "contact area fraction … with respect to the surface area of the NCM particles" = **표면 피복 `φ`**(37호 기준 `A_eff` 쪽 손잡이). `[도표]` `φ` 0.749 / 0.779 / 0.843 / 0.827 ↔ `R_ct` 8.7 / 4.1 / 1.6 / 0.62 ×10⁵ Ω (6 / 12 / 50 / 100 MPa).
- **3단계 `Ea`** ❌ 298 K. **4단계 `C` 상한** ❌. **율 스윕 줄** ❌ 0.01 C 한 율.

### ★★★★ 면적 가설의 실측 기각 — CT 척도에서

`[재현]` `R_ct·φ` = 6.5 → 3.2 → 1.4 → 0.51 ×10⁵ Ω ⇒ 면적당 전도도 **×13**. `ln 1.10 / ln 14` ≈ 0.04 — **CT 로 잰 접촉 면적은 `R_ct` 로그 변화의 ≈4 % 만 설명한다.**
원문은 `[인쇄]` "This corresponds to the increase of the contact area fraction" · "The enhanced contact area fraction … led to an order of magnitude reduction in charge transfer resistance" 로 **상관을 귀속으로 읽는다**.
`[해석]` ⇒ 37호 항등(`A_eff ↔ k_p`)에 **세 번째 인자가 붙는다**: `A_eff = φ_CT × (0.5 µm 아래 실접촉 몫)`. `R_ct` 가 보는 것은 `φ_CT × (실접촉 몫) × k_p` (+ 2전극이라 상대극 In–Li 계면). 이 편은 뒤의 셋을 가르지 않는다.

### ⇒ 이 적용이 처방에 더하는 것

1. **"영상 면적 → `R·φ` 검사" 줄**(위 표 새 줄) — 면적을 **재고도** 곱이 안 풀릴 수 있고, 그 크기가 `R·φ` 의 변화로 바로 보인다.
2. **2단계의 전제 조건** — 면적 대조군의 "면적" 은 측정 방법의 **길이 척도**를 달고 있어야 한다. 18 · 25호의 BET · 입자 기하 면적, 39호의 CT 피복은 서로 다른 척도의 면적이다.
3. `[해석]` **압력 연산자는 곱의 여러 인자를 같이 움직인다** — 공극률(→ 겉보기 전도도 +24 %) · `φ_CT`(+10 %) · 나머지(×13) · 상대극. 압력 되돌림 분리 시험([[assb-pressure-reapplication-separation-test]])의 비직교성(11호)에 실측 하나.

### ⚠ 이것이 곱을 푼 것은 아니다

점당 n = 1 · 오차 0 · 분할 문턱 미인쇄 · **분할이 질량을 보존하지 않는다**(`[재현]` NCM/LGPS 부피비 0.47 → 0.97, 고정 혼합물) · 고압 두 `R_ct` 가 Nyquist 호 지름과 ×2–3 어긋남 · 2전극. 기여는 **"면적을 영상으로 재도 안 풀린다" 는 형태와 그 크기(×13)** 다.

## ★★★ 처방의 스물세 번째 적용 (2026-09-23, `assb` 40호) — **R-LTO 원전: 3-a 와 4단계가 서고, 3-b 가 R2 귀속과 긴장하며, 1단계는 꼭짓점 낱말뿐이다**

`raw/papers/ikezawa2020_lto-reference-electrode-assb-three-electrode-eis.md` (Ikezawa … Arai 2020, *Electrochem. Commun.* 116, 106743). LiNbO₃-LCO | LGPS | R-LTO 메시 | LGPS | Li-In, 신품, 210 MPa, 3전극 EIS(7 MHz–10 mHz) + 5 율 충방전.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | CPE 값 0 · `[인쇄]` 꼭짓점 "around 10 kHz"(R3) · "around 1 MHz"(R2) · 그림 주파수 표지 | ⚠ τ 형만 — `[재현]` `C₃` ≈0.35–0.52 µF(기하 0.45–0.66 µF cm⁻²) · `C₂` ≈22–23 nF(기하 ≈0.03 µF cm⁻²). R3 는 SOC 5 점이 있으나 `C` 가 없어 궤적 불가 |
| **2단계** 면적 대조군 | 없음 | ❌ |
| **3단계-a** `Ea` | R2 · R3, 298 · 288 · 273 K, SOC 100 % | ✅ **재료만** — `[재현]` 화소 판독 재적합 55.4 · 37.2 kJ mol⁻¹(인쇄 55 ± 1 · 37 ± 2 ✓). 노화 전후 없음 |
| **3단계-b** `C` 물리 상한 | `C₂` | ⚠ `[추론]` R2 = "LiNbO₃ 층 · LiNbO₃\|LGPS 계면" 이면 CAM 표면 전체의 nm 급 층이라 µF cm⁻² 급이어야 하는데 **기하 면적당으로도 두 자릿수 작다**(`ε_r` · `d` 가정). 꼭짓점 ≈1 MHz 는 저자가 기준극 artifact 를 의심한 대역("deviation observed above 1 MHz")의 문턱 |
| **4단계** 시간 영역 | Li-In: DC(Fig. 1d) ↔ EIS(Fig. 2a) | ✅ `[재현]` C/2 탈리튬 21–23 mV ↔ `Z′(1 Hz)` ≈82.6 Ω × 0.288 mA = 24 mV |

### ★★ 같은 상태의 R3 가 세 값이다

`[도표]` 명목상 같은 상태(LCO 만충, 298 K)의 R3 = **30.6**(Fig. 2d) · **37.7**(Fig. 3b) · **45.5 Ω**(Fig. 3d), Nyquist 호 끝 ≈50 · ≈65 · ≈70 Ω — 회로 차가 아니라 **스펙트럼이 다르다**. 원문 설명 0. ⇒ 1단계를 SOC 축으로 걸 때 **축의 효과(R3 25 → 100 %: −7 %)가 미설명 상태 간 산포(×1.49)보다 작으면 그 궤적은 읽을 수 없다** — 처방 입력의 전제 조건 하나("같은 셀 · 순서 기록 · 반복 상태의 재측정")가 여기서 나온다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "3전극 옴 몫은 기준극 위치가 정한다"**(위 표). 3전극은 곱을 가르기 전에 **분리막을 두 전극에 나눠 싣는다** — 그 비율이 기준극 위치(여기 SE 질량 1 : 3.2)다.
2. **2전극 양극 호의 상대극 오염 크기**: 1 kHz 이상 호 합 ×1.86(신품 LCO\|Li-In). 2전극 셀에 1단계를 걸면 `R` 의 ≈절반이 다른 계면의 것이다 — 17호의 "overlapping anode impedance" 에 첫 직접 수.
3. **3-a 재료 + 4단계 통과가 같은 지면에 있는 두 번째 표본**(19호 뒤) — 노화 셀 한 쌍만 있으면 "`Ea` 불변 + `R` 증가" 검사가 된다. 이 그룹의 후속(18호)은 `Ea` 를 노화 전후로 쟀다 (Table 1 — 네 항 × LPSI · LPSCl 의 사이클 전후).

### ⚠ 이것이 곱을 푼 것은 아니다

신품 · 열화 0 · 면적 대조 0 · CPE 미인쇄 · n 미기재 · R3 세 값. 기여는 **3전극 분해 자체가 곱 앞에 두 가지(기준극 위치 몫 · 상대극 오염)를 끼워 넣는다는 크기 둘**이다.

## ★★★ 처방의 스물네 번째 적용 (2026-09-23, `assb` 41호) — **적용 불가(EIS 0) · 대신 3전극 옴 배정의 극단 표본: 배면형 기준극은 분리막 옴 전부를 상대극 채널에 싣는다**

`raw/papers/nam2018_three-electrode-assb-failure-modes-li-in-depletion.md` (Nam … Jung 2018, *J. Mater. Chem. A* 6, 14867). Sn | Li₆PS₅Cl | Li₀.₅In 반쪽전지 · NCM622 | Li₆PS₅Cl(50–60 / 730 µm) | Gr · Si–C 완전지, RE 는 **WE 뒷면**에 추가 SE 층, 3전극 DC 곡선만(EIS 0), 74 MPa 운전.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | **EIS 0**(`impedance` 는 서론 인용뿐) | ❌ |
| **2단계** 면적 대조군 | 없음(양극 건전성은 SEM 정성 부정 한 줄) | ❌ |
| **3단계-a** `Ea` | 30 °C 한 점 | ❌ |
| **3단계-b** `C` 물리 상한 | 없음 | ❌ |
| **4단계** 시간 영역 | 3전극 DC — 전류 반전 계단(Fig. 5b · S10b) · 컷오프 항등식(Fig. 2d · 3c) | ⚠ 옴 몫의 **상한**만, 보상 0 |

### ★★★ 파생 채널에 옴이 몰린다

`[인쇄]` "applying the current between the WE and CE while the open-circuit voltage of the WE/RE was measured" — RE 가 WE 뒷면이라 **WE/RE 에는 분리막 옴이 안 들어가고**, CE 전위(= WE/RE − WE/CE 파생)에 **분리막 전부 + WE 층 이온 경로**가 들어간다. 20호 `[인쇄]` "(ohmic resistances) were not incorporated into the voltage measurements"(이 배치를 두고)는 **WE 채널에서만 참**이다.
`[도표]`/`[재현]` 전류 반전 계단 절반(옴 + 빠른 분극의 상한): **1 C · 50–60 µm SE ≈0.10 V**(Gr 최저 ≈−0.02 V) · **2 C · 730 µm SE ≈0.20 V**(Gr 최저 ≈−0.15 V) ⇒ 원전의 "Gr 이 0 V 아래로 간다" 는 **파생 채널의 부호 판정이 계단 안에 있다** — 도금 자체는 ⁷Li NMR · Ni-NW 감지극이 따로 세운다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "배면형 기준극은 분리막 옴 전부를 상대극 채널에 싣는다 — 파생 채널의 부호 판정은 전류 반전 계단 절반과 먼저 비교한다."** 40호 "3전극 옴 몫은 기준극 위치가 정한다"(1 : 3.2)의 **극단(0 : 1)** 이다. 우리 α · β 이식판이 3전극 자료를 받을 때 **어느 채널이 측정이고 어느 채널이 파생인지**를 입력 명세에 넣는다.
2. **컷오프 항등식**: 컷오프가 WE/CE 에 걸리면 상대극 "종단 전위" = WE 종단 + 오프셋이다 — 상대극의 `R` 이나 과전압으로 쓰지 않는다.
3. **2전극 두 서명이 다른 이름의 것**: 적재 의존 용량 부족(`LAM` 서명 → 상대극 표면 접근성) · 쿨롱 효율 저하(`LLI` 서명 → 연성 단락 누설). 곱을 가르기 **전에** 두 오염을 배제하는 3전극 한 번이 필요하다.

### ⚠ 이것이 곱을 푼 것은 아니다

양극 용량 손실 분석 0 · EIS 0 · 면적 0 · n 0. 기여는 **3전극 분해가 곱 앞에 끼워 넣는 배정 오염의 크기 둘**(≈0.10 · ≈0.20 V 계단 절반)과 항등식 하나다.

## ★★ 처방의 스물다섯 번째 적용 (2026-09-23, `assb` 42호) — **상대극 쪽 표본: 액체 EIS 의 R·C 가 저자의 면적 설명을 20 % 만 받치고, 고체 대칭셀의 4단계가 SE 옴 하한에서 먼저 떨어진다**

`raw/papers/santhosha2019_indium-lithium-electrode-phase-formation-redox-potential.md` (Santhosha … Adelhelm 2019, *Batteries & Supercaps* 2, 524). In 원판 | LiTFSI DOL/DME | Li 액체 3전극(적정 + EIS 0 · 45 · 52 at%) · In–Li | β-Li₃PS₄ | In–Li 대칭 2전극(DC 만) · 양극 없음(CuS 2전극 곡선 둘).

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | **액체** In 전극 R_CT · CPE_CT 세 조성(SI 표 1–3, CPE 지수 미인쇄 · 단위 µF) | ⚠ **부분** — 저자가 `[인쇄]` "the low remaining amount of In might be responsible for higher charge transfer resistance"(면적 설명). 0 → 45 at%: R_CT ×4.61 · CPE_CT ×0.73 ⇒ `[재현]` R·C ×3.38, **면적 몫 ≈20 %** · 45 → 52 at%: R ×0.153 · C ×3.87 ⇒ 면적 방향 몫 ≈72 % |
| **2단계** 면적 대조군 | XRD 잔류 In(정성, "minor amount") | ❌ |
| **3단계-a** `Ea` | 실온 한 점(Arrhenius 는 SE 벌크뿐) | ❌ |
| **3단계-b** `C` 물리 상한 | CPE_CT ≈14–54 µF cm⁻²(이중층 대역) · CPE_SL ≈6.4 µF cm⁻²(`[재현]` ε_r 5–10 이면 ≈0.7–1.4 nm) | ✅ 자릿수만 — ⚠ CPE_SL 이 두 표에서 7.2 ± 0.6 µF 로 동일 |
| **4단계** 시간 영역 | 액체: 펄스 분극 ↔ EIS 합 · 고체: 대칭셀 DC ↔ SE 벌크 옴 | 액체 ✅(45 at% `[재현]` 361.7 Ω × ≈0.28 mA ≈101 mV ↔ 인쇄 "about 0.10 V") · **고체 ❌** — 셀 12 Ω cm² ↔ SE ≈400–570 Ω cm²(`[재현]`, SI 자기 격자 · 전도도) |

### ★★★ 4단계의 하한 — SE 벌크 옴

2전극 셀의 전압을 전극 · 계면 몫으로 가르기 전에 **SE 벌크 옴(두께 ÷ 전도도)이 하한**이다. 42호 대칭셀은 그 하한의 **1/25–1/47** 이다 — 곱(`A_eff·k`)의 어느 인자를 말하기 전에 **전류가 이온 경로로 흘렀는지**가 서지 않는다(`[추론]` 전자 경로 · 전도도 오기 · SE 양 오기). 이 편의 "In–Li 조성이 계면 저항을 ×15 바꾼다" 는 그 위에 있다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "4단계를 SE 벌크 옴 하한과 먼저 대조한다 — 2전극 · 대칭셀 저항이 그보다 작으면 곱을 가르기 전에 전자 경로를 의심한다."** 41호 "배면형 기준극 → 분리막 옴 전부 상대극 채널" 과 짝: 옴을 **어느 채널에 싣는가**(40 · 41호) 앞에 **옴이 있는가**(42호).
2. **면적 설명 → R·C 검사의 둘째 표본**(39호 `R_ct·φ` ×13 다음): 저자가 "남은 In 양"(면적)으로 설명한 R 증가를 C 가 ≈20 % 만 받친다 — **상대극 쪽**, 액체, CPE 지수 미상.
3. **상대극 조성이 계면 저항 인자를 움직인다** — 44 ↔ ≈75 at% 에서 대칭셀 저항 ×15 이상(Li-rich 셀은 ±0.2 V 한계에 눌려 하한). 2전극 완전지 적합에서 이 몫은 양극 `R` 로 들어간다(40호 "2전극 양극 호의 ≈절반이 상대극" 과 같은 방향).

### ⚠ 이것이 곱을 푼 것은 아니다

양극 없음 · 액체 EIS · 셀 1 개 · CPE 지수 미상 · 고체 EIS 0. 기여는 **검사 순서 하나(SE 옴 하한)** 와 **상대극 쪽 R·C 표본 하나**다.

## ★★★★ 처방의 스물여섯 번째 적용 (2026-09-23, `assb` 43호) — **음극 첫 적용: 1단계가 완비돼 면적 서명을 주고, 3-a 가 같은 호에서 반대로 말하며, 반쪽전지가 곱을 `LAM_NE` ↔ 고립 두 항으로 순수하게 남긴다**

`raw/papers/fukunishi2023_graphite-three-electrode-impedance-cyclability.md` (Fukunishi … Arai 2023, *ACS Appl. Energy Mater.* 6, 10908 — **18호와 다른 논문**). 흑연 : LPSI 20 : 80 wt% | LPSI | R-LTO 메시 | LPSI | Li-In, 110 MPa, 3전극 EIS(7 MHz–5 mHz) · RT 1 C × 500 → 같은 셀 333 K 1 C × 50, 전후 0.05 C 곡선 + 만리튬 EIS + 5 온도 Arrhenius.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | Table 3 — `R_X` · `R_CT` 의 `R` · CPE-T · CPE-P, **노화 전후 모두 ±** | ✅ **계보 첫 완비**(18호는 후 상태 P 없음 · `C` ± 없음). `[재현]` `C_eff = (R·Q)^{1/P}/R`: `R_CT` 46 → 20 mF(×0.43 ± 0.2) ↔ 1/`R` ×0.47, τ 1.06 → 0.97 s ⇒ **면적 서명**. `R_X` 0.17 → 0.028 µF, τ ×1.45 — 전 상태 P ±0.04 가 τ 에 ×2.1 ⇒ **미정** |
| **2단계** 면적 대조군 | 입도 D50 5.0 / 11.2 / 30.0 µm | ⚠ 2전극 · 다른 공급처 분말 · **첫 리튬화 비가역 용량만**(`[인쇄]` (B) 96 / 52 / 21 mAh g⁻¹, `[재현]` (B)·D 480–630) — 면적 비례는 보이나 `R·C` 대조군은 아니다 |
| **3단계-a** `Ea` | 세 성분 × 5 온도 × 전후 | ✅ 입력(40호 절이 바란 "노화 셀 한 쌍"). ❌ **결과가 1단계와 충돌**: `R_CT` 22(1) → 27.5(3) kJ mol⁻¹ — 면적만이면 불변. `[재현]` 전지수 불변이면 293 K ×9.6 인데 관측 ×2.15 ⇒ 3-a 로는 면적이 ×≈4.5 **늘어야** 한다 |
| **3단계-b** `C` 물리 상한 | `C_eff` ↔ `[추론]` 기하 표면 1.46 cm²(흑연 0.6 mg · 2.2 g cm⁻³ 가정) × 10–50 µF cm⁻² | ❌ `R_CT` 호 20–46 mF = **×270–3,200** — "전하이동" 이 **네 번째로** 상한을 넘는다(19호 `P2` → 20호 → 21호 → 43호). 흑연 단계 2상 평탄의 화학용량(21호 In 과 같은 부류) 후보 · `R_X` 0.17 µF 는 막 자릿수(ε_r 10 이면 ≈75 nm) |
| **4단계** 시간 영역 | 0.05 C dQ/dV 봉우리 간격 증가 ↔ EIS `ΔR` 79 Ω | ✅ 복합체 질량 읽기(흑연 0.6 mg, 11.2 µA): 예측 1.8 ↔ `[도표]` ≈+1.5 mV. 흑연 3.0 mg 읽기면 8.8 mV ❌ — **지면의 질량 모호성("graphite composite (3.0 mg)")을 4단계가 푼다** |

### ★★★★ 반쪽전지는 음극 곱을 순수하게 남긴다

상대극 Li-In 이 Li 저장소(`[재현]` ≈18 배)라 **WE 용량 손실에 `LLI` 가 없다** — 0.05 C 에서 추가 옴 강하 ≈1 mV 라 동역학도 작다 ⇒ 용량 채널 = `(1−LAM_NE)(1−u)` 한 곱. 원전은 이 곱에 `[인쇄]` "loss of the active material"(dQ/dV **높이** 감소)이라는 이름 하나를 붙인다. 그런데 `[도표]` 봉우리 높이 비가 0.53–0.70(주 봉우리) · 1.03(0.21 V) 로 **용량 비 0.76 의 균일 비례가 아니다** — 높이는 넓어짐에도 준다.

`[재현]` 1단계 면적 비(×0.43–0.47)를 용량 비(×0.75–0.78)와 대면 **면적 손실 > 용량 손실** ⇒ `(1−u)·φ ≈ 0.45` · `(1−u)(1−LAM) ≈ 0.76`: 면적 손실의 대부분은 **연결된 입자의 피복 감소**(`φ` — 39호가 CT 로 잰 그 양, 37호의 `A_eff ↔ k` 쌍)이고, **`u` 와 `LAM_NE` 는 한 곱에 남는다.** 카드 물음의 양극 구조(`LAM_PE` ↔ 접촉)가 **음극에서 `LAM_NE` ↔ 고립**으로 그대로 선다 — 액체셀 `LAM_NE` 결론과 섞지 않는다(음극 축이 흑연 반쪽전지다).

### ★★★ 두 면적-불변 채널이 같은 호에서 충돌한다

19호 검사 B 는 **서로 다른 세 계면**에서 `C` 채널과 `Ea` 채널이 70 배 충돌했다. 43호는 **동일 계면 · 동일 셀 · 노화 전후**에서 1단계(면적 ×0.43)와 3-a(면적 ×≈4.5 필요)가 반대로 간다. 그리고 노화 뒤 **세 성분의 `Ea` 가 27.6(3) · 27(3) · 27.5(3) 으로 모인다**(원문: 둘은 "nearly unchanged", 하나는 "considerably decreased"). 신품에서도 `R_CT` `Ea` 22(1) 은 `R_SE` 22.9(7) · LPSI 벌크와 구별되지 않고 `CPE_CT-P` 0.45 는 전송선 45° 자리다 — 10호 §"EIS 는 대가를 받는다"(전하이동 ↔ 기공 이온 저항)의 **음극 실측 표본**.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "면적 서명 ↔ 저율 용량 비 대조 — 반쪽전지 음극"**(위 표). 곱을 가르지는 못해도 **면적 손실의 종류(피복 ↔ 고립)의 하한**을 준다.
2. **3-b 를 1단계 앞에**: 이 호처럼 `C` 가 이중층 상한을 수백 배 넘으면 1단계의 "면적 서명" 은 `C ∝ A` 전제 없이 읽힌 것이다 — 3-a 와의 충돌은 그 전제 쪽이 약하다는 신호로 먼저 읽는다.
3. **노화 뒤 `Ea` 수렴 = 호 분리 경고등**: 여러 호의 `Ea` 가 한 값으로 모이면 성분별 배정 전에 **근최적 폭**([[near-optimal-set-width-measurement]])부터 — 원전의 `R_X` = "most serious cause" 가 그 수렴 위에 있다.

### ⚠ 이것이 곱을 푼 것은 아니다

n = 1 · RT 500 → HT 50 누적 이력 · 용량은 그림 판독 · 봉우리 넓이 없음 · `C ∝ A` 전제가 3-b 에서 약함 · 흑연 밀도 · BET 미인쇄. 기여는 **음극 판 곱의 형태**, **두 채널 크기 대조의 첫 표본**, **1단계 ↔ 3-a 의 동일 계면 충돌**이다.

## ★★★ 처방의 스물일곱 번째 적용 (2026-09-23, `assb` 44호) — **GITT 식 한 줄 안의 곱: 대조 셀 가정으로 쪼갰고, 그 가정의 근거가 처리 셀에도 성립한다 — 계보에서 가장 이른(2015) 면적 대조군은 BET 로 반증된다**

`raw/papers/jin2015_lithium-silicide-anode-electrode-design-assb.md` (Jin, Park, Park, Lim 2015, *Electrochim. Acta* 185, 242 — **20호 셀의 원전**). Li₄.₄Si 단층 작업전극 \| 70Li₂S·30P₂S₅ 유리 \| In 박 상대극(반쪽 Case 1 · 2 — 2차 밀링 유무만 다름), 30 MPa 제조, GITT ~600 µA × 10 min / 20 min, 실온. 완전지 Case 3–7(TiS₂ 50 : SE 50 wt%, N/P 8.4).

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | EIS 는 Case 5/6 신품 2전극 두 장, 적합 · `C` 0 | ❌ |
| **2단계** 면적 대조군 | ★ **2차 밀링 쌍 + BET**(2.7 → 23.4 m² g⁻¹, ×8.7), 작업전극 조성 동일(전해질 0) | ✅(부분) — **계보에서 가장 이른 면적 대조군 + 독립 면적 측정**. 면적 가설 예측 ×8.7 ↔ GITT `S` 비 ×2.07 — 로그로 ≈34 %. 25호(SE 입도 쌍, 통과)와 반대 · 18호 검사 A(CAM 입도 쌍, 실패)와 같은 쪽 |
| **3단계-a** `Ea` | 실온 한 점 | ❌ |
| **3단계-b** `C` 상한 | `C` 없음 | ❌ |
| **4단계** 시간 영역 | GITT 자체. `C = τ/R` 불가(성분 분리 0). 42호 줄 "SE 옴 하한 먼저": `[재현]` 분리막 0.36 mm → 130 Ω ↔ Fig. 9B 고주파 절편 `[도표]` ≈100–120 Ω | ⚠ 옴 하한만 ✓ |

### ★★★★ 곱이 식 안에 있다 — `√D · S / θ`

Weppner–Huggins 단시간 해의 `m_B V_M / M_B` 는 **참여 부피를 전 질량으로** 둔 것이다. 참여 분율 `θ` 를 살리면 `ΔE_s/ΔE_t ∝ √D · S / θ` — 카드의 세 손잡이(동역학 `D` · 면적 `S` · 고립/`LAM` 의 `θ`)가 **측정량 하나**에 곱으로 들어간다. 원전은 Case 1 에서 `S` = 기하(`[인쇄]` "there was no addition of electrolyte to the working electrode") · 두 셀 `θ` = 1 · `D` 공통으로 두고 Case 2 차이를 **전부 `S`** 에 준다. ⚠ **Case 2 작업전극에도 전해질이 없다** — 같은 근거를 Case 2 에 쓰면 차이는 `D`(×≈3.4–4.3) 또는 `θ` 로 간다. `[재현]` 참여 용량 비(`[도표]` GITT 길이 ≈×2.75)를 `θ` 로 넣으면 `S` 비 ≈×4.7–5.7 — **이름표가 가정 하나에 ×2.3–2.8 움직인다.** 인쇄값(`D` 1.0 × 10⁻⁸ · `S` 3.19 cm² · "2 배")은 세 계단 중 **셋째** 것이고(계단별 `D` ×2.5 폭), Table 2 `ΔE_t` 는 저자 표지 펄스 그림값의 ×≈2 다(`D` 로 ×≈4).

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "외부 기준 줄의 네 번째 배정 — 같은 계의 '면적 기지' 대조 셀"**(위 표). 29호(액체 `D_LIB` 수입) · 30호(전부 `D`) · 31호(BET 상수 `A`)에 이어 **네 번째 쪼개기 방식**이고 시간상 가장 이르다. 검사는 **가정 근거의 대칭성**: 대조 셀을 고른 이유가 비교 셀에도 참이면 그 쪼개기는 데이터가 아니라 선택이다.
2. **`θ` 는 GITT 식의 `m_B` 에 숨는다** — 반쪽전지 GITT 로 뽑은 `D` · 면적은 **참여 분율 = 1** 을 조건으로 한다. 38호 "이완 OCP 두 점 = 연결 질량" 과 짝: 그쪽이 `θ·ε_p` 를 재면 이쪽의 `√D·S` 를 뗄 수 있다.
3. **적용 조건 `r²/D ≫ τ`** — 입도를 줄이는 처리의 효과를 반무한 식으로 읽으면(`[재현]` r ≈3 µm → 9 s ≪ 600 s) 식 밖이다.

### ⚠ 이것이 곱을 푼 것은 아니다

n = 1 · 신품 · 표–그림 `ΔE_t` ×2 · 상대극(비리튬화 In 박, 질량 미인쇄) 평탄 가정이 `ΔE_s²` 로 들어간다(셋째 계단에서 1 mV → `D` ×0.72–1.33). 기여는 **곱의 세 인자가 GITT 식 한 줄에 있다는 원형 표본**과 **대조 셀 가정의 대칭성 검사**다.

## ★★ 처방의 스물여덟 번째 적용 (2026-09-23, `assb` 45호) — **곱 앞의 분배: 합 일치는 두 반쪽의 나눔을 검증하지 못하고, 3-b 가 반쪽 하나에만 있는 호를 거른다 — 2전극 적합의 비유일성은 같은 셀 3전극 반쪽이 고른다**

`raw/papers/hertle2023_micro-reference-electrode-lithiated-gold-wire-assb.md` (Hertle … Janek 2023, *JES* 170, 040519 — "0 V 리튬화 금선" 원전). NCM851005 \| Li₆PS₅Cl(3E 분리막 200 mg) \| Au 도금 W μ-RE(분리막 가운데) \| In/InLi, 374 MPa 제조 · 63.7 MPa 운전, 신품, EIS 300 kHz–100 mHz.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | 3E 양극 TLM: σ_ion(eff) 0.145 mS cm⁻¹ · R_CT 17.8 Ω cm² 두 값 · CPE 미인쇄(본문이 가리킨 Table S1 은 2E 적합) · 한 상태 | ❌ |
| **2단계** 면적 대조군 | 없음 | ❌ |
| **3단계-a** `Ea` | 25 °C 한 점 | ❌ |
| **3단계-b** `C` 상한 | ★ 양극 반쪽 호 #1(원문 "caused by the SE separator"): `[재현]` Fig. 12 −Im(100 kHz)/R ≈0.33 → ωτ ≈0.38 → τ ≈0.6 µs · R ≈57 Ω(고주파 Re 전부를 #1 로 둔 가정) ⇒ **C ≈10 nF** ↔ 분리막 반쪽(≈0.68 mm) 기하 용량 ≈10–100 pF(ε_r 10–100) | ✅ **배정 실패 ×100–1000** — SE 벌크 호가 아니다(입계 · 기준극 채널 후보). 같은 셀 2E 회로(Fig. 5 = SI Fig. S4)는 분리막을 저항 하나로 둔다 |
| **4단계** 시간 영역 | LTO 1 C 과전압 ≈300 mV ↔ LTO 임피던스 미인쇄 · In/InLi TSRE ±40 mV 는 다른(무가압) 셀 | ❌ |

### ★★★ 합 일치는 분배를 보지 않는다

`[재현]` 셀 A(Fig. 5 · 11 · S7): 반쪽 고주파 45 + 51.5 = 96.5 ↔ 전체 98 · 저주파 100 + 65 = 165 ↔ 165 — 합은 맞는다. 그러나 **같은 셀이면 이것은 키르히호프 항등식**이고, 기준극 위치가 분리막 · 전극 임피던스를 두 반쪽에 **어떻게 나눴든** 성립한다. 분배의 검사는 40호 줄(분리막 질량비: 여기 100 : 100 mg ↔ 45 : 51.5 Ω cm² ✓)이 하고, **반쪽 하나에만 있는 호**는 3-b 가 거른다. 검증 그림(Fig. 10)은 `[재현]` 다른 셀(고주파 ≈49 Ω cm²)이다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "합 일치는 분배를 검증하지 않는다 — 반쪽에만 있는 고주파 호는 3-b 로 먼저 거른다"**(위 표). 40호(분배의 크기) · 41호(분배의 극단) 에 이은 **분배의 검증 불가성**.
2. **3-b 의 두 번째 용도** — 물리 배정(`LAM`/면적)의 거름망만이 아니라 **기준극 채널 artifact 의 거름망**이다.
3. **순서**: 2전극 적합의 전극 간 비유일성(`[인쇄]` 두 적합 "equally well", `R_Anode` ×3.6)을 **같은 셀 3전극 반쪽으로 먼저 고정**하고(S7 → Fit 1, 우리 판독), 그 다음에 전극 안 곱을 가른다. 3전극도 전극 안 **모델 구조**(TLM ↔ 직렬)는 못 고른다 — 원전은 "physically meaningful" 로 골랐다.

### ⚠ 이것이 곱을 푼 것은 아니다

신품 · 한 상태 · `C` 미인쇄 · 열화 0 · n 미기재. 3-b 판정은 R · ε_r · 호 모양 가정 위다. 기여는 **곱 앞 단계(전극 간 분배)의 검증 한계**와 그 거름망이다.

## ★★ 처방의 스물아홉 번째 적용 (2026-09-23, `assb` 46호) — **Li 음극 계면: 저자가 "면적 또는 절연 SEI" 를 인쇄하고 두 갈래를 "활성 접촉 면적 감소" 로 합쳤다 — 4단계만 부분 적용, 판별 설계(역방향 반쪽 짝)는 반쪽이 막혔다**

`raw/papers/schlenker2020_li6ps5cl-li-metal-lifetime-three-electrode.md` (Schlenker … Ehrenberg 2020, *ACS AMI* 12, 20012). Li\|Li₆PS₅Cl\|Li 대칭셀 · Au 도금 W 매립 기준극 · 0.30 mA cm⁻² 박리 중 EIS 10⁶–10⁻¹ Hz · 운전 "about 6 MPa" · 온도 미인쇄. 양극 없음 — **곱의 Li 음극 판**.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | R3(계면) 5 상태 `[도표]` ≈1.5 · 4.1 · 5.9 · 7.8 · 8.8 Ω · C3 는 대표값 하나(10⁻⁷ F cm⁻²) | ❌ |
| **2단계** 면적 대조군 | 면적 비대칭 셀(Fig. 7 — 크기 · 전류 미인쇄, 전압만) · 압력 스윕(Fig. 6 — **다른 SE**, R_Ws · α 만 적합) | ⚠ 손잡이 둘, 판독이 R·C 가 아니다 |
| **3단계-a** `Ea` | 온도 미인쇄 | ❌ |
| **3단계-b** `C` 상한 | C3 10⁻⁷ · C2 "10^10"(부호 오기) — **규격화 면적 미인쇄** | ⚠ 판정 불가 |
| **4단계** 시간 영역 | `[재현]` DC 면적저항 77–117 Ω cm²(Fig. 1a,b, 캡션 J) ↔ 3E 반쪽 합(0.1 Hz 끝, 다른 셀) ≈24 Ω cm²(면적 ≈0.16 cm²) | ✅ 부분 — **≥2/3 가 0.1 Hz 아래**(저자 공공 확산 서사와 방향 일치, 저자는 대조하지 않음) |

### ★★★ 곱이 저자 문장 안에서 한 이름이 된다

`[인쇄]` "either with a decreasing interface area … as R ∼1/A or an ionically insulating SEI formation at the interface, leading to a decreasing active contact area" — 두 갈래의 끝이 같은 말이다. `[해석]` 계면 저항은 `A_geom × f_pass`(기하 접촉 × 화학적 통과 분율)의 역수만 본다 — 37호 `A_eff ↔ k` 항등의 음극 판. 저자의 배정(면적 쪽)은 **XPS 음성**(S 2p ≤6 at%) · **가역성 논증**(반주기마다 되풀이되는 상승) · **도금 쪽 반대 부호** 세 논증이고, 스스로 "open question" 이라 적었다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 후보 "역방향 반쪽 짝"**(위 표). 면적 ↔ 계면층을 **방향**으로 가르는 설계 — 이 편이 반쪽만 실행했다.
2. **4단계의 대역 밖 몫** — DC 와 EIS 대역(여기 0.1 Hz 하한)의 차는 곱의 어느 인자가 아니라 **대역 밖 과정**(여기 공공 확산 후보)의 크기다. 4단계를 쓰기 전에 EIS 하한 주파수와 DC 시간 척도를 맞춘다.

### ⚠ 이것이 곱을 푼 것은 아니다

양극 없음 · 상태별 `C` 없음 · 셀 수 미인쇄 · DC ↔ EIS 는 다른 셀. 기여는 **곱이 저자 문장 안에서 한 이름으로 합쳐지는 표본**과 **역방향 짝**이라는 판별 설계다.

## ★★ 처방의 서른 번째 적용 (2026-09-23, `assb` 47호 — ⚠ **액체셀**, 도구 칸) — **1단계가 Li\|Li 에서 면적 서명을 주고, 3-b 가 "전하이동" 을 다섯 번째로 떨어뜨리며, 연구 간 비교가 남의 논문 면적 추정으로 곱을 고정한다**

`raw/papers/solchenbach2016_gold-wire-micro-reference-electrode-liquid-t-cell.md` (Solchenbach … Gasteiger 2016, *JES* 163, A2265 — GWRE 원전). LP57 액체 · Swagelok T-셀 · Li\|Li(∅11 mm) 와 LFP\|흑연 · PEIS 5 mV 100 kHz–0.1 Hz. 카드의 곱(`A_eff·ε_p/R_s`)은 대상이 없다 — 처방의 **전제 · 이름표 검사**만 선다.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C`(τ 형) | Li\|Li WE ↔ CE: 두 호 모두 꼭짓점 마커 공통(1.3 kHz · 1 Hz) · `[도표]` 고주파 호 폭 ≈81 ↔ ≈131 Ω | ✅ **τ 보존 → `C` 비 ≈1.6 = 면적 서명.** 저자 "거칠어짐"(`[인쇄]` "We believe") 과 양립 — 면적의 원인(박리 핏팅 ↔ 원판 간 차)은 못 가름. `[재현]` 뺀 Li 균일 두께 ≈0.77 nm |
| **2단계** 면적 대조군 | 흑연 BET 5 m² g⁻¹ × 5.9 mg cm⁻²(자기) ↔ Burns 셀 로딩 · BET(**다른 논문에서 추정**, 저자 "only an estimate") | ⚠ 아래 새 줄 — `[재현]` 거칠기 비 4.2(인쇄 "∼5") ↔ `R_CT` 비 6.0 · 3.75 · 3.2(VC 세 점) |
| **3단계-a** `Ea` | 25 · 10 °C 가 다른 셀 · 다른 절 | ❌ |
| **3단계-b** `C` 상한 | Li\|Li `[재현]` "SEI" ≈1.6 / 1.0 µF cm⁻² · "charge transfer" ≈10 / 7 mF cm⁻² | ✅ **"전하이동" 이름표 ×700–1000 실패 — 다섯 번째**(19 · 20 · 21 · 43호), **계보 첫 액체 표본** — ASSB 고유 현상이 아니다 |
| **4단계** 시간 영역 | Fig. 6 `[인쇄]` "overpotentials … do not change" — 수 0 | ❌ |

### ⇒ 이 적용이 처방에 더하는 것

1. **외부 기준 줄의 다섯 번째 배정**(위 표 새 줄): 연구 간 비교에서 면적을 **다른 연구실 논문의 로딩 · BET 추정**으로 고정하고 `R` 차를 면적에 돌린다. 저자는 고지했고 BET 규격화 축을 **병기**했다(곱 `R·A` 를 축으로 올린 사례). `[재현]` 세 점의 비가 ×1.9 퍼져 **단일 면적 인자로 닫히지 않는다** — 저자 단서("A different BET … would also affect the amount of additive per unit surface")와 같은 방향.
2. **3-b 의 대조군**: "전하이동" 이름표 실패가 액체 Li 금속에서도 같은 자릿수(10⁻² F cm⁻² 급)로 나온다 — 21호 ASSB Li\|Li(≳0.64 mF cm⁻²)와 같은 부류. 실패를 ASSB 계면 탓으로 돌리기 전에 이 대조를 댄다.

### ⚠ 이것이 곱을 푼 것은 아니다

액체 · 양극 곱 대상 없음 · 셀 1 개(Li\|Li) · n = 2(VC). 1단계 · 3-b 는 미폐 호 R 하한 · 이상 RC 가정 위다.

## ★★ 처방의 서른한 번째 적용 (2026-09-23, `assb` 48호) — **상태축 `R_CT` 는 있고 `C` 는 없다: 곱은 소거법으로 호를 고르고 원인을 `k` 쪽으로 읽었다 — 대신 "적합 품질이 귀속을 알리지 않는다" 를 같은 셀에서 두 번 인쇄**

`raw/papers/dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer.md` (Dugas … Tarascon 2021, *JES* 168, 090508). WE(LTFS · NMC622 · TiS₂ : SE 70 : 30, 탄소 0) \| SE \| Li₀.₅In : SE 전면 기준층 \| SE \| CE, ∅8 mm, 1 t cm⁻² 운전, 실온, EIS 200 kHz–1 mHz(2 h 마다 · 1 h 휴지 뒤).

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | LTFS · TiS₂ `R_CT`(SOC, N) 연속(Fig. 8b · d) — `Q` · α 미인쇄, 꼭짓점 주파수는 Fig. 6 · 7 네 상태뿐 | ❌ 상태축 `C` 없음 |
| **2단계** 면적 대조군 | 손 분쇄 ↔ 볼밀(같은 NMC · SE) — 볼밀이 계면 반응성도 키운다(`[인쇄]` 초기 경사 27 ↔ 2.3 mA h g⁻¹) | ⚠ 면적 · 화학 교락 |
| **3단계-a** `Ea` | 실온 한 점 | ❌ |
| **3단계-b** `C` 상한 | `[재현]` 이상 RC: LTFS 139 Ω cm² · 35 mHz → **≈33 mF cm⁻²** · 볼밀 NMC 1750 · 12 Hz → **≈7.6 µF cm⁻²** · argyrodite NMC `[도표]` ≈10–15 · 54 mHz → **≈0.2–0.3 F cm⁻²**(기하 면적당) | ✅ **느린 두 "전하이동" 호가 이중층 자릿수를 넘는다**(거칠기 ≳10³ · ≳10⁴ 필요 — 전극 질량 미인쇄라 범위만) · 볼밀 NMC 는 통과 — **여섯 번째 실패 계열**, 확산 · 화학 용량 대역과 겹친 호 |
| **4단계** 시간 영역 | Li 금속 CE: `[도표]` 가지 ↔ 휴지 끝 과전압 0.06–0.15 V at 27 µA cm⁻² → DC ≈2–6 kΩ cm² ↔ EIS 폭 ≈0.5–1.2 kΩ cm² | ✅ 부분(음극 판) — ×≈2–10 이 1 mHz 밖 또는 전류 중 상태(46호와 같은 방향) |

### ★★ 곱이 선 자리 — 소거법 배정

`[인쇄]` "Since the ion conductivity of β-LPS in the cathode composite is not expected to be dependent on the state of charge, variations in resistance of this loop can be attributed to the charge transfer to the active material, RCT." — 호의 정체는 **다른 후보(복합체 이온 전도)를 기대로 소거**해 정했고, `R_CT` 최대값의 사이클 증가(→ 1500 Ω cm², 5 사이클)의 원인은 충방 비대칭 → 음이온 산화환원 경로(`k` 쪽)로 읽었다. `R_CT ∝ 1/(A_eff·k)` 의 `A_eff` 쪽(LTFS 부피 변화에 따른 접촉 변화)은 검사되지 않았다. 같은 지면의 반대 방향 가설 — 손 분쇄 용량의 초기 증가를 `[인쇄]` "could slightly improve the double percolation"(접근 분율 증가) — 도 측정 0.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "호 제거 검정 + 2전극 합 재구성"**(위 표). 곱을 가르기 전 단계 — **그 호의 값이 입력으로 쓸 만한가**(제거 검정)와 **그 호가 어느 전극의 것인가**(합 재구성 적합). 45호 줄(합 일치는 분배를 검증하지 않는다)의 반대편: 같은 합을 **검증이 아니라 비식별성 시연**에 썼다 — 범주가 맞는 사용.
2. **3-b 실패의 여섯 번째 표본이 양극 복합체에서 나온다** — 느린 호(수십 mHz)가 확산 대역과 겹치면 "전하이동" 이름표가 화학 용량을 입는다. 3-b 를 적용할 때 꼭짓점 주파수가 Warburg 대역과 몇 decade 떨어졌는지 같이 적는다.

### ⚠ 이것이 곱을 푼 것은 아니다

`C` 미인쇄 · 전극 질량 미인쇄 · 셀 산포 0 · 최대 5 사이클. 3-b 는 이상 RC · 그림 판독 R(argyrodite) 위이고, 4단계는 휴지 EIS ↔ 전류 중 DC 의 대조다. 기여는 **곱 앞 단계(값의 쓸모 · 전극 귀속)의 두 검정**이다.

## ★★ 처방의 서른두 번째 적용 (2026-09-23, `assb` 49호 — ⚠ **액체셀**, 도구 칸) — **4단계의 원전형: 총량은 시간 ↔ 주파수로 한 곡선에 모이고, 성분 이름은 창 경계의 규약이다 — 적합된 직렬 R 은 대역 위쪽 끝의 \|Z\| 다**

`raw/papers/barai2018_measurement-timescale-internal-resistance-methods.md` (Barai … Jennings 2018, *Sci. Rep.* 8, 21 — 20호 ref [24]). 상용 20 Ah LFP/흑연 파우치 · 50 % SoC · 25 °C · DC 펄스(1–15 C) · 1 kHz · EIS(10 mHz–100 kHz) · 펄스-다중사인 2차 ECM. 카드의 곱(`A_eff·ε_p/R_s`)은 대상이 없다 — 처방 **4단계 자체의 원전 표본**이다.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C`(τ 형) | EIS 적합 0(Nyquist 판독만) · 다중사인 τ₁ · τ₂ 미인쇄 | ❌ |
| **2단계** 면적 대조군 | 셀 한 종 · 면적 축 0 | ❌ |
| **3단계-a** `Ea` | 25 °C 한 점 | ❌ |
| **3단계-b** `C` 상한 | DC `R_CT` 0.41 mΩ · τ ≲ 2 s ⇒ `[재현]` 셀 단위 `C` ≲ 5 × 10³ F — 면적 · 질량 · BET 미인쇄 | ⚠ 판정 불가 |
| **4단계** 시간 ↔ 주파수 | Fig. 7b — 5 C 펄스 6 점 · 1 kHz · 다중사인을 EIS \|Z\|(t = 1/f) 위에 | ✅ **총량 ±11 %** · 성분은 원문이 "not meaningful" · `[재현]` 규약 1/(2πf) 면 −13 … −23 %(분해능 ≈1 decade) · 진폭 의존(10 s 창 ×1.46) |

### ★★ 곱이 선 자리 — 곱은 없고, "창 끝 흡수" 가 있다

`[인쇄]` 다중사인 ECM 직렬 `R₀` 1.62 mΩ 은 "employs a maximum frequency of 1 Hz" 라서 "cannot be labelled as a pure Ohmic resistance" 이고 EIS \|Z\|(1 Hz) 1.62 와 같다. DC 0.1 s `R₀` 1.33 ≈ \|Z\|(10 Hz) 1.41(장비 10 Hz). `[해석]` **적합 · 판독된 직렬 저항 = 관측 대역 위쪽 끝의 임피던스** — 곱 축퇴와 다른 종류의 비식별이다: 곱은 두 인자가 한 조합으로만 보이는 것이고, 이것은 **대역보다 빠른 모든 과정이 한 파라미터로 합쳐지는 것**이다. 다중사인 "RCT" 1.10 은 두 RC 가 모두 1 Hz 보다 느리므로 EIS `R_CT` 대역(2–251 Hz)과 겹치지 않는 과정에 같은 이름이 붙었다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "창 규약"**(위 표). 4단계 · 20호 시간 영역 번역 · 34호 온보드 번역은 모두 창에서 읽은 성분을 쓴다 — 그 값은 **창 경계 · 대역 끝 · 진폭**이 정한다. 1단계 τ · 3-b `C = τ/R` 의 τ 도 같은 창에서 나오므로 이 줄이 두 단계의 전제다.
2. **20호 번역의 사후 근거**: 20호 `R_CT` 창(≈0.8–1.2 h)은 원전 창(0.1–2 s)의 ×10³ 이고 원전 규약으로 ≈0.28 mHz — 원전이 "diffusion dominated" 라 부른 대역이다. 20호 3-b 의 10²–10³ 배 실패는 원전의 틀이 예측하는 방향이다. 그리고 20호 "접촉 저항" 은 순간 `R₀` 의 대역 끝(샘플 간격 미인쇄)이 정한다.

### ⚠ 이것이 곱을 푼 것은 아니다

액체 · 한 상태 · 열화 0 · 셀 수 미인쇄 · `C` 0. 기여는 **처방 단계들이 입력으로 쓰는 "창에서 읽은 성분" 의 보고 규약**이다.

## ★★★★ 처방의 서른세 번째 적용 (2026-09-23, `assb` 50호) — **16호 방법의 원본: `a_v = 3ε/r` "in contact to SE" 의 출생지 · 두께 가변은 `a_v` 와 `j₀` 를 가르지 않는다 · 같은 지면 비교는 R·C 를 견디고 편 간 비교(16호)는 면적 서명이다**

`raw/papers/miss2022_exchange-current-density-tlm-thickness-lco-nmc-assb.md` (Miß · Ramanayagam · Roling 2022, *ACS AMI* 14, 38246 — 16호 ref [30]). 단결정 LCO(LiNbO₃ ≈12 nm 구입) · 단결정 NMC 83\|6\|11(LiNbO₃ 1 wt% 졸–겔) \| 0.67 Li₃PS₄·0.33 LiI(σ 0.8 mS cm⁻¹) \| In, 70 : 30, 탄소 0, 389 MPa 제조 = 운전, 두께 4 점(LCO 32–219 · NMC 31–221 µm, 계산값), SOC50 · 2 사이클째 EIS, 음극은 In–Li 대칭셀(40 at% · 125 MPa)의 절반을 빼서 제거.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | `j₀` · `Q_DL` · β 두 재료(Table 2), 같은 `a_v` 규약 | ✅ **완비** — `[재현]` Brug `C_eff` LCO 4.4 · NMC 2.0 µF cm⁻²(CAM 기하 면적당), τ_CT 4.4 × 10⁻⁵ ↔ 4.6 × 10⁻³ s ⇒ LCO ↔ NMC **τ ×106 — 면적 서명 아님**(면적 몫 ≤ `C` 비 ×2.2, `Q` 원값 ×10 / `1/R` ×235) · **16호(389 MPa) ↔ 이 편 NMC**: `1/R` ×12.1 · `Q` ×13.5 · `C_eff` ×15.4 ⇒ **τ ×1.28 — 면적 서명** |
| **2단계** 면적 대조군 | 두께 4 점 = 공칭 면적당 계면 면적 ∝ d 의 척도 대조 | ⚠ 척도 법칙만 — NMC 통과(`R_ion/(R_CT/a_v d)` 0.45 → 23 전이 통과) · LCO 는 네 두께 전부 두꺼운 극한(92 → 4,300), `[인쇄]` 모형 두께 추세 불일치 "unclear". θ 는 안 건드린다 |
| **3단계-a** `Ea` | 실온 한 점 | ❌ |
| **3단계-b** `C` 상한 | 위 `C_eff` | ✅ **통과** — 두 재료 모두 이중층 자릿수(≲10 µF cm⁻²) 안. 16호 389 MPa 는 30.7(기하 면적당 이미 ×3) ⚠ |
| **4단계** 시간 영역 | 0.1 C · 1/30 C 곡선뿐 | ❌ |

### ★★★★ 곱이 선 자리 — 이름이 붙은 출생지, 그리고 규약 재척도

`[인쇄]` "The active area of the CAM particles **in contact to SE** normalized by the cathode volume is given by `a_v = (ε_CAM·A_CAM)/V_CAM = (3ε_CAM)/r_CAM`" · `R_CT = RT/(F j₀)` · 초록 "These contacts determine the Li⁺ exchange current density" — 16호 절의 "`θ ≡ 1` 을 이름 붙여 가정" 은 **이 편에서 태어나 16호로 옮겨졌다**. 저자의 틀에서 `j₀` 는 정의상 접촉을 품는다(압력이 `j₀` 를 바꾼다는 결론 문장). 두께 가변은 `R_ion ∝ d` 와 `R_CT/(a_v d) ∝ 1/d` 를 가르지만 **`a_v` 와 `j₀` 는 둘 다 d 무관**이라 가르지 못한다.
★ 그리고 `[인쇄]` 수정 (ii) — `a_v·τd → a_v·d`("for improving the agreement", 기하 논증) — 는 `[재현]` **`j₀` 를 정확히 ×τ(6.1 · 6.8) 옮기는 규약 선택**이다(식 (1)의 계면 항이 `Z_loc/(a_v ℓ)` 한 조합). 비교한 액체 문헌의 규약은 지면에 없다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "면적 정규화 규약"**(위 표). 곱 축퇴가 "측정이 한 조합만 본다" 라면, 이 줄은 **"보고자가 조합을 어떻게 쪼갤지 정하는 규약이 모형 수정 한 줄에 숨어 있다"** — 편 간 `j₀` 비교의 전제.
2. **1단계를 편 사이로 건 첫 표본** — 같은 분말 · 같은 규약 · 같은 압력에서 R·C 가 면적 서명을 준다: 16호의 "`j₀` 는 SE 이온전도도와 함께 오른다(≈한 자릿수)" 는 **접촉 면적 ×12–15 와 구별되지 않는다**. 반대로 같은 지면 LCO ↔ NMC 는 R·C 를 견딘다 — **같은 곱에서 한 비교는 서고 다른 비교는 안 선다**.
3. **3-b 통과 표본**(양극 복합체 · CAM 기하 면적당 2–4 µF cm⁻²) — 25 · 23호에 이어 "전하이동" 이 크기 검사를 통과한 자리.

### ⚠ 이것이 곱을 푼 것은 아니다

θ 를 잰 관측은 0(FIB-SEM/EDX 단면은 반경 확인에만). 1단계 판정은 `C ∝ θ` 전제 · Brug 근사 위이고, 편 간 판정은 **SE 가 달라 전제가 약하다**. 규약 대수는 식에서 읽은 것이고 저자는 인쇄하지 않았다. n 미인쇄 · `j₀` 는 "simulation … compared"(목적함수 · ± 0).

## ★★ 처방의 서른네 번째 적용 (2026-09-23, `assb` 51호 — ⚠ **액체셀**, 도구 칸) — **제목의 "전하이동 ↔ 접촉 저항 분리" 는 직렬 두 호의 이름 짓기다: 주 판별자는 `Ea`, 실체는 `C` 세 자릿수, 그리고 전자 접촉 호의 `C` 는 여집합에 있다**

`raw/papers/illig2012_charge-transfer-contact-resistance-lfp-drt-ecm.md` (Illig … Ivers-Tiffée 2012, *JES* 159, A952 — 18호 [29] · 11호 [9] · 47호 [35]). LFP : 카본블랙 : PVDF 70 : 24 : 6 \| 1 M LiPF₆ EC:EMC \| Li 금속 · 반쪽전지 + LFP\|LFP · Li\|Li 대칭셀 · EIS 10 mV 1 MHz–10 mHz(평가 100 kHz–10 mHz) · 0–30 °C × SOC 100–10 % · 캘린더링 한 쌍. "접촉" = **양극층 \| Al 집전체** — 카드의 곱(`A_eff·ε_p/R_s`, CAM\|SE `θ`)은 대상이 없다.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | `C` · `Q` · `n` 미인쇄, 식 (9) `τ = R·C` 한 줄 · `[재현]` Table I → P2C ≈0.9–1.2 µF · P1C ≈2.8–3.5 mF cm⁻² · `[도표]` 캘린더링 봉우리 이동 | ⚠ **부분** — 두 호 분리는 `C` ×≈3,000 로 강하다(저자 미사용). 캘린더링: 두 호 모두 τ 이동 → 같은 계면 전제로는 면적 서명 아님 · **여집합 전제(P2C)로는 접촉 증가와 양립** |
| **2단계** 면적 대조군 | 캘린더링 한 쌍 — 두께 20 → 10 µm · 공극률 64.7 → 41.5 % · 두 면적(도식만) · 음극도 변함 · `[재현]` 고체량 ×0.83 | ⚠ 단일 원인 조작 아님 · 크기 0 |
| **3단계-a** `Ea` | 다섯 과정 · 5 온도 · 한 셀 | ✅ **이 편의 주 판별자**(0.45 ↔ 0.06 eV) — 이름은 "always temperature activated" 가정. ⚠ 판별값이 ASSB 에서 안 선다(18호 R2 ↔ R3 겹침) |
| **3단계-b** `C` 상한 | 위 `[재현]` | ✅ 둘 다 통과 — P1C 는 카본블랙 24 wt% 의 이중층 몫이 커 `C ∝ LFP 면적` 전제가 약하다 |
| **4단계** 시간 영역 | 없음 | ❌ |

### ★★ 곱이 선 자리 — 곱은 없고, 1단계 전제의 부호가 있다

P1C 한 호 안의 `A·j₀` 는 가르지 않았다 — 저자는 캘린더링 증가를 **면적**("electrolyte accessible surface area … should change the charge transfer resistance")에, SOC 증가를 **`j₀`**("charge transfer is facilitated when few lithium-ions are present in the host lattice")에 돌렸다: 같은 곱의 두 변화를 **다른 인자에 배정**했을 뿐이다. `[도표]` 캘린더링 P1C τ ×≈3.5 는 순수 면적(τ 보존)과 맞지 않는다.
P2C 쪽은 `[해석]` Fig. 15 도식이 CPE 를 **비접촉(전해질 접면) 집전체**에, 저항을 접촉(빨강)에 그렸다 — 그 배치면 `C ∝ (A_geo − A_c)` 이고 "C ∝ 접촉 면적" 전제의 **반대**다. 관측(τ ×≈1/6)은 이 배치와 방향이 맞는다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "`C` 의 자리 · `Ea` 판별값은 계 고유"**(위 표). ASSB 에서도 집전체 \| 복합체 · CAM \| 탄소 같은 **전자 접촉 호**가 있고(18호 R2), 그 호에 CAM\|SE 용 1단계 규칙을 그대로 걸면 부호가 틀린다.
2. **곱 앞 단계(분배)의 채널 목록**: 대역 + 대칭셀 + `Ea` + SOC + 단일 원인 조작 — 45호(합 일치는 분배를 검증하지 않는다) · 48호(호 제거 검정) 줄의 앞. 이 편은 **넷째 과정을 빼서 적합을 안정시켰고 그 몫이 P2C 로 간다**고 스스로 인쇄했다 — 48호 제거 검정의 반대 방향(빼도 되는가를 묻지 않고 뺐다).
3. **대역은 정체가 아니다** — 원전 안에서 P2C 주파수가 캘린더링 ×≈6 · 반쪽 ↔ 대칭셀 ×≈2–3 움직인다. 11호가 "slightly above 10³ Hz" 로 옮긴 것은 이 셀의 R·C 다.

### ⚠ 이것이 곱을 푼 것은 아니다

액체 · 전자 접촉 · 셀 1 · 캘린더링 1 쌍. `C` 는 이상 RC 재현(`n` 미인쇄 · 표 순서 뒤집음), 캘린더링 τ 는 봉우리 위치 판독, 여집합 `C` 는 도식 판독(문장 0). 기여는 **1단계 전제의 적용 범위**와 **3-a 판별값의 이식 조건**이다.

## ★★ 처방의 서른다섯 번째 적용 (2026-09-23, `assb` 52호) — **적용 불가(양극 채널 0) · 대신 곱 앞 단계의 구멍: 2전극 용량 손실을 나눌 때 `LLI` 칸에 넣는 쿨롱 효율이 Li 재고를 넘는 결손을 낸다**

`raw/papers/oh2025_mgsigr-overcharge-low-np-ratio-low-pressure-assb.md` (Oh … Choi 2025, *Adv. Energy Mater.* 15, 2404817 — 13호 [34] · 14호 [10], 14호와 같은 연구실). LiNbO₃-NCM811 : LPSCl : VGCF 68 : 30 : 2 \| LPSCl \| MgSiGr(Mg 200 nm 위 SiGr 0.8 mg cm⁻², 과충전 Li 도금) · 펠릿 20 MPa(N/P 0.15 · 양극 20 mg cm⁻²) · 3 MPa(N/P 0.66 · 6 mg cm⁻²) · 파우치 3 MPa(N/P 0.6) · 25 °C · 2전극만.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | 반쪽전지(음극) `R_B` · `R_CT` 두 값 · `C` 미인쇄 · 양극 0 | ❌ |
| **2단계** 면적 대조군 | 음극 교체(SiGr ↔ MgSiGr ↔ Li 10 µm) — 음극 쪽 | ❌(양극 곱 대상 아님) |
| **3단계-a** `Ea` | 25 °C 한 온도 | ❌ |
| **3단계-b** `C` 상한 | 없음 | ❌ |
| **4단계** 시간 영역 | 없음 | ❌ |

### ★★ 곱이 선 자리 — 곱 앞에서 `LLI` 칸이 잘못 채워진다

N/P < 1 과충전 셀의 충전은 대부분 **음극이 Li 금속(평탄)인 구간**이라 2전극 곡선은 사실상 양극 반쪽 곡선이다(`[도표]` 반쪽 도금 −15 … −22 mV vs Li). 그러면 `LLI` 는 곡선 모양이 아니라 **끝점**으로만 나타나고, 끝을 누가 내는지가 정해지지 않으면 `LLI` 와 `LAM_PE`(와 `θ`)는 같은 "용량 축 절단" 이다. 이때 흔한 처리는 CE 결손을 `LLI` 로 고정하고 나머지를 양극에 배정하는 것인데, 이 지면에서는 `[재현]` 3 MPa 누적 결손 ≈575 mAh g⁻¹ 가 NCM811 이론 Li 재고 ≈275 의 ≈2 배다 — **`LLI` 칸이 물리적으로 불가능한 크기로 채워진다.** 20 MPa 도 결손 ≈95 ↔ 관측 손실 ≈27.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "누적 충–방 결손 ↔ Li 재고 상한"**(위 표). 곱을 가르는 1–4단계의 **앞**에 둔다 — 45호(합 일치는 분배를 검증하지 않는다) · 48호(호 제거 검정)가 임피던스 쪽 분배 단계라면 이것은 **용량 쪽 분배 단계**다.
2. **조건 간 CE 는 면적당으로** — 52호 두 압력은 CE 로 ×≈7, 면적당 ×≈1.8(양극 적재 20 ↔ 6 mg cm⁻²). 압력 · 적재가 같이 바뀐 비교에서 CE 차를 압력 효과로 읽지 않는다.
3. **끝 전극 모드가 CE 의 뜻을 정한다** — 양극이 방전 끝을 내면 음극 저장소가 Li 손실을 흡수해 CE ≈1 이 된다(`LLI` 비가시), 음극이 끝을 내면 `LLI` 가 곧 용량이다. 41호의 요구("어느 전극이 끝을 내는가")가 CE 해석의 전제이기도 하다.

### ⚠ 이것이 곱을 푼 것은 아니다

양극 채널 0 · 셀 1 · CE · 용량은 화소 판독(±1 %p · ±2 mAh g⁻¹). 결손의 정체(연성 단락 누설 · 부반응 · SE 분해 보충)는 지면으로 못 가른다 — 주장은 "CE 결손 ≠ `LLI`" 까지다.

## ★★ 처방의 서른여섯 번째 적용 (2026-09-23, `assb` 53호 — ⚠ **Perspective**, 1차 기여는 P2D 사례 계산 하나) — **적용 불가(`C` 0 · 온도 하나) · 대신 모델 식이 곱의 세 번째 자리를 보인다: 면적 `a` 는 BV 칸(`a·i₀₀`)과 직렬 옴 칸(`a/R_SP`)의 공통 분모이고, 두 칸은 전류 진폭으로만 갈린다**

`raw/papers/ren2023_oxide-ssb-composite-cathode-architecture-perspective.md` (Ren · Danner … Latz … Janek … Fattakhova-Rohlfing 2023, *Adv. Energy Mater.* 13, 2201939 — 02호 ref 17). NMC811/LLZO 75 vol% 공소결 복합양극 50 · 100 µm \| LLZO 10 µm \| Li · 1 · 10 mA cm⁻² · 실온 · 문헌 파라미터(`R_CT` · `R_SP` 2600 / 150 · 0 Ω cm² ← Kato 2014 LCO/LLZO).

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | `R_CT` · `R_SP` 문헌값, `C` 0 | ❌ |
| **2단계** 면적 대조군 | `d50` 10 → 0.1 µm — `a` 미정의(구 기하면 면적 ×100 + 확산 길이 ×1/100 한 손잡이) | ❌(교락) |
| **3단계-a** `Ea` | 실온 하나 | ❌ |
| **3단계-b** `C` 상한 | 없음 | ❌ |
| **4단계** 시간 영역 | 없음 | ❌ |

### ★★ 곱이 선 자리 — 세 번째 곱 `a/R_SP`

SI Table 1 `[인쇄]`: `i_se = 2·i₀₀·√c_S·sinh(Fη/2RT)` · `η = Φ_S − Φ_E − U₀ − i_se·R_SP` · `i₀₀ = (1/R_CT)(RT/F)c_max^−0.5` · 전하 보존 `a·i_se`. ⇒ 전극 수준에서 `a·i₀₀`(37호 `A_eff ↔ k` 항등)와 **`a/R_SP`** 두 조합만 보인다. `ε_CAM` 은 75 vol% 고정 · 열화 무시 — 37호 ① `ε_p` 동어반복 자리는 이 모델에 없다. 서술은 "active surface area"([32] — 면적 자리)와 "isolation of particles"([122] — 고립 자리)를 섞어 쓴다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "전류 진폭 — 직렬 `R_SP` ↔ `R_CT`"**(위 표). 저자가 선형 ↔ 로그를 인쇄하고 "Deconvolution … is challenging" 으로 가정에 넘긴 바로 그 분할이다.
2. **입경 손잡이 = 곱** — 50호 면적 규약(`3ε/r`)을 쓰는 모델의 `d50` 민감도("CAM Li Diffusion Length")는 확산과 면적의 곱이다.
3. `[재현]` **체제 의존 가시성** — state-of-the-art(옴 지배)에서는 `a` 변화가 크게 보이고, improved(`R_SP` 0 · 작은 입자)에서는 안 보인다. 합성 truth 를 만들 때 계면 체제가 면적형 접촉 손실의 가시성을 미리 정한다.

### ⚠ 이것이 곱을 푼 것은 아니다

식에서 읽은 구조 + `a` 구 기하 가정 위의 우리 계산. 저자는 진폭 채널을 쓰지 않았고, 모델에 열화가 없다.

## ★★ 처방의 서른일곱 번째 적용 (2026-09-23, `assb` 54호 — ⚠ **양극 없음**, SE 자체 수송 모델 + 재사용 자료) — **수송 곱 `σ⁰·ε/τ²` 은 구조 계산으로 떼어지고, 남은 직렬 합(벌크 ↔ 입계)은 가르는 채널이 측정 대역 밖이다 · `C` 는 호 위치 맞춤값이라 두께를 말하지 않는다**

`raw/papers/neumann2021_garnet-3d-structure-grain-boundary-transport.md` (Neumann · Hamann · Danner · Hein · Becker-Steinberger · Wachsman · Latz 2021, *ACS Appl. Energy Mater.* 4, 4786 — 02호 ref 38 · 27호 ref 14 · 53호 [27]). LLCZNO 다공층 56 · 42 · 25 % FIB-SEM 재구성 + 워터셰드 입자 분할 + BEST(입계 BV `i₀₀^GB` + 공간전하층 `C_DL^GB`) · 차단 Au EIS 모의 · 300 K.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | 입계 `R` ≈3.74 Ω cm²/계면(`[재현]` `RT/F·i₀₀^GB`) · `C_DL^GB` 9.75e-9 F cm⁻² — 둘 다 재사용 치밀 펠릿 한 스펙트럼에 손 보정 | ❌ `C` 가 두께를 정하지 않는다(`[재현]` 등가 ≈6.8 µm) |
| **2단계** 면적 대조군 | 공극률 세 시편 — `τ` · `A_Spec,SE` · `A_Spec,GB` 를 **구조로 계산** | ⚠ 부분 — 입도(3.1 ↔ 4.6 µm) · 2차상이 같이 움직인다 |
| **3단계-a** `Ea` | 300 K 하나 | ❌ |
| **3단계-b** `C` 상한 | — | 해당 없음 |
| **4단계** 시간 영역 / 진폭 | 모델 ASR 시나리오 1: 0.1 → 10 mA cm⁻² 에서 1064 → 655 Ω cm²(입계 sinh) — 실험은 소신호 EIS 뿐 | ❌(데이터) · 모델에만 |

### ★★ 곱이 선 자리 — 곱은 풀리고 합과 곱 하나가 남는다

`[재현]` 구조-만 전도도 ÷ `σ⁰` ≈ `ε/τ_x²`(56 % 0.139 ↔ 0.139) — 굴곡도는 복셀 위에서 풀려 파라미터 벡터 밖에 있다. 남는 것: (i) 직렬 합 `R_bulk(σ⁰) + R_GB` — `[인쇄]` "exact deconvolution … unfeasible"(본문 · SI), Fig. 6(`σ_bulk` 스윕) ↔ Fig. S5(`i₀₀^GB` 스윕)가 **같은 저주파 끝**에 닿고 다른 것은 대역 밖 고주파 절편뿐; (ii) 입계 호 ∝ `L·τ/(d·i₀₀^GB)` 인데 교정 시편의 `d` 는 **가정**(GeoDict 다면체 15 ± 6 µm) ⇒ `d_dense·i₀₀^GB` 한 조합(`[해석]`).

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "벌크 특성 주파수 ↔ 측정 대역 상한"**(위 표).
2. **구조 계산은 곱을 가른다 — 카드 곱에서의 대응은 영상 면적(39호)** · 그러나 구조 계산이 가를 수 있는 것은 **기하 인자**뿐이고, 같은 경로 위 직렬 저항의 합은 여전히 전기 채널(주파수 · 온도 · 진폭)이 필요하다.
3. **`C` 의 두 번째 경고**(51호 "여집합" 에 이어) — 교정 `C` 가 물리 두께와 10² 배 이상 어긋나면 그 `C` 는 호를 원하는 대역에 두려는 **위치 맞춤값**이고, 1단계 면적 서명으로 쓰지 않는다.
4. **진폭 줄의 SE 판** — 53호 "직렬 `R_SP` ↔ `R_CT`" 와 같은 구조가 SE 안(벌크 옴 ↔ 입계 sinh)에 있고, 이 편 모델 표가 그 차를 보였다.

### ⚠ 이것이 곱을 푼 것은 아니다

구조 계산이 뗀 것은 기하 인자 하나이고 벌크 ↔ 입계는 원문이 비식별을 인쇄했다. 등가 두께 · ASR 해석 · `d·i₀₀` 조합은 인쇄값 · 그림 판독 위의 우리 계산이다. 이 편은 양극이 없다 — 카드의 `A_eff·ε_p` 곱에 대한 직접 근거가 아니다.

## ★★ 처방의 서른여덟 번째 적용 (2026-09-23, `assb` 55호 — 수송 곱 · 신품) — **구조 계산은 그 구조의 시편에서만 곱을 푼다: 두 경로를 `τ` 로 비교하면 각자 고른 `ε` 가 일치를 만든다 · 디지털 치환은 2단계 대조군의 계산판이다**

`raw/papers/hlushkou2018_void-space-ion-transport-composite-cathode.md` (Hlushkou · Reising · Kaiser · Spannenberger · Schlabach · Kato · Roling · Tallarek 2018, *J. Power Sources* 396, 363 — 01호 ref 16). LCO(LiNbO₃)/비정질 LPSI, 탄소 없음 · 대칭셀 EIS 1(Li₀.₇₁CoO₂) + 별도 수지 함침 시편 FIB-SEM(35.6 nm × 100 nm) + 추적자 확산 모의 + 가상 void → SE 치환.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | EIS 1 장 — `R_ion` 97 ± 2 Ω 만 인쇄, Warburg-short `α` · `β` · 계면 호 미인쇄 | ❌ `C` 0 |
| **2단계** 면적 대조군 | **디지털 치환 — 같은 재구성에서 void 만 SE 로, LCO 고정** | ⚠ 부분 — 수송만(계산), 접촉 면적 0 |
| **3단계-a** `Ea` | SE 펠릿만 −120 → 160 °C(`Ea` 미인쇄) · 복합체 온도 0 | ❌ |
| **3단계-b** `C` 상한 | — | 해당 없음 |
| **4단계** 두 영역 / 두 경로 | EIS ↔ 구조 모의 — 시편 넷이 다르다(수지 · 충전 상태 · 압착 · 두께) | ❌ 24호 시편 조건 위반 |

### ★★ 곱이 선 자리 — 경로 안에서는 풀리고, 경로 사이에서는 선다

경로 B(영상 `ε` + 모의 `τ`)는 FIB 시편의 `ε/τ` 를 각각 준다 ✅. 경로 A 는 `σ_eff/σ⁰` 하나이고(`[재현]` 0.406 ± 0.013) 그 시편의 `ε` 는 재지도 인쇄하지도 않았다. 원문은 `τ` 1.6 ↔ 1.74 를 "close" 로 읽었고, `[재현]` 1.6 은 `ε` ≈0.65 를 전제한다. 곱으로는 ×1.31 — 측정은 "void 13 % + Bruggeman"(0.394)과 "void 적음 + 구조 `τ`" 둘 다와 양립한다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "두 경로 대조는 관측 곱으로, 같은 시편 · 같은 `ε` 로"**(위 표). 54호 "구조가 곱을 푼다" 의 조건문 — **같은 시편**.
2. **디지털 치환(재구성 위 한 상 바꾸기)은 2단계 면적 대조군의 계산판이다** — 실험으로는 한 상만 바꾼 쌍을 만들 수 없는데 재구성에서는 된다. 이 편은 수송에만 썼다(`[재현]` void 경로 효과 `ε/τ` ×0.59, 로그 몫 `τ` 59 %). `[해석]` 같은 치환에 **CAM 표면 분할(CAM–SE ↔ CAM–void)** 을 붙이면 void 의 접촉 효과(`φ`)와 경로 효과를 한 구조에서 가를 수 있다 — 카드 곱의 `A_eff` 쪽 입력.
3. **영상 상 이름 검사** — "void" 상에 안정화 수지가 섞였다(분리 0). 곱의 인자로 쓰기 전에 상의 내용물을 확인한다(39호 AB 분류와 같은 부류).

### ⚠ 이것이 곱을 푼 것은 아니다

경로 B 가 푼 것은 FIB 시편의 수송 곱이고, EIS 시편의 곱 · 카드의 동역학 곱(`A_eff·ε_p`)은 건드리지 않았다. `ε` ≈0.65 · ×1.31 · 로그 몫은 인쇄값과 관 내경 가정 위의 우리 계산이다. 신품 한 상태라 `LAM_PE` 가 없다.

## ★★ 처방의 서른아홉 번째 적용 (2026-09-23, `assb` 56호 — FEM 모델 · 새 측정 0) — **void 를 접촉 자리에만 넣은 3D 모델: 피복은 저율에 안 보이고, 같은 피복률에서도 분포가 과전압을 바꾼다 · `j₀` 는 면적 규약 없이 입력됐다**

`raw/papers/bielefeld2022_voids-kinetics-morphology-composite-cathode-fem.md` (Bielefeld · Weber · Rueß · Glavas · Janek 2022, *J. Electrochem. Soc.* 169, 020539 — 01호 저자들의 후속). NCM811/Li₆PS₅Cl, COMSOL FEM — 입자형 재구성(검증) · 1-입자-void(void 연구) · 원뿔(구조화). 입력은 Rueß 2020(GITT · EIS) · Conforto 2021(38호, PSD).

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | 모의 EIS 0 · `C_dl` 0 · `R_CT`(Rueß)는 식 (12) `R_CT = RT/(zFAj₀)` 로 `j₀` 가 되어 들어간다 — `A` 미정의 | ❌ |
| **2단계** 면적 대조군 | **모델 안 둘**: 피복률 스윕(Fig. 8, 100 → ≈52 %) · `φ` 고정 분포 스윕(Fig. 9) | ⚠ 모델판 — 실측 0 |
| **3단계-a** `Ea` | `T` 한 점(`[인쇄]` 273.15 K) | ❌ |
| **3단계-b** `C` 상한 | — | 해당 없음 |
| **4단계** 두 영역 | 없음 | ❌ |
| 율 스윕 줄 | 모의 4 율 — `[도표]` 0.02 C 피복 손실 48 % 에 ≤ ≈7 mV · 용량 −3 % ↔ 0.5 C −25 % | ✅ 모델판 — **저율이 `φ` 를 지운다** |
| `A_eff ↔ k` 줄(37호) | `[재현]` BV 면적 몫 ≈44 % · 나머지는 분포 · 확산 | ⚠ 해상 모델에서 부분 파괴 |
| 면적 정규화 규약 줄(50호) | 50호가 대조한 "10⁻⁵ A cm⁻²" 는 이 편의 **입력**(Rueß EIS) | ⚠ 한쪽 규약 없음 — `[재현]` 차 ≈×13.6 |

### ★★ 곱이 선 자리 — 입력 단계에서 한 규약으로 고정되고, 면적은 실험 일치로 골라졌다

모델의 BV 식은 모델 CAM/SE 면적 × `j₀` 를 본다. `j₀` 는 외부(Rueß `R_CT`)에서 `A` 미상으로 환산해 고정했고, 면적은 PSD 로 정해지는데 **PSD 는 세 절단 중 실험에 맞는 것(S, 0.17 m² g⁻¹)을 골랐다** — `[인쇄]` "none of the simulation input has been fitted" 와 공존한다. 곱은 풀린 것이 아니라 **`j₀` 를 고정하고 면적을 고른** 것이다(31호 "상수 입력" + 이산 선택). 그리고 이 편 Fig. 7 은 입력 가족 둘(SOC 의존 곡선 ↔ 상수 `{D̃₂, j₀,₁}`)이 비슷한 곡선을 주는 것을 보여 준다 — 저자는 "Achilles heel" 로 경고하고 물리적 정당성으로 골랐다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "`φ` 고정 분포 스윕 — 3D 모델에서 `A_eff ↔ k` 항등의 파괴 검사"**(위 표). 37호가 식에서 보인 항등(`A_eff → cA_eff, k → k/c` 가 모든 출력에서 같다)은 **균일 표면 전류 가정의 산물**이다. 피복을 공간적으로 해상하면 입자 내부 확산이 불균일해져 곡선에 분포의 서명이 남는다 — 56호에서 그 몫이 `[재현]` 과전압의 절반을 넘는다. `[해석]` 이 서명은 **`D̃` 가 느릴수록 크다**(빠르면 내부 확산이 불균일을 메운다) — 곱을 가를 신호가 확산 계수와 교락한다는 뜻이기도 하다.
2. **"비적합" 선언의 층위 검사** — 이산 선택(PSD 절단 · 입력 세트 · 수작업 연결)을 실험 일치로 했으면 곱의 한 인자가 맞춰진 것이다.
3. **검증 모델의 공극 처리 검사** — 56호 입자형 모델은 실험 void 14 % 를 SE 로 채웠다. 곡선 일치가 그 차(경로 · 접촉 둘 다)를 흡수했다 — 원뿔(void · 굴곡도 없음)이 0.5 C 에서 입자형보다 실험에 더 가깝다(`[도표]` ≈114 · ≈104 ↔ ≈115).

### ⚠ 이것이 곱을 푼 것은 아니다

전부 모델 명제다. 실측 `R·C` · `Ea` · 면적 대조군 0, 신품 · 첫 충전, `LAM_PE` 없음. `[재현]` BV 몫은 C-율 정의 · 국소 `j₀` · 대칭 BV 가정 위의 어림이다. `j₀` 균일 축소 대조(같은 모델)는 원문이 하지 않았다.

## ★★ 처방의 마흔 번째 적용 (2026-09-23, `assb` 57호 — 정상 전도 모델 · 새 측정 0) — **수송 곱은 구성상 풀리고 `τ²` 는 `σ_eff` 의 이름표다 · 바인더는 `θ_AM` 을 두고 면적과 경로를 한 손잡이로 깎는다 · 검증은 가정 void 위의 한 점**

`raw/papers/bielefeld2020_effective-ionic-conductivity-binder-composite-cathode.md` (Bielefeld · Weber · Janek 2020, *ACS Appl. Mater. Interfaces* 12, 12821 — 01호 저자 셋 · 01호 AM 배열 재사용 · 56호의 선행). NCM/황화물, GeoDict 합성 구조 + EJ-heat 정상 전도(0.2 µm voxel⁻¹ · 80 × 80 × 140 µm), `σ⁰` 2.7 mS cm⁻¹ 입력. 대조는 남의 두 값(Kato 2018 `σ_eff` · Nam 2018 GITT 면적 비).

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | 모의 EIS 0 · `C` 0 · 정상 상태 전도만 | ❌ |
| **2단계** 면적 대조군 | **모델 안**: 바인더 0 · 0.05 · 0.10(`V(B):V(AM)`) — `A_spec,a` 비(`[도표]` 0.10: 71 → 20 %) · **실험 쪽**: Nam 2018 건식 ↔ 슬러리 GITT "접촉 면적" 비 | ⚠ 모델판 + 실험 쪽이 곱(`D·(A/V)²`) · 작은 AM 점은 `p_c` 아래 · 저자 "large errors" |
| **3단계-a** `Ea` | 온도 0 | ❌ |
| **3단계-b** `C` 상한 | — | 해당 없음 |
| **4단계** 두 영역 | 없음 | ❌ |
| 수송 곱 줄(24 · 54 · 55호) | `σ⁰` 입력 · `ε` 구조 · `τ² = σ⁰ε/σ_eff`(식 (11)) — **구성상 풀림**, `τ²` 는 새 정보가 아니다(`[재현]` Fig. 4 `τ²` 가 `σ⁰` 2.7 로 재현) | ✅ 모델판 |
| 55호 줄 "같은 시편 · 같은 `ε`" | Kato 검증: 시편 void 미보고 → **15 % 가정** · `[재현]` 곱 비 1.07 | ❌ **실패형** — 시편 `ε` 를 모르고 맞췄다 |
| 율 스윕 줄 | 전압 0 — 옴 강하 추정(ΔU 0.1 V)만 | ❌ |

### ★★ 곱이 선 자리 — 수송 곱은 모델 안에서 풀리고, 동역학 곱은 반쪽(면적)만 있고, 두 곱이 한 손잡이에 묶인다

모델 안에서 `σ⁰·ε/τ²` 은 입력 · 구조 · 계산으로 풀려 있다(54호 부류). 동역학 곱 `A_eff·k` 는 면적(`A_spec,a`)만 계산되고 `k` · 전압은 없다. 그리고 **바인더 · void 가 두 곱에 동시에 들어간다** — 바인더 0.10 · 70:30 에서 `[도표]` `A_spec,a` ×≈0.50 · `τ²` ×2.4 · `θ_SE` ↓(고AM), `θ_AM` 불변(구성상). 실셀에서 이 손잡이를 돌린 율 손실은 **면적 몫 · 수송 몫 · 이온 퍼콜레이션 몫**의 합이고, 이 편은 그중 `A_spec,a` 감소 안의 피복 ↔ SE 고립조차 가르지 않았다. 실험 대조 쪽 Nam GITT "면적" 은 29 · 31호가 보인 곱 `D·(A/V)²` 에서 `D` 불변을 가정해 뽑은 값이다 — **모델 면적 비 ↔ 실험 곱 비**의 대조다.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "한 공정 손잡이가 두 곱을 같이 깎을 때 — 면적 비와 수송 비를 같은 모델에서 따로 보고, 실험 쪽 GITT '면적' 은 곱으로 적는다"**(위 표). 바인더 · void · 압착은 "면적을 아는 대조군"(2단계)으로 쓰이기 쉬운 조작이지만 **수송 곱도 같이 움직인다** — 2단계의 전제("면적만 바꾼 쌍")가 성립하는지 모델에서 수송 비를 같이 보고해 확인한다.
2. **검증 일치 폭 ↔ 가정 손잡이 폭** — 57호 Kato 대조(곱 7 %)는 같은 지면 Fig. 4 의 void 손잡이(×2)보다 좁다 ⇒ 모델과 가정 void 를 **같이** 맞춘 것이다. 55호 줄("같은 시편 · 같은 `ε`")의 반대편 끝: 시편의 `ε` 를 모르면 구조 계산은 곱을 **예측**하지 않고 **맞춘다**.
3. **`ε` 규약 동반** — 57호는 `τ²` 를 순수 SE `ε` 로 나누고 전류 추정에서는 SE+바인더 `v_SE` 로 곱했다(`[재현]` 바인더 전류 ×1.15–1.30 과대, D4). `τ²` 를 옮길 때 나눈 `ε` 의 규약을 같이 옮긴다(24호 D1 과 같은 부류).

### ⚠ 이것이 곱을 푼 것은 아니다

전부 모델 명제다 — 전압 · 용량 · 시간축 · 반응 동역학 0, 신품 · 정적 구조, `LAM_PE` 없음. `[도표]` 비는 로그 축 판독이다. Nam GITT 대조의 `D` 불변 가정은 원전(Nam 2018 *JPS*)을 열람하지 않은 우리 해석이다.

## ★★ 처방의 마흔한 번째 적용 (2026-09-23, `assb` 58호 — 계산 + 신경망 대리 · 실험 0) — **곱은 서지 않고 한 칸으로 무너진다: "활성 면적 감소" 로 선언한 박리가 결합상 `ε_p` 다 · 사이클 축은 구조적으로 없다**

`raw/papers/asheri2023_data-driven-multiscale-ssb-delamination-surrogate.md` (Asheri · Fathidoost · Glavas · Rezaei · Xu 2023, *Comput. Mater. Sci.* 226, 112186 — VW + TU Darmstadt · 15호 ref [22] · 큐 59 = 2차 묶음 마지막 편). MOOSE 미세 화학-기계 CZM(2D 원판 AM(NMC) + SE 매트릭스) → 신경망 대리 셋 → FE² 두 단계 1D 반쪽전지. 코드 저장소 `mFathidoost/battery` @ `4683a6f` 를 실행 없이 조회.

### 입력 점검

| 단계 | 입력 | 판정 |
|---|---|---|
| **1단계** `R`·`C` | EIS 0 · 이중층 없음 | ❌ |
| **2단계** 면적 대조군 | **모델 안**: 손상 on/off(Fig. 9, 1 C · `G_c` 5.97) — 이름은 "면적만 바꾼 쌍" | ⚠ 결합상 `ε_p` 쌍(아래) |
| **3단계-a** `Ea` | 298.15 K 한 점 | ❌ |
| **4단계** 두 영역 | 없음 | ❌ |
| 율 스윕 줄 | 1 · 2 · 5 C(Fig. 10) — 저율 기준 없음 · `[재현]` 전하 축에서 2 C ≈3780 > 5 C ≈3575 > 1 C ≈3450 | ❌ 그림 자체가 율 순서를 어긴다(58호 D10) |
| 이완 OCP 줄(38호) | 0 | ❌ |

### ★★ 곱이 선 자리 — 서지 않는다, 한 칸으로 무너진다

`[인쇄]` 손상은 거시 식에 `a = (S/V)(1−ε_e)(1−⟨d⟩)` 한 곳으로만 들어간다 — BV (26) · `i₀` (27) · OCP · 입자 확산 어디에도 없다. `[코드]` 미세 입자의 유입 총량은 손상과 무관하다(`soc_dot = 2|j|`, 12,304 행). `[해석]` ⇒ 같은 전류에서 `J_s` 가 `1/(1−⟨d⟩)` 배가 되어 대표 입자가 그만큼 빨리 찬다 — **`(1−⟨d⟩)·ε_s` 가 한 인자**이고, `A_eff ↔ k` 쪽 자리는 이 모델에 따로 없다(`i₀` 불변). 곱 `A_eff·k·ε_p/R_s` 의 네 인자 중 박리가 들어간 곳은 `ε_p` 이고, 그 결과 **박리 = `LAM_PE`** 가 truth 단계에서 정해진다 — 27호 경고("P2D 에서 접촉 손실이 들어갈 곳은 용량과 면적을 함께 깎는 손잡이 하나뿐")가 **미세를 해상한 FE² 에서도** 결합이 `a` 한 곳이면 그대로 돌아온다. `[재현]` 방증: 저율 극한 손실 `∫⟨d⟩dSOC/0.5` 8.9 · 3.9 %(`G_c` 4.21 · 5.97) ↔ `[도표]` 1 C 셀 8.7 · 3.1 %.

### ⇒ 이 적용이 처방에 더하는 것

1. **새 줄 "박리 변수의 거시 자리는 미세 경계조건이 정한다"**(위 표) — 이름표가 아니라 **질량 보존과 저율 극한 손실**로 `ε_p` ↔ `A_eff·k` 를 판정한다. 37호 줄(식 항등)이 "`A_eff` 는 `k` 의 쌍둥이" 였다면, 58호는 같은 "면적" 이름이 결합에 따라 **`ε_p` 의 쌍둥이**도 된다는 반대 표본이다.
2. **대리모형 부칙** — 대리가 원 모델을 대신할 때 식별성은 원 모델 것을 넘지 못하고(28호 부류), 행 무작위 분할 R² 는 궤적 안 보간 충실도다. 이력 변수(`⟨d⟩` · `ξ`)를 입력으로 받지 않고 출력 ReLU 가 충전을 막는 대리는 `θ(N)` 을 낼 수 없다.

### ⚠ 이것이 곱을 푼 것은 아니다

전부 모델 명제다 — 실험 0 · 전압 곡선은 한 방전 · 사이클 0. `ε_p` 자리 판정은 인쇄 식 + 자료 질량 보존 + 그림 판독(±≈25 s)의 결합 위에 있고, MOOSE 입력 · 결합 코드는 저장소에 없어 열람하지 않았다.

## ★★ 처방의 마흔두 번째 적용 (2026-09-28, `assb` 59호 — ⚠ **Perspective**, 1차 측정 0) — **적용 불가, 대상 없음 · 대신 압력 축 벤치마크가 CE 한 스칼라로 정의될 때 52호 줄이 선행 검사가 된다**

`raw/papers/li2025_stack-pressure-critical-importance-perspective.md` (Li Q. · Liu · Ye · Li K.J. · Wu · Li L. · Chen 2025, *Nat. Energy* 10, 1064–1073 — 13호 [23],
**3차 묶음 파일 21**). 곱이 설 모델도, 가를 데이터도 없다(식 (1) 음극 계면 유속 부등식 · 식 (2)(3) 균일도 지표뿐). 32 · 33호처럼 **"대상 없음" 도 한 번으로 센다.**
기록하는 이유는 이 편이 **압력 축의 벤치마크**(CSP)를 CE 한 스칼라로 처방하기 때문이다.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | `EIS` 0 · `impedance` 1(액체 분리막 기공 폐쇄) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | Fig. 2d 모식만(수치 0) | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 온도 0(본문 `temperature` 0 · 오타 `temperate` 1) | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 0 | ❌ |
| 52호 줄 | 누적 충–방 결손 ↔ Li 재고 상한 | CSP 가 CE 를 벤치마크 축으로 쓴다 — **이 검사 없이** | ⚠ 선행 검사 누락 |

### ★★ `[해석]` 곱 앞에서 — CE 는 곱의 인자들과 누설을 한 비로 합친다

양극 쪽 서술은 한 문단이고(`[인쇄]` "detachment … cutting off the lithium transport pathway"), Fig. 2d 는 **입자 전체를 두른 void** 의 압력 복원을 그린다 — 곱
`A_eff·ε_p/R_s` 에서 **`ε_p` 자리**(통째 고립)의 그림이지 `A_eff`(표면 피복)의 그림이 아니다. 그리고 그 복원을 재는 처방이 **CE 최대**다: CE 결손 = `LLI` +
충전 중 고립(`θ`) + 누설(41 · 52호) + 기준 전위 이동(17호). 압력 스윕의 CE 곡선은 어느 몫이 압력에 반응했는지 정하지 않는다 ⇒ 처방 표에 **경고 행**
"압력 축 벤치마크가 CE 한 스칼라일 때 — 52호 줄과 D5 가 먼저다"(위 표 끝).

### ⚠ 이것이 곱을 푼 것은 아니다

이 편은 곱도 분리도 말하지 않는다 — 1차 측정 0 · CSP 수치 0 · CE–압력 짝 원자료 미공개(받은 Source Data 는 Fig. 1b 뿐). 경고 행은 우리 번역이다.

## ★ 처방의 마흔세 번째 적용 (2026-09-28, `assb` 60호 — Article, 1차 측정 있음) — **적용 불가, 입력 없음 · 대신 52호 줄이 Li 과잉 상대극에서 뒤집히는 것을 숫자로 보인다**

`raw/papers/zhang2025_pressure-free-si-li21si5-double-layer-anode-assb.md` (Zhang Z. · Zhang X. · Liu · Lan · Han … Wang M.-S. · Chen S. 2025, *Nat. Commun.* 16, 1013 — 13호 [45], **3차 묶음 파일 22**).
무외압 Si 이중층 음극 완전지 — 양극 관측 0 · 2전극. **"대상 없음" 도 한 번으로 센다.**

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | `R_s` · `R_sei` · `R_ct`(1 ↔ 1000 사이클: 12.9 → 38.6 · 5.3 → 23.3 · 13.3 → 38.9 Ω) + error % — **`C`/CPE · 주파수 0** | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 음극 설계 셋 — 전극 자체가 다르다 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 온도 1 점(45 °C) | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 분극 시계열(Fig. 3h `V_max` ×2.2/100 사이클 · S10) — `R` · `τ` 분리 0 | ⚠ 입력만 |
| 52호 줄 | 누적 결손 ↔ Li 재고 상한 | `[데이터]` 1.39 mAh cm⁻² ↔ 재고 29.5(4.7 %) — 무조건 통과 · CE > 100 % 145 사이클 | ⚠ 방향 뒤집힘 |

### ★ `[해석]` 곱 앞에서 — 이 셀의 −45 %(2 사이클 기준 — 1 사이클 기준은 −55 %)는 세 항 어디에도 배정되지 않았다

`η`(임피던스 합 ×3.2 → 2.5 mA cm⁻² 에서 ≈0.25 V) · `Q_material`(LCO 상한 vs Li 미기재 · 양극 사후 0) · `θ_AM`(양극 접촉 관측 0). 율 시험 복귀 61 %(0.3 mA cm⁻²)는 저율에서도 안 돌아오는
몫이 있다는 것 — `η` 만은 아니다. 이 편의 유일한 사이클 연속 채널은 2전극 분극이고, 상대극 Li₂₁Si₅ 는 소모되는 저장고라 열역학 항이 섞인다.

### ⚠ 이것이 곱을 푼 것은 아니다

이 편은 곱도 분리도 말하지 않는다 — 접촉 정량 0 · 압력 대조군 0 · 양극 관측 0. 처방 표의 새 행은 우리 번역이다.

## ★ 처방의 마흔네 번째 적용 (2026-09-28, `assb` 61호 — 재료 실측 · 벌크 Li · 전기화학 0) — **적용 불가, 대상 없음 · 대신 압력 연산자의 음극 쪽 시간 상수(σ^6.56)를 적어 둔다**

`raw/papers/masias2019_elastic-plastic-creep-mechanical-properties-lithium-metal.md` (Masias · Felten · Garcia-Mendez · Wolfenstine · Sakamoto 2019, *J. Mater. Sci.* 54, 2585–2600 — 21호 ref 49 · 5호 ref 15, **3차 묶음 파일 23**).
Li 금속의 탄성 · 항복 · creep 실측 — 셀 · 양극 · 임피던스 0. 32 · 33 · 59 · 60호처럼 **"대상 없음" 도 한 번으로 센다.** 수치의 정리는 [[li-metal-yield-creep-vs-stack-pressure]].

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 전기화학 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 압반 접촉 면적 +25 %(기계) | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 온도 1 점(`Qc` 0) | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 시간 의존 **변형**(전기화학 아님) | ❌ |
| 52호 줄 | 누적 결손 ↔ Li 재고 | 셀 0 | — |

### ★ `[해석]` 곱 앞에서 — 압력 연산자로 `A_eff` 를 되돌릴 때 음극이 먼저 움직인다

2단계의 "면적을 아는 대조군" 을 압력으로 만드는 4 · 11 · 39호 형에서, 2전극 셀의 응답은 양극 `A_eff` 변화와 **음극 Li\|SE 계면 저항 변화**의 합이다. 이 편은 후자의 시간 상수가 σ^6.56
(`[재현]` 1 % 변형에 1 MPa ≈1 s · 0.2 MPa ≈14 h, 외삽)이라는 것을 준다 — 재가압 직후의 빠른 회복은 곱의 분모(`A_eff·ε_p/R_s`)가 아니라 **직렬 저항** 쪽이다. 처방 표에 행을 더하지
않는다(양극 곱 자체에 닿지 않는다); [[assb-pressure-reapplication-separation-test]] 61호 절에 적었다.

### ⚠ 이것이 곱을 푼 것은 아니다

이 편은 곱도 분리도 셀도 말하지 않는다 — 벌크 Li 의 `n` 하나다. 시간 상수 문장은 우리 번역이고 실측 0 이다.

## ★ 처방의 마흔다섯 번째 적용 (2026-09-28, `assb` 62호 — 실험 · in situ 압력 · In ‖ LGPS ‖ LCO + LTO 대조) — **적용 불가, 1단계 입력 없음 · 대신 압력(두께) 채널에도 곱이 있다는 것을 적어 둔다**

`raw/papers/zhang2017_in-situ-pressure-electrochemical-expansion-assb.md` (Zhang W. · Schröder · Arlt · Manke · Koerver · Pinedo · Weber · Sann · Zeier · Janek 2017, *J. Mater. Chem. A* 5, 9929–9936 — 22호 ref 18 ·
23호 ref 40 · 33호 [89] · 59호 ref 23, **3차 묶음 파일 24**). 운전 중 압력 실측의 원형 — 사이클 축 EIS 0 · 양극 사후 관측 0. 신호의 분해는 [[assb-operando-pressure-signal-attribution]].

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 는 첫 충전뿐 · 다른 장치("standard SSB setup", S1 · S2) — 사이클 축 0 · `C` 추출 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | LTO 음극 교체 = **압력 채널의 전극 분해**(면적 대조 아님) | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 온도 1 점(25 °C) | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 압력–시간(원시 · 보정) 11 사이클 — 전기화학 시간 영역 아님 | ❌ |
| 52호 줄 | 누적 결손 ↔ Li 재고 | 무 Li In 조립 → 재고 = 양극. 압력 셀 CE 0 · S3 셀(다른 셀) CE 91.0 → ≈99.6 % | ⚠ 입력 부분 |

⚠ **2026-09-28 정정(63호)**: S3 셀 = 63호 Fig. 9 셀 C(픽셀 동일 — 63호 digest §픽셀 판독 ②)이고 63호 방법상 **Li 박 1:60 장기 셀**(`[재현]` 재고 2.96 mAh = 양극의 ×3.1)이다 — "무 Li In 조립 → 재고 = 양극" 은 62호 압력 셀에만 해당하고, S3 셀 CE 는 `LLI` 게이지가 아니다(60호 M2 줄).

### ★ `[해석]` 곱 앞에서 — 압력은 `θ·ε_p` 를 용량과 같은 방식으로 본다

`ΔP = k_eff · Σ Δh_e` · `Δh_ca ∝ (θ·ε_p·V)·Δx`. 고립 입자와 구조 열화 입자는 둘 다 Δx 를 멈추므로 압력 진폭은 곱의 `θ·ε_p` 를 **용량과 같은 서명**으로 받는다. 용량과 다르게 받는 것은 Δx 없는 전하(부반응 · 누설)와
강성 `k_eff(N)` — 62호에서 진폭/용량 비가 11 사이클에 +14 %(`[도표]` · `[재현]`) 오른 것은 활성 분율이 아니라 `k_eff`(압밀로 셀이 굳었다는 저자 서사)와 양립한다. ⇒ 처방 표에 **경고 행**
("압력 · 두께 진폭을 활성 분율 대리로 쓸 때 — `k_eff(N)` · 기저선 규약 · 음극 몫이 먼저"). `k_eff` 를 사이클 사이 작은 하중 계단으로 따로 재면(제안 · 실측 0) 비의 나머지가 부반응 몫의 채널이 될 수 있다.

### ⚠ 이것이 곱을 푼 것은 아니다

이 편은 곱을 말하지 않는다 — 압력 진폭과 용량의 "correlates well" 을 적고, 접촉 손실은 무가압 셀에서 추론한다. `ΔP` 분해와 서명 동일성은 우리 대수이고, 유효 길이 ≈22–36 mm(지그 순응) 계산은 인쇄 SE 탄성률 ·
ESI ⅓ 규칙 두께 위의 `[재현]` 이다.

## ★★ 처방의 마흔여섯 번째 적용 (2026-09-28, `assb` 63호 — 실험 · SOC/SOD 해상 EIS · In ‖ LGPS ‖ LNTO-LCO · 23호의 방법 원전 · 62호 [27]) — **부분 적용: 1단계를 SOC 축에 걸어 한 충전 안의 두 구간을 가르고, LF 호는 3단계-b 에서 탈락한다**

`raw/papers/zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb.md` (Zhang W. · Weber · Weigand · Arlt · Manke · Schröder · Koerver · Leichtweiss · Hartmann · Zeier · Janek 2017, *ACS Appl. Mater. Interfaces* 9, 17835–17845 —
22호 ref 16 · 23호 ref 29 · 24 · 39 · 41 · 42호, **3차 묶음 파일 25**). 10호가 "`R_MF` 에 접촉 손실 + 분해층이 함께 귀속된 그 논문" 으로 든 편이고, 62호 ESI 의 EIS · 장기 사이클 그림(S2 · S3)과 같은 자료다.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 표 S1 · S2(±) · Fig. 5 · 6 — 충전 10 · 방전 10 SOC 점, 세 호 | ✅ **SOC 축** · 사이클 축 ❌(S15 는 `R` 만 · 적합 0) |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 조성 넷(S11 — `C` 없음) · 코팅 유무 쌍(표 S1 ↔ S2 — 화학 대조, 24호 줄) | ⚠ 화학 대조만 |
| **3단계-a** (19호) | `Ea` | 25 °C | ❌ |
| **3단계-b** (19 · 20호) | `C` 상한 | MF ≈8 µF(기하 ≈10 µF cm⁻² · LCO 실면적 `[재현]` 17–42 cm² 당 ≈0.2–0.4) ✓ · LF 2–16 mF(4–30 mF cm⁻², 이중층 ×80–600) ✗ · HF ±84 %(표 S1) | ⚠ MF 만 |
| **4단계** (20호) | 시간 영역 | 펄스 · GITT 0(율 시험은 있으나 짝 EIS 0) | ❌ |
| 52호 줄 | 누적 결손 ↔ Li 재고 | 장기 셀 Li 박 1:60 — 재고 2.96 mAh(양극 ×3.1) ↔ 결손 0.53 mAh(≈18 %) | ⚠ 검사력 약함(60호 M2 줄) |

### ★★★ SOC 축 1단계 — MF 호의 두 구간 (`[도표]` + `[재현]`, 전제 `C ∝ 면적`)

| 구간 | `R_MF` | `C_MF` | τ | 서명 |
|---|---|---|---|---|
| 첫 충전 3.296 → 3.352 V(EIS 1–6 단계 · 명목 SOC ≈10 → 60 % · LCO 2상 평탄) | 20.2 → 23.8 Ω | 9.44 → 7.83 µF | 191 → 186 µs | **면적형 감소 −17 %**(둘째 점부터도 τ 보존) |
| 3.352 → 3.578 V(≈60 → 100 % · 육방–단사 포함) | 23.8 → 41.9 Ω | 7.83 → 8.08 µF | 186 → 339 µs | **저항형**(`C` 불변) |
| 코팅 → 비코팅(표 S1 → S2, 첫 충전 뒤) | 28.15 → 127.61 Ω(MF1) | 7.05 → 10.4 ± 5.8 µF | — | 화학 변화에 `C` 불감(전제의 음성 쪽 정합) |

⇒ 저자(p. 17840)와 10호가 한 호에 같이 매단 두 기구 — 코팅 균열의 "local contact loss" 와 LGPS 분해 — 중 **"끝에서 ×2"(뒤 구간)는 저항형**이다. 23호 SI(두 셀 · 다섯 구간 화학형)와 같은 방향([[assb-interphase-vs-contact-loss-attribution]]).
앞 구간의 면적형 감소는 저자가 "geometrically consolidated"(접촉 증가 쪽 낱말)로 부른 자리다 — 서명과 낱말 방향이 반대다.

### ⚠ LF 호 — 3단계-b 탈락, 그리고 23호와 방향이 반대

방전 LF: `R` 33.6 → 801 Ω · `C` 1.86 → 6.53 mF(τ ×84). `C` 가 이중층의 ×80–600 이라 면적 서명을 읽을 수 없다 — `[해석]` 2상 합금의 화학 용량이나 확산 요소에 가깝다. 23호는 같은 배정(저주파 = 음극)에서
방전 끝 `C` **붕괴**(`[도표]` ≈×1/90)를 보였고 이 편은 **증가**(×3.5)다. "In 동역학 장애" 는 곱의 어느 인자로도 옮겨지지 않는다.

### ⚠ 율 스윕의 곱 — `d²/D`

식 (1) 의 기울기는 `d²/D` 하나다. 이 편은 `D` 를 종설 값으로 모든 조성에 고정해 조성 차 전부를 `d` 에 줬고, 그 `d` 는 h ↔ s 혼동으로 ×60 작다(`[재현]` 교정 3–6 µm). 처방 표 경고 행.

### ⚠ 이것이 곱을 푼 것은 아니다

분류는 전제 `C ∝ 면적`(18 · 19호에서 깨지고 23호에서 한 호만 양성 대조) · CPE 환산(α 의 SOC 의존 미인쇄) · 셀 1 · 픽셀 판독 위다. 완전 고립 입자(호에서 빠짐)는 판정 밖이고, 저자는 곱을 말하지 않는다.

## ★★ 처방의 마흔일곱 번째 적용 (2026-09-28, `assb` 64호 — 실험 · 컷오프 넷 × 25 사이클 EIS(`R` + SI `C`) · NCM811 \| β-LPS \| In · 23호와 같은 셀 설계) — **부분 적용: 1단계를 사이클 축에 건 첫 표본 — 노화분은 저항형, 가역 SOC 분은 컷오프마다 갈리고, 4.0 V 의 "양극 호" 는 호 정체 검사에서 빠진다**

`raw/papers/koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps.md` (Koerver · Walther · Aygün · Sann · Dietrich · Zeier · Janek 2017, *J. Mater. Chem. A* 5, 22750–22760 —
22호 ref 12 · 42호 ref 2a, **3차 묶음 파일 26**). 원장이 "산화 계면층 — 곱 축퇴의 `j₀` 쪽 원전" 으로 올린 편. 원전은 `R` 만 읽고 SI 의 `C` 를 해석하지 않는다(`capacitance` 본문 1 회 = ESI 목록).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | Fig. 4(`R`) + ESI S7(`C`) — 같은 호 · 25 사이클 × 충/방 × 컷오프 넷(4.0 / 4.3 / 4.6 / 5.0 V vs Li) | ✅ **사이클 축**(계보 첫으로 읽힌다) · SOC 축은 두 점 |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 컷오프 넷 = 전위(화학) 조작 · 코팅 쌍 0 | ❌ |
| **3단계-a** (19호) | `Ea` | 25 °C | ❌ |
| **3단계-b** (19 · 20호) | `C` 상한 | 4.3–5.0 V: 0.4–1.1 µF(기하 0.5–1.4 µF cm⁻² · CAM 실면적 12–18 cm² 당 ≈0.02–0.09) ✓ · **4.0 V: 0.1–0.85 mF(실면적당 5–70 µF cm⁻² — 이중층 · 음극 호 자릿수)** ✗ | ⚠ 4.0 V 탈락 |
| **4단계** (20호) | 시간 영역 | 대용 — 평균 충전 전압(Fig. 2b) +0.605 · +0.29 · +0.11 · +0.045 V ↔ `I·ΔR_ch`(0.168 mA) +0.505 · +0.089 · +0.009 · −0.003 V | ⚠ 판정 불가(창 압축 · 다른 호가 섞인다) |
| 52호 줄 | 누적 결손 ↔ Li 재고 | 무 Li In · SE 산화 전하가 결손에 섞인다 | ⚠ 검사력 0 |

### ★★★ 사이클 축 1단계 — 노화분 (`[도표]` + `[재현]`, 전제 `C ∝ 면적`)

| 컷오프 · 상태 | `R` | `C` | τ | 서명 |
|---|---|---|---|---|
| 4.6 V 방전 (3 → 25) | 84.7 → 383.7 Ω (×4.53) | 1.05 → 1.09 µF (×1.04) | ×4.7 | **저항형** |
| 4.6 V 충전 (3 → 25) | 118.2 → 576.0 Ω (×4.87) | 0.87 → 0.90 µF (×1.04) | ×5.1 | **저항형** |
| 5.0 V 방전 (2 → 25) | 288.3 → 1417 Ω (×4.92) | 0.485 → 0.952 µF (×1.96) | ×9.6 | **저항형(`C` 오른다)** |
| 4.3 V 방전 (7 → 25) | 58.4 → 79.1 Ω (×1.35) | 1.01 → 1.09 µF (×1.08) | ×1.46 | 저항형 (3 → 7 은 `C` ×0.55 로 면적 예측보다 빠름) |
| 4.0 V 방전 (3 → 25) | 55.2 → 56.3 Ω | 0.38 → 0.39 mF | 보존 | 평탄 |

⇒ 전제 위에서 **노화분은 접촉 면적 손실이 아니다** — 23호(상태축, 두 셀 다섯 구간) · 63호(SOC 축 뒤 절반)와 같은 연구실 · 세 축 · 같은 방향. 원장의 "`j₀` 쪽" 은 이 판독으로 노화분에 한해 선다.

### ★★ SOC 축 — 가역분 (충 ÷ 방, 같은 사이클)

| 컷오프 | `R` 비 | `C` 비 | τ 비 | 면적형 요구 `C` 비 | 서명 |
|---|---|---|---|---|---|
| 4.6 V (10 · 15 · 20 · 25) | 1.50 · 1.53 · 1.51 · 1.50 | 0.73 · 0.76 · 0.80 · 0.83 | **1.10 · 1.16 · 1.21 · 1.24** | 0.67 | **면적형 쪽** — 가역 접촉 호흡(충전 수축)과 양립 |
| 5.0 V (10 · 25) | 2.47 · 2.29 | ≈0.98 · 0.95 | **2.41 · 2.18** | 0.40–0.44 | **저항형** — 원문의 "redox-active interphase" 와 양립 |
| 4.0 V (10 · 20) | 0.20 | 0.64–0.70 | 0.13 | 5.0 | 부호 반대 — 둘 다 아님(호 정체 · CAM 고유 `R_ct(SOC)` 후보) |

⇒ 원문의 "The reversible behavior of the cathode resistance for all cells suggests redox reactions" 는 **원문 SI 로 5.0 V 에서만 선다**. 가역분 한 이름("redox-active") 아래 곱의 두 인자가 컷오프에 따라 번갈아 나타난다.

### ⚠ 호 정체 · 위치 — 이것이 곱을 푼 것은 아니다

- **4.0 V 의 "양극 호"** 는 `C` 0.1–0.85 mF(다른 셀의 ×250–700) · τ 7–57 Hz — 원문이 음극에 둔 대역이다. 이 셀의 "formation"(방전 105.8 → 58.7 Ω)은 양극 것이라는 근거가 약하다. 처방 표 "호 정체 검사" 줄.
- **위치**: 원전 XPS 는 분해를 집전체 쪽에 두고(`[인쇄]` "predominantly in close proximity to the current collector"), EIS 는 그것과 CAM \| SE 를 한 호로 합친다. 집전체 쪽 층이 전자 경로에 걸린 것이면 `C` 가 저항과 다른 면에 있을 수 있어 위 두 표의 분류 규칙이 뒤집힌다(51호 줄). 처방 표 "위치" 줄.
- 나머지: CPE → C 환산식 · α 미인쇄(G2) · n = 2 "representative" · 로그 축 ±1 화소 = ±2.4 % · 전제 `C ∝ 면적`(18 · 19호에서 깨지고 23호에서 한 호만 양성 대조) · 완전 고립 입자는 호에서 빠진다.

## ★★ 처방의 마흔여덟 번째 적용 (2026-09-28, `assb` 65호 — 실험 · 반쪽 NCM622 \| Li₆PS₅Cl \| Li₀.₅In 13 전극 공정 대조 · EIS `R2` + GITT 피복률 + 첫 충방전 · 신품) — **부분 적용: 1단계 입력은 없고, 같은 전극의 두 면적 채널이 곱 검사에서 어긋나며, 첫 충전 상한이 통째 고립 몫을 위에서 막는다**

`raw/papers/nam2018_dry-vs-slurry-mixed-electrodes-binder-gitt-coverage.md` (Nam · Oh · Jung · Jung 2018, *J. Power Sources* 375, 93–101 —
22호 ref 17 · 39호 ref 13 · **57호 ref 25(Fig. 5d 실험 점의 원전)** · 01호 ref 11 · 41호 ref 39, **3차 묶음 파일 27**). 건식 ↔ 슬러리(NBR 1.4 wt%) × 70 · 80 · 85 wt% × 20 · 28 mg cm⁻² + 예비혼합 1. 조건당 셀 수 미인쇄.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | `R2` 만(S7a R1–(R2‖CPE1)–Wo · CPE 값 0) · 한 상태(둘째 사이클 방전 3.7 V · CV · 3 h) · 주파수 표지 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 공정 대조 셋(바인더 유무 · 조성 · 예비혼합) — "면적" 쪽이 GITT 피복률(가져온 `D` · BET 척도 · 연결 입자 기준) | ⚠ 형식만 — 57호 줄 (iii) 의 실험판 |
| **3단계-a** (19호) | `Ea` | 30 °C 한 온도 | ❌ |
| **3단계-b** (19 · 20호) | `C` 상한 | `C` 0 | ❌ |
| **4단계** (20호) | 시간 영역 | `[재현]` GITT ΔV/`I`(60 s · 0.6 C · `I` ≈105 mA g⁻¹) 0.63–3.7 Ω g ↔ EIS 절편 + `R2` ≈0.5–1.2 Ω g | ⚠ 판정 불가 — SOC · 창이 다르다(60 s 창이 ×1.2–3) |
| (새) 두 면적 채널 곱 | `R2·φ` 일정? | 2.93–11.34 Ω g %(×3.9) | ❌ |
| (새) 첫 충전 상한 | `θ` 몫 상한 | 바인더 ≤21 %(70 · 80 wt%) · ≤42 %(85 wt% L) · 예비혼합 ≤29 % | ✅ |
| 52호 줄 | 누적 결손 ↔ Li 재고 | Li-In 재고 0 · 완전지 N/P 미인쇄(`[재현]` ≈0.96–1.16) | ⚠ 검사력 0 |

### ★★★ GITT 피복률 = 펄스 비 × 상수 (`[재현]`)

`φ = K·(ΔE_s/ΔE_t)`, `K = [(V_m/M)/BET]·[2/√(πτD_LE)]` = (20.29/90.13)/6400 × 2/√(π · 60 · 1.72 × 10⁻¹¹) = **1.2355** — 표 1 의 25.2 · 15.4 · 12.9 · 17.5 · 14.0 · 5.8 · 9.4 % 는
ΔE_s/ΔE_t = 0.204 · 0.125 · 0.104 · 0.142 · 0.113 · 0.047 · 0.076 이다. 질량 · 통째 고립이 약분되어 `φ` 는 연결 입자의 부분 피복이다(44호 줄 `√D·S/θ`). 절대값은 `√D_LE` · BET · `V_m` 에 걸리고
(BET 등가 구 1.97 µm ↔ 2차 입자 ≈8 µm — 외면이 BET 의 24.7 %), 전극 간 비는 같은 SOC 펄스 · 같은 상대극 분극에서만 선다(0.6 C 펄스의 In 면 `[재현]` 1.4–2.9 mA cm⁻²).

### ★★★ 두 면적 채널의 곱 — 어긋난다 (`[재현]`)

| 슬러리/건식 | 70 wt% | 80 wt% | 85 wt% |
|---|---:|---:|---:|
| EIS `R2` | ×1.61 | ×4.26 | ×3.54 |
| `1/φ`(= ΔE_t 비) | ×1.44 | ×1.10 | ×2.22 |
| GITT 분극 ΔV | ×2.20 | ×1.74 | ×2.44 |

⇒ `R2·φ` 건식 평균 3.6 ↔ 슬러리 7.3 Ω g %. 바인더 손잡이가 면적 밖 인자(`j₀` · 전자 · 수송 · 상대극)를 같이 움직인다 — 57호 모델 명제("면적과 경로를 한 손잡이로")의 실험판.
57호 Fig. 5d 가 "intermediate … better contact than predicted" 로 읽은 80 wt% 점은 **이 표에서 `φ` 채널 단독의 이상치**다. 그리고 57호 G8 의 넷째 삼각형 = 예비혼합 W85L/D85L 72.9 %(바인더 함량이 아닌 공정).

### ★★★ 첫 충전 상한 — 통째 고립 몫 (`[도표]` + `[재현]`)

첫 충전 차 −2.7 · −4.2 · −11.4 %(L) · ≈0 · −3.5 %(H) ↔ 첫 방전 차 −14.2 · −19.7 · −26.9 · −12.1 · −21.9 % ⇒ `θ` 몫 ≤19 · ≤21 · ≤42 · ≈0 · ≤16 % · 예비혼합(+9.7 ↔ +33.9 %) ≤29 %.
29호 SI "방향 비대칭" 후보의 공정 대조판 — 처방 표 새 줄.

### ⚠ 이것이 곱을 푼 것은 아니다

- 두 채널 모두 곱이다(`R2` ∝ 1/(`j₀`·S) + 전자 · 수송; `φ` 는 `D_LE` · 펄스 SOC · 상대극). 곱 검사의 실패는 "면적 하나가 아니다" 까지이고 어느 인자인지는 모른다.
- 첫 충전 상한은 **상한**이다 — 충전 쪽 분극이 섞이면 느슨해지고, SE 산화 전하(가역 몫은 64호 덧셈 항)가 두 전극에 다르게 섞이면 방향이 흔들린다. 판독 ±1 mAh g⁻¹ · 셀 하나씩.
- "Ω g" 정규화는 분리막까지 질량배 한다(절편 H/L ×1.4) — `R2(H)/R2(L)` 1.28–1.72 는 반원도 적재에 불변이 아님을 보인다.

## ★ 처방의 마흔아홉 번째 적용 (2026-09-28, `assb` 66호 — 액체 반쪽 · operando XRD 교정 · NCM 여섯 조성 · ASSB 아님) — **적용 불가, 1단계 입력 없음 · 대신 "SOC 추종 상 분율" 줄(22호)의 교정 조건을 적는다**

`raw/papers/debiasi2017_ncm-ni-content-operando-xrd-lattice-volume-energy-density.md` (de Biasi · Kondrakov · Geßwein · Brezesinski · Hartmann · Janek 2017, *J. Phys. Chem. C* 121, 26163–26171 — 22호 ref 20 / SI ref 4,
**3차 묶음 파일 28**). NCM111–851005 코인 · 파우치 LIB(Li 금속 · LP47) · operando XRD 넷째 충전 · 100 사이클. 교정 자체는 [[nmc-lattice-li-content-calibration]].

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0(`impedance` · `EIS` 0 회) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 조성 여섯(입자 · BET 미기재) — 면적 채널 0 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 25 °C 한 점 · `C` 0 | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 0 | ❌ |
| 22호 줄 | SOC 추종 상 분율 | **그 줄의 교정 원자료** — θ_ref = 1 · 전하 계수 축 · 조성 특이 | ⚠ 경고 행 |
| 52호 줄 | 누적 결손 ↔ Li 재고 | 액체 반쪽 — Li 금속 과잉 | 해당 없음 |

### ★ `[해석]` 곱 앞에서 — 격자는 `Δx_active` 를, 용량은 `θ·Δx_active` 를 본다

용량 `Q = θ·ε_p·q·Δx_active` · 활성 상 격자 `= g(x_active)` ⇒ 둘을 같이 보면 `θ = Q/(q·Δx_active)`(상 분율 없이 θ 를 역산하는 길). 교정 곡선 `g` 는 θ_ref = 1 인 셀에서 `Q` 로 `x` 를 센 곡선이라 이 분리의 전제는
**교정 셀의 θ_ref = 1 · 부반응 0 · 축 규약**이다. `[재현]` 66호 ↔ 22호 두 NCM622 교정의 x 이동 ≈0.067 은 22호 L 의 `Δx_active` 를 0.49 → ≈0.56 으로 바꿔, 용량으로 θ 를 역산한다면 θ 를 ≈12 % 움직인다
(22호는 θ 를 상 분율로 따로 재므로 22호 θ 는 안 움직인다). 같은 곱이 두 곳에 더 있다: **틈 채널** — 같은 용량에서 활성 입자의 Δx 는 1/θ 로 커진다(NCM811, 23호 첫 충전 176 mAh g⁻¹: θ = 1 → `ΔV/V` −1.3…−1.7 % ·
θ = 0.8 → −4.2…−4.6 %) · **두께 · 압력 채널** — `Δh_ca ∝ θ·ε_p·∫(dV/dx)dx` 인데 dV/dδ 가 NCM811 4.0 → 4.3 V ×7. ⇒ 처방 표 경고 행("SOC 추종 상 분율 줄의 교정 조건").

### ⚠ 이것이 곱을 푼 것은 아니다

- 이 편은 곱을 말하지 않는다 — 액체 반쪽에서 교정과 조성 비교를 했을 뿐이다. x 이동 · θ 별 수축 · dV/dδ 계단은 표 S1 · 22호 그림 위의 우리 계산이다.
- 교정 이동의 원인(축 규약 ↔ 로트 ↔ 전해질 LP47/LP57)은 가르지 않았다. ASSB 격자가 액체 교정 곡선을 따른다는 전제도 없다.

## ★ 처방의 쉰 번째 적용 (2026-09-28, `assb` 67호 — 액체 반쪽 · NCM811 operando XRD · hXAS · sXAS · LiₓNiO₂ DFT · ASSB 아님) — **적용 불가, 1단계 입력 없음 · 대신 "SOC 추종 상 분율" 줄 경고 행에 규약 항 ↔ 시편 항을 보탠다**

`raw/papers/kondrakov2017_ncm811-charge-transfer-lattice-collapse-xrd-xas-dft.md` (Kondrakov · Geßwein · Galdina · de Biasi · Meded · Filatova · Schumacher · Wenzel · Hartmann · Brezesinski · Janek 2017,
*J. Phys. Chem. C* 121, 24381–24388 — 22호 ref 21 · 66호 [19], **3차 묶음 파일 29**). NCM811 코인 컷오프 여섯 × 50 사이클 · 파우치 operando XRD(전처리 셀 한 충전) · hXAS · sXAS · DFT. 교정 규약은
[[nmc-lattice-li-content-calibration]] 67호 절.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0(`impedance` · `EIS` 0 회) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | NCM811 한 조성 · 입자 · BET 미기재 — 면적 채널 0 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 25 °C 한 점 · `C` 0 | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 0 | ❌ |
| 22호 줄 · 66호 경고 행 | 교정 조건을 값 옆에 | **같은 연구망 세 규약 · 전압 맞춤 ↔ 격자 맞춤으로 규약 항 · 시편 항을 나눠 잼**(`[재현]`) | ⚠ 경고 행 보강 |
| 52호 줄 | 누적 결손 ↔ Li 재고 | 액체 반쪽 — Li 금속 과잉 | 해당 없음 |

### ★ `[해석]` 곱 앞에서 — 교정 이동은 `Δx_active` 에, 규약 항과 시편 항으로 따로 들어간다

66호 절: 용량으로 `θ` 를 역산하는 길은 `θ = Q/(q·Δx_active)` 이고 `Δx_active` 는 교정 곡선 위의 값이다. 67호로 그 교정 불확실성이 두 항으로 갈린다 — **규약 항**(`x₀` 을 어디에 두느냐:
1.02 · 1.02 − 결손 · 1.00 — 같은 연구망에서 0.10 까지)과 **시편 항**(같은 전압에서 격자가 다른 몫: NCM811 붕괴 구간 0 … +0.03, 충전 초반은 격자 맞춤 자체가 채널마다 +0.07…+0.17). 규약 항은 두 교정의 x 축 사이
**상수 이동**이라 두 SOC 사이의 `Δx` 에서 대부분 상쇄되지만(`[해석]`), 시편 항은 x 따라 변해 `Δx_active` 에 남는다. 그리고 첫 충전 교정(22호)에서는 두 항이 전압 맞춤으로 갈리지 않는다(전압 곡선이
사이클 번호에 걸린다 — `[재현]` +0.157 → +0.033). ⇒ 경고 행 보강("교정을 옮길 때 규약 항과 시편 항을 따로 적는다 — 전처리 셀끼리만").

### ⚠ 이것이 곱을 푼 것은 아니다

- 이 편은 곱을 말하지 않는다 — NCM811 한 조성의 격자 · 전자 구조 · 계산이다. 규약 항 · 시편 항은 이 편 그림 · 66호 표 S1 위의 우리 계산이고, 이 편 쪽 x ↔ 전압은 S2 판독 + 선형 x(정전압 전하 미인쇄)
  위다.
- 기구("O 2p ↔ Ni eg 전하이동")의 시점은 LiₓNiO₂ PBE 네 점이고 그 x = 0.25 점은 SI 기하로 재현되지 않는다 — 곱과 무관하게 이 기구를 합성 truth 의 물리 사전으로 쓰지 않는다.

## ★ 처방의 쉰한 번째 적용 (2026-09-28, `assb` 68호 — SOFC 해석 모형 · LSCF + YSZ · 실험 0 · ASSB 아님) — **적용 불가, 입력 없음 · 대신 해석식 안의 반응 자리 밀도가 기하 인자의 곱이라는 것을 적는다**

`raw/papers/chen2013_sofc-miec-composite-electrode-percolation-theory.md` (Chen D. · He · Zhang · Wang · Ni 2013, *Energies* 6, 1632 — 22호 ref 26, **3차 묶음 파일 30**). 좌표수 평균장 + `P(Z)` 경험식으로
SOFC 공기극의 TPB · 표면 자리 · 입자간 이온 전도도를 무차원 곡선으로 낸 편. `θ₀` 쪽은 [[composite-cathode-percolation-utilization]] 68호 절.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 전기화학 측정 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적은 **계산**(식 (7)–(9)) · 측정 0 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 0 | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 0 | ❌ |
| 22호 줄 · 52호 줄 | `θ·ε_p` 분리 · 재고 | 해당 없음 | — |

### ★ `[해석]` 곱 앞에서 — 해석식 안의 `A_eff` 는 기하 인자의 곱이다

`[인쇄]` 식 (7) `λ^V = γ · n^V · Z_LSCF,YSZ · P^e · P^i`. `[재현]` ASSB 쪽 짝인 Assumption 1(2상 교차 면적 `γ = π r_c²`, `r_c = min(r) sin θ`)로 풀면
`λ^V = (3ε_p/R) · [Z_NS sin²θ (min r/r_N)²/4] · P^e · P^i` — 9호 P2D 의 `a_s · A_eff` 자리에 **`A_eff ≙ φ_cov · P^e · P^i`**(`φ_cov = Z_NS sin²θ/4` — ψ 0.5 · 크기비 1 · θ 29.5° 에서 0.18).
접촉각 · 좌표수 · 연결 확률에 물리 이름이 따로 붙어 있어도 `j₀` 가 붙는 순간 `j₀ · sin²θ · Z_NS · P^e · ε_p/R` 한 곱이다. 그리고 **SOFC 식에는 용량 칸이 없다** — `P^e` 가 동역학 자리에만
들어간다. ASSB 로 옮기면 끊긴 CAM 은 용량도 잃으므로 `P^e` 는 `ε_p` 자리로 가야 하고(= `LAM_PE` 와 같은 파라미터 — 이 페이지 정의 절의 `A_eff · ε_p / R_s` 에서 `ε_p` 쪽), 부분 피복 `φ_cov` 만
`A_eff` 에 남는다. ⇒ 처방 표에 새 줄은 두지 않는다 — **해석식이 주는 면적은 입력이 아니라 곱의 한 인자의 모형값**이다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 이 편에는 반응 속도 상수 · 전류 · 측정이 없다. `A_eff ≙ φ_cov · P^e · P^i` 는 이 편 Assumption 1 식을 P2D 자리에 맞춘 우리 대수다(이 편 그림은 전부 Assumption 2 — TPB 길이).
- 이 편의 `P^e` 는 인쇄식과 그림이 다른 함수다(`P` ↔ `√P` — 68호 digest D1) — 모형값으로 쓸 때도 두 꼴을 폭으로 둔다.

## ★ 처방의 쉰두 번째 적용 (2026-09-28, `assb` 69호 — 액체 반쪽 · NCM111 · NCM811 · in situ XRD · in situ 광학 · 단면 SEM · ASSB 아님) — **적용 불가, 1단계 입력 없음 · 대신 경고 행에 "사이클 번호 항" 을 보탠다**

`raw/papers/kondrakov2017_ncm111-ncm811-lattice-strain-particle-shrinkage-cracking.md` (Kondrakov · Schmidt · Xu · Geßwein · Mönig · Hartmann · Sommer · Brezesinski · Janek 2017, *J. Phys. Chem. C* 121,
3286–3294 — 23호 ref 41 · 62호 [31] · 66호 [15] · 67호 [5], **3차 묶음 파일 31**). 코인 45 °C · C/2 · 80 사이클 · 신품 파우치 operando XRD 두 사이클 · 광학 입자 부피 · 단면 SEM. 교정 규약은
[[nmc-lattice-li-content-calibration]] 69호 절.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0(`impedance` 3 회 = 전부 추론) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 두 조성 — 입도 · BET 미인쇄(S1 사진뿐) | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 25 · 45 °C 는 다른 셀 · `C` 0 | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 0 | ❌ |
| 22호 줄 · 66 · 67호 경고 행 | 교정 조건을 값 옆에 · 규약 항 ↔ 시편 항 | **같은 셀 첫 ↔ 둘째 충전 = 사이클 번호 항**(`[재현]`) | ⚠ 경고 행 보강 |
| 52호 줄 | 누적 결손 ↔ Li 재고 | 액체 반쪽 — Li 과잉 | 해당 없음 |

### ★ `[해석]` 곱 앞에서 — 첫 충전 교정의 사이클 항은 `Δx_active` 의 저 SOC 쪽에만 들어간다

66 · 67호 절: `θ = Q/(q·Δx_active)` 의 `Δx_active` 는 교정 곡선 위의 값이고, 그 불확실성은 규약 항(`x₀`)과 시편 항으로 갈렸다 — 단 **첫 충전 교정(22호)에는 그 분해가 서지 않았다**. 69호는 첫 충전
교정과 같은 셀의 둘째 충전을 같은 축(결손 이월)에 그려 **사이클 번호 항**의 크기를 준다 — NCM811: 첫 충전 앞머리 Δx ≈0.12–0.18 이 격자를 움직이지 않고(전압 +0.09…+0.15 V), 같은 격자에서
−0.07…−0.10 → +0.03…+0.09 → **x ≤0.45 에서 0 ± 0.01**; NCM111 은 +0.03…+0.05 → x ≤0.6 에서 0. 활성 상이 고 SOC 에 있을수록 사이클 항은 작아진다(NCM811 x ≈0.5 에서 채널에 따라 0…+0.04 —
22호 활성 상 x ≈0.46–0.56 이 이 자리다 · x ≤0.45 에서 0) — 가장 크게 들어가는 것은 저 SOC 끝점(방전 상태의 격자)을 첫 충전 교정으로 읽을 때다. ⇒ 경고 행 보강("첫 충전 교정을 옮길 때 사이클 번호 항을 저 SOC 값에만 따로 적는다 — NCM811 · 111 같은 셀 기준, 다른
조성은 미측정").

### ⚠ 이것이 곱을 푼 것은 아니다

- 이 편은 곱을 말하지 않는다 — 두 조성의 격자 · 입자 부피 · 균열 사진 · 용량 대비다. 사이클 번호 항은 이 편 그림 3 의 판독(`x` 는 구간 직선 · 정규화 미인쇄) 위의 우리 계산이다.
- 이 편의 "균열 → 전기 접촉 손실" 은 서사 한 줄이고, 광학 자료의 균열 기여는 선형 배경으로 지워졌다 — `θ` 쪽 입력도 아니다.

## ★ 처방의 쉰세 번째 적용 (2026-09-28, `assb` 70호 — LTO 음극 · Li 금속 2전극 · 무용매 SPE · 60/80 °C · ASSB 아님) — **적용 불가, 1단계 입력 없음 · 처방 표 새 줄 없음**

`raw/papers/zaghib1999_lto-negative-electrode-spe-polymer-li-ion.md` (Zaghib · Simoneau · Armand · Gauthier 1999, *J. Power Sources* 81–82, 300–305 — 23호 ref 44 · 64호 [25], **3차 묶음 파일 32**). 4 cm² 실험 셀 C/12 충방전 · Ah 급 셀 두 개(s852 60 °C · s851 80 °C — 형식 미인쇄)의 사이클 · ASI(전류 차단 5 · 30 s) · 액체 3전극 CV(확산계수만 · 그림 0).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0 — ASI 는 DC 전류 차단 저항 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 방법 A/B 두 시료 — 입도(B 0.6 µm) · BET · 적재 0 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 60 · 80 °C 는 **다른 셀**(1.75 ↔ 2.7 Ah) · `C` 0 | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 5 s · 30 s 두 시간을 쟀으나 **두 값을 따로 인쇄하지 않았다** | ❌ |
| 22호 줄 · 52호 줄 | 교정 · 누적 결손 ↔ 재고 | 음극 반쪽 · Li 과잉 | 해당 없음 |

### ⚠ 곱 밖의 관찰 — CE 가 어느 손실도 안 보인다

`[도표]` s852(60 °C): Effic. Ah ≈101 %(정의 미인쇄)로 1495 사이클 평탄 · 용량 −44 % · ASI ≈95–100 → 270–292 Ω cm²(×3). 곱 `A·j₀` 의 분리 문제가 아니라 CE 를 `LLI` 대리로 쓰는 통로([[anode-free-li-inventory-accounting]])의 폴리머 판 표본이다 — 이 페이지의 처방 표에는 새 줄이 없다. 2전극이라 ASI 증가의 전극 귀속(LTO | SPE · Li | SPE · SPE 벌크)도 0.

## ★ 처방의 쉰네 번째 적용 (2026-09-28, `assb` 71호 — 종설 · 1차 측정 0) — **적용 불가, 1단계 입력 없음 · 처방 표 새 줄 없음 · 곱 밖의 관찰 둘(재인용)**

`raw/papers/jung2015_sulfide-assb-bulk-type-issues-challenges-review.md` (Jung · Oh · Nam · Park 2015, *Isr. J. Chem.* 55, 472–485 — 23호 ref 16 · 41호 ref 9, **3차 묶음 파일 33**). 황화물 bulk 형 ASSB 종설 — 그림 15 중 재인용 12 · 모은 표 2 · 자기 측정 0.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 자기 EIS 0 — 재인용 Nyquist 한 쌍(Fig. 8a ← [5a] · 무피복 ↔ Li₂SiO₃ 피복 · −30 °C · kΩ · 면적 미인쇄)은 주파수 표지가 있어 원리상 꼭짓점 τ 를 읽을 수 있으나 **재인용 그림이라 판정 입력에서 뺐다** — 원전 [5a] 를 열면 1단계 후보 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 0 — 열간 ↔ 냉간 압착([42v])은 치밀도 대조 · 입도 · BET 0 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 0(표 1 의 `Ea` 는 SE 벌크 전도) | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 0 | ❌ |
| 22호 줄 · 52호 줄 | 교정 · 누적 결손 ↔ 재고 | 해당 없음 | — |

### ⚠ 곱 밖의 관찰 — 재인용 진술 둘 (`[해석]`)

1. **코팅의 계면 저항 감소 기구를 두 후보로 인쇄하고 가르지 않는다** — `[인쇄]` "The mechanism underlying the observed enhancement can be either the suppression of chemical reactions between the sulfide and the oxide layers, or the shielding effect provided by the oxide coatings against the noble potential of the LixMO2 cathodes" · 공간전하 설명("Depletion of lithium in the sulfide SE near the LixMO2 accounts for the huge interfacial resistance"). 두 후보 모두 `j₀`(계면층 · 공간전하) 쪽이고 **면적(접촉) 후보는 목록에 없다** — 곱 `A·j₀` 의 한 인자만 놓고 고른 서사다.
2. **한 공정 손잡이가 두 인자를 함께 움직인다** — `[인쇄]`(재인용 [42v]) 열간 압착 → "poreless, dense pellets" → "increased utilization of the active materials"(면적 · `θ` 쪽) ↔ "the trade-off of hot pressing is the massive interfacial reaction observed in the case of LiCoO2"(`j₀` 쪽) · `[도표]` Fig. 13c 완전지 방전 ≈120 ↔ ≈54 mAh g⁻¹(LiCoO₂). 압력 · 압착 시간 · 이용률 정의 0 — 곱을 가르는 대조군이 아니라 **두 인자가 한 변수에 묶인 표본**이다(보류 (차) · (처) 정성 메모 — 결정 안 함 → 2026-11-17 일괄: (차)(처) 실행 권고 · 사용자 승인 대기).
⇒ 이 페이지의 처방 표에는 새 줄이 없다. 수치는 원전([5a] · [42v])에서 다시 읽어야 한다.

## ★ 처방의 쉰다섯 번째 적용 (2026-09-28, `assb` 72호 — 액체 반쪽 · 여섯 조성 in situ XRD · 3전극 EIS(`R` 만) · 단면 SEM 두 장 · ASSB 아님) — **적용 불가, 1단계 `C` 미인쇄 · 처방 표 새 줄 없음 · 대신 저자가 곱을 문장으로 인쇄하고 한쪽 끝을 가정으로 고른 액체 판 표본**

`raw/papers/ishidzu2016_ncm-ni-fraction-lattice-volume-change-cycle-fade.md` (Ishidzu · Oka · Nakamura 2016, *Solid State Ionics* 288, 176–179 — 23호 ref 48 · 66호 [13] · 67호 [4] · 69호 [17], **3차 묶음 파일 34**).
3전극 셀 · 2.5–4.5 V · 0.5 C · 40 °C 사이클 · EIS 4.5 V · 40 °C · 20 사이클마다 · 등가회로 R1 + (R2 ‖ Q2) + (R3 ‖ Q3) + W · 표 2 에 R1–R3 만(세 조성 A · D · F × 사이클 0–100).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 표 2 R1 · R2 · R3 × 여섯 사이클 점 × 세 조성 — **Q2 · Q3 · W 는 최소제곱으로 적합했으나 인쇄 0** · 꼭짓점 주파수 · Nyquist 그림 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 조성 셋 — 입도 · BET 0 · 균열이 면적을 바꾼다고 저자가 인쇄 | ❌ |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | EIS 40 °C 한 온도 · `C` 0 | ❌ |
| **4단계** (20호) | 시간 영역 동일 검사 | 0 — 유지율은 25 °C · 0.1 C 다른 조건 | ❌ |
| 22호 줄 · 66 · 67 · 69호 경고 행 | 교정 조건을 값 옆에 | 구조 채널로 `θ` 를 떼지 않았다 · `x` 축 인쇄 0 | 해당 없음 |
| 52호 줄 | 누적 결손 ↔ Li 재고 | 액체 반쪽 · Li 과잉 | 해당 없음 |

### ★ 곱 안의 관찰 — 저자가 `A·j₀` 을 문장으로 인쇄하고 `j₀` 끝을 가정으로 고른다 (`[해석]`)

`[인쇄]` "When the particle fracture can simply enhance the interfacial area, the interfacial resistance should not be raised. The enhancement of the interfacial resistance as the experimental result can indicate
more complicated phenomena, which is thought to be the side reaction between the cathode surface and the electrolyte." — `R3 ∝ 1/(A_act·j₀)` 의 곱을 말로 적고, 균열 → A ↑ 전제 위에서 관측 R3 ↑(×10.6–34,
`[재현]` 표 2)를 j₀ ↓(Ni⁴⁺ 전해질 산화 · [3,4])로 닫았다. 그런데 같은 R3 ↑ 는 **A_act ↓ — 전기 고립으로 전하이동에 참여하는 면적이 준 것(`θ` ↓)** 으로도 나오고, 그 경우 용량 감쇠와 R3 증가가 한 원인에서
같이 온다. 저자는 그 경로를 R2 이름표로 먼저 뺐다 — `[인쇄]` "If R2 increased, a part of cathode particles would be electronically isolated. So, it implied that the cathode particle utilization was not
greatly influenced" — 그러나 ① 표 2 R2 는 ×2.6–3.0 올랐고 ② R2 배정 근거 [21](Ivers-Tiffée 연구실)과 같은 연구실의 51호가 그 호(P2C)를 **양극층 ‖ Al 집전체 계면**으로 정리했으며 ③ 완전 고립 입자는
호에서 빠진다(위 64호 절). ⇒ 16호 형("두 값을 다 인쇄해 놓고 조합을 안 만든다")의 **반대편** — 조합에 필요한 `C`(Q3)를 적합해 놓고 인쇄하지 않았다. `C ∝ A_act` 전제면 면적형 변화는 τ = R3·C3 를 보존하고
`j₀` 형은 τ 를 키운다 — 표 2 옆에 Q3 한 줄이 있었으면 1단계가 사이클 축(여섯 점 × 세 조성)에서 섰다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 세 조성 · 셀 수 0 · 오차 0 · 40 °C · 4.5 V 한 상태 · 전극 면적 정규화 0(`[재현]` ∅16 mm = 2.01 cm² 로 R3·A 6.6–29.8 → 227–316 Ω cm²) · 3전극 기준극 사양 미인쇄 — 판정 없음.
- 저자의 균열 → 면적 ↑ 도 측정이 아니다(단면 두 장 · 정량 0). 이 절은 "저자가 곱의 어느 끝을 무엇으로 골랐는가" 의 기록이다.

## ★ 처방의 쉰여섯 번째 적용 (2026-09-28, `assb` 73호 — 신품 · 무탄소 NCM-622 \| Li₆PS₅Cl · 차단 셀 두 종 EIS + T형 TLM · In/(InLi)ₓ 반쪽 율 시험) — **부분 적용, 1단계 `C` 미인쇄 · 처방 표 후보 줄 하나("두 차단 셀 교차 대입") · 동역학 곱은 비패러데이 가정으로 측정 밖, 들어오는 것은 수송 곱과 합**

`raw/papers/minnmann2021_charge-transport-bottlenecks-tlm-ncm622-lpscl.md` (Minnmann · Quillman · Burkhardt · Richter · Janek 2021, *J. Electrochem. Soc.* 168, 040537 — 24호 ref 42 · 50호 SI 4 · 56호 ref 27 · 02호 ref 22, **3차 묶음 파일 35**).
이온 차단(SS \| 복합체 \| SS) · 전자 차단(In/(InLi)ₓ \| LPSCl \| 복합체 \| LPSCl \| In/(InLi)ₓ) · 0 % SoC · 7 MHz–50 mHz · 실온 · ≈40 MPa · 식 1(Siroma 2015 "open-open") · 인쇄 적합값은 42 vol% 한 쌍(`R_el` 107 · `R_ion` 360 Ω)뿐 · SI 미수령.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 42 vol% 한 쌍 `R_el` · `R_ion` 인쇄 · `CPE_el` · `CPE_int` 는 회로에 있으나 **값 0** · 조성별 `R` 은 σ 로만(두께 인쇄 한 개) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | SE 입도 쌍(coarse ↔ fine — 25호 "SE 입도 쌍" 줄의 형태) · BET 0 · 분포 SI · 캡션 "improved contact" 는 측정 0 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 실온 한 점 · `C` 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 조건 | 율 · 전류밀도 시험과 EIS σ 를 "direct correlation" 으로 — 제조 압력 같음(380 MPa) · 측정 압력 같음(≈40 MPa) · **두께 다름**(EIS 470 µm ↔ 반쪽 셀 `[재현]` ≈55 µm) · 시편 다름 · 조성 공통 셋 · 셀 둘 · 전압 창 미인쇄 | ⚠ 부분 — 정량 대조(옴 강하 ↔ 용량) 0 |
| 수송 곱 줄(24 · 54 · 55 · 57호) | `σ_eff` 를 보고 · `ε` 를 적는다 | σ_eff 인쇄 ✅ · ε = 14 % 가정(도출 SI) · τ² 규약 `[재현]` 확정 | ✅ σ · ⚠ 분할은 가정 |
| 45호 · 48호 줄 | 한 스펙트럼의 적합 품질로 호 배정을 정하지 않는다 | `[재현]` 이온 차단 한 스펙트럼은 두 배정 다 맞춘다 — 다른 셀이 가른다 | **후보 줄**(처방 표) |
| 50호 "면적 정규화 규약" | 계면 항의 면적 규약을 값 옆에 | `z_int` 차원 인쇄가 식과 반대(D10) · 면적 규약 0 · `C` 0 | 해당 — 규약 미인쇄 |
| 51호 "`C` 의 자리" | `C` 가 저항과 같은 계면인가 | `CPE_el`(입자 간 전자 계면) · `CPE_int`(CAM \| SE) — 다른 계면 둘 · 값 0 | 기록 |

### ★ 곱 안의 관찰 — 동역학 곱은 가정으로 측정 밖에 두고, 전자 쪽 접촉 저항은 수송 곱으로 들어간다 (`[해석]`)

`[인쇄]` "non-faradaic behavior is assumed for the interface, as fully lithiated NCM-622 (0 % SoC) exhibits a comparably high charge transfer resistance, which is caused by diffusion limitations inside the CAM" — 계면을 `CPE_int`(= 면적 × 비용량)로만 두어 `A·j₀` 을 **측정 밖**에 둔다. 들어오는 것은 수송 곱(`σ₀·ε/τ²`)과 합(분리막 · In 계면 · 입자 간 전자 계면)이다. `[재현]` 42 vol% `R_el` 107 Ω 중 ≈76 %(`r_el,2` ≈81.5 Ω)가 입자 간 전자 계면("interfacial charge transfer") 몫 — **점 접촉 · 전류 협착이 `τ²_el` 로 들어간다**는 [[assb-tortuosity-factor-effective-conductivity-split]] 명제의 수 한 개(고주파 절편이 7 MHz 에서 닫혔다는 가정 위). 그리고 그 몫을 레일 밖 직렬 접촉으로 읽는 50호식 처리는 같은 스펙트럼을 똑같이 맞추고, 다른 셀(전자 차단 저주파 호 폭)에서만 틀린다 — 후보 줄의 근거.

### ⚠ 이것이 곱을 푼 것은 아니다

- 교차 대입은 **우리 `[재현]`**(판독 ±1–5 Ω · 한 조성 · 전자 차단 호 50 mHz 미폐합 · 고주파 절편 폐합 가정)이고 저자 진단이 아니다 — 카드의 Q4 반 칸 규칙(논문 명제 + 저자가 돌린 진단)에 들지 않는다.
- 신품 · 0 % SoC 만 — 열화 축 0. SE 입도 쌍은 면적 대조군의 형태지만 면적(BET) · `C` 가 없어 2단계가 서지 않는다.

## ★ 처방의 쉰일곱 번째 적용 (2026-09-28, `assb` 74호 — 액체 반쪽(Li 금속 · LP-40) · NMC111 판 · 응집체 · operando XRD · 급랭 STXM · PITT · EIS · Fokker–Planck 역문제 · ASSB 아님) — **적용 불가(1단계 `C` 미인쇄) · 처방 표 후보 줄 하나("SOC 축 신품 `j₀(x)` 기준선") · 측정량이 처음부터 곱(`i₀·S/C`)**

`raw/papers/park2021_fictitious-phase-separation-electro-autocatalysis-layered-oxides.md` (Park · Zhao · Kang · … · Bazant · Chueh 2021, *Nat. Mater.* 20, 991 — 24호 ref 51 · SI ref 12, **3차 묶음 파일 36**).
EIS(코인 · C/20 충전 → 10 h 휴지 · 10 mV · 1 mHz · 셀 수 · 온도 미인쇄) · PITT(코인 · 둘째 사이클 충전) · XRD 역문제(파우치) — 전부 액체 · 신품 · 사이클 2 · 3 · 10 번째.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS `R_interface` → `j₀`(식 S61)만 · 회로에 CPE 둘(S21) · **`C` 값 0** · SOC 점 열(Li 0.95 → 0.50) | ❌ (SOC 축 `R` 만) |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 판 ↔ 응집체 — 저자가 `j₀` ×2–3 차를 면적으로 배정("smaller non-basal plane surface area exposed in the platelet geometry") · BET 0 | ❌ (정성) |
| **3단계** (19호) | `Ea` · `C` 상한 | 온도 축 0 · `C` 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 조건 | PITT(시간) ↔ EIS(주파수) — 같은 응집체 · 코인 · 둘째 사이클 충전 · 셀 수 0 · `[재현]` PITT 가 EIS 의 1/2.8–1/5.9(Li 0.50 → 0.95) — 모양 같고 크기 다름 | ⚠ 부분 — 정량 대조 0 |
| 63호 SOC 축 1단계 | 한 충전 안 SOC 점마다 `R` · `C` | `R(x)` ≈1/100(Li 0.95 → 0.65 · `j₀` ×97–100) · `C(x)` 0 | 입력 절반 — **신품 기준선의 첫 표본** |
| 64호 사이클 축 · 가역 SOC 분 | 같은 SOC · 충 ↔ 방 · 사이클 | 충전만 · 사이클 축 0 | ❌ |
| 50호 "면적 정규화 규약" | `j₀` 옆에 면적 규약 | 용량(h⁻¹) · 질량(mA g⁻¹) 규격화 — 면적 규약 없음 → 24호가 자기 면적(SA)으로 바꿈 | 해당 — 규약은 인쇄 · 면적 아님 |
| 53호 "전류 진폭(선형 ↔ 로그)" | 직렬 옴 ↔ 전하이동을 전류–과전압 모양으로 | Fig. 4d · S3c · d — 옴 자촉매(직선) ↔ BV 자촉매(지수) · 원전 판정 BV 우세("does not entirely exclude other possible interfacial contributions") | ✅ 형태 — 같은 판별의 인쇄 표본 |

### ★ 곱 안의 관찰 — 측정량이 곱이고, 원전은 `x` 의존을 고유 쪽에 배정한다 (`[해석]`)

`[인쇄]` 식 S60 `j0,PITT = i0 S/C` · 식 S61 `j0 = RT/(F R_interface)` → 용량 규격화 · 식 S22 "the exchange current above j0(c) is normalized by total capacity … should be converted to a quantity normalized by area according to
Eq. S10". 원전은 `x` 의존을 전이상태 `(1 − c)ˢ`(고유 `i₀`)에 배정하고 면적 `S(x)` 가 SOC 로 변하는지는 묻지 않는다(액체 — 젖은 면적 일정의 암묵 가정). 형상 차(판 ↔ 응집체 ×2–3)는 면적으로 배정했다(BET 0).
⇒ 63호 SOC 축 1단계의 "저항형" 은 신품 액체 NMC111 에서 **열화 · 접촉 변화 없이** 생긴다(`j₀` 가 ×100, `R` 은 ≈1/100) — 기구 판정 전에 신품 기준선을 뺀다(후보 줄). ASSB 에서는 64호가 `S(x)` 의 가역 몫(4.6 V 면적형)을 보였으니
SOC 축 `R(x)` 는 두 인자(`i₀(x)` · `S(x)`)의 곱이고 `C(x)` 없이는 못 가른다. 그리고 조성 의존 **옴 접촉 저항**(Fig. 4d "surface layers or electrical contacts")도 같은 모집단 서명(입자 간 이봉)을 낸다 — 모집단 관측은
`j₀(x)` 와 `R_c(x)` 를 한 칸에 두고, 가르는 것은 53호 줄의 전류–과전압 모양이다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 신품 기준선은 액체 NMC111 한 물질(+ 조성 셋의 EIS)의 것이다 — ASSB 계면의 `j₀(x)` 와 같다는 근거는 없다(이 위키에 ASSB `j₀(x)` 0).
- `C(x)` 가 인쇄되지 않아 원전 자료로는 `S(x)` 일정 가정을 검사할 수 없다. 후보 줄의 격상 여부는 결정하지 않는다(→ 2026-11-17 §3-b (루): 정식 줄).

## ★ 처방의 쉰여덟 번째 적용 (2026-09-28, `assb` 75호 — 모형(GeoDict 확률 미세구조 + DNS + 균질 1D 전기화학) · NMC622 \| β-Li₃PS₄ · 방전만 · 실험 0) — **적용 불가(`R` · `C` 측정 0) · 처방 표 새 줄 없음 · 균질 모형에서 면적과 속도상수는 정확한 곱**

`raw/papers/naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map.md` (Naik · Vishnugopi · Mukherjee 2022, *ACS AMI* 14, 29754 — 24호 ref 54, **3차 묶음 파일 37**).
세 저항(동역학 · 이온 · 전자) 순위로 "kinetics ↔ transport" 영역 지도를 그린 모형 편 — 동역학 쪽 손잡이는 DNS 활성 면적 `a_s` 하나(`k` 2.57×10⁻¹¹ 출처 0 · `c_e` 미인쇄 · 둘 다 고정).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 모형에 이중층 0 · `R` 은 계산값(식 11–16) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | `a_s` 를 DNS 로 계산해 **입력으로 고정** | ❌(입력) |
| **3단계** (19호) | `Ea` · `C` 상한 | 298.15 K 한 점 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 조건 | 모형 시간 궤적(S3)뿐 | ❌ |
| 37호 줄(`A_eff ↔ k` 항등) | 면적 손잡이의 짝을 흔들었나 | `a_s·k·√c_e` 정확한 곱 · `a_s` 만 | 해당 — 균질판 표본 |
| 57호 줄(한 손잡이 두 곱) | 한 손잡이가 몇 인자에 들어가나 | CBD → `a_s` ↓ · τ ↑ · σ_eff ↑ (`j₀` 쪽 — 탄소 · SE 분해 — 는 "future study" 로 선언적 제외) | 해당 — 모형 표본 |
| 63 · 74호(SOC 축 · 신품 `j₀(x)` 기준선 — 후보 줄) | SOC 점마다 `R` · `C` · 신품 기준선 | √ 꼴 `i₀(θ)` ×2.19(θ 0.65 → 0.95) · `C` 0 | 입력 0 — 모형 기본값(74호 실측 ×100 과 두 자릿수 차) |

### ★ 곱 안의 관찰 — 균질 모형에서 접촉 면적과 계면 속도상수는 한 숫자다 (`[해석]`)

`[재현]` 식 5 · 6 · 10 → `j = a_s·F·k·√c_e·√(c_s(c_max − c_s))·2sinh(Fη/2RT)` — `a_s` ×2 ≡ `k` ×2 ≡ `c_e` ×4(고체 확산 경계조건이 `a_s` 를 따로 쓰지 않는 한 — 미인쇄). 이 편이 "point contacts or singularities" 로 부른 효과는 같은 모형에서 "`k` 가 작다" 로도 나온다 — 이름은 입력 쪽 배정이다. 서론이 기구로 든 접촉 손실(부피 변화 · refs 43 · 45–48)을 이 부류 모형에 넣으면 계면층(`k` ↓)과 **입력 단계에서 이미 합쳐진다**. 그리고 판정 도구(식 12 두께 단순 평균)가 국소화와 `R_kin` 을 음으로 묶어(`[재현]` 표 `R_kin` 아홉 값의 함축 `i₀` ×4,200) "동역학 ↔ 수송" 분할 자체가 반응 분포에 기댄다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 모형 편이다 — 곱을 가를 측정 채널(`C` · 면적 대조군 · 온도)이 없다. 위 관찰은 모형 구조의 성질이고 실측이 아니다.
- 함축 `i₀` 흩어짐의 원인(시간 기준 · 국소화 · θ → 1 소멸)은 지면으로 가르지 못했다.

## ★ 처방의 쉰아홉 번째 적용 (2026-09-29, `assb` 76호 — 실험(operando 광학 · 율 · σ) + 2D 해상 모형 · 흑연 \| Li₆PS₅Cl 복합 음극 · Li 금속 반쪽 · 양극 아님) — **적용 불가(계면 `R` · `C` 측정 0) · 처방 표 새 줄 없음 · 옴 지배 영역에서는 곱이 깊이 분포에 거의 안 찍힌다**

`raw/papers/davis2021_operando-microscopy-graphite-lpscl-composite-current-focusing.md` (Davis · Goel · Liao · Main · Kazyak · Lee · Thornton · Dasgupta 2021, *ACS Energy Lett.* 6, 2993 — 24호 ref 39 · 75호 [56], **3차 묶음 파일 38**).
두께 방향 · 영역 안 두 구배를 operando 광학으로 보고, 영상 미세구조 2D 모형(COMSOL · 문헌 파라미터 · 적합 0)으로 SE 옴 · 흑연 고체 확산에 배정한 편 — 계면 쪽 손잡이(영상 경계 · `i₀,ref` 232 A m⁻² 액체 문헌 값)는 둘 다 고정.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 는 차단 대칭 셀 TLM 의 σ_ion 뿐 · 계면 `R` · 이중층 `C` 0 · 모형 이중층 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 모형 계면 = 광학 영상의 2D 경계(입력) · 조성 스윕은 면적을 바꾸지만 대조군이 아니다 | ❌(입력) |
| **3단계** (19호) | `Ea` · `C` 상한 | S1 RT · 60 °C 두 점 — 수송 σ 뿐(`[재현]` ≈34–42 kJ mol⁻¹ · RT 25 °C 가정) · 계면 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 조건 | operando 영상 = 같은 셀의 시간 궤적 — 그러나 계면 양이 아니라 SOC 무늬 | ❌(채널은 있으나 곱의 인자가 아님) |
| 37호 줄(`A_eff ↔ k` 항등) | 면적 손잡이의 짝을 흔들었나 | 해상 모형 — 영상 경계 × `i₀,ref` **둘 다 고정** · 흔든 것 0 | 해당 — 해상판 표본 |
| 57호 줄(한 손잡이 두 곱) | 한 손잡이가 몇 인자에 들어가나 | 흑연 분율 한 손잡이 → SE 연결(τ) · 영역 크기(확산 길이) · 계면 길이 · 두께(같은 적재) 넷 · 수축부 넓히기(S14) → τ −28 % + 경계 모양 | 해당 — 실험 · 모형 표본 |
| 63 · 74호(SOC 축 · 신품 `j₀(x)` 기준선 — 후보 줄) | SOC 점마다 `R` · `C` · 신품 기준선 | √ 꼴 `i₀(x)`(흑연 모형 기본값) · 측정 0 | 입력 0 — 흑연판 표본 |

### ★ 곱 안의 관찰 — 곱 축퇴에는 영역 조건이 있다 (`[해석]`)

해상 모형에서 계면 반응은 영상 경계 위 국소 BV 라 균질 모형(75호 `a_s·k·√c_e`)처럼 면적이 한 숫자로 묶이지는 않지만, 선형 영역에서 전 전류 = ∮ `i₀`·f(η) dl 이라 출력은 **(계면 길이 × `i₀,ref`)** 로 모인다. 그리고 이 편 파라미터에서는 `[재현]` Wagner 형 비 `Wa = (R_ct/aL)/(L/κ_eff)` ≈0.008–0.1(x 0.5–0.99) — **옴 지배라 깊이 분포가 그 곱 자체에 둔감하다.** 곧 옴 지배 영역에서는 부분 접촉 손실(면적 ↓)도 계면층(`j₀` ↓)도 깊이 · SOC 분포로는 거의 보이지 않고, 곱이 깊이 무늬에 찍히는 것은 Wa ≳1 에서다. 둘째로, 2D 영상 경계는 3D 접촉 면적의 대리일 뿐이고 "접촉" 의 척도(점 접촉 · 틈)는 광학 판독 격자(≈0.2–0.35 µm/px 래스터) 아래다 — 이 채널로 면적 인자를 잴 수 없다.

### ⚠ 이것이 곱을 푼 것은 아니다

- Wa 는 인쇄 파라미터(액체 문헌 `i₀,ref` · 영상 계면 길이 판독 12–15 · τ 정의 두 가지)로 만든 `[재현]` 범위다 — 모형의 성질이지 실측 셀의 영역이 아니다. `[해석]` Wa 는 κ_eff 에 비례하므로 실측 κ_eff(모형의 1/5–1/9.5 — 76호 D11)로는 더 작아지는 쪽이지만, 실제 흑연–황화물 계면 `j₀` 는 이 편이 재지 않았다(양극–황화물 유효 `j₀` 는 16 · 50호에 있다).
- 흑연 음극 · 리튬화 · 60 °C 한 계 — 양극 곱으로 옮길 수치는 없다.

## ★ 처방의 예순 번째 적용 (2026-09-29, `assb` 77호 — 모형(LIGGGHTS DEM + 입자 그래프) + 실험(첫 사이클 열 셀) · LZO-NMC532 \| 75Li₂S–25P₂S₅ · CNF 5 wt% · In 박 · 신품) — **적용 불가(계면 `R` · `C` 측정 0) · 처방 표 새 줄 없음 · 이진 연결 `θ` 는 면적 노브의 0 차 극한이고, 용량 대조의 닻이 `η·Q_material` 을 품는다**

`raw/papers/shi2020_particle-size-ratio-cathode-utilization-assb.md` (Shi · Tu · Tian · Xiao · Miara · Kononova · Ceder 2020, *Adv. Energy Mater.* 10, 1902881 — 25호 ref 14 · 24호 ref 53 · 57호 ref 28 · 73호 [28] · 75호 [54] · 76호 [26], **3차 묶음 파일 39**).
정적 DEM 연결(λ · f_CAM 설계 지도)을 첫 방전 열 셀과 대조한 편 — 계면 쪽 손잡이(접촉 면적 · `j₀`)는 둘 다 모형에 없다.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 임피던스는 SE 펠릿 σ(In 차단)뿐 · 복합체 EIS 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 모형에 면적 없음(이진 연결) · λ 스윕은 면적을 바꾸지만 재지 않는다 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 온도 미인쇄 · 한 온도 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 조건 | 첫 사이클만 · 휴지 0 | ❌ |
| 37호 줄(`A_eff ↔ k` 항등) | 면적 손잡이의 짝을 흔들었나 | 면적 · `k` 둘 다 모형 밖 — 이진 연결만 | 해당 — 0 차 극한 표본 |
| 57호 줄(한 손잡이 두 곱) | 한 손잡이가 몇 인자에 들어가나 | λ(SE 분쇄) 한 손잡이 → 연결 θ · SE σ(`[인쇄]` 표 S3 0.32 → 0.14 mS cm⁻¹) · 접촉 수 · 경로 폭 · (CAM 쪽이면) 입자 안 확산 거리 | 해당 — 실험 · 모형 표본 |
| 65호 첫 충전 상한(후보 → 정식 — §3-b (저) 2026-11-17) | 첫 충전 ↔ 첫 방전으로 통째 고립 몫에 상한 | `[도표]` 두 저 λ 셀에서 모형 θ < 첫 충전 비(0.56 < 0.71 · 0.48 < 0.64) | 해당 — 방법 원전에 대한 부정 시험(넷째 표본) |

### ★ 곱 안의 관찰 — 이진 연결은 면적 노브의 0 차 극한이고, 닻이 곱을 숨긴다 (`[해석]`)

이 편 `θ` 는 입자당 경로 ≥1 이면 부피 전부를 활성으로 센다 — **부분 접촉 손실(면적 ↓ · 연결 유지)은 0 으로 보이고 마지막 접촉이 끊길 때만 계단이 된다**(14호 "문턱형" 사상과 같은 모양). 곱 `A_eff·j₀` 의 `A_eff` 는 이 척도에서 {0, 1} 두 값뿐이다. 둘째로, 용량 대조 `Q_model = θ × 155` 의 155 는 실험 최대값이라 **최선 셀의 `η·Q_material`** 을 품는다 — 저 θ 셀에서 `η` 가 따로 커지면(CE · CV 몫 · 평탄 소실) 대조는 `θ` 와 `η` 의 곱으로만 맞고, 방전 하나로는 두 인자가 안 갈린다(첫 충전 비가 모형 θ 를 넘는 두 셀이 그 흔적). `[인쇄]` 면적은 "requires modeling of the plastic deformation of LPS particles" — 향후 과제로 모형 밖.

### ⚠ 이것이 곱을 푼 것은 아니다

- 계면 채널(`R` · `C`) 0 · 조건당 셀 1 · 방전 하나 · 휴지 0 — 곱의 어느 인자도 따로 재지 않았다. 처방 표 새 줄 없음.
- 첫 충전 상한 위반은 `[도표]` 판독 · 기준 셀 하나 위의 검사다(부반응 치우침은 위반을 약하게 하지 않는 방향 — `[해석]`).

## ★ 처방의 예순한 번째 적용 (2026-09-29, `assb` 78호 — 액체 풀셀(흑연 \| NMC111 · Swagelok · LP57) · 1C/1C 노화 · 2전극 EIS · 반쪽 재조립 율 · PGAA · 사후 XRD · ASSB 아님) — **적용 불가(`R` · `C` 적합 0) · 처방 표 새 줄 없음 · 저자가 "LAM 또는 저항" 을 인쇄하고 한 기구(용출)만 지워 저항으로 닫는다**

`raw/papers/buchberger2015_graphite-nmc111-aging-xrd-ca-li-loss-pgaa-impedance.md` (Buchberger · Seidlmayer · … · Gasteiger 2015, *J. Electrochem. Soc.* 162, A2737 — 24호 ref 26 · SI ref 4, **3차 묶음 파일 40**).
저항 성장의 증거는 셋이다 — 풀셀 Nyquist(25 °C · 방전 상태 · 형성 뒤 ↔ 끝) · 해체 전극의 반쪽 율 시험 · 마지막 사이클 충전의 정전압 몫(4.6 V 셀 ≈62 %, 그림 8). 저항을 바로 보인 것은 Nyquist 하나다.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 2전극 원형 둘 — 등가회로 적합 · 값 · `C` 0 · `[도표]` 극소 Re 초기 ≈27 · 4.2 V/60 ≈28 · 4.2 V/25 ≈44 · 4.6 V ≥235 Ω·cm²(면적 기준 미인쇄) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적 · BET · 단면 0 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 25 °C 한 점(60 °C 셀도 25 °C 로 잼) | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 같은 셀 형성 뒤 ↔ 끝 두 점 | ⚠ 두 시점 |
| 18호 판례("A 또는 B" 를 같은 지면 표로 가름) | 저자가 남긴 or 을 가르나 | `[인쇄]` "indicating either a substantial loss of active material or substantially increased impedance" → PGAA(TM 용출 ≤0.77 mol%)로 **용출 LAM 만** 지움 | ❌ 제거 논증 하나 |
| 17호 항(상대극 오염) | 2전극이면 상대극 몫 | 풀셀 EIS · 반쪽 율(10C 까지) 모두 2전극 | 해당 — 미분리 |
| 72호 정성 메모(한 사건 두 노브) | 한 기구가 면적과 `j₀` 에 함께 들어가나 | 저자 후보 "surface structural changes which would not be detectable in our XRD" → R_ct · R_film 에만 배정 | 해당 — 같은 모양 |

### ★ 곱 안의 관찰 — 액체 반쪽의 "either … or" 는 곱 축퇴 문장이다 (`[해석]`)

유한 율 용량 = f(활성 물질 양 · 계면 저항) — 반쪽 0.1 C 방전 86 · 71 ↔ 153 mAh g⁻¹ 은 LAM 으로 읽으면 44–54 %, 저항으로 읽으면 0 % 다. 저자 후보인 **전기 절연 표면층**(구조 변화)은 한 사건이 활성 면적(`A_eff` ↓ — LAM 쪽)과
막 · 전하이동 저항(`j₀` 쪽)을 함께 움직이는 자리라, 용출 LAM 을 지워도 곱의 어느 인자인지는 안 정해진다. 원형 둘은 문헌 배정(ref 50 — "generally attributed to surface film and charge transfer resistances")으로 이름만 붙었다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 계면 채널(`R` · `C`) 적합 0 · 전극 분해는 재조립 율 시험뿐(4.2 V · 60 °C → 흑연 · 4.6 V → 둘 다) · 저속(≪0.1 C) · 정전압 끝 용량 0. 처방 표 새 줄 없음.
- 같은 강좌의 셀 안 전극 분해 도구(47호 금선 미세 기준극)는 이 편 이듬해에 나왔다 — 이 편에는 형성 한 번의 Li 기준극뿐이다.

## ★ 처방의 예순두 번째 적용 (2026-09-29, `assb` 79호 — 액체 Li 반쪽 · 두꺼운 NMC811 캐스트 필름 · operando 방사형 깊이 회절 · 신품 · ASSB 아님) — **적용 불가(`R` · `C` 0) · 처방 표 새 줄 없음 · 겉보기 용량 부족이 곱 밖의 `η(z)` 인 표본**

`raw/papers/li2020_synchrotron-operando-depth-profiling-soc-gradients-thick-nmc811.md` (Li Z. · Yin · Mattei · … · Khalifah 2020, *Chem. Mater.* 32, 6358 — 24호 ref 34 · SI ref 14, **3차 묶음 파일 41**).
계면 채널(EIS · 저항) 측정이 없다 — 관측은 깊이별 격자와 2전극 전압 · 전하뿐이다.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0 · 계면 값 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적 · BET 0 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 온도 미인쇄 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 같은 셀 operando 깊이 · 시간 분해 — 그러나 곱의 인자가 아니라 SOC | ⚠ 다른 축 |
| 17호 항(상대극 오염) | 2전극이면 상대극 몫 | Li 금속 2전극 · 1C 10 mA cm⁻²(`[재현]`) | 해당 — 미분리 |
| "SOC 추종 상 분율" 줄(22호) · 그 경고 행(66호 교정 조건) | 상 분율을 `θ` 로 셀 때 | 두 상은 기하 혼합 · 비 고정 · 분율 미보고 · 평균 순서로 0.2 | ⚠ 경고 쪽 — 상별 SOC 먼저 · 분율 보고 |

### ★ 곱 밖의 관찰 — 연결된 전극의 겉보기 용량 부족은 `η(z)` 다 (`[해석]`)

C/3 방전이 명목의 21–27 % 인데 뒤층까지 연결돼 있고(역방향 계속 반응 · 여러 주기 드리프트) CV · 역방향 · 시간으로 돌아온다 — 곱(`A_eff · ε_p / R_s`)의 어느 인자도 아니다. 두꺼운 전극에서 용량 채널 하나로 `ε_p`(`LAM_PE`)를 읽으면 이 몫이 섞인다(보류 (러) 경고 쪽).

### ⚠ 이것이 곱을 푼 것은 아니다

- 계면 채널 0 · 처방 표 새 줄 없음. 이 편이 주는 것은 "SOC 추종 상 분율" 줄 경고 행에 붙일 조건(평균 순서 · 비 고정 · 기하 혼합)이다.

## ★ 처방의 예순세 번째 적용 (2026-09-29, `assb` 80호 — 액체 NCM523/흑연 CR2032 코인셀 여덟 구성 · in situ EDXRD 프로필로메트리 · 형성 뒤 한 번 충전 → 휴지 · 신품 · ASSB 아님) — **적용 불가(`R` · `C` 0) · 처방 표 새 줄 없음 · 측면 `η(r)` 이 1D 적합에서 기하 면적 인자로 곱 옆에 붙는 표본**

`raw/papers/okasinski2020_edxrd-profiling-coin-cell-uneven-compression-lateral-gradients.md` (Okasinski · Shkrob · Chuang · Rodrigues · Raj · Dees · Abraham 2020, *PCCP* 22, 21977 — 24호 ref 36 · SI ref 16, **3차 묶음 파일 42**).
계면 채널(EIS · 저항) 측정이 없다 — 관측은 측면 × 깊이 상 분율 · 전극 경계(기하)와 2전극 충전 전하뿐이다.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0 · 계면 값 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적 · BET 0 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 30 °C 한 점 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 같은 셀 in situ 공간 분해(측면 × 깊이) — 그러나 곱의 인자가 아니라 상 분율 · 기하 | ⚠ 다른 축 |
| 17호 항(상대극 오염) | 2전극이면 상대극 몫 | 흑연 ‖ NCM523 2전극 — 측면 지연은 음극 관측 · 셀 전압 분해 0 | 해당 — 미분리 |
| "SOC 추종 상 분율" 줄(22호) · 그 경고 행(66호 교정 조건) | 상 분율을 `θ` 로 셀 때 | 흑연 상 분율은 교정 불필요 · 양극 x̌ 는 시그모이드(α 오기 쪽 — 66호로 판정) | ⚠ 경고 쪽 — 교정 계수를 독립 자료로 검사 |

### ★ 곱 옆의 관찰 — 측면 불균일은 1D 적합에서 기하 면적 인자다 (`[해석]`)

측면 균일(1D) 모형으로 측면 불균일 셀을 적합하면, 가장자리 띠의 덜 쓰인 몫이 **기하 면적 인자**로 곱(`A_eff · ε_p / R_s`)이나 겉보기 용량(`ε_p`)에 흡수된다 — 80호 코인셀 ≈0.95C 에서 가장자리 띠는 면적 50 % · Δu₀ 0.08–0.30 · `[재현]` 면적 평균이 중앙보다 절대 x 로 5–8 % 낮다(0.611 ↔ 0.644 · 0.779 ↔ 0.847). 흑연(다상)에서는 휴지로도 안 풀려, 연결된 부분 이용이 한 시점 관측에서 `θ` 처럼 보인다. 곱의 어느 인자로 들어갈지는 적합 설계가 정한다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 계면 채널 0 · 처방 표 새 줄 없음. 이 편이 주는 것은 입력 점검에 붙일 조건 하나(측면 축 — 한 기둥 · 1D 관측이면 측면 윤곽 · 게이지 대표성을 값 옆에)와 경고 행의 교정 계수 검사 표본(α 오기 쪽)이다.

## ★ 처방의 예순네 번째 적용 (2026-09-29, `assb` 81호 — 종설 · 1차 측정 0 · 압력 세 단계(제조 · 조립 · 운전) · 참고문헌 171) — **적용 불가(1차 자료 0) · 처방 표 새 줄 없음 · 접촉 역학 식이 압력을 곱의 면적 인자에만 걸고 힘 지수가 그 가정의 검사라는 인쇄**

`raw/papers/xu2024_pressure-effects-countermeasures-ssb-review.md` (Xu · Yang · Li 2024, *Adv. Energy Mater.* 14, 2303539 — 8호 · 25호 · 33호 지목, **3차 묶음 파일 43**).
재수록 그림은 판독만 했고 판정 입력으로 쓰지 않는다(71호 절의 지시와 같다).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 재수록 Fig. 5a(Krauskopf — `R_int` · 계면 용량을 힘의 함수로) 한 장 · 값 인쇄 0 | ❌(재수록 · 판독 대상 아님) |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 접촉 면적은 모형(식 (4)(5) · Fig. 5d,e)과 Sakka CT(= 39호) 재인용뿐 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 0 | ❌ |

### ★ 곱 안의 관찰 — 접촉 역학 식은 압력을 곱의 면적 인자에만 건다 (`[해석]`)

이 편이 인쇄한 식 (4) `R_int = ASR/A_T = α·ASR/A_c`(면적 × 고유 ASR — 우리 곱 `A_eff·j₀` 의 저항 판)와 식 (5) `F = A_T·H_Li`(소성 접촉), 식 (11)–(13)(Holm 수축 · Hertz)에서 `R_int ∝ F^−1/2`(소성) · `F^−1/3`(탄성) ·
`F^−1`(피막 — "If a film … the proportionality reaches F−1")이다 — **압력은 `A` 만 움직이고 ASR 은 그대로라는 가정**이 깔려 있고, 힘 지수가 그 가정의 **검사**다. 우리 쪽 번역: 압력 스윕에서
`d log R / d log F` 가 −1/2 · −1/3 · −1 중 어디에 앉는지가 "면적 쪽이 움직였는가" 의 한 표지가 될 수 있다 — **후보 메모**이고 처방 표 줄로 올리지 않는다(보류 (차) 약한 근거 — 결정 안 함 → 2026-11-17 일괄: (차) 실행 권고 · 사용자 승인 대기 → 2026-11-24 승인).

### ⚠ 이것이 곱을 푼 것은 아니다

- 이유 셋: (i) 이 편 자신이 소성 경우를 −1/3 으로 **오기**하고(81호 D12), Zhang X. [8] 은 −1 을 주장한다 — 지수가 한 지면 안에서 다툰다; (ii) 재수록 Fig. 5b 에서 실험이 이론 띠(`H_Li` 2–8 MPa) **아래**에 있고
  (`[도표]` ≈1/2–1/3) 점들을 이은 선이 원점을 지나지 않는다 — 지수가 기구를 깨끗이 가르지 않는 표본; (iii) 전부 Li\|SE(연성)이고 양극(경질 · 탄성 −1/3)의 `R(P)` 는 0.
- 이 편은 식을 옮겼을 뿐 어느 데이터에도 지수를 맞추지 않았다. 그리고 양극 쪽 유일한 재가압 재수록(4호 = [81])은 LF · HF 를 "불변" 으로 옮겨(81호 D1) D5(채널별 신고)의 반례가 된다 — [[assb-pressure-reapplication-separation-test]] 81호 절.

## ★ 처방의 예순다섯 번째 적용 (2026-09-29, `assb` 82호 — 실험 + 모형 · 신품 · 시판 Li₆PS₅Cl 네 입도 × NCM811 70 : 30 · 무탄소 · 차단 대칭 셀 AC TLM + DC · GeoDict) — **적용 불가(면적 채널의 측정 입력 0 — `CPE_int` 값 미인쇄 · BET 0) · 처방 표 새 줄 없음 · 한 실험 손잡이(SE 입도)가 곱의 면적 인자(모형 ×8.6)와 수송(측정 ×1.54)을 함께 움직인다**

`raw/papers/schlautmann2023_lpscl-particle-size-distribution-composite-transport.md` (Schlautmann · … · Bielefeld · Zeier 2023, *Adv. Energy Mater.* 13, 2302309 — 25호 후속 ★★★ 지목 · **3차 묶음 파일 44**).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | TLM 에 `CPE_int`(비패러데이 계면 용량 — 면적 채널 후보) · `CPE_el,int` 를 넣어 적합 · **값 인쇄 0** | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 계면 면적은 모형(S22 · 입력 PSD ≠ 측정) · BET 0 — 25호 줄 "SE 입도 쌍 + 분말 BET" 의 네 수준판이 될 수 있었으나 BET 가 없다 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | SE 단독 `Ea`(S3 — 벌크)뿐 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | DC 분극(같은 대칭 셀 — 수송만) | ❌(층: 수송 채널 AC ↔ DC) |

### ★ 곱 안의 관찰 — 한 손잡이가 면적 인자와 수송을 함께 움직인다 (`[해석]`)

SE 입도가 (모형) 계면 면적 ×8.6 · 피복 φ 0.24 → 0.03 · (측정) σ_ion,eff ×1.54 · void ×1.7 을 같이 움직이고, 저자는 용량을 "균형 수송" 과 "계면 면적" 두 쪽에 동시에 귀속한다. 우리 곱 `A_eff·j₀` 로 번역하면 **면적 노브와 수송 노브가 한 실험 손잡이에 묶인 표본**이다 — forward 에서 "SE 입도" 를 면적 노브로만 쓰면 σ_eff 변화가 빠진다(보류 (차) 약한 근거). `[재현]` 크기로는 수송 옴 강하가 1C 전압 간격의 ≤1/12 이라 곱(면적 × `j₀`) 쪽 몫이 클 여지가 있으나, 반응 분포 · 입자 안 확산과 가르지 못한다. `CPE_int` 값이 인쇄됐다면 1단계의 `C` 가 네 수준에서 섰을 것이다 — **후보 메모**, 처방 줄 아님.

### ⚠ 이것이 곱을 푼 것은 아니다

- 이 편의 면적은 모형이고 입력 PSD 가 측정이 아니다(82호 D4 — span 을 µm 표준편차로) · 상 분율 표기 뒤바뀜(D3) — 면적 ×8.6 의 크기를 믿을 근거가 없다. `j₀` 쪽 측정(반쪽 셀 EIS · 분해 계면층)은 0.
- 25호 줄의 조건(SE 벌크 전도도 · 밀도가 같이 변하면 고주파 호가 교락)은 이 편에서 벌크 σ 만 만족(불변)하고 밀도(void 14.1 → 24.3 %)는 같이 변한다.

## ★ 처방의 예순여섯 번째 적용 (2026-09-29, `assb` 83호 — 순수 모형 · 3D 복합 양극 한 번 방전(COMSOL) + 2D 입계 CZM · SE E · σ 스윕) — **적용 불가(측정 0 · 면적 노브는 가정으로 고정 · `j₀` 미인쇄) · 처방 표 새 줄 없음 · 모형판 관찰: 수송 손잡이가 "Rct" 판독을 ×5.1 움직인다**

`raw/papers/jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm.md` (Jiao · … · Xu X. · Liu Y. 2023, *Energy Storage Mater.* 61, 102864 — 25호 SI ref 3 지목 · **3차 묶음 파일 45**).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 모의 EIS(1D · SE 50 µm)의 정규화 "Rct" · "Rs" 막대만 · `C` 0 · 회로 미인쇄 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적 = 구 표면(고정) · CAM\|SE 는 SI 가정 "(5) … perfect and couldn't be damaged" — 면적 손잡이를 흔들지 않았다 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 300 K 한 점 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 방전 곡선(3D · SE 30 µm) ↔ EIS(1D · SE 50 µm) — 다른 형상 | ❌ |

### ★ 곱 안의 관찰(모형판, `[해석]`) — 곱의 두 인자가 고정인데 "charge transfer" 판독이 움직인다

이 모형에서 `A_eff`(불파괴 구 표면)와 `j₀`(미인쇄 k_r)는 σ 스윕 내내 그대로다. 그런데 `[도표·화소]` Fig. 5d 정규화 "Rct" 가 σ 5×10⁻⁶ → 5×10⁻² 에서 **0.369 → 0.072(×5.1)** · "Rs" 0.247 → 0.018(×14)이고, 본문은 이것을 "lower the interfacial impendence" 로 읽는다.
EIS 의 계면 이름표가 수송(분포 반응)의 몫을 먹는 표본 — forward 에서 노브(면적 · `j₀` · 수송)마다 **어느 판독이 움직이는지**를 표로 적어야 한다는 쪽의 근거(보류 (차) 약). 16호 `R_CT · C_dl` 채널의 전제("R 은 계면")를 흔드는 모형 쪽 예이기도 하다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 측정 0 · "Rct" 추출 회로 · 정규화 기준 · 1D 모형 파라미터 미인쇄(83호 G9). 수치는 모형 출력이다.
- CAM\|SE 접촉 손실 자체가 가정으로 빠진 모형이다 — 곱의 `A_eff` 가 움직이는 경로가 없다.

## ★★ 처방의 예순일곱 번째 적용 (2026-09-29, `assb` 84호 — 신품 → 10 사이클 · NMC622 \| Li₆PS₅Cl \| Li 금속 · 네 구성(Li\|Li · Li\|In · NMC\|Li · NMC\|In) · 2전극 · 전류 인가 중 EIS(GEIS) → 등가회로 + DRT) — **부분 적용: 1단계 입력(세 상태 × `R` · `C` × 대칭 ↔ 완전지)이 들어오는데, 상태 이름표가 그림 사이에서 교차해 판독이 화학형 ↔ 면적형으로 뒤집힌다 · 처방 표 후보 줄 하나("상태 이름표 대조") · 17호 함정의 용량 축 대조**

`raw/papers/oruemendizabal2023_multiconfiguration-geis-drt-nmc622-lpscl-li-interfaces.md` (Orue Mendizabal · Cheddadi · Tron · Beutl · López-Aranguren 2023, *ACS Appl. Energy Mater.* 6, 11030 — 25호 ref 23(후속 ★★ 지목) · **3차 묶음 파일 46**).
C/20(`[재현]` 0.08 mA cm⁻²) · 1 MHz–0.1 Hz · 20–50 mV · 기준극 0 · 운전 압력 · 온도 · 셀 수 미인쇄 · DRTtools λ 미인쇄 · CPE Q · n 미인쇄(`C` 는 식 S1–S2 환산값만 인쇄).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 표 S2(C1–C3 · 대칭 ↔ 완전지) × 그림 4b(R0–R3) — 같은 세 상태 이름표("1st discharge · 2nd charge · 10th charge") | ✅ 입력 · ⚠ 판정은 아래(이름표) |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 없음 — SEM 한 시야씩(10 사이클 뒤 틈 · NMC 균열 — 정성) | ❌ |
| **3단계-a** (19호) | `Ea` | 온도 미인쇄 · 한 점 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | 양극 C3 → NMC 표면적당 `[재현]` 3.8–17.5 µF cm⁻²(입도 10–30 µm · ρ 4.78 가정) · Li 대칭 C3 1.0–1.1 mF cm⁻² = 이중층(≈10 µF cm⁻²)의 ×100 | ✅(양극) · ⚠(Li — 이중층 아님) |
| **4단계** (20 · 24호) | 시간 영역 · 같은 시편 | 대칭 셀 DC 과전압 ≈ EIS 합(Li\|Li · Li\|In `[재현]`) · 완전지 dQ/dV 산화 봉우리 2 → 10 사이클 +52 mV ↔ 창 안 EIS 증가 +7.7 mV | ✅(대칭) · ⚠(완전지 — 창 밖 몫 ≈85 %) |

### ★★★ 1단계 판독 — 같은 두 표가 이름표 해석에 따라 화학형 ↔ 면적형 (`[도표·화소]` R3 × `[인쇄]` 표 S2 C3 · 전제 `C ∝ 면적`)

| 이름표 해석 | 짝 | R3 비 | C3 비 | τ 비 | 읽기 |
|---|---|---|---|---|---|
| 인쇄 그대로(그림 4b · 표 S2 줄 = 이름표) | 2nd charge → 10th charge | 71.3 → 134.3 = ×1.88 | 6.8 → 7.0×10⁻⁵ = ×1.03 | ×1.94 | **화학형**(`j₀` · 계면층) |
| 막대 대조가 가리키는 것(그림 4b '1st discharge' = 그림 4c 10 사이클 · 그림 2c 10 사이클 양전류 9 h — 성분별 ±3 Ω·cm² · 표 S2 열도 같은 순서라 가정) | 1st discharge → 10th discharge | 134.3 → 177.3 = ×1.32 | 7.0 → 4.5×10⁻⁵ = ×0.64 | ×0.85 | **면적형**(면적만이면 `C` ×0.76 — 그보다 더 줄었다) |

⇒ `[해석]` **1단계의 입력이 다 있는데 판정이 이름표에 걸린다** — 이 편은 `R`(그림 4b 막대)과 `C`(표 S2)를 다른 매체에 같은 이름표로 인쇄하고, 그 이름표가 다른 그림의 같은 값과 맞지 않는다(84호 D1 · D2). 표 S2 의 열이 그림 4b 줄과 같은 순서인지는 지면에 없고, Q · n 은 미인쇄이며, 저자 스스로 `[인쇄]` "The EC model may not be accurate enough in the case of a large overlap between the individual components, as is the case for R2 and R3 for the full cell" 이라 적었다. **판정 없음.**
Li 쪽: 대칭 R3 · C3 모두 평탄(24–27 Ω·cm² · 1.0–1.1 mF cm⁻²) — 전하이동 호에서 면적 · `j₀` 둘 다 불변(전제 위).

### ★ 곱 안의 관찰 — 면적 손실이 전하이동 호 밖으로 나간다 (`[해석]`)

Li\|SE 계면에서 저자는 면적(void) 몫을 **전하이동 호 밖**(R2 · R0)에 둔다 — `[인쇄]` "we can suggest that the charge-transfer processes are essentially not affected by the Li/SE contact area"(근거: 대칭 R3 불변 + 떼어 낸 박 사진 한 장). 16호 1단계 규칙("면적이면 같은 호에서 `R` ↑ · `C` ↓ · τ 불변")은 면적 인자가 **전하이동 호에 곱으로** 들어갈 때의 규칙이다 — 구속(constriction · 이 편이 인용한 Eckhardt 2022 [48,49] 의 3D 물리)이 면적 손실을 **별도 호**로 내보내면 규칙이 볼 호가 달라진다. forward 에서 면적 노브의 EIS 서명을 **선택지**(`R_ct` 배율 ↔ 별도 구속 호)로 적어야 한다는 쪽의 근거다. 양극 쪽은 저자가 한 R3 에 `[인쇄]` "interaction products … and morphological changes" 를 병치했다(가르지 않음).

### ★★ 17호 함정 — 용량 축 대조가 이 편에 있다 (`[도표·화소]` + `[해석]`)

25호 절(위)의 "방전 전압 하강 ≈80 % 가 Li 계면" 은 25호 적합의 **회로 이름표**(`R_anode` ↔ `R_NCM`) 위에서 우리가 계산한 `[재현]` 수치다. 25호가 그 배정의 근거로 매단 이 편(ref 23)이 주는 것 둘:
① **용량 축** — 상대극만 바꾼 두 완전지(Li ↔ In · 같은 양극 · C/20)의 10 사이클 감쇠가 126.2 → 110.9 ↔ 122.7 → 107.8 mAh g⁻¹, **둘 다 −12.1 %**(셀 하나씩). 이 셀에서는 상대극이 용량을 끊지 않는다 — 17호 함정을 **용량 축에서 검사하는 설계**다.
② **저항 축** — 두 전극 CT 를 같은 τ(≈10⁻² s)에 겹쳐 인쇄하고(`[인쇄]` "The signals for both cells are within the same relaxation time for the (RQ)1, (RQ)2, and (RQ)3 processes") 양극 몫을 대칭 셀 R3(불변) 빼기로 정한다 — 25호처럼 한 완전지 스펙트럼에서 `R_SSE/anode` ↔ `R_SSE/NCM` 을 두 RQ 로 떼는 배정은 지면에 없다. 반대로 이 편의 "exclusively" 양극(`[인쇄]` "the aging of the full cell should originate exclusively from the CAM/SE interface")도 이식 가정 넷(같은 계면 상태 · 한 ↔ 두 계면 · 같은 압력 · 온도 · 옮긴 Li 양 · 방향) 위의 2전극 빼기라 **역방향 함정**(음극 몫을 대칭 셀 기준선으로 작게 잡아 양극에 몰아줌)을 닫지 않는다. 자기 `C` 기준(같은 과정이면 `C` 가 같아야 한다)은 R2 배정을 ×54–1000 으로 기각한다(84호 D3).
⇒ `[해석]` **용량 축에서 17호 함정을 검사하는 설계는 이 편이 25호보다 낫고, 저항 몫 배정은 두 편 모두 기준극 없는 가정 위다.** 25호 절(위)에 인용 자리 표시를 달지는 결정하지 않았다(84호 digest 새 판단 거리 1 → 2026-11-17 §3-b (티): 단다 — 25호 절 '≈80 %' 문장 꼬리).

### ⚠ 이것이 곱을 푼 것은 아니다

- 이름표 교차(84호 D1 · D2) · Q · n 미인쇄 · DRT 측정 창 밖 과정(R3\* ≈3.8 · R4\* ≈9.5 s ↔ τ_max 1.6 s) · 셀 하나씩 — 두 판독 모두 측정이 아니다.
- 창 안 저항 증가(중간 SOC)는 C/20 감쇠의 ≲15 %(`[재현]` ΔR 157 Ω·cm² → +12.6 mV ↔ 관측 −15.3 mAh g⁻¹) — 나머지가 `θ` · `LAM_PE` · 창 밖 `η` 중 무엇인지 몫 0.

## ★★ 처방의 예순여덟 번째 적용 (2026-09-29, `assb` 85호 — 신품 · 단결정 NMC83 \| LPSCl1.5 세 판(≈20 µm · ≈300 nm–4 µm · 혼합) \| Si–Cl\|G\|Li · Si–G\|Li · 2전극 · EIS 4 온도 · ZView R(RQ)(RQ)Q) — **부분 적용: 1단계 입력(R3 · C3 × 네 구성 × 네 온도)이 구성 축으로 들어오고, τ = RC 가 순수 면적형이 아님을 보이며, 저자의 Ea 기반 "ρ ↑ · A ↑↑" 분해는 산술이 재현되지 않는다 · 처방 표 후보 줄 "온도 기울기 ↔ R·C 곱 교차"**

`raw/papers/wang2024_fast-kinetics-hierarchical-catholyte-anode-design-ssb.md` (Wang Y. · Li X. 2024, *Adv. Mater.* 36, 2309306 — 25호 ref 16(후속 ★★ 지목) · **3차 묶음 파일 47**).
0.3 C 시험 뒤 EIS(상태 미인쇄) · 0.1 Hz–1 MHz · 10 mV · 면적 미인쇄(Ω · F) · 셀 하나씩 · 50 MPa · CPE-T · P 는 표 S2 · C 는 Hsu–Mansfeld(`[재현]` 32 칸 재현).

### 입력 점검

- 1단계 입력: R3 · C3(25 °C) large 71.97 Ω · 4.79e-6 F · mixed/Si–Cl 38.96 · 1.96e-5 · small 30.88 · 2.73e-5 · mixed/Si–G 51.36 · 2.28e-5 — **구성 축**(사이클 축 아님 · 신품) · 네 온도.
- 저자 자신의 분해: `[인쇄]` "increases the resistivity at various interfaces, the overall interface contact area (A) is dramatically increased … (R = ρl/A)" — ρ 는 Ea 로, A 는 나머지로 · SI: C3 ×"order of magnitude" = "more charge accumulation at the small catholyte\|NMC interface"(면적 대리).

### ★★ 1단계 판독 — τ = R·C = ρε 는 면적 · 두께에 무관하다

- `[재현]` τ3: large 3.45e-4 · mixed/Si–Cl 7.64e-4 · small 8.43e-4 · mixed/Si–G 1.17e-3 s(25 °C) → mixed/large **×2.2** · small/large ×2.4 · 온도별 mixed/large ×2.6(−5 °C) · 2.5(10) · 2.2(25) · 1.5(55).
- 순수 면적형이면 τ 불변 — 아니다 → **화학형(ρε ↑) 몫이 있다**. C3 비(×4.1 · ×5.7)를 면적 비로 읽으면 R3 비(×0.54 · ×0.43)는 그 곱으로 닫힌다 — R · C 둘로 A · ρ 둘을 정한 **동어반복**(독립 A 0).
- 저자의 Ea 경로는 `[재현]` 인쇄 Ea 8 중 7 이 ln 10 없는 log₁₀ 기울기 · mixed/Si–Cl R3 284 는 55 °C 점이 표 S1 R2 값이어야 나옴(표대로 255 → 차 7 meV) · 같은 앞인자 가정 미인쇄 — **ρ ↑ 의 근거는 Ea 가 아니라 τ 여야 한다**.

### ⚠ 이것이 곱을 푼 것은 아니다

- `C ∝ A` · 같은 ε · 신품 · SOC 미인쇄 · 셀 하나씩 · 면적 미인쇄(3단계-b 이중층 대역 검사 불가) · R3 가 양극 계면만이 아니다(저자: 음극 Si–G → Si–Cl 교체로 51 → 39 Ω).
- 사이클 축 입력 0 — `θ(N)` 판독 없음(0/85).
- 처방 표 후보 줄: **"온도 기울기(Ea)로 ρ ↔ A 를 갈랐다는 편은 R·C 곱(τ) 비로 교차한다 — τ 가 움직이면 면적만이 아니다; Ea 는 log 밑 · 점 수 · 신뢰 낮은 점을 재적합한다."**

## ★★ 처방의 예순아홉 번째 적용 (2026-09-29, `assb` 86호 — 신품 → 100 사이클 · NCM523(LPSCl_LP2 ≈30 nm 코팅 ↔ bare) \| Li₆PS₅Cl \| Li₀.₅In 분말 · 2032 코인 · 2전극 · EIS 1 · 50 · 100(충전 상태 · 회로 R(RQ)(RQ)Q) · GITT 0.5C 60 s / 2 h) — **부분 적용: 1단계 입력 없음(R 만 · C 0) · 대신 GITT 곱 `D·S²` 를 `D` 고정으로 `S`("피복률")에 배정한 셋째 표본 — 같은 지면의 첫 충전 등가(`[재현]` 202.1 ↔ 201.9 mAh g⁻¹)가 그 "피복률 ×4.26" 을 정적 접촉으로 읽는 것을 막는다 · 처방 표 후보 줄 "GITT 피복률 ↔ 첫 충전 상한 교차"**

`raw/papers/kim2023_argyrodite-coated-ncm-normal-pressure-assb.md` (Kim J.T. … 2023, *J. Mater. Chem. A* 11, 20549 — 25호 ref 17(후속 ★★ 지목) · **3차 묶음 파일 48**). 면적 인쇄(∅15 mm · 1.767 cm²) · Ω·cm² 환산 가능 · 셀 하나씩(S13 둘째 셀 산포 3–5 %) · 30 °C · 0.1C.

### 입력 점검

- **R 만**: bare R_bulk · Rc · Ra 1st 22 · 14.4 · ≈0.5 → 50th 44 · 128 · 19 → 100th 99 · 179 · 28 Ω / LP2 19.3 · 4.79 · 1.5 → 43 · 25.51 · 4.5 → 52 · 28.72 · 8 Ω(S12 `[도표]` · 본문 값 넷) · CPE · 주파수 · 상태(휴지 · CV 종료) 0 → τ 판독 불가 · 배정은 선언(`[인쇄]` "Rc includes ionic transport within the composite cathode").
- **GITT 식 (1)** `[인쇄]` `D = (4/πτ)(m_NCM V_M/(M_NCM S))²(ΔEs/ΔEt)²` — `S` 를 풀려면 `D` 필요 · 값 · 출처 · 펄스 SOC · ΔEt 정의 0 · 결과 "relative active surface coverage 83.9 ↔ 19.7 %"(분모 BET 0.762 m² g⁻¹ 로 추정 · 미인쇄). 44호가 적은 대로 GITT 가 주는 것은 `√D·S`(연결 입자 기준이면 `/θ`) 한 조합 — 65호(가져온 상수) · 29호(`√(D/D_LIB)`)에 이어 셋째, `D` 가 지면에 없는 첫 표본.

### ★★ 첫 충전 상한 교차 — 정적 접촉 차 ≈0

- `[재현]` 첫 충전 = 방전 / ICE: bare 124.5/0.616 = **202.1** · LP2 149.6/0.741 = **201.9** mAh g⁻¹(`[도표]` 그림 4a 두 충전 곡선 겹침 ≈202) → 통째 고립(정적 `θ₀`) 차의 상한 ≈0 · 첫 방전 차 25 mAh g⁻¹ · Rc ×0.33 · "피복률" ×4.26 → 그 차는 첫 사이클 안의 **동역학(`j₀·A` · 분극) · 기생(bare CE `[도표]` 2 사이클 ≈93 %) 몫**이지 `θ₀` 차가 아니다.
- **DC ↔ EIS**: GITT ΔV/I(0.5C 1.89 mA) bare 0.095 V → 50 Ω · LP2 0.045 → 24 Ω ↔ 1st EIS 합 36.9 · 25.6 Ω — 자릿수 · 순서 정합(bare 가 GITT 에서 +13 Ω — 확산 · 방전 상태 몫 `[해석]`).
- **사이클 축**: bare ΔR(1 → 100 · 충전 상태) +269 Ω → 0.1C(0.378 mA) +102 mV — 그림 4a 곡선(≈3.0 V 평탄 → 급락)에서 0.1 V 는 수 mAh g⁻¹ ≪ −38.7 → 정적 몫(`θ` ↔ `LAM_PE`) 또는 방전 끝 저항(미측정 · GITT 꼬리 ≈0.95 V) · Li₀.₅In 재고 ×2.7 → LLI 밖.

### ⚠ 이것이 곱을 푼 것은 아니다

- `θ₀` 차 ≈0 은 CV 몫(종료 조건 0) · 기생 전하 · 셀 산포(3–5 %) 위의 상한이고, 남은 차를 `j₀` ↔ 면적으로 가를 입력(C · 대칭 셀 · 온도)은 0 이다 · R_bulk 증가(×2.7–4.5)의 층(분리막 · 복합체 SE 망 · 집전 접촉)은 미배정.
- 처방 표 후보 줄: **"GITT 피복률 · 접촉 면적은 `D` 고정값 · 출처 · ΔEt 정의 · 기준 면적과 함께만 옮기고, 같은 지면의 첫 충전 상한(충전 등가면 정적 차 ≈0)과 교차한다."**

## ★ 처방의 일흔 번째 적용 (2026-09-29, `assb` 87호 — 종설(Perspective) · 1차 측정 0 · 이 편 계산 넷(식 (1) ↔ 그림 4 · 그림 5a · 5b · 변환형 팽창) · 참고문헌 158) — **적용 불가(1차 자료 0) · 처방 표 새 줄 없음 · 대신 문헌 쪽 표본: 같은 연구실의 설계 지침이 면적 손실 · 점접촉 · 계면층을 한 저항 이름("interface resistance · electrode kinetics")에 담고, 크기 · 코팅 손잡이가 곱의 두 인자를 함께 움직인다고 인쇄한다**

`raw/papers/minnmann2022_designing-cathodes-cam-ssb-perspective.md` (Minnmann · Strauss · … · Janek 2022, *Adv. Energy Mater.* 12, 2201425 — 25호 ref 4 · 11호 [18] · 29호 ref 15 지목, **3차 묶음 파일 49**).
재수록 그림 7(a [86] · b [91] = 38호 Fig. 9(a)(c) · c [81])은 판독만 했고 판정 입력으로 쓰지 않는다(81호 절과 같은 규칙).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0 · `impedance` 2(서술 — "impedance increase" · "high-impedance interphases") | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적 · 피복 값 0 · 한 인자 대조군 후보는 인용 목록에만([86] · [120] · [79]) | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 0 | ❌ |

### ★ 곱 문장 — 세 자리 + 결합 둘 (`[인쇄]` → `[해석]`)

- ① 그림 3b 캡션 "Large volume changes result in contact loss between CAM and SE and cause increased interface resistances" — 면적 → 저항(모식은 부분 접촉 · 고립 아님).
- ② §2.3 "ionically poorly conductive phases … narrow down transport pathways and cause an increased interfacial resistance, thereby impeding charge transfer.[12,49,61]" — 계면층 → 같은 이름의 저항.
- ③ 그림 3c 캡션 "Porosity and grain boundaries can affect the charge transfer and point contacts lead to current constriction and limit electrode kinetics." — 기하(점접촉 · 전류 수축 = 면적)를 "electrode kinetics" 로.
- ④ 결합: §3.2 "degradation at the CAM|SE interface is taken into account, which is more detrimental in the case of small particles due to the larger contact area.[37,49]" — 크기 손잡이 하나가 면적 × 계면층 성장을 함께.
- ⑤ 결합: 코팅 = 전자 차단(계면층 억제) + "if the coating itself is too brittle, it can lose contact to the CAM" + 불완전 피복의 전자 경로[58] — 한 손잡이 셋.
- 가르는 실험 제안 0 — `exchange current` 0 · `EIS` 0 · 온도 · 이중층 용량 · 대칭 셀 · 기준극 · 압력 되돌림 어휘 0.

### ⚠ 이것이 곱을 푼 것은 아니다

- 이 편은 어느 데이터에도 두 노브를 따로 대지 않았다 — 표본은 "문헌이 두 노브를 가르지 않는다" 가 실험 편만이 아니라 **설계 어휘 수준**에서도 선다는 것까지다.
- 한 인자만 움직이는 대조군 후보 — [86] Han 2021(SC/PC × LYC/LPSCl 2 × 2 → 2026-11-17 113호로 들어옴 · 한 노브 대조군 아님) · [120] Liu X. 2021(입도 고정 · 4.15 ↔ 4.35 V 로 균열 켬/끔) · [79] Strauss 2020(영변형 NCM — 부피 변화 없이 계면층만) — 원전을 받아야 입력이 된다.
- 후보 메모(처방 표로 올리지 않음 · §3-b (차) 근거 — 결정 안 함 → 2026-11-17 일괄: (차) 실행 권고 · 사용자 승인 대기 → 2026-11-24 승인 · 이 메모 격상 0): **"설계 종설 · 서론의 'interface resistance' 는 문장별로 곱의 어느 인자인지(면적 손실 · 점접촉 · 계면층) 가른 뒤 옮긴다."**

## ★ 처방의 일흔한 번째 적용 (2026-09-29, `assb` 88호 — 신품 → 500 사이클 · NCM811 \| LSPSCl \| 순수 Si 분말(SE · 탄소 0) · ∅10 mm PEEK 금형 · 명목 460 · 200 MPa · 2전극 · EIS 0 · 상장 파괴 모형) — **적용 불가(1단계 입력 0 — 음극 판 · 저항 측정 없음) · 처방 표 새 줄 없음 · 대신 음극 판 곱 문장 표본: 접촉 악화 → 계면 임피던스 → 분극 · 전류 집중을 측정 없이 한 사슬로 인쇄하고, 압력 · 크기 두 손잡이가 곱의 여러 인자를 함께 움직인다**

`raw/papers/li2025_si-anode-fracture-size-threshold-stack-pressure-assb.md` (Li M. … Tang Y. · Zhang S. · Huang J. 2025, *Adv. Funct. Mater.* 35, 2415696 — 13호 [35] · 60호 후속 ★★★, **3차 묶음 파일 49-2**). 면적 인쇄(∅10 mm · `[재현]` 0.7854 cm²) · 조건당 셀 둘(460 MPa) · 하나(200 MPa) · 실온(일부 셀은 온도 비통제라고 인쇄).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0 · `impedance` 1(서술 — "increased the interfacial impedance", 측정 0 — 88호 D14) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적 · 피복 값 0 · 손잡이(크기 여섯 · 압력 둘 · 분말 전처리 764 / 1070 MPa)는 있으나 면적을 재지 않음 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 실온 한 점 · `Ea` 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | CE · 용량 시계열뿐(휴지 · 펄스 0) | ❌ |

### ★ 곱 문장 — 음극 판 (`[인쇄]` → `[해석]`)

- ① "The deterioration of interface contact increased the interfacial impedance. The increased interfacial resistance led to locally enhanced polarization and current focusing, which induced uneven Li plating" — 면적(접촉) → 저항 → 전류 집중을 **측정 없이** 한 사슬로(88호 D14).
- ② "The fracture and pulverization of Si led to deteriorated contact among Si particles and between the Si anode and the sulfide electrolyte interface. Cracks impeded the transport of lithium ions" — 입자 간 · 계면 접촉(면적)과 이온 경로(수송)를 한 문장에.
- ③ 한 손잡이 여러 노브(`[해석]`): 압력 = 입자 파괴 억제(모형) + 계면 · 입자 간 접촉(서술) + 분말 압착 균열(그림 S13) · 크기 = 파괴 + 공극 + 리튬화 깊이 + 반응 면적 — 곱의 인자를 따로 흔든 대조 0.

### ⚠ 이것이 곱을 푼 것은 아니다

- 음극 판이고 저항 측정이 없다 — 카드의 양극 판 `A_eff · j₀` 곱과 같은 물리도 아니다(Si \| SE 계면 · 합금 음극 · 부피 변화가 NCM 보다 자릿수 크다).
- 이 편의 판정량은 CE(저자 배정 미세 단락 — 누설)와 사후 SEM 이다 — 곱의 어느 인자도 값으로 서지 않는다.
- 후보 메모(처방 표로 올리지 않음 · §3-b (차) 근거 약 — 결정 안 함 → 2026-11-17 일괄: (차) 실행 권고 · 사용자 승인 대기 → 2026-11-24 승인 · 이 메모 격상 0): 87호 메모("'interface resistance' 는 문장별로 곱의 어느 인자인지 가른 뒤 옮긴다")의 **음극 판 표본 +1** — 이 편은 그 저항을 재지도 않았다.



## ★ 처방의 일흔두 번째 적용 (2026-09-29, `assb` 89호 — 신품 → 1000 사이클 · LCO : Li₃InCl₆ \| Li₃InCl₆ \| Li₆PS₅Cl \| Si/Li₂₁Si₅ 단층(선리튬화 저장고) · 운전 압력 인쇄 0 · 2전극 · EIS 한 점(1 사이클 뒤) · DC 편극 · PITT(완전지)) — **적용 불가(1단계 R 하나 · C · 면적 0) · 처방 표 새 줄 없음 · 대신 60호 M2 줄의 같은 연구실 둘째 표본: 음극 Li 저장고가 첫 사이클 · 사이클 Li 소모를 대신 치른다고 저자가 인쇄하고, 같은 지면 XPS 는 분해가 더 많다고 적는다**

`raw/papers/zhang2024_all-electrochem-active-si-li21si5-anode-assb.md` (Zhang Z. … Wang M.-S. 2024, *Energy Environ. Sci.* 17, 1061 — 60호 ref 22, **3차 묶음 파일 50**). 면적 미인쇄 · 셀 수 미인쇄 · 25 · 55 ℃.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 세 곡선(S10) · "Rt = 37.6 Ω" 하나 · 적합 · 회로 · `C` · 면적 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적 0 · 함량 다섯(0–100 wt%)은 조성 · 전도 · 저장고를 함께 바꾼다 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 25 · 55 ℃ 는 다른 셀(31.8 ↔ 21.1 mg cm⁻²) · EIS 온도 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | DC 편극(전자 전도) · PITT(완전지) — 노화 전후 같은 시편 0 | ❌ |
| 60호 M2 줄 | 재고비를 먼저 적는다 | 저장고 `[재현]` 9.83 mAh / 10 mg · 면적 · 양극 질량 미인쇄 → 재고비 미정(`[재현·가정]` A = 1 cm² 면 0.53–2.73) · 저자 인쇄 보충 기구 · S12 CE > 100 % 점 다수 `[도표]` | ⚠ 표본 +1(행 추가 없음) |

### ★ 곱 문장 — 음극 판 · 계면층 쪽 (`[인쇄]` → `[해석]`)

- "Due to the excellent electric conductivity of the Si/Li21Si5 anode, the decomposition of Li6PS5Cl is more significant than that of the pure Si anode. … Li2S will block the further decomposition of the Li6PS5Cl in time to build a stable SEI. As a result, an efficient transport channel is successfully constructed inside the anode." — 전자 경로(면적 · 연결) ↑ 와 계면층(`j₀` 쪽) 형성을 한 손잡이(Li₂₁Si₅ 함량)에 · 측정 0(XPS 정성).
- 한 손잡이 여러 노브(`[해석]`): Li₂₁Si₅ 함량 = 전자 전도(0.002 → 0.26 S cm⁻¹) · Li 저장고 · 기계 완충 · SE 분해 · 쌓임 부피.

### ⚠ 이것이 곱을 푼 것은 아니다

- 음극 판이고 저항 측정이 한 점이다 — 카드의 양극 판 `A_eff · j₀` 곱과 같은 물리가 아니다.
- 저장고 셀에서 CE 결손은 Li 재고 게이지가 아니라 양극 접근 · 누설 · 음극 SEI 의 합이다(60호 M2 줄) — 이 편은 저자가 그 보충 기구를 인쇄한 쪽이다.

## ★★ 처방의 일흔세 번째 적용 (2026-10-02, `assb` 90호 — 48 h 정전위 유지 ↔ ≈48 h 1C 사이클 · NCM83 : Li₆PS₅Cl 7 : 3(탄소 0) \| Li₆PS₅Cl \| In/InLi(28.42 at%) 반쪽 · 2전극 · 시간분해 EIS → DRT(hybrid-drt) · 예치 원자료 · 25 ℃ · 컷오프당 셀 하나) — **부분 적용: 저자 `C` 인쇄 0 이지만 예치 DRT 로 우리가 1단계 입력(`R` · C_eff)을 낸다 — calendar 유지 노화는 저항형(C 평탄), cycle P_C1 은 면적 증가형 서명, cycle P_A 는 C 가 mF 라 전제 자체가 서지 않는다 · 처방 표 후보 줄 하나("DRT 봉우리별 C_eff 연속성 검사" — 64호 호 정체 검사 줄의 시간 축 판)**

`raw/papers/truong2025_calendar-vs-cycle-aging-protocols-drt-assb.md` (Truong · Whang · Huang J. · Sandoval · Zeier 2025, *J. Mater. Chem. A* 13, 17261 — 2026-10-02 사용자 공급 · 원장 밖).
0.1C = 20 mA g⁻¹(NCM83 이론 200 mAh g⁻¹ 기준) · 7 MHz–50 mHz · 10 mV rms · 기준극 0 · 운전 "~50 MPa"(ESI · 토크 명목) · 면적 0.785 cm²(∅1 cm 집전체) · CAM 표면적 · 입도 미인쇄.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 저자 `C` 인쇄 0(본문 "capacitance value of PC1 remains almost constant" 는 가능성 문장 · 값 0) · 예치 DRT(시간분해 261 + 형성 · RPT)에서 봉우리마다 `R`(골–골 ln τ 적분) · τ_peak → `[재현]` C_eff = τ/R | ✅ 우리 `[재현]`(저자 값 아님) |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적 대조 · CAM 표면적 · 입도 0 | ❌ |
| **3단계-a** (19호) | `Ea` | 25 ℃ 한 점 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | P_C ≈1.6–6.6 µF(기하 2–8 µF cm⁻² — 이중층 자릿수) · P_A ≈1.5–3.3 mF(기하 1.9–4.2 mF cm⁻² — 이중층 ≈10 µF cm⁻² 의 ×190–520) · P_D ≈0.04–0.14 F(화학 용량) | ✅ 우리 적용 · ❌ P_A "전하 이동" 이름표 불통과 |
| **4단계** (20 · 24호) | 시간 영역 · 같은 시편 | 같은 셀 시간분해(유지 매 시간 · 1C 두 사이클마다) — 두 프로토콜의 측정 상태가 다르고(유지 전위 ↔ 1C 방전 끝) cycle 쪽은 상태 표류 | ⚠ 부분 |

### ★★ 1단계 판독 (`[재현]` · 전제 `C ∝ 면적`)

| 봉우리 · 프로토콜 | τ | `R` | C_eff | 읽기 |
|---|---|---|---|---|
| calendar 지배 봉우리(3.7 · 3.9 · 4.1 V, 1 → 48 h) | ×5.7 · ×35 · ×32 | ×4.2 · ×27.6 · ×27.4 | 1.61 → 2.19 · 1.97 → 2.53 · 1.83 → 2.12 µF(평탄) | **저항형**(계면층 · `j₀` 쪽) — 면적 손실이면 `C` 가 같이 줄어야 한다 · 64호 사이클 축 노화분(4.6 · 5.0 V) "저항형" 과 같은 방향 |
| cycle P_C1(첫 → 끝) | ≈ 일정(0.51 → 0.51 · 0.57 → 0.64 · 0.72 → 0.81 ms) | ×0.52 · ×0.64 · ×0.76 | 3.4 → 6.6 · 2.4 → 4.1 · 2.8 → 4.0 µF(×1.5–1.9) | **면적 증가형 서명**(활성화 · 젖음 `[해석]`) — 또는 1C 방전 끝 상태 표류의 `j₀(x)` · 화학 용량 몫(가르지 않음) |
| cycle P_A(끝) | 0.33 · 0.26 · 0.16 s | 창 0.05–2 s 적분 140 · 79 · 70 Ω(골–골 215 · 94 · 84) | ≈1.5–3.3 mF | 1단계 전제(`C` = 이중층 ∝ 면적) 자체가 서지 않는다 |

⇒ `[해석]` **한 셀 계에서 두 노브가 다른 프로토콜에 다르게 찍힌다** — 고전위 유지는 `C` 를 그대로 두고 `R` 만 키우고(저항형), 1C 사이클의 양극 봉우리는 `R` ↓ · `C` ↑ 로 τ 를 지킨다(면적 증가형). 보류 (차)(PyBaMM 면적 / `j₀` 노브 분리 forward)의 근거(중) 표본이다. ⚠ 유지 중 스펙트럼은 상태 효과를 포함한다 — 1 h 스펙트럼부터 R_tot 0.81 · 3.5 · 9.3 kΩ(×4–11 · 고 SOC 양극 계면)이고, 48 h 성장 중 "노화" ↔ "그 전위의 상태 이완" 몫은 미분리다(같은 상태 비교는 RPT 그림 6 뿐이고 그 기준선은 공통 한 셀).

- 처방 표 후보 줄: **"봉우리가 τ 창을 넘어 이동할 때 C_eff(= τ/R) 연속성을 본다 — 평탄하면 같은 요소의 `R` 성장(이름 유지 정당), 자릿수가 바뀌면 다른 요소(이름 재검토). 같은 τ 창의 두 프로토콜 봉우리는 `C` 자릿수로 먼저 가른다."** — 64호 "호 정체 검사" 줄(셀 · 조건 사이 `C` 자릿수 · τ 대역)의 **시간 축 판**이고, 84호 "상태 이름표 대조" 후보 줄 · DRT 창 밖 봉우리 표기와 짝이다([[drt-peak-count-nonidentifiability]] 일곱 번째 경보). 격상 여부는 결정하지 않는다.

### ★ 곱 문장 (`[인쇄]` → `[해석]`)

- "it was reported that the increased cathode–electrolyte interfacial resistance may also be contributed by the contact loss between them.[27]" · "post-aging capacity fading in calendar aged cells … may be caused by irreversible loss of cyclable lithium into building up resistive cathode–electrolyte interphase layer … may also cause chemomechanical degradation of the composite cathode such as cracking or contact loss due to volume expansion from overcharging." — 계면층(`j₀` 쪽)과 접촉 면적(`A` 쪽)을 **한 저항 이름(P_C)** 에 담고 가르지 않는다.
- 한 손잡이 여러 노브(`[해석]`): 컷오프 = 계면층 구동력 · 탈리튬 깊이(부피 변화) · 고전위 체류 · EIS 측정 상태.

### ⚠ 이것이 곱을 푼 것은 아니다

- C_eff 는 우리 판독(골–골 적분 · 창 경계 선택에 ±≈30 % — P_A 1.5 ↔ 3.3 mF)이고 기하 면적으로만 나눴다(CAM 표면적 미인쇄) · 면적 대조 · 온도 · 3전극 0 · 셀 하나씩.
- 판독이 주는 것은 "유지 노화의 지배 성장이 면적형이 아니다" 라는 **전제 위 방향**까지다 — 계면층 · 접촉 손실의 몫은 정해지지 않는다.



## ★ 처방의 일흔네 번째 적용 (2026-10-02, `assb` 91호 — 평면 박막 Li \| Li₃PO₄ 1.5 µm \| LiCoO₂ 320 nm · 공칭 10 µAh · 1 cm² · 1D 모형(BV + Fick + 해리 이원 SE) · 자기 셀 하나 · 여섯 율 방전 · 25 ℃ · 신품) — **입력 점검 대부분 ❌ — 그러나 곱 축퇴의 두 자리(`A·j₀` · `θ·Q`)가 26호 계보의 첫 매개변수 표에 이미 "설계값 × 적합값" 꼴로 있다 · 처방 표 새 줄 0**

`raw/papers/danilov2011_thin-film-assb-model-weak-electrolyte-parameter-fit.md` (Danilov · Niessen · Notten 2011, *J. Electrochem. Soc.* 158, A215 — 4차 묶음 파일 51 · 26호 [15]).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0(장비 "impedance boards" 문장뿐) · 모형에 용량 항 0(`capacitance` · `double layer` 0 회) | ❌ 모형 수준에서 봉쇄(26호와 같다) |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 평판 박막 = 기하 면적 계면(하드 마스크 1 cm² · 거칠기 미검사) · 셀 하나 | ⚠ **재료만** — 그림이 요구하는 i₀ ≈0.9–1.0 mA cm⁻²(`[재현]` 그림 8 η_ct)가 면적을 아는 계면의 j₀ 자릿수(측정 [18,19] 대조 전 · 접촉 손실 표본 아님) |
| **3단계-a** (19호) | `Ea` | 25 ℃ 한 점("Both constants obey Arrhenius law" 주장만) | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | `C` 없음 | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | "30 min relaxation"(그림에 없음 — digest D2) · 그림 11 이완은 모의 | ❌ |
| 처방 표 "율 스윕(`i → 0` 포함)" | 여러 율 | 여섯 율 + `i → 0` 외삽(평형 곡선) — **정적 ↔ 동적** 분리에 썼다 · 25.6 · 51.2C 는 외삽에서 버림 | ⚠ 다른 질문에 씀 |
| 처방 표 "`J^T J` 최소 고유벡터" | 적합점 야코비안 | 저자 0 · 우리 국소 CRB(`[재현·가정]` σ_V 1 mV) — 최소 방향 = 전해질 넷(`D_Li⁺` −0.74 · `δ` +0.41 · `k_r` −0.40 · `D_n⁻` −0.36) · 조건수 9.5×10⁵ | ⚠ 우리 계산 |

### ★ 곱 문장 (`[인쇄]` → `[해석]`)

- 식 8 "I⁰_LiCoO₂ = F A k₁ˢ (ā_CoO₂ ā_Li⁺)^α (ā_LiCoO₂)^(1−α)" — **면적 `A`(각주 a 설계) × 속도 상수 `k₁ˢ`(적합)** 가 한 곱으로만 전류에 들어간다. 박막에서도 거칠기 · 부분 박리는 `k₁ˢ` 의 이름으로 들어갈 자리다(26호 §5-2 ⑥ 의 원형). 그리고 `k₁ˢ` 의 단위는 적합된 α 에 묶여 있다(m^2.8 mol^−0.6 s^−1 = α 0.6 판) — 인쇄 단위로는 i₀ 151 A(`[재현]` ↔ 그림 ≈1 mA).
- 각주 c "Estimated from the design parameters and maximal capacity of the battery" — **용량 스케일 `a_max` = 셀 용량 ÷ (설계 부피 × Δx 0.5)**(`[재현·가정]` 공칭 10 µAh 로 23.32 kmol m⁻³ = 조밀 LiCoO₂ 격자의 45 % `[재현·외부 값]`) — 활성 분율 · 접촉 몫이 있다면 이 한 수에 섞인다(`θ·Q` 자리).
- ⇒ 곱 축퇴의 두 자리가 **계보 첫 표에서 이미 "설계값 × 적합값" 꼴**이다. 처방 표에 새 줄은 없다 — 계보 쪽 근거 하나(합성 truth 는 `a_max` 를 물질 상수 · 활성 분율 · 부피 분율로 나눠 둬야 한다)를 더할 뿐이다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 이 편은 열화 · 접촉 · `C` · 온도 · 면적 대조가 모두 0 인 신품 모형 편이다 — 위 두 자리는 **구조**이지 측정이 아니다. 평판 계면 i₀ 는 우리 재현(그림 판독 → BV)이고 측정 [18,19] 와 대조하지 않았다.


## ★ 처방의 일흔다섯 번째 적용 (2026-10-02, `assb` 92호 — LiNbO₃ 코팅 LCO ‖ 흑연 코인셀 둘 · 양극층 SE 교체(Li₂S-P₂S₅ 유리 ↔ γ-Li₃PS₄) · 무작위 위상 다중정현 4 mHz–1 Hz · 첨두 5C · 60 ℃ · 50 % SoC · 2전극 · 셀 하나씩 · 신품) — **입력 점검 전부 ❌ — 그리고 "비선형 진폭 채널" 이 곱을 풀지 못한다는 경고 하나 · 처방 표 새 줄 0**

`raw/papers/firouz2020_hammerstein-wiener-multisine-bla-nonlinearity-assb.md` (Firouz · Goutam · Cazorla Soult · Mohammadi · Van Mierlo · Van den Bossche 2020, *J. Energy Storage* 28, 101184 — 4차 묶음 파일 52 · 26호 [17]).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 대역 4 mHz–1 Hz — 1 Hz 끝이 이미 Re ≈20 · ≈210 Ω(`[도표·화소]`) · 계면 호(대개 >1 Hz) 대역 밖 · `C` 0 · 위상은 모형 오차만 그림 | ❌ 대역이 1단계 아래 |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 양극층 SE 재료 교체(σ · 접촉 · 형태 · 계면 화학 교락) · 셀 하나씩 | ❌ |
| **3단계-a** (19호) | `Ea` | 60 ℃ 한 점 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | `C` 0 | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 시간 영역 검증(그림 9)뿐 · 이완 0 | ❌ |
| 처방 표 "율 스윕(`i → 0` 포함)" | 여러 율 · 진폭 | **진폭 한 수준**(첨두 2.74 mA `[도표·화소]`) | ❌ |
| 처방 표 "`J^T J` 최소 고유벡터" | 적합점 야코비안 | 식별 값 인쇄 0 — 대신 블록 이득 · 오프셋 교환 = 정확한 null 방향(`[재현]` 출력 차 0) | ⚠ 구조로만 |

### ★ 곱 문장 — 비선형판 (`[인쇄]` → `[해석]`)

- 식 34–35 "j^BV = j₀·(e^{α_o η/u_T} − e^{−α_r η/u_T})" · "j₀ = F·k_c·c_e^{α_o}(c_s,max − c_s)^{α_o} c_s^{α_r}" — 셀 전류로는 I = A·j₀·f(η) 라 **면적 · 속도 상수가 한 곱**이다(이 편은 A 를 쓰지 않는다 — 경험 모형의 블록 이득에 흡수). `[재현]` 대칭 BV 는 η = (2RT/F)·asinh(I/(2A·j₀)) — **비선형 영역까지 가도 `A·j₀` 하나의 함수**이므로 다중정현 진폭 · 비선형 왜곡 · 블록 함수는 곱을 풀지 못한다. 그리고 고정 전류 진폭에서 3차 상대 왜곡 ≈(F/RT)²(R_ct·I)²/24 — 접촉 손실 · LAM_PE · 계면층이 모두 `A·j₀` 를 낮춰 같은 방향으로 올린다(`[재현·가정]`).
- ⇒ 처방 표에 새 줄은 없다 — **경고 하나**: "비선형 진폭 채널(BLA 왜곡 · SINAD · 블록 함수 이탈)은 BV 안에서 `A·j₀` 곱을 가르지 못한다 — 진폭 스윕을 1단계(`R` · `C`) 대신으로 쓰지 않는다." 곱을 푸는 것은 기존 줄(`C_dl ∝ A` · 면적 스케일이 다른 확산 항)뿐이다(둘 다 이 편에 없다).

### ⚠ 이것이 곱을 푼 것은 아니다

- 이 편은 열화 · 접촉 측정 · `C` · 온도 · 면적 대조가 모두 0 인 신품 두 셀 대비다. `A·j₀` 항등은 순수 BV 의 대수이고, 확산 비선형이 섞인 셀에서 진폭 채널이 무엇을 주는지는 시험되지 않았다(`[해석]` — 합성 truth 의 물음).

## ★ 처방의 일흔여섯 번째 적용 (2026-10-02, `assb` 93호 — Perspective · 1차 측정 0 · 새 계산 0 · 참고문헌 100 · 1 · 57 · 56호 저자) — **적용 불가(1차 자료 0) · 처방 표 새 줄 없음 · 대신 문헌 쪽 표본 둘: "입력을 재라" 처방이 곱을 푸는 것처럼 읽히는 자리 · 결론의 "비표면적 진화를 수정 Newman 에" 가 접촉 손실을 곱 자리로 보내는 설계**

`raw/papers/bielefeld2023_useful-models-ssb-simplicity-perspective.md` (Bielefeld 2023, *Batteries & Supercaps* 6, e202300180 — 26호 [6] · 27호 [2] 지목, **4차 묶음 파일 53**).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 자료 0 · `impedanc*` 2(Braun 모형 이름) · 이중층 · 정전용량 어휘 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 0 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 0 | ❌ |

### ★ 곱 문장 — 넷 (`[인쇄]` → `[해석]`)

- ① 표 1 충방전 모형 — "(i) microstructure properties"(면적의 출처) × "(i) charge transfer properties — exchange current densities at interfaces" — **곱의 두 인자가 따로 입력**이다. 모형 안에서 곱이 풀리는 일은 없고, 곱은 입력을 만든 측정 쪽에 남는다.
- ② Newman "active surface area A_s … available for insertion and extraction of lithium ions" — 균질 모형의 면적 자리.
- ③ 결론 "study the evolution of the porosity, tortuosity and specific surface area upon cycling in order to implement these in a modified Newman model" — 접촉 손실을 `A_s(N)` 로 넣는 설계 → BV 에서 `A_s·j₀` 하나로만 보인다(37호 항등). 통째 고립(`θ`)이 갈 자리는 목록에 없다(R1).
- ④ 같은 저자 56호(digest 전사) — `j₀` 를 Rueß `R_CT`(R_CT = RT/(zFA·j₀))에서 **면적 A 미정의**로 계산 · 이 편 4단계 "Measure reliable model input parameters" 의 실례가 곧 곱의 측정이다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 이 편은 어느 자료에도 두 노브를 대지 않는다 — 표본은 "방법론 안건 수준에서도 측정 입력이 곱을 푸는 것처럼 다뤄진다" 까지다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (헤)): **"'측정 입력' 처방은 곱을 풀지 않는다 — EIS `R_CT` 는 `A·j₀` 를 재고, `j₀` 로 쓰려면 A 를 가정한다; 유효 매개변수 진화(`A_s(N)`)로 접촉 손실을 넣는 forward 는 R5(`C_dl ∝ A`) 없이는 계면 화학 열화와 항등이다."**

## ★★ 처방의 일흔일곱 번째 적용 (2026-10-02, `assb` 94호 — 3D 해상 전기-화학-역학 모형 · Li 금속 \| β-Li₃PS₄ \| NMC622 · CAM\|SE 계면 mesh tying ↔ Nitsche 접촉 · 예압 50 / 60 / 70 MPa · 0.1 C(단순) · 0.5 C(79 입자) · 첫 반 사이클 · 실험 0) — **부분 적용: 계면 법칙 쌍(mesh tying ↔ contact)이 2단계 "면적을 아는 대조군" 의 모형 계산판이다 — 같은 미세구조 · 같은 입력에서 면적만 다르고, 그 면적 손실은 BV 곱(`A·j₀`)보다 고체 확산 길이로 더 크게 보인다 · 처방 표 새 줄 0 · 후보 메모 하나**

`raw/papers/schmidt2024_nitsche-contact-delamination-resolved-ssb-cathode.md` (Schmidt · Sinzig · Wall 2024, *J. Electrochem. Soc.* 171, 100502 — 27호 [18] 지목, **4차 묶음 파일 54**).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0 · BV 계면에 이중층 항 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | **계면 법칙 쌍** — mesh tying(전 면적) ↔ contact(역학이 정한 면적 · 박리 몫 그림 9) · 같은 미세구조 · 같은 입력 · **모형 안에서만**(실험에 없는 반사실) | ⚠ 계산판 |
| **3단계** (19호) | `Ea` · `C` 상한 | 298 K 한 점 · C 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 같은 "시편"(미세구조)에 두 법칙 · 정전류 곡선만 · 휴지 · 율 스윕 0 | ⚠ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[해석]`)

- ① 식 (27) "p_n < 0 일 때만 i, 아니면 0" — 곱 `A·j₀` 의 **A 를 역학이 정하고 j₀ 는 고정**(i₀ 4.98 A m⁻² · 응력 의존 무시 1.4 %) — 모형 안에서 곱은 **구성으로 풀린다**(모형은 A 를 안다).
- ② "the current at the remaining, not delaminated interface area increases. This effect leads to a rising internal resistance" — 면적 손실 → 국소 전류 밀도 ↑ 의 곱 문장. `[재현·가정]` 그 BV 몫은 끝에서 ≈6 mV(70 MPa · 87.8 % 박리)이고 전압 차(24–46 mV `[도표·벡터]`)의 큰 몫은 **입자 안 농도 분극**(그림 10f → OCV 67 mV 퍼짐) — 면적 손실이 `A·j₀` 하나로 접히지 않고 **확산 길이(r²/D)** 쪽으로 번진다. 37호 원형의 정확한 곱(`A_eff` ↔ `k`)은 3D 해상에서 부분적으로만 성립(56호 모델 명제와 같은 방향) · 균질 모형으로 적합하면 `A·j₀` 뿐 아니라 `D_eff` · `r_eff` 로도 흡수될 자리.
- ③ 고정 컷오프 결손 0.1 C 4.5 %p · 0.5 C 3.1 %p — 용량 축척처럼 보이는 결손(`LAM_PE` 와 곱으로 읽힐 자리)인데 정체는 `[재현·가정]` 입자 안 남은 Li(4.78 %) — 율 · 휴지 서명이 가른다(계산 0).

### ⚠ 이것이 곱을 푼 것은 아니다

- 모형은 A 를 **알고** 시작한다 — 지면의 관측(전압 곡선)에서 A 와 j₀(또는 A 와 D)를 가르는 계산은 0 이고, mesh tying 짝은 실험에 없는 반사실이다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (차) 설계): **"계면 법칙 쌍(mesh tying ↔ contact)은 2단계 '면적을 아는 대조군' 의 모형판이다 — 합성 truth 에서 R4 · R7 검사에 쓸 수 있으나 움직이는 것은 `φ`(표면)뿐이고(`θ` · `u` 0), 면적 손실의 관측 서명은 BV 보다 고체 확산 쪽(율 · 휴지 의존)에 있다 — 면적 노브를 BV 에만 거는 forward((차))는 이 경로를 못 낸다."**

## ★ 처방의 일흔여덟 번째 적용 (2026-10-02, `assb` 95호 — ⚠ 액체 Li-ion DFN 매개변수 추정 도구 · 정규화 · 묶음 35 → 24 · 피벗 QR 감도 순위 · 실셀 둘(Cell 1 셀 EMF 만 · Cell 2 분해 전극 OCP) + 합성 셀(참값 하나 · 무잡음 · 다중 시작 50) · 열화 · 접촉 0) — **적용 불가(액체 · 접촉 0 · 열화 0) · 처방 표 새 줄 0 · 대신 곱을 '묶음' 으로 선언하는 처방의 원형과, 그 묶음 위에서 카드 물음이 어디로 가는지의 대수 · 후보 메모 하나**

`raw/papers/khalik2021_dfn-grouping-sensitivity-parameter-estimation.md` (Khalik · Donkers · Sturm · Bergveld 2021, *J. Power Sources* 499, 229901 — 27호 [27] 지목, **4차 묶음 파일 55**).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0 · DFN 에 이중층 항 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 0 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 온도 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 동적 전류 · 전압은 있으나 `C` 0 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | **추정 자료 위 감도 행렬 `S` 의 피벗 QR**(직교화 순위 — "`J^T J` 최소 고유벡터" 줄의 순위판) · 그러나 면적 · `k₀` 는 이미 한 묶음 | ⚠ 도구만 |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[해석]`)

- ① `[인쇄]` "by decreasing the diffusion coefficient D_s and increasing the particle size R_s accordingly, the diffusion dynamics in the solid phase remain unchanged … one of these parameters is redundant" — **곱(비) 축퇴를 문장으로 인쇄하고 한 매개변수(`D̂_s = D_s/R_s²`)로 바꿔 끝낸다** — 확산 쪽 곱의 원형(27호 ② `D · r²` 의 액체 판).
- ② `[재현·대수]` `k̂₀ = k₀c_e,o^α_a/(R_sF)` — 반응 면적 `3ε_s/R_s` · `A` · `δ` 가 정규화에서 약분(`α_c = 1 − α_a` 아래 — 본문 언급 0) ⇒ **표면 접촉 손실 `A_eff` 는 `k̂₀ × A_eff` 와 `R̂_f ÷ A_eff`(막 저항은 국소 플럭스에 걸리므로) 두 묶음으로만 산다** — `k̂₀R̂_f` 는 `A_eff` 에 불변 · 순수 `k₀` 손실은 `k̂₀` 하나 · 막 성장은 `R̂_f` 하나. 원리상 두 묶음의 **같이 움직임(곱 일정)** 이 면적 손실의 서명이다(37호 원형의 `k·A_eff` 항등과 같은 자리 — 막 저항 묶음이 있을 때만 둘째 서명이 생긴다).
- ③ `[인쇄]` "the range of R̂_f,p is [0, 0]" ⇒ **양극에서는 그 둘째 서명이 범위 선택으로 꺼져 있다** — 양극 면적 손실은 `k̂₀,p` 하나로만 가고(순수 곱 축퇴), 입자 통째 비연결 `u` 는 창 폭(`3Q/Δs` — LAM 과 같은 자리) · `σ̂_p`(×u · 감도 Cell 1 17 위 · 10^−3.79 `[도표·벡터]`)로만 간다 ⇒ **이 묶음에서 양극 `u` 는 `LAM_PE` 와 사실상 같은 매개변수**(`ε_s` 형 LAM 과는 항등 · `c^max` 형과는 `σ̂_p` 하나 차이) — 28호 SPM 판의 "항등" 이 DFN 에서도 범위 선택 덕에 거의 그대로(음극은 `R̂_f,n` 이 자유라 근사 축퇴).

### ⚠ 이것이 곱을 푼 것은 아니다

- 묶음은 곱을 **선언하는** 처방이다 — 곱을 한 매개변수로 바꾸면 그 묶음은 식별 대상이 되지만 곱의 두 인자(`D ↔ R²` · `k₀ ↔ A_eff`)는 영영 입력 쪽으로 넘어간다. 카드 물음(`A_eff` · `u` ↔ `LAM_PE`)은 **그 넘어간 쪽**에 있다. 이 편은 열화 · 접촉 · 면적을 다루지 않고, 위 ② · ③ 은 인쇄 식 위의 우리 대수다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (차)): **"정규화 DFN 의 `(k̂₀, R̂_f)` 쌍은 면적 손실이면 곱 일정 · `k₀` 손실이면 `k̂₀` 만 · 막 성장이면 `R̂_f` 만 움직인다 — 두 묶음을 노화 축으로 같이 추정하면 면적 손실의 서명이 될 수 있으나, 막 저항 범위를 [0, 0] 으로 두면(이 편 양극) 그 채널이 처음부터 없다."**

## ★ 처방의 일흔아홉 번째 적용 (2026-10-02, `assb` 96호 — ⚠ 액체 Li-ion EIS 집약 매개변수(LPM) 추정 도구 · DFNe 닫힌 꼴 소신호 TF · DRT 초기화 · GDRT 인덕턴스 보정 · 실셀 하나(Panasonic 25 Ah 흑연//NMC · 25 °C · 19 SOC) + 같은 모형 가상 셀 하나 · 열화 · 접촉 0) — **적용 불가(액체 · 접촉 0 · 노화 0) · 처방 표 새 줄 0 · 대신 처방 1단계("R · C 를 같이")를 집약 모형의 전극별 두 매개변수(C̄dl · k̄0)로 이미 하는 구성 — 전극 배정이 가정이라는 단서와 함께 · 후보 메모 하나**

`raw/papers/lu2022_nondestructive-eis-lumped-dfne-parameter-estimation.md` (Lu · Trimboli · Fan · Wang · Plett 2022, *J. Electrochem. Soc.* 169, 080504 — 27호 [28] 지목, **4차 묶음 파일 56**).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | **전극별 C̄dl^r · R̄ct^r(k̄0,j^r) · R̄dl^r · R̄f^r 를 한 TF 모형에서 같이** — 19 SOC · 완전지 2전극 · 단 배정 = τ 순서 가정 · C̄dl = CPE 계수(n_dl 0.90–0.92) · 노화 축 0 | ⚠ 구성만 |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 0 — `[인쇄]` "To compute the scaling factors, we require knowledge of cell internal dimensions which can be found via teardown if desired" | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 25 °C 하나 · `C` 값은 있으나 상한 검사 0 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 같은 셀의 펄스[6] · 방전[5 · 7] 이 연재에 있으나 이 편 안 EIS ↔ 시간 영역 교차 0(`[인쇄]` "planned for future publications") | ⚠ 연재 단위로만 |
| 율 스윕 · `J^T J` 줄 | — | 펄스 시험의 SOC · 율 의존 순간 저항(연재 [6] · 그림 16) · "nonlinearly identifiable" 명제 · `J^T J` 0 | ⚠ 명제만 |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[해석]`)

- ① `[인쇄]` 그림 1 "R̄ct = RT/(F²ṅ̄0) = RT/(F²Σṅ̄0,j)" — R̄ct 가 전극 전체 교환율의 역수라 **k₀ · A_eff 곱이 k̄0,j 하나로 묶여 있다**(27호 ③ `i₀ · A` 의 집약판).
- ② `[인쇄]` 식 [1] 우변 인자 "a_sALC_dl" — 이중층 용량도 **같은 활성 계면 총면적**을 곱으로 가진다 ⇒ `[해석·대수]` **k̄0/C̄dl 는 면적에 불변**(k₀/C_dl) · A_eff 손실은 둘을 같은 비율로 · 순수 k₀ 손실은 k̄0 만 · 계면층 성장은 R̄f(또는 k̄0) 만 — 95호 정규화 DFN 의 `(k̂₀, R̂_f)` 곱 일정 서명과 같은 자리의 **소신호 채널판**(막 저항 대신 이중층 용량이 둘째 서명). 면적의 **절대값**은 C_dl(면적당)을 모르므로 안 나오고, 노화 축에서 **변화비** C̄dl(N)/C̄dl(0) = A_eff(N)/A_eff(0) 만 나온다(면적당 C_dl 불변 가정 위).
- ③ `[인쇄]` "the impact of R_c and 1/κ̄^s on the full-cell impedance are identical" — 옴 직렬의 **합 축퇴** · `[해석]` R̄f^n 도 같은 골짜기(같은 모형 합성 전체 집합 R_c +0.64 ↔ R̄f^n −≈0.6 mΩ `[도표·화소]`) — 곱이 아니라 합이지만 "같은 관측 자리에 두 원인" 의 구조는 같다.

### ⚠ 이것이 곱을 푼 것은 아니다

- ① 이 편에 노화 축이 없어 변화비를 잰 적이 없다. ② 두 계면의 전극 이름이 τ 순서 **가정**이고(`[인쇄]` "we simply assume") 실셀 최종 C̄dl 은 DRT 초기값과 크기 순서가 뒤집혔다(음극 ≈4.0 → 10 F · 양극 77.7 → 5.38 F) — 전극을 잘못 붙이면 면적 손실이 다른 전극에 배정된다. ③ CPE(n < 1)에서 C̄dl 은 F·s^(n−1) 계수라 면적 비례가 n 과 섞인다(표 VI 단위는 "F"). ④ 위 ② 는 모형 정의 위의 우리 대수다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (캬)): **"집약 모형 EIS 의 전극별 (C̄dl, k̄0) 쌍은 면적 손실이면 같은 비율로 · k₀ 손실이면 k̄0 만 움직인다 — 처방 1단계의 집약 모형판. 조건: 전극 배정을 측정으로(대칭셀 · 3전극 — 51 · 16 · 18호) · n_dl 고정 또는 함께 보고 · 노화 축 반복 · 같은 SOC."**

## ★ 처방의 여든 번째 적용 (2026-10-02, `assb` 97호 — 실험 · 압력 의존 OCV(In ‖ LTO · LCO ‖ In) + 운전 축 응력(상대극 교체 · 로드셀) + 혼합 양극 · 열화 · 접촉 측정 0) — **적용 불가(접촉 · 노화 0) · 처방 표 새 줄 0 · 대신 마흔다섯 번째 적용(62호)이 세운 압력 채널 곱 `ΔP = k_eff · Σ Δh_e` 의 세 인자를 같은 지면이 수치로 보인다 · 후보 메모 하나**

`raw/papers/koerver2018_chemo-mechanical-expansion-molar-volume-ocv-pressure-stress.md` (Koerver · Zhang · de Biasi · Schweidler · Kondrakov · Kolling · Brezesinski · Hartmann · Zeier · Janek 2018, *Energy Environ. Sci.* 11, 2142 — 원장 최다 지목 13 편, **4차 묶음 파일 57**).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 0 | ❌ |
| **3단계** (19호) | `Ea` · `C` 상한 | 25 °C 하나 | ❌ |
| **4단계** (20 · 24호 줄) | 시간 영역 · 같은 시편 | 같은 셀의 전압 + 응력 시계열(그림 4 · 5 · S6) — 압력이 시간 영역 둘째 관측 · 노화 축 0(≈15 사이클 · 진폭 추세 분석 0) | ⚠ 구성만 |
| 율 스윕 · `J^T J` 줄 | — | 0.1C ↔ 0.25C 진폭 감소(`[도표]` ×10⁵ Pa — LCO ≈0.55–0.65 → ≈0.35–0.4 · Li ≈14 → ≈10.5 · 흑연 ≈6.2 → ≈4.5) — 통과 전하를 따르는 것으로 읽힘 · `J^T J` 0 | ⚠ 표본만 |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[해석]`)

- ① `[인쇄]` 그림 1(c) · 식 (11) "Δp = −ε_vol·K" — 측정 응력은 부피 변형 × 체적 탄성률 ⇒ `[해석]` 진폭 = `k_app` × (활성 질량 × Δx × V̄m) — 활성 몫 감소(LAM · 고립)와 공극 · 접촉 변화(`k_app` 변화)가 같은 진폭에 곱으로(62호 곱의 같은 자리).
- ② `[인쇄]` "part of the volume change goes into pore filling, part into strain" · "the stress response is unique to the chosen solid electrolyte(s) and electrode combination(s) and is determined by microstructure, processing and homogeneity of the materials" — 저자 자신이 `k_app` 의 셀 · 미세구조 의존을 인정한다.
- ③ `[재현·가정]` 겉보기 `k_app` = Δσ11/Δh **0.085–0.40 MPa µm⁻¹**(같은 장치 · 같은 10 Nm · 셀마다 ≈×5) ↔ 셀 탄성 `K_eff/h` ≈44(SI 21.8 GPa ÷ 500 µm) — 1/110–1/510 · 기저 표류(−4 MPa / 90 h) ≈70–90 × 양극 신호 · 상대극 몫 ×11–33.

### ⚠ 이것이 곱을 푼 것은 아니다

- ① 노화 축 0 — `k_app(N)` 도 진폭(N)도 추적하지 않았다. ② `k_app` 는 우리 `[재현·가정]`(그림 2a 부피 % · SI 밀도 · ∅6 / ∅10 mm · 이론 몰질량). ③ 기저선 · 표류 보정 규칙 미인쇄 — 양극 진폭은 보정의 산물이다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (하)): **"압력 진폭을 LAM · 활성 분율 대리로 쓰려면 ① 같은 셀의 `k_app`(무전류 하중 계단 등) ② 기저선 · 표류 규약(원시 신호 공개) ③ 상대극 몫(무변형 상대극 · 상대극 교체)을 먼저 — 마흔다섯 번째 적용 경고 행의 정량판(97호: ≈×5 · 1/110–1/510 · 70–90 배 · ×11–33)."**

## ★ 처방의 여든한 번째 적용 (2026-10-03, `assb` 98호 — 상용 Li \| LiPON 3.62 µm \| LiCoO₂ 8.08 µm 박막 · 0.7 mAh · 3.36 cm² · 1D 모형(양극 쌍극 + 공통 β · 두 계면 BV + 이중층 · 기하 축전기 · 직렬 ρ_s) · DC 일곱 율 + 3.9 V EIS 한 상태 동시 적합 · 20 ℃ · 신품) — **입력 점검 대부분 ❌ · 1단계(R · C 같이)는 형식만 ✅ — 그러나 c_dl 이 기하 면적당이라 숨은 면적 인자가 k · c_dl 에 같은 배수로 들어가 R·C 가 면적 불변이다 · 처방 표 새 줄 0**

`raw/papers/raijmakers2020_thin-film-assb-model-double-layer-dc-ac-joint-fit.md` (Raijmakers · Danilov · Eichel · Notten 2020, *Electrochim. Acta* 330, 135147 — 4차 묶음 파일 58 · 26호 [10] · 37호 [14]).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 두 계면 R_ct(BV) + c_dl · EIS 한 상태와 DC 를 한 벌로 적합 | ⚠ 형식 ✅ — c_dl 은 **기하 면적당 적합값** · 음극 호는 측정에서 LiPON · 기하 축전기 호와 겹침(τ 비 0.72) · 면적 변화 · 노화 0 |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 평판 박막 = 기하 면적 계면(3.36 cm² 직접 측정 · 거칠기 미검사) · 셀 수 미인쇄 | ⚠ 재료만 — i₀ᵖ 0.470 mA cm⁻²(x 0.51) · c^p_dl 0.53 µF cm⁻² 은 적합 자릿수(측정 아님) |
| **3단계-a** (19호) | `Ea` | 20 °C 한 점 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | `[재현·가정]` 등가 유전 두께 c^n_dl 0.67–2.2 µm · c^p_dl 22–72 nm | ⚠ 우리 계산 — c^n_dl 이 공간전하층 범위 밖 |
| **4단계** (20 · 24호) | 시간 영역 | 이완 2 h(그림 1 h) · 여섯 율 — 적합 자료였는지 미인쇄 | ⚠ |
| 율 스윕 · `J^T J` 줄 | — | 일곱 율(외삽 EMF 에 씀) · `J^T J` 0 | ⚠ 다른 질문 |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[해석]`)

- ① `[인쇄]` 식 (9) · (11) "j_0 = F k_s (…)" — 전류는 **기하 면적 A**(각주 a 직접 측정)로 나눈 밀도이고 실제 계면 면적 변수가 없다 ⇒ `[해석]` 거칠기 · 부분 박리는 k₁ˢ · k₂ˢ 의 이름으로 들어간다(91호 식 8 의 `A·k₁ˢ` · 26호 §2-2 와 같은 곱).
- ② `[인쇄]` 표 2 "c^i_dl — Double layer capacity per unit area of electrode i" ⇒ `[해석·대수]` 같은 숨은 면적 인자가 c_dl 에도 곱해져 **R_ct·C_dl 면적 불변** — 1단계가 면적 손실을 'R ↑ · C ↓ 같은 비' 로 읽으려면 c_dl 이 실제 계면 면적에 비례한다는 truth 쪽 전제(R5)가 필요하고, 이 조상은 그 전제를 형식으로만 갖는다.
- ③ `[인쇄]` 각주 d "Calculated from the EMF voltage curve" ⇒ `[재현]` c_max = EMF 용량 ÷ (F·A·M·Δx 0.5) = 3.222×10⁴ — 활성 분율 · 접촉 몫이 있으면 이 한 수에 섞인다(`θ·Q` 자리 · 91호 a_max 와 같은 관행).

### ⚠ 이것이 곱을 푼 것은 아니다

- 열화 · 접촉 · 온도 · 면적 대조가 모두 0 인 신품 모형 편이다 — 위 자리는 **구조**이지 측정이 아니다. 등가 두께는 ε_r 를 c_geo 에서 역산한 가정(LiPON 만 ↔ LiPON + LCO) 위의 `[재현·가정]` 이다.
- 표기 규칙(✅ 2026-11-17 §3-b (려) — 처방 표에는 안 올림 · 정본 = 카드 새 제약 (98호) 4): **"축전기 항의 면적 기준(기하 · 실제 계면 · 전극 전체) · 물리 범위(등가 유전 두께) · 출처(측정 · 적합)를 값 옆에 적는다"** — 새 판단 거리 셋째.

## ★ 처방의 여든두 번째 적용 (2026-10-03, `assb` 99호 — 91호 박막 모형(Li \| Li₃PO₄ 1.5 µm \| LiCoO₂ 320 nm · 1 cm²) 위 축약 모형 · EKF 상태 추정 · 합성 플랜트 · 실험 0 · 신품) — **입력 점검 전부 ❌ / ⚠(모의만) · 곱은 F·A·k_pos 한 곱 · 추정기에 손잡이 0 → 곱의 어느 인자인지 · LAM 인지가 출력(SOC 편향)에서 안 갈린다 · 처방 표 새 줄 0**

`raw/papers/kim2019_assb-ekf-soc-estimation-weak-observability.md` (Kim · Lin · Abbasalinejad · Kim · Chung 2019, *Electrochim. Acta* 317, 663 — 4차 묶음 파일 59 · 12호 [62] · 37호 [21]).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 축전기 · 이중층 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 평판 박막 기하 면적 1 cm²(설계) 하나 | ❌ |
| **3단계-a** (19호) | `Ea` | T 미인쇄 · 등온 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 모의 펄스 이완(10C 1 분 + 4 분) · EKF 펄스 열 | ⚠ 모의만 — 이완이 A·k_pos 와 전해질을 가르는지 시험 0 |
| 율 스윕 · `J^T J` 줄 | — | 5 · 10 · 20C(모의) · EKF C_k 는 상태 야코비안(값 미인쇄) | ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[해석]`)

- ① `[인쇄]` 식 (17) "i₀,pos = FAk_pos(…)" — 면적 A 와 속도 상수 k_pos 가 **한 곱**으로만 들어가고 A 는 같은 값이 플럭스 경계(식 3 · 4 · 11)에도 들어간다 ⇒ `[해석]` 접촉 면적 손실은 이 모형에서 k_pos(또는 A 전체)의 이름으로만 표현된다(91호 식 8 · 98호 식 9 와 같은 자리). 표 1 머리 출처가 접촉 면적 손실 모의 편(Tian & Qi 2017 [15])이지만 이 편 모형에 접촉 변수는 없다.
- ② `[인쇄]` 표 2 k_pos ×1/100 → 모형 3 오차 0.0869 V · "these extreme parameters are typically not physically realistic" ⇒ `[해석]` A·k_pos 가 열화로 줄어드는 방향은 이 추정기 설계(α 0.5 해석 야코비안)의 근거가 무너지는 방향이다 — 신품 박막에서 '비현실' 인 값이 열화 셀에서는 시험 대상이 된다.
- ③ `[재현·가정]` 손잡이가 없는 추정기에서 곱의 변화(A_eff ×0.5 → 10C 중간 SOC Δη_ct ≈−2.9 mV)는 SOC 편향(OCV 평탄 −0.040 · SOC 0.4 위 −0.0044)으로 나온다 — **곱의 어느 인자인지(면적 ↔ k)도, 그것이 용량(LAM)인지도 추정기 출력에서는 갈리지 않는다**.

### ⚠ 이것이 곱을 푼 것은 아니다

- 열화 · 접촉 · 온도 · 면적 대조가 모두 0 인 신품 모형 + 합성 편이다 — 위 자리는 **구조**이고 측정이 아니다. A_eff ×0.5 예시는 i₀ 0.88 mA(중간 SOC · 10C) 한 점 위의 `[재현·가정]` 이다.
- 표기 규칙(✅ 2026-11-17 §3-b (벼) — 처방 표에는 안 올림 · 정본 = 카드 새 제약 (99호) 1): **"상태 추정기의 SOC 오차를 접촉 · LAM 진단 신호로 쓰기 전에, 그 추정기가 접촉 · 용량을 상태 · 매개변수로 두는지와 평탄 창에서의 편향 증폭(1 / \|dE/dSOC\|)을 적는다"** — 새 판단 거리 첫째와 묶는다.

## ★ 처방의 여든세 번째 적용 (2026-10-03, `assb` 100호 — 99호 계열 박막 모형(Li \| Li₃PO₄ 1.5 µm \| LiCoO₂ 320 nm · 1 cm²)의 축약 모형(ROM — Laplace → 3차 Padé → 포물선 · 삼차식) · 원 PDE 대조 · 인용 실험 · 신품) — **입력 점검 전부 ❌ / ⚠(모의 · 인용만) · 면적 A 가 i₀ 의 A·k_pos 와 용량 극 · 수송 이득에 같은 값 · 양극 묶음은 면적 ↔ 두께 축척 한 방향 · 처방 표 새 줄 0**

`raw/papers/deng2021_assb-reduced-order-model-pade-polynomial.md` (Deng · Hu · Lin · Xu · Li · Guo 2021, *IEEE Trans. Transp. Electrif.* 7(2), 464 — 4차 묶음 파일 60 · 26호 [16] · 37호 [29]).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 축전기 · 이중층 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 평판 박막 기하 면적 A = 1 cm²(설계) 하나 | ❌ |
| **3단계-a** (19호) | `Ea` | T 미인쇄 · 등온 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 축척 UDDS 두 번(모의) · 주파수 응답(모의) | ⚠ 모의만 — A·k_pos 를 수송과 가르는 시험 0 |
| 율 스윕 · `J^T J` 줄 | — | 1 · 2 · 5 · 10C(모의 · 표 V) + 6.4 · 12.8 · 25.6C(인용 실험) · 적합 0 | ⚠ 모의 + 인용 / ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[해석]`)

- ① `[인쇄]` 식 (7) "i₀,pos = −FAk_pos(…)" · 표 II "1/(AFL_p)" · 표 III "L_e/(4AD_Li⁺F)" — 면적 A 가 교환 전류의 곱 **A·k_pos** 와 용량 극 · 수송 이득에 **같은 값**으로 들어간다 ⇒ `[해석]` 이 꼴에서 접촉 면적 손실은 'A 를 줄인다' 로만 쓸 수 있고, 그러면 용량 · 수송 · 동역학이 함께 움직인다 — 접촉만의 손잡이는 없다(99호 식 17 · 91호 식 8 · 98호 식 9 와 같은 자리의 축약판).
- ② `[재현·대수]` 양극 묶음 셋(1/(AFL_p) · L_p²/D_Lis · A·k_pos)은 (A, L_p, D_Lis, k_pos) → (λA, L_p/λ, D_Lis/λ², k_pos/λ) 에서 그대로다 — **면적 손실(A ↓)과 두께 · 활물질 손실(L_p ↓)은 D_Lis · k_pos 를 모르면 양극 출력에서 갈리지 않는다**(둘을 고정하면 서명이 다르다). 그 방향을 고정하는 것은 전해질 쪽 이득 L_e/(4AFD_Li⁺)(A·D_Li⁺ 곱)뿐이라 전해질 수송을 따로 알아야 한다.
- ③ `[인쇄]` 37호(같은 3차 Padé 계열 — 37호 digest 전사)는 A_eff 를 BV 분모에만 넣었다 ⇒ `[해석]` 그 A_eff ↔ k_p 정확 대칭(37호)은 이 편 식 (7) 의 A·k_pos 한 곱을 BV 쪽으로 옮긴 것이다 — 축약 모형 계보에서 '접촉 손잡이' 는 붙인 자리(용량 극 · 수송 · BV)를 적지 않으면 정의되지 않는다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 열화 · 접촉 · 온도 · 면적 대조가 모두 0 인 신품 모형의 축약 편이다 — 위 자리는 **구조**이고 측정이 아니다. 축척 대칭은 인쇄 식 · 표 위의 우리 대수(`[재현·대수]`)이고, 이 편은 그것을 말하지 않는다.
- 표기 규칙(✅ 2026-11-17 §3-b 일괄 — 부모와 같이 · 처방 표에는 안 올림 · 정본 = 카드 새 제약 (100호) 3): **"축약 모형(전달함수 계수)에서 곱을 볼 때 면적 A 가 어느 이득에 들어가는지(용량 극 · 수송 · 교환 전류)와, 두께 L_p 가 용량 극과 확산 시간에 함께 들어가 면적 ↔ 두께 축척 방향이 남는지를 적는다 — 'A_eff 손잡이' 를 붙인 편이면 붙인 자리를 적는다."**

## ★ 처방의 여든네 번째 적용 (2026-10-03, `assb` 101호 — ⚠ 액체 전해질 모형 원전(LiPF₆ 두 운반체 Nernst–Planck + 전기중성 + 중성 이온쌍 해리) · ASSB 아님 · 26 · 91 · 98 · 100호 SE 수송 식의 유도처) — **입력 점검 ❌ 다섯 · 4단계 ✅(모의) — 정상 묶음 x = I·L/(4F·A·c₀·D₊) 를 시간 척도 L²/D 가 깨는 원전 안 표본 · 면적(전류 밀도) ↔ 염 농도는 정확 대칭(시간 영역으로도 안 깨짐)**

`raw/papers/danilov2008_liquid-electrolyte-transport-electroneutrality-dissociation.md` (Danilov · Notten 2008, *Electrochim. Acta* 53, 5569 — 4차 묶음 파일 61 · 26호 [20] · 91호 [27] · 98호 [28] · 100호 [26]).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 이중층 · 축전기 0(전해질만) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | A = 2×10⁻² · 8.9×10⁻³ m²(표 1 설계값) 하나씩 | ❌ |
| **3단계-a** (19호) | `Ea` | 25 °C 한 점 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 켬 · 끔 과도(식 31–42 · 그림 8 · 11) · 액체 측정 하나(그림 9) | ✅ 모의 — `[재현]` 그림 11(C) 시간 경과가 x 묶음 안 L 을 I/A · c₀ · D₊ 와 가름(RMS 0.83 ↔ 5.49 · 6.92 · 5.86 mV) |
| 율 스윕 · `J^T J` 줄 | — | 1C(그림) · 0.1C(식 38 문장) · 0.4C(그림 9 — 다른 셀) · 적합 0 | ⚠ / ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[인쇄]` 식 (37) η_ss 는 x = IL/(4FAc₀D₊) 하나의 함수 · "independent on DPF6−" ⇒ `[재현·대수]` 완전 해리 모형의 **모든 출력은 I/(A·c₀) · L · D₊ · D₋ 로만** 들어간다 — **면적(전류 밀도) ↔ 염 농도 정확 대칭**(그림 11(A) 조건 두 변경 RMS 12.14 = 12.14) · 정상 값은 x 한 묶음. `[해석]` 접촉(면적) 손실이 전해질 쪽에 '국소 전류 밀도 ↑' 로만 들어가는 모형이라면, 정상 전해질 과전압에서 그 손실은 두께 ↑ · 염 농도 ↓ · D₊ ↓ 와 갈리지 않고, 과도 시간으로도 염 농도 ↓ 와는 갈리지 않는다.
- ② `[재현]` 같은 x 의 한 매개변수 변경 넷을 그림 11(C)(해리 δ 0.70) 시간 경과가 가른다 — 시간 척도 L²/D_amb 는 L 만 움직이기 때문이다(L 0.83 ↔ I/A 5.49 · c₀ 6.92 · D₊ 5.86 mV RMS) · I/A ↔ c₀ 는 해리 평형(k_d ∝ c₀)으로만 조금 갈린다((C) 5.49 ↔ 6.92 · (B) 1.75 ↔ 1.82). ⇒ 처방 4단계(시간 영역)가 정상 묶음을 깨는 원전 안 표본이고, 남는 정확 대칭(A ↔ c₀)은 시간 영역으로도 안 깨진다.
- ③ `[인쇄]` 식 (32) η₀ ∝ IL/(A·c₀·(D₊ + D₋)) · 식 (42) η_down/η_ss = t₊ — 켜는 순간 · 끄는 순간 값은 정상 묶음과 **다른 묶음**(전도도 · 운반수)을 본다 ⇒ `[재현·대수]` 세 관측(η₀ · η_ss · η_down)이면 c₀ · L · A 를 알 때 D₊ · D₋ 를 가른다(완전 해리 · 이상 · 정상 도달 조건 — 해리 판에서는 식 42 가 0.445 ↔ t₊ 0.4 로 깨짐).

### ⚠ 이것이 곱을 푼 것은 아니다

- 액체 · 접촉 · 열화 0 인 모형 원전이다 — 위 자리는 **구조**이고 측정이 아니다. x 묶음 가르기는 그림 화소 판독(±0.9 mV/px) 위의 우리 재풀이이고(한 매개변수 변경 넷 · 동시 변경 미시험), 저자가 무엇을 바꿨는지는 인쇄 0 이다.
- 표기 규칙(✅ 2026-11-17 §3-b 일괄 — 부모와 같이 · 처방 표에는 안 올림 · 정본 = 카드 새 제약 (101호) 5): **"정상 묶음이 같은 두 가설을 과도(켜고 끄는 순간값 · 이완 시간 척도)로 가르는 시험 — 101호 그림 11 이 x 묶음 안의 L ↔ I/A · c₀ · D₊ 를 시간 척도로 가른 원전 안 표본 · 단 면적 ↔ 염 농도 같은 정확 대칭은 시간 영역으로도 안 깨진다"**.

## ★ 처방의 여든다섯 번째 적용 (2026-10-03, `assb` 102호 — ⚠ 액체 전해질 셀 LCO 박막 확산계수 측정(CV · GITT · PITT · EIS + PEO 정제 σ) · ASSB 아님 · 26호 '독립 대조' · 98호 [31]) — **입력 점검 ❌ 셋 · ⚠ 셋 · 4단계 ✅(관측) — 측정 D̃ 는 D̃·(S/Vm)² ↔ D̃/L² 두 곱으로만 읽히고, 그 곱을 가르려던 시간 영역이 같은 막에서 서로 맞지 않는다(EIS τ ≈8–30 s ↔ GITT · PITT 1400–3400 s)**

`raw/papers/xie2008_lco-thin-film-orientation-diffusion-gitt-pitt-eis.md` (Xie · Imanishi · Matsumura · Hirano · Takeda · Yamamoto 2008, *Solid State Ionics* 179, 362 — 4차 묶음 파일 62 · 26호 [23] · 98호 [31]).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS 반원 셋(값 인쇄) · 용량 인쇄 0 — `[재현]` C_lf 0.70 F | ❌(우리 계산만) |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 기하 면적 8×8 mm(노출 면적 미인쇄) 하나 · 실면적 0 | ❌ |
| **3단계-a** (19호) | `Ea` | 정제 σ 네 점(50–80 °C · 굽음) — 막 0 | ⚠(다른 시료) |
| **3단계-b** (19호) | `C` 물리 상한 | `[재현]` C_lf ↔ 막 삽입 용량 ×1.4 | ⚠(우리 계산) |
| **4단계** (20 · 24호) | 시간 영역 | GITT(√t) · PITT(지수) · EIS(주파수) — 같은 막 · 같은 전위 | ✅ 관측 — `[재현·가정]` 시간 상수가 방법끼리 안 맞음(×≈50–430) |
| 율 스윕 · `J^T J` 줄 | — | CV 0.05–10 mV s⁻¹(Ip ∝ v^½ — 확산 · 저항 지배 2상 R 301–348 Ω 두 모형이 같은 다섯 점을 닫음) · 적합 0 | ⚠ / ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[인쇄]` 식 (1) · (2) · (5) 는 D̃ 에 (Vm/S)²(CV 는 1/S²)를, 식 (4) 는 L² 를 곱한다 ⇒ `[재현·대수]` GITT · EIS · CV 가 읽는 것은 **D̃·(S/Vm)²**(29 · 86호의 `D·S²` 곱 — 면적 ↔ 확산계수) · PITT 가 읽는 것은 **D̃/L² ∝ 1/τ**(28호 `τ_d`) — 이 편은 두 곱을 같은 가정 기하(S 0.64 · L = 질량/이론 밀도 — 미인쇄)로 풀었다. `[해석]` 배향 비 ×12–212 중 PITT 의 ×19 는 L² 환산이고, GITT · EIS · CV 의 비는 '두 막의 실면적 = 같은 기하 면적' 위다(원시 τ 비 ×2.4–4.7).
- ② `[재현·가정]` 4단계(시간 영역)가 같은 막에서 두 곱을 서로 대조할 수 있는 자리인데 — EIS 의 무릎 · 저주파 용량은 전 막 τ ≈8–30 s 를, GITT · PITT 는 L²/D ≈1400–3400 s 를 준다(반사 경계 · L = 두께 가정). ⇒ 곱을 푸는 대신 **'측정 D̃' 가 방법 라벨이라는 것**을 드러낸다.
- ③ `[인쇄]` 식 (6)–(8) σ = Z²F²(D̃/ϕ)C/RT — `[재현]` ϕ(공공 δ 기준 — 그림 13(a) 비 0.7–1.3)와 C(Li 상수 — 그림 14 − 13(b) 5.301 dex)의 종이 어긋난 곱이 σ 에 1/δ 를 남긴다 · 일관식 σ = F·D̃/(Vm·dE/dδ) 도 여전히 D̃ ∝ 1/S² 를 품어, σ 대조는 면적 곱을 가르지 않는다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 액체 셀 · 접촉 · 열화 0 인 측정 편이다 — 위 자리는 **측정 역모형의 구조**이고 접촉 손실의 측정이 아니다. 시간 상수 대조는 화소 판독 · 반사 경계 유한 Warburg · L = 두께 가정 위의 우리 계산이고, 저자는 그 대조를 하지 않았다.
- 표기 규칙(✅ 2026-11-17 §3-b (료) — 처방 표에는 안 올림 · 정본 = 카드 새 제약 (102호) 2): **"같은 막 · 같은 전위의 두 측정(EIS 무릎 · 저주파 용량 ↔ GITT/PITT L²/D)이 주는 전 막 시간 상수의 폐합 검사 — 안 맞으면 '측정 D' 는 방법 라벨이라 적합값 대조 기준으로 쓰지 않는다(102호 ×≈50–430)"**.

## ★ 처방의 여든여섯 번째 적용 (2026-10-03, `assb` 103호 — 무공극 박막 ASSB 역학–전기화학 결합 모형(NCM111 \| 고분자형 이원 SE \| 흑연 · COMSOL 5.5 · 실험 0) · 26호 [14] · 4차 묶음 파일 63) — **입력 점검 전부 ❌(모형) — 결합 항 V_str 은 기계 매개변수 여섯의 묶음 하나(A 0.186 V per Δx)로만 전압에 들어가 OCP 정규 용액 항과 같은 열이고, 헤드라인 응력 σxx 는 SE 강성 곱 · 전압 이득 ≈0 이며, 모형의 '용량 손실' 은 평형 몫의 차단 당김이라 시간 영역으로도 안 갈린다**

`raw/papers/shao2022_thin-film-assb-mechano-electrochemical-stress-partial-molar-volume.md` (Shao · Shao · Sang · Liu 2022, *J. Electrochem. Soc.* 169, 080529 — 4차 묶음 파일 63 · 26호 [14]).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS · 이중층 0 · 저항 = 모형 i₀ 뿐 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 1D 단위 면적 · 계면 "fully integrated" | ❌ |
| **3단계-a** (19호) | `Ea` | 등온 · T 하나(인쇄 333 K ↔ 계산 298 K — 우리 재현) | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 정전류 한 율 · 휴지 0 · 확산 τ 1.15 · 0.50 s ≪ 540 s | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 율 하나 · OAT 표 II(β · γ — 지표 = 충전 끝 용량) | ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[재현·대수]` 면내 구속(ε_yy = ε_zz = 0 · 식 37) 아래 V_str = A·Δx · A = (2/(9F))[E_c Ω_c² c_c^m/(1−μ_c) + E_a Ω_a² c_a^m (dy/dx)/(1−μ_a)] = **0.1858 V**(표 I · 선형 ±0.013 mV) — 기계 매개변수 여섯이 전압에 묶음 하나로만 들어가고, 그 꼴은 OCP 의 정규 용액(Frumkin) 항과 같다 ⇒ `[재현]` 다른 셀 곡선 [45] 에 대해 응력 진폭 ×2.17(≡ g 0.403 V)로 rms 35.6 → 11.7 mV — '전압이 맞는다' 는 결합 진폭도 그 구성(E · Ω · μ)도 정하지 않는다.
- ② `[재현·대수]` σxx = −K(Δl_c + Δl_a) ≈ −K_SE·(Ω · μ 가중 순 팽창) — 직렬 컴플라이언스의 99.87 % 가 고분자형 SE · 전압 몫 −0.008 / +0.016 mV ⇒ 헤드라인 응력(0.6 MPa)은 전압 관측에서 이득 ≈0(28호 예외 1 'β = 0' 과 같은 부류) — 압력을 재지 않으면 이 곱의 어느 인자도 셀 곡선에서 안 보인다.
- ③ `[해석]` 이 편의 '용량 손실'(Ωc 4.647 → −39 %)은 같은 Li 재고 · θ · Q_material · η(i) 불변에서 평형 항이 4.03 V 차단을 당긴 것(우리 닫힌 꼴) — 율 무관 · 휴지 불변이라 4단계(시간 영역)도 못 가르고, 가르는 조작은 응력을 바꾸는 것([[assb-pressure-reapplication-separation-test]])뿐이다 → 우리 쌍(`LAM_PE` ↔ 접촉 손실)에 셋째 혼동원 'LAM 처럼 보이는 응력 평형 몫'.

### ⚠ 이것이 곱을 푼 것은 아니다

- 모형 편 · 실험 0 · 열화 0 — 위 자리는 인쇄 식 위 대수와 층 평균 닫힌 꼴 재현(저자 그림 rms ≤0.6 mV — 단 T 298 K · i₀ c_Li⁺ mol L⁻¹)이다. 면내 GPa 응력이 실셀에서 유지되는지는 이 편 밖이고 크기는 그 가정에 매달린다(격자 기준 Ωc 면 V_str 18 mV).
- 표기 규칙(✅ 2026-11-17 §3-b (쵸) — 처방 표에는 안 올림 · 정본 = 카드 새 제약 (103호) 2): **"'용량 손실' 을 LAM · 접촉으로 배정하기 전에, 같은 Li 재고에서 차단 도달을 앞당기는 평형 항(응력 Ω σ^h/F · 압력 ∂E/∂p)의 몫 — 율 무관 · 휴지 불변 · 응력 조작으로만 움직이는 몫 — 을 표기한다(103호 −39 % 전부 · 면내 자유면 0)"**.

## ★ 처방의 여든일곱 번째 적용 (2026-10-03, `assb` 104호 — InLi \| argyrodite Li₆PS₅Cl \| LiCoO₂ 1D FEM 매개변수 쓸기(COMSOL 5.4 · 자기 측정 0 · 검증 = 서울대 화학과 Lim 연구실 제공 미출판 곡선 넷) · 26호 [9] · 4차 묶음 파일 64) — **입력 점검 전부 ❌ — 확산 손잡이는 묶음 τ = D/(n·L²) 로만 들어가는데 그림이 요구하는 길이(≈1 µm)는 인쇄 기하(200 µm)와 다르고, 열화 항 없는 모형의 사이클별 상태가 감쇠를 용량 스케일 + 저항형 손잡이의 미인쇄 조합으로 흡수했으며, 지표 Pearson R² 는 기준 · 정규화에 불변이다**

`raw/papers/ansah2021_assb-fem-parametric-sweep-thickness-diffusivity.md` (Ansah · Shin · Lee · Cho 2021, *Electron. Mater. Lett.* 17, 532 — 4차 묶음 파일 64 · 26호 [9]).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS · 이중층 0 · 저항 = 모형 i₀ · SE 수송 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | A 7.8×10⁻⁷ m² 하나(∅10 mm 셀과 ×100 의심 — `[해석]`) · 대조군 0 | ❌ |
| **3단계-a** (19호) | `Ea` | 298 K 하나 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 정전류 방전만 · 휴지 0 · 실험 = 0.1 C 하나 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 모형 율 셋(0.1 · 0.5 · 1 C) · OAT 네 축 — 실험 자료 위가 아님 | ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[재현·대수]` 평면 정전류 확산의 출력은 **τ = 3600·D/(n·L²) 하나**(이용률 u(τ)) — D ↔ L² ↔ 율이 한 묶음이다. 그림 8(D 쓸기)과 그림 3(L 쓸기)은 같은 묶음의 두 축이어야 하는데, 인쇄 기하(L 200 µm)로는 그림 8 이 나올 수 없고(0.1 C 이용률 0.12 % — `[재현·가정]`) 그림 8 이 주는 길이(≈1.0 µm)는 그림 3 의 L_c(100–600 µm)와 무관하다 ⇒ **'확산이 성능 한계' 는 D 와 숨은 길이의 묶음 D/L_eff² 에 대한 명제**이고, 그 길이는 지면에 없다.
- ② `[도표·화소]` 그림 7: 용량 = 0.0436·(C_max − 218) · 처음 ≈10 mAh g⁻¹ 전압 불변 — C_max 는 **용량 스케일(LAM 형) 손잡이**다. 그림 2 의 사이클별 감쇠를 C_max 로만 맞췄다면 감쇠 전부가 'LAM 형' 으로 배정되는 구성인데, 사이클별 모형은 처음부터 60–130 mV 낮다 ⇒ **감쇠가 용량 스케일 + 저항형 손잡이의 미인쇄 조합으로 흡수됐다** — 같은 끝 용량(모형/실험 0.985–1.003)을 주는 조합은 여럿이고(곱 축퇴의 실례), 고른 조합이 지면에서 지워졌다.
- ③ `[해석]` 검증 지표 Pearson r² 는 상수 이동 · 척도에 불변 — **전위 기준(InLi ↔ Li 0.62 V) · 질량 정규화의 차이를 못 본다**. 곡선 모양이 같으면 '기준 · 정규화' 조합의 축퇴가 지표 수준에서 열려 있다(4단계 이전 — 관측 정의의 축퇴).

### ⚠ 이것이 곱을 푼 것은 아니다

- 모형 편 · 실험 셀 정보 0 · 저자 구현 미공개 — 위는 인쇄 식 위 대수, 평면 확산 상한(해석 급수), 래스터 화소 판독이다. 저자 계산의 구조(입자 · 공극)와 사이클마다 바꾼 것을 정하지 않았다.
- 표기 규칙(✅ 2026-11-17 §3-b (툐) — 처방 표에는 안 올림 · 정본 = 카드 새 제약 (104호) 1): **"열화 항 없는 모형의 다사이클 '검증' 이면 사이클마다 바꾼 손잡이를 먼저 적는다 — 바꾼 것이 용량 스케일(C_max · 활물질 양 — LAM 형)인지 저항형(D · k · SE)인지가 곧 숨은 모드 배정이다(104호: 인쇄 0 · Q 5 mAh g⁻¹ 에서 60–130 mV 차 — C_max 하나로는 안 남)"**.

## ★ 처방의 여든여덟 번째 적용 (2026-11-17, `assb` 105호 — CAM\|LLZO 사이클 축 박리: DFT 계면 파괴 에너지 하나(NMC622 \| LLZO 2.0 J m⁻²) + 2D 삼각 격자 스프링 메조 모형(평면 양극 판 100 nm \| LLZO GI · GB 200 nm · x 양끝 정변위) · 자기 측정 0 · 실험 대조 = Wang 2019 R_ct · 53 · 75 · 83 · 94호 지목 · 5차 묶음 #1) — **접촉 손실이 계면 면적 하나로만 들어가 출력에서 i₀ 와 곱(R_ct = (A₀/A_f)·RT/(i₀F))이고, 모형은 둘을 구성(역학이 면적을 계산)으로만 가른다 — 결손은 η 형인데 NMC 는 Tafel 영역이라 박리 몫이 율 무관 상수 이동이다**

`raw/papers/barai2021_cathode-llzo-delamination-lattice-spring-capacity-fade.md` (Barai · Rojas · Narayanan · Ngo · Curtiss · Srinivasan 2021, *Chem. Mater.* 33, 5527 + SI — 계보가 '유일한 `θ(N)` 모형 원전' 으로 지목한 편).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | R_ct 만(식 1) · 이중층 · 축전 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 모형 안에서 A_f/A₀(박리 분율)를 계산 — 면적을 아는 판(모형) · 실험 면적 0 | 부분(모형 안) |
| **3단계-a** (19호) | `Ea` | T 300 K 하나 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | CCCV/CC 만 · 휴지 · 이완 0 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 모형 율 넷(1 · 3 · 5 · 7 A m⁻²) · i₀ 넷(그림 S4) — 박리 그대로 · 감쇠만 움직임 · NMC i/i₀ 5–35(Tafel) | 부분(모형 안 · 영역 조건 — 아래 ②) |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[인쇄]` 식 (1) **R_ct = (A₀/A_f)·(R_g T/i₀F)** · SI "Broken lattice spring elements cannot carry force or transfer ions … decreases the electrochemically active surface area" — 박리는 i₀ 와의 **곱 A_f·i₀** 로만 저항에 들어간다. `[재현·대수]` 남은 면 전류가 고르면 I = A_f·i₀·g(η) 라 η 는 I/(A_f i₀) 하나에 매달린다 — 방전 곡선에서 박리 d 와 i₀ 의 (1 − d) 배 감소가 같다. 이 편은 둘을 **구성으로만** 가른다(역학이 d 를 계산 · 그림 S4 — i₀ ×26 에도 d 0.75–0.82). 37호 `A_eff · k_p` 의 forward 실례 · `LAM_PE`(용량 스케일)는 자리 0(평면 판 하나 · 고립 0).
- ② `[재현·대수]` NMC 는 i₀ 0.2 A m⁻² · 1–7 A m⁻² → i/i₀ 5–35 의 Tafel 영역 — 박리 몫 Δη ≈ (2RT/F)·ln(A₀/A_f) 는 **전류와 무관한 상수 이동**(그림 8(a) 분율 0.820 · 0.614 · 0.658 · 0.574 로 86.8 · 49.0 · 55.4 · 44.1 mV)이고 감쇠는 16.97 → 19.28 mAh g⁻¹(×1.14 / 전류 ×7). ⇒ 위 '율 스윕' 줄이 면적형 접촉 손실을 율 의존 결손으로 드러내려면 **선형 영역(i ≪ i₀·A_f/A₀)** 이 필요하다 — d 0.82 면 0.036 A m⁻²(`[재현·가정]` 100 nm · ρ 4.75 g cm⁻³ 외부 값 → ≈0.4 C 상당). Tafel 영역의 율 쓸기에서는 율 무관 결손(물질 손실)처럼 읽힌다. 이 편 인쇄 설명 "η_intf = i_app·R_intf"(선형)는 자기 동역학 영역과 맞지 않는다.
- ③ `[해석]` 사이클 축에서는 같은 면적 증분이 ln(A₀/A_f) 를 점점 크게 키운다(A_f 0.18 → 0.09 에 +36 mV) — **용량 궤적의 계단 · 가속은 박리 궤적의 모양이 아니다**. 곱의 한쪽(A_f)이 N 에 따라 움직이는 표본에서 출력 궤적만으로는 A_f(N) 와 i₀(N)(이 편이 뺀 상호확산 · 계면층 — 결론 "other mechanisms can lead to impedance growth … interdiffusion")의 몫도 가를 수 없다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 모형 편 · 측정 0 · 한 실현(같은 조건 그림 사이 산포 NMC 16.97 ↔ 11.50 · LCO 2.97–6.35) · 문턱 분포 미인쇄 — 위는 인쇄 식 위 대수 · 래스터 화소 판독이다. 저자 구현의 확산 식(인쇄 (C5) 는 시간 항 0) · 응력 항 Δμ 몫을 정하지 않았다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (랴)(투)): **"면적형 접촉 손실(`A_eff`)의 율 판별은 선형 영역(i ≪ i₀·A_f/A₀)에서만 — Tafel 영역에서는 박리 몫이 율 무관 상수 이동 (2RT/F)·ln(A₀/A_f) 라 율 스윕이 물질 손실과 가르지 못한다(105호: NMC i/i₀ 5–35 · 감쇠 ×1.14 / 전류 ×7)"**. 새 줄 0.

## ★ 처방의 여든아홉 번째 적용 (2026-11-17, `assb` 106호 — 박막 Li \| Li₃PO₄ \| LiCoO₂ 1D Newman(91호 Danilov 모형) + 접촉 면적비 γ + Persson 접촉 · 실험 0 · 원장 L173 · 5차 묶음 #2) — **입력 점검 전부 ❌ — 그러나 이 편은 곱의 '원형' 이다: γ 가 동역학에서 k_pos 와 정확한 곱(식 17)이고, 용량 채널(식 18 — '최악의 경우 물질 손실')에도 단독으로 들어가 면적형 LAM_PE 와 항등이며, 압력(Persson)은 γ 하나를 가역으로 움직이는데 그 사상은 같은 편 식 (22)–(23) 과 지수가 다른 식 (26) 위에 있다**

`raw/papers/tian2017_contact-area-loss-assb-simulation.md` (Tian · Qi 2017, *J. Electrochem. Soc.* 164, E3512 — 원장 L173 · 12 · 81 · 94 · 97 · 98 · 99 · 100 · 104 · 105호 지목).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS · 이중층 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | A₀ 1 cm² 'set' · γ 지정 · Persson γ(σ) = 면적 모형(측정 0) | ❌ |
| **3단계-a** (19호) | `Ea` | T 미인쇄 · 한 온도 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 정전류 방전만 · 휴지 0 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 모형 율 다섯 × γ 여섯(자료 아님) — 구별 신호의 정체를 보인다(② ) | ❌(자료) |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[인쇄]` 식 (17) i₀,pos = F·γ·A₀·k_pos·[…] — γ ↔ k_pos **정확한 곱**(따로 나오는 자리 0) → 계면 화학 열화(k_pos ↓ — 서론 'chemical effect')와 접촉 손실(γ ↓ — 'physical contact')은 과전압으로 같은 꼴. 37호 `A_eff ↔ k_p` 항등과 같은 자리이고 연도는 이 편(2017)이 앞이다.
- ② `[인쇄]` 식 (18) R_Lis = ν·i_pos/(n_e·F·γ) + "in the worst case … the loss of LiCoO2 material" → γ 는 용량 채널에도 단독으로(3.8 V 기울기 1). `[재현·대수]` 면적형 LAM_PE(ε)를 더하면 해는 γ·ε 에만 의존(정확한 항등) · γ 셀(율 C) = 면적 γA₀ 새 셀(율 C/γ) — 위 §정의의 '용량 채널 ① 로 깨는 길' 이 이 모형에는 없다. `[재현]` 그 등가로 그림 5a 의 γ 0.75 다섯 점을 γ = 1 점들만으로 ±0.3 %p 에 다시 낸다 ⇒ 고율 추가 손실(20 C 상대 0.710)은 '실효 율' 서명 — 면적형 LAM 도 같은 신호.
- ③ `[해석]` 압력(Persson · 탄성 · 무접착 · 이력 0)은 γ 하나를 가역으로 움직인다 — 이 모형에서 압력은 정의상 LAM_PE 까지 되돌리는 '다른 반응을 하는 자극' 이다. 그러나 그림 6 은 인쇄 식 (26)(1제곱)을 따르고(지수 0.498–0.500 · `[도표·화소]`) 같은 편 식 (22)–(23) 은 제곱을 준다(제곱이면 같은 입력에서 20 MPa 1.4 % — `[재현·가정]`) · 압력 계산과 전기화학 계산은 γ 구간이 겹치지 않는다(0.49–0.71 ↔ 0.75–1).

### ⚠ 이것이 곱을 푼 것은 아니다

- 모형 편 · 실험 0 — 인쇄 식 위 대수 · 그림 화소 판독 · 그 위의 등가 예측이다. 저자 구현(그림 3a 의 다른 계산 상태 포함)을 정하지 않았다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (먀)(랴)): **"접촉 손실 모형을 처방에 넣기 전에 접촉 변수가 용량 채널에 들어가는지(물질 손실로 정의했는지) 먼저 본다 — 들어가면 그 모형은 면적형 LAM_PE 와 항등이고 '접촉 ↔ LAM' 을 가르는 시험의 음성 대조로만 쓴다(106호: 식 18 · 그림 5a 등가 예측 ±0.3 %p)"**.

## ★★ 처방의 아흔 번째 적용 (2026-11-17, `assb` 107호 — NCM811 LEB(Li · LP47) ↔ ASSB(Li₆PS₅Cl · In/InLi · 무탄소 · ≈70 MPa) 첫 사이클 겉보기 D · R_ct · 5차 묶음 #3) — **곱 둘이 이름째 지면에 있다: 확산 쪽은 BET 신품 면적으로 푼 '겉보기 D'(인쇄 지수 1 ↔ Z_W 로 2), 전하이동 쪽은 BET 명목 면적당 R_ct(추론 · 인쇄 0) — 같은 전위에서 겹치면 A 가 약분되고, ASSB 첫 사이클은 면적 불변 · j₀ 저하로 닫히지만 액체셀 균열은 면적 하나로 닫히지 않는다**

`raw/papers/ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte.md` (Ruess 외 2020, *J. Electrochem. Soc.* 167, 100532 — 지목 18 · 29 · 38 · 56 · 82 · 87 · 93).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | R_ct(V) 충 · 방 · 두 셀(그림 4b) · C_dl 은 FMG 적합에 있으나 값 0 | 부분(R 만) |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | LEB(면적이 균열로 자라는 대조 — 추론 대상) · TF-LEB(평판 0.8 cm² · 350 nm · NCM333) · A₀ = BET 신품 | 부분 |
| **3단계-a** (19호) | `Ea` | 25 °C 하나 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | C 0 | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 정전류 이완(반무한 · 유한) ↔ EIS 같은 셀 — SI-4 ×0.44–2.17 | ✅(일치 ×2) |
| 율 스윕 줄 | `i → 0` 포함 | 4–200 mA g⁻¹ + 2.6 V 24 h(끝 전류 ≈10 % — 29호 조건) · 율 = 사이클 순서 · 총 용량 −12.6 %(30호 조건) | 부분 — 실패 조건 둘 |
| 39호 `R·φ` 줄의 GITT 판 (65호) | 같은 전극 두 면적 채널 | R̂_ct × √D̃^{s-i} — 같은 셀 · 같은 전위 | ✅(우리 재현) |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① **확산 곱의 지수** — `[인쇄]` D̃^{s-i} = D̃·A/A₀ ↔ `[인쇄]` Z_W = WRT/(n²F²Ac₀√D̃) → `[재현·대수]` D̃^{s-i} = D̃·(A/A₀)² = D̃·(θφ)²(A₀ = BET 신품 · 이 분말에서 BET ≡ r 3.1 µm 구 겉면) — **이 처방의 `D·A²` 를 저자가 '겉보기 D' 로 이름 붙인 표본**이고, 인쇄 지수 1 로 옮기면 면적 판정이 제곱만큼 커진다(액체/고체 4.13 V ×168 ↔ 면적 ×13).
- ② **R_ct 의 면적** — `[도표·화소]` 그림 3b 절대 127 Ω × 16.8 cm²(8.4 mg × 0.2 m² g⁻¹) = 2.13×10³ ↔ 그림 4b 2.20×10³ Ω cm²(×1.03 · 기하 ×22 · 인쇄 0 — 추론) → R̂⁻¹ ∝ **j₀·(A/A₀)** — 56호 j₀ 는 BET 명목 면적당 겉보기 값 · 50호(구 `3ε/r` · 접촉 ≡ 1)와의 10 % 일치는 명목 규약끼리 — 실접촉 j₀ 는 둘 다 아니다(50호 '면적 정규화 규약' 줄의 저항판 확인).
- ③ **공유 A 닫힘** — `[재현]` R̂·√D̃^{s-i} ∝ √D̃/j₀: ASSB 충 → 방 R ×1.68–2.01 ↔ D ×0.85–1.56 → 면적 손실 ≤8 % · j₀ ×0.40–0.61(저자 '계면층' ✅) / LEB ↔ ASSB 함의 j₀ 비 0.18–0.61(≤3.75 V) → 1.1–1.46(≥3.80 V) · ASSB 를 SOC 기준선으로 면적 몫 로그 41–54 %(저자 '균열 면적' 부분).
- ↳ **106호 항등(여든아홉 번째 적용)과 닿는 자리** (`[해석]`): 106호 모형에서 γ 는 동역학 곱(γ·k_pos)과 용량 채널(식 18 — '최악의 경우 물질 손실')에 같이 들어가 접촉 손실 ≡ 면적형 `LAM_PE`(해는 γ·ε 에만)였다. 이 편의 W(명목 질량 V–c 기울기 — θ 쪽)와 Warburg · R_ct(면적 쪽)는 그 두 쪽을 따로 읽고, 신품에서 다른 값을 준다(`[재현]` θ 비 ≥0.91 ↔ 면적 비 0.59–0.83 — 가정 넷 · 셀 하나씩). 가르는 것은 θ 형 ↔ φ 형이지 접촉 ↔ `LAM` 이 아니다(W 는 통째 고립과 참 `LAM` 을 같은 꼴 W/θ 로 본다) — 106호 후보 메모의 '음성 대조' 쪽이 아니라 관측 채널 쪽 표본. ⚠ 기호: 106호 `A/A₀` = γ(접촉 분율) · 이 편 `A/A₀` = 활성 면적 ÷ BET 신품(균열로 >1 가능).

### ⚠ 이것이 곱을 푼 것은 아니다

- 가정: D̃ 같음(액체 ↔ 고체 · 충 ↔ 방) · W 바름(측정 간 ×2 — D̃^{s-i} 에 제곱) · 반무한 창(LEB 그림 6a 에서 흔들림) · 화소 판독(JPEG ±2–3 %) · 셀 하나씩 · 첫 사이클. LEB 나머지 몫(로그 46–59 %)은 j₀ · 반무한 붕괴 · 적합 섞임 중 어느 것인지 못 가른다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (매)(료)): **"↳ 외부 액체 기준 줄(29호)의 실패 조건 — 액체 기준 셀의 면적은 균열로 자란다(첫 충전 ≈3.8 V 부터 · 방전에 남음): D_LIB 옆에 기준 셀의 균열 상태를 적는다(107호: √D 면적 비 1.2–1.7 → 3.6–12.8)"** · **"겉보기 D · 피복률을 옮길 때 면적 지수를 적는다(107호 인쇄 1 ↔ Z_W 2)"**. 새 줄 0(③ 은 '39호 `R·φ` 줄의 GITT 판(65호)' 의 적용).

## ★ 처방의 아흔한 번째 적용 (2026-11-17, `assb` 108호 — 고체 In–Li \| Li₃PO₄–Li₂S–SiS₂ 유리 \| LiCoO₂ 실험 편(1996) · 율 방전 V–log i(다섯 전류 × 두 충전량) · 3.7 V 정전압 감쇠 · SE 전도도 · 셀 하나씩 · 접촉 측정 0 · 5차 묶음 #4) — **입력 점검 ❌ 넷 · ⚠ 하나 · 율 스윕 ✅ — V–log i 직선의 절편은 OCV + b·log(i₀·a) 한 묶음(교환 전류 밀도 ↔ 접촉 면적 곱)이고, 기울기(−0.63 · −1.10 V/decade)는 단일 Tafel 의 3–13 배 · 충전량마다 ×1.7 달라 '전하이동 지배' 를 정하지 못하며, 완전지 첫 결손은 세 몫의 합으로만 보인다**

`raw/papers/takada1996_oxysulfide-glass-solid-state-lithium-battery.md` (Takada · Aotani · Iwamoto · Kondo 1996, *Solid State Ionics* 86–88, 877 — 지목 20 · 42 · 62 · 63 · 71).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 임피던스는 SE 전도도 둘(그림 1 유리 · 그림 2 Li\|glass\|Li) — `C` · 스펙트럼 · 전극 호 인쇄 0 · 완전지 EIS 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 전극 면적 0.785 cm² 인쇄 · 면적을 바꾼 대조 0 | ❌ |
| **3단계-a** (19호) | `Ea` | SE 벌크 Arrhenius 6 점(28–231 °C · Ea 미인쇄 — `[재현]` 0.32 / 0.35 eV) · 계면 `R` 의 `Ea` 0 | ❌(입력이 SE 벌크) |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 그림 9 정전압 감쇠(250 h) · 그림 4 펄스–휴지 적정(이완 곡선 인쇄 0) | ⚠(관측 있고 분해 0) |
| 율 스윕 줄 | — | 그림 7 — 다섯 전류(127–1020 µA cm⁻²) × 두 충전량(1 · 2 mAh) V–log i · 저자 판정 '전하이동 지배' | ✅(입력 있음) |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[재현·대수]` Tafel 영역이라 해도 V(i) = OCV(Q) − b·log₁₀[i / (i₀·a)](a = 활성 면적 분율 — 접촉 손실이 사는 자리)의 절편은 **OCV(Q) + b·log₁₀(i₀·a)** 한 묶음이다 — V–log i 직선은 교환 전류 밀도와 접촉 면적을 **곱 i₀·a 로만** 준다. 그림 7 인셋의 두 직선(1 · 2 mAh)은 절편과 기울기가 같이 움직여 이 묶음조차 한 값으로 서지 않는다.
- ② `[재현]` → `[해석]` 기울기 −0.63 · −1.10 V/decade 는 단일 BV 에서 2.303RT/(αF) 이고 충전량에 무관해야 한다 — 관측은 α_eff 0.094 · 0.054(통상 α 0.3–0.7 의 1/3–1/13)이고 충전량마다 ×1.7 다르다 ⇒ 직선성은 '전하이동 지배' 를 정하지 못하고, 충전량에 따라 커지는 손실(농도 · 수송형 — 저자가 1020 µA cm⁻² 에서만 인정)이 764 아래에서도 섞였다고 읽힌다. 네 점 · 0.78 decade · 2전극 합(양극 + 음극 + SE)이라 전극 배정도 0.
- ③ `[해석]` 완전지 첫 사이클 결손(≈1.8 mAh · 효율 ≈61.5 % — `[도표·화소]`)은 용량 채널에서 LLI(Li 재고) ↔ LAM_PE 류(LiCoO₂ 반쪽 첫 결손 ≈25 %) ↔ 상대극(In 반쪽 ≈13 %) 세 몫의 합이고, 기준극 없는 2전극 · 다른 셀 반쪽 대조 둘로는 그 합을 못 가른다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 그림 판독 · Tafel 모형 가정(우리) · 네 점 선형 적합 위의 대수다. 저자는 기울기 · α 를 인쇄하지 않았다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (주)): **"율 스윕의 V–log i 직선을 '전하이동 지배' 로 옮기기 전에 기울기 크기(2.303RT/αF — α 0.3–0.7 이면 85–200 mV/decade)와 충전량 불변(같은 셀 · 다른 충전량에서 같은 기울기)을 먼저 본다 — 108호: −0.63 · −1.10 V/decade · α_eff 0.09 · 0.05 · 1 ↔ 2 mAh ×1.7"**. 새 줄 0.

## ★ 처방의 아흔두 번째 적용 (2026-11-17, `assb` 109호 — β-Li₃PS₄ \| 무탄소 NMC622 \| Li 금속 CT 재구성 위 3D 해상 모형(BEST) + 자기 실험(율 · 충전 상태 EIS 1 · 11 사이클) · 박리 · 집전체 접촉 가상 수정 · 27 · 53 · 56 · 73 · 94호 지목 · 5차 묶음 #5) — **입력 점검 대부분 ❌ · 2단계 · 율 스윕은 모의 안에서만 ⚠ — 면적 손잡이는 기하(표면 복셀 비활성)로 따로 있으나 i00 는 θ = 1 로 첫 사이클 뒤 EIS 에 맞춘 곱이고, 저자가 계면층 ↔ 면적을 임피던스로 '못 가른다' 고 인쇄했으며, 3D 의 면적 효과는 균일 곱 법칙의 1/5–1/19 이다**

`raw/papers/neumann2020_interfacial-effects-thiophosphate-assb-model.md` (Neumann · Randau · Becker-Steinberger · Danner · Hein · Ning · Marrow · Richter · Janek · Latz 2020, *ACS AMI* 12, 9277 — 5차 묶음 #5).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 모형 C_DL 8×10⁻⁷ · 2×10⁻⁷ F cm⁻²(면적 기준 미인쇄) · 실측 EIS 두 상태 — 그림 12 주파수 0 → 11 사이클 `C` 판독 불가 · `[재현]` R·C 폐합은 기하 면적당일 때만(양극 3.0 ↔ 2.5 kHz) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 면적은 모형 안에서만(비활성 0–75 %) · 비표면적 값 미인쇄 · 실험 대조 0 | ⚠(모의) |
| **3단계-a** (19호) | `Ea` | 25 °C 하나 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 정전류 · EIS · 휴지 10 분 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 모의 율 셋 × 면적 넷 · 집전체 넷 — `j₀` 쓸기 0 | ⚠(한쪽 손잡이) |

### ★ 곱 문장 — 넷 (`[인쇄]` → `[도표·벡터]` → `[재현·가정]` → `[해석]`)

- ① `[인쇄]` 저자가 축퇴를 문장으로 인쇄한다 — "the formation of passivating phases has a similar influence on the impedance as the loss of particle contact area" · "the two mechanisms, and maybe others, superimpose" · 가를 실행 0 · 처방 = "Complementary measurement techniques".
- ② `[도표·벡터 → 재현·가정]` **3D 에서 면적 손잡이는 균일 곱이 아니다** — 호 폭 74.1 · 76.0 · 83.2 · 112.5 Ω cm²(0 · 35 · 50 · 75 %) ↔ 균일 R_ct ∝ 1/θ(R_Ca 66) +35.5 · +66 · +198(×19 · ×7 · ×5) → 같은 11 사이클 +45 Ω cm² 에 θ 라벨 ≈40 %(균일) ↔ ≈80 %(3D) · 75 % 면적 ≡ 균일 j₀ ×0.632 — 곱의 '항등' 이 3D 에서 '같은 꼴 · 다른 크기' 로 바뀐다(56호 'BV 면적 축소 ≈44 %' · 94호 '입자 안 확산 분극' 과 같은 방향).
- ③ `[재현·가정 → 해석]` **기준 상태가 이미 곱이다** — i00 = (활성 면적 × i00) 를 θ = 1 로 첫 사이클 뒤 EIS 에 맞춘 값 · 같은 편이 첫 사이클 27 % 를 접촉 손실로 배정 → 그 몫이 i00 안에 있고 박리 시나리오가 그 위에서 면적을 한 번 더 줄인다(이중 계산 가능성).
- ④ `[도표·벡터]` **율 서명이 두 '접촉' 을 가른다(모의 안)** — 표면 박리 0.1 C +1.1 · +2.0 · −0.1 % · 0.5 C −2.5 · −4.4 · −13.8 %(η 형) ↔ 집전체 전자 접촉 1 % 0.1 C −34.9 %(전압 불변 절단 — 저율 LAM 서명) · 0.5 C −46.8 %(σ(χ) 자촉매 — 율 의존).

### ⚠ 이것이 곱을 푼 것은 아니다

- 모형 편 · `j₀` 대조 0 · 우리 대조는 균일 곱 기준선(가정)과 벡터 판독 위 — 호 폭은 음극 + 양극 + 복합체 이온 수송의 합 · 3D 에서 면적 효과가 작은 원인(끈 면 · 이중층)은 지면에 없다.
- 106호(같은 묶음 #2 · 이 편 [16])의 '주장하지 않는 것'("'접촉 손실 ≡ 면적형 LAM_PE' 를 이 계보 모든 모형의 명제로 넓히지 않는다")에 계보 안 반례가 이 편 3D 모형이다 — 박리가 표면 Li 전달만 끄고 용량 채널을 건드리지 않는다(0.1 C +2.0 % · 0.5 C −13.8 %). 두 모형 모두 그 정의를 측정으로 고르지 않았다(`[해석]`).
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (차)(처)(투)): **"해상(3D) 모형의 면적 시나리오 결과를 θ 라벨로 옮기기 전에 같은 관측을 주는 균일 `j₀` 배수를 같은 모형에서 같이 계산한다 — 안 했으면 '면적 ↔ j₀ 미분리 · 모형 꼴 의존' 으로 적는다(109호: 75 % ≡ j₀ ×0.63 · θ 라벨 ≈40 ↔ ≈80 % — 계산 0)"**. 새 줄 0.

## ★ 처방의 아흔세 번째 적용 (2026-11-17, `assb` 110호 — 탄소 첨가제 대조 실험(In \| LGPS \| 코팅 LCO · 탄소 다섯 종 · C65 넷 · 첫 충전 뒤 EIS · 100번째 충전 뒤 XPS · 100 사이클) · 64 · 48 · 75 · 77 · 97 · 107호 지목 · 5차 묶음 #6) — **1단계는 함량 축에서만 걸리고(R2 ×1.69 · C2 ×0.86 — 전제 위 저항형), 탄소 효과는 곱 `A·j₀`(CAM \| SE) 밖의 직렬 RC 로 배정되지만 그 '곱 밖' 판정이 호 배정 × 크기의 곱이며, 첫 충전 용량 한 숫자에 넷 항이 들고, CE 결손 ↔ LLI ↔ 저항 ↔ 저장고(앞 편 자료와 수치로 겹치는 대조)가 같은 감쇠를 낸다**

`raw/papers/zhang2017_carbon-additives-lgps-ssb-decomposition.md` (Zhang W. · Leichtweiß · Culver · Koerver · Das · Weber · Zeier · Janek 2017, *ACS Appl. Mater. Interfaces* 9, 35888 — 5차 묶음 #6 · 사용자 파일 105).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 표 S2–S4 — 함량 넷 · 종류 넷 · 각 첫 충전 뒤 한 상태 · 오차 0 · CPE α 인쇄(한 자리) | **⚠ 부분** — 함량 축(셀 사이)만 · 시간 축 0 · C 환산 α 민감 |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 탄소 BET 5.5–1454 m² g⁻¹ 다섯 종(탄소 \| SE 면적 손잡이 — 복합체 안 면적은 미측정) · CAM \| SE 면적 대조 0 | **⚠ 부분** — BET 손잡이가 R2 와 무관(n = 1) |
| **3단계-a** (19호) | `Ea` | 온도 미인쇄 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | C1 7.1 µF(셀 · 0.785 cm² 기하 기준 ≈9 µF cm⁻²) · 면적 기준 0 | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 정전류 0.1 C · 휴지 30 min(EIS 전) 하나 · GITT 0 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 0.1 C 하나 | ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현]` → `[해석]`)

- ① `[인쇄]` → `[재현]` **탄소 효과는 곱 `A·j₀`(CAM \| SE) 밖의 직렬 RC 로 배정됐다** — R2(≈82–100 Hz · C ≈14–16 µF)가 새로 생기고 R1(LCO \| SE)은 오르지 않는다. 그러나 그 분할은 (a) C1 자릿수 일치(α 반올림 안에서만 — C65 α1 0.50 이면 3.2 µF) (b) 63호의 기준극 없는 호 배정 (c) R3(In \| SE 로 배정)에 숨은 양극 과정(저자 인쇄) 위에 있다 ⇒ **'곱 밖' 판정 자체가 배정 연산자의 곱(배정 × 크기 — R2 + R3 의 일부)** 이다.
- ② `[재현·가정]` **첫 충전 용량 한 숫자에 넷 항** — Q = Q_LCO − ΔQ_η − ΔQ_θ,이온 + Q_SE,산화. 측정 저항이 닫는 η 몫은 ≈2–3 / ≈14 mAh g⁻¹ · 분극 셀은 Q_SE,산화 가 0 이 아님을 보인다(28 mAh g⁻¹(LGPS) — LCO 창 밖) ⇒ 0.1 C · 휴지 0 이면 η ↔ θ_이온 ↔ SE 산화 ↔ 셀 간 산포의 합만 보인다(합 축퇴).
- ③ `[재현·가정]` **CE 결손 → 'Li⁺ loss' → 감쇠** — Σ(1−CE)Q ≈62 ↔ ≈71 · 감쇠 ≈29 ↔ ≈82. CE 결손의 반응 경로(양극 산화 · 음극 환원 · 동역학 차단)와 음극 저장고(대조 셀이 63호 Li 박 셀 자료와 수치 일치 — 저장고 차이 가능성)가 정해지지 않으면 **LLI ↔ 계면층 저항 ↔ 저장고 차** 가 같은 감쇠 곡선을 낸다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 셀 하나씩 · 시간 축 EIS 0 · R–C 판독은 함량 축(셀 사이)이고 CPE 환산이 α 에 민감하다 · CE 합은 화소 판독(±0.02–0.05 %p)과 '그림 5 = 충전 용량' 해석 위다 · 탄소 셀의 음극 저장고는 미상이다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · host 없음): **"한 노브 대조(탄소 · 코팅 유무)에서 대조 셀이 같은 배치 · 같은 시점 · 같은 음극 구성(Li 저장고)인지, 앞 편 자료와 수치로 겹치는지 먼저 확인한다 — 겹치면 대조를 노브 하나로 읽지 않는다(110호: 무탄소 EIS 적합값 ↔ 63호 표 S1 인쇄 자릿수 일치 · 100 사이클 ↔ 63호 그림 9 셀 C CE ±0.02 %p 일치 · 63호 장기 셀 Li 박 1:60 · 이 편 방법 In 박만)"**. 새 줄 0.

## ★★ 처방의 아흔네 번째 적용 (2026-11-17, `assb` 111호 — 실험 · Li \| Li₆PS₅Cl \| Li 3전극(Li RE ∅0.5 mm · WE 옆 같은 면) · 운전 3 · 7 MPa · ex situ SEM · in situ XCT · 2전극 EIS · 5차 묶음 #7) — **음극 판: DC 분극 · EIS 가 보는 것은 `ρ_int/θ_a` 비 하나 — 영상(정성)이 분모를, 개회로 XPS + 250 h EIS 가 분자를 '고정' 하지만 같은 분모의 대리량 셋이 ×2–4 갈리고(셀 · 상태 · 수축 기하), '전체 CCS = 국소 임계 전류' 는 수축 몫 = 1 가정 위다 · 46호 '역방향 반쪽 짝' 의 DC 판은 통과(박리만 성장)**

`raw/papers/kasemchainan2019_critical-stripping-current-void-dendrite-li-anode.md` (Kasemchainan · Zekoll · Spencer Jolly · Ning · Hartley · Marrow · Bruce 2019, *Nat. Mater.* 18, 1105 — 5차 묶음 #7 · 46 · 48 · 75 · 94호 지목 + 지목 누락 보충 5 · 7호).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 2전극 EIS 호(그림)만 · CPE · 적합값 인쇄 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 영상 정성 · 7 MPa · 1.0 '무 void' 셀(압력 · 셀이 다름 — 교락) | ❌(부분) |
| **3단계-a** (19호) | `Ea` | 시험 온도 미인쇄 · S2a −1 °C 한 장 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | `C` 0 | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 3전극 정전류 DC(반 사이클 안 궤적) + 휴지 ≈0.34–0.43 h(S4 `[도표·화소]`) · EIS 상태 미인쇄 | 부분 |
| 율 스윕 | — | 단일 박리 0.1–2.0 · 도금 1–4 mA cm⁻² × 두 압력 · 셀 배정 미인쇄 · 한 곡선은 사이클 셀 첫 반 사이클과 수치 일치 | 부분 |
| 역방향 반쪽 짝 (46호 후보) | 한 셀 두 반쪽 박리 · 도금 | S4 WE · CE 동시 DC — 박리 쪽만 반 사이클 안 상승 · 그림 1b 박리 끝 ×7.1 ↔ 도금 중앙 ≤ +3.4 mV(7 사이클) | **✅ DC 판** |
| 3전극 옴 몫 (40호) | 기준극 위치 · 분리막 질량비 | RE 위치 · SE 두께 미인쇄 | ❌ |
| 영상 면적 → `R·φ` (39호) | 면적 수치 | 영상 정성 · 수치 0 | ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·가정]` → `[해석]`)

- ① `[인쇄]` "The reduction of contact area between the Li metal and solid electrolyte results in an increase in local current density for the same constant overall current density (1.0 mA cm⁻²), and is in accord with the increasing polarization observed on stripping" → `[해석]` 분모(θ_a)는 영상(정성), 분자(ρ_int)는 XPS + 250 h 개회로 EIS("kinetically stable") 로 고정했다고 읽힌다 — 사이클 중 분자 고정의 확인은 도금 쪽뿐(`[재현]` ≤ +3.4 mV ↔ 박리 끝 ×7.1)이고 그 상한은 "도금이 접촉을 되돌린다" 는 저자 명제 위에서만 선다.
- ② `[재현·가정]` 같은 분모의 대리량 셋(셀 · 측정 상태가 서로 다름) — N = 5: η ∝ 1/θ **0.21** ↔ XCT 의 1 − 계면 선 점유(흰 화소 = void · 임계 220 · 점유 0.55) **0.45** · N = 7: η **0.09** ↔ EIS 계면 호 13/38 **0.34** ⇒ ×2–4. 분모를 수치로 정하려면 전류 수축 법칙(접촉점 크기 · 수 · 분포)을 함께 정해야 한다 — 영상이 곱을 '면적 ↔ 수축 기하' 로 옮길 뿐 풀지 않는다.
- ③ `[인쇄]` "provided there are no blocking layers at the interface resulting in constriction resistances. For simplicity we have assumed that this is the case here. If however this is not the case, then the overall current density for voids will be lower." → `[해석]` 차단층(국소 ρ ↑)과 접촉 손실(θ ↓)이 전체 전류 문턱을 같은 방향으로 옮긴다 — 저자가 그 축퇴를 가정으로 닫았다. 덧붙여 **부호 축퇴**: 분극 감소 = 덴드라이트 면적 ↑ · 도금 접촉 회복 · 병렬 전자 경로(S5 해석에서 저자 스스로 앞의 둘을 같이 듦 — 46호 Q7 메모와 같은 자리).

### ⚠ 이것이 곱을 푼 것은 아니다

- 영상은 정성 · 면적 수치 0 — ②의 수는 우리 화소 판독 · 1/θ 가정 위이고 대리량마다 셀 · 상태가 다르다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 46호 후보 줄): **"46호 '역방향 반쪽 짝' 의 DC 판 — 3전극으로 박리 끝 ↔ 도금 중앙(또는 동시 기록의 박리 쪽 ↔ 도금 쪽)의 사이클 궤적이 갈라지면(박리만 성장) 그 성장은 계면층이 아니라 기하(면적) 쪽으로 읽힌다 — 111호: 박리 끝 ×7.1 · 도금 ≤ +3.4 mV · S4 박리 쪽만 반 사이클 안 상승 · 단 '도금이 접촉을 되돌린다' 가 전제"**(46호 후보 줄 비고에 덧붙임). 새 줄 0.

## ★★ 처방의 아흔다섯 번째 적용 (2026-11-17, `assb` 112호 — 신품 공정 대조 · LCO(LiNbO₃) · 흑연 PVDF 전극에 Li₆PS₅Cl/EtOH 용액 침투 · 770 MPa · 반쪽 \| SE \| Li₀.₅In · 완전지 · EIS 한 상태(적합 0) · GITT 0.5 C 60 s / 2 h 한 번 · 5차 묶음 #8) — **부분 적용: 1단계 입력 없음(원시 Nyquist) · 대신 GITT 곱 `D·A²` 의 위임 배정 — 식 · `D` · BET · 펄스까지 지면 밖(여섯 번째 배정 줄(65호)과 같은 꼴 · 새 번호 줄 아님) · 같은 지면의 첫 충전 상한이 '더 친밀한 접촉' 을 정적 접근성 쪽에서 지지하지 않는다(침투 164.3 < 건식 무바인더 179.6 mAh g⁻¹ — 상한 ≤0)**

`raw/papers/kim2017_infiltration-solution-processable-se-conventional-electrodes.md` (Kim D.H. … Jung Y.S. 2017, *Nano Lett.* 17, 3013 — 65호 [21] · 86호 [15] · 93호 [68] 지목 · **5차 묶음 #8**). ∅13 mm · 10 mg_LCO cm⁻² · 30 °C · 셀 수 미인쇄.

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | Nyquist 원시 그림만(LCO 셋 · 흑연 둘 · "discharged to 60 mA h g-1") · 적합 · CPE · 주파수 0 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 조성 셋의 GITT 피복률 56 · 61 · 65 %(위임 · 펄스 미인쇄) · 침투 ↔ 건식은 피복률 0 | ❌ — 면적 '값' 이 곱의 배정 |
| **3단계-a/b** (19호) | `Ea` · `C` 상한 | 30 °C 하나 · `C` 0 | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | GITT 한 번(인셋 한 펄스) | ❌ |
| 첫 충전 상한(65 · 86호 · §3-b (저)) | 대조군 첫 충전 차 | 침투 ↔ Mixture1–3 · LE(`[도표·화소]` 그림 S10 · 3a) | ✅ — 침투 ↔ 건식 무바인더 ΔQ_ch −15.3 · ΔQ_dis +6 → 정적 이득 상한 ≤0 · Mixture2 ≤79 % · Mixture3 ≤84 % · 바인더(M1 → M2) ≥100 % · LE 대조 → 첫 충전 SE 산화 몫 ≥≈10 |
| `R·φ` 줄(39 · 65호) | 같은 전극 두 면적 채널 | 호 폭(판독) × 피복률 | ⚠ ×≈1.5 — 적합 없는 판독 · 2전극 |

### ★★ 위임 배정 — 곱이 지면에서 안 보인다

- `[재현·대수]` Weppner–Huggins 를 `S` 로 풀어 BET 로 나누면 `φ = (V_M/M)(2/√(πτD))(ΔEs/ΔEt)/a_BET` — 측정이 정하는 것은 ΔEs/ΔEt 하나(`[도표·화소]` 그림 S11 인셋 ≈0.111). `[재현·가정]`(그 펄스 · 1/ρ_LCO · τ 60 s) 61 % ⇔ **√D·a_BET ≈5.3×10⁻³ cm³ g⁻¹ s⁻½** — a_BET 0.3 m² g⁻¹ 이면 D ≈3.1×10⁻¹² · 0.5 이면 ≈1.1×10⁻¹² · 같은 펄스에 D 1×10⁻¹¹ 이면 20–34 %.
- 29호(액체 `D_LIB` → 차이를 면적에) · 30호(면적 고정 → `D` 에) · 31호(BET 상수 → `D` 에 · 고지) · 44호(대조 셀) · 47호(남의 논문 로딩 · BET) · 65호(액체 `D` + BET 인쇄) · 86호(`D` 고정 — 값 0) · 107호(BET 신품 면적 → '겉보기 D' — 지수 1 인쇄) 에 이어 **위임 배정 — 식 · `D` · BET 값 · 펄스가 모두 지면 밖(자기 인용 [8])** · 이 배정 계열에서 고른 인자가 지면에 안 보이는 첫 표본 · 비교 '두 배(31 %)' 는 [8] 의 상수가 같을 때만 약분.

### ★★ 공정 손잡이 ≠ 면적 손잡이 · 유지율 정규화

- 조성(PVDF · Super P) 손잡이가 피복률(98:1:1 > 97:1:2 > 96:2:2) · 율(97:1:2 > 98:1:1 ≳ 96:2:2) · EIS 첫 호(97:1:2 최대)를 다른 순서로 움직인다 → 호 폭 × φ 46 · 72 · 57(×≈1.5) — 65호 "바인더 손잡이는 면적 하나가 아니다"(`R2·φ` ×3.9)의 같은 연구실 선행판(1 년 앞).
- 유지율 88.6 · 98.1 % 는 사이클 2(율 단계 첫 · 최저점) 기준으로 읽힌다 — 회복분(bare +7 · ALD +11 %)이 값에 들어간다 · 쌍의 차는 9.5 → 8.3 %p 로 남지만 ALD 쌍은 절대 용량이 −16–24 % · 화학 증거 0 → '코팅 = 화학 대조' 형식이 용량 스케일 · 탈리튬화 깊이 차와 교락(`[해석]`).

### ⚠ 이것이 곱을 푼 것은 아니다

- 위는 인쇄 식 · 화소 판독 · 가정(`D` · BET · 펄스) 위다 · [8] 미열람 · 셀 하나씩 · 첫 충전 상한은 그림 판독 위(표 S2 CE 76.6 % 가 맞으면 첫 줄이 뒤집힘).
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (매)): **"GITT 피복률이 다른 논문 값과 '× 배' 로 비교되면 두 편의 `D` · BET · 분말 · 펄스 SOC 가 같다는 확인을 먼저 찾고, 없으면 그 비를 배정의 비로 적는다(112호: 61 % ↔ [8] 31 % — 확인 0)."** 새 줄 0 · (저) '첫 충전 상한' 정식 줄 격상도 하지 않는다(13 편 뒤 §3-b 일괄 → 2026-11-17 일괄: 정식 줄로 격상 — 처방 표).

## ★★ 처방의 아흔여섯 번째 적용 (2026-11-17, `assb` 113호 — NCA88 단결정 ↔ 다결정 × LYC ↔ LPSX 2 × 2 실험(Li₀.₅In 반쪽셀 · 30 °C · 0.5 C 200 사이클 · EIS 셋 · 단면 SEM-BSE · LTO 압력 계측 · RuO₂/LPSX 모형) · 9 · 38 · 87호 지목 · 5차 묶음 #9) — **2단계의 '면적을 아는 대조군' 후보(SC ↔ PC — BET ×2.85 · 같은 화학)가 2 × 2 안에 있지만 R3 가 면적 반비례로 안 닫히고(SC/PC R3 비 LYC ×4.0 · LPSX ×0.21 ↔ 예측 ×0.35) 교호(+1.28 dex)가 주효과보다 크다 — 그리고 스칼라 유지율과 ex situ (003) 이 둘 다 η ↔ θ·Q 곱을 접는다**

`raw/papers/han2021_single-vs-polycrystalline-nca-sulfide-halide-se.md` (Han · Jung S.H. · Kwak H. · Jun · Kwak H.H. · Lee J.H. · Hong · Jung Y.S. 2021, *Adv. Energy Mater.* 11, 2100126 — 5차 묶음 #9 · 사용자 파일 108).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | R1–R3(표 S4 · S7) · CPE · W · C 미인쇄 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | **SC ↔ PC = BET ×2.85 를 아는 같은 화학 쌍** · 그러나 균열 · 잔류 Li · PSD 가 같이 바뀜 · `C` 0 | **부분** — 면적 쌍은 있으나 R 이 면적으로 안 닫힘(아래 ①) |
| **3단계-a** (19호) | `Ea` | EIS 온도 0(SE 펠릿 Ea 만 · 그림 S4) | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | `C` 0 | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 48 h 휴지(충전 끝 · 자가 방전) 하나 · 사이클 중 휴지 · RPT 0 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 신품 율 단계 한 번(0.1–4 C · 25 사이클) · 사이클 뒤 율 0 | ❌(사이클 축) |
| 압력 연산자 | — | ΔP 측정(첫 충전) · 압력 조작 0 | ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현]` → `[해석]`)

- ① `[재현]` **면적 쌍 위의 R3 가 면적 반비례로 안 닫힌다** — R3 · BET(Ω · m² g⁻¹, 2 번째): S/LYC 15.0 · P/LYC 1.30 · S/LPSX 12.1 · P/LPSX 20.1(×15 범위) · SC/PC R3 비 LYC ×4.0 · LPSX ×0.21 ↔ 면적 반비례 예측 ×0.35 ⇒ R3 = (면적 · 피복 · `j₀` · 계면층)의 곱이고 SC ↔ PC 는 면적 하나만 움직이지 않는다(교호 +1.28 dex). 2단계의 '면적을 아는 대조군' 이 되려면 피복(φ)을 따로 재야 한다 — 이 편 피복은 정성(G3).
- ② `[도표]` + `[재현]` **유지율 하나가 `η ↔ θ·Q` 곱을 접는다** — S/LYC · P/LYC 67.2 · 67.8 % 가 R3 성장 ×8.7 · ×7.3(비슷) 위에서 다른 곡선 지문(평행 하강 ↔ 무릎 유지 절단)을 낸다 · 0.5 C 한 율 · 저율 점검 0 ⇒ 같은 끝 용량을 주는 (저항 · 용량 스케일) 조합이 둘 이상이고, 지면은 둘을 '공간 분포' · '분해' 두 이름으로 나눌 뿐 분해 크기를 주지 않는다.
- ③ `[해석]` **구조 채널도 `θ` 와 `η` 를 합친다** — ex situ (003) 이동 · 이봉 = 해체 뒤 격자에 얼어 남은 '못 돌아온 Li' 이고, 차단 전압의 η 와 고립(θ)이 같은 서명이다(20번째 Evidence — 24호 operando 깊이 분해와 같은 결론). 이봉이 남는 것은 두 집단 사이 Li 교환이 없었다는 쪽을 가리키나 채취 · 휴지 조건이 지면 0 이다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 조건당 셀 하나 · 원자료 0 · EIS `C` 0 · 위는 인쇄 표 위 산술 · 래스터 화소 판독 · (003) → c 환산(첫 충전 c(t) 를 x 눈금으로 쓴 가정)이다. 피복 · 고립 분율을 정하지 않았다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (차)(먀)): **"요인 설계(2 × 2) 로 면적 쌍(SC ↔ PC — BET 비를 아는)을 2단계 대조군으로 쓰려면, 다른 요인(SE 화학)과의 교호를 먼저 계산하고 피복 φ 를 따로 잰다 — 교호가 주효과보다 크면 면적 쌍은 '면적만' 의 대조군이 아니다(113호: R3 교호 +1.28 dex · R3·BET ×15 범위)"**. 새 줄 0.

## ★★ 처방의 아흔일곱 번째 적용 (2026-11-17, `assb` 114호 — 두 재료 대조 실측: NCA80(무작위 등축) ↔ FCG75(방사 막대) \| Li₆PS₅Cl \| Li₀.₅In · EIS R 만 · 첫 사이클 회수 시험(0.05 C CCCV · 70 °C · 다른 셀) · 38 · 87 · 94 · 107 · 113호 지목 · 5차 묶음 #10) — **R3 은 접촉 · 계면 동역학 · 비표면적의 곱이고 저자는 둘을 시간 창(첫 사이클 ↔ 장기)으로만 가른다 · 용량 쪽은 원전 자기 대조가 η 항을 떼지만(재료 차의 89 %) η 안의 `A_eff` ↔ 고상 경로 ↔ k 는 한 손잡이 묶음으로 남는다 · 사이클 축에서는 곱이 셋으로 늘어난다**

`raw/papers/jung2020_ni-rich-compliant-microstructure-ncm-assb.md` (Jung S.H. · Kim U.-H. · Kim J.-H. · Jun S. · Yoon C.S. · Jung Y.S. · Sun Y.-K. 2020, *Adv. Energy Mater.* 10, 1903360 + SI — 원장이 '두 노브(`A_eff` ↔ `θ`)의 원전' 으로 지목한 편 · 5차 묶음 #10 · 사용자 파일 109).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 표 S4 R1 · R2 · R3 만 · CPE · W 값 인쇄 0 · 상태 하나(3.8 V — 충 ↔ 방 어긋남 · D5) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 접촉 면적 측정 인쇄 0 · BET ×1.67(본문 'common') · 공변 노브 다섯 | ❌ |
| **3단계-a** (19호) | `Ea` | 30 · 70 °C — 용량만(EIS 30 °C 하나) | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | `C` 인쇄 0 | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 휴지 인쇄 0 · 회수 방전 CV 꼬리(0.01 C 종료) — 몫 ≈8 · ≈3 mAh g⁻¹(`[도표·벡터]`) · 시간 곡선 미인쇄 | 부분 |
| 율 스윕 · `J^T J` 줄 | — | 율 넷(0.1 · 0.5 · 1 · 2 C · 1–17 사이클) + 회수(0.05 C · 70 °C · CV · 다른 셀 · 첫 사이클) | 부분(첫 사이클 · 율 + 온도 + CV 동시) |
| 압력 연산자 | — | operando ΔP(LTO 셀 · 첫 사이클 · 셀 하나씩) · 운전 압력 명목 · 압력 조작 0 | ❌ |
| (정식 — §3-b (저) 2026-11-17) 첫 충전 상한 (65호) | 첫 충전 ↔ 첫 방전 비대칭으로 통째 고립 몫에 상한 | SE 첫 충전 219 · 229 ↔ LE 217–219 → 신품 정적 `θ₀` ≈0 | ✅(정식 줄 표본) |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[인쇄]` "The R3 values are attributed to interfacial resistance" · 사이클 2 NCA80 39.6 ↔ FCG75 2.6 Ω(`[재현]` ×1.327 cm² → 52.6 ↔ 3.5 Ω cm²) · 첫 사이클 XPS 비슷 → 저자는 차를 '전기화학-기계' 로. `[재현·대수]` R3 = ASR_true/(φ · a_BET · m) · ASR_true ∝ 1/j₀ → **R3 은 φ · j₀ · a_BET 의 곱 하나** — BET ×1.67(FCG75 큼)을 빼도 (φ·j₀) 비 ×9.1. XPS 면적비 → j₀ 사상 · 계면층 위치가 인쇄되지 않았으므로 첫 사이클 XPS '비슷' 이 j₀ 를 고정하지 않는다. 37호 `A_eff · k_p` 항등의 실측 판 — 저자의 분할은 시간 창(첫 사이클 = 기계 · 장기 = + 화학)이다(23호 원전과 같은 꼴).
- ② `[재현]` 용량 쪽 — 원전 자기 대조(0.05 C CCCV 0.01 C · 70 °C)가 η(i) 를 ≈1 로 몰면 결손 63 · 35 = 회수 31 · 6 + 불회수 32 · 29 · 재료 차 28 = 25(η) + 3(정적 + 부반응) — **곱 `θ_AM · η · Q_material` 에서 η 가 떨어져 나간다**(첫 사이클 · 다른 셀). 그러나 η 항 자체가 `A_eff`('loosened') × 고상 경로 L²/D(그림 7 'Longer Li⁺ pathway') × k 의 곱이고, 시험은 율 · 온도 · CV 를 한꺼번에 바꿔 그 셋을 가르지 않는다 — 율 하나(0.1 → 0.05 C)였다면 L²/D ↔ `A_eff` 를 Wa 영역 판정과 함께 볼 여지가 있었다(§3-b (투)).
- ③ `[해석]` 사이클 축 — 0.5 C CC 용량 46.9 % 는 η(i, N)(R3 ×15 · 평균 방전 3.75 → 3.22 V · `[재현·가정]` R3·I 0.04 → 0.61 V)과 `θ_AM(N) · Q_material(N)` 의 곱이고 N > 1 에서 η 를 지우는 시험이 인쇄되지 않았다 — **`A_eff(N)` · `j₀(N)` · `θ_AM(N)` 이 한 용량 궤적에 묶인 채 끝난다**. 같은 지면의 한 노브 대조(4.1 V)는 첫 사이클 결손 차 82 % 를 남겨, 첫 사이클 η 의 기구가 >4.1 V 변형만은 아닐 수 있음을 가리킨다(셀 하나씩).

### ⚠ 이것이 곱을 푼 것은 아니다

- 셀 하나씩 · 오차 막대 인쇄 0 · B ↔ C 다른 셀(A 하나 인쇄) · 70 °C 의 부수 효과(SE · 계면 변화) 미확인 · CV 꼬리(≈8)는 CC 만으로 η 가 다 지워지지 않았다는 쪽 — 위는 인쇄 표의 산술 · 벡터 · 화소 판독이다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (두)): **"회수 방전(저율 · 고온 · CV)의 '회수분 ↔ 불회수' 는 첫 사이클에서 η(i) ↔ θ·Q 를 가른다 — 단 ① 같은 셀 순서(정상 방전 → 회수 방전)여야 셀 간 산포가 빠지고 ② 회수분 안의 `A_eff` ↔ 고상 경로 ↔ k 는 손잡이를 하나씩 바꿔야 갈리며 ③ N > 1 에서 되풀이해야 `θ(N)` 이 선다(114호: 다른 셀 · 셋 동시 · 첫 사이클만)"**. 새 줄 0.

## ★★ 처방의 아흔여덟 번째 적용 (2026-11-17, `assb` 115호 — Li \| LIPO(N) \| LiCoO₂ 평면 박막 1D(91호 해리 SE + 양극 단일 Fick) + D_Li(x) 꺾은선 + 음극 BV · 문헌 자료 둘(DNN = 91호 셀 · NDB = [22] ORNL 셀)에 묶음마다 따로 적합 · 자기 실험 0 · 98 · 100 · 104호 지목 · 5차 묶음 #11) — **끝 용량은 D/M² 와 c_max·M 두 조합만 보고(지면 안 두께 1.8 ↔ 3 µm 가 D 를 ×2.78 흔든다), 1D 평면에서 고립 면적은 c_max(LAM 형)와 같은 자리이며, t₊ 0.99 에서 전해질 넷은 σ 하나로 접힌다 — 같은 자료(91호 DNN)를 다른 모형으로 다시 맞춘 두 표가 그 값들을 자릿수로 갈랐다**

`raw/papers/kazemi2019_thin-film-assb-model-accuracy-improvement.md` (Kazemi · Danilov · Haverkate · Dudney · Unnikrishnan · Notten 2019, *Solid State Ionics* 334, 111 — 98 [18] · 100 [8] · 104 [26] · 5차 묶음 #11).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS · 이중층 · 축전기 인쇄 0 · 저항 = 전해질 옴 + BV 둘(k 인쇄 0) | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | A 인쇄 0 · 두 셀은 다른 연구실 · 다른 SE · 따로 맞춤 | ❌ |
| **3단계-a** (19호) | `Ea` | T 인쇄 0 · 한 온도 | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 정전류 방전만 · 휴지 · 이완 인쇄 0 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 셀마다 세 율(×16 · ×50) + 두 두께 — 자료 위 쓸기 · 셀마다 따로 맞춤 · J^T J 0 | 부분 |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[재현·대수]` **확산 · 두께 · 용량 스케일** — 끝 용량 분율 = f(G) · G = j·M/(F·c_max·D) · EMF 용량이 c_max·M 고정 ⇒ 자료가 정하는 것은 D/M² 와 c_max·M. 이 편 지면에서 NDB 두께가 1.8(2절 · 그림 6b) ↔ 3 µm(3절 두 번)로 갈려 D ×2.78 · c_max ×0.6 의 폭이 열려 있고, "different deposition process … increased Li-ion diffusion" · "a higher packing density" 해석이 그 두께 위에 선다. `[재현·가정]` 우리 근사 재풀이(양극 Fick · 표면 x 0.995 차단)는 저자 계산 두께 = 1.8 µm 까지만 정한다(그림 4 · 5 끝 용량 열둘 −2.2 … +1.7 %).
- ② `[재현·대수]` **고립 면적 ≡ 용량 스케일** — 1D 평면 모형에서 전해질에 안 닿는 면적 분율 f 는 c_max·f 로 정확히 흡수(G · EMF 용량 둘 다 c_max·f 만 봄) · BV 쪽은 k₁ˢ·f(105호 A_f·i₀ 와 같은 곱 · 이 편 k₁ˢ 인쇄 0) ⇒ c_max 차 ×2.09(격자 밀도 45 ↔ 94.5 % `[재현·외부 값]`)는 '밀도' · '전기 활성' · '접촉 면적' 어느 이름으로도 같은 곡선 — `LAM_PE` ↔ 접촉 손실의 박막판(`[해석]`).
- ③ `[재현]` **전해질 넷 → σ 하나 · 직렬 합** — t₊ 0.990(두 열 모두 D_n⁻ = D_Li⁺/100)에서 식 (11) 농도 몫 −0.2 mV(DNN 51C) · 손실 ≈ j·L/σ ⇒ δ · c₀ · D_Li⁺ · D_n⁻ 가 σ ∝ δc₀(D_Li⁺ + D_n⁻) 하나로 · σ 는 BV 둘(인쇄 0)과 평탄 과전압의 직렬 합을 나눈다 — 같은 DNN 곡선에 91호는 σ 2.44×10⁻⁶ + 이원 농도 분극(51.2C −109 mV · 농도 68 %), 이 편은 σ 5.47×10⁻⁷ + 단일 이온 옴(−141 mV)을 앉혔다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 모형 편 · 문헌 곡선 · 저자 구현 비공개 — 위는 인쇄 식 위 대수 · 표 2 값의 양극 · 전해질 부분계 재풀이 · 래스터 화소 판독이다. 전압 곡선은 k₁ˢ · k₂ˢ · E_eq 인쇄 0 으로 풀지 않았다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (뎌)(여)): **"같은 자료를 같은 연구실이 다른 모형 구조로 다시 맞춘 표가 있으면, 같은 이름 값의 비와 모형이 실제로 보는 조합(σ · t₊ · D/L² · 용량 스케일)의 비를 나란히 적는다 — 이름 값이 자릿수로 움직이고 조합이 덜 움직이면 그 이름은 식별되지 않은 것으로 읽는다(115호: DNN 전해질 ×0.012–×6.7 · `[재현]` σ ×0.22 · t₊ 0.15 → 0.99)"**. 새 줄 0.

## ★★ 처방의 아흔아홉 번째 적용 (2026-11-17, `assb` 116호 — 1D 무공극 박막 LiCoO₂ \| 'SE (LiTFSI)' \| 흑연 결합 모형 + 계면 접촉 인자 κ = A/A₀ + Persson κ(σ₀) · 실험 = 슬러리 복합 전극 + PEO-LiTFSI-Al₂O₃ 셀 셋 · 12 · 94 · 103호 지목 · 5차 묶음 #12) — **κ 가 동역학에는 i₀/κ(k/κ — 37 · 105호 `A_eff·k` 와도, 원전 106호 식 (17) F·γ·A₀·k_pos 와도 반대 부호 · 접촉 손실이 과전압을 줄인다)로, 수송에는 유속 ×1/κ(이 지면 인쇄 0 · 106호 식 (18) 꼴)로 들어가 정규화 확산의 κ·c^m 묶음 — `LAM_PE` 와 같은 열 — 이 된다; 압력은 0.4 MPa 아래 두 κ 를 함께, 위에서는 V^r 과 같은 상수 이동만 움직인다**

`raw/papers/shao2022_coupled-electrochemical-mechanical-contact-loss-pressure-assb.md` (Shao · Liu · Shao · Sang · Chen 2022, *Energy* 239, 121929 — 12호가 '0.4–1 MPa 원전 · 압력 함수 접촉 모형' 으로 지목한 편).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | EIS · 이중층 · 축전 0 · 저항 = 모형 i₀ · SE 수송 | ❌ |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 모형 안에서 κ 를 지정(넷) 또는 σ₀ 로 계산 — 면적을 아는 판(모형) · 실험 면적 측정 0 | 부분(모형 안) |
| **3단계-a** (19호) | `Ea` | T 하나(표 333 K · 계산 298 K) | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | — | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | 정전류 충전만 · 휴지 · 이완 0 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 율 하나(0.1 mA) · OAT κ 넷 × 둘 · σ₀ 열셋 — 실험 자료 위 아님 | ❌ |

### ★ 곱 문장 — 셋 (`[인쇄]` → `[재현·대수]` → `[해석]`)

- ① `[인쇄]` 식 (25) **i = (i₀/κ)·BV(η)** · 식 (29) i₀ ∝ k — 동역학에 접촉 인자는 **k/κ 한 묶음**(BV 로는 접촉 손실 ≡ 반응 상수 증가). 곱의 방향이 37호 `A_eff·k_p` · 105호 `A_f·i₀` · 원전 106호 식 (17) F·γ·A₀·k_pos 와 **반대**다 — `[재현]` 그림 7(e) V_ove(0) 95.19 → 79.53 mV(κ_x1 0.7)를 i₀/κ(298 K)가 79.1 로 내고 κ·i₀ 면 111.5. ⇒ 이 편에서 '접촉 손실' 의 동역학 서명은 **과전압 감소**이고, 그것이 같은 Q 에서 V_eq 상승(+12.6 mV @Q 6)을 지워 V_cell 곡선이 겹친다(그림 7(a)).
- ② `[재현·대수]` 수송에는 유속 ×1/κ(인쇄 0 · 그림 6(b) · 12(c))로 들어가 정규화 확산의 묶음 **κ·c^m/I** 를 만든다 — 양극 κ 는 '양극 사이트 밀도 · 활물질 양 ×κ' 인 `LAM_PE` 와 **같은 열**(응력 Ω E c^m 항 +7.6 mV · i₀ ∝ c^m 만 깸) · 용량은 t_end = 556.4κ − 49 s 로 닫힌다. ⇒ 이 모형에서 '양극 접촉 손실 → 용량 손실' 은 **`LAM_PE` 를 κ 로 부른 것과 용량 수준에서 같다**(원전 106호의 'γ·ε 항등' 과 같은 결론 — 이 편은 동역학 반전 · 응력 항이 그 항등을 수 mV 깬다)(카드 물음에 모형 정의가 미리 '못 가른다' 로 답하는 구성 — 합성 truth 의 음성 대조판).
- ③ `[재현·대수]` 압력은 0.4 MPa 아래에서 **κ_x1 · κ_x2 를 함께**(s 0.07773 ↔ 0.07685 MPa — 1.1 %) 움직이고, 위에서는 V_eq 상수 이동 16.8 µV/MPa(= V^r 열)만 남는다 · 압력 눈금 s = π·E*·I 에서 σ₀ ↔ E* ↔ θ^1.23 ↔ A₀^−0.615 가 한 묶음. ⇒ 이 편의 '압력 쓸기' 는 접촉 쪽 조작이지만 **θ-전용 조작이 아니다**(두 계면 동시 · 그 κ 자체가 용량 스케일 + 반전 동역학의 두 얼굴) — 합성 truth R4 의 표본으로 쓸 수 없다(`[해석]`).

### ⚠ 이것이 곱을 푼 것은 아니다

- 모형 편 · κ 측정 0 · 실험은 정규화 끝 시각 둘 — 위는 인쇄 식 위 대수 · 닫힌 꼴 · 벡터 판독이다. 유속 ×1/κ 는 그림에서 읽은 구현이고 지면 식이 아니다(D18). 계산 온도 298 K 도 우리 재현이다(D6).
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (랴)(녀)): **"접촉 인자가 전극 유속에 1/κ 로 들어가는 1D 모형(접촉된 기둥 근사)에서는 κ 가 정규화 확산의 κ·c^m 묶음 = `LAM_PE` 열이 된다 — 그런 편의 '접촉 손실 → 용량' 은 LAM 과 구성상 같으므로 카드 근거(가른다 · 못 가른다)로 쓰기 전에 κ 가 들어간 자리(유속 · i₀ 분자 · i₀ 분모 · 용량)를 먼저 적는다(116호: i₀/κ — 과전압 감소 · 유속 ×1/κ 인쇄 0 · t_end = 556.4κ − 49 s)"**. 새 줄 0.

## ★★ 처방의 백 번째 적용 (2026-11-17, `assb` 117호 — Li \| LLZO \| Li 대칭셀 17: EIS 계면 저항 R_int ↔ 아르곤 글러브박스 인장 접착 σ_adh · 준비 경로 셋(손 압착 · ≈170 °C · ∼1 MPa · 4 h 전처리 · + LLZO 400 °C 열처리) · 실온 · 사이클 0 · 46 · 61 · 94호 지목 · 5차 묶음 #13) — **음극판: 같은 셀에 비전기화학 채널(인장 접착)을 더해도 그 채널이 곱의 두 인자(물리 접촉 · 표면 화학)를 같이 보면 곱은 안 풀린다 — 저자가 든 면적 하나 모형은 자기 자료로 닫히지 않는다**

`raw/papers/wang2018_li-metal-se-interface-resistance-adhesion.md` (Wang · Sakamoto 2018, *J. Power Sources* 377, 7 — 계면 저항 ↔ 표면 접착 상관의 원전 · 지면 연도 2018).

### 입력 점검

| 단계 | 요구 | 이 편 | 판정 |
|---|---|---|---|
| **1단계** (16호) | `R` 과 `C` 를 같이 | 대표 둘만 R_int · Q_int · α(그림 2(c)) · 나머지 15 셀은 R_int 뿐 · Q 는 F(면적 정규화 없음) · 표 ↔ 스펙트럼 불일치 | **부분**(두 셀 · 표 자체가 안 닫힘) |
| **2단계** (18 · 25호) | + 면적을 아는 대조군 | 기하 면적 미인쇄(`[도표·화소]` Li 박 ≈0.64 cm²) · 접착을 '접촉 면적 대리' 로 제안 — 검증 0 | ❌ |
| **3단계-a** (19호) | `Ea` | 실온 하나(전처리 170 °C 는 측정 아님) | ❌ |
| **3단계-b** (19호) | `C` 물리 상한 | 배정 기준 '∼10⁻⁶ F' 만 · 물리 범위 대조 0 | ❌ |
| **4단계** (20 · 24호) | 시간 영역 | DC · 사이클 · 이완 0 | ❌ |
| 율 스윕 · `J^T J` 줄 | — | 0 | ❌ |
| (지면이 덧붙인 채널) | 비전기화학 관측 | 같은 셀 인장 σ_adh + 파면 17 — 두 인자를 같이 봄 · 윗끝 검열 | 부분(채널 있음 · 곱 안 풂) |

### ★ 곱 문장 — 셋 (`[인쇄]` · `[재현]` → `[재현·가정]` → `[해석]`)

- ① `[인쇄]` "Using the adhesion strength as a proxy for contact area, this would suggest that the decrease in adhesion strength is caused by an increase in the area fraction of the Li-Li2CO3 interface … rather than a varying thickness of Li2CO3. However … this hypothesis cannot be validated at the time." — 저자가 곱의 두 인자(막힌 면적 분율 ↔ 층 두께 = 면적당 저항)를 문장으로 놓고 가르지 못했다고 적는다. `[재현]` 면적 하나 모형(σ ∝ f · R ∝ 1/f)이면 R·σ 일정 ↔ 17 점 R·σ 3.9 decades · σ ≈3.2 MPa 에서 R ×24 — 자기 자료가 면적 하나로 안 닫힌다.
- ② `[재현·가정]` 1단계를 두 적합에 걸면 C_eff(Brug 꼴) 저/고 ×15–21(면적 0.30–1.27 cm²) ↔ R ×340 — "C ∝ 실제 접촉 면적"(합성 truth R5)이면 면적 몫 ≤×≈21 · 나머지 ≥×≈16 = 면적당 저항(화학). 단 표가 자기 스펙트럼 · 꼭짓점 주파수 · 배정 기준을 다시 내지 못해 이 분할은 근거가 아니라 처방 1단계가 이 자료에서 어디까지 가는지의 시연이다.
- ③ `[해석]` 준비 경로 셋이 두 종류의 개입(물리 접촉 — 손 압착 → ≈170 °C · ∼1 MPa · 4 h / 화학 — LLZO 400 °C 열처리)이고 그림 5 는 경로 표지 없이 묶었다 — 상관이 개입을 원인으로 배정하지 못한다. 윗끝은 Li 강도에서 잘린 검열(× 셋 = 하한)이라 '깨끗한 계면' 쪽 곱의 크기는 지면에 없다.

### ⚠ 이것이 곱을 푼 것은 아니다

- 실험 편 · 원자료 0 · 셀 정체(경로) 0 — 위는 래스터 화소 판독과 그 위의 산술 · 가정 계산이다. `[재현·가정]` 면적 몫 ×15–21 은 'C ∝ A' 가정 · Brug 꼴 · 두 대표 셀 · 스스로 안 닫히는 표 위의 값이다.
- 후보 메모(처방 표로 올리지 않음 · 동결 — 2026-11-17 §3-b 일괄 · 격상 0 · 관련: (매)(차)): **"기계 채널(인장 접착 · 박리 강도)을 접촉 면적의 대리로 쓰는 편이면 ① 파단 위치로 검열(계면 ↔ 금속 ↔ 접착제)을 표시하고 ② 같은 기계 값에서의 저항 산포 ③ 면적 하나 모형의 곱 검사(R·σ 일정?)를 먼저 적는다 — 면적 하나면 R·σ 가 일정해야 한다(117호: 3.9 decades · σ ≈3.2 MPa 에서 R ×24 · × 셋 = Li 파단 하한)"**. 새 줄 0.

## 이 페이지가 주장하지 않는 것

- ★ **2026-09-22 (18호)**: **`C` 비 분해를 측정값으로 쓰지 않는다.** 로그 막대 판독 ·
  노화 후 `p` 미공개 · `C ∝ θ` 가정(검사 A 가 흔든다) · 조건당 셀 1 개 위에 있다.
  주장은 **"같은 지면의 두 열을 곱하면 저자가 남긴 'or' 가 갈린다"** 와
  **"그 전제를 먼저 검증해야 한다"** 까지다.
- **원전의 결론(양극 활물질 손실이 지배적)이 틀렸다고 주장하지 않는다.**
  주장하는 것은 **그 절차가 그것을 가려낸 절차가 아니라는 것**이다.
- **`A^p_eff = 0.4938` 이 틀렸다고 주장하지 않는다.** 단독으로 해석될 수 없다고
  주장한다.
- **축퇴를 수치로 재지 않았다.** 위 관계는 **인쇄된 식에서 손으로 읽은 구조**이고,
  근최적 집합의 **폭**은 아직 재지 않았다 ([[near-optimal-set-width-measurement]]).
- ★ **2026-09-22 (19호)**: **`C` 와 `Ea` 의 70 배 충돌을 "면적이 안 변했다" 로 옮기지
  않는다.** 19호의 세 계면은 **물리적으로 다른 계면**이라 "면적만 다르다" 가 애초에
  성립할 이유가 없다 — 18호 검사 B(**동일 계면의 두 상태**)와 성질이 다르다.
  주장하는 것은 **두 진단 채널이 같은 표에서 양립하지 않는다**는 것까지다.
  그리고 **`Ea` 채널을 충분조건으로 쓰지 않는다** — `A` 에 면적 외 항이 있고,
  19호의 `Ea` 불변 근거 자체가 **2 점 · n=1 · 범위 1.5 배**다.
- **이 관계가 다른 ASSB 모델에도 있다고 주장하지 않는다.** 근거는 2026-09-22 기준 **4 편**이다
  (`evidenceScope: multi-source-primary` — 9호 P2D + 16호 TLM/EIS + **18호 ECM/EIS + 열화**
  + **19호 ECM/EIS + SE\|SE 계면**). ⚠ **19호에는 활물질이 없어 `A_eff·ε_p/R_s` 자체가
  없다** — 기여하는 것은 **처방의 전제 검사와 대체 채널**이지 곱의 존재가 아니다.
  다만 `a_s = 3ε/R` 과 `j = i/(a_s·A·L)` 은
  P2D 계열의 표준형이라 **같은 구조가 널리 반복될 가능성이 높다** — 확인 안 됨.
- ★ **2026-09-22 추가**: 위 §"EIS 는 대가를 받는다" 는 **10호가 이 곱 축퇴를
  확인했다는 뜻이 아니다.** 10호는 `A_eff`·`ε_p`·`R_s` 를 언급조차 하지 않는다.
  주장하는 것은 **"주파수 영역에 별개의 축퇴가 하나 더 있고, 그것이 이 페이지의
  처방 중 한 줄을 약화시킨다"** 는 것뿐이다. 두 축퇴는 **독립이다.**
- ★ **2026-09-22 (20호)**: **`C ≈ 1 F cm⁻²` 를 측정값으로 쓰지 않는다.** τ 는
  **그림에서 읽은 합류 시간**이고 합류는 3–5 τ 라 τ 자체에 3–5 배 불확실이 있다.
  주장은 **"자릿수가 이중층과 맞지 않는다"** 까지이고, 그 결론은 τ 를 5배 줄여도
  바뀌지 않는다. 그리고 **`R_ct` 가 무엇인지 우리가 안다고 주장하지 않는다** —
  **전하이동이 아니라는 것**까지다.
- ★ **2026-09-22 (20호)**: **"접촉 저항 362 Ω 이 틀렸다" 고 주장하지 않는다.**
  복합전극 내부 저항 추정은 **ε·τ 를 우리가 가정**한 것이고, 원전은 복합체
  조성을 인쇄하지 않았다(ref [12] 에 있다). 주장은 **잔차가 유일 해석을 갖지
  않는다**는 것까지다.
- ★ **2026-09-23 (21호)**: **τ 형 1단계의 "≳1.4" 를 측정값으로 쓰지 않는다** — WE 꼭짓점 하한 ≈5 Hz 는 **이상 RC
  가정 + 그림 판독(1 Hz 에서 Im ≈ 0)** 이다. 주장은 **"면적 가설이 예측하는 0.28 과 방향이 반대다"** 까지다.
  그리고 **3단계-b 의 21호 판정이 기준값에 걸린다**는 것을 숨기지 않는다 — 20호 절 표의 "≈10⁻² F cm⁻²" 는 이 절에서
  정리했고, **고치지 않고 남겨 둔다**(그 절의 결론은 어느 기준으로도 같다).
- ★ **2026-09-23 (23호)**: **23호의 `C` 비를 측정값으로 쓰지 않는다** — 로그 축 판독 · CPE 환산식 미상 · 호가 위상 ≤4° 에서 겹친다. 주장은
  **"여섯 비교 중 다섯에서 `C` 가 `R` 을 따라가지 않는다"** 까지이고, **"접촉 손실이 용량에 없었다"** 가 아니다.
- ★ **2026-09-23 (24호)**: **σ_eff 비 0.93 / 0.34 를 측정값으로 쓰지 않는다** — COMSOL 쪽은 `ε` 14 % · `σ_bulk` 2e-3 가정 위의 모델 입력값이고 EIS 쪽은 다른 제조 압력의
  펠릿이다. 주장은 **"`τ²` 대신 `σ_eff` 로 비교하면 '두 조성 모두 증가' 가 '80 % 셀 하나의 ≈3 배' 로 줄어든다"** 까지다.
- ★ **2026-09-23 (25호)**: **2단계 통과를 "`R_ct` 차는 면적이다" 로 옮기지 않는다** — P4 τ 는 래스터 판독(×1.41), ECM ↔ DRT 의 `R` 비가 0.57 ↔ 0.84 로 다르고, BET 는 SE 분말 면적이다.
  주장은 **"면적 설명이 같은 지면의 독립 면적 측정과 방향·자릿수에서 양립한다"** 까지다. 그리고 **P1 벽돌층 반론은 모형 위의 추론**이다(P1 이 분리막 입계인지 미기재).
- ★ **2026-09-23 (26호)**: **박막 모델의 `D_M⊕·a_max` 대칭을 복합양극 P2D 로 옮기지 않는다** — 입자 차원이 없는 1차원 평판의 `x` 좌표 안의 구조다. 주장은 "같은 두 자리(동역학 면적 · 용량 스케일)에 조합이 선다" 까지다.
- ★ **2026-09-23 (27호)**: **`A` 의 세 겹 짐을 "접촉 손실은 원리적으로 못 가른다" 로 일반화하지 않는다** — 균질화 P2D 한 형식의 구조다. 연결 분율을 `A` 와 독립된 자리로 가진 축약 모델이 있을 수 있다(확인 안 됨).
- ★ **2026-09-23 (29호)**: **`φ` 를 측정된 피복률로 쓰지 않는다** — `D_true` 공통 · LIB 100 % 두 가정 위의 비이고, 기준(`D_LIB`) 자체가 형상에 따라 2.7 배 다르다. 그리고 **"`n` ≈0.5 는 고체 확산이 아니다" 라고 주장하지 않는다** — TLM √t 가 같은 지수를 줄 수 있다는 **대안**까지이고, 판별하지 않았다(CA 원자료 · TLM 파라미터 없음).
- ★ **2026-09-23 (30호)**: **"30호의 `D` 차는 면적이다" 라고 주장하지 않는다** — 유효 면적 ≈3.3 배는 **같은 `D` 가 가능하다**는 크기 검산이고, 측정이 아니다. Dunn 비의 4.3 배도 면적당 표면 용량을 계 사이에서 비교할 수 있다는 약한 전제 위다. 주장은 **"이 대조로는 `D` 와 면적이 안 갈린다"** 까지다. 그리고 `Q_M` ≈63 · `n` ≈2.5 는 **그림 판독 블록 평균에 우리가 건 적합**이지 원전 명제가 아니다.
- ★ **2026-09-23 (31호)**: **"ICI `R/k` 가 면적을 가른다" 고 주장하지 않는다** — 식에서 읽은 후보이고, 31호 지면에는 계산 재료(사이클별 `k`)가 없으며 `R` 에는 면적 무관 항이 섞인다. 그리고 **"`D_app` 은 LAM 에 불변" 은 식 19 위의 대수**(반무한 · 균질 모집단 · 액체 쪽 확산 무시)이지 원문 명제가 아니다.
- ★ **2026-09-23 (32호)**: **"BMS 센서만 있으면 곱이 갈린다" 고 주장하지 않는다** — 위 대응표는 32호가 요구한 센서 이름과 처방 단계의 입력을 **나란히 놓은 것**이다. 32호는 그 채널로 무엇도 가르지 않았고, 실셀 BMS 가 `C` 를 보고할 만큼 EIS 대역·정밀도를 갖는지는 확인되지 않았다.
- ★ **2026-09-23 (33호)**: **"상대극 ΔP 가 `A_eff(P)` 를 오염시킨다" 를 측정으로 주장하지 않는다** — 표의 ΔP 는 33호에 재수록된 네 원전의 그림 판독이고, 기저 20–45 MPa · 정변위 지그다. 주장은 **"재수록 원자료에서 상대극 ΔP 가 이 편 자신의 산업 운전 압력과 같은 자릿수다"** 까지다.
- ★ **2026-09-23 (34호)**: **"능동 펄스 BMS 가 곱을 가른다" 고 주장하지 않는다** — 한 펄스의 약분표는 단일 RC + 반무한 확산 근사 위의 **우리 대수**이고, 34호는 `C` · 시상수 · 조합을 쓰지 않았다. 실셀 단자 펄스는 양극 + 상대극(+ SE) 호의 합이고, `C ∝ A` 전제는 18·19호에서 깨졌다. "OED 가 구조적 곱을 못 푼다" 는 FIM 의 정의에서 나오는 일반 명제이지 34호가 인쇄한 것이 아니다.
- ★ **2026-09-23 (35호)**: **"용량 목표 특징 선택이 언제나 분리 채널을 버린다" 를 정리로 주장하지 않는다** — 근거는 35호 한 편에서 저항 채널 하나가 세 그룹 모두 탈락한 것과, 목표와 직교하는 정보는 목표 점수에 기여하지 않는다는 **일반 논리**다. 저항이 용량과 상관된 데이터(예: 같은 기구가 둘 다 움직이는 셀)에서는 선택될 수 있다. 그리고 35호는 액체 셀이라 접촉 손실 채널은 애초에 대상이 아니다.
- ★ **2026-09-23 (36호)**: **"평균장 VI 나 상관된 사전이 실제 모드 진단 문헌에서 곱을 가렸다" 고 주장하지 않는다** — 36호는 종설이고 두 문장 모두 재인용이다(평균장 경고는 BNN 가중치 맥락, Ruan 문장은 원전 미열람). 주장은 **두 경로가 구조상 곱 방향의 폭을 지울 수 있다**는 것까지이고, 확인은 원전(Ruan 2022 · Thelen 2022)에서 한다.
- ★ **2026-09-23 (37호)**: **"`A_eff` 는 원리적으로 `k` 와 못 가른다" 고 일반화하지 않는다** — 37호 · 9호의 식(균일 표면 전류 가정, `c_dl` 면적 무관)에서의 항등이다. 이중층을 면적에 비례시키거나 `A_eff` 를 확산에도 넣는 모델에서는 갈라질 수 있다. 그리고 **37호의 `k_p` · `R_s` 가 틀렸다고 단정하지 않는다** — `k_p` 는 LSV 환산 면적이 미인쇄라 측정과 "같은 양" 인지 모르고, `R_s` ↔ SEM 은 분말 투영 사진 한 장과의 대조다. 이완 시상수 불일치(4–5 자릿수)도 코드 없이 원인을 가르지 않는다.
- ★ **2026-09-23 (39호)**: **"`R_ct` 의 ×13 이 `k_p` 다" 라고 주장하지 않는다** — 후보는 셋(0.5 µm 아래 실접촉 · 계면 화학 `k_p` · 2전극의 상대극 In–Li 계면)이고 39호는 아무것도 가르지 않았다. 그리고 **`φ(P)` 추세 자체를 확정값으로 쓰지 않는다** — 같은 분할이 고정 혼합물의 부피비를 ×2 흔든다. 주장은 **"CT 로 잰 면적이 `R_ct` 변화의 작은 몫만 설명한다 — 그 분할을 믿는 한"** 까지다.
- ★ **2026-09-23 (40호)**: **R2 가 기준극 artifact 라고 주장하지 않는다** — `C₂` 가 표면 산화물 층 귀속과 두 자릿수 긴장한다는 것은 `ε_r` · `d` 가정 위이고, 꼭짓점 주파수는 인쇄된 "around" 다. **R3 세 값의 원인을 안다고 주장하지 않는다**(셀 · 시점 · 회로 중 무엇인지 지면이 말하지 않는다). 옴 몫 1 : 2.7 ↔ 1 : 3.2 는 LGPS 밀도 · 균질 분리막 가정 없이 질량비만 쓴 대조다.
- ★ **2026-09-23 (43호)**: **"`R_CT` 배증은 면적 손실이다" 도 "면적 손실이 아니다" 도 주장하지 않는다** — 1단계는 면적 서명, 3-a 는 반대, 3-b 는 1단계의 전제를 약화한다. 주장은 **"같은 호의 두 면적-불변 채널이 충돌하고, 1단계를 믿는 한 면적 손실이 용량 손실보다 크다"** 까지다. 그리고 **`(1−u)·φ` · `(1−u)(1−LAM)` 두 식은 우리 대수**이고 원전 명제가 아니다(원전은 두 채널을 대조하지 않았다). 흑연 0.6 mg 읽기는 4단계 일치(판독 한계 근처)로 고른 것이다.
- ★ **2026-09-23 (47호)**: **"리튬화한 쪽 Li 전극의 호가 작은 것은 거칠어짐이다" 도 "아니다" 도 주장하지 않는다** — τ 형 1단계는 면적 서명까지이고, 0.77 nm 는 균일 박리만 기각한다. 3-b 의 ×700–1000 은 0.1 Hz 에서 닫히지 않은 호의 `R` 하한 · 이상 RC 위다. 외부 기준 줄의 ×1.9 퍼짐은 Burns 쪽 값이 이 편에 재인쇄된 근사(요약본의 비 6.0 · 3.75 · 3.2 × 이 편 ∼5 · ∼16 · ∼47 Ω cm² 로 되짚으면 ≈30 · 60 · 150) 위다.
- ★ **2026-09-23 (48호)**: **"LTFS `R_CT` 증가는 `k` 쪽이다" 도 "접촉 손실이다" 도 주장하지 않는다** — 원문은 소거법으로 호를 고르고 비대칭으로 원인을 읽었을 뿐 곱을 가르지 않았다. 3-b 의 `C` 는 이상 RC · 기하 면적 · 그림 판독(argyrodite R) 위이고, 거칠기 범위는 전극 질량 미인쇄라 자릿수 판정까지다. **"2전극 호는 언제나 귀속 불가" 로 일반화하지 않는다** — 두 전극 호의 시상수가 겹친 이 셀 · 이 상태의 시연이다.
- ★ **2026-09-23 (46호)**: **"Li 금속 계면 저항 증가는 면적 손실이다" 도 "SEI 다" 도 주장하지 않는다** — 원전이 논증으로 배정했고 가르지 않았다는 것까지다. 4단계의 "≥2/3 가 0.1 Hz 아래" 는 **다른 셀 사이** 비교이고, 면적 ≈0.16 cm² 는 지면의 세 수를 맞추는 우리 추정이다. 역방향 짝은 후보 설계이고 이 편에서 판별에 성공하지 않았다.
- ★ **2026-09-23 (49호)**: **"적합된 직렬 R = 대역 위쪽 끝의 \|Z\|" 를 일반 정리로 주장하지 않는다** — 49호 한 셀에서 두 사례(다중사인 1 Hz · DC 10 Hz)가 맞은 것이고, 스펙트럼이 평탄(0.1–100 Hz 위상 ≤≈12°)해서 쉽게 맞는 조건이다. 가파른 호가 대역 끝에 걸린 셀에서는 적합 R 이 끝점 \|Z\| 와 다를 수 있다. 그리고 **t = 1/f 규약이 틀렸다고 하지 않는다** — 다른 규약이면 일치가 벌어진다는 그림 판독 위의 대조까지다.
- ★ **2026-09-23 (50호)**: **"16호의 SE 전도도 서사가 틀렸다" 고 주장하지 않는다** — 편 간 R·C 면적 서명은 **다른 SE 사이에서 면적당 이중층 용량이 같다는 약한 전제**와 Brug 근사 위의 우리 계산이다. 주장은 "그 비교가 곱을 가르지 않았다" 까지. 그리고 **수정 (ii)가 틀렸다고 하지 않는다** — 기하 논증은 합당하다. 주장은 "그 한 줄이 `j₀` 의 ×τ 를 정하고, 규약을 맞추지 않은 편 간 비교는 방향까지만 선다" 는 것이다. `dU/dc` 닻은 모형이 확산과 전하이동을 같은 `a_v` 로 통과시키는 **구조의 산물**이라 실접촉 θ 를 재는 채널이 아니다.
- ★ **2026-09-28 (59호)**: **"CSP 는 접촉이 아니라 누설 문턱을 읽는다" 고 주장하지 않는다** — 가능성이다. 주장은 "CE 한 비로는 어느 몫이 압력에 반응했는지 정해지지 않는다(41 · 52 · 17호의 CE 오염 실측)" 까지이고, 59호는 CE–압력 짝 자료를 공개하지 않아 어느 쪽도 검사할 수 없다.
- ★ **2026-09-28 (62호)**: **"압력 채널은 곱을 못 가른다" 를 정리로 주장하지 않는다** — Δx 를 멈추는 두 기구(고립 · 구조 열화)에 대한 우리 대수다. Δx 를 멈추지 않고 속도만 늦추는 접촉 손실(부분 피복)이라면 율에 따라 압력과 용량이 다르게 반응할 수 있다 — 검사하지 않았다. 그리고 **비 +14 % 를 `k_eff` 변화로 확정하지 않는다** — 부반응 몫 · 기저선 규약과 가르지 못했다는 것까지다.
- ★ **2026-09-28 (63호)**: **SOC 축 1단계의 "면적형 · 저항형" 을 측정으로 주장하지 않는다** — 전제 `C ∝ 면적` · CPE 환산(α 미상) · 셀 1 · 픽셀 판독 위의 분류다. 그리고 **식 (1) 의 `d` 가 입자 크기라고 하지 않는다** — 교정값이 입자 척도와 같은 자릿수라는 것까지이고, 그 값도 `D` 가정 위의 곱이다.
- ★ **2026-09-28 (64호)**: **사이클 축 1단계의 "노화분 저항형 · 4.6 V 가역분 면적형" 을 측정으로 주장하지 않는다** — 전제 `C ∝ 면적` · CPE 환산(식 · α 미인쇄) · 셀 1 · 로그 축 픽셀 판독 위의 분류다. 그리고 **"양극 호 = CAM \| SE 계면" 을 전제하지 않는다** — 원전이 분해를 집전체 쪽에 두므로 노화분 저항형은 "접촉 면적 손실이 아니다" 까지이고 "`j₀` 가 줄었다" 가 아니다. 4.0 V 호를 음극 호라고 단정하지도 않는다(`C` 자릿수 · τ 대역의 일치까지).
- ★ **2026-09-28 (29호 SI 보강)**: **"dependency 순위 = 창 끝 평탄 도달률" 을 일반 법칙으로 주장하지 않는다** — 식 (2) 한 모형 · 14 셀의 순위 일치다. 그리고 **sc84 · sc90-BM 의 참 `Q_M` 을 안다고 하지 않는다** — 형성 충전으로 세운 상한 밖이라는 것까지다(CA 앞 셋째 충전이 같은 끝 상태라는 가정 위).
- ★ **2026-09-28 (38호 SI 보강)**: **"창 ≈반 · 질량 ≈반" 을 기구 몫으로 쓰지 않는다** — 1 h 이완 · 기준 곡선 외삽 · 충전 가지 위의 게이지 분할이다. **공통 모드 10 mV ≈1–1.6 %** 는 추적 곡선을 끝점 근처에서 수치 미분한 크기이고, **S8 띠는 신뢰구간이 아니라** 빈별 최대 편차 포락선이다.
- ★ **2026-09-28 (65호)**: **GITT 피복률의 상수 1.2355 를 이 편 밖으로 옮기지 않는다** — 이 편의 `D_LE` · BET · `V_m` · `τ` 조합이다. 그리고 **곱 검사의 실패를 "`j₀` 쪽" 으로 옮기지 않는다** — 두 채널 모두 곱이고, `R2` 에는 전자 · 수송 몫이, `φ` 에는 펄스 SOC · 상대극이 섞인다. 첫 충전 상한은 상한이다(충전 쪽 분극 · SE 산화 전하가 섞이면 느슨해진다).
- ★ **2026-09-28 (66호)**: **교정 이동(x ≈0.067)을 22호 `θ` 의 오차로 옮기지 않는다** — 22호 `θ` 는 상 분율이라 교정에 걸리지 않는다; 걸리는 것은 `x_active` · `η` · 용량 닫힘(과 용량으로 θ 를 역산하는 길)이다. θ 별 수축 · 압력 몫은 액체 교정 곡선 위의 `[재현]` 이고, ASSB 격자가 그 곡선을 따른다는 전제는 없다.
- ★ **2026-09-28 (67호)**: **규약 항이 `Δx` 에서 늘 상쇄된다고 하지 않는다** — 두 교정 축 사이가 상수 이동일 때의 성질이고, NCM811 쌍에서도 충전 첫머리(δ 0.85–0.70)는 전압 맞춤이 +0.05…+0.09 로 모양이 다르다(율 C/10 ↔ C/20 이 섞인다). **첫 충전 교정의 두 항을 가를 방법은 이 페이지에 없다.**
- ★ **2026-09-28 (68호)**: **해석식의 기하 인자 분해가 곱을 가른다고 하지 않는다** — 인자마다 이름이 있을 뿐 전류에는 한 곱으로 들어간다. `A_eff ≙ φ_cov · P^e · P^i` 는 SOFC 식을 P2D 자리에 맞춘 우리 대수이고, 이 편의 `P^e` 자체가 인쇄식 ↔ 그림 두 꼴이다.
- ★ **2026-09-28 (69호)**: **사이클 번호 항이 첫 충전 교정의 오차 전부라고 하지 않는다** — 같은 셀 첫 ↔ 둘째 충전의 차이고, 교정을 **다른 셀 · 로트**로 옮기면 규약 · 시편 항이 따로 붙는다(22 ↔ 66호
  고 SOC 잔차 ≈+0.03 · +0.03). 그리고 NCM811 · 111 의 항을 다른 조성으로 옮기지 않는다 — 두 조성에서 부호까지 다르다.
- ★ **2026-09-28 (70호)**: **ASI 증가를 계면 곱의 어느 인자에도 배정하지 않는다** — 2전극(Li/SPE 계면 포함) · DC 저항 · 5/30 s 미분리 · 셀 형식 미인쇄. 이 편이 이 페이지에 주는 것은 "적용 불가" 와 "CE ≈101 % ↔ −44 %" 표본 하나다.
- ★ **2026-09-28 (71호)**: **코팅 기구 · 열간 압착 대조를 곱의 어느 인자에도 배정하지 않는다** — 둘 다 재인용 진술이고 원전 조건(면적 · 압력 · 셀 수)이 지면에 없다. Fig. 8a 의 주파수 표지로 1단계를 돌리지 않았다 — 재인용 그림을 판정 입력으로 쓰지 않는다는 지시를 따랐다.
- ★ **2026-09-28 (72호)**: **R3 증가를 면적 · `j₀` · `θ` 중 어느 인자에도 배정하지 않는다** — 저자의 `j₀` 배정은 가정이고 `θ` 배제는 R2 이름표 추론이며, 가를 Q3 는 인쇄되지 않았다. 이 편이 이 페이지에 주는 것은 "적합 · 미인쇄 `C`" 라는 결손의 형태와 저자 곱 서술의 기록까지다.
- ★ **2026-09-28 (73호)**: **"두 차단 셀 교차 대입" 이 호 배정을 확정한다고 하지 않는다** — 후보 줄이고, 근거는 한 조성(42 vol%) 래스터 판독 위의 우리 `[재현]` 이다. 50호의 처리(계면 호 빼기)가 50호 셀에서 틀렸다고도 하지 않는다 — 셀 · 재료가 다르다.
- ★ **2026-09-28 (74호)**: **액체 NMC111 의 신품 `j₀(x)`(×100)를 ASSB 로 옮기지 않는다** — 기준선이 필요하다는 논거의 크기일 뿐 ASSB 값이 아니다. 그리고 **원전의 `x` 의존 배정(고유 `i₀` · `(1 − c)ˢ`)을 측정으로 쓰지 않는다** — `S(x)` 일정은 액체의 암묵 가정이고 `C(x)` 는 인쇄되지 않았다.
- ★ **2026-09-28 (75호)**: **균질 모형의 곱 성질을 실측 셀의 축퇴로 옮기지 않는다** — `a_s ↔ k` 항등은 이 모형 식(확산 경계조건 미인쇄)의 성질이다. 실측 ASSB 에서 접촉 면적과 `j₀` 가 가려지지 않는다는 뜻으로 쓰지 않는다 — 그 판정은 측정 채널(1단계 `C`)이 한다.
- ★ **2026-09-29 (76호)**: **"옴 지배면 곱이 깊이 분포에 안 찍힌다" 를 실측 ASSB 의 성질로 쓰지 않는다** — 이 편 모형 입력(액체 `i₀,ref` · 영상 경계)의 Wa `[재현]` 에서 나온 영역 조건이다. 실측 셀의 Wa 는 계면 `j₀` 측정이 있어야 정해진다.
- ★ **2026-09-29 (77호)**: **"이진 연결 = 면적 노브의 0 차 극한" 을 이 편 저자의 명제로 쓰지 않는다** — 저자는 면적을 향후 과제로 적었을 뿐이고, 0 차 극한은 이진 척도의 성질을 우리가 읽은 것이다.
- ★ **2026-09-29 (78호)**: **4.6 V NMC 반쪽 저하를 면적(LAM) 쪽으로도 `j₀` 쪽으로도 배정하지 않는다** — 저자 배정(저항)이 한 기구(용출) 제거 논증 위에 있다는 것과, 표면층이 두 인자에 함께 들어간다는 `[해석]` 까지다. 액체 반쪽의 문장을 ASSB 계면의 성질로 옮기지 않는다.
- ★ **2026-09-29 (79호)**: **깊이 분해 구배를 곱의 어느 인자(면적 · `j₀`)에도 배정하지 않는다** — 계면 채널이 없는 액체 편이고, 저자 기구(전해액 농도)는 정성이다. 두 상 평균 순서의 경고는 이 편 그림 둘의 `[재현]`(Fig. 2c ↔ 3) 위다.
- ★ **2026-09-29 (80호)**: **측면 `η(r)` 을 곱의 어느 인자(면적 · `j₀` · `ε_p`)에도 배정하지 않는다** — 계면 채널이 없는 액체 코인셀이고, 저자 기구(분리막 공극률)는 모형 가정(Ξ 0.75)이다. 면적 평균 ↔ 중앙 5–8 % 는 그림 8 래스터 판독 위의 `[재현]` 이다.
- ★ **2026-09-29 (81호)**: **힘 지수(−1/2 · −1/3 · −1)가 면적과 `j₀` 를 가른다고 주장하지 않는다** — 종설이 옮긴 접촉 역학 식의 가정(압력은 `A` 만 움직인다)을 검사할 표지 후보이고, 같은 지면 안에서 지수가 다투며(오기 · −1 주장) 데이터 적합은 0 이다. 양극 계면의 `R(P)` 는 이 편에 없다.
- ★ **2026-09-29 (82호)**: **82호 모형 면적(×8.6) · 피복 φ 를 `A_eff` 의 측정으로 쓰지 않는다** — 입력 PSD 가 측정이 아니고 상 분율 표기가 뒤바뀌었다. "면적 노브 · 수송 노브가 한 손잡이에 묶였다" 는 이 편 설계에 대한 해석이지 곱의 분리가 아니다.
- ★ **2026-09-29 (83호)**: **83호 모의 EIS 의 "Rct" 감소를 계면(`A_eff · j₀`)의 변화로도, 수송 몫의 정량으로도 쓰지 않는다** — 1D 모형 파라미터 · 추출 회로 · 정규화가 미인쇄이고, 계면이 고정이라는 것은 모형 가정(SI (5)) 위의 서술이다. "수송 손잡이가 계면 판독을 움직인다" 는 모형판 관찰까지다.
- ★ **2026-09-29 (84호)**: **84호 1단계 판독(화학형 τ ×1.94 ↔ 면적형 τ ×0.85)의 어느 쪽도 곱의 인자(면적 · `j₀`)에 배정하지 않는다** — 갈림은 상태 이름표 해석이고, 막대 대조는 정황이며, Q · n · 셀 수가 미인쇄다. 그리고 **17호 함정이 25호 셀에서 없었다고 하지 않는다** — 상대극 교체 대조는 84호 셀(C/20 · 압력 · 온도 미인쇄 · 셀 하나씩)의 용량 축에 대한 것이고, 25호 본문 ref 23 문장은 대조 전이다.
- ★ **2026-09-29 (85호)**: **τ 비(×2.2)를 계면 저항률의 측정값으로 쓰지 않는다** — `C ∝ A` · 같은 ε · 신품 · 면적 미인쇄 위의 판독이고, 85호 저자의 "ρ ↑ · A ↑↑" 가 틀렸다고도 하지 않는다 — 그 Ea 수치가 재현되지 않는다는 것까지다.
- ★ **2026-09-29 (86호)**: **GITT "피복률 83.9 %" 를 면적의 측정으로도 틀린 값으로도 쓰지 않는다** — `D` 가 지면에 없어 재현 불가하고, 첫 충전 등가는 정적 고립 차의 상한(CV 몫 · 기생 전하 · 산포 위)까지다. **R_bulk 증가를 어느 층에도 배정하지 않는다** — 논하지 않았다는 것까지다.
- ★ **2026-09-29 (87호)**: **이 종설의 "면적 · 점접촉 · 계면층 = 한 저항" 서술을 곱이 풀리지 않는다는 증거로도, 풀린다는 증거로도 쓰지 않는다** — 1차 자료 0 이고 설계 어휘 수준의 표본까지다. 대조군 후보([86] · [120] · [79])는 원전 미열람이다.
- ★ **2026-09-29 (88호)**: **88호의 "접촉 악화 → 계면 임피던스 → 분극 · 전류 집중" 사슬을 곱의 어느 인자(면적 · `j₀`)의 측정으로도 쓰지 않는다** — EIS 0 인 서술이고 음극 판(Si \| SE)이다. 그리고 **200 ↔ 460 MPa 의 용량 차를 면적 인자의 대조군으로 쓰지 않는다** — 셀 사이 비교(각 셀 하나 · 200 MPa 세트 제조 절 미인쇄)이고 압력은 파괴 · 접촉 · 압착 균열을 함께 움직인다.
- ★ **2026-09-29 (89호)**: **89호 ICE · CE 를 곱의 어느 인자나 Li 재고 손실의 측정으로 쓰지 않는다** — 음극 저장고 셀이고 재고비(면적 · 양극 질량)가 미인쇄다. 그리고 **"전도 ↑ → 분해 ↑ → SEI" 문장을 `j₀` 인자의 측정으로 쓰지 않는다** — XPS 정성이다.
- ★ **2026-10-02 (90호)**: **90호 C_eff 판독을 면적 · `j₀` 인자의 측정으로 쓰지 않는다** — 저자 값이 아니라 예치 DRT 위 우리 `[재현]`(골–골 적분 · 창 경계 ±≈30 % · 기하 면적)이고, 전제 `C ∝ 면적` · 같은 상태 조건(유지 전위 ↔ 표류하는 1C 방전 끝)이 서지 않은 자리가 있다. 그리고 **cycle P_C1 의 `R` ↓ · `C` ↑ 를 접촉 면적 증가로 배정하지 않는다** — 상태 표류의 `j₀(x)` · 화학 용량 몫과 가르지 않았다.
- ★ **2026-10-02 (92호)**: **92호의 비선형도 차이를 면적 · `j₀` 어느 인자의 측정으로도 쓰지 않는다** — 같은 전류 진폭에서 \|Z\| ×10.5–12.4 인 두 셀의 대비이고, 순수 BV 의 `A·j₀` 항등과 "같은 방향" 은 `[재현·가정]` · `[해석]` 이다. 그리고 **비선형 진폭 채널이 원리상 곱을 못 푼다고 일반화하지 않는다** — 면적 스케일이 다른 확산 비선형이 섞이면 지렛대가 생길 수 있다(시험 0).
- ★ **2026-10-02 (93호)**: **이 편의 "입력을 재라" · "비표면적 진화" 제안을 곱이 풀린다는 증거로도, 안 풀린다는 증거로도 쓰지 않는다** — 1차 자료 0 이고 방법론 문장 수준의 표본까지다. 56호의 `j₀` 면적 미정의는 56호 digest 전사다.
- ★ **2026-10-02 (94호)**: **계면 법칙 쌍의 차를 곱이 관측으로 풀린다는 증거로 쓰지 않는다** — 모형이 A 를 구성으로 알고, mesh tying 짝은 실험에 없는 반사실이다. BV ↔ 농도 분극 분해(≈6 mV ↔ 67 mV)와 결손 4.78 ↔ 4.5 %p 는 색 막대 끝값 · det F 근사 위의 `[재현·가정]` 이다.
- ★ **2026-10-02 (95호)**: **정규화 DFN 의 `(k̂₀, R̂_f)` 곱 일정 서명을 면적 손실의 관측 채널로 쓰지 않는다** — 인쇄 식 위의 우리 대수(`[해석·대수]`)이고 이 편은 열화 · 접촉 · 노화 축 추정을 하지 않았다; 묶음의 정확성은 본문이 적지 않은 `α_c = 1 − α_a` 에 기댄다. 그리고 **양극 `u` ≈ `LAM_PE` 를 이 편의 명제로 옮기지 않는다** — 범위 선택(`R̂_f,p` [0, 0]) 위의 대수다.
- ★ **2026-10-02 (96호)**: **집약 모형 EIS 의 전극별 `(C̄dl, k̄0)` 같은 비율 이동을 면적 손실의 관측 채널로 쓰지 않는다** — 모형 정의(식 [1] · 그림 1) 위의 우리 대수(`[해석·대수]`)이고, 이 편은 노화 · 접촉을 다루지 않았으며, 전극 배정이 τ 순서 가정 · C̄dl 이 CPE 계수(n_dl 0.90–0.92)라 노화 셀에서 그 서명이 서는지는 시험된 적이 없다.
- ★ **2026-10-02 (97호)**: **겉보기 강성 `k_app`(0.085–0.40 MPa µm⁻¹)를 측정 강성으로도, 압력 진폭을 활성 분율의 측정으로도 쓰지 않는다** — `k_app` 는 그림 2a 부피 % · 면적 · 몰질량 가정 위의 `[재현·가정]` 이고 이 편에 노화 축이 없다; 곱의 세 인자(강성 · 기저선 · 상대극 몫)를 같은 지면의 수치로 보인 것까지다.
- ★ **2026-10-03 (98호)**: **기하 면적당 c_dl 꼴을 'C ∝ 면적' 의 검증으로 쓰지 않는다** — 면적 하나 · 열화 0 인 신품 적합값이고, 등가 유전 두께는 ε_r 를 c_geo 에서 역산한 가정 위의 `[재현·가정]` 이다. 그리고 **R·C 면적 불변을 이 편의 관측 결과로 쓰지 않는다** — 인쇄 식 · 표 2 단위 위의 우리 대수(`[해석·대수]`)다.
- ★ **2026-10-03 (99호)**: **손잡이 없는 추정기의 SOC 편향을 접촉 · LAM 진단 신호로 쓰지 않는다** — A_eff ×0.5 → 평탄 −0.040 은 i₀ 한 점(10C · 중간 SOC) 위의 `[재현·가정]` 이고, 이 편은 열화를 다루지 않았다. 그리고 **k_pos ×1/100 '비현실' 배제를 열화 셀의 시험 결과로 쓰지 않는다** — 신품 박막 모형의 OAT 행 하나다.
- ★ **2026-10-03 (100호)**: **축약 모형의 면적 ↔ 두께 축척 대칭을 '면적 손실과 LAM 이 실제 셀에서 안 갈린다' 는 측정으로 쓰지 않는다** — 양극 출력만 본 인쇄 식 · 표 위의 `[재현·대수]` 이고(전해질 이득의 A·D_Li⁺ 곱이 그 방향을 원리적으로 고정한다), 이 편은 열화 · 접촉을 다루지 않았다. 그리고 **37호 A_eff 의 대칭을 이 편의 결과로 옮기지 않는다** — 37호 digest 전사 위의 계보 해석이다.
- ★ **2026-10-03 (101호)**: **면적 ↔ 염 농도 정확 대칭을 'ASSB 에서 접촉 손실이 전해질 염 손실과 안 갈린다' 는 측정으로 쓰지 않는다** — 액체 완전 해리 모형의 출력 구조(`[재현·대수]`)이고 SE · 접촉은 그 편에 없다. 그리고 **시간 경과의 L 분리를 저자의 진술로 옮기지 않는다** — 그림 화소 판독 위의 우리 재풀이다(저자가 무엇을 바꿨는지 인쇄 0).
- ★ **2026-10-03 (102호)**: **측정 D̃ 의 두 곱(D̃·(S/Vm)² ↔ D̃/L²)을 'ASSB 에서 면적 손실과 확산 손실이 안 갈린다' 는 측정으로 쓰지 않는다** — 액체 셀 측정 역모형의 구조(`[재현·대수]`)이고 접촉 · 열화는 그 편에 없다. 그리고 **EIS ↔ GITT/PITT 시간 상수 불일치를 저자의 진술로 옮기지 않는다** — 화소 판독 · 반사 경계 · L = 두께 가정 위의 우리 계산이다.
- ★ **2026-10-03 (103호)**: **결합 항 묶음 A 와 V_str ≡ OCP 정규 용액 항을 'ASSB 에서 응력이 OCV 맞춤을 오염시킨다' 는 측정으로 쓰지 않는다** — 모형 인쇄 식 위 대수(`[재현·대수]`)와 층 평균 닫힌 꼴 재현이고, 이 편의 크기는 면내 강체 구속(GPa)에 매달린다. 그리고 **'응력 평형 몫' 을 셋째 혼동원의 실측으로 옮기지 않는다** — 실셀에서 그 몫은 시험된 적이 없다.
- ★ **2026-10-03 (104호)**: **사이클별 모형 상태를 'ASSB 감쇠의 LAM ↔ 저항 배정' 의 측정으로 쓰지 않는다** — 열화 항 0 인 모형의 곡선이 넷이고 C_max 하나로는 처음 전압 차가 안 난다는 지면 · 판독 사실 위의 `[해석]` 이고, 바꾼 것은 인쇄 0 이다. 그리고 **확산 묶음의 숨은 길이(≈1 µm)를 저자 구현의 사실로 쓰지 않는다** — 평면 확산 상한 위의 역산(`[재현·가정]`)이다.
- ★ **2026-11-17 (105호)**: **곱 A_f·i₀ 와 Tafel 영역의 율 무관 박리 몫을 'ASSB 에서 율 스윕이 접촉 손실과 `LAM_PE` 를 못 가른다' 는 측정으로 쓰지 않는다** — 이 편 인쇄 i₀ · 대칭 BV · 균일 계면 전류 위의 `[재현·대수]` 이고, 실셀의 i₀ · 접촉 분포는 시험된 적이 없다. 그리고 **이 편이 두 손잡이를 '갈랐다' 고 쓰지 않는다** — 모형이 면적을 역학으로 계산했다(구성)는 것이지 관측으로 식별했다는 것이 아니다.
- ★ **2026-11-17 (106호)**: **'접촉 손실 ≡ 면적형 LAM_PE' 를 이 계보 모든 모형의 명제로 넓히지 않는다** — 이 편 식 (17)–(18)('최악의 경우' 정의) 위의 항등이고, 9 · 37호 꼴(`A_eff` 는 BV 분모 · ε_p 는 용량)에서는 용량 채널로 깨는 길이 남는다. 그리고 **그림 6 의 압력 → 접촉 수치를 곱을 푸는 자극의 크기로 쓰지 않는다** — 인쇄 식 (26)(1제곱) 위의 값이고 같은 편 식 (22)–(23) 과 어긋난다.
- ★ **2026-11-17 (107호)**: **ASSB 첫 사이클 면적 손실 ≤8 % 를 접촉 손실 부재의 측정으로 쓰지 않는다** — Warburg · R_ct 겹침의 우리 재현(D̃ 불변 · W · 반무한 창 · 셀 하나 가정)이다. **R_ct 의 BET 규약은 추론**(그림 3b ↔ 4b 한 쌍 · 인쇄 0)이고, LEB 나머지 몫은 배정하지 않았다. 그리고 **106호 항등의 두 쪽이 다른 값을 준다는 것을 '접촉 ↔ LAM 이 갈렸다' 로 쓰지 않는다** — W 는 통째 고립과 참 LAM 을 같은 꼴로 본다.
- ★ **2026-11-17 (108호)**: **V–log i 기울기에서 얻은 α_eff 를 이 셀의 계면 물성으로 쓰지 않는다** — 2전극 합 · 네 점 · 0.78 decade 위의 값이고, 주장은 단일 Tafel 해석과 안 맞는다는 것까지다. 그리고 **완전지 첫 결손 세 몫의 크기를 정하지 않는다** — 반쪽 결손(25 · 13 %)은 다른 셀이다.
- ★ **2026-11-17 (109호)**: **3D 해상 모형의 면적 손잡이가 균일 곱보다 ×5–19 약하다는 것을 '곱이 풀린다' 로 쓰지 않는다.** 기준선(R_ct ∝ 1/θ · R_Ca 66)은 우리 가정이고, 저자는 오히려 계면층 ↔ 면적을 임피던스로 못 가른다고 인쇄했다 — 주장은 "같은 관측에 붙는 θ 라벨이 모형 꼴에 따라 갈린다" 까지다.
- ★ **2026-11-17 (110호)**: **함량 축 1단계(저항형)를 계면층 '측정' 이나 100 사이클 감쇠의 배정으로 쓰지 않는다** — 첫 충전 뒤 한 점 · 셀 사이(함량마다 다른 셀 · 무탄소는 63호 적합값과 수치 일치) · CPE 환산 α 민감 · 전제 `C ∝ 면적` 위이고, '곱 밖 직렬 RC' 는 저자의 호 배정(기준극 0 · 63호 위임)에 기댄다.
- ★ **2026-11-17 (111호)**: **음극 판 `ρ_int/θ_a` 비의 대리량 셋(DC 1/θ · XCT 선 점유 · EIS 호)을 접촉 분율의 측정으로 쓰지 않는다** — 셀 · 측정 상태가 서로 다르고 우리 화소 판독 · 1/θ 가정 위의 값이며, ×2–4 갈린다는 것까지다. 그리고 **46호 '역방향 반쪽 짝' DC 판의 통과를 '계면층 성장 0' 의 측정으로 쓰지 않는다** — 도금 쪽 상한(≤ +3.4 mV)은 '도금이 접촉을 되돌린다' 는 저자 명제 위에서만 선다.
- ★ **2026-11-17 (112호)**: **61 % 피복률이나 [8] 의 '31 %' 가 틀렸다고 하지 않는다** — 두 값이 √D·a_BET 곱 위의 배정이라는 것 · 같은 상수 확인이 지면에 없다는 것 · 첫 충전 상한이 침투 ↔ 건식 무바인더의 정적 이득을 상한 ≤0 으로 묶는다는 것(그림 값 위 — 표 S2 CE 76.6 % 가 맞으면 뒤집힘)까지다.
- ★ **2026-11-17 (113호)**: **면적 쌍(SC ↔ PC · BET ×2.85)을 2단계 '면적을 아는 대조군' 의 충족 표본으로 쓰지 않는다** — 같은 쌍이 균열 성향 · PSD · 잔류 Li 를 같이 바꾸고, `C` 가 지면에 없으며, R3 가 SE 에 따라 면적과 반대 방향으로도 움직인다(교호 +1.28 dex · 셀 하나씩). 곱 문장 ① 은 인쇄 표(S4) 위 산술이다.
- ★ **2026-11-17 (114호)**: **회수 분할(η 형 89 %)을 `A_eff` 측정으로 쓰지 않는다** — η 항은 접촉 면적 · 고상 경로 · 계면 동역학의 곱이고 시험은 셋을 한꺼번에 바꿨다(다른 셀 · 첫 사이클). R3 '(φ·j₀) ×9.1' 은 BET 를 기준 면적으로 쓴 대수다(BET 는 SE 가 닿는 면적이 아니다).
- ★ **2026-11-17 (115호)**: **같은 자료 두 표(91 ↔ 115)의 전해질 차를 'ASSB 박막 SE 매개변수가 식별되지 않는다' 의 측정 증명으로 쓰지 않는다** — 모형 구조가 달라 비교된 것은 두 모형의 적합점이고, 같은 모형 안 식별성(91호 국소 CRB)과는 다른 물음이다. 고립 면적 ≡ c_max 도 1D 평면 모형 위의 `[재현·대수]`(복합 전극 · 측정 0)다.
- ★ **2026-11-17 (117호)**: **R·σ 3.9 decades · 같은 σ 에서 R ×24 를 'Li \| LLZO 에서 접촉 면적과 계면 화학이 따로 움직인다' 는 측정으로 쓰지 않는다** — 그림 5 래스터 판독 위의 면적 하나 모형 기각까지이고 두 인자의 크기는 지면에 없다 · `[재현·가정]` C_eff ×15–21 은 'C ∝ A' 가정 · 두 대표 셀 · 안 닫히는 표 위의 시연이다.
