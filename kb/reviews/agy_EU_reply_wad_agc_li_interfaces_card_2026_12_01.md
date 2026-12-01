---
title: "EU 회신 (agy · ⚑보조) — W_ad Ag–C 층 계면 카드 §1–3 · NO-GO (P0 2 · P1 다수)"
date: 2026-12-01
updated: 2026-12-01
tags: [review, wad, adhesion, agc, lithium, estimand, card, agy, reply]
letter: EU
track: wad
channel: agy
kind: reply
status: 수령 2026-12-01 — NO-GO · 처분표 kb/reviews/claude_EU_reconcile_wad_agc_li_interfaces_card_2026_12_01.md
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: single-source
---

요청: `kb/reviews/agy_EU_prompt_wad_agc_li_interfaces_card_2026_12_01.md`

> ⚑보조 — agy (Antigravity) 회신이다. Codex 와 같은 무게로 '확인됨' 처리하지 않는다 (CLAUDE.md §반박 두 곳 규칙). EU 는 agy 한 곳만 받는다 (사용자 12-01).
> 원문 그대로 (사용자가 붙인 인계 ZIP `AGY_wad_agc_li_interfaces_estimand_2026_12_01_review.zip` · sha256 `7B6BE9FA4CCEBD7AE0FB232D865EB8C6D44D118FBDF1942F6D4E257DBB7E855C` 일치 · 안의 REVIEW.md 21,342 B · 채팅 본문과 같은 내용).
> agy 는 저장소를 안 보고 채팅에 붙인 요청서 글만 검토했다 (회신 메타데이터) — 예전 W_ad 카드의 쌍극자 설정 등은 못 봤다.

---

[AGY 독립 리뷰] wad_agc_li_interfaces_estimand_2026_12_01 — NO-GO
요청: kb/reviews/<미제공 — 채팅 원문("[W_ad · Ag–C layer] ...") 직접 검토>

## 핵심 영향 요약 (먼저 확인한 사항)
이번 카드(§1–3)는 계산 착수 전 물리량 정의 단계이며, 현안대로 비준·계산할 경우 **실제 DFT 값 채택과 DEM/FEM 인계 결론을 뒤집을 수 있는 P0 결함 2건**이 존재합니다.
1. **동일 셀 분리 `E(far)`의 진공 가로지름 전하 이동(커패시터 아티팩트) 및 2D 쌍극자 보정 누락(Q9/§2, P0)**: 일함수 차가 큰 금속–금속(`Ag|Li`, `graphite|Li`, `Li3Ag|Li`) 또는 Li 페르미 준위가 전해질 CBM 위에 놓이는 `LPSCl|Li`를 동일 주기 셀에서 `d_far`만큼 띄우면 QE DFT의 단일 전역 페르미 준위 때문에 진공 너머로 전하가 이동해 $1/d_{\text{far}}$로 느리게 감쇠하는 대전 커패시터 상태가 됩니다. 이는 중성 분리 슬랩의 $W_{\text{sep}}$가 아니며, 전역 페르미 준위가 없는 UMA와 전자 상태 자체가 불일치합니다.
2. **UMA 검증(V 단계)의 직접 $W_{\text{sep}}$·$\gamma_{\text{Li}}$ 게이트 부재(Q6, P0)**: 원자당 에너지 RMSE $\le 5\text{ meV/atom}$은 100–200원자 슬랩($A \approx 60\text{–}100\text{ Å}^2$)에서 $0.12\text{–}0.20\text{ J/m}^2$ 오차에 해당하며, 이는 $\gamma_{\text{Li}} \approx 0.45\text{–}0.50\text{ J/m}^2$의 25–45%에 달해 젖음성($\theta < 90^\circ$)과 공극 억제 기준($W/(2\gamma_{\text{Li}}) \ge 1$) 판정을 뒤집을 수 있습니다.

---

## 항목별 검토 (Q1–Q9)

### Q1 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `추론` (§2 State definition, `LPSCl | Li`).
* **사유 및 판정에 미치는 영향**: `LPSCl` 전체를 이상적 벽개(unrelaxed) 위치에 고정하고 `Li`만 완화하는 정의는 두 가지 왜곡을 낳습니다. 첫째, `far` 상태의 `LPSCl`이 표면 이완을 하지 못한 고에너지 미이완 상태이므로, `bound`에서 `Li`가 댕글링 본드를 포화할 때 $W_{\text{sep}}$가 인위적으로 과대평가되며, 기존 `A1/A2`(이완된 `LPSCl` 표면)와 기준 상태가 어긋납니다. 둘째, `LPSCl`을 고정해도 자유롭게 움직이는 `Li` 원자가 노출된 S/Cl/P로 침투·화학흡착하거나 PBE에서 전하 이동을 일으킬 수 있어, 이완 허용 시 “반응 전 접촉”이 아니라 부분 반응 에너지를 측정할 위험이 있습니다. 대안 중 “첫 층만 고정”은 하부 층 전단·왜곡을 유발해 더 나쁘고, “단기 제약 MD”는 시간·열욕·구속벽 의존성 때문에 0 K 정적 $W_{\text{sep}}$에 부적합합니다. 반면 **사전 이완된 독립 `LPSCl`·`Li` 슬랩의 강체 분리 스캔(UBER)**이 비반응 기준상태로 가장 명확합니다. (단, DEM/FEM 기본값은 반응 후 `B2–B4`이고 `B1`은 범위 끝점이므로 P0가 아닌 P1입니다.)
* **최소 수정 (Concrete change)**: (1) 고정 대상 `LPSCl` 형상을 미이완 이상 벽개가 아닌 **A1/A2와 동일한 사전 이완 독립 슬랩**으로 바꿀 것. (2) **강체 분리 스캔(frozen-slab UBER)**을 엄밀한 비반응 기준값 $W_{\text{pre,rigid}}$로 채택할 것. (3) Li 이완 버전을 병행한다면 Li 원자 변위 상한(예: $\Delta r < 0.8\text{ Å}$, 계면 S/Cl/P 평면 침투 없음)의 **비반응 무결성 게이트**를 추가하고, 이를 위반하면 “자발 반응(준안정 이완 상태 부재)”으로 판정해 $W_{\text{pre,rigid}}$만 보고할 것.

### Q2 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `문헌 대조` + `추론` (§2 Pairs B2–B4, Draft rule).
* **사유 및 판정에 미치는 영향**: 0 V vs Li 열역학 분해 산물인 `5 Li2S + Li3P + LiCl`의 결정질 단성분 계면(`B2–B4`)을 별도로 계산하고 임의 가중평균으로 합치지 않는 원칙은 타당합니다(실제 계면의 상 편석 분율을 모르기 때문). 그러나 두 가지 보완이 없으면 DEM/FEM 단계에서 오용될 수 있습니다. 첫째, 실제 SEI는 비정질·나노결정·입계·결함을 포함하므로 이상적 저지수 결정면 3종은 실제 SEI의 엄밀한 상·하한(bracket)이 아니라 **결정질 열역학 단성분 기준점(crystalline end-member references)**으로 명시해야 합니다. 둘째, 파트너에게 순위·역할 없는 숫자 3개를 넘기면 모델러가 임의로 평균하거나 임의 선택하게 됩니다. 부피 분율상 주상은 `Li2S`(~60–65 vol%)이고, 박리·공극 핵생성(약한 고리) 지배값은 `min(B2, B3, B4)`입니다.
* **최소 수정 (Concrete change)**: 3종 개별 보고·비결합 원칙은 유지하되, (1) “실제 SEI의 엄밀한 경계”가 아닌 **“결정질 열역학 단성분 기준”**으로 표현을 한정하고, (2) DEM/FEM 인계 규칙에 **기본 실행값 = `Li2S | Li` (B2, 주상)**, **보수적 박리/공극 하한 = `min(B2, B3, B4)`**, **상한 민감도 = `max(B2, B3, B4)`**라는 명시적 역할 지정을 추가할 것.

### Q3 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `문헌 대조` + `추론` (§2 Pair B8, Li–Ag 상평형 및 Lee et al., *Nature Energy* 2020 계열 Ag–C 문헌).
* **사유 및 판정에 미치는 영향**: 0 K DFT 볼록껍질(Materials Project)에서는 규칙상 `Li3Ag`가 Li 금속과 평형을 이루지만, 상온(300 K) 실험 Li–Ag 상평형 및 과잉 Li가 도금된 실제 Ag–C 중간층에서는 Ag가 bcc Li에 용해되어 **희박 bcc Li(Ag) 고용체**를 형성합니다. 과잉 Li와 맞닿은 희박 bcc 고용체(`Li_{1-x}Ag_x | Li`)는 정합 금속–금속 계면으로서 $W_{\text{sep}} \approx 2\gamma_{\text{Li}}$(완전 젖음·응집 한계)에 가까워지는 반면, 규칙상 `Li3Ag`는 초기 합금화/Ag 입자 표면 한계를 대표합니다. 또한 §2에 `Li3Ag`의 **결정다형(예: $D0_3$ $Fm\bar{3}m$ vs hcp)과 결정면**이 선언되지 않았고, 대안으로 적힌 `β-LiAg (B2)`는 50 at.% Ag의 중간 전압(~0.2–0.3 V) 상으로서 과잉 Li(0 V) 평형 상태의 대체재가 될 수 없습니다.
* **최소 수정 (Concrete change)**: (1) **B8a(규칙 금속간화합물 한계)**로 `Li3Ag`의 구체적 구조(MP-id, 공간군 예: $D0_3$ $Fm\bar{3}m$)와 결정면을 계산 전 선언하고, (2) **B8b(과잉 Li 희박 bcc 고용체 한계)**로 소량 치환 Ag(예: 계면 1원자 치환 또는 ~6–12.5 at.% bcc 초격자) | `Li(110)` 민감도 케이스를 추가해 $W_{\text{sep}} \ge 2\gamma_{\text{Li}}$ 여부를 직접 확인할 것. (3) `β-LiAg (B2)`를 `Li3Ag`의 대체재(stand-in)에서 제거할 것.

### Q4 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `추론` (§2 Pairs A1, B5, B6).
* **사유 및 판정에 미치는 영향**: 첫째, `LiC6(0001)`의 두 종단(Li-out, C-out)은 모두 필요하지만 해석과 슬랩 대칭성 규칙이 빠져 있습니다. 화학량론적 `LiC6` 슬랩은 한 면이 `C6`, 반대면이 `Li`인 비대칭 극성 슬랩이 되므로, **대칭 슬랩**(비화학량론이지만 `bound`와 독립 슬랩에서 원자 수가 동일해 $\mu_{\text{Li}}$가 상쇄됨)을 사용해야 쌍극자 오염을 막을 수 있습니다. 또한 기계적 분리 시 실제 파단면은 두 종단 중 **더 약한 $W_{\text{sep}}$** 쪽이 지배합니다. 둘째, 요청자가 탄소 소재를 **카본블랙(carbon black)**으로 확인한다면, 이상적 `graphite(0001)` 기저면은 화학적으로 불활성인 sp² vdW 표면이어서 가장자리(edge)·결함·곡률·산소 작용기를 갖는 카본블랙의 접착력을 크게 과소평가합니다(또한 카본블랙은 정렬된 Stage-1 `LiC6`를 형성하지 않음).
* **최소 수정 (Concrete change)**: (1) `LiC6` 두 종단을 **대칭 슬랩**으로 구성하고, 두 종단 중 최솟값을 기계적 분리 지배값으로 명시할 것. (2) 요청자가 “카본블랙”이라고 답하면, `A1/B5/B6`를 **“무결함 sp² 기저면 하한”**으로 재명명하고, **흑연 가장자리면(`(10-10)`/`(11-20)`) 또는 단일 공공/산소 작용기(`-O`/`-OH`) 그래핀 | Li** 대조군 1–2건을 추가해 카본블랙의 결함·활성점 상한을 함께 제시할 것.

### Q5 — change · P1
* **판정 / 근거**: `change` (`P1`) · 근거: `요청서 원문 대조` + `추론` (§2 Design, Method order).
* **사유 및 판정에 미치는 영향**: 세 가지 문제가 있습니다. 첫째, **볼츠만 가중 평균은 사용 금지**입니다. 주기 초격자 에너지 차이 $\Delta E = -A \Delta W$가 초격자 면적 $A$에 비례하므로(예: $A = 100\text{ Å}^2$, $\Delta W = 0.05\text{ J/m}^2 \Rightarrow \Delta E \approx 12\,k_B T$), 볼츠만 가중치는 면적 의존적으로 단일 최댓값으로 붕괴합니다. 둘째, 정합 계면의 열역학 평형은 에너지 최저 = **$W_{\text{sep}}$ 최댓값(`max W`)**이고, 부정합(incommensurate) `Li(110)`/육방정 계면의 거시적 평균은 2차원 이동 격자 위의 **균일 산술평균**입니다. `min W`(약한 레지스트리)는 전체 계면이 고에너지 반발 위치에 균일하게 놓이지 않으므로 대표 스칼라가 될 수 없습니다. 그런데 현행 D 단계는 `mean-like`와 `weakest`만 DFT로 계산하고 **열역학 평형 레지스트리(`max W`)를 누락**했습니다. 셋째, U 단계(UMA)가 저렴한데도 부정합 `Li(110)`/육방정 2D PES를 고작 3개 레지스트리로 샘플링하는 것은 과소표본입니다.
* **최소 수정 (Concrete change)**: (1) U 단계에서 대칭 축약된 **균일 2D 평행이동 격자($\ge 9$점, 예: $3\times 3$ 또는 $4\times 4$)**를 스캔(가능 시 주요 방위각 2종 점검)할 것. (2) 부정합 계면의 대표 스칼라는 **균일 평균(mean)**으로, 범위는 **`[min, max]`**로 보고하고 볼츠만 가중치는 쓰지 말 것. (3) D 단계(DFT) 선정 대상은 **`max W`(평형)**와 **`mean-like`**로 변경하고, UMA 레지스트리 편차가 15%를 넘을 때 `min W`를 추가할 것.

### Q6 — change · P0
* **판정 / 근거**: `change` (`P0`) · 근거: `요청서 원문 대조` + `추론` (§2 Method order V stage, G4).
* **사유 및 판정에 미치는 영향**: 원자당 에너지 RMSE $\le 5\text{ meV/atom}$과 힘 MAE $\le 0.10\text{ eV/Å}$ 기준은 $W_{\text{sep}}$ 검증에 **불충분(P0)**합니다. 전형적인 100–200원자 슬랩($N/A \approx 1.5\text{–}2.5\text{ atoms/Å}^2$)에서 계면 결합·전하 이동에 기인한 $5\text{ meV/atom}$의 비상쇄 오차는 $\Delta W = (N/A)\,\delta e \approx \mathbf{0.12\text{–}0.20\text{ J/m}^2}$에 이릅니다. 이는 $\gamma_{\text{Li}} \approx 0.45\text{–}0.50\text{ J/m}^2$의 25–45%이며, `graphite|Li`·`Li2S|Li`·`LiCl|Li`의 $W_{\text{sep}}$ 자체와 비슷한 크기여서 젖음성($W > \gamma_{\text{Li}}$)과 공극 억제($W \ge 2\gamma_{\text{Li}}$) 결론을 뒤집을 수 있습니다. 또한 OMat24 기반 `uma-s-1p1`에 외부 D3(BJ)를 더한 조합이 금속 Li 표면 에너지와 이종 계면 접착력에서 QE `PBE+D3(BJ)`와 일치한다는 보장이 없습니다.
* **최소 수정 (Concrete change)**: V 단계(G4)에 **직접 목표량 게이트**를 필수 추가할 것: (1) 각 쌍당 최소 2개 레지스트리(`max W`, `mean-like`)에서 $|W_{\text{UMA}} - W_{\text{DFT}}| \le \max(0.05\text{ J/m}^2,\; 10\% \text{ of } W_{\text{DFT}})$ (권장: 일괄 $\le 0.05\text{ J/m}^2$), (2) $|\gamma_{\text{Li,UMA}} - \gamma_{\text{Li,DFT}}| \le 0.05\text{ J/m}^2$, (3) 레지스트리 순위 보존 및 $\gamma_{\text{Li}}$, $2\gamma_{\text{Li}}$ 임계 교차(sign/regime flip) 없음. 게이트 미달 시 해당 쌍은 UMA 스크리닝·이완을 배제하고 DFT 직접 수행하며, **최종 보고값은 모든 쌍에서 D 단계 DFT 값**을 채택할 것.

### Q7 — change · P2
* **판정 / 근거**: `change` (`P2`) · 근거: `요청서 원문 대조` + `추론` (§2 Design, G6).
* **사유 및 판정에 미치는 영향**: `bound`와 `far`(독립 슬랩)가 동일한 면내 격자 변형 $\varepsilon$을 공유하므로 **벌크 탄성 변형 에너지는 1차적으로 정확히 상쇄**됩니다. 따라서 벌크 변형 에너지를 별도로 빼면 이중 차감이 되어 잘못된 값이 나옵니다. 연질 Li($E \approx 5\text{–}10\text{ GPa}$)에 선형 변형 $\le 3\%$를 부과할 때 잔여 표면응력 결합 오차($f \cdot \varepsilon$)는 $\sim 0.01\text{–}0.03\text{ J/m}^2$ 수준으로 작아 허용 가능합니다. 다만 선형 변형 $+3\%$가 두 축에 동시에 걸리면 면적 $A(\varepsilon)$가 $+6\%$ 변해 $W_{\text{sep}}$를 6% 이동시킬 수 있고, 면내 변형된 Li 슬랩의 고정층이 있다면 비변형 $z$ 간격이 아닌 **포아송 이완된 $z$ 간격**을 써야 합니다. 또한 역방향 하중(reverse-loading) 민감도를 흑연($E \approx 1\text{ TPa}$) 같은 초강성 기판에 3% 걸면 ~30 GPa의 비물리적 응력이 걸립니다.
* **최소 수정 (Concrete change)**: 벌크 변형 에너지는 빼지 말 것. (1) G6에 **면적 변형 $|\Delta A/A_0| \le 5\text{–}6\%$** 상한을 병기하고, (2) 변형된 Li 슬랩의 $z$ 방향 포아송 이완을 보장하며, (3) 역방향 하중 민감도는 흑연이 아닌 중간 강성 쌍(예: `Li2S | Li` 또는 `Ag | Li`)에서 수행할 것.

### Q8 — change · P2
* **판정 / 근거**: `change` (`P2`) · 근거: `요청서 원문 대조` + `추론` (§2 Quantity, Pair C).
* **사유 및 판정에 미치는 영향**: 동일 방법(`PBE+D3(BJ)`, 동일 슈도포텐셜·컷오프·스미어링)에서 얻은 $W_{\text{sep}}$와 $\gamma_{\text{Li}}$를 짝짓고 $\theta$와 $W/(2\gamma_{\text{Li}})$를 분리 보고하는 설계는 체계 오차 상쇄와 물리적 해석 면에서 타당합니다. 모든 쌍이 `Li(110)`을 쓰므로 `Li(110)` 기준면은 이미 접촉면과 일치합니다(단, PBE에서 `Li(100)`이 `Li(110)`보다 소폭 낮을 수 있으므로 C 대조군의 최솟값 $\gamma_{\text{Li,min}}$ 병행 확인이 유익합니다). 다만 $W \ge 2\gamma_{\text{Li}}$ 영역(예: `Ag|Li`, `Li3Ag|Li`)에서는 $W/\gamma_{\text{Li}} - 1 \ge 1$이 되어 $\arccos$가 정의되지 않고, Young–Dupré 식은 등방성 액체 근사이므로 고체 Li에는 유효(effective) 접촉각이라는 표기가 필요합니다.
* **최소 수정 (Concrete change)**: (1) 접촉면과 동일한 $\gamma_{\text{Li}}(hkl)$를 기본 짝짓기 기준으로 명시하되, C 대조군의 $\gamma_{\text{Li,min}}$ 기준 민감도도 함께 확인할 것. (2) $W \ge 2\gamma_{\text{Li}}$일 때 $\theta_{\text{eff}} = 0^\circ$($W \le 0$일 때 $180^\circ$)로 클램핑 규칙을 명시하고, $\theta_{\text{eff}}$를 “유효 Young–Dupré 젖음각(고체 Li 등방 근사)”으로 표기할 것.

### Q9 — ill-posed · P0
* **판정 / 근거**: `ill-posed` (`P0`) · 근거: `요청서 원문 대조` + `문헌 대조` + `추론` (§2 Quantity, Design, G3).
* **사유 및 판정에 미치는 영향**: 현행 §2에는 스칼라 $W_{\text{sep}}$를 **미정의(ill-posed)** 상태로 만드는 두 가지 핵심 전자구조·정전기 결함과 두 가지 선택 규칙 누락이 있습니다.
  1. **[P0] 동일 셀 `E(far)`의 진공 가로지름 전하 이동**: `Ag(111)`($\Phi \approx 4.5\text{–}4.7\text{ eV}$)·`graphite(0001)`($\sim 4.5\text{ eV}$)과 `Li(110)`($\sim 3.0\text{–}3.2\text{ eV}$)처럼 일함수 차가 $\sim 1.5\text{ eV}$인 두 슬랩, 또는 Li 페르미 준위가 CBM 위에 놓이는 `LPSCl | Li`를 **동일 주기 셀**에 넣고 `d_far`만큼 분리하면, QE DFT의 단일 전역 페르미 준위가 진공 너머로 전자를 이동시켜 평행판 커패시터 전기장을 형성합니다. 그 결과 `E(far)`는 중성 분리 슬랩 에너지가 아니라 $d_{\text{far}}$와 외부 진공 두께에 의존하는 대전 커패시터 에너지가 되며, 전역 페르미 준위가 없는 UMA와도 정의가 불일치합니다.
  2. **[P0] 극성/비대칭 슬랩 및 2D 정전기 분리(쌍극자 보정) 누락**: `bound` 이종 계면은 모두 비대칭이며, `LPSCl`(S-outer / Li·PS₄-outer), `Li3P(0001)`(Tasker Type-3 극성면, `Li`와 `LiP` 교대 적층), `LiC6(0001)`도 극성/비대칭입니다(`Li2S(111)`은 `Li–S–Li` 삼중층의 Li 종단일 때만 Tasker Type-2 비극성). QE에서 `assume_isolated = '2D'` 또는 쌍극자 보정(`tefield + dipfield`)을 명시하지 않으면 주기 이미지 간 인공 전기장이 $E_{\text{bound}}$를 $0.05\text{–}0.20\text{ J/m}^2$ 수준으로 오염시킵니다.
  3. **[P1] 슬랩 두께·고정층 프로토콜 누락**: Li 금속의 양자 크기 진동(quantum size effect)을 억제할 최소 층수 및 후면 고정층 규칙이 없습니다.
  4. **[P1/P2] 스핀 및 계면 결함(공공/흡착원자) 선택 규칙 누락**: 이상적 무결함·비자성(`nspin=1`)을 기본으로 선언하고 `LPSCl | Li`(및 카본블랙 결함 추가 시)에 대해 `nspin=2` 스폿 체크로 자화 0을 확인하는 규칙과, 계면 Li 공공/흡착원자를 제외한 정합 무결함 계면이 추정량임을 명시해야 합니다.
* **최소 수정 (Concrete change)**: (1) DFT의 $W_{\text{sep}}$ 정의를 **동일 초격자·컷오프·FFT 격자·k-메시에서의 3개 독립 중성 계산** $W_{\text{sep}} = [E_{\text{slab,A}} + E_{\text{slab,B}} - E_{\text{bound}}]/A$로 변경하고, `G3`를 진공 두께($\ge 15\text{ Å}$) 및 진공 정전기 퍼텐셜 평탄도 수렴 게이트로 개정할 것. (2) 모든 비대칭 슬랩과 모든 `bound` 계산에 QE `assume_isolated = '2D'`(또는 `tefield + dipfield`)를 의무화하고, `Li3P`는 비극성 면(예: `(10-10)`) 또는 대칭 종단 `(0001)`을 사전 선언하며 `Li2S(111)`은 `Li–S–Li` 비극성 종단으로 명시할 것. (3) 금속 슬랩 최소 두께 수렴 기준($\gamma_{\text{Li}}$ 층수 수렴)과 비자성/무결함 선택 규칙(`nspin=2` 스폿 체크 포함)을 §2에 추가할 것.

---

## Q1–Q9 외 추가 P0/P1 사항

1. **[P1] D 단계의 DFT “이완” vs “단일점” 불명확 (§2 Method order)**: V 단계는 “DFT single points”로 명시되었으나, D 단계는 “DFT on two registries per pair”라고만 적혀 있어 UMA 형상 위 단일점인지 DFT 원자 이완인지 불명확합니다. UMA 계면 간격 오차($0.1\text{–}0.2\text{ Å}$)가 $W_{\text{sep}}$를 크게 바꿀 수 있으므로, **D 단계는 DFT 이온 이완 수행**을 명시해야 합니다.
2. **[P1] 금속 Li에 대한 `PBE + D3(BJ)` 과결합 민감도 미점검 (§2 Method order)**: 표준 `PBE + D3(BJ)`는 중성 Li 원자의 큰 $C_6$ 계수 때문에 금속 Li의 $\gamma_{\text{Li}}$ 및 Li–금속 $W_{\text{sep}}$를 15–30% 과대평가하는 것으로 알려져 있습니다. 비율 $W/\gamma_{\text{Li}}$에서는 일부 상쇄되지만 DEM/FEM에 들어가는 **절대값 $W_{\text{sep}}$ (J/m²)**는 편향될 수 있으므로, A1/A2 호환성을 위해 `PBE+D3(BJ)`를 주력으로 유지하되 $\gamma_{\text{Li(110)}}$와 대표 금속 쌍 1건(`Ag|Li` 또는 `Li2S|Li`)에 대해 **1회성 `PBE(no D3)` 민감도 점검**을 추가해 편향 폭을 함께 보고할 것을 권고합니다.

---

## 검토 메타데이터
* **검토 대상 버전**: 채팅에 붙여넣은 요청서 원문(`[W_ad · Ag–C layer] Report-quantity card for adhesion at the Ag–C interlayer, with and without Li — please review §1–3 before any calculation`). 저장소 커밋 및 JSON 파일(`db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json`, `wad_cc_graphite_prereg_2026_09_28.json`, `wad_agc_graphite_prereg_2026_10_02.json`)은 본 세션에 제공되지 않아 열람하지 못했습니다.
* **실행한 검증**: 요청 지시에 따라 수치 계산은 수행하지 않았으며, 제일원리 DFT 슬랩 이론·열역학 추론 및 웹 문헌 대조(Li–Ag 상평형·Ag–C 중간층, `Li3P` 표면·접착력, DFT 동일 셀 분리 시 일함수·전하 이동 아티팩트)를 수행했습니다.
* **확인하지 못한 범위**: 실제 JSON 카드의 스키마·수치 상세 및 기존 `A1/A2` 사전등록 카드의 QE 정전기 보정·슬랩 두께 설정 일치 여부.

---

**Final Verdict**: **NO-GO** for ratifying §1–3 as written.
(조건부 GO 전환을 위한 최소 필수 수정: **P0 2건** — ① Q9/§2의 DFT $W_{\text{sep}}$를 동일 셀 분리에서 **동일 박스 3-계산 중성 독립 슬랩**으로 전환하고 **2D 정전기/쌍극자 보정 및 극성면 종단 규칙**을 명시할 것, ② Q6의 V 단계에 **직접 $|W_{\text{UMA}} - W_{\text{DFT}}|$ 및 $|\gamma_{\text{Li,UMA}} - \gamma_{\text{Li,DFT}}| \le 0.05\text{ J/m}^2$·순위·임계 보존 게이트**를 추가할 것 — 및 **P1 핵심 수정**: Q1 사전 이완 `LPSCl` + UBER 기준, Q3 `Li3Ag` 다형·면 선언 및 희박 bcc 고용체 B8b 추가, Q4 대칭 `LiC6` 및 카본블랙 대응 규칙, Q5 2D 격자 + D 단계 `max W` 포함, D 단계 DFT 이완 명시.)
