---
title: "Li-In 기준 전위의 실제 폭 — 0.62 V 가 평탄한 조건과 벗어날 때의 크기"
description: "In sulfide ASSB half-cells the Li-In counter electrode is assumed to sit at a flat 0.62 V vs Li+/Li; three-electrode measurements show the plateau holds only while the composition is inside In+LiIn AND the separator-side LiIn is not depleted, and that leaving either condition moves the reference by -0.2 V to +0.7 V, which is indistinguishable from LAM_PE or LLI in a two-electrode cell"
created: 2026-09-22
updated: 2026-12-24
type: concept
tags: [assb, battery, degradation, research]
sources: [raw/papers/jung2020_ni-rich-compliant-microstructure-ncm-assb.md, raw/papers/han2021_single-vs-polycrystalline-nca-sulfide-halide-se.md, raw/papers/kim2017_infiltration-solution-processable-se-conventional-electrodes.md, raw/papers/kasemchainan2019_critical-stripping-current-void-dendrite-li-anode.md, raw/papers/zhang2017_carbon-additives-lgps-ssb-decomposition.md, raw/papers/takada1996_oxysulfide-glass-solid-state-lithium-battery.md, raw/papers/ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte.md, raw/papers/ansah2021_assb-fem-parametric-sweep-thickness-diffusivity.md, raw/papers/koerver2018_chemo-mechanical-expansion-molar-volume-ocv-pressure-stress.md, raw/papers/truong2025_calendar-vs-cycle-aging-protocols-drt-assb.md, raw/papers/kim2023_argyrodite-coated-ncm-normal-pressure-assb.md, raw/papers/oruemendizabal2023_multiconfiguration-geis-drt-nmc622-lpscl-li-interfaces.md, raw/papers/minnmann2021_charge-transport-bottlenecks-tlm-ncm622-lpscl.md, raw/papers/jung2015_sulfide-assb-bulk-type-issues-challenges-review.md, raw/papers/zaghib1999_lto-negative-electrode-spe-polymer-li-ion.md, raw/papers/nam2018_dry-vs-slurry-mixed-electrodes-binder-gitt-coverage.md, raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd-si.md, raw/papers/koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps.md, raw/papers/zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb.md, raw/papers/zhang2017_in-situ-pressure-electrochemical-expansion-assb.md, raw/papers/dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer.md, raw/papers/solchenbach2016_gold-wire-micro-reference-electrode-liquid-t-cell.md, raw/papers/schlenker2020_li6ps5cl-li-metal-lifetime-three-electrode.md, raw/papers/hertle2023_micro-reference-electrode-lithiated-gold-wire-assb.md, raw/papers/jin2015_lithium-silicide-anode-electrode-design-assb.md, raw/papers/fukunishi2023_graphite-three-electrode-impedance-cyclability.md, raw/papers/santhosha2019_indium-lithium-electrode-phase-formation-redox-potential.md, raw/papers/nam2018_three-electrode-assb-failure-modes-li-in-depletion.md, raw/papers/ikezawa2020_lto-reference-electrode-assb-three-electrode-eis.md, raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd.md, raw/papers/yanev2024_li-in-alloy-anode-kinetic-limitations.md, raw/papers/ramanayagam2026_stack-pressure-three-electrode-assb-impedance.md, raw/papers/vadhva2021_eis-for-assb-theory-methods.md, raw/papers/shi2020_mechanical-degradation-assb-cathode.md, raw/papers/fukunishi2023_ncm523-three-electrode-impedance-degradation.md, raw/papers/yoshida2024_four-electrode-assb-cell-li-transport.md, raw/papers/chang2020_embedded-in-reference-electrode-assb-limiting-factors.md, raw/papers/sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode.md, raw/papers/koerver2017_capacity-fade-interphase-chemomechanical-ncm811-lps.md]
confidence: medium
explored: false
verificationStatus: verified
verifiedAt: 2026-12-24
verifiedBy: agent
claimType: empirical
evidenceScope: multi-source-primary
---

# Li-In 기준 전위의 실제 폭

> `assb` 축의 **열 번째** 개념 페이지다. 닻은 [[assb-contact-loss-vs-lampe]] 의 **Q5**.
>
> ★ **이 페이지가 필요한 이유**: 닻 카드의 출발 전제가
> "전고체 음극(Li-In · Li 금속 · 무음극)은 **OCP 가 평탄**하므로 완전지 OCV 는
> 사실상 **양극 곡선 하나가 늘어나고 밀린 것**" 이었다. 그 전제가 참이면
> `5 → 3` 파라미터 붕괴가 일어나고 우리 문제가 싸진다. **그런데 "밀린 양"이
> 흔들리면 그 이동은 `LLI` 와 모양이 같고, "평탄" 이 깨지면 잘린 끝은 `LAM_PE` 와
> 모양이 같다.** 이 페이지는 **그 흔들림의 크기를 측정값으로 적어 두는 곳**이다.

## 정의 — 세 가지를 갈라 부른다

| 이름 | 무엇 | 크기(현재 근거) |
|---|---|---|
| **① 열역학 평탄 폭** | In+LiIn 2상 공존역 안에서, 국소 평형일 때 전위가 변하는 폭 | **±10 mV 안** (17호 — 2026-09-22 까지 가장 좁은 값; 뒤에 41호 반폭 ≈6 mV(전류 중) · 42호 ±≈8 mV(0.5 h 이완 · 액체) · 108호 ≈9 mV 처짐(2 h 이완 · 유리 SE) 판독이 더해졌다) |
| **② 조성 이탈 (Li-rich)** | Li 가 더 들어와 Li₅In₄·Li₃In₂ 가 생기면 전위가 **내려간다** | **−0.2 V**(17호) · 원전 적정 **−0.28 V / 1.9 at%**(InLi 단상) → 0.339 · 0.122 V 평탄(42호, 액체) |
| **③ 국소 고갈 (In-rich)** | 분리막 접촉면의 LiIn 이 다 빠져 In-rich 층이 되면 **올라간다** | **+0.4 … +0.78 V** |

★ **②와 ③은 성질이 다르다.** ②는 **전극 전체의 조성**이 움직인 것이고 ③은
**계면의 국소 조성**이 움직인 것이다. ②는 **충전 중**에, ③은 **방전 중**에 생긴다.
⇒ **부호가 반대이고 시점도 반대다.**

★★★ **2026-09-23 (21호) — ③ 은 두 성질로 갈린다** (`[도표]`+`[추론]`, 근거 §21호 ③):
**③-a 뒤에 In₁Li₁ 재고가 있다**(Li 박 뒷면 조립) → 전류를 끊으면 **≈0.1 h 안에 0.62 V 로 복귀** =
**농도 과전압**. **③-b 뒤에 재고가 없다**(순수 In 을 다 뺀 것) → **≈0.96 V 에 머문다** = **개방회로에서도
남는 이동**. ⇒ 17호 CA 정상 1.35 V 는 조립상 **③-a** 쪽이다(⚠ 다른 셀·압력·전류에서 본 대리 판정).

## 근거 — 편별 실측 (1차 측정만)

### ★★★★ `assb` 17호 (Yanev et al. 2024) — 이 축의 본체

`raw/papers/yanev2024_li-in-alloy-anode-kinetic-limitations.md`.
NCM811(단결정) ‖ Li₆PS₅Cl ‖ Li-In, **3전극 (Li 금속 도금 Cu 선 RE)**, 50 MPa,
0.1 C 및 CA(초기 ≈16 mA cm⁻² ≈ 5.7 C). 조건당 **셀 1 개**.

| 상태 | `E_CE` vs Li⁺/Li | 0.62 V 에서 | 근거 |
|---|---:|---:|---|
| 문헌 인용 (쿨로메트릭 적정, Santhosha 2019 — **액체셀** LiTFSI DOL/DME, 0.5 h 이완, 42호) | **0.62** | — | `[인쇄]` |
| **개방회로 실측** | **없다** | — | **재지 않았다** |
| 0.1 C 충전 (foil · 복합 모두) | 0.61 | −10 mV | `[인쇄]` |
| 0.1 C 방전 초기 (둘 다) | 0.63 | +10 mV | `[인쇄]` |
| 0.1 C 방전 종료, **복합** | 0.63 | +10 mV | `[도표]` Fig. 4c |
| 0.1 C 방전 종료, **foil** | **≈1.0** | **+≈0.4 V** | `[도표]` Fig. 4c (논문은 수치 없음) |
| CA 정상(전류 → 종료기준 0.02 C), **복합** | 0.64 | **+20 mV** | `[인쇄]` |
| **CA 정상, foil** | **1.30–1.40** | **+0.68 … +0.78 V** | `[인쇄]` + `[도표]` |
| 과리튬화 (foil 50 at% · powder 44/47 at%) | ≈0.42 | **−0.2 V** | `[인쇄]` |

**전체 폭 0.42 → 1.40 V ≈ 0.98 V**, 그리고 **양 끝이 모두 "Li-In 음극" 이라 불린 셀**이다.

★★★ **핵심 계산 — "과전압" 의 몇 %가 옴인가** (`[재현]`, 논문이 하지 않은 연결):
3전극의 `E_CE` 에는 **CE–RE 분리막 구간의 미보상 옴 강하**가 들어간다. 그 저항은
같은 논문 Fig. 5 의 **CE/RE 고주파 절편**으로 읽힌다 — `[도표]` **foil ≈28.7 Ω**.
셀 면적 1.131 cm², 공칭 3.167 mAh.

| 구간 | 전류 | `I·R(CE–RE)` | 관측 `ΔE_CE` | **옴 몫** |
|---|---:|---:|---:|---:|
| 0.1 C | 0.317 mA | 9.1 mV | ±10 mV | **≈100 %** |
| CA 초기 | ≈18 mA | 0.52 V | +0.68 V | **≈76 %** |
| **CA 정상** | **≤0.063 mA** | **≈1.8 mV** | **+0.73 V** | **≈0.2 %** |

⇒ **세 결론**:
1. **0.1 C 에서 보고된 "음극 과전압 ≈10 mV" 는 옴 강하와 구별되지 않는다.**
   ⇒ **열역학 평탄 폭 ①의 상한이 ±10 mV 이고, 이 실험은 그보다 좁게 재지 못한다.**
2. **CA 초기의 거대한 돌출(0.7 ↔ 1.3 V 요동)은 대부분 옴이다** — 전류 요동의 그림자.
3. ★★★★ **CA 정상 구간은 옴이 아니다.** 전류가 종료 기준까지 떨어진 뒤에도
   `E_CE` 가 **≈1.35 V 에 6 h 이상 머문다.** 옴 몫 0.2 %.
   ⇒ **과전압이 아니라 Li 가 거의 빠진 In 표면의 (준)평형 전위다.**

★★★★ **그래서 이 축의 대표 숫자는 이것이다**:
> **같은 프로토콜 · 같은 전류(≈0) · 같은 공칭 조성(40 at% Li) 의 두 Li-In 음극이
> `E_CE` = 0.61 V ↔ 1.35 V, 즉 ≈0.74 V 갈린다. 차이는 제조법뿐이다.**
> (Li-In 분말 + SE 분말 복합 ↔ Li 박 + In 박을 셀 안에서 압착)

⚠ **"평형 전위" 는 `[해석]` 이다.** 확실한 것은 **"옴이 아니다"** 까지다 —
17호는 **CA 종료 후 이완 곡선을 재지 않았다**(digest G2). 그 한 번의 측정이
"과전압" 과 "기준 전위 이동" 을 가른다.

### ★★★ `assb` 16호 (Ramanayagam et al. 2026) — 셀 간 재현성

`raw/papers/ramanayagam2026_stack-pressure-three-electrode-assb-impedance.md`.
`[도표]` Fig. S3 — **두 셀의 In–Li 평탄 전위가 0.58 V ↔ 0.47 V, Δ ≈110 mV** 로 갈린 채
같은 "vs Li/Li⁺" 축에 그려진다. 둘 다 2상역 안(`x_Li` 0.18 / 0.14)이고
`[재현]` 0.1 C 과전압 ≈5 mV 로는 설명되지 않는다. **논문 무언급.**

★ 그리고 같은 편이 **평탄 구간 안에서 동역학이 움직이는 것**을 보인다 —
`[도표]` 음극 DRT 봉우리 **18.6 → 1.2 (≈15 배)**.
⇒ **"음극이 평탄하다" ≠ "음극이 조용하다".**

⚠ 16호와 17호의 **절대값이 다르다** (0.47–0.58 ↔ 0.61–0.63 V). 원인 후보:
기준극이 다르고(Au/W μ-RE ↔ Li 금속) 압력이 다르고(97/389 ↔ 50 MPa) SE 가 다르다.
**둘 다 자기 기준극을 검증하지 않았으므로 어느 쪽이 옳은지 정할 수 없다.**
`[해석]` **이 불일치 자체가 이 축의 현재 상태다.**

### ★★ `assb` 10호 (Vadhva et al. 2021) — 분야가 인쇄한 경고 (⚠ 재인용)

`raw/papers/vadhva2021_eis-for-assb-theory-methods.md`.
`[인쇄]` "during discharge the **anode interface resistance increases becoming greatest
at the end of discharge** … ascribed to the **degree of lithiation of the In–Li alloy
anode, which becomes more In-rich during discharge**."
⇒ **17호가 이것을 전위 채널로 1차 측정한 것**이다.

`[인쇄]` 그리고 전극-주파수 귀속이 **In–Li 셀에서 LMA 셀과 반대**이며
`[인쇄]` "highlights the need for thorough EIS studies on a **system-by-system basis**".

### ⚠ `assb` 4호 (Shi et al. 2020) — 고정 가정의 사례

`raw/papers/shi2020_mechanical-degradation-assb-cathode.md`.
`[인쇄]` "cycled between 1.4 and 3.7 V vs. In (between 2 and 4.3 V vs. Li/Li⁺)" — **오프셋 0.6 V 를 고정 가정하고
검토하지 않는다**(`indium` 0 회). 같은 논문에서 음극 `R_LF` 가 50 사이클에
`[도표]` ≈157 배로 자라고 전체 저항의 ≈93 % 가 된다.
`[해석]` **기준극이 가장 크게 변하는 계면인데 기준 전위를 불변으로 놓는다.**

## 왜 중요한가 — 우리 문제에 걸리는 세 자리

### 1. ★★★★ 기준 이동은 완전지 곡선에서 `LAM_PE` 와 `LLI` 양쪽을 흉내 낸다

17호가 **한 셀 안에서** 그것을 보인다 (`[재현]`):

| 관측(2전극에서 보이는 것) | 실제(3전극이 말하는 것) |
|---|---|
| 0.1 C 방전 용량이 **6.6 % 작다** (198 → 185 mAh g⁻¹), 곡선 **끝이 잘렸다** | 양극 임피던스는 **동일**(≈31 ↔ ≈32.5 Ω, 5 % 차). `E_CE` 가 방전 끝에 0.62 → ≈1.0 V 로 올라 **양극이 3.0 V 대신 ≈3.4 V 에서 멈춘다** |
| 용량이 **≈50 mAh g⁻¹ 작다** (`[도표]` 그림 1a 방전 끝 ≈142 ↔ ≈190 · 50 at% foil — 이 행은 2전극 셀) | 과리튬화("likely")로 기준이 **−0.2 V** → **컷오프가 4.3 대신 4.1 V** — 3전극 없이 전압 곡선 모양으로 읽었다 |

⇒ **"끝이 잘린 곡선" 은 `LAM_PE` 의 서명이고 "통째로 밀린 곡선" 은 `LLI` 의 서명인데,
둘 다 상대극 하나로 만들어진다.** 그리고 **저율일수록 작아 보일 뿐 사라지지 않는다**
(0.1 C 6.6 % ↔ CA 35 %).

### 2. ★★★ 3항 분해에 항이 하나 더 필요하다

[[assb-apparent-capacity-decomposition]] 의 형태는
`Q_apparent = θ_AM · Q_material · η(i)` 였다. 기준 전위 이동은 **셋 중 어느 것도 아니다**:

```
Q_apparent = θ_AM · Q_material( E_cut^eff ) · η(i)
             where  E_cut^eff = E_cell,min + E_CE( i, x_Li, 제조법 )
```

★ **그래서 율 스윕 분리 시험이 이것을 지우지 못한다.** `i → 0` 으로 보내면 `η → 1` 이
되지만, 기준 전위 이동은 **`η` 가 아니라 축의 원점**이다. 17호에서 `i → 0` 극한
(CA 종료 기준)에서도 `ΔE_CE` 가 **+0.73 V** 로 남는다.

### 3. ★★ 쿨롱 효율을 `LLI` 대리로 쓰는 통로가 오염된다

`[해석]` ②(충전 중 −0.2 V)와 ③(방전 중 +0.4–0.7 V)은 **충전 용량과 방전 용량을 서로 다른
이유로** 줄인다 ⇒ **그 비(CE)는 두 이동의 차를 포함한다.**
[[anode-free-li-inventory-accounting]] 에서 6호(Lee 2020)의 "CE 로 `LLI` 를 센다" 가
**10 배 어긋났던** 자리에, ASSB Li-In 셀에서는 **기준 전위라는 오염원이 하나 더** 붙는다.

### ★★★ `assb` 18호 (Fukunishi et al. 2023) — **반대편 끝의 표본, 그리고 기준을 Li-In 에서 빼는 길**

`raw/papers/fukunishi2023_ncm523-three-electrode-impedance-degradation.md`
(*J. Power Sources* **564** (2023) 232864 — NCM523/Li-In 3전극, **기준극이 R-LTO**).

**① Li-In 이 "기준" 이 아니라 "피측정 전극" 이 된다(16 · 17호도).**
기준극은 **부분환원 Li₄Ti₅O₁₂(R-LTO) 메시**이고, `[인쇄]` 그 전위는
"**Assuming** that the potential of the R-LTO reference electrode is **1.55 V** vs. Li/Li⁺
[32,33]" 로 **가정**된다. 그 가정 위에서 `[인쇄]` "the plateau potentials of the NCM523 and
Li-In electrodes are **ca. 3.7 and 0.6 V** vs. Li/Li⁺".

**② `[도표]` Fig. 1(b)(d): 두 전해질계 모두 0.1 C 전 사이클(충·방전 4 곡선)에서 Li-In 이
완전히 평탄, ≈0.60 V vs Li/Li⁺.** 축 분해능상 우리가 읽을 수 있는 한계는 **≈±30 mV** —
**17호의 ±10 mV 보다 좁게는 못 잰다.**

**③ ★★ 평탄한 이유가 설계에서 계산된다** `[재현]` (지면에 없다):
- In 박 φ10 mm × 50 µm = **28.7 mg = 0.250 mmol**, Li 박 φ5 mm × 100 µm =
  **1.05 mg = 0.151 mmol** ⇒ **`x_Li` = 37.7 at%** — **2 상역 한복판**
- 이동 전하 **0.0159 mmol**(LPSI) ⇒ **`x_Li` 37.7 → 40.0 at%**, **Li 재고 / 이동 전하 = 9.5 배**
- 전류밀도 **0.054 mA cm⁻²**(0.1 C) = **17호 0.1 C 의 1/5**, **17호 CA 초기의 1/300**;
  최대(1.0 C)도 **0.54 mA cm⁻²** = 17호 1 C 의 1/5

⇒ ★★★ **17호와 모순이 아니다 — 같은 축의 반대편 끝이다.** 17호의 foil/CA 는
아래 목록의 (2)(3)을 깬 표본이고, **18호는 넷을 다 만족하는 표본**이다.

**④ ⚠ 가정은 사라지지 않고 옮겨갔다.**
- 계보: **4호(Shi)** In 오프셋 **0.6 V 고정 가정** → **16호** μ-RE 설치 + **안정성 미측정**
  → **17호** Li 금속 RE 로 `E_CE` **실측**(RE 자체는 미검증) → **18호** **제 3 물질 기준극 +
  그 전위의 문헌 가정**.
- ★ **덜 위험한 이유**: R-LTO 는 **Li₇Ti₅O₁₂/Li₄Ti₅O₁₂ 2상 평탄**이고 3전극 전위 측정이라
  **기준극에 전류가 흐르지 않는다** ⇒ **Li-In 기준극의 구조적 약점(상대극을 겸하며
  리튬화도가 변한다)이 제거된다.**
- ⚠ **여전히 위험한 이유**: 값 검증 0 · 16호가 인용한 Zhang 2025 의 LTO-RE 는
  `[인쇄]` **1.57 V**(여기는 1.55) · **"부분환원" 의 화학량론이 불명확** ·
  안정성 근거가 `[인쇄]` "The **Kramers-Kronig residuals within ±0.4** … **suggest the
  stability of the reference electrodes**" 라는 **범주 오류**(K–K 는 스펙트럼의 선형·인과·
  정상성을 보지 **기준극의 DC 전위를 보지 않는다**).
- ⚠ 그리고 **컷오프 환산(0.85–2.65 → 2.40–4.20 V)이 전부 이 1.55 V 위에 있다.**

**⑤ ★ 부수 확인**: 18호는 Li-In 전위의 근거로 **Santhosha 2019** 를 인용하며 서지가
**"2 (2019) 524–529"** 로 정상이다 ⇒ **17호의 `[인쇄]` "414, 359 (2019)" 가 오기임이
확인된다** (17호 digest 의 후속 후보 1 순위 서지가 정정된다).

### ★★★★ `assb` 19호 (Yoshida et al. 2024) — **네 번째 형태: 기준 전위를 *소거한다*, 그리고 그 대가**

`raw/papers/yoshida2024_four-electrode-assb-cell-li-transport.md`
(*Electrochim. Acta* **497** (2024) 144523, **CC BY**, Tokyo Tech).
★ **18호와 같은 연구실**(Ikezawa·Okajima·Arai 겹침, 감사문이 18호 제1저자 Fukunishi 에게
기술 자문을 사례). ⚠ **이 편에는 전극이 없다** — 잰 것은 SE\|SE 계면 하나다.

**① ★★★★ 4전극에서는 기준극의 절대 전위가 상쇄된다.**
측정·제어되는 것은 `[인쇄]` **RE₂(오른쪽) − RE₁(왼쪽)** 이고, 두 RE 는 **같은 재료
(R-LTO 메시)** 이며 **계면 양쪽 펠릿의 중앙면에 매립**된다.
`[인쇄]` Fig. S1 캡션이 세 배선을 나란히 놓는다:

| 배선 | 측정량에 들어오는 것 |
|---|---|
| **4전극** | **두 기준극 사이만**(계면 + 그 사이 벌크) — `[인쇄]` "**without the polarization of the two counter electrodes**" |
| **3전극** | 계면 + **작업전극 분극** |
| **2전극** | 계면 + **상대극 분극 + 작업전극 분극** |

⇒ **`assum*` 0 회, "1.55" 0 회.** 18호의 G4("Assuming that the potential of the R-LTO
reference electrode is 1.55 V")가 **여기서는 생기지 않는다.**
`[해석]` **계보의 다섯 번째 형태다**(이 절 제목의 '네 번째' 는 '안 쟀다' 를 빼고 센 번호): 안 쟀다(4호) → 설치하고 미검증(16호) → 실측(17호)
→ **가정을 제3물질로 옮김**(18호) → **차분으로 소거**(19호).

**② ★★★ 대가 — 새 바닥은 "기준극 쌍의 불일치" 이고 그 숫자가 처음 인쇄된다.**
`[인쇄]` 세 셀의 RE–RE 개방회로 전압 **−4 / −5 / +25 mV**, 그리고
> `[인쇄]` "These potentials are **within the reproducibility of the reference electrode
> potentials (ca. ±30 mV)**, indicating **no difference in the activity of Li-ion in these
> solid electrolytes that this measurement system can detect**."

⇒ 한 문장에 셋: **기준극 쌍 재현성 = ca. ±30 mV** · **그것이 검출 하한** ·
**황화물 3 종(LGPS·LPSI·LPSCl) 사이에 검출 가능한 Li⁺ 활동도 차가 없다.**
⚠ **±30 mV 의 근거가 지면에 없다** — 데이터도 인용도 없다. ref [18](Ikezawa 2020)에
있어야 한다(→ 처방 **P6**) — 40호로 열어 보니 거기에도 없다(아래 40호 절).
★ **비교**: 열역학 평탄 폭 ①의 상한이 17호에서 **±10 mV** 였는데, **19호의 기준극
재현성이 ±30 mV 라서 이 측정계로는 ① 을 볼 수 없다.**

**③ ★★ R-LTO 의 조성이 처음 인쇄된다**(읽은 순서 — 발표는 같은 2 : 1 을 적은 40호 2020 이 먼저): `[인쇄]` **Li₇Ti₅O₁₂ : Li₄Ti₅O₁₂ = 67 : 33 mol%**
(상용 Li₄Ti₅O₁₂ 를 리튬 나프탈레나이드/THF 로 화학 환원).
⇒ **2 상 혼합의 한복판** ⇒ **평탄 전위가 성립할 구조적 근거**가 생긴다.
**18호의 "부분환원(화학량론 불명)" 공백이 절반 메워진다.** ⚠ 절대값(1.55 V)의 근거는
여전히 없다 — 다만 **이 편은 그것을 필요로 하지 않는다.**

**④ ★★★★ 그런데 Li-In 상대극이 평탄하지 않은 모습으로 찍힌다.**
> `[인쇄]` "The potential change in the counter electrode is **not linear**, and the
> voltammogram of the counter electrode is **asymmetric**, especially in the case of the
> LGPS | LPSCl cell. This result shows that **the polarization of the counter electrode
> affects the voltammogram** … measured with the **two-electrode system**."

`[도표]` Fig. S4 (CV 1 사이클 = 200 s, ±50 mV @ 1.0 mV s⁻¹):

| 셀 | `E_CE` 진폭 | 전류 범위 | `[재현]` `ΔE/ΔI` | 같은 셀 `R₂`(계면) |
|---|---:|---:|---:|---:|
| LPSI \| LPSCl | **≈42 mV** | +0.49 … −0.46 mA | **≈44 Ω** | 21.5 Ω |
| LGPS \| LPSI | **≈126 mV** | +0.26 … −0.215 | **≈265 Ω** | 12 Ω |
| LGPS \| LPSCl | **≈75 mV** | +0.20 … −0.70 | **≈83 Ω** | 29.3 Ω |

★★★★ **상대극 가지가 관심 신호보다 2–22 배 크다.** (요약본의 221 Ω · 18 배는 나눗셈 실수 — 그림 S4 를 다시 봤다 · 2026-12-24) 이것이 **"4전극이 3전극보다 무엇을
더 재는가" 의 정량 답**이다.
★ **비선형의 실체**: `[도표]` LGPS\|LPSCl 에서 `E_CE` 의 극값이 **t ≈ 23 s · 124 s** 인데
CV 반전은 **50 s · 150 s** — **27 초 앞서고, 하강 구간이 상승 구간의 1/4** 이다.
★★ **그리고 이것은 고갈이 아니라 가역 분극이다**: `[재현]` CV 반주기 통과 전하가
Li 재고의 **0.39 %**, `E_CE` 가 200 s 뒤 출발값으로 복귀.
⚠ `[재현]` **(a)의 42 mV 는 CE–RE 옴 강하(≈`R₁`/2 ≈ 42 Ω)와 구별되지 않는다.**
(c)의 265 Ω 은 `R₁/2 ≈ 104 Ω` 의 2.5 배라 **6 할은 옴이 아니다.**

**⑤ ★★★★ 경계 조건에서 (ㄷ)만 깬 첫 표본.**
조성은 `[인쇄]` **Li : In = 25 : 75 at%** — 17호(40) · 18호(37.7→40.0)와 **다른 세 번째 값**.

| | 17호 (foil·CA) | 18호 | **19호** |
|---|---|---|---|
| (1) 2 상역 안 | 40 at% | 37.7 → 40.0 | **25 at%** ✅ |
| (5) 재고 / 이동 전하 | ≈5 배 ❌ | 9.5 배 ✅ | **≈260 배** ✅✅ |
| (6) 전류밀도 | ≈16 mA cm⁻² ❌ | 0.054 ✅ | **0.41 – 1.07** ❌ |
| **관측 `ΔE_CE`** | **+680 … +780 mV**(지속) | **≈0** | **42 – 126 mV**(가역) |

⇒ ★★★★ `[해석]` **재고 여유가 충분하면 전류밀도를 20 배 올려도 이동은 10⁻²–10⁻¹ V 대에
머문다. 17호의 0.7 V 는 전류밀도가 아니라 고갈(5)의 산물이다.**
⚠⚠ **세 편을 가로지르는 추론이고 통제 실험이 아니다** — SE·압력·조성·제조법이 전부
다르다. 그리고 **19호의 이동은 가역 분극, 17호의 것은 지속 이동이라 같은 양이 아니다.**
검증은 처방 **P7**.

**⑥ ★★ 절대값 교차 확인** (`[재현]`, **가정 위**): 18호의 1.55 V 를 빌리면
`E_CE` ≈ −0.95 V ⇒ **Li-In ≈ 0.60 V vs Li/Li⁺ @ 25 at%**.
17호(0.61 @ 40 at%) · 18호(≈0.60 @ 37.7–40 at%)와 **일치** ⇒ **2 상 평탄이 25–40 at%
전 구간에서 같은 값**이라는 교차 확인.
⚠⚠ **1.55 V 는 이 편에 없는 값이다. 이 줄은 인용 근거가 아니다.**

**⑦ ⚠⚠ 기준극 검증의 범주 오류가 두 번째로 반복된다.**
18호는 **K–K 잔차**로 기준극 안정성을 주장했다. 19호는
`[인쇄]` "These semicircles do **not show the AC amplitude dependence** (Fig. 3(a)),
suggesting that the semicircles are **not derived from artifacts related to the RE**"
라고 한다. ⇒ **진폭 비의존성은 선형성을 보지 기원을 보지 않는다** — 기하학적 수축이나
프로브 결합 같은 **선형 artifact 는 정의상 진폭 무관**이다.
⇒ `[해석]` **같은 그룹, 같은 구조의 추론이 두 번.** 올바른 검사는 **기준극의 위치·개수·
재료를 바꿔 스펙트럼 불변을 보는 것**이고, 두 편 다 하지 않는다 (→ 처방 **P8**).

**⑧ ★★★ 그리고 Li-In 의 산포가 임피던스 축에서 숫자가 된다.**
`[인쇄]` "**poor reproducibility of the InLi impedance**".
`[도표]` Fig. S5(3전극으로 Li-In 전극만 잰 것): **39 / 172 / 54 Ω — 4.4 배 (n = 3 · 셀마다 전해질 쌍이 다르다)**,
같은 공칭 조성(25 at%)의 같은 공정 박이다.
⇒ **17호가 `E_CE` 축에서 준 0.61 ↔ 1.35 V(제조법 차)의 임피던스 축 대응물.**
★★ 그리고 `[인쇄]` **그 반원이 P1(>1 kHz)과 P2(1 kHz–0.1 Hz) 둘 다와 겹쳐**
"**P1 and P2 are difficult to extract from the impedance measured with the two-electrode
system**" ⇒ [[drt-peak-count-nonidentifiability]] 계보의 다섯 번째 층.

### ★★★★ `assb` 20호 (Chang et al. 2020) — **다섯 번째 형태: 가정하되, 가정이 깨지는 모습을 남겼다** (그리고 흡수 당시 이 페이지에서 가장 이르다)

`raw/papers/chang2020_embedded-in-reference-electrode-assb-limiting-factors.md`.
**2019-08 접수 · 2019-12 게재** — 흡수 당시 이 페이지의 다섯 편 중 **가장 이르다.**
SE **중앙에 매립한 In 박**(0.13 × 1.33 cm², 두께 0.127 mm)을 **in situ 리튬화**해
기준극으로 쓴 TiS₂ | Li₂S–P₂S₅ | Li₄.₄Si 완전지다.

**① 0.62 V 의 출생지가 확정된다.** `[인쇄]` *"its potential is constant
(~ 0.62 V vs. Li/Li⁺) … via two-phase reaction: In + Li⁺ + e⁻ → LiIn … in the
wide composition range, 0 < x ≤ 1.0 in Li_xIn **[19, 20]**"* —
**ref [19] = Santhosha 2019 *Batteries & Supercaps* 2** (17호가 "0.62 V 가 태어난
자리" 로 지목한 바로 그 논문) · **ref [20] = Takada 1996**.

↳ **2026-11-17 (108호 — ref [20] 열람)**: Takada 1996 은 고체(Li₃PO₄–Li₂S–SiS₂ 유리) 셀 In 박 \| Li 박 개회로 적정을 **그림으로만** 남겼다 — 전위 숫자 · 반응식 · 'LiIn' · '2상' 인쇄 0 · 평탄 끝 x ≈0.88–0.90 · x 1.0 개회로 ≈0.356 V ⇒ '0 < x ≤ 1.0 [19, 20]' 의 상한은 [20] 에서 서지 않는다(값 ~0.62 는 그림 판독 0.616–0.626 V 와 맞다). 시점으로는 [20](1996)이 [19](2019)보다 23 년 앞선 측정이다.

**② ★★★ 가정이 낱말이 아니라 *축*으로 들어간다.** `assum*` **0회** · `0.62`
**2회** 인데, **Fig. 2a · 3b · 4b,c,e,f 의 오른쪽 축이 "Voltage (V vs. Li/Li⁺)"
이고 왼쪽 축 + 0.62 V 다.** ⇒ **낱말 지문으로는 절대 안 잡히는 가정**이고,
이 페이지가 `assum*` 계수를 쓸 때의 **알려진 맹점**이다.

**③ ★★★★ 그런데 이 편만 "가정이 깨지는 조건" 을 자기 그림에 남겼다.**
`[재현]`(Fig. 2a 600 dpi 픽셀 디지타이즈, 인쇄값 1.904 / −0.41 V 와 **2–5 mV**
일치로 보정 검증):

| 상태 | `V₂ − V₃` | `V₁`(인쇄) | 항등식 오차 |
|---|---:|---:|---:|
| **비리튬화 In** | 2.153 V | 2.312 V | **−159 mV** |
| 리튬화 중(20 µA) | 2.21 – 2.25 V | 2.312 V | −60 … −100 mV |
| **리튬화 후** | 2.307 V | 2.312 V | **−5 mV** |

⇒ `[재현]` **신품(비리튬화) In 의 부유 전위 = 1.77 – 1.93 V vs Li/Li⁺**, 즉
**In/LiIn 짝(0.62 V)보다 1.15 – 1.31 V 높다.**
★ **16호("기준극을 설치했으나 전위를 검증 안 했다")가 무엇을 위험에 두었는지의
크기**이고, 이 축에서 처음 나온 숫자다.

**④ ⚠ 기준극 "검증" 의 범주 오류 — 세 번째, 단 유일하게 판별력이 0 은 아니다.**
`[인쇄]` *"V₁ was about the same as (V₂–V₃), **indicating that Li-In alloy may
have been stably working as an embedded RE**"*.
`V₂ − V₃ = (E_cat − E_RE) − (E_an − E_RE) = E_cat − E_an` 이므로 **`E_RE(t)` 가
어떻게 표류해도 항등식은 성립한다** — **표류를 원리적으로 볼 수 없다.**
그러나 ③이 보이듯 **갈바닉 접촉이 나쁘면(차단성 계면 + 유한 입력임피던스) 깨진다.**
⇒ **정정된 명제: 이 검사는 기준극의 *접촉*을 보지 *전위*를 보지 않는다.**
계보: 18호 **K–K 잔차**(선형성) → 19호 **진폭 비의존성**(선형성) → 20호
**키르히호프 항등식**(닫힘). **P8 은 20호 흡수 때까지 아무도 안 했다**(재료 축은 뒤에 읽은 41호 SI Fig. S2 가 이미 했다 — 아래 처방 P8).
⚠ 같은 논문 안에서 **두 번** 쓰인다 — Table 1 의 `[인쇄]` *"the sum of 'Cathode
R' and 'Anode R' was about the same as 'Cell R'"* 도 같은 항등식의 시간 미분이다.

**⑤ ★★★★ 새 축 — 기준극의 *재고 예산*, 그리고 3전극의 원리적 사각.**
`[재현]` 리튬화 **20 µA × 1 h = 0.020 mAh**, In 박 16.05 mg ⇒ **x̄ = 0.0053**;
셀 용량 13.5 mAh 대비 **1/675 (0.15 %)**. 실험은 **190 h** 지속된다 ⇒
**재고의 90 % 를 지키려면 누설 < 10 nA.**
그리고 **기준극 표류는 `V₂`·`V₃` 에 공통 모드로 들어가 `V₁` 에서 상쇄되므로
3전극 구성은 자기 기준극의 표류를 볼 수 없다.**
⇒ **19호의 차분 설계(RE₂ − RE₁)가 왜 필요한지의 물리적 근거가 20호 데이터
안에 있다.** 계보 **20/20 편 중 누설을 잰 편은 0 이다.**

**⑥ ⚠ 조건 (1)(2상역)의 판정이 애매하다.** `[인쇄]` 본문은 *"Only the main peaks
corresponding to **Li-In**"* 이라 적지만 `[도표]` **Fig. 2b 의 범례는
`✱ In₁.₇Li₀.₃` = Li₀.₁₈In** — **고용체 쪽 조성이지 LiIn 이 아니다.**
`[재현]` 전하 수지(x̄ = 0.0053)와 맞추면 리튬화가 **≈3.3 µm 표면층**에 갇혀야
하고(Cu Kα 침투 깊이와 같은 자릿수) ⇒ **기준극이 균질 2상 전극이 아니라 구배
전극이다.** In 이 대량 남는다는 점은 2상 공존에 유리하나, **동정된 상이 0.62 V
의 근거인 In/LiIn 2상과 같지 않다**는 사실은 남는다.

**⑦ 간접 확인은 제3물질을 *둘* 쓴다.** `[인쇄]` `V₂` = 1.904 V ↔ 문헌
(TiS₂ 2.5 V − In 0.62 V) = 1.88 V ⇒ `[재현]` **24 mV 일치**.
★ **18호("가정을 제3물질로", R-LTO 1.55 V)의 구조가 여기서 이미, 두 겹으로
나타난다** — 두 문헌 전위가 같은 방향으로 틀리면 이 검사는 통과한다.

**⑧ ★★ 배치가 관측 창을 정한다 — 계보 최초의 인쇄된 진술.**
`[인쇄]` 배면형 RE(ref [10] **Nam 2018 *JMCA***)에 대해 *"the contact resistance
between layers (SE and electrode) and the SE resistance itself (ohmic
resistances) **were not incorporated into the voltage measurements** … so their
changes **could not be monitored** during cycles"* ⇒ **중앙 매립형은 옴 성분을
측정 창 *안에* 넣는다.** 대가: `[인쇄]` SE 가 두꺼워야 하고(1240 µm, 자기 선행
셀의 3배), `[재현]` **RE 가 단면의 11.2 % 를 막으며**, `V₂`·`V₃` 는 **전극 전위가
아니라 "전극 + 절반 SE" 의 전위**다.

### ★★★★ `assb` 21호 (Sedlmeier et al. 2023) — **여섯 번째 형태: 교정 이식, 그리고 "기준 ✓ ≠ 원천 ✓"**

`raw/papers/sedlmeier2023_micro-reference-electrode-assb-pouch-inli-anode.md`
(*J. Electrochem. Soc.* **170**, 030536, **CC BY**, TUM Gasteiger). ASSB **파우치**에 **리튬화 금선 미세 기준극
(GWRE, ∅50 µm, 노출 0.5 mm, 재고 3 µAh)** 을 넣고, 같은 InLi 박(≈24 at%)을 **어느 면을 분리막에 대느냐만**
바꿔 **InLi-(In)**(Li 박 뒷면 = 17호 foil 조립) ↔ **InLi-(Li)**(Li 박 면이 분리막 쪽) ↔ **순수 In**(= 16호 조립)을
3셀씩 본다. ★ **17호가 이 편을 ref 21 로 지목했다**(처방 P4). 그리고 **두 가지의 뿌리 — Ikezawa 2020(ref 18) ·
Nam 2018(ref 13) · Santhosha 2019(ref 28) — 를 다 인용하는 편**이다(17호도 그렇다 · 20호 Chang 2020 도 ref 12).

**① ★★★★ 기준 역할과 원천 역할이 한 전극 안에서 갈린다.**

| | InLi-(In) | InLi-(Li) | 순수 In |
|---|---|---|---|
| 개방회로 (`[인쇄]`, GWRE 0.31 V 환산) | **0.62 V**, 28 일 < 3 mV | **0.62 V** | ≈2.1 V |
| 0.2 mA cm⁻² 탈리튬 (`[인쇄]` n = 3) | **9 초 → 2.0 V, 0.39 ± 0.21 µAh cm⁻²** | **15 h, 3.0 mAh cm⁻², 평탄**(`[도표]` +0.14–0.16 V) | 3 초 → 2.2 V |
| 전기화학으로 넣은 50 µAh cm⁻² 되돌리기 | **98 ± 1.6 %** | — | 76 ± 20 % |
| 탈리튬 후 개방회로 (`[도표]`) | **≈0.1 h 안에 0.62 V** | — | **≈0.96 V 에 머문다** |

⇒ **개방회로 0.62 V 는 조건 (2)(분리막 면에 LiIn 이 있다)의 검사가 아니다.** 공칭 재고 ≈14 mAh cm⁻² 가 있어도
분리막 면에서 꺼낼 수 있는 것은 그 **3×10⁻⁵** 다. `[인쇄]` Fig. 9: *"✓ Potential ✗ Accessible Li reservoir"*.

**② ★★★★ 0.62 V 가정의 부정이 문장으로 인쇄된다.** `[인쇄]` *"in an NCM|In cell, the potential of the indium CE
**cannot be assumed to stay invariant at 0.62 V** vs Li⁺/Li towards the end of discharge … as this would depend on
the **overall loss of cyclable lithium**"* ⇒ **이 페이지 "왜 중요한가 1" 의 원인 쪽**: `LLI` 가 상대극 전위를 통해
끝을 자른다(`LAM_PE` 서명). 17호(2024)보다 앞선다.

**③ ★★★ 기준 전위는 "한 번 재고, 옮겨 심는다" — 여섯 번째 형태 (교정 이식).**
GWRE 0.31 V 는 **Li|Li 교정 셀(3 MPa, 분리막 2배, 리튬화 후 2 h)** 에서 Li 금속 대비로 `[인쇄]` *"displayed as
measured"* 로 잰 값이고, InLi 셀(20 MPa)에는 `[인쇄]` *"calculated based on a GWRE potential of +0.31 V"* 로
옮겨진다. `assum*` **4** 회(기준 전위엔 **0**) · `0.62` **18** · `0.31` **7**.
★ **20호 맹점이 세 겹으로**: 가정이 **"calculated/converted based on"** 이라는 낱말로 · Fig. 4 **두 번째 축**으로 ·
Fig. 6·8 은 **측정 축(vs GWRE) 없이 환산 축만**으로.
★★ 그리고 `[도표]` **부록 Fig. A·1**(크로퍼가 놓친 그림)의 축 이름은 **"E_GWRE vs. InLi-(Li) CE"** 인데 이완값이
**+0.31 V** — Fig. 4 와 맞으려면 **−0.31 V** 여야 한다. **차이 = 정확히 0.62 V.** `[추론]` 숫자가 이미 +0.62 V
환산된 것이라면(유력) **A·1 은 InLi = 0.62 를 가정해 GWRE = 0.31 을, Fig. 4 는 GWRE = 0.31 을 가정해
InLi = 0.62 를 보인다 — 측정된 것은 둘의 차 0.31 V 하나다**(P6 의 순환 논증, 한 논문 안에서).

**④ ★★★ 기준극 표류의 첫 상한 — 그리고 20호 명제의 정련.** `[인쇄]` *"Over the course of 28 days, all potentials
shift less than 3 mV"*. `[추론]` WE·CE 가 **둘 다 2상 평탄에 고정**돼 있어 기준극 표류가 **공통 모드로 보인다** ⇒
**"3전극은 자기 표류를 못 본다"(20호) → "고정 전극이 하나도 없으면 못 본다".** P10 의 "알려진 2상 평탄에 대한
개방회로 대조" 를 **연속 28 일** 한 셈이다. `[재현]` 재고 3 µAh(셀의 **1/4,000–1/21,000**, 20호 매립 In 의 1/6.7)가
≈703 h 동안 0.31 V 창을 안 벗어남 ⇒ **평균 누설 < ≈4.3 nA**(간접 상한). **직접 측정은 21/21 편 0.**
⚠ (5′) ≥ 10 을 보증하려면 **< 0.43 nA** 를 보여야 한다 — 지면에 없다.

**⑤ ★★ 16호와의 대질 — 같은 "리튬화 금선" 의 두 관례.** 16호의 Au/W μ-RE 는 **0 V vs Li**(Hertle 2023),
21호의 GWRE 는 **0.31 V**. 21호 Fig. 2a 의 리튬화 금 전위 경로 **≈0 V(리튬화 중) → ≈0.25 V(30 분) → 0.31 V
(수 시간)**. `[추론]` 16호의 In-Li 평탄 **0.58 / 0.47 V** 를 0.62 V 에 맞추려면 μ-RE 가 **0.04 / 0.15 V** 에
있었어야 하고 **둘 다 그 경로 안이다** ⇒ **16호 셀 간 0.11 V 어긋남의 후보 설명 = 리튬화 후 경과 시간·x 차.**
⚠ 16호의 측정 시점을 확인해야 한다.

**⑥ 조건 (6) 의 눈금**: `[인쇄]` InLi-(Li) 는 **0.2 mA cm⁻²** 에서 탈리튬 **≈0.16 V**, 리튬화 **≈0.1 V** —
`[재현]` 그중 **≈49 mV 는 CE–RE 분리막 절반의 IR**(P3). 전극만은 **≈50–110 mV**.

### ★★★ `assb` 23호 (Koerver et al. 2017) — **여덟 번째 형태: 가정을 명시하고, 깨지는 곳을 이름표로 덮었다** (그리고 1.55 V 가정의 이른 뿌리)

`raw/papers/koerver2017_capacity-fade-interphase-chemomechanical-ncm811-lps.md`. NCM811 | β-Li₃PS₄ | **순수 In 박 ∅6 mm(양극의 0.36 배, 무 Li)**, 대조 LTO 복합체(무 Li, 여유 5 %).
기준극 없음.

- **낱말**: `[인쇄]` "The potential of the negative anode was **assumed** to be **0.6 V** vs Li/Li⁺ … for indium foil and **1.55 V** … for lithium titanate" (refs 16 · 44).
  ★ **R-LTO 의 1.55 V 가정은 18호(2023)보다 6 년 이르게, 액체셀 LTO 논문(Zaghib 1999)을 근거로 황화물 ASSB 에 들어와 있었다.**
  ↳ **2026-09-28 (70호 — 원전 열람)**: Zaghib 1999 는 `1.55` 를 인쇄하지 않는다 — "approximately/about **1.5 V**"(부하 · **무용매 SPE 폴리머 셀**(액체 아님 — 액체는 확산계수 3전극에만) · Li 금속 2전극 · 60/80 °C) 뿐. `[도표]` Fig. 4 방전 1.54 → 1.50 · 충전 1.67 → 1.59 V. ⇒ 이 줄의 "액체셀 LTO 논문을 근거로" 는 "SPE 셀 LTO 논문을 근거로, 원전에는 1.5 로" 로 읽는다(70호 절).
  ↳ **2026-09-28 (71호 — ref 16 열람)**: 23호 In 0.6 V 의 ref 16(Jung · Oh · Nam · Park 2015 종설)은 **0.62 V 를 재인용**한다(`[인쇄]` "a flat voltage plateau at 0.62 V (vs. Li/Li+) for the range of 0<x<1 in LixIn … [42b,62]" — Takada 1996 + Jung 2008). 같은 지면이 옮겨 실은 이중 축 그림 두 장은 **0.600 V** 관례다(`[재현]`). 무 Li 순수 In 박(x = 0 출발)은 그 창 문장 밖 — 아래 "깨지는 곳 1" 이 그 자리다(71호 절).
- **축**: Fig. 1 · S1 "V vs Li/Li⁺"(환산) ↔ Fig. 2 · 4 · S2 "OCV vs Li⁺/**InLi**"(원) — 조립 직후의 순수 In 에도 "InLi" 이름.
- ★★★ **깨지는 곳 셋, 셋 다 데이터에 남았다.**
  1. `[도표]` 첫 충전 0 · 1 · 2 h 휴지에서 셀 OCV **≈0.9 → ≈1.35 → ≈2.1 V**(LTO ≈0.4 → 0.75 → 1.4 V). `[인쇄]` "initial OCV ≈0.6 V" 가 In = 0.6 V 와 양립하려면
     양극이 ≈1.2 V vs Li 여야 한다(`[추론]` 불가) ⇒ **조립 직후 상대극은 짝이 없다**(20호 ③ 과 같은 현상). 저자는 `[인쇄]` "activation" 으로 부르고 이 구간 EIS 를 **잘라 냈다**.
  2. `[도표]` 환산 축의 SSB 첫 충전이 Q ≈10 mAh g⁻¹ 에서 **LIB 보다 ≈60 mV 낮다**. `[재현]` 분리막 옴만 463 Ω × 0.168 mA = 78 mV 이므로 SSB 가 ≥78 mV 위여야 한다
     ⇒ 그 구간 **E_In ≥ ≈0.71 V**(LIB 분극 ≤30 mV 가정의 하한). Q ≈150 에서는 SSB 가 ≈+100 mV 위 — 평탄에 들어간 뒤에만 가정이 맞는다.
  3. `[도표]` 방전 끝 `C_SE/Anode` **≈1.8 mF → ≈20 µF(≈90 배)** · LTO **≈10 → ≈0.1 mF**. `[인쇄]` "In is fully delithiated" · `R_SE/Anode` "up to 2000%" — 저자는 "kinetic
     hindrance" 로 **음극 저항에 배정**한다.
- ★★★ **새 진단 — 2전극에서 평탄 이탈을 보는 법**: 2상 평탄 전극의 저주파 **화학 용량은 크고, 단상역으로 나가면 두 자릿수 떨어진다**(`[추론]`). 23호에서
  **두 상대극 모두** 방전 끝에 이 붕괴를 보인다 ⇒ **기준극 없이 RPT EIS 로 상대극이 평탄을 떠났는지 표시할 수 있다**(P13).
- ★★ **조건 (5)·(6) 을 설계에서 깬다**: 무 Li 조립이라 방전 끝 재고비 `[재현]` ≈Q_ch/Q_dis ≈1.4(≥10 요구의 1/7), 음극 면 전류밀도 **0.59 mA cm⁻²**(∅6 mm, (6) 의 ≈6 배).
- ⇒ 계보: 안 쟀다(4호) → 설치·미검증(16호) → 실측(17호) → 제3물질로 가정(18호) → 차분으로 소거(19호) → 깨지는 모습을 남김(20호) → 교정 이식(21호) →
  대조군 전압창을 정함(22호) → **명시하고 깨지는 곳을 "활성화"·"음극 동역학" 으로 덮음(23호)**.

### ★★★ `assb` 38호 (Conforto et al. 2021) — **열네 번째 형태: 고정 전위가 게이지의 영점이다**

`raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd.md`. NCM811 | Li₆PS₅Cl | In/InLi, ≈70 MPa, 40 사이클.

- `[인쇄]` "the equilibrium OCP of a cell with an NCM cathode (**and an In/InLi anode with fixed potential**) follows a well determined OCP function vs x" — 기준 전위 상수(−0.62 V vs In/InLi, ref 42)가 **활성 질량 측정 원리의 전제**로 인쇄된다. 지금까지의 형태(환산 상수 · 차감 · 무시 · 소거)와 달리 **측정값 자체의 영점**이다.
- 조건 (1) 2상역: `[재현]` Li 1.335 mg(0.192 mmol) + In 46.8 mg(0.407 mmol) → **32.1 at%**(인쇄 ≈33 ✓), 첫 충전 뒤 **≈39.1 at%** — 17호(40) · 18호(37.7–40) 와 같은 대역, 2상역 안 ✓.
- 조건 (2) 분리막 쪽 LiIn 국소 고갈: 판정 불가 — **Li 박 12.5 mm² 가 In 박 64 mm² 의 1/5 면적**이고 합금 균질화 확인 0.
- ★ **이 형태의 비용을 수로**: `[재현]` 3.77 V 기울기(`∂E/∂x` 0.38 V, 인쇄)로 환산하면 **기준 ±10 mV(① 평탄 폭 상한) ≈ 활성 질량 ±3.8–4.4 %** — 38호 SC 의 40 사이클 신호(≈9–10 %)의 절반 크기, PC(≈37 %)에는 작다. 끝점 기울기가 달라 자릿수만.
  ↳ **2026-09-28 38호 SI 보강**(`raw/papers/conforto2021_chemo-mechanical-ncm-active-mass-eis-psd-si.md` S3(b) 기준 곡선): 끝점 기울기를 실제로 넣으면 — 충전 끝(x ≈0.34–0.38) ≈1.2–1.3 V · 방전 끝(x ≈0.82–0.83) ≈0.7 V(`[재현]` 추적 곡선 미분, PC high-V N ≥ 20). 기준 전위 표류는 **한 사이클의 두 이완 전위를 같이** 옮기므로(공통 모드) Δx 에서 대부분 상쇄된다 — **10 mV ≈ 활성 질량 1–1.6 %**(위 ±3.8–4.4 % 의 ≈1/3). 두 끝의 **독립** 10 mV 오차면 ≈3.3–3.9 %. ⇒ 이 형태의 비용은 영점 표류보다 **이완 · 끝점 판독** 쪽이 크다. 그리고 게이지 축이 원래 "vs. Li⁺/Li" 환산 축이다(S3 세로축 — 상수 −0.62 V 가 눈금에 들어 있다). 3.77 V 기울기 자체도 SI 곡선에서는 ≈0.53 V(x ≈0.72)라 본문 인용 0.38 V · x 0.66 과 다르다.
- 부수: Li 재고 / 이동 전하 **×2.75** — 이 설계에서 `LLI` 는 용량에 안 보인다(기준 과잉 = 재고 과잉).

### ★★★★ `assb` 40호 (Ikezawa et al. 2020) — **열여섯 번째 형태: 상호 증언** (R-LTO 가지의 원전, 시점으로는 18호 앞)

`raw/papers/ikezawa2020_lto-reference-electrode-assb-three-electrode-eis.md`
(*Electrochem. Commun.* **116** (2020) 106743, CC BY, Tokyo Tech). LiNbO₃-LCO | LGPS | **R-LTO 메시**(화학 환원, Li₇ : Li₄ = 2 : 1 mol, SE · 도전재 없음) | LGPS | Li-In, 210 MPa, 신품. 16 · 17 · 18 · 19 · 21호가 지목한 원전.

- **① 1.55 V 는 측정이 아니라 수입이다.** `[인쇄]` "With reported redox potential of Li₇Ti₅O₁₂|Li₄Ti₅O₁₂ (1.55 V vs. Li|Li⁺) [11], these potentials can be calculated to be 3.90 and −0.60 V vs. Li|Li⁺, which are coincident with reported values [5,17]." — [11] = Costard 2017 *JES*(액체셀 3전극, 미열람). Li 금속은 LGPS 에 불안정하다고 서론이 적어 **셀 안 Li 대비 교정이 설계상 막혀 있다.** ⇒ **처방 P6 가 18호에서 추정한 "인용 + 순환 논증" 이 원전에서 그대로다.**
  ★ 1.55 V 의 수입 경로가 읽은 범위에서 **셋**이다: 23호 → Zaghib 1999 · **40호 → Costard 2017** · 18호 → Colbow 1989 + Ohzuku 1995. 같은 연구실의 원전과 후속이 다른 문헌을 단다.
  ↳ **2026-09-28 (70호)**: 셋 중 **Zaghib 1999 를 열었다 — 숫자 없음**("≈1.5 V" 부하 평탄 · SPE · 2전극 · 60/80 °C). Costard 2017 · Colbow 1989 · Ohzuku 1995 는 그대로 미열람 — **읽은 범위에서 1.55 를 인쇄한 원전은 아직 0 편**.
- **② 누설 0 · 드리프트 0.** `leak` · `drift` · `assum*` **0 회**, `stab*` 3 회는 기대 서술("can contribute to good stability and reproducibility") 또는 타 재료. **19호의 "ca. ±30 mV" 근거도 없다**(`30 mV` 0 회) — 19호 절 ②의 사슬이 원전에서 비어 끝난다. **누설 직접 측정 0/40.**
  `[재현]` 암묵적 상한: Fig. 1d 충·방전 평탄 중점(화소 판독) **−0.9545 / −0.9524 / −0.9530 / −0.9515 V**(0.1 / 0.2 / 0.5 / 1 C, ≈3 mV 안) · 2 C −0.9452. ⚠ **(R-LTO − Li-In) 차**라 공통 모드 — 20호 ⑤ 사각 그대로, 순서 · 시간 미인쇄.
- **③ ★★★★ 두 가지가 만나는 방식 — 상호 증언.** (i) **인용**: "few examples … [5,6]" — [5] Nam 2018 · [6] = **20호 Chang**(In 가지의 두 뿌리). 20호 절의 "뿌리가 둘" 은 **R-LTO 원전이 In 가지를 인용한다**로 고쳐 읽는다. (ii) **기각**: `[인쇄]` "lithium metal and Li-In alloy seem not suitable"(기계 강도 서술뿐). (iii) **한 셀**: 상대극 Li-In 의 문헌값(≈0.6 V, [5])이 R-LTO 1.55 V 의 **증인**이고, 그렇게 선 기준이 18호에서 다시 Li-In ≈0.6 V 를 보고한다.
  측정된 것은 `E_LCO − E_RLTO` · `E_LiIn − E_RLTO` 두 차이고, 오프셋 하나를 증인 둘에 맞췄다 — 과잉결정이라 원리상 검사는 되지만 **분해능이 문제**다:
  `[재현]` 증인을 **0.62 V**(Santhosha, 21호 `[인쇄]`)로 두면 R-LTO = **1.5745 V**(16호의 Zhang 1.57 V) — 인쇄 "around 2.35 / −0.95" 로는 **1.55 ↔ 1.575 를 못 가른다**(평탄 폭 ① ±10 mV 의 2.5 배).
- **④ 부호 오기**: 본문 "**−0.60** V vs. Li|Li⁺" ↔ `[도표]` Fig. 1d 오른쪽 축은 **+0.60**. 두 축(vs R-LTO / vs Li)이 **같이 인쇄**돼 오기를 그림에서 바로 잡을 수 있다 — P11 "측정 축 병기" 의 계보 첫 표본(21호보다 이르다).
- **⑤ 평탄 조건 대조**: (1) Li · In 박 두께만 인쇄(0.1 mm 씩) — `[재현]` 지름이 같으면 **≈55 at%**(2상역 밖), 관측 평탄의 0.62 V 대비 −25 mV 는 **조성 이탈 ②와 R-LTO 오프셋이 같은 방향 · 같은 크기**라 안 갈린다 · (2) `[도표]` Fig. 1a 는 **In 박이 분리막 쪽**(21호 InLi-(In) — 9 초에 끊긴 조립)인데 이 편은 **먼저 충전**해 분리막 면에 전기화학 LiIn 을 만든다(③-a 경로) — 1 · 2 C 방전 끝 +10–15 mV 꺾임이 양립 · (4) Li-In 쪽 분리막 옴 `[재현]` ≈33–35 Ω(고주파 끝, LGPS 질량 160/210 쪽) — 0.5 C 에서 ≈10 mV, 보상 0 · (5′) `[재현]` R-LTO 재고는 메시 1 mm² 당 **17–34 µAh**(21호 GWRE 3 µAh 의 5–10 배 이상) — **누설 예산이 설계상 크다**, 단 셀 안 면적 미인쇄.
- **⑥ 21호의 인용 교정**: 21호 `[인쇄]` "Ikezawa … report a delithiation overpotential … ∼40 mV … ∼110 Ω cm²" — 원전에 그 수는 없고 `[도표]` C/2 **충–방 폭 42.8 mV** 가 40 mV 다. 탈리튬만 21–23 mV ⇒ `[재현]` **≈58–63 Ω cm²**(그중 분리막 ≈26–27) — `[재현]` EIS Li-In `Z′(1 Hz)` ≈82.6 Ω × 0.288 mA = 24 mV 와 맞는다. 21호의 비교 방향은 더 강해진다.
- ⇒ 계보: … → 교정 이식(21호) → … → 영점(38호) → 흡수(39호) → **상호 증언(40호 — 원전)**. `[해석]` 18호 "제3물질로 가정" 은 **원전에서 이미 "제3물질을 제1물질(In 가지)의 문헌값으로 검증"** 이었다.

### ★★★★ `assb` 41호 (Nam et al. 2018) — **열일곱 번째 형태: 기준극 교체 대조** (In 가지의 원전, 흡수 당시 In 가지에서 가장 이르다 — 2018-07)

`raw/papers/nam2018_three-electrode-assb-failure-modes-li-in-depletion.md`
(*J. Mater. Chem. A* **6** (2018) 14867, Hanyang + UNIST). Sn(SE 30 wt%) | Li₆PS₅Cl | **Li₀.₅In 분말 CE**(± SE 10 · 20 wt%), **RE 는 WE 뒷면에 추가 SE 층으로**(cell-2), 조립 370 · 운전 74 MPa, 30 °C. 17 · 20 · 21 · 40호가 인용한 원전.

- **① 본문 0.62 V 는 수입이다 — 경로가 하나 더 있다.** `[인쇄]` "a flat voltage plateau at 0.62 V (vs. Li/Li⁺),³³" — ref 33 = **Jung · Lee · Kim · Kwon · Oh 2008 *Adv. Funct. Mater.* 18, 3010**(미열람). 20호 절 ① 의 "0.62 V 의 출생지가 확정된다(Santhosha 2019)" 는 **"Santhosha 경로의 출생지"** 로 좁혀 읽는다 — 이 편이 1 년 앞서 다른 근거로 같은 값을 쓴다. 23호 "0.6 V" 의 ref 16(Jung · Oh · Nam · Park 2015 *Isr. J. Chem.*)도 같은 연구실 ⇒ `[해석]` **In 가지의 0.6/0.62 V 는 두 경로로 Jung 연구실에 닿는다.**
  ↳ **2026-09-28 (71호 — 23호 ref 16 열람)**: Jung 2015 종설의 0.62 V 는 **[62] = Jung 2008 *AFM*(이 편 ref 33)** 과 [42b] Takada 1996 을 단다 ⇒ "두 경로" 는 **Jung 2008 한 뿌리**로 합쳐진다(이 편 ref 9 = 그 종설 — ref 9 가 붙은 이 편 문장은 digest 에 전사 0).
- **② ★★★★ 그러나 Li 금속 대비로 쟀다 — 수는 인쇄하지 않았다.** `[인쇄]` "calibration of voltages for the WE and CE in the scale of vs. Li/Li⁺ by adding 0.62 V shows a marginal difference, compared with the case when using the Li metal RE (Fig. S2)". 같은 설계의 셀을 **기준극 재료만 바꿔**(Li₀.₅In 분말 ↔ Li 박) 겹쳤다.
  `[도표]` Fig. S2 CE/RE 인셋, 원본 래스터 화소 판독(1 화소 ≈1.0 mV): **Li 금속 기준극 셀의 CE Li₀.₅In = 방전(CE 탈리튬) 0.6267 · 충전(CE 리튬화) 0.6144 V** ⇒ `[재현]` **중점 ≈0.621 V · 반폭 ≈6 mV**(CE 분극 + CE–RE 옴 — 이 배치에서는 분리막 전부). Li₀.₅In 기준극 셀(+0.62 환산) 방전 0.6246 V — **두 셀 차 ≈2 mV**.
  ⇒ **처방 P8(기준극 재료를 바꿔 불변을 본다)의 재료 축 · 전위 판을 이 원전이 이미 했다.** 그리고 ① 평탄 폭의 상한이 **±6 mV** 로 한 번 더 선다(17호 ±10 mV 와 같은 층, 전류 중).
  ⚠ 셀 간(한 셀 안 교체 아님) · 전류밀도 · 적재 미인쇄 · n = 1 · 시간 축 0 · 기준극 누설 0(**누설 직접 측정 0/41**) · Li 금속 기준극의 Li₆PS₅Cl 계면 안정 검사 0.
- **③ ★★★ 40호 "상호 증언" 의 In 쪽 끝이 이 편이다 — 순환 밖 고리가 SI 에 하나 있다.** 40호는 [5](= 이 편)의 "reported value" 를 증인으로 썼지만 가져간 것은 **인용값 0.62(그것도 "−0.60" 으로)** 이고 S2 의 대조는 아니다. `[재현]` 판독 중점 0.621 V 를 40호 Fig. 1d 중점(−0.9545 V vs R-LTO)에 넣으면 R-LTO ≈**1.575 V** — 40호 절의 0.62 V 계산과 같은 결론(⚠ SE · Li-In 조성 · 압력이 다른 두 셀의 산술, 판정 아님).
  `[해석]` **계보의 역설**: 흡수 당시 가장 이르고 분해능이 가장 높은(≈2 mV) Li 대비 대조가 **수를 싣지 않아 인용 사슬에 안 들어갔다** — P11("측정 축을 같이 인쇄")의 원전 표본.
- **④ 가정이 컷오프를 정한다(일곱 번째 형태의 재등장) — 그리고 "CE 종단 전위" 는 항등식이다.** `[인쇄]` "the discharge cut-off voltage … set to be 0 V vs. Li/Li⁺ (or 0.62 V for the WE with respect to the CE)"(그림은 −0.62 V — 부호 오기). 컷오프가 WE/CE 에 걸리므로 `[재현]` 종단 순간 **E_CE = E_WE + 0.62 V**(0.36 + 0.62 = 0.98 · 0.43 + 0.62 = 1.05 — Fig. 2d 와 맞음). ⇒ Fig. 3c "CE terminal voltage"(`[도표]` SE 0 % ≈1.07–1.185 · 20 % ≈0.71–0.86 V, 0.11–2.3 mA cm⁻²)는 **어느 전극이 끝을 냈는가**의 표시이지 CE 과전압 곡선이 아니다. 40호의 "1C 이상 Li-In 과전압 … in agreement with a previous report [5]" 가 가리키는 그림이 이것이다 — **방향만 선다.**
- **⑤ ★★★ ③(국소 고갈)을 단면으로 본 첫 편 — 정성.** `[인쇄]` TOF-SIMS Li⁺ 지도, "The thickness of the Li-depleted layer is estimated to be 50 µm" · 결론 "Li-depleted **insulating** In layers". `[도표]` Fig. 4a 행 평균: 외표면에서 ≈33 µm 거의 0 · **반값 깊이 ≈49 µm** · 벌크 도달 ≈69 µm. **방전 전 대조군 0 · Li 정량 0 · In 지도 0 · 시편 1 개 · 분석 셀 조건 미인쇄 · 전도도 측정 0** · `In-rich` 낱말 **0 회**(17호의 낱말). `[재현]` 전하 수지 완전 고갈 등가 ≈25–34 µm — 지도와 자릿수 일치(가정 넷).
  크기: CE 가 끝에서 `[도표]` **+0.33 … +0.57 V**(0.95–1.185 V) 튄다 — ③ 의 **+0.4 … +0.78** 과 같은 대역, 단 **컷오프가 자른 값**(더 오를 수 있었다)이고 전류 중이다.
- **⑥ 평탄 조건 대조**: (1) Li₀.₅In(33 at%) ✓, SE 무첨가 CE 종료 시 평균 `[재현]` ≈Li₀.₄₂In(재고 ≈16 % 사용) · (2) **방전이 깬다**(⑤) · (5) `[재현]` 재고비 ≈6.2(SE 0 %) · ≈2.8(SE 20 %) — **재고가 더 남은 쪽이 먼저 끊겼다** ⇒ 21호의 "17호를 깬 것은 (5) 가 아니라 (2)" 와 **같은 방향의 이른 표본**(`[추론]`, CE 양 규칙이 두 가지로 읽혀 "2 배" 해석 위) · (6) 0.045 mA cm⁻² 에서도 SE 무첨가 CE 가 끊긴다(Fig. 2d) ⇒ **(6) 을 지켜도 (2) 가 깨지면 끊긴다** · (4) 옴 보상 0 — 배면형 RE 라 분리막 옴 전부가 CE 채널로.
  ⚠ **조립 방향(P4)** 은 이 편이 시험하지 않았다 — CE 가 **Li 금속 + In 분말 혼합(Thinky 믹서)** 이지 박이 아니다. 21호가 이 편을 인용한 명제("탈리튬 후 계면 Li 고갈을 실험으로 봤다")는 **선다(정성)**, "30 분 휴지로 복구 부족" 은 21호 자신의 맥락이다(이 편에 휴지 0).
- ⇒ 계보: … → 영점(38호) → 흡수(39호) → 상호 증언(40호) → **기준극 교체 대조(41호 — 그러나 시점으로는 22 · 23호 다음, 나머지 전부의 앞)**. `[해석]` 이 페이지의 "4호 안 쟀다 → 16호 설치 · 미검증 → 17호 실측" 순서는 **읽은 순서**였고, 시간 순서로는 **2018 년에 이미 Li 금속 대비 대조와 고갈 단면이 있었다.**

### ★★★★ `assb` 42호 (Santhosha et al. 2019) — **열여덟 번째 형태: 다른 전해질의 원전** (0.62 V 의 실온 측정 원전, 2019-03)

`raw/papers/santhosha2019_indium-lithium-electrode-phase-formation-redox-potential.md`
(*Batteries & Supercaps* **2** (2019) 524, FSU Jena Adelhelm). **액체** Swagelok 3전극(In 원판 ∅12 mm ≈120 mg | 1 M LiTFSI DOL : DME | Li, Li 기준극) 쿨로메트릭 적정 + **고체** In–Li | β-Li₃PS₄ | In–Li 대칭 2전극(기준극 없음) + CuS 2전극. 17 · 18 · 20 · 21 · 29 · 38호가 인용한 원전.

- **① Li 대비로 쟀다 — 액체셀에서.** `[인쇄]` "a Swagelok-type 3-electrode cell with liquid electrolyte" · "1 h current pulses (≈280 µA cm⁻²) each followed by a 0.5 h rest period for obtaining the open circuit voltage" · 실온(수치 미인쇄) · `[인쇄]` "experimental data scatters"(곡선 1 개, 산포 수 0) · 탄산염 전해액은 전부 실패. 고체 셀 안 Li 대비 측정 **0**.
- **② ★★★★ 조성 창이 인쇄된 계보 첫 Li 대비 곡선.** `[인쇄]` 평탄 0.62 V(그림 **0.622**) · "onset of the InLi-phase is already at 47 %" · InLi 균질역 **1.9 at% 에 −280 mV** · In₄Li₅ **0.339** · In₂Li₃ **0.122 V** · 60 at% 에서 정지(0.01 V 컷오프에 "small kinetic barriers" 만으로 닿음).
  `[도표]` 원본 래스터(1 화소 ≈4.8 mV · ≈0.13 at%): 0 at% ≈1.9–2.0 V → **≈1 at% 에서 평탄 진입** · 평탄 **≈1–47 at%(Li_xIn x ≈0.01–0.89)** · 이완 OCV **0.625(1–30 at%) → 0.617(40–44) → 0.610 V(46–47)** — **평탄 안 ≈15 mV 처짐**(3 화소; 분극이 커지는 후반과 같은 방향 → 0.5 h 이완 잔여분 `[해석]`).
  ⇒ **① 평탄 폭의 원전 값은 이 프로토콜에서 ≈15 mV(±≈8)** — 17호 ±10 mV · 41호 ±6 mV(전류 중)와 같은 자릿수. 38호 척도로 `[재현]` 활성 질량 ≈±3 %.
- **③ ★★★ 두 가지의 영점이 둘 다 액체셀이다** (`[해석]`). R-LTO 1.55 V ← 40호 ref [11] Costard 2017(액체) · In–Li 0.62 V ← 이 편(액체 DOL/DME). **읽은 순서로 이 편까지 ASSB 안 Li 대비 대조는 41호 SI(수 미인쇄, `[도표]` ≈0.621) 하나** — 그것이 이 액체 원전(0.622)과 ≈1 mV 안이라는 것이 **전해질 간 이식의 유일한 간접 증거**였다(셀 · 조성 · 전류 · 온도 전부 다름, 둘 다 n = 1; 뒤로 45호가 셀 안 도금 Li 대비 0.618 V 를 인쇄했고 48호 그림 10a · 108호 그림 4 판독이 더해졌다).
  ↳ **2026-11-17 (108호)**: [18] Takada 1996 = **고체(Li₃PO₄–Li₂S–SiS₂ 유리) 셀 Li 박 대비 개회로 적정(1996)** — 그림 판독 평탄 0.6256 → 0.6161 V · 끝 ≈47 at% 가 이 편 액체 값과 수 mV 안 ⇒ In 쪽 'ASSB 안 Li 대비 대조' 는 둘(41호 SI 한 점 · 108호 조성 분해 — 시점으로 108호가 먼저)에 아래 절의 48호 그림 판독 · 45호 인쇄 −618 mV 가 더해지고, ③ '두 가지의 영점이 둘 다 액체셀' 은 In 쪽에서 **'42호까지는 숫자로 인쇄된 측정이 액체셀'** 로 좁아진다(108호의 고체 측정은 그림 하나 · 온도 미인쇄 · SE 는 argyrodite · LPS 아님).
- **④ 창 밖의 두 가지 모양 — 17 · 20 · 21호 해석의 열역학 바닥.** Li-poor 가지: 0.62 → ≈1.9 V 가 **≈1 at% 안** — 17호 CA 정상 1.30–1.40 V 는 그 가지 한가운데(분리막 면 ≲1 at% Li, 21호 "In(δLi) ≈1 at%" 와 같은 자리). Li-rich 가지: InLi 단상 기울기 위에 **17호 과리튬화 ≈0.42 V**(`[도표]` ≈48.2 at%)가 놓이고, In₂Li₃ 0.122 V 너머는 도금 전위에서 ≈0.1 V 안.
  ⚠ 20호 "0 < x ≤ 1.0 [19]" 는 상도의 말 — 측정 평탄은 x ≈0.01–0.89(저자: 불활성 In, `[인쇄]` "local decontacting due to the volume expansion", InLi +53 %; `[재현]` ≈11 %). 20호 매립 In 의 전체 평균 x̄ 0.0053(≈0.5 at%)은 평탄 시작 앞 — 표층 구배라 모순은 아니다(20호 ⑥).
- **⑤ ★★★★ 고체 대칭셀 = 21호 InLi-(In) 조립, 그리고 옴 수지가 안 맞는다.** `[인쇄]` "pressing an indium disc and subsequently a lithium disc on both sides" · ±1 mA cm⁻² × 1 h × 100 사이클 · 12 mV · 12 Ω cm². `[재현]` SE 100 mg ∅10 mm, 밀도 1.85 g cm⁻³(SI 격자) → 치밀 688 µm, σ 1.2–1.7×10⁻⁴ → **SE 옴 ≈400–570 Ω cm²** ⇒ 셀 저항이 **1/25–1/47**. `[추론]` 전자 경로(21호 creep 가설의 강한 판 — SE 우회) · 전도도 오기 · SE 양 오기 중 하나. ⇒ 21호가 인용한 "InLi-(In) 형이 탈리튬 전류를 냈다" 는 **보고로는 서고 이온 전류로는 입증되지 않는다**. 21호 digest 의 대안(전기화학 리튬화분)은 **대칭셀 첫 반주기**에 맞지 않는데, `[도표]` Fig. 3 은 ≈7 h 에서 시작한다.
- **⑥ 공칭 조성의 오차가 창 끝을 가로지른다.** `[재현]` Li 4 mg ↔ 인쇄 치수 ∅10 × 0.12 mm(5.0 mg) ⇒ **44.1 ↔ 49.6 at%** — 원전의 "stable" 셀이 창 안인지는 질량이 맞을 때만 선다.
- **⑦ 같은 축 이름, 다른 기준** (SI Fig. S3): 두 조성(공칭 0.62 ↔ "<0.2 V"(외삽 — 적정은 58 at% 에서 멈춤))의 CuS 셀을 같은 "V, Li⁺/Li-In" 축 · 같은 0.7–3.0 V 창에 그렸다. `[재현]` 200 mAh g⁻¹ 중점 ≈1.54 ↔ ≈1.57 V — 기대 이동(≥+0.4 V)이 **안 보인다**. 저자는 차이를 "hysteresis" 로 읽는다 — 기준 이동과 분극을 가르지 않고.
- **⑧ 누설 · 드리프트 0.** `leak` · `drift` · `assum*` **0 회**. 대칭셀 중점 `[도표]` ≈−1 mV(7–200 h, ±1.5 mV) — 두 전극 **상대** 표류 상한일 뿐(공통 모드 불가시, ⑤ 가 해석을 흔든다). **누설 직접 측정 0/42.**
- ⇒ 계보: … → 상호 증언(40호) → 기준극 교체 대조(41호, 2018) → **다른 전해질의 원전(42호, 2019-03)**. `[해석]` "0.62 V 의 출생지" 는 이제 **"실온 · 조성 분해 · Li 대비 측정의 출생지 — 액체셀"** 이다. 0.6 V 자체는 `[인쇄]` [17] Wen–Huggins 1980(415 °C 0.5 V) · [18] Takada 1996 · [19] Webb 2014 가 앞서고, 41호의 Jung 2008 경로와 이 편은 **서로를 인용하지 않는다**.
  ↳ **2026-09-28 (71호)**: 2015 종설(Jung · Oh · Nam · Park)이 **Takada 1996 과 Jung 2008 을 한 문장에 처음 묶었다**(0.62 V · 0<x<1) — 이 편(42호)은 그 종설을 인용하지 않는다. "0<x<1" 은 상도 수준 진술이고 이 편의 측정 평탄은 x ≈0.01–0.89 다.

### ★★★ `assb` 43호 (Fukunishi et al. 2023 *ACS AEM*) — **열아홉 번째 형태: 공통 모드 표류 판독** (R-LTO 가지 첫 표류 값)

`raw/papers/fukunishi2023_graphite-three-electrode-impedance-cyclability.md`
(*ACS Appl. Energy Mater.* **6** (2023) 10908, Tokyo Tech Arai — **18호와 다른 논문**, 흑연 \| LPSI \| R-LTO 메시 \| LPSI \| Li-In, 110 MPa, RT 1 C × 500 → 같은 셀 333 K × 50).

- **① 값은 또 인용이다.** `[인쇄]` "**Suppose** the R-LTO reference electrode shows a redox potential of 1.55 V vs Li/Li⁺ for Li₇Ti₅O₁₂/Li₄Ti₅O₁₂,⁴⁰,⁴¹" — [40] Colbow 1989 · [41] Ohzuku 1995 = **18호 경로**(40호 원전의 Costard 경로가 아니다). 수입 경로는 여전히 셋.
- **② 증인이 둘 — 하나는 새 종류.** (i) **작업전극 자신의 흑연 단계 평탄 셋**: GITT 준-OCP 0.195 · 0.110 · 0.068 V, `[인쇄]` "roughly consistent with the literature values [42,43]" — **비교 문헌값을 인쇄하지 않아** 이 증인의 분해능을 지면에서 못 잰다. (ii) **Li-In 0.60 V**, `[인쇄]` "agrees with the literature value⁴⁴" — [44] = 42호 Santhosha, **그 원전 인쇄값은 0.62 / 0.622**. `[도표]` Fig. 1b Li-In ≈0.604 V vs Li(= −0.946 vs R-LTO) ⇒ `[재현]` 0.622 를 넣으면 R-LTO ≈**1.568 V** — 40호 1.5745 · 41호 ≈1.575 에 이은 **세 번째 ≈1.57**(SE · 셀 다름, 판정 아님).
- **③ ★★★ 표류 값이 처음 인쇄된다.** `[인쇄]` "a small potential shift of ca. **10 mV** (negative direction) seen in **both** the graphite and Li−In electrodes, which **could be caused by the change of the R-LTO reference electrode potential**" · "the influence was limited"(333 K 가속 뒤, 298 K 0.05 C). `[도표]` Fig. 4d 흑연 dQ/dV 봉우리 **리튬화 · 탈리튬화 둘 다** −13 … −21 mV, Fig. 4a Li-In 중점 **0.609 → 0.593 V(−16 mV)**. `[재현]` 저항 증가는 두 방향을 반대로 민다 ⇒ **공통 모드 ≈−14 mV**. SI Fig. S8c(333 K 사이클 중)도 봉우리가 양방향 같이 왼쪽으로 진행 — **표류가 가속 사이클 동안 쌓였다**(정성).
  ⇒ 21호 ④(두 고정 전극 → 기준극 표류가 공통 모드로 보인다, < 3 mV / 28 일)의 논리를 **R-LTO 가지에서 값과 함께 처음 적용**한 표본이고, 값은 **열 스트레스 뒤**다. 40 · 18 · 19호의 "드리프트 0" 이 여기서 처음 깨진다.
- **④ 같은 지면 안의 긴장.** 안정성은 `[인쇄]` SI Fig. S2(d–f) 합 일치(흑연 + Li-In ≈ 셀)가 "**proves** the stability of the R-LTO reference electrode" — 합 일치는 기준극의 **DC 전위**를 보지 않는다(18호 K–K · 19호 진폭 비의존성과 같은 범주 오류, 이 연구실 세 번째). 그리고 3.5 절이 같은 셀에서 ≈10 mV 를 R-LTO 탓일 수 있다고 적는다.
- **⑤ 부호 오기, 계보 세 번째.** 2전극 입도 셀 컷오프 `[인쇄]` "0.60 and −0.40 V vs the Li−In"(= 0 · 1.00 V vs Li) ↔ SI Fig. S4 축은 흑연 − Li-In(바닥 ≈−0.58) ⇒ −0.60 · +0.40 이어야 한다(40호 D1 "−0.60" · 41호 D2 컷오프 부호에 이어).
- **⑥ 평탄 조건 대조**: (1) Li-In 치수가 18호와 같다 — `[재현]` x_Li ≈37.7 at%, 흑연 0.6 mg 이론 0.22 mAh ↔ Li ≈4.0 mAh(재고 ≈18 배) ✓ · (4) 상대극 분극: `[도표]` Li-In 히스테리시스 ≈5 → ≈17 mV(가속 뒤), SI Fig. S2(f) Li-In 호 ×≈4 — **상대극도 열화했다**(원문 무언급) · 누설 · `drift` 낱말 0 — **누설 직접 측정 0/43**.
- ⇒ 계보: … → 상호 증언(40호) → 기준극 교체 대조(41호) → 다른 전해질의 원전(42호) → **공통 모드 표류 판독(43호)**. `[해석]` R-LTO 가지는 **값(1.55)을 한 번도 재지 않은 채 표류(≈10 mV)를 먼저 얻었다** — 증인 둘이 같이 움직이면 표류는 보이지만, 증인 값 자체(0.60 ↔ 0.62)가 ≈20 mV 흔들려 절대값은 여전히 못 정한다.

### ★★ `assb` 44호 (Jin et al. 2015) — **스무 번째 형태: GITT `ΔE_s` 분자 안의 상대극 평탄 가정** (20호 셀의 원전, 같은 연구실 4 년 전)

`raw/papers/jin2015_lithium-silicide-anode-electrode-design-assb.md`
(*Electrochim. Acta* **185** (2015) 242, 창원대 Lim — 20호의 ref [12]; Li₄.₄Si \| 70Li₂S·30P₂S₅ \| **In 박 상대극**(반쪽 Case 1 · 2), 30 MPa 제조, GITT).

- **① 상대극 전위를 한 번도 말하지 않는다.** `0.62` · `plateau` · `flat` · `assum*` **0 회**, `indium` 4 회는 전부 "indium (foil)" 이름뿐. 질량 · 두께 · 조립 리튬화 상태도 없다 — 조립 시 **비리튬화 In**(20호가 4 년 뒤 `[재현]` 부유 전위 ≈1.8–1.9 V 를 남긴 상태).
- **② 가정이 들어간 자리 = 식의 입력.** GITT 계단당 평형 전압 변화 `ΔE_s` 를 **전부 Li-Si 의 것**으로 Weppner–Huggins 식에 넣는다 ⇒ 상대극 평탄이 가정된다. `D ∝ ΔE_s²` 라 `[재현]` 상대극이 계단당 1 mV 만 움직여도 셋째 계단 `D` 가 ×0.72–1.33. 18호 "문장 속 가정" → 20호 "그림 축 속 가정" → **44호 "식 입력 속 가정"**.
- **③ `[도표]` 같은 화학 두 셀의 이완 전압이 ≈95 mV 다르다.** Fig. 6(원본 래스터 화소 판독, `ΔE_s` 인쇄값과 1 mV 안 검증): 첫 휴지 끝 (In − Li-Si) Case 1 **0.434 V** ↔ Case 2 **0.529 V** — Li-Si 조성이 같고 상대극이 평탄하면 같아야 한다. 원문 언급 0.
- **④ Li-Si 는 평탄 상대극이 아니다.** `[도표]` 이완 봉투 Case 2 ≈0.53 → ≈0.33 V(Li₄.₄Si 이론의 ≈5.7 % 참여 동안) · Case 1 ≈0.43 → ≈0.35 V(≈2.1 %). ⚠ "참여 분율이 작다 ↔ 곡선이 가파르다" 의 곱이라(20호 §5-4 (a)/(b)) 기울기 값 자체는 못 정한다 — 그러나 **α · β 이식 전제의 "평탄 음극" 후보에서 Li-Si 는 빠진다**. 20호 완전지에서 Li-Si 가 상대극일 때 그 전위 궤적을 따로 재야 하는 이유다.
- ⇒ 계보: … → 다른 전해질의 원전(42호) → 공통 모드 표류 판독(43호) → **GITT `ΔE_s` 안의 가정(44호, 시점으로는 41호보다 이르다 — 2015)**. 칸은 안 움직인다(논문의 명제 · 측정이 아니라 우리 판독).

### ★★★★ `assb` 45호 (Hertle et al. 2023) — **스물한 번째 형태: 셀 안 도금 Li — 영점을 상 정체로 정하고, 기준극을 소모품으로 인쇄했다** ("0 V 리튬화 금선" 관례의 원전)

`raw/papers/hertle2023_micro-reference-electrode-lithiated-gold-wire-assb.md`
(*J. Electrochem. Soc.* **170** (2023) 040519, JLU Giessen Janek + BASF, CC BY-NC-ND — 16호 ref [24] · 21호가 "0 V 관례의 출처" 로 지목; NCM851005 \| Li₆PS₅Cl \| Au 도금 W ∅10 µm μ-RE \| Li₆PS₅Cl \| In/InLi 또는 LTO, 63.7 MPa 운전).

- **① 0 V 는 인용이 아니라 상 정체다.** `[인쇄]` "After complete lithiation of gold to AuLi₃, lithium metal is plated on the μ-RE leading to another plateau of 0 V vs Li⁺/Li". 리튬화는 **In/InLi 상대**(`[인쇄]` "making use of the excess lithium and the stable potential") 1 µA × 8 h = 8 µAh(와이어 옆면 3.14 × 10⁻³ cm² → 2.55 mAh cm⁻²).
- **② 측정된 수는 차 하나 — 그러나 셀 안, 측정 축으로.** Fig. 7 `U_R-A` **−618 mV vs In/InLi** ⇒ In/InLi = **0.618 V vs 도금 Li**(ASSB 셀 안, 계보 첫 인쇄 수; 42호 액체 0.622 · 41호 SI 판독 ≈0.621). ⚠ 문장은 가정형 — `[인쇄]` In/InLi 음극은 "was assembled with the appropriate lithium/indium ratio and **therefore** exhibited" · "a stable potential of 618 mV vs Li⁺/Li"(인용 · ± 없음).
- **③ `[도표]` 사다리 교차 검사 (우리 판독, 3.33 mV/px).** AuLi/AuLi₃ **개방회로** −0.485 V ↔ 도금 평탄 −0.618 ± 0.001 V ⇒ **0.133 V ↔ 문헌 E(AuLi/AuLi₃) 134 mV**(`[인쇄]` refs 20 · 33–35). **In/InLi 값에 기대지 않고** 마지막 평탄이 Li 임을 지지한다 — P6 "과잉결정 대조" 의 기준극 자신 판(자기 상 사다리 두 칸). Au/AuLi 는 전류 중 −0.365 … −0.375 V(→ +0.24–0.25, 문헌 0.215).
- **④ 안정성은 기간뿐.** `[인쇄]` "stable potential of 0 V vs Li⁺/Li **for at least 8 days**" · "typically stable for about 8 days" — 그림 0 · mV 기준 0 · `drift` 0. 지면의 유일한 개방회로 추적은 **AuLi/AuLi₃ 칸 ≈5 h**(`[도표]` −0.485 → ≈−0.48). 점검은 `[인쇄]` "controlled between the various experiments by measuring the voltage U_RE-A" — **실험 사이 개방회로 대조**(P10 의 절차), 결과 수치 없음 · 유지는 "refreshed"(재리튬화).
- **⑤ ★★★★ 기준 이동은 계단이다.** `[인쇄]` 얇은 Li 는 "reacts completely with the SE which then results in a **different potential**" · Au–Li 평탄은 "reductive degradation of the solid electrolyte … quick depletion of lithium". ⇒ `[해석]` 도금 Li 가 떨어지면 기준은 **+0.133 V(AuLi/AuLi₃) → ≈+0.215–0.25 V(Au/AuLi)** 칸으로 옮겨 간다 — 연속 표류가 아니라 **양자화된 오프셋**이라 완전지 분해에서 "왜 중요한가 1" 의 흉내(`LAM_PE`/`LLI`)를 **일정한 크기로** 만든다. 누설 직접 측정 **0/45**. `[재현]` 수명 = 소진이면 평균 소비 ≈39 nA(12.5 µA cm⁻², 21호 GWRE 간접 상한 < 4.3 nA 의 ≈9 배) ⇒ (5′) ≥ 10 은 **≤ ≈19 h** — 원전의 "refresh" 가 이 조건의 실무판이다.
- **⑥ ★★★★ 16호와의 대질 — 21호 ⑤ 의 가설을 좁힌다.** 16호 μ-RE(Au 도금 W **∅25 µm**, **NMC 상대** 5 µA × 30 min = 2.5 µAh → 0.27 mAh cm⁻² = 원전의 **1/9.6**)는 원전 조건 밖이다. `[재현]` 같은 Au 분율이면 AuLi₃ 를 채우는 전하 1.4–3.2 µAh ≈ 16호 전하 — 도금 여분 ≤1.1 µAh(Li ≤0.55 µm), 원전 소비율로 **≤ ≈9 h**. 16호 Fig. S1 에 평탄이 없던 것(560 mV 표류)과 양립. `[해석]` 기준극이 AuLi/AuLi₃ 칸에 있으면 In–Li 는 0.618 − 0.133 = **0.485 V** 로 읽힌다 ↔ 16호 한 셀 **0.47 V**. 다른 셀 0.58 V(기준극 +0.04 V)는 칸이 아니다 ⇒ **0.11 V ≈ 한 칸 − 23 mV**. 21호 후보(순수 Au 선 이완 0 → 0.31 V)는 **와이어 종류가 16호와 다르고**(순수 Au ↔ Au 도금 W), 21호 0.31 V 는 이 편 사다리의 어느 칸도 아니다 — 두 관례의 연결은 공통 조상 Solchenbach 2016(원전 ref 20 · 큐 48)에서 확인한다. ⚠ 21호 digest 의 `[추론]` "Schlenker 2020 → Hertle 2023" 계보는 원전 인용 목록에서 지지되지 않는다(Schlenker 인용 0, Giessen ≠ Marburg).
- **⑦ 합 일치의 자리.** `[인쇄]` 반쪽 합 ↔ 2E 잔차 "below 1% … real part … below 10% … imaginary" 로 "validating the results of the reference electrode concept and construction". `[해석]` 같은 셀이면 항등식 — **DC 전위 · 위치 artifact(재분배) 둘 다 합에서 안 보인다**(20 · 40 · 43호 계열). >10 kHz 편차 원인은 원문 0, 위치 artifact 는 합에서 상쇄되므로 후보에서 빠진다. `[재현]` 검증 셀(Fig. 10, 고주파 ≈49 Ω cm²) ≠ 분석 셀(Fig. 5 · 11 · S7, ≈97 Ω cm²).
- **⑧ 부수: LTO 평탄 vs 도금 Li** `[도표]` Fig. 13 0.1 C 충 · 방 모두 1.55 V 안내선 위(±≈10 mV) — R-LTO 가지 1.55 V 의 **ASSB 안 Li 금속 대비 첫 그림**, 그러나 **1.55 ↔ 1.57 을 못 가른다**(선 두께 수준).
- ⇒ 계보: … → 공통 모드 표류 판독(43호) → GITT `ΔE_s` 안의 가정(44호) → **셀 안 도금 Li · 소모품 기준극(45호)**. 칸 +0.5(Q5): 근거가 논문의 측정(Fig. 7 측정 축) + 명제(수명 · 실패 기구 · 유지 절차)다. 반 칸인 이유 — 표류 수 0 · 누설 0 · n 미기재 · 618 의 문장 지위 · 8 µAh 처방 곡선이 Fig. 7 어느 패널인지 불명.

### ★★★ `assb` 46호 (Schlenker et al. 2020) — **스물두 번째 형태: 영점이 들어가지 않는 자리 — 같은 금속 대칭셀의 AC 분할 전용** (그리고 "리튬화 금선" 계보의 최종 판정)

`raw/papers/schlenker2020_li6ps5cl-li-metal-lifetime-three-electrode.md`
(*ACS Appl. Mater. Interfaces* **12** (2020) 20012, KIT IAM + Bosch + **Marburg(Roling · Miß)**, 2019-12 투고 — 21호 ref 17; Li\|Li₆PS₅Cl\|Li 대칭셀, Au 도금 W 선을 SE 분말에 묻어 540 MPa 공동 압착, 운전 0.1 kN("about 6 MPa")).

- **① 기준극은 있다 — 영점은 없다.** `[인쇄]` "Initially, the reference wire is plated with lithium from both electrolytes [sic] to reach a constant potential of the reference". 리튬화 전하 · 전류 · 선 지름 · Au 두께 · 도달 전위 **전부 미인쇄**, 기준극 대비 전위 축 그림 0, `leak` · `drift` · `calibrat` 0 — **누설 0/46**. 기준극은 **EIS 분할(WE–RE)에만** 쓰였다.
- **② 왜 영점이 필요 없었나** (`[해석]`). WE · CE · RE 가 모두 Li 금속(도금 Li) 이고 측정량이 AC 임피던스라 기준극의 DC 값이 결과에 안 들어간다. 19호(4전극 — 두 기준극 차로 영점 **소거**)와 결과는 닮았고 기구가 다르다: 19호는 설계로 상쇄, 이 편은 측정량이 애초에 DC 를 안 본다. 대가는 같다 — **기준극 자신에 대한 정보가 0**. 이 자리에서는 P11 이 공짜였다: RE–WE · RE–CE 개방회로 ≈0 V 두 숫자.
- **③ 남은 흔적.** 도금 쪽 반쪽(Fig. 4c)에만 유도성 — `[인쇄]` "makes a separation of these resistances impossible". 기하가 대칭(선이 가운데)인데 한 반쪽에만 있다 → `[해석]` 45호 줄 "반쪽에만 있는 특징은 기준극 채널 artifact 부터" 의 후보, 원문 원인 무언급.
- **④ ★★★★ 계보 최종 판정 — 21호 `[추론]` "Schlenker → Hertle → 16호" 는 두 줄의 합류다.** (a) 인용: Hertle 참고문헌에 이 편 0(45호) ❌ · (b) 영점: 이 편 0 V 문장 · 값 0 ❌ — **0 V 의 원전은 Hertle(Giessen) 하나** · (c) 하드웨어: Au 도금 W 선 · 매립 · 제자리 Li 도금 — 이 편 · Hertle(∅10 µm) · 16호(∅25 µm) ✅, 이 편이 계보상 가장 이른 ASSB 사용 · (d) 저자: 이 편 Roling · Miß = 16호 Miß · Roling ✅(16호가 이 편을 인용했는지는 우리 16호 digest 에 기록 없음). ⇒ **하드웨어 · 저자 줄(Marburg) 과 영점 줄(Giessen) 이 16호에서 처음 만난다.** `[해석]` 16호는 영점이 필요 없던 자리(같은 금속 · AC)의 선을 영점이 필요한 자리(NMC 상대 리튬화 · DC 전위 축)로 옮기며 영점을 다른 연구실에서 빌렸다 — 45호 ⑥("16호 이식 = 조건 밖")의 **출처 쪽 절반**이다.
- ⇒ 계보: … → GITT `ΔE_s` 안의 가정(44호) → 셀 안 도금 Li · 소모품 기준극(45호) → **영점이 들어가지 않는 자리(46호)**. 칸 이동 없음(반 칸 검토 후 접음) — 기준 전위에 관한 측정 · 명제가 0 이고 계보 판정은 우리 대조다.

### ★★★ `assb` 47호 (Solchenbach et al. 2016) — **스물세 번째 형태: 원전 측정 — 영점을 Li 대비 개방회로로 수백 시간 추적하고, 그 영점을 쓸 조건을 같이 인쇄했다** (⚠ **액체셀** · 0.31 V 관례의 조상)

`raw/papers/solchenbach2016_gold-wire-micro-reference-electrode-liquid-t-cell.md`
(*J. Electrochem. Soc.* **163** (2016) A2265, TUM Gasteiger, CC BY — 21호 ref 11 · 45호 ref [20]; Swagelok T-셀 · LP57 · Au ∅50 µm + 폴리이미드 7 µm, **절단면만 노출**, 150 nA × 1 h = 150 nAh).

- **① 0.311 V 는 측정이다 — Li 금속 대비, 액체 Li\|Li 셀에서.** `[인쇄]` "shoots up to 0.318 V and then quickly relaxes to ∼0.311 V vs. Li/Li⁺, which corresponds to the OCV potential of a LixAu alloy with 0 < x < ∼1.2" — **Au-풍부 첫 단(2상)** 의 개방회로. 리튬화 중 ≈0.2 V(도금 칸에 닿지 않음). `[재현]` 단면 7.6 mA cm⁻² · 7.6 mAh cm⁻²; 평균 x ≤ 1.2 에는 끝에서 ≥ ≈24 µm 축 확산이 필요 — 저자의 "축 확산은 충분히 느리다" 와 크기 긴장(측정 0).
- **② 안정성에 수와 그림이 있다 — 계보 첫 Li 대비 장기 추적(단, 액체 · 셀 1 개).** `[인쇄]` "more than 500 h, varying by less than 2 mV after the initial 20 h" · `[도표]` 2 h 317.7 → 21 h 314.3 → 200–300 h 311.3 → 545 h 311.8 mV — **20 h 뒤 ≈3 mV**, < 2 mV 는 ≈50 h 뒤부터.
- **③ ★★★ 영점의 사용 조건 넷이 인쇄된다.** (a) **초기 창 제외** — `[인쇄]` "might not be suitable for highly accurate potential measurements during initial cycles" (b) **리튬화 온도 = 운전 온도** — 25 °C 리튬화 → 40 °C 는 `[도표]` ≈60 h 에 +35 mV 이탈, 40 °C 리튬화는 안정하되 **−1–2 mV** (c) **절단면만 노출**(안정성의 일부를 여기에 돌림, "we further believe") (d) **재리튬화로 복원**(`[인쇄]` "restored a stable GWRE potential of 0.311 V") · 고전압(>4.7 V) 양극에서 수명 제한(ref 33, in prep.).
- **④ 누설 0/47** — 자기 탈리튬은 기구 서술. `[재현]` 25 °C 150 nAh ≈550 h → **< ≈0.27 nA**(단면당 < ≈14 µA cm⁻²; 21호 < 4.3 nA · 45호 ≈39 nA 와 면적당 같은 자릿수) · (5′) ≥ 10 을 550 h 에 보증하려면 < ≈0.03 nA — 지면에 없다 · 40 °C 이탈을 전량 소진으로 읽으면 ≈2.5 nA.
- **⑤ 사이클 중 확인 = LFP 2상 평탄 내부 표준** — `[인쇄]` 3.11 V vs GWRE 가 200 사이클 동안 일정 → 3.42 V vs Li ↔ 문헌 LFP. `[도표]` 분해능 ≈±20 mV(네 사이클 한 띠). **P10 의 액체 원형**(수 미인쇄) + Fig. 6 이 GWRE 축과 Li 축(+0.311 V)을 **병기** — P11 "측정 축 병기" 의 이른 표본.
- **⑥ ★★★ 0.31 V ↔ 0 V: 같은 선의 다른 칸.** 0.31 V = 사다리 **맨 위 칸**(약간 리튬화된 Au), 0 V = **맨 아래 칸**(AuLi₃ 넘어 도금 Li, 45호). 이 편은 도금 칸 · 0 V 를 논하지 않는다(`plat*` 7 회 = 선행 연구 · 평탄). ⇒ 45호 ⑥ 의 "21호 0.31 V 는 사다리 어느 칸도 아니다" 는 **원전 사다리로 풀린다**(21호 `[재현]` x̄ ≈1.16 은 원전 창 0 < x < ∼1.2 안). ⚠ 두 편이 같은 원전(Bach 2015)에서 칸 값을 다르게 옮긴다 — 이 편 "첫 단 ∼0.3 · 둘째 단 ∼0.2 V" ↔ 45호 "215 / 134 mV", 45호가 [20](이 편)을 단 인용은 지면에서 지지되지 않는다(`134` · `215` 0 회). 16호 0.11 V 의 "한 칸 − 23 mV" 후보는 칸 값 표가 둘이라 판정 보류.
- **⑦ ★★★ 21호 "교정 이식" 판정.** 21호가 가져간 것은 **값(0.31, 두 자리) + 절차**이지 안정성 명제가 아니다(장기 안정성은 21호 자기 공통 모드 < 3 mV / 28 일). 원전 조건 넷 중 **둘을 벗어났다** — 노출 ×40(0.5 mm 원통) · **리튬화 2 h 뒤 판독**(원전이 뺀 초기 창 안; 원전 곡선의 2 h 값 0.318 = 장기값 +6–7 mV, 두 자리 반올림 안). 이완 방향도 반대(원전 0.318 → 0.311 위에서 · 21호 0.25 → 0.31 아래에서), 21호 리튬화 중 ≈−5 mV(도금 칸 문턱). ⇒ **이식이 틀렸다는 증거는 없고, 원전 조건이 ASSB 에서 검사되지 않았다.** ⚠ 21호의 교정 이식은 **ASSB 안**(3 MPa Li\|Li → 20 MPa InLi)이고 액체는 값의 조상이다.
- **⑧ "CE 거칠어짐" 은 추론이다** — `[인쇄]` "We believe", 셀 1 개 · 표면 관찰 0 · 대조군 0. `[재현]` 뺀 Li 균일 두께 ≈0.77 nm. `[도표]` 두 호 모두 꼭짓점 주파수 공통 → τ 보존 → **면적 서명**(`C` 비 ≈1.6)과는 양립.
- ⇒ 계보: … → 셀 안 도금 Li · 소모품(45호) → 영점이 들어가지 않는 자리(46호) → **원전 측정 + 사용 조건, 액체(47호)**. 칸 이동 없음(반 칸 검토 후 접음) — 측정 · 명제가 전부 액체, ASSB 로 옮긴 근거 0(28 · 31호 도구 칸 선례).

### ★★★ `assb` 48호 (Dugas et al. 2021) — **스물네 번째 형태: 같은 재료 기준극으로 상대극 창을 재고, 그 창을 용량 오차로 번역해 2전극의 허용 조건을 인쇄했다 — 축은 끝까지 "vs LiIn/In"** (21호 ref 16)

`raw/papers/dugas2021_engineered-three-electrode-cell-assb-li-in-reference-layer.md`
(*J. Electrochem. Soc.* **168** (2021) 090508, Collège de France Tarascon; WE(LTFS · NMC622 · TiS₂ : SE 70 : 30) \| SE 40 mg \| **Li₀.₅In : SE 60 : 40 전면 기준층** \| SE 45 mg \| Li₀.₅In : SE 60 : 40 CE(또는 Li 박), ∅8 mm, 제조 4 t cm⁻² · 운전 1 t cm⁻²(Li 셀 45 kg cm⁻²), β-Li₃PS₄ 또는 Li₆PS₅Cl).

- **① 기준극은 링이 아니라 전면층이다.** `[인쇄]` "This composite RE takes the form of a layer located between WE and CE and covering the whole cell" · 링은 15 µm Al **집전체**("contact … taken at the periphery of the RE"). 21호의 "circular … RE … around the outer perimeter" 묘사와 원장 "원형 InLi 기준극" 은 집전체 모양을 기준극으로 읽었다. `[해석]` **기준극이 전류 경로를 가로지른다** — 합금 부피분율 `[재현]` ≈28–32 %(퍼콜레이션 문턱 부근)라 층을 가로지르는 합금망이 있으면 층 iR 이 **쌍극 교환**을 구동하고 기준극은 망의 혼합 전위를 읽는다. 크기는 C/20–C/25 에서 mV 급 이하로 추정(층 두께 · 저항 미인쇄, 측정 0).
- **② 영점은 인용이고, 결과에 들어가지 않는다.** `[인쇄]` "the counter electrode is expected to remain at a constant voltage of 622 mV vs Li⁺/Li,17"(= 42호) — **2전극 셀에서 전압 특징을 양극에 귀속하는 전제**로 한 번. 3전극 그림 · 컷오프는 전부 **"V vs LiIn/In"** — 환산 0(P11 의 "측정 축 그대로" 를 지켰다, 교정은 없다).
- **③ ★★★ 상대극 창 → 용량 오차 → 2전극 허용 (계보 첫 인쇄 규칙).** `[인쇄]` Li₀.₅In CE 는 기준극 대비 "±160 mV"(β-LPS, "inhomogeneity of composite CE") → argyrodite 에서 "±20 mV so that a 2 electrodes configuration can safely be employed with this electrolyte (**20 mV correspond to ⩽2 mA h g⁻¹ at end of charge for NMC**)". ⇒ 이 페이지 "왜 중요한가 1"(기준 이동이 `LAM_PE`/`LLI` 를 흉내 낸다)의 크기 번역을 **원문이 스스로** 했다 — 단 창은 **전류 중 분극**이고 번역은 NMC 충전 끝 한 점. `[도표]` Fig. 5c 휴지 끝은 양방향 ≈0 ± 0.02 V(같은 재료 두 전극, **상대** 표류 상한 — 공통 모드 불가시).
- **④ 셀 안 Li 금속 증인 — 그려 두고 읽지 않았다.** Fig. 10a(Li 박 CE, 기준극 Li₀.₅In:β-LPS) `[도표]` 휴지 눈금 끝 도금 가지 −0.59 … −0.61 · 박리 가지 −0.62 … −0.63 V vs LiIn/In ⇒ **−0.62 ± ≈0.01 V** ⇒ `[해석]` 기준극 ≈0.62 V vs Li, **ASSB 셀 안(β-LPS)** — 41호 SI(2018, Li 금속 **기준극** · `[도표]` ≈0.621)에 이은 **두 번째 ASSB 안 그림 판독**(여기는 Li 금속이 **상대극** · 뒤에 읽은 108호 1996 적정을 넣으면 세 번째), 45호 인쇄 −618 mV(2023)보다 앞. 원문 명제 0 — **우리 판독**이라 칸에 안 올린다. **P8 의 상대극 판**(기준극 고정 · 상대극 재료 교체: Fig. 9a Li₀.₅In ↔ Fig. 10a Li)이 지면에 있다 — 셀 간 · 압력도 같이 바뀜(1 t ↔ 45 kg cm⁻²).
- **⑤ 표류 · 누설.** `[인쇄]` "stable RE voltage for hundreds of hours" — 근거 TiS₂ 5 사이클 >680 h 곡선 겹침("neatly superimposed", Fig. 8d 는 **사이클별 다른 패널**) · mV 수 0 · `drift` · `leak` 0 · 기준층 질량 미인쇄 ⇒ **누설 직접 측정 0/48**, (5′) 계산 불가.
- **⑥ 평탄 조건 대조**: (1) 기준극 Li₀.₅In `[재현]` 33.3 at% ✓(42호 창 한가운데) · TiS₂ 셀 CE Li₀.₉In = **47.4 at% — 창 끝**(첫 단계가 CE 탈리튬이라 안쪽으로) · (2) 전면 복합층이라 "분리막 면 LiIn" 문제는 설계로 없앴다(분말 복합) · (4) CE–RE 옴: `[도표]` Fig. 7 CE 쪽 SE ≈296 Ω cm² — 창 ±160 mV 의 일부 · (5) 재고비 계산 불가(질량 미인쇄).
- ⇒ 계보: … → 영점이 들어가지 않는 자리(46호) → 원전 측정 + 사용 조건, 액체(47호) → **같은 재료 기준극 · 상대극 창의 용량 번역 · 측정 축 그대로(48호, 2021)**. **칸 +0.5(Q5)**: 근거가 논문의 측정(두 전해질의 CE 창) + 명제(±160 → ±20 mV · "⩽2 mA h g⁻¹" · "can safely be employed"). 반 칸인 이유 — 창은 분극 · 번역 한 점 · 영점 인용 · Fig. 10a 는 우리 판독 · 표류 수 · 누설 · 산포 0.

### ★ `assb` 62호 (Zhang W. et al. 2017) — **스물다섯 번째 형태: 공칭 조성으로 창 안임을 계산한다 — 2상 공존을 "전위 일정" 의 근거로 인쇄하고, 전위는 재지 않는다** (22호 ref 18 · 3차 묶음 파일 24)

`raw/papers/zhang2017_in-situ-pressure-electrochemical-expansion-assb.md`
(*J. Mater. Chem. A* **5** (2017) 9929, JLU Giessen(Zeier · Janek) + HZB; In 박 125 µm × ∅8 mm ‖ LGPS 80 mg ‖ LNTO-LCO : LGPS 70 : 30 12 mg, ∅10 mm, hot-press 기저 ≈61.8 MPa(ESI 그림 축에만), 축 "V vs. In/InLi", 무 Li 조립).

- **① 영점은 인용이다.** `[인쇄]` "the Coulometric titration curve of In–Li shows a flat plateau at 0.62 V vs. Li/Li+ in the In-rich region.33"([33] Takada, Aotani, Iwamoto, Kondo 1996 *SSI* — 20호 [20] · 42호 [18] 과 같은 뿌리, **지목 3 회째**; 이 편 인쇄 권 "2738") · In 과 평형인 조성 ≈InLi₀.₈₇[32] · InLi₁₋ₓ "−0.35 < x < 0.13". 셀 전압 축은 끝까지 "vs. In/InLi" — 환산 0.
  ↳ **2026-11-17 (108호)**: [33] 의 'Coulometric titration curve' 는 Takada 1996 그림 4 다 — 평탄 0.616–0.626 V(판독 · 숫자 인쇄 0) · 'In-rich' = 영역 'x ≤ 1' ✅ · 권 '2738' = ISSN 0167-2738 의 뒤 네 자리(정본 86–88, 877–882).
- **② 창 안임을 조성 계산으로 보인다.** ESI `[인쇄]` "89 mg In foil … 774.5 µmol, corresponding to a nominal composition of the lithiated In anode of InLi0.0736" · "The constant potential of the two-phase anode is maintained throughout the entire battery cycling, as In is in equilibrium with indium-rich InLi0.87". ⚠ 이 계산은 본문 압력 셀이 아닌 다른 셀(LCO 14 mg · 1.103 cm²)의 값이다(62호 D4). `[재현]` 본문 압력 셀로 다시 하면 In 125 µm × ∅8 mm = 400 µmol(인쇄 Vm 15.71) · 첫 충전 0.98 mAh → **InLi₀.₀₉₁ ≈8.4 at% Li** — 42호 창(≈1–47 at%) 안. 기준극 0 · 전위 측정 0.
- **③ 무 Li 조립의 첫 충전 앞부분.** ESI in situ XRD 셀(토모그래피 방식 조립 · C/33) `[도표]` 인셋: 1.0 V 에서 시작해 ≈4 h 에 ≈3.0 V, ≈6 h 부터 ≈3.3 V 평탄 — 명목 용량의 ≈18 % 가 평탄 전에 흐른다(설명 0). `[해석]` 무 Li In 상대극이 2상 평탄에 들어가기 전 구간과 부반응이 섞인 자리 — 조건 (1)(평탄 창 안)은 무 Li 조립의 **첫 충전 시작**에서는 성립하지 않을 수 있다(압력 셀 Fig. 1a 는 0.1 C 에서 ≈3.35 V 로 곧장 오른다고 적었으나 이 그림 판독은 62호 요약본에 없다 — 미확인).
- **④ 상대극의 기계 몫.** 압력 신호의 `[재현]` ≈90–95 % 가 In(→ InLi 팽창)이다(LTO 교체) — In 상대극은 전위뿐 아니라 **부피**로도 셀 신호를 지배한다([[assb-operando-pressure-signal-attribution]]).
- ⇒ 계보: … → 같은 재료 기준극 · 상대극 창의 용량 번역(48호, 2021) · **공칭 조성 계산(62호, 2017-05 — 시점으로는 23호 2017-06 · 41호 2018 보다 앞, 44호 2015 보다 뒤)**. 칸 이동 없음(Q5): 전위 측정 0 · 계산은 다른 셀의 값 · 영점 인용.

### ★★ `assb` 63호 (Zhang W. et al. 2017 *ACS AMI*) — **스물여섯 번째 형태: 창 이탈을 "동역학 장애" 로 명명한 원전, 그리고 장기 셀에만 Li 를 보충한다** (23호 여덟 번째 형태의 원전 · 3차 묶음 파일 25)

`raw/papers/zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb.md`
(*ACS Appl. Mater. Interfaces* **9** (2017) 17835, JLU Giessen(Zeier · Janek) + HZB + BASF + KIT BELLA; In 박 125 µm × ∅8 mm ‖ LGPS 80 mg ‖ LNTO-LCO : LGPS(40:60–80:20) 10 mg, PEEK ∅10 mm, 나사 10 N·m, 축 "V vs In/InLi", EIS · 율 셀은 무 Li 조립 · 장기 셀은 Li 박 1:60).

- **① 영점은 인용이다.** `[인쇄]` "The In/InLi anode itself exhibits a constant potential of about 0.6 V against Li/Li+, i.e., the potential range corresponds to about 2.6−4.2 V33"(+[36] Webb 2014) — [33] Takada 1996 **지목 4 회째**(권 · 쪽 "86-88, 877−882" 가 원장과 일치 — 62호 인쇄 "2738" 은 오기). 상전이 환산은 0.62 V(3.46 → 4.08 · 3.58 → 4.2 V). 전압축 표기는 셋("In/InLi" · "In/LiIn" · "Li/InLi").
  ↳ **2026-11-17 (108호)**: [33] 'about 0.6 V' ✅(Takada 1996 그림 4 — 숫자 인쇄 0) — 같은 편 LF 배정 인용(32, 33)은 [33] 쪽도 ❌(Takada 1996 에 In \| SE 임피던스 0 — 63호 D11 의 [32] 와 함께 두 인용 다 배정을 받치지 않는다).
- **② 창 이탈을 이름으로 덮는다 — 23호의 원전.** 방전 끝 R_LF `[도표]` 33.6 → 801 Ω 을 `[인쇄]` "leads to kinetic hindrance at low Li contents" · "results in an irreversible capacity loss" 로 부른다. 배정(LF = In/SE)은 거동 · 인용 · C 크기이고 기준극 0 · 대칭셀 S14(무 Li In, 본문 인용 0)는 운전 조성을 시험하지 않는다.
  `[재현]` 무 Li 셀이 Fig. 3b 첫 사이클(135.2 / 123.0 mAh g⁻¹ · LCO 7 mg · In 400 µmol)을 냈다면 첫 충전 끝 **InLi₀.₀₈₈(8.1 at%)** · 첫 방전 끝 **≈0.8 at%** — 42호 창(≈1–47 at%)의 **아래 끝 근처**.
- **③ ★ P13 서명이 아니다.** 방전 끝 `[도표]` C_LF 1.86 → **6.53 mF(오름)** · `[인쇄]` 표지 "2.000 V (3.265 V)"(30 분에 1.27 V 회복, LCO 평탄 근처) — 23호의 "저주파 화학 용량 두 자릿수 붕괴"(P13 평탄 이탈 서명)와 **반대 방향**이다. `[해석]` 방전 끝은 평탄 이탈보다 계면 동역학 · 분리막 면 국소 고갈 쪽 서명(21호 P4 와 양립) — 기준극이 없어 확정 불가.
- **④ 장기 셀에만 Li 를 보충한다.** `[인쇄]` "In the case of long-term cycling, an additional thin Li foil was attached to the indium foil with a weight ratio of 1:60 in order to compensate for lithium loss over time". `[재현]` In 45.9 mg + Li 0.766 mg ⇒ **InLi₀.₂₈ = 21.6 at%** · 재고 2.96 mAh = 양극(70:30) 0.959 mAh 의 **×3.1** — 조건 (1) 창 안 · 조건 (5)(≥10)에는 못 미친다. 붙인 면 · 시점 0 — 뒷면이면 P4(21호)대로 분리막 면에 바로 닿지 않는다.
  ⚠ 이 장기 셀이 **62호 S3 셀**이다(픽셀 동일) — 62호 절의 "무 Li 조립" 은 62호 압력 셀에만 해당한다.
- **⑤ 상대극 면 전류.** `[재현]` In ∅8 mm(0.503 cm²)에서 0.1 C = 0.19 mA cm⁻²(조건 (6) ≲0.1 의 ≈2 배) · 10 C = 19 mA cm⁻².
- ⇒ 계보: … → 공칭 조성 계산(62호, 2017-05) · **창 이탈을 동역학 장애로 명명 + 장기 셀만 Li 보충(63호, 2017-05 — 23호 2017-06 "여덟 번째 형태" 의 원전)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 64호 (Koerver et al. 2017 *JMCA*) — **스물일곱 번째 형태: 영점 0.6 V 의 인용이 LTO 논문을, 음극 쪽 SE 안정의 실험 근거가 LTO 음극을 가리킨다 — 전압 그림은 전부 "vs Li" 환산 축** (22호 ref 12 · 3차 묶음 파일 26)

`raw/papers/koerver2017_redox-active-interphase-cutoff-voltage-ncm811-lps.md`
(*J. Mater. Chem. A* **5** (2017) 22750, JLU Giessen(Zeier · Janek); NCM811 : β-Li₃PS₄ 70 : 30 12 mg(∅10 mm) ‖ β-Li₃PS₄ 60 mg ‖ **순수 In 박 125 µm × ∅6 mm(무 Li, 양극 면적의 0.36 배)** — 23호와 같은 설계; 445 MPa 제조 · ≈70 MPa 운전; 상한 3.4 / 3.7 / 4.0 / 4.4 V vs In; 기준극 0).

- **① 영점의 인용이 다른 재료를 가리킨다.** `[인쇄]` "The In/InLix-anode delivers a constant potential (0.6 V vs. Li/Li+)25"(In/InLiₓ 음극의 전위를 0.6 V 로 적은 자리가 하나 더 있다 — 요약본 집계 `0.6 V` 2 회 · 그 영어 원문은 요약본에 없음) — [25] = **Zaghib, Simoneau, Armand, Gauthier 1999 *JPS* 81–82, 300**, 23호가 ref 44 로 **LTO 1.55 V** 에 단 편(제목은 이 PDF 에 없음 — 3차 묶음 파일 32 에서 확인). 같은 연구실의 23호는 0.6 V 에 Jung 2015 리뷰를 달았다. Takada 1996 은 이 편에 없다(지목 4 그대로).
  ↳ **2026-09-28 (70호 — [25] 열람)**: Zaghib 1999 에 In · indium · InLi · Li-In **0 회** · "0.6" 은 "0.6 µm"(1차 입자 크기) — **[25] 는 이 편의 내용을 가리키지 않는다**(맞는 원전은 추정하지 않는다). "제목은 이 PDF 에 없음 — 파일 32 에서 확인" 을 여기서 닫는다. **64호 [25] — 닫음(2026-11-17 §3-b (보)): 내용 없는 인용 · 맞는 원전 미상** · 같은 '0.6 V … 1.55 V' 문장의 셋째 반복 97호 [113, 114].
  ↳ **2026-09-28 (71호)**: 23호가 0.6 V 에 단 Jung 2015 리뷰는 0.62 V(재인용 Takada 1996 + Jung 2008) · 옮겨 실은 그림 축 0.600 V 를 싣는다 — **64호 참고문헌에는 그 리뷰가 없다**(64호 원문 전수 `Isr. J. Chem` 0 회). 64호가 그것을 의도했는지는 추정하지 않는다.
- **② 음극 쪽 SE 안정의 실험 근거가 LTO 다.** `[인쇄]` "theoretical calculations suggest that the SE is electrochemically stable at the anode interface within the applied voltage window.15,16 The stability on the anode side was experimentally shown for Li4Ti5O12 … 22,39" — 셀 음극은 In(0.6 V), 인용 실험은 LTO(1.55 V). `[해석]` In \| SE 쪽 SE 환원은 진짜 `LLI` 인데 이 편은 설계상 보지 않는다(음극 쪽 XPS 0).
- **③ LF 배정의 대칭셀 근거 중 하나가 63호다.** `[인쇄]` "experimentally supported by EIS measurements of symmetric In,LiInx/SE/In,LiInx cells conducted by Oh et al.6,7,37" — [7] = 63호의 대칭셀(S14)은 **무 Li In**(차단 거동 · 63호 본문 인용 0). 남는 근거는 [37] Oh 2016 *Chem. Mater.* 28, 2634(미열람) · [6] Kato 2016.
- **④ 조성 · 전류** (`[재현]`, In 25.8 mg = 225 µmol): 첫 충전 끝 **14.4 · 19.7 · 20.6 · 21.8 at%**(4.0 · 4.3 · 4.6 · 5.0 V) · 첫 방전 끝(첫 사이클 결손이 전부 In 에 남는다는 가정) **7.5 · 9.3 · 9.9 · 9.3 at%** — 42호 창(≈1–47 at%) 안 ⇒ 조건 (1) ✓. In 면 전류 **0.594 mA cm⁻²** ⇒ 조건 (6)(≲0.1)의 ×6 ✗. `[인쇄]` "approx. capacity = 7.7 mA h cm⁻²" 는 23호 D17 과 같은 값(기준 불명).
- **⑤ in situ 판 상대극 재고.** 탄소 : SE 복합체 ‖ SE ‖ **무 Li In**(외압 0), +10 V 3 h → −10 V 3 h: `[도표]`+`[재현]` 산화 ≈0.55 mAh(= In 에 Li 20.5 µmol, 8.4 at%) · 환원 ≈0.52 mAh 에서 전류가 무너진다 — **환원 전하의 상한을 상대극 재고가 정한다**(17호 함정의 in situ 판). 원문은 급감을 "less resistive species" 로의 전환으로 읽는다. OCV 0.61 → 2.11 → 0.20 V.
- **⑥ 축.** Fig. 1 · 2b 는 전부 "V vs Li/Li⁺" 환산 축(+0.6 V) — 원 측정 축(vs In) 그림 0. 하한 2.00 V vs In 은 그림 끝 `[도표]` 2.57–2.62 V ↔ 캡션 "2.7 V".
- ⇒ 계보: … → 창 이탈을 동역학 장애로 명명(63호, 2017-05) · 가정을 명시하고 깨지는 곳을 이름표로 덮음(23호, 2017-06) · **영점과 음극 안정의 인용이 LTO 를 가리킨다(64호, 2017-10)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 65호 (Nam, Oh, Jung, Jung 2018 *JPS*) — **스물여덟 번째 형태: 환산 오프셋 값이 지면에 없다 — 전압 · 컷오프 · EIS 상태 · 흑연 반쪽 0 V 까지 전부 "vs Li/Li⁺" 이고, Li₀.₅In 분말의 근거 번호는 같은 편이 산화물 SE 하이브리드로 인용한 번호다** (22 · 39 · 57호 지목 · 3차 묶음 파일 27)

`raw/papers/nam2018_dry-vs-slurry-mixed-electrodes-binder-gitt-coverage.md`
(*J. Power Sources* **375** (2018) 93, UNIST(Jung) — 41호와 같은 제1 · 교신저자 · 다른 논문; NCM622 복합체 ‖ Li₆PS₅Cl 150 mg ‖ **Li₀.₅In 분말(공칭)**, ∅13 mm PEEK, 370 MPa 동시 압착, 운전 압력 미인쇄; 기준극 0).

- **① 오프셋 값 0.** `0.62` · `0.6 V` · `indium` **0 회** — 반쪽전지 창 3.0–4.3 V vs Li/Li⁺ · EIS 상태 3.7 V vs Li/Li⁺ · 흑연 반쪽(S9) 0–2 V "vs. Li/Li⁺" 전부 환산 축이고 환산값이 없다. 같은 연구실 41호(2018-04 접수)는 "0.62 V (vs. Li/Li+)" 를 Jung 2008 *AFM* 에 달았다 — 이 편(2017-09 접수)은 그 값을 싣지 않는다.
- **② 분말 근거 번호.** `[인쇄]` "Li0·5In (nominal composition) powders for the half-cells [12]" — [12] = Han … Wachsman, Hu 2017 *Nat. Mater.* 16, 572(제목 미인쇄 · 미열람). 같은 편 서론은 [12] 를 "[6,11–15]" · "[12,31–34]"(산화물 SE 하이브리드 전지)로 쓴다 ⇒ `[해석]` 번호 오류 가능성.
- **③ 조성 · 재고.** 공칭 x 0.5 = Li 33 at% — 42호 창(≈1–47 at%) 안에서 시작(조건 (1) 시작점 ✓). 분말 질량 0 ⇒ 충전 뒤 조성 · 조건 (5) 판정 불가(§2-1 M2 0).
- **④ In 면 전류** `[재현]`(1 C ≈175 mA g⁻¹ — GITT 계단 1.75 mAh g⁻¹/펄스): 0.1 C 0.24–0.49 mA cm⁻²(조건 (6) ×2.4–4.9) · GITT 0.6 C 펄스 **1.4–2.9 mA cm⁻²** — 17호가 Li-In 지배를 본 ≥2.8 mA cm⁻² 와 같은 자릿수 ⇒ 60 s 펄스의 ΔE_t 에 상대극 분극이 들어갈 수 있다(이 편 GITT 피복률의 오염 경로 — 3전극 0).
- **⑤ 흑연 반쪽 0 V.** S9 리튬화 "0.0 V vs Li/Li⁺" 컷오프는 Li-In 상대극이면 가정 오프셋 위의 ≈−0.62 V vs Li-In 이다(상대극 미기재).
- **⑥ 조립(§2-1 M1).** SE 선압 펠릿 → 양극 · 반대면 Li₀.₅In **분말** → 370 MPa 동시 압착 — 박이 아니라 21호의 "박의 어느 면이 분리막에 닿나" 물음이 없다(M1 부분 · M3 0).
- ⇒ 계보: … → 영점 0.6 V 의 인용이 LTO 논문(64호, 2017-10) · **오프셋 값 자체가 없고 분말 근거 번호가 어긋난다(65호, 2017-11)** → 같은 연구실이 0.62 V 를 인쇄하고 Li 금속 기준극으로 대조(41호, 2018-07). 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 70호 (Zaghib, Simoneau, Armand, Gauthier 1999 *JPS*) — **스물아홉 번째 형태: 하류가 '1.55 V' 로 인용한 원전에 그 숫자가 없다 — 있는 것은 60–80 °C · 무용매 SPE · C/12 · Li 금속 2전극의 '약 1.5 V' 부하 평탄이고, 같은 편을 'In 0.6 V' 에 단 인용은 내용이 없다** (23호 ref 44 · 64호 [25] · 3차 묶음 파일 32 — 1.55 V 수입 경로 셋 중 첫 열람)

`raw/papers/zaghib1999_lto-negative-electrode-spe-polymer-li-ion.md`
(*J. Power Sources* **81–82** (1999) 300–305, Hydro-Québec IREQ · Univ. de Montréal(Armand); Li 금속(−) ‖ SPE(POE 계 공중합체 + LiTFSI · 무용매) ‖ Li₄Ti₅O₁₂ 50 vol% in SPE(+) · 4 cm² 실험 셀 · **2전극** · 60 또는 80 °C · C/12 · 1.2–2 V; 3전극은 액체(1 M LiPF₆ EC+DEC · 25 °C)에서 확산계수에만 · 기준극 값 0 · ASSB 아님).

- **① 숫자가 없다.** `1.55` **0 회** — `[인쇄]` "It offers a stable operating voltage of **approximately 1.5 V** vs. lithium"(서론 · 인용 번호 없음 — [1–4] 는 앞 문장) · "until the voltage reaches **about 1.5 V**. The cell was cycled between 1.2 and 2 V" · "The ASI at 1.6 and 1.5 V". ⇒ 23호 ref 44 는 이 편의 "≈1.5" 를 "1.55" 로 좁혀 옮겼다(정밀도 · 조건 없이). 18 · 43호의 1.55 는 Colbow 1989 · Ohzuku 1995(이 편 아님 · Colbow 1989 = 이 편 [1] — 공통 뿌리) · 40호의 1.55 는 Costard 2017 — **읽은 범위에서 '1.55' 를 실제로 인쇄한 원전은 아직 0 편**.
- **② 값의 형태 — 부하 셀 전압.** `[도표]` Fig. 4(축 "V vs Li⁺/Li" · 2전극): 방전 평탄 중심 **1.542(20 mAh g⁻¹) → 1.504 V(110)**(−0.42 mV per mAh g⁻¹) · 충전 **1.666 → 1.600** · 차 **0.09–0.13 V** · 두 곡선 중점 ≈**1.56–1.58** · 선 두께 ±0.015 · 온도(60 / 80 °C) 미지정 · 1.2 V 도달 ≈159–162 mAh g⁻¹ · OCP · 휴지 · GITT · 3전극 LTO 전위 · dE/dT **0**. 1.55 와 1.575(40호 두 후보)는 **둘 다 이 이력 띠 안**에 있다 — 이 원전으로는 못 가른다.
- **③ In 은 없다.** `indium` · `InLi` · `In-Li` · `Li-In` **0 회** · `In`(낱말) 2 회 = "In principle" · "In this work" · `0.6` 1 회 = "0.6 µm"(1차 입자) ⇒ **64호 [25] 는 이 편의 내용을 가리키지 않는다** — 스물일곱 번째 형태(64호)의 "영점 0.6 V 의 인용이 LTO 논문을 가리킨다" 가 "내용 없는 인용" 으로 닫힌다. 맞는 원전은 추정하지 않는다.
- **④ "zero-strain" 도 여기서는 전제다.** XRD 는 `[인쇄]` "before intercalation" 한 장(a 8.36 Å — `[재현]` 여섯 봉우리 8.359 ± 0.009 Å) · "minimal dilation (<1%)" 인용 0 · 참고문헌 4 편에 Ohzuku 1995 없음. R-LTO 기준극의 "평탄 · 무변형" 두 성질 모두 이 편이 원전이 아니다.
- **⑤ `[해석]` 옮길 때 붙어야 할 조건 다섯** — (1) 값의 층위: 부하 셀 전압 ↔ OCP(Li 분극 + SPE IR 포함) (2) 온도: 60/80 → 25 °C 의 dE/dT 0 (3) 조성 창: 평탄 Q ≈15–140 mAh g⁻¹(x ≈0.26–2.4 of 3)에서 부하 아래 −0.04 V 기울기 · 끝에서 0.3–0.4 V 이탈 (4) 계면: LTO | SPE 60–80 °C ↔ LTO | 황화물 25 °C (5) 상대극: 2전극 ⇒ 이 편으로는 **"≈1.5 ± 0.05 V(부하 · 60–80 °C · SPE · vs Li 2전극)"** 이상으로 좁힐 수 없다. 처방 **P6** 의 "인용 2 건 + 순환 논증" 중 인용 하나가 원전에서 숫자 없이 끝났다.
- **⑥ 사이클 어휘.** `[도표]` ASI(60 °C · 1.5/1.6 V) ≈95–100 → 270–292 Ω cm²(1490 사이클 · ×3) · 용량 −44 % · Effic. Ah ≈101 % ↔ `[인쇄]` "very stable" · "long life" · "exceptional stability" — 원전의 결론 어휘는 그림으로 다시 읽어야 한다.
- ⇒ 계보: … → 영점 0.6 V 의 인용이 LTO 논문(64호, 2017-10) · 오프셋 값 자체가 없음(65호, 2017-11) · **하류가 1.55 V 로 단 원전에 그 숫자가 없고 In 도 없다(70호 — 1999, 계보에서 가장 이르다)**. 칸 이동 없음(Q5): 전위 측정은 2전극 부하 곡선뿐 · 기준극 0.

### ★★ `assb` 71호 (Jung, Oh, Nam, Park 2015 *Isr. J. Chem.*) — **서른 번째 형태: 종설이 영점을 한 지면에 두 값으로 싣는다 — 본문은 재인용 0.62 V(0<x<1 · Takada 1996 + Jung 2008), 옮겨 실은 이중 축 그림 두 장은 0.600 V — 그리고 같은 지면의 '0.6 V' 는 LGPS 환원 개시 전위다** (23호 ref 16 · 41호 ref 9 · 3차 묶음 파일 33 — In 가지 인용 사슬의 2015 마디)

`raw/papers/jung2015_sulfide-assb-bulk-type-issues-challenges-review.md`
(*Isr. J. Chem.* **55** (2015) 472–485, UNIST(Jung) · SNU; **종설 · 1차 측정 0** — 셀 · 기준극 없음; In 영점은 본문 한 문장 + 옮겨 실은 그림).

- **① 값은 재인용이다.** `[인쇄]` "Li-In alloy provides an excess lithium source, a flat voltage plateau at **0.62 V (vs. Li/Li+) for the range of 0<x<1 in LixIn**, and fast charge transfer kinetics.**[42b,62]**" — [42b] = **Takada · Aotani · Iwamoto · Kondo 1996 *SSI* 86, 877**(20 · 42 · 62 · 63호에 이어 **지목 5 회째** · 권 표기 "86") · [62] = **Jung · Lee · Kim · Kwon · Oh 2008 *AFM* 18, 3010**(= 41호 ref 33). 온도 · 전해질 · 측정법 · 평탄 폭 0. 역할 이름 "counter/reference electrode".
  ↳ **2026-11-17 (108호)**: [42b] Takada 1996 은 0.62 를 그림으로만 남겼고 평탄 끝은 x ≈0.9 다 · 'excess lithium source' · 'fast charge transfer kinetics' 는 그 지면에 0(그림 5 음 · 양 평탄 차 ≈0.11–0.21 V at 27 µA cm⁻² — Ag 선 기준 · 미교정) — [62] Jung 2008(미열람)에 그 두 전제가 있는지는 확인하지 않았다.
- **② 두 Jung 경로가 하나로 합쳐진다.** 41호 절 ① 의 "In 가지의 0.6/0.62 V 는 두 경로로 Jung 연구실에 닿는다" 는 → **Jung 2008 한 뿌리**(이 편은 Takada 1996 을 같이 단다). 23호 "0.6 V"(ref 16 = 이 편)는 이 편을 거쳐 같은 두 뿌리에 닿는다 — **읽은 범위에서 2019 년 이전 ASSB 편이 In 영점에 단 인용은 Takada 1996 · Jung 2008(2026-09-28 에는 둘 다 미열람 — Takada 1996 은 2026-11-17 에 108호로 열람)로 수렴**(예외 64호 [25] — 내용 없음; 인용 없이 쓴 4 · 5 · 44 · 65호와 측정 · 판독 편은 별도).
- **③ 한 지면에 두 관례.** 옮겨 실은 이중 축 그림: Fig. 8b([5a] Sakuda 2010 · LiCoO₂/Li₂S·P₂S₅/In · −30 °C) · Fig. 9c([14a] Nagao 2012 · Li₂S · 25 °C) — 왼쪽 "vs. Li-In" · 오른쪽 "vs. Li". `[재현]`(원본 래스터 · 눈금 선형 적합 · 1 px = 8.7 · 10.4 mV) 오프셋 **0.600 ± 0.001 · 0.600 ± 0.005 V** ↔ 본문 0.62. 20 mV = ① 평탄 폭 ±10 mV 의 두 배. `[재현]` 표 2 [14a] 전압 창 "0.6–3.6 V vs Li/Li⁺" = 0–3.0 V vs Li-In + 0.600 — 이 편이 모은 표에도 0.600 관례가 들어 있다. 온도(−30 · 25 °C)가 다른 두 그림에 같은 상수 — dE/dT 0.
- **④ "0.6 V" 는 In 이 아니라 LGPS 다.** `[인쇄]` "the structure of LGPS is altered even at 0.6 V (vs. Li/Li+) … significant degradation in the performance of TiS2/LGPS/Li-In solid-state batteries.[35]" — `[재현]` 두 관례로 Li-In 대비 **0.00 / −0.02 V = 상대극 자신의 전위**. `[도표]` Fig. 4a(Ti/LGPS/LiIn CV, "V vs. Li/Li⁺" 환산 축 — 오프셋 미서술) 환원 전류는 0.60–0.62 V 에서 +3.5 … −6.0 µA cm⁻²(두 주사 겹침) · 0.2 V −18 … −26 · ≈0 V ≈−190. `[해석]` LGPS | Li-In 셀(40 · 62 · 63호)의 상대극 계면은 이 편이 인쇄한 LGPS 변화 전위에 앉는다 — 상대극 쪽 SE 환원(진짜 `LLI` · 상대극 임피던스 ↑)이 영점과 같은 전위에서 시작한다(원전 [35] 미열람 · 판정 아님).
- **⑤ 암묵 환산 한 줄.** `[인쇄]` "intrinsically low oxidation onset potential (~3 V vs. Li/Li+) … as confirmed by the abnormal sloping plateau starting at ~2.3–2.4 V (vs. LiIn), shown in Figure 6a" — `[재현]` +0.62 → 2.92–3.02 · +0.600 → 2.90–3.00 V. 원 그림(Fig. 6a ← [42h])은 축 "Cell Voltage / V"(캡션 "LiCoO₂/SE/In") · `[도표]` 첫 충전 Q≈0 **≈0.4 V 에서 시작** → Q 1.2 mAh g⁻¹ 2.28–2.38 V. ⇒ 23호 여덟 번째 형태의 "조립 직후 상대극은 짝이 없다" 자리를 이 편은 영점 그대로 환산했다.
- **⑥ 평탄 전제 셋의 인쇄 원형.** 과잉 Li(조건 (5)) · 창 안 평탄 "0<x<1"(조건 (1) — 42호 측정 x ≈0.01–0.89 · 무 Li 조립은 x 0 출발) · "fast charge transfer kinetics"(조건 (3)(6) — 17호 ≥1 C 상대극 지배 · 21호 9 초). 이 페이지의 조건 목록은 이 문장의 세 전제가 각각 언제 깨지는지의 기록이다.
- ⇒ 계보: … → 하류가 1.55 V 로 단 원전에 숫자 없음(70호 — 1999) · **In 영점을 재인용으로 싣고 옮긴 그림 축은 0.600 인 종설(71호 — 2015-01 온라인, 23 · 62 · 63 · 64 · 65 · 41호보다 앞)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 73호 (Minnmann, Quillman, Burkhardt, Richter, Janek 2021 *JES*) — **서른한 번째 형태: 영점은 42호(액체셀 측정 원전)를 단 0.62 V 한 값이고, 상대극 몫은 "같은 음극이면 같은 전류밀도에서 상쇄된다" 는 가정으로 뺀다 — 박 치수로 센 초기 조성은 인쇄 "x ≈0.3" 과 다르다** (24 · 50 · 56호 지목 · 3차 묶음 파일 35 — 차단 셀 + TLM 방법 편)

`raw/papers/minnmann2021_charge-transport-bottlenecks-tlm-ncm622-lpscl.md`
(*J. Electrochem. Soc.* **168** (2021) 040537, JLU Giessen(Janek); 무탄소 NCM-622 \| Li₆PS₅Cl 반쪽 셀 · In/(InLi)ₓ 음극 · 25 °C · ≈40 MPa · 2전극 · 기준극 0 · 전압 창 미인쇄 · SI 미수령).

- **① 영점 — 측정 원전 인용 한 값.** `[인쇄]` In/(InLi)ₓ 음극 "to provide a stable anode potential of **0.62 V vs Li+/Li**.37" — ref 37 = **42호**(Santhosha 2019 · 액체셀 적정 원전 · 평탄 창 ≈1–47 at%). 0.600 관례 · 온도 · 창 서술 0. `reference` **0 회** — In/(InLi)ₓ 는 "lithium reservoirs"(전자 차단 EIS 셀 — "Because this electrolyte is not stable against lithium metal … to avoid low-frequency polarization") · "anode"(반쪽 셀)로만 불린다.
- **② 상대극 상쇄 가정이 인쇄된다.** `[인쇄]` "As the anode is the same in all full cell tests, differences in the kinetic limitations observed in cell tests at similar current densities must correspond to kinetic limitations originating from the cathode" — 조성 계열의 율 · 전류밀도 차를 전부 양극에 돌리는 전제. `[해석]` 17호(≥1 C 상대극 지배) · 21호의 조건에서는 같은 전류밀도라도 상대극 분극이 조성 계열 사이에서 같다는 보장이 없다(측정 0) — 이 편의 1 C 면적 전류는 `[재현]` 1.83–2.63 mA cm⁻² 로 조성마다 다르고, Fig. 5 는 그래서 전류밀도 축으로 다시 그렸다.
- **③ 초기 조성.** `[인쇄]` "In/(InLi)x alloys (x ≈0.3), prepared by pressing together indium foil (100 μm thickness, 9 mm diameter …) and lithium foil (120 μm thickness, 6 mm diameter)" — `[재현]` 박 치수로 In 0.405 · Li 0.261 mmol ⇒ **Li/In 0.64 · x_Li 0.39** — "x" 정의 미인쇄 · 어느 정의로도 0.3 이 안 나온다(D12). 반쪽 셀 음극도 같은 Li/In 0.64 로 보면 `[재현]` 충전 뒤 x_Li 상한(200 mAh g⁻¹ 전량 가정) 0.437 · 0.444 · 0.455(60 · 70 · 86 wt%) — 42호 창(≈1–47 at%) 안 · 윗끝 가까이.
- **④ EIS 셀의 In 계면은 대칭셀로 "considered".** `[인쇄]` "Impedance contributions originating from the In/(InLi)x-LPSCl interfaces are considered based on impedance measurements in symmetric cells (In/(InLi)x ∣LPSCl ∣In/(InLi)x) as illustrated in Fig. S3" — 빼기 · 고정 · 초깃값 중 어느 방식인지 미인쇄(SI 미수령). `[재현]` 42 vol% 특성점에서 역산하면 `2R_In` ≈40 Ω(우리 값).
- ⇒ 계보: … → In 영점을 재인용으로 싣고 옮긴 그림 축은 0.600 인 종설(71호 — 2015) · **같은 연구망이 42호 측정 원전을 단 0.62 V 단일 표기 · 상대극 상쇄 가정 인쇄(73호 — 2021)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 84호 (Orue Mendizabal, Cheddadi, Tron, Beutl, López-Aranguren 2023 *ACS Appl. Energy Mater.*) — **서른두 번째 형태: 기준극 대신 구성 교체 — 영점은 42호를 단 0.62 V 한 값이고, Li\|SE\|In 전위를 그 값으로 정규화하며, In 완전지 전압은 "vs Li/Li⁺" 축에 환산식 없이 실린다** (25호 ref 23 지목 · 3차 묶음 파일 46)

`raw/papers/oruemendizabal2023_multiconfiguration-geis-drt-nmc622-lpscl-li-interfaces.md`
(*ACS Appl. Energy Mater.* **6** (2023) 11030, CIC energiGUNE + AIT; NMC622 \| Li₆PS₅Cl · Li 박 200 µm ↔ In 박 100 µm 두 상대극 · 네 구성(Li\|Li · Li\|In · NMC\|Li · NMC\|In) · 2전극 · 기준극 0 · 운전 압력 · 온도 미인쇄).

- **① 영점 — 측정 원전 인용 한 값.** `[인쇄]` "with respect to the Li−In/Li+ potential (0.62 V)" · "(0.62 V vs Li/Li+).54" — ref 54 = **42호**(Santhosha 2019 · 액체셀 적정 원전). 73호와 같은 형식(42호를 단 0.62 V 단일 표기). `reference electrode` 본문 **0 회**.
- **② 상대극 몫은 기준극이 아니라 구성 교체로.** 대칭 · 비대칭 셀(Li\|SE\|Li · Li\|SE\|In) 기준선을 빼고, 상대극만 바꾼 두 완전지(NMC\|SE\|Li ↔ NMC\|SE\|In)의 용량 감쇠를 대조한다 — `[도표·화소]` −12.1 % ↔ −12.1 %(셀 하나씩 · C/20). ⚠ 셀 4(NMC\|SE\|In) EIS 0 — 교체 대조는 용량 축만.
- **③ 환산 미인쇄.** 그림 1b 가 NMC\|SE\|Li(실선)와 NMC\|SE\|In(점선)을 **"Potential (V) vs Li/Li⁺" 한 축**에 겹친다 — In 셀의 +0.62 V 환산 여부 미인쇄(84호 D15) · 실험 절 "2.7−4.2 V vs Li/Li+" 가 두 완전지 공통.
- **④ In 쪽 평탄이 깨지는 모습이 지면에 있다.** Li\|SE\|In(셀 2)은 사전 합금 `[인쇄]` "∼0.16 mAh·cm−2" 뿐이고, 탈리튬 끝에 전위가 급등한다(`[도표·화소]` 그림 3a ≈1.97 V 까지 · 탈리튬 스텝이 사이클마다 짧아진다). 저자 기구는 탈리튬 때 LiIn 이 In 층 뒤에 고립(그림 3f · 인용 [55]). `[해석]` 이 페이지의 평탄 조건 "분리막 쪽 LiIn 이 고갈되지 않는다" 가 깨지는 모습이다. 완전지 In 은 `[재현]` 첫 사이클 뒤 ≈0.66 mAh cm⁻² 여유(셀 2 의 ×4)라 같은 조건에 들지 않는다.
- `[도표·화소]` 1st ±전류 중점 ≈+0.003–0.006 V(0.62 기준 · 리튬화 −0.033 ↔ 탈리튬 앞 +0.038–0.044) — Li 쪽 스트리핑 ↔ 도금 비대칭이 섞여 **영점 측정이 아니다**.
- ⇒ 계보: … → 42호 측정 원전을 단 0.62 V 단일 표기 · 상대극 상쇄 가정 인쇄(73호 — 2021) · **같은 0.62 V 로 In 셀 전위를 정규화하고, 상대극 몫을 구성 교체로 떼며, In 완전지를 Li 축에 환산식 없이 싣는 편(84호 — 2023)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 86호 (Kim J.T., Shin, Kim A.-Y., Oh, Kim H., Yu, Kim H., Chung, Kim J., Sun Y.-K., Jung H.-G. 2023 *J. Mater. Chem. A*) — **서른세 번째 형태: Li₀.₅In 분말 상대극(100 mg · 190 MPa · 출처 0) · 전압 전부 "vs Li⁺/Li–In" · 환산값 0 — 그리고 "액체셀의 92.7 %" 비교가 창(3.0–4.3 V vs Li ↔ 2.0–3.6 V vs Li–In)과 기준이 다른 두 셀 사이에서 이뤄진다** (25호 ref 17 지목 · 3차 묶음 파일 48)

`raw/papers/kim2023_argyrodite-coated-ncm-normal-pressure-assb.md`
(*J. Mater. Chem. A* **11** (2023) 20549, KIST + 한양대; NCM523(LPSCl 코팅) \| Li₆PS₅Cl 150 mg \| Li₀.₅In 분말 100 mg · ∅15 mm · 2032 코인 · 2전극 · 기준극 0 · 30 °C).

- **① 영점 — 0 회.** `0.62` · `0.6 V` 0 · "vs. Li⁺/Li–In" 축(그림 4a · d · f · S11 · S13) · 환산식 0 · 65호(같은 나라 다른 연구실 · Li₀.₅In 분말 · 전부 "vs Li/Li⁺")와 **반대 표기 관례**.
- **② 창의 대조.** 액체셀(S1 · "vs Li⁺/Li" · `[도표]` 3.0–4.3 V · 방전 ≈161) ↔ ASSB 2.0–3.6 V vs Li–In(0.62 규약이면 2.62–4.22 · 0.600 이면 2.60–4.20 V vs Li) → `[인쇄]` "92.7% of the capacity attained when using a liquid electrolyte" 는 아래 컷오프가 0.38 V · 위가 0.08 V 다른 두 창의 비 · 액체 조건(전해질 · 율) 미인쇄.
- **③ 재고 · 조성.** `[재현]` Li₀.₅In 100 mg = In 0.845 mmol · Li 11.3 mAh · 첫 충전 4.24 mAh 로 x 0.50 → 0.69(In + LiIn 2상 창 안 — 평탄 조건 "분리막 쪽 LiIn 고갈 없음" 충족) · 재고 ×2.7 → LLI 가 용량에 안 찍히는 셀.
- **④ 상대극 몫.** 2전극 EIS 의 Ra(저자 "between the anode and solid electrolyte") `[도표]` 0.5 → 28 Ω(bare) · 1.5 → 8 Ω(LP2) — 배정 방법 0 · 작다.
- ⇒ 계보: … → 구성 교체(84호 — 2023) → **Li₀.₅In 분말 · 환산 0 · 액체 대조 창 불일치 · 65호 관례의 반대 축(86호 — 2023)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 90호 (Truong, Whang, Huang J., Sandoval, Zeier 2025 *J. Mater. Chem. A*) — **서른네 번째 형태: 조성 · 조립 방향 · 환산을 전부 인쇄한다 — In 50 mg + Li 1.2 mg = 28.42 at% · "In 이 SE 쪽 · Li 박은 집전체 쪽"(21호 InLi-(In) 형) · 컷오프 다섯을 Li⁺/Li 로 +0.62 V 환산 인쇄 — 그 0.62 의 출처 인용 0 · 기준극 0** (2026-10-02 사용자 공급 · 원장 밖)

`raw/papers/truong2025_calendar-vs-cycle-aging-protocols-drt-assb.md`
(*J. Mater. Chem. A* **13** (2025) 17261, Univ. Münster + FZ Jülich IMD-4(Zeier); NCM83 : Li₆PS₅Cl 7 : 3 \| Li₆PS₅Cl \| In/InLi 반쪽 · ∅1 cm · 알루미늄 틀 · 토크 10 Nm("~50 MPa") · 25 °C · 2전극 · 기준극 0).

- **① 영점 — 환산을 인쇄하되 출처가 없다.** `[인쇄]` "3.7 V, 3.8 V, 3.9 V, 4.0 V, and 4.1 V vs. In/InLi, which correspond to 4.32 V, 4.42 V, 4.52 V, 4.62, and 4.72 V vs. Li+/Li, respectively" — 오프셋 0.62 V · 인용 0(42호 등 측정 원전 0) · "4.62" 단위 누락. 형성 · RPT 창 2.0–3.7 V(`[재현]` 2.62–4.32 V vs Li). 73 · 84호(42호를 단 0.62)와 같은 값에서 인용이 빠진 형태이고, 축 · 열 이름은 본문 "In/InLi" ↔ S2 · 자료 "In/LiIn" 으로 갈린다(90호 D11).
- **② 조성 · 재고 · 조립 방향 — 전부 인쇄.** `[인쇄]` ESI In/InLi 51.2 mg("≈28.42 at% Li" — In 박 50 mg(∅9 mm) + Li 1.2 mg) · "the In foil was in contact with the solid electrolyte while the Li foil was in contact with the current collector" — `[재현]` Li 0.1729 · In 0.4355 mmol → **28.42 at% ✅** · 양극 이론 1.40 mAh 를 다 받아도 **34.08 at%**(LiIn 까지 여유 7.04 mAh) ⇒ 42호 평탄 창(≈1–47 at%) 안 · 이완 OCV 0.622–0.625 V 띠(1–40 at%) 안 — 단 42호 값은 **액체 3전극(DOL/DME) · 실온 · 0.5 h 이완 · 전기화학 리튬화 박**의 값이다. `[재현·외부 값]` 조성 기준으로 0.62 는 ±≈5 mV 안에서 정합하고, 고체 · 압착 박 · "~50 MPa" 로 옮겨 오는지는 이 편이 재지 않았다.
- **③ 원천 역할 — 미검사.** 조립 방향 = 21호(Sedlmeier 2023)의 **InLi-(In) 형** — 21호는 이 방향이 개방회로 0.62 V 는 지키지만 0.2 mA cm⁻² 탈리튬에서 0.39 ± 0.21 µAh cm⁻² 만 내놓았다고 인쇄했다(파우치 20 MPa · 다른 SE). 이 편의 방전 전류는 In 면 기준 `[재현]` 0.22 mA cm⁻²(0.1C) · 2.2 mA cm⁻²(1C). 공칭 재고 ×3.31(4.63 ↔ 1.40 mAh) — 뒷면 Li 가 접근 가능하면 LLI 는 용량에 안 보이고, 아니면 보인다 ⇒ 처방 P12(원천 역할 펄스 검사) 0 · 카드 Q7 판정 불가.
- **④ 64호와 같은 축** (`[해석]`). 64호 상한 3.4 · 3.7 · 4.0 · 4.4 V vs In(무 Li In 박 · 오프셋 0.6) = 4.0 · 4.3 · 4.6 · 5.0 V vs Li ↔ 이 편 4.32–4.72 V(오프셋 0.62) — 이 편 3.7 V ≈ 64호 3.7 V vs In(4.3 V vs Li) · 이 편 4.0 · 4.1 V ≈ 64호 4.6 V 근처. 같은 연구망(Zeier 공저)의 두 편이 "3.7 V vs In" 을 Li 축에서 0.6 ↔ 0.62 로 20 mV 다르게 환산 인쇄한다(64호는 무 Li In · 이 편은 28 at% InLi — 조성이 다르다).
- ⇒ 계보: … → Li₀.₅In 분말 · 환산 0(86호 — 2023) → **박 조성 · 조립 방향 · 환산 오프셋까지 인쇄하고 그 오프셋의 출처만 비운 편(90호 — 2025)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0 · 원천 역할 검사 0.

### ★ `assb` 97호 (Koerver, Zhang W., de Biasi, Schweidler, Kondrakov, Kolling, Brezesinski, Hartmann, Zeier, Janek 2018 *Energy Environ. Sci.*) — **서른다섯 번째 형태: In/InLi 상대극 기준 전위의 '압력 계수' 를 잰다 — 0.122 mV MPa⁻¹(In ‖ LTO · LTO 무변형 가정 · 25 °C · 셀 하나 · ≈49–235 MPa 오름 램프) = V̄′(Li, In/InLi) 11.81 cm³ mol⁻¹ ↔ 결정학 7.89(×1.5) — 영점 "0.6 V" 는 [113, 114](70 · 71호)를 단 가정 그대로** (2026-10-02)

`raw/papers/koerver2018_chemo-mechanical-expansion-molar-volume-ocv-pressure-stress.md`
(*Energy Environ. Sci.* **11** (2018) 2142, JLU Giessen + KIT BELLA + BASF; InLi \| LGPS \| LTO/LGPS · InLi \| LGPS \| LCO/LGPS(OCV–압력) · ∅6 mm In 박 · hot-press(Busche 2016 장치) · 2전극 · 기준극 0).

- **① 압력 계수 — 처음으로 잰 값.** `[인쇄]` 표 S1 "1.22 E-5 V/10⁵ Pa · 0.122 mV/MPa" · 식 (6)–(7) LTO 무변형 가정(V̄m(Li, LTO) ≈0 — Ohzuku 1995 · Ferg 1994) 아래 In ‖ LTO 기울기 전부를 In/InLi 몫으로 → V̄′ 11.81 · "higher than the value of +7.89 … by about +50%" — Li-In 상대극 영점이 **스택 압력의 함수**라는 것을 보인 계보 첫 편(두 상 평탄의 '반응 부피' 항).
- **② 크기 — 평탄 폭(±10 mV)과 같은 자릿수.** `[재현]` 운전 60–65 MPa 면 상압 대비 **+7.3–7.9 mV** · 압력 설정 20 MPa 차 **2.4 mV** · 결정학 값(7.89)이면 4.9–5.3 · 1.6 mV — 71호 두 영점 관례 차(0.62 ↔ 0.600 = 20 mV)의 ≈1/3 · 아래 평탄 조건의 ±10 mV 와 같은 자릿수 ⇒ **평탄 조건에 "압력 기준(측정 압력 · 운전 압력)" 칸이 붙을 자리**(결정은 사용자 몫 — §3-b (오)(초) 근거 약).
- **③ 영점 — 가정 그대로.** `[인쇄]` 음극 전위 가정 "0.6 V … indium foil, 1.55 V … lithium titanate and 0.10 V … graphite"[113, 114] — 23 · 64호와 같은 문장의 셋째 판 · [113] = 70호(In 0 회 · "1.55" 0 회) · [114] = 71호(0.62 / 0.600 · "1.55" 0 회) — 영점 출처 0 그대로((보)(소)).
- **④ 층위 단서.** 셀 하나 · 오름 램프만(내림 · 이력 0) · LTO 무변형 가정 위의 귀속(LTO 몫이 0 이 아니면 In 몫이 바뀐다) · 저자 인정 비이상(단축 하중 · LGPS 산화 Li 흡수 · 소성 · 공극) · 초록 "1 mV/100 MPa" 는 이 측정의 ≈1/12(97호 D1).
- ⇒ 계보: … → 박 조성 · 조립 방향 · 환산 오프셋까지 인쇄(90호 — 2025) / **영점의 압력 의존을 잰 편(97호 — 2018 · 계보상 앞선 편)**. 칸 이동 없음(Q5): 영점 측정 0 · 기준극 0 · 압력 계수는 셀 하나.

### ★ `assb` 104호 (Ansah, Shin, Lee J.-S., Cho 2021 *Electron. Mater. Lett.*) — **서른여섯 번째 형태: 모형이 In/InLi 상대극을 '무한 원천 · 전위 0' 으로 두고 Li 기준 OCP 로 '셀 전압' 을 계산한 뒤 InLi 셀 실험과 비교한다 — 환산(0.62 · 0.600) 인쇄 0 · 비교 지표(Pearson R²)는 상수 이동에 불변** (2026-10-03)

`raw/papers/ansah2021_assb-fem-parametric-sweep-thickness-diffusivity.md`
(*Electron. Mater. Lett.* **17** (2021) 532, Hanbat National Univ. + Deep Solution Inc + Chonnam National Univ.; 1D FEM InLi \| Li₆PS₅Cl 700 µm \| LiCoO₂ 200 µm(COMSOL 5.4) · 실험 곡선 = 서울대 화학과 Lim 연구실 제공 미출판 자료(사사) · 2전극 · 기준극 0 · 4차 묶음 파일 64).

- **① 영점 — 모형에 없다.** `[인쇄]` 식 (1) InLi → In + Li⁺ + e⁻([31] = 42호 — 반응식의 출처로만) · "The anode served as an infinite source of the lithium-ions, therefore the boundary condition mainly affects the interface and the cathode" — 음극 전위 · 과전압 항 0. `[재현]` 식 (10)(= 99호 식 (22) = Fabre 유리함수 계수) θ 0.5 4.2908 · 1.0 3.310 V(단조) · 모형 시작 4.02 V = θ 0.665 ⇒ 모형 '셀 전압' = **Li⁺/Li 기준 양극 전위 + 과전압**(음극 0 V). 42호의 0.62 V 평탄은 지면 0.
- **② 실험 축 — 기준 미인쇄.** `[도표]` 그림 2 실험 점은 ≈4.05 V 에서 시작해 2.5 V 로 끝난다 — `[해석]` InLi 기준 4.05 V 면 Li 기준 4.67 V(LiCoO₂ 과충전 영역)라 **Li 기준으로 환산해 그린 값으로 읽히고**(2.5 V 차단 = InLi 1.88 V), 환산 값(0.62 · 0.600) · 방법 · 축 이름의 기준 표기는 지면 0. 그 밖의 셀 조건(InLi 조성 · 재고 · 압력 · 조립 방향)도 0.
- **③ 지표가 이 축을 못 본다.** `[재현·대수]` 검증 지표 "average R-squared (Pearson correlation) value, 0.96" — Pearson 상관은 각 변수의 아핀 변환(y → a·y + b, a > 0)에 불변이라 **0.62 V 를 더하든 빼든 0.96 은 그대로**다. 기준 환산이 맞았는지는 지표로도 확인되지 않는다.
- ⇒ 계보: … → 영점의 압력 의존을 잰 편(97호 — 2018) / **모형이 상대극 전위를 0 으로 두고 InLi 셀과 비교하면서 환산을 적지 않고, 그 비교의 지표가 상수 이동에 불변인 편(104호 — 2021)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0 · 상대극 평탄 · 조성 0.

### ★ `assb` 107호 (Ruess, Schweidler, Hemmelmann, Conforto, Bielefeld, Weber, Sann, Elm, Janek 2020 *J. Electrochem. Soc.*) — **서른일곱 번째 형태: 공칭 조성 계산(62호 형태)의 같은 연구망 반복 + 0.600 V 상수 환산 — 그리고 그 상수가 액체(Li) ↔ 고체(In/InLi + 0.6) '같은 전위' 대조의 축을 정한다** (2026-11-17 · 5차 묶음 #3)

`raw/papers/ruess2020_ncm-cracking-kinetics-liquid-vs-solid-electrolyte.md`
(NCM811 : Li₆PS₅Cl 70 : 30 무탄소 12 mg ‖ LPSCl 60 mg ‖ In 100 µm × ∅9 mm + Li 100 µm × ∅6 mm · ∅10 mm · 380 MPa 제조 · ≈70 MPa 운전 · 2전극 · 음극 = 기준).

- **① 창 안임을 조성 계산으로**: `[인쇄]` "The composition of the In/InLi alloy is calculated to be In0.67Li0.33 or In0.57Li0.43 in case of fully lithiated or de-lithiated NCM … within the two-phase region of In and InLi with a constant potential of around 0.6 V vs Li+/Li.54"(= 42호). `[재현·외부 값]` 박 치수로 In0.65Li0.35 → In0.57Li0.43 ✅(42호 창 ≈1–47 at% 안). 전위 측정 0.
- **② 영점 0.600 V 상수**: `[인쇄]` "4.3 V vs Li+/Li (3.7 V vs In/InLi)" · "2.6 V vs Li+/Li (2.0 V vs In/InLi)" — ASSB 의 모든 'vs Li+/Li' 축(그림 4 · 7 · 8 · SI-2–SI-4)이 이 상수 위. 같은 연구망 38호(2021)는 0.62 V — 영점이 2020 ↔ 2021 에 20 mV 다르다.
- **③ 같은 전위 대조의 민감도**: `[재현]` 3.6–3.8 V 에서 20 mV 는 겉보기 D ×2.0–2.3 — 이 편의 액체 ↔ 고체 비교(균열 시작 3.75–3.80 V)가 영점 선택에 걸린다.
- **④ 표류**: SI-1 의 f(V,t)(±I 이완 합 — 2f = 1.6 mV d⁻¹ · ≈3.9 V · 100 h)는 양극 자가방전과 In/InLi 영점 표류의 **합의 상한**(분리 0) · 음극 계면 임피던스 "would be expected at around 1 Hz" — 안 보임.
- ⇒ 계보: … → 모형이 상대극 전위를 0 으로 둔 편(104호 — 2021) / **같은 연구망이 공칭 조성 계산 + 0.600 V 상수로 액체(Li) ↔ 고체(In/InLi) '같은 전위' 를 대조한 편(107호 — 2020 · 영점 인용 42호)**. 칸 이동 없음(Q5): 전위 측정 0 · 영점 인용 · 상수 환산.

### ★★★ `assb` 108호 (Takada, Aotani, Iwamoto, Kondo 1996 *Solid State Ionics*) — **서른여덟 번째 형태: 측정 원전이 숫자를 문장에 남기지 않았다 — 고체(Li₃PO₄–Li₂S–SiS₂ 유리) 셀 In 박 \| Li 박 개회로 적정은 그림 하나 · 같은 지면 3전극 기준극(Ag 선)은 Li 대비 전위가 없다 · 완전지는 환산 0** (2026-11-17 · 5차 묶음 #4 · 20 · 42 · 62 · 63 · 71호 지목 · 계보에서 가장 이른 편, 1996)

`raw/papers/takada1996_oxysulfide-glass-solid-state-lithium-battery.md`
(*Solid State Ionics* **86–88** (1996) 877, Matsushita Battery Industrial 기술연구소; 0.01 Li₃PO₄–0.63 Li₂S–0.36 SiS₂ 유리 분말 펠릿 ∅10 mm · In 박 24 mg \| SE \| Li 박(2전극 · 개회로 적정) · In 박 17 mg WE · Ag 선 RE · In 박 + Li 조각 CE(3전극) · In 박 ≈70 mg \| SE \| LiCoO₂ : SE 2 : 3(완전지) · 압력 · 전기화학 온도 미인쇄).

- **① 영점 — 측정은 있고 숫자는 없다.** `[인쇄]` "The In electrode was reduced to form In-Lix, by intermittent current pulses of 50 µA for 4 h. The potential of the In-Lix was determined as the open circuit voltage of the cell after a 2-h rest period." · 영역 "x ≤ 1, 1 ≤ x ≤ 1.5 and x ≥ 1.5"([9] Thümmel · Klemm 1970 열분석과 일치) · "0 ≤ x ≤ 0.9 … almost constant". 전위로서의 '0.6' · '0.62' · 'vs. Li/Li⁺' · 'two-phase' · 'LiIn' **0 회** · 전위에 단 인용 0.
- **② ★★★★ 고체 셀 조성 창.** `[도표·화소]`(300 dpi 스캔 · 1 px ≈1.3 mV · 눈금 잔차 ≤1.8 mV): **0.6256(4.8 at%) → 0.6250(28.6) → 0.6233(33–39) → 0.6215(42.9) → 0.6197(44.4) → 0.6161 V(45.9)** · 끝 ≈47–47.5 at%(x 0.88–0.90) · InLi 단상 0.585 → 0.476 → 0.356 V(47.5 → 49 at%) · 0.357–0.347 V(49–52) · 0.34 → 0.12 V 기울기(52–61) · 0.11 → 0.07 V(61–69) · 끝 0.043 V(70 at%) · 첫 점(≈3.4 at%)부터 평탄. ⇒ 42호 액체 원전(0.625 → 0.610 · 끝 47 · 단상 0.61 → 0.35)과 **수 mV · 1 at% 안** · 처짐 ≈9 mV(2 h 이완) ↔ ≈15 mV(0.5 h) — 42호 ② 의 '0.5 h 이완 잔여분' 해석과 같은 방향(이완이 긴 쪽이 작다 — `[해석]` · 판독 대 판독 · 셀 · 전해질 · 온도가 다르다). 52 at% 위에서는 갈린다(42호 In₂Li₃ 0.122 평탄 · 60 at% 정지).
- **③ 3전극 기준극 — 읽은 범위에서 가장 이른 ASSB 매립 기준극(1996) · 교정 0.** `[인쇄]` "A silver wire was embedded in the solid electrolyte layer as a reference electrode" — Ag 선 전위 · 위치 · 리튬화 미인쇄 · 축 'Voltage / V'. `[도표·화소]` 음극(리튬화) ≈0.57–0.62 · 양극(탈리튬) ≈0.72–0.78 V · 중점 ≈0.65–0.70(그림 4 개회로 0.62 와 같은 축이 아니다).
- **④ 하류가 옮긴 것.** 20호 [20] '~0.62 V … 0 < x ≤ 1.0' · 42호 [18] 'about 0.6 V … wide stoichiometry range' · 62호 [33] '0.62 V … In-rich region'(이 편 그림 4 캡션을 정확히 가리킴) · 63호 [33] 'about 0.6 V' · 71호 [42b] '0.62 V … 0<x<1' — 값은 전부 그림 4 와 맞고(0.616–0.626), 조건(고체 유리 · Li 박 2전극 · 2 h 이완 · 무 Li 박 · 온도 미인쇄 · n = 1)은 전부 빠졌다. **'≤ 1.0' · '0<x<1' 의 상한은 이 편 그림에서 서지 않는다**(x 1.0 개회로 ≈0.356 V). 63호 LF 배정 인용 ❌(이 편에 In \| SE 임피던스 0).
- **⑤ 상대극 · 기준으로 고른 것이 아니다.** `[인쇄]` "lithium alloys have higher capacities than intercalation materials, with less possibility of dendritic formation" — 음극 재료 · 180 mAh/g. 완전지 · 코인 In 은 무 Li 박(첫 충전 ≈4.48 mAh = `[재현·가정]` x ≈0.27) · 첫 사이클 효율 ≈61.5 %(`[도표·화소]` — 본문 0) · 결손 위치가 방전 끝 In 조성(평탄 안 x ≈0.11 ↔ Li-poor 가지 x ≈0)을 정하는데 지면으로 못 가른다.
- ⇒ 계보: (시점 순 맨 앞) **숫자 없는 측정 원전(108호 — 1996, 고체 유리 셀)** → … → 종설 재인용(71호 — 2015) → 기준극 교체 대조(41호 — 2018) → 액체 원전(42호 — 2019). 칸(Q5): **+0.5(2026-11-17 §3-b 일괄 결정)** — 고체 셀 조성 분해 Li 대비 측정 첫 표본 · 반 칸인 이유: 그림만 · 온도 · 압력 미인쇄 · n = 1 · SE 가 argyrodite · LPS 아님.

### ★ `assb` 110호 (Zhang W., Leichtweiß, Culver, Koerver, Das, Weber, Zeier, Janek 2017 *ACS Appl. Mater. Interfaces*) — **서른아홉 번째 형태: 전위창 전체를 'vs In/InLi' 로 쓰고 Li 기준은 '0.6 V 상수' 한 줄로 환산하며 그 근거를 Takada 1996(108호)에 단다 — 원전은 '0.6' 을 문장으로 인쇄하지 않았고, 음극은 순 In 박(첫 충전 앞머리에 2상 영점이 아직 없다)** (2026-11-17)

`raw/papers/zhang2017_carbon-additives-lgps-ssb-decomposition.md`
(*ACS AMI* **9** (2017) 35888, JLU Giessen; In \| LGPS \| 코팅 LCO 2전극 · 기준극 0 · 5차 묶음 #6).

- **① 환산 — 상수 하나.** `[인쇄]` "Galvanostatic cycling of the cells was carried out in the voltage range of 2.0−3.6 V vs In/InLi,39 which corresponds to about 2.6−4.2 V vs Li+/Li" — 0.6 V(양 끝 같은 값) · [39] = Takada 1996 *SSI* 86–88, 877 = 108호. 108호 판정: Li 대비 In–Li 개회로는 원전 자신의 측정이지만 '0.6' · '0.62' 를 문장으로 인쇄하지 않고 값은 그림 4 에만(≈0.625 → 0.616 V) ⇒ `[해석]` 이 편의 '0.6' 은 원전 그림 값의 반올림을 문장으로 옮긴 형태다. 본문 · 그림의 다른 전위는 전부 vs In/InLi(그림 1 축 이름 'Cell voltage / V' 는 기준 미표기) · "sulfur … electrochemically active at lower voltages (e.g., 2.5 V vs Li+/Li)" 만 Li 기준.
- **② 음극 — 순 In 박.** `[인쇄]` "A thin indium foil"(∅8 mm · 0.125 mm · Alfa Aesar 99.99 %) · Li 사전 합금 · Li 박 보충 0(같은 장치 63호의 장기 셀은 Li 박 1:60 — 인쇄). `[해석]` 첫 충전의 처음 수 mAh g⁻¹ 동안 In 표면에 InLi 상이 아직 없어 'vs In/InLi' 영점이 서지 않는다 — 바로 그 구간에 탄소 셀의 '추가 경사' 가 있다; 무탄소 셀은 같은 음극 · 같은 구간에서 즉시 3.3 V 평탄이라 경사를 음극 탓으로 돌리기는 어렵다.
- **③ 저장고 — 대조와 시험 셀이 다를 가능성.** 무탄소 대조 곡선이 63호 그림 9 셀 C(Li 박 셀로 읽힘)와 수치 일치(`[도표·화소]` CE ±0.02 %p) — 상대극의 Li 재고 · 평탄 유지 조건이 대조 ↔ 시험에서 달랐을 가능성.
- ⇒ 계보: … → 숫자 없는 측정 원전(108호 — 1996) / **실험 편이 그 그림 값을 '0.6 V 상수' 한 줄 환산으로 옮기고 근거를 108호에 다는 편 · 순 In 박 · 대조 셀 저장고 미상(110호 — 2017)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 111호 (Kasemchainan, Zekoll, Spencer Jolly, Ning, Hartley, Marrow, Bruce 2019 *Nat. Mater.*) — **마흔 번째 형태: 같은 금속 셋 · DC 3전극 — 영점은 정의상 0(Li/Li⁺)이고 휴지 0 mV 가 유일한 확인, 남는 오차는 기준극 위치(WE 옆 같은 면)의 SE 옴 몫** (46호 스물두 번째 형태의 DC 판 · 2026-11-17)

`raw/papers/kasemchainan2019_critical-stripping-current-void-dendrite-li-anode.md`
(*Nat. Mater.* **18** (2019) 1105, Oxford(Bruce); Li \| Li₆PS₅Cl \| Li 3전극 · 운전 3 · 7 MPa · 5차 묶음 #7).

- **① 기준극 — Li 박 한 조각.** `[인쇄]` 3전극 셀에서 ∅0.5 mm Li 기준극을 "additionally placed beside the working electrode" · "with the potential of the working electrode being measured against the reference electrode". WE · CE · RE 가 모두 같은 Li 박(200 µm → 10 t 압착 40 µm · 표층 칼로 제거) — 영점은 정의상 Li/Li⁺ 이고 DC 값이 결과(박리 끝 18.6 → 132.4 mV `[도표·벡터]`)에 그대로 들어간다(46호는 AC 분할 전용이라 안 들어갔다).
- **② 확인 · 누설 · 표류 — 0.** 누설 · 표류 · 안정성 검사 0(`leak` · `drift` · `calibrat` 낱말 세기는 요약본에 없어 다시 확인하지 못했다). `[도표]` SI S4(WE · CE 동시 기록)에서 반 사이클 사이 휴지(≈0.34–0.43 h `[도표·화소]`) 동안 두 전극 모두 ≈0 mV — 이것이 지면의 유일한 영점 정합(P11 의 공짜판)이다. 원장 §2 공백 3번(누설 · 드리프트)에 한 편 더 0.
- **③ 남는 오차 — 위치.** RE 는 WE 와 같은 면 · 옆(거리 미인쇄) · SE 원판 두께 미인쇄 · IR 보정 0 → WE 전위에 들어간 SE 옴 몫을 못 정한다(40호 처방 줄 '3전극 옴 몫은 기준극 위치가 정한다' 적용 불가). `[재현]` 2전극 7 MPa · 1.0 DC ±≈18 mV ≈ 3전극 WE ±≈9 mV 의 2 배 — 모순은 없으나 검산도 안 된다.
- ⇒ 계보: … → 영점이 들어가지 않는 자리(46호 — 같은 금속 · AC) / **같은 금속 · DC — 영점은 자명하고 오차는 위치로 옮겨 간 자리(111호 — 2019)**. 칸 이동 없음(Q5): Li-In 0 · 기준 전위 측정 0 · 영점 명제 0.

### ★ `assb` 112호 (Kim D.H., Oh D.Y., Park K.H., Choi Y.E., Nam Y.J., Lee H.A., Lee S.-M., Jung Y.S. 2017 *Nano Lett.*) — **마흔한 번째 형태: 환산 오프셋 값이 지면에 없다 — 반쪽 전압 · 컷오프(LCO 3.0–4.3 · 흑연 0.005–2.0 V)가 전부 'vs Li/Li⁺' 이고, Li₀.₅In(명목 · Li + In 분말 혼합 · 370 MPa)의 근거 인용은 0 — 65호(같은 연구실 · 한 해 뒤) 스물여덟 번째 형태와 같은 꼴의 선행** (2026-11-17)

`raw/papers/kim2017_infiltration-solution-processable-se-conventional-electrodes.md`
(*Nano Lett.* **17** (2017) 3013, UNIST(Jung) + KERI; 반쪽 LCO · 흑연 \| Li₆PS₅Cl(또는 LGPS/LPS) \| Li₀.₅In · 2전극 · ∅13 mm PEEK · 운전 압력 미인쇄 · 기준극 0 · 5차 묶음 #8).

- **① 오프셋 값 0.** `[인쇄]` "All-solid-state half-cells that employed Li-In alloy (a nominal composition of Li0.5In) as the counter and reference electrode" · 전압 · 컷오프 · 그림 축 전부 "(vs. Li/Li+)" — 환산 값 · 방법 0(`0.62` · `0.6 V` 0 회).
- **② 조성 · 조립 · 근거.** `[인쇄]` "Li0.5In, which was prepared by mixing Li (FMC Lithium Corp.) and In (99%, Sigma-Aldrich) powders, was spread on the other side SE layer, followed by pressing at 370 MPa" — 분말 혼합 · 균질도 · 압착 시간 0 · Li₀.₅In 근거 인용 0(65호는 [12] 를 달았다) · 질량 · 재고 0 ⇒ 충전 뒤 조성 · 조건 (5) 판정 불가.
- **③ 흑연 하한.** `[재현·가정]` 0.005 V vs Li/Li⁺ 는 0.62 V 환산이면 Li-In 기준 ≈−0.615 V — 도금 여유 5 mV · Li-In 전위 표류(41호 고갈)가 있으면 그 여유가 사라지는 자리(`[해석]` · 측정 0).
- **④ 2전극 EIS.** 호에 Li₀.₅In \| SE 계면이 섞인다 — 이 편의 'agrees well'(호 크기 ↔ 율) 판정을 상대극 몫과 가를 수 없다(digest D7).
- ⇒ 계보: … → 오프셋 값 자체가 없고 분말 근거 번호가 어긋난다(65호, 2017-11) 의 **같은 연구실 선행 — 오프셋 값 0 · 분말 근거 인용 자체가 0(112호, 2017-01 접수 · 2017-03 게재)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 113호 (Han Y., Jung S.H., Kwak H., Jun S., Kwak H.H., Lee J.H., Hong S.-T., Jung Y.S. 2021 *Adv. Energy Mater.*) — **마흔두 번째 형태: 같은 연구실 계열(112 → 65 → 41 → 113호)의 넷째 판 — Li₀.₅In 분말 반쪽셀의 전압을 전부 'vs Li/Li⁺' 로만 인쇄하고 환산 상수 · 근거를 적지 않으며(112 · 65호와 같은 꼴 — 41호가 0.62 V 를 인쇄한 뒤에도), 같은 지면의 LTO 압력 셀은 'V'(vs LTO)로 따로 둔다** (2026-11-17)

`raw/papers/han2021_single-vs-polycrystalline-nca-sulfide-halide-se.md`
(*Adv. Energy Mater.* **11** (2021) 2100126, 연세대(Jung Y.S.) + 한양대 · DGIST · UNIST; NCA88 복합체 ‖ LPSX 150 mg(≈610 µm) ‖ Li₀.₅In 분말(공칭) · ∅13 mm PEEK · Ti 봉 · 370 MPa 압착 · 운전 '≈70 MPa' · 30 °C · 2전극 · 기준극 0 · 5차 묶음 #9).

- **① 영점 — 0 회.** `0.62` · `0.6 V` · `vs Li-In` **0 회** — 반쪽셀 창 3.0–4.3 V vs Li/Li⁺ · EIS 상태 "discharged to 3.8 V (vs Li/Li+) at 0.1C" · 전압 전부 'vs Li/Li⁺'(본문 21 · SI 11 회) — 환산 축이고 환산값이 없다. 같은 연구실 41호(2018)는 "0.62 V (vs. Li/Li+)" 를 인쇄했고 112 · 65호(2017)는 0 — 이 편(2021)은 112 · 65호와 같은 표기다.
- **② 이름 · 조성.** `[인쇄]` "The Li-In counter electrodes (or reference electrodes), which were partially lithiated indium (nominal composition of Li0.5In), were prepared by mixing Li … and In … powders" — 2전극(기준극 따로 0 · 112호 "counter and reference electrode" 와 같은 이름 붙임). `[재현]` 공칭 Li 33.3 at% — 42호 창(≈1–47 at%) 안에서 시작 · 분말 질량 · 재고비 · 근거 인용 0 → 충전 뒤 조성 · 평탄 조건 판정 불가.
- **③ 같은 지면의 다른 기준.** LTO 영변형 상대 압력 셀(그림 5b · d · S20 · S23)은 축 'Voltage (V)'(vs LTO) · `[도표]` P/LYC ‖ LTO 충전 끝 ≈2.75 V ≈ 4.3 − 1.55(`[해석]` R-LTO 1.55 V 관례로 4.3 V vs Li 까지 충전한 것으로 읽힘 · 인쇄 0 — (소)). 한 편 안에서 In 가지와 R-LTO 가지가 둘 다 환산 없이 쓰인다.
- ⇒ 계보: … → 같은 연구실 선행 — 오프셋 값 0 · 분말 근거 인용 0(112호, 2017) / **0.62 V 인쇄(41호 — 2018) 뒤에도 환산 0 · R-LTO 압력 셀을 같은 지면에 둔 편(113호 — 2021)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

### ★ `assb` 114호 (Jung S.H., Kim U.-H., Kim J.-H., Jun S., Yoon C.S., Jung Y.S., Sun Y.-K. 2020 *Adv. Energy Mater.*) — **마흔세 번째 형태: Li₀.₅In 분말 상대극(Li + In 분말 혼합 · 출처 [47] = 41호)인데 전압은 전부 'V vs Li/Li⁺' 로 인쇄하고 환산 값을 적지 않는다 — 같은 지면에 LTO 압력계 셀(셀 전압 그대로)과 Li 금속 셀이 함께 있다** (2026-11-17)

`raw/papers/jung2020_ni-rich-compliant-microstructure-ncm-assb.md`
(*Adv. Energy Mater.* **10** (2020) 1903360, 한양대(Jung Y.S. · Sun Y.-K.) — 113호의 자기 선행 [37]; NCA80 · FCG75 복합체 ‖ Li₆PS₅Cl 150 mg ‖ Li₀.₅In 분말(공칭) 또는 Li 박 20 µm · ∅13 mm PEEK · Ti 막대 · 370 MPa 압착 · 운전 '≈70 MPa'(Li₀.₅In · LTO) · '≈7 MPa'(Li) · 30 °C · 2전극 · 기준극 0 · 5차 묶음 #10).

- **① 영점 — 0 회.** `[인쇄]` 상대극(음극)은 "partially lithiated indium (nominal composition of Li0.5In)" 또는 Li 박 20 µm · Li₀.₅In 은 "prepared by mixing Li … and In … powders.[47]" · 그림 1d · 2 · S9 축 'Voltage (V vs. Li/Li⁺)' · 차단 '3.0 and 4.3 V (vs Li/Li+)' · `0.62` · `vs Li-In` · 환산 문장 **0 회**(본문 'vs Li/Li+' 23 · SI 5 회) · Li₀.₅In 양 인쇄 0.
- **② 같은 연구실의 앞 판.** `[해석]` [47] = 41호(같은 연구실 · 2018)는 "calibration of voltages … by adding 0.62 V" 를 인쇄했다 → 이 편(2020 — 41호 뒤 · 113호 앞)도 +0.62 V 관례로 읽힌다(확정 아님 · 이 지면에 상수 0). 0.62 ↔ 0.60 관례 차(≈20 mV — §3-b (오))가 이 편의 상한 4.1 · 4.3 V 와 EIS 상태 3.8 V 를 Li-In 기준으로 되돌릴 때 그만큼 움직인다(`[재현]` 산술).
- **③ 같은 지면의 다른 기준 둘.** LTO 압력계 셀(n/p 1.3 · 그림 3k)은 셀 전압 'E (V)' 1.5–2.8 을 환산 없이 그린다 · Li 금속 셀(그림 6 · ≈7 MPa)은 실제 Li 기준 — 한 지면 세 상대극(Li₀.₅In · LTO · Li)의 전압 축이 서로 다른 기준이다.
- ⇒ 계보: … → 0.62 V 인쇄(41호 — 2018) 뒤에도 환산 0 · R-LTO 압력 셀을 같은 지면에 둔 편(113호 — 2021) / **그 사이의 같은 계열 판 — 'vs Li/Li⁺' 인쇄 · 환산 0 · 세 상대극(114호 — 2020)**. 칸 이동 없음(Q5): 전위 측정 0 · 기준극 0.

## ★★ 평탄이 유지되는 조건 (현재까지의 정리)

> **Li-In 기준 전위가 ±10 mV 안에서 평탄한 것은 다음 넷이 동시에 성립할 때뿐이다.**
>
> 1. **전체 조성이 In+LiIn 2상역 안** (17호: foil 은 ≈49 at% 가 상한, **50 at% 에서 깨진다**)
>    ★ **2026-09-23 (42호 — 원전 창)**: 액체 적정(0.5 h 이완, 실온)에서 평탄 **≈1–47 at% Li**(x ≈0.01–0.89), 그 안 ≈15 mV 처짐, 끝 너머 **1.9 at% 에 −280 mV**. 창 끝이 이론(50)보다 3 at% 이르다(불활성 In). ⚠ **공칭 조성은 질량 ↔ 치수로 5.6 at% 흔들린다**(42호 44.1 ↔ 49.6) — 조성에 오차 막대를 단다
>    ★ **2026-11-17 (108호 — 고체 창, 1996)**: Li₃PO₄–Li₂S–SiS₂ 유리 셀 Li 박 대비 개회로 적정(2 h 이완 · 온도 미인쇄)에서 평탄 **≈3.4–47 at%**, 그 안 ≈9 mV 처짐(0.6256 → 0.6161 V), 끝 ≈47–47.5 at% — 42호 액체 창과 같은 끝(그림 판독 · 숫자 인쇄 0). 창 끝은 x ≈0.9 로 적고 '0 < x ≤ 1.0' · '0<x<1'(20 · 71호)을 창으로 쓰지 않는다
> 2. **분리막 접촉면에 LiIn 상이 실제로 존재** (17호: 기계 압착 foil 은 LiIn 이
>    **집전체 쪽에 남는다** — `[인쇄]` "do not reach the separator side")
> 3. **율이 낮다** (17호: `[인쇄]` "already ≥ 1 C = 2.80 mA cm⁻²" 에서 음극이 지배)
> 4. **CE–RE 옴 강하가 보상됐거나 무시할 만하다** (17호 foil: 0.1 C 에서 ≈9 mV = 관측
>    편차 10 mV 의 거의 전부)
>
> ★★ **2026-09-22 추가 (18호) — 정량 조건 둘이 붙는다.** 18호는 위 넷을 다 만족하면서
> `[도표]` **전 사이클 평탄(≈0.60 V)** 을 보이고, 그 이유가 `[재현]` 계산된다:
> **(5) Li 재고 / 이동 전하 ≥ 한 자릿수** (18호 **9.5 배**; 17호 foil 은 ≈5 배) ·
> **(6) 전류밀도 ≲ 0.1 mA cm⁻²** (18호 0.1 C = **0.054 mA cm⁻²**, 17호 0.1 C 의 **1/5**).
> ⚠ **(1)–(6) 중 무엇이 지배적인지 가른 실험은 여전히 0 편이다** — 18호와 17호는
> **여러 축이 동시에 다른 두 표본**이지 통제 실험이 아니다.
>
> ★★★★ **2026-09-22 추가 (20호) — (5) 의 분모를 갈라야 한다.** (5) 는 상대극을
> 전제로 "Li 재고 / **이동 전하**" 였다. **참 기준극에서는 이동 전하가 0 이므로
> 분모가 *누설 전하*다**: **(5′) Li 재고 / (누설전류 × 실험시간) ≥ 10.**
> `[재현]` 20호의 매립 In 은 재고가 셀의 **1/675** 이고 190 h 실험이라
> **누설 < 10 nA** 를 요구한다. ⇒ **(5) 는 상대극 판, (5′) 는 기준극 판**이고,
> **계보 20/20 편이 누설을 안 쟀다.**
> ★ 그리고 **(7) 프로브가 리튬화돼 있을 것** 이 추가된다 — `[재현]` 비리튬화 In 은
> **1.15–1.31 V 어긋난다**(20호 ③).

> ★★★★ **2026-09-23 추가 (21호) — (2) 가 통제 실험을 얻고, (5) 가 약해진다.**
> **(2)** 는 방향만 바꾼 3셀×2 에서 지지된다 — 그리고 ★ **(8) 개방회로 0.62 V 는 (2) 의 검사가 아니다**:
> (2) 가 깨진 InLi-(In) 도 28 일 0.62 V(< 3 mV)다. (2) 는 **전류 펄스로** 확인한다.
> **(5)** 는: `[재현]` InLi-(Li) 가 **재고비 4.2–5.2**(17호 foil ≈5 와 같다)로 3.0 mAh cm⁻² 를 **15 h 평탄**하게 낸다
> ⇒ **17호를 깬 것은 (5) 가 아니라 (2)** 다(`[추론]`, 두 편 사이 SE·압력·전류가 다르다). 19호 절의
> "재고비 축이 지배적" 가설은 **이 표본에서 반례를 얻는다.**
> 그리고 `[인쇄]` 이 편의 ">0.1 mA cm⁻² 에서 접근 불가" 는 **0.2 하나에서 잰 것의 외삽**이다 — InLi-(In) 의
> `E_CE(i)` 는 `i = 0` 에서 0.62 V, 0.2 mA cm⁻² 에서 9 초 ⇒ **`i → 0` 과 `i = 0` 이 다른 극한**이다.

> ★★★★ **2026-09-23 추가 (45호) — (9) 도금형(리튬화 금선) 기준극은 Li 층이 남아 있을 것.**
> 영점 0 V 는 **도금 Li 의 상 정체**로만 성립한다(원전 Hertle 2023). 조건: 리튬화 곡선에서 사다리(Au/AuLi → AuLi/AuLi₃ → 도금 평탄) 도달을 보이고,
> **여분 전하 / (소비율 × 실험시간) ≥ 10** — (5′) 의 Li 금속 기준극 판. 원전 처방(∅10 µm · 8 µAh · 2.55 mAh cm⁻²)은 `[재현]` ≤ ≈19 h 까지만 보증하고,
> 원전은 "refresh"(실험 사이 재리튬화)로 메운다. **깨지면 기준은 칸 단위(+0.133 · ≈+0.215–0.25 V)로 옮겨 간다.** 16호(∅25 µm · 0.27 mAh cm⁻² · NMC 상대)는 조건 밖.

> ★★★ **2026-09-23 추가 (47호, ⚠ 액체셀 원전) — (10) 2상 칸 영점(리튬화 금선 0.31 V)은 원전이 인쇄한 사용 조건 안에서만.**
> (a) 리튬화 뒤 **초기 이완 창을 뺀다**(원전 "initial 20 h", `[도표]` < 2 mV 는 ≈50 h 뒤) (b) **리튬화 온도 = 운전 온도**(어기면 수십 시간에 이탈, 지키면 영점이 1–2 mV 옮는다)
> (c) **노출은 절단면만**(원전이 안정성 일부를 여기에 돌림) (d) 소진되면 **재리튬화**. 누설 간접 상한 < ≈0.27 nA(150 nAh / 550 h). ⚠ 전부 **액체 LP57** 에서다 — ASSB 판은 21호(Li\|Li 2 h, 조건 (a) · (c) 밖)뿐이다.

> ★★ **2026-09-23 추가 (48호) — (11) 전면 복합층 기준극(전류 경로 안)은 (5′) 분모에 "쌍극 교환" 이 더해진다** (`[해석]`).
> 기준극이 WE 와 CE 사이 단면 전체를 덮는 합금 : SE 층이면 전자 전도 합금망이 층 두께의 이온 iR 을 따라 한쪽 면에서 Li 를 받고 다른 면에서 낸다 — 순 전하 0 이라도 **면별 조성**이 움직이고 기준극은 혼합 전위를 읽는다.
> 구동력 ≤ 층 iR(48호 C/20–C/25 에서 mV 급 이하 추정). 조건: **층 질량 · 두께 · 합금 분율을 인쇄**하고 고율에서는 층 iR 을 따로 적는다. 48호는 층 질량을 인쇄하지 않았다.
>
> ★ **2026-11-17 추가 ((초) — 71 · 84 · 107 · 108호) — (12) 상대극 영점이 SE 환원 개시 전위보다 높을 것** (`[해석]` · 산술 + 인쇄 · 측정 0). LGPS '0.6 V vs Li'([35] 재인용 · 원전 미열람)를 두 관례로 환산하면 Li-In 대비 0.00 / −0.02 V — 상대극 자신의 전위에서 상대극 쪽 SE 환원(진짜 `LLI` · 상대극 임피던스) 경로가 열린다. 평탄이 아니라 **겉보기 손실의 귀속** 조건 — 이식 메모 M3 · P12 와 짝. 84호 LPSCl 창(1.7–2.3 V vs Li) · 107호 '안정창 초과' 인쇄(NCM ‖ SE 계면 — 상대극 쪽이 아니다) · 108호 다른 SE(유리) 대조.

⚠ **압력은 아직 이 목록에 없다.** 17호는 **50 MPa 한 점**, 16호는 **두 점(97/389 MPa,
다른 셀)** 이다. `E_CE(P)` 를 잰 편은 2026-09-22 기준 **0 편**이고, 뒤에 97호(2026-10-02)가 In/InLi 전위의 압력 계수 0.122 mV MPa⁻¹ 를 쟀다(셀 하나 · LTO 무변형 가정 — 위 97호 절).
(14호가 Li 금속에서 `E(P)` 를 쟀다 — [[assb-stack-pressure-operating-window]].)

## 무엇을 재면 이 축이 닫히는가 (처방)

| # | 측정 | 왜 |
|---|---|---|
| **P1** | **CA/고율 방전 직후 `E_CE` 이완 곡선** (수 시간) | **"과전압" ↔ "기준 전위 이동" 을 가르는 유일한 측정.** 17호가 셀 안에 RE 를 두고 안 했다 |
| **P2** | **개방회로 `E_CE`** 를 셀마다, 사이클마다 | 0.62 V 를 인용에서 실측으로. **16호의 0.11 V 셀 간 어긋남**이 재현되는지. ★ **2026-11-17 (108호)**: 개회로 `E_In(x)` 를 조성마다(50 µA × 4 h 펄스 · 2 h 이완) 잰 고체 셀 첫 표본(1996 · 셀 하나 · 그림만 — 숫자 인쇄 0) |
| **P3** | **`i·R(CE–RE)` 보상** — CE/RE 고주파 절편을 같은 셀에서 재서 빼기 | 17호 foil 에서 0.1 C 편차의 **거의 전부**(`[재현]` 9.1 / 10 mV)가 여기였다. 이것 없이 "과전압 10 mV" 는 무의미 |
| **P4** ✅ (2026-09-23, **21호가 실행**) | **Li 박 방향 뒤집기** (분리막 쪽 ↔ 집전체 쪽) + 3전극 | ③(국소 고갈)의 기원이 **제조**인지 **방전**인지 가른다. 17호 `[인쇄]` Sedlmeier(ref 21)가 시도했다. ★ **답: 둘 다** — Li 박 뒷면 조립은 **제조 시점부터** 분리막 면에 꺼낼 Li 가 없고(9 초), 방전은 **전기화학으로 넣은 몫**(98 % 가역)을 다 쓰는 순간 전위를 올린다. ⚠ 20 MPa 파우치 한 조건, 펠릿·압력 축은 미시험 |
| **P5** | **`E_CE(P)`** — 같은 셀에서 압력 스윕 | 3전극 · 전류 중 판은 0 편. ★ **2026-10-02 (97호)**: 개방회로 판은 In ‖ LTO 2전극 셀 하나가 쟀다 — 0.122 mV MPa⁻¹(LTO 무변형 가정). 16호와 17호의 음극 임피던스가 **한 자릿수 다른** 이유의 후보 |
| **P6** ★ (2026-09-22, 18호에서) | **제 3 물질 기준극의 전위를 같은 셀에서 Li 금속 대비 실측** | 18호가 보인 **탈출로**(Li-In 을 기준에서 빼기)가 성립하려면 R-LTO 의 **1.55 V 가정**이 실측이어야 한다. 현재 근거는 **인용 2 건 + 순환 논증**(가정한 값으로 얻은 두 평탄값이 문헌과 맞는다 ⇒ 가정이 맞다) ★★★★ **2026-09-23 (40호 — 원전 확인)**: 원전의 근거가 정확히 이 순환이다 — 1.55 V 는 ref [11](액체) 수입, 검증은 두 평탄 ↔ 문헌 [5,17] "coincident". Li 대비 0 · 누설 0 · 시간 0. **LGPS 계에서는 Li 가 불안정해 셀 안 교정이 막힌다**(원전 서론) ⇒ P6 는 **Li 에 안정한 SE 를 쓴 교정 셀**(21호 식 이식) 또는 **알려진 2상 평탄 둘 이상에 대한 과잉결정 대조를 mV 분해능으로**(이 편의 구조를 ±10 mV 로) 가 현실적 경로다 ★★ **2026-09-28 (70호 — 인용 하나 열람)**: 23호 경로의 원전 Zaghib 1999 에 '1.55' 가 **없다** — "≈1.5 V" 부하 평탄(2전극 · SPE · 60/80 °C · C/12)뿐, OCP · 25 °C · 3전극 0. "인용 2 건" 중 하나가 원전에서 숫자 없이 끝났고, 남은 인용 원전 Costard 2017 · Colbow 1989 · Ohzuku 1995 는 미열람 ★ **2026-11-17 (§3-b (소))**: 남은 숫자 원전 셋(Costard 2017 · Colbow 1989 · Ohzuku 1995) 미열람으로 닫음 — 카드 층 표기 '≈1.5 ± 0.05 V(원전 부하 평탄 · 60–80 °C · SPE · 2전극 — 하류 환산 상수 1.55 는 인용 관례 · 숫자 원전 미확인)' · digest 의 +1.55 환산 값은 그대로 |
| **P7** ★ | **재고비 · 전류밀도를 각각 독립으로 스윕** | 위 (1)–(6) 중 **무엇이 평탄을 지키는가**. 17 ↔ 18 ↔ 19호는 축이 전부 같이 움직인 세 표본이다. ★ 19호가 **(6)만 깬 점**을 주어 **재고비 축이 지배적이라는 가설**이 생겼다 — 그것을 가르는 실험이 P7 |
| **P8** ★★ (2026-09-22, 19호에서) | **기준극의 위치·개수·재료를 바꿔 스펙트럼·전위가 불변인지** | ★ **같은 그룹이 기준극 검증에 범주 오류를 두 번 썼다**: 18호 **K–K 잔차**(스펙트럼의 선형·인과·정상성 ≠ RE 의 DC 전위), 19호 **진폭 비의존성**(선형성 ≠ 기원 — 선형 artifact 는 진폭 무관). **올바른 검사는 섭동이고, 네 편 중 아무도 안 했다** ★★★★ **2026-09-23 (41호 — 원전이 이미 했다)**: Nam 2018 SI Fig. S2 가 **재료 축 · 전위 판**을 실행했다 — 같은 설계 셀의 기준극을 Li₀.₅In ↔ Li 금속으로 바꿔 `[도표]` 차 ≈2 mV. **셀 간 · 전류 중 · 수 미인쇄**라 계보가 못 봤다. 남은 것: **한 셀 안 교체 · 위치 · 개수 축 · 스펙트럼 판** ★★ **2026-09-23 (48호 — 상대극 판)**: Dugas 2021 이 기준극(Li₀.₅In:β-LPS 전면층)을 고정하고 **상대극을 Li₀.₅In 복합 ↔ Li 박**으로 바꿨다 — Li 박 셀의 휴지 끝 `[도표]` −0.62 ± ≈0.01 V vs LiIn/In = 기준극의 Li 대비 값(우리 판독, 원문 명제 0). 셀 간 · 압력(1 t ↔ 45 kg cm⁻²)이 같이 바뀌었다 |
| **P10** ★★★★ (2026-09-22, 20호에서) | **기준극 누설 전류를 재거나, 재고 예산을 보고하기** — 그리고 **기준극 표류를 볼 수 있는 배선으로 옮기기** | `[재현]` 20호의 매립 In 은 Li 재고가 셀의 **1/675**, 190 h 실험에서 **누설 < 10 nA** 를 요구한다. **3전극은 표류를 공통 모드로 상쇄해 원리적으로 못 본다** ⇒ 4전극(19호) 또는 **알려진 2상 평탄에 대한 주기적 개방회로 대조**가 필요하다. **20/20 편이 안 했다** ★★★ **2026-09-23 (45호)**: 원전 Hertle 2023 이 **절차로는** 했다 — "controlled between the various experiments by measuring the voltage U_RE-A"(In/InLi 대비 개방회로) + 소모 시 "refreshed". **결과 수치 · 누설 0** — 재고 8 µAh · 수명 "≥8 일" 만 인쇄, `[재현]` 소진 가정 소비 ≈39 nA |
| **P11** ★★★ (2026-09-23, 21호에서) | **기준 전위를 측정 셀 안에서 Li 금속 대비로 교정하고, 측정 축을 같이 인쇄하기** — 환산 축만 있는 그림 금지, 축 이름과 숫자 대조. ★ **2026-09-23 (42호)**: 원전 0.62 V 는 **액체셀** 값이다 — "측정 셀 안" 이 ASSB 안이라는 뜻임을 명시한다 | 21호는 Li\|Li 교정 셀(3 MPa, 2 h)의 0.31 V 를 20 MPa InLi 셀로 **옮겼고**, 유일한 셀 내 기록(Fig. A·1)은 축 이름과 숫자가 **0.62 V** 어긋난다. 낱말 지문에 **"calculated/converted based on"** 을 더한다. ★★★ **2026-09-23 (45호 — ASSB 안 첫 판)**: Hertle 2023 은 측정 셀 안에 Li 금속을 **도금**해 기준으로 삼고 차 **−618 mV vs In/InLi** 를 **측정 축 그대로** 인쇄했다. 남은 것: 도금 Li 의 존재를 측정 시점마다 보이는 것(사다리 · 여분 전하) · 문장 지위("therefore exhibited" 는 가정형) ★★ **2026-09-23 (48호 — 앞 절반만)**: Dugas 2021 은 모든 3전극 전위 · 컷오프를 **"V vs LiIn/In" 그대로** 인쇄하고 환산하지 않았다(가정이 결과에 들어갈 자리가 2전극 귀속 한 문장뿐). 교정(뒤 절반)은 없다 — Li 금속 상대극 셀의 휴지 끝이 그림에 교정값을 남겼지만 본문은 읽지 않았다 ★ **2026-09-28 (71호 — 옮겨 실은 그림)**: Jung 2015 종설이 옮겨 실은 Fig. 8b([5a] Sakuda 2010 · −30 °C) · 9c([14a] Nagao 2012 · 25 °C)가 **측정 축(vs Li-In)과 환산 축(vs Li)을 같이 인쇄**했다 — `[재현]` 오프셋 0.600 V. 40호 ④ 의 "계보 첫 표본" 은 읽은 1차 편 기준이고, 병기 자체는 2010 원전(미열람)에 이미 있다 — 환산 상수가 눈금에 드러나 관례 차(본문 0.62 ↔ 그림 0.600)를 그림에서 읽을 수 있었다 ★ **2026-11-17 (108호 — 1996 표본)**: 읽은 범위에서 가장 이른 ASSB 매립 기준극(Takada 1996 Ag 선)이 측정 축 그대로('Voltage / V' = WE–RE) 인쇄되고 기준극 전위 · 위치 · 교정이 0 — 측정 축 인쇄(앞 절반)만 있고 '측정 셀 안 교정'(뒤 절반)이 없는 원형(음 · 양 평탄 0.57–0.62 / 0.72–0.78 V 의 중점이 개회로 0.62 보다 높은 이유를 못 가른다) ★ **2026-11-17 (§3-b (오))**: In 영점은 병기 — '0.62 V(재인용 인쇄 — 뿌리 Takada 1996 은 숫자 0 · 그림 평탄 0.616–0.626 V) / 0.600 V(옮긴 그림 이중 축 관례 — 모든 평탄 점보다 16–26 mV 아래)' · 환산 상수를 안 적은 편은 '환산 상수 미인쇄' · 107호(관례 차 20 mV 에 D ×2.0–2.3) · 108호(뿌리 숫자 0) |
| **P12** ★★★ (2026-09-23, 21호에서) | **상대극의 원천 역할을 전류 펄스로 따로 검사하기** — 조립 방향 기록 + 짧은 정전류 탈리튬(예: 0.2 mA cm⁻² × 15 분) | 개방회로 0.62 V 는 기준 역할만 보증한다. 21호에서 같은 0.62 V 가 **0.39 µAh cm⁻² ↔ 3.0 mAh cm⁻²**. 없으면 `LLI` 가 상대극을 거쳐 `LAM_PE` 로 샌다. ★★★★ **2026-09-23 사용자 결정(사): ASSB 이식판 입력 메타데이터 요구로 격상** — `bms-balancing/docs/ASSB_TRANSFER_NOTE.md` §2-1 M1–M3. 근거 보강: 42호 대칭셀 저항 12 Ω cm² 가 SE 벌크 옴(`[재현]` ≈400–570)의 1/25–1/47 — 21호 creep(전자 경로) 가설과 양립 |
| **P9** ★ (2026-09-22, 19호에서) | **4전극 배선을 전극 셀로 옮기기** — RE 를 양극 쪽·음극 쪽에 하나씩 | 19호가 보인 소거는 **SE\|SE** 계면에서만 실증됐다. 완전지에서 **양극 RE ↔ 음극 RE** 차분을 쓰면 **상대극 분극을 구조적으로 제거**할 수 있는가. ⚠ `[추론]` 전극 셀에서는 RE 가 전류 경로를 막는 문제가 더 크다 |
| **P13** ★★★ (2026-09-23, 23호에서) | **2전극 EIS 의 저주파 `C` 를 상태축 위로 같이 인쇄하고, 두 자릿수 붕괴를 평탄 이탈 표시로 쓰기** | 기준극 없이 된다. 23호에서 In · LTO 두 무 Li 상대극 모두 방전 끝 `C_anode` ≈90–100 배 붕괴 — 그 구간의 컷오프는 상대극이 끊는다(17호 함정). ⚠ 판정 문턱은 아직 없다(표본 2) |

## ★ 16호 ↔ 17호 대질 — 같은 "In 박 음극" 인데 반대다 (`[해석]` → **2026-09-23 21호 P4 로 지지**)

| | 16호 | 17호 (foil) |
|---|---|---|
| 음극 출발 | **순수 In 박** | **Li 박 + In 박 압착** |
| LiIn 이 생기는 곳 | **분리막 쪽**(Li 가 전기화학적으로 들어온다) | **집전체 쪽**(기계적으로 눌린다) |
| `x_Li` | **0.05–0.28** (훨씬 Li-poor) | 0.40 |
| 음극 임피던스 | `[인쇄]` **4–9 Ω cm²** | `[재현]` **≥66 Ω cm²**, 100 mHz 에서 미폐 |
| 운전 압력 | 97 / 389 MPa | 50 MPa |

`[해석]` **17호의 논지(어디에 LiIn 이 있는가가 전부다)가 16호를 설명한다** —
Li-poor 인데도 잘 작동하는 것은 LiIn 이 **필요한 자리**에 생기기 때문.
⚠⚠ **압력이 2–8 배 다르고 SE·조성·전류·SOC 가 전부 다르다.**
**이것은 두 편을 가로지르는 가설이지 어느 편의 결론도 아니다.** 검증은 **P4**.

★★★★ **2026-09-23 판정 (21호 — P4 실행)**: **가설이 지지된다.** 같은 InLi 박에서 방향만 바꾼 3셀×2:
Li 박 뒷면(= 17호 foil) 은 **9 초 · 0.39 µAh cm⁻²**, Li 박 면이 분리막 쪽이면 **15 h · 3.0 mAh cm⁻²**, 그리고 순수 In
(= 16호)을 전기화학으로 50 µAh cm⁻² 리튬화하면 **임피던스가 Li 쪽 부류로 바뀐다**(Fig. 7e).
⇒ **"LiIn 이 분리막 면에 있느냐가 전부" 가 한 변수만 바꾼 데이터로 선다.** ⚠ 남는 것: **압력(20 MPa ↔ 50 /
97–389 MPa)** 과 **셀 형상** — `[인쇄]` 21호 스스로 원통 펠릿에서는 **Li creep** 가 Li 를 분리막 쪽에 보낼 수 있다고
적는다. 17호는 `[인쇄]` LiIn 이 분리막 쪽에 "do not reach" 라 했으므로 **17호에서는 creep 가 없었다** — 이전에 유리한 쪽.

## 이 페이지가 주장하지 않는 것

- **0.98 V 를 Li-In 물질의 성질로 주장하지 않는다.** 그것은 **조성 × 제조법 × 율** 의
  폭이다. **열역학 폭(①)은 ±10 mV 안이다** (17호 기준 · 2026-09-22 — 뒤에 41호 ≈±6 mV · 42호 ±≈8 mV 판독이 더해졌다).
- **"기준 전위가 1.35 V 로 옮겨 갔다" 고 단정하지 않는다.** 확실한 것은
  **"옴이 아니다"**(옴 몫 0.2 %)까지다. P1 이 없다.
- **이 값들이 열화(사이클)와 어떻게 움직이는지 모른다.** 17호는 **최대 5 사이클**이고
  16호는 **2 번째 사이클 하나**다. `E_CE(N)` 은 2026-09-22 기준 **0 편**이다 (뒤에 43호가 가속 사이클 앞뒤 두 시점을 남겼다 — Li-In 중점 0.609 → 0.593 V · 저자는 기준극 전위가 변했을 가능성으로 적었다).
- **Li 금속·무음극에 그대로 옮기지 않는다.** 이 페이지는 **Li-In(그리고 In) 음극**의 것이다.
  (Li 금속은 14호가 `[인쇄]` "potential can reasonably be assumed to remain constant"
  라고 쓰고, 그 가정의 상수항 검토가 없다 — 다른 페이지의 일.)
- **`n = 1` 이다.** 17호는 조건당 셀 1 개, 오차막대 0, `n =` 0 회.
- ★ **2026-09-22 (19호)**: **`Li-In ≈ 0.60 V @ 25 at%` 를 이 편의 측정으로 쓰지 않는다** —
  1.55 V 는 **18호에서 빌려온 가정**이고 19호에는 없는 값이다.
  **`ca. ±30 mV` 도 검증된 값으로 쓰지 않는다** — 근거가 지면에 없다.
  그리고 **19호의 42–126 mV 는 가역 분극**이라 17호의 **지속 이동**과 같은 축의 같은
  양이 아니다. 주장하는 것은 **"(6)만 깨면 10⁻²–10⁻¹ V 대에 머문다"** 까지다.

- ★ **2026-09-23 (21호)**: **③-a/③-b 구분을 17호 셀에 적용했다고 주장하지 않는다** — 21호의 복귀 관측은 **다른
  셀·압력(20 MPa)·전류(0.2 mA cm⁻²)** 이다. 17호 P1 은 여전히 17호 셀에서 해야 닫힌다. **누설 < 4.3 nA 는 상한**이지
  측정이 아니고, **16호 0.11 V 의 금선 설명은 후보**다. **21호의 InLi 0.62 V 는 옮긴 0.31 V 위에 있다.**

- ★ **2026-09-23 (40호)**: **R-LTO 가 1.575 V 라고 주장하지 않는다** — 증인 0.62 V 를 넣은 우리 계산이고, 주장은 "원전의 검증이 25 mV 를 못 가른다" 까지다. **≈3 mV 중점 안정은 드리프트 상한이 아니다**(두 전극의 차 · 순서 미인쇄). **Li-In 55 at% 는 박 지름이 같다는 모식도 가정 위**다. 17–34 µAh 재고는 누설 측정이 아니라 설계 여유의 계산이다.

- ★ **2026-09-23 (41호)**: **"Li-In = 0.621 V" 를 이 편의 인쇄값으로 쓰지 않는다** — Fig. S2 인셋의 **우리 화소 판독**(JPEG 래스터, 1 화소 ≈1 mV, 전류 중 · 셀 간 · 조건 미인쇄)이다. 이 편이 인쇄한 것은 "0.62 V(ref 33)" 와 "marginal difference" 다. **고갈층 두께 50 µm · "insulating" 을 측정 강도로 쓰지 않는다**(대조군 · 정량 · 반복 0). **CE 종단 전위(Fig. 3c)를 CE 과전압으로 쓰지 않는다**(컷오프 항등식).

- ★ **2026-09-23 (47호)**: **"0.31 V 가 ASSB 에서 틀렸다" 고 하지 않는다** — 21호 ASSB Li\|Li 값과 두 자리에서 맞는다. 주장은 **원전 사용 조건 넷 중 둘(초기 창 · 단면 노출)이 21호에서 검사되지 않았다**는 것까지다. 20 h 뒤 ≈3 mV 는 셀 1 개 · 래스터 판독, 누설 < 0.27 nA 는 상한이다. **45호 134 / 215 mV 가 틀렸다고 하지 않는다** — [20] 인용이 이 지면에서 지지되지 않는다는 것까지(값은 Bach 원전에 있을 수 있다).

- ★ **2026-09-23 (48호)**: **"48호가 기준극을 0.62 V vs Li 로 쟀다" 고 하지 않는다** — Fig. 10a 휴지 눈금 끝의 **우리 화소 판독**(9.8 mV/px, 이완 완료 미확인)이다. 원문 영점은 인용 622 mV 다. **쌍극 교환이 일어났다고 하지 않는다** — 합금 분율 · 전자 경로 필요성에서 나온 가능성과 크기 상한 추정까지다. **±160 mV 를 기준 이동으로 쓰지 않는다** — 원문이 CE 분극("inhomogeneity of composite CE")으로 적었고 휴지 끝은 ≈0 으로 돌아온다(우리 판독).

- ★ **2026-09-23 (42호)**: **"0.62 V 가 ASSB 에서 틀렸다" 고 하지 않는다** — 액체 원전(0.622)과 41호 ASSB 판독(≈0.621)이 ≈1 mV 안이다. 주장은 **원전 측정이 액체셀이고 (이 편까지) ASSB 안 Li 대비 인쇄 측정이 0** 이라는 것까지다(뒤에 45호가 셀 안 −618 mV vs In/InLi 를 인쇄했다). **≈15 mV 평탄 처짐을 열역학 폭으로 쓰지 않는다**(3 화소, 잔여 분극 방향). **대칭셀이 단락됐다고 단정하지 않는다** — 옴 수지 ×1/25–1/47 은 `[재현]` 이고 설명 후보 셋 중 하나다. **CuS 중점 비교로 상대극 전위를 추정하지 않는다**(곡선 쌍 하나).

- ★ **2026-09-28 (70호)**: **LTO 의 전위가 1.55 V 가 아니라고 하지 않는다** — 23호가 단 원전(Zaghib 1999)이 그 숫자를 인쇄하지 않았고 인쇄한 것은 "약 1.5 V" 부하 평탄(2전극 · SPE · 60/80 °C)이라는 것까지다. `[도표]` 1.50–1.54 · 1.59–1.67 · 중점 ≈1.57 은 우리 판독(±0.015 V · 온도 미상 · n = 1)이다. **64호 [25] 의 맞는 원전을 추정하지 않는다** — In 이 없다는 것까지. Costard 2017 · Colbow 1989 · Ohzuku 1995 에 1.55 가 있는지는 여전히 미열람이다.

- ★ **2026-09-28 (71호)**: **In 영점이 0.62 V 가 아니라거나 0.600 V 가 맞다고 하지 않는다** — 이 종설이 0.62 를 재인용(Takada 1996 + Jung 2008)으로 싣고, 옮겨 실은 그림 두 장의 축이 0.600 으로 환산돼 있다는 것까지다(0.600 은 우리 픽셀 판독 · ±0.001/±0.005). **LGPS | Li-In 상대극 계면에서 SE 환원이 일어났다고 하지 않는다** — 재인용 명제(LGPS 0.6 V 변화)와 영점을 나란히 놓은 산술까지. **23호가 두 값 중 어느 것을 옮겼는지 · 64호가 이 종설을 의도했는지 추정하지 않는다.** Takada 1996 · Jung 2008 에 무엇이 인쇄돼 있는지는 이 편까지 미열람이다(뒤에 Takada 1996 은 108호로 열람 — Jung 2008 은 그대로).

- ★ **2026-09-29 (84호)**: **±전류 중점 +0.003–0.006 V 를 In 영점의 ASSB 측정으로 쓰지 않는다** — 리튬화 ↔ 탈리튬 스텝의 비대칭 동역학(Li 쪽 스트리핑 ↔ 도금)이 섞인 우리 화소 판독이다. **NMC\|SE\|In 곡선이 환산 없이 그려졌다고 단정하지 않는다** — 환산 여부가 미인쇄라는 것까지다. 그리고 **상대극 교체의 같은 감쇠를 저항 몫의 배정으로 쓰지 않는다** — 셀 4 EIS 가 없다.

- ★ **2026-09-29 (86호)**: **86호 창을 2.62–4.22 V vs Li 로 확정하지 않는다** — 0.62 · 0.600 규약 둘 다 우리 가정이고 지면에 환산값이 없다. **Ra 가 In 계면이라고 하지 않는다** — 2전극 배정 선언이다. "92.7 %" 가 틀렸다고도 하지 않는다 — 창이 다르다는 것까지다.

- ★ **2026-10-02 (97호)**: **97호 압력 계수(0.122 mV MPa⁻¹)를 Li-In 영점의 보정 상수로 쓰지 않는다** — 셀 하나 · 오름 램프 · LTO 무변형 가정 · 25 °C 의 값이고 결정학 예측(7.89)보다 ×1.5 크다(비가역 · 하중 성분 미분리). 압력 기준 칸을 평탄 조건에 올리는 것은 결정 대기다.

- ★ **2026-10-03 (104호)**: **그림 2 실험 점을 Li 기준 환산값으로 확정하지 않는다** — 시작 전압 4.05 V 의 크기에서 그렇게 읽힐 뿐 지면에 환산이 없다. **모형의 '음극 전위 0' 을 InLi 영점이 0.62 V 가 아니라는 근거로 쓰지 않는다** — 모형 단순화이지 측정이 아니다.

- ★ **2026-11-17 (107호)**: **0.600 V 를 이 셀의 측정 영점으로 쓰지 않는다** — 인용(42호) · 상수 환산이고, SI-1 f(V,t) 는 양극 자가방전과 영점 표류의 합이다. **20 mV ↔ D ×2.0–2.3 을 이 편 결론의 오류로 쓰지 않는다** — 영점 선택이 같은 전위 대조에 걸린다는 민감도까지다.

- ★ **2026-11-17 (108호)**: **고체 창(≈3.4–47 at% · ≈9 mV)을 argyrodite · LPS 셀의 값으로 쓰지 않는다** — Li₃PO₄–Li₂S–SiS₂ 유리 · 온도 · 압력 미인쇄 · n = 1 · 우리 그림 판독이다. **Ag 선 기준 평탄(0.57–0.62 / 0.72–0.78 V)을 In 분극의 크기로 쓰지 않는다** — 기준극 전위가 지면에 없다. 그리고 **'0.62 V' 를 Takada 1996 의 인쇄값으로 인용하지 않는다** — 그 지면의 숫자는 그림 판독뿐이다.

## 관련
- [[assb-contact-loss-vs-lampe]] — 닻. 이 페이지는 그 카드의 **Q5** 와 "아직 모르는 것 2"
- [[assb-apparent-capacity-decomposition]] — 3항 분해에 네 번째 항(컷오프)이 붙는 자리
- [[assb-lampe-contact-product-degeneracy]] — 17호 `[인쇄]` "deconvolution … severely
  complicated by **overlapping anode impedance**" 가 그 페이지의 배정 문제에 항을 더한다
- [[assb-stack-pressure-operating-window]] — `E_CE(P)` 가 비어 있던 칸 (첫 값은 97호 압력 계수 — 셀 하나)
- [[anode-free-li-inventory-accounting]] — CE 를 `LLI` 대리로 쓰는 통로의 오염
- [[fitting-degeneracy]] — 기준 이동이 `LLI` 와 같은 모양이라는 것이 왜 축퇴인가
