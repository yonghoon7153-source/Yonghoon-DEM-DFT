---
title: "GX 프롬프트 — 우주 HTCS 1호 카드 개정 2 재확인 (라벨 논문 다섯을 읽은 뒤 라벨 표 · 질문을 좁힌 문구 · 시험을 여나 닫나) — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-22
updated: 2026-12-22
tags: [review, space-battery, htcs, screening, solubility, uma, estimand-card, codex, agy, prompt, letter]
letter: GX
track: space-battery
channel: codex
kind: prompt
status: 보냄 12-22 · Codex 회신 수령 12-22 (조건부 GO · kb/reviews/codex_GX_reply_space_htcs_card_rev2_2026_12_22.md) · agy 회신 수령 12-22 (⚑보조 · NO-GO · kb/reviews/agy_GX_reply_space_htcs_card_rev2_2026_12_22.md) · 대조표 kb/reviews/claude_GX_reconcile_space_htcs_card_rev2_2026_12_22.md — 본문 sha256 1117bd8207ab19774be7e6743d4754d61863950a1326fbe66802670851847654 · 리뷰 대상 3b889b39f
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = 우주배터리 · HTCS 하위 가지 (1저자 = 사용자). 대상 = 카드 `db/properties/space_htcs_estimand_2026_12_22.json` 개정 2 (결정 `D-2026-12-22-space-htcs-solubility-map` · proposed · 에너지 계산 0 건).
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문 · 앞 대조표는 붙이지 않는다.
> 회신은 `codex_GX_reply_space_htcs_card_rev2_2026_12_xx.md` · `agy_GX_reply_space_htcs_card_rev2_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_GX_reconcile_space_htcs_card_rev2_2026_12_xx.md` · 엇갈린 칸은 사용자에게 묻는다. 앞 편지 = GW (`kb/reviews/codex_GW_prompt_space_htcs_card_2026_12_22.md`).

---

**[Space battery · HTCS 1 · GX] Short re-check of the revised card: new experimental labels after reading the source papers, a narrowed question, and whether the known-dopant test should be run at all**

We are sending this same text to two independent reviewers. You may open your own earlier GW reply in `kb/reviews/`. Please do not open the other reviewer's GW reply or our `claude_GW_reconcile…` table.

## 0. What we are asking

You reviewed the first draft of this card (letter GW) and answered NO-GO. The accepted changes went into revision 1. Revision 2 adds what the source papers say about the known dopants. **Still nothing has been computed: no UMA, no DFT, no new Materials Project query.** We need a short, focused answer: are the new labels fair, is the narrowed question worded correctly, and do we run the known-dopant test or close the card here? End with **GO / conditional GO / NO-GO for ratifying the card**.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `3b889b39f`** (later commits only add this letter and index records).
- **Read:** the card `db/properties/space_htcs_estimand_2026_12_22.json` (Korean) — §1, §1a, §2-3, §2-4, §4, §5a, §5b, §8, §10 and the `machine` block · the tool `tools/space/htcs_designs.py` (`check`, `--selftest`) · our paper notes `litdb/papers/<file>` named in the `machine` block (the tool checks each quote literally against these notes), with cropped pages under `litdb/figures/<same name>/`.

## 1. The card in five lines (after revision 1)

1. 76 (element, oxidation state) rows and 122 cells of 52 atoms; one M per cell (0.25 per formula unit) in one S/Cl-ordered Li₆PS₅Cl.
2. Quantity ⑧: energy of putting M into the cell relative to the lowest mixture of competing phases, minus the same term for the undoped cell. One potential (UMA) for everything. Order and grade only, never eV. The verdict uses the 0 K column; mixing models only add a flag.
3. Stage 2 is a **stop-only test** on known dopants (G4): at most 3 inverted soluble/hardly-soluble pairs, every same-charge pair in order, every pair whose atomic-number order opposes the label in order — for the two-batch mean and for each batch alone. If it fails, no map is made and the card closes.
4. Two simple rulers that know nothing about structure or energy (q × Z, and a site-charge-plus-Z rule) also pass this test. So a pass only opens the map; it proves nothing about UMA, and the card says so.
5. Stage 3 maps the other cells; at most a few picks per oxidation-state group; no overall winner.

## 2. The label rule (unchanged) and the new table

Rule, fixed before the papers were read: for each (element, charge), take the largest metal content per formula unit reported as single phase (x_s) and the smallest at which a second phase is reported (x_2), over **all** reports. x_s > 0.10 → *soluble*; x_2 < 0.10 → *hardly soluble*; both or neither → *undecided* (not used in the test). The tool derives the class from the two numbers.

| Dopant | x_s | x_2 | Class | Source | Only this metal added to Li₆PS₅Cl? | Second phase (contains the metal?) |
|---|---|---|---|---|---|---|
| Ag⁺ | 0.6 | – | soluble | Choi 2025, 10.1038/s41467-025-61074-9 | yes | none up to 0.6 |
| Mg²⁺ (weak) | 0.125 | 0.25 | soluble | Muy 2025, 10.1021/acs.chemmater.4c01049 | no, Cl changes too (1.375 at 0.125) | MgS (yes) |
| Si⁴⁺ | 0.20 | 0.20 | soluble | Jung 2026, 10.1002/adfm.78249 (P site) · Zhang 2020, 10.1016/j.jpowsour.2019.227601 (Li site fails at 0.20) | no (2 O per Si) | Li₃PO₄ + LiCl at 0.30 on P (no); unidentified on Li |
| Al³⁺ | 0.15 | 0.20 | soluble (now read) | Choi 2022, 10.3390/nano12244355, Fig. 2 · Adeli 2021, 10.1021/acs.chemmater.0c03090 | yes | unidentified; Li₃PS₄ (no) |
| **Ca²⁺** | 0.15 | 0.20 | **soluble (was record-only)** | Adeli 2021 | yes | CaP₄O₁₁ + Li₃PS₄ (yes) |
| Y³⁺ | 0.05 | 0.08 | hardly soluble | Wang 2025, 10.1002/anie.202501411 | no (O) | Li₂S + LiYS₂ (yes) |
| La³⁺ | 0.04 | 0.05 | hardly soluble | Yang 2025, 10.1016/j.electacta.2025.146619 | no (O, Cl 1.5) | unidentified |
| Nd³⁺ (weak) | – | 0.05 | hardly soluble | Xu 2026, 10.1016/j.nanoen.2026.112246 | no (O, Cl 1.7) | LiCl (no) |
| Sb⁵⁺ (weak) | 0.02 | 0.028 | hardly soluble | Ma 2024, 10.1039/d4ta03873h | no (Sn, I) | Sb₂S₃ + SbSI (yes) |
| Ta⁵⁺ | 0.06 | 0.08 | hardly soluble | Wu 2026, 10.1002/anie.202523225 | only Ta, but a Cl 0.75 + Br 0.75 host | LiCl + unidentified |
| **Ga³⁺** | 0.15 | 0.08 | **undecided (was hardly soluble)** | Adeli 2021 (Ga only) against 10.34133/energymatadv.0227 (GaF₃, Cl-rich) | both kinds exist | Li₂S + LiCl at 0.08; LiGaS₂ above 0.15 |
| Zn²⁺ | 0.20 | 0.075 | undecided | Shanbhag 2026, 10.1021/acs.chemmater.6c01878 (Zn only) against Jang 2023, 10.1016/j.jallcom.2023.170273 (ZnO) | both kinds exist | LiCl at 0.075 |
| In³⁺ | 0.08 | 0.10 | undecided | Li 2024, 10.1002/aenm.202402929 | no (F, Cl 1.3) | LiInS₂ + LiCl |

Recorded only: Cu⁺, Ge⁴⁺. Not used: W, Sn, Zr ("not feasible" in one sentence, no composition), B (text ambiguous).

Two readings decide a label, so please look at them:

- **Ca.** The authors write "y = 0.15 is the limit of solid solubility", but samples up to 0.15 carry trace phases (below 1.5 wt %), and the undoped sample shows Li₃PS₄ markers too (their Fig. S1).
- **Ga.** One paragraph (p. 5) says both "only small fractions of the dopant could be incorporated (y = 0.1)" and "Attempts to synthesize phase pure Li₆₋₃ᵧMᵧPS₅Cl (M = Al and Ga) at y > 0.15 were unsuccessful". A pattern is shown for 0.10 only; the caption of Table S7 says impurity peaks appear for y > 0.15. We read 0.15, which gives *undecided*. Reading 0.10 gives *hardly soluble*.

Test strength under each choice (exact enumeration, all label orders equally likely):

| Choice | Soluble / hardly | Inverted pairs allowed | Same-charge pairs | Z-opposed pairs | Chance to pass all three |
|---|---|---|---|---|---|
| **Card (revision 2)** | 5 / 5 | 3 of 25 | 3 (Al < Y, La, Nd) | 1 (Ag < Y) | 49/2400 = 0.020 |
| Ga read as 0.10 | 5 / 6 | 3 of 30 | 4 | 2 | 0.010 |
| Ca trace phases not accepted (undecided) | 4 / 5 | 2 of 20 | 3 | 1 | 0.025 |
| Priority to "only this metal in Li₆PS₅Cl" (Zn, Ga soluble; Si undecided) | 6 / 5 | 3 of 30 | 6 | 1 | 0.010 |
| Count a second phase only if it contains the metal (La, Nd, Ta undecided) | 5 / 2 | 1 of 10 | 1 | 1 | 0.086 (below our minimum, no test) |
| Without the three weak labels (reported next to the verdict, not used) | 4 / 3 | 1 of 12 | 2 | 1 | 0.050 |

Minimum fixed earlier: ≥ 3 soluble, ≥ 4 hardly soluble, ≥ 3 same-charge pairs, chance ≤ 0.05. The same-charge count sits exactly at the minimum.

## 3. The pre-set branch that fired

Revision 1 said: if, after reading the five papers, none of the hardly-soluble controls is a case of "only this metal was added to Li₆PS₅Cl and it did not go in", the question must be narrowed from "does it enter the lattice?" to "was it reported single-phase under that paper's conditions?", with the title and allowed sentences narrowed too, and the test rules left alone. None was found, so it fired. What changed: title, §1, a new line on what the grade names mean, §1a, §5a, §5b and the decision title. Rules, thresholds, grade formula and gates did not change.

The reason it matters: O- or F-co-doped **and** metal-only reports exist for two metals, Zn and Ga, and **both change class** between the two kinds (single phase to 0.20 and 0.15 alone; second phase from 0.075 and 0.08 when co-doped). In samples with Cl raised to 1.25, Ca already gives a notable second phase at 0.15 and Al shows Li₃PS₄ markers at 0.10 (Adeli 2021, p. 4 and Fig. S6). So the five hardly-soluble labels, all from co-doped, Cl-rich or mixed-halide samples, cannot separate the metal from the co-dopant or the host.

We also found two milling-only papers (no heat treatment). At the same Y content (0.02) one says Y stays outside the lattice (Hikima 2020, 10.1039/d0ra02545c) and the other says it is incorporated (Toan 2024, 10.1039/d4ra02621g). We do not use them for labels; adding them would change none.

## 4. Questions

- **Q1 (labels).** Are x_s and x_2 read fairly for Ca, Al, Ga, Zn and Si? For Ca and Ga, which reading would you take, and why?
- **Q2 (rule).** Keep pooling all reports (contradiction → undecided), or give priority to reports where only this metal was added to Li₆PS₅Cl? We recommend keeping the rule: changing it now would be a change after seeing the labels, and priority would split the two groups by *kind of report* (soluble = metal only, hardly soluble = co-doped).
- **Q3 (run or close — the main question).** Given §3 and the simple rulers in §1, is stage 2 still worth running as a stop-only test under the narrowed question, or should the card close now as "a test cannot be built from the published labels"? We lean to running it, because it can only stop us and all minimum conditions are met. If you say close, name the smallest set of new experimental labels that would make the test worth running.
- **Q4 (wording).** Are §1, "what the grade names mean", §1a, §5a and §5b consistent with each other and no stronger than the evidence? Do the short grade names ("soluble side", "hardly soluble side") themselves mislead, and if so what would you call them?
- **Q5 (milling-only papers).** Is it right to leave them out of the labels and say so?
- **Q6 (knock-on effects).** Ca is now a control, so the timing test uses Cu instead. Ga left the controls and is again a possible pick, like Zn. The co-doped record-only cells (Si + 2 O, Zn + O, In + 3 F, Ga + 3 F) are now read next to the metal-only Zn and Ga cells, for the record only. Did any of this break a rule, a count or a gate?
- **Q7 (missing papers).** Is there a paper we must read before the first energy: only the metal added to Li₆PS₅Cl, heat-treated, charge 3 or 4, second phase below 0.10 (or single phase above it)? Please give a DOI. We already know of a Zr⁴⁺ series (10.1002/bkcs.70185, abstract only).
- **Q8 (closed GW points).** Is any of your own GW findings still open in revision 2? Name the card section.
- **Q9.** Anything else at P0 or P1.

## 5. What we ran (cloud container, 2026-12-22, at the baseline commit)

`htcs_designs.py check` passes: the card equals the sealed table, the regenerated list, every literal quote in the paper notes and the hash in the decision ledger. `--selftest` 185/185. One function changed (one label may now carry quotes from several papers); 17 deliberately broken versions of that function are all caught. The full set of broken versions was run at revision 1, not again.

## 6. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for ratifying the card (if conditional, on which changes).
- Then findings P0–P2, each with the card section or file:line, the concrete case that goes wrong and the smallest fix. Mark findings you reproduced versus read only, and for paper claims say whether you saw the original page.
- Then short answers to Q1–Q9.
- Evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`).
- Do not run UMA or DFT, do not submit any job, do not modify the repository.

## 7. Not in scope

The points settled after GW (0 K verdict column, record-only first stage, doubled-cell shape, eligibility rules, phase window), the closed screening bundles, the DEM request 03 track, the Li₂S cathode doping track, conductivity, thermal expansion and radiation.
