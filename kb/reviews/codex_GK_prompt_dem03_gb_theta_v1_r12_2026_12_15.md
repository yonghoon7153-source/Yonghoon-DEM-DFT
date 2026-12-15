---
title: "GK 프롬프트 — DEM 요청문 03 θ V1 단독 (ibb GPU 1장 · Codex GJ 수정 v12) 최종 좁은 재확인 — relax_uma_d3.py 1파일 _extra_state P0-1(유일 차단) + P2 2건 해소 V1 단독 GO 여부"
date: 2026-12-15
updated: 2026-12-15
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: GK
track: wad
channel: codex
kind: prompt
status: 발송 준비 끝 2026-12-15 (Codex 마지막 단일 재승인 — V1 단독 relax_uma_d3.py 1파일 한정 · gb_theta_uma/러너 무변경 · 코드 기준 a01e4a64d · 회신 오면 codex_GK_reply_dem03_gb_theta_v1_r12_2026_12_15.md 로 원문 보존)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · UMA 검증 V1 단독 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GK_reply_dem03_gb_theta_v1_r12_2026_12_15.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **V1 단독 (ibb GPU 1장 · 수 분) · `tools/wad/relax_uma_d3.py` 단일 파일 GJ P0-1(유일 잔여 차단) + 비차단 P2 2건 한정** ONLY (`GE P0-2` · `GH P0-1`/`P2` 기존 209건 전부 해제 완료 · `gb_theta_uma.py` `b7230a7b…` · `run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` · `test_run_gb_theta_uma_ibb.sh` `cca2e66b…` 전부 바이트 동일·무변경 · `sweep`/`V3b`/감시기 분리). 리뷰 중 생산 UMA/DFT/ibb 제출 금지.

---

**[DEM 03 θ · GJ narrow re-check (GK)] V1 standalone (1 GPU on `ibb`) ONLY — Single-file (`tools/wad/relax_uma_d3.py`) verification of the SOLE remaining GJ blocker (`P0-1`: prefix-alignment collision rejection + 1:1 `_extra_state` key-set & digest match with explicit `version_only` exception) plus BOTH non-blocking `P2` items (`P2-1` raw `ndarray` shape before `np.ascontiguousarray`; `P2-2` ignoring `_metadata` lookups in `_TrackedWeightsMixin`) — `gb_theta_uma.py` & shell runner UNCHANGED — GO / NO-GO for V1 standalone**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `a01e4a64d`** (`a01e4a64d9a744f3921c80a94af0684eae6d065b` modifies ONLY `tools/wad/relax_uma_d3.py` relative to `5eda83b84` / `105308532`; prior GJ review was against `105308532` / `8eefa098d`, where all 209 existing GH/GE/GB/FY cases had 0 false seals and only the `_extra_state` P0-1 bundle remained). Any commit strictly after `a01e4a64d` only adds this `GK` prompt and reconcile/handoff/index records.
- **Strictly V1 standalone — SINGLE FILE (`tools/wad/relax_uma_d3.py`) ONLY**: Only `tools/wad/relax_uma_d3.py` changed (`a01e4a64d`, +116/-16 lines including 4 new GJ selftests). `tools/wad/gb_theta_uma.py` (`b7230a7b…`), `tools/wad/run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`), and `tools/wad/test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are **100% byte-identical** to GB/GE/GH/GJ. `sweep`, 5-point fit, `V3b`, and `watch_gb_theta_uma_ibb.sh` remain deferred. Zero `ibb` or production UMA/DFT jobs have been submitted.
- **Exact files under review & SHA-256 (at `a01e4a64d`)**:
  - `tools/wad/relax_uma_d3.py` — `f78340899915846db2dfb9b7cfae779eb3ea7227bc017f02d305287412b6b907` *(modified in `a01e4a64d` — ONLY changed file)*
  - `tools/wad/gb_theta_uma.py` — `b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2` *(UNCHANGED — already cleared in GB/GE/GH/GJ)*
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `73ab9b9db29f78e588a8384e4235530083d5e4404fb3cd81cfb667d73e3eb8b1` *(UNCHANGED — already cleared in FV/FY/GB/GE/GH/GJ)*
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `cca2e66be34ac1ae5d87c8cb4f4b523978b58c16b1b2c29adcb75f01a454ca87` *(UNCHANGED)*
  - `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873` *(unchanged canonical V1 17-file source)*
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(unchanged)*
  - `tools/wad/gb_csl_bicrystal.py` — `0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a` *(unchanged)*
  - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53` *(unchanged)*
- **Prior GJ review & evidence archived at**: `kb/reviews/codex_GJ_reply_dem03_gb_theta_v1_r11_2026_12_14.md` and `kb/reviews/codex_GJ_evidence_2026_12_14/`.

## 1. GJ Finding → Fix Mapping (Before `5eda83b84` → After `a01e4a64d`)

| GJ Finding | Code Fix at `a01e4a64d` (`a01e4a64d` · `relax_uma_d3.py` ONLY) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (SOLE Mandatory Blocker) · Prefix-alignment collision rejection + 1:1 pure `_extra_state` key-set & digest match with explicit `version_only` exception** (`relax_uma_d3.py`) | Matches and hardens the guard validated in `gj_guard.py`: (1) helper `_is_version_only_extra` tags pure `{"version": <exact int>}` plain-dict `_extra_state` entries with `"version_only:" + digest`; (2) `_align_pure_extra_meta` detects any key collision after stripping `model.` and returns `None` regardless of dict key order; (3) `_match_weights_binding` fails closed if `c_pe is None or a_pe is None`, strips unmatched `version_only:` entries from `c_pe` only, enforces exact equality `c_pe_eff == a_pe` (rejecting collisions in either order, renamed keys, live-only extra state, version mismatches, and unverified buffer conversions), includes `pure_extra` in `distinct_contents` ambiguity checks, and enforces `version_only`-only `pure_extra` on `single_weights_attr`. | **ZERO false seals across all 256 cases (209 existing + 47 GJ)**:<br>• `gj_lock.py` (24): `normal_none`, `flat_none`, `meta_model_none` PASS; **`collision_*`, `reverse_*`, `renamed_*`, `meta_only_*`, `no_read_*`** (15/15) → **ALL `rc=2, calls=0, sealed=False`**<br>• `gj_meta.py` (15): `base_none` PASS, `base_mismatch` `calls=0`, `base_late` `sealed=False`; **`innerfirst_*`, `outerfirst_*`, `renamed_*`, `bufferalias_*`** (12/12) → **ALL `rc=2, calls=0, sealed=False`** |
| **P2-1 (Non-blocking · Closed) · Preserve raw `ndarray` shape before `np.ascontiguousarray`** (`relax_uma_d3.py`) | Captures `shape = tuple(int(d) for d in obj.shape)` BEFORE `np.ascontiguousarray(obj)` in `_tensor_spec`, keeping `()` and `(1,)` distinct in both flat root and envelope checkpoints. | `gj_arrays.py` (8): **`flat/envelope_scalar2scalar` & `vector2vector`** PASS (`rc=0, sealed=True, passed=False`); **`flat/envelope_scalar2vector` & `vector2scalar`** → **ALL `rc=2, calls=0, sealed=False`** |
| **P2-2 (Non-blocking · Closed) · Exclude `_metadata` & `version_only` lookups from weight reads** (`relax_uma_d3.py`) | `_TrackedWeightsMixin` (`__getitem__`, `get`, `pop`, `popitem`, `setdefault`) does not add `_snap_name` to `_inner_reads` when `key == "_metadata"` or `_is_version_only_extra(key, val)`. | `gj_lock.py`: **`meta_only_{none,mismatch,late}`** → **ALL `rc=2, calls=0, sealed=False`** (`meta_model_none` PASS).<br>`gh_read.py`: **`meta_peek_none`** → **PASS**, `meta_peek_mismatch` → **`rc=2, calls=0, sealed=False`** |

## 2. Local Verification Summary (at `a01e4a64d`)

- Selftests: `relax_uma_d3` **187/187** (+4 GJ tests) · unchanged `gb_theta_uma` **355/355** · `gb_csl_bicrystal` **142/142** · unchanged `test_run_gb_theta_uma_ibb.sh` **158/158** · `v1-run --preflight` **RC=0**.
- Targeted mutations: **57/57** caught (`fv_mutate` 41 + `fy_mutate` 8 + `gb_mutate` 8, `traceback=0`).
- All 12 GJ/GH/GE/GB/FY probes + `fm_joint.py.txt` verified on `a01e4a64d`: **256/256 cases with 0 false seals** (`gj_lock` 24, `gj_meta` 15, `gj_arrays` 8, `gh_read` 42, `gh_meta` 33, `gh_target` 24, `gh_attr` 14, `ge_containers` 26, `ge_state` 27, `ge_owners` 18, `gb_extra` 14, `fy_live` 11; `fm_joint` 100% PASS); `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check (V1 Standalone · `relax_uma_d3.py` Single File ONLY)

- **Q1 (Sole GJ P0-1 + P2-1/P2-2)**: Re-running `gj_lock`, `gj_meta`, `gj_arrays`, and the 209 existing GH/GE/GB/FY controls against `a01e4a64d`, are GJ P0-1 and both P2 items cleanly closed with 0 false seals and zero regression on positive controls?
- **Q2 (Unchanged files confirmation)**: Confirming `gb_theta_uma.py` (`b7230a7b…`), `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`), and `test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are byte-identical to GB/GE/GH/GJ, do all self-checks and runner tests remain green?
- **Q3 (V1 standalone verdict)**: What is the verdict for **V1 standalone (1 GPU on `ibb`, `v1-run` + `v1-judge`) ONLY**: **GO / conditional GO / NO-GO**? *(Confirm `sweep`/`V3b`/watcher remain deferred.)*

*Constraints: Do NOT submit `ibb` jobs, do NOT run production UMA/DFT calculations, do NOT modify the repository, and do NOT write numerical `W`/`σ̄` values in prose. Reply concisely with: one-line V1-standalone verdict → P0–P3 findings in V1 scope (if any) → Q1–Q3 answers.*
