---
title: "HF 프롬프트 — 소듐 전해질의 음극 쪽에서 카보네이트와 PF₆⁻ 는 어떤 차례로 깨지나 — 계산 전의 설계 검토 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-30
updated: 2026-12-30
tags: [review, sib, sodium-ion, reduction, orca, sei, codex, agy, prompt, letter]
letter: HF
track: SIB
channel: codex
kind: prompt
status: 회신 둘 반입 (agy 12-31 17:25 보조 · Codex 18:05 · 둘 다 NO-GO) · 대조표 claude_HF_reconcile_sib_reduction_order_card_2026_12_31.md · 사용자가 다섯 칸과 개정 1 을 정한다 · 기준 커밋 7f405becf · 결과로 쓰는 계산 0 건 (설계하며 본 것은 본문 3 절) — 본문 sha256 e86b461f3cab1a503afdc2c72e8a2d46bdfba0b1e3681f3b889a401a8d63846d
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = SIB (1저자 = 진홍 · 계산 담당 = 사용자). 대상 = 카드 `db/properties/sib_reduction_order_estimand_2026_12_30.json` (proposed) · 도구 `tools/sib/red_orca.py` · 시작 구조 `db/inputs/sib_reduction_2026_12_30`.
> 근거 논문 = `db/properties/sib_reduction_order_estimand_2026_12_30.json`
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_HF_reply_sib_reduction_order_card_2026_12_xx.md` · `agy_HF_reply_sib_reduction_order_card_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 ·
> 두 회신을 함께 반입한 뒤 대조표 `claude_HF_reconcile_sib_reduction_order_card_2026_12_xx.md` · 엇갈린 칸은 사용자에게 묻는다. 회신은 2 단계 (찬 껍질) 를 시작하기 전에 반영한다. 1 단계의 결과를 보기 전에 온 지적만 판정 규칙에 넣는다.

---

**[Sodium electrolyte · in what order do carbonates and PF₆⁻ break at the anode · HF] Is this design sound before we spend a week of CPU time on it?**

We are sending this same text to two independent reviewers. If the other reviewer's reply is already in `kb/reviews/`, please do not open it.

## 0. What we are asking

We want to say which molecule of a carbonate electrolyte with a sodium salt breaks first when the anode potential goes down. No result exists yet. The rules below are fixed before any result, and we can still change them. Please tell us whether the quantity is well defined, whether the method can measure it, and what would make the answer wrong without anyone noticing.

- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **baseline commit `7f405becf`**.
- **Read:** the card with all rules, `db/properties/sib_reduction_order_estimand_2026_12_30.json` (Korean) · the program that runs and reads the jobs, `tools/sib/red_orca.py` · the maker of the start structures, `tools/sib/red_starts.py` · the sealed start structures, `db/inputs/sib_reduction_2026_12_30`.
- **Try it** (seconds, no ORCA needed): `python3 tools/sib/red_orca.py --selftest` · `python3 tools/sib/red_orca.py check db/inputs/sib_reduction_2026_12_30`

## 1. The reported quantity

One electron goes to a molecule X that sits next to Na⁺. We name five states of the same cluster, and we assign them from the finished geometry and the Löwdin spins, never from the name of the start:

| State | Meaning |
|---|---|
| p | before the electron (charge +1) |
| a | electron on Na⁺ (the ion becomes an atom; a different reaction, not used) |
| b | electron on the carbonyl, all bonds intact |
| t | transition state for breaking one bond (one per bond) |
| o | that bond broken |

- E₁ = −[G(b) − G(p)]/F − 1.73 V (Na/Na⁺; 1.40 V for Li/Li⁺).
- **Step 1, taking the electron:** U₁ is the potential at which the barrier (λ + ΔG)²/4λ equals δ, so U₁ = E₁ + 2√(λδ) − λ. λ is the inner part (energy of the +1 cluster at the geometry of b, minus p) plus an outer part of 0.5 or 1.0 eV that we *assume* to be the same for every molecule.
- **Step 2, breaking the first bond:** U₂ = −[max(G(t), G(b)) − G(p)]/F − 1.73 V + δ, for the easiest bond.
- δ = (k_BT/e) ln(k_BT/(h · 1 s⁻¹)) = 0.757 V. It is repeated for 10⁻² s⁻¹.
- **Onset** U_on = min(U₁, U₂), the potential at which the slower of the two steps reaches 1 s⁻¹. **Only differences between molecules are used.** PF₆⁻ enters through t alone, in two clusters with the same charge as the others: [Na₂PF₆]⁺ and the paired [Na₃(PF₆)₂]⁺.

## 2. How it is computed

- **Panel:** EC, PC, FEC, VC, DMC, EMC and PF₆⁻ with Na⁺; EC and FEC also with Li⁺, to meet measured data. It is a general panel, not the composition of one electrolyte.
- **Stage 1:** [Na(X)]⁺ and the two salt clusters, 171 start structures in all, bare molecules included. **Stage 2:** the same bonds in a filled first shell, [Na(X)(EC)₃]⁺. A sentence about the order needs both stages.
- **Geometry, frequencies, transition states:** ωB97X-D4/def2-SVPD in C-PCM. **Energies:** ωB97X-V and M06-2X-D3(0) with def2-TZVPPD in C-PCM. One dielectric constant for all molecules (30), repeated with 10 and 65.
- **Basis on the ion:** only the core functions of def2-TZVPP (for Na, without the diffuse 3s and 3p functions). This keeps the electron from settling on the ion. The effect is measured on every state with the full basis.
- **Reference:** DLPNO-CCSD(T)/aug-cc-pVTZ plus the MP2 step from triple to quadruple zeta, gas phase, for EC, FEC and EMC.
- **Transition states:** each bond is stretched from b and closed again from o with a cheap method (g-xTB). The structures on both sides of the crossing are the starts for DFT.

## 3. What we saw while designing (not results, not used for the verdict)

Single points with M06-2X-D3/def2-SVPD and C-PCM 30 on g-xTB geometries, electronic energy, kcal/mol relative to p:

- EC: b −45.8, a −46.6. The published values are −51.61 and −52.65 (`kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`), so the two states are close there as well.
- FEC: b −52.3. FEC minus EC is 0.29 V in E₁; the same published difference is 0.30 V. It stays at 0.29 V for dielectric constants 10 and 65.
- Taking the diffuse functions off Na changes b − p by 0.15 kcal/mol for EC and 0.13 for FEC.
- **Our own mistake, now fixed.** g-xTB with a continuum solvent put Na⁺ next to the carbonyl *carbon*. On those shapes a looked 14.5 kcal/mol lower than b. DFT puts Na⁺ at the oxygen, 12 kcal/mol lower. The starts are now made in the gas phase, and every one is checked for an O or F contact.

## 4. Gates and verdict, fixed before the results

- **G0:** four bare molecules reproduce the published M06-2X potentials (`zhang2022_redox20_li_battery_solvent_redox_potential_functional_benchmark`) within 0.08 V.
- **Ion basis:** the core-only basis changes no b − p or t − p by more than 0.05 V.
- **G2:** differences between molecules agree with the reference within 0.10 V. A functional that fails is dropped. If both fail, we stop.
- **G3:** with Li⁺, FEC starts above EC (measured: 1.2 against 0.8 V in dQ/dV, 1.4 against about 0.7 V in CV; sign only). EC starts at the same absolute potential with Na⁺ and Li⁺ within 0.15 V.
- **G4 and G5:** one imaginary mode, named after the bond that moves most; the ion touches an O or F.
- **"X breaks before Y"** only if the difference in stage 2 exceeds 0.15 V and its sign is the same for both functionals, three dielectric constants, two outer λ, two rates and both stages. Otherwise: "this calculation does not separate them".

**Expected answer, written before the results:** FEC 0.3 – 0.6 V above EC and PC. EC and PC within 0.1 V. EMC and DMC 0.1 – 0.4 V below the cyclic ones. VC near FEC or a little lower. The salt after the carbonates because of a high P–F barrier, the paired cluster ahead of the single one.

## 5. What the literature says, including against us

- Lowest state on Na⁺, not on the molecule: `kumar2016_ec_vc_fec_reduction_na_ion_sei_dft`. CCSD(T) for EC with Li⁺ puts the carbonyl state 4.65 kcal/mol lower: `debnath2023_ccsdt_li_ec_decomposition_reaction_energy_functional_benchmark`.
- With Li⁺ in the middle, the reduction energy of an EC cluster in a continuum stays within 0.02 eV from four to twenty EC molecules: `eilmes2022_explicit_hybrid_solvent_ec_reduction_potential`.
- **Against us on the salt:** `delp2016_reduction_oxidation_stability_electrolytes_additives_cv_qc` computes 1.61 V for paired LiPF₆ losing LiF and reads a shallow wave at 1.7 V in the CV as this reaction, ahead of FEC (1.4 V) and EC (about 0.7 V). `wu2023_edl_multicomponent_electrolyte_reduction_sei_li` gives −0.65 V for free PF₆⁻, far behind. We therefore report the two salt clusters separately.
- **Against us on the solvents:** `okuno2016_fec_reductive_decomposition_lif_glue_dft` argues that FEC is not always reduced first, because the cation prefers EC in its shell. `liu2017_ec_pc_vc_es_ps_fec_reduction_na_dft` gives VC > PC > EC.

## 6. Questions

Please answer each with a verdict, the reason, and how sure you are.

- **Q1.** Is U_on a fair measure of "which breaks first"? Is taking the minimum of the two steps right, and is it fair to compare the salt, which has only the second step?
- **Q2.** Is it legitimate to keep the electron off the ion by removing basis functions? Would constrained DFT, ΔSCF or something else be safer, and could our check with the full basis miss a failure?
- **Q3.** Does one shell of [Na(X)(EC)₃]⁺ plus a continuum answer the question for a mixed electrolyte with a few per cent of additive? What must be added before the words "in the electrolyte" are allowed?
- **Q4.** Some molecules may lose a bond in the same step in which they take the electron. We then give no value and build a supplementary set. Is that enough, or should the concerted path have its own expression from the start?
- **Q5.** Are the levels good enough for *differences between bonds of different kinds* (C–F, alkyl C–O, carbonyl C–O)? Is a gas-phase reference on three molecules a sufficient check?
- **Q6.** The outer λ is the same for every molecule. Can that alone create or hide a difference of 0.15 V?
- **Q7.** Are the threshold (0.15 V), the gates and the sign rule strict enough, or too strict to ever give an answer?
- **Q8.** Which transition states are we most likely to miss with these starts, and which start would you add?
- **Q9.** Has someone already published this order for Na⁺ with the position of the electron checked? Please name the paper that contradicts us most.
- **Q10.** Please read `tools/sib/red_orca.py`. Where could it give a wrong value without an error?

**Overall:** GO, GO with changes, or NO-GO for stage 1, and separately for stage 2.
