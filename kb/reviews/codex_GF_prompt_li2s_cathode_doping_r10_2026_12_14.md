---
title: "GF 프롬프트 — Li₂S 양극 도핑 0단계 진입 도구 (Codex GC 수정 v10) 좁은 재확인 — 0단계 생산 진입 GO 여부 (공식 봉인 GO 유지 · 순위 전용 3건 분리 · 계산 0건)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, prompt, letter]
letter: GF
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 발송 준비 끝 2026-12-14 (Codex 병렬 재승인 — 0단계 진입 2건 한정 + P2/P3 · 공식 봉인 GO 유지 · 코드 기준 6463ae555 · 회신 오면 codex_GF_reply_li2s_cathode_doping_r10_2026_12_14.md 로 원문 보존)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 거르기 (1저자 = 재민 · 계산 담당 = 사용자 · 계산 0건).
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GF_reply_li2s_cathode_doping_r10_2026_12_14.md` 로 원문 보존.
> ⚠ 공식 봉인 절차는 GC에서 이미 **GO** 획득. 이번 재승인 범위 = **0단계 생산 진입** ONLY (`P0` 실제 셀 필수+최소이미지 PBC · `P1` JSON E3 원문 `Decimal` 정밀도 + 비차단 `P2`/`P3` · 순위 전용 P1 3건 분리 유지 · `extract_gap.py` 및 `dissolution_energy.py` 불변 · 생산 계산 0건).

---

**[Li₂S cathode doping · GC narrow re-check (GF)] Verification of BOTH remaining Stage-0 conditions (`P0` mandatory actual cell matrix & sealed-cell minimum-image PBC equivalence; `P1` exact raw JSON `Decimal` precision for E3) plus non-blocking `P2` (`selected` required fields) & `P3` (atomic `_dump`) — GO / NO-GO for Stage-0 production entry (30-slot official sealing already GO in GC; post-Stage-0 ranking P1s deferred; 0 production runs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `6463ae555`** (`6463ae555b829cdf8853d9c2533373a9f03c4724` is the merged R9 code baseline across GE `c99db4a23`, GD `6463ae555`, and GC `913e64fea`; prior GC review was against `18b9808a2` / `d6753bc96`). Any commit strictly after `6463ae555` only adds the `GF`/`GG`/`GH` prompts and reconcile/handoff/index records.
- **Exact scope**: Closing all 4 GC findings (`P0`, `P1`, plus non-blocking `P2`, `P3`). 30-slot `manifest.json` filling & official sealing was already approved **GO** in GC. Pre-registered thresholds, `tools/sei/extract_gap.py` (`30d0933b…`), `tools/cascade/dissolution_energy.py` (`59d0cad6…`), and the 3 post-Stage-0 ranking P1 items remain unchanged/deferred. Zero production UMA/DFT/MP runs have been executed.
- **Exact files under review & SHA-256 (at `6463ae555`)**:
  - `tools/doping/li2s_screen.py` — `0392c1538939b0afe092913ce212ecae6dc2c80ecd55b86e733b1c3f1312e3ee` *(modified in `913e64fea`)*
  - `tools/doping/li2s_doping_mutations.py` — `69f9c6f9b6a0bc9772bf293f151eb32b98dc388e801ecc82d5edfa5499985d1e` *(modified in `913e64fea`)*
  - `tools/sei/build_neb_inputs.py` — `40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163` *(unchanged)*
  - `tools/sei/extract_gap.py` — `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` *(intentionally UNMODIFIED: pinned `30d0933b…`)*
  - `tools/doping/li2s_orbits.py` — `9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095` *(unchanged)*
  - `tools/cascade/dissolution_energy.py` — `59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa` *(intentionally UNMODIFIED: pinned `59d0cad6…`)*
  - `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` — `5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777` *(unchanged)*
  - `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` — `814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b` *(unchanged unsealed 30-slot template)*
- **Prior GC review & evidence archived at**: `kb/reviews/codex_GC_reply_li2s_cathode_doping_r9_2026_12_14.md` and `kb/reviews/codex_GC_evidence_2026_12_14/`.

## 1. GC Finding → Fix Mapping (Before `d7009529f` → After `6463ae555`)

| GC Finding | Code Fix at `6463ae555` (`913e64fea`) | Archived Probe Before → After |
|---|---|---|
| **P0 (Mandatory · Stage 0) · Mandatory actual `cell_A` & minimum-image PBC equivalence** (`li2s_screen.py`) | Requires an explicit valid 3×3 `cell_A` matrix on every manifest-bound force row (forward checked against sealed `host.uma`, reverse against sealed `host.dft`; missing/non-cubic/wrong-lattice rows withheld/failed). Moves geometry/site correspondence checks to minimum-image convention (MIC) in fractional coordinates under the sealed cell (leaving non-PBC bond-length estimation diagnostic-only while still rejecting cell-vs-position contradictions). Note: archived `gc_cells.py`/`gc_periodic.py`/`gc_hops.py`/`fz_physical.py`/`gc_uma.py` chain-exec `ft_g0.py:1-82`, where line 82 asserted `p['g0']` on legacy DFT-forward `_g0_fixture()` against `sealed.host.uma=5.70` (passing pre-fix only due to the P0 bug); under P0 fix line 82 properly rejects that DFT-forward control, and asserting `not p['g0']` at line 82 executes every GC/FZ/FW probe case cleanly. | `gc_cells.py`: `baseline` PASS; **`*_DFT_{both,a,cell,none}`, `*_101_{both,none}`, `*_101_periodic_none`, `*_100_periodic_none`, `*_noncubic_{cell,none}`, `NEB_Zr_final_UMA`, `E4_Zr4b_UMA`, `E4_Zr4b_101_omit_force_cell_and_change_QE`, `E4_undoped_QE_UMA`** → **ALL withheld/failed (`g1 != 'pass'`)**.<br>`gc_periodic.py`: **`base`, `shift`, and `shift_image`** all yield **identical `c2=True, g0=True, g1='pass'`** |
| **P1 (Mandatory · Stage 0) · Raw JSON `Decimal` precision for E3** (`li2s_screen.py`) | Preserves exact JSON decimal tokens (`parse_float=Decimal` on readout input) for E3 `uma`, `dft`, and `uma_escape_hops` values prior to exact `Decimal` boundary comparison (`≤ 0.10 eV`), preventing IEEE-754 float64 pre-rounding of tokens such as `0.49999999999999999`. | `gc_hops.py` verbatim: **`direct 28 []` · `readout 8 []`** (`at` PASS; all 7 over-boundary wire tokens `lower_float_ulp`, `lower_json_raw`, `lower_json_both`, `upper_json_raw`, `lower_json_summary`, `lower_json_dft`, `g17` → **ALL `g0=False, g1='not_evaluated'`**) |
| **P2 (Non-blocking · Closed) · Required `selected` fields** (`li2s_screen.py`) | Requires every `selected` entry to include `formula_pretty`, `theoretical`, and `energy_above_hull` (plus `xyz_file` whenever `shell-fetch` produced the manifest or any `selected` row carries `xyz_file`) with exact type and value equality against `docs`. | `gc_formula.py` (with `selected_no_*` expected `2`): **`selected_no_theoretical`, `selected_no_formula`, `selected_no_xyz`** → **ALL `fill=2, official_check=2, official_seal=2`** (valid integer controls `LiS_no_elemental_S`, `Li19S10_with_elemental_S` remain `0`) |
| **P3 (Non-blocking · Closed) · Atomic `_dump`** (`li2s_screen.py`) | Writes JSON via same-directory `tempfile.mkstemp` + flush/fsync + `os.replace`, cleaning up temp files on exception so interrupted writes never truncate existing manifests. | `gc_formula.py`: **`simulated_dump_error`** (`OSError`) → **`after_bytes == before_bytes`, `unchanged=True`** |

## 2. Local Verification Summary (at `6463ae555`, merged GE+GD+GC)

- All 6 tool selftests: `li2s_screen` **154/154** · `li2s_doping_mutations` **20/20** · `li2s_orbits` **40/40** · `build_neb_inputs` **140/140** · `extract_gap` **PASS** (`30d0933b…` unchanged) · `dissolution_energy` **34/34** (`59d0cad6…` unchanged).
- Core + FW + FZ + GC mutation suite: **178/178 `expected_fail` (100%)**, `exception=0`, `green=0`.
- Probes & regressions: `gc_cells`, `gc_periodic`, `gc_hops` (`direct 28 [] readout 8 []`), `gc_formula`, `gc_uma` (`fz_cli`, `fw_physical`, `fw_decimal`), `fz_mp`, `fz_physical`, `fz_orbit`, `fw_seal_extra`, `fw_hop`, `replay_fe` **12/12**, `fk_qe_probe` **17/17 (`mismatches=[]`)**; `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check

- **Q1 (GC P0, P1 + P2/P3 closure)**: Re-running `gc_cells`, `gc_periodic`, `gc_hops`, `gc_formula`, `gc_uma`, and historical controls against `6463ae555`, are both mandatory Stage-0 conditions (`P0` & `P1`) and non-blocking `P2`/`P3` cleanly closed with `extract_gap.py` and `dissolution_energy.py` preserved byte-identical?
- **Q2 (Launch verdict)**: Confirming **(a) 30-slot `manifest.json` filling & official sealing** remains **GO**, what is the verdict for **(b) entering Stage-0 production calculations** (post-Stage-0 ranking P1s deferred)?
- **Q3**: If NO-GO or conditional GO, list exact `file:line`, minimal reproduction, and minimal fix.

*Constraints: Do NOT launch any production UMA, DFT, or Materials Project runs, and do NOT modify the repository. Reply concisely with: one-line verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
