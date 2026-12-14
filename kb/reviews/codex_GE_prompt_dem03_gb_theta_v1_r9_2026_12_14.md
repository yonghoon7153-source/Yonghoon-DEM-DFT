---
title: "GE 프롬프트 — DEM 요청문 03 θ V1 단독 (ibb GPU 1장 · Codex GB 수정 v9) 좁은 재확인 — relax_uma_d3.py 1파일 P0 2건 한정 V1 단독 GO 여부 (gb_theta_uma·러너 무변경)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: GE
track: wad
channel: codex
kind: prompt
status: 발송 준비 끝 2026-12-14 (Codex 병렬 재승인 — V1 단독 relax_uma_d3.py 1파일 한정 · gb_theta_uma/러너 무변경 · 코드 기준 18b9808a2 · 회신 오면 codex_GE_reply_dem03_gb_theta_v1_r9_2026_12_14.md 로 원문 보존)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · UMA 검증 V1 단독 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GE_reply_dem03_gb_theta_v1_r9_2026_12_14.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **V1 단독 (ibb GPU 1장 · 수 분) · `tools/wad/relax_uma_d3.py` 단일 파일 P0 2건 한정** ONLY (`gb_theta_uma.py` `b7230a7b…` · `run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` · `test_run_gb_theta_uma_ibb.sh` `cca2e66b…` 전부 바이트 동일·무변경 · `sweep`/`V3b`/감시기 분리). 리뷰 중 생산 UMA/DFT/ibb 제출 금지.

---

**[DEM 03 θ · GB narrow re-check (GE)] V1 standalone (1 GPU on `ibb`) ONLY — Single-file (`tools/wad/relax_uma_d3.py`) verification of both mandatory GB P0s (`P0-1` raw container tracking & `_extra_state` support / no EMA fallback; `P0-2` full `predictor`/`predict_unit`/`calc.model` owner & strict declared-attr binding) — `gb_theta_uma.py` & shell runner UNCHANGED — GO / NO-GO for V1 standalone**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `18b9808a2`** (`18b9808a245eb7503c93fb106dec9be831e666b6` is the merged R8 code baseline across GB `f875bba3d`, GA `947225e97`, and FZ `18b9808a2`; prior GB review was against `9b17c9c30` / `169a0a2b6`). Any commit strictly after `18b9808a2` only adds the `GC`/`GD`/`GE` prompts and reconcile/handoff/index records.
- **Strictly V1 standalone — SINGLE FILE (`tools/wad/relax_uma_d3.py`) ONLY**: Only `tools/wad/relax_uma_d3.py` changed (`f875bba3d`). `tools/wad/gb_theta_uma.py` (`b7230a7b…`, where FY P1/P2 were already cleared in GB), `tools/wad/run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`), and `tools/wad/test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are **100% byte-identical** to GB. `sweep`, 5-point fit, `V3b`, and `watch_gb_theta_uma_ibb.sh` remain deferred. Zero `ibb` or production UMA/DFT jobs have been submitted.
- **GB P3 wording correction acknowledged**: Archived `fy_eval.py` (at `intermittent_control` missing `'passed'` after seal refusal) and `fv_live.py:132` (expecting pre-fix mis-approval) exit non-zero AFTER writing their JSON outputs; refusals are verified directly via JSON `rc=2`, `calls`, and `sealed=False` (not via archived script exit code 0).
- **Exact files under review & SHA-256 (at `18b9808a2`)**:
  - `tools/wad/relax_uma_d3.py` — `09974c90575b022c6182877ab1a55ad22b17ffab00866150c0d3d22d35768524` *(modified in `f875bba3d` — ONLY changed file)*
  - `tools/wad/gb_theta_uma.py` — `b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2` *(UNCHANGED — already cleared in GB)*
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `73ab9b9db29f78e588a8384e4235530083d5e4404fb3cd81cfb667d73e3eb8b1` *(UNCHANGED — already cleared in FV/FY/GB)*
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `cca2e66be34ac1ae5d87c8cb4f4b523978b58c16b1b2c29adcb75f01a454ca87` *(UNCHANGED)*
  - `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873` *(unchanged canonical V1 17-file source)*
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(unchanged)*
  - `tools/wad/gb_csl_bicrystal.py` — `0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a` *(unchanged)*
  - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53` *(unchanged)*
- **Prior GB review & evidence archived at**: `kb/reviews/codex_GB_reply_dem03_gb_theta_v1_r8_2026_12_14.md` and `kb/reviews/codex_GB_evidence_2026_12_14/`.

## 1. GB Finding → Fix Mapping (Before `5d5d459ee` → After `18b9808a2`)

| GB Finding | Code Fix at `18b9808a2` (`f875bba3d` · `relax_uma_d3.py` ONLY) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (Mandatory) · Raw container tracking, `_extra_state` support & raw tensor key harvesting (no EMA fallback)** (`relax_uma_d3.py`) | (1) Inspects all populated candidate weight containers BEFORE snapshot filtering, wrapping `dict`/`OrderedDict` payloads in `_TrackedCkptDict`/`_TrackedCkptOrderedDict` whenever `>= 2` raw containers exist OR any container failed parsing (`unparsed_containers`); accessing an unparseable container immediately fails closed (never falling back to `ema_state_dict`). (2) Explicitly supports PyTorch `_metadata`, root `_extra_state`, and nested `.*._extra_state` on both checkpoint and live `model.state_dict()` while still rejecting arbitrary non-tensor dicts & key collisions. (3) Harvests ALL normalized tensor keys across ALL raw checkpoint containers into `all_ckpt_norm_keys` (`forbidden_extra_keys`). | `gb_extra.py` verbatim: **`rich_none`** `ema_state_dict` 1 key `extra=['norm.running_mean','runtime_buf']` → **`rc=0, calls=15, sealed=True, passed=False`, `state_dict->module.state_dict:...` (2 keys), `extra=['runtime_buf']`**; **`rich_mismatch`** `rc=0, calls=15, sealed=True, passed=True` → **`rc=2, calls=0, sealed=False`** (`dual_none` PASS, `dual_mismatch` `rc=2, calls=0`) |
| **P0-2 (Mandatory) · Full `predictor`/`predict_unit`/`calc.model` owner discovery & strict declared-attr error check** (`relax_uma_d3.py`) | (1) `_has_declared_attr` / `_lookup_attr_strict` (`inspect.getattr_static`) distinguishes absent attributes from statically declared attributes/properties raising ANY exception (including `AttributeError`), failing closed with zero fallback to saved `state_dict`. (2) Inspects ALL 6 explicit model slots (`predictor.{model,module}`, `predict_unit.{model,module}`, `calc.{model,module}`), deduplicating by object identity: `>1` distinct models fails closed; `==1` unique model inspects ONLY that live model; `==0` models + `0` errors falls back only when unambiguous. (3) Binds `observed_slots` & `holder_objs` identically across pre-eval and pre-seal. | `gb_extra.py` verbatim: `alias_none`, `unit_none`, **`legacy_none` (now via `predict_unit.model` `module.state_dict`)** → **`rc=0, calls=15, sealed=True, passed=False`**; **`legacy_mismatch`, `split_none`, `split_mismatch`, `prop_none`, `prop_mismatch`** (plus `alias_mismatch`, `unit_mismatch`) → **ALL `rc=2, calls=0, sealed=False`** |

## 2. Local Verification Summary (at `18b9808a2`, merged GB+GA+FZ)

- Selftests: `relax_uma_d3` **133/133** (+21 GB tests) · unchanged `gb_theta_uma` **355/355** · `gb_csl_bicrystal` **142/142** · unchanged `test_run_gb_theta_uma_ibb.sh` **158/158** · `v1-run --preflight` **RC=0**.
- AST & targeted mutations: **190/190 AST-valid**, **57/57** caught (`fv_mutate` 41 + `fy_mutate` 8 + `gb_mutate` 8, `traceback=0`).
- All GB/FY/FV probes verified on `18b9808a2`: `gb_extra` (**14/14**), `fy_live` (11/11), `fy_eval` (5/5 JSON), `fy_paths` (20/20), `fy_judge` (20+5+1), `fv_live` (6/6 JSON), `fv_paths` (43/43, 0 damaged), `fv_consumer` (1+30), `fv_judge` (12), `fv_fp` (10), `fv_fm` (14), `fv_shell` (35), `fm_joint.py.txt` **100% PASS**; `validate_canonical` ✅, `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check (V1 Standalone · `relax_uma_d3.py` Single File ONLY)

- **Q1 (Both mandatory GB P0s)**: Re-running `gb_extra` (`rich_mismatch`, `legacy_mismatch`, `split_mismatch`, `prop_mismatch` + positive controls `rich_none`, `legacy_none`, `alias_none`, `unit_none`, `dual_none`) and FY/FV controls against `18b9808a2`, are both GB P0s cleanly closed with zero regression?
- **Q2 (Unchanged files confirmation)**: Confirming `gb_theta_uma.py` (`b7230a7b…`), `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`), and `test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are byte-identical to GB, do all self-checks and runner tests remain green?
- **Q3 (V1 standalone verdict)**: What is the verdict for **V1 standalone (1 GPU on `ibb`, `v1-run` + `v1-judge`) ONLY**: **GO / conditional GO / NO-GO**? *(Confirm `sweep`/`V3b`/watcher remain deferred.)*

*Constraints: Do NOT submit `ibb` jobs, do NOT run production UMA/DFT calculations, do NOT modify the repository, and do NOT write numerical `W`/`σ̄` values in prose. Reply concisely with: one-line V1-standalone verdict → P0–P3 findings in V1 scope (if any) → Q1–Q3 answers.*
