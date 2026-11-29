# AGY Independent Review — `MOOSE_LID4X_RATE_REACH4500_20261129`

- **Verification Verdict**: **PASS** (`P1 = 0`, `P2 = 0`, `P3 = 2` / `HYGIENE_HITS = 0` / zero new solver runs)
- **Research Disposition**: **`SCHEDULE_INCOMPLETE`** — converged through `4.0625 mm` (step 38) and aborted at `4.125 mm` (step 39, `DIVERGED_LINE_SEARCH` 56 NL iters); registered last-8 common valid remains **`0/8`**, rear-window data HOLD is **not** lifted, `4.500 mm` quasi-static acceptability is **`UNDETERMINED`** (`candidate_for_further_quasistatic_check = false`), and `8 mm` / `49-disk` / paper adoption remain **HOLD**. Verification PASS is **not** approval for new runs, extension, or quasi-static acceptance.
- **Input package**: `AGY_MOOSE_LID4X_RATE_REACH4500_20261129.zip` (`3,710,460 B`, SHA-256 `8cd4b9bc228d13fe9a3edebfaf8817cff0a946ba7a14c1f6469c7ac0ead08615`)
- **Integrity**: Outer `SHA256SUMS` `32/32 OK`; `scope/registration.md` matches `scope/registration.sha256` (`e37e85c8...`); `blind_inputs.zip` `2,782/2,782 OK` (`prefix_local 646` + `schedule_halfspeed 602` + `fullspeed_eighth 668` + `candidate_reach 866`).
- **Blind protocol**: Independent C# verifier (`code/verify_moose_lid4x_rate_reach4500.cs`) ran strictly on `scope/` + `blind_inputs.zip` and sealed `tables/blind_pre_compare_sha256.txt` **before** opening `originals/` or `compare_after/`.

---

## 1. Pre-Unblinding Sealed Artifacts (SHA-256)

| File | SHA-256 (Sealed Pre-Unblinding) |
|---|---|
| `code/verify_moose_lid4x_rate_reach4500.cs` | `06a1ea25644b51d5f74b41ffe24a3fc5092ae73ac06a4cf2d19081566bdf3342` |
| `tables/blind_reach4500_deck_schedule.txt` | `17512ae26a1711c6e882efdf3ac622724e26df3313b2492fa8ec8437cf26c00b` |
| `tables/blind_reach4500_repro_reach_plates.txt` | `4486d28b89fb3986804ec6cc728b531c8aa765b75926f16aecfc455b88b881a0` |
| `tables/blind_reach4500_nodal_window_disposition.txt` | `1e930baf194b99ad154e3bc95f3e5598fa76817d807f3af3fa38ef1ebe4b7487` |

---

## 2. Independent Verification Summary (Prompt Items 1–5)

### Item 1 — Input Schedule Splicing, Physics Invariance, Guards & Run Metadata
- **Schedule splicing (`60` timestamps / `59` loading steps / `4.500 mm` target)**:
  - Preserves all `29` timestamps of `prefix_local` (`0..2.875 mm`, `max diff = 0 s`, keeping the `2.750->2.8125->2.875 mm` 2-split with **no** extra 4-split) and appends the exact `31` remaining timestamps (`3.000..4.500 mm`) of `schedule_halfspeed` (`max diff = 0 s`).
  - Strictly monotonic (`0` duplicates), `min_planned_dt = 7.826005e-06 s > dtmin = 7.669485e-06 s`, `end_time = 0.0045077787439216947 s`, `num_steps = 59`.
  - Logged steps (`39` positive steps attempted) show **`0` automatic step cutbacks** (`max rel dt diff vs plan = 6.09e-07`, print rounding only).
- **Deck, physics & guard invariance**:
  - `18/20` top-level `mini.i` sections byte-identical vs `prefix_local`; only `[Executioner]` (`end_time`, `num_steps`, `time_sequence`) and `[UserObjects]` differ.
  - Identical `mini.msh` (`dc1f1585...`), `solver.sha256` (`6f52be1d...`), `width_m = 0.20069087894614654 m`, velocity `-0.9982743731749959 m/s`, `Contact` 22 pairs (`lid=4e11` `4/4`, other `1e11` `18/18`, `inside` friction `0.5` `6/6`, wall/plate frictionless `16/16`), `InertialForce`, `NewmarkBeta 0.25/0.5`, `PJFNK/lu NONZERO/bt`, tolerances (`1e-6`, `2e-7`, `nl_max_its=60`), `dtmin`, `abort_on_solve_fail=true`.
  - `hs_guard_0..26` preserved byte-for-byte (`27/27`), `hs_guard_27..28` added (`29/29` `Terminator`, `fail_mode=HARD`, registered tolerances `1e-14 s / 1e-12 m / 1e-7 N/m`, `guard_hits = 0`).
- **Execution metadata (`run.txt` & `solver.log`)**: `candidate_reach`: `SOLVER_INVOCATIONS=1`, `INPUT_CHECK_INVOCATIONS=1`, `RETRIES=0`, `CPU=0`, `WALL_SECONDS=300`, actual wall `82 s` (`solver 80.83 s`), `SOLVER_RC=1`; zero additional runs after first failure.

### Item 2 — Prefix Reproduction (`0–2.875 mm`) & 60-Step Reachability Classification
- **Prefix reproduction vs `prefix_local` (`steps 0..28`, `0.000..2.875 mm`)**:
  - `mini.csv` (`29` rows × `22` pairs): **`638/638`** exact match (`max |d_force| = 0`, `max |d_time| = 0`, `max |d_lid_y| = 0`).
  - Nodal CSVs (`0000..0028`): **`638/638`** byte-identical SHA-256.
  - Printed `Nonlinear |R|` (`steps 1..28`): **`83/83`** exact string match (`max |d_R| = 0`).
- **Reachability & failure classification**:
  - `candidate_reach` attempted `39/59` loading steps: **`38` converged** (`steps 1..38`, `0.125..4.0625 mm`; total `39` saved rows = `1` `t=0` + **`16/18` original `0.25 mm` grid** [`16/32` of `8 mm`] + `22` auxiliary/inserted), **`1` failed** at **step 39 (`4.125 mm`, `DIVERGED_LINE_SEARCH` at `56` NL iters, `|R| = 2.562204e+00`, top residuals at `inside_2_3` nodes `575` & `394`)**, and **`20` post-failure unattempted** (`steps 40..59`, `4.1875..4.500 mm`). `4.500 mm` NOT reached.
  - `prefix_local` beyond `2.875 mm` is classified as **OUT OF REGISTERED LOCAL SCOPE**, strictly separated from `candidate_reach`'s failure (`4.125 mm`) and post-failure unattempted steps (`4.1875..4.500 mm`).
  - Last saved converged point (`step 38`, `4.0625 mm`): `lid = 0.000 N/m` (`0.000000 MPa`, actual converged zero), `floor = 9,939.930 N/m` (`fy = -9,939.930 N/m`, `0.049529 MPa`), imbalance `100.00%`, max positive pen `0.055474 µm`.

### Item 3 — All-Row Nodal Reconciliation (22 Pairs × 32 Unique Nodes) & Penetration
- **`candidate_reach` (`39 × 22 = 858` nodal CSVs, `27,456` samples)**: `32` unique node IDs per pair (`0` bad), `0` non-finite values, `max |sum(fn) - csv| = 0` (forward order; summation-order ULP `<= 9.09e-13 N/m`, within `1e-7 N/m` / `1e-12` rel), `max |lid_fy - lid_fn| = 0`, `max |floor_fy + floor_fn| = 0`, **`0` negative normal forces**.
- **Open gap vs positive penetration**: At `t=0`, raw signed gap max is `-11.615712 µm` (open separation) → clipped positive penetration `max(0, pen) = 0.000000 µm`. Across all 39 saved rows (`0..4.0625 mm`), peak positive penetration is **`0.059266 µm`** (`0.059266057 µm`) at **step 36 (`3.875 mm`, `inside_0_1` node `106`)** → **`0` positions / `0` pairs / `0` nodes** exceeding `0.100 µm`; `4.125..4.500 mm` is **UNMEASURED / MISSING**.
- Reference arms (`prefix_local` `638`, `schedule_halfspeed` `594`, `fullspeed_eighth` `660` CSVs) likewise pass 32-unique-node, finiteness, sum, signed `fy`, and zero-negative-normal audits (`fullspeed_eighth` retains its `0.101975 µm` exceedance at `4.390625 mm`, `1` position / `2` pairs / `2` nodes).

### Item 4 — Registered Last-8 Window (`scope/final_window.json`) & 5-Way Separate Judgments
- **`scope/final_window.json` (`eighth4500` `4.390625..4.500 mm`, NOT candidate's last 8 rows)**:
  - `fullspeed_eighth`: `8/8` valid, `8/8` defined, `lid_zero = 4/8`, 8-point mean imbalance = `0.957359` (`95.74%`).
  - `candidate_reach`: **`0/8` valid** (`8/8` post-failure unattempted; `lid_zero = MISSING`, 8-point mean = `MISSING`).
  - Common valid: **`0/8`** (8-point mean = `MISSING`, common-subset stats = `NONE`).
- **Official pre-registered technical disposition**: **`SCHEDULE_INCOMPLETE`**.
- **5 separated judgments**:
  1. Convergence / Reach: **`SCHEDULE_INCOMPLETE`** (`4.0625 mm` last converged, `4.125 mm` failed, `20` steps unattempted, `4.500 mm` unreached).
  2. Penetration & Contact: **WITHIN LIMIT ON SAVED RANGE (`0..4.0625 mm`) ONLY** (`0.059266 µm <= 0.100 µm`, `0` exceedances, `0` negative normals; `4.125..4.500 mm` missing).
  3. Timestep (`dt`) Effect: Extended reach from `2.750` to `4.0625 mm`, then failed at `4.125 mm`; last saved `4.0625 mm` has `lid = 0 MPa` / imbalance `100%`; `dt`-convergence NOT established.
  4. Velocity Effect: **Descriptive observation only** (`is_pure_velocity_control = false`; `19` common points `0..4.000 mm` vs `fullspeed_eighth`, not a pure speed control due to local `2.8125 mm` split).
  5. Quasi-Static & Scope Hold: **`UNDETERMINED`** (`candidate_for_further_quasistatic_check = false`, rear-window HOLD not lifted, `8 mm` / `49-disk` / paper adoption remain **HOLD**).

### Item 5 — Post-Unblinding Reconciliation, Provenance & Findings
- **`compare_after/`**: `paired_plates.csv` (`50/50` rows, `19` common, `maxErr = 0.000e+00`, `0` null mismatches), `comparison.json`, `internal_codex_qa.json`, and `report.md` all match independent blind verification 100%.
- **4-arm provenance (`originals/`)**: All 4 `shared_tar_sha256` match `PROVENANCE.json`; member-level audits confirm `prefix_local` `651/651` (0 masked), `candidate_reach` `871/871` (0 masked), `schedule_halfspeed` `603/604` (+1 `solver.log` path mask), `fullspeed_eighth` `669/670` (+1 `solver.log` path mask), and `blind_inputs.zip` `2,782/2,782` byte-identical (`14` excluded metadata files across 4 arms). `originals/prefix_local_AGY_review.zip` (`ca80be59...`) verifies only prior #36; `originals/source/` pins original TAR SHA-256 values (mismatch on repacked shared TARs is expected).
- **Findings**: **`P1 = 0`**, **`P2 = 0`**, **`P3 = 2`** (4-arm shareable TAR repack / `source/` pin / prior-review boundary + transient low-imbalance non-substitution / `attempts=40` notation note).
