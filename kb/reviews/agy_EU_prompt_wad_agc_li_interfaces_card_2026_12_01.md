---
title: "EU 프롬프트 — W_ad Ag–C 층 계면 카드 §1–3 (Li 안 찬 · 찬 · 반응 전 · 반응 뒤 · γLi 짝) 반박 — 보낸 곳 = agy 만 (Codex 보류)"
date: 2026-12-01
updated: 2026-12-01
tags: [review, wad, adhesion, agc, lithium, estimand, card, agy, prompt, letter]
letter: EU
track: wad
channel: agy
kind: prompt
status: 발송 2026-12-01 (사용자 · agy 만) · 회신 대기 — Codex 에는 보내지 않는다 (사용자 12-01 '이거는 안해도 돼')
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM 협업 · 1저자 = 사용자). 대상 = 카드 `db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json` §1–3 (결정 `D-2026-12-01-wad-agc-li-interfaces` · proposed).
> **보낸 곳 = agy 만 (사용자 12-01 발송)** · Codex 에는 이 글을 보내지 않는다 (사용자 12-01 *'이거는 안해도 돼 · 나중에 딴걸 할때 codex 토큰 열렸다고 얘기해줄게'*) — 그래서 이 요청서는 한 곳 회신만 받는다 (kb_wiki '한 곳만 반입' 경고는 이 사유로 남긴다 · 대조표는 agy 한 곳 처분표로 쓴다).
> agy 회신은 ⚑보조 — Codex 와 같은 무게로 '확인됨' 처리하지 않는다. 회신은 `agy_EU_reply_wad_agc_li_interfaces_card_2026_12_xx.md` (kb/reviews) 로 원문 보존 (본문에 `요청:` 역링크).
> ⛔ 계산 결과는 아직 없다 (카드 `results_seen: false`) — 점착 W 값은 어디에도 없다. ⬇ 아래 **보내는 글** (영어) 만 발송한다.

---

**[W_ad · Ag–C layer] Report-quantity card for adhesion at the Ag–C interlayer, with and without Li — please review §1–3 before any calculation**

## 0. What we are asking

We wrote a report-quantity card **before running anything** (no result exists yet). Please judge whether each quantity is **well defined for these systems** and whether the plan measures what the request asks.
For each question in §3 give a verdict (OK / change / ill-posed), a severity (P0 = the quantity is undefined or the plan measures something else · P1 = a result would be misleading without the change · P2 = wording or minor), and a concrete change.
End with **GO / NO-GO for ratification of §1–3**. Do not run calculations; reasoning and literature are enough.

## 1. Context

- Anode-free all-solid-state cell. The solid electrolyte is Li₆PS₅Cl-type argyrodite (LPSCl). It touches an **Ag–C interlayer** (Ag particles + carbon) on the current collector.
- The requester (a DEM/FEM modelling partner) asks for the adhesion of the interfaces in two situations: **(A) no Li between LPSCl and the Ag–C layer** and **(B) Li plated between them**. The numbers feed particle/continuum models.
- We already have (A) values for LPSCl | graphite(0001) and LPSCl | Ag(111) (two LPSCl terminations each). They are **not recomputed** here.
- Files (if you have the repository): the card `db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json` at the commit that adds this letter; earlier W_ad pre-registrations `db/properties/wad_cc_graphite_prereg_2026_09_28.json` and `db/properties/wad_agc_graphite_prereg_2026_10_02.json` (same W definition, D3 settings, gate style).

## 2. The card in short (§1–3)

**Quantity.** W_sep = [E(far) − E(bound)] / A, same cell, slabs separated to an end-point distance d_far (J/m²) — identical to our earlier W_ad cards. Paired with the Li surface energy γLi = [E_slab − N·E_bulk] / (2A) from the same settings.
Two criteria are reported **separately**: wetting θ = arccos(W/γLi − 1) ("adheres", θ < 90° ⇔ W > γLi) and the void-suppression threshold W/(2γLi) ≥ 1 ("complete wetting").

**Pairs.**
- A1 LPSCl | C (graphite 0001, idealised) — existing value · A2 LPSCl | Ag(111) — existing value (its DFT check is running elsewhere).
- B1 LPSCl | Li — **pre-reaction** (first contact). B2 Li₂S | Li · B3 Li₃P | Li · B4 LiCl | Li — **post-reaction** products (LPSCl + 8 Li → Li₃P + 5 Li₂S + LiCl at 0 V vs Li).
- B5 graphite(0001) | Li (pre) · B6 LiC₆ | Li (post; both terminations, Li-layer-out and C-layer-out, declared).
- B7 Ag(111) | Li (pre) · B8 Li–Ag alloy | Li (post) — alloy = Li₃Ag, the phase in equilibrium with Li metal on our Materials Project Li–Ag voltage ladder (below 0.072 V); β-LiAg (B2) as a stand-in only if Li₃Ag is impractical, stated as such.
- C γLi on Li(110); controls Li(100) and Li(111).

**Design.** Li side = Li(110) first. Product facets = lowest-energy facet declared in advance (e.g. Li₂S(111), LiCl(100); Li₃P chosen from surface data before results). LPSCl side = the same two terminations as A2 (S-outer, Li·PS₄-outer).
Coherent cells, strain ≤ 3 % placed on the softer side (Li), with one reverse-loading sensitivity. At least 3 registries per pair; report **mean and weakest registry**.

**State definition (pre-reaction LPSCl | Li).** LPSCl reacts with Li metal, so a pre-reaction W exists only for a constrained state: the LPSCl atoms are fixed at the ideal termination, and **the same constraint is applied in both the bound and the far states**. Only the Li slab and the gap relax. We record the forces on the fixed atoms as "how strongly this contact wants to react". Without the constraint the relaxation can start the reaction and the number is the W of no defined state.

**Method order.** U stage: UMA (uma-s-1p1, omat) + D3(BJ) two-body, all pairs and registries → V stage: for every pair containing Li metal, LiC₆ or Li–Ag, check UMA against DFT single points on the same configurations (thresholds borrowed from another UMA validation of ours: force-component MAE ≤ 0.10 eV/Å overall and ≤ 0.15 eV/Å per element, relative-energy RMSE ≤ 5 meV/atom); a pair that fails uses DFT only → D stage: DFT (QE, PBE + D3(BJ), same principles as our earlier W_ad cards) on two registries per pair (mean-like and weakest). Metals get dense k, the same smearing as before (m-v 0.01 Ry) and one k-step-up check.

**Gates (skeleton; numbers are fixed in a detailed pre-registration after ratification, still before results).** G0 relaxation valid (converged, fixed atoms unmoved) · G1 reproduce one existing pair on the new machine/settings · G2 k check · G3 d_far convergence · G4 UMA check (V stage) · G5 registry spread recorded · G6 strain ≤ 3 %.

**What the card says it does not answer.** Peel strength or fracture energy G_c (a different class of quantity), void growth rates, stack pressure, creep, real (amorphous, mixed) SEI, carbon-black defects/curvature/oxygen groups, Ag particle size and edges, temperature (0 K), roughness.

**Draft rule for the default handed to DEM/FEM (fixed before results).** Li-filled interfaces: the post-reaction W (B2–B4, B6, B8) is the default and the pre-reaction W (B1, B5, B7) is passed as the end of the range. For LPSCl | Li, the three product W are all passed and **not combined** (we do not know the product fractions).

## 3. Questions

- **Q1 (pre-reaction state).** Is "LPSCl atoms fixed at the ideal termination in both bound and far states; Li and gap relaxed" a well-defined, useful state? Would a different constraint be more defensible (only the first LPSCl layer fixed; a short constrained MD; a frozen-LPSCl single point at a scanned separation)?
- **Q2 (post-reaction brackets).** Are separate ideal product | Li slabs (Li₂S, Li₃P, LiCl) a meaningful bracket of the real SEI | Li adhesion? Is the default rule in §2 (pass all three, do not combine) reasonable, or should one of them be the default?
- **Q3 (Li–Ag post state).** In contact with excess Li, should the post-reaction state be the ordered Li-rich intermetallic (Li₃Ag here) or a Li-rich bcc solid solution (Ag dissolved in Li)? Which should be declared, and how should the other be reported?
- **Q4 (LiC₆ terminations and graphite).** Are both LiC₆ terminations needed? Is idealised graphite(0001) acceptable for an "Ag–C" layer whose carbon may be carbon black (we will ask the requester; tell us what to do if the answer is "carbon black")?
- **Q5 (registries).** Is ≥ 3 registries with mean + weakest adequate, or should the reported scalar be the minimum (or a Boltzmann-weighted value)? What registry set would you require for incommensurate Li(110) on hexagonal surfaces?
- **Q6 (UMA validity for W).** The V-stage thresholds are per-atom force/energy errors. W is a small energy difference per area. Is a direct check needed (for example |W_UMA − W_DFT| on the validation registry with a fixed tolerance), and what tolerance would you set?
- **Q7 (strain).** Strain ≤ 3 % on the Li side with one reverse-loading sensitivity — enough, given how soft Li is? Should the strain energy be subtracted explicitly instead?
- **Q8 (γLi pairing and criteria).** Any problem with pairing W and γLi from the same method, with Li(110) as the reference facet, and with reporting θ and W/(2γLi) separately? Should the comparison use γLi of the facet actually in contact instead?
- **Q9 (anything undefined we missed).** Any admissible-state ambiguity without a selection rule (charge transfer or dipoles at polar product facets, Li vacancy or adatom states at the contact, spin) that would leave a scalar W undefined here?

## 4. Reply format

One block per question: `Qn — verdict · severity · reason (one paragraph) · concrete change`. Then a list of anything outside Q1–Q9 that you consider P0/P1. Final line: `GO` or `NO-GO` for ratifying §1–3 as written (with your changes, if GO is conditional, say which ones).
