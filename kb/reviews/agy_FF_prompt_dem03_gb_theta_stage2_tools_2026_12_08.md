---
title: "FF 프롬프트 — DEM 요청문 03 2 단계 (Σ1 쌍정 DFT 이완) 도구 · R0 탐침 · ibb 잡 블록 반박 — 보낼 곳 = agy (지금) · Codex (사용자가 말할 때 · 같은 글) · θ 는 FG 로 옮김"
date: 2026-12-08
updated: 2026-12-09
tags: [review, wad, dem, grain-boundary, lpscl, uma, estimand-card, agy, prompt, letter]
letter: FF
track: wad
channel: agy
kind: prompt
status: 초안 (12-09 다시 씀 · 범위 = 2 단계만 — θ 개정 2 ⑧ 로 FG 에 나눔) — §4 (도구) · §5 (잡 블록) 를 에이전트 B 결과 리뷰 뒤 채워 발송 · 보낼 곳 = agy 반박창 (지금) · Codex 는 토큰이 열려 사용자가 말할 때 같은 글
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM-DFT) · DEM 요청문 03 트랙 A (1저자 = 사용자). 대상 = 분리 카드 `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` 의 `⏩_개정_3` (2 단계) · `⏩_개정_4` (D3 길) · `⏩_개정_5_2026_12_09_결과_전` (이완 길) +
> θ 카드 `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` `⏩_개정_1` 의 B (DFT 쪽 게이트 R0–R5) · 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §12–§15.
> 12-09 다시 씀: 12-08 초안은 θ 도구와 2 단계를 한 글에 담았다 → θ 개정 2 (`D-2026-12-09-dem-req03-gb-theta-uma-amend2`) ⑧ '반박을 둘로' 에 따라 **이 글 = 2 단계만** · θ 개정 2 도구는 FG.
> 보내는 곳: 지금은 **agy 반박창** (실무 세션과 다른 새 창) 에만 · **Codex 는 토큰이 안 열려 사용자가 '하라' 고 할 때 같은 글** (사용자 12-09). 서로의 판정문은 안 붙인다.
> 회신 `agy_FF_reply_dem03_gb_stage2_tools_2026_12_xx.md` · (뒤에) `codex_FF_reply_…` (원문 보존 · `요청:` 역링크) · agy 판정은 ⚑보조 · 처분 `claude_FF_reconcile_…`.
> ⛔ W 값 (1 단계 결과 · 문헌값) 은 싣지 않았다 · 기계 이름 · 주소 · 계정 · 사람 이름은 뺐다 · ⬇ 아래 **보내는 글** (영어) 만 발송한다 · ⏳ §4 · §5 는 B 결과로 채운 뒤에만 보낸다.

---

**[LPSCl grain boundaries · stage-2 tools before any run] Do the stage-2 DFT relaxation tools, the memory probe and the job blocks implement the pre-registered card, with no choice left to tune after results?**

## 0. What we are asking

We compute the grain-boundary separation work W_sep of Li₆PS₅Cl (argyrodite, F-43m) as an input for a discrete-element model of a composite electrode.
Stage 1 (one Σ1 twin, rigid separation, 17 DFT points) has finished; its values are not in this letter. Stage 2 is the DFT-relaxed W_sep of three Σ1 twins (rotation twins about the boundary normal) taken from a published DFT data set.
The project owner fixed and approved the stage-2 card and its amendments before any stage-2 run.

**No stage-2 energy has been computed.** A short memory probe may have run (it keeps no energies). Please review the tools and the job blocks before we submit them to a shared GPU cluster. Check that:

- (a) each tool does what the card says. In particular, look for a silent wrong path: the declaration is right, but the code does something else and raises no error;
- (b) every gate is fixed before results, no choice can be tuned after results, and inputs and outputs are sealed (hash written down) before any comparison exists;
- (c) each comparison puts the two sides under the same constraints (same geometry, lattice, area, opening distance, relaxation constraints, and the same treatment of the dipole correction);
- (d) the job blocks stop at the first failure, cannot overwrite sealed inputs or outputs, and stay within the resource limits in §5.

For each question in §6, give a verdict (OK / change / ill-posed) and a severity: P0 = a reported quantity or a comparison is ill-defined, or a block could give a wrong result silently · P1 = a result could be biased or misread · P2 = clarity or robustness · P3 = nit.

## 1. Design (as fixed in the card)

- **Systems.** Three Σ1 twins from the published set: 010_0.25, 111_0.45 and 110_0.47 (156–208 atoms). The 111 twin is run in a 156-atom primitive cell instead of 312 atoms: an in-plane half translation maps every atom onto an atom of the same element (worst deviation 0.026 Å); the structure is pair-averaged to make that symmetry exact (at most 0.0131 Å per atom), and the relaxation keeps it.
- **Reported quantity.** W_sep^relax = [E(open state, relaxed) − E(boundary state, relaxed)] / A, with A the in-plane cell area. The boundary state starts from the published relaxed structure. The open state starts from it with the boundary at the cell edge opened rigidly by 10 Å (Cartesian coordinates kept). Both relax ions only, in a fixed cell.
  W_sep^rigid = ΔE(δ = 10 Å) / A from rigid single points without the dipole correction (as in stage 1). For 010 the stage-1 curve gives it; for 111 and 110 two rigid points (δ 8 and 10 Å) are added.
- **Chains.** 010: boundary relax → open relax. 111 and 110: rigid points δ 8 and δ 10 → boundary relax → open relax. After the boundary relax, a stress SCF (one SCF with tstress on the relaxed boundary state) is made as a follow-up folder, because the runner cannot splice positions.
- **DFT settings.** Quantum ESPRESSO 7.4.1 on GPU, PBE without vdW. Ultrasoft pseudopotentials: GBRV v1.4 (Li, S, Cl) and pslibrary 1.0.0 (P). Cutoffs 52/520 Ry, Gaussian smearing 0.01 Ry, conv_thr 1e-8, local-TF mixing β 0.2, k = ceil(20 Å / |a_i|).
  Relaxation: BFGS, forc_conv_thr 1.0d-3 Ry/Bohr (0.026 eV/Å), etot_conv_thr 1.0d-5, nstep 200, fixed cell, tprnfor, no tstress during the relaxation.
  Dipole correction (dipfield, edir 3, eamp 0, region in the vacuum) in the open state only. Rigid points: no dipole correction.
- **D3(BJ).** Added after relaxation to the PBE structures (PBE parameters). Secondary quantity, outside every gate; no re-relaxation with D3.

## 2. Gates (fixed before results)

- **R0, memory.** Per-GPU memory M(N) = E_pw(N) + 1.7 GB ≤ 23 GB, where E_pw(N) is pw.x's "Estimated max dynamical RAM per process" for that input at that GPU count N (plane-wave parallelisation, one rank per GPU). E_pw is measured by a short probe job (≤ 6 min per step; it stops each step early and keeps no energies). If the probe's measured plateau + 1.1 GB is larger, that is used. Start with N = 3; if exceeded, N = 4; if still exceeded, stop and ask. The 1.7 and 1.1 GB terms come from the stage-1 two-GPU run (force-step increment 0.92–1.10 GB per GPU).
- **R1, convergence.** "bfgs converged", the last SCF converged, and JOB DONE. One rerun is allowed: the last complete ATOMIC_POSITIONS is spliced into the input (verified: atom count, element order, unchanged cell, finite coordinates), mixing β 0.1, everything else identical, fresh BFGS history, new sealed folder. SCF points rerun from scratch with β 0.1. A second failure means no value for that boundary.
- **R2, residual force.** The QE criterion: the largest force component |F_i,α| ≤ 0.026 eV/Å. The largest vector magnitude is recorded only.
- **R3, sign.** 0 < W^relax ≤ W^rigid + 0.01 J/m². A violation means stop and check the settings (not a verdict).
- **R4, normal pressure.** σ_zz from the stress SCF; correction σ_zz² c / (2B) with B = 21.7 GPa. If it exceeds 0.01 J/m², two more cells at c × (1 ± 0.01) (uniform z scaling keeping fractional coordinates, ions-only relax) and a quadratic fit of E(c) over the three points; W is reported before and after. If the stress SCF fails for memory, it is rerun once with N = 4.
- **R5, dipole record.** The dipole-correction energy of the open state is recorded; flag if above 0.005 J/m².
- **G2, plateau (111, 110).** |ΔE(10)/A − ΔE(8)/A| with the stage-1 G2 thresholds.
- **Control pairs (total energies, |ΔE| ≤ 2 meV per cell, else stop and check the settings).** 010: first SCF of the boundary relax ↔ stage-1 δ 0; first SCF of the open relax (with dipole correction) ↔ stage-1 δ 10 (without). 111 and 110: first SCF of the open relax (with) ↔ the same system's δ 10 rigid point (without). The dipole-correction energy goes to R5 and is not subtracted.
- **Settings check.** |W^relax − published W| ≤ 0.10 J/m²; not a verdict — if exceeded, stop and check the settings.
- **111 symmetry.** The memory probe reports the number of symmetry operations QE finds. If QE finds no symmetry where the pair-averaged structure intends one, stop and ask.

## 3. What is sealed when

Inputs are written with SHA256SUMS (inputs, manifest, R0.txt) and a pseudopotential hash file. R0.txt starts with "none" for every GPU count. After the probe, a fill command copies the probe's final line into R0.txt and reseals; it refuses if the probe ran on inputs whose hashes differ, if the final line is missing, or if the GPU count does not match. The runner refuses to start (exit 5) if R0.txt has no passing line for its GPU count, and refuses (exit 3) if any sealed file changed.

## 4. Tools

⏳ (B 결과 리뷰 뒤 채움 — 파일 · sha256 · 각 도구가 못 하는 것 · selftest 양성 / 음성 수 · 변이 결과 · 입력 폴더 셋의 SHA256SUMS 해시)

## 5. Job blocks

⏳ (B 결과 리뷰 뒤 채움 — R0 탐침 블록 (010 · 111 = 3 GPU · 110 = 3 과 4 GPU · PROBE=1) · 탐침 회수 → R0 채움 → 다시 봉인 · 2 단계 제출 블록의 꼴 · 자원 줄 (qos 5 GPU · 한 노드 · GPU 마다 CPU 4–8 · 6 일) · 멈춤 조건 · 가짜 HOME 시험 결과)

## 6. Questions

1. **R0 (memory).** Is "pw.x estimate at the actual GPU count + 1.7 GB, cross-checked with the probe plateau + 1.1 GB" a sound way to bound per-GPU memory for 3–4 GPUs, when the 1.7 / 1.1 GB force-step terms were measured on 2 GPUs? Could the force allocation scale with N in a way this misses?
2. **Dipole correction and the rigid points.** W^rigid comes from points without the dipole correction; the open relax has it. Is it consistent to report W^relax and W^rigid side by side, and to use the no-correction δ 10 point in the control pair? Is 2 meV per cell the right tolerance?
3. **R1 rerun.** Can the verified-carry splice with β 0.1 and a fresh BFGS history land in a different local minimum in a way that should be flagged, rather than treated as the same boundary?
4. **R2.** Component criterion (QE) versus vector magnitude: is gating on the component and recording the magnitude correct?
5. **R4.** Is σ_zz² c / (2B) the right correction for a periodic cell with two boundaries and a fixed in-plane lattice? Is the c × (1 ± 0.01) quadratic fallback well posed?
6. **111 reduction.** Is the 156-atom primitive cell with pair-averaged exact symmetry safe? Is W per area unchanged, and is the probe's symmetry count a sufficient check?
7. **Order.** The stress SCF is a follow-up folder made after the boundary relax (the card listed boundary relax → stress SCF → open relax). Does the changed order create any dependency problem?
8. **Sealing.** Is there any path where a probe of different inputs, or a stale R0 line, could let a run start?
9. **Job blocks.** Is there any path that continues after a failure, writes outside the job directory, overwrites a sealed input or output, or exceeds the resource limits?
10. **Still tunable after results.** Which open choices must be fixed before the first run?

## 7. Not in scope

Absolute W_sep values, agreement with the published values as a verdict, normal stiffness and peak traction, coupling into the discrete-element model, the stage-1 result, the θ (CSL) path (a separate request), and low-angle boundaries.

---
_이 아래는 보내지 않는다 (기록)._ 회신 `agy_FF_reply_dem03_gb_stage2_tools_2026_12_xx.md` · (사용자가 말할 때) `codex_FF_reply_…` · 처분 `claude_FF_reconcile_dem03_gb_stage2_tools_2026_12_xx.md`. 12-08 초안 (θ + 2 단계 한 글) 은 git 기록에 있다.
