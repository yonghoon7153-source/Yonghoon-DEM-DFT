#!/usr/bin/env python3
"""
recompute_q3.py — 100% independent raw recomputation auditor for Q3 of Letter HH
(Zn–I2 separator binder PVDF vs PAA, repo Yonghoon-DEM-DFT @ ab581c92c4cbfdcee0af699906777f5953cd2679).

ZERO imports from tools/zn/* (no zn_chain, zn_bind, zn_funnel, zn_orca, zn_rules, zn_search, zn_starts).
Parses raw ORCA .out / .out.xz, _final.xyz, receipt.json, db/inputs/*/FUNNEL.json, SHA256SUMS directly.
"""
import base64
import csv
import hashlib
import io
import itertools
import json
import lzma
import math
import os
import re
import sys
import zipfile
from collections import Counter

REPO = os.environ.get("HH_REPO", os.getcwd())
EV = 27.211386245988
KB_EV = 8.617333262e-5
T_K = 298.15
KT_EV = KB_EV * T_K
EXACT_STD_1M = KT_EV * math.log(24.46540)   # 0.0821483... eV
EXACT_STD_W = KT_EV * math.log(55.34)       # 0.10311919... eV
CODE_STD_1M = 0.0820
CODE_STD_W = 0.1031
EXACT_RAMAN_EXP = -KT_EV * math.log(44.0 / 56.0)  # +0.00619773... eV
CODE_RAMAN_EXP = 0.0062

CUT_FIRST = 2.60
IMAG_LIMIT = -20.0
BOND_CUT = {
    ("H", "O"): 1.25,
    ("C", "H"): 1.30,
    ("C", "O"): 1.70,
    ("C", "C"): 1.75,
    ("C", "F"): 1.60,
}
S_O_CUT = 1.75
SQUEEZE_CUT = 2.20
I_I_MAX = 3.40
SAME_E = 1.0e-4
SAME_D = 0.10
TIE_SAME = 1.0e-6

# ── Low-level helpers ────────────────────────────────────────────────────────
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])

def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

def vnorm(a):
    return math.sqrt(vdot(a, a))

def vdist(a, b):
    return vnorm(vsub(a, b))

def angle_deg(a, b, c):
    """Angle a-b-c in degrees (vertex at b)."""
    u = vsub(a, b)
    v = vsub(c, b)
    nu, nv = vnorm(u), vnorm(v)
    if nu == 0 or nv == 0:
        return 0.0
    cosv = max(-1.0, min(1.0, vdot(u, v) / (nu * nv)))
    return math.degrees(math.acos(cosv))

def read_xyz(path):
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    n = int(lines[0].strip().split()[0])
    atoms = []
    for ln in lines[2:2 + n]:
        p = ln.split()
        atoms.append((p[0], (float(p[1]), float(p[2]), float(p[3]))))
    assert len(atoms) == n, f"{path}: expected {n}, got {len(atoms)}"
    return atoms

def read_out_text(job_dir, job_name):
    p_plain = os.path.join(job_dir, job_name + ".out")
    p_xz = os.path.join(job_dir, job_name + ".out.xz")
    if os.path.exists(p_plain):
        return open(p_plain, encoding="utf-8", errors="replace").read(), p_plain
    if os.path.exists(p_xz):
        with lzma.open(p_xz, "rt", encoding="utf-8", errors="replace") as f:
            return f.read(), p_xz
    return None, None

# ── Independent ORCA Output Parser ───────────────────────────────────────────
NUM_RE = r"(-?\d+\.\d+)"

def parse_coord_block(text, start_pos=None):
    key = "CARTESIAN COORDINATES (ANGSTROEM)"
    idx = text.find(key, start_pos) if start_pos is not None else text.rfind(key)
    if idx < 0:
        return None
    atoms = []
    for ln in text[idx:].splitlines()[2:]:
        parts = ln.split()
        if len(parts) != 4 or not re.match(r"^[A-Z][a-z]?$", parts[0]):
            break
        atoms.append((parts[0], (float(parts[1]), float(parts[2]), float(parts[3]))))
    return atoms or None

def parse_orca_out(text):
    res = {}
    m = re.search(r"Program Version\s+(\S+)", text)
    res["version"] = m.group(1) if m else None

    a, b = text.find("INPUT FILE"), text.find("****END OF INPUT****")
    bang = ""
    if 0 <= a < b:
        echo = [m.group(1).rstrip() for m in re.finditer(r"^\|\s*\d+> ?(.*)$", text[a:b], re.M)]
        bang = next((ln for ln in echo if ln.startswith("!")), "")
    res["bang"] = bang
    is_opt = "opt" in bang.lower()
    is_freq = "freq" in bang.lower()

    res["normal"] = "****ORCA TERMINATED NORMALLY****" in text
    res["converged"] = ("THE OPTIMIZATION HAS CONVERGED" in text) if is_opt else res["normal"]

    fsp_matches = [
        (m.start(), float(m.group(1)), m.group(2).strip())
        for m in re.finditer(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)([^\n]*)", text)
    ]
    stat_pos = text.rfind("FINAL ENERGY EVALUATION AT THE STATIONARY POINT")
    if is_opt:
        after = [x for x in fsp_matches if x[0] > stat_pos] if stat_pos >= 0 else []
        res["E"] = after[0][1] if after else None
        res["E_note"] = after[0][2] if after else ""
        res["geom"] = parse_coord_block(text, stat_pos) if stat_pos >= 0 else None
    else:
        res["E"] = fsp_matches[-1][1] if fsp_matches else None
        res["E_note"] = fsp_matches[-1][2] if fsp_matches else ""
        res["geom"] = parse_coord_block(text)

    res["radii"] = {
        m.group(1): float(m.group(2))
        for m in re.finditer(r"Radius for (\w+)\s+used is\s+[\d.]+ Bohr \(=\s*([\d.]+) Ang", text)
    }
    res["solv"] = bool(re.search(r"CPCM SOLVATION MODEL|CPCM Dielectric", text))

    # Frequencies & Thermochemistry
    res["freqs"] = None
    res["vmin"] = None
    res["G_raw"] = None
    res["G_sn1"] = None
    res["srot"] = None
    res["srot1"] = None
    res["T"] = None
    res["E_th"] = None
    res["quasi"] = None

    k = text.rfind("VIBRATIONAL FREQUENCIES")
    if k >= 0:
        freqs = [float(m.group(1)) for m in re.finditer(r"^\s*\d+:\s+" + NUM_RE + r"\s+cm\*\*-1", text[k:], re.M)]
        if freqs:
            res["freqs"] = freqs
            nz = [v for v in freqs if v != 0.0]
            res["vmin"] = min(nz) if nz else None

    def last_f(pat):
        hits = re.findall(pat, text)
        return float(hits[-1]) if hits else None

    res["T"] = last_f(r"THERMOCHEMISTRY AT\s+" + NUM_RE + r"\s*K")
    res["E_th"] = last_f(r"Electronic energy\s+\.\.\.\s+" + NUM_RE + r" Eh")
    res["G_raw"] = last_f(r"Final Gibbs free energy\s+\.\.\.\s+" + NUM_RE + r" Eh")
    res["srot"] = last_f(r"Rotational entropy\s+\.\.\.\s+" + NUM_RE + r" Eh")
    s1 = re.findall(r"\|\s*sn=\s*1\s*\|\s*S\(rot\)=\s*" + NUM_RE + r"\s*Eh", text)
    res["srot1"] = float(s1[-1]) if s1 else None
    qrrho = re.findall(r"Quasi RRHO\s+\.\.\.\s+(\S+)", text)
    res["quasi"] = qrrho[-1] if qrrho else None

    if res["G_raw"] is not None and res["srot"] is not None and res["srot1"] is not None:
        res["G_sn1"] = res["G_raw"] + res["srot"] - res["srot1"]

    res["is_opt"] = is_opt
    res["is_freq"] = is_freq
    return res

# ── Independent Geometry & Topology Classifier ───────────────────────────────
def is_bonded(e1, p1, e2, p2, include_so=False):
    pair = tuple(sorted((e1, e2)))
    if include_so and pair == ("O", "S"):
        return vdist(p1, p2) < S_O_CUT
    c = BOND_CUT.get(pair)
    return c is not None and vdist(p1, p2) < c

def get_bonds(atoms, include_so=False):
    n = len(atoms)
    bs = set()
    for j in range(n):
        e2, p2 = atoms[j]
        for i in range(j):
            e1, p1 = atoms[i]
            if is_bonded(e1, p1, e2, p2, include_so=include_so):
                bs.add((i, j))
    return bs

def oh_signature(atoms):
    hs = [p for e, p in atoms if e == "H"]
    return sorted(sum(1 for h in hs if vdist(h, p) < 1.25) for e, p in atoms if e == "O")

def is_squeezed(atoms):
    co = [i for i, (e, _) in enumerate(atoms) if e in ("C", "O")]
    nb = {i: {j for j in co if j != i and is_bonded(atoms[i][0], atoms[i][1], atoms[j][0], atoms[j][1])} for i in co}
    for i in co:
        for j in co:
            if j < i and j not in nb[i] and not (nb[i] & nb[j]):
                if vdist(atoms[i][1], atoms[j][1]) < SQUEEZE_CUT:
                    return True
    return False

def classify_step2(kind, before, after):
    if after is None:
        return "✗ 이완 실패"
    if [e for e, _ in before] != [e for e, _ in after]:
        return "✗ 원자가 바뀜"
    if oh_signature(before) != oh_signature(after):
        return "✗ 양성자 이동"
    if get_bonds(before, False) != get_bonds(after, False):
        return "✗ 결합이 바뀜"
    if is_squeezed(after):
        return "✗ 반쯤 붙음 (C···O)"
    if kind == "ZnL":
        zn = next(p for e, p in after if e == "Zn")
        cs = [p for e, p in after if e == "C"]
        cn = 0
        carb_o = 0
        for e, p in after:
            if e == "O" and vdist(p, zn) < CUT_FIRST:
                cn += 1
                if any(is_bonded("O", p, "C", c) for c in cs):
                    carb_o += 1
        return f"cn{cn}_l{carb_o}"
    if kind == "I3L":
        iods = [p for e, p in after if e == "I"]
        if len(iods) != 3:
            return "✗ I₃⁻ 깨짐"
        ds = sorted(vdist(iods[i], iods[j]) for i in range(3) for j in range(i))
        if ds[1] > I_I_MAX:
            return "✗ I₃⁻ 깨짐"
        near = min(vdist(p, q) for p in iods for e, q in after if e != "I")
        return "i3" if near <= 5.0 else "i3_away"
    return "free"

def held_by_cs(atoms, o_idx):
    p = atoms[o_idx][1]
    res = []
    for j, (e, q) in enumerate(atoms):
        if (e == "C" and is_bonded("O", p, "C", q)) or (e == "S" and vdist(p, q) < S_O_CUT):
            res.append(j)
    return res

def classify_step3a(before, after):
    if after is None:
        return "✗ 이완 실패"
    if [e for e, _ in before] != [e for e, _ in after]:
        return "✗ 원자가 바뀜"
    if oh_signature(before) != oh_signature(after):
        return "✗ 양성자 이동"
    if get_bonds(before, include_so=True) != get_bonds(after, include_so=True):
        return "✗ 결합이 바뀜"
    if is_squeezed(after):
        return "✗ 반쯤 붙음 (C···O)"
    zns = [p for e, p in after if e == "Zn"]
    if not zns:
        return "free"
    zn = zns[0]
    inn = out = nf = 0
    groups = {}
    for i, (e, p) in enumerate(after):
        near = vdist(p, zn) < CUT_FIRST
        if e == "F":
            nf += near
        elif e == "O":
            h = tuple(held_by_cs(after, i))
            if h:
                has_h = any(f == "H" and is_bonded("O", p, "H", q) for f, q in after)
                groups.setdefault(h, []).append((near, has_h))
            else:
                inn += near
                out += (not near)
    acid = [g for h, g in groups.items() if len(h) == 1 and len(g) == 2 and after[h[0]][0] == "C"]
    n_lig_o = sum(near for g in groups.values() for near, _ in g)
    on = sorted(
        (f"{sum(near for near, _ in g)}{'h' * any(hh for _, hh in g)}" for g in acid if any(near for near, _ in g)),
        key=lambda x: (-int(x[0]), x)
    )
    lab = "+".join(on) if len(acid) > 1 and sum(int(x[0]) for x in on) == n_lig_o else str(n_lig_o)
    return f"w{inn}o{out}_" + (("O" + lab) * (n_lig_o > 0) + f"F{nf}" * (nf > 0) or "-")

def heavy_dist_fingerprint(atoms):
    pts = [p for e, p in atoms if e != "H"]
    n = len(pts)
    ds = [vdist(pts[i], pts[j]) for i in range(n) for j in range(i)]
    ds.sort()
    return ds

def same_conformer(e1, a1, e2, a2):
    if abs(e1 - e2) > SAME_E:
        return False
    f1, f2 = heavy_dist_fingerprint(a1), heavy_dist_fingerprint(a2)
    return len(f1) == len(f2) and max((abs(x - y) for x, y in zip(f1, f2)), default=0.0) <= SAME_D

def hbond_bridges_w6x(atoms):
    """Rule 13 independent measurement on w6x: all (H...O_anion_A, O_w-H...O_anion_deg) for 1st-shell water H to anion O within 2.5 A."""
    zn = next(p for e, p in atoms if e == "Zn")
    o_idxs = [i for i, (e, _) in enumerate(atoms) if e == "O"]
    anion_o = [i for i in o_idxs if held_by_cs(atoms, i)]
    water_o_1st = [i for i in o_idxs if i not in anion_o and vdist(atoms[i][1], zn) < CUT_FIRST]
    all_bridges = []
    passing_25 = []
    for wi in water_o_1st:
        wo = atoms[wi][1]
        for hi, (e, hp) in enumerate(atoms):
            if e == "H" and is_bonded("O", wo, "H", hp):
                for ai in anion_o:
                    ao = atoms[ai][1]
                    d = vdist(hp, ao)
                    ang = angle_deg(wo, hp, ao)
                    all_bridges.append((d, ang, wi, hi, ai))
                    if d <= 2.5:
                        passing_25.append((d, ang, wi, hi, ai))
    return passing_25, all_bridges

# ── Independent Funnel Replay for a Species ──────────────────────────────────
def check_input_seal(set_name):
    root = os.path.join(REPO, "db/inputs", set_name)
    sums_path = os.path.join(root, "SHA256SUMS")
    seal = sha256_file(sums_path)
    bad = []
    entries = 0
    for ln in open(sums_path, encoding="ascii").read().splitlines():
        h, _, rel = ln.partition("  ")
        entries += 1
        fp = os.path.join(root, rel)
        if not os.path.exists(fp) or sha256_file(fp) != h:
            bad.append(rel)
    return seal, entries, bad

def read_job_independent(work_dir, job_name, is_opt=False, is_freq=False, expected_zn_r=None):
    jd = os.path.join(work_dir, job_name)
    if not os.path.isdir(jd):
        return None
    rec_p = os.path.join(jd, "receipt.json")
    rec = json.load(open(rec_p, encoding="utf-8")) if os.path.exists(rec_p) else None
    text, out_p = read_out_text(jd, job_name)
    if text is None:
        return {"present": False}
    parsed = parse_orca_out(text)
    ok = True
    why = []
    code = None
    if parsed["version"] != "6.1.1":
        ok = False; why.append(f"version={parsed['version']}")
    if not parsed["normal"]:
        ok = False; why.append("not_normal"); code = "fail"
    if ok and is_opt and not parsed["converged"]:
        ok = False; why.append("noopt"); code = "noopt"
    if ok and (parsed["E"] is None or parsed["E_note"]):
        ok = False; why.append(f"scf:{parsed['E_note']}"); code = "scf"
    if ok and is_freq:
        if parsed["freqs"] is None or parsed["G_sn1"] is None:
            ok = False; why.append("hessian"); code = "hessian"
        elif parsed["vmin"] < IMAG_LIMIT:
            ok = False; why.append(f"imag:{parsed['vmin']:.1f}"); code = "imag"
        if parsed["E_th"] is not None and parsed["E"] is not None and abs(parsed["E_th"] - parsed["E"]) > 1e-5:
            ok = False; why.append("E_th_mismatch")
        if parsed["T"] is not None and abs(parsed["T"] - 298.15) > 0.01:
            ok = False; why.append(f"T={parsed['T']}")
    if ok and expected_zn_r is not None and "Zn" in parsed["radii"]:
        if abs(parsed["radii"]["Zn"] - expected_zn_r) > 0.01:
            ok = False; why.append(f"Zn_r={parsed['radii']['Zn']}")

    # Check _final.xyz consistency for opt/po
    fxyz = None
    fxyz_p = os.path.join(jd, job_name + "_final.xyz")
    if os.path.exists(fxyz_p):
        fxyz = read_xyz(fxyz_p)
        if parsed["geom"] is not None and len(fxyz) == len(parsed["geom"]):
            maxd = max(vdist(a[1], b[1]) for a, b in zip(fxyz, parsed["geom"]))
            if maxd > 2e-3:
                ok = False; why.append(f"xyz_mismatch:{maxd:.4f}")

    # Cross-check against receipt.json summary
    rec_diffs = []
    if rec and rec.get("state") == "done" and ok:
        s = rec.get("summary") or {}
        if s.get("E") is not None and abs(s["E"] - parsed["E"]) > 1e-12:
            rec_diffs.append(f"E_diff={s['E'] - parsed['E']:.3e}")
        if is_freq and s.get("G") is not None and abs(s["G"] - parsed["G_sn1"]) > 1e-10:
            rec_diffs.append(f"G_diff={s['G'] - parsed['G_sn1']:.3e}")

    return {
        "present": True,
        "ok": ok,
        "why": why,
        "code": code,
        "E": parsed["E"],
        "G": parsed["G_sn1"],
        "G_raw": parsed["G_raw"],
        "srot": parsed["srot"],
        "srot1": parsed["srot1"],
        "vmin": parsed["vmin"],
        "geom": fxyz if fxyz is not None else parsed["geom"],
        "radii": parsed["radii"],
        "rec_state": rec.get("state") if rec else None,
        "rec_diffs": rec_diffs,
        "bang": parsed["bang"],
    }

def replay_set(set_name, work_dirs, step="2", exclude_species_in_dir=None):
    """
    Independently replay the funnel logic on a sealed input set from raw ORCA outputs.
    exclude_species_in_dir: dict {basename(w): set_of_species_to_ignore}
    """
    exclude_species_in_dir = exclude_species_in_dir or {}
    in_root = os.path.join(REPO, "db/inputs", set_name)
    funnel = json.load(open(os.path.join(in_root, "FUNNEL.json"), encoding="utf-8"))
    results = {}
    srot_notes = []
    receipt_mismatches = []

    for sp in funnel["species"]:
        name = sp["name"]
        # Find owning work dir
        owners = []
        for w in work_dirs:
            if name in exclude_species_in_dir.get(os.path.basename(w), set()):
                continue
            if any(d.startswith(name + "__") for d in os.listdir(w)):
                owners.append(w)
        assert len(owners) == 1, f"{set_name}/{name}: owners={owners}"
        wdir = owners[0]

        def get_start(tag):
            return read_xyz(os.path.join(in_root, "starts", f"{name}__{tag}.xyz"))

        job_cache = {}
        def get_job(kind, tag):
            key = (kind, tag)
            if key not in job_cache:
                jname = f"{name}__{tag}_{kind}"
                is_opt = kind in ("opt", "po")
                is_freq = kind in ("fq", "pf")
                exp_r = 1.39 if kind == "rz" else (2.10 if sp["env"].startswith("smd") and kind != "hy" else None)
                r = read_job_independent(wdir, jname, is_opt=is_opt, is_freq=is_freq, expected_zn_r=exp_r)
                if r and r.get("rec_diffs"):
                    receipt_mismatches.append((set_name, jname, r["rec_diffs"]))
                if r and r.get("ok") and is_freq and r["srot"] is not None and r["srot1"] is not None:
                    if abs(r["srot"] - r["srot1"]) > 1e-8:
                        srot_notes.append((set_name, jname, r["srot"], r["srot1"], (r["srot"] - r["srot1"]) * EV))
                job_cache[key] = r
            return job_cache[key]

        if sp["mode"] == "ref":
            r = get_job("opt", "R1")
            assert r and r["ok"], f"{set_name}/{name}: R1 failed {r}"
            results[name] = {
                "set": set_name, "K": sp["K"], "mode": "ref",
                "values": {"R1": {"job": "opt", "E": r["E"], "G": None, "vmin": None, "geom": r["geom"]}},
                "selections": {}, "drops": {}, "pushes": {},
                "sp_energies": {}, "best_sp_rank": {}, "shortlist": None,
                "extras": {},
            }
            continue

        # Map batch -> {own_tag: rank}
        mine = {}
        for t in sp["tags"]:
            own = t["same_as"] or t["tag"]
            mine.setdefault(t["batch"], {}).setdefault(own, t["rank"])

        # Step 1: SP energies
        E_sp = {}
        drops = {}
        pushes = {}
        for own in dict.fromkeys(x for v in mine.values() for x in v):
            r = get_job("sp", own)
            assert r is not None, f"{set_name}/{name} sp {own} missing"
            if r["ok"]:
                E_sp[own] = r["E"]
            else:
                drops[f"sp {own}"] = " · ".join(r["why"])

        # Rule 22 shortlist check (using ALL tags, mapping same_as -> own)
        tag_sp_eV = {}
        for t in sp["tags"]:
            own = t["same_as"] or t["tag"]
            if own in E_sp:
                tag_sp_eV[t["tag"]] = E_sp[own] * EV
        rows_sl = {b: [(t["rank"], tag_sp_eV[t["tag"]]) for t in sp["tags"] if t["batch"] == b and t["tag"] in tag_sp_eV] for b in "AB"}
        def sl_missed(rr):
            half = [e for rk, e in rr if rk <= 12]
            return (min(half) - min(e for _, e in rr)) if half else None
        sl_info = {
            "n_have": len(tag_sp_eV),
            "n_total": len(sp["tags"]),
            "A": sl_missed(rows_sl["A"]),
            "B": sl_missed(rows_sl["B"]),
            "AB": sl_missed(rows_sl["A"] + rows_sl["B"]),
        }

        def usable_opt(kind, x):
            r = get_job(kind, x)
            if r is None:
                return False
            if not r["ok"]:
                drops[f"{kind} {x}"] = " · ".join(r["why"])
                return False
            st = classify_step2(sp["kind"], get_start(x), r["geom"]) if step == "2" else classify_step3a(get_start(x), r["geom"])
            if st != sp["main"]:
                drops[f"{kind} {x}"] = st if st.startswith("✗") else f"꼴이 바뀜 ({st})"
                return False
            return True

        def fill_line(line, near_n, done_fn, good_fn, least):
            out = list(line[:near_n])
            for x in line[near_n:]:
                if not all(done_fn(y) for y in out) or sum(good_fn(y) for y in out) >= least:
                    break
                out.append(x)
            return out

        take = {}
        best_sp_rank = {}
        for b, v in mine.items():
            line = sorted((x for x in v if x in E_sp), key=lambda x: (E_sp[x], v[x]))[:4]
            best_sp_rank[b] = v[line[0]] if line else None
            near = sum(E_sp[x] <= E_sp[line[0]] + 0.15 / EV for x in line)
            take[("줄임", b)] = fill_line(
                line, near,
                lambda x: get_job("opt", x) is not None,
                lambda x: usable_opt("opt", x),
                2
            )
            if sp["mode"] == "both":
                take[("카드", b)] = sorted((x for x in v if x in E_sp), key=v.get)[:4]

        # Post-opt deduplication in exact order of take.values()
        kept = []
        rep = {}
        for x in dict.fromkeys(y for v in take.values() for y in v):
            if usable_opt("opt", x):
                rx = get_job("opt", x)
                found = None
                for y in kept:
                    ry = get_job("opt", y)
                    if same_conformer(rx["E"], rx["geom"], ry["E"], ry["geom"]):
                        found = y
                        break
                rep[x] = found if found is not None else x
                if found is None:
                    kept.append(x)

        def freq_value(x):
            for kind, pre in (("fq", None), ("pf", "po")):
                if pre is not None:
                    if not usable_opt(pre, x):
                        return None
                r = get_job(kind, x)
                assert r is not None, f"{set_name}/{name} {kind} {x} missing"
                if r["ok"]:
                    g_geom = get_job("po" if kind == "pf" else "opt", x)["geom"]
                    return {"job": kind, "E": r["E"], "G": r["G"], "vmin": r["vmin"], "geom": g_geom}
                if kind == "fq" and r["code"] == "imag":
                    pushes[f"fq {x}"] = f"허수 모드 {r['vmin']:.1f} cm⁻¹"
                    continue
                drops[f"{kind} {x}"] = " · ".join(r["why"])
                return None
            return None

        freq_lists = {}
        for (rule, b), v in take.items():
            line = sorted(dict.fromkeys(rep[x] for x in v if x in rep), key=lambda x: get_job("opt", x)["E"])
            near = sum(get_job("opt", x)["E"] <= get_job("opt", line[0])["E"] + 0.05 / EV for x in line[:2]) if line else 0
            freq_lists[(rule, b)] = line if rule == "카드" else fill_line(
                line, near,
                lambda x: True,
                lambda x: freq_value(x) is not None,
                1
            )

        vals = {}
        for x in dict.fromkeys(y for v in freq_lists.values() for y in v):
            fv = freq_value(x)
            if fv is not None:
                vals[x] = fv

        selections = {}
        for rule in dict.fromkeys(r for r, _ in take):
            low = {b: min((vals[x]["G"] for x in freq_lists[(rule, b)] if x in vals), default=None) for b in "AB"}
            ab = [g for g in low.values() if g is not None]
            selections[rule] = {
                "이완": {b: take[(rule, b)] for b in "AB"},
                "진동": {b: freq_lists[(rule, b)] for b in "AB"},
                "묶음의_최저_G": low,
                "최저_G": min(ab) if ab else None,
                "훑기_폭_eV": (max(ab) - min(ab)) * EV if len(ab) == 2 else None,
            }

        # Extras for Step 3a (rz, hy)
        extras = {}
        if sp.get("extra") and vals:
            best_tag = min(vals, key=lambda t: (vals[t]["G"], vals[t]["E"], t))
            for ek in sp["extra"]:
                er = get_job(ek, best_tag)
                extras[ek] = er

        results[name] = {
            "set": set_name, "K": sp["K"], "mode": sp["mode"],
            "values": vals, "selections": selections,
            "drops": drops, "pushes": pushes,
            "sp_energies": E_sp, "best_sp_rank": best_sp_rank,
            "shortlist": sl_info, "extras": extras,
            "wdir": wdir,
        }
    return results, srot_notes, receipt_mismatches

def pool_spread(selections):
    gA = [d["묶음의_최저_G"]["A"] for d in selections.values() if d["묶음의_최저_G"]["A"] is not None]
    gB = [d["묶음의_최저_G"]["B"] for d in selections.values() if d["묶음의_최저_G"]["B"] is not None]
    if not gA or not gB:
        return None
    return abs(min(gA) - min(gB)) * EV

def joint_width(plus_w, minus_w):
    if any(x is None for x in plus_w + minus_w):
        return None
    return max(math.sqrt(sum(x * x for x in plus_w + minus_w)), sum(plus_w), sum(minus_w))

def stamp_digest(doc):
    d = json.loads(json.dumps(doc, ensure_ascii=False))
    d["확정"].pop("지문", None)
    return sha256_bytes(json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())

# ── MAIN AUDIT ───────────────────────────────────────────────────────────────
def main():
    print("=" * 90)
    print("HH-3 INDEPENDENT RAW RECOMPUTATION AUDIT (Q3)")
    print("=" * 90)

    # ── 0. Seals & Provenance ────────────────────────────────────────────────
    print("\n[0] SEAL & PROVENANCE VERIFICATION")
    pub2 = json.load(open(f"{REPO}/db/properties/zn_step2_chain_reading_2026_12_31.json", encoding="utf-8"))
    pub3 = json.load(open(f"{REPO}/db/properties/zn_step3a_reading_2026_12_31.json", encoding="utf-8"))

    for sname in ("zn_step2a_2026_12_24", "zn_step2d_2026_12_28", "zn_step2e_2026_12_28", "zn_step2f_2026_12_29", "zn_step3a_2026_12_28", "zn_step4_2026_12_28", "zn_step4b_2026_12_30", "zn_binder_cluster_2026_12_23"):
        seal, n_ent, bad = check_input_seal(sname)
        m2 = pub2["확정"]["세트"].get(sname)
        m3 = pub3["확정"]["세트"].get(sname)
        ok2 = (m2 is None or m2 == seal)
        ok3 = (m3 is None or m3 == seal)
        print(f"  {sname:<28s} files={n_ent:3d} bad={len(bad)} seal={seal[:16]}.. match_r2={ok2} match_r3={ok3}")
        if bad:
            print(f"    BAD FILES: {bad[:5]}")

    d2_calc = stamp_digest(pub2)
    d3_calc = stamp_digest(pub3)
    print(f"  Step2 확정.지문 match: {d2_calc == pub2['확정']['지문']} (pub={pub2['확정']['지문'][:16]}.. calc={d2_calc[:16]}..)")
    print(f"  Step3a 확정.지문 match: {d3_calc == pub3['확정']['지문']} (pub={pub3['확정']['지문'][:16]}.. calc={d3_calc[:16]}..)")

    s4_sha = sha256_file(f"{REPO}/db/properties/zn_step4_reading_2026_12_31.json")
    r2_sha = sha256_file(f"{REPO}/db/properties/zn_step2_chain_reading_2026_12_31.json")
    print(f"  Step3a 받은_판독 zn_step4_reading sha match: {s4_sha == pub3['확정']['받은_판독']['zn_step4_reading_2026_12_31.json']}")
    print(f"    repo={s4_sha}")
    print(f"    pub3={pub3['확정']['받은_판독']['zn_step4_reading_2026_12_31.json']}")
    print(f"  Step3a 받은_판독 zn_step2_chain_reading sha match: {r2_sha == pub3['확정']['받은_판독']['zn_step2_chain_reading_2026_12_31.json']}")
    print(f"    repo={r2_sha}")
    print(f"    pub3={pub3['확정']['받은_판독']['zn_step2_chain_reading_2026_12_31.json']}")

    # ── 1. Step 0 water references ───────────────────────────────────────────
    print("\n[1] STEP 0 WATER REFERENCES (raw ORCA .out)")
    raw0 = f"{REPO}/db/raw/zn_binder_cluster_2026_12_23/hit2_1224_090542"
    w0 = {}
    for key, jname in (("h2o", "h2o_r2_smd"), ("w6", "zn_w6_r2_smd"), ("w5w1", "zn_w5_w1_r2_smd")):
        r = read_job_independent(raw0, jname, is_opt=True, is_freq=True, expected_zn_r=2.10 if "zn" in jname else None)
        w0[key] = r
        print(f"  {key:<5s} ({jname}): ok={r['ok']} E={r['E']:.12f} G_raw={r['G_raw']:.8f} srot={r['srot']:.8f} srot1={r['srot1']:.8f} G_sn1={r['G']:.10f} vmin={r['vmin']}")

    # Step 4 w6 and h2o and coo_w5 raw verification
    print("\n[1b] STEP 4 RAW REFERENCES (raw ORCA .out.xz)")
    raw4 = f"{REPO}/db/raw/zn_step4_2026_12_28/gabia_1230_092706"
    s4_w6_fq = read_job_independent(raw4, "w6__A3_fq", is_opt=False, is_freq=True, expected_zn_r=2.10)
    s4_w6_rz = read_job_independent(raw4, "w6__A3_rz", is_opt=False, is_freq=False, expected_zn_r=1.39)
    s4_w6_hy = read_job_independent(raw4, "w6__A3_hy", is_opt=False, is_freq=False, expected_zn_r=None)
    s4_h2o_hy = read_job_independent(raw4, "h2o__R1_hy", is_opt=False, is_freq=False)
    s4_coow5_rz = read_job_independent(raw4, "coo_w5__R1_rz", is_opt=False, is_freq=False, expected_zn_r=1.39)
    s4_coow5_hy = read_job_independent(raw4, "coo_w5__R1_hy", is_opt=False, is_freq=False)
    s4_w5out1_fq = read_job_independent(raw4, "w5_out1__A9_fq", is_opt=False, is_freq=True, expected_zn_r=2.10)
    print(f"  Step4 w6__A3_fq:    ok={s4_w6_fq['ok']} E={s4_w6_fq['E']:.12f} G_raw={s4_w6_fq['G_raw']:.8f} srot={s4_w6_fq['srot']:.8f} srot1={s4_w6_fq['srot1']:.8f} G_sn1={s4_w6_fq['G']:.8f} vmin={s4_w6_fq['vmin']}")
    print(f"  Step4 w6__A3_rz:    ok={s4_w6_rz['ok']} E={s4_w6_rz['E']:.12f} Zn_r={s4_w6_rz['radii'].get('Zn')}")
    print(f"  Step4 w6__A3_hy:    ok={s4_w6_hy['ok']} E={s4_w6_hy['E']:.12f} bang={s4_w6_hy['bang']}")
    print(f"  Step4 h2o__R1_hy:   ok={s4_h2o_hy['ok']} E={s4_h2o_hy['E']:.12f}")
    print(f"  Step4 coo_w5__R1_rz:ok={s4_coow5_rz['ok']} E={s4_coow5_rz['E']:.12f} Zn_r={s4_coow5_rz['radii'].get('Zn')}")
    print(f"  Step4 coo_w5__R1_hy:ok={s4_coow5_hy['ok']} E={s4_coow5_hy['E']:.12f}")
    print(f"  Step4 w5_out1__A9:  ok={s4_w5out1_fq['ok']} E={s4_w5out1_fq['E']:.12f} G_sn1={s4_w5out1_fq['G']:.8f} (vs Step0 w5w1 G={w0['w5w1']['G']:.8f}, diff={(s4_w5out1_fq['G']-w0['w5w1']['G'])*EV:+.6f} eV)")
    print(f"  Step0 vs Step4 w6:  dE={(w0['w6']['E']-s4_w6_fq['E'])*EV:+.6f} eV, dG={(w0['w6']['G']-s4_w6_fq['G'])*EV:+.6f} eV")

    # ── 2. Reading A: Step 2 Raw Replay ──────────────────────────────────────
    print("\n" + "=" * 90)
    print("[2] READING A — STEP 2 CHAIN LENGTH (raw replay of 2a, 2d, 2e, 2f)")
    print("=" * 90)
    step2_sets = {
        "zn_step2a_2026_12_24": [f"{REPO}/db/raw/zn_step2a_2026_12_24/{d}" for d in sorted(os.listdir(f"{REPO}/db/raw/zn_step2a_2026_12_24"))],
        "zn_step2d_2026_12_28": [f"{REPO}/db/raw/zn_step2d_2026_12_28/{d}" for d in sorted(os.listdir(f"{REPO}/db/raw/zn_step2d_2026_12_28"))],
        "zn_step2e_2026_12_28": [f"{REPO}/db/raw/zn_step2e_2026_12_28/{d}" for d in sorted(os.listdir(f"{REPO}/db/raw/zn_step2e_2026_12_28"))],
        "zn_step2f_2026_12_29": [f"{REPO}/db/raw/zn_step2f_2026_12_29/{d}" for d in sorted(os.listdir(f"{REPO}/db/raw/zn_step2f_2026_12_29"))],
    }
    raw2_by_set = {}
    all_srot = []
    all_rmis = []
    for sname, wdirs in step2_sets.items():
        res, sn, rm = replay_set(sname, wdirs, step="2")
        raw2_by_set[sname] = res
        all_srot += sn
        all_rmis += rm

    print(f"  Receipt vs raw .out.xz mismatches across 2a/2d/2e/2f: {len(all_rmis)}")
    for x in all_rmis[:10]:
        print("   MISMATCH:", x)
    print(f"  Non-trivial symmetry-number corrections (sn != 1) in Step 2: {len(all_srot)}")
    for x in all_srot[:10]:
        print("   SROT:", x)

    # Pool species across sets
    sp_records = {}
    for sname, res in raw2_by_set.items():
        for n, r in res.items():
            sp_records.setdefault(n, []).append(r)

    print("\n  --- Species-level pooling, chosen structure, width, ties, drops/pushes ---")
    chosen2 = {}
    for n in sorted(sp_records):
        q = sp_records[n]
        many = max(q, key=lambda x: x["K"])
        # All rows across sets
        rows = []
        for r in q:
            for tag, v in r["values"].items():
                gval = 0.0 if n == "i3" else v["G"]
                rows.append((gval, v["E"], f"{r['set']} {tag}", r["set"], tag, v["job"], v["vmin"], v["geom"]))
        rows.sort(key=lambda x: (x[0], x[1], x[2]))
        pick = rows[0]
        ties_1e6 = [x for x in rows if x[0] - pick[0] <= TIE_SAME]
        ties_1e4 = [x for x in rows if x[0] - pick[0] <= 1e-4]
        w_many = pool_spread(many["selections"]) if n != "i3" else None
        # Also compute pooled width across ALL sets if len(q) > 1
        all_sels = {}
        for idx_r, r in enumerate(q):
            for rk, rv in r["selections"].items():
                all_sels[f"{r['set']}_{rk}"] = rv
        w_pooled_all = pool_spread(all_sels) if len(q) > 1 else w_many

        # Compare against pub2["고른_구조"][n]
        pub_pick = pub2["고른_구조"][n]
        match_set = (pick[3] == pub_pick["고른_세트"])
        match_tag = (pick[4] == pub_pick["이름표"])
        match_job = (pick[5] == pub_pick["잡"])
        match_E = abs(pick[1] - pub_pick["E"]) < 1e-12
        match_G = (pub_pick["G"] is None and n == "i3") or (pub_pick["G"] is not None and abs(pick[0] - pub_pick["G"]) < 1e-10)
        ok_all = match_set and match_tag and match_job and match_E and match_G

        chosen2[n] = {
            "set": pick[3], "tag": pick[4], "job": pick[5],
            "E": pick[1], "G": None if n == "i3" else pick[0],
            "vmin": pick[6], "geom": pick[7],
            "width_many": w_many, "width_set": many["set"],
            "width_pooled_sets": w_pooled_all,
            "q": q, "many": many, "ties_1e6": ties_1e6,
        }
        w_str = f"{w_many:.6f}" if w_many is not None else "None    "
        extra_w = f" (old_w={pool_spread(q[0]['selections']):.6f}, pooled_sets_w={w_pooled_all:.6f})" if len(q) > 1 else ""
        print(f"  {n:<13s} pick={pick[3][-7:]}:{pick[4]:<3s}({pick[5]:3s}) E={pick[1]:16.10f} G={str(round(pick[0],8)) if n!='i3' else 'None':>14s} vmin={str(pick[6]):>6s} w={w_str} ties(1e-6)={len(ties_1e6)} match={ok_all}{extra_w}")
        if not ok_all:
            print(f"    !!! DISCREPANCY vs pub2: pub={pub_pick}")
        for r in q:
            if r["drops"] or r["pushes"]:
                print(f"      [{r['set']}] pushes={r['pushes']} drops={r['drops']}")

    # Check census for i3_* species
    print("\n  --- I3 census check (센_수) ---")
    for n in sorted(pub2["센_수"]):
        seen_total = 0
        rem_total = 0
        away_total = 0
        other_total = 0
        fail_total = 0
        for r in sp_records[n]:
            seen = list(dict.fromkeys(x for d in r["selections"].values() for b in "AB" for x in d["이완"][b]))
            why_by_tag = {k.split()[-1]: v for k, v in r["drops"].items()}
            seen_total += len(seen)
            for x in seen:
                t = why_by_tag.get(x)
                if t is None:
                    rem_total += 1
                elif t.startswith("꼴이 바뀜") and "i3_away" in t:
                    away_total += 1
                elif t.startswith(("꼴이 바뀜", "✗")):
                    other_total += 1
                else:
                    fail_total += 1
        calc_c = {"본_것": seen_total, "남은_것": rem_total, "떨어진_것": away_total, "다른_꼴": other_total, "실패": fail_total}
        print(f"  {n:<13s} calc={calc_c} pub={pub2['센_수'][n]} match={calc_c == pub2['센_수'][n]}")

    # Compute ALL 6 chain rows
    print("\n  --- Chain table (6 rows: 사슬 1/2/3 x –COOH/–COO⁻) ---")
    CHAIN = {1: "paa1", 2: "paa2r", 3: "paa3rr"}
    STATE = {"h": "–COOH", "m": "–COO⁻"}
    tab_calc = {}
    tab_exact_std = {}
    for ci, cname in CHAIN.items():
        for st, sk in STATE.items():
            L = chosen2[f"{cname}_{st}"]
            Z = chosen2[f"zn_{cname}_{st}"]
            I = chosen2[f"i3_{cname}_{st}"]
            I3 = chosen2["i3"]
            dE = (Z["E"] + w0["h2o"]["E"] - w0["w6"]["E"] - L["E"]) * EV
            dG_code = (Z["G"] + w0["h2o"]["G"] - w0["w6"]["G"] - L["G"]) * EV + CODE_STD_W
            dG_exact = (Z["G"] + w0["h2o"]["G"] - w0["w6"]["G"] - L["G"]) * EV + EXACT_STD_W
            dG_51 = dG_code - (w0["w5w1"]["G"] - w0["w6"]["G"]) * EV
            i3_E = (I["E"] - L["E"] - I3["E"]) * EV
            row_key = f"사슬 {ci} {sk}"
            pub_r = pub2["표_eV"][row_key]
            tab_calc[(ci, st)] = {"교환_ΔE": dE, "교환_ΔG": dG_code, "교환_ΔG_5+1": dG_51, "I3_결합_E": i3_E,
                                  "폭": {"토막": L["width_many"], "Zn": Z["width_many"], "I3": I["width_many"]}}
            tab_exact_std[(ci, st)] = dG_exact
            diffs = {
                "dE": abs(dE - pub_r["교환_ΔE"]),
                "dG": abs(dG_code - pub_r["교환_ΔG"]),
                "dG51": abs(dG_51 - pub_r["교환_ΔG_5+1"]),
                "I3E": abs(i3_E - pub_r["I3_결합_E"]),
                "wL": abs(L["width_many"] - pub_r["폭"]["토막"]),
                "wZ": abs(Z["width_many"] - pub_r["폭"]["Zn"]),
                "wI": abs(I["width_many"] - pub_r["폭"]["I3"]),
            }
            max_d = max(diffs.values())
            print(f"  {row_key:<14s} dE={dE:+.8f} dG={dG_code:+.8f} (exactStd={dG_exact:+.8f}) dG5+1={dG_51:+.8f} I3E={i3_E:+.8f} w=({L['width_many']:.5f},{Z['width_many']:.5f},{I['width_many']:.5f}) maxDiff={max_d:.2e}")

    # 2->3 changes
    print("\n  --- 2 -> 3 Changes (5 quantities) ---")
    chg_calc = {
        "교환 ΔG –COOH": tab_calc[(3, "h")]["교환_ΔG"] - tab_calc[(2, "h")]["교환_ΔG"],
        "교환 ΔG –COO⁻": tab_calc[(3, "m")]["교환_ΔG"] - tab_calc[(2, "m")]["교환_ΔG"],
    }
    chg_calc["그 둘의 차 (–COO⁻ − –COOH)"] = chg_calc["교환 ΔG –COO⁻"] - chg_calc["교환 ΔG –COOH"]
    chg_calc["I₃⁻ 결합 –COOH"] = tab_calc[(3, "h")]["I3_결합_E"] - tab_calc[(2, "h")]["I3_결합_E"]
    chg_calc["I₃⁻ 결합 –COO⁻"] = tab_calc[(3, "m")]["I3_결합_E"] - tab_calc[(2, "m")]["I3_결합_E"]
    for k, v in chg_calc.items():
        pv = pub2["변화_2→3_eV"][k]
        over = abs(v) > 0.05
        print(f"  {k:<28s} calc={v:+.10f}  pub={pv:+.10f}  diff={abs(v-pv):.2e}  >0.05? {over}")

    # Rule 10 selection sensitivity — Method A (am10: many ways + global pick) vs Method B (all sets ways)
    print("\n  --- Rule 10 Selection Sensitivity (다섯_수의_범위_eV) ---")
    def get_ways_one(rec):
        out = {}
        for d in rec["selections"].values():
            for b in "AB":
                q = [(rec["values"][x]["G"], rec["values"][x]["E"], x) for x in d["진동"][b] if x in rec["values"]]
                if q:
                    g, e, x = min(q)
                    out[x] = (g, e, x)
        return list(out.values())

    def compute_rule10(mode="am10"):
        cand = {}
        for st in ("h", "m"):
            for c in ("paa2r", "paa3rr"):
                for pre in ("", "zn_", "i3_"):
                    nm = f"{pre}{c}_{st}"
                    ch = chosen2[nm]
                    if mode == "am10":
                        pts = [(g, e) for g, e, _ in get_ways_one(ch["many"])] + [(ch["G"], ch["E"])]
                    else:
                        pts = []
                        for r in ch["q"]:
                            pts += [(g, e) for g, e, _ in get_ways_one(r)]
                        pts.append((ch["G"], ch["E"]))
                    # deduplicate exact tuples
                    cand[nm] = list(dict.fromkeys(pts))
        names_list = list(cand.keys())
        mins = {k: float("inf") for k in chg_calc}
        maxs = {k: float("-inf") for k in chg_calc}
        n_total = 0
        n_chain3 = 0
        for combo in itertools.product(*(cand[nm] for nm in names_list)):
            n_total += 1
            m = dict(zip(names_list, combo))
            d_h = ((m["zn_paa3rr_h"][0] - m["paa3rr_h"][0]) - (m["zn_paa2r_h"][0] - m["paa2r_h"][0])) * EV
            d_m = ((m["zn_paa3rr_m"][0] - m["paa3rr_m"][0]) - (m["zn_paa2r_m"][0] - m["paa2r_m"][0])) * EV
            d_gap = d_m - d_h
            i_h = ((m["i3_paa3rr_h"][1] - m["paa3rr_h"][1]) - (m["i3_paa2r_h"][1] - m["paa2r_h"][1])) * EV
            i_m = ((m["i3_paa3rr_m"][1] - m["paa3rr_m"][1]) - (m["i3_paa2r_m"][1] - m["paa2r_m"][1])) * EV
            cur = {
                "교환 ΔG –COOH": d_h,
                "교환 ΔG –COO⁻": d_m,
                "그 둘의 차 (–COO⁻ − –COOH)": d_gap,
                "I₃⁻ 결합 –COOH": i_h,
                "I₃⁻ 결합 –COO⁻": i_m,
            }
            if all(abs(x) <= 0.05 for x in cur.values()):
                n_chain3 += 1
            for k, val in cur.items():
                if val < mins[k]: mins[k] = val
                if val > maxs[k]: maxs[k] = val
        return {k: (mins[k], maxs[k]) for k in chg_calc}, n_chain3, n_total, {k: len(v) for k, v in cand.items()}

    r10_am10, n3_a, nt_a, c_a = compute_rule10("am10")
    r10_all, n3_b, nt_b, c_b = compute_rule10("all_sets")
    print(f"  am10 mode: {n3_a}/{nt_a} combos give 사슬 3 -> sensitive={n3_a > 0} (pub={pub2['고르기']['말']})")
    print(f"  all_sets mode: {n3_b}/{nt_b} combos give 사슬 3 -> sensitive={n3_b > 0}")
    print(f"  cand counts (am10): {c_a}")
    print(f"  cand counts (all):  {c_b}")
    for k in chg_calc:
        lo_p, hi_p = pub2["고르기"]["다섯_수의_범위_eV"][k]
        lo_a, hi_a = r10_am10[k]
        lo_b, hi_b = r10_all[k]
        print(f"  {k:<28s} am10=[{lo_a:+.8f}, {hi_a:+.8f}] pub=[{lo_p:+.8f}, {hi_p:+.8f}] diff=({abs(lo_a-lo_p):.1e},{abs(hi_a-hi_p):.1e}) | all_sets=[{lo_b:+.6f}, {hi_b:+.6f}]")

    # Rule 22 (shortlist_check) AND amend7 ⑤ (xTB rank <= 12) across ALL 4 Step 2 sets!
    print("\n  --- Rule 22 (first-half miss > 0.05 eV) vs amend7 ⑤ (xTB rank > 12) on ALL Step 2 sets ---")
    print(f"  {'Set':<22s} {'Species':<13s} {'nSP':>7s} {'A_miss':>8s} {'B_miss':>8s} {'AB_miss':>8s} {'rkA':>4s} {'rkB':>4s} {'R22>0.05':>9s} {'Am7_rk>12':>9s} {'ActiveSet?':>10s}")
    for sname in ("zn_step2a_2026_12_24", "zn_step2d_2026_12_28", "zn_step2e_2026_12_28", "zn_step2f_2026_12_29"):
        for n, r in raw2_by_set[sname].items():
            if n == "i3":
                continue
            sl = r["shortlist"]
            rkA, rkB = r["best_sp_rank"]["A"], r["best_sp_rank"]["B"]
            r22_flag = sl["AB"] is None or sl["AB"] > 0.05
            am7_flag = (rkA is None or rkA > 12 or rkB is None or rkB > 12)
            active = (chosen2[n]["width_set"] == sname)
            fmt = lambda x: "   None" if x is None else f"{x:8.5f}"
            print(f"  {sname:<22s} {n:<13s} {sl['n_have']:>3d}/{sl['n_total']:<3d} {fmt(sl['A'])} {fmt(sl['B'])} {fmt(sl['AB'])} {str(rkA):>4s} {str(rkB):>4s} {str(r22_flag):>9s} {str(am7_flag):>9s} {str(active):>10s}")

    # ── 2b. Check zn_day05_2026_12_31.html and embedded ZIP ──────────────────
    print("\n  --- zn_day05_2026_12_31.html Verification (SVG, text, H-bonds, Zn-O, embedded ZIP) ---")
    html_txt = open(f"{REPO}/docs/collab/zn_day05_2026_12_31.html", encoding="utf-8").read()
    # Check Zn-O(COO-) distances and H-bonds on chosen zn_paa1_m, zn_paa2r_m, zn_paa3rr_m
    for label, nm in (("One unit", "zn_paa1_m"), ("Two units", "zn_paa2r_m"), ("Three units", "zn_paa3rr_m")):
        at = chosen2[nm]["geom"]
        zn = next(p for e, p in at if e == "Zn")
        cs = [i for i, (e, _) in enumerate(at) if e == "C"]
        os_ = [i for i, (e, _) in enumerate(at) if e == "O"]
        hs = [i for i, (e, _) in enumerate(at) if e == "H"]
        own_h = {o: [h for h in hs if vdist(at[o][1], at[h][1]) < 1.25] for o in os_}
        o_to_c = {o: next((c for c in cs if is_bonded("O", at[o][1], "C", at[c][1])), None) for o in os_}
        ion_o = {o for o, c in o_to_c.items() if c is not None and not any(own_h[q] for q in os_ if o_to_c[q] == c)}
        near_o = [o for o in os_ if vdist(at[o][1], zn) < CUT_FIRST]
        near_ion = [vdist(at[o][1], zn) for o in near_o if o in ion_o]
        near_wat = sorted(vdist(at[o][1], zn) for o in near_o if o_to_c[o] is None)
        # Check H-bonds between COOH and COO-
        hbs = []
        for o in os_:
            for h in own_h[o]:
                for q in os_:
                    if q != o:
                        d = vdist(at[h][1], at[q][1])
                        if d < 2.5:
                            ang = angle_deg(at[o][1], at[h][1], at[q][1])
                            k_o = "COO-" if o in ion_o else ("water" if o_to_c[o] is None else "COOH")
                            k_q = "COO-" if q in ion_o else ("water" if o_to_c[q] is None else "COOH")
                            hbs.append((k_o, k_q, round(d, 3), round(ang, 1)))
        print(f"  {nm} ({label}): CN={len(near_o)} Zn-O(COO-)={[round(x,4) for x in near_ion]} Zn-O(w)={[round(x,3) for x in near_wat]}")
        print(f"    H-bonds (<2.5A): {hbs}")

    # Decode embedded ZIP in zn_day05_2026_12_31.html
    m_zip = re.search(r'href="data:application/zip;base64,([^"]+)"', html_txt)
    assert m_zip, "Embedded ZIP not found in zn_day05_2026_12_31.html"
    zbytes = base64.b64decode(m_zip.group(1))
    zf = zipfile.ZipFile(io.BytesIO(zbytes))
    print(f"  Embedded ZIP: {len(zbytes)} bytes, {len(zf.namelist())} files")
    for fn in sorted(zf.namelist()):
        if fn.endswith(".csv"):
            print(f"  -- ZIP CSV: {fn} --")
            print(zf.read(fn).decode("utf-8").strip())

    # Verify XYZ coordinates in ZIP match raw chosen _final.xyz!
    zip_xyz_checks = []
    pack2 = json.load(open(f"{REPO}/db/properties/zn_step2_pack_2026_12_31.json", encoding="utf-8"))
    for entry in pack2["자료"]:
        sp_n = entry["종"]
        zname = f"zn_paa_length_data_2026_12_31/structures/{entry['이름']}.xyz"
        ztxt = zf.read(zname).decode("utf-8").splitlines()
        n_at = int(ztxt[0])
        z_at = [(ln.split()[0], tuple(float(x) for x in ln.split()[1:4])) for ln in ztxt[2:2+n_at]]
        raw_at = chosen2[sp_n]["geom"]
        maxd = max(vdist(a[1], b[1]) for a, b in zip(z_at, raw_at)) if len(z_at) == len(raw_at) else 999.0
        same_el = ([a[0] for a in z_at] == [b[0] for b in raw_at])
        zip_xyz_checks.append((sp_n, same_el, maxd))
    bad_xyz = [x for x in zip_xyz_checks if not x[1] or x[2] > 1e-6]
    print(f"  ZIP XYZ vs raw chosen _final.xyz: {len(zip_xyz_checks)} checked, mismatches={len(bad_xyz)} (max_d={max(x[2] for x in zip_xyz_checks):.2e} A)")

    # Check Figure 1 SVG coordinates in zn_day05_2026_12_31.html
    m_svg1 = re.search(r'<!-- zn_draw:chain -->(.*?)<!-- /zn_draw -->', html_txt, re.S)
    if m_svg1:
        s1 = m_svg1.group(1)
        # Axis mapping: x=128 -> -0.2, x=390 -> +0.4  => x(v) = 128 + (v - (-0.2)) * (390-128)/0.6
        rings = [float(x) for x in re.findall(r'<circle cx="([\d.]+)" cy="[\d.]+" r="8" fill="none"', s1)]
        dots = [float(x) for x in re.findall(r'<circle cx="([\d.]+)" cy="[\d.]+" r="6" fill="#0d9488"', s1)]
        to_val = lambda px: -0.2 + (px - 128.0) * 0.6 / (390.0 - 128.0)
        d12_calc = [
            tab_calc[(2, "h")]["교환_ΔG"] - tab_calc[(1, "h")]["교환_ΔG"],
            tab_calc[(2, "m")]["교환_ΔG"] - tab_calc[(1, "m")]["교환_ΔG"],
            (tab_calc[(2, "m")]["교환_ΔG"] - tab_calc[(1, "m")]["교환_ΔG"]) - (tab_calc[(2, "h")]["교환_ΔG"] - tab_calc[(1, "h")]["교환_ΔG"]),
            tab_calc[(2, "h")]["I3_결합_E"] - tab_calc[(1, "h")]["I3_결합_E"],
            tab_calc[(2, "m")]["I3_결합_E"] - tab_calc[(1, "m")]["I3_결합_E"],
        ]
        d23_calc = list(chg_calc.values())
        print("  Figure 1 SVG 1->2 rings vs raw:", [(round(to_val(px), 4), round(v, 4), round(abs(to_val(px)-v), 4)) for px, v in zip(rings, d12_calc)])
        print("  Figure 1 SVG 2->3 dots  vs raw:", [(round(to_val(px), 4), round(v, 4), round(abs(to_val(px)-v), 4)) for px, v in zip(dots, d23_calc)])

    # ── 3. Reading B: Step 3a Raw Replay ─────────────────────────────────────
    print("\n" + "=" * 90)
    print("[3] READING B — STEP 3a SULFATE CHECK (raw replay of zn_step3a_2026_12_28)")
    print("=" * 90)
    w3a = [f"{REPO}/db/raw/zn_step3a_2026_12_28/{d}" for d in sorted(os.listdir(f"{REPO}/db/raw/zn_step3a_2026_12_28"))]
    # Exclude partial cell_w5 in kgy_1231_161640 (ibba_1230_090532 has the complete cell_w5)
    raw3a, srot3a, rmis3a = replay_set("zn_step3a_2026_12_28", w3a, step="3a", exclude_species_in_dir={"kgy_1231_161640": {"cell_w5"}})

    print(f"  Receipt vs raw .out.xz mismatches in Step 3a: {len(rmis3a)}")
    for x in rmis3a[:10]:
        print("   MISMATCH:", x)
    print(f"  Non-trivial symmetry-number corrections (sn != 1) in Step 3a: {len(srot3a)}")
    for x in srot3a:
        print(f"   SROT: {x[0]}/{x[1]} srot={x[2]:.8f} srot1={x[3]:.8f} delta={x[4]:+.6f} eV")

    # Also compare kgy partial cell_w5 vs ibba complete cell_w5 on overlapping jobs!
    print("\n  --- Cross-machine check: kgy partial cell_w5 vs ibba complete cell_w5 ---")
    kgy_dir = f"{REPO}/db/raw/zn_step3a_2026_12_28/kgy_1231_161640"
    ibba_dir = f"{REPO}/db/raw/zn_step3a_2026_12_28/ibba_1230_090532"
    for j in ("cell_w5__A2_fq", "cell_w5__A19_fq", "cell_w5__A2_opt"):
        rk = read_job_independent(kgy_dir, j, is_opt=j.endswith("_opt"), is_freq=j.endswith("_fq"), expected_zn_r=2.10)
        ri = read_job_independent(ibba_dir, j, is_opt=j.endswith("_opt"), is_freq=j.endswith("_fq"), expected_zn_r=2.10)
        dE_m = (rk["E"] - ri["E"]) * EV if rk and ri and rk["E"] and ri["E"] else None
        dG_m = (rk["G"] - ri["G"]) * EV if rk and ri and rk["G"] and ri["G"] else None
        print(f"  {j}: kgy_ok={rk['ok']} ibba_ok={ri['ok']} dE={dE_m} eV dG={dG_m} eV")

    # Compare Step 3a species vs pub3["종"]
    pub3_by_sp = {r["종"]: r for r in pub3["종"]}
    print("\n  --- Step 3a Species Replay vs Published JSON ---")
    for n, r in raw3a.items():
        pr = pub3_by_sp[n]
        rows = sorted(((v["G"], v["E"], tag, v["job"], v["vmin"]) for tag, v in r["values"].items()), key=lambda x: (x[0], x[1], x[2]))
        pick = rows[0]
        ties = [x for x in rows if x[0] - pick[0] <= TIE_SAME]
        w_pool = pool_spread(r["selections"])
        rz = r["extras"].get("rz")
        hy = r["extras"].get("hy")
        pub_a = pr["답"]
        m_tag = (pick[2] == pub_a["이름표"] and pick[3] == pub_a["잡"])
        m_E = abs(pick[1] - pub_a["E"]) < 1e-12
        m_G = abs(pick[0] - pub_a["G"]) < 1e-10
        m_w = abs(w_pool - pub3["값_Eh"][n]["폭"]) < 1e-10
        m_rz = (rz is None and "rz" not in pr["덧잡"]) or (rz is not None and abs(rz["E"] - pr["덧잡"]["rz"]["E"]) < 1e-12)
        m_hy = (hy is None and "hy" not in pr["덧잡"]) or (hy is not None and abs(hy["E"] - pr["덧잡"]["hy"]["E"]) < 1e-12)
        m_sel = (
            r["selections"]["줄임"]["이완"] == pr["고른_것"]["줄임"]["이완"]
            and r["selections"]["줄임"]["진동"] == pr["고른_것"]["줄임"]["진동"]
            and r["selections"]["카드"]["이완"] == pr["고른_것"]["카드"]["이완"]
            and r["selections"]["카드"]["진동"] == pr["고른_것"]["카드"]["진동"]
        )
        print(f"  {n:<12s} pick={pick[2]:<3s}({pick[3]}) E={pick[1]:16.10f} G={pick[0]:14.8f} vmin={pick[4]:6.2f} w={w_pool:.6f} ties={len(ties)} match(tag/E/G/w/rz/hy/sel)={m_tag}/{m_E}/{m_G}/{m_w}/{m_rz}/{m_hy}/{m_sel}")
        if not (m_tag and m_E and m_G and m_w and m_rz and m_hy and m_sel):
            print(f"    !!! MISMATCH for {n}:")
            print(f"      calc sel={r['selections']}")
            print(f"      pub  sel={pr['고른_것']}")
        if r["pushes"] or r["drops"]:
            print(f"      pushes={r['pushes']} drops={r['drops']}")

    # Check coo_w6x__A1_rz and coo_w6x__A1_hy start geometries match coo_w6x__A1_po_final.xyz (not opt)!
    print("\n  --- Verify coo_w6x__A1 pushed geometry used for pf, rz, hy ---")
    coow6_opt = read_xyz(f"{kgy_dir}/coo_w6x__A1_opt/coo_w6x__A1_opt_final.xyz")
    coow6_po = read_xyz(f"{kgy_dir}/coo_w6x__A1_po/coo_w6x__A1_po_final.xyz")
    for sub in ("pf", "rz", "hy"):
        st_xyz = read_xyz(f"{kgy_dir}/coo_w6x__A1_{sub}/coo_w6x__A1_{sub}_start.xyz")
        d_opt = max(vdist(a[1], b[1]) for a, b in zip(st_xyz, coow6_opt))
        d_po = max(vdist(a[1], b[1]) for a, b in zip(st_xyz, coow6_po))
        print(f"  coo_w6x__A1_{sub}_start.xyz: max_dist_to_opt={d_opt:.6f} A, max_dist_to_po={d_po:.6f} A")

    # CRITICAL: Rule 13 H-bond check on EVERY relaxed geometry of so4_w6x and coo_w6x (130 deg AND 150 deg)!
    print("\n  --- CRITICAL Rule 13 H-bond check on so4_w6x and coo_w6x (all freq AND all opt) ---")
    for spn in ("so4_w6x", "coo_w6x"):
        r = raw3a[spn]
        print(f"  Species: {spn} (n_freq={len(r['values'])})")
        pass130, pass150 = [], []
        for tag, v in sorted(r["values"].items(), key=lambda kv: kv[1]["G"]):
            p25, allb = hbond_bridges_w6x(v["geom"])
            ok130 = any(ang > 130.0 for _, ang, *_ in p25)
            ok150 = any(ang > 150.0 for _, ang, *_ in p25)
            if ok130: pass130.append((v["G"], tag))
            if ok150: pass150.append((v["G"], tag))
            best_ang = max((ang for _, ang, *_ in p25), default=0.0)
            best_d = min((d for d, _, *_ in p25), default=99.0)
            n_hb130 = sum(1 for _, ang, *_ in p25 if ang > 130.0)
            n_hb150 = sum(1 for _, ang, *_ in p25 if ang > 150.0)
            print(f"    {tag:<4s} ({v['job']}) G={v['G']:.8f} n(<=2.5A)={len(p25)} n(>130°)={n_hb130} n(>150°)={n_hb150} min_d={best_d:.3f}A max_ang={best_ang:.1f}° pass130={ok130} pass150={ok150}")
        pass130.sort(); pass150.sort()
        pub_hb = pub3["물을_사이에_둔_쌍"][spn]
        calc_hb = {
            "본_것": len(r["values"]),
            "수소_결합이_있는_것": len(pass130),
            "뺀_것": sorted(set(r["values"]) - {t for _, t in pass130}),
            "답이_바뀌었나": pass130[0][1] != min(r["values"], key=lambda t: r["values"][t]["G"]),
            "더_곧은_각에서도_같은_답": bool(pass130 and pass150 and pass130[0][1] == pass150[0][1]),
            "더_곧은_각의_남은_것": len(pass150),
        }
        print(f"    Summary calc={calc_hb}")
        print(f"    Summary pub ={pub_hb}  MATCH={calc_hb == pub_hb}")

    # Rule 22 shortlist check on Step 3a
    print("\n  --- Rule 22 (shortlist_check) & xTB rank on Step 3a ---")
    print(f"  {'Species':<12s} {'nSP':>7s} {'A_miss':>8s} {'B_miss':>8s} {'AB_miss':>8s} {'rkA':>4s} {'rkB':>4s} {'R22>0.05':>9s} {'rk>12':>6s}")
    for n, r in raw3a.items():
        sl = r["shortlist"]
        rkA, rkB = r["best_sp_rank"]["A"], r["best_sp_rank"]["B"]
        r22 = sl["AB"] is None or sl["AB"] > 0.05
        rk12 = (rkA is None or rkA > 12 or rkB is None or rkB > 12)
        fmt = lambda x: "   None" if x is None else f"{x:8.5f}"
        print(f"  {n:<12s} {sl['n_have']:>3d}/{sl['n_total']:<3d} {fmt(sl['A'])} {fmt(sl['B'])} {fmt(sl['AB'])} {str(rkA):>4s} {str(rkB):>4s} {str(r22):>9s} {str(rk12):>6s}")

    # Build complete values dict for Step 3a equations (strictly from raw ORCA)
    V3 = {
        "h2o": {"E": w0["h2o"]["E"], "G": w0["h2o"]["G"], "rz": w0["h2o"]["E"], "hy": s4_h2o_hy["E"], "w": 0.0},
        "w6": {"E": w0["w6"]["E"], "G": w0["w6"]["G"], "rz": s4_w6_rz["E"], "hy": s4_w6_hy["E"], "w": 0.0},  # Step 4 w6 spread=0.0
        "coo_w5": {"E": chosen2["zn_paa1_m"]["E"], "G": chosen2["zn_paa1_m"]["G"], "rz": s4_coow5_rz["E"], "hy": s4_coow5_hy["E"], "w": chosen2["zn_paa1_m"]["width_many"]},
        "coo": {"E": chosen2["paa1_m"]["E"], "G": chosen2["paa1_m"]["G"], "rz": chosen2["paa1_m"]["E"], "hy": None, "w": chosen2["paa1_m"]["width_many"]},
    }
    for n, r in raw3a.items():
        best_tag = min(r["values"], key=lambda t: (r["values"][t]["G"], r["values"][t]["E"], t))
        bv = r["values"][best_tag]
        V3[n] = {
            "E": bv["E"], "G": bv["G"],
            "rz": r["extras"]["rz"]["E"] if "rz" in r["extras"] else None,
            "hy": r["extras"]["hy"]["E"] if "hy" in r["extras"] else None,
            "w": pool_spread(r["selections"]),
        }

    # Verify V3 against pub3["값_Eh"]
    print("\n  --- Step 3a 값_Eh Verification ---")
    for n, vals in V3.items():
        pv = pub3["값_Eh"][n]
        diffs = []
        for k_my, k_pub in (("E", "E"), ("G", "G"), ("rz", "반지름E"), ("hy", "혼성E"), ("w", "폭")):
            a, b = vals[k_my], pv[k_pub]
            if (a is None) != (b is None) or (a is not None and abs(a - b) > 1e-10):
                diffs.append((k_pub, a, b))
        print(f"  {n:<12s} match={not diffs}" + (f" DIFFS={diffs}" if diffs else ""))

    # Compute ALL 8 reaction rows in Step 3a
    def has_zn(n):
        return n.startswith("zn_") or bool(re.search(r"(?:^|_)w\d", n))

    def eval_rxn(a, b=((), (), 0), std_1m=CODE_STD_1M, std_w=CODE_STD_W):
        up = Counter(a[0]) + Counter(b[1])
        down = Counter(a[1]) + Counter(b[0])
        nw = a[2] - b[2]
        if nw > 0: up["h2o"] += nw
        if nw < 0: down["h2o"] += -nw
        both = up & down
        up_l = list((up - both).elements())
        down_l = list((down - both).elements())
        out = {}
        for k in ("E", "G", "rz", "hy"):
            def getv(n):
                if k == "rz" and not has_zn(n):
                    return V3[n]["E"]
                return V3[n][k]
            xs = [getv(n) for n in up_l]
            ys = [getv(n) for n in down_l]
            if None in xs or None in ys:
                out[k] = None
            else:
                val = (sum(xs) - sum(ys)) * EV
                if k == "G":
                    val += (len(up_l) - len(down_l)) * std_1m + nw * std_w
                out[k] = val
        out["w"] = joint_width([V3[n]["w"] for n in up_l], [V3[n]["w"] for n in down_l])
        return out

    rxns = [
        ("so4 pair (out1)", (("so4_w5_out1",), ("so4_w6x",), 0)),
        ("so4 pair (+h2o)", (("so4_w5",), ("so4_w6x",), 1)),
        ("so4 exchange",    (("so4_w5",), ("w6", "so4"), 1)),
        ("coo pair (out1)", (("coo_w5_out1",), ("coo_w6x",), 0)),
        ("coo pair (+h2o)", (("coo_w5",), ("coo_w6x",), 1)),
        ("coo exchange",    (("coo_w5",), ("w6", "coo"), 1)),
        ("coo aq2 exch",    (("coo_w5",), ("w6", "coo_aq2"), 3)),
        ("cell exchange",   (("cell_w5",), ("w6", "cell"), 1)),
    ]
    print("\n  --- Step 3a 8 Reaction Rows (code STD vs exact STD vs published JSON) ---")
    calc_rows = []
    for i, (label, spec) in enumerate(rxns):
        rc = eval_rxn(spec, std_1m=CODE_STD_1M, std_w=CODE_STD_W)
        re_ = eval_rxn(spec, std_1m=EXACT_STD_1M, std_w=EXACT_STD_W)
        pr = pub3["표"][i]
        calc_rows.append(rc)
        max_d = max(
            0.0 if rc[k1] is None and pr[k2] is None else abs(rc[k1] - pr[k2])
            for k1, k2 in (("E", "E"), ("G", "G"), ("rz", "반지름E"), ("hy", "혼성E"), ("w", "폭"))
        )
        print(f"  [{i}] {label:<16s} E={rc['E']:+.6f} G={rc['G']:+.6f} (exactStd={re_['G']:+.6f}) rz={rc['rz']:+.6f} hy={str(round(rc['hy'],6)) if rc['hy'] is not None else 'None':>10s} W={rc['w']:.6f} maxDiff={max_d:.2e}")

    # Sulfate check (Rule 14)
    print("\n  --- Sulfate Check (Rule 14) ---")
    dG_so4 = calc_rows[0]["G"]
    W_so4 = calc_rows[0]["w"]
    d_code = dG_so4 - CODE_RAMAN_EXP
    d_exact = dG_so4 - EXACT_RAMAN_EXP
    ends_code = [W_so4 - d_code, -W_so4 - d_code]
    verdict_so4 = "맞는다" if abs(d_code) + W_so4 <= 0.10 else ("어긋난다" if abs(d_code) - W_so4 > 0.10 else "보류")
    print(f"  ΔG(so4_w6x -> so4_w5_out1) = {dG_so4:+.10f} eV")
    print(f"  Raman EXP: code={CODE_RAMAN_EXP:+.6f} eV, exact -kT ln(44/56)={EXACT_RAMAN_EXP:+.8f} eV")
    print(f"  d (code)  = {d_code:+.10f} eV (pub={pub3['황산_이온']['d_eV']:+.10f}, diff={abs(d_code-pub3['황산_이온']['d_eV']):.2e})")
    print(f"  d (exact) = {d_exact:+.10f} eV")
    print(f"  W         = {W_so4:.10f} eV (pub={pub3['황산_이온']['W_eV']:.10f}, diff={abs(W_so4-pub3['황산_이온']['W_eV']):.2e})")
    print(f"  |d| + W   = {abs(d_code) + W_so4:.10f} eV (vs 0.10)")
    print(f"  |d| - W   = {abs(d_code) - W_so4:.10f} eV (vs 0.10)")
    print(f"  Verdict   = {verdict_so4} (pub={pub3['황산_이온']['말']})")
    print(f"  Shift ends= {ends_code} (pub={pub3['황산_이온']['옮길_두_끝_eV']})")

    # COO- vs SO4^2- (versus)
    print("\n  --- –COO⁻ vs SO₄²⁻ Comparison ---")
    vs_calc = eval_rxn((("coo_w5_out1",), ("coo_w6x",), 0), (("so4_w5_out1",), ("so4_w6x",), 0))
    vs_pub = pub3["–COO⁻ 와 황산 이온"]["차_eV"]
    for k1, k2 in (("E", "E"), ("G", "G"), ("rz", "반지름E"), ("hy", "혼성E"), ("w", "폭")):
        print(f"  {k2:<8s} calc={vs_calc[k1]:+.10f} pub={vs_pub[k2]:+.10f} diff={abs(vs_calc[k1]-vs_pub[k2]):.2e}")
    # Check 6 shifts + sulfate shifts
    g210 = vs_calc["G"]
    g139 = vs_calc["G"] + vs_calc["rz"] - vs_calc["E"]
    print(f"  Zn 2.10 A shifts (-0.38, 0, +0.38): {[round(g210+s, 4) for s in (-0.38, 0.0, 0.38)]}")
    print(f"  Zn 1.39 A shifts (-0.30, 0, +0.30): {[round(g139+s, 4) for s in (-0.30, 0.0, 0.30)]}")
    print(f"  Sulfate shifts (±{ends_code[0]:.4f}, ±{ends_code[1]:.4f}): {[round(g210+o, 4) for e in ends_code for o in (e, -e)]}")

    # Check if w6 from Step 4 (not Step 0) changes anything in Step 3a!
    print("\n  --- Sensitivity check: Step 0 w6 vs Step 4 w6 in Step 3a exchange rows ---")
    dG_w6_shift = (w0["w6"]["G"] - s4_w6_fq["G"]) * EV   # -0.03156 eV (Step 0 is lower -> subtracting Step 0 gives MORE POSITIVE ΔG!)
    dE_w6_shift = (w0["w6"]["E"] - s4_w6_fq["E"]) * EV
    print(f"  Step0 w6 - Step4 w6: dE={dE_w6_shift:+.6f} eV, dG={dG_w6_shift:+.6f} eV")
    print(f"  Note: subtracting w6 in exchange means Step0 w6 shifts exchange ΔG by {-dG_w6_shift:+.6f} eV vs Step4 w6.")
    print(f"  In pair reactions (so4_w6x->so4_w5_out1, coo_w6x->coo_w5_out1) and binder differences: w6 cancels identically (0.0 eV).")

if __name__ == "__main__":
    main()
