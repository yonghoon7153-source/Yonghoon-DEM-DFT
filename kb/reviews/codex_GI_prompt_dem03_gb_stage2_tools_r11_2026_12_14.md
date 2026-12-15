---
title: "GI 프롬프트 — DEM 요청문 03 2단계 Σ1 쌍정 이완 도구 · 실행기 · 감시기 · 제출 블록 (Codex GG 수정 v11) 좁은 재확인 — 010 자동 인계 · 111/110 순차 제출 · 재시도 승계 GO 여부"
date: 2026-12-14
updated: 2026-12-14
tags: [review, wad, dem, grain-boundary, lpscl, qe, estimand-card, codex, prompt, letter]
letter: GI
track: wad
channel: codex
kind: prompt
status: 회신 수령 완료 2026-12-15 (✅ 전 경로 최종 GO — 010 GO · 111→110 조건부 GO · 승계 GO · 재심 불필요 · codex_GI_reply_dem03_gb_stage2_tools_r11_2026_12_14.md 보존)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (2단계 Σ1 쌍정 DFT 이완 · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GI_reply_dem03_gb_stage2_tools_r11_2026_12_14.md` 로 원문 보존.
> ⚠ 가동 중 `gbrlx010` (`402147`) · R0 탐침 4건 · 1단계 마감 `010` 무변경 · `111`/`110` 미제출 (리뷰 중 클러스터 제출·2단계 과학 출력 열람 금지). GG에서 P0 0건·010 조건부 GO 획득 후 남은 P1 2건 + P2 1건 마감 확인.

---

**[DEM 03 Stage-2 Σ1 relax · GG narrow re-check (GI)] Verification of ALL 3 remaining GG items (`P1-1` mandatory `nat_header == input_nat` & `n_force_blocks == n_scf` whenever `tprnfor=.true.` across relax AND separate stress SCF in Python/runner/watcher + §19 pin sync `a2c302fdae8c…`; `P1-2` in-place namelist-scoped retry `.in` line comparison; `P2` unified case/whitespace BFGS summary detection & `bfgs steps` upper bound) — GO / NO-GO for (a) official `010` (`402147`) direct readout & DEM handoff, (b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission, and (c) failed-parent retry carry**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `105308532`** (`10530853210c46f0c2d1391a73a85dfb82d7a528` is the merged R10 code baseline across GH `f160581c4`, GF `52fb5d5c2`, and GG `105308532`; prior GG review was against `6463ae555` / `dcc92997d`, where P0=0 and `010` was already conditional GO). Any commit strictly after `105308532` only adds the `GI`/`GJ` prompts and reconcile/handoff/index records.
- **Unchanged sealed artifacts**: `db/inputs/dem_req03_gb_relax_2026_12_08/` seals (`010_0.25`, `111_0.45`, `110_0.47`), R0 raw probes `db/raw/dem_req03_gb_relax_r0probe_2026_12_09/` (4/4), running `gbrlx010` (`402147`), and Stage-1 closed `010` (`db/raw/dem_req03_gb_sep_010_398866/`). `111` and `110` have NOT been submitted. Operational condition FU P1-4 (dedicated job dir, read-only `pseudo_local`, no concurrent sync/restore/resume) remains enforced operationally.
- **Mock `pw.x` sync in block tests**: Because P1-1 requires completed `tprnfor=.true.` Stage-2 outputs to carry `number of atoms/cell = <nat>` and complete `1..nat` `Forces acting on atoms` + `Total force =`, the minimal mock `pw.x` snippets inside `tools/wad/test_stage2_gbrlx010_block.sh` and `tools/wad/test_stage2_gbrlx111_110_block.sh` were updated to emit those lines (matching FX R7 `f1ddd5d12`; all existing block assertions and 15+30 mutations remain intact). Similarly, when re-running archived `gg_shell.py`/`gg_cycles.py`, non-`03` mock steps `01/02/04` in `ga_shell.py` emit valid `nat`+forces while leaving all `03` test fixtures untouched.
- **Exact files under review & SHA-256 (at `105308532`)**:
  - `tools/wad/run_gb_relax_ibb.sbatch` — `a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3` *(modified in `105308532`)*
  - `tools/wad/gb_rigid_separation.py` — `d9fd46993542d118e6a1949028903438d1ac46bc38e25393daed5cf2c1697f13` *(modified in `105308532`)*
  - `tools/wad/gb_relax_mutations.py` — `168b20ffcd33da7b0dc1c04fd48c044510467f20ea8d9f08cd10640238f3c56a` *(modified in `105308532`)*
  - `tools/wad/test_run_gb_relax_ibb.sh` — `63e41f4fed0b2884592af80d63c3b28518b13b2824f737690c29bb5a72b39492` *(modified in `105308532`)*
  - `tools/electronic/watch_qe_chain_ibb.sh` — `6050a57238c227f5934bb5c088c328ea09be5ee67b82978e90380288eef9483d` *(modified in `105308532`)*
  - `tools/wad/test_stage2_gbrlx010_block.sh` — `61bb6647a89a25899fc8b9f0b6c85404af7cc1a7f10dc8630de789d1e063b38c` *(mock `pw.x` synced in `105308532`)*
  - `tools/wad/test_stage2_gbrlx111_110_block.sh` — `26a8ea297dc6326e74bbf775f11fea5b18d1e041568b179b56ff7908e36af3a0` *(mock `pw.x` synced in `105308532`)*
  - `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` — `4344d243bb2e61b5a07500ed08b740a532298830af4d4706b656a8828ad19418` *(lines 476, 505, 534 §19 runner SHA pins updated to `a2c302fdae8c…` only)*
  - `tools/wad/test_r0probe_block.sh` — `860c80bca3781133c285d26aa6e1355bb3b0584f9df89a90349cebe17a36a6b4` *(unchanged)*
  - `db/properties/dem_req03_lpscl_gb_separation_estimand_2026_12_07.json` — `a3ed387c7590a22dce306ab2591530d364b9be59a1c6cc6ec59ce70ddab69231` *(unchanged)*
- **Prior GG review & evidence archived at**: `kb/reviews/codex_GG_reply_dem03_gb_stage2_tools_r10_2026_12_14.md` and `kb/reviews/codex_GG_evidence_2026_12_14/`.

## 1. GG Finding → Fix Mapping (Before `d6e84ca86` → After `105308532`)

| GG Finding | Code / Doc Fix at `105308532` (`105308532`) | Archived Probe Before → After |
|---|---|---|
| **P1-1 (`010` auto-handoff & `111`/`110` submit) · Mandatory `nat_header == input_nat` & `n_force_blocks == n_scf` whenever `tprnfor=.true.` (relax + separate stress SCF)** (`gb_rigid_separation.py`, runner, watcher, §19) | Removes `n_f > 0` / `hdr_nat > 0` skip loopholes across Python `r1_check`/`_read_stress`, runner `ok_out`, and watcher `ok_out`: requires `hdr_nat == input_nat` (`>= 1`) and exact `n_force_blocks == n_scf` (with `1..nat` primary atoms, single finite `Total force`, and vector-norm consistency) on every completed `tprnfor=.true.` stage including separate R4 stress SCF. Syncs all 3 §19 runner pins to `a2c302fdae8c…`. | `gg_cycles010.py`: **`force_absent_{open,gb,stress}`, `total_absent_stress`, `nat_absent_{open,gb,stress}`, `nat_bad_{open,gb,stress}`** → **ALL `r1=False, yes_rows=0, runner_ok_out=False, watcher_ok_out=False`**.<br>`gg_cycles.py` & `gg_shell.py` (`111 == 110`, adapted SHAs): `one`, `three`, `contrib_ok` → `green4`; **`force_absent_{one,three}`, `none_{one,three}`, `nat_absent`, `missing_nat`, `nat_absent_all_short`, `short_missing_nat`, `nat_too_small_all_short`, `all_short`, `short_nat`** → **ALL `rc=4, open_calls=0, receipts=2, watcher='held'`** |
| **P1-2 (Retry carry) · In-place namelist-scoped child `.in` retry check** (`gb_rigid_separation.py`) | Replaces strip-and-compare with line-by-line QE namelist tracking (`&CONTROL`, `&SYSTEM`, `&ELECTRONS`, cards): requires `mixing_beta` exactly once inside `&ELECTRONS` and `prefix`/`outdir` each exactly once inside `&CONTROL`, normalizing ONLY the expected value & optional trailing `! comment` in-place at the parent's exact line position. | `gg_parent.py` (adapted reader SHA, both `01_` & `02_`): **`move_mixing_beta`, `move_prefix`, `move_outdir`** (6/6) → **ALL `yes_rows=0, first_scf_from_pass=False`** (`stress_prep=False` on `01_`); `normal`, `bfail_ok`, `child_beta_comment` → **`yes_rows=1`** |
| **P2 (Retry carry) · Unified case/whitespace BFGS summary detection & `bfgs steps` upper bound** (`gb_rigid_separation.py`) | Detects all BFGS summary lines case-insensitively with flexible whitespace (`n_bfgs_summaries <= 1`), and enforces `0 <= bfgs_steps <= scf_cycles` (and `<= nstep` when present in `.in`), while allowing rejected steps (`bfgs_steps < scf_cycles`). | `gg_parent.py` (both `01_` & `02_`): **`steps`, `bfail_steps`, `dual_space`, `dual_case`** (plus `stop_dup`, `stop_mask`, `stop_bad`, `stop_case`) → **ALL `issued=False`** |

## 2. Local Cross-Suite Verification Summary (at `105308532`, merged GH+GF+GG)

- Selftests: `gb_rigid_separation` **574/574** · `gb_relax_mutations` **38/38** · `test_run_gb_relax_ibb.sh` **312/312** · `watch_qe_chain_ibb.sh --selftest` **229/229** · `test_run_gb_sep_ibb.sh` **36/36** · block suites `test_r0probe_block` **17(6)**, `test_stage2_gbrlx010_block` **33(15)**, `test_stage2_gbrlx111_110_block` **50(30)**.
- Targeted FL+FO+FR+FU+FX+GA+GD+GG hand mutations: **176/176 RED** (`exception=0`).
- Preservation & combined coupling: Stage-1 `010` PBE & D3 **3/3 byte-identical**, R0 `r0-fill` **4/4 & 6/6 byte-identical**, `fm_joint.py.txt` verbatim (against new GG runner `a2c302fdae8c…` + unchanged `gb_theta_uma.py` `b7230a7b…`) **100% PASS**; `gg_norm` 100% PASS; `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check

- **Q1 (GG P1-1, P1-2 & P2 closure)**: Re-running `gg_cycles010`, `gg_norm`, `gg_parent` (adapted reader SHA), `gg_shell` & `gg_cycles` (adapted runner/watch/block SHAs `a2c302fdae8c…` / `26a8ea297dc6…`), and GD controls against `105308532`, are all 3 GG items cleanly closed?
- **Q2 (Existing data & combined runner coupling)**: Are Stage-1 `010`, R0 4/4, Stage-2 seals, §19 runner SHA pins (`a2c302fdae8c…`), and `fm_joint` coupling all intact?
- **Q3 (Final split verdict)**: **(a) Official `010` (`402147`) direct readout & DEM handoff upon completion: GO / conditional GO / NO-GO**, **(b) sequential `111` (3 GPUs) → `110` (4 GPUs) submission from §19 under runner `a2c302fdae8c…` (with operational condition FU P1-4): GO / conditional GO / NO-GO**, and **(c) failed-parent retry carry path: GO / conditional GO / NO-GO**?

*Constraints: Do NOT submit cluster jobs, do NOT open Stage-2 science outputs, do NOT modify the repository, and do NOT write numerical `W` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
