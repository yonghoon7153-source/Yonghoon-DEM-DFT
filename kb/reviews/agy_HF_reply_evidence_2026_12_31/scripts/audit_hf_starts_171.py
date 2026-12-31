#!/usr/bin/env python3
"""Programmatic audit of all 171 start structures, SET.json, and SHA256SUMS
for Blind Review Letter HF (baseline commit 7f405becf)."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import hashlib
import json
import math
import os
from collections import Counter, defaultdict
import numpy as np

ROOT = f"{_REPO_ROOT}/db/inputs/sib_reduction_2026_12_30"
OUT_JSON = f"{_OUT_DIR}/starts_171_audit.json"

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def read_xyz(path):
    lines = open(path, encoding="ascii").read().splitlines()
    n = int(lines[0].strip())
    note = lines[1] if len(lines) > 1 else ""
    atoms, coords = [], []
    for ln in lines[2:2+n]:
        p = ln.split()
        atoms.append(p[0])
        coords.append([float(p[1]), float(p[2]), float(p[3])])
    return atoms, np.array(coords, dtype=float), note

def dihedral_deg(p0, p1, p2, p3):
    b0 = -(p1 - p0)
    b1 = p2 - p1
    b2 = p3 - p2
    b1 /= np.linalg.norm(b1)
    v = b0 - np.dot(b0, b1) * b1
    w = b2 - np.dot(b2, b1) * b1
    return math.degrees(math.atan2(np.dot(np.cross(b1, v), w), np.dot(v, w)))

def angle_deg(a, b, c):
    u, v = a - b, c - b
    cos_t = np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v))
    return math.degrees(math.acos(max(-1.0, min(1.0, cos_t))))

def cov_bonds(atoms, coords):
    R = {"H": 0.31, "C": 0.76, "O": 0.66, "F": 0.57, "P": 1.07, "Na": 1.66, "Li": 1.28}
    adj = defaultdict(list)
    n = len(atoms)
    for i in range(n):
        if atoms[i] in ("Na", "Li"):
            continue
        for j in range(i+1, n):
            if atoms[j] in ("Na", "Li"):
                continue
            d = float(np.linalg.norm(coords[i] - coords[j]))
            if d < 1.25 * (R[atoms[i]] + R[atoms[j]]):
                adj[i].append(j)
                adj[j].append(i)
    return adj

def describe_atom_env(idx, atoms, adj):
    nbrs = sorted(atoms[j] for j in adj[idx])
    return f"{atoms[idx]}{idx}({''.join(nbrs)})"

def main():
    sums_path = os.path.join(ROOT, "SHA256SUMS")
    want = {}
    for ln in open(sums_path, encoding="ascii").read().splitlines():
        if not ln.strip():
            continue
        h, rel = ln.split("  ", 1)
        want[rel] = h
    actual_files = ["SET.json"] + sorted("starts/" + f for f in os.listdir(os.path.join(ROOT, "starts")))
    missing = sorted(set(want) - set(actual_files))
    extra = sorted(set(actual_files) - set(want))
    mismatched = []
    for rel in actual_files:
        got = sha256_file(os.path.join(ROOT, rel))
        if want.get(rel) != got:
            mismatched.append((rel, want.get(rel), got))

    print("=" * 95)
    print("1. SEAL / SHA256SUMS INTEGRITY CHECK")
    print("=" * 95)
    print(f"Total entries in SHA256SUMS: {len(want)} (1 SET.json + {len(want)-1} .xyz starts)")
    print(f"Actual files on disk:        {len(actual_files)} (1 SET.json + {len(actual_files)-1} .xyz starts)")
    print(f"Missing: {len(missing)}, Extra: {len(extra)}, Checksum mismatches: {len(mismatched)}")
    print(f"SHA256SUMS file sha256:      {sha256_file(sums_path)}")

    doc = json.load(open(os.path.join(ROOT, "SET.json"), encoding="utf-8"))
    sp_map = {s["name"]: s for s in doc["species"]}
    print(f"Species count: {len(doc['species'])}, Starts in SET.json: {len(doc['starts'])}")

    print("\n" + "=" * 95)
    print("2. SPECIES INVENTORY & BOND-LABEL CHEMICAL MAPPING")
    print("=" * 95)
    species_summary = {}
    for s in doc["species"]:
        name = s["name"]
        st_list = [x for x in doc["starts"] if x["species"] == name]
        counts = Counter(x["kind"] for x in st_list)
        ref_x = next((x for x in st_list if x["kind"] in ("p", "z") and x["mult"] == 1), st_list[0])
        atoms, coords, _ = read_xyz(os.path.join(ROOT, "starts", ref_x["id"] + ".xyz"))
        adj = cov_bonds(atoms, coords)
        bond_desc = {}
        for bk, (i, j, r0) in s["bonds"].items():
            bond_desc[bk] = f"{describe_atom_env(i, atoms, adj)}--{describe_atom_env(j, atoms, adj)} (r0={r0:.4f})"
        t_bonds = Counter(x["bond"] for x in st_list if x["kind"] == "t")
        o_bonds = Counter(x["bond"] for x in st_list if x["kind"] == "o")
        print(f"\n[{name:11s}] atoms={len(s['atoms']):2d} cation={str(s['cation']):4s} core={str(s['core']):5s} cc={str(s.get('cc')):5s} | counts={dict(counts)}")
        print(f"   carbonyl={s['carbonyl']}  same={s['same']}")
        print(f"   t_bonds={dict(t_bonds)}  o_bonds={dict(o_bonds)}")
        for bk, desc in bond_desc.items():
            print(f"   bond {bk:3s}: {desc}")
        species_summary[name] = {
            "natoms": len(s["atoms"]), "cation": s["cation"], "core": s["core"], "cc": s.get("cc", False),
            "counts": dict(counts), "same": s["same"], "t_bonds": dict(t_bonds), "o_bonds": dict(o_bonds),
            "bonds": bond_desc
        }

    print("\n" + "=" * 95)
    print("3. EXHAUSTIVE 171-STRUCTURE GEOMETRY AUDIT")
    print("=" * 95)
    anomalies = []
    per_start = []
    TOUCH = {"Na": 2.6, "Li": 2.3}

    for x in doc["starts"]:
        s = sp_map[x["species"]]
        atoms, coords, note = read_xyz(os.path.join(ROOT, "starts", x["id"] + ".xyz"))
        assert atoms == s["atoms"], f"Atom order mismatch in {x['id']}"
        n = len(atoms)
        D = np.linalg.norm(coords[:, None, :] - coords[None, :, :], axis=2)
        np.fill_diagonal(D, 999.0)
        min_d = float(D.min())
        mi, mj = np.unravel_index(np.argmin(D), D.shape)
        min_pair = f"{atoms[mi]}{mi}-{atoms[mj]}{mj}={min_d:.3f}"

        clashes = []
        for i in range(n):
            for j in range(i+1, n):
                d = D[i, j]
                ei, ej = atoms[i], atoms[j]
                if ei == "H" and ej == "H" and d < 1.35:
                    clashes.append(f"H{i}-H{j}={d:.3f}")
                elif "H" in (ei, ej) and d < 0.90:
                    clashes.append(f"{ei}{i}-{ej}{j}={d:.3f}")
                elif "H" not in (ei, ej) and d < 1.10:
                    clashes.append(f"{ei}{i}-{ej}{j}={d:.3f}")
                elif (ei in ("Na", "Li") or ej in ("Na", "Li")) and "H" not in (ei, ej) and "O" not in (ei, ej) and "F" not in (ei, ej) and d < 2.0:
                    clashes.append(f"M-nonOF:{ei}{i}-{ej}{j}={d:.3f}")

        b_len, b_rat, broken = {}, {}, []
        for bk, (i, j, r0) in s["bonds"].items():
            d = float(D[i, j])
            b_len[bk] = round(d, 4)
            b_rat[bk] = round(d / r0, 4)
            if d > 1.30 * r0:
                broken.append((bk, round(d, 3), round(d/r0, 3)))

        ang_sum, co_len, dihedrals = None, None, {}
        if s.get("carbonyl"):
            o, c, a, b = s["carbonyl"]
            ang_sum = round(angle_deg(coords[o], coords[c], coords[a]) +
                            angle_deg(coords[o], coords[c], coords[b]) +
                            angle_deg(coords[a], coords[c], coords[b]), 2)
            co_len = round(float(D[o, c]), 4)
            if s["mol_name"] in ("dmc", "emc", "mfdmc", "dfdmc", "tfdmc"):
                for ek in ("e1", "e2"):
                    ox, cx, _ = s["bonds"][ek]
                    dihedrals[ek] = round(dihedral_deg(coords[o], coords[c], coords[ox], coords[cx]), 1)

        metal_info = []
        for m in s["metal"]:
            of_list = sorted((float(D[m, j]), j, atoms[j]) for j in range(n) if atoms[j] in ("O", "F"))
            c_list = sorted((float(D[m, j]), j, atoms[j]) for j in range(n) if atoms[j] == "C")
            min_of = of_list[0][0] if of_list else 999.0
            min_c = c_list[0][0] if c_list else 999.0
            touch_lim = TOUCH[atoms[m]]
            if min_of > touch_lim:
                anomalies.append((x["id"], f"Metal {atoms[m]}{m} detached: min O/F={min_of:.3f} > {touch_lim}"))
            if s.get("carbonyl"):
                o, c, a, b = s["carbonyl"]
                d_co, d_a, d_b = float(D[m, o]), float(D[m, a]), float(D[m, b])
                f_idx = [j for j in range(n) if atoms[j] == "F"]
                d_f = min((float(D[m, j]) for j in f_idx), default=99.0)
                tags = []
                if d_co < 2.65: tags.append(f"O_carb({d_co:.2f})")
                if d_a < 2.65: tags.append(f"O1({d_a:.2f})")
                if d_b < 2.65: tags.append(f"O2({d_b:.2f})")
                if d_f < 2.65: tags.append(f"F({d_f:.2f})")
                if not tags: tags.append(f"far({of_list[0][2]}{of_list[0][1]}={min_of:.2f})")
                site_tag = "+".join(tags)
            else:
                site_tag = "+".join(f"{el}{idx}({d:.2f})" for d, idx, el in of_list[:4] if d < 2.8)
            metal_info.append({
                "idx": m, "el": atoms[m], "min_OF": round(min_of, 3),
                "min_C": round(min_c, 3) if c_list else None, "site": site_tag
            })

        if x["kind"] == "p" and broken:
            anomalies.append((x["id"], f"p start has broken bond(s): {broken}"))
        if x["kind"] == "b":
            if broken:
                anomalies.append((x["id"], f"b start has broken bond(s): {broken}"))
            if ang_sum is not None and ang_sum >= 350.0:
                anomalies.append((x["id"], f"b start has flat carbonyl: ang_sum={ang_sum} >= 350"))
        if x["kind"] == "t":
            bk = x["bond"]
            i, j, r0 = s["bonds"][bk]
            dr = D[i, j] - r0
            if dr < 0.15:
                anomalies.append((x["id"], f"t start bond {bk} barely stretched: r={D[i,j]:.3f} (r0={r0:.3f}, dr={dr:.3f})"))
            if abs(dr - 0.35) < 0.025:
                anomalies.append((x["id"], f"t start bond {bk} near +0.35A fallback: r={D[i,j]:.3f} (r0={r0:.3f}, dr={dr:.3f})"))
            other_broken = [b_ for b_ in broken if b_[0] != bk]
            if other_broken:
                anomalies.append((x["id"], f"t start ({bk}) ALSO has other broken bond(s): {other_broken}"))
        if x["kind"] == "o":
            bk = x["bond"]
            if not any(b_[0] == bk for b_ in broken):
                anomalies.append((x["id"], f"o start ({bk}) bond NOT broken: r={b_len[bk]} ratio={b_rat[bk]}"))
            other_broken = [b_ for b_ in broken if b_[0] != bk]
            if other_broken:
                anomalies.append((x["id"], f"o start ({bk}) has secondary broken bond(s): {other_broken}"))
        if clashes:
            anomalies.append((x["id"], f"Steric/close contact: {clashes}"))

        per_start.append({
            "id": x["id"], "species": x["species"], "kind": x["kind"], "bond": x["bond"],
            "q": x["q"], "mult": x["mult"], "min_pair": min_pair, "ang_sum": ang_sum,
            "co_len": co_len, "dihedrals": dihedrals, "b_len": b_len, "b_rat": b_rat,
            "broken": broken, "metal": metal_info
        })

    for s in doc["species"]:
        nm = s["name"]
        rows = [r for r in per_start if r["species"] == nm]
        print(f"\n--- {nm} ({len(rows)} starts) ---")
        for r in rows:
            m_str = " | ".join(f"{m['el']}{m['idx']}:{m['site']}" for m in r["metal"]) if r["metal"] else "bare"
            dih_str = f" dih={r['dihedrals']}" if r["dihedrals"] else ""
            if r["kind"] in ("t", "o"):
                bk = r["bond"]
                r0 = s["bonds"][bk][2]
                dr = r["b_len"][bk] - r0
                b_str = f"target {bk}={r['b_len'][bk]:.3f} (r0={r0:.3f}, dr={dr:+.3f}, rat={r['b_rat'][bk]:.2f})"
            else:
                b_str = " ".join(f"{k}={v:.2f}" for k, v in r["b_len"].items())
            ang_s = f"ang={r['ang_sum']:6.1f} CO={r['co_len']:.3f}" if r["ang_sum"] is not None else "no-CO"
            brk_s = f" BROKEN={r['broken']}" if r["broken"] else ""
            print(f"  {r['id']:22s} q={r['q']:+d} m={r['mult']} | {ang_s} | {m_str:42s} | {b_str}{dih_str}{brk_s}")

    print("\n" + "=" * 95)
    print(f"4. ALL FLAGGED ANOMALIES ({len(anomalies)} total)")
    print("=" * 95)
    for sid, msg in anomalies:
        print(f"  [!] {sid:24s}: {msg}")

    print("\n" + "=" * 95)
    print("5. COVERAGE MATRIX: BONDS vs t/o STARTS PER SPECIES")
    print("=" * 95)
    for s in doc["species"]:
        nm = s["name"]
        rows = [r for r in per_start if r["species"] == nm]
        expected_bonds = [k for k in s["bonds"] if k not in s["same"]]
        t_cnt = Counter(r["bond"] for r in rows if r["kind"] == "t")
        o_cnt = Counter(r["bond"] for r in rows if r["kind"] == "o")
        t_miss = [k for k in expected_bonds if t_cnt[k] == 0]
        o_miss = [k for k in expected_bonds if o_cnt[k] == 0]
        print(f"  {nm:11s} | expected_cut={expected_bonds} | t={dict(t_cnt)} (miss={t_miss}) | o={dict(o_cnt)} (miss={o_miss})")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({
            "seal_check": {
                "want": len(want), "actual": len(actual_files),
                "missing": missing, "extra": extra, "mismatched": mismatched,
                "sha256sums_sha256": sha256_file(sums_path)
            },
            "species_summary": species_summary,
            "anomalies": anomalies,
            "per_start": per_start
        }, f, ensure_ascii=False, indent=2)
    print(f"\nSaved full JSON audit to {OUT_JSON}")

if __name__ == "__main__":
    main()
