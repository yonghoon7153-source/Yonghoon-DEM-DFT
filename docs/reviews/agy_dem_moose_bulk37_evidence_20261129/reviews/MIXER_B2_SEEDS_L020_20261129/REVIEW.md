# AGY Independent Review — `MIXER_B2_SEEDS_L020_20261129`

- **Verdict**: **PASS** (`P1 0 · P2 0 · P3 2`)
- **B2 Three-Seed Endpoint Verdict (`0.10 -> 1.00`, `S1/S2/S3`)**: All 3 seeds move in the expected direction on both metrics, but the **joint `2.0%p` pre-registered criterion is NOT simultaneously met**:
  - **Metric 1 (SE cluster fraction)**: mean **`-1.7691%p`**, two-sided 95% paired t-CI (`df = 2`) **`[-1.9327, -1.6054]%p`** → upper bound `-1.6054%p > -2.0%p` → **`2.0%p` reduction criterion NOT MET**.
  - **Metric 2 (AM-attached SE fraction)**: mean **`+4.2359%p`**, two-sided 95% paired t-CI (`df = 2`) **`[+3.7146, +4.7572]%p`** → lower bound `+3.7146%p >= +2.0%p` → **`2.0%p` increase criterion MET**.
- **Ladder Primary Comparison Verdict (`0.50 - 0.20`)**: **`TECHNICAL_MISSING` / DOES NOT HOLD** — `L020` restart frame `146` (`step 4,814,496`) passes Drum/Front/Back STL phase tolerance (`<= 0.602 nm <= 2 nm`), but **`98,734 / 100,000` particle states differ by ID** from `original_146.dump`, triggering pre-registered gate abort (`exit 2:0`, `state FAILED`). `0.50` (`73.1974%` clustered, `13.2464%` AM-attached) remains a standalone value only.
- **Request**: `PROMPT_AGY_MIXER_B2_L020.txt` (0 new DEM runs; independent blind verification of B2 3-seed paired stats, local 2 GB raw TAR archives, 8-frame raw-coordinate 3D contact graphs, and L020 frame 146 particle/STL overlap audit)
- **Independent Verifier**: `code/verify_mixer_b2_seeds_l020.cs` (C# / .NET Framework, compiled and executed strictly against `blind_inputs.zip` and local archived raw TARs before opening `compare_after/`)

---

## 1. Pre-Unblinding Cryptographic Commitment (`tables/blind_pre_compare_sha256.txt`)

Recorded prior to opening `compare_after/`:

```text
2b8c0afc11e345e055dc4d47e7714fe098dcd6e7499d697829019bf5da0072a0  code/verify_mixer_b2_seeds_l020.cs
9e93f969a6e2141051be10c2fa5df1127e3461d0a4cea889c55ddfb51d16bc65  tables/blind_b2_3seed_stats.txt
eaabaa789cb54e395805e7e6e5e8d21eed5c153d0038a129783635197f0ecff8  tables/blind_raw_tar_and_contact_audit.txt
02bcbb116c224b4bf12b5abca60b28a0473ee953c1859a80c1b443ba83d11677  tables/blind_l020_overlap_and_stl.txt
e6e174e747786fc2881fca1bab421c575d0ea5fc5a95eb8d6b3dca98fc23880e  tables/blind_final_verdicts.txt
```

---

## 2. Independent Verification Summary

### 2.1 Item 1 — B2 `0.10 -> 1.00` Three-Seed Paired Statistics (`tables/blind_b2_3seed_stats.txt`)
- **Frame & integer restoration audit (`600` frames across `S1U..S3C`)**:
  - Each arm has exactly `100` evaluation frames (`134..233`, steps `4,418,784 .. 7,683,408`), `100/100` step-aligned between `U` and `C` for every seed, with frame `34` (`step 1,121,184`) excluded from all averages.
  - Constant denominator `N_SE = 99,158` (`AM_P = 132`, `AM_S = 710`, total `100,000`) across all `600` frames.
  - Exact integer numerator restoration: Metric 1 numerator `round(se_frac_in_clusters * N_SE)` equals `N_SE - hist_components["1"]` with **`0 / 600` discrepancies** (`max recon err = 0.0`); Metric 2 numerator `round(se_attached_any_frac * N_SE)` reconstructs the stored float to `<= 2.78e-17`.
- **Per-arm means & per-seed paired `C - U` (`%p`)**:

| Seed | U Cluster (%) | C Cluster (%) | Cluster `C - U` (`%p`) | U AM-Attach (%) | C AM-Attach (%) | AM-Attach `C - U` (`%p`) |
|---|---:|---:|---:|---:|---:|---:|
| `S1` (`32452843`) | `74.075677` | `72.261088` | `-1.814589` | `10.993384` | `14.997045` | `+4.003661` |
| `S2` (`49979687`) | `74.050858` | `72.251709` | `-1.799149` | `10.565965` | `14.858267` | `+4.292301` |
| `S3` (`67867967`) | `73.894784` | `72.201234` | `-1.693550` | `10.505244` | `14.917082` | `+4.411838` |
| **3-seed mean** | — | — | **`-1.769096`** | — | — | **`+4.235933`** |
| **95% paired t-CI (`df=2`)** | — | — | **`[-1.932748, -1.605444]`** | — | — | **`[+3.714648, +4.757218]`** |
| **Registered `2.0%p` gate** | — | — | **NOT MET** (`upper > -2.0%p`) | — | — | **MET** (`lower >= +2.0%p`) |

- Exact `t_{0.975, df=2} = sqrt(722/39) = 4.302652729749` (closed form). Joint `2.0%p` criterion: **NOT JOINTLY MET**.

### 2.2 Item 2 — Receipts, Local 2 GB Raw TAR Audit & Verification Scope Separation (`tables/blind_raw_tar_and_contact_audit.txt`)
- **Receipts (`6/6`)**: all 6 arms (`S1U..S3C`) report `runner_rc = 0`, `frame_count = 234`, `w9 = LIVE_TERMINAL_MATCH`, `return_ready = true`, and `receipts/*.json` `b2_full_result.tar.gz` SHA-256 matches `raw_locations.json` `full_sha256` `6/6`.
- **Direct streaming audit of the 4 new local 2.17 GB raw TARs (`S2U, S2C, S3U, S3C`)**:
  - Full archive SHA-256: **`4 / 4` exact match** (`S2U 004398fa...`, `S2C b8511bb2...`, `S3U 226f76dd...`, `S3C a0480e70...`).
  - Dump file count inside each TAR (`post/mix_*.liggghts`): **`4 / 4` exact `234` dumps**.
  - Frame `34` + frames `134..233` (`101` dumps per arm × `4` arms = `404` dumps): **`404 / 404` exact SHA-256 match** AND **`404 / 404` exact `ITEM: TIMESTEP` match** against `observations/*.json`.
- **Explicit separation of verification scopes**:
  - **Scope A — Independent raw-coordinate 3D contact-graph recomputation**: directly parsed raw `(id, type, x, y, z, radius)` from the local 2 GB TARs on frames `134` (`4,418,784`) and `233` (`7,683,408`) of all 4 new arms (`8` raw 100,000-particle dumps = **`800,000` raw particles**), executed an independent 3D spatial-grid strict-overlap (`d^2 < (r_i + r_j)^2`) + Union-Find contact graph, and matched **`8 / 8` frames with exact 0 integer difference** across all `13` metrics (`N_AM_P`, `N_AM_S`, `N_SE`, `SE-SE`, `AM_P-SE`, `AM_S-SE`, clustered SE count, largest component, `n_components`, `hist["1"]`, `attAny`, `attAM_P`, `attAM_S`).
  - **Scope B — Stored-observation arithmetic verification**: verified all `600` frames across `S1U..S3C` from `observations/*.json` (integer numerator/denominator restoration `600/600`, step-paired `C - U`, frame SDs, resolution bands, and `df = 2` paired t-intervals).

### 2.3 Item 3 — L020 Frame `146` Exhaustive ID Audit & STL Phase Verification (`tables/blind_l020_overlap_and_stl.txt`)
- **Dump metadata**: `restored_step = 4,800,000`; `original_146.dump` (`9db6bab2...`) vs `resumed_146.dump` (`c8fe76a3...`): exact match on `TIMESTEP = 4,814,496`, `NUMBER OF ATOMS = 100,000`, `BOX BOUNDS = [-0.0144707, 0.0144707]^3`, and atom ID set `1..100,000` (`0` missing).
- **Per-field mismatch counts across `100,000` particles (by ID)**:
  - `type`: `0`, `radius`: `0`
  - `x`: `98,718` (`max |dx| = 2.342e-4 m`), `y`: `98,718` (`max |dy| = 2.173e-4 m`), `z`: `98,733` (`max |dz| = 1.934e-4 m`)
  - `vx`: `98,734` (`max |dvx| = 0.1875 m/s`), `vy`: `98,734` (`max |dvy| = 0.3117 m/s`), `vz`: `98,734` (`max |dvz| = 0.2288 m/s`)
  - `fx`: `85,487` (`max |dfx| = 2.846e-3 N`), `fy`: `85,487` (`max |dfy| = 2.154e-3 N`), `fz`: `85,487` (`max |dfz| = 5.602e-3 N`)
  - Combined unequal particle states: **`98,734 / 100,000`** (`1,266` exact matches).
  - First mismatch: lowest atom ID is **`id = 1`** (`type 1`, `dx = +3.287e-6 m`, `dvx = -1.731e-2 m/s`); first atom in original dump file line order is **`id = 1055`** (`type 3`, `orig x = -3.011448e-4 m` vs `res x = -2.987050e-4 m`, matching `gate_error.json`).
- **STL phase transformation (`SCALE = 0.0251665`, `+theta = (4,814,496 - 1,121,213) * 2*pi*2.373e-7 / 0.782508 = 7.037224520909 rad = 403.203265 deg`, slot-order-preserving bijective triangle match)**:
  - For all 3 parts: `r_max = 0.012583 m`, `2 * r_max * sin(0.05°/2) = 1.0981e-5 m`, so registered tolerance `min(2 nm, 2r sin(0.05°/2)) = 2.000e-9 m` (`2 nm`).
  - `Drum` (`78` tris): max vertex error **`0.602123 nm`** (`6.021235e-10 m <= 2 nm`) → **PASS**
  - `Front` (`39` tris): max vertex error **`0.602123 nm`** (`6.021235e-10 m <= 2 nm`) → **PASS**
  - `Back` (`39` tris): max vertex error **`0.522783 nm`** (`5.227829e-10 m <= 2 nm`) → **PASS**

### 2.4 Item 4 — Separate Verdicts & Unblinding Reconciliation (`tables/post_save_comparison.txt`)
- Every numerical metric in `compare_after/{seed_statistics,paired_seeds,verified_returns,l020_frame146,l020_phase146,gate_error}.json` and `compare_after/readback.md` matches our independent blind computation with **0 numerical discrepancies** and **0 disposition discrepancies**.
- The Nov 30 weekly-report draft in `compare_after/readback.md` is quantitatively accurate, reports both `-1.77%p` and `+4.24%p`, clearly specifies that only AM attachment cleared the `2.0%p` criterion including 3-seed uncertainty, and transparently marks `0.50 - 0.20` as undetermined due to `0.20` restart mismatch.

---

## 3. Findings Classification (`P1 0 · P2 0 · P3 2`)

- **P1 (Critical): 0**
- **P2 (Major): 0**
- **P3 (Minor / Informational): 2**
  1. **P3-1 (Sanitized `observations/*.json` hash vs unsanitized cache `frame_observer_sha256` boundary)**: Inside `blind_inputs.zip`, `observations/{S1U..S3C}.json` is a sanitized subset (`frames` + `frame_hashes` only, matching `blind_inputs.zip/SHA256SUMS` `23/23`), so its file SHA-256 differs from `raw_locations.json`'s `frame_observer_sha256` (`verified_returns.json`'s `cache_sha256`, the full local cache file hash). Numeric integrity is nonetheless closed independently via `404/404` dump SHA-256/step verification and `8/8` raw-coordinate 3D contact graphs directly from the 4 new 2 GB TARs. *(Self-audit note: sealed Table 2 lines 5–10 correctly printed `obs_json_sha_match=False` while line 28 carried a static parenthetical saying `6/6`; preserved unmodified in the blind file and clarified in `tables/post_save_comparison.txt`.)*
  2. **P3-2 (LIGGGHTS MPI binary STL header triangle-count quirk)**: In `overlap/phase_*_4814496.stl`, the 4-byte binary STL header count at offset 80 reports `5` (`Drum`) and `0` (`Front`, `Back`) due to MPI rank file concatenation, whereas the actual binary triangle payload `(bytes - 84)/50` contains the exact `78`, `39`, and `39` triangles matching the transformed reference STLs within `0.602 nm <= 2 nm`.
