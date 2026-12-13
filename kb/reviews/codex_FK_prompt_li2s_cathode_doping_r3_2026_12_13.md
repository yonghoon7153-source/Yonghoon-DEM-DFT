---
title: "FK 프롬프트 — Li₂S 양극 도핑 0단계 도구 · 카드 (Codex FH NO-GO 수정 v3) 좁은 재확인 — 봉인·0단계 진입 GO 여부 (계산 0건)"
date: 2026-12-13
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, prompt, letter]
letter: FK
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (NO-GO · 30칸 작성 GO · 봉인/0단계 보류 · P0 4 · P1 7 · P2 1 · codex_FK_reply_li2s_cathode_doping_r3_2026_12_13.md · 처분표 claude_FK_reconcile_li2s_cathode_doping_r3_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 거르기 (1저자 = 재민 · 계산 담당 = 사용자 · 계산 0건).
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FK_reply_li2s_cathode_doping_r3_2026_12_13.md` 로 원문 보존.
> ⚠ GO 가 와도 30칸 채움 → 봉인 뒤 0단계 발사 (리뷰 중 생산 UMA/DFT/MP 계산 금지).

---

**[Li₂S cathode doping · FH narrow re-check (FK)] Verification of FH NO-GO fixes — GO / NO-GO for sealing `manifest.json` and entering Stage 0 (0 production runs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `290ed5d8e`** (`290ed5d8e` is the merged R2 code baseline across FH/FI/FJ; the FH fix commit itself is **`ca18bd181`**; prior FH review was against `07ba98dae` / `c82d967d3`). Any commit strictly after `290ed5d8e` on this branch only cleans up WIP patch files and adds the `FK`/`FL`/`FM` review prompts and reconcile/handoff/index notes (zero code/card/manifest edits).
- **Zero production runs**: No Stage-0 UMA, DFT, or Materials Project runs have been executed.
- **Exact files under review & SHA-256 (at `290ed5d8e`)**:
  - `tools/doping/li2s_screen.py` — `e23f5a67218594a46eda660f8186eb3396c9fb0d16aee8a99b7d29f7cff406a3`
  - `tools/doping/li2s_doping_mutations.py` — `b3baf0bbf6db8e1d02de3c0b6b649ece2a5ef0a502cb880d99513675261fa3d1`
  - `tools/sei/build_neb_inputs.py` — `f2071ba85abb4acb032ac9586b961a4d4794419b15e7acfaa3283aaf89ee52c9`
  - `tools/sei/extract_gap.py` — `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` *(intentionally UNMODIFIED: pinned to `30d0933b...` by live `b2o3` Amendment 7 `run_b2o3_relax2_es_chain.sh` `FP_LIST`; all E4/QE 7.4.1 gap parsing and lineage guards live in `li2s_screen.py::_validate_pwscf_gap`)*
  - `tools/doping/li2s_orbits.py` — `9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095` *(unchanged since `07ba98dae`)*
  - `tools/cascade/dissolution_energy.py` — `59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa` *(unchanged)*
  - `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` — `5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777` *(appended `[폐기 — 2026-12-11 Q7 개정으로 대체]` deprecation marker to legacy §2 `"+U로 더 강해질 뿐"` sentence; all other historical keys intact)*
  - `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` — `814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b` *(unsealed template; `card.sha256` synced to updated card; 30 unfilled slots unchanged)*
- **Prior FH review & evidence archived at**: `kb/reviews/codex_FH_reply_li2s_cathode_doping_r2_2026_12_11.md` and `kb/reviews/codex_FH_evidence_2026_12_11/` (`fh_seal_checks`, `fh_gap_probes`, `fh_g1_probes`, `fh_plan`, `replay_fe`).

## 1. FH Finding → Fix Mapping (Before vs. After on All 5 FH Probe Scripts + 12 FE Probes)

| FH Finding | Code / Card Fix at `290ed5d8e` (`ca18bd181`) | Archived Probe Before (`07ba98dae`) → After (`290ed5d8e`) |
|---|---|---|
| **P0-1 · `B₀` seal E(V) refit check** (`li2s_screen.py`) | `manifest_missing` / `verify_sealed` require 7 finite `(V, E)` pairs matching `host.uma.prim_cell_A` × D11 `±6%`, re-fit Birch–Murnaghan via `fit_b0`, and verify stored `B0_GPa` and `V0_A3` against the refit within tight tolerance. | `fh_seal_checks`: 7V+6E & doubled `B0_GPa` sealed/verified → rejected (`ReadoutRefused`) |
| **P0-2 · G0 force array atom count / order / units** (`li2s_screen.py`) | `gate_g0` requires explicit `force_unit == 'eV/Å'` on both UMA and DFT payloads and binds every force array's length, species/atom ordering, and local-atom indices to its matched geometry record (rejects truncated 79-row arrays or missing units). | `fh_seal_checks`: 79-row truncated force pair (`pass=True`) & missing unit (`pass=True`) → both `pass=False` |
| **P0-3 · E4 wrapper QE 7.4.1 `verbosity='high'` dual k-table & k-mesh verification** (`li2s_screen.py`) | `_validate_pwscf_gap` separates `cart. coord.` and `cryst. coord.` k-point headers (no 2× double-counting on `verbosity='high'`), matches actual eigenvalue `k = (...)` blocks + weights against the target `4×4×4` Γ-centered mesh (rejects equal-count wrong paths), checks SCF Gaussian smearing vs NSCF `fixed` occupations, and delegates eigenvalue math to unmodified pinned `extract_gap.gap_from_text`. | `fh_gap_probes`: normal `verbosity='high'` 2-k rejected as 4-k → **accepted (`ok`)**; equal-count wrong k-path accepted → **rejected** |
| **P0-4 · Mandatory structure tables & `bfgs failed` rejection** (`li2s_screen.py`, `build_neb_inputs.py`) | `_validate_pwscf_gap` requires non-empty `nat`-atom structure + cell axes in BOTH SCF and NSCF (`None == None` forbidden). `build_neb_inputs.relaxed_rows` requires a positive `bfgs converged` marker inside the final `Program PWSCF` segment and explicitly rejects `bfgs failed` / `maximum number of steps` even when final coordinates + `JOB DONE` exist. | `fh_gap_probes`: missing both structure tables → **rejected**; `bfgs failed` + `JOB DONE` returning coords → **`ValueError` rejected** |
| **P1-5 · Q6 G0-derived Zr site delta & both-site E4 binding** (`li2s_screen.py`) | `cmd_readout` and `gate_g1` consume the verified Zr `8c−4b` energy difference directly from `gate_g0` (ignoring omitted/contradictory G1 duplicates) and require explicit `dgap_zr_8c` & `dgap_zr_4b` identification (`user_decision` whenever `|ΔE| < 0.10 eV/cell` and outcomes conflict or alternate site is missing). | `fh_g1_probes`: omitting duplicate `zr_site_delta_eV` flipped `user_decision → pass` (`stage2=['Mg']`) → **`user_decision` preserved, `stage2=[]`** |
| **P1-6 · Scoped owner decision, full G3 & two-cell G4 binding** (`li2s_screen.py`) | `verify_owner_decision` enforces target track (`li2s-cathode-doping`), action, and verdict context against `db/governance/decisions.json` (rejects unrelated active decision IDs). `readout`/`rank` require complete candidate G3 stress and complete both-cell (`small` + `big`) G4 re-evaluation or explicit per-candidate waiver before emitting non-empty `stage2`. | `fh_g1_probes`: foreign decision ID / missing candidate G3 / big-cell-less G4 yielding `stage2=['Mg']` → all **`stage2=[]`** |
| **P1-7 · Mandatory expected orbit / hop ID lists** (`li2s_screen.py`) | Production `pick_cstar` and `e3_summary` paths require explicit sealed expected orbit/hop ID lists (rejecting `None`/omission and missing planned IDs). | `fh_plan`: omitting planned IDs yielded `complete=True` / `ok` → **`ValueError` rejected** |
| **P2-8 · Card §2 legacy `"+U"` deprecation marker** (card + `manifest.json`) | Annotated legacy §2 `"+U로 더 강해질 뿐"` sentence with `[폐기 — 2026-12-11 Q7 개정으로 대체]` (PBE-only stop rule, no Stage-0 HSE); synced unsealed `manifest.json` `card.sha256`. | Card & unsealed `manifest.json` SHA synced; `validate_canonical` ✅ |

## 2. Local Verification Summary (at `290ed5d8e`)

- `li2s_orbits.py --selftest`: **40/40** · `li2s_screen.py --selftest`: **120/120** · `dissolution_energy.py --selftest`: **34/34** · `build_neb_inputs.py --selftest`: **137/137** · `extract_gap.py --selftest`: PASS (unmodified `30d0933b…`) · `b2o3_bo_dft_es.py --selftest`: **45/45** · `li2s_doping_mutations.py --selftest`: **18/18**.
- Targeted FH mutation suite (`li2s_doping_mutations.py`, 233 total mutants): **42/42 new+updated FH mutations RED** (0 green).
- Independent re-execution on `290ed5d8e` of all 5 FH probe scripts + 12 FE probes: `fh_seal_checks` 13/13 clean · `fh_gap_probes` 23/23 (0 mismatches) · `fh_g1_probes` 19/19 clean · `fh_plan` blocks missing planned IDs · `replay_fe` **12/12 blocked**.

## 3. Narrow Questions for This Re-Check

- **Q1**: Re-running your 5 FH probe scripts (`fh_seal_checks`, `fh_gap_probes`, `fh_g1_probes`, `fh_plan`, `replay_fe`) plus any targeted adversarial checks against the new R2 code at `290ed5d8e`, are all 4 P0, 3 P1, and 1 P2 findings cleanly closed with no new P0/P1 regressions?
- **Q2**: Does `_validate_pwscf_gap` cleanly accept genuine QE 7.4.1 `verbosity='high'` dual-coordinate k-tables on `4×4×4` Γ-centered meshes while still rejecting wrong k-paths, smearing/fixed mismatches, missing structure tables, and incomplete outputs — with `tools/sei/extract_gap.py` remaining byte-identical (`30d0933b…`)?
- **Q3**: Are `cmd_readout` / `gate_g1` / `verify_owner_decision` / `pick_cstar` / `e3_summary` airtight against missing-field bypasses, foreign decision IDs, partial G3/G4 records, and dropped candidate/hop IDs?
- **Q4**: Final verdict (**GO / conditional GO / NO-GO**) for filling the 30 manifest slots, sealing `manifest.json`, and launching Stage 0?

*Constraints: Do NOT run production UMA/DFT/MP jobs or modify repository branches. Reply concisely with: one-line verdict → P0–P3 findings (file:line, reproduction, minimal fix) → Q1–Q4 answers.*
