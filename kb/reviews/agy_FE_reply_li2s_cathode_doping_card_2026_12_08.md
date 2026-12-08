---
title: "FE 회신 (agy · ⚑보조) — Li₂S 양극 도핑 거르기 카드 (초안 개정 1) 반박 · 코드 보류 (P0 여섯)"
date: 2026-12-08
updated: 2026-12-08
tags: [review, li2s-cathode, li2s-doping, estimand-card, uma-screening, agy, reply, letter]
letter: FE
track: li2s-cathode-doping
channel: agy
kind: reply
status: 받음 2026-12-08 (사용자 반입 · 인계 ZIP · ⚑보조 — agy 한 곳 · Codex 에는 아직 안 보냄)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: external
effort: medium
claimType: mixed
evidenceScope: single-source
---

요청: `kb/reviews/agy_FE_prompt_li2s_cathode_doping_card_2026_12_08.md`

> ⚑보조 — agy 회신 원문 (인계 ZIP `li2s_doping_screening_card_review_r1.zip` · SHA-256 `2F82BCA8667BF1918F4D15A79FE11C884F00F6B1313EAEF7FB40F1DB706A5084` · 안의 `li2s_doping_screening_card_review_r1.md` 그대로 · SHA-256 `AFB4E8DF29A6B818DCABBCC0B04CEBFC440D107E9EF7AD5D034E656EC2D531B9` · 사용자가 따로 올린 md 와 같음).
> ZIP 의 나머지 둘 (`verify_li2s_geometry.py` · `verify_li2s_geometry_output.txt`) 은 `kb/reviews/agy_FE_evidence_2026_12_08/` 에 자료로만 두었다 (스크립트는 `.py.txt` 로 이름만 바꿈 · 해시 같음) — 그 스크립트는 **돌리지 않았다**. 숫자는 우리가 따로 짠 스크립트로 다시 냈다 (처분표 `claude_FE_reconcile_li2s_cathode_doping_card_2026_12_08.md`).
> agy 는 요청서 글만 봤다 (저장소 · 카드 원문 JSON · 도구 코드 못 봄). 격자 상수는 a = 5.71 Å (우리 QE 이완 5.7052 Å) 로 잡았다.

---

# Li₂S Cathode Doping Screening Card — Independent First-Round Review

- **Scope:** Pre-code methodology audit of the `Li₂S` cathode doping screening card (`§0`–`§7`) against criteria `(a)` well-defined quantities, `(b)` pre-run gate freezing (no post-hoc tuning), `(c)` reference–target constraint parity, and `(d)` tool plan soundness (`§5`).
- **Overall Go / No-Go Verdict:** **HOLD CODING — 6 `P0` blockers must be patched and sealed before writing code or launching calculations.**

---

## Executive Summary

The card's foundational discipline—neutral closed-shell supercells, symbolic pre-enumeration, pre-run threshold sealing, explicit `"undefined"` outputs rather than `0`, and pre-code adversarial review—is strong. However, **six `P0` structural defects** currently leave core quantities or gates ill-defined:

1. **Bipartite lattice impossibility in `E3` (Q1):** The `8c` Li sublattice of antifluorite `Li₂S` (`Fm-3m`) is simple cubic (bipartite). Around any `8c` substitutional dopant (`Zr_Li`, `Cu_Li`, and all Stage-1 `M_Li`), the 6 first-shell Li sites have **zero** `<100>` nearest-neighbor pairs among themselves (shortest pairwise separation is $a/\sqrt{2} \approx 4.04\text{ Å}$, `<110>`), whereas `4b` (`Zr_i`) and `4a` (`I_S`) have **12** `<100>` edges ($a/2 \approx 2.86\text{ Å}$). `"Within the first shell"` is not an elementary hop around `8c`.
2. **Ill-defined `E2`/`E3` for `Cu/I` and multi-vacancy `Zr` cells (Q1):** `Cu–I` distance is not held fixed between the two terms of `E2`; `"farthest from both"` picks **disjoint** site sets under `max min` vs `max sum` metrics; multi-vacancy cells explode combinatorially (`1,248` to `69,315` symmetry-distinct configs in `3×3×3`); `"far"` path does not exist in the lowest clustered configuration; and asymmetric hop direction (`1st → 2nd` escape vs capture) is unspecified.
3. **Ill-posed `E1` reference-phase formula (Q4):** `"the phase that coexists with Li₂S on the 0 K hull"` is non-unique, cannot atom-balance multi-phase decompositions (`Cu/I → LiI + 0.5 Cu₂S`, 3-phase tie-triangles) or ternary interceptions (`Li₂ZrS₃`, `LiCuS`, `Li–M–S`), omits co-dopant normalization (`÷1` vs `÷2`), and contradicts `§1`'s `"never variable-cell"` for MP reference phases.
4. **Vacuous `G0` energy gate and missing validations (Q5):** `15 meV/atom` in an 81-atom supercell equals **`1.215 eV/cell`**—`12×` larger than the `0.10 eV` `E3` tolerance and `4.5×` larger than the `0.27 eV` `G2` threshold. `E1` (subject to VASP-PAW vs QE-GBRV-USPP offsets) and `Zr(8c)` vs `Zr(4b)` relative stability are omitted from `G0`.
5. **Self-contradictory `G1` logic (Q6):** `G1` closes the entire track if `Zr` has `near > far`, directly contradicting `§4`'s own `1200×` arithmetic showing strong binding or a higher barrier *must* exist. For `Cu/I`, `G1` uses an undefined 3-valued `OR` over an **unmeasured** ionic property with a `0.02 eV` floor (`5×` below `G0`'s UMA error).
6. **Unlisted post-hoc tuning channels and `3×3×3` zone-folding trap (Q7, Q9, Q10):** No Stage-1 ranking rule is defined, the exact Stage-1 dopant roster is unsealed, `"If a volume correction is needed"` is conditional, Stage-0's `"3–4 configurations each"` picker is unspecified, no post-relaxation site-hop validator exists, and primitive `3×3×3` is an **odd** supercell where `Li₂S`'s `X`-point CBM does **not** fold onto `Γ` (critical for `E4` `nscf`).

---

## Summary Table (`§6` Questions 1–10)

| # | Question | Verdict | Severity | Headline Finding |
|---|---|---|---|---|
| **1** | Well-definedness of `E2`, `E3` (`Cu/I`, `Zr+3V/4V`) | **ill-posed** | **P0** | No `<100>` 1st-shell hop around `8c`; asymmetric NEB direction unspecified; `Cu–I` conflation & `"far"` metric ambiguity; multi-V search explosion & missing `"far"` vacancy in lowest state |
| **2** | Far path as baseline in 81-atom cell & `G4` | **change** | **P1** | All 6 `<100>` NBs of farthest `8c` site sit at $a$ (`~5.7 Å`); optimal `8c` far hop is asymmetric (`~6.4 ↔ 7.0 Å`) with unscreened Coulomb tilt; `G4` must also probe `E3` |
| **3** | Declared `undefined` for `Se_S`, `Cu_Li` | **OK** | **P2** | Correct under neutral closed-shell contract; generalize to all `k_V = 0` Stage-1 isovalent dopants and pre-declare their ranking separation |
| **4** | `E1` reference phases & `G2` `773 K` flag | **ill-posed** | **P0** | Single-precursor formula fails atom balance (`Cu/I`, tie-triangles) & misses ternaries (`Li₂ZrS₃`, `LiCuS`); MP-vs-method hull mismatch; `G2` depends on cell size & omits multi-defect entropy / `Cu/I` `x` |
| **5** | `G0` sufficiency (`Zr`, `Cu`, `I`, `Se`) | **change** | **P0** | `15 meV/atom = 1.215 eV/cell`; global force RMSE diluted `~2.6×` by bulk atoms; missing `E1` (VASP-PAW vs QE-USPP offset) and `Zr(8c)`-vs-`Zr(4b)` order; single `Zr` NEB omits `Cu`/`I` |
| **6** | `G1` design (3-valued test, floors, auto-close) | **ill-posed** | **P0** | `Zr` `near < far` contradicts `§4`; `Cu/I` `OR` 3-valued truth table undefined & gates on unmeasured `σ_ion`; `0.02 eV` floor `< G0` error; `min(near)` conflates rattling with escape |
| **7** | `E4` without `+U` (PBE fixed-occ gap) | **change** | **P1** | Direction *can* flip for `Zr 4d⁰` and `Cu/I` under `+U`/HSE06; `occupations='fixed'` breaks on metallic collapse; odd `3×3×3` cell does **not** fold CBM (`X`) to `Γ` |
| **8** | Fixed cell (`ions only`, stress sign vs `ΔE_V`) | **change** | **P1** | Stress sign alone misses `−25` to `−390 meV` systematic upward bias on high-misfit `E1`; `"never vc-relax"` contradicts precursor relaxation; `"if needed"` is tunable |
| **9** | Tool plan (enumeration, sealing, gate, self-tests) | **change** | **P0** | `M⁵⁺`/`Zr_4b` exhaustive enum explodes; missing post-relaxation site-hop validator; Stage-0 order omits `E1`/`E3` DFT & `G0` short-circuit; manifest must seal software/MP/ranking |
| **10** | Still tunable after results | **change** | **P0** | All 5 listed choices must be frozen (with GPU SKU/cost-cap precision) + **8 unlisted hidden knobs** (ranking rule, exact dopant roster, truncation, NEB/QE settings, `ΔE_V` trigger, etc.) |

---

## Crystallographic & Thermodynamic Reference Numbers Used Below

All ratios, site counts, and Burnside symmetry-orbit counts are exact invariants of antifluorite `Fm-3m` `Li₂S`. Representative distances in Å use $a = 5.71\text{ Å}$ ($B \approx 40\text{ GPa}$) solely for scale (see accompanying `verify_li2s_geometry.py`).

| Quantity | Primitive `3×3×3` (81 atoms) | Primitive `4×4×4` (192 atoms) |
|---|---|---|
| Lattice vector $|A_i|$ / face separation $h_\perp$ / volume $V$ | `12.11 Å` / `9.89 Å` / `1256.6 Å³` | `16.15 Å` / `13.19 Å` / `2978.7 Å³` |
| 1st-shell Li around `8c` (`Zr_Li`, `Cu_Li`, `M_Li`) | `6` sites at $a/2$ (`2.855 Å`); **0** `<100>` edges among them | Same (`12` `<110>` at `4.038 Å`, `3` `<200>` at `5.710 Å`) |
| 1st-shell Li around `4b` (`Zr_i`) or `4a` (`I_S`) | `8` sites at $\frac{\sqrt{3}}{4}a$ (`2.473 Å`); **12** `<100>` edges | Same (`12` `<100>` cube edges at `2.855 Å`) |
| Farthest Li from `8c` / its 6 `<100>` NBs' distance to `8c` | `8.565 Å` (1 site) / **all 6 NBs at `5.710 Å`** | `11.420 Å` (1 site) |
| Optimal max-min-distance `<100>` far hop from `8c` | **`6.384 ↔ 6.993 Å`** (asymmetric!) | **`9.028 ↔ 9.469 Å`** (asymmetric) |
| Optimal max-min-distance `<100>` far hop from `4b` | **`7.418 ↔ 7.418 Å`** (symmetric) | **`10.194 ↔ 10.194 Å`** (symmetric) |
| Exact sym-distinct configs: `Cu_Li + I_S + V_Li` ($T_d$) | **`105`** (raw `1,431`) | — |
| Exact sym-distinct configs: `Zr_Li(8c) + 3V_Li` ($T_d$) | **`1,248`** (`866` outside 1st shell; raw `23,426`) | — |
| Exact sym-distinct configs: `Zr_i(4b) + 4V_Li` ($O_h$) | **`7,471`** (`3,819` outside 1st shell; raw `316,251`) | — |
| Stage-1 sym-distinct configs: `M⁵⁺_Li + 4V_Li` / `M⁵⁺_i + 5V_Li` | **`13,543`** / **`69,315`** | — |
| Max possible $\min d_{VV}$ outside 1st shell (`Zr_Li+3V` / `Zr_4b+4V`) | `6.993 Å` / `6.384 Å` | — |
| Elastic penalty $\Delta E_V = -P^2 V/(2B)$ at $P = 0.5, 1.0, 1.5, 2.0\text{ GPa}$ | `−25, −98, −221, −392 meV` | — |
| Ideal entropy $k_B T \ln(1/x)$ at `773 K` (cation / anion) | `0.266 eV` (`1/54`) / `0.220 eV` (`1/27`) | `0.323 eV` (`1/128`) / `0.277 eV` (`1/64`) |
| Unassociated multi-defect entropy at `773 K` (`Zr+3V` / `Cu+I+V`) | `0.843 eV` / `0.751 eV` | — |

---

## Detailed Point-by-Point Audit (`§6` Q1–Q10)

### Q1. Well-definedness of `E2` and `E3` for (a) `Cu/I` and (b) `Zr + 3V / 4V`
- **Verdict:** **`ill-posed`** | **Severity:** **`P0`**

#### Diagnosis
1. **Bipartite host obstruction in `E3` (`Zr_Li`, `Cu_Li`, and all Stage-1 `M_Li`):**
   - Because `8c` Li forms a simple cubic bipartite lattice, none of the 6 first-shell Li around an `8c` dopant are `<100>` nearest neighbors of each other. Any hop between two 1st-shell sites around `8c` is a `4.04 Å` `<110>` 2NN diagonal jump, whereas around `4b` (`Zr_i`) and `4a` (`I_S`) the 8 first-shell Li form a cube with 12 genuine `2.86 Å` `<100>` edges.
   - Comparing `"within the first shell"` across `Zr(8c)` vs `Zr(4b)`, or against a `<100>` far path, compares different jump classes.
   - Around `8c`, a `<100>` hop leaving the 1st shell hits **two** inequivalent shells: 4 neighbors in the 2nd shell ($a/\sqrt{2} \approx 4.04\text{ Å}$) and 1 in the 4th shell ($a \approx 5.71\text{ Å}$).
2. **Unspecified barrier direction on asymmetric paths:**
   - On `1st → 2nd shell`, $E_{\mathrm{1st}} \ne E_{\mathrm{2nd}}$, giving two distinct barriers: escape ($E^\ddagger - E_{\mathrm{1st}}$) and capture ($E^\ddagger - E_{\mathrm{2nd}}$). Neither `§2` nor `G1` selects one.
3. **(a) Two defects + one vacancy (`Cu_Li + I_S + V_Li`):**
   - **Conflation with `Cu–I` pair binding:** Letting the `"first shell"` and `"far"` energies come from different `Cu–I` separations mixes `Cu–I` association energy into `E2`.
   - **Ambiguous `"first shell"` and `"far"`:** `"first shell of Cu or of I"` unions two geometrically distinct shells (6 Li at `2.86 Å` around Cu vs 7–8 Li at `2.47 Å` around I; overlap = 3 sites at $d_{\mathrm{Cu-I}} = 2.47\text{ Å}$, 0 sites at `6.22`/`7.42 Å`). Worse, `"farthest from both"` is metric-dependent: at $d_{\mathrm{Cu-I}} = 6.22\text{ Å}$, $\arg\max_v \min(d_{v,\mathrm{Cu}}, d_{v,\mathrm{I}})$ (2 sites at `6.99 Å`) and $\arg\max_v (d_{v,\mathrm{Cu}} + d_{v,\mathrm{I}})$ (1 site at `14.79 Å`) have **zero overlap**.
   - `E3` does not specify which `Cu–I` shell is fixed, which subshell (`Cu` vs `I`) defines `"first shell"`, or how ties are resolved.
4. **(b) Multi-vacancy cells (`Zr_Li + 3V_Li`, `Zr_i(4b) + 4V_Li`, and Stage-1 `M²⁺`–`M⁵⁺`):**
   - **Undefined `"searched"` set:** Exact symmetry-distinct counts (`1,248` for `Zr_Li+3V`, `7,471` for `Zr_4b+4V`, `13,543` for `M⁵⁺_Li+4V`, `69,315` for `M⁵⁺_i+5V`) make unpruned enumeration intractable for $k \ge 3$. Without a pre-sealed truncation rule, `"lowest searched"` and `"lowest with every V outside 1st shell"` are undefined.
   - **Scale and `V–V` conflation in `E2`:** Subtracting `"all V outside 1st shell"` mixes `m`-vacancy cluster binding (`m ∈ {0..k}` unfixed!) with `V–V` repulsion (4 vacancies outside `4b`'s 1st shell in `3×3×3` cannot achieve $\min d_{VV} > 6.38\text{ Å}$), and places `k=1` and `k=3,4` dopants on incompatible energy scales (`1`-vacancy vs `4`-vacancy total cluster energy).
   - **Missing `"far"` vacancy in `E3`:** In `"the lowest configuration"` of `Zr + 3V/4V`, vacancies cluster in/near the 1st shell, so **no vacancy sits at a far site** to execute the `"far"` path. Furthermore, `"vacancy closest to the dopant"` has no tie-breaker when 2–4 vacancies are equidistant in the 1st shell, and no rule when the target `<100>` site is already vacant.

#### Smallest Rules to Make `E2` and `E3` Well-Defined
- **Unified `E2` rule (`k = 1`, `Cu/I`, and `k ≥ 2`):**
  1. **Seal the configuration search set before running:** Exhaustive over all symmetry-distinct orbits when total orbits $\le N_{\mathrm{cap}}$ (e.g., `500`, covering all `k=1`, `k=2`, and all `105` `Cu/I` configs). For `k ≥ 3`, seal a deterministic bounded subset (all symmetry-distinct placements of the $k$ vacancies within shells `1..2` of the dopant, plus deterministic max-min-distance placements outside shell 1). Let $C^*$ be the lowest-energy configuration in the sealed set (tie-break by canonical symmetry-orbit ID).
  2. **For `Cu/I`:** Freeze the immobile `Cu–I` geometry $c_{\mathrm{CuI}}^*$ from $C^*$ (report `Cu–I` pair association separately). Within fixed $c_{\mathrm{CuI}}^*$, define $\mathrm{near} = \mathcal{N}_1(\mathrm{Cu}) \cup \mathcal{N}_1(\mathrm{I})$ (recording whether the minimum is `Cu`-only, `I`-only, or shared) and $\mathrm{far} = \arg\max_{v \ne \mathrm{Cu}} \min(d_{v,\mathrm{Cu}}, d_{v,\mathrm{I}})$ (tie-break by larger $d_{v,\mathrm{Cu}} + d_{v,\mathrm{I}}$, then canonical orbit ID):
     $$E_2 = \min_{v \in \mathrm{near}} E(c_{\mathrm{CuI}}^*, v) - \min_{v \in \mathrm{far}} E(c_{\mathrm{CuI}}^*, v)$$
  3. **For `k ≥ 2` vacancies:** Define `E2` as the **single-vacancy incremental detrapping energy** $E_2^{\mathrm{detrap}}$ from $C^*$. For each symmetry-distinct vacancy $w \in C^*$, choose $v_{\mathrm{far}}(w) = \arg\max_{v \notin C^*} \min\bigl(d_{v,\mathrm{dopant}}, \min_{u \in C^*\setminus\{w\}} d_{v,u}\bigr)$ (tie-break by larger sum of distances, then canonical orbit ID), holding the remaining $k-1$ vacancies fixed:
     $$E_2^{\mathrm{detrap}} = E(C^*) - \min_{w \in C^*} E\!\left((C^* \setminus \{w\}) \cup \{v_{\mathrm{far}}(w)\}\right)$$
     This reduces identically to single-vacancy `E2` at $k=1$, yields a uniform **eV per released mobile vacancy** across all valences, and requires only $O(k)$ detrapped evaluations instead of `3,819` outside-shell 4-vacancy placements.
- **Unified `E3` rule (all vacancy-containing cells):**
  1. **Restrict elementary NEB paths strictly to `<100>` Li–Li hops ($d = a/2$):**
     - `within 1st shell`: **applicable only** when the dopant's 1st Li shell contains `<100>` edges (`4a`, `4b`, `I_S`); declared **`undefined`** for `8c` substitutional dopants (`Zr_Li`, `Cu_Li`, Stage-1 `M_Li`).
     - `1st → 2nd shell`: `<100>` hop from a 1st-shell site strictly to a **2nd-shell** site (excluding the 4th-shell neighbor at $a$ around `8c`).
  2. **Fix asymmetric direction:** Define the primary barrier as the **escape barrier** $E_3^{\mathrm{esc}} = E^\ddagger - E_{\mathrm{near}}$ (and log both $E_{\mathrm{fwd}}$ and $E_{\mathrm{rev}}$).
  3. **Selection in `C*` (`Cu/I` and `k ≥ 2`):** Enumerate all symmetry-distinct `<100>` hops of vacancies in $C^*$ into **occupied** Li sites belonging to each path class (`1st→1st` where defined, `1st→2nd`), compute all, and take the **minimum escape barrier** per class (logging all individual barriers).
  4. **Far path in multi-vacancy cells:** Start from the winning detrapped state $(C^* \setminus \{w^*\}) \cup \{v_{\mathrm{far}}(w^*)\}$ of $E_2^{\mathrm{detrap}}$, and hop $v_{\mathrm{far}}$ along the `<100>` edge maximizing $\min_{s \in \{i,f\}} \min\bigl(d_{s,\mathrm{dopant}}, \min_{u \in C^*\setminus\{w^*\}} d_{s,u}\bigr)$ (tie-break by smallest $|d_{i,\mathrm{dop}} - d_{f,\mathrm{dop}}|$, then canonical orbit ID).
  5. **Single-saddle admissibility check:** Flag `"non-single-saddle"` if the NEB profile has $>1$ local maximum or if any non-hopping spectator atom displaces $> 0.8\text{ Å}$.

---

### Q2. Far path as baseline in the 81-atom (`3×3×3`) cell, and `G4` scope
- **Verdict:** **`change`** | **Severity:** **`P1`**

#### Diagnosis
- In `3×3×3` ($|A_i| \approx 12.11\text{ Å}$, $h_\perp \approx 9.89\text{ Å}$), the unique farthest Li site from `8c` sits at `8.57 Å`, **but all 6 of its `<100>` neighbors sit at `5.71 Å`** (2 steps from the dopant). Even the optimal max-min-distance `<100>` hop around `8c` is asymmetric (`6.38 ↔ 6.99 Å`); around `Cu/I` at $d_{\mathrm{Cu-I}} = 7.42\text{ Å}$, the farthest `<100>` hop from both defects has $\min(d_{\mathrm{Cu}}, d_{\mathrm{I}}) = 5.71\text{ Å}$.
- In `Zr + 3V/4V`, the detrapped $V_{\mathrm{Li}}'$ sits `~6.4–7.4 Å` from a net $+1e$ $[\mathrm{Zr} + (k-1)V_{\mathrm{Li}}]^+$ complex (and periodic images across `9.89 Å`). With $\varepsilon_0(\mathrm{Li}_2\mathrm{S}) \approx 10\text{–}12$, the unscreened Coulomb potential is `~0.2 eV` and its gradient across an asymmetric `6.38 ↔ 6.99 Å` hop tilts the endpoints by `~0.02–0.03 eV`—on top of `G1`'s proposed `0.02 eV` floor.
- Fixed-cell hydrostatic stress also differs by dopant, shifting `E3_far` across dopants through the activation volume.
- Moving to `4×4×4` (192 atoms, $h_\perp \approx 13.19\text{ Å}$) pushes the optimal `<100>` far hop to `9.03 ↔ 9.47 Å` (`8c`) and `10.19 ↔ 10.19 Å` (`4b`), cutting elastic strain by `2.37×` and Coulomb gradients by `~2×`.

#### Required Changes
1. **Extend `G4` to probe `E3_far` and `ΔE3(near − far)` at `4×4×4`** (cheap in UMA) with a pre-sealed re-open tolerance (e.g., `0.04 eV`, matched to or tighter than `G1`'s `E3` floor).
2. **Symmetrize asymmetric far-hop baselines:** Define $\bar{E}_3^{\mathrm{far}} = E^\ddagger - \tfrac{1}{2}(E_i + E_f)$ to cancel first-order Coulomb tilt, and log $|E_f - E_i|$ as a finite-size contamination diagnostic (flag if $|E_f - E_i| > 0.03\text{ eV}$).
3. Monitor the spread of `E3_far` across dopants as a stress-drift diagnostic.

---

### Q3. Declared `undefined` for `Se_S` and `Cu_Li`
- **Verdict:** **`OK`** | **Severity:** **`P2`**

#### Diagnosis
- Keeping `E2` and `E3` declared `"undefined"` for `Se_S` and `Cu_Li` is the **correct** choice under the neutral closed-shell contract:
  - **Borrowing a vacancy (`Se_S + I_S + V_Li`)** violates criterion `(c)` by altering the chemical system and confounding `Se_S` with `I–Se` coupling.
  - **Adding a neutral Frenkel pair (`V_Li + Li_i(4b)`)** in 81 atoms forces oppositely charged `Li_i⁺` and `V_Li⁻` within `≤7.4 Å` (recombination risk, strong positive stress, coupled two-defect ensemble incompatible with aliovalent cells).

#### Minor (`P2`) Refinements
1. State this as a general rule for **all `k_V = 0` isovalent Stage-1 dopants** (`Se_S`, `Te_S`, `Na_Li`, `K_Li`, `Ag_Li`, `Cu_Li`, etc.).
2. Explicitly declare in the ranking rule how `k_V = 0` dopants are handled (e.g., separate isovalent diagnostic table ranked on `E1`/`E4`/stress rather than mixed into the aliovalent vacancy-migration ranking), and add intrinsic-carrier migration in isovalent solid solutions to `§7` ("Not in scope").

---

### Q4. `E1` reference phases and the `773 K` ideal-solution `G2` threshold
- **Verdict:** **`ill-posed`** (`E1`) + **`change`** (`G2`) | **Severity:** **`P0`**

#### Diagnosis (`E1`)
1. **`"the phase that coexists with Li₂S on the 0 K hull"` is non-unique and fails atom balance:**
   - **`Zr` (`Li₅₀ZrS₂₇`):** Ternary `Li₂ZrS₃` sits directly on the `Li₂S–ZrS₂` join (`24 Li₂S + Li₂ZrS₃ = 25 Li₂S + ZrS₂`). Using `ZrS₂` when `Li₂ZrS₃` is lower on the hull artificially lowers `E1`. Most Stage-1 aliovalent cations likewise form intercepting `Li–M–S` ternaries (`LiAlS₂`, `LiGaS₂`, `LiInS₂`, `Li₄SiS₄`, `Li₄GeS₄`, `Li₄SnS₄`, `Li₃PS₄`, `Li₃SbS₄`, `Li₂TiS₃`, `LiYS₂`, `LiScS₂`, etc.).
   - **`Cu/I` (`Li₅₂CuS₂₆I`):** `CuI` reacts with `Li₂S` (`CuI + 0.5 Li₂S → LiI + 0.5 Cu₂S`, with ternary `LiCuS` competing on `Li₂S–Cu₂S`). The draft scalar equation cannot represent two competing phases or fractional stoichiometry (`0.5`), and never defines whether `E1` is normalized **per defect pair (`÷1`)** or **per dopant atom (`÷2`)** (`P0`).
   - **Stage-1 tie-triangles:** Dopants whose highest sulfide is unstable on the hull (e.g., `Bi⁵⁺`/`Sb⁵⁺`) decompose into a **3-phase tie-triangle** (`Li₂S + lower sulfide + S/Li₂S₂`), which no single precursor + `Li₂S` can balance.
   - **`Se` (`Li₂Se`):** The lone simple binary case—a `Se`-only test hides these failures.
2. **Cross-method hull mismatch (`P1`):** MP's 0 K hull applies VASP PBE/PBE+U plus MP2020 anion/mixing corrections. Taking the competing phase from MP and evaluating it in UMA or QE PBE (without MP2020 corrections) can pick a non-ground-state assemblage under the active method, causing spurious negative `E1`.
3. **Precursor `vc-relax` contradiction (`P0`):** `§1` prohibits variable-cell relaxation everywhere, yet MP reference phases must be `vc-relax`ed in the active method to avoid lattice-mismatch strain errors.

#### Smallest Rule for `E1`
- Pull all MP phases in the relevant chemical space (`Li–M–S` or `Li–Cu–I–S`) within a pre-sealed hull window (e.g., $E_{\mathrm{hull}}^{\mathrm{MP}} \le 0.10\text{ eV/atom}$, including elements, binaries, ternaries, and polymorphs), **`vc-relax` all candidate phases and primitive `Li₂S` in the same method**, construct the **same-method 0 K convex hull**, and compute:
  $$E_1 = \frac{1}{N_{\mathrm{dop}}}\left[E(\text{doped cell}) - \min_{\{\alpha_p \ge 0\}} \sum_p \alpha_p E_p^{\text{same-method}}\right] \quad \text{s.t.} \quad \sum_p \alpha_p \mathbf{n}_p = \mathbf{n}_{\mathrm{doped}}$$
- Freeze $N_{\mathrm{dop}}$ before running (`1` for single dopants; explicitly choose `1` per pair or `2` per atom for `Cu/I`) and log the winning decomposition $\{\alpha_p, p\}$.

#### Diagnosis & Fix for `G2` (`773 K` ideal-solution threshold)
- **Cell-size dependence:** $k_B T \ln(1/x)$ jumps from `0.266 / 0.220 eV` in `3×3×3` to `0.323 / 0.277 eV` in `4×4×4`.
- **Omitted multi-defect entropy & `Cu/I` ambiguity:** Which `x` (`1/54` vs `1/27`) applies to `Cu/I` is unstated (`P0`). Unassociated configurational entropy at `773 K` is `0.843 eV` for `Zr + 3V_Li` and `0.751 eV` for `Cu + I + V_Li`, plus vibrational entropy—so `0.27 eV` is far tighter for aliovalent/ball-milled dopants than for isovalent `Se_S` (making `Se` an unrepresentative positive control for aliovalent solubility).
- **Fix:** Anchor `G2` to a **cell-size-independent target mole fraction** $x_{\mathrm{ref}}$ (e.g., `0.02`) with an explicit defect-multiplicity and `Cu/I` rule, evaluate on pressure-corrected `E1` (Q8), and prefer a two-tier flag (soft warning above the ideal-solution bound; hard exclusion only above a metastable ceiling such as `0.8–1.0 eV/dopant`) unless the tighter cutoff is intentionally kept after fixing `x_ref`, `Cu/I`, and `ΔE_V`.

---

### Q5. `G0` sufficiency (UMA ↔ DFT)
- **Verdict:** **`change`** | **Severity:** **`P0`**

#### Five Gaps in `G0`
1. **`P0` `81×` unit error (`15 meV/atom`):** In an 81-atom supercell, `15 meV/atom` = **`1.215 eV/cell`**! Because `~75` atoms are bulk spectators, `G0` would pass `>1 eV` errors in defect configuration energies. **Fix:** Gate configuration energy MAE in **`eV/cell`** (e.g., `≤ 0.08–0.10 eV/cell`, `~1 meV/atom`).
2. **`P0` Missing `E1` agreement & VASP-PAW vs QE-USPP offset:** `G2` filters Stage 1 using UMA `E1`, yet `G0` never validates `E1`. Note that `uma-s-1p1` (`omat`) was trained on **VASP 5.4 PAW PBE/PBE+U (OMat24)**, which applies MP `+U` only to `{Co, Cr, Fe, Mn, Mo, Ni, V, W}` in oxides/fluorides—so Stage-0 `Zr, Cu, I, Se` sulfides have **no `+U` mismatch** (watch Stage 1 if `V⁵⁺/Mo⁶⁺/W⁶⁺` and `F⁻` co-occur). However, **VASP-PAW vs QE-GBRV-USPP** offsets *do* appear in cross-phase `E1`. **Fix:** Add Stage-0 `E1` agreement (4 references; tiny bulk precursors cost minutes on GPU; e.g., `|E1_UMA − E1_DFT| ≤ 0.15 eV/dopant` + rank order).
3. **`P0` Missing `Zr(8c)` vs `Zr(4b)` order:** Both have composition `Li₅₀ZrS₂₇` and are already computed in Stage 0. Checking sign agreement and error bound on $E(\mathrm{Zr}_{8c}) - E(\mathrm{Zr}_{4b})$ costs **zero extra DFT runs** and is essential because `G1` and Stage 1 depend on site preference.
4. **`P1` Bulk-atom dilution of force RMSE (`≤ 0.15 eV/Å`):** `~65–70` bulk atoms with `|F| ≈ 0` dilute defect-shell force RMSE by $\sim\sqrt{81/12} \approx 2.6\times$. **Fix:** Gate both global force RMSE and **defect-local force RMSE** (dopant + 1st-shell neighbors + vacancy 1st shells) on *both* UMA-relaxed and DFT-relaxed structures.
5. **`P1` Single `E3` path & sign-only `E2`:** One `Zr` NEB path does not test saddle-point barriers around soft `Cu 3d¹⁰`/`I 5p` (and `"Zr first shell"` is not `<100>` if `Zr(8c)` is lower). Sign-only `E2` breaks near zero (`+0.01` vs `−0.01 eV`) while passing huge errors (`−0.05` vs `−0.80 eV`). **Fix:** Gate `E2` on `|E2_UMA − E2_DFT| ≤ 0.10 eV` (plus sign agreement whenever $|E_2^{\mathrm{DFT}}| \ge 0.05\text{ eV}$), and validate **two `<100>` `E3` paths** (one `Zr` `1st → 2nd` escape + one `Cu/I`).

---

### Q6. `G1` design (three-valued test, floors, and `"any contradiction → close"`)
- **Verdict:** **`ill-posed`** | **Severity:** **`P0`**

#### Four Flaws
1. **`P0` `Zr (ii)` contradicts `§4`:** `§4`'s `1200×` arithmetic shows that free nominal vacancies in `Zr`-doped `Li₂S` would overshoot experimental $\sigma_{\mathrm{ion}}$ (`×82`), implying **strong trapping or a higher near barrier**. Requiring `near < far`—and closing the track on `near > far`—kills the project for producing the physically expected result.
2. **`P0` Undefined 3-valued `OR` and unmeasured `Cu/I` ionic gate:** `Cu/I (i)` (`near < far OR E2 ≥ −0.10 eV`) lacks a 3-valued truth table and has no undecidable band around `−0.10 eV`. More fundamentally, `§4` confirms **ionic conductivity was never measured in the `Cu/I` paper** and its DFT barriers omitted cell, charge, and compensation.
3. **`P0` `"lowest near path"` conflates rattling with escape; method is unstated:** `min(1st→1st, 1st→2nd)` rewards fast trapped intra-shell rattling around `4b`/`4a` even when the escape barrier (`1st → 2nd`) is high. Moreover, `G1` never specifies whether `E2`/`E3` come from UMA or DFT; since the cost cap funds only 1 DFT NEB, `G1` must read UMA `E3`—yet its `0.02 eV` floor is **`5×` smaller** than `G0`'s `0.10 eV` UMA error!
4. **`P1` `"any contradiction → close"` is over-strict for weak literature evidence:** Only the electronic conductivity surge (`×10³+` for Zr, `×10⁷` for Cu/I) is robustly observed experimentally across the three papers (and even pressed-pellet $\sigma_e$ can reflect secondary phases or non-stoichiometry).

#### Smallest Redesign of `G1`
1. Bind every `G1` observable to its method and set floors above noise/method error: DFT `E4` (`|Δgap| ≥ 0.10–0.15 eV`), UMA `E2`/`E3` (`≥ 0.05 eV`, with a symmetric `±0.05 eV` undecidable band around any `E2` threshold).
2. Test escape (`1st → 2nd`) rather than `min(near)`, and remove `OR` compounds (or explicitly specify Kleene 3-valued logic).
3. Split outcomes by evidence strength:
   - **Hard kill/pause gate:** High-confidence contradictions only (e.g., *both* `Zr` and `Cu/I` widen the gap `Δgap > +floor` in neutral DFT after Q7 functional verification, or `G0` fails).
   - **Owner-review diagnostic (no auto-close):** `Zr` `near vs far` sign and `Cu/I` ionic barrier (unmeasured in literature).

---

### Q7. `E4` without `+U` (fixed-occupation PBE gap direction)
- **Verdict:** **`change`** | **Severity:** **`P1`**

#### Can the Direction Flip with `+U` or HSE06? **Yes**
- **`Zr⁴⁺` (`4d⁰`, empty d-shell):** PBE underestimates the `Li₂S` host gap and lowers unoccupied `Zr 4d` states relative to the `Li 2s/S 3p*` CBM, readily creating a shallow in-gap `4d` level (`Δgap < 0`). Adding `+U` on empty `4d⁰` pushes unoccupied `d` states **up** by $+U_{\mathrm{eff}}/2$ (and HSE06 shifts `4d` vs `s/p` states differently), which can push a shallow `Zr 4d` state back into the conduction band and flip `Δgap < 0` to `≈ 0` or `> 0`.
- **`Cu⁺` (`3d¹⁰`, filled d-shell) in `Cu/I`:** PBE self-interaction error pushes filled `Cu 3d` too high, overstating VBM upshift. Under `+U` or HSE06, `Cu 3d` sinks deeper into the valence band. For `Cu_Li` alone, residual `Cu 3d–S 3p` repulsion usually preserves `Δgap < 0`, **but** in `Cu_Li + I_S + V_Li`, competing `I 5p`/vacancy/strain effects can flip a small PBE narrowing (`−0.05` to `−0.2 eV`).

#### Two DFT Implementation Traps
1. **`P0/P1` Odd-supercell zone-folding bug in `3×3×3`:** Antifluorite `Li₂S` has an **indirect** band gap (VBM at `Γ`, **CBM at `X`** `= (1/2, 0, 1/2)` in primitive reciprocal coordinates). Because `3` is **odd**, `X` does **not** fold to `Γ` in primitive `3×3×3`! A `Γ`-only `nscf` misses the host CBM and compares defect levels against the wrong direct `Γ–Γ` gap.
2. **`P1` `occupations='fixed'` metallic-collapse trap:** Any PBE band crossing causes `occupations='fixed'` either to fail SCF convergence or to occupy bands strictly by index per k-point, returning a bogus negative indirect gap.

#### Required Changes
1. Seal an **even `Γ`-centered `nscf` k-mesh** (at least `2×2×2`, preferably `4×4×4`) in `3×3×3` so folded `X` is sampled.
2. Add a small-smearing (`0.005 Ry` Gaussian) metallic pre-check and define `gap = max(0, min_k ε_{N+1,k} − max_k ε_{N,k})`, explicitly recording `metallic = true` when bands overlap.
3. Raise the meaningfulness floor to **`≥ 0.10–0.15 eV`**, log dopant-orbital PDOS at VBM/CBM, and reserve a conditional **single-point HSE06 (or `+U` bracket) check** for borderline `G1` contradictions and top Stage-2 finalists.

---

### Q8. Fixed cell (`ions only`, stress sign vs pressure-correcting `E1`)
- **Verdict:** **`change`** | **Severity:** **`P1`** *(plus **`P0`** precursor clash)*

#### Diagnosis
- In `3×3×3` ($V_0 \approx 1257\text{ Å}^3$, $B \approx 40\text{ GPa}$), $\Delta E_V = -P^2 V_0/(2B)$ is `−25 meV` at `0.5 GPa`, `−98 meV` at `1.0 GPa`, `−221 meV` at `1.5 GPa`, and `−392 meV` at `2.0 GPa`.
- Because $\Delta E_V < 0$ **for both compressive and tensile stress**, fixed-cell `E1` systematically penalizes high-misfit dopants (`I⁻`, `Te²⁻`, `La³⁺`, `Ba²⁺`, `Zr+4V`) by `50–250+ meV`, skewing `E1` rankings and triggering false `"separate-phase suspect"` flags in `G2`. Recording stress sign does not fix this.
- `§1`'s `"never variable-cell"` contradicts `§2`'s relaxation of MP reference phases, and `G3`'s `"If a volume correction is needed"` is an open post-hoc switch.

#### Required Changes
1. Clarify `§1`: **`vc-relax`** (`|P| < 0.05 GPa`) for primitive `Li₂S` and all competing `E1` hull phases; **fixed-cell (`ions only`)** strictly for doped supercells.
2. Remove `"If a volume correction is needed"`. Pre-commit unconditionally to `E1_corr = E1_raw − P² V_0 / (2 B_method)` (with each method's own undoped `Li₂S` bulk modulus `B_method`) for `G2` and ranking, while logging `E1_raw`, hydrostatic `P`, and **deviatoric stress norm** `‖σ_dev‖` (flag `|P| > 1.5 GPa` or `‖σ_dev‖ > 1.0 GPa` for `4×4×4` check).
3. In Stage-0 UMA, run one diagnostic `E1_raw + ΔE_V` vs `E1(vc-relax)` check on the 4 references to confirm deviatoric stress is minor; keep fixed-cell without `ΔE_V` for `E2`, `E3`, and `E4`.

---

### Q9. Tool plan (`§5`): traps in enumeration, sealing, gate code, and self-tests
- **Verdict:** **`change`** | **Severity:** **`P0`**

#### Traps to Fix Before Coding
1. **Enumeration blow-up (`P0`):** Implement the bounded deterministic enumeration grammar (Q1) before sealing so `Zr_4b+4V` (`7,471`) and Stage-1 `M⁵⁺` (`13,543` / `69,315`) never stall or silently truncate.
2. **Missing post-relaxation site-identity validator (`P0`):** Ionic relaxation of multi-vacancy/interstitial cells can cause a neighboring Li to hop into a vacancy (collapsing `"far"` into 1st shell, or converting `Zr_4b+4V` into `Zr_8c+3V`). Map every relaxed structure back onto host `8c`/`4a`/`4b` sites; if any ion displaces $> 1.0\text{ Å}$ into another site, mark `status = "site_reconstructed"` and refuse to assign its original site label to `E2`.
3. **Stage-0 execution order gaps (`P1`):** `§5` omits (i) a deterministic pre-coded selector for step 2's `"3–4 configurations each"`, (ii) `E1` competing-phase DFT relaxations, (iii) DFT endpoint relaxation prior to `E3` DFT NEB, and (iv) **short-circuiting before steps 3 & 5 (`E4`) if step 2 fails `G0`**.
4. **`E1` tool port (`P0`):** Replace single-exchange argyrodite logic with the general same-method convex-hull LP (Q4) and seal the exact MP release/snapshot ID + `polymorph window`.
5. **Typed gate records & manifest interlock (`P1`):**
   - Store all metrics as typed objects `{status: "ok"|"undefined"|"failed"|"reconstructed", value: float|null}` so `NaN` cannot silently sort to top/bottom or mis-evaluate comparisons.
   - Hash the **entire run manifest** (host cell, PP SHA-256s, UMA/fairchem versions, QE/NEB templates, MP snapshot, config table, Stage-0 picker, gate thresholds, and ranking rule); gate/readout code must verify the manifest hash and refuse to rank on mismatch.

#### Required Self-Tests to Add (Beyond `§5`'s 5 Negative Cases)
- Bipartite rejection: `within 1st shell` around `8c` returns `status = "undefined"`, never builds a `<110>` NEB.
- Post-relaxation site hop: mock `"far"` vacancy jumping to 1st shell → tagged `"site_reconstructed"`, excluded from `E2`.
- Multi-phase & fractional-stoichiometry `E1` atom balance (`Cu/I → LiI + 0.5 Cu₂S` and a 3-phase tie-triangle; error `< 1e-12`; explicit `N_dop`).
- `G0` unit check: assert energy MAE is computed in `eV/cell`, catching `meV/atom` scaling bugs.
- `E4` metallic collapse: mock `CBM ≤ VBM` → returns `gap = 0.0, metallic = true`.
- NEB multi-saddle / spectator-swap (`> 0.8 Å`) rejection.
- Canonical symmetry-hash invariance under atom permutation and periodic wrapping (`±1`).
- `"undefined"`/`null` isolation in rankings and gates.
- Gate-failure interlock: `G0=FAIL`, `G1=CONTRADICTS`, `G1=ALL_UNDECIDABLE`, and `manifest_mismatch` all return `ranking = null`.

---

### Q10. Still tunable after results (pre-run freeze checklist)
- **Verdict:** **`change`** | **Severity:** **`P0`**

#### A. The 5 Open Choices Listed in `§6` Q10
1. **`G0` `E3` tolerance (`0.10 eV`):** Freeze before first run (alongside `eV/cell` energy MAE, local force RMSE, `E1`, `Zr 8c/4b` order, and 2nd `E3` path).
2. **`G1` magnitude floors (`0.02 eV` / `−0.10 eV`):** Freeze before first run after raising above noise (`≥ 0.05 eV` for `ΔE3`, `≥ 0.10–0.15 eV` for `Δgap`) and fixing Q6 logic.
3. **`G2` threshold (`773 K` ideal solution):** Freeze before first run after adopting cell-size-independent `x_ref`, explicit `Cu/I` rule, and `E1_corr`.
4. **Number of Stage-2 candidates (`K`):** Freeze before first run (e.g., `"top K = 5 passing aliovalent candidates by the sealed ranking rule, or all passing if fewer"`).
5. **The machine:** Freeze the **numeric software stack** (QE version, GBRV PP hashes, `fairchem`/UMA checkpoint, dtype) before running; freeze both the **job-count cap** and the **GPU-hour conversion per GPU SKU** before job 1 so switching hosts cannot stretch the budget.

#### B. 8 Hidden Tunable Choices NOT Listed in Q10 (Must Also Be Frozen Before Run 1)
1. **`P0` Stage-1 ranking function / aggregation rule** across `(E1, E2, E3, E4)` and handling of `k_V = 0` isovalent dopants (`E2 = E3 = undefined`).
2. **`P0` Exact Stage-1 dopant roster** (`"About 20 dopants"`), formal valence / $k_V$, and which `M³⁺`–`M⁵⁺` dopants test both `8c` and `4b` vs `8c` only.
3. **`P0` Bounded enumeration grammar for `k ≥ 3` vacancies** and **deterministic Stage-0 `"3–4 configs"` selection rule**.
4. **`P0` Removal of `"If a volume correction is needed"`** in `G3` (commit unconditionally to `E1_corr` or `E1_raw`).
5. **`P1` Exact MP database snapshot ID and `polymorph window`** (`e_above_hull` cutoff) in the `E1` tool.
6. **`P1` Exact QE DFT numerics for all dopants:** `k`-meshes (`scf`/`relax`/`neb`/`nscf`, with even `Γ`-centered mesh in `3×3×3`!), smearing, and verification that `60/480 Ry` converges for the hardest Stage-1 GBRV pseudopotentials (e.g., `F`, `Cu`, `O` if included).
7. **`P1` Exact UMA NEB hyperparameters:** odd image count (`5` or `7`), `CI-NEB`, `IDPP` interpolation, spring constant, optimizer, `fmax` (prefer `0.02–0.03 eV/Å` for UMA NEB), and max steps.
8. **`P1` Card-versioning rule for `"owner decides"` branches:** Owner overrides cannot mutate a sealed `v1` manifest in place—they must close `v1` with a record and open a newly sealed `v2` card.

---

## Pre-Code Patch Checklist & Sealed Manifest Template

### Patch Order Before Coding
1. Patch `E3` (`<100>` only, `1st→1st = undefined` for `8c`, explicit escape barrier, single-saddle + spectator check).
2. Patch `E2` (fixed `c_CuI*` + `max min` metric for `Cu/I`; `E2_detrap` from bounded sealed search for `k ≥ 2`; far path from detrapped state).
3. Patch `E1` & `G2` (same-method `vc-relax` convex-hull LP, explicit `N_dop`, unconditional `ΔE_V`, cell-size-independent `G2`).
4. Patch `G0` (`eV/cell` energy MAE, local-shell force RMSE, `E1`, `Zr 8c/4b` order, magnitude-gated `E2`, 2nd `E3` path).
5. Patch `G1` & `E4` (align `G1` with `§4`, raise floors above noise, even `Γ`-centered `nscf` mesh, metallic guard, conditional HSE06/`+U` check).
6. Freeze all Q10 + hidden knobs into a single SHA-256 **sealed manifest** checked by the gate/readout code:

```yaml
manifest_version: "li2s_doping_v1"
software_and_numerics:
  uma_model: "uma-s-1p1"
  uma_task: "omat"
  fairchem_version: "<pin>"
  qe_version: "<pin>"
  gbrv_pp_sha256: { Li: "<sha256>", S: "<sha256>", ... }
  ecutwfc_ry: 60
  ecutrho_ry: 480
  kmesh_3x3x3: { scf_relax: [2, 2, 2], nscf_e4: [4, 4, 4], shift: [0, 0, 0] }
  metallic_smearing_ry: 0.005
  neb: { n_images: 5, climbing_image: true, interpolation: "idpp", k_spring: 0.1, fmax_ev_a: 0.025, max_steps: 1500 }
mp_hull_reference:
  mp_snapshot_id: "<pin_date_or_release>"
  polymorph_window_ev_atom: 0.10
  precursor_relax: "vc-relax (|P| < 0.05 GPa)"
  supercell_relax: "ions-only (fixed host lattice)"
  e1_volume_correction: "unconditional (-P^2 V0 / 2 B_method)"
  e1_codopant_norm_ndop: 1  # or 2; lock before run 1
enumeration_and_selection:
  exhaustive_orbit_cap: 500
  multi_v_truncation_rule: "<exact deterministic grammar>"
  stage0_dft_sp_picker: "<exact deterministic index rule>"
  post_relax_max_site_disp_a: 1.0
  neb_max_spectator_disp_a: 0.8
stage1_roster_and_ranking:
  dopants: [ ... ]  # exact list + oxidation state + 8c/4b sites
  ranking_formula: "<exact lexicographic or scalar rule>"
  isovalent_handling: "separate_diagnostic_table"
  stage2_top_k: 5
gates:
  G0: { force_rmse_global: 0.15, force_rmse_local: 0.20, rel_e_mae_ev_cell: 0.08, e1_mae_ev: 0.15, e2_err_ev: 0.10, e3_err_ev: 0.10, zr_8c_4b_order: true }
  G1: { dgap_floor_ev: 0.15, de3_floor_ev: 0.05, e2_band_ev: [-0.15, -0.05], hard_close_scope: "electronic_both_contradict_after_hybrid_check" }
  G2: { T_ref_K: 773, x_ref: 0.02, mode: "two_tier_flag" }
  G4: { probe_cell: "4x4x4", de2_tol_ev: 0.05, de3_tol_ev: 0.04 }
cost_cap:
  stage0_jobs: { dft_sp: 20, dft_neb: 2, dft_relax: 4, dft_nscf: 5, bulk_precursors: "<count>" }
  gpu_sku: "<pin>"
```
