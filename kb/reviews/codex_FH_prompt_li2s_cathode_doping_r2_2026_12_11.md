---
title: "FH 프롬프트 — Li₂S 양극 도핑 0단계 도구 · 카드 문구 정리 (Codex FE NO-GO 수정 v2) 좁은 재확인 — 30칸 채움·봉인·0단계 진입 GO 여부 (계산 0건)"
date: 2026-12-11
updated: 2026-12-11
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, prompt, letter]
letter: FH
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 회신 수령 2026-12-11 (NO-GO · 30칸 입력 GO · 봉인/Stage 0 보류 · P0 4 · P1 3 · P2 1 · codex_FH_reply_li2s_cathode_doping_r2_2026_12_11.md · 처분표 claude_FH_reconcile_li2s_cathode_doping_r2_2026_12_11.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 거르기 (1저자 = 재민 · 계산 담당 = 사용자 · 계산 0건).
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FH_reply_li2s_cathode_doping_r2_2026_12_11.md` 로 원문 보존.
> ⚠ GO 가 와도 30칸 채움 → 봉인 뒤 0단계 발사 (리뷰 중 생산 UMA/DFT/MP 계산 금지).

---

**[Li₂S cathode doping · FE narrow re-check (FH)] Verification of FE NO-GO fixes + pre-run wording clarifications — GO / NO-GO for filling 30 manifest slots, sealing, and entering Stage 0 (0 production runs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `07ba98dae`** (`07ba98dae4cc6b41a3f05adcca3167122cb9fc6e` — fixes in `1121cebc5` + pre-run wording & Q6 code hook in `07ba98dae`; prior FE review was against `9679adb0f`). Any commit strictly after `07ba98dae` on this branch only adds the `FH`/`FI`/`FJ` review prompts and index/handoff notes (zero code/card/manifest edits).
- **Zero production runs**: No Stage-0 UMA, DFT, or Materials Project runs have been executed.
- **Exact files under review & SHA-256 (at `07ba98dae`)**:
  - `tools/doping/li2s_screen.py` — `27290b973fd0921ad928a1cdfa0293c9376f53ce848f0ac10b986cb6ce4cc251`
  - `tools/doping/li2s_orbits.py` — `9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095`
  - `tools/doping/li2s_doping_mutations.py` — `7b5d7cb97a4a93ebfb54a45cea5dea21805f19c1cb921b618f0621a961ad4b8b`
  - `tools/sei/build_neb_inputs.py` — `3831bc0d4acbf8326dcb6bbec4519f858e5c8e66a960e2f018cd8a2f51edacd6` *(corrected path from FE prompt typo)*
  - `tools/cascade/dissolution_energy.py` — `59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa` *(unchanged; corrected path from FE prompt typo)*
  - `tools/sei/extract_gap.py` — `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` *(intentionally UNMODIFIED: pinned to `30d0933b...` by active `b2o3` Amendment 7 `run_b2o3_relax2_es_chain.sh` `FP_LIST`; all P0-4 strict PWSCF gap & SCF↔NSCF lineage checks were moved into `li2s_screen.py::_validate_pwscf_gap` wrapping unmodified `extract_gap.gap_from_text`)*
  - `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` — `1412e61eb24df61a6c60e236c3bd242471aadc7fac5245fd9149aa1d0aca4c67` *(appended owner-ratified 2026-12-11 pre-run wording addendum `⏩_문구_정리_2026_12_11_결과_전` for Q4/Q6/Q7; all historical keys unchanged)*
  - `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` — `6efb1d47b59a3a98b9fc2ac97cca821a795c5436c342555142f127ded8e10c52` *(unsealed template; `card.sha256` synced to updated card; all D01–D16 choices and 30 unfilled slots unchanged)*
- **Original FE review & evidence archived at**: `kb/reviews/codex_FE_reply_li2s_cathode_doping_card_2026_12_11.md` and `kb/reviews/codex_FE_evidence_2026_12_11/review_probes.py.txt`.

## 1. FE Finding → Fix Mapping (Before vs. After on All 12 Probes)

| FE Finding | Code / Card Fix at `07ba98dae` | Original Probe (`review_probes.py.txt`) Before → After |
|---|---|---|
| **P0-1 · G0 sample/unit/role** (`li2s_screen.py`) | `gate_g0` enforces both `CuI` and `Zr` relative-energy groups, matching `eV/cell` units on both UMA and DFT, all ratified D07 11 forward + 8 reverse force roles, geometry-hash + local-atom consistency, and explicit deduplicated denominator when a geometry legitimately shares roles. | `G0_subset_wrong_DFT_unit`: `passed=True` → `passed=False` (C1 & C2 fail/None on missing `Zr`, wrong DFT unit, and missing 18 D07 roles) |
| **P0-2 · Seal vs ratified & `b0-fit`** (`li2s_screen.py`) | `manifest_missing` verifies both active governance decisions (`D-2026-12-08-li2s-cathode-doping-screen`, `D-2026-12-08-li2s-cathode-doping-amend1-open-decisions`), all 16 D01–D16 keys/ratified values, `manifest.thresholds == THRESH`, and D11 volume schedule. `fit_b0` / CLI `b0-fit` validates actual volumes against `host.uma.prim_cell_A` and D11 (`±6%`). | `seal_nonratified`: `accepted=True` → `ReadoutRefused`; `B0_mislabeled_schedule`: `rc=0` (±3% labeled ±6%) → `rc=2` rejected, manifest unchanged |
| **P0-3 · Structure / orbit / NEB / QE composition** (`li2s_screen.py`, `build_neb_inputs.py`) | `site_check(..., symbols=...)` checks species-specific host sublattice occupancy (detects Li↔S antisite swaps). `pick_cstar` rejects duplicate `orbit_id` and validates expected orbit coverage. `neb_profile` requires full image coordinates (`positions=None` → `failed`), moving-atom & endpoint correspondence, and finite spectator displacement. `neutral_cell_inputs` makes `target_formula` mandatory and rejects stoichiometry mismatch before writing any file. | `host_antisite`: `reconstructed=False, ok` → `reconstructed=True, flagged`; `duplicate_orbit`: accepted → `ValueError`; `NEB_without_images`: `ok` → `failed`; `QE_parity_without_composition`: wrote `Li52S27Zr` → `ValueError`, no files written |
| **P0-4 · Incomplete QE outputs** (`li2s_screen.py`, `build_neb_inputs.py`) | `li2s_screen._validate_pwscf_gap` isolates only the final `Program PWSCF` segment, enforces `JOB DONE`, absence of `convergence NOT achieved` / `Error in routine`, role (`scf` vs `nscf`), fixed-occ (no smearing in `nscf`), declared vs actual k-block & band counts, and SCF↔NSCF lineage (`nat`, cell volume, structure fingerprint, `save_dir == read_dir`), then delegates eigenvalue extraction to unmodified pinned `extract_gap.gap_from_text(seg)`. `build_neb_inputs.relaxed_rows` inspects only the final `Program PWSCF` segment requiring `Begin/End final coordinates`, `bfgs converged`, and `JOB DONE`. | `incomplete_nscf`: `ok` → `failed`; `incomplete_final_segment`: `got_coords=True` → `ValueError` |
| **P1-1 · 3³→4³ embedding & G4 far KRA** (`li2s_orbits.py`, `li2s_screen.py`) | `embed` canonicalizes 3³→4³ vacancy clusters with cluster-wide periodic-boundary minimum-image tie resolution so all symmetry-equivalent 3³ representatives map to the exact same 4³ orbit. `gate_g4` evaluates `far_KRA` independently under `D13=both` even when `E3_escape_min` is `undefined`. | `G4_embeddings`: `V001.003.009 [32,32,32]` vs `V001.003.005 [8,24,32]` → identical `V001.003.005 [8,24,32]`; `G4_without_escape`: `far=None, redo=[]` → `far=True, redo=['far_KRA']` |
| **P1-2 · Unapproved / missing-G4 `stage2`** (`li2s_screen.py`) | `stage1_allowed` rejects bare `'proceed'` strings and requires an active owner decision record verified in `db/governance/decisions.json`. `readout`/`rank` clears actionable `stage2=[]` whenever G0/G1 fails, `user_decision_required` is unresolved, or G3/G4 checks/waivers are missing. | `readout_without_owner_or_G4`: `stage2=['Mg']` → `stage2=[]` (both on broken G0 and on passing G0+G1 with unresolved Se tier 3 / missing G4) |
| **Pre-run wording Q4 / Q6 / Q7** (card + `li2s_screen.py`) | Owner ratified 2026-12-11 (`⏩_문구_정리_2026_12_11_결과_전`): **Q4** G0 E1 scoped to *"method agreement on the fixed decomposition reaction (UMA-selected phases)"* (6-job cap retained); **Q6** near-degenerate Zr 8c/4b (`|ΔE| < 0.10 eV/cell`) + opposite E4 widening outcomes → `user_decision` (enforced in `gate_g1(..., dgap_zr_alt=..., zr_site_delta_eV=...)` + `cmd_readout`); **Q7** `"+U strengthens widening"` removed → explicit PBE-only stop policy (no Stage-0 HSE). | New `gate_g1` Q6 selftests (`112/112`) and mutation (`G1 Q6`) verified RED |

## 2. Local Verification Summary (at `07ba98dae`)

- `li2s_orbits.py --selftest`: **40/40** · `li2s_screen.py --selftest`: **112/112** · `dissolution_energy.py --selftest`: **34/34** · `build_neb_inputs.py --selftest`: **133/133** · `extract_gap.py --selftest`: PASS (unmodified) · `b2o3_bo_dft_es.py --selftest`: **45/45** · `li2s_doping_mutations.py --selftest`: **18/18**.
- Full mutation suite (`li2s_doping_mutations.py`): **198/198 RED** (`orbits 20 · screen 143 · dissolution 12 · neb 23`, 0 green).
- Independent re-execution of all 12 FE probes: **12/12 blocked / invariant**.

## 3. Narrow Questions for This Re-Check

- **Q1**: Re-running your 12 FE probes (and any targeted adversarial variants against the new fixes), are all 4 P0 and 2 P1 code defects cleanly closed without introducing new P0/P1 regressions?
- **Q2**: Is moving P0-4 strict PWSCF gap & SCF↔NSCF lineage validation into `li2s_screen.py::_validate_pwscf_gap` (leaving pinned `tools/sei/extract_gap.py` unmodified for the live `b2o3` chain) airtight, or is there any bypass path?
- **Q3**: Do the owner-ratified pre-run wording clarifications (Q4 fixed-decomposition scope, Q6 near-degenerate Zr 8c/4b `user_decision` in both card and `gate_g1`, Q7 PBE-only stop rule) close the remaining FE P1 wording items?
- **Q4**: Final verdict (**GO / conditional GO / NO-GO**) for proceeding to fill the 30 machine/MP/B0 slots, seal `manifest.json`, and start Stage 0?

*Constraints: Do NOT run production UMA/DFT/MP jobs or modify repository branches. Reply concisely with: one-line verdict → P0–P3 findings (file:line, reproduction, minimal fix) → Q1–Q4 answers.*
