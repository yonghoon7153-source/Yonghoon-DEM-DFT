---
title: "FV 프롬프트 — DEM 요청문 03 θ V1 단독 (ibb GPU 1장 · Codex FS 수정 v6) 좁은 재확인 — V1 단독 GO 여부 (sweep·V3b·감시기 분리)"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: FV
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (V1 단독 NO-GO · 러너 완전 통과 · Python 2파일 P0 1 + P1 2 · codex_FV_reply_dem03_gb_theta_v1_r6_2026_12_13.md · 처분표 claude_FV_reconcile_dem03_gb_theta_v1_r6_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · UMA 검증 V1 단독 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FV_reply_dem03_gb_theta_v1_r6_2026_12_13.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **V1 단독 (ibb GPU 1장 · 수 분)** ONLY (FS Q2 러너 해제 완료 · 재승인 조건 2건 + P2 4건 전부 반영 · `sweep`/`V3b`/감시기는 계속 분리). 리뷰 중 생산 UMA/DFT/ibb 제출 금지.

---

**[DEM 03 θ · FS narrow re-check (FV)] V1 standalone (1 GPU on `ibb`) ONLY — Verification of both FS re-approval conditions (`P0-1` active-model parameter binding & `P1` `--json`/`--sealed` collision protection) plus all 4 P2 cleanups — GO / NO-GO for V1 standalone**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `7b6e3f5f8`** (`7b6e3f5f864df67711dd427a0e4f850b63f8bb1d` is the merged R5 code baseline across FR `09628a938`, FS `74502ec04`, and FQ `7b6e3f5f8`; prior FS review was against `20ebe864c` / `02ab9fd49`). Any commit strictly after `7b6e3f5f8` only adds the `FT`/`FU`/`FV` prompts and reconcile/handoff/index records.
- **Strictly V1 standalone ONLY**: `sweep`, 5-point fit, `V3b`, and `watch_gb_theta_uma_ibb.sh` remain intentionally deferred and out of scope for this V1 launch. Zero `ibb` or production UMA/DFT jobs have been submitted.
- **Exact files under review & SHA-256 (at `7b6e3f5f8`)**:
  - `tools/wad/relax_uma_d3.py` — `a4f799a04100007e00a5c05460a0bec529c4ee6910bfbd6463a780228377052f` *(modified in `74502ec04`)*
  - `tools/wad/gb_theta_uma.py` — `1c8853924bef7761283f562460c4a60ed04f58ead8fa20bec9811d4bf5069e23` *(modified in `74502ec04`)*
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `73ab9b9db29f78e588a8384e4235530083d5e4404fb3cd81cfb667d73e3eb8b1` *(modified in `74502ec04`)*
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `cca2e66be34ac1ae5d87c8cb4f4b523978b58c16b1b2c29adcb75f01a454ca87` *(modified in `74502ec04`)*
  - `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873` *(unchanged canonical V1 17-file source)*
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(unchanged)*
  - `tools/wad/gb_csl_bicrystal.py` — `0977c51d98bb7858d55d461d89786e0a14b5054ffbc809b0f96b1cf756841b5a` *(unchanged)*
  - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53` *(unchanged)*
- **Prior FS review & evidence archived at**: `kb/reviews/codex_FS_reply_dem03_gb_theta_v1_r5_2026_12_13.md` and `kb/reviews/codex_FS_evidence_2026_12_13/`.

## 1. FS Finding → Fix Mapping (Before `42981c50d` → After `7b6e3f5f8`)

| FS Finding | Code Fix at `7b6e3f5f8` (`74502ec04`) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (Re-approval Condition 1/2) · Checkpoint weights ↔ live calculator model parameter binding** (`relax_uma_d3.py`, `gb_theta_uma.py`) | Inside `torch.load` wrapper, immediately snapshots canonical structured model weight containers (`ema_state_dict`/`model_state_dict`/`state_dict`/`model` or pure tensor root dict — rejecting raw `bytes`, `tasks_config`, 0 loads, or any failed load) BEFORE caller returns, hashing sorted `(normalized_key, shape, dtype, sha256(bytes))` with documented `module.`/`_orig_mod.`/`model.` prefix rules. After `FAIRChemCalculator(...)` construction (right before eval #1), extracts live active parameters strictly from `calc` (`calc.predictor`/`calc.predict_unit`/`calc.model`, never pre-init `pu` or `metadata_blob`) and requires exact equality `checkpoint_weights_sha256 == active_model_weights_sha256` (`weights_match=True`, `weight_param_count>=1`, `failed_loads=0`, `successful_loads>=1`). `v1-judge` enforces the identical strict schema and rejects legacy weak seals. | `fs_independent`: `cold_B` `rc=0, calls=15, passed=True`; **`warm_A` `rc=0, passed=True` → `rc=2, calls=0, deserializations=0, seal_exists=False`**; `cold_A` `rc=0, calls=15, passed=False`.<br>`fs_load_extra` **verbatim (13/13)**: **`gate_admitted_wrong_predictor`: 8 bypasses → `[]` (0/8)**; both positive controls PASS, all 3 negative controls + all 8 bypasses (`cached_unit_no_load`, `unit_inner_failed`, `unit_inner_config_only`, `numeric_task_config`, `state_loaded_then_discarded`, `same_tensor_shape_stale_copy`, `side_payload_not_model`, `calculator_replaces_predictor`) **`rc=2, evals=0, sealed=False`**.<br>*(Legacy raw-bytes R3/R4 stubs in `fs_judge`/`fp_loader`/`fm_loader` are now intentionally refused by P0-1; structured `state_dict` test copies pass all legitimate controls and reject all negatives.)* |
| **P1 (Re-approval Condition 2/2) · `--json` vs `--sealed`/SHA/ref path collision** (`gb_theta_uma.py`) | Resolves (`os.path.realpath` + `os.path.samefile`) `--json` against `--sealed`, `.sha256` sidecar, `--dft_csv`, `--dft_result`, and canonical Stage-1 manifest/inputs BEFORE any stale-output unlink or write, refusing (`rc=2`) while leaving originals intact. | `fs_judge` (structured `state_dict` setup): **`output_alias_bad_sha` & `output_alias_good_sha`** → **`rc=2, input_exists=True, input_intact=True, seal_became_gate=False`** |
| **P2 · Parse-error stale `--json` & `"NaN"` reference area** (`gb_theta_uma.py`) | Catches `SystemExit` from `ap.parse_args()` on `v1-judge` to unlink non-colliding stale `--json` (preserving colliding originals); enforces finite positive numbers matching canonical manifest area for sealed & reference `area_A2` (and finite CSV numbers). | `fs_judge`: **`missing_sha_value`, `area_string_nan`, `area_nan`** + all 7 prior negative cases → **ALL `rc=2, old_gate_intact=False, pass_present=False`** |
| **P2 · V1 runner seal check before `RC=0` & sealed-dir preservation** (`run_gb_theta_uma_ibb.sbatch`, `test_run_gb_theta_uma_ibb.sh`) | Requires `out/v1_uma_energies.json` + matching 64-hex `.sha256` before recording `RC=0` (missing/bad seal overrides `rc=0` → `rc=4` + `STOPPED.txt`; `rc=6` records `STOPPED.txt`, never sealed); preserves already-sealed `$JOBDIR` without creating `STOPPED.txt` when refusing non-empty `RUN_DIR`. | `fs_shell` (repinned to new runner SHA `73ab9b9d…`, 16/16): **`main_rc0_no_seal`** → `rc=4, stop=True, done_zero=False`; **`main_rc6_no_seal`** → `rc=6, stop=True`; **`sealed_before_done_nonempty_RUN_DIR`** → `rc=2, stop=False, job_markers_unchanged=True`; all 13 prior controls preserved |

## 2. Local Verification Summary (at `7b6e3f5f8`, merged FR+FS+FQ)

- Selftests: `relax_uma_d3` **77/77** · `gb_theta_uma` **326/326** (positive 97 · negative 229) · `gb_csl_bicrystal` **142/142** · `test_run_gb_theta_uma_ibb.sh` **158/158**.
- AST & targeted mutations: `gb_theta_uma` **174/174 AST-valid**, **41/41** targeted V1/FJ/FM/FP/FS Python mutants RED (0 tracebacks on all 17 FP/FS mutants `m158`–`m174`); shell runner **32/32 RED** (`r01`–`r32`).
- Joint FR+FS coupling (`fm_joint.py.txt` verbatim on `7b6e3f5f8`): **100% PASS**; `validate_canonical` ✅, `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check (V1 Standalone ONLY)

- **Q1 (Both FS re-approval conditions)**: Re-running `fs_independent`, `fs_load_extra` (verbatim), and `fs_judge` (with structured `state_dict` setup) against `7b6e3f5f8`, are `P0-1` (checkpoint weights ↔ live calculator model parameters, producer + consumer) and `P1` (`--json` path collision protection) cleanly closed?
- **Q2 (P2 cleanups & runner)**: Re-running `fs_judge` (`missing_sha_value`, `area_string_nan`, `area_nan`) and `fs_shell` (with updated runner SHA `73ab9b9d…`), are all 4 FS P2 items closed with zero regression to Q2 runner checks?
- **Q3 (V1 standalone verdict)**: What is the verdict for **V1 standalone (1 GPU on `ibb`, `v1-run` + `v1-judge`) ONLY**: **GO / conditional GO / NO-GO**? *(Confirm `sweep`/`V3b`/watcher remain deferred.)*

*Constraints: Do NOT submit `ibb` jobs, do NOT run production UMA/DFT calculations, do NOT modify the repository, and do NOT write numerical `W`/`σ̄` values in prose. Reply concisely with: one-line V1-standalone verdict → P0–P3 findings in V1 scope (if any) → Q1–Q3 answers.*
