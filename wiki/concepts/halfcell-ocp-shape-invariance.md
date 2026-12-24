---
title: 반쪽전지 OCP 형상 불변 가정과 그 파괴 (blend 전극)
description: "The α·β affine-rescaling premise behind every electrode-balancing diagnostic, where it breaks for Si/graphite blends, and the directional bias it leaves in LLI/LAM"
created: 2026-09-10
updated: 2026-12-24
type: concept
tags: [battery, degradation, research]
sources: [raw/papers/asheruddin2025_phantom-lam-lli-ir-hysteresis-dma.md, raw/papers/khalik2021_dfn-grouping-sensitivity-parameter-estimation.md, raw/papers/schmitt2022_sic-ocp-shape-change-degradation-modes.md, raw/papers/2026-09-21-siwon-kim-si-gr-ica-lam-si-gitt-ocp.md, raw/papers/birkl2017_degradation-diagnostics-ocv.md, raw/papers/dubarry2012_synthesize-degradation-modes.md, raw/papers/lin2024_ocv-degradation-mode-identifiability.md, raw/transcripts/2026-09-14-bms-handoff-width-and-wiki-candidates.md, raw/papers/oh2025_maxwell-protocol-nondestructive-assb-health.md, raw/papers/spencerjolly2023_ag-graphite-interlayer-structural-changes.md]
confidence: medium
explored: false
verificationStatus: unverified
claimType: mixed
evidenceScope: multi-source-primary
---

# 반쪽전지 OCP 형상 불변 가정과 그 파괴 (blend 전극)

## 정의

electrode balancing 계열 진단([[dubarry-mechanistic-mode-synthesis]],
[[birkl-ocv-degradation-diagnostic]], 우리 파이프라인)은 모두 다음을 깔고 있다:

> **열화한 전극의 OCP 곡선은 pristine 곡선의 아핀 변환(선형 스케일 + 평행이동)
> 으로 얻어진다.** 즉 곡선의 **모양은 불변**이고, 열화는 좌표축의 늘림·이동으로만
> 나타난다.

Schmitt et al. 2022 (JPS 532, 231296) 가 이 전제를 원문 그대로 진술한다
`[인쇄]`: "The shape of the OCP curve of the individual electrodes is
**generally regarded to be invariant** during battery aging… the OCP curve of an
aged electrode can be obtained by **linear scaling** of the OCP curve of a
pristine electrode."

이 가정이 있어야 4-파라미터 창 좌표 `(α_cat, β_cat, α_an, β_an)` 가 열화 상태를
**완전히** 기술한다고 말할 수 있다.

## 어디서 깨지는가

`[인쇄]` Schmitt 2022 의 실험적 답: **음극이 blend (Si/graphite) 일 때**.

blend 전극의 OCP 는 두 성분 곡선의 합성이다 (Schmidt et al. [9] 모델, 식 14–15):
```
Q_blend(U) = γ_Si · Q_Si(U) + (1 − γ_Si) · Q_G(U)
U_blend(Q) = f⁻¹(Q_blend(U))
```
`γ_Si` = 음극 총 용량 중 Si 가 제공하는 분율. **Si 가 graphite 보다 빨리
열화**하면 `γ_Si` 가 줄고, 위 합성의 결과로 **곡선의 모양 자체가 바뀐다**
(graphite·Si DV peak 가 낮은 전극 SOC 쪽으로 이동). 아핀 변환은 이 변형을
표현할 수 없다.

`[인쇄]` 측정된 파괴의 크기 (LG INR18650-MJ1, 25 °C, C/2 충전 / 1 C 방전):
**γ_Si = 9.52 % (pristine) → 5.55 % (488 EFC)** = **초기값의 약 58 %**.
반면 같은 셀의 **NMC-811 양극은 형상이 유지된다** (선행 논문 JPS 506, 230240).

## 왜 중요한가 — 축퇴와 구별되지 않는 편향을 만든다

★ 핵심은 `γ_Si ↓` 와 `α_an ↓` 가 **full-cell 관측에 같은 서명을 남긴다**는 것이다.
둘 다 full-cell DV 에서 **음극 feature 를 왼쪽으로 민다**. Schmitt 의 문장
`[인쇄]`: "**As both effects would lead to the same results with regard to the
full-cell OCV**, the left-shift of the anode peaks in the full-cell DV can be
**misinterpreted as resulting solely from an overall anode active material
loss**."

따라서 형상 불변을 강제하면 모드 추정이 **무작위 오차가 아니라 방향이 정해진
편향**을 받는다 `[인쇄]` (486 EFC 셀):

| 모드 | pristine 곡선 강제 | 형상 변화 고려 | 편향 |
|---|---|---|---|
| LAM_an | 15.5 % | 13.1 % | **+2.4 pp 과대** |
| LAM_cat | ≈2.3 % `[도표]` | ≈5.3 % (측정한 aged 곡선) · ≈6.5 % (blend) `[도표]` | **≈3 pp 과소** (aged 곡선 기준 · blend 기준 ≈4.2 pp) |
| LLI | ≈13.2 % `[도표]` | ≈14.2 % `[도표]` | **≈1.1 pp 과소** |

그리고 **적합도는 이 선택을 거의 구별하지 못한다**: full-cell OCV 재구성 RMSE
**9.9 → 8.2 mV** (Δ 1.7 mV). 그런데 **"어느 전극이 충전 종료를 제한하는가" 라는
정성적 결론은 뒤집힌다** (음극 제한 → 음극 비제한).

`[해석]` 이것은 [[fitting-degeneracy]] 와 **같은 증상, 다른 원인**이다.
축퇴는 *데이터가 방향을 못 정하는 것*이고 이쪽은 *모델이 틀린 것*
(model misspecification)이다. 그런데 관측에서 보이는 모습 — 적합도는 그대로인데
파라미터가 크게 움직인다 — 은 구별되지 않는다. **우리 좌표 자체가 불완전할 수
있다**는 것이 이 개념 페이지가 위키에 있어야 하는 이유다.

## 처방과 그 대가

`[인쇄]` Schmitt 2022 가 비교한 세 가지:

| 처방 | 내용 | 대가 |
|---|---|---|
| ① 무시 | pristine 곡선 + α·β 만 | 위 표의 방향성 편향 |
| ② 다시 잰다 | 같은 열화 상태의 aged half-cell OCP 를 측정해 입력 | **셀을 뜯어야 한다** → 진단법이 못 된다. 분석용으로만 |
| ③ **γ_Si 를 자유 파라미터로** | pristine 순수 Si·graphite 곡선으로 blend 모델을 세우고 `γ_Si` 를 4개 정렬 파라미터와 **동시 최적화** (5-파라미터) | 자유도 4→5, **`γ_Si` ↔ `α_an` 새 축퇴 위험 (저자 미검사)**, 성분별 pristine 곡선 필요, 평형·병렬 lithiation 가정 |

③ 이 저자의 제안이며 **부수 이득**이 하나 있다: full-cell 저전류 충전 곡선만으로
`γ_Si` 를 비파괴 추정할 수 있고, 그 값이 half-cell 로 얻은 값과
**0.8 pp 이내**로 맞는다 (다만 full-cell 쪽이 7/7 점 모두 위 = **계통 편향**).

`[해석]` ②③ 어느 쪽도 **모드 추정치의 정확성을 독립적으로 검증하지 않는다**.
Schmitt 가 "validity 가 개선된다" 고 말할 때 근거는 (i) RMSE 1.7 mV 감소,
(ii) `γ_Si` 교차 일치 두 가지뿐이며, **LAM_an = 13.1 % 가 15.5 % 보다 참에
가깝다는 독립 측정은 없다**. 이것은 측정 논증이 아니라 **모델 선택 논증**이다.

## 이 위키에서의 적용

1. **우리 좌표의 유효 범위 표시.** `degradation-degeneracy` 는 합성 truth 를
   PyBaMM 으로 만들므로 형상 불변이 **정의상 참**이다 (같은 OCP 함수를 쓴다).
   즉 우리가 재는 축퇴는 **형상이 불변인 이상적 조건에서의 값**이고, 실제
   Si/graphite 셀에서는 여기에 형상 오설정 편향이 **더해진다** (실제가 더 나쁘다고는 이 자료로 말할 수 없다 — '합성 결과 = 하한' 은 철회된 주장이다).
2. **[[halfcell-window-parametrization-lineage]] 의 다섯 번째 파라미터.**
   `γ_Si` 는 여분을 **죽이는** 처방이 아니라 **늘리는** 처방이다 — 그 표의 세
   처방(등식/사전믿음/안 만들기)과 직교하는 네 번째 방향.
3. **[[np-lip-ocv-reparametrization]] 의 2 자유도 정리와의 관계.** Lin & Khoo 는
   *전극 OCP 함수가 고정일 때* 형상이 두 비(比)에만 의존함을 보였다. blend 전극은
   그 **함수 자체를 `γ_Si` 로 매개화된 족(family)** 으로 바꾼다 → 자유도가
   2 → 3 이 되고, 정리의 전제가 성립하지 않는다.
4. **검증 체크리스트**: 실셀 데이터에 electrode balancing 을 적용할 때
   (a) 음극이 blend 인가, (b) 그렇다면 `γ_Si` 를 자유롭게 뒀는가,
   (c) 뒀다면 `γ_Si` ↔ `α_NE` 상관을 뽑았는가. (c) 를 한 논문은 아직 없다.

## ★ 원전이 재지 않은 자리의 첫 숫자 (2026-09-14, `bms-balancing/` 실측)

Schmitt 2022 는 본문에서 `γ_Si` 와 `α_an` 이 **같은 서명을 남긴다**고 적어 놓고
그 폭을 **재지 않았다** (논문에 identifiability · degeneracy · confidence region
이라는 단어가 없다). 서브 브랜치가 그 자리의 첫 숫자를 냈다.

논문이 "좋은 재구성" 이라 부른 **pOCV RMSE 12 mV** 문턱 안에서:

| 유도량 | 폭 |
|---|---|
| LAM_NE | −4.38 % ~ +13.00 % → **17.4 %p** |
| LLI | **1.14 %p** |

⚠ **문턱을 떼고 인용하면 안 된다.** 그 12 mV 는 **다른 셀·다른 목적함수**에서
온 값이고, 문턱을 8 / 10 / 11 / 12 mV 로 옮기면 폭이
7.25 / 13.59 / 16.00 / 17.38 %p 로 변한다. 12 mV 가 받아들이는 점 중에는 이
연구 자신의 결합 목적함수에서 최적보다 **42.9 % 나쁜** 것이 있다.

이 폭이 어떻게 측정됐는지(그리고 왜 등방 표집이나 Hessian 으로는 못 재는지)는
[[near-optimal-set-width-measurement]]. 수치의 정본은
`bms-balancing/FINDINGS.md` §5-1 (산출 `bms-balancing/out/profile_gamma_300_0009_Li.csv`) 이고 이 줄들은 사본이다.

## 반대 해석 / 데이터 공백

- **`γ_Si` 변화가 형상 변화의 유일한 원인이라는 보장이 없다.** graphite 자체의
  변화, 전극 불균일(Schmitt 자신이 stage 2 peak 높이 감소를 inhomogeneity 탓으로
  돌린다), SEI/kinetic 효과가 `γ_Si` 로 흡수됐을 수 있다 — 검정되지 않았다.
- **Si OCP 곡선이 남의 논문(결정질 Si, Li & Dahn 2007)에서 왔다.** 대상 셀은
  SiO_x 다. `γ_Si` 의 **추세**는 강건해도 **절대값**(9.5 %, 1.08 wt.%)은 아니다.
- **aging state 당 셀 1개, 오차 막대 없음.** 같은 그림에서 LAM_cat 이 **−2.6 %**
  (물리적 불가) 까지 내려간다 → 추정 잡음이 주장하는 효과 크기(1–3 pp)와 **같은
  자릿수**다. 따라서 위 편향 표의 숫자는 **방향은 신뢰, 크기는 유보**로 읽는다.

## ⚠ ASSB 축에서 온 두 번째 반례 (2026-09-16) — **모집단이 다르다**

> 아래는 **전고체 무음극 중간층**의 관측이다. 이 페이지 본문(액체셀 Si/graphite
> blend)과 **모집단이 다르므로 섞지 않는다.** `assb` 축의 정본은
> [[assb-contact-loss-vs-lampe]] 이고 상세는 [[ag-c-interlayer-lithium-phase-path]].

이 페이지의 파괴 사례(Schmitt 2022)는 **사이클에 따라 형상이 바뀐다**는 것이었다.
Spencer-Jolly 2023 (`assb` 7호)은 **한 사이클 안에서** 같은 가정을 깬다:

- `[인쇄]` "The structural changes on discharge are **not simply the reverse** of those
  on charge." **충전 경로에 존재하지 않는 상(LiAg 의 UPb 다형)이 방전 경로에 나타난다.**
- 논문은 그것을 **열역학적 안정성**으로 설명한다(`[인쇄]` "more stable … when it is
  Li deficient"), **동역학이 아니다.** 그리고 율은 **≈C/68**(30 µA cm⁻², 상온)다.
- `[해석]` → **`i → 0` 으로 지울 수 있는 이력이 아니다.** 한 전극에 **충전용 OCP 와
  방전용 OCP 가 따로** 있어야 한다는 뜻이고, 이는 α·β 아핀 재척도 전제의
  **형상 고정**보다 앞단에서 깨진다.
⚠ 정량은 없다 (상 분율·Rietveld 0) — **방향만** 읽고 크기는 읽지 않는다.

## ★ 세 번째 파괴 방식 — 액체셀 Si/graphite 에서 **한 사이클 안**의 방향 의존 (2026-09-22)

위 ASSB 반례는 모집단이 달랐다. **같은 모집단(NCM811 ‖ Si–graphite, 이 페이지
본문의 셀 계열)에서 같은 종류의 파괴**가 2026-09-21 BML 주간 보고
(`raw/papers/2026-09-21-siwon-kim-si-gr-ica-lam-si-gitt-ocp.md`, 김시원; 그림 8장
직접 봄)에 나왔다. 발표자는 이것을 "이력" 이라 부르지 않는다 — `[인쇄]` 는
"**충/방전 GITT-OCV 의 최적 fit OCP 가 다름**" 한 줄이다.

| 자리 | 덱이 보인 것 |
|---|---|
| p.2 음극 GITT-OCV (준평형) | `[도표]` Si-graphite 와 graphite 의 차이가 **delithiation 가지에서 ≈0.3 V(SOC_NE 35–100 %)**, lithiation 가지에서 ≈0.05–0.1 V — `[인쇄]` "방전(delithiation) 그래프에서 Si 기여도 두드러짐" |
| p.3 Si OCP 문헌 8종 | `[도표]` **8종 모두 닫힌 루프**(위 가지 = delith., 아래 = lith.), 중간 용량에서 가지 간격 ≈0.1–0.3 V. Li 는 위 가지가 ≈0.4 V 평탄, Lu 는 단조, Jiang 은 계단 |
| p.4 방전 GITT-OCV 적합 | `[도표-인쇄]` **Lu OCP: γ_Si 30.5 %, RMSE 20.36 mV ("Lithiation fitting 시 최적")** ↔ **Li OCP: γ_Si 25.7 %, RMSE 15.23 mV** — 방전 데이터에는 Li 가 맞고, 충전 데이터에는 Lu 가 맞는다 |

`[해석]` 세 가지가 이 페이지에 붙는다.
1. **파괴의 층위가 하나 더 앞이다.** 본문(Schmitt)은 *사이클에 따라* 형상이
   바뀐다는 것, ASSB 반례는 *한 사이클 안에서* 충·방전 곡선이 다르다는 것이었다.
   이 덱은 후자를 **액체셀 Si 음극의 GITT(준평형) 데이터**로 보인다 — 그리고
   문헌 Si OCP 8종이 예외 없이 두 가지를 갖는다는 것은, "고정 OCP 함수 하나" 라는
   전제가 **문헌 입력 단계에서** 이미 성립하지 않았다는 뜻이다. Si 의 이력은
   `i→0` 으로 지워지지 않는 것으로 널리 알려져 있으나, 그 문헌 확인은 이 위키에
   아직 없다 (후속 후보: 덱이 성만 적은 8종의 서지 확정).
2. **라벨이 OCP 출처에 ≈5 %p 민감하다.** 같은 방전 데이터에서 Si OCP 를 바꾸면
   γ_Si 가 25.7 ↔ 30.5 %. 이것은 잡음이 아니라 **모델 입력 선택에 대한 라벨
   민감도**이며, 본문의 "Si OCP 가 남의 논문에서 왔다" 는 데이터 공백이 수치를
   얻은 것이다. 두 RMSE(15–20 mV)는 어느 쪽도 Schmitt 의 "좋은 재구성" 12 mV
   (full-cell 좌표라 직접 비교는 아니다) 위다.
3. **처방 ③ 의 대가가 야생에서 처음 보였다.** 같은 덱 p.6 이 처방 ③(γ_Si 를
   자유 파라미터로) 을 실제로 돌린 첫 궤적을 보인다 — knee 이후 셀 1개, `[도표]`
   `LAM_Si` **0 → −20.5 → −23 → −9 → +50 %**, `γ_Si` 20.5 → 25.3 → 11.4 %,
   `LAM_Gr` +6 → −0.5 %. 덱은 "정량화 결과가 LAM_Si 반영" 이라고만 적고
   음수를 언급하지 않는다. `[해석]` Si 활물질이 20 % 늘었다는 값은, 본문 표
   "처방 ③ · 대가" 칸의 **`γ_Si ↔ α_an` 새 축퇴(저자 미검사)** 가 실물에서
   나타난 모양으로 읽힌다 — 오차 막대·초기값 민감도·목적함수 값이 0 이라
   확정은 아니다. 이 페이지 "적용" 4번 체크리스트 (c) `γ_Si ↔ α_NE` 상관을 뽑은
   논문은 여전히 없고, 이 덱도 뽑지 않았다.
4. **덱은 full-cell 적합(p.5·p.6)에 어느 방향의 음극 OCP 를 넣었는지 적지
   않는다.** 방향 의존을 보인 뒤 한 함수로 적합했다면 그 오설정이 모드 편향으로
   간다 — 본문 편향표(LAM_an +2.4 pp 등)와 **같은 종류, 다른 원인**이다.

⚠ 셀 화학·모델명이 이 덱에 인쇄돼 있지 않다 (09-02 덱의 MJ1 연속선상으로
추정). 그리고 half-cell 적합의 γ_Si(25.7–30.5 %)와 full-cell 적합 Cycle 0 의
γ_Si(≈20.5 %), Schmitt 의 MJ1 pristine 9.52 % 가 서로 다르다 — 정의·OCP 출처·셀이
다를 수 있어 직접 비교하지 않는다 (raw digest 공백 11).

## ★ 아핀 전제의 **두 번째 상태함수 검사** — ΔS(x) (2026-09-22, `assb` 14호 Oh 2025)

`raw/papers/oh2025_maxwell-protocol-nondestructive-assb-health.md` → [[assb-maxwell-ocv-derivative-channels]].
Oh 2025 는 ASSB 셀(NCM811‖LPSCl‖Li)에서 `ΔS(x) = −F(∂E/∂T)_P` 를 5 % SOC 마다 잰다 —
`E(x)` 와 **같은 상태함수의 다른 편미분**이다. `[해석]` 이 페이지의 아핀 전제(열화 전극
OCP = pristine 곡선의 `α·β` 변환)가 맞으면 **`E(x)` 와 `∂E/∂T(x)` 가 같은 `(α, β)` 로
재조정돼야 한다** — 두 곡선의 `(α, β)` 가 어긋나면 `E(x)` 하나로는 못 보던 방식으로 전제가
깨진 것이다. 그리고 `∫(dS/dx)dx` 는 상태함수 차이라 **비균질·아핀 어느 쪽도 총합을 못
바꾼다** — `[도표]` 14호의 ΔS 는 100 사이클 전·후에 곡선 평균이 ≈ −3.5 → +1.5 J mol⁻¹
K⁻¹ 로 **부호가 바뀐다**(sum rule 위반 후보 = 재료 변화·창 변화·음극 항 중 하나). 논문은
이 뺄셈을 안 한다. ⚠ 14호의 ΔS 는 **OCV 축**이라 SOC 축 변환이 먼저이고, 실셀 1 종·3 셀·
전·후 2 점이다.

## ★ 형상을 빌리면 오차가 다른 전극으로 간다 — 그리고 분해 쌍도 셀 EMF 를 ±10 mV 로만 맞춘다 (2026-10-02, `assb` 95호 Khalik 2021 · ⚠ 액체 DFN 도구)

`raw/papers/khalik2021_dfn-grouping-sensitivity-parameter-estimation.md` §(c) (Khalik · Donkers · Sturm · Bergveld 2021
*J. Power Sources* 499, 229901 · 4차 묶음 파일 55). 이 편은 형상 불변을 **검사하지 않는다** — 열화 0 · 신품 셀 둘.
대신 이 페이지 전제의 **신품 · 평형 쪽 잔차**를 두 구성으로 보인다(`[재현·벡터]` 그림 2 벡터 판독 — 저자는 이 수를 적지 않는다):

| 구성 | 무엇을 고정하나 | 잔차가 어디로 가나 |
|---|---|---|
| 경우 2 (분해 전극 OCP 쌍 + 창 맞춤 — 우리 α·β 와 같은 연산) | 두 곡선의 형상 | 쌍 `U_p − U_n` ↔ 셀 EMF **−9.5 … +13.5 mV**(SOC 0.03–1 · 0.1–1 rms 5.8 mV) — 창 정렬 뒤에도 남는 형상 불변 가정의 잔차 |
| 경우 1 (문헌 흑연 `U_n` 을 빌리고 `U_p = U_EMF + U_n` 으로 정의) | 음극 형상(빌림) · EMF 정확 일치 | 빌린 `U_n` 의 형상 오차가 **양극 곡선으로 1:1** — (계산 − 측정) `U_p` = (가정 − 측정) `U_n` ±0.01 V · SOC 0.1–1 에서 **+6 … +54 mV**(평균 +26) · 그리고 창 넷은 OCV 채널에서 정의상 무정보(`[인쇄]` "the same EMF-SOC relation can be reached with any choice between 0 and 1") |

`[해석]` 이 페이지에 붙는 것 셋.
1. **경우 2 의 ±10 mV 는 "형상 불변" 이 신품 · 같은 셀 계열에서도 mV 단위로 안 맞는다는 값 하나다** — 분해 반쪽전지 곡선
   (액체 · Ni-rich ‖ Si-흑연 — 참고문헌 [24] 제목 기준 · 본문은 화학 미인쇄)을 창으로 놓아도 셀 EMF 를 ±10 mV 로만
   재현한다. 이 편이 "식별성을 가장 크게 해친다" 고 보인 합성 EMF 오차(진폭 3 mV · RMS 2.1 mV)보다 크다. 우리 합성 truth 는
   형상 불변이 정의상 참이므로(위 "적용" 1) 이 크기가 **형상 오차 주입 시험의 크기 참고값** 후보다(한 셀 · 측정법 미인쇄 ·
   이 페이지 본문 셀과 같은 셀인지 모름).
2. **경우 1 은 처방 ①(무시 — 두 형상 모두 고정)의 반대쪽 극단이다** — 형상 하나를 빌리고 다른 형상을 완전히 자유로 두면 EMF 는 정확히
   맞지만 오차가 **전극 사이 배분**으로 숨는다. Si-흑연 음극 자리에 흑연 곡선을 빌린 셈이라(`[해석]` — 이 편은 Si 언급 0)
   이 페이지의 `γ_Si` 몫 모양이 경우 1 에서는 **양극 곡선으로 넘어가고**, 형상 고정(경우 2 · 우리)에서는 창으로 흡수된다
   — `γ_Si ↓` ↔ `α_an ↓` 같은 서명의 다른 판.
3. **형상에 준 자유도만큼 창의 OCV 정보가 줄어든다** — 형상 고정(경우 2): OCV 가 창의 두 조합을 정한다
   ([[np-lip-ocv-reparametrization]]) · `γ_Si` 자유(처방 ③): 한 매개변수만큼 연다(`γ_Si ↔ α_an` 위험 — 저자 미검사) ·
   한쪽 형상 완전 자유(경우 1): 0 — [[halfcell-window-parametrization-lineage]] 여덟 번째 축.

⚠ 그림 2 의 EMF 가 같은 편 그림 3 의 Cell 2 EMF 와 SOC 0.2–1 에서 21–59 mV 다르다(측정법 미인쇄) — 위 잔차의 기준선 자체가
하나가 아니다. 그리고 이 편의 경우 1 권고("the modeled EMF coincides exactly with the measured EMF (by definition)")는
출력 기준이다 — 창 · 전극 배분의 정확성을 말하지 않는다.

## ★ 처방 ③ 을 실셀의 가지 · 창 · IR 에 건 출판 사례 — 음수 · 비단조 구성요소 LAM (2026-10-06, Asheruddin N 2025 · arXiv 사전인쇄)

`raw/papers/asheruddin2025_phantom-lam-lli-ir-hysteresis-dma.md` → [[pocv-nonequilibrium-mode-bias]]. 이 페이지 본문과 같은 모집단
(NMC811 · 고 Ni NCA ‖ C/SiOx 21700) 에 **처방 ③** (`φ_Si` 를 창 넷과 함께 맞추는 5 매개, 원문 식 4–7 — 같은 전위 blend) 을 걸고 **가지 ·
창 · IR 보정**만 바꾼다. 이 페이지에 붙는 것 넷:

1. **세 번째 파괴 방식 (한 사이클 안 방향 의존) 의 실셀 DMA 크기.** 같은 3.0–4.2 V 창에서 충전 가지가 Si-LAM 을 최대 14.38 pp 작게,
   LAM_PE 를 3.42 pp · LLI 를 5.36 pp 크게 낸다 `[인쇄]`. 원문은 DMA 에 가지별 기준 곡선을 썼는지 적지 않는다 — 측정 가지와 기준 가지가
   다르면 위 2026-09-22 절 4 번 ("방향 의존을 보인 뒤 한 함수로 적합") 의 실물이다.
2. **`γ_Si ↔ α_an` 새 축퇴의 세 번째 야생 모양.** 충전 가지에서 Si-LAM ≈−1 % (초기) · 흑연 LAM ≈−1.85 % (말기) `[도표]` — 원문은
   "under/over-compensation inside the NE decomposition" 이라 부르고 재지 않는다. 그리고 **권고 가지 (방전) 에서도** 흑연 LAM 이 ≈6 % →
   ≈2 % 로 내려간다 (비단조) `[도표]`. 2026-09-21 덱의 `LAM_Si −20.5 → +50 %` 에 이어 같은 꼴이 출판본에 나왔다.
3. **체크리스트 (c) 는 여전히 0.** `φ_Si` 값 · `φ_Si ↔ 창` 상관 · 다중 시작 0. 대신 판독값으로 역산한 신품 Si 몫이 구성마다 다르다 —
   전체 창 방전 ≈0.23 (일정) · 공통 창 충전 ≈0.3 · 공통 창 방전은 ≈850 · ≈1250 Ah 에서 어떤 `φ ∈ [0,1]` 로도 원문의 blend 규칙이 성립하지
   않는다 `[재현]` (digest §2-m). 같은 셀의 '물질 상수' 가 가지 · 창에 따라 움직인다는 것은 `γ_Si` 가 형상 오설정을 흡수하는 통로라는 이
   페이지의 경고와 맞다.
4. **'적용' 1 에 한 줄**: 우리 truth 의 Si 상은 current sigmoid 이력 OCP 이고 (`degradation-degeneracy/configs/base.yaml` 15–17 행),
   적합은 방전 가지 + 탈리튬화 기준이다 (`src/halfcell.py` 87–106 행) — 노화에 대한 형상 불변은 정의상 참이고 **가지는 일치시켜** 맞춘다.
   이 편이 보인 가지 · IR 편향은 우리 조건 밖이다.

⚠ 사전인쇄 · 셀 종류당 1 개 · 참값 0 · 내부 불일치 다수 (digest §2) — 방향만 읽고 크기는 유보.

## ★ 같은 연구실이 처방 ③ 을 최종 방법으로 채택 — 정성 관측만 (2026-10-13 · 원자료 비공개)

2026-10-07 BML 연구세미나 (22p 연구의 후속) 가 처방 ③ (`γ_Si` 자유 5 매개) 을 최종 방법으로 채택했다. 덱과 녹취는 사용자 결정으로 이
저장소에 두지 않는다 (공개 저장소 · 협업 셀 자료). 이 페이지에 붙는 것을 수치 없이 적는다 — 1–3 의 관측은 저장소 자료로 대조할 수 없다 (미확인).

1. **채택 근거가 둘이었다:** "예상한 추세와 맞는가" 와 "문헌 Si OCP 8 종 중 평균 RMSE 최저". 본문 "처방과 그 대가" 의 `[해석]` — 모델 선택
   논증이고, 정확성을 독립적으로 검증하지 않는다 — 이 그대로 적용된다. 앞의 2026-09-22 절이 보인 두 민감도 (라벨이 OCP 출처에 민감 · 최적
   출처가 가지에 따라 다름) 도 남는다. 평균 RMSE 는 두 가지를 섞어 버린다.
2. **같은 시점에서 두 방법의 `γ_Si` 가 크게 어긋났다:** half-cell GITT 로 `γ_Si` 를 먼저 정하는 track ↔ full-cell 에서 함께 맞추는 track. 그리고
   한 track 은 음수 LAM_NE 를 냈다. "적용" 4 번의 체크리스트 (c) — `γ_Si ↔ α_NE` 상관 — 는 이번에도 뽑지 않았다.
3. **위치별 half-cell 에서 탭 쪽 음극의 Si 신호가 먼저 사라졌다.** 형상 변화가 전극 안에서 균일하지 않다는 뜻이다. 셀 평균 `γ_Si` 하나로
   기술하는 것 자체가 근사다 — "반대 해석 / 데이터 공백" 의 "전극 불균일" 항목의 실물 후보.
4. **(2026-11-06 후속 세미나 · 정성만 · 원자료 · 방법 세부 비공개)** Si OCP 출처를 바꾸면 맞춘 Si 몫이 크게 달라졌다. 1 번의 "평균 RMSE 로
   출처를 고른다" 는 Si 몫을 정하는 근거로서 판별력이 검증되지 않았다 `[해석]`. 같은 덱에서 Si 몫을 연 적합의 다중 시작 변동도 보였다
   ([[fitting-degeneracy]] 초기값 절). 참값으로 재는 설계는 논문 후속 P3 (`followups/phantom-pocv/P3_APPROVAL_REQUEST.md` · 다리 S = Si 가지
   불일치 · 다리 F5 = `γ_Si ↔ α_NE` 상관). **2026-11-06 닫힘** — 다리 S 와 상관 (c) 는 미리 고정한 중단 규칙 때문에 돌지 않았다. 남은 진단:
   모형이 정확하면 Si 몫은 유일하게 복원되지만, DFN 곡선에서는 열화 없는 셀에서도 Si 몫을 열면 값이 움직이며 잔차가 준다 — 1 번의 "평균 RMSE 로
   고른다" 비판과 같은 방향 (`followups/phantom-pocv/p3_20261106/README.md` · 진단 전용 · 수치는 거기).

22p 카드에서의 위치는 [[22p-physics-or-degeneracy]] Evidence For 끝 항목이다 (2026-11-06 후속은 같은 카드 Status Log).

## 관련
- [[fitting-degeneracy]] — 같은 증상(적합도 불변, 파라미터 이동)의 다른 원인
- [[ag-c-interlayer-lithium-phase-path]] — ASSB 음극 중간층의 상 이력 (위 반례, 모집단 다름)
- [[halfcell-window-parametrization-lineage]] — 자유 파라미터 개수·제약의 계보표
- [[np-lip-ocv-reparametrization]] — 전극 OCP 함수 고정 시의 2 자유도 정리
- [[dubarry-mechanistic-mode-synthesis]] · [[birkl-ocv-degradation-diagnostic]] — 이 가정을 깔고 있는 원전들
- [[pocv-nonequilibrium-mode-bias]] — 기준 곡선이 아니라 **측정 곡선** 쪽 오설정 (IR · 가지 · 창) — 기준 +δ ≡ 측정 −δ
