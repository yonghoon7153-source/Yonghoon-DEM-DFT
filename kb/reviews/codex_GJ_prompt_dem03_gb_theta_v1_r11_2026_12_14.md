---
title: "GJ 프롬프트 — DEM 요청문 03 θ V1 단독 (ibb GPU 1장 · Codex GH 수정 v11) 좁은 재확인 — relax_uma_d3.py 1파일 P0-1(유일 잔여 차단) + P2 해소 V1 단독 GO 여부"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: GJ
track: wad
channel: codex
kind: prompt
status: 발송 준비 끝 2026-12-14 (Codex 병렬 재승인 — V1 단독 relax_uma_d3.py 1파일 한정 · gb_theta_uma/러너 무변경 · 코드 기준 105308532 · 회신 오면 codex_GJ_reply_dem03_gb_theta_v1_r11_2026_12_14.md 로 원문 보존)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · UMA 검증 V1 단독 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GJ_reply_dem03_gb_theta_v1_r11_2026_12_14.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **V1 단독 (ibb GPU 1장 · 수 분) · `tools/wad/relax_uma_d3.py` 단일 파일 P0-1(유일 잔여 차단) + P2 한정** ONLY (`GE P0-2` GH에서 해제 완료 · `gb_theta_uma.py` `b7230a7b…` · `run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` · `test_run_gb_theta_uma_ibb.sh` `cca2e66b…` 전부 바이트 동일·무변경 · `sweep`/`V3b`/감시기 분리). 리뷰 중 생산 UMA/DFT/ibb 제출 금지.

---

**[DEM 03 θ · GH narrow re-check (GJ)] V1 standalone (1 GPU on `ibb`) ONLY — Single-file (`tools/wad/relax_uma_d3.py`) verification of the SOLE remaining GH blocker (`P0-1`: `OrderedDict` `vars()` guard, top-level metadata allow-list, no top-level-only container lock, live `_extra_state` excluded from `extra_live_buffer_keys` + pure `_extra_state` digest binding) plus non-blocking `P2` (unified flat root `ndarray` support) — `GE P0-2` already cleared & `gb_theta_uma.py`/runner UNCHANGED — GO / NO-GO for V1 standalone**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `105308532`** (`10530853210c46f0c2d1391a73a85dfb82d7a528` is the merged R10 code baseline across GH `f160581c4`, GF `52fb5d5c2`, and GG `105308532`; prior GH review was against `6463ae555` / `dcc92997d`, where GE P0-2 was cleared and only P0-1 remained). Any commit strictly after `105308532` only adds the `GI`/`GJ` prompts and reconcile/handoff/index records.
- **Strictly V1 standalone — SINGLE FILE (`tools/wad/relax_uma_d3.py`) ONLY**: Only `tools/wad/relax_uma_d3.py` changed (`f160581c4`). `tools/wad/gb_theta_uma.py` (`b7230a7b…`), `tools/wad/run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`), and `tools/wad/test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are **100% byte-identical** to GB/GE/GH. `sweep`, 5-point fit, `V3b`, and `watch_gb_theta_uma_ibb.sh` remain deferred. Zero `ibb` or production UMA/DFT jobs have been submitted.
- **Explicit Top-Level & Flat-Root Contract**:
  - Container envelopes (`has_any_container_key=True`): plain `dict`/`OrderedDict` with empty `vars(res)` (zero `._metadata` or arbitrary attrs), candidate containers strictly from `{ema_state_dict, model_state_dict, state_dict, model}`, and every non-container top-level key strictly in `_ALLOWED_TOP_LEVEL_META_KEYS` (`_metadata`, `_extra_state`, plus fairchem pure-metadata keys `config`, `model_config`, `tasks_config`, `epoch`, `step`, `steps`, `version`, `hyper_parameters`, `pytorch-lightning_version`, `lr_schedulers`, `optimizer_states`) satisfying `_is_pure_metadata_value(value)` (zero tensors/ndarrays/nested `OrderedDict` attrs). Disallowed keys (`weights`, `auxiliary`, `root_state_dict`, mixed root tensors, etc.) fail closed before evaluation (`rc=2, calls=0, sealed=False`).
  - Flat root checkpoints (`not has_any_container_key`): accept both `torch.Tensor` and numeric `np.ndarray` (matching `state_dict` interior rules), verifying exact weights and pure metadata identically.
- **Exact files under review & SHA-256 (at `105308532`)**:
  - `tools/wad/relax_uma_d3.py` — `7bb0246af006797d8a3724c5ff3863b1e933c0bb4a78c0ad03c9163c83865edd` *(modified in `f160581c4` — ONLY changed file)*
  - `tools/wad/gb_theta_uma.py` — `b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2` *(UNCHANGED — already cleared in GB/GE/GH)*
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `73ab9b9db29f78e588a8384e4235530083d5e4404fb3cd81cfb667d73e3eb8b1` *(UNCHANGED — already cleared in FV/FY/GB/GE/GH)*
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `cca2e66be34ac1ae5d87c8cb4f4b523978b58c16b1b2c29adcb75f01a454ca87` *(UNCHANGED)*
  - `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873` *(unchanged canonical V1 17-file source)*
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(unchanged)*
  - `tools/wad/gb_csl_bicrystal.py` — `0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a` *(unchanged)*
  - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53` *(unchanged)*
- **Prior GH review & evidence archived at**: `kb/reviews/codex_GH_reply_dem03_gb_theta_v1_r10_2026_12_14.md` and `kb/reviews/codex_GH_evidence_2026_12_14/`.

## 1. GH Finding → Fix Mapping (Before `d6e84ca86` → After `105308532`)

| GH Finding | Code Fix at `105308532` (`f160581c4` · `relax_uma_d3.py` ONLY) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (SOLE Mandatory Blocker) · Top-level metadata allow-list, `OrderedDict` `vars()` guard, inner-read-only lock, & `_extra_state` runtime-buffer exclusion** (`relax_uma_d3.py`) | Applies all 4 guards verified in `gh_differential.py` + pure `_extra_state` digest binding: (1) rejects non-empty `vars(val)` on top-level & nested `OrderedDict`s (`outer_attr`, `inner_ordered`) and checks exact `type(k) is str`; (2) rejects any disallowed top-level key (`weights`, `auxiliary`, `root_state_dict`, `mixed_root`) or non-pure value under allowed metadata keys (`outer_extra`, `outer_direct`, `outer_meta`); (3) forbids top-level-only source locking when `tracking_active and not inner_set`; (4) permanently excludes `_is_extra_state_key(k)` from `extra_live_buffer_keys` in both `_schema_match_state_dict` and `validate_weight_transform_evidence`, and binds pure `_extra_state` digests pre-eval/pre-seal (catching `lateextra_mismatch` at `calls=0`). | **ZERO false seals across all 209 cases**:<br>• `gh_read.py` (42): **7 → 0** (`alt_*_mismatch`, `mixed_root_mismatch`, `mixed_alias_mismatch` all `rc=2, calls=0, sealed=False`; all 10 legitimate controls PASS)<br>• `gh_meta.py` (33): **12 → 0** (`inner_ordered_*`, `outer_{attr,direct,extra,meta,unknown}_*` all `rc=2, calls=0, sealed=False`)<br>• `gh_target.py` (24): **2 → 0** (`pure_{none,mismatch,late}` & `lateextra_mismatch` `rc=2, calls=0, sealed=False`; `lateextra_late` `sealed=False`)<br>• `gh_attr.py` (14): **14/14** unchanged (`dynamic_none` PASS, 13 negatives blocked) |
| **P2 (Non-blocking · Closed) · Unified flat root `ndarray` support** (`relax_uma_d3.py`) | Flat root branch uses `_tensor_spec(v, torch_mod) is not None` (matching `state_dict` interior rules for both `torch.Tensor` and numeric `np.ndarray`) while keeping strict pure-metadata & `vars(res)` validation and rejecting mixed-root envelopes. | `gh_target.py` & `gh_meta.py`: **`root_none` & `root_array_none`** → **PASS (`rc=0, calls=15, sealed=True, passed=False`)**; **`root_mismatch` & `root_array_mismatch`** → **`rc=2, calls=0, sealed=False`**; **`root_late` & `root_array_late`** → **`rc=2, calls=15, sealed=False`** |

## 2. Local Verification Summary (at `105308532`, merged GH+GF+GG)

- Selftests: `relax_uma_d3` **183/183** (+27 GH tests) · unchanged `gb_theta_uma` **355/355** · `gb_csl_bicrystal` **142/142** · unchanged `test_run_gb_theta_uma_ibb.sh` **158/158** · `v1-run --preflight` **RC=0**.
- Targeted mutations: **57/57** caught (`fv_mutate` 41 + `fy_mutate` 8 + `gb_mutate` 8, `traceback=0`).
- All GH/GE/GB/FY/FV probes verified on `105308532`: `gh_read` (**42/42**, 0 false seals), `gh_meta` (**33/33**, 0 false seals), `gh_target` (**24/24**, 0 false seals), `gh_attr` (**14/14**), `ge_containers` (**26/26**), `ge_state` (**27/27**), `ge_owners` (**18/18**), `gb_extra` (**14/14**), `fy_live` (**11/11**), `fy_eval` (5/5 JSON), `fy_paths`, `fy_judge`, `fv_live` (6/6 JSON), `fv_paths`, `fv_consumer`, `fv_judge`, `fv_fp`, `fv_fm`, `fv_shell`, `fm_joint.py.txt` **100% PASS**; `validate_canonical` ✅, `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check (V1 Standalone · `relax_uma_d3.py` Single File ONLY)

- **Q1 (Sole GH P0-1 + P2)**: Re-running `gh_read`, `gh_meta`, `gh_target`, `gh_attr`, `ge_*`, `gb_extra`, and FY/FV controls against `105308532`, are GH P0-1 and P2 cleanly closed with zero false seals and zero regression on positive controls?
- **Q2 (Unchanged files confirmation)**: Confirming `gb_theta_uma.py` (`b7230a7b…`), `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`), and `test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are byte-identical to GB/GE/GH, do all self-checks and runner tests remain green?
- **Q3 (V1 standalone verdict)**: What is the verdict for **V1 standalone (1 GPU on `ibb`, `v1-run` + `v1-judge`) ONLY**: **GO / conditional GO / NO-GO**? *(Confirm `sweep`/`V3b`/watcher remain deferred.)*

*Constraints: Do NOT submit `ibb` jobs, do NOT run production UMA/DFT calculations, do NOT modify the repository, and do NOT write numerical `W`/`σ̄` values in prose. Reply concisely with: one-line V1-standalone verdict → P0–P3 findings in V1 scope (if any) → Q1–Q3 answers.*
