---
title: "GA 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex FX 수정 v8) 좁은 재확인 — 010 공식 판독 · 111/110 순차 제출 · 재시도 승계 GO 여부"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: GA
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-14 (010/111·110/승계 NO-GO · Q2 OK · 402147 유지 · P0 2 · P1 2 · codex_GA_reply_dem03_gb_stage2_tools_r8_2026_12_14.md · 처분표 claude_GA_reconcile_dem03_gb_stage2_tools_r8_2026_12_14.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GA_reply_dem03_gb_stage2_tools_r8_2026_12_14.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) · R0 탐침 4건 · 1단계 마감 `010` 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지).

---

**[DEM 03 Stage-2 Σ1 relax · FX narrow re-check (GA)] Verification of FX P0-1 (`010` last-SCF force), P0-2 (failed-parent SCF counter sequence), P1-1 (shell R1 parity on `03` + §19 pin sync `c4c6f5ae…`), P1-2 (unconditional failed-parent `STOPPED.txt`/receipt check), and all 4 P2 cleanups — GO / NO-GO for (a) official `010` (`402147`) readout/DEM handoff, (b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission, and (c) failed-parent retry carry**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `9b17c9c30`** (`9b17c9c309fb178832a4e1d3c9838844edb19921` is the merged R7 code baseline across FY `971874937`, FX `f1ddd5d12`, and FW `9b17c9c30`; prior FX review was against `b20cbf1c7` / `8d29cfe45`). Any commit strictly after `9b17c9c30` only adds the `FZ`/`GA`/`GB` prompts and reconcile/handoff/index records.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25`, `111_0.45`, `110_0.47`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted. Operational condition FU P1-4 (dedicated job dir, no concurrent sync/restore/resume) remains enforced operationally.
- **FX P3 wording correction acknowledged**: In FU's 19 `fu_scf` negatives, all 19 yield `yes_rows=0` (15 rejected simultaneously by R1 and both shells; 4 final-coordinate negatives — `nonperiodic_shift`, `extra_row_inside_final`, `junk_inside_final`, `extra_row_after_final` — pass R1/shells and are rejected downstream).
- **Exact files under review & SHA-256 (at `9b17c9c30`)**:
  - `tools/wad/run_gb_relax_ibb.sbatch` — `c4c6f5ae3a3010502f3203b095340dbd9e7706b9b3cc73b47ecc2a08bd99d1e5` *(modified in `f1ddd5d12`)*
  - `tools/wad/gb_rigid_separation.py` — `8725e166c82e3c4119e605e567eaa2d97f286faa332fd9132f356837b1784a7e` *(modified in `f1ddd5d12`)*
  - `tools/wad/gb_relax_mutations.py` — `79d6ac3c4bde067cb5877dfc384637f4d787555ee06bae61560868b7990f27d2` *(modified in `f1ddd5d12`)*
  - `tools/wad/test_run_gb_relax_ibb.sh` — `0c08a59761b988590d21151bed5bb49dea58870a8533be5bea8aa58e4b78acc7` *(modified in `f1ddd5d12`)*
  - `tools/electronic/watch_qe_chain_ibb.sh` — `057eeafff2cd9fb37014faca6697c7d956ccd5911fe724865374d9e028043a07` *(modified in `f1ddd5d12`)*
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `fe653544b455c4b3eb32783aaccb09af406213ee7a6f9dfabe0f555c44bbd40c` *(mock `pw.x` emits `bfgs converged in 1 scf cycles and 0 bfgs steps` for P1-1)*
  - `tools/wad/test_stage2_gbrlx111_110_block.sh` — `773715f5f0f2c9b0b4d8c76a135f842b1ac9baaf0d2653389faa29f177948814` *(mock `pw.x` emits `bfgs converged in 1 scf cycles and 0 bfgs steps` for P1-1)*
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `1d2eca0af17d30fc04572b83afd688ded16d42d83691fad5071ba6c85d1ee9af` *(lines 476, 505, 534 §19 runner SHA pins updated to `c4c6f5ae3a30…` only)*
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4` *(unchanged)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(unchanged)*
- **Prior FX review & evidence archived at**: `kb/reviews/codex_FX_reply_dem03_gb_stage2_tools_r7_2026_12_13.md` and `kb/reviews/codex_FX_evidence_2026_12_14/`.

## 1. FX Finding → Fix Mapping (Before `5e3b5b654` → After `9b17c9c30`)

| FX Finding | Code / Doc Fix at `9b17c9c30` (`f1ddd5d12`) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (`010` direct readout) · Final force inside last SCF only; reject post-final force blocks** (`gb_rigid_separation.py`) | Removes `fb_after_fin[-1]` override in `parse_relax_out`; `blk_last` requires exactly 1 complete force block inside the final SCF cycle (`fb_last`) with zero post-final force headers/blocks; `r1_check(..., "relax")` fails whenever any post-final energy or force block appears after `Begin final coordinates`. | `fx_scf.py` verbatim: `approved_010_legacy`, `three_control`, `four_scf_two_moves` **`eligible=True, yes_rows=1`**; **`post_final_middle_force_replayed`, `last_force_rows_missing_then_post_final_replay`, `post_final_higher_force_replayed`** → **ALL `r1=False, eligible=False, yes_rows=0, runner_ok_out=False, watcher_ok_out=False`** |
| **P0-2 (Retry carry) · Failed parent SCF counter start=1 & contiguity** (`gb_rigid_separation.py`) | Tracks raw `number of scf cycles = ...` counters and requires `scf_counter_seq_ok` (start at `1`, strictly contiguous `1..m`, matching ionic breaks, no non-numeric/missing counters) even on failed parents in `parse_relax_out`, `prepare_rerun`, and `read_relax`. | `fx_prefix.py` verbatim: `control_low` `yes_rows=1, G1=통과`, `control_high` `yes_rows=0, G1=멈춤`; **`lost_cycle_1`** (`cnums=[2]`) & `lost_payload_only` → **BOTH `issued=False`** (and independently blocked at `read_relax`) |
| **P1-1 (`111`/`110` sequential submit) · Runner & watcher R1 parity on fixed-cell `relax` + §19 pin sync** (`run_gb_relax_ibb.sbatch`, `watch_qe_chain_ibb.sh`, §19) | Aligns `last_scf_conv_ok` identically in runner and watcher with Python `r1_check(..., "relax")`: requires exact `bfgs converged in <N>=1 scf cycles and <M>=0 bfgs steps`, rejects post-final energy/force/conv lines, rejects duplicate conv lines (`dup_conv`), and validates `number of scf cycles = 1..K` continuity. Updates all 3 §19 runner pins to `c4c6f5ae3a30…`. | `fx_shell.py` (repinned block-test SHA `773715f5…`, identical on `111` & `110`): `normal` `rc=0, calls=4, receipts=4, green4`; **`extra_energy`, `no_count`, `zero_count`, `lost_energy`, `wrong_count`** → **ALL `rc=4, calls=3, receipts=2, postcheck_rc='4', watcher='held'`** (step 04 never called!).<br>`fx_scf.py`: `post_final_energy_replayed`, `duplicate_conv`, `intermediate_counter_damaged`, `bfgs_summary_damaged` → **ALL `r1=False, runner_ok_out=False, watcher_ok_out=False`** |
| **P1-2 (Retry carry) · Unconditional failed-parent `STOPPED.txt` & receipt-absence check** (`gb_rigid_separation.py`) | `_verify_parent_stopped(..., failed_tag=...)` enforces single-line `STOP <failed_tag>` with no `<failed_tag>.receipt` unconditionally in `prepare_rerun`, `read_relax`, and `carried_checks` regardless of whether 0 (`01_gb_relax`) or more prior steps succeeded. | `fx_carry.py` verbatim: `01_gb_relax_clean` & `02_open_relax_clean` **`yes_rows=1`**; all 5 pre-issue faults (`unknown`, `conflict`, `different_stage`, `same_stage_receipt`, `no_postcheck`) for BOTH `01` & `02` → **ALL `issued=False`**; all 3 post-issue faults for BOTH `01` & `02` → **ALL `yes_rows=0`** |
| **P2 (4 items) · CLI collision/stale CSV, resealed child coords, resume `done.txt` preservation, 1-SCF banner** (`gb_rigid_separation.py`, `run_gb_relax_ibb.sbatch`) | (1) `_output_collision()` rejects `--json`/`--summary_csv`/tmp aliasing `--legacy_proof`/inputs/each other before running; `SystemExit` parse-error cleanup removes unprotected stale CSV/JSON while preserving proof. (2) Re-verifies child start coords against parent `verified_carry` at `read_relax` & `_gb_source`. (3) Restores prior `done.txt` (`RC=7`) on resume refusal (`RESUMED_RAN=0`) while logging to `resume_refused.log`/`chain.log`. (4) Separates QE 7.4.1 `BFGS Geometry Optimization` preamble from actual ionic moves. | `fx_cli.py`: all 4 cases (`protected_error`, `parser_unknown`, `normal_json_aliases_proof`, `io_failure_csv_aliases_proof`) → **`rc=2, proof_exists=True, proof_unchanged=True, yes_present=False`**.<br>`fx_carry_geom.py`: `01`/`02` resealed mismatch → **refused (`stress_prep=False` / `yes_rows=0`)**.<br>`fx_shell.py`: **`resume_done_rc7`** → **`rc=4, done_rc=7, postcheck_rc='7'`**.<br>`fx_scf.py`: **`single_scf_banner_only` & `single_scf_qe_bfgs_preamble`** → **`r1=True, runner_ok_out=True, watcher_ok_out=True`** |

## 2. Local Cross-Suite Verification Summary (at `9b17c9c30`, merged FY+FX+FW)

- Selftests: `gb_rigid_separation` **547/547** (`56 / 249 / 242`) · `gb_relax_mutations` **38/38** · `test_run_gb_relax_ibb.sh` **211/211** · `watch_qe_chain_ibb.sh --selftest` **202/202** · `test_run_gb_sep_ibb.sh` **36/36** · block suites `test_r0probe_block` **17(6)**, `test_stage2_gbrlx010_block` **33(15)**, `test_stage2_gbrlx111_110_block` **50(30)**.
- Targeted FL+FO+FR+FU+FX hand mutations: **108/108 RED** (`exception=0`: `py 70`, `runner 19`, `watch 19`).
- Preservation & combined coupling: Stage-1 `010` PBE & D3 **3/3 byte-identical**, R0 `r0-fill` **4/4 & 6/6 byte-identical**, `fm_joint.py.txt` verbatim (against BOTH new FX runner `c4c6f5ae…` AND new FY `gb_theta_uma.py` `b7230a7b…`) **100% PASS**; `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check

- **Q1 (FX P0-1..2, P1-1..2 & P2 closure)**: Re-running `fx_scf`, `fx_prefix`, `fx_shell` (with updated `test_stage2_gbrlx111_110_block.sh` SHA `773715f5…`), `fx_carry`, `fx_cli`, `fx_carry_geom`, and FU/FR controls against `9b17c9c30`, are all FX P0, P1, and P2 items cleanly closed?
- **Q2 (Existing data & combined runner coupling)**: Are Stage-1 `010`, R0 4/4, Stage-2 seals, §19 runner SHA pins (`c4c6f5ae3a30…`), and `fm_joint` coupling all intact?
- **Q3 (Final split verdict)**: **(a) Official `010` (`402147`) direct readout & DEM handoff upon completion: GO / conditional GO / NO-GO**, **(b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission from §19 under runner `c4c6f5ae…` (with operational condition FU P1-4): GO / conditional GO / NO-GO**, and **(c) failed-parent retry carry path: GO / conditional GO / NO-GO**?

*Constraints: Do NOT submit cluster jobs, do NOT open Stage-2 science outputs, do NOT modify the repository, and do NOT write numerical `W` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
