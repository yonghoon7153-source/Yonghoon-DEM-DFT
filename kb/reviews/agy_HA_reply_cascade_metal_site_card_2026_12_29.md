---
title: "agy (⚑보조) HA 회신 — 논문 2 금속 자리 카드와 개정 1 (e02f324d3) — NO-GO · P0 여섯 (배치 셈의 한쪽 빈자리 · Cl 적은 상 · MPS₄ · 폭의 칸 겹침 · 호스트 배치 · 크기 확인) · P1 여섯 · P2 넷 · Q1–Q10"
date: 2026-12-29
updated: 2026-12-29
tags: [review, cascade, metal-site, argyrodite, dft, uma, estimand-card, agy, reply, letter]
letter: HA
track: cascade
channel: agy
kind: reply
status: "수령 2026-12-29 15:31 (사용자가 붙여 넣음 · 증거 ZIP · SHA256SUMS 일치) · ⚑보조 (Codex 와 같은 무게로 확인됨 처리하지 않는다) · 우리 재현 → kb/reviews/claude_HA_repro_2026_12_29/ · 대조표 kb/reviews/claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md · 카드는 안 고침 (봉인) · 계산 0 건"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_HA_prompt_cascade_metal_site_card_2026_12_29.md` · 증거 `kb/reviews/agy_HA_reply_evidence_2026_12_29/` (ZIP sha256 `b3661d4a4c28139b…`) · 우리 재현 `kb/reviews/claude_HA_repro_2026_12_29/README.md` · 대조표 `kb/reviews/claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md`

> ⚑보조: agy 의 판정은 Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다. 아래는 증거 ZIP 의 회신 원문 그대로다 (영어).
> 원 논문의 PDF 가 아니라 우리 저장소의 digest 를 읽었다고 밝혔다. 고친 개정은 사용자가 확인한 뒤에만 쓴다.

NO-GO — Do not start the calculation under `db/properties/cascade_metal_site_dft_estimand_2026_12_29.json` + Amendment 1 (`§7`) as written.

> **Independent blind review (`agy`) · Baseline commit `e02f324d3` (`e02f324d37e0dcfbef5ab34bdc731ec328a9dc7e`) · Branch `claude/friendly-meitner-lldvar`**
> - Verified target files unchanged between `e02f324d3` and branch HEAD (`git diff --name-only` empty).
> - Blindness & safety compliance: `kb/reviews/` never opened; zero UMA/DFT calculations executed; zero jobs submitted; zero repository edits.
> - Literature & page-inspection disclosure: all 37 cited notes in `litdb/papers/<slug>.md` at `e02f324d3` were audited programmatically and read in full (**repository reading notes, NOT original publisher PDFs**); external citations (Kam 2023, Kraft 2018, Hogrefe 2022, Ohno 2019, Minafra 2018, Zhou 2019, Adeli 2019, Gautam 2021, Härtel 2024, Muy 2025) were checked for DOIs/abstracts via web search (**original PDF pages not inspected**).

---

## 1. Baseline Checksums (`e02f324d3`, `reproduced`)

| File | Bytes | SHA-256 (first 16 hex) |
|---|---:|---|
| `db/properties/cascade_metal_site_dft_estimand_2026_12_29.json` | 49,417 | `55d33af04603b555` |
| `db/structures/comp1_V0_k444.xyz` | 3,136 | `9754324ccf5961d8` |
| `db/properties/b2o3_site_dft_stage2_read_2026_12_22.json` | 10,541 | `10ea0508bcd0200a` |
| `db/properties/b2o3_site_dft_closed_2026_12_24.json` | 5,702 | `e82a6cc848e55da3` |
| `db/properties/nd_q123_closed_2026_11_03.json` | 18,227 | `735d52e928eca1da` |
| 37 cited `litdb/papers/*.md` notes | — | 37/37 extracted, 0 missing |

---

## 2. Findings (P0–P2)

### P0 — Start Blockers (Thermodynamic, Mathematical & Structural Failures)

#### P0-1 (`reproduced`) — `ΔF_배치` has an asymmetric double-counting bug in Model `(나)` and an inverted charge-state ($q$) trend
- **Location:** Card `2_그것을_재는_양.ΔF_배치` (`L65–67`).
- **Concrete failing case (`probe_q1_q2_q4_thermo.py`):**
  1. Reproducing all 4 counting sub-models of `L66` at 823 K (`kT = 0.070921 eV`) matches `L67` to `≤ 0.004 eV`: `(나) free` gives `Zn +0.2000`, `3+ +0.3701`, `Ge +0.5081` (`L67`: `+0.20, +0.37, +0.51`; midpoints `0.00, +0.15, +0.28`).
  2. In Model `(나)`, `S(M_P)/k_B = ln 4 + (29−q)·0.56` (no `C(n, 5−q)`), whereas `S(M_Li)/k_B = ln 48 + (24−q)·0.56 + ln C(23, q−1)` — **asymmetrically double-counting `q−1` vacancy entropy ONLY on `M_Li`** by **`+0.2224 / +0.3924 / +0.5304 eV`** (`Zn / 3+ / Ge`). Removing the double-counting makes Model `(나)` yield **`−0.0223 eV` for all $q$**.
  3. **Concavity Theorem:** For *every* consistent uniform Li-sublattice model ($N \ge 27$ sites, `M_P: 4·C(N, 29−q)`, `M_Li: N_M·C(N−1, 24−q)`), $\partial^2 S/\partial N_{\text{Li}}^2 < 0$ forces `ΔF_conf(q)` to **strictly decrease with $q$** (`Zn > 3+ > Ge`), the **exact opposite** of `L65`'s `0.00 < +0.15 < +0.28`:
     - `N = 48`: `Zn +0.147, 3+ +0.121, Ge +0.094 eV`
     - `N = 72 (48h+24g)`: `Zn −0.081, 3+ −0.102, Ge −0.123 eV`
     - `24` doublet-excl. (`48h`) + `16 (16e)`: `Zn +0.124, 3+ +0.091, Ge +0.058 eV`
     - Kam-calibrated (`N_eff = 35.05`, exact `Li₇PS₆ = −0.28`): `Zn +0.398, 3+ +0.358, Ge +0.319 eV` (with `β-Li₃PS₄` disorder `−0.095`: `+0.303 / +0.263 / +0.224 eV`).
     Thus `±0.20 eV` fails to cover physically consistent models for **all three** charge states.
- **Smallest fix:** Delete the double-counted `+ln C(23, q−1)` term from `(나)`, and estimate `ΔF_conf` via thermodynamic integration / MBAR over Amendment 1 B's existing `800 → 200 K` Metropolis MC chains anchored to a consistent indistinguishable-Li high-$T$ lattice gas (including `β-Li₃PS₄` disorder on the RHS).

#### P0-2 (`reproduced`) — Cl-poor argyrodite solid solution `Li_{7-x}PS_{6-x}Cl_x` (`x < 1`) breaks Decision Line ④ all the way down to Line ⑤
- **Location:** Card `2_그것을_재는_양.넣은_식` (`L78, L82`), `4b_판정_규칙` (`L217`).
- **Concrete failing case (`probe_q3_lp_lines.py`):**
  1. Our exact LP confirms the card's 4-phase (`Li₂S, Li₃PS₄, LiCl, Li₇PS₆`) lines to `< 10⁻⁹ eV`. Cl-rich argyrodite `Li₅.₅PS₄.₅Cl₁.₅` (`M_Li + 6 host → M_P + 3 Li₃PS₄ + 4 Li₅.₅PS₄.₅Cl₁.₅`, `ΔG = D* + 6ε − 4ε_{1.5} ≥ D* + 2g`) does **not** break Lines ② or ⑤ by convexity, and Line ① also holds.
  2. **However, Cl-poor argyrodite `A(1−y) = Li_{6+y}PS_{5+y}Cl_{1-y}` (`0 < y < 1`, continuously linking `Li₆PS₅Cl` to `Li₇PS₆`) breaks Line ④ (`-(W + 2g) = -0.53 eV` at 823 K)** via the exact reaction `M_P + (1 + 5/y) host → M_Li + (5/y) A(1−y) + 6 LiCl`, giving **`ΔG = −D* + ε − 5t`**, where `t = G'(1) ∈ [g − ε, ε]` keeps `Li₆PS₅Cl` strictly on the convex hull. Whenever `t > (ε + 2g)/5`:
     - Discrete `x = 0.50, ε = 0.20, ε_{0.5} = 0.27` (`t = +0.14`, hull margin `+0.020 eV`): True Line ④ drops to **`−0.80 eV`** (breaks `−0.53` by `0.27 eV`).
     - Smooth 176-point convex `G(x)` with ideal S/Cl mixing: even mild `x_min ≈ 0.90` (`ε = 0.153, G'(1) = +0.100`) yields True Line ④ = **`−0.641 eV`**; `x_min ≈ 0.73` (`G'(1) = +0.160`) yields **`−0.875 eV`**; `x_min ≈ 0.58` (`G'(1) = +0.200`) yields **`−1.021 eV`**. As `t → ε`, **Line ④ collapses to `−(W + 4E) = −1.30 eV`, completely erasing Region ④**.
- **Smallest fix:** Either compute/bound `Li_{7-x}PS_{6-x}Cl_x` (`x = 0.5, 0.75, 1.5`) in DFT/UMA to pin `G'(1)` before fixing Line ④, or collapse Line ④ into Line ⑤ (`−(W + 4E)`).

#### P0-3 (`reproduced`) — Partial `MPS₄` precipitation in a closed Li-site weighed sample flips the host buffer by `−5ε` and breaks Decision Line ②
- **Location:** Card `1c` (`L50`), `2_그것을_재는_양.넣은_식.Li_자리_식` (`L81`), `4b_판정_규칙` (`L215`).
- **Concrete failing case (`probe_q3_lp_lines.py`):** While `μ_M` cancels identically in `E_f(M_P) − E_f(M_Li)` at fixed host chemical potentials, a closed **Li-site weighed sample** (`q = 3`) satisfies the exact stoichiometric identity:
  $$\text{Li}_{6-3x}\text{M}_x\text{PS}_5\text{Cl} \equiv (1-x)\,\text{Li}_6\text{PS}_5\text{Cl} + x\,\text{MPS}_4 + x\,\text{Li}_2\text{S} + x\,\text{LiCl}.$$
  If a fraction of `M` precipitates as `MPS₄` (`AlPS₄, GaPS₄, InPS₄, YPS₄, LaPS₄`), the remaining host buffer flips from `Li₃PS₄ + LiCl` (`+4ε`) to **`Li₂S + LiCl` (`−ε`)** — a **`−5ε` swing**. In our 5-element LP (`x_nom = 0.10`, `0.09` `MPS₄` + `0.01` dissolved `M`): at `ε = 0.23, D* = +0.15`, `G(M_P) − G(M_Li)` flips from `+1.07` to `−0.08 eV/M`; at post-Amendment-1-B `ε = 0.35` and **`D* = +0.32 eV` (strictly inside Card Line ② `≥ W = 0.30`)**, `G(M_P) − G(M_Li)` flips from `+1.72` to **`−0.03 eV/M < 0`** — dissolved `M` prefers the **P site** in a Li-site weighed sample! (`MCl₃` shifts the Li-site buffer from `+4ε` down to `+2g`.)
- **Smallest fix:** Explicitly restrict Lines ② & ④ to single-phase solid solutions with no ternary `M` precipitation (or screen `MPS₄, LiMS₂, M₂S₃, MCl₃` against the host tie-lines before claiming a weighed-formula sentence).

#### P0-4 (`reproduced`) — Amendment 1 C (`§7 C`) collides two orthogonal error slots in `W`, hiding search gaps up to `0.20 eV` and bypassing `W > 0.50`
- **Location:** Amendment 1 `§7 C`; Card `2_그것을_재는_양.판정_폭` (`L84`), `4b.W_가_커지는_규칙` (`L219`).
- **Concrete failing case (`probe_q9_amendment1.py`):** In `L84`, `W = √(0.20² + 0.12² + 0.10² + 0.10² + 0.10² + 0.05² + 0.05²) = 0.2990 eV`, where **`0.20 eV` is configurational entropy (`배치`)** and `0.05 eV` is DFT/search (`찾기`). Replacing `0.20` with `max(0.20, √(gap_P² + gap_Li²))` (`§7 C`) creates a **`0.000 eV` dead zone** up to `rss_gap = 0.20 eV` (`gap_P = gap_Li = 0.14 eV → rss = 0.198 eV` keeps `W = 0.2990` vs true quadrature **`0.3586 eV`**, `−0.060 eV` undercount) and lets `gap_P = gap_Li = 0.30 eV` pass `W ≤ 0.50` (`0.4790 eV`) when true quadrature is **`0.5190 eV > 0.50` (STOP)**.
- **Smallest fix:** Keep the `0.20 eV` entropy slot untouched; replace only the `0.05 eV` search component in quadrature (`W = √(W_base² − 0.05² + gap_P² + gap_Li²)`, and unify `L219`'s linear vs quadrature rules).

#### P0-5 (`reproduced`) — `comp1_V0_k444.xyz` sits `+0.68 eV/cell` high due to a polar `Fmm2` doubly-occupied `48h` doublet defect; fixing it can widen `E` and Line ⑤ by `−0.36..−0.68 eV`
- **Location:** `db/structures/comp1_V0_k444.xyz`; Card `1b` (`L30`), `2.넣은_식.ε(T)` (`L80`), `3` (`L109`), `4b` (`L213, L218`); Amendment 1 `§7 B`.
- **Concrete failing case (`probe_host_structure.py`, `probe_q1_q2_q4_thermo.py`):**
  1. `comp1_V0_k444.xyz` (`a = 10.055096 Å`, `V = 1016.62 Å³`) has exact `1×1×1` FCC periodicity (`max_fcc_dev = 0.000171 Å`) AND jams **2 Li atoms (`Li_orbit[4],[5]`: pairs `(38,41), (39,40), (37,42), (36,43)`) into the same `-x` `24g` doublet in all 4 cages** (`{0:4, 1:16, 2:4}` instead of `{1:24}`), leaving the `+x` doublet empty. This breaks `F-43m` (`T_d`) to polar **`Fmm2` (`C_2v`)**, shifts `Cl` by `−0.7862 Å` and `S_free` by `−0.3961 Å` relative to `P(4b)`, distorts `PS₄` (`2.0361 / 2.1086 Å`, `107.1°–119.4°`), shoves Li onto Cl (`d(Li–Cl) = 2.425 Å`), and carries `+4.58..+5.20 eV` raw 3D Ewald penalty (`+0.57..+1.04 eV` at `ε_∞ = 5–8`, matching `§7 B`'s `0.68 eV`).
  2. Lowering the host by `0.68 eV/cell = 0.170 eV/fu` raises `our_ε` by **`+0.170 eV/fu`**. If `comp1` was near the literature hull range (`0.25–0.32 eV/fu`), `E = max(0.25, our_ε + 0.05)` jumps from `0.25` to **`0.34–0.42 eV/fu`**, shifting Line ① up to `+0.64..+0.72 eV` and **Line ⑤ (`−(W + 4E)`) down by `−0.36..−0.68 eV`** (`−1.66..−1.98 eV`). Also note `L80` omits S/Cl mixing (`0.09 eV/fu` in `L109`) from `our_ε`.
- **Smallest fix:** Replace `comp1_V0_k444.xyz` with a verified `{1:24}` non-polar ground-state host before starting, recompute `our_ε` (including S/Cl mixing allowance) during Stage A, and pre-register the resulting `E` before running any doped metal.

#### P0-6 (`reproduced`) — Amendment 1 E (`§7 E` 416-atom recipe) is impossible for `Zn²⁺`, forces `< 1.8 Å` doublet clashes for `M_P` on any `{1:24}` host, fails open, and `L191`'s `2×1×1` DFT proxy breaks cubic dipole symmetry
- **Location:** Amendment 1 `§7 E`; Card `4.⑧` (`L190–194`).
- **Concrete failing cases (`probe_host_structure.py`, `probe_q9_amendment1.py`):**
  1. **Impossible candidate count for `Zn²⁺`:** Removing `q − 1 = 1` Li from `"the six nearest"` gives only **`C(6, 1) = 6` candidates**, making `12` candidates mathematically impossible (and on `Li_orbit[4,5]`, the 6th and 7th nearest Li are degenerate to `0.0018 Å`, `4.1518` vs `4.1536 Å`).
  2. **100% doublet clashes for `M_P`:** Within `4.5 Å` of `P(4b)`, all `12` `24g` doublets (`24` `48h` sites) are already singly occupied in **any** `{1:24}` ground-state host (`0` empty `24g` sites; all `12/12` free `48h` partner sites sit **`1.778 Å < 1.8 Å`** from an existing Li), forcing a doublet clash for every `k ≥ 1` (`Ge⁴⁺, M³⁺, Zn²⁺`). Even on `comp1`, `220/220 (100%)` of `Zn_P` (`k = 3`) and `62/66` of `M³⁺_P` (`k = 2`) clash `< 1.8 Å`.
  3. **Wrong reference, selection bias & fail-open:** Testing a `4.5 Å` local perturbation does not measure the size shift of `§7 B`'s globally annealed ground state; retrying up to 3 candidates selects *against* structures that actually relax across the supercell (rehearsal `0.995 Å` passing after `1.81 Å / 0.20 eV` failed!); and failing all 3 keeps `W`'s `0.10 eV` share unchanged despite direct evidence of strong long-range reorganization.
  4. **Broken `2×1×1` (104-atom) DFT cell (`L191`):** Exact neutral-dipole lattice sum (`p = 3 e·Å, ε_r = 10, a = 10.0551 Å`) gives `100%` (`−0.0267 eV`) at `1×1×1` and `12.5%` (`−0.0033 eV`) at `2×2×2`, whereas anisotropic `2×1×1` breaks cubic cancellation (`a³ S_sph = +4.846` for `p ∥ x`, `−2.423` for `p ∥ y,z`), yielding **`107.8%` error (`−0.0288 eV`) for `p ∥ y,z`** and a **`−65.7%` opposite-sign error (`+0.0175 eV`) for `p ∥ x`**.
- **Smallest fix:** Expand the `§7 E` insertion/removal shell beyond `4.5 Å` / `6` nearest (e.g., `6.0 Å` / `12` nearest with tie-breaking) and embed the *actual `§7 B` minimum* inside 7 host cells (using constrained outer-shell comparison or multi-cell annealing), fail **closed** (inflate `W` or flag size-unverified) if all candidates fail, and do **not** use anisotropic `2×1×1` DFT to override cubic `2×2×2` shifts.

---

### P1 — Major Validation, Settings & Literature Defects

#### P1-1 (`reproduced`) — Amendment 1 A (`§7 A`): `3N/(3N−3)` under-corrects acoustic modes (`+0.071 eV/fu` bias on `X_ours`) and `0.5 THz` clamping rewards imaginary modes by `−0.098 eV/mode`
- **Location:** Amendment 1 `§7 A`; Card `3b.진동` (`L130`), `4.⑥` (`L170–171`), `4.⑦` (`L183–185`).
- **Concrete failing case (`probe_q9_amendment1.py`):** At 823 K, `f(0.5 THz) = −0.2507 eV/mode` vs `f(2.0 THz) = −0.1524 eV/mode` and `f(17 THz) = +0.0023 eV/mode`. Because high-frequency `PS₄` optical modes dilute the all-mode mean (`f_bar ≈ −0.077` vs missing acoustic `f_ac ≈ −0.255 eV/mode`), Debye+Einstein BZ simulation across the card's exact supercells (`Li₂S` 96/32fu, `β-Li₃PS₄` 128/16fu, `Li₇PS₆` 56/4fu, `M_P/M_Li` 54/50) shows `3N/(3N−3)` removes only ~1/3 of the dropped-mode bias, leaving **`+0.0714 eV/fu` on `X_ours`** (eating `>70%` of Check ⑥'s `0.10 eV` phonon gate!) and **`−0.1784 eV` on `D*` vib** at 823 K (`+0.0628 / −0.1570 eV` at 723 K). Worse, clamping imaginary modes `< 0.5 THz` (which bypass `⑦` without re-relaxation!) to `+0.5 THz` grants a **`−0.0984 eV/mode` fake stabilization** (`−0.295 eV` for 3 imaginary modes) relative to a true minimum at `2.0 THz`.
- **Smallest fix:** Compute UMA phonons on a `2×2×2` supercell / `q`-mesh (cheap in UMA!) or apply a Debye acoustic correction instead of `3N/(3N−3)`, and re-relax or reject *any* imaginary mode `> 0.1–0.2 THz` (never reward imaginary modes with `−0.25 eV/mode` at `0.5 THz`; if kept as a floor, clamp at `1.5–2.0 THz` or add `|f(0.5)−f(2.0)|` to `W`).

#### P1-2 (`reproduced`) — `0.10 eV` Kam 2023 internal gap (`β/α-Li₃PS₄` disorder), uncancelled dopant `M–S` PBE error, and `L75` masking
- **Location:** Card `2.ΔG_고온꼴` (`L69`), `2.눈금_맞춤` (`L72–75`), `3` (`L113, L117`), `출처` (`L647`).
- **Concrete failing case (`probe_q1_q2_q4_thermo.py`):** Adding `L72` (`+0.07 eV`, `β` ref) and `L647` (`F_conf(Li₇PS₆) = −0.28 eV`) gives `−0.210 eV/fu` at 823 K vs `−g = −0.1156 eV` (`L79, L647`), leaving a **`0.094–0.100 eV` gap** (`0.094–0.096 eV` at 723 K) that represents equilibrium `β/α-Li₃PS₄` configurational disorder (`4b/4c` alone is `−0.043 / −0.049 eV`). Because `ΔF_배치` sets `F_conf(Li₃PS₄) = 0`, `L69` (`−0.04 ± 0.02` at 723 K) understates equilibrium `Li₃PS₄` stabilization by **`−0.054 eV` (`2.69σ`)**. Also `2(X_Kam − X_ours)` cancels free-`S²⁻` (`Li₂S → argyrodite`) error but NOT dopant-specific `M–S` PBE error (`3d¹⁰/4d¹⁰` `Zn, Ga, In` vs `p/d⁰` `Al, Y, La, Ge`), which has `0` dedicated share in `W` (`L84`).
- **Smallest fix:** Include `F_conf(β-Li₃PS₄)` cleanly (reconciling `L69 + L72 − 0.28 = −g` at both 723 and 823 K — ideally from Kam 2023 SI numbers before start), split `X_Kam − X_ours` into separate 0 K DFT and phonon gates (`L75`), and budget a dopant-specific functional uncertainty in `W` (or cross-check `Al/Ga/La` 0 K SP with `r²SCAN`).

#### P1-3 (`reproduced`) — Reused `b2o3` `Li₂S` `k`-mesh is `1.53×` coarser (weighted `4×` in `D`), and `shaken β-Li₃PS₄` cell volume is unspecified (`3.01%` mismatch)
- **Location:** Card `3b_계산_설정_봉인` (`L125–127`), `4.⑤` (`L162–165`); `db/properties/b2o3_site_dft_stage2_read_2026_12_22.json`.
- **Concrete failing case (`probe_refs_settings.py`):**
  1. Reused `b2o3` `Li₂S (mp-1153)` matches `52/520 Ry`, `gaussian 0.01 Ry`, `PBE`, `GBRV v1.4`, `nosym`, `P = +0.002 GPa`, **but** used **unshifted `4×4×4`** on the primitive FCC cell (`a_prim = 4.0358 Å`, `d_hkl = 3.2952 Å`, `nk = 36`, `Δk = 0.477 Å⁻¹`, `k·d = 13.18 Å`) — **`1.53×` coarser in `Δk`** than `comp1` shifted `2×2×2` (`0.312 Å⁻¹`) and **`2.29×` coarser** than `3×3×3` (`0.208 Å⁻¹`), enters `D` as `−4·E(Li₂S)`, and is **not tested** in Gate `⑤`!
  2. `L127` omits `k`-meshes/shifts for new `shaken β-Li₃PS₄`, `LiCl`, and `Li₇PS₆`, says `"vc-relax 는 쓰지 않는다"` while reusing `vc-relax`ed `Li₂S`, and does not pin the cell of `shaken β-Li₃PS₄`: raw `db/structures/li3ps4_mp-985583.cif` (`644.98 Å³`) is **`−3.01%`** smaller than `b2o3`'s `vc-relax`ed `664.41 Å³` (`P = −0.015 GPa`), leaving `P ≈ +0.75 GPa` stress comparable to the `0.03 eV/fu` symmetry-breaking gain!
- **Smallest fix:** Recompute `Li₂S` at matched `Δk ≤ 0.31 Å⁻¹` (e.g., `6×6×6` shifted, < 5 min), specify exact `k`-meshes/shifts for all reference phases in `3b`, and explicitly pin `shaken β-Li₃PS₄` to the `b2o3` `vc-relax`ed cell (or EOS).

#### P1-4 (`reproduced`) — Fixed `comp1` volume (`+6.1–6.4%` vs exp.) + 4-atom `M_P vs M_Li` asymmetry drives large pressure bias on `La_P` / `Y_P`
- **Location:** Card `1b` (`L30–43`), `3b.압력` (`L128`), `4.④` (`L155–158`), `4b` (`L228`).
- **Concrete failing case (`probe_host_structure.py`):** `comp1_V0_k444.xyz` (`1016.62 Å³`) is `+6.09–6.38%` larger than exp. `Li₆PS₅Cl` (`955.7–958.3 Å³`), and `M_P` always holds **4 more atoms** than `M_Li` (`55 vs 51`, `54 vs 50`, `53 vs 49`; `4·V(Li₂S) − V(Li₃PS₄) = +19.82 Å³`) in the same fixed box. Right at gate `④` (`|P| = 2.0 GPa`), `−P²V/(2B)` equals **`−0.585 vs −0.391 eV`** (mid `−0.488`, spread `0.194 eV`). Volume estimates show `La_P` (`ΔV ≈ +85 Å³`, `P ≈ +1.8..+2.7 GPa`, `ΔΔE_V ≈ −0.48..−0.71 eV`) and `Y_P` (`+1.4..+2.1 GPa`) are likely to breach `2 GPa` (risking the `> 4` EOS-cell stop rule `L228`).
- **Smallest fix:** Pre-relax the `{1:24}` ground-state host volume cleanly and budget EOS proactively for `La_P` and `Y_P` (or use `B` from UMA EOS on each doped cell rather than the undoped `21.7 / 32.5 GPa` bracket).

#### P1-5 (`reproduced`) — S/Cl swap Check ⑨ tests a single arbitrary 50/50 pattern despite large local Cl-shell heterogeneity
- **Location:** Card `4.⑨` (`L197–201`); Amendment 1 `§7 D`.
- **Concrete failing case (`probe_host_structure.py`):** The `36` two-pair S/Cl swap patterns in 52 atoms form `2` orbits under `F-43m` (`1.04 eV` Ewald spread within Orbit 0 alone!) and `6` orbits under `comp1`'s `Fmm2`. In *any* 50/50 cell, the 24 `Li(48h)` sites split into **`6` with `0 Cl`, `12` with `1 Cl`, `6` with `2 Cl`** in the nearest `(4c, 4a)` shell, and the 4 `P(4b)` sites split **`[2, 2, 4, 4]` Cl** in the `4a` shell. Testing one arbitrary swap pattern conflates site preference with whether `M` happens to sit in a `0-Cl` vs `2-Cl` local cage.
- **Smallest fix:** Sample at least 2–3 distinct local Cl environments (`0-Cl, 1-Cl, 2-Cl` around `M_Li` and `2-Cl` vs `4-Cl` around `M_P`) or allow S/Cl swaps directly in the UMA check to bound local anion-disorder spread.

#### P1-6 (`reproduced`) — Stopping after `Al` & `La` assumes false radius monotonicity (`Ga 3d¹⁰`), and `근거_논문` understates direct spectroscopic/NPD evidence and misses same-host `Li₆PS₅Cl` controls
- **Location:** Card `0_배경` (`L14`), `4.⑩` (`L204–209`), `4b` (`L226`), `8` (`L268`), `근거_논문` (`L280–396`), `출처` (`L650–680`).
- **Concrete failing cases (`probe_q9_amendment1.py`, `probe_lit_audit.py`):**
  1. **Non-monotonic `Al → La` series:** `{Al(2p⁶), Ga(3d¹⁰), In(4d¹⁰), Y(d⁰), La(d⁰)}` crosses a sharp HSAB/electronic-shell discontinuity (thiophilic tetrahedral `Ga³⁺/In³⁺` vs hard `Al³⁺/Y³⁺/La³⁺`) and non-monotonic `|r_IV − r(Li⁺)|` (`0.20, 0.12, 0.03, 0.16, 0.31 Å`). If `Al` (`−0.35`) and `La` (`+0.20`) both land in the `0.83 eV`-wide Line ③, stopping misses `Ga` landing in Line ④ (`−0.65 eV`).
  2. **Literature precision (`30/30` inline quotes in `근거_논문.표` verified exact, `0` line drift, against `litdb/papers/*.md`):** All 24 experimental papers do match their weighed-formula site and `hartel2024` is the only joint `Li + P(4b)` neutron+XRD refinement. **However**, framing the other 23 as purely formula-assumed understates direct local-structure evidence already in `litdb`: `wu2026` (`Ta` EXAFS `CN = 4.11 ± 0.2, d = 2.26 Å` + XANES), `liu2024` (`Sb` Raman `341.5 cm⁻¹` + XANES + NPD), `taklu2021`/`li2025` (`Cu` synchrotron Rietveld + Raman), `ma2024`/`hwang2024` (`Sn/Sb` Raman `SnS₄/SbS₄`), `shanbhag2026` (free-occupancy `Zn@48h` neutron Rietveld in exact `Li₆PS₅Cl`), and `adeli2021` (TOF neutron + NOESY for `Ca@48h` in exact `Li₆PS₅Cl` — `adeli2021:L204` applies only to its unrefined `Al`/`Ga`).
  3. **Missed same-host `Li₆PS₅Cl` controls already in `litdb`:** `shanbhag2026` (`Zn@48h` in `Li₆PS₅Cl`), `adeli2021` (`Ca²⁺@48h` in `Li₆PS₅Cl`), and `hwang2024` (`Sn⁴⁺` in `Li₆PS₅Cl`, caveat `Li₄SnS₄` at `x ≥ 0.1`).
- **Smallest fix:** Include **`Ga`** in Stage B alongside `Al` and `La` before any stopping decision; nuance `0_배경` / `근거_논문` to distinguish `"joint Li+P Rietveld (1)"`, `"direct spectroscopy/single-site NPD (7)"`, and `"formula-assumed only (16)"`; and cite/consider `shanbhag2026`/`adeli2021`/`hwang2024` (`Li₆PS₅Cl`) plus external `Si⁴⁺`/`Sb⁵⁺` controls.

---

### P2 — Hygiene, Calibration & Minor Provenance

- **P2-1 (`reproduced`, `4.⑩` L205–208 · `probe_q9_amendment1.py`):** Gate ⑩ (`D*(Zn) > −0.53`, `D*(Ge) < +0.30`, `D*(Zn) > D*(Ge)`) passes `±0.60 eV` constant bias, wrong-signed `Zn` (`−0.50 eV`), wrong-signed `Ge` (`+0.28 eV`), and pure noise (`±0.01`); if `W` grows to `0.45`, the pass box widens to `(−0.68, +0.45)`. Anchor ⑩ to fixed physical bounds (`D*(Zn) > −0.10`, `D*(Ge) < +0.10`, `D*(Zn) − D*(Ge) ≥ 0.30 eV`) instead of widening with `W`.
- **P2-2 (`reproduced`, `2.기록만` L91 · `probe_q1_q2_q4_thermo.py`):** Naive Boltzmann averaging over 24–48 relaxed random starts omits `kT ln(Ω_Li/Ω_P)` (`−0.10 eV` bias in 200k-state MC), caps entropy at `kT ln 48 = 0.275 eV` (vs `1.12 eV` in `Li₇PS₆` 4-fu), and suffers basin-capture bias; use TI/MBAR on `§7 B`'s existing `800 → 200 K` MC chains instead.
- **P2-3 (`reproduced`, `§7 B/C`, `4b` L219 · `probe_q9_amendment1.py`):** 60 single-Li moves (`~2.2` moves/Li) with fast cooling risks correlated false convergence (already observed in rehearsal: `0.02 eV` agreement `0.18 eV` high); `§7 C` stops on `0.05 eV/fu` host gap but allows `0.35 eV/M` doped gaps; `L219` adds `⑥-2`/`⑨` linearly whereas `L84` uses quadrature.
- **P2-4 (`reproduced`, `3b` L125–127, `근거_논문` L365 · `probe_refs_settings.py`, `probe_lit_audit.py`):** `adeli2021:L349` tested `Si⁴⁺`/`Zr⁴⁺` on Li site (not `Ge⁴⁺`; `Ge` is `zhang2020:L188`); `L126` writes `"금속 = GBRV v1.4"` though some GBRV metal PPs are `v1`/`v1.2`; `L127` forcing `Li₇PS₆` into cubic `comp1` (`1016.62 Å³`) misses orthorhombic `Pna2₁` (`1001.83 Å³`) 0 K distortion; `b2o3` `Li₂S` used `conv_thr = 1e-10` vs `1e-8` (`−0.005 meV/atom`, negligible).

---

## 3. Short Answers to Q1–Q10

- **Q1 (Main question):** The balanced exchange reaction `[M_Li] + 4 Li₂S → [M_P] + Li₃PS₄` (`D*`) is the **right core quantity** for comparing dissolved site energies without `μ_M`, **provided** `ΔF_배치` double-counting (P0-1), the `0.10 eV` Kam `Li₃PS₄` gap (P1-2), and the broken Lines ② & ④ (P0-2, P0-3) are fixed. Of the same cells, I would also ask two sharper questions: (i) **relative trivalent ordering** `D*(M₁) − D*(M₂)` (where host, gauge, `Li₂S`, `Li₃PS₄`, and common entropy cancel cleanly), and (ii) **actual solubility vs `MPS₄/LiMS₂/M₂S₃/MCl₃`**, since a site ranking is moot if the lower site decomposes or flips the host buffer (P0-3).
- **Q2 (Gauge):** `2 × (X_Kam − X_ours)` is algebraically sound for cancelling free-`S²⁻` (`Li₂S → argyrodite`) functional/vibration bias, **but**: (1) there is a **`0.094–0.100 eV` omission/mismatch** between `L72` (`+0.07`), `L647` (`−0.28`), `L79` (`g = 0.11`), and `L69` (`ΔG_고온꼴`) due to `β-Li₃PS₄` Li-disorder (not strict double-counting, since `L72` strips `Li₇PS₆` conf. entropy, but an unclosed `0.10 eV` discrepancy in `Li₃PS₄`), (2) it does **not** cancel dopant-specific `M–S` PBE error (`3d¹⁰/4d¹⁰` vs `p/d⁰`), and (3) `X_ours` currently inherits `+0.071 eV/fu` acoustic bias from `§7 A` (P1-1) and `1.53×` coarser `k`-sampling on `Li₂S` (P1-3).
- **Q3 (Decision lines):** Card's 4-phase LP re-derives cleanly (`< 10⁻⁹ eV`), **but TWO sentences fail inside their lines when real phases are added**: (1) **Cl-poor argyrodite `Li_{7-x}PS_{6-x}Cl_x` (`x < 1`) breaks Line ④**, moving it from `−0.53` down to `−0.64..−1.02 eV` and collapsing Region ④ onto Line ⑤ (`−1.30 eV`) as `G'(1) → ε` (P0-2; Cl-rich `Li₅.₅PS₄.₅Cl₁.₅` and `Li₄P₂S₆/Li₂S₂/P₂S₅` do *not* break any line); (2) **partial `MPS₄` precipitation breaks Line ②** in a closed Li-site weighed sample by flipping the buffer from `+4ε` to `−ε` (P0-3).
- **Q4 (Arrangements):** **No — `±0.20 eV` is NOT honest** because Model `(나)` double-counts vacancy entropy on `M_Li` (`+0.22/+0.39/+0.53 eV`), inverting the `q`-trend and missing physically consistent uniform-lattice models for `Zn`, `3+`, and `Ge` (P0-1). Naive Boltzmann weighting of 24–48 relaxed starts is *not* better (omits `ln(Ω_Li/Ω_P)`, caps entropy at `0.275 eV`, basin-capture bias); **thermodynamic integration / MBAR over `§7 B`'s existing `800 → 200 K` MC trajectories** anchored to an indistinguishable-Li lattice gas IS better at essentially the same UMA cost.
- **Q5 (Controls):** `Zn` and `Ge` in other hosts test only gross sign separation, and Gate ⑩ (`D*(Zn) > −0.53`, `D*(Ge) < +0.30`) is so loose that `±0.60 eV` constant bias or wrong-signed `Zn` (`−0.50 eV`) still passes (P2-1). Stronger, **same-host `Li₆PS₅Cl`** controls already in `litdb` are **`Zn²⁺` in `shanbhag2026`** (free-occupancy neutron Rietveld in exact `Li₆PS₅Cl`) and **`Ca²⁺` in `adeli2021`** (`Li₆PS₅Cl`, TOF neutron + NOESY, closed-shell `d⁰`), paired on the P site with **`Si⁴⁺`** (`Minafra 2018`, DOI `10.1039/C7TA08581H`, `Li₆PS₅Br`/`Cl`, `²⁹Si`/`³¹P` NMR + neutron), **`Sb⁵⁺`** (`Zhou 2019`, DOI `10.1021/jacs.9b08357`; `ma2024`/`liu2024`, isovalent `P⁵⁺` analog), or **`Sn⁴⁺`** (`hwang2024` in `Li₆PS₅Cl`, with `Li₄SnS₄` caveat).
- **Q6 (Cell):** **No.** `comp1_V0_k444.xyz` has a polar `Fmm2` doubly-occupied `48h` doublet defect (`+0.68 eV`, P0-5) and `+6.1–6.4%` fixed volume causing asymmetric pressure (`P1-4`); `§7 E`'s 416-atom recipe is broken (`P0-6`), `2×1×1` 104-atom DFT flips cubic dipole symmetry (`P0-6`), and a single 50/50 S/Cl swap misses the `0/1/2-Cl` local cage variance (`P1-5`).
- **Q7 (Stopping after Al & La):** **No.** Stopping when `Al` and `La` both hit the `0.83 eV`-wide Line ③ assumes radius monotonicity across `2p⁶` (`Al`), strongly thiophilic tetrahedral `3d¹⁰/4d¹⁰` (`Ga, In`), and oxophilic `d⁰` (`Y, La`), and can miss `Ga` landing in Line ④ (P1-6). Include **`Ga`** in Stage B before deciding whether to stop.
- **Q8 (Papers):** All `30/30` inline quotes match `litdb/papers/*.md` verbatim (`0` line drift), and the 4 computation papers + `hikima2020` + `lynch2026` + 9 background notes are accurately summarized (tiny slip: `adeli2021:L349` is `Si/Zr`, not `Ge`). **However:** (1) characterizing the 23 non-Härtel experimental papers as formula-assumed understates direct local-structure evidence in 7 of them (`wu2026` Ta EXAFS/XANES, `liu2024` Sb Raman/XANES/NPD, `taklu2021`/`li2025` Cu, `ma2024`/`hwang2024` Sn/Sb Raman, `shanbhag2026` Zn NPD in `Li₆PS₅Cl`, `adeli2021` Ca TOF-NPD in `Li₆PS₅Cl`); (2) key missing literature (metadata verified via web search, original PDFs not inspected): **Minafra et al.**, *J. Mater. Chem. A* 6, 645 (2018), DOI `10.1039/C7TA08581H` (`Si@P` NMR/neutron); **Ohno et al.**, *Chem. Mater.* (2019), DOI `10.1021/acs.chemmater.9b01857` (`Si/Ge/Sn@P`); **Zhou et al.**, *J. Am. Chem. Soc.* (2019), DOI `10.1021/jacs.9b08357` (`Sb@P`); **Adeli et al.**, *Angew. Chem. Int. Ed.* 58, 8681 (2019), DOI `10.1002/anie.201814222` & **Gautam et al.**, *ACS Appl. Energy Mater.* 4, 7309 (2021), DOI `10.1021/acsaem.1c01417` (`Li_{7-x}PS_{6-x}Cl_x` solid-solution thermodynamics); **Schlenker et al.**, *Chem. Mater.* (2020), DOI `10.1021/acs.chemmater.0c02418` (`Li₆PS₅Cl` NPD/PDF/NMR); **Huang et al.**, *Mater. Adv.* (2020), DOI `10.1039/D0MA00115E` (contrary `Al/Si` argyrodite with neutron site occupancy!).
- **Q9 (Amendment 1, `§7 A–F`):**
  - **A (Vibrations): NO** — `3N/(3N−3)` leaves `+0.071 eV/fu` bias on `X_ours` (`−0.178 eV` on `D*`), and `0.5 THz` clamping rewards imaginary modes by `−0.098 eV/mode` (P1-1).
  - **B (Search): PARTIAL** — replacing MD anneals with MC chains and searching the undoped host are good upgrades, **but** `0.68 eV` host lowering can shift `E` & Line ⑤ (P0-5) and 60 moves (`~2.2` moves/Li) still risks correlated trapping (P2-3).
  - **C (Check ①): NO** — replacing `0.20` (entropy) with `√(gap_P² + gap_Li²)` collides two orthogonal error slots (P0-4); two identical-algorithm blocks agreeing tests variance, not bias (as rehearsal `0.02 eV` agreement `0.18 eV` high proved).
  - **D (Check ⑨): PARTIAL** — matching search effort is good, but 1 fixed 50/50 pattern misses local `0/1/2-Cl` cage variance (P1-5).
  - **E (Check ⑧): NO** — mathematically impossible for `Zn²⁺` (`6 < 12`), forces `< 1.8 Å` doublet clashes for `M_P` on any `{1:24}` host, tests a metastable local arrangement rather than `§7 B`'s minimum, cherry-picks frozen candidates, and fails open (P0-6).
  - **F (Start time): OK** (`read only`, operational only — assuming no shared GPU/RAM contention).
- **Q10 (Other P0/P1):** Covered above — notably **P1-3** (reused `b2o3` `Li₂S` `4×4×4` unshifted `1.53×` coarser `Δk` weighted `4×` + `shaken β-Li₃PS₄` `3.01%` cell mismatch) and **P1-4** (fixed-cell `4`-atom `M_P vs M_Li` asymmetric pressure likely tripping `|P| > 2 GPa` on `La_P`/`Y_P`).

---

## 4. Evidence Package Contents (`agy_HA_evidence_2026_12_29.zip`, with `SHA256SUMS`)

- `agy_HA_reply_cascade_metal_site_2026_12_29.md` — this reply
- `baseline_info.json` — verified `e02f324d3` commit & file SHA-256 table
- `probe_q1_q2_q4_thermo.py` / `.out` — stoichiometry, Kam `0.10 eV` gap, `ΔF_배치` 4-submodel reproduction, double-counting proof, Concavity Theorem, host-shift `E` sensitivity, Q4 Boltzmann MC
- `probe_q3_lp_lines.py` / `.out` — exact 4-phase LP verification, Cl-poor/Cl-rich argyrodite solid-solution LP (breaking Line ④), other Li–P–S–Cl phases, closed-system `MPS₄` LP counterexample (breaking Line ②)
- `probe_q9_amendment1.py` / `.out` — quantum harmonic `3N/(3N−3)` & `0.5 THz` bias, `§7 C` `W` collision table, exact `1×1×1 / 2×1×1 / 2×2×2` neutral-dipole lattice sums, Gate ⑩ pass-box counterexamples, `Al–La` non-monotonicity
- `probe_host_structure.py` / `.out` / `_results.json` — `comp1_V0_k444.xyz` `Fmm2` doubly-occupied doublet diagnosis, 3D Ewald energies, `§7 E` `Zn` `C(6,1)=6` & `M_P` `< 1.8 Å` clash counts, S/Cl 36-pattern orbit & shell analysis, fixed-cell pressure estimates
- `probe_refs_settings.py` / `.out` / `_results.json` — `3b` vs `b2o3`/`nd` QE settings, `Li₂S` `Δk` mismatch, `β-Li₃PS₄` cell volume mismatch
- `probe_lit_audit.py` / `.out` / `_results.json` — programmatic `30/30` quote verification and structured audit of all 37 `litdb/papers/*.md` notes
