---
title: "FE 프롬프트 — Li₂S 양극 도핑 거르기 카드 (초안 개정 1 · 계산 0 건) 와 도구 계획 반박 — 보낼 곳 = agy"
date: 2026-12-08
updated: 2026-12-11
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, agy, prompt, letter]
letter: FE
track: li2s-cathode-doping
channel: agy
kind: prompt
status: 두 곳 회신 완료 — agy (12-08 · ⚑보조) + Codex (12-11 · 눈가림 독립 · NO-GO · P0 4 · P1 2 · codex_FE_reply_li2s_cathode_doping_card_2026_12_11.md) · 두 곳 처분표 claude_FE_reconcile_li2s_cathode_doping_card_2026_12_11.md (⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 (1저자 = 재민 · 사용자 = 계산 담당 · 계산 쪽 결정은 '사용자'). 대상 = 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json`
> (키 `초안_개정_1 (2026-12-08 · 비준 전 · 계산 0 건)` 과 본문의 '⏩ 초안 개정 1' 표지) · 결정 `D-2026-12-08-li2s-cathode-doping-screen` (**proposed**) ·
> 허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md` §5b · §6 · 문헌 판정 `litdb/comparison_vs_ours.md` §J-107 · J-108 · J-109.
> 요청 계기: 사용자 12-08 *'관련 코드 하기 전에 agy 반박 리뷰 받고'* — 코드는 이 반박의 처분 뒤에 쓴다.
> 회신은 `agy_FE_reply_li2s_cathode_doping_card_2026_12_xx.md` (kb/reviews) 로 원문 보존 (`요청:` 역링크) · agy 판정은 ⚑보조 · 처분은 `claude_FE_reconcile_…` · 반영은 비준 전 카드 정리로.
> ⛔ 우리 계산값은 없다 (계산 0 건). 문헌 수치는 소환값이라 방향 · 비만 실었다 · 기계 이름 · 주소 · 사람 이름은 뺐다. ⬇ 아래 **보내는 글** (영어) 만 발송한다.

---

**[Li₂S cathode doping · first round] A screening card written before any calculation: is every quantity well defined, can anything be tuned after results, and is the tool plan sound before we code it?**

## 0. What we are asking

The owner opened this track today. **Nothing has been computed**: no structures, no runs. Before we write any code, please review the card. Check:

- (a) every reported quantity is well defined in this system. Our rule: if several admissible states exist and there is no selection or aggregation rule, a scalar quantity is undefined.
- (b) every gate is fixed before results, and nothing can be tuned afterwards.
- (c) each comparison puts the reference and the target under the same constraints.
- (d) the tool plan in §5.

For each question in §6, give a verdict (OK / change / ill-posed) and a severity:

- P0 = a quantity or a comparison is ill-defined
- P1 = a result could be biased or misread
- P2 = clarity or robustness
- P3 = nit

## 1. System and design

- **Host.** Antifluorite Li₂S (Fm-3m: S on 4a, Li on tetrahedral 8c, octahedral 4b empty). Our own PBE-relaxed structure (Quantum ESPRESSO, GBRV ultrasoft v1.4, ecut 60/480 Ry).
- **Cell.** Primitive 3×3×3 (Li₅₄S₂₇, 81 atoms); one probe at 4×4×4 (192 atoms).
- **Methods.** Screening with UMA uma-s-1p1 (omat task); checks with QE PBE on GPU.
- **Cell policy.** Both methods use a fixed cell (each method's own undoped Li₂S lattice tiled 3×3×3). Ions-only relaxation, never variable-cell.
- **Charge.** Every cell is neutral and closed-shell. Aliovalent dopants are compensated by Li vacancies only; this is a declared model condition, not a claim about synthesis. There are no charged cells and no jellium: UMA has no charge, and the PBE checks use the same neutral cells.
- **Concentration.** One dopant (or one defect pair) per 3×3×3 cell, defined as the dilute limit: cation-site fraction 1/54, anion-site fraction 1/27. The papers' optimum compositions are stated in words; there is no concentration scan.
- **Reference dopants (stage 0), from three papers.**
  - Se_S (isovalent)
  - Cu_Li + I_S + V_Li
  - Zr_Li + 3V_Li and Zr_i(4b) + 4V_Li (same composition Li₅₀ZrS₂₇, two states)
- **Internal controls.** Cu_Li alone, and I_S + V_Li alone.
- **Screening set (stage 1).** About 20 dopants that are closed-shell in the lithiated state: Li-site M⁺ to M⁵⁺, and S-site Se, Te and halogens. Open-shell transition metals are excluded.

## 2. Reported quantities

All quantities are relative, between dopants.

- **E1, dissolution energy per dopant.** ΔE = [E(doped) + ν E(Li₂S) − N E(Li₂S) − E(precursor)].
  - Precursor = the phase of that element that coexists with Li₂S on the 0 K hull (Materials Project), relaxed with the same method.
  - Exchange phase = Li₂S.
- **E2, dopant–vacancy binding.** E(vacancy in the dopant's first shell) − E(vacancy at the farthest site in the same cell). Negative means trapping; the "far" distance is recorded with the value. Draft definitions for the harder cells:
  - Two defects + one vacancy (Cu/I): "first shell" means the first shell of Cu or of I; "far" means farthest from both. The Cu–I distance is enumerated as configurations.
  - Several vacancies (Zr + 3V, Zr(4b) + 4V): E2 = E(lowest searched configuration) − E(lowest configuration with every vacancy outside the dopant's first shell). It is not divided by the number of vacancies, and vacancy–vacancy distances are recorded.
- **E3, vacancy migration barrier.** NEB with one saddle, on three paths: within the first shell, first → second shell, and far.
  - Baseline = the far path in the same doped cell. An undoped neutral cell has no hole-free vacancy, so an "undoped barrier" is not defined here.
  - Several-vacancy cells: the hop of the vacancy closest to the dopant, in the lowest configuration.
- **E4, band-gap change (DFT only).** Δgap = gap(doped) − gap(undoped, same cell), from the VBM/CBM eigenvalues of a fixed-occupation nscf run. In-gap defect levels count as a gap reduction.
  - Computed in stage 0 for the lowest configuration of each of the four reference states, plus the undoped cell. Later, for top candidates and the two internal controls.
- **Undefined by declaration.** E2 and E3 for Se_S and for Cu_Li. These cells have no vacancy; removing a Li would leave a hole (open shell), which the card excludes.
- **Configurations.** Enumerated symbolically before any energy is computed. Per-configuration values are kept. A ranking uses the lowest searched configuration, worded as "lowest searched", never "global minimum".

## 3. Gates (all fixed before results)

**G0, UMA ↔ DFT (stage 0).** Reference set, 3–4 configurations each, plus the undoped cell.
- Force-vector RMSE ≤ 0.15 eV/Å, and relative-energy MAE ≤ 15 meV/atom (carried over from an earlier card in our project).
- The sign of E2 agrees for the three vacancy-containing references.
- One E3 path (Zr first shell): |UMA − DFT| ≤ 0.10 eV (proposed).
- If G0 fails: no UMA ranking, and the owner decides between direct DFT and stopping. Thresholds are never changed after a failure.

**G1, reference directions.** Directions only; no magnitudes are taken from the papers.
- Each test returns "agrees", "contradicts" or "undecidable", using a magnitude floor (proposed: |Δgap| ≥ 0.02 eV and |ΔE3(near − far)| ≥ 0.02 eV; the E2 threshold is −0.10 eV).
- **Zr** (whichever state is lower in the stage-0 DFT): (i) Δgap < 0; (ii) the lowest near path is below the far path. Lattice size, vacancy count and activation-energy numbers are not used. A contracting stress does not count as a failure.
- **Cu/I:** (i) the lowest near path is below the far path, or E2 ≥ −0.10 eV (no strong trapping); (ii) Δgap < 0.
- **Se:** E2 and E3 are declared undecidable. Se is the G2 positive control. Its stress sign and Δgap are recorded only.
- **Outcome.**
  - Pass: no "contradicts" for Zr and for Cu/I, and at least one "agrees" for each.
  - Any "contradicts": no new ranking, and the track closes with a record.
  - A reference with only "undecidable" results: the owner decides.

**G2, solid-solution flag.** E1 ≤ k_B T_ref ln(1/x), where x is the site fraction in the cell (1/54 or 1/27) and T_ref = 773 K, the highest anneal temperature among the three papers. This gives about 0.27 eV for a cation and 0.22 eV for an anion.
- Above the threshold: flagged as "separate-phase suspect". The value is kept but left out of the ranking.
- Se is a positive control. If Se fails, the threshold is not changed: G2 is dropped from the ranking and the owner decides.

**G3, convergence and cell.**
- Fixed cell, ions only. UMA fmax 0.05 eV/Å, 1500 steps.
- The stress sign is recorded.
- If a volume correction is needed, the pressure estimate ΔE_V ≈ −P²V/(2B) is used.

**G4, re-open rule.** The E2 of one reference (Zr) is computed once at 4×4×4. If |ΔE2| > 0.05 eV, E2 is redone at 4×4×4, or the owner closes the question by an explicit decision.

**Cost cap (stage 0).** Counted in jobs: at most 20 DFT single points, one NEB path, and for E4 four ionic relaxations plus five nscf runs. The cap is converted to GPU-hours after the first single point.

## 4. Literature context

These are recalled values from the papers: directions and ratios only, never our numbers.

- **Zr paper.**
  - Zr was assumed to sit on 8c; there is no direct site measurement.
  - The text says ionic (vacancy) compensation, but its DFT cell leaves extra electrons.
  - Ionic conductivity ×82 and electronic ×10³ or more (DC, pressed pellets).
  - If every nominal vacancy were free, the conductivity would be about 1200 times the measured value (our arithmetic). Binding or a higher barrier would have to close that gap.
- **Cu/I paper.**
  - Cu:I is fixed at 1:1. Vacancy compensation is assumed; the refined occupancies do not change with composition.
  - Electronic conductivity rises about seven orders.
  - Ionic conductivity was not measured. The DFT barriers do not state the cell, the compensation or the charge.
- **Se paper.**
  - Isovalent. Room-temperature ratios range from ×2 to ×16 depending on the method; there is no Arrhenius data.
  - By our reading, its DFT barrier and gap come from a mixed-atom (VCA-like) cell.
  - Assigning the whole DC ionic-conductivity ratio to the barrier gives about 28 meV, below the proposed 0.10 eV G0 tolerance.
- **All three.** The electronic side moved. In Zr and Cu/I it moved far more than the ionic side, which is why E4 was moved into stage 0.

## 5. Tool plan (before coding)

- **Extend existing tools rather than write new ones.**
  - Our dissolution-energy tool, written for an argyrodite host, moves to the Li₂S host with the same E1 rule: coexisting phase, polymorph window, relaxation with the same method.
  - Our substitution and vacancy placement tools.
  - UMA NEB through ASE.
- **Enumeration.** Symmetry-distinct placements in the 3×3×3 cell are listed and hashed before any energy is computed. The list is sealed together with the plan.
- **Gate code.**
  - The readout refuses to rank unless G0 and G1 pass as the card defines them.
  - An undefined quantity is written as "undefined", never as 0.
  - Magnitude floors are applied before signs are read.
- **Self-tests.** Every new path gets a self-test that includes negative cases: wrong composition, odd electron count (open shell), a charged cell, a missing configuration, and a threshold changed after sealing.
- **Stage-0 order.**
  1. UMA relaxation.
  2. DFT single points on the UMA structures.
  3. DFT relaxation of the lowest configuration.
  4. UMA single points on the DFT structures.
  5. E4 nscf.

## 6. Questions

1. **Well-definedness.** Under the draft definitions, are E2 and E3 well defined for (a) two defects plus one vacancy, and (b) three or four vacancies around Zr? If not, give the smallest selection or aggregation rule that makes them defined. Please answer with the rule, not a value.
2. **Far path as baseline.** Is the far path in the same 81-atom cell acceptable as "bulk-like" migration? It is at most half a cell from the dopant and, in Zr cells, close to other vacancies. Should the G4 probe also cover the far-path E3?
3. **Declared undefined.** Is it right to declare E2 and E3 undefined for Se_S and Cu_Li? The alternatives are borrowing a vacancy (for example Se_S + I_S + V_Li) or a neutral Frenkel pair.
4. **E1 reference phases.** Is there a trap in "the phase that coexists with Li₂S on the 0 K hull"? In particular:
   - Zr: ZrS₂ versus Li–Zr–S ternaries;
   - Cu/I: CuI does not coexist, so the exchange goes to LiI plus a Cu sulfide;
   - Se: Li₂Se.
   Is the 773 K ideal-solution threshold sensible as a flag?
5. **G0 sufficiency.** Are force and energy agreement, the E2 sign and one E3 path enough to trust UMA for Zr 4d, Cu 3d¹⁰, I and Se? Is anything missing, such as E1 agreement or the 8c-versus-4b order for Zr?
6. **G1 design.** Is the three-valued test with these magnitude floors sound? Given how weak the literature evidence is, is "any contradiction → close" too strict or too lenient?
7. **E4 without +U.** Is the change in fixed-occupation PBE gap meaningful for Zr (empty 4d) and Cu (filled 3d)? We use only the direction. Could even the direction flip with +U or a hybrid functional?
8. **Fixed cell.** Both methods use their own undoped lattice and relax ions only. Is recording the stress sign enough, or must E1 be pressure-corrected?
9. **Tool plan.** Is there a trap in the enumeration, the sealing or the gate code that you would fix before we write it? What must the self-tests catch?
10. **Still tunable after results.** Which open choices must be fixed before the first run? The open ones are: the G0 E3 tolerance, the G1 floors, the G2 threshold, the number of stage-2 candidates, and the machine.

## 7. Not in scope

Absolute conductivity, absolute diffusion coefficients, solubility limits, the first-charge activation potential (a hole state), interfaces and electrode composites, and agreement with literature values.

---
_이 아래는 보내지 않는다 (기록)._ 회신 `agy_FE_reply_li2s_cathode_doping_card_2026_12_xx.md` · 처분 `claude_FE_reconcile_li2s_cathode_doping_card_2026_12_xx.md`.
