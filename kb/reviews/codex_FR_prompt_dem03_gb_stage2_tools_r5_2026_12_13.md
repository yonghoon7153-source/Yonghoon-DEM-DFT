---
title: "FR 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex FO 수정 v5) 좁은 재확인 — 010 공식 판독 및 111·110 순차 제출 GO 여부"
date: 2026-12-13
updated: 2026-12-13
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: FR
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (111/110 순차 제출 조건부 GO · 010 공식 판독 NO-GO · Q2 GO · P0 1 · P1 5 · codex_FR_reply_dem03_gb_stage2_tools_r5_2026_12_13.md · 처분표 claude_FR_reconcile_dem03_gb_stage2_tools_r5_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FR_reply_dem03_gb_stage2_tools_r5_2026_12_13.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) · R0 탐침 4건 · 1단계 마감 `010` 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지).

---

**[DEM 03 Stage-2 Σ1 relax · FO narrow re-check (FR)] Verification of FO fixes — GO / NO-GO for (a) official 010 (`402147`) readout/handoff upon completion and (b) sequential 111 (3 GPUs) → 110 (4 GPUs) submission from §19**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `20ebe864c`** (`20ebe864ca8b84f0400467f6108a8995ffbdc4db` is the merged R4 code baseline across FN/FO/FP; the FO fix commit itself is **`7b0d42529`**; prior FO review was against `987bf17d1` / `73697f0f5`). Any commit strictly after `20ebe864c` only adds the `FQ`/`FR`/`FS` prompts and reconcile/handoff/index records.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25`, `111_0.45`, `110_0.47`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4 valid), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted.
- **Exact files under review & SHA-256 (at `20ebe864c`)**:
  - `tools/wad/gb_rigid_separation.py` — `92aa01a08f62383a37c10576eb0e84a3c58b111bf9287d5f8aae225c136f7242` *(modified in `7b0d42529`)*
  - `tools/wad/gb_relax_mutations.py` — `f40081ff52477528c0c28108cb93d254f3cc9439a6ef7f117b70f232ff644509` *(modified in `7b0d42529`)*
  - `tools/wad/run_gb_relax_ibb.sbatch` — `88d2a7f7ff043bf63fb157bbc55bac2f0807a831897852d7f25085aa24b8e2e0` *(modified in `7b0d42529`)*
  - `tools/wad/test_run_gb_relax_ibb.sh` — `c14fde8a6418d6b267a90c40f437bd24ff1ce120056237c8f733679048a4c47f` *(modified in `7b0d42529`)*
  - `tools/electronic/watch_qe_chain_ibb.sh` — `21557cb4c53076baf01d61994824f1787ba0dde73ca08e4ea05f9f850c623516` *(modified in `7b0d42529`)*
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `b5d61b017ef5811cd7f6e487d3050481a7c01b515a32d9a7d6fdc11f7a4f4e6a` *(modified in `7b0d42529`)*
  - `tools/wad/test_stage2_gbrlx111_110_block.sh` — `2f7f248cc79e3c199971b48d5efdc63e8b9c69ee1d8641d16d447d8768aa8444` *(modified in `7b0d42529`)*
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `2a7ee2355837ffc23a8725709fa3b4dac5859dd76664683783caed5edbc11e4f` *(§19-1/2/3 runner SHA updated to `88d2a7f7ff04…` + P3 ambiguous-reply wording fixed)*
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4` *(unchanged)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(unchanged)*
- **Prior FO review & evidence archived at**: `kb/reviews/codex_FO_reply_dem03_gb_stage2_tools_r4_2026_12_13.md` and `kb/reviews/codex_FO_evidence_2026_12_13/`.

## 1. FO Finding → Fix Mapping (Before vs. After on All 4 FO Probes)

| FO Finding | Code / Doc Fix at `20ebe864c` (`7b0d42529`) | Archived Probe Before (`73697f0f5`) → After (`20ebe864c`) |
|---|---|---|
| **P0-1 · Indented `ATOMIC_POSITIONS` / `! total energy` / missing initial table & final-coordinate bypass** (`gb_rigid_separation.py`) | Scans full coordinate/energy/marker blocks allowing arbitrary leading indentation (`^\s*`), requires valid initial geometry table & exact final coordinate block (rejecting ionic movement or extra SCF markers in single-point `stress`/`c-scan` outputs), and enforces single finite `! total energy`. *(Also resolves shared-parser `FP P0-3` across all 6 `fp_v3b` cases.)* | `fo_legacy`: indented `ATOMIC_POSITIONS`, missing initial table, extra SCF, moved ions → **all blocked (`dem_input=no / refused`)**; `fp_v3b.py.txt`: 6/6 indented energy/ionic cases flipped **`pass → CannotJudge`** |
| **P0-2 · Retried job carried-step lacks parent job completion proof & canonical `010_0.25` pin** (`gb_rigid_separation.py`) | Requires carried steps in `carried.json` to include and validate parent job proof (`sacct` single-row `COMPLETED`/`0:0` or verified parent receipt + intact `done.txt`/no `STOPPED.txt`) and pins `010_0.25` canonical input hashes; rejects hash-only carry or missing parent proof. | `fo_carry`: all 20 invalid carry/retry exploits blocked, 2 valid carry controls pass |
| **P1-1 · Partial `SHA256SUMS` accepted & stale approved CSV retained on manifest/read error** (`gb_rigid_separation.py`) | Requires complete expected file set in `SHA256SUMS` (no omitted required `.in`/`.out`/receipt files); unlinks/invalidates any pre-existing output CSV/JSON before/upon error in `read --relax` so stale `dem_input=yes` rows can never survive a failed run. | `fo_more`: partial `SHA256SUMS` & missing manifest with pre-existing CSV → **refused & stale CSV removed** |
| **P1-2 · Co-shifted `stress` / `c-scan` input+output re-sealed bypass** (`gb_rigid_separation.py`) | Reconstructs expected `stress` (identical to parent final relaxed cell+coords) and `c-scan` (exact parent final coordinates scaled/shifted per registered c-grid) directly from the parent relaxed end structure and rejects any co-shifted/re-sealed mismatch. | `fo_carry` & `fo_more`: co-shifted & re-sealed `stress` / `c-scan` inputs+outputs → **all blocked** |
| **P1-3 · Shared UPF swapped during final MPI run (`run_gb_relax_ibb.sbatch`)** | Copies verified approved UPF files into a job-local read-only directory `$RR/pseudo_local` (`chmod 0444`, dir `0555`), patches each step's staged input `pseudo_dir` to `$RR/pseudo_local`, re-verifies `PSEUDO_SHA256` both before and after `pw.x`, and writes `.tainted` / aborts without issuing a success receipt if tampered. *(Preserves exact 1-line `STEPS=$(`/`LIM=$(`/`LINE=$(`/`EST=$(` invariants and 6-key receipt format for FM/V3b coupling.)* | `fo_submit`: both `111` and `110` mock runner PP-swap tests → **`mock_read_drifted_pp=0`**, tampered UPF never read by `pw.x` & receipt blocked |
| **P1-4 · Rigid `d10` output copied as `d08` passing G2** (`gb_rigid_separation.py`) | Verifies both rigid `d08` and `d10` outputs against their distinct step input names, cell `c` / separation `d` geometry, and atom-coordinate structure against the canonical `010`/`111`/`110` inputs. | `fo_more`: copied `d10→d08` with re-issued receipt → **blocked** |
| **P2 & P3 cleanups** (`gb_rigid_separation.py`, `gb_relax_mutations.py`, `watch_qe_chain_ibb.sh`, `dem_request03_lpscl_gb_2026_12_07.md`) | Rejects malformed `carried.json` shapes & contradictory `r0_probe.txt` records; `watch_qe_chain_ibb.sh` marks contradictory/corrupt `r0_probe`/`done.txt`/partial states as `보류`/`held`; `gb_relax_mutations.py` reports `has_traceback=False` on `mutant_pp`; §19 ambiguous `sbatch` reply wording changed from "not submitted" to "check `squeue`/`sacct` before retrying". | `fo_more`: `mutant_pp has_traceback=False`; `WATCH`: 3/3 corrupt states **`held`**; `REPLY`: `says_not_submitted=0, says_verify=1` |

## 2. Local Cross-Suite Verification Summary (at `20ebe864c`)

- Selftests: `gb_rigid_separation` **56 / 233 / 198** · `gb_relax_mutations` **38/38** · `test_run_gb_relax_ibb.sh` **164/164** · `watch_qe_chain_ibb.sh` **176/176** · `test_run_gb_sep_ibb.sh` **36/36** · block suites `test_r0probe_block` **17(6)**, `test_stage2_gbrlx010_block` **33(15)**, `test_stage2_gbrlx111_110_block` **50(30)**.
- Targeted FL+FO mutations: **45/45 RED** (`normal_fail=45, exception=0`).
- Existing data preservation: Stage-1 `010` (`db/raw/dem_req03_gb_sep_010_398866/`) **3/3 CSVs byte-identical** (`0338d846`, `d278598d`, `f2b41d1f`); R0 4/4 `r0-fill` **6/6 byte-identical**; `db/inputs/dem_req03_gb_relax_2026_12_08/` 3 seals unchanged.
- Joint runner coupling (`fm_joint.py.txt` verbatim on `20ebe864c` with `$RR/pseudo_local` runner): **100% PASS** (`probe_rc=0, success_rc=0, receipts=3, success_judge=True, last_step_failure_rc=17, failed_judge=refused, edited_judge=refused, nonconv_runner_rc=4, nonconv_judge=escalate`).

## 3. Narrow Questions for This Re-Check

- **Q1 (FO P0/P1 closure)**: Re-running `fo_legacy`, `fo_carry`, `fo_more`, and `fo_submit` (plus any fresh edge-case probes) at `20ebe864c`, are FO `P0-1`, `P0-2`, `P1-1`..`P1-4`, and P2/P3 cleanly closed with zero regressions?
- **Q2 (Existing artifacts & joint coupling)**: Are Stage-1 `010`, R0 4/4, sealed `111`/`110` inputs, and §19 runner SHA pins (`88d2a7f7ff04…`) intact, and does the job-local `$RR/pseudo_local` copy keep `111`/`110` immune to shared UPF drift?
- **Q3 (Final split verdict)**: **(a) Official `010` (`402147`) readout & DEM handoff upon completion: GO / conditional GO / NO-GO** and **(b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission from §19: GO / conditional GO / NO-GO**?

*Constraints: Do NOT submit cluster jobs, do NOT open Stage-2 science outputs, do NOT modify the repository, and do NOT write numerical `W` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
