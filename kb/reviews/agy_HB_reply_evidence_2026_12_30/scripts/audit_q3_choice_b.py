#!/usr/bin/env python3
"""Independent audit of Choice B (arrangement_scale.py) using ONLY allowed files
(cells.json, uma.jsonl.gz, arrangement_scale.out). NO forbidden imports!"""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import gzip
import itertools
import json
import math
import numpy as np

RAW = f"{_REPO_ROOT}/db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901"
INP = f"{_REPO_ROOT}/db/inputs/cascade_metal_site_2026_12_29"

C = json.load(open(f"{INP}/cells.json", encoding="utf-8"))
REC = [json.loads(ln) for ln in gzip.open(f"{RAW}/uma.jsonl.gz", "rt", encoding="utf-8")]

V = np.array(C["voids"], float)       # 116 voids
FRAME = np.array(C["frame_pos"], float)[:28]
SYM = list(C["frame_sym"][:28])
CELL = np.array(C["cell"], float)
INV = np.linalg.inv(CELL)
A0 = float(CELL[0, 0])
VOL = abs(np.linalg.det(CELL))
KB = 8.617333262e-5
KE_EV_A = 14.39964547842567  # e^2 / (4 pi eps0) in eV * A

def mic(d):
    f = d @ INV
    return (f - np.round(f)) @ CELL

def near(X, Y):
    return np.linalg.norm(mic(X[:, None] - Y[None]), axis=-1)

# 1. Exact Ewald pairwise interaction matrix on [FRAME (28) + V (116)] = 144 sites
def build_ewald_matrix(pos, cell, alpha=0.28, rcut=16.0, kcut=4):
    """Exact 3D Ewald matrix M such that E_coul = q^T M q (in eV, for neutral q)."""
    n = len(pos)
    L = cell[0, 0]  # cubic cell check
    assert np.allclose(cell, np.eye(3) * L)
    inv = np.linalg.inv(cell)
    vol = L ** 3
    from scipy.special import erfc
    M = np.zeros((n, n), float)
    # Self term
    np.fill_diagonal(M, -alpha / math.sqrt(math.pi))
    # Real space sum over periodic images
    nmax = int(math.ceil(rcut / L)) + 1
    d0 = (pos[:, None] - pos[None]) @ inv
    d0 = (d0 - np.round(d0)) @ cell
    for ix, iy, iz in itertools.product(range(-nmax, nmax + 1), repeat=3):
        shift = np.array([ix, iy, iz], float) * L
        r = np.linalg.norm(d0 + shift[None, None, :], axis=-1)
        mask = (r > 1e-9) & (r < rcut)
        val = np.zeros_like(r)
        val[mask] = 0.5 * erfc(alpha * r[mask]) / r[mask]
        M += val
    # Reciprocal space sum
    twopi_L = 2.0 * math.pi / L
    for hx, hy, hz in itertools.product(range(-kcut, kcut + 1), repeat=3):
        if hx == 0 and hy == 0 and hz == 0:
            continue
        kvec = np.array([hx, hy, hz], float) * twopi_L
        k2 = float(kvec @ kvec)
        pref = (2.0 * math.pi / vol) * math.exp(-k2 / (4.0 * alpha * alpha)) / k2
        kr = pos @ kvec
        # cos(k.(ri - rj)) = cos(kri)cos(krj) + sin(kri)sin(krj)
        c, s = np.cos(kr), np.sin(kr)
        M += pref * (np.outer(c, c) + np.outer(s, s))
    return M * KE_EV_A

print("=== 1. BUILDING INDEPENDENT EWALD POINT-CHARGE MODEL ON 116 VOIDS ===")
ALL_POS = np.vstack([FRAME, V])
M_EW = build_ewald_matrix(ALL_POS, CELL, alpha=0.30, rcut=15.0, kcut=5)
# Verify neutrality & sanity: Madelung constant of NaCl-like test not needed, check convergence vs kcut=6
M_EW2 = build_ewald_matrix(ALL_POS, CELL, alpha=0.30, rcut=16.0, kcut=6)
print(f"Ewald matrix shape={M_EW.shape}, max diff vs tighter cutoff={np.abs(M_EW - M_EW2).max():.2e} eV")

# Site energies (interaction with framework) and pair energies (Li-Li) for host and Li7
q_host = np.array([5.0 if s == "P" else (-2.0 if s == "S" else -1.0) for s in SYM])
q_li7 = np.array([5.0 if s == "P" else -2.0 for s in SYM])

# Distance matrix among 116 voids
D_VV = near(V, V)
print(f"Void-void min nonzero dist = {D_VV[D_VV > 1e-4].min():.3f} A")

# 2. Regress UMA relaxed energies against exact Ewald point-charge energy!
print("\n=== 2. INDEPENDENT REGRESSION: UMA ENERGIES vs POINT-CHARGE EWALD (eV/cell) ===")
def get_unique_uma_configs(cell):
    best = {}
    for r in REC:
        c, _, k = r["task"].partition("/")
        if c != cell or k[0] not in "rh":
            continue
        for e, pos in [(r["E"], r["pos"])] + [(q["E"], q["pos"]) for q in r.get("q", [])]:
            pos, el = np.array(pos), np.array(r["sym"])
            d = mic(pos[el == "P"][:, None] - FRAME[None, :4])
            j = np.linalg.norm(d, axis=-1).argmin(1)
            lab = tuple(sorted(int(i) for i in near(pos[el == "Li"] - d[np.arange(4), j].mean(0), V).argmin(1)))
            best[lab] = min(e, best.get(lab, 9e9))
    return best

M_ff = M_EW[:28, :28]
M_fv = M_EW[:28, 28:]
M_vv = M_EW[28:, 28:]

for cell, name, qf in (("Li7", "Li7PS6", q_li7), ("host", "Li6PS5Cl", q_host)):
    best = get_unique_uma_configs(cell)
    labs = list(best.keys())
    y = np.array([best[o] for o in labs])
    # Exact point-charge Ewald energy
    s_vec = 2.0 * (qf @ M_fv) + np.diag(M_vv)
    e_ff = float(qf @ M_ff @ qf)
    x_ew = []
    min_d = []
    for o in labs:
        idx = np.array(o)
        e_val = e_ff + s_vec[idx].sum() + 2.0 * M_vv[np.ix_(idx, idx)][np.triu_indices(len(idx), 1)].sum()
        x_ew.append(e_val)
        dmat = D_VV[np.ix_(idx, idx)]
        min_d.append(dmat[np.triu_indices(len(idx), 1)].min())
    x_ew = np.array(x_ew)
    min_d = np.array(min_d)
    ok = min_d >= 2.3  # match arrangement_scale.py filter (no Li-Li < 2.3 A)
    for tag, mask in [("all unique", np.ones(len(y), bool)), ("min_d>=2.3A", ok)]:
        xv, yv = x_ew[mask], y[mask]
        slope, intercept = np.polyfit(xv, yv, 1)
        pred = slope * xv + intercept
        res = yv - pred
        r_corr = float(np.corrcoef(xv, yv)[0, 1])
        rmse = float(np.sqrt(np.mean(res ** 2)))
        max_err = float(np.max(np.abs(res)))
        # Reduced major axis (orthogonal/geometric-mean) slope & effective dielectric eps_eff = 1/slope
        rma_slope = slope / r_corr
        print(f"  {name:9s} [{tag:11s}] N={mask.sum():3d}: OLS slope={slope:.4f} (eps_eff={1/slope:.2f}), RMA slope={rma_slope:.4f} (eps_eff={1/rma_slope:.2f}), r={r_corr:.3f} (R^2={r_corr**2:.3f}), std(y)={yv.std():.4f}, RMSE={rmse:.4f} eV/cell ({rmse/4:.4f}/fu), max|res|={max_err:.4f} eV/cell")

# 3. Analyze the regression dilution & self-contradiction in arrangement_scale.out!
print("\n=== 3. REGRESSION-DILUTION & SELF-CONTRADICTION AUDIT OF arrangement_scale.out ===")
# Printed numbers from kb/reviews/claude_HB_repro_2026_12_30/arrangement_scale.out:
printed_reg = [
    ("Li7PS6",   101, 1.28, 1.01, 1.50, 0.75, 0.132, 0.200),
    ("Li6PS5Cl", 191, 0.82, 0.62, 1.07, 0.65, 0.061, 0.080),
]
for name, N, k_ols, b_lo, b_hi, r, scat, std_y in printed_reg:
    r2 = r ** 2
    k_rma = k_ols / r
    k_rev = k_ols / r2
    std_x = std_y * r / k_ols
    print(f"  {name:9s}: N={N}, k_OLS={k_ols:.2f} [{b_lo:.2f}, {b_hi:.2f}], r={r:.2f}, R^2={r2:.3f} (unexplained variance={100*(1-r2):.1f}%)")
    print(f"             std(y)={std_y:.3f}, residual_RMSE={scat:.3f} eV/cell ({scat/4:.4f} eV/fu), implied std(x)={std_x:.4f}")
    print(f"             RMA slope (std_y/std_x) = {k_rma:.2f} (NOT {k_ols:.2f}!), reverse-OLS slope = {k_rev:.2f}")
print(f"  Slope ratio Li7PS6 / Li6PS5Cl: OLS = {1.28/0.82:.2f}x, RMA = {(1.28/0.75)/(0.82/0.65):.2f}x")

# 4. Run Thermodynamic Integration (from beta=0 to beta=1/kT) on OUR independent screened Ewald lattice model
# to test scale factor sensitivity from f = 0.05 to 0.25 (corresponding to eps_eff ~ 14 to 4, matching UMA!)
# Let's calibrate f_ewald so that f_ewald = 1.0 matches the host OLS slope and check 0.6x..1.5x of that!
print("\n=== 4. INDEPENDENT THERMODYNAMIC INTEGRATION ON SCREENED EWALD LATTICE MODEL ===")
# Wait: match exact site counts of metal_site.py / arrangement_scale.py:
# Li7: 28 Li on 116 voids; host: 24 Li on 116 voids
# P2 (Zn_P): 1 Zn(+2) on P[0], 27 Li on 116 voids; Li2 (Zn_Li): 1 Zn(+2) on void[v_zn] + 22 Li on remaining 115 voids
# P3 (M3_P): 1 M(+3) on P[0], 26 Li; Li3 (M3_Li): 1 M(+3) on 48h + 21 Li
# P4 (Ge_P): 1 Ge(+4) on P[0], 25 Li; Li4 (Ge_Li): 1 Ge(+4) on 48h + 20 Li
# Hard-core exclusion: two cations closer than 1.70 A forbidden (same RMIN=1.70 in metal_site.py; also test 2.3 A penalty!)
# Let's find which voids are closest to host Li sites (48h) so M_Li sits on a 48h site, and include kT*ln(12) = kT*ln(48/4) metal-site factor!
host_li = np.array(C["host"]["pos"])[28:]
li_home_void = int(near(host_li[:1], V).argmin(1)[0])
print(f"Chosen M_Li void index = {li_home_void} (dist to host Li[0] = {near(host_li[:1], V)[0, li_home_void]:.3f} A)")

# Use effective dielectric scale from our independent Ewald regression:
# For host (min_d>=2.3), OLS slope ~ 1/eps_eff; let's compute exact OLS slope for host and Li7 first
best_h = get_unique_uma_configs("host")
s_h = 2.0 * (q_host @ M_fv) + np.diag(M_vv)
e_ff_h = float(q_host @ M_ff @ q_host)
xh_all, yh_all, md_h = [], [], []
for o, e in best_h.items():
    idx = np.array(o)
    xh_all.append(e_ff_h + s_h[idx].sum() + 2.0 * M_vv[np.ix_(idx, idx)][np.triu_indices(len(idx), 1)].sum())
    yh_all.append(e)
    dmat = D_VV[np.ix_(idx, idx)]
    md_h.append(dmat[np.triu_indices(len(idx), 1)].min())
xh_all, yh_all, md_h = np.array(xh_all), np.array(yh_all), np.array(md_h)
ok_h = md_h >= 2.3
k_host_ew = float(np.polyfit(xh_all[ok_h], yh_all[ok_h], 1)[0])
r_host_ew = float(np.corrcoef(xh_all[ok_h], yh_all[ok_h])[0, 1])

best_7 = get_unique_uma_configs("Li7")
s_7 = 2.0 * (q_li7 @ M_fv) + np.diag(M_vv)
e_ff_7 = float(q_li7 @ M_ff @ q_li7)
x7_all, y7_all, md_7 = [], [], []
for o, e in best_7.items():
    idx = np.array(o)
    x7_all.append(e_ff_7 + s_7[idx].sum() + 2.0 * M_vv[np.ix_(idx, idx)][np.triu_indices(len(idx), 1)].sum())
    y7_all.append(e)
    dmat = D_VV[np.ix_(idx, idx)]
    md_7.append(dmat[np.triu_indices(len(idx), 1)].min())
x7_all, y7_all, md_7 = np.array(x7_all), np.array(y7_all), np.array(md_7)
ok_7 = md_7 >= 2.3
k_li7_ew = float(np.polyfit(x7_all[ok_7], y7_all[ok_7], 1)[0])
r_li7_ew = float(np.corrcoef(x7_all[ok_7], y7_all[ok_7])[0, 1])
print(f"Pure-Ewald calibration: host OLS={k_host_ew:.5f} (RMA={k_host_ew/r_host_ew:.5f}), Li7 OLS={k_li7_ew:.5f} (RMA={k_li7_ew/r_li7_ew:.5f}), Li7/host={k_li7_ew/k_host_ew:.2f}x")

# Build fast MC thermodynamic integration from beta=0 (infinite T) to beta=1/(kT) for screened Ewald model!
# Pair matrix P_mat[i,j] = 2 * M_vv[i,j] * scale + hard_core_penalty (if dist < 2.3 A, add +10 eV; note soft penalty matches arrangement_scale.py comment!)
PEN = (D_VV < 2.3) & (~np.eye(len(V), dtype=bool))

def make_model_params(kind, scale, pen_eV=10.0, loc_relax_eV=0.0):
    """Returns (site_energies[M], pair_matrix[M,M], n_li) on available voids."""
    if kind == "Li7":
        qf = q_li7.copy(); n_li = 28; avail = np.arange(len(V))
        extra_s = np.zeros(len(V))
    elif kind == "host":
        qf = q_host.copy(); n_li = 24; avail = np.arange(len(V))
        extra_s = np.zeros(len(V))
    elif kind.startswith("P"):
        q = int(kind[1])
        qf = q_host.copy(); qf[0] = float(q); n_li = 24 + (5 - q); avail = np.arange(len(V))
        # Optional local relaxation perturbation on first-shell voids around P[0] (dist < 4.0 A)
        d_m = near(V, FRAME[0:1])[:, 0]
        extra_s = np.where(d_m < 4.0, loc_relax_eV, 0.0)
    elif kind.startswith("Li"):
        q = int(kind[2])
        qf = q_host.copy(); n_li = 24 - q
        # Metal sits at li_home_void with charge q; Li occupies remaining voids (excluding < 2.3 A from metal via penalty)
        avail = np.array([i for i in range(len(V)) if i != li_home_void])
        d_m = D_VV[avail, li_home_void]
        extra_s = 2.0 * q * M_vv[li_home_void, avail] * scale + np.where(d_m < 2.3, pen_eV, 0.0) + np.where((d_m >= 2.3) & (d_m < 4.0), loc_relax_eV, 0.0)
    else:
        raise ValueError(kind)
    s = (2.0 * (qf @ M_fv[:, avail]) + np.diag(M_vv)[avail]) * scale + extra_s
    P = 2.0 * M_vv[np.ix_(avail, avail)] * scale + pen_eV * PEN[np.ix_(avail, avail)]
    np.fill_diagonal(P, 0.0)
    return s, P, n_li

def ti_free_energy(s, P, n_li, T, n_betas=16, n_steps=4000, seed=0):
    """Exact-style Metropolis MC thermodynamic integration:
    F(beta_target) - F(0) = int_0^{beta_target} <E>_beta d(beta),
    with F(0) = -kT ln C(M, n_li).
    Then F_conf = F(beta_target) - E_min (where E_min is ground-state energy found by annealing)."""
    rng = np.random.default_rng(seed)
    M = len(s)
    beta_t = 1.0 / (KB * T)
    # Gauss-Legendre quadrature on [0, beta_t]
    nodes, weights = np.polynomial.legendre.leggauss(n_betas)
    betas = 0.5 * beta_t * (nodes + 1.0)
    w_b = 0.5 * beta_t * weights

    # Initialize random valid occupation
    occ = np.zeros(M, dtype=bool)
    occ[rng.choice(M, n_li, replace=False)] = True
    # Track local field h[j] = s[j] + sum_{i in occ} P[i, j]
    h = s + P[occ].sum(axis=0)
    E = float(s[occ].sum() + 0.5 * P[np.ix_(occ, occ)].sum())
    E_min = E

    mean_E = np.zeros(n_betas)
    for bi, beta in enumerate(betas):
        occ_idx = np.where(occ)[0].tolist()
        emp_idx = np.where(~occ)[0].tolist()
        # Burn-in + sample
        n_burn = n_steps // 3
        esum = 0.0
        for step in range(n_burn + n_steps):
            ia = rng.integers(len(occ_idx))
            ib = rng.integers(len(emp_idx))
            a = occ_idx[ia]; b = emp_idx[ib]
            # dE when moving Li from a -> b: h[b] - h[a] - P[a, b]
            dE = h[b] - h[a] - P[a, b]
            if dE <= 0.0 or rng.random() < math.exp(-beta * dE):
                occ[a] = False; occ[b] = True
                occ_idx[ia] = b; emp_idx[ib] = a
                h += P[b] - P[a]
                E += dE
                if E < E_min:
                    E_min = E
            if step >= n_burn:
                esum += E
        mean_E[bi] = esum / n_steps

    # Extra low-T quench to find clean E_min
    occ_idx = np.where(occ)[0].tolist()
    emp_idx = np.where(~occ)[0].tolist()
    for beta_q in (beta_t * 2.0, beta_t * 5.0, beta_t * 20.0):
        for _ in range(n_steps // 2):
            ia = rng.integers(len(occ_idx)); ib = rng.integers(len(emp_idx))
            a = occ_idx[ia]; b = emp_idx[ib]
            dE = h[b] - h[a] - P[a, b]
            if dE <= 0.0 or rng.random() < math.exp(-beta_q * dE):
                occ[a] = False; occ[b] = True
                occ_idx[ia] = b; emp_idx[ib] = a
                h += P[b] - P[a]; E += dE
                if E < E_min: E_min = E

    # beta * F(beta_t) = -ln C(M, n_li) + int_0^{beta_t} <E>_beta d(beta)
    ln_W0 = math.lgamma(M + 1) - math.lgamma(n_li + 1) - math.lgamma(M - n_li + 1)
    F_tot = (-ln_W0 + float(np.sum(w_b * mean_E))) / beta_t
    return F_tot - E_min, E_min

# Run sweep across relative scale factors rel_f in [0.6, 0.8, 1.0, 1.3, 1.5] around base_scale = k_host_ew
# Note: in our Ewald model, k_host_ew is the OLS host scale (~0.0175) and k_li7_ew is ~1.5x larger!
# Let's test base = k_host_ew / 0.82 (so rel_f=0.82 matches host OLS, rel_f=1.28 matches Li7 OLS, rel_f=1.50 matches bootstrap upper bound!)
base_scale = k_host_ew / 0.82
print(f"Using pure-Ewald base_scale = {base_scale:.5f} (so f=0.82 matches host OLS {k_host_ew:.5f}; Li7 OLS is at f={k_li7_ew/base_scale:.2f})")
print(f"\n{'T':>4s} {'f':>5s} | {'Zn(P-Li)':>9s} {'M3+(P-Li)':>9s} {'Ge(P-Li)':>9s} | {'Zn-Ge':>7s} | {'host/fu':>8s} {'Li7/fu':>8s}")
for T in (723.0, 823.0):
    metal_site_term = KB * T * math.log(12.0)  # 48 Li sites vs 4 P sites -> -kT ln(4/48) = +kT ln(12)
    for rel_f in (0.6, 0.8, 1.0, 1.3, 1.5):
        sc = base_scale * rel_f
        res = {}
        for knd in ("Li7", "host", "P2", "Li2", "P3", "Li3", "P4", "Li4"):
            s_m, P_m, n_li = make_model_params(knd, sc)
            f_c, _ = ti_free_energy(s_m, P_m, n_li, T, n_betas=16, n_steps=4500, seed=100)
            res[knd] = f_c
        zn = res["P2"] - res["Li2"] + metal_site_term
        m3 = res["P3"] - res["Li3"] + metal_site_term
        ge = res["P4"] - res["Li4"] + metal_site_term
        print(f"{T:4.0f} {rel_f:5.2f} | {zn:+9.3f} {m3:+9.3f} {ge:+9.3f} | {zn-ge:+7.3f} | {res['host']/4:+8.3f} {res['Li7']/4:+8.3f}")

# Also test local chemical/relaxation perturbation (±0.10 eV on first-shell Li around dopant!) at T=823, f=1.0
print("\nLocal chemical/bond-relaxation sensitivity (perturbing 1st-shell Li site energies by ±0.08 eV around M) at 823 K, f=1.0:")
sc = base_scale * 1.0
metal_site_term = KB * 823.0 * math.log(12.0)
for dP, dLi, tag in [(0.0, 0.0, "unperturbed"), (+0.08, -0.08, "P-shell +0.08 / Li-shell -0.08"), (-0.08, +0.08, "P-shell -0.08 / Li-shell +0.08")]:
    vals = []
    for q in ("2", "3", "4"):
        sp, Pp, np_ = make_model_params("P"+q, sc, loc_relax_eV=dP)
        sl, Pl, nl_ = make_model_params("Li"+q, sc, loc_relax_eV=dLi)
        fp, _ = ti_free_energy(sp, Pp, np_, 823.0, n_betas=16, n_steps=4500, seed=200)
        fl, _ = ti_free_energy(sl, Pl, nl_, 823.0, n_betas=16, n_steps=4500, seed=200)
        vals.append(fp - fl + metal_site_term)
    print(f"  {tag:32s}: Zn={vals[0]:+.3f}, M3+={vals[1]:+.3f}, Ge={vals[2]:+.3f} eV")
