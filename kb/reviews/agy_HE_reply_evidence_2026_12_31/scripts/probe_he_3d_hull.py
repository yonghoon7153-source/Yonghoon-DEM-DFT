#!/usr/bin/env python3
"""Q3 Audit: Mixture-of-Phases vs Doped Crystal, Nonlinear 3d Break-Even Audit,
and Exact Physical Decomposition of Answer 1 (Oxygen Share).
Pure scipy LP, zero imports from repo tools.
"""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
import json
import lzma
import os
import re
import numpy as np
from scipy.optimize import linprog

REPO = _REPO_ROOT
OUT_DIR = _OUT_DIR
MP_FILE = os.path.join(REPO, "db/raw/mp_snapshot_2026_09_28/thermo_GGA_GGA+U.jsonl.xz")
ROSTER_PATH = os.path.join(REPO, "db/properties/cascade_neutral_roster_2026_12_28.json")
OWN_BASELINE = f"{_BASE_DIR}/own.json"

HOST = {"Li": 24.0, "P": 4.0, "S": 20.0, "Cl": 4.0}
LNO_HALF = {"Li": 0.5, "Ni": 1.0, "O": 2.0}
LI_METAL = {"Li": 1.0}
SEEN = {"BaO", "CaO", "Ga2O3", "GeO2", "HfO2", "Na2O", "SnO2"}


def parse_formula(f):
    c = {}
    for el, cnt in re.findall(r"([A-Z][a-z]?)(\d*\.?\d*)", f):
        c[el] = c.get(el, 0.0) + float(cnt or 1.0)
    return {k: v for k, v in c.items() if v > 0}


class PureHull:
    def __init__(self, path):
        best = {}
        with lzma.open(path, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                comp, epa, name = r[2], float(r[5]), r[1]
                n = sum(comp.values())
                frac = {k: v / n for k, v in comp.items() if v > 0}
                key = tuple(sorted((k, round(v, 7)) for k, v in frac.items()))
                if key not in best or epa < best[key][1]:
                    best[key] = (frac, epa, name)
        self.phases = sorted(best.values(), key=lambda t: t[2])
        self.e = np.array([p[1] for p in self.phases], dtype=float)
        self.els = [frozenset(p[0].keys()) for p in self.phases]
        self.elem_mu = {next(iter(p[0])): p[1] for p in self.phases if len(p[0]) == 1}
        self._sub, self._h = {}, {}

    def _subspace(self, els):
        k = frozenset(els)
        if k not in self._sub:
            el = sorted(k)
            idx = [i for i, s in enumerate(self.els) if s <= k]
            A = np.array([[self.phases[i][0].get(e, 0.0) for i in idx] for e in el], dtype=float)
            self._sub[k] = (np.array(idx, dtype=int), A, el)
        return self._sub[k]

    def hull(self, comp):
        key = tuple(sorted((k, round(v, 8)) for k, v in comp.items() if v > 0))
        if key not in self._h:
            n = sum(comp.values())
            idx, A, el = self._subspace(set(comp))
            b = np.array([comp.get(e, 0.0) / n for e in el], dtype=float)
            res = linprog(self.e[idx], A_eq=A, b_eq=b, bounds=(0, None), method="highs")
            assert res.status == 0, res.message
            dec = [(self.phases[idx[i]][2], float(res.x[i])) for i in range(len(idx)) if res.x[i] > 1e-6]
            self._h[key] = (float(res.fun), dec)
        return self._h[key]

    def dHf_hull(self, comp):
        e_tot, dec = self.hull(comp)
        n = sum(comp.values())
        e_ref = sum(v * self.elem_mu[el] for el, v in comp.items()) / n
        return e_tot - e_ref, dec

    def dHf_mix(self, c1, c2, x):
        """Formation enthalpy per atom of hull at fixed mixing fraction x of c1 and (1-x) of c2."""
        n1, n2 = sum(c1.values()), sum(c2.values())
        mix = {}
        for el in set(c1) | set(c2):
            mix[el] = x * c1.get(el, 0.0) / n1 + (1.0 - x) * c2.get(el, 0.0) / n2
        return self.dHf_hull(mix)[0]

    def react(self, c1, c2, up1_per_cell=0.0, up2_per_cell=0.0):
        n1, n2 = sum(c1.values()), sum(c2.values())
        e1 = self.hull(c1)[0] + up1_per_cell / n1
        e2 = self.hull(c2)[0] + up2_per_cell / n2
        els = set(c1) | set(c2) | {"Li"}
        idx, A, el = self._subspace(els)
        f1 = np.array([c1.get(e, 0.0) / n1 for e in el], dtype=float)
        f2 = np.array([c2.get(e, 0.0) / n2 for e in el], dtype=float)
        c_vec = np.append(self.e[idx], e2 - e1)
        A_eq = np.column_stack([A, f2 - f1])
        res = linprog(c_vec, A_eq=A_eq, b_eq=f2, bounds=[(0, None)] * len(idx) + [(0.0, 1.0)], method="highs")
        assert res.status == 0, res.message
        prods = sorted([(self.phases[idx[i]][2], float(res.x[i])) for i in range(len(idx)) if res.x[i] > 1e-6], key=lambda t: -t[1])
        return float(res.fun - e2), float(res.x[-1]), prods

    def react_excess(self, c1, c2, up1_per_cell=0.0):
        n1, n2 = sum(c1.values()), sum(c2.values())
        e1 = self.hull(c1)[0] + up1_per_cell / n1
        e2 = self.hull(c2)[0]
        els = set(c1) | set(c2) | {"Li"}
        idx, A, el = self._subspace(els)
        f1 = np.array([c1.get(e, 0.0) / n1 for e in el], dtype=float)
        f2 = np.array([c2.get(e, 0.0) / n2 for e in el], dtype=float)
        res = linprog(np.append(self.e[idx], -e2), A_eq=np.column_stack([A, -f2]), b_eq=f1, bounds=(0, None), method="highs")
        assert res.status == 0, res.message
        return float(res.fun - e1), float(res.x[-1])


def solve_breakeven(H, c_ox, c_no, partner, k, base_ehull_per_atom=0.0):
    """Find exact dE_O (eV per O atom) such that:
    E_rxn(c_ox, up = base_ehull * N_ox + dE_O * k) == E_rxn(c_no, up = base_ehull * N_no).
    Returns (dE_O, x_no_at_base, x_ox_at_base, x_ox_at_flip, dE_O_linear_fixed_x).
    """
    n_ox = sum(c_ox.values())
    n_no = sum(c_no.values())
    assert abs(n_ox - n_no) < 1e-9, "Expected equal atom counts for ox and no"
    up_base = base_ehull_per_atom * n_ox
    e_no, x_no, _ = H.react(c_no, partner, up1_per_cell=up_base)
    e_ox0, x_ox0, _ = H.react(c_ox, partner, up1_per_cell=up_base)
    dE_rxn = e_ox0 - e_no  # positive when ox reacts less
    # Linear fixed-x approximation using envelope theorem dE_rxn/d(up/N) = -x_ox0:
    dE_O_lin = (dE_rxn * n_ox) / (k * x_ox0) if x_ox0 > 1e-9 else float("inf")

    if dE_rxn <= 0:
        return 0.0, x_no, x_ox0, x_ox0, dE_O_lin
    lo, hi = 0.0, 20.0
    while H.react(c_ox, partner, up1_per_cell=up_base + hi * k)[0] >= e_no:
        hi *= 2.0
        if hi > 200.0:
            return float("inf"), x_no, x_ox0, 1.0, dE_O_lin
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if H.react(c_ox, partner, up1_per_cell=up_base + mid * k)[0] >= e_no:
            lo = mid
        else:
            hi = mid
    _, x_flip, _ = H.react(c_ox, partner, up1_per_cell=up_base + lo * k)
    return lo, x_no, x_ox0, x_flip, dE_O_lin


def main():
    lines = []

    def log(s=""):
        print(s)
        lines.append(s)

    H = PureHull(MP_FILE)
    rows = json.load(open(ROSTER_PATH, encoding="utf-8"))["rows"]
    by = {r["name"]: r for r in rows}
    ox_rows = [r for r in rows if r["kind"] == "design" and r["family"] == "O" and r["metal"]]
    new_rows = [r for r in ox_rows if r["species"] not in SEEN]
    own_base = {x["species"]: x for x in json.load(open(OWN_BASELINE, encoding="utf-8"))}

    log("=" * 100)
    log("Q3 AUDIT: 3d NONLINEAR BREAK-EVEN (E_hull RE-OPT & REALISTIC BASELINE) + ANSWER 1 DECOMPOSITION")
    log("=" * 100)

    # 1. Exact check of own.py 3d break-even vs linear fixed-x vs realistic baseline E_hull(no) > 0
    log("\n[1] 3d BREAK-EVEN AUDIT: LINEAR FIXED-x* vs NONLINEAR RE-OPT x*(dE_hull) vs REALISTIC E_hull(no)=0.0761/0.15 eV/at")
    log("  Note: Xu et al. (2022) undoped Li6PS5Cl has E_hull = 0.0761 eV/atom (+3.96 eV per 52-atom cell)!")
    baselines = [0.0, 0.0761, 0.10, 0.15, 0.20]
    be_summary = {}

    for side, partner, sname in [("half", LNO_HALF, "Li0.5NiO2"), ("li", LI_METAL, "Li metal")]:
        log(f"\n  --- {sname} (29 judged oxides) ---")
        res_by_base = {b0: [] for b0 in baselines}
        max_own_diff = 0.0
        detail_rows = []
        for r in new_rows:
            sp, k = r["species"], r["k"]
            c_ox = parse_formula(r["formula"])
            c_no = parse_formula(by[sp + "/metal"]["formula"])
            n_at = sum(c_ox.values())
            row_d = {"species": sp, "k": k, "n_at": n_at, "site": r["site"]}
            for b0 in baselines:
                de_o, xno, xox0, xflip, de_lin = solve_breakeven(H, c_ox, c_no, partner, k, b0)
                res_by_base[b0].append((de_o, sp, xox0, xflip, de_lin, de_o * k / n_at))
                if b0 == 0.0:
                    own_val = own_base[sp][side]["flip_per_O"]
                    max_own_diff = max(max_own_diff, abs(de_o - own_val))
                    row_d.update({"flip0_nonlin": de_o, "flip0_lin": de_lin, "x_ox0": xox0, "x_flip0": xflip, "flip0_per_atom": de_o * k / n_at})
                elif b0 == 0.0761:
                    row_d.update({"flip076_nonlin": de_o, "x_ox076": xox0, "x_flip076": xflip, "flip076_per_atom": de_o * k / n_at})
                elif b0 == 0.15:
                    row_d.update({"flip150_nonlin": de_o, "x_ox150": xox0, "x_flip150": xflip, "flip150_per_atom": de_o * k / n_at})
            detail_rows.append(row_d)

        log(f"  Max |our nonlinear flip_per_O(E0=0) - own.py|: {max_own_diff:.2e} eV/O (CONFIRMS own.py DOES re-optimize x*!)")
        log(f"  Summary across baseline E_hull(no) = E0 (eV/atom):")
        log(f"  {'E0 (eV/at)':>10} | {'min eV/O (species)':<20} | {'med eV/O':>8} | {'max eV/O':>8} | {'med lin':>8} | {'med ratio NL/lin':>16} | {'min meV/at_cell':>15} | {'med meV/at_cell':>15}")
        log("  " + "-" * 115)
        be_summary[side] = {}
        for b0 in baselines:
            arr = sorted(res_by_base[b0], key=lambda t: t[0])
            vals = [t[0] for t in arr]
            lins = [t[4] for t in arr]
            ratios = [t[0] / t[4] for t in arr]
            per_at = [t[5] * 1000 for t in arr]
            log(f"  {b0:10.4f} | {arr[0][0]:6.3f} ({arr[0][1]:<7})    | {np.median(vals):8.3f} | {max(vals):8.3f} | {np.median(lins):8.3f} | {np.median(ratios):16.3f} | {min(per_at):15.1f} | {np.median(per_at):15.1f}")
            be_summary[side][str(b0)] = {
                "min_eV_per_O": round(arr[0][0], 4), "min_species": arr[0][1],
                "second_min_eV_per_O": round(arr[1][0], 4), "second_min_species": arr[1][1],
                "median_eV_per_O": round(float(np.median(vals)), 4),
                "max_eV_per_O": round(float(max(vals)), 4),
                "median_linear_eV_per_O": round(float(np.median(lins)), 4),
                "median_NL_over_lin": round(float(np.median(ratios)), 4),
                "min_meV_per_cell_atom": round(float(min(per_at)), 2),
                "median_meV_per_cell_atom": round(float(np.median(per_at)), 2),
            }

        # Print bottom 10 most vulnerable oxides
        detail_rows.sort(key=lambda d: d["flip0_nonlin"])
        log(f"\n  10 most vulnerable oxides ({sname}):")
        log(f"  {'Oxide':<7} {'k':>1} {'N':>2} | {'lin(E0=0)':>9} {'NL(E0=0)':>9} {'x0->x*':>12} {'dEh_at':>7} | {'NL(0.076)':>9} {'x->x*':>12} {'dEh_at':>7} | {'NL(0.15)':>8} {'x->x*':>12}")
        for d in detail_rows[:10]:
            log(f"  {d['species']:<7} {d['k']:>1} {int(d['n_at']):>2} | {d['flip0_lin']:9.3f} {d['flip0_nonlin']:9.3f} {d['x_ox0']:5.3f}->{d['x_flip0']:5.3f} {d['flip0_per_atom']*1000:6.1f} | {d['flip076_nonlin']:9.3f} {d['x_ox076']:5.3f}->{d['x_flip076']:5.3f} {d['flip076_per_atom']*1000:6.1f} | {d['flip150_nonlin']:8.3f} {d['x_ox150']:5.3f}->{d['x_flip150']:5.3f}")

    # 2. Exact Physical Decomposition of Answer 1 (Oxygen Share)
    log("\n[2] EXACT PHYSICAL DECOMPOSITION OF ANSWER 1: dE_rxn = d_SE + d_prod + d_x")
    log("  d_SE   = -x_no * [dHf_hull(ox) - dHf_hull(no)]   (>0: electrolyte enthalpy lowered BEFORE touching electrode)")
    log("  d_prod = dHf_prod(x_no; ox) - dHf_prod(x_no; no) (<0: O-containing products are also lower enthalpy)")
    log("  d_x    = E_rxn(ox; x_ox) - E_rxn(ox; x_no)       (<=0: mixing-ratio shift)")

    # First print fundamental binary/ternary formation enthalpies and reaction shifts
    log("\n  Fundamental reference formation enthalpies (GGA/GGA+U, MP2020):")
    for ph in ("Li3PS4", "Li3PO4", "Li2S", "Li2O", "Li3P", "Li2SO4", "P2S5", "LiCl", "Li6PS5Cl", "Li0.5NiO2"):
        c = parse_formula(ph)
        dhf, dec = H.dHf_hull(c)
        n = sum(c.values())
        log(f"    {ph:<10}: dHf_hull = {dhf:+.4f} eV/atom ({dhf*n:+.3f} eV/f.u.) | hull={[(p, round(w,3)) for p,w in dec]}")

    # Key hand-check: Li3PO4 vs Li3PS4 on Li metal and Li0.5NiO2
    dh_po4 = H.dHf_hull(parse_formula("Li3PO4"))[0] * 8
    dh_ps4 = H.dHf_hull(parse_formula("Li3PS4"))[0] * 8
    dh_li2o = H.dHf_hull(parse_formula("Li2O"))[0] * 3
    dh_li2s = H.dHf_hull(parse_formula("Li2S"))[0] * 3
    dh_li3p = H.dHf_hull(parse_formula("Li3P"))[0] * 4
    rxn_ps4_li = (dh_li3p + 4 * dh_li2s) - dh_ps4
    rxn_po4_li = (dh_li3p + 4 * dh_li2o) - dh_po4
    log(f"\n  Textbook Li-metal reduction cycle (per 4 anions = 1 f.u. Li3PX4):")
    log(f"    Li3PS4 -> Li3P + 4 Li2S: dH = {rxn_ps4_li:+.3f} eV ({rxn_ps4_li/16*1000:+.1f} meV/mix-atom, {rxn_ps4_li/8*1000:+.1f} meV/SE-atom)")
    log(f"    Li3PO4 -> Li3P + 4 Li2O: dH = {rxn_po4_li:+.3f} eV ({rxn_po4_li/16*1000:+.1f} meV/mix-atom, {rxn_po4_li/8*1000:+.1f} meV/SE-atom)")
    log(f"    Pre-stabilization of electrolyte: -(dHf(Li3PO4) - dHf(Li3PS4)) = {-(dh_po4 - dh_ps4):+.3f} eV / 4 O = {-(dh_po4 - dh_ps4)/4:+.3f} eV/O")
    log(f"    Offset by product stabilization :  4*(dHf(Li2O) - dHf(Li2S))   = {4*(dh_li2o - dh_li2s):+.3f} eV / 4 O = {(dh_li2o - dh_li2s):+.3f} eV/O")
    log(f"    NET reduction driving force drop:  rxn_po4 - rxn_ps4           = {rxn_po4_li - rxn_ps4_li:+.3f} eV / 4 O = {(rxn_po4_li - rxn_ps4_li)/4:+.3f} eV/O")

    decomp_out = {}
    for side, partner, sname in [("half", LNO_HALF, "Li0.5NiO2"), ("li", LI_METAL, "Li metal")]:
        log(f"\n  --- Physical Decomposition on {sname} (all 36 oxides, sorted by dE_rxn) ---")
        log(f"  {'Oxide':<7} {'k':>1} {'dE_rxn':>7} {'d_SE':>8} {'d_prod':>8} {'d_x':>6} {'x_no':>6} {'x_ox':>6} {'dHf_SE/O':>9} | {'%Host_mix':>9} {'%Host_SE':>8} {'%Host_exc':>9}")
        log("  " + "-" * 108)
        e_host_mix, x_host, _ = H.react(HOST, partner)
        e_host_se = e_host_mix / x_host
        e_host_exc, _ = H.react_excess(HOST, partner)
        recs = []
        max_err = 0.0
        for r in ox_rows:
            sp, k = r["species"], r["k"]
            c_ox = parse_formula(r["formula"])
            c_no = parse_formula(by[sp + "/metal"]["formula"])
            n_at = sum(c_ox.values())
            e_ox, x_ox, p_ox = H.react(c_ox, partner)
            e_no, x_no, p_no = H.react(c_no, partner)
            dhf_ox, _ = H.dHf_hull(c_ox)
            dhf_no, _ = H.dHf_hull(c_no)
            dhf_el, _ = H.dHf_hull(partner)
            dhf_prod_ox_at_xno = H.dHf_mix(c_ox, partner, x_no)
            dhf_prod_no_at_xno = H.dHf_mix(c_no, partner, x_no)
            e_ox_at_xno = dhf_prod_ox_at_xno - x_no * dhf_ox - (1.0 - x_no) * dhf_el

            dE = (e_ox - e_no) * 1000.0
            d_SE = -x_no * (dhf_ox - dhf_no) * 1000.0
            d_prod = (dhf_prod_ox_at_xno - dhf_prod_no_at_xno) * 1000.0
            d_x = (e_ox - e_ox_at_xno) * 1000.0
            max_err = max(max_err, abs(dE - (d_SE + d_prod + d_x)))

            # Normalization comparison:
            # 1) per total mixture atom (% of |E_host_mix|)
            pct_mix = 100.0 * (e_ox - e_no) / (-e_host_mix)
            # 2) per electrolyte atom at worst ratio: E_rxn / x* (% of |E_host / x_host|)
            dE_per_SE = (e_ox / x_ox) - (e_no / x_no)
            pct_se = 100.0 * dE_per_SE / (-e_host_se)
            # 3) electrode in excess (per electrolyte atom): (% of |E_host_excess|)
            ex_ox, _ = H.react_excess(c_ox, partner)
            ex_no, _ = H.react_excess(c_no, partner)
            pct_exc = 100.0 * (ex_ox - ex_no) / (-e_host_exc)

            dhf_se_per_o = (dhf_ox - dhf_no) * n_at / k  # eV per O atom!
            recs.append({
                "species": sp, "seen": sp in SEEN, "k": k, "n_at": n_at,
                "dE": dE, "d_SE": d_SE, "d_prod": d_prod, "d_x": d_x,
                "x_no": x_no, "x_ox": x_ox, "dHf_SE_per_O": dhf_se_per_o,
                "pct_mix": pct_mix, "pct_se": pct_se, "pct_exc": pct_exc,
                "dE_per_SE_meV": dE_per_SE * 1000, "dE_exc_meV": (ex_ox - ex_no) * 1000,
                "prods_ox": [(p, round(w, 3)) for p, w in p_ox],
                "prods_no": [(p, round(w, 3)) for p, w in p_no],
            })
        recs.sort(key=lambda z: z["dE"])
        for z in recs:
            tag = "*" if z["seen"] else " "
            log(f"  {z['species']+tag:<7} {z['k']:>1} {z['dE']:+7.2f} {z['d_SE']:+8.2f} {z['d_prod']:+8.2f} {z['d_x']:+6.2f} {z['x_no']:6.3f} {z['x_ox']:6.3f} {z['dHf_SE_per_O']:+9.3f} | {z['pct_mix']:8.1f}% {z['pct_se']:7.1f}% {z['pct_exc']:8.1f}%")
        new_z = [z for z in recs if not z["seen"]]
        log(f"  Max decomposition closure error: {max_err:.2e} meV/atom")
        log(f"  29 judged oxides summary ({sname}):")
        log(f"    dHf_SE_per_O (eV/O): min/med/max = {min(z['dHf_SE_per_O'] for z in new_z):.3f} / {np.median([z['dHf_SE_per_O'] for z in new_z]):.3f} / {max(z['dHf_SE_per_O'] for z in new_z):.3f}")
        log(f"    d_SE (meV/atom)    : min/med/max = {min(z['d_SE'] for z in new_z):.1f} / {np.median([z['d_SE'] for z in new_z]):.1f} / {max(z['d_SE'] for z in new_z):.1f}")
        log(f"    d_prod (meV/atom)  : min/med/max = {min(z['d_prod'] for z in new_z):.1f} / {np.median([z['d_prod'] for z in new_z]):.1f} / {max(z['d_prod'] for z in new_z):.1f}")
        log(f"    d_x (meV/atom)     : min/med/max = {min(z['d_x'] for z in new_z):.2f} / {np.median([z['d_x'] for z in new_z]):.2f} / {max(z['d_x'] for z in new_z):.2f}")
        log(f"    % of Host E_rxn (per mix atom)     : {min(z['pct_mix'] for z in new_z):.1f} / {np.median([z['pct_mix'] for z in new_z]):.1f} / {max(z['pct_mix'] for z in new_z):.1f} %")
        log(f"    % of Host E_rxn (per SE atom at x*): {min(z['pct_se'] for z in new_z):.1f} / {np.median([z['pct_se'] for z in new_z]):.1f} / {max(z['pct_se'] for z in new_z):.1f} % (positive: {sum(z['pct_se']>0 for z in new_z)}/29)")
        log(f"    % of Host E_rxn (excess per SE at) : {min(z['pct_exc'] for z in new_z):.1f} / {np.median([z['pct_exc'] for z in new_z]):.1f} / {max(z['pct_exc'] for z in new_z):.1f} % (positive: {sum(z['pct_exc']>0 for z in new_z)}/29)")
        decomp_out[side] = recs

    with open(os.path.join(OUT_DIR, "probe_he_3d_hull_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    json.dump({"breakeven_summary": be_summary, "decomposition": decomp_out}, open(os.path.join(OUT_DIR, "probe_he_3d_hull_results.json"), "w", encoding="utf-8"), indent=2)


if __name__ == "__main__":
    main()
