---
title: "FM 프롬프트 — DEM 요청문 03 θ 개정 2·3 도구 · 실행기 · 감시기 (Codex FJ NO-GO 수정 v3) 좁은 재확인 — V1 단독 GO 및 전체 sweep·V3b·감시 GO 여부"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: FM
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (V1 단독 조건부 GO · 전체 NO-GO · P0 2 · P1 4 · P2 3 · P3 1 · codex_FM_reply_dem03_gb_theta_amend2_tools_r3_2026_12_13.md · 처분표 claude_FM_reconcile_dem03_gb_theta_amend2_tools_r3_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · CSL 쌍결정 · 두 입계 평균 · UMA 훑기 · V1/V3/V3b · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FM_reply_dem03_gb_theta_amend2_tools_r3_2026_12_13.md` 로 원문 보존.
> ⚠ θ 생산 UMA/DFT/ibb 제출 0건 (리뷰 중 생산 계산·클러스터 제출 금지).

---

**[DEM 03 θ amend 2·3 · FJ narrow re-check (FM)] Verification of FJ NO-GO fixes on merged FI+FJ tree — Split verdict for (a) V1 standalone GO (1 GPU) and (b) full `sweep` + `V3b` + watcher GO**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `290ed5d8e`** (`290ed5d8e` is the merged R2 code baseline containing both FI `b0e9377cf` and FJ `290ed5d8e`; prior FJ review was against `07ba98dae` / `c82d967d3`). Any commit strictly after `290ed5d8e` only cleans up WIP patch files and adds the `FK`/`FL`/`FM` review prompts and reconcile/handoff/index notes.
- **Zero production runs**: No V1, sweep, V3, V3b, or ibb θ jobs have been submitted.
- **Exact files under review & SHA-256 (at `290ed5d8e`)**:
  - `tools/wad/gb_csl_bicrystal.py` — `19eb63ae95acc2abb8ba7b38ca5c992c2151b8daa0bf84879f3d76c7aa39cc11`
  - `tools/wad/gb_theta_uma.py` — `d431bbdfb88ddaadaa7a9c1ee48fea1c9b4d59e383ae3618c5e4a475767a9c6d`
  - `tools/wad/relax_uma_d3.py` — `d16e6918ce3e8769a6512a2825889eba8838f50f8c9f83b0fe67215d2412faa2`
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `c566fa7709fb307235c10144935c563b9e7b815d5333bcadc7f161798227db15`
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `574a039ff912604489198b68124760d80775e66ceba94e552ca397b56cec8e88`
  - `tools/wad/watch_gb_theta_uma_ibb.sh` — `13e720e227f8fcee7d59f5b69626586d9cba59d29fcb20a185d6fc9868c8b758`
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `bb4877e2bc57737c064e492ae6e4c1935963c4f89c5c4fa3376e8d137b4cf938` *(appended `FJ_V3b_SCF_R1_정합` aligning card with stop-and-escalate SCF R1 policy)*
  - *(Shared FI dependencies cross-tested together at `290ed5d8e`)*:
    - `tools/wad/gb_rigid_separation.py` — `fe0321b57a951aeeb4a0274835e0576fb5dd883341b07ee30557377de19711dc`
    - `tools/wad/run_gb_relax_ibb.sbatch` — `6d2a1ab883493ab21a4bb43ebde80a5f2022909d444b8bc699f14802792e303b`
    - `tools/lib/qe_gpu_runtime.sh` — `de3a046e8955…` *(pinned as `V3B_RUNTIME_SHA256`)*
  - *(Canonical V1 Stage-1 input seal)*: `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873`
- **Prior FJ review & evidence archived at**: `kb/reviews/codex_FJ_reply_dem03_gb_theta_amend2_tools_r2_2026_12_11.md` and `kb/reviews/codex_FJ_evidence_2026_12_11/` (`fj_v1_probes`, `fj_fresh_planes`, `fj_sweep_probes`, `fj_coupling`, `fj_operations`).

## 1. FJ Finding → Fix Mapping (Before vs. After on All 5 FJ Probe Scripts)

| FJ Finding | Scope | Code / Card Fix at `290ed5d8e` | Archived Probe Before (`07ba98dae`) → After (`290ed5d8e`) |
|---|---|---|---|
| **P0-1 · V1 unused cache decoy checkpoint** (`gb_theta_uma.py`, `relax_uma_d3.py`) | **V1** | `make_calc_bound` requires explicit verified checkpoint path consumed by the loader (`source == 'loaded_calc'`, path matches loaded calculator, SHA-256 computed on the actual loaded file). Refuses before the first evaluation if the loader does not expose its loaded checkpoint path (never falls back to scanning cache files). | `fj_v1_probes`: `no_path_plus_single_decoy` ran 15 evals & sealed decoy (`rc=0`) → **blocked `rc=2` with 0 evals, no seal written** |
| **P0-2 · Real `build` → `sweep --preflight` 5/5 planes failed (`dipole_ok` float)** (`gb_csl_bicrystal.py`, `gb_theta_uma.py`) | **All** | Explicit native Python `bool(...)` casts + `_json_default` serializer across `gb_csl_bicrystal.py` (`dipole_ok`, `stoich_ok`, `ps4_ok`, `separable_delta0`, `separable_delta_max`, `bijective`, `grain_ok`, `csl_check`, `equal_gb`, `eq4_record`). Added real `build --plane 210` → `sweep --preflight` end-to-end regression tests. | `fj_fresh_planes`: 5/5 planes failed (`preflight_rc=2`, `refused_dipole_boolean=true`) → **5/5 planes PASS verbatim (`preflight_rc=0`, `refused_dipole_boolean=false`)** |
| **P0-3 · V3b accepts failed runner (`RC=17`) & post-run tampered output** (`gb_theta_uma.py`) | **V3b** | `v3b_judge` preserves R1 SCF `CannotJudge` (exit 3) escalation while requiring NO `STOPPED.txt`, `done.txt == RC=0`, and all 3 valid `<tag>.receipt` files (`STEP`, `RC=0`, `IN_SHA256`, `OUT_SHA256`, `PP_SHA256`, `RUNTIME_SHA256`) matching current disk files and canonical `V3B_RUNTIME_SHA256` before emitting any verdict. | `fj_coupling`: failed runner (`RC=17`, `STOPPED.txt`, 2/3 receipts) & post-run energy edit passed `rc=0` → **both refused (`rc=2`)** |
| **P1-4 · V1 `--v1_src` override & per-point `in_sha256` mismatch** (`gb_theta_uma.py`) | **V1** | `stage1_ref_shas` enforces pinned canonical Stage-1 `manifest.json` and `SHA256SUMS` SHA-256 regardless of `--v1_src`; `v1_judge` checks every single row's `in_sha256` against canonical pins. | `fj_v1_probes`: shifted `--v1_src` & contradictory row SHA passed (`rc=0`) → **both refused (`rc=2`)** |
| **P1-5 · Resume cache foreign `rigid.jsonl` / relax pair transplant** (`gb_theta_uma.py`) | **sweep** | Every `rigid.jsonl` row records and verifies exact `exec_fingerprint` + `calc_fingerprint`, allowed candidate `cid`, allowed `GAPS` `delta_A`, valid value/skip format, and unique `(cid, delta_A)`. `relax_job` binds `raw_result.json` + `relaxed.extxyz` to `job`, `init_structure_sha256`, fingerprints, and `init.json` SHA-256s; `_exec_fingerprint` includes `fairchem.core`/`torch`/`cuda`/`device`. | `fj_sweep_probes`: off-grid/foreign `rigid.jsonl` & foreign `(raw_result, relaxed.extxyz)` reused → **all refused** |
| **P1-6 · Missing candidates, forged `separable`, unknown V3b `kind`** (`gb_theta_uma.py`) | **sweep/V3b** | `load_candidates` re-verifies `separable_delta0`/`separable_delta_max` from geometry (`B.assemble` + `B.gb_gap_pair`), rejects non-zero `t_z`, and cross-checks all 5 registered planes against pinned canonical `counts.csv` + `counts_candidates.csv`. `v3b_states` whitelists `ALLOWED_STATE_KINDS` and checks thick-probe linkage. | `fj_operations` & `fj_coupling`: dropped 1/12 candidate, forged `separable_delta0`, unknown `kind='이완?'` → **all refused** |
| **P1-7 · V3b `PSEUDO_SHA256` missing from input seal** (`gb_theta_uma.py`) | **V3b** | Pinned canonical 4-UPF `V3B_PSEUDO_SHA256` (`Cl`, `Li`, `P`, `S`); `v3b-prepare` seals `PSEUDO_SHA256` inside `SHA256SUMS` and manifest; verified in `v3b_r0` and `v3b_judge`. | `fj_coupling`: replacing all 4 PPs + `PSEUDO_SHA256` passed → **refused** |
| **P1-8 · Watcher shows held thick cell as main cell** (`watch_gb_theta_uma_ibb.sh`) | **watcher** | Added `parse_sweep_gb` reading per-boundary `v3_ready`/`main_cell`/`thick_promotion_blocked` from verified sealed `sweep_<plane>.json` (zero numeric leakage); prints `보류` whenever held/unready. | `fj_operations`: `held_thick_reported_as_main=true` → **`false`** (`held_thick_reported_as_hold=true`) |
| **P2-9 / P2-10 / P2-11 / P3 · Ops, stale export, card SCF R1, dual tau table** | **V1/All** | ① `RUN_DIR==JOBDIR` preserves both `done.txt` and `STOPPED.txt` (`rc=2`, mutant `r22`); ② stale `*_main_{bound,open}.{json,xyz,vasp}` removed when boundary flips to held + `handoff_files_sha256` sealed; ③ card `FJ_V3b_SCF_R1_정합` aligns card & docstring to SCF R1 stop-and-escalate; ④ `_parse_qe_tau_blocks` separates `alat` and `cryst` tables without double-counting while still rejecting tampering in either. | `fj_operations`/`fj_sweep`/`fj_coupling`: all 4 items verified fixed |

## 2. Local Cross-Suite Verification Summary (at `290ed5d8e`, merged FI + FJ)

- `gb_csl_bicrystal.py --selftest`: **142/142** (targeted FJ mutants **3/3 RED**) · `gb_theta_uma.py --selftest`: **266/266** (25/25 targeted FJ+anchor mutants RED, all 140 AST-valid) · `relax_uma_d3.py --selftest`: **51/51**.
- `test_run_gb_theta_uma_ibb.sh`: **107/107** (`--mutants` **22/22 RED**) · `watch_gb_theta_uma_ibb.sh --selftest`: **109/109** (`--mutants` **22/22 RED**).
- `gb_csl_bicrystal.py counts`: `counts.csv`, `counts_summary.csv`, `counts_candidates.csv` **3/3 byte-identical** to `db/raw/dem_req03_gb_theta_checks_2026_12_09_amend2/`.
- `fj_fresh_planes.py.txt`: **5/5 real planes (`111`, `100`, `110`, `112`, `210`) PASS verbatim** (`build_rc=0`, `checksum_matches=true`, `preflight_rc=0`, `refused_dipole_boolean=false`).
- Joint FI+FJ coupling at `290ed5d8e`: FI `gb_rigid_separation.py --selftest` (`56/183/185`) + `test_run_gb_relax_ibb.sh` (`151/151`) + exact 6-key receipt schema & `V3B_RUNTIME_SHA256` (`de3a046e8955…`) match between FI's `run_gb_relax_ibb.sbatch` and FJ's `v3b_judge`.

## 3. Narrow Questions for This Re-Check

- **Q1 (V1 standalone priority)**: Re-running `fj_v1_probes` and `RUN_DIR==JOBDIR` checks at `290ed5d8e`, do the hardened `loaded_calc` checkpoint verification, canonical `--v1_src` & per-row `in_sha256` pins, and marker preservation cleanly clear **V1 standalone (1 GPU on `ibb`)**?
- **Q2 (`build`→`sweep` / cache / candidate completeness / watcher)**: Re-running `fj_fresh_planes` (5/5 planes), `fj_sweep_probes`, and `fj_operations`, are P0-2, P1-5, P1-6, P1-8, P2-10 cleanly closed without regressions?
- **Q3 (V3b & merged FI+FJ runner coupling)**: Re-running `fj_coupling` against the merged FI `run_gb_relax_ibb.sbatch` + FJ `gb_theta_uma.py` at `290ed5d8e`, are P0-3, P1-7, P2-11 (card SCF R1 alignment), and P3 (dual-coord tau tables) cleanly closed?
- **Q4**: Split verdict — **(a) V1 standalone (1 GPU): GO / conditional GO / NO-GO** and **(b) full `sweep` + `V3b` + watcher: GO / conditional GO / NO-GO**?

*Constraints: Do NOT launch production UMA/DFT/ibb jobs or report numerical `W`/`σ̄` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (file:line, reproduction, minimal fix) → Q1–Q4 answers.*
