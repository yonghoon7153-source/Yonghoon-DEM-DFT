# AGY Independent Rebuttal Review Bulk Handoff Ledger (2026-11-26 – 2026-11-29)

- **Scope**: 37 completed independent blind reviews (`#1`–`#37`) for DEM-side development & rebuttal work (Mixer B2 & MOOSE 2×2 contact/compression verification).
- **Overall Verification Summary**: **37/37 PASS** (`P1 = 0` on all 37; `P2 = 1` on `#5 MOOSE_EDGE_NORMAL_20261127`, `P2 = 0` on remaining 36; `HYGIENE_HITS = 0`; **0 raw TAR archives** included; **0 new solver runs** performed by AGY).
- **Strict Separation**: AGY **Verification PASS** confirms numerical/provenance/protocol audit consistency of saved outputs only — it does **not** approve new runs, parameter extensions, or quasi-static/paper-level acceptance.

---

## 1. Current Research Status Snapshot (as of 2026-11-29)

### A. Mixer B2 (Cohesion Ratio Sweep — `#1`, `#32`)
- **Seeds (`#32 MIXER_B2_SEEDS_L020_20261129`)**: Across all 3 initial seeds (`0.10 -> 1.00`), clustered SE fraction decreased (`-1.77%p`, 95% CI `-1.93` to `-1.61%p`, did not meet pre-registered `2.0%p` drop criterion) and AM-contacting SE fraction increased (`+4.24%p`, 95% CI `+3.71` to `+4.76%p`, met `2.0%p` criterion). `0.20` vs `0.50` paired comparison is technically missing (restart halted per pre-registered guard: drum phase matched at frame 146, but `98,734/100,000` particle states differed by ID; `0.50` remains standalone).

### B. MOOSE 2×2 Development (`lid` stiffness `4e11` / other 18 pairs `1e11` — `#2`–`#31`, `#33`–`#37`)
- **Full-speed 4-split & 8-split (`#33`, `#34`)**: Reached `4.500 mm` (`18/32` of `8 mm` schedule), but halving `dt` over `4.375..4.500 mm` flipped endpoint `lid` reaction from `100,104.7 N/m` (4-split) to `0 N/m` (8-split, actual converged zero) while 8-split exceeded the `0.100 µm` penetration limit at `4.390625 mm` (`0.101975 µm`, `inside_0_1` node `106` & `0.101968 µm`, `inside_2_3` node `573`).
- **Half-speed pure velocity control (`#35 MOOSE_LID4X_RATE4500_20261129`)**: Disposition **`SCHEDULE_INCOMPLETE`**. Preserved physical step `dt` across 58 steps; converged to `2.750 mm` (`11/18` orig `0.25 mm`, `11/32` of `8 mm`), failed at `2.875 mm` (`DIVERGED_LINE_SEARCH` 36 NL iters). Strong rate dependence observed in common `0.250..2.750 mm` range (earlier floor contact `3.750 -> 2.250 mm` on orig `0.25 mm` grid; `2.750 mm` imbalance `100.0% -> 85.9%`). Registered last-8 window (`4.390625..4.500 mm`) common valid = **`0/8`**.
- **Half-speed local 2-split at `2.750..2.875 mm` (`#36 MOOSE_LID4X_RATE4500_SPLIT2875_20261129`)**: Disposition **`ENDPOINT_CONVERGED`** (local `2.875 mm` reach only). Prefix `0..2.750 mm` (`594` reactions, `594` nodal CSVs, `77` printed residuals) reproduced identically; `2.8125 mm` (`lid=0 MPa`, `floor=0.008575 MPa`, imb `100%`) and `2.875 mm` (`lid=0.107442 MPa`, `floor=0.009476 MPa`, imb `83.79%`, max pen `0.041710 µm`) converged (`RC=0`, `21 s`).
- **Half-speed reachability extension to `4.500 mm` (`#37 MOOSE_LID4X_RATE_REACH4500_20261129`)**: Disposition **`SCHEDULE_INCOMPLETE`** (`is_pure_velocity_control = false`). Prefix `0..2.875 mm` (`29` rows, `638` reactions, `638` nodal CSVs, `83` printed residuals) reproduced identically; converged through **`4.0625 mm`** (step 38, `16/18` orig `0.25 mm` = `16/32` of `8 mm`; last saved `lid=0 MPa`, `floor=0.049529 MPa`, imb `100%`; max positive pen `0.059266 µm <= 0.100 µm` at `3.875 mm` `inside_0_1` node `106`, `0` exceedances, `0` neg normals), then failed at step 39 (**`4.125 mm`**, `DIVERGED_LINE_SEARCH` 56 NL iters, `|R|=2.562204`, `20` steps `4.1875..4.500 mm` post-failure unattempted).
- **Active HOLDs**: Registered last-8 window (`eighth4500` `4.390625..4.500 mm`) common valid = **`0/8`** → rear-window data **HOLD** remains active; `4.500 mm` quasi-static acceptability = **`UNDETERMINED`** (`candidate_for_further_quasistatic_check = false`); **`8 mm` extension, `49-disk`, 3D, and paper-level adoption remain HOLD**.

---

## 2. Complete 37-Item Verified Review Ledger

Every archive below sits under `reviews/AGY_<ID>_review.zip` inside `AGY_REVIEWS_37_BULK_20261129.zip` and is verified by `SHA256SUMS`.

| # | Review ID | AGY Verdict | Bytes | Archive SHA-256 |
|---:|---|---|---:|---|
| 1 | `PLATE_AB_MIXER_L050_20261126` | PASS (`P1 0 · P2 0 · P3 2`) | 34,220 | `c95ff5d5df2a0bf24bad40407cfdce1f63ef523b998996a328dfa82e04046a7d` |
| 2 | `MOOSE_2X2_UPDATE_20261126` | PASS (`P1 0 · P2 0 · P3 2`) | 31,214 | `8cf7ab325540526b20ece2c79415a008f152f7965aeb5c20406323e03d7f5db8` |
| 3 | `MOOSE_STEP4_CONTACT_20261126` | PASS (`P1 0 · P2 0 · P3 1`) | 20,074 | `f6c81ed51be5c3768ae92536fcf4e5d609eaa8e7c56ca66d8c41ac60c6fc0078` |
| 4 | `MOOSE_NODE557_20261126` | PASS (`P1 0 · P2 0 · P3 1`) | 20,380 | `9c0943d1c4d39c0fd8fd947d26f1cc468c4f71f65f4c7099be9e20a3a3b809f7` |
| 5 | `MOOSE_EDGE_NORMAL_20261127` | PASS (`P1 0 · P2 1 · P3 1`) | 21,071 | `086bdac58172fd6991acaf5b93957237be041d56c786888ffab92bc186d14047` |
| 6 | `MOOSE_PAIR_RHS_20261127` | PASS (`P1 0 · P2 0 · P3 1`) | 25,345 | `c96bc592d4c2eb4811d8e9f1596db430a29cc316a16032439a3b98a1cb67407b` |
| 7 | `MOOSE_SLIP557_20261127` | PASS (`P1 0 · P2 0 · P3 1`) | 20,184 | `a2253ecdb5560ef417d5f05f290b3729de1dedfdd592f168b2894037929da73d` |
| 8 | `MOOSE_ANCHOR557_20261127` | PASS (`P1 0 · P2 0 · P3 1`) | 27,808 | `539f477c8375227deaf9449df4bc2c6475a3e5a016ddfd357ebb56d93da13f4b` |
| 9 | `MOOSE_HALFSTEP_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 23,645 | `83755d8f8b71fce7e7b5d5ff8ae13de9d5163154e14dce6cdeab67103354fa94` |
| 10 | `MOOSE_HALFSTEP_BT_20261127` | PASS (`P1 0 · P2 0 · P3 1`) | 21,294 | `7b729e4045cc694adf53913d0394aeda275ec713ab72778728244a9b080008b2` |
| 11 | `MOOSE_BT32_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 23,351 | `96957306856ffab899f5703cc1d6a7297eb70f6a54fba4020fdf2f69e176b0df` |
| 12 | `MOOSE_SPLIT1500_20261127` | PASS (`P1 0 · P2 0 · P3 1`) | 23,857 | `6a19bbb430dddb55ab816dba8861f4ec687d48c80beffa54d669ba54cd06572f` |
| 13 | `MOOSE_TWO_NORMALS_20261127` | PASS (`P1 0 · P2 0 · P3 1`) | 22,859 | `5b70bfab1671487a66ef374215b49cfc112cac3d8865bba9533a0743afe7d40d` |
| 14 | `MOOSE_TWO_FRICTIONLESS_20261127` | PASS (`P1 0 · P2 0 · P3 1`) | 21,575 | `497fc81e5ec4893a47abb5bdf775ddd3aa15aa4483203d1da4f194e240ffa811` |
| 15 | `MOOSE_TANGENTIAL_PENALTY_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 21,993 | `27473d198503e9ac61b8cdaaaa25e54b5a567e1dbfbe8bab6ac69b0b9551ebb1` |
| 16 | `MOOSE_TANGENTIAL_PENALTY32_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 23,483 | `b0e1d7544934d110293b8958d135290f07b96a565528e16b0f840b30812de0ea` |
| 17 | `MOOSE_RESIDUAL4750_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 20,644 | `558d006e7e396450bdf0d3c97d55818d0ea53400fb81b2d97c030e474c7fad3c` |
| 18 | `MOOSE_INSIDE2_4750_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 19,603 | `fcc0f89a000ec54596d30029d730a878c1ca047d3423aabb32ac57688a8fb158` |
| 19 | `MOOSE_SPLIT4750_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 18,725 | `e8093eb0b0eeb73f3256b18ea41d55b97739d3f5c9fce1ec83edd58f3212b919` |
| 20 | `MOOSE_SPLIT4750_L2_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 16,277 | `7c3c23223692b3693da2d42d4ffd88748d2a85cbc7dea4f14ed4c3f17179a076` |
| 21 | `MOOSE_BT_RECOVER4500_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 18,608 | `9dc4801b54f9e2330b7e190d1870748b1bd7b5947606096ce87e0ebffa67a79e` |
| 22 | `MOOSE_RECOVER4625_PAIR_20261127` | PASS (`P1 0 · P2 0 · P3 2`) | 17,575 | `af8489cb1fcf4674f4315d427ac20e58039d7bbc201cc09e265e2bde1c648630` |
| 23 | `MOOSE_ALLPAIR_PENALTY8_20261128` | PASS (`P1 0 · P2 0 · P3 2`) | 22,463 | `938f51e53cd7288046d02d0ac71352fbb65b14856509b7b59929aa27bc44a710` |
| 24 | `MOOSE_WALL_KINEMATIC8_20261128` | PASS (`P1 0 · P2 0 · P3 2`) | 23,294 | `58d4fbc93d25c49c7e6a9e613c66af8ea45f3dbdf211175acfc49554bc67ee1e` |
| 25 | `MOOSE_LID_PENALTY4X_20261128` | PASS (`P1 0 · P2 0 · P3 2`) | 22,115 | `d900f283e61c63fc99651da30206f44dd98d536a5fd60541eb15a904003250d5` |
| 26 | `MOOSE_LID4X_SPLIT4250_20261128` | PASS (`P1 0 · P2 0 · P3 2`) | 19,987 | `2ddf887053f1113fe37b7301fae6248d34fb3192a8454d7777357a002d3e5e71` |
| 27 | `MOOSE_LID4X_FULL8_20261128` | PASS (`P1 0 · P2 0 · P3 2`) | 19,503 | `87b1ca8dc2f7d22690919522767a57986e14ae08956dd7f2999121c9f6f03b09` |
| 28 | `MOOSE_LID4X_4500_IT60_20261128` | PASS (`P1 0 · P2 0 · P3 2`) | 19,277 | `db75193441f062a5add1052c9f49c5cdc469986c6d2cbaaf09a2834bedc42cc6` |
| 29 | `MOOSE_LID4X_SPLIT4500_20261128` | PASS (`P1 0 · P2 0 · P3 2`) | 25,040 | `cfd904f2b34d1cc745e7357bf4fe98363142b4be8a83bb5deb63ecb00ce27e03` |
| 30 | `MOOSE_LID4X_FOUR_NODES_20261129` | PASS (`P1 0 · P2 0 · P3 2`) | 22,886 | `b326a386cf687a4abaf3e71297a91399e6f7ffbe59b567f088ea78b02ffdd45b` |
| 31 | `MOOSE_LID4X_STRESS_INERTIA_20261129` | PASS (`P1 0 · P2 0 · P3 2`) | 23,039 | `756d6622e6c7246921f06233c5e46903603e1bd380e5369b325cc1dcc6fe61c9` |
| 32 | `MIXER_B2_SEEDS_L020_20261129` | PASS (`P1 0 · P2 0 · P3 2`) | 26,954 | `96c82bbaf24bb47765c86d6753286ccf77640ee3a4faa59c428e56e03762078e` |
| 33 | `MOOSE_LID4X_QUARTER4500_20261129` | PASS (`P1 0 · P2 0 · P3 2`) | 18,179 | `60a8b26256e2a10c0e616d8290ca8cc5451ab9331e55227a079b4d15a8bffc86` |
| 34 | `MOOSE_LID4X_EIGHTH4500_20261129` | PASS (`P1 0 · P2 0 · P3 2`) | 17,527 | `4d0eddcfa0d892136054dde402d322e0c94de325366fd2d49cf51977c2333dd6` |
| 35 | `MOOSE_LID4X_RATE4500_20261129` | PASS (`P1 0 · P2 0 · P3 2`) | 32,175 | `5c67d2e29286c22da60770421d9654ea6166cc159a974e0671bca79dffa7a3c1` |
| 36 | `MOOSE_LID4X_RATE4500_SPLIT2875_20261129` | PASS (`P1 0 · P2 0 · P3 2`) | 27,504 | `ca80be59164f1bb0f1c9c4d547a2634a0f63b8602badcc14b17625a35da9b116` |
| 37 | `MOOSE_LID4X_RATE_REACH4500_20261129` | PASS (`P1 0 · P2 0 · P3 2`) | 28,435 | `dad95161aada82105fab631f9c3a5dc4e231b2dbcb5ec2b748346901f65dc9bb` |
