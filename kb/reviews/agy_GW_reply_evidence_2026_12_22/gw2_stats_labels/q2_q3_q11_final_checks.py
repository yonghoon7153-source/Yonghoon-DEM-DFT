import json, itertools
from collections import defaultdict
from fractions import Fraction
from math import factorial
import numpy as np
from ase.io import read
from ase.data import atomic_numbers

ROOT = '/tmp/gw_review_cd0a03148'

# 1. Pure geometry check on comp1_V0_k444.cif: how many distinct configs satisfy <= 4.5 A near M for Li3, Li4, P3, P7?
a = read(f'{ROOT}/db/structures/comp1_V0_k444.cif')
cell = a.cell.array
sy = np.array(a.get_chemical_symbols())
fr = a.get_scaled_positions() % 1
def dist(f, others):
    d = others - f
    return np.linalg.norm((d - np.round(d)) @ cell, axis=1)
by = {e: fr[sy == e] for e in ('Li', 'P', 'S', 'Cl')}
from scipy.spatial import Delaunay
shifts = np.array(list(itertools.product((-1, 0, 1), repeat=3)))
pts = (np.vstack([by['S'], by['Cl']])[:, None, :] + shifts[None]).reshape(-1, 3) @ cell
inv = np.linalg.inv(cell)
holes = []
for tet in Delaunay(pts).simplices:
    v = pts[tet]
    m = 2 * (v[1:] - v[0])
    if abs(np.linalg.det(m)) < 1e-6: continue
    f = np.linalg.solve(m, (v[1:]**2).sum(1) - (v[0]**2).sum()) @ inv
    if np.all(f >= -1e-6) and np.all(f < 1 - 1e-6):
        holes.append(f)
empty = np.array([f for f in holes if dist(f, by['Li']).min() >= 2.0 and dist(f, by['P']).min() >= 2.6])
li = by['Li']; n_li = len(li)
lattice = np.vstack([li, empty])

def image(rot, t, x, tol):
    out = [int(d.argmin()) if (d := dist(y, x)).min() <= tol else -1 for y in (x @ rot.T + t) % 1]
    return out if -1 not in out and len(set(out)) == len(x) else None
ops = []
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        rot = np.zeros((3, 3))
        for i, j in enumerate(perm): rot[i, j] = sg[i]
        for c in by['Cl']:
            t = c - rot @ by['Cl'][0]
            if all(image(rot, t, by[e], 0.2) for e in ('Cl', 'P', 'S', 'Li')):
                ops.append((image(rot, t, lattice, 0.4), image(rot, t, by['P'], 0.2)))

def count_orbits(confs, which):
    seen, reps = set(), []
    for c in confs:
        if c not in seen:
            reps.append(c)
            seen.update((g[which][c[0]], frozenset(g[0][x] for x in c[1])) for g in ops)
    return reps

e_idx = list(range(n_li, len(lattice)))
far = {(i, j) for i in e_idx for j in e_idx if i < j and dist(lattice[i], lattice[[j]])[0] >= 2.0}
combos = itertools.combinations

print("=== 1. GEOMETRY CHECK: HOW MANY DISTINCT CONFIGS HAVE ALL DEFECTS <= 4.5 A FROM M? ===")
for label, confs, which, src_pos in [
    ('Li3', ((m, frozenset(v)) for m in range(n_li) for v in combos([x for x in range(n_li) if x != m], 2)), 0, li),
    ('Li4', ((m, frozenset(v)) for m in range(n_li) for v in combos([x for x in range(n_li) if x != m], 3)), 0, li),
    ('P3',  ((p, frozenset(c)) for p in range(4) for c in sorted(far)), 1, by['P']),
    ('P7',  ((p, frozenset(c)) for p in range(4) for c in combos(range(n_li), 2)), 1, by['P']),
]:
    reps = count_orbits(confs, which)
    near_all = 0
    near_any = 0
    for m_idx, d_set in reps:
        ds = dist(src_pos[m_idx], lattice[list(d_set)])
        if np.all(ds <= 4.5): near_all += 1
        if np.any(ds <= 4.5): near_any += 1
    print(f"  {label}: total_distinct={len(reps):4d} | ALL defects <=4.5A: {near_all:3d} | ANY defect <=4.5A: {near_any:4d}")

# 2. Check what happens to wrong-reason descriptors (k_th, thermal_diff, |q-q_site|+c*Z) if Sn4 (Z=50, q=4, k_th=66.8) is added to GOOD!
print("\n=== 2. IMPACT OF ADDING Sn4 (SOLUBLE) AND/OR Ca2 (SOLUBLE) ON WRONG-REASON DESCRIPTORS & G4 ===")
K_TH = {'Ag1': 429, 'Mg2': 156, 'Si4': 149, 'Zn2': 116, 'Y3': 17.2, 'La3': 13.4, 'Nd3': 16.5, 'In3': 81.8, 'Ga3': 40.6, 'Sb5': 24.4, 'Ta5': 57.5, 'Al3': 237, 'Sn4': 66.8, 'Ca2': 201}
GOOD_BASE = ['Ag1', 'Mg2', 'Si4']
POOR = ['Zn2', 'Y3', 'La3', 'Nd3', 'In3', 'Ga3', 'Sb5', 'Ta5']

# Test k_th with Sn4 added to GOOD (Sn4 < Zn2, Y3, Ga3, In3 anti-Z!):
GOOD_SN = GOOD_BASE + ['Sn4']
HEAVY_SN = [('Ag1','Zn2'), ('Ag1','Y3'), ('Ag1','Ga3'), ('Sn4','Zn2'), ('Sn4','Y3'), ('Sn4','Ga3'), ('Sn4','In3')]
u_kth_sn = sum(1 for g in GOOD_SN for p in POOR if K_TH[p] > K_TH[g])
c_kth_sn = sum(1 for g, p in HEAVY_SN if K_TH[g] > K_TH[p])
print(f"  With Sn4 added as soluble:")
print(f"    thermal_conductivity: U={u_kth_sn}/32, anti-Z={c_kth_sn}/7 -> KILLED! (Sn4=66.8 < Zn2=116 & In3=81.8!)")
# Test |q-q_site| + c*Z with Sn4 added!
# Sn4 has |4-5|=1, Z=50 -> 1 + 50c. Sb5 has |5-5|=0, Z=51 -> 51c.
# So for Sn4 < Sb5, need 1 + 50c < 51c => c > 1!
# Meanwhile Ag1 has |1-1|=0, Z=47 -> 47c, and Zn2 has |2-1|=1, Z=30 -> 1 + 30c.
# For Ag1 < Zn2, need 47c < 1 + 30c => 17c < 1 => c < 1/17 = 0.0588!
# CONTRADICTION! c > 1 AND c < 0.0588 is IMPOSSIBLE!
# Let's check Sn4 < In3 (q=3, |3-1|=2, Z=49 -> 2+49c) and Sn4 < Sb5 (51c):
# Check across a fine grid of c in [0, 5] for E = |q-q_site| + c*Z!
def test_linear_qg_z(good_set, heavy_set, same_q_set, u_max):
    pass_c = []
    for c in np.linspace(0.0, 2.0, 2001):
        sc = {}
        for x in set(good_set) | set(POOR) | {'Al3'}:
            m, q = x[:-1], int(x[-1])
            qg = min([abs(q-1)] if q<=2 else [abs(q-5)] if q>=5 else [abs(q-1), abs(q-5)])
            sc[x] = qg + c * atomic_numbers[m]
        u = sum(1.0 if sc[b] < sc[g] else 0.5 if sc[b] == sc[g] else 0.0 for g in good_set for b in POOR)
        if u <= u_max and all(sc[g] < sc[b] for g, b in same_q_set) and all(sc[g] < sc[b] for g, b in heavy_set):
            pass_c.append(c)
    return pass_c

SAME_Q = [('Mg2','Zn2'), ('Al3','Y3'), ('Al3','La3'), ('Al3','Nd3'), ('Al3','In3'), ('Al3','Ga3')]
HEAVY_BASE = [('Ag1','Zn2'), ('Ag1','Y3'), ('Ag1','Ga3')]
pc_base = test_linear_qg_z(GOOD_BASE, HEAVY_BASE, SAME_Q, 3)
pc_sn = test_linear_qg_z(GOOD_SN, HEAVY_SN, SAME_Q, 4)
print(f"    |q-q_site| + c*Z passing c-range (CURRENT): [{min(pc_base):.4f}, {max(pc_base):.4f}] ({len(pc_base)}/2001 grid pts)")
print(f"    |q-q_site| + c*Z passing c-range (+Sn4, U<=4, 7 anti-Z): {len(pc_sn)} pts -> {'STILL PASSES: ' + str((min(pc_sn), max(pc_sn))) if pc_sn else 'COMPLETELY KILLED!'}")

# Wait: what if Sn4 < Sb5 is NOT in heavy_set (since Z(Sn)=50 < Z(Sb)=51), only U counts? Check why pc_sn is empty or not!
for c in [0.02, 0.03, 0.04, 0.05]:
    sc = {x: min([abs(int(x[-1])-1)] if int(x[-1])<=2 else [abs(int(x[-1])-5)] if int(x[-1])>=5 else [abs(int(x[-1])-1), abs(int(x[-1])-5)]) + c*atomic_numbers[x[:-1]] for x in set(GOOD_SN)|set(POOR)|{'Al3'}}
    u = sum(1 for g in GOOD_SN for p in POOR if sc[p] < sc[g])
    ch = sum(1 for g, p in HEAVY_SN if sc[g] < sc[p])
    print(f"      c={c:.2f}: U={u}/32, anti-Z={ch}/7 (Sn4={sc['Sn4']:.2f} vs Zn2={sc['Zn2']:.2f}, Ga3={sc['Ga3']:.2f}, Y3={sc['Y3']:.2f}, In3={sc['In3']:.2f}, Sb5={sc['Sb5']:.2f})")

# 3. Also test adding Ca2 (soluble, q=2, Z=20) + Sn4 (soluble, q=4, Z=50) -> exact IID prob!
def exact_gate_prob(good, poor, pairs, u_max):
    names = sorted(set(good) | set(poor) | {x for p in pairs for x in p})
    at = {n: i for i, n in enumerate(names)}
    need = defaultdict(int)
    for g, b in pairs: need[at[b]] |= 1 << at[g]
    goods_mask = sum(1 << at[g] for g in set(good))
    poors_set = {at[p] for p in poor}
    state = {0: {0: 1}}
    for _ in names:
        nxt = defaultdict(lambda: defaultdict(int))
        for mask, by_u in state.items():
            for i in range(len(names)):
                if (mask >> i) & 1 or (need[i] & ~mask): continue
                add = bin(goods_mask & ~mask).count('1') if i in poors_set else 0
                for u, k in by_u.items():
                    if u + add <= u_max:
                        nxt[mask | (1 << i)][u + add] += k
        state = nxt
    return Fraction(sum(sum(v.values()) for v in state.values()), factorial(len(names)))

# Check improved G4: +Ca2 (adds Ca2<Zn2 same-q!) +Sn4 (adds 4 anti-Z pairs!), with U<=4 (out of 40 pairs = 5x8)
GOOD_CASN = ['Ag1', 'Mg2', 'Ca2', 'Si4', 'Sn4']
SAME_Q_CA = SAME_Q + [('Ca2', 'Zn2')]
# Also without Al3 (in case Zhang 2020 fails or DFT says Al unfavorable!)
p_casn_noAl_u4 = exact_gate_prob(GOOD_CASN, POOR, [('Mg2','Zn2'), ('Ca2','Zn2')] + HEAVY_SN, 4)
p_casn_noAl_u5 = exact_gate_prob(GOOD_CASN, POOR, [('Mg2','Zn2'), ('Ca2','Zn2')] + HEAVY_SN, 5)
# Wait: 13 items with Al3 takes 2^13 = 8192 masks, super fast!
p_casn_Al_u5 = exact_gate_prob(GOOD_CASN, POOR, SAME_Q_CA + HEAVY_SN, 5)
print("\n=== 3. EXACT IID P-VALUE WITH +Ca2 +Sn4 ADDED TO GOOD (5 GOOD vs 8 POOR = 40 PAIRS) ===")
print(f"  +Ca2+Sn4, NO Al3, U<=4/40, 2 same-q + 7 anti-Z: {p_casn_noAl_u4} = {float(p_casn_noAl_u4):.6f}")
print(f"  +Ca2+Sn4, NO Al3, U<=5/40, 2 same-q + 7 anti-Z: {p_casn_noAl_u5} = {float(p_casn_noAl_u5):.6f}")
print(f"  +Ca2+Sn4, +Al3,   U<=5/40, 7 same-q + 7 anti-Z: {p_casn_Al_u5} = {float(p_casn_Al_u5):.6f}")
