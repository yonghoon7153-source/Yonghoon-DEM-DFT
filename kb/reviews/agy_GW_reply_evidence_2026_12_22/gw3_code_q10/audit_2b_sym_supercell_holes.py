import json, itertools, math, sys
import numpy as np
from pathlib import Path
from ase.io import read
from scipy.spatial import Delaunay

ROOT = Path('/tmp/gw_review_cd0a03148')
OUT_DIR = Path('/tmp/gw_probe_3')

atoms = read(str(ROOT / 'db/structures/comp1_V0_k444.cif'))
cell = atoms.cell.array
syms = np.array(atoms.get_chemical_symbols())
frac = atoms.get_scaled_positions() % 1.0

def pbc_dist(f, others, c=cell):
    d = others - f
    return np.linalg.norm((d - np.round(d)) @ c, axis=1)

by = {e: frac[syms == e] for e in ('Li', 'P', 'S', 'Cl')}
shifts = np.array(list(itertools.product((-1, 0, 1), repeat=3)))
pts = (np.vstack([by['S'], by['Cl']])[:, None, :] + shifts[None]).reshape(-1, 3) @ cell
inv = np.linalg.inv(cell)
holes = []
for tet in Delaunay(pts).simplices:
    v = pts[tet]
    m = 2 * (v[1:] - v[0])
    if abs(np.linalg.det(m)) < 1e-6: continue
    f = np.linalg.solve(m, (v[1:] ** 2).sum(1) - (v[0] ** 2).sum()) @ inv
    if np.all(f >= -1e-6) and np.all(f < 1 - 1e-6):
        holes.append(f)
empty = np.array([f for f in holes if pbc_dist(f, by['Li']).min() >= 2.0 and pbc_dist(f, by['P']).min() >= 2.6])
lattice = np.vstack([by['Li'], empty])

# 1. Check empty-empty pairwise distance spectrum near ADD_GAP = 2.0 Å!
pair_dists = sorted([
    float(pbc_dist(empty[i], empty[[j]])[0])
    for i in range(len(empty)) for j in range(i+1, len(empty))
])
near_gap = [round(d, 5) for d in pair_dists if 1.6 <= d <= 2.5]
print("=== EMPTY-EMPTY PAIR DISTANCES IN [1.6, 2.5] Å ===")
print(f"Total pairs={len(pair_dists)}, count<2.0={sum(d<2.0 for d in pair_dists)}, count in [1.9,2.1]={sum(1.9<=d<=2.1 for d in pair_dists)}")
# print unique rounded clusters
clusters = []
for d in near_gap:
    if not clusters or d - clusters[-1][-1] > 0.01:
        clusters.append([d])
    else:
        clusters[-1].append(d)
for cl in clusters:
    print(f"  count={len(cl):3d}: min={min(cl):.5f} Å, max={max(cl):.5f} Å")

# 2. Exact algebraic space group check!
# The lattice translations in our 16 ops are (0,0,0), (0,1/2,1/2), (1/2,0,1/2), (1/2,1/2,0) -> FCC lattice!
# Point group generators (in cubic axes x,y,z):
#   C2x = diag(1, -1, -1)
#   m1  = [[1,0,0],[0,0,1],[0,1,0]] (mirror plane y - z = 0, normal [0, 1, -1])
#   m2  = [[1,0,0],[0,0,-1],[0,-1,0]] (mirror plane y + z = 0, normal [0, 1, 1])
# Let's transform to the orthorhombic standard basis aligned with the mirror normals!
#   a_orth = [0, 1/2, 1/2] (length a/sqrt(2) = 7.110 Å, along mirror plane m1!)
#   b_orth = [0, 1/2, -1/2] (length a/sqrt(2) = 7.110 Å, along mirror plane m2!)
#   c_orth = [1, 0, 0] (length a = 10.055 Å, polar axis!)
# Express fcc translations in (a_orth, b_orth, c_orth):
#   (0, 1/2, 1/2)  = (1, 0, 0) -> primitive translation!
#   (0, 1/2, -1/2) = (0, 1, 0) -> primitive translation!
#   (1/2, 0, 1/2)  = (1/2, -1/2, 1/2) -> BODY-CENTERING (1/2, 1/2, 1/2)!!
#   (1/2, 1/2, 0)  = (1/2, 1/2, 1/2)  -> BODY-CENTERING!!
# Let's check the mirror planes in this orthorhombic basis (u, v, w):
#   x_cub = w, y_cub = (u+v)/2, z_cub = (u-v)/2
#   m1 (swaps y,z): (u, v, w) -> (u, -v, w) -> mirror perpendicular to b_orth! (translation = 0!)
#   m2 (y->-z, z->-y): (u, v, w) -> (-u, v, w) -> mirror perpendicular to a_orth! (translation = 0!)
#   C2x (y->-y, z->-z): (u, v, w) -> (-u, -v, w) -> 2-fold rotation along c_orth!
# Wait: BOTH mirrors have translation 0 (true mirrors m, NOT glides)! And the lattice is I-centered (body-centered orthorhombic)!
# Therefore, the EXACT crystallographic space group is **Imm2 (IT No. 44)** (body-centered orthorhombic polar subgroup of F-43m, with Z_prim = 2, conventional I-cell = 26 atoms, and our 52-atom pseudo-cubic cell = 2x I-cell with c_orth along cubic x and a_orth, b_orth along [011], [01-1])!!
# Wait: verify whether all 16 ops preserve exact Imm2 with zero glide!
print("\n=== EXACT SPACE GROUP VERIFICATION: Imm2 (IT No. 44) ===")
B_orth = np.array([
    [0.0, 0.5, 0.5],
    [0.0, 0.5, -0.5],
    [1.0, 0.0, 0.0],
]) # rows are a_orth, b_orth, c_orth in cubic fractional coords
print("Orthorhombic cell lengths (Å):", [round(float(np.linalg.norm(v @ cell)), 5) for v in B_orth])
print("Orthorhombic angles (deg):", [
    round(float(np.degrees(np.arccos(np.dot(B_orth[i]@cell, B_orth[j]@cell)/(np.linalg.norm(B_orth[i]@cell)*np.linalg.norm(B_orth[j]@cell))))), 4)
    for i, j in [(1,2),(0,2),(0,1)]
])
print("Det(B_orth) (volume ratio I-cell / 52-atom cell):", abs(np.linalg.det(B_orth)), "-> atoms per conventional Imm2 cell =", int(round(52 * abs(np.linalg.det(B_orth)))))

# Verify Burnside's Lemma on ALL 10 orbit counts independently!
def image(rot, t, x, tol):
    out = [int(d.argmin()) if (d := pbc_dist(y, x)).min() <= tol else -1 for y in (x @ rot.T + t) % 1]
    return out if -1 not in out and len(set(out)) == len(x) else None

ops = []
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        rot = np.zeros((3, 3))
        for i, j in enumerate(perm): rot[i, j] = sg[i]
        for c in by['Cl']:
            t = (c - rot @ by['Cl'][0]) % 1.0
            if all(image(rot, t, by[e], 0.2) for e in ('Cl', 'P', 'S', 'Li')):
                ops.append((image(rot, t, lattice, 0.4), image(rot, t, by['P'], 0.2)))

# Check group closure!
g0_set = {tuple(g[0]) for g in ops}
closed = all(tuple(g1[0][g2[0][i]] for i in range(len(lattice))) in g0_set for g1 in ops for g2 in ops)
print(f"\nGroup of {len(ops)} ops closed under composition? {closed}")

# Burnside's lemma exact fixed-point counting for all 10 config types!
def cycle_lengths(perm, subset):
    rem = set(subset)
    lens = []
    while rem:
        x = min(rem)
        L = 0
        while x in rem:
            rem.remove(x)
            x = perm[x]
            L += 1
        lens.append(L)
    return lens

def coeff_xk(cycle_lens, k):
    # number of subsets of size k fixed by perm = coeff of x^k in prod (1 + x^L)
    poly = [0] * (k + 1)
    poly[0] = 1
    for L in cycle_lens:
        for i in range(k, L - 1, -1):
            poly[i] += poly[i - L]
    return poly[k]

G = len(ops)
burnside = {}
for q in (1, 2, 3, 4):
    tot_fix = 0
    for g0, g1 in ops:
        for m in range(24):
            if g0[m] != m: continue
            cl = cycle_lengths(g0, [x for x in range(24) if x != m])
            tot_fix += coeff_xk(cl, q - 1)
    assert tot_fix % G == 0
    burnside[f'Li{q}'] = tot_fix // G

e_idx = list(range(24, len(lattice)))
far_pairs = {(i, j) for i in e_idx for j in e_idx if i < j and pbc_dist(lattice[i], lattice[[j]])[0] >= 2.0}
# Check if far_pairs is invariant under all 16 ops!
far_invariant = all(
    tuple(sorted((g0[i], g0[j]))) in far_pairs
    for g0, _ in ops for (i, j) in far_pairs
)
print(f"P3 far_pairs (len={len(far_pairs)}) strictly invariant under all 16 ops? {far_invariant}")

for name, k_val, mode in [('P3', 2, 'far'), ('P4', 1, 'emp'), ('P5', 0, 'emp'), ('P6', 1, 'li'), ('P7', 2, 'li')]:
    tot_fix = 0
    for g0, g1 in ops:
        n_p_fix = sum(1 for p in range(4) if g1[p] == p)
        if n_p_fix == 0: continue
        if mode == 'far':
            n_sub = sum(1 for (i, j) in far_pairs if {g0[i], g0[j]} == {i, j})
        elif mode == 'emp':
            n_sub = coeff_xk(cycle_lengths(g0, e_idx), k_val)
        else:
            n_sub = coeff_xk(cycle_lengths(g0, range(24)), k_val)
        tot_fix += n_p_fix * n_sub
    assert tot_fix % G == 0
    burnside[name] = tot_fix // G

# host_move: (v in Li, c in empty)
tot_fix = 0
for g0, _ in ops:
    n_v = sum(1 for v in range(24) if g0[v] == v)
    n_c = sum(1 for c in e_idx if g0[c] == c)
    tot_fix += n_v * n_c
assert tot_fix % G == 0
burnside['호스트_Li_하나_옮김'] = tot_fix // G

print("\n=== BURNSIDE'S LEMMA EXACT ORBIT COUNTS ===")
print(json.dumps(burnside, ensure_ascii=False, indent=2))

# 3. Compare 104-atom supercells: 2x1x1 vs 1x2x1 vs 1x1x2!
print("\n=== 104-ATOM SUPERCELL SYMMETRY COMPARISON (2x1x1 vs 1x2x1 vs 1x1x2) ===")
sc_summary = {}
for rep in [(2,1,1), (1,2,1), (1,1,2)]:
    sc = atoms.repeat(rep)
    sc_cell = sc.cell.array
    sc_fr = sc.get_scaled_positions() % 1.0
    sc_sy = np.array(sc.get_chemical_symbols())
    sc_by = {e: sc_fr[sc_sy == e] for e in ('Li', 'P', 'S', 'Cl')}
    # find symmetries of supercell (preserving its lattice vectors)
    # Candidate rotations are signed permutations preserving cell lengths!
    par = sc.cell.cellpar()[:3]
    sc_ops = []
    for perm in itertools.permutations(range(3)):
        if any(abs(par[i] - par[perm[i]]) > 1e-3 for i in range(3)):
            continue
        for sg in itertools.product((1, -1), repeat=3):
            rot = np.zeros((3, 3))
            for i, j in enumerate(perm): rot[i, j] = sg[i]
            # in fractional coords of non-cubic orthorhombic box, rot_frac = diag(1/par) @ rot_cart @ diag(par)
            # since par[i] == par[perm[i]], rot_frac == rot!
            for c in sc_by['Cl']:
                t = (c - rot @ sc_by['Cl'][0]) % 1.0
                ok = True
                for e in ('Cl', 'P', 'S', 'Li'):
                    pts_e = sc_by[e]
                    mapped = (pts_e @ rot.T + t) % 1.0
                    # check bijective within 0.2 Å
                    dmat = np.linalg.norm(((pts_e[None,:,:] - mapped[:,None,:] + 0.5)%1.0 - 0.5) @ sc_cell, axis=2)
                    if dmat.min(axis=1).max() > 0.2:
                        ok = False; break
                if ok:
                    sc_ops.append((rot.astype(int).tolist(), t.tolist()))
    # Check distinct P-substitution sites (P5 -> 1) and distinct Li-substitution sites (Li1 -> ?)
    # Also check point group order!
    pg = {tuple(tuple(r) for r in op[0]) for op in sc_ops}
    # Check nearest M-M image distances along polar x vs y,z
    sc_summary[f"{rep[0]}x{rep[1]}x{rep[2]}"] = {
        'cell_lengths_A': [round(float(x), 4) for x in par],
        'n_sym_ops': len(sc_ops),
        'point_group_order': len(pg),
        'polar_x_image_dist_A': round(float(par[0]), 4),
        'perp_yz_image_dists_A': [round(float(par[1]), 4), round(float(par[2]), 4)],
    }
    print(f"  {rep[0]}x{rep[1]}x{rep[2]}: cell={[round(float(x),3) for x in par]} | n_sym_ops={len(sc_ops)} | point_group_order={len(pg)} | polar_x_dist={par[0]:.3f} Å")

# 4. Also check mixing entropy if host Li (24/52 occupied) is treated as disordered vs frozen!
K_B = 8.617333e-5; T = 823
def s_bin(N, *parts):
    return N*math.log(N) - sum(p*math.log(p) for p in parts if p)
s_host_52 = s_bin(52, 24, 28) # host disordered over all 52 (24 Li + 28 empty) sites
print("\n=== MIXING ENTROPY: FROZEN HOST (card) vs DISORDERED 52-SITE LI SUBLATTICE (delta S = S_doped - S_host) ===")
for site, qs in (('Li', (1,2,3,4)), ('P', (3,4,5,6,7))):
    for q in qs:
        # card model
        if site == 'Li':
            card_ts = K_B * T * s_bin(24, 1, q-1, 24-q)
            # 52-site model: 1 M, 24-q Li, 28+q-1 empty on 52 sites -> minus host (24 Li, 28 empty on 52)
            dis_ts = K_B * T * (s_bin(52, 1, 24-q, 28+q-1) - s_host_52)
        else:
            add = 5 - q
            card_ts = K_B * T * (s_bin(4, 1, 3) + (s_bin(28, add, 28-add) if add >= 0 else s_bin(24, -add, 24+add)))
            # 52-site model: 1 M on 4 P sites + (24+add) Li and (28-add) empty on 52 sites -> minus host
            dis_ts = K_B * T * (s_bin(4, 1, 3) + s_bin(52, 24+add, 28-add) - s_host_52)
        print(f"  {site}{q}: card_TS={card_ts:+.3f} eV | disordered_52_deltaTS={dis_ts:+.3f} eV | diff={dis_ts - card_ts:+.3f} eV")

# 5. Test silent holes in htcs_designs.py check() directly (in-memory mutated copies, read-only)!
sys.path.insert(0, str(ROOT / 'tools/space'))
import htcs_designs as hd
card = hd.read_json(hd.CARD)
des = hd.read_json(hd.OUT)

def test_mut(desc, mut_fn):
    c = json.loads(json.dumps(card))
    mut_fn(c)
    try:
        res = hd.check(c, des)
        print(f"  [{desc}]: check() returned {res}")
    except Exception as ex:
        print(f"  [{desc}]: check() CRASHED with {type(ex).__name__}: {ex}")

print("\n=== REPRODUCING SILENT HOLES IN htcs_designs.py check() ===")
MKEY = hd.MACHINE
test_mut("baseline untouched", lambda c: None)
test_mut("corrupt thresholds.G1_host to 999.0", lambda c: c[MKEY]['thresholds'].__setitem__('G1_host_eV_per_cell', 999.0))
test_mut("corrupt thresholds.T_mix_K to 9999", lambda c: c[MKEY]['thresholds'].__setitem__('T_mix_K', 9999))
test_mut("corrupt thresholds.void_Li_A to 9.9", lambda c: c[MKEY]['thresholds'].__setitem__('void_Li_A', 9.9))
test_mut("corrupt caps_gpu_h.total to 1 (vs 30+60)", lambda c: c[MKEY]['caps_gpu_h'].__setitem__('total', 1))
test_mut("delete geometry & TS_eV_per_M & shape & sealed_exact", lambda c: [c[MKEY].pop(k) for k in ('geometry','TS_eV_per_M','shape','sealed_exact')])
test_mut("delete geometry ONLY (keep TS_eV_per_M)", lambda c: c[MKEY].pop('geometry'))
test_mut("delete counts['후보_자격'] and G4['best_u_charge_only']", lambda c: (c[MKEY]['counts'].pop('후보_자격'), c[MKEY]['G4'].pop('best_u_charge_only')))
test_mut("corrupt prose 2-3 control Ag1 -> '거의 안 녹음'", lambda c: c['2-3_대조_라벨 (실험 · 결과 전 봉인)']['라벨'][0].__setitem__('등급', '거의 안 녹음'))
test_mut("corrupt prose 1b host sha256 to 0000", lambda c: c['1b_설계_선언'].__setitem__('host', 'sha256 0000000000000000'))
test_mut("corrupt designs['inputs'] sha256", lambda c: None)
d_mut = json.loads(json.dumps(des))
d_mut['inputs'][hd.S6] = '0'*64
print(f"  [corrupt designs['inputs'] S6 sha256 to 0000...]: check() returned {hd.check(card, d_mut)}")

(OUT_DIR / 'audit_2b_sym_supercell_holes.json').write_text(json.dumps({
    'burnside': burnside,
    'far_invariant': far_invariant,
    'supercells': sc_summary,
    'group_closed': closed,
}, ensure_ascii=False, indent=2), encoding='utf-8')
