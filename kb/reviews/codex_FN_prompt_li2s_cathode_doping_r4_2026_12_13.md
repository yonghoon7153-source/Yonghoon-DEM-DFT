---
title: "FN 프롬프트 — Li₂S 양극 도핑 0단계 도구 (Codex FK NO-GO 수정 v4) 좁은 재확인 — 봉인·0단계 진입 GO 여부 (계산 0건)"
date: 2026-12-13
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, prompt, letter]
letter: FN
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (NO-GO · 30칸 미봉인 초안 GO · 봉인/0단계 보류 · P0 4 · P1 5 · codex_FN_reply_li2s_cathode_doping_r4_2026_12_13.md · 처분표 claude_FN_reconcile_li2s_cathode_doping_r4_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 거르기 (1저자 = 재민 · 계산 담당 = 사용자 · 계산 0건).
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FN_reply_li2s_cathode_doping_r4_2026_12_13.md` 로 원문 보존.
> ⚠ GO 가 와도 30칸 채움 → 봉인 뒤 0단계 발사 (리뷰 중 생산 UMA/DFT/MP 계산 금지).

---

**[Li₂S cathode doping · FK narrow re-check (FN)] Verification of FK NO-GO fixes — GO / NO-GO for sealing `manifest.json` and entering Stage 0 (0 production runs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `987bf17d1`** (`987bf17d19618887ac96edeb4e054c04b802f9a2` is the merged R3 code baseline across FK/FL/FM; the FK fix commit itself is **`1a3db024c`**; prior FK review was against `290ed5d8e` / `b5416097e`). Any commit strictly after `987bf17d1` on this branch only adds the `FN`/`FO`/`FP` prompts and reconcile/handoff/index records (zero code/card/manifest edits).
- **Zero production runs**: No Stage-0 UMA, DFT, or Materials Project runs have been executed.
- **Exact files under review & SHA-256 (at `987bf17d1`)**:
  - `tools/doping/li2s_screen.py` — `d2e320fafec27ab8a8c1804934ff67d70e958deefacfe3efec5bfecd4e787e87`
  - `tools/doping/li2s_doping_mutations.py` — `5a50b192ae7ad6c1210e500ee26332863e7d2acee9013044c892ff23141515c3`
  - `tools/sei/build_neb_inputs.py` — `40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163`
  - `tools/sei/extract_gap.py` — `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` *(intentionally UNMODIFIED: pinned to `30d0933b...` by live `b2o3` Amendment 7 `run_b2o3_relax2_es_chain.sh` `FP_LIST`)*
  - `tools/doping/li2s_orbits.py` — `9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095` *(unchanged)*
  - `tools/cascade/dissolution_energy.py` — `59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa` *(unchanged)*
  - `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` — `5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777` *(unchanged)*
  - `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` — `814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b` *(unchanged unsealed template; 30 empty slots)*
- **Prior FK review & evidence archived at**: `kb/reviews/codex_FK_reply_li2s_cathode_doping_r3_2026_12_13.md` and `kb/reviews/codex_FK_evidence_2026_12_13/`.

## 1. FK Finding → Fix Mapping (Before vs. After on All 5 FK Probes)

| FK Finding | Code Fix at `987bf17d1` (`1a3db024c`) | Archived Probe Before (`b5416097e`) → After (`987bf17d1`) |
|---|---|---|
| **P0-1 · Zr `C*` 2-row direct site delta (D08)** (`li2s_screen.py`) | `gate_g0` criterion ③ computes BOTH UMA and DFT Zr `8c - 4b` directly from G0① `rel_energy_groups['Zr']` `('8c','cstar')` and `('4b','cstar')` rows and rejects if either row is missing or if standalone `zr_8c_minus_4b` contradicts the 2-row delta; `gate_g1` removes fallback when G0 criterion ③ is absent. | `fk_seal_extra` (`D08_near_Cstar_stale_dft_delta_only`) & `fk_rank` (`only_change_g0_dft_duplicate_keep_cstar`): `G0: true, G1: pass, stage2: ['Mg']` → **`G0: false, G1: not_evaluated, stage2: []`** |
| **P0-2 · D07 local force set recomputation & atom/coord/site matching** (`li2s_screen.py`) | Requires explicit `symbols`, matched UMA/DFT `positions`, `smap`, `dopant_sites`, and `vacancy_sites` (including explicit `[]` for 0 vacancies) validated against `O.Cell(3)` occupancy; unconditionally recomputes D07 `local_atoms` from geometry/site map and rejects mismatched `local_idx`. | `fk_seal_extra`: `Se_bad_subset_omit_empty_vacancy_list` & `Li_swap_DFT_no_coords`: `G0: true` → **`G0: false`** (`Se_shell_control` & `positive_control` PASS) |
| **P0-3 · SCF/NSCF eigenvalue finiteness (`NaN`)** (`li2s_screen.py`) | Checks `math.isfinite` on every parsed SCF/NSCF eigenvalue before invoking unmodified `extract_gap.gap_from_text`, and checks finiteness on returned `vbm`, `cbm`, `gap`, `nelec`, `cbm-vbm`, `qe_homo`/`qe_lumo`. | `fk_qe_probe`: `nan_in_place_of_crossing_scf_vbm` `ok` → **`failed`** |
| **P0-4 · 36-k reciprocal-lattice canonicalization, unique points & multiplicities** (`li2s_screen.py`) | Defaults `expected_degauss_scf=0.005` Ry and `expected_kshift_nscf=(0,0,0)`; canonicalizes crystal k-points modulo $\mathbb{Z}^3$ into `[0,1)^3`; derives crystal point group from parsed `axes`+`tau` and checks unique orbit representatives + exact per-point multiplicities across valid QE reduction modes (`full_tr`/`spatial`/`tr_only`/`none`), preserving genuine QE 7.4.1 64-pt & 36-pt dual tables. | `fk_qe_probe`: `rejected_as_expected: 10, mismatches: 7` → **`rejected_as_expected: 17, mismatches: []`**; `fk_qe_full` (64 & 36): **100% PASS** |
| **P1-5 · Seal vs canonical fixed plans** (`li2s_screen.py`) | Restricts `set_field`/`manifest-set` to the 30 fillable `REQUIRED_FIELDS` + `mp_snapshot.legacy_ids`; `manifest_missing`/`verify_sealed` cross-check fixed plans (`enumeration`/`roster` incl. `Al 4b`, `qe` `4×4×4`/`0.005`, `uma_neb`, `uma_relax`, `g0_selection`, `g2`, `ranking_rule`, `host.dft`, `pseudopotentials`, `open_decisions`) against canonical defaults. | `fk_plan_cli`: `omit_Al_4b`, `wrong_4x4x4`, `wrong_width`, `bad_threshold`: `verified=true` → **all `set_rc=2, verified=false`** (`control` `verified=true` PASS) |
| **P1-6 · Strictly positive finite `B₀` and `V₀`** (`li2s_screen.py`) | `fit_b0`, `manifest_missing`, and `e1_record` require both refitted and stored `B0_GPa > 0` and `V0_A3 > 0` (finite). | `fk_seal_extra`: `B0_non_minimum_seals` `true` → **rejected (`ValueError` / `false`)** |
| **P1-7 · Remove G1 untagged site guessing** (`li2s_screen.py`) | Removed positional fallback; requires explicit `site` matching key and distinct structure provenance between `8c` and `4b`. | `fk_rank`: `same_duplicate_minus_site` & `duplicate_both_untagged`: `pass, ['Mg']` → **`incomplete, []`** |
| **P1-8 · Relative vs absolute QE save path** (`li2s_screen.py`) | Preserves leading `/` in `_norm_save_dir`, supports explicit `scf_cwd`/`nscf_cwd`, and rejects `./tmp/si.save` vs `/tmp/si.save`. | `fk_qe_probe`: `absolute_read_relative_write` `ok` → **`failed`** |
| **P1-9 · `NaN`/`Inf` final coordinates in `build_neb_inputs.py`** | `_atomic_rows` enforces `math.isfinite` on all 3 coordinate components, rejecting `NaN`/`Inf` even when `bfgs converged` and `JOB DONE` are present. | `fk_qe_probe`: `relax_nan_coord` `ok` → **`failed`** (`build_neb_inputs` 140/140) |
| **P1-10 & P1-11 · Strict ranking completeness, `escape_present`, stress, `bool`, scoped G4 waiver** (`li2s_screen.py`) | Enforces full manifest roster/state uniqueness, canonical orbit/C*-hop verification, strict `bool` for `escape_present`/`g3_444_verified`/`g4_redo_completed`/`results_seen`, finite 6-component or symmetric 3×3 stress, and candidate/item-scoped G4 waivers. | `fk_plan_cli` (`post_seal_cli` 7/7) & `fk_rank` (`cli` all `[]`, `G4_Ca_seen_True: []`, `G3/G4_Mg_seen_True: ['Mg']`) — **100% clean** |
| **P2-12 · Mutation harness expected-fail vs exception split** (`li2s_doping_mutations.py`) | Added `classify_red` separating `expected_fail` vs `exception` vs `green`, repaired the 4 crashing FH mutations, and added 32 targeted FK mutations. | Targeted FK+FH suite: **78/78 RED (`expected_fail=78, exception=0`)** |

## 2. Local Verification Summary (at `987bf17d1`)

- Selftests: `li2s_orbits` **40/40** · `li2s_screen` **132/132** · `dissolution_energy` **34/34** · `build_neb_inputs` **140/140** · `extract_gap` PASS (`30d0933b…` unmodified) · `b2o3_bo_dft_es` **45/45** · `li2s_doping_mutations` **19/19**.
- Targeted mutations: **78/78 RED (`expected_fail=78, exception=0`)** including all 32 new FK mutations and all 33 FH mutations (0 crashes); full `screen`+`neb` **228/228 RED**.
- All 5 FK probes (`fk_qe_probe` 17/17 `mismatches=[]`, `fk_qe_full` 64 & 36 PASS, `fk_seal_extra`, `fk_plan_cli`, `fk_rank`) + `replay_fe` **12/12** independently verified on `987bf17d1`.

## 3. Narrow Questions for This Re-Check

- **Q1**: Re-running your 5 FK probe scripts (`fk_qe_probe`, `fk_qe_full`, `fk_seal_extra`, `fk_plan_cli`, `fk_rank`) plus targeted regression/adversarial checks at `987bf17d1`, are all 4 P0, 7 P1, and 1 P2 findings cleanly closed with zero new P0/P1 regressions?
- **Q2**: Are the three FK minimum clearance gates satisfied: ① pre-seal (fixed plans + positive `B₀`), ② pre-Stage-0 (D07 local set, D08 2-row delta, G1 site provenance, QE k-grid/finiteness/path, `extract_gap.py` unchanged `30d0933b…`), and ③ pre-ranking (roster/state/hop/stress/bool/scoped G4 waiver)?
- **Q3**: Final verdict (**GO / conditional GO / NO-GO**) for filling the 30 manifest slots, sealing `manifest.json`, and launching Stage 0?

*Constraints: Do NOT run production UMA/DFT/MP jobs or modify repository branches. Reply concisely with: one-line verdict → P0–P3 findings (if any, file:line, reproduction, minimal fix) → Q1–Q3 answers.*
