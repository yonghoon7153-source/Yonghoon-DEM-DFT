---
title: "FG 프롬프트 — DEM 요청문 03 θ 개정 2 (CSL 쌍결정 · 두 입계 평균 σ̄ · UMA 훑기 · V3b · 실행기) 도구 반박 — 보낼 곳 = agy (지금) · Codex (사용자가 말할 때 · 같은 글)"
date: 2026-12-09
updated: 2026-12-11
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, agy, prompt, letter]
letter: FG
track: wad
channel: agy
kind: prompt
status: Codex 회신 수령 2026-12-11 (agy 반박 생략 · Codex 독립 NO-GO · V1 선행 해제조건 명시 · codex_FG_reply_dem03_gb_theta_amend2_tools_2026_12_11.md · 처분표 claude_FG_reconcile_dem03_gb_theta_amend2_tools_2026_12_11.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM-DFT) · DEM 요청문 03 트랙 A (1저자 = 사용자). 대상 = θ 카드 `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` 원문 + `⏩_개정_1_2026_12_09_결과_전` (`D-2026-12-09-dem-req03-gb-theta-uma-amend1`) + `⏩_개정_2_2026_12_09_결과_전` (`D-2026-12-09-dem-req03-gb-theta-uma-amend2`) · 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §13–§15 · 후보 수 원자료 `db/raw/dem_req03_gb_theta_checks_2026_12_09_amend2/README.md`.
> 반박 둘로 나눔 (`D-2026-12-09-dem-req03-gb-theta-uma-amend2` ⑧): FF (`kb/reviews/agy_FF_prompt_dem03_gb_theta_stage2_tools_2026_12_08.md`) = 2 단계 Σ1 쌍정 이완 도구 · **이 글 (FG) = θ 개정 2 도구**.
> 보내는 곳: 지금은 **agy 반박창** (실무 세션과 다른 새 창) 에만 · **Codex 는 토큰이 안 열려 사용자가 '하라' 고 할 때 같은 글** (사용자 12-09). 서로의 판정문은 안 붙인다.
> 회신 `agy_FG_reply_dem03_gb_theta_amend2_tools_2026_12_xx.md` · (뒤에) `codex_FG_reply_…` (원문 보존 · `요청:` 역링크) · agy 판정은 ⚑보조 · 처분 `claude_FG_reconcile_…`.
> ⛔ W · σ̄ 값 (1 단계 결과 · 문헌값) 은 싣지 않았다 · 기계 이름 · 주소 · 계정 · 사람 이름은 뺐다 · ⬇ 아래 **보내는 글** (영어) 만 발송한다.

---

**[LPSCl grain boundaries · θ (CSL) amendment-2 tools before any UMA or V3/V3b run] Do the CSL bicrystal builder, UMA sweep driver, V3b preparation/judge tools, and Slurm runner faithfully implement the pre-registered amendment-2 card, with every scalar quantity well-defined and no choice left to tune after results?**

## 0. What we are asking

We screen misorientation-dependent grain-boundary energy and separation work in Li₆PS₅Cl (argyrodite, F-43m) using a universal machine-learning interatomic potential (UMA) gated by DFT checks (V1, V2, V3b, V3), as a secondary track alongside our stage-2 DFT relaxation of three Σ1 twins (reviewed separately).

Under amendment 1 (requiring both cell dipole ≤ 10⁻³ e/Å AND equivalence of the two periodic boundaries within 0.05 Å), our canonical ordered bulk cell yielded **zero candidates** across all five planes (`rot` fails dipole ≥ 0.099 e/Å; `ref` has zero dipole by reflection symmetry, but its top-termination and bottom-termination boundaries are inequivalent even at 0.5 Å). Rather than closing immediately, the project owner ratified **amendment 2** before any UMA or DFT θ calculation: report the **two-boundary mean energy `σ̄ = ΔE / (2A)`** for `ref` bicrystals (without redistributing termination atoms) and open **each boundary separately** (`W①` at cell centre, `W②` at cell edge, never collapsed into one number).

**No θ UMA energy and no V3 / V3b DFT energy has been computed.** Only structure-only candidate counts have been run. Please review the amendment-2 tools and runner before we submit any θ job. Check that:

- (a) every reported quantity (`σ̄`, `W①`, `W②`, V1/V3b/V3 gates, thickness probe) is well-defined and each tool implements what the card declares, with no silent wrong path;
- (b) every gate and selection rule is fixed before results, nothing can be tuned afterwards, and candidate sets / UMA seals / V3b inputs are hash-sealed before any comparison;
- (c) each comparison (UMA vs DFT in V1, V3b, V3; thin vs thick; boundary ① vs ②) puts both sides under the same constraints;
- (d) the Slurm runner and monitor stop at the first failure, prevent value leakage to logs/screens, and stay within resource and sealing limits.

For each question in §6, give a verdict (`OK` / `change` / `ill-posed`) and a severity: `P0` = a reported quantity or a comparison is ill-defined, or a tool/runner could produce a wrong result silently · `P1` = a result could be biased or misread · `P2` = clarity or robustness · `P3` = nit.

## 1. Design (as fixed in the θ card + Amendments 1 and 2)

- **Bulk cell (Amendment 1 ①, locked by SHA-256).** Ordered cubic argyrodite `Li₂₄P₄S₂₀Cl₄` (52 atoms, $a = 10.0551\text{ Å}$, DFT-relaxed V₀, exact extxyz lattice kept without rescaling). Any candidate file or command with a different bulk SHA-256 is refused (exit 2 in builder, exit 8 in UMA driver/runner).
- **Planes and variants.** Target high-angle CSL boundaries: `Σ3 (111)` (70.53°), `Σ3 (112)` (109.47°), `Σ5 (210)` (53.13°), plus Σ1 checks `(110)` and `(100)`. Slab grain thickness ≥ 20 Å (`n = ceil(20 Å / d)` formula-unit layers). Non-planar termination cutting: assign every `PS₄` tetrahedron as an intact unit by its `P` z-coordinate, and assign other ions by their own `z`; cut midpoints between adjacent sorted heights after merging height differences `≤ H_TIE = 0.01 Å` (Amendment 2 ⑥; single-linkage; max cluster width in our bulk ≤ 0.0031 Å). No gap-width cutoff; overlap `< 1.5 Å` across grains is filtered at `δ = 0` only.
- **Amendment-2 reported quantities (no atom redistribution).**
  - `σ̄ = ΔE / (2A)` = mean energy of the two inequivalent boundaries in the periodic `ref` cell (`①` cell centre $z = c/2$: top termination + mirror; `②` cell edge $z = 0 \equiv c$: bottom termination + mirror). Always labelled `"two GBs differ (mean)"` (never reported as a single-GB energy). `rot` still fails the dipole gate (`③`, `|p_z|/A ≤ 10⁻³ e/Å` using grain-unwrapped formal charges); only `ref` is reported, and `gb_theta_uma.py sweep` refuses any candidate file containing `rot` candidates (exit 2).
  - Check `④` (two-GB equivalence) is demoted from gate to record-only: `equal_gb(full=True)` records the minimum over tried isometries (`W∥ ⊕ ±1`, discrete anchor-atom shifts `τ` swapping boundary planes within 1 Å plus exact plane-swap `z`-shift, without continuous `τ` optimisation) of the worst per-atom displacement (`dev_min_A`, an upper bound) and whether the map is 1:1 (`bijective`).
  - **Per-boundary opening (`W①`, `W②`).** A boundary is declared *openable* only if BOTH its as-built `δ = 0` termination (`separable_delta0`) AND its UMA-relaxed state (`state_separable`) have grain-unwrapped `z`-gap `> 0.05 Å`. Mixing terminations (`z`-gap `≤ 0.05 Å`) remain in `σ̄` ranking and `V3b` (flagged) but are excluded from opening (`⑩`, `V3`). For each boundary `k ∈ {①, ②}`, the openable state with lowest `σ̄` is selected independently (`W①` and `W②` are reported separately; never averaged or reduced to `min`). If none is openable, that boundary is recorded as `"cannot open"` (no V3 verdict for that boundary).
  - **Cell-edge shift (`to_boundary`).** To reuse the stage-2 open-at-cell-edge machinery unmodified, boundary `②` is re-centred to its gap midpoint at $z = 0 \equiv c$, and boundary `①` is copied and shifted so boundary `①`'s gap midpoint sits at $z = 0 \equiv c$ (exactly $c/2$ as-built; after relaxation shifted by the exact gap midpoint, recorded as `boundary_centre_A`). A translation-invariance single-point check verifies `|E_bound(shifted) − E_relaxed| ≤ 10⁻³ eV`. Opening adds `OPEN_DELTA = 10.0 Å` rigidly (verified equal to stage-2 `OPEN_DELTA_A`), then relaxes ions only in fixed cell.
- **UMA model and D3(BJ).** `uma-s-1p1` (`omat` task, default mode, no offset/scaling/fitting, `HF_HUB_OFFLINE=1`, checkpoint SHA-256 required). FIRE ionic relaxation (`fmax = 0.02 eV/Å`, max `3,000` steps, fixed cell). `D3(BJ)` 2-body dispersion is added post-hoc via `gb_rigid_separation.d3_geoms` (same code path as DFT stage 2, outside all gates); 3-body ATM is recorded only.
- **Structure-only candidate counts (comp1 V0, zero energies computed, re-verified against stage-2 `gb_rigid_separation.py` `15b24a97`):**
  - `Σ3 (111)`: 7 terminations, **425** `ref` candidates (`3` mixing terminations), **381 / 381** openable at `δ = 0` (`① / ②`), **359 / 359** pass V3 structure check (`t0` has 22 candidates failing `ps_bonds_check` at the *other* boundary).
  - `Σ3 (112)`: 9 terminations, **62** `ref` candidates (all 9 terminations mix → **0 / 0** openable; `σ̄` only).
  - `Σ5 (210)`: 9 terminations, **12** `ref` candidates (all 9 mix → **0 / 0** openable; `σ̄` only).
  - Σ1 checks: `(110)` 300 candidates (122 openable, 102 V3-check ok); `(100)` 608 candidates (416 openable, 332 V3-check ok). `rot`: 0 candidates on all 5 planes.

## 2. Gates and selection rules (fixed before results)

- **V1 (rigid separation, UMA vs stage-1 DFT, 15 geometries).** `|W_UMA^rigid(δ=10) − W_DFT^rigid(δ=10)| ≤ 0.05 J/m²` AND 15-point `ΔE(δ)/A` RMSE `≤ 0.05 J/m²`. `v1-judge` checks exact sealed SHA-256, stage-1 G3 pass, matching area and `δ=0` reference, refuses mock seals, and prints verdict/gate table only (no W values).
- **Sweep (`⑥–⑫`, per plane).**
  - `⑥` Rigid single points across 9 gaps `δ ∈ [−0.5, +1.5] Å` (step `0.25 Å`, skipping `< 1.5 Å` overlap) → lowest `δ` per candidate.
  - `⑦` Top `10` candidates per `(variant × termination)` group; record `equal_gb(full=True)` at lowest `δ`.
  - `⑧` Relax top 10; for the lowest 3 converged per group, scan `Δc ∈ {−0.5, −0.25, +0.25, +0.5} Å` (splitting `Δc/2` symmetrically across both boundaries), fit quadratic over `[−0.5, +0.5]`, relax at the fitted minimum (flagging edge hits; unconverged refined state falls back to its converged unrefined parent with a flag).
  - `⑨` Rank all converged final states by `σ̄`; chosen state = rank 1 (for `V3b`); unconverged states dropped and recorded. For each boundary `k ∈ {①, ②}`, open the lowest-`σ̄` openable state (`W①`, `W②`) plus all openable states within `0.01 J/m²` of that boundary's representative (near-degenerate range).
  - `⑫` Thickness probe: for each unique representative state (`1` cell if `W①` and `W②` share the same state, `2` if distinct), add `ceil(5 Å / d)` layers per grain at the same `(t, δ + Δc/2)`, relax, and open each boundary assigned to that representative (`|ΔW| ≤ 0.01 J/m²` → thin cell stays main; else thick cell becomes main for that boundary, no `c` re-scan).
- **V3b (`Σ3 (111)` DFT SCF ranking check).** Select lowest-`σ̄` state from each termination group, sort ascending in `σ̄`, greedily drop any subsequent termination within `0.001 J/m²` of an already-kept termination (merging symmetry-equivalent cuts, no chaining), and take the first 3. Refuse (`v3b-prepare`) if fewer than 3 distinct terminations exist. Mixing terminations are included (flagged; no opening needed for SCF). DFT inputs call `gb_rigid_separation.write_input` (`δ = 0`, `k = ceil(20 Å/|a_i|)`) removing only `tprnfor = .true.` (no `tstress`, `dipfield`, or `relax`). Pass if rank-1 UMA state is DFT-lowest or `Δσ̄ = [E_DFT(chosen) − min E_DFT]/(2A) ≤ 0.02 J/m²`. R0 uses the shared probe workflow (`--r0_from` into a new folder); R1 failure exits 3 and delegates to the stage-2 R1 rerun path.
- **V3 & V2.** `V3` runs DFT relaxation (`gb_rigid_separation prepare --relax`) on `W①` and `W②` separately (`|W_UMA − W_DFT| ≤ 0.05 J/m²` each). `V2` checks UMA vs stage-2 DFT across the three Σ1 twins (`|ΔW| ≤ 0.05 J/m²`, order ties within `0.10 J/m²`). Any gate failure closes the track as `"no θ dependence reported"`.

## 3. What is sealed when

- `gb_csl_bicrystal.py build` writes `candidates_<plane>.json` (`gb_csl_candidates/v2`, with `bulk.sha256` and per-boundary `separable_delta0`) + `SHA256SUMS`. Amendment-1 (`v1`) candidate files are refused.
- `gb_theta_uma.py v1-run` and `sweep` write sealed JSON (`v1_uma_energies.json`, `sweep_<plane>.json`, schema `gb_theta_uma_sweep/v2`) + `.sha256` sidecar + `states/` structures (`<plane>_W{1,2}_{thin,thick,main}_{bound,open}` and `<plane>_v3b_{1,2,3}`). No W or σ̄ values are printed to stdout or `progress.txt`.
- `v3b-prepare` verifies the sweep SHA-256 (and `.sha256` sidecar), recomputes `v3b_set` from the sealed ranking to confirm exact match, checks every state file SHA-256, and writes `R0.txt` with all GPU counts `"none"` until `--r0_from <probe_dir>` validates matching input hashes and `STEP` tags into a fresh folder.

## 4. Tools and tests

All files are at commit `01a67b2f2` (branch `agy/evac-2026-12-09`, alongside stage-2 `gb_rigid_separation.py` `15b24a97`). `sha256` (first 16 hex digits):

| File | sha256 | Role |
|---|---|---|
| tools/wad/gb_csl_bicrystal.py | e7c6dd510cb0fbc9 | CSL bicrystal builder, checks `①–⑤`, `to_boundary`, `v3_input_check`, `counts` |
| tools/wad/gb_theta_uma.py | b9a07dce75318022 | UMA driver: `v1-run`, `v1-judge`, `sweep` (`⑥–⑫`, Amendment-3 Q7 `v3_input_check` skip), `v3b-prepare`, `v3b-judge` |
| tools/wad/run_gb_theta_uma_ibb.sbatch | 0f00ed7e1c39973b | Single-GPU Slurm runner (`MODE=v1-run \| sweep`, preflight, bulk SHA lock, resume) |
| tools/wad/test_run_gb_theta_uma_ibb.sh | eefe719dae0db635 | Fake-GPU / fake-UMA runner test (positive, negative, resume, bulk/v1/rot refusals) |
| tools/wad/watch_gb_theta_uma_ibb.sh | 93238d7d048e9dc1 | Monitor screen reading `progress.txt` (stage status, counts, W①/W② status, no values) |
| tools/wad/gb_rigid_separation.py | 24c5371540d3f298 | Stage-2 shared functions (`OPEN_DELTA_A`, `d3_geoms`, `write_input`, `ps_bonds_check`, `dip_region`) |

- **Tests re-run by us after Amendment-3 Q7 (Python 3.12 + `numpy 2.5.5` + `ase 3.30.0` + `dftd3 1.7.0`, integrated with stage-2 `gb_rigid_separation.py` `24c53715`):** `gb_csl_bicrystal --selftest` **138/138** (109 pos, 29 neg) · `gb_theta_uma --selftest` **187/187** (88 pos, 99 neg) · `gb_theta_uma --mutants` **96/96 red** · `test_run_gb_theta_uma_ibb.sh` **93/93** · `watch_gb_theta_uma_ibb.sh --selftest` **68/68** · stage-2 regression with D3 **56/56 · 158/158 · 152/152 · 36/36 · 126/126 · 116/116 · 36/36 · 15/15** · stage-2 py mutations **778/795 red** (same 17 documented equivalent/unreachable survivors).
- **Counts re-run against stage-2 `gb_rigid_separation.py`:** `counts_summary.csv`, `counts.csv`, and `counts_candidates.csv` are byte-for-byte identical to the sealed `amend2` counts (`counts.json` identical ignoring timestamp and `gb_rigid_separation.py` SHA-256).
- **Other mutation suites (run by the tool author on the amendment-2 code, unchanged since `01a67b2f2`):** `gb_csl_bicrystal` 37/37 · runner 19/19 · monitor 16/16 (all red).
- **What the tools cannot do (from their docstrings):** `V2` comparison and final report CSV are not in `gb_theta_uma.py` yet. `V3` DFT relaxation inputs are created by `gb_rigid_separation.py prepare --relax` from the sealed `states/<plane>_W{1,2}_main_bound.json` files (not by `gb_theta_uma.py`). `v3_input_check` is structure-only and recorded as a flag (does not replace the selected representative). `equal_gb(full=True)` does not continuously optimise `τ`. Thick cells do not re-scan `c`. `v3b-judge` does not build R1 rerun inputs (exits 3 pointing to stage-2 R1).

## 5. Job runner and execution order

- Single-GPU Slurm runner (`run_gb_theta_uma_ibb.sbatch`, 1 RTX-class GPU, 4 CPUs, 6-day walltime, `HF_HUB_OFFLINE=1`).
- Before GPU execution: checks duplicate driver PID targeting the same `out/` directory (exit 5 without touching `done.txt`/`STOPPED.txt`), validates `MODE`/`PLANE` and `SHA256SUMS` of copied inputs (exit 3 on mismatch), checks visible GPU count = 1, imports `fairchem`/`torch`/`ase`/`numpy`, and runs `--preflight` with hard-coded `BULK_SHA256` (exit 8 on bulk mismatch, exit 2 on amendment-1/`rot`/schema refusal).
- Resume (`RUN_DIR`, `sweep` only): refuses if candidate SHA-256 differs; `gb_theta_uma.py` skips completed rigid single points (`rigid.jsonl`) and relaxations whose `init.json` structure hash matches `relaxed.extxyz`. `v1-run` refuses `RUN_DIR`.
- Planned execution order (only after disposition of this review, and after stage-2 GPU slots free up): `V1` UMA single points → `Σ3 (111)`, `Σ3 (112)`, `Σ5 (210)` UMA sweeps → `V3b` R0 probe + DFT SCF → `V3` DFT relaxation (`W①`, `W②`) → `V2` → θ verdict or `"no θ dependence reported"`.

## 6. Questions

1. **Two-GB mean `σ̄` and split `W①`/`W②`.** Is reporting `σ̄ = ΔE/(2A)` labelled `"two GBs differ (mean)"` (with `equal_gb` recorded) while reporting `W①` and `W②` separately without averaging/minimising well-defined? Is there any hidden inconsistency between selecting the `V3b` state on `σ̄` (both boundaries together) and selecting `W①`/`W②` representatives on `σ̄` restricted to openable states for each boundary?
2. **Openable definition (`Q1`).** Requiring *both* the as-built `δ = 0` termination AND the UMA-relaxed state to have `z`-gap `> 0.05 Å` gives 0 openable states for `Σ3 (112)` and `Σ5 (210)` (whereas at `δ = +1.5 Å` they separate). Is requiring both `δ = 0` and relaxed separation sound, or should openability depend only on the relaxed equilibrium state?
3. **Shift to exact gap centre (`Q5`).** `to_boundary` shifts boundary `①` to its exact unwrapped gap midpoint (`boundary_centre_A`, equal to `c/2` as-built, slightly shifted after relaxation) rather than literally `c/2`, and checks translation invariance (`≤ 10⁻³ eV`). Is this safe, and could rigid `c + 10 Å` opening still break a bond or create an asymmetric dipole when the gap is narrow (`0.05–0.2 Å`)?
4. **Whole-cell `V3` input check (`Q7`).** `v3_input_check` calls `gb_rigid_separation.ps_bonds_check` over the whole cell, so a short cross-grain `P–S` contact (`< 2.6 Å`) at boundary `②` fails the check for boundary `①`'s copy too (affecting all 22 `Σ3 (111)` `t0` candidates). Currently `sweep` only flags this without changing the representative. If the chosen representative fails `v3_input_check`, should `gb_rigid_separation prepare --relax` reject it (requiring a pre-registered fallback to the next passing state), or should `ps_bonds_check` check only the boundary being opened?
5. **`V3b` termination deduplication (`Q4`).** `v3b_set` takes each termination's lowest-`σ̄` state, sorts ascending, and greedily drops any termination within `0.001 J/m²` of an already-kept one (no chaining), refusing if `< 3` remain. Is this well-defined (including when two physically distinct terminations accidentally lie within `0.001 J/m²`), and is `0.001 J/m²` safe against non-transitive ordering?
6. **Near-degenerate range (`Q2`) and thickness probe (`Q3`).** Stage `⑨` defines the `0.01 J/m²` near-degenerate `W` range per boundary among openable states relative to that boundary's representative (not relative to the global `σ̄` minimum). Stage `⑫` runs one thick cell per unique representative (using `δ + Δc/2` without re-scanning `c`) and picks thin vs thick independently per boundary. Are both rules sound?
7. **`equal_gb(full=True)` upper bound (`Q6`) and `H_TIE = 0.01 Å`.** Since `equal_gb` tries discrete anchor-atom shifts without continuous `τ` refinement and includes non-bijective maps in `dev_min_A` (recording `bijective`), is `dev_min_A` clean enough as a record-only diagnostic? Is single-linkage `H_TIE = 0.01 Å` safe?
8. **Sealing, `rot` refusal (`Q8`), and stage-2 coupling.** Is refusing `rot`-bearing candidate files (RC 2), sealing `v3b` via recomputation inside `v3b-prepare`, and sharing `OPEN_DELTA_A`, `d3_geoms`, `write_input` (`V3B_DROP`), and R1 rerun with `gb_rigid_separation.py` airtight, or is there any silent-mismatch seam between the two tools?
9. **Runner and monitor safety.** In `run_gb_theta_uma_ibb.sbatch` and `watch_gb_theta_uma_ibb.sh`, is there any path that leaks energies/W values, bypasses `BULK_SHA256` or candidate SHA checks, corrupts a resumed `RUN_DIR`, or leaves stale state after a crash?
10. **Still tunable after results & open implementation choices.** Beyond `Q1–Q8` above and unifying boundary numbering (`①` mid / `②` edge vs legacy `GB1` edge / `GB2` mid), which remaining choices (e.g., fallback if `V3` input check fails on the winning representative, `V2` tool not yet written, or `< 3` V3b terminations) must be frozen before running `V1` and `sweep`?

## 7. Not in scope

Absolute `σ̄` or `W_sep` values, low-angle grain boundaries, atom-redistribution termination editing (`ⓑ`), finite-temperature MD or Li redistribution annealing at the boundary, stage-2 Σ1 twin tools (reviewed in FF), and coupling into the discrete-element model.

---
_이 아래는 보내지 않는다 (기록)._ 회신 `agy_FG_reply_dem03_gb_theta_amend2_tools_2026_12_xx.md` · (사용자가 말할 때) `codex_FG_reply_…` · 처분 `claude_FG_reconcile_dem03_gb_theta_amend2_tools_2026_12_xx.md`.
