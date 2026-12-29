---
title: "GZ 프롬프트 — DEM 요청문 03 · 입계 010 의 면내 어긋남 카드 (초안 개정 1) — 재는 양이 맞나 · 자리 평균과 두 훑기로 그 문장을 쓸 수 있나 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-24
updated: 2026-12-24
tags: [review, dem-request-03, grain-boundary, argyrodite, in-plane-shift, uma, dft, estimand-card, codex, agy, prompt, letter]
letter: GZ
track: dem-request-03
channel: codex
kind: prompt
status: 두 회신 다 12-24 (둘 다 NO-GO) · 대조표 끝 (kb/reviews/claude_GZ_reconcile_dem03_gb_shift_card_2026_12_24.md) → 사용자 답 12-24 = 계산하지 않고 접는다 · 기준 커밋 b5fa5d8a6 · 도구 · 입력 · 계산 0 건
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM 협업) · DEM 요청문 03 (1저자 = 사용자). 대상 = 카드 `db/properties/dem_req03_lpscl_gb_inplane_shift_estimand_2026_12_23.json` (결정 `D-2026-12-23-dem-req03-gb-inplane-shift` · proposed) · 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §32-1.
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_GZ_reply_dem03_gb_shift_card_2026_12_xx.md` · `agy_GZ_reply_dem03_gb_shift_card_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_GZ_reconcile_dem03_gb_shift_card_2026_12_xx.md` · 엇갈린 칸은 사용자에게 묻는다. 비준 전에는 UMA 도 DFT 도 돌리지 않는다.

---

**[Li₆PS₅Cl grain boundary · in-plane shift · GZ] Before any energy is computed: is this the right quantity, and can two constrained sweeps carry the sentence we want to write?**

We are sending this same text to two independent reviewers. If the other reviewer's reply is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

A DEM (discrete element) model of a cold-pressed Li₆PS₅Cl pellet needs one work of separation per grain boundary. Its values come from three published boundaries (Xie 2024), each relaxed at one in-plane position. In a pellet the two grains will not sit at that position. We want to know how much lower the work of separation is when they do not, and whether the DEM's existing "W × 0.5" sensitivity run already covers it.

The card is a draft. No tool, input or energy exists yet. We ask whether it should be ratified, changed or dropped.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `b5fa5d8a6`** (later commits do not change the files listed below).
- **Read:** the card `db/properties/dem_req03_lpscl_gb_inplane_shift_estimand_2026_12_23.json` (Korean) · the geometry check `db/raw/dem_req03_gb_shift_card_check_2026_12_24/` (`contact_gap.py`, `out.txt`) · the structure `db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json` · the relaxation routine we plan to call, `relax_masked` in `tools/wad/relax_uma_d3.py`.
- **Optional:** hub `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §6 (how DEM uses W) and §32 (draft 1, and why it changed).
- Works of separation we have already computed for these boundaries are kept in result files only. Please do not quote them in your reply; the card does not need them.

## 1. How the DEM uses the number

Each contact is a disc of radius about 0.25 µm. It carries one normal strength for the whole disc, T_max = √(2 K_n W), where W is the work of separation at the published position. The low-side sensitivity run multiplies W by 0.5 for every contact.

## 2. The card in brief

**Structure.** Boundary 010_0.25 of Xie 2024: 156 atoms, a {110} inversion boundary of cubic Li₆PS₅Cl, Σ1. The cell holds two boundaries, one in the middle and one at the cell edge. In-plane reduced vectors t1 = 7.11 Å and t2 = 10.11 Å (89° apart), area 71.84 Å², c = 44.32 Å. Only the edge boundary is shifted, by adding τ to the c vector, and only the edge boundary is opened.

**Quantity.** W(τ) = [E(open) − E(τ)] / A, and g(τ) = W(τ) / W(published position). The main number is the mean of g over 54 positions (a 6 × 9 grid, about 1.1 Å apart). The lowest tenth, the median and the largest g are side information and do not decide anything.

**Two sweeps, always reported together:**
- *Held:* every atom moves along the boundary normal only. We expect this to make shifted positions look worse than they are.
- *Freed:* the 58 atoms within 8 Å of the shifted boundary (Li 28, P 4, S 22, Cl 4) move in all directions; the other 98 move along the normal only, which keeps the shift in place.

Bound and open states use the same rule within a sweep. At each position we scan the spacing rigidly from −0.25 to 3.00 Å, relax five spacings around the lowest one, and keep the lowest relaxed structure (no curve fit).

**Method.** UMA-s-1p1 (`omat` task) for the sweeps. It passed an earlier test on this boundary, at the published position only: over 15 points of the rigid separation curve, both the root-mean-square difference and the difference in the work of separation from our DFT are within 0.05 J/m². It has not been tested on shifted or relaxed structures; the comparison below is that test. DFT is PBE without dispersion, QE 7.4.1, 52/520 Ry.

**DFT comparison (8 single points on UMA-relaxed structures).** In each sweep: the open state, the published position, the position with the median g and the position with the sixth-lowest g. All six bound states must agree within 0.05 J/m², and δ = the largest |g_UMA − g_DFT| must be ≤ 0.15. If either fails, the card closes with "no value" and we do not rescue it.

**Reading rule.**

| Case | Sentence |
|---|---|
| both sweeps: mean − δ ≥ 0.5 | the ×0.5 sensitivity covers this boundary |
| both sweeps: mean + δ < 0.5 | it does not cover it |
| anything else | not decided; both means are reported |

A position that cannot be completed counts as g = 0 for the first case and g = 1 for the second. More than three in one sweep: no value.

**Cost.** UMA at most 30 GPU-hours; DFT 13–16 hours; one RTX 3090.

## 3. What an internal check already changed

Draft 1 divided by the best of 204 positions, used only the held sweep and judged the lowest tenth. A separate check of our own found that this could produce the sentence "below half" from the denominator or from the constraint alone. The numbers below are from geometry only.

1. **The constraint alone makes weak positions.** With atoms fixed in the plane and anions kept 3.4 Å apart, the grains must open by 0.30 Å at the median position and by 1.78 Å or more at the worst tenth. The published position needs no opening.
2. **Overlap in the rigid scan.** With no opening, 38 of 204 positions have atoms of different grains closer than 1.5 Å. With 1.0 Å of opening there are none.
3. **A contact is large.** A 0.5 µm disc is about 500 × 700 cells wide. A rotation of 0.08–0.12° already runs through a full period of shifts inside one contact.
4. **Grid.** On a stand-in value made from the geometry, the mean over 54 positions agrees with a dense grid within 0.005.

Point 3 is the reason we moved from "lowest tenth" to "mean". That step is an argument, not a calculation, and it is what we most want tested.

## 4. Questions

- **Q1 (the main question).** Is the plain average of W over rigid shifts a fair stand-in for a slightly rotated contact? A real one would relax into well-matched patches separated by dislocations, so we call the average a lower estimate. Is that right, and in which case would it be wrong? If the contact fails by a crack that starts at the weakest patch instead of all at once, which average should enter T_max = √(2 K_n W)?
- **Q2 (denominator).** Is the published position the right reference, given that DEM multiplies exactly that value? If a shifted position turns out more stable, does the card still say something useful?
- **Q3 (the two sweeps).** Do "held" and "freed" bracket the true value for a fixed shift? Can the freed sweep undo the shift locally, so that both means are high for a trivial reason? Is 8 Å the right depth, and what would you check to show that the shift survived?
- **Q4 (open state).** Is it fair to use one open state per sweep for all positions? The freed open surfaces relax too, so W is measured to relaxed surfaces. DEM may use either the rigid or the relaxed work of separation of the published structure. Can one ratio g, taken within a sweep, serve both?
- **Q5 (DFT comparison).** Eight single points on UMA structures, chosen by UMA's own ranking. Can this set miss an error that matters for the mean? What is the cheapest addition that would show it?
- **Q6 (reading rule).** Is "both sweeps must agree, with δ subtracted" too strict, too loose or about right? Are the 0 and 1 rules for missing positions fair?
- **Q7 (is it worth doing).** The result covers one boundary and one use: whether an existing sensitivity run is wide enough. Would you run it, shrink it (for example the freed sweep only, 24 positions) or drop it and simply state the assumption?
- **Q8 (literature).** Which paper should we read first? Most useful: γ-surfaces or rigid-shift scans at sulfide or halide grain boundaries, low-angle twist boundaries and their work of separation, and how DEM or cohesive-zone models treat registry.
- **Q9.** Anything else at P0 or P1.

## 5. What we ran

`contact_gap.py` (geometry only, no energies) at the baseline commit, and a second script written independently that gave the same numbers for points 1–3. We did not run UMA or DFT for this card.

## 6. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for ratifying the card (if conditional, on which changes).
- Then findings P0–P2, each with the card section or file:line, the concrete case that goes wrong and the smallest fix. Mark what you reproduced and what you only read, and for claims about papers say whether you saw the original page.
- Then short answers to Q1–Q9.
- Evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`).
- Do not run UMA or DFT, do not submit any job, do not modify the repository.

## 7. Not in scope

The rigid and relaxed separation cards for boundaries 111, 010 and 110 and their values, the misorientation (θ) series, absolute strength of a pellet, Li disorder, pores and temperature.
