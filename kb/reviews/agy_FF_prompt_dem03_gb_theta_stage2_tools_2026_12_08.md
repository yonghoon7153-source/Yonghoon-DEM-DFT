---
title: "FF 프롬프트 — DEM 요청문 03 트랙 A: θ 도구 (CSL 쌍결정 · UMA 몰이) · 2 단계 DFT 이완 도구 · ibb 잡 블록 반박 — 보낼 곳 = agy"
date: 2026-12-08
updated: 2026-12-08
tags: [review, wad, dem, grain-boundary, lpscl, uma, estimand-card, agy, prompt, letter]
letter: FF
track: wad
channel: agy
kind: prompt
status: 초안 — §4 (도구) · §5 (잡 블록) 를 도구 검토 뒤 채워 발송 · 보낼 곳 = agy (사용자 12-08 밤) · Codex 는 사용자가 원하면 같은 글
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM-DFT) · DEM 요청문 03 트랙 A (1저자 = 사용자). 대상 = θ 카드 `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json`
> (active · `D-2026-12-08-dem-req03-gb-theta-uma`) · 2 단계 = 카드 `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` 의 `⏩_개정_3_2026_12_08_결과_전` (+ `⏩_개정_4` D3 길) ·
> 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §12.
> 요청 계기: 사용자 12-08 밤 *'ibb 2잡 관련해서 agy 반박 받고 해도 되고'* — 비준 때 고른 θ ④ '반박 생략' 을 사용자가 풀었다 → ibb 잡 (θ 둘 · 2 단계) 은 이 반박의 처분 뒤에 낸다.
> 회신은 `agy_FF_reply_dem03_gb_theta_stage2_tools_2026_12_xx.md` (원문 보존 · `요청:` 역링크) · agy 판정은 ⚑보조 · 처분은 `claude_FF_reconcile_…`.
> ⛔ W 값 (1 단계 결과 · 문헌값) 은 싣지 않았다 — 도구 · 블록 리뷰에 필요 없다. 기계 이름 · 주소 · 계정 · 사람 이름은 뺐다. ⬇ 아래 **보내는 글** (영어) 만 발송한다.
> ⏳ 초안 (12-08 밤): §4 · §5 는 도구 두 갈래가 끝난 뒤 파일 · sha256 · selftest 수로 채운다 — 채우기 전에는 보내지 않는다.
> 질문 1 (두 입계 같음) 은 내 유도다 — 회전 쌍정은 법선 방향 2 회 나사로 두 입계가 이어지고, 극성 면 (111) · (112) 의 반사 쌍정은 이을 대칭이 없다. 맞으면 카드 ④ 문구가 회전 쌍정을 못 담고 (111) · (112) 반사 후보는 다 떨어진다 → 처분 때 사용자에게 묻는다.

---

**[LPSCl grain boundaries · tools before any run] Do the new tools and job blocks implement two pre-registered cards, with no choice left to tune after results?**

## 0. What we are asking

We study the grain-boundary separation work W_sep of Li₆PS₅Cl (argyrodite, F-43m), as an input for a discrete-element model of a composite electrode. The project owner fixed and approved two cards before any of the runs below:

- **θ card (UMA path).** Coincidence-site-lattice (CSL) bicrystals for three boundaries. They are screened with the machine-learned potential UMA and checked against DFT by numerical gates.
- **Stage-2 amendment.** DFT-relaxed W_sep for three Σ1 twins (rotation twins about the boundary normal) from a published DFT data set of LPSCl grain boundaries.

Stage 1 (one Σ1 twin, rigid separation, 17 DFT points) has finished. Its values are not in this letter. The review does not need them, and we keep them out of review letters.

**Nothing from the new tools has run.** Please review the tools and the job blocks before we submit them to a shared GPU cluster. Check that:

- (a) each tool does what the card says. In particular, look for a silent wrong path: the declaration is right, but the code does something else and raises no error;
- (b) every gate is fixed before results, no choice can be tuned after results, and outputs are sealed (their hash written down) before any comparison exists;
- (c) each comparison puts the reference and the target under the same constraints: the same geometry, lattice, area, opening distance and relaxation constraints for UMA and for DFT;
- (d) the job blocks stop at the first failure, cannot overwrite sealed outputs, and stay within the resource limits in §5.

For each question in §6, give a verdict (OK / change / ill-posed) and a severity:

- P0 = a reported quantity or a comparison is ill-defined, or a block could give a wrong result silently
- P1 = a result could be biased or misread
- P2 = clarity or robustness
- P3 = nit

## 1. System and design (as fixed in the cards)

- **Bulk.** Ordered Li₆PS₅Cl as in the published twin set (Cl on 4a, free S on 4c, ordered Li), a ≈ 10.08 Å. UMA and DFT both use this lattice. UMA's own equilibrium lattice is not used.
- **Boundaries (θ card).**
  - Σ3 (111) [1-10] 70.53°
  - Σ3 (112) [1-10] 109.47°
  - Σ5 (210) [001] 53.13°

  Each is built in two forms:
  - the rotation twin: grain 2 is grain 1 rotated by 180° about the boundary normal (the published form);
  - the reflection twin: the mirror image across the boundary plane.

  F-43m has no inversion, so the two forms are different boundaries.
- **Cell.**
  - A periodic bicrystal with two boundaries and no vacuum.
  - Each grain is at least 20 Å thick, cut in whole formula units, and both grains have the same thickness.
  - Primitive in-plane cells give about 104, 260 and 234 atoms.
- **Reported quantity.** W_sep = [E(open state, relaxed) − E(boundary state, relaxed)] / A, where A is the in-plane cell area. The open state is the boundary at the cell edge opened by 10 Å, with Cartesian coordinates kept.
- **UMA.**
  - uma-s-1p1 with the omat task, used alone (no D3 during relaxation).
  - Ions only, fixed cell, FIRE with fmax 0.02 eV/Å, at most 3000 steps.
  - No correction of UMA energies: no shift, scale or fit.
- **D3(BJ).**
  - Added after relaxation, to both UMA and DFT structures in the same way (PBE parameters, two-body).
  - Reported as a secondary quantity and kept outside every gate.
  - Structures are not re-relaxed with D3.
- **DFT.**
  - Quantum ESPRESSO 7.4.1 on GPU, PBE without vdW.
  - Ultrasoft pseudopotentials: GBRV v1.4 for Li, S and Cl; pslibrary 1.0.0 for P.
  - Cutoffs 52/520 Ry, Gaussian smearing 0.01 Ry, conv_thr 1e-8, local-TF mixing with β 0.2.
  - Relaxation: BFGS with forc_conv_thr 1.0d-3 Ry/Bohr (0.026 eV/Å) and etot_conv_thr 1.0d-5, fixed cell, tstress and tprnfor.
  - Dipole correction (dipfield, edir 3, eamp 0, region placed in the vacuum) in the open state only.
  - k = ceil(20 Å / |a_i|).
- **Stage 2 (three Σ1 twins).**
  - The boundary state starts from the published relaxed structure.
  - The open state starts from that structure, opened rigidly by 10 Å.
  - The first SCF of each relaxation is the rigid endpoint, so no separate rigid jobs are needed.
  - One twin is run in a 156-atom primitive cell instead of 312 atoms. Before that, we checked that an in-plane half translation maps every atom onto an atom of the same element (worst deviation 0.026 Å).

## 2. Building and selection rules (θ card §4, fixed before results)

1. **Stoichiometry.** Each grain is cut in whole formula units. Every PS₄ unit stays whole. No atom is deleted to fix a count.
2. **Terminations.** Every gap between layers that does not cut a PS₄ unit is a candidate.
3. **Dipole.** Only cuts whose formal-charge dipole in the open state, before relaxation, satisfies |p_z|/A ≤ 1×10⁻³ e/Å (Li +1, P +5, S −2, Cl −1) are kept. Polar cuts are discarded, not rescued by the dipole correction.
4. **Equal boundaries.** The two boundaries of the periodic cell must be related by a symmetry, within 0.05 Å. The card words this as "an in-plane two-fold axis, or a mirror on the boundary plane plus a translation".
5. **In-plane translation.** Rigid shifts on a grid of 0.5 Å or finer. A shift that puts atoms from different grains closer than 1.5 Å is discarded.
6. **Normal gap.** From −0.5 to +1.5 Å in 0.25 Å steps, by rigid single points.
7. **First pass.** The 10 lowest rigid energies are kept for each combination of form (rotation or reflection) and termination.
8. **Relaxation.**
   - Those 10 are relaxed with UMA.
   - The lowest 3 are re-relaxed at c ± 0.25 Å and c ± 0.5 Å, and a five-point quadratic is fitted.
   - One more relaxation is done at the fitted minimum.
9. **Selection.** The state with the lowest relaxed energy (lowest boundary energy σ) is chosen. Any state within 0.01 J/m² of it is reported as well, as a range. The lowest state is the representative.
10. **Open state.** The chosen state is opened by 10 Å and relaxed with the same settings.
11. **Near-boundary Li, S and Cl.** They inherit the grain arrangement and are only relaxed: no annealing and no swaps.
12. **Thickness probe (re-open rule).** Each grain is thickened by at least 5 Å. If |ΔW_sep| > 0.01 J/m², the thicker cell becomes the main cell.
13. **Self-test.**
    - Positive: the same builder must reproduce the three published Σ1 states, with RMSD ≤ 0.4 Å to the nearest candidate.
    - Negative: it must catch a missing atom, a cut PS₄, a polar cut, an overlapping shift, unequal boundaries and a wrong Σ.
    - Mutation tests for every check function.

## 3. Gates (fixed before results)

Every comparison is PBE to PBE: UMA alone against QE PBE. D3 stays outside the gates.

- **V1 (stage-1 geometries, rigid).** UMA single points on the 15 distinct stage-1 geometries (17 inputs; two probe points repeat δ 0 and δ 10). Pass if both hold:
  - |W_UMA − W_DFT| ≤ 0.05 J/m² at δ 10, against the DFT main k-mesh;
  - the RMSE of ΔE(δ)/A over the 15 points is ≤ 0.05 J/m².

  The UMA output is hashed, and the hash recorded, before it is compared with the DFT curve.
- **V2 (stage-2 twins, relaxed).** The same starting structures and the same procedure in UMA. Pass if |W_UMA − W_DFT| ≤ 0.05 J/m² for each twin.
- **V3 (Σ3 (111), relaxed).** DFT relaxation of the state UMA chose. Pass if |ΔW| ≤ 0.05 J/m².
- **V3b (selection check).** DFT single points on UMA's lowest three Σ3 (111) states. Pass if UMA's choice is the lowest of the three in DFT, or within 0.02 J/m² of it in σ.
- **Order.** Over all boundaries that have a DFT value, the UMA order must equal the DFT order. Pairs whose DFT difference is 0.10 J/m² or less count as ties and are left out.
- **Closing rule.** If any gate fails, the UMA path closes as "no θ series". It is not rescued by corrections, fine-tuning or another potential.
  - The DFT values (V3 and stage 2) and the gate table are still reported.
  - If V1 fails, the Σ3 (112) and Σ5 (210) sweeps stop; V3 continues.
- **DFT-side gates (V3 and stage 2).**
  - **R0, memory.** At most 23 GB per GPU, including the force allocation, from a formula fitted to the stage-1 measurement.
  - **R1, convergence.** "bfgs converged", the last SCF converged, and JOB DONE. One retry is allowed, from that step, with β 0.1.
  - **R2, residual force.** At most 0.026 eV/Å.
  - **R3, sign.** 0 < W^relax ≤ W^rigid + 0.01 J/m². A violation means we stop and check the settings.
  - **R4, normal pressure.** σ_zz² c / (2B) ≤ 0.01 J/m², with B = 21.7 GPa. If it is exceeded, two more c points are run for that boundary.
  - **R5, dipole record.** The result is flagged if the dipole-correction energy is above 0.005 J/m².
  - **Settings check.** |W^relax − published W| ≤ 0.10 J/m². This is not a verdict: if it is exceeded, we stop and look at the settings.
  - **Control job.** The first SCF of the first twin's two relaxations must reproduce the stage-1 δ 0 and δ 10 points within 2 meV per cell.

## 4. Tools

(도구 검토 뒤 채움 — 파일 · sha256 · 각 도구가 못 하는 것 · selftest 양성 / 음성 수 · 변이 결과)

## 5. Job blocks

(도구 검토 뒤 채움 — UMA 잡 (V1 단일점 → 봉인 · Σ3 (111) 훑기) · V3 잡 (UMA 가 고른 상태에서 · 훑기 뒤) · 2 단계 잡 사슬 · 자원 줄 · 멈춤 조건 · 봉인 순서)

## 6. Questions

1. **Equal boundaries (rule 4).** This is our own derivation; please check it.
   - For a rotation twin (180° about the normal), the two boundaries of a periodic cell are related by a two-fold screw along the normal, for any in-plane shift. They are not related by an in-plane two-fold axis.
   - For a reflection twin of a polar plane, no isometry relates them: one boundary is head-to-head and the other tail-to-tail. In -43m, (111) and (112) are polar and (210) is not.

   If this is right, (a) the card's wording of rule 4 misses the rotation-twin case, and (b) every reflection candidate on (111) and (112) fails rule 4. What should the rule say? What should be done with those reflection variants: exclude them with a record, use a different cell, or something else?
2. **Construction.** Is the construction complete for F-43m? For example, can the choice of which grain is rotated, or the polarity of ⟨111⟩, give distinct boundaries for the same Σ and plane that the enumeration would miss?
3. **Dipole filter (rule 3).** Is the formal-charge dipole of the open state, before relaxation, well defined and independent of the origin, as the tool computes it? Is 1×10⁻³ e/Å a sensible cut, or could it remove every termination of a boundary?
4. **Search (rules 5–9).** Is "10 lowest rigid → relax → 3 lowest re-relaxed in c → lowest σ" a reasonable search for the lowest-σ state of an ordered model? Are energies compared only between cells with the same atom count and the same bulk reference, so that the ranking is well defined?
5. **V1 sealing and definition.** Is the UMA output sealed before any comparison exists? Does V1 use exactly the same area and the same ΔE(δ)/A definition as the DFT readout? Is any choice left in V1 that could be made after seeing results: the reference point, the k-mesh of the DFT curve, or which 15 points?
6. **UMA ↔ DFT pairing (V2, V3).** UMA stops at fmax 0.02 eV/Å and DFT at 0.026 eV/Å. Both relax ions only, in the same fixed cell, from the same start. Is this pairing tight enough for a 0.05 J/m² gate?
7. **Dipole correction only in the open state.** The boundary state has no vacuum; the open state has vacuum and dipfield. Does this asymmetry bias W_sep? Is the placement of the dipole region in the vacuum robust as implemented?
8. **156-atom reduction.** Is it safe to impose the half-translation symmetry by reducing the cell, given that the relaxation then cannot break it? Is W per area unchanged?
9. **Control-job tolerance.** The open state now has dipfield, while stage 1 had none. Is 2 meV per cell the right tolerance for the control job?
10. **R3 and R4.** Is "W^relax ≤ W^rigid + 0.01 J/m²" a sound sign check? Is σ_zz² c / (2B) the right form of the pressure correction for a cell with two boundaries and a fixed in-plane lattice?
11. **Job blocks.** Is there any path in the blocks that continues after a failure, writes outside the job directory, overwrites a sealed output, or goes past the resource limits?
12. **Still tunable after results.** Which open choices must be fixed before the first run?

## 7. Not in scope

Absolute W_sep values, agreement with the published values as a verdict, normal stiffness and peak traction, the coupling into the discrete-element model, the stage-1 result, and low-angle boundaries.

---
_이 아래는 보내지 않는다 (기록)._ 회신 `agy_FF_reply_dem03_gb_theta_stage2_tools_2026_12_xx.md` · 처분 `claude_FF_reconcile_dem03_gb_theta_stage2_tools_2026_12_xx.md`.
