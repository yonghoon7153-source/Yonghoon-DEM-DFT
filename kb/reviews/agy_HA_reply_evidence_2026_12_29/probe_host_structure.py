#!/usr/bin/env python3
import os
"""
Independent structural, crystallographic, electrostatic (Ewald), geometric,
S/Cl-disorder, and hydrostatic-pressure audit of comp1_V0_k444.xyz.
"""
import json
import math
import itertools
from collections import Counter
import numpy as np
from scipy.spatial import Delaunay
from scipy.special import erfc

XYZ_PATH = os.path.join(os.environ.get("HA_REPO_DIR", "."), "db/structures/comp1_V0_k444.xyz")
OUT_JSON = os.path.join(os.environ.get("HA_OUT_DIR", "."), "probe_host_structure_results.json")


def load_xyz(path):
    with open(path) as f:
        lines = [l.strip() for l in f if l.strip()]
    nat = int(lines[0])
    header = lines[1]
    s = header.split('Lattice="')[1].split('"')[0]
    lat = np.array([float(x) for x in s.split()]).reshape(3, 3)
    species = []
    pos = []
    for l in lines[2:2 + nat]:
        parts = l.split()
        species.append(parts[0])
        pos.append([float(parts[1]), float(parts[2]), float(parts[3])])
    return lat, species, np.array(pos, dtype=float), header


def mic_vec(r1, r2, a):
    d = r2 - r1
    d -= a * np.round(d / a)
    return d


def mic_dist(r1, r2, a):
    return float(np.linalg.norm(mic_vec(r1, r2, a)))


def ewald_energy_cubic(frac_coords, charges, a, alpha=None, r_cut=None, k_max=6):
    """Exact 3D periodic Ewald electrostatic energy (in eV) for cubic cell of side a."""
    KE = 14.39964547842567
    N = len(charges)
    q = np.asarray(charges, dtype=float)
    assert abs(np.sum(q)) < 1e-10, f"Non-neutral system: sum(q)={np.sum(q)}"
    pos = (frac_coords % 1.0) * a
    V = a ** 3
    if alpha is None:
        alpha = 2.8 / a
    if r_cut is None:
        r_cut = 4.5 / alpha
    n_img = int(math.ceil(r_cut / a)) + 1
    e_real = 0.0
    shifts = np.array(list(itertools.product(range(-n_img, n_img + 1), repeat=3)), dtype=float) * a
    for i in range(N):
        for j in range(i, N):
            dr0 = pos[j] - pos[i]
            vecs = dr0[None, :] + shifts
            dists = np.linalg.norm(vecs, axis=1)
            mask = (dists > 1e-12) & (dists <= r_cut)
            if not np.any(mask):
                continue
            r = dists[mask]
            val = float(np.sum(erfc(alpha * r) / r))
            if i == j:
                e_real += 0.5 * q[i] * q[j] * val
            else:
                e_real += q[i] * q[j] * val
    e_recip = 0.0
    two_pi_a = 2.0 * math.pi / a
    for nx in range(-k_max, k_max + 1):
        for ny in range(-k_max, k_max + 1):
            for nz in range(-k_max, k_max + 1):
                if nx == 0 and ny == 0 and nz == 0:
                    continue
                k2 = (nx * nx + ny * ny + nz * nz) * (two_pi_a ** 2)
                if k2 > (k_max * two_pi_a) ** 2 + 1e-9:
                    continue
                kvec = np.array([nx, ny, nz], dtype=float) * two_pi_a
                phases = pos @ kvec
                sk_re = float(np.sum(q * np.cos(phases)))
                sk_im = float(np.sum(q * np.sin(phases)))
                sk2 = sk_re * sk_re + sk_im * sk_im
                e_recip += (math.exp(-k2 / (4.0 * alpha * alpha)) / k2) * sk2
    e_recip *= (2.0 * math.pi / V)
    e_self = -(alpha / math.sqrt(math.pi)) * float(np.sum(q * q))
    return KE * (e_real + e_recip + e_self)


def ewald_matrix_cubic(frac_fw, q_fw, frac_cand, a_val, alpha=None, r_cut=None, k_max=6):
    """Exact Ewald decomposition for candidate unit-charge sites on a fixed framework."""
    KE = 14.39964547842567
    V = a_val ** 3
    if alpha is None:
        alpha = 2.8 / a_val
    if r_cut is None:
        r_cut = 4.5 / alpha
    n_img = int(math.ceil(r_cut / a_val)) + 1
    shifts = np.array(list(itertools.product(range(-n_img, n_img + 1), repeat=3)), dtype=float) * a_val
    two_pi_a = 2.0 * math.pi / a_val
    kvecs = []
    kweights = []
    for nx in range(-k_max, k_max + 1):
        for ny in range(-k_max, k_max + 1):
            for nz in range(-k_max, k_max + 1):
                if nx == 0 and ny == 0 and nz == 0:
                    continue
                k2 = (nx * nx + ny * ny + nz * nz) * (two_pi_a ** 2)
                if k2 > (k_max * two_pi_a) ** 2 + 1e-9:
                    continue
                kvecs.append([nx * two_pi_a, ny * two_pi_a, nz * two_pi_a])
                kweights.append((2.0 * math.pi / V) * math.exp(-k2 / (4.0 * alpha * alpha)) / k2)
    kvecs = np.array(kvecs)
    kweights = np.array(kweights)

    pos_fw = (frac_fw % 1.0) * a_val
    pos_c = (frac_cand % 1.0) * a_val

    def pair_G(p1, p2, same=False):
        dr = p2 - p1
        vecs = dr[None, :] + shifts
        dists = np.linalg.norm(vecs, axis=1)
        mask = (dists > 1e-12) & (dists <= r_cut)
        g_r = float(np.sum(erfc(alpha * dists[mask]) / dists[mask])) if np.any(mask) else 0.0
        if same:
            return KE * (0.5 * g_r + float(np.sum(kweights)) - alpha / math.sqrt(math.pi))
        else:
            g_k = float(np.sum(kweights * (2.0 * np.cos(kvecs @ dr))))
            return KE * (g_r + g_k)

    M = len(pos_c)
    Nfw = len(pos_fw)
    E_fw = 0.0
    for i in range(Nfw):
        E_fw += q_fw[i] ** 2 * pair_G(pos_fw[i], pos_fw[i], same=True)
        for j in range(i + 1, Nfw):
            E_fw += q_fw[i] * q_fw[j] * pair_G(pos_fw[i], pos_fw[j], same=False)
    h = np.zeros(M)
    J = np.zeros((M, M))
    g_self = pair_G(np.zeros(3), np.zeros(3), same=True)
    for i in range(M):
        hi = g_self
        for a_idx in range(Nfw):
            hi += q_fw[a_idx] * pair_G(pos_c[i], pos_fw[a_idx], same=False)
        h[i] = hi
        for j in range(i + 1, M):
            val = pair_G(pos_c[i], pos_c[j], same=False)
            J[i, j] = val
            J[j, i] = val
    return E_fw, h, J


def get_anion_tetrahedra(frac_anions, sp_anions, a_val):
    pts = []
    meta = []
    for ix, iy, iz in itertools.product([-1, 0, 1], repeat=3):
        sh = np.array([ix, iy, iz], dtype=float)
        for idx_a, (fa, sa) in enumerate(zip(frac_anions, sp_anions)):
            pts.append((fa + sh) * a_val)
            meta.append((idx_a, sa))
    pts = np.array(pts)
    tri = Delaunay(pts)
    tets = []
    seen_centers = []
    for simp in tri.simplices:
        verts = pts[simp]
        c_cart = np.mean(verts, axis=0)
        c_frac = c_cart / a_val
        if not (np.all(c_frac >= -1e-6) and np.all(c_frac < 1.0 - 1e-6)):
            continue
        c_frac = c_frac % 1.0
        dup = False
        for sc in seen_centers:
            df = c_frac - sc
            df -= np.round(df)
            if np.linalg.norm(df) * a_val < 0.2:
                dup = True
                break
        if dup:
            continue
        A = 2.0 * (verts[1:] - verts[0])
        b = np.sum(verts[1:] ** 2, axis=1) - np.sum(verts[0] ** 2)
        try:
            cc = np.linalg.solve(A, b)
        except np.linalg.LinAlgError:
            cc = c_cart
        r_circ = float(np.linalg.norm(cc - verts[0]))
        kinds = tuple(sorted(meta[v][1] for v in simp))
        vol = abs(np.linalg.det(verts[1:] - verts[0])) / 6.0
        if vol < 0.5:
            continue
        seen_centers.append(c_frac)
        tets.append({
            "centroid_frac": c_frac,
            "circum_frac": (cc / a_val) % 1.0,
            "r_circ": r_circ,
            "vol": vol,
            "kinds": kinds,
            "verts_meta": [meta[v] for v in simp],
        })
    return tets


def main():
    lat, species, pos, _ = load_xyz(XYZ_PATH)
    a = lat[0, 0]
    V = abs(np.linalg.det(lat))
    is_cubic = np.allclose(lat, np.diag([a, a, a]), atol=1e-10)
    counts = {el: species.count(el) for el in sorted(set(species))}
    print("=== 1. BASIC LATTICE & STOICHIOMETRY ===")
    print(f"Cubic: {is_cubic}, a = {a:.12f} A, V = {V:.6f} A^3 (V/f.u. = {V/4:.4f} A^3)")
    print(f"Stoichiometry: {counts} (total {len(species)} atoms)")

    idx_P = [i for i, s in enumerate(species) if s == "P"]
    idx_S = [i for i, s in enumerate(species) if s == "S"]
    idx_Cl = [i for i, s in enumerate(species) if s == "Cl"]
    idx_Li = [i for i, s in enumerate(species) if s == "Li"]

    ps_bonds = []
    tet_S = set()
    ps_per_P = {}
    sps_angles = []
    for p in idx_P:
        nbrs = []
        for s in idx_S:
            d = mic_dist(pos[p], pos[s], a)
            if d < 2.6:
                nbrs.append((s, d, mic_vec(pos[p], pos[s], a)))
                tet_S.add(s)
                ps_bonds.append(d)
        ps_per_P[p] = [(s, d) for s, d, _ in nbrs]
        for (s1, d1, v1), (s2, d2, v2) in itertools.combinations(nbrs, 2):
            cos_th = np.clip(np.dot(v1, v2) / (d1 * d2), -1.0, 1.0)
            sps_angles.append(math.degrees(math.acos(cos_th)))
    free_S = sorted(set(idx_S) - tet_S)
    tet_S = sorted(tet_S)
    print(f"P count: {len(idx_P)}, tet S: {len(tet_S)}, free S: {len(free_S)}, Cl: {len(idx_Cl)}, Li: {len(idx_Li)}")
    print(f"P-S bonds (all {len(ps_bonds)}): min={min(ps_bonds):.5f}, max={max(ps_bonds):.5f}, mean={np.mean(ps_bonds):.5f}, std={np.std(ps_bonds):.5f} A")
    print(f"Unique P-S lengths (4dp): {sorted(set(round(x, 4) for x in ps_bonds))}")
    print(f"S-P-S angles: min={min(sps_angles):.3f}, max={max(sps_angles):.3f}, mean={np.mean(sps_angles):.3f} deg")

    origin_cl = pos[idx_Cl[0]].copy()
    frac_cl0 = ((pos - origin_cl) / a) % 1.0

    def wrap_disp(f):
        return np.where(f > 0.995, f - 1.0, f)

    print("\n=== 2. FRACTIONAL COORDINATES (ORIGIN = Cl[0] AT 4a (0,0,0)) ===")
    fcc_shifts = np.array([
        [0.0, 0.0, 0.0],
        [0.5, 0.5, 0.0],
        [0.5, 0.0, 0.5],
        [0.0, 0.5, 0.5],
    ])
    max_fcc_dev_A = 0.0
    fcc_groups = []
    used = set()
    for i in range(len(species)):
        if i in used:
            continue
        grp = [i]
        used.add(i)
        for sh in fcc_shifts[1:]:
            target = (frac_cl0[i] + sh) % 1.0
            best_j, best_d = None, 1e9
            for j in range(len(species)):
                if j in used or species[j] != species[i]:
                    continue
                df = frac_cl0[j] - target
                df -= np.round(df)
                dA = float(np.linalg.norm(df) * a)
                if dA < best_d:
                    best_d, best_j = dA, j
            if best_d < 0.05:
                grp.append(best_j)
                used.add(best_j)
                max_fcc_dev_A = max(max_fcc_dev_A, best_d)
        fcc_groups.append((species[i], grp, frac_cl0[i]))

    print(f"Number of FCC-equivalent 4-atom orbits: {len(fcc_groups)} (13 = EXACT F-centered 1x1x1 primitive cell periodicity!)")
    print(f"Max deviation from EXACT FCC translation symmetry across ALL 52 atoms: {max_fcc_dev_A:.6f} A")
    for sp, grp, f0 in fcc_groups:
        tag = sp
        if grp[0] in tet_S:
            tag = "S_tet"
        elif grp[0] in free_S:
            tag = "S_free"
        w = wrap_disp(f0)
        print(f"  {tag:6s} (n={len(grp)}): frac(Cl0=0) = ({w[0]:+.5f}, {w[1]:+.5f}, {w[2]:+.5f})")

    p0_frac = frac_cl0[idx_P[0]]
    shift_to_P4b = np.array([0.5, 0.5, 0.5]) - p0_frac
    frac_P4b = (frac_cl0 + shift_to_P4b) % 1.0
    print("\n=== 2b. POLAR SHIFT / F-43m WYCKOFF DEVIATION (ORIGIN = P[0] AT 4b (0.5,0.5,0.5)) ===")
    for s, d in ps_per_P[idx_P[0]]:
        df = frac_P4b[s] - np.array([0.5, 0.5, 0.5])
        df -= np.round(df)
        print(f"  P[0]-S_tet[{s:2d}]: d={d:.5f} A, dfrac=({df[0]:+.5f}, {df[1]:+.5f}, {df[2]:+.5f})")
    for label, pt in [("4a (0,0,0)", np.array([0.0, 0.0, 0.0])),
                      ("4b (0.5,0.5,0.5)", np.array([0.5, 0.5, 0.5])),
                      ("4c (0.25,0.25,0.25)", np.array([0.25, 0.25, 0.25])),
                      ("4d (0.75,0.75,0.75)", np.array([0.75, 0.75, 0.75]))]:
        d_stet = min(np.linalg.norm(((frac_P4b[s] - pt + 0.5) % 1.0 - 0.5) * a) for s in tet_S)
        d_cl = min(np.linalg.norm(((frac_P4b[c] - pt + 0.5) % 1.0 - 0.5) * a) for c in idx_Cl)
        d_sf = min(np.linalg.norm(((frac_P4b[s] - pt + 0.5) % 1.0 - 0.5) * a) for s in free_S)
        d_p = min(np.linalg.norm(((frac_P4b[p] - pt + 0.5) % 1.0 - 0.5) * a) for p in idx_P)
        print(f"  Ideal {label:20s}: min d(S_tet)={d_stet:.3f}, d(Cl)={d_cl:.3f}, d(S_free)={d_sf:.3f}, d(P)={d_p:.3f} A")

    cl_near_4a = min(idx_Cl, key=lambda c: np.linalg.norm(((frac_P4b[c] + 0.5) % 1.0 - 0.5) * a))
    sf_near_4c = min(free_S, key=lambda s: np.linalg.norm(((frac_P4b[s] - 0.25 + 0.5) % 1.0 - 0.5) * a))
    sf_near_4d = min(free_S, key=lambda s: np.linalg.norm(((frac_P4b[s] - 0.75 + 0.5) % 1.0 - 0.5) * a))
    df_cl_4a = ((frac_P4b[cl_near_4a] + 0.5) % 1.0 - 0.5)
    df_sf_4c = ((frac_P4b[sf_near_4c] - 0.25 + 0.5) % 1.0 - 0.5)
    df_sf_4d = ((frac_P4b[sf_near_4d] - 0.75 + 0.5) % 1.0 - 0.5)
    print(f"  Cl near 4a (0,0,0): dfrac={df_cl_4a.round(5)} -> shift = {(df_cl_4a*a).round(4)} A (|dr|={np.linalg.norm(df_cl_4a*a):.4f} A)")
    print(f"  S_free near 4c (1/4,1/4,1/4): dfrac={df_sf_4c.round(5)} -> shift = {(df_sf_4c*a).round(4)} A (|dr|={np.linalg.norm(df_sf_4c*a):.4f} A)")
    print(f"  S_free near 4d (3/4,3/4,3/4): dfrac={df_sf_4d.round(5)} -> shift = {(df_sf_4d*a).round(4)} A (|dr|={np.linalg.norm(df_sf_4d*a):.4f} A)")

    if np.linalg.norm(df_sf_4c) < np.linalg.norm(df_sf_4d):
        sfree_wyck = "4c (1/4,1/4,1/4)"
        sfree_base = np.array([0.25, 0.25, 0.25])
        df_sf = df_sf_4c
    else:
        sfree_wyck = "4d (3/4,3/4,3/4)"
        sfree_base = np.array([0.75, 0.75, 0.75])
        df_sf = df_sf_4d

    print("\n=== 3. DETAILED AUDIT OF ALL 24 Li (6 FCC ORBITS) ===")
    li_orbits = [g for g in fcc_groups if g[0] == "Li"]
    li_info = []
    for k, (_, grp, _) in enumerate(li_orbits):
        i = grp[0]
        f_p4b = frac_P4b[i]
        d_sf_list = sorted((mic_dist(pos[i], pos[s], a), s, mic_vec(pos[s], pos[i], a)) for s in free_S)
        d_cl_list = sorted((mic_dist(pos[i], pos[c], a), c, mic_vec(pos[c], pos[i], a)) for c in idx_Cl)
        d_st_list = sorted((mic_dist(pos[i], pos[s], a), s) for s in tet_S)
        d_li_list = sorted((mic_dist(pos[i], pos[j], a), j) for j in idx_Li if j != i)
        v_from_sf = d_sf_list[0][2]
        v_from_cl = d_cl_list[0][2]
        print(f"  Li_orbit[{k}] (idx {grp}):")
        print(f"    frac(P4b)     = ({f_p4b[0]:.4f}, {f_p4b[1]:.4f}, {f_p4b[2]:.4f})")
        print(f"    nearest S_free: d={d_sf_list[0][0]:.4f} A (vec from S_free: {v_from_sf.round(3)}), 2nd={d_sf_list[1][0]:.4f} A")
        print(f"    nearest Cl    : d={d_cl_list[0][0]:.4f} A (vec from Cl    : {v_from_cl.round(3)}), 2nd={d_cl_list[1][0]:.4f} A")
        print(f"    nearest S_tet : {[round(x[0],3) for x in d_st_list[:4]]}")
        print(f"    nearest Li (6): {[round(x[0],3) for x in d_li_list[:6]]}, 7th={d_li_list[6][0]:.3f}")
        li_info.append({
            "orbit": k, "indices": grp, "frac_P4b": [round(x, 5) for x in f_p4b.tolist()],
            "d_Sfree": round(d_sf_list[0][0], 4), "d_Cl": round(d_cl_list[0][0], 4),
            "d_Stet_4": [round(x[0], 4) for x in d_st_list[:4]],
            "d_Li_7": [round(x[0], 4) for x in d_li_list[:7]],
            "vec_from_Sfree": [round(x, 4) for x in v_from_sf.tolist()],
            "vec_from_Cl": [round(x, 4) for x in v_from_cl.tolist()],
        })

    print("\n  Coordination around each free anion:")
    for s in free_S:
        ds = sorted(mic_dist(pos[s], pos[l], a) for l in idx_Li)
        print(f"    S_free[{s:2d}]: n(Li < 2.8A)={sum(d<2.8 for d in ds)}, n(Li < 3.0A)={sum(d<3.0 for d in ds)}, closest 8 Li = {[round(d,3) for d in ds[:8]]}")
    for c in idx_Cl:
        ds = sorted(mic_dist(pos[c], pos[l], a) for l in idx_Li)
        print(f"    Cl    [{c:2d}]: n(Li < 2.8A)={sum(d<2.8 for d in ds)}, n(Li < 3.0A)={sum(d<3.0 for d in ds)}, closest 8 Li = {[round(d,3) for d in ds[:8]]}")

    all_lili = sorted((mic_dist(pos[i], pos[j], a), i, j) for i, j in itertools.combinations(idx_Li, 2))
    print(f"\n  Global Li-Li pair distances: min={all_lili[0][0]:.4f} A, #pairs < 2.5A = {sum(d<2.5 for d,_,_ in all_lili)}, < 3.0A = {sum(d<3.0 for d,_,_ in all_lili)}")
    print(f"  Shortest 12 Li-Li pairs: {[(round(d,4), i, j) for d,i,j in all_lili[:12]]}")

    print("\n=== 3b. EXACT SYMMETRY & POLARIZATION OF comp1_V0_k444.xyz ===")
    rot_mats = []
    for perm in itertools.permutations([0, 1, 2]):
        for signs in itertools.product([-1, 1], repeat=3):
            M = np.zeros((3, 3))
            for r in range(3):
                M[r, perm[r]] = signs[r]
            rot_mats.append(M)
    frac_P0 = (frac_cl0 - frac_cl0[idx_P[0]]) % 1.0
    valid_ops = []
    for M in rot_mats:
        rot_f = (frac_P0 @ M.T) % 1.0
        max_err = 0.0
        ok = True
        for i in range(len(species)):
            best = 1e9
            for j in range(len(species)):
                if species[j] != species[i]:
                    continue
                df = frac_P0[j] - rot_f[i]
                df -= np.round(df)
                d = float(np.linalg.norm(df) * a)
                if d < best:
                    best = d
            if best > 0.05:
                ok = False
                break
            max_err = max(max_err, best)
        if ok:
            valid_ops.append((M, max_err))
    print(f"Point group order fixing P[0] (within 0.05 A): {len(valid_ops)} (ideal F-43m has 24 = Td)")
    for M, err in valid_ops:
        print(f"  det={int(round(np.linalg.det(M))):+d}, trace={int(round(np.trace(M))):+d}, M={M.astype(int).tolist()}, max_err={err:.5f} A")

    stet_cm = np.mean([((frac_P4b[s] - np.array([0.5, 0.5, 0.5]) + 0.5) % 1.0 - 0.5) * a for s, _ in ps_per_P[idx_P[0]]], axis=0)
    print(f"  PS4 S_tet centroid - P[0]: {stet_cm.round(4)} A")
    print(f"  Cl - ideal 4a            : {(df_cl_4a * a).round(4)} A")
    print(f"  S_free Wyckoff = {sfree_wyck}, S_free - ideal: {(df_sf * a).round(4)} A")

    sf0 = free_S[0]
    li_vecs_sf0 = []
    for k, (_, grp, _) in enumerate(li_orbits):
        best = min((mic_dist(pos[sf0], pos[j], a), mic_vec(pos[sf0], pos[j], a), j) for j in grp)
        li_vecs_sf0.append(best)
    li_vecs_sf0.sort(key=lambda x: x[0])
    print(f"  6 Li atoms closest to S_free[{sf0}] (vectors from S_free in A):")
    v_sum = np.zeros(3)
    for d, v, j in li_vecs_sf0:
        print(f"    Li[{j:2d}]: d={d:.4f} A, vec=({v[0]:+.4f}, {v[1]:+.4f}, {v[2]:+.4f})")
        v_sum += v
    print(f"    Sum of 6 Li vectors from S_free[{sf0}] = ({v_sum[0]:+.4f}, {v_sum[1]:+.4f}, {v_sum[2]:+.4f}) A")

    print("\n=== 4. IDEAL 48h & 24g SITES AND EWALD ENERGY DIAGNOSIS ===")
    stet_signs = []
    x_stet_vals = []
    for s, _ in ps_per_P[idx_P[0]]:
        df = ((frac_P4b[s] - np.array([0.5, 0.5, 0.5]) + 0.5) % 1.0 - 0.5)
        stet_signs.append(tuple(int(np.sign(v)) for v in df))
        x_stet_vals.extend(np.abs(df))
    x_stet_mean = float(np.mean(x_stet_vals))
    print(f"  PS4 S_tet tetrahedral sign pattern: {stet_signs}, |df|_mean = {x_stet_mean:.5f}")

    ideal_anion_frac = []
    ideal_anion_sp = []
    for sh in fcc_shifts:
        ideal_anion_frac.append(sh % 1.0)
        ideal_anion_sp.append("Cl")
    for sh in fcc_shifts:
        ideal_anion_frac.append((sfree_base + sh) % 1.0)
        ideal_anion_sp.append("S_free")
    for sh in fcc_shifts:
        p_pos = (np.array([0.5, 0.5, 0.5]) + sh) % 1.0
        for sgn in stet_signs:
            ideal_anion_frac.append((p_pos + x_stet_mean * np.array(sgn)) % 1.0)
            ideal_anion_sp.append("S_tet")
    ideal_anion_frac = np.array(ideal_anion_frac)
    ideal_tets = get_anion_tetrahedra(ideal_anion_frac, ideal_anion_sp, a)
    print(f"  Ideal F-43m Delaunay anion tetrahedra count = {len(ideal_tets)} (Morgan Table 1 = 136)")
    print(f"    Breakdown: {dict(Counter(t['kinds'] for t in ideal_tets))}")

    actual_anion_idx = idx_Cl + free_S + tet_S
    actual_anion_frac = frac_P4b[actual_anion_idx]
    actual_anion_sp = ["Cl"] * len(idx_Cl) + ["S_free"] * len(free_S) + ["S_tet"] * len(tet_S)
    actual_tets = get_anion_tetrahedra(actual_anion_frac, actual_anion_sp, a)
    print(f"  Actual comp1_V0_k444 Delaunay anion tetrahedra count = {len(actual_tets)}")
    print(f"    Breakdown: {dict(Counter(t['kinds'] for t in actual_tets))}")

    ideal_P_frac = np.array([(np.array([0.5, 0.5, 0.5]) + sh) % 1.0 for sh in fcc_shifts])
    ideal_Cl_frac = fcc_shifts % 1.0
    ideal_Sf_frac = np.array([(sfree_base + sh) % 1.0 for sh in fcc_shifts])

    # Classify each tetrahedron into exact Morgan 2021 types (T0..T5) using species + d(P)!
    def classify_morgan(tets, p_fracs):
        out = {}
        for t in tets:
            c = t["centroid_frac"]
            d_p = min(float(np.linalg.norm(((c - p + 0.5) % 1.0 - 0.5) * a)) for p in p_fracs)
            k = t["kinds"]
            if k == ("S_tet", "S_tet", "S_tet", "S_tet"):
                mtype = "T0_PS4(4b)" if d_p < 1.0 else "T3_void(4d)"
            elif k == ("S_free", "S_tet", "S_tet", "S_tet"):
                mtype = "T1_face(16e)"
            elif k == ("Cl", "S_tet", "S_tet", "S_tet"):
                mtype = "T4_Cl(16e)"
            elif k == ("Cl", "S_free", "S_tet", "S_tet"):
                mtype = "T2_edge(48h)" if d_p < 3.1 else "T5_cage(48h)"
            else:
                mtype = f"OTHER_{k}"
            t["morgan"] = mtype
            t["d_P"] = d_p
            out.setdefault(mtype, []).append(t)
        return out

    ideal_morgan = classify_morgan(ideal_tets, ideal_P_frac)
    actual_morgan = classify_morgan(actual_tets, frac_P4b[idx_P])
    print("  Ideal F-43m Morgan 2021 tetrahedral hole types (exact 136 = 4+4+16+16+48+48):")
    for mtype, tlist in sorted(ideal_morgan.items()):
        t0 = tlist[0]
        c = t0["centroid_frac"]
        d_p = t0["d_P"]
        d_cl = min(float(np.linalg.norm(((c - p + 0.5) % 1.0 - 0.5) * a)) for p in ideal_Cl_frac)
        d_sf = min(float(np.linalg.norm(((c - p + 0.5) % 1.0 - 0.5) * a)) for p in ideal_Sf_frac)
        d_self = min(float(np.linalg.norm(((tlist[0]["centroid_frac"] - tlist[j]["centroid_frac"] + 0.5) % 1.0 - 0.5) * a)) for j in range(1, len(tlist)))
        print(f"    {mtype:15s}: n={len(tlist):2d}, d(P)={d_p:.3f}, d(Cl)={d_cl:.3f}, d(S_free)={d_sf:.3f}, min_d_self={d_self:.3f}, r_circ={t0['r_circ']:.3f} A")
    print(f"  Actual comp1 Morgan counts: { {k: len(v) for k, v in sorted(actual_morgan.items())} }")

    print("\n  Mapping the 24 Li in comp1_V0_k444 to exact Morgan 2021 tetrahedral holes:")
    for k, (_, grp, _) in enumerate(li_orbits):
        i = grp[0]
        f = frac_P4b[i]
        dists_t = sorted((float(np.linalg.norm(((f - t["centroid_frac"] + 0.5) % 1.0 - 0.5) * a)), idx_t, t["morgan"]) for idx_t, t in enumerate(ideal_tets))
        dists_a = sorted((float(np.linalg.norm(((f - t["centroid_frac"] + 0.5) % 1.0 - 0.5) * a)), idx_t, t["morgan"]) for idx_t, t in enumerate(actual_tets))
        print(f"    Li_orbit[{k}]: nearest ideal = {dists_t[0][2]} (d={dists_t[0][0]:.3f} A; 2nd={dists_t[1][2]} d={dists_t[1][0]:.3f} A) | actual = {dists_a[0][2]} (d={dists_a[0][0]:.3f} A)")

    t5_list = ideal_morgan["T5_cage(48h)"]
    t2_list = ideal_morgan["T2_edge(48h)"]
    t5_fracs = np.array([t["centroid_frac"] for t in t5_list])
    t2_fracs = np.array([t["centroid_frac"] for t in t2_list])

    # Pair T5 into 24 doublets (24g midpoints)
    t5_pairs = []
    used_t5 = set()
    for i in range(len(t5_fracs)):
        if i in used_t5:
            continue
        best_j, best_d = None, 1e9
        for j in range(len(t5_fracs)):
            if j == i or j in used_t5:
                continue
            df = t5_fracs[j] - t5_fracs[i]
            df -= np.round(df)
            d = float(np.linalg.norm(df) * a)
            if d < best_d:
                best_d, best_j = d, j
        used_t5.add(i)
        used_t5.add(best_j)
        df = t5_fracs[best_j] - t5_fracs[i]
        df -= np.round(df)
        mid = (t5_fracs[i] + 0.5 * df) % 1.0
        t5_pairs.append((i, best_j, best_d, mid))
    g24_fracs = np.array([p[3] for p in t5_pairs])
    d24_sf = [min(np.linalg.norm(((g - p + 0.5) % 1.0 - 0.5) * a) for p in ideal_Sf_frac) for g in g24_fracs]
    d24_cl = [min(np.linalg.norm(((g - p + 0.5) % 1.0 - 0.5) * a) for p in ideal_Cl_frac) for g in g24_fracs]
    print(f"\n  Type-5 (48h) sites: {len(t5_fracs)} -> {len(t5_pairs)} doublets (24g), doublet sep = {t5_pairs[0][2]:.4f} A")
    print(f"    24g distances: d(S_free) = {min(d24_sf):.4f}..{max(d24_sf):.4f} A, d(Cl) = {min(d24_cl):.4f}..{max(d24_cl):.4f} A")

    # Ewald diagnosis
    print("\n=== 4b. EXACT PERIODIC EWALD ELECTROSTATIC ENERGY DIAGNOSIS ===")
    q_map = {"Li": 1.0, "P": 5.0, "S": -2.0, "Cl": -1.0}
    charges_actual = np.array([q_map[s] for s in species])
    e_ewald_actual = ewald_energy_cubic(frac_P4b, charges_actual, a)

    ideal_fw_frac = np.vstack([ideal_P_frac, ideal_anion_frac])
    ideal_fw_q = np.array([5.0] * 4 + [-1.0] * 4 + [-2.0] * 4 + [-2.0] * 16)
    e_ewald_24g_ideal = ewald_energy_cubic(np.vstack([ideal_fw_frac, g24_fracs]), np.concatenate([ideal_fw_q, np.ones(24)]), a)
    e_ewald_comp1Li_on_idealFW = ewald_energy_cubic(np.vstack([ideal_fw_frac, frac_P4b[idx_Li]]), np.concatenate([ideal_fw_q, np.ones(24)]), a)

    cand96 = np.vstack([t5_fracs, t2_fracs])
    E_fw, h96, J96 = ewald_matrix_cubic(ideal_fw_frac, ideal_fw_q, cand96, a)

    def eval_subset(idxs):
        idxs = np.asarray(idxs, dtype=int)
        return float(E_fw + np.sum(h96[idxs]) + 0.5 * np.sum(J96[np.ix_(idxs, idxs)]))

    test_idxs = [t5_pairs[p][0] for p in range(24)]
    assert abs(ewald_energy_cubic(np.vstack([ideal_fw_frac, cand96[test_idxs]]), np.concatenate([ideal_fw_q, np.ones(24)]), a) - eval_subset(test_idxs)) < 1e-8

    comp1_mapped = []
    comp1_map_dists = []
    for l in idx_Li:
        best_c = min(range(len(cand96)), key=lambda ci: np.linalg.norm(((frac_P4b[l] - cand96[ci] + 0.5) % 1.0 - 0.5) * a))
        best_d = float(np.linalg.norm(((frac_P4b[l] - cand96[best_c] + 0.5) % 1.0 - 0.5) * a))
        comp1_mapped.append(best_c)
        comp1_map_dists.append(best_d)
    n_in_T5 = sum(1 for c in comp1_mapped if c < 48)
    n_in_T2 = sum(1 for c in comp1_mapped if c >= 48)
    print(f"  Actual comp1 Li mapped to 96 ideal (48 T5 + 48 T2) holes: {n_in_T5} in T5, {n_in_T2} in T2, unique={len(set(comp1_mapped))}, max_dist={max(comp1_map_dists):.3f} A")
    e_comp1_mapped = eval_subset(comp1_mapped)

    rng = np.random.default_rng(20261229)
    best_t5_E = 1e9
    best_t5_state = None
    rand_t5_Es = []
    for _ in range(60):
        ch = rng.integers(0, 2, size=24)
        idxs = [t5_pairs[p][ch[p]] for p in range(24)]
        E_cur = eval_subset(idxs)
        rand_t5_Es.append(E_cur)
        improved = True
        while improved:
            improved = False
            for p in range(24):
                ch[p] ^= 1
                idxs_new = [t5_pairs[k][ch[k]] for k in range(24)]
                E_new = eval_subset(idxs_new)
                if E_new < E_cur - 1e-9:
                    E_cur = E_new
                    improved = True
                else:
                    ch[p] ^= 1
        if E_cur < best_t5_E:
            best_t5_E = E_cur
            best_t5_state = [t5_pairs[k][ch[k]] for k in range(24)]

    best_96_E = 1e9
    best_96_state = None
    for _ in range(30):
        occ = set(rng.choice(96, size=24, replace=False).tolist())
        E_cur = eval_subset(sorted(occ))
        improved = True
        while improved:
            improved = False
            occ_list = sorted(occ)
            unocc_list = [x for x in range(96) if x not in occ]
            best_move = None
            best_dE = -1e-9
            for u in occ_list:
                for v in unocc_list:
                    dE = (h96[v] - h96[u]) + sum(J96[v, w] - J96[u, w] for w in occ if w != u)
                    if dE < best_dE:
                        best_dE = dE
                        best_move = (u, v)
            if best_move is not None:
                occ.remove(best_move[0])
                occ.add(best_move[1])
                E_cur += best_dE
                improved = True
        if E_cur < best_96_E:
            best_96_E = E_cur
            best_96_state = sorted(occ)

    n_opt96_T5 = sum(1 for c in best_96_state if c < 48)
    n_opt96_T2 = sum(1 for c in best_96_state if c >= 48)

    # Also test FCC-locked 48h T5 (all 64 states where all 4 cages identical)
    fcc_doublet_orbits = []
    used_p = set()
    for p in range(24):
        if p in used_p:
            continue
        i1, i2, _, _ = t5_pairs[p]
        orb = []
        for sh in fcc_shifts:
            t_i1 = min(range(48), key=lambda k: np.linalg.norm(((t5_fracs[k] - (t5_fracs[i1] + sh) + 0.5) % 1.0 - 0.5) * a))
            t_i2 = min(range(48), key=lambda k: np.linalg.norm(((t5_fracs[k] - (t5_fracs[i2] + sh) + 0.5) % 1.0 - 0.5) * a))
            for q_idx, (a1, a2, _, _) in enumerate(t5_pairs):
                if {a1, a2} == {t_i1, t_i2}:
                    used_p.add(q_idx)
                    orb.append((t_i1, t_i2))
                    break
        fcc_doublet_orbits.append(orb)
    fcc_Es = []
    for bits in itertools.product([0, 1], repeat=len(fcc_doublet_orbits)):
        idxs = []
        for o_idx, b in enumerate(bits):
            for pair_t in fcc_doublet_orbits[o_idx]:
                idxs.append(pair_t[b])
        fcc_Es.append(eval_subset(idxs))

    def min_dist_set(fracs):
        return min(float(np.linalg.norm(((fracs[j] - fracs[i] + 0.5) % 1.0 - 0.5) * a)) for i, j in itertools.combinations(range(len(fracs)), 2))

    # Also evaluate Ewald on ACTUAL comp1's own anion coordinates: comp1's 24 Li vs 24 optimal Li on actual T5/T2 holes!
    act_t5 = np.array([t["centroid_frac"] for t in actual_morgan.get("T5_cage(48h)", [])])
    act_t2 = np.array([t["centroid_frac"] for t in actual_morgan.get("T2_edge(48h)", [])])
    print(f"  Actual comp1 anion lattice tetrahedral holes: {len(act_t5)} T5-like + {len(act_t2)} T2-like")

    # Print Ewald comparison table
    print(f"  E_Ewald(actual relaxed comp1_V0_k444.xyz)              = {e_ewald_actual:.4f} eV")
    print(f"  E_Ewald(comp1 Li positions on ideal F-43m framework)   = {e_ewald_comp1Li_on_idealFW:.4f} eV")
    print(f"  E_Ewald(comp1 Li mapped to nearest ideal T5/T2 holes)  = {e_comp1_mapped:.4f} eV")
    print(f"  E_Ewald(24 Li at ideal 24g sites)                      = {e_ewald_24g_ideal:.4f} eV")
    print(f"  E_Ewald(FCC-locked 48h T5, all 64 states)              = {min(fcc_Es):.4f} .. {max(fcc_Es):.4f} eV")
    print(f"  E_Ewald(random 1-per-doublet 48h T5, n=60 mean)        = {np.mean(rand_t5_Es):.4f} eV (range {min(rand_t5_Es):.4f}..{max(rand_t5_Es):.4f})")
    print(f"  E_Ewald(optimized 1-per-doublet 48h T5)                = {best_t5_E:.4f} eV (min Li-Li = {min_dist_set(cand96[best_t5_state]):.3f} A)")
    print(f"  E_Ewald(optimized free 24/96: {n_opt96_T5} T5 + {n_opt96_T2} T2)      = {best_96_E:.4f} eV (min Li-Li = {min_dist_set(cand96[best_96_state]):.3f} A)")
    # Check how many T5 doublets have 0, 1, 2 Li in comp1_mapped!
    doublet_occ_comp1 = Counter()
    for p_idx, (i1, i2, _, _) in enumerate(t5_pairs):
        cnt = int(i1 in comp1_mapped) + int(i2 in comp1_mapped)
        doublet_occ_comp1[cnt] += 1
    doublet_occ_opt96 = Counter()
    for p_idx, (i1, i2, _, _) in enumerate(t5_pairs):
        cnt = int(i1 in best_96_state) + int(i2 in best_96_state)
        doublet_occ_opt96[cnt] += 1
    print(f"  comp1_mapped T5 doublet occupancy (0/1/2 Li per doublet): {dict(sorted(doublet_occ_comp1.items()))}")
    print(f"  opt96        T5 doublet occupancy (0/1/2 Li per doublet): {dict(sorted(doublet_occ_opt96.items()))}")

    dE_map_vs_optT5 = e_comp1_mapped - best_t5_E
    dE_map_vs_opt96 = e_comp1_mapped - best_96_E
    dE_c1_vs_optT5 = e_ewald_comp1Li_on_idealFW - best_t5_E
    dE_c1_vs_opt96 = e_ewald_comp1Li_on_idealFW - best_96_E
    dE_fcc_vs_optT5 = min(fcc_Es) - best_t5_E
    print(f"  Raw Ewald penalty (comp1_mapped - opt_T5)    = {dE_map_vs_optT5:+.4f} eV (eps=5..10 -> {dE_map_vs_optT5/10:+.3f}..{dE_map_vs_optT5/5:+.3f} eV)")
    print(f"  Raw Ewald penalty (comp1_mapped - opt_96)    = {dE_map_vs_opt96:+.4f} eV (eps=5..10 -> {dE_map_vs_opt96/10:+.3f}..{dE_map_vs_opt96/5:+.3f} eV)")
    print(f"  Raw Ewald penalty (comp1Li_idFW - opt_T5)    = {dE_c1_vs_optT5:+.4f} eV (eps=5..10 -> {dE_c1_vs_optT5/10:+.3f}..{dE_c1_vs_optT5/5:+.3f} eV)")
    print(f"  Raw Ewald penalty (comp1Li_idFW - opt_96)    = {dE_c1_vs_opt96:+.4f} eV (eps=5..10 -> {dE_c1_vs_opt96/10:+.3f}..{dE_c1_vs_opt96/5:+.3f} eV)")
    print(f"  Raw Ewald penalty (best_FCC_T5 - opt_T5)     = {dE_fcc_vs_optT5:+.4f} eV (pure FCC-locking penalty!)")

    print("\n=== 5. AMENDMENT 1 B & E GEOMETRIC SITE COUNTS ===")
    p0_f = frac_P4b[idx_P[0]]
    print(f"  Around P[0] at frac(P4b)={p0_f.round(4)} (all 4 P sites are FCC-equivalent):")
    hole_summary = {}
    for label, pool in [("Ideal 48h (T5, n=48)", t5_fracs),
                        ("Ideal 24g (n=24)", g24_fracs),
                        ("Ideal T2 (48h, n=48)", t2_fracs),
                        ("Actual T5 Delaunay", act_t5),
                        ("Actual T2 Delaunay", act_t2)]:
        if len(pool) == 0:
            continue
        within_45 = []
        for idx_h, hf in enumerate(pool):
            df_p = hf - p0_f
            df_p -= np.round(df_p)
            dp = float(np.linalg.norm(df_p) * a)
            if dp <= 4.5:
                d_li = min(float(np.linalg.norm(((hf - frac_P4b[l] + 0.5) % 1.0 - 0.5) * a)) for l in idx_Li)
                within_45.append((dp, d_li, idx_h, hf))
        within_45.sort()
        n_occ = sum(1 for _, dl, _, _ in within_45 if dl < 1.0)
        n_free_10 = [x for x in within_45 if x[1] >= 1.0]
        n_free_15 = [x for x in within_45 if x[1] >= 1.5]
        n_free_18 = [x for x in within_45 if x[1] >= 1.8]
        n_free_20 = [x for x in within_45 if x[1] >= 2.0]
        n_free_22 = [x for x in within_45 if x[1] >= 2.2]
        print(f"    {label:24s}: total<=4.5A={len(within_45):2d} | occ(<1.0A)={n_occ:2d} | free(>=1.0A)={len(n_free_10):2d} | >=1.5A:{len(n_free_15):2d} | >=1.8A:{len(n_free_18):2d} | >=2.0A:{len(n_free_20):2d} | >=2.2A:{len(n_free_22):2d}")
        if n_free_10:
            print(f"      free(>=1.0A) (d_P, d_existLi): {[(round(x[0],3), round(x[1],3)) for x in n_free_10]}")
            for k_ins in [1, 2, 3]:
                if len(n_free_10) >= k_ins:
                    best_min_lili = 0.0
                    n_clash_18 = 0
                    n_total_comb = 0
                    for comb in itertools.combinations(n_free_10, k_ins):
                        n_total_comb += 1
                        m_ex = min(x[1] for x in comb)
                        m_in = 1e9
                        for c1, c2 in itertools.combinations(comb, 2):
                            df = c1[3] - c2[3]
                            df -= np.round(df)
                            m_in = min(m_in, float(np.linalg.norm(df) * a))
                        m_all = min(m_ex, m_in)
                        if m_all > best_min_lili:
                            best_min_lili = m_all
                        if m_all < 1.8:
                            n_clash_18 += 1
                    print(f"      Insert k={k_ins} Li: C({len(n_free_10)},{k_ins})={n_total_comb}, {n_clash_18}/{n_total_comb} have Li-Li<1.8A, BEST min(Li-Li)={best_min_lili:.3f} A")
        hole_summary[label] = {
            "total_le45": len(within_45),
            "occ_lt10": n_occ,
            "free_ge10": len(n_free_10),
            "free_ge18": len(n_free_18),
            "free_ge20": len(n_free_20),
        }

    # Check combined (T5 + T2 + 24g) unoccupied holes <= 4.5 A from P[0]
    for cutoff in [4.5, 5.0]:
        all_free = []
        for tag, pool in [("T5", t5_fracs), ("24g", g24_fracs), ("T2", t2_fracs)]:
            for hf in pool:
                dp = float(np.linalg.norm(((hf - p0_f + 0.5) % 1.0 - 0.5) * a))
                if dp <= cutoff:
                    dl = min(float(np.linalg.norm(((hf - frac_P4b[l] + 0.5) % 1.0 - 0.5) * a)) for l in idx_Li)
                    if dl >= 1.8:
                        all_free.append((tag, round(dp, 3), round(dl, 3)))
        print(f"    ALL ideal (T5+24g+T2) holes <= {cutoff:.1f}A from P[0] with d_existLi >= 1.8A: n={len(all_free)} -> {all_free}")

    print("\n  5b. Around each Li site (6 FCC orbits): distances to 8 nearest Li neighbors:")
    for k, (_, grp, _) in enumerate(li_orbits):
        i = grp[0]
        d_li = sorted((mic_dist(pos[i], pos[j], a), j) for j in idx_Li if j != i)
        print(f"    Li_orbit[{k}] (idx {i:2d}): 6 nearest = {[round(d,4) for d,_ in d_li[:6]]} | 7th={d_li[6][0]:.4f}, 8th={d_li[7][0]:.4f} A")
    print("  Combinatorial check for removing (q-1) Li from the 'six nearest' (§7 E):")
    for q, name in [(2, "Zn2+"), (3, "M3+ (Al/Ga/In/Y/La)"), (4, "Ge4+")]:
        print(f"    q={q} ({name:20s}): remove q-1={q-1} from 6 -> C(6,{q-1}) = {math.comb(6, q-1):2d} distinct candidates (card requests 12!)")
    print(f"  Note: a/2 = {a/2:.4f} A > 4.5 A, so 416-atom (2x2x2) supercell has IDENTICAL local sites within 4.5 A!")

    print("\n=== 6. S/Cl SWAP CHECK ⑨: ALL 36 50/50 (2-PAIR) PATTERNS ===")
    a4_idx = [min(idx_Cl, key=lambda c: np.linalg.norm(((frac_P4b[c] - sh + 0.5) % 1.0 - 0.5) * a)) for sh in fcc_shifts]
    c4_idx = [min(free_S, key=lambda s: np.linalg.norm(((frac_P4b[s] - (sfree_base + sh) + 0.5) % 1.0 - 0.5) * a)) for sh in fcc_shifts]
    site8_idx = a4_idx + c4_idx
    site8_ideal = np.vstack([fcc_shifts % 1.0, (sfree_base + fcc_shifts) % 1.0])
    site8_actual = frac_P4b[site8_idx]

    patterns = []
    for cl_on_4a in itertools.combinations(range(4), 2):
        for cl_on_4c in itertools.combinations(range(4), 2):
            vec = [0] * 8
            for i in cl_on_4a:
                vec[i] = 1
            for i in cl_on_4c:
                vec[4 + i] = 1
            patterns.append(tuple(vec))
    assert len(patterns) == 36

    td_mats = [M for M in rot_mats if set(tuple(int(x) for x in (M @ np.array(sgn))) for sgn in stet_signs) == set(stet_signs)]
    assert len(td_mats) == 24
    f43m_perms8 = sorted(set(
        tuple(min(range(8), key=lambda k: np.linalg.norm(((site8_ideal[k] - ((M @ site8_ideal[i] + sh) % 1.0) + 0.5) % 1.0 - 0.5) * a)) for i in range(8))
        for M in td_mats for sh in fcc_shifts
    ))

    def get_orbits(pats, perms):
        rem = set(pats)
        orbs = []
        while rem:
            p = min(rem)
            orb = set(tuple(p[pm[i]] for i in range(8)) for pm in perms)
            orbs.append(sorted(orb))
            rem -= orb
        return orbs

    orbits_f43m = get_orbits(patterns, f43m_perms8)
    print(f"  Ideal F-43m symmetry: {len(orbits_f43m)} inequivalent 50/50 patterns (orbit sizes: {[len(o) for o in orbits_f43m]})")

    actual_perms8 = sorted(set(
        tuple(min(range(8), key=lambda k: np.linalg.norm(((site8_actual[k] - ((np.array([0.5,0.5,0.5]) + M @ (site8_actual[i] - np.array([0.5,0.5,0.5])) + sh) % 1.0) + 0.5) % 1.0 - 0.5) * a)) for i in range(8))
        for M, _ in valid_ops for sh in fcc_shifts
    ))
    orbits_actual = get_orbits(patterns, actual_perms8)
    print(f"  Actual comp1_V0_k444 symmetry (order {len(valid_ops)}x4={len(valid_ops)*4}): {len(orbits_actual)} inequivalent 50/50 patterns (orbit sizes: {[len(o) for o in orbits_actual]})")

    p_shell_a4 = {p: sorted((mic_dist(pos[p], pos[site8_idx[k]], a), k) for k in range(4)) for p in idx_P}
    p_shell_c4 = {p: sorted((mic_dist(pos[p], pos[site8_idx[4 + k]], a), 4 + k) for k in range(4)) for p in idx_P}
    print(f"  Actual comp1 distances from P[0] to 4a: {[round(d,3) for d,_ in p_shell_a4[idx_P[0]]]} | to 4c: {[round(d,3) for d,_ in p_shell_c4[idx_P[0]]]}")
    p0_id = np.array([0.5, 0.5, 0.5])
    da_id = sorted(round(float(np.linalg.norm(((site8_ideal[k] - p0_id + 0.5) % 1.0 - 0.5) * a)), 3) for k in range(4))
    dc_id = sorted(round(float(np.linalg.norm(((site8_ideal[4 + k] - p0_id + 0.5) % 1.0 - 0.5) * a)), 3) for k in range(4))
    print(f"  Ideal F-43m distances from P(4b) to 4a: {da_id} | to 4c: {dc_id}")

    for o_idx, orb in enumerate(orbits_f43m):
        pat = orb[0]
        q_sw = np.array([5.0] * 4 + [-1.0 if pat[k] == 1 else -2.0 for k in range(8)] + [-2.0] * 16)
        e_sw_24g = ewald_energy_cubic(np.vstack([ideal_fw_frac, g24_fracs]), np.concatenate([q_sw, np.ones(24)]), a)
        p_4a_cl = []
        for p_i in range(4):
            pf = ideal_P_frac[p_i]
            cl6 = sum(2 * pat[k] for k in range(4) if np.linalg.norm(((site8_ideal[k] - pf + 0.5) % 1.0 - 0.5) * a) < 5.5)
            p_4a_cl.append(cl6)
        p_close4c_cl = Counter()
        li_1st = Counter()
        e_act_list = []
        for pat2 in orb:
            for p in idx_P:
                close2 = [idx8 for _, idx8 in p_shell_c4[p][:2]]
                p_close4c_cl[sum(pat2[k] for k in close2)] += 1
            for l in idx_Li:
                near_4a = min(range(4), key=lambda k: mic_dist(pos[l], pos[site8_idx[k]], a))
                near_4c = min(range(4, 8), key=lambda k: mic_dist(pos[l], pos[site8_idx[k]], a))
                li_1st[(pat2[near_4c], pat2[near_4a])] += 1
            q_act = charges_actual.copy()
            for k in range(8):
                q_act[site8_idx[k]] = -1.0 if pat2[k] == 1 else -2.0
            e_act_list.append(ewald_energy_cubic(frac_P4b, q_act, a))
        # Also per-pattern Li first-shell total Cl count
        c_li_rep = Counter()
        for l in idx_Li:
            near_4a = min(range(4), key=lambda k: mic_dist(pos[l], pos[site8_idx[k]], a))
            near_4c = min(range(4, 8), key=lambda k: mic_dist(pos[l], pos[site8_idx[k]], a))
            c_li_rep[pat[near_4c] + pat[near_4a]] += 1
        print(f"    F-43m Orbit {o_idx} (size {len(orb):2d}, rep={pat}):")
        print(f"      Ideal-24g Ewald = {e_sw_24g:.4f} eV (vs ordered 24g {e_ewald_24g_ideal:.4f}, dE={e_sw_24g-e_ewald_24g_ideal:+.4f} eV)")
        print(f"      Actual-comp1 Ewald across orbit = {min(e_act_list):.4f}..{max(e_act_list):.4f} eV (spread={max(e_act_list)-min(e_act_list):.4f} eV)")
        print(f"      P(4b) 6-nbr 4a Cl counts (4 P sites) = {sorted(p_4a_cl)}")
        print(f"      P(4b) 2-closest 4c Cl counts (polar comp1) = {dict(sorted(p_close4c_cl.items()))}")
        print(f"      Li 1st-shell (4c_is_Cl, 4a_is_Cl) across orbit = {dict(sorted(li_1st.items()))}")
        print(f"      Single-pattern rep: Li 1st-shell Cl count (0/1/2 Cl) across 24 Li = {dict(sorted(c_li_rep.items()))}")

    print("\n=== 7. VOLUME & HYDROSTATIC PRESSURE ESTIMATE (FIXED CELL V = 1016.62 A^3) ===")
    a_exp_lo, a_exp_hi = 9.850, 9.859
    V_exp_lo, V_exp_hi = a_exp_lo ** 3, a_exp_hi ** 3
    print(f"  comp1_V0_k444.xyz: a = {a:.5f} A, V = {V:.2f} A^3")
    print(f"  Exp Li6PS5Cl (9.850..9.859 A): V = {V_exp_lo:.2f}..{V_exp_hi:.2f} A^3 -> PBE V overestimate = {(V/V_exp_hi-1)*100:+.2f}% .. {(V/V_exp_lo-1)*100:+.2f}%")
    V_Li2S = 46.481459
    V_Li3PS4 = 664.413888 / 4.0
    V_res_diff = 4 * V_Li2S - V_Li3PS4
    print(f"  4*V(Li2S) - V(Li3PS4) = {V_res_diff:+.2f} A^3 ({V_res_diff/V*100:+.2f}% of V_host)")
    GPA_A3_TO_EV = 1.0 / 160.2176634
    print("  Given DFT stress P at V = 1016.62 A^3, dE_V = -P^2 * V / (2B):")
    for P in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]:
        e21 = -(P ** 2) * V / (2 * 21.7) * GPA_A3_TO_EV
        e32 = -(P ** 2) * V / (2 * 32.5) * GPA_A3_TO_EV
        print(f"    |P| = {P:4.1f} GPa -> dE_V(21.7)={e21:+.4f} eV, dE_V(32.5)={e32:+.4f} eV, mid={0.5*(e21+e32):+.4f} eV, spread={abs(e21-e32):.4f} eV")

    estimates = [
        ("Ge (+4)", +19, -35),
        ("Al (+3)", +29, -25),
        ("Ga (+3)", +34, -20),
        ("Zn (+2)", +50, -12),
        ("In (+3)", +55, -5),
        ("Y  (+3)", +65, +5),
        ("La (+3)", +85, +10),
    ]
    print("  Estimated fixed-cell P = B*(dV/V) and dE_V difference [dE_V(M_P) - dE_V(M_Li)]:")
    for name, dvp, dvl in estimates:
        pp1, pp2 = 21.7 * dvp / V, 32.5 * dvp / V
        pl1, pl2 = 21.7 * dvl / V, 32.5 * dvl / V
        dEp21 = -0.5 * 21.7 * V * (dvp / V) ** 2 * GPA_A3_TO_EV
        dEl21 = -0.5 * 21.7 * V * (dvl / V) ** 2 * GPA_A3_TO_EV
        dEp32 = -0.5 * 32.5 * V * (dvp / V) ** 2 * GPA_A3_TO_EV
        dEl32 = -0.5 * 32.5 * V * (dvl / V) ** 2 * GPA_A3_TO_EV
        print(f"    {name:8s}: M_P dV={dvp:+3.0f}A3 P={pp1:+.2f}..{pp2:+.2f}GPa | M_Li dV={dvl:+3.0f}A3 P={pl1:+.2f}..{pl2:+.2f}GPa | ddE_V={dEp21-dEl21:+.3f}..{dEp32-dEl32:+.3f} eV")

    res = {
        "a_A": a, "V_A3": V, "stoichiometry": counts,
        "ps_bond_min_max_mean_A": [round(min(ps_bonds), 5), round(max(ps_bonds), 5), round(float(np.mean(ps_bonds)), 5)],
        "sps_angle_min_max_deg": [round(min(sps_angles), 3), round(max(sps_angles), 3)],
        "fcc_orbits": len(fcc_groups), "max_fcc_dev_A": round(max_fcc_dev_A, 6),
        "point_group_order_fixing_P0": len(valid_ops),
        "cl_shift_from_4a_A": [round(x, 4) for x in (df_cl_4a * a).tolist()],
        "sfree_wyckoff": sfree_wyck,
        "sfree_shift_from_ideal_A": [round(x, 4) for x in (df_sf * a).tolist()],
        "li_6_vector_sum_from_Sfree_A": [round(x, 4) for x in v_sum.tolist()],
        "li_orbits": li_info,
        "hole_summary": hole_summary,
        "ewald_eV": {
            "actual_comp1": round(e_ewald_actual, 4),
            "comp1Li_on_idealFW": round(e_ewald_comp1Li_on_idealFW, 4),
            "comp1_mapped_idealFW": round(e_comp1_mapped, 4),
            "ideal_24g": round(e_ewald_24g_ideal, 4),
            "fcc_locked_T5_range": [round(min(fcc_Es), 4), round(max(fcc_Es), 4)],
            "opt_1perdoublet_T5": round(best_t5_E, 4),
            "opt_free_24_of_96": round(best_96_E, 4),
            "opt_96_T5_T2_counts": [n_opt96_T5, n_opt96_T2],
        },
        "s_cl_swap_36_patterns": {
            "f43m_orbits": len(orbits_f43m), "f43m_orbit_sizes": [len(o) for o in orbits_f43m],
            "actual_comp1_orbits": len(orbits_actual), "actual_comp1_orbit_sizes": [len(o) for o in orbits_actual],
        },
    }
    with open(OUT_JSON, "w") as f:
        json.dump(res, f, indent=2)
    print(f"\nSaved JSON summary to {OUT_JSON}")


if __name__ == "__main__":
    main()
