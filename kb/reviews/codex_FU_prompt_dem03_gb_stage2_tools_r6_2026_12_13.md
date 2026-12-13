---
title: "FU 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex FR 수정 v6) 좁은 재확인 — 010 공식 판독 및 111·110 순차 제출 GO 여부"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: FU
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (111/110 순차 제출 조건부 GO 코드수정0 · 010 공식 인계 NO-GO · Q2 GO · P0 1 · P1 3 · codex_FU_reply_dem03_gb_stage2_tools_r6_2026_12_13.md · 처분표 claude_FU_reconcile_dem03_gb_stage2_tools_r6_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FU_reply_dem03_gb_stage2_tools_r6_2026_12_13.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) · R0 탐침 4건 · 1단계 마감 `010` 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지).

---

**[DEM 03 Stage-2 Σ1 relax · FR narrow re-check (FU)] Verification of FR P0, P1 (including `pseudo_local 0500` conditional-GO requirement), and P2 fixes — GO / NO-GO for (a) official 010 (`402147`) readout/handoff and (b) sequential 111 (3 GPUs) → 110 (4 GPUs) submission from §19**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `7b6e3f5f8`** (`7b6e3f5f864df67711dd427a0e4f850b63f8bb1d` is the merged R5 code baseline across FR `09628a938`, FS `74502ec04`, and FQ `7b6e3f5f8`; prior FR review was against `20ebe864c` / `02ab9fd49`). Any commit strictly after `7b6e3f5f8` only adds the `FT`/`FU`/`FV` prompts and reconcile/handoff/index records.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25`, `111_0.45`, `110_0.47`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted.
- **Exact files under review & SHA-256 (at `7b6e3f5f8`)**:
  - `tools/wad/run_gb_relax_ibb.sbatch` — `d184a81b8adeaefe2ca7aff72cf74781f9793163d21cbc67198b469edfab44e8` *(modified in `09628a938`)*
  - `tools/wad/gb_rigid_separation.py` — `33e0a274db57974d211d27e0f785c53690e344bbf57d9b4529962e0c06d53daf` *(modified in `09628a938`)*
  - `tools/wad/gb_relax_mutations.py` — `8c7abd9d95e5a5d9506b2e835893918da8d162cc3e18fbf3d18094a6aef86ee9` *(modified in `09628a938`)*
  - `tools/wad/test_run_gb_relax_ibb.sh` — `a53d32f72b8315247e93a1a3cf075a626ce0178b937d41f29964804cb23478ce` *(modified in `09628a938`)*
  - `tools/electronic/watch_qe_chain_ibb.sh` — `ca4c0ac5964fc6c1ec1dd2b046665d75a985d7ff47d1feaff12bd055d43eace1` *(modified in `09628a938`)*
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `09014007d5de8ab31e31b2414885696ee612b0d8efecea902aee36dc23bc0520` *(modified in `09628a938`)*
  - `tools/wad/test_stage2_gbrlx111_110_block.sh` — `7146a99885c8dff1d6548680fab51166b031165ee2b255657ac6d9ca24df4f73` *(modified in `09628a938`)*
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `616181d0d7de50d7ffd275baf095b9ff7c97f74b071ad18c22d0a58a79821d99` *(§19-1/2/3 runner SHA pins updated to `d184a81b8ade…` only)*
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4` *(unchanged)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(unchanged)*
- **Prior FR review & evidence archived at**: `kb/reviews/codex_FR_reply_dem03_gb_stage2_tools_r5_2026_12_13.md` and `kb/reviews/codex_FR_evidence_2026_12_13/`.

## 1. FR Finding → Fix Mapping (Before `42981c50d` → After `7b6e3f5f8`)

| FR Finding | Code / Doc Fix at `7b6e3f5f8` (`09628a938`) | Archived Probe Before → After |
|---|---|---|
| **P1 (111/110 conditional-GO requirement) · `pseudo_local` dir `0700` rename-swap** (`run_gb_relax_ibb.sbatch`, §19) | Publishes `$RR/pseudo_local` at `chmod 0500` (UPF files `0444`), verifies directory & file read-only modes (`! -w` + octal `stat -c '%a'`) at startup/resume/pre-step (`pseudo_local.tainted` / `$n.tainted`, `rc=3`), keeps exact 1-line runner invariants & 6-key receipt, and updates all 3 §19 runner pins to `d184a81b8ade…`. | `fr_runner` (repinned to updated `test_stage2_gbrlx111_110_block.sh` SHA): **`dir_mode=500`, `file_mode=444`, `fake_pw_read_different_pp=0`** across `clean`, `shared`, `persistent`, and `transient` on both `111` & `110` (matching `fr_mode_control`!) |
| **P0 · Last ionic step SCF convergence** (`gb_rigid_separation.py`, `run_gb_relax_ibb.sbatch`, `watch_qe_chain_ibb.sh`) | Tracks per-ionic-step SCF convergence (`_scf_step_conv` / `last_scf_conv_ok`), supporting convergence lines both before and after `! total energy` while rejecting missing convergence in the last (or earlier) ionic step. | `fr_read` verbatim (15/15): `convergence_after_energy_control` **`True`**; `last_scf_convergence_line_lost`, `last_scf_convergence_line_lost_after_energy`, `last_scf_not_converged_control` → **ALL `eligible=False, yes_rows=0`** |
| **P1 · Final coordinate block & last SCF structure** (`gb_rigid_separation.py`) | Consumes entire `Begin final coordinates`..`End final coordinates` block (rejecting trailing/blank-separated extra rows) and verifies 3D periodic equivalence against the last evaluated SCF ionic structure. | `fr_read`: `extra_final_coordinate`, `extra_final_coordinate_after_blank`, `last_scf_geometry_differs_from_final_block` → **ALL `eligible=False`** |
| **P1 · `stress`/`c-scan` full parent input transform** (`gb_rigid_separation.py`) | Reuses exact generator transforms (`_make_stress_input` / `_make_cscan_input`) during readout to verify full input (`ecutwfc`, `ecutrho`, `K_POINTS`, cell, positions) and manifest `in_sha256` / `gb_in_sha256`. | `fr_read`: `stress_cutoff_resealed`, `stress_kmesh_resealed`, `cscan_cutoff_resealed_stale_manifest_digest`, `cscan_cutoff_resealed_updated_manifest_digest` → **ALL `eligible=False`** (`cscan_control` `True`) |
| **P1 · Stale CSV/JSON on malformed manifest/carry** (`gb_rigid_separation.py`) | Validates manifest `states` and `carried_outputs_sha256` types upfront; wraps `read --relax` CLI so ANY exception/refusal unlinks BOTH pre-existing `--summary_csv` and `--json`. | `fr_carry`: `manifest_empty_states`, `manifest_gb_only` → **`rc=2, yes_rows=0, both_artifacts_unchanged=False`**; `specific_proof_malformed_map` → **`rc=0, eligible=False, yes_rows=0`** |
| **P1 · `first_scf_from` & carried-step parent STOP** (`gb_rigid_separation.py`) | Validates raw step I/O (`_validate_raw_step_io`), `.tainted`, `done.txt`, `manifest.json`, `SHA256SUMS`, `R0`, and `r0_probe.txt` at BOTH `prepare_rerun` AND independently in `read_relax`; rejects parent `STOPPED.txt` on carried step and duplicate `chain.log` starts while preserving legitimate later-step retry controls. | `fr_carry`: `first_scf_wrong_input_name`, `first_scf_wrong_initial_atom`, `first_scf_tainted` blocked at BOTH `prepare_rerun` and `read_relax`; `legacy_double_start`, `specific_proof_parent_*`, `receipt_parent_*` ALL **`eligible=False`**; all 5 valid controls **`eligible=True`** |
| **P2 · R0 duplicate keys & watcher** (`gb_rigid_separation.py`, `watch_qe_chain_ibb.sh`) | Rejects duplicate `ITER=`/`RESULT=`/`SYM=` keys and `>1` `NGPU=` summary lines in `r0_probe.txt`; watcher refuses R0 recommendations on `RC != 0`/corrupt probe and verifies step count against `manifest.json`. | `fr_r0` verbatim (5/5): `duplicate_iteration`, `duplicate_result`, `two_summaries` **`rejected`** (`positive` `accepted`); `fr_runner` WATCH: `missing_step_and_row`, `r0_duplicate_iter`, `r0_two_summaries`, `r0_failed_done` ALL **`held`** (`r0_clean` `recommends_r0`) |

## 2. Local Cross-Suite Verification Summary (at `7b6e3f5f8`, merged FR+FS+FQ)

- Selftests: `gb_rigid_separation` **56 / 233 / 218** (507/507) · `gb_relax_mutations` **38/38** · `test_run_gb_relax_ibb.sh` **177/177** · `watch_qe_chain_ibb.sh` **187/187** · `test_run_gb_sep_ibb.sh` **36/36** · block suites `test_r0probe_block` **17(6)**, `test_stage2_gbrlx010_block` **33(15)**, `test_stage2_gbrlx111_110_block` **50(30)**.
- Targeted FL+FO+FR hand mutations: **66/66 RED** (`normal_fail=66, exception=0`).
- Preservation & shared coupling: Stage-1 `010` **3/3 byte-identical**, R0 `r0-fill` **6/6 byte-identical**, `fm_joint.py.txt` verbatim (running against FR's `0500` runner + FS's updated `gb_theta_uma.py`) **100% PASS**, `fo_legacy`/`fo_carry`/`fo_more`/`fp_v3b` PASS; `validate_canonical` ✅, `convention_check` 0 violations.
- Note on FR P3: `run_gb_relax_ibb.sbatch` keeps `.in` untouched and publishes `$RR/pseudo_local` via `ESPRESSO_PSEUDO`; archived `fo_submit`/`fr_runner` pin earlier script SHAs and require repinning only that test-file SHA assertion when re-run against `7b6e3f5f8`.

## 3. Narrow Questions for This Re-Check

- **Q1 (FR P0/P1/P2 closure)**: Re-running `fr_read`, `fr_carry`, `fr_r0`, `fr_runner` (with updated fixture SHA), and existing controls against `7b6e3f5f8`, are all 7 FR items cleanly closed with zero regressions?
- **Q2 (Existing data & shared runner coupling)**: Are Stage-1 `010`, R0 4/4, Stage-2 seals, §19 runner SHA pins (`d184a81b8ade…`), and `fm_joint` coupling all intact?
- **Q3 (Final split verdict)**: **(a) Official `010` (`402147`) readout & DEM handoff upon completion: GO / conditional GO / NO-GO** and **(b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission from §19: GO / conditional GO / NO-GO**?

*Constraints: Do NOT submit cluster jobs, do NOT open Stage-2 science outputs, do NOT modify the repository, and do NOT write numerical `W` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
