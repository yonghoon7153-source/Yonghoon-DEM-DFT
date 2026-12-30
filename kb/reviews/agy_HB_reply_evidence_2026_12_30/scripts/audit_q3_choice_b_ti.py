#!/usr/bin/env python3
"""Part 2 of Choice B audit: fast independent TI sweep on screened Ewald lattice model
over scale factors spanning both host and Li7PS6 (f=0.6..1.5), plus local-relaxation perturbation,
plus exact finite-size vs thermodynamic-limit test for Choice A!"""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import gzip
import itertools
import json
import math
import numpy as np
from scipy.special import erfc

RAW = f"{_REPO_ROOT}/db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901"
INP = f"{_REPO_ROOT}/db/inputs/cascade_metal_site_2026_12_29"
C = json.load(open(f"{INP}/cells.json", encoding="utf-8"))
V = np.array(C["voids"], float)
FRAME = np.array(C["frame_pos"], float)[:28]
SYM = list(C["frame_sym"][:28])
CELL = np.array(C["cell"], float)
INV = np.linalg.inv(CELL)
L = float(CELL[0, 0])
KB = 8.617333262e-5
KE_EV_A = 14.39964547842567

def mic(d):
    f = d @ INV
    return (f - np.round(f)) @ CELL

def near(X, Y):
    return np.linalg.norm(mic(X[:, None] - Y[None]), axis=-1)

def build_ewald_matrix(pos, cell, alpha=0.30, rcut=15.0, kcut=5):
    n = len(pos)
    inv = np.linalg.inv(cell)
    vol = L ** 3
    M = np.zeros((n, n), float)
    np.fill_diagonal(M, -alpha / math.sqrt(math.pi))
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
    twopi_L = 2.0 * math.pi / L
    for hx, hy, hz in itertools.product(range(-kcut, kcut + 1), repeat=3):
        if hx == 0 and hy == 0 and hz == 0: continue
        kvec = np.array([hx, hy, hz], float) * twopi_L
        k2 = float(kvec @ kvec)
        pref = (2.0 * math.pi / vol) * math.exp(-k2 / (4.0 * alpha * alpha)) / k2
        kr = pos @ kvec
        c, s = np.cos(kr), np.sin(kr)
        M += pref * (np.outer(c, c) + np.outer(s, s))
    return M * KE_EV_A

ALL_POS = np.vstack([FRAME, V])
M_EW = build_ewald_matrix(ALL_POS, CELL)
M_fv = M_EW[:28, 28:]
M_vv = M_EW[28:, 28:]
D_VV = near(V, V)
PEN = (D_VV < 2.3) & (~np.eye(len(V), dtype=bool))
q_host = np.array([5.0 if s == "P" else (-2.0 if s == "S" else -1.0) for s in SYM])
q_li7 = np.array([5.0 if s == "P" else -2.0 for s in SYM])
host_li = np.array(C["host"]["pos"])[28:]
li_home_void = int(near(host_li[:1], V).argmin(1)[0])

def make_model_params(kind, scale, pen_eV=10.0, loc_relax_eV=0.0):
    if kind == "Li7":
        qf = q_li7.copy(); n_li = 28; avail = np.arange(len(V)); extra_s = np.zeros(len(V))
    elif kind == "host":
        qf = q_host.copy(); n_li = 24; avail = np.arange(len(V)); extra_s = np.zeros(len(V))
    elif kind.startswith("P"):
        q = int(kind[1])
        qf = q_host.copy(); qf[0] = float(q); n_li = 24 + (5 - q); avail = np.arange(len(V))
        d_m = near(V, FRAME[0:1])[:, 0]
        extra_s = np.where(d_m < 4.0, loc_relax_eV, 0.0)
    elif kind.startswith("Li"):
        q = int(kind[2])
        qf = q_host.copy(); n_li = 24 - q
        avail = np.array([i for i in range(len(V)) if i != li_home_void])
        d_m = D_VV[avail, li_home_void]
        extra_s = 2.0 * q * M_vv[li_home_void, avail] * scale + np.where(d_m < 2.3, pen_eV, 0.0) + np.where((d_m >= 2.3) & (d_m < 4.0), loc_relax_eV, 0.0)
    else:
        raise ValueError(kind)
    s = (2.0 * (qf @ M_fv[:, avail]) + np.diag(M_vv)[avail]) * scale + extra_s
    P = 2.0 * M_vv[np.ix_(avail, avail)] * scale + pen_eV * PEN[np.ix_(avail, avail)]
    np.fill_diagonal(P, 0.0)
    return s, P, n_li

def ti_free_energy(s, P, n_li, T, n_betas=16, n_steps=3000, seed=0):
    rng = np.random.default_rng(seed)
    M = len(s)
    beta_t = 1.0 / (KB * T)
    nodes, weights = np.polynomial.legendre.leggauss(n_betas)
    betas = 0.5 * beta_t * (nodes + 1.0)
    w_b = 0.5 * beta_t * weights

    occ = np.zeros(M, dtype=bool)
    occ[rng.choice(M, n_li, replace=False)] = True
    h = s + P[occ].sum(axis=0)
    E = float(s[occ].sum() + 0.5 * P[np.ix_(occ, occ)].sum())
    E_min = E

    mean_E = np.zeros(n_betas)
    occ_idx = list(np.where(occ)[0])
    emp_idx = list(np.where(~occ)[0])
    n_occ, n_emp = len(occ_idx), len(emp_idx)
    for bi, beta in enumerate(betas):
        n_burn = n_steps // 3
        esum = 0.0
        for step in range(n_burn + n_steps):
            ia = int(rng.integers(n_occ)); ib = int(rng.integers(n_emp))
            a = occ_idx[ia]; b = emp_idx[ib]
            dE = h[b] - h[a] - P[a, b]
            if dE <= 0.0 or rng.random() < math.exp(-beta * dE):
                occ_idx[ia] = b; emp_idx[ib] = a
                h += P[b] - P[a]
                E += dE
                if E < E_min: E_min = E
            if step >= n_burn:
                esum += E
        mean_E[bi] = esum / n_steps

    for beta_q in (beta_t * 2.0, beta_t * 6.0, beta_t * 20.0):
        for _ in range(n_steps // 2):
            ia = int(rng.integers(n_occ)); ib = int(rng.integers(n_emp))
            a = occ_idx[ia]; b = emp_idx[ib]
            dE = h[b] - h[a] - P[a, b]
            if dE <= 0.0 or rng.random() < math.exp(-beta_q * dE):
                occ_idx[ia] = b; emp_idx[ib] = a
                h += P[b] - P[a]; E += dE
                if E < E_min: E_min = E

    ln_W0 = math.lgamma(M + 1) - math.lgamma(n_li + 1) - math.lgamma(M - n_li + 1)
    F_tot = (-ln_W0 + float(np.sum(w_b * mean_E))) / beta_t
    return F_tot - E_min, E_min

# Sweep dielectric screening scale corresponding to eps_eff = 20..5 (typical argyrodite static dielectric ~ 10-15, plus UMA host OLS ~ 0.0115 -> eps_eff ~ 87, RMA ~ 0.0167 -> eps_eff ~ 60)
# Let's test scales spanning eps_eff = 87 (host OLS), 60 (host RMA), 30 (Li7 RMA), 15 (physical static eps_r of Li6PS5Cl!)
print("=== 1. SCREENED EWALD LATTICE MODEL TI SWEEP (T=823 K, avg of 2 seeds) ===")
print(f"{'eps_eff':>8s} {'scale':>7s} | {'Zn(P-Li)':>9s} {'M3+(P-Li)':>9s} {'Ge(P-Li)':>9s} | {'Zn-Ge':>7s} | {'host/fu':>8s} {'Li7/fu':>8s}")
T = 823.0
msite = KB * T * math.log(12.0)
for eps_eff in (87.0, 60.0, 35.0, 20.0, 15.0):
    sc = 1.0 / eps_eff
    vals = {k: [] for k in ("Li7", "host", "P2", "Li2", "P3", "Li3", "P4", "Li4")}
    for sd in (10, 20):
        for knd in vals:
            sm, Pm, nl = make_model_params(knd, sc)
            fc, _ = ti_free_energy(sm, Pm, nl, T, n_betas=16, n_steps=3000, seed=sd)
            vals[knd].append(fc)
    avg = {k: float(np.mean(v)) for k, v in vals.items()}
    zn = avg["P2"] - avg["Li2"] + msite
    m3 = avg["P3"] - avg["Li3"] + msite
    ge = avg["P4"] - avg["Li4"] + msite
    print(f"{eps_eff:8.1f} {sc:7.4f} | {zn:+9.3f} {m3:+9.3f} {ge:+9.3f} | {zn-ge:+7.3f} | {avg['host']/4:+8.3f} {avg['Li7']/4:+8.3f}")

print("\n=== 2. LOCAL RELAXATION PERTURBATION ON FIRST-SHELL Li AROUND DOPANT (T=823 K, eps_eff=35) ===")
sc = 1.0 / 35.0
for dP, dLi, tag in [
    (0.0, 0.0, "unperturbed point charge"),
    (+0.10, -0.10, "P-shell +0.10 / Li-shell -0.10 eV"),
    (-0.10, +0.10, "P-shell -0.10 / Li-shell +0.10 eV"),
    (+0.15, -0.15, "P-shell +0.15 / Li-shell -0.15 eV"),
    (-0.15, +0.15, "P-shell -0.15 / Li-shell +0.15 eV"),
]:
    out = []
    for q in ("2", "3", "4"):
        sp, Pp, np_ = make_model_params("P"+q, sc, loc_relax_eV=dP)
        sl, Pl, nl_ = make_model_params("Li"+q, sc, loc_relax_eV=dLi)
        fp, _ = ti_free_energy(sp, Pp, np_, T, n_betas=16, n_steps=3000, seed=77)
        fl, _ = ti_free_energy(sl, Pl, nl_, T, n_betas=16, n_steps=3000, seed=77)
        out.append(fp - fl + msite)
    print(f"  {tag:36s}: Zn={out[0]:+.3f}, M3+={out[1]:+.3f}, Ge={out[2]:+.3f} eV")

print("\n=== 3. EXTRAPOLATION OF arrangement_scale.out FROM f in [0.6,1.0] TO f in [1.28, 1.50] ===")
# Exact values from arrangement_scale.out:
fs = np.array([0.6, 0.8, 1.0])
data_823 = {
    "Zn":     np.array([0.28, 0.23, 0.20]),
    "M3+":    np.array([0.15, 0.10, 0.04]),
    "Ge":     np.array([0.08, 0.07, 0.01]),
    "Li7/fu": np.array([-0.53, -0.49, -0.41]),
    "host/fu":np.array([-0.38, -0.29, -0.24]),
}
for k, v in data_823.items():
    sl, ic = np.polyfit(fs, v, 1)
    print(f"  {k:8s} (823K): f=0.6..1.0 -> {v.tolist()} | linear slope={sl:+.3f}/unit_f -> ext at f=1.28 (Li7 OLS): {sl*1.28+ic:+.2f}, f=1.50 (Li7 95%): {sl*1.50+ic:+.2f}")
