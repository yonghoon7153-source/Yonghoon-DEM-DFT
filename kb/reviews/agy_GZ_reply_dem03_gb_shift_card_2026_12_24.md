---
title: "agy GZ 회신 (⚑보조) — DEM 요청문 03 · 입계 010 면내 어긋남 카드 (개정 1 · b5fa5d8a6) — NO-GO (비준 보류 · 첫 권고 = 접고 가정이라고 적기) · P0 다섯 (취성 파손이라 평균은 아래쪽 어림이 아니다 · 열린 면의 이완과 나누는 값 · 8 Å 마스크 · 저장 파일의 주기 · 간격 창과 빠진 자리) · P1 다섯 · P2 넷 · Q1–Q9"
date: 2026-12-24
updated: 2026-12-24
tags: [review, dem-request-03, grain-boundary, argyrodite, in-plane-shift, uma, dft, estimand-card, agy, reply, letter]
letter: GZ
track: dem-request-03
channel: agy
kind: reply
status: "수령 2026-12-24 (사용자 붙여 넣음 · 증거 ZIP 18 파일 → kb/reviews/agy_GZ_reply_evidence_2026_12_24/ · ZIP 안 SHA256SUMS 17 일치) · ⚑보조 — Codex 와 같은 무게로 '확인됨' 처리하지 않는다 · 우리 재현 → kb/reviews/claude_GZ_repro_2026_12_24/ · 대조표 → kb/reviews/claude_GZ_reconcile_dem03_gb_shift_card_2026_12_24.md · 카드는 안 고침 · 비준 아님"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GZ_prompt_dem03_gb_shift_card_2026_12_24.md` · 증거 `kb/reviews/agy_GZ_reply_evidence_2026_12_24/` (ZIP sha256 `8f1d0409fd6a75f3…`) · 같은 글에 대한 다른 회신 `kb/reviews/codex_GZ_reply_dem03_gb_shift_card_2026_12_24.md` · 대조표 `kb/reviews/claude_GZ_reconcile_dem03_gb_shift_card_2026_12_24.md`

> 아래는 증거 ZIP 의 회신 원문 그대로다 (영어). 사용자가 같이 붙여 넣은 한국어 요약은 이 글을 줄인 것이라 따로 싣지 않는다.
> 대상은 커밋 `b5fa5d8a6` 의 카드다. 회신은 다른 검토자의 회신을 보지 않았다고 적었다.
> 회신의 판정은 리뷰어의 권고다 (⚑보조). 결정 `D-2026-12-23-dem-req03-gb-inplane-shift` 은 그대로 proposed 이고 계산은 0 건이다.

NO-GO — Do not ratify `db/properties/dem_req03_lpscl_gb_inplane_shift_estimand_2026_12_23.json` (Revision 1) as written.

> **Independent blind review (`agy`) · Baseline commit `b5fa5d8a6` (`b5fa5d8a6e449e9d423d1238f5556e09f0d0f74b`) · Branch `claude/friendly-meitner-lldvar`**
> - Verified target files unchanged between `b5fa5d8a6` and branch HEAD `f57ae2717` (`git diff --name-only` empty).
> - Verified `contact_gap.py` reproduces `out.txt` byte-for-byte (`reproduced`).
> - Blindness & safety compliance: `kb/reviews/` never opened; zero computed separation-work values for `111`/`010`/`110` read or quoted; zero UMA/DFT calculations executed; zero jobs submitted; zero repository edits.
> - Literature transparency: all paper citations in Q8 were verified via web search (titles, authors, venues, years, DOIs, and abstracts/summaries); **original full-text PDF pages were not inspected** (except repository metadata in the card/hub).

---

## 1. Baseline & Target Checksums (`b5fa5d8a6`, `reproduced`)

| File | Bytes | SHA-256 (first 16 hex) |
|---|---:|---|
| `db/properties/dem_req03_lpscl_gb_inplane_shift_estimand_2026_12_23.json` | 18,350 | `65bb65f3f27f99c2` |
| `db/raw/dem_req03_gb_shift_card_check_2026_12_24/contact_gap.py` | 3,702 | `3ce71e6c86393a85` |
| `db/raw/dem_req03_gb_shift_card_check_2026_12_24/out.txt` | 1,109 | `28b3c2413838d638` |
| `db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json` | 34,926 | `0b89dcf422fd273e` |
| `tools/wad/relax_uma_d3.py` | 326,759 | `93e14c8bd9a4d5c4` |
| `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` (§6, §32 read only) | 206,669 | `1f52a3b9efb3f4fc` |

---

## 2. Findings (P0–P2)

### P0 — Ratification Blockers (Conclusion-Inverting)

#### P0-1 (`reproduced`) — DEM pull-off is deep brittle LEFM ($D(\theta) \gg \ell_{\text{cz}}$), so `<W(τ)>` is NOT a valid "lower estimate" for a slightly rotated `0.5 µm` contact
- **Location:** Card `개정_1.묻는_양을_바꾼_까닭` (`L22`), `0_배경` (`L37`), `1_무엇을_원하는가` (`L39`), `3_이_계에서_잘_정의되는가` (`L81`); `kb/projects/dem_request03_lpscl_gb_2026_12_07.md:117-125,978`.
- **Concrete failing case (`probe_q1_mechanics.py`):**
  1. Using hub §6 continuum parameters ($R = 0.5\,\mu\text{m}$, $a = 0.25\,\mu\text{m}$, $E^* = 12.631\,\text{GPa}$, $E' = 2E^* = 25.262\,\text{GPa}$, $K_n = 2E^*/(\pi a) = 32.165\,\text{MPa/nm}$, implied $E = 22.06\,\text{GPa}$, $\nu = 0.356$, $G = 8.13\,\text{GPa}$), DEM's $T_{n,\max} = \sqrt{2 K_n W} = \sqrt{4 E^* W / (\pi a)}$ is **identically** Sneddon's LEFM flat-punch external-crack pull-off stress ($K_I = \frac{\sqrt{\pi}}{2}\bar{\sigma}\sqrt{a}$, $G = K_I^2/E^*$).
  2. For literature $W_f \in [0.37, 0.58]\,\text{J/m}^2$ (hub §6 `L122`) and realistic atomistic cohesive stress $\sigma_{\text{th}} \in [1, 5]\,\text{GPa}$, the Dugdale–Barenblatt cohesive zone length is $\ell_{\text{DB}} = \frac{\pi}{8} E' W / \sigma_{\text{th}}^2 = 0.15\text{–}5.75\,\text{nm}$ (`0.52 nm` at $W = 0.475\,\text{J/m}^2$, $\sigma_{\text{th}} = 3\,\text{GPa}$), giving $a / \ell_{\text{DB}} \approx 480$. The contact is deep in brittle perimeter-singularity fracture, not simultaneous uniform decohesion.
  3. At the card's twist angle $\theta = 0.081^\circ\text{–}0.116^\circ$ (`out.txt:5-6`), the moiré period $D(\theta) = b / (2\sin(\theta/2))$ is **`351–715 nm`** (**`670–1366 × l_DB`**) and spans only `0.70–1.42` periods across the `500 nm` disc. Over 200 random disc phases on `contact_gap.py`'s proxy (`mean = 0.664`, `min = 0.120`), at $\theta = 0.08^\circ$ the disc-mean has `std = 0.131` (`p05 = 0.475`) while the median perimeter minimum (`r ∈ [230, 250] nm`) is **`0.135`**. Because flat-punch $G(a') \propto (a')^{-3}$ increases monotonically as an edge crack grows, advancing `50–75 nm` through a weak perimeter patch amplifies $G$ by **`1.95–2.92×`**, driving unstable brittle pull-off below $\langle W \rangle$.
  4. The variational bound $W_{\text{sep}}^{\text{eq,twist}}(\theta) = 2\gamma_{\text{surf}} - \gamma_{\text{gb}}^{\text{rel}}(\theta) \ge \langle W^{\text{unrel}}(\tau) \rangle$ holds **only** for annealed thermodynamic area-averaged work against an identical open state, and fails in 4 ways here: (i) brittle edge initiation / 2D weak-corridor percolation, (ii) non-variational local lateral relaxation in `freed` without long-range dislocation elastic penalty, (iii) cold-pressed residual elastic strain energy released upon fracture, and (iv) open-surface denominator mismatch (P0-2).
- **Smallest fix:** Remove the `"아래쪽 어림"` (lower-estimate) and twisted-contact fracture claim from `L22, L39, L81, L104, L114`. If kept at all, reframe the estimand strictly as the **0 K thermodynamic $\gamma$-surface penalty** $\Delta\gamma_{\text{gb}}(\tau)$ relative to DEM's actual Stage-2 relaxed $W_{\text{sep}}^{\text{rel}}(0)$ and explicitly list brittle initiation / crack percolation as unmodeled.

#### P0-2 (`reproduced`) — Open-surface relaxation breaks `held ≤ true ≤ freed` bracketing and prevents one within-sweep ratio $g$ from serving DEM's relaxed $W_{\text{sep}}$
- **Location:** Card `개정_1.큰_흠_둘` (`L20`), `1b_설계_선언.이완/열린_상태` (`L48-51`), `2_그것을_재는_양` (`L71`), `3_이_계에서_잘_정의되는가` (`L79-80`), `5_읽는_규칙` (`L104-105`), `7a` (`L114`); hub §6 (`L113`).
- **Concrete failing case (`probe_q3_q4_bracketing.py`):**
  1. Writing $\Delta\gamma_{\text{gb}}^s(\tau) = [E_s(\tau) - E_s(0)]/A$, each sweep computes
     $$g_s(\tau) = 1 - \frac{\Delta\gamma_{\text{gb}}^s(\tau)}{W_s(0)}, \qquad \frac{1 - g_{\text{freed}}(\tau)}{1 - g_{\text{held}}(\tau)} = \frac{\Delta\gamma_{\text{gb}}^{\text{freed}}(\tau)}{\Delta\gamma_{\text{gb}}^{\text{held}}(\tau)} \cdot \frac{W_{\text{held}}(0)}{W_{\text{freed}}(0)}.$$
     Because free surfaces reconstruct far more in 3D than the already-DFT-relaxed `010_0.25` bound GB, $W_{\text{freed}}(0) < W_{\text{held}}(0)$. Whenever $\Delta\gamma_{\text{gb}}^{\text{freed}}/\Delta\gamma_{\text{gb}}^{\text{held}} > W_{\text{freed}}(0)/W_{\text{held}}(0)$, **`g_freed < g_held`**, inverting the card's assumed ordering. Example: $W_{\text{held}}(0) = 0.80$, $W_{\text{freed}}(0) = 0.45$, $\Delta\gamma_{\text{gb}}^{\text{held}} = 0.30$, $\Delta\gamma_{\text{gb}}^{\text{freed}} = 0.25\,\text{J/m}^2$ gives **`g_held = 0.625 > 0.5 > 0.444 = g_freed`**.
  2. For the same bound penalty $\Delta\gamma_{\text{gb}}(\tau)$, rigid- vs relaxed-denominator ratios obey $g_{\text{rel}}(\tau) = 1 - [W_{\text{rig}}(0)/W_{\text{rel}}(0)](1 - g_{\text{rig}}(\tau))$. At $g_{\text{rig}} = 0.65$ and $W_{\text{rig}}(0)/W_{\text{rel}}(0) = 1.6$ (typical for ionic surface relaxation), $g_{\text{rel}} = 0.440 < 0.5$. Since DEM's primary input (`hub §6 L113`) is **fully relaxed** $W_{\text{sep}}$, normalizing `held` by its in-plane-frozen open state $W_{\text{held}}(0)$ tests the wrong denominator and systematically overstates $g_{\text{held}}$.
- **Smallest fix:** Report the shift penalty $\Delta\gamma_{\text{gb}}(\tau)$ directly and normalize **every** sweep by a single DEM-consistent relaxed open-state reference $W_{\text{sep}}^{\text{rel}}(0)$ (Stage-2 relaxation protocol), rather than mixing an inflated $z$-only open surface into `g_held`.

#### P0-3 (`reproduced`) — Hard `8.0 Å` freed mask severs 2 covalent $\text{PS}_4^{3-}$ tetrahedra AND allows cheap shear escape of $\tau$ with zero survival gate
- **Location:** Card `1b_설계_선언.이완.푼_훑기` (`L49`), `T7_구속` (`L93`); `db/raw/dem_req03_gb_shift_card_check_2026_12_24/contact_gap.py:17,50-51`; `out.txt:10`.
- **Concrete failing case (`probe_structure_ps4.py`, `probe_q3_q4_bracketing.py`):**
  1. In `010_0.25.json` (`c = 44.3170 Å`, 12 intact $\text{PS}_4^{3-}$ tetrahedra with all 48 P–S bonds in `[1.999, 2.096] Å`, none crossing `z = 0/c` or `z = c/2`), the hard `8.0 Å` mask (`z < 8` or `z > c - 8`, 58 atoms = `Li28 P4 S22 Cl4`, including `18` tetrahedral S for only `4` P) **slices through 2 covalent $\text{PS}_4^{3-}$ tetrahedra**:
     - `P#75` (`z = 9.3799 Å`, pinned in $xy$) covalently bonded at **`2.0629 Å`** to `S#95` (`z = 7.6554 Å`, freed in 3D), while its other 3 S (`S#94, S#101, S#103`) are pinned in $xy$.
     - `P#80` (`z = 34.9323 Å`, pinned in $xy$) covalently bonded at **`2.0623 Å`** to `S#126` (`z = 36.6478 Å`, freed in 3D), while its other 3 S (`S#127, S#130, S#132`) are pinned in $xy$.
     Lateral relaxation of the freed layer bends/tears these two P–S bonds at the artificial constraint wall, adding spurious covalent strain to `E(τ)`.
  2. Simultaneously, continuum shear energy across two `8 Å` slabs ($G = 8.13\,\text{GPa}$, $U_{\text{shear}}/A = G(\delta u)^2/(4h)$) is only **`0.025 J/m²`** for $\delta u = 1.0\,\text{\AA}$ and **`0.102 J/m²`** for $\delta u = 2.0\,\text{\AA}$ (`0.076 J/m²` to undo half the median Wigner–Seitz shift $|\tau|_{\text{WS}} = 3.46\,\text{\AA}$ on the 54-point grid) — far below steric anion-clash penalties. Because `T7` (`L93`) checks only the 98 constrained atoms, the freed 58-atom slab can shear back toward `(0, 0)` (or nucleate a slip step at `z ≈ 8 Å`) while passing every gate.
- **Smallest fix:** Change the cutoff from `8.0 Å` to **`7.5 Å`** (exact `52` stoichiometric atoms = `26 + 26` = `4 × Li₆PS₅Cl`: `Li24 P4 S20 Cl4`, `Q = 0`, **`0` split $\text{PS}_4$**, clean `0.26 Å` layer gap at `[7.397, 7.655]` / `[36.648, 36.938] Å`) or group whole $\text{PS}_4^{3-}$ units. Add mandatory gates for (a) layer-resolved `P/S/Cl` in-plane COM shift retention $\tau_{\text{eff}}$ vs $\tau$ and max slip across the constraint wall (`< 0.5 Å`), (b) $\text{PS}_4$ bond (`[1.85, 2.30] Å`) and angle integrity, and (c) cross-GB $\text{Li}^+$ hop tracking.

#### P0-4 (`reproduced`) — `relax_masked` hardcodes `pbc=(True, True, False)` on `relaxed.extxyz`, silently breaking cross-edge-GB `T6` distance checks
- **Location:** `tools/wad/relax_uma_d3.py:2876` (`at.set_constraint(); at.calc = None; at.set_pbc((True, True, False))`); Card `8_비용.도구` (`L126`), `T6_빠진_자리` (`L92`).
- **Concrete failing case (`probe_relax_masked.py` Test A):** Executing verbatim `relax_masked` on 3D-periodic shifted `010_0.25` at `ij = (1, 3)` (`e = 0`), where `Li#66` (`z = 44.030 Å`) and `Li#5` (`z = 0.290 Å`) clash across the edge GB at **`0.6697 Å`**, writes `pbc = [True, True, False]` into `relaxed.extxyz`. Any downstream `T6` reader that trusts `atoms.pbc` computes `get_all_distances(mic=True).min() = 1.9989 Å` and **falsely passes `T6`** (`1.5 Å` threshold), completely missing the cross-GB overlap! Restoring `pbc = (True, True, True)` immediately exposes the `0.6697 Å` clash.
- **Smallest fix:** Preserve the input `atoms.get_pbc()` when saving `relaxed.extxyz` in `relax_masked` (or introduce an explicit `save_pbc` parameter defaulting to input `pbc`), and enforce `atoms.set_pbc((True, True, True))` in every reader/checker for the shift workflow.

#### P0-5 (`reproduced`) — Spacing-scan local-minimum & clash traps, broken `T6` `0/1` bounds, and missing `(0,0)` / `open` validity gates
- **Location:** Card `개정_1.작은_것` (`L24, L26`), `1b.법선_간격` (`L46`), `2_그것을_재는_양` (`L71`), `T5_간격` (`L91`), `T6_빠진_자리` (`L92`), `5_읽는_규칙` (`L107`).
- **Concrete failing cases (`probe_q5_q6_stats.py`, `probe_symmetry_grid.py`):**
  1. **Rigid clash launched into FIRE:** On the actual `6 × 9 = 54` grid (`010_0.25.json`), `10/54` sites have `< 1.5 Å` overlaps at `e = 0.00 Å` (worst `0.6697 Å` `Li#66–Li#5`, cleared across all 54 sites at `e = 0.8841 Å`). Because `L46` takes `e_rigid ± 0.50 Å` around the lowest unskipped rigid `e`, **`7/54 (13.0%)`** positions feed rigid `< 1.5 Å` overlaps (down to **`1.1293 Å`**) directly into FIRE, risking exploded forces or $\text{PS}_4$ rupture.
  2. **`freed` wide-gap trap:** **`12/54 (22.2%)`** positions have rigid anion gap $\ge 1.25\,\text{\AA}$, pushing the 5-point window entirely above `e = 0.50 Å`. In `freed`, where anions can dodge laterally so the true bound minimum sits near `e = 0.0–0.5 Å`, forming any shallow reconstructed local minimum inside `[1.25, 2.25] Å` stops `T5` from ever extending downward (or triggers costly cascading `-0.25 Å` steps).
  3. **Broken `T6` `0/1` worst-case imputations:** `L71` does not clamp $W(\tau) \ge 0$, so repulsive shifted structures can have $g(\tau) < 0$. Counterexample (`g_obs = 0.58`, `δ = 0.04`, `k = 3` missing): `g = 0` gives `0.5478 - 0.04 = 0.5078 ≥ 0.5` (**false `'가'`**), whereas true missing `g = -0.5` gives `0.5200 - 0.04 = 0.4800 < 0.5`. Conversely, when `g_max > 1` (explicitly anticipated at `L107`), `g_obs = 0.41`, `δ = 0.04`, `k = 3`: `g = 1` gives `0.4428 + 0.04 = 0.4828 < 0.5` (**false `'나'`**), whereas true missing `g = 1.5` gives `0.4706 + 0.04 = 0.5106 ≥ 0.5`.
  4. **Missing `(0,0)` / `open` / $W(0) \le 0$ gate:** No rule stops the card if `open` or `(0, 0)` fails `T4`/`T5`/`T6` or yields $W(0) \le 0$.
- **Smallest fix:** (a) Skip `d_min < 1.5 Å` on the relaxation launch window too, and seed `freed` from both `e_rigid` and a soft-expanded close contact (`e = 0.5, 1.0 Å`) rather than trusting `e_rigid ± 0.50`; (b) physically clamp $W_{\text{eff}}(\tau) = \max(W(\tau), 0)$ for all points so `g = 0` is a true lower bound, and use `max(1.0, g_max_obs)` for the `'나'` upper bound; (c) add an explicit fatal gate requiring `open` and `(0, 0)` to pass all checks with $W(0) > 0$.

---

### P1 — Major Validation, Code & Protocol Defects

#### P1-1 (`reproduced`) — 8-point DFT check (`D1`) is blind to `max g` (`96.7%` miss) and worst-5 sites (`79.7%` miss), omits forces, and pools `δ` across sweeps
- **Location:** Card `1b.DFT` (`L53`), `D1_DFT_대조` (`L94-101`), `5_읽는_규칙.공개_구조_자리` (`L107`).
- **Concrete failing case (`probe_q5_q6_stats.py`):**
  1. Checking only `{#6, #27}` per sweep misses 2 UMA overbinding spikes (`+0.35`, creating a false `max g > 1.1` headline under `L107`) **`96.69%`** of the time, and misses `±0.40` OOD errors on the 5 most strained sites (`#1–#5`) **`79.66%`** of the time (20,000-trial MC).
  2. Pooling `δ` across both sweeps (`L97`) lets noisy `held` (`sd = 0.12`) kill an accurate `freed` sweep (`sd = 0.03`, `δ_freed ≤ 0.08`) **`37.4%`** of the time and inflates median `δ` from `0.032` to `0.127`.
  3. Turning off forces (`힘 계산 없음`, `L53`) discards `max |F_DFT|` on UMA-relaxed structures; systematic DFT geometry errors can cancel unpredictably between bound and open single points while hiding wrong equilibrium spacings $e^*$. Meanwhile, absolute `|ΔW| ≤ 0.05 J/m²` (`L96`) amplifies to `|Δg| = 0.176–0.300` at $W(0) = 0.30\text{–}0.475\,\text{J/m}^2$ when numerator and denominator errors oppose.
  4. Omitting vdW dispersion (PBE-no-D3, `L53`) alters $g$ at widened gaps ($e = 1.0\text{–}1.5\,\text{\AA}$): with Israelachvili $d_0 = 0.165\,\text{nm}$ and $A_H = 100\text{–}200\,\text{zJ}$, $W_{\text{vdW}}(1.5\,\text{\AA})/W_{\text{vdW}}(0) = 0.274$, shifting weak wide-gap sites (`g_PBE = 0.10`) up by `+0.031..+0.053` and mid sites (`0.55`, $e = 1.0\,\text{\AA}$) down by `-0.029..-0.049`.
- **Smallest fix:** Unpool `δ` per sweep; include **`max g`** and **`#1` worst** in `D1`; enable `tprnfor = .true.` (gate `max |F_DFT|` on free DOFs) or add a 2-point `e* ± 0.25 Å` DFT spacing bracket on 1 shifted point; note PBE-no-D3 gap-dependent vdW bias explicitly in `7a`/`7b`.

#### P1-2 (`reproduced`) — Zero $z$-COM pin (`fixed=[]`) + boundary `Li#5` at `z = 0.2898 Å` crashes `gb_rigid_separation.dip_region()`
- **Location:** `tools/wad/relax_uma_d3.py:2840-2850`; `tools/wad/gb_rigid_separation.py:743-750`; Card `1b.이완/열린_상태` (`L48-51, L53`).
- **Concrete failing case (`probe_structure_ps4.py`, `probe_relax_masked.py` Tests B2–B3):** In `010_0.25.json`, `Li#5` sits only **`0.2898 Å`** above `z = 0` (`Li#66` sits `0.2871 Å` below `c`). Passing `fixed = []` leaves a zero-frequency $z$-translation mode in FIRE. If cleaved bottom-surface `Li#5` relaxes outward into the 10 Å vacuum by `> 0.29 Å` (strictly $\sum F_z = 0$, Test B2: `z = -0.1260 Å`) or if a tiny MLIP force-sum residual (`-0.005 eV/Å < fmax`, Test B3: `-0.164 Å` in 49 steps) drifts the slab across `z = 0`, `gb_rigid_separation.dip_region()` immediately raises `ValueError: 핵 z [-0.126, 44.033] 가 셀 [0, 54.317) 밖`. Naively wrapping coordinates puts `Li#5` at `z ≈ 54.3 Å` and shrinks the apparent vacuum to `0.65 Å`.
- **Smallest fix:** Fix 1 bulk-interior P atom (`FixAtoms`) or constrain $z$-COM during relaxation, and shift the open slab by `+5 Å` along $z$ before relaxation / `dip_region` construction so the slab sits cleanly inside `[5.3, 49.0] Å`.

#### P1-3 (`reproduced`) — Unwrapped cell tilt (`13.7°–15.7°`) breaks `gb_rigid_separation.geometry()`, tilts the QE `k`-mesh by `0.41 |b3|`, and conflicts with `write_input()`
- **Location:** Card `1b.어긋나게_하는_법/면내_격자/DFT` (`L44-45, L53`), `T2/T3` (`L88-89`); `tools/wad/gb_rigid_separation.py:242-246,265,790`; `tools/wad/gb_theta_uma.py:207,2889`.
- **Concrete failing case (`probe_symmetry_grid.py` Sec 4, `probe_relax_masked.py` Test E):**
  1. Unwrapped `τ = (i/6)t1 + (j/9)t2` reaches $\|\tau\| = 10.831\,\text{\AA}$ → **`13.734°`** $\mathbf{c}'$ tilt (`T2` `t1 + t2` gives `15.678°`; `max τ + t1 + t2` gives `27.701°`). This tilts reciprocal vectors $\mathbf{b}_1, \mathbf{b}_2$ by `11.5°–12.8°` and introduces `max |k_z|/|b_3| = 0.414` on the `2 × 3 × 1` MP mesh (`b_3` stays $\parallel \hat{z}$). Wrapping $\tau$ to the Wigner–Seitz cell (`[-0.5, 0.5)²` in `(t1, t2)`) cuts max $\|\tau\|$ to **`5.689 Å`** (`7.315°` tilt) and cuts `max |k_z|/|b_3|` **3.5×** to **`0.117`**.
  2. `gb_rigid_separation.geometry()` (`L243-244`) rejects any tilted $\mathbf{c}'$ (`ValueError: c 가 a·b 면에 수직이 아니다 — 거부`), and `write_input()` (`L265`) hardcodes `tprnfor = .true.` (must strip as in `gb_theta_uma.py:207,2889` if forces stay off). Also `T3` (`L89`) must explicitly state UMA-only for `τ ≠ 0` open states because QE `dipfield` (`edir = 3`) expects orthogonal `a_3` (`tau = 0` DFT open state is verified orthogonal with `emaxpos = 0.89877`, `eopreg = 0.01841`, `c_open/c = 1.2256 ≈ 1.23`).
- **Smallest fix:** Wrap all shifts $\tau$ into the Wigner–Seitz cell (`[-0.5, 0.5)²` in `(t1, t2)`), declare a dedicated tilted-cell QE writer for the shifted bound SCF points, and explicitly scope `T3` (`τ ≠ 0` open check) to UMA only.

#### P1-4 (`reproduced`) — `6 × 9` quadrature error is ~`5–7×` larger than `0.005` on ionic/sharp surfaces, and off-grid peak attenuation breaks `max g ≤ 1.1`
- **Location:** `contact_gap.py:45-49`, `out.txt:7-9`; Card `개정_1.작은_것` (`L29`), `1b.면내_격자` (`L45`), `5_읽는_규칙.공개_구조_자리` (`L107`).
- **Concrete failing case (`probe_symmetry_grid.py` Sec 3, `probe_symmetry_followup.py` Sec 4–6, `probe_q5_q6_stats.py` Sec 5):**
  1. All `54/54` grid points are crystallographically irreducible (`010_0.25` exact space group is $P1$; inversion maps $\tau \to +\tau$, while glide/screw swap edge $\leftrightarrow$ middle GB; `max |gap(+τ) - gap(-τ)| = 1.991 Å`).
  2. `contact_gap.py`'s `0.005` error relies on a very smooth proxy `exp(-clip(gap, 0, None))`. On a screened-Coulomb + Born–Mayer ionic proxy built on actual `010_0.25.json` coordinates (`24×34` ref), `6 × 9` has `max|mean_err| = 0.0239` (**~5× larger**, `p10_err = +0.0517`); on sharp coherent wells / branch jumps, error reaches **`0.0318–0.0353`** (**~6–7× larger**), unbudgeted in `δ`.
  3. On `6 × 9` (`1.18 × 1.12 Å`), worst-case off-grid distance is **`0.8105 Å`**. A true better-registered peak `g_peak = 1.25` (above `g_bg = 0.50`) at a cell midpoint is attenuated to **`0.60–1.04`** (Gaussian) and **`0.60–0.83`** (cusp) for $\sigma = 0.4\text{–}1.0\,\text{\AA}$ — **always `< 1.1`**, falsely concluding `(0, 0)` is near-optimal under `L107`.
- **Smallest fix:** Budget quadrature error (~`0.02–0.03`) or keep `12 × 17` (`max|mean_err| = 0.0036` on the ionic proxy) if one sweep is dropped; downgrade `L107` to `"grid-sampled max g (spacing 1.15 Å)"` or refine locally around top-3 grid points.

#### P1-5 (`reproduced`) — Very wide undecided `'다'` zone (`0.376`) and post-result degrees of freedom in `T4`, `T6`, `D1`, and `open` minima
- **Location:** Card `1b.열린_상태` (`L51`), `T4_안쪽_입계` (`L90`), `T6_빠진_자리` (`L92`), `D1.점` (`L95`), `5_읽는_규칙` (`L103-106`).
- **Concrete failing case (`probe_q5_q6_stats.py` Sec 1):**
  1. At max allowed `δ = 0.15` and `k = 3` missing (`3/54 = 5.56%`, contradicting `"셋 (5 %)"` at `L92`), `'나'` requires $\bar{g}_{\text{obs}} < 0.3118$ and `'가'` requires $\bar{g}_{\text{obs}} \ge 0.6882$ — an undecided `'다'` band of width **`0.3765`** (`[0.312, 0.688)`), and *both* sweeps must clear it.
  2. Post-result DOFs: `T4` (`L90`) omits pair cutoff radius and species scope (mobile `Li` vs rigid `P/S/Cl`); `D1.점` (`L95`) omits even-$N$ (`54`) median selection rule, tie-breaking, and replacement if rank 6 or median is missing or equals `(0, 0)`; `L51` relies on a single unperturbed FIRE trajectory for `freed` open surfaces, risking metastable reconstruction trapping that biases all 54 $g(\tau)$ values.
- **Smallest fix:** Specify `T4` explicitly on `P–S/Cl/P` pairs within a fixed cutoff (e.g. `4.0 Å`), fix `T6` label to `≤ 2 (3.7%)` or `≤ 3 (5.6%)`, define deterministic order-statistic selection rules for `D1` (over completed non-`(0,0)` points), and run 2–3 rattled seeds for the `freed` open state taking the lowest energy.

---

### P2 — Hygiene, Diagnostics & Cost Accuracy

- **P2-1 (`reproduced`, `tools/wad/relax_uma_d3.py:2867`):** `at.get_forces()` uses ASE default `apply_constraint=True`, **silently zeroing** `Fx, Fy` on all `lateral` atoms in `raw_result.json["forces_final_eV_A"]` (Test C: true `[+2.5, -1.7, 0]` saved as `[0, 0, 0]`), erasing lateral shear-force diagnostics (`apply_constraint=False` needed for archival forces).
- **P2-2 (`reproduced`, `tools/wad/relax_uma_d3.py:2889-2896`):** Hardcodes `"schema": "wad_agc_li_relax_raw/v1"` and `agc_li` warning, and omits `init_sha256`, `calc_fingerprint`, `exec_fingerprint`, `ps4_intact`, `min_dist_A`, and `trajectory`.
- **P2-3 (`reproduced`, `contact_gap.py:16`):** `R` (`i, j ∈ [-3, 3]`) has zero safety margin on `6×9`/`12×17`/`T2@(0,0)` (`max |i|,|j| = 3`) and fails on `tau + t1 + t2` for nonzero grid $\tau$ (`max |dr| = 8.237 Å`, needs `[-5, 5]`).
- **P2-4 (`read only`, Card `L104-105, L114, L124`):** Output templates hard-code `g_held < g_freed` (which can invert under P0-2), and the DFT time estimate (`13–16 h`, `L124`) ignores that tilting $\mathbf{c}'$ breaks spatial symmetries in QE (potentially increasing IBZ $k$-points up to `~2×` on the 4 shifted bound SCF runs, plus `β = 0.1` retries).

---

## 3. Short Answers to Q1–Q9

- **Q1 (Main question):** **No.** For DEM's `0.5 µm` disc, $T_{n,\max} = \sqrt{2 K_n W} = \sqrt{4 E^* W / (\pi a)}$ is already the exact Sneddon LEFM flat-punch pull-off law with $a / \ell_{\text{DB}} \approx 480$. At $\theta = 0.08\text{–}0.12^\circ$, the moiré period $D(\theta) = 351\text{–}715\,\text{nm}$ is `670–1366 ×` the atomistic cohesive zone length (`~0.52 nm`) and spans only `~1` period across the disc. The thermodynamic variational inequality $W_{\text{sep}}^{\text{eq,twist}} \ge \langle W^{\text{unrel}} \rangle$ is **not** a lower bound on contact pull-off when: (1) a brittle edge crack nucleates at a weak perimeter patch (`G(a') ∝ a'⁻³` drives unstable rupture), (2) a crack percolates along connected weak dislocation corridors in 2D, (3) `freed` relaxes locally without long-range dislocation shear energy, (4) cold-pressed residual stress lowers $W$, or (5) open-state denominators differ. When failure initiates at a weak patch rather than simultaneously, **crack initiation** is governed by local $W_{\min}$ (perimeter weak-patch toughness), whereas **steady propagation across many periods** ($\theta \gtrsim 1^\circ$) is governed by the homogenized effective toughness $G_c^{\text{eff}}$ (Gao–Rice / Xia–Ponson / Hossain–Bourdin–Bhattacharya) — which is NOT simply $\langle W \rangle$ (1D pinning pushes $G_c^{\text{eff}} \to W_{\max}$, while 2D weak-corridor percolation and edge nucleation pull it down toward $W_{\min}$).
- **Q2 (Denominator):** Dividing by `W(published)` **is** the right algebraic match for testing DEM's `0.5 × W_published` sensitivity — **only** if `W(published)` uses DEM's actual Stage-2 relaxed denominator and passes explicit validity/`W(0) > 0` gates (both currently missing). If a shifted position gives $g > 1.1$, the card still tells you Xie's Ewald-selected registry is metastable, *provided* DFT verifies `max g` (currently unchecked!) — but `g(τ)` is then systematically inflated and `T6`'s `g = 1` upper-bound imputation breaks.
- **Q3 (Two sweeps):** **No — `held` and `freed` do NOT bracket the true ratio $g$.** Open-surface 3D relaxation shrinks $W_{\text{freed}}(0) < W_{\text{held}}(0)$, which can invert `g_freed < g_held` across `0.5` (P0-2). Simultaneously, **`8 Å` is the wrong depth**: on `010_0.25.json` it cuts 2 covalent $\text{PS}_4^{3-}$ tetrahedra (`P#75–S#95`, `P#80–S#126`), whereas **`7.5 Å`** gives exact stoichiometric `52` atoms (`4 × Li₆PS₅Cl`, `0` split $\text{PS}_4$). Yes, `freed` can trivially undo $\tau$ locally: shearing two `8 Å` slabs by `1.0–2.0 Å` costs only `0.025–0.102 J/m²`. To prove $\tau$ survived, check: (1) layer-resolved lateral COM displacement $\Delta\mathbf{r}_{xy}(z)$ of the rigid `P/S/Cl` framework across all 4 $\text{PS}_4$ layers near `z = 0` (retained $\tau_{\text{eff}}$ vs $\tau$, and max slip across `z = ±7.5 Å` `< 0.5 Å`), (2) $\text{PS}_4$ bond/angle preservation, and (3) cross-GB $\text{Li}^+$ hop count.
- **Q4 (Open state):** Using one open state per sweep is thermodynamically fair *only* if `open` reaches the global stoichiometric free-surface ground state (risky with a single unperturbed `freed` FIRE run) and bound relaxation preserves half-slab stoichiometry. **No — one within-sweep ratio $g$ CANNOT serve both rigid and relaxed DEM $W$:** for the same bound shift penalty $\Delta\gamma_{\text{gb}}(\tau)$, $g_{\text{rel}} = 1 - [W_{\text{rig}}(0)/W_{\text{rel}}(0)](1 - g_{\text{rig}})$, which flips `0.65` (pass) to `0.44` (fail) at a realistic `1.6×` surface-relaxation ratio. Because DEM uses relaxed $W_{\text{sep}}$ (`hub §6 L113`), `held`'s `W_held(0)` denominator is mismatched.
- **Q5 (DFT comparison):** **Yes, it misses critical errors:** `96.7%` miss rate on `max g` overbinding spikes (despite `L107` making a claim on `max g`), `79.7%` miss rate on worst-5 strained sites (`#1–#5`), no `tprnfor` force check on UMA geometries, no DFT spacing check, and pooled `δ` allowing `held` to kill an accurate `freed` sweep `37.4%` of the time. **Cheapest fix (same 6–8 SCF budget):** unpool `δ`, turn on `tprnfor = .true.` (gate free-DOF `max |F_DFT|`), include **`max g` and `#1` worst** (if running 1 primary sweep: `{open, (0,0), #1, #6, median, max g}` = 6 SCF), plus a 2-point `e* ± 0.25 Å` spacing check on 1 shifted point (`+2` SCF).
- **Q6 (Reading rule & 0/1 imputation):** The combined rule (`both sweeps`, `pooled δ ≤ 0.15`, `k ≤ 3`) is **structurally miscalibrated**: at max allowed tolerances the undecided `'다'` zone is `[0.312, 0.688)` (width `0.376`), AND `held` + `freed` don't bracket (P0-2). The `0` / `1` missing-position rules are **not valid worst-case bounds** without fixing the formula: unclamped negative $W(\tau) < 0$ breaks `g = 0` for `'가'`, and `g_max > 1` breaks `g = 1` for `'나'` (P0-5). Clamp $W_{\text{eff}} = \max(W, 0)$ for all points and use `max(1.0, g_max_obs)` for `'나'`.
- **Q7 (Worth doing?):** **Primary recommendation: DROP and state the registry assumption explicitly.** Spending ~45+ GPU-h (`1–2+` days) on one symmetric `{110}` inversion twin cannot bound brittle pull-off of general cold-pressed pellet contacts, has an oversized inconclusive band, and targets a uniform `×0.5` factor to which DEM's headline random/uniform strength ratio (`≈ 0.70`, `hub §6 L121`) is already invariant. **Secondary option (only if you specifically want a Xie-registry / γ-surface check):** shrink and redesign (~15–20 GPU-h) into a **single stoichiometric `7.5 Å`-freed thermodynamic $\gamma$-surface check** (normalized by DEM's Stage-2 relaxed $W_{\text{sep}}^{\text{rel}}(0)$, Wigner–Seitz wrapped $\tau$, clamped $W_{\text{eff}} \ge 0$, `τ`-survival + $\text{PS}_4$ gates, `pbc` + $z$-pin fixed, and 6–8 DFT points including `#1` and `max g` with forces).
- **Q8 (Literature — read first; all DOIs/metadata verified via web search, original full-text pages not inspected):**
  1. **Sulfide / halide solid-electrolyte GBs & γ-surface / rigid-shift scans:**
     - *Start here (ionic GBs & argyrodites):* **W. Xie et al.**, *Adv. Energy Mater.* **14**(17), 2304230 (2024), DOI `10.1002/aenm.202304230` (source of `010_0.25` and Ewald shift screening); **J. A. Quirk & J. A. Dawson**, *Adv. Energy Mater.* **13**, 2301114 (2023), DOI `10.1002/aenm.202301114` (solid-electrolyte GB design principles across $\text{Li}_3\text{PS}_4$, $\text{Li}_3\text{InCl}_6$, $\text{Li}_3\text{OCl}$); **M. Sadowski & K. Albe**, *Adv. Mater. Interfaces* (2024), DOI `10.1002/admi.202400423` ($\text{Li}_6\text{PS}_5\text{Br}$ GB misorientation & anion disorder); **Y. Ou et al.**, *Phys. Rev. Materials* **8**, 115407 (2024), DOI `10.1103/PhysRevMaterials.8.115407` ($\text{Li}_6\text{PS}_5\text{Cl}$ GB MLIP).
     - *DFT γ-surface & work-of-separation methodology:* **D. Scheiber et al.**, *Acta Mater.* **88**, 180–189 (2015), DOI `10.1016/j.actamat.2014.12.053` and *Modelling Simul. Mater. Sci. Eng.* **24**, 035013 (2016), DOI `10.1088/0965-0393/24/3/035013`; review *Appl. Phys. Rev.* (2024), DOI `10.1063/5.0185906`.
  2. **Low-angle twist boundaries, ionic twist instability & work of separation:**
     - *Must-read for ionic crystals:* **P. W. Tasker & D. M. Duffy**, *"On the structure of twist grain boundaries in ionic oxides"*, *Philos. Mag. A* **47**(6), L45–L48 (1983), DOI `10.1080/01418618308243118` (shows why like-ion repulsion destabilizes unrelaxed/stoichiometric twist GBs in ionic crystals!).
     - *Foundations & cohesive curves:* **W. T. Read & W. Shockley**, *Phys. Rev.* **78**, 275–289 (1950), DOI `10.1103/PhysRev.78.275`; **A. P. Sutton & R. W. Balluffi**, *Interfaces in Crystalline Materials* (Oxford Univ. Press, 1995); **R. Janisch, N. Ahmed & A. Hartmaier**, *Phys. Rev. B* **81**, 184108 (2010), DOI `10.1103/PhysRevB.81.184108`; **M. T. Ahmed et al.**, *Mech. Mater.* **190**, 104903 (2024), DOI `10.1016/j.mechmat.2023.104903` (bicrystallography + γ-surface Frenkel–Kontorova twist dislocation networks).
  3. **Heterogeneous fracture toughness / cohesive zone / DEM treatment of spatial $W(x, y)$:**
     - *Must-read first:* **M. Z. Hossain, C.-J. Hsueh, B. Bourdin & K. Bhattacharya**, *"Effective toughness of heterogeneous media"*, *J. Mech. Phys. Solids* **71**, 15–32 (2014), DOI `10.1016/j.jmps.2014.06.002`; **S. Xia, L. Ponson, G. Ravichandran & K. Bhattacharya**, *"Toughening and Asymmetry in Peeling of Heterogeneous Adhesives"*, *Phys. Rev. Lett.* **108**, 196101 (2012), DOI `10.1103/PhysRevLett.108.196101`; **H. Gao & J. R. Rice**, *J. Appl. Mech.* **56**, 828–836 (1989), DOI `10.1115/1.3176178`.
- **Q9 (Other P0/P1):** Covered above — the three biggest non-obvious catches are **P0-3** (`8 Å` cuts 2 covalent $\text{PS}_4^{3-}$ tetrahedra; fix = `7.5 Å`, 52 stoichiometric atoms), **P0-4** (`relax_masked:2876` strips `z`-PBC on saved `relaxed.extxyz`, masking a `0.67 Å` cross-GB clash as `2.00 Å`), and **P1-2 / P1-3** (`fixed=[]` + `Li#5` at `z = 0.29 Å` crashes `dip_region()`, while unwrapped `13.7°` cell tilt breaks `gb_rigid_separation.geometry()` and tilts the QE `k`-mesh by `0.41 |b3|`).

---

## 4. Evidence Package Contents

All scripts and reproduced outputs are bundled in `agy_GZ_evidence_2026_12_24.zip` with `SHA256SUMS`:
- `agy_GZ_reply_lpscl_gb_inplane_shift_2026_12_24.md` — this reply
- `baseline_info.json`, `contact_gap_repro.txt` — baseline `b5fa5d8a6` checksums & byte-exact `contact_gap.py` reproduction
- `probe_q1_mechanics.py` / `.out` — DEM LEFM identity, $\ell_{\text{cz}}$ vs $D(\theta)$, finite-disc sampling, flat-punch instability
- `probe_q3_q4_bracketing.py` / `.out` — denominator amplification, bracketing inversion, `8 Å` vs `7.5 Å` shear escape, rigid-vs-relaxed $g$ mismatch
- `probe_q5_q6_stats.py` / `.out` — `'다'` undecided widths, `T6` `0/1` counterexamples, 20,000-trial `D1` Monte Carlo, vdW gap sensitivity, 54-grid traps
- `probe_structure_ps4.py` / `out_structure_ps4.txt` — `010_0.25.json` lattice, unimodular `(t1, t2)`, 12 $\text{PS}_4^{3-}$ analysis, 2 severed tetrahedra at `8 Å` vs `0` at `7.5 Å`, slab dipole
- `probe_symmetry_grid.py` / `out_symmetry_grid.txt` & `probe_symmetry_followup.py` / `out_symmetry_followup.txt` — $P1$ symmetry proof (54/54 irreducible), all-species overlaps, cell-tilt & $k$-mesh distortion, physical/analytic quadrature & off-grid peak attenuation
- `probe_relax_masked.py` / `out_relax_masked.txt` — live tests of verbatim `relax_uma_d3.py:relax_masked` (`pbc=(T,T,F)` clash masking, `dip_region` crash, zeroed lateral forces, `gb_rigid_separation.geometry` rejection)
