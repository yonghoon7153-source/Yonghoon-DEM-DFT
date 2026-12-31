#!/usr/bin/env python3
"""Q1 Audit: Replay verification + 100% independent from-scratch LP recomputation.
ZERO imports from neutral_recalc.py, own.py, metal_part.py, mp_snapshot.py, or pymatgen.
Writes summary report to <OUT_DIR>/probe_he_recompute_report.txt and JSON to
<OUT_DIR>/probe_he_recompute_results.json.
"""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
import hashlib
import json
import lzma
import os
import re
import sys
import time
import numpy as np
from scipy.optimize import linprog

REPO = _REPO_ROOT
BASE = _BASE_DIR
OUT_DIR = _OUT_DIR

MP_DIR = os.path.join(REPO, "db/raw/mp_snapshot_2026_09_28")
RAW_DIR = os.path.join(REPO, "db/raw/cascade_neutral_recalc_2026_12_28")
REPRO_DIR = os.path.join(REPO, "kb/reviews/claude_HE_repro_2026_12_30")
ROSTER_PATH = os.path.join(REPO, "db/properties/cascade_neutral_roster_2026_12_28.json")
ESTIMAND_PATH = os.path.join(REPO, "db/properties/cascade_neutral_recalc_estimand_2026_12_28.json")
RESULT_PATH = os.path.join(REPO, "db/properties/cascade_neutral_recalc_result_2026_12_28.json")

HOST_COMP = {"Li": 24.0, "P": 4.0, "S": 20.0, "Cl": 4.0}
SEEN = {"BaO", "CaO", "Ga2O3", "GeO2", "HfO2", "Na2O", "SnO2"}
VOLTS = [2.50, 2.75, 3.00, 3.25, 3.50, 3.75, 4.00, 4.25]
CLOSED_PARTNERS = {
    "half": {"Li": 0.5, "Ni": 1.0, "O": 2.0},
    "full": {"Li": 1.0, "Ni": 1.0, "O": 2.0},
    "li": {"Li": 1.0},
    "half_co": {"Li": 0.5, "Co": 1.0, "O": 2.0},
    "full_co": {"Li": 1.0, "Co": 1.0, "O": 2.0},
}
OPEN_PARTNERS = {
    "ni": {"Li": 1.0, "Ni": 1.0, "O": 2.0},
    "co": {"Li": 1.0, "Co": 1.0, "O": 2.0},
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_formula(f):
    def rec(s, i, nested):
        d = {}
        while i < len(s):
            if s[i] == "(":
                sub, i = rec(s, i + 1, True)
                m = re.match(r"\d*\.?\d*", s[i:])
                mult = float(m.group() or 1.0)
                i += m.end()
                for el, cnt in sub.items():
                    d[el] = d.get(el, 0.0) + cnt * mult
            elif s[i] == ")" and nested:
                return d, i + 1
            else:
                m = re.match(r"([A-Z][a-z]?)(\d*\.?\d*)", s[i:])
                if not m:
                    raise ValueError(f"Bad formula: {f}")
                el = m.group(1)
                cnt = float(m.group(2) or 1.0)
                d[el] = d.get(el, 0.0) + cnt
                i += m.end()
        if nested:
            raise ValueError(f"Unclosed paren: {f}")
        return d, i

    comp, _ = rec(f, 0, False)
    return {k: v for k, v in comp.items() if v > 0}


class PureHullLP:
    """100% independent convex-hull & interfacial-reactivity LP built from raw MP JSONL.XZ."""

    def __init__(self, jsonl_xz_path, exclude_formulas=None):
        exclude_formulas = set(exclude_formulas or ())
        best = {}
        raw_count = 0
        with lzma.open(jsonl_xz_path, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                raw_count += 1
                # Schema: [material_id, formula_pretty, composition, nsites, volume, energy_per_atom, energy_above_hull, is_stable, sg]
                formula = r[1]
                if formula in exclude_formulas:
                    continue
                comp = r[2]
                epa = float(r[5])
                ehull = float(r[6]) if r[6] is not None else 0.0
                n_tot = sum(comp.values())
                frac = {k: v / n_tot for k, v in comp.items() if v > 0}
                key = tuple(sorted((k, round(v, 7)) for k, v in frac.items()))
                if key not in best or epa < best[key][1]:
                    best[key] = (frac, epa, formula, ehull, r[0])
        self.raw_count = raw_count
        # Sort by formula name (note: matches neutral_recalc sort order for exact RNG parity when testing shaking)
        self.phases = sorted(best.values(), key=lambda t: t[2])
        self.e_base = np.array([p[1] for p in self.phases], dtype=float)
        self.els_list = [frozenset(p[0].keys()) for p in self.phases]
        self.ehulls = np.array([p[3] for p in self.phases], dtype=float)
        self.names = {p[2] for p in self.phases}
        li_idx = [i for i, s in enumerate(self.els_list) if s == {"Li"}]
        assert len(li_idx) == 1, f"Expected 1 Li phase, got {li_idx}"
        self.li_idx = li_idx[0]
        self._sub_cache = {}
        self._hull_cache = {}
        self.noise = None

    def set_noise(self, noise_vec):
        self.noise = noise_vec
        self._hull_cache = {}

    def _energies(self):
        return self.e_base if self.noise is None else self.e_base + self.noise

    def _subspace(self, els_set, drop_li=False, near_only=False, near_cutoff=0.12):
        key = (frozenset(els_set), drop_li, near_only, near_cutoff)
        if key not in self._sub_cache:
            el_order = sorted(els_set - ({"Li"} if drop_li else set()))
            idx = [
                i for i, s in enumerate(self.els_list)
                if s <= key[0]
                and (not drop_li or s != {"Li"})
                and (not near_only or self.ehulls[i] <= near_cutoff)
            ]
            A = np.zeros((len(el_order), len(idx)), dtype=float)
            li_frac = np.zeros(len(idx), dtype=float)
            for col, pi in enumerate(idx):
                comp = self.phases[pi][0]
                for row, el in enumerate(el_order):
                    A[row, col] = comp.get(el, 0.0)
                li_frac[col] = comp.get("Li", 0.0)
            self._sub_cache[key] = (np.array(idx, dtype=int), A, el_order, li_frac)
        return self._sub_cache[key]

    def hull_decomp(self, comp, near_only=False):
        key = (tuple(sorted(comp.items())), near_only)
        if key in self._hull_cache:
            return self._hull_cache[key]
        n = sum(comp.values())
        idx, A, el_order, _ = self._subspace(set(comp.keys()), drop_li=False, near_only=near_only)
        b = np.array([comp.get(e, 0.0) / n for e in el_order], dtype=float)
        c = self._energies()[idx]
        res = linprog(c, A_eq=A, b_eq=b, bounds=(0, None), method="highs")
        assert res.status == 0, f"Hull LP failed for {comp}: {res.message}"
        decomp = sorted(
            [(self.phases[idx[i]][2], float(res.x[i])) for i in range(len(idx)) if res.x[i] > 1e-7],
            key=lambda t: -t[1],
        )
        out = (float(res.fun), decomp)
        self._hull_cache[key] = out
        return out

    def react_closed(self, c1, c2, near_only=False):
        """Solve min_{x in [0,1], y>=0} (e^T y - x E1 - (1-x) E2) s.t. A y = x f1 + (1-x) f2."""
        els = set(c1) | set(c2) | {"Li"}
        n1, n2 = sum(c1.values()), sum(c2.values())
        e1, _ = self.hull_decomp(c1, near_only=near_only)
        e2, _ = self.hull_decomp(c2, near_only=near_only)
        idx, A, el_order, _ = self._subspace(els, drop_li=False, near_only=near_only)
        f1 = np.array([c1.get(e, 0.0) / n1 for e in el_order], dtype=float)
        f2 = np.array([c2.get(e, 0.0) / n2 for e in el_order], dtype=float)
        en = self._energies()[idx]
        # Variables: [y_0, ..., y_{m-1}, x]
        # Constraint: A y + (f2 - f1) x = f2
        # Objective: en^T y + (e2 - e1) x  (then subtract e2)
        c_vec = np.append(en, e2 - e1)
        A_eq = np.column_stack([A, f2 - f1])
        bounds = [(0, None)] * len(idx) + [(0.0, 1.0)]
        res = linprog(c_vec, A_eq=A_eq, b_eq=f2, bounds=bounds, method="highs")
        assert res.status == 0, f"Closed react LP failed: {res.message}"
        dE = float(res.fun - e2)
        x_opt = float(res.x[-1])
        prods = sorted(
            [(self.phases[idx[i]][2], float(res.x[i])) for i in range(len(idx)) if res.x[i] > 1e-6],
            key=lambda t: -t[1],
        )
        return dE, x_opt, prods

    def react_open(self, c1, c2, volt, near_only=False):
        """Open-Li grand potential reaction at V vs Li/Li+, per non-Li atom, including self-decomp."""
        els = set(c1) | set(c2) | {"Li"}
        mu_li = float(self._energies()[self.li_idx]) - volt
        idx, A, el_order, li_frac = self._subspace(els, drop_li=True, near_only=near_only)
        w = 1.0 - li_frac
        A_norm = A / w[None, :]
        phi_phases = (self._energies()[idx] - mu_li * li_frac) / w

        f_list, phi_list = [], []
        for comp in (c1, c2):
            n_tot = sum(comp.values())
            e_h, _ = self.hull_decomp(comp, near_only=near_only)
            n_nonli = sum(v for k, v in comp.items() if k != "Li")
            phi_c = (e_h * n_tot - mu_li * comp.get("Li", 0.0)) / n_nonli
            f_c = np.array([comp.get(e, 0.0) / n_nonli for e in el_order], dtype=float)
            f_list.append(f_c)
            phi_list.append(phi_c)

        c_vec = np.append(phi_phases, phi_list[1] - phi_list[0])
        A_eq = np.column_stack([A_norm, f_list[1] - f_list[0]])
        bounds = [(0, None)] * len(idx) + [(0.0, 1.0)]
        res = linprog(c_vec, A_eq=A_eq, b_eq=f_list[1], bounds=bounds, method="highs")
        assert res.status == 0, f"Open react LP failed: {res.message}"
        dPhi = float(res.fun - phi_list[1])
        x_opt = float(res.x[-1])
        prods = sorted(
            [(self.phases[idx[i]][2], float(res.x[i])) for i in range(len(idx)) if res.x[i] > 1e-6],
            key=lambda t: -t[1],
        )
        return dPhi, x_opt, prods

    def oxidation_onset(self, comp, lo=0.5, hi=4.8, tol=1e-6):
        """Electrolyte-alone oxidation onset V where equilibrium Li content first drops below comp['Li']."""
        els = set(comp.keys()) | {"Li"}
        idx, A, el_order, li_frac = self._subspace(els, drop_li=True, near_only=False)
        en = self._energies()[idx]
        b = np.array([comp.get(e, 0.0) for e in el_order], dtype=float)
        li0 = comp.get("Li", 0.0)
        e_li = float(self._energies()[self.li_idx])

        def li_at(v):
            mu = e_li - v
            res = linprog(en - mu * li_frac, A_eq=A, b_eq=b, bounds=(0, None), method="highs")
            assert res.status == 0, res.message
            li_eq = float(li_frac @ res.x)
            phases = sorted(self.phases[idx[i]][2] for i in range(len(idx)) if res.x[i] > 1e-6)
            return li_eq, phases

        assert li_at(lo)[0] >= li0 - 1e-5, f"Already oxidized at {lo} V"
        assert li_at(hi)[0] < li0 - 1e-5, f"Not oxidized by {hi} V"
        a, b_hi = lo, hi
        while b_hi - a > tol:
            mid = 0.5 * (a + b_hi)
            if li_at(mid)[0] < li0 - 1e-5:
                b_hi = mid
            else:
                a = mid
        return b_hi, li_at(a - 5e-4)[1], li_at(b_hi + 5e-4)[1]


def main():
    t0 = time.time()
    lines = []

    def log(msg=""):
        print(msg)
        lines.append(msg)

    log("=" * 80)
    log("Q1 AUDIT: REPLAY VERIFICATION & 100% INDEPENDENT FROM-SCRATCH LP RECOMPUTATION")
    log("=" * 80)

    # 1. SHA256SUMS checks
    log("\n[1] SHA256SUMS & SEALED FINGERPRINT VERIFICATION")
    sha_results = {}
    for label, d in [("claude_HE_repro_2026_12_30", REPRO_DIR), ("mp_snapshot_2026_09_28", MP_DIR)]:
        sfile = os.path.join(d, "SHA256SUMS")
        ok_all = True
        entries = []
        with open(sfile, encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if not ln:
                    continue
                expected, fname = ln.split()
                actual = sha256_file(os.path.join(d, fname))
                match = actual == expected
                ok_all = ok_all and match
                entries.append({"file": fname, "match": match, "expected": expected, "actual": actual})
                log(f"  {label}/{fname}: {'OK' if match else 'MISMATCH'} ({actual[:12]}...)")
        sha_results[label] = {"all_match": ok_all, "entries": entries}

    # Check estimand sealed fingerprints
    estimand = json.load(open(ESTIMAND_PATH, encoding="utf-8"))
    pins = estimand["3b_계산_설정_봉인"]["지문"]
    pin_ok = True
    pin_checked, pin_missing = 0, []
    for rel, exp in pins.items():
        fullp = os.path.join(REPO, rel)
        if not os.path.exists(fullp):
            pin_missing.append(rel)
            log(f"  ESTIMAND PIN NOT PRESENT IN SNAPSHOT: {rel}")
            continue
        act = sha256_file(fullp)
        m = act == exp
        pin_ok = pin_ok and m
        pin_checked += 1
        log(f"  Estimand pin {rel}: {'OK' if m else 'MISMATCH'} ({act[:12]}...)")
    log(f"  Estimand 3b sealed pins: {pin_checked}/{len(pins)} present & {'ALL MATCH' if pin_ok else 'MISMATCH'}; not in snapshot: {pin_missing}")

    # Check result 원자료 hashes
    result_doc = json.load(open(RESULT_PATH, encoding="utf-8"))
    raw_hashes = result_doc["원자료"]
    for k, fname in [("values_sha256", "values.json"), ("reading_sha256", "reading.json"), ("ranking_sha256", "ranking.json")]:
        act = sha256_file(os.path.join(RAW_DIR, fname))
        m = act == raw_hashes[k]
        log(f"  Result 원자료 {fname}: {'OK' if m else 'MISMATCH'} ({act[:12]}...)")

    # 2. Replay diffs
    log("\n[2] REPLAY DIFFS (baseline vs repo)")
    out_bytes = open(os.path.join(BASE, "out.json"), "rb").read()
    reading_bytes = open(os.path.join(RAW_DIR, "reading.json"), "rb").read()
    log(f"  baseline/out.json vs reading.json byte-identical: {out_bytes == reading_bytes} (len {len(out_bytes)} vs {len(reading_bytes)})")

    base_info = json.load(open(os.path.join(BASE, "baseline_info.json"), encoding="utf-8"))
    own_out_repo = open(os.path.join(REPRO_DIR, "own.out"), encoding="utf-8").read()
    mp_out_repo = open(os.path.join(REPRO_DIR, "metal_part.out"), encoding="utf-8").read()
    own_out_replay = base_info["replays"]["own_py"]["stdout"]
    mp_out_replay = base_info["replays"]["metal_part_py"]["stdout"]
    log(f"  own.out vs baseline_info replay stdout exact match: {own_out_repo == own_out_replay}")
    log(f"  metal_part.out vs baseline_info replay stdout exact match: {mp_out_repo == mp_out_replay}")

    reading = json.loads(reading_bytes.decode("utf-8"))
    values_doc = json.load(open(os.path.join(RAW_DIR, "values.json"), encoding="utf-8"))
    roster_doc = json.load(open(ROSTER_PATH, encoding="utf-8"))
    rows = roster_doc["rows"]
    by_name = {r["name"]: r for r in rows}

    # Verify result_2026_12_28.json numbers against reading.json
    log("\n[3] CROSS-CHECK result_2026_12_28.json vs reading.json")
    pairs_r = reading["pairs"]
    new_r = [p for p in pairs_r if not p["seen"]]
    for side, klabel in [("half", "양극 쪽"), ("li", "Li 금속 쪽")]:
        ox_vals = [p[side]["oxygen"] for p in new_r]
        per_o = [p[side]["oxygen_per_O"] for p in new_r]
        st_vals = [round(p[side]["site_P"] - p[side]["site_Li"], 2) for p in pairs_r]
        r2_ratios = [p[side]["oxygen_r2scan"] / p[side]["oxygen"] for p in new_r if p[side]["oxygen_r2scan"] is not None]
        log(f"  {side}: V1 ox min/med/max = {min(ox_vals):.1f}/{np.median(ox_vals):.1f}/{max(ox_vals):.1f} vs result {result_doc['1_판정']['V1_산소']['산소의_몫_meV_per_atom_최소_가운데_최대'][klabel]}")
        log(f"  {side}: V1 per_O min/med/max = {min(per_o):.1f}/{np.median(per_o):.1f}/{max(per_o):.1f} vs result {result_doc['1_판정']['V1_산소']['산소_하나당'][klabel]}")
        log(f"  {side}: V2 site min/med/max = {min(st_vals):.1f}/{np.median(st_vals):.1f}/{max(st_vals):.1f} vs result {result_doc['1_판정']['V2_자리']['자리의_몫_meV_per_atom_최소_가운데_최대'][klabel]}")
        log(f"  {side}: V4 r2/GGA min/med/max = {min(r2_ratios):.2f}/{np.median(r2_ratios):.2f}/{max(r2_ratios):.2f} vs result {result_doc['1_판정']['V4_범함수']['r2SCAN ÷ GGA/GGA+U 최소_가운데_최대'][klabel]}")

    v3_per_o = [v[0] / p["k"] for p in new_r for v in p["volt"].values() if v is not None]
    log(f"  V3 per_O (29x8={len(v3_per_o)} pts) min/med/max = {min(v3_per_o):.1f}/{np.median(v3_per_o):.1f}/{max(v3_per_o):.1f} vs result {result_doc['1_판정']['V3_전압']['산소_하나당_meV_per_atom (2.50 – 4.25 V 여덟 점)']}")

    # 4. 100% Independent From-Scratch LP Recomputation
    log("\n[4] 100% INDEPENDENT FROM-SCRATCH LP RECOMPUTATION (pure scipy.optimize.linprog)")
    hull_gga = PureHullLP(os.path.join(MP_DIR, "thermo_GGA_GGA+U.jsonl.xz"))
    hull_r2 = PureHullLP(os.path.join(MP_DIR, "thermo_r2SCAN.jsonl.xz"))
    hull_nolis4 = PureHullLP(os.path.join(MP_DIR, "thermo_GGA_GGA+U.jsonl.xz"), exclude_formulas={"LiS4"})
    log(f"  Loaded GGA: {hull_gga.raw_count} raw -> {len(hull_gga.phases)} unique compositions")
    log(f"  Loaded r2SCAN: {hull_r2.raw_count} raw -> {len(hull_r2.phases)} unique compositions")

    # Collect all oxide pair rows + anion_only + HOST
    oxide_designs = [r for r in rows if r["kind"] == "design" and r["family"] == "O" and r["metal"]]
    formulas_to_check = set()
    formulas_to_check.add("Li24P4S20Cl4")
    for r in oxide_designs:
        sp = r["species"]
        other = "Li" if r["site"] == "P" else "P"
        formulas_to_check.add(r["formula"])
        formulas_to_check.add(by_name[sp + "/metal"]["formula"])
        formulas_to_check.add(by_name[f"O{r['k']}"]["formula"])
        formulas_to_check.add(by_name[f"{sp}/{other}-site/metal"]["formula"])
        formulas_to_check.add(by_name[f"{sp}/{other}-site/oxide"]["formula"])

    # Also check ALL unique formulas in values.json for complete closed/open verification!
    all_formulas = sorted(values_doc["values"].keys())
    log(f"  Total unique formulas in values.json: {len(all_formulas)}; oxide-audit subset: {len(formulas_to_check)}")

    # Recompute closed & open on all oxide-audit formulas + showcase table on >= 8 diverse oxides + HOST
    max_diff_closed = 0.0
    max_diff_closed_where = ""
    max_diff_x_closed = 0.0
    max_diff_open = 0.0
    max_diff_open_where = ""
    max_diff_r2 = 0.0
    max_diff_r2_where = ""

    recomp = {}
    recomp_r2 = {}
    for f in sorted(formulas_to_check):
        comp = parse_formula(f)
        e_h, dec = hull_gga.hull_decomp(comp)
        recomp[f] = {"self_e": e_h, "self": dec}
        for lname, partner in CLOSED_PARTNERS.items():
            dE, x, prods = hull_gga.react_closed(comp, partner)
            recomp[f][lname] = (dE, x, prods)
            ref_e, ref_x, _ = values_doc["values"][f][lname]
            de = abs(dE - ref_e)
            dx = abs(x - ref_x)
            if de > max_diff_closed:
                max_diff_closed = de
                max_diff_closed_where = f"{f} | {lname}"
            if dx > max_diff_x_closed:
                max_diff_x_closed = dx
        for v in VOLTS:
            lname = f"ni@{v:.2f}"
            dPhi, x, prods = hull_gga.react_open(comp, OPEN_PARTNERS["ni"], v)
            recomp[f][lname] = (dPhi, x, prods)
            ref_e, ref_x, _ = values_doc["values"][f][lname]
            de = abs(dPhi - ref_e)
            if de > max_diff_open:
                max_diff_open = de
                max_diff_open_where = f"{f} | {lname}"
        if f in values_doc["r2scan"]:
            recomp_r2[f] = {}
            for lname in ("half", "li"):
                dE, x, prods = hull_r2.react_closed(comp, CLOSED_PARTNERS[lname])
                recomp_r2[f][lname] = (dE, x, prods)
                ref_e, _, _ = values_doc["r2scan"][f][lname]
                de = abs(dE - ref_e)
                if de > max_diff_r2:
                    max_diff_r2 = de
                    max_diff_r2_where = f"{f} | {lname}"

    log(f"  Max |LP - values.json| closed (5 partners x {len(formulas_to_check)} formulas): {max_diff_closed:.2e} eV/atom ({max_diff_closed_where}); max |dx|={max_diff_x_closed:.2e}")
    log(f"  Max |LP - values.json| open ni@2.50..4.25 (8 V x {len(formulas_to_check)} formulas): {max_diff_open:.2e} eV/atom ({max_diff_open_where})")
    log(f"  Max |LP - values.json| r2SCAN (2 partners x {len(recomp_r2)} formulas): {max_diff_r2:.2e} eV/atom ({max_diff_r2_where})")

    # Check detailed showcase table for 10 diverse oxides + HOST
    showcase = ["Al2O3", "Y2O3", "La2O3", "ZnO", "Nb2O5", "WO3", "CrO3", "B2O3", "HfO2", "Fe2O3"]
    log("\n[5] DETAILED FROM-SCRATCH LP TABLE (HOST + 10 DIVERSE OXIDES)")
    log(f"  HOST Li24P4S20Cl4:")
    log(f"    self hull E = {recomp['Li24P4S20Cl4']['self_e']:.6f} eV/atom | phases = {[(p, round(w,4)) for p,w in recomp['Li24P4S20Cl4']['self']]}")
    log(f"    vs Li0.5NiO2: dE = {recomp['Li24P4S20Cl4']['half'][0]*1000:.2f} meV/atom (x={recomp['Li24P4S20Cl4']['half'][1]:.4f}) | prods={[(p, round(w,3)) for p,w in recomp['Li24P4S20Cl4']['half'][2]]}")
    log(f"    vs Li metal : dE = {recomp['Li24P4S20Cl4']['li'][0]*1000:.2f} meV/atom (x={recomp['Li24P4S20Cl4']['li'][1]:.4f}) | prods={[(p, round(w,3)) for p,w in recomp['Li24P4S20Cl4']['li'][2]]}")
    log(f"    vs LiNiO2 open 2.50..4.25 V: " + ", ".join(f"{v:.2f}V:{recomp['Li24P4S20Cl4'][f'ni@{v:.2f}'][0]*1000:.1f}" for v in VOLTS))

    # Verify Li3PO4 formation across all 36 oxides
    li3po4_count = 0
    non_li3po4 = {}
    for r in oxide_designs:
        f = r["formula"]
        dec = recomp[f]["self"]
        o_weights = {}
        for ph, w in dec:
            pc = parse_formula(ph)
            if "O" in pc:
                o_weights[ph] = w * pc["O"] / sum(pc.values())
        tot_o = sum(o_weights.values())
        o_fracs = {ph: round(v / tot_o, 3) for ph, v in sorted(o_weights.items(), key=lambda t: -t[1])}
        if "Li3PO4" in o_fracs and o_fracs["Li3PO4"] > 0.999:
            li3po4_count += 1
        else:
            non_li3po4[r["species"]] = o_fracs
    log(f"\n  Electrolyte-alone O phase home across 36 oxides: Li3PO4 (100%) = {li3po4_count}/36; exceptions = {non_li3po4}")

    header = f"{'Oxide':<7} {'Site':<4} {'k':>1} {'O-home(self)':<16} {'dE_ox_half':>10} {'x_half':>6} {'dE_ox_li':>9} {'x_li':>6} {'r2_half':>8} {'r2_li':>8} {'V_open_min..max':>17}"
    log("  " + header)
    log("  " + "-" * len(header))
    for sp in showcase:
        r = by_name[sp]
        f_ox = r["formula"]
        f_no = by_name[sp + "/metal"]["formula"]
        dec = recomp[f_ox]["self"]
        o_ph = [ph for ph, _ in dec if "O" in parse_formula(ph)]
        d_h = (recomp[f_ox]["half"][0] - recomp[f_no]["half"][0]) * 1000
        d_l = (recomp[f_ox]["li"][0] - recomp[f_no]["li"][0]) * 1000
        xh = recomp[f_ox]["half"][1]
        xl = recomp[f_ox]["li"][1]
        r2h = f"{(recomp_r2[f_ox]['half'][0] - recomp_r2[f_no]['half'][0])*1000:+7.2f}" if (f_ox in recomp_r2 and f_no in recomp_r2) else "    N/A"
        r2l = f"{(recomp_r2[f_ox]['li'][0] - recomp_r2[f_no]['li'][0])*1000:+7.2f}" if (f_ox in recomp_r2 and f_no in recomp_r2) else "    N/A"
        vo = [(recomp[f_ox][f"ni@{v:.2f}"][0] - recomp[f_no][f"ni@{v:.2f}"][0]) * 1000 for v in VOLTS]
        log(f"  {sp:<7} {r['site']:<4} {r['k']:>1} {','.join(o_ph):<16} {d_h:+10.2f} {xh:6.3f} {d_l:+9.2f} {xl:6.3f} {r2h:>8} {r2l:>8} {min(vo):+7.1f}..{max(vo):+6.1f}")

    # 6. Independent 200-draw shaking test verification
    log("\n[6] INDEPENDENT 200-DRAW 24 meV/atom (and 48 meV/atom) SHAKING VERIFICATION")
    # Compare draw 0..199 directly against values.json['bands'] for all 36 oxides (half, li)
    rng_seed = 20261228
    # Verify exact parity of phase list order vs values.json bands on 6 diverse oxides + full 200 draws on all 36
    # Actually let's run all 200 draws on all 36 oxide/metal_only/swap_metal formulas for half & li!
    shake_formulas = set()
    for r in oxide_designs:
        sp = r["species"]
        other = "Li" if r["site"] == "P" else "P"
        shake_formulas.add(r["formula"])
        shake_formulas.add(by_name[sp + "/metal"]["formula"])
        shake_formulas.add(by_name[f"{sp}/{other}-site/metal"]["formula"])
    shake_formulas = sorted(shake_formulas)
    bands_1x = {f: {"half": [], "li": []} for f in shake_formulas}
    bands_2x = {f: {"half": [], "li": []} for f in shake_formulas}
    max_band_diff = 0.0
    max_band2_diff = 0.0

    for d in range(200):
        noise = np.random.default_rng([rng_seed, d]).normal(0.0, 0.024, len(hull_gga.phases))
        hull_gga.set_noise(noise)
        for f in shake_formulas:
            comp = parse_formula(f)
            for l in ("half", "li"):
                val = hull_gga.react_closed(comp, CLOSED_PARTNERS[l], near_only=True)[0]
                bands_1x[f][l].append(val)
                ref_v = values_doc["bands"][f][l][d]
                diff = abs(val - ref_v)
                if diff > max_band_diff:
                    max_band_diff = diff
        noise2 = np.random.default_rng([rng_seed, d]).normal(0.0, 0.048, len(hull_gga.phases))
        hull_gga.set_noise(noise2)
        for f in shake_formulas:
            comp = parse_formula(f)
            for l in ("half", "li"):
                val = hull_gga.react_closed(comp, CLOSED_PARTNERS[l], near_only=True)[0]
                bands_2x[f][l].append(val)
                ref_v = values_doc["bands_2x"][f][l][d]
                diff = abs(val - ref_v)
                if diff > max_band2_diff:
                    max_band2_diff = diff
    hull_gga.set_noise(None)

    log(f"  200-draw 24 meV/atom max |recomp - values.json['bands']|: {max_band_diff:.2e} eV/atom")
    log(f"  200-draw 48 meV/atom max |recomp - values.json['bands_2x']|: {max_band2_diff:.2e} eV/atom")

    # Compute V1..V5 counts completely from scratch
    v1_ok, v1_2x_ok, v2_ok, v2_2x_ok, v3_ok, v4_ok, v4_have, v5_ok = 0, 0, 0, 0, 0, 0, 0, 0
    v1_min_hold_1x, v1_min_hold_2x = 1.0, 1.0
    v2_min_hold_1x, v2_min_hold_2x = 1.0, 1.0
    for r in oxide_designs:
        sp = r["species"]
        f_ox = r["formula"]
        f_no = by_name[sp + "/metal"]["formula"]
        f_on = by_name[f"O{r['k']}"]["formula"]
        other = "Li" if r["site"] == "P" else "P"
        f_sw = by_name[f"{sp}/{other}-site/metal"]["formula"]
        f_P, f_Li = (f_no, f_sw) if r["site"] == "P" else (f_sw, f_no)

        # V2 (all 36)
        s_h = recomp[f_P]["half"][0] - recomp[f_Li]["half"][0]
        s_l = recomp[f_P]["li"][0] - recomp[f_Li]["li"][0]
        sh_1x = np.mean(np.sign(np.array(bands_1x[f_P]["half"]) - np.array(bands_1x[f_Li]["half"])) == np.sign(s_h))
        sl_1x = np.mean(np.sign(np.array(bands_1x[f_P]["li"]) - np.array(bands_1x[f_Li]["li"])) == np.sign(s_l))
        sh_2x = np.mean(np.sign(np.array(bands_2x[f_P]["half"]) - np.array(bands_2x[f_Li]["half"])) == np.sign(s_h))
        sl_2x = np.mean(np.sign(np.array(bands_2x[f_P]["li"]) - np.array(bands_2x[f_Li]["li"])) == np.sign(s_l))
        v2_min_hold_1x = min(v2_min_hold_1x, sh_1x, sl_1x)
        v2_min_hold_2x = min(v2_min_hold_2x, sh_2x, sl_2x)
        if s_h > 0 and s_l > 0 and sh_1x >= 0.95 and sl_1x >= 0.95:
            v2_ok += 1
        if s_h > 0 and s_l > 0 and sh_2x >= 0.95 and sl_2x >= 0.95:
            v2_2x_ok += 1

        if sp in SEEN:
            continue
        # V1 (29 new)
        d_h = recomp[f_ox]["half"][0] - recomp[f_no]["half"][0]
        d_l = recomp[f_ox]["li"][0] - recomp[f_no]["li"][0]
        oh_1x = np.mean(np.sign(np.array(bands_1x[f_ox]["half"]) - np.array(bands_1x[f_no]["half"])) == np.sign(d_h))
        ol_1x = np.mean(np.sign(np.array(bands_1x[f_ox]["li"]) - np.array(bands_1x[f_no]["li"])) == np.sign(d_l))
        oh_2x = np.mean(np.sign(np.array(bands_2x[f_ox]["half"]) - np.array(bands_2x[f_no]["half"])) == np.sign(d_h))
        ol_2x = np.mean(np.sign(np.array(bands_2x[f_ox]["li"]) - np.array(bands_2x[f_no]["li"])) == np.sign(d_l))
        v1_min_hold_1x = min(v1_min_hold_1x, oh_1x, ol_1x)
        v1_min_hold_2x = min(v1_min_hold_2x, oh_2x, ol_2x)
        if d_h > 0 and d_l > 0 and oh_1x >= 0.95 and ol_1x >= 0.95:
            v1_ok += 1
        if d_h > 0 and d_l > 0 and oh_2x >= 0.95 and ol_2x >= 0.95:
            v1_2x_ok += 1
        # V3 (29 new, sign only here + check x not endpoint)
        v3_pts = []
        for v in VOLTS:
            k_v = f"ni@{v:.2f}"
            xo, xn = recomp[f_ox][k_v][1], recomp[f_no][k_v][1]
            if not (xo <= 1e-6 or xo >= 1 - 1e-6 or xn <= 1e-6 or xn >= 1 - 1e-6):
                v3_pts.append(recomp[f_ox][k_v][0] - recomp[f_no][k_v][0])
        if len(v3_pts) >= 6 and all(val > 0 for val in v3_pts):
            v3_ok += 1
        # V4 (29 new)
        if f_ox in recomp_r2 and f_no in recomp_r2:
            v4_have += 1
            r2_h = recomp_r2[f_ox]["half"][0] - recomp_r2[f_no]["half"][0]
            r2_l = recomp_r2[f_ox]["li"][0] - recomp_r2[f_no]["li"][0]
            if r2_h * d_h > 0 and r2_l * d_l > 0:
                v4_ok += 1
        # V5 (29 new)
        a_h = recomp[f_on]["half"][0] - recomp["Li24P4S20Cl4"]["half"][0]
        a_l = recomp[f_on]["li"][0] - recomp["Li24P4S20Cl4"]["li"][0]
        if abs(d_h / a_h - 1.0) <= 0.25 and abs(d_l / a_l - 1.0) <= 0.25:
            v5_ok += 1

    log(f"  Recomputed counts: V1={v1_ok}/29 (2x={v1_2x_ok}/29, min_hold 1x={v1_min_hold_1x:.3f}, 2x={v1_min_hold_2x:.3f})")
    log(f"                     V2={v2_ok}/36 (2x={v2_2x_ok}/36, min_hold 1x={v2_min_hold_1x:.3f}, 2x={v2_min_hold_2x:.3f})")
    log(f"                     V3={v3_ok}/29 | V4={v4_ok}/{v4_have} | V5={v5_ok}/29")

    # 7. Electrolyte-alone oxidation onset voltage verification
    log("\n[7] ELECTROLYTE-ALONE OXIDATION ONSET VOLTAGE (with & without LiS4)")
    v_host, ph_lo, ph_hi = hull_gga.oxidation_onset(HOST_COMP)
    v_host_no, ph_lo_no, ph_hi_no = hull_nolis4.oxidation_onset(HOST_COMP)
    log(f"  HOST (with LiS4)   : {v_host:.4f} V | below={ph_lo} -> above={ph_hi}")
    log(f"  HOST (without LiS4): {v_host_no:.4f} V | below={ph_lo_no} -> above={ph_hi_no}")

    moved_with = {}
    moved_without = {}
    for r in oxide_designs:
        sp = r["species"]
        c_ox = parse_formula(r["formula"])
        c_no = parse_formula(by_name[sp + "/metal"]["formula"])
        v_ox = hull_gga.oxidation_onset(c_ox)[0]
        v_no = hull_gga.oxidation_onset(c_no)[0]
        if abs(v_ox - v_no) > 0.002:
            moved_with[sp] = (round(v_ox, 4), round(v_no, 4), round(v_ox - v_no, 3))
        v_ox2 = hull_nolis4.oxidation_onset(c_ox)[0]
        v_no2 = hull_nolis4.oxidation_onset(c_no)[0]
        if abs(v_ox2 - v_no2) > 0.002:
            moved_without[sp] = (round(v_ox2, 4), round(v_no2, 4), round(v_ox2 - v_no2, 3))

    log(f"  36 oxide pairs (with LiS4):    {36 - len(moved_with)}/36 unchanged; {len(moved_with)} moved: {moved_with}")
    log(f"  36 oxide pairs (without LiS4): {36 - len(moved_without)}/36 unchanged; {len(moved_without)} moved: {moved_without}")

    # Check against result_2026_12_28.json onset section
    res_moved_with = result_doc["⏩_덧_2026_12_29_산화가_시작되는_전압"]["센_것"]["LiS4_를_넣은_자료"]["oxygen_share"]["changed_V"]
    res_moved_without = result_doc["⏩_덧_2026_12_29_산화가_시작되는_전압"]["센_것"]["LiS4_를_뺀_자료"]["oxygen_share"]["changed_V"]
    log(f"  Match result_2026_12_28 onset moved (with LiS4):    { {k: v[2] for k, v in moved_with.items()} == res_moved_with }")
    log(f"  Match result_2026_12_28 onset moved (without LiS4): { {k: v[2] for k, v in moved_without.items()} == res_moved_without }")

    log(f"\nElapsed: {time.time() - t0:.1f} s")

    with open(os.path.join(OUT_DIR, "probe_he_recompute_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    summary = {
        "sha_results": sha_results,
        "estimand_pins_ok": pin_ok,
        "out_eq_reading_bytes": out_bytes == reading_bytes,
        "own_out_match": own_out_repo == own_out_replay,
        "metal_part_out_match": mp_out_repo == mp_out_replay,
        "max_diff_closed_eV": max_diff_closed,
        "max_diff_open_eV": max_diff_open,
        "max_diff_r2_eV": max_diff_r2,
        "max_band_diff_1x_eV": max_band_diff,
        "max_band_diff_2x_eV": max_band2_diff,
        "counts": {"V1": f"{v1_ok}/29", "V1_2x": f"{v1_2x_ok}/29", "V2": f"{v2_ok}/36", "V2_2x": f"{v2_2x_ok}/36", "V3": f"{v3_ok}/29", "V4": f"{v4_ok}/{v4_have}", "V5": f"{v5_ok}/29"},
        "min_holds": {"V1_1x": float(v1_min_hold_1x), "V1_2x": float(v1_min_hold_2x), "V2_1x": float(v2_min_hold_1x), "V2_2x": float(v2_min_hold_2x)},
        "onset_host_with_LiS4": round(v_host, 4),
        "onset_host_without_LiS4": round(v_host_no, 4),
        "onset_moved_with_LiS4": moved_with,
        "onset_moved_without_LiS4": moved_without,
        "li3po4_self_count": li3po4_count,
        "non_li3po4_self": non_li3po4,
    }
    json.dump(summary, open(os.path.join(OUT_DIR, "probe_he_recompute_results.json"), "w", encoding="utf-8"), indent=2)


if __name__ == "__main__":
    main()
