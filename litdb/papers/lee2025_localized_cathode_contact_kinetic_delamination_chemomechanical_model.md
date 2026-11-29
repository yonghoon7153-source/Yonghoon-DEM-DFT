<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model`
본 카드 (꼴) = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md [E].
쪽 = PDF 순번. 본문 p.1은 graphical abstract(인쇄 쪽 없음), p.2–15는 Joule 인쇄 1–14쪽. S1 p.n은 첫째 보충 PDF의 쪽, S2 p.n은 둘째 보충 PDF(배터리 보고 양식)의 쪽이다. Fig. S번호와 보충 PDF 번호를 구별한다.
[인쇄] = 본문·식·캡션·그림 안 글자에 명시. [판독] = 첨부 크롭의 눈금/색 막대로 읽은 근사값(오차는 독취 폭이지 실험 오차가 아님). [판독 · 쪽 그림 (크롭 아님)] = PDF 쪽 그림에서 확인. [카드 산술] = 근거값과 식에서 계산. [미확인] = 받은 본문과 두 SI에서 찾지 못한 항목. 성능·모델·현미경의 관측량을 구분한다.
첨부로 본 크롭 14장 = fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S24.png.
첨부로 안 본 크롭 17장 = fig_S8.png–fig_S23.png, fig_S25.png (크기 상한). 같은 번호의 SI 쪽 그림은 제공됨. 균일 접촉의 예외는 본문 p.6–7·S1 p.10–11, 입도·DEM은 본문 p.7·S1 p.14–15, 초기 표본 통계는 S1 p.19, 전도도는 본문 p.10·S1 p.22, 전압·분광 대조는 본문 p.9–10·S1 p.20–25에서 읽었다. 안 본 별도 크롭을 직접 봤다고 세지 않는다.
손 크롭·다시 자른 것 없음(실행기 몫). 정본 확인 못 함 (API). -->

# 같은 50% 피복에서도 접촉이 한쪽에 몰리면 NMC955가 먼저 국소 수축한다 — 2C에서 급수축 기준 도달 1,211초 대 균일 접촉 1,480초, 작은 LPSCl을 쓴 전극은 100사이클 뒤에도 CAM 둘레 피복 78.8%를 유지한다(큰 LPSCl 57.2%, 히스토그램 표기 57.3%) — 박리 위험은 3D 단입자 FEM, 가압 전 배치는 별도의 2D DEM, 접촉 손실은 단면 SEM의 결과 — Dongkyu Lee et al. (Joule 2025)

> slug `lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model` · DOI `10.1016/j.joule.2025.102046` · type `3D 단입자 전기화학–확산–탄성 FEM + 가압 전 2D 자유낙하 DEM + 단면 SEM 피복 통계·전기화학·in situ 압력 실험` · PDF `cebe3dac-99._Alleviating_kinetical_delamination_induced_by_localized_cathode_contact_via_electrochemo-mechanical_modeling_in_all-solid-state_batteries.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Alleviating kinetical delamination induced by localized cathode contact via electrochemo-mechanical modeling in all-solid-state batteries
> **저자 · 소속**: Dongkyu Lee¹˒³, Yejin Shim¹˒²˒³, Eunhyuk Choi¹, KyungSu Kim², Ji-Sang Yu², Seung Ho Choi²˒*, Woosuk Cho²˒*, and Dong-Joo Yoo¹˒⁴˒*. ¹School of Mechanical Engineering, Korea University, 145 Anam-ro, Seongbuk-gu, Seoul 02841, Republic of Korea; ²Advanced Batteries Research Center, Korea Electronics Technology Institute, 25 Saenari-ro, Seongnam 13509, Republic of Korea. ³공동 기여, ⁴lead contact, *교신. *Joule* **9**, **102046** (2025), DOI `10.1016/j.joule.2025.102046` [인쇄 p.1–2; 102046은 논문번호].
> **이웃 카드 (링크만)**: [`lee2026_unveiling_ptfe_dry_electrode_digital_twin`](lee2026_unveiling_ptfe_dry_electrode_digital_twin.md) · [`lei2026_se_particle_size_effects_review`](lei2026_se_particle_size_effects_review.md)
> **절대값 전이**: 안 된다 — 이 논문의 피복률은 특정 펠릿 전극을 자른 뒤 잰 **입자별 접촉 둘레 비**이고, 박리 개시 시간은 처방한 **표면적 피복**과 고니켈 CAM의 수축 곡선을 쓴 모델 지표다. 어느 쪽도 압밀 기공률·접착 강도·탈압 회복량이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**피복 면적이 얼마나 큰가와 그 면적이 입자 둘레에 얼마나 고르게 퍼져 있는가는 다른 질문이다.** 이 논문은 둘을 단입자 모델에서 분리한 뒤, 입도를 바꾼 실제 전극에서 어느 계면에 빈틈이 생기는지 확인했다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 같은 피복량이면 같은 반응·변형인가? | 50% 피복을 작은 패치들로 나누면 Li 확산 플럭스가 대체로 방사상이고, 한쪽에 모으면 접촉면 쪽으로 치우친다. 2C, 1,000 s의 농도장·화살표가 이를 직접 비교한다. | [인쇄] p.6, Fig. 3A–C |
| 무엇이 먼저 일어나는가? | 국소 반응면 근방이 먼저 탈리튬화되고, 그 표면이 급수축 구간에 먼저 진입한다. 2C에서 100% → 국소 25%로 바꾸면 표면 최소 변형률 −2% 도달이 1,491 → 834 s. CV 종료 변형만 비교하면 이 차이를 놓친다. | [인쇄] p.4–6, Fig. 2B–D |
| 실험에서 무엇이 남는가? | NMC955 입도는 유지하고 LPSCl을 작게 하면 초기 피복이 높고 저피복 입자가 적다. 2C 100사이클 후 작은 SE 전극은 SE 영역의 기공이, 큰 SE 전극은 CAM–SE 경계의 틈이 두드러진다. | [인쇄] p.7–9, Fig. 4; S1 p.16–19 |
| DEM의 증거는 어디까지인가? | 실측 입도비를 쓴 자유낙하 최종 배치에서 작은 SE가 CAM 사이에 더 고르게 분포한다. **가압 후 피복 수치는 DEM 출력이 아니라 SEM 실측**이다. | [인쇄] p.7, S1 Note 2 p.4, Fig. S14 |
| 수송·수명에 쓸 대조는? | 작은 SE 자체의 이온전도도는 오히려 낮다. 그런데도 고피복 전극이 60°C, 7C에서 193.1 대 80.8 mAh g⁻¹을 내고, 고피복 장기 시험은 60°C, 5C, 1,000사이클에서 79.1% 용량을 유지했다. | [인쇄] p.9–10, Fig. 5C·I, Fig. S21 |

⛔ **−2%는 접착면이 실제 열린 것을 검출한 값이 아니다.** 급수축 시작을 저자가 박리 위험의 대리량으로 정했다. 단입자 FEM은 계면 파괴·재접촉을 추적하지 않으며, 단면 SEM은 같은 입자가 충전 중 언제 떨어졌는지를 보여주지 않는다. 두 증거는 서로 보완하지만 같은 측정은 아니다.

## 0-1. ★ 고른 의도 대조

| 의도의 문장 · 출처 꼬리 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| 계면·열화 — “국소 접촉 → 박리 전기화학-역학 모델” (`lee2026_unveiling…` L466) | **채움 — 박리의 대리량을 쓴다는 단서** | 3D 단입자, SE 접촉면만 반응. 같은 50%에서 국소/균일 개시가 0.5C에서 5,805/6,063 s, 2C에서 1,211/1,480 s [인쇄 p.6, Fig. 3, S1 Note 1]. 피복이 줄어드는 방향은 사후 단면이 지지한다. 균열 진전 법칙이나 박리 에너지를 푼 모델은 아니다. |
| “SE 1.4 vs 4.9 µm → CAM–SE 피복 94.8 vs 83.1%” (`lei2026…` L129·L279) | **채움** | 공칭 1/5 µm가 아니라 PSA **D50** 1.4/4.9 µm; NMC955 D50 5.0 µm, 저자 입도비 λ 3.54/1.01. 초기 피복은 입자별 단면 둘레 비의 평균 [인쇄 p.7–8, Fig. 4G, Fig. S13·S18]. 500 MPa 성형 펠릿이며 500 MPa를 유지한 채 찍은 SEM이 아니다. |
| “사이클 뒤 78.8 vs 57.2%” (같은 2차 출처) | **채움 — 본문과 일치** | 2C 100사이클 후 본문 **78.8/57.2%**, 감소 **16.0/25.9%p** [인쇄 p.7–8, Fig. 4G]. 단, Fig. 4F 안에는 **Mean: 57.3%**가 인쇄돼 있다. 2차 인용 오류로 돌리지 않는다. |
| 조건 해석 | **전극·상태를 특정할 수 있음** | LiAlO₂ 코팅 NMC955, LPSCl, 도전재, 표기 배합 85:14:1 wt%(성분명 오기 §11); 통상 운전 스택 65 MPa, 별도의 10 MPa 시험 [인쇄 p.10·12]. 단면 측정 순간의 압력·사이클 종료 SOL·해당 단면의 시험 온도는 수치와 함께 특정되지 않는다. 진밀도로 계산한 부피 분율이 아니다. |

후보 표의 저자 약기·학술지·논문번호는 일치한다. 빠졌던 제목은 p.1–2로 보완했다. [F]에 실린 두 카드의 인용 내용만 대조했으며, 정본의 다른 줄·파일 목록·동년 동저자 중복은 **정본 확인 못 함 (API)**.

## 1. 한 줄 요약

SE를 작게 해 CAM 표면의 반응점을 분산시키면, **충전 끝의 총수축을 없애지 않고도** 일부 접촉면만 먼저 크게 수축하는 시간을 줄일 수 있다. 개선된 전극도 피복은 잃지만, 손상 위치·저피복 입자의 비율·남는 용량이 다르다 [인쇄 p.4–10, Fig. 1–5].

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Dongkyu Lee, Yejin Shim, Eunhyuk Choi, KyungSu Kim, Ji-Sang Yu, Seung Ho Choi, Woosuk Cho, Dong-Joo Yoo | *Joule* 9 (2025) 102046. p.1 호 발행일 August 20, 2025; p.13 “Published: July 10, 2025” | `10.1016/j.joule.2025.102046` | 주시험 LiNi₀.₉Mn₀.₀₅Co₀.₀₅O₂(NMC955) / Li₆PS₅Cl(LPSCl); LCO 양극 대조, Li–In 상대극, 저압 시험 Li, 압력 측정용 LTO 음극 | 원저. COMSOL FEM, 자체 Python 2D DEM, 입도·단면·분광·임피던스·사이클·하중셀 |

서지 [인쇄 p.1–2·13]. 접수 December 4, 2024; 수정 May 1, 2025; 승인 June 18, 2025 [인쇄 p.13]. 주제목에 **kinetical**, 원문의 하이픈은 **electrochemo-mechanical**이다. `JOUL102046_grabs 1..1`은 문서정보 필드이지 논문 제목이 아니다.

## 3. 핵심 수치

### 3-1. 피복을 바꾸는 실험과 피복을 고정하는 모델은 다른 대조다

| 구분 | 고피복·균일 | 저피복·국소 | 정의 · 위치 |
|---|---:|---:|---|
| LPSCl / CAM D50 | 1.4 / 5.0 µm | 4.9 / 5.0 µm | [인쇄 p.7, Fig. S13d] 실험 PSA; 양극 CAM을 키운 실험이 아님 |
| λ = CAM/SE 입도비 | 3.54 | 1.01 | [인쇄 p.7, Fig. S14] DEM에 가져간 저자값. λ=1.67 경계는 이 논문에서 새로 적합한 임계치가 아니라 ref. 45를 든 설명 |
| 초기 단면 피복, 입자 수, 표준편차 | 94.8%, 232, 6.87% | 83.1%, 224, 12.2% | 평균 [인쇄 p.8]; 수·편차 [인쇄 Fig. S18a·b, S1 p.19; 판독 · 쪽 그림 (크롭 아님)] |
| 2C 100사이클 뒤 단면 피복, 입자 수, 표준편차 | 78.8%, 348, 14.5% | 57.2%(본문) / **57.3%**(패널), 360, 17.3% | [인쇄 p.7–8, Fig. 4E–G] 초기와 후기의 표본 수가 다름 |
| 피복 손실 | 16.0%p | 25.9%p | [인쇄 p.8, Fig. 4G; 원문 기호는 %] 두 평균 간 **절대 차**. 초기 대비 상대 손실은 [카드 산술] 16.0/94.8=16.9%, 25.9/83.1=31.2% |
| LPSCl 펠릿 이온전도도 | 1.0 mS cm⁻¹ | 2.5 mS cm⁻¹ | [인쇄 p.10, Fig. S21b] 복합전극 유효전도도가 아님. 크기 순위가 용량 순위와 반대 |

관측 표본 합은 **1,164개** [인쇄 p.8; Fig. S18·Fig. 4E–F의 232+224+348+360과 일치]. [카드 산술] 두 전극 평균 피복 차이는 초기 94.8−83.1=11.7%p에서 사이클 후 78.8−57.2=21.6%p로 커진다. 이것은 입자 하나가 얼마씩 떨어졌는지의 평균 추적 기록이 아니다.

### 3-2. FEM의 독립변수는 피복 면적과 배치, 종속변수는 국소 농도·변형이다

고니켈 입자는 탈리튬화 중 완만히 수축하다가 SOL 약 0.35, 체적 변형률 약 −2%부터 급수축한다. NMC955의 4.3 V 수축은 본문 **6.9 vol%** [인쇄 p.3–4, Fig. S1]. 저자는 입자의 **평균** 변형률 대신 **표면 최소** 변형률이 −2%에 처음 닿는 시각을 잡았다. 표면 한 곳이 먼저 이 값에 닿을 때 입자 평균 SOL은 재료 수축 곡선의 SOL과 다를 수 있다.

| 충전·표면 배치 | −2% 도달 시각 | 저자의 정규화 지속시간 | 근거 |
|---|---:|---:|---|
| 0.5C, 100% / 국소 25% | 6,063 / 5,354 s | 0.22 / 0.29 | [인쇄 p.4–5, Fig. 2A·C·D] |
| 2C, 100% / 국소 75% / 국소 50% / 국소 25% | 1,491 / 1,414 / 1,211 / 834 s | 0.21 / 0.41 / 0.50 / 0.65 | [인쇄 p.5, Fig. 2B–D; 비율과 피복의 짝은 Fig. 2C 범례순] |
| 0.5C, **같은 50%** 균일 / 국소 | 6,063 / 5,805 s | 해당 짝 별도 수치 없음 | [인쇄 p.6, Fig. 3C] |
| 2C, **같은 50%** 균일 / 국소 | 1,480 / 1,211 s | 해당 짝 별도 수치 없음 | [인쇄 p.6, Fig. 3C] |

[카드 산술, 위 표] 같은 50%에서 국소화로 앞당겨진 시간은 0.5C에서 6,063−5,805=258 s(균일 대비 4.3%), 2C에서 1,480−1,211=269 s(18.2%). **시간 차 자체보다 한 충전에서 차지하는 몫이 커진다.** 2C에서 100%와 국소 25% 간 차는 657 s. Fig. 2D·Fig. 3C의 모양 변위는 **10배 확대** [인쇄 캡션]; 색 막대의 %는 변형량이지 %/s가 아니다.

**첨부 곡선 판독 — Fig. 2A–C, p.5.** [판독] 가로 SOL은 왼쪽 1에서 오른쪽으로 감소(주눈금 0.1, 독취 약 ±0.01–0.02); 세로 최소 변형률 주눈금 1%p(약 ±0.15%p). 빨간 −2% 수평선 교점과 각 유색 곡선의 오른쪽 끝을 읽었다. 끝점은 그 패널의 곡선 끝이지 CV 종료의 공통값으로 바꾸어 읽지 않는다.

| 피복(범례순) | Fig. 2A, 0.5C: 교점 SOL / 끝점 (SOL, %) | Fig. 2B, 2C: 교점 SOL / 끝점 (SOL, %) |
|---|---|---|
| 100% 검정 | ≈0.39 / (0.18, −7.1) | ≈0.40 / (0.20, −6.8) |
| 75% 빨강 | ≈0.40 / (0.19, −7.0) | ≈0.43 / (0.24, −6.6) |
| 50% 파랑 | ≈0.42 / (0.20, −7.2) | ≈0.52 / (0.32, −6.5) |
| 25% 초록 | ≈0.46 / (0.25, −7.0) | ≈0.67 / (0.50, −5.9) |

[판독 Fig. 2A–B] 모든 계열이 SOL≈1, 변형≈0에서 출발한다. 2C 초록은 다른 계열보다 **더 많은 Li가 입자에 남은 상태**에서 급수축선을 지난다. [판독 Fig. 2C] 0.5C 중간 두 막대는 75%에서 약 0.23, 50%에서 약 0.25(눈금 0.2, 막대 꼭대기 ±0.01). 나머지는 표의 인쇄값. Fig. 2D의 초기·CV 끝 색은 모이지만 2C, 1,260–1,491 s에 25% 구의 한쪽만 먼저 황색·적색이 된다 [인쇄 시각·판독 색, Fig. 2D]. Fig. 3B에서는 2C, 1,000 s에 방사상 등농도선과 한쪽으로 향한 플럭스를 **같은 면적**에서 비교할 수 있다 [인쇄 p.6].

### 3-3. 보충 그림으로 분해한 재료 수축과 공간 분포

- **Fig. S1, S1 p.5:** [판독] SOL 주눈금 0.2, 체적 변형률 주눈금 2%p; 기호 중심 기준 ±0.01 SOL, ±0.15%p. LCO는 (1, 0)에서 시작해 SOL≈0.61에서 **+2.2%** 부근 최대, ≈0.46에서 0을 다시 지나 마지막 ≈0.43에서 −1.1% 부근이다. 고니켈 곡선은 SOL≈0.8에서 −0.25%, ≈0.60에서 −0.8%, ≈0.25에서 −3.9%, 마지막 ≈0.15에서 **−6.5%** 부근. 마지막 기호를 본문의 4.3 V 값 6.9 vol%와 같은 전압점이라고 단정하지 않는다.
- **Fig. S2, S1 p.6:** [인쇄] 국소 75/50%의 마지막 표시 시각은 0.5C에서 8,090/7,950 s, 2C에서 1,890/1,690 s. [판독] 0→−7% 색 막대(간격 1%p, 색·음영 오차 약 ±0.5–1%p)에서 시작은 모두 0 근처. 2C 50%는 1,352 s 무렵 청록, 1,521 s에 한쪽 황록·다른 쪽 파랑, 1,690 s에 적색과 파랑이 공존한다. 75%는 같은 행의 마지막에 대부분 적색이다. 행마다 시각이 다르므로 세로 한 열을 동일 시간으로 비교하면 안 된다.
- **Fig. S3·Fig. S4, S1 p.7:** [인쇄] 국소 계열 100/75/50/25%, 0.5C 마지막 표시 8,180/8,090/7,950/7,450 s, 2C는 1,950/1,890/1,690/1,260 s. [판독] 색 축 0–1(0.1 간격, 약 ±0.05–0.1). 시작은 모두 ≈1. 0.5C의 100%는 중간 4,090 s 무렵 ≈0.6 부근으로 거의 고르게 옅어지고 끝에 ≈0.2 부근으로 모인다. 25%는 초·중반에 이미 접촉 쪽이 낮다. 2C, 25%의 끝 단면에는 ≈0.2의 파란 면과 ≈0.5–0.6의 녹황색 영역이 함께 남는다. 50%는 중간 정도, 75%는 기울기가 작고 100%는 한쪽으로 갈라지지 않는다. **무차원 색**을 mol m⁻³로 바꿀 정보는 없다.
- **Fig. S5–S7, S1 p.8–9:** [인쇄] 회색=SE 접촉, 적색=공극. 균일 배치의 실현 면적은 **100/78/50/22%**, 국소 배치는 **100/75/50/25%**. 양쪽의 엄밀한 동면적 대조는 부분 피복 중 **50%**다. 균일 계열 마지막 표시 시각은 0.5C에서 8,180/8,180/8,140/7,990 s, 2C에서 1,950/1,930/1,900/1,770 s. [판독] 같은 변형 색 막대 기준: 0.5C에서는 시작 청색→후반 황록→끝 적색으로 대체로 구 전체가 함께 이동한다. 2C, 50%에서는 1,520 s의 청록에서 1,710 s의 황록 반점, 1,900 s의 주황 반점으로 간다. 22%는 1,593–1,770 s에도 녹색과 황·주황이 섞인다. **분산 접촉도 극저피복·고율에서는 국소차를 모두 없애지 못한다** [인쇄 p.7; Fig. S8–S10, S1 p.10–11도 참조].

### 3-4. 단면: 어디가 벌어졌나와 얼마나 벌어졌나

[인쇄 p.7–9, Fig. 4A–I] 원단면과 강조 영상을 구별한다. 확대 처리도에서 빨강은 void, 노랑은 CAM 외곽 강조, 회색에는 CAM 내부와 SE가 모두 포함된다. **노란 면적 분율이 피복률인 것이 아니다.** 고피복 시편에서도 기공이 늘지만 저자 판정으로는 CAM 둘레보다 SE 영역에서 두드러진다. 저피복 시편은 CAM을 따라 틈이 이어진다. 성형 직후에도 작은 입내 균열이 있고 사이클 후 두 군 모두에서 균열이 증가한다. 군 간 균열 차이가 뚜렷하지 않다는 것이지 균열이 없다는 뜻이 아니다.

[판독 Fig. 4E–F] 세로 20개 간격(막대 꼭대기 약 ±2–3개), 가로 10%p 폭. 고피복 후기: 40–50% 구간 약 8개, 60–70% 약 42개, 80–90%에서 최빈 약 106개, 90–100% 약 41개. 저피복 후기: 20–30% 약 14개, 40–50% 약 59개 [메인 세션 대조 2026-11-30], 60–70%에서 최빈 약 91개, 80–90% 약 23개 [메인 세션 대조 2026-11-30], 90–100% 약 7개. Fig. 4G는 §3-1의 인쇄 평균·감소량을 쓰며 원근 막대의 투영 높이로 다시 추정하지 않는다. Fig. 4A–D 축척 10 µm, H–I 축척 5 µm [인쇄 캡션].

### 3-5. 수명: 100번째 용량의 분모는 공통 0.1C 형성 사이클이 아니다

Fig. 5A·B·D·E·G의 비교는 **각 조건 두 번째 사이클의 방전용량**을 기준으로 한다 [인쇄 p.9–10]. 아래 용량 단위는 mAh g⁻¹, 왼쪽이 고피복, 오른쪽이 저피복이다.

| 조건 | 고피복 Q₂ → Q₁₀₀ | 저피복 Q₂ → Q₁₀₀ | 유지율 고 / 저 |
|---|---:|---:|---|
| 60°C, 0.5C | 227.9 → 223.4 | 221.0 → 170.7 | 98% / 77.2% [인쇄 p.3·9–10]; 고피복은 본문의 반올림값 |
| 60°C, 1C | 223.1 → 218.4 | 219.4 → 138.2 | 약 97.9% [카드 산술 218.4/223.1×100] / 63.0% [인쇄 p.3·10] |
| 30°C, 0.5C | 193.6 → 182.2 | 193.6 → 148.3 | 94.1% / 76.6% [카드 산술 Q₁₀₀/Q₂×100] |
| 30°C, 1C | 185.7 → 179.1 | 162.7 → 109.7 | 96.4% / 67.4% [카드 산술 같은 식] |

용량은 모두 [인쇄 p.9–10, Fig. 5]. Fig. 5G의 유지율 **차** 표기 18/29% (30°C, 0.5/1C), 21/35% (60°C, 0.5/1C) [인쇄]; 위 비율의 차를 반올림한 **%p**로 읽는 것이 맞는다. 60°C에서는 초반 용량이 비슷하지만 저피복 쪽이 빨리 잃는다. 30°C, 1C에선 초반부터 저피복 용량이 더 낮다. “낮은 온도에서 모든 조건의 유지율이 반드시 더 낮다”는 자료가 아니다.

**Fig. 5 판독 로그** [판독 p.9, 인쇄값 우선]. A·B·D·E는 주눈금 20사이클, 50 mAh g⁻¹, 오른쪽 CE 5%p. 원 중심/평탄부를 읽은 용량 오차 약 ±3–5 mAh g⁻¹, CE 약 ±0.5–1%p. 삼각형이 CE, 원이 용량이다.

| 패널 | 시작·중간·끝 / 계열별 특징 |
|---|---|
| Fig. 5A | 고/저 모두 형성 때 약 235 근방, 중간 약 50사이클에서 약 225/190, 끝은 표의 223.4/170.7. CE는 초반 이후 두 군 모두 약 99–100% 부근. **CE가 비슷해도 남는 용량은 다르다.** |
| Fig. 5B | 형성 때 약 235, 약 50사이클에서 약 221/167, 끝 218.4/138.2. 저피복은 초반 급강하 후 기울기가 둔해지고 말미에 다시 떨어진다. 저피복 중간 약 60–65사이클에 주 추세에서 벗어난 용량·CE 점(약 135 mAh g⁻¹, CE 약 87%)이 있어 평활선만 인용하지 않는다. |
| Fig. 5D | 형성 때 약 210–215, 두 번째는 양쪽 193.6, 중간 약 187/163, 끝 182.2/148.3. CE는 두 군 모두 주로 상단 약 99–100%. |
| Fig. 5E | 형성 때 약 215, 두 번째부터 두 군이 갈리고 중간 약 183/128, 끝 179.1/109.7. 초반 CE 점은 흩어지고 이후 대체로 상단에 모인다. |
| Fig. 5C | 60°C 율속 계단. 0.3/0.5/1/3/5C의 안정부 고피복 ≈232/228/216/210/201, 저피복 ≈217/204/181/157/113. **7C 193.1/80.8** [인쇄 p.10]. 0.5C 복귀 시 ≈230/212. 단위 mAh g⁻¹, 세로 눈금 50, 약 ±4; 전환 직후의 과도점은 제외. |
| Fig. 5F | 30°C, 같은 계단. 형성 약 245, 0.3/0.5/1/3/5/7C 안정부는 고피복 ≈198/182/153/121/70/40, 저피복 ≈190/159/100/69/39/26; 0.5C 복귀 ≈194/184 mAh g⁻¹(눈금 50, 약 ±4). 계단 시험과 고정율 수명 시험은 선행 이력이 다르다. |
| Fig. 5G | 네 쌍 모두 고피복 쪽 유지율이 높다. 막대 위 차는 인쇄값(위 문단); 세로축은 CE가 아니라 capacity retention. |
| Fig. 5H | **10 MPa**, 60°C, 1C. 초기→50사이클: 고 219.8→215.2(97.9%), 저 219.9→181.4(82.5%) [인쇄 p.10]. 중간 약 25사이클에서 ≈217/202, CE는 형성 뒤 대체로 ≈99–100% [판독; 가로 10사이클, 세로 50 mAh g⁻¹]. 이 셀은 상대극도 Li로 바뀐다. |
| Fig. 5I | **고피복만** 60°C, 5C. 초기 약 201, 500번째 약 176, 1,000번째 약 159 mAh g⁻¹; 오른쪽 축 CE는 대체로 ≈100% [판독; 200사이클·50 mAh g⁻¹·CE 20%p 눈금, 약 ±4 mAh g⁻¹·±1%p]. **79.1%는 용량 유지율** [인쇄 p.1·10], CE도 피복률도 아니다. 같은 길이의 저피복 비교곡선은 없다. |

### 3-6. 재료 대조: 압력 신호의 부호와 비용량 적분

- **Fig. 6A–B, p.11:** [인쇄] 60°C, 0.5C, 부피 변화가 작은 LTO 음극을 써 양극 기여를 분리. [판독] 전체 그림 시간 눈금 10 h, 압력 5 MPa, 전압 0.5 V(약 ±0.3 MPa, ±0.05 V); 처음 약 65 MPa에서 두 셀 모두 초기에 약 62–63 MPa로 완화한다. 그 장기 하강과 **한 주기 내 부호**를 구분한다. LCO 전압은 대략 1.45→2.7→1.45 V; 확대부 압력은 충전 때 약 61.65→61.70, 방전 때 약 61.55 MPa. NMC955 전압은 약 1.45→2.8→1.45 V; 확대부 압력은 충전 때 약 62.2→61.55, 방전 때 약 62.1 MPa. 확대부 압력 눈금 0.5 MPa, 약 ±0.03–0.06 MPa. 압력 감소는 NMC 수축과 맞고 LCO는 반대다. **하중셀로 국소 CAM–SE 접촉응력을 잰 것은 아니다.**
- **Fig. 6C–D:** [인쇄 p.11] 100번째 LCO 고/저 136.6/130.0 mAh g⁻¹(5.08% 개선), NMC955 223.3/170.4 mAh g⁻¹(31.04% 개선). [판독] 전위는 Li–In 기준. 10번째 방전 끝은 LCO 고/저 약 140/138, NMC 고/저 약 229/215 mAh g⁻¹(가로 50 눈금, ±2–4); 고율 열화보다 **사이클 전후**를 비교하는 패널이다. LCO 방전은 약 3.55 V에서 시작해 중간 약 3.3 V, 종단 약 1.9 V로 급강하한다. NMC는 약 3.6 V에서 시작, 저피복 100번째는 100 mAh g⁻¹ 부근에 이미 약 3.0 V로 내려오며 고피복은 약 3.2 V(0.5 V 눈금, 약 ±0.05 V).
- **Fig. 6E:** [인쇄 p.11–12] 10→100번째 비에너지(Wh kg⁻¹): LCO 저 456→413, 고 472→454; NMC955 저 663→496, 고 729→710. 전위–비용량 적분값이다. **압력셀 외장·상대극·두꺼운 SE층을 포함한 완성 셀 Wh kg⁻¹로 인용하지 않는다.** 압력은 LTO 셀(A·B), 전위–비용량 곡선(C·D)은 Li–In 기준이다.
- **대체 설명 검사:** [인쇄 p.9–10, Fig. 4H–I, Fig. S21·S23–S25] 큰 SE가 벌크 이온전도도에서는 우세하고, 미세균열 수의 군간 차이는 뚜렷하지 않으며, LiAlO₂ 코팅 CAM을 썼다. [판독 Fig. S24, S1 p.24] 결합에너지 축이 오른쪽으로 감소한다. S 2p(눈금 2 eV, ±0.2 eV)는 초기/50사이클 모두 주봉 약 161.4 eV, 어깨 약 162.5–162.8 eV, 약 159–160 eV 쪽에서 기저로 내려온다. Ni 2p(눈금 5 eV, ±0.4 eV)는 양쪽 모두 약 854.3, 860.5, 872.2 eV 부근의 특징이 남는다. 강도는 a.u., 수치 눈금이 없어 농도비·분해층 두께는 읽을 수 없다. 고피복군 dQ/dV도 저자의 부반응 억제 해석과 맞지만, **화학 열화가 0이라는 증명은 아니다.**

## 4. ★ 방법

### 4-1. 전극과 셀 — 무엇을 얼마로 눌렀는가

아래 장치·조건은 [인쇄 p.12–13, Methods], 따로 적은 것은 해당 그림·SI 기준이다.

| 과정 | 장치·재료·치수·조건 |
|---|---|
| 혼합 | 이슬점 −50°C 미만 건조실. 다결정 NMC955 평균 지름 5 µm, LiAlO₂ 코팅(p.10), 두 입도의 LPSCl, Super C65. 85:14:1 wt%, 지르코니아 볼과 vortex mixer로 15 min. LCO 전극에도 같은 비율·방법. 별도 PTFE 섬유화 공정이나 바인더 함량은 보고하지 않는다. 성분명 오기는 §11. |
| 분리층과 양극 | 지름 **13 mm PEEK** 금형. 모든 셀에 **4.9 µm** LPSCl **150 mg**을 넣고 일축 **70 MPa**로 SE층을 먼저 성형. 반쪽셀은 한쪽에 복합양극 **15 mg**, **500 MPa**로 펠릿화. 바뀐 SE 입도는 **복합양극 안의 catholyte**이며 분리층 입도가 아니다. |
| 집전체와 상대극 | 탄소 코팅 Al 집전체 두께 **10 µm**, 펀칭 지름 **12.95 mm**. 통상 반쪽셀은 Li₀.₅In foil, 상대편 SUS foil 집전체. 볼트 3개를 각각 11 N·m로 조여 스택 **65 MPa**. 저압 시험은 3 N·m, **10 MPa**, In 없이 Li foil. 10 대 65 MPa는 압력만 바꾼 완전한 단일변수 시험이 아니다. |
| 압력 측정 셀 | 분리층 양쪽에 복합양극과 LTO 복합음극(60 wt% LTO, 38 wt% LPSCl, 2 wt% Super C), **500 MPa** 성형. 탄소 코팅 Al/SUS, Bongshin **CBFS Series** load cell을 놓고 볼트를 조여 시작값 **65 MPa**, controller로 시간 기록. N/P=1.0(NMC), 1.1(LCO). |
| 전기화학 | TOYO TOSCAT-3100, 30 또는 60°C 오븐. 휴지 4 h, 공통 0.1C 한 사이클. 전압창 Li–In∥NMC 1.9–3.7, Li–In∥LCO 1.9–3.6, LTO∥NMC 0.4–2.8, LTO∥LCO 0.4–2.7 V. 율속 시험은 CC–CV 충전·CC 방전, 0.3→0.5→1→3→5→7C를 5사이클마다 변경. 기준 비용량 210 mAh g⁻¹ [인쇄 p.4, Fig. 2A·B]. |
| 단면과 입도 | JEOL JSM-IT200 SEM, JEOL IB-19520CCP cryo cross-section polisher, 5.5 kV·2 h. MICROTAC S3500 series PSA: CAM 20 mg을 isopropyl alcohol에, SE 10 mg을 분산제 0.05 mg과 toluene에; 30°C·5 min 초음파. PANalytical XRD로 SE 상 확인. |
| 두께와 질량의 한계 | S2 p.1 [인쇄]: “Mass loading is provided instead of thickness.” 금형 전면에 균일 충전되었다고 놓으면 [카드 산술] 단면적 π(1.3 cm)²/4=1.327 cm², 복합양극 15/1.327=11.3 mg cm⁻², CAM 0.85×15/1.327=9.61 mg cm⁻². **가정한 명목 면적 부하량**이지 측정 두께·기공률이 아니다. |

### 4-2. 3D 단입자 FEM — 경계에서 반응하고 입자 안에서 확산·수축한다

[인쇄 p.4·6·13; S1 Note 1 p.2–3, 번호 없는 식]

1. COMSOL Multiphysics의 **LIB**(전위·계면 반응), **TDS**(CAM 고상 확산), **SM**(CAM 변위·응력)을 유한요소로 푼다. 전기적 영역은 CAM·SE·다공성 conductive binder domain(CBD). SE는 단일이온 전도체로 가정해 전해질 Li 농도 변화를 무시한다. CBD를 모델에 둔 사실은 실제 전극에 특정 바인더를 넣었다는 뜻이 아니다.
2. 전류밀도는 \( \mathbf i_{\rm CAM}=-\sigma_{\rm CAM}\nabla\phi_{\rm CAM}\), \( \mathbf i_{\rm SE}=-\sigma_{\rm SE}\nabla\phi_{\rm SE}\); CBD에 전자·이온 전도도 각각 적용. CBD 끝에 \(-\int_{\partial\Omega}\mathbf i_{\rm CAM}\cdot\mathbf n\,dS=i_{\rm CAM,total}\), 나머지 외곽에 절연 조건. 접촉한 CAM–SE 면에만 Butler–Volmer \(i=i_0[\exp(\alpha_aF\eta/RT)-\exp(-\alpha_cF\eta/RT)]\), \(\eta=\phi_{\rm CAM}-\phi_{\rm SE}-E_{\rm eq}\). \(E_{\rm eq}\)는 리튬화 상태의 경험함수. 공극면은 반응면에서 제외한다.
3. TDS는 \(\mathbf J=-D\nabla c\); 계면 반응 전류와 표면 이온 플럭스를 연결한다. \(c/c_{\max}\)가 국소 리튬화 상태이고 초기 \(c_{s0}\)에서 출발한다. **같은 총전류라도 반응 가능한 표면과 입자 내부 확산거리가 다르다.**
4. SM은 \(\epsilon=(\nabla u+\nabla u^T)/2\), \(\sigma=\mathsf C(E,\nu):(\epsilon-\epsilon_{ic})\). 등방 삽입 고유변형률의 방향별 성분은 \((\Delta V/V_0)/3\); \(\Delta V/V_0\)는 SOL 경험곡선(Fig. S1). 초기 변위·속도 0, 입자 전체에 rigid body motion suppression. **탄성 CAM 수축**을 푸는 것이며 SE 입자의 체적보존 소성 압출을 푸는 식이 아니다.
5. 비교는 처방한 표면 마스크(Fig. S5), 두 충전율, 표면 최소 변형률의 첫 임계 통과다. “Although the model neglects the effects of ion conduction along the electrodes’ thickness direction, the model adequately captures the effects of coverage acting on each particle.” [p.4] 두께 방향 수송, 입자 간 전류 분배, 계면이 떨어지면서 반응면이 시간에 따라 갱신되는 과정까지 풀었다고 볼 수 없다.
6. 검증은 국소 수축장의 직접 계측이 아니다. 실측 입도→전극 두 군 제작→초기/사이클 후 둘레 통계와 용량·압력의 **방향**을 비교했다. 시간상수·임계변형률을 실제 박리 시각에 맞춘 절차, 보정 변수 수, 수렴·메시·실행시간은 [미확인].

### 4-3. 2D DEM — 가압 전 자유낙하 배치

[인쇄 p.7·13, S1 Note 2 p.4, Fig. S14] 자체 Python 코드. 단계는 **겹치지 않는 무작위 배치 → 중력 낙하·충돌 → 평형 배치**다.

- 최대 입자 지름 크기의 검색 격자를 둔다. 벽에서 반지름 이상 떨어진 무작위 중심을 뽑아 같은 칸·이웃 칸 입자와 중심거리를 검사한다. 겹치면 다시 뽑고, 지정 입자 수 또는 최대 시도 조건에서 종료한다. 검색용 칸은 FEM 요소나 MPM 해상도가 아니다.
- 음의 \(y\)방향 중력, \(v_y\leftarrow v_y-g\Delta t\). 충돌 판정은 \(d_{ij}<r_i+r_j\). 법선 속도 갱신은 \(v'_{i,n}=c_d[(m_i-m_j)v_{i,n}+2m_jv_{j,n}]/(m_i+m_j)\), 접선은 \(v'_t=c_fv_t\). 벽 충돌에도 같은 방식을 적용하고 평형까지 진행한다. \(c_f\)는 **접선 속도의 승수**이지 보고된 Coulomb 마찰계수가 아니다. 위치 갱신식의 차원 문제는 §11.
- 입력 λ는 PSA에서 가져왔다. 파랑=CAM, 빨강=SE. [판독 · 쪽 그림 (크롭 아님), Fig. S14, S1 p.15] 두 패널의 \(x,y\) 축은 µm이며 눈금 10 µm. 왼쪽 표시창 약 50×50, 오른쪽 약 80×80 µm(축 끝 약 ±1 µm); 그림 창을 실험 금형 치수로 쓰지 않는다. 큰 λ에서는 작은 빨강 입자가 파랑 사이를 채우고 작은 λ에서는 각각의 군집·빈곳이 보인다.
- 지름비와 배치의 정성 관계를 보는 데 그친다. DEM 최종 좌표를 다음 FEM의 메시로 변환하거나, DEM의 접점들을 Fig. 3 표면 마스크로 옮겼다는 기술은 없다. 접촉 면적·하중 분담·수송·충방전 파괴의 DEM 출력도 없다.

### 4-4. 이 묶음의 네 질문

| 질문 | 원문 문장 · 위치 | 판단 |
|---|---|---|
| (i) 단단한 구·점접촉 DEM이 언제 깨지는가? | “Although the model simulates the electrode geometry before the pressurization process, the superior traits can be thought to be transferred well to geometries after pressurization.” [p.7] | **점접촉 자체의 한계에 관한 말 없음.** 인용문은 가압 **전**까지만 계산했다는 한계와 가압 후에도 순위가 남으리라는 추정이다. 허용 겹침·상대밀도 상한·독립 접촉 파탄 증거가 아니다. |
| (ii) 입자 소성·큰 변형을 왜 넣기 어려운가? 우회·비용은? | “The Discrete element method (DEM) model was fabricated using python, divided into two parts: random generation of particles with designated particle sizes and free fall of particles to equilibrium state.” [S1 Note 2 p.4] | 어려움의 원리나 비용 비교는 **설명하지 않음**. SE 소성을 간편 법칙으로 대체한 것이 아니라 가압을 생략했다. FEM의 Hooke식은 별도 문제인 CAM의 화학 수축용. DEM 입자 수·시간·계수 수치·보정·정량 검증 [미확인]. |
| (iii) 2D인가 3D인가? 전이할 수 있나? | “The 2D model is thought to suffice the purpose of assessing the geometry of the electrodes depending on the ratio.” [p.7] / “The domain of this model was expanded to three dimensions to account for the non-homogeneous behaviors induced by different levels of coverage” [p.4, 단입자 모델]. | 전자는 **2D 배치**, 후자는 **3D 단입자**. “suffice”는 입도비에 따른 배치 비교의 목적 한정. 2D 둘레 비=3D 면적 비라는 검증·전기화학 모델로의 차원 변환은 없다. |
| (iv) 압력을 뺄 때를 다루는가? | “Pressure cells were used for every experiment to maintain external stack pressure during electrochemical tests.” [p.12] | **아니다.** 성형압과 운전압은 주어지지만 탈압 곡선·잔류 두께·스프링백 측정은 없다. Fig. 6은 조여 둔 셀의 화학 팽창·수축에 의한 압력 진동이다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.4, 초기→충전→사이클 후의 고·균일/저·국소 개념도 | SE 영역 기공과 CAM–SE 박리를 구별. SEM이나 DEM 스냅숏으로 오인하지 않기 |
| Fig. 2 · `fig_2.png` | p.5, 최소 표면 변형률–SOL, 임계 이후 시간 비, 국소 수축 지도 | 피복량×충전율; 임계 도달과 CV 끝을 따로 보고 |
| Fig. 3 · `fig_3.png` | p.6, 같은 50%의 마스크·농도·플럭스·수축 | 피복 **분포만** 바꾸는 대조군 설계 |
| Fig. 4 · `fig_4.png` | p.8, 단면·처리영상·후기 히스토그램·평균·균열 | 둘레 연산자, 손상 위치, 57.3/57.2 불일치 |
| Fig. 5 · `fig_5.png` | p.9, 두 온도 수명·율속·저압 시험·고피복 장기 시험 | 유지율 분모, CE와 용량 구분, 비교군 유무 |
| Fig. 6 · `fig_6.png` | p.11, LTO 셀 압력, Li–In 기준 용량·비에너지 | 화학 수축의 부호 대조; 탈압량·셀 비에너지와 구분 |
| Fig. S1 · `fig_S1.png` | S1 p.5, LCO와 고니켈 CAM의 SOL–체적변형률 | −2% 기준의 재료 의존성 |
| Fig. S2 · `fig_S2.png` | S1 p.6, 국소 75·50%의 수축 지도 | 양 극단 사이의 국소 수축 확인 |
| Fig. S3 · `fig_S3.png` | S1 p.7, 0.5C 국소 계열 농도 | 저율에서 농도 구배가 작은 대조 |
| Fig. S4 · `fig_S4.png` | S1 p.7, 2C 국소 계열 농도 | 낮은 피복일 때 한쪽에 남는 농도 구배 |
| Fig. S5 · `fig_S5.png` | S1 p.8, 회색 접촉/적색 공극 마스크 | 78≠75, 22≠25; 실제 같은 면적의 짝 정의 |
| Fig. S6 · `fig_S6.png` | S1 p.9, 0.5C 균일 계열 수축 | 피복이 낮아도 분산되면 패치 간 차이 완화 |
| Fig. S7 · `fig_S7.png` | S1 p.9, 2C 균일 계열 수축 | 극저피복·고율에는 분산 배치에서도 반점이 남음 |
| Fig. S24 · `fig_S24.png` | S1 p.24, 초기/50사이클 S 2p·Ni 2p | 계면화학 대체 설명을 제한하는 증거; 농도 정량 아님 |

## 6. Post-processing ★

| 자료 → 지표 | 계산·측정 방법 | 읽을 때 지킬 구분 |
|---|---|---|
| 단면 SEM → 입자별 피복 | CAM 하나의 SE 접촉 둘레 길이를 전체 둘레 길이로 나눈 뒤 입자별 분포·평균을 낸다 [인쇄 p.7–8, Fig. 4, Fig. S15–S18]. | \(\langle L_{\rm SE,i}/L_i\rangle_i\)와 \(\sum L_{\rm SE,i}/\sum L_i\)는 다른 통계. 입자 수·편차·낮은 쪽 꼬리를 남긴다. 화소 임계값·처리자 간 차이는 [미확인]. |
| 단면 영상 → 기공 위치 | 원영상과 빨강 void 강조 영상을 대조하고 CAM 경계와 SE 영역을 나눈다 [인쇄 p.7–8]. | 틈이 **어디**에 생겼는지에 관한 증거. 압력별 전체 기공률이나 3D 퍼콜레이션 분율이 아니다. 큰 SE 전극은 굴곡도가 높다는 저자 해석이 있으나 수치가 없다. |
| FEM 표면장 → 개시 | 시각별 \(\min_{\partial{\rm CAM}}\epsilon_{\rm vol}\)이 −2%에 처음 닿는 \(t_{\rm on}\); 저자는 \(t_{\rm on}\)에서 CV 종료까지의 구간을 전체 충전시간으로 정규화한다고 서술 [인쇄 p.4–5, Fig. 2C]. | 실제 계면 분리 지속시간이 아니라 급수축 위험 구간. 그림 시각만으로 모든 막대가 재구성되지 않는다(§11). |
| 전압·용량 → 수명·에너지 | \(Q_{100}/Q_2\), 별도 장기·저압 시험의 저자 보고 유지율, 전위의 비용량 적분 \(\int V\,dQ_{\rm sp}\) [인쇄 p.9–13]. | 사이클 번호·C-rate·온도·상대극·질량 기준을 붙인다. 율속 계단의 중간값과 고정율 수명 시험값을 섞지 않는다. |
| 하중셀 → 압력 변화 | 시작 스택압을 맞춘 뒤 시간에 따른 압력을 전압 주기와 동기 대조 [인쇄 p.11–12, Fig. 6A·B]. | 초기 체결 완화와 주기 진동을 분리. 국소 파괴력, 가압–탈압 히스테리시스, 입자별 하중 몫을 역산하지 않는다. |
| 크롭 그래프 → 카드 판독 | §3의 수치는 주눈금 사이에서 곡선·기호 중심 또는 색 구간을 눈으로 읽음. 겹치는 CE 점은 군별 정밀값을 부여하지 않음. | 원자료 디지타이징·오차 막대 재구성은 하지 않았다. S2 p.2는 개별 셀 반복 통계 대신 여러 조건의 재현성을 든다. |

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값·원문 위치·조건 |
|---|---|
| 가압 전 기하 | λ=3.54/1.01, 2D 자유낙하 평형 [인쇄 p.7, S1 Note 2, Fig. S14]; 가압 중 힘 사슬·SE 변형은 계산 안 함 |
| 가압·운전 이력 | 분리층 70 MPa, 복합 펠릿 500 MPa, 통상 65 MPa 운전; 저압 시험만 10 MPa·Li 상대극 [인쇄 p.12] |
| 사후 피복 | 초기 94.8/83.1%, 2C 100사이클 후 78.8/57.2%(저피복 패널 57.3%) [인쇄 p.7–8, Fig. 4]; 단면 길이 비 |
| 형상과 수송 | 같은 50%, 2C, 1,000 s 방사상/편측 플럭스; 급수축 개시 1,480/1,211 s [인쇄 p.6, Fig. 3]; 3D CAM 내부장 |
| 비교 불가 항목 | 순수 SE 압력–기공 곡선, Heckel, SE 소성 형상·항복, 탈압 회복, CAM 하중 분담·파괴 법칙 [미확인] |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**비교의 자리:** 우리 랩의 순수 SE 기준은 약 300 MPa에서 기공률 10–13%, LPSCl 진밀도 1.64 g cm⁻³로 고정한다 [랩 기준 B·D]. 이 논문의 단면 피복은 그 기준을 판정하는 값이 아니다. 우리 DEM의 18배 연화·\(E_{\rm eff}=1.35\) GPa·Heckel \(P_y=138\) MPa, MPM의 \(E=1.53\) GPa·\(\sigma_y=0.30\) GPa·\(\nu=0.49\) [우리 기준 B·E]에 대응하는 이 논문의 순수 SE 압밀 물성 세트는 없다. **DEM 유효영률은 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 포함하는 유효값이지 재료 영률이 아니다.**

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 사용 경계 |
|---|---|---|
| 단계 0 | 피복 연산자의 분모·차원·입자별 가중, SEM 표본 상태를 결과 전에 정할 선례(§6). | 기공률 연산자 자체는 주지 않는다. |
| 단계 5 · 후보 D0 | 입도비 두 조건의 **초기 배치**와 군집 경향을 나란히 제시하는 방법. 입자별 경계·종류를 유지한 채 중력 낙하 [p.7, Note 2]. | 3D 복합 압밀 검증 아님. 접촉 겹침으로 피복 면적을 정하는 법도 없다. |
| 단계 7 · 결과 전 대조 항목 | 전체 피복량에 더해 **동일 피복의 공간 분포**, 입자별 분포·저피복 꼬리, 계면과 SE 영역의 기공 위치를 함께 비교한다. 실험 단면끼리 또는 모사한 가상 단면끼리 비교 [Fig. 3–4]. | 구조에서 전극 두께 방향의 이온·전자 유효전도도를 계산한 논문은 아니다. |
| 조건 R1·R2·R3, U5와의 제한적 관련 | 낙하 중 CAM이 이동하고 개별 원판이 구별되며 충돌 때 법선·접선 속도를 바꾼다 [Note 2]. | R1의 **가압 중 하중 공유**, R2의 검증된 마찰·분리 법칙, R3의 **소성 후** SE 경계 기억, U5의 충돌 회귀 결과를 만족했다는 증거는 아니다. |
| 조건 R7 · 흐름 밖: 계면 열화 | 입내 균열과 입자 외곽 박리를 같은 고배율 단면에서 분리해 살피는 실험 대조 [Fig. 4H–I]. | CAM 파괴를 구현·정량화하지 않았다. |
| 흐름 밖: 율속·계면저항·입도 설계 | 벌크 SE 전도도가 낮아도 전극 성능 순위가 반대일 수 있다. 입자 D50, 순수 SE 전도도, 반응면의 양·분포를 분리해 보고 [p.7·10, Fig. S13·S21]. | SE 입도 변경은 피복·분포·굴곡을 동시에 바꾼다. 실물만으로 피복량과 분포의 효과를 독립 식별하지 못한다. |
| 직접 근거 없음 | 단계 1·2·3·4·6; 후보 A′-0·A·A′·B·C·C′·M0; U0·U1·U2·U3·U4·U6; R4·R5·R6 | 메모리·MPM 속도장·소성 단입자·경사면·압흔·판 분리·조밀 압축 수렴·재료값 적합·탈압을 다루지 않는다. 단입자 FEM을 입자별 접촉 FEM(후보 B)으로 분류하지 않는다. |

분업상 이 논문에 있는 것은 **DEM의 초기 충전 기하 일부**, 별도 FEM의 CAM 농도·탄성 변형장, 그리고 실험의 피복·기공 위치다. DEM 접촉망 수송·퍼콜레이션·Furnas dip·힘 사슬·파괴, MPM의 SE 소성 형상·부피보존 공극 채움, 양 모델 공통의 기공–Heckel 비교는 없다. **우리 DEM과 MPM은 각각 실험에만 맞춘다.** 이 논문은 결과 전 대조 항목을 정하는 데 쓰며 모델끼리 또는 이 논문의 수치에 맞추지 않는다. 두 모델의 일치는 교차검증, 불일치는 모델 한계의 정량화다.

## 9. 적용 인사이트

1. **피복 결과를 두 장으로 낸다(단계 0·7).** 하나는 입자별 접촉 둘레 비의 분포, 다른 하나는 같은 피복 구간에서 접촉이 둘레를 따라 어떻게 모였는지다. 예컨대 최대 연속 미접촉 호의 길이를 둘레로 나눠 추가 기록할 수 있다 **[카드 제안; 논문 측정값 아님]**. 근거는 같은 50%인데 플럭스·급수축 시각이 달랐던 Fig. 3이다.
2. **실험 SEM과 비교할 때 계산 구조도 자른다(단계 7).** 3D 접촉면적과 2D 둘레 비를 각각 보존하고, 가상 단면에 실험과 같은 입자별 평균을 적용한다. 초기/후기를 같은 입자의 추적으로 간주하지 말고 \(n\)·표준편차·분포를 같이 낸다 [Fig. 4, Fig. S18].
3. **전체 공극 감소만으로 계면 개선을 판정하지 않는다(흐름 밖: 열화).** CAM 경계의 틈과 SE 영역의 기공을 나눈다. 동일한 최종 CAM 수축이라도 국소 임계에 먼저 도달했던 이력이 다를 수 있으므로 평균 종단값 옆에 위치와 시각을 둔다 [Fig. 1–4].
4. **입도 설계의 대조군을 둘로 둔다(흐름 밖: 수송).** 전해질 자체의 펠릿 전도도와 복합전극 성능을 각각 기록한다. 이 논문은 작은 LPSCl의 낮은 벌크 전도도에도 높은 율속 성능을 보였다. 따라서 전극 성능 개선을 곧바로 전해질 물성 개선으로 해석하지 않는다 [p.10, Fig. 5C·F, Fig. S21].

## 10. 인용 가능 문장

원문 직접 인용. 쪽은 PDF 순번이다. **관측**, **모델 설정**, **저자 해석**을 나눴다.

| 성격 | 원문 | 위치·인용 용도 |
|---|---|---|
| 정의 | “One critical factor governing the kinetics of ASSBs is coverage, defined as the ratio of covered area of active materials with SEs.” | p.3, 개념적 면적 정의 |
| 기하 | “Here, the voids are assumed to exist in clumps near the CAM particles.” | p.4, 국소 배치 가정 |
| 기준 | “The duration that a particle stays within this rapid shrinkage range dictates the potential risk of delamination; hence, the point reaching −2% strain was identified as the onset of delamination.” | p.4, 저자가 정한 대리량 |
| 최소값 | “Here, the minimum value was taken as it can capture the local contraction behaviors due to coverage in contracting particles.” | p.4 |
| 종단과 이력 | “This observation suggests that total contraction is not the sole factor dictating the delamination in ASSB cathodes.” | p.5, 저자 해석 |
| 면적 통제 | “Note that both particles have the same coverage value of 50%.” | p.6, Fig. 3 |
| 국소화 해석 | “Conversely, the particle with localized contact exhibits a unidirectional concentration and flux development due to the clustered intercalation surface.” | p.6 |
| 모델 크기 | “The 2D model is thought to suffice the purpose of assessing the geometry of the electrodes depending on the ratio.” | p.7, 용도 한정 |
| 가압 외삽 | “Although the model simulates the electrode geometry before the pressurization process, the superior traits can be thought to be transferred well to geometries after pressurization.” | p.7, **추정** |
| 실험 상태 | “Notably, the cross-sectional SEM images of electrodes after 100 cycles at 2C highlight significant geometrical changes in the electrodes.” | p.7 |
| 사후 관측 | “By contrast, cycled low and localized coverage electrodes exhibit pronounced delamination at CAM-SE interfaces with only minor pore development in the SE domains.” | p.7 |
| 피복 연산자 | “The SE-covered circumference was divided by the total circumference to calculate the coverage of individual particles.” | p.7–8 |
| 표본 수 | “To ensure statistical reliability, the coverage of a total of 1,164 particles was analyzed.” | p.8 |
| 분포 | “It is also important to note that the coverage of particles within an electrode exists as a distribution.” | p.8–9 |
| 미세균열 | “While previous research has attributed performance degradations to microcracks, the two electrode samples showed minimal differences in microcrack developments.” | p.9, 두 군의 **차이** |
| 저압 조건 | “The same trend can be found when tested under a lower stack pressure of 10 MPa (vs. 65 MPa).” | p.10 |
| 관측 한정 | “X-ray photoelectron spectroscopy (XPS) (Figure S24) revealed the limited chemical degradation after 50 cycles.” | p.10, 저자의 분광 해석 |
| 체결 | “Pressure cells were used for every experiment to maintain external stack pressure during electrochemical tests.” | p.12 |
| 비에너지 | “Specific energies were calculated by integrating the potentials to specific capacities.” | p.12–13 |
| DEM 구현 | “The DEM was modeled using in-house Python code.” | p.13 |
| 반응면 | “SE-covered surfaces were set as electrode surfaces while void-covered surfaces were not.” | S1 Note 1 p.2 |
| 역학 구속 | “Rigid body motion suppression node was applied to the entire particle to suppress rigid body motion.” | S1 Note 1 p.3 |
| 입자 생성 | “To ensure the particles are placed without overlapping, the model employs a grid-based spatial partitioning algorithm.” | S1 Note 2 p.4 |
| 벽 충돌 | “The same theory was implemented for particle-boundary wall collisions.” | S1 Note 2 p.4 |

**보고서용 한국어 문장:** “Lee 등은 동일 피복 면적에서 접촉 배치만 바꾼 3D 단입자 계산으로 국소 급수축의 선행을 보였고(Fig. 3), 별도로 입도를 달리한 실제 전극의 사후 단면에서 CAM–SE 접촉 손실의 차이를 측정했다(Fig. 4).” **“DEM으로 100사이클의 피복 감소를 예측했다”로 바꾸지 않는다.**

## 11. 주의/한계

### 원문 내부 불일치·재구성 주의

| 항목 | 양쪽 근거·산술 | 카드 처리 |
|---|---|---|
| 저피복 후기 평균 | [인쇄 p.8] 본문 57.2%, Fig. 4F 57.3%. [카드 산술] 83.1−57.2=25.9%p가 Fig. 4G 표기와 일치; 83.1−57.3=25.8%p. | 본문값을 주값으로, 패널값 병기. 소수점 차이의 원인은 [미확인]. |
| 입도비 표기 정밀도 | [인쇄 p.7, Fig. S13·S14] D50을 인쇄 자릿수대로 나누면 [카드 산술] 5.0/1.4=3.57, 5.0/4.9=1.02; 저자 λ=3.54/1.01. | 반올림 전 PSA값을 썼을 수 있다. λ를 카드 계산값으로 교체하지 않는다. |
| 국소·균일 시리즈의 분율 | p.6은 “coverages of 75% and 25%”로 중간·저피복 비교를 설명하나, [인쇄 Fig. S5–S10] 균일은 78/22%, 국소는 75/25%. Fig. S10a와 b는 22·78%의 범례 색 순서도 다르다. | 각 패널의 범례를 따르고 50%를 동면적 비교로 쓴다. |
| 정규화 시간의 재현 | [인쇄 p.4–5, Fig. 2C·D] 만약 \(f=(t_{\rm endCV}-t_{\rm on})/t_{\rm endCV}\)라면 [카드 산술] 100%에서 \(6063/(1-0.22)=7773\) s(0.5C), \(1491/(1-0.21)=1887\) s(2C). Fig. 2D에는 “End of CV charge” **앞**에 각각 8,180, 1,950 s가 표시된다. 또 p.5의 “same respective coverages”는 직전의 25→100% 열거와 모호하다. | 시간 분모·각 스냅숏의 CC/CV 경계를 그림만으로 확정하지 않는다. 인쇄 막대는 Fig. 2C 색 범례대로 인용하고 역산값을 CV 종료 시각으로 쓰지 않는다. |
| 재료 수축 곡선과 기호 | Fig. S1 고니켈 마지막 기호 약 −6.5% [판독 §3-3], p.3–4 본문 4.3 V에서 −6.9% 수준 [인쇄]. S1 Note 1 p.2는 본문에서 SOL 함수라고 설명하면서 \(c_{\rm CAM}/c_{\max}\) 식 왼쪽은 “SOC”. | 같은 전압·같은 평균 SOL의 두 실측이라고 단정하지 않는다. Fig. 2의 SOL 축과 국소 임계도 구분. |
| DEM 위치 갱신식 | [인쇄 S1 Note 2 p.4 제공 글 층] \(\vec r=\vec r+\vec r\,\Delta t\). [카드 산술·차원] 오른쪽 둘째 항은 길이×시간으로 길이와 합할 수 없다. 속도 갱신은 별도로 제시돼 있다. | 통상적인 \(\vec v\Delta t\)를 **원문의 인쇄식인 것처럼** 인용하지 않는다. 실제 코드 [미확인]. |
| 배합 성분명 | [인쇄 p.12] “Super C65 was used as an electron-conductive additive.” 바로 다음은 “The NCM955, LPSCl, and SE powders were mixed at an 85:14:1 wt % ratio”로 LPSCl/SE를 중복 기재하며 NMC/NCM 철자도 바뀐다. | 문맥상 CAM:LPSCl:도전재로 해석하되 마지막 성분 이름을 교정된 직접 인용처럼 쓰지 않는다. |
| 모델 표·단위 | S1 Note 1 p.3은 초기농도를 “the parameter table”에서 찾으라 하나 받은 SI에는 해당 표가 없다. Fig. 2·Fig. S10은 “1C = 210 mAh g⁻¹”로 인쇄. | 210은 **기준 비용량**. 전류 단위와 혼동하지 않는다. |
| 보충 전압곡선·보고 양식 | Fig. S19d 저피복 60°C·1C 전압곡선의 범례는 50번째까지 [인쇄 S1 p.20, 쪽 그림]; 100번째 용량은 p.10·Fig. 5B가 근거. S2 p.1에 Li 금속 음극이 주제가 아니라고 기재하지만 p.12 저압 시험은 Li foil. | 양식은 추가 셀 데이터나 모델 파라미터표가 아니다. “모든 셀이 Li–In” 또는 “모든 곡선이 100사이클”이라고 쓰지 않는다. |

**관측과 인과의 거리.** 관측된 것은 서로 다른 입도의 초기·후기 피복 분포, 기공 위치, 용량 이력, 코팅 CAM에서의 제한된 스펙트럼 변화다. “국소 수축이 접촉 부위에 응력을 집중시켰다”는 **모델과 일치하는 저자 해석**이다. 접촉 패치 응력·계면 인성·SE 내 힘 사슬을 직접 측정한 결과가 아니다. 특히 실험에서는 피복 면적과 그 분포가 동시에 바뀐다.

**통계와 전이.** 다수의 단면 입자는 여러 독립 셀의 반복과 같지 않다. S2 p.2의 용량·CE 반복 항목에는 “Reproductivity is confirmed with various conditions.”라고 적혀 있고 조건별 독립 셀 3개 이상의 개별값·평균·편차는 제시되지 않는다. 65 MPa 운전·60°C 장기 시험을 상온 저압 수명으로 옮길 수 없다. 2D 낙하와 3D 단입자 모델 사이에 정량 전달·보편적 임계 λ 검증도 없다.

## 12. 참고문헌 — 우리가 더 볼 것

아래 서지는 이 논문의 참고문헌 목록(p.14–15) 기준이다. 뒤 설명은 **원문 확인할 질문**이지 해당 문헌에서 이미 확인한 결론이 아니다.

- **31.** Lee, D., Shim, Y., Kim, Y., Kwon, G., Choi, S.H., Kim, K., and Yoo, D.-J. (2024). Shear force effect of the dry process on cathode contact coverage in all-solid-state batteries. Nat. Commun. 15, 4763. https://doi.org/10.1038/s41467-024-49183-3. — 피복·확산 모델의 선행편. 이번 입도 제어와 건식 전단 효과를 구분할 근거.
- **45.** Shi, T., Tu, Q., Tian, Y., Xiao, Y., Miara, L.J., Kononova, O., and Ceder, G. (2020). High active material loading in all-solid-state battery electrode via particle size optimization. Adv. Energy Mater. 10, 1902881. https://doi.org/10.1002/aenm.201902881. — p.7이 인용한 λ=1.67의 조건·기하·연결성 정의 확인.
- **29.** Koerver, R., Zhang, W., De Biasi, L., Schweidler, S., Kondrakov, A.O., Kolling, S., Brezesinski, T., Hartmann, P., Zeier, W.G., and Janek, J. (2018). Chemo-mechanical expansion of lithium electrode materials–on the route to mechanically optimized all-solid-state batteries. Energy Environ. Sci. 11, 2142–2158. https://doi.org/10.1039/C8EE00907D. — SOL–부피 곡선·압력 대조의 원 근거.
- **21.** Shi, T., Zhang, Y.-Q., Tu, Q., Wang, Y., Scott, M.C., and Ceder, G. (2020). Characterization of mechanical degradation in an all-solid-state battery cathode. J. Mater. Chem. A 8, 17399–17404. https://doi.org/10.1039/D0TA06985J. — 계면 박리와 입자 파괴를 구분하는 실험 방법 대조.
- **50.** Naik, K.G., Jangid, M.K., Vishnugopi, B.S., Dasgupta, N.P., and Mukherjee, P.P. (2025). Interrogating the Role of Stack Pressure in Transport-Reaction Interaction in the Solid-State Battery Cathode. Adv. Energy Mater. 15, 2403360. https://doi.org/10.1002/aenm.202403360. — 가압과 수송·반응 결합을 별도로 확인할 후보.

## 13. [미확인] 목록

- **DEM 재현:** 종별 입자 수·질량/밀도·실제 투입 PSD, 시드·반복·최대 시도 수, \(g,\Delta t,c_d,c_f\)의 수치, 위치 갱신의 실제 코드, 벽 물성, 평형 판정 허용오차, 실행시간·하드웨어.
- **FEM 재현:** 메시 크기·요소 수·시간 적분/수렴, 모델 반지름의 수치 지정, \(D,c_{s0},c_{\max},E,\nu,i_0\) 등 입력 표, CV 종료 조건·지속시간 분모의 세부 구현, 실측 박리 시각으로 임계를 검증한 자료.
- **가압·탈압:** 충전 높이·양극/분리층 조립 두께·가압 속도/유지시간·탈압 경로·잔류 높이, 순수 LPSCl 진밀도·압력별 기공, 롤 치수(롤 공정 보고 없음), 펀치 물성·벽 마찰. 별도 EIS 시편 두께는 Fig. S21에 있지만 조립 전극 두께가 아니다.
- **계면 정량:** 동일 입자의 전후 3D 추적, 둘레 비와 면적 비 사이의 보정, 접촉 패치의 크기·각도 분포, 단면 분할 임계값·해상도 민감도, 단면 측정 중 잔류 하중·종료 SOL, 계면 인성·응력·박리 속도, 정량 굴곡도.
- **실험 오차:** 조건별 독립 셀 수와 셀별 용량·CE 분산, 장기 저피복 5C 짝, 미세균열 밀도 정량, 57.2/57.3 차이의 원자료. p.13은 논문·SI 외 데이터는 lead contact에 요청하도록 한다.

## 🔗 관련 카드

- [`lee2026_unveiling_ptfe_dry_electrode_digital_twin`](lee2026_unveiling_ptfe_dry_electrode_digital_twin.md) — [F] b18 L466의 *Joule* 9, 102046 서지를 원제로 식별. 국소 접촉–급수축은 **3D 단입자 FEM**, DEM은 별도 가압 전 기하라는 단서를 붙일 수 있다.
- [`lei2026_se_particle_size_effects_review`](lei2026_se_particle_size_effects_review.md) — [F] b10 L129·L279의 D50·피복 수치는 본문과 일치. 저피복 후기 **본문 57.2% / Fig. 4F 57.3%**는 원 논문 내부 차이다.
- [`lee2024_shear_force_dry_process_cathode_coverage`](lee2024_shear_force_dry_process_cathode_coverage.md) — 이 논문 ref 31: 같은 그룹의 피복 선행편 (건식 전단 피복 · 고피복 율속 · 서론) [메인 세션 연결 2026-11-30]
- [`shi2019_high_am_loading_particle_size_assb`](shi2019_high_am_loading_particle_size_assb.md) — 이 논문 ref 45 (Adv. Energy Mater. 10, 1902881): λ > 1.67 경계의 출처 (p.7) [메인 세션 연결 2026-11-30]
- [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) — 이 논문 ref 29: LCO 팽창 ↔ NMC 수축 · 혼합 상쇄 · −6.9 % 급수축의 근거 (p.3–4) · LTO 무변형 음극 선택 (p.11) [메인 세션 연결 2026-11-30]
- [`strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation`](strauss2018_cam_particle_size_inactive_ncm622_electronic_percolation.md) — 이 논문 ref 39: CAM/SE 입도 효과로 고피복 · 큰 CAM 의 긴 확산 경로 (p.3 · p.7) [메인 세션 연결 2026-11-30]
- [`schlautmann2023_se_particle_size_composite_transport`](schlautmann2023_se_particle_size_composite_transport.md) — 이 논문 ref 40: SE 입도 분포가 피복 · 수송을 바꾼다는 선행 (서론) [메인 세션 연결 2026-11-30]
- [`minnmann2024_microstructure_porosity_visualization`](minnmann2024_microstructure_porosity_visualization.md) — 이 논문 ref 43: 공극이 만드는 불균일 효과 (서론 · 균질 모델의 한계) [메인 세션 연결 2026-11-30]
- [`bielefeld2019_microstructural_modeling_composite_cathode`](bielefeld2019_microstructural_modeling_composite_cathode.md) — 이 논문 ref 44: 복합 양극 연결성의 미세구조 모델 (서론) [메인 세션 연결 2026-11-30]
- [`bucci2017_chemomech_failure_assb_cycling_czm`](bucci2017_chemomech_failure_assb_cycling_czm.md) — 이 논문 ref 24: 양극의 충방전 기계적 열화 모델 배경 (서론) [메인 세션 연결 2026-11-30]
- [`kim2023_mechanofusion_ncm811_lpscl_core_shell_intimate_contact`](kim2023_mechanofusion_ncm811_lpscl_core_shell_intimate_contact.md) — 이 논문 ref 32: 고피복 전극의 다른 방법 (mechano-fusion · 서론) [메인 세션 연결 2026-11-30]
- [`kamaya2011_lgps_lithium_superionic_conductor`](kamaya2011_lgps_lithium_superionic_conductor.md) — 이 논문 ref 4: 초이온전도체 배경 (서론 인용만) [메인 세션 연결 2026-11-30]
- [`he2023_halogen_chemistry_solid_electrolytes`](he2023_halogen_chemistry_solid_electrolytes.md) — 이 논문 ref 6: 고체전해질 배경 리뷰 (서론 인용만) [메인 세션 연결 2026-11-30]
- [`deiseroth2008_li6ps5x_argyrodite_high_li_mobility`](deiseroth2008_li6ps5x_argyrodite_high_li_mobility.md) — 이 논문 ref 11: Li₆PS₅Cl 배경 (서론 인용만 · 원문은 독일판 Angew. Chem. 120 으로 인용) [메인 세션 연결 2026-11-30]
- [`bucci2018_mechanical_instability_interface_delamination`](bucci2018_mechanical_instability_interface_delamination.md) — 같은 박리 축: 전극–전해질 계면 박리의 역학 모델 (이 논문 참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`lee2024_multiphysics_dem_fem_initial_pressure_assb`](lee2024_multiphysics_dem_fem_initial_pressure_assb.md) — 같은 방법 축: DEM 기하 + FEM 전기화학–역학 결합 ASSB (다른 그룹 · 초기 압력 변수) [메인 세션 연결 2026-11-30]
- [`cho2026_pore_network_homogeneity_powder_compacted_se_separator`](cho2026_pore_network_homogeneity_powder_compacted_se_separator.md) — 이 논문을 전기화학–역학 모형 · 표 S2 값의 출처로 인용 (cho2026 카드 L77 · L390) [메인 세션 연결 2026-11-30]
- [`shi2020_assb_cathode_contact_loss_fib_sem_tomography`](shi2020_assb_cathode_contact_loss_fib_sem_tomography.md) — 이 논문 ref 21: 계면을 안정화해도 양극이 심한 기계적 열화를 겪는다는 서론 근거(refs 21–24 · p.3) — 순환 뒤 공극 9.50 vol% · NMC–void 면 10.4%의 원 실측 [메인 세션 연결 2026-11-30]
- 같은 제1저자·같은 해 다른 카드, 중복 여부: **정본 확인 못 함 (API)**. [F] 메인 세션에는 DOI 검색 0건·논문번호는 두 인용 카드라는 기록만 있다.

<!-- 끝 보고
slug: lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model · 카드 약 285줄
크롭: 첨부로 본 14 / 안 본 17 · 손·재크롭 없음
INDEX_DEM 절 제안: 복합양극 입도비·가압 전 배치 → CAM–SE 피복·사이클 박리 (열화 FEM은 별도)
서지: 후보 표의 제목 누락 보완; JOUL102046_grabs 1..1은 제목 아님; Joule 9 (2025) 102046·DOI 일치
핵심: λ 3.54/1.01; 2C·50% 국소/균일 개시 1,211/1,480 s; 초기 94.8/83.1% → 후기 78.8/57.2%
카드 문제: 제시된 2차 값은 본문과 일치; 원문 Fig. 4F만 57.3%, 그 밖의 원문 내 표기·시간 정의 차이는 §11
남은 [미확인]: 실제 박리 개시·DEM 수치계수·탈압/단면 측정 하중
못 한 것: 정본 확인 못 함 (API); 파일·검색·크롭·모음 그림·INDEX·커밋·push 없음
comparison_vs_ours_DEM 제안: 2D 가압 전 기하 / 2D 사후 둘레 피복 / 3D 처방 면적의 조건·분모를 분리
남의 카드에 넣을 줄: 🔗 lee2025_localized_cathode_contact_kinetic_delamination_chemomechanical_model — 입도·피복 수치의 1차 출처, Fig. 4F 표기차 주의
의도 대조: 채움 (박리 개시는 국소 급수축 대리량)
-->
