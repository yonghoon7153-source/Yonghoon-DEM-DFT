---
title: "GG 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex GD 수정 v10) 좁은 재확인 — 010 공식 판독 · 111/110 순차 제출 · 재시도 승계 GO 여부"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: GG
track: wad
channel: codex
kind: prompt
status: 회신 수령 완료 2026-12-14 (010 조건부 GO · 111-110/승계 NO-GO · P0 0건 · P1 2 + P2 1 · codex_GG_reply_dem03_gb_stage2_tools_r10_2026_12_14.md 보존)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GG_reply_dem03_gb_stage2_tools_r10_2026_12_14.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) · R0 탐침 4건 · 1단계 마감 `010` 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지).

---

**[DEM 03 Stage-2 Σ1 relax · GD narrow re-check (GG)] Verification of GD P0-1 (cycle-end force-block scan across `Writing all to output data dir`), P1-1 (3-path complete `1..nat` + finite `Total force` check on every SCF + §19 pin sync `c1ad116e1e03…`), P1-2 (failed-parent combined BFGS summary uniqueness & pre-branch count/energy check), P1-3 (single-assignment-per-line child `.in` retry check), and P2 (resume backup failure preservation & malformed `rc=` rejection) — GO / NO-GO for (a) official `010` (`402147`) readout/DEM handoff, (b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission, and (c) failed-parent retry carry**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `6463ae555`** (`6463ae555b829cdf8853d9c2533373a9f03c4724` is the merged R9 code baseline across GE `c99db4a23`, GD `6463ae555`, and GC `913e64fea`; prior GD review was against `18b9808a2` / `d6753bc96`). Any commit strictly after `6463ae555` only adds the `GF`/`GG`/`GH` prompts and reconcile/handoff/index records.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25`, `111_0.45`, `110_0.47`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted. Operational condition FU P1-4 (dedicated job dir, no concurrent sync/restore/resume) remains enforced operationally.
- **Exact files under review & SHA-256 (at `6463ae555`)**:
  - `tools/wad/run_gb_relax_ibb.sbatch` — `c1ad116e1e0398b532744e63ac2444de99f93922b1866ca236494d221a03af2c` *(modified in `6463ae555`)*
  - `tools/wad/gb_rigid_separation.py` — `96fc1aae025db84b4508d742c01218fb7e5e5d8af9dd588a83451848fff6e245` *(modified in `6463ae555`)*
  - `tools/wad/gb_relax_mutations.py` — `8838db2ef57c111853cd3569668e9f096ecd23f0e2ee82e57538bb52df8a23db` *(modified in `6463ae555`)*
  - `tools/wad/test_run_gb_relax_ibb.sh` — `9e2da341fb48d6c06cf2f51d64c9edd77f31d845cd64efb25f5b97dbd6e099b6` *(modified in `6463ae555`)*
  - `tools/electronic/watch_qe_chain_ibb.sh` — `e38368a9d61dab4fcfa00a947a6a75d0b5f0e1edcf7b71ae7816b5daabac1391` *(modified in `6463ae555`)*
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `fe653544b455c4b3eb32783aaccb09af406213ee7a6f9dfabe0f555c44bbd40c` *(unchanged)*
  - `tools/wad/test_stage2_gbrlx111_110_block.sh` — `773715f5f0f2c9b0b4d8c76a135f842b1ac9baaf0d2653389faa29f177948814` *(unchanged)*
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `9cf8a471f46343cd6cf2a8260843fb5561b3f5ab88901cade540a3f1bd849023` *(lines 476, 505, 534 §19 runner SHA pins updated to `c1ad116e1e03…` only)*
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4` *(unchanged)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(unchanged)*
- **Prior GD review & evidence archived at**: `kb/reviews/codex_GD_reply_dem03_gb_stage2_tools_r9_2026_12_14.md` and `kb/reviews/codex_GD_evidence_2026_12_14/`.

## 1. GD Finding → Fix Mapping (Before `d7009529f` → After `6463ae555`)

| GD Finding | Code / Doc Fix at `6463ae555` (`6463ae555`) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (`010` readout) · Cycle-end force-block scan across `Writing all to output data dir`** (`gb_rigid_separation.py`, runner, watcher) | Scans each SCF segment all the way to the next SCF/BFGS/final-coordinates boundary so any stray `atom ... force =` row, second `Forces acting on atoms`, or second `Total force =` after `Total force =` (even after `Writing all to output data dir` or `BFGS Geometry Optimization`) flags `force_block_anomalous=True` / `f_bad=1`, while preserving all 6 official QE named contribution blocks. Also enforces Euclidean `Total force` norm consistency against primary force vectors (`abs(hypot(*vecs) - total) <= 5e-7 + 5e-9*sqrt(3*nat) + 1e-12`, verified 0 false positives across all 17 real Stage-1 010 QE outputs with max ratio 0.7815), catching `replace_primary_only` and `single_digit_primary` across all 3 paths. | `gd_force.py` & `gd_edge.py` verbatim: `low_control`, `qe_named_pbe`, `named_contribution_control` **`yes_rows=1`**; **`duplicate_after_output_write`, `no_last_total_then_write`, `replace_primary_only`, `single_digit_primary`, `duplicate_after_primary`, `duplicate_after_two_totals`, `extra_bfgs_failed`, `prefix_lines_{0,1,2}`, `tail_*`, `after_final_*`** → **ALL `r1=False, yes_rows=0, runner_ok_out=False, watcher_ok_out=False`** |
| **P1-1 (`010` & `111`/`110`) · 3-path complete `1..nat` primary forces + single finite `Total force` per SCF + §19 pin sync** (`gb_rigid_separation.py`, runner, watcher, §19) | All 3 paths verify `nat` from QE header, require unique primary atoms `1..nat` before any named contribution header and before a single finite `Total force =` on EVERY SCF cycle (`n_force_blocks == n_scf_energies`), rejecting `nat+1`, short primary blocks, missing/NaN totals. Syncs all 3 §19 runner pins to `c1ad116e1e03…`. | `gd_shell.py` (identical on `111` & `110`, adapted SHAs): `one`, `three`, `contrib_ok` → **`r1=True, rc=0, calls=4, receipts=4, green4`**; **`extra_atom_nat_plus_1`, `contrib_primary_short`, `primary_short`, `total_missing`** → **ALL `r1=False, runner_ok_out=False, watcher_ok_out=False, rc=4, open_calls=0, receipts=2, held`**.<br>`gd_force.py`: all 12 **`{first,middle,last}_{tail_drop,internal_drop,total_drop,total_nan}`** → **ALL `r1=False, yes_rows=0, runner_ok_out=False, watcher_ok_out=False`** |
| **P1-2 (Retry carry) · Combined BFGS summary uniqueness & pre-branch consistency** (`gb_rigid_separation.py`) | Enforces `n_bfgs_conv + n_bfgs_fail + n_bfgs_malformed <= 1` and moves summary-vs-energy/cycle/move checks ahead of the `from_initial` no-coordinates branch in `prepare_rerun` and in `read_relax` (preserving genuine mid-first-SCF failure & `bfail_ok`). | `gd_parent.py` (adapted reader SHA, both `01_` & `02_`): `normal`, `one_cycle`, `bfail_ok` PASS; **`dual`, `dual_numeric`, `duplicate_success`, `bfail_loss`, `bconv_loss`, `bfail_gap`, `bfail_truncated_gap`, `bfail_stopped_gap`** → **ALL refused (`issued=False` or `yes_rows=0`)** |
| **P1-3 (Retry carry) · Single-assignment-per-line child `.in` retry check** (`gb_rigid_separation.py`) | Allows ONLY the single expected assignment plus optional trailing `! comment` on the 3 retry lines (`mixing_beta`, `prefix`, `outdir`), rejecting comma-appended settings, duplicate parameters, and coordinate freeze flags (`0 0 0`). | `gd_parent.py` (both `01_` & `02_`): **`child_beta_explicit`, `child_beta_repeat`, `child_beta_other`, `child_beta_other_newline`, `child_prefix_extra`, `child_outdir_extra`, `child_fixatom`** → **ALL `yes_rows=0`** (`child_beta_comment` allowed per comment rule) |
| **P2 · Resume backup-failure preservation & malformed `rc=` rejection** (`run_gb_relax_ibb.sbatch`, `gb_rigid_separation.py`) | (1) Preserves original `done.txt` & `STOPPED.txt` if `.incomplete_*` backup fails before a new step starts (logging refusal separately, `rc=2`). (2) Rejects bare `rc=` / `rc= 0` / malformed `rc=` tokens in `STOPPED.txt` while preserving legacy no-`rc` format (`stop_variant_no`) and valid `rc=7`. | `gd_shell.py`: **`resume_backup_refused`** → **`rc=2, calls=0, done_rc=7, previous_done_identical=True, previous_stop_identical=True`**.<br>`gd_parent.py`: **`stop_variant_empty`, `stop_variant_spaced`, `stop_variant_rc0`, `stop_variant_rc4`** → **ALL `issued=False`** (`stop_variant_no`, `stop_variant_rc7` PASS) |

## 2. Local Cross-Suite Verification Summary (at `6463ae555`, merged GE+GD+GC)

- Selftests: `gb_rigid_separation` **569/569** · `gb_relax_mutations` **38/38** · `test_run_gb_relax_ibb.sh` **274/274** · `watch_qe_chain_ibb.sh --selftest` **220/220** · `test_run_gb_sep_ibb.sh` **36/36** · block suites `test_r0probe_block` **17(6)**, `test_stage2_gbrlx010_block` **33(15)**, `test_stage2_gbrlx111_110_block` **50(30)**.
- Targeted FL+FO+FR+FU+FX+GA+GD hand mutations: **150/150 RED** (`exception=0`).
- Preservation & combined coupling: Stage-1 `010` PBE & D3 **3/3 byte-identical**, R0 `r0-fill` **4/4 & 6/6 byte-identical**, `fm_joint.py.txt` verbatim (against new GD runner `c1ad116e1e03…` + unchanged `gb_theta_uma.py` `b7230a7b…`) **100% PASS**; `gd_cli` 100% PASS; `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check

- **Q1 (GD P0-1, P1-1..3 & P2 closure)**: Re-running `gd_force`, `gd_edge`, `gd_cli`, `gd_parent` (adapted reader SHA), `gd_shell` (adapted runner/watch/block SHAs `c1ad116e1e03…` / `773715f5f0f2…`), and GA controls against `6463ae555`, are all GD P0, P1, and P2 items cleanly closed?
- **Q2 (Existing data & combined runner coupling)**: Are Stage-1 `010`, R0 4/4, Stage-2 seals, §19 runner SHA pins (`c1ad116e1e03…`), and `fm_joint` coupling all intact?
- **Q3 (Final split verdict)**: **(a) Official `010` (`402147`) direct readout & DEM handoff upon completion: GO / conditional GO / NO-GO**, **(b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission from §19 under runner `c1ad116e1e03…` (with operational condition FU P1-4): GO / conditional GO / NO-GO**, and **(c) failed-parent retry carry path: GO / conditional GO / NO-GO**?

*Constraints: Do NOT submit cluster jobs, do NOT open Stage-2 science outputs, do NOT modify the repository, and do NOT write numerical `W` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
