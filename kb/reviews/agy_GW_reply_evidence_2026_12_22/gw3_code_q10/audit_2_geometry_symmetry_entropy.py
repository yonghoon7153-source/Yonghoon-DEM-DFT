import json, itertools, math
import numpy as np
from pathlib import Path
from ase.io import read
from scipy.spatial import Delaunay

ROOT = Path('/tmp/gw_review_cd0a03148')
OUT_DIR = Path('/tmp/gw_probe_3')
OUT_DIR.mkdir(parents=True, exist_ok=True)

cif_path = ROOT / 'db/structures/comp1_V0_k444.cif'
atoms = read(str(cif_path))
cell = atoms.cell.array
cellpar = atoms.cell.cellpar()
syms = np.array(atoms.get_chemical_symbols())
frac = atoms.get_scaled_positions() % 1.0

print("=== CELL & COMPOSITION ===")
print("cellpar:", cellpar.tolist())
print("volume:", atoms.get_volume(), "V/atom:", atoms.get_volume()/len(atoms))
print("counts:", {e: int(np.sum(syms == e)) for e in sorted(set(syms))})

# 1. Check space group with spglib and pymatgen if available
sg_results = {}
try:
    import spglib
    cell_tuple = (cell, frac, atoms.get_atomic_numbers())
    for symprec in [1e-5, 1e-4, 1e-3, 1e-2, 0.05, 0.1, 0.2, 0.5]:
        ds = spglib.get_symmetry_dataset(cell_tuple, symprec=symprec)
        if ds is not None:
            sg_results[str(symprec)] = {
                'international': ds.international if hasattr(ds, 'international') else ds['international'],
                'number': int(ds.number if hasattr(ds, 'number') else ds['number']),
                'hall': ds.hall if hasattr(ds, 'hall') else ds['hall'],
                'n_ops': len(ds.rotations if hasattr(ds, 'rotations') else ds['rotations']),
                'wyckoffs_by_el': {
                    e: dict(zip(*np.unique(np.array(ds.wyckoffs if hasattr(ds, 'wyckoffs') else ds['wyckoffs'])[syms == e], return_counts=True)))
                    for e in ('Li', 'P', 'S', 'Cl')
                }
            }
            # convert numpy int64
            for e in sg_results[str(symprec)]['wyckoffs_by_el']:
                sg_results[str(symprec)]['wyckoffs_by_el'][e] = {k: int(v) for k, v in sg_results[str(symprec)]['wyckoffs_by_el'][e].items()}
except Exception as ex:
    sg_results['spglib_error'] = str(ex)

print("\n=== SPGLIB SPACE GROUP vs SYMPREC ===")
print(json.dumps(sg_results, ensure_ascii=False, indent=2))

# 2. Inspect exact symmetry operations (cubic candidate search as in htcs_designs.py AND general check)
def pbc_dist(f, others):
    d = others - f
    return np.linalg.norm((d - np.round(d)) @ cell, axis=1)

by = {e: frac[syms == e] for e in ('Li', 'P', 'S', 'Cl')}

# Check P-S distances (PS4 tetrahedra) vs free S vs Cl
print("\n=== S / Cl SITE CLASSIFICATION (4a / 4c / 4d / PS4) ===")
ps_dists = []
for i, sf in enumerate(by['S']):
    d = pbc_dist(sf, by['P'])
    ps_dists.append((i, float(d.min()), int(d.argmin())))
bonded_S = [x for x in ps_dists if x[1] < 2.5]
free_S = [x for x in ps_dists if x[1] >= 2.5]
print(f"Bonded S (d(P-S) < 2.5): count={len(bonded_S)}, min={min(x[1] for x in bonded_S):.4f}, max={max(x[1] for x in bonded_S):.4f}")
print(f"Free S   (d(P-S) >= 2.5): count={len(free_S)}, min={min(x[1] for x in free_S):.4f}, max={max(x[1] for x in free_S):.4f}")
for i, cf in enumerate(by['Cl']):
    d = pbc_dist(cf, by['P'])
    print(f"  Cl{i+1} frac={np.round(cf, 5).tolist()} min_d_P={d.min():.4f} Å")
for idx, dmin, _ in free_S:
    print(f"  Free S{idx+1} frac={np.round(by['S'][idx], 5).tolist()} min_d_P={dmin:.4f} Å")

# Shift origin so P4 (at ~0.50745, 0, 0) or Cl1 is at (0,0,0) to see 4a vs 4c vs 4d!
# Ideal F-43m: 4a = (0,0,0)+fcc, 4b = (0.5,0.5,0.5)+fcc (P), 4c = (0.25,0.25,0.25)+fcc, 4d = (0.75,0.75,0.75)+fcc
p_shift = by['P'][0] - np.array([0.5, 0.5, 0.5])
print("\nRelative to P1 at ideal 4b (0.5, 0.5, 0.5):")
print("  P frac shifted:", np.round((by['P'] - p_shift) % 1.0, 4).tolist())
print("  Cl frac shifted:", np.round((by['Cl'] - p_shift) % 1.0, 4).tolist())
print("  Free S frac shifted:", np.round((by['S'][[x[0] for x in free_S]] - p_shift) % 1.0, 4).tolist())
# Compute displacement of Cl from 4a (0.5,0,0) and Free S from 4c (0.75,0.75,0.75) or 4d (0.25,0.25,0.25)
cl_rel = (by['Cl'] - p_shift) % 1.0
fs_rel = (by['S'][[x[0] for x in free_S]] - p_shift) % 1.0
# Check nearest ideal 4a = {(0,0,0),(0,0.5,0.5),(0.5,0,0.5),(0.5,0.5,0)}
ideal_4a = np.array([[0,0,0],[0,0.5,0.5],[0.5,0,0.5],[0.5,0.5,0]])
ideal_4c = (ideal_4a + 0.25) % 1.0
ideal_4d = (ideal_4a + 0.75) % 1.0
print("  Cl min dist to ideal 4a (Å):", [round(float(pbc_dist(f, ideal_4a).min()), 4) for f in cl_rel])
print("  Cl min dist to ideal 4c (Å):", [round(float(pbc_dist(f, ideal_4c).min()), 4) for f in cl_rel])
print("  Cl min dist to ideal 4d (Å):", [round(float(pbc_dist(f, ideal_4d).min()), 4) for f in cl_rel])
print("  Free S min dist to ideal 4a (Å):", [round(float(pbc_dist(f, ideal_4a).min()), 4) for f in fs_rel])
print("  Free S min dist to ideal 4c (Å):", [round(float(pbc_dist(f, ideal_4c).min()), 4) for f in fs_rel])
print("  Free S min dist to ideal 4d (Å):", [round(float(pbc_dist(f, ideal_4d).min()), 4) for f in fs_rel])

# Check which axis is unique in the 16 symmetry ops!
def image(rot, t, x, tol):
    out = [int(d.argmin()) if (d := pbc_dist(y, x)).min() <= tol else -1 for y in (x @ rot.T + t) % 1]
    return out if -1 not in out and len(set(out)) == len(x) else None

ops_detail = []
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        rot = np.zeros((3, 3))
        for i, j in enumerate(perm):
            rot[i, j] = sg[i]
        for c in by['Cl']:
            t = (c - rot @ by['Cl'][0]) % 1.0
            if all(image(rot, t, by[e], 0.2) for e in ('Cl', 'P', 'S', 'Li')):
                max_err = max(
                    max(pbc_dist(y, by[e]).min() for y in (by[e] @ rot.T + t) % 1)
                    for e in ('Cl', 'P', 'S', 'Li')
                )
                ops_detail.append((rot, t, max_err))

print(f"\n=== EXACT CUBIC-SUBGROUP SYMMETRY OPS FOUND: {len(ops_detail)} ===")
rot_mats = []
for idx, (rot, t, err) in enumerate(ops_detail):
    r_int = rot.astype(int).tolist()
    if r_int not in rot_mats:
        rot_mats.append(r_int)
    print(f"  op {idx:2d}: det={int(round(np.linalg.det(rot))):+d} rot_diag/perm={r_int} t={np.round(t,3).tolist()} max_err={err:.5f} Å")
print(f"Distinct point-group rotations ({len(rot_mats)}):")
for rm in rot_mats:
    print(" ", rm)

# Check whether axes x, y, z are equivalent under the point group!
axis_images = {ax: set() for ax in range(3)}
for rm in rot_mats:
    R = np.array(rm)
    for ax in range(3):
        v = np.zeros(3); v[ax] = 1
        img = tuple(int(x) for x in (R @ v))
        axis_images[ax].add(img)
print("\nAxis orbits under host point group (0=x, 1=y, 2=z):")
for ax, imgs in axis_images.items():
    print(f"  axis {ax} -> {sorted(imgs)}")

# Check 104-atom supercells: 2x1x1 vs 1x2x1 vs 1x1x2!
# Under the host point group, does ANY op map x-axis to y or z?
x_to_yz = any(img[0] == 0 for img in axis_images[0])
y_to_z = any(img[2] != 0 for img in axis_images[1])
print(f"Can x map to y or z? {x_to_yz}  |  Can y map to z? {y_to_z}")
# Also check exact lattice-direction equivalence for 104-atom supercell (2x1x1 vs 1x2x1 vs 1x1x2)
# Compute minimum image distances of M-M along x, y, z and check local dipole/polar axis!
print("Dipole-like P->Cl mean vector (Å):", np.mean([((c - by['P'][np.argmin(pbc_dist(c, by['P']))] + 0.5)%1 - 0.5) @ cell for c in by['Cl']], axis=0))

# 3. Independently verify Delaunay holes (136) and empty sites (28) and check for near-duplicates / boundary artifacts!
shifts = np.array(list(itertools.product((-1, 0, 1), repeat=3)))
pts = (np.vstack([by['S'], by['Cl']])[:, None, :] + shifts[None]).reshape(-1, 3) @ cell
inv = np.linalg.inv(cell)
holes = []
for tet in Delaunay(pts).simplices:
    v = pts[tet]
    m = 2 * (v[1:] - v[0])
    if abs(np.linalg.det(m)) < 1e-6:
        continue
    f = np.linalg.solve(m, (v[1:] ** 2).sum(1) - (v[0] ** 2).sum()) @ inv
    if np.all(f >= -1e-6) and np.all(f < 1 - 1e-6):
        holes.append(f)
holes = np.array(holes)
print(f"\n=== DELAUNAY HOLES: {len(holes)} ===")
# Check pairwise distances among all 136 holes!
h_min_d = []
for i in range(len(holes)):
    ds = pbc_dist(holes[i], holes)
    ds[i] = 999.0
    h_min_d.append(float(ds.min()))
print(f"Min pairwise dist among 136 holes: min={min(h_min_d):.5f} Å, median={np.median(h_min_d):.5f} Å, count<0.5Å={sum(d<0.5 for d in h_min_d)}, count<1.0Å={sum(d<1.0 for d in h_min_d)}")

# Check empty site cutoff sensitivity!
print("\n=== EMPTY SITE CUTOFF SENSITIVITY ===")
for v_li in [1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4]:
    cnt = sum(1 for f in holes if pbc_dist(f, by['Li']).min() >= v_li and pbc_dist(f, by['P']).min() >= 2.6)
    print(f"  VOID_LI={v_li:.1f}, VOID_P=2.6 -> n_empty = {cnt}")
for v_p in [2.0, 2.2, 2.4, 2.5, 2.6, 2.7, 2.8, 3.0, 3.2]:
    cnt = sum(1 for f in holes if pbc_dist(f, by['Li']).min() >= 2.0 and pbc_dist(f, by['P']).min() >= v_p)
    print(f"  VOID_LI=2.0, VOID_P={v_p:.1f} -> n_empty = {cnt}")

empty = np.array([f for f in holes if pbc_dist(f, by['Li']).min() >= 2.0 and pbc_dist(f, by['P']).min() >= 2.6])
print(f"\n=== 28 EMPTY SITES ANALYSIS (n={len(empty)}) ===")
e_min_d = []
e_pairs_lt_2 = []
for i in range(len(empty)):
    ds = pbc_dist(empty[i], empty)
    ds[i] = 999.0
    e_min_d.append(float(ds.min()))
    for j in range(i+1, len(empty)):
        if ds[j] < 2.0:
            e_pairs_lt_2.append((i, j, float(ds[j])))
print(f"Min pairwise dist among 28 empty sites: min={min(e_min_d):.5f} Å, max_nn={max(e_min_d):.5f} Å")
print(f"Empty pairs with dist < 2.0 Å (excluded by ADD_GAP): {len(e_pairs_lt_2)} out of {math.comb(len(empty), 2)} total pairs")
print(f"Valid P3 empty pairs (dist >= 2.0 Å): {math.comb(len(empty), 2) - len(e_pairs_lt_2)} vs comb(28,2)={math.comb(28,2)}")
# Check distance of 28 empty sites to Li, P, S, Cl
for el in ('Li', 'P', 'S', 'Cl'):
    ds = [float(pbc_dist(f, by[el]).min()) for f in empty]
    print(f"  28 empty -> nearest {el}: min={min(ds):.4f} Å, max={max(ds):.4f} Å")

# Check orbits of Li (24), P (4), empty (28) under the 16 ops!
lattice = np.vstack([by['Li'], empty])
ops_perm = [(image(rot, t, lattice, 0.4), image(rot, t, by['P'], 0.2)) for rot, t, _ in ops_detail]
def get_orbits_single(indices, perm_idx):
    rem = set(indices)
    orbs = []
    while rem:
        x = min(rem)
        orb = sorted({g[perm_idx][x] for g in ops_perm})
        orbs.append(orb)
        rem -= set(orb)
    return orbs

li_orbs = get_orbits_single(range(24), 0)
p_orbs = get_orbits_single(range(4), 1)
emp_orbs = get_orbits_single(range(24, len(lattice)), 0)
print(f"\nSite orbits under 16 symmetry ops:")
print(f"  Li ({len(li_orbs)} orbits): {[len(o) for o in li_orbs]}")
print(f"  P  ({len(p_orbs)} orbits): {[len(o) for o in p_orbs]}")
print(f"  Empty ({len(emp_orbs)} orbits): {[len(o) for o in emp_orbs]}")
# Check exact symmetry deviation on empty sites!
emp_max_sym_err = max(
    max(pbc_dist(y, empty).min() for y in (empty @ rot.T + t) % 1)
    for rot, t, _ in ops_detail
)
print(f"  Max symmetry error on 28 empty sites: {emp_max_sym_err:.5f} Å (code tol=0.4 Å)")

# 4. Compare Stirling mix_ts vs exact discrete ln(W) AND check P3 ADD_GAP exclusion!
K_B = 8.617333e-5
T = 823
n_far = math.comb(28, 2) - len(e_pairs_lt_2)
def stirling_ts(site, q, n_empty=28):
    def s(n, *part):
        return n * math.log(n) - sum(p * math.log(p) for p in part if p)
    if site == 'Li':
        k = s(24, 1, q-1, 24-q)
    else:
        add = 5 - q
        k = s(4, 1, 3) + (s(n_empty, add, n_empty-add) if add >= 0 else s(24, -add, 24+add))
    return K_B * T * k

def exact_comb_ts(site, q, n_empty=28, exclude_close_p3=False):
    if site == 'Li':
        w = 24 * math.comb(23, q-1)
    else:
        add = 5 - q
        if add == 2 and exclude_close_p3:
            w = 4 * n_far
        elif add >= 0:
            w = 4 * math.comb(n_empty, add)
        else:
            w = 4 * math.comb(24, -add)
    return K_B * T * math.log(w), w

print("\n=== ENTROPY COMPARISON (eV / M at 823 K): Stirling (bulk x=1/4 limit) vs Exact Discrete ln(W_cell) ===")
ent_table = {}
for site, qs in (('Li', (1,2,3,4)), ('P', (3,4,5,6,7))):
    for q in qs:
        st = stirling_ts(site, q)
        ex, w = exact_comb_ts(site, q)
        extra = ""
        if site == 'P' and q == 3:
            ex_far, w_far = exact_comb_ts(site, q, exclude_close_p3=True)
            extra = f" | exact(far_only, W={w_far}): {ex_far:.4f}"
        print(f"  {site}{q}: Stirling={st:.4f} (round2={round(st,2):.2f}) | Exact_cell={ex:.4f} (W={w}){extra} | diff={st-ex:+.4f}")
        ent_table[f'{site}{q}'] = {'stirling': round(st,4), 'stirling_r2': round(st,2), 'exact_cell': round(ex,4), 'W': w}

# Check also symmetry-reduced distinct configurations count vs 16 ops:
# Burnside / sanity check!
out_data = {
    'cellpar': cellpar.tolist(),
    'volume': float(atoms.get_volume()),
    'spglib': sg_results,
    'n_ops_cubic_subgroup': len(ops_detail),
    'point_group_rotations': rot_mats,
    'x_maps_to_yz': x_to_yz,
    'y_maps_to_z': y_to_z,
    'n_holes': len(holes),
    'n_empty': len(empty),
    'empty_pairs_lt_2A': len(e_pairs_lt_2),
    'valid_p3_pairs': n_far,
    'li_orbit_sizes': [len(o) for o in li_orbs],
    'p_orbit_sizes': [len(o) for o in p_orbs],
    'empty_orbit_sizes': [len(o) for o in emp_orbs],
    'empty_max_sym_err_A': float(emp_max_sym_err),
    'entropy_table': ent_table,
}
(OUT_DIR / 'audit_2_geometry_symmetry_entropy.json').write_text(json.dumps(out_data, ensure_ascii=False, indent=2), encoding='utf-8')
