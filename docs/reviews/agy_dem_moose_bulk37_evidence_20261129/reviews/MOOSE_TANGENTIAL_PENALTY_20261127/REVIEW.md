# AGY Independent Review: MOOSE_TANGENTIAL_PENALTY_20261127

- **Review verdict**: **PASS** (`P1 = 0 · P2 = 0 · P3 = 2`)
- **Pre-registered disposition**: **Row 1 — `TANGENTIAL_PENALTY_ENDPOINT_CONVERGED`** (blind verifier code: `CANDIDATE_ENDPOINT_CONVERGED`)
- **Development status**: 2x2 tangential penalty candidate (`inside_1`, `inside_3` `formulation = tangential_penalty`, Coulomb `mu = 0.5`, `penalty = 1e8`) converged at `1.500 mm` in 6 Newton updates (`5.0 s`). Original kinematic `mu = 0.5` model remains `5/32` original steps completed (`1.250 mm`) plus separate auxiliary midpoint `1.375 mm` converged, with `1.500 mm` reactions **MISSING / UNMEASURED** (`DIVERGED_LINE_SEARCH`, iter 22). 49-disk production remains **ON HOLD**.

---

## 1. Blinding Protocol and Input Integrity

1. **Outer bundle (`AGY_MOOSE_TANGENTIAL_PENALTY_20261127.zip`)**:
   - Size: `3,719,869 B`
   - SHA-256: `0e94b8cc9d1674b4cf39c57cbdcb9c8935649209e531a490bbbd2d0c9ad56e81`
   - Outer `SHA256SUMS`: `8/8 OK, 0 BAD`
2. **Strict blind execution (before opening `originals/` or `compare_after/`)**:
   - Only `scope/tangential_penalty_registration.md`, `REQUEST.txt`, and `blind_inputs.zip` (`1,484/1,484` internal `SHA256SUMS` OK: baseline `878`, observed `606`) were opened during blind verification.
   - Independent C# 5.0 verifier (`code/verify_moose_tangential_penalty.cs`, using `ucrtbase.dll` `strtod` + `decimal` summation) was executed strictly on `blind_inputs.zip` to produce 3 raw audit tables.
   - Pre-unblinding SHA-256 lock (`tables/blind_pre_compare_sha256.txt`, sealed `2026-11-27T05:24:32Z`):
     - `code/verify_moose_tangential_penalty.cs`: `5bd6cfcac11d49f83df135bf25fa45f179c2dbabb856e35ebf0df64fc2ff270f`
     - `tables/blind_tangential_penalty_deck_prefix.txt`: `8b33c5cc6a42a819a6d470f324bc5541108b0fba8fe7b55e9d358c19ac6e916f`
     - `tables/blind_tangential_penalty_endpoint.txt`: `70fb63cc7f9862d26adea0c49568b0858974a5f4f91dc81746b010df19f8b2e2`
     - `tables/blind_tangential_penalty_disposition.txt`: `93a5d5da750db11d4497556dcb0a11e0d47399f5e98a5e5d1122161895b1016a`
3. **Post-unblinding raw TAR verification (hashes only; raw TARs excluded from this ZIP)**:
   - Baseline TAR (`split1500_reference.tar.gz`, `1,136,845 B`): SHA-256 `d89db6a9719961e6c326eba341bb9fd167828c8f3a475717bf1b9c6ffdc3b64d` — `878/878` blind files byte-identical (`0` diffs; 4 expected non-blinded meta files in TAR: `input_check.txt`, `prior.csv`, `source.tar.gz`, `split1500_result.json`).
   - Candidate TAR (`tangential_penalty_observed.tar.gz`, `728,521 B`): SHA-256 `fe19d0574d7e14162c01aea06929a2f292c09f3014156b43f240fbde49f4c877` — `606/606` blind files byte-identical (`0` diffs; 4 expected non-blinded meta files in TAR: `input_check.txt`, `prior.csv`, `source.tar.gz`, `tangential_penalty_result.json`).
   - `source.tar.gz` SHA-256 matches `5766da178d7dc976fc9193236c165b79216e4b744b5bff86b0b9686f27aea9b8`, `prior.csv` is byte-identical to `baseline/mini.csv`, and release pin is `0ff3be01ceec4238c666d310a217ce3d9d71e5cb`.

---

## 2. Independent Verification Summary

### (1) Deck Specification, Fixed Parameters, and Prefix `0..1.375 mm`
- **Mesh and solver binary**:
  - `mini.msh` byte-identical (`68,705 B`, SHA-256 `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f`).
  - `solver.sha256` identical (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`).
- **Contact block audit (all 12 pairs)**:
  - `inside_1` (`107/101`) and `inside_3` (`109/115`): ONLY `formulation = kinematic` changed to `formulation = tangential_penalty`, while keeping `model = coulomb`, `friction_coefficient = 0.5`, `penalty = 1e8`, and no `normal_smoothing_distance`.
  - All other 10 contact pairs (`inside_0`, `inside_2` with `normal_smoothing_distance = 0.1`, `floor_0/1`, `left_0/1`, `right_0/1`, `lid_0/1`) are 100% identical to `split1500`.
- **Non-contact core and guards**:
  - Stripping `inside_1/3` `formulation` lines and `[UserObjects]` guards yields 100% identical decks (lid speed, 9-point `time_sequence` `[0,1,2,3,3.5,4,5,5.5,6]*dt` with `max_err = 0.0 s`, `dtmin = 0.49*dt`, `line_search = bt`, `nl_rel_tol = 1e-6`, `nl_abs_tol = 2e-7`, `nl_max_its = 30`, `abort_on_solve_fail = true`, outputs).
  - Prefix guards: `TANGENTIAL_PENALTY_PREFIX_MISMATCH_0..7` (`8/8`, `fail_mode = HARD`, `error_level = INFO`); `0` guard triggers in `solver.log`.
- **Common prefix `0..1.375 mm` (8 saved times, 96 reaction values)**:
  - `mini.csv` header and rows `0..7` are `8/8` raw-line identical (`max_t = 0.0 s`, `max_y = 0.0 m`, `max_f = 0.0 N/m`).
  - Prefix trace CSVs (Steps `0..7`, incl. `topology.csv`): `480/480` byte-identical (`0` text cell changes, `0.0` max numeric diff).
  - Steps `1..7` `solver.log` printed `|R|`: `28/28` exact string matches.

### (2) `1.500 mm` Endpoint (Calc Step 8, `6.0*dt = 0.0007512964573202825 s`)
- **Run log and convergence**:
  - Execution metadata: `CPU=0`, wall time `5.0 s` (`2026-11-27T05:18:19Z` to `05:18:24Z`, limit `300 s`), `RETRIES=0`, `SOLVER_RC=0`, `READER_RC=0`, `step_cuts=0`.
  - Baseline (`split1500`, original kinematic `mu = 0.5`): `DIVERGED_LINE_SEARCH` at iteration `22` (`|R| = 3.074278e+01`), no row 8 in `mini.csv` -> **MISSING / UNMEASURED**.
  - Candidate (`tangential_penalty` on `inside_1/3`, `mu = 0.5`, `penalty = 1e8`): converged in `6` Newton corrections (`0..6`, `7` printed norms), final `|R| = 4.588508e-04` (all 7 `[DBG]` 1,688-DOF L2 reconstructions agree with printed `|R|` within `2.08e-07` relative error).
  - Active node trajectory at Step 8: `inside_1:106` locks into sticking (`ms=1`, `250/1`) from iter 2 through iter 6; `inside_3:573` slips (`ms=3`) while alternating `346/1 -> 344/1 -> 346/1` on iters 2–4, then transitions to sticking (`ms=1`, `344/1`) on iters 5–6 and converges cleanly.
- **12 Reactions, 5 Group Sums, and `0008_0006` 9-Node Cross-Check**:

| Contact Group | 1.500 mm Candidate Sum (N/m) | Component Breakdown (N/m) | Active Nodes (`0008_0006`) |
|---|---:|---|---|
| Lid (`lid_0 + lid_1`) | `18,721.890345236712` | `lid_0 = 9360.736224047338`, `lid_1 = 9361.154121189375` | `lid_0`: 3 (`ms=2`), `lid_1`: 3 (`ms=2`) |
| Inside (`inside_0..3`) | `858.5889431026688` | `0`, `89.60853043142181`, `668.7449260880053`, `100.2354865832417` | `106(ms=1)`, `557(ms=1)`, `573(ms=1)` |
| Left (`left_0 + left_1`) | `637.955226338946` | `left_0 = 0`, `left_1 = 637.955226338946` | `267(ms=2)` |
| Right (`right_0 + right_1`) | `637.9765414974559` | `right_0 = 0`, `right_1 = 637.9765414974559` | `525(ms=2)` |
| Floor (`floor_0 + floor_1`) | `0` | `floor_0 = 0`, `floor_1 = 0` | `0` (converged measured `0` in **candidate only**) |

- **9-node raw CSV cross-check (`contact_<pair>_nodes_0008_0006.csv`, 9 unique nodes each)**:
  - `12/12` finite reactions; `0` malformed node files.
  - Maximum `|mini.csv - 9-node sum|`: `2.842171e-14 N/m` (at `inside_3`, exact decimal diff `1.0e-13 N/m` from 15- vs 17-digit serialization rounding; well below `1e-7 N/m`).
- **Model attribution**:
  - Converged `floor = 0 N/m` at `1.500 mm` (and all 9 stored rows `0..1.500 mm`) belongs strictly to the **tangential penalty candidate** (`0..1.375 mm` `floor = 0` is shared by both models).
  - `1.500 mm` **MISSING / UNMEASURED** belongs to the **original kinematic `mu = 0.5` model** (`split1500`).

### (3) Pre-Registered Disposition and Scope
- Satisfies Row 1 of `scope/tangential_penalty_registration.md`: prefix matches + `1.500 mm` converged -> record the 12 finite reactions under the tangential penalty candidate and preserve original kinematic `1.500 mm` as missing.
- Original kinematic `mu = 0.5` completion scope: `5/32` original steps (`1.250 mm`) + separate auxiliary midpoint `1.375 mm`; 49-disk production remains **ON HOLD**.

---

## 3. Findings (P1 / P2 / P3)

- **P1 (Critical / Blocking)**: `0`
- **P2 (Moderate / Methodological)**: `0`
- **P3 (Minor / Scope & Numerical Notes)**: `2`
  - **P3-1 (Simultaneous two-pair change and single-endpoint scope)**: Because `inside_1` and `inside_3` were switched to `tangential_penalty` (`penalty = 1e8`, `mu = 0.5`) simultaneously, individual pair contributions cannot be separated (correctly stated in `compare_after/report.md`). Additionally, while `inside_1:106` and `inside_3:573` both converged in sticking state (`ms = 1`) at `1.500 mm`, `inside_3:573` briefly alternated `346/1 <-> 344/1` in slipping state (`ms = 3`) on iters 2–4 before locking at iter 5–6; any follow-up `8.000 mm` (32-step) candidate run requires separate registration to verify prefix reproduction (`9` rows, `108` forces), penalty stiffness adequacy, and first positive floor reaction timing.
  - **P3-2 (1-ULP IEEE-754 summation difference on `inside` group sum)**: C# left-to-right `double` summation gives `inside = 858.58894310266885 N/m`, whereas Python `math.fsum` in `compare_after/comparison.json` gives `858.5889431026687 N/m` (`1.14e-13 N/m`, 1 ULP). Together with the `2.842171e-14 N/m` (2 ULP) formatting difference on `inside_3` between `mini.csv` and `0008_0006`, these are pure IEEE-754 rounding artifacts with zero impact on any verification criterion.
