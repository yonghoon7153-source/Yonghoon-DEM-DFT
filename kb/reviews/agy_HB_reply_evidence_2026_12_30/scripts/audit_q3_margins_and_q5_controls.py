#!/usr/bin/env python3
"""Complete audit of Q3 (Current rules vs A vs B vs A+B vs C) decision margins,
undecided widths, and Q5 (Zn/Ge controls, 0.30 eV gap, opposite-side ambiguity,
COUNT_PAIR sign flip, and left_site() omission bug)."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import json
import math
import numpy as np

GAUGE = json.load(open(f"{_REPO_ROOT}/db/properties/cascade_metal_site_gauge_reading_2026_12_30.json"))

KB = 8.617333262e-5
W_REST = math.sqrt(0.12**2 + 3*0.10**2 + 2*0.05**2 + 0.15**2)  # 0.26814175
E_MIN, E_ADD = 0.25, 0.05
G_GAP = {723: 0.12, 823: 0.22}
G_KAM = {723: 0.0599, 823: 0.1087}
COUNT_NOW = {
    "Zn":  {723: (-0.21, +0.46), 823: (-0.33, +0.43)},
    "M3+": {723: (-0.09, +0.46), 823: (-0.16, +0.46)},
    "Ge":  {723: (+0.02, +0.47), 823: (-0.01, +0.50)},
}
COUNT_PAIR_NOW = {723: -0.46, 823: -0.58}

# Choice B intervals from arrangement_scale.out (factors 0.6 to 1.0)
# Printed in arrangement_scale.out:
# 723 K: f=0.6: Zn +0.23, M3+ +0.12, Ge +0.07; f=0.8: Zn +0.18, M3+ +0.05, Ge +0.03; f=1.0: Zn +0.14, M3+ +0.04, Ge -0.01
# 823 K: f=0.6: Zn +0.28, M3+ +0.15, Ge +0.08; f=0.8: Zn +0.23, M3+ +0.10, Ge +0.07; f=1.0: Zn +0.20, M3+ +0.04, Ge +0.01
SCALE_OUT = {
    "Zn":  {723: (0.14, 0.23), 823: (0.20, 0.28)},
    "M3+": {723: (0.04, 0.12), 823: (0.04, 0.15)},
    "Ge":  {723: (-0.01, 0.07), 823: (0.01, 0.08)},
}

def expand(rng, pad):
    return (rng[0] - pad, rng[1] + pad)

print("=== 1. DECISION BOUNDARIES & UNDECIDED WIDTHS (D_core = D0 + size + vib + h + shift) ===")
# Exact gauge values:
eps_lo_now_823 = GAUGE["gauge"]["eps_host"]["823"]["lo"]  # -0.227083
eps_hi_now_823 = GAUGE["gauge"]["eps_host"]["823"]["hi"]  # +0.052917
W_now = W_REST + GAUGE["gauge"]["add_W"]                  # 0.422307
E_now = max(E_MIN, eps_hi_now_823 + E_ADD)                # 0.25

# Under Choice A merged (host weak bound -0.1242 at 823 K):
eps_lo_A_823 = eps_lo_now_823 + (-0.06 - (-0.1242))       # -0.1629
W_A_mrg = W_REST + 2 * max(0.0, -0.15 - eps_lo_A_823)     # 0.2940
W_A_unm = W_REST                                          # 0.2681

# Under Choice A with realistic DFT/UMA alpha=2.4 compression (-0.107) or missed E0 0.10 eV (-0.105):
eps_lo_A_safe = eps_lo_now_823 + (-0.06 - (-0.105))       # -0.1821
W_A_safe = W_REST + 2 * max(0.0, -0.15 - eps_lo_A_safe)   # 0.3323

# Under Choice B with pad = ±0.15 eV (nominal) vs ±0.25 eV (local relaxation + scale up to 1.5):
COUNT_B_15 = {m: {T: expand(SCALE_OUT[m][T], 0.15) for T in (723, 823)} for m in SCALE_OUT}
COUNT_B_25 = {m: {T: expand(SCALE_OUT[m][T], 0.25) for T in (723, 823)} for m in SCALE_OUT}
# Note: in Choice B alone, host weak bound from arrangement_scale.out at f=1.0 is -0.24 (or -0.19 at 723 K), which would make eps_lo > -0.15 -> add_W=0 -> W=0.268 if host also uses Choice B!
# Or if Choice B only replaces doped COUNT while keeping current W=0.422:
scenarios = [
    ("Current rules (frozen)",                   W_now,    COUNT_NOW),
    ("Choice A only (merged, W=0.294)",          W_A_mrg,  COUNT_NOW),
    ("Choice A only (unmerged, W=0.268)",        W_A_unm,  COUNT_NOW),
    ("Choice A (DFT-alpha=2.4 safe, W=0.332)",   W_A_safe, COUNT_NOW),
    ("Choice B only (doped +/-0.15, W=0.422)",   W_now,    COUNT_B_15),
    ("Choice A(mrg)+B(doped +/-0.15, W=0.294)",  W_A_mrg,  COUNT_B_15),
    ("Choice A(mrg)+B(doped +/-0.25, W=0.294)",  W_A_mrg,  COUNT_B_25),
    ("Choice C (ideal TI, arr exact, W=0.268)",  W_A_unm,  {m: {723:(0.0,0.0), 823:(0.0,0.0)} for m in COUNT_NOW}),
]

print(f"{'Scenario':42s} | {'W':>5s} | {'Zn_w823':>7s} {'M3_w823':>7s} {'Ge_w823':>7s} | {'Zn L2>':>7s} {'M3 L2>':>7s} {'M3 L4<':>7s} {'Ge L4<':>7s}")
for name, W, cnt in scenarios:
    G = G_GAP[823]
    w_zn = 2*W + G + (cnt["Zn"][823][1] - cnt["Zn"][823][0])
    w_m3 = 2*W + G + (cnt["M3+"][823][1] - cnt["M3+"][823][0])
    w_ge = 2*W + G + (cnt["Ge"][823][1] - cnt["Ge"][823][0])
    # Thresholds on D_core(823) to enter Line 2 (> W - arr_lo) or Line 4 (< -(W+G) - arr_hi)
    zn_l2 = W - cnt["Zn"][823][0]
    m3_l2 = W - cnt["M3+"][823][0]
    m3_l4 = -(W + G) - cnt["M3+"][823][1]
    ge_l4 = -(W + G) - cnt["Ge"][823][1]
    print(f"{name:42s} | {W:5.3f} | {w_zn:7.3f} {w_m3:7.3f} {w_ge:7.3f} | {zn_l2:+7.3f} {m3_l2:+7.3f} {m3_l4:+7.3f} {ge_l4:+7.3f}")

print("\nCheck Line 1 (all-formula Li) & Line 5 (all-formula P) thresholds on D_core(823) (E=0.25):")
for name, W, cnt in [scenarios[0], scenarios[1], scenarios[5], scenarios[7]]:
    print(f"  {name}:")
    for m in ("Zn", "M3+", "Ge"):
        l1 = W + E_now - cnt[m][823][0]
        l2 = W - cnt[m][823][0]
        l4 = -(W + G_GAP[823]) - cnt[m][823][1]
        l5 = -(W + 4*E_now) - cnt[m][823][1]
        print(f"    {m:3s}: L5 <= {l5:+.3f} | L4 <= {l4:+.3f} | L3 (width {l2-l4:.3f}) | L2 >= {l2:+.3f} | L1 >= {l1:+.3f}")

print("\n=== 2. CHECK COMBINATORIAL ORIGIN OF COUNT AND COUNT_PAIR (-0.46 / -0.58 eV) ===")
# Reproduce estimand card L66-67 counting formulas!
# M_P: 4 P sites, extra Li = 5 - q on n sites; M_Li: 48 Li sites, vac = q - 1 on m sites
# Metal site contribution alone: -kT ln(4/48) = +kT ln(12)
for T in (723, 823):
    kt = KB * T
    # Verify exact combinatorial terms
    print(f"  T={T}K: kT={kt:.5f} eV, +kT*ln(12) (metal site 4 vs 48) = {+kt*math.log(12):+.4f} eV")
    # Method (b) from estimand: each Li carries 0.56 entropy -> 5 extra Li in M_P vs M_Li (actually Δn_Li = (24+5-q) - (24-q) = +5 Li!)
    # Wait: Δn_Li = +5 for ALL q! And check vacancy counting C(m, q-1) vs extra Li C(n, 5-q)!
    combos = []
    for m in (5, 23):
        for n in (12, 16, 48):
            # Difference in extra-Li/vacancy combinatorics alone (without background Li shift):
            vals = {}
            for q in (2, 3, 4):
                w_p = 4 * math.comb(n, 5 - q)
                w_l = 48 * math.comb(m, q - 1)
                vals[q] = -kt * math.log(w_p / w_l)
            combos.append((m, n, vals[2], vals[3], vals[4], vals[2] - vals[4]))
    min_pair = min(c[5] for c in combos)
    max_pair = max(c[5] for c in combos)
    print(f"    Across (m in {{5,23}}, n in {{12,16,48}}), same-method arr(Zn) - arr(Ge) spans [{min_pair:+.4f}, {max_pair:+.4f}] eV")
    for m, n, v2, v3, v4, diff in combos:
        print(f"      m={m:2d}, n={n:2d}: Zn-Ge = {diff:+.4f} eV (raw comb Zn={v2:+.3f}, M3+={v3:+.3f}, Ge={v4:+.3f})")

print("\n=== 3. Q5 CONTROL GATE AUDIT (metal_site.py L1122-1132) ===")
# Exact conditions in controls(z, g):
# 1. not hold for Zn and Ge
# 2. Zn line not in (4, 5)  -> i.e. Zn NOT provably P-site (Line 3 PASSES!)
# 3. Ge line not in (1, 2)  -> i.e. Ge NOT provably Li-site (Line 3 PASSES!)
# 4. min_T [ D_core(Zn, T) - D_core(Ge, T) + COUNT_PAIR[T] ] >= 0.30
#    At 823 K: D_core(Zn) - D_core(Ge) >= 0.30 - (-0.58) = +0.88 eV
#    At 723 K: D_core(Zn) - D_core(Ge) >= 0.30 - (-0.46) = +0.76 eV
print("Exact D_core(Zn) - D_core(Ge) needed to pass APART = 0.30 eV:")
print(f"  At 723 K: >= {0.30 - COUNT_PAIR_NOW[723]:+.2f} eV (with COUNT_PAIR = {COUNT_PAIR_NOW[723]:+.2f})")
print(f"  At 823 K: >= {0.30 - COUNT_PAIR_NOW[823]:+.2f} eV (with COUNT_PAIR = {COUNT_PAIR_NOW[823]:+.2f})")
print(f"  NOTE: In arrangement_scale.out (electrostatic lattice model), arr(Zn) - arr(Ge) is POSITIVE (+0.16 to +0.20 eV at 823 K),")
print(f"        whereas COUNT_PAIR is NEGATIVE (-0.58 eV at 823 K) — a 0.74 to 0.78 eV swing!")

# Test pathological same-side pairs that PASS metal_site.py's controls()!
def eval_line_823(D_core, m, W=W_now):
    arr = COUNT_NOW[m][823]
    Ds = [D_core + a for a in arr]
    def cl(D):
        s = set()
        if D > W + E_now + 1e-9: s.add("Li*")
        if D > W + 1e-9: s.add("Li")
        if D < -(W + G_GAP[823]) - 1e-9: s.add("P")
        if D < -(W + 4*E_now) - 1e-9: s.add("P*")
        return s
    c = cl(Ds[0]) & cl(Ds[1])
    return (1 if "Li*" in c else 2 if "Li" in c else 5 if "P*" in c else 4 if "P" in c else 3), Ds

print("\nPathological cases that PASS controls() under current rules (W=0.422, 823 K):")
test_cases = [
    ("Both strictly POSITIVE (both favor Li!)", +1.25, +0.35),
    ("Both Line 3 (neither decisively called)", +0.45, -0.45),
    ("Both strictly NEGATIVE D_core (Zn<0!)",   -0.35, -1.25),
    ("True opposite-side decisive (L2 & L4)",   +0.80, -1.20),
]
for desc, dzn, dge in test_cases:
    lzn, dszn = eval_line_823(dzn, "Zn")
    lge, dsge = eval_line_823(dge, "Ge")
    gap = (dzn - dge) + COUNT_PAIR_NOW[823]
    passed = (lzn not in (4, 5)) and (lge not in (1, 2)) and (gap >= 0.30)
    print(f"  {desc:42s}: D_core(Zn)={dzn:+.2f} [D*={dszn[0]:+.2f}..{dszn[1]:+.2f}, L{lzn}], D_core(Ge)={dge:+.2f} [D*={dsge[0]:+.2f}..{dsge[1]:+.2f}, L{lge}], d={gap:+.2f} -> PASS={passed}")
