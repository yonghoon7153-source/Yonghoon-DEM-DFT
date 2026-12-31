#!/usr/bin/env python3
"""Extra verification checks: exact +0.35A fallback detection vs parent b starts,
Na-F distances in FEC p vs b, Na-Na distances in salts, and red_orca.py code checks."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import json, os, re
import numpy as np

ROOT = f"{_REPO_ROOT}/db/inputs/sib_reduction_2026_12_30"
RED_ORCA = f"{_REPO_ROOT}/tools/sib/red_orca.py"

def read_xyz(path):
    lines = open(path, encoding="ascii").read().splitlines()
    n = int(lines[0].strip())
    atoms, coords = [], []
    for ln in lines[2:2+n]:
        p = ln.split()
        atoms.append(p[0])
        coords.append([float(p[1]), float(p[2]), float(p[3])])
    return atoms, np.array(coords, dtype=float)

doc = json.load(open(os.path.join(ROOT, "SET.json"), encoding="utf-8"))
sp_map = {s["name"]: s for s in doc["species"]}

print("=== 1. EXACT +0.35 A FALLBACK CHECK FOR ALL t STARTS (r_t - r_b) ===")
fallbacks = []
for s in doc["species"]:
    nm = s["name"]
    bs = [x for x in doc["starts"] if x["species"] == nm and x["kind"] == "b"]
    ts = [x for x in doc["starts"] if x["species"] == nm and x["kind"] == "t"]
    if not ts or not bs:
        continue
    b_lens = {}
    for bx in bs:
        _, C = read_xyz(os.path.join(ROOT, "starts", bx["id"] + ".xyz"))
        b_lens[bx["id"]] = {bk: float(np.linalg.norm(C[i] - C[j])) for bk, (i, j, _) in s["bonds"].items()}
    for tx in ts:
        bk = tx["bond"]
        i, j, r0 = s["bonds"][bk]
        _, C = read_xyz(os.path.join(ROOT, "starts", tx["id"] + ".xyz"))
        rt = float(np.linalg.norm(C[i] - C[j]))
        # Compare against all b conformers of this species
        diffs = [(bid, rt - bl[bk]) for bid, bl in b_lens.items()]
        best_bid, best_dr = min(diffs, key=lambda t: abs(t[1] - 0.35))
        # Also count how many t starts exist for this (species, bond)
        n_same_bond = sum(1 for u in ts if u["bond"] == bk)
        is_fb = (abs(best_dr - 0.35) < 0.008) and (n_same_bond == 1)
        if is_fb or n_same_bond == 1:
            print(f"  {tx['id']:18s} (n_t_for_{bk}={n_same_bond}) r_t={rt:.4f}, r0={r0:.4f}, closest_b={best_bid} (r_b={b_lens[best_bid][bk]:.4f}, r_t-r_b={best_dr:+.4f}) {'<-- +0.35A FALLBACK!' if is_fb else ''}")
            if is_fb:
                fallbacks.append(tx["id"])
print(f"Confirmed single-start +0.35A fallbacks: {len(fallbacks)} -> {fallbacks}")

print("\n=== 2. FEC METAL-F AND METAL-O DISTANCES IN p vs b vs t ===")
for nm in ("na_fec", "li_fec"):
    s = sp_map[nm]
    o, c, a, b = s["carbonyl"]
    f_idx = s["atoms"].index("F")
    print(f"  [{nm}] carbonyl=[O_carb={o}, C={c}, O1(CH2)={a}, O2(CHF)={b}], F={f_idx}")
    for x in [u for u in doc["starts"] if u["species"] == nm and u["kind"] in ("p", "b", "t")]:
        _, C = read_xyz(os.path.join(ROOT, "starts", x["id"] + ".xyz"))
        d_oc = np.linalg.norm(C[0] - C[o])
        d_o1 = np.linalg.norm(C[0] - C[a])
        d_o2 = np.linalg.norm(C[0] - C[b])
        d_f  = np.linalg.norm(C[0] - C[f_idx])
        print(f"    {x['id']:16s}: M-O_carb={d_oc:.2f}, M-O1(CH2)={d_o1:.2f}, M-O2(CHF)={d_o2:.2f}, M-F={d_f:.2f}")

print("\n=== 3. SALT Na-Na AND P-P DISTANCES ===")
for nm in ("na2_pf6", "na3_pf6_2"):
    s = sp_map[nm]
    metals = s["metal"]
    ps = [i for i, e in enumerate(s["atoms"]) if e == "P"]
    for x in [u for u in doc["starts"] if u["species"] == nm]:
        _, C = read_xyz(os.path.join(ROOT, "starts", x["id"] + ".xyz"))
        na_na = [round(float(np.linalg.norm(C[metals[i]] - C[metals[j]])), 2) for i in range(len(metals)) for j in range(i+1, len(metals))]
        p_p = [round(float(np.linalg.norm(C[ps[i]] - C[ps[j]])), 2) for i in range(len(ps)) for j in range(i+1, len(ps))]
        print(f"  {x['id']:18s}: Na-Na={na_na}, P-P={p_p}")

print("\n=== 4. CODE AUDIT OF red_orca.py FOR MISSING CHECKS ===")
src = open(RED_ORCA, encoding="utf-8").read()
for pat, desc in [
    (r"S\*\*2|S\^2|<S|s2|spin_contam", "UHF/UKS <S^2> spin-contamination check"),
    (r"\bT1\b|T1 diagnostic|DIAGNOSTIC", "DLPNO-CCSD(T) T1 diagnostic check"),
    (r"moinp|MOREAD", "Orbital restart %moinp for vf"),
    (r"24\.46|1\.89|1\s*M", "1 atm -> 1 M standard-state free-energy shift"),
    (r"m10|m65", "M06-2X eps=10/65 single points"),
    (r"UNO|QRO|ROHF", "UNO/QRO/ROHF reference for c3/x3/x4"),
]:
    hits = [(i+1, ln.strip()) for i, ln in enumerate(src.splitlines()) if re.search(pat, ln, re.I)]
    print(f"  {desc:48s}: {len(hits)} hit(s) -> {hits[:3]}")

# Check COMBO length
import sys
sys.path.insert(0, f"{_REPO_ROOT}/tools/sib")
import red_orca as R
print(f"  COMBO length = {len(R.COMBO)}: {R.COMBO}")
