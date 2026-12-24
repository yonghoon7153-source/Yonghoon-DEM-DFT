---
title: PVS·SEV — 열화 모드 진단용 physics-inspired feature 2종
description: "ICA 할선 기울기(PVS)와 스케일링된 충전종료 전압강하(SEV)의 정의, 물리 귀속, 그리고 모드별 부호 구조"
created: 2026-09-03
updated: 2026-12-24
type: concept
tags: [battery, degradation, research]
sources: [raw/papers/2026-09-02-siwon-kim-degradation-mode-ml-seminar.md, raw/papers/2026-09-21-siwon-kim-si-gr-ica-lam-si-gitt-ocp.md, raw/transcripts/2026-09-03-voice-memo-007-degradation-mode-ml.md, raw/papers/wang2025_interpretable-ml-battery-prognosis.md, raw/papers/kim2023_graphite-heterogeneity-lifetime.md, raw/papers/rhyu2025_systematic-feature-design-formation.md]
confidence: medium
explored: false
verificationStatus: unverified
claimType: mixed
evidenceScope: single-source
---

# PVS·SEV — 열화 모드 진단용 physics-inspired feature 2종

## 정의

2026-09-02 BML 세미나(김시원)가 제안한, half-cell OCP fitting 에 의존하지 않고
LLI/LAM_PE/LAM_NE 를 추정하기 위한 도메인 지식 기반 feature 두 개.

### PVS — peak-to-valley slope (ICA 유래)

0.05C pseudo-OCV 에서 얻은 ICA(dQ/dV) 곡선의 **두 번째 peak 과 두 번째
valley**(약 3.55–3.9 V)를 잇는 **할선의 기울기**.

```
PVS = [ (dQ/dV)_peak2 − (dQ/dV)_valley2 ] / ( V_peak2 − V_valley2 )
```

- **Peak2 = 양극(PE)** — NCM811 의 H1 → M 상전이
- **Valley2 = 음극(NE)** — graphite stage 2 단일상 영역
- 이 둘을 고른 이유는 mid-SOC 에 있어 **SOH 가 크게 떨어진 뒤에도 형상이
  유지**되기 때문 (구술 03:29).

### SEV — scaled EOC ΔV (current interruption 유래)

0.2C 충전 중 주기적으로 전류를 끊고(30 s 완화) **t = 1 s 시점의 전압 강하 ΔV**
를 SOC 마다 잰다. ΔV 는 SOC 에 대해 **U 자형**을 그린다. 셀별 min–max
스케일링 후 **충전 종료(EOC) 지점의 값**이 SEV.

- 물리 귀속: SOC-sweep EIS 의 DRT 에서 뽑은 **양극 charge-transfer 저항
  R_ct,PE** 와 ΔV 의 SOC 개형이 나란하다 → SEV 는 R_ct,PE 의 stoichiometry
  의존성을 반영한다.
- pristine 0.21 → EOL 1.00 (원문 p.10).

## 모드별 부호 구조 (이 페이지의 핵심)

P2D 시뮬레이션(PVS, 원문 p.8)과 stoichiometric-window 모식도(SEV, 원문 p.11)가
주는 방향:

| 열화 모드 | PVS | SEV |
|---|---|---|
| LLI | ↑ | ↑ |
| LAM_PE | ↑ | ↑ |
| LAM_NE | ↓ (최대) | ↓ |
| Si loss | ↓ (완만) | 미제시 |
| Gr loss | ↓ | 미제시 |

**두 feature 의 부호 패턴이 같다.** 둘 다 `{LLI, LAM_PE}` 를 한 부호로,
`{LAM_NE}` 를 반대 부호로 놓는다.

## 문헌에서의 자리 (2026-09-03 추가)

[[interpretable-ml-battery-prognosis-taxonomy]] 의 4분류에 넣으면 두 feature 는
**3번(physics-inspired feature engineering)** 이고, 세부는 갈린다:

- **PVS** — 리뷰 §4.2 (IC/DV 유래) 계열의 변형. 가장 가까운 선례로 리뷰가
  드는 것은 Kim et al. 2023 (*ACS Energy Lett.* 8, 2946) 의
  **DV peak intensity** = [[dv-peak-heterogeneity-descriptor]].
  **[2026-09-03 정정]** 이 페이지는 한동안 "그 선례가 같은 기하량을 음극 단일에
  귀속시켜 PVS 해석과 충돌한다" 고 적어 두었다. **원전(본문 + SI)을 직접 읽은
  결과 그 서술은 틀렸다** — 정정 셋:
  1. **그 선례의 대표 descriptor 는 peak−valley 진폭이 아니라 ridge 의 절대
     높이다.** SI 인쇄: "The Peak_S2 intensity is **the absolute value at the
     ridge**." 진폭 변형(ΔPeak_S2)은 valley 노이즈 때문에 **버려졌다**
     (ρ 0.75 → 0.82). 리뷰 Fig. 5c 에 그려진 화살표는 그 버린 쪽이다.
     즉 "PVS 는 거기에 분모를 넣은 것" 이라는 계보 서술도 성립하지 않는다.
  2. **화학이 다르다** — 그 논문은 **LFP‖Gr**(2상 평탄 OCP) 이라 dV/dQ 극값
     구조가 사실상 흑연의 것이다. 음극 단일 귀속은 그 화학에서 **강제**된
     것이지 NCM811 로 일반화되는 주장이 아니다. 그 논문은 양극을 배제한 것이
     아니라 **논의하지 않는다**.
  3. `[해석]` **좌표를 맞추면 오히려 일치한다** — `dQ/dV = 1/(dV/dQ)` 이므로 dV/dQ 의
     **ridge** ↔ dQ/dV 의 **valley**. 그 논문의 `Peak_S2` 는 이 페이지의
     `Valley2`(graphite stage-2 단일상)와 **같은 종류의 특징**이고 둘 다 음극
     귀속이다. 이 페이지가 양극에 붙이는 `Peak2` 는 그 논문이 쓰지 않는 쪽이다.

  **대신 그 원전이 남긴 진짜 위협**은 귀속이 아니라 **교란**이다: 같은 SOH
  80 % 에서 사이클 조건에 따라 DV 진폭이 약 **3배** 갈린다 (원전 Fig. S2a).
  DV/IC 극값의 크기가 SOH 만의 함수가 아니라는 실측이고, **열화 모드 분율 이외의
  상태변수**(공간 불균일성·국소 plating)가 실렸을 수 있다는 뜻이다 (모드 조합 차이와는
  이 데이터로 못 가른다). `[해석]` PVS 의 부호표(위)가 1D P2D 위에서 계산된
  것임을 감안하면 실측 PVS 에는 이 성분이 섞일 수 있다.
  [[pvs-sev-lli-lampe-separability]] Gap 에 등재했다.
- **SEV** — 리뷰에 **current interruption 범주가 없다.** 측정 방식은 §4.3
  (relaxation), 물리 귀속은 §4.4 (EIS/DRT 의 R_ct) 쪽이며 그 어느 절의 사례도
  완화 feature 를 **특정 전극의 저항**에 귀속시키지 않는다. 이 점에서 SEV 는
  분류상 새 자리다. 리뷰는 DRT 관찰(Su et al. 2024)이
  "**LLI 와 LAM 이 함께** R_ct 를 올린다" 고 옮기지만, 원전에서 그것은 Su 의 측정이
  아니라 다른 논문에서 빌린 해석 한 문장이고 Su 자신의 전하전달 봉우리 추세와도
  어긋난다 — SEV 로 두 모드를 가르려는 설계에 불리한 문헌 근거로 쓰지 않는다
  ([[interpretable-ml-battery-prognosis-taxonomy]] 정정 1).
- **[2026-09-03 추가] 세미나 p.4 의 둘째 인용 = 정반대 철학의 프레임.**
  같은 줄에 적힌 `Joule, 2025, 9, 101884` 는 Rhyu et al. 2025 이고
  ([[fused-lasso-feature-design-framework]], raw:
  `raw/papers/rhyu2025_systematic-feature-design-formation.md`), 이것은
  PVS·SEV 의 **선례가 아니라 대척점**이다. 그 논문은 자기 프레임을 무엇의
  대안으로 놓는지 명시한다 — `[인쇄]` "automatic feature extraction can be more
  effective than **handcrafted features that are limited by the many unknown
  aspects of the underlying physics**". PVS·SEV 는 정확히 그 handcrafted 쪽이다.
  세 가지를 구분해 둔다:
  1. **feature 의 형태를 만드는 주체가 다르다.** Rhyu 는 fused lasso 계수 β 의
     점프로 전압축을 자르고 구간마다 **차분·평균** 두 항을 대수적으로 유도한다
     (물리가 아니라 선형대수). PVS·SEV 는 전기화학에서 유도한다.
  2. **Rhyu 의 절차에는 PVS·SEV 를 넣을 문(門)이 없다.** 그 프레임에서 도메인
     지식이 개입하는 유일한 앞단(입력 후보 선정)은 **후보를 지우기만 하고**
     새 유도량을 만들지 않는다.
  3. **그럼에도 세미나 설계에 곧바로 이식할 것이 하나 있다** — **agnostic
     기준선**. Rhyu 는 프로토콜 파라미터만 쓰는 모형 52개를 별도 기준선으로
     세우고 물리 feature 모형이 그것을 이기는지로 판정한다. 세미나는
     `voltage window`(= 프로토콜 식별자)를 물리 feature 와 **같은 상자**에 넣고
     permutation importance 를 계산한다. 두 상자를 분리하면
     [[pvs-sev-lli-lampe-separability]] 의 핵심 의심이 **판정 가능한 실험**이 된다.
- **두 축을 함께 쓰는 설계 자체**의 선행 프레임은 Tao et al. 2025
  (*EES* 18, 1544) — 전압 손실을 **열역학 ΔE / 동역학 η** 로 분해한다
  (리뷰 Fig. 5a). PVS/SEV 조합은 그 프레임의 특수한 구현으로 볼 수 있다.

## 왜 중요한가

`[해석]` 부호 패턴이 같다는 것은, 두 feature 를 **함께 써도 LLI 와 LAM_PE 를 가르는 새
방향이 생기지 않는다**는 뜻이다 — 3차원 모드 공간 `(LLI, LAM_PE, LAM_NE)` 에
대해 두 관측이 사실상 같은 1개 대비(양극·재고 그룹 vs 음극)를 재고 있다.
이것은 [[fitting-degeneracy]] 가 full-cell OCV fitting 에서 말하는 것과 **같은
형태의 문제**이며, 관측을 OCV 에서 ICA+CI 로 바꾸었다고 사라지지 않는다.

원문은 이 점을 주장하지도 부정하지도 않는다 — 각 feature 가 "모드에 따라
방향성을 갖는다"까지만 보인다. 두 feature 의 부호표를 나란히 놓은 것은 이
페이지다. 검증은 열린 질문 [[pvs-sev-lli-lampe-separability]] 로 추적한다.

## 이 위키에서의 적용

- [[degradation-degeneracy]] 는 합성 truth 로 **분해의 식별 가능성 자체**를
  판정한다. 이 세미나의 feature 는 그 판정 대상에 넣을 수 있는 **새 관측
  후보**다 — 우리 파이프라인의 목적함수에 PVS·SEV 항을 얹고 degeneracy 지표가
  개선되는지가 곧바로 실험 가능한 질문이 된다.
- 반대 방향의 기여도 있다. 원문 p.13 의 전극 수준 정답 축이 **"Fitted"**
  (= half-cell OCV fitting 출력)이므로, 우리 프로젝트가 내는 **라벨 불확실성
  경계**가 그 MAE 수치의 해석에 필요한 입력이 된다.
- 원문 p.15 의 discussion point 3종이 모두 우리 축과 겹친다: fitting quality
  개선 · LAM_NE 를 Si/Gr 로 분리 · dQ/dV 계산 방식에 따른 PVS 변화. 세 번째는
  우리 쪽 평활화 민감도 작업과 같은 축이다.

## PVS 를 0.5C 로 옮기면 (2026-09-22, 같은 발표자의 후속 덱)

2026-09-21 주간 보고 (`raw/papers/2026-09-21-siwon-kim-si-gr-ica-lam-si-gitt-ocp.md`,
p.8) 가 discussion point ③ 을 실행했다 — PVS 를 **0.05C pOCV ICA 가 아니라 0.5C
충전 dQ/dV** 에서 뽑고, `[인쇄]` "**열화모드와 선형성 X**" 로 결론지었다. 상관
그림은 없고 dQ/dV 겹침(셀 `#8`, rpt 0–700) 하나만 있다. 그 그림에서 읽은 것
(`[도표]`, 직접 봄):

| 항목 | 0.05C (09-02 p.7) | 0.5C (09-21 p.8) |
|---|---|---|
| y 축 | 0–8 Ah/V | 0–14 **Ah/V** (둘 다 절대 용량 축) |
| Peak2/Valley2 창 | 3.55–3.9 V 로 인쇄 | 미인쇄. 마커: peak ≈3.65–3.68 · **3.81(주봉우리)** · 4.13–4.15 V, valley ≈3.73 · 4.0–4.05 · 4.22 V |
| 봉우리 개수·순서 | 고정 전제 | **rpt 0 만 다르다** (3.63 V 봉우리 ≈4.8 → 이후 ≈3.3; 3.9 V 둔덕 소멸) — 이후 14곡선은 촘촘히 겹침 |
| 컷오프 | — | 4.23 V 스파이크(≈14 Ah/V) 위에 **peak 마커가 세로로 줄지어** 찍힘 = 검출기가 스파이크를 봉우리로 잡는다 |

`[해석]` 셋. (a) 0.5C 에서 "두 번째 봉우리/골" 은 rpt 0 과 그 이후에서 다른
것을 가리킬 수 있다 — [[rate-independent-li-plating-signature]] 가 새 봉우리
출현으로 적어 둔 **순서 기반 feature 의 정의 취약성**이 C-rate 변화로 재현된다.
(b) "선형성 X" 의 x 축은 같은 덱 p.6 의 **fitted 라벨**(`LAM_Si ≈ −23 %` 를
포함)이라, PVS 가 비선형인지 라벨이 흔들리는지 이 데이터로는 가를 수 없다.
(c) 두 덱 모두 PVS 를 **Ah 축**에서 계산한다 → [[pvs-sev-lli-lampe-separability]]
Status Log (10) 의 Gap 이 닫혔다 (총용량 정보가 섞이며, 그것은 이미 입력 SOH 다).
**SEV 는 이 덱에 나오지 않는다.**

## 정상 열화 자료에서는 피처의 몫이 드러나지 않는다 (2026-11-06 · 정성만)

같은 연구실 후속 세미나 (2026-11-06) 의 학습 결과와 질의응답에서 나온 관찰을 수치 없이 적는다. 덱 · 녹취는 공개 저장소에 두지 않고
(2026-10-13 결정), 질의응답에서 특허 준비가 언급돼 피처 정의 · 학습 설계의 새 세부도 적지 않는다.

- **관찰:** 모드 용량을 예측하는 학습에서 중요도를 저율 용량 하나가 거의 다 가져갔다. 그 자료는 같은 조건의 정상 사이클이라 모드
  용량이 모두 사이클 수와 함께 거의 선형으로 줄었다. 질의응답의 결론은 "피처를 뺄 것이 아니라 (BMS 는 잔존 용량을 늘 잰다) 피처가
  역할을 할 조건 — 저온 Li 석출 · 고온 양극 손상처럼 모드가 따로 움직이는 비정상 열화, 조건을 바꿔 가는 사이클 — 을 실험 설계로
  만들어야 한다" 였다.
- `[해석]` 우리 축으로 옮기면 세 가지다. (a) 모드가 함께 움직이는 자료에서는 어떤 입력이든 모든 모드를 "예측" 한다 — 피처의 성공이
  아니라 자료 안 **공선성**이다 ([[data-window-identifiability]] 와 같은 구조: 정보가 없는 창에서는 무엇을 넣어도 가를 수 없다).
  (b) 라벨이 같은 적합에서 나온 추정값이면 라벨 자체의 축퇴가 학습으로 옮겨진다 (위 p.6 의 음수 `LAM_Si` 라벨과 같은 문제).
  (c) 서로 상관된 입력 사이에서 permutation importance 는 몫을 나눠 갖거나 한쪽에 몰아 준다 — 묶음 중요도 · 제거 실험으로 확인해야
  한다. 피처가 모드를 가르는지는 모드가 따로 움직이는 참값 자료로만 보일 수 있다 — 합성 truth 로 그런 궤적을 만드는 일은 후보로만
  남긴다 (미승인).

## 불확실성

- 부호표의 PVS 행은 도표에서 눈으로 읽은 방향이고, 수치 자체는 원문 도표가
  정본이다. SEV 행은 모식도(정성)만 있고 정량 스윕이 원문에 없다.
- p.8 은 모드를 **하나씩** 넣은 단독 스윕만 보여 준다. 두 모드가 동시에
  진행할 때 PVS 가 가법적인지는 원문 미제시 — 부호 구조 논증의 가장 큰 공백.
