---
title: "FY 프롬프트 — DEM 요청문 03 θ V1 단독 (ibb GPU 1장 · Codex FV 수정 v7) 좁은 재확인 — Python 2파일 한정 V1 단독 GO 여부 (러너 무변경·기승인 · sweep/V3b 분리)"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: FY
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-14 (V1 단독 NO-GO · 러너 Q2 통과 · 재승인 필수조건 P0 2건만 · codex_FY_reply_dem03_gb_theta_v1_r7_2026_12_13.md · 처분표 claude_FY_reconcile_dem03_gb_theta_v1_r7_2026_12_14.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · UMA 검증 V1 단독 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FY_reply_dem03_gb_theta_v1_r7_2026_12_13.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **V1 단독 (ibb GPU 1장 · 수 분) · Python 2파일(`relax_uma_d3.py`, `gb_theta_uma.py`) 한정** ONLY (`run_gb_theta_uma_ibb.sbatch` `73ab9b9d…` 는 FV 에서 완전 통과·무변경 — 러너 재심 불필요 · `sweep`/`V3b`/감시기는 계속 분리). 리뷰 중 생산 UMA/DFT/ibb 제출 금지.

---

**[DEM 03 θ · FV narrow re-check (FY)] V1 standalone (1 GPU on `ibb`) ONLY — Python 2-file verification of FV `P0-1`, `P1-1`, `P1-2`, and `P2` (shell runner `73ab9b9d…` UNCHANGED & already cleared in FV) — GO / NO-GO for V1 standalone**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `b20cbf1c7`** (`b20cbf1c7e6a5eec48d4ecb2f7fd8b5843752b2b` is the merged R6 code baseline across FV `a85874935`, FU `9a89eab22`, and FT `b20cbf1c7`; prior FV review was against `7b6e3f5f8` / `cb9ee792e`). Any commit strictly after `b20cbf1c7` only adds the `FW`/`FX`/`FY` prompts and reconcile/handoff/index records.
- **Strictly V1 standalone — Python 2 files ONLY**: Only `tools/wad/relax_uma_d3.py` and `tools/wad/gb_theta_uma.py` changed (`a85874935`). `tools/wad/run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`) and `tools/wad/test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are **byte-identical** to FV (where 16+35 runner checks & 32/32 shell mutants already passed with 0 blocking defects — no need to reopen runner review). `sweep`, 5-point fit, `V3b`, and `watch_gb_theta_uma_ibb.sh` remain intentionally deferred. Zero `ibb` or production UMA/DFT jobs have been submitted.
- **Exact files under review & SHA-256 (at `b20cbf1c7`)**:
  - `tools/wad/relax_uma_d3.py` — `8e709dd0e6657d14f358b10bf4436118718ce414e55d0581c323dd725d721a81` *(modified in `a85874935`)*
  - `tools/wad/gb_theta_uma.py` — `66fc1e972e4d6e6c74db037f4a2d2b97f72a43109d7bd7623c37d94c8597b3f6` *(modified in `a85874935`)*
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `73ab9b9db29f78e588a8384e4235530083d5e4404fb3cd81cfb667d73e3eb8b1` *(UNCHANGED — already cleared in FV)*
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `cca2e66be34ac1ae5d87c8cb4f4b523978b58c16b1b2c29adcb75f01a454ca87` *(UNCHANGED)*
  - `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873` *(unchanged canonical V1 17-file source)*
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(unchanged)*
  - `tools/wad/gb_csl_bicrystal.py` — `0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a` *(unchanged)*
  - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53` *(unchanged)*
- **Prior FV review & evidence archived at**: `kb/reviews/codex_FV_reply_dem03_gb_theta_v1_r6_2026_12_13.md` and `kb/reviews/codex_FV_evidence_2026_12_13/`.

## 1. FV Finding → Fix Mapping (Before `d98811057` → After `b20cbf1c7`)

| FV Finding | Code Fix at `b20cbf1c7` (`a85874935`) | Archived Probe Before → After |
|---|---|---|
| **P0-1 · Full `state_dict`/buffer binding & pre-seal active-model re-verification** (`relax_uma_d3.py`, `gb_theta_uma.py`) | Removes `_match_subset_params()` and the `named_parameters()` subset fallback completely. After prefix normalization (`module.`, `_orig_mod.`, optional uniform `model.`), verifies **100% of checkpoint tensor keys** (including aliased parameters and registered buffers) against live `state_dict()`, rejecting any common-key mismatch or missing checkpoint key at 0 evaluations. Explicitly allows & records live-only runtime extra buffers (`+live_runtime_buffers`) ONLY when proven disjoint from `named_parameters` (recording `checkpoint_weight_key_count`, `missing_checkpoint_key_count=0`, sorted unique `extra_live_buffer_keys`). Preserves `single_param(<k0>)` strictly for 1-tensor checkpoints. Re-verifies full live weights via `verify_calc_active_weights()` **immediately before `_seal()`**, recording `pre_eval_*` and `pre_seal_*` proofs; `v1-judge` rejects legacy subset seals and missing pre-eval/pre-seal proofs. | `fv_live.py` (writes full JSON before old-bug assert on line 132): `all_parameters_control` & `buffer_control` **`rc=0, calls=15, sealed=True, mismatch_seen=False, passed=False`** (`buffer_control` `weight_param_count`: 1 → **2** full verification); **`distinct_stale_parameter`, `aliased_parameter`, `stale_buffer`** → **ALL `rc=2, calls=0, sealed=False`**; **`lazy_parameter_change`** → **`rc=2, calls=15, sealed=False` (blocked before seal)** |
| **P1-1 · Exclusive unique temp file & lexical + realpath `.sha256` protection** (`gb_theta_uma.py`) | Replaces fixed `<out>.tmp` in `_dump()` and `_seal()` with `_atomic_write_text()` using `tempfile.mkstemp(..., dir=parent_dir)` (`O_CREAT|O_EXCL`) + `os.replace()`, cleaning up only our own temp file on error. Expands protected paths via `_expand_path_chain()` (lexical, normalized, symlink hops, `realpath`) so BOTH lexical and resolved `.sha256` sidecars (plus all `--dft_csv`, `--dft_result`, `--v1_src` inputs) are protected. | `fv_paths.py` verbatim (**43/43 cases, `original_changes=[]`** vs 17 damaged before): all 14 `tmp_{symlink,hardlink}_*` → **`rc=0, changed_or_lost=[]`**; `tmp_exact_sealed` → **`rc=0, seal_copy_exists=True, gate_pass=True`**; `symlink_input_real_sidecar_as_output` → **`rc=2, changed_or_lost=[]`** |
| **P1-2 · `allow_abbrev=False`, duplicate option rejection & unified normal/error CLI parsing** (`gb_theta_uma.py`, `relax_uma_d3.py`) | Sets `allow_abbrev=False` on `ArgumentParser`, enforces `_OnceAction` on all 16 single-value path/digest CLI options (keeping `--device`/`--calc` overridable for untouched runner tests), and shares `_parser_opt_sets(ap)` + `_scan_cli_opts()` + `_cleanup_v1_judge_on_cli_error()` across normal & error paths, refusing deletion on any unknown/abbreviated/ambiguous/duplicate/colliding option. | `fv_paths.py` verbatim: `valid_abbreviations`, `abbr_seal_parse_error`, `abbr_json_parse_error`, `duplicate_sealed`, `guard_parse_error_collision` → **ALL `rc=2, changed_or_lost=[]`**; `guard_parse_error_stale` → **`rc=2, gate_exists=False, old_pass_intact=False`**; all 21 `guard_{direct,symlink,hardlink}_*` → **`rc=2, changed_or_lost=[]`** |
| **P2 · Allowed `weight_transform` whitelist & transform-to-count invariants** (`relax_uma_d3.py`, `gb_theta_uma.py`) | `validate_weight_transform_evidence()` enforces whitelisted snapshot names, targets, rules, `missing_checkpoint_key_count == 0`, `single_param` ↔ `weight_param_count == 1 == checkpoint_weight_key_count` & `extra_live_buffer_keys == []`, and `+live_runtime_buffers` only on `module.state_dict` with non-empty sorted unique keys. | `fv_consumer.py` verbatim: `baseline` **`rc=0, passed=True`**; **30/30 refusals** (including `diagnostic_unknown_transform` & `diagnostic_single_count_two` → **`rc=2, gate=False, passed=False`**) |

## 2. Local Verification Summary (at `b20cbf1c7`, merged FV+FU+FT)

- Selftests: `relax_uma_d3` **93/93** · `gb_theta_uma` **344/344** (positive 100 · negative 244) · `gb_csl_bicrystal` **142/142** · untouched `test_run_gb_theta_uma_ibb.sh` **158/158**.
- AST & targeted mutations: `fv_mutate.py` **182/182 AST-valid**, **41/41** selected Python mutants RED (`traceback=0`), plus **8/8** new FV mutants (`m175`–`m182`) caught.
- All FV probes verified on `b20cbf1c7`: `fv_live`, `fv_paths` (43/43, 0 damaged), `fv_consumer` (1+30/30), `fv_judge` (12/12), `fv_fp` (10/10), `fv_fm` (13+15+17), `fv_shell` (35/35); combined FV+FU `fm_joint.py.txt` **100% PASS**; `validate_canonical` ✅, `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check (V1 Standalone · Python 2 Files ONLY)

- **Q1 (`P0-1`, `P1-1`, `P1-2`, `P2` closure)**: Re-running `fv_live`, `fv_paths`, `fv_consumer`, `fv_judge`, `fv_fp`, and `fv_fm` against `b20cbf1c7`, are all 4 FV Python findings cleanly closed with zero regression to positive controls (`all_parameters_control`, `buffer_control`, `tmp_exact_sealed`)?
- **Q2 (Unchanged runner confirmation)**: Confirming `run_gb_theta_uma_ibb.sbatch` (`73ab9b9d…`) and `test_run_gb_theta_uma_ibb.sh` (`cca2e66b…`) are byte-identical to FV (no runner reopen required), does `test_run_gb_theta_uma_ibb.sh` remain green against the updated Python files?
- **Q3 (V1 standalone verdict)**: What is the verdict for **V1 standalone (1 GPU on `ibb`, `v1-run` + `v1-judge`) ONLY**: **GO / conditional GO / NO-GO**? *(Confirm `sweep`/`V3b`/watcher remain deferred.)*

*Constraints: Do NOT submit `ibb` jobs, do NOT run production UMA/DFT calculations, do NOT modify the repository, and do NOT write numerical `W`/`σ̄` values in prose. Reply concisely with: one-line V1-standalone verdict → P0–P3 findings in V1 scope (if any) → Q1–Q3 answers.*
