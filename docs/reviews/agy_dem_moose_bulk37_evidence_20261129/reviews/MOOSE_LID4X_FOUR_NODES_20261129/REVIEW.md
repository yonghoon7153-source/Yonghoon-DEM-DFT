# AGY Independent Review — `MOOSE_LID4X_FOUR_NODES_20261129`

- **Verdict**: **PASS** (`P1 0 · P2 0 · P3 2`)
- **Pre-Registered Diagnostic Disposition**: **`FIXED_OPEN_ACTIVE_PATTERN`** (all 4 target nodes fixed **OPEN** `ms = 0`, `fn = 0 N/m`, gap `10.039..10.042 nm` across decision window `iter 8..21`; recorded-iteration open/close chatter hypothesis is **not supported**)
- **Physical Calculation Status**: Unchanged — last converged position `4.375 mm` (auxiliary midpoint; `floor = 696.813632 N/m`, `lid = 43,010.467654 N/m`; max saved penetration `0.062086 um <= 0.100 um`); original schedule completed **`17/32`** (`4.250 mm`); `4.500 mm` converged reactions & penetration remain **MISSING** (`DIVERGED_LINE_SEARCH/21`); 49-disk verification remains on **HOLD**.
- **Request**: `PROMPT_AGY_MOOSE_LID4X_FOUR_NODES.txt` (per-iteration lid contact observation at `4.500 mm` on the moving-lid `4x` penalty `2x2` deck; 0 new physics runs during review)
- **Independent Verifier**: `code/verify_moose_lid4x_four_nodes.cs` (C# / .NET Framework, compiled and executed strictly against `blind_inputs.zip` before unblinding `originals/` or `compare_after/`)

---

## 1. Pre-Unblinding Cryptographic Commitment (`tables/blind_pre_compare_sha256.txt`)

Recorded prior to opening `originals/` or `compare_after/`:

```text
4677fce671c5b56336a6b5b5f70ebb4c903d8db7346f181df5d1c6810d905d2c  code/verify_moose_lid4x_four_nodes.cs
ad18bc729d872ebe18b9ef639f8ac5b010e35545f77d82d87d322e52326d9107  tables/blind_four_nodes_prefix_log.txt
e002f5e13710bd7314edc26551ad205c2a22df5018ee26cc3bbab44a086729bb  tables/blind_four_nodes_step21_step22_trace.txt
f7f34273108ddc3e63e30940fbe40c6fd7c8d63ab7e9357284f03bc1915a8b53  tables/blind_four_nodes_disposition.txt
```

---

## 2. Independent Verification Summary

### 2.1 Item ① — Deck Prefix, Shared Settings, 484-Reaction & Full Log Trajectory Invariance (`tables/blind_four_nodes_prefix_log.txt`)
- **Deck prefix & appended observation blocks**: `baseline/mini.i` (`1,722` lines) is an exact byte-for-byte prefix (`1,722 / 1,722`) of `observed/mini.i` (`1,815` lines). Only `93` lines (`L1723..L1815`) were appended, containing strictly read-only observation blocks (`[AuxVariables]`, `[AuxKernels]` `PenetrationAux` with `execute_on = NONLINEAR_CONVERGENCE`, `[VectorPostprocessors]` `NodalValueSampler` for `lid_1`/`lid_3`, and `[Outputs/node_iterations]` CSV `file_base = trace/iter`, `execute_on = NONLINEAR`).
- **Identical shared configuration**: mesh (`68,961 B`, SHA-256 `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b`), solver (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`), `geometry.json` byte-identical, `input_check = Syntax OK`, `22` `[Contact]` pairs (`lid 4e11` / others `1e11`), `21` `Terminator` guards, `nl_max_its = 60`, `line_search = bt`, `nl_rel_tol = 1e-6`, `nl_abs_tol = 2e-7`, `num_steps = 22` (`23`-point `time_sequence`).
- **Actual attempts vs converged data**: `SOLVER_INVOCATIONS = 1`, `RETRIES = 0`, `CPU = 0`, `WALL_SECONDS = 300` (wall time `32.0 s`), `SOLVER_RC = 1`, `READER_RC = 2` (offline reader `0`; see Section 3); `22` attempted steps, `21` converged steps (`0..4.375 mm`), Step `22` (`4.500 mm`) failed (`DIVERGED_LINE_SEARCH iterations 21`) with `0` saved CSV row and `0/22` saved `mini_nodes_*_0022.csv` files.
- **Exact trajectory invariance**:
  - `mini.csv` (`22` rows, `484` reactions): byte-identical, max diff `0.0` (`time`, `lid_y`, all `484` reactions).
  - Saved nodal files: `484 / 484` byte-identical (`diff = 0`).
  - Full solver log across Steps `0..22`: `23 / 23` step statuses matched, `0` Terminator guard trips, **`90 / 90`** printed nonlinear residual norms exact character match (including **`22 / 22`** on failed Step `22`), identical termination `DIVERGED_LINE_SEARCH iterations 21`, and identical terminal Step `22` `[DBG]` top-8 residual IDs and values (`max_abs_diff = 0.0`).

### 2.2 Item ② — Step `21` (`4.375 mm`) Anchor Cross-Check & Step `22` (`4.500 mm`) 88-Row Trace (`tables/blind_four_nodes_step21_step22_trace.txt`)
- **Step `21` (`4.375 mm`, final converged iter `5`) vs end-of-step `mini_nodes_lid_{1,3}_0021.csv`**:
  - Checked all **`64 / 64`** ring nodes (`32` on `lid_1`, `32` on `lid_3`): `64/64` node ID match, `64/64` `ms` exact match, `max_coord_diff = 0.0 m`, `max_fn_diff = 0.0 N/m` (`<= 1e-7`), `max_pen_diff = 0.0 m` (`<= 1e-12`).
  - Four fixed nodes at Step `21` iter `5`:
    - `lid_1` `node 249`: `ms = 2`, `fn = 6,729.378788 N/m`, `pen = +0.016823 um`
    - `lid_1` `node 253`: `ms = 2`, `fn = 6,729.278512 N/m`, `pen = +0.016823 um`
    - `lid_3` `node 539`: `ms = 2`, `fn = 6,729.293678 N/m`, `pen = +0.016823 um`
    - `lid_3` `node 543`: `ms = 2`, `fn = 6,729.371660 N/m`, `pen = +0.016823 um`
- **Step `22` (`4.500 mm`, `iter 0..21`) 88-row integrity**:
  - `180` total trace files across Steps `1..22`; Step `22` has complete `22` files for `lid_1` and `22` for `lid_3`.
  - Extracted **`88 / 88`** rows (`22` iters × `4` nodes): `88 / 88` unique `(step, iter, pair, node)` keys, `0` duplicates, `0` missing/NaN/Inf values; units verified (`fn` in `N/m`, signed `pen` in `m`, `+` = penetration, `-` = gap).
- **Pre-registered decision window (`iter 8..21`, `56` rows)**:
  - Status classification: **`56 / 56` OPEN (`ms = 0`)**, `0` active (`1..3`), `0` undetermined (`4`), **`0` open↔active transitions**.
  - Normal force: **`0.000000 N/m`** across all `56` rows.
  - Per-node signed penetration (`m`) and open gap (`nm`):
    - `lid_1` `node 249`: `[-1.004150363e-08, -1.003983630e-08] m` (gap `10.039836..10.041504 nm`)
    - `lid_1` `node 253`: `[-1.004026945e-08, -1.003860212e-08] m` (gap `10.038602..10.040269 nm`)
    - `lid_3` `node 539`: `[-1.004024019e-08, -1.003857286e-08] m` (gap `10.038573..10.040240 nm`)
    - `lid_3` `node 543`: `[-1.004055095e-08, -1.003888361e-08] m` (gap `10.038884..10.040551 nm`)
  - Overall window range: signed `pen` `[-1.004150363e-08, -1.003857286e-08] m` (gap **`10.038573..10.041504 nm`**, i.e., `10.039..10.042 nm`).
- **Outside decision window (`iter 0..7`, descriptive)**:
  - All 4 nodes transition exactly once at **`iter 0 -> 1`**: active (`ms = 2`, `fn ≈ 50,006,729.3 N/m`, `pen ≈ +125.0168 um`) at `iter 0` → open (`ms = 0`, `fn = 0 N/m`, gap `8.491..8.492 nm`) at `iter 1`, monotonically widening to `10.027..10.028 nm` by `iter 7`, and remaining open through `iter 21`.
  - Full-ring descriptive check (`64` nodes across `lid_1` & `lid_3`): **`0`** ring nodes had `ms != 0` or `fn != 0` at any recorded `iter 1..21` (including crown nodes `251` and `541`, which also detached at `0 -> 1`).

### 2.3 Item ③ — Three-Way Separation & Disposition (`tables/blind_four_nodes_disposition.txt`)
1. **Observed recorded nonlinear iterations (`iter 0..21`; window `8..21`)**: all 4 nodes detached on `0 -> 1` and remained fixed OPEN (`ms = 0`, `fn = 0 N/m`, gap `10.039..10.042 nm`) throughout `8..21` (`FIXED_OPEN_ACTIVE_PATTERN`). Recorded-iteration contact chattering is not supported; next diagnostic target is identifying which residual terms sustain `+3,409.5` on the 4 vertical DOFs while lid normal contact force is `0`.
2. **Non-converged physical reactions at `4.500 mm`**: **MISSING** (`0` CSV row, `0/22` nodal CSVs). Intermediate iteration forces (such as `iter 0`) are strictly excluded from physical reactions. Physical status remains `4.375 mm` last converged (auxiliary), original `17/32`, `49`-disk on **HOLD**.
3. **Unobserved internal line-search trial states**: explicitly out of scope — `NONLINEAR_CONVERGENCE` / `NONLINEAR` outputs capture nonlinear-iteration states only, not rejected internal backtracking trial evaluations inside PETSc `bt` line search.

---

## 3. Unblinding Reconciliation & Provenance (`tables/post_save_comparison.txt`)

- Complete 100% match with `compare_after/comparison.json`, `compare_after/report.md`, and `compare_after/four_nodes.csv` (`88/88` rows exact match: `state_mismatch = 0`, `max_fn_diff = 0.0`, `max_pen_diff = 0.0`).
- **Offline reader audit (`READER_RC = 2` -> `offline_reader_rc = 0`)**: `observed_sanitized.tar.gz` preserves the native `result.json` (`DIAGNOSTIC_INCOMPLETE`, reason `mini_nodes_lid_1_0021.csv`), caused solely by a strict column-set check missing `fy_<pair>` on the existing end-of-step nodal CSV. `compare_after/corrected_reader.py` adds `if not prefix: fields.add("fy_" + pair)` and re-reads the unchanged raw TAR offline with zero additional solver runs.
- **Sanitized TAR audit**:
  - `baseline_sanitized.tar.gz` (`217,219 B`, SHA-256 `9ff7511b38ee80dddb4b6a71ca8c6f5c2d709fab705a150e7d54d03ff9db0a13`): `492/492` blind files `diff = 0`; `495/496` match original member hashes (original TAR `2523d565...`; sole diff `solver.log`: `a60a635a... -> 063498cf...`).
  - `observed_sanitized.tar.gz` (`497,495 B`, SHA-256 `88ccef0151b3178f5230726404f9770710bce4805998d037de93cfa71eeef453`): `672/672` blind files `diff = 0`; `2,656/2,658` match original member hashes (original TAR `155982ed...`; sole diffs `solver.log` [`25fb6464... -> 95236ce8...`] and `prior.log` [`a60a635a... -> 063498cf...`]); `observed/source.tar.gz` (`6,090 B`, SHA-256 `3bacb5bf2eaf07eee7cc3d4bc8881542467f5444fa7dc1f60ed940b908fa4c11`) matches `run.txt`.

---

## 4. Findings Classification (`P1 0 · P2 0 · P3 2`)

- **P1 (Critical): 0**
- **P2 (Major): 0**
- **P3 (Minor / Informational): 2**
  1. **P3-1 (Sanitized TAR provenance & offline reader audit boundary)**: Both sanitized TARs match original member hashes on all physical/trace/config/source files (`495/496` and `2,656/2,658`), differing only on path-redacted `solver.log` / `prior.log` per `originals/PROVENANCE`. The native `READER_RC = 2` (`result.json` kept intact in the TAR) was cleanly traced to the missing `fy_<pair>` column whitelist in `snapshot()` and resolved offline (`corrected_reader.py`) with zero additional solver runs.
  2. **P3-2 (Adjacent crown nodes `251` / `541` sub-picometer gap proximity during `iter 8..21`)**: Independent full-ring audit of all `64` nodes on `lid_1` and `lid_3` confirms `0` active lid contacts during `iter 1..21`; notably, crown nodes `251` (gap `0.001194..0.002085 nm`) and `541` (gap `0.000001..0.000892 nm`, i.e., down to `~1e-15 m`) sit arbitrarily close to re-contact during the plateau while still reporting `ms = 0`, `fn = 0` at recorded nonlinear iterations. This reinforces both keeping internal line-search trial states explicitly marked as unobserved and next decomposing the non-lid residual terms on nodes `249, 253, 539, 543`.
