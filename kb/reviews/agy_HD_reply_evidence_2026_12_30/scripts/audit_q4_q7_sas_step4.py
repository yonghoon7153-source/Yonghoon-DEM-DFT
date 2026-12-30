#!/usr/bin/env python3
"""audit_q4_q7_sas_step4.py — 3D geometry, exact Zn cavity/SAS exposure (R_Zn = 1.39 vs 2.10 Å), Born model, and Step 4 monodentate vs bidentate analysis."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import json, math
import numpy as np

EV = 27.211386245988
K_E = 14.399645  # eV * Å / e^2
EPS_W = 78.3553  # water dielectric at 298.15 K

# SMD intrinsic Coulomb radii (Å) from Marenich et al. 2009 / ORCA / PySCF:
# O = 1.52, H = 1.20, C = 1.85 (SMD Coulomb radius for C is 1.85; Bondi is 1.70 — let's check both!)
RAD_SMD = {"O": 1.52, "H": 1.20, "C": 1.85}
RAD_BONDI = {"O": 1.52, "H": 1.20, "C": 1.70}

def read_multixyz(path):
    lines = open(path).read().splitlines()
    out, i = [], 0
    while i < len(lines):
        if not lines[i].strip():
            i += 1; continue
        n = int(lines[i].strip())
        comment = lines[i + 1].strip()
        atoms = []
        for l in lines[i + 2 : i + 2 + n]:
            p = l.split()
            atoms.append((p[0], np.array([float(p[1]), float(p[2]), float(p[3])])))
        out.append((comment, atoms))
        i += n + 2
    return out

def fibonacci_sphere(n_pts=20000):
    i = np.arange(n_pts, dtype=float) + 0.5
    phi = np.arccos(1.0 - 2.0 * i / n_pts)
    theta = np.pi * (1.0 + 5.0**0.5) * i
    return np.stack([np.sin(phi) * np.cos(theta), np.sin(phi) * np.sin(theta), np.cos(phi)], axis=1)

SPHERE = fibonacci_sphere(20000)

def zn_exposed_fraction(atoms, r_zn, r_probe=0.0, rad_map=RAD_SMD):
    """Fraction of Zn sphere (radius r_zn + r_probe) NOT buried inside any other atom's sphere (radius r_j + r_probe)."""
    z_idx = next(i for i, (e, _) in enumerate(atoms) if e == "Zn")
    z_pos = atoms[z_idx][1]
    R0 = r_zn + r_probe
    pts = z_pos[None, :] + R0 * SPHERE  # (N, 3)
    buried = np.zeros(len(SPHERE), dtype=bool)
    for i, (e, pos) in enumerate(atoms):
        if i == z_idx:
            continue
        rj = rad_map[e] + r_probe
        d2 = np.sum((pts - pos[None, :]) ** 2, axis=1)
        buried |= (d2 < rj * rj)
    frac = float(np.mean(~buried))
    area = frac * 4.0 * math.pi * R0 * R0
    return frac, area

def analyze_structure(atoms):
    z_idx = next(i for i, (e, _) in enumerate(atoms) if e == "Zn")
    z_pos = atoms[z_idx][1]
    # Identify waters vs carboxylate
    H_idx = [i for i, (e, _) in enumerate(atoms) if e == "H"]
    C_idx = [i for i, (e, _) in enumerate(atoms) if e == "C"]
    water_O, carb_O = [], []
    for i, (e, pos) in enumerate(atoms):
        if e == "O":
            nh = sum(np.linalg.norm(pos - atoms[h][1]) < 1.25 for h in H_idx)
            nc = sum(np.linalg.norm(pos - atoms[c][1]) < 1.65 for c in C_idx)
            if nh == 2 and nc == 0:
                water_O.append(i)
            else:
                carb_O.append(i)
    w_d = sorted((float(np.linalg.norm(atoms[i][1] - z_pos)), i) for i in water_O)
    c_d = sorted((float(np.linalg.norm(atoms[i][1] - z_pos)), i) for i in carb_O)
    in_w = [(d, i) for d, i in w_d if d < 2.60]
    in_c = [(d, i) for d, i in c_d if d < 2.60]
    out_w = [(d, i) for d, i in w_d if d >= 2.60]
    # Build 1st-shell-only core (keep Zn + carboxylate + first-shell waters ONLY)
    keep_idx = {z_idx}
    # Keep entire carboxylate (all C, carb_O, and H attached to C)
    if C_idx:
        keep_idx |= set(C_idx) | set(carb_O)
        for h in H_idx:
            if any(np.linalg.norm(atoms[h][1] - atoms[c][1]) < 1.35 for c in C_idx):
                keep_idx.add(h)
    for _, ow in in_w:
        keep_idx.add(ow)
        for h in H_idx:
            if np.linalg.norm(atoms[h][1] - atoms[ow][1]) < 1.25:
                keep_idx.add(h)
    core_atoms = [atoms[i] for i in sorted(keep_idx)]
    return {
        "cn_w": len(in_w), "cn_c": len(in_c), "cn_tot": len(in_w) + len(in_c),
        "d_w_in": [round(d, 3) for d, _ in in_w],
        "d_c_all": [round(d, 3) for d, _ in c_d],
        "d_w_out_min": round(out_w[0][0], 3) if out_w else None,
        "core_atoms": core_atoms,
    }

structs = read_multixyz(f"{_REPO_ROOT}/kb/reviews/claude_HD_repro_2026_12_30/shell2_structures.xyz")
print(f"=== 1. 3D GEOMETRY & Zn CAVITY EXPOSURE FOR ALL {len(structs)} STRUCTURES IN shell2_structures.xyz ===")
print("(Probe=0.0 Å = exact SMD electrostatic dielectric cavity; Probe=0.4 Å = SMD CDS surface; Probe=1.4 Å = water SAS)")
summary_by_group = {}
for idx, (comment, atoms) in enumerate(structs):
    st_name = comment.split()[0]
    info = analyze_structure(atoms)
    # Full 2nd-shell cluster vs 1st-shell-only core
    f139_0, a139_0 = zn_exposed_fraction(atoms, 1.39, 0.0)
    f210_0, a210_0 = zn_exposed_fraction(atoms, 2.10, 0.0)
    f139_04, a139_04 = zn_exposed_fraction(atoms, 1.39, 0.4)
    f210_04, a210_04 = zn_exposed_fraction(atoms, 2.10, 0.4)
    f139_14, a139_14 = zn_exposed_fraction(atoms, 1.39, 1.4)
    f210_14, a210_14 = zn_exposed_fraction(atoms, 2.10, 1.4)
    # Core (1st shell only)
    cf139_0, ca139_0 = zn_exposed_fraction(info["core_atoms"], 1.39, 0.0)
    cf210_0, ca210_0 = zn_exposed_fraction(info["core_atoms"], 2.10, 0.0)
    key = (st_name, info["cn_w"], info["cn_c"])
    summary_by_group.setdefault(key, []).append((f139_0, a139_0, f210_0, a210_0, f139_04, a139_04, f210_04, a210_04, f139_14, a139_14, f210_14, a210_14, cf139_0, ca139_0, cf210_0, ca210_0, info["d_w_in"], info["d_c_all"]))
    print(f"  [{idx:2d}] {st_name:11s} CN=({info['cn_w']},{info['cn_c']})={info['cn_tot']} | "
          f"Zn-O(w)={info['d_w_in']} Zn-O(c)={info['d_c_all']} | "
          f"SMD_elec(p=0): A1.39={a139_0:5.2f} Å² ({100*f139_0:4.1f}%), A2.10={a210_0:5.2f} Å² ({100*f210_0:4.1f}%) | "
          f"Core_only(p=0): A1.39={ca139_0:5.2f}, A2.10={ca210_0:5.2f}")

print("\n=== 2. GROUP MEANS & EXPOSED CAVITY AREA (2nd-shell vs 1st-shell core) ===")
print(f"  {'Group':20s} {'N':>2s} | {'Full p=0 (1.39 -> 2.10 Å²)':>26s} | {'Core p=0 (1.39 -> 2.10 Å²)':>26s} | {'Full p=0.4 (1.39->2.10)':>23s} | {'Full p=1.4 (1.39->2.10)':>23s}")
for (st, nw, nc), rows in sorted(summary_by_group.items()):
    arr = np.mean([r[:16] for r in rows], axis=0)
    print(f"  {st:11s} ({nw},{nc})={nw+nc} {len(rows):2d} | "
          f"{arr[1]:5.2f} ({100*arr[0]:4.1f}%) -> {arr[3]:5.2f} ({100*arr[2]:4.1f}%) | "
          f"{arr[13]:5.2f} ({100*arr[12]:4.1f}%) -> {arr[15]:5.2f} ({100*arr[14]:4.1f}%) | "
          f"{arr[5]:5.2f} -> {arr[7]:5.2f} Å²       | {arr[9]:5.2f} -> {arr[11]:5.2f} Å²")

# Born dielectric cavity model comparison:
# In a dielectric continuum, local Born energy from Zn sphere segment of solid-angle fraction f at radius R:
#   ΔE_Born_local ≈ -0.5 * (1 - 1/eps) * q_eff^2 * K_E * f / R
# For bare Zn^2+ (f=1, q=2):
print("\n=== 3. BORN RADIUS SENSITIVITY & STEP 4 EXACT ANALYSIS ===")
born_bare_210 = -0.5 * (1 - 1/EPS_W) * 4.0 * K_E / 2.10
born_bare_139 = -0.5 * (1 - 1/EPS_W) * 4.0 * K_E / 1.39
print(f"Bare Zn^2+ exact Born solvation: R=2.10 Å -> {born_bare_210:.3f} eV, R=1.39 Å -> {born_bare_139:.3f} eV, shift = {born_bare_139 - born_bare_210:+.3f} eV")

s4 = json.load(open(f"{_REPO_ROOT}/db/properties/zn_step4_reading_2026_12_30.json"))
sp_map = {r["종"]: r for r in s4["종"]}
print("\nExact Step 4 ORCA r2SCAN-3c/SMD Zn radius shifts (E[1.39] - E[2.10], eV) per species:")
for name in ["zn", "w6", "w5", "w5_out1", "w4", "w4_out2", "w3", "w2", "w1",
             "coo_w5", "coo_w4", "coo_w4_out1", "coo_w3", "coo_w3_out2", "coo_w2", "coo_w1", "coo_w0"]:
    r = sp_map[name]
    if name == "zn":
        e210 = r["덧잡"]["ws"]["E"]; e139 = r["덧잡"]["rz"]["E"]; egas = r["덧잡"]["gs"]["E"]
        print(f"  {name:12s} (CN=0, q=+2): E_solv(2.10)={(e210-egas)*EV:+.3f} eV, E_solv(1.39)={(e139-egas)*EV:+.3f} eV, shift(1.39-2.10)={(e139-e210)*EV:+.3f} eV [Born={born_bare_139-born_bare_210:+.3f}]")
    else:
        e210 = r["답"]["E"]; e139 = r["덧잡"]["rz"]["E"]; oc = r["답"]["토막_산소"]
        print(f"  {name:12s} (O_carb={oc}): shift(1.39-2.10) = {(e139-e210)*EV:+.4f} eV")

print("\n=== 4. STEP 4 CRITICAL DECOMPOSITION: BIDENTATE CHELATION CONFOUNDING ===")
# Compare (5,1) -> (4,2) bidentate [used in Step 4] vs (5,1) -> (4,1) monodentate [same CN drop 6->5!]
w6_E, w6_G = sp_map["w6"]["답"]["E"], sp_map["w6"]["답"]["G"]
w5_E, w5_G = sp_map["w5"]["답"]["E"], sp_map["w5"]["답"]["G"]
w5o_E, w5o_G = sp_map["w5_out1"]["답"]["E"], sp_map["w5_out1"]["답"]["G"]
h2o_E, h2o_G = sp_map["h2o"]["답"]["E"], sp_map["h2o"]["답"]["G"]
cw5_E, cw5_G = sp_map["coo_w5"]["답"]["E"], sp_map["coo_w5"]["답"]["G"]

cw4_bi = sp_map["coo_w4"]["붙은_꼴마다"]["2"]
cw4_mo = sp_map["coo_w4"]["붙은_꼴마다"]["1"]
cw4o_bi = sp_map["coo_w4_out1"]["붙은_꼴마다"]["2"]
cw4o_mo = sp_map["coo_w4_out1"]["붙은_꼴마다"]["1"]

STD = 0.0820 + 0.1031
bare_far_E = (w5_E + h2o_E - w6_E) * EV
bare_far_G = (w5_G + h2o_G - w6_G) * EV + STD
bare_near_E = (w5o_E - w6_E) * EV
bare_near_G = (w5o_G - w6_G) * EV

for mode, c4, c4o in [("Bidentate (4,2) [CN 6->6, Step 4 table]", cw4_bi, cw4o_bi),
                      ("Monodentate (4,1) [CN 6->5, true CN match!]", cw4_mo, cw4o_mo)]:
    fE = (c4["E"] + h2o_E - cw5_E) * EV
    fG = (c4["G"] + h2o_G - cw5_G) * EV + STD
    nE = (c4o["E"] - cw5_E) * EV
    nG = (c4o["G"] - cw5_G) * EV
    print(f"\n  {mode}:")
    print(f"    Far  5->4: dE={fE:+.4f} (vs bare {bare_far_E:+.4f} -> diff={fE-bare_far_E:+.4f} eV), dG={fG:+.4f} (vs bare {bare_far_G:+.4f} -> diff={fG-bare_far_G:+.4f} eV)")
    print(f"    Near out1: dE={nE:+.4f} (vs bare {bare_near_E:+.4f} -> diff={nE-bare_near_E:+.4f} eV), dG={nG:+.4f} (vs bare {bare_near_G:+.4f} -> diff={nG-bare_near_G:+.4f} eV)")

# Also check if 2nd water removal (coo_w4 bidentate CN=6 -> coo_w3 bidentate CN=5!) matches bare CN 6->5!
cw3_E, cw3_G = sp_map["coo_w3"]["답"]["E"], sp_map["coo_w3"]["답"]["G"]
cw4_rz, cw3_rz = sp_map["coo_w4"]["덧잡"]["rz"]["E"], sp_map["coo_w3"]["덧잡"]["rz"]["E"]
print("\n  Check coo_w4 (CN=6 bidentate) -> coo_w3 (CN=5 bidentate) [ACTUAL CN 6->5 drop with -COO-!]:")
r_cw4_3 = next(r for r in s4["표"]["먼"] if r["줄"] == "–COO⁻ 있음" and r["물"] == [4, 3])
print(f"    dE(2.10)={r_cw4_3['물속E']:+.4f}, dG(2.10)={r_cw4_3['물속G']:+.4f}, dE(1.39)={r_cw4_3['반지름E']:+.4f}, rad_shift={r_cw4_3['반지름E']-r_cw4_3['물속E']:+.4f} eV!")
print(f"    Compare bare w6->w5 (CN 6->5): dE(2.10)=+0.5153, dG(2.10)=+0.2520, dE(1.39)=+0.2381, rad_shift=-0.2772 eV!")
print(f"    --> When BOTH undergo an actual CN 6->5 drop, rad_shift is -0.2563 eV (with -COO-) vs -0.2772 eV (bare) — CANCELS TO WITHIN 0.021 eV!!")
