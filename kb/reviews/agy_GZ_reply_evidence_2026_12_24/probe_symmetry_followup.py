#!/usr/bin/env python3
"""Follow-up audit: per-species symmetry breaking, W(+tau) vs W(-tau), contact_gap exact repro, calibrated ionic gamma-surface, and off-grid peak attenuation bias."""
import json
import math
import numpy as np

SRC = "/tmp/gz_agy_b5fa5d8a6/db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json"
with open(SRC, encoding="utf-8") as f:
    d = json.load(f)["relaxed_structures"]
M = np.array(d["lattice"]["matrix"], dtype=float)
X = np.array([s["xyz"] for s in d["sites"]], dtype=float)
F = np.array([s["abc"] for s in d["sites"]], dtype=float)
S = np.array([s["species"][0]["element"] for s in d["sites"]])
c = M[2, 2]
t1 = M[1, :2].copy()
t2 = (M[0] + M[1])[:2].copy()
T_mat = np.vstack([t1, t2])
area = abs(np.linalg.det(M[:2, :2]))
z = X[:, 2]

def species_mismatch(F_img):
    out = {}
    for el in ["Li", "P", "S", "Cl"]:
        idx = np.where(S == el)[0]
        worst = 0.0
        for i in idx:
            df = F[idx] - F_img[i]
            df = df - np.round(df)
            dmin = 1e9
            for na in (-1, 0, 1):
                for nb in (-1, 0, 1):
                    v = (df + np.array([na, nb, 0.0])) @ M
                    dd = np.linalg.norm(v, axis=1).min()
                    if dd < dmin:
                        dmin = dd
            if dmin > worst:
                worst = dmin
        out[el] = worst
    return out

print("=== 1. PER-SPECIES BREAKING OF THE 3 PSEUDO-SYMMETRIES ===")
# Refine optimal translation t for each of the 3 ops using P atoms!
ops = [
    ("Inversion I (edge->edge, tau->+tau)", np.diag([-1, -1, -1]), np.array([0.7752, 0.3240, 0.0001])),
    ("Glide m_z (edge<->mid, tau->-tau)",   np.diag([+1, +1, -1]), np.array([0.4980, 0.0026, 0.5004])),
    ("Screw C2_z (edge<->mid, tau->-tau)",  np.diag([-1, -1, +1]), np.array([0.2765, 0.3217, 0.4996])),
]
for name, R3, t0 in ops:
    F_rot = F @ R3
    # Refine t using mean circular shift over P atoms
    p_idx = np.where(S == "P")[0]
    shifts = []
    for i in p_idx:
        # find nearest P in F to F_rot[i] + t0
        df = F[p_idx] - (F_rot[i] + t0)
        df = df - np.round(df)
        j = p_idx[np.argmin(np.linalg.norm(df @ M, axis=1))]
        sh = F[j] - F_rot[i]
        sh = t0 + ((sh - t0 + 0.5) % 1.0 - 0.5)
        shifts.append(sh)
    t_opt = np.mean(shifts, axis=0) % 1.0
    F_img = (F_rot + t_opt) % 1.0
    mm = species_mismatch(F_img)
    print(f"  {name}:")
    print(f"    t_opt = [{t_opt[0]:.5f}, {t_opt[1]:.5f}, {t_opt[2]:.5f}] | max mismatch (A): " +
          ", ".join(f"{k}={v:.4f}" for k, v in mm.items()))

# Also test pseudo-mirror in 2D lattice (t1 -> -t1, t2 -> +t2) and (t1 -> +t1, t2 -> -t2)
# In (t1, t2) basis: angle(t1, t2) = 89.195 deg (0.805 deg off 90 deg!)
# If M_t = diag(-1, 1) in (t1, t2), check what it is in (a, b):
# t1 = b, t2 = a + b => a = t2 - t1, b = t1.
# t1' = -t1, t2' = t2 => b' = -b, a' = t2 + t1 = a + 2b => P_ab = [[1, 2], [0, -1]]!
# t1' = t1, t2' = -t2 => b' = b, a' = -t2 - t1 = -a - 2b => P_ab = [[-1, -2], [0, 1]]!
print("\n=== 2. PSEUDO-MIRROR SYMMETRIES ALONG t1 / t2 (angle=89.195 deg) ===")
for pname, P2 in [("m_t1 (t1->-t1, t2->+t2)", np.array([[1, 2], [0, -1]])),
                  ("m_t2 (t1->+t1, t2->-t2)", np.array([[-1, -2], [0, 1]]))]:
    for sz in (+1, -1):
        R3 = np.zeros((3, 3)); R3[:2, :2] = P2; R3[2, 2] = sz
        F_rot = F @ R3
        p_idx = np.where(S == "P")[0]
        best = (999.0, None, None)
        for jp in p_idx:
            t_c = (F[jp] - F_rot[p_idx[0]]) % 1.0
            F_img = (F_rot + t_c) % 1.0
            mm = species_mismatch(F_img)
            w = max(mm.values())
            if w < best[0]:
                best = (w, t_c, mm)
        print(f"  {pname}, sz={sz:+d}: best max mismatch = {best[0]:.4f} A (" +
              ", ".join(f"{k}={v:.3f}" for k, v in best[2].items()) + f"), t_z={best[1][2]:.4f}")

print("\n=== 3. DIRECT TEST OF gap(+tau) vs gap(-tau) AND W(+tau) vs W(-tau) ON 6x9 GRID ===")
R_BIG = np.array([i * M[0, :2] + j * M[1, :2] for i in range(-5, 6) for j in range(-5, 6)])
top, bot = z > c - 8.0, z < 8.0
an = (S == "S") | (S == "Cl")
def gap_fn(tau, dmin=3.4):
    v = X[bot & an][None, :, :2] + tau - X[top & an][:, None, :2]
    r2 = ((v[:, :, None] + R_BIG) ** 2).sum(-1).min(-1)
    dz = X[bot & an][None, :, 2] + c - X[top & an][:, None, 2]
    m = r2 < dmin ** 2
    return max(float((np.sqrt(dmin ** 2 - r2[m]) - dz[m]).max()), -0.5) if m.any() else -0.5

def min_d(tau, e=0.0):
    v = X[bot][None, :, :2] + tau - X[top][:, None, :2]
    r2 = ((v[:, :, None] + R_BIG) ** 2).sum(-1).min(-1)
    dz = X[bot][None, :, 2] + c - X[top][:, None, 2]
    return float(np.sqrt(r2 + (dz + e) ** 2).min())

# Compare (i, j) vs (-i mod 6, -j mod 9)
diffs_gap = []
diffs_d0 = []
for i in range(6):
    for j in range(9):
        t_p = (i / 6.0) * t1 + (j / 9.0) * t2
        t_m = ((-i % 6) / 6.0) * t1 + ((-j % 9) / 9.0) * t2
        diffs_gap.append(abs(gap_fn(t_p) - gap_fn(t_m)))
        diffs_d0.append(abs(min_d(t_p, 0.0) - min_d(t_m, 0.0)))
print(f"  |gap(+tau) - gap(-tau)| across 54 pts: max={max(diffs_gap):.4f} A, median={np.median(diffs_gap):.4f} A, mean={np.mean(diffs_gap):.4f} A")
print(f"  |dmin(+tau,0) - dmin(-tau,0)| across 54 pts: max={max(diffs_d0):.4f} A, median={np.median(diffs_d0):.4f} A, mean={np.mean(diffs_d0):.4f} A")
# Compare (i, j) vs (-i mod 6, +j) and (+i, -j mod 9) (pseudo-mirrors!)
for label, map_ij in [("m_t1: (i,j)->(-i,j)", lambda i,j: (-i%6, j)),
                      ("m_t2: (i,j)->(i,-j)", lambda i,j: (i, -j%9))]:
    dg = [abs(gap_fn((i/6)*t1+(j/9)*t2) - gap_fn((map_ij(i,j)[0]/6)*t1+(map_ij(i,j)[1]/9)*t2)) for i in range(6) for j in range(9)]
    dd = [abs(min_d((i/6)*t1+(j/9)*t2, 0.0) - min_d((map_ij(i,j)[0]/6)*t1+(map_ij(i,j)[1]/9)*t2, 0.0)) for i in range(6) for j in range(9)]
    print(f"  {label}: max|dgap|={max(dg):.4f} A (mean={np.mean(dg):.4f}), max|ddmin|={max(dd):.4f} A (mean={np.mean(dd):.4f})")

print("\n=== 4. WHY contact_gap.py GOT 0.005 vs OUR 0.0062 ON 6x9 ===")
# Exact reproduction of contact_gap.py line 46-49 rng call order!
R_CG = np.array([i * M[0, :2] + j * M[1, :2] for i in range(-3, 4) for j in range(-3, 4)])
def gap_cg(tau, dmin=3.4):
    v = X[bot & an][None, :, :2] + tau - X[top & an][:, None, :2]
    r2 = ((v[:, :, None] + R_CG) ** 2).sum(-1).min(-1)
    dz = X[bot & an][None, :, 2] + c - X[top & an][:, None, 2]
    m = r2 < dmin ** 2
    return max(float((np.sqrt(dmin ** 2 - r2[m]) - dz[m]).max()), -0.5) if m.any() else -0.5
def grid_pts(n, m, o=(0.0, 0.0)):
    return [((i + o[0]) / n) * t1 + ((j + o[1]) / m) * t2 for i in range(n) for j in range(m)]
f_cg = lambda q: np.exp(-np.clip(q, 0, None))
ref_cg = f_cg(np.array([gap_cg(t) for t in grid_pts(48, 68)])).mean()
rng = np.random.default_rng(3)
for n, m in ((12, 17), (6, 9), (4, 6)):
    q = np.array([f_cg(np.array([gap_cg(t) for t in grid_pts(n, m, o)])).mean() for o in rng.random((12, 2))])
    print(f"  contact_gap.py exact rng loop {n:2d}x{m:2d}: max|q-ref| = {np.abs(q - ref_cg).max():.5f}")

print("\n=== 5. OFF-GRID PEAK ATTENUATION BIAS FOR max g <= 1.1 CHECK (CARD LINE 107) ===")
# Worst-case off-grid location is midpoint of a 6x9 cell: tau_peak = (0.5/6)*t1 + (0.5/9)*t2
# Distance from midpoint to nearest 6x9 grid node:
tau_mid = (0.5 / 6.0) * t1 + (0.5 / 9.0) * t2
R_W = np.array([i * t1 + j * t2 for i in range(-1, 2) for j in range(-1, 2)])
G54 = np.array(grid_pts(6, 9, (0.0, 0.0)))
G204 = np.array(grid_pts(12, 17, (0.0, 0.0)))
d_mid_54 = np.sqrt((((G54 - tau_mid)[:, None, :] + R_W[None, :, :]) ** 2).sum(-1)).min()
d_mid_204 = np.sqrt((((G204 - tau_mid)[:, None, :] + R_W[None, :, :]) ** 2).sum(-1)).min()
print(f"  Worst-case distance from an off-grid peak to nearest grid node: 6x9 = {d_mid_54:.4f} A, 12x17 = {d_mid_204:.4f} A")
# Suppose true peak has g_peak = 1.25 (meaning a BETTER registered position exists, > 1.1 threshold!) above baseline g_bg = 0.50
# With Gaussian or exponential well of width sigma centered at cell midpoint:
for sigma in (0.4, 0.6, 0.8, 1.0):
    g_gauss_54 = 0.50 + 0.75 * math.exp(-0.5 * (d_mid_54 / sigma) ** 2)
    g_cusp_54  = 0.50 + 0.75 * math.exp(-d_mid_54 / sigma)
    g_gauss_204 = 0.50 + 0.75 * math.exp(-0.5 * (d_mid_204 / sigma) ** 2)
    print(f"  True off-grid peak g=1.25 (bg=0.50), sigma={sigma:.1f} A -> sampled max g on 6x9: Gauss={g_gauss_54:.3f}, Cusp={g_cusp_54:.3f} (vs 12x17 Gauss={g_gauss_204:.3f})")

print("\n=== 6. QUADRATURE BIAS OF 6x9 WITH vs WITHOUT (0,0) ON SHARP WELLS ===")
G_ref = np.array(grid_pts(48, 68))
r_ref = np.sqrt(((G_ref[:, None, :] + R_W[None, :, :]) ** 2).sum(-1)).min(-1)
r_54 = np.sqrt(((G54[:, None, :] + R_W[None, :, :]) ** 2).sum(-1)).min(-1)
# Half-shifted 6x9 grid (excludes (0,0) by putting it at cell center)
G54_half = np.array(grid_pts(6, 9, (0.5, 0.5)))
r_54_half = np.sqrt(((G54_half[:, None, :] + R_W[None, :, :]) ** 2).sum(-1)).min(-1)
for shape, fn in [("Gaussian", lambda r, s: 0.30 + 0.70 * np.exp(-0.5 * (r / s) ** 2)),
                  ("Sharp cusp", lambda r, s: 0.30 + 0.70 * np.exp(-r / s))]:
    for sigma in (0.3, 0.4, 0.6, 0.8):
        ref = float(fn(r_ref, sigma).mean())
        m_inc = float(fn(r_54, sigma).mean())
        m_exc = float(fn(r_54[1:], sigma).mean())  # dropping (0,0)
        m_half = float(fn(r_54_half, sigma).mean())
        print(f"  {shape:10s} s={sigma:.1f} A: ref={ref:.4f} | 6x9 w/(0,0)={m_inc:.4f} (err={m_inc-ref:+.4f}) | drop(0,0)={m_exc:.4f} (err={m_exc-ref:+.4f}) | half-shift={m_half:.4f} (err={m_half-ref:+.4f})")
