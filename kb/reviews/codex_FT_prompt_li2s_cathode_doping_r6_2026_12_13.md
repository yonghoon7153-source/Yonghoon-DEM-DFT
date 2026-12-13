---
title: "FT 프롬프트 — Li₂S 양극 도핑 봉인·0단계 진입 도구 (Codex FQ 수정 v6) 좁은 재확인 — 봉인·0단계 진입 GO 여부 (순위 전용 3건 분리 · 계산 0건)"
date: 2026-12-13
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, prompt, letter]
letter: FT
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (30칸 초안 GO · 봉인/0단계 NO-GO · P0 5 · P1 2 · codex_FT_reply_li2s_cathode_doping_r6_2026_12_13.md · 처분표 claude_FT_reconcile_li2s_cathode_doping_r6_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 거르기 (1저자 = 재민 · 계산 담당 = 사용자 · 계산 0건).
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FT_reply_li2s_cathode_doping_r6_2026_12_13.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **공식 봉인(`manifest.json` 30칸) 및 0단계 진입** ONLY (순위 전용 P1 3건은 사전에 분리 유지 · 리뷰 중 생산 UMA/DFT/MP 계산 금지).

---

**[Li₂S cathode doping · FQ narrow re-check (FT)] Verification of FQ P0-1..P0-3, P1 & P2 fixes — GO / NO-GO for sealing `manifest.json` and entering Stage 0 (post-Stage-0 ranking P1s deferred; 0 production runs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `7b6e3f5f8`** (`7b6e3f5f864df67711dd427a0e4f850b63f8bb1d` is the merged R5 code baseline across FR `09628a938`, FS `74502ec04`, and FQ `7b6e3f5f8`; prior FQ review was against `20ebe864c` / `02ab9fd49`). Any commit strictly after `7b6e3f5f8` on this branch only adds the `FT`/`FU`/`FV` prompts and reconcile/handoff/index records.
- **Exact scope**: Closing FQ `P0-1`, `P0-2`, `P0-3`, `P1`, and all 3 `P2` items. The 3 post-Stage-0 ranking P1 items remain intentionally deferred per FN/FQ Q3. Zero production UMA/DFT/MP runs have been executed.
- **Exact files under review & SHA-256 (at `7b6e3f5f8`)**:
  - `tools/doping/li2s_screen.py` — `6415277b733f37db03fd48b6537679247a28c971016d8e2aba99af64e04e5215` *(modified in `7b6e3f5f8`)*
  - `tools/doping/li2s_doping_mutations.py` — `c4a475fafbe377d48332483a036110f8d809649912f538cb31ae1d067ebb5d9c` *(modified in `7b6e3f5f8`)*
  - `tools/sei/build_neb_inputs.py` — `40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163` *(unchanged)*
  - `tools/sei/extract_gap.py` — `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` *(intentionally UNMODIFIED: pinned `30d0933b...`)*
  - `tools/doping/li2s_orbits.py` — `9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095` *(unchanged)*
  - `tools/cascade/dissolution_energy.py` — `59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa` *(unchanged)*
  - `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` — `5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777` *(unchanged)*
  - `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` — `814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b` *(unchanged unsealed 30-slot template)*
- **Prior FQ review & evidence archived at**: `kb/reviews/codex_FQ_reply_li2s_cathode_doping_r5_2026_12_13.md` and `kb/reviews/codex_FQ_evidence_2026_12_13/`.

## 1. FQ Finding → Fix Mapping (Before `42981c50d` → After `7b6e3f5f8`)

| FQ Finding | Code Fix at `7b6e3f5f8` | Archived Probe Before → After |
|---|---|---|
| **P0-1 · MP candidate set verification** (`li2s_screen.py`) | Re-runs `dissolution_energy.select_shell(docs, 0.10)` directly against raw MP docs during `mp-fill`, `manifest-check`, `manifest-seal`, and `verify_sealed`, asserting exact match with stored selected IDs. | `fq_seal_extra`: `shell_control` PASS (`verified=True`); `shell_omit_in_window`, `shell_omit_observed_min`, `shell_add_excluded`, `shell_change_selected_after_fill`, `shell_outside_docs` → **ALL blocked (`check=2, seal=2, verified=False`)** |
| **P0-2 · G0 occupied orbit, fixed dopant, vacancy move, DFT ground state & `site_check`** (`li2s_screen.py`) | Validates actual occupied Wyckoff orbit, physical structure identity (not hash strings alone), fixed dopant sites (`Cu`/`I`), allowed `far_site` vacancy move, DFT ground-state (`4b` vs `8c`) consistency on Zr NEB endpoints, and connects `site_check()` into `gate_g0`. | `fq_roles_extra`: `replace_second_by_cstar_keep_target_hash`, `same_copy_same_hash`, `release_changes_CuI_separation`, `lower_4b_both_neb_endpoints_still_8c` → **ALL `g0=False`** (`control` `g0=True`); `fq_site`: `0.00/0.99 Å` PASS, **`1.10/1.25 Å` (`reconstructed=True`) BLOCKED (`g0=False`)** |
| **P0-3 · G1 production E4 provenance & common undoped host** (`li2s_screen.py`) | Binds production `e4_gap_record` to sealed manifest SHA, G0 `C*` parent, permutation-invariant doped structure fingerprint (preserving strict atom-order checks for forces), distinct raw SCF/NSCF digests across `CuI`/`Zr 8c`/`Zr 4b`, and a shared common undoped host (rejecting self-subtraction & generic `gap_record` bypass). | `fq_roles_extra` & `fq_qe_extra`: `g1_correct_host_and_two_sites` & `control_opposite` **`user_decision`**; ALL 10 exploits (`g1_4b_subtract_itself`, `g1_4b_subtract_itself_with_parents`, `g1_two_8c_order_swap_only`, `g1_8c_retagged_different_paths_only`, `same_8c_two_dirs_minus_4b_fingerprint`, `same_8c_two_dirs_permute_two_Li_rows`, `same_CuI_outputs_reused_as_4b`, `wrong_grid_generic_gap_record_3cube_to_cli`, `wrong_parent_removed`, etc.) → **ALL `incomplete`** |
| **P1 · 6-species GBRV PP naming rule** (`li2s_screen.py`) | Applies the exact same `build_neb_inputs.GBRV_NAME` rule to all 6 species (`Li`, `S`, `Se`, `Cu`, `I`, `Zr`). | `fq_seal_extra`: `pp_control` (`zr_pbe_v1.4.uspp.F.UPF`) PASS; `pp_mixed_dir` (`Zr.pbe-spn-kjpaw.UPF`) → **`check=2, seal=2, verified=False`** |
| **P2 · 3 cleanups** (`li2s_screen.py`) | Sorts `volumes_A3`, `energies_eV`, and `volume_fractions` together on reversed E(V) input; rejects duplicate JSON keys via `object_pairs_hook`; eliminates relative `lineage_dir` false positives while keeping absolute path/output deduplication. | `fq_seal_extra`: `b0_pairs_descending` `fractions == true_fractions`, `duplicate_key_after_seal` rejected (`ValueError` / `check=2, verified=False`); `fq_controls`: `relative_dir_collision` `{'relative': 'pass', 'absolute': 'pass'}` |

## 2. Local Verification Summary (at `7b6e3f5f8`)

- Tool selftests (6/6 PASS): `li2s_orbits` **40/40** · `li2s_screen` **141/141** · `li2s_doping_mutations` **20/20** · `build_neb_inputs` **140/140** · `extract_gap` **PASS** (byte-identical `30d0933b…`) · `dissolution_energy` **34/34**.
- Targeted mutations (**104/104 RED · `expected_fail=104, exception=0, green=0`**): `FQ` 31 + `FN` 36 + `FK` 32 + 5 baseline indices (`10, 11, 61, 62, 63`).
- Regression probes: `fn_g0` `rc=0`, `fn_qe` `rc=0`, `fn_manifest` (`is not` deepcopy copy) `rc=0`, `fk_qe_probe` (`mismatches=[]`, 17 rejected), `replay_fe` **12/12**; `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.
- Note on FQ P3 wording correction: `fn_manifest.py` line 64 uses the pre-deepcopy alias assertion (verified via the `is not` copy), and `derived_CuI_E2` in `fn_g0` exceeds the E2 tolerance by design (verified via `fq_controls` inside/outside pair).

## 3. Narrow Questions for This Re-Check

- **Q1 (FQ P0-1..P0-3, P1 & P2 closure)**: Re-running `fq_seal_extra`, `fq_roles_extra`, `fq_qe_extra`, `fq_site`, `fq_controls`, and historical controls against `7b6e3f5f8`, are all 4 FQ blocking items (plus the 3 P2 cleanups) cleanly closed with `tools/sei/extract_gap.py` preserved byte-identical?
- **Q2 (Launch verdict)**: Keeping the 3 post-Stage-0 ranking P1 items deferred to pre-ranking, what is the verdict for **(a) filling & officially sealing the 30-slot `manifest.json`** and **(b) entering Stage-0 production calculations**?
- **Q3**: If NO-GO or conditional GO, list exact `file:line`, minimal reproduction, and minimal fix.

*Constraints: Do NOT launch any production UMA, DFT, or Materials Project runs, and do NOT modify the repository. Reply concisely with: one-line verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
