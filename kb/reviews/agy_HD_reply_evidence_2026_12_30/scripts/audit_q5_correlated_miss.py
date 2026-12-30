#!/usr/bin/env python3
"""audit_q5_correlated_miss.py — Exact probability of two independent batches A & B falsely agreeing (W < 0.05 eV) on a wrong minimum when cheap score has systematic motif bias."""
import math
import numpy as np

rng = np.random.default_rng(123)
N = 50_000

print("=== 1. CORRELATED FALSE-AGREEMENT MODEL (SHARED CHEAP-SCORE MOTIF BIAS) ===")
# Landscape:
#  - Motif 0 (true DFT minimum, e.g. bidentate or intramolecular H-bond): rare fraction f0 of xTB-relaxed structures (e.g. 2/48 = 4% as in i3_paa2r_m, or 10%),
#    DFT energy E_DFT ~ 0.00 + Exp(0.03 eV), cheap score S_cheap = E_DFT + bias_b + N(0, sig_s).
#  - Motif 1 (decoy motif preferred by cheap score): bulk fraction (1-f0) of relaxed structures (K=120 or 480 per batch),
#    DFT energy E_DFT ~ delta_gap + Exp(0.04 eV), cheap score S_cheap = (E_DFT - delta_gap) + N(0, sig_s).
# Each batch independently generates K_relaxed unique conformers, passes top-24 by S_cheap to DFT-SP, and DFT picks min(E_DFT) of those 24.
# Observe:
#  - P(both miss Motif 0 completely)
#  - P(width |G_A - G_B| < 0.05 eV GIVEN both missed Motif 0!) -> silent false agreement!
#  - Also check rank of DFT-min within top-24 when Motif 0 barely sneaks in (like rank 20-24 in Step 4!).

def sim_motif(K_uniq=80, f0=0.05, delta_gap=0.25, bias_b=0.25, sig_s=0.06, topK=24):
    miss_both = 0
    silent_miss = 0  # both miss by > 0.05 eV AND width < 0.05 eV
    any_miss = 0
    ranks_hit = []
    misses_silent = []
    for _ in range(N):
        g_ab = []
        hit_ab = []
        for _b in range(2):
            n0 = rng.binomial(K_uniq, f0)
            n1 = K_uniq - n0
            e0 = rng.exponential(0.025, n0)
            e1 = delta_gap + rng.exponential(0.035, n1)
            s0 = e0 + bias_b + rng.normal(0, sig_s, n0)
            s1 = (e1 - delta_gap) + rng.normal(0, sig_s, n1)
            e_all = np.concatenate([e0, e1])
            s_all = np.concatenate([s0, s1])
            is_m0 = np.concatenate([np.ones(n0, bool), np.zeros(n1, bool)])
            ord_s = np.argsort(s_all)[:topK]
            e_top = e_all[ord_s]
            best_idx = int(np.argmin(e_top))
            g_ab.append(float(e_top[best_idx]))
            hit_ab.append(bool(is_m0[ord_s[best_idx]]))
            if is_m0[ord_s[best_idx]]:
                ranks_hit.append(best_idx + 1)
        gmin = min(g_ab)
        w = abs(g_ab[0] - g_ab[1])
        if not (hit_ab[0] or hit_ab[1]):
            miss_both += 1
        if gmin > 0.05:
            any_miss += 1
            if w < 0.05:
                silent_miss += 1
                misses_silent.append(gmin)
    p_mb = miss_both / N
    p_sm = silent_miss / N
    p_q_given_m = silent_miss / any_miss if any_miss else 0.0
    med_rk = float(np.median(ranks_hit)) if ranks_hit else float("nan")
    p90_rk = float(np.percentile(ranks_hit, 90)) if ranks_hit else float("nan")
    avg_err = float(np.mean(misses_silent)) if misses_silent else 0.0
    return p_mb, p_sm, p_q_given_m, med_rk, p90_rk, avg_err

print(f"  {'Scenario (f0, gap, bias)':30s} | {'P(both miss)':>12s} | {'P(silent miss W<.05)':>20s} | {'P(W<.05|miss)':>13s} | {'Hit rank med/90%':>16s} | {'E[err|silent]':>13s}")
for desc, kw in [
    ("Moderate bias (f0=10%, b=0.15)", dict(K_uniq=80, f0=0.10, delta_gap=0.20, bias_b=0.15, sig_s=0.06)),
    ("Step4-like   (f0=10%, b=0.25)", dict(K_uniq=80, f0=0.10, delta_gap=0.20, bias_b=0.25, sig_s=0.06)),
    ("Step2f-like  (f0=4%,  b=0.30)", dict(K_uniq=80, f0=0.04, delta_gap=0.30, bias_b=0.30, sig_s=0.06)),
    ("Severe bias  (f0=5%,  b=0.40)", dict(K_uniq=80, f0=0.05, delta_gap=0.35, bias_b=0.40, sig_s=0.06)),
    ("If topK=48   (f0=4%,  b=0.30)", dict(K_uniq=80, f0=0.04, delta_gap=0.30, bias_b=0.30, sig_s=0.06, topK=48)),
    ("Motif-seeded (f0=50%, b=0.30)", dict(K_uniq=80, f0=0.50, delta_gap=0.30, bias_b=0.30, sig_s=0.06)),
]:
    p_mb, p_sm, pq, mr, p90, ae = sim_motif(**kw)
    print(f"  {desc:30s} | {100*p_mb:11.1f}% | {100*p_sm:19.1f}% | {100*pq:12.1f}% | {mr:6.1f} / {p90:5.1f}   | {ae:10.3f} eV")

print("\n=== 2. Q1/Q3: MARGINAL vs JOINT CHECK GAP IN zn_rank.py (CONDITIONS ④ AND ⑤) ===")
# In zn_rank.py:
#   cond ④ tests: dG + dRad < -thr  (without δ!)
#   cond ⑤ tests: dG + 0.38 < -thr  (at R_Zn=2.10 Å, where 0.38 already includes ~0.08 eV from R_Zn=2.10->1.39 Å in acetate!)
# True residual acetate bias at R_Zn = 1.39 Å is δ(1.39) = 0.30 eV (hub doc line 239).
# Joint test at R_Zn = 1.39 Å: dG + dRad + 0.30 < -0.10 -> dG + dRad < -0.40 eV!
# Check cases where marginal ④ & ⑤ BOTH PASS yet joint 1.39 Å corrected value FAILS!
print("  Example where zn_rank.py PASSES both ④ and ⑤ marginally, yet FAILS joint (1.39 Å + δ_1.39=0.30):")
for dG, dRad in [(-0.50, +0.15), (-0.52, +0.18), (-0.55, +0.20)]:
    c4 = dG + dRad  # must be < -0.10
    c5 = dG + 0.38  # must be < -0.10
    joint = dG + dRad + 0.30  # must be < -0.10
    print(f"    dG={dG:+.2f}, dRad={dRad:+.2f} -> ④={c4:+.2f} (PASS={c4<-0.10}), ⑤={c5:+.2f} (PASS={c5<-0.10}), JOINT(1.39+0.30)={joint:+.2f} (PASS={joint<-0.10})")
print("  Conversely, if dRad = +0.08 (identical to acetate!), joint = dG + 0.08 + 0.30 = dG + 0.38 (EXACTLY equals ⑤, no double-counting!).")
print("  So joint check `dG + (dRad - 0.08) + 0.38 = dG + dRad + 0.30` strictly dominates checking ④ and ⑤ marginally!")
