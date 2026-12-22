---
title: "agy GW 회신 (⚑보조) — 우주 HTCS 1호 카드 (녹는 에너지 ⑧ · cd0a03148) — NO-GO · P0 11 (섞임 열이 호스트 Li 를 얼려 둠 · 두 변수 지름길이 시험을 통과 · 두 배 셀과 호스트 항 · 자리별 실패 규칙 · 경쟁상 LP · 되풀이 시험의 빈틈 · W · Al 라벨 · 후보 규칙 · 4 단 시점 · 속도 시험이 대조를 먼저 봄 · '사용자에게 묻는다' 출구) · P1 10 · P2 6 · Q1–Q13"
date: 2026-12-22
updated: 2026-12-22
tags: [review, space-battery, htcs, screening, solubility, uma, estimand-card, agy, reply, letter]
letter: GW
track: space-battery
channel: agy
kind: reply
status: "수령 2026-12-22 (사용자 붙여 넣음 · 전체 회신서 + 증거 ZIP 44 항목 반입 → kb/reviews/agy_GW_reply_evidence_2026_12_22/ · SHA256SUMS 43 일치 · 회신 원문 sha256 0820d0e0e9ab3b00…) · ⚑보조 · 우리 재현 → kb/reviews/claude_GW_repro_2026_12_22/ · 대조표 claude_GW_reconcile_space_htcs_card_2026_12_22.md · 카드는 안 고침"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GW_prompt_space_htcs_card_2026_12_22.md` (Codex 와 같은 글 · 서로의 회신은 안 붙임) · 증거 `kb/reviews/agy_GW_reply_evidence_2026_12_22/` (ZIP sha256 `af749d2316b3ede6…`) · 대조표 `kb/reviews/claude_GW_reconcile_space_htcs_card_2026_12_22.md`

> ⚑보조 — agy 판정은 Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다 (반박 두 곳 규칙). 아래는 증거 ZIP 의 회신 마크다운 원문 그대로 · 맨 아래 부록은 사용자가 붙여 넣은 agy 창 요약 (업로드 경로 줄만 뺌).

**NO-GO** for ratifying `db/properties/space_htcs_estimand_2026_12_22.json` at `cd0a03148` as written.

The overall direction — separating lattice-entry solubility (`⑧`) from the closed interface-reaction bundles, pre-registering an instrument test (`G4`) before computing a map, and keeping the list rule-based (`731 → 397 → 76 → 122`) — is well motivated, and `htcs_designs.py --selftest` (95/95), `check`, `shape`, `geometry`, and the IID G4 combinatorics (`1501/166320`) all reproduce cleanly. However, independent quantitative checks uncover **11 P0 defects** (and **10 P1 defects**) where the quantity or test is undefined/ill-posed, a trivial 2-term confounder (`|q - q_site| + c·Z`) passes G4 with `U = 0` in both columns, one "experimental" control (`W6`) has zero experiment, the frozen-host 823 K entropy reverses cross-charge signs and collapses both G4 power and LOO pick survival, and major post-result freedoms remain open. Ratification should wait for a revised card closing P0-1–P0-11 (and P1-1–P1-10) before any UMA run.

---

## Verification Scope (`cd0a03148`)

- **Isolated read-only audit:** Detached checkout `/tmp/gw_review_cd0a03148` at `cd0a03148` (`git status --porcelain == ""` verified throughout). Zero UMA runs, zero DFT runs, zero jobs submitted, zero MP API calls, zero repository changes, zero other GW replies read.
- **Primary hashes verified:** `space_htcs_estimand_2026_12_22.json` (`74ce9d7a2443f552`, matches `decisions.json` `D-2026-12-22-space-htcs-solubility-map` `proposed`), `space_htcs_designs.json` (`a3b8f52e68b7064f`, byte-exact match to fresh `htcs_designs.py build`), `tools/space/htcs_designs.py` (`3ce7f13a473c6b72`), `comp1_V0_k444.cif` (`1ef12658d2c64346`).
- **Baseline tool reproduced:** `--selftest` **95/95**, `check` **✅**, `shape` (`96.3%`/`94.3%`, within-SD `7.4`/`17.2 meV/atom`, `0.0000` halide spread), `geometry` (136 holes, 28 voids, 16 symmetry ops, exact Burnside orbit counts).

---

## Findings (P0–P2 at `cd0a03148`)

### P0 — Quantity Undefined, Test Undefined/Broken, or Major Post-Result Freedom (11 Items)

1. **P0-1 · Frozen-host 823 K mixing entropy (`mix_ts`) fabricates `+0.31` to `+0.70 eV/M` of phantom entropy, flips cross-charge signs, refutes `§2 L54`, and collapses G4 power** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2:L54`, `§2-4:L271`, `§3:L293`, `machine.TS_eV_per_M:L596–606`; `tools/space/htcs_designs.py:28,132–146`.
   - **Concrete failing case:** `mix_ts` treats host Li as completely frozen ($S_{\text{host}}(\text{Li}) = 0$) and computes Stirling bulk mixing of vacancies over 24 Li sites and added Li over 28 empty holes (`Li1: 0.295, Li2: 0.587, Li3: 0.777, Li4: 0.926, P3: 0.671, P4: 0.465, P5: 0.160, P6: 0.454, P7: 0.648 eV/M`; spread **`0.767 eV`** = `7.7× w₈`). At 823 K, superionic $\text{Li}_6\text{PS}_5\text{Cl}$ already has its 24 Li disordered over 48–52 sites ($c_{\text{Li}} \approx 0.46\text{–}0.50$), where $\partial S/\partial N_{\text{Li}} \approx 0$ or negative! Under a host-subtracted 52-site disordered Li sublattice, $\Delta(TS) = T(S_{\text{doped}} - S_{\text{host}})$ is `Li1: +0.295, Li2: +0.278, Li3: +0.256, Li4: +0.227, P3: +0.170, P4: +0.168, P5: +0.160, P6: +0.146, P7: +0.127 eV/M` (full spread `0.168 eV`; 48-site spread `0.147 eV`). Thus `Li3 − Li1` shifts **`-0.482 eV`** in the card vs **`+0.039 eV`** in the disordered host (**opposite sign**, lying outside `[⑧₀, ⑧₈₂₃]`, directly refuting `§2:L54` *"실제 섞임은 두 끝 사이 어디쯤이다"*). On G4(c), this adds a **`+0.292 eV` (`Zn2`) to `+0.482 eV` (`Y3/Ga3@Li`) phantom penalty against `Ag1`**: even an ideal model (`good = 0.0, poor = +0.50 eV, σ = 0.10 eV`) sees dual-column G4 pass probability plunge from **`99.8%` → `66.3%`** (and **`48.0%` → `3.5%`** when `Mg–Zn` differs by `0.05 eV` as in `muy2025`!).
   - **Smallest fix:** Replace `mix_ts` with the host-subtracted 48-site (or 52-site) disordered-Li $\Delta(TS_{\text{mix}})$ formula (spread `0.15–0.17 eV`, exact combinatorial or thermodynamic limit explicitly stated), and require cross-charge G4(a)/(c) on `⑧₀` (using the corrected `⑧₈₂₃` as a sensitivity check, or bound-cluster entropy).

2. **P0-2 · Trivial 2-term confounder `E₀ = A·|q − q_site| + B·Z` passes G4(a)+(b)+(c) with `U = 0/24` in BOTH `⑧₀` and `⑧₈₂₃` (and passes G6), while correlated nulls inflate $p$ `3.2–9.2×`** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-3:L221`, `§4 G4:L303–308`, `§5a:L321`, `machine.G4`.
   - **Concrete failing case:** Combining the exact two 1D confounders that G4(b) and G4(c) tried to block separately — e.g. `E₀ = 1.5·|q − q_site| + 0.05·Z` (any `B/A ∈ [0.0170, 0.0580]`) — passes G4 with **`U = 0.0/24`, `(b) = 6/6`, `(c) = 3/3` in BOTH `⑧₀` and `⑧₈₂₃`** and passes G6, yet maps giant alkalis **`K1`, `Rb1` (`1.52 Å`!), `V5`, `Nb5` as SOLUBLE** and known/candidate **`Ca2`, `Ge4`, `Sn4`, `Sr2`, `Ba2`, `Ti4`, `Zr4`, `Hf4` as NOT SOLUBLE**! In an 87-descriptor (174 directional) scan, **`thermal_conductivity`** AND **`thermal_diffusivity`** both pass with `U = 0/24, 6/6, 3/3` (mapping `W4, W6, Au3, Rh3, Cu1/2` soluble and `Ge4, Sn4` insoluble). Under chemistry-family correlation, exact null pass rates jump from IID `1501/166320 = 0.00902` to **`41/1440 = 0.0285`** (`3.15×`, 8 blocks `{RE3, G13, Q5}`), **`73/1260 = 0.0579`** (`6.42×`, 7 blocks), and **`1/12 = 0.0833`** (`9.23×`, favorable charge order `9/120` + tiny noise).
   - **Smallest fix:** Upgrade **Kang 2023 (`Sn4+`, `q=4, Z=50, k=66.8`)** and **Toan 2024 (6 dopants in one `Li6PS5Cl` route)** to `꼭: true` before Stage 2. Adding `Sn4+` to `good` **provably kills all three**: `thermal_conductivity` (`5/7` anti-Z), `thermal_diffusivity`, and **every `|q − q_site| + c·Z` (`c ≥ 0`)** (passing range shrinks to empty, since `Sn4` and `Zn2` both have `|q − q_site| = 1` with `Z(Sn) = 50 > Z(Zn) = 30`). Adding `Sn4+` + `Ca2+` yields `p_IID = 3574/675675 = 0.00529` (`U ≤ 4/40`, 2 same-`q` + 7 anti-Z) even without `Al3+`.

3. **P0-3 · `G5` 104-atom supercell is undefined and symmetry-inequivalent (`Imm2` polar $x$-axis), host term isn't scaled by $N_{\mathrm{fu}}/4$, cell count mismatches (`3` vs `5`), and `htcs_designs.py` aborts on non-cubic cells** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§1b:L34–35`, `§2:L52`, `§2-1:L89`, `§4 G5:L310`, `§8:L364`; `tools/space/htcs_designs.py:320–321`; `db/structures/comp1_V0_k444.cif`.
   - **Concrete failing case:** `comp1_V0_k444.cif` is **polar orthorhombic `Imm2` (IT #44)** (Cl shifted `-0.786 Å` and free-S `-0.396 Å` along polar $x$), NOT cubic-symmetric! Consequently, **`2×1×1`** (32 ops, point-group order 4, polar $x$-image `20.11 Å`) is **strictly symmetry-inequivalent** to **`1×2×1`/`1×1×2`** (16 ops, PG order 2, polar $x$-image `10.055 Å`). Card never pins the supercell matrix, never specifies which site (`Li` vs `P`) for `Si4`/`Y3` (`Ag1` + `Si4×2` + `Y3×2` = **5 cells**, contradicting `"3 셀"` at `L89`/`L364`), states the host term is `"모든 M 에 똑같이 들어가는 상수"` (`L52` — off by **`+2.076 eV`** on 104-atom cells where $8\delta_H = 4.152\,\text{eV}$!), leaves 104-atom search (`Si4@Li` has `~48,645` orbits, 40 starts = `0.08%` coverage) undefined, and `htcs_designs.py:320–321` rejects any non-cubic cell.
   - **Smallest fix:** Scale host term explicitly by $N_{\mathrm{fu}}/4$ using a consistently relaxed 104-atom host; pin `2×1×1` (preserving PG order 4) or `2×2×2`; explicitly pin the G5 cells (`3` specified sites or all `5` cells) and their 104-atom sampling/inheritance protocol; update `§8` budget accordingly.

4. **P0-4 · Two-site (`q=3, 4`) column combination rule & single-site G2-failure fallback are undefined** [`reproduced` / `read only`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2:L54`, `§2-1:L93`, `§2-4:L271`, `§4 G2:L301`.
   - **Concrete failing case:** For `q=4` (`Si4` + 16 others), card `T·S(Li4) − T·S(P4) = +0.461 eV` (`+0.106 eV` for `q=3`). Card never specifies whether `⑧₈₂₃(M)` takes `min(⑧₈₂₃(Li), ⑧₈₂₃(P))` independently (allowing site switch between columns whenever `0 < ⑧₀(Li4) − ⑧₀(P4) < 0.46 eV`) or locks to the `⑧₀`-winning site, nor whether `M` is graded from the surviving site or marked `미판정` if only one of its two sites fails G2.
   - **Smallest fix:** Pre-register explicitly: (a) `⑧₈₂₃(M) = min(⑧₈₂₃(Li), ⑧₈₂₃(P))` with a `site_switch` flag (after fixing `mix_ts` per P0-1, where `Li4 − P4` shrinks to `0.060 eV`), and (b) if one site passes G2 and the other fails G2, retain the passing site with an `other_site_G2_fail` flag (`미판정` only if both fail).

5. **P0-5 · 52-atom Cl-starvation wall (`4 Cl < 6 Cl`) biases `E_LP` for `q=3..6` ternary chlorides, and `dissolution_energy.py` `shell_lp` hangs ($\binom{N}{5} > 10^8\text{–}10^9$) & fails to exclude `Li6PS5Cl`/argyrodites from `E_LP`** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2:L51`, `§2-1:L97`, `§4 G3:L302`, `§8:L365`; `tools/cascade/dissolution_energy.py:106–108,211,287`.
   - **Concrete failing case:**
     1. A 52-atom cell contains only **4 Cl atoms**, capping any competing halide with `Cl/M > 4` ($\text{Li}_3M\text{Cl}_6$ for 29 `q=3` dopants, $\text{Li}_2M\text{Cl}_6$ for 17 `q=4`, $M\text{Cl}_5/\text{Li}M\text{Cl}_6$ for 4 `q=5`, $M\text{Cl}_6$ for 4 `q=6`) at $\alpha \le 4/6 = 0.667$ (vs `1.000` in 104-atom G5 and dilute experiment), artificially raising `E_LP` and biasing $M$ toward false solubility!
     2. `shell_lp` (`dissolution_energy.py:287`) uses brute-force `itertools.combinations(range(N), 5)`. From the repo's real MP 2026.09.28 `li2s_stage0` shell alone, even the 3-element lower bound gives $\binom{88}{5} = 3.9 \times 10^7$ (`Y`), $\binom{110}{5} = 1.2 \times 10^8$ (`Ag`), $\binom{132}{5} = 3.1 \times 10^8$ (`Sb`); full 5-element shells (`~250` structs) hit **`7.8 × 10⁹`** 5×5 solves!
     3. `select_shell` (`L106–108, 211`) always retains `lowest_observed` (`mp-985592` `Li6PS5Cl`) plus all `E_hull ≤ 0.10` phases (including MP `Li6PS5Cl`, `Ag6PS5Cl`, `Li10Si/Ge/SnP2S12`, or doped argyrodites), AND pulls 21 elemental `S` polymorphs, `Cl2`, 160-site `SCl4`, and 191-site `Zr64S127` (3-element 27-M `li2s_stage0` already hit **930** phases, so 5-element 58-M will hit **3,000–6,000+**, `12–22 GPU-h`, not `~1,500` / `2–4 GPU-h`!).
   - **Smallest fix:** (a) Replace `shell_lp` brute force with `scipy.optimize.linprog(method='highs')` + per-formula lowest-energy collapse; (b) explicitly exclude `Li6PS5Cl` and argyrodite-isostructural `Li-M-P-S-Cl` phases from `E_LP`; (c) evaluate the dilute-limit LP by padding target composition with $+k(\text{Li}_3\text{PS}_4+\text{Li}_2\text{S}+\text{LiCl})$ and subtracting $k E_{\text{LP,fu}}$ (zero extra UMA cost!) whenever `LiCl` is exhausted; (d) cap `max_sites = 100` (with fallback) and `max_per_formula = 3` + lowest observed.

6. **P0-6 · `G1(b)` median over 13 mixed cells hides up to 6 failures (`46%`), tests only 1 `Li4` cell, and suffers a `91.4%` false-pass reproducibility trap; critical search/anneal parameters are unpinned** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-2:L110–115`, `§2-4:L277`, `§4 G1/G2:L300–301`, `machine.thresholds:L650`.
   - **Concrete failing case:**
     1. Coverage ranges from `100%` (`P5: 1/1, Li1: 2/2, P4: 11/11, Li2: 36/36`) down to **`10.4%` (`Li3: 40/386`)** and **`1.50%` (`Li4: 40/2672`)**. The 13 sampled controls are `6 P3 + 6 Li3 + 1 Li4 (Si4@Li)`. A `median(|d₁₂|) ≤ 0.10 eV` allows **6 of 13 cells** (e.g. `Si4@Li` + 5 of 6 `Li3` controls!) to fail by `> 1.0 eV` while G1 passes and `w₈` stays `0.10 eV`. Worse, in a narrow-basin landscape ($m=3$ low basins, bulk $\ge +0.40\,\text{eV}$, 10,000-trial MC), `Li4` overshoots the ground state by **`+0.390 eV`** on average yet gives `median|d₁₂| = 0.005 eV`, **false-passing `91.4%` of trials** (`Li3`: `+0.296 eV` overshoot, `51.3%` false-pass)!
     2. Unpinned parameters: `4.5 Å` near-`M` pool (`ALL` vs `ANY` defects) differs by **23× for `Li4`** (`87` vs `1,986` orbits; `Li3`: `44` vs `225`; `P3`: `34` vs `87`; `P7`: `21` vs `57`); padding selection for `K < 40` (`P5` has `174` 1-Li-moved orbits); `Langevin friction 0.02` units (`0.02` ASE units = `0.00204 fs⁻¹` vs `0.02 fs⁻¹`, **10× difference**); quench frame (final vs lowest-PE); pre-anneal top-3 before vs after G2; deterministic hash seed rule (Python `hash()` varies across runs).
   - **Smallest fix:** Require `median(|d₁₂|) ≤ 0.10 eV` AND `max(|d₁₂|) ≤ 0.25 eV` (or `≥ 11/13 ≤ 0.15 eV`) with `≥ 2–3` `Li4` cells tested; replace blind `Li4`/`Li3` uniform sampling with Ewald/Madelung-ranked pre-screening (top-20 lowest-Ewald + 20 stratified/near-`M`); freeze `"ALL defects ≤ 4.5 Å"`, `sha256(f"{seed}:{cell_id}")` RNG, explicit `fs⁻¹` friction, G2-before-anneal ordering, and final-frame quench in `machine` and runner code before G0.

7. **P0-7 · `W6` (`lee2024`) has ZERO experiment yet is listed under `2-3_대조_라벨 (실험 · 결과 전 봉인)`; `Al3` is a 5-pair unverified secondary-quote bottleneck** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-3:L117,L182–190,L211–215`; `litdb/papers/lee2024_*.md:L3,L119,L362`; `litdb/papers/he2023_*.md:L3,L9,L13`.
   - **Concrete failing case:** `lee2024` digest `L362` states verbatim **`"실제 합성 보고는 없다"`** (`Li5.75P0.75W0.25S5I` is purely an MTP/DFT theoretical study). Meanwhile, only **1/12** G4 controls (`Ag1`) is pure `M`-only in `Li6PS5Cl`; `Al3` (`he2023` secondary quote of Zhang 2020 for a `Br` host, where `he2023` forbids citing secondary numbers) accounts for **5/6 of G4(b)** and is rated strongly unfavorable by `muy2025` DFT.
   - **Smallest fix:** Move `W6` out of experimental controls (relabel `계산 전용` or remove); before Stage 2, digest Zhang 2020 (`Al3`), Adeli 2021 (`Ca2/Al3`), Kang 2023 (`Sn4`), and Toan 2024 (6 dopants in one `Li6PS5Cl` route), and pre-register host/co-dopant/`x=0.10` inclusion rules before reading them.

8. **P0-8 · `Al3` calibration control leaks into `q=3` shortlist picks (`§2-5 L283`) AND LOO on 3 solubles + `T·S` kills 64–78% of genuinely soluble `q=1`/`q=5` candidates** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-4:L278`, `§2-5:L283`.
   - **Concrete failing case:**
     1. `§2-5:L283` excludes only `"Ag · Mg · Si"` from picks — **omitting `Al3`** (`shortlist_ok=True` in `q=3`, 5-pair G4(b) control!). Whenever G4 passes, `Al3` is nearly guaranteed to be lowest in `q=3` and steal the `q=3` pick slot.
     2. With `n_good = 3`, removing `max(sol)` turns LOO-safe into `≤ median(sol)` in BOTH columns. Combined with `T·S(823 K)` pushing `Ag1 (0.29)` to `max(sol)`, even at **`5.3σ` separation** (`N = 200,000` MC), LOO **disqualifies `63.9%` of graded-soluble `q=1` and `77.9%` of `q=5` candidates** (e.g., `Nb5` at `⑧₀ = -0.15 eV` — `0.15 eV` better than `Ag1` and `0.95 eV` below `Sb5` — is LOO-banned!).
   - **Smallest fix:** Exclude **all G4 controls** (including `Al3` and any promoted `Sn4`/`Ca2`) from picks; expand `n_good ≥ 4–5` (`+Sn4, +Ca2`), fix `mix_ts` (P0-1), and make LOO an informative flag (or apply LOO only against `T_insol`) rather than a hard ban when `n_good ≤ 4`.

9. **P0-9 · Direct internal contradiction on Stage-4 amendment timing (`L102` vs `L370/L379`)** [`read only`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-1:L102` vs `§8:L370`, `§9:L379`.
   - **Concrete failing case:** `L102` mandates defining Stage-4 DFT thresholds **before seeing Stage-3 results** (`"3 단 결과를 보기 전에 개정으로 정하고"`), whereas `L370` (`"차례 2–4 → 등급 · 후보 → 4 단 개정"`) and `L379` put the Stage-4 amendment **after** Stage-3 grades/picks are seen — opening full post-hoc threshold tuning!
   - **Smallest fix:** Enforce `L102` everywhere: amend Stage-4 rules after Stage-2 G4 passes and **before Stage 3 starts**; remove `"등급 · 후보 → 4 단 개정"` from `L370`.

10. **P0-10 · Timing run (`host + Ag`, `L367`) leaks a G4 control value (`⑧(Ag1)`) BEFORE Stage 2 and label/scope freeze** [`read only`]
    - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-3:L228`, `§6:L342`, `§8:L367–370`.
    - **Concrete failing case:** `L367` runs `host + Ag` first to measure GPU-h/step while `L368` allows asking the user to alter budget/scope and `L228` freezes labels `"2 단의 첫 UMA 값이 나오기 전까지만"`. Running `Ag1` leaks the first control energy before Stage 2 formally opens.
    - **Smallest fix:** Benchmark speed ONLY on **`host` + a non-control dummy cell** (reporting wall-time/step only, zero energy readout), and freeze all labels, card edits, and tools before running any UMA inference.

11. **P0-11 · `"Stop and ask user"` escape hatches in `G1`, `G5`, and budget overflow (`L300, L310, L368`) allow post-results retuning** [`read only`]
    - **Location:** `space_htcs_estimand_2026_12_22.json` `§4 G1:L300`, `§4 G5:L310`, `§8:L368`, `§9:L378`.
    - **Concrete failing case:** Unlike `G4` (hard close), `G1` (`L300`), `G5` (`L310`), and budget overflow (`L368`) say `"멈추고 사용자에게 묻는다"`, and `§9:L378` omits close conditions for `G1`, `G3`, `G5`, and `G6` failures — permitting ad-hoc sampling/cell-size/threshold revisions after seeing Stage-2 UMA numbers.
    - **Smallest fix:** Make `G1`, `G3`, `G5`, and `G6` deterministic hard-close / withhold conditions in `§9`, requiring a new decision ID (never an in-place edit) for any retry, and make the Tier-1 interim report (`L370`) strictly read-only.

---

### P1 — Result Would Mislead Without the Change (10 Items)

1. **P1-1 · Closed-work `Q10` leak: `§2-5 묶음_2_상위_10_옆에_적기` (`L284`) appends S/Cl-only `⑧` next to Bundle 2's closed O-codoped Top-10** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-5:L284`, `§4 G6:L311`, `§5c:L338`, `L13`; `cascade_axes_bundle2_closed_2026_11_11.json:17,183,187`.
   - **Concrete failing case:** Bundle 2's Top-10 (`BaO, SrCl2, SrO, Na2O, LiBr, Na2S, LiF, BaCl2, CaO, SiO2`) has 5 non-Li cations (`Ba, Sr, Na, Ca, Si`), of which **only `BaCl2`** matches the S/Cl-only cells here (`BaO, SrO, Na2O, CaO, SiO2` are O-codoped). Putting S/Cl-only `⑧` grades beside Bundle 2's closed Top-10 creates a stealth re-filter outside Bundle 2 `5_재개_조건 ①` and clashes with `§5c:L338`. Also `G6:L311` inaccurately says `"축 ① 을 떨어뜨린 잣대"` (Bundle 2 did not drop axis ①; only this HTCS card omitted it as Stage 1).
   - **Smallest fix:** Delete `§2-5:L284` (keep `Ba2, Sr2, Na1, Ca2, Si4` inside the HTCS 76-entry map with an `in_91` tag only), reword `G6:L311`, and note Stage-1 overlap in `results_seen` (`L13`).

2. **P1-2 · Stage-1 `Li0.5NiO2` filter is physically self-contradictory (62.5% host cathode Ni precipitates as metal), nearly vacuous (1–3/48), misses `M == Ni` exemption & `M–P` phosphide rule** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-1:L74–82`, `§8:L373`; `db/raw/cascade_axis_ncm_v2_2026_11_04/{host,designs_lno}.jsonl`.
   - **Concrete failing case:** In `host.jsonl`, undoped `Li6PS5Cl | Li0.5NiO2` precipitates **`0.5556 mol` metallic `Ni` (`62.5%` of cathode Ni)**, and `73/91` (`80.2%`) of `designs_lno.jsonl` precipitate metallic Ni (`6.56×` more Ni metal than Ag/Cu in `Ag2O/Cu2O`). Literal Stage 1 flags **`Ni2` (`50.4%` metallic Ni)** because Bundle 2's `M == Ni` exemption (`tracked=[]`, `cls='na'`) was omitted from `§2-1:L75`, and excess `Ni⁰` can artificially pull soft dopants into `Ni–M` alloys. On the 48 `shortlist_ok` dopants, all 7 noble metals are already excluded at Stage 0; of 31 elements in `designs_lno.jsonl`, ONLY `Ag1` (control) and `Cu1` (record-only control) precipitate metal, leaving at most `Bi3, Te4` (`1–3/48` total) — whereas against **Li anode** (`designs_li.jsonl`), **10 elements** (`Ag, As, Ga, Ge, In, Sb, Si, Sn, W, Zn`) form metals/`Li_xM` alloys! Also `L74` omits explicit `x* = argmin_x dE_rxn` and whether `M–P` phosphides count as `"음이온 없는 합금"`.
   - **Smallest fix:** Demote Stage 1 to a record-only diagnostic (or evaluate metal/alloy formation across both `LNO_half` and `Li`), import the `M == Ni` exemption, separate `M⁰` from `Ni–M` alloys, and explicitly define `x*` and the anion set (including `P`).

3. **P1-3 · 48 pick-eligible list retains 13 open-4f lanthanides, `+U` `V5`, toxic `Te4`, 5 multi-`q` element duplicates, and degenerate `q=5`/`q=1` buckets** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-0:L68`, `§2-5:L283`, `§3:L294`, `§10 Q6:L392`; `htcs_designs.py:62–68`.
   - **Concrete failing case:** Open-`d` (`d¹–d⁹`) is excluded for spin/redox reasons, yet **13 open-4f lanthanides** (`Eu2` + 12 in `q=3`, 7 flagged `4f 산화수 여럿`), **`V5`** (`+U 원소`, redox-active `V⁵⁺/⁴⁺/³⁺`, slips through as `d⁰`), **`Ce4`** (excluded by repo's own `li2s_cathode_doping` card for oxidizing `S²⁻`), and **`Te4`** (toxic chalcogen/metalloid) stay `shortlist_ok=True`. Five elements (`Ce, Eu, Ge, Sb, Sn`) appear in **two `q` buckets** with no deduplication in `§2-5`. Meanwhile **`q=5`** has only 4 eligible entries (`Sb5, Ta5` poor controls; `Nb5` Bundle-2 metallic `F_win`; `+U` `V5` — **0 new!**), and **`q=1`** reduces mostly to `Na1` (after `Ag1` control, `Cu1` metal precip, oversized `K/Rb/Cs`).
   - **Smallest fix:** Exclude open-4f (at minimum `4f 산화수 여럿` + open-4f), `+U` (`V5`), `Ce4`, and `Te4` from `shortlist_ok` (keep on map); deduplicate picks by element $M$; relax the rigid 1-per-`q` rule so empty `q=5`/`q=1` slots do not starve rich `q=4` (`Ge, Sn, Ti, Zr, Hf`) and `q=2` (`Ca, Sr, Ba`) groups.

4. **P1-4 · Spin/valence-blind UMA allows `S²⁻ → S₂²⁻` redox & `P⁵⁺ → P⁴⁺` reduction unflagged by G2** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§4 G2:L301`, `§3:L294`.
   - **Concrete failing case:** G2 checks only `P–S < 2.5 Å` and `±10%` volume. High-valence dopants (`Ce4, V5, Sb5, Cu2, Fe3, Cr6, Te6, Re7`) can oxidize host `S²⁻` into persulfide `S₂²⁻` dimers (`~2.05–2.15 Å`) or form `P–P` dimers (`P₂S₆⁴⁻`) during the 600 K anneal while passing G2!
   - **Smallest fix:** Add `min d(S–S) ≥ 2.4 Å`, exact `CN(P–S) = 4 (< 2.5 Å)`, and `min d(P–P) ≥ 2.6 Å` to G2.

5. **P1-5 · Grade dead-zone collapse under `U ∈ {1,2,3}` + global `>8` tie-cancellation bug** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-4:L271–278`, `§2-5:L283`, `§4 G4:L304`.
   - **Concrete failing case:** (a) When G4(a) passes with `U = 3` (1 bad insoluble `< all 3 solubles`, e.g., `good = [0.0, 0.1, 0.2]`, `min_poor = -0.20`, `w₈ = 0.10`), `sol_cut = min(T_sol, T_insol − w₈) = -0.30 eV` drops below **all 3 soluble controls (`0/3` graded soluble)**, trapping every valid soluble candidate in `undecided`! (b) In `§2-5:L283`, a 5+-way tie among the 12 lanthanides in `q=3` pushes the global count `> 8` and cancels clean single winners in `q=1, 2, 4, 5`.
   - **Smallest fix:** Use the 2nd-lowest insoluble for `T_insol` when `n_poor ≥ 8` (consistent with `U ≤ 3` tolerating 1 outlier), and apply the tie cap **per oxidation-state group** rather than globally.

6. **P1-6 · Control-label boundary & confound defects (`Mg2` `x=0.10` in `Li6PS5Cl`, `Zn2` `LiCl` w/o Rietveld, `Nd3` `Cl=1.7` supersaturated, `Ge4` DFT-informed exclusion)** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-3:L129,L141,L165,L177,L207`; `litdb/papers/{muy2025,liu2023,jang2023,xu2026,ma2024}*.md`.
   - **Concrete failing case:** In pure `Li6PS5Cl (y=1)`, `Mg2` is only reported at `x=0.10` (exact boundary, not `> 0.1`; `x=0.125` is Cl-rich `y=1.375`, and `liu2023` `MgF2` also caps at `x=0.10`, while `muy2025` notes `MgS` trace at `x=0.25`); `Zn2` (`jang2023`) precipitates `LiCl` (not `ZnS`) in `ZnO` co-doping with zero Rietveld `a`; `Nd3` (`xu2026`) already shows `LiCl` at `x=0.025` from `Cl=1.7` supersaturation; `Sb5` (`ma2024`) has `Sb = 0.028 + Sn + I`; and `Ge4` (`L207`) admits excluding `Ge` partly because `muy2025` DFT disagreed with experiment (outcome-informed curation).
   - **Smallest fix:** Replace `Ge4`'s exclusion rationale with objective host/citation criteria (halogen-free `Li7PS6`, secondary citation); digest Toan 2024 + Kang 2023 + Adeli 2021 + Zhang 2020 under pre-registered rules; flag `Nd3` and `Sb5` as weak/confounded.

7. **P1-7 · `htcs_designs.py check()` has silent verification holes & `machine` lacks provenance pins and grading/pick/G5/G6 specs** [`reproduced`]
   - **Location:** `tools/space/htcs_designs.py:78,442–534`; `space_htcs_estimand_2026_12_22.json:L401–665`.
   - **Concrete failing case:** Mutating `machine.thresholds` (`T_mix_K = 9999`), `caps_gpu_h['total'] = 1`, `designs.inputs` SHA-256s, prose `§2-3` classes, or deleting `geometry + TS_eV_per_M + shape + sealed_exact` or `counts['후보_자격']` or `G4['best_u_charge_only']` all pass `htcs_designs.py check()` with `[]`! Deleting only `geometry` crashes `check()`. `read_json` omits `object_pairs_hook` for duplicate keys; `machine` has no SHA-256 pins for `designs.json`, `comp1_V0_k444.cif`, `S6`, `OXI`, MP version, or UMA checkpoint, and omits `stage1`/`grades`/`LOO`/`picks`/`G5`/`G6`.
   - **Smallest fix:** Add required `machine.pins` and rule blocks; harden `check()` to reject missing sections/keys, duplicate JSON keys, `designs != build()`, input/CIF SHA-256 mismatches, `thresholds`/`caps_gpu_h` mismatches, and prose-vs-`machine` drift.

8. **P1-8 · UMA cross-chemistry, polymorph (`18.8%`), uneven MP coverage, and competing-phase failure/budget gaps** [`reproduced`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§2-1:L97`, `§3:L292,L294`, `§8:L364–368`.
   - **Concrete failing case:** Repo benchmarks show `16/85` (`18.8%`) binary polymorph flips in UMA (`La2O3` `0.132 eV/fu`), `0.171 eV/Nd` UMA-vs-DFT site error, and `26/58` elements with `≤ 2` S/Cl binaries (`Te` has `0` S-binaries `≤ 0.10`), biasing poorly covered elements toward false solubility. Moreover, default-mode GPU-h estimates (`Stage 2: 30 + 9 + phases ≈ 40 > 30`; `Stage 3: 65 + 12–22 = 77–87 > 60`) already exceed the stated `30 / 60` caps, and silently dropping an unconverged competing phase artificially raises `E_LP` (false solubility!).
   - **Smallest fix:** Mark element `M` `계산실패` if any `E_hull ≤ 0.05` competing phase fails convergence (never drop silently); report `n_M_ternary_quaternary_phases` and flag `0`-ternary "soluble" hits as `thin_hull_risk`; dry-run `shell-fetch` before locking GPU-h caps; verify `turbo` vs default to `≤ 0.5 meV/atom` (`≤ 0.026 eV/M`, not `1 meV/atom = 0.052 eV/M`) on `host + 3` cells.

9. **P1-9 · Remaining post-results operational DOFs: LOO `w₈` recomputation, 2-batch averaging order, Stage-1 re-read, and fixed-S/Cl host bias** [`reproduced` / `read only`]
   - **Location:** `space_htcs_estimand_2026_12_22.json` `§1b:L34`, `§2-1:L75`, `§2-2:L114`, `§2-4:L277–278`, `§8:L370`.
   - **Concrete failing case:** Card leaves unspecified: (a) whether LOO holds `w₈` fixed and drops by element vs cell; (b) for 2-site controls, `min(mean_Li, mean_P)` vs `mean(min_b1, min_b2)` and single-batch G2 failure; (c) whether Stage-1 partial hits re-read S-only or all 3 anion routes; (d) `comp1_V0_k444.cif` has 0% S/Cl disorder (`24/24` Li sites are `(2 PS4-S, 1 free-S, 1 Cl)`, `24/28` voids contain Cl), biasing soft chalcophiles vs hard ions.
   - **Smallest fix:** Pin LOO (`drop by element, fixed w₈`), batch averaging (`min(mean_Li, mean_P)`; fail cell if either batch fails G2), S-only Stage-1 re-read, and add 1 inverted 50% S/Cl host diagnostic for `Ag1, Si4, Y3` in Stage 2.

10. **P1-10 · `§5a`/`§5b`/`§6`/`§9` overclaims & missing guardrails** [`read only` / `reproduced`]
    - **Location:** `space_htcs_estimand_2026_12_22.json` `§5a:L321–324`, `§5b:L326–334`, `§6:L341–348`, `§9:L378–382`.
    - **Concrete failing case:** `§5a:L321` cites `0.009` without IID/block-correlation/2-term-confounder caveats; `§5a:L322` hardcodes `76 개` (wrong if Stage 3 hits 60 GPU-h cap) and omits model-scope qualifiers (`x=0.25`, M-only, H2 ordered S/Cl, MP phases, pre-DFT UMA); `§5b` omits bans on site-preference claims, equating `애매`/`안 돌림` with insoluble, and citing `W6` as experimental; `§9:L382` Stage-4 DFT falsification (`Ag, Si < Y`) contains **zero same-`q` pairs**.
    - **Smallest fix:** Add the exact qualifiers and bans above, replace `76 개` with `계산을 마친 N 개 (≤ 76)`, add `G1/G3/G5/G6` close conditions and invalidation rules for timing-run/Tier-1 edits and mixed `turbo`/default runs, and add at least one same-`q` pair (`Mg < Zn` or `Al < Y`) to Stage-4 DFT controls.

---

### P2 — Precision, Wording & Minor Code Polish (6 Items)

1. **P2-1 · `§5a:L323` causal phrasing & adjusted $R^2$ (`read only` / `reproduced`)**: `§5a:L323` says `"조성 꼴로 정해진다"`, contradicting `htcs_designs.py:26` (`"원인을 증명하지 않는다"`). Note `28/45` shapes are singletons (`adjusted R² = 92.8% / 88.8%` vs unadjusted `96.3% / 94.3%`). Fix wording to descriptive variance-explained.
2. **P2-2 · 20-property element-table check absent from repo (`reproduced`)**: `§2-3:L221` cites a 20-property `pymatgen-core 2026.12.15` test not committed under `tools/`. Add it as a reproducible `htcs_designs.py` subcommand.
3. **P2-3 · Prose vs `machine` minor omissions (`reproduced`)**: `§2:L54` omits `P6 = 0.45`, `P7 = 0.65` from prose; `machine.counts` omits `상태별` and `산화수별`; `htcs_designs.py:760` `차례_뜻` omits that `in_91` `Cr6/Mo6/W6` route to `order_group = 3`; `§2-2:L113` host has `46` starts, not `40`.
4. **P2-4 · `≤40`-config padding vs `G1`/`w₈` wording (`reproduced`)**: `§2-2:L110` pads `≤40`-config cells (`Ag1, Mg2, Zn2, Si4-P, Sb5, Ta5`) up to 40 with random 1-Li moves, yet `§2-4:L277` / `G1:L300` exclude them from `w₈` as "exact". Either make padding deterministic or include them in G1 repeatability reporting.
5. **P2-5 · Latent `must_pairs()` bug & weak quote check (`reproduced`)**: `htcs_designs.py:438–439` omits `짝 시험만` from `heavy_pairs` (would silently miss anti-Z pairs if a heavy ion like `Sn4` were added as `짝 시험만`); `L465` accepts formula-only quotes (`Al3, Ca2, Ge4, W6`).
6. **P2-6 · Stage-1 fractional O/N stoichiometries (`reproduced`)**: `§2-1:L76` (`q/2` O, `q/3` N+Li) yields fractional atom counts for odd `q` / `q % 3 != 0`; fine for pymatgen `Composition`, should be flagged so integer-cell tools do not choke. Also add `§5c` bans on plotting mixed-host `x_max` vs `⑧` and cross-`q` `⑧` in one ranked column.

---

## Short Answers to Q1–Q13 (Verdict · Severity · Smallest Change)

- **Q1 (definition): `change` · `P0`** — On the `{Li3PS4, Li2S, LiCl, M2Sq}` facet at 0 K, the host-subtracted formula cancels bulk host metastability cleanly (zero fake `0.52 eV` P-site jump), **but** it is undefined/biased on 4 counts: (i) 104-atom G5 host term not scaled by $N_{\mathrm{fu}}/4$ (`+2.076 eV` error, P0-3), (ii) 52-atom 4-Cl starvation wall capping $\text{Li}_3M\text{Cl}_6$/$\text{Li}_2M\text{Cl}_6$/$M\text{Cl}_{5,6}$ at `4/6` (P0-5), (iii) two-site `q=3,4` column combination & single-site G2-failure fallback unspecified (P0-4), and (iv) fixed 0%-disordered `Imm2` S/Cl host + missing `S–S`/`P–P` redox gates in G2 (P1-4, P1-9). *Fix:* Scale host term by $N_{\mathrm{fu}}/4$, pad LP for dilute limit when `LiCl = 0`, specify per-column `min` + G2 fallback, add `S–S`/`P–P` gates, and run 1 inverted-S/Cl diagnostic on `Ag1/Si4/Y3`.
- **Q2 (labels): `change` · `P0`** — Only `1/12` G4 control (`Ag1`) is pure M-only in `Li6PS5Cl`; **`W6` (`lee2024`) has zero experiment (`"실제 합성 보고는 없다"`)** yet sits under experimental labels (P0-7); `Al3` (5/6 of G4(b)) is an unverified secondary Br-host quote; `Mg2` is `x=0.10` in `Li6PS5Cl`, `Zn2` precipitates `LiCl` without Rietveld, `Nd3` (`Cl=1.7`) exceeds Cl solubility, `Sb5` is `0.028 + Sn + I`, and `Ge4`'s exclusion cites DFT disagreement (P1-6). Of the 6 candidate papers (0 currently digested in `litdb`), **Kang 2023 (`Sn4+`)** and **Toan 2024 (6 dopants, single `Li6PS5Cl` route)** matter MOST — upgrade both to `꼭: true` alongside Zhang 2020 and Adeli 2021 (and look for a `q=4` insoluble or `q=5` soluble control). *Fix:* Relabel/remove `W6`, upgrade Kang 2023 & Toan 2024 to `꼭: true`, and pre-register objective label inclusion rules before reading them.
- **Q3 (test strength): `change` · `P0`** — IID `1501/166320 = 0.00902` is exact, **but** simultaneously too lenient against correlated/structured nulls (8 chem blocks `41/1440 = 0.0285` [`3.15×`], 7 blocks `73/1260 = 0.0579` [`6.42×`], favorable charge order + noise `1/12 = 0.0833` [`9.23×`]) AND too strict/brittle in power due to (a) `Al3`'s 5-pair single-point-of-failure (`P(Al<5 | rest) = 0.295`, only `3.4×` rejection) and (b) frozen-host `⑧₈₂₃` crushing ideal-model dual-column power from `99.8%` → `66.3%` (`48.0%` → `3.5%` under close `Mg–Zn`) (P0-1, P0-2). *Fix:* Add verified `Sn4+` + `Ca2+` (`5` good vs `8` poor = `40` pairs): `U ≤ 4/40`, 2 `q=2` pairs + 7 anti-Z pairs gives exact `p_IID = 3574/675675 = 0.00529` **without** needing the fragile `Al3` 5/5 bottleneck (`73123/27518400 = 0.00266` at `U ≤ 5` with verified `Al3`); enforce cross-`q` G4(a)/(c) on `⑧₀` (and corrected disordered-host `⑧₈₂₃` as sensitivity).
- **Q4 (wrong reasons to pass): `change` · `P0`** — Yes: in 87 1D descriptors (174 tests), both `thermal_conductivity` and `thermal_diffusivity` pass `U = 0/24, 6/6, 3/3`; far worse, the trivial 2-term confounder **`E₀ = A·|q − q_site| + B·Z`** (`B/A ∈ [0.017, 0.058]`) passes **BOTH `⑧₀` and `⑧₈₂₃` with `U = 0/24, 6/6, 3/3` and passes G6**, grading `K1, Rb1 (1.52 Å!), V5, Nb5` soluble and `Ca2, Ge4, Sn4, Sr2, Ba2` insoluble (P0-2). *Fix:* Adding `Sn4+` (`q=4, Z=50, k=66.8`) to `good` provably eliminates all three (`thermal_conductivity`, `thermal_diffusivity`, and every `|q − q_site| + c·Z` with `c ≥ 0`).
- **Q5 (two columns): `ill-posed` · `P0`** — Requiring agreement between `⑧₀` and the current frozen-host `⑧₈₂₃` is physically ill-posed and heavily biases against `q=1` (`0.29 eV`) and `q=5` (`0.16 eV`) vs `q=3` (`0.78 eV`) and `q=4 Li` (`0.93 eV`, `0.77 eV` spread). In superionic 823 K `Li6PS5Cl`, host Li is already disordered over 48–52 sites, making true $\Delta(TS_{\text{mix}})$ `0.13–0.29 eV` with **opposite cross-$q$ sign** (`Li3 − Li1 = +0.039 eV` vs card `-0.482 eV`), refuting `§2:L54` (P0-1). *Fix:* Replace `mix_ts` with host-subtracted 48/52-site disordered-Li $\Delta(TS_{\text{mix}})$ (spread `0.15–0.17 eV`) and use `⑧₀` as primary for cross-`q` G4/grades with corrected `⑧₈₂₃` as sensitivity.
- **Q6 (search & G1): `change` · `P0`** — Not fair (`100%` coverage on `P5/Li1/P4/Li2` vs `10.4%` `Li3` and `1.5%` `Li4`), `G1(b)` median over 13 mixed cells hides up to 6 bad controls (and only tests 1 `Li4` cell, `Si4@Li`), and `Li4` suffers a `91.4%` false-pass trap (`+0.39 eV` overshoot with `median|d₁₂| = 0.005 eV`) (P0-6). *Fix:* Add `max(|d₁₂|) ≤ 0.25 eV` (or `≥ 11/13 ≤ 0.15 eV`), include `≥ 2–3` `Li4` cells in G1, use Ewald-ranked pre-screening for `Li4`/`Li3` (top-20 Ewald + 20 stratified), and freeze all 6 unpinned search/anneal/G5 parameters (`ALL ≤ 4.5 Å`, `sha256` seed, `fs⁻¹` friction, pre-anneal G2 order, quench frame, `2×1×1` supercell).
- **Q7 (reference phases): `change` · `P0`** — UMA cross-chemistry errors (`18.8%` binary polymorph flips, `0.171 eV/Nd` site error) and missing MP ternaries (`26/58` elements have `≤ 2` S/Cl binaries; `Te` has `0`) exceed `w₈ = 0.10 eV` (P1-8); critically, `shell_lp` will hang on $\binom{N}{5} > 10^8\text{–}10^9$ combinations and `select_shell` fails to exclude `Li6PS5Cl`/argyrodites while pulling 21 `S` polymorphs and 191-site cells (P0-5). *Fix:* Switch `shell_lp` to `scipy.optimize.linprog(method='highs')`, exclude `Li6PS5Cl`/doped argyrodites from `E_LP`, cap `max_sites = 100` & `max_per_formula = 3`, fail-closed on unconverged `E_hull ≤ 0.05` phases, and add a cheap pre-Stage-2 check: `shell-fetch` dry-run + `n_M_ternary_quaternary_phases` `thin_hull_risk` flag + `≤ 0.5 meV/atom` `turbo` test.
- **Q8 (Stage 1): `change` (or drop as filter) · `P1`** — Nearly empty (`1–3` of 48 `shortlist_ok` dopants, all noble metals already excluded at Stage 0) and physically incoherent (`host | Li0.5NiO2` already precipitates `62.5%` metallic `Ni`, `6.6×` more metal than `Ag/Cu`; omits `M == Ni` exemption; `x*` and `M–P` phosphide status unspecified) (P1-2). *Fix:* Demote Stage 1 to a record-only interfacial-product ledger (or combine with Li-anode metal/alloy formation where 10 elements actually trigger), import `M == Ni` exemption, and specify `x*` and anion set `{O,S,N,F,Cl,Br,I,P}`.
- **Q9 (grades & picks): `change` · `P0`** — Regions cannot overlap under `U ∈ {1,2,3}`, **but** `U = 3` (`1` bad insoluble `< all 3 solubles`) collapses `sol_cut = T_insol − w₈` below all 3 soluble controls (`0/3` graded soluble), and LOO on 3 solubles + `T·S(823 K)` kills `63.9%` (`q=1`) and `77.9%` (`q=5`) of genuinely soluble candidates (P0-8, P1-5). Worse, `§2-5:L283` forgets to exclude **`Al3`** from picks (P0-8), a single `q=3` lanthanide tie `>8` cancels all other groups (P1-5), `q=5`/`q=1` are degenerate while `q=4` is starved, and 5 multi-`q` elements lack deduplication (P1-3). *Fix:* Exclude all G4 controls (including `Al3`), make LOO a flag (or grow `n_good ≥ 5`), use 2nd-lowest insoluble for `T_insol`, cap ties per `q`-group, deduplicate by element, and allow empty-slot reallocation or drop rigid `q=5` quota.
- **Q10 (closed work): `change` · `P1`** — Core HTCS design does **not** reopen Bundle 2, 3C, K1, 10-14, or S6 (`⑧` is genuinely new; `shape` stats reproduce cleanly, with adjusted $R^2 = 92.8\%/88.8\%$). **Two leaks to fix (P1-1):** remove `§2-5:L284` (appending S/Cl-only `⑧` grades next to Bundle 2's closed O-codoped Top-10, conflicting with `§5c:L338` and Bundle 2 `5_재개_조건 ①`), and fix `G6:L311` wording + qualify `results_seen` (`L13`) for Stage-1 overlap.
- **Q11 (freedom after results): `change` · `P0`** — 11 open DOFs identified (P0-3, P0-4, P0-6, P0-9, P0-10, P0-11, P1-7, P1-9): Stage-4 timing contradiction (`L102` vs `L370/L379`), two-site column coupling, `host + Ag` timing-run leak, `G1`/`G5`/budget `"ask user"` hatches, `G5` `Imm2` supercell/sites, `4.5 Å` `ALL` vs `ANY`, anneal/friction/G2/seed details, LOO `w₈` & 2-batch rules, competing-phase convergence & `turbo` threshold, Stage-1 phosphide/re-read & Tier-1 report, and incomplete `machine` + `check()` holes. *Fix:* Close all 11 explicitly in the revised card and `machine` block before any UMA execution.
- **Q12 (statements): `change` · `P1`** — `§5a:L321` overclaims `p = 0.009` without IID/correlation/2-term-confounder caveats; `§5a:L322` hardcodes `76 개` and drops model-scope qualifiers; `§5a:L323` uses causal `정해진다`; `§5b` misses bans on site-preference claims, equating `애매`/`안 돌림` with insoluble, and citing `W6` as experimental; `§6`/`§9` miss invalidation/close rules for `G1/G3/G5/G6`, timing-run edits, mixed `turbo`, and a same-`q` Stage-4 DFT control (P1-10, P2-1). *Fix:* Apply the exact wording patches in P1-10 and P2-1.
- **Q13 (anything else): `change` · `P0`** — Four cross-cutting items outside Q1–Q12: (i) `comp1_V0_k444.cif` is polar orthorhombic `Imm2`, breaking `G5` supercell symmetry & `htcs_designs.py:320` (P0-3); (ii) `shell_lp` $\binom{N}{5}$ hang & `select_shell` self-inclusion/budget blowup (P0-5, P1-8); (iii) 13 open-4f lanthanides, `+U` `V5`, and toxic `Te4` in `shortlist_ok` (P1-3); (iv) `htcs_designs.py check()` silent holes & missing `machine.pins` (P1-7). *Fix:* Close via P0-3, P0-5, P1-3, P1-7, P1-8 before ratification.

---

## 부록 — 사용자가 붙여 넣은 agy 창 요약

NO-GO — `cd0a03148`의 사전등록 카드(`db/properties/space_htcs_estimand_2026_12_22.json`)는 현 상태 그대로 비준하지 않고, 아래 P0 11건(및 핵심 P1)을 수정한 뒤 재비준해야 합니다.
격리된 읽기 전용 체크아웃(`cd0a03148`)에서 `htcs_designs.py --selftest`(95/95), `check`, `shape`, `geometry`, `build` 바이트 일치, 및 G4 IID 조합 확률(`1501/166320`)을 모두 독립 재현했습니다(UMA·DFT·작업 제출·MP API·저장소 수정·타 리뷰어 회신 열람 0건).
인계 산출물 (검증 완료)

* 전문 Markdown 회신: agy_GW_reply_space_htcs_card_2026_12_22.md (`40,669 B`, `sha256=0820d0e0e9ab3b00c9b975234fb3ec2bf3df6e4ad53cf362a34b528e06de5ca1`)
* 증거 번들 ZIP (`44`개 항목 · `testzip=None` · `sha256sum -c --strict` 통과): agy_GW_evidence_2026_12_22.zip (`156,773 B`, `sha256=af749d2316b3ede6ab8f7166e6f74ba61bd1b31385d23df00ac46cb6bc405060`)

발견 사항 (P0–P2 · 기준 커밋 `cd0a03148`)
P0 — 판정량·시험 미정의 또는 사후 조정 자유도 (11건)

1. P0-1 · 동결 호스트 `mix_ts` (`⑧₈₂₃`)가 `+0.31`–`+0.70 eV/M`의 허구 엔트로피를 만들어 교차 산화수 부호를 뒤집고 G4 검정력을 붕괴시킴 [`reproduced`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2:L54`, `§2-4:L271`, `§3:L293`, `machine.TS_eV_per_M:L596–606`; `tools/space/htcs_designs.py:28,132–146`.
   * 구체 사례: `mix_ts`는 823 K 호스트 Li를 완전 동결($S_{\mathrm{host}}(\mathrm{Li}) = 0$)로 두고 빈자리/침입형 혼합을 계산해 `Li1: 0.295` ~ `Li4: 0.926`, `P5: 0.160 eV/M`(폭 `0.767 eV` = 7.7×`w₈`)을 부여합니다. 반면 823 K 초이온 `Li6PS5Cl`의 52-자리(24+28) 무질서 Li 부격자에서 호스트를 뺀 $\Delta(TS) = T(S_{\mathrm{doped}} - S_{\mathrm{host}})$는 `Li1: +0.295, Li2: +0.278, Li3: +0.256, Li4: +0.227, P3: +0.170, P4: +0.168, P5: +0.160, P6: +0.146, P7: +0.127 eV/M`(전체 폭 `0.168 eV`, 48-자리 `0.147 eV`)입니다. `Li3 − Li1` 이동이 카드 `-0.482 eV` vs 무질서 호스트 `+0.039 eV`로 부호가 반대여서 `§2:L54`("실제 섞임은 두 끝 사이")가 성립하지 않습니다. G4(c)에서 `Ag1`에 `+0.292`–`+0.482 eV` 페널티가 걸려, 이상 모델(`good=0, poor=+0.50, σ=0.10 eV`)조차 두 열 동시 통과 검정력이 99.8% → 66.3%(`Mg–Zn` 간격 `0.05 eV` 시 48.0% → 3.5%)로 급락합니다.
   * 최소 수정: `mix_ts`를 호스트 차감 48/52-자리 무질서 Li 식으로 교체하고, 교차 산화수 G4(a)/(c)는 `⑧₀` 기준(교정된 `⑧₈₂₃`는 민감도 확인)으로 둡니다.
2. P0-2 · 단순 2변수 교란자 `E₀ = A·|q − q_site| + B·Z`가 `⑧₀`·`⑧₈₂₃` 두 열 모두에서 `U = 0/24`로 G4·G6 통과 + 상관 귀무확률 `3.2–9.2×` 팽창 [`reproduced`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2-3:L221`, `§4 G4:L303–308`, `§5a:L321`, `machine.G4`.
   * 구체 사례: `(b)`와 `(c)`가 각각 막으려던 두 변수를 합친 `E₀ = 1.5·|q − q_site| + 0.05·Z` (`B/A ∈ [0.0170, 0.0580]`)가 `⑧₀`·`⑧₈₂₃` 양쪽 모두에서 `U = 0/24`, `(b) = 6/6`, `(c) = 3/3`으로 G4와 G6를 통과하면서, 거대 알칼리 `K1`, `Rb1`(`1.52 Å`), `V5`, `Nb5`를 `녹는 쪽`, `Ca2`, `Ge4`, `Sn4`, `Sr2`, `Ba2`, `Ti4`, `Zr4`, `Hf4`를 `안 녹는 쪽`으로 분류합니다. 87개 1D 물성(174방향) 검사에서도 `thermal_conductivity` 외에 `thermal_diffusivity`가 `U = 0/24, 6/6, 3/3` 통과했습니다. 화학족 상관 귀무확률은 8블록(`RE3, G13, Q5`) `41/1440 = 0.0285`(`3.15×`), 7블록 `73/1260 = 0.0579`(`6.42×`), 유리한 산화수 순서+소잡음 `1/12 = 0.0833`(`9.23×`)입니다.
   * 최소 수정: Kang 2023 (`Sn4+`, `q=4, Z=50, k=66.8`)과 Toan 2024 (단일 공정 `Li6PS5Cl` 6도펀트)를 `꼭: true`로 격상합니다. `Sn4+`를 `good`에 추가하면 `thermal_conductivity`, `thermal_diffusivity`, 그리고 모든 `|q − q_site| + c·Z` (`c ≥ 0`)를 수학적으로 0개로 제거함을 증명했습니다(`Sn4+`+`Ca2+` 조합 시 `Al3` 없이도 `p_IID = 3574/675675 = 0.00529`).
3. P0-3 · `G5` 104원자 초격자 미정의(`Imm2` 극성 `x`축 비대칭), 호스트 항 `N_fu/4` 미스케일(`+2.076 eV` 오차), 셀 수 불일치(`3` vs `5`), `htcs_designs.py` 비정육면체 중단 [`reproduced`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§1b:L34–35`, `§2:L52`, `§2-1:L89`, `§4 G5:L310`, `§8:L364`; `tools/space/htcs_designs.py:320–321`; `db/structures/comp1_V0_k444.cif`.
   * 구체 사례: `comp1_V0_k444.cif`는 정육면체 대칭이 아니라 극성 사방정 `Imm2` (IT #44)(Cl `-0.786 Å`, free-S `-0.396 Å` along `x`)이므로 `2×1×1`(연산 32개, PG 차수 4, 극성 간격 `20.11 Å`)과 `1×2×1`/`1×1×2`(연산 16개, PG 차수 2, `10.055 Å`)가 대칭적으로 비동등합니다. 카드는 초격자 행렬·`Si4`/`Y3`의 `Li`/`P` 자리(`Ag1+Si4×2+Y3×2 = 5`셀 vs 예산 `3`셀)·104원자 탐색법(`Si4@Li` 약 `48,645` 궤도, 40배치=`0.08%`)을 모두 미정의로 두었고, `§2:L52` 호스트 항을 `N_fu/4`로 스케일하지 않아 104원자에서 `+2.076 eV` 오차가 나며 `htcs_designs.py:320`은 비정육면체 셀을 거부합니다.
   * 최소 수정: 호스트 항에 `N_fu/4` 스케일(104원자 호스트 이완) 명시, `2×1×1`(또는 `2×2×2`)·대상 셀(3자리 고정 또는 5셀 전체)·104원자 탐색 규약 및 예산을 사전 고정합니다.
4. P0-4 · 두 자리(`q=3, 4`)의 두 열 결합 규칙 및 한쪽 자리 G2 실패 시 처리 미정의 [`reproduced` / `read only`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2:L54`, `§2-1:L93`, `§2-4:L271`, `§4 G2:L301`.
   * 구체 사례: `q=4`에서 `T·S(Li4) − T·S(P4) = +0.461 eV`라 `⑧₀`와 `⑧₈₂₃` 사이 자리 전환이 일어날 수 있는데, 각 열 독립 `min`인지 0 K 승자 고정인지, 한 자리만 G2 탈락할 때 생존 자리를 쓰는지 `미판정`인지 규정이 없습니다.
   * 최소 수정: 각 열 독립 `min` + `site_switch` 표지(P0-1 수정 후 `Li4 − P4 = 0.060 eV`), 한쪽 자리만 G2 실패 시 통과 자리 사용 + `other_site_G2_fail` 표지를 명시합니다.
5. P0-5 · 52원자 `4 Cl` 부족 벽(`Li3MCl6`·`Li2MCl6`·`MCl5,6` 제한) + `dissolution_energy.py` `shell_lp` 조합 폭주($\binom{N}{5} > 10^8\text{–}10^9$) + `E_LP` 아지로다이트 자기포함 [`reproduced`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2:L51`, `§2-1:L97`, `§4 G3:L302`, `§8:L365`; `tools/cascade/dissolution_energy.py:106–108,211,287`.
   * 구체 사례: (a) 52원자 셀엔 Cl이 4개뿐이라 `Cl/M > 4`인 `Li3MCl6`(29종), `Li2MCl6`(17종), `MCl5/6`(8종)이 `4/6 = 0.667`로 잘려 `E_LP`가 인위적으로 올라갑니다(104원자 G5·희석 한계와 불일치). (b) `shell_lp` (`L287`)의 5원소 전수 조합은 기존 3원소 하한만으로도 `Y` `3.9×10⁷`, `Ag` `1.2×10⁸`, `Sb` `3.1×10⁸`, 5원소 전체 ~`7.8×10⁹`회 5×5 풀이에 달해 중단됩니다. (c) `select_shell`이 `Li6PS5Cl` 및 동구조 도핑 아지로다이트를 제외하지 않고, 21개 `S` 다형·`Cl2`·160원자 `SCl4`·191원자 `Zr64S127`까지 끌어와 실제 상 수는 `3,000–6,000+`(`12–22 GPU-h`, 카드 `~1,500`/`2–4 GPU-h`의 수 배)로 팽창합니다.
   * 최소 수정: `scipy.optimize.linprog(method='highs')` + 조성별 최저에너지 축약으로 교체, `Li6PS5Cl`/동구조 아지로다이트 `E_LP` 제외, `LiCl = 0`일 때 `+k(Li3PS4+Li2S+LiCl)` 희석 LP 보정(추가 UMA 0건), `max_sites=100`·`max_per_formula=3` 상한 설정.
6. P0-6 · `G1(b)` 13셀 중앙값이 최대 6건(`46%`) 실패를 은폐하고 `Li4` 1셀만 검사하며 `91.4%` 거짓 통과 함정 존재 + 핵심 탐색·어닐 변수 미고정 [`reproduced`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2-2:L110–115`, `§2-4:L277`, `§4 G1/G2:L300–301`, `machine.thresholds:L650`.
   * 구체 사례: 탐색 피복률이 `P5/Li1/P4/Li2` `100%` vs `Li3` `10.4%`, `Li4` `1.50%`(40/2672)로 극심하게 불균형합니다. 13셀(`6 P3 + 6 Li3 + 1 Li4`)의 중앙값은 `Si4@Li` + `Li3` 5셀이 `> 1 eV` 어긋나도 통과하며, 좁은 바닥($m=3$, 벌크 `+0.40 eV`, 1만 회 MC)에서 `Li4`는 평균 `+0.390 eV` 과대추정하면서도 `median|d₁₂| = 0.005 eV`로 `91.4%` 거짓 통과(`Li3`: `+0.296 eV`, `51.3%`)합니다. 또한 `4.5 Å` 기준이 `"ALL"` vs `"ANY"`에 따라 `Li4`에서 23배(`87` vs `1,986`) 달라지고, `Langevin friction 0.02` 단위(`10×` 차이), `<40` 패딩 규칙(`P5` `174`개 중 선택), 어닐 전 G2 적용 순서, 급랭 프레임, `sha256` 시드 식이 미고정입니다.
   * 최소 수정: `median ≤ 0.10 eV`에 `max ≤ 0.25 eV`(또는 `≥ 11/13 ≤ 0.15 eV`)와 `Li4` 2–3셀 추가, `Li4`/`Li3`에 Ewald 사전선별(하위 20 + 층화 20) 도입, 위 6개 변수를 `machine`과 실행 도구에 고정합니다.
7. P0-7 · `W6` (`lee2024`)는 실험 0건(순수 계산)인데 `실험 · 결과 전 봉인`에 기재 + `Al3` 5짝 미검증 2차 인용 병목 [`reproduced`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2-3:L117,L182–190,L211–215`; `litdb/papers/lee2024_*.md:L3,L119,L362`; `litdb/papers/he2023_*.md:L3,L9,L13`.
   * 구체 사례: `lee2024` 다이제스트 `L362`에 `"실제 합성 보고는 없다"`(순수 MTP/DFT)로 명시돼 있습니다. 12개 G4 대조 중 `Li6PS5Cl` M-단독은 `Ag1` 1건뿐이며, `G4(b)` 6짝 중 5짝이 `he2023`의 Br-호스트 2차 인용(`Al3`, `muy2025` DFT는 불리 판정)에 매달려 있습니다.
   * 최소 수정: `W6`를 실험 대조에서 제외(`계산 전용`), 2단 전 Zhang 2020·Adeli 2021·Kang 2023·Toan 2024를 사전등록 포함 규칙 아래 원문 검증합니다.
8. P0-8 · `§2-5:L283` 후보 제외 목록에서 `Al3` 누락 + 3녹음 LOO·`T·S` 조합이 진짜 녹는 `q=1`/`q=5` 후보의 64–78%를 제거 [`reproduced`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2-4:L278`, `§2-5:L283`.
   * 구체 사례: (a) `L283`은 `"Ag · Mg · Si"`만 제외해 G4(b) 보정 대조인 `Al3`(`shortlist_ok=True`)가 `q=3` 후보를 차지할 수 있습니다. (b) 녹음 대조가 3개뿐이라 `max(sol)`을 빼는 LOO가 실질 기준을 양쪽 열 `median(sol)`로 낮추고, `T·S(823 K)`가 `Ag1`을 `max(sol)`로 밀어 올리면서 `5.3σ` 분리 조건(20만 회 MC)에서도 `q=1` 녹는 후보의 `63.9%`, `q=5`의 `77.9%`가 LOO로 탈락합니다(예: `Nb5`가 `⑧₀ = -0.15 eV`로 `Ag1`보다 `0.15 eV` 유리해도 LOO 금지).
   * 최소 수정: 모든 G4 대조(`Al3` 및 승격 대조 포함)를 후보에서 제외하고, `n_good ≥ 4–5` 확보·`mix_ts` 교정 후 LOO를 자동 금지 대신 경고 표지(또는 `T_insol` 전용)로 바꿉니다.
9. P0-9 · 4단 개정 시점의 문서 내부 직접 모순 (`L102` vs `L370`/`L379`) [`read only`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2-1:L102` vs `§8:L370`, `§9:L379`.
   * 구체 사례: `L102`는 `"3 단 결과를 보기 전에 개정"`을 요구하지만 `L370`("등급·후보 → 4 단 개정")과 `L379`는 3단 종료 후로 배치했습니다.
   * 최소 수정: 2단 G4 통과 직후·3단 착수 전으로 통일하고 `L370`의 사후 개정 문구를 삭제합니다.
10. P0-10 · 속도 시험(`호스트 · Ag`, `L367`)이 2단 개시·라벨 동결 전에 G4 대조값(`⑧(Ag1)`)을 먼저 노출 [`read only`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§2-3:L228`, `§6:L342`, `§8:L367–370`.
   * 최소 수정: 속도 시험은 `호스트 + 비대조 더미 셀`(에너지 출력 없이 벽시계/걸음만 기록)로 제한하고, 모든 라벨·카드·도구 동결 뒤에 첫 UMA를 실행합니다.
11. P0-11 · `G1`, `G5`, 상한 초과의 `"사용자에게 묻는다"` 출구가 2단 결과 확인 뒤 사후 조정을 허용 [`read only`]
   * 위치: `space_htcs_estimand_2026_12_22.json` `§4 G1:L300`, `§4 G5:L310`, `§8:L368`, `§9:L378`.
   * 최소 수정: `G1`, `G3`, `G5`, `G6`를 `§9`의 결정적 닫힘/보류 조건으로 편입(재시도는 새 결정 ID로만), 1차례 중간 보고(`L370`)를 읽기 전용으로 고정합니다.

P1 — 수정 없으면 결과가 오도되는 결함 (10건)

1. P1-1 · Q10 닫힌 작업 누수: `§2-5:L284`가 S/Cl 단독 `⑧` 등급을 닫힌 묶음 2(O-공도핑) 상위 10 표 옆에 병기 [`reproduced`] — 묶음 2 상위 10 중 비-Li 양이온 5종(`Ba, Sr, Na, Ca, Si`) 가운데 S/Cl 일치 설계는 `BaCl2` 1건뿐이며 `§5c:L338` 및 묶음 2 `5_재개_조건 ①`과 충돌. `§2-5:L284` 삭제(`in_91` 표지만 지도 내부에 유지), `G6:L311` 문구("축 ①을 이 카드 1단에서 뺀 잣대") 및 `L13` 수정.
2. P1-2 · 1단 `Li0.5NiO2` 거름의 물리적 자기모순(호스트 Ni `62.5%` 금속 석출), 실질 공백(`1–3/48`), `M == Ni` 예외·`M–P` 인화물 미정의 [`reproduced`] — `host.jsonl`에서 호스트 자체가 `0.5556 mol` Ni 금속을 내고(`designs_lno` 73/91), 글자 그대로면 `Ni2`(`50.4%`)가 오탐되며 `48` 후보 중 실탈락은 `Cu1`(+최대 `Bi3, Te4`)뿐(반면 Li 음극에선 10종 석출). 1단을 기록 전용으로 내리거나(또는 Li 음극과 병행), `M == Ni` 예외·`M⁰` vs `Ni–M` 분리·`x* = argmin`·음이온 집합(`P` 포함 여부)을 명시.
3. P1-3 · 48 후보 자격의 허점: 열린 4f 란타넘족 13건, `+U` `V5`, 독성 `Te4`, 다산화수 원소 중복 5건(`Ce, Eu, Ge, Sb, Sn`), `q=5`/`q=1` 퇴화 [`reproduced`] — 열린 4f(특히 `4f 산화수 여럿` 7종), `+U` `V5`, `Ce4`, `Te4`를 `shortlist_ok=False`(지도 유지)로 옮기고, `§2-5` 원소 중복 제거 및 퇴화한 `q=5`(새 원소 0건)·`q=1`(실질 `Na1`)의 고정 할당 완화.
4. P1-4 · 스핀·산화수 무관 UMA에서 `S²⁻ → S₂²⁻` 이합체화·`P–P` 환원이 G2를 통과 [`reproduced`] — `§4 G2:L301`에 `min d(S–S) ≥ 2.4 Å`, 정확한 `CN(P–S) = 4`, `min d(P–P) ≥ 2.6 Å` 추가.
5. P1-5 · `U ∈ {1,2,3}` 시 등급 사각지대 붕괴 + 전역 `>8` 동률 취소 버그 [`reproduced`] — `U=3` 시 `sol_cut = T_insol − w₈`가 녹음 대조 3개 전부 아래로 떨어져 `0/3` 녹음 판정; `q=3` 란타넘족 5종 동률이 타 `q` 단독 승자까지 전부 취소. `T_insol`에 둘째 낮은 값 사용(또는 `U`와 정합) 및 동률 상한을 `q` 묶음별로 적용.
6. P1-6 · 대조 라벨 경계·교란 결함 (`Mg2` `Li6PS5Cl` `x=0.10`, `Zn2` Rietveld 없음/`LiCl`, `Nd3` `Cl=1.7` 과포화, `Ge4` DFT 결과 기반 제외) [`reproduced`] — `Ge4` 제외 사유를 객관적 호스트/2차인용 기준으로 교체, `Nd3`/`Sb5` 약한 라벨 표지, 4편 원문 검증.
7. P1-7 · `htcs_designs.py check()` 검증 구멍 + `machine` 출처 핀·규칙 누락 [`reproduced`] — `thresholds`/`caps_gpu_h`/입력 SHA-256/본문-`machine` 불일치·필수 섹션 삭제가 `[]`로 통과, 중복 JSON 키 미차단. `machine.pins`(모든 SHA-256·MP 판·UMA 체크포인트)와 `grades/picks/G5/G6` 규칙을 추가하고 `check()` 강화.
8. P1-8 · UMA 교차 화학·다형 오차(`18.8%`, `0.171 eV/Nd`)·MP 피복 편차(`26/58` ≤2상, `Te` 0상) 및 미수렴 경쟁상/예산 초과 [`reproduced`] — `E_hull ≤ 0.05` 경쟁상 미수렴 시 `M`을 `계산실패` 처리(은폐 금지), `n_M_ternary_quaternary_phases == 0` 시 `thin_hull_risk` 표지, `shell-fetch` 사전 계수 후 예산(`30/60` 초과 상태) 재산정, `turbo` 검증을 `≤ 0.5 meV/atom`으로 강화.
9. P1-9 · 잔여 운영 자유도(LOO `w₈` 고정·원소/셀 단위, 2묶음 평균 순서, 1단 재판독, 0% S/Cl 질서 편향) [`reproduced`/`read only`] — LOO `원소 단위·w₈ 고정`, `min(mean_Li, mean_P)`(한 묶음 G2 실패 시 탈락), 1단 S-길 재판독 고정 + 2단에 50% 반전 S/Cl 진단 3셀(`Ag1, Si4, Y3`) 추가.
10. P1-10 · `§5a`/`§5b`/`§6`/`§9` 과장·누락 방어선 [`read only`/`reproduced`] — `§5a:L321`에 IID·상관·2변수 교란 단서 명시, `L322` `76 개` → `계산 완료 N 개 (≤76)` + 모델 범위 명시, `§5b`에 자리 선호 주장·`애매=안 녹음`·`W6` 실험 인용 금지 추가, `§6`에 속도 시험·1차례 중간 보고 후 변경 및 `turbo` 혼용 무효 추가, `§9:L382` 4단 DFT 반증에 동일 산화수 짝(`Mg<Zn` 또는 `Al<Y`) 1개 이상 추가.

P2 — 정밀도·문구·도구 정비 (6건)

1. P2-1 (`§5a:L323`, `reproduced`): `"조성 꼴로 정해진다"`(인과 표현, `htcs_designs.py:26`과 충돌) → 기술 통계 문구로 수정(단독 꼴 `28/45` 보정 시 조정 $R^2$ = `92.8%`/`88.8%`).
2. P2-2 (`§2-3:L221`, `reproduced`): 본문에 인용된 20개 원소표 물성 검증 스크립트가 저장소에 없음 → `htcs_designs.py` 하위 명령으로 커밋.
3. P2-3 (`§2:L54`, `§2-2:L113`, `htcs_designs.py:760`, `reproduced`): 본문 `T·S`에 `P6=0.45, P7=0.65` 누락, `machine.counts`에 `상태별`/`산화수별` 누락, `order_group=3`에 `in_91` `Cr6/Mo6/W6` 배정 미설명, 호스트 시작 배치 `46`(≠40).
4. P2-4 (`§2-2:L110`, `§2-4:L277`, `reproduced`): `≤40` 셀도 남는 칸을 무작위 1-Li 이동으로 채우면서 G1/`w₈`에서 제외한 모순 정리.
5. P2-5 (`htcs_designs.py:438–439,465`, `reproduced`): `heavy_pairs`에서 `짝 시험만` 누락(무거운 원소 추가 시 잠재 버그), `quote` 검사가 화학식 단독 문자열 통과.
6. P2-6 (`§2-1:L76`, `§5c:L335–340`, `reproduced`): 1단 O/N 길 분수 화학량(`q/2`, `q/3`) 명시 + `§5c`에 혼합 호스트 `x_max`와 `⑧` 병렬 플롯 및 교차 `q` 단일 순위 금지 추가.

Q1–Q13 짧은 답변 (판정 · 심각도 · 최소 수정)

* Q1 (정의): `change` · `P0` — 0 K `{Li3PS4, Li2S, LiCl, M2Sq}` 면에선 호스트 항이 정확히 상쇄되나, G5 104원자 `N_fu/4` 미스케일(`+2.076 eV`), 52원자 `4 Cl` 부족 벽, 2자리 결합/G2 실패 규칙 미정의, 0% S/Cl 질서·G2 산화환원 누락을 닫아야 합니다(P0-3, P0-4, P0-5, P1-4, P1-9).
* Q2 (라벨): `change` · `P0` — 12대조 중 `Li6PS5Cl` M-단독은 `Ag1`뿐이고 `W6`는 실험 0건(P0-7), `Al3`는 Br-호스트 2차 인용 5짝 병목, `Mg2/Zn2/Nd3/Sb5/Ge4`에 경계·교란·사유 결함 존재(P1-6). 6편 중 Kang 2023(`Sn4+`)과 Toan 2024(6도펀트 단일 공정 `Li6PS5Cl`)가 가장 중요하므로 Adeli 2021·Zhang 2020과 함께 `꼭: true`로 올리고 `W6`를 분리하세요.
* Q3 (시험 강도): `change` · `P0` — 상관 귀무(`0.0285`–`0.0833`)엔 느슨하고, `Al3` 5/5 병목과 동결 `⑧₈₂₃` 페널티(`99.8%→66.3%`, `48.0%→3.5%`)로 진양성 검정력은 과도하게 낮습니다(P0-1, P0-2). `Sn4+`+`Ca2+` 추가 후 `U ≤ 4/40` + 동일 `q` 2짝 + 역-Z 7짝(`Al3` 없이도 `p_IID = 3574/675675 = 0.00529`, 검증된 `Al3` 포함 `U ≤ 5` 시 `0.00266`) 및 `⑧₀` 기준 교차-`q` 판정으로 바꾸세요.
* Q4 (틀린 이유 통과): `change` · `P0` — 1D에선 `thermal_conductivity`와 `thermal_diffusivity`가 `U=0`, 2변수에선 `E₀ = A·|q − q_site| + B·Z`(`B/A ∈ [0.017, 0.058]`)가 `⑧₀`·`⑧₈₂₃` 양쪽 `U=0`으로 G4·G6 통과해 쓸모없는 지도(`K1, Rb1` 녹음 / `Ca2, Ge4, Sn4` 안 녹음)를 만듭니다(P0-2). `Sn4+` 추가로 셋 다 완전 차단됩니다.
* Q5 (두 열): `ill-posed` · `P0` — 동결 호스트 `⑧₈₂₃`는 `q=1/5`에 `-0.48`–`-0.77 eV` 허구 편향을 주며 52-자리 무질서 호스트와 부호가 반대라 `§2:L54` 전제가 깨집니다(P0-1). 호스트 차감 48/52-자리 무질서 Li `Δ(TS)`(`0.15–0.17 eV` 폭)로 교체하고 `⑧₀` 주축·교정 `⑧₈₂₃` 민감도로 두세요.
* Q6 (탐색 & G1): `change` · `P0` — `100%` vs `1.5%`(`Li4`) 피복 불균형, 13셀 중앙값 6건 은폐·`Li4` 1셀 한계, `Li4` `91.4%` 거짓 통과 함정, 6개 미고정 변수(P0-6). `max(|d₁₂|) ≤ 0.25 eV`·`Li4` 2–3셀 추가·Ewald 사전선별·전체 변수 동결이 필요합니다.
* Q7 (참조상): `change` · `P0` — UMA 다형(`18.8%`)·사이트(`0.171 eV/Nd`) 오차와 MP 피복 편차(`26/58` ≤2상)가 `w₈`를 넘고(P1-8), `shell_lp` $\binom{N}{5}$ 폭주 및 `select_shell` 아지로다이트 자기포함·예산 폭증이 재현됐습니다(P0-5). `highs` LP·아지로다이트 제외·`max_sites=100`·`shell-fetch` 사전 계수 + `thin_hull_risk` 표지를 추가하세요.
* Q8 (1단 거름): `change` (또는 거름 폐기) · `P1` — 호스트 자체가 Ni `62.5%` 금속 석출하고 `48` 후보 실탈락도 `1–3`건뿐이며 `M == Ni` 예외·`x*`·인화물 정의가 빠져 있습니다(P1-2). 기록 전용으로 내리거나 Li 음극 금속/합금 석출과 결합해 재정의하세요.
* Q9 (등급 & 후보): `change` · `P0` — 겹침은 없으나 `U=3` 시 녹음 경계가 대조 3개 아래로 붕괴하고, 3녹음 LOO+`T·S`가 `q=1/5` 후보의 64–78%를 제거하며, `Al3`가 `q=3` 후보로 누출되고 전역 `>8` 동률 취소가 타 `q` 승자를 지웁니다(P0-8, P1-3, P1-5). 모든 G4 대조 제외·`n_good ≥ 4–5`·LOO 표지화·2위 불용 경계·묶음별 동률 상한·원소 중복 제거로 고치세요.
* Q10 (닫힌 작업): `change` · `P1` — 핵심 설계는 묶음 2/3C/K1/10-14/S6를 재개하지 않으나, `§2-5:L284`(묶음 2 상위 10 옆 병기)가 사실상 우회 재거름이므로 삭제하고 `G6:L311`·`L13` 문구를 바로잡으세요(P1-1).
* Q11 (결과 후 자유도): `change` · `P0` — 총 11개 자유도 확인(4단 개정 시점 모순, 2자리 결합, `host+Ag` 속도 시험 누출, `G1/G5`/상한 출구, `G5` 초격자, `4.5 Å` ALL/ANY, 어닐/마찰/시드, LOO `w₈`/2묶음, 경쟁상 미수렴/`turbo`, 1단 인화물/1차례 중간 보고, `machine`/`check()` 누락)(P0-3–P0-11, P1-7–P1-9). 비준 전 카드·`machine`·도구에서 모두 닫으세요.
* Q12 (발언 규칙): `change` · `P1` — `§5a`의 `0.009` 무제한 표현·`76 개` 하드코딩·인과 문구, `§5b`의 자리 선호/`애매=안 녹음`/`W6` 금지 누락, `§6`/`§9`의 닫힘·무효·동일 `q` 4단 반증 누락을 보완하세요(P1-10, P2-1).
* Q13 (기타 P0/P1): `change` · `P0` — `comp1_V0_k444.cif`의 극성 사방정 `Imm2` 비대칭(P0-3), `shell_lp` 5원소 조합 폭주(P0-5), 48 후보의 열린 4f 13종·`+U` `V5`·독성 `Te4`(P1-3), `htcs_designs.py check()` 무음 검증 구멍과 `machine.pins` 누락(P1-7)을 비준 전 함께 닫아야 합니다.
