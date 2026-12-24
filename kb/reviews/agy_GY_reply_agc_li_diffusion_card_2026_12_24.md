---
title: "agy GY 회신 (⚑보조) — Ag–C 리튬 확산 카드 초안 (bd1c70d1c) — NO-GO (비준 보류) · P0 여덟 (확장할 도구 · 메모리 기준 셀 · 작은 셀 보정과 (111) 면의 조성 · 셀 종횡비 · E_perc 의 이어짐 · 중간 상태의 전위 창 · 분산 없는 PBE 를 거부권으로 쓴 규칙 · 0 단계 대조의 설정) · P1 여섯 · P2 넷 · Q1–Q10"
date: 2026-12-24
updated: 2026-12-24
tags: [review, ag-c, lithiated-carbon, li-ag, diffusion, neb, uma, dft, estimand-card, agy, reply, letter]
letter: GY
track: agc-li-diffusion
channel: agy
kind: reply
status: "수령 2026-12-24 (사용자 붙여 넣음 · 증거 ZIP 17 파일 → kb/reviews/agy_GY_reply_evidence_2026_12_24/ · ZIP 안 SHA256SUMS 16 일치) · ⚑보조 — Codex 와 같은 무게로 '확인됨' 처리하지 않는다 · 우리 재현 → kb/reviews/claude_GY_repro_2026_12_24/README_agy.md (열여덟 항목: 맞다 9 · 반만 9) · 대조표 → kb/reviews/claude_GY_reconcile_agc_li_diffusion_card_2026_12_24.md · 카드는 안 고침 · 비준 아님"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GY_prompt_agc_li_diffusion_card_2026_12_23.md` · 증거 `kb/reviews/agy_GY_reply_evidence_2026_12_24/` (ZIP sha256 `4b1a16c7e307dbec…`) · 같은 글에 대한 Codex 회신 `kb/reviews/codex_GY_reply_agc_li_diffusion_card_2026_12_24.md` · 대조표 `kb/reviews/claude_GY_reconcile_agc_li_diffusion_card_2026_12_24.md`

> 아래는 증거 ZIP 의 `agy_GY_reply_agc_li_diffusion_2026_12_24.md` 원문 그대로다. 사용자가 같이 붙여 넣은 한국어 요약은 이 글을 줄인 것이라 따로 싣지 않는다.
> 대상은 커밋 `bd1c70d1c` 의 카드다. 회신은 다른 검토자의 회신을 보지 않았다고 적었다.
> 회신의 판정은 리뷰어의 권고다 (⚑보조). 결정 `D-2026-12-23-agc-li-diffusion` 은 그대로 proposed 다.

**NO-GO** for ratifying `db/properties/agc_li_diffusion_estimand_2026_12_23.json` at `bd1c70d1c` as written.

The overall scientific instinct is sound — refusing to quote fabricated $D$ values in $\text{cm}^2/\text{s}$, checking whether carriers must be created ($Q$) versus already present ($E_m$), comparing against literature controls before production, and exposing the volume-share gap behind Ag:C ratios. Moreover, `cells_check.py --selftest` (25/25), `--check`, `sublattices(n)` (`\sigma_1(n)` canonical row-HNF for $n = 1\text{–}60$), the $\pm e\phi$ thermodynamic signs, and all nine `(f, Maxwell)` table entries reproduce cleanly. However, independent mathematical, physical, code, and original-figure audits expose **8 P0 defects** and **6 P1 defects** that break the planned tool (`adatom_diffusion.py`), inflate the 24 GB GPU memory ceiling by `+4.3 to +5.5 GB`, invalidate the `(111)`-to-`(110)` $\Delta$-correction and polar 11-plane slabs, leak `aspect = 4.04` into `cells_check.json`, contradict both `spencerjolly2023` and the repo's MP ladder on the `LiC12 | LiAg` mid-state, and gate Stage 0 and ordering on protocol-mismatched / plain-PBE references. Ratification should wait for a revised card and fixed tooling closing P0-1–P0-8 (and P1-1–P1-6) before any UMA or DFT run.

---

## Verification Scope & Read-Only Integrity (`bd1c70d1c`)

- **Isolated read-only checkout:** Detached sparse worktree at `bd1c70d1c3648ee762d0cc4f2d97edbb697118e2` (`git status --porcelain == ""` verified before and after). Zero UMA runs, zero DFT runs, zero jobs submitted, zero repository changes, zero other GY replies read, §7 untouched.
- **Primary SHA-256 verified:**
  - `db/properties/agc_li_diffusion_estimand_2026_12_23.json`: `68c95c4cb921e653` (`32,906 B`, `440 L`, matches `decisions.json` `D-2026-12-23-agc-li-diffusion`)
  - `db/inputs/agc_li_diffusion_2026_12_23/cells_check.py`: `1c882e652631aaf0` (`19,046 B`, `321 L`)
  - `db/inputs/agc_li_diffusion_2026_12_23/cells_check.json`: `ba4769dca3a0e883` (`5,120 B`, `258 L`)
  - `db/properties/diffusion.json`: `bf4cbf02302f3168` (`22,197 B`, `360 L`)
  - `db/properties/vgcf_hbn_neb.json`: `2be4a557bdb26e31` (`11,050 B`, `173 L`)
  - `tools/neb_diffusion/adatom_diffusion.py`: `b15c6f7ac66ed007` (`21,126 B`, `469 L`)
- **Baseline tool reproduced:** `cells_check.py --selftest` **25/25**, `--check` **✅**.
- **Original paper pages directly visually inspected (`16` cropped PNGs under `litdb/figures/`):**
  - `yuan2026` (`fig_2`, `txt_p3`, `txt_s3`), `kim2026` (`fig_2`, `fig_5`, `fig_S11`), `lu2026` (`tab_1`, `fig_4`), `park2025` (`fig_4`, `fig_S9`, `fig_S13`), `spencerjolly2023` (`fig_1`, `fig_2`), `hiraoka2025` (`fig_3`, `fig_4`, `fig_8`).
  - **Original pages NOT seen (external metadata/abstract or digest/preprint only):** `zhou2025` (`10.1021/acs.nanolett.5c02729`), `thomas2024` (`10.1021/acs.chemmater.4c01903`), `xie2024` (`10.1002/aenm.202302960`, digest only), `metzler2025` (`10.1021/acsami.5c06550`), `bheemaguli2026` (`10.1039/d5dd00534e`), `lee2020` (`10.1038/s41560-020-0575-z`), `suzuki2021` (`10.1002/aesr.202100066`), `wood2025` (`arXiv:2506.23971`).

---

## Findings (P0–P2 at `bd1c70d1c`)

### P0 — Blocking Defects Before Ratification or Any Run (8 Items)

1. **P0-1 · `adatom_diffusion.py` discards relaxed substrate coordinates on NEB endpoints AND cannot build periodic diffusion graphs or gap sites** [`reproduced`]
   - **Location:** `tools/neb_diffusion/adatom_diffusion.py:44, 52-78, 101, 148-211, 236-290, 413`.
   - **Concrete failing case:**
     1. `stage_sites` relaxes `slab + adatom` with top 50% mobile (`:148-154`), stores only `E` and `ad.positions[-1]`, discards the relaxed slab, and rebuilds `site_*.xyz` from bare unrelaxed `slab.copy()` (`:196-200`). `stage_neb` then freezes those unrelaxed-substrate endpoints while relaxing interior images. Reproduced on a soft-substrate toy PES ($\Delta E_{\text{sub}} = -0.151\,\text{eV}$): `site_0.xyz` mismatches `sites.json` by $+0.151\,\text{eV}$, collapsing the NEB barrier from $0.356$ to $0.205\,\text{eV}$ and tripping a false valley (`interior_min = -0.056 eV`).
     2. Site clustering uses 2D `pbc_xy_dist` only (`:67-78, 167`): reproduced merging two sites separated by $\Delta z = 2.70\,\text{\AA}$ (`d_xy = 0.071 < 0.6 Å`), collapsing top/bottom gap walls and surface/subsurface sites.
     3. `hop_pairs` loops `for b in range(a+1, len(sites))` (`:205-208`): reproduced returning `[]` (`0` hops) on a 1-unique-site cell, omitting self-hops $(a \to a+\mathbf{T})$ and multi-image edges; `stage_neb` (`:255`) uses `interpolate(mic=True)` with no winding-vector control; zero `E_perc` implementation; `:149` places adatoms at `z_top + height` (outer vacuum face, never inside a gap); `:52-64` freezes bottom 50% of the whole slab (leaving the upper interface slab free to drift); `:101, 153, 272, 278, 368` ignore `opt.run()` convergence booleans; `:44, 413` hardcode `oc20` with no D3(BJ), no vacancy mode, no Hessian, and `:270-277` overwrite `neb.log/traj`.
   - **Smallest fix:** Save full relaxed `Atoms` objects as `site_*.extxyz` (asserting endpoint energy parity within $10^{-4}\,\text{eV}$); replace clustering with 3D MIC + whole-configuration matching; enumerate periodic image pairs `(a, b, wx, wy)` explicitly; anchor outer layers of both interface walls; add exact `E_perc` homology, D3(BJ), vacancy mode, Hessian, and convergence checks before Stage 0.

2. **P0-2 · Wrong 24 GB GPU memory reference (`C128 Li1` vs actual `2L h-BN | 2L graphene + Li`) inflates ceiling by `+4.3 to +5.5 GB`, and Poisson/gap relaxation exceeds `22 GB` cap** [`reproduced`]
   - **Location:** `db/inputs/agc_li_diffusion_2026_12_23/cells_check.py:116-117`, `cells_check.json:194-197`; `agc_li_diffusion_estimand_2026_12_23.json:15`; `db/properties/vgcf_hbn_neb.json:36`; `db/properties/vgcf_hbn_binding_matrix.json:4-21`; `db/raw/wad_agc_li_prereg_2026_12_01/design.py:21`.
   - **Concrete failing case:** `cells_check.py:116` calibrates the 24 GB limit (`23.2 GB`) using `mem_GB({"C": 128, "Li": 1}, V)` at `52/520 Ry`, mislabeling it `"2L|2L graphene gap + Li"`. The actual 129-atom cell that ran (`vgcf_hbn_neb.json:36`, `vgcf_hbn_binding_matrix.json:19-20`) was **`2L h-BN | 2L graphene + Li`** (`C64 B32 N32 Li1`, `60/480 Ry`). Because `design.py:21` computes `dense = max_s(NH_s(NH_s+1)/2 + n_s)` over species, pooling 128 atoms into `C` inflates `dense` from `100` to `164` and inflates the ceiling from **`18.9 GB` (`52/520 Ry`) / `17.7 GB` (`60/480 Ry`)** to `23.2 GB`. Thus the prior run does **not** verify that `20.2–21.3 GB` cells (`LiC12|LiAg(111)` `831 e⁻`, `Li(110)` `20.4 GB`, `LiC6|Li3Ag(111)` `651 e⁻`) fit in 24 GB. Worse, out-of-plane Poisson expansion of `-5.04%`-compressed `Li3Ag(111)` (`dz: 0.924 → 0.972–1.025 Å`) plus interstitial-Li gap widening (`2.5 → 3.5–4.0 Å`) lifts `LiC6|Li3Ag(111)` from `21.3 GB` to **`22.0–22.7 GB`** (above the `22 GB` cap), and `design.py` omits `k`-point count (`4×4×1` or `5×5×1`).
   - **Smallest fix:** Correct `memory_reference` to `C64 B32 N32 Li1` (`17.7 / 18.9 GB`); run live 24 GB memory probes at target k-mesh + dipole for the largest cells in Stage 0 before locking Stage 2; pre-register the 2-sheet/8-plane `LiC6|Li3Ag(111)` (`15.0 GB`) fallback.

3. **P0-3 · Unvalidated $\Delta$-correction across `−5.04%` strain (`−9.83%` area), `(111)↔(110)` facet mismatch, AND non-stoichiometric 11-plane polar `(111)` UMA slabs** [`reproduced`; `saw original page` `lu2026_fig4`]
   - **Location:** `agc_li_diffusion_estimand_2026_12_23.json:76`; `cells_check.py:66-83, 107-110`; `cells_check.json:21-49, 174-196`.
   - **Concrete failing case:**
     1. `D0_3 Li3Ag(111)` has a **4-plane pure-element polar stacking repeat** `[Ag, Li, Li, Li]`, and `B2 LiAg(111)` has a **2-plane polar repeat** `[Ag, Li]`. `cells_check.py:76` (`int(round(9.0/dz))+1`) builds **11 planes** for UMA (`11 % 4 = 3`, `11 % 2 = 1` → **non-stoichiometric `Li2.67Ag`/`Li4.5Ag` and `6:5` `LiAg`!**), whereas DFT uses **12 planes** (stoichiometric, **polar**: pure Ag on one face, pure Li on the other!) and large cells expose **nonpolar stoichiometric `(110)`**.
     2. `LiC6|Li3Ag(111)` (`-5.04%` linear / `-9.83%` area) and `LiC12|LiAg(111)` (`-4.08%` / `-7.99%` area) impose $\sigma_\parallel \approx -3.8\text{ to }-4.4\,\text{GPa}$ ($|p_{\text{eff}}| \approx 2.5\text{–}2.9\,\text{GPa}$, $|p\Omega| \approx 0.26\text{–}0.29\,\text{eV}$, $|p\Delta V_m| \approx 0.05\text{–}0.13\,\text{eV}$). Transferring $\Delta_{(111),-5\%}$ to a `(110), ≤3%` large cell also ignores `lu2026` (`fig_4` *seen*), where MLIP error was `1%` on `(111)` vs `57%` on `(100)`.
   - **Smallest fix:** Snap `(111)` plane counts to multiples of 4 (`Li3Ag`) and 2 (`LiAg`) with explicit termination control; run the 9-SCF **Q4 falsification test** in Stage 0 (~5 GPU-h, see Q4) and forbid cross-facet `(111)→(110)` $\Delta$-transfer if $|\Delta_{(110)}-\Delta_{(111)}| > 0.05\,\text{eV}$ or $|\delta_{\text{strain}}(\Delta)| > 0.05\,\text{eV}$.

4. **P0-4 · `match.py` `lagrange()` swap bug leaks `aspect = 4.04` (`> 2.6`) into `cells_check.json`, plus `LiC12` atom overcount & overlooked `(110)` small DFT cell** [`reproduced`]
   - **Location:** `db/raw/wad_agc_li_prereg_2026_12_01/match.py:40-46, 60`; `cells_check.py:76, 80`; `cells_check.json:31-45, 63-68`; `agc_li_diffusion_estimand_2026_12_23.json:76`.
   - **Concrete failing case:** Although `sublattices(n)` (`cells_check.py:35`) is mathematically exact ($\sigma_1(n)$ verified $n=1\text{–}60$), `match.py:42-45` swaps `v1, v2` when $\det(v_1, v_2) < 0$ (leaving $|v_1| > |v_2|$), while `:60` checks only `|v2|/|v1| > max_aspect`. This lets swapped supercells up to `aspect = 84.85` bypass `max_aspect = 2.6`, leaking **`LiC6|Li(110)` `224.2 Å²` (`len_A = [30.10, 7.45] Å`, `aspect = 4.041 > 2.6`)** into `cells_check.json:63-68` (true lowest-strain cell under strict `≤ 2.6` is `304.2 Å²`, `1.18%`, `aspect = 2.36`, `560 atoms`). In addition, `cells_check.py:80` hardcodes `LiC6`'s 2 galleries (`3*6+2`) for `LiC12` contacts (`+13/+16/+18` atoms overcount), and exhaustive `GL(2, Z)` search finds a valid `(110)` small DFT cell for **`LiC6|Li(110)`** (`64.1 Å²`, `4.53%`, `aspect = 1.15`, `121 atoms`, `20.5 GB`; 2-sheet/4-plane `15.5 GB`), refuting `card:76` (*"작은 셀은 늘 (111) 면이다"*).
   - **Smallest fix:** Enforce `max(|v1|/|v2|, |v2|/|v1|) <= max_aspect` in `cells_check.py`; pass gallery count (`1` for `LiC12`, `2` for `LiC6`) to `contact_uma()`; add the `LiC6|Li(110)` (`64.1 Å²`, `4.53%`) cell to `dft_cells()`.

5. **P0-5 · `E_perc` 2D-`max` rule hides fast 1D channels AND naive per-axis wrapping is basis-dependent** [`reproduced`]
   - **Location:** `agc_li_diffusion_estimand_2026_12_23.json:116`.
   - **Concrete failing case:** Requiring percolation in both in-plane directions (`max`) as the sole primary number hides fast 1D troughs on anisotropic `(110)` surfaces and `C|alloy(110)` gaps: reproduced (`0.12 eV` 1D channel + `0.35 eV` cross-row hop) reporting `0.35 eV` (`7,723×` slower at 298 K) and flipping rank against `LiC6` (`0.285 eV`). Worse, checking "wraps along $\mathbf{a}_1$" and "wraps along $\mathbf{a}_2$" fails on diagonal $\langle 111\rangle$ `(1,1)` 1D chains on rectangular `(110)` cells (`cells_check.py:64,68`): reproduced falsely calling a rank-1 diagonal 1D chain (`0.10 eV`) "2D percolating" (true 2D = `0.34 eV`) and jumping `0.35 → 0.12 eV` under unimodular cell shear `[[1,0],[1,1]]`.
   - **Smallest fix:** Define `E_perc` via exact cycle-homology rank in $\mathbb{Z}^2$ (and $\mathbb{Z}^3$ for bulk); report both $E_{\text{perc}}^{\text{1D}}$ (rank $\ge 1$, with primitive direction) and $E_{\text{perc}}^{\text{2D}}$ (rank $= 2$); flag anisotropy whenever $E_{\text{perc}}^{\text{2D}} - E_{\text{perc}}^{\text{1D}} \ge 0.10\,\text{eV}$.

6. **P0-6 · Mid-state `LiC12 + LiAg` in `[0.072, 0.140] V` contradicts BOTH `spencerjolly2023` AND the repo's MP ladder, tripping the card's own `§3 ①` host-abort trap** [`reproduced`; `saw original pages` `spencerjolly2023_fig1/fig2`, `park2025_figS9`]
   - **Location:** `agc_li_diffusion_estimand_2026_12_23.json:38-41, 131`; `db/properties/sdi_agc_ag2s_ladder_2026_11_16.json:103-138`; `litdb/papers/spencerjolly2023_ag_graphite_interlayer_operando_xrd.md`.
   - **Concrete failing case:**
     1. Directly seen on `spencerjolly2023` Fig. 1–2: `LiC12 + Ag` produces **zero `LiAg`** (only slight Ag peak shift to `Li_xAg`); `LiAg` forms *only* after `LiC6` reacts with Ag (`LiC6 + Ag → LiAg + LiC12`, ~18 h vs `LiC12` ~12 h, `LiC6` ~15 h).
     2. In `sdi_agc_ag2s_ladder_2026_11_16.json:103-138`, MP places `LiAg` at **`[0.140, 0.369] V`** and **`Li8Ag5` at `[0.072, 0.140] V`**. Across the card's entire `[0.072, 0.140] V` window, bulk `LiAg` has an exothermic PBE driving force to lithiate into `Li8Ag5` (`-67.6 meV/Li` at `0.072 V`, `-34.6 meV/Li` at `0.105 V`), so `§3 ①` (`add/remove up to 3 Li until E_f ≥ 0, else close as host undefined`) will either convert the `LiAg` surface into a non-`LiAg` phase or abort `A1`/`I1`.
     3. Graphite's `LiC12↔LiC6` plateau (`~0.080–0.085 V`) lies inside `[0.072, 0.140] V`, whereas carbon black (`park2025` Fig. S9b–d *seen*) has sloping lithiation (`~0.5–0.0 V`) with no sharp staging plateaus.
   - **Smallest fix:** Equilibrate `LiAg` in its MP-consistent window `[0.140, 0.369] V` (reporting $Q(\phi)$ at `0.072–0.140 V` via linear $\pm e\phi$ without running the `§3 ①` abort loop on a bulk-metastable window); explicitly distinguish crystalline-graphite staging (`LiC12`/`LiC6`) from carbon-black sloping lithiation; frame `D0_3-Li3Ag` explicitly as a 0 K ordered DFT proxy for the experimental γ-brass (`Li9Ag4`/`Li10Ag3`) + `δ` solid-solution end regime.

7. **P0-7 · 4-line sign rule (`card:285`) uses plain PBE without dispersion as a hard veto on vdW-bound gaps, and Stage-2 `>0.10 eV` fallback (`card:281`) contradicts it** [`reproduced`]
   - **Location:** `agc_li_diffusion_estimand_2026_12_23.json:281, 285`.
   - **Concrete failing case:** Analytical PBE-D3(BJ) pair sums show an extra Li inside a `LiC6|Li3Ag` gap gains `-0.11 to -0.32 eV` more D3 attraction from the opposing alloy wall than on a free `LiC6` face. Stripping D3 selectively penalizes gaps vs free surfaces in $E_f$/$Q$ (and inflates Pauli repulsion at D3-compressed gap saddles), systematically vetoing genuine dispersion-stabilized gap ordering. Requiring raw biased proxies (`UMA`, `-5%`-strained small DFT) to agree in sign with `Combined` also defeats the $\Delta$-correction, and `:281` drops `UMA`/`Combined` when `|UMA-DFT| > 0.10 eV` without specifying how `:285` evaluates.
   - **Smallest fix:** Demote `PBE without D3` to a diagnostic decomposition (or compare `D3(BJ)+ATM` vs 2-body); judge ordering on bias-corrected `Combined` (plus DFT-relaxed saddle when `|UMA-DFT| > 0.05 eV`) using propagated uncertainty bars rather than raw biased proxies.

8. **P0-8 · Stage-0 benchmarks mix incompatible functionals/protocols, `0.287–0.290` is NOT a DFT-relaxed saddle, and key Stage-0 controls are missing** [`reproduced`; `saw original pages` `lu2026_tab1`]
   - **Location:** `agc_li_diffusion_estimand_2026_12_23.json:15, 164-170, 257-268`; `db/properties/diffusion.json:175-200`; `db/properties/vgcf_hbn_neb.json:5, 49-56, 102, 149, 167-172`; `litdb/papers/lu2026_li_ag_interface_thermodynamics_kinetics.md`.
   - **Concrete failing case:**
     - `LiC6` (`0.287–0.290 eV`): `diffusion.json:175-200` is **plain-PBE (NO D3)** SCF on a frozen UMA-`oc20` path (`60/480 Ry`, coarse `k 2×2×1`, no dipole; full DFT NEB never ran!), `0.290` is just the spline peak of those same 7 points, and `endpoint_asymmetry = -0.022 eV` gives **`effective_barrier_eV = 0.309 eV`** (omitted from card!).
     - `2L graphene 0.285` and `h-BN|graphene 0.357/0.147`: `vgcf_hbn_neb.json` used **3-body D3(BJ)+ATM**, **`nspin=2`**, PAW `60/480 Ry`, no dipole, `~20 meV` force resolution, an unresolved `0.27–0.37 Å` h-BN corrugation flag (`:102`), and is **`h-BN|graphene`** (mislabeled `"그래핀 틈"` in `results_seen_note:15` and `cells_check.py:117`).
     - `lu2026` Table 1 (*seen*): `0.57, 0.21, 0.14, 0.038 eV` are unreviewed VASP **plain PBE (NO D3)** (on high-$C_6$ Ag, D3 shrinks lattice `~2.4%` and shifts `v_Ag` by `~0.10 eV`, right onto the hard-stop gate), and `Li_in_Ag (0.21)` vs `Ag_in_Li (0.14)` differ by `0.07 eV < 0.10 eV` tolerance yet require strict ordering.
     - `zhou2025` is absent from `litdb`; and Stage 0 has **zero controls** for $E_f$ vs bcc Li, ordered `LiAg`/`Li3Ag` bulk/surface hops, or a `C|metal` gap spacing/dipole!
   - **Smallest fix:** Pin 3–4 same-protocol QE PBE+D3(2-body) Stage-0 references (`LiC6`, bulk `Li3Ag`, `Li3Ag(111)/(110)`, $E_f$ vs bcc Li); compare bare `UMA` (no D3) against `lu2026` PBE and waive strict order inside `0.07 eV`; fix the `h-BN|graphene` label and curate `zhou2025` into `litdb`.

---

### P1 — Major Technical, Mathematical & Budget Defects (6 Items)

1. **P1-1 · Q7 Hashin–Shtrikman upper bound diverges (`6.8×` to `697,051×`), omits the 3rd contact-gap phase, and mismatches `park2025` GITT `D_chem`** [`reproduced`; `saw original pages` `park2025_figS9/fig4/figS13`]
   - **Location:** `cells_check.py:54-57, 119-135`; `agc_li_diffusion_estimand_2026_12_23.json:150-154, 301`.
   - **Concrete failing case:** `hs_bounds()` is never called in `build()`. At `Ag:C = 1:3` end (`f = 0.171`), for the card's own $\Delta Q = 0.10\text{–}0.40\,\text{eV}$ ($R = 49\text{–}5.8\times 10^6$), `HS_lower` saturates at `1.58–1.62×` while `HS_upper → (2f/(3-f))·R ≈ 0.121·R` explodes from `6.8×` to **`697,051×`**. `hs_bounds` is 2-phase (omitting the 3rd carbon|alloy gap path), and Maxwell bounds steady-state conductivity $\kappa_{\text{eff}}$ of dense spheres, whereas `park2025` measured GITT $D_{\text{chem}} = \kappa_{\text{eff}}/C_{\text{chem}}$ on a `29%`-porous layer where **`3.6×` (200 nm Ag) vs `7.1×` (50 nm Ag) occurs at identical `Ag:C = 1:3` and `f`** (`fig_S9a` *seen*), with $\tau/(L^2/D) = 0.73$ near GITT breakdown. Also if lithiation reaches `γ1-Li12Ag`, $f_{1:3}$ jumps to `43.0%` (`Maxwell = 3.26×`, above 3D percolation).
   - **Smallest fix:** Drop the unbounded 2-phase HS upper-bound band; keep Maxwell strictly as an isolated-sphere conductivity lower bound (with sensitivity to PVDF, carbon density/expansion, porosity, and `γ2`/`γ1` volume ratios) and state `park2025`'s constant-$f$ particle-size doubling and $\tau/(L^2/D) = 0.73$ caveat.

2. **P1-2 · `cells_check.py --check` has 8 silent mutation holes (including `diff(0, False) == []`)** [`reproduced`]
   - **Location:** `cells_check.py:175-206, 314-316`.
   - **Concrete failing case:** In 15 CLI mutation tests, **8 corruptions exited `rc = 0`**: mutating prose numbers (`-5.04% → -99.9%`, `17.1%/1.62× → 88.8%/9.99×`, `87/173 h → 999 h`), `machine_checks.T_K = 600` & `order_min_eV = 0.5`, `cost_cap_gpu_h.total = 10`, `controls.metal_hops_eV`, duplicate JSON keys in card/`cells_check.json`, and `"energies_computed": 0 → false` (`diff()` line 182 checks only `isinstance(a, bool)`, falling through to `False == 0` in Python!).
   - **Smallest fix:** Add `object_pairs_hook` rejecting duplicate keys, guard `type(a) is bool or type(b) is bool` in `diff()`, and cross-check `T_K`, `order_min_eV`, `cost_cap_gpu_h` sum, and prose parity in `card_lines()`.

3. **P1-3 · Host-equilibration rule (`max_li_changes = 3`) creates a `3–4×` coverage mismatch between UMA and DFT and fills the empty `LiC12` gallery** [`reproduced`]
   - **Location:** `agc_li_diffusion_estimand_2026_12_23.json:72, 130, 217-222`.
   - **Concrete failing case:** Adding/removing 3 Li changes coverage by `75%` of a plane (`0.0468 Li/Å²`) in `64 Å²` DFT cells vs `19–23%` (`0.0117–0.0144 Li/Å²`) in `208–256 Å²` UMA cells, cannot complete a 13-atom `(111)` monolayer, and on `LiC12` (`0.072–0.140 V`, spanning `LiC12↔LiC6`) inserts Li into the **empty subsurface gallery** rather than equilibrating the surface.
   - **Smallest fix:** Determine slab termination via grand-canonical surface/interface energy $\gamma(\mu_{\text{Li}})$ across complete terminations, then restrict carrier equilibration to a coverage-matched interfacial $z$-window.

4. **P1-4 · Missing dipole correction on asymmetric contact slabs (`I1, I3, I0`), 3-sheet `LiC12` inversion asymmetry, and `13/14` odd-electron DFT cells under `nspin = 1`** [`reproduced`]
   - **Location:** `agc_li_diffusion_estimand_2026_12_23.json:75`; `cells_check.json:78-204`.
   - **Concrete failing case:** Card `:75` turns dipole correction on only for free surfaces (`자유 면`), omitting asymmetric `C|alloy` slabs ($\Delta\Phi \sim 0.5\text{–}1.0\,\text{eV}$), polar `(111)` alloy slabs, and 3-sheet `LiC12(0001)` (`Sheet1–Li–Sheet2–empty–Sheet3`, intrinsic dipole; bottom-layer freeze breaks `C12a`/`C12b` symmetry). Meanwhile **13/14** carrier DFT cells and **14/14** `(host, host±Li)` pairs have odd electron counts (`159..831 e⁻`), while `vgcf_hbn_neb.json` used `nspin=2` on graphene+Li.
   - **Smallest fix:** Enable `tefield/dipfield` on **all** slabs (free and contact); use symmetric 4-sheet (or two symmetric 3-sheet) `LiC12` slab(s); run 2 Stage-0 `nspin=2` spot checks (`graphite+Li` / `LiC12` empty-face TS) requiring $|\Delta E_{\text{spin}}| < 0.01\,\text{eV}$.

5. **P1-5 · Invalid Stage-2 single-coordinate saddle pinning, missing `fmax > 0.15 eV/Å` fallback, and `400 K` (`0.882 T_m`) Li premelting MD without an extraction algorithm** [`reproduced` / `read only`]
   - **Location:** `agc_li_diffusion_estimand_2026_12_23.json:132, 199-203, 214, 275, 280-282`.
   - **Concrete failing case:** Pinning 1 coordinate (`:280`) fails on asymmetric `C|alloy` or concerted-exchange saddles (as `tools/sei/symmetric_saddle.py:15-36` itself warns), and `:282` defines no fallback when `fmax > 0.15 eV/Å`. In Stage 1, `400 K` is **`0.882 T_m`** of Li (`453.65 K`, well inside bcc surface premelting `0.75–0.85 T_m = 340–386 K`), risking roughening/melting that trips `host_atom_shift_max = 1.5 Å`, and no automated hop-detection/NEB-seeding rule is specified.
   - **Smallest fix:** Replace 1-coord pinning with dimer/Lanczos or 3-image CI-NEB triggered whenever `fmax > 0.15 eV/Å` or `|UMA-DFT| ∈ [0.05, 0.10] eV`; lower MD to `300–350 K`, skip MD on clean basal carbon (`C6, C12`), and pre-register hop-extraction criteria.

6. **P1-6 · Stage-1/2 GPU-h budget (`20 + 87 + 173 = 280` vs `320 h`) omits mandatory steps and underbudgets DFT saddle relaxations** [`reproduced`]
   - **Location:** `cells_check.py:137-171`; `agc_li_diffusion_estimand_2026_12_23.json:306, 315-322`.
   - **Concrete failing case:** Stage 1 (`87.0 h`) omits 2nd-carrier MD (`+19.1 h`), finite-difference Hessians, `§3 ①` stoichiometry sweeps/resets, `C6(1/54, 1/12)` coverages, and other-face checks. Stage 2 (`173 h` vs `180 h` cap — `3.9%` margin!) budgets only **`12 h` = `4.8` SCF steps** per constrained saddle relaxation (realistic 15–25 BFGS steps on 125–129 atoms = `38–63 h` each), omits dual-carrier ties, Stage-0 gap-control escalation (`2→4` sites), and memory probes — pushing realistic 12-model Stage 2 to **`212–320 GPU-h`** alone.
   - **Smallest fix:** Trim scope to the 6-model core (see Q8), budget realistic Hessians / saddle relaxations / 2nd-carrier MD, and gate Wave 2 on Wave-1 technical validity (not physical sign).

---

### P2 — Paper-Claim Precision & Minor Code/Wording Polish (4 Items)

1. **P2-1 · Paper-claim misattribution (`hiraoka2025`) & key caveats omitted (`kim2026`, `yuan2026`, `spencerjolly2023`)** [`read only`; `saw original pages` for all 4]:
   - `card:109` attributes *"바닥면은 질서 있는 부분의 이상화된 끝이다"* to `hiraoka2025`, but `hiraoka2025` (`fig_3/4/8` *seen*) is pure operando Raman with zero DFT/basal-plane modeling — that quote was the `litdb` digest curator's note.
   - `kim2026` (`fig_5` vs `fig_S11` *seen*) contradicts itself (`Li = 0.75 eV` in Fig. 5d vs `0.6360 eV` in Fig. S11, non-NN `<100>` hop) and models **`hcp` `Li2Ag/Li3Ag/Li4Ag`** (not cubic `D0_3` `Li3Ag`) with `+0.048–0.065 eV` endpoint asymmetry — mark non-citable and note `hcp` vs `D0_3`.
   - `yuan2026` (`fig_2` *seen*) is carbon black with XPS-only `LiC6` (no XRD peak) and a double-peaked `Li3Bi(111)/LiC6` barrier (`~0.11`, valley `~0.068`, `~0.135 eV`).
   - `spencerjolly2023` (`fig_1/2` *seen*) also found Ag did not raise CCD (`2.0` stable / `2.5 mA/cm²` short for both graphite and Ag–graphite).
2. **P2-2 · `adatom_diffusion.py` `stage_drag` non-MIC interpolation & `E_Li` docstring conflict** [`reproduced` / `read only`]: `:349, 355` drags across `4.60 Å` instead of `0.40 Å` MIC; `:134` says `single atom in a box` while `:220` says `E_Li_metal_per_atom`.
3. **P2-3 · Narrow `Li3Ag(110) 1×2` DFT image spacing** [`read only`]: `cells_check.py:102` gives $a_x = 6.40\,\text{\AA}$ periodic image separation; widen to `2×2` or check image interaction.
4. **P2-4 · `§5a:328` `10^n 배` wording** [`read only`]: `exp(-ΔQ/kT)` omits formation entropy $\Delta S_f \sim 2\text{–}5\,k_B$ ($7\text{–}150\times$), migration entropy, and correlation factor; reword to *"Boltzmann factor $\exp(-\Delta E/k_B T)$ at equal prefactor (neglecting entropy and correlation)"*.

---

## Short Answers to Q1–Q10

- **Q1 (Main question — `Q` vs `E_m` & clean carbon basal plane):**
  - The algebra ($Q = E_f + E_m$, $E_{\min}$ cancels, $+e\phi$ for extra Li, $-e\phi$ for vacancy) is exact. **Keep both $Q$ and $E_m$ (plus $E_f$ and Fermi-Dirac $c_{\text{eq}}$ when $E_f \lesssim 0.05\,\text{eV}$)** and keep the split-reporting rule when they disagree: dropping $Q$ makes high-$E_f$ channels look spuriously fast, while a lithiophilic interface trap raises $E_m$ yet lowers $Q$.
  - On clean basal `LiC6(0001)`/`LiC12(0001)`, Fact 3 (`0.17 eV` in lithiated carbon black vs `0.7–0.9 eV` clean-terrace $Q$) already proves defect-free basal carrier creation is **not** the rate limiter in carbon black; frame clean basal $Q$ explicitly as the *ideal terrace upper bound*, pair it with `C6(1/12)` $E_m$ as the extrinsic high-coverage baseline, and fix host equilibration + interface dipole correction (P1-3, P1-4) so $E_f$ in `C|alloy` gaps is physically well-defined.

- **Q2 (`E_perc` — 2D both-directions vs 1D minimum):** Do **not** collapse an anisotropic `(110)` surface or `C|alloy` gap to 2D `max` alone — it hides fast 1D channels (reproduced: `0.12` vs `0.35 eV` reverses order against `LiC6`), and naive per-axis wrapping fails basis invariance on diagonal `(1,1)` 1D chains (P0-5). Compute exact cycle-homology rank in $\mathbb{Z}^2$ (and $\mathbb{Z}^3$ for bulk), report **both** $(E_{\text{perc}}^{\text{1D}}, \mathbf{d}_{\text{1D}})$ and $E_{\text{perc}}^{\text{2D}}$, and flag anisotropy $\ge 0.10\,\text{eV}$.

- **Q3 (States — `LiC12|LiAg`, `LiC6|Li3Ag`, `LiC6|Li`, γ-brass):**
  - **End (`LiC6|Li3Ag`) & Plating (`LiC6|Li`):** Defensible proxies, provided `D0_3-Li3Ag` is stated honestly as a 0 K ordered DFT proxy for the experimental Li-rich γ-brass (`Li9Ag4`/`Li10Ag3` seen in `spencerjolly2023` & `park2025` Fig. 4 *seen*) + `δ` solid-solution regime (`xie2024`, `kim2026` Fig. 2 *seen*); skipping 52-atom disordered γ-brass is reasonable for a first screen if stated as a limit.
  - **Middle (`LiC12|LiAg` in `[0.072, 0.140] V`):** **Not defensible as currently parameterized (P0-6).** `spencerjolly2023` Fig. 1–2 (*seen*) shows `LiC12 + Ag` forms zero `LiAg` (`LiAg` appears only after `LiC6`), MP puts `LiAg` at `[0.140, 0.369] V` (`Li8Ag5` at `[0.072, 0.140] V`), causing `§3 ①` to abort or convert `LiAg`, and carbon black lacks graphite's staging plateaus. Equilibrate `LiAg` at `[0.140, 0.369] V` and shift $Q(\phi)$ linearly.

- **Q4 (Combining cells — $\Delta$-transferability & smallest DFT test):**
  - **No — not without testing (P0-3).** `-5.04%` strain (`-9.83%` area, $\sim -3.8\,\text{GPa}$), non-stoichiometric 11-plane UMA vs polar 12-plane DFT `(111)` slabs, and cross-facet `(111)→(110)` transfer contradict `lu2026`'s facet-dependent MLIP error (`1%` vs `57%`). Also `LiC6|Li(110)` actually HAS a valid `(110)` small DFT cell (`64.1 Å²`, `4.53%`, `20.5 GB`, P0-4).
  - **Smallest DFT falsification test (9 small-slab SCFs, ~4–6 GPU-h, 11–15 GB RAM):** (a) *Strain test (6 SCFs):* free `Li3Ag(111) 2×2` (49 at, `15.0 GB`) host/min/saddle at `0%` vs `-5.04%` biaxial compression; (b) *Facet test (3 SCFs):* `Li3Ag(111)` (49 at) vs `Li3Ag(110)` (41 at, `11.3 GB`). Falsified if $|\Delta(-5.04\%)-\Delta(0\%)| > 0.05\,\text{eV}$ or $|\Delta_{(110)}-\Delta_{(111)}| > 0.05\,\text{eV}$.

- **Q5 (Stage-0 controls):** **Not enough as written (P0-8).** Every existing barrier control mismatches the GY protocol (`LiC6 0.287–0.290` = no-D3 frozen UMA-`oc20` path, `0.309 eV` effective; `vgcf_hbn` = 3-body D3+ATM, `nspin=2`, `h-BN|graphene`, corrugation flag; `lu2026` = VASP no-D3). **Missing controls:** (1) $E_f$ vs bcc Li, (2) ordered `LiAg`/`Li3Ag` bulk hop & $E_f$, (3) free alloy surface energy ordering `(110)` vs `(111)` & hop, (4) `C|metal` gap spacing/dipole control, (5) same-protocol QE PBE+D3(2-body) `LiC6` reference.

- **Q6 (Order rule):**
  - **Drop `PBE without D3` from the 4-line hard veto** (P0-7: selectively penalizes vdW gaps by `+0.11 to +0.32 eV`); requiring raw biased proxies (`UMA`, `-5%` small DFT) to match `Combined` sign defeats $\Delta$-correction.
  - **`0.10 eV` threshold:** Barely matches propagated uncertainty (`0.098 eV` at `0.05 eV` UMA–DFT error; `0.157 eV` at `0.10 eV`), so trigger DFT saddle relaxation (dimer/3-image CI-NEB) at `|UMA-DFT| > 0.05 eV` or widen the inconclusive band.
  - **`0.10 eV` floor on $E_m$:** Sensible for metals (`Li` `0.038 eV` = non-bottleneck), provided the card clarifies that when both $E_m < 0.10\,\text{eV}$, $Q$ still orders intrinsic carrier-limited transport.

- **Q7 (Silver fraction):**
  - The 9 `(f, Maxwell)` numbers reproduce cleanly, **but** the 2-phase Hashin–Shtrikman upper bound diverges (`6.8×` to `697,051×` for $\Delta Q = 0.10\text{–}0.40\,\text{eV}$), omits the 3rd contact-gap phase, and Maxwell steady-state $\kappa_{\text{eff}}$ mismatches `park2025` GITT $D_{\text{chem}}$ where `3.6×` (200 nm) vs `7.1×` (50 nm) doubles at **identical `Ag:C = 1:3` and `f`** (`fig_S9a` *seen*, P1-1).
  - **What to do instead:** Keep Maxwell strictly as an isolated-sphere conductivity lower bound (with sensitivity to carbon density/expansion, PVDF, porosity, and `γ2`/`γ1` volume ratios) and, if silver-fraction modeling is actually needed, use a **3-phase microstructure/resistor-network or FEM effective-transport model** (carbon matrix + alloy spheres + interfacial gap shell of thickness $\delta$ vs particle radius $R$, which naturally explains the 50 nm vs 200 nm $1/R$ interface-area scaling!) rather than a 2-phase HS band.

- **Q8 (Scope — 12 models, 320 GPU-h — what to cut first?):**
  - Realistic 12-model Stage 2 alone hits `212–320 GPU-h` (P1-6). **Cut first:** (1) drop bulk alloys `B1, B3, B0` from Stages 1–2 (keep only 1 Stage-0 `Li3Ag` bulk check), (2) defer plating (`A0`, `I0`: `Li` $E_m < 0.05\,\text{eV}$ already below floor; `400 K` premelts Li) to Wave 2, (3) drop 100 ps MD on trivial basal carbon (`C6, C12`) and lower remaining MD to `300–350 K`, (4) defer `C12b` pending §9.
  - **Does the 3-model "end" set (`C6, A3, I3`) + Stage-0 controls answer the colleague?** Yes for the primary *"carbon vs alloy vs gap"* figure (Yuan-style) at end of lithiation; adding Wave 2 (`C12a, A1, I1` — **6-model core**, ~`210–238 GPU-h` safely inside `320 h`, gated on Wave-1 technical validity) gives the lithiation-degree comparison without budget overflow.

- **Q9 (Literature — verified DOIs to read before first run):** *(External web/abstract metadata only; original pages NOT seen except `xie2024` digest.)*
  - **Li–Ag phase diagram & DFT kinetics (critical for Q3 & Stage 0):**
    - Thomas, Behara & Van der Ven (2024), *Chem. Mater.*, **`10.1021/acs.chemmater.4c01903`** (*Thermodynamic and Kinetic Properties of the Lithium–Silver System* — γ-brass `Li8Ag5`/`Li9Ag4` structural vacancies & DFT diffusion).
    - Xie, Diallo, Kim, Tu & Ceder (2024), *Adv. Energy Mater.*, **`10.1002/aenm.202302960`** (*The Microscopic Mechanism of Lithiation and Delithiation in the Ag/C Buffer Layer for Anode-Free Solid-State Batteries* — 300 K disordered BCC solid-solution phase diagram).
    - *Energy Mater. Adv.*, **`10.34133/energymatadv.0108`** (*Unlocking the Potential of Li–Ag Alloys: Phase Selection and Practical Application*).
  - **Ag–C interlayer particle distribution & baseline composition (Q7):**
    - Metzler, Doerrer, Sun, Matthews, Liotti & Grant (2025), *ACS Appl. Mater. Interfaces* 17(27), 39089–39096, **`10.1021/acsami.5c06550`** (*Effect of Silver Particle Distribution in a Carbon Nanocomposite Interlayer on Lithium Plating in Anode-Free All-Solid-State Batteries*).
    - Lee et al. (2020), *Nat. Energy*, **`10.1038/s41560-020-0575-z`**; Suzuki et al. (2021), *Adv. Energy Sustainability Res.*, **`10.1002/aesr.202100066`**.
  - **LiC₆ diffusion & MLIP migration-barrier benchmarks (Q1, Q5):**
    - Zhou et al. (2025), *Nano Lett.* 25, 12876, **`10.1021/acs.nanolett.5c02729`** (published version of `arXiv:2405.16835` — curate into `litdb` before Stage 0!).
    - Bheemaguli, Xiao & Sai Gautam (2026), *Digital Discovery*, **`10.1039/d5dd00534e`** (*Evaluation of foundational machine learned interatomic potentials for migration barrier predictions*).
    - Wood et al. / FAIR at Meta (2025), **`arXiv:2506.23971`** (*UMA: A Family of Universal Models for Atoms* — verify `oc20` RPBE vs `omat` PBE(+U) training functionals against D3(BJ)).
    - Dispersion-corrected LiC₆ vacancy/Frenkel DFT benchmarks: **`10.1021/jp408945j`** (*J. Phys. Chem. C*), **`10.1039/c4ra15529g`** (*RSC Adv.*).

- **Q10 (Anything else at P0/P1 & `sublattices()`):**
  - `sublattices(n)` (`cells_check.py:35`) is mathematically exact ($\sigma_1(n)$ verified $n=1\text{–}60$), **but** `match.py`'s `lagrange()` swap bug leaks `aspect = 4.04` into `cells_check.json` (P0-4), `cells_check.py --check` has 8 silent mutation holes (P1-2), `adatom_diffusion.py` has severe substrate-discard/2D-clustering/self-hop/gap-placement bugs (P0-1), the 24 GB memory ceiling is inflated by `+4.3–5.5 GB` (P0-2), dipole correction is missing on asymmetric contact slabs with `13/14` odd-electron DFT cells (P1-4), and Stage-2 saddle pinning + `400 K` premelting MD lack valid algorithms/fallbacks (P1-5).
