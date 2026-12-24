#!/usr/bin/env python3
"""probe_q1_mechanics.py — Quantitative mechanics audit for Letter GZ (Q1).

Reproduces DEM continuum parameters from hub §6 (lines 109-135), compares
atomistic cohesive zone length vs twist-GB moire period vs contact diameter,
evaluates LEFM flat-punch edge-crack scaling, Read-Shockley twist energy,
and finite-disc phase variance on the 010_0.25 lattice (geometry only).
"""
import json
import math
import numpy as np

# ---------------------------------------------------------------------------
# 1. DEM continuum parameters (hub §6 lines 117-125)
# ---------------------------------------------------------------------------
D_um = 1.0
R_um = 0.5
a_um = 0.25                      # representative contact disc radius [um]
a_nm = a_um * 1e3                # 250 nm
a_m = a_um * 1e-6
A_b_um2 = math.pi * a_um**2      # 0.19635 um^2
d_um = 2.0 * math.sqrt(R_um**2 - a_um**2)  # 0.866025 um
d_nm = d_um * 1e3

E_star_GPa = 12.631              # E / [2(1 - nu^2)] from hub §6 line 124
E_prime_GPa = 2.0 * E_star_GPa   # plane-strain modulus E / (1 - nu^2) = 25.262 GPa
Kn_punch_MPa_nm = 2.0 * (E_star_GPa * 1e3) / (math.pi * a_nm)  # 32.164 MPa/nm
Kn_rod_MPa_nm = 25.47            # E / d from hub §6 line 120
E_GPa = Kn_rod_MPa_nm * d_nm / 1e3  # 22.058 GPa
nu = math.sqrt(1.0 - E_GPa / E_prime_GPa)  # ~0.356
G_GPa = E_GPa / (2.0 * (1.0 + nu))         # ~8.13 GPa

print("=== 1. DEM CONTINUUM PARAMETERS (HUB §6 REPRODUCTION) ===")
print(f"R = {R_um:.3f} um, a = {a_um:.3f} um (2a = {2*a_nm:.0f} nm), A_b = {A_b_um2:.5f} um^2, d = {d_um:.6f} um")
print(f"E* = {E_star_GPa:.3f} GPa, E' = 2E* = {E_prime_GPa:.3f} GPa")
print(f"Implied from E/d = 25.47 MPa/nm: E = {E_GPa:.3f} GPa, nu = {nu:.4f}, G = {G_GPa:.3f} GPa")
print(f"K_n (flat punch) = 2E*/(pi a) = {Kn_punch_MPa_nm:.3f} MPa/nm (hub §6: 32.16)")
print(f"K_n (BPM rod)    = E/d        = {Kn_rod_MPa_nm:.3f} MPa/nm")

# Check T_n,max and delta_c across literature W_f = 0.37 - 0.58 J/m^2 (and 0.5x)
print("\nT_n,max = sqrt(2 K_n W) = sqrt(4 E* W / (pi a))  [exact LEFM flat-punch pull-off!]:")
for label, W in [("0.5 * 0.37", 0.185), ("0.5 * 0.58", 0.290), ("W_f low", 0.37), ("W_f mid", 0.475), ("W_f high", 0.58)]:
    # 1 MPa/nm * 1 J/m^2 = 1e6 N/m^2 / 1e-9 m * 1 N/m = 1e15 (N/m^2)^2 -> sqrt = 31.6227766 MPa
    Kn_SI = Kn_punch_MPa_nm * 1e15   # N/m^3
    T_max_MPa = math.sqrt(2.0 * Kn_SI * W) / 1e6
    T_lefm_MPa = math.sqrt(4.0 * (E_star_GPa * 1e9) * W / (math.pi * a_m)) / 1e6
    delta_c_nm = (T_max_MPa * 1e6 / Kn_SI) * 1e9
    # Critical internal Griffith crack half-length at uniform stress T_max: c_G = 2 E* W / (pi T_max^2) = a/2
    c_G_nm = (2.0 * E_star_GPa * 1e9 * W / (math.pi * (T_max_MPa * 1e6)**2)) * 1e9
    print(f"  {label:10s} (W={W:.3f} J/m^2): T_n,max={T_max_MPa:6.2f} MPa (LEFM={T_lefm_MPa:6.2f}), delta_c={delta_c_nm:4.2f} nm, Griffith c_G={c_G_nm:.1f} nm (= a/2)")

# ---------------------------------------------------------------------------
# 2. Cohesive zone length vs Moire / dislocation period vs Contact size
# ---------------------------------------------------------------------------
print("\n=== 2. ATOMISTIC COHESIVE ZONE LENGTH l_cz ===")
print("Irwin l_cz = E' W / sigma_th^2  |  Dugdale-Barenblatt l_DB = (pi/8) E' W / sigma_th^2")
for W in (0.37, 0.475, 0.58):
    row = []
    for sig in (1.0, 2.0, 3.0, 4.0, 5.0):
        l_irwin_nm = (E_prime_GPa * 1e9 * W / (sig * 1e9)**2) * 1e9
        l_db_nm = (math.pi / 8.0) * l_irwin_nm
        row.append(f"sig={sig:.0f}GPa: {l_irwin_nm:.2f} ({l_db_nm:.2f}) nm")
    print(f"  W={W:.3f} J/m^2 -> " + " | ".join(row))

# Load 010_0.25 geometry ONLY (no energies!)
src = "/tmp/gz_agy_b5fa5d8a6/db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json"
d = json.load(open(src))["relaxed_structures"]
M = np.array(d["lattice"]["matrix"], float)
X = np.array([s["xyz"] for s in d["sites"]], float)
S = np.array([s["species"][0]["element"] for s in d["sites"]])
c = M[2, 2]
t1 = M[1, :2]
t2 = (M[0] + M[1])[:2]
b1_nm = np.linalg.norm(t1) / 10.0   # 0.7107 nm
b2_nm = np.linalg.norm(t2) / 10.0   # 1.0109 nm

print("\n=== 3. MOIRE / SCREW-DISLOCATION PERIOD D(theta) = b / (2 sin(theta/2)) vs 2a = 500 nm ===")
print(f"010_0.25 reduced surface vectors: b1 = {b1_nm:.4f} nm (t1), b2 = {b2_nm:.4f} nm (t2)")
l_cz_typ_nm = (math.pi / 8.0) * (E_prime_GPa * 1e9 * 0.475 / (3.0e9)**2) * 1e9  # Dugdale at W=0.475, sig=3 GPa
print(f"Reference Dugdale l_cz (W=0.475 J/m^2, sigma_th=3 GPa) = {l_cz_typ_nm:.2f} nm (Irwin = {l_cz_typ_nm*8/math.pi:.2f} nm)")
print(f"{'theta(deg)':>10s} {'D1(nm)':>9s} {'D2(nm)':>9s} {'2a/D1':>8s} {'2a/D2':>8s} {'D1/l_DB':>9s} {'D2/l_DB':>9s} {'gamma_RS(J/m^2)':>16s}")
# Read-Shockley estimate for square screw grid: gamma_RS ~ (G b / (2 pi)) * theta * (1 + ln(b / (2 pi r_0 theta)))
# Using r_0 ~ b/2 (core radius), b_eff = sqrt(b1*b2), 2 orthogonal screw arrays -> factor 2:
b_eff_m = math.sqrt(b1_nm * b2_nm) * 1e-9
r0_m = 0.5 * b_eff_m
for th_deg in (0.02, 0.05, 0.081, 0.10, 0.116, 0.20, 0.50, 1.0, 2.0, 5.0, 10.0):
    th = math.radians(th_deg)
    D1 = b1_nm / (2.0 * math.sin(th / 2.0))
    D2 = b2_nm / (2.0 * math.sin(th / 2.0))
    # Two perpendicular screw arrays in a twist boundary: E_el ~ (G b / (2 pi)) theta * ln(e b / (2 pi r0 theta))
    # (for each set: G b / (4 pi) * theta * ln(...); 2 orthogonal sets -> G b / (2 pi))
    arg = math.e * b_eff_m / (2.0 * math.pi * r0_m * th)
    gamma_RS = (G_GPa * 1e9 * b_eff_m / (2.0 * math.pi)) * th * math.log(max(arg, 1.0))
    print(f"{th_deg:10.3f} {D1:9.1f} {D2:9.1f} {2*a_nm/D1:8.2f} {2*a_nm/D2:8.2f} {D1/l_cz_typ_nm:9.1f} {D2/l_cz_typ_nm:9.1f} {gamma_RS:16.4f}")

# ---------------------------------------------------------------------------
# 4. Flat-punch edge-crack instability check
# ---------------------------------------------------------------------------
print("\n=== 4. FLAT-PUNCH EDGE-CRACK DRIVING FORCE AMPLIFICATION ===")
print("For a circular neck of radius a=250 nm, shrinking the ligament from a to a-c amplifies G = K_I^2/E* by (a/(a-c))^3:")
for c_edge_nm in (10, 25, 50, 75, 100):
    amp = (a_nm / (a_nm - c_edge_nm))**3
    print(f"  Edge weak-patch crack depth c = {c_edge_nm:3d} nm -> remaining radius {a_nm - c_edge_nm:3.0f} nm -> G / G_init = {amp:.2f}x")

# ---------------------------------------------------------------------------
# 5. Finite-disc twist average phase dependence using contact_gap.py proxy
# ---------------------------------------------------------------------------
print("\n=== 5. FINITE-DISC (2a = 500 nm) AVERAGING vs RANDOM CENTER PHASE tau_0 ===")
R_lat = np.array([i * M[0, :2] + j * M[1, :2] for i in range(-3, 4) for j in range(-3, 4)])
top = X[:, 2] > c - 8.0
bot = X[:, 2] < 8.0
an = (S == "S") | (S == "Cl")

def gap_proxy(tau, dmin=3.4):
    v = X[bot & an][None, :, :2] + tau - X[top & an][:, None, :2]
    r2 = ((v[:, :, None] + R_lat)**2).sum(-1).min(-1)
    z = X[bot & an][None, :, 2] + c - X[top & an][:, None, 2]
    m = r2 < dmin**2
    g = max((np.sqrt(dmin**2 - r2[m]) - z[m]).max(), -0.5) if m.any() else -0.5
    return math.exp(-max(g, 0.0))

# Precompute fine 60x85 lookup table of proxy f(u,v) on unit cell (t1, t2)
nu_g, nv_g = 60, 85
Tmat = np.column_stack([t1, t2])  # 2x2: tau = Tmat @ [u, v]
Tinv = np.linalg.inv(Tmat)
table = np.zeros((nu_g, nv_g))
for i in range(nu_g):
    for j in range(nv_g):
        tau = (i / nu_g) * t1 + (j / nv_g) * t2
        table[i, j] = gap_proxy(tau)
true_mean = table.mean()
true_p10 = np.percentile(table, 10)
true_min = table.min()
print(f"Proxy f(tau)=exp(-clip(gap,0)) on 60x85 grid: mean={true_mean:.4f}, p10={true_p10:.4f}, min={true_min:.4f}, f(0)={table[0,0]:.4f}")

# Sample uniform points inside a disc of radius a = 2500 A
rng = np.random.default_rng(42)
n_disc = 4000
rr = 2500.0 * np.sqrt(rng.random(n_disc))
phi = 2.0 * np.pi * rng.random(n_disc)
pts = np.column_stack([rr * np.cos(phi), rr * np.sin(phi)])  # (n_disc, 2) in A

# Also sample perimeter ring (within 20 nm of edge r in [2300, 2500] A) for initiation toughness!
rr_edge = np.sqrt(rng.uniform(2300.0**2, 2500.0**2, 1000))
phi_edge = 2.0 * np.pi * rng.random(1000)
pts_edge = np.column_stack([rr_edge * np.cos(phi_edge), rr_edge * np.sin(phi_edge)])

def eval_table(taus):
    uv = (taus @ Tinv.T) % 1.0
    ii = np.minimum((uv[:, 0] * nu_g).astype(int), nu_g - 1)
    jj = np.minimum((uv[:, 1] * nv_g).astype(int), nv_g - 1)
    return table[ii, jj]

n_phases = 200
phases_uv = rng.random((n_phases, 2))
phases_tau = phases_uv @ Tmat.T

print(f"{'theta(deg)':>10s} {'disc_mean':>10s} {'std':>8s} {'p05':>8s} {'min':>8s} {'edge_min_med':>13s} {'edge_p10_med':>13s}")
for th_deg in (0.00, 0.02, 0.05, 0.08, 0.10, 0.12, 0.20, 0.50, 1.00):
    th = math.radians(th_deg)
    # Local shift at position r: tau(r) = tau_0 + (R_theta - I) r
    c_t, s_t = math.cos(th) - 1.0, math.sin(th)
    dR = np.array([[c_t, -s_t], [s_t, c_t]])
    dtau_disc = pts @ dR.T
    dtau_edge = pts_edge @ dR.T
    means = []
    edge_mins = []
    edge_p10s = []
    for p0 in phases_tau:
        vals = eval_table(dtau_disc + p0)
        means.append(vals.mean())
        ev = eval_table(dtau_edge + p0)
        edge_mins.append(ev.min())
        edge_p10s.append(np.percentile(ev, 10))
    means = np.array(means)
    print(f"{th_deg:10.3f} {means.mean():10.4f} {means.std():8.4f} {np.percentile(means,5):8.4f} {means.min():8.4f} {np.median(edge_mins):13.4f} {np.median(edge_p10s):13.4f}")