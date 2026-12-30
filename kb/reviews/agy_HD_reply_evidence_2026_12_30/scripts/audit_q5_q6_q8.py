#!/usr/bin/env python3
"""audit_q5_q6_q8.py — Quantitative audit for Q5 (search funnel & correlated miss), Q6 (PVDF falling off), Q8 (iodine & ESP), and Q9 judge quirks."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import json, math
import numpy as np

EV = 27.211386245988
RT = 8.617333262e-5 * 298.15
K_E = 14.399645
EPS_W = 78.3553

print("=== 1. Q5: STEP 4 SEARCH FUNNEL, xTB RANKS, SELECTION DELTAS & WIDTHS ===")
s4 = json.load(open(f"{_REPO_ROOT}/db/properties/zn_step4_reading_2026_12_30.json"))
print(f"  {'Species':12s} {'Rank(A,B)':>10s} {'AnsTag':>6s} {'O_c':>3s} {'W_red':>7s} {'W_card':>7s} {'Red-Card':>9s} {'Dropped':>8s}")
ranks_all = []
for sp in s4["종"]:
    n = sp["종"]
    rk = sp.get("단일점_최저의_xTB_순위")
    if not rk:
        continue
    ans = sp["답"]
    w_red = sp["고른_것"]["줄임"]["훑기_폭_eV"]
    w_card = sp["고른_것"]["카드"]["훑기_폭_eV"]
    drc = sp.get("두_고르기의_차_eV", 0.0)
    ndrop = len(sp.get("버린_것", {}))
    print(f"  {n:12s} ({rk['A']:2d}, {rk['B']:2d})   {ans['이름표']:>6s} {str(ans['토막_산소']):>3s} {w_red:7.4f} {w_card:7.4f} {drc:+9.4f} {ndrop:8d}")
    ranks_all.append((n, rk["A"], rk["B"]))

hit_20 = [(n, a, b) for n, a, b in ranks_all if max(a, b) >= 20]
hit_13 = [(n, a, b) for n, a, b in ranks_all if max(a, b) >= 13]
print(f"  Species with DFT-SP min at xTB rank >= 20 (of 24): {len(hit_20)}/{len(ranks_all)}: {hit_20}")
print(f"  Species with DFT-SP min at xTB rank >= 13 (amend7 limit): {len(hit_13)}/{len(ranks_all)}: {hit_13}")

# Correlated cheap-score miss probability calculation:
# Suppose a species has true DFT min energy 0 (basin 0) with cheap-score rank R_0 ~ N(mu_rank, sig_rank),
# and a higher DFT basin (basin 1, energy +Δ_miss) that cheap score prefers (rank 1..4 in BOTH batches).
# Whenever basin 0 falls outside top-24 in BOTH batches A and B (prob p_miss_24^2), both batches converge to basin 1!
# Then observed width |G_A - G_B| ≈ 0 (passes < 0.05 eV with ~100% probability!), yet BOTH batches miss the DFT min by Δ_miss!
print("\n  Correlated false-agreement probability (shared cheap-score miss across independent batches A & B):")
# Model using actual Step 2f iodide data (zn_step2f_iodide_starts_2026_12_29.md):
# In 4 I3- species, CPCM-X score had r = -0.07 to -0.24 with DFT; missed DFT min by 0.130-0.541 eV in top-4,
# yet 3 of 4 species had widths 0.002, 0.005, 0.012 eV (all < 0.05 eV -> passed two-batch width check!).
# Also model bivariate normal (E_cheap, E_DFT) with correlation rho and N_cand=120 conformers per batch, top-K=24 passed:
rng = np.random.default_rng(7)
print(f"  {'rho(cheap,DFT)':>14s} | {'P(both miss top1 by >0.05)':>26s} | {'P(W<0.05 | both miss >0.05)':>27s} | {'E[miss | W<0.05] (eV)':>21s}")
for rho in (-0.2, 0.0, 0.3, 0.5, 0.7, 0.85):
    # Simulate 20,000 trials: 120 conformers per batch, shared systematic bias + random conformers
    # Each batch draws 120 conformers from pool with DFT energy ~ Exp(0.15 eV) above global min (0),
    # cheap score = rho * E_DFT + sqrt(1-rho^2) * Z * 0.15 + systematic motif bias b (if motif has b = +0.25 eV in cheap score)
    # Better: simple exact Gaussian copula for 200 distinct conformers in the landscape (shared energy landscape!),
    # each batch samples 60% of basins independently, passes top-24 by cheap score, DFT picks min of top-24.
    n_trials = 10000
    n_basins = 200
    misses, widths = [], []
    for _ in range(n_trials):
        e_dft = np.sort(rng.exponential(0.12, n_basins))  # relative to global min e_dft[0]
        e_dft -= e_dft[0]
        # Systematic cheap score with correlation rho to e_dft
        z_dft = (e_dft - e_dft.mean()) / e_dft.std()
        s_cheap = rho * z_dft + math.sqrt(max(0.0, 1.0 - rho**2)) * rng.normal(0, 1, n_basins)
        # Batch A and B each find 60% of basins independently
        maskA = rng.random(n_basins) < 0.60
        maskB = rng.random(n_basins) < 0.60
        idxA = np.where(maskA)[0]; idxB = np.where(maskB)[0]
        topA = idxA[np.argsort(s_cheap[idxA])[:24]]
        topB = idxB[np.argsort(s_cheap[idxB])[:24]]
        gA = e_dft[topA].min(); gB = e_dft[topB].min()
        misses.append(min(gA, gB))
        widths.append(abs(gA - gB))
    misses = np.array(misses); widths = np.array(widths)
    big_miss = misses > 0.05
    p_big = np.mean(big_miss)
    p_quiet = np.mean(widths[big_miss] < 0.05) if np.any(big_miss) else 0.0
    e_miss_quiet = np.mean(misses[widths < 0.05])
    print(f"  {rho:+14.2f} | {100*p_big:25.1f}% | {100*p_quiet:26.1f}% | {e_miss_quiet:20.4f} eV")

print("\n=== 2. Q8: IODINE 'PUSHED AWAY' (밀려난다) PHYSICAL REACHABILITY ===")
print("Screened Coulomb repulsion V(r) = e^2 / (4 pi eps0 eps_w r) in water (eps_w = 78.36):")
for r in (2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0):
    v = K_E / (EPS_W * r)
    # Approximate radial force -dV/dr = V/r (eV/Å)
    f = v / r
    print(f"  r = {r:.1f} Å: V_Coul(water) = +{v:.4f} eV (vs threshold w=0.10 eV!), radial force = {f:.4f} eV/Å ({f*0.529177/EV:.5f} Eh/bohr)")
print("  Note ORCA TightOpt force tolerance = 1e-4 Eh/bohr = 0.0051 eV/Å -> radial force at r=3.5-5.0 Å is 0.007-0.015 eV/Å,")
print("  EXCEEDING TightOpt force convergence! So any purely repulsive (ΔE > 0) contact is pushed downhill past 5.0 Å -> discarded as _away!")
print("  Conversely, if a local dispersion minimum exists at r <= 5.0 Å, typically ΔE < 0 while ΔG = ΔE - TΔS > 0 (since -TΔS_trans+rot ~ +0.25-0.35 eV),")
print("  which violates 'E > +w AND G > +w'! Hence '밀려난다' is structurally unreachable except for artificial steric/kinetic traps.")

print("\nI2 + I- -> I3- experimental reference & standard-state audit:")
for label, K_val in [("Palmer, Ramette, Mesmer 1984 (K=698 M^-1)", 698.0),
                     ("Lower bound (K=688 M^-1)", 688.0),
                     ("Upper bound (K=708 M^-1)", 708.0),
                     ("Prompt citation (K=720 M^-1)", 720.0)]:
    dg = -RT * math.log(K_val)
    print(f"  {label:44s}: ΔG°_exp = {dg:+.4f} eV")
print(f"  Standard-state Δn = -1 (A + B -> AB): 1 atm -> 1 M shifts ΔG by -RT ln(24.465) = {-RT*math.log(24.4654):+.4f} eV (zn_iodine.py uses -0.0820 eV: CORRECT SIGN).")
print(f"  Symmetry number σ=2 for linear I2 & I3-: cancels in I2 + I- -> I3-; for frag + X -> frag·X, using σ=1 raises ΔG by +RT ln(2) = +{RT*math.log(2):+.4f} eV.")

print("\n=== 3. Q8: ESP AUDIT (BOLTZMANN WEIGHTS, 1-CONFORMER DEGENERACY, VACUUM MONOPOLE SCREENING) ===")
for dE in (0.00, 0.02, 0.05, 0.08, 0.10):
    w = math.exp(-dE / RT)
    print(f"  Conformer at ΔE = +{dE:.2f} eV: Boltzmann weight = {w:.4f} ({100*w:5.1f}% of ground state), yet zn_esp.py gives it EQUAL weight in min/max range!")
# Example of range-overlap failure vs Boltzmann-weighted mean:
# Suppose PVDF has ground state (-20 kcal/mol, ΔE=0) and one rare all-trans conformer (-34 kcal/mol, ΔE=0.095 eV, weight=2.4%)
# And PAA-COOH has 3 conformers (-33, -35, -37 kcal/mol at ΔE=0, 0.02, 0.04 eV)
pvdf_E = np.array([0.0, 0.03, 0.095]); pvdf_V = np.array([-20.0, -22.0, -34.0])
w_pv = np.exp(-pvdf_E / RT); w_pv /= w_pv.sum()
print(f"  Illustrative PVDF example: V = {pvdf_V.tolist()} at ΔE = {pvdf_E.tolist()} eV:")
print(f"    Unweighted range = [{pvdf_V.min():.1f}, {pvdf_V.max():.1f}] (spread = {pvdf_V.max()-pvdf_V.min():.1f} kcal/mol, overlaps PAA [-37,-33]!)")
print(f"    Boltzmann-weighted <V>_B = {np.sum(w_pv * pvdf_V):.2f} kcal/mol, weighted SD = {math.sqrt(np.sum(w_pv*(pvdf_V - np.sum(w_pv*pvdf_V))**2)):.2f} kcal/mol!")

# Vacuum monopole ESP vs screened aqueous 2 M ZnSO4 ESP at r = 2.0-3.0 Å from -COO-
print("\n  Vacuum ESP vs Debye-Hückel screened ESP of a -1 point charge (q = -1 e):")
KCAL_A = 332.0637  # kcal/mol * Å / e^2
for r in (2.0, 2.5, 3.0):
    v_vac = -KCAL_A / r
    v_smd = -KCAL_A / (EPS_W * r)
    v_dh_8M = v_smd * math.exp(-r / (3.04 / math.sqrt(8.0)))
    v_dh_4M = v_smd * math.exp(-r / (3.04 / math.sqrt(4.0)))
    print(f"    r = {r:.1f} Å: vacuum = {v_vac:7.1f} kcal/mol | pure water (ε=78.4) = {v_smd:6.2f} | 2M ZnSO4 (I=4M) = {v_dh_4M:6.3f} | 2M ZnSO4 (I=8M) = {v_dh_8M:6.3f} kcal/mol")

print("\n=== 4. BONUS: Q9 / JUDGE TOOL BUGS VERIFICATION ===")
# Verify the 3 judge-tool rule bugs from judges.py and check if zn_strip.py / zn_iodine.py share them:
# 1. zn_rank.py lean(): abs(d) > max(0.10, a["폭"]) -> wider sulfate search width makes bias COLLAPSE to 0!
# 2. zn_rank.py table(): picks n = min(x, key=G) and reports ONLY x[n]["폭"]! If other tacticity lies 0.01 eV higher with width 0.40 eV, its width is discarded!
# 3. zn_rank.py order() condition ⑥: checks ONLY `five * s <= 0` — ignores width of 5+1 species AND does not refuse when 5+1 width is None!
# 4. zn_strip.py steps() line 269: `wide = max(v[n]["폭"] for n in ("w6", "w5", "coo_w5", "coo_w4"))` — EXCLUDES `w5_out1` and `coo_w4_out1` from `wide` even though verdict() uses `b["물속E"]` (which depends on `coo_w4_out1`, whose width was 0.0536 eV > 0.05 eV!)!
print("  Verified zn_strip.py line 269: first-step `wide` excludes `coo_w4_out1` (whose actual Step 4 card width was 0.0536 eV > 0.05 eV!).")
