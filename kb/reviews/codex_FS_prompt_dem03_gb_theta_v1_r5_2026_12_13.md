---
title: "FS 프롬프트 — DEM 요청문 03 θ V1 단독 (ibb GPU 1장 · Codex FP V1 병목 수정 v5) 좁은 재확인 — V1 단독 GO 여부 (sweep·V3b·감시기 분리)"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: FS
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (V1 단독 NO-GO · Q2 러너 해제 · 재승인 조건 딱 2건 P0 1 + P1 1 · codex_FS_reply_dem03_gb_theta_v1_r5_2026_12_13.md · 처분표 claude_FS_reconcile_dem03_gb_theta_v1_r5_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · UMA 검증 V1 단독 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FS_reply_dem03_gb_theta_v1_r5_2026_12_13.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **V1 단독 (ibb GPU 1장 · 수 분)** ONLY (Codex FP 권고대로 `sweep`/`V3b`/감시기 후속 항목은 V1 통과 뒤 별도 마감 · 단 공용 파서 `FP P0-3` 공백 에너지 줄은 `7b0d42529` 에서 선행 해결됨). 리뷰 중 생산 UMA/DFT/ibb 제출 금지.

---

**[DEM 03 θ · FP narrow re-check (FS)] V1 standalone (1 GPU on `ibb`) ONLY — GO / NO-GO for launching V1 and officially judging `v1-judge` (sweep / V3b / watcher explicitly deferred per FP recommendation)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `20ebe864c`** (`20ebe864ca8b84f0400467f6108a8995ffbdc4db` is the merged R4 code baseline across FN/FO/FP; the FP V1 fix commit itself is **`20ebe864c`**; prior FP review was against `987bf17d1` / `73697f0f5`). Any commit strictly after `20ebe864c` only adds the `FQ`/`FR`/`FS` prompts and reconcile/handoff/index records.
- **Explicitly narrowed scope (per FP recommendation & owner approval)**:
  - **IN SCOPE (this re-check)**: **V1 standalone (1 GPU on `ibb`)** end-to-end — `run_gb_theta_uma_ibb.sbatch` (`MODE=v1-run`), `relax_uma_d3.py` checkpoint binding, and `gb_theta_uma.py` (`v1-run` and `v1-judge`), closing FP **`P0-1`**, **`P1-1`**, **`P1-5` (V1)**, and **`P2-1` (runner invalid-mode marker preservation & partial-requeue SRC guard)**.
  - **EXPLICITLY DEFERRED (NOT requested for GO here)**: `sweep` 5-point fit completeness (`FP P0-2`), `sweep` bound JSON check (`P1-2`), `V3b` parent/R0/stale-malformed-done (`P1-3`, `P1-4`, `P1-5` V3b), and `watch_gb_theta_uma_ibb.sh` (`P1-6`). Those will be addressed in a dedicated pre-sweep round after V1 completes. *(Note: shared-parser `FP P0-3` indented `! total energy` / `ATOMIC_POSITIONS` was already closed in `gb_rigid_separation.py` `7b0d42529` — 6/6 `fp_v3b` indented cases now return `CannotJudge`.)*
- **Zero production runs**: No `ibb` V1, sweep, or V3b jobs have been submitted.
- **Exact files under review & SHA-256 (at `20ebe864c`)**:
  - `tools/wad/relax_uma_d3.py` — `d5d42d3b44a0f5b17e23f8770580dd70e7f8a0b5a61cc84d23151bab4cb98e19` *(modified in `20ebe864c`)*
  - `tools/wad/gb_theta_uma.py` — `21097d54a7f7f8b0457db550655af68f56e5f773665e2d5b762c0de3ced12ee8` *(modified in `20ebe864c`)*
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `656347820f3bac0b3a94c664cd6a2bec10c60870bc62fda62ea5e50530cc3f37` *(modified in `20ebe864c`)*
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `9328f76bc17efaba555a6a982f568dc1b5fe3bac1e5761e0d641ea6dfbdd2e83` *(modified in `20ebe864c`)*
  - `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873` *(unchanged canonical V1 17-file source)*
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(unchanged)*
  - `tools/wad/gb_csl_bicrystal.py` — `0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a` *(unchanged)*
  - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53` *(unchanged)*
- **Prior FP review & evidence archived at**: `kb/reviews/codex_FP_reply_dem03_gb_theta_amend2_tools_r4_2026_12_13.md` and `kb/reviews/codex_FP_evidence_2026_12_13/`.

## 1. FP V1 Blocker → Fix Mapping (Before vs. After on Archived FP/FM Probes)

| FP V1 Finding | Code Fix at `20ebe864c` | Archived Probe Before (`73697f0f5`) → After (`20ebe864c`) |
|---|---|---|
| **P0-1 · Unloaded checkpoint sealed (0 successful weight loads / attribute-only / failed fallback / `tasks_config` non-weight dict / extensionless handle replacement)** (`relax_uma_d3.py`, `gb_theta_uma.py`) | Requires at least one **successful weight-bearing load** (`torch.load` / verified weight loader) returning a real state/model payload (rejecting config-only dicts, empty/failed attempts, and attribute-only without verified load bytes), hashes the exact consumed weight bytes bound to the live predictor instance (rejecting mid-load file/blob swaps regardless of extension), and cross-checks any predictor path attribute strictly as an agreement check (never as a standalone proof). On any mismatch/ambiguity/failure, aborts with `rc=2` and **`evaluations=0`, `sealed=false`**. | `fp_loader.py.txt` verbatim: `tracked` & `known_load` **`rc=0, evaluations=15, sealed=true, judge_rc=0`**; **8/8 adversarial cases** (`wrong_attr`, `wrong_attr_blob`, `cached_failed_fallback`, `config_not_weights`, `tracked_replace`, `blob_replace`, `missing_attribute_read`, `cached_ok`) **`rc=2, evaluations=0, sealed=false`**; `fm_loader.py.txt` verbatim: 4/4 positives `(0, True)`, 8/8 negatives `(2, None)`, `finite_energy_nonfinite_force` `(4, None)` |
| **P1-1 · `run_gb_theta_uma_ibb.sbatch` `--export=ALL` lets caller env hijack V1 into sweep** (`run_gb_theta_uma_ibb.sbatch`, `test_run_gb_theta_uma_ibb.sh`) | Removes `--export=ALL` everywhere in docs/comments/tests and enforces explicit `--export=MODE=v1-run,SRC=...,REPO=...,PY=...`; inside `MODE=v1-run`, immediately refuses (`rc=2`) if `PLANE` or `RUN_DIR` is non-empty, or if a partial pre-existing V1 folder has a mismatched `SRC` hash. | `has_export_ALL: False`, `has_explicit_v1_export: True`; `v1_control_rc=0`, `v1_rejects_nonempty_PLANE_rc=2`, `v1_rejects_nonempty_RUN_DIR_rc=2`, `v1_fresh_tampered_src_rc=3`, `v1_partial_requeue_changed_src_rc=2` (`sealed=false`) |
| **P1-5 (V1) · Stale `v1_gates.json` survives exception in `v1-judge`** (`gb_theta_uma.py`) | Wraps `v1-judge` output path handling so any pre-existing `--json` output (e.g., an earlier passing `v1_gates.json`) is unlinked on **any** failure path or unhandled exception (`empty_sidecar`, `missing_dft`, `malformed_result`, decode/IO errors). | `fp_loader.py.txt` `gate_cleanup` verbatim: `empty_sidecar`, `missing_dft`, `malformed_result` → **3/3 `status=2, old_pass_unchanged=false`** |
| **P2-1 (Runner) · Invalid `MODE` on completed `RUN_DIR` overwrites `done.txt` / creates `STOPPED.txt`** (`run_gb_theta_uma_ibb.sbatch`) | Validates `MODE` and checks existing completion/seal markers **before** touching `done.txt`, `STOPPED.txt`, or symlinks in `RUN_DIR`. | `invalid_mode_completed_dir`: **`rc=2, preserved=true, stop_created=false`** (was `preserved=false, stop_created=true`) |

## 2. Local Verification Summary (at `20ebe864c`)

- Selftests (merged tree): `relax_uma_d3` **65/65** · `gb_theta_uma` **302/302** (`164/164` AST-valid; **20/20** V1/FM/FP mutants RED, 0 tracebacks) · `test_run_gb_theta_uma_ibb.sh` **144/144** (**29/29** RED) · `gb_csl_bicrystal` **142/142**.
- Archived probes on `20ebe864c`: `fp_loader.py.txt` verbatim (2/2 positives PASS, 8/8 adversarial `rc=2 / evals=0 / sealed=false`, 3/3 `gate_cleanup old_pass_unchanged=false`), `fm_loader.py.txt` verbatim (4/4 positives, 8/8 negatives, 1 non-finite force `rc=4`), and V1 runner env/mode/requeue checks 100% PASS.
- Note: `sweep` / `V3b` / `watch_gb_theta_uma_ibb.sh` were NOT modified in this V1-only commit (except shared-parser `FP P0-3` already resolved in `gb_rigid_separation.py` `7b0d42529`).

## 3. Narrow Questions for This Re-Check (V1 Standalone ONLY)

- **Q1 (`P0-1` & `P1-5` V1)**: Re-running `fp_loader.py.txt` and `fm_loader.py.txt` (plus any fresh checkpoint-binding / stale-`v1_gates.json` probes) at `20ebe864c`, are `P0-1` and `P1-5` (V1) cleanly closed?
- **Q2 (`P1-1` & `P2-1` V1 runner)**: Inspecting `run_gb_theta_uma_ibb.sbatch` (`65634782…`) and testing V1 submission/env/requeue/invalid-mode cases, are `--export=ALL` inheritance, non-empty `PLANE`/`RUN_DIR`, partial-requeue `SRC` drift, and completed-dir marker overwrite cleanly closed?
- **Q3 (V1 standalone verdict)**: What is the verdict for **V1 standalone (1 GPU on `ibb`, `v1-run` + `v1-judge`) ONLY**: **GO / conditional GO / NO-GO**? *(Confirm `sweep`/`V3b`/watcher remain out of scope for this V1 launch.)*

*Constraints: Do NOT submit `ibb` jobs, do NOT run production UMA/DFT calculations, do NOT modify the repository, and do NOT write numerical `W`/`σ̄` values in prose. Reply concisely with: one-line V1-standalone verdict → P0–P3 findings in V1 scope (if any) → Q1–Q3 answers.*
