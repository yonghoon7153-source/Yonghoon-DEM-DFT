#!/usr/bin/env python3
"""probe_q5_q6_stats.py — Quantitative audit of Q5 (DFT 8-point check, PBE no-D3,
selection blind spots, pooled delta) and Q6 (reading rule decision bands, missing-point
0/1 imputation failure modes, spacing-scan local-minimum trap on 010_0.25.json, and
54-point grid symmetry / quadrature error).
"""
import json
import math
import numpy as np

# ---------------------------------------------------------------------------
# 1. Q6: Exact decision bands for '가' / '나' / '다' under T6 + D1
# ---------------------------------------------------------------------------
print("=== 1. Q6: DECISION BANDS FOR '가' (>=0.5) / '나' (<0.5) / '다' (UNDECIDED) ===")
N = 54
print(f"Note: T6 allows up to k=3 missing out of N={N}: 3/54 = {100*3/N:.2f}% (> 5.00% stated in card line 92!)")
print(f"{'delta':>6s} {'k_miss':>6s} {'g_obs_for_나 (<)':>17s} {'g_obs_for_가 (>=)':>17s} {'Undecided width':>16s}")
for delta in (0.03, 0.05, 0.08, 0.10, 0.12, 0.15):
    for k in (0, 1, 2, 3):
        g_ga = (N / (N - k)) * (0.5 + delta)
        g_na = (N / (N - k)) * (0.5 - delta - k / N)
        width = g_ga - g_na
        if (delta in (0.05, 0.10, 0.15)) or (k in (0, 3)):
            print(f"{delta:6.2f} {k:6d} {g_na:17.4f} {g_ga:17.4f} {width:16.4f}")

# ---------------------------------------------------------------------------
# 2. Q6: Concrete failure modes of T6 g=0 / g=1 imputation
# ---------------------------------------------------------------------------
print("\n=== 2. Q6: COUNTEREXAMPLES BREAKING T6 (g=0 / g=1) WORST-CASE IMPUTATION ===")
g_obs_A = 0.58
delta_A = 0.04
g_ga_imp = (51 * g_obs_A + 3 * 0.0) / 54.0
g_true_A = (51 * g_obs_A + 3 * (-0.5)) / 54.0
g_true_A2 = (51 * g_obs_A + 3 * (-1.0)) / 54.0
print(f"  Case A (unclamped repulsive missing points, g_obs={g_obs_A}, delta={delta_A}, k=3):")
print(f"    Imputed g=0 -> mean={g_ga_imp:.4f}, mean-delta={g_ga_imp-delta_A:.4f} >= 0.5 (TRIGGERS '가'!)")
print(f"    True g=-0.5 -> mean={g_true_A:.4f}, mean-delta={g_true_A-delta_A:.4f} (< 0.5!)")
print(f"    True g=-1.0 -> mean={g_true_A2:.4f} (< 0.5 even at delta=0!)")

g_obs_B = 0.41
delta_B = 0.04
g_na_imp = (51 * g_obs_B + 3 * 1.0) / 54.0
g_true_B = (51 * g_obs_B + 3 * 1.5) / 54.0
print(f"  Case B (missing high-g points when g_max>1, g_obs={g_obs_B}, delta={delta_B}, k=3):")
print(f"    Imputed g=1 -> mean={g_na_imp:.4f}, mean+delta={g_na_imp+delta_B:.4f} < 0.5 (TRIGGERS '나'!)")
print(f"    True g=1.5  -> mean={g_true_B:.4f}, mean+delta={g_true_B+delta_B:.4f} (>= 0.5!)")

# ---------------------------------------------------------------------------
# 3. Q5: Monte Carlo audit of DFT 8-point selection blind spots & pooled delta
# ---------------------------------------------------------------------------
print("\n=== 3. Q5: MONTE CARLO AUDIT OF DFT 8-POINT CHECK ({#6, #27} PER SWEEP) ===")
rng = np.random.default_rng(2026)
n_trials = 20000

miss_spike = 0
for _ in range(n_trials):
    g_true = rng.uniform(0.15, 0.95, 53)
    g_uma = g_true.copy()
    sp = rng.choice(53, 2, replace=False)
    g_uma[sp] += 0.35
    order = np.argsort(g_uma)
    err6 = abs(g_uma[order[5]] - g_true[order[5]])
    err27 = abs(g_uma[order[26]] - g_true[order[26]])
    if max(err6, err27) <= 0.15:
        miss_spike += 1
print(f"  Scenario 1 (2 OOD overbinding spikes +0.35 causing false g_max>1.1): DFT miss rate = {100*miss_spike/n_trials:.2f}%")

miss_worst5 = 0
for _ in range(n_trials):
    g_true = np.linspace(0.05, 0.98, 53)
    err = rng.normal(0.0, 0.04, 53)
    err[:5] += rng.choice([-0.40, 0.40], 5)
    g_uma = g_true + err
    order = np.argsort(g_uma)
    if max(abs(g_uma[order[5]] - g_true[order[5]]), abs(g_uma[order[26]] - g_true[order[26]])) <= 0.15:
        miss_worst5 += 1
print(f"  Scenario 2 (large +-0.40 errors on 5 worst clashing sites):          DFT miss rate = {100*miss_worst5/n_trials:.2f}%")

n_pass = 0
n_under_bound = 0
n_bad_max = 0
for _ in range(n_trials):
    e1 = rng.normal(0.05, 0.10, 53)
    e2 = rng.normal(0.05, 0.10, 53)
    g_base = np.linspace(0.1, 0.95, 53)
    o1, o2 = np.argsort(g_base + e1), np.argsort(g_base + e2)
    sample = np.array([abs(e1[o1[5]]), abs(e1[o1[26]]), abs(e2[o2[5]]), abs(e2[o2[26]])])
    delta_hat = sample.max()
    if delta_hat <= 0.15:
        n_pass += 1
        if abs(e1.mean()) > delta_hat or abs(e2.mean()) > delta_hat:
            n_under_bound += 1
        if max(np.abs(e1).max(), np.abs(e2).max()) > 0.25:
            n_bad_max += 1
print(f"  Scenario 3 (N(0.05,0.10) errors across 2 sweeps): D1 pass rate={100*n_pass/n_trials:.1f}%,")
print(f"    among passes: P(true |mean_err| > delta_hat)={100*n_under_bound/max(n_pass,1):.1f}%, P(true max_err > 0.25)={100*n_bad_max/max(n_pass,1):.1f}%")

n_kill_freed = 0
deltas_held = []
deltas_freed = []
for _ in range(n_trials):
    dh = np.abs(rng.normal(0.0, 0.12, 2)).max()
    df = np.abs(rng.normal(0.0, 0.03, 2)).max()
    deltas_held.append(dh)
    deltas_freed.append(df)
    if df <= 0.08 and dh > 0.15:
        n_kill_freed += 1
print(f"  Scenario 4 (held noisy sd=0.12, freed accurate sd=0.03):")
print(f"    P(held kills entire card when freed has delta<=0.08) = {100*n_kill_freed/n_trials:.1f}%")
print(f"    Median pooled delta = {np.median(np.maximum(deltas_held, deltas_freed)):.3f} vs freed-only median delta = {np.median(deltas_freed):.3f}")

# ---------------------------------------------------------------------------
# 4. Q5: PBE-no-D3 dispersion omission at widened gaps (Israelachvili d0=0.165 nm)
# ---------------------------------------------------------------------------
print("\n=== 4. Q5: DISPERSION (vdW) OMISSION AT WIDENED GAPS (ISRAELACHVILI d0 = 0.165 nm) ===")
d0_nm = 0.165
for AH_zJ in (100.0, 150.0, 200.0):  # polarizable sulfide solid A_H ~ 100-200 zJ (1-2e-19 J)
    AH = AH_zJ * 1e-21
    w0 = AH / (12.0 * math.pi * (d0_nm * 1e-9)**2)
    w10 = AH / (12.0 * math.pi * ((d0_nm + 0.10) * 1e-9)**2)
    w15 = AH / (12.0 * math.pi * ((d0_nm + 0.15) * 1e-9)**2)
    w20 = AH / (12.0 * math.pi * ((d0_nm + 0.20) * 1e-9)**2)
    ratio_vdw_15 = w15 / w0  # = (0.165/0.315)^2 = 0.2744
    # Compare for weak site (g_PBE=0.10 at e=1.5A) vs moderate site (g_PBE=0.55 at e=1.0A) with W_PBE(0)=0.45
    g_weak_pbe, g_weak_d3 = 0.10, (0.045 + w15) / (0.45 + w0)
    g_mid_pbe, g_mid_d3 = 0.55, (0.2475 + w10) / (0.45 + w0)
    print(f"  A_H={AH_zJ:5.0f} zJ: W_vdw(e=0)={w0:.3f}, (1.0A)={w10:.3f}, (1.5A)={w15:.3f}, (2.0A)={w20:.3f} J/m^2 [W_vdw(1.5)/W_vdw(0)={ratio_vdw_15:.3f}]")
    print(f"    Weak site (e=1.5A, g_PBE=0.10 -> g_D3={g_weak_d3:.3f}, {g_weak_d3-g_weak_pbe:+.3f}) | Mid site (e=1.0A, g_PBE=0.55 -> g_D3={g_mid_d3:.3f}, {g_mid_d3-g_mid_pbe:+.3f})")

# ---------------------------------------------------------------------------
# 5. Q6: Actual 010_0.25.json 54-point spacing-scan / <1.5 A clash / trap & symmetry audit
# ---------------------------------------------------------------------------
print("\n=== 5. Q6: 010_0.25.json 54-POINT GRID AUDIT (CLASHES, SPACING TRAP, SYMMETRY, QUADRATURE) ===")
src = "/tmp/gz_agy_b5fa5d8a6/db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json"
d = json.load(open(src))["relaxed_structures"]
M = np.array(d["lattice"]["matrix"], float)
X = np.array([s["xyz"] for s in d["sites"]], float)
S = np.array([s["species"][0]["element"] for s in d["sites"]])
c = M[2, 2]
t1, t2 = M[1, :2], (M[0] + M[1])[:2]
R_lat = np.array([i * M[0, :2] + j * M[1, :2] for i in range(-3, 4) for j in range(-3, 4)])
top = X[:, 2] > c - 8.0
bot = X[:, 2] < 8.0
an = (S == "S") | (S == "Cl")

def rz(tau, A, B):
    v = X[B][None, :, :2] + tau - X[A][:, None, :2]
    return ((v[:, :, None] + R_lat)**2).sum(-1).min(-1), X[B][None, :, 2] + c - X[A][:, None, 2]

def near(tau, e):
    r2, z = rz(tau, top, bot)
    return float(np.sqrt(r2 + (z + e)**2).min())

def gap_an(tau, dmin=3.4):
    r2, z = rz(tau, top & an, bot & an)
    m = r2 < dmin**2
    return float(max((np.sqrt(dmin**2 - r2[m]) - z[m]).max(), -0.5)) if m.any() else -0.5

e_grid = np.arange(-0.25, 3.01, 0.25)
grid54 = [(i, j, (i / 6.0) * t1 + (j / 9.0) * t2) for i in range(6) for j in range(9)]

n_clash_e0 = 0
n_clash_em025 = 0
n_high_gap = 0
n_window_clash = 0
gaps54 = []
min_d_in_win = []

for i, j, tau in grid54:
    d_m025 = near(tau, -0.25)
    d_0 = near(tau, 0.0)
    g_a = gap_an(tau)
    gaps54.append(g_a)
    if d_0 < 1.5:
        n_clash_e0 += 1
    if d_m025 < 1.5:
        n_clash_em025 += 1
    ok_e = [e for e in e_grid if near(tau, e) >= 1.5]
    e_first = ok_e[0]
    e_rig_est = max(e_first, 0.25 * round(max(g_a, 0.0) / 0.25))
    if e_rig_est >= 1.25:
        n_high_gap += 1
    wmd = min(near(tau, e_rig_est + de) for de in (-0.50, -0.25, 0.0, 0.25, 0.50))
    min_d_in_win.append(wmd)
    if wmd < 1.5:
        n_window_clash += 1

gaps54 = np.array(gaps54)
print(f"  54-point grid rigid clashes (<1.5 A): at e=-0.25 A: {n_clash_em025}/54; at e=0.00 A: {n_clash_e0}/54")
print(f"  Positions with rigid anion gap >= 1.25 A (freed local-min trap risk, window excludes e<=0.50 A): {n_high_gap}/54 ({100*n_high_gap/54:.1f}%)")
print(f"  Positions where 5-pt window (e_rig-0.50..+0.50) feeds rigid overlap <1.5 A into FIRE: {n_window_clash}/54 ({100*n_window_clash/54:.1f}%, min d={min(min_d_in_win):.2f} A)")
print(f"  Gap percentiles on 54 grid: (0,0)={gaps54[0]:.2f}, median={np.median(gaps54):.2f}, p90={np.percentile(gaps54,90):.2f}, max={gaps54.max():.2f} A")

# Check 2D reflection / inversion symmetries of gap(i,j) on 6x9 grid
G2 = gaps54.reshape(6, 9)
for label, G_alt in [
    ("(-i, -j) inversion", np.array([[G2[(-i)%6, (-j)%9] for j in range(9)] for i in range(6)])),
    ("(-i,  j) mirror t1", np.array([[G2[(-i)%6, j] for j in range(9)] for i in range(6)])),
    ("( i, -j) mirror t2", np.array([[G2[i, (-j)%9] for j in range(9)] for i in range(6)])),
]:
    diff = np.abs(G2 - G_alt)
    print(f"  Grid symmetry check {label}: max|diff|={diff.max():.4f} A, median={np.median(diff):.4f} A")

def grid_pts(n, m, o=(0.0, 0.0)):
    return [((i + o[0]) / n) * t1 + ((j + o[1]) / m) * t2 for i in range(n) for j in range(m)]

q_fine = np.array([gap_an(t) for t in grid_pts(36, 54)])
for name, fn in [
    ("contact_gap smooth exp(-q+)", lambda q: np.exp(-np.clip(q, 0, None))),
    ("sharp steric wall exp(-3*q+)", lambda q: np.exp(-3.0 * np.clip(q, 0, None))),
    ("step/branch jump (q<0.5: 0.9, else 0.2)", lambda q: np.where(q < 0.5, 0.9, 0.2)),
    ("narrow coherent well (q<0.0: 1.0, else 0.35)", lambda q: np.where(q < 0.0, 1.0, 0.35)),
]:
    ref = fn(q_fine).mean()
    rng_q = np.random.default_rng(3)
    errs = [abs(fn(np.array([gap_an(t) for t in grid_pts(6, 9, o)])).mean() - ref) for o in rng_q.random((12, 2))]
    err0 = abs(fn(gaps54).mean() - ref)
    print(f"  Quadrature 6x9 [{name:44s}]: ref={ref:.4f}, err@(0,0)={err0:.4f}, max_err(12 shifts)={max(errs):.4f}")