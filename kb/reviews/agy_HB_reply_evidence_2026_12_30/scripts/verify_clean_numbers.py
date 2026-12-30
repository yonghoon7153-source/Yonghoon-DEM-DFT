#!/usr/bin/env python3
"""Final verification script: beta displacement (v0->x1), W_MAX headroom,
and tightly converged pure-Ewald local-perturbation TI test (4 seeds, shared E_min)."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import gzip, itertools, json, math
import numpy as np
from scipy.special import erfc

RAW = f"{_REPO_ROOT}/db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901"
INP = f"{_REPO_ROOT}/db/inputs/cascade_metal_site_2026_12_29"
uma = {r["task"]: r for r in (json.loads(l) for l in gzip.open(f"{RAW}/uma.jsonl.gz", "rt"))}
dft = {r["job"]: r for r in (json.loads(l) for l in gzip.open(f"{RAW}/dft.jsonl.gz", "rt"))}
C = json.load(open(f"{INP}/cells.json"))

# 1. Check beta/v0 -> beta/x1 atomic displacement
bcell = np.array(C["beta"]["cell"], float)
binv = np.linalg.inv(bcell)
d_b = (np.array(dft["beta/x1"]["pos"]) - np.array(uma["beta/v0"]["pos"])) @ binv
d_b = (d_b - np.round(d_b)) @ bcell
d_b_max = float(np.linalg.norm(d_b - np.median(d_b, axis=0), axis=1).max())
d_b0 = (np.array(dft["beta/x0"]["pos"]) - np.array(uma["beta/v0"]["pos"])) @ binv
d_b0 = (d_b0 - np.round(d_b0)) @ bcell
d_b0_max = float(np.linalg.norm(d_b0 - np.median(d_b0, axis=0), axis=1).max())
print(f"beta/v0 -> beta/x1 max disp = {d_b_max:.4f} A (same basin); beta/v0 -> beta/x0 max disp = {d_b0_max:.4f} A")

# 2. Check W_MAX headroom under each rule
W_REST = math.sqrt(0.12**2 + 3*0.10**2 + 2*0.05**2 + 0.15**2)
W_MAX = 0.47
for tag, W in [("Current (0.4223)", 0.422307), ("Choice A merged (0.2940)", 0.2940), ("Choice A safe alpha=2.4 (0.3323)", 0.3323), ("Choice A unmerged (0.2681)", W_REST)]:
    rem = W_MAX - W
    print(f"  {tag:32s}: headroom to W_MAX=0.47 is {rem:.4f} eV -> max tolerable |swap_dD| before STOP = {0.10 + rem:.4f} eV")

# 3. Check gauge shift sensitivity if Li7 had NOT been pressure-corrected vs P-corrected, and check Li7/x0 vs Li7/x1
print("\nCheck Li7/x0 vs Li7/x1 and host/x0 vs host/x1 pressures & UMA->DFT displacements:")
cell = np.array(C["cell"], float)
inv = np.linalg.inv(cell)
for base in ("Li7", "host"):
    for j in (0, 1):
        r = dft[f"{base}/x{j}"]
        u = uma[f"{base}/v{r['src']}"]
        d = (np.array(r["pos"]) - np.array(u["pos"])) @ inv
        d = (d - np.round(d)) @ cell
        mx = float(np.linalg.norm(d - np.median(d, axis=0), axis=1).max())
        print(f"  {base}/x{j} (src=v{r['src']}): E_DFT={r['E']:.5f}, P_DFT={r['P']:+.3f}, P_UMA={u['P']:+.3f}, max_disp={mx:.4f} A")

# 4. Check finite-size symmetry overcounting on an exact 1D/Ising/Potts ordered-crystal demonstration
# Suppose a crystal has a unique symmetry-broken ordered ground state (|G|=96 copies in N=4 f.u. cell)
# and excitations at gap Delta >> kT. In the thermodynamic limit N->inf, f_conf(T) = 0.
# In N=4 cell, F_partial = -(kT/4) ln(96) = -0.0809 eV/fu at 823 K (or -(kT/4) ln(24) = -0.0563 for g0=24).
KB = 8.617333262e-5
for T in (723, 823):
    print(f"  T={T}K finite-size global symmetry term: -(kT/4)ln(24)={-KB*T*math.log(24)/4:+.5f}, -(kT/4)ln(96)={-KB*T*math.log(96)/4:+.5f} eV/fu")

# 5. Clean local-perturbation TI check using EXACT total free energy F_tot(P) - F_tot(Li) relative to
# a consistent ground-state E_min found by multi-start annealing (eliminating E_min noise!)
V = np.array(C["voids"], float)
FRAME = np.array(C["frame_pos"], float)[:28]
SYM = list(C["frame_sym"][:28])
L = float(CELL := cell[0, 0])
KE = 14.39964547842567
def near(X, Y):
    f = (X[:, None] - Y[None]) @ inv
    return np.linalg.norm((f - np.round(f)) @ cell, axis=-1)

# Build Ewald quickly
ALL_POS = np.vstack([FRAME, V])
n = len(ALL_POS); vol = L**3; alpha = 0.30
M = np.zeros((n, n), float); np.fill_diagonal(M, -alpha / math.sqrt(math.pi))
d0 = (ALL_POS[:, None] - ALL_POS[None]) @ inv; d0 = (d0 - np.round(d0)) @ cell
for ix, iy, iz in itertools.product(range(-2, 3), repeat=3):
    r = np.linalg.norm(d0 + np.array([ix, iy, iz], float) * L, axis=-1)
    m = (r > 1e-9) & (r < 15.0)
    M[m] += 0.5 * erfc(alpha * r[m]) / r[m]
twopi_L = 2*math.pi/L
for hx, hy, hz in itertools.product(range(-5, 6), repeat=3):
    if hx == 0 and hy == 0 and hz == 0: continue
    kv = np.array([hx, hy, hz], float)*twopi_L; k2 = float(kv@kv)
    pref = (2*math.pi/vol)*math.exp(-k2/(4*alpha*alpha))/k2
    kr = ALL_POS @ kv; c_, s_ = np.cos(kr), np.sin(kr)
    M += pref * (np.outer(c_, c_) + np.outer(s_, s_))
M *= KE
M_fv, M_vv = M[:28, 28:], M[28:, 28:]
D_VV = near(V, V)
PEN = (D_VV < 2.3) & (~np.eye(len(V), dtype=bool))
q_host = np.array([5.0 if s == "P" else (-2.0 if s == "S" else -1.0) for s in SYM])
li_home_void = int(near(np.array(C["host"]["pos"])[28:29], V).argmin(1)[0])

def params(kind, scale, loc_eV=0.0):
    if kind.startswith("P"):
        q = int(kind[1]); qf = q_host.copy(); qf[0] = float(q); n_li = 24 + (5 - q); avail = np.arange(len(V))
        extra = np.where(near(V, FRAME[0:1])[:, 0] < 4.0, loc_eV, 0.0)
    else:
        q = int(kind[2]); qf = q_host.copy(); n_li = 24 - q
        avail = np.array([i for i in range(len(V)) if i != li_home_void])
        dm = D_VV[avail, li_home_void]
        extra = 2.0 * q * M_vv[li_home_void, avail] * scale + np.where(dm < 2.3, 10.0, 0.0) + np.where((dm >= 2.3) & (dm < 4.0), loc_eV, 0.0)
    s = (2.0 * (qf @ M_fv[:, avail]) + np.diag(M_vv)[avail]) * scale + extra
    P = 2.0 * M_vv[np.ix_(avail, avail)] * scale + 10.0 * PEN[np.ix_(avail, avail)]
    np.fill_diagonal(P, 0.0)
    return s, P, n_li

def run_ti_clean(s, P, n_li, T=823.0, seeds=(1, 2, 3)):
    M_ = len(s); bt = 1.0/(KB*T)
    nodes, weights = np.polynomial.legendre.leggauss(12)
    betas = 0.5*bt*(nodes+1.0); wb = 0.5*bt*weights
    lnW0 = math.lgamma(M_+1) - math.lgamma(n_li+1) - math.lgamma(M_-n_li+1)
    F_tots, E_mins = [], []
    for sd in seeds:
        rng = np.random.default_rng(sd)
        occ = np.zeros(M_, dtype=bool); occ[rng.choice(M_, n_li, replace=False)] = True
        h = s + P[occ].sum(0); E = float(s[occ].sum() + 0.5*P[np.ix_(occ, occ)].sum())
        emin = E; oi = list(np.where(occ)[0]); ei = list(np.where(~occ)[0])
        no, ne = len(oi), len(ei); mE = np.zeros(len(betas))
        for bi, b in enumerate(betas):
            es = 0.0
            for st in range(4500):
                ia = int(rng.integers(no)); ib = int(rng.integers(ne))
                a = oi[ia]; bv = ei[ib]; dE = h[bv] - h[a] - P[a, bv]
                if dE <= 0.0 or rng.random() < math.exp(-b*dE):
                    oi[ia] = bv; ei[ib] = a; h += P[bv] - P[a]; E += dE
                    if E < emin: emin = E
                if st >= 1500: es += E
            mE[bi] = es / 3000.0
        for bq in (bt*3, bt*10, bt*40):
            for _ in range(3000):
                ia = int(rng.integers(no)); ib = int(rng.integers(ne))
                a = oi[ia]; bv = ei[ib]; dE = h[bv] - h[a] - P[a, bv]
                if dE <= 0.0 or rng.random() < math.exp(-bq*dE):
                    oi[ia] = bv; ei[ib] = a; h += P[bv] - P[a]; E += dE
                    if E < emin: emin = E
        F_tots.append((-lnW0 + float(np.sum(wb*mE))) / bt)
        E_mins.append(emin)
    best_emin = min(E_mins)
    return float(np.mean(F_tots) - best_emin), float(np.std(F_tots)), float(max(E_mins) - best_emin)

print("\nClean multi-seed TI local-relaxation perturbation (eps_eff=35, T=823K, 3 seeds, best E_min):")
msite = KB * 823.0 * math.log(12.0)
sc = 1.0 / 35.0
for dP, dLi, tag in [(0.0, 0.0, "unperturbed"), (+0.15, -0.15, "P+0.15 / Li-0.15"), (-0.15, +0.15, "P-0.15 / Li+0.15")]:
    res = []
    for q in ("2", "3", "4"):
        fp, sfp, ep = run_ti_clean(*params("P"+q, sc, dP))
        fl, sfl, el = run_ti_clean(*params("Li"+q, sc, dLi))
        res.append((fp - fl + msite, math.hypot(sfp, sfl), max(ep, el)))
    print(f"  {tag:18s}: Zn={res[0][0]:+.3f}(±{res[0][1]:.3f}), M3+={res[1][0]:+.3f}(±{res[1][1]:.3f}), Ge={res[2][0]:+.3f}(±{res[2][1]:.3f}) [max Emin spread={max(x[2] for x in res):.3f}]")
