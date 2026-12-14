---
title: "GD 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex GA 수정 v9) 좁은 재확인 — 010 공식 판독 · 111/110 순차 제출 · 재시도 승계 GO 여부"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: GD
track: wad
channel: codex
kind: prompt
status: 회신 수령 완료 2026-12-14 (010/111-110/승계 NO-GO · Q2 전부 유지 · P0 1 + P1 3 + P2 1 · codex_GD_reply_dem03_gb_stage2_tools_r9_2026_12_14.md 보존)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GD_reply_dem03_gb_stage2_tools_r9_2026_12_14.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) · R0 탐침 4건 · 1단계 마감 `010` 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지).

---

**[DEM 03 Stage-2 Σ1 relax · GA narrow re-check (GD)] Verification of GA P0-1 (unique `1..nat` atom force rows before `Total force`), P0-2 (failed-parent BFGS summary vs parsed SCF count), P1-1 (shell `N-1` inter-SCF `ATOMIC_POSITIONS` parity + §19 pin sync `7e50747b2fef…`), P1-2 (multiline post-final header/force/conv rejection), and all 3 P2 bundles — GO / NO-GO for (a) official `010` (`402147`) readout/DEM handoff, (b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission, and (c) failed-parent retry carry**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `18b9808a2`** (`18b9808a245eb7503c93fb106dec9be831e666b6` is the merged R8 code baseline across GB `f875bba3d`, GA `947225e97`, and FZ `18b9808a2`; prior GA review was against `9b17c9c30` / `169a0a2b6`). Any commit strictly after `18b9808a2` only adds the `GC`/`GD`/`GE` prompts and reconcile/handoff/index records.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25`, `111_0.45`, `110_0.47`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted. Operational condition FU P1-4 (dedicated job dir, no concurrent sync/restore/resume) remains enforced operationally.
- **Exact files under review & SHA-256 (at `18b9808a2`)**:
  - `tools/wad/run_gb_relax_ibb.sbatch` — `7e50747b2fefd48be590919c8cb907020778dd4e43fc3c1aa12085fa746cda92` *(modified in `947225e97`)*
  - `tools/wad/gb_rigid_separation.py` — `57eb97e8a18a25cff0ce12467eae5ab33d480bcb10f2b5a29ff242f40b80074b` *(modified in `947225e97`)*
  - `tools/wad/gb_relax_mutations.py` — `935f5bdeb12437497489d009c943080e61f15835d2b47cc96b54a83e5920fc40` *(modified in `947225e97`)*
  - `tools/wad/test_run_gb_relax_ibb.sh` — `96e4d5690db846853f4c0bf3a090aa546b0ed54501b2617cc3c4a415ffcd5252` *(modified in `947225e97`)*
  - `tools/electronic/watch_qe_chain_ibb.sh` — `7326c4fd290d8bef207e990133b444dc5ace09a00a73143d16cccf8b49b29c78` *(modified in `947225e97`)*
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `fe653544b455c4b3eb32783aaccb09af406213ee7a6f9dfabe0f555c44bbd40c`
  - `tools/wad/test_stage2_gbrlx111_110_block.sh` — `773715f5f0f2c9b0b4d8c76a135f842b1ac9baaf0d2653389faa29f177948814`
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `9abeb390fca05b2f6b2264fe510f32e3bc97dc72e4466ad427161b40284f1749` *(lines 476, 505, 534 §19 runner SHA pins updated to `7e50747b2fef…` only)*
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4` *(unchanged)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(unchanged)*
- **Prior GA review & evidence archived at**: `kb/reviews/codex_GA_reply_dem03_gb_stage2_tools_r8_2026_12_14.md` and `kb/reviews/codex_GA_evidence_2026_12_14/`.

## 1. GA Finding → Fix Mapping (Before `5d5d459ee` → After `18b9808a2`)

| GA Finding | Code / Doc Fix at `18b9808a2` (`947225e97`) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (`010` readout) · Unique `1..nat` atom force rows before single `Total force`** (`gb_rigid_separation.py`, runner, watcher) | Scans ALL lines between `Forces acting on atoms` and the unique `Total force =` (not stopping at blank lines), allowing named QE force-contribution headers (`The ... contrib. to forces`) only after primary total forces are complete, and requiring every atom index `1..nat` exactly once with exactly one `Total force =`. | `ga_scf.py` verbatim: `low_control` & `named_contribution_control` **`r1=True, r2=True, yes_rows=1`**; **`high_with_middle_atom_rows`, `high_with_middle_atom_rows_and_total`, `high_with_middle_rows_no_gap`, `high_with_whole_middle_block`** → **ALL `r1=False, yes_rows=0`** |
| **P0-2 (Retry carry) · Failed-parent BFGS summary vs parsed SCF count & boundaries** (`gb_rigid_separation.py`) | Enforces unique consistent BFGS summary count vs parsed SCF cycles, energy count, and ionic move boundaries/counters in `parse_relax_out`, `prepare_rerun`, and `read_relax` (preserving legitimate 1-SCF, 0-move `control_one_cycle`). | `ga_retry.py`: `control_low` `yes_rows=1`, `control_high` `G1=멈춤, yes_rows=0`, `control_one_cycle` `yes_rows=1`; **`gap2`, `forcegap`, `gap2_done`, `forcegap_done`** (plus `gap3`, `counter2`, `missing_count`, `normal_done`) → **ALL `issued=False`** (and independently rejected at `read_relax`) |
| **P1-1 (`111`/`110` submit) · Shell `N-1` inter-SCF `ATOMIC_POSITIONS` parity + §19 pin sync** (`run_gb_relax_ibb.sbatch`, `watch_qe_chain_ibb.sh`, §19) | Requires exactly one intermediate `ATOMIC_POSITIONS` and contiguous `number of scf cycles = 1..N-1` across every inter-SCF boundary (`N-1` boundaries for `N` SCF cycles, preserving `N=1` with 0 moves & BFGS preamble) in both runner and watcher. Syncs all 3 §19 runner pins to `7e50747b2fef…`. | `ga_shell.py` (identical on `111` & `110`): `ok` `rc=0, calls=4, receipts=4, green4`; **`drop_one_mid_pos`, `drop_one_counter`, `drop_from_counter_to_scf`** → **ALL `r1=False, runner_ok_out=False, watcher_ok_out=False, rc=4, calls=3, open_calls=0, receipts=2, watcher='held', postcheck_rc='4'`** |
| **P1-2 (`010` readout) · Multiline post-final force header / force-without-total / convergence rejection** (`gb_rigid_separation.py`) | Scans entire post-`Begin final coordinates` tail with `re.MULTILINE` for any force header, atom force row, `! total energy`, or `convergence has been achieved` line. | `ga_scf.py`: all 5 **`after_final_*`** (`whole_force`, `header`, `force_without_total`, `conv`, `conv_and_force_without_total`) → **ALL `r1=False, yes_rows=0, runner_ok_out=False, watcher_ok_out=False`** |
| **P2 (3 bundles) · Early resume refusal preservation, STOP `rc=` & child `mixing_beta` check, CLI `allow_abbrev=False` / missing-arg cleanup / `mkstemp`** (`run_gb_relax_ibb.sbatch`, `gb_rigid_separation.py`) | (1) Preserves existing `done.txt` & `STOPPED.txt` when resuming fails before a step runs (e.g. CPU count check), logging refusal separately (`resume_refused.log`). (2) Requires explicit `STOP` `rc=` to be non-zero and match `done.txt`/`.postcheck`, and validates child `.in` retry parameters (`mixing_beta`, `prefix`, `outdir`) against `rerun_of`. (3) Sets `allow_abbrev=False`, handles missing-arg stale output cleanup consistently while protecting proof/inputs (including inode checks), and uses exclusive `tempfile.mkstemp` for JSON/CSV writes. | `ga_shell.py` (adapting SHAs & line 106 which asserted pre-fix `STOP: CPU ` overwrite): **`resume_cpu_refused`** → **`rc=2, done_rc=7, stopped_03=True, parent_stop_ok=True`**.<br>`ga_retry.py` (adapting reader SHA): **`01/02_stop_wrong_rc`** → `issued=False`; **`01/02_beta`** → `yes_rows=0, first_scf_from_pass=False`.<br>`ga_cli.py`: `missing_json_arg{_equal}` → `rc=2, yes_rows=0`; `missing_csv_arg` → `rc=2, report_still_exists=False`; `abbrev_proof_control` → `rc=2, yes_rows=0, report_still_exists=False`; `abbrev_proof_bad_argv` & `same_name` → `rc=2, yes_rows=0, proof_unchanged=True`; `unknown` → `rc=2, yes_rows=0, report_still_exists=False`; **`linked_tmp_{soft,hard}`** → **`rc=0, proof_unchanged=True, yes_rows=1`** (all cases `proof_exists=True, proof_unchanged=True`) |

## 2. Local Cross-Suite Verification Summary (at `18b9808a2`, merged GB+GA+FZ)

- Selftests: `gb_rigid_separation` **563/563** · `gb_relax_mutations` **38/38** · `test_run_gb_relax_ibb.sh` **241/241** · `watch_qe_chain_ibb.sh --selftest` **210/210** · `test_run_gb_sep_ibb.sh` **36/36** · block suites `test_r0probe_block` **17(6)**, `test_stage2_gbrlx010_block` **33(15)**, `test_stage2_gbrlx111_110_block` **50(30)**.
- Targeted FL+FO+FR+FU+FX+GA hand mutations: **128/128 RED** (`exception=0`).
- Preservation & combined coupling: Stage-1 `010` PBE & D3 **3/3 byte-identical**, R0 `r0-fill` **4/4 & 6/6 byte-identical**, `fm_joint.py.txt` verbatim (against new GA runner `7e50747b2fef…` + unchanged `gb_theta_uma.py` `b7230a7b…`) **100% PASS**; `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check

- **Q1 (GA P0-1..2, P1-1..2 & P2 closure)**: Re-running `ga_scf`, `ga_retry`, `ga_shell` (with updated runner/block SHAs `7e50747b2fef…` / `773715f5f0f2…`), `ga_cli`, `ga_old`, and FX/FU controls against `18b9808a2`, are all GA P0, P1, and P2 items cleanly closed?
- **Q2 (Existing data & combined runner coupling)**: Are Stage-1 `010`, R0 4/4, Stage-2 seals, §19 runner SHA pins (`7e50747b2fef…`), and `fm_joint` coupling all intact?
- **Q3 (Final split verdict)**: **(a) Official `010` (`402147`) direct readout & DEM handoff upon completion: GO / conditional GO / NO-GO**, **(b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission from §19 under runner `7e50747b2fef…` (with operational condition FU P1-4): GO / conditional GO / NO-GO**, and **(c) failed-parent retry carry path: GO / conditional GO / NO-GO**?

*Constraints: Do NOT submit cluster jobs, do NOT open Stage-2 science outputs, do NOT modify the repository, and do NOT write numerical `W` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
