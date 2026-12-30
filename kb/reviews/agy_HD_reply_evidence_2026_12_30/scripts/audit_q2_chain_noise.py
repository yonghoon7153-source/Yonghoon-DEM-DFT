#!/usr/bin/env python3
"""audit_q2_chain_noise.py — Reproduce chain_noise.py, audit correlation/distribution assumptions, and stress-test the candidate pre-31-Dec rule."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import math, random, sys
import numpy as np

# 1. Exact reproduction of chain_noise.py
sys.path.insert(0, f"{_REPO_ROOT}/kb/reviews/claude_HD_repro_2026_12_30")
import chain_noise as CN

print("=== 1. EXACT REPRODUCTION OF chain_noise.py ===")
mean_k = {k: sum(CN.W[n] for n in CN.W if CN.kind(n) == k) / sum(CN.kind(n) == k for n in CN.W) for k in {CN.kind(n) for n in CN.W}}
one, avg = dict(CN.W), {n: mean_k[CN.kind(n)] for n in CN.W}
for name, s in (("each species' own width", one), ("mean width of its kind", avg), ("twice the mean width", {n: 2*x for n, x in avg.items()})):
    for t in (0.0, 0.03):
        a, b = CN.run(s, t)
        print(f"  {name:26s} true={t:.2f}  any5={100*a:5.1f}%  exch3={100*b:5.1f}%")

# 2. Check correlation structure in chain_noise.py vs independent 5-test model
print("\n=== 2. CORRELATION AUDIT: SHARED-SPECIES vs INDEPENDENT NOISE ===")
rng = np.random.default_rng(42)
N = 200_000
def sim_dist(dist_name, scales, true_m=0.0, true_h=0.0, true_i3m=0.0, true_i3h=0.0):
    """Simulate 2-batch search errors X_A, X_B >= 0, taking M = min(X_A, X_B) calibrated so E[|X_A - X_B|] = scale."""
    e = {}
    for n, w in scales.items():
        if w <= 0:
            e[n] = np.zeros(N)
            continue
        if dist_name == "exp_min":
            # X_A, X_B ~ Exp(mean=w) -> E[|X_A-X_B|]=w, M=min(X_A,X_B) ~ Exp(mean=w/2)
            e[n] = rng.exponential(w / 2.0, size=N)
        elif dist_name == "halfnorm_min":
            # X_A, X_B ~ |N(0, sig^2)|. E[|X_A - X_B|] = sig * (2/sqrt(pi)) * (sqrt(2) - 1) = 0.46739 * sig
            # Wait: let's compute numerically via exact simulation!
            # Actually exact E[|X_A - X_B|] for HalfNormal(1):
            # E[max-min] = 2*(E[max] - E[X]) = ... compute exact scaling factor!
            sig = w / 0.659633  # verified below
            xa = np.abs(rng.normal(0, sig, size=N))
            xb = np.abs(rng.normal(0, sig, size=N))
            e[n] = np.minimum(xa, xb)
        elif dist_name == "unif_min":
            # X_A, X_B ~ U(0, U) -> E[|X_A - X_B|] = U/3, so U = 3*w; E[min] = U/3 = w!
            U = 3.0 * w
            e[n] = np.minimum(rng.uniform(0, U, size=N), rng.uniform(0, U, size=N))
        elif dist_name == "gamma2_min":
            # X_A, X_B ~ Gamma(shape=2, scale=theta). E[|X_A-X_B|] = 1.5*theta (exact: 3/2 * theta) -> theta = w/1.5
            th = w / 1.5
            e[n] = np.minimum(rng.gamma(2.0, th, size=N), rng.gamma(2.0, th, size=N))
        elif dist_name == "basin_mix_p30":
            # 2-basin model: miss lowest basin by Δ with prob p=0.30 -> E[W] = 2p(1-p)Δ = 0.42 Δ -> Δ = w/0.42
            p = 0.30
            D = w / (2 * p * (1 - p))
            xa = (rng.random(N) < p) * D
            xb = (rng.random(N) < p) * D
            e[n] = np.minimum(xa, xb)
        elif dist_name == "posterior_exp":
            # Bayesian Jeffreys/flat-rate posterior for single observed W_obs (or kind-mean):
            # If W_obs ~ Exp(λ) and prior p(λ) ~ 1/λ (scale-invariant) -> λ | W_obs ~ Gamma(1, rate=W_obs) -> M | W_obs has Lomax(alpha=1, scale=W_obs/2) (infinite mean!)
            # With 2 observations per kind (Gamma(2, rate=2*w_mean)) -> M | w_mean ~ Lomax(alpha=2, scale=w_mean) (mean = w_mean!)
            lam = rng.gamma(2.0, 1.0 / (2.0 * w), size=N)
            e[n] = rng.exponential(1.0 / (2.0 * lam))
        else:
            raise ValueError(dist_name)
    m = true_m + (e["zn_paa3_m"] - e["paa3_m"]) - (e["zn_paa2_m"] - e["paa2_m"])
    h = true_h + (e["zn_paa3_h"] - e["paa3_h"]) - (e["zn_paa2_h"] - e["paa2_h"])
    d = m - h
    i_m = true_i3m + (e["i3_paa3_m"] - e["paa3_m"]) - (e["i3_paa2_m"] - e["paa2_m"])
    i_h = true_i3h + (e["i3_paa3_h"] - e["paa3_h"]) - (e["i3_paa2_h"] - e["paa2_h"])
    arr = np.vstack([m, h, d, i_m, i_h])
    corr = np.corrcoef(arr)
    any5 = np.mean(np.max(np.abs(arr), axis=0) > 0.05)
    ex3 = np.mean(np.max(np.abs(arr[:3]), axis=0) > 0.05)
    # Compare with independent-test approximation using marginal trigger probs:
    p_marg = np.mean(np.abs(arr) > 0.05, axis=1)
    indep5 = 1.0 - np.prod(1.0 - p_marg)
    indep3 = 1.0 - np.prod(1.0 - p_marg[:3])
    return any5, ex3, indep5, indep3, p_marg, corr, arr

# Verify HalfNormal scaling factor exactness
xa_t = np.abs(rng.normal(0, 1, size=500_000)); xb_t = np.abs(rng.normal(0, 1, size=500_000))
hn_w = np.mean(np.abs(xa_t - xb_t)); hn_m = np.mean(np.minimum(xa_t, xb_t))
print(f"HalfNormal(1): E[|A-B|] = {hn_w:.6f}, E[min(A,B)] = {hn_m:.6f}, ratio E[min]/E[W] = {hn_m/hn_w:.4f}")
for label, fn in [
    ("Exp", lambda: (rng.exponential(1, 500_000), rng.exponential(1, 500_000))),
    ("HalfNormal", lambda: (np.abs(rng.normal(0, 1, 500_000)), np.abs(rng.normal(0, 1, 500_000)))),
    ("Uniform(0,1)", lambda: (rng.uniform(0, 1, 500_000), rng.uniform(0, 1, 500_000))),
    ("Gamma(k=2)", lambda: (rng.gamma(2, 1, 500_000), rng.gamma(2, 1, 500_000))),
    ("2-basin(p=0.3)", lambda: ((rng.random(500_000)<0.3).astype(float), (rng.random(500_000)<0.3).astype(float))),
]:
    a, b = fn()
    ew, em = np.mean(np.abs(a-b)), np.mean(np.minimum(a, b))
    print(f"  {label:15s}: E[min]/E[|A-B|] = {em/ew:.4f} (Exp assumes 0.5000!)")

print("\nFalse-trigger rates across error distributions (using mean-width-of-kind, true=0.00 and 0.03):")
print(f"  {'Distribution':16s} {'true':>4s} {'any5':>7s} {'indep5':>7s} {'exch3':>7s} {'indep3':>7s} | marginals (m, h, m-h, i3m, i3h)")
for dist in ("exp_min", "halfnorm_min", "unif_min", "gamma2_min", "basin_mix_p30", "posterior_exp"):
    for t in (0.0, 0.03):
        a5, e3, i5, i3, pm, corr, _ = sim_dist(dist, avg, true_m=t)
        pm_s = " ".join(f"{100*x:4.1f}%" for x in pm)
        print(f"  {dist:16s} {t:4.2f} {100*a5:6.1f}% {100*i5:6.1f}% {100*e3:6.1f}% {100*i3:6.1f}% | {pm_s}")

# Print exact correlation matrix for exp_min (mean width of kind, true=0)
_, _, _, _, _, corr_avg, _ = sim_dist("exp_min", avg, true_m=0.0)
_, _, _, _, _, corr_one, _ = sim_dist("exp_min", one, true_m=0.0)
labels = ["m", "h", "m-h", "i3m", "i3h"]
print("\nCorrelation matrix of the 5 tests (exp_min, mean-width-of-kind):")
print("      " + " ".join(f"{l:>6s}" for l in labels))
for l, row in zip(labels, corr_avg):
    print(f"  {l:4s}" + " ".join(f"{x:+6.2f}" for x in row))

# 3. Stress-test the authors' candidate rule ("carry |Δ_2->3| into condition ① threshold; compute n=4 only if an order would otherwise stand")
print("\n=== 3. STRESS-TEST OF CANDIDATE RULE (CARRY |Δ_2->3| INTO CONDITION ①) ===")
# Compare 4 rules for a binder pair (PAA vs PVDF) with true ΔΔG_true at n=inf, true chain shift δ_23 and δ_34:
#   Rule 0 (Current): run n=4 if ANY of 5 changes > 0.05 eV.
#   Rule A (Candidate - Additive): add |Δ̂_23| to condition ① threshold -> thr_eff = thr0 + |Δ̂_23|;
#           trigger n=4 ONLY IF (|ΔΔG_hat| > thr0) AND (|ΔΔG_hat| <= thr0 + |Δ̂_23|).
#   Rule B (Candidate - Max): thr_eff = max(thr0, |Δ̂_23|);
#           trigger n=4 ONLY IF (|ΔΔG_hat| > thr0) AND (|ΔΔG_hat| <= |Δ̂_23|).
#   Rule C (Proposed Clean Gate): trigger n=4 for a specific channel ONLY IF:
#           (1) |Δ̂_23| > max(0.05, w_23_comb) [statistically above search noise!] AND
#           (2) adding |Δ̂_23| to the channel's threshold would flip its verdict (i.e. margin |val| - thr0 <= |Δ̂_23|)!
# Let's simulate for (a) Neutral pair (thr0=0.05, e.g. -COOH vs PVDF) and (b) Anion pair (thr0=0.10 + 0.38 = 0.48 effective margin!)
# Search error on n=3 binder complex: w_zn3 = 0.033, w_bare3 = 0.020, w_pvdf = 0.020
def test_candidate(thr0, ddg_true_list, d23_true, d34_true, scale_mult=1.0):
    s_loc = {n: v * scale_mult for n, v in avg.items()}
    # Draw errors for n=2,3,4 and pvdf
    e_zn2 = rng.exponential(s_loc["zn_paa2_m"]/2, N)
    e_b2  = rng.exponential(s_loc["paa2_m"]/2, N)
    e_zn3 = rng.exponential(s_loc["zn_paa3_m"]/2, N)
    e_b3  = rng.exponential(s_loc["paa3_m"]/2, N)
    e_zn4 = rng.exponential(s_loc["zn_paa3_m"]/2, N)  # assume n=4 has similar noise to n=3
    e_b4  = rng.exponential(s_loc["paa3_m"]/2, N)
    e_pv  = rng.exponential(0.025/2, N) - rng.exponential(0.015/2, N)
    # Observed 2->3 shift (e.g. for m):
    d23_hat = d23_true + (e_zn3 - e_b3) - (e_zn2 - e_b2)
    # Observed n=3 ΔΔG = true_at_3 + noise_3 - noise_pv
    # where true_at_inf = ddg_true; true_at_3 = ddg_true - d34_true
    print(f"\n  Scenario: thr0={thr0:.2f} eV, true δ_23={d23_true:+.2f}, true δ_34={d34_true:+.2f}, noise×{scale_mult:.1f}")
    print(f"    E[|Δ̂_23|] = {np.mean(np.abs(d23_hat)):.4f} eV, P(|Δ̂_23|>0.05) = {100*np.mean(np.abs(d23_hat)>0.05):.1f}%")
    print(f"    {'|ΔΔG_inf|':>9s} | {'RuleA_n4%':>9s} {'RuleA_err%':>10s} | {'RuleB_n4%':>9s} {'RuleB_err%':>10s} | {'RuleC_n4%':>9s} {'RuleC_err%':>10s}")
    for ddg in ddg_true_list:
        val3 = (ddg - d34_true) + (e_zn3 - e_b3) - e_pv
        val4 = ddg + (e_zn4 - e_b4) - e_pv
        # Observed width for n=3 and n=2->3 (approximate using expected widths for clean comparison)
        w3 = 0.035 * scale_mult
        t0 = max(thr0, w3)
        # Rule A: additive thr_eff = t0 + |d23_hat|
        trigA = (np.abs(val3) > t0) & (np.abs(val3) <= t0 + np.abs(d23_hat))
        # Final call if n=4 run when trigA: use val4 > t0, else val3 > t0 + |d23_hat|
        callA = np.where(trigA, np.abs(val4) > t0, np.abs(val3) > t0 + np.abs(d23_hat))
        signA = np.where(trigA, np.sign(val4), np.sign(val3))
        # Error = wrong sign when calling an order, OR false positive when ddg == 0
        true_ord = abs(ddg) > thr0
        errA = np.mean(callA & (signA != np.sign(ddg))) if ddg != 0 else np.mean(callA)
        # Rule B: max thr_eff = max(t0, |d23_hat|)
        trigB = (np.abs(val3) > t0) & (np.abs(val3) <= np.abs(d23_hat))
        callB = np.where(trigB, np.abs(val4) > t0, np.abs(val3) > np.maximum(t0, np.abs(d23_hat)))
        signB = np.where(trigB, np.sign(val4), np.sign(val3))
        errB = np.mean(callB & (signB != np.sign(ddg))) if ddg != 0 else np.mean(callB)
        # Rule C: noise-gated additive — excess_23 = max(0, |d23_hat| - 0.05) if |d23_hat| > max(0.05, w23) else 0
        # Wait: even better, trigger n=4 iff |d23_hat| > max(0.05, w23) AND |val3| in (t0, t0 + |d23_hat|]
        w23 = 0.035 * scale_mult
        sig23 = np.abs(d23_hat) > max(0.05, w23)
        trigC = sig23 & (np.abs(val3) > t0) & (np.abs(val3) <= t0 + np.abs(d23_hat))
        callC = np.where(trigC, np.abs(val4) > t0, np.abs(val3) > np.where(sig23, t0 + np.abs(d23_hat), t0))
        signC = np.where(trigC, np.sign(val4), np.sign(val3))
        errC = np.mean(callC & (signC != np.sign(ddg))) if ddg != 0 else np.mean(callC)
        print(f"    {ddg:+9.2f} | {100*np.mean(trigA):8.1f}% {100*errA:9.2f}% | {100*np.mean(trigB):8.1f}% {100*errB:9.2f}% | {100*np.mean(trigC):8.1f}% {100*errC:9.2f}%")

# (a) Pure noise (true δ_23 = 0, δ_34 = 0)
test_candidate(0.05, [0.00, -0.08, -0.15, -0.30], d23_true=0.00, d34_true=0.00, scale_mult=1.0)
# (b) Real structural jump at 2->3 (end -> interior H-bond: δ_23 = -0.12), already converged at 3->4 (δ_34 = 0.00)
test_candidate(0.05, [0.00, -0.08, -0.15, -0.30], d23_true=-0.12, d34_true=0.00, scale_mult=1.0)
# (c) Monotonic drift (δ_23 = -0.08, δ_34 = -0.04)
test_candidate(0.05, [0.00, -0.08, -0.15, -0.30], d23_true=-0.08, d34_true=-0.04, scale_mult=1.0)
# (d) Non-monotonic / opposite cancellation (δ_23 = +0.01, δ_34 = -0.10!)
test_candidate(0.05, [0.00, -0.08, -0.15, -0.30], d23_true=+0.01, d34_true=-0.10, scale_mult=1.0)
# (e) Anion pair (-COO- vs PVDF, effective margin after 0.38 shift -> check margin above 0.48 eV)
test_candidate(0.48, [0.00, -0.52, -0.60, -0.80], d23_true=-0.12, d34_true=-0.03, scale_mult=1.0)
