---
title: "FX 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex FU 수정 v7) 좁은 재확인 — 010 공식 판독 및 111·110 순차 제출 GO 여부"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: FX
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-14 (010 공식 인계 NO-GO · 111/110 순차 제출 NO-GO · Q2 통과 · 010 완주 유지 · P0 2 · P1 2 · codex_FX_reply_dem03_gb_stage2_tools_r7_2026_12_13.md · 처분표 claude_FX_reconcile_dem03_gb_stage2_tools_r7_2026_12_14.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FX_reply_dem03_gb_stage2_tools_r7_2026_12_13.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) · R0 탐침 4건 · 1단계 마감 `010` 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지).

---

**[DEM 03 Stage-2 Σ1 relax · FU narrow re-check (FX)] Verification of FU P0 (first-SCF / SCF-cycle binding), P1-1..3 (retry carry / failed-step PP+input `.postcheck` / single-line `STOPPED.txt`), P2 (4 cleanups) & §19 runner pin sync — GO / NO-GO for (a) official `010` (`402147`) readout/DEM handoff and (b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission under updated runner**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `b20cbf1c7`** (`b20cbf1c7e6a5eec48d4ecb2f7fd8b5843752b2b` is the merged R6 code baseline across FV `a85874935`, FU `9a89eab22`, and FT `b20cbf1c7`; prior FU review was against `7b6e3f5f8` / `cb9ee792e`). Any commit strictly after `b20cbf1c7` only adds the `FW`/`FX`/`FY` prompts and reconcile/handoff/index records.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25`, `111_0.45`, `110_0.47`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted. Operational condition FU P1-4 (dedicated job directory, no concurrent sync/restore/resume) remains enforced operationally.
- **Exact files under review & SHA-256 (at `b20cbf1c7`)**:
  - `tools/wad/run_gb_relax_ibb.sbatch` — `6705e242db0e397c9f1732a26ba8e90102a106cb45c606ab966fb4a42da80821` *(modified in `9a89eab22`)*
  - `tools/wad/gb_rigid_separation.py` — `aff455b6ddd0328d381d4609f86e284c3be991746c8b6fcf0740c63d0fb4de12` *(modified in `9a89eab22`)*
  - `tools/wad/gb_relax_mutations.py` — `9c9ab6b1c63828e022a8ac1da80d6158d1782352bebd838135c79e807d353da6` *(modified in `9a89eab22`)*
  - `tools/wad/test_run_gb_relax_ibb.sh` — `c7e5bd8119019053e9c22c136101bb04b1a348ded49ce56951c3aee4008a9b30` *(modified in `9a89eab22`)*
  - `tools/electronic/watch_qe_chain_ibb.sh` — `cfd71bf864dccbd0b0a42b27b143402ba1641b34cb098387e945623f5d3cd57a` *(modified in `9a89eab22`)*
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `0fb3c788032dccc2e768a46247c8badd4f7e67eb8bbbc4bbbaed26ee728bd4f5` *(+1 `! total energy` line in mock `pw.x` for P2-1)*
  - `tools/wad/test_stage2_gbrlx111_110_block.sh` — `d109b2278f472cb91a1c131e3eb1bca338f07735077f987998ebb1c800048d1f` *(+1 `! total energy` line in mock `pw.x` for P2-1)*
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `624d0b69029fcefca69d98251ff19b4bcd629843ef8c492917918cc780d96f90` *(lines 476, 505, 534 §19 runner SHA pins updated to `6705e242db0e…` only)*
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4` *(unchanged)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(unchanged)*
- **Prior FU review & evidence archived at**: `kb/reviews/codex_FU_reply_dem03_gb_stage2_tools_r6_2026_12_13.md` and `kb/reviews/codex_FU_evidence_2026_12_13/`.

## 1. FU Finding → Fix Mapping (Before `d98811057` → After `b20cbf1c7`)

| FU Finding | Code / Doc Fix at `b20cbf1c7` (`9a89eab22`) | Archived Probe Before → After |
|---|---|---|
| **P0 · Ionic-step / SCF-cycle correspondence & first-SCF binding** (`gb_rigid_separation.py`, `run_gb_relax_ibb.sbatch`, `watch_qe_chain_ibb.sh`) | Replaces energy-only splitting with full `_parse_scf_cycles()` + `_cycle_complete()` supporting both convergence orderings (`before` and `after` `! total energy`, before `Forces acting on atoms`). Strictly binds `E_first_Ry`, `Fmax_norm_first_eVA`, `efield_first_Ry`, `dipole_first` to cycle 0 before the first ionic move (never adopting cycle 1 when cycle 0 energy is missing/`****`). Verifies completed `relax` against BFGS-reported **`SCF cycles`** (allowing rejected BFGS steps like 4 SCF cycles / 2 BFGS steps), pre-final ionic breaks, empty cycle gaps, missing last cycle, and post-final `! total energy`. Aligns shell `last_scf_conv_ok()`. | `fu_scf.py` verbatim: all 5 controls (`approved_010_legacy`, `three_before`, `three_after`, `near_control`, `periodic_image`) **`eligible=True, yes_rows=1`**; all 19 negatives — including `before_middle_pair_lost`, `after_middle_pair_lost`, `after_middle_payload_lost`, `last_ionic_payload_lost` — **`r1=False, eligible=False, yes_rows=0, runner_ok_out=False, watcher_ok_out=False`**.<br>`fu_direct.py` verbatim: `first_energy_lost`, `first_conv_lost`, `first_malformed_energy` → **`stress_preparation='refused'`** (`base`, `scan_valid` **`eligible=True`**; `intact` `G1=멈춤`) |
| **P1-1 · Retry first-force provenance & mandatory `first_scf_from`** (`gb_rigid_separation.py`) | Independently validates failed parent's cycle-0 first SCF (`first_scf_converged`, finite `E_first_Ry`, `first_scf_force_ok`) in both `prepare_rerun` and `read_relax`; requires `first_scf_from` + `start_in` matching `rerun_of` whenever coordinates are carried over, plus `rerun_provenance` when `rerun.count >= 1`. | `fu_carry.py` (postcheck-stamped clean failures): `direct_missing_first_E`, `first_energy_corrupt`, `first_energy_missing` → **`issued=False`**; `missing_source` → **`eligible=False, yes_rows=0, G1=멈춤`** |
| **P1-2 · Failed-step PP + input post-check & carry gate** (`run_gb_relax_ibb.sbatch`, `gb_rigid_separation.py`) | Runner executes input/`SHA256SUMS` and `pseudo_local`/`PSEUDO_SHA256` post-checks immediately after `pw.x` even on `prc != 0` or `! ok_out`, writing `$n.tainted` (`rc=3`) on tamper and an atomic 7-key `$n.postcheck` (`STEP/RC/POSTCHECK=ok/IN/PP/OUT/RUNTIME_SHA256`, leaving `*.receipt` count untouched for `fm_joint`) on clean failure. Reader withholds failed-parent coordinate/first-SCF carry in `prepare_rerun` and `read_relax` unless verified `.postcheck` proof and untainted `pseudo_local` are present. | `fu_runner.py` (repinned test-file SHA): **`drift_rc7` `rc=7, taints=0` → `rc=3, taints=1, receipts=2, watcher='held'`**.<br>`fu_carry.py`: `failed_pp_drift`, `no_postcheck` → **`issued=False`**; all 6 positive controls **`eligible=True, yes_rows=1`** |
| **P1-3 · Parent `STOPPED.txt` single-line & known-stage check** (`gb_rigid_separation.py`) | `_verify_parent_stopped()` checks all lines in both legacy-proof and receipt paths: requires exactly 1 non-empty line `STOP <tag>`, rejects carried step, rejects unknown stages (`09_unknown`), rejects multi-line/same-line conflicts and stages with `.receipt`, and matches subsequent rerun stage(s). | `fu_carry.py`: `legacy_parent_unknown`, `legacy_parent_conflict`, `receipt_parent_unknown`, `receipt_parent_conflict` → **ALL `eligible=False, yes_rows=0`** |
| **P2 (4 items) · `ne == 0`, R4 parent SHA & c-scan name, CLI error stale cleanup, R0/ITER & pre-retry R0** (`run_gb_relax_ibb.sbatch`, `watch_qe_chain_ibb.sh`, `gb_rigid_separation.py`, §19) | (1) Both shells fail on `ne == 0`. (2) `_read_stress` & `_read_cscan` require 64-hex `source.gb_in_sha256` matching parent input, and `_read_cscan` requires `Reading input from` matching `<tag>.in`. (3) `read --relax` calls `_safe_unlink_outputs()` before `ap.error()` (`rc=2`) & on exceptions while protecting input/run/proof paths. (4) `r0-fill` rejects `.tainted`/`STOPPED.txt`/bad `done.txt`/drifted `pseudo_local`/non-integer `ITER`; watcher enforces strict numeric `ITER`/R0 fields; `prepare_rerun` checks parent R0 pass upfront. (5) §19 lines 476/505/534 pins synced to `6705e242db0e…`. | `fu_scf.py`: `all_bang_energy_lines_lost` `runner_ok_out=False, watcher_ok_out=False`.<br>`fu_direct.py`: `stress_parent_sha_absent`, `scan_no_parent`, `scan_no_name` → **ALL `eligible=False`**.<br>`fu_carry.py`: `bad_mode_extra_csv` → **`rc=2, old_both_remain=False`**; `no_r0` → **`issued=False`**.<br>`fu_runner.py`: `failed_stop`, `failed_rc`, `tainted` → `r0_fill='rejected'`; `bad_iteration` → `watcher='held', r0_fill='rejected'` |

## 2. Local Cross-Suite Verification Summary (at `b20cbf1c7`, merged FV+FU+FT)

- Selftests: `gb_rigid_separation` **534/534** (`56 / 244 / 234`) · `gb_relax_mutations` **38/38** · `test_run_gb_relax_ibb.sh` **188/188** · `watch_qe_chain_ibb.sh --selftest` **194/194** · `test_run_gb_sep_ibb.sh` **36/36** · block suites `test_r0probe_block` **17(6)**, `test_stage2_gbrlx010_block` **33(15)**, `test_stage2_gbrlx111_110_block` **50(30)**.
- Targeted FL+FO+FR+FU hand mutations: **88/88 RED** (`exception=0`).
- Preservation & combined coupling: Stage-1 `010` PBE & D3 **3/3 byte-identical**, R0 `r0-fill` **4/4 & 6/6 byte-identical**, `fm_joint.py.txt` verbatim (running against BOTH new FU runner `6705e242…` AND new FV `gb_theta_uma.py` `66fc1e97…`) **100% PASS**, `fu_replay_carry` (5/5 positives PASS, 19/19 negatives blocked); `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check

- **Q1 (FU P0, P1-1..3 & P2 closure)**: Re-running `fu_scf`, `fu_direct`, `fu_runner` (with updated `test_stage2_gbrlx111_110_block.sh` SHA), `fu_carry` / `fu_replay_carry` (with `.postcheck` on clean synthetic failed parents per P1-2), and controls against `b20cbf1c7`, are P0, P1-1..3, and all 4 P2 cleanups cleanly closed?
- **Q2 (Existing data & combined runner coupling)**: Are Stage-1 `010`, R0 4/4, Stage-2 seals, §19 runner SHA pins (`6705e242db0e…`), and `fm_joint` coupling all intact?
- **Q3 (Final split verdict)**: **(a) Official `010` (`402147`) readout & DEM handoff upon completion: GO / conditional GO / NO-GO** and **(b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission from §19 under updated runner `6705e242…` (with operational condition P1-4): GO / conditional GO / NO-GO**?

*Constraints: Do NOT submit cluster jobs, do NOT open Stage-2 science outputs, do NOT modify the repository, and do NOT write numerical `W` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
