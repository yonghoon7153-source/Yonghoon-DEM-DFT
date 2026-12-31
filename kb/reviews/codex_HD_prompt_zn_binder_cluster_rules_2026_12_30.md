---
title: "HD 프롬프트 — Zn–I₂ 전지 분리막의 바인더 (PVDF · PAA): 값을 읽기 전에 정한 규칙이 맞나 · 진짜 물을 둘째 층까지 둔 계산으로 못 가른 것을 가르나 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-30
updated: 2026-12-30
tags: [review, zn-battery, binder, dft, cluster, solvation, iodine, codex, agy, prompt, letter]
letter: HD
track: zn-battery
channel: codex
kind: prompt
status: 두 곳의 회신이 다 왔다 (agy 12-30 · Codex 12-31 · 둘 다 NO-GO) → 대조표 kb/reviews/claude_HD_reconcile_zn_binder_cluster_rules_2026_12_31.md → 개정 10 승인 (사용자 12-31 16:47) · 기준 커밋 b97844783 · 바인더의 교환 · 결합 에너지 0 건 · 4 단계만 읽었다 — 본문 sha256 d9ac762fd6d542cbe0e44a2ce52c2ccd851afc267bbbd8a9d0c2247f79e2f470
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Zn 배터리 (1저자 = 채정 · 계산 쪽 결정 = 사용자). 이 트랙의 첫 반박 요청이다. 대상 = 카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json` 과 개정 1 – 9 (다 active), 3 · 5 · 6 단계의 등록, 4 단계의 판독 `db/properties/zn_step4_reading_2026_12_30.json`.
> 근거 논문 = `db/properties/zn_step3b_binder_order_prereg_2026_12_28.json`
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_HD_reply_zn_binder_cluster_rules_2026_12_xx.md` · `agy_HD_reply_zn_binder_cluster_rules_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_HD_reconcile_zn_binder_cluster_rules_2026_12_xx.md` · 엇갈린 칸은 사용자에게 묻는다. 사슬 길이는 12-31 저녁, 바인더의 순서는 01-03 쯤 읽는다. 회신이 그 전에 오면 규칙을 결과 전에 고칠 수 있다. 진짜 물을 둔 계산은 두 회신을 정리하고 사용자가 정한 뒤에만 시작한다.

---

**[Zn–I₂ cell · separator binder PVDF or PAA · HD] Are these rules right, before we read a single binder value? And which calculation would settle the question our last step could not?**

We are sending this same text to two independent reviewers. If the other reviewer's reply is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

An experimental partner coats a cellulose separator with MOF-808 and changes only the coating binder, from PVDF to poly(acrylic acid) (PAA). The cell is Zn–I₂ with 2 M ZnSO₄ and no additive. We were asked for four results from molecular calculations: replacing a water on Zn²⁺ by the binder, removing the waters one by one, maps of the electrostatic potential, and the binding of I₂ and I₃⁻.

The rules were written before the results. Most structures of step 2 are finished and step 4 has been read. **No exchange energy and no iodine binding energy of a binder fragment has been computed yet.** The first reading (chain length) is due on the evening of 31 December, the main comparison (PVDF against PAA) around 3 January. A reply before those dates can still change a rule ahead of its result.

We ask three things: whether the rules are right and can be decided at all, what must change before we read, and how to settle one question that step 4 left open (section 5).

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `b97844783`** (later commits do not change what this letter relies on).
- **Read:** the card `db/properties/zn_binder_cluster_estimand_2026_12_23.json` (Korean) · its amendments 1–9 in `db/governance/decisions.json` (ids `D-2026-12-24-zn-binder-cluster-amend1` to `D-2026-12-30-zn-binder-cluster-amend9`) · the plan `kb/projects/zn_step2_plan_and_cost_2026_12_24.md` (§3 rules) · the registrations `db/properties/zn_step3a_exchange_prereg_2026_12_28.json`, `db/properties/zn_step3b_binder_order_prereg_2026_12_28.json`, `db/properties/zn_step5_esp_prereg_2026_12_28.json`, `db/properties/zn_step6_iodine_prereg_2026_12_28.json` · the step-4 rules `db/properties/zn_step4_desolvation_prereg_2026_12_28.json` and reading `db/properties/zn_step4_reading_2026_12_30.json` · the judging tools `tools/zn/zn_chain.py`, `tools/zn/zn_rank.py`, `tools/zn/zn_strip.py`, `tools/zn/zn_iodine.py`, `tools/zn/zn_esp.py` · our checks for this letter `kb/reviews/claude_HD_repro_2026_12_30/` · our notes on each cited paper in `litdb/papers/<name>.md`.

## 1. The calculation in brief

**Model.** One Zn²⁺, the waters bound to it and one binder fragment as atoms; the rest of the water is a continuum. r2SCAN-3c with SMD, relaxed in the continuum, frequencies at 298.15 K, ORCA 6.1.1. Single points with ωB97X-D4/def2-TZVPP check every order.

**Fragments.** PAA with one to three units (2,4,6-heptanetricarboxylic acid for three), as –COOH or with one –COO⁻. PVDF is 2,2,4,4,6,6-hexafluoroheptane, the same C7 backbone. Cellulose is methyl 4-O-methyl-β-cellobioside.

**Quantities.**
- **Exchange:** [Zn(H₂O)₆]²⁺ + L → [Zn(H₂O)₅L] + H₂O. Statements use only the difference between two binders.
- **Stepwise removal:** [Zn(H₂O)ₙ]²⁺ → [Zn(H₂O)ₙ₋₁]²⁺ + H₂O for n = 6 to 1, and the same with one –COO⁻ bound.
- **Iodine:** E(fragment·X) − E(fragment) − E(X) for X = I₂ and I₃⁻. "Binds", "is pushed away" or "cannot be decided".
- **Potential:** lowest and highest value on the 0.001 e/bohr³ surface, by site.

**Search.** Two independent groups of random starts per species (480 each with Zn, 120 without), relaxed with GFN2-xTB. A cheap score passes 24 per group to DFT single points. From each group two selections are relaxed: the four best by score, and the two to four best by single point. The value is the lowest G found. The "search width" is the difference between the two groups' lowest G; above 0.05 eV the starts are doubled once.

## 2. What we have looked at so far

- **Step 0 passed.** Zn–O is 2.11 Å in the gas phase and 2.12 Å in the continuum. Removing the first water costs +1.26 eV in the gas phase (reference +1.14 ± 0.15).
- **Step 1 missed.** For propionate our exchange ΔE is −0.59 eV; the published value is −0.44 and our limit was ± 0.10. The paper's own program gives −0.50 on our structures. For acetate our ΔG is 0.38 eV more negative than log K = 0.93 implies. We went on, with stricter rules for anions (section 3).
- **Step 2:** search widths and structures only (for the one species whose width was too large, doubling the starts found the same lowest shape and the same width, 0.07 eV).
- **Step 4 was read.** The first water costs +0.52 eV in the continuum without a binder and +0.34 eV with –COO⁻. With a smaller Zn radius in the continuum model (1.39 instead of 2.10 Å) these become +0.24 and +0.30 eV, so the sign of the difference flips. By our rule the result is "cannot be decided".
- **Steps 3 and 6:** which cheap score follows DFT, nothing else.

## 3. The rules for making a statement

- **Chain length.** Five numbers (exchange ΔG for –COOH and for –COO⁻, their difference, and I₃⁻ binding for both) must each change by at most 0.05 eV from two to three units. Otherwise four units are added.
- **Order of two binders.** All six must hold: ① |ΔΔG| above 0.05 eV (0.10 if the charges differ, or the search width if larger) ② ΔE has the same sign ③ so has the hybrid functional ④ the order survives the 1.39 Å radius ⑤ any statement about –COO⁻ survives moving it by 0.38 eV, so the raw difference must exceed 0.48 eV ⑥ counting five first-shell waters plus one outside gives the same sign. Otherwise we write "not separated".
- **If the bound shape does not survive relaxation** in any selected structure, the fragment "falls off", gets no number and enters no order.
- **Iodine.** "Binds" needs ΔE and ΔG both below −0.05 eV (−0.10 if charged) and the checks above. "Pushed away" needs both above the limit while iodine still touches. I₂ and I₃⁻ are compared only if our I₂ + I⁻ → I₃⁻ is within 0.10 eV of the measured −0.17 eV.
- **Potential.** "More negative" needs non-overlapping ranges over the low conformers, a difference above 5 kcal/mol, and the same order on another surface and with another density.
- **Forbidden:** absolute exchange energies as measured ones, removal energies as barriers, and any claim that the calculation shows less crossover or longer life.

## 4. What worries us

1. **The chain rule may be decided by noise.** The change in one exchange energy contains the search errors of four species. Taking half of each recorded width as the error, noise alone would trigger four units in 14–23 % of cases, and in 56 % if the errors are twice as large (`chain_noise.py`). Two groups can also agree and both miss the lowest shape.
2. **The cheap score has already failed once.** For I₃⁻ on two and three units it ran against DFT, so those four species are being repeated with another score. In step 4 the shape that DFT liked best sat at rank 20 to 24 of the 24 passed on, in three species.
3. **The anion rule rests on one number.** The 0.38 eV comes from acetate, one complex and one measured constant. It is applied to a –COO⁻ in a three-unit chain. Sulfate, computed as contact pair against solvent-shared pair at constant composition, is meant as a second check.
4. **PVDF may give no number.** If the C–F fluorine leaves the first shell, there is no difference to report, although "PVDF offers no site that competes with water" might be the clearest result of all.
5. **Our judging tools had a hole, found while writing this letter.** After your last review we fed made-up records to them (`judges.py`). The chain tool froze the length at three units even when a species had no search width, and a value that is not a number passed every comparison. Both are fixed. Three weak spots follow our written rules, so we left them for you (Q9).
6. **The model leaves much out:** the Zr nodes of MOF-808, which also bind carboxylates; sulfate at 2 M; ionic strength; several carboxylates around one Zn²⁺; the polymer itself.

## 5. The open question: does a bound –COO⁻ make the first water easier to lose?

Step 4 could not decide. When a water leaves [Zn(H₂O)₆]²⁺, Zn is exposed to the continuum, and the assumed Zn radius then matters by about 0.25 eV. With –COO⁻ its second oxygen fills the gap, and the radius matters by 0.05 eV. Nothing now running answers this.

**Proposal A: put the second shell in as real molecules.** Compare isomers of equal composition, [Zn(H₂O)₆]²⁺·12H₂O → [Zn(H₂O)₅]²⁺·13H₂O, and the same with one bound isobutyrate, still inside SMD. We tried this first (`shell2_build.py`, `shell2_radius.py`, `shell2.out`). In 24 clusters relaxed with GFN2-xTB, [Zn(H₂O)₆]²⁺ and both states with –COO⁻ kept their first shell in all six runs each, but bare [Zn(H₂O)₅]²⁺ kept five waters in only three of six; in the others a second-shell water moved in. At a cheaper level (PBE/def2-SVP, which reproduces the known shifts without the shell to 0.03 eV) the Zn radius now moves the removal energy by −0.15 eV (bare ion) and by +0.01 eV (–COO⁻), instead of −0.22 and −0.06. Each shift is smaller, but the *difference* between the two still moves by 0.16 eV, the same as before. So the second shell may not cure the problem by itself. We estimate 645 and 771 basis functions and about 120 hours (66–260) on one 10-core machine for the four species with our usual search. Our worry is the hydrogen-bond network: one broken bond costs more than the effect we look for, so the search width may exceed 0.1 eV.

**Proposal B: sample it.** Umbrella sampling of one Zn–O distance in explicit water, with and without the carboxylate, using a machine-learned potential on our GPUs. Published work warns in both directions. General models trained on materials give a wrong coordination number for Zn²⁺ in water, while specially trained ones reproduce structure and exchange ([Smith and Li 2026](https://scispace.com/papers/capturing-many-body-effects-for-metal-ions-in-aqueous-phase-me9chc3kob46?utm_source=claude&utm_medium=tool), abstract read). Local models for Mg²⁺ get the shell and the exchange rate right but not the solvation free energy ([Falkner 2026](https://www.alphaxiv.org/abs/2606.20105?utm_source=alphaxiv-mcp&utm_medium=mcp)). A model trained on molecules describes sodium electrolytes well but gives densities 8.5 % too high ([Kumar 2026](https://www.alphaxiv.org/abs/2603.20183?utm_source=alphaxiv-mcp&utm_medium=mcp)). Earlier umbrella sampling with a classical force field found a dissociative exchange with the leaving water at 3.34 Å ([Inada 2005](https://scispace.com/papers/water-exchange-mechanism-for-zinc-ii-cadmium-ii-and-mercury-2mrfx32srw?utm_source=claude&utm_medium=tool), abstract read).

**Proposal C: stop here** and tell the partner that this method cannot answer.

## 6. Questions

- **Q1 (main question).** Is the exchange difference, with these six conditions, a fair answer to "does PAA offer Zn²⁺ something that PVDF does not"? Which condition is wrong, redundant or missing?
- **Q2 (chain length, urgent).** Is 0.05 eV decidable with our widths? Our candidate for a better rule: never add four units for their own sake. Carry the change from two to three units into the limit of condition ①, and compute four units only if an order would otherwise stand. Is that sound, or what would you fix before 31 December, without seeing the values?
- **Q3 (anions).** Is a one-sided shift of 0.38 eV from acetate the right correction for –COO⁻ in the chain? Is log K = 0.93 at 0.1 M the right anchor, or should we use a newer one, such as the Raman binding constants of [Mendes de Oliveira 2020](https://scispace.com/papers/binding-of-divalent-cations-to-acetate-molecular-simulations-1csq3zhlyx?utm_source=claude&utm_medium=tool)?
- **Q4 (Zn radius).** We treat 2.10 and 1.39 Å as equally possible. Is that right, or is one of them wrong for a six-coordinate complex?
- **Q5 (search).** What would convince you that the lowest shape was found, beyond two groups that agree? What is the cheapest extra test?
- **Q6 (PVDF).** If the fluorine falls off, what may we write, and what number could still be reported?
- **Q7 (first water).** A, B or C? For your choice, name the smallest version that settles the sign, the checks it must pass before we believe it, and the result that would make you stop.
- **Q8 (iodine and potential).** Do these rules mean what they say? Can "pushed away" ever be reached in a continuum, where a repelled ion simply leaves? Is "non-overlapping ranges" a real test when a fragment has a single low conformer?
- **Q9 (tools).** Three weak spots remain, all in `judges.out`: the sulfate check passes more easily the noisier it is, because its tolerance grows with its search width; a PAA arrangement that lies 0.01 eV higher but is known only to 0.40 eV does not count; the sixth condition reads a sign even when the search width exceeds the difference. How would you change each? Please also try records we did not think of, on `tools/zn/zn_chain.py`, `tools/zn/zn_rank.py`, `tools/zn/zn_iodine.py` and `tools/zn/zn_esp.py`.
- **Q10 (use and papers).** Which single sentence could the partner print beside the measurements, for each outcome you think likely? Which contrary paper is missing from the `근거_논문` tables, and do the papers in them say what we claim? The ones that matter most are `choi2026_ria_paa_bacterial_cellulose_anionic_nanochannel_separator_zn`, `riccardi2013_cluster_continuum_hydration_free_energy_zn_cd_hg`, `yang2020_mof_ionic_sieve_membrane_zn_iodide` and `zhao2026_biomass_polymer_binder_review_zn`.

## 7. What we checked

Every uploaded result was compared with its fingerprints. The judging tools have self-tests and were broken on purpose to see whether the tests notice; that did not reveal the hole in section 4, made-up records did. The step-4 table was recomputed from the raw outputs. We did not compute any exchange or binding energy for this letter.

## 8. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for reading the results under the present rules (if conditional, which rule changes and before which reading), and a separate line for section 5: **A / B / C**.
- Then findings P0–P2, each with the file and section, the concrete case that goes wrong and the smallest fix. Mark what you reproduced and what you only read, and for claims about papers say whether you saw the original page.
- Then short answers to Q1–Q10.
- Evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`).
- **Please do not compute our exchange or binding energies from the raw files**, and do not print them. They are not read yet, and we want the rules fixed first. Widths, structures and step 4 are open.
- Do not run DFT or machine-learned potentials, do not submit any job, do not modify the repository.

## 9. Not in scope

Conductivity, transference number, the crossover barrier of polyiodide, the MOF-808 crystal itself, zinc deposition, and vibrational spectra.
