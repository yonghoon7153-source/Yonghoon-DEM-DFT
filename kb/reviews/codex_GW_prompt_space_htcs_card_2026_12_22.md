---
title: "GW 프롬프트 — 우주 HTCS 1호 카드 (무엇이 Li₆PS₅Cl 격자에 들어가나 · 녹는 에너지 ⑧ · 알려진 도펀트 시험 · UMA 지도) 반박 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-22
updated: 2026-12-22
tags: [review, space-battery, htcs, screening, solubility, uma, estimand-card, codex, agy, prompt, letter]
letter: GW
track: space-battery
channel: codex
kind: prompt
status: 보냄 12-22 (사용자 '지금 보냈어 반박' · Codex · agy 두 곳에 같은 글 — 본문 sha256 a5c61c2a990f53b8846ad80d665972ea76ea479f0070006c7ece9dbba0aaafef · 리뷰 대상 cd0a03148) · Codex 회신 수령 12-22 (NO-GO) · agy 회신 수령 12-22 (⚑보조 · NO-GO) → 대조표 kb/reviews/claude_GW_reconcile_space_htcs_card_2026_12_22.md
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = 우주배터리 · HTCS 하위 가지 (1저자 = 사용자). 대상 = 카드 `db/properties/space_htcs_estimand_2026_12_22.json` (결정 `D-2026-12-22-space-htcs-solubility-map` · proposed · 계산 0 건).
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_GW_reply_space_htcs_card_2026_12_xx.md` · `agy_GW_reply_space_htcs_card_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_GW_reconcile_space_htcs_card_2026_12_xx.md` (일치 · 엇갈림 · 우리 재현 · 처분) · 엇갈린 칸은 사용자에게 묻는다.
> 편지 번호 GV 는 DEM 요청문 03 의 다음 묶음 몫으로 비워 뒀다. ⛔ 새 축 ⑧ 은 계산 0 건이다. 주소 · 계정 · 사람 이름은 뺐다.

---

**[Space battery · HTCS 1 · GW] Which dopants actually enter the Li₆PS₅Cl lattice? A rule-based list, one cheap filter, a known-dopant test of a machine-learned solution energy, and only then a map — please review the card before any calculation**

We are sending this same text to two independent reviewers. Please do not look for or rely on another reviewer's answer.

## 0. What we are asking

This is a pre-registration card. **Nothing on the new quantity has been computed.** We want you to find (1) places where the quantity is undefined, (2) ways the test could pass for the wrong reason or fail for a reason unrelated to the method, and (3) any freedom left to tune the outcome after seeing results. For each question in §5 give a verdict (OK / change / ill-posed), a severity (P0 = the quantity or the test is undefined, or closed work is being re-ranked in disguise · P1 = a result would mislead without the change · P2 = precision, wording) and the smallest concrete change. End with **GO / conditional GO / NO-GO for ratifying the card**.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `cd0a03148`** (later commits only add this letter and index records).
- **Read first:** the card `db/properties/space_htcs_estimand_2026_12_22.json` (Korean; the `machine` block at the end holds every number a tool checks) · the list `db/properties/space_htcs_designs.json` · the tool `tools/space/htcs_designs.py` (`--selftest`, `check`, `shape`, `geometry`; no energies).

## 1. Context

- The host is argyrodite Li₆PS₅Cl. Earlier bundles screened 91 dopant-precursor designs on thermodynamic interface axes. Every one of those axes inserts the doped composition as its most stable phase mixture, so **no axis has ever asked whether the dopant enters the lattice**.
- Re-reading the sealed values of those 91 designs: 96.3 % (cathode side, axis ①) and 94.3 % (Li side, axis ③) of the variance lies between composition shapes, i.e. between "how much of what is swapped", with the element name erased. The spread left within a shape is 7.4 meV/atom on axis ①, below that axis's tie width of 10. Changing only the halide changes nothing (0.0000). We therefore do not use ① or ③ as a first filter here; their closed readouts stand.
- An earlier demo of a solution energy (2026-10-14) ended as "not defined": the reference host was not the state the doped cells were built from, and undoped placement scatter was not controlled. That record proposed two rules, and this card adopts them.
- Closed records this card must not reopen: bundle 2 (ranking of the 91 designs), bundle 3C (an axis that failed its instrument test), a withheld thermal-expansion result.

## 2. The card in short

**List (stage 0, done, no energies).** Materials Project 2026.09.28: 731 stable binaries M–X (X = O, F, Cl, Br, I, N, S) → integer formal charge that is a *common* oxidation state (one exception, Cu¹⁺) → 397 compounds → **76 (element, oxidation state)**; 37 were in the 91, 39 are new. Cells: one M per 52-atom cell (Li₂₄P₄S₂₀Cl₄ host, 0.25 per formula unit), M on Li for q ≤ 2, on Li and on P for q = 3, 4, on P for q ≥ 5; charge balanced by the number of Li only → **122 cells**. Eligible for a shortlist: 48 (noble metals, partly filled d shells and q ≥ 6 stay on the map but cannot be picked).

**Quantity (⑧).** ΔE_sol(M) = {[E(doped cell) − E_LP(doped composition)] − [E(host cell) − E_LP(host composition)]} per M. All energies come from one potential (UMA `uma-s-1p1`, omat task). E(cell) is the lowest energy among the placements searched; E_LP is the lowest mixture of Materials Project phases within 0.10 eV/atom of the hull, relaxed with the same potential. The host term is the same constant for every M. Two columns: 0 K, and 0 K minus T·S of ideal mixing at 823 K (M, vacancies and added Li over 24 Li sites, 4 P sites and 28 empty holes): 0.29, 0.59, 0.78, 0.93 eV per M for q = 1–4 on Li and 0.67, 0.47, 0.16 for q = 3–5 on P. Only order and grade are reported, never eV.

**Search, identical for every cell.** 40 starting placements: all symmetry-distinct ones if there are ≤ 40 (then filled up with "one Li moved to an empty hole"), otherwise 40 drawn, half with vacancies / added Li within 4.5 Å of M. Relax (FIRE, cell free, fmax 0.05), take the three lowest distinct ones, anneal 600 K × 10 ps, relax again. Known dopants are done twice with independent draws and averaged.

**Funnel.** Stage 1, cheap filter (MP, closed-system reaction with Li₀.₅NiO₂): drop M only if ≥ 1 % of it ends in elemental metal or an anion-free alloy in every cell and every anion route → stage 2, instrument test on known dopants → stage 3, the remaining 98 cells → at most 5 picks (8 with ties), the lowest in each oxidation-state group; no overall winner → stage 4, a few DFT checks, opened only by an amendment ratified before stage 3 is seen.

**Known dopants (experiment; boundary 0.1 per formula unit).** Soluble: Ag¹⁺, Mg²⁺, Si⁴⁺. Hardly soluble: Zn²⁺, Y³⁺, La³⁺, Nd³⁺, In³⁺, Ga³⁺, Sb⁵⁺ (weak label), Ta⁵⁺. For pair tests only: Al³⁺ (a composition quoted by a review for a Br host; the original paper must be read before stage 2 starts). Recorded only: Cu¹⁺, Ca²⁺, Ge⁴⁺, W⁶⁺. Hosts and co-dopants differ between papers; every label with its quote is in the card (§2-3).

**Instrument test G4 — all three, in both columns.** (a) of the 24 soluble/insoluble pairs at most 3 are inverted (7/165 at random); (b) all six pairs with equal oxidation state are in order: Mg < Zn, Al < Y, La, Nd, In, Ga; (c) all three pairs whose atomic-number order opposes the label are in order: Ag < Zn, Y, Ga. Exact probability of passing all three with a random order: 1501/166320 = 0.009. Reason for (b): an instrument that reads only the oxidation state can reach 0.5 inverted pairs. Reason for (c): "lighter is more soluble" gives exactly 3 inverted pairs and passes (b). If G4 fails, stage 3 is not opened and the card closes without a map.

**Other gates.** G1: starting only from host placements with one Li moved, recover the host energy within 0.05 eV per cell (an easy test, we say so); median |difference| between the two draws over the 13 known-dopant cells that are really sampled ≤ 0.10 eV. G2: every remaining PS₄ intact, volume within ±10 %. G3: exact element balance, host 0.040 ± 0.005 eV/atom above Li₃PS₄ + Li₂S + LiCl. G5: Ag < Y and Si < Y also in 104-atom cells (0.125 per formula unit). G6: after stage 3 the map must spread (IQR ≥ 2 w₈, and pooled SD within oxidation-state groups ≥ w₈), otherwise no grades. w₈ = max(0.10 eV, 2 × median difference between draws).

**Grades.** Soluble side: at or below the highest soluble label *and* at least w₈ below the lowest insoluble label. Insoluble side: the mirror image. Otherwise undecided, and also undecided whenever the two columns disagree. A grade that changes when any single label is removed is flagged and cannot be picked.

**Cost.** Stage 2: 16–30 GPU-h for what the verdict needs; stage 3: 34–65; caps 30 + 60; the rate has never been measured for this protocol, so a timing run comes first.

## 3. What we already consider weak

1. Twelve labels, thin exactly where they matter: one Mg–Zn pair, five pairs that all rest on Al, three that all rest on Ag. Mg (single phase to 0.125) and Zn (second phase from 0.075) sit close to the boundary on either side.
2. The insoluble labels are not independent (three rare-earth-like ions, two group-13 ions), so 0.009 is the chance for a *random order*, not for a wrong but structured instrument.
3. Of twenty element-table properties tried in both directions, the thermal conductivity of the element also passes (a), (b) and (c). That is a coincidence, and it shows how little twelve labels can exclude.
4. A published DFT study of the Li₇PS₆ family places Ge and Ca, both made experimentally, on the hardly soluble side and finds Al on Li very unfavourable, so an honest failure at (b) is quite possible.
5. Equilibrium energies say nothing about ball milling or quenching, and Materials Project lacks some quaternary thiophosphates, which would make a dopant look more soluble than it is.
6. The S/Cl arrangement of the host is one fixed ordered arrangement.

## 4. What we ran (cloud container, 2026-12-22, at the baseline commit)

`htcs_designs.py --selftest` 95/95 · 82 deliberately broken versions, all red · `check` passes (counts, quotes against our paper notes, completeness of the pair lists, probabilities, geometry, entropy, sealed designs) · the hole and placement counts were reproduced by a separate script. No UMA, no DFT and no new Materials Project query.

## 5. Questions

- **Q1 (definition).** With the S/Cl arrangement fixed, charge balanced by Li only, and "lowest among the placements searched", is ΔE_sol(M) well defined enough for ordering and grading? What would make it ill-posed?
- **Q2 (labels).** Are the soluble / hardly soluble labels fair given different hosts, co-dopants and synthesis routes? Would you remove, move or add any? Six papers that could add same-charge labels are listed in the card; which matter most?
- **Q3 (test strength).** Is "at most 3 inverted, plus nine pairs that must all be right" too strict for thin labels, or too lenient for correlated ones? If you would change it, give the exact rule and its probability of passing at random.
- **Q4 (wrong reasons to pass).** Is there another simple instrument (size mismatch, charge-to-radius ratio, hardness, …) that passes (a), (b) and (c) but would be useless as a map?
- **Q5 (two columns).** Is it sound to require the same verdict at 0 K and with ideal mixing at 823 K? Does the requirement bias any oxidation state?
- **Q6 (search).** Is one identical search for every cell fair when the number of distinct placements runs from 1 to 2672? Are the G1 limits meaningful, and can the median hide one bad known dopant that then sets a grade boundary?
- **Q7 (reference phases).** Do errors of the potential between unlike chemistries (halides, thiophosphates, sulfides) cancel enough for an ordering? Is there a cheap extra check worth adding before stage 2?
- **Q8 (stage 1).** Is dropping M only when it precipitates as a metal in every cell and every anion route a sensible cheap filter, or is it empty?
- **Q9 (grades and picks).** Is the grade rule safe if (a) passes with inverted pairs (the two boundaries then cross)? Is "lowest in each oxidation-state group" a defensible pick without an overall ranking?
- **Q10 (closed work).** Does any part re-rank or reopen the closed bundles in disguise?
- **Q11 (freedom after results).** List every choice still open after the first UMA number exists, and how you would close it.
- **Q12 (statements).** Are the allowed sentences (card §5a) no stronger than the evidence, and is anything missing from the forbidden list (§5b)?
- **Q13 (anything else).** Anything outside Q1–Q12 that you consider P0 or P1.

## 6. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for ratifying the card (if conditional, on which changes).
- Then findings P0–P2, each with the card section or file:line, the concrete case that goes wrong, and the smallest fix. Mark findings you reproduced versus read only.
- Then short answers to Q1–Q13.
- Evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`).
- Do not run UMA or DFT, do not submit any job, do not modify the repository. Small arithmetic, geometry or probability checks with the tool are welcome.

## 7. Not in scope

The closed bundles' readouts; the DEM request 03 track; the Li₂S cathode doping track; the design of the stage-4 DFT protocol (a separate amendment); conductivity, thermal expansion and radiation.
