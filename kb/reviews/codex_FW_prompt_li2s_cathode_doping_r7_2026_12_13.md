---
title: "FW 프롬프트 — Li₂S 양극 도핑 봉인·0단계 진입 도구 (Codex FT 수정 v7) 좁은 재확인 — 봉인·0단계 진입 GO 여부 (순위 전용 3건 분리 · 계산 0건)"
date: 2026-12-13
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, prompt, letter]
letter: FW
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 회신 수령 2026-12-14 (30칸 초안 GO · 봉인/0단계 NO-GO · FT 4/8 완전해제 · P0 4 · P1 1 · P2 1 · codex_FW_reply_li2s_cathode_doping_r7_2026_12_13.md · 처분표 claude_FW_reconcile_li2s_cathode_doping_r7_2026_12_14.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 거르기 (1저자 = 재민 · 계산 담당 = 사용자 · 계산 0건).
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FW_reply_li2s_cathode_doping_r7_2026_12_13.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **공식 봉인(`manifest.json` 30칸) 및 0단계 진입** ONLY (순위 전용 P1 3건은 사전에 분리 유지 · `extract_gap.py` 불변 · 리뷰 중 생산 UMA/DFT/MP 계산 금지).

---

**[Li₂S cathode doping · FT narrow re-check (FW)] Verification of all FT P0-1..P0-5, P1-1..P1-2 & P2 fixes — GO / NO-GO for official sealing of `manifest.json` and entering Stage 0 (post-Stage-0 ranking P1s deferred; 0 production runs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `b20cbf1c7`** (`b20cbf1c7e6a5eec48d4ecb2f7fd8b5843752b2b` is the merged R6 code baseline across FV `a85874935`, FU `9a89eab22`, and FT `b20cbf1c7`; prior FT review was against `7b6e3f5f8` / `cb9ee792e`). Any commit strictly after `b20cbf1c7` on this branch only adds the `FW`/`FX`/`FY` prompts and reconcile/handoff/index records.
- **Exact scope**: Closing all 8 FT findings (`P0-1..P0-5`, `P1-1..P1-2`, `P2`). Pre-registered thresholds and the 3 post-Stage-0 ranking P1 items remain unchanged/deferred. Zero production UMA/DFT/MP runs have been executed.
- **Exact files under review & SHA-256 (at `b20cbf1c7`)**:
  - `tools/doping/li2s_screen.py` — `82ec85f97880ec4a0c81be1bd751052505d8e2ec2f8899ce29011f0f3d8e3f36` *(modified in `b20cbf1c7`)*
  - `tools/doping/li2s_doping_mutations.py` — `f6d7ed2dd4a77bcb36f48fcc99b3fd7471626088aeb052a4d882b2e6e7606ec9` *(modified in `b20cbf1c7`)*
  - `tools/sei/build_neb_inputs.py` — `40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163` *(unchanged)*
  - `tools/sei/extract_gap.py` — `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` *(intentionally UNMODIFIED: pinned `30d0933b…`)*
  - `tools/doping/li2s_orbits.py` — `9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095` *(unchanged)*
  - `tools/cascade/dissolution_energy.py` — `59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa` *(unchanged)*
  - `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` — `5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777` *(unchanged)*
  - `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` — `814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b` *(unchanged unsealed 30-slot template)*
- **Prior FT review & evidence archived at**: `kb/reviews/codex_FT_reply_li2s_cathode_doping_r6_2026_12_13.md` and `kb/reviews/codex_FT_evidence_2026_12_13/`.

## 1. FT Finding → Fix Mapping (Before `d98811057` → After `b20cbf1c7`)

| FT Finding | Code Fix at `b20cbf1c7` (`b20cbf1c7`) | Archived Probe Before → After |
|---|---|---|
| **P0-1 · MP raw source, JSON `null`, subsystems, `n_docs`, date/version & post-`mp-fill` tamper** (`li2s_screen.py`) | Separates raw file SHA-256 from JSON load and explicitly rejects `null`/non-dict raw manifest; validates expected subsystems (`chemsys_subsystems`, no omissions/duplicates), strict integer `n_docs == len(docs)`, empty `missing`/`errors`, `formula_pretty` elements ⊆ chemical system, `query_date`/`db_version` match, and re-derives per-system docs + `select_shell(docs, 0.10)`. `mp-fill` stores non-editable `source_binding_sha256` blocking post-fill `manifest-set` mutation of `entries`/`date`/`version` (while keeping `id_migration_note` editable). Adds `verify_official_seal()` & `--official`. | `ft_seal.py` verbatim: `mp.control` **`default=True, explicit_raw=True`**; `selected_only`, `stale_entries_from_other_snapshot`, `changed_docs_same_ids`, `raw_subsystem_missing`, `raw_subsystem_wrong_chemistry`, `raw_n_docs_mismatch`, `stale_date_version` → **ALL `default=False, explicit_raw=False`**; `raw_null` → **`explicit_raw=False` (`check=2, seal=2`)**; `b0_shuffle` PASS |
| **P0-2 · G0⑥ directed 1st→2nd shell escape hop & endpoint binding** (`li2s_screen.py`) | Enforces exact single disappeared & single created vacancy (`len(left)==len(right)==1`), withholds when `O.escape_hops` is empty, verifies `<100>` nearest-neighbor and directed 1st→2nd shell membership in `escape_hops` under initial stabilizer (`config_stabilizer`) + ratified D04, and binds `E3_escape[k]` endpoint hashes to the UMA-lowest escape hop. Updates built-in `_g0_fixture()` to valid 1st→2nd shell escape hops (`CuI 28→6`, `Zr8c [1,2,28]→[1,2,6]`). | `ft_g0.py` (see note below on line 48) + explicit `empty_escape_hops` test: `allowed_control` **`g0=True`**; `empty_escape_hops`, `three_vacancies_moved`, `non_nn_jump` (`CuI 28→1`), `nn_wrong_shell` (`Zr [1,2,28]→[1,2,25]`), `wrong_hash_negative` → **ALL `g0=False`** |
| **P0-3 · G1 physical cell size & CuI parent check** (`li2s_screen.py`) | Verifies `alat³·|det(axes)|` vs reported unit-cell volume, converts axes/tau to physical Å, hashes physical `axes_A` & `vol_A3` while keeping same-species atom permutation invariance, checks physical cell against G0 role cells for both `undoped` and doped roles, and verifies `CuI` E4 parent against `e4_parents['CuI']` (`CuI_cstar`). | `ft_g1.py` verbatim: `control`, `z4_same_species_reorder` **`pass`**; `z4_scf_nscf_dilated`, `common_host_scf_nscf_dilated`, `cu_cross_parent_z4` → **ALL `incomplete`**.<br>`ft_bridge.py`: `z4_narrow_1.05`, `host_wider_1.05`, `z4_opposite_larger` → **ALL `incomplete`** (`nominal_opposite`, `nominal_opposite_Li_row_swap` **`user_decision`**) |
| **P0-4 · E4 original status/flags consistency** (`li2s_screen.py`) | Authenticates `raw_cbm_minus_vbm_eV` & `scf_cbm_minus_vbm_eV` in `e4_provenance_sha256`, verifies each E4 record against raw metallic state, and re-derives differential status/flags/value in `dgap_record` check, returning `incomplete` on any contradiction. | `ft_g1.py`: `boundary_high_spurious_metallic_host` → **`incomplete`**.<br>`ft_bridge.py`: `above` **`close`**, `above_with_stale_flag` → **`incomplete`** |
| **P0-5 · Exact Decimal `0.10 eV` boundary & G0③/G1 complementarity** (`li2s_screen.py`) | Computes `cbm - vbm` and all G0/G1 differences & boundary comparisons via exact `Decimal` (`_to_dec`, `_dec_sub`, `_dec_cmp`, `_g0_3_tested`, `_g1_zr_near = not _g0_3_tested`) without modifying `extract_gap.py` or any pre-registered threshold. | `ft_g1.py`: `boundary_low` `pass (0.0999)`, **`boundary_equal_A` & `boundary_equal_B` BOTH `close (0.1)`**, `boundary_high` `close (0.1001)`.<br>`ft_bridge.py`: **`threshold_A` & `threshold_B` BOTH `close`**; **`sign_test.case_A` & `case_B` BOTH `tested=True, g0_pass=False, delta=-0.1`** |
| **P1-1 · PP pure basename & actual generator file SHA** (`li2s_screen.py`) | Rejects `/`, `\`, drive prefixes, or non-pure basenames across all 6 PP species in `manifest_missing` & `pp-fill`, verifying SHA at `os.path.join(pseudo_dir, pfn)` (identical to `build_neb_inputs.py`). | `ft_seal.py` `zr_basename_isolation`: `zr_pbe_v1.4.uspp.F.UPF` **`default=True`**; `other/zr_pbe_v1.4.uspp.F.UPF` → **`default=False, zr_err=True`**; `Zr.pbe-spn-kjpaw.UPF` **`default=False`** |
| **P1-2 · Same-family `C*` vs second UMA ordering** (`li2s_screen.py`) | Enforces `_to_dec(second['uma']) >= _to_dec(cstar['uma'])` within each family/state (`CuI`, `Zr 8c`, `Zr 4b`) in G0①. | `ft_g0.py`: `same_family_second_lower_than_cstar` → **`g0=False` (`criteria['1']=None`)** |
| **P2 · QE 7-decimal rounding equivalence** (`li2s_screen.py`) | `_structures_physically_equivalent()` checks physical cell vectors/lengths/volume first, then permutation- & translation-invariant element-wise PBC minimum-image distance within `1e-5 Å`. | `ft_bridge.py`: `same_structure_rounded_tau` (`max_tau_rounding_A=5.93e-7 Å`) `incomplete` → **`user_decision`** (while genuine atom shifts and cell dilations remain `incomplete`) |

## 2. Local Verification Summary (at `b20cbf1c7`, merged FV+FU+FT)

- All 6 tool selftests: `li2s_screen` **144/144** · `li2s_doping_mutations` **20/20** · `li2s_orbits` **40/40** · `build_neb_inputs` **140/140** · `extract_gap` **PASS** (`30d0933b…` unchanged) · `dissolution_energy` **34/34**.
- Core mutation suite (`FK` 32 + `FN` 36 + `FQ` 31 + `FT` 29 + `screen` indices `10,11,61,62,63` 5): **133/133 `expected_fail` (100%)**, `exception=0`, `green=0`.
- Historical regressions: `replay_fe` **12/12**, `fk_qe_probe` **17/17 (`mismatches=[]`)**, `fn_manifest_deepcopy`, `fn_g0`, `fn_qe`, `fq_controls`, `fq_site`, `fq_seal_caught` all `rc=0`; `validate_canonical` ✅ (248 decisions), `convention_check` 0 violations.
- Transparency notes on legacy fixtures:
  1. `ft_g0.py:48` asserted `n_escape == 0` on the old buggy `_g0_fixture()`; because `_g0_fixture()` now contains valid 1st→2nd shell escape hops, line 48 expects the fixed `n_escape >= 1` (and empty-hop withholding is verified directly on the old `V=(1,)`/`V=(1,2,3)` geometry).
  2. Legacy `fq_qe_extra` / `fq_roles_extra` G1 controls hardcoded non-physical `alat=10.0000 a.u.` (≈ 5.29 Å vs physical 12.13 Å), so P0-3 now intentionally marks those legacy G1 controls `incomplete` while physical-cell `ft_g1.py` and `ft_bridge.py` pass.

## 3. Narrow Questions for This Re-Check

- **Q1 (FT P0-1..5, P1-1..2 & P2 closure)**: Re-running `ft_seal`, `ft_g0` (accounting for fixed `_g0_fixture()` + explicit empty-hop test), `ft_g1`, `ft_bridge`, and historical controls against `b20cbf1c7`, are all 8 FT items cleanly closed with `tools/sei/extract_gap.py` preserved byte-identical?
- **Q2 (Launch verdict)**: Keeping the 3 post-Stage-0 ranking P1 items deferred to pre-ranking, what is the verdict for **(a) filling & officially sealing the 30-slot `manifest.json`** and **(b) entering Stage-0 production calculations**?
- **Q3**: If NO-GO or conditional GO, list exact `file:line`, minimal reproduction, and minimal fix.

*Constraints: Do NOT launch any production UMA, DFT, or Materials Project runs, and do NOT modify the repository. Reply concisely with: one-line verdict → P0–P3 findings (if any) → Q1–Q3 answers.*
