#!/usr/bin/env python3
"""Independent audit of coat.py, gen.py, SE conservation, pairwise cohesion, and 2 um small-model scaling (Q5).

Usage:
    python3 audit_q5_coat_model.py --repo-dir <repo_root> --pack-dir <extracted_pack_dir>
"""
import argparse
import glob
import importlib.util
import math
import os
import re

import numpy as np


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def block(text, a, b):
    i = text.index(a)
    return text[i:text.index(b, i)]


def parse_ced_matrix(text):
    blk = block(text, "fix mC all", "fix m9 all")
    nums = [float(x) for x in re.findall(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?", blk.split("\n", 1)[1])]
    n = int(round(math.sqrt(len(nums))))
    assert n * n == len(nums), f"Expected square matrix, got {len(nums)}"
    return [nums[i * n:(i + 1) * n] for i in range(n)]


def shell_thickness(x, RP=4.5, RS=2.0, rA=4.85, rS=1.64):
    wP, wS, wE = 80 * 0.7 / 98 * 100, 80 * 0.3 / 98 * 100, 18 / 98 * 100
    VP, VS, VE = wP / rA, wS / rA, wE / rS
    lo, hi = 0.0, 2.0
    for _ in range(100):
        d = 0.5 * (lo + hi)
        v = ((1.0 + d / RP) ** 3 - 1.0) * VP + ((1.0 + d / RS) ** 3 - 1.0) * VS
        if v < x * VE:
            lo = d
        else:
            hi = d
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir", required=True)
    ap.add_argument("--pack-dir", required=True)
    args = ap.parse_args()

    repo = os.path.abspath(args.repo_dir)
    pack = os.path.abspath(args.pack_dir)
    gen = load_module("gen_pilot", os.path.join(repo, "docs/data/mixer_size_pilot_20261229/gen.py"))
    m = gen.load(repo)

    CG = 151.4
    RP, RS, rA, rS = 4.5, 2.0, 4.85, 1.64

    print("=" * 88)
    print("Q5-1. COAT.PY SHELL GEOMETRY, DENSITY, MASS CONSERVATION, AND PARTICLE BUDGET")
    print("=" * 88)
    p0, rpm0, t0 = gen.make(m, 2.0, "C", bo1=21.244 * 4, fr=0.0827)
    p0_u, _, t0_u = gen.make(m, 2.0, "U", bo1=21.244 * 4, fr=0.0827)
    p1_u, _, _ = gen.make(m, 1.0, "U", bo1=21.244, fr=0.0827)
    p1_c, _, _ = gen.make(m, 1.0, "C", bo1=21.244, fr=0.0827)

    print(f"Baseline 1 um plan: n_P={p1_u['n']['AM_P']} n_S={p1_u['n']['AM_S']} n_SE={p1_u['n']['SE']} R_drum={p1_u['R']*1e3:.4f}mm L={p1_u['L']*1e3:.4f}mm dt={p1_u['dt']:.4e} ({p1_u['dt_by']})")
    print(f"Baseline 2 um plan: n_P={p0['n']['AM_P']} n_S={p0['n']['AM_S']} n_SE={p0['n']['SE']} R_drum={p0['R']*1e3:.4f}mm L={p0['L']*1e3:.4f}mm dt={p0['dt']:.4e} ({p0['dt_by']})")
    print(f"Composition check: make_mixer_deck wt = { {k: round(v, 4) for k, v in p0['wt'].items()} }, phi = { {k: round(v, 5) for k, v in p0['phi'].items()} }")

    # Actual npz particle counts, radii, total SE conservation
    print("\n--- Actual .npz particle inventory & SE conservation (from pack frames/) ---")
    inv = {}
    for run in ("M83_U", "M83_C", "X25_C", "X50_C", "SE2_N0"):
        f0 = sorted(glob.glob(os.path.join(pack, "frames", f"{run}_*.npz")))[0]
        z = np.load(f0)
        t = z["type"]
        r = z["radius"]
        nP = int(np.sum(t == 1))
        nS = int(np.sum(t == 2))
        nE = int(np.sum(t == 3))
        rP_um = float(r[t == 1][0] / (CG * 1e-6))
        rS_um = float(r[t == 2][0] / (CG * 1e-6))
        rE_um = float(r[t == 3][0] / (CG * 1e-6))
        has_shell = run.startswith("X")
        v_core_P = nP * (4.0 / 3.0) * math.pi * (RP ** 3)
        v_core_S = nS * (4.0 / 3.0) * math.pi * (RS ** 3)
        v_shell_P = nP * (4.0 / 3.0) * math.pi * (rP_um ** 3 - RP ** 3) if has_shell else 0.0
        v_shell_S = nS * (4.0 / 3.0) * math.pi * (rS_um ** 3 - RS ** 3) if has_shell else 0.0
        v_free_SE = nE * (4.0 / 3.0) * math.pi * (rE_um ** 3)
        v_tot_SE = v_shell_P + v_shell_S + v_free_SE
        v_tot_AM = v_core_P + v_core_S
        v_tot = v_tot_AM + v_tot_SE
        phi_SE = v_tot_SE / v_tot
        wt_SE = (v_tot_SE * rS) / (v_tot_SE * rS + v_tot_AM * rA) * 100.0
        wt_P_of_AM = v_core_P / v_tot_AM * 100.0
        sh_frac_of_SE = (v_shell_P + v_shell_S) / v_tot_SE * 100.0
        sh_P_share = (v_shell_P / (v_shell_P + v_shell_S) * 100.0) if (v_shell_P + v_shell_S) > 0 else 0.0
        inv[run] = dict(nP=nP, nS=nS, nE=nE, rP=rP_um, rS=rS_um, rE=rE_um, v_tot_SE=v_tot_SE, v_tot=v_tot, phi_SE=phi_SE, wt_SE=wt_SE)
        print(f"  {run:<7s}: nP={nP} nS={nS} nSE={nE} | R_real=({rP_um:.4f}, {rS_um:.4f}, {rE_um:.4f}) um | "
              f"V_SE={v_tot_SE:.1f} um3 (shell={sh_frac_of_SE:5.2f}%, of which AM_P={sh_P_share:4.1f}% AM_S={100-sh_P_share if sh_P_share else 0:4.1f}%) | "
              f"phi_SE={phi_SE:.5f} wt_SE={wt_SE:.3f}% AM_P/(AM)={wt_P_of_AM:.2f}% | V_tot={v_tot:.1f}")

    # Check if nP, nS changed across X25_C / X50_C vs M83_C!
    for run in ("X25_C", "X50_C"):
        dP_cnt = inv[run]["nP"] - inv["M83_C"]["nP"]
        dS_cnt = inv[run]["nS"] - inv["M83_C"]["nS"]
        dV_se_pct = 100.0 * (inv[run]["v_tot_SE"] - inv["M83_C"]["v_tot_SE"]) / inv["M83_C"]["v_tot_SE"]
        dV_tot_pct = 100.0 * (inv[run]["v_tot"] - inv["M83_C"]["v_tot"]) / inv["M83_C"]["v_tot"]
        print(f"  Delta {run} vs M83_C: dnP={dP_cnt:+d}, dnS={dS_cnt:+d}, dV_SE={dV_se_pct:+.3f}%, dV_solid={dV_tot_pct:+.3f}%, dphi_SE={inv[run]['phi_SE']-inv['M83_C']['phi_SE']:+.5f}")

    print("\n" + "=" * 88)
    print("Q5-2. COAT.PY SHELL MASS/DENSITY/TIMESTEP/FILL-RATIO & PAIRWISE COHESION AUDIT")
    print("=" * 88)
    ced_u = parse_ced_matrix(t0_u)
    ced_c = parse_ced_matrix(t0)
    names = ("AM_P", "AM_S", "SE", "WALL")

    def inspect_arm(label, d_um, rho_map, ced_mat, E_map, dt_deck):
        d_m = {k: v * 1e-6 * CG for k, v in d_um.items()}
        print(f"\n[{label}] d_real={d_um} | rho={rho_map}")
        # Rayleigh dt check with actual density and radius
        dts = {}
        for t in ("AM_P", "AM_S", "SE"):
            nu = m._nu_of(t)
            G = E_map[t] / (2.0 * (1.0 + nu))
            dts[t] = 0.2 * math.pi * (d_m[t] / 2.0) * math.sqrt(rho_map[t] * 1000.0 / G) / (0.1631 * nu + 0.8766)
        print(f"  Rayleigh dt (deck={dt_deck:.4e}): AM_P={dts['AM_P']:.4e}, AM_S={dts['AM_S']:.4e}, SE={dts['SE']:.4e} -> safe={dt_deck <= min(dts.values())*(1+1e-3)}")

        # Pairwise F0, Bo, overlap, U_sep
        W = {t: (4.0 / 3.0) * math.pi * ((d_m[t] / 2.0) ** 3) * (rho_map[t] * 1000.0) * 9.81 for t in ("AM_P", "AM_S", "SE")}
        fss = None
        rows = []
        for i in range(4):
            for j in range(i, 4):
                ti, tj = names[i], names[j]
                if ti == "WALL" and tj == "WALL":
                    continue
                rs = m.rstar_pair(ti, tj, d_m)
                es = m.estar_pair(ti, tj, E_map)
                c = ced_mat[i][j]
                f0 = m.f0_pair(c, rs, es)
                ov = m.pair_overlap(c, ti, tj, d_m, E_map)
                rmin = min(d_m[t] / 2.0 for t in (ti, tj) if t != "WALL")
                d0 = ov * rmin
                u_sep = (2.0 * math.pi * rs * c) * (d0 ** 2) / 10.0
                w_min = W[ti] if tj == "WALL" else (W[tj] if ti == "WALL" else min(W[ti], W[tj]))
                bo_act = f0 / w_min
                if ti == "SE" and tj == "SE":
                    fss = f0
                rows.append((f"{ti}-{tj}", c, rs * 1e3, es, f0, bo_act, ov * 100.0, u_sep))
        print(f"  {'Pair':<10s} {'CED':>10s} {'R*(mm)':>8s} {'F0(N)':>10s} {'F0/Fss':>7s} {'Bo_act':>8s} {'d0/r%':>7s} {'U_sep(J)':>10s}")
        for nm, c, rsmm, es, f0, bo_act, ovp, usep in rows:
            print(f"  {nm:<10s} {c:10.4g} {rsmm:8.4f} {f0:10.4e} {f0/fss:7.4f} {bo_act:8.3f} {ovp:7.4f} {usep:10.3e}")

    E_small = p0["E"]
    dt_small = float(f"{p0['dt']:.4g}")
    inspect_arm("M83_U (2um small, rho=0.1)", {"AM_P": 9.0, "AM_S": 4.0, "SE": 2.0}, {"AM_P": 4.85, "AM_S": 4.85, "SE": 1.64}, ced_u, E_small, dt_small)
    inspect_arm("M83_C (2um small, surface=SE)", {"AM_P": 9.0, "AM_S": 4.0, "SE": 2.0}, {"AM_P": 4.85, "AM_S": 4.85, "SE": 1.64}, ced_c, E_small, dt_small)

    for x in (0.25, 0.50):
        d = shell_thickness(x)
        fP = (1.0 + d / RP) ** 3
        fS = (1.0 + d / RS) ** 3
        dP = (rA + (fP - 1.0) * rS) / fP
        dS = (rA + (fS - 1.0) * rS) / fS
        # Exact coat.py call for fix mC all
        base = dict(m.D_REAL_UM)
        m.D_REAL_UM.update(AM_P=2 * (RP + d), AM_S=2 * (RS + d))
        try:
            p1, _, t1 = gen.make(m, 2.0, "C", bo1=21.244 * 4, fr=0.0827)
        finally:
            m.D_REAL_UM.update(base)
        ced_x = parse_ced_matrix(t1)
        n1, n2 = p0["n"]["AM_P"], p0["n"]["AM_S"]
        mP = n1 * dP * fP * (RP ** 3)
        mS = n2 * dS * fS * (RS ** 3)
        w1 = mP / (mP + mS)
        # Check exact vs plan-rounded w1
        wP_exact = 80 * 0.7 / 98
        wS_exact = 80 * 0.3 / 98
        mP_ex = wP_exact * (1.0 + (fP - 1.0) * (rS / rA))
        mS_ex = wS_exact * (1.0 + (fS - 1.0) * (rS / rA))
        w1_ex = mP_ex / (mP_ex + mS_ex)
        print(f"\n  [coat.py x={x:.2f}] d={d:.4f} um | fP={fP:.4f} (+{(fP-1)*100:.1f}% vol) fS={fS:.4f} (+{(fS-1)*100:.1f}% vol) | "
              f"dP={dP:.4f} dS={dS:.4f} g/cm3 | w1(coat.py)={w1:.6f} vs w1(exact)={w1_ex:.6f}")
        print(f"    shell SE per particle: AM_P={((RP+d)**3-RP**3)/1.0**3:.2f} SE-2um-equiv, AM_S={((RS+d)**3-RS**3)/1.0**3:.2f} SE-2um-equiv "
              f"| shell mass ratio AM_S/AM_P = {((fS-1)*rS/rA)/((fP-1)*rS/rA):.3f}x per unit core mass!")
        inspect_arm(f"X{int(x*100)}_C (coat.py)", {"AM_P": 2*(RP+d), "AM_S": 2*(RS+d), "SE": 2.0}, {"AM_P": dP, "AM_S": dS, "SE": 1.64}, ced_x, E_small, dt_small)

        # Also check what happens if E_AM were softened to SE shell modulus (E_SE = 2e8 Pa) vs kept at E_AM = 1.037e9 Pa
        E_soft_shell = dict(E_small)
        E_soft_shell["AM_P"] = E_small["SE"]
        E_soft_shell["AM_S"] = E_small["SE"]
        d_m = {"AM_P": 2*(RP+d)*1e-6*CG, "AM_S": 2*(RS+d)*1e-6*CG, "SE": 2.0e-6*CG}
        # Compare U_sep for AM_P-SE under E_AM=1.037e9 vs E_shell=2e8 at SAME F0
        es_hard = m.estar_pair("AM_P", "SE", E_small)
        es_soft = m.estar_pair("AM_P", "SE", E_soft_shell)
        # U_sep = (9/10) ... scales as E*^(-2/3) at fixed F0
        usep_ratio = (es_soft / es_hard) ** (-2.0 / 3.0)
        es_aa_hard = m.estar_pair("AM_P", "AM_P", E_small)
        es_aa_soft = m.estar_pair("AM_P", "AM_P", E_soft_shell)
        usep_aa_ratio = (es_aa_soft / es_aa_hard) ** (-2.0 / 3.0)
        print(f"    Stiffness artifact (keeping hard E_AM=1.037e9 on LPSCl shell vs E_SE=2e8 at fixed F0):")
        print(f"      AM_P-SE E*: {es_hard:.3e} vs {es_soft:.3e} -> U_sep_soft/U_sep_hard = {usep_ratio:.3f}x")
        print(f"      AM_P-AM_P E*: {es_aa_hard:.3e} vs {es_aa_soft:.3e} -> U_sep_soft/U_sep_hard = {usep_aa_ratio:.3f}x")

    print("\n" + "=" * 88)
    print("Q5-3. 2 um SMALL-MODEL (Bo=21.244) vs 1 um REFERENCE SCALING AUDIT")
    print("=" * 88)
    for d_se in (1.0, 2.0, 3.0, 4.0):
        p_d, _, t_d = gen.make(m, d_se, "U", bo1=21.244 if d_se == 1.0 else 21.244 * (d_se**2 if d_se == 2.0 else 1.0), fr=0.0827)
        # wait: compute geometric ratios purely for d_se
        bP = d_se / 9.0
        bS = d_se / 4.0
        # F0_AM-SE / F0_SE-SE = sqrt(g_A) * R*_AM-SE / R*_SE-SE
        r_ratio_P = (4.5 * (d_se / 2.0) / (4.5 + d_se / 2.0)) / (d_se / 4.0)
        r_ratio_S = (2.0 * (d_se / 2.0) / (2.0 + d_se / 2.0)) / (d_se / 4.0)
        # Figueroa 2009 R1 = Bo_SS / Bo_AS = sqrt(g_S/g_A) * (1+beta)/2
        R1_P_U = math.sqrt(10.0) * (1.0 + bP) / 2.0
        R1_P_C = 1.0 * (1.0 + bP) / 2.0
        R1_S_U = math.sqrt(10.0) * (1.0 + bS) / 2.0
        R1_S_C = 1.0 * (1.0 + bS) / 2.0
        # Projected SE area / AM total surface area (constant converting `on` -> `contact_area_pct`)
        # Using exact 1 um / 2 um plan counts
        p_g, _, _ = gen.make(m, d_se, "U", bo1=21.244, fr=0.0827)
        S_AM = p_g["n"]["AM_P"] * 4.0 * math.pi * 4.5**2 + p_g["n"]["AM_S"] * 4.0 * math.pi * 2.0**2
        A_SE_tot = p_g["n"]["SE"] * math.pi * (d_se / 2.0) ** 2
        const_on_to_proj = A_SE_tot / S_AM
        # Solid-angle cap factor om for AM_P and AM_S
        sP = (d_se / 2.0) / (4.5 + d_se / 2.0)
        omP = 0.5 * (1.0 - math.sqrt(1.0 - sP * sP))
        sS = (d_se / 2.0) / (2.0 + d_se / 2.0)
        omS = 0.5 * (1.0 - math.sqrt(1.0 - sS * sS))
        # Packing geometry: max SE monolayer on AM_P (approx 0.9069 / omP)
        max_mono_P = 0.9069 / omP
        max_mono_S = 0.9069 / omS
        print(f"  d_SE={d_se:.0f}um: n_SE={p_g['n']['SE']:5d} | beta_P={bP:.3f} beta_S={bS:.3f} | "
              f"F_AP-SE/F_SS(U/C)={r_ratio_P*math.sqrt(0.1):.3f}/{r_ratio_P:.3f}  F_AS-SE/F_SS(U/C)={r_ratio_S*math.sqrt(0.1):.3f}/{r_ratio_S:.3f} | "
              f"Figueroa R1_P(U/C)={R1_P_U:.3f}/{R1_P_C:.3f} R1_S(U/C)={R1_S_U:.3f}/{R1_S_C:.3f} | "
              f"A_SE_tot/S_AM={const_on_to_proj:.4f} | max_mono(P/S)={max_mono_P:.0f}/{max_mono_S:.0f}")


if __name__ == "__main__":
    main()
