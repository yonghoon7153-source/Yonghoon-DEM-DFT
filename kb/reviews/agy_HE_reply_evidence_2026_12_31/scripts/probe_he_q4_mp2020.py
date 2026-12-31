#!/usr/bin/env python3
"""Q4 Audit: MP2020 Anion & GGA+U Corrections, Correlated-Error Shaking Stress Tests,
and r2SCAN Hull Completeness & Functional-vs-Missing-Phases Ablation.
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
MP_DIR = os.path.join(REPO, "db/raw/mp_snapshot_2026_09_28")
GGA_FILE = os.path.join(MP_DIR, "thermo_GGA_GGA+U.jsonl.xz")
R2_FILE = os.path.join(MP_DIR, "thermo_r2SCAN.jsonl.xz")
ROSTER_PATH = os.path.join(REPO, "db/properties/cascade_neutral_roster_2026_12_28.json")
VALUES_PATH = os.path.join(REPO, "db/raw/cascade_neutral_recalc_2026_12_28/values.json")

HOST = {"Li": 24.0, "P": 4.0, "S": 20.0, "Cl": 4.0}
LNO_HALF = {"Li": 0.5, "Ni": 1.0, "O": 2.0}
LI_METAL = {"Li": 1.0}
SEEN = {"BaO", "CaO", "Ga2O3", "GeO2", "HfO2", "Na2O", "SnO2"}

# Standard MP2020 Compatibility anion corrections (Wang et al., Comput. Mater. Sci. 196, 110566, 2021; Table 1)
# Energy adjustments added to raw DFT energy (negative = lowers phase energy):
MP2020_ANION = {
    "oxide": -0.687,      # eV / O (O^2-)
    "peroxide": -0.465,   # eV / O
    "superoxide": -0.161, # eV / O
    "sulfide": -0.481,    # eV / S (S^2-)
    "Cl": -0.614,         # eV / Cl
    "F": -0.462,          # eV / F
    "Br": -0.534,         # eV / Br
    "I": -0.379,          # eV / I
    "N": -0.361,          # eV / N
}
# Pauling electronegativities for classifying whether S is sulfide (S^2-) vs oxidized S (e.g. SO4^2-, S-O)
CHI = {
    "F": 3.98, "O": 3.44, "Cl": 3.16, "N": 3.04, "Br": 2.96, "I": 2.66, "S": 2.58,
    "P": 2.19, "H": 2.20, "B": 2.04, "Si": 1.90, "Sb": 2.05, "As": 2.18, "Ge": 2.01,
    "Sn": 1.96, "Ni": 1.91, "Co": 1.88, "Fe": 1.83, "Cu": 1.90, "Ag": 1.93, "Mo": 2.16,
    "W": 2.36, "Cr": 1.66, "V": 1.63, "Nb": 1.60, "Ta": 1.50, "Mn": 1.55, "Zn": 1.65,
    "Ga": 1.81, "In": 1.78, "Al": 1.61, "Ti": 1.54, "Zr": 1.33, "Hf": 1.30, "Sc": 1.36,
    "Y": 1.22, "La": 1.10, "Nd": 1.14, "Sm": 1.17, "Gd": 1.20, "Mg": 1.31, "Ca": 1.00,
    "Sr": 0.95, "Ba": 0.89, "Li": 0.98, "Na": 0.93,
}
TM_U_ELS = {"V", "Cr", "Mn", "Fe", "Co", "Ni", "Mo", "W"}
# MP2020 GGA/GGA+U mixing shifts (eV / TM atom in oxides/fluorides, Wang et al. 2021):
MP2020_U_MIX = {"V": -1.682, "Cr": -1.999, "Mn": -1.668, "Fe": -2.256, "Co": -1.638, "Ni": -2.541, "Mo": -3.202, "W": -4.438}


def parse_formula(f):
    c = {}
    for el, cnt in re.findall(r"([A-Z][a-z]?)(\d*\.?\d*)", f):
        c[el] = c.get(el, 0.0) + float(cnt or 1.0)
    return {k: v for k, v in c.items() if v > 0}


def classify_phase(frac, name):
    """Classify anion chemistry of a phase for MP2020 correction & correlated-error testing.
    Note: MP2020 applies sulfide correction to S^2- (when S is not bonded to O/F/Cl as a cation,
    and not elemental S or polysulfide with S:cation too high like LiS4/NiS2).
    """
    els = set(frac.keys())
    if len(els) == 1:
        return {"kind": "element", "f_O": 0.0, "f_S_sulfide": 0.0, "f_S_ox": 0.0, "is_PO": False, "is_SO": False, "is_TM_ox": False}
    f_O = frac.get("O", 0.0)
    f_S = frac.get("S", 0.0)
    # Is O present with S? Check if S is oxidized (sulfate/sulfite, e.g. Li2SO4, SO2, SO3, P2S2O...) vs oxysulfide
    # Simple valence heuristic for S-O compounds: if O >= 2*S (like SO4, SO3, SO2), S is oxidized S(+4/+6), NOT sulfide!
    is_SO = ("O" in els) and ("S" in els) and (f_O >= 1.5 * f_S)
    is_PO = ("O" in els) and ("P" in els)
    # Check polysulfide (e.g. LiS4, S-rich phases where S cannot be S^2- by max cation oxidation states)
    # Approximate max positive charge from non-O/S/halide elements:
    max_ox = {"Li": 1, "Na": 1, "Ag": 1, "Cu": 2, "Mg": 2, "Ca": 2, "Sr": 2, "Ba": 2, "Zn": 2,
              "Al": 3, "Ga": 3, "In": 3, "B": 3, "Sc": 3, "Y": 3, "La": 3, "Nd": 3, "Sm": 3, "Gd": 3,
              "Si": 4, "Ge": 4, "Sn": 4, "Ti": 4, "Zr": 4, "Hf": 4, "P": 5, "As": 5, "Sb": 5,
              "V": 5, "Nb": 5, "Ta": 5, "Cr": 6, "Mo": 6, "W": 6, "Mn": 7, "Fe": 4, "Co": 4, "Ni": 4, "H": 1}
    cat_charge = sum(frac[e] * max_ox.get(e, 3) for e in els if e not in ("O", "S", "Cl", "F", "Br", "I", "N"))
    hal_need = sum(frac.get(e, 0.0) * (3 if e == "N" else 1) for e in ("Cl", "F", "Br", "I", "N"))
    # Sulfide S^2- if S present, not sulfate/oxosulfur, and cation charge can support S^2- (not polysulfide like LiS4, FeS2, NiS2, S2Cl2)
    f_S_sulfide = 0.0
    f_S_ox = 0.0
    if f_S > 0:
        if is_SO:
            f_S_ox = f_S
        else:
            # Needed charge for 2*O + 2*S + hal
            if cat_charge >= 2.0 * f_O + 1.8 * f_S + hal_need - 1e-6:
                f_S_sulfide = f_S
            else:
                # Polysulfide / elemental-like S (e.g. LiS4, NiS2, SCl)
                f_S_ox = f_S
    # Check oxide vs peroxide/superoxide (e.g. Li2O2, NiO2, KO2): if cat_charge < 1.8 * f_O, likely peroxide/superoxide
    o_type = "none"
    if f_O > 0:
        if cat_charge >= 1.8 * f_O + hal_need - 1e-6 or is_SO or is_PO:
            o_type = "oxide"
        elif cat_charge >= 0.9 * f_O + hal_need - 1e-6:
            o_type = "peroxide"
        else:
            o_type = "superoxide"
    is_TM_ox = bool((els & TM_U_ELS) and ("O" in els or "F" in els))
    return {
        "kind": "compound", "o_type": o_type, "f_O": f_O, "f_S_sulfide": f_S_sulfide, "f_S_ox": f_S_ox,
        "is_PO": is_PO, "is_SO": is_SO, "is_TM_ox": is_TM_ox, "els": els,
    }


class HullEngine:
    def __init__(self, jsonl_xz_path, restrict_keys=None):
        best = {}
        all_rows = []
        with lzma.open(jsonl_xz_path, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                all_rows.append(r)
                comp, epa, name, ehull, is_st = r[2], float(r[5]), r[1], float(r[6] or 0.0), bool(r[7])
                n = sum(comp.values())
                frac = {k: v / n for k, v in comp.items() if v > 0}
                key = tuple(sorted((k, round(v, 7)) for k, v in frac.items()))
                if restrict_keys is not None and key not in restrict_keys:
                    continue
                if key not in best or epa < best[key][1]:
                    best[key] = (frac, epa, name, ehull, is_st, key)
        self.all_rows = all_rows
        self.phases = sorted(best.values(), key=lambda t: t[2])
        self.keys = set(best.keys())
        self.e_base = np.array([p[1] for p in self.phases], dtype=float)
        self.ehulls = np.array([p[3] for p in self.phases], dtype=float)
        self.els = [frozenset(p[0].keys()) for p in self.phases]
        self.meta = [classify_phase(p[0], p[2]) for p in self.phases]
        self.elem_mu = {next(iter(p[0])): p[1] for p in self.phases if len(p[0]) == 1}
        self.shift = np.zeros(len(self.phases), dtype=float)
        self._sub, self._h = {}, {}

    def set_shift(self, shift_vec):
        self.shift = shift_vec if shift_vec is not None else np.zeros(len(self.phases), dtype=float)
        self._h = {}

    def _en(self):
        return self.e_base + self.shift

    def _subspace(self, els, near_cutoff=None):
        k = (frozenset(els), near_cutoff)
        if k not in self._sub:
            el = sorted(els)
            idx = [i for i, s in enumerate(self.els) if s <= k[0] and (near_cutoff is None or self.ehulls[i] <= near_cutoff)]
            A = np.array([[self.phases[i][0].get(e, 0.0) for i in idx] for e in el], dtype=float)
            self._sub[k] = (np.array(idx, dtype=int), A, el)
        return self._sub[k]

    def hull(self, comp, near_cutoff=None):
        key = (tuple(sorted((k, round(v, 8)) for k, v in comp.items() if v > 0)), near_cutoff)
        if key not in self._h:
            n = sum(comp.values())
            idx, A, el = self._subspace(set(comp), near_cutoff=near_cutoff)
            b = np.array([comp.get(e, 0.0) / n for e in el], dtype=float)
            res = linprog(self._en()[idx], A_eq=A, b_eq=b, bounds=(0, None), method="highs")
            assert res.status == 0, res.message
            dec = [(self.phases[idx[i]][2], float(res.x[i])) for i in range(len(idx)) if res.x[i] > 1e-6]
            self._h[key] = (float(res.fun), dec)
        return self._h[key]

    def react(self, c1, c2, near_cutoff=None):
        e1, _ = self.hull(c1, near_cutoff=near_cutoff)
        e2, _ = self.hull(c2, near_cutoff=near_cutoff)
        n1, n2 = sum(c1.values()), sum(c2.values())
        els = set(c1) | set(c2) | {"Li"}
        idx, A, el = self._subspace(els, near_cutoff=near_cutoff)
        f1 = np.array([c1.get(e, 0.0) / n1 for e in el], dtype=float)
        f2 = np.array([c2.get(e, 0.0) / n2 for e in el], dtype=float)
        en = self._en()[idx]
        res = linprog(np.append(en, e2 - e1), A_eq=np.column_stack([A, f2 - f1]), b_eq=f2,
                      bounds=[(0, None)] * len(idx) + [(0.0, 1.0)], method="highs")
        assert res.status == 0, res.message
        prods = sorted([(self.phases[idx[i]][2], float(res.x[i])) for i in range(len(idx)) if res.x[i] > 1e-6], key=lambda t: -t[1])
        return float(res.fun - e2), float(res.x[-1]), prods


def eval_v1(H, pairs_29, near_cutoff=None):
    dh_list, dl_list = [], []
    both_pos = 0
    neg_h, neg_l = [], []
    for sp, c_ox, c_no in pairs_29:
        dh = (H.react(c_ox, LNO_HALF, near_cutoff=near_cutoff)[0] - H.react(c_no, LNO_HALF, near_cutoff=near_cutoff)[0]) * 1000.0
        dl = (H.react(c_ox, LI_METAL, near_cutoff=near_cutoff)[0] - H.react(c_no, LI_METAL, near_cutoff=near_cutoff)[0]) * 1000.0
        dh_list.append(dh)
        dl_list.append(dl)
        if dh > 0 and dl > 0:
            both_pos += 1
        if dh <= 0:
            neg_h.append((sp, round(dh, 2)))
        if dl <= 0:
            neg_l.append((sp, round(dl, 2)))
    return {
        "both_pos": both_pos,
        "half_min_med_max": [round(float(min(dh_list)), 2), round(float(np.median(dh_list)), 2), round(float(max(dh_list)), 2)],
        "li_min_med_max": [round(float(min(dl_list)), 2), round(float(np.median(dl_list)), 2), round(float(max(dl_list)), 2)],
        "neg_half": neg_h, "neg_li": neg_l,
    }


def main():
    lines = []

    def log(s=""):
        print(s)
        lines.append(s)

    H_gga = HullEngine(GGA_FILE)
    H_r2 = HullEngine(R2_FILE)
    # Ablation engine: GGA energies restricted ONLY to compositions present in r2SCAN!
    H_gga_on_r2 = HullEngine(GGA_FILE, restrict_keys=H_r2.keys)

    rows = json.load(open(ROSTER_PATH, encoding="utf-8"))["rows"]
    by = {r["name"]: r for r in rows}
    vals_doc = json.load(open(VALUES_PATH, encoding="utf-8"))
    ox_rows = [r for r in rows if r["kind"] == "design" and r["family"] == "O" and r["metal"]]
    new_rows = [r for r in ox_rows if r["species"] not in SEEN]
    pairs_29 = [(r["species"], parse_formula(r["formula"]), parse_formula(by[r["species"] + "/metal"]["formula"])) for r in new_rows]

    log("=" * 105)
    log("Q4 AUDIT: MP2020 ANION/U CORRECTIONS, CORRELATED SHAKING, AND r2SCAN HULL COMPLETENESS ABLATION")
    log("=" * 105)

    # ------------------------------------------------------------------
    # PART A: Direct GGA(MP2020) vs r2SCAN formation enthalpy comparison on key phases
    # ------------------------------------------------------------------
    log("\n[1] DIRECT FORMATION ENTHALPY COMPARISON: GGA/GGA+U (MP2020) vs r2SCAN ON KEY PHASES")
    key_phases = [
        "Li2O", "Li2S", "LiCl", "Li3P", "Li3PO4", "Li3PS4", "Li2SO4", "P2S5", "LiS4",
        "Li6PS5Cl", "LiNiO2", "Li0.5NiO2", "NiO", "Ni3S2", "NiS", "NiS2", "Li4P2S6",
        "Al2O3", "LiAl5O8", "LiAlO2", "Al2S3", "SiO2", "Li4SiO4", "HfO2", "B2O3", "Li3BO3", "MgO", "Y2O3", "La2O3",
    ]
    gga_by_name = {}
    for p in H_gga.phases:
        gga_by_name[p[2]] = p
    r2_by_name = {}
    for p in H_r2.phases:
        r2_by_name[p[2]] = p

    log(f"  {'Phase':<11} {'in_GGA':>6} {'in_r2':>5} {'dHf_GGA':>10} {'dHf_r2':>10} {'GGA-r2':>9} {'MP2020_est/at':>14} {'class'}")
    log("  " + "-" * 90)
    for ph in key_phases:
        comp = parse_formula(ph)
        n = sum(comp.values())
        frac = {k: v / n for k, v in comp.items()}
        key = tuple(sorted((k, round(v, 7)) for k, v in frac.items()))
        # Match by composition key so formula_pretty differences don't hide anything!
        gp = next((p for p in H_gga.phases if p[5] == key), None)
        rp = next((p for p in H_r2.phases if p[5] == key), None)
        dh_g = gp[1] - sum(frac[e] * H_gga.elem_mu[e] for e in frac) if gp else None
        dh_r = rp[1] - sum(frac[e] * H_r2.elem_mu[e] for e in frac) if rp else None
        diff = (dh_g - dh_r) if (dh_g is not None and dh_r is not None) else None
        mc = classify_phase(frac, ph)
        mp_corr = 0.0
        if mc["kind"] == "compound":
            if mc["o_type"] in MP2020_ANION:
                mp_corr += MP2020_ANION[mc["o_type"]] * mc["f_O"]
            mp_corr += MP2020_ANION["sulfide"] * mc["f_S_sulfide"]
            if "Cl" in frac:
                mp_corr += MP2020_ANION["Cl"] * frac["Cl"]
        s_g = f"{dh_g:+10.4f}" if dh_g is not None else "   MISSING"
        s_r = f"{dh_r:+10.4f}" if dh_r is not None else "   MISSING"
        s_d = f"{diff:+9.4f}" if diff is not None else "      N/A"
        tag = f"O:{mc.get('o_type','-')}, S_sul:{mc['f_S_sulfide']:.2f}, S_ox:{mc['f_S_ox']:.2f}, TM_ox:{mc['is_TM_ox']}"
        log(f"  {ph:<11} {str(gp is not None):>6} {str(rp is not None):>5} {s_g} {s_r} {s_d} {mp_corr:+14.4f}  {tag}")

    # ------------------------------------------------------------------
    # PART B: MP2020 Anion Correction Removal & Correlated Systematic Shift Sweep
    # ------------------------------------------------------------------
    log("\n[2] MP2020 CORRECTION REMOVAL & CORRELATED SYSTEMATIC SHIFT STRESS TEST (29 judged oxides)")
    base_v1 = eval_v1(H_gga, pairs_29)
    log(f"  Baseline (MP2020 GGA/GGA+U): {base_v1['both_pos']}/29 | half={base_v1['half_min_med_max']} | li={base_v1['li_min_med_max']}")

    # Vector builders for MP2020 anion corrections:
    vec_oxide = np.array([
        (MP2020_ANION[m["o_type"]] * m["f_O"] if m["kind"] == "compound" and m["o_type"] in MP2020_ANION else 0.0)
        for m in H_gga.meta
    ])
    vec_sulfide = np.array([
        (MP2020_ANION["sulfide"] * m["f_S_sulfide"] if m["kind"] == "compound" else 0.0)
        for m in H_gga.meta
    ])
    # Removing MP2020 means SUBTRACTING the negative correction (= adding +0.687/O or +0.481/S)!
    mp_tests = {}
    for label, svec in [
        ("Remove MP2020 oxide (-0.687/O) ONLY", -vec_oxide),
        ("Remove MP2020 sulfide (-0.481/S) ONLY", -vec_sulfide),
        ("Remove BOTH MP2020 oxide & sulfide", -vec_oxide - vec_sulfide),
    ]:
        H_gga.set_shift(svec)
        res = eval_v1(H_gga, pairs_29)
        mp_tests[label] = res
        log(f"  {label:<40}: {res['both_pos']:2d}/29 | half={res['half_min_med_max']} | li={res['li_min_med_max']} | neg_h={len(res['neg_half'])} neg_l={len(res['neg_li'])}")
    H_gga.set_shift(None)

    # Correlated shift sweeps
    f_O_vec = np.array([m["f_O"] if m["kind"] == "compound" else 0.0 for m in H_gga.meta])
    f_Ssul_vec = np.array([m["f_S_sulfide"] if m["kind"] == "compound" else 0.0 for m in H_gga.meta])
    f_Sox_vec = np.array([m["f_S_ox"] if m["kind"] == "compound" else 0.0 for m in H_gga.meta])
    f_PO_O_vec = np.array([m["f_O"] if (m["kind"] == "compound" and m["is_PO"]) else 0.0 for m in H_gga.meta])
    f_Ni_ox_vec = np.array([p[0].get("Ni", 0.0) if (m["kind"] == "compound" and m["is_TM_ox"]) else 0.0 for p, m in zip(H_gga.phases, H_gga.meta)])

    log("\n  Correlated systematic shift sweeps:")
    sweeps = {}
    for sname, basis, deltas in [
        ("Sulfide S(-2) shift vs oxidized S (eV/S)", f_Ssul_vec, [-0.5, -0.3, -0.2, -0.1, 0.0, +0.1, +0.2, +0.3, +0.5, +0.8, +1.0]),
        ("Oxide O(-2) shift vs elemental O (eV/O)", f_O_vec, [-0.5, -0.3, -0.2, -0.1, 0.0, +0.1, +0.2, +0.3, +0.5]),
        ("P-O (phosphate) vs other O shift (eV/O)", f_PO_O_vec, [-0.5, -0.3, -0.2, 0.0, +0.2, +0.3, +0.5, +0.8, +1.0, +1.5]),
        ("Ni-oxide GGA+U mixing shift (eV/Ni)", f_Ni_ox_vec, [-0.5, -0.3, -0.1, 0.0, +0.1, +0.3, +0.5, +1.0]),
    ]:
        log(f"\n    Sweep: {sname}")
        sw_list = []
        for d in deltas:
            H_gga.set_shift(d * basis)
            res = eval_v1(H_gga, pairs_29)
            sw_list.append({"delta": d, **res})
            log(f"      delta={d:+5.2f}: {res['both_pos']:2d}/29 | half={res['half_min_med_max']} | li={res['li_min_med_max']}")
        sweeps[sname] = sw_list
    H_gga.set_shift(None)

    # ------------------------------------------------------------------
    # PART C: Shaking Rule Audit (near_cutoff=0.12 vs ALL phases; Independent vs Correlated Family Noise)
    # ------------------------------------------------------------------
    log("\n[3] SHAKING RULE AUDIT: CUTOFF (0.12 vs ALL) & CORRELATED ANION-FAMILY NOISE (200 draws)")
    # First check 48 meV/atom (2x error) with near_cutoff=0.12 vs near_cutoff=None (all phases!) on 5 most-sensitive oxides
    # Actually let's test ALL 29 judged oxides for 100 draws (or 200 draws) on 48 meV/atom with ALL phases vs 0.12 cutoff!
    # Wait: near_cutoff=None has ~3x more phases, let's check runtime: 29*2*2*200 = 23,200 LPs (~15s). Let's do 200 draws on ALL 29!
    rng_seed = 20261228
    # First check baseline 24 meV and 48 meV with ALL phases (no 0.12 cutoff)
    hold_results = {}
    for label, sigma, cutoff in [
        ("indep 24 meV/at (cutoff 0.12 - code)", 0.024, 0.12),
        ("indep 24 meV/at (NO cutoff - all phases)", 0.024, None),
        ("indep 48 meV/at (cutoff 0.12 - code)", 0.048, 0.12),
        ("indep 48 meV/at (NO cutoff - all phases)", 0.048, None),
    ]:
        cnt_h = {sp: 0 for sp, _, _ in pairs_29}
        cnt_l = {sp: 0 for sp, _, _ in pairs_29}
        # Only need 200 draws
        for d in range(200):
            noise = np.random.default_rng([rng_seed, d]).normal(0.0, sigma, len(H_gga.phases))
            H_gga.set_shift(noise)
            for sp, c_ox, c_no in pairs_29:
                if H_gga.react(c_ox, LNO_HALF, near_cutoff=cutoff)[0] > H_gga.react(c_no, LNO_HALF, near_cutoff=cutoff)[0]:
                    cnt_h[sp] += 1
                if H_gga.react(c_ox, LI_METAL, near_cutoff=cutoff)[0] > H_gga.react(c_no, LI_METAL, near_cutoff=cutoff)[0]:
                    cnt_l[sp] += 1
        H_gga.set_shift(None)
        pass_both = sum(cnt_h[sp] >= 190 and cnt_l[sp] >= 190 for sp, _, _ in pairs_29)
        min_h = min(cnt_h.values()) / 200.0
        min_l = min(cnt_l.values()) / 200.0
        worst_h = min(cnt_h.items(), key=lambda t: t[1])
        worst_l = min(cnt_l.items(), key=lambda t: t[1])
        hold_results[label] = {"pass_both": pass_both, "min_h": min_h, "worst_h": worst_h, "min_l": min_l, "worst_l": worst_l}
        log(f"  {label:<42}: {pass_both:2d}/29 pass >=95% | min_hold half={min_h:.3f} ({worst_h[0]}), li={min_l:.3f} ({worst_l[0]})")

    # Correlated anion-family noise + 24 meV/atom independent noise (200 draws)
    log("\n  Correlated anion-family noise (eta_O, eta_Ssul, eta_Sox, eta_PO4 ~ N(0, sigma_fam) eV/anion + 24 meV/at indep):")
    for sig_fam in [0.05, 0.10, 0.15, 0.25, 0.40]:
        cnt_h = {sp: 0 for sp, _, _ in pairs_29}
        cnt_l = {sp: 0 for sp, _, _ in pairs_29}
        for d in range(200):
            rng = np.random.default_rng([999000 + int(sig_fam * 1000), d])
            indep = rng.normal(0.0, 0.024, len(H_gga.phases))
            eta_O, eta_Ss, eta_Sox, eta_PO = rng.normal(0.0, sig_fam, 4)
            corr = eta_O * f_O_vec + eta_Ss * f_Ssul_vec + eta_Sox * f_Sox_vec + eta_PO * f_PO_O_vec
            H_gga.set_shift(indep + corr)
            for sp, c_ox, c_no in pairs_29:
                if H_gga.react(c_ox, LNO_HALF, near_cutoff=0.12)[0] > H_gga.react(c_no, LNO_HALF, near_cutoff=0.12)[0]:
                    cnt_h[sp] += 1
                if H_gga.react(c_ox, LI_METAL, near_cutoff=0.12)[0] > H_gga.react(c_no, LI_METAL, near_cutoff=0.12)[0]:
                    cnt_l[sp] += 1
        H_gga.set_shift(None)
        pass_both = sum(cnt_h[sp] >= 190 and cnt_l[sp] >= 190 for sp, _, _ in pairs_29)
        min_h = min(cnt_h.values()) / 200.0
        min_l = min(cnt_l.values()) / 200.0
        med_h = float(np.median(list(cnt_h.values()))) / 200.0
        med_l = float(np.median(list(cnt_l.values()))) / 200.0
        worst_h = min(cnt_h.items(), key=lambda t: t[1])
        worst_l = min(cnt_l.items(), key=lambda t: t[1])
        hold_results[f"corr_{sig_fam}"] = {"pass_both": pass_both, "min_h": min_h, "med_h": med_h, "min_l": min_l, "med_l": med_l, "worst_h": worst_h, "worst_l": worst_l}
        log(f"    sigma_fam={sig_fam*1000:5.0f} meV/anion: {pass_both:2d}/29 pass >=95% | half min/med={min_h:.3f}/{med_h:.3f} ({worst_h[0]}) | li min/med={min_l:.3f}/{med_l:.3f} ({worst_l[0]})")

    # ------------------------------------------------------------------
    # PART D: r2SCAN Hull Completeness & 3-Way Ablation
    # ------------------------------------------------------------------
    log("\n[4] r2SCAN HULL COMPLETENESS AUDIT & 3-WAY ABLATION (GGA_full vs GGA_on_r2_phases vs r2SCAN)")
    log(f"  Global phase counts: GGA={len(H_gga.phases)} unique comps ({len(H_gga.all_rows)} entries) vs r2SCAN={len(H_r2.phases)} unique comps ({len(H_r2.all_rows)} entries) [{100*len(H_r2.phases)/len(H_gga.phases):.1f}%]")
    # Breakdown by n-arity (unary, binary, ternary, quaternary, 5+)
    for arity in (1, 2, 3, 4, 5):
        cg = sum(len(s) == arity for s in H_gga.els)
        cr = sum(len(s) == arity for s in H_r2.els)
        sg = sum(len(p[0]) == arity and p[4] for p in H_gga.phases)
        sr = sum(len(p[0]) == arity and p[4] for p in H_r2.phases)
        log(f"    {arity}-element comps: GGA={cg:4d} (stable {sg:4d}) | r2SCAN={cr:4d} (stable {sr:4d}) | coverage={100*cr/max(cg,1):5.1f}%")

    # Check ALL 36 oxides (25 judged + 4 excluded + 7 seen)
    log("\n  Per-oxide r2SCAN completeness & 3-way ablation (GGA_full -> GGA_pruned_to_r2 -> r2SCAN):")
    log(f"  {'Oxide':<8} {'St':<4} {'GGA_n':>5} {'r2_n':>5} {'Cov%':>5} {'StabCov%':>8} | {'GGA_h':>6} {'Gpr_h':>6} {'r2_h':>6} | {'GGA_l':>6} {'Gpr_l':>6} {'r2_l':>6} | {'Missing GGA phases (in_other)'}")
    log("  " + "-" * 118)
    r2_names = {p[2] for p in H_r2.phases}
    ablation_rows = []
    prod_diff_h, prod_diff_l = 0, 0
    for r in ox_rows:
        sp, m = r["species"], r["metal"]
        f_ox, f_no = r["formula"], by[sp + "/metal"]["formula"]
        c_ox, c_no = parse_formula(f_ox), parse_formula(f_no)
        els_7 = frozenset({"Li", "P", "S", "Cl", "O", "Ni", m})
        gga_sub = [p for p in H_gga.phases if frozenset(p[0]) <= els_7]
        r2_sub = [p for p in H_r2.phases if frozenset(p[0]) <= els_7]
        gga_stab = [p for p in gga_sub if p[4]]
        r2_stab_in_gga = [p for p in gga_stab if p[5] in H_r2.keys]
        cov = 100.0 * len(r2_sub) / len(gga_sub)
        scov = 100.0 * len(r2_stab_in_gga) / max(len(gga_stab), 1)

        # Compute GGA_full, GGA_pruned_to_r2, r2SCAN
        gh_ox, _, pgh_ox = H_gga.react(c_ox, LNO_HALF)
        gh_no, _, pgh_no = H_gga.react(c_no, LNO_HALF)
        gl_ox, _, pgl_ox = H_gga.react(c_ox, LI_METAL)
        gl_no, _, pgl_no = H_gga.react(c_no, LI_METAL)

        gp_h = (H_gga_on_r2.react(c_ox, LNO_HALF)[0] - H_gga_on_r2.react(c_no, LNO_HALF)[0]) * 1000.0
        gp_l = (H_gga_on_r2.react(c_ox, LI_METAL)[0] - H_gga_on_r2.react(c_no, LI_METAL)[0]) * 1000.0

        r2h_ox, _, pr2h_ox = H_r2.react(c_ox, LNO_HALF)
        r2h_no, _, pr2h_no = H_r2.react(c_no, LNO_HALF)
        r2l_ox, _, pr2l_ox = H_r2.react(c_ox, LI_METAL)
        r2l_no, _, pr2l_no = H_r2.react(c_no, LI_METAL)

        dh_gga = (gh_ox - gh_no) * 1000.0
        dl_gga = (gl_ox - gl_no) * 1000.0
        dh_r2 = (r2h_ox - r2h_no) * 1000.0
        dl_r2 = (r2l_ox - r2l_no) * 1000.0

        miss = sorted(set(vals_doc["r2scan_missing"].get(f_ox, [])) | set(vals_doc["r2scan_missing"].get(f_no, [])))
        status = "SEEN" if sp in SEEN else ("MISS" if miss else "JUDG")

        if status == "JUDG":
            if {p for p, _ in pgh_ox} != {p for p, _ in pr2h_ox} or {p for p, _ in pgh_no} != {p for p, _ in pr2h_no}:
                prod_diff_h += 1
            if {p for p, _ in pgl_ox} != {p for p, _ in pr2l_ox} or {p for p, _ in pgl_no} != {p for p, _ in pr2l_no}:
                prod_diff_l += 1

        ablation_rows.append({
            "species": sp, "status": status, "gga_n": len(gga_sub), "r2_n": len(r2_sub),
            "cov_pct": round(cov, 1), "stab_cov_pct": round(scov, 1),
            "dh_gga": round(dh_gga, 2), "dh_gga_pruned": round(gp_h, 2), "dh_r2": round(dh_r2, 2),
            "dl_gga": round(dl_gga, 2), "dl_gga_pruned": round(gp_l, 2), "dl_r2": round(dl_r2, 2),
            "missing": miss,
        })
        log(f"  {sp:<8} {status:<4} {len(gga_sub):5d} {len(r2_sub):5d} {cov:4.1f}% {scov:7.1f}% | {dh_gga:+6.1f} {gp_h:+6.1f} {dh_r2:+6.1f} | {dl_gga:+6.1f} {gp_l:+6.1f} {dl_r2:+6.1f} | {','.join(miss) if miss else '-'}")

    judg = [x for x in ablation_rows if x["status"] == "JUDG"]
    log(f"\n  3-WAY ABLATION SUMMARY (25 judged oxides):")
    log(f"    GGA_pruned / GGA_full (pure incomplete-hull artifact):")
    rh_pr = [x["dh_gga_pruned"] / x["dh_gga"] for x in judg]
    rl_pr = [x["dl_gga_pruned"] / x["dl_gga"] for x in judg]
    log(f"      half: min/med/max = {min(rh_pr):.3f} / {np.median(rh_pr):.3f} / {max(rh_pr):.3f} | max |diff| = {max(abs(x['dh_gga_pruned']-x['dh_gga']) for x in judg):.2f} meV/atom")
    log(f"      li  : min/med/max = {min(rl_pr):.3f} / {np.median(rl_pr):.3f} / {max(rl_pr):.3f} | max |diff| = {max(abs(x['dl_gga_pruned']-x['dl_gga']) for x in judg):.2f} meV/atom")
    log(f"    r2SCAN / GGA_pruned (true functional shift on identical phase set):")
    rh_fn = [x["dh_r2"] / x["dh_gga_pruned"] for x in judg]
    rl_fn = [x["dl_r2"] / x["dl_gga_pruned"] for x in judg]
    log(f"      half: min/med/max = {min(rh_fn):.3f} / {np.median(rh_fn):.3f} / {max(rh_fn):.3f}")
    log(f"      li  : min/med/max = {min(rl_fn):.3f} / {np.median(rl_fn):.3f} / {max(rl_fn):.3f}")
    log(f"    r2SCAN products differ from GGA products: half={prod_diff_h}/25, li={prod_diff_l}/25")
    # Also check ALL 29 new (even the 4 excluded ones!) in r2SCAN directly:
    miss4 = [x for x in ablation_rows if x["status"] == "MISS"]
    log(f"    Even for the 4 excluded oxides (CoO, Fe2O3, Nb2O5, Sb2O5), raw r2SCAN signs:")
    for x in miss4:
        log(f"      {x['species']}: half GGA={x['dh_gga']:+.1f} -> r2={x['dh_r2']:+.1f} | li GGA={x['dl_gga']:+.1f} -> r2={x['dl_r2']:+.1f} | missing={x['missing']}")
    seen7 = [x for x in ablation_rows if x["status"] == "SEEN"]
    log(f"    7 SEEN oxides in r2SCAN: missing={[ (x['species'], x['missing']) for x in seen7 if x['missing'] ]}; all 7 raw r2SCAN > 0: {all(x['dh_r2']>0 and x['dl_r2']>0 for x in seen7)}")

    with open(os.path.join(OUT_DIR, "probe_he_q4_mp2020_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    json.dump({
        "mp_removal": mp_tests,
        "sweeps": sweeps,
        "hold_results": hold_results,
        "ablation": ablation_rows,
    }, open(os.path.join(OUT_DIR, "probe_he_q4_mp2020_results.json"), "w", encoding="utf-8"), indent=2)


if __name__ == "__main__":
    main()
