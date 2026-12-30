---
title: "HC 프롬프트 — Li₂S 양극 도핑: UMA 순위를 읽었다 — 위 다섯을 DFT 로 확인하는 2 단계의 규칙이 맞나 · 시작하기 전에 무엇을 고치나 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-30
updated: 2026-12-30
tags: [review, li2s-cathode, doping, dft, uma, ranking, codex, agy, prompt, letter]
letter: HC
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 발송 대기 (사용자가 두 곳에 보낸다) · 기준 커밋 623032829 · 2 단계 계산 0 건 · 비준 전 — 본문 sha256 3cde7c18ec617c30bde5185539b07b9acb3e46d0439a3fdf0344360a1e566faf
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 (1저자 = 재민 · 계산 쪽 결정 = 사용자). 앞 요청서 = FE … GF (카드와 도구 · 12-08 ~ 12-17). 대상 = 2 단계 결정 `D-2026-12-28-li2s-stage2-dft-check` (proposed) · 1 단계 판독 `db/properties/li2s_cathode_doping_stage1_reading_2026_12_30.json`.
> 근거 논문 = `db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json`
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_HC_reply_li2s_cathode_doping_stage2_2026_12_xx.md` · `agy_HC_reply_li2s_cathode_doping_stage2_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_HC_reconcile_li2s_cathode_doping_stage2_2026_12_xx.md` · 엇갈린 칸은 사용자에게 묻는다. 2 단계는 두 회신을 정리하고 사용자가 비준한 뒤에만 시작한다. 장벽 · 에너지의 숫자는 요청서에 적지 않았다 (위치만).

---

**[Li₂S cathode · which dopant frees Li vacancies · HC] The machine-learned ranking is in. Is the DFT check we drafted the right one, before we start it?**

We are sending this same text to two independent reviewers. If the other reviewer's reply is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

An experimental partner dopes the Li₂S cathode of an anode-free solid-state Li–S cell. We screen dopants for the bulk crystal: does a dopant dissolve, does it hold on to the Li vacancies it creates, and how hard is the vacancy hop next to it. Stage 1 ranked 27 new dopants with a machine-learned potential (UMA, `uma-s-1p1`, omat). It finished today. Stage 2 is a DFT check of the top five. Its rules were written before the ranking existed, and **no stage-2 calculation has been run**.

Please tell us whether the ranking was read correctly, whether the DFT check would catch the ways it can be wrong, and what must change before we start. After reading the ranking we found two gaps in our own rules (section 4), so we ask you to judge the changes in section 5 as changes proposed after the result.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `623032829`** (later commits do not change what this letter relies on).
- **Read:** the card `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` (Korean; §2 quantities, §4 checks G0–G4, §12 list and ranking rule) · the stage-2 rules `db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json` · the reading `db/properties/li2s_cathode_doping_stage1_reading_2026_12_30.json` · the values `db/raw/li2s_cathode_doping_stage1_2026_12_28/read/rank.json` · the raw records `db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0` · the reader `tools/doping/li2s_stage1.py` · our extra checks `kb/reviews/claude_HC_repro_2026_12_30/` · our notes on each cited paper in `litdb/papers/<name>.md`.
- **Numbers.** By our own rule we do not write these barriers and energies in letters. Please point to them by file and field. Your evidence files may contain them.

## 1. The screening in brief

**Cells.** Antifluorite Li₂S, 3×3×3 primitive cells (81 sites), one dopant per cell, charge balanced by Li vacancies, fixed cell at the Li₂S lattice constant of each method, ions relaxed. Cations sit on the Li site (8c) or, for 3+ to 5+, also in the empty octahedral hole (4b). Halogens sit on the S site (4a). All vacancy arrangements that differ by symmetry were relaxed, up to a set limit: 33,224 in total.

**Three quantities.**
- **E1**, the cost of dissolving: energy of the doped cell above the lowest mixture of known phases at the same composition, per dopant with its vacancies, corrected for the fixed volume by −P²V/(2B).
- **E2**, the binding: E(lowest arrangement C\*) − E(same cell with one vacancy moved to the farthest Li site). Negative means the vacancy is held.
- **E3**, two hops along ⟨100⟩: the escape barrier from the first to the second shell around the dopant (lowest one), and the kinetic barrier of a hop far from the dopant (saddle minus the mean of the two ends).

**Ranking key.** E_eff = max(E3 escape, −E2 + E3 far): the energy for one vacancy to leave the dopant and move away. Smaller is better. If C\* has no vacancy in the first shell, the escape term is left out. Dopants within 0.05 eV of the smallest key left are one tied group; inside it the order is more vacancies per dopant, then lower E1, then the element symbol.

**Three layers by E1.** Up to 0.261 eV (k_BT ln(1/0.02) at 773 K): could dissolve. Up to 1.0 eV: "metastable", ranked with that label. Above: not ranked. Both limits are our own; we found no paper that uses such a limit.

**Checks passed before stage 1.** UMA against DFT single points on 11 cells with the dopants used in experiments (Zr, Cu with I, Se), and two hops solved to the end with a DFT nudged-elastic-band run.

## 2. What stage 1 gave

- **Ranked:** Zn, Al, Ga, Mg, Cl, Br, in that order. All six are in the metastable layer. The first five go to stage 2. Al, Ga and Mg tie; Br ties with Al, Ga and Cl.
- **Not ranked, E1 above 1.0 eV (16):** Ca, Sr, F, In, Sc, Y, La, Si, Ge, Sn, Ti, Hf, P, Sb, Nb, Ta.
- **No vacancy, listed apart (5):** Na, K, Ag, O, Te.
- **Dopants used in experiments:** Se is in the first layer. Zr and Cu with I are above 1.0 eV.
- The cell-size probe (Zr, 4×4×4, 192 sites) exceeded all three of its limits. By the rule, E2 and E3 of every ranked dopant were computed again at 4×4×4, and the order above uses those values.

## 3. Stage 2 as drafted

For each of the five: DFT relaxation of C\* and of the released state; one DFT single point on UMA's second-lowest arrangement; DFT relaxation of the end points of the far hop; **one DFT single point at UMA's saddle** for the escape hops and for the far hop; band gap. The competing phases that set E1 are relaxed with DFT (cell and ions). PBE, GBRV ultrasoft, 60/480 Ry, 3×3×3 cells only. Estimate 13–46 GPU-hours, cap 60.

Rules fixed on 2026-12-28 and 29, before the ranking:
- **R1** first test the shortcut: at UMA's saddles of the two hops already solved with DFT, the single points must give those barriers within 0.05 eV. Otherwise stop and ask.
- **R2** if a force above 0.25 eV/Å remains on any atom at a saddle, that barrier counts as not confirmed. The limit comes from 76 images of our two DFT paths, not from a paper.
- **R3** UMA and DFT must agree within 0.15 eV (E1), 0.10 eV and in sign (E2), 0.10 eV (both E3 terms).
- **R4** if the second arrangement lies more than 0.05 eV below C\* in DFT, the dopant is put on hold.
- **R5, R6** each dopant is confirmed, contradicted or not confirmed. The order is rebuilt from DFT values and compared with UMA **in the same 3×3×3 cell**. It "holds" if no pair more than 0.05 eV apart in UMA is reversed by more than 0.05 eV in DFT.
- **R7, R8** the DFT layer replaces the UMA layer if they differ. A gap change is mentioned only from 0.10 eV.

## 4. What we noticed after reading the ranking

All of this is in `kb/reviews/claude_HC_repro_2026_12_30/` (`checks.py`, `checks.out`, `memory.txt`).

1. **The order depends on the cell size, and stage 2 does not test that.** From 3×3×3 to 4×4×4 the key rises by 0.10–0.20 eV for Mg and by 0.05–0.10 eV for Cl and Br, and stays within 0.02 eV for Zn, Al and Ga. Nearly all of the change is in E2. The order from small to large is Mg, Zn, Br, Cl, Al, Ga in the small cell and Zn, Mg, Al, Ga, Br, Cl in the large one. No pair that is more than 0.05 eV apart in both cells changes order. Zn and Mg carry the same charge and release the vacancy to the same site, so the difference comes from their lowest arrangements. UMA has no explicit long-range electrostatics, so we cannot say whether this size effect is physical.
2. **R4 looks at one other arrangement only.** Within 0.10 eV of C\* (our accepted UMA error between arrangements) there are 2 others for Zn, 3 for Al, 2 for Ga and none for Mg and Cl.
3. **One term decides everything.** For all six, −E2 + E3 far is the larger term, by more than 0.20 eV wherever the escape term exists. The far hop hardly differs between dopants, so the ranking is in effect a ranking of the binding.
4. **The cut runs through a tie.** Cl is fifth and Br sixth, and they tie. K = 5 was fixed beforehand.
5. **The layer limits exclude what experiments use.** Zr and Cu with I fall outside, and no vacancy-forming new dopant is in the first layer.

## 5. Changes we would propose (not decided; the user decides after both replies)

- **A. More arrangements.** One DFT single point for every arrangement within 0.10 eV of C\* in UMA, and at least the second-lowest: 9 in all instead of 5.
- **B. One size test in DFT.** For Mg and Zn, DFT single points on UMA's relaxed C\* and released state in the 192-site cell, Γ point only (memory estimate 20 GB; with 2×2×2 k points it is 47 GB, too much for our 48 GB card). We compare the change of E2 from the small to the large cell with UMA's change. If the two differ by more than 0.10 eV for either, we do not write the order from the 4×4×4 values.
- **C. The tie at the cut.** Keep five and say that Br ties with Cl, or add Br as a sixth. We lean to keeping five.

## 6. Questions

- **Q1 (reading).** Do the raw records give the ranking we state, with the rule in the card's §12? Please recompute it with your own code.
- **Q2 (the key — the main question).** Is E_eff the right quantity to choose dopants for more Li motion in Li₂S? It ignores how many vacancies there are, how traps overlap at a few percent, and grain boundaries. One experiment (`pan2023_li2s_pi3_cation_anion_dual_doping_li_vacancy_tof_neutron_conductivity`) found the conductivity rising with about the sixth power of the vacancy content. What is the simplest key you would defend instead, using data we already have?
- **Q3 (cell size).** Is the shift for Mg, Cl and Br physical, an artefact of the potential, or a consequence of what "farthest site" means in a small periodic cell? Is test B enough, and is Γ alone acceptable there?
- **Q4 (saddle single points).** Our ends are relaxed in DFT, the saddle is not. Which way does that bias the barrier, and do R1 and R2 catch it? Two hops calibrate it, both around other dopants.
- **Q5 (R3 to R6).** Are the limits consistent with each other? With 0.05 eV ties and a 0.10 eV error allowed on each axis, can the check ever contradict the order? Please try with made-up errors of that size.
- **Q6 (changes A–C).** Is each one right, given that we propose them after seeing the ranking? What would you drop to pay for them?
- **Q7 (layers).** How should we word "metastable" and "not ranked" when Zr and Cu with I, which experiments use, fall outside? Is there a published limit we missed?
- **Q8 (use).** Which sentence could our partner act on if all five are confirmed, and which if three of five are? Is there a cheaper calculation that would help the choice more than stage 2?
- **Q9 (papers).** Do the papers in the `근거_논문` tables of the two registrations say what we claim? The ones that matter most are `sjolin2023_accelerated_workflow_antiperovskite_sse`, `ahn2026_cej_agno3_pvp_li3n_anodefree`, `qu2026_chi0_empirical_scaling_laws_graph_free_mlip`, `hong2026_high_valence_cation_lattice_expansion_li2s_cathode` and `zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector`. Which contrary paper is missing?
- **Q10.** Anything else at P0 or P1.

## 7. What we checked

The registered reader was run twice on the uploaded records and wrote the same file both times; every fingerprint of the upload matched. The stage-2 driver was tested on a pretend machine and its input files were opened with a real Quantum ESPRESSO 7.4. No DFT energy of stage 2 exists.

## 8. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for starting stage 2 (if conditional, on which changes).
- Then findings P0–P2, each with the file and section, the concrete case that goes wrong and the smallest fix. Mark what you reproduced and what you only read, and for claims about papers say whether you saw the original page.
- Then short answers to Q1–Q10.
- Evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`).
- Do not run UMA or DFT, do not submit any job, do not modify the repository.

## 9. Not in scope

The solubility reached in real samples, the first-charge voltage, electronic conductivity, the Li₂S–electrolyte interface, what happens to the dopant after cycling, and the closed study of Li–P–S–Cl glass.
