#!/usr/bin/env python3
"""Complete structural, crystallographic, PS4-integrity, 8-A mask, and polarity audit of 010_0.25.json."""
import json
import math
import numpy as np

SRC = "/tmp/gz_agy_b5fa5d8a6/db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json"
with open(SRC, encoding="utf-8") as f:
    raw = json.load(f)
# Only read lattice and sites (never touch any energy/W fields)
d = raw["relaxed_structures"]
M = np.array(d["lattice"]["matrix"], dtype=float)
sites = d["sites"]
X = np.array([s["xyz"] for s in sites], dtype=float)
F = np.array([s["abc"] for s in sites], dtype=float)
S = np.array([s["species"][0]["element"] for s in sites])
N = len(S)

print("=== 1. LATTICE & REDUCED IN-PLANE BASIS ===")
a, b, c = M[0], M[1], M[2]
la, lb, lc = np.linalg.norm(a), np.linalg.norm(b), np.linalg.norm(c)
ang_ab = math.degrees(math.acos(np.dot(a, b) / (la * lb)))
ang_ac = math.degrees(math.acos(np.dot(a, c) / (la * lc)))
ang_bc = math.degrees(math.acos(np.dot(b, c) / (lb * lc)))
area = np.linalg.norm(np.cross(a, b))
vol = abs(np.linalg.det(M))
print("M (rows = a, b, c, Angstrom):")
for name, vec in zip(["a", "b", "c"], M):
    print(f"  {name} = [{vec[0]:14.9f}, {vec[1]:14.9f}, {vec[2]:14.9f}]  |.| = {np.linalg.norm(vec):.9f}")
print(f"Angles (deg): alpha(b,c)={ang_bc:.6f}, beta(a,c)={ang_ac:.6f}, gamma(a,b)={ang_ab:.6f}")
print(f"Off-z / tilt terms: M[0,2]={M[0,2]:.3e}, M[1,2]={M[1,2]:.3e}, M[2,0]={M[2,0]:.3e}, M[2,1]={M[2,1]:.3e}")
print(f"Area |a x b| = {area:.6f} A^2, det(M[:2,:2]) = {np.linalg.det(M[:2,:2]):.6f}, Volume = {vol:.6f} A^3")
print(f"N_atoms = {N}, composition = " + ", ".join(f"{el}:{int((S==el).sum())}" for el in ["Li","P","S","Cl"]))

X_from_F = F @ M
print(f"max |xyz - abc@M| = {np.abs(X - X_from_F).max():.3e} A")
print(f"abc ranges: a=[{F[:,0].min():.6f}, {F[:,0].max():.6f}], b=[{F[:,1].min():.6f}, {F[:,1].max():.6f}], c=[{F[:,2].min():.6f}, {F[:,2].max():.6f}]")

U = np.array([[0, 1], [1, 1]], dtype=int)
t1 = b[:2]
t2 = (a + b)[:2]
lt1, lt2 = np.linalg.norm(t1), np.linalg.norm(t2)
ang_t = math.degrees(math.acos(np.dot(t1, t2) / (lt1 * lt2)))
det_U = int(round(np.linalg.det(U)))
area_t = abs(t1[0]*t2[1] - t1[1]*t2[0])
print(f"t1 = b     = [{t1[0]:.9f}, {t1[1]:.9f}], |t1| = {lt1:.6f} A")
print(f"t2 = a + b = [{t2[0]:.9f}, {t2[1]:.9f}], |t2| = {lt2:.6f} A")
print(f"det(U) = {det_U} (unimodular={abs(det_U)==1}), angle(t1,t2) = {ang_t:.6f} deg, |t1 x t2| = {area_t:.6f} A^2")
vecs = []
for i in range(-3, 4):
    for j in range(-3, 4):
        if i == 0 and j == 0:
            continue
        v = i * a[:2] + j * b[:2]
        vecs.append((np.linalg.norm(v), i, j))
vecs.sort()
print("Shortest nonzero 2D lattice vectors (|v|, i, j):")
for L, i, j in vecs[:8]:
    print(f"  |v| = {L:.6f} A  ({i:+d}*a {j:+d}*b)")

print("\n=== 2. Z-COORDINATE DISTRIBUTION & GRAIN BOUNDARY PLANES ===")
z = X[:, 2]
c_len = M[2, 2]
print(f"c = {c_len:.9f} A, c/2 = {c_len/2:.9f} A")
print(f"z_min = {z.min():.6f} A (atom {int(np.argmin(z))} {S[np.argmin(z)]})")
print(f"z_max = {z.max():.6f} A (atom {int(np.argmax(z))} {S[np.argmax(z)]}), c - z_max = {c_len - z.max():.6f} A")
print(f"Atoms with z < 0: {int((z < 0).sum())}, z >= c: {int((z >= c_len).sum())}")
print(f"Edge vacuum-free z-gap across z=0/c: z_min + (c - z_max) = {z.min() + (c_len - z.max()):.6f} A")

order = np.argsort(z)
z_sorted = z[order]
dz_all = np.diff(z_sorted)
edge_dz = z_sorted[0] + c_len - z_sorted[-1]
gaps = [(dz_all[i], z_sorted[i], z_sorted[i+1], order[i], S[order[i]], order[i+1], S[order[i+1]]) for i in range(N-1)]
gaps.append((edge_dz, z_sorted[-1], z_sorted[0] + c_len, order[-1], S[order[-1]], order[0], S[order[0]]))
gaps.sort(reverse=True)
print("Top 12 largest inter-atomic z-gaps (all species):")
for g, z1, z2, i1, s1, i2, s2 in gaps[:12]:
    mid = (0.5 * (z1 + z2)) % c_len
    print(f"  dz={g:.4f} A  [{z1:7.4f} ({s1:2s}#{i1:3d}) -> {z2:7.4f} ({s2:2s}#{i2:3d})]  mid={mid:7.4f} A")

p_idx = np.where(S == "P")[0]
p_order = p_idx[np.argsort(z[p_idx])]
print("\nAll 12 P atoms sorted by z:")
for idx in p_order:
    print(f"  P#{idx:3d}: z={z[idx]:8.4f} A (frac_z={F[idx,2]:.5f}), xy=({X[idx,0]:7.3f}, {X[idx,1]:7.3f})")

cl_idx = np.where(S == "Cl")[0]
print("\nAll 12 Cl atoms sorted by z:")
for idx in cl_idx[np.argsort(z[cl_idx])]:
    print(f"  Cl#{idx:3d}: z={z[idx]:8.4f} A (frac_z={F[idx,2]:.5f})")

print("\nSpecies counts in 2 A z-bins:")
for zb in range(0, int(math.ceil(c_len)), 2):
    m = (z >= zb) & (z < zb + 2)
    cnts = " ".join(f"{el}:{int((m&(S==el)).sum()):2d}" for el in ["Li","P","S","Cl"])
    q_bin = int((m&(S=="Li")).sum())*1 + int((m&(S=="P")).sum())*5 - int((m&(S=="S")).sum())*2 - int((m&(S=="Cl")).sum())*1
    print(f"  [{zb:2d}, {zb+2:2d}): n={int(m.sum()):2d} | {cnts} | q_formal={q_bin:+3d}")

print("\n=== 3. PS4 TETRAHEDRA INTEGRITY, GB CROSSINGS & 8-A MASK SLICING ===")
def min_image_vec(i, j):
    df = F[j] - F[i]
    best_d = 1e9
    best_v = None
    best_shift = None
    for na in (-1, 0, 1):
        for nb in (-1, 0, 1):
            for nc in (-1, 0, 1):
                s = np.array([na, nb, nc], dtype=float)
                df_w = df - np.round(df) + s
                v = df_w @ M
                d = np.linalg.norm(v)
                if d < best_d:
                    best_d = d
                    best_v = v
                    best_shift = np.round(s - np.round(df)).astype(int)
    return best_d, best_v, best_shift

s_idx = np.where(S == "S")[0]
freed_mask = (z < 8.0) | (z > c_len - 8.0)
bot_mask = z < 8.0
top_mask = z > c_len - 8.0

ps4_units = []
bonded_s = set()
for ip in p_order:
    dists = []
    for js in s_idx:
        d_ps, v_ps, sh = min_image_vec(ip, js)
        dists.append((d_ps, js, v_ps, sh))
    dists.sort()
    nbrs = dists[:4]
    fifth = dists[4][0]
    bonded_s.update(js for _, js, _, _ in nbrs)
    crosses_edge = any(sh[2] != 0 for _, _, _, sh in nbrs)
    z_unwrapped = [z[ip]] + [z[ip] + v[2] for _, _, v, _ in nbrs]
    z_lo, z_hi = min(z_unwrapped), max(z_unwrapped)
    crosses_mid = (z_lo < c_len / 2.0 < z_hi)
    unit_indices = [int(ip)] + [int(js) for _, js, _, _ in nbrs]
    unit_freed = [bool(freed_mask[k]) for k in unit_indices]
    n_freed = sum(unit_freed)
    is_split_8A = (0 < n_freed < 5)
    ps4_units.append({
        "P": int(ip), "zP": float(z[ip]), "P_freed": bool(freed_mask[ip]),
        "S": [(int(js), float(z[js]), bool(freed_mask[js]), float(d_ps), int(sh[2])) for d_ps, js, _, sh in nbrs],
        "fifth_S_A": float(fifth), "z_span": (float(z_lo), float(z_hi)),
        "crosses_edge_0_c": crosses_edge, "crosses_mid_c2": crosses_mid,
        "n_freed_in_5": n_freed, "split_by_8A": is_split_8A,
    })

print(f"Total P atoms: {len(p_order)}, unique S bonded (<2.3 A): {len(bonded_s)}, free S2-: {len(s_idx) - len(bonded_s)}")
all_bonds = [b[3] for u in ps4_units for b in u["S"]]
fifth_min = min(u["fifth_S_A"] for u in ps4_units)
print(f"All 48 P-S bond lengths: min={min(all_bonds):.4f} A, max={max(all_bonds):.4f} A; min 5th-nearest S = {fifth_min:.4f} A")
print(f"Any PS4 crossing edge GB (z=0/c)? {any(u['crosses_edge_0_c'] for u in ps4_units)}")
print(f"Any PS4 crossing mid GB (z=c/2)?  {any(u['crosses_mid_c2'] for u in ps4_units)}")
print(f"Number of PS4 tetrahedra SLICED by 8 A mask: {sum(u['split_by_8A'] for u in ps4_units)} / {len(ps4_units)}")

print("\nDetailed table of all 12 PS4 tetrahedra (sorted by z_P):")
for u in ps4_units:
    tag = []
    if u["crosses_edge_0_c"]: tag.append("CROSS_EDGE_0/c")
    if u["crosses_mid_c2"]: tag.append("CROSS_MID_c/2")
    if u["split_by_8A"]: tag.append(f"SPLIT_8A({u['n_freed_in_5']}/5 freed)")
    else: tag.append("ALL_FREED" if u["n_freed_in_5"]==5 else "ALL_LATERAL")
    print(f"  P#{u['P']:3d} z={u['zP']:7.4f} ({'FREE' if u['P_freed'] else 'LAT ':4s}) span=[{u['z_span'][0]:7.4f}, {u['z_span'][1]:7.4f}] | {', '.join(tag)}")
    for js, zs, jf, d_ps, shz in u["S"]:
        print(f"      S#{js:3d} z={zs:7.4f} ({'FREE' if jf else 'LAT ':4s}) d(P-S)={d_ps:.4f} A  shift_z={shz:+d}")

print("\nPS4 splitting vs cutoff radius R_cut (z < R or z > c - R):")
for R_cut in np.arange(4.0, 12.5, 0.5):
    fm = (z < R_cut) | (z > c_len - R_cut)
    n_split = 0
    for u in ps4_units:
        idxs = [u["P"]] + [x[0] for x in u["S"]]
        nf = sum(bool(fm[k]) for k in idxs)
        if 0 < nf < 5:
            n_split += 1
    q_bot = sum((1 if S[i]=='Li' else 5 if S[i]=='P' else -2 if S[i]=='S' else -1) for i in np.where(z < R_cut)[0])
    q_top = sum((1 if S[i]=='Li' else 5 if S[i]=='P' else -2 if S[i]=='S' else -1) for i in np.where(z > c_len - R_cut)[0])
    print(f"  R={R_cut:4.1f} A: n_freed={int(fm.sum()):3d} (bot={int((z<R_cut).sum()):2d} q={q_bot:+3d}, top={int((z>c_len-R_cut).sum()):2d} q={q_top:+3d}), split_PS4={n_split}, buffer_to_c/2={c_len/2 - R_cut:5.2f} A")

print("\n=== 4. STOICHIOMETRY, FORMAL CHARGE & POLARITY ===")
Q_MAP = {"Li": +1, "P": +5, "S": -2, "Cl": -1}
Q = np.array([Q_MAP[el] for el in S], dtype=float)

def summarize_region(name, mask):
    idxs = np.where(mask)[0]
    cnt = {el: int((mask & (S == el)).sum()) for el in ["Li", "P", "S", "Cl"]}
    s_tet = sum(1 for i in idxs if S[i] == "S" and i in bonded_s)
    s_free = cnt["S"] - s_tet
    q_tot = int(Q[mask].sum())
    zmin = float(z[mask].min()) if len(idxs) else float('nan')
    zmax = float(z[mask].max()) if len(idxs) else float('nan')
    print(f"  {name:30s}: N={len(idxs):3d} | Li={cnt['Li']:2d} P={cnt['P']:2d} S={cnt['S']:2d} (tet={s_tet:2d}, free={s_free:2d}) Cl={cnt['Cl']:2d} | Q_formal={q_tot:+3d} | z=[{zmin:6.3f}, {zmax:6.3f}]")

summarize_region("Full cell", np.ones(N, bool))
summarize_region("Bottom freed (z < 8)", bot_mask)
summarize_region("Top freed (z > c-8)", top_mask)
summarize_region("Union freed (58 atoms)", freed_mask)
summarize_region("Middle lateral (8 <= z <= c-8)", ~freed_mask)
summarize_region("Lower half (z < c/2)", z < c_len/2)
summarize_region("Upper half (z >= c/2)", z >= c_len/2)

z_mid = c_len / 2.0
p_z_intact = float(np.sum(Q * (z - z_mid)))
print(f"\nTotal formal charge Q = {Q.sum():.1f} e")
print(f"Open-slab formal dipole p_z = sum q_i (z_i - c/2) = {p_z_intact:+.6f} e*A")
print(f"  (= {p_z_intact / area:+.6f} e/A; vacuum potential step = {p_z_intact / area * 18.095128:.4f} V)")
p_lo = float(np.sum(Q[z < z_mid] * (z[z < z_mid] - z_mid/2)))
p_hi = float(np.sum(Q[z >= z_mid] * (z[z >= z_mid] - 3*z_mid/2)))
print(f"Lower-half (z < c/2) formal charge = {Q[z<z_mid].sum():+.1f} e, local dipole = {p_lo:+.4f} e*A")
print(f"Upper-half (z >= c/2) formal charge = {Q[z>=z_mid].sum():+.1f} e, local dipole = {p_hi:+.4f} e*A")

print(f"\nBuffer thickness between 8 A boundary and z=c/2 ({z_mid:.4f} A):")
print(f"  z=8.0 to c/2:       {z_mid - 8.0:.4f} A")
print(f"  c/2 to z=c-8.0:     {(c_len - 8.0) - z_mid:.4f} A")
z_lat = z[~freed_mask]
print(f"  Lateral z range:    [{z_lat.min():.4f}, {z_lat.max():.4f}] A (span {z_lat.max()-z_lat.min():.4f} A)")
near_mid = np.where(np.abs(z - z_mid) < 3.0)[0]
print(f"  Atoms within 3 A of z=c/2 ({z_mid:.3f} A):")
for idx in near_mid[np.argsort(z[near_mid])]:
    print(f"    {S[idx]:2s}#{idx:3d}: z={z[idx]:8.4f} (dz from c/2 = {z[idx]-z_mid:+.4f} A)")
near_edge = np.where((z < 3.0) | (z > c_len - 3.0))[0]
print(f"  Atoms within 3 A of edge GB (z=0 or z=c={c_len:.3f} A):")
for idx in near_edge[np.argsort(np.where(z[near_edge] > z_mid, z[near_edge] - c_len, z[near_edge]))]:
    z_rel = z[idx] - c_len if z[idx] > z_mid else z[idx]
    print(f"    {S[idx]:2s}#{idx:3d}: z={z[idx]:8.4f} (z_rel to 0/c = {z_rel:+.4f} A)")
