---
title: "agy (⚑보조) HC 회신 — Li₂S 양극 도핑 2 단계의 규칙 (623032829) — NO-GO · P0 다섯 (큰 셀의 배치 · 정전기 · 열쇠의 뜻 · R6 의 셀 · 동점 자르기) · P1 다섯 · P2 셋 · Q1–Q10"
date: 2026-12-30
updated: 2026-12-30
tags: [review, li2s-cathode, Li₂S 양극 도핑, dft, uma, prereg, agy, reply, letter]
letter: HC
track: li2s-cathode-doping
channel: agy
kind: reply
status: "수령 2026-12-30 10:23 (사용자가 붙여 넣음 · 증거 ZIP 15 파일 · SHA256SUMS 일치) · ⚑보조 (Codex 와 같은 무게로 확인됨 처리하지 않는다) · 우리 재현 → kb/reviews/claude_HC_repro_2026_12_30/ · 대조표 kb/reviews/claude_HC_reconcile_li2s_cathode_doping_stage2_2026_12_30.md · 계산 0 건"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_HC_prompt_li2s_cathode_doping_stage2_2026_12_30.md` · 증거 `kb/reviews/agy_HC_reply_evidence_2026_12_30/` (ZIP sha256 `f69d03a0aaced71a…`) · 우리 재현 `kb/reviews/claude_HC_repro_2026_12_30/README.md` · 대조표 `kb/reviews/claude_HC_reconcile_li2s_cathode_doping_stage2_2026_12_30.md`

> ⚑보조: agy 의 판정은 Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다. 아래는 증거 ZIP 의 회신 원문 그대로다 (영어).
> 원 논문의 PDF 가 아니라 우리 저장소의 digest 를 읽었다고 밝혔다. 고친 규칙은 사용자가 확인한 뒤에만 쓴다.

NO-GO — Do not start Stage 2 under `db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json` (or Changes A–C as written) before resolving the P0 cell-size, `4×4×4` `C*`/`E1_corr`, `R6`/code, and Test B defects.

> **Independent blind review (`agy`) · Baseline commit `623032829` (`623032829ba00c2586aed2ef34d26503ad0713bd`) · Branch `claude/friendly-meitner-lldvar`**
> - Verified all target files unchanged between `623032829` and branch HEAD `efb18994a`; verified `kgy_END_0/SHA256SUMS` (9/9) and `read/rank.json` hash parity; reproduced `checks.out` byte-for-byte from raw `kgy_END_0` (`reproduced`).
> - Blindness, safety & numbers compliance: zero unauthorized `kb/reviews/` access (read only the authorized `kb/reviews/claude_HC_repro_2026_12_30/`); zero UMA/DFT executed; zero jobs submitted; zero repository edits; **zero Stage-1 computed barriers or energies are written in this letter** (all referenced by `file -> field`; exact recomputed values are in `agy_HC_evidence_2026_12_30.zip` as permitted by §0).
> - Literature transparency: all 11 cited `litdb/papers/*.md` notes at `623032829` were read and audited programmatically (**repository reading notes, NOT original publisher PDFs**); external citations (Sun et al. 2016, Hakari 2015, Fujita 2022, Landgraf 2025, Matsuda 2024, Lidiard 1957) were verified via web search (**original PDF pages not inspected**).

---

## 1. Baseline & Integrity Verification (`623032829`, `reproduced`)

| File | Bytes | SHA-256 (first 16 hex) |
|---|---:|---|
| `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` | 54,731 | `5d3209d3351a581f` |
| `db/properties/li2s_cathode_doping_stage1_prereg_2026_12_28.json` | 15,834 | verified |
| `db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json` | 11,146 | `c62a42792e9de604` |
| `db/properties/li2s_cathode_doping_stage1_reading_2026_12_30.json` | 8,453 | `7978573d1e431655` |
| `db/raw/li2s_cathode_doping_stage1_2026_12_28/read/rank.json` | 54,552 | `c5775398f7ae7e31` |
| `tools/doping/li2s_stage1.py` / `tools/doping/li2s_stage2.py` | 75,844 / 111,623 | `3a75299e` / `d00492af` |
| `kgy_END_0/SHA256SUMS` (9 raw files, 34,511 records) | 9/9 match | `3251cf00a4e98822` |

---

## 2. Findings (P0–P2)

### P0 — Stage-2 Launch Blockers

#### P0-1 (`reproduced`) — `Zn/Al/Ga` stayed flat from `3×3×3` to `4×4×4` ONLY via an accidental 3rd-shell `V27` periodic-image cancellation; `Zn`'s `4×4×4` `C*` likely flips `V27 → V28` (never checked), and `Ga` exits Layer 2 (`> 1.0 eV`) in `4×4×4`
- **Location:** `tools/doping/li2s_stage1.py:L567-569, L635-638, L839-855`; `kgy_END_0/{configs,released,phases}.jsonl.gz`; `read/rank.json -> states.{Zn_8c,Al_8c,Ga_8c,Mg_8c,Cl_4a,Br_4a}`.
- **Concrete failing cases (`probe_q3_cellsize.out` Parts 1, 2, 5; `probe_q1_recompute.out §[4]`):**
  1. **Root cause of the `Mg/Cl/Br` vs `Zn/Al/Ga` split:** All three dopants that looked size-invariant (`Zn_8c: V27`, `Al_8c: V27.31`, `Ga_8c: V27.31`; `embed.beyond_second_shell = [27]`) contain the 3rd-shell collinear `M–S–V` vacancy `V27` (`d = 4.941 Å`). In `3×3×3` (`|a_i| = 12.10 Å`), `V27` has **3 next-nearest periodic images of `M` at `8.558 Å` — the exact same distance as the `8c` `"released"` site `V53` (`8.558 Å`, 6 images)** — jumping to `12.434 Å` in `4×4×4`. Therefore `C*` itself suffers a large `3×3×3 → 4×4×4` energy rise (`released.jsonl.gz -> cs:*@4.energy` vs `configs.jsonl.gz -> cfg:*:C*.energy` minus `37·host:Li2S`), accidentally cancelling the `released`-state rise in `E2`! Compact 1st-shell complexes (`Mg_8c: V28` at `2.853 Å`, `Cl/Br_4a: V00` at `2.470 Å`) already have next-nearest `M` images at `10.19–10.29 Å`, so `C*` barely moves and the full `released`-state shift appears in `−E2`. **Direct internal proof:** releasing the *1st-shell* vacancy of `Al_8c` or `Ga_8c` (`rel:Al_8c@3:31` vs `@4:69`, leaving `V27` fixed so its image error cancels) yields the *same* `3→4` binding jump as `Mg_8c` (`probe_q3_cellsize.out` Part 1). In `checks.out:L27`, ~70% of the `Mg − Zn` cell-size shift comes from `Zn`'s `V27` `C*` losing its `3 × 8.558 Å` image stabilization, not from `Mg`.
  2. **Unchecked `Zn_8c` `C*` flip in `4×4×4`:** In `3×3×3`, `Zn_8c`'s 1st-shell `V28` (`configs.jsonl.gz -> cfg:Zn_8c:*|V28`) sits closer to `V27` than `V27`'s own `3→4` periodic-image penalty (while 1st-shell `V28` in `Mg` barely changes). Because `li2s_stage1.py:L635-638` (`do_big`) embeds *only* the `3×3×3` `C*` (`V27`) into `4×4×4`, `cs:Zn_8c@4` is likely **metastable** relative to `V28` in `4×4×4` (which would restore `Zn`'s missing 1st-shell escape hop and tighten `−E2`); likewise `Al/Ga` `(1,1)` `V28.39` closes on `(1,3)` `V27.31` in `4×4×4`.
  3. **`Ga_8c` exits Layer 2 (`> 1.0 eV`) when `E1_corr` uses `4×4×4`:** `li2s_stage1.py:L567-569` (`e1_used`) promotes `E1_corr` to `4×4×4` *only* on `G3` stress (`|P| > 1.5 GPa`), even though `cs:*@4` was already computed for `G4`. Recomputing `E1_corr(4×4×4)` on `released.jsonl.gz -> cs:Ga_8c@4` (matching all four `E1_cell=4` states in `read/rank.json` to `6.5e-14 eV`) pushes `Ga_8c` **above the `1.0 eV` ceiling into Layer 3** (`probe_q1_recompute.out §[4]`), automatically dropping `Ga_8c` and moving `Br_4a` into Top 5 at `K = 5` without changing `K`.
- **Smallest fix:** Before Stage 2 (UMA-only, < 10 min), relax `V28` for `Zn_8c` and `V28.39` for `Al_8c`/`Ga_8c` in `4×4×4` UMA to verify the true `4×4×4` `C*`, and evaluate `E1_corr` consistently in `4×4×4` whenever `G4` promotes a dopant to `4×4×4`.

#### P0-2 (`reproduced`) — Exact 3D Ewald electrostatics shows DFT will shift ALL dopants (with `Al/Ga` shifting MORE than `Mg`), and `68–83%` of the `1/L` Coulomb binding error STILL remains in `4×4×4`
- **Location:** Card `§2 E2`, `§4 G4`; `stage2_prereg:L38`; Letter HC `§4.1`, `§5 B`.
- **Concrete failing case (`probe_q3_cellsize.out` Part 3):** Exact 3D periodic point-charge Ewald summation (`α`-invariance `2.8e-14 eV`, NaCl `α_M = 1.7475645946`, `Li₂S` static dielectric `ε_r = 10` per `panahianjand2017.md:L71,L105`, bracket `ε_r ∈ [6, 14]`):
  - **Theoretical DFT `3×3×3 → 4×4×4` Coulomb shift in `−E2` (`ε_r = 10`, `[14..6]` bracket):** `Zn` (`V27`, `q=+1`): **`+0.039 eV`** (`+0.03..+0.07`); `Mg` (`V28`, `q=+1`): **`+0.063 eV`** (`+0.05..+0.10`); `Cl/Br` (`V00`, `q=+1`): **`+0.072 eV`** (`+0.05..+0.12`); **`Al/Ga` (`V27.31`, `q=+2`): `+0.080 eV` (`+0.06..+0.13`)**; `Zr` (`q=+3`): **`+0.115 eV`** (`+0.08..+0.19`). Unlike finite-range UMA (which lacks long-range `1/r`, corroborated by `qu2026.md:L202` showing `23.9 kcal/mol` MAE on alkali halides at `r > 8 Å`), DFT will shift `Al/Ga` *more* than `Mg`!
  - **Remaining `4×4×4 → ∞` tail (`ε_r = 10`):** **`+0.195 to +0.241 eV`** — **`67.7%` (`Zr`) to `83.3%` (`Zn`) of the total `3×3×3 → ∞` Coulomb binding error STILL remains in `4×4×4`** (universal `1/L` Madelung tail of separating `+1` and `−1` charges to the Wigner–Seitz boundary: `1/3 → 1/4 → 0` removes only `25%`). While the leading `1/L` monopole term largely cancels in *relative* rankings, `1/L³` dipole differentials (`~0.02–0.04 eV`) remain between compact (`V28/V00`) and extended (`V27`) complexes.
- **Smallest fix:** Apply standard dielectric electrostatic finite-size correction (or extrapolate `1/L` / `1/L³`) when quoting absolute `E2`, and include `Al` or `Ga` in Test B rather than testing only `Mg` & `Zn`.

#### P0-3 (`reproduced`) — `E_eff` collapses to `const + (−E2)` (`97.7%` of variance), double-weights `E2` vs Kröger–Vink mass action, and 0/15 physically grounded alternative keys drop `Br`
- **Location:** Card `§2 E3`, `§12 순위_규칙` (`L220-221`); `stage1_reading:L15-66`.
- **Concrete failing case (`probe_q2_key_physics.out §[1]-[3]`):**
  1. In `4×4×4`, `E3_escape_min` is non-binding for all 6 ranked dopants (absent for `Zn`; `> 0.20 eV` below `−E2 + E3_far` for the other 5), and `E3_far_KRA` is nearly constant across all 6 (`rank.json -> states.*.E3_far_KRA_444`), so **`97.67%` of `E_eff(4×4×4)` variance is `−E2` alone**.
  2. In aliovalent `V_Li`-compensated `Li₂S`, the dopant is the sole vacancy source (`[V'] = [M•]` for `k_V = 1`; `[V'] = [(MV)•]` for first dissociation of `k_V = 2`). By Kröger–Vink / Lidiard (1957) mass action, `[V'] = (g x)^{1/2} exp(+E2 / 2 k_B T)`, giving dilute Arrhenius activation energy **`E_act_KV = −0.5·E2 + E3_far`** (NOT `−E2 + E3_far`, which assumes excess fixed background traps). Halving the `E2` weight collapses **all 5 non-`Zn` dopants (`{Mg, Al, Ga, Br, Cl}`) into a single `< 0.05 eV` tie band** (`probe_q2_key_physics.out §[2]`).
  3. Across **15 alternative physical keys** computed from existing `kgy_END_0` `4×4×4` data:
     - `E_act_KV` & exact quadratic mass-action mobility `M_fixed(x = 0.02, T = 300/333 K)`: **`Zn > Mg > Al > Ga > Br > Cl`** (drops **`Cl`**, moves `Mg` #4 → #2; Kendall `τ = +0.600`).
     - Solubility-coupled mobility `M_sol(T_synth = 773 K, T_op = 300/333 K)`: **`Zn > Mg > Br > {Al, Cl} > Ga`** (drops **`Ga`**; `τ = +0.067..+0.200`).
     - High-doping trap-overlap proxy (`E3_escape_min`, with/without `k_V`): **`Zn > Br > Cl > Mg > Al > Ga`** (drops **`Ga`**; **`τ = −0.200`**).
     **0/15 alternative keys drop `Br`**; only `Zn` is robustly #1 across all `4×4×4` physical keys.
- **Smallest fix:** Replace or co-report `E_eff` with the dilute mass-action key `E_act_KV = max(E3_escape, −0.5·E2 + E3_far)` plus a solubility/concentration-aware mobility index (and drop `k_V` tie-breaking on a 1-vacancy detachment key when `k_V` already enters the mass-action prefactor).

#### P0-4 (`reproduced`) — `R6` compares DFT vs UMA in `3×3×3` (blind to both headline `4×4×4` separations) and is logically decoupled from `R3`
- **Location:** `stage2_prereg:L35, L38`; `tools/doping/li2s_stage2.py:L166-170, L836-876`.
- **Concrete failing case (`probe_q5_q6_r3_r6.out §[Q5.1]-[Q5.3]`; `probe_q4_saddle_code.out §2.4`):**
  1. `R6` checks DFT `3×3×3` against UMA `3×3×3` — where only **6/10 pairs** in Top 5 exceed `0.05 eV`, ALL belonging to the coarse split `{Zn, Mg} < {Cl, Al, Ga}`. **`R6` tests ZERO pairs inside `{Zn, Mg}`** (missing the `4×4×4` `Zn < Mg` headline!) and **ZERO pairs inside `{Cl, Al, Ga}`** (missing `Al/Ga < Cl`!).
  2. Because `R3` allows `|ΔE2| ≤ 0.10` and `|ΔE3_far| ≤ 0.10`, `E_eff` can move `±0.20 eV` per dopant (`±0.40 eV` per pair) while PASSING `R3`:
     - **Adversarial Case 1:** `|ΔE2| = 0.08, |ΔE3_far| = 0.08` → **ALL 5 PASS `R3`, yet ALL 6/6 `R6` pairs FLIP**.
     - **Adversarial Case 2:** uniform `+0.15 eV` shift in `E3_far` → **ALL 5 FAIL `R3`, yet `R6` says `"order holds"` (0/6 flips)**.
     - **Adversarial Case 3:** `Mg` beats `Zn` and `Cl` beats `Al, Ga` in DFT → **ALL 5 PASS `R3` AND `R6` says `"order holds"`**, while inverting the `4×4×4` ranking!
  3. **50,000-trial MC:** Inside the `R3` box (`100%` pass `R3`), `P(R6 flips | all 5 pass R3)` = **`21.62%`** (`53.09%` with `+Br`), and `P(implied 4×4×4 pair flips | R6_3×3×3 holds)` = **`28.78%`** (`35.54%` with `+Br`). Under correlated systematic bias (`σ_sys = 0.08, σ_ind = 0.04`), `P(R6 holds | ALL 5 fail R3)` = **`95.42%`**.
- **Smallest fix:** Require `R6` to be evaluated *only* after checking `R3` on relative differences (e.g., `|Δ(E_eff_i − E_eff_j)| ≤ 0.10 eV`), and couple `R6` with Test B (`4×4×4` DFT differential check) before making any `4×4×4` ordering claim.

#### P0-5 (`reproduced`) — Discontinuous `'leader'` tie-grouping drops `Br` (5th raw key) behind `Cl` (6th raw key) on a tie-break 22× smaller than `R3`
- **Location:** `tools/doping/li2s_screen.py:L4600-4609`; Card `§12` (`L221`); `stage1_reading:L50-66`; `read/rank.json -> ranking.ranked`.
- **Concrete failing case (`probe_q1_recompute.out §[6]`):** Raw `4×4×4` `E_eff` order is `Zn < Mg < Al < Ga < Br < Cl`. Under greedy `'leader'` grouping, `Mg` anchors Group 2 (`[Mg, Al, Ga]`); `Br − Mg` misses `0.05 eV` by less than a tenth of the tie width, excluding `Br` from Group 2 even though `Br` ties (`< 0.05 eV`) with BOTH `Al` and `Ga` (while `Cl` does not). Inside Group 3 (`[Br, Cl]`), `Cl` overtakes `Br` despite a worse `E_eff` solely via an `E1_corr(3×3×3)` gap **22× smaller than `R3`'s `0.15 eV` tolerance** (`read/rank.json -> states.{Cl_4a,Br_4a}.E1_corr_333`).
- **Smallest fix:** Resolve P0-1 first (moving `Ga_8c` to Layer 3 in `4×4×4` naturally makes Top 5 = `{Zn, Al, Mg, Cl, Br}` at `K = 5`); otherwise include any dopant tied within `0.05 eV` of the `K`-th raw key rather than cutting inside a tie on a sub-`10 meV` `E1` difference.

---

### P1 — Major Protocol, Code & Literature Defects

#### P1-1 (`reproduced`) — Test B (`§5 B`) OOMs `kgy` (24 GB), confounds cell size with `3×3×3` DFT relaxation, and needs a `3×3×3` Γ-only k-mesh control
- **Location:** Letter HC `§5 B`; `stage2_prereg:L52`; `kb/reviews/claude_HC_repro_2026_12_30/memory.txt:L3-6`; `tools/doping/li2s_stage2.py:L502, L505`.
- **Concrete failing case (`probe_q3_cellsize.out` Part 4):**
  1. `memory.txt:L5-6` empirical scaling (`18.0 / 11.52 = 1.5625×`) projects `4×4×4` Γ-only (`19.77 GB` printed RAM) to **`30.89 GB` actual GPU VRAM** (`2×2×2` `47.49 GB` → `74.20 GB`, OOM even on 48 GB). `stage2_prereg:L52` & `li2s_stage2_line/doc.tmpl.md:L23` pin Stage 2 to `kgy` (24 GB RTX 3090), where Test B will OOM; Test B requires a 48 GB card (`gabia`).
  2. `4×4×4` Γ-only (`1` k-pt, `Δk = 0.477 Å⁻¹`, `k·d_perp = 13.18 Å`) is `2.25×` coarser than `3×3×3` `3³` (`29.64 Å`), though even `n = 4` folds `X`-point CBM and bulk dispersion cancels in `E(C*) − E(rel)` if insulating.
  3. Comparing `E2_DFT_SP(4×4×4; R_UMA_4)` against Stage-2's `E2_DFT_rel(3×3×3; R_DFT_3)` mixes cell-size shift with `3×3×3` DFT relaxation energy.
- **Smallest fix:** Run Test B on a 48 GB GPU; compare `E2_DFT_SP(4×4×4; R_UMA_4)` against already-logged `first_scf(CSTAR) − first_scf(REL) = E2_DFT_SP(3×3×3; R_UMA_3)` (zero extra cost), add cheap `3×3×3` Γ-only SPs to isolate k-mesh error, and include `Al` or `Ga` alongside `Mg` & `Zn` (P0-2).

#### P1-2 (`reproduced`) — Saddle SP bias has ambiguous sign, uncancelled spectator-relaxation bias on `FAR`, and `R2` (`L_∞ ≤ 0.25 eV/Å`) fails to bound `L_2²` harmonic errors below `R3` (`0.10 eV`)
- **Location:** `stage2_prereg:L22-23, L33-34, L55-57`; `tools/doping/li2s_stage2.py:L502, L505, L829, L832`.
- **Concrete failing case (`probe_q4_saddle_code.out` Part 1):**
  1. For Stage-2 Estimator A (`E_DFT(sad_UMA) − E_DFT(end_DFT)`), `δE_A = +½ Σ_{j=1}^{3N-4} F_{t,j}²/k_{t,j} − ½ F_u²/k_u` has **ambiguous sign** (`236` transverse modes + `ΔE_rel_end ≥ 0` bias **UP**; `1` unstable mode biases **DOWN**). On `FAR`, `M`'s local shell relaxes in `REL_DFT`/`FAREND_DFT` while staying frozen at UMA geometry in `FAR_UMA`, injecting 100% of any local `M–S`/`X–Li` bond relaxation mismatch into `E3_far_KRA`!
  2. `R2` gates `L_∞` (`max|F_i| ≤ 0.25 eV/Å`), whereas harmonic energy error scales as `L_2²`. Reproduced counterexamples passing `R2` yet failing `R3`: 10 atoms at `|F_t| = 0.20 eV/Å` (`k = 2.0 eV/Å²`) → **`+0.100 eV`**; 10 atoms at `0.24 eV/Å` → **`+0.144 eV`**; realistic 4 `M–S` (`0.24`) + 14 Li (`0.12–0.15`) shell → `max|F| = 0.240 ≤ 0.25`, yet **`δE = +0.127 eV`**. Meanwhile `R1` calibrates on only 2 Stage-0 hops (`Zr`, `Cu/I`), neither in Top 5.
- **Smallest fix:** Compute zero-cost `E3_B = E_DFT(sad_UMA) − E_DFT(end_UMA)` from already-logged `first_scf_eV` alongside `E3_A` (gating `|E3_A − E3_B|` for spectator-relaxation bias), and add an `L_2`/RMS force check (e.g., `√(Σ|F_i|²)`) to `R2`.

#### P1-3 (`reproduced`) — Four concrete code defects in `tools/doping/li2s_stage2.py` (non-binding `ESC` `R2` halt, `R4` failure bypass, `R7` Layer-3 leak into `R6`, and `GBRV v1.4/v1.5` mismatch)
- **Location:** `tools/doping/li2s_stage2.py:L73, L364-381, L542-544, L589-591, L791-796, L808-810, L825-829, L841-843, L852-853`; `estimand:L174` vs `stage2_prereg:L30`.
- **Concrete failing cases (`probe_q5_q6_r3_r6.out §[Q5.4]`; `probe_q4_saddle_code.out §2.1, §2.5`):**
  1. **Non-binding `ESC` `R2` halt (`L542-544, L589-591, L825-829, L841-843`):** All 4 scheduled `ESC` SPs (`Al, Ga, Mg, Cl`) are non-binding by `> 0.20 eV` (`4×4×4`), yet `li2s_stage2.py` voids `dft['E_eff']` on *any* `ESC` `R2` hit and **halts all of Stage 2** if `≥ 2` dopants hit `R2` on non-binding `ESC`!
  2. **`R4` missing-job bypass (`L791-796, L841-843`):** If `T*_SECOND` fails/is missing, `hold` appends `'둘째 배치 단일점이 없다'` (without `'R4'`), so `L842` (`not any('R4' in h for h in hold)`) still computes `dft['E_eff']` and admits an unverified dopant to `R6`!
  3. **`R7` Layer-3 leak (`L808-810, L852-853`):** If DFT pushes `Ga_8c` into Layer 3 (`> 1.0 eV`), it still gets `'확인'` and remains in `R6`.
  4. **`GBRV v1.4` vs `v1.5` mixing (`estimand:L174` vs `stage2_prereg:L30`, `li2s_stage2.py:L73, L364-381`):** Stage 0 locks `GBRV v1.4` for `Li/S`, while Stage 2 pulls `Zn, Al, Ga, Mg, Cl` from `all_pbe_UPF_v1.5.tar.gz` without checking `Li/S` v1.4-vs-v1.5 parity or testing `pp_from_tar` regex on `Zn, Ga, Cl`.
- **Smallest fix:** Drop/defer non-binding `ESC` SPs (or exclude non-binding `ESC` from `R2` halt), check `SECOND` status explicitly in `L842`, remove Layer-3 dopants from `R6`, and verify UPF v1.4/v1.5 parity & tar regex at `dft-init`.

#### P1-4 (`reproduced`) — `1.0 eV` cutoff false-negative blind spot (`In_8c`), `3×3×3` `far_asym` flags (`Al/Ga`), and missing `k_V`/degeneracy entropy in `0.261 / 1.0 eV` layers
- **Location:** Card `§4 G2`, `§12`; `stage1_reading:L68-98`; `read/rank.json -> states.{In_8c,I_4a,Al_8c,Ga_8c}`; `kgy_END_0/paths.jsonl.gz`.
- **Concrete failing cases (`probe_q1_recompute.out §[4],[5],[7]`; `probe_q5_q6_r3_r6.out §[Q7]`):**
  1. `In_8c` (`k_V = 2`) lies above `1.0 eV` (`read/rank.json -> states.In_8c.E1_corr_333`) by less than a quarter of `R3`'s `0.15 eV` tolerance while beating `Al_8c` and `Ga_8c` in `3×3×3` `E_eff`, yet is permanently invisible to Stage 2 (likewise `I_4a` and `Cu+I` sit within `R3` of `1.0 eV`).
  2. In `3×3×3` (Stage 2's cell), `Al_8c@3:far` and `Ga_8c@3:far` both exceed the `0.03 eV` `far_asym` threshold (`probe_q1_recompute.out §[7]`, downgraded to note via `D05='note'`); `stage1_reading:L98` ("표지가 하나도 없다") holds only for `4×4×4`.
  3. `0.261 eV = k_B T ln(1/0.02)` at `773 K` omits `k_V` and orientational degeneracy `g_c` — explaining why **only `k_V = 0` (`Se, Ag, Cu`) entered Layer 1**. Including `g_c = 6–24` for associated complexes raises `2%` equilibrium solubility to **`0.40–0.52 eV`** (and full dissociation reaches **`0.57–1.16 eV`** for `k_V = 1..4`). Moreover, `0.261 / 1.0 eV` in an `81`-atom cell is only **`3.22 / 12.35 meV/atom`** — far below Sun et al. (2016) *Sci. Adv.*'s `~50–100 meV/atom` sulfide crystalline metastability envelope (and mechanochemical ball-milling `Li₂S–LiX` / `Zr` / `CuI` synthesis).
- **Smallest fix:** Reframe Layers 1–3 with explicit `meV/atom` + `k_V`-entropy caveats and note `In_8c` as a Layer-2/3 boundary candidate within `R3`.

#### P1-5 (`reproduced`) — `stage2_prereg` overstretches `sjolin2023` and circularly self-cites unpublished `ahn2026` as `"범위 안"` validation for the saddle SP shortcut
- **Location:** `stage2_prereg:L63-112` vs `litdb/papers/{sjolin2023,ahn2026,qu2026}*.md` (**repository notes read, not original PDFs**).
- **Concrete failing cases (`probe_q9_lit_audit.out` Part 1–2):** All `5/5` inline quotes match verbatim, **but**:
  1. `sjolin2023` (`stage2_prereg:L66, L71`) did **NOT** use MLIP-relaxed saddles or DFT-relaxed endpoints: it ran static frozen-cell NEB, computed **2 unrelaxed SPs** (`sjolin2023.md:L190`), and scaled by an empirical factor `w_S = 0.470 ≈ 1/2.13` — with **`SD = 96 meV`** (`~2×` Stage 2's tie width), divalent `Mg²⁺` **`MAE = 171 meV`**, `#1` `Li₃SI` dropping **5 ranks to #6** (`L90`), and still requiring full CI-NEB (`Step 6`, `L171`).
  2. `ahn2026` (`L66, L71, L96`) is an **unpublished internal manuscript** (`ahn2026.md:L10`, DOI `n/a`) with **zero full DFT CI-NEB validation**, an internal `P0-2` flag (Methods omitted QE SP), a **different SP-vs-SP estimator** across 7 surface images, and `0.290 eV` is a spline overshoot of calculated `0.2866 eV` (`L479-483`).
  3. `qu2026` (`L96, L104-106`) is an unreviewed arXiv preprint on 24 **catalytic surface reactions** (zero SSEs); **`p = 0.0065` tests `χ0` vs `UMA-S-1.2.1`**, NOT UMA vs DFT — while `qu2026.md:L202` explicitly warns UMA-S has `23.9 kcal/mol` MAE on long-range (`r > 8 Å`) alkali-halide electrostatics!
- **Smallest fix:** Downgrade `sjolin2023` & `ahn2026` from `"범위 안"` method precedent to caveated context (relying honestly on `R1/R2`), fix `qu2026`'s `p`-value attribution, and add the `'미심사 프리프린트'` label required by `agarwal2026.md:L56` in `stage1_prereg:L63`.

---

### P2 — Minor Code, Budget & Provenance Items
- **P2-1 (`reproduced`, `li2s_stage2.py:L871` vs `li2s_screen.py:L4604`):** `dft_groups` uses `<= TIE_EV` vs strict `< tol` in Stage 1; `li2s_stage2.py:L272` does not make `FAREND` depend on `REL`; `L263-286` stops on 2 `R2` hits before `t3–t5`, `VC_*`, `B0_*`, `NSCF`, leaving `E1/E2/E4` uncomputed for later targets.
- **P2-2 (`reproduced`, `li2s_stage1.py:L542-543`):** `E1_corr` uses raw `P` rather than `P − P_und` (`ctl:undoped` has small residual stress at sealed `a_uma`; negligible shift).
- **P2-3 (`reproduced`, `probe_q1_recompute.out §[2]`):** Verified that dropping `mp-639751` (`I`) and `mp-998864` (`Br`) via the volume rule affects `0/27` new dopants and `0/2` internal controls (only `Cu+I` ref changes, remaining Layer 3). Also `5` new `vc-relax` phases for Top 5 (`ZnS`, `MgS`, `LiCl`, `LiAlS₂`, `LiGaS₂`; `+LiBr` if `Br` added) all fit comfortably inside `MAX_VC = 10, MAX_NAT = 81, MAX_ELEC = 400`.

---

## 3. Short Answers to Q1–Q10

- **Q1 (Independent recomputation):** **Yes, `li2s_stage1.py` faithfully implements the literal Stage-1 code** — our from-scratch recomputation of all 34,511 records matches `read/rank.json` to `5.2e-6 eV` (`E1`, solely `Cu+I` `delta_eV`) and `6.9e-14 eV` (`E_eff_444`), verifies `9/9` `SHA256SUMS`, and reproduces `checks.out` byte-for-byte. **However, the reading exposes two P0 flaws:** (1) evaluating `E1_corr` consistently in `4×4×4` (`cs:Ga_8c@4`) pushes `Ga_8c` above `1.0 eV` into Layer 3, moving `Br_4a` into Top 5 (P0-1); (2) greedy `'leader'` tie-grouping drops `Br` (5th raw key) behind `Cl` (6th raw key) on a `E1_corr` gap 22× smaller than `R3` (P0-5).
- **Q2 (Main question — Is `E_eff` the right key?):** **No.** `97.7%` of `E_eff(4×4×4)` variance is `−E2` alone, and `−E2 + E3_far` double-weights `E2` relative to Kröger–Vink / Lidiard mass action (**`E_act_KV = −0.5·E2 + E3_far`**, which collapses all 5 non-`Zn` dopants into a single `< 0.05 eV` tie band). Moreover, Poisson dopant spacing reaches 2nd-shell trap overlap at `x_fu = 0.93–1.50%` (and 60–81% of Li sites sit inside trap shells at `10%`, consistent with `pan2023`'s steep `[V_Li]^6` percolation scaling). **Simplest defensible key on existing data:** report a **2-regime pair**: (a) dilute mass-action mobility `M_KV(T) = [V_free](E2, k_V, T) · exp(−E3_far / k_B T)` (using `−0.5·E2` via exact quadratic mass action, optionally weighted by `x ∝ exp(−E1_corr / k_B T_synth)`), and (b) concentrated trap-overlap score `(k_V, E3_escape_min, E1_corr)`. Across 15 such physical keys, **`Zn` stays #1**, **`Mg` rises to #2** in dilute/solubility regimes, and **0/15 drop `Br`** (all drop `Cl` or `Ga`).
- **Q3 (Cell size & Test B):** The `Mg/Cl/Br` shift vs `Zn/Al/Ga` flatness is **not** a unique Mg/Cl/Br anomaly — it is an **accidental UMA cancellation** caused by `V27` (`d = 4.941 Å`) having 3 periodic `M` images at `8.558 Å` (identical to `"released"` `V53`) in `3×3×3`, which masks the `released` shift for `Zn, Al, Ga` and likely makes `cs:Zn_8c@4` (`V27`) metastable vs `V28` (P0-1). In **DFT**, exact 3D Ewald (`ε_r = 10`) predicts `Al/Ga` (`+0.080 eV`) shift *more* than `Mg` (`+0.063 eV`), `Cl/Br` (`+0.072 eV`), and `Zn` (`+0.039 eV`), AND `68–83%` of the `1/L` Coulomb tail (`+0.195–0.241 eV`) still remains in `4×4×4` (P0-2). **Test B is NOT enough as written:** it OOMs `kgy` (`~30.9 GB` projected GPU VRAM vs 24 GB), misses `Al/Ga`, and mixes `4×4×4` UMA-SP with `3×3×3` DFT-relaxed `E2`; Γ-only is acceptable *only* if run on a 48 GB GPU, compared against `first_scf(CSTAR) − first_scf(REL)` (same UMA geometries), and paired with a `3×3×3` Γ-only k-mesh check (P1-1).
- **Q4 (Saddle single points):** **Sign is ambiguous** (`236` transverse modes + DFT endpoint relaxation bias **UP**; `1` unstable reaction mode biases **DOWN**), and `FAR` suffers **uncancelled local spectator-relaxation bias** around `M` (P1-2). **R1 and R2 do NOT reliably catch it:** `R1` checks only 2 Stage-0 hops around non-ranked dopants (`Zr`, `Cu/I`), and `R2` (`L_∞ ≤ 0.25 eV/Å`) passes multi-atom harmonic errors of `+0.100 to +0.144 eV > R3`. Add zero-cost `E3_B` (`first_scf` endpoints) and `L_2`/RMS force checks.
- **Q5 (R3–R6 consistency):** **Inconsistent and decoupled.** `R6` tests `3×3×3` (blind to both `Zn < Mg` and `Al/Ga < Cl` in `4×4×4`), while `R3`'s `±0.10` on both `E2` and `E3_far` allows `±0.20 eV` `E_eff` shifts. Inside the `R3` box, `R6` contradicts the order `21.6%` of the time (`53.1%` with `+Br`), and under correlated bias `R6` declares `"order holds"` `95.4%` of the time even when **all 5 fail `R3`** (P0-4).
- **Q6 (Changes A–C & budget trade-off):**
  - **Change A (`+4` SPs, `+0.72–1.68 GPU-h`): YES** — purely falsificatory (no post-result inflation bias); **100% funded 1-for-1 by dropping the 4 non-binding `ESC` SP jobs** (which also fixes the `P1-3` non-binding `R2` halt bug!).
  - **Change B (`+4` `4×4×4` Γ-only SPs, `+1.2–4.0 GPU-h`): YES with P1-1 fixes** (48 GB GPU, compare against `first_scf`, add `3×3×3` Γ-only + `Al` or `Ga`) — **more than funded by deferring the 2 unused internal gap controls (`Cu_Li`, `I_S+V_Li`: 6 jobs, `1.84–5.56 GPU-h`)**.
  - **Change C (`K = 5 → 6` adding `Br`, `+9 jobs`, `+1.9–6.8 GPU-h`):** Affordable within the `60 GPU-h` cap (`47.0 GPU-h` max vs `40.2` for Top 5) and physically justified (`0/15` alternative keys drop `Br`), **best framed either via P0-1 (`4×4×4` `E1_corr` moves `Ga` to Layer 3, so `K = 5` becomes `{Zn, Al, Mg, Cl, Br}`) or as an explicit post-reading tie-boundary amendment**.
- **Q7 (Layers):** Reword `"metastable"` / `"not ranked"` to **"dilute equilibrium (`x = 2%`, `773 K`, neglecting `k_V`/degeneracy entropy)"** vs **"elevated bulk mixing penalty (`≤ 12.3 meV/atom` at `3.7%`)"** vs **"`> 1.0 eV/defect` (`> 12.3 meV/atom`) — excluded from dilute-bulk ranking, NOT proven unsynthesizable by mechanochemistry"** (explicitly noting `Zr` and `Cu+I` fall above `1.0 eV` yet sit far below **Sun et al. 2016**, *Sci. Adv.* `10.1126/sciadv.1600225`'s `~50–100 meV/atom` sulfide metastability scale; also cite **Hakari 2015** `10.1246/cl.150758` & **Fujita 2022** `10.1021/acsaem.2c01365` for mechanochemical `Li₂S–LiX` solid solutions).
- **Q8 (Partner actionability & cheaper alternatives):**
  - **If 5/5 confirmed (after P0 fixes):** Partner can act on **"Prioritize `Zn²⁺` (and test `Mg²⁺`, `Br⁻`/`Cl⁻`, and `2`-vacancy `Al³⁺`) as low-trapping dilute-vacancy dopants in `Li₂S`, noting all require non-equilibrium/mechanochemical synthesis (Layer 2) and that `Al/Ga/Mg/Cl/Br` are statistically tied in dilute activation energy."**
  - **If 3/5 confirmed:** Partner can act *only* on the confirmed subset (e.g., `Zn` vs confirmed ties) and **not** on a full ranking.
  - **Cheaper high-value calculation BEFORE full Stage 2 (< 1 GPU-h UMA + ~4 GPU-h DFT):** (1) UMA `4×4×4` check of `V28` (`Zn`) and `V28.39` (`Al/Ga`) + `E1_corr(4×4×4)` (`< 10 min`), (2) `2–4` DFT SPs for `Mg/Zn/Al` in `4×4×4` (fixed Test B) + `3×3×3` `C*/REL` DFT relaxations (skipping non-binding `ESC` and gap controls) to nail `E1` and `E2` cleanly first!
- **Q9 (Papers — `litdb/papers/*.md` notes audited, NOT original PDFs):** All `5/5` inline quotes match verbatim; `hong2026`, `zhang2026`, `pan2023`, `miura2025`, `gao2024`, `wang2026`, `panahianjand2017` are accurately summarized. **Misrepresented / overstretched:** `sjolin2023` (2 unrelaxed static SPs × `0.470`, `SD = 96 meV`, `Mg²⁺ MAE = 171 meV`, still ran CI-NEB in Step 6), `ahn2026` (unpublished internal self-citation with 0 DFT NEB validation and a different SP-vs-SP estimator), `qu2026` (`p = 0.0065` tests `χ0` vs `UMA-S-1.2.1` on 24 surface reactions, not UMA vs DFT, while `L202` warns UMA-S fails on `r > 8 Å` ionic electrostatics), and `agarwal2026` (missing required preprint tag). **Missing key literature (verified via web search, PDFs not inspected):** **Sun et al. 2016** (`10.1126/sciadv.1600225`, metastability scale), **A. B. Lidiard 1957** (*Handbuch der Physik* 20, `−E_b/2` association activation energy), **Hakari et al. 2015** (`10.1246/cl.150758`) & **Fujita et al. 2022** (`10.1021/acsaem.2c01365`, mechanochemical `Li₂S–LiX` solid solutions), **Landgraf et al. 2025** (`10.1021/jacs.5c02784`, `Li₂S–Li₃N` antifluorite disorder — noted in `stage1_reading:L108` but absent from `근거_논문`!).
- **Q10 (Other P0/P1):** Covered above — notably **P1-3** (`li2s_stage2.py` non-binding `ESC` `R2` halt, `L842` `R4`-failure bypass, `R7` Layer-3 leak into `R6`, and `GBRV v1.4/v1.5` mixing) and **P1-4** (`In_8c` false-negative exclusion within `< 1/4` of `R3`, plus `3×3×3` `far_asym` flags on `Al/Ga`).

---

## 4. Evidence Package Contents (`agy_HC_evidence_2026_12_30.zip`, with `SHA256SUMS`)

- `agy_HC_reply_li2s_stage2_2026_12_30.md` — this reply (strictly zero Stage-1 computed numbers)
- `baseline_info.json` — verified `623032829` checksums & `kgy_END_0` inventory
- `probe_q1_recompute.py` / `.out` — from-scratch recomputation of all 34,511 records, `4×4×4` `E1_corr` (`Ga_8c` Layer-3 exit), `Br/Cl` tie-grouping, `In_8c` & `far_asym` audit, byte-exact `checks.out` match
- `probe_q2_key_physics.py` / `.out` — Kröger–Vink `−0.5·E2`, 15 alternative physical keys, rank-reversal matrix, Poisson trap-overlap concentrations
- `probe_q5_q6_r3_r6.py` / `.out` — `R3–R6` adversarial counterexamples, 50,000-trial MC, Stage-2 exact job/phase budget, `k_V`/degeneracy & `meV/atom` layer audit
- `probe_q3_cellsize.py` / `.out` — `V27` 3rd-shell image-cancellation proof, `Zn` `V27 → V28` flip risk, exact 3D Ewald summation (`ε_r = 6, 10, 14`), Test B VRAM & k-mesh audit
- `probe_q4_saddle_code.py` / `.out` — quadratic saddle SP bias & `R2`-passing/`R3`-violating counterexamples, full `li2s_stage1.py` & `li2s_stage2.py` code audit
- `probe_q9_lit_audit.py` / `.out` — `5/5` inline quote verification and 11-note `litdb/papers/*.md` audit
