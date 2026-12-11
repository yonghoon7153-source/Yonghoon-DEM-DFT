---
title: "FJ 프롬프트 — DEM 요청문 03 θ 개정 2·3 도구 · 실행기 · 감시기 (Codex FG NO-GO 수정 v2) 좁은 재확인 — V1 단독 GO 및 sweep·V3b GO 여부"
date: 2026-12-11
updated: 2026-12-11
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, prompt, letter]
letter: FJ
track: wad
channel: codex
kind: prompt
status: 회신 수령 2026-12-11 (V1 단독 NO-GO · 전체 NO-GO · P0 3 · P1 5 · P2 3 · P3 1 · codex_FJ_reply_dem03_gb_theta_amend2_tools_r2_2026_12_11.md · 처분표 claude_FJ_reconcile_dem03_gb_theta_amend2_tools_r2_2026_12_11.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = DEM 요청문 03 (θ 개정 2·3 · CSL 쌍결정 · 두 입계 평균 · UMA 훑기 · V1/V3/V3b · 1저자 = 사용자). ⛔ 본문·회신 요약에 `W`·`σ̄` 수치 금지.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FJ_reply_dem03_gb_theta_amend2_tools_r2_2026_12_11.md` 로 원문 보존.
> ⚠ θ 생산 UMA/DFT/ibb 제출 0건 (리뷰 중 생산 계산·클러스터 제출 금지).

---

**[DEM 03 θ amend 2·3 · FG narrow re-check (FJ)] Verification of FG NO-GO fixes + pre-run clarifications — Split verdict for (a) V1 standalone GO and (b) sweep + V3b + watcher GO**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `07ba98dae`** (`07ba98dae4cc6b41a3f05adcca3167122cb9fc6e` — FG fixes in `0a61de4d2`, FF shared `gb_rigid_separation.py` fixes in `c3e6c5e41`, pre-run wording addendum in `07ba98dae`; prior FG review was against `9679adb0f`). Any commit strictly after `07ba98dae` only adds the `FH`/`FI`/`FJ` prompts and index/handoff records.
- **Zero production runs**: No V1, sweep, V3, V3b, or ibb θ jobs have been submitted.
- **Exact files under review & SHA-256 (at `07ba98dae`)**:
  - `tools/wad/gb_csl_bicrystal.py` — `2f385d53c4c1a21c83813eec181d0a94c4e2860e2f2c70b1cfa893f131fabf5c`
  - `tools/wad/gb_theta_uma.py` — `9ccac479794b26bed105e3e46a66eb1c087e68f618d96ac48a58fa78071d2571`
  - `tools/wad/run_gb_theta_uma_ibb.sbatch` — `ce733b7449842ec207a87934112f3307b6a3e12bae014f7a59dfbf9db4841902`
  - `tools/wad/test_run_gb_theta_uma_ibb.sh` — `484d3e828b1a73177b81c07fcc569619b8add1e783aa59b2aa1894e7e258ec51`
  - `tools/wad/watch_gb_theta_uma_ibb.sh` — `45122acf084a0ec783c910c6db1677bd1d8fd8f6f87ba21b038294d7db0cbb67`
  - `db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json` — `c37b3205642bcdd51b276fc93127bb28a459e0aee01a269c24fa7c6f3c459b7d` *(appended owner-ratified 2026-12-11 `⏩_문구_정리_2026_12_11_결과_전` for Q1/Q2/Q10)*
  - *(Shared dependency, also updated in FF `c3e6c5e41` and cross-tested together)* `tools/wad/gb_rigid_separation.py` — `8bee0966efdb2fe395e116d54126f78be26237356f11821d7193412575cda92e`
  - *(Canonical V1 Stage-1 input seal)* `db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS` — `f67ae6e23c71dd9f70883bc3067fc4d9ef685f800a86afc54e165cec5c2c1873`
- **Original FG review & evidence archived at**: `kb/reviews/codex_FG_reply_dem03_gb_theta_amend2_tools_2026_12_11.md` and `kb/reviews/codex_FG_evidence_2026_12_11/fg_coupling.py.txt`.

## 1. FG Finding → Fix Mapping (Q1–Q10 & 3 Coupling Probes)

| FG Item | Code / Doc Fix at `07ba98dae` | Verification / Coupling Probe Before → After |
|---|---|---|
| **Q10 · V1 17 inputs & single checkpoint SHA (V1 priority)** (`gb_theta_uma.py`) | `stage1_ref_shas()` + `v1_load()` + `v1_judge()` unconditionally verify all 17 canonical Stage-1 `.in` files + `manifest.json` + `SHA256SUMS` (even under `allow_mock=True`; uniformly shifted-atom input sets with identical area/δ are rejected in both `v1-run` and `v1-judge`). `make_calc_bound()` and production `v1_judge()` enforce single loaded checkpoint binding (`dict`, single path + verified 64-hex SHA-256 on disk; rejects multi-file ambiguous lists or mismatched digests). | New V1 negative selftests & mutants verified RED; production V1 rejects swapped/shifted inputs & ambiguous checkpoint lists |
| **Q1 · Intra-plane `sigma_bar_rel_J_m2` scope** (`gb_theta_uma.py` + card) | Annotated `sigma_bar_rel_J_m2` across `choose`, `v3b_set`, sweep `settings`/`W`/`chosen`, V3b manifest, and `v3b-judge` export table with `sigma_bar_rel_scope = "각 면 최저 대비 차이 · 면 간 입계 형성에너지 직접 비교 불가"` and `cross_plane_comparable = False` (+ owner-ratified card addendum). | Checked in selftests & mutants |
| **Q2 · Unopenable planes `(112)`/`(210)` wording** (card) | Owner-ratified card addendum explicitly labels `(112)` and `(210)` as *"이 규약에서 열 수 있는 대표 없음"* (no zero-work or physical unfracturability claim). | Card updated; 3/3 `counts` CSVs unchanged & byte-identical |
| **Q3 · Translation invariance & exported V3 geometry** (`gb_theta_uma.py`) | `open_one` withholds `W_sep_uma_J_m2 = None` and blocks V3 handoff (`ready=False`, `status="보류"`, no `main_bound` export) on translation-invariance failure (`> TI_TOL_EV`). `_exported_v3_check` re-verifies `ps_bonds_check` + `dip_region` on the actual exported JSON cell before marking `v3_inputs[k]` ready. | Failed TI copy can no longer populate `W` or `ready` handoff |
| **Q4 · Strict `v3_check ok is True` & thick-cell V3 gate** (`gb_theta_uma.py`) | `pick_open` strictly enforces `v3_ok[s][k] is True` (rejects `False`, `None`, missing, `"true"`, `1`) with distinct `v3_state` (`all_rejected` vs `unchecked` vs `rejected_and_unchecked`). Thick-cell V3 check failure blocks promotion (`main=None`, `thick_promotion_blocked=True`) and blocks `ready` handoff. | Failing thick cell can no longer become final representative or `ready` |
| **Q6 · Unconverged/undecided block & thick-cell metadata** (`gb_theta_uma.py`) | `thick_decision` returns `main=None, ready=False` when undecided; unconverged open cell or undecided thickness blocks `ready` handoff. Promoted thick cells recompute `c_A`, `boundary_centre_A`, `n_atoms`, `n_layers`, `gap_A`, and `separable` from the actual promoted thick cell; near-degenerate range is explicitly tagged `thin_cell_reference_range` (`cell_kind="thin"`). | Promoted thick cell no longer carries thin cell's `c`/center metadata |
| **Q7 · Equivalence distance wording** (`gb_csl_bicrystal.py`) | Updated `EQ4_RULE`, `equal_gb`, and `eq4_record` (`dev_min_objective="many_to_one_nearest_neighbor_upper_bound"`) clarifying `dev_min_A` is an upper bound on the continuous-shift minimum of the many-to-one nearest-neighbor objective, preserving `bijective` as non-gating info. | `gb_csl_bicrystal.py` 140/140 + 39/39 RED; 3/3 `counts` CSVs byte-identical |
| **Q8 · Preflight, V3b re-selection, output swap, R0 & R1** (`gb_theta_uma.py`) | Strengthened candidate preflight (plane label, area, composition/stoichiometry, sealed `comp1 V0` bulk cross-check, full `grain_consistent`, strict `bool`). `v3b_states` re-ranks from all eligible thin states (`이완`/`다듬음`) and enforces 3 distinct SIDs/terminations. `v3b_judge` enforces 3 distinct tags/SIDs/terminations + strict `mock` bool and binds each QE `.out` to its `.in` (`n_runs==1`, `Reading input from <tag>.in`, cell axes + `alat`, all `nat` species & coordinates). `v3b_r0` cross-checks every STEP's `NGPU`, `RESULT == "통과"`, `LIMIT_GB`, and `max(R0_GB)` vs footer. Replaced broken relax-only `prepare --rerun` delegation in `V3B_R1_NOTE`, manifest `r1_policy`, and `v3b_judge` with explicit SCF R1 unsupported / stop-and-escalate policy (`shared_relax_r1_compatible=False`). | `fg_coupling.py.txt` 3/3 probes: ① 3-GPU over-limit as 4-GPU pass `true` → `false` (`Refuse`); ② broken shared R1 delegation `true` → `false` (explicit stop-and-escalate); ③ swapped equal-`nat` outputs flip verdict `true` → `false` (`Refuse` on input-output binding) |
| **Q9 · Cache fingerprint, V1 `RUN_DIR` preservation, watcher** (`gb_theta_uma.py`, `run_gb_theta_uma_ibb.sbatch`, `watch_gb_theta_uma_ibb.sh`) | Enforced full execution/calculator fingerprint checks in `sweep_meta.json` and `relax_job` `init.json` before cache reuse + `Refuse` on truncated `rigid.jsonl` or interrupted seals. Moved forbidden V1 `RUN_DIR` rejection in `run_gb_theta_uma_ibb.sbatch` ahead of directory entry & `rm -f done.txt STOPPED.txt` + atomic `mkdir` `.run.lock`. Rewrote `watch_gb_theta_uma_ibb.sh` to parse `v1_gates.json` via `python3` JSON parser, verify current sealed SHA (mismatch → `판정 미확인`), and print only allow-listed fixed log status codes. | `test_run_gb_theta_uma_ibb.sh` 102/102 (21/21 RED); `watch_gb_theta_uma_ibb.sh` 93/93 (20/20 RED) |

## 2. Local Cross-Suite Verification Summary (at `07ba98dae`, with FF `gb_rigid_separation.py`)

- `gb_csl_bicrystal.py --selftest`: **140/140** · `--mutants`: **39/39 RED**.
- `gb_theta_uma.py --selftest` (importing FF-updated `gb_rigid_separation.py`): **232/232** (양성 90 · 음성 142) · `--mutants`: **119/119 RED**.
- `test_run_gb_theta_uma_ibb.sh`: **102/102** · `--mutants`: **21/21 RED**.
- `watch_gb_theta_uma_ibb.sh --selftest`: **93/93** · `--mutants`: **20/20 RED**.
- `gb_csl_bicrystal.py counts`: `counts_candidates.csv`, `counts.csv`, `counts_summary.csv` **3/3 byte-identical** to `db/raw/dem_req03_gb_theta_checks_2026_12_09_amend2/`.
- Isolated 3-probe coupling verification on merged FF+FG codebase: **3/3 resolved/blocked (`false`/`false`/`false`)**.

## 3. Narrow Questions for This Re-Check

- **Q1 (V1 standalone priority)**: Do the hardened 17-input SHA binding, single loaded checkpoint SHA binding, and V1 `RUN_DIR` marker preservation cleanly clear **V1 standalone** for immediate `ibb` execution (1 GPU)?
- **Q2 (`sweep` / thick-cell / V3 handoff / watcher)**: Are Q1, Q3, Q4, Q6, Q7, and Q9 cleanly closed without regressions?
- **Q3 (V3b & FF+FG coupling)**: Re-running your `fg_coupling.py.txt` probes (and any targeted V3b/preflight/cache attacks) on the merged FF+FG tree at `07ba98dae`, are all 3 coupling probes and Q8 findings closed?
- **Q4**: Split verdict — **(a) V1 standalone: GO / conditional GO / NO-GO** and **(b) full `sweep` + `V3b` + watcher: GO / conditional GO / NO-GO**?

*Constraints: Do NOT launch production UMA/DFT/ibb jobs or report numerical `W`/`σ̄` values in prose. Reply concisely with: one-line split verdict → P0–P3 findings (file:line, reproduction, minimal fix) → Q1–Q4 answers.*
