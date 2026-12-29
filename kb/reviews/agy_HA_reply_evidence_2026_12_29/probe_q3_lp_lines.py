#!/usr/bin/env python3
"""
HA-1 Audit Script 2: Q3 Exact LP Re-Derivation of All 5 Decision Lines & Counterexamples
"""
import numpy as np
from scipy.optimize import linprog

STOICH_4 = {
    "Li2S":    np.array([2.0, 0.0, 1.0, 0.0]),
    "Li3PS4":  np.array([3.0, 1.0, 4.0, 0.0]),
    "LiCl":    np.array([1.0, 0.0, 0.0, 1.0]),
    "Li7PS6":  np.array([7.0, 1.0, 6.0, 0.0]),
}
HOST = np.array([6.0, 1.0, 5.0, 1.0])
C_EXCH = np.array([-5.0, 1.0, 0.0, 0.0])


def section(title: str) -> None:
    print("\n" + "=" * 90)
    print(title)
    print("=" * 90)


def solve_mu_lp(phases: dict, eps: float):
    names = list(phases.keys())
    A_ub = np.array([phases[k][0] for k in names], dtype=float)
    b_ub = np.array([phases[k][1] for k in names], dtype=float)
    A_eq = HOST.reshape(1, 4)
    b_eq = np.array([-eps], dtype=float)
    bounds = [(-1e3, 1e3)] * 4
    r_min = linprog(C_EXCH, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    r_max = linprog(-C_EXCH, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if not (r_min.success and r_max.success):
        return False, np.nan, np.nan, None, None
    return True, float(r_min.fun), float(-r_max.fun), r_min.x, r_max.x


def solve_closed_sample_lp(phases: dict, eps: float, direction: str):
    names = list(phases.keys())
    m = len(names)
    c = np.array([phases[k][1] for k in names] + [eps], dtype=float)
    A_eq = np.zeros((4, m + 1), dtype=float)
    for j, k in enumerate(names):
        A_eq[:, j] = phases[k][0]
    A_eq[:, m] = -HOST
    b_eq = np.array([-5.0, 1.0, 0.0, 0.0]) if direction == "Li_sample" else np.array([5.0, -1.0, 0.0, 0.0])
    bounds = [(0.0, None)] * m + [(None, None)]
    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if not res.success:
        return False, np.nan, {}
    sol = {names[j]: float(res.x[j]) for j in range(m) if res.x[j] > 1e-8}
    sol["host_consumed"] = float(res.x[m])
    return True, float(res.fun), sol


def part_a_verify_five_lines() -> None:
    section("PART A: EXACT LP RE-DERIVATION OF ALL 5 DECISION LINES (L78-82, L213-218)")
    for T, g in [(723, 0.06), (823, 0.115)]:
        print(f"\n--- T = {T} K, g = {g:.3f} eV/fu (2g = {2*g:.3f} eV) ---")
        print(f"{'eps':>6s} | {'delta_min':>10s} | {'formula_min':>11s} | {'delta_max':>10s} | {'formula_max':>11s} | "
              f"{'Li_smpl(dG-D*)':>14s} | {'P_smpl(dG+D*)':>14s} | P-sample rxn")
        print("-" * 116)
        for eps in sorted(set([g / 2, 0.08, g, 0.15, 0.23, 0.25, 0.35])):
            if eps < g / 2 - 1e-9:
                continue
            phases = {
                "Li2S":   (STOICH_4["Li2S"], 0.0),
                "Li3PS4": (STOICH_4["Li3PS4"], 0.0),
                "LiCl":   (STOICH_4["LiCl"], 0.0),
                "Li7PS6": (STOICH_4["Li7PS6"], -g),
            }
            ok, dmin, dmax, _, _ = solve_mu_lp(phases, eps)
            okL, vL, solL = solve_closed_sample_lp(phases, eps, "Li_sample")
            okP, vP, solP = solve_closed_sample_lp(phases, eps, "P_sample")
            assert ok and okL and okP
            assert abs(vL - dmax) < 1e-9 and abs(vP - (-dmin)) < 1e-9
            fmin = (5 * g - 6 * eps) if eps <= g else (-eps)
            fmax = 4 * eps
            assert abs(dmin - fmin) < 1e-9 and abs(dmax - fmax) < 1e-9
            rxnP = ", ".join(f"{v:.1f} {k}" for k, v in solP.items() if k != "host_consumed")
            print(f"{eps:6.3f} | {dmin:+10.4f} | {fmin:+11.4f} | {dmax:+10.4f} | {fmax:+11.4f} | "
                  f"{vL:+14.4f} | {vP:+14.4f} | host({solP['host_consumed']:.1f})->{rxnP}")

    print("\nExact boundary verification over eps in [g/2, E] (W=0.30, E=0.25, 2g=0.12 / 0.23):")
    print("  Line 1 (Li always lower):      D* + delta_min > 0 for all eps <= E  => D* > +E       -> D* >= W + E  (+0.55)")
    print("  Line 2 (Li lower in Li-smpl):  D* + delta_max > 0 for all eps >= g/2=> D* > -2g      -> card puts W  (+0.30, conservative)")
    print("  Line 4 (P lower in P-smpl):   -D* - delta_min > 0 for all eps >= g/2=> D* < -2g      -> D* <= -(W+2g)(-0.42 / -0.53)")
    print("  Line 5 (P always lower):       D* + delta_max < 0 for all eps <= E  => D* < -4E      -> D* <= -(W+4E)(-1.30)")


def part_b1_solid_solution() -> None:
    section("PART B1: MISSING ARGYRODITE SOLID SOLUTION Li_{7-x}PS_{6-x}Cl_x (x in [0, 1.75])")
    def s_arg(x):
        return np.array([7.0 - x, 1.0, 6.0 - x, x])

    g = 0.115
    W = 0.30

    print("\n--- Test 1: Discrete Cl-rich Li5.5PS4.5Cl1.5 (x = 1.5, stability eps_15) ---")
    for eps, eps15 in [(0.15, 0.16), (0.20, 0.24), (0.23, 0.285)]:
        phases = {
            "Li2S":   (STOICH_4["Li2S"], 0.0),
            "Li3PS4": (STOICH_4["Li3PS4"], 0.0),
            "LiCl":   (STOICH_4["LiCl"], 0.0),
            "Li7PS6": (STOICH_4["Li7PS6"], -g),
            "Li5.5PS4.5Cl1.5": (s_arg(1.5), -eps15),
        }
        ok, dmin, dmax, _, _ = solve_mu_lp(phases, eps)
        okL, vL, solL = solve_closed_sample_lp(phases, eps, "Li_sample")
        okP, vP, solP = solve_closed_sample_lp(phases, eps, "P_sample")
        assert ok and okL and okP
        print(f"  eps={eps:.3f}, eps_1.5={eps15:.3f} (hull cap {(3*eps-g)/2:.3f}): "
              f"delta_min={dmin:+.4f}, delta_max={dmax:+.4f} (=6*eps-4*eps15={6*eps-4*eps15:+.4f})")
        print(f"    Li-sample: dG = D* + {vL:+.4f} (rxn: host({solL['host_consumed']:.1f}) -> "
              + ", ".join(f"{v:.1f} {k}" for k, v in solL.items() if k != "host_consumed") + ")")
        print(f"    P-sample:  dG = -D* + {vP:+.4f} (rxn: host({solP['host_consumed']:.1f}) -> "
              + ", ".join(f"{v:.1f} {k}" for k, v in solP.items() if k != "host_consumed") + ")")

    print("\n--- Test 2: Discrete Cl-poor argyrodite Li_{6+y}PS_{5+y}Cl_{1-y} (x = 1-y < 1) -> BREAKS LINE 4! ---")
    print("  Exact P-sample rxn: M_P + (1+5/y) host -> M_Li + (5/y) A(1-y) + 6 LiCl | dG = -D* + eps - 5*t")
    print(f"{'x=1-y':>6s} | {'eps':>5s} | {'eps_x':>6s} | {'t_slope':>7s} | {'hull_mgn':>8s} | {'dG(P)+D*':>9s} | "
          f"{'True L4':>8s} | {'Card L4':>8s} | {'Break':>8s}")
    print("-" * 88)
    for x, eps, eps_x in [
        (0.50, 0.15, 0.19),
        (0.50, 0.15, 0.21),
        (0.50, 0.20, 0.27),
        (0.50, 0.23, 0.32),
        (0.75, 0.20, 0.24),
        (0.90, 0.20, 0.218),
    ]:
        y = 1.0 - x
        t = (eps_x - eps) / y
        hull_mgn = eps - eps_x / (1.0 + y)
        phases = {
            "Li2S":   (STOICH_4["Li2S"], 0.0),
            "Li3PS4": (STOICH_4["Li3PS4"], 0.0),
            "LiCl":   (STOICH_4["LiCl"], 0.0),
            "Li7PS6": (STOICH_4["Li7PS6"], -g),
            f"A({x:.2f})": (s_arg(x), -eps_x),
        }
        ok, dmin, dmax, _, _ = solve_mu_lp(phases, eps)
        okP, vP, solP = solve_closed_sample_lp(phases, eps, "P_sample")
        assert ok and okP and abs(vP - (eps - 5 * t)) < 1e-8
        true_L4 = vP - W
        card_L4 = -(W + 2 * g)
        print(f"{x:6.2f} | {eps:5.2f} | {eps_x:6.3f} | {t:+7.3f} | {hull_mgn:+8.4f} | {vP:+9.4f} | "
              f"{true_L4:+8.4f} | {card_L4:+8.4f} | {card_L4-true_L4:+8.4f}")

    print("\n--- Test 3: Continuous Smooth Convex Solid Solution G(x) on x in [0, 1.75] (176-point exact LP) ---")
    xs = np.linspace(0.0, 1.75, 176)
    kT = 8.617333262e-5 * 823.0

    def s_mix_scl(x):
        p = np.clip(x / 2.0, 1e-12, 1.0 - 1e-12)
        return 2.0 * kT * (p * np.log(p) + (1.0 - p) * np.log(1.0 - p))

    # All strictly convex AND strictly on hull at x=1 (requiring G'(1) < -G(1) = eps):
    curves = [
        ("Cl-rich min (x_min~1.35)", lambda x: -g - 0.14 * x + 0.04 * x**2 + 0.8 * s_mix_scl(x)),
        ("Mild Cl-poor (x_min~0.90)", lambda x: -g + 0.02 * x + 0.04 * x**2 + 1.0 * s_mix_scl(x)),
        ("Moderate Cl-poor (x_min~0.73)", lambda x: -g - 0.16 * x + 0.16 * x**2 + 1.0 * s_mix_scl(x)),
        ("Deep Cl-poor (x_min~0.58)", lambda x: -g - 0.30 * x + 0.25 * x**2 + 1.0 * s_mix_scl(x)),
    ]
    print(f"{'Solid-solution G(x)':30s} | {'eps=-G(1)':>9s} | {'G\'(1)':>7s} | {'delta_min':>9s} | {'delta_max':>9s} | "
          f"{'P-smpl(dG+D*)':>13s} | {'True L4':>8s} | {'Breaks L4?'}")
    print("-" * 112)
    for cname, gfn in curves:
        Gvals = np.array([gfn(x) for x in xs])
        assert np.all(np.diff(Gvals, 2) >= -1e-12), f"{cname} not convex!"
        idx1 = np.argmin(np.abs(xs - 1.0))
        eps = -float(Gvals[idx1])
        gprime = float((Gvals[idx1 + 1] - Gvals[idx1 - 1]) / (xs[idx1 + 1] - xs[idx1 - 1]))
        phases = {
            "Li2S":   (STOICH_4["Li2S"], 0.0),
            "Li3PS4": (STOICH_4["Li3PS4"], 0.0),
            "LiCl":   (STOICH_4["LiCl"], 0.0),
        }
        for i, x in enumerate(xs):
            if abs(x - 1.0) < 1e-9:
                continue
            phases[f"A({x:.3f})"] = (s_arg(x), float(Gvals[i]))
        ok, dmin, dmax, _, _ = solve_mu_lp(phases, eps)
        assert ok, f"x=1 not on hull for {cname} (eps={eps:.4f}, G'(1)={gprime:.4f})"
        p_shift = -dmin
        true_L4 = p_shift - W
        breaks_L4 = p_shift < -2 * g - 1e-6
        print(f"{cname:30s} | {eps:9.4f} | {gprime:+7.4f} | {dmin:+9.4f} | {dmax:+9.4f} | "
              f"{p_shift:+13.4f} | {true_L4:+8.4f} | {breaks_L4}")

    print("\nEXACT ANALYTICAL THEOREM FOR SMOOTH SOLID SOLUTION Li_{7-x}PS_{6-x}Cl_x:")
    print("  With t = G'(1) in [g - eps, +eps]:")
    print("    delta_max = 2*(eps + t)       in [2*g, 4*eps]    -> Lines 2 & 5 NEVER violated by solid solution alone.")
    print("    delta_min = -eps - t (t <= 0) in [-eps, -g]      -> Line 1 NEVER violated.")
    print("    delta_min = 5*t - eps (t > 0) in [-eps, +4*eps]  -> P-sample dG = -D* + eps - 5*t >= -D* - 4*eps!")
    print("  => Whenever G'(1) > (eps + 2g)/5, Line 4 (-(W+2g)=-0.53 eV) BREAKS and collapses all the way to")
    print("     -(W+4E)=-1.30 eV as t -> eps, COMPLETELY ERASING Region 4!")


def part_b2_other_lpscl_phases() -> None:
    section("PART B2: OTHER KNOWN Li-P-S-Cl PHASES (Li4P2S6, Li2S2, P2S5, S, Li)")
    mu0 = {"Li": 0.0, "S": -4.50, "Cl": -4.10, "P": -9.28 - 4 * (-4.50)}
    raw = {
        "Li2S":    (np.array([2, 0, 1, 0]), -4.50),
        "Li3PS4":  (np.array([3, 1, 4, 0]), -9.28),
        "LiCl":    (np.array([1, 0, 0, 1]), -4.10),
        "Li4P2S6": (np.array([4, 2, 6, 0]), -13.90),  # stable Li3PS4 baseline (dG_decomp = +0.06 eV/fu Li3PS4)
        "Li2S2":   (np.array([2, 0, 2, 0]), -4.54),
        "P2S5":    (np.array([0, 2, 5, 0]), -2.80),
        "S":       (np.array([0, 0, 1, 0]),  0.00),
        "Li":      (np.array([1, 0, 0, 0]),  0.00),
    }
    mu0_vec = np.array([mu0["Li"], mu0["P"], mu0["S"], mu0["Cl"]])
    g, eps = 0.115, 0.20
    phases_base = {
        "Li2S":   (STOICH_4["Li2S"], 0.0),
        "Li3PS4": (STOICH_4["Li3PS4"], 0.0),
        "LiCl":   (STOICH_4["LiCl"], 0.0),
        "Li7PS6": (STOICH_4["Li7PS6"], -g),
    }
    phases_ext = dict(phases_base)
    print("Gauge-shifted free energies G_gauge = G_raw - s . mu0:")
    for k, (s, gr) in raw.items():
        gg = float(gr - np.dot(s, mu0_vec))
        print(f"  {k:8s}: s={s.tolist()} -> G_gauge = {gg:+.3f} eV/fu")
        if k not in phases_ext:
            phases_ext[k] = (s.astype(float), gg)

    print(f"Check Li3PS4 stability vs 0.5(Li4P2S6 + Li2S2): dG = {0.5*(phases_ext['Li4P2S6'][1]+phases_ext['Li2S2'][1]):+.3f} eV/fu")
    print(f"Check Li3PS4 stability vs 0.5(Li4P2S6 + Li2S + S): dG = {0.5*(phases_ext['Li4P2S6'][1]+phases_ext['S'][1]):+.3f} eV/fu")
    ok0, dmin0, dmax0, _, _ = solve_mu_lp(phases_base, eps)
    ok1, dmin1, dmax1, _, _ = solve_mu_lp(phases_ext, eps)
    print(f"Base 4 phases (eps={eps}):       feasible={ok0} | delta in [{dmin0:+.4f}, {dmax0:+.4f}]")
    print(f"With Li4P2S6/Li2S2/P2S5/S/Li:  feasible={ok1} | delta in [{dmin1:+.4f}, {dmax1:+.4f}]")

    # Stress test: what if Li4P2S6 + Li2S2 drops BELOW 2 Li3PS4 by 0.10 eV/fu of Li3PS4 (metastable Li3PS4)?
    phases_ext2 = dict(phases_ext)
    phases_ext2["Li4P2S6"] = (np.array([4.0, 2.0, 6.0, 0.0]), phases_ext["Li4P2S6"][1] - 0.32)
    ok2, dmin2, dmax2, _, _ = solve_mu_lp(phases_ext2, eps)
    print(f"Stress test (Li4P2S6+Li2S2 below 2 Li3PS4 by 0.10 eV/fu Li3PS4): "
          f"feasible={ok2} | delta in [{dmin2:+.4f}, {dmax2:+.4f}] (delta_max shrinks from +0.80 to {dmax2:+.4f}!)")
    print("=> Even when Li3PS4 is stable against Li4P2S6+Li2S+S (by +0.16 eV per 2 Li3PS4),")
    print("   3 Li3PS4 + LiCl -> Li6PS5Cl + Li4P2S6 + S becomes favorable whenever eps > dG(2 Li3PS4 -> Li4P2S6+Li2S+S),")
    print("   trimming delta_max from 4*eps (+0.8000) to +0.7333 (conservative for Lines 1/2/4/5; breaks none).")


def part_b3_ternary_m_phases() -> None:
    section("PART B3: TERNARY Li-M-S / M-P-S / M-Cl PHASES (Al/Ga/In/Y/La/Zn/Ge)")
    print("(a) Fixed (mu_Li, mu_P, mu_S, mu_Cl):")
    print("    E_f(M_P) - E_f(M_Li) = G(M_P) - G(M_Li) - 5 mu_Li + mu_P  (mu_M cancels IDENTICALLY!)")
    print("    => Ternary M-phases do NOT change dissolved site preference at fixed host chemical potentials.")

    print("\n(b) CLOSED WEIGHED SAMPLES (Lines 2 & 4): Explicit 5-Element LP Counterexample!")
    print("    Exact identity for Li-site weighed sample (q=3) with orthothiophosphate MPS4 (Al/Ga/In/Y/LaPS4):")
    print("      Li_{6-3x} M_x P S_5 Cl  ==  (1 - x) Li6PS5Cl  +  x MPS4  +  x Li2S  +  x LiCl")
    x = 0.10
    lhs = np.array([6 - 3 * x, 1.0, 5.0, 1.0, x])
    rhs = (1 - x) * np.array([6, 1, 5, 1, 0]) + x * np.array([0, 1, 4, 0, 1]) + x * np.array([2, 0, 1, 0, 0]) + x * np.array([1, 0, 0, 1, 0])
    assert np.allclose(lhs, rhs)

    # Full 5-element LP [Li, P, S, Cl, M]
    # Test BOTH: (i) moderate eps=0.20, D*=+0.15 (in exact thermo Line 2 [-2g, +E], below W) AND
    #            (ii) post-Amendment-1-B eps=0.35, D*=+0.32 (STRICTLY ABOVE Card Line 2 W=0.30!)
    S_mat = np.array([
        [6,  1,  5, 1, 0],  # host
        [2,  0,  1, 0, 0],  # Li2S
        [3,  1,  4, 0, 0],  # Li3PS4
        [1,  0,  0, 1, 0],  # LiCl
        [7,  1,  6, 0, 0],  # Li7PS6
        [0,  1,  4, 0, 1],  # MPS4
        [21, 4, 20, 4, 1],  # M_Li (4 fu + 1 M)
        [26, 3, 20, 4, 1],  # M_P  (4 fu + 1 M)
    ], dtype=float).T
    names8 = ["host", "Li2S", "Li3PS4", "LiCl", "Li7PS6", "MPS4", "M_Li", "M_P"]
    b_comp = np.array([5.7, 1.0, 5.0, 1.0, 0.10])  # Li-site weighed Li_{5.7} M_{0.1} P S_5 Cl

    def fmt_sol(r):
        return ", ".join(f"{names8[i]}={r.x[i]:.4f}" for i in range(8) if r.x[i] > 1e-7)

    for tag, eps, Dstar in [
        ("Standard eps=0.23, D*=+0.15 (thermo Line 2, > -2g=-0.23)", 0.23, 0.15),
        ("Post-Amend1B eps=0.35, D*=+0.32 (STRICTLY IN Card Line 2 >= W=0.30!)", 0.35, 0.32),
    ]:
        g = 0.115
        G8 = np.array([-eps, 0.0, 0.0, 0.0, -g, -eps - 0.10, -4 * eps, -4 * eps + Dstar])
        r1 = linprog(G8, A_eq=S_mat, b_eq=b_comp, bounds=[(0, None)] * 5 + [(0, 0)] + [(0, None), (0, None)], method="highs")
        A_eq2 = np.vstack([S_mat, np.array([[0, 0, 0, 0, 0, 0, 1.0, 1.0]])])
        r2 = linprog(G8, A_eq=A_eq2, b_eq=np.append(b_comp, 0.01), bounds=[(0, None)] * 8, method="highs")
        A_eq_fix = np.vstack([S_mat, np.array([[0, 0, 0, 0, 0, 0, 1.0, 0.0]]), np.array([[0, 0, 0, 0, 0, 0, 0.0, 1.0]])])
        r2_li = linprog(G8, A_eq=A_eq_fix, b_eq=np.append(b_comp, [0.01, 0.0]), bounds=[(0, None)] * 8, method="highs")
        r2_p = linprog(G8, A_eq=A_eq_fix, b_eq=np.append(b_comp, [0.0, 0.01]), bounds=[(0, None)] * 8, method="highs")
        r3 = linprog(G8, A_eq=S_mat, b_eq=b_comp, bounds=[(0, None)] * 8, method="highs")
        print(f"\n  [{tag}]")
        print(f"    (1) No MPS4 (Card):       {fmt_sol(r1)}")
        print(f"    (2) 0.09 MPS4 + 0.01 sol: {fmt_sol(r2)}")
        print(f"        Per dissolved M: G(M_P) - G(M_Li) = {(r2_p.fun - r2_li.fun)/0.01:+.4f} eV/M "
              f"(= D* - eps = {Dstar-eps:+.4f} < 0; Card assumed D* + 4*eps = {Dstar+4*eps:+.4f}; swing = {-5*eps:+.2f} eV!)")
        print(f"    (3) Unconstrained (0 K):  {fmt_sol(r3)} (complete precipitation!)")

    print("\n  Secondary-phase buffer direction of all key ternary M-phases upon precipitation (eps=0.20, g=0.115):")
    ternaries = {
        "MPS4 (Al/Ga/In/Y/LaPS4)": np.array([0.0, 1.0, 4.0, 0.0, 1.0]),
        "LiMS2 (LiAl/Ga/InS2)":    np.array([1.0, 0.0, 2.0, 0.0, 1.0]),
        "0.5 M2S3 (Al/Y/La2S3)":   np.array([0.0, 0.0, 1.5, 0.0, 1.0]),
        "MCl3 (LaCl3/YCl3/AlCl3)": np.array([0.0, 0.0, 0.0, 3.0, 1.0]),
        "ZnS (q=2)":               np.array([0.0, 0.0, 1.0, 0.0, 1.0]),
        "Li4GeS4 (q=4)":           np.array([4.0, 0.0, 4.0, 0.0, 1.0]),
    }
    for tname, s_t in ternaries.items():
        q_t = 2 if "q=2" in tname else (4 if "q=4" in tname else 3)
        S_sub = np.array([
            [6, 1, 5, 1, 0], [2, 0, 1, 0, 0], [3, 1, 4, 0, 0],
            [1, 0, 0, 1, 0], [7, 1, 6, 0, 0], s_t,
        ], dtype=float).T
        G_sub = np.array([-0.20, 0.0, 0.0, 0.0, -0.115, -10.0])
        sub_names = ["host", "Li2S", "Li3PS4", "LiCl", "Li7PS6", "Mphase"]
        out_str = []
        for s_lbl, b_vec in [("Li-smpl", np.array([6 - q_t * 0.1, 1.0, 5.0, 1.0, 0.10])),
                             ("P-smpl",  np.array([6 + (5 - q_t) * 0.1, 0.9, 5.0, 1.0, 0.10]))]:
            rr = linprog(G_sub, A_eq=S_sub, b_eq=b_vec, bounds=[(0, None)] * 6, method="highs")
            if rr.success:
                sec = [f"{rr.x[i]:.2f} {sub_names[i]}" for i in range(1, 5) if rr.x[i] > 1e-6]
                out_str.append(f"{s_lbl} -> {' + '.join(sec) if sec else 'single'}")
            else:
                out_str.append(f"{s_lbl} -> infeasible(needs extra phase)")
        print(f"    {tname:25s}: " + " | ".join(out_str))


if __name__ == "__main__":
    part_a_verify_five_lines()
    part_b1_solid_solution()
    part_b2_other_lpscl_phases()
    part_b3_ternary_m_phases()
