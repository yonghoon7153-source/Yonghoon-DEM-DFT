---
title: "FF 프롬프트 — DEM 요청문 03 2 단계 (Σ1 쌍정 DFT 이완) 도구 · R0 탐침 · ibb 잡 블록 반박 — 보낼 곳 = agy (지금) · Codex (사용자가 말할 때 · 같은 글) · θ 는 FG 로 옮김"
date: 2026-12-08
updated: 2026-12-11
tags: [review, wad, dem, grain-boundary, lpscl, uma, estimand-card, agy, prompt, letter]
letter: FF
track: wad
channel: agy
kind: prompt
status: Codex 회신 수령 2026-12-11 (agy 반박 생략 · Codex 독립 NO-GO · P0 5 · P1 1 · codex_FF_reply_dem03_gb_stage2_tools_2026_12_11.md · 처분표 claude_FF_reconcile_dem03_gb_stage2_tools_2026_12_11.md ⚑ agy 정리)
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
> ⛔ W 값 (1 단계 결과 · 문헌값) 은 싣지 않았다 · 기계 이름 · 주소 · 계정 · 사람 이름은 뺐다 · ⬇ 아래 **보내는 글** (영어) 만 발송한다 · §4 · §5 는 B 결과 (4b3000fb1) 로 채웠다 (12-09).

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

All files are in the repository at the commit we will submit from (stage-2 tool commit 4b3000fb1). sha256 (first 16 hex digits):

| File | sha256 | Role |
|---|---|---|
| tools/wad/gb_rigid_separation.py | 15b24a97b44b9c0d | builds the sealed inputs (prepare --relax · --rerun · --stress · --cscan), fills R0 from a probe (r0-fill), reads results (read --relax · --stress_dir · --cscan_dir) |
| tools/wad/run_gb_relax_ibb.sbatch | f39bac4b637808da | Slurm runner for one input folder (one boundary chain); PROBE=1 mode for the memory probe |
| tools/lib/qe_gpu_runtime.sh | de3a046e89552644 | QE GPU runtime from the binary's links (ldd) |
| tools/electronic/watch_qe_chain_ibb.sh | 352b748219bd0881 | monitor screen (steps, SCF/BFGS progress, GPU memory, stop reasons) |
| tools/wad/test_run_gb_relax_ibb.sh | 61c704f23f673749 | runner test with a fake pw.x / Slurm |
| tools/wad/gb_relax_mutations.py | 2018e785f0e0b8ef | mutation tests (break one check at a time; a test must turn red) |
| tools/wad/test_r0probe_block.sh | faed931673655f05 | fake-HOME test of the probe job block (§5) |

- **Inputs.** db/inputs/dem_req03_gb_relax_2026_12_08/{010_0.25, 111_0.45, 110_0.47}: 010 = 01 boundary relax · 02 open relax; 111 and 110 = 01 rigid δ 8 · 02 rigid δ 10 (SCF, no dipole correction) · 03 boundary relax · 04 open relax. Each folder has manifest.json, R0.txt (every GPU count "none" until the probe), SHA256SUMS (inputs · manifest · R0.txt) and PSEUDO_SHA256.
  sha256 of the three SHA256SUMS files: 010 fe758b1e… · 111 52204be3… · 110 752389e1… (full values in the job block).
- **Tests (rerun by us at that commit).** gb_rigid_separation selftest 52/52 · relax 156/156 · relax (amendment 5) 146/146 (with a D3-capable Python 56/56 · 158/158 · 146/146) · mutation-tool selftest 36/36 · runner test 126/126 · monitor selftest 116/116 · sealed stage-1 runner test 36/36 · θ-tool regression 147/147 and 110/110.
- **Mutations (all P0/P1 paths, full set).** 875 of 892 mutants turn a test red. The 17 that stay green are recorded with reasons in the tool's docstring: 12 are equivalent (epsilon thresholds, four slope thresholds of 1e-9 in the c-scan fit, two QE line formats, a dipole-region min, |Δz|, one boolean) and 5 are unreachable (four in reduce_by_translation, one dipole-region branch).
- **What the tools cannot do (from their docstrings).** The runner does not splice positions, so the stress SCF and the c-scan are follow-up folders. There is no rerun path for the stress SCF or the c-scan points (--rerun accepts relax only). prepare --relax does not delete stale NN_*.in from the output folder (the runner refuses inputs outside SHA256SUMS). The probe measures memory only up to the force allocation. Reads do not resubmit anything.

## 5. Job blocks

- **Memory probe (now, before this review is answered — owner's decision; it keeps no energies).** Four jobs: r0p010 (010, 3 GPUs) · r0p111 (111, 3) · r0p110a (110, 3) · r0p110b (110, 4). Each uses PROBE=1, 4 CPU cores per GPU, one node, a 2 h limit, the 5-GPU QOS (so the jobs run one after another), and steps of at most 360 s.
  Before any sbatch, the block checks four things and stops at the first failure: (1) the worktree is at the branch tip; (2) the three SHA256SUMS files match the reviewed hashes, every input matches its SHA256SUMS, and the pseudopotentials match PSEUDO_SHA256; (3) no job with the same name is queued; (4) if one sbatch fails, no later job is submitted.
  Fake-HOME test: 15/15. Cases: new worktree, existing worktree, same-name job, wrong pseudopotential, inputs changed upstream, local edit to R0.txt, missing branch, second sbatch failing. Block mutations 5/5 red.
- **After the probe.** The small probe files (r0_probe.txt, SHA256SUMS, *.probe.out, chain.log, gpumem.csv) are copied back. `r0-fill --probe <probe folder> --dir <input folder> --ngpu N` fills R0.txt and reseals. It refuses on mismatched input hashes, a missing final line, or a wrong N. The fill is committed.
- **Stage-2 jobs (after this review's disposition).** gbrlx010 → gbrlx111 → gbrlx110, one at a time. Each uses N GPUs from R0.txt, 4–8 CPU cores per GPU, one node and a 6-day limit, with the same four checks against the post-fill hashes and its own fake-HOME test. Resume after a time limit or a node failure: RUN_DIR=<old folder> (finished steps are skipped; an unfinished step restarts from the beginning).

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
11. **Open implementation choices (recorded; the owner decides — please comment).**
    (i) The 111 symmetry check counts QE's symmetry operations. In the 156-atom cell the half translation is a lattice vector, so QE is expected to find no operation; "intended symmetry not found" therefore cannot occur for this input. Does the check still make sense, or did it assume the 312-atom cell?
    (ii) Rerun rules: "once" is counted per folder (boundary chain); a relax that stopped in its first SCF restarts from the original coordinates; non-finite, non-F-format or truncated position blocks are skipped (count recorded).
    (iii) W^rigid for 010 = stage-1 δ 10 − δ 0 (alternative: stage-1 δ 10 − stage-2 boundary first SCF; the control pair bounds their difference by 2 meV per cell).
    (iv) When R4 flags, the value handed on is the uncorrected relaxed W, with the c-scan value beside it. Should the corrected value be handed on instead? A c-scan minimum outside ±1 % is an extrapolation.
    (v) A memory failure of the stress SCF needs a 4-GPU probe and fill for that folder first, because its R0.txt is copied from the parent folder.
    (vi) No rerun path for stress / c-scan SCFs (decide if it happens).

## 7. Not in scope

Absolute W_sep values, agreement with the published values as a verdict, normal stiffness and peak traction, coupling into the discrete-element model, the stage-1 result, the θ (CSL) path (a separate request), and low-angle boundaries.

---
_이 아래는 보내지 않는다 (기록)._ 회신 `agy_FF_reply_dem03_gb_stage2_tools_2026_12_xx.md` · (사용자가 말할 때) `codex_FF_reply_…` · 처분 `claude_FF_reconcile_dem03_gb_stage2_tools_2026_12_xx.md`. 12-08 초안 (θ + 2 단계 한 글) 은 git 기록에 있다.
