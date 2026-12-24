#!/usr/bin/env python3
"""Symmetry, contact_gap.py audit, all-species overlap, sharp gamma-surface quadrature, and cell-tilt / k-mesh / dipfield audit."""
import json
import math
import numpy as np

SRC = "/tmp/gz_agy_b5fa5d8a6/db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json"
with open(SRC, encoding="utf-8") as f:
    raw = json.load(f)
d = raw["relaxed_structures"]
M = np.array(d["lattice"]["matrix"], dtype=float)
X = np.array([s["xyz"] for s in d["sites"]], dtype=float)
F = np.array([s["abc"] for s in d["sites"]], dtype=float)
S = np.array([s["species"][0]["element"] for s in d["sites"]])
N = len(S)
c = M[2, 2]
t1 = M[1, :2].copy()
t2 = (M[0] + M[1])[:2].copy()
T_mat = np.vstack([t1, t2])  # rows = t1, t2
A_mat = M[:2, :2].copy()     # rows = a[:2], b[:2]
area = abs(np.linalg.det(A_mat))

# Helper: exact minimum-image displacement in 2D lattice (using large enough shift range)
R_BIG = np.array([i * M[0, :2] + j * M[1, :2] for i in range(-6, 7) for j in range(-6, 7)])
R_CG = np.array([i * M[0, :2] + j * M[1, :2] for i in range(-3, 4) for j in range(-3, 4)])

def min_dist_3d_match(F1, F2, S1, S2, M_lat):
    """For two crystal configs (fractional coords F1, F2 with same lattice M_lat), find worst nearest same-species distance."""
    # Check 1-to-1 greedy/Hungarian via nearest same-species atom
    worst = 0.0
    used = set()
    for i in range(len(S1)):
        best_d = 1e9
        best_j = -1
        for j in range(len(S2)):
            if S2[j] != S1[i]:
                continue
            df = F2[j] - F1[i]
            df = df - np.round(df)
            # Check small integer shifts for oblique a,b
            dmin = 1e9
            for na in (-1, 0, 1):
                for nb in (-1, 0, 1):
                    v = (df + np.array([na, nb, 0.0])) @ M_lat
                    dd = np.linalg.norm(v)
                    if dd < dmin:
                        dmin = dd
            if dmin < best_d:
                best_d = dmin
                best_j = j
        if best_d > worst:
            worst = best_d
        used.add(best_j)
    return worst, (len(used) == len(S1))

print("=== 1. EXACT 3D & 2D CRYSTALLOGRAPHIC SYMMETRY OF 010_0.25.json ===")
# Find all 2D orthogonal lattice symmetries of M[:2,:2]: integer matrices P in GL(2,Z) with P A A^T P^T = A A^T
G2 = A_mat @ A_mat.T
ops_2d = []
for p00 in range(-2, 3):
    for p01 in range(-2, 3):
        for p10 in range(-2, 3):
            for p11 in range(-2, 3):
                det = p00 * p11 - p01 * p10
                if abs(det) != 1:
                    continue
                P = np.array([[p00, p01], [p10, p11]], dtype=float)
                # Metric preservation: P G2 P^T == G2
                err = np.abs(P @ G2 @ P.T - G2).max()
                if err < 0.5:  # include slightly broken pseudo-symmetries
                    # Cartesian 2D matrix: R_cart = A^T @ P^T @ A^{-T} => row vector x' = x @ A^{-1} @ P @ A
                    # Wait: if row lattice vector v_new = P @ A, then fractional f' = f @ P^{-1}? Let's use Cartesian:
                    # x = f @ A -> x' = x @ R_cart where R_cart maps lattice to itself: A @ R_cart = P @ A => R_cart = A^{-1} P A
                    R_cart = np.linalg.solve(A_mat, P @ A_mat)
                    ortho_err = np.abs(R_cart @ R_cart.T - np.eye(2)).max()
                    ops_2d.append((ortho_err, err, det, P.astype(int), R_cart))
ops_2d.sort(key=lambda x: x[0])
print(f"2D lattice point-group operations (exact + pseudo, ortho_err < 0.05):")
valid_ops_2d = []
for ortho_err, merr, det, P, Rc in ops_2d:
    if ortho_err < 0.05:
        tr = np.trace(Rc)
        kind = "rot" if det == 1 else "mirror"
        print(f"  det={det:+d} ({kind:6s}) tr={tr:+.4f} ortho_err={ortho_err:.3e} P={P.tolist()}")
        valid_ops_2d.append((ortho_err, det, P, Rc))

# For each 2D op and sz in (+1, -1), search for translation t = (ta, tb, tz) mapping crystal onto itself!
# Use P#73 (index 73) mapped to each of the 12 P atoms to generate candidate translations.
p_idx = np.where(S == "P")[0]
ref_p = p_idx[0]
print("\n3D space-group / pseudo-symmetry operations of 010_0.25.json (max atomic mismatch < 0.25 A):")
sym_ops = []
for ortho_err, det2, P2, Rc in valid_ops_2d:
    # Matrix on fractional coords: if x' = x @ Rc, since x = f @ A, x' = f @ A @ Rc = f @ P2 @ A => f' = f @ P2
    for sz in (+1, -1):
        R3_f = np.zeros((3, 3))
        R3_f[:2, :2] = P2
        R3_f[2, 2] = sz
        F_rot = F @ R3_f
        for jp in p_idx:
            t_cand = (F[jp] - F_rot[ref_p]) % 1.0
            F_img = (F_rot + t_cand) % 1.0
            # Quick check on P atoms first
            p_err = 0.0
            for ip in p_idx:
                df = F[p_idx] - F_img[ip]
                df = df - np.round(df)
                d_p = np.linalg.norm(df @ M, axis=1).min()
                if d_p > p_err:
                    p_err = d_p
            if p_err > 0.3:
                continue
            worst, bij = min_dist_3d_match(F, F_img, S, S, M)
            if worst < 0.25 and bij:
                # Check how it acts on z=0/c edge GB and z=c/2 mid GB
                # z' = (sz * z + tz * c) mod c
                tz = t_cand[2]
                z0_img = (tz * c) % c
                # Classify action on edge GB (0/c): preserves edge GB if z0_img ~ 0 (or c), swaps edge<->mid if z0_img ~ c/2
                if min(z0_img, c - z0_img) < 0.5:
                    gb_act = "preserves edge GB (0->0)"
                elif abs(z0_img - c/2) < 0.5:
                    gb_act = "SWAPS edge <-> mid GB (0->c/2)"
                else:
                    gb_act = f"shifts z0->{z0_img:.2f}"
                # How does this symmetry act on an in-plane shift tau of the edge GB?
                # Wait: for a shifted bicrystal, c' = (tau, c). Under 3D op (Rc, sz):
                # c'_new = (tau @ Rc, sz * c). If sz == -1, negate c'_new -> (-tau @ Rc, c)!
                # WAIT: that holds if op preserves edge GB (0->0)! If op swaps edge<->mid, shifting ONLY edge GB breaks that op!
                # Also if op preserves edge GB, tau -> (sz * tau) @ Rc!
                # Let's check exact matrix M_tau such that tau' = tau @ M_tau (row vector):
                M_tau = sz * Rc
                sym_ops.append((worst, det2, sz, P2, Rc, t_cand, gb_act, M_tau, ortho_err))

sym_ops.sort(key=lambda x: x[0])
for worst, det2, sz, P2, Rc, t_cand, gb_act, M_tau, oerr in sym_ops:
    det3 = det2 * sz
    # Action on (t1, t2) coords: tau = u1*t1 + u2*t2 -> tau' = u1'*t1 + u2'*t2
    U_tau = np.linalg.solve(T_mat.T, (T_mat @ M_tau).T).T  # row vector u' = u @ U_tau
    print(f"  mismatch={worst:.5f} A (lat_ortho={oerr:.2e}) | det3={det3:+d} sz={sz:+d} P2={P2.tolist()} t_frac=[{t_cand[0]:.4f},{t_cand[1]:.4f},{t_cand[2]:.4f}] | {gb_act} | tau_in_(t1,t2) -> u @ {np.round(U_tau, 3).tolist()}")

# Direct test of tau-equivalence on the 6x9 = 54 grid using ONLY operations that preserve the edge GB!
print("\nDirect symmetry-equivalence test on 6x9 = 54 grid (edge-GB-preserving ops with mismatch < 0.05 A):")
edge_ops = [op for op in sym_ops if op[0] < 0.05 and "preserves edge GB" in op[6]]
print(f"Number of edge-GB-preserving ops (mismatch < 0.05 A): {len(edge_ops)}")
# Also check mismatch < 0.15 A (in case slight relaxation broke symmetry)
edge_ops_loose = [op for op in sym_ops if op[0] < 0.15 and "preserves edge GB" in op[6]]
print(f"Number of edge-GB-preserving ops (mismatch < 0.15 A): {len(edge_ops_loose)}")

def count_irred(ops_list, label):
    pts = [(i, j) for i in range(6) for j in range(9)]
    visited = set()
    orbits = []
    for i, j in pts:
        if (i, j) in visited:
            continue
        orb = set()
        u = np.array([i / 6.0, j / 9.0])
        for op in ops_list:
            M_tau = op[7]
            tau = u @ T_mat
            tau2 = tau @ M_tau
            u2 = np.linalg.solve(T_mat.T, tau2) % 1.0
            i2 = int(round(u2[0] * 6)) % 6
            j2 = int(round(u2[1] * 9)) % 9
            if abs((u2[0] * 6 - i2 + 3) % 6 - 3) < 1e-2 and abs((u2[1] * 9 - j2 + 4.5) % 9 - 4.5) < 1e-2:
                orb.add((i2, j2))
        visited |= orb
        orbits.append(sorted(orb))
    print(f"  {label}: {len(orbits)} irreducible orbits out of 54 grid points (sizes: {sorted([len(o) for o in orbits], reverse=True)[:10]} ...)")
    return orbits

if edge_ops:
    count_irred(edge_ops, "Exact/tight (<0.05 A)")
if edge_ops_loose and len(edge_ops_loose) != len(edge_ops):
    count_irred(edge_ops_loose, "Loose (<0.15 A)")

# Explicitly check inversion tau -> -tau on the 54 grid AND verify directly by constructing shifted crystals!
# Wait: for tau -> -tau, if crystal has inversion I or C2_z or m_z, check exact atomic mismatch between shifted crystal S(+tau) and S(-tau)
print("\nDirect geometric check of S(+tau) vs S(-tau) (and mirror images) at tau = (1/6)t1 + (1/9)t2:")
tau_test = (1/6)*t1 + (1/9)*t2
for label, op in [("Inversion (-x,-y,-z)", np.diag([-1,-1,-1])), ("C2_z (-x,-y,+z)", np.diag([-1,-1,1])),
                  ("m_z (+x,+y,-z)", np.diag([1,1,-1])), ("C2_x (+x,-y,-z)", np.diag([1,-1,-1])),
                  ("C2_y (-x,+y,-z)", np.diag([-1,1,-1]))]:
    # Check if op exists in sym_ops (even approximately)
    pass

# Also check exact stoichiometry at R=7.5 A vs R=8.0 A
print("\n=== 1b. EXACT ATOMS IN [7.0, 8.5] A AND [c-8.5, c-7.0] A ===")
z = X[:, 2]
for lo, hi, tag in [(7.0, 8.8, "bottom [7.0, 8.8]"), (c - 8.8, c - 7.0, "top [c-8.8, c-7.0]")]:
    idx = np.where((z >= lo) & (z <= hi))[0]
    print(f"  {tag}:")
    for k in idx[np.argsort(z[idx])]:
        dist_edge = z[k] if lo < 10 else c - z[k]
        print(f"    {S[k]:2s}#{k:3d}: z={z[k]:8.4f} (d_edge={dist_edge:6.4f} A)")
for R_chk in (7.5, 8.0, 11.0):
    m = (z < R_chk) | (z > c - R_chk)
    cnt = {el: int((m & (S == el)).sum()) for el in ["Li", "P", "S", "Cl"]}
    print(f"  R={R_chk:4.1f} A freed ({int(m.sum()):2d} atoms): Li={cnt['Li']}, P={cnt['P']}, S={cnt['S']}, Cl={cnt['Cl']}")

print("\n=== 2. CONTACT_GAP.PY AUDIT (R SUFFICIENCY, 6x9 GRID, ALL-SPECIES OVERLAPS) ===")
top = z > c - 8.0
bot = z < 8.0
an = (S == "S") | (S == "Cl")

def rz_custom(tau, A_m, B_m, R_arr):
    v = X[B_m][None, :, :2] + tau - X[A_m][:, None, :2]
    r2 = ((v[:, :, None] + R_arr) ** 2).sum(-1)
    idx_min = r2.argmin(-1)
    return r2.min(-1), X[B_m][None, :, 2] + c - X[A_m][:, None, 2], idx_min

# Check R = [-3..3]^2 sufficiency on 6x9 grid AND T2 shifts (t1, t2, t1+t2, and max_grid + t1 + t2)
G54 = [(i / 6.0) * t1 + (j / 9.0) * t2 for i in range(6) for j in range(9)]
G204 = [(i / 12.0) * t1 + (j / 17.0) * t2 for i in range(12) for j in range(17)]
test_taus = [("6x9 grid", G54), ("12x17 grid", G204),
             ("T2 (t1, t2, t1+t2)", [t1, t2, t1 + t2]),
             ("T2 + max 6x9 tau", [G54[-1] + t1, G54[-1] + t2, G54[-1] + t1 + t2])]
R_ij_big = np.array([(i, j) for i in range(-6, 7) for j in range(-6, 7)])
for name, tlist in test_taus:
    max_diff = 0.0
    max_abs_ij = 0
    for tau in tlist:
        r2_cg, _, _ = rz_custom(tau, top, bot, R_CG)
        r2_big, _, imin = rz_custom(tau, top, bot, R_BIG)
        diff = float(np.abs(np.sqrt(r2_cg) - np.sqrt(r2_big)).max())
        if diff > max_diff:
            max_diff = diff
        used_ij = np.abs(R_ij_big[imin]).max()
        if used_ij > max_abs_ij:
            max_abs_ij = int(used_ij)
    print(f"  R=[-3..3] vs [-6..6] on {name:20s}: max |dr| = {max_diff:.3e} A, max |i|,|j| needed = {max_abs_ij}")

# Also verify contact_gap top/bot 8 A subset vs full cell (all atoms across z=0/c)
# Wait: for full cell, pairs (i in upper half z>c/2, j in lower half z<c/2) across z=0/c
up_half = z >= c / 2.0
lo_half = z < c / 2.0
max_diff_full = 0.0
for tau in G54:
    r2_8, dz_8, _ = rz_custom(tau, top, bot, R_BIG)
    r2_f, dz_f, _ = rz_custom(tau, up_half, lo_half, R_BIG)
    d8 = float(np.sqrt(r2_8 + dz_8**2).min())
    df = float(np.sqrt(r2_f + dz_f**2).min())
    max_diff_full = max(max_diff_full, abs(d8 - df))
print(f"  top/bot 8 A vs full upper/lower half min-dist across edge GB (6x9, e=0): max diff = {max_diff_full:.3e} A")

# Now run contact_gap diagnostics on 6x9 = 54 grid AND all species pairs!
def gap_fn(tau, dmin=3.4):
    r2, dz, _ = rz_custom(tau, top & an, bot & an, R_BIG)
    m = r2 < dmin ** 2
    return max(float((np.sqrt(dmin ** 2 - r2[m]) - dz[m]).max()), -0.5) if m.any() else -0.5

def min_dist_all(tau, e):
    r2, dz, _ = rz_custom(tau, top, bot, R_BIG)
    D = np.sqrt(r2 + (dz + e) ** 2)
    idx = np.unravel_index(np.argmin(D), D.shape)
    top_idx = np.where(top)[0][idx[0]]
    bot_idx = np.where(bot)[0][idx[1]]
    return float(D[idx]), (S[top_idx], S[bot_idx], int(top_idx), int(bot_idx))

g54 = np.array([gap_fn(t) for t in G54])
g204 = np.array([gap_fn(t) for t in G204])
print(f"\nAnion-anion (S/Cl >= 3.4 A) required gap on 6x9 (54 pts) vs 12x17 (204 pts):")
print(f"  6x9  (54):  origin={g54[0]:.4f}, median={np.median(g54):.4f}, p90={np.percentile(g54,90):.4f}, max={g54.max():.4f} A")
print(f"  12x17(204): origin={g204[0]:.4f}, median={np.median(g204):.4f}, p90={np.percentile(g204,90):.4f}, max={g204.max():.4f} A")

print("\nAll-species cross-edge-GB minimum distances across the 54 grid points (6x9) vs normal gap e:")
e_list = [-0.50, -0.25, 0.0, 0.25, 0.50, 0.75, 1.00, 1.25, 1.50, 2.00, 2.50, 3.00]
for e in e_list:
    res = [min_dist_all(t, e) for t in G54]
    dmins = np.array([r[0] for r in res])
    n_lt15 = int((dmins < 1.5).sum())
    n_lt20 = int((dmins < 2.0).sum())
    wi = int(np.argmin(dmins))
    w_d, (e1, e2, i1, i2) = res[wi]
    # Also breakdown of <1.5 A overlaps by species pair
    pair_cnt = {}
    for t in G54:
        r2, dz, _ = rz_custom(t, top, bot, R_BIG)
        D = np.sqrt(r2 + (dz + e) ** 2)
        if D.min() < 1.5:
            ii, jj = np.where(D < 1.5)
            ti = np.where(top)[0][ii]
            bi = np.where(bot)[0][jj]
            pairs_here = set(tuple(sorted((S[a_], S[b_]))) for a_, b_ in zip(ti, bi))
            for pk in pairs_here:
                pair_cnt[pk] = pair_cnt.get(pk, 0) + 1
    pstr = ", ".join(f"{k[0]}-{k[1]}:{v}" for k, v in sorted(pair_cnt.items())) if pair_cnt else "none"
    print(f"  e={e:+5.2f} A: <1.5A: {n_lt15:2d}/54 | <2.0A: {n_lt20:2d}/54 | worst={w_d:.4f} A ({e1}#{i1}-{e2}#{i2} at idx {wi}) | pairs<1.5A: {pstr}")

# Check per-species-pair minimum distances at e=0.0, 0.5, 1.0, 1.5, 2.0, 3.0 across all 54 grid points
print("\nWorst (minimum across 54 pts) cross-GB distance by species pair:")
sp_pairs = [("Li","Li"), ("Li","S"), ("Li","Cl"), ("Li","P"), ("S","S"), ("S","Cl"), ("Cl","Cl"), ("P","S"), ("P","Cl"), ("P","P")]
hdr = "  Pair   | " + " | ".join(f"e={e:+.1f}" for e in [0.0, 0.5, 1.0, 1.5, 2.0, 3.0])
print(hdr)
for sp1, sp2 in sp_pairs:
    m1_t, m2_b = top & (S == sp1), bot & (S == sp2)
    m2_t, m1_b = top & (S == sp2), bot & (S == sp1)
    vals = []
    for e in [0.0, 0.5, 1.0, 1.5, 2.0, 3.0]:
        dmin_p = 1e9
        for t in G54:
            if m1_t.any() and m2_b.any():
                r2, dz, _ = rz_custom(t, m1_t, m2_b, R_BIG)
                dmin_p = min(dmin_p, float(np.sqrt(r2 + (dz + e)**2).min()))
            if sp1 != sp2 and m2_t.any() and m1_b.any():
                r2, dz, _ = rz_custom(t, m2_t, m1_b, R_BIG)
                dmin_p = min(dmin_p, float(np.sqrt(r2 + (dz + e)**2).min()))
        vals.append(dmin_p)
    print(f"  {sp1:2s}-{sp2:2s}  | " + " | ".join(f"{v:5.2f}" for v in vals))

# Check minimum e needed to clear 1.5 A (all pairs) and 2.5 A (anion-anion) and 3.4 A (anion-anion) across 54 pts
e_clear_15 = []
for t in G54:
    r2, dz, _ = rz_custom(t, top, bot, R_BIG)
    m = r2 < 1.5 ** 2
    ec = max(float((np.sqrt(1.5 ** 2 - r2[m]) - dz[m]).max()), -1.0) if m.any() else -1.0
    e_clear_15.append(ec)
e_clear_15 = np.array(e_clear_15)
print(f"\ne needed to clear 1.5 A (all species) on 54 pts: max={e_clear_15.max():.4f} A, p90={np.percentile(e_clear_15,90):.4f} A, median={np.median(e_clear_15):.4f} A")
print(f"At origin (0,0): min_dist(e=0) = {min_dist_all(G54[0], 0.0)[0]:.4f} A ({min_dist_all(G54[0], 0.0)[1]}), min_dist(e=-0.25) = {min_dist_all(G54[0], -0.25)[0]:.4f} A, min_dist(e=-0.50) = {min_dist_all(G54[0], -0.50)[0]:.4f} A")
print(f"Points where e_rigid_gap(3.4A) > 1.0 A: {int((g54 > 1.0).sum())}/54; > 1.5 A: {int((g54 > 1.5).sum())}/54; > 2.0 A: {int((g54 > 2.0).sum())}/54")
print(f"Points where rigid e*-0.50 hits <1.5A overlap (if e* ~= max(0, gap(3.4A)) vs e* ~= 0):")
n_hit_at_0 = int((np.array([min_dist_all(t, -0.50)[0] for t in G54]) < 1.5).sum())
print(f"  At e=-0.50 A: {n_hit_at_0}/54 points have <1.5 A cross-GB overlap!")

print("\n=== 3. QUADRATURE ERROR TEST: 6x9 (54) vs 48x68 (3264) ===")
def grid_pts(n, m, o=(0.0, 0.0)):
    return [((i + o[0]) / n) * t1 + ((j + o[1]) / m) * t2 for i in range(n) for j in range(m)]

# 3a. Reproduce contact_gap.py proxy
G_ref = grid_pts(48, 68)
g_ref_cg = np.array([gap_fn(t) for t in G_ref])
f_cg = lambda q: np.exp(-np.clip(q, 0, None))
ref_cg = f_cg(g_ref_cg).mean()
rng = np.random.default_rng(3)
offsets_12 = rng.random((12, 2))
print(f"3a. contact_gap.py proxy exp(-clip(gap,0,None)): ref(48x68) = {ref_cg:.6f}")
for n, m in ((12, 17), (6, 9), (4, 6)):
    val0 = f_cg(np.array([gap_fn(t) for t in grid_pts(n, m, (0.0, 0.0))])).mean()
    qs = np.array([f_cg(np.array([gap_fn(t) for t in grid_pts(n, m, o)])).mean() for o in offsets_12])
    print(f"  {n:2d}x{m:2d} ({n*m:3d}): err@(0,0)={val0 - ref_cg:+.5f}, max|err| over 12 shifts={np.abs(qs - ref_cg).max():.5f}")

# 3b. Genuine physical pair-potential gamma-surfaces from ACTUAL 010_0.25.json coordinates!
# Precompute pairwise species arrays for top & bot (use 10 A thick layer for screened Coulomb + Buckingham/LJ)
t_m = z > c - 10.0
b_m = z < 10.0
X_t, S_t = X[t_m], S[t_m]
X_b, S_b = X[b_m], S[b_m]
Q_MAP = {"Li": +1.0, "P": +5.0, "S": -2.0, "Cl": -1.0}
RAD_MAP = {"Li": 0.90, "P": 1.05, "S": 1.84, "Cl": 1.81}  # Shannon ionic radii (A)
q_t = np.array([Q_MAP[e] for e in S_t])
q_b = np.array([Q_MAP[e] for e in S_b])
r_t = np.array([RAD_MAP[e] for e in S_t])
r_b = np.array([RAD_MAP[e] for e in S_b])
QQ = q_t[:, None] * q_b[None, :]
SIG = r_t[:, None] + r_b[None, :]  # sum of ionic radii
DZ_TB = X_b[None, :, 2] + c - X_t[:, None, 2]
# Use 2D periodic images R_S = [-2..2] in (t1, t2) for fast evaluation of cross-GB interaction energy!
R_T2 = np.array([i * t1 + j * t2 for i in range(-2, 3) for j in range(-2, 3)])  # 25 images, covers > 14 A radius!

def pair_W_surface(taus, mode="buck_coul", kappa=0.30, e_grid=np.arange(-0.5, 3.25, 0.125)):
    """Compute cross-GB interaction energy E_int(tau, e) = min_e sum_{i in top, j in bot, R} u_ij(r), W(tau) = -E_int(tau)."""
    W_vals = np.empty(len(taus))
    e_opts = np.empty(len(taus))
    # Precompute base dx, dy (nt, nb, 2)
    base_xy = X_b[None, :, :2] - X_t[:, None, :2]  # (nt, nb, 2)
    for k, tau in enumerate(taus):
        # All 25 periodic images: shape (nt, nb, 25, 2)
        vxy = base_xy[:, :, None, :] + tau[None, None, None, :] + R_T2[None, None, :, :]
        r2_xy = (vxy ** 2).sum(-1)  # (nt, nb, 25)
        best_E = 1e30
        best_e = 0.0
        for e in e_grid:
            dz = DZ_TB[:, :, None] + e
            r2 = r2_xy + dz ** 2
            r = np.sqrt(r2)
            mask = r < 10.0
            rm = r[mask]
            if rm.min() < 0.8:
                continue
            if mode == "lj":
                sm = np.broadcast_to(SIG[:, :, None], r.shape)[mask]
                # Soft-LJ with realistic ionic sigma: u = 4*eps*((sig/r)^12 - (sig/r)^6), eps scaled by 0.05 eV
                sr6 = (sm / rm) ** 6
                E = float(np.sum(0.05 * (sr6 * sr6 - 2.0 * sr6)))
            elif mode == "buck_coul":
                # Screened Coulomb (Yukawa, eps_r=4) + Born-Mayer repulsion A*exp(-(r - sig)/rho)
                qqm = np.broadcast_to(QQ[:, :, None], r.shape)[mask]
                sm = np.broadcast_to(SIG[:, :, None], r.shape)[mask]
                # Smooth cutoff at 10 A
                e_coul = 14.3996 / 4.0 * qqm * (np.exp(-kappa * rm) / rm - math.exp(-kappa * 10.0) / 10.0)
                e_rep = 0.25 * np.exp(-(rm - sm) / 0.30)
                E = float(np.sum(e_coul + e_rep))
            if E < best_E:
                best_E = E
                best_e = e
        W_vals[k] = -best_E / area * 16.0217663
        e_opts[k] = best_e
    return W_vals, e_opts

# Test on 24x34 reference (816 pts) vs 12x17, 6x9, 4x6 (fast & accurate, check 24x34 vs 12x17 first!)
print("\n3b. Physical pair-potential gamma-surfaces from ACTUAL 010_0.25.json atoms (optimized over e):")
for mode, label in [("buck_coul", "Screened-Coulomb + Born-Mayer (ionic)"), ("lj", "Ionic-radii Lennard-Jones")]:
    G_ref_p = grid_pts(24, 34)
    W_ref, e_ref = pair_W_surface(G_ref_p, mode=mode)
    W0 = W_ref[0]
    g_ref = W_ref / W0
    mean_ref = float(g_ref.mean())
    p10_ref = float(np.percentile(g_ref, 10))
    print(f"  Model: {label}")
    print(f"    W(0)={W0:.4f} J/m^2, g_ref(24x34): mean={mean_ref:.5f}, min={g_ref.min():.4f}, p10={p10_ref:.4f}, max={g_ref.max():.4f}, e*_range=[{e_ref.min():.2f},{e_ref.max():.2f}] A")
    for n, m in ((12, 17), (6, 9), (4, 6)):
        W0g, _ = pair_W_surface(grid_pts(n, m, (0.0, 0.0)), mode=mode)
        g0g = W0g / W0
        err0 = float(g0g.mean() - mean_ref)
        p10_err0 = float(np.percentile(g0g, 10) - p10_ref)
        # 6 random origin shifts
        qs = []
        for o in offsets_12[:6]:
            Wg, _ = pair_W_surface(grid_pts(n, m, o), mode=mode)
            qs.append(float((Wg / W0).mean()))
        qs = np.array(qs)
        print(f"    {n:2d}x{m:2d} ({n*m:3d}): mean_err@(0,0)={err0:+.5f}, max|mean_err|(6 shifts)={np.abs(qs - mean_ref).max():.5f}, p10_err@(0,0)={p10_err0:+.5f}")

# 3c. Analytic sharp-cusp periodic registry wells on exact (t1, t2) lattice!
print("\n3c. Analytic sharp-cusp periodic registry wells centered at (0,0) (g_bg=0.30, peak g(0)=1.00):")
R_W = np.array([i * t1 + j * t2 for i in range(-1, 2) for j in range(-1, 2)])
def min_r_periodic(taus):
    T = np.asarray(taus)
    return np.sqrt(((T[:, None, :] + R_W[None, :, :]) ** 2).sum(-1)).min(-1)

r_ref = min_r_periodic(G_ref)
for shape, fn in [("Gaussian exp(-r^2/2s^2)", lambda r, s: 0.30 + 0.70 * np.exp(-0.5 * (r / s) ** 2)),
                  ("Lorentzian 1/(1+(r/s)^2)", lambda r, s: 0.30 + 0.70 / (1.0 + (r / s) ** 2)),
                  ("Sharp cusp exp(-r/s)", lambda r, s: 0.30 + 0.70 * np.exp(-r / s))]:
    print(f"  Shape: {shape}")
    for sigma in (0.4, 0.6, 0.8, 1.0):
        ref_v = float(fn(r_ref, sigma).mean())
        line = f"    sigma={sigma:.1f} A (ref={ref_v:.5f}):"
        for n, m in ((12, 17), (6, 9), (4, 6)):
            v0 = float(fn(min_r_periodic(grid_pts(n, m, (0.0, 0.0))), sigma).mean())
            qs = np.array([fn(min_r_periodic(grid_pts(n, m, o)), sigma).mean() for o in offsets_12])
            line += f" | {n}x{m}: err0={v0-ref_v:+.4f} (max12={np.abs(qs-ref_v).max():.4f})"
        print(line)

print("\n=== 4. CELL TILT, RECIPROCAL LATTICE, QE K-MESH & DIPFIELD ANALYSIS ===")
# Compare unwrapped tau = (i/6)t1 + (j/9)t2 vs Wigner-Seitz wrapped tau vs T2
def ws_wrap(tau):
    # Find tau + i*t1 + j*t2 with smallest norm
    cands = tau[None, :] + R_W
    return cands[np.argmin((cands ** 2).sum(-1))]

norms_unw = np.array([np.linalg.norm(t) for t in G54])
G54_ws = [ws_wrap(t) for t in G54]
norms_ws = np.array([np.linalg.norm(t) for t in G54_ws])
i_max_unw = int(np.argmax(norms_unw))
i_max_ws = int(np.argmax(norms_ws))

print("In-plane shift magnitude ||tau|| and c'-tilt angle atan(||tau|| / c):")
cases = [
    ("6x9 unwrapped max", G54[i_max_unw], c),
    ("6x9 unwrapped median", G54[int(np.argsort(norms_unw)[len(G54)//2])], c),
    ("6x9 Wigner-Seitz wrapped max", G54_ws[i_max_ws], c),
    ("T2: t1", t1, c),
    ("T2: t2", t2, c),
    ("T2: t1 + t2", t1 + t2, c),
    ("T2: max_6x9 + t1 + t2", G54[i_max_unw] + t1 + t2, c),
    ("Open (c+10) at 6x9 unwrapped max", G54[i_max_unw], c + 10.0),
]
for label, tau_v, cz in cases:
    L_tau = float(np.linalg.norm(tau_v))
    tilt = math.degrees(math.atan2(L_tau, cz))
    c_new = math.hypot(L_tau, cz)
    print(f"  {label:34s}: ||tau||={L_tau:6.3f} A, c_z={cz:6.3f} A, |c'|={c_new:6.3f} A, tilt={tilt:6.3f} deg")

# Reciprocal lattice vectors b1, b2, b3 (rows of 2*pi * M^{-T}) and QE k-mesh!
def recip(M_cell):
    return 2.0 * math.pi * np.linalg.inv(M_cell).T

k_ab = [math.ceil(20.0 / np.linalg.norm(M[0])), math.ceil(20.0 / np.linalg.norm(M[1])), 1]
k_t12 = [math.ceil(20.0 / np.linalg.norm(t1)), math.ceil(20.0 / np.linalg.norm(t2)), 1]
print(f"\nQE k-mesh rule ceil(20 A / |a_i|):")
print(f"  On file (a, b):   a={np.linalg.norm(M[0]):.4f} A, b={np.linalg.norm(M[1]):.4f} A -> k = {k_ab}")
print(f"  On reduced (t1,t2): t1={np.linalg.norm(t1):.4f} A, t2={np.linalg.norm(t2):.4f} A -> k = {k_t12}")

B0 = recip(M)
print("\nReciprocal lattice vectors B (1/A) at tau=0 vs unwrapped max tau vs T2 (t1+t2) vs WS max:")
for label, tau_v in [("tau = 0", np.zeros(2)),
                     ("6x9 unwrapped max", G54[i_max_unw]),
                     ("6x9 WS wrapped max", G54_ws[i_max_ws]),
                     ("T2: t1 + t2", t1 + t2)]:
    Mt = M.copy()
    Mt[2, :2] = tau_v
    Bt = recip(Mt)
    # Tilt of b1, b2 out of xy plane
    ang_b1 = math.degrees(math.asin(abs(Bt[0, 2]) / np.linalg.norm(Bt[0])))
    ang_b2 = math.degrees(math.asin(abs(Bt[1, 2]) / np.linalg.norm(Bt[1])))
    ang_b3 = math.degrees(math.acos(abs(Bt[2, 2]) / np.linalg.norm(Bt[2])))
    # Check 2x3x1 Monkhorst-Pack k-point max |k_z| / |b3|
    # MP grid (2,3,1) unshifted in QE: frac coords in {0, 0.5} x {0, 1/3, -1/3} x {0} (or 0, 1/3, 2/3)
    kz_max = max(abs((i/2)*Bt[0,2] + (j/3)*Bt[1,2]) for i in (0, 0.5) for j in (0, 1/3, -1/3))
    print(f"  {label:20s}: |b1|={np.linalg.norm(Bt[0]):.5f} (b1_z={Bt[0,2]:+.5f}, tilt={ang_b1:5.2f} deg), "
          f"|b2|={np.linalg.norm(Bt[1]):.5f} (b2_z={Bt[1,2]:+.5f}, tilt={ang_b2:5.2f} deg), "
          f"b3_tilt={ang_b3:.2f} deg, max|k_z|/|b3|={kz_max/np.linalg.norm(Bt[2]):.3f}")

# Dipfield check for open state (c_open = c + 10.0) using gb_rigid_separation.py rules
import sys
sys.path.insert(0, "/tmp/gz_agy_b5fa5d8a6/tools/wad")
import gb_rigid_separation as G
c_open = c + 10.0
dip = G.dip_region(z.tolist(), c_open)
print(f"\nQE dip_region for 010_0.25 open state (c_open = {c_open:.6f} A):")
print(f"  {dip}")
print(f"  Wavefunction / FFT grid scaling ratio c_open / c = {c_open / c:.4f} (card line 124 claims 1.23)")
print(f"  Margin before z_bot < 0 breaks dip_region: z_min = {z.min():.4f} A (Li#{int(np.argmin(z))})!")
print(f"  Margin before c - z_top <= 0 in bound state: c - z_max = {c - z.max():.4f} A (Li#{int(np.argmax(z))})!")
