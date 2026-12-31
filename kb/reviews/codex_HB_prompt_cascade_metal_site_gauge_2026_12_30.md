---
title: "HB 프롬프트 — 도펀트 금속의 자리: 도핑 안 한 다섯 결정으로 잰 눈금과 여유 폭 (W · E) 을 확정했다 — 금속으로 가도 되나 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-30
updated: 2026-12-30
tags: [review, cascade, argyrodite, dopant-site, dft, uma, gauge, codex, agy, prompt, letter]
letter: HB
track: cascade
channel: codex
kind: prompt
status: 회신 둘 반입 (agy 12-30 17:00 · Codex 12-31 16:32) · 대조표 claude_HB_reconcile_cascade_metal_site_gauge_2026_12_31.md · 사용자 결정 12-31 18:30 (세 칸 모두 권고대로 · 개정 2) · 기준 커밋 fc73cc0ab · 도핑한 셀의 계산 0 건 — 본문 sha256 6b0edf8efd8307ccdcf9f08cd3d2f05280de9ef7668ac9abb4cd9f407e6832d0
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = cascade · 논문 2 (1저자 = 사용자). 앞 요청서 = HA (`kb/reviews/codex_HA_prompt_cascade_metal_site_card_2026_12_29.md`) · 대조표와 다시 쓴 규칙 = `kb/reviews/claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md` (사용자 확인 12-29 19:28).
> 근거 논문 = `db/properties/cascade_metal_site_dft_estimand_2026_12_29.json`
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_HB_reply_cascade_metal_site_gauge_2026_12_xx.md` · `agy_HB_reply_cascade_metal_site_gauge_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_HB_reconcile_cascade_metal_site_gauge_2026_12_xx.md` · 엇갈린 칸은 사용자에게 묻는다. 금속은 두 회신을 정리하고 사용자에게 새로 여쭌 뒤에만 시작한다.

---

**[Doped Li₆PS₅Cl · where the dopant metal sits · HB] The undoped references are computed and the margins are fixed. May we go on to the metals?**

We are sending this same text to two independent reviewers. If the other reviewer's reply is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

You reviewed the plan before anything was computed (letter HA). Both of you said NO-GO, and we rewrote the rules. The user confirmed the rewritten rules on 29 December, and since then one stage has been computed: five crystals **without any dopant** (LiCl, Li₂S, β-Li₃PS₄, Li₇PS₆ and the host Li₆PS₅Cl). **No cell with a metal has been computed.** These references fix the two margins, W and E, that decide what we may say about each metal. Please check three things: that the values follow from the raw files and the rules, that the next stage (Zn and Ge) can still tell us something with these margins, and whether we may narrow them with data we already have (section 5).

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `fc73cc0ab`**.
- **Read:** the rules now in force, `kb/reviews/claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md` section 4 (Korean; the same text is `rules_text` of decision `D-2026-12-29-cascade-metal-site-dft-amend1`) · how the program reads them, `db/properties/cascade_metal_site_dft_prereg_2026_12_29.json` · the raw outputs, `db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901` · our reading, `db/properties/cascade_metal_site_gauge_reading_2026_12_30.json` · the program, `tools/doping/metal_site.py` · our own checks for this letter, `kb/reviews/claude_HB_repro_2026_12_30/`.
- **Repeat the reading** (no GPU, about a minute): `python3 tools/doping/metal_site.py read --inp db/inputs/cascade_metal_site_2026_12_29 --raw db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901 --json out.json`

## 1. What changed after HA

| Your finding | What we did |
|---|---|
| The gauge numbers differed from Kam 2023's own SI | We now use SI Fig. S7: reaction free energy +0.199 / +0.1465 / +0.1370 eV per formula at 0 / 723 / 823 K |
| The sentences claimed more than the cells can carry | Every sentence names the two cells it compares (one metal in four formula units, lowest arrangement found) |
| The arrangement share was counted on one side only | It is not measured. A statement must hold at both ends of a counted range, at 723 K and at 823 K |
| Cl-poor argyrodite and MPS₄ phases break two of the lines | Those lines carry the condition in words |
| The host's Li arrangement was taken as received | The host is searched exactly like the doped cells |
| Two agreeing blocks do not measure missed arrangements | Each block climbs a six-rung temperature ladder; 0.15 eV for missed arrangements stays inside W |
| Forces and phonons at Γ only | Vibrations at eight wave vectors, floor 0.5 THz, repeated with 1.0 THz |
| Everything at once | References first, then this letter, then Zn and Ge |

## 2. What the references gave

Li₃PS₄ + 2 Li₂S → Li₇PS₆, eV per formula, at 0 / 723 / 823 K:

| | Value |
|---|---|
| Ours (PBE energy +0.253 plus vibrations) | +0.210 / +0.084 / +0.062 |
| Kam 2023 (r²SCAN) | +0.199 / +0.146 / +0.137 |
| Shift applied to a metal's D, 2 × (Kam − ours) | +0.125 (723 K) / +0.151 (823 K) |
| Change of the vibrational part from 0 to 823 K | −0.148 (Kam −0.062, allowed ± 0.10) |

The shift is below 0.40 eV, so the registered rule uses the shifted value only.

ε = how far the host lies below β-Li₃PS₄ + Li₂S + LiCl (positive = host lower), eV per formula, with the counted range of its Li arrangements:

| | 723 K | 823 K |
|---|---|---|
| ε, low … high | −0.21 … +0.04 | −0.23 … +0.05 |
| E = max(0.25, high end + 0.05) | 0.25 | 0.25 |

At both temperatures the low end of ε is below g/2 (0.03 and 0.05 eV), so every statement would carry "taking the host as being in equilibrium at this temperature (experiments make it as a single phase at 550 °C)". The low end of ε at 823 K is below −0.15, which adds 0.15 eV to W by the registered rule. **W = 0.42 eV** (0.27 at the start; above 0.47 no metal could be judged and we would stop).

Two things to know before you trust this. The vibrational change differs from Kam's by 0.086 eV, close to our limit of 0.10. And we had predicted these numbers beforehand and missed two of three: a shift of −0.1 to −0.4 eV (it came out positive) and a high end of ε of +0.1 to +0.35 (it came out +0.04 and +0.05). The low end, −0.25 to 0, came out as expected.

## 3. How sound the references are

| Check | Result |
|---|---|
| Two independent blocks agree (limit 0.20 eV per cell) | Li₇PS₆ 0.000 eV after 24 starts; host 0.000 eV after 24 starts |
| Pressure at the fixed volume (limit 2 GPa) | Li₇PS₆ −1.09, host −0.19, β-Li₃PS₄ −0.06 GPa |
| Shift with a bulk modulus of 21.7 / 32.5 GPa instead of the measured pressure step (823 K) | +0.165 / +0.136 |
| Denser k mesh | shift changes by +0.001 eV, ε by +0.000 eV |
| Lowest vibration at Γ (THz); no imaginary mode anywhere | Li₇PS₆ 2.17, host 1.52, Li₂S 5.88, β-Li₃PS₄ 1.41, LiCl 3.81 |
| Floor 1.0 instead of 0.5 THz (823 K) | host +0.010 eV per cell, all others 0.000 |
| Atoms moved between the ML and the DFT structure | Li₇PS₆ 0.01 Å, host 0.01 Å |
| LiCl from seven volumes | a = 5.149 Å, B₀ = 32 GPa |
| GPU time | 3.9 h of the 150 h cap |

The program stopped only where planned, at the end of this stage.

## 4. What these margins leave us

Let D′ be a metal's value without the arrangement share: DFT energy difference at 0 K, vibrations, the β → high-temperature step of Li₃PS₄ and the shift above. A statement needs D′ beyond these values at both temperatures and at both ends of the counted range (eV per metal):

| Metal | "Li site lower" (sample weighed as a Li-site formula) | "P site lower" (sample weighed as a P-site formula) | Undecided width |
|---|---|---|---|
| Zn | > +0.75 | < −1.07 | 1.82 |
| Al, Ga, In, Y, La | > +0.58 | < −1.10 | 1.68 |
| Ge | > +0.43 | < −1.14 | 1.57 |

What we wrote down before computing anything: the order at 0 K from most P-like to most Li-like is Ge < Al ≈ Ga < In < Zn < Y < La; La may reach a "Li site" line, Ge the "P site" line, and Y, In, Al and Ga may stay undecided. The order among the trivalent metals does not depend on W, E or the shift and can be written in any case when two metals are more than 0.10 eV apart.

## 5. Can the margins be narrowed honestly?

More than half of each undecided width comes from Li arrangements that we do not measure. You advised counting them at two extreme ends (HA), and that is in force. The gauge stage has now left several hundred relaxed configurations of Li₇PS₆ and of the host. They allow two narrower choices. Neither needs a new calculation, and neither is in use: each would change a frozen margin, so we ask first.

**A. A partial sum for the host.** The share is −kT ln Σ gᵢ exp(−(Eᵢ − E₀)/kT) over all relaxed minima. Summing only the minima we met leaves out positive terms, so the true share is at least this negative. For the host at 823 K, 113 different minima with their symmetry copies give −0.14 eV per formula, or −0.12 when minima of almost equal energy are merged. The rule uses −0.06 as the weak end. With −0.12 the low end of ε becomes −0.16 and **W falls from 0.42 to 0.29 eV**. For Li₇PS₆ the same sum gives −0.09 to −0.10, consistent with Kam's −0.34 (`arrangement_bound.py`). Assumption: all minima have the same vibrational part.

**B. The lattice model for the two sites.** In HA we tested the counted ends on a lattice model whose energy scale was unknown, so we tried factors from 0.15 to 1. The new configurations measure it: the slope of our energies against the model is 0.82 for the host (bootstrap 0.62 to 1.07, correlation 0.65) and 1.28 for Li₇PS₆ (1.01 to 1.50, correlation 0.75). Over the host's range (factors 0.6 to 1.0) the model gives, at 823 K and for "P site minus Li site", +0.20 to +0.28 eV (Zn), +0.04 to +0.15 (3+ metals) and +0.01 to +0.08 (Ge). With ± 0.15 eV around that range, it would replace the counted ends. Assumption: the metal acts as a point charge (`arrangement_scale.py`).

Values of D′ needed for "Li site lower" / "P site lower" (undecided width, eV):

| Choice | W | Zn | Al, Ga, In, Y, La | Ge |
|---|---|---|---|---|
| as the rules stand | 0.42 | +0.75 / −1.07 (1.8) | +0.58 / −1.10 (1.7) | +0.43 / −1.14 (1.6) |
| A: partial sum for the host | 0.29 | +0.62 / −0.94 (1.6) | +0.45 / −0.97 (1.4) | +0.30 / −1.01 (1.3) |
| A + B: lattice model for the two sites | 0.29 | +0.30 / −0.94 (1.2) | +0.40 / −0.81 (1.2) | +0.45 / −0.74 (1.2) |

**C. Free energies by molecular dynamics** with the same potential (thermodynamic integration from a reference crystal) would replace the counting altogether and include anharmonic motion. We guess about 5 GPU hours per cell, but the path for mobile Li must be built and tested on Li₇PS₆ first.

## 6. Questions

- **Q1 (the values).** Please recompute the reaction energy, ε, W and E from the raw pw.x outputs and the stored frequencies. Do they follow from the rules in section 4 of the reconcile table?
- **Q2 (the shift).** Is one constant from the undoped reaction still a fair correction for a doped cell, given its size here?
- **Q3 (the margins, main question).** With the widths in section 4, is it worth computing Zn and Ge at all? Would you accept A, B, both or neither, and with what safety margin? Or should C come first?
- **Q4 (the references).** Do the search records, the vibrations or the pressures suggest that Li₇PS₆ or the host was not at its lowest arrangement? Which reference would you repeat first?
- **Q5 (the controls).** Zn (Li site by refinement, Härtel 2024) and Ge (P site) must fall on opposite sides by at least 0.30 eV or we stop. Is that still the right test?
- **Q6 (order of work).** The 0 K part of Zn and Ge is cheap (about 10 h). Would you compute it first and choose between A, B and C only if a metal lands inside the undecided range, or must the choice be fixed before any metal is seen?
- **Q7.** Anything else at P0 or P1.

## 7. What we checked ourselves

The values in section 2 were computed a second time from the raw pw.x outputs, with formulas written from the rules and not taken from the first program (`kb/reviews/claude_HB_repro_2026_12_30/reread.py`); the two agree within 10⁻⁶ eV. The program also replays the whole stage from the rules and refuses any record that the rules did not ask for.

## 8. Reply format and constraints

- First line: **GO / conditional GO / NO-GO** for computing Zn and Ge (if conditional, on which changes).
- Then findings P0–P2, each with the place, the concrete case that goes wrong and the smallest fix. Mark what you reproduced and what you only read, and for claims about papers say whether you saw the original page.
- Then short answers to Q1–Q7.
- Evidence as a ZIP (your reply as Markdown, scripts, outputs, `SHA256SUMS`).
- Do not run a machine-learned potential or DFT, do not submit any job, do not modify the repository.

## 9. Not in scope

Whether the metal dissolves at all, oxygen next to the metal, conductivity, moisture, interface reactions, metals that change valence, and the closed B and Nd records.
