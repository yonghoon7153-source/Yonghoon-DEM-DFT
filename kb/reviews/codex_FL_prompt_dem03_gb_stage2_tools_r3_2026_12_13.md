---
title: "FL 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex FI NO-GO 수정 v3) 좁은 재확인 — 010 공식 판독 및 111·110 제출 GO 여부"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: FL
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (010 공식 판독 NO-GO · 111/110 조건부 GO · Q2 통과 · P0 3 · P1 5 · P2 2 · codex_FL_reply_dem03_gb_stage2_tools_r3_2026_12_13.md · 처분표 claude_FL_reconcile_dem03_gb_stage2_tools_r3_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FL_reply_dem03_gb_stage2_tools_r3_2026_12_13.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) 및 R0 탐침 4건·1단계 마감 `010` 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지).

---

**[DEM 03 Stage-2 Σ1 relax · FI narrow re-check (FL)] Verification of FI NO-GO fixes — GO / NO-GO for (a) official 010 readout/handoff upon completion and (b) submitting 111 (3 GPUs) & 110 (4 GPUs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `290ed5d8e`** (`290ed5d8e` is the merged R2 code baseline across FH/FI/FJ; the FI fix commit itself is **`b0e9377cf`**; prior FI review was against `07ba98dae` / `c82d967d3`). Any commit strictly after `290ed5d8e` only cleans up WIP patch files and adds the `FK`/`FL`/`FM` review prompts and reconcile/handoff/index notes.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25` `efee2118a967…`, `111_0.45` `42f4aa1e56ef…`, `110_0.47` `8a90c7170420…`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4 valid), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted.
- **Exact files under review & SHA-256 (at `290ed5d8e`)**:
  - `tools/wad/gb_rigid_separation.py` — `fe0321b57a951aeeb4a0274835e0576fb5dd883341b07ee30557377de19711dc`
  - `tools/wad/gb_relax_mutations.py` — `2610b087a15a19a107af9b2a4b2dc6b3167e46c09ee05c830b93dfedb68b2e3b`
  - `tools/wad/run_gb_relax_ibb.sbatch` — `6d2a1ab883493ab21a4bb43ebde80a5f2022909d444b8bc699f14802792e303b`
  - `tools/wad/test_run_gb_relax_ibb.sh` — `053aa9813a286135af6b3469d4989186942e5155fc71e509f7545b4f3530ed8d`
  - `tools/electronic/watch_qe_chain_ibb.sh` — `2f7ef4bfc903a814a636ab8b288ba48166cb6f2113da2bd5287af42862730b4f`
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `4ec46767a6c39f4b296b65c0c716231adb34530c85c0b582c3b7ebefc93deee5`
  - `tools/wad/test_stage2_gbrlx111_110_block.sh` — `0b07699ea8585b60df656379fcf1f7763b9489ad4a7012f4c1a00d98e6b769b7` *(new)*
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `4c4e7dffe505ae160cbfb287c35b4614ad070b8ae84af37d9c64bb6e91b31ece` *(§19 updated with `EXPECTED_SUMS_SHA256`/`EXPECTED_PP_SUMS_SHA256`, non-zero error exit, pinned runner SHA `6d2a1ab8…`, and dedicated `gbrlx111` 3-GPU & `gbrlx110` 4-GPU submit blocks)*
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4` *(unchanged)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(unchanged)*
- **Prior FI review & evidence archived at**: `kb/reviews/codex_FI_reply_dem03_gb_stage2_tools_r2_2026_12_11.md` and `kb/reviews/codex_FI_evidence_2026_12_11/` (`fi_reader`, `fi_shell_checks`, `fi_r0`, `fi_suite`).

## 1. FI Finding → Fix Mapping (Before vs. After on `fi_reader` & `fi_shell_checks`)

| FI Finding | Code / Doc Fix at `290ed5d8e` (`b0e9377cf`) | Archived Probe Before (`07ba98dae`) → After (`290ed5d8e`) |
|---|---|---|
| **P0-1 · Official 010 completion & receipt identity** (`gb_rigid_separation.py`) | `read_relax` enforces `STOPPED.txt` absent, `done.txt` `RC=0`, and valid per-step `<tag>.receipt` (`STEP`, `RC=0`, `IN_SHA256`, `OUT_SHA256`, `PP_SHA256`, `RUNTIME_SHA256`) matching current disk files across main, `stress`, and `c-scan` directories (all outputs withheld & any stale CSV removed on failure). For the already-running pre-receipt `402147` job, an explicit `--legacy_proof` path requires verified Slurm/chain/header evidence (failing closed with `dem_input=no` whenever unproven). | `runner_failure_despite_full_output_is_dem_eligible`: `true` → **`false`**; `cli_on_failed_chain_exports_one_yes`: `true` → **`false`** |
| **P0-2 · Non-finite `σzz=NaN`, stale CSV on JSON error, unrelated stress cell** (`gb_rigid_separation.py`) | Stress parser enforces `math.isfinite` on all 6 stress components (`NaN`/`Inf` → R4 fail, no export). `_read_stress` binds stress `.out` to `01_stress_scf.in` (`n_runs==1`, `nat`, cell matrix, volume, `Reading input from`). CLI `read --relax` validates and writes/serializes JSON (with `allow_nan=False`) *before* touching `--summary_csv`, and removes any pre-existing CSV if export is ineligible or serialization fails. | `nan_final_stress_r4_marked_pass`: `true` → **`false`**; `nan_final_stress_exports_one_yes`: `true` → **`false`**; `nan_cli_keeps_previous_eligible_csv`: `true` → **`false`**; `unrelated_stress_cell_still_dem_eligible`: `true` → **`false`** |
| **P0-3 · `c-scan` missing final coords & broken PS₄ / branch continuity** (`gb_rigid_separation.py`) | `_read_cscan` requires complete `Begin/End final coordinates` (`nat` species/atoms) for both `c−` and `c+` endpoints, runs `ps_bonds_check` on both final endpoints, and verifies structural branch continuity against the parent `gb_relax` final structure (rejects missing coords or broken PS₄ tetrahedra). | `branch_final_omitted_is_dem_eligible`: `true` → **`false`**; `changed_branch_geometry_still_dem_eligible`: `true` → **`false`** |
| **P1-4 · Queue-wait input/PP swap & §19 `111`/`110` submit blocks** (`run_gb_relax_ibb.sbatch`, hub §19, new block test) | Runner enforces `EXPECTED_SUMS_SHA256` and `EXPECTED_PP_SUMS_SHA256` passed via `--export=NONE` before starting step 1 (`rc=3`, 0 `pw.x` calls if changed while queued), plus per-step `PSEUDO_SHA256` verification. Hub §19 pins `run_gb_relax_ibb.sbatch` (`6d2a1ab8…`), `EXPECTED_SUMS_SHA256`, and `EXPECTED_PP_SUMS_SHA256` for `010` (3 GPUs) AND adds dedicated submission blocks for `111_0.45` (3 GPUs) and `110_0.47` (4 GPUs), tested by `test_stage2_gbrlx111_110_block.sh` (32/32 · 22/22 RED). | `changed_after_enqueue_executed`: `true` → **`false`** (`rc=3`); `changed_pp_produced_success_receipts`: `true` → **`false`** (`rc=3`); `111`/`110` blocks tested 32/32 + 22/22 RED |
| **P1-5 · Final `open` efield binding & CSV `dipfield` labeling** (`gb_rigid_separation.py`) | `R5_dipole` binds the final `open` `efield` correction strictly to the final converged ionic SCF segment (omitting it no longer reuses an earlier step). Summary CSV definitions explicitly state `dipfield=on` (`tefield+dipfield`) on `W_sep_relax` and `W_sep_relax_cscan` alongside `without dipfield` on `W_sep_rigid`. | `last_open_correction_missing_reuses_earlier_and_exports`: `true` → **`false`**; `relax_export_definition_omits_dipfield_on`: `true` → **`false`**; `cscan_export_definition_omits_dipfield_on`: `true` → **`false`** |
| **P1-6 · Watcher missing STEP / NGPU mismatch & failed-chain display** (`watch_qe_chain_ibb.sh`) | Probe watcher cross-checks `r0_probe.txt` STEP tags against expected `SHA256SUMS` `[0-9][0-9]_*.in` list and checks per-step `NGPU` against footer. Main-chain watcher checks `STOPPED.txt`, `done.txt == RC=0`, and step receipts before printing green/complete status. | `missing_expected_step_still_shown_as_pass`: `true` → **`false`**; `gpu_footer_disagrees_with_steps_still_shown_as_pass`: `true` → **`false`**; `main_watcher_green_R1_shape_despite_runner_failure`: `true` → **`false`** |
| **P2-7 · Cross-copy retry / stress-OOM ledger & §19 non-zero exit** (`gb_rigid_separation.py`, hub §19) | `prepare_rerun` and `prepare_stress` enforce a parent-seal-fingerprint shared ledger (blocking second retries via copied parent folders AND blocking ordinary `prepare_stress` after OOM or non-OOM stress failure without `--after_oom` N=4 probe). §19 blocks return non-zero on failure. | `second_intake_copy_of_same_parent_can_issue_second_retry`: `true` → **`false`**; `ordinary_stress_can_be_reissued_*`: `true` → **`false`** |

## 2. Local Verification Summary (at `290ed5d8e`, merged with FJ)

- `gb_rigid_separation.py --selftest` (with D3): **56/56 · 183/183 · 185/185** · `gb_relax_mutations.py --selftest`: **36/36** (24/24 new FI mutations RED).
- `test_run_gb_relax_ibb.sh`: **151/151** · `watch_qe_chain_ibb.sh --selftest`: **153/153** · `test_run_gb_sep_ibb.sh`: **36/36**.
- Submit block tests: `test_r0probe_block.sh` **17/17 (6/6 RED)** · `test_stage2_gbrlx010_block.sh` **27/27 (12/12 RED)** · `test_stage2_gbrlx111_110_block.sh` **32/32 (22/22 RED)**.
- Stage-1 closed `010` readout (`db/raw/dem_req03_gb_sep_010_398866/`): `report.json` (`0338d846…`), `curve.csv` (`d278598d…`), `summary.csv` (`f2b41d1f…`) **byte-for-byte identical**.
- R0 4/4 `r0-fill` re-execution (`r0p010`..`r0p110b`): all 3 `R0.txt` + 3 `SHA256SUMS` **6/6 byte-for-byte identical** (`010` 3 GPU `16.94`, `111` 3 GPU `16.62`, `110` 3 GPU `25.78` blocked, `110` 4 GPU `19.76` pass).
- Cross-test with merged FJ `gb_theta_uma.py --selftest`: **266/266 PASS**; 6-key receipt schema (`STEP`, `RC`, `IN_SHA256`, `OUT_SHA256`, `PP_SHA256`, `RUNTIME_SHA256`) and `qe_gpu_runtime.sh` SHA (`de3a046e8955…`) match across both tools.

## 3. Narrow Questions for This Re-Check

- **Q1**: Re-running your `fi_reader.py.txt` and `fi_shell_checks.py.txt` probes (plus any targeted adversarial attacks on `--legacy_proof`, `EXPECTED_*_SHA256`, `c-scan` branch checks, and watcher edge cases) at `290ed5d8e`, are all 3 P0, 3 P1, and 2 P2 FI findings cleanly closed with no new P0/P1 regressions?
- **Q2**: Do Stage-1 closed `010` readout (3/3 files) and all 4 pinned R0 probes (`r0-fill` 6/6 seal files) remain byte-identical and valid?
- **Q3**: Are the hub §19 submission blocks for `gbrlx111` (3 GPUs) and `gbrlx110` (4 GPUs) airtight against queue-wait input/PP tampering and Slurm failure modes?
- **Q4**: Final split verdict (**GO / conditional GO / NO-GO**) for: **(a)** official `gbrlx010` (`402147`) readout & DEM handoff upon completion (via `--legacy_proof` for pre-receipt `402147`, and via receipt verification for new runs), and **(b)** submitting `111` (3 GPUs) and `110` (4 GPUs) from §19?

*Constraints: Do NOT open Stage-2 science outputs, submit cluster jobs, or report numerical `W` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (file:line, reproduction, minimal fix) → Q1–Q4 answers.*
