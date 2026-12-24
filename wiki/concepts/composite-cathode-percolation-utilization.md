---
title: 복합양극 퍼콜레이션 이용률 (utilization level)
description: "Bielefeld 2019 utilization level θ = V_c/V_ν as the geometric surrogate for ASSB composite-cathode contact loss, its units, closed forms, and its own irreducible width"
created: 2026-09-16
updated: 2026-12-24
type: concept
tags: [assb, battery, degradation, dem-mpm, research]
sources: [raw/papers/han2021_single-vs-polycrystalline-nca-sulfide-halide-se.md, raw/papers/kim2017_infiltration-solution-processable-se-conventional-electrodes.md, raw/papers/neumann2020_interfacial-effects-thiophosphate-assb-model.md, raw/papers/bielefeld2023_useful-models-ssb-simplicity-perspective.md, raw/papers/minnmann2022_designing-cathodes-cam-ssb-perspective.md, raw/papers/kim2023_argyrodite-coated-ncm-normal-pressure-assb.md, raw/papers/wang2024_fast-kinetics-hierarchical-catholyte-anode-design-ssb.md, raw/papers/jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm.md, raw/papers/schlautmann2023_lpscl-particle-size-distribution-composite-transport.md, raw/papers/shi2020_particle-size-ratio-cathode-utilization-assb.md, raw/papers/davis2021_operando-microscopy-graphite-lpscl-composite-current-focusing.md, raw/papers/naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map.md, raw/papers/minnmann2021_charge-transport-bottlenecks-tlm-ncm622-lpscl.md, raw/papers/chen2013_sofc-miec-composite-electrode-percolation-theory.md, raw/papers/nam2018_dry-vs-slurry-mixed-electrodes-binder-gitt-coverage.md, raw/papers/zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb.md, raw/papers/bielefeld2020_effective-ionic-conductivity-binder-composite-cathode.md, raw/papers/bielefeld2022_voids-kinetics-morphology-composite-cathode-fem.md, raw/papers/hlushkou2018_void-space-ion-transport-composite-cathode.md, raw/papers/bielefeld2019_microstructural-modeling-assb-composite-cathode.md, raw/papers/clausnitzer2023_optimizing-composite-cathode-structure-resolved.md, raw/papers/liu2024_grain-level-chemo-mechanics-composite-cathode-degradation.md, raw/papers/shi2020_mechanical-degradation-assb-cathode.md, raw/papers/rahman2024_sbms-rul-solid-state-batteries.md, raw/papers/strauss2018_cathode-particle-size-inactive-fraction-assb.md, raw/papers/stavola2023_lithiation-gradients-tortuosity-thick-nmc111-argyrodite.md, raw/papers/zhou2025_tailored-cathode-microstructure-low-pressure-assb.md]
confidence: medium
explored: false
verificationStatus: verified
verifiedAt: 2026-12-24
verifiedBy: agent
claimType: mixed
evidenceScope: multi-source-primary
---

# 복합양극 퍼콜레이션 이용률 (utilization level)

> `assb` 축의 첫 개념 페이지다. 닻은 [[assb-contact-loss-vs-lampe]].
> 수치의 정본은 원문 PDF 이고, 이 페이지의 값은 **사본**이다 — 인용 근거로 쓰지 않는다.
>
> **2026-09-16 갱신 (`assb` 3호 Liu 2024)**: 3호의 "contact loss" 는 **이 `θ` 와 같은
> 양이 아니고 변환도 안 된다** (§"3호는 이 `θ` 와 변환되지 않는다"). 대신 **`θ` 를
> 떨어뜨릴 구동력**과 그것이 **(양극 × 전해질) 쌍의 함수**라는 것을 준다.
>
> **2026-09-16 갱신 (`assb` 2호 Clausnitzer 2023)**: ① 이 `θ` 와 **정확히 같은 양**이
> 두 번째 논문에 다른 이름으로 있다 (§"두 논문의 좌표 대조"). ② 그러나 이 페이지가 세운
> 곱셈 `Q_apparent = θ_AM · Q_material` 은 **충분하지 않다** — 항이 하나 더 있고
> 그것은 [[assb-apparent-capacity-decomposition]] 에 있다.
>
> **2026-09-16 갱신 (`assb` 4호 Shi 2020 — 읽은 순서로 첫 실험 논문)**: ★ **이 양의 실측 대응물이
> 처음 들어왔다. 그리고 곱셈 형태를 6 배로 배반한다** (§"4호는 실측을 줬는데 …" · 2026-12-24: 겉보기 값이다 — 크기는 그 절의 넷째 설명 때문에 확정하지 않는다).

## 정의

Bielefeld, Weber, Janek (2019) 의 **식 (6)**:

```
θ = V_c / V_ν
```

`ν` = 고상 성분(AM 또는 SE), `c` = 그 성분이 속하는 **퍼콜레이팅 전도 클러스터**.
즉 **"퍼콜레이팅 클러스터에 속한 성분 부피 / 그 성분의 전체 부피"**, 무차원 %.

- **AM** 은 **전자** 클러스터에만 배정된다 (SE 는 단일 이온 전도체라 전자 전도도 무시).
  클러스터는 **집전체 쪽 경계면**에서 자란다.
- **SE** 는 **이온** 클러스터에만 배정된다 (AM 의 이온 전도도는 5–6 자릿수 낮다고 가정).
  클러스터는 **분리막 쪽 경계면**에서 자란다.
- 판정은 **Hoshen−Kopelman** 클러스터 알고리즘. **접촉 저항·수축 저항은 명시적으로 배제**
  → `θ_AM` 은 쓸 수 있는 AM 의 **상한**이다.

⚠ 원문 §RESULTS 의 **산문**은 `θ` 를 "클러스터에 속한 부피와 **속하지 않은** 부피의 비"
라고 쓰지만, 그림에서 `θ` 가 100 % 로 포화하므로 **식 (6) 이 맞고 산문이 틀렸다**
(digest §10 불일치 2).

### 짝이 되는 양

| 기호 | 정의 | 단위 |
|---|---|---|
| `A_spec` | 한 클러스터의 표면적 / 구조 부피 | m²/m³ |
| **`A_spec,a`** | **이온 클러스터 ↔ 전자 클러스터 계면적** / 구조 부피 — "리튬 삽입에 실제로 쓸 수 있는 면적" | m²/m³ |
| `A_spec,geo` | 기하 상한 `= 6 g^V_AM / d` (식 7) | m²/m³ |
| `p_c` | 퍼콜레이션 임계 — **10 배열 평균 `θ_AM` 이 40 % 가 되는 `g^V_AM`** (40 % 는 임의 문턱) | vol% |

`[해석]` `θ_AM` 이 **열역학적 용량**(얼마나 많은 AM 이 쓰이는가)에 대응한다면
`A_spec,a` 는 **동역학**(얼마나 빨리)에 대응한다. 원문은 **둘 다 전압으로 번역하지 않는다.**

## ★ 3호(Liu 2024)는 이 `θ` 와 **변환되지 않는다** (2026-09-16 추가)

`assb` 3호(`raw/papers/liu2024_grain-level-chemo-mechanics-composite-cathode-degradation.md`)
도 "contact loss" 를 말하지만 **다른 양을 잰다**. 변환이 안 되는 이유 셋:

| | 1호·2호 | **3호 (Liu 2024)** |
|---|---|---|
| 길이척도 | **전극** (두께 20–140 / 50 µm, 수천 입자) | **이차입자 1 개**(2–12 µm)가 균질 전해질 블록에 박힘 (`[도표]` Fig. S1) |
| 접촉 손실의 좌표 | `θ` / `Connectivity` — **무차원 분율** | **계면 최대주응력** — **GPa** |
| 파괴·디본딩 | 없음 | **없음** (`[인쇄]` "does not explicitly account for mechanical fracture") |

1. **분모가 없다.** `θ` 는 분율이라 "전체 활물질" 분모가 필요한데 3호의 RVE 는 입자
   **1 개**이고 `[인쇄]` "assumed to be connected to the current collector **via the carbon
   binder**" — 즉 **`θ_AM ≡ 1` 인 세계**다.
2. **차원이 다르다.** 응력(Pa) → 분리 분율(무차원)에는 **파괴 판정 규칙**(임계 응력·
   에너지 방출률·계면 인성)이 필요한데 3호에 없다. 논문 스스로 cohesive zone /
   phase-field damage 를 **앞으로 넣을 것**으로 나열한다.
3. **경계조건이 반대다.** 1·2호는 SE 를 **이온 전도 매질**로만 보고 역학이 없다.
   3호는 SE 를 **역학 매질**로만 본다 — `[인쇄]` "Li-ion transport inside the solid
   electrolyte is **not considered explicitly**". **두 모델은 서로의 영점에서 작동한다.**

★ `[해석]` 그래서 3호의 기여는 `θ` 가 아니라 **`θ` 를 떨어뜨릴 구동력**과, 그 구동력이
**무엇의 함수인가**다:

> **`θ` 는 양극만의 성질이 아니다.** `[도표]` Fig. 4f·7c: 같은 양극·같은 운전조건에서
> 전해질 Young 률을 **1 → 30 → 150 GPa** (폴리머 → 황화물 → 산화물)로 바꾸면 계면
> 최대주응력이 **≈0.035 → 0.26 → 0.38 GPa (리튬화) · ≈0.045 → 0.35 → 0.55 GPa (탈리튬)**, 벌크 응력은
> **≈+0.54 → −0.2 → −1.5 GPa** (리튬화) 로 부호까지 뒤집힌다 (그림 4f 를 다시 쟀다 · 2026-12-24). 율(0.25C–5C)에 따른 산포는 그에 비해
> **작다** — `[인쇄]` "the reduction of the discharge rate is **not a solution**".

→ 이 페이지의 닫힌 형태(식 8, `A_spec` 멱법칙)에는 **SE 물성이 하나도 없다.**
`θ` 를 열화 축으로 쓰려면 **(양극 × 전해질) 쌍마다 다시 재야 한다.**

## ★★ 4호(Shi 2020)는 실측을 줬는데, 그 실측이 이 곱셈을 배반한다 (2026-09-16 추가)

`assb` 4호(`raw/papers/shi2020_mechanical-degradation-assb-cathode.md`)는 이 계보에서 읽은 순서로
**첫 실험 논문**이다 (FIB-SEM 토모그래피, NMC532+LZO / 비정질 LPS / CNF / In 음극).
접촉 손실을 **무차원 분율**로 준다 — 3호의 응력(GPa)과 달리 **차원은 맞다**.
그러나 **같은 양은 아니고, 그 사상이 미정이다**:

| | **1호·2호 (`θ` / Connectivity)** | **4호 (Shi 2020)** |
|---|---|---|
| 차원 | **부피** 분율 (클러스터 AM 부피 / AM 전체 부피) | **면적** 분율 (`A(NMC ∩ void) / A(NMC 전체)`) |
| 판정 | **Hoshen–Kopelman 퍼콜레이션** — 집전체/분리막까지 **경로**가 잇는가 | **국소 인접만** — 이 픽셀이 void 에 닿았는가. `percolat*` **0 회** |
| 분모 | AM 전체 부피 | NMC 전체 **표면적**. ⚠ **NMC–NMC 접촉도 "with contact"** 로 센다 (Li⁺ 경로가 아닌데) — 과소평가 방향 |
| 출처 | 계산 (합성 미시구조) | **실측** (FIB-SEM 50 nm 슬라이스 + Weka ML 4상 분할) |
| **시간축** | **없다** | **★ 있다 — 사이클 0 / 10 / 50** |

`[인쇄]` 4호의 값: **접촉 손실 면적 10.4 %** (50 사이클) ·
void 부피분율 **2.87 → 3.23 → 9.50 vol%** (0 / 10 / 50 사이클).

### ★★ 6 배 간극 — 면적 분율을 `θ_AM` 자리에 선형으로 넣으면 안 된다

4호는 같은 셀 계열에서 **300 MPa 재가압으로 용량을 되돌린다**:
`[인쇄]` 129 → (50 사이클) `[도표]` ≈2 → (재가압) **80 mAh g⁻¹**.
`[재현]` **되돌아온 몫 ≈60.5 %p**.

> 곱셈 `Q_apparent = θ_AM · Q_material` 에 면적 분율을 그대로 넣으면
> `θ_AM = 0.896` → 용량 손실 **10 %** 여야 한다. 실제 가역분은 **60 %p** 다.
> **≈6 배.** (원문은 두 수를 나란히 놓고도 **한 번도 비교하지 않는다** — 4호 digest D9.)

`[해석]` 가능한 설명 넷(넷째는 2026-12-24 추가), **논문은 어느 것도 검증하지 않는다**:
1. **면적 → 부피 사상이 비선형(문턱)이다.** 4호 자신이 근거를 준다 —
   `[인쇄]` 접촉 손실이 입자 **한쪽에 몰리면** "all the Li ions … have a **much
   larger distance to travel**", 균일 분산이었다면 "diffusion gradients … would
   **rapidly fade out**". → **같은 면적이라도 분포에 따라 용량 영향이 다르다.**
2. **라벨과 관측이 다른 셀에서 왔다** (4호 digest D10 — 토모그래피 3 셀의 용량이
   **한 번도 보고되지 않는다**).
3. **회복분이 양극이 아니다** — `[도표]` 회복은 음극 쪽 `R_LF` 에서 65 %,
   양극 쪽 `R_MF` 에서 **23 %** 다 ([[assb-pressure-reapplication-separation-test]]).
4. ⚠ **회복분에 분극(`η`) 몫이 섞였다** (2026-12-24) — `[재현]` 50 사이클째 저항 합 ≈118 kΩ(방전 끝에서 잰 적합값) × ≈0.025 mA ≈ 3.0 V 가
   전압창 2.3 V 보다 크다. 그러면 ≈6 배는 곱셈 형태만의 실패가 아니라 두 항이 섞인 비다 — **크기를 확정하지 않는다.**

★ **이것은 DEM 라벨 계획에 직접 걸린다**: DEM 이 싸게 주는 것도 대개 **접촉 수·
접촉 면적**이지 퍼콜레이션 부피분율이 아니다. **두 양 사이의 사상을 우리가 만들어야
한다** — 그리고 4호는 그 사상이 **선형이 아닐 수 있음**을 보였다(회복분에 분극 몫이 섞였을 수 있어 4호만으로는 확정하지 못한다).

### 그리고 이 실측 라벨에도 폭이 없다

- `error bar` · `standard deviation` · `uncertain*` · `replicate` · `seed`
  **전부 0 회** (본문+ESI). 조건당 **셀 1 개 · 구조 1 개**. → `assb` **4/4 편 연속.**
- **분할 정확도 수치가 없다.** ESI 가 Fig. S3 을 "showing the accuracy" 라 부르지만
  혼동행렬·검증셋·정확도 %가 없고, `[도표]` Fig. S2 에서 **CNF 와 LPS 회색도가 크게
  겹친다.** ESI 스스로 `[인쇄]` 오분류가 "especially within the **boundaries**" 에서
  난다고 적는다 — **접촉 손실은 정확히 그 경계에서 재는 양이다.**
- **해상도 바닥이 미명시**(슬라이스 50 nm·"sub-100 nm" 만, 면내 화소 없음)이고
  논문 스스로 `[인쇄]` "very small microfractures … **undetectable by the
  tomography**" 라 적는다 → **10.4 %·9.50 % 는 바닥 없는 하한이다.**

### ✅ 그래도 시간축이 처음 들어왔다 — 그런데 부드럽지 않다

`[인쇄]` 4호 결론: "mechanical degradation **does not progress gradually** …
the majority of the void formation and contact loss **likely occurs at later cycles
and over a short period**." `[도표]` void 2.87 → 3.23(10 사이클, +0.36) →
9.50(50 사이클, +6.27).

`[해석]` → **`θ_AM(N)` 을 부드러운 감소 함수(지수·멱)로 매개화하면 원리적으로 못
맞춘다. 문턱/계단이 필요하다.**
⚠ 단 이 결론은 위 "해상도 바닥" 과 충돌한다 — 초기 미세균열이 **안 보인 것**이라면
"후기에 몰린다" 는 **관측의 성질**일 수 있다 (4호 digest D12).
**우리가 싸게 공급할 수 있는 자리**: 검출 한계를 넣은 전방 모형으로 계단이 실재인지
아티팩트인지 가르기.

## 두 논문의 좌표 대조 (2026-09-16 추가)

Clausnitzer et al. 2023
(`raw/papers/clausnitzer2023_optimizing-composite-cathode-structure-resolved.md`, §7)
은 같은 양들을 **다른 이름과 다른 기준**으로 쓴다. 변환표:

| 개념 | Bielefeld 2019 | Clausnitzer 2023 | 변환 |
|---|---|---|---|
| 조성 (고상 기준) | `g^S_AM` | **`SVF_CAM`** (식 3) | **동일** |
| 조성 (전체 부피 기준) | `g^V_AM` | (안 씀) | `g^V = SVF × ρ_S` |
| 공극 | `φ` (공극률) | **`ρ_S`** (density after sintering) | **`ρ_S = 1 − φ`** |
| **이용률 / 연결성** | **`θ = V_c/V_ν`** (식 6) | **`Connectivity = 1 − n_iso/n_tot`** (식 4) | **동일** |
| 활성 계면적 | `A_spec,a` [m²/m³] | `A_act/V_ca` [1/cm] | **`1 m²/m³ = 10⁻² 1/cm`** |
| 굴곡도 | (없음) | `τ` (식 6) | — |
| 유효 전도도 | **(한 번도 계산 안 함)** | `σ_eff` [S/cm] (식 5) | — |

`θ ≡ Connectivity` 인 근거: 두 정의 모두 분모가 **그 상의 전체 부피**, 분자가
**경계면에 연결된 부분**이고, 경계면이 서로 같다 — 전자는 **집전체**, 이온은 **분리막**
(Clausnitzer `[인쇄]` "isolated SE clusters … not connected to the separator" ·
"isolated active material particles are not connected to the cathode current collector").
균일 복셀에서 복셀 수 비 = 부피 비다. → **두 논문의 숫자를 변환 없이 견줄 수 있다.**

⚠ **그러나 닫힌 형태는 옮길 수 없다.** 아래 식 (8) 과 `A_spec` 멱법칙의 적용 조건
("AM 구 · 균일 입도 · 겹침 없음 · SE 3 µm 고정")이 Clausnitzer 구조에서 **전부 깨진다**:
CAM 은 육각판 3 종 + 구 2 종 혼합, SE 는 구 3 종(0.5/1.0/2.5 µm) 다분산, 결합은
Voronoi 기하 소결이다 (2호 digest §4.2).

## 왜 중요한가 — 접촉 손실이 `LAM_PE` 와 섞이는 **곱셈 축퇴**

[[assb-contact-loss-vs-lampe]] 가 묻는 접촉 손실("활물질이 SE 와 닿지 않게 됨 —
물질은 그대로인데 용량이 준 것처럼 보인다")은 이 언어로 쓰면 **`θ_AM` 의 하락**이다.
우리 아핀 창 좌표계(`bms-balancing/docs/ASSB_TRANSFER_NOTE.md` §1)에 얹으면:

```
Q_apparent(PE) = θ_AM(조성, 공극률, 입자크기) · Q_material(PE)
```

`[해석]` → **접촉 손실과 진짜 `LAM_PE` 는 용량 축 스케일 `a_PE` 안에서 곱으로 섞인다.**
OCV 곡선은 **곱만** 본다. 이는 [[np-lip-ocv-reparametrization]] 의 "SOC 정규화 OCV 는
비(比)에만 의존" 과 같은 종류의 닫힌 형태 null 방향이되, `LAM_PE` 축 **안에서** 일어난다.
따라서 물어야 할 것은 "OCV 가 가르는가"(답은 이미 정해져 있다)가 아니라
**"독립 관측 하나를 넣으면 [[near-optimal-set-width-measurement]] 의 폭이 얼마나 줄어드는가"** 다.

### ⚠ 이 곱은 **충분하지 않다** (2026-09-16, `assb` 2호가 준 반례)

Clausnitzer 2023 이 같은 논문 안에서 반례를 준다: `SVF_LCO = 69.4 %`, 소결 밀도 70 %,
입계 저항 무시 → `[도표]` **CAM 연결성 ≈100 %** 인데 **정규화 용량 ≈0.10**.
모든 AM 이 집전체에 붙어 있는데도 90 % 가 안 쓰인다 (이온 쪽 굴곡도·격리와 전류 탓).
→ **항이 하나 더 있다**: `Q_apparent = θ_AM · η(i) · Q_material`.
셋째 항과 그것을 분리하는 시험(율 스윕·이완)은 [[assb-apparent-capacity-decomposition]].

## 인터페이스 사양 — 단위가 어긋나기 쉬운 자리

DEM 산출을 합성 forward model 에 주입할 때 쓸 좌표. **부피분율에 두 종류가 있다.**

| 기호 | 기준 | 어디에 나오나 |
|---|---|---|
| `g^V_AM` | **전체 구조 부피** (공극 **포함**) | 원문 그림들의 **아래 x 축** ("Total fraction of AM") |
| `g^S_AM` | **고상만** (`g^S_AM + g^S_SE = 1`) | 원문 그림들의 **위 x 축** = **"72/28 vol%" 같은 조성 표기** |

변환: **`g^S_AM = g^V_AM / (1 − φ)`** (식 9) · `g^V_AM = (1 − φ)(1 − g^S_SE)` (식 4).

⚠ 원문 **식 (5)** 의 좌변 `g^V_SE` 는 위 규약을 배반한다 — 출력이 전체 부피 기준이 아니라
**SE 하부구조(= AM 이 아닌 부피) 기준**이다. 미시구조 **생성 절차용**이지 보고용이 아니다.

### 닫힌 형태 둘 (적용 조건을 떼지 말 것)

```
p_c = [ 7.83 · ln(d/µm) + 36.67 ] vol%                              (식 8)
A_spec(p − p_c) = 1.73e5 · ((p − p_c)/vol%)^0.41  m²/m³             (Fig. 4 범례)
```

적용 조건: **AM 구·균일 입도·겹침 없음 · SE 볼록다면체 3 µm 고정 · 무탄소·무바인더 ·
전자 클러스터**. 둘째 식의 프리팩터는 **d = 10 µm 전용**이고 원문은 다른 `d` 로의
스케일링을 주지 않는다.

## ★ 이 양 자체가 폭을 갖는다

원문 §전자 전도 (인쇄): 조성·공극률·입자 크기를 **전부 고정해도** 무작위 충전 배열만
바꾸면 임계 근방에서 `θ_AM` 이 **≈30 % 와 ≈70 % 로 이봉(bimodal)** 으로 갈린다 — 폭 ≈40 %p.
Fig. 4 (인쇄): 임계 바로 위(`p − p_c = 1 vol%`)에서 `A_spec` 표준편차가 평균의 **≈±32 %**
(8 배열), `p − p_c = 5 vol%` 에서는 **≈±2 %** 로 줄어든다.

`[해석]` 두 가지가 따라 나온다.

1. **DEM 이 "독립 라벨" 을 준다는 계획은, 그 라벨 자체에 폭을 붙여야 성립한다.**
   액체셀 계열에서 우리가 "라벨에 오차 막대가 없다" 를 비판해 온 것과 같은 규율이
   우리 자신에게 적용된다.
2. **임계에서 멀리 떨어진 곳에서 일해야 한다** (`p − p_c ≳ 5 vol%`). 처방이 같은 논문
   안에 있다.

그리고 원문의 **유한 크기 효과**(얇은 전극에서 `A_spec,a` 가 부풀려진다 — 45 vol% 에서
20 µm 가 140 µm 의 약 6 배)는 우리에게 **DEM 도메인 크기 수렴 시험이 선행 조건**임을 뜻한다.

### ⚠ 그리고 이 규율이 후속 논문에서 **지켜지지 않았다** (2026-09-16)

Clausnitzer 2023 은 이 계보의 후속인데도 **오차 막대가 단 한 그림에도 없다**
(`standard deviation`·`error bar`·`seed` 각 **0 회**; `random` 1 회는 GB ID 배정).
**파라미터 점당 구조 1 개**다. 게다가 도메인이 더 작다 —
`[재현]` `25×25×50 / 80×80×140 = 31250/896000 ≈ **1/28.7**` 부피.
→ `[해석]` **산포는 Bielefeld 보다 클 가능성이 높은데 보고되지 않았다.** 그 논문
Fig. 10 의 "상위 3 개"(0.94 / 0.93 / 0.89) 같은 순위는 **신뢰 근거가 그 논문 안에 없다.**
이것은 우리가 그 논문에 **싸게 공급할 수 있는 것**이기도 하다 (N 개 실현 → 폭).

## 이 위키에서의 적용

- [[assb-contact-loss-vs-lampe]] 의 미결 항목 1("접촉 손실을 모델에 어떤 형태로 넣나")에
  **형태**를 준다: 용량 축 스케일에 곱해지는 기하 인자. **동역학(`θ_AM` 의 사이클 의존)은
  여전히 비어 있다** — 원문은 pristine 정적 기하만 모델링한다.
  ⚠ **2호를 읽고도 비어 있었다**: Clausnitzer 2023 도 `[인쇄]` "pore formation during cycling …
  **beyond the scope**" · "our current model **does not incorporate mechanics**" 이고
  **방전 1 회**다. 3호도 방전 1 회 + 충전 1 회. `assb` **3/3 편이 `θ` 의 시간축을 주지 않았다.**
  (다만 2호의 `ρ_S`(소결 밀도) 스윕이 **후보 대리 축**이다 — ⚠ 제조 공극과 사이클 균열은
  **공극의 분포**가 다를 수 있다.)
  → ✅ **4호(Shi 2020)가 처음 줬다** — 사이클 **0/10/50** 의 void 부피분율
  **2.87/3.23/9.50 vol%**. ⚠ 그러나 (a) 재는 양이 `θ` 가 아니라 **void 부피/접촉 면적**,
  (b) 3 점 · 각 점 **다른 셀** · 반복 0, (c) 모양이 **계단**이고 그 계단이
  **검출 한계의 산물일 수 있다**. (§"4호는 실측을 줬는데 …")
  ⚠ **3호를 읽고도 비어 있다**: Liu 2024 는 방전 1 회(+ 충전 1 회)이고 사이클 축 그림이
  **0 장**이며, 무엇보다 **파괴·디본딩 모형이 없다**. `assb` **3/3 편이 시간축을 주지
  않았다** — 그리고 이제 **공통 원인**이 보인다 (§"3호는 이 `θ` 와 변환되지 않는다").
- **`θ` 는 스칼라가 아니다** (2호가 추가): `[인쇄]` "The share of unconnected clusters
  **increases with increasing distance from the separator**." → forward model 에 넣을 때
  최소한 "평균 + 기울기" 두 수가 필요하다 ([[assb-apparent-capacity-decomposition]]).
- [[fitting-degeneracy]] 가 화학과 무관하게 재현될 자리 하나를 확인해 준다:
  `A_spec,a` 의 봉우리가 **평탄**하고(±3–4 vol% 구별 불가) 두께 20–140 µm 곡선이
  최적 근방에서 **겹친다** → 그 관측으로 미시구조를 역추정하면 flat valley 를 만난다.
  원문은 forward 전용이라 그 문제를 만나지 않았을 뿐이다.
- [[mode-identifiability-unmeasured-lineage]] 와 같은 형식의 관측이 `assb` 축에서도 성립한다:
  원문 저자들이 **8 편을 지목해** "공극률이 보고되지 않는다" 고 적었다. `assb` 축의
  "모두가 빠뜨린 필수 변수" 원장 — 4호까지(2026-09-16) 기준으로 **공극률**(1호가 지목) +
  **LLZO 복합전극의 부분 전도도**(2호가 스스로 "문헌에 없다") +
  ~~**압력**~~ (`assb` 1–3 호가 0 회였고 **4호에서 해소** — 제작 100/300/100 MPa ·
  사이클 **~2 MPa 스프링** · **재가압 300 MPa**; ⚠ 스윕은 여전히 없다) +
  **구조·셀 실현 산포**(1호만 쟀다 — 2호는 실현 1 개, 3호는 `[인쇄]` "the **random arrangement** …
  play a critical role" 라고 적고도 실현 1 개, **4호는 실험인데도 조건당 셀 1 개 ·
  오차막대 0**. `assb` **4 편 중 3 편**) +
  **유일성·식별성**(`assb` **4/4 편이 안 쟀다**. 1–3 호는 forward 전용이라 원리적으로
  못 쟀고, ★ **4호는 역문제를 풀면서**(EIS 등가회로) `[인쇄]` 시간상수가 겹쳐 "not
  possible to precisely assign" 이라 적고도 `R_MF` 를 점추정으로 서사의 기둥에 쓴다) +
  **파괴·디본딩 모형**(1–3 호에 없다 — `θ(N)` 이 비어 있던 **진짜 이유**. 4호는 모형
  대신 **실측**으로 그 자리를 채웠다) +
  **접촉 면적 → 이용 가능 용량 사상**(★ **4호가 새로 연 공백** — 10.4 % ↔ 60 %p) +
  **분할·검출 한계의 정량**(4호: 분할 정확도 0, 면내 화소 크기 0) +
  **접근 가능한 코드**(3호: 공개된 것은 DAMASK v2.0.2, 실제로 쓴 것은 별 저장소 +
  기관 허가 + CLA. 공개본에는 Li 화학도, 논문이 "developed" 라고 적은 FEM 솔버도 없다).

## ★★ 이 `θ` 가 야생에서 어떻게 인용되는가 — 첫 실측 (2026-09-22 추가, `assb` 15호)

이 페이지는 1호의 `θ` 에서 용량·전압으로 내려가는 다리가 **원문에 없다**고 적어 왔다
(§"이 페이지가 주장하지 않는 것" 둘째 항). **2026-09-22 에 그 공백이 바깥에서 어떻게
처리되는지의 첫 표본이 들어왔다** — `raw/papers/rahman2024_sbms-rul-solid-state-batteries.md`
(Rahman & Lu, *Proc. IISE Annual Conf. & Expo 2024*, Abstract ID 8085).

**(가) 1호를 BMS 문장의 근거로 쓴다 — 그리고 어긋난다.**
그 편의 ref **[5]** 가 1호이고, 인용된 **유일한 자리**가 `[인쇄]` "These technologies
[ANN, Adaptive Fuzzy Logic] … mainly address key challenges such as **load balancing,
state-of-charge estimation, and overall battery health monitoring [5, 6]**" 다.
1호 digest 가 전수 계수로 적은 원전의 상태는 **"셀 실험이 0 개이고, 사이클링·
전압·용량이 없다"** · `voltage` **1 회(참고문헌 제목)** · **모델에 음극이 없다** 이다.
→ **어긋난다.** 서지도 틀렸다 — **연도 2018(원전 2019)**.

**(나) 다리가 없는 채로 결론만 건넌다.**
같은 편 §4.1 은 1호의 **속편**(ref [28], Bielefeld *ACS AMI* 12, 12821, 2020, 바인더 편)을
대체로 맞게 요약한 뒤 `[인쇄]` "**These aspects are crucial for optimizing SBMS in SSBs**"
로 끝낸다. **굴곡도·유효 전도도·활성 표면적에서 BMS 로 가는 문장이 0 줄이다** —
그 기하량이 셀 전압/용량으로 어떻게 내려오는지, BMS 가 무엇으로 관측하는지 없다.

`[해석]` **이 페이지가 `Q_apparent = θ_AM · Q_material` 을 "우리 해석" 이라고 못 박고
"원문은 용량도 전압도 주지 않는다" 고 경고한 것이 보수적이지 않았다.** 그 다리는
바깥에서 **건너뛰어진 채로** 인용된다. 우리가 `θ` 를 DEM 라벨로 쓸 때 **폭을 반드시
붙이기로 한 규율**([[near-optimal-set-width-measurement]])이 여기서 다시 정당화된다.

⚠ **15호 자체는 이 페이지에 아무 수치도 더하지 않는다** — `contact`·`capacity`·
`percolat*`·`θ` 가 전부 **0 회**인 6 쪽 회의록이고 1차 측정도 재인용 수치도 0 이다.
여기 적히는 것은 **인용 관계**뿐이다.

## ★★★★ measured 라벨이 왔다 — 그리고 1호 식 (8) 이 3–20 배 과대 예측한다 (2026-09-23 추가, `assb` 22호)

`raw/papers/strauss2018_cathode-particle-size-inactive-fraction-assb.md` (Strauss 외 2018, *ACS Energy Lett.* 3, 992−996)
— **1호가 이 `θ` 의 유일한 실험 대조로 인용한 ref 13** 이다.

### 무엇을 쟀나 — 역산이 아니다

첫 C/10 충전 뒤 복합양극을 ex situ XRD 로 찍어 **두 NCM 상**(충전된 상 `x ≈ 0.46–0.56` · pristine 격자 상)을
동시 Rietveld 정련 → **상 분율(무게)** = `[인쇄]` 불활성 **2 / 27 / 31 %** (d₅₀ 4.0 / 8.3 / 15.6 µm).
용량은 입력되지 않고 **나중에 독립 대조**로만 쓰인다(L · M · S 순서로 `[인쇄]` 90 / 92 / 153 ↔ 전기화학 84 / 95 / 162 mAh g⁻¹).
⇒ **`θ` 형 양이 처음으로 측정된 양이 된다.**

### 그러나 등호가 아니다 — 관측 연산자

| 이 페이지의 `1 − θ_AM` | 22호의 `f_inactive` |
|---|---|
| 전자 퍼콜레이팅 클러스터 밖 AM 부피 (기하, 이진) | 첫 C/10 충전에서 `x` 가 움직이지 않은 결정 영역의 무게 분율 |
| 이온 무관 | 전자 ∪ **이온** ∪ **SE 접촉 없음** ∪ **2차 입자 내부 코어** ∪ **율** |
| 전극 평균 | `[재현]` **집전체 면 표층 가중** — Cu Kα 반사 1/e 깊이 ≈3 µm(003) – ≈15 µm(2θ 90°), 전극 90 µm |

⇒ `f_inactive ≥ 1 − θ_AM^{elec}` (같은 자리에서). DEM `θ` 를 XRD 와 대려면 **(i) 깊이 가중 (ii) `θ_SE`
(iii) 입자 내부 항 (iv) 율** 을 모델 쪽에 붙인 관측 연산자가 필요하다.

### ★★★★ 1호 식 (8) 을 이 조성에 대면 — 공극률 없이도 비교된다 `[재현]`

7:3 wt 의 AM 부피 분율(고체 중)은 1호 자신의 밀도비(1호 G4 `ρ_AM/ρ_SE ≈ 2.35–2.45`)로 **48.8–49.8 vol%**.
**공극률은 이 값을 낮추기만** 하므로 무공극이 1호에 가장 유리한 상한이다.

| | `p_c(d)` (식 8) | AM − p_c | 1호 예측 불활성 | **측정 (XRD)** | **용량만의 상한** |
|---|---|---|---|---|---|
| NCM-S (4.0 µm) | 47.5 | +1.3 ~ +2.3 | ≈23–40 % | **2 %** | ≤3 % (C/30) |
| NCM-M (8.3 µm) | 53.2 | −3.4 ~ −4.4 | ≈95 % | **27 %** | ≤39 % (C/30) |
| NCM-L (15.6 µm) | 58.2 | −8.4 ~ −9.4 | ≈95–97 % | **31 %** | ≤44 % (C/50) |

(1호 5 µm 곡선을 `[인쇄]` "steepness … similar for all particle sizes" 에 기대 p_c 차만큼 옮겨 읽음.)
⇒ **순위는 맞고 크기는 3–20 배(L 95–97 ÷ 31 ≈ 3 · S 23–40 ÷ 2 = 11.5–20) 어긋난다 — XRD 없이 용량만으로도 기각된다.** 1호의 "correlate well" 은
**순위 일치**의 표현이다. ⚠ 1호 쪽 사정(SE 3 µm 고정 · 구형 무겹침 · 밀링 없음)이 이 복합체와 다르므로
"모델이 틀렸다" 가 아니라 **"식 (8) 은 이 재료계의 불활성을 예측하지 못한다"** 까지다.

## ★★★ 1호의 "두께 = 유한 크기 인공물" 과 실측 두께 구배 — 다른 양이다 (2026-09-23 추가, `assb` 24호)

`raw/papers/stavola2023_lithiation-gradients-tortuosity-thick-nmc111-argyrodite.md` (Stavola 2023)는 110 µm(40 % 셀은 155 µm) 복합양극의 깊이별 `(1−x)` 를 operando 로 재
충전 1 중간점 `[인쇄]` Δx 0.145–0.338 의 **두께 방향 이용 지연**을 보인다. 1호의 `[인쇄]` "finite size effect" 문장과 대질하면:

| | 1호 (이 페이지의 `θ`) | 24호 |
|---|---|---|
| 두께에 의존하는 것 | **클러스터 소속**(전자 클러스터가 집전체에서 자라 얇은 **모델 체적**에서 부풂) — 위상량, 전류 0 | **옴 강하가 만드는 반응 분포** — 연결된 경로의 **폭**(`σ_eff`) |
| 인공물? | 예 — 체적을 잘라 생긴 통계 편향 | 아니오 — 실제 전극 |
| 두께 변수 | 20–140 µm 7 종 | **스윕 없음**(110 · 155 µm 는 조성과 교락, 50 µm 한 셀 정량 0) |

⇒ **반박도 지지도 아니다.** 1호는 같은 절에서 `[인쇄]` "tortuosity, and resulting effective conductivities … are not explicitly treated" 로 **24호가 재는 항을 뺐다.**
"`θ` = 1(모두 연결)" 이어도 두께 방향으로 이용률이 갈린다 — **`θ` 는 필요조건이고 이용의 균일성은 `σ_eff` 가 정한다**
([[assb-tortuosity-factor-effective-conductivity-split]]). 방향은 1호 논리와 맞는다(`[추론]`): 전자 퍼콜레이션이 약한 조성(24호 40 % = 20 vol% CAM)에서 **집전체에서 먼
분리막 쪽**이 뒤처진다. ⚠ 24호는 1호를 인용하지 않는다(인용된 것은 **Bielefeld 2020 *ACS AMI* 12, 12821**).
→ DEM 도메인 크기 수렴 시험(§13-5 의 규율)은 **그대로 필요**하고, 거기에 **"연결된 경로의 폭"** 을 내는 산출(유효 전도도)이 하나 더 필요하다.

## ★★★★ 실험 논문이 스스로 DEM `θ` 를 돌렸다 — 연결 기준 하나에 94 → 20 % (2026-09-23 추가, `assb` 25호)

`raw/papers/zhou2025_tailored-cathode-microstructure-low-pressure-assb.md` (Zhou 2025, *ACS Energy Lett.* 10, 966). LAMMPS granular Hertz 로 375 MPa 캘린더링을 흉내 내고 **CAM 이용률**을 계산한다 —
이 계보에서 **계산 `θ` 가 실험과 같은 지면(같은 복합체)에 놓인 첫 편**이고, DEM 브랜치의 앵커 후보다.

| 1호 `θ` | 25호 "CAM utilization" |
|---|---|
| 전도 클러스터(전자·이온)에 속한 **부피** 분율 | `[인쇄]` 본문 "percentage of NCM811 **particles** in contact with LPSC" ↔ SI "percentage of CAM … overlap with the connected mass of SSE in contact with the **current collector**" — 정의 둘, 개수/부피 미기재, 이온 경계가 집전체(⚠) |
| 연결 = 접촉 | 연결 = **겹침 ≥ 반지름 합의 x %**(탄성 Hertz 라 소성 보정) |
| 전자망 포함 | 탄소 **제외**(`[인쇄]` "would not change the utilization") — 이온 반쪽만 |

★★★★ `[인쇄]` Table 1: 겹침 **0 / 2 / 5 / 10 %** 에서 coarse **94 / 83 / 56 / 20 %**, fine **100 / 100 / 94 / 28 %** ⇒ **미측정 기준 하나가 `θ` 를 한 자릿수 가까이 움직인다**(비는 0.94 / 0.83 / 0.60 / 0.71, 비단조).
원전은 2 % 를 골라 "83 % ↔ 용량 ≈85 %" 로 맞추고 어긋남을 `[인쇄]` "further refinement of particle overlap is needed for the specific C-rate" 로 **같은 손잡이에 돌린다**.

★★★★ **첫 충전 비로 부정 시험** — 이온 경로 밖 CAM 은 충전·방전을 같이 깎는다. `[재현]` Fig. 2c 벡터 판독: 30 · 10 MPa 첫 충전 비(coarse/fine) **1.03** ⇒ 2 % 기준의 "17 % 불활성" 과 모순;
2 MPa 에서만 0.86. 방전 비(0.91–0.95)와 율 극한(`i→0` ≈0.89)은 **0 % 기준(0.94)** 쪽이다. 그리고 DEM 에는 **운전 압력이 없어**(캘린더링 한 시점) 압력 의존을 원리적으로 못 낸다.

⇒ 이 페이지의 규율 셋이 실물로 확인된다: **(1) `θ` 는 점이 아니라 연결 기준 구간 위의 띠로 보고한다**(§"이 양 자체가 폭을 갖는다" — 원전은 폭을 인쇄하고 한 점을 골랐다)
**(2) 도메인 크기** — `[도표]` coarse 상자 20 × 20 × 70 µm 의 최대 구 ≈8 µm ↔ 같은 편 FIB-SEM 의 LPSC 영역 30–40 µm(상자보다 크다) **(3) 운전 압력 단계**가 없으면 압력 실험과 대질할 수 없다.

## ★★ 1호가 ref 16 으로 가리킨 "실측 미시구조" — `θ` 는 없고, 1호가 뺀 굴곡도가 있다 (2026-09-23 추가, `assb` 55호)

`raw/papers/hlushkou2018_void-space-ion-transport-composite-cathode.md` (Hlushkou … Roling · Tallarek 2018 — 1호 ref 16, 원장 "FIB-SEM 실측 미시구조 — 합성 기하와 대조"). 1호처럼 **탄소 없는** 복합양극이고 화학은 **LCO/황화물(LPSI)** 이다(1호는 기하 모델 — 화학은 NCM · LPS 를 예시로만 든다).

- **잰 것**: FIB-SEM(화소 35.6 nm · 절편 100 nm · 55.9 × 38.9 × 58.1 µm) 부피분율 LCO 33.1 · SE 53.7 · void 13.2 %(void = 안정화 수지 + 잔류 void) · CLD 형태(μ/k). 분할이 조성비를 보존(0.616 ↔ 0.613).
- **안 잰 것 — 이 페이지의 양 전부**: `θ_AM` · `θ_SE`(연결 분율) · `A_Spec`(계면 면적) · `p_c` · 고립 분율 **0**(`percolat*` · `connect*` · `surface area` 0). ⇒ 1호와 **같은 양의 대조는 불가능**하다.
- **대조되는 것**: (a) **입자 형태** — `[인쇄]` `k_LCO` 3.64 ↔ 15 % RSD 구형이면 ≈12 → 1호의 단분산 구 가정과 어긋난다(평균 현은 `[재현]` 5 µm 구의 2d/3 = 3.33 ↔ 3.3 µm 로 크기는 맞는다) (b) **SE 는 입자가 아니라 연속 기질** — `[도표]` Fig. 4D · 6B, μ_SE 5.2 µm · k 1.54 (1호 SE 는 외접구 지름 3 µm 볼록다면체) (c) **굴곡도** — 1호가 `[인쇄]` "not explicitly treated" 로 뺀 항을 이 편이 준다(`τ` 1.74 실제 · 1.27 무공극, 굴곡도 인자).
- ⇒ `[해석]` 1호와 55호는 대조 관계가 아니라 **서로의 빈 칸을 채우는 관계**다 — 1호는 연결(`θ`)만, 55호는 경로 폭(`τ`)만. 둘을 한 구조에서 같이 계산한 편은 **2호**(연결성 식 4 · 굴곡도 식 5–6) · **25호**(DEM — 이온 반쪽의 이용률 · 경로 길이 비 굴곡도) · **57호**(이용률 · 흐름 기반 `τ²`)이고, 셋 다 합성(모사) 구조다. 56호는 접촉(`φ`)만 계산했고 경로와 `θ` 는 0 · 1 로 고정했다(아래 절).

## ★★★★ 1호 `p_c` 가 같은 저자의 후속에서 반례를 만났다 — 그리고 `θ` 는 손으로 1 이 됐다 (2026-09-23 추가, `assb` 56호)

`raw/papers/bielefeld2022_voids-kinetics-morphology-composite-cathode-fem.md` (Bielefeld · Weber · Rueß · Glavas · Janek 2022 — 1호 저자 셋의 FEM 후속, NCM811/Li₆PS₅Cl, 탄소 없음).

- **SI 한 단락이 1호를 직접 부른다** `[인쇄]`: 70/30 wt% + void 14 % = CAM **42 vol%** — "According to a percolation study on similar composites [**1호**], electronic percolation will **not** be achieved for randomly distributed spherical particles at this volume fraction". `[재현]` 1호 식 (8) `p_c(d) = 7.83 ln d + 36.67`: d 3 µm 45.3 · 5 µm 49.3 · 7 µm 51.9 vol% — 42 % 는 d ≈2.0 µm 아래에서만 문턱 위.
- 그런데 실험 셀(Rueß 2020)은 `[인쇄]` "does not show major issues with electronic percolation" — **1호 예측과 실험이 어긋났다.**
- 저자들의 처리: 1호를 고치지 않고 **구조를 맞췄다** — 볼록 다면체 placeholder(부피 40 %)로 CAM 을 좁은 공간에 몰아 겹치게 하고, `[인쇄]` "A first charge simulation is used to identify **isolated particles** which are then **moved manually** to assure connection of all CAM particles". ⇒ **`θ` 는 출력이 아니라 입력 1** 이다.
- `[해석]` 이 페이지의 규율에 붙는 것 둘: (1) **`p_c` 는 무작위 단분산 구 가정의 값이다** — 실물은 그보다 낮은 부피분율에서 연결됐다(원인 후보: 비구형 · 넓은 분포(55호 `k_LCO` 3.64) · 압착 중 재배열 · 1호 유한 크기 폭). 어느 쪽인지 이 편은 묻지 않는다. (2) **합성 truth 에서 `θ` 를 퍼콜레이션 모델 하나의 출력으로 정하지 않는다** — 같은 연구실이 자기 모델을 실험 앞에서 손으로 덮었다.
- 원장 · 14호가 이 편에 붙인 "pore(void) 문턱 → 저항 급증" 은 **이 편에 없다**(`threshold` · `surpass` 0 · void 부피 스윕 0). 이 편이 `p_c` 와 닿는 곳은 위 한 단락뿐이다 — 큐 58(Bielefeld 2020)에서 다시 찾는다.
- void 는 **접촉(`φ`)으로만** 들어갔다(1-입자 모델 표면 반구) — `θ` · 경로와 다른 축이다. 55호(경로만)와 56호(접촉만)가 또 한 번 서로의 빈 칸이다.

## ★★★ `p_c` 의 계보 — 01 에서 태어나고, 57호에서 말없이 실려 가고, 56호에서 손으로 덮인다 · "pore 문턱" 귀속 판정 (2026-09-23 추가, `assb` 57호)

`raw/papers/bielefeld2020_effective-ionic-conductivity-binder-composite-cathode.md` (Bielefeld · Weber · Janek 2020 — 1호 저자 셋의 속편, 1호 AM 배열 재사용 · 바인더 추가 · 유효 전도도 계산).

- **상속**: `[인쇄]` "We use the AM microstructures generated in our previous work". `[도표]` Fig. 5b AM 이용률(d 5 µm · void 15 %)은 ε_AM **49 → 50 vol%** 에서 ≈22 → ≈63 %(40 vol% ≈3 %) — `[재현]` 1호 식 (8) `p_c(5 µm)` = 49.3 vol% 자리. 이 편은 그것을 **말하지 않는다**(`threshold` 0 · `p_c` 0).
- **모순 하나**: `[인쇄]` "we suppose that electronic conduction is not the limiting factor because conductive carbon will be introduced" ↔ `A_spec,a`(Fig. 5c)는 **탄소 없는 AM 클러스터**로 계산돼 `p_c` 아래에서 ≈0 이다. 그 자리(ε_AM ≈41)에 C65 가 든 Nam 2018 전극의 GITT 면적 비를 대조하고 "match quite well" 이라 썼다 — ≈0 ÷ ≈0 의 비다(57호 D7 · D8).
- **이온 쪽 새 무릎**: 바인더 0.10 에서 **`θ_SE`** 가 ε_AM > ≈61 vol% 부터 떨어져 68 vol% 에서 ≈55 %(무바인더 ≈98 %) — 1호가 공극으로 본 "ionic limitation" 의 바인더 판. `θ_AM` 은 구성상 불변(바인더를 기존 AM 배열 위에 얹었다).
- **"pore 문턱 → 저항 급증"(14호가 56호에 붙인 문장) 귀속 판정: 출처 불명.** 세 요소(void 축 · 문턱 · 저항 급증)가 한 편에 같이 있는 곳이 없다 — **1호** Fig. 9: 공극률 43 → 3 % 에서 `[인쇄]` "above 34 %" 고립 · "Down to 21 %" 전자 제한(이용률 판정 · 전도도 0) · **57호** Fig. 4: void 5 · 10 · 20 % 에서 `σ_eff` ×≈2 단조(문턱 0) · **56호**: 둘 다 0. 14호는 1호 · 57호를 인용하지 않는다(PDF 검색 — `Bielefeld` 는 [69] = 56호 한 번).
- ⇒ 계보 요약: **1호 `p_c(d)` 출력(무작위 단분산 구) → 57호 무언 상속 + 이온 쪽 바인더 무릎 → 56호 반례(42 vol% 실셀 연결) · 고립 입자 수작업 이동으로 `θ = 1`**. `p_c` 는 이 계보 세 편(1 · 57 · 56호) 안에서 한 번도 실측과 맞춰진 적이 없고, 맞지 않았을 때 모델이 아니라 구조를 고쳤다. 합성 truth 에서 `θ` · `p_c` 를 이 계보 한 모델의 출력으로 정하지 않는다(56호 절과 같은 결론, 한 편 더).

## ★★★ 1호가 ref 12 로 인용한 조성 스윕 — 29 vol% 에서 0.1 C 68 %, `p_c` 보다 한참 아래에서 쓰인다 (2026-09-28 추가, `assb` 63호)

`raw/papers/zhang2017_interfacial-eis-cathode-composition-lco-lgps-assb.md` (Zhang W. … Weber … Janek 2017, *ACS AMI* 9, 17835 — **1호 ref 12**("LCO + LGPS 조성 변화"), 1호 공저자 Weber). **탄소 없는 LCO : LGPS** 복합양극, 10 mg · ∅10 mm · 조성 다섯.

| wt | vol%(`[인쇄]`) | 0.1 C 방전(`[도표]`, mAh g⁻¹) | 이용률(`[재현]` ÷137) | 이 편의 서술 |
|---|---:|---:|---:|---|
| 40:60 | 21 | ≈21(충전 ≈25.7, S9) | ≈15–19 % | "most of the LiCoO2 particles are separated by the solid electrolyte" |
| 50:50 (A) | 29 | 93.3 | **68 %** | Fig. 2 캡션 "most … separated"(63호 D6 — 자료와 불합) |
| 60:40 (B) | 38 | 98.5 | 72 % | "balanced" |
| 70:30 (C) | 49 | 113.7 | 83 % | "balanced" |
| 80:20 (D) | 62 | **134.7** | 98 % | "contact area … limited" |

- `[재현]` 1호 식 (8) `p_c(d) = 7.83 ln d + 36.67` 은 LCO 윤곽 ≈2–5 µm(`[도표]` Fig. 1b · 입도 인쇄 0)에서 **42.1–49.3 vol%** — 1호대로면 29 · 38 vol% 는 문턱 아래(`θ` ≈0)인데 이 편은 68 · 72 % 를 낸다. 이용률 40 %(1호의 `p_c` 정의 문턱)를 넘는 자리는 `[재현]` 선형 보간으로 **≈24–25 vol%**.
- ⇒ 22호(불활성 3–20 배 과대) · 56호(42 vol% 실셀 연결)에 이은 **세 번째 같은 방향 표본** — 이번에는 **1호가 직접 인용한 원전**이다. 1호는 이 자료를 자기 `p_c` 와 대조하지 않았다.
- ⚠ 대조의 한계: (i) 이용률 ≠ `θ`(0.1 C 율 · 이온 경로 · 첫 사이클 손실 포함; 충전 0.05 C) (ii) 탈리튬 LCO 는 금속성(`[인쇄]` "changes from semiconducting to metallic character") — 1호의 전자 퍼콜레이션 가정과 전자 경로가 다를 수 있다 (iii) SE 는 입자가 아니라 기질일 수 있다(55호) (iv) 조성당 1 셀 · LCO 입도 미인쇄.
- 이 편의 해석은 저율에서는 `[인쇄]` "good electronic percolation is necessary and a small fraction of the solid electrolyte is sufficient" · 고율에서는 "a sufficient electrolyte fraction must be provided" — 전자 · 이온 두 퍼콜레이션의 **율 의존 균형**이고, 그것을 식 (1) 의 "확산 길이"(63호 D1 — h ↔ s ×60)로 정량하려 했다.

## ★★ 1호가 ref 11 로 인용한 "5 성분" 원전 · 57호 Fig. 5d 실험 점의 원전 — 탄소가 있어 `p_c` 대조군이 아니고, 삼각형 넷은 표 1 의 비다 (2026-09-28 추가, `assb` 65호)

`raw/papers/nam2018_dry-vs-slurry-mixed-electrodes-binder-gitt-coverage.md` (Nam · Oh · Jung · Jung 2018, *J. Power Sources* 375, 93 — **1호 ref 11**("5 성분") · **57호 ref 25**(Fig. 5d)). NCM622 : Li₆PS₅Cl : Super C65 1.3 wt% (: NBR 1.4 wt%), AM 68.1–84.3 wt%.

- **1호 ref 11 "5 성분(AM, SE, 도전재, 바인더, 공극)"** ✅ — 고체 넷 인쇄 · 공극은 모식도(Fig. 1d · e)의 흰 틈뿐(`porosity` 0 회).
- **조성 스윕은 `p_c` 대조군이 아니다** — C65 1.3 wt% 가 전자 경로를 대신한다. `[재현]` AM 43.8–69.0 vol%(고체 기준, `ρ_SE` 1.64–1.97)에서 0.1 C 첫 방전 130–155 · 첫 충전 `[도표]` ≈179–188 mAh g⁻¹(건식 L) — 1호 `p_c(d)`(탄소 없는 AM 연결) 문턱 근처 조성도 전부 쓰인다. 용량을 깎는 것은 SE 쪽(`[인쇄]` "longer percolation pathways of Li+ ions in the SE regions")과 바인더 · 두께다.
- **57호 Fig. 5d 삼각형 넷** `[재현]` = 표 1 비 69.4(W70/D70) · 90.9(W80/D80) · 45.0(W85/D85) · **72.9 %(예비혼합 W85L/D85L)** — 넷째는 바인더 함량이 아니라 다른 공정의 점. x 위치 ≈41 · 52 · 59(57호 판독)는 고체 기준 48.1 · 61.3 · 69.0 vol%(`ρ_SE` 1.97) × 0.85(57호 기본 void 15 %)와 1 vol% 안에서 맞는다 — 57호의 "작은 AM 점은 `p_c` 아래(≈0 ÷ ≈0)" 는 **모델 축의 환산** 위이고, 실험 전극은 탄소로 연결돼 있다(`[재현]` 가설 — 57호 원문 미열람).
- ⚠ 57호 대조의 실험 쪽은 GITT 피복률 = 1.2355 × ΔE_s/ΔE_t — 연결 입자 기준(통째 고립 약분)이고 가져온 `D` · BET 로 척도된다([[assb-lampe-contact-product-degeneracy]] 65호 줄). 모델 `A_spec,a`(퍼콜레이션하는 두 클러스터 사이 면적)와는 **같은 양이 아니다**.

## ★★★ 22호가 기댄 "percolation theory" 의 원전 — SOFC 좌표수 평균장 해석식: 방향은 식에서 서고, 22호 세 점은 동시에 안 맞는다 (2026-09-28 추가, `assb` 68호)

`raw/papers/chen2013_sofc-miec-composite-electrode-percolation-theory.md` (Chen D. · He · Zhang · Wang · Ni 2013, *Energies* 6, 1632 — **22호 ref 26**, SOFC 복합 공기극 LSCF(혼합 전도체) + YSZ(이온 전도체) · 실험 0).

- **무엇인가**: 좌표수 평균장(`Z̄ = 6` 강체구 RCP · 식 (2)) → 경험식 `P(Z) = 1 − ((4.236 − Z)/2.472)^3.7`([31] Bertei 2011) → MIEC 의 전자 경로 소속 확률 `P^e`. 이 페이지의 `θ` 와 **같은 양**(전자 퍼콜레이팅 클러스터 소속 분율)을 **해석식**으로 준다 — 01호의 복셀 시뮬레이션과 다른 계산이다.
- **닫힌 식** `[재현]`: `θ₀ = P^e(Z_NN)`, `Z_NN = 6ψρ/(ψρ + 1 − ψ)`, `ρ = r₃₂(SE)/r₃₂(CAM)`(고상 ψ · 수 분포 Sauter 반경 · 두 상 폭이 같으면 폭은 약분). 문턱 `ρ_c = 1.764(1−ψ)/(4.236ψ)` · 포화 `ρ_1 = 4.236(1−ψ)/(1.764ψ)` · `ρ_1/ρ_c = 5.77`(ψ 무관). **크기 효과는 비뿐**이고 공극률은 `P` 에 안 들어간다(`Z̄` 고정) — 01호 식 (8) 과 달리 **공극률 없이 22호와 비교가 선다**.
- ⚠ **인쇄식과 그림이 다르다** — 그림 6 · 8 은 `√P` 로 계산됐다(문턱 바로 위 ×≈2) · 식 (24) 분자 오기 · 그림 7 은 `P` 미적용(68호 digest §(a')). 이 식을 쓰면 **두 꼴을 폭으로** 둔다.

| 22호 대조 `[재현]`(ψ 0.479–0.498 · SE 입도 폭 · 인쇄 `P` · `√P`) | S (4.0 µm) | M (8.3) | L (15.6) |
|---|---|---|---|
| 측정 `f_inactive`(XRD) · 용량만의 상한 | 2 · ≤3 % | 27 · ≤39 % | 31 · ≤44 % |
| 한 점씩 맞추는 d_SE(`ρ × d₅₀` — d₅₀ 를 Sauter 지름으로 본 환산) | 4.6–5.6 µm | 4.9–6.5 | 8.9–11.6 |
| S · M 을 같이 맞추면(d_SE 4.9–6.5) | 0.7–1.4 % | 27 % | **100 %** |
| 셋 최소제곱(d_SE 8.5–11.1) | 0 % | 2.6–3.6 % | 34.8 % |
| 01호 SE 3 µm 그대로 | 13–30 % | 100 % | 100 % |

- ⇒ **저자 배정 읽기**(`f_inactive` = 전자 비연결)로는 세 점을 동시에 못 맞춘다 — 모형의 27 → 31 % 는 크기비 ×1.04–1.05 안에서 지나가는데 22호 M → L 은 ×1.88(같은 로트) — **"M ≈ L" 평탄은 함수족 밖**(`Z̄` · 폭 · `P` 꼴을 바꿔도). **상한 읽기**(이 페이지 22호 절의 `f_inactive ≥ 1 − θ^elec`)로는 모순 없는 영역이 d_SE ≥8.9–11.6 µm 이고 거기서 M 의 전자 비연결 ≤3 %p — M 의 27 % 는 거의 전부 전자 밖이어야 한다(22호 배정과 반대).
- **01호 식 (8)(3–20 배 과대)에 이은 두 번째 모형 계열 · 같은 방향**(비연결 과대). SE 3 µm 에서 문턱(θ/P = 0.4)의 d 3 → 15 µm 이동: 01호 45 → 58 vol%(전체 부피) ↔ 68호 35 → 73 %(고상, 인쇄 `P`) — 크기 민감도 ×3. `[해석]` 01호는 AM 을 SE 와 독립으로 배치하므로(01호 digest §4.2) 그 d 의존은 이산화(복셀 접촉 거리 0.2 µm/d · 도메인/d)일 가능성이 있다 — 가설, 검증 안 함.
- `[해석]` **이 페이지의 규율에 붙는 것**: (1) 합성 truth 에서 `θ₀` 를 **퍼콜레이션 해석식 하나의 출력으로 정하지 않는다**(56 · 57호 결론에 한 편 더 — 이번엔 해석식 계열) (2) **평균장 `P` 는 폭이 0** — 01호의 이봉(±20 %p)이 지워진다; 해석식을 쓰면 폭을 따로 붙인다 (3) CAM 입도 스윕을 대질하려면 **SE 입도(복합체 안 SE 영역 크기)** 가 입력이다 — 없으면 한 점 예측은 0–100 % 로 퍼진다.
- ⚠ SOFC 식에는 **용량 칸이 없다** — `1 − P^e` 가 반응 자리(TPB · 표면)에만 들어간다. ASSB 로 옮기면 이 페이지의 곱 `Q_apparent = θ_AM · Q_material` 자리(= `ε_p`)로 가야 한다([[assb-apparent-capacity-decomposition]] 68호 절 · [[assb-lampe-contact-product-degeneracy]] 쉰한 번째 적용).

## ★★ 같은 연구실의 무탄소 조성 스윕 — 전자 σ 무릎은 25–33 vol%, 01호 `p_c(3 µm)` 45.3 vol% 보다 한참 아래 · 68호 식은 SE 입도 없이 대입 불가 (2026-09-28 추가, `assb` 73호)

`raw/papers/minnmann2021_charge-transport-bottlenecks-tlm-ncm622-lpscl.md` (Minnmann · Quillman · Burkhardt · Richter · Janek 2021, *JES* 168, 040537 — 무탄소 · 무바인더 NCM-622("typical particle size of 3 μm") \| Li₆PS₅Cl · 차단 셀 EIS · 01호를 ref 24 로 인용). Φ 는 공극(14 % 가정) 포함 전체 부피 기준 — 01호 식 (8) 과 같은 기준. SI 미수령.

| Φ_NCM (vol%) — `[재현]` wt% | σ_el,eff (`[도표]`, S cm⁻¹) | τ²_el (`[도표]`) | q_mat 0.1 C 무탄소 (`[도표]`, mAh g⁻¹) |
|---|---:|---:|---:|
| 24.6 — 50 | 2.07e-5 | 121.5 | — (사이클 조성 아님) |
| 32.2 — 60 | 2.37e-4 | 13.7 | 137.2 (+ VGCF 157.0) |
| 41.6 — 70 | 5.62e-4 | 7.47 | 154.6 |
| 52.9 — 80 | 1.13e-3 | 4.73 | — (사이클은 46.9 · 57.5 vol%) |
| 61.1 — 86 | 1.44e-3 | 4.34 | 132.3 |

- `[재현]` 01호 식 (8) `p_c(3 µm)` = **45.3 vol%** ⇒ 1호대로면 32 vol% 는 문턱 13 %p 아래(`θ` 가 40 % 문턱보다 한참 작음)인데, 전자 σ 는 24.6 → 32.2 vol% 에서 **×11.5** 로 이미 무릎을 지나고, 32 vol% 무탄소 셀의 0.1 C q_mat 은 VGCF 쌍의 **0.87** — 용량으로 본 전자 고립 몫은 ≲13 %(`[해석]` VGCF 쌍 상한 · 저자 배정). ⇒ **22 · 56 · 63호에 이은 같은 방향(1호 과대 비연결) 네 번째 실측 표본 — 이번엔 1호와 같은 연구실**이고, 이 편 자신은 ref 24(= 01호)를 인용해 42 vol% 의 부분 고립을 **τ²_el "above eight"(인쇄 자기 값 7.4 — D5) 한 수**로 추론한다(1호 `p_c` 와의 대조 0).
- **68호 해석식** `[재현]`: 이 편 조성의 고상 ψ(Φ/0.86) 0.286 · 0.374 · 0.484 · 0.615 · 0.710 에서 문턱 `ρ_c` **1.04 · 0.70 · 0.44 · 0.26 · 0.17** · 포화 `ρ_1` 6.0 · 4.0 · 2.6 · 1.5 · 0.98 — 25 vol% 에서 CAM(3 µm)이 이어지려면 SE Sauter 지름 ≳3.1 µm. coarse SE 는 ">10 μm" 입자를 품는다고만 인쇄(분포 Table SV · 미수령) — **크기 대조 불가**(68호 절의 "SE 입도가 입력" 공백이 이번엔 이 편 SE 에). 방향만: SE 가 작아지면(ρ ↓) `Z_NN` ↓ → CAM 연결 ↓ — Fig. 6 fine SE 의 σ_el ×0.49 와 **같은 방향**(`[해석]`, 저자 설명 "less pronounced clustering" 과 같은 말의 다른 쪽).
- ⚠ 대조의 한계: (i) σ 무릎 ≠ `θ`(전자 σ 는 연결 여부와 경로 폭을 함께 품는다 — [[assb-tortuosity-factor-effective-conductivity-split]] 여덟 번째 표본: 42 vol% `R_el` 의 ≈76 % 가 입자 간 접촉 몫) (ii) VGCF 이득의 고립 배정은 저자 논증(율 의존 ≈2 배 폭)이고 충전 값은 SI (iii) 공극 14 % 는 가정 · 조성마다 같은 값 (iv) 0 % SoC(NCM 전자 전도도는 탈리튬으로 커진다 — 저자 인쇄 [46]) (v) 조성당 EIS 시편 수 · 사이클 셀 산포 미인쇄 · 무릎은 24.6 ↔ 32.2 vol% 두 점 사이 한 칸.

## ★★ 모형 편의 "고립 AM-CBD 클러스터" — 이름은 있고 자리는 없다: 균질 모형의 전자 수송은 DNS σ_eff 한 숫자, 계산된 미이용은 율 의존 `η` (2026-09-28 추가, `assb` 75호)

`raw/papers/naik2022_kinetics-vs-transport-ssb-cathode-mesoscale-regime-map.md` (Naik · Vishnugopi · Mukherjee 2022, *ACS AMI* 14, 29754 — GeoDict 확률 미세구조 → DNS σ_eff · 균질 1D 전기화학 · 모형 편 · 실험 0).

- `[인쇄]` Fig. 7 "at low AM content, there is a higher possibility for the presence of isolated AM-CBD clusters … Such isolated AM-CBD clusters do not contribute to the electronic percolation pathways and thus remain unutilized during cell operation" · "Lower fraction of the SE results in isolated SE clusters". **연결 분율 · 고립 분율 · 퍼콜레이션 확률은 계산하지 않았다** — 전자 수송은 DNS σ_eff 한 숫자로 균질 모형에 들어간다.
- `[재현]` 이 편에서 계산된 "미이용" 은 전부 **두께 방향 율 의존 `η`** 이다 — ΔSOC(두 끝 θ 차) 0.005–0.40(Fig. S4) · 40 wt% 는 방전 끝 θ̄ ≈0.96(지도) · `[인쇄]` "complete AM utilization". 1호 `θ_AM`(연결 여부 · 정적 상한)에 해당하는 양은 모형에 없다.
- 무탄소 셀은 모형에서 **전자 수송 한계**(`R_AM` 219–239 Ω cm² · Fig. 6b)지만, 그것은 σ_AM 1.06×10⁻³ S m⁻¹(SOC 상수)의 옴 강하다 — σ_AM 을 올리면 40 · 60 wt% 는 AM 기준 209.5 · 210.5 mAh g⁻¹ 로 포화(다 씀). 73호 실측 전자 σ 무릎(25–33 vol%)과 같은 층위가 아니다.
- ⇒ 이 페이지 요지와의 관계(`[해석]`): **모형 편이 "고립" 을 이름으로 부르는 자리와 계산하는 자리가 다르다** — 68호 `Pᵉ`(ASSB 로 옮기면 `ε_p` · LAM_PE 자리)에 해당하는 양을 찾을 때 균질 모형의 σ_eff · ΔSOC 는 대용이 되지 않는다.

## ★★ 흑연 복합 음극의 SE 쪽 퍼콜레이션 — 영상이 가리킨 전이(60 ↔ 80 %)와 측정 이온 σ 급락(40 → 60 %)이 다른 자리이고, 모형의 "inactive electrolyte domains" 는 SE 섬의 이름뿐이다 (2026-09-29 추가, `assb` 76호)

`raw/papers/davis2021_operando-microscopy-graphite-lpscl-composite-current-focusing.md` (Davis · … · Thornton · Dasgupta 2021, *ACS Energy Lett.* 6, 2993 — 흑연 \| Li₆PS₅Cl · 흑연 40 · 60 · 80 · 100 wt% · 무탄소 · 양극 아님).

- `[인쇄]` "The operando video results indicate that this transition occurs between the 60% and 80% Gr samples, which is generally consistent with models of spherical particles that suggest that the percolation threshold should be around 25−30%"(ref 51 Shante · Kirkpatrick 1971) · "further corroborated with the ionic conductivity measurements". ⚠ `[도표]` S1 이온 σ 급락은 **40 → 60 %**(60 °C ×1/6.2 · RT ×1/8.4) · 60 → 80 % 는 ×1/1.4(76호 D8 — 긴장이지 모순은 아니다: "decreases significantly as the graphite fraction is increased" 는 참).
- `[재현]` 밀도 가정(흑연 2.26 · LPSCl 1.64–1.87 g cm⁻³ — 이 위키 다른 편의 외부 값)으로 SE 부피 분율 ≈0.45–0.48(60 %) → 0.23–0.26(80 %) — 25–30 % 문턱을 60 ↔ 80 % 사이에서 지난다. 조성은 wt% 만 인쇄(76호 G14) · 공극률 0.
- 흑연 쪽은 반대다 — 흑연은 σ_e/σ_ion ≈4×10³–7×10⁴ 의 연속 전자 망으로 다뤄졌고(모형 S18 은 흑연을 연속상으로 둠), 80–100 % 에서는 `[인쇄]` "nearly the entire electrode acts as one large graphite region" — 이온 대신 **흑연 고체 확산**이 두께 방향 구배를 만든다고 배정됐다. `[인쇄]` SI "the diffusion front is curved due to the presence of inactive electrolyte domains within the electrode"(S18) — SE 섬(고립 SE)에 이름은 붙었지만 분율 · 연결 판정은 계산하지 않았다.
- ⇒ 이 페이지 요지와의 관계(`[해석]`): 1호 `θ_AM`(AM 연결 · 정적 상한)의 **SE 쪽 짝**(`θ_SE` — 고립 SE 섬)이 흑연 음극에서 이름으로만 나온다. 이 편의 미이용(80 · 100 % Gr 의 16–24 %)은 모형이 고립이 아니라 **확산 시간**(연결된 `η`)에 배정했다 — 고립 분율의 측정이 아니다.

## ★★★★ DEM 이용률의 원전 — 부피 가중 · 이진 · 분리막 쪽 SE 경로의 이온 반쪽 · 첫 방전에는 맞고 첫 충전에는 안 맞는다 (2026-09-29 추가, `assb` 77호)

`raw/papers/shi2020_particle-size-ratio-cathode-utilization-assb.md` (Shi · Tu · Tian · Xiao · Miara · Kononova · Ceder 2020, *Adv. Energy Mater.* 10, 1902881 — 25호 ref 14 "방법 원전" · 24호 ref 53 · LIGGGHTS DEM 200 MPa · 입자 접촉 그래프 · LZO-NMC532 \| 75Li₂S–25P₂S₅ · CNF 5 wt% · 첫 사이클 열 셀).

| | 01호 `θ_AM` | 25호 "CAM utilization" | **77호 `θ_CAM`** |
|---|---|---|---|
| 반쪽 | 전자(AM 클러스터 · 집전체 쪽) | 이온 | **이온**(SE 입자 경유만 · CNF 제외) |
| 가중 | 부피 | 개수("particles") · 미기재 | **부피**(`V_active/V_CAM`) |
| 연결 | 클러스터 소속(Hoshen–Kopelman · 복셀) | 접촉(본문) · 겹침 ≥x %(SI) | **입자 그래프 경로 ≥1**(최단 경로 · 간선 기준 미인쇄) |
| 경계 | 집전체 면 | 집전체(SI — ⚠) | **바닥 = 벌크 SE 층(분리막 쪽)** |
| 이산화 | 복셀 | 입자(LAMMPS) | **입자(LIGGGHTS) · 복셀 없음** |

- **정의가 셋째다** — 01호 `θ_SE`(이온 클러스터의 SE 부피)도 `θ_AM` 도 아닌 "**이온 클러스터에 닿은 CAM 부피**" · 입자 단위 이진이라 접촉 하나 = 입자 전체(면적 노브의 0 차 극한) · 정적(200 MPa 한 시점 · 운전 ≈5 MPa 단계 0).
- **설계 지도** `[도표]`: 70 wt% 에서 λ 0.33 → 1.67 이면 θ 0.21 → 0.99 · 80 wt% 에서 λ 1 → 3 → 8 이면 0.29 → 0.63 → 0.93 · 85 wt% 에서 λ 1 → 8 이면 0.15 → 0.19 — 80 wt% 를 넘으면 λ 가 거의 안 듣는다. S2: 같은 λ 에서 5 ↔ 12 µm CAM 차 ≤0.04 — **비만의 함수**(68호 "크기 효과는 비다" 의 수치 확인). S1b: 80 wt% · θ ≈46–69 % 체제에서 상자 ×2 에 ±1–2 %p — 이 체제의 θ 는 두께 무관한 부피 성질(스패닝 SE 망에 닿은 CAM) · θ ≈15–30 % 체제(분리막 근처만 활성)는 시험 안 됨.
- ⚠⚠ **Fig. 7b("vol%")는 3c 의 1.7–2.4 단위 이동판** — 환산이 아니다(윗눈금 "80" = 90). 부피로 옮길 때는 3c + 두 상 ψ(CAM/(CAM+SE) 부피: 60 · 70 · 80 · 85 wt% → 0.398 · 0.519 · 0.673 · 0.766) 또는 7a 식(`[재현]` 표 1 밀도 + CNF ≈1.52 g cm⁻³ · RMS 0.15 vol%)을 쓴다.
- ★★★ **첫 방전에는 맞고 첫 충전에는 안 맞는다** — 모형 θ × 155(실험 최대값 닻) ↔ 첫 방전 열 셀: `[재현]` RMS 8.4 · 최대 15.8 mAh g⁻¹. 그러나 `θ₀ ≥ Q_ch/Q_ch,ref`(통째 고립은 CV 로도 충전 안 됨)로 두 저 λ 셀에서 모형 θ 가 하한 아래(0.56 < 0.71 · 0.48 < 0.64) — 25호 절의 "첫 충전 비로 부정 시험" 이 **방법 원전에서도** 같은 부호로 나온다. CE 0.74 → 0.50 · CV 몫 ×2 · 평탄 소실은 `η`(또는 동적 연결) 칸이다([[assb-apparent-capacity-decomposition]] 77호 절).
- `[재현]` **68호 식의 SE 거울판(우리 확장)** — 방향 ✓ · 70 wt% 전이 폭 ×5 ✓ · 80 wt% · λ ≥1.5 에서 평균장 ≥0.97 ↔ DEM 0.46–0.69 · 평균장 0 자리(70 wt% · λ ≤0.42)에서 DEM 0.21–0.35(분리막에 붙은 유한 SE 덩이) — 01 · 68호(22호 대입)가 비연결 과대였던 것과 **반대 부호**.
- `[재현]` **22호 교차 대입** — 22호 7 : 3 무탄소(ψ ≈0.47 · 이 편 66.5 wt% 상당)에서 22호-S(4.0 µm · 불활성 2 %)는 이온 반쪽이 d_SE ≲2.7 µm, 68호 전자 평균장이 ≥4.6 µm 를 요구 — 두 정적 반쪽이 한 점도 함께 못 맞춘다(계 다름 — 방향만).
- ⇒ 이 페이지 규율에 붙는 것(`[해석]`): (1) 계산 `θ` 는 **네 칸(가중 · 연결 기준 · 경계 · 반쪽)** 을 달아 옮긴다 — 같은 "방법" 인용이 같은 양이 아니다(25호) (2) `θ₀` 사전은 DEM 지도 · 해석식 · 첫 충전 하한 **세 출처의 폭**으로 둔다(이 편 λ 1.67 · 80 wt%: 0.49 · 0.99 · 0.64 — 보류 새 판단 거리 → 2026-11-17 (그) 결정: 출처 넷의 폭으로 기록) (3) 원전 DEM 에도 운전 압력 단계가 없다 — 25호 절의 (3) 은 계보 전체의 빈칸이다.

## ★★ SE 입도 네 수준의 독립 표본 — 입도 대표값(부피 ↔ 개수)이 77호 지도 위의 자리를 뒤집고, 모형의 "균질도 · 병목" 은 측정이 아닌 입력 PSD 위에 있다 (2026-09-29 추가, `assb` 82호)

`raw/papers/schlautmann2023_lpscl-particle-size-distribution-composite-transport.md` (Schlautmann · … · Bielefeld · Zeier 2023, *Adv. Energy Mater.* 13, 2302309 — 시판 Li₆PS₅Cl 네 분말 × NCM811 70 : 30 · 무탄소 · 반쪽 셀 + 차단 셀 + GeoDict 모형).

- **`θ` 는 없다** — 이 편은 연결(퍼콜레이션) 분율을 계산하지 않았다(`percolat` 0 · `isolat` 1 = 청소 규칙). 모형 출력은 σ_sim · κ_sim · 전류 지도 · 계면 면적이고, "localized ionic current flow" · "a few particle-to-particle-point contacts that can be regarded as bottlenecks" 는 연결의 **폭** 쪽 서술이다([[assb-tortuosity-factor-effective-conductivity-split]] 열두 번째 표본).
- **λ(같은 정의 D_CAM/D_SE)** `[재현]`: 부피 D50 기준 **0.85 · 0.31 · 0.17 · 0.085**(이름표) · 0.89 · 0.34 · 0.20 · 0.086(측정) ↔ 개수 D50 기준 ≈21 · 1.26 · 1.26 · 1.26 — 77호 70 wt% 지도(같은 조성 · Fig. 3b 표지 선형 보간)에 대면 M · L · XL 이 **≤0.37(부피) ↔ ≈0.79(개수)**(S 는 ≈0.57–0.76 ↔ 1.00). 77호 지도는 단분산 구의 λ 라 fines(이 편 M 부피 ≈24 % < 1.5 µm)를 모른다.
- **측정 ↔ 지도**: 이 편 C/20 용량 비(÷ S) 0.908 · 0.875 · 0.834 — `θ`(분리막까지 SE 로 이어진 CAM 부피 · 모형)와 **정의가 달라** 수치 대조하지 않는다. 방향(작은 SE → 연결 · 피복 ↑)은 68 · 77호와 같다.
- **C/20 결손의 자리** `[재현]`: 복합체 수송 옴 강하(가정 두께 55–62 µm · 측정 σ_eff) C/20 **2–4 mV** — S ↔ XL 차 30 mAh g⁻¹ 을 만들 수 없다. 율 되돌림(Fig. 4d)에서 1C 결손은 돌아오고 C/20 차는 남는다 → `θ` 형 고립 · `A_eff` · 첫 사이클 손실 후보(가르지 못함). 첫 충전 상한: XL/S 충전 비 0.83(본문 — S = 셀 하나) · 0.92(S 셋 평균) ↔ 방전 비 0.77 · 0.85 → 고립 몫 상한 8–17 %, 방전 결손 중 6–7 %p 는 충전 뒤에 생긴다(25 · 77호 절과 같은 모양).
- ⚠ **모형의 "균질도" 는 입력의 결과다** — 입력 PSD 가 측정이 아니다(S17b: M/L/XL 중앙 ≈20.7 · 30.1 · 64.9 µm · CV 0.21 · 0.11 · 0.046 · fines 0 — span 을 µm 표준편차로 넣음) · S 만 다면체 CAM · 300 nm · (90 µm)³ ↔ 구 · 600 nm · (300 µm)³ · 청소 문턱(고립 CAM < 1000 복셀 → SE)이 3.7 ↔ 7.4 µm — M/L/XL 에서는 CAM 입자 하나 전체가 문턱 아래(보류 (고) 복셀 이산화 물음의 한 표본). 겹침 → CAM 배정은 01호([32])와 같고 정지 기준은 3 %(01호 ≈10⁻⁵ vol%).
- ⇒ 이 페이지 규율에 붙는 것(`[해석]`): (1) λ · `θ` 지도에 입도를 넣을 때 **가중(부피 · 개수) · fines · 모형 입력 분포**를 같이 적는다 (2) 모형 편의 "균질도 · 병목" 서술은 모형 입력이 측정인지 먼저 본다 (3) 반쪽 셀 XL 양극(≈62 µm)은 SE 입자 한두 개 두께 — 연결을 두께 무관 부피 성질로 읽는 전제(77호 S1b)가 이 체제에서는 시험되지 않았다.

## ★★ 25호가 SI ref 3 으로 가리킨 "DEM 연결성 · 굴곡도 후처리 원전" — 연결성 계산이 없고, 모형 `θ` 는 가정으로 1 이다 (2026-09-29 추가, `assb` 83호)

`raw/papers/jiao2023_electro-chemo-mechanical-se-modulus-conductivity-intergranular-czm.md` (Jiao · … · Xu X. · Liu Y. 2023, *Energy Storage Mater.* 61, 102864 — 순수 모형: 3D 복합 양극 한 번 방전(COMSOL 5.5 + MATLAB) + 2D 입계 CZM).

- **이 편에 `θ` 의 계산이 없다** — `DEM` 0 · `percolat` 0 · `tortuos` 0 · `connect` 본문 0(SI 1 = CAM\|SE "connection … perfect") · 3D 입자 배치 · 입도 · 분율 생성법 인쇄 0. 25호 digest 후속 표 · 원장이 매단 "DEM 입자 데이터 → 연결성 · 굴곡도 후처리 방법 원전" 은 **지면에 없다**(25호 SI 원문 대조 전 — 25호 PDF 미보유).
- **모형 `θ ≡ 1`(구성상)** — CAM\|SE 는 SI 가정 "(5) … assumed as perfect and couldn't be damaged" · `[도표·화소]` y = 37.5 µm 단면 NCM 면적 분율 0.183–0.188 · 원 29 개 서로 닿지 않음(지름 2.8–9.7 µm) · 탄소 · 전자 경로 식 0 — 이온은 연속 SE, 전자는 미인쇄 공급으로 모든 입자가 연결된 것으로 취급된다(`[해석]`). 이 페이지의 1호 `θ`(전도 클러스터 부피 분율)가 들어갈 자리가 없다.
- **"미이용" 은 전부 `η`** — σ 5×10⁻⁶ 에서 "DoD=100%" 에도 NCM 대부분이 비어 있다(`[도표]` 정규화 용량 ≈0.11 · 분리막 쪽 ≲15–20 µm 만 참). 정적 이용률 계수로 읽으면 `θ₀` ≈0.1 로 보일 것이 모형 안에서는 율 한계다(보류 (그) 약 · (두) 약).
- **입계 "loss of contact"** — 2D CZM 의 1차 입자 사이 균열(파괴 사이클 95–1545 · 총 균열 · 피로 파라미터 0) · SI "손상 > 80 % → σ_ion 0" 은 이차 입자 **안** 고립의 자리를 정의만 하고 용량으로 옮기지 않았다 — 이 페이지의 `θ`(입자 단위 연결)와 다른 층위(입자 안 1차 입자).
- ⇒ 이 페이지 규율에 붙는 것(`[해석]`): **"방법 원전" 귀속은 연결 판정 · 경로 계산이 지면에 있는지 확인한 뒤에만 옮긴다**(25호 → 83호가 반례) · 모형 편의 "contact" 는 어느 계면인지(CAM\|SE · 입계 · CAM\|CAM) 먼저 적는다.

## ★★ 25호가 ref 16 으로 가리킨 "계층형 SE → 낮은 굴곡도" 의 원전 — 전자 퍼콜 문턱이 SE 분포를 따라 20 ↔ 40 wt% 를 사이에 두고 갈리고, λ 는 77호 지도 밖이며, 신품 정적 차는 ≤10 % 다 (2026-09-29 추가, `assb` 85호)

`raw/papers/wang2024_fast-kinetics-hierarchical-catholyte-anode-design-ssb.md` (Wang Y. · Li X. 2024, *Adv. Mater.* 36, 2309306 — 단결정 NMC83 1–5 µm · LPSCl1.5 세 판 · 무탄소 · 완전지 · 50 MPa).

- **`θ` 는 없다** — 연결 분율 계산 · 측정 0(`percolat` 5 · 값 0). 대신 **전자 퍼콜 문턱의 표본**(S3a · 0.3 C `[도표]`): NMC:LPSCl1.5 **4:6 → 133 mAh g⁻¹(퍼콜) · 2:8 → ≈3(비퍼콜)** · NMC:LGPS 4:6 → ≈5(비퍼콜) · CNF 2 wt% 로 복구(LGPS 4:6 ≈5 → 122) · SI `[인쇄]` "This is due to the different particle size distributions of the two catholytes." — 68호 식(SE 입도 의존)의 **정성 표본** · 대입은 SE 입도 값 0(공칭 · SEM 범위)이라 불가.
- **7:3 에서 탄소는 해롭다** — CNF 0.5 wt% 가 mixed · large 를 깎고 small 만 미미하게 돕는다(S3b–d) · 73호 VGCF(고 CAM 에서 깎음)와 같은 방향 · 저자 배정 "CNF and/or CNF-induced decomposition will only increase the ionic tortuosity"(측정 0).
- **λ(77호 정의 D_CAM/D_SE)** `[재현]`: CAM 1–5 µm · large SE ≈20 → **0.05–0.25** · small SE 0.3–4 → 0.25–17 — large 판은 77호 지도(0.33–4) **왼쪽 밖**(CAM 이 SE 보다 작다 — 77호 · 25호 · 82호와 반대 기하). 이 편이 [10] 으로 77호를 "large CAM + small SE" 선행으로 인용하면서 자기 기하는 반대라는 점에 유의.
- **신품 정적 차의 상한** `[도표]`: 0.3 C 용량(Si–G 음극) mixed 165 · large 150 · small 152 → 비 0.91–0.92 — SE 판 사이 정적(`θ₀` 형) 차 ≤10 % · 4 C 차(116 ↔ 75 · 55)는 `η`(율 되돌림 S4 ✓). 82호(C/20 결손 ≤17 % 상한)와 같은 모양.
- **부피 분율** `[재현·외부 밀도]`: 70 : 30 wt% → NMC 45.8–42.8 · SE 49.9–53.2 vol%(PTFE 4 %) — NMC 쪽이 82호 47.7 · 73호 42 vol% 점과 같은 띠 · mixed 의 SE 안 small 몫 2/3(실험 절) ↔ 1/3(그림 1b — D3).
- ⇒ 이 페이지 규율에 붙는 것(`[해석]`): (1) "large + small 혼합" 편은 **CAM 과 SE 중 어느 쪽이 큰지**(λ 의 방향)를 먼저 적는다 — 같은 "계층형" 낱말이 반대 기하를 덮는다 (2) 전자 퍼콜 문턱은 SE 종류 · 분포와 함께 적는다(같은 40 wt% 가 LPSCl1.5 퍼콜 · LGPS 비퍼콜) (3) 0.3 C 용량의 판 무관성은 `θ₀` 차의 상한이지 측정이 아니다.

## ★★ 25호가 ref 17 로 가리킨 "CAM 에 SE 코팅 → 저압 개선" 의 원전 — 코팅 쌍의 정적 `θ₀` 차는 첫 충전 등가로 ≈0 이고, "피복률 ×4.26" 은 `D` 고정 GITT 의 분극 이름표다 (2026-09-29 추가, `assb` 86호)

`raw/papers/kim2023_argyrodite-coated-ncm-normal-pressure-assb.md` (Kim J.T. … 2023 *J. Mater. Chem. A* 11, 20549 — NCM523 2차 입자 ≈5–8 µm · LPSCl_LP2 D50 1.44 µm ≈30 nm 코팅 · 복합체 NCM523(_LP2) : Li₆PS₅Cl : VGCF 70 : 27 : 3 · 2032 코인 무외압 · 0.1C · 30 °C).

- **`θ` 는 없다** — 연결 분율 계산 · 측정 0(`percolat` 0 · `tortuos` 0). 대신 **코팅 쌍의 첫 충전 등가**: `[재현]` 202.1 ↔ 201.9 mAh g⁻¹(`[도표]` 겹침) → 통째 고립(정적 `θ₀`) 차 상한 ≈0 · 첫 방전 차 25 mAh g⁻¹ · 100 사이클 68.9 ↔ 93.7 % — 정적 차가 아니라 첫 사이클 안 · 사이클 중 몫.
- **"피복률" 83.9 ↔ 19.7 %** 는 GITT 식 (1) 에 `D`(미인쇄)를 넣은 값 — `θ₀` 로도 면적으로도 옮기지 않는다(곱 축퇴 예순아홉 번째).
- **부피 분율** `[재현·외부 밀도]`: 70 : 27 : 3 wt% → NCM 48 · SE 47 · VGCF 5 vol%(공극 0 가정) · 코팅 LPSCl(NCM 의 4.1 wt%)은 총 SE 의 ≈10 % · 코팅 셀의 70 wt% 기준 미인쇄(총 SE 27 ↔ 29.9 wt%).
- **율 되돌림**: bare 0.1C 복귀 `[도표]` 125 / 시작 138(−9 % 미회복 · 20 사이클) ↔ LP2 146 / 147 — 미회복 몫은 정적(`θ` 또는 `LAM_PE` — Li 재고 ×2.7 라 LLI 밖) · 배정 0.
- ⇒ 이 페이지 규율에 붙는 것(`[해석]`): (1) 코팅 · 공정 쌍은 **첫 충전 등가**를 먼저 검사한다 — 같으면 정적 `θ₀` 차는 ≈0 이고 "접촉 개선" 은 동역학 쪽 이름이다 (2) GITT "피복률" 은 `D` 고정값과 함께만 옮긴다 (3) VGCF 3 wt% 셀은 전자 퍼콜 대조군이 아니다(73 · 85호 무탄소와 다름).

## ★★ 같은 연구실의 설계 종설이 퍼콜 수치를 요약하는 방식 — "≈50 vol%" · ">60 vol% 무탄소" 는 기준이, "3–5 µm" 는 층위(모형)가 떨어진 채 옮겨지고, 73호의 `θ` 어휘("isolated … remain inactive")는 수송 기술자에 흡수된다 (2026-09-29 추가, `assb` 87호)

`raw/papers/minnmann2022_designing-cathodes-cam-ssb-perspective.md` (Minnmann · Strauss · … · Janek 2022 *Adv. Energy Mater.* 12, 2201425 — Perspective · 1차 측정 0 · 같은 1저자의 73호가 [31]).

- **`θ` 는 없다** — `isolat` 0 · 연결 분율 계산 0 · `[인쇄]` §5.1 "Effective electronic and ionic percolation as well as full active material utilization are of prime importance—often expressed by partial effective conductivities." — `[해석]` 이 페이지의 `θ`(정적 연결 분율)가 부분 전도도(경로 · 수송)의 말로 표현된다. 73호 `[인쇄]` "additional CAM particles are isolated from the ion-conducting phase and remain inactive during operation" 의 어휘는 옮겨지지 않았다.
- **부피 분율 넷 — 층위는 인쇄, 기준은 미인쇄**: `[인쇄]` "experimental studies commonly use ≈50 vol% CAM fraction to ensure ionic percolation[14,31,33–35]"(관행) · "geometrical models suggest an optimal composition in terms of active surface area between 60 and 70 vol% CAM fraction depending on the porosity"(모형 이름표 ✅ — [36,37]) · "CAM fractions above 60 vol% may even enable carbon-free cathode composites if the electronic conductivity of the CAM is sufficiently high.[31,36]" · "We therefore anticipate … at least around 70 vol% CAM fraction"(의견 · 인용 0). `[재현]` 73호 "around 42 %"(공극 14 % 포함 Φ) ÷ 0.86 = **48.8 %(고상)** ↔ 63호 49 vol%(고상 AM:SE) — "≈50" 은 두 기준 어느 쪽으로도 같은 크기 · 1호 최적 AM:SE 62/38 · 66/34 · 72/28(공극 5 · 10 · 20 %) ↔ "60–70"(비 기준 ✅ · 72 > 70 · 총 부피면 72/28 @ 20 % 공극 ≈57.6 vol%) · ">60 무탄소" ✅ 73호 61 vol%(공극 포함 기준 · 한 점).
- **입도 — 모형 값에 '실험' 이름표**: `[인쇄]` "for percolation modeling, experimental results indicate that NCM secondary particles with a diameter of 3–5 µm are beneficial for the interparticle connectivity"[36,37] — [36] = 1호 · [37] = 57호 **둘 다 모형** · 1호 입도 효과는 SE 3 µm 고정(크기비 교락 — 1호 G3) · 입도비 규칙 "small SE particles (large CAM/SE particle-size ratio) … favorable for a high packing density"[30,55,57] → [30] = 77호(λ ↑ → θ_CAM ↑ ✅ 방향 · 'packing' 은 77호 어휘 0).
- **그림 6 — 입도 2 × 2 의견 표**: Large CAM × Small SE "+ ionic percolation" · "− electronic percolation (w/o carbon)" — 무탄소에서 작은 SE 의 대가(전자 퍼콜)를 적는다(값 · 인용 0).
- ⇒ 이 페이지 규율에 붙는 것(`[해석]`): (1) 퍼콜 부피 분율은 **기준(공극 포함 Φ ↔ 고상 AM:SE 비)**을 값 옆에 적는다 — 같은 크기가 ×1.16 차이로 두 이름을 가진다 (2) 종설의 "experimental results indicate" 는 층위 근거가 아니다 — 원전(1 · 57호 모형)의 입력 조건(SE 입도 고정)과 함께만 옮긴다 (3) "utilization" 이 부분 전도도로 표현될 때 그것은 수송(경로) 기술자이지 `θ`(연결 분율)가 아니다.



## ★★ 1호 저자 자신의 회고 — "68 vol%" 는 1호 69/31(고상 · 공극 20 % · 균일 5 µm)의 다른 반올림이고, 검증으로 든 73호 조성은 전체 부피 기준이며 문턱 위는 한 점이다 (2026-10-02 추가, `assb` 93호)

`raw/papers/bielefeld2023_useful-models-ssb-simplicity-perspective.md` (Bielefeld 2023 *Batteries & Supercaps* 6, e202300180 — 1 · 57 · 56호 저자의 단독 Perspective · 4차 묶음 파일 53). 1차 측정 · 새 계산 0 — 이 절의 값은 전부 1 · 73호 digest 전사 위의 `[재현]` 이다.

- `[인쇄]` 본문 "Conductive carbon is not required above a CAM fraction of 68 vol%."[16] ↔ 그림 1 같은 문장 + "**(at 20% void space and a uniform CAM particle size of 5µm)**" — 조건은 그림에만 있다.
- `[재현]` 55 / (1 − 0.20) = **68.75** → 1호 인쇄 "below 69 vol% AM and 31 vol% SE (69/31 vol%)"(1호 digest 전사)와 **같은 점**(이 편 내림 · 1호 반올림) — 이 페이지 "인터페이스 사양" 의 위첨자(V 전체 ↔ S 고상) 구분이 회고 인용에서 다시 떨어진 자리. 문장 자체는 1호 digest 전사에 없다(1호 PDF 미대조).
- 검증: 이 편 Minnmann[19] "tested cathode compositions between 25 to 61 vol% NCM622" — 73호 Φ 는 공극 14 % 가정 포함 **전체 기준** → `[재현]` 고상 28.6 · 37.4 · 48.4 · 61.5 · 71.0 % · **문턱 위 1/5**. 73호 그림 4(digest 전사) VGCF 효과 33 vol% **+13 … +19 %** ↔ 61 vol% **−2 … −53 %** — 문턱 양쪽 한 점씩 → 방향 ✅ · 위치 미시험. τ²_el 4.73(고상 61.5 %) → 전자망은 예측 문턱 아래에서 이미 섰다(위 73호 절 "무릎 25–33 vol%" 와 같은 방향).
- 이 편은 22 · 56 · 73호의 반례(식 (8) 과대 · `p_c` 반례 · 무릎)를 언급하지 않고 "This is not the exact same conclusion, but considerably close" 로 닫으며, 전도망 모형을 "broadly applicable" 이라 쓴다 — 적용 조건(무탄소 · 균일 입도 · SE 3 µm · 겹침 없음 · 40 % 문턱)은 붙지 않는다.
- 4단계 예 "Reconstruct electrodes properties from SEM-images"([16]) ↔ 1호 digest 전사: GeoDict 무작위 합성(측정 0) — 이 편 p. 7 은 [16] 을 SEM 재구성 목록과 완전 합성 목록에 동시에 넣는다.

## ★★ 무탄소 복합체의 전자 퍼콜레이션 — σ(χ) 자촉매 차단이 집전체 쪽부터 이용률을 깎고, 집전체 접촉 비 42 → 1 % 가 σ_x,eff 를 −75 % · 0.1 C 용량을 −35 % 움직인다 (모형 · 입력 σ(χ) 위) (2026-11-17 추가, `assb` 109호)

`raw/papers/neumann2020_interfacial-effects-thiophosphate-assb-model.md` (Neumann · Randau · … · Janek · Latz 2020 *ACS Appl. Mater. Interfaces* 12, 9277 — 3D 해상 모형(BEST · CT 재구성) + 자기 실험 · β-Li₃PS₄ \| 무탄소 NMC622 70 : 30 wt \| Li 금속 · 5차 묶음 #5).

- `[인쇄]` NMC622 의 전자 전도도가 리튬화 동안 크게 떨어진다("up to 4 orders of magnitude during lithiation") · 그 차단은 "self-limiting process" 다 · "the decreasing electronic conductivity close to the current collector is the major source of the capacity loss" · 73호가 [31] 로 매단 '이용률 = 연결 입자 수' 정의는 이 편 지면에 0(`utiliz*` 13 회 — 리튬화 정도 뜻 · `isolat*` 0).
- `[도표·벡터]` σ_x,eff 0.173 · 0.171 · 0.135 · 0.043(42 · 30 · 11 · 1 % — 본문 'almost 60%' ↔ −74.9 %) · 표준 전극의 30 % 는 재구성의 집전체 쪽 복셀 잘라내기에 달림.
- ⚠ σ(χ) 는 액체 셀 측정([40] Noh · [41] Amin — 제목 기준 NMC333 · 523)의 적합이고 시험 실험 0.

## ★★ 65호가 [21] 로 · 86호가 [15] 로 · 93호가 [68] 로 가리킨 '용액 SE 침투 전극' — 연결 분율은 없고, GITT 피복률은 위임된 곱이며, 공극 6.3–8.0 % 는 770 MPa · 겉보기 밀도의 계산값이다 (2026-11-17 추가, `assb` 112호)

`raw/papers/kim2017_infiltration-solution-processable-se-conventional-electrodes.md` (Kim D.H. … Jung Y.S. 2017 *Nano Lett.* 17, 3013 — LCO(LiNbO₃) : PVDF : Super P 96:2:2 · 97:1:2 · 98:1:1 · 흑연 : PVDF 95:5 · 92:8 · 침투 SE 11–12 · 21 wt% · 770 MPa · ∅13 mm · 5차 묶음 #8).

- **`θ` 는 없다** — 연결 분율 계산 · 측정 0(`percolat*` 5 회 = 서술). 단면 FESEM/EDXS · HRTEM 은 사이클 전 정성(분율 0).
- **GITT "surface coverage" 56 · 61 · 65 %** — 식 · `D` · BET · 펄스가 [8] 위임(곱 축퇴 처방 아흔다섯 번째 적용 — 위임 배정) · `θ₀` 로도 면적으로도 옮기지 않는다 · 같은 지면 조성 셋의 순서(피복률 최고 98:1:1 ↔ 율 최고 97:1:2)가 어긋난다.
- **바인더 명제의 원문** — `[인쇄]` "free from insulating polymeric binders"(Mixture1) · "ionically insulating property of PVDF"(Mixture2) · "ionic blocking by the NBR binder"(Mixture3) — 65호 "partially block contacts" 의 같은 연구실 선행 · 이 편의 바인더 효과는 첫 충전 −35.6 · 방전 −16(첫 충전 상한이 막지 못하는 꼴 — 정적 몫일 수 있음 · 65호 바인더 쌍 상한 ≈0–42 % 와 다름).
- **부피 분율** `[재현]`: 표 1 SE vol%(26 · 27 · 27 · 22 · 23)는 식 S1 밀도 · wt% 로 **고상 기준**과 가깝다(25.8 · 24.3 · 26.4 · 22.1 · 22.1) · 본문 '29–34 vol %(SE + 공극)' 는 기준 혼합(같은 기준이면 27.7–31.2) · 흑연 행 공극은 ρ_C 2.0 에 매달린다(`[재현·외부 값]` 2.26 이면 ≈15 %).
- ⇒ 이 페이지 규율에 붙는 것(`[해석]`): (1) 침투 · 코팅 공정 쌍은 첫 충전 상한을 먼저(86 · 112호) (2) GITT 피복률은 상수 출처와 함께만 (3) vol% 는 분모(고상 ↔ 공극 포함)를 같이.

## ★ 113호(Han 2021 *Adv. Energy Mater.*) — **SE 부피 분율이 저자 가설의 중심인데 vol% 인쇄 0 — 같은 29.1 wt% 가 LYC 43.4 ↔ LPSX 48.7 vol%(밀도 2.43 ↔ 1.96 · `[재현]` 고상 기준), SE 입도는 같다(≈4 µm)**

`raw/papers/han2021_single-vs-polycrystalline-nca-sulfide-halide-se.md` (5차 묶음 #9).

- `[인쇄]` S/LYC 감쇠 = "the inhomogeneous distribution of single-NCA in the S/LYC electrode, stemming from the smaller particle size of single-NCA and higher specific density of LYC" · 그림 2a "not covered by LYC well and aggregated"(피복 정성) · SE 입도 같음 → "the size effect on cell performance could be ruled out"([69] = 77호).
- `[재현]` NCA : SE : C65 = 70 : 30 : 3 → LYC 셀 NCA 51.3 · SE 43.4 · C 5.3 vol% / LPSX 46.5 · 48.7 · 4.8 · 과량 70 : 50 : 3 → LYC SE 56.1 vol% · LPSX 와 같은 SE 부피를 LYC 로 맞추면 ≈33.8 wt% · C65 밀도 2.0 g cm⁻³ 은 `[재현·외부 값]`.
- `[해석]` 77호 입도비 지도에서 '입도비는 같고 부피 분율이 다른' 쌍 — 그러나 SE 과량 대조에서 세 전극 모두 유지율이 올라(표 S6 · 셀 하나씩) 부피 분율 효과가 S/LYC 에만 있다는 저자 배정은 지면 안에서 서지 않는다(113호 D1).

## 이 페이지가 주장하지 않는 것

- `θ_AM` 이 접촉 손실의 **올바른** 모형이라고 주장하지 않는다. 원문의 `θ` 는 접촉 저항을
  배제한 **정적 상한**이고 시간축이 없다.
- `Q_apparent = θ_AM · Q_material` 은 **우리 해석**이다 — 원문은 용량도 전압도 쓰지 않는다
  (전압축 자체가 논문에 없다).
- 원문이 유효 전도도(S/cm)를 계산했다고 주장하지 않는다. **한 번도 계산하지 않았다** —
  그럼에도 초록이 그 결과를 말한다 (digest §10 불일치 1).
  (그 공백은 **2호가 채웠다** — Clausnitzer 2023 은 식 (5) 로 `σ_eff` 를 S/cm 로 계산해
  Fig. S4 에 찍는다; Fig. 3 은 정규화한 값이다.)
- **4호(Shi 2020)가 `θ_AM` 을 쟀다고 주장하지 않는다.** 4호는 **면적 분율**을 쟀고
  **퍼콜레이션 판정을 하지 않았다** (`percolat*` 0 회). 그리고 그 면적 분율을 이 곱에
  넣으면 자기 실험(압력 회복 60 %p)과 **겉보기로 6 배 어긋난다**(크기는 분극 몫 때문에 미확정).
- **4호의 10.4 %·9.50 % 가 확정값이라고 주장하지 않는다** — 분할 정확도 수치가 없고
  해상도 바닥이 미명시라 **하한**이다.
- ★ **2026-09-28 (65호)**: **57호 Fig. 5d 의 x 축 환산(× 0.85)을 57호 원문의 규약으로 확정하지 않는다** — 57호 digest 의 판독 위치와 1 vol% 안에서 맞는다는 `[재현]` 가설이다.
- ★ **2026-09-28 (68호)**: **68호 해석식이 22호 불활성을 "예측한다" 고 하지 않는다** — 한 점씩은 SE 입도를 골라 맞출 수 있을 뿐이고, 세 점의 패턴은 저자 배정 읽기로 재현되지 않는다. 22호 SE 입도 · d₅₀ ↔ Sauter 환산이 지면에 없고, `√P` 가 [31] 의 식인지도 미열람이다.
- ★ **2026-09-28 (73호)**: **전자 σ 무릎을 `p_c` 의 측정으로 쓰지 않는다** — σ 는 연결 여부와 경로 폭을 함께 품고, 무릎 위치는 두 조성(24.6 ↔ 32.2 vol%) 사이 한 칸이다. 32 vol% 고립 몫 ≲13 % 도 저자 배정(VGCF 쌍) 위의 상한이다.
- ★ **2026-09-28 (75호)**: **75호 모형에 고립이 없다고 하지 않는다** — DNS 미세구조에는 고립 클러스터가 있을 수 있고(저자 서술), σ_eff 계산이 그 효과를 평균으로 품는다. 주장은 **균질 모형에 고립 분율의 자리가 없어 용량으로 번역되지 않는다**는 것까지다.
- ★ **2026-09-29 (76호)**: **SE 부피 분율 · 문턱 통과 자리를 이 편의 값으로 쓰지 않는다** — 흑연 · LPSCl 밀도는 다른 편의 외부 값이고 공극률은 0 으로 둔 `[재현]` 이다. 영상의 "60 ↔ 80 % 전이" 와 S1 급락(40 → 60 %)의 어긋남은 반정량 판독 위의 긴장이지 어느 쪽이 틀렸다는 판정이 아니다.
- ★ **2026-09-29 (77호)**: **이 편 DEM `θ` 가 틀렸다고도, 거울 평균장이 맞다고도 하지 않는다** — 첫 충전 상한 위반은 `[도표]` 판독 · 기준 셀 하나 · 조건당 셀 1 위의 검사이고, 거울 평균장은 원전들 어디에도 없는 우리 확장이다. Fig. 7b 가 무엇을 그렸는지도 확정하지 않는다(7a 환산도 두 상 부피분율도 아니라는 것까지).
- ★ **2026-09-29 (82호)**: **82호의 용량 비를 `θ` 로 쓰지 않는다** — 연결 분율은 계산되지 않았고, C/20 결손의 `θ` · `A_eff` · 첫 사이클 손실 배분은 이 편 자료로 갈리지 않는다. 77호 지도 대입은 λ 정의만 같은 우리 산술이다.
- ★ **2026-09-29 (83호)**: **25호의 DEM 굴곡도 · 이용률 계산이 틀렸다고 하지 않는다** — 25호가 원전으로 가리킨 83호 지면에 그 방법이 없다는 것까지이고, 25호 SI 의 해당 문장은 다시 보지 못했다. 83호 단면 분율 0.187 은 단면 하나의 화소 판독이다.
- ★ **2026-09-29 (85호)**: **85호의 0.3 C 용량 무관성을 `θ₀` 의 측정으로 쓰지 않는다** — 상한(≤10 %)까지이고 셀 하나씩 · 음극이 다른 비교(2a Si–G ↔ 2h Si–Cl)다; 25호 ref 16 귀속은 "주장의 선행 ✅ · 측정 0" 까지다.
- ★ **2026-09-29 (86호)**: **86호 코팅 쌍의 `θ₀` 차가 0 이라고 단정하지 않는다** — 첫 충전 등가는 CV 몫(종료 조건 미인쇄) · 기생 전하(bare CE 결손) · 셀 산포(3–5 %) 위의 상한이다; "피복률" 을 틀린 값이라고도 하지 않는다 — `D` 가 없어 재현 불가하다는 것까지다.
- ★ **2026-09-29 (87호)**: **"≈50 vol%" 가 73호(42 %)와 모순이라고 하지 않는다** — 기준(공극 포함 ↔ 고상)에 따라 같은 크기라는 산술(42/0.86 = 48.8)까지이고, 이 종설이 어느 기준을 뜻했는지는 인쇄되지 않았다. 1호 "3–5 µm" 가 틀렸다고도 하지 않는다 — 모형 값이 "experimental" 이름표로 옮겨졌다는 것까지다.
- 93호의 회고를 1호 판정의 새 근거로 쓰지 않는다 — 회고 문장의 조건 · 기준을 복원한 것까지이고, "68 vol%" 문장의 1호 원문 존재는 1호 digest 전사 기준이다. VGCF 두 점은 73호 digest 의 `[도표]` 전사다.
- ★ **2026-11-17 (112호)**: **112호 침투 전극의 공극 6.3–8.0 % 를 측정된 void 로 쓰지 않는다** — 질량 · 두께 · 겉보기 밀도의 계산값(식 S1 · 770 MPa · 셀 밖 전극)이고 흑연 행은 밀도 가정에 매달린다. GITT 피복률 56–65 % 도 `θ₀` 로 옮기지 않는다(위임된 곱).

## 관련
- [[assb-apparent-capacity-decomposition]] — 이 곱에 **셋째 항 `η(i)`** 를 더한다. 반례와 분리 시험.
- [[assb-pressure-reapplication-separation-test]] — **이 `θ_AM` 을 (부분적으로) 되돌리는 조작.**
  4호의 실측이 여기 있고, 위 6 배 간극의 다른 쪽 끝이다.
- [[assb-contact-loss-vs-lampe]] — 닻 질문. 이 개념이 그 미결 항목 1 에 답한다.
- [[fitting-degeneracy]] — 액체셀 축퇴. 여기서 재현될 자리를 이 페이지가 지목한다.
- [[near-optimal-set-width-measurement]] — 화학 무관한 폭 측정기. 이 forward map 위에도 걸린다.
- [[np-lip-ocv-reparametrization]] — 닫힌 형태 null 방향의 선례.
- [[mode-identifiability-unmeasured-lineage]] — "모두가 안 잰 것" 원장의 형식.
