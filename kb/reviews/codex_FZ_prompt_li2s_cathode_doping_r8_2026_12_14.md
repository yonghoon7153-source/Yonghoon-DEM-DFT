---
title: "FZ 프롬프트 — Li₂S 양극 도핑 봉인·0단계 진입 도구 (Codex FW 수정 v8) 좁은 재확인 — 봉인·0단계 진입 GO 여부 (순위 전용 3건 분리 · 계산 0건)"
date: 2026-12-14
updated: 2026-12-14
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, prompt, letter]
letter: FZ
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 회신 수령 2026-12-14 (30칸 초안 GO · 봉인/0단계 NO-GO · FW 6묶음 전부 차단 · P0 2 · P1 1 · codex_FZ_reply_li2s_cathode_doping_r8_2026_12_14.md · 처분표 claude_FZ_reconcile_li2s_cathode_doping_r8_2026_12_14.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 거르기 (1저자 = 재민 · 계산 담당 = 사용자 · 계산 0건).
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FZ_reply_li2s_cathode_doping_r8_2026_12_14.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **공식 봉인(`manifest.json` 30칸) 및 0단계 진입** ONLY (순위 전용 P1 3건 분리 유지 · `extract_gap.py` 및 `dissolution_energy.py` 불변 · 리뷰 중 생산 UMA/DFT/MP 계산 금지).

---

**[Li₂S cathode doping · FW narrow re-check (FZ)] Verification of all FW P0-1..P0-4, P1 & P2 fixes — GO / NO-GO for official sealing of `manifest.json` and entering Stage 0 (post-Stage-0 ranking P1s deferred; 0 production runs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `9b17c9c30`** (`9b17c9c309fb178832a4e1d3c9838844edb19921` is the merged R7 code baseline across FY `971874937`, FX `f1ddd5d12`, and FW `9b17c9c30`; prior FW review was against `b20cbf1c7` / `8d29cfe45`). Any commit strictly after `9b17c9c30` on this branch only adds the `FZ`/`GA`/`GB` prompts and reconcile/handoff/index records.
- **Exact scope**: Closing all 6 FW findings (`P0-1..P0-4`, `P1`, `P2`). Pre-registered scientific thresholds, `tools/sei/extract_gap.py`, `tools/cascade/dissolution_energy.py` (preserving `fw_seal_extra.py:67` verbatim!), and the 3 post-Stage-0 ranking P1 items remain unchanged/deferred. Zero production UMA/DFT/MP runs have been executed.
- **Exact files under review & SHA-256 (at `9b17c9c30`)**:
  - `tools/doping/li2s_screen.py` — `58b9ee2c7059b86b9baf13abebcaeb1ef9d4bc47babf3756403874fe9815d4c2` *(modified in `9b17c9c30`)*
  - `tools/doping/li2s_doping_mutations.py` — `0664dda54714b49e82ad67da5a5866cea04886408928c4d4684160d9812a0e77` *(modified in `9b17c9c30`)*
  - `tools/sei/build_neb_inputs.py` — `40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163` *(unchanged)*
  - `tools/sei/extract_gap.py` — `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` *(intentionally UNMODIFIED: pinned `30d0933b…`)*
  - `tools/doping/li2s_orbits.py` — `9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095` *(unchanged)*
  - `tools/cascade/dissolution_energy.py` — `59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa` *(unchanged)*
  - `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` — `5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777` *(unchanged)*
  - `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` — `814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b` *(unchanged unsealed 30-slot template)*
- **Prior FW review & evidence archived at**: `kb/reviews/codex_FW_reply_li2s_cathode_doping_r7_2026_12_13.md` and `kb/reviews/codex_FW_evidence_2026_12_14/`.

## 1. FW Finding → Fix Mapping (Before `5e3b5b654` → After `9b17c9c30`)

| FW Finding | Code Fix at `9b17c9c30` (`9b17c9c30`) | Archived Probe Before → After |
|---|---|---|
| **P0-1 · Cross-system common MP subsystem consistency & target mass-balance feasibility** (`li2s_screen.py`) | Groups docs by actual element set (`formula_counts`), cross-checks common subsystem `material_id` sets and selection fields (`formula_pretty`, `energy_above_hull`, `theoretical`, `deprecated`, `nsites`) across all target chemical systems, and verifies atomic mass-balance feasibility of `selected` phases for every target system in `mp-fill`, `manifest-check`, `manifest-seal`, and `verify_official_seal` (without requiring empty non-essential binary subsystems to have docs). | `fw_seal_extra.py` verbatim: `consistent` PASS (`fill=0, seal_mock_pp=0, verified_mock_pp=True, default_matches_official_mock_pp=True`); **`omit_Li2S_only_in_CuI`, `omit_common_phase`, `same_id_disagrees`, `empty_zr`, `lost_subsystem`** → **ALL `fill=2, check=2, seal_against_raw=2, seal_mock_pp=2`** |
| **P0-2 · Independent undoped E4 DFT 3×3×3 cell binding** (`li2s_screen.py`) | Constructs the canonical undoped E4 reference cell independently from sealed `host.dft` (`a_conv_A`, `V_prim_A3` → 3×3×3 cubic cell) and checks ALL E4 records (undoped + doped) and reverse G0 E4 rows against that DFT cell while keeping forward G0 `undoped` (UMA host lattice) cleanly separated. | `fw_physical.py` verbatim: **`g0_undoped_uma_host_e4_undoped_dft_host`** `incomplete` → **`user_decision`**; **`g0_undoped_uma_host_e4_undoped_uma_host` & `undoped_1.05_qe_and_force`** → **`g0=True, g1='incomplete'`**; **`E4_Zr4b_1.05_qe_and_force` & `E4_Zr4b_1.05_qe_and_force_opposite`** → **`g0=False, g1='not_evaluated'`** (and independently `incomplete` in `gate_g1`; all 5 positive controls preserved) |
| **P0-3 · Re-derived Decimal G1 classification & direct G0③ `tested` handoff** (`li2s_screen.py`) | Re-computes exact `Decimal` differential gap from verified raw E4 values (`e4_gap_eV` / raw `cbm - vbm`), classifies strictly from that exact `Decimal`, withholds (`incomplete`) whenever stored `value` crosses the boundary or disagrees with raw E4, and links G1 Zr proximity directly to `not g0_crit3['tested']`. | `fw_decimal.py` verbatim: `canonical` **`close`**; **`ordinary_float_subtraction`, `one_ulp_lower_CuI_only`, `one_ulp_lower_all`, `gross_change`, `shared_reference_ulp_before_producer`** → **ALL `incomplete`** (never flipped to `pass`/`user_decision`); `complement`: `below` `incomplete`, `at` `close`, **`meV_conversion`** `G0_sign_tested=False` → **`g1_without_4b='incomplete'`** |
| **P0-4 · Zr 4b `C*` & `second` 846-orbit search grammar** (`li2s_screen.py`) | Applies `parse_and_verify_orbit_id()` to actual occupied `Zr4b_cstar` and `Zr4b_second` (preserving far-site rule for `released`), and updates built-in `_g0_fixture()` to valid in-grammar Zr 4b orbits. | `fw_hop.py` verbatim: `control` & `in_grammar_control` **`pass=True`** (`eligible=True` for `Zr4b_cstar` & `Zr4b_second`); **`outside_grammar_second`, `outside_grammar_cstar`** → **BOTH `pass=False`** |
| **P1 · Consistent hop notation normalization & Zr tie-break NEB site** (`li2s_screen.py`) | Normalizes all provided hop notations (`hop_id`, `from`/`to`, `from_site`/`to_site`, actual endpoint pair) under the same initial stabilizer, requires agreement + endpoint hashes on the chosen lowest-energy `uma_escape_hops` row, and checks declared `E3_escape['Zr']['site']` against actual NEB endpoint dopant site even on exact Zr 8c/4b ties. | `fw_hop.py`: `multi_control` **`pass=True`**; **`from_to_only`, `conflicting_hop_id`, `duplicate_pair_plus_hop_id`, `omit_row_hash`, `tie_declared_4b_observed_8c`** → **ALL `pass=False`** |
| **P2 · `selected` payload cross-check against canonical `docs`** (`li2s_screen.py`) | Cross-checks redundant fields (`formula_pretty`, `energy_above_hull`, etc.) in raw `selected` against canonical `docs`. | `fw_seal_extra.py`: **`selected_payload_conflict`** → **`fill=2, check=2, seal_against_raw=2, seal_mock_pp=2`** |

## 2. Local Verification Summary (at `9b17c9c30`, merged FY+FX+FW)

- All 6 tool selftests: `li2s_screen` **148/148** · `li2s_doping_mutations` **20/20** · `li2s_orbits` **40/40** · `build_neb_inputs` **140/140** · `extract_gap` **PASS** (`30d0933b…` unchanged) · `dissolution_energy` **34/34** (`59d0cad6…` unchanged).
- Core mutation suite (`FK` 32 + `FN` 36 + `FQ` 31 + `FT` 29 + `screen` 5 + new `FW` mutations): **152/152 `expected_fail` (100%)**, `exception=0`, `green=0`.
- Probes & regressions: `fw_seal_extra`, `fw_physical`, `fw_decimal`, `fw_hop`, `ft_seal`, `ft_g1`, `replay_fe` **12/12**, `fk_qe_probe` **17/17 (`mismatches=[]`)**; `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.

## 3. Narrow Questions for This Re-Check

- **Q1 (FW P0-1..4, P1 & P2 closure)**: Re-running `fw_seal_extra`, `fw_physical`, `fw_decimal`, `fw_hop`, and historical controls against `9b17c9c30`, are all 6 FW items cleanly closed with `extract_gap.py` and `dissolution_energy.py` preserved byte-identical?
- **Q2 (Launch verdict)**: Keeping the 3 post-Stage-0 ranking P1 items deferred to pre-ranking, what is the verdict for **(a) filling & officially sealing the 30-slot `manifest.json`** and **(b) entering Stage-0 production calculations**?
- **Q3**: If NO-GO or conditional GO, list exact `file:line`, minimal reproduction, and minimal fix.

*Constraints: Do NOT launch any production UMA, DFT, or Materials Project runs, and do NOT modify the repository. Reply concisely with: one-line verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
