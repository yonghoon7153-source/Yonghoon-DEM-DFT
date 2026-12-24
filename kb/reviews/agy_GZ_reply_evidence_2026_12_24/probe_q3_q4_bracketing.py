#!/usr/bin/env python3
"""probe_q3_q4_bracketing.py — Quantitative audit of Q2 (denominator), Q3 (held vs freed),
8 A slab shear energy, PS4 tetrahedra slicing on 010_0.25.json, and Q4 (open-state mismatch).
"""
import json
import math
import numpy as np

# ---------------------------------------------------------------------------
# 1. Q2: Denominator W(0) sensitivity to D1 threshold |dW| <= 0.05 J/m^2
# ---------------------------------------------------------------------------
print("=== 1. Q2: ERROR PROPAGATION OF |W_UMA - W_DFT| <= 0.05 J/m^2 INTO g = W(tau)/W(0) ===")
dW = 0.05
for W0 in (0.20, 0.30, 0.37, 0.475, 0.58, 0.80):
    # Worst-case opposite-sign errors in W(tau) and W(0) at true g = 0.50:
    g_true = 0.50
    Wt = g_true * W0
    g_hi = (Wt + dW) / max(W0 - dW, 1e-9)
    g_lo = (Wt - dW) / (W0 + dW)
    # Single-error (denominator only):
    dg_denom = abs(Wt / (W0 - dW) - g_true)
    print(f"  W(0)={W0:.3f} J/m^2 (true g=0.50): denom-only |dg|={dg_denom:.3f}, worst-case range=[{g_lo:.3f}, {g_hi:.3f}] (max |dg|={max(abs(g_hi-g_true), abs(g_lo-g_true)):.3f})")

# ---------------------------------------------------------------------------
# 2. Q3: Held vs Freed Denominator-Cancellation Fallacy (Counterexamples!)
# ---------------------------------------------------------------------------
print("\n=== 2. Q3: DENOMINATOR CANCELLATION FALLACY (WHEN g_freed < g_held!) ===")
print("Exact identity: g_s(tau) = 1 - dgamma_gb^s(tau) / W_s(0)")
print("Inversion g_freed < g_held occurs whenever dgamma_freed / dgamma_held > W_freed(0) / W_held(0).")
print(f"{'Case':<26s} {'W_h(0)':>7s} {'W_f(0)':>7s} {'dg_h':>7s} {'dg_f':>7s} {'g_held':>8s} {'g_freed':>8s} {'Ordering':<18s}")
cases = [
    ("Card assumption",         0.60, 0.55, 0.36, 0.18),
    ("Moderate surf relax",     0.75, 0.45, 0.28, 0.20),
    ("Flips across 0.5 (!!)",   0.80, 0.45, 0.30, 0.25),
    ("Strong surf relax",       0.90, 0.40, 0.35, 0.22),
    ("Freed undoes tau (fake)", 0.75, 0.45, 0.45, 0.05),
]
for name, Wh, Wf, dgh, dgf in cases:
    gh = 1.0 - dgh / Wh
    gf = 1.0 - dgf / Wf
    order = "g_freed < g_held!" if gf < gh else "g_held <= g_freed"
    print(f"{name:<26s} {Wh:7.2f} {Wf:7.2f} {dgh:7.2f} {dgf:7.2f} {gh:8.3f} {gf:8.3f} {order:<18s}")

# ---------------------------------------------------------------------------
# 3. Q3: Continuum elastic shear energy to undo tau across 2h = 16 A freed slab
# ---------------------------------------------------------------------------
print("\n=== 3. Q3: ELASTIC SHEAR ENERGY TO SHEAR TWO 8 A SLABS (2h = 16 A) BY du ===")
print("U_shear / A = (1/2) G (du / (2h))^2 * (2h) = G * du^2 / (4h)")
h_A = 8.0
h_m = h_A * 1e-10
print(f"{'du (A)':>8s} {'strain %':>9s} {'U(G=6 GPa)':>12s} {'U(G=8.13 GPa)':>14s} {'U(G=10 GPa)':>12s}  [J/m^2]")
for du_A in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
    du_m = du_A * 1e-10
    strain_pct = 100.0 * du_A / (2.0 * h_A)
    vals = [G * 1e9 * du_m**2 / (4.0 * h_m) for G in (6.0, 8.132, 10.0)]
    print(f"{du_A:8.2f} {strain_pct:8.1f}% {vals[0]:12.4f} {vals[1]:14.4f} {vals[2]:12.4f}")

# ---------------------------------------------------------------------------
# 4. Q3: Exact 010_0.25.json geometry audit — Wigner-Seitz shift distances & PS4 slicing
# ---------------------------------------------------------------------------
src = "/tmp/gz_agy_b5fa5d8a6/db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json"
d = json.load(open(src))["relaxed_structures"]
M = np.array(d["lattice"]["matrix"], float)
X = np.array([s["xyz"] for s in d["sites"]], float)
F = np.array([s["abc"] for s in d["sites"]], float)
S = np.array([s["species"][0]["element"] for s in d["sites"]])
c = M[2, 2]
t1, t2 = M[1, :2], (M[0] + M[1])[:2]

# Wigner-Seitz shift distance distribution on the 6x9 = 54 grid
R2 = np.array([i * t1 + j * t2 for i in range(-2, 3) for j in range(-2, 3)])
grid54 = np.array([(i / 6.0) * t1 + (j / 9.0) * t2 for i in range(6) for j in range(9)])
ws_d = np.array([np.linalg.norm(tau - R2, axis=1).min() for tau in grid54])
print("\n=== 4. 010_0.25 54-POINT GRID: SHORTEST SHIFT |tau|_WS TO NEAREST EQUIVALENT (0,0) ===")
print(f"min={ws_d.min():.2f} A, median={np.median(ws_d):.2f} A, mean={ws_d.mean():.2f} A, p90={np.percentile(ws_d,90):.2f} A, max={ws_d.max():.2f} A")
# If boundary atoms undo HALF of |tau|_WS (or full |tau|_WS) across 16 A slab:
for frac, lbl in [(0.5, "half shift"), (1.0, "full shift")]:
    u_med = 8.132e9 * ((frac * np.median(ws_d) * 1e-10)**2) / (4.0 * h_m)
    u_max = 8.132e9 * ((frac * ws_d.max() * 1e-10)**2) / (4.0 * h_m)
    print(f"  Undo {lbl} (G=8.13 GPa, h=8 A): median du={frac*np.median(ws_d):.2f} A -> {u_med:.3f} J/m^2; max du={frac*ws_d.max():.2f} A -> {u_max:.3f} J/m^2")

# PS4 tetrahedra slicing audit across z-cutoffs
diff_f = F[:, None, :] - F[None, :, :]
diff_f -= np.round(diff_f)
dist = np.linalg.norm(diff_f @ M, axis=-1)
np.fill_diagonal(dist, 999.0)
P_idx = np.where(S == "P")[0]
S_idx = np.where(S == "S")[0]

print("\n=== 5. Q3 GEOMETRY BUG: HARD z-CUTOFF SLICING COVALENT PS4 TETRAHEDRA ===")
for cut in (7.50, 8.00, 8.50, 11.10):
    mask = (X[:, 2] < cut) | (X[:, 2] > c - cut)
    counts = {el: int((mask & (S == el)).sum()) for el in ("Li", "P", "S", "Cl")}
    split = []
    for p in P_idx:
        sn = [s for s in S_idx if dist[p, s] < 2.5]
        states = [bool(mask[p])] + [bool(mask[s]) for s in sn]
        if len(set(states)) > 1:
            s_in = [int(s) for s in sn if mask[s] != mask[p]]
            split.append((int(p), round(float(X[p, 2]), 3), s_in, [round(float(X[s, 2]), 3) for s in s_in], [round(float(dist[p, s]), 3) for s in s_in]))
    stoich_ok = (counts["Li"] == 6*counts["P"]) and (counts["S"] == 5*counts["P"]) and (counts["Cl"] == counts["P"])
    print(f"  cut={cut:5.2f} A: N={int(mask.sum()):2d} ({counts}) stoich={stoich_ok} | split_PS4={len(split)}")
    for item in split:
        print(f"    -> SEVERED PS4: P#{item[0]} (z={item[1]} A, free={bool(mask[item[0]])}) <-> S#{item[2]} (z={item[3]} A, d_PS={item[4]} A)")

# ---------------------------------------------------------------------------
# 6. Q4: Exact rigid-vs-relaxed ratio mismatch identity
# ---------------------------------------------------------------------------
print("\n=== 6. Q4: EXACT IDENTITY g_rel(tau) = 1 - [W_rig(0)/W_rel(0)] * (1 - g_rig(tau)) ===")
print("For same bound-state shift penalty dgamma_gb(tau), one ratio g CANNOT serve both rigid & relaxed DEM W!")
ratios = [1.2, 1.4, 1.6, 1.8, 2.0]
header = f"{'g_rig':>7s} | " + " | ".join(f"W_rig/W_rel={r:.1f}" for r in ratios)
print(header)
print("-" * len(header))
for g_rig in (0.55, 0.60, 0.65, 0.70, 0.75, 0.80):
    row = [1.0 - r * (1.0 - g_rig) for r in ratios]
    cells = [f"{v:14.3f}{'*' if v < 0.5 else ' '}" for v in row]
    print(f"{g_rig:7.2f} | " + " | ".join(cells))
print("(* marks cases where g_rig >= 0.5 passes '가', yet true g_rel < 0.5 FAILS DEM's 0.5x threshold!)")