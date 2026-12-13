---
title: "FQ 프롬프트 — Li₂S 양극 도핑 봉인·0단계 진입 도구 (Codex FN 병목 수정 v5) 좁은 재확인 — 봉인·0단계 진입 GO 여부 (순위 전용 항목 분리 · 계산 0건)"
date: 2026-12-13
updated: 2026-12-13
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, codex, prompt, letter]
letter: FQ
track: li2s-cathode-doping
channel: codex
kind: prompt
status: 회신 수령 2026-12-13 (30칸 초안 GO · 봉인/0단계 NO-GO · P0 3 · P1 1 · codex_FQ_reply_li2s_cathode_doping_r5_2026_12_13.md · 처분표 claude_FQ_reconcile_li2s_cathode_doping_r5_2026_12_13.md ⚑ agy 정리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = Li₂S 양극 도핑 거르기 (1저자 = 재민 · 계산 담당 = 사용자 · 계산 0건).
> ⬇ 아래 `---` 다음 영어 본문을 Codex 재확인 창에 보낸다. 회신이 오면 `codex_FQ_reply_li2s_cathode_doping_r5_2026_12_13.md` 로 원문 보존.
> ⚠ 이번 재승인 범위 = **봉인(`manifest.json` 30칸) 및 0단계 진입** ONLY (Codex FN Q3 분리에 따라 후속 순위 전용 P1 3건은 순위 단계 진입 전 별도 마감). 리뷰 중 생산 UMA/DFT/MP 계산 금지.

---

**[Li₂S cathode doping · FN narrow re-check (FQ)] Verification of FN sealing & Stage-0 entry fixes — GO / NO-GO for sealing `manifest.json` and entering Stage 0 (post-Stage-0 ranking P1s explicitly deferred per FN Q3; 0 production runs)**

## 0. Scope, Repository Pin, and What Changed

- **Repository / Branch / Code Baseline**: `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `agy/evac-2026-12-09` · **code baseline commit `20ebe864c`** (`20ebe864ca8b84f0400467f6108a8995ffbdc4db` is the merged R4 code baseline across FN/FO/FP; the FN fix commit itself is **`81433d283`**; prior FN review was against `987bf17d1` / `73697f0f5`). Any commit strictly after `20ebe864c` on this branch only adds the `FQ`/`FR`/`FS` prompts and reconcile/handoff/index records (zero code/card/manifest edits).
- **Narrow scope (per FN Q3 split & owner approval)**: This re-check covers **only the 6 sealing & Stage-0 entry blockers** (`P0-1`..`P0-4`, `P1-1`, `P1-2` + sealing/path/mutation P2 cleanups). The **3 post-Stage-0 ranking-only P1 items** from FN (`4b+4V` 0-hop occupancy vs hop separation, failed escape profile / Se reference row alignment, G4 waiver/recheck item list completeness) are **intentionally deferred** until before Stage-1/Stage-2 ranking and are **out of scope for Stage-0 launch GO**.
- **Zero production runs**: No Stage-0 UMA, DFT, or Materials Project runs have been executed.
- **Exact files under review & SHA-256 (at `20ebe864c`)**:
  - `tools/doping/li2s_screen.py` — `50f94831da156059d5f7d7ff9c50053b42677d710aaaf0bdef6b830a1e313f91` *(modified in `81433d283`)*
  - `tools/doping/li2s_doping_mutations.py` — `64941398d2a772871eaeeb27825fab4a2dec4296502a8bf99c42c2509a248841` *(modified in `81433d283`)*
  - `tools/sei/build_neb_inputs.py` — `40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163` *(unchanged since `1a3db024c`)*
  - `tools/sei/extract_gap.py` — `30d0933be7b29c51cbf29d7baa9d2c61efd233466c6df23e0a72f48d2ef30431` *(intentionally UNMODIFIED: pinned to `30d0933b...` by live `b2o3` Amendment 7 `run_b2o3_relax2_es_chain.sh` `FP_LIST`)*
  - `tools/doping/li2s_orbits.py` — `9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095` *(unchanged)*
  - `tools/cascade/dissolution_energy.py` — `59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa` *(unchanged)*
  - `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` — `5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777` *(unchanged)*
  - `db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json` — `814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b` *(unchanged unsealed template; 30 empty slots)*
- **Prior FN review & evidence archived at**: `kb/reviews/codex_FN_reply_li2s_cathode_doping_r4_2026_12_13.md` and `kb/reviews/codex_FN_evidence_2026_12_13/`.

## 1. FN Sealing & Stage-0 Blocker → Fix Mapping (Before vs. After on Archived FN Probes)

| FN Finding (Scope: Seal / Stage 0) | Code Fix at `20ebe864c` (`81433d283`) | Archived Probe Before (`73697f0f5`) → After (`20ebe864c`) |
|---|---|---|
| **P0-1 · D07/D08 role structure overlap & missing `positions_dft` fallback** (`li2s_screen.py`) | Enforces explicit `positions_uma` and `positions_dft` (no fallback to shared `positions`), validates role-specific dopant species, exact Wyckoff site (`8c` vs `4b`), and vacancy count (`Se`: 0V, `Cu+I`: 1V, `Zr 8c`: 3V, `Zr 4b`: 4V) against `O.Cell(3)` occupancy & atom order, and rejects incompatible cross-role structure sharing (`Zr 8c` vs `Zr 4b`). | `fn_g0`: `zr_4b_relabelled_8c_structure`, `drop_positions_dft_and_use_shared_positions`, `force_zero_local_atoms`: `G0: true` → **`G0: false`** |
| **P0-2 · G0④ Cu/I stale `E2` summary mismatch** (`li2s_screen.py`) | Computes both UMA and DFT Cu/I `E2` directly from matched `C*` and `released` raw energy rows (`rel_energy_groups['Cu_I']` / raw IDs) and rejects any stale/contradictory summary `E2` field. | `fn_g0`: `stale_CuI_E2_only`: `G0: true` → **`G0: false`** (`derived_CuI_E2` control passes) |
| **P0-3 · `dgap_record` drops doped structure provenance (duplicate E4 reused across two Zr sites)** (`li2s_screen.py`) | Preserves doped-side `site`, structure fingerprint, raw output identifier, and G0 parent binding inside `dgap_record` (separately from undoped host reference); `gate_g1` requires both Zr `8c` and `4b` doped E4 provenance to exist and be distinct structures. | `fn_g0`: `duplicate_after_e4_dgap`, `duplicate_after_e4_dgap_stripped`: `G1: pass` → **`G1: refused / not_evaluated`** (`control_opposite_gaps`: `G0: true, G1: user_decision`) |
| **P0-4 · QE point-group misidentification on slightly displaced synthetic cell (2 ops → 48 ops)** (`li2s_screen.py`) | Tightens lattice/atomic symmetry tolerance to QE input/output precision (`1e-5` fractional / `1e-4` Å) and refuses inflated symmetry guesses when a coordinate shift breaks cubic operations; independently checks exact irreducible k-points and multiplicities against the confirmed point group. | `fn_qe`: `slight_group` exact=2, inferred=**2** (was 48); `slight_actual` (24 k-pts): `failed` → **`ok`**; `slight_cubic` (8 k-pts): `ok` → **`failed`** |
| **P1-1 · 30-slot sealing semantic/type validation** (`li2s_screen.py`) | Validates every one of the 30 manifest fields during both `manifest-check` and `manifest-seal`: positive finite `a_conv_A` & consistent primitive cell vectors, strict 64-hex SHA-256 for checkpoint & GBRV UPFs (rejecting `"0"`, whitespace, 16-hex), required PP species mapping, dict/list structure for `mp_snapshot.entries` (rejecting `bool`), and `selected ⊆ all` per system; also verifies sealed hash against disk on `manifest-check` and deep-copies canonical template. | `fn_manifest`: all 14 bad manifest cases (`a_conv_zero`, `bad_pp_hash`, `blank_ckpt_sha`, `short_sha`, `mp_entries_bool`, `selected_not_subset`, etc.) → **`check_rc=2, seal_rc=2, verified=False`**; `tamper_after_seal` → **`check_rc=2`**; `verified_cases=['canonical']` |
| **P1-2 · Production `e4_gap_record(manifest=None)` bypass** (`li2s_screen.py`) | Makes sealed `manifest` mandatory in production `e4_gap_record` (rejects `manifest=None` or unsealed manifest before evaluating k-grid / gap). | `fn_qe`: `null_manifest_wrong_grid`: `ok` → **`refused`** |
| **P2 cleanups** (`li2s_screen.py`, `li2s_doping_mutations.py`) | Handles QE `prefix`/`outdir` save paths containing spaces without false positives/negatives (`fn_qe`: space path control `ok`, tampered `failed`); explicit tie-handling for UMA `diff == 0`; `li2s_doping_mutations.py` maintains strict `expected_fail` vs `exception=0` separation. | `fn_qe` space-path pair PASS; **72/72** targeted FN+FK mutations RED (`expected_fail=72, exception=0`) |

## 2. Local Verification Summary (at `20ebe864c`)

- Selftests (7/7 PASS): `li2s_orbits` **40/40** · `li2s_screen` **137/137** · `li2s_doping_mutations` **34/34** · `build_neb_inputs` **140/140** · `extract_gap` **PASS** (byte-identical `30d0933b…`) · `dissolution_energy` **45/45** · `test_li2s_doping_tools` **20/20**.
- Targeted mutations: **72/72 RED** (`expected_fail=72, exception=0`).
- Archived probes replayed verbatim on `20ebe864c`: `fn_g0` (10/10 exploits blocked, `control_opposite_gaps` `True / user_decision`), `fn_qe` (`slight_group=2`, `slight_actual=ok`, `slight_cubic=failed`, `null_manifest_wrong_grid=refused`, space paths ok/failed), `fn_manifest` (`verified_cases=['canonical']`, 14/14 bad cases `rc=2`, `tamper_after_seal rc=2`), `fk_qe_probe` **17/17** (`mismatches=[]`), `replay_fe` **12/12**.
- Repo governance checks: `tools/db/validate_canonical.py` ✅ · `tools/convention_check.py` **0 violations**.

## 3. Narrow Questions for This Re-Check

- **Q1 (FN sealing & Stage-0 blockers)**: Re-running `fn_g0`, `fn_qe`, `fn_manifest`, and `fk_qe_probe` (plus any fresh edge-case probes within the sealing / Stage-0 scope) against `20ebe864c`, are FN `P0-1`..`P0-4`, `P1-1`, and `P1-2` cleanly closed with zero regressions and `tools/sei/extract_gap.py` preserved byte-identical?
- **Q2 (Stage-0 launch GO)**: Keeping the 3 post-Stage-0 ranking P1 items explicitly deferred to pre-ranking as agreed in FN Q3, what is the verdict for **(a) filling the 30-slot `manifest.json` & sealing it** and **(b) entering Stage-0 production calculations**?
- **Q3 (Any remaining P0/P1 in sealing or Stage-0 scope)**: If NO-GO or conditional GO, list the exact `file:line`, minimal reproduction, and minimal fix.

*Constraints: Do NOT launch any production UMA, DFT, or Materials Project runs, and do NOT modify the repository. Reply concisely with: one-line verdict → P0–P3 findings in sealing/Stage-0 scope (if any) → Q1–Q3 answers.*
