# AGY Independent Review: MOOSE_RECOVER4625_PAIR_20261127

- **Overall Verdict**: `PASS` (`P1 0 · P2 0 · P3 2`)
- **Registered Disposition**: `NEITHER_CONVERGED` (blind verifier label: `BOTH_ARMS_NOT_CONVERGED`)
- **Scope**: 2x2 disk tangential-penalty candidate (`mu = 0.5`), paired 1-step checkpoint-recovery line-search control (`bt` vs `l2`) from shared checkpoint `0020` (`4.500 mm`) to `4.625 mm` (`18.5 * dt`, half-step `dt = 6.2608e-05 s`).
- **Blinding Protocol**: All independent C# checks (`code/verify_moose_recover4625_pair.cs`) executed strictly on `blind_inputs.zip` (`4,452` data files) and sealed in `tables/blind_pre_compare_sha256.txt` before opening `originals/` or `compare_after/`.
- **Execution Policy**: Read-only independent audit; zero new physics or WSL solver runs.

---

## 1. Archive Integrity & Blind-to-Raw Fidelity

| Artifact | Size (B) | SHA-256 | Check |
|---|---:|---|---|
| `AGY_MOOSE_RECOVER4625_PAIR_20261127.zip` | 21,207,019 | `aef027bfd0e3eb9948ef130383a9ca64e111df5af133233fee8270c63ade5660` | Outer `SHA256SUMS` `8/8 OK` |
| `originals/bt_recover4500_reference.tar.gz` | 4,669,313 | `ad2346ad7b88c98030d854e8483fffc146593d98e8732d54a215c144a568add3` | `1,786/1,786` blind files byte-identical (`diff = 0`; only `result.json`, `source.tar.gz` withheld from blind ZIP) |
| `originals/recover4625_pair_observed.tar.gz` | 6,061,732 | `a833ee20ff9fd4bdf1222c9d5a6f05e7cf85fe411d2469c35a70c766168e12c7` | `2,666/2,666` blind files byte-identical (`diff = 0`; only `result.json`, `source.tar.gz` withheld from blind ZIP) |
| `observed/source.tar.gz` | 12,039 | `8c522eb8729e75d66464ec5fda1b843f935706341378a4410960740a633c9a07` | Matches `SOURCE_SHA256` in `run.txt` and `verify_return.py` |
| `solver.sha256` | 65 | `6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937` | Identical across baseline and observed runs |
| `mini.msh` | 68,705 | `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f` | Byte-identical across `baseline/direct`, `seed`, `bt`, `l2` |

- `blind_inputs.zip` internal `SHA256SUMS`: `4,452/4,452 OK, 0 BAD`.
- Pinned release commit: `77bc60331a4d2d82c2bf02103e4fd2ae7ce8e5a7`.

---

## 2. Independent Blind Audit Results (Items 1-4)

### 2.1 Decks, Common Seed Prefix, and `4.500 mm` State
- **Exact deck lineage**:
  - `baseline/direct/mini.i` -> `seed/mini.i`: **2 lines changed** only (`end_time` extended to `0.0023164974100708712` [`18.5 * dt = 4.625 mm`] and `time_sequence` extended from `21` to `22` entries appending `18.5 * dt`). `num_steps = 20` and all `21` `Terminator` guards remain intact.
  - `seed/mini.i` -> `bt/mini.i`: **1 line changed** only (`L412: num_steps = 20` -> `num_steps = 21`).
  - `bt/mini.i` -> `l2/mini.i`: **1 line changed** only (`L404: line_search = bt` -> `line_search = l2`).
- **Prefix and contact-state reproduction (`0..4.500 mm`)**:
  - `seed/mini.csv` is byte-identical to `baseline/direct/mini.csv` (`21` rows, `252` finite reactions; `4.500 mm` bottom-plate sum `floor_0 + floor_1 = 915.36592037777621 N/m`).
  - All `1,552/1,552` contact/residual trace CSVs in `seed/trace/` are byte-identical to `baseline/direct/trace/` (`diff = 0`).
  - At `4.500 mm` (`0020_0009`), all `108/108` contact node mechanical states match, all `20/20` active contacts match `(el, side)` facets, and the 9-node normal force sum reconciles against `mini.csv` within `1.818989e-12 N/m` (`<= 1e-7 N/m`).

### 2.2 Shared Checkpoint `0020` and Dual-Arm Recovery Execution
- `used_checkpoint.json` manifests `6` files (`0020-*`). Both `bt/input_cp/` (`6` files) and `l2/input_cp/` (`6` files) match `seed/state_cp/` byte-for-byte (`6/6`), confirming both arms started from the exact same checkpoint.
- `0020-restart-0.rd/data` embeds the target time `18.5 * dt = 0.0023164974100708712 s` (`4.625 mm`) as an IEEE-754 little-endian double, distinguishing this common checkpoint from the prior 21-entry checkpoint that ended at `4.500 mm`.
- Both arms ran under `timeout --kill-after=10s 300s taskset -c 0 ... -i mini.i --recover input_cp/0020 -snes_view`.
- Both `bt/solver.log` and `l2/solver.log` record exactly one `Using input_cp/0020 for recovery.`, verified PETSc `-snes_view` line-search types (`bt` vs `l2`), and a single attempted step `Time Step 21, time = 0.0023165, dt = 6.2608e-05` (`0.50 * dt`, `4.625 mm`), with `0` prefix guard triggers and `0` step cuts.

### 2.3 Arm Outcomes & Registered Disposition
| Arm | PETSc `SNESLineSearch` | Attempted Step | Newton Corrections | Termination Reason | Final Printed `\|R\|` | `mini.csv` Rows (`new`) | `4.625 mm` Endpoint Reaction |
|---|---|---:|---:|---|---:|---:|---|
| `bt` | `bt` | Step `21` (`4.625 mm`) | `30` (`31` norms `0..30`) | `DIVERGED_MAX_IT` | `707.7315` (`7.077315e+02`) | `21` (`0`, eq `seed`) | Missing (`null`) |
| `l2` | `l2` | Step `21` (`4.625 mm`) | `30` (`31` norms `0..30`) | `DIVERGED_MAX_IT` | `819.4783` (`8.194783e+02`) | `21` (`0`, eq `seed`) | Missing (`null`) |

- Combined wall time: `31.0 s` (`< 300 s`/invocation limit), `RETRIES = 0`. Parent `COMMAND_RC = 0` reflects wrapper completion after recording both non-converged arms; individual solver return codes are `1` in `result.json` (corroborated by `Aborting as solve did not converge` in both solver logs).
- **Disposition**: `NEITHER_CONVERGED`. Under this checkpoint and half-step (`0.125 mm`), switching line search from `bt` to `l2` did not extend the converged range.
- **Project Status**: Last converged position remains `4.500 mm` (original `18/32` steps, bottom-plate sum `915.365920 N/m`); `4.625 mm` reaction is unmeasured (missing); `4.750 mm` is not included; 49-disk production remains **ON HOLD**.

### 2.4 Auxiliary Diagnostic Observation (Step 21, Iterations `21..30` — Separate from Disposition)
> **Scope Boundary**: The table below is a descriptive observation within non-converged Newton iterations and is **strictly separated** from the registered `NEITHER_CONVERGED` disposition. It does not establish physical particle motion or root cause.

| Iter | `bt` Printed `\|R\|` | `bt` `inside_2:557` (`ms`, `el/side`, `nf`) | `l2` Printed `\|R\|` | `l2` `inside_2:557` (`ms`, `el/side`, `nf`) |
|---:|---:|---|---:|---|
| 21 | `707.7427` | `ms=3, 202/1, nf=1744.749` | `2606.697` | `ms=3, 200/1, nf=1697.983` |
| 22 | `707.7409` | `ms=3, 202/1, nf=1744.749` | `1358.211` | `ms=3, 202/1, nf=1751.290` |
| 23 | `707.7391` | `ms=3, 202/1, nf=1744.749` | `1872.976` | `ms=1, 202/1, nf=1747.576` |
| 24 | `707.7373` | `ms=3, 202/1, nf=1744.749` | `1210.390` | `ms=1, 200/1, nf=1746.270` |
| 25 | `707.7356` | `ms=3, 202/1, nf=1744.749` | `819.4783` | `ms=1, 200/1, nf=1730.575` |
| 26 | `707.7338` | `ms=3, 202/1, nf=1744.749` | `2606.697` | `ms=3, 200/1, nf=1697.983` |
| 27 | `707.7320` | `ms=3, 202/1, nf=1744.749` | `1358.211` | `ms=3, 202/1, nf=1751.290` |
| 28 | `707.7318` | `ms=3, 202/1, nf=1744.749` | `1872.976` | `ms=1, 202/1, nf=1747.576` |
| 29 | `707.7316` | `ms=3, 202/1, nf=1744.749` | `1210.390` | `ms=1, 200/1, nf=1746.270` |
| 30 | `707.7315` | `ms=3, 202/1, nf=1744.749` | `819.4783` | `ms=1, 200/1, nf=1730.575` |

- `bt` drifts slowly (`707.7427 -> 707.7315`) while `inside_2:557` stays pinned in slip (`ms = 3`, `202/1`, `nf = 1744.749`).
- `l2` enters an exact period-5 cycle across iterations `21..25` and `26..30` in printed `|R|`, mechanical status (`3, 3, 1, 1, 1`), target facet (`200/1, 202/1, 202/1, 200/1, 200/1`), and normal force.

---

## 3. Reconciliation Against `compare_after/`

Full item-by-item reconciliation is documented in `tables/post_save_comparison.txt`:
- Every quantitative field in `compare_after/comparison.json` (`seed_rows`, `seed_reactions`, `seed_contact_samples`, `seed_active`, `seed_csv_traces_equal`, `seed_last_floor_N_per_m`, `seed_max_node_sum_error`, `checkpoint_files_per_arm`, `elapsed_s`, both arms' `reason`, `corrections`, `final_printed_norm`, `endpoint_N_per_m`, and all `20` entries of `descriptive_terminal_window`) matches the sealed blind C# output **100%**.
- `compare_after/report.md` accurately states the scope, common-checkpoint distinction, `COMMAND_RC = 0` vs per-arm solver exit code `1`, `NEITHER_CONVERGED` disposition, missing `4.625 mm` reactions, `4.500 mm (18/32)` cap, 49-disk hold, and non-causal framing of the iterations `21..30` observation.

---

## 4. Findings (P1 / P2 / P3)

- **P1 (Critical): 0**
- **P2 (Substantive): 0**
- **P3 (Minor / Scope & Hygiene Notes): 2**
  1. **Per-arm solver exit codes in blind metadata**: `observed/run.txt` records only wrapper `COMMAND_RC=0`; individual arm exit codes (`solver_rc=1` for `bt` and `l2`) reside in unblinded `result.json` (though non-convergence and abort are explicit in `solver.log`). Recording per-arm `BT_RC`/`L2_RC` in `run.txt` would make blind run metadata fully self-contained.
  2. **Archive path hygiene**: Raw `command.json` and `solver.log` inside the raw TARs retain local workstation directory prefixes. This evidence package excludes raw TARs and passes automated hygiene scanning (`HYGIENE_HITS=0`).

---

## 5. Pre-Unblinding Seal (`tables/blind_pre_compare_sha256.txt`)

- `c4194bd85343ebff9d02947fa5e88c4593bde8dd33267520b96628c5fd61fb2d  code/verify_moose_recover4625_pair.cs`
- `e0f28a66d30aa101f35c8dc0954f909d5db3fbc891564fbeff778a339d3ba915  tables/blind_pair4625_seed_decks.txt`
- `cdc08de811c8a28d71cb994c4a94b554d07d51ed96140069d8fe520b21c59fcc  tables/blind_pair4625_arms_disposition.txt`
- `fdcf9917dfbb34a0c0dc6d186934f5c008b3f3138bdef8d13caa0e58c82870e8  tables/blind_pair4625_aux_iters21_30.txt`
