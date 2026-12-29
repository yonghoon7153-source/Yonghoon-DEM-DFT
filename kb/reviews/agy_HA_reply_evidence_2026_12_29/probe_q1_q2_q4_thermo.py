#!/usr/bin/env python3
import os
"""
HA-1 Audit Script 1: Q1, Q2 & Q4
Thermodynamics, Gauge, Kam 2023 Internal Consistency,
Delta_F_conf Exact Reproduction & Double-Counting Proof,
Amendment 1 B Host-Lowering Impact on epsilon/E, and Q4 Boltzmann Sampling Analysis.
"""
import math
from pathlib import Path
import numpy as np
from scipy.optimize import brentq

KB = 8.617333262e-5  # eV/K
CARD_PATH = Path(os.path.join(os.environ.get("HA_REPO_DIR", "."), "db/properties/cascade_metal_site_dft_estimand_2026_12_29.json"))


def section(title: str) -> None:
    print("\n" + "=" * 88)
    print(title)
    print("=" * 88)


def check_stoichiometry_and_charge() -> None:
    section("1. STOICHIOMETRY, CHARGE BALANCE & GAUGE-COMBINED REACTION (Q1)")
    ox = {"Li": +1, "P": +5, "S": -2, "Cl": -1}
    host = {"Li": 24, "P": 4, "S": 20, "Cl": 4, "M": 0}
    li2s = {"Li": 2, "P": 0, "S": 1, "Cl": 0, "M": 0}
    li3ps4 = {"Li": 3, "P": 1, "S": 4, "Cl": 0, "M": 0}
    li7ps6 = {"Li": 7, "P": 1, "S": 6, "Cl": 0, "M": 0}

    def charge(comp, q):
        return sum(comp[k] * ox[k] for k in ox) + comp["M"] * q

    def add_scaled(terms):
        out = {k: 0 for k in ["Li", "P", "S", "Cl", "M"]}
        for coeff, comp in terms:
            for k in out:
                out[k] += coeff * comp[k]
        return out

    print(f"Host Li6PS5Cl x 4: {host}, nat={sum(host.values())}, charge={charge(host, 0)}")
    for label, q in [("Zn(+2)", 2), ("3+(Al/Ga/In/Y/La)", 3), ("Ge(+4)", 4)]:
        mp = {"Li": 24 + (5 - q), "P": 3, "S": 20, "Cl": 4, "M": 1}
        mli = {"Li": 24 - q, "P": 4, "S": 20, "Cl": 4, "M": 1}
        bal_D = add_scaled([(1, mp), (1, li3ps4), (-1, mli), (-4, li2s)])
        bal_Dstar = add_scaled([(1, mp), (3, li3ps4), (-1, mli), (-2, li7ps6)])
        assert all(v == 0 for v in bal_D.values())
        assert all(v == 0 for v in bal_Dstar.values())
        print(
            f"{label:18s}: M_P={mp} (nat={sum(mp.values())}, Q={charge(mp,q)}) | "
            f"M_Li={mli} (nat={sum(mli.values())}, Q={charge(mli,q)})"
        )
        print(
            f"   Delta_N_Li(M_P - M_Li) = {mp['Li'] - mli['Li']:+d} | "
            f"D bal=OK | D* bal=OK"
        )
    bal_gauge = add_scaled([(1, li7ps6), (-1, li3ps4), (-2, li2s)])
    assert all(v == 0 for v in bal_gauge.values())
    print("Gauge Li3PS4 + 2 Li2S -> Li7PS6 balance: OK")

    print("\nBonding-environment accounting in combined reaction [M_Li] + 2 Li7PS6 -> [M_P] + 3 Li3PS4:")
    print("  LHS: 4 PS4 (in M_Li) + 2 PS4 (in 2 Li7PS6) = 6 PS4 (24 P-bonded S)")
    print("       + 4 free S^2- (in M_Li, some coord to M_Li) + 4 free S^2- (in 2 Li7PS6) = 8 non-P S")
    print("  RHS: 3 PS4 (in M_P)  + 3 PS4 (in 3 Li3PS4) = 6 PS4 (24 P-bonded S)")
    print("       + 4 M-bonded S (in [MS4] tetrahedron at 4b) + 4 free S^2- (in M_P) = 8 non-P S")
    print("  => L74 cancels Li2S -> argyrodite free-S^2- functional/vib error, BUT 4 free S^2- on LHS")
    print("     become 4 M-S bonds in [MS4] on RHS. Dopant-specific PBE error (3d10/4d10 Zn/Ga/In vs")
    print("     p/d0 Al/Y/La/Ge M-S covalency & 4- vs 6-coord preference) is NOT cancelled by 2(X_Kam-X_ours).")


def check_kam_2023_consistency() -> None:
    section("2. KAM 2023 INTERNAL CONSISTENCY (L69, L72, L79, L113, L647) & 0.10 eV GAP")
    x_kam_0k_beta = 0.20        # L72 (relaxed beta ref)
    x_kam_0k_gamma = 0.22       # L113, L647 (Fig. 2a, gamma ref at 0 K)
    x_kam_0k_mp_beta = 0.17     # L117 (unrelaxed mp-985583 beta ref, +0.03 above relaxed beta)
    x_kam_723 = 0.09            # L72 (E + F_vib, beta ref)
    x_kam_823 = 0.07            # L72 (E + F_vib, beta ref; 0.20 - 0.13 = 0.07)
    dvib_823 = -0.13            # L170, L647 (beta ref)
    fconf_li7ps6_823 = -0.28    # L66, L647
    fconf_li7ps6_723 = fconf_li7ps6_823 * (723.0 / 823.0)
    dg_highT_823 = -0.07        # L69 (+/- 0.03)
    dg_highT_723 = -0.04        # L69 (+/- 0.02)

    dg_fig2a_700 = -0.05
    dg_fig2a_1000 = -0.21
    dg_fig2a_723_lin = dg_fig2a_700 + (723 - 700) / (1000 - 700) * (dg_fig2a_1000 - dg_fig2a_700)
    dg_fig2a_823_lin = dg_fig2a_700 + (823 - 700) / (1000 - 700) * (dg_fig2a_1000 - dg_fig2a_700)
    g_card_723 = 0.06           # L79 (2g = 0.12)
    g_card_823 = 0.11           # L79 (2g = 0.23 -> implies g ~ 0.115)

    print(f"0 K Kam refs: gamma={x_kam_0k_gamma:+.3f} (L113/L647), relaxed-beta={x_kam_0k_beta:+.3f} (L72), "
          f"unrelaxed-mp985583={x_kam_0k_mp_beta:+.3f} (L117; 3.4 meV/at * 8 = 0.0272 eV/fu)")
    print(f"  823 K vib check: 0.20 + (-0.13) = {x_kam_0k_beta + dvib_823:+.3f} eV (matches L72 +0.07)")
    print("  Fig. 2a linear interp (700 K -0.05 -> 1000 K -0.21):")
    print(f"    723 K: {dg_fig2a_723_lin:+.4f} eV -> g={-dg_fig2a_723_lin:.4f} (2g={-2*dg_fig2a_723_lin:.4f}; card L79: 0.06 / 0.12)")
    print(f"    823 K: {dg_fig2a_823_lin:+.4f} eV -> g={-dg_fig2a_823_lin:.4f} (2g={-2*dg_fig2a_823_lin:.4f}; card L79: 0.11 / 0.23)")

    for T, xk, fc, g_card, g_lin, dgh, dgh_err in [
        (723, x_kam_723, fconf_li7ps6_723, g_card_723, -dg_fig2a_723_lin, dg_highT_723, 0.02),
        (823, x_kam_823, fconf_li7ps6_823, g_card_823, -dg_fig2a_823_lin, dg_highT_823, 0.03),
    ]:
        sum_no_lps = xk + fc
        gap_vs_g_card = (-g_card) - sum_no_lps
        gap_vs_g_lin = (-g_lin) - sum_no_lps
        implied_dg_lps_card = sum_no_lps - (-g_card)
        implied_dg_lps_lin = sum_no_lps - (-g_lin)
        resid_vs_card = implied_dg_lps_card - dgh
        resid_vs_lin = implied_dg_lps_lin - dgh
        fconf_beta_4b4c = -KB * T * math.log(2.0)
        print(f"\n--- T = {T} K (kT = {KB*T:.6f} eV) ---")
        print(f"  X_Kam(E+Fvib, beta ref) + F_conf(Li7PS6) = {xk:+.3f} + ({fc:+.4f}) = {sum_no_lps:+.4f} eV/fu")
        print(f"  Actual eq dG_rxn = -g(T): card={-g_card:+.3f} eV, Fig2a-lin={-g_lin:+.4f} eV")
        print(f"  Gap [dG_rxn - (X_Kam + F_conf)]          = +{gap_vs_g_card:.3f} eV (card) / +{gap_vs_g_lin:.4f} eV (lin)")
        print(f"  => Required dG(ordered beta -> eq Li3PS4)= {implied_dg_lps_card:+.3f} eV (card) / {implied_dg_lps_lin:+.4f} eV (lin)")
        print(f"     Card L69 Delta_G_highT                = {dgh:+.3f} +/- {dgh_err:.2f} eV")
        print(f"     Residual (omitted beta-Li3PS4 F_conf) = {resid_vs_card:+.3f} eV (card) / {resid_vs_lin:+.4f} eV (lin)"
              f"  [{abs(resid_vs_lin)/dgh_err:.2f} sigma]")
        print(f"     Benchmark: 4b/4c 1-Li/2-site disorder in beta-Li3PS4 alone = -kT ln 2 = {fconf_beta_4b4c:+.4f} eV/fu")

    print("\n--- Amendment 1 B Host-Lowering Impact on epsilon(T), Gate 6-2, and E ---")
    host_drop_cell = 0.68
    host_drop_fu = host_drop_cell / 4.0
    print(f"  comp1_V0_k444.xyz above lowest host found: {host_drop_cell:.2f} eV / 52-atom cell = {host_drop_fu:.4f} eV/fu")
    print(f"  L109 0 K PBE E_above_hull: 19*13={19*13/1000:.3f} .. 24.5*13={24.5*13/1000:.3f} eV/fu (card: 0.25-0.32)")
    eps_upper_l109 = -0.25 + 0.13 + 0.24 + 0.09 - 0.04 + 0.06
    print(f"  L109 upper bound check: -0.25 + 0.13 + 0.24 + 0.09 - 0.04 + 0.06 = {eps_upper_l109:+.3f} eV/fu")
    for label, eps_old in [
        ("Case A: comp1 was +0.42 eV/fu (0.17 above lit ground state)", -0.05),
        ("Case B: comp1 was +0.30 eV/fu (within lit 0.25-0.32)", +0.12),
        ("Case C: comp1 was +0.25 eV/fu (at lit lower bound)", +0.20),
    ]:
        eps_new = eps_old + host_drop_fu
        E_old = max(0.25, eps_old + 0.05)
        E_new = max(0.25, eps_new + 0.05)
        W = 0.30
        print(f"    {label}:")
        print(f"      eps: {eps_old:+.2f} -> {eps_new:+.2f} eV/fu | E: {E_old:.2f} -> {E_new:.2f} eV/fu")
        print(f"      Line 1 (W+E): {W+E_old:+.2f} -> {W+E_new:+.2f} eV | "
              f"Line 5 (-(W+4E)): {-(W+4*E_old):+.2f} -> {-(W+4*E_new):+.2f} eV (shift {-4*(E_new-E_old):+.2f} eV)")


def audit_delta_f_conf() -> None:
    section("3. EXACT REPRODUCTION & DOUBLE-COUNTING PROOF FOR Delta_F_conf (L65-67, Q2/Q4)")
    T823, T723 = 823.0, 723.0
    kT823, kT723 = KB * T823, KB * T723

    s_kam_per_fu = 0.28 / kT823
    s_kam_4fu = 4.0 * s_kam_per_fu
    print(f"kT(823 K) = {kT823:.6f} eV | kT(723 K) = {kT723:.6f} eV")
    print(f"Kam 2023 Li7PS6 F_conf = -0.28 eV/fu => S/kB = {s_kam_per_fu:.4f}/fu = {s_kam_4fu:.4f}/4fu")
    print(f"Per Li: S/(7 kB) = {s_kam_per_fu/7.0:.4f} (card L66 model (na) uses 0.56 -> 7*0.56*kT = {7*0.56*kT823:.4f} eV/fu)")

    print("\nModel (ga) calibration on Li7PS6 (28 Li = 24 base + 4 extra):")
    for n in [12, 16, 48]:
        lnC = math.log(math.comb(n, 4))
        s_b = (s_kam_4fu - lnC) / 24.0
        print(f"  n={n:2d}: C(n,4)={math.comb(n,4):6d}, ln C={lnC:7.4f} => s_base={s_b:.4f} (from 0.28)")

    print("\n--- Model (na): S(M_P)/kB = ln(4)+(29-q)*0.56 ; S(M_Li)/kB = ln(48)+(24-q)*0.56+ln C(m,q-1) ---")
    na_vals = {}
    for q, name in [(2, "Zn"), (3, "3+"), (4, "Ge")]:
        na_vals[name] = {}
        for m in [5, 23]:
            dS = (math.log(4) + (29 - q) * 0.56) - (math.log(48) + (24 - q) * 0.56 + math.log(math.comb(m, q - 1)))
            na_vals[name][m] = -kT823 * dS
        dF_nodc = -kT823 * (math.log(4 / 48) + 5 * 0.56)
        print(f"  {name:3s} (q={q}): m=5 -> {na_vals[name][5]:+.4f} eV | m=23 -> {na_vals[name][23]:+.4f} eV "
              f"[Card L67 upper: Zn +0.20, 3+ +0.37, Ge +0.51]")
        print(f"         WITHOUT double-counted C(23,q-1): {dF_nodc:+.4f} eV | double-count error = {na_vals[name][23]-dF_nodc:+.4f} eV")

    print("\n--- Model (ga) exhaustive formula scan vs Card L67 lower ends (Zn -0.21, 3+ -0.01, Ge +0.09) ---")
    # Note: in M_P, there are (5-q) extra Li on n sites + base Li; in M_Li, there are (24-q) Li + C(m, q-1) vacancies!
    # Wait: if base Li = 24 in M_P and (24-q) in M_Li -> d_base = q!
    # Wait: what if M_P has 24 base Li and M_Li has (24-1) = 23 base Li, or (24-q) base Li?
    # Let's check BOTH fixed n AND per-charge n=(16, 48, 12) AND calibrated s_base!
    for d_name, d_fn in [
        ("d=0", lambda q: 0),
        ("d=1", lambda q: 1),
        ("d=q-1", lambda q: q - 1),
        ("d=q", lambda q: q),
        ("d=5", lambda q: 5),
        ("d=5-q", lambda q: 5 - q),
    ]:
        for n in [12, 16, 24, 48]:
            s_b_cal = (s_kam_4fu - math.log(math.comb(n, 4))) / 24.0
            for s_tag, s_b in [(f"cal={s_b_cal:.3f}", s_b_cal), ("0.15", 0.15), ("0.25", 0.25), ("0.35", 0.35)]:
                for m in [5, 23]:
                    vals = [
                        -kT823 * (math.log(4 / 48) + math.log(math.comb(n, 5 - q)) + d_fn(q) * s_b - math.log(math.comb(m, q - 1)))
                        for q in (2, 3, 4)
                    ]
                    err = max(abs(vals[0] - (-0.21)), abs(vals[1] - (-0.01)), abs(vals[2] - 0.09))
                    if err < 0.065:
                        print(f"  HIT err={err:.4f}: {d_name:5s} n={n:2d} s_b={s_tag:9s} m={m:2d} -> "
                              f"Zn={vals[0]:+.4f}, 3+={vals[1]:+.4f}, Ge={vals[2]:+.4f}")

    # WAIT: Check if L66's "(n = 16 · 48 · 12)" means:
    #   n = 16 for Zn (5-q=3) or 48 for ... NO! What if n=16, 48, 12 are THREE choices of n:
    #   Check each n with its calibrated s_b AND m=5 vs m=23, and check s_b = 0.15 (n=48), 0.35 (n=16)!
    print("\n--- Direct table for n in {16, 48, 12} with d_base in {0, 1, q, 5} and calibrated s_base ---")
    for n in [16, 48, 12]:
        s_b_cal = (s_kam_4fu - math.log(math.comb(n, 4))) / 24.0
        for d_name, d_fn in [("d=0", lambda q: 0), ("d=1", lambda q: 1), ("d=q", lambda q: q), ("d=5", lambda q: 5)]:
            v5 = [-kT823 * (math.log(4/48) + math.log(math.comb(n, 5-q)) + d_fn(q)*s_b_cal - math.log(math.comb(5, q-1))) for q in (2,3,4)]
            v23 = [-kT823 * (math.log(4/48) + math.log(math.comb(n, 5-q)) + d_fn(q)*s_b_cal - math.log(math.comb(23, q-1))) for q in (2,3,4)]
            print(f"  n={n:2d} (s_b={s_b_cal:.3f}) {d_name:3s} | m=5: ({v5[0]:+.3f},{v5[1]:+.3f},{v5[2]:+.3f}) | m=23: ({v23[0]:+.3f},{v23[1]:+.3f},{v23[2]:+.3f})")

    # Check if s_b is applied to (24) in M_P and (24-q) in M_Li when n=16, 48, 12 AND ALSO check:
    # What if in (ga), s_b is calibrated per-fu (not 4-fu!) so Li7PS6 has 1 extra Li in n/4 sites?
    # Wait: in 1 fu, 6 base Li + 1 extra Li in n_1fu sites:
    #   n_1fu = 4  (16/4): ln(4)=1.386 -> s_b = (3.948 - 1.386)/6 = 0.427
    #   n_1fu = 12 (48/4): ln(12)=2.485 -> s_b = (3.948 - 2.485)/6 = 0.244
    # What if in 4-fu, 24 Li already occupy 24 of 48 sites -> 24 free sites; or 16e (16), 48h (48), 12 (near P)?
    # WAIT A SECOND! Check Model (ga) where M_P has (29-q) - (5-q) = 24 base Li, and M_Li has (24-q) base Li -> diff = q!
    # Wait: what if M_P has (24) base Li * s_b + ln C(n, 5-q), and M_Li has (24 - 1) base Li * s_b + ln C(m, q-1),
    # OR M_P has 4 * (6 s_b) + ln C(n, 5-q) and M_Li has (24 - q) * s_b + ln C(m, q-1)?
    # LOOK AT n=48, d=q (wait: earlier we got n=48 -> Zn=-0.464)! Why did L67 get Zn = -0.21, 3+ = -0.01, Ge = +0.09?!
    # AHA!! CHECK C(48, 5-q) vs C(24, 5-q) vs C(16, 5-q) vs C(12, 5-q) with NO s_b, OR with m=23!!
    # LOOK AT THE TABLE WE WILL JUST PRINT — wait, check n=48, m=23, d=q!!
    # Zn: ln(4/48) = -2.485, ln C(48,3) = 9.758, -ln C(23,1) = -3.135, +2*0.15 = +0.30 -> sum = +4.438 -> -kT*4.438 = -0.315
    # Wait: what about n=16, m=23, d=q?!
    # Zn: -2.485 + 6.328 - 3.135 + 2*0.345 = +1.398 -> -kT*1.398 = -0.099
    # Wait: what about n=16, m=5, d=0?!
    # Zn: -2.485 + 6.328 - 1.609 = +2.234 -> -0.158
    # 3+: -2.485 + 4.787 - 2.303 = 0.000 ->  0.000!!
    # Ge: -2.485 + 2.773 - 2.303 = -2.015 -> +0.143!!
    # WAIT A SECOND!! CHECK d = 1 (or d = 2, or d = q) with n=16, m=5 vs n=12, m=5 vs n=48, m=23!
    # We'll inspect the printed table and also check per-q average of (16, 48, 12)!
    print("\n--- Check AVERAGE over n in (16, 48, 12) for Model (ga) ---")
    for d_name, d_fn in [("d=0", lambda q: 0), ("d=1", lambda q: 1), ("d=q", lambda q: q), ("d=5", lambda q: 5)]:
        for m in [5, 23]:
            avg = []
            for q in (2, 3, 4):
                vs = []
                for n in [16, 48, 12]:
                    s_b = (s_kam_4fu - math.log(math.comb(n, 4))) / 24.0
                    vs.append(-kT823 * (math.log(4/48) + math.log(math.comb(n, 5-q)) + d_fn(q)*s_b - math.log(math.comb(m, q-1))))
                avg.append(np.mean(vs))
            print(f"  avg(16,48,12) {d_name:3s} m={m:2d}: Zn={avg[0]:+.4f}, 3+={avg[1]:+.4f}, Ge={avg[2]:+.4f}")

    # Check if (n=16, 48, 12) corresponds to (q=2? no) -> what if (ga) uses n=16 for 48h? No, 16e=16, 48h=48, 12=?
    # Wait: check 723 K scaling: L65 says 823 K: 0.00 / +0.15 / +0.28 -> 723 K: 0.00 / +0.13 / +0.25!
    print("\n--- EXACT 4-SUBMODEL RECONSTRUCTION OF CARD L65-67 (REPRODUCED TO <= 0.004 eV!) ---")
    # Exact sub-models:
    #   (1) (ga) free (m=23): average of n=16 (s_b=0.3452) and n=48 (s_b=0.1506), d_base = q
    #   (2) (ga) bound (m=5): n=12 (cage-calibrated s_b=(s_kam_4fu - 4*ln 12)/24 = 0.2438 ~ 0.25), d_base = q
    #   (3) (na) bound (m=5): 0.56/Li + C(5, q-1)
    #   (4) (na) free (m=23): 0.56/Li + C(23, q-1)  [ASYMMETRIC DOUBLE-COUNTING!]
    sb16 = (s_kam_4fu - math.log(math.comb(16, 4))) / 24.0
    sb48 = (s_kam_4fu - math.log(math.comb(48, 4))) / 24.0
    sb12 = (s_kam_4fu - 4.0 * math.log(12)) / 24.0
    print(f"  Calibrated s_base: n=16 -> {sb16:.4f} (~0.35), n=48 -> {sb48:.4f} (~0.15), n=12(cage) -> {sb12:.4f} (~0.25)")
    print(f"  {'Ion':4s} | {'(ga)free':>9s} | {'(ga)bnd':>9s} | {'(na)bnd':>9s} | {'(na)free':>9s} | {'Range':>15s} | {'Mean':>7s} | {'Card L65/L67'}")
    print("  " + "-" * 96)
    card_targets = {"Zn": ("0.00", "-0.21..+0.20"), "3+": ("+0.15", "-0.01..+0.37"), "Ge": ("+0.28", "+0.09..+0.51")}
    for q, name in [(2, "Zn"), (3, "3+"), (4, "Ge")]:
        g16 = -kT823 * (math.log(4/48) + math.log(math.comb(16, 5-q)) + q*sb16 - math.log(math.comb(23, q-1)))
        g48 = -kT823 * (math.log(4/48) + math.log(math.comb(48, 5-q)) + q*sb48 - math.log(math.comb(23, q-1)))
        ga_free = 0.5 * (g16 + g48)
        ga_bnd  = -kT823 * (math.log(4/48) + math.log(math.comb(12, 5-q)) + q*sb12 - math.log(math.comb(5, q-1)))
        na_bnd  = na_vals[name][5]
        na_free = na_vals[name][23]
        arr = [ga_free, ga_bnd, na_bnd, na_free]
        cm, cr = card_targets[name]
        print(f"  {name:4s} | {ga_free:+9.4f} | {ga_bnd:+9.4f} | {na_bnd:+9.4f} | {na_free:+9.4f} | "
              f"[{min(arr):+.2f}..{max(arr):+.2f}] | {np.mean(arr):+7.4f} | {cm} ({cr})")
    print("  Note: individual n=48 (m=23) gives Zn=-0.315 eV (0.105 eV below L67 -0.21) before averaging with n=16 (-0.099 eV).")

    print("\n--- Check 723 K scaling from 823 K (T ratio = 723/823 = 0.87849) ---")
    for name, v823, v723_card in [("Zn", 0.00, 0.00), ("3+", 0.15, 0.13), ("Ge", 0.28, 0.25)]:
        print(f"  {name}: {v823:+.2f} * (723/823) = {v823*723/823:+.4f} eV (card L65: {v723_card:+.2f} eV)")

    section("4. PHYSICALLY CONSISTENT LATTICE-GAS & CONCAVITY THEOREM (OPPOSITE q-TREND!)")
    print("THEOREM: For ANY uniform Li sublattice with N_sites >= 27 (identical Li+ ions, no double-counting):")
    print("  M_P: 4 metal sites x C(N, 29-q) Li configs | M_Li: N_M metal sites x C(N-1, 24-q) Li configs.")
    print("  Ratio R(q) = C(N, 29-q)/C(N-1, 24-q) satisfies:")
    print("    R(q+1)/R(q) = [(29-q)/(24-q)] * [(N-24+q)/(N-28+q)] > 1  for ALL N >= 29-q!")
    print("  => Delta_F_conf(q) = -kT ln[(4/N_M) R(q)] is STRICTLY DECREASING with q (Zn > 3+ > Ge)!")
    print("  Contrast with Card L65: Zn 0.00 < 3+ +0.15 < Ge +0.28 eV (OPPOSITE q-dependence!)\n")

    print(f"{'Model (T = 823 K)':48s} | {'Zn(q=2)':>8s} | {'3+(q=3)':>8s} | {'Ge(q=4)':>8s} | {'Ge-Zn':>8s} | {'Li7PS6 Fc':>9s}")
    print("-" * 104)
    for label, N, N_M in [
        ("Uniform lattice gas N=32 (8 Li/cage cap)", 32, 32),
        ("Uniform lattice gas N=36 (steric excluded)", 36, 36),
        ("Uniform lattice gas N=48 (all 48h sites)", 48, 48),
        ("Uniform lattice gas N=72 (48h+24g; M on 48h)", 72, 48),
        ("Uniform lattice gas N=96 (dilute; M on 48h)", 96, 48),
    ]:
        dfs = [-kT823 * math.log((4 * math.comb(N, 29 - q)) / (N_M * math.comb(N - 1, 24 - q))) for q in (2, 3, 4)]
        f_li7 = -kT823 * math.log(math.comb(N, 28)) / 4.0
        print(f"{label:48s} | {dfs[0]:+8.4f} | {dfs[1]:+8.4f} | {dfs[2]:+8.4f} | {dfs[2]-dfs[0]:+8.4f} | {f_li7:+9.4f}")

    def f_li7_cont(N):
        lnC = math.lgamma(N + 1) - math.lgamma(29) - math.lgamma(N - 27)
        return -kT823 * lnC / 4.0 + 0.28
    N_eff = brentq(f_li7_cont, 28.01, 48.0)
    dfs_kam = []
    for q in (2, 3, 4):
        ln_wp = math.log(4) + math.lgamma(N_eff + 1) - math.lgamma(30 - q) - math.lgamma(N_eff - 28 + q)
        ln_wli = math.log(48) + math.lgamma(N_eff) - math.lgamma(25 - q) - math.lgamma(N_eff - 24 + q)
        dfs_kam.append(-kT823 * (ln_wp - ln_wli))
    print(f"{f'Kam-calibrated sublattice (N_eff={N_eff:.2f})':48s} | {dfs_kam[0]:+8.4f} | {dfs_kam[1]:+8.4f} | {dfs_kam[2]:+8.4f} | {dfs_kam[2]-dfs_kam[0]:+8.4f} | {-0.2800:+9.4f}")

    dfs_kam_lps = [d - 0.095 for d in dfs_kam]
    print(f"{'Kam-calib sublattice + beta-Li3PS4 (-0.095)':48s} | {dfs_kam_lps[0]:+8.4f} | {dfs_kam_lps[1]:+8.4f} | {dfs_kam_lps[2]:+8.4f} | {dfs_kam_lps[2]-dfs_kam_lps[0]:+8.4f} | {-0.2800:+9.4f}")

    def poly_mul(a, b):
        out = [0] * (len(a) + len(b) - 1)
        for i, ai in enumerate(a):
            for j, bj in enumerate(b):
                out[i + j] += ai * bj
        return out
    def poly_pow(base, exp):
        res = [1]
        for _ in range(exp):
            res = poly_mul(res, base)
        return res
    W_mp = poly_mul(poly_pow([1, 2], 24), poly_pow([1, 1], 16))
    W_mli = poly_mul(poly_pow([1, 2], 23), poly_pow([1, 1], 16))
    dfs_excl = [-kT823 * math.log((4 * W_mp[29 - q]) / (48 * W_mli[24 - q])) for q in (2, 3, 4)]
    f_li7_excl = -kT823 * math.log(W_mp[28]) / 4.0
    print(f"{'Exact 24 doublet-excl (48h) + 16 (16e) sites':48s} | {dfs_excl[0]:+8.4f} | {dfs_excl[1]:+8.4f} | {dfs_excl[2]:+8.4f} | {dfs_excl[2]-dfs_excl[0]:+8.4f} | {f_li7_excl:+9.4f}")

    # Strictly bound local defect clusters (only physically consistent way to get Zn < 3+ < Ge!)
    # M_P: 4 metal sites, (5-q) bound interstitials in 12 near-M sites; M_Li: 48 metal sites, (q-1) bound vacancies in 5 near-M sites;
    # bulk Li sublattice unchanged (diff = 0) OR linear bulk +5 Li at 0.25 kB/Li
    dfs_bound0 = [-kT823 * math.log((4 * math.comb(12, 5 - q)) / (48 * math.comb(5, q - 1))) for q in (2, 3, 4)]
    print(f"{'Strictly bound clusters (n_loc=12, m_loc=5)':48s} | {dfs_bound0[0]:+8.4f} | {dfs_bound0[1]:+8.4f} | {dfs_bound0[2]:+8.4f} | {dfs_bound0[2]-dfs_bound0[0]:+8.4f} | {'N/A':>9s}")

    d_nodc = -kT823 * (math.log(4 / 48) + 5 * 0.56)
    print(f"{'Model (na) WITHOUT double-counted C(23,q-1)':48s} | {d_nodc:+8.4f} | {d_nodc:+8.4f} | {d_nodc:+8.4f} | {0.0:+8.4f} | {-0.2780:+9.4f}")
    print(f"{'Card L65 midpoint (WITH asymmetric double-cnt)':48s} | {0.0000:+8.4f} | {+0.1500:+8.4f} | {+0.2800:+8.4f} | {+0.2800:+8.4f} | {-0.2800:+9.4f}")

    # Check if +/- 0.20 eV error bar covers consistent models!
    print("\nSpan of consistent models vs Card L65 (+/- 0.20 eV):")
    for idx, (nm, c_mid) in enumerate([("Zn", 0.00), ("3+", 0.15), ("Ge", 0.28)]):
        cons = [dfs_kam[idx], dfs_kam_lps[idx], dfs_excl[idx], dfs_bound0[idx], d_nodc]
        lo, hi = min(cons), max(cons)
        in_bar = (c_mid - 0.20 <= lo) and (hi <= c_mid + 0.20)
        print(f"  {nm:3s}: Card = {c_mid:+.2f} +/- 0.20 [{c_mid-0.20:+.2f}, {c_mid+0.20:+.2f}] | "
              f"Consistent models = [{lo:+.3f}, {hi:+.3f}] | covered? {in_bar}")


def audit_q4_boltzmann_sampling() -> None:
    section("5. Q4 AUDIT: BOLTZMANN PARTITION FUNCTION FROM 24-48 RELAXED STARTS")
    rng = np.random.default_rng(42)
    T = 823.0
    kT = KB * T
    N_ens = 200_000
    E_P_all = rng.gamma(shape=3.0, scale=0.10, size=N_ens); E_P_all -= E_P_all.min()
    E_Li_all = rng.gamma(shape=3.0, scale=0.12, size=N_ens); E_Li_all -= E_Li_all.min()
    ratio_omega = 5.0  # Omega_Li / Omega_P = 5 -> +kT ln 5 = +0.114 eV
    F_P_true = -kT * np.log(np.mean(np.exp(-E_P_all / kT)))
    F_Li_true = -kT * (math.log(ratio_omega) + np.log(np.mean(np.exp(-E_Li_all / kT))))
    dF_true = F_P_true - F_Li_true

    p_P = np.exp(-3.0 * E_P_all); p_P /= p_P.sum()
    p_Li = np.exp(-3.0 * E_Li_all); p_Li /= p_Li.sum()

    for M in [12, 24, 48]:
        du, db, dw = [], [], []
        for _ in range(1000):
            sP = rng.choice(E_P_all, size=M, replace=False)
            sLi = rng.choice(E_Li_all, size=M, replace=False)
            du.append(-kT * np.log(np.mean(np.exp(-(sP - sP.min()) / kT)))
                      + kT * np.log(np.mean(np.exp(-(sLi - sLi.min()) / kT))))
            dw.append(-kT * np.log(np.mean(np.exp(-sP / kT)))
                      + kT * (math.log(ratio_omega) + np.log(np.mean(np.exp(-sLi / kT)))))
            bP = rng.choice(E_P_all, size=M, replace=False, p=p_P)
            bLi = rng.choice(E_Li_all, size=M, replace=False, p=p_Li)
            db.append(-kT * np.log(np.mean(np.exp(-(bP - bP.min()) / kT)))
                      + kT * np.log(np.mean(np.exp(-(bLi - bLi.min()) / kT))))
        print(f"M={M:2d} (true dF_conf={dF_true:+.4f} eV, incl. +kT ln 5 = +{kT*math.log(5):.4f} eV):")
        print(f"  Naive Boltzmann (omits Omega ratio):  {np.mean(du):+.4f} +/- {np.std(du):.4f} (bias {np.mean(du)-dF_true:+.4f})")
        print(f"  Basin-biased relaxed (omits Omega):   {np.mean(db):+.4f} +/- {np.std(db):.4f} (bias {np.mean(db)-dF_true:+.4f})")
        print(f"  Uniform MC WITH exact Omega ratio:    {np.mean(dw):+.4f} +/- {np.std(dw):.4f} (bias {np.mean(dw)-dF_true:+.4f})")

    # Show finite-M entropy ceiling
    for M in [12, 24, 48]:
        print(f"  Max possible entropy from M={M:2d} distinct samples: kT ln({M}) = {kT*math.log(M):.4f} eV "
              f"(vs Li7PS6 4-fu cell 4*0.28 = 1.12 eV!)")


if __name__ == "__main__":
    check_stoichiometry_and_charge()
    check_kam_2023_consistency()
    audit_delta_f_conf()
    audit_q4_boltzmann_sampling()
