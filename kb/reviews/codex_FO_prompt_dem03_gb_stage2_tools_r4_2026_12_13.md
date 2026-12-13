---
title: "FO 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex FL 수정 v4) 좁은 재확인 — 010 공식 판독 및 111·110 제출 GO 여부"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: FO
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (010 공식 판독 NO-GO · 111/110 순차 제출 조건부 GO · Q2 GO · P0 2 · P1 4 · codex_FO_reply_dem03_gb_stage2_tools_r4_2026_12_13.md · 처분표 claude_FO_reconcile_dem03_gb_stage2_tools_r4_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FO_reply_dem03_gb_stage2_tools_r4_2026_12_13.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) · R0 탐침 4건 · 1단계 마감 `010` 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지).

---

**[DEM 03 Stage-2 Σ1 relax · FL narrow re-check (FO)] Verification of FL fixes on merged FL+FM tree — GO / NO-GO for (a) official 010 readout/handoff upon completion and (b) submitting 111 (3 GPUs) & 110 (4 GPUs) from §19**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `987bf17d1`** (`987bf17d19618887ac96edeb4e054c04b802f9a2` is the merged R3 code baseline containing FL `7a109d63f`, FK `1a3db024c`, and FM `987bf17d1`; prior FL review was against `290ed5d8e` / `b5416097e`). Any commit strictly after `987bf17d1` only adds the `FN`/`FO`/`FP` prompts and reconcile/handoff/index records.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25` `efee2118a967…`, `111_0.45` `42f4aa1e56ef…`, `110_0.47` `8a90c7170420…`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4 valid), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted.
- **Exact files under review & SHA-256 (at `987bf17d1`)**:
  - `tools/wad/gb_rigid_separation.py` — `260dbc918317d0c14e56dff75aff063494f000f9157bb381e9986af52895a509`
  - `tools/wad/gb_relax_mutations.py` — `960f5fd504133cc5c382e7af4964d3c4a19741825e9fb449faf6bcd8454e564b`
  - `tools/wad/run_gb_relax_ibb.sbatch` — `dfb2a75d3e2eb8f649976a82774a54440c09cbdb19593ba5d93b790feb20bf96`
  - `tools/wad/test_run_gb_relax_ibb.sh` — `14e3b1366e67917a7659273c9d9201a714b6b546c3967675d6b860e891cce061`
  - `tools/electronic/watch_qe_chain_ibb.sh` — `0bafe09c37ecad0ee1d905b3fe60756347119f8f2760a02603b83b95260594a9`
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `7ca2e1efa769c05d320475d199b9603d180bb1d316fc0fb3c7871faec06ce184`
  - `tools/wad/test_stage2_gbrlx111_110_block.sh` — `71e87683ce16f0f3d8b5b3d111fdcbd8d9f51307f81e30f3ec8b407053506b1d`
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `3d93c578aa19eb88bcc3ccf144711454839b621bffe785f43764d49e6fe2959c` *(§19-1/2/3 pinned to new runner SHA `dfb2a75d3e2e…`, official Slurm `--export=NGPU=...,SRC=...,REPO=...,EXPECTED_SUMS_SHA256=...,EXPECTED_PP_SUMS_SHA256=...`, `--parsable` `;cluster` strip + numeric ID check, `VERDICT=gates`)*
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4` *(unchanged)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(unchanged)*
- **Prior FL review & evidence archived at**: `kb/reviews/codex_FL_reply_dem03_gb_stage2_tools_r3_2026_12_13.md` and `kb/reviews/codex_FL_evidence_2026_12_13/`.

## 1. FL Finding → Fix Mapping (Before vs. After on All 5 FL Probes)

| FL Finding | Code / Doc Fix at `987bf17d1` (`7a109d63f`) | Archived Probe Before (`b5416097e`) → After (`987bf17d1`) |
|---|---|---|
| **P0-1 · `--legacy_proof` exact single-row parent job match** (`gb_rigid_separation.py`) | Parses `sacct_line` row-by-row requiring exact parent `JobID`, `JobName`, `State == COMPLETED`, and `ExitCode == 0:0` on the **same single row** (rejects `.extern`/`.batch`, substring `1402147`, `10:0`), requires canonical `PSEUDO_SHA256` & `010` input pins, rejects probe-only `chain.log`, and rejects duplicate JSON keys. | `fl_chain`: all 7 legacy exploits (`parent_failed_other_step_ok`, `batch_step_only`, `wrong_job_id_substring`, `bad_exit_code_substring`, `probe_log_in_place_of_main`, `missing_pp_with_legacy`, `wrong_id_and_name_consistent`): `yes_rows: 1 → 0` (`legacy_selftest_control` `1` PASS) |
| **P0-2 · Main `gb`/`open` cell, species, final-block & `verified_carry` binding** (`gb_rigid_separation.py`) | Applies `verified_carry(..., final_only=True)` + initial species/coord verification to main `gb` and `open` on BOTH receipt and legacy paths, rejects conflicting duplicate `Begin final coordinates` blocks, and feeds the verified final `open` structure into R5 dipole check. | `fl_chain` (`receipt_wrong_open_cell_at_stamp`, `legacy_wrong_open_cell_on_intake`) & `fl_cscan` (`open_wrong_final_species`, `open_conflicting_final_blocks`): `yes_rows/csv_yes: 1 → 0` |
| **P0-3 · Single fixed-structure SCF enforcement on `stress`** (`gb_rigid_separation.py`) | Enforces `n_scf == 1`, `n_stress_blocks == 1`, zero BFGS/ionic motion/`Final energy`/`ATOMIC_POSITIONS`, and exact `Reading input from <tag>.in` match. | `fl_cscan`: `relax_output_instead_of_stress_scf` & `stress_input_tag_mismatch`: `csv_yes: 1 → 0` |
| **P1-4 · Mandatory `EXPECTED_*_SHA256`, per-step `.in` SHA re-check, Slurm `--export` spec** (`run_gb_relax_ibb.sbatch`, §19, block/runner tests) | Non-probe runs (`PROBE != 1`) mandate BOTH `EXPECTED_SUMS_SHA256` and `EXPECTED_PP_SUMS_SHA256` (`rc=3`, 0 `pw.x` calls if unset/mismatching); re-verifies `SHA256SUMS`/step `.in` immediately before each `pw.x` call and before writing receipts; §19 switches to official Slurm `--export=NGPU=...,SRC=...,REPO=...,EXPECTED_SUMS_SHA256=...,EXPECTED_PP_SUMS_SHA256=...` and pins runner SHA `dfb2a75d3e2e…` (3/3 blocks). | `fl_submit` (both 111 & 110): `input_resealed_no_pin` & `pp_resealed_no_pin`: `runner_rc: 0 (4 calls) → 3 (0 calls)`; `input_change_midrun`: `changed_input_read: 1 → 0 (rc=3)` (`positive` 4/4 PASS) |
| **P1-5 · Duplicate `RC`/keys & canonical `PSEUDO_SHA256` across `stress`** (`gb_rigid_separation.py`) | Rejects duplicate keys in `done.txt`, receipts, and proof JSON; verifies `PSEUDO_SHA256` against approved canonical PP digests across main, carried, legacy, `stress`, and `c-scan`. | `fl_chain`: `two_done_records_0_then_7`, `two_receipt_rc_7_then_0`, `stress_pp_differs_from_main_local_receipt_valid`: `yes_rows: 1 → 0` |
| **P1-6 · `c-scan` initial coordinate verification** (`gb_rigid_separation.py`) | Added fail-closed initial element & coordinate matching (`init_sites_ok`) in `_cscan_branch_check`. | `fl_cscan`: `01/02_cscan_*_wrong_initial`: `csv_yes: 1 → 0` (`matching_initial` `1` PASS) |
| **P1-7 · Invalidate previous CSV on JSON write failure** (`gb_rigid_separation.py`) | CLI `read --relax` removes pre-existing `--summary_csv`/`--json` and exits `rc=2` on JSON write/replace `OSError`. | `fl_chain`: `failure_with_missing_json_parent`: `yes_rows=1 → rc=2, yes_rows=0` |
| **P2-8 & P2-9 · Watcher 6-key/step-set/empty-STOP, `VERDICT=gates`, `--parsable`, corrupt ledger fail-closed** | Watcher checks `SHA256SUMS` step set, 6 unique receipt keys, `-e STOPPED.txt`, duplicate `RC`, auto `VERDICT=gates`; §19 strips `;cluster` + checks numeric `^[0-9]+$` ID & includes `VERDICT=gates`; corrupt shared retry/stress ledger JSON raises `ValueError` (never treated as empty). | `fl_watch`: `default_cmd` `no_r1_verdict → r1_seen`, `no_pp_runtime`/`missing_step_input`/`empty_stop` `green → held`; `fl_submit`: `bad_id` `rc=1`, `qualified_id` `raw=0`; `fl_reader_followup`: `second_after_shared_ledger_damage` `True → False` |

## 2. Local Verification Summary (at `987bf17d1`, merged FL + FM)

- `gb_rigid_separation.py --selftest` (with D3): **56/56 · 213/213 · 190/190** · `gb_relax_mutations.py --selftest`: **36/36** (new FL targeted mutations **25/25 RED**).
- `test_run_gb_relax_ibb.sh`: **159/159** · `watch_qe_chain_ibb.sh --selftest`: **168/168** · `test_run_gb_sep_ibb.sh`: **36/36**.
- Submit block tests: `test_r0probe_block.sh` **17/17 (6/6 RED)** · `test_stage2_gbrlx010_block.sh` **33/33 (14/14 RED)** · `test_stage2_gbrlx111_110_block.sh` **46/46 (28/28 RED)**.
- Stage-1 closed `010` readout: `report.json` (`0338d846…`), `points.csv`/`curve.csv` (`d278598d…`), `summary.csv` (`f2b41d1f…`) **3/3 byte-identical**; R0 4/4 `r0-fill` **6/6 seal files byte-identical**.
- Joint cross-test on merged FL+FM tree (`987bf17d1`): `gb_theta_uma.py --selftest` **289/289 PASS** AND verbatim `fm_joint.py.txt` (exercising FL's updated `run_gb_relax_ibb.sbatch` + FM's `v3b-judge`) **100% PASS** (`mock_runner` 10/10, 3/3 receipts).

## 3. Narrow Questions for This Re-Check

- **Q1**: Re-running your 5 FL probe scripts (`fl_chain`, `fl_cscan`, `fl_submit`, `fl_watch`, `fl_reader_followup`) plus targeted checks at `987bf17d1`, are all 3 P0, 5 P1, and 2 P2 FL findings cleanly closed with zero new P0/P1 regressions?
- **Q2**: Do Stage-1 closed `010` (3/3) and R0 4/4 `r0-fill` (6/6 seal files) remain byte-identical, and do the updated §19 `111`/`110` submit blocks satisfy Slurm `--export` / `--parsable` / mandatory pin requirements?
- **Q3**: Final split verdict (**GO / conditional GO / NO-GO**) for: **(a)** official `gbrlx010` (`402147`) readout & DEM handoff upon completion (`--legacy_proof` for `402147`, receipts for new runs), and **(b)** sequential submission of `111` (3 GPUs) → `110` (4 GPUs) from §19 (after prior job completion, retrieval, and 1st-author confirmation)?

*Constraints: Do NOT open Stage-2 science outputs, submit cluster jobs, or report numerical `W` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (if any, file:line, reproduction, minimal fix) → Q1–Q3 answers.*
