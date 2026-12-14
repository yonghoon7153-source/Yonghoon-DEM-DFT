---
title: "GB 프롬프트 — DEM 요청문 03 θ V1 단독 (ibb GPU 1장 · Codex FY 수정 v8) 좁은 재확인 — Python 2파일 한정 V1 단독 GO 여부 (러너 무변경·기승인 · sweep/V3b 분리)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: GB
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-14 (V1 단독 NO-GO · FY P1·P2 전부 해제 · 러너 Q2 OK · relax_uma_d3.py P0 2건만 · codex_GB_reply_dem03_gb_theta_v1_r8_2026_12_14.md · 처분표 claude_GB_reconcile_dem03_gb_theta_v1_r8_2026_12_14.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · UMA 검증 V1 단독 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GB_reply_dem03_gb_theta_v1_r8_2026_12_14.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **V1 단독 (ibb GPU 1장 · 수 분) · Python 2파일(`relax_uma_d3.py`, `gb_theta_uma.py`) 한정** ONLY (`run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` 는 FV·FY 모두 통과·무변경 — 러너 재심 제외 · `sweep`/`V3b`/감시기는 계속 분리). 리뷰 중 생산 UMA/DFT/ibb 제출 금지.

---

**[DEM 03 θ · FY narrow re-check (GB)] V1 standalone (1 GPU on `ibb`) ONLY — Python 2-file verification of both mandatory FY P0s (`P0-1` locked ckpt source / no EMA fallback & `P0-2` strict live-model owner/path binding) plus all 3 P1s & P2 (shell runner `73ab9b9d…` UNCHANGED & already cleared) — GO / NO-GO for V1 standalone**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `9b17c9c30`** (`9b17c9c309fb178832a4e1d3c9838844edb19921` is the merged R7 code baseline across FY `971874937`, FX `f1ddd5d12`, and FW `9b17c9c30`; prior FY review was against `b20cbf1c7` / `8d29cfe45`). Any commit strictly after `9b17c9c30` only adds the `FZ`/`GA`/`GB` prompts and reconcile/handoff/index records.
- **Strictly V1 standalone — Python 2 files ONLY**: Only `tools/wad/relax_uma_d3.py` and `tools/wad/gb_theta_uma.py` changed (`971874937`). `tools/wad/run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`) and `tools/wad/test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are **byte-identical** to FV & FY (no runner reopen needed). `sweep`, 5-point fit, `V3b`, and `watch_gb_theta_uma_ibb.sh` remain deferred. Zero `ibb` or production UMA/DFT jobs have been submitted.
- **FY P3 wording correction acknowledged**: When `--sealed` or `--sha256` is duplicated alongside a single unambiguous non-colliding `--json`, `v1-judge` refuses (`rc=2`), preserves all inputs, and removes stale prior output at `--json` (while preserving protected/ambiguous targets).
- **Exact files under review & SHA-256 (at `9b17c9c30`)**:
  - `tools/wad/relax_uma_d3.py` — `1d4e787d459fb140cc871cfc60b2949a7bf43358d662c9db4c41421810adbcaa` *(modified in `971874937`)*
  - `tools/wad/gb_theta_uma.py` — `b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2` *(modified in `971874937`)*
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `73ab9b9db29f78e588a8384e4235530083d5e4404fb3cd81cfb667d73e3eb8b1` *(UNCHANGED — already cleared in FV & FY)*
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `cca2e66be34ac1ae5d87c8cb4f4b523978b58c16b1b2c29adcb75f01a454ca87` *(UNCHANGED)*
  - `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873` *(unchanged canonical V1 17-file source)*
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(unchanged)*
  - `tools/wad/gb_csl_bicrystal.py` — `0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a` *(unchanged)*
  - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53` *(unchanged)*
- **Prior FY review & evidence archived at**: `kb/reviews/codex_FY_reply_dem03_gb_theta_v1_r7_2026_12_13.md` and `kb/reviews/codex_FY_evidence_2026_12_14/`.

## 1. FY Finding → Fix Mapping (Before `5e3b5b654` → After `9b17c9c30`)

| FY Finding | Code Fix at `9b17c9c30` (`971874937`) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (Mandatory) · Lock loader weight source; no EMA fallback; no hiding keys from other ckpt dicts** (`relax_uma_d3.py`) | Wraps multi-container `torch.load` dicts in `_TrackedCkptDict` to lock retrieved container key(s) before comparison, computes `all_ckpt_norm_keys` union across ALL checkpoint weight containers so NO key present in any checkpoint dict can enter `extra_live_buffer_keys` (`forbidden_extra_keys`), locks schema before value comparison (never falling back to smaller EMA dict on value mismatch), and binds chosen `snap_name` & `weight_transform` across pre-eval and pre-seal. | `fy_live.py` verbatim: `buffer_control`, **`dual_control` (`state_dict` 2 keys, `extra=['runtime_buf']`, `norm.running_mean` NOT excluded)**, `dual_bare_control` (`state_dict` 2 keys, `extra=[]`) **`rc=0, calls=15, sealed=True, passed=False`**; **`dual_stale`, `dual_bare_stale`** → **BOTH `rc=2, calls=0, sealed=False`** (plus `buffer_mismatch`, `dual_param_mismatch`, `cached_live_invalid` `rc=2, calls=0`) |
| **P0-2 (Mandatory) · Strict live-model owner & lookup path binding; refuse on lookup failure** (`relax_uma_d3.py`, `gb_theta_uma.py`) | When an explicit active model exists (`predictor.model`/`module`, `predict_unit.model`/`module`, `calc.model`), inspects ONLY that exact object with ZERO fallback to backup `predictor.state_dict` (dict or callable). Binds `(owner_path, owner_obj, kind, snap_name, weight_transform)` at pre-eval and requires identical live object & lookup path at pre-seal. | `fy_live.py`: **`unavailable_control`, `unavailable_stale`, `unavailable_late`** → **ALL `rc=2, calls=0, sealed=False`**.<br>`fy_eval.py`: `full_pair_control` **`rc=0, calls=15, sealed=True`**; `full_pair_stale` `rc=2, calls=0`; **`intermittent_saved_callable`, `intermittent_no_backup`, `intermittent_control`** → **ALL `rc=2, calls=15, sealed=False`** |
| **P1-1 · Symlink + `..` sidecar chain protection & inode dedup** (`gb_theta_uma.py`) | Replaces lexical `abspath`/`normpath` collapsing with `_posix_entry_path` + full POSIX symlink-hop walking (`_expand_path_chain`) and deduplicates existing `.sha256` sidecars solely by `(st_dev, st_ino)` so every distinct sidecar along `dir_symlink/..` is both protected and verified. | `fy_paths.py` verbatim: **`relative_dir_symlink_hop_mid_side`, `relative_dir_symlink_hop_bad_mid_side`** → **`rc=2, target_intact=True`**; **`alias_conflicting_real_side`** → **`rc=2, fresh_pass=False`** |
| **P1-2 · Single-read bytes for SHA-256 + JSON/CSV parse (TOCTOU)** (`gb_theta_uma.py`) | Performs a single binary read for `--sealed`, `--dft_result`, `--dft_csv`, `manifest.json`, and `SHA256SUMS`, verifying SHA-256 and parsing JSON/CSV from the exact same bytes. | `fy_judge.py` verbatim: **`concurrent_refresh`** `rc=0, passed=True, refresh_fired=True` → **`rc=2, passed=None, refresh_fired=False, bytes_read_different=False`** |
| **P1-3 · Exclusive `mkstemp` for progress markers** (`gb_theta_uma.py`, `relax_uma_d3.py`) | Switches `Progress.write` (`progress.txt`) and `_progress` (`.progress.json`) to exclusive `tempfile.mkstemp` + `os.replace` + error cleanup. | `fy_paths.py` verbatim: all 6 `progress.txt.tmp_*` & `.progress.json.tmp_*` (`none`/`symlink`/`hardlink`) → **ALL `rc=0, sealed=True, source_unchanged=True, judge_original_source_rc=0`** |
| **P2 · Reject normalized checkpoint key collisions** (`relax_uma_d3.py`) | `_snapshot_weight_mapping` fails closed on any normalized key collision (even with equal tensor values). | `fy_judge.py` verbatim: `same_raw_key_count_control` **`passed=True`**; **`collision_equal`, `collision_nested`** → **BOTH `producer_rc=2, sealed=False`** (plus all 20 consumer rejections `rc=2`) |

## 2. Local Verification Summary (at `9b17c9c30`, merged FY+FX+FW)

- Selftests: `relax_uma_d3` **112/112** · `gb_theta_uma` **355/355** (positive 104 · negative 251) · `gb_csl_bicrystal` **142/142** · untouched `test_run_gb_theta_uma_ibb.sh` **158/158** · `v1-run --preflight` **RC=0**.
- AST & targeted mutations: `gb_theta_uma` **190/190 AST-valid**, **41/41** selected + **8/8** FV (`m175`–`m182`) + **8/8** new FY (`m183`–`m190`) = **57/57 caught, `traceback=0`**.
- All FY & FV probes verified on `9b17c9c30`: `fy_live`, `fy_eval`, `fy_paths` (20/20), `fy_judge` (20+5+1), `fv_live`, `fv_paths` (43/43, 0 damaged), `fv_consumer` (1+30/30), `fv_judge` (12/12), `fv_fp` (10/10), `fv_fm` (14/14), `fv_shell` (35/35); combined FY+FX `fm_joint.py.txt` **100% PASS**; `validate_canonical` ✅, `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check (V1 Standalone · Python 2 Files ONLY)

- **Q1 (Both mandatory FY P0s + P1/P2 closure)**: Re-running `fy_live`, `fy_eval`, `fy_paths`, `fy_judge`, and FV controls against `9b17c9c30`, are `P0-1`, `P0-2`, all 3 `P1`s, and `P2` cleanly closed while preserving all positive controls (`buffer_control`, `dual_control`, `dual_bare_control`, `full_pair_control`, `tmp_exact_sealed`)?
- **Q2 (Unchanged runner confirmation)**: Confirming `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`) and `test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are byte-identical to FV/FY (no runner reopen required), does `test_run_gb_theta_uma_ibb.sh` remain green against the updated Python files?
- **Q3 (V1 standalone verdict)**: What is the verdict for **V1 standalone (1 GPU on `ibb`, `v1-run` + `v1-judge`) ONLY**: **GO / conditional GO / NO-GO**? *(Confirm `sweep`/`V3b`/watcher remain deferred.)*

*Constraints: Do NOT submit `ibb` jobs, do NOT run production UMA/DFT calculations, do NOT modify the repository, and do NOT write numerical `W`/`σ̄` values in prose. Reply concisely with: one-line V1-standalone verdict → P0–P3 findings in V1 scope (if any) → Q1–Q3 answers.*
