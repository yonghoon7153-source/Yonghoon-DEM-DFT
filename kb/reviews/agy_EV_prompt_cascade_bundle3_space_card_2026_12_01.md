---
title: "EV 프롬프트 — cascade 묶음 3 (우주 판) 카드 §1–3 · 시나리오별 문 + 주축 · 새 축 ⑦ (산물 Li 수송 BVSE) 반박 — 보낸 곳 = agy 만"
date: 2026-12-01
updated: 2026-12-01
tags: [review, cascade, screening, space-battery, bvse, estimand, card, agy, prompt, letter]
letter: EV
track: cascade
channel: agy
kind: prompt
status: 발송 2026-12-01 (사용자 · agy 만) · 회신 받음 12-01 — Codex 에는 보내지 않는다 (사용자 12-01 — Codex 토큰이 열리면 사용자가 알려 준다)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = 우주배터리 · cascade 묶음 3 (1저자 = 사용자). 대상 = 카드 `db/properties/cascade_axes_bundle3_space_estimand_2026_12_01.json` (결정 `D-2026-12-01-cascade-bundle3-space` · proposed).
> **보낸 곳 = agy 만** — 한 곳 회신만 받는다 (kb_wiki '한 곳만 반입' 경고는 이 사유로 남긴다 · 대조표는 agy 한 곳 처분표). agy 회신은 ⚑보조.
> 회신은 `agy_EV_reply_cascade_bundle3_space_card_2026_12_xx.md` (kb/reviews) 로 원문 보존 (본문에 `요청:` 역링크).
> ⛔ 새 축 ⑦ 은 계산 0 건이다. 묶음 2 축 값은 이미 봤다 (카드 results_seen_note) · 이 글에는 값을 싣지 않는다. ⬇ 아래 **보내는 글** (영어) 만 발송한다.

---

**[cascade · bundle 3 · space edition] Scenario gates with one primary axis, and a new BVSE axis for Li transport in the decomposition products — please review the card before any calculation**

## 0. What we are asking

We screen 91 dopant-precursor designs for an argyrodite (Li₆PS₅Cl-type) solid electrolyte. Earlier bundles ranked the designs on several thermodynamic axes and tried to pick one overall winner. Each axis set gave a different winner, so we are changing the selection to **one primary axis per space-mission scenario, with every other axis used only as a gate**. A new axis (Li transport in the Li-side decomposition products, from a bond-valence map) fills the low-temperature scenario.
Nothing on the new axis has been computed. The old axes' values exist and we have seen them.
For each question in §3 give a verdict (OK / change / ill-posed), a severity (P0 = the selection or the new quantity is undefined, or the card re-ranks closed data in disguise · P1 = a result would mislead without the change · P2 = wording), and a concrete change. End with **GO / NO-GO for ratification**. Do not run calculations.

## 1. Context

- Earlier axes (Materials Project, closed-system hull reactions at 0 K, 91 designs; values relative to the undoped host): ① cathode-side (NCM proxy) interface reaction energy δ (larger = better; tie width 10 meV/atom), ③ Li-metal-side reduction δ (larger = better; 10 meV/atom), ④ fraction of operating-window points (2.5–4.25 V vs Li) where the dopant ends in a wide-gap product (larger = better; 1/8), ⑤ decomposition volume change |ΔV/V| on the cathode side (smaller = better; 1 %p; the Li-side variant is record-only because two accounting variants disagree, ρ 0.57), ⑥ volume fraction of wide-gap products on the Li side (larger = better; 0.01). Risk flags split the designs into group A (17 designs, no flag) and group B.
- The previous bundle was **closed** with this scope: "the card's readout as is — no reinterpretation, extra filtering, other tie widths or other ranking rules". Its reopen conditions: ① a new-axis card (bundle 3) that **does not drop bundle 2's ranking axes** (except those removed by its own gates) and **shows the bundle-2 ranking table side by side**, recording how the top 10 changed. Explicitly *not* a reason to reopen: running another tie width or another ranking rule, pushing a particular design, adding axes until a favourite wins.
- Mission scenarios come from an external plan for batteries in low Earth orbit data centres: A continuous sunlight (dawn–dusk orbit), B periodic eclipse, C long dormancy / safe mode. We use only their qualitative description.

## 2. The card in short

**Scenario → primary axis** (the user decided the structure; the mapping is our proposal):
- A (continuous sunlight → long high-SOC storage at high temperature → cathode-interface chemistry): primary = ① δ_NCM; ③ is a gate.
- B (periodic eclipse → thermal cycling): primary = ⑤ s_V (cathode side) as a **proxy**. The proper quantity would be thermal-expansion mismatch α(T), which we do not have for the designs.
- C (dormancy → low temperature): primary = new axis ⑦.

**Gate rule.** For each ranking axis that is not the scenario's primary, a design passes if (design − host), oriented to "better", is ≥ −w (w = that axis's tie width). Unknown on a gate = does not pass.
**Winner rule.** Among group-A designs passing all gates, the best on the primary axis, plus every design within w of it (co-winners). If none passes, the scenario reports "no design is better than the host here".
**Side by side.** Per scenario: passing designs, primary ranks, gate margins, next to bundle 2's Pareto layer 1 and leximin top 10 (unchanged), with a one-line note on how the top 10 changed.

**New axis ⑦.** For each design, take the Li-side decomposition products at the reaction end point x* (same hull-mixing accounting as ⑥). Use only **non-metallic** products (metallic and intermetallic products are already counted by ⑥, and they lie outside the bond-valence model). For each product, compute a bond-valence-sum mismatch map (BVSE = (BVS − 1)² in valence², not eV; above-minimum; fixed level grid 0.05 val²; 6-neighbour connectivity; percolation by 2× tiling span) and take the lowest level at which a Li path percolates along any axis. Li-free non-metallic products count as blocking (level 3.00 val², the grid top). ⑦ = volume-weighted mean of these levels over the non-metallic products, minus the host's value (smaller = better). Tie width 0.15 val² (three grid steps; our onset rule treats ≤ 1 step as noise and ≥ 3 as beyond quantisation).
**R0 table.** Our existing BV tool has sourced R0 only for Li–O; Li–S and Li–Cl have no recorded source and other anions (P³⁻ in Li₃P, F, Br, I, N, Se, …) are missing. ⑦ will use a sourced set (Brese & O'Keeffe 1991 bond-valence parameters as shipped with pymatgen, checked against the original, b = 0.37), hashed before results. Products with no R0 pair, no structure, or partial occupancy are "unknown"; a design whose unknown product volume exceeds 0.01 is unknown on ⑦.
**Gates before results.** G1 reproduce bundle 2's readout exactly; G2 product inventory complete; G3 the host's own products (Li₂S, Li₃P, LiCl) must all be defined on ⑦; G4 ⑦ must spread (IQR over the 91 designs ≥ w) or scenario C has no primary; G7 Spearman ρ of ⑦ with the existing axes (≥ 0.8 = overlap, recorded and attached to the C result).

**What the card does not claim.** The best dopant for space; a winner across scenarios; low-temperature conductivity (⑦ is a static path-opening proxy, not a conductivity or an activation energy); resistance to thermal cycling (no α(T)); any change to bundle 2's closed result.

## 3. Questions

- **Q1 (reopen condition).** Does this card satisfy reopen condition ① (a new axis; bundle-2 axes kept as gates or primaries; bundle-2 table side by side), or is the scenario rule effectively "another ranking rule" applied to closed data? If the latter, what would make it legitimate?
- **Q2 (scenario mapping).** Is ① the right primary for A, rather than ③? Is using ⑤ (decomposition volume change) as the primary for B defensible as a proxy for thermal cycling, or should B be declared "not decidable" until α(T) exists?
- **Q3 (gate rule).** "Not worse than the host by more than the tie width on every other axis" gives every axis a veto. Is that the right rule for a screening whose purpose is to avoid regressions, and how should we handle the likely case that no design passes in some scenario?
- **Q4 (⑦ definition).** Is the volume-weighted mean percolation level over non-metallic products (Li-free = blocking, metallic excluded) a well-defined and sensible proxy for interphase Li transport? Would a threshold fraction (share of products that percolate below a fixed level) or the 3D level be better?
- **Q5 (R0 and anions).** Are bond-valence levels comparable across products with different anions (S, P, Cl, O, F, Br, N …) when one sourced R0 set with a single b is used? What check would show that ⑦ is not just measuring anion type?
- **Q6 (inputs).** Is it acceptable to take product structures from the Materials Project entries already recorded for bundle 2 (ordered approximants for partially occupied phases flagged as unknown)?
- **Q7 (G4/G7).** Are the spread and overlap gates enough to stop ⑦ from adding noise or duplicating ⑥?
- **Q8 (anything else).** Any way the selection or ⑦ remains undefined, or any way the card could still be tuned after seeing results?

## 4. Reply format

One block per question: `Qn — verdict · severity · reason (one paragraph) · concrete change`. Then anything outside Q1–Q8 you consider P0/P1. Final line: `GO` or `NO-GO` for ratifying the card as written (if GO is conditional, say on which changes).
