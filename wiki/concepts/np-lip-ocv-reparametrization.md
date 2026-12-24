---
title: N/P·Li/P 재매개화와 2 자유도 정리
description: "The SOC-normalized full-cell OCV shape is governed by exactly two ratios, so LLI/LAM_PE/LAM_NE enter it only projectively — Lin & Khoo 2024"
created: 2026-09-03
updated: 2026-12-24
type: concept
tags: [battery, degradation, research]
sources: [raw/papers/asheruddin2025_phantom-lam-lli-ir-hysteresis-dma.md, raw/papers/lin2024_ocv-degradation-mode-identifiability.md, raw/papers/birkl2017_degradation-diagnostics-ocv.md, raw/papers/dubarry2012_synthesize-degradation-modes.md, raw/papers/schaeffer2024_nullspace-regularization-interpretation.md, raw/papers/cui2024_electrode-utilization-formation-cycle-life.md, raw/papers/marongiu2016_lfp-onboard-capacity-halfcell.md, raw/repositories/2026-10-01-pyprobe-shape-only-on-synthetic-truth.md]
confidence: high
explored: false
verificationStatus: verified
verifiedAt: 2026-12-24
verifiedBy: agent
claimType: theoretical
evidenceScope: multi-source-primary
---

# N/P·Li/P 재매개화와 2 자유도 정리

## 정의

전극별 OCP 두 개를 붙여 full-cell OCV 를 만들 때, 전하 보존은 두 전극 SOC 를
**직선 하나**로 묶는다 (Lin & Khoo 2024, 식 7):

```
z⁺(z⁻) = z₀⁺ − r_N/P · z⁻
     r_N/P = Q̂⁻_max / Q̂⁺_max        (N/P 비 — 기울기)
     z₀⁺   = Q̂^Li_max / Q̂⁺_max      (Li/P 비 — 절편)
```

세 SOH 파라미터 `(Q̂^Li_max, Q̂⁻_max, Q̂⁺_max)` 는 각각 LLI · LAM_NE · LAM_PE 와
`X = 1 − Q̂/Q̂_ini` 로 1:1 대응한다 — **이 저장소
(`degradation-degeneracy/docs/07_LAM_LLI.md`)의 정의와 같은 형태다.**

이 매개화의 성질 셋 (`[인쇄]`, 원전 §2.2–2.3):
- **컷오프 전압 무관** — `r_N/P`, `z₀⁺` 를 정의하는 데 `U_min`·`U_max` 가 안 쓰인다.
- **pristine 무관** — 초기 셀 상태를 몰라도 정의된다 (퍼센트 표기와 정반대).
- **독립** — [[birkl-ocv-degradation-diagnostic]] 의 4개 전극 SOC 한계 + 제약 2개,
  Mohtat 2019 의 4개 + 제약 1개와 달리 제약이 없다. 원전은 그 제약된 매개화들을
  `[인쇄]` "non-independent parameters, of which the **redundancy** complicates
  their estimation" 이라고 비판한다.

`[해석]` **원전이 몰랐던 더 극단적인 사례가 있다** (2026-09-03 추가): Marongiu
et al. 2016 (*J. Power Sources* **324**, 158–169) 은 같은 창 좌표 4개를
**모드 5개로, 제약 0개로** 매개화한다 — 여분이 **2차원**이고 그것을 등식이
아니라 **모드 3개를 0으로 놓아** 죽인다. 계보 전체를 자유도·제약 축으로 나란히
놓은 표는 [[halfcell-window-parametrization-lineage]]. 그 페이지가 여분 처리
방법이 **등식 / 0-고정 / 애초에 안 만들기** 셋뿐임을 정리하고, Marongiu 식
(2)–(5) 의 null 2차원을 닫힌 형태로 풀어 **Birkl 의 3-파라미터 좌표가 정확히 그
몫공간**임을 확인한다.

## ★ 2 자유도 정리 (이 페이지의 핵심)

`[인쇄]` 원전 §2.3: "the shape of an OCV curve, or the SOC-based OCV, is **only
governed by two degrees of freedom** … a certain ratio LLI ∶ LAM⁻ ∶ LAM⁺ **does
not correspond to a unique shape of OCV** … it is the ratio
(1−LLI) ∶ (1−LAM⁻) ∶ (1−LAM⁺) … which will **uniquely determine** the OCV shape."

식 (16) 이 다리다:

```
r_N/P = r_N/P,ini · (1 − LAM_NE)/(1 − LAM_PE)
z₀⁺   = z₀⁺,ini   · (1 − LLI)  /(1 − LAM_PE)
```

**따라오는 정확한 null 방향** (`[해석]` — 재료는 전부 `[인쇄]`):

> 임의의 `c > 0` 에 대해 `(1−LLI, 1−LAM_NE, 1−LAM_PE) → c·(1−LLI, 1−LAM_NE, 1−LAM_PE)`
> 는 `r_N/P` 와 `z₀⁺` 를 동시에 불변으로 두므로 **SOC 정규화 full-cell OCV 곡선을
> 글자 그대로 동일하게** 만든다.
>
> 특히 pristine 에서 출발하면: **`LLI = LAM_PE = LAM_NE = x` 인 모든 `x` 에 대해
> 곡선 형상이 pristine 과 완전히 같다.** 달라지는 것은 총용량뿐이며 정확히 `1−x` 배다.

이것은 노이즈·최적화와 무관한 **모델 자체의 성질**이므로 국소가 아니라 구조적이다
— [[fitting-degeneracy]] 가 말하는 flat valley 의 **닫힌 형태 한 방향**이다.
[[dubarry-mechanistic-mode-synthesis]] 가 준 `{LAM_liNE = x} ≡ {LAM_deNE = x,
LLI = LR·x}` 와 같은 계보이되 더 일반적이다.

**축퇴가 아닌 부분도 적어야 한다**: 총용량 `Q̂max` 은 이 방향을 따라 변하므로,
**형상 2 + 측정 총용량 1 = 3** 으로 세 모드가 원리적으로는 복원 가능하다.
문제는 원리가 아니라 **조건수**이고, 원전 Fig. 9 가 LFP 셀에서는 그것이 대부분의 조건에서 매우
나쁘다는 것을 보여 준다 (NMC 셀은 훨씬 낫다).

### 이 방향을 그리는 법은 다른 문헌에 있다 (2026-09-03 추가)

원전은 이 방향을 **인쇄만 하고 그리지 않는다** (오차공분산 `C_θ` 를 계산해
놓고 `sqrt(diag)` 만 그린다). 그 그림을 그리는 기계는
[[nullspace-coefficient-interpretation]] (Schaeffer et al. 2024) 에 있다 —
식 (19) 의 `γ`-완화 사영과 "직교 성분 대조" 그림. **두 페이지는 짝이다:
여기가 *무엇을* 그릴지, 저기가 *어떻게* 그릴지.** 절차는
[[fitting-degeneracy]] 의 "그 방향을 그리는 법" 절에.

`[해석]` 두 문헌은 서로를 인용하지 않는다. 어휘가 갈라져 있기 때문이다 —
Lin 은 `identifiab*` 26회 / `nullspace` **0회**, Schaeffer 는 `nullspace`
69회 / `identifiab*` **0회**. 같은 수학적 대상의 두 이름이다.

## 파생 도구 — 전극 DV fraction `λ±`

```
λ⁺ = (dU⁺/dQ̂⁺) / (dU⁺/dQ̂⁺ + dU⁻/dQ̂⁻) ∈ [0,1],   λ⁻ = 1 − λ⁺
```

full-cell 미분전압에 대한 **PE 의 기여 비율**. 컷오프에서의 값 `λ⁺_l`(방전 종료)
`λ⁺_u`(충전 종료) 가 **모든 감도 gradient 의 공통 인자**로 들어간다 (식 31).
`λ⁺_l ≈ 1` ⇔ PE-limited discharging, `≈ 0` ⇔ NE-limited discharging.

`[해석]` **`λ±` 는 관측 가능한 feature 가 아니다** — 반쪽전지 OCP 를 알아야
계산되는 모델 내부량이다. full-cell 곡선만으로 계산되는
[[pvs-sev-degradation-mode-features]] 의 PVS 와 혼동하면 안 된다.

## 네 regime (Highlight 4)

`Li/P` 와 `Li/N` 이 각각 1 보다 큰지로 나뉜다. 총용량의 세 감도가 극한값을 갖는다
(식 47, Table 4·5):

| regime | 조건 | 이상 `Q_max` | `∂Q̂max/∂Q̂^Li` | `∂Q̂max/∂Q̂⁻` | `∂Q̂max/∂Q̂⁺` |
|---|---|---|---|---|---|
| Ⅰ Li 과잉 | Li > N, P | `N+P−Li` | **→ −1** | → 1 | → 1 |
| Ⅱ NE 과잉 | N > Li > P | `P` | → 0 | → 0 | → 1 |
| Ⅲ PE 과잉 | P > Li > N | `N` | → 0 | → 1 | → 0 |
| Ⅳ Li 부족 **(전형)** | Li < N, P | `Li` | **→ 1** | → 0 | → 0 |

regime Ⅰ 의 `−1` 은 `[인쇄]` "loss of lithium inventory in such scenarios
**will boost the total capacity**" — 리튬이 너무 많으면 움직일
자리가 없다. 원전은 이 regime 을 `[인쇄]` "a normal cell **rarely falls into**"
라고 적는다 (사전리튬화 셀에서만).

**⚠ 인용 주의**: 이 표는 **총용량의 감도**이지 식별 가능성 지도가 아니다. 원전
Table 4 캡션은 "**only** identifiable" 이라고 쓰는데 같은 문장의 본문판(§2.7)은
"**highly** identifiable" 이다. 원전 Fig. 9(d) 에서 `∂Q̂max/∂Q̂⁻ → 0` 인 regime 인데도
`Q̂⁻` 가 넓게 식별 가능하다 — **곡선 형상이 준 정보**다. 표는 필요조건도
충분조건도 아니다.

## 이 위키에서의 적용

- **[[fitting-degeneracy]]** 에 닫힌 형태 null 방향 하나를 공급한다 (수치로 찾던
  것의 해석해).
- **[[22p-physics-or-degeneracy]]** — 22p 세 값을 식 (16) 에 넣으면 형상 정보가
  스칼라 하나로 축소된다. 그 카드 Evidence For 참조.
- **[[pvs-sev-lli-lampe-separability]]** — "관측을 늘리면 갈리는가" 에 대해,
  **같은 정규화 곡선에서 파생된 관측은 2 자유도를 넘을 수 없다**는 상한을 준다.
- 우리 창 좌표와의 사영 대응 (`[해석]`, 미검증):
  `z₀⁺ ↔ (β_NE − β_PE)/α_PE`, `r_N/P ↔ α_NE/α_PE`.
- **실셀 DMA 논문을 읽을 때의 첫 물음** (2026-10-06): SOC 를 RPT 마다 자기 용량으로 정규화했다면 셋째 자유도 (공통 인수) 를 무엇으로
  닫았나. Asheruddin N 2025 (`raw/papers/asheruddin2025_phantom-lam-lli-ir-hysteresis-dma.md`, PyProBE 도구) 는 "cycle-local SoC" 와
  "`Q_FC = 1` 로 정규화" 만 적고 절대 용량이 모드 계산에 어떻게 들어가는지 쓰지 않는다 — 보고된 LLI 가 SoH 감소와 같은 크기로 자라
  절대 용량을 쓴 것으로 보일 뿐이다 (`[도표·해석]`). 체크리스트는 [[pocv-nonequilibrium-mode-bias]].

## ★ 우리 좌표에서의 수치 검증 (2026-09-03, Phase 1c)

`[해석]` 이 페이지는 지금까지 null 방향을 **인쇄만 하고 확인하지 않았다.**
satellite `mode-observability` Phase 1c 가 우리 합성 격자에서 그것을 쟀다
(`mode-observability/docs/PHASE1C_NOTES.md`, 정본은 `results/phase1c/` CSV —
아래 값은 사본이다). 우리 곡선은 **PyBaMM DFN · 유한 전류**이고 이 정리는
**순수 열역학**이므로 완전 일치는 애초에 기대하지 않는다.

| 물음 | 결과 |
|---|---|
| 총용량이 `(1−x)` 배인가 | **그렇다** — 상대오차 최대 **0.220 %** (부호 한쪽 · x 에 단조) |
| SOC 정규화 곡선이 불변인가 | **아니다** — `max\|ΔV\|` 가 x 에 비례하며 **0.417 mV per 1 %p** |
| 깨짐의 방향이 하나인가 | **그렇다** — `ΔV/x` 프로파일이 상관 **0.9911 이상**으로 겹치고 `x_norm = 0.839` (3.2785 V) 한 점에 몰린다 |
| `JᵀJ` 의 `u_min` 이 `(1,1,1)/√3` 인가 | **12.04° 안에서 일치** (`cos = 0.977999`) — 2026-09-04 정정: 점 추정이라 "이 측정의 분해능 안에서 Lin 의 방향과 같다" 까지만 쓴다 (각은 Phase 1h · 1k 까지 1.2°–21.9° 에 흩어진다) |

**그러나 조건수가 18.2 뿐이다** (특이값 0.689 / 2.786 / 12.571). 진짜 null 이면
무한이므로 이 방향은 **평평하지만 0 이 아니다.** 그래서 판정이 잡음으로 옮겨간다 —
우리 격자 잡음층 σ = 1.002 mV / 5.006 mV 와 대조하면 **σ = 5 mV 에서 null ray
전체가 x = 20 % 까지 묻히고**, σ = 1 mV 에서도 x ≤ 6 % 는 묻힌다.

`[해석]` 그러므로 이 정리를 우리 맥락에 옮길 때 방어할 수 있는 문장은
**"구조적으로 불가"** 가 아니라 **"우리 잡음 수준에서 불가"** 다. 두 문장을
섞으면 안 된다. `u_min` 이 `(1,1,1)` 에서 **LAM_NE 쪽으로 기운** 것(0.395 vs
0.577)은 유한 전류와 음극 제한(개별 감도 3.64 vs 9.32·8.13 V/단위)이 함께
작용한 것으로 읽히며, **둘의 몫은 이 분석으로 갈리지 않는다** — 무전류 OCV
곡선으로 같은 계산을 해야 한다 (→ 2026-09-04 Phase 1j 가 했다: 전류를 빼도 기울기가 남는다 — 전류가 아니라 창 모델의 구조에서 온다).

## 한계 (원전이 스스로 적은 것)

- 반쪽전지 OCP 가 **노화에 불변**이라는 가정. 결정구조 변화·리튬 플레이팅 미포함.
- **복합전극(Si/Gr)을 명시적으로 범위 밖에 둔다** — 우리 셀의 기본 구성이다.
- **동역학 없음.** 총용량 `Q̂max`(열역학)과 충·방전 용량(동역학+프로토콜)의 구분을
  §1 에서 강조하며, 후자와 혼동하지 말라고 적는다.

## 실측 원조 — "전극 이용범위" 는 이 직선을 컷오프에서 잰 값이다 (2026-09-03 추가)

Cui et al. 2024 (*Joule* 8, 3072–3087) 가 정의하는 "utilization range of an electrode"
`[인쇄]` "the utilization range of an electrode is determined by its SOC at
full-cell top of charge (4.4 V) and bottom of discharge (3 V)" 는 이 정리의
`z⁺(z⁻) = z₀⁺ − r_N/P·z⁻` 직선을 **풀셀 컷오프 전압 두 점에서 평가한 값과
같은 대상**이다 — 다만 Lin 은 순수 열역학 모형으로 그 값을 유도하고, Cui 는
**해체한 전극의 half-cell 을 실측해 DVA(4-파라미터 적합, `Q_NE, Q_PE, SOC_NE,0,
SOC_PE,0`)로 역산**한다. 상세: `raw/papers/cui2024_electrode-utilization-formation-cycle-life.md` §2 질문①.

이 논문은 또한 이 위키가 처음 마주친 **N/P 고정·Li/P 만 이동하는 실측 사례**를
준다 — 셀 설계로 `N/P = 1.16` 고정(Table 1), 형성 프로토콜(특히 형성 전류)이
움직이는 것은 `Q_Li`(∝ `z₀⁺`) 하나뿐이다(`[인쇄]` "A lower post-formation Li
inventory results in a shift in electrode-specific utilization"). `[해석]`
이것은 이 페이지의 `(1,1,1)` null 방향과는 **다른** 방향이다 — 형성은 세
모드를 같은 비율로 밀지 않고 `z₀⁺`(주로 LLI) 하나만 특정적으로 민다. 즉
실제 셀이 pristine 이후 처음 관측되는 지점(형성 직후)은 이 정리의 flat
방향 위가 아니라 `z₀⁺` 축 위에 있을 개연성을 실측이 준다 — 정량 검증은
미실행.

**주의(범위 한정)**: Cui 의 `Q_PE, Q_NE, Q_Li` 는 **형성 직후 단일 시점의
절대량**(Ah)이고, 이 페이지·우리 프로젝트가 쓰는 `LLI, LAM_PE, LAM_NE` 는
**pristine 대비 사이클링에 따른 손실 비율**이다. 비교 기준(=사이클링 전
pristine 값)이 Cui 원문에 없으므로 **정량 환산식은 없다** — 정의의 대응만
확인됐고 수치 변환은 안 된다.


## 수치 확인 (2026-10-01 · 우리 합성 truth × PyProBE)

[[pyprobe]] 에 우리 PyBaMM 합성 truth 를 넣고 **용량 열만** 바꿔 보았다 (`raw/repositories/2026-10-01-pyprobe-shape-only-on-synthetic-truth.md`). 적합된 전극 창 4 개는
용량과 무관하게 같고 (형상이 정한다), 모드는 용량이 없으면 `1 − (1 − mode_true)/SOH_true` 로 되감긴다 — 세 모드가
똑같이 10 % 줄어든 조건은 **0 / 0 / 0** 으로 보인다 (LLI 0.10 단독은 LLI −0.025 · LAM_pe −0.137 · LAM_ne −0.161). 이 정리가
말하는 "형상은 2 자유도" 가 공개 도구에서 그대로 나온 것이고, 세 번째 자유도 (공통 인수) 는 **절대 용량 한 숫자**가 닫는다.
우리 파이프라인이 용량을 쓰는 방식이 그래서 결과를 좌우한다 ([[fitting-degeneracy]] · [[22p-physics-or-degeneracy]]).

## 관련
- [[halfcell-window-parametrization-lineage]]
- [[nullspace-coefficient-interpretation]]
- [[fitting-degeneracy]]
- [[birkl-ocv-degradation-diagnostic]]
- [[dubarry-mechanistic-mode-synthesis]]
- [[22p-physics-or-degeneracy]]
- [[pvs-sev-lli-lampe-separability]]
- [[pyprobe]]
