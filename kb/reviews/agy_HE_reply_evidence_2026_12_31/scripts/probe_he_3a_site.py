#!/usr/bin/env python3
"""Q2 (MAIN) Audit: Exact Algebraic & Thermodynamic Dissection of 3a, metal_part.py, and Sentence B.
Independent pure-scipy LP solver (zero imports from repo tools).
Writes report to <OUT_DIR>/probe_he_3a_site_report.txt and JSON to
<OUT_DIR>/probe_he_3a_site_results.json.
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
PART_BASELINE = f"{_BASE_DIR}/part.json"
OWN_BASELINE = f"{_BASE_DIR}/own.json"

HOST = {"Li": 24.0, "P": 4.0, "S": 20.0, "Cl": 4.0}
LNO_HALF = {"Li": 0.5, "Ni": 1.0, "O": 2.0}
LI_METAL = {"Li": 1.0}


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

    def react(self, c1, c2, inert_extra_atoms=0.0):
        """Closed reaction energy.
        If inert_extra_atoms > 0, simulate adding inert spectator atoms to c1 that do not react
        (i.e. mixture atom fraction x of c1_with_inert contains reactive fraction f_r = n1/(n1+inert)).
        Equivalently, add an inert dummy element 'He' with E(He)=0 and count=inert_extra_atoms!
        """
        if inert_extra_atoms > 0:
            n1 = sum(c1.values())
            n2 = sum(c2.values())
            n1_tot = n1 + inert_extra_atoms
            # Exact optimization: for mixing fraction x of (c1 + inert), reactive atoms are x * n1 / n1_tot of c1 and (1-x) of c2.
            # Wait: let u = x * n1 / n1_tot (moles of c1 atoms), v = 1 - x (moles of c2 atoms), total mixture atoms = x + (1-x) = 1.
            # So inert atoms = x * inert_extra_atoms / n1_tot (contribute 0 energy).
            # LP: min e^T y - e1*(n1/n1_tot)*x - e2*(1-x)  s.t. A y = (n1/n1_tot)*x*f1 + (1-x)*f2, x in [0,1].
            e1, _ = self.hull(c1)
            e2, _ = self.hull(c2)
            els = set(c1) | set(c2) | {"Li"}
            idx, A, el = self._subspace(els)
            f1 = np.array([c1.get(e, 0.0) / n1 for e in el], dtype=float)
            f2 = np.array([c2.get(e, 0.0) / n2 for e in el], dtype=float)
            alpha = n1 / n1_tot
            # A y + (f2 - alpha * f1) x = f2
            # obj: e^T y + (e2 - alpha * e1) x - e2
            c_vec = np.append(self.e[idx], e2 - alpha * e1)
            A_eq = np.column_stack([A, f2 - alpha * f1])
            res = linprog(c_vec, A_eq=A_eq, b_eq=f2, bounds=[(0, None)] * len(idx) + [(0.0, 1.0)], method="highs")
            assert res.status == 0, res.message
            return float(res.fun - e2), float(res.x[-1]), []

        e1, _ = self.hull(c1)
        e2, _ = self.hull(c2)
        n1, n2 = sum(c1.values()), sum(c2.values())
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

    def react_excess(self, c1, c2):
        """Electrode in excess, eV per electrolyte atom."""
        e1, _ = self.hull(c1)
        e2, _ = self.hull(c2)
        n1, n2 = sum(c1.values()), sum(c2.values())
        els = set(c1) | set(c2) | {"Li"}
        idx, A, el = self._subspace(els)
        f1 = np.array([c1.get(e, 0.0) / n1 for e in el], dtype=float)
        f2 = np.array([c2.get(e, 0.0) / n2 for e in el], dtype=float)
        res = linprog(np.append(self.e[idx], -e2), A_eq=np.column_stack([A, -f2]), b_eq=f1, bounds=(0, None), method="highs")
        assert res.status == 0, res.message
        return float(res.fun - e1), float(res.x[-1])


def plain_cell(dLi2S, dP2S5):
    c = dict(HOST)
    c["Li"] += 2.0 * dLi2S
    c["S"] += dLi2S + 5.0 * dP2S5
    c["P"] += 2.0 * dP2S5
    assert min(c.values()) > 0, f"Invalid plain cell: {c}"
    return c


def main():
    lines = []

    def log(s=""):
        print(s)
        lines.append(s)

    H = PureHull(MP_FILE)
    rows = json.load(open(ROSTER_PATH, encoding="utf-8"))["rows"]
    by = {r["name"]: r for r in rows}
    ox_rows = [r for r in rows if r["kind"] == "design" and r["family"] == "O" and r["metal"]]

    log("=" * 95)
    log("Q2 (MAIN) AUDIT: ALGEBRAIC & THERMODYNAMIC DISSECTION OF 3a, metal_part.py, AND SENTENCE B")
    log("=" * 95)

    # 1. Exact stoichiometric verification across all 36 oxides
    log("\n[1] STOICHIOMETRIC IDENTITY VERIFICATION ACROSS ALL 36 OXIDES")
    n_vals = sorted({r["n"] for r in ox_rows})
    q_vals = sorted({r["q"] for r in ox_rows})
    k_vals = sorted({r["k"] for r in ox_rows})
    log(f"  Count of oxides: {len(ox_rows)} | distinct n: {n_vals} | distinct q: {q_vals} | distinct k: {k_vals}")

    all_exact_5n = True
    all_exact_li2s_p2s5 = True
    stoich_rows = []
    for r in ox_rows:
        sp, m, q, n, k, s = r["species"], r["metal"], r["q"], r["n"], r["k"], r["site"]
        other = "Li" if s == "P" else "P"
        f_P = by[sp + "/metal"]["formula"] if s == "P" else by[f"{sp}/P-site/metal"]["formula"]
        f_Li = by[f"{sp}/Li-site/metal"]["formula"] if s == "P" else by[sp + "/metal"]["formula"]
        cP, cLi = parse_formula(f_P), parse_formula(f_Li)

        # Check P-site - Li-site == +5n Li - n P
        diff = {el: cP.get(el, 0.0) - cLi.get(el, 0.0) for el in set(cP) | set(cLi)}
        diff = {el: v for el, v in diff.items() if abs(v) > 1e-9}
        ok5 = diff == {"Li": 5.0 * n, "P": -1.0 * n}
        all_exact_5n = all_exact_5n and ok5

        # Check binary component identity:
        # HOST = 4 LiCl + 10 Li2S + 2 P2S5 = 4 LiCl + 4 Li3PS4 + 4 Li2S
        # metal_Li = HOST + n MS_{q/2} - (q n / 2) Li2S
        # metal_P  = HOST + n MS_{q/2} + ((5 - q) n / 2) Li2S - (n / 2) P2S5
        dLi2S_Li, dP2S5_Li = -q * n / 2.0, 0.0
        dLi2S_P, dP2S5_P = (5.0 - q) * n / 2.0, -n / 2.0
        pLi = plain_cell(dLi2S_Li, dP2S5_Li)
        pP = plain_cell(dLi2S_P, dP2S5_P)
        # Adding n M + (q*n/2) S to pLi and pP must reproduce cLi and cP identically!
        chk_Li = dict(pLi); chk_Li[m] = n; chk_Li["S"] += q * n / 2.0
        chk_P = dict(pP); chk_P[m] = n; chk_P["S"] += q * n / 2.0
        ok_bin = (chk_Li == cLi) and (chk_P == cP)
        all_exact_li2s_p2s5 = all_exact_li2s_p2s5 and ok_bin
        # Check Li3PS4/Li2S content of pLi and pP (note Li3PS4 = 0.5 P2S5 + 1.5 Li2S):
        # HOST = 4 LiCl + 4 Li3PS4 + 4 Li2S
        # pLi has 4 Li3PS4 + (4 - q*n/2) Li2S + 4 LiCl  (Wait: if q*n/2 > 4, Li2S goes negative -> P2S5-rich!)
        # pP has (4 - n) Li3PS4 + (4 + (8 - q)*n/2) Li2S + 4 LiCl
        li2s_rem_Li = 4.0 - q * n / 2.0
        li2s_rem_P = 4.0 + (8.0 - q) * n / 2.0
        stoich_rows.append((sp, m, q, n, k, s, sum(cP.values()), sum(cLi.values()), dLi2S_Li, dLi2S_P, dP2S5_P, li2s_rem_Li, li2s_rem_P, pLi, pP, cP, cLi))

    log(f"  Exact (P-site - Li-site) == (+5n Li, -n P, 0 S, 0 Cl, 0 M) for ALL 36 oxides: {all_exact_5n}")
    log(f"  Exact (HOST + n MS_{{q/2}} + dLi2S*Li2S + dP2S5*P2S5) identity for ALL 36 oxides: {all_exact_li2s_p2s5}")
    # Flag cases where q*n/2 > 4 (exhausts ALL free Li2S in HOST = 4 LiCl + 4 Li3PS4 + 4 Li2S!)
    exhausted = [(x[0], x[2], x[3], x[11]) for x in stoich_rows if x[11] < 0]
    log(f"  Oxides where Li-site baseline removes >4 Li2S (exhausting all free Li2S in HOST!): {exhausted}")

    # 2. Textbook binary & ternary endpoint reactivity
    log("\n[2] TEXTBOOK BINARY / TERNARY ENDPOINT THERMODYNAMICS (pure scipy LP)")
    endpoints = [
        ("LiCl", {"Li": 1, "Cl": 1}),
        ("Li2S", {"Li": 2, "S": 1}),
        ("Li3PS4", {"Li": 3, "P": 1, "S": 4}),
        ("P2S5", {"P": 2, "S": 5}),
        ("Li4P2S6", {"Li": 4, "P": 2, "S": 6}),
        ("Li3PO4", {"Li": 3, "P": 1, "O": 4}),
        ("Li2O", {"Li": 2, "O": 1}),
        ("HOST (Li6PS5Cl)", HOST),
        ("HOST - 1P + 5Li", {"Li": 29, "P": 3, "S": 20, "Cl": 4}),
        ("HOST - 2P + 10Li", {"Li": 34, "P": 2, "S": 20, "Cl": 4}),
        ("HOST - 3 Li2S (q=3,n=2 Li-base)", plain_cell(-3.0, 0.0)),
        ("HOST - 5 Li2S (q=5,n=2 Li-base)", plain_cell(-5.0, 0.0)),
    ]
    log(f"  {'Phase / Comp':<33} {'E_half(meV)':>11} {'x_half':>7} {'Ex_half':>9} {'E_li(meV)':>10} {'x_li':>6} {'Ex_li':>9}  Li-products / Self-decomp")
    log("  " + "-" * 115)
    endpoint_data = {}
    for label, comp in endpoints:
        eh, xh, ph = H.react(comp, LNO_HALF)
        el, xl, pl = H.react(comp, LI_METAL)
        exh, _ = H.react_excess(comp, LNO_HALF)
        exl, _ = H.react_excess(comp, LI_METAL)
        _, sdec = H.hull(comp)
        endpoint_data[label] = {
            "half_meV": round(eh * 1000, 2), "x_half": round(xh, 4), "excess_half_meV": round(exh * 1000, 2),
            "li_meV": round(el * 1000, 2), "x_li": round(xl, 4), "excess_li_meV": round(exl * 1000, 2),
            "self": [(p, round(w, 3)) for p, w in sdec],
            "li_prods": [(p, round(w, 3)) for p, w in pl],
            "half_prods": [(p, round(w, 3)) for p, w in ph],
        }
        pstr = "+".join(p for p, _ in pl) if pl else "none"
        sstr = "+".join(p for p, _ in sdec)
        log(f"  {label:<33} {eh*1000:+11.2f} {xh:7.4f} {exh*1000:+9.1f} {el*1000:+10.2f} {xl:6.4f} {exl*1000:+9.1f}  Li:[{pstr}] | Self:[{sstr}]")

    # 3. Exact per-oxide algebraic decomposition of V2 (site share)
    # V2 = E(cP) - E(cLi)
    # Define:
    #   B_host    = E(HOST + 5n Li - n P) - E(HOST)      [what own.py computes]
    #   B_shifted = E(pP) - E(pLi)                       [pure +5n Li - n P at the qn/2 Li2S-depleted baseline]
    #   M_P       = E(cP) - E(pP)                        [metal_part.py on P]
    #   M_Li      = E(cLi) - E(pLi)                      [metal_part.py on Li]
    # Exact identity:
    #   V2 = B_shifted + (M_P - M_Li)   [ZERO residual!]
    #   V2 = B_host + (B_shifted - B_host) + (M_P - M_Li)
    log("\n[3] EXACT PER-OXIDE ALGEBRAIC DECOMPOSITION OF V2 (site_share)")
    log("  Identity 1: V2 == B_shifted + (M_P - M_Li)  [EXACT, 0.000 residual]")
    log("  Identity 2: V2 == B_host + (B_shifted - B_host) + (M_P - M_Li)")
    log("  Also testing INERT SPECTATOR dilution: M_inert = E(p + n(1+q/2) inert atoms) - E(p)")

    e_host = {s: H.react(HOST, b)[0] for s, b in (("half", LNO_HALF), ("li", LI_METAL))}
    e_bare = {}
    for n in (1, 2):
        bare_c = {"Li": 24.0 + 5.0 * n, "P": 4.0 - n, "S": 20.0, "Cl": 4.0}
        e_bare[n] = {s: H.react(bare_c, b)[0] - e_host[s] for s, b in (("half", LNO_HALF), ("li", LI_METAL))}

    decomp_all = {"half": [], "li": []}
    for side, b in (("half", LNO_HALF), ("li", LI_METAL)):
        log(f"\n  --- SIDE: {side} ({'Li0.5NiO2' if side=='half' else 'Li metal'}) ---")
        log(f"  {'Oxide':<7} {'q':>2} {'n':>1} {'V2':>7} {'B_host':>7} {'B_shft':>7} {'dB':>6} {'M_P':>7} {'M_Li':>7} {'M_P-Li':>7} {'B_h/V2':>6} {'B_s/V2':>6} {'Inert_P':>7} {'Inert_Li':>8} {'M_Li-In':>7}")
        log("  " + "-" * 116)
        max_res = 0.0
        rows_side = []
        for sp, m, q, n, k, s, nP, nLi, dLi2S_Li, dLi2S_P, dP2S5_P, li2s_Li, li2s_P, pLi, pP, cP, cLi in stoich_rows:
            ecP = H.react(cP, b)[0]
            ecLi = H.react(cLi, b)[0]
            epP = H.react(pP, b)[0]
            epLi = H.react(pLi, b)[0]
            V2 = (ecP - ecLi) * 1000.0
            Bh = e_bare[n][side] * 1000.0
            Bs = (epP - epLi) * 1000.0
            dB = Bs - Bh
            MP = (ecP - epP) * 1000.0
            MLi = (ecLi - epLi) * 1000.0
            dM = MP - MLi
            res = V2 - (Bs + dM)
            max_res = max(max_res, abs(res))
            # Inert spectator atom test: cP has n*(1 + q/2) more atoms than pP; cLi has n*(1 + q/2) more atoms than pLi
            extra_atoms = n * (1.0 + q / 2.0)
            in_P = (H.react(pP, b, inert_extra_atoms=extra_atoms)[0] - epP) * 1000.0
            in_Li = (H.react(pLi, b, inert_extra_atoms=extra_atoms)[0] - epLi) * 1000.0
            rec = {
                "species": sp, "metal": m, "q": q, "n": n, "k": k, "site": s,
                "V2": round(V2, 3), "B_host": round(Bh, 3), "B_shifted": round(Bs, 3),
                "dB_shift": round(dB, 3), "M_P": round(MP, 3), "M_Li": round(MLi, 3),
                "M_P_minus_M_Li": round(dM, 3), "residual": res,
                "ratio_host": round(Bh / V2, 4), "ratio_shifted": round(Bs / V2, 4),
                "inert_P": round(in_P, 3), "inert_Li": round(in_Li, 3),
                "M_P_minus_inert": round(MP - in_P, 3), "M_Li_minus_inert": round(MLi - in_Li, 3),
            }
            rows_side.append(rec)

        rows_side_sorted = sorted(rows_side, key=lambda x: x["ratio_host"])
        decomp_all[side] = rows_side
        for x in rows_side_sorted:
            log(f"  {x['species']:<7} {int(x['q']):>2} {x['n']:>1} {x['V2']:+7.2f} {x['B_host']:+7.2f} {x['B_shifted']:+7.2f} {x['dB_shift']:+6.2f} {x['M_P']:+7.2f} {x['M_Li']:+7.2f} {x['M_P_minus_M_Li']:+7.2f} {x['ratio_host']:6.3f} {x['ratio_shifted']:6.3f} {x['inert_P']:+7.2f} {x['inert_Li']:+8.2f} {x['M_Li_minus_inert']:+7.2f}")

        rh = [x["ratio_host"] for x in rows_side]
        rs = [x["ratio_shifted"] for x in rows_side]
        log(f"  SUMMARY ({side}): max |V2 - (B_shifted + M_P - M_Li)| = {max_res:.2e} meV/atom")
        log(f"    B_host / V2    min/med/max = {min(rh):.3f} / {np.median(rh):.3f} / {max(rh):.3f}")
        log(f"    B_shifted / V2 min/med/max = {min(rs):.3f} / {np.median(rs):.3f} / {max(rs):.3f}")
        # Check correlation of M_Li with inert_Li for alkali/alkaline-earth/non-reducible metals!
        pos_metals = [x for x in rows_side if x["M_Li"] > 5]
        if pos_metals:
            log(f"    Positive M_Li (> +5 meV) metals vs INERT SPECTATOR dilution:")
            for x in sorted(pos_metals, key=lambda z: -z["M_Li"]):
                log(f"      {x['species']:<7}: M_Li={x['M_Li']:+6.2f}, inert_Li={x['inert_Li']:+6.2f}, true_chem (M_Li - inert)={x['M_Li_minus_inert']:+6.2f} meV/atom")

    # 4. Also check V2 WITH oxygen (swap_oxide vs oxide) to verify if O changes the site gap
    log("\n[4] SITE GAP WITH OXYGEN vs WITHOUT OXYGEN (P-site oxide minus Li-site oxide)")
    for side, b in (("half", LNO_HALF), ("li", LI_METAL)):
        diffs_o, diffs_no, deltas = [], [], []
        for r in ox_rows:
            sp, s = r["species"], r["site"]
            fP_ox = r["formula"] if s == "P" else by[f"{sp}/P-site/oxide"]["formula"]
            fLi_ox = by[f"{sp}/Li-site/oxide"]["formula"] if s == "P" else r["formula"]
            fP_no = by[sp + "/metal"]["formula"] if s == "P" else by[f"{sp}/P-site/metal"]["formula"]
            fLi_no = by[f"{sp}/Li-site/metal"]["formula"] if s == "P" else by[sp + "/metal"]["formula"]
            v2_ox = (H.react(parse_formula(fP_ox), b)[0] - H.react(parse_formula(fLi_ox), b)[0]) * 1000
            v2_no = (H.react(parse_formula(fP_no), b)[0] - H.react(parse_formula(fLi_no), b)[0]) * 1000
            diffs_o.append((v2_ox, sp))
            diffs_no.append((v2_no, sp))
            deltas.append((v2_ox - v2_no, sp))
        log(f"  {side}: V2_with_O > 0: {sum(x > 0 for x, _ in diffs_o)}/36 | min/med/max = {min(x for x,_ in diffs_o):.1f}/{np.median([x for x,_ in diffs_o]):.1f}/{max(x for x,_ in diffs_o):.1f} meV/atom")
        log(f"        V2_with_O - V2_no_O min/med/max = {min(x for x,_ in deltas):+.1f}/{np.median([x for x,_ in deltas]):+.1f}/{max(x for x,_ in deltas):+.1f} meV/atom")

    # 5. Cross-check against baseline part.json
    part_base = json.load(open(PART_BASELINE, encoding="utf-8"))
    max_part_diff = 0.0
    p_map = {(x["species"], x["site"]): x for x in part_base}
    for side in ("half", "li"):
        for x in decomp_all[side]:
            bp = p_map[(x["species"], "P")][side]
            bl = p_map[(x["species"], "Li")][side]
            mp_ref = bp["metal_only"] - bp["without_the_metal"]
            ml_ref = bl["metal_only"] - bl["without_the_metal"]
            max_part_diff = max(max_part_diff, abs(x["M_P"] - mp_ref), abs(x["M_Li"] - ml_ref))
    log(f"\n[5] Cross-check metal_part values vs baseline/part.json: max diff = {max_part_diff:.4f} meV/atom")

    with open(os.path.join(OUT_DIR, "probe_he_3a_site_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    json.dump({"endpoints": endpoint_data, "decomp": decomp_all, "exhausted_li2s": exhausted}, open(os.path.join(OUT_DIR, "probe_he_3a_site_results.json"), "w", encoding="utf-8"), indent=2)


if __name__ == "__main__":
    main()
