---
title: "FI 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex FF NO-GO 수정 v2) 좁은 재확인 — 010 판독 및 111·110 제출 GO 여부"
date: 2026-12-11
updated: 2026-12-11
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: FI
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-11 (010 공식 판독 NO-GO · 111/110 제출 NO-GO · Q2 통과 · P0 3 · P1 3 · P2 2 · codex_FI_reply_dem03_gb_stage2_tools_r2_2026_12_11.md · 처분표 claude_FI_reconcile_dem03_gb_stage2_tools_r2_2026_12_11.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FI_reply_dem03_gb_stage2_tools_r2_2026_12_11.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) 및 R0 탐침 4건 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지).

---

**[DEM 03 Stage-2 Σ1 relax · FF narrow re-check (FI)] Verification of FF NO-GO fixes + pre-run clarifications — GO / NO-GO for reading 010 upon completion and submitting 111/110**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `07ba98dae`** (`07ba98dae4cc6b41a3f05adcca3167122cb9fc6e` — fixes in `c3e6c5e41` + pre-run wording addendum in `07ba98dae`; prior FF review was against `9679adb0f`). Any commit strictly after `07ba98dae` only adds the `FH`/`FI`/`FJ` prompts and index/handoff records.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25` `efee2118a967…`, `111_0.45` `42f4aa1e56ef…`, `110_0.47` `8a90c7170420…`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4 valid), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted.
- **Exact files under review & SHA-256 (at `07ba98dae`)**:
  - `tools/wad/gb_rigid_separation.py` — `8bee0966efdb2fe395e116d54126f78be26237356f11821d7193412575cda92e`
  - `tools/wad/gb_relax_mutations.py` — `33f96f39e098bf5c23eb73fb0d7ca685b4c69435b9c663dd00e70c003d890631`
  - `tools/wad/run_gb_relax_ibb.sbatch` — `a90899a8362025e0d0e9430a6b4db445909a91e908fedd2f9501472101e415f1`
  - `tools/wad/test_run_gb_relax_ibb.sh` — `1e97020babb853b1fb26d0a7662dac49b099530bf16649d92f98794ba815e811`
  - `tools/electronic/watch_qe_chain_ibb.sh` — `a970879e0fa185cd62ec767239b110053c2d9276c39ed838e2a63771996fb52a`
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4`
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `c49a38e0af9c8a5dbcf41c23ff1cac4bd2ace17c66b30cb1ce8d898909fc0965`
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `6338217a01aa2f6667b0a07e308b5d0c0dbafac576631307ef1615cc8846c32f` *(§16 & §19 submit blocks only)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(appended owner-ratified 2026-12-11 `⏩_문구_정리_2026_12_11_결과_전` for Q2/Q5/Q10)*
- **Original FF review & evidence archived at**: `kb/reviews/codex_FF_reply_dem03_gb_stage2_tools_2026_12_11.md` and `kb/reviews/codex_FF_evidence_2026_12_11/ff_checks.py.txt`.

## 1. FF Finding → Fix Mapping (Before vs. After)

| FF Finding | Code / Doc Fix at `07ba98dae` | Original Probe (`ff_checks.py.txt` & mocks) Before → After |
|---|---|---|
| **P0-1 · Undecided/extrapolated DEM export & stale CSV** (`gb_rigid_separation.py`) | Unified DEM eligibility: at most one row receives `dem_input=yes` ONLY when `stops == []`, `unseen == []`, all mandatory gates (`R0`–`R5`, `inputs_sha256`) pass, and if R4 is flagged, `c-scan` has positive curvature with minimum strictly inside open `(-1%, +1%)`. Missing `stress_dir` or `|x| >= 1%` yields `dem_input=no` on ALL rows. Fixed the buggy extrapolation selftest; `write_relax_summary_csv` writes atomically and unlinks any pre-existing CSV on failure/no-value (and CLI `read --relax` unlinks `--summary_csv` on `ValueError`). | `stress_missing_populated_eligible`: `true` → `false`; `extrapolation_populated_eligible`: `true` → `false`; `earlier_csv_survives_failed_export`: `true` → `false` |
| **P0-2 · Truncated final force block fallback & final `open` dipole** (`gb_rigid_separation.py`) | `_force_blocks` enforces exact sequential indices `1..N`, exact atom count `N`, finite components, and trailing `Total force`. `parse_relax_out` binds final forces strictly to the final ionic step segment (after last `! total energy`) with zero fallback to earlier steps (failing R2 for both relax and c-scan). Added `_dip_clearance_check` on the final relaxed `open` structure in `R5_dipole` (Q2). | `earlier_force_passes_after_final_loses_one_row`: `true` → `false` (`Fmax_comp_last_eVA=None`, `final_force_block_ok=False`) |
| **P0-3 · Failed-step resume promotion & `c−`/`c+` swap** (`run_gb_relax_ibb.sbatch`, `gb_rigid_separation.py`) | Runner writes an atomic per-step receipt (`<tag>.receipt`: `RC=0`, `IN_SHA256`, `PP_SHA256`, `OUT_SHA256`, `RUNTIME_SHA256`) only after `pw.x` exits `0` AND passes `ok_out`, archives prior `STOPPED.txt`/`done.txt` into `chain.log`, and resumes/skips only when receipt + `ok_out` match (prior `rc=7` with `JOB DONE` halts with `rc=4`). `prepare_cscan` seals expected strained cell/volume/input SHA-256 and parent `stress` `out_sha256`; `_read_cscan` verifies each `c−`/`c+` output header cell/height/volume (`n_runs==1`, `nat`, no `CELL_PARAMETERS`) and parent `stress` `out_sha256`. | Mock MPI `rc=7` + resume: skipped to `rc=0` → halted `rc=4` without running step 2; `swapped_cscan_still_passes` / `flips_strain_direction`: `true`/`true` → `false`/`false` |
| **P0-4 · R0 over-limit steps, 0-sample/0-iter probes, watcher mismatch** (`run_gb_relax_ibb.sbatch`, `gb_rigid_separation.py`, `watch_qe_chain_ibb.sh`) | Runner caps `PROBE_S <= 360` and requires `>=1` valid GPU sample (`smx > 0`) AND `>=1` SCF iteration per probe step. `r0_fill` recomputes every STEP `max(E_pw+1.7, meas+1.1)`, checks `NGPU`/`ITER`/`SMI_MAX_MIB`/`ERR`/`END`/`RESULT` vs `LIMIT_GB`, and checks `max(STEP) == footer PER_CARD_GB`. Derived folders tag copied parent R0 as `parent_estimate`; `prepare_stress(..., after_oom=True)` clears `NGPU=4` and `_read_stress` requires 4-GPU direct probe after stress OOM. Watcher cross-checks STEP pass count, formula, samples/iters, and max vs footer. | `over_limit_rows_accepted_with_passing_footer`: `true` → `false` (`ValueError` / `rc=2`); 0-sample/0-iter probe → `못읽음`/`none`; watcher 0/N + pass footer → `불일치/보류`; all 4 pinned R0 probes remain valid (`rc=0`) |
| **P0-5 · `squeue` failure, `RUN_DIR==SRC`, env inheritance, backup failure** (`run_gb_relax_ibb.sbatch`, submit blocks §16/§19, block tests) | Runner refuses `RUN_DIR == SRC` or overlapping/nested paths before creating any file; fails closed on `squeue` errors in `running.txt` guard (`rc=6`); stops (`rc=2`) without truncating original if backup `mv` fails; re-verifies `PSEUDO_SHA256` against `$ESPRESSO_PSEUDO` and `tools/lib/qe_gpu_runtime.sh` SHA-256 after Slurm wait. §16/§19 submit blocks explicitly check `squeue` exit code and pass `--export=NONE,...` (updated runner SHA-256 in §19). `test_r0probe_block.sh` uses self-contained pre-fill fixture seals so it passes on HEAD. | `RUN_DIR==SRC` → `rc=2` untouched; `squeue` error → blocked; `--export=ALL` removed; block tests 17/17 (6/6 RED) & 22/22 (8/8 RED) |
| **P1 · Sibling retry duplication & late-step coord corruption** (`gb_rigid_separation.py`) | `prepare_rerun` atomically reserves a single retry per parent chain via `os.open(..., O_CREAT | O_EXCL)` on `<parent>/rerun_ledger.json`. `verified_carry` detects later ionic/BFGS step traces or broken coordinate blocks (`_has_later_ionic_trace`) and refuses silent fallback to initial coordinates. | `two_sibling_retry_ones`: `true` → `false` (`ValueError` / `rc=2`); broken late coords → refused |
| **Pre-run clarifications Q2 / Q5 / Q10** (card) | Owner ratified 2026-12-11 (`⏩_문구_정리_2026_12_11_결과_전`): final `open` `dip_region` + side-by-side `dipfield` labeling (Q2); open `(-1%, +1%)` positive-curvature R4 eligibility & `B` proxy note (Q5); single chain retry + non-OOM `stress`/`c-scan` hold (Q10). | Reflected in card + enforced in `gb_rigid_separation.py` |

## 2. Local Verification Summary (at `07ba98dae`)

- `gb_rigid_separation.py --selftest` (with D3): **56/56 · 164/164 · 177/177** · `gb_relax_mutations.py --selftest`: **36/36**.
- `test_run_gb_relax_ibb.sh`: **144/144** · `watch_qe_chain_ibb.sh --selftest`: **130/130** · `test_run_gb_sep_ibb.sh`: **36/36** · `test_r0probe_block.sh`: **17/17** (`--mutate` **6/6 RED**) · `test_stage2_gbrlx010_block.sh`: **22/22** (`--mutate` **8/8 RED**).
- FF/Codex targeted mutations (`gb_relax_mutations.py`): **40/40 RED** (including all 32 new FF `py`/`runner`/`watch` mutations, 0 green).
- Cross-test with updated FG `gb_theta_uma.py --selftest`: **232/232 PASS** (shared imports intact).
- Stage-1 closed `010` readout (`db/raw/dem_req03_gb_sep_010_398866/`): `report.json` (`0338d846…`), `points.csv` (`d278598d…`), `summary.csv` (`f2b41d1f…`) **byte-for-byte identical** to `82f386fe6`.

## 3. Narrow Questions for This Re-Check

- **Q1**: Re-running your `ff_checks.py.txt` probes and mock-runner/watcher/submit tests, are all 5 P0 and 1 P1 defects cleanly closed with no new P0/P1 regressions?
- **Q2**: Do all 4 pinned R0 probes (`r0p010_401922`..`r0p110b_401925`) remain valid under the stricter `r0-fill`, and is Stage-1 closed `010` readout still byte-identical?
- **Q3**: Do the owner-ratified pre-run clarifications (Q2/Q5/Q10) align with the hardened code and close the FF Q-items?
- **Q4**: Final verdict (**GO / conditional GO / NO-GO**) for (a) reading `gbrlx010` (`402147`) upon completion with the fixed reader and (b) submitting `111` (3 GPUs) and `110` (4 GPUs) with the hardened runner & submit block?

*Constraints: Do NOT open Stage-2 science outputs, submit cluster jobs, or report numerical `W` values in prose. Reply concisely with: one-line verdict → P0–P3 findings (file:line, reproduction, minimal fix) → Q1–Q4 answers.*
