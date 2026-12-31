---
title: "HE 프롬프트 — 도핑한 Li₆PS₅Cl 의 전극 쪽 반응: 산소의 몫과 금속의 몫 — 재계산의 다섯 답 가운데 무엇이 서고, 어떤 말로 쓸 수 있나 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-30
updated: 2026-12-30
tags: [review, cascade, argyrodite, dopant, interface, thermodynamics, codex, agy, prompt, letter]
letter: HE
track: cascade
channel: codex
kind: prompt
status: 회신 둘 반입 (agy 12-31 17:18 · Codex 17:24) · 대조표 claude_HE_reconcile_cascade_neutral_recalc_claims_2026_12_31.md · 사용자 결정 12-31 18:30 (네 칸 모두 권고대로) · 기준 커밋 eb3690640 · 결과를 본 뒤의 요청 (다섯 답은 12-28 · 우리가 두드려 본 것은 12-30) — 본문 sha256 4be708a40767cb0c17d019645292b413c1ad9ce7b4b1ec5f46984614d416f110
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = cascade · 논문 2 (1저자 = 사용자). 대상 = 12-28 재계산의 결과 `db/properties/cascade_neutral_recalc_result_2026_12_28.json` (카드 · 규칙은 결과 전에 봉인) 와 12-29 · 12-30 의 덧. 우리가 따로 다시 센 것 = `kb/reviews/claude_HE_repro_2026_12_30/README.md`.
> 근거 논문 = `db/properties/cascade_neutral_recalc_estimand_2026_12_28.json`
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_HE_reply_cascade_neutral_recalc_claims_2026_12_xx.md` · `agy_HE_reply_cascade_neutral_recalc_claims_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_HE_reconcile_cascade_neutral_recalc_claims_2026_12_xx.md` · 엇갈린 칸은 사용자에게 묻는다. 둘째 답의 문장을 고칠지는 두 회신을 정리한 뒤 사용자가 정한다. 새 계산은 이 회신과 HB 를 함께 보고 여쭌다.

---

**[Doped Li₆PS₅Cl · what the oxygen and the metal do at the electrodes · HE] Five computed answers. Which of them hold, and in which words?**

We are sending this same text to two independent reviewers. If the other reviewer's reply is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

We compared 91 dopants of Li₆PS₅Cl by their equilibrium reaction energy with a half-charged cathode and with Li metal. In our old table 19 of the 91 compositions were not charge-balanced. On 28 December we rebuilt all of them with one formula, fixed the rules first, and got five answers. Before writing to you we tried to break them ourselves (section 3) and found that **answer 2 is not about the metal**. Please check three things: that the answers follow from the raw values, that the words say what was computed, and that nobody has published them before.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `eb3690640`**.
- **Read:** the rules fixed before the results, `db/properties/cascade_neutral_recalc_estimand_2026_12_28.json` (Korean) · the results, `db/properties/cascade_neutral_recalc_result_2026_12_28.json` · the tables, `db/properties/cascade_neutral_recalc_2026_12_28_oxides.csv` and `db/properties/cascade_neutral_recalc_2026_12_28_designs.csv` · raw values, `db/raw/cascade_neutral_recalc_2026_12_28` · the program, `tools/cascade/neutral_recalc.py` · our second look, `kb/reviews/claude_HE_repro_2026_12_30`.
- **Repeat it** (CPU, seconds): `python3 tools/cascade/neutral_recalc.py read --values db/raw/cascade_neutral_recalc_2026_12_28/values.json --json out.json` · `python3 kb/reviews/claude_HE_repro_2026_12_30/own.py . own.json` · `python3 kb/reviews/claude_HE_repro_2026_12_30/metal_part.py . part.json`

## 1. What was computed

- **Cell.** Li₂₄P₄S₂₀Cl₄ (four formula units). n metal atoms of formal charge q replace Li or P, k oxygen atoms replace S, and Li is set so that the charges add up to zero.
- **No crystal is built.** A composition enters as the mixture of its equilibrium phases (Materials Project, version 2026-09-28, GGA/GGA+U with the MP2020 corrections). "Site" is bookkeeping: it says which host atom was removed.
- **Reaction energy.** The most negative value per atom over all mixing ratios, with Li₀.₅NiO₂ (cathode side) or Li metal. At eight voltages from 2.50 to 4.25 V the same quantity with LiNiO₂, open to Li.
- **Four cells per oxide** (36 oxides): the oxide, the same metal without oxygen, the same oxygen without the metal, and the metal on the other site. Oxygen's share = E(oxide) − E(same metal, no oxygen). Positive means that oxygen lowers the reaction.
- **A sign counts** only if at least 95 % of 200 draws keep it when every phase energy is shaken by 24 meV/atom.
- Seven oxides whose answer could already be seen in the old table are left out of the counts of answers 1, 3, 4 and 5. That leaves 29.

## 2. The five answers

| | Question fixed before | Count | Size (min / median / max, meV/atom) |
|---|---|---|---|
| 1 | Does oxygen lower the reaction on both sides? | 29 of 29 | cathode 11 / 44 / 63 · Li metal 13 / 51 / 101 |
| 2 | Does a cell with the metal counted on P react less than one with it counted on Li? | 36 of 36 | cathode 34 / 66 / 104 · Li metal 108 / 217 / 254 |
| 3 | Is oxygen's sign the same from 2.50 to 4.25 V? | 29 of 29 | 14 / 19 / 30 per O |
| 4 | Is it the same with r²SCAN energies, which carry no MP2020 corrections? | 25 of 25 | 0.7 – 1.4 times the values above; no data for CoO, Fe₂O₃, Nb₂O₅, Sb₂O₅ |
| 5 | Is oxygen's share the one that oxygen has without the metal (within 25 %)? | 20 of 29 | outside: Al₂O₃, B₂O₃, Cr₂O₃, CrO₃, Fe₂O₃, In₂O₃, MgO, Sc₂O₃, WO₃ |

The counts are not independent confirmations, because the oxides share the phases into which O and P go. When we shuffle the formation energies among the compounds, the sentence of answer 1 still appears in 11 – 26 % of the trials and that of answer 2 in 25 – 31 %. In the electrolyte alone the oxygen goes to Li₃PO₄ in 32 of 36 cells.

**Added on 29 December, after the results (not a verdict).** The voltage at which the electrolyte alone starts to lose Li does not move with oxygen in 32 of 36 pairs (2.14 V for the host). The metal moves it: lower in 19, higher in 6, unchanged in 11.

## 3. What we found when we tried to break them (30 December, after the results)

Separate code, written from the definitions, gives the same five counts (without the shaking rule).

**a. Answer 2 is one fact seen 36 times.** For every metal the two cells differ by the same exchange: n P against 5n Li, which is n/2 P₂S₅ against 5n/2 Li₂S. Making that exchange with no metal at all gives 0.63 – 1.04 of the site share on the cathode side (median 0.90) and 0.95 – 1.15 on the Li side (median 1.01). So the cell weighed for the P site reacts less because it holds less P₂S₅ and more Li₂S.

**b. The metal's own part is something else.** At equal Li₂S and P₂S₅ it is −39 to +21 meV/atom on the cathode side and −183 to +20 on the Li side (negative = more reaction). The worst on the Li side are Sb, V, Nb and Ta. Where the metal helps there (Na, the alkaline earths and, counted on the Li site, also Al, Sc, Y and the lanthanides), it is worth at most 20.

**c. The whole oxide is not oxygen's share.** Metal and oxygen together react less than the undoped host in 33 of 36 cells with the cathode, but only in 15 of 36 with Li metal.

**d. A doped crystal is not a mixture of phases.** Whatever it lies above that mixture is added to the driving force. Oxygen's share changes sign only if the crystal with oxygen lies higher than the one without it by 1.6 eV per O (cathode side, the smallest of 29) or 0.7 eV per O (Li metal, Al₂O₃; median 1.5). The one calculation we found goes the other way: Xu et al. put Li₆PS₅Cl 0.0761 and Li₆PS₄OCl 0.0634 eV/atom above their phases, so the crystal with oxygen lies 0.17 eV per O lower. We know no such number for a crystal with a metal and oxygen.

**e. The sign does not depend on how we measure.** Answers 1 and 2 keep it per electrolyte atom with the electrode in excess, with LiNiO₂, LiCoO₂ and Li₀.₅CoO₂, and with a half or a quarter of the dopant.

**f. The effect is small.** Oxygen's share is 2 – 10 % of the undoped reaction energy on the cathode side and 2 – 19 % on the Li side.

## 4. Literature we compare with

| Paper | What it says | Against ours |
|---|---|---|
| Xu 2022, Energy Environ. Mater. 5, 852 (we read arXiv 2010.08805) | Oxygen only. The computed first loss of Li is at 2.02 V with and without oxygen (their Tables S2, S3). The measured onset rises from 2.22 to 3.1 V, and they conclude that oxygen raises the oxidation potential | Computed onset agrees, measured onset and conclusion do not |
| `banik2022_substitutions_oxidative_stability_argyrodite` | The measured onset stays where it is when Si or Ge replaces P, or I replaces Cl | Agrees |
| `han2026_low_cost_oxysulfide_argyrodite_li2o_li3po4_composite_moisture_ncm811` | The onset rises from 2.61 to 2.65 and 2.81 V in a composite with Li₃PO₄ | Disagrees with "unchanged" |
| Yang 2026, Adv. Sci., 10.1002/advs.76563 (abstract only) | Oxygen only, against Li metal, by machine-learned dynamics. Too much oxygen lowers the thermodynamic stability of the interphase | May disagree with answer 1 on the Li side |
| `wang2025_electronic_localization_yo_argyrodite`, `jang2023_zno_cosubstitution_argyrodite`, `yang2025_lao_dualdoping_argyrodite_lacl3`, `xu2026_ndo_codoping_argyrodite` | A metal and oxygen together (Y, Zn, La, Nd) | No sample with only one of the two |

We have not read Sun 2021 (10.1021/acsami.1c14573) and Hwang 2024 (10.1021/acsnano.4c06345), which computed oxygen without a metal. In our library and in a search of 2024 – 2026 we found no paper that separates the oxygen's part of the reaction from the metal's.

## 5. The sentences we would like to use

- **A.** At equilibrium, replacing part of the sulfur by oxygen lowers the reaction energy of Li₆PS₅Cl with Li₀.₅NiO₂ and with Li metal, whichever of the 35 metals is present (36 oxides), by 2 – 10 % and 2 – 19 % of the undoped value.
- **B** (instead of answer 2). Cells weighed as P-site substitution react less than cells weighed as Li-site substitution. The difference comes mostly from their lower P₂S₅ and higher Li₂S content, not from the metal.
- **C.** Oxygen's sign is the same from 2.50 to 4.25 V and, for the 25 of 29 oxides with data, with r²SCAN.
- **D.** Taken as whole dopants, 15 of the 36 oxides lower the reaction on both sides. With Li metal the metal's part outweighs the oxygen's in the other 21.
- **E.** Oxygen does not move the voltage at which oxidation starts in 32 of 36 pairs.

We do not write that a dopant stabilises or passivates the interface, that a metal sits on the P or the Li site, anything about conductivity, a best dopant, or our reaction energies next to literature values.

## 6. Questions

- **Q1 (values).** Do the five answers follow from the raw values and the rules? Please recompute at least one oxide by your own route.
- **Q2 (main).** Is 3a right, and is sentence B the right replacement for answer 2, or should answer 2 be withdrawn?
- **Q3 (what a mixture can say).** The mixture already holds the oxygen as Li₃PO₄, so part of "less reaction" is phosphorus that was locked up beforehand. Does sentence A say something true about a doped crystal? Is 3d enough, or do we need DFT cells, and which are the fewest that would settle it?
- **Q4 (functional).** MP2020 corrects oxides and sulfides separately, and answer 1 is the difference of the two. Do r²SCAN and the 24 meV/atom shaking rule out that the share comes from the corrections?
- **Q5 (whole dopants).** The count of 15 in sentence D depends on the site that our own table gave each metal (all 36 when every metal is counted on P, 5 when every metal is counted on Li). Can D be written at all?
- **Q6 (onset).** Xu 2022 and Han 2026 measured an onset that rises with oxygen. What must we add to sentence E, or should we drop it?
- **Q7 (novelty).** Is there a paper that already separates the two parts, or that computed the interface of a metal-and-oxygen argyrodite with and without the oxygen? Please search 2024 – 2026 first and say what you saw in full.
- **Q8.** Which single further calculation would strengthen these answers most?
- **Q9.** Anything else at P0 or P1.

## 7. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for using sentences A – E (one verdict for each).
- Then findings P0–P2, each with the place, the concrete case that goes wrong and the smallest fix. Mark what you reproduced and what you only read, and for claims about papers say whether you saw the original page.
- Then short answers to Q1–Q9.
- Evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`).
- Do not run DFT or a machine-learned potential, do not submit any job, do not modify the repository.

## 8. Not in scope

Which site a metal really takes (reviewed separately, letter HB), conductivity, moisture, reaction rates, the ranking of the 91 dopants, and the closed B and Nd records.
