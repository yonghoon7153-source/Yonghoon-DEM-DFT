---
title: "GH 프롬프트 — DEM 요청문 03 θ V1 단독 (ibb GPU 1장 · Codex GE 수정 v10) 좁은 재확인 — relax_uma_d3.py 1파일 허용 컨테이너·메타데이터 화이트리스트 및 위임 차단 V1 단독 GO 여부"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: GH
track: wad
channel: codex
kind: prompt
status: 발송 준비 끝 2026-12-14 (Codex 병렬 재승인 — V1 단독 relax_uma_d3.py 1파일 한정 · gb_theta_uma/러너 무변경 · 코드 기준 6463ae555 · 회신 오면 codex_GH_reply_dem03_gb_theta_v1_r10_2026_12_14.md 로 원문 보존)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · UMA 검증 V1 단독 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GH_reply_dem03_gb_theta_v1_r10_2026_12_14.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **V1 단독 (ibb GPU 1장 · 수 분) · `tools/wad/relax_uma_d3.py` 단일 파일 P0 2건 한정** ONLY (`gb_theta_uma.py` `b7230a7b…` · `run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` · `test_run_gb_theta_uma_ibb.sh` `cca2e66b…` 전부 바이트 동일·무변경 · `sweep`/`V3b`/감시기 분리). 리뷰 중 생산 UMA/DFT/ibb 제출 금지.

---

**[DEM 03 θ · GE narrow re-check (GH)] V1 standalone (1 GPU on `ibb`) ONLY — Single-file (`tools/wad/relax_uma_d3.py`) verification of BOTH mandatory GE P0s (`P0-1` explicit checkpoint container & pure-metadata allow-list + inner read-level container selection; `P0-2` blocking `__getattr__` delegation on declared attributes via `type(obj).__getattribute__`) — `gb_theta_uma.py` & shell runner UNCHANGED — GO / NO-GO for V1 standalone**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `6463ae555`** (`6463ae555b829cdf8853d9c2533373a9f03c4724` is the merged R9 code baseline across GE `c99db4a23`, GD `6463ae555`, and GC `913e64fea`; prior GE review was against `18b9808a2` / `d6753bc96`). Any commit strictly after `6463ae555` only adds the `GF`/`GG`/`GH` prompts and reconcile/handoff/index records.
- **Strictly V1 standalone — SINGLE FILE (`tools/wad/relax_uma_d3.py`) ONLY**: Only `tools/wad/relax_uma_d3.py` changed (`c99db4a23`). `tools/wad/gb_theta_uma.py` (`b7230a7b…`), `tools/wad/run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`), and `tools/wad/test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are **100% byte-identical** to GB/GE. `sweep`, 5-point fit, `V3b`, and `watch_gb_theta_uma_ibb.sh` remain deferred. Zero `ibb` or production UMA/DFT jobs have been submitted.
- **Explicit Supported Format Contract (per GE Q3 guidance)**: Top-level checkpoint payloads MUST be plain `dict`/`OrderedDict` with candidate containers strictly from `{ema_state_dict, model_state_dict, state_dict, model, root_state_dict}` (plain flat `dict`/`OrderedDict` of tensors/ndarrays + strictly pure primitive `_metadata` / `_extra_state`, or direct tensor/ndarray `_extra_state` hashed as a verified weight). Any unsupported nested container (`model['state_dict']`, `state_dict['state_dict']`), object/custom-Mapping container (`SimpleNamespace`, `UserDict`), tensor/ndarray nested inside `_extra_state` dict, arbitrary metadata key, or ambiguous multi-container weight read fails closed before evaluation (`rc=2, calls=0, sealed=False`).
- **Exact files under review & SHA-256 (at `6463ae555`)**:
  - `tools/wad/relax_uma_d3.py` — `15b1966fd2b272f24514d97a2d766d5819fcfd1a997cb6469acb7adadf34bd22` *(modified in `c99db4a23` — ONLY changed file)*
  - `tools/wad/gb_theta_uma.py` — `b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2` *(UNCHANGED — already cleared in GB/GE)*
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `73ab9b9db29f78e588a8384e4235530083d5e4404fb3cd81cfb667d73e3eb8b1` *(UNCHANGED — already cleared in FV/FY/GB/GE)*
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `cca2e66be34ac1ae5d87c8cb4f4b523978b58c16b1b2c29adcb75f01a454ca87` *(UNCHANGED)*
  - `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873` *(unchanged canonical V1 17-file source)*
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(unchanged)*
  - `tools/wad/gb_csl_bicrystal.py` — `0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a` *(unchanged)*
  - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53` *(unchanged)*
- **Prior GE review & evidence archived at**: `kb/reviews/codex_GE_reply_dem03_gb_theta_v1_r9_2026_12_14.md` and `kb/reviews/codex_GE_evidence_2026_12_14/`.

## 1. GE Finding → Fix Mapping (Before `d7009529f` → After `6463ae555`)

| GE Finding | Code Fix at `6463ae555` (`c99db4a23` · `relax_uma_d3.py` ONLY) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (Mandatory) · Explicit checkpoint container & pure-metadata allow-list + inner read-level container selection** (`relax_uma_d3.py`) | (1) Restricts top-level payloads & every candidate weight container (`ema_state_dict`, `model_state_dict`, `state_dict`, `model`) to plain `dict`/`OrderedDict`; rejects `SimpleNamespace`/`UserDict`/nested `{'state_dict': ...}`/unparseable containers immediately before evaluation (zero fallback to EMA). (2) Enforces `_is_pure_metadata_value` on both checkpoint & live `model.state_dict()`: direct tensor/ndarray `_extra_state` is hashed & verified as a real weight key, pure primitive `_metadata`/`_extra_state` is skipped, and any tensor/ndarray nested inside an `_extra_state` dict fails closed. (3) Wraps both top-level and inner candidate dicts (`_TrackedWeightsDict`/`_TrackedWeightsOrderedDict`), preserving wrappers across `.copy()`/`dict(ck)`/`{**ck}` and selecting ONLY the unique container whose inner weights were actually read (`len(inner_read_snaps) == 1`; fails closed on `>1` or ambiguous bulk copy). | `ge_containers.py` (26 cases): **`nested_model_*`, `object_model_*`, `mapping_model_*`, `peek_clone_mismatch`, `peek_bad_mismatch`** → **ALL `rc=2, calls=0, sealed=False`**; `plain_model_none`, `ordered_none`, `copied_none`, `peek_none`, `peek_copied_none`, `peek_clone_none` → **PASS (`rc=0, calls=15, sealed=True, passed=False`)**.<br>`ge_state.py` (27 cases): **`root_dict_*`, `nested_dict_*`, `nested_runtime_*`** (9/9) → **ALL `rc=2, calls=0, sealed=False`**; `basic`, `wrapped`, `root_tensor`, `nested_tensor` controls PASS `none`, reject `mismatch` (`calls=0`) and `late` (`sealed=False`) |
| **P0-2 (Mandatory) · Block `__getattr__` delegation on declared attributes** (`relax_uma_d3.py`) | Updates `_lookup_attr_strict` to invoke `type(obj).__getattribute__(obj, attr)` whenever `declared` is True (exact `ge_owners_counterfactual.py` fix), and uses `_lookup_attr_strict` in `_extract_module_param_keys`, so failing declared `@property`/descriptor attributes never delegate to `__getattr__` saved copies. | `ge_owners.py` (18 cases): **`prop_proxy_{none,mismatch}`, `state_proxy_{none,mismatch}`** → **ALL `rc=2, calls=0, sealed=False, fallback_reads=0`**; **`state_proxy_late`** → **`rc=2, calls=15, sealed=False, fallback_reads=0`**; `six_none` PASS & `holder/alias/owner/state_plain_late` preserved |

## 2. Local Verification Summary (at `6463ae555`, merged GE+GD+GC)

- Selftests: `relax_uma_d3` **156/156** (+23 GE tests) · unchanged `gb_theta_uma` **355/355** · `gb_csl_bicrystal` **142/142** · unchanged `test_run_gb_theta_uma_ibb.sh` **158/158** · `v1-run --preflight` **RC=0**.
- Targeted mutations: **57/57** caught (`fv_mutate` 41 + `fy_mutate` 8 + `gb_mutate` 8, `traceback=0`).
- All GE/GB/FY/FV probes verified on `6463ae555`: `ge_containers` (**26/26**), `ge_state` (**27/27**), `ge_owners` (**18/18**), `gb_extra` (**14/14**), `fy_live` (11/11), `fy_eval` (5/5 JSON), `fy_paths` (20/20), `fy_judge` (20+5+1), `fv_live` (6/6 JSON), `fv_paths` (43/43), `fv_consumer` (31/31), `fv_judge` (12), `fv_fp` (10), `fv_fm` (14), `fv_shell` (35), `fm_joint.py.txt` **100% PASS**; `validate_canonical` ✅, `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check (V1 Standalone · `relax_uma_d3.py` Single File ONLY)

- **Q1 (Both mandatory GE P0s)**: Re-running `ge_containers`, `ge_state`, `ge_owners`, `gb_extra`, and FY/FV controls against `6463ae555`, are both GE P0s cleanly closed under the explicit container/pure-metadata allow-list with zero regression on positive controls?
- **Q2 (Unchanged files confirmation)**: Confirming `gb_theta_uma.py` (`b7230a7b…`), `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`), and `test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are byte-identical to GB/GE, do all self-checks and runner tests remain green?
- **Q3 (V1 standalone verdict)**: What is the verdict for **V1 standalone (1 GPU on `ibb`, `v1-run` + `v1-judge`) ONLY**: **GO / conditional GO / NO-GO**? *(Confirm `sweep`/`V3b`/watcher remain deferred.)*

*Constraints: Do NOT submit `ibb` jobs, do NOT run production UMA/DFT calculations, do NOT modify the repository, and do NOT write numerical `W`/`σ̄` values in prose. Reply concisely with: one-line V1-standalone verdict → P0–P3 findings in V1 scope (if any) → Q1–Q3 answers.*
