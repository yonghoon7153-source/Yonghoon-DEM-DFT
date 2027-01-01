---
title: "HE 대조표 — 논문 2 재계산의 다섯 답과 다섯 문장 (eb3690640) · Codex (A · D NO-GO) · agy (⚑보조 · B · D NO-GO) 항목별 대조 — 다섯 수는 다 재현 · 말 셋을 거둔다 · 고친 문장 · 정할 칸 넷"
date: 2026-12-31
updated: 2026-12-31
tags: [review, cascade, argyrodite, dopant, interface, thermodynamics, reconcile, codex, agy]
letter: HE
track: cascade
channel: claude
kind: reconcile
status: "사용자 결정 12-31 18:30 — 네 칸 모두 권고대로 (D-2026-12-28-cascade-neutral-recalc-claims) · 4 절의 문장 A – E 가 논문 2 에 쓰는 문장이다"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_HE_prompt_cascade_neutral_recalc_claims_2026_12_30.md` (같은 글을 Codex · agy 두 창에 · 서로의 회신은 안 붙임)
회신 (Codex): `kb/reviews/codex_HE_reply_cascade_neutral_recalc_claims_2026_12_31.md` · 증거 `kb/reviews/codex_HE_reply_evidence_2026_12_31/`
회신 (agy · ⚑보조): `kb/reviews/agy_HE_reply_cascade_neutral_recalc_claims_2026_12_31.md` · 증거 `kb/reviews/agy_HE_reply_evidence_2026_12_31/`
우리 확인: `kb/reviews/claude_HE_checks_2026_12_31/` (리뷰어의 코드는 안 쓴다 · 새 DFT 없음) · 앞선 것 `kb/reviews/claude_HE_repro_2026_12_30/`

> 기준: 두 회신 다 `eb3690640` 의 결과 기록과 요청서 5 절의 다섯 문장 · 물음 Q1–Q9 다. 어느 회신도 사용자 비준이 아니다. 여기의 셈은 모두 결과를 본 뒤의 것이라 12-28 카드의 판정을 바꾸지 않는다.

## 1. 판정

| 칸 | Codex | agy (⚑보조) | 대조 |
|---|---|---|---|
| 다섯 수 (29/29 · 36/36 · 29/29 · 25/25 · 20/29) | 다 맞다 (따로 짠 선형 계획 4,931 개 · 차 5×10⁻⁷ eV 안) | 다 맞다 (149 조성 · 같은 크기) | **일치** |
| 문장 A (산소의 몫) | NO-GO — 부호를 거꾸로 읽히게 썼다 | 조건부 — 29 와 36 을 섞었다 | **둘 다 고치라** → 4 절 |
| 문장 B (자리) | 조건부 — 수는 남기고 말만 | NO-GO — 결과에서 거두고 방법의 주의로만 | **엇갈림 ①** |
| 문장 C (전압 · r²SCAN) | 조건부 | 조건부 | **일치** — 단위와 계를 적는다 |
| 문장 D (산화물 전체) | NO-GO — 까닭이 틀렸다. 수는 조건을 적어 남긴다 | NO-GO — 지운다 | 까닭이 틀린 것은 **일치**. 수를 둘지는 **엇갈림 ②** |
| 문장 E (산화 전압) | 조건부 — 이름을 바꿔 남긴다 | 조건부 | **일치** |
| 더 할 계산 하나 (Q8) | Al₂O₃ 를 넣은 결정 하나 | Al₂O₃ · MgO · SiO₂ 와 산소만 (6 – 8 번 이완 · GPU 10 – 15 시간) | **엇갈림 ③** |

## 2. 지적 대조

| # | 지적 | Codex | agy (⚑) | 우리 확인 | 처분 |
|---|---|---|---|---|---|
| 1 | A 의 '반응 에너지를 낮춘다 (lowers)' 는 부호가 거꾸로다. 반응 에너지는 음수이고, 산소는 그것을 올려 크기를 줄인다 | P0-1 | — | **맞다. 우리 영어가 틀렸다** | 4 절 A |
| 2 | 미리 본 일곱을 스물아홉과 한 문장에 섞었다 | P0-1 | P0-3 | **맞다** (카드가 금지한 것이다) | 4 절 A |
| 3 | D 의 뒤 절 '나머지 21 에서는 금속이 산소를 누른다' 는 틀렸다 | P0-2 (21 가운데 20) | P0-1 | **맞다. 우리가 틀렸다.** 스물하나 모두에서 Li₂S 와 P₂S₅ 의 균형 하나가 산소를 넘는다. 금속 자신이 산소를 넘는 것은 CrO₃ 하나다 | 문장을 지운다 |
| 4 | 15/36 은 자리를 어떻게 셌느냐에 달렸다 (다 Li 로 5 · 다 P 로 36) | Q5 | P0-1 | **맞다.** 원자당이 아니라 셀마다로 세면 또 달라진다 (21 · 11 · 36) | **엇갈림 ②** |
| 5 | §3b '금속 자신이 돕는다' 는 원자 수가 늘어 묽어진 것이다 | — (남은 몫의 범위만 다시 냈다) | P1-1 | **맞다. 우리가 틀렸다.** 묽어짐을 빼면 양극 쪽 0/36 · Li 금속 쪽 1/36 (BaO +1.6 meV/원자) 이다 | 5 절에서 거둔다 |
| 6 | 둘째 답은 어느 금속이든 똑같은 조성 바꾸기 (P 하나 ↔ Li 다섯) 다. 금속 없이도 그 차가 나온다 | P1-3 (0.84 – 1.46 · 1.02 – 1.40 배) | P0-2 | **맞다.** 우리가 요청서에 적어 보낸 것이고 수도 같다. **더 있다:** P 자리로 센 조성은 원자가 많아서, 원자당 차의 양극 쪽 가운데 값 46 %, Li 금속 쪽 23 % 는 묽어짐이다. 셀마다로 세어도 36/36 이지만 양극 쪽 크기는 호스트의 1 – 2.5 % 다 | **엇갈림 ①** |
| 7 | §3d 의 문턱 (1.6 · 0.7 eV/O) 은 산소 없는 결정이 평형 상과 같은 높이일 때만 맞다 | P0-3 | P1-5 | **맞다.** Al₂O₃ 양극 쪽 1.64 → 1.53 (0.076 eV/원자) → 1.35 (0.2). Li 금속 쪽은 0.725 그대로 | 조건을 붙인다 (5 절) |
| 8 | 산소를 넣은 결정이 평형 상보다 45 meV/원자 안이면 (Al₂O₃) 산소 없는 결정의 높이와 상관없이 두 전극에서 부호가 선다 | Q8 | P1-5 (셀 원자당 MgO 20.5 · Al₂O₃ 45.3) | **맞다** (102.5 · 45.3) | 적어 둔다 |
| 9 | 2 – 10 % · 2 – 19 % 의 폭은 거의 산소를 몇 개 넣었느냐다 | — | P1-2 (91 – 94 %) | **맞다** (R² 0.91 · 0.94). 황 스물 가운데 1 – 5 개를 바꿨다 | 4 절 A |
| 10 | '산소 하나당' 은 셀을 두 배로 쓰면 반이 되는 수다 | P1-4 | (산소 하나당으로 적으라고 권했다) | **맞다** | **엇갈림 ④** |
| 11 | 열린계 (2.50 – 4.25 V) 의 값은 Li 를 뺀 원자당인데 표와 기록에는 '원자당' 으로 적혔다 | P1-4 | P1-3 | **맞다.** 셈은 맞고 이름표가 틀렸다 | 화면을 고치고 기록에 덧을 붙인다 (봉인한 표의 열 이름은 그대로) |
| 12 | C 는 닫힌계와 열린계, 29 와 25 를 섞었다 | P1-4 | P1-3 | **맞다** | 4 절 C |
| 13 | 오차를 흔들 때 양극이 반응에 안 들어가는 회차가 있다 (Sb₂O₅ · 4.25 V · 200 번 가운데 양쪽 다 든 것은 111) | P1-4 | — | **맞다** (111/200) | 5 절에 적는다. 29/29 는 그 점을 빼도 그대로다 |
| 14 | 다른 계산기와의 대조 (G2) 가 자리를 바꾼 조성을 안 봤다 | P1-1 | P1-6 (225 가운데 97) | **맞다** (225 가운데 128 만 · 둘째 답이 쓰는 72 가운데 35 를 안 봤다). 두 회신과 우리의 따로 짠 셈이 그 35 도 같다 | '결과 뒤에 채운 대조' 로 적는다 |
| 15 | 판독 명령이 망가진 자료에도 판정을 쓴다 (뽑기 200 → 1 · 대조 어긋남) | P1-2 | — | **맞다** (둘 다 받았다). 우리 자료에는 그런 것이 없다 | 다음 판의 도구에서 막는다 (이 도구는 카드의 지문에 묶여 있다) |
| 16 | Cr₂O₃ 와 CrO₃ 의 이름표가 겹친다 | — | P1-6 | **맞다.** '금속이 설명하는 몫' 이 0.163 → 0.168, 0.230 → 0.241 로 바뀐다. 화면에 쓰는 자리의 몫 (76 % · 68 %) 은 그대로다 | 덧에 적는다 |
| 17 | E: 재는 산화 시작 전압이 아니다 · 결과 뒤에 더한 셈이다 | P1-5 · Q6 | P1-4 | **맞다.** 36 가운데 아홉은 명목 Li 수를 지키는 전압 폭이 0 이다 (CoO · CrO₃ · Fe₂O₃ · MnO · MoO₃ · Nb₂O₅ · NiO · Ta₂O₅ · WO₃). 폭이 있는 것만 세면 23/27 이다 | 4 절 E |
| 18 | 금속이 시작 전압을 올린 여섯은 Li₂S 가 다 없어진 조성이다 | Q6 (균형의 차이) | P1-4 | 조성에서 보인다. 따로 다시 세지는 않았다 | E 에 그 여섯을 쓰지 않는다 |
| 19 | 24 meV/원자는 산화물 반응 오차의 표준편차다. MP 의 보정이 원인일 가능성은 다 없애지 못했다 | Q4 | Q4 | **맞다** (한계로 이미 적었다) | 그대로 |
| 20 | 같은 대조를 한 논문은 못 찾았다. '처음' 이라고 쓰지 않는다 | Q7 (DOI 290 건) | Q7 | 우리 찾기와 같다 | '처음' 을 쓰지 않는다 |
| 21 | 12-29 결정 (금속 자리) 의 까닭 글이 둘째 답을 근거로 든다 | — | P0-2 | 까닭은 남는다: 자리가 Li₂S 와 P₂S₅ 의 균형을 정하고, 그 균형이 반응하는 양을 크게 바꾼다. '금속의 몫' 이라는 말만 틀렸다 | 5 절에서 고쳐 읽는다 (비준한 글은 그대로 둔다) |

## 3. 엇갈린 칸 — 사용자가 정한다

| # | 무엇 | Codex | agy (⚑) | 우리 권고 |
|---|---|---|---|---|
| ① | 둘째 답 (P 자리로 센 쪽이 덜 반응한다 · 36/36) | 수는 남기고 말만 고친다 | 결과에서 거두고 방법의 주의로만 쓴다 | **결과로 쓰지 않는다.** 수는 기록에 남기고, 논문에서는 '조성을 어느 자리로 세느냐가 값을 바꾼다' 는 주의로 방법이나 SI 에 둔다. 두 쪽의 요구가 다 채워진다 |
| ② | 산화물 전체 15/36 | 조건을 적어 남긴다 | 지운다 | **본문에서 뺀다.** SI 표에 세는 법 셋의 수 (5 · 15 · 36) 를 나란히 싣고, 까닭의 말은 쓰지 않는다 |
| ③ | 도핑한 결정의 DFT | Al₂O₃ 결정 하나 | 셋 – 넷 | **지금은 안 한다.** 문장을 '평형 상의 섞임' 으로 한정하면 필요 없다 (Codex 도 그렇게 답했다). 금속 자리 계산의 Zn · Ge 를 본 뒤에 다시 정한다 |
| ④ | 산소의 몫의 크기를 어떻게 적나 | '산소 하나당' 을 쓰지 마라 | 산소 하나당도 적어라 | **바꾼 황의 비율로 적는다**: 황 스물 가운데 1 – 5 개 (5 – 25 %) 를 바꿨고, 바꾼 황 5 % 마다 약 2 – 4 % 다. 셀 크기에 달리지 않는다 |

⏩ **2027-01-01 — ② 를 한 번 고쳤다** (사용자 2027-01-01 07:22 *'셋 다 권고대로'* · `D-2026-12-28-cascade-neutral-recalc-claims-amend1`). 안 넣은 전해질과 견준 수를 본문에 싣는다. 금속을 다 Li 자리로 센 수와 다 P 자리로 센 수를 늘 나란히 적는다 (Li 금속 쪽 5 와 36, 양극 쪽 30 과 36 · 산화물 36 가운데). 우리 표의 자리로 센 15/36 은 그대로 SI 에만 둔다. 더하는 문장 F · G 는 그 결정에 있다.

⏩ **2027-01-01 — 조건을 바꿔 본 확인도 본문과 SI 에 싣는다** (사용자 2027-01-01 08:12 *'둘 다 권고대로'* · `D-2026-12-28-cascade-neutral-recalc-claims-amend2`). 오차 · 세는 법 · 산화물의 양 · 다른 범함수를 하나씩 바꿔 봤다 (`db/properties/cascade_neutral_recalc_checks_2027_01_01.json` · `tools/cascade/neutral_report.py checks` · 따로 짠 프로그램과 산화물마다 같다). Li 금속 쪽에서는 어떤 조건에서도 답이 자리에 따라 갈린다. 양극 쪽의 자리 차이는 세는 법에 따라 사라져서, 초록과 결론에서 자리를 말하는 문장은 Li 금속 쪽만 쓴다.

⏩ **2027-01-01 — 견주는 조건은 '금속의 자리' 가 아니라 '시료의 Li 와 P 의 양' 이다** (사용자 2027-01-01 09:26 *'둘 다 권고대로'* · `D-2026-12-28-cascade-neutral-recalc-claims-amend4`). 셈에 들어가는 것은 원소의 양뿐이라 자리를 가르지 못한다. 'Li 자리 · P 자리' 는 조성을 만드는 규칙 둘의 이름으로만 쓴다. 확인도 넓혔다 (`db/properties/cascade_neutral_recalc_checks_v2_2027_01_01.json`): 오차를 5,000 번 흔들어도 가르지 못하는 산화물이 1,000 번 때와 똑같고, 오차를 두 배로 잡아도 산소의 몫은 부호가 한 번도 안 바뀐다. 전압 여덟 점과 다른 범함수의 산소 몫은 두 자리 모두에서 봤고 다 양수다. 따로 짠 프로그램과 원자마다 0.01 meV 안에서 같다.

## 4. 고친 문장 (권고대로일 때)

> ⏩ 2026-12-31 18:30 — 사용자 2026-12-31 18:30 KST *'둘 다 권고대로'*. 아래 문장이 논문 2 에 쓰는 문장이다 (`D-2026-12-28-cascade-neutral-recalc-claims`).

공통으로 앞에 적는 말: *Each bulk composition is represented by its equilibrium phase assemblage (Materials Project, 2026-09-28). The reaction driving force is the magnitude of the most negative reaction energy over mixing ratios, per atom of the mixture.*

| 문장 | 영어 | 뜻 |
|---|---|---|
| A | *In all 29 oxide pairs fixed before the calculation, replacing S with O at fixed Li, P, Cl and added-element content reduced the calculated reaction driving force against both Li₀.₅NiO₂ and Li metal. With 5–25 % of the S replaced, the decreases were 2–10 % and 2–19 % of the undoped values, or about 2–4 % for every 5 % of S replaced. The seven pairs examined earlier showed the same direction.* | 산소를 넣으면 두 전극과 반응하려는 정도가 준다. 크기는 황을 얼마나 바꿨느냐를 따라간다 |
| B (방법 · SI) | *Assigning the added element to the P site instead of the Li site also changes the Li₂S and P₂S₅ content of the composition. This change alone, without any added element, reproduces most of the difference between the two assignments, so the difference is not a property of the element.* | 어느 자리로 세느냐는 금속의 성질이 아니라 조성의 균형을 바꾼다 |
| C | *For all 29 pairs, the oxygen contrast kept its sign at each of eight potentials between 2.50 and 4.25 V vs Li/Li⁺ in the calculation open to Li with LiNiO₂ (per atom other than Li). In separate closed-system calculations, r²SCAN gave the same sign at both electrodes for all 25 pairs with complete data.* | 전압을 걸어도, 다른 범함수로도 산소의 방향은 같다 |
| D (SI) | *Counted as whole oxides, 15 of 36 compositions had a smaller driving force than the undoped reference at both electrodes. The count is 5 when all elements are assigned to the Li site and 36 when all are assigned to the P site.* | 산화물 전체의 답은 자리를 어떻게 세느냐에 달렸다 |
| E (SI) | *In an exploratory equilibrium calculation for the electrolyte alone, the potential at which the equilibrium Li content first falls below the nominal value agreed within 2 mV for 32 of 36 pairs. Nine pairs have no finite potential range at the nominal Li content. This boundary is not a measured oxidation onset.* | 산소는 Li 가 처음 빠지는 계산 전압을 거의 안 바꾼다 |

⚠ B 의 '대부분' 은 원자당 값에서 0.6 – 1.5 배 (양극 쪽) · 1.0 – 1.4 배 (Li 금속 쪽) 라는 뜻이다.

## 5. 우리가 한 말 가운데 고치는 것

- 요청서 문장 D 의 *"With Li metal the metal's part outweighs the oxygen's in the other 21"* 은 틀렸다. 금속 자신의 몫이 산소를 넘는 것은 CrO₃ 하나다.
- 12-30 의 덧과 `claude_HE_repro_2026_12_30/README.md` 3 번의 '좋은 쪽은 많아야 +20 (Na 와 알칼리토류 · Al · Sc · Y · 란타넘족)' 은 묽어짐이었다. 금속 자신은 (BaO 하나 빼고) 두 전극 쪽 반응을 줄이지 않는다.
- 같은 README 5 번과 덧의 '1.6 · 0.7 eV 넘게 더 불안정해야 뒤집힌다' 는 산소 없는 결정이 평형 상과 같은 높이일 때의 수다. 무엇이든 '이보다 작으면 안전하다' 로 읽지 않는다.
- 요청서 문장 A 의 *lowers the reaction energy* 는 뜻이 거꾸로 읽힌다. *reduces the magnitude* 로 쓴다.
- 결과 기록과 표의 전압 쪽 값 (2.50 – 4.25 V) 은 Li 를 뺀 원자당이다. '원자당' 은 이름표의 잘못이다.
- 금속 자리 계산 (D-2026-12-29) 의 까닭에 적은 '금속의 몫이 자리에 따라 갈렸다' 는 '조성의 균형 (Li₂S 와 P₂S₅) 이 자리에 따라 갈렸다' 로 읽는다. 그 계산을 할 까닭은 그대로다.

## 6. 논문 2 의 한 줄에 미치는 것

'계면에서 반응하는 양을 정하는 것은 금속의 종류가 아니라, 금속이 앉는 자리가 정하는 조성 (Li₂S 와 P₂S₅ 의 비) 과 산소다' 는 이 대조로 더 단단해졌다. 나쁜 21 건이 다 조성의 균형 탓이고, 금속 자신은 돕지 않기 때문이다. 다만 산소의 몫은 몇 % 이고, 실험의 저항이 몇 배씩 바뀌는 것을 이 셈으로 설명하지 않는다.
