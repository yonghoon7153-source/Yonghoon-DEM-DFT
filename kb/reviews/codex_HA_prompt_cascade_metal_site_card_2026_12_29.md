---
title: "HA 프롬프트 — 도펀트 금속의 자리 카드 (P 자리 대 Li 자리 · 도핑한 셀의 DFT) — 재는 양이 맞나 · 판정선이 그 말을 받쳐 주나 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-29
updated: 2026-12-29
tags: [review, cascade, argyrodite, dopant-site, dft, uma, estimand-card, codex, agy, prompt, letter]
letter: HA
track: cascade
channel: codex
kind: prompt
status: 두 곳에 보냄 12-29 (둘째 판 · 개정 1 의 첫 안을 7 절에 더한 것 · 기준 커밋 e02f324d3) · 두 회신 다 12-29 (둘 다 NO-GO · agy 는 ⚑보조) · 대조표 kb/reviews/claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md · 다시 쓴 개정 1 을 사용자가 확인 (12-29 19:28) — 본문 sha256 6a91615bcf1f53ea1a7e62f69dc7afce489dc4f6fb4051cf7477450a59342ade
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = cascade · 논문 2 (1저자 = 사용자). 대상 = 카드 `db/properties/cascade_metal_site_dft_estimand_2026_12_29.json` (결정 `D-2026-12-29-cascade-metal-site-dft` · active — 12-29 08:55 사용자 승인).
> 근거 논문 = `db/properties/cascade_metal_site_dft_estimand_2026_12_29.json`
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_HA_reply_cascade_metal_site_card_2026_12_xx.md` · `agy_HA_reply_cascade_metal_site_card_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_HA_reconcile_cascade_metal_site_card_2026_12_xx.md` · 엇갈린 칸은 사용자에게 묻는다. 계산은 승인받았고 (12-29 08:55) 아직 시작하지 않았다 · 회신의 지적은 결과가 나오기 전에 반영한다. 첫 판을 이미 보냈으면 7 절만 같은 창에 덧붙인다.

---

**[Doped Li₆PS₅Cl · where the dopant metal sits · HA] Before any doped cell is computed: is this the right quantity, and do the decision lines say what they claim?**

We are sending this same text to two independent reviewers. If the other reviewer's reply is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

In our dopant study the metal's effect on interface reactions changes sign with its site: a composition with the metal on the P site reacts less, one with the metal on the Li site reacts more. That study counted compositions only, so it cannot say where the metal sits. We wrote a card that fixes, in advance, how DFT on doped cells will decide this, the stop rules and the sentences we may write. **No energy has been computed for any cell in this question: no UMA (machine-learned potential) run and no DFT.** The calculation is approved but has not started. We have written the start arrangements, rehearsed the arrangement search on other cells and drafted one amendment, given in full in section 7. Please tell us whether the quantity is right, whether the decision lines follow from it, and what must change before we start.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `e02f324d3`** (later commits do not change what this letter relies on).
- **Read:** the card `db/properties/cascade_metal_site_dft_estimand_2026_12_29.json` (Korean; §2 quantity and corrections, §3 is it well defined, §3b settings, §4 checks, §4b decision lines, §5a/§5b sentences, `근거_논문` the papers) · the host cell `db/structures/comp1_V0_k444.xyz` · our reference energies `db/properties/b2o3_site_dft_stage2_read_2026_12_22.json` · our earlier site comparisons `db/properties/b2o3_site_dft_closed_2026_12_24.json`, `db/properties/nd_q123_closed_2026_11_03.json` · our notes on each cited paper in `litdb/papers/<name>.md`.

## 1. The card in brief

**Reaction.** [M on Li] + 4 Li₂S → [M on P] + Li₃PS₄, one metal in a cell of four formula units, Li count set by charge balance (for M³⁺: Li₂₁P₄MS₂₀Cl₄ and Li₂₆P₃MS₂₀Cl₄). D > 0 means the Li site is lower.

**From 0 K to synthesis temperature (723 and 823 K).** D_T = D(PBE, 0 K) + harmonic vibrations (UMA) + Li and metal arrangements (counted) + the high-temperature form of Li₃PS₄ (estimated, −0.07 eV at 823 K).

**Gauge.** We compute Li₃PS₄ + 2 Li₂S → Li₇PS₆ with the same settings and compare its energy plus vibrations with Kam 2023 (*Chem. Mater.* 35, 9111; r²SCAN, phonons, cluster expansion; values read from the figures). D* = D_T + 2 × (Kam − ours), because D consumes four Li₂S and the gauge reaction two. Adding the reactions gives [M on Li] + 2 Li₇PS₆ → [M on P] + 3 Li₃PS₄, with six PS₄ units and eight other sulfurs on each side.

**Decision lines (eV per metal).** ε = how far Li₆PS₅Cl lies below Li₃PS₄ + Li₂S + LiCl at that temperature; g = how far Li₇PS₆ lies below Li₃PS₄ + 2 Li₂S (0.06 at 723 K, 0.11 at 823 K, from Kam). The host does not split into Li₇PS₆ + Li₃PS₄ + LiCl, so ε ≥ g/2. W is our band, 0.30 to start; E is the larger of 0.25 and our own ε + 0.05. The second line could go down to W − 2g with these phases; we keep it at W because Cl-rich and Cl-poor argyrodites are not in the set.

| Line | Sentence we may write | First value |
|---|---|---|
| D* ≥ W + E | Li site lower, whichever formula was weighed in | +0.55 |
| W ≤ D* < W + E | Li site lower in a sample weighed as a Li-site formula | +0.30 |
| between | cannot decide | |
| −(W + 4E) < D* ≤ −(W + 2g) | P site lower in a sample weighed as a P-site formula | −0.42 (723 K), −0.53 (823 K) |
| D* ≤ −(W + 4E) | P site lower, whichever formula was weighed in | −1.30 |

Only what holds at both temperatures is written.

**Order of work.** Gauge first, then two metals whose site is known from experiment (Zn on Li, Ge on P); stop if either misbehaves. Then the two ends of the trivalent series, Al and La. If both land on the same line we stop and ask the user; if not, Ga, In and Y follow. Cap 150 GPU-hours on one A6000; our estimate is 30 + 24 + 32 + 20.

## 2. Facts that make this hard

1. **The literature does not settle it.** In all 24 experimental papers in our library that name the site of a metal in an argyrodite, the named site is the one written in the formula they weighed. Only one (Härtel 2024, Zn) also refined the P site. We found no published calculation that puts one metal on both sites and compares them with a balanced reaction: three (In, Y, Mg) compare cells of different composition without matching charge or atom count, and Muy 2025 (Li₇PS₆) places 3+ and 4+ metals on P only.
2. **PBE may be off by a constant that no metal-to-metal comparison shows.** Materials Project (PBE) gives +0.46 eV for the gauge reaction, about +0.29 after correcting the Li₇PS₆ structure; Kam's r²SCAN gives about +0.17 for the same β-Li₃PS₄ structure. Twice that difference enters D.
3. **The arrangement term is uncertain.** We count configurations so that the count reproduces Kam's −0.28 eV per Li₇PS₆ at 823 K. There are two ways to do that (spread the extra Li over many sites and lower the entropy of the rest, or give every Li the same share). For M³⁺ they span −0.01 to +0.37 eV; we use the middle, +0.15.
4. **We expect many metals to land on "cannot decide".** Our own forecast is La on the second line or undecided, Y and In undecided, Al and Ga undecided or on the fourth line. The order among the trivalent metals does not depend on the common terms and can be written in any case.

## 3. Questions

- **Q1 (the quantity — the main question).** Is D*, read against these lines, the right way to say which site is lower at synthesis temperature? Would you ask a different question of the same cells?
- **Q2 (the gauge).** Is the correction 2 × (Kam − ours) sound? Does anything get counted twice, given that the arrangement term is already fitted to the same paper?
- **Q3 (the lines).** Please re-derive them. Does any known phase or solid solution (Cl-rich or Cl-poor argyrodite, a ternary Li–M–S or M–P–S phase) make one of the five sentences false inside its line?
- **Q4 (arrangements).** Is ±0.20 eV honest for the counted term? Is there a better estimate at the same cost, for example from the energies of the relaxed random starts?
- **Q5 (controls).** Zn and Ge were measured in other hosts (Cl-rich, Br, I). Do they test anything here? Which control would be stronger?
- **Q6 (cell).** One metal per four formula units, S and Cl ordered. Are the UMA check at 416 atoms and the S/Cl swap check enough?
- **Q7 (stopping).** Is it right to stop after Al and La if both give the same line?
- **Q8 (papers).** Do the papers in `근거_논문` say what we claim? Which contrary paper is missing? For Kam 2023 we read the arXiv text and figures; for Kraft 2018 only abstracts and citations.
- **Q9 (amendment 1, section 7).** Is each change right? In particular: does the agreement of two blocks, with the remaining gap folded into W, say enough about the search? Is the test in E a fair way to say that both cell sizes hold the same arrangement?
- **Q10.** Anything else at P0 or P1.

## 4. What we checked (cloud container, 2026-12-29)

Every cell is neutral and every reaction above balances. The lines were tested by solving the allowed range of chemical potentials as a small linear programme for several ε and g: no line gave a false sentence when the error stayed inside W. These checks compute no new energy.

## 5. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for starting the calculation (if conditional, on which changes).
- Then findings P0–P2, each with the card or amendment section, the concrete case that goes wrong and the smallest fix. Mark what you reproduced and what you only read, and for claims about papers say whether you saw the original page.
- Then short answers to Q1–Q10.
- Evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`).
- Do not run UMA or DFT, do not submit any job, do not modify the repository.

## 6. Not in scope

Whether the metal dissolves at all, oxygen next to the metal, conductivity, moisture, interface reactions, metals that change valence, and the closed B and Nd records.

## 7. Amendment 1 (proposed on 2026-12-29, before any result)

While building the tools we rehearsed the arrangement search with an open potential (CHGNet). We used the undoped host, our gauge cell Li₇PS₆ and two cells with Mg, a 2+ metal outside our list; none of the doped cells in question was run. The rehearsal showed that three of the card's own checks (①, ⑧ and ⑨) would fail or mislead. We propose the changes below. They are not in the ledger yet and this section is the complete text. We looked only at how repeatable the search was. We did not form the energy difference between the two Mg sites, and none of these energies enters the result.

**A. Vibrations.** The card drops the three rigid-translation modes of every cell. The reactions compare cells holding different numbers of formula units (0.75 dropped modes per Li₇PS₆, 0.09 per Li₂S), so this does not cancel: D* would come out about 0.05 to 0.11 eV too low, toward the P site. We fill the three modes with the average of the others (free energy × 3N/(3N−3)) and list the unfilled value next to it. Every mode below 0.5 THz, real or imaginary, is counted as 0.5 THz, so that a mode crossing zero does not make the free energy jump.

**B. Arrangement search.** The card relaxes 24 start arrangements per site and anneals the four lowest at 500 K. In Li₇PS₆ and in both Mg cells only one of the 24 relaxed starts reached the lowest value; the next was 0.05 to 0.13 eV higher. At equal cost the anneals ended on average 0.09 eV above chains of single moves (Mg on P, four starts). We therefore keep the relaxations and replace the anneals:
- The starts form blocks of 12. Blocks never share a structure.
- In each block the six lowest relaxed starts each begin a chain of 60 moves. One Li goes to any free tetrahedral hole, chosen evenly, the cell relaxes, and a Metropolis rule that cools from 800 to 200 K accepts or rejects the step.
- Three more generations of six chains follow, cooled from 500 to 200 K. They restart from the two lowest distinct structures their own block has found.
- Both sites always get the same number of starts and chains.
- The undoped host is searched in the same way. The card takes its arrangement from our structure file, and that arrangement was 0.68 eV per 52-atom cell above the lowest one found. The host's energy sets ε, and with it E and W.

**C. Check ①.** The card asks that the lowest value appear more than twice within 0.02 eV, and that the last third of the starts lower it by no more than 0.05 eV. The new test replaces both. It asks that two different blocks reach the same lowest value within 0.10 eV (doped cells) or 0.20 eV per cell, which is 0.05 eV per formula unit (Li₇PS₆ and the host). If they do not, 12 more starts are added for both sites, up to 48. What still remains goes into W: the 0.20 eV share for arrangements is replaced by √(gap_P² + gap_Li²) when that is larger, and W > 0.50 stops the work. For Li₇PS₆ and the host a gap that remains after 48 starts also stops the work. In the rehearsal the two blocks of the host agreed within 0.01 eV after three generations. For Mg on P they were still 0.12 eV apart after two, and we did not run that cell further. Agreement alone is not proof: with an earlier variant that preferred nearby holes, two blocks agreed within 0.02 eV on a value 0.18 eV above the lowest we know. We will therefore write "the lowest arrangement found", never "the ground state".

**D. Check ⑨ (S/Cl swap).** The swapped cells get the same starts and the same chains as the unswapped ones, so that an incomplete search does not leak into W.

**E. Check ⑧ (cell size, 416 atoms).** The card joins one doped cell to seven host cells. With the Li arrangement of our structure file in those seven cells, 71 of about 195 Li ions moved by more than 1 Å and the energy fell by 3.2 eV, so the difference said nothing about size. New recipe:
- Put the metal into the lowest host arrangement and change only Li next to it (12 candidates per site). On P, the extra Li go into free holes within 4.5 Å. On Li, the charge is balanced by removing Li among the six nearest.
- Relax the 12 in the small cell. Surround the lowest with seven host cells of the same arrangement and relax the 416-atom cell.
- Accept it only if no atom moved by more than 1.0 Å, and if the metal's own eighth of the large cell, cut out and relaxed again as a small cell, returns to the small-cell energy within 0.02 eV. Otherwise take the next candidate, up to three.
- If none passes we write that the size effect was not measured, add nothing, and W keeps its 0.10 eV share.

In the rehearsal the first Li-site candidate passed (0.59 Å, 0.007 eV). On the P site the first candidate failed (1.81 Å, 0.20 eV) and the second passed (0.995 Å, just inside the limit, and 0.000 eV).

**F. Start time.** The job no longer waits for an unrelated CPU job on the same machine.

The reaction, the five lines, the other parts of W, the metals and their order, the DFT settings, the gauge, the caps and the stop rules stay as in the card. The longer search adds about 15 GPU-hours to the estimate in section 1, inside the same cap. The user confirms this amendment separately, and nothing starts before that.
