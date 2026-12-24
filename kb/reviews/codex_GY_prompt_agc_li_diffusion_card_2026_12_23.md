---
title: "GY 프롬프트 — Ag–C 리튬 확산 카드 (리튬이 든 탄소 면 · Li–Ag 합금 면 · 맞닿은 틈 × 리튬화 세 상태) — 재는 양이 맞나 · 이 모형으로 그 문장을 쓸 수 있나 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-23
updated: 2026-12-24
tags: [review, ag-c, lithiated-carbon, li-ag, diffusion, neb, uma, dft, estimand-card, codex, agy, prompt, letter]
letter: GY
track: agc-li-diffusion
channel: codex
kind: prompt
status: 두 곳에 보냄 (사용자 12-24) · 두 회신 다 12-24 (둘 다 NO-GO) · 대조표 끝 (kb/reviews/claude_GY_reconcile_agc_li_diffusion_card_2026_12_24.md) · 사용자 답 대기 — 본문 sha256 6fab81d8817bec8fced2d87c7fa269d784ae39dd83bd45f7b0e5abc3ff2ee372 · 리뷰 대상 bd1c70d1c
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Ag–C 리튬 확산 (요청 = 태영 · 1저자 = 태영으로 보고 적음 · 사용자 확인 대기 · 계산 쪽 결정 = 사용자). 대상 = 카드 `db/properties/agc_li_diffusion_estimand_2026_12_23.json` (결정 `D-2026-12-23-agc-li-diffusion` · proposed · 에너지 계산 0 건) · 허브 `kb/projects/agc_li_diffusion_track_2026_12_23.md`.
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_GY_reply_agc_li_diffusion_card_2026_12_xx.md` · `agy_GY_reply_agc_li_diffusion_card_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_GY_reconcile_agc_li_diffusion_card_2026_12_xx.md` · 엇갈린 칸은 사용자에게 묻는다. 비준 전에는 UMA 도 DFT 도 돌리지 않는다.

---

**[Ag–C layer · Li movement · GY] Before any energy is computed: is this the right quantity, and can these models carry the sentences we want to write?**

We are sending this same text to two independent reviewers. If the other reviewer's reply is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

A colleague makes Ag–carbon interlayers for anode-free sulfide solid-state cells. They asked us for "Li diffusivity at the carbon interface, where the carbon is lithiated carbon", with "a trend with silver fraction and with the degree of lithiation", and pointed to two papers as models. We wrote a card that fixes, in advance, what will be computed, the pass/stop rules and the sentences we may write. **Nothing has been computed for it: no UMA (machine-learned potential) and no DFT.** Please tell us whether the reported quantity is right, whether it is well defined in this system, and what you would cut or change. End with **GO / conditional GO / NO-GO for ratifying the card**.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `bd1c70d1c`** (later commits only add this letter and index records).
- **Read:** the card `db/properties/agc_li_diffusion_estimand_2026_12_23.json` (Korean; §1b models, §2 quantities, §3 is it well defined, §4 gates, §5a/§5b sentences, `machine_checks`) · the check script and its output `db/inputs/agc_li_diffusion_2026_12_23/cells_check.py`, `cells_check.json` · our earlier barriers `db/properties/diffusion.json`, `db/properties/vgcf_hbn_neb.json` · the tool we plan to extend `tools/neb_diffusion/adatom_diffusion.py` · our paper notes `litdb/papers/<name>` listed in §11 of the card, with cropped figures under `litdb/figures/<name>/`.

## 1. What the two model papers did

| Paper | From DFT | Where "diffusivity" comes from |
|---|---|---|
| Yuan 2026, *Energy Storage Mater.* 92, 105633 (Bi–C, not Ag) | three barriers read from Fig. 2e: LiC₆ surface ≈ 0.28, Li₃Bi(111) surface ≈ 0.29, the gap where they touch ≈ 0.135 eV. One path each; atom counts, strain and gap not given | GITT, not linked to the barriers |
| Kim 2026, *Nat. Commun.*, 10.1038/s41467-026-79291-1 (Ag–C) | barriers in bulk Li–Ag phases, 3–11 atom cells | none (no DRT or impedance in the paper) |

So both report barriers, not diffusion coefficients, and neither varies silver fraction in the calculation.

## 2. The card in brief

**States** (pairs of phases seen in experiments) **× places** — 12 models:

| State, potential vs Li | Carbon face | Alloy face | Gap where they touch | Inside the alloy (reference only) |
|---|---|---|---|---|
| Middle, 0.072–0.140 V | LiC₁₂(0001), both faces of one slab | LiAg | LiC₁₂ \| LiAg | LiAg |
| End, 0–0.072 V | LiC₆(0001) | Li₃Ag | LiC₆ \| Li₃Ag | Li₃Ag |
| Li plating, 0 V | LiC₆(0001), same as above | Li | LiC₆ \| Li | Li |

**Quantities.** For one extra Li and for one Li vacancy we find all minima and the hops between neighbours, which gives a periodic network. *E_perc* is the lowest energy at which a path connects periodic images in both in-plane directions.
- *E_m* = E_perc − (lowest minimum): the barrier when mobile Li or vacancies are already there (the axis of the papers' figures).
- *Q* = E_f + E_m, with E_f the formation energy of the carrier against bulk Li: the energy when the carrier must first be made. The depth of the lowest minimum cancels. Potential enters by hand (+eφ for extra Li, −eφ for a vacancy).

**Method.** UMA-s-1p1 + D3(BJ) finds the network in large cells (alloy strain ≤ 3 %). DFT (PBE + D3(BJ), 52/520 Ry, spin off) checks host, lowest minimum and deciding saddle in small cells that fit a 24 GB GPU (alloy strain ≤ 6 %). Reported value = UMA(large cell) + [DFT(small cell) − UMA(small cell)].

**Order rule.** Separately for Q and for E_m: a difference of at least 0.10 eV, with the same sign in four lines (combined value, UMA, small-cell DFT, PBE without dispersion). A sentence without conditions only if Q and E_m give the same order; otherwise "if carriers must be made … / if they are already there …". Values of E_m below 0.10 eV are not ordered among themselves. No diffusion coefficient in cm²/s is reported.

**Gates.** Stage 0: UMA against our own DFT for Li on two-layer graphene (0.285) and on LiC₆ (0.287–0.290), each within 0.05 eV; the direction of the coverage effect of Zhou 2025; four metal hops from arXiv 2602.11430 within 0.10 eV and in order; lattices within 1 %. Stage 1: finer start grid changes E_perc by ≤ 0.02 eV, one imaginary mode at the deciding saddle, one more layer and zero strain each change it by ≤ 0.03 eV, and one 400 K, 100 ps UMA MD per model to find moves we missed (400 K because Li melts at 454 K). Stage 2: UMA − DFT ≤ 0.05 eV accepted, 0.05–0.10 eV needs a DFT-relaxed saddle, above 0.10 eV the UMA value is not used.

**Order of work and cost.** Stage 0 → the three "end" models (LiC₆ face, Li₃Ag face, their gap: a figure like Yuan's) → the rest, whatever the first three show → reading. Cap 320 GPU-hours on one RTX 3090; our estimate is 20 + 87 + 173.

## 3. Facts that make this hard

1. **The same model already gives different numbers.** One Li on LiC₆(0001) at 1 Li per 24 surface C: 0.222–0.226 eV (Zhou 2025, *Nano Lett.* 25, 12876, read as arXiv 2405.16835), ≈ 0.28 (Yuan), 0.287–0.290 (ours, DFT single points on a UMA path). That is why the threshold is 0.10 eV.
2. **Coverage matters as much.** In Zhou 2025 the barrier falls from ≈ 0.25 eV at 1/54 to ≈ 0.15 eV at 1/12 (read from Fig. 2c).
3. **Real carbon black does not look like the clean face.** The same paper measured 0.17 eV for ionic conduction in lithiated carbon black. We expect Q on the clean basal plane to be about 0.7–0.9 eV, because making an extra Li there should cost about 0.5–0.6 eV at 0 V (from our older graphene values). So either mobile Li is already present in carbon black (edges, defects, high coverage), or the clean face is not the path. This is the reason we judge Q and E_m separately.
4. **Silver fraction does not come from barriers.** Share of the alloy in the solid volume, and the factor by which evenly separated, infinitely fast alloy particles would speed up the layer (Maxwell formula, (1+2f)/(1−f)):

| Ag : C by mass | start (Ag) | middle (LiAg) | end (Li₃Ag) |
|---|---|---|---|
| 1 : 9 | 2.0 % · 1.06 | 3.4 % · 1.11 | 6.4 % · 1.21 |
| 1 : 3 | 5.7 % · 1.18 | 9.6 % · 1.32 | 17.1 % · 1.62 |
| 1 : 1 | 15.3 % · 1.54 | 24.1 % · 1.95 | 38.2 % · 2.85 |

   Park 2025 (10.1002/aenm.202405129) measured, by GITT at Ag : C = 1 : 3, 3.6 and 7.1 times the diffusion coefficient of the carbon-only layer. Separated particles would not reach that, so the trend may sit in how the alloy connects or in what silver does to the carbon path. GITT gives a chemical diffusion coefficient of a whole layer, so we compare direction only. The card shows the silver effect as a band between the two Hashin–Shtrikman limits and forbids calling it a prediction.
5. **The potential has a mixed record here.** For LiC₆ the UMA task `oc20` gave 0.241 eV against 0.287 in DFT. For Li on Li₃N both tasks (`oc20`, `omat`) put the wrong site lowest, so we do not use UMA for Li₃N. The card measures both tasks on the controls and uses `omat` if both pass.
6. **LiAg is not the stable phase in its window.** Materials Project energies at 0 K favour Li₈Ag₅ below 0.140 V. We use LiAg because operando diffraction sees it together with LiC₁₂ (Spencer Jolly 2023). The γ-brass phases (Li₉Ag₄, Li₁₀Ag₃) are left out: 52-atom cells with mixed sites.

Small DFT cells that decide the UMA error (estimated memory; the largest cell that has really run on this card is one our formula puts at 23.2 GB):

| Model | Cell | Atoms | GB | Alloy strain |
|---|---|---|---|---|
| LiC₆ face | 2×2, 4 carbon sheets | 109 | 14.7 | 0 |
| Li₃Ag face | (111) 2×2, 12 planes / (110) 1×2, 5 planes | 49 / 41 | 15.0 / 11.3 | 0 |
| LiC₆ \| Li₃Ag gap | (111) 2×2, 3 sheets + 12 planes | 129 | 21.3 | −5.0 % |
| LiC₁₂ \| LiAg gap | (111) 2×2, 3 sheets + 12 planes | 125 | 20.2 | −4.1 % |
| LiC₆ \| Li gap | LiC₆ 2×2 on Li(111) √3×√3, 3 sheets + 10 planes | 111 | 19.1 | +2.4 % |

## 4. Questions

- **Q1 (the quantity — the main question).** Is judging Q and E_m separately, and writing an unconditional sentence only when both agree, the right way to compare these places? Given fact 3, does Q on a clean basal plane mean anything for a carbon-black layer? Would you drop it for the carbon face, or define the carbon host at a fixed, higher Li coverage instead?
- **Q2 (E_perc).** Is "the lowest level that connects periodic images in both in-plane directions" the right single number for a low-symmetry gap, or should the easier direction (or the full set) be reported?
- **Q3 (states).** Are the three pairs fair stand-ins for "degree of lithiation"? Is leaving out γ-brass acceptable, and is LiAg defensible in the middle state?
- **Q4 (combining cells).** Does the UMA error measured in a small, strained (111) cell carry over to a larger, less strained cell that may expose (110)? What is the smallest DFT test that would show it does not?
- **Q5 (controls).** Are the stage-0 controls and tolerances enough to trust UMA for one Li in a carbon | alloy gap? Which control is missing? We added one that does not stop the card: Li between graphene and h-BN sheets, 0.357 eV (one sheet each) and 0.147 eV (two each) in our DFT. If UMA misses it, each gap model gets four DFT-checked positions instead of two.
- **Q6 (order rule).** Are 0.10 eV and the four-line sign rule too loose, too strict or about right? Is the 0.10 eV floor for E_m sensible for metals?
- **Q7 (silver fraction).** Is the volume-share argument correct, and is our sentence about separated particles fair next to the GITT ratios? What calculation, if any, would you do instead to say something about silver fraction?
- **Q8 (scope).** Twelve models and 320 GPU-hours: what would you cut first? Would the three "end" models plus the controls already answer the colleague?
- **Q9 (literature).** Which paper must we read before the first run? Most useful: Li diffusion at a carbon | alloy contact, tests of machine-learned potentials for Li on carbon or Li–Ag, and Ag–C layers with varied silver fraction. Please give DOIs. For Zhou 2025 and the phase-diagram papers marked in §11 of the card we read only the preprint or the abstract.
- **Q10.** Anything else at P0 or P1.

## 5. What we ran (cloud container, 2026-12-23, at the baseline commit)

`cells_check.py --selftest` 25/25 and `--check` (the card's numbers equal the recomputed ones). It covers geometry, memory and time estimates and the silver-share table, and computes no energy. While choosing the cells we found that a cell-matching function from an earlier card lists only part of the possible sublattices (2 of 4 at index 3). The new script replaces that list and tests that its length equals the divisor sum; please check `sublattices()` too.

## 6. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for ratifying the card (if conditional, on which changes).
- Then findings P0–P2, each with the card section or file:line, the concrete case that goes wrong and the smallest fix. Mark what you reproduced and what you only read, and for claims about papers say whether you saw the original page.
- Then short answers to Q1–Q10.
- Evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`).
- Do not run UMA or DFT, do not submit any job, do not modify the repository.

## 7. Not in scope

The adhesion card for the same layer (`D-2026-12-01-wad-agc-li-interfaces`) and its values, the Li₃N comparison of an earlier manuscript, absolute diffusion coefficients, the solid-electrolyte side, pores, dendrites and cell performance.
