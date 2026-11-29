# AGY Independent Review — `MOOSE_LID4X_RATE4500_SPLIT2875_20261129`

- **Verification Verdict**: **PASS** (`P1 = 0`, `P2 = 0`, `P3 = 2` / `HYGIENE_HITS = 0` / zero new solver runs)
- **Research Disposition**: **`ENDPOINT_CONVERGED` (local `2.875 mm` reach only)** — timestep convergence, single failure cause, and `4.500 mm` quasi-static acceptability remain **UNDETERMINED** (`candidate_for_further_quasistatic_check = false`; `8 mm` extension & `49-disk` remain **HOLD**). Verification PASS does **not** constitute approval for new runs or quasi-static acceptance.
- **Input package**: `AGY_MOOSE_LID4X_RATE4500_SPLIT2875_20261129.zip` (`1,627,608 B`, SHA-256 `7a37f78c763a1534ad66dc67db3e4b1dd7b585a3c76c69b796d966f7dd431490`)
- **Integrity**: Outer `SHA256SUMS` `21/21 OK`; `scope/registration.md` matches `scope/registration.sha256` (`969fa139...`); `blind_inputs.zip` `1,248/1,248 OK` (`baseline 602` + `candidate 646`).
- **Blind protocol**: Independent C# verifier (`code/verify_moose_lid4x_rate4500_split2875.cs`) ran strictly on `scope/` + `blind_inputs.zip` and sealed `tables/blind_pre_compare_sha256.txt` **before** opening `originals/` or `compare_after/`.

---

## 1. Pre-Unblinding Sealed Artifacts (SHA-256)

| File | SHA-256 (Sealed Pre-Unblinding) |
|---|---|
| `code/verify_moose_lid4x_rate4500_split2875.cs` | `92b60ba6d6eada13376b189fac222b565894b4b2353cc2f19e8ebcad5617d66f` |
| `tables/blind_split2875_deck_scope.txt` | `3ea3479d7d815407a63f8c52ab6c6f2d8b3dfe4a72876e25f7ac3c67b0c345af` |
| `tables/blind_split2875_prefix_local_plates.txt` | `a86b2ba331a8b07228a5b7791dd06f57ae7c7d744100401891f84b101cc42b02` |
| `tables/blind_split2875_nodal_window_disposition.txt` | `4dba47ddee9c1d89aefc386cde5849286250647117507120612d10eed93a01fb` |

---

## 2. Independent Verification Summary (Prompt Items 1–5)

### Item 1 — Single Experimental Change, Local Scope, Deck & Execution Metadata
- **Preserved initial state, solver & physics**: Byte-identical `mini.msh` (`dc1f1585...`), `base_mesh_sha256` (`2eeb3ada...`), `width_m = 0.20069087894614654 m`, `solver.sha256` (`6f52be1d...`), `input_check.txt` (`Syntax OK`), and `18/20` top-level `mini.i` sections — including `[Functions]` (plate velocity fixed at `-0.9982743731749959*t`), `[Contact]` (`lid=4e11` `4/4`, other 18 pairs `1e11` `18/18`, `inside` Coulomb friction `0.5` `6/6`, wall/plate frictionless `16/16`), `[Kernels]` (`InertialForce`), `[Materials]`, `[BCs]`, `[Preconditioning]`, `[Outputs]`, plus `NewmarkBeta` (`0.25/0.5`), `PJFNK/lu NONZERO/bt`, `nl_rel_tol=1e-6`, `nl_abs_tol=2e-7`, `nl_max_its=60`, `dtmin=7.6694846684778832e-06`, `abort_on_solve_fail=true`.
- **Single variable & scope-derived `time_sequence` (`[Executioner]`)**:
  - Baseline: `59` timestamps (`num_steps=58`, `end_time=0.0045077787439216947 s`, target `4.500 mm`).
  - Candidate: `29` timestamps (`num_steps=28`, `end_time=0.0028799697530610827 s`, intentionally limited to local target `2.875 mm`).
  - First `27` timestamps (`0..2.750 mm`) match identically (`max diff = 0 s`). Candidate inserts **one** timestamp at index `27` (`t = 0.0028173617149510593 s`, `2.8125 mm`), splitting baseline's `2.750->2.875 mm` (`dt = 125.216076 µs`) into two exact halves (`62.608038 µs` each, exact ratio `0.500000000000000`).
  - Removing index `27` from candidate's `29` timestamps recovers **ONLY baseline's `28`-timestamp prefix `0..2.875 mm` (`indices 0..27`, `max diff = 0 s`)** — NOT baseline's full `59`-timestamp `4.500 mm` schedule (`31` trailing timestamps `3.000..4.500 mm` are omitted by the local scope limit). `end_time` (`= t_base[27]`) and `num_steps = 28` (`= 27 + 1`) are strictly derived from that local scope limit + single midpoint split.
- **Verification guards (`[UserObjects]`)**: Candidate preserves `hs_guard_0` byte-for-byte and adds `hs_guard_1..26` (`27/27` `Terminator`, `fail_mode = HARD`, tolerances `1e-14 s` / `1e-12 m` / `1e-7 N/m`, `guard_hits = 0`); verification-only, zero physics or convergence relaxation.
- **Execution metadata (`run.txt` & `solver.log`)**:
  - Baseline: `SOLVER_INVOCATIONS=1`, `RETRIES=0`, `WALL_SECONDS=300`, `CPU=0`, `37 s` wall (`33.92 s` solver), `SOLVER_RC=1` (failed step 27 `2.875 mm`).
  - Candidate: `SOLVER_INVOCATIONS=1`, `INPUT_CHECK_INVOCATIONS=1` (explicitly distinguished from loaded solver), `RETRIES=0`, `WALL_SECONDS=300`, `CPU=0`, `21 s` wall (`19.14 s` solver), `SOLVER_RC=0`.

### Item 2 — Prefix Reproduction (`0–2.750 mm`), Local Split & Status Separation
- **Exact prefix reproduction (`steps 0..26`, `0.000..2.750 mm`)**:
  - `mini.csv` (`27` rows × `22` contact pairs): **`594/594`** exact match (`max |d_force| = 0`, `max |d_time| = 0`, `max |d_lid_y| = 0`).
  - Nodal CSVs (`0000..0026`): **`594/594`** byte-identical SHA-256.
  - Printed `Nonlinear |R|` (`steps 1..26`): **`77/77`** exact string match (`max |d_R| = 0`).
- **Status taxonomy (strictly separating failure vs out-of-scope)**:
  - `0.000..2.750 mm` (`steps 0..26`): Both arms converged (`27` saved rows; `1` `t=0` + `11` original `0.25 mm` grid + `15` auxiliary).
  - `2.8125 mm` (candidate step `27`, inserted midpoint): Candidate **CONVERGED** (`2` NL iters); Baseline **NOT IN SCHEDULE / MISSING** (diff = `MISSING`).
  - `2.8750 mm` (candidate step `28` vs baseline step `27`, local target): Candidate **CONVERGED** (`2` NL iters, local target completed, `RC=0`); Baseline **ATTEMPTED & UNCONVERGED** (`DIVERGED_LINE_SEARCH` 36 NL iters, `|R|=3.898453e+03`, reaction/penetration = `MISSING`); baseline-vs-candidate diff = **`MISSING`** (zero interpolation).
  - `3.000..4.500 mm` (baseline steps `28..58`, `31` steps): Baseline = **POST-FAILURE UNATTEMPTED**; Candidate = **OUT OF REGISTERED LOCAL SCOPE** (NOT post-failure unattempted). Original `0.25 mm` grid count remains **`11/18`** (`11/32` of `8 mm`) in both arms (`2.8125` and `2.875 mm` are auxiliary/half-tick positions).

### Item 3 — Plate Forces/Pressures, All-Row Nodal Reconciliation & Penetration
| Local New Position | `lid_fn` / `lid_fy` (`N/m`) | `lid_P` (`MPa`) | `floor_fn` / `floor_fy` (`N/m`) | `floor_P` (`MPa`) | Imbalance | Max Pen (`µm`) | Baseline Diff |
|---|---:|---:|---:|---:|---:|---:|---|
| **`2.8125 mm`** (step 27, inserted) | `0.000` / `0.000` | `0.000000` (actual converged) | `1,720.894` / `-1,720.894` | `0.008575` | `100.00%` | `0.039021` (`inside_0_1` n106) | `MISSING` |
| **`2.8750 mm`** (step 28, local target) | `21,562.620` / `+21,562.620` | `0.107442` | `1,901.791` / `-1,901.791` | `0.009476` | `83.79%` | `0.041710` (`inside_0_1` n106) | `MISSING` |

- **All saved rows 22-pair × 32-node audit**:
  - Baseline (`27 × 22 = 594` CSVs, `19,008` samples): `32` nodes/pair, `max |sum(fn) - csv| = 0` (forward order), `max |lid_fy - lid_fn| = 0`, `max |floor_fy + floor_fn| = 0`, `neg_fn = 0`, max pen `0.037663 µm` (step 26, `2.750 mm`, `inside_0_1` node `106`), `>0.100 µm` exceedances = `0` (`2.875..4.500 mm` missing).
  - Candidate (`29 × 22 = 638` CSVs, `20,416` samples): `32` nodes/pair, `max |sum(fn) - csv| = 0` (forward order; summation-order ULP bound `<= 9.09e-13 N/m`), `max |lid_fy - lid_fn| = 0`, `max |floor_fy + floor_fn| = 0`, `neg_fn = 0`, max pen **`0.041710 µm`** (`0.041710099 µm`, step 28, `2.875 mm`, `inside_0_1` node `106`), `>0.100 µm` exceedances = `0` (`> 2.875 mm` out of scope/unmeasured).
  - Zero-denominator rows (`lid + floor = 0`, imbalance undefined): `0.000 mm` (step 0) and `1.000 mm` (step 10) in both arms.

### Item 4 — Registered Last-8 Window (`scope/final_window.json`) & 6-Way Separate Judgments
- **`scope/final_window.json` (`4.390625..4.500 mm`, 8 `eighth4500` positions — NOT candidate's last 8 rows)**:
  - Baseline valid: **`0/8`** (`8/8` post-failure unattempted; `lid_zero = MISSING`, `mean_imbalance = MISSING`).
  - Candidate valid: **`0/8`** (`8/8` out of registered local scope; `lid_zero = MISSING`, `mean_imbalance = MISSING`).
  - Common valid: **`0/8`**.
- **6 separate judgments & official pre-registered disposition**:
  - **Official Technical Disposition**: **`ENDPOINT_CONVERGED`** (strictly bounded by `scope/registration.md`: prefix reproduced & two new local positions converged/saved; shows local reach under halved `dt` only).
  1. Local `2.875 mm` convergence: **CONVERGED** (`28/28`, `RC=0`).
  2. `4.500 mm` schedule completion: **NOT COMPLETED / OUT OF SCOPE** (`11/18` original `0.25 mm`, `11/32` of `8 mm`).
  3. Penetration limit (`0.100 µm`): **WITHIN LIMIT ON SAVED RANGE (`0..2.875 mm`) ONLY** (`max 0.041710 µm`, `0` exceedances, `0` negative normals; `> 2.875 mm` unmeasured).
  4. Local `dt` sensitivity: **LOCAL REACH OBSERVED ONLY** — timestep convergence / `dt`-independence NOT established (`lid` jumps `0 MPa` at `2.8125 mm` → `0.107442 MPa` at `2.875 mm`, and baseline has no converged `2.875 mm` force).
  5. Velocity sensitivity: **NOT TESTED** (velocity fixed at `0.9982743731749959 m/s`; must NOT be merged with full-speed as a new pure speed comparison).
  6. Quasi-static interpretability: **UNDETERMINED** (`candidate_for_further_quasistatic_check = false`, `original_final_window_common_valid = 0/8`, `8 mm` / `49-disk` / paper-level promotion remain **HOLD / OUT OF SCOPE**).

### Item 5 — Post-Unblinding Reconciliation, Provenance & Findings
- **`compare_after/` reconciliation**: `paired_plates.csv` (`29/29` rows, `maxErr = 0.000e+00`, `0` null mismatches), `comparison.json` (all metrics/verdicts 100% match), and `report.md` (including `candidate/mini.i` SHA-256 `b03590a5...` and `preregistration.sha256` SHA-256 `d78d7fe0...`) all match 100%.
- **Provenance (`originals/`)**:
  - `baseline_sanitized.tar.gz` (`80cef453...`, `604` files): `604/604` match `baseline_shared_member_hashes.txt`, `603/604` match `baseline_original_member_hashes.txt` (`fd8668d5...`), only `solver.log` masks 1 private path → `<run>/mini.i` (`998edb6d... -> b3f462fe...`); `602/602` match `blind_zip/baseline` (`2` excluded: `inputs.sha256, prior.csv`).
  - `candidate_sanitized.tar.gz` (`5a42794d...`, `651` files): **`651/651`** match both `candidate_original_member_hashes.txt` (`e07cd824...`) and `candidate_shared_member_hashes.txt` (`0` masked files, `0` path replacements); `646/646` match `blind_zip/candidate` (`5` excluded: `inputs.sha256, preflight.json, preregistration.sha256, prior.csv, registration.md`).
- **Findings**: **`P1 = 0`**, **`P2 = 0`**, **`P3 = 2`** (repacked shareable TAR member-level provenance boundary + local-scope non-extrapolation / `t=0` positive-penetration notation note).
