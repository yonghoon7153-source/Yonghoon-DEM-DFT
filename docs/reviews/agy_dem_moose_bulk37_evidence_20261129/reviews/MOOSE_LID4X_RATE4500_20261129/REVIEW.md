# AGY Independent Review — `MOOSE_LID4X_RATE4500_20261129`

- **Review verdict**: **PASS** (`P1 = 0`, `P2 = 0`, `P3 = 2`)
- **Request**: `PROMPT_AGY_MOOSE_LID4X_RATE4500.txt` (MOOSE 2×2 development data · half-speed plate compression control vs full-speed 8-split baseline)
- **Input package**: `AGY_MOOSE_LID4X_RATE4500_20261129.zip` (`1,600,026 B`, SHA-256 `41ed39553ad5f400040120d27c7bbb812d002312bafbdd612fbd564bb5d702e9`)
- **Integrity**: Outer `SHA256SUMS` `14/14 OK`; `blind_inputs.zip` `1,270/1,270 OK` (`baseline 668` + `candidate 602`).
- **Execution policy**: Zero new physics/WSL runs, zero network access; independent C# verifier (`code/verify_moose_lid4x_rate4500.cs`) executed strictly on `blind_inputs.zip` and sealed in `tables/blind_pre_compare_sha256.txt` **before** opening `originals/` or `compare_after/`.

---

## 1. Pre-Unblinding Sealed Artifacts (SHA-256)

| File | SHA-256 (Sealed Pre-Unblinding) |
|---|---|
| `code/verify_moose_lid4x_rate4500.cs` | `e8f1cf6336b0d18dc673111d3601d58aa41b9959e159fe35d154b6cabb103be6` |
| `tables/blind_rate4500_deck_setup.txt` | `8d38a495a5a06134ca6cc4da3fa20da0a55bb1bf86e7419c1a4b0ce6e81339b7` |
| `tables/blind_rate4500_paired_plates.txt` | `be091c7ec50fd8a249fddc7c823686ef13d29723b26a05d2b91880c63db3f717` |
| `tables/blind_rate4500_penetration_imbalance_disposition.txt` | `0985d5a3648e3c47f0781245f7b0821036eea645baed5cc9e8ff8532936938a8` |

---

## 2. Independent Verification Summary (Prompt Items 1–5)

### Item 1 — Initial Unloaded Geometry, Velocity, Time Sequence, Step `dt`, Physics & Guards
- **Unloaded initial state**: Byte-identical `mini.msh` (`dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b`), `base_mesh_sha256` (`2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f`), `width_m = 0.20069087894614654 m`, `solver.sha256` (`6f52be1d...`), `input_check.txt` (`Syntax OK`), `mini.csv` row 0 (all 22 pairs `0`, `lid_y = 0`), and `22/22` step-`0000` nodal CSVs.
- **Velocity, total displacement & physical step `dt`**:
  - `[Functions]/[down]`: baseline `-1.9965487463499918*t` vs candidate `-0.9982743731749959*t` (exact ratio `0.5000000000000000`).
  - `end_time`: baseline `0.0022538893719608473 s` (`29` steps / `30` times) vs candidate `0.0045077787439216947 s` (`58` steps / `59` times; ratio `2.0`); planned total displacement identical at `4.500000000000 mm` (`diff = 0`).
  - Across all `29` baseline intervals (`58` candidate steps), each candidate pair of half-displacement steps preserves the exact physical step `dt` of the corresponding baseline step (`max |dt_cand - dt_base| = 4.337e-19 s`, `max rel diff = 5.54e-14`, `max planned common disp diff = 0 m`). Saved row clock/displacement checks pass to machine precision (`max |t - t_seq| = 0 s`, `max |lid_y - v*t| <= 3.47e-18 m`).
  - Note: `geometry.json` records `dt` per `1 tick = 0.25 mm` (`0.000125216... s` baseline vs `0.000250432... s` candidate), while candidate `ticks` step by `0.5` tick (`0.125 mm`), yielding identical physical step `dt`.
- **Physics & solver preservation**: `17/20` top-level `mini.i` sections are byte-identical (`[Contact]`, `[Mesh]`, `[Kernels]` incl. `InertialForce`, `[Materials]`, `[BCs]`, `[Preconditioning]`, `[Outputs]`, etc.); only `[Functions]`, `[Executioner]`, and `[UserObjects]` differ. All 22 contact pairs preserved (`lid_*` `4e11` `4/4`, other 18 pairs `1e11` `18/18`, `inside_*` Coulomb friction `0.5` `6/6`, walls/plates frictionless `16/16`), plus `NewmarkBeta` (`beta=0.25, gamma=0.5`), `PJFNK`, `lu NONZERO`, `nl_rel_tol=1e-6`, `nl_abs_tol=2e-7`, `nl_max_its=60`, `line_search=bt`, `dtmin=7.6694846684778832e-06`, `abort_on_solve_fail=true`.
- **Guards (`[UserObjects]`)**: Baseline contains `22` `Terminator` blocks (`hs_guard_0..21`). Candidate preserves `hs_guard_0` (time-0 unloaded guard) byte-for-byte and removes the `21` positive-time loaded-history guards (`hs_guard_1..21`) per registration, since enforcing full-speed reaction histories would prevent measuring rate dependence.

### Item 2 — Run Status, Step Classification & Displacement-Matched Plate Table
| Metric | Full-Speed Baseline (8-split) | Half-Speed Candidate |
|---|---|---|
| `SOLVER_INVOCATIONS` / `RETRIES` / `CPU` / Wall | `1` / `0` / `CPU=0` / `31 s` (`RC=0`) | `1` / `0` / `CPU=0` / `37 s` (`RC=1`) |
| Planned positive steps / Attempted / Converged / Unconverged / Unattempted | `29` / `29` / `29` / `0` / `0` | `58` / `27` / `26` / `1` (step 27) / `31` (steps 28–58) |
| Saved rows (incl. `t=0`) | `30` (`0.000..4.500 mm`) | `27` (`0.000..2.750 mm`) |
| Original `0.25 mm` grid reached | `18/18` (`0.25..4.50 mm`; `18/32` of `8 mm`) | `11/18` (`0.25..2.75 mm`; `11/32` of `8 mm`; `7` positions `3.00..4.50 mm` unattempted) |
| Last converged / Last attempted displacement | `4.500 mm` (step 29) / `4.500 mm` | `2.750 mm` (step 26) / **`2.875 mm`** (step 27, **UNCONVERGED**: `DIVERGED_LINE_SEARCH` at `36` NL iters, `|R| = 3.898453e+03`, top 4 residuals `disp_y` at lid nodes `539, 543, 249, 253`) |
| First positive floor reaction (orig `0.25 mm` grid / all saved) | `3.750 mm` / `3.750 mm` | `2.250 mm` / `2.125 mm` (step 21, `115.114 N/m`) |

- **Direct displacement matching (zero interpolation, zero imputation)**: `14/30` baseline positions match a converged candidate row (`0.000..2.750 mm`, `max disp diff = 0 m`); `16/30` baseline positions (`3.000..4.500 mm`) are explicitly `MISSING (post-failure unattempted)`, and candidate's unconverged step 27 (`2.875 mm`, not a baseline tick) is `MISSING (unconverged)`.
- **Last common converged position (`2.750 mm`, baseline step 13 vs candidate step 26; `width_m = 0.20069087894614654 m`)**:
  - Lid normal sum / signed `fy`: baseline `16,107.038 N/m` (`+16,107.038`, `0.080258 MPa`) vs candidate `18,237.273 N/m` (`+18,237.273`, `0.090872 MPa`), diff `+2,130.235 N/m` (`+0.010615 MPa`).
  - Floor normal sum / signed `fy`: baseline `0.000 N/m` (`0.000`, `0.000000 MPa`) vs candidate `1,379.077 N/m` (`-1,379.077`, `0.006872 MPa`), diff `+1,379.077 N/m` (`+0.006872 MPa`).
  - Plate force imbalance `|lid - floor| / (lid + floor)`: baseline `1.000000` (`100.0%`) vs candidate `0.859395` (`85.9%`), diff `-0.140605` (`-14.06%p`).
- Full 30-row paired plate table and complete 27-row candidate history are preserved in `tables/blind_rate4500_paired_plates.txt`.

### Item 3 — Full Nodal Reconciliation, Penetration Limit & Last-8-Position Imbalance
- **22-pair × 32-node reconciliation (all saved rows)**:
  - Baseline (`30 × 22 = 660` CSVs, `21,120` nodal samples): `32` nodes/pair everywhere; `max |sum(fn) - mini.csv| = 0.000e+00 N/m` (forward order; summation-order ULP bound `<= 3.64e-12 N/m`); `max |lid_fy - lid_fn| = 0`, `max |floor_fy + floor_fn| = 0`; negative normal forces = **`0`**.
  - Candidate (`27 × 22 = 594` CSVs, `19,008` nodal samples): `32` nodes/pair everywhere; `max |sum(fn) - mini.csv| = 0.000e+00 N/m` (forward order; summation-order ULP bound `<= 9.09e-13 N/m`); `max |lid_fy - lid_fn| = 0`, `max |floor_fy + floor_fn| = 0`; negative normal forces = **`0`**.
- **Penetration vs `0.100 µm` limit**:
  - Baseline (all 30 saved, `0..4.500 mm`): peak **`0.101975 µm`** at step 22 (`4.390625 mm`, `inside_0_1` node `106`); `> 0.100 µm` at **1 position / 2 pairs / 2 nodes** (`inside_0_1` node `106` = `0.101975 µm`; `inside_2_3` node `573` = `0.101968 µm`). On the common range `0..2.750 mm` (steps `0..13`), baseline peak is `0.039456 µm` (step 7, `1.375 mm`, `lid_3` node `541`).
  - Candidate (all 27 saved, `0..2.750 mm`): peak **`0.037663 µm`** (`0.037663492 µm`) at step 26 (`2.750 mm`, `inside_0_1` node `106`); **`0` positions / `0` pairs / `0` nodes** exceeding `0.100 µm` across converged rows; `2.875..4.500 mm` is **MISSING / UNMEASURED**.
- **Last 8 baseline positions (`4.390625..4.500000 mm`, baseline steps 22–29)**:
  - **Common valid rows**: **`0/8`** (candidate has `8/8` post-failure unattempted rows → candidate `lid_zero_count = MISSING`, `mean_imbalance = MISSING / UNDETERMINED`).
  - **Baseline-only reference values on those 8 positions**: `8/8` valid (`0` zero-denominator rows), `lid_zero_count = 4/8` (`4.390625, 4.40625, 4.421875, 4.500 mm`), arithmetic mean imbalance = **`0.957359` (`95.74%`)**.
- **Zero-denominator rows in the 14 common positions (`0.000..2.750 mm`)**: `0.000 mm` (`lid = floor = 0` in both arms) AND `1.000 mm` (candidate step 10, `lid = floor = 0`, baseline `lid = 22,801.493 N/m`), leaving `12` both-valid positive common rows (baseline mean imbalance `1.000000`, candidate mean imbalance `0.980523`).

### Item 4 — Separate Judgments & Pre-Registered Official Disposition
1. **Endpoint reach (`4.500 mm`)**: **미수렴 (`NOT_REACHED`)** — converged through `2.750 mm` (step 26), failed at `2.875 mm` (step 27, `DIVERGED_LINE_SEARCH` 36 iters), `31` steps (`3.000..4.500 mm`) unattempted.
2. **Penetration limit (`0.100 µm`) & negative normal force**: **수렴 구간(`0..2.750 mm`) 내 한도 충족·음수 0건, 이후(`2.875..4.500 mm`) 결측** (`max_pen = 0.037663 µm <= 0.100 µm`; baseline exceeded at `4.390625 mm` with `0.101975 µm`).
3. **Rate-dependent plate pressure change**: **공통 수렴 구간(`0.250..2.750 mm`)에서 명확한 속도 의존성 관측** — earlier floor load transfer (`3.750 -> 2.250 mm` on original `0.25 mm` grid; `2.125 mm` on all saved) and substantial lid/floor pressure differences at `2.750 mm` (`+0.010615 MPa` lid, `+0.006872 MPa` floor, `-14.06%p` imbalance).
4. **Quasi-static interpretability scope & official disposition**: **`SCHEDULE_INCOMPLETE` (`candidate_for_further_quasistatic_check: false` / 미판정 · 후속 준정적 검증 후보 미채택)**. Per `scope/lid4x_rate4500_registration.md`: *"미수렴이면 실패 걸음과 마지막 수렴 위치, 거기까지의 수치만 보고한다. 뒤쪽 공통 위치가 모이지 않으면 그 구간의 개선 여부는 미판정이다. 8 mm 연장과 49원판 실행은 이번 범위 밖이다."* Two speeds alone cannot confirm quasi-static limit pressure regardless, and `8 mm` extension / `49-disk` runs remain on hold.

### Item 5 — Post-Unblinding Reconciliation, Provenance & Findings
- **`compare_after/` reconciliation**: `paired_plates.csv` (`30/30` rows, `0` null mismatches, `maxDiff = 0.000e+00` across all force/pressure/imbalance/delta columns), `comparison.json` (`half_history` `27×5` max diff `1.82e-12 N/m`; all verdicts/metrics exact match), and `report.md` all match independent blind verification 100%.
- **Provenance & sanitization audit (`originals/`)**:
  - `baseline_sanitized.tar.gz`: `670` regular files; `669/670` byte-identical to `baseline_original_member_hashes.txt` (original TAR `1a5a1e2b...`), only `solver.log` redacts 1 input path to `<run>/mini.i` (`0558e1d8... -> 5e5e97ff...`); `668/668` match `blind_zip/baseline` (`inputs.sha256`, `prior.csv` excluded from blind bundle).
  - `candidate_sanitized.tar.gz`: `604` regular files; `603/604` byte-identical to `candidate_original_member_hashes.txt` (original TAR `fd8668d5...`), only `solver.log` redacts 1 input path to `<run>/mini.i` (`998edb6d... -> b3f462fe...`); `602/602` match `blind_zip/candidate` (`inputs.sha256`, `prior.csv` excluded from blind bundle).
- **Findings**:
  - **`P1 = 0`**, **`P2 = 0`**
  - **`P3 = 2`**:
    1. *Provenance boundary*: Repacked shareable TARs carry 1 sanitized log line per arm (`669/670` and `603/604` byte-identical to original member hash lists), so original TAR file-level SHA-256 values are verified indirectly via member hashes + documented redaction; `inputs.sha256` and `prior.csv` (2 files/arm) are excluded from `blind_inputs.zip` while all `1,270` blind members match byte-for-byte.
    2. *Aggregation annotations*: (a) `comparison.json` `final_window` reports `0/8` for both arms (common rows only), while baseline-only stats on the last 8 baseline positions (`4.390625..4.500 mm`) are `8/8` valid, `lid_zero = 4/8`, mean imbalance `0.957359` (candidate `8/8` unattempted → common `0/8` → undetermined); (b) in the 14 common rows, zero-denominator (`lid + floor = 0`) occurs at both `0.000 mm` (both arms) and `1.000 mm` (candidate step 10), accurately left blank/null; (c) candidate's first positive floor reaction is `2.250 mm` on the original `0.25 mm` grid (reported) and `2.125 mm` (step 21, `115.114 N/m`) when including intermediate half-steps.
