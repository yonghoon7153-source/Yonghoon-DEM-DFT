# AGY Independent Review: MOOSE_RESIDUAL4750_20261127

- **Review verdict**: **PASS** (`P1 = 0 · P2 = 0 · P3 = 2`)
- **Diagnostic outcome**: **RESIDUAL_LOCALIZED_TO_INSIDE_2** (nodes `235` [primary] + `557` [secondary] account for **`92.3269%`** of assembled global `||R||_2^2` at `4.750 mm` iter `30`; signed residual vector stagnated across iters `25..30` with `0/108` contact state/facet changes)
- **Status & attribution**: Post-hoc offline diagnostic on saved 2x2 tangential penalty candidate TAR (`efe8cf9b41e917b04d97b616d22fdf903c41b85ed28fb1936dd0851e5999aa36`, zero new physics runs). `4.750 mm` converged reactions remain **MISSING** (`DIVERGED_MAX_IT`, `30` iters), original steps completed remain **`18/32`** (`4.500 mm`), 49-disk production remains **ON HOLD**, and whether friction alone caused non-convergence remains **UNCONFIRMED**.

---

## 1. Blinding Protocol and Input Integrity

1. **Outer bundle (`AGY_MOOSE_RESIDUAL4750_20261127.zip`)**:
   - Size: `6,104,122 B`
   - SHA-256: `4777cd3339b04800c71bf8909b950e8ee5069b64c1b3f3140a1a9ae4ab1a6f0f`
   - Outer `SHA256SUMS`: `12/12 OK, 0 BAD`
2. **Strict blind execution (before opening `originals/` or `compare_after/`)**:
   - Opened only `scope.md`, `REQUEST.txt`, and `blind_inputs.zip` (`2,085/2,085` internal `SHA256SUMS` OK).
   - Executed independent C# 5.0 verifier (`code/verify_moose_residual4750.cs`, `ucrtbase.dll` `strtod`) strictly on `blind_inputs.zip` to generate 3 raw audit tables.
   - Pre-unblinding SHA-256 lock (`tables/blind_pre_compare_sha256.txt`, sealed `2026-11-27T05:52:08Z`):
     - `code/verify_moose_residual4750.cs`: `2eea872f5583208cd57aa51ad5cd95c798d3bd8cbf2ef820c6a0e54f24445c1d`
     - `tables/blind_res4750_integrity_norms.txt`: `27318a2327aabf1618b941064e62451acdfafdbe515c0af08ce361c74ab088b8`
     - `tables/blind_res4750_nodes_vectors.txt`: `508bafd823e47cf3b7bd01cc05fe1b70e731ea85c8b6d4ae899b7820ad572849`
     - `tables/blind_res4750_contacts_mesh_scope.txt`: `30cfffafd61d3d200be6a3726918dc8f3331a0edd66295ba45f24710234bb53c`
3. **Post-unblinding raw TAR verification (hash only; raw TAR excluded from this ZIP)**:
   - `originals/tangential_penalty32.tar.gz` (`3,012,050 B`): SHA-256 `efe8cf9b41e917b04d97b616d22fdf903c41b85ed28fb1936dd0851e5999aa36` — `2,085/2,085` blind files byte-identical (`0` diffs; 4 expected non-blinded meta files in TAR: `input_check.txt`, `prior.csv`, `source.tar.gz`, `tangential_penalty32_result.json`).
   - `mini.msh` (`68,705 B`, `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f`) and `solver.sha256` (`6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`) match prior sealed records.

---

## 2. Independent Verification Summary

### (1) Log Timeline and 1,688-DOF Signed Residual Norm Reconstruction
- `mini.csv` contains `21` data rows ending at `4.500 mm` (`time = 0.002253889371960847 s`); `4.750 mm` has **no saved row**.
- `solver.log`: Step `20` (`4.500 mm`, `iters 0..9`, converged) and Step `21` (`4.750 mm`, `iters 0..30`, `DIVERGED_MAX_IT` at `30`).
- All 7 target snapshots (`20/9` + `21/25..30`) reconstruct `1,688/1,688` signed DOFs (`844` nodes x `disp_x, disp_y`; `0` duplicates, `0` non-finite) matching printed `|R|` within `max_rel_err = 3.598130e-07 <= 6e-7` (`0` failures):
  - `20/9`: printed `1.213827e-06`, recon `1.2138274367507081e-06` (`rel = 3.60e-07`)
  - `21/25..30`: printed `8.609917e+02` (all 6), recon `860.9917360` -> `860.9917123` (`rel <= 4.18e-08`)

### (2) Signed Residual Vector Stagnation, Top-5 Nodes, and Component Shares
- **Vector stagnation (answers `scope.md` Question 1)**:
  - Adjacent signed 1,688-DOF vector difference norms `||r^(k) - r^(k-1)||_2` across Step 21 iters `25..30`:
    - `25 -> 26`: `8.042549e-06`
    - `26 -> 27`: `8.048065e-06`
    - `27 -> 28`: `8.040716e-06`
    - `28 -> 29`: `8.162391e-08`
    - `29 -> 30`: `8.595344e-08`
  - Full span `25 -> 30`: `||r^(30) - r^(25)||_2 = 2.429262e-05` (`2.82e-08` of `|R|`). The signed residual vector itself is truly stagnated, not oscillating.
- **Step 21 Iter 30 (`4.750 mm`) Top-5 Nodes (denominator = full 1,688-DOF sum of squares `741,306.7286`, global `x = 13.1547%`, `y = 86.8453%`)**:

| Rank | Node | Contact Membership | `r_x` (assembled) | `r_y` (assembled) | Total Share | `x` Share | `y` Share |
|---:|---:|---|---:|---:|---:|---:|---:|
| 1 | `235` | `primary: inside_2 (104)` | `-3.081001` | `-779.345513` | **`81.9349%`** | `0.0013%` | `81.9336%` |
| 2 | `557` | `secondary: inside_2` | `+277.002598` | `-17.498715` | **`10.3920%`** | `10.3507%` | `0.0413%` |
| — | **Top-2** | **Both sides of `inside_2`** | — | — | **`92.3269%`** | `10.3520%` | `81.9749%` |
| 3 | `572` | interior/non-secondary | `+7.206539` | `+82.113366` | `0.9166%` | `0.0070%` | `0.9096%` |
| 4 | `285` | interior/non-secondary | `-63.782197` | `+28.938737` | `0.6618%` | `0.5488%` | `0.1130%` |
| 5 | `282` | interior/non-secondary | `+17.820278` | `+67.285498` | `0.6536%` | `0.0428%` | `0.6107%` |
| — | **Top-5** | — | — | — | **`94.5588%`** | — | — |

- Max `|DOF|` across all 6 iters `25..30`: node `235` `disp_y = -779.345513` (`81.9336%` of total `||R||_2^2`).
- At `4.500 mm` (`20/9`, converged `|R| = 1.213827e-06`), global shares are `x = 35.2891%`, `y = 64.7109%`, top-5 nodes are `283 (22.9250%)`, `398 (8.8489%)`, `394 (7.8534%)`, `281 (6.6299%)`, `571 (5.8198%)` (sum `52.0769%`).

### (3) 12x9 Contact Audit and Independent Mesh/Topology Endpoint Proof
- **12 contact pairs x 9 secondary nodes (`108` slots)**:
  - Across Step 21 iters `25..30` (5 adjacent transitions): **`0/108`** state changes and **`0/108`** facet changes (`20` active nodes unchanged).
  - Between `4.500 mm` (`20/9`) and `4.750 mm` (`21/25`): `inside_2:557` is the sole active node whose state/facet changed, transitioning from sticking `ms=1` on `200/1` (`nf = 2,074.085 N/m`) to slipping `ms=3` on `202/1` (`nf = 1,717.912 N/m`, `|t| = 858.956 N/m = 0.5*nf`, `dslip = 8.596e-6 m` steady across iters `25..30`).
- **Gmsh `mini.msh` + `topology_elements_0000.csv` + `topology_primary_inside_2_0000.csv` proof**:
  - 844-node coordinate mapping: `max_coord_err = 7.065e-16 m`.
  - MOOSE elem `199` (`el+1 = 200`, side `1`): `gmsh_elem = 232` (`centroid_err = 0.0 m`), quad `[232, 233, 235, 234]`, side-1 endpoints **`[233, 235]`** (`on_primary_104 = True`).
  - MOOSE elem `201` (`el+1 = 202`, side `1`): `gmsh_elem = 234` (`centroid_err = 0.0 m`), quad `[234, 235, 237, 236]`, side-1 endpoints **`[235, 237]`** (`on_primary_104 = True`).
- **Global residual vs. assembly terms**: `TopResidualDebugOutput` sums all assembled nodal contributions (elastic internal + normal contact + tangential friction); individual term contributions are not separated, so friction as the sole cause remains **unconfirmed**.

---

## 3. Findings (P1 / P2 / P3)

- **P1 (Critical / Blocking)**: `0`
- **P2 (Moderate / Methodological)**: `0`
- **P3 (Minor / Scope & Diagnostic Notes)**: `2`
  - **P3-1 (Post-hoc localization scope and prefix-history caution for `inside_2`)**: Because assembled nodal residuals combine elastic, normal-contact, and friction contributions, localization to `inside_2` (`235`/`557`, `92.3269%`) only narrows the next diagnostic/formulation target and does not establish friction as the sole cause (correctly noted in `compare_after/report.md`). Since `inside_2` is already active from `1.000 mm` through `4.500 mm` (sticking `nf = 2,074 N/m`), any follow-up candidate modifying `inside_2` must explicitly check force-history deviations across `0..4.500 mm`.
  - **P3-2 (Window scope vs. full-log norm check and floating-point rounding)**: This blind C# verifier audited all 7 target snapshots (`20/9` + `21/25..30`, `max_rel_err = 3.598130e-07 <= 6e-7`), while `compare_after/code/residual4750.py` additionally validated all `122` printed norms in `solver.log`. Differences between C# `double` summation and Python `math.fsum` on reconstructed norms are `<= 2.0e-12` (`<= 2.3e-15` relative), pure IEEE-754 rounding with zero impact on any metric.
