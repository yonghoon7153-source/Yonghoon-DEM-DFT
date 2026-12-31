#!/usr/bin/env python3
"""Quantitative audit of Q1 (U_on, Marcus U1, back-ET, PF6- bias, prefactor, Eabs),
Q2 (CORE basis spatial extent), Q3 (Stage 2 solvation/concentration shift),
Q4 (Saveant concerted DET), Q6 (dU1/dlam, actual 3D vdW/COSMO cavity radii &
Marcus lambda_out across all Stage-1 species + Pekar factor), and Q7 (Gate G3
Li+ vs Na+ bare-cluster electrostatic shift).
"""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import json
import math
import os
import numpy as np
from scipy.optimize import brentq

ROOT = f"{_REPO_ROOT}/db/inputs/sib_reduction_2026_12_30"
OUT_JSON = f"{_OUT_DIR}/q1_q4_q6_audit.json"

# Exact constants from tools/sib/red_orca.py:43-46
EV = 27.211386245988
KCAL = 627.5094740631
KT = 8.617333262e-5 * 298.15              # 0.0256925791 eV
KTH = 1.380649e-23 * 298.15 / 6.62607015e-34  # 6.2123577e12 s^-1
E2_8PIEPS0_EV_ANG = 14.39964547842567 / 2.0   # e^2/(8*pi*eps0) in eV*Angstrom = 7.19982274
E2_4PIEPS0_EV_ANG = 14.39964547842567         # e^2/(4*pi*eps0) in eV*Angstrom

def delta(k0, nu=KTH):
    return KT * math.log(nu / k0)

def u_electron_code(E1, lam, d):
    """Exact formula in red_orca.py:491."""
    return E1 + (2.0 * math.sqrt(lam * d) - lam if lam > d else d)

def dg_et_barrier(dg_et, lam, fermi_sea=True):
    """Forward ET barrier: Marcus parabola in normal region; electrode Fermi-sea limit for |dg_et| > lam."""
    if fermi_sea:
        if dg_et >= lam:
            return dg_et
        if dg_et <= -lam:
            return 0.0
    return (lam + dg_et) ** 2 / (4.0 * lam)

def solve_exact_steady_state(E1, lam, dg2_bar, k0=1.0, nu1=KTH, nu2=KTH, fermi_sea=True):
    """Solve k_eff(U) = k1(U)*k2 / (k_-1(U) + k2) = k0 exactly for U (relative to E1=0 if E1=0)."""
    k2 = nu2 * math.exp(-max(0.0, dg2_bar) / KT)
    def f(u):
        dg_et = u - E1
        dg1_f = dg_et_barrier(dg_et, lam, fermi_sea=fermi_sea)
        dg1_r = dg1_f - dg_et
        # Use log-domain to avoid overflow/underflow:
        # 1/k_eff = 1/k1 + 1/k_PE
        # ln(1/k1) = dg1_f/KT - ln(nu1)
        # ln(1/k_PE) = (dg_et + max(0, dg2_bar))/KT - ln(nu2)
        a = dg1_f / KT - math.log(nu1)
        b = (dg_et + max(0.0, dg2_bar)) / KT - math.log(nu2)
        m = max(a, b)
        ln_inv_keff = m + math.log(math.exp(a - m) + math.exp(b - m))
        return -ln_inv_keff - math.log(k0)
    return brentq(f, E1 - 5.0, E1 + 5.0, xtol=1e-12)

def saveant_u_det(E_rxn, D_eff, lam_out, d):
    """Saveant concerted DET onset potential:
    DeltaG_DET^ddagger = (lam_out + D_eff + DeltaG_rxn)^2 / [4*(lam_out + D_eff)] = d.
    """
    lam_tot = lam_out + D_eff
    return E_rxn + (2.0 * math.sqrt(lam_tot * d) - lam_tot if lam_tot > d else d)

def read_xyz(path):
    lines = open(path, encoding="ascii").read().splitlines()
    n = int(lines[0].strip())
    atoms, coords = [], []
    for ln in lines[2:2+n]:
        p = ln.split()
        atoms.append(p[0])
        coords.append([float(p[1]), float(p[2]), float(p[3])])
    return atoms, np.array(coords, dtype=float)

# Bondi vdW radii (Angstrom)
BONDI = {"H": 1.20, "C": 1.70, "O": 1.52, "F": 1.47, "P": 1.80, "Na": 2.27, "Li": 1.82}

def vdw_volume_grid(atoms, coords, scale=1.0, step=0.12):
    """Deterministic 3D grid integration of union of vdW spheres."""
    radii = np.array([BONDI[a] * scale for a in atoms])
    lo = (coords - radii[:, None]).min(axis=0) - step
    hi = (coords + radii[:, None]).max(axis=0) + step
    xs = np.arange(lo[0], hi[0] + step, step)
    ys = np.arange(lo[1], hi[1] + step, step)
    zs = np.arange(lo[2], hi[2] + step, step)
    # Process slice by slice in z to keep memory tiny and fast
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    pts_xy = np.stack([gx.ravel(), gy.ravel()], axis=1)
    count = 0
    r2 = radii ** 2
    for z in zs:
        dz2 = (z - coords[:, 2]) ** 2
        inside = np.zeros(pts_xy.shape[0], dtype=bool)
        for i in range(len(atoms)):
            rem = r2[i] - dz2[i]
            if rem <= 0:
                continue
            dxy2 = (pts_xy[:, 0] - coords[i, 0]) ** 2 + (pts_xy[:, 1] - coords[i, 1]) ** 2
            inside |= (dxy2 <= rem)
        count += int(inside.sum())
    vol = count * (step ** 3)
    rcav = (3.0 * vol / (4.0 * math.pi)) ** (1.0 / 3.0)
    return vol, rcav

def main():
    d1 = delta(1.0)
    d001 = delta(0.01)
    results = {}

    print("=" * 95)
    print("Q1(a). EXACT KINETICS OF p + e- <=> b -> t -> o, BACK-ET PARADOX & LAMBDA<=DELTA BRANCH")
    print("=" * 95)
    print(f"KT = {KT:.8f} eV, KTH = {KTH:.6e} s^-1")
    print(f"delta(1.0 s^-1) = {d1:.6f} V, delta(0.01 s^-1) = {d001:.6f} V")
    print("\nTable 1A: Marcus U1(E1=0) vs lambda at k0=1 s^-1 (delta=0.75705 V):")
    print(f"{'lam(eV)':>7s} {'U1_code':>9s} {'U1_raw':>9s} {'dG_ET':>8s} {'dG‡_1':>8s} {'dG‡_-1':>8s} {'k_-1(s^-1)':>12s} {'dG‡2*(eV)':>10s} {'dG‡2*(kcal)':>11s} {'dU1/dlam':>9s}")
    q1a_rows = []
    for lam in [0.4, 0.5, 0.6, 0.75705, 0.8, 1.0, 1.2, 1.5, 1.8, 2.0, 2.2, 2.5, 3.0]:
        u_code = u_electron_code(0.0, lam, d1)
        u_raw = 2.0 * math.sqrt(lam * d1) - lam
        dg_et = u_code
        dg1_f = dg_et_barrier(dg_et, lam, fermi_sea=True)
        dg1_r = dg1_f - dg_et
        k_rev = KTH * math.exp(-dg1_r / KT)
        dg2_star = (math.sqrt(lam) - math.sqrt(d1)) ** 2 if lam > d1 else 0.0
        slope = (math.sqrt(d1 / lam) - 1.0) if lam > d1 else 0.0
        print(f"{lam:7.3f} {u_code:+9.4f} {u_raw:+9.4f} {dg_et:+8.4f} {dg1_f:8.4f} {dg1_r:8.4f} {k_rev:12.3e} {dg2_star:10.4f} {dg2_star*23.0605:11.2f} {slope:+9.4f}")
        q1a_rows.append({"lam": lam, "u_code": u_code, "u_raw": u_raw, "dg1_r": dg1_r, "k_rev": k_rev, "dg2_star": dg2_star, "slope": slope})
    results["q1a_marcus"] = q1a_rows

    print("\nTable 1B: Exact steady-state U_exact vs min(U1, U2) (E1=0, k0=1 s^-1):")
    print(f"{'lam':>5s} {'dG‡2(eV)':>9s} {'U1':>8s} {'U2':>8s} {'min(U1,U2)':>11s} {'U_exact':>9s} {'diff(mV)':>9s} {'regime':>14s} {'k_-1/k2 @ U1':>14s}")
    ss_rows = []
    for lam in [1.0, 1.5, 2.0, 2.5]:
        u1 = u_electron_code(0.0, lam, d1)
        dg1_r_at_u1 = (math.sqrt(lam) - math.sqrt(d1)) ** 2
        for dg2 in [0.00, 0.05, 0.15, 0.30, 0.50, 0.70]:
            u2 = d1 - dg2
            u_min = min(u1, u2)
            u_ex = solve_exact_steady_state(0.0, lam, dg2, k0=1.0)
            ratio = math.exp((dg2 - dg1_r_at_u1) / KT)
            reg = "ET (U1)" if u1 < u2 - 1e-6 else ("PE (U2)" if u2 < u1 - 1e-6 else "crossover")
            print(f"{lam:5.2f} {dg2:9.2f} {u1:+8.4f} {u2:+8.4f} {u_min:+11.4f} {u_ex:+9.4f} {(u_min-u_ex)*1000:+9.2f} {reg:>14s} {ratio:14.3e}")
            ss_rows.append({"lam": lam, "dg2": dg2, "u1": u1, "u2": u2, "u_min": u_min, "u_ex": u_ex, "diff_mV": (u_min-u_ex)*1000, "krev_over_k2_at_U1": ratio})
    results["q1a_steady_state"] = ss_rows

    print("\nTable 1C: Bias from using lambda_in(Ox) instead of symmetric 0.5*(lam_Ox + lam_Red):")
    print("  Suppose lam_in_Red = 0.70 eV, lam_out = 0.75 eV:")
    for lam_ox in [1.10, 1.40, 1.80, 2.20]:
        lam_avg = 0.5 * (lam_ox + 0.70)
        u_ox = u_electron_code(0.0, lam_ox + 0.75, d1)
        u_avg = u_electron_code(0.0, lam_avg + 0.75, d1)
        print(f"  lam_Ox={lam_ox:.2f} (lam_tot={lam_ox+0.75:.2f}) vs lam_avg={lam_avg:.2f} (lam_tot={lam_avg+0.75:.2f}): U1_ox={u_ox:+.4f}, U1_avg={u_avg:+.4f}, bias={u_ox-u_avg:+.4f} V")

    print("\n" + "=" * 95)
    print("Q1(b) & Q4. PF6- APPLES-TO-ORANGES BIAS & SAVEANT CONCERTED DET")
    print("=" * 95)
    print("Table 1D: Saveant DET U_DET(lam_out) - U_DET(0) for concerted bond cleavage (P-F or C-F):")
    print(f"{'D_eff(eV)':>9s} {'U_DET(0)-Erxn':>14s} {'U_DET(0.5)-Erxn':>16s} {'U_DET(1.0)-Erxn':>16s} {'shift(0->0.5)':>14s} {'shift(0->1.0)':>14s} {'shift(0.5->1.0)':>16s}")
    det_rows = []
    for D_eff in [1.0, 1.5, 2.0, 2.5, 3.0, 3.5]:
        u0 = saveant_u_det(0.0, D_eff, 0.0, d1)
        u05 = saveant_u_det(0.0, D_eff, 0.5, d1)
        u10 = saveant_u_det(0.0, D_eff, 1.0, d1)
        print(f"{D_eff:9.2f} {u0:+14.4f} {u05:+16.4f} {u10:+16.4f} {u05-u0:+14.4f} {u10-u0:+14.4f} {u10-u05:+16.4f}")
        det_rows.append({"D_eff": D_eff, "u0": u0, "u05": u05, "u10": u10, "s_0_05": u05-u0, "s_0_10": u10-u0, "s_05_10": u10-u05})
    results["q1b_saveant_det"] = det_rows

    print("\nCompare carbonate U1 sensitivity to lam_out (0 -> 0.5 -> 1.0 eV) vs red_orca PF6- (0.000 V!):")
    for lam_in in [0.8, 1.2, 1.6, 2.0]:
        u0 = u_electron_code(0.0, lam_in, d1)
        u05 = u_electron_code(0.0, lam_in + 0.5, d1)
        u10 = u_electron_code(0.0, lam_in + 1.0, d1)
        print(f"  Carbonate lam_in={lam_in:.1f}: U1(0->0.5)={u05-u0:+.4f} V, U1(0->1.0)={u10-u0:+.4f} V, U1(0.5->1.0)={u10-u05:+.4f} V | PF6- in red_orca: 0.0000 V")

    print("\n" + "=" * 95)
    print("Q1(c). HETEROGENEOUS ET PREFACTOR SENSITIVITY & NON-CANCELLATION")
    print("=" * 95)
    pref_rows = []
    for nu in [KTH, 1e11, 1e10, 1e9, 1e8]:
        dv = delta(1.0, nu)
        dd = dv - d1
        # Shift in U1 at lam=1.5 and 2.5 eV relative to U2 (which stays at KTH)
        du1_15 = u_electron_code(0.0, 1.5, dv) - u_electron_code(0.0, 1.5, d1)
        du1_25 = u_electron_code(0.0, 2.5, dv) - u_electron_code(0.0, 2.5, d1)
        print(f"  nu={nu:10.3e} s^-1 -> delta={dv:.4f} V (d_delta={dd:+.4f} V) | dU1(lam=1.5)={du1_15:+.4f} V, dU1(lam=2.5)={du1_25:+.4f} V | d(U1_2.5 - U1_1.5)={du1_25-du1_15:+.4f} V")
        pref_rows.append({"nu": nu, "delta": dv, "d_delta": dd, "du1_15": du1_15, "du1_25": du1_25})
    results["q1c_prefactor"] = pref_rows

    print("\n" + "=" * 95)
    print("Q2. CORE BASIS SPATIAL EXTENT CHECK (red_orca.py:57-61)")
    print("=" * 95)
    # Outermost exponents retained in CORE vs standard def2-TZVPP Na/Li valence
    # RMS radius of primitive Gaussian exp(-alpha r^2): <r^2> = (2l + 3)/(4*alpha) in bohr^2 -> Angstrom (*0.529177)
    BOHR = 0.529177210903
    core_outer = [
        ("Na CORE outermost s", 0.40806461, 0),
        ("Na CORE outermost p", 0.41743959, 1),
        ("Na CORE outermost d", 0.43000000, 2),
        ("Na def2-TZVPP dropped 3s (typ)", 0.055, 0),
        ("Na def2-TZVPP dropped outer 3s (typ)", 0.023, 0),
        ("Na def2-TZVPP dropped 3p (typ)", 0.080, 1),
        ("Li CORE outermost s", 0.51427490, 0),
        ("Li CORE outermost p", 0.40000000, 1),
        ("Li def2-TZVPP dropped 2s (typ)", 0.060, 0),
        ("Li def2-TZVPP dropped outer 2s (typ)", 0.024, 0),
    ]
    for label, alpha, l in core_outer:
        r_rms_bohr = math.sqrt((2 * l + 3) / (4.0 * alpha))
        print(f"  {label:38s}: alpha={alpha:10.6f} -> r_rms = {r_rms_bohr:.2f} bohr ({r_rms_bohr*BOHR:.2f} A)")

    print("\n" + "=" * 95)
    print("Q3. STAGE 2 COMPETITIVE SOLVATION & ADDITIVE CONCENTRATION SHIFT")
    print("=" * 95)
    print(f"{'x_X':>7s} {'kTln(x/1-x)':>12s} {'+dGexch=0.05':>13s} {'+dGexch=0.10':>13s} {'+dGexch=0.15':>13s} {'+dGexch=0.20':>13s}")
    q3_rows = []
    for x in [0.005, 0.01, 0.02, 0.05, 0.10, 0.20]:
        conc = KT * math.log(x / (1.0 - x))
        vals = [conc - dg for dg in (0.05, 0.10, 0.15, 0.20)]
        print(f"{x*100:6.1f}% {conc:+12.4f} {vals[0]:+13.4f} {vals[1]:+13.4f} {vals[2]:+13.4f} {vals[3]:+13.4f}")
        q3_rows.append({"x_X": x, "conc_V": conc, "tot_005": vals[0], "tot_010": vals[1], "tot_015": vals[2], "tot_020": vals[3]})
    results["q3_solvation"] = q3_rows

    print("\n" + "=" * 95)
    print("Q6. dU1/dlam, PEKAR FACTOR ACROSS eps={10,30,65}, AND 3D CAVITY RADII FROM STAGE-1 .XYZ")
    print("=" * 95)
    n_ref = 1.40
    eps_inf = n_ref ** 2
    print("Pekar factor (1/n^2 - 1/eps) at n = 1.40 (refrac in red_orca.py:152):")
    pekar = {}
    for eps in [10.0, 30.0, 65.0]:
        pk = 1.0 / eps_inf - 1.0 / eps
        pekar[eps] = pk
        print(f"  eps={eps:4.1f}: Pekar = {pk:.5f}  (ratio vs eps=10: {pk/(1/eps_inf - 0.1):.4f}, ratio vs eps=30: {pk/(1/eps_inf - 1/30):.4f})")

    print("\ndU1/dlam = sqrt(delta/lam) - 1 at delta = 0.75705 V (1 s^-1) and 0.87535 V (0.01 s^-1):")
    for lam in [0.6, 0.8, 1.0, 1.2, 1.5, 2.0, 2.5, 3.0]:
        s1 = math.sqrt(d1 / lam) - 1.0 if lam > d1 else 0.0
        s2 = math.sqrt(d001 / lam) - 1.0 if lam > d001 else 0.0
        print(f"  lam={lam:.2f} eV: dU1/dlam(1 s^-1)={s1:+.4f}, dU1/dlam(0.01 s^-1)={s2:+.4f}")

    doc = json.load(open(os.path.join(ROOT, "SET.json"), encoding="utf-8"))
    print("\nActual 3D molecular volumes, effective cavity radii r_cav, and Marcus lambda_out (eps=30, n=1.40):")
    print(f"{'species':11s} {'start_id':17s} {'V_vdW(A3)':>10s} {'r_vdW(A)':>9s} {'r_COSMO(A)':>10s} {'lam_bulk(vdW)':>14s} {'lam_bulk(COS)':>14s} {'lam_OHP(COS)':>13s} {'lam_e10(COS)':>13s} {'lam_e65(COS)':>13s}")
    cav_rows = []
    vol_map = {}
    for s in doc["species"]:
        nm = s["name"]
        if nm.startswith("g0_"):
            continue
        ref_x = next((x for x in doc["starts"] if x["species"] == nm and x["kind"] == "p"), None)
        if ref_x is None:
            continue
        atoms, coords = read_xyz(os.path.join(ROOT, "starts", ref_x["id"] + ".xyz"))
        v_vdw, r_vdw = vdw_volume_grid(atoms, coords, scale=1.0, step=0.14)
        v_cos, r_cos = vdw_volume_grid(atoms, coords, scale=1.2, step=0.16)
        vol_map[nm] = (v_vdw, r_vdw, v_cos, r_cos)
        # Bulk d -> inf: lam_out = (e^2 / 8pi eps0) * Pekar / r_cav
        # Electrode OHP d = r_cav + 1.5 A: (1/r_cav - 1/(2d))
        lam_b_vdw = E2_8PIEPS0_EV_ANG * pekar[30.0] / r_vdw
        lam_b_cos = E2_8PIEPS0_EV_ANG * pekar[30.0] / r_cos
        d_ohp = r_cos + 1.5
        lam_ohp_cos = E2_8PIEPS0_EV_ANG * pekar[30.0] * (1.0 / r_cos - 1.0 / (2.0 * d_ohp))
        lam_e10 = E2_8PIEPS0_EV_ANG * pekar[10.0] / r_cos
        lam_e65 = E2_8PIEPS0_EV_ANG * pekar[65.0] / r_cos
        print(f"{nm:11s} {ref_x['id']:17s} {v_vdw:10.1f} {r_vdw:9.3f} {r_cos:10.3f} {lam_b_vdw:14.3f} {lam_b_cos:14.3f} {lam_ohp_cos:13.3f} {lam_e10:13.3f} {lam_e65:13.3f}")
        cav_rows.append({
            "species": nm, "start": ref_x["id"], "V_vdW": round(v_vdw, 2), "r_vdW": round(r_vdw, 3),
            "r_COSMO": round(r_cos, 3), "lam_bulk_vdW": round(lam_b_vdw, 3), "lam_bulk_COSMO": round(lam_b_cos, 3),
            "lam_OHP_COSMO": round(lam_ohp_cos, 3), "lam_e10_COSMO": round(lam_e10, 3), "lam_e65_COSMO": round(lam_e65, 3)
        })

    # Estimate Stage 2 [Na(X)(EC)3]+ whole-cluster r_cav vs localized-moiety r_cav
    v_ec_vdw, _, v_ec_cos, _ = vol_map["bare_ec"]
    print("\nEstimated Stage-2 [Na(X)(EC)3]+ whole-cluster radius & Marcus lambda_out (eps=30):")
    for mol in ["ec", "vc", "fec", "pc", "dmc", "emc"]:
        v1_vdw, _, v1_cos, _ = vol_map[f"na_{mol}"]
        v2_cos = v1_cos + 3.0 * v_ec_cos * 0.92  # ~8% overlap packing
        r2_cos = (3.0 * v2_cos / (4.0 * math.pi)) ** (1.0 / 3.0)
        lam2_bulk = E2_8PIEPS0_EV_ANG * pekar[30.0] / r2_cos
        lam2_ohp = E2_8PIEPS0_EV_ANG * pekar[30.0] * (1.0 / r2_cos - 1.0 / (2.0 * (r2_cos + 1.5)))
        print(f"  [Na({mol.upper()})(EC)3]+: V_COS~{v2_cos:5.1f} A^3, r_COS~{r2_cos:.3f} A -> lam_bulk={lam2_bulk:.3f} eV, lam_OHP={lam2_ohp:.3f} eV")
    results["q6_cavity"] = cav_rows

    print("\n" + "=" * 95)
    print("Q7. GATE G3 (EC: Na+ vs Li+) BARE-CLUSTER ELECTROSTATIC SHIFT CHECK")
    print("=" * 95)
    # Inspect exact M-O distances in sealed na_ec and li_ec starts
    for nm in ["na_ec", "li_ec", "na_fec", "li_fec"]:
        for k in ["p", "b"]:
            xs = [x for x in doc["starts"] if x["species"] == nm and x["kind"] == k]
            dists = []
            for x in xs:
                atoms, coords = read_xyz(os.path.join(ROOT, "starts", x["id"] + ".xyz"))
                o_idx = [i for i, a in enumerate(atoms) if a == "O"]
                d_min = min(float(np.linalg.norm(coords[0] - coords[i])) for i in o_idx)
                dists.append((x["id"], round(d_min, 3)))
            print(f"  {nm:7s} {k}: min M-O distances = {dists}")

    # Electrostatic stabilization difference between Li+ (r_O ~ 1.85 A) and Na+ (r_O ~ 2.25 A)
    # upon adding delta_q (~ -0.5 to -0.8 e) on carbonyl O in [M(EC)]+ -> [M(EC)]0:
    # Unscreened gas: DeltaE = dq * 14.4 * (1/r_Li - 1/r_Na).
    # In CPCM (effective local dielectric screening factor f_scr ~ 0.15-0.30 for contact ion pair, i.e., eps_eff ~ 3-7):
    r_li, r_na = 1.85, 2.25
    inv_diff = (1.0 / r_li - 1.0 / r_na)
    print(f"  1/r_Li(1.85) - 1/r_Na(2.25) = {inv_diff:.4f} A^-1 -> bare Coulomb e^2/(4pi eps0)*d(1/r) = {E2_4PIEPS0_EV_ANG * inv_diff:.3f} eV")
    for dq in [0.5, 0.7]:
        for eps_eff in [3.0, 5.0, 7.0]:
            shift = dq * E2_4PIEPS0_EV_ANG * inv_diff / eps_eff
            print(f"  dq_O={dq:.1f}e, eps_eff={eps_eff:.1f}: Delta_U_abs(Li_EC - Na_EC) ~ +{shift:.3f} V  (>0.15 V? {'YES' if shift > 0.15 else 'no'})")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\nSaved Q1/Q3/Q4/Q6/Q7 audit JSON to {OUT_JSON}")

if __name__ == "__main__":
    main()
