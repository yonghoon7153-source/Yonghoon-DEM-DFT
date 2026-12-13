---
title: "FP 프롬프트 — DEM 요청문 03 θ 개정 2·3 도구 · 실행기 · 감시기 (Codex FM 수정 v4) 좁은 재확인 — V1 단독 GO 및 전체 sweep·V3b·감시 GO 여부"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: FP
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (V1 단독 NO-GO(2건) · 전체 NO-GO · P0 3 · P1 6 · codex_FP_reply_dem03_gb_theta_amend2_tools_r4_2026_12_13.md · 처분표 claude_FP_reconcile_dem03_gb_theta_amend2_tools_r4_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · CSL 쌍결정 · 두 입계 평균 · UMA 훑기 · V1/V3/V3b · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FP_reply_dem03_gb_theta_amend2_tools_r4_2026_12_13.md` 로 원문 보존.
> ⚠ θ 생산 UMA/DFT/ibb 제출 0건 (리뷰 중 생산 계산·클러스터 제출 금지).

---

**[DEM 03 θ amend 2·3 · FM narrow re-check (FP)] Verification of FM fixes on merged FL+FM tree — Split verdict for (a) V1 standalone GO (1 GPU) and (b) full `sweep` + `V3b` + watcher GO**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `987bf17d1`** (`987bf17d19618887ac96edeb4e054c04b802f9a2` is the merged R3 code baseline containing both FL `7a109d63f` and FM `987bf17d1`; prior FM review was against `290ed5d8e` / `b5416097e`). Any commit strictly after `987bf17d1` only adds the `FN`/`FO`/`FP` prompts and reconcile/handoff/index records.
- **Zero production runs**: No V1, sweep, V3, V3b, or ibb θ jobs have been submitted.
- **Exact files under review & SHA-256 (at `987bf17d1`)**:
  - `tools/wad/gb_csl_bicrystal.py` — `0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a`
  - `tools/wad/gb_theta_uma.py` — `d038c58fee044e818de694e7ad0b7d662d963c70ffcbdd996fe62014a0129c2d`
  - `tools/wad/relax_uma_d3.py` — `dfd06ba830d83677288702058f063ac272b921f8f1cdbbc3ee6dd8e1b951c6a8`
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `b1c3b980d624d645f7aee9bd494c858e9172230ccb9e8798f950c2dbe6367723`
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `e92b8341ff90b9942ae016995d431e9584e715bf133eb8aad467a00756469e6e`
  - `tools/wad/watch_gb_theta_uma_ibb.sh` — `f0062122681b4f5bb6e1ebb0f96547162c2e103c8d8b9409f8b0722708f0a750`
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(unchanged)*
  - *(Shared FL dependencies cross-tested together at `987bf17d1`)*:
    - `tools/wad/gb_rigid_separation.py` — `260dbc918317d0c14e56dff75aff063494f000f9157bb381e9986af52895a509`
    - `tools/wad/run_gb_relax_ibb.sbatch` — `dfb2a75d3e2eb8f649976a82774a54440c09cbdb19593ba5d93b790feb20bf96`
    - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53` *(pinned as `V3B_RUNTIME_SHA256`)*
  - *(Canonical V1 Stage-1 input seal)*: `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873`
- **Prior FM review & evidence archived at**: `kb/reviews/codex_FM_reply_dem03_gb_theta_amend2_tools_r3_2026_12_13.md` and `kb/reviews/codex_FM_evidence_2026_12_13/`.

## 1. FM Finding → Fix Mapping (Before vs. After on All 5 FM Probes)

| FM Finding | Scope | Code Fix at `987bf17d1` | Archived Probe Before (`b5416097e`) → After (`987bf17d1`) |
|---|---|---|---|
| **P0-1 · V1 loaded checkpoint byte SHA vs `checkpoint_path` cross-check** (`relax_uma_d3.py`, `gb_theta_uma.py`) | **V1** | Tracks only successful `load_predict_unit` / `torch.load` loads, hashes actual bytes read before & after load vs post-return disk SHA, detects checkpoint file reads/writes via temporary open hooks, verifies weight-bearing payloads, and cross-checks all loader/torch/calculator attributes (`checkpoint_path`/`ckpt_path`/`model_path`/`_checkpoint_path`). Any conflict, failure-only read, unbound aux file, or mid-load replacement refuses before evaluation 1 (`rc=2`, 0 evals, no seal). | `fm_loader`: `contradict_torch_attr`, `weightless_aux_only`, `failed_torch_attempt`, `replaced_before_return`, `stale_path_metadata`: `rc=0 (15 evals, sealed)` → **`rc=2 (0 evals, seal=false)`** (all 4 positive controls `rc=0, 15 evals, seal=true, judge_rc=0` PASS) |
| **P0-2 · Non-finite (`NaN`/`Inf`) thick-cell energy promoting thick cell** (`gb_theta_uma.py`, `relax_uma_d3.py`) | **sweep** | Validates `math.isfinite` on energies, forces, `fmax`, positions, and derived quantities across fresh & cached paths (`allow_nan=False` JSON). Non-finite thick-open energy marks `converged_fmax=False` and holds boundary (`ready=False`, `main_cell=None`, 0 handoff files). | `fm_sweep_111` (native 111, 425 cands, actual V3) & `fm_sweep` (`nan`, `inf`): `ready=true, selected=thick, handoff_count=6` → **`ready=false, selected=null, nonfinite_result=false, handoff_count=0`** |
| **P1-3 · Same-fingerprint `rigid.jsonl` row swap & missing `init.json` hashes** (`gb_theta_uma.py`) | **sweep** | Binds every `rigid.jsonl` row with `init_structure_sha256` and per-row `row_sha256` over `(exec_fp, calc_fp, init_sha, cid, delta_A, val/skip)` and re-checks cross-grain overlap on skips; `relax_job` discards unhashed cache pairs if `raw_result_sha256`/`relaxed_extxyz_sha256` is missing in `init.json`. | `fm_sweep`: `resume_wrong_skip`, `resume_energy_changed`, `resume_row_swap`: `refused: false → true`; `altered_without_digest_reused`: `true → false` |
| **P1-4 · Watcher real boundary keys `①`/`②` & sealed priority** (`watch_gb_theta_uma_ibb.sh`) | **watcher** | Reads actual driver keys `①` and `②` from verified sealed `sweep_<plane>.json`, checks consistency across `W`/`main_cell`/`v3_inputs`, and never falls back to stale `progress.txt` (shows `보류` on both banner and detail). | `fm_shell`: `unconfirmed_readiness`, `conflicting_closed`, `real_hold_stale_progress`, `real_hold_fresh_progress` → **all `held=true, thick_main=false, banner_held=true, banner_open=false, any_main=false`** |
| **P1-5 · V3b independent input-cell area & rank↔winner check** (`gb_theta_uma.py`) | **V3b** | Independently recomputes positive cross-sectional area `|a × b|` from every `.in` `CELL_PARAMETERS` (must be finite `> 0` and match `manifest.json`), enforces strict `rank == [1,2,3]` / `tag` / `chosen_tag == states[0]` / `v3b_terms` rank consistency, and validates `manifest.sweep.sha256`. | `fm_joint`: `wrong_positive_area_rehashed_rc`, `negative_area_rehashed_rc`, `changed_winner_conflicts_rank_rehashed_rc`: **`0 → 2`** |
| **P1-6 · V3b parentless `null` thick state, `NaN` energy, 0-iter/0-sample R0, missing `PSEUDO_SHA256`** (`gb_theta_uma.py`) | **V3b** | `v3b_states` verifies parent existence, non-null converged `thickness[parent]` energy match, and finiteness; `v3b_r0` requires `ITER >= 1`, `SMI_MAX_MIB > 0`, `EST_GB > 0`, recomputes `max(E+1.7, meas+1.1)` vs `LIMIT_GB`/footer, and unconditionally checks `PSEUDO_SHA256` on disk. | `fm_joint`: `null_thick_record_missing_parent`, `nonfinite_selected_energy`, `r0_zero_iter_and_samples`, `r0_contradictory_underestimate`, `r0_absent_pp_list`: **`accepted → refused`** |
| **P2-7 / P2-8 / P2-9 / P3-10 · Runner marker preservation, `done.txt` dup RC & stale judge JSON, V1 finite forces, `m37` AST** | **V1/All** | ① Runner checks seals/completion before `ln -sfn`/`rm -f` on V1 requeue & finished sweep resume (logs refusals separately); ② rejects duplicate tokens on single `done.txt` line & unlinks stale `--json` on `rc=2`/`rc=3`; ③ `v1_run`/`v1_judge` validate finite forces (`rc=4`, no seal on `NaN` forces); ④ `m37` uses indented `pass` + AST pre-validation. | `fm_shell`: `v1_requeue` & `resume_finished_sweep` `markers_preserved: false → true`; `fm_joint`: `same_line_two_statuses_rc: 0 → 2`, `old_pass_still_exists_after_*`: `true → false`; `fm_loader`: `finite_energy_nonfinite_force` `rc=0 → rc=4, seal=false`; AST `41/41` & `157/157` valid |

## 2. Local Cross-Suite Verification Summary (at `987bf17d1`, merged FL + FM)

- Selftests: `gb_csl_bicrystal` **142/142** · `gb_theta_uma` **289/289** · `relax_uma_d3` **57/57** · `test_run_gb_theta_uma_ibb` **121/121** · `watch_gb_theta_uma_ibb` **119/119**.
- AST & targeted mutations: `gb_csl_bicrystal` AST **41/41** (targeted **4/4 RED**) · `gb_theta_uma` AST **157/157** (targeted **43/43 RED**) · runner **24/24 RED** · watcher **25/25 RED**.
- `gb_csl_bicrystal.py counts`: **3/3 CSVs byte-identical**; `fj_fresh_planes.py.txt`: **5/5 real planes PASS verbatim**.
- Joint FL+FM verification at `987bf17d1`: verbatim `fm_joint.py.txt` (running against FL's updated `run_gb_relax_ibb.sbatch` + `gb_rigid_separation.py`) **100% PASS** (`mock_runner` 10/10, 3/3 receipts) + FL `gb_rigid_separation.py --selftest` (`56/213/190`) + `test_run_gb_relax_ibb.sh` (`159/159`).

## 3. Narrow Questions for This Re-Check

- **Q1 (V1 standalone priority)**: Re-running `fm_loader` and `fm_shell` (`v1_requeue`, `same_dir`, `symlink`) at `987bf17d1`, are P0-1, P2-7, and P2-9 cleanly closed to give **V1 standalone (1 GPU on `ibb`)** unconditional **GO**?
- **Q2 (`sweep` / cache / watcher / V3b & merged FL+FM coupling)**: Re-running `fm_sweep`, `fm_sweep_111`, `fm_shell`, `fm_joint`, and `fj_fresh_planes` at `987bf17d1`, are P0-2, P1-3..P1-6, P2-7..P2-8, and P3-10 cleanly closed with zero new P0/P1 regressions?
- **Q3**: Final split verdict — **(a) V1 standalone (1 GPU): GO / conditional GO / NO-GO** and **(b) full `sweep` + `V3b` + watcher: GO / conditional GO / NO-GO**?

*Constraints: Do NOT launch production UMA/DFT/ibb jobs or report numerical `W`/`σ̄` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (if any, file:line, reproduction, minimal fix) → Q1–Q3 answers.*
