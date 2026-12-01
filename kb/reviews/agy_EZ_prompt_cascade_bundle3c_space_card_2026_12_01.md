---
title: "EZ 프롬프트 — cascade 묶음 3C (우주 판 · 시나리오 C 하나) 카드 2 차 반박 · 주축 ⑦ f_cond,3D(τ) (bvlain eV BVSE) · 기준 물질 순서 게이트 · 묶음 2 축 비퇴보 문 — 보낼 곳 = agy 먼저"
date: 2026-12-01
updated: 2026-12-01
tags: [review, cascade, screening, space-battery, bvse, bvlain, estimand, card, agy, prompt, letter]
letter: EZ
track: cascade
channel: agy
kind: prompt
status: 보냄 · 회신 받음 2026-12-01 (agy · GO 조건부 — `agy_EZ_reply_cascade_bundle3c_space_card_2026_12_01.md` · 처분 `claude_EZ_reconcile_cascade_bundle3c_space_card_2026_12_01.md`) · Codex 는 사용자가 토큰을 열면 같은 글
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = 우주배터리 · cascade 묶음 3C (1저자 = 사용자). 대상 = 카드 `db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json` (결정 `D-2026-12-01-cascade-bundle3c-space` · proposed · 옛 판 `D-2026-12-01-cascade-bundle3-space` 를 대체).
> 1 차 반박 = EV (agy · NO-GO · P0 넷) — `kb/reviews/agy_EV_reply_cascade_bundle3_space_card_2026_12_01.md` · 처분 `kb/reviews/claude_EV_reconcile_cascade_bundle3_space_card_2026_12_01.md` · 사용자 12-01 'C 하나로 다시 짜기'.
> **보낼 곳 = agy 먼저 · Codex 는 나중** (사용자 — Codex 토큰이 열리면 같은 글을 그대로 보낸다 · 반박 두 곳 규칙: 두 회신은 함께 반입하고 대조표를 하나로) — 그 전까지 kb_wiki 의 '한 곳만 반입' 경고는 이 사유로 남는다. agy 회신은 ⚑보조.
> 회신은 `agy_EZ_reply_cascade_bundle3c_space_card_2026_12_xx.md` (kb/reviews) 로 원문 보존 (본문에 `요청:` 역링크).
> ⛔ 새 축 ⑦ 은 계산 0 건이다 — 산물 · 기준 물질 어느 것도 bvlain 에 넣지 않았다 (가짜 토이 구조 둘만 · 카드 §11). 묶음 2 축 값은 이미 봤다 · 이 글에는 값을 싣지 않는다 (설정 · 동률 폭 · 문헌 문턱 규칙만). ⬇ 아래 **보내는 글** (영어) 만 발송한다.

---

**[cascade · bundle 3C · space edition, scenario C only] Second round after your NO-GO: one new primary axis (Li-conducting share of the Li-side decomposition products, from an eV bond-valence site-energy map) with the bundle-2 axes as non-regression gates — please review the rewritten card before any calculation**

## 0. What we are asking

You reviewed the first version of this card and returned NO-GO with four P0 items. We rewrote it. This is the second round.
Nothing on the new axis has been computed: no decomposition product and no reference material has been mapped. We only installed the software and ran it on two made-up toy structures to check that it works and how it fails. The old axes' values exist and we have seen them.
For each question in §4 give a verdict (OK / change / ill-posed), a severity (P0 = the selection or the new quantity is undefined, or the card re-ranks closed data in disguise · P1 = a result would mislead without the change · P2 = wording), and a concrete change. End with **GO / NO-GO for ratification**. Do not run calculations.

## 1. What changed since your review

- Your Q1 (P0): the card now covers **scenario C only**. Scenario A is removed from bundle 3 entirely, with no exploratory slice, because any A readout would re-read closed bundle-2 data under a new rule. A new winner can come only from the new axis.
- Your Q2 (P0): scenario B is declared **not decidable** until thermal-expansion data α(T) exist (a separate card is being drafted). The decomposition volume change is no longer used as its proxy.
- Your Q4 (P0): the capped mean of percolation levels is gone. The new axis is a **volume fraction of products that percolate in 3D below a threshold τ**, with every other product class reported in a full volume budget (§3.2).
- Your Q5 (P0): the single-b bond-valence mismatch tool is replaced by an existing open-source implementation with **anion-specific Morse-type parameters and screened Coulomb repulsion from all framework cations, in eV** (§3.3). A **reference-material order gate** is fixed before any reference is computed (§3.4).
- Your Q3, Q6, Q7, Q8 (P1/P2): explicit gate list and a zero-pass near-miss table · oxidation-state rule and unknown reasons split · spread gate inside group A and the overlap gate as a decision rule · voxel, cutoff, Li removal, cell rule and a hash-frozen settings record.
- New findings from the software check: (a) the implementation has **no Li⁺ parameters for P³⁻, As³⁻ or Sb³⁻**, and Li₃P is one of the host's three Li-side products; (b) in our database records the stable LiCl, LiBr and LiI entries are **wurtzite-type**, not the experimental rock-salt phase; (c) axis ④ (dopant fate) has **no host value**, so the old gate "(design − host) ≥ −w" was undefined for ④.

## 2. Context (unchanged)

- 91 dopant-precursor designs for an argyrodite (Li₆PS₅Cl-type) solid electrolyte; closed-system convex-hull reactions at 0 K from one fixed Materials Project database version; values relative to the undoped host.
- Old axes and sealed tie widths: ① cathode-side interface reaction energy δ (larger = better; 10 meV/atom) · ③ Li-metal-side reduction δ (larger = better; 10 meV/atom) · ④ fraction of the 8 operating-window points (2.5–4.25 V vs Li) where the dopant ends in a wide-gap product (larger = better; 1/8) · ⑤ cathode-side decomposition volume change, relative to the host (smaller = better; 1 %p) · ⑥ volume fraction of wide-gap products on the Li side, relative to the host (larger = better; 0.01). Risk flags define group A; the ranked row of group A has 17 compositions.
- Bundle 2 is closed ("readout as is — no reinterpretation, other tie widths or other ranking rules"). Reopen condition ①: a new-axis card that does not drop bundle 2's ranking axes and shows bundle 2's table side by side, recording how its top 10 changed.
- Scenario C comes from an external mission plan (long dormancy / safe mode, low temperature); we use only its qualitative description.

## 3. The card in short

### 3.1 Selection rule for scenario C
- Candidates: the 17 compositions of the group-A row, as read out in bundle 2.
- Non-regression gates (sealed widths; a design fails if any gate fails; unknown on a gate = fails): ① δ ≥ −10 meV/atom · ③ δ ≥ −10 meV/atom · ④ f_ins ≥ 7/8 (host convention: the host has no dopant, so its value is set to 1 and the rule "(design − host) ≥ −1/8" is applied) · ⑤ ≤ +1 %p · ⑥ ≥ −0.01.
- Primary: the new axis ⑦ in its main bracket (§3.2). Winner = the best ⑦ among designs passing all gates, plus all within the tie width w = 0.01 (co-winners); the winner must also be at least +w better than the host; and it must also be a (co-)winner in the second bracket. If nothing survives both brackets, the result says so.
- Checked before the winner: reference gate G3, spread gate G4, overlap gate G7 (§3.5).
- If no design passes: "no design is better than the host for scenario C", plus a near-miss table (designs failing exactly one gate, with the gate and margin; designs below +w; designs unknown on ⑦ by reason). The table is diagnostic only; gates are never relaxed.
- Threshold sensitivity τ ± one step is reported as a label ("τ-robust" / "τ-sensitive"), not as a veto.
- Side by side: one table for the 17 compositions next to bundle 2's Pareto layer 1 and top 10 (unchanged), with one line on which bundle-2 top-10 designs pass C's gates and where they sit on ⑦.

### 3.2 New axis ⑦
- Products and volumes: the Li-metal-side reaction end point of each design and of the host, with exactly the accounting of ⑥ (reaction coefficients × atoms × atomic volume of the same hull entry). No new reaction calculation. If a second kink lies within 1e-5 eV/atom of the minimum, ⑦ is computed for both and the design is unknown if they differ by more than w.
- Product classes, in precedence order: metallic (bundle-2 grade) · electronic class undetermined (+U elements with anions, missing gap, 4f lower bound below 0.1 eV) · volatile (bundle-2 list) · Li-free non-metallic (no Li carriers; not mapped) · structure missing or mismatched · partial occupancy · oxidation state undetermined · **X = Li-containing non-metallic product with an anion outside the parameter set** (P³⁻, As³⁻, Sb³⁻, H⁻, polysulfide, peroxide) · run failure · mapped (conducting C if its 3D percolation energy ≤ τ, otherwise N).
- f_lo(τ) = V(C) / V(all products); f_hi(τ) = [V(C) + V(X)] / V(all products). ⑦ = f(design) − f(host) in each bracket; larger is better. Tie width w = 0.01 (same unit and width as ⑥).
- Unknown: if the unknown share (all unknown classes) exceeds 0.01, the design is unknown on ⑦ (reasons reported separately); below that, unknown products count as not conducting in both brackets.
- The volume budget (C + N + Li-free + metallic + volatile + X + unknown = 1) is written for every design and the host. The metallic share is reported alongside and is not called "blocking". The 1D-percolating share is an extra column only.
- Record-only variant: LiCl, LiBr and LiI replaced by their rock-salt entries from the same database version (fixed before any run).

### 3.3 Implementation and settings
- Implementation: BVlain 0.25.1 (Python, PyPI, MIT licence). Site energy = Σ over anions of a Morse-type term with per-pair parameters (softBV-family values) + Σ over framework cations of a screened Coulomb repulsion (erfc screening, factor 0.74, effective charges q/√n). Output: 1D/2D/3D percolation energies in eV, found by bisection (0.01 eV) above the map minimum, on a 2×2×2 tiling with 26-neighbour connectivity.
- Li⁺ parameters exist for nine anions: N³⁻, O²⁻, F⁻, S²⁻, Cl⁻, Se²⁻, Br⁻, Te²⁻, I⁻. Not for P³⁻, As³⁻, Sb³⁻. Hence class X and the two brackets: we do not invent parameters.
- Li removal: all Li atoms are removed (empty lattice, one probe Li, no Li–Li repulsion).
- Oxidation states: Li = +1; pymatgen BVAnalyzer with only peroxide-type O⁻ forbidden (the package's default also forbids P³⁻, which would turn phosphides into oxidation failures instead of class X); the per-element result must equal the top composition-based guess; one element with two valences = unknown; the decorated structure is passed in explicitly.
- Grid: the package places ⌊L/r⌋ points per axis including both end points, so the real spacing is L/(N − 1); we set r = 0.09 Å so that the real spacing is ≤ 0.10 Å for every cell length ≥ 1.8 Å. Cutoff 10 Å, 100 nearest neighbours (the k-th neighbour must be ≥ 6 Å away everywhere, else that structure alone is rerun with 200), percolation search up to 5 eV, softBV covalent-radius table, screening factor fixed (not tuned per structure), single-threaded.
- Cell: the Niggli-reduced cell of the fetched entry; if the package's neighbour supercell does not cover the cutoff along every axis (checked exactly from interplanar spacings), the conventional standard cell is used instead.
- Classification uses the package's own E_3D output (≤ τ → conducting).
- Order and freezing: all settings, class rules, reference list, τ rule, tie width, gate list and host convention go into one record hashed before any run. References are run first; τ is computed and hashed; only then are products run (the runner refuses otherwise).
- Software check so far (toy structures only): conventional and primitive cells of the same toy agree to the bisection step; the explicit oxidation-state path reproduces the BVAnalyzer path exactly; Li is absent from the framework; the two failure paths (default P³⁻ ban → "valences cannot be assigned"; P³⁻ allowed → missing-parameter error) behave as expected.

### 3.4 Reference-order gate and τ (fixed before any reference is computed)
- Fast class F: α-Li₃N (P6/mmm) and the ordered argyrodite Li₆PS₅Cl entry. Poor class P: Li₂S, LiF, Li₃PO₄. All five are taken from our recorded entries of the same database version, their hull entries match the experimental phase, they are ordered, and all their anions are in the parameter set. The set contains a same-anion contrast (sulfide: argyrodite vs Li₂S) and cross-anion contrasts (nitride vs fluoride and oxide).
- Class membership comes from the literature, qualitatively only: Li₃N and the argyrodite are room-temperature fast Li conductors; Li₂S, LiF and Li₃PO₄ conduct several orders of magnitude worse (reviews and primary papers in our literature database). Literature numbers are never put on the same axis as ours.
- Gate: all five reach 3D percolation within the search range, and max(F) + 0.05 eV ≤ min(P). No order is required inside a class (the literature disagrees on where Li₂S sits relative to LiF). If the gate fails, ⑦ is not used to decide scenario C and the card closes with that statement; references and the τ rule are not changed.
- τ rule (recommended): τ = midpoint between max(F) and min(P), rounded to 0.01 eV. Step s = gap/4 (at least 0.0125 eV because the gate demands a gap of 0.05 eV, so above the 0.01 eV bisection step); sensitivity at τ ± s, unrounded, both strictly inside the gap. Rationale: the literature defines which materials are on which side; the boundary is located with the same implementation and settings on our own records, so no literature number is transplanted.
- Consequence of the rule (not a result): Li₂S and LiF belong to the poor class, so they are non-conducting at τ and at τ ± s by construction. The host's main Li-side product (Li₂S) is therefore fixed as non-conducting by the reference choice, and differences in ⑦ can come only from the other products (dopant-derived products, the halides, and class X through the two brackets).
- Alternative (not recommended): τ = 0.5 eV, the softBV barrier gate used for bulk electrolytes in a high-throughput screen, with the thin-film coating gate (1.0 eV) two steps of 0.25 eV above. We do not recommend it because we could not confirm that this package's eV scale equals the original softBV program's (the package's Morse term carries a factor ½ in its code, the screening factor is fixed rather than tuned, and the percolation search differs).
- Whenever τ is quoted, an order-of-magnitude hop-rate line is attached (Γ = ν₀ exp(−τ/kT), ν₀ = 10¹³ s⁻¹ assumed, at 253 K and 298 K). τ is a classification threshold on a static map, not an activation energy.

### 3.5 Gates (before results)
- G0 tools: self-tests with negative paths (toy phosphide → X; default P³⁻ ban → oxidation path; Li-free product → not mapped; spacing > 0.10 Å, wrong lock or data hash, or products before the τ record → refused) and deliberate breakage.
- G1: the extended reader reproduces the closed bundle-1 and bundle-2 readouts from the same raw files.
- G2: every Li-side product of the 91 designs and the host has exactly one class, assigned and hashed before any map value is read; fetched structures match the recorded formula, space group, site count and atomic volume (0.5 %).
- G3: the reference-order gate (§3.4).
- G4: the interquartile range of ⑦ over the group-A row (designs with known ⑦; at least 9 of 17) must reach w in each bracket, else "⑦ does not separate the candidates — no winner".
- G5: the host is defined on ⑦ in both brackets; every volume budget closes; the design whose composition equals the host gives ⑦ = 0; chloride/sulfide twin designs agree.
- G6: real spacing, supercell coverage and k-th neighbour checks; references run in two cells must agree within 0.02 eV; a repeated reference run is identical.
- G7 (decision rule): if |Spearman ρ(⑦, ⑥)| ≥ 0.8 in the group-A row or over all designs (either bracket), there is no independent scenario-C winner. ρ with ①③④⑤ is recorded.

### 3.6 What the card does not claim
Low-temperature conductivity, diffusion coefficients or activation energies (⑦ is a static empty-lattice path-opening proxy: no temperature, carriers, vacancies, relaxation or Li–Li correlation); anything about phosphide, arsenide or antimonide products (class X is not computed); the best dopant for space; a winner across scenarios; any result for A or B; any change to bundle 2's closed result.

## 4. Questions

- **Q1 (scope after round one).** With A removed and B declared not decidable, does the card now satisfy reopen condition ① without re-ranking closed data? The five non-regression gates use closed bundle-2 values, so whether a design passes them is already determined before ⑦ exists; is that acceptable when the only free choices (τ, references, classes, settings) are on the unseen axis and are frozen first?
- **Q2 (implementation).** Is this package an acceptable "existing, citable, version-pinned" eV bond-valence site-energy implementation for comparing products with different anions? We could not confirm the exact provenance of its Morse parameter table or whether its eV scale matches the original softBV program. What must be checked or cited before ratification?
- **Q3 (missing P³⁻/As³⁻/Sb³⁻ parameters).** Is the two-bracket treatment (class X counted as not conducting in the main bracket and as conducting in the second; a winner must hold in both) well-defined and sufficient? Or should scenario C wait until a sourced Li⁺–P³⁻ parameter set exists?
- **Q4 (⑦ definition).** Is f_cond,3D(τ) with the full class budget well-defined? Is it right to count Li-free non-metallic products as not conducting without mapping them, to keep metallic products in the denominator but outside the numerator, and to use w = 0.01? Is the record-only rock-salt variant for LiCl, LiBr and LiI enough to deal with the polymorph issue?
- **Q5 (reference-order gate and τ).** Does the gate test what you asked for in round one, namely that the metric does not just measure anion type, given that the only same-anion contrast is sulfide (argyrodite vs Li₂S)? Is it legitimate under results-before to derive τ from the references (run before any product) rather than to take a literature number? Is it acceptable that this rule fixes Li₂S and LiF as non-conducting by construction (so the host's main product never counts), or does that make ⑦ blind where it matters? Should the separation margin or the step rule be different?
- **Q6 (numerics and inputs).** Grid r = 0.09 Å (real spacing ≤ 0.10 Å), cutoff 10 Å, 100 neighbours with the 6 Å check, search to 5 eV, fixed screening factor, softBV radii, Niggli cell with the coverage check and conventional fallback, the two-cell check on references, the oxidation-state rule, and taking structures by recorded identifier with a match check if the database version has moved. Is anything still undefined or tunable after results?
- **Q7 (gates and winner rule).** Are G4 (group-A row, at least 9 known) and G7 (|ρ(⑦, ⑥)| ≥ 0.8, either bracket, either set) enough to stop ⑦ from adding noise or duplicating ⑥? Should the winner have to beat the host by +w? Should τ-sensitivity be a veto instead of a label? Is the host convention for gate ④ (host = 1, pass if f_ins ≥ 7/8) right?
- **Q8 (anything else).** Any way the selection or ⑦ remains undefined, or any way the card could still be tuned after results; anything else at P0/P1.

## 5. Reply format

One block per question: `Qn — verdict · severity · reason (one paragraph) · concrete change`. Then anything outside Q1–Q8 you consider P0/P1. Final line: `GO` or `NO-GO` for ratifying the card as written (if GO is conditional, say on which changes).
