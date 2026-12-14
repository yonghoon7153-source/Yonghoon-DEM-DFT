---
title: "GC 프롬프트 — Li₂S 양극 도핑 봉인·0단계 진입 도구 (Codex FZ 수정 v9) 좁은 재확인 — 봉인·0단계 진입 GO 여부 (순위 전용 3건 분리 · 계산 0건)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, prompt, letter]
letter: GC
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 발송 준비 끝 2026-12-14 (Codex 병렬 재승인 — 봉인·0단계 진입 범위 · 코드 기준 18b9808a2 · 회신 오면 codex_GC_reply_li2s_cathode_doping_r9_2026_12_14.md 로 원문 보존)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 거르기 (1저자 = 재민 · 계산 담당 = 사용자 · 계산 0건).
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_GC_reply_li2s_cathode_doping_r9_2026_12_14.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **공식 봉인(`manifest.json` 30칸) 및 0단계 진입** ONLY (순위 전용 P1 3건 분리 유지 · `extract_gap.py` 및 `dissolution_energy.py` 불변 · 리뷰 중 생산 UMA/DFT/MP 계산 금지).

---

**[Li₂S cathode doping · FZ narrow re-check (GC)] Verification of all 3 mandatory FZ conditions (`P0-1` positive-integer formulas, `P0-2` forward `host.uma` cell binding, `P1` raw chosen-hop E3 Decimal comparison) plus P2 (2) & P3 (1) — GO / NO-GO for official sealing of `manifest.json` and entering Stage 0 (post-Stage-0 ranking P1s deferred; 0 production runs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `18b9808a2`** (`18b9808a245eb7503c93fb106dec9be831e666b6` is the merged R8 code baseline across GB `f875bba3d`, GA `947225e97`, and FZ `18b9808a2`; prior FZ review was against `9b17c9c30` / `169a0a2b6`). Any commit strictly after `18b9808a2` on this branch only adds the `GC`/`GD`/`GE` prompts and reconcile/handoff/index records.
- **Exact scope**: Closing all 6 FZ findings (`P0-1`, `P0-2`, `P1`, `P2-1`, `P2-2`, `P3`). Pre-registered thresholds, `tools/sei/extract_gap.py` (`30d0933b…`), `tools/cascade/dissolution_energy.py` (`59d0cad6…`), and the 3 post-Stage-0 ranking P1 items remain unchanged/deferred. Zero production UMA/DFT/MP runs have been executed.
- **Exact files under review & SHA-256 (at `18b9808a2`)**:
  - `tools/doping/li2s_screen.py` — `7705f1faf5646ecb7fde6f7f0550876ee0ec72473c9aa0c835fb93311f366c86` *(modified in `18b9808a2`)*
  - `tools/doping/li2s_doping_mutations.py` — `b54dc3418ac45e54cb1fdf47ba312082f90fee71bc04b6cc2427b240489ee5b9` *(modified in `18b9808a2`)*
  - `tools/sei/build_neb_inputs.py` — `40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163` *(unchanged)*
  - `tools/sei/extract_gap.py` — `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` *(intentionally UNMODIFIED: pinned `30d0933b…`)*
  - `tools/doping/li2s_orbits.py` — `9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095` *(unchanged)*
  - `tools/cascade/dissolution_energy.py` — `59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa` *(intentionally UNMODIFIED: pinned `59d0cad6…`)*
  - `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` — `5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777` *(unchanged)*
  - `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` — `814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b` *(unchanged unsealed 30-slot template)*
- **Prior FZ review & evidence archived at**: `kb/reviews/codex_FZ_reply_li2s_cathode_doping_r8_2026_12_14.md` and `kb/reviews/codex_FZ_evidence_2026_12_14/`.

## 1. FZ Finding → Fix Mapping (Before `5d5d459ee` → After `18b9808a2`)

| FZ Finding | Code Fix at `18b9808a2` (`18b9808a2`) | Archived Probe Before → After |
|---|---|---|
| **P0-1 (Mandatory · Seal) · Positive-integer formula validation** (`li2s_screen.py`) | Keeps `dissolution_energy.py` untouched while requiring every MP `formula_pretty` in stored `entries` and raw `shell_manifest` (`docs` & `selected`) to parse strictly as positive-integer stoichiometry fully consuming the string and agreeing identically with `dissolution_energy.formula_counts()`. | `fz_mp.py` verbatim: `normal` & `valid_no_S` (`LiS`) PASS (`fill=0, seal_mock_pp=0, verified_mock_pp=True`); **`fractional` (`Li1.9S`) & `equiv_integer` (`Li19S10`)** → **BOTH `fill=2, check_official_mock_pp=2, seal_mock_pp=2`** |
| **P0-2 (Mandatory · Stage 0) · Forward G0 cell binding to sealed `host.uma`** (`li2s_screen.py`) | Passes sealed `host.uma` alongside `host.dft` into `gate_g0` / `readout`, validating all `forward` rows (`a_conv_A`, `cell_A`, and coordinate-derived cell) against sealed `host.uma` 3×3×3 cell while keeping `reverse` and E4 rows bound to sealed `host.dft`. Note: legacy `ft_bridge.py:25` writes `host.dft` (`5.705171 Å`) onto forward roles (`host.uma = 5.70 Å`), so strict P0-2 (`5e-4 Å`) now rejects verbatim `fz_cli.py:11` / `fw_physical.py:14` / `fw_decimal` DFT-forward `v`; using the UMA-forward `good` baseline (`fz_cli.py:19-39`), all 9 `fz_cli`, `fw_decimal`, and `fw_physical` controls pass/reject cleanly. | `fz_physical.py` & `fz_cli.py`: `UMA_forward_DFT_reverse` & `base` PASS; **`scaled_forward_all_{1.01,1.05}`, `scaled_forward_only_{undoped,CuI_cstar,Zr4b_second}`, `only_explicit_cell_A_changed_{undoped,CuI_cstar,Zr4b_second}`, `forward_{1.01,1.05}`** → **ALL `g0=False, g1='not_evaluated'`** |
| **P1 (Mandatory · Stage 0) · Raw chosen-hop E3 Decimal comparison & summary consistency** (`li2s_screen.py`) | Evaluates G0⑥ directly from the chosen lowest-energy `uma_escape_hops` row's raw `uma` via exact Decimal comparison against `dft`, withholding/failing if the top-level summary `uma` disagrees with the chosen row across the `≤ 0.10 eV` boundary. | `fz_cli.py` & `fz_orbit.py`: `E3_at` & `at_threshold` PASS; **`E3_rounded`, `E3_as_recorded`, `E3_large_mismatch`, `over_threshold_raw_rounded_summary`, `over_threshold_raw_9dp_summary`, `over_threshold_raw_and_summary`, `over_threshold_raw_large_mismatch`** → **ALL `g0=False` / `pass=False`** |
| **P2-1 · Strict `bool` type check on `theoretical`/`deprecated` (+ `xyz_file`)** (`li2s_screen.py`) | Enforces exact `type(a) is type(b)` / `isinstance(..., bool)` when cross-checking raw `selected` vs `docs` (`theoretical`, `deprecated`) plus `xyz_file` consistency. | `fz_mp.py`: **`selected_int_bool`, `selected_observed_zero`, `selected_xyz`, `selected_conflict`** → **ALL `fill=2, check_official_mock_pp=2, seal_mock_pp=2`** |
| **P2-2 · Nested `hop_id` dict symmetry normalization** (`li2s_screen.py`) | Unwraps inner pair fields inside nested `hop_id` dicts and normalizes each pair under `config_stabilizer` before checking equivalence (matching flat fields). | `fz_orbit.py`: all 6 **`equivalent_notations_{4b,8c,CuI}_nested_{False,True}`** → **ALL `pass=True`** (genuine conflicting hops remain `False`) |
| **P3 · `mp-fill` validates before writing manifest** (`li2s_screen.py`) | Runs full manifest validation on the in-memory filled dict BEFORE writing to disk, preserving original bytes when exiting with code 2. | `fz_mp.py`: `selected_conflict` leaves manifest file bytes untouched on `fill=2` |

## 2. Local Verification Summary (at `18b9808a2`, merged GB+GA+FZ)

- All 6 tool selftests: `li2s_screen` **151/151** · `li2s_doping_mutations` **20/20** · `li2s_orbits` **40/40** · `build_neb_inputs` **140/140** · `extract_gap` **PASS** (`30d0933b…` unchanged) · `dissolution_energy` **34/34** (`59d0cad6…` unchanged).
- Core + FW + FZ mutation suite: **167/167 `expected_fail` (100%)**, `exception=0`, `green=0`.
- Probes & regressions: `fz_mp` (verbatim), `fz_physical` (verbatim), `fz_orbit` (verbatim), `fz_cli` (UMA-forward `good` baseline; verbatim line-11 stops on legacy `ft_bridge.py:25` DFT-forward mismatch as expected), `fw_seal_extra`, `fw_hop`, `fw_physical` & `fw_decimal` (UMA-forward baseline), `replay_fe` **12/12**, `fk_qe_probe` **17/17 (`mismatches=[]`)**; `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check

- **Q1 (FZ P0-1, P0-2, P1 + P2/P3 closure)**: Re-running `fz_mp`, `fz_physical`, `fz_orbit`, `fz_cli`, and historical controls against `18b9808a2`, are all 3 mandatory FZ conditions (and P2/P3) cleanly closed with `extract_gap.py` and `dissolution_energy.py` preserved byte-identical?
- **Q2 (Launch verdict)**: Keeping the 3 post-Stage-0 ranking P1 items deferred to pre-ranking, what is the verdict for **(a) filling & officially sealing the 30-slot `manifest.json`** and **(b) entering Stage-0 production calculations**?
- **Q3**: If NO-GO or conditional GO, list exact `file:line`, minimal reproduction, and minimal fix.

*Constraints: Do NOT launch any production UMA, DFT, or Materials Project runs, and do NOT modify the repository. Reply concisely with: one-line verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
