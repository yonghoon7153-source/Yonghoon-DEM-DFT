#!/usr/bin/env python3
"""Independent reproduction and deep stress-test of Choice A (arrangement_bound.py)."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import gzip
import itertools
import json
import numpy as np

RAW = f"{_REPO_ROOT}/db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901"
INP = f"{_REPO_ROOT}/db/inputs/cascade_metal_site_2026_12_29"
GAUGE_JSON = f"{_REPO_ROOT}/db/properties/cascade_metal_site_gauge_reading_2026_12_30.json"

C = json.load(open(f"{INP}/cells.json", encoding="utf-8"))
REC = [json.loads(ln) for ln in gzip.open(f"{RAW}/uma.jsonl.gz", "rt", encoding="utf-8")]
DFT = {r["job"]: r for r in (json.loads(ln) for ln in gzip.open(f"{RAW}/dft.jsonl.gz", "rt", encoding="utf-8"))}
GAUGE = json.load(open(GAUGE_JSON, encoding="utf-8"))

V = np.array(C["voids"])
FRAME = np.array(C["frame_pos"])[:28]
CELL = np.array(C["cell"])
SYM = np.array(C["frame_sym"])[:28]
INV = np.linalg.inv(CELL)
A0 = CELL[0, 0]
KB = 8.617333262e-5

def mic(d):
    f = d @ INV
    return (f - np.round(f)) @ CELL

def near(X, Y):
    return np.linalg.norm(mic(X[:, None] - Y[None]), axis=-1)

# 1. Build F-43m group (96 ops) and check distortion residuals
ops = set()
max_frame_err = 0.0
max_void_err = 0.0
for pe in itertools.permutations(range(3)):
    for sg in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)):
        for t in ((0, 0, 0), (0, 0.5, 0.5), (0.5, 0, 0.5), (0.5, 0.5, 0)):
            move = lambda X: (X - FRAME[0])[:, pe] * np.array(sg) + np.array(t) * A0 + FRAME[0]
            df = near(move(FRAME), FRAME)
            dv = near(move(V), V)
            j, g = df.argmin(1), dv.argmin(1)
            max_frame_err = max(max_frame_err, float(df[np.arange(28), j].max()))
            max_void_err = max(max_void_err, float(dv[np.arange(len(V)), g].max()))
            assert len(set(j)) == 28 and (SYM[j] == SYM).all() and len(set(g)) == len(V)
            ops.add(tuple(g))
G = np.array(sorted(ops))
print(f"=== 1. SYMMETRY GROUP AUDIT ===")
print(f"Group order = {len(G)}, max_frame_distortion = {max_frame_err:.4f} A, max_void_distortion = {max_void_err:.4f} A")
# Check full closure over ALL 96x96 pairs (arrangement_bound only checked G[:12] x G)
Gset = set(map(tuple, G))
closed_all = all(tuple(a[b]) in Gset for a in G for b in G)
print(f"Full 96x96 closure = {closed_all}")

def extract_minima(cell, dedup_top_h=False):
    got = {}
    max_li_void_dist = 0.0
    second_nearest_ratio = []
    n_records_total = 0
    n_unconv = 0
    for r in REC:
        c, _, n = r["task"].partition("/")
        if c != cell or n[0] not in "rh":
            continue
        items = [(r["E"], r["pos"], r.get("fmax", 0.0), r["task"])] if (n[0] == "r" or not dedup_top_h) else []
        for idx, q in enumerate(r.get("q", [])):
            items.append((q["E"], q["pos"], q.get("fmax", 0.0), f"{r['task']}#{idx}"))
        for e, pos, fmax, tag in items:
            n_records_total += 1
            if fmax >= 0.0101:
                n_unconv += 1
            pos, s = np.array(pos), np.array(r["sym"])
            d = mic(pos[s == "P"][:, None] - FRAME[None, :4])
            j = np.linalg.norm(d, axis=-1).argmin(1)
            assert len(set(j)) == 4
            dists = near(pos[s == "Li"] - d[np.arange(4), j].mean(0), V)
            k = dists.argmin(1)
            assert len(set(k)) == len(k)
            d1 = dists[np.arange(len(k)), k]
            part = np.partition(dists, 1, axis=1)[:, 1]
            max_li_void_dist = max(max_li_void_dist, float(d1.max()))
            second_nearest_ratio.append(float((d1 / part).max()))
            im = {tuple(sorted(g[k])) for g in G}
            got.setdefault(min(im), [[], len(im), []])
            got[min(im)][0].append(e)
            got[min(im)][2].append((e, tag, fmax))
    return got, n_records_total, n_unconv, max_li_void_dist, max(second_nearest_ratio)

def share(E, g, T):
    E = np.asarray(E, float)
    g = np.asarray(g, float)
    return float(-KB * T * np.log((g * np.exp(-(E - E.min()) / (KB * T))).sum()) / 4.0)

def merged(E, g, tol=0.003):
    out = []
    for e, n in sorted(zip(E, g)):
        if out and e - out[-1][0] <= tol:
            out[-1][1] = max(out[-1][1], n)
        else:
            out.append([e, n])
    return [x[0] for x in out], [x[1] for x in out]

print("\n=== 2. REPRODUCTION & DECOMPOSITION OF F_partial ===")
DATA = {}
for cell, name in (("Li7", "Li7PS6"), ("host", "Li6PS5Cl")):
    M_raw, ntot, nunconv, dmax, rmax = extract_minima(cell, dedup_top_h=False)
    M_nodup, ntot_nd, _, _, _ = extract_minima(cell, dedup_top_h=True)
    E = np.array([min(x[0]) for x in M_raw.values()])
    g = np.array([x[1] for x in M_raw.values()])
    order = np.argsort(E)
    E, g = E[order], g[order]
    DATA[cell] = (E, g, M_raw)
    spreads = [max(x[0]) - min(x[0]) for x in M_raw.values()]
    print(f"\n{name}:")
    print(f"  records (as in script, double-counting h top): {ntot}; unique quenches+starts: {ntot_nd}; fmax>0.01: {nunconv}")
    print(f"  distinct canonical orbits: {len(E)}, sum(g)={g.sum()}, g_min={g.min()}, g_max={g.max()}, g_0(ground state)={g[0]}")
    print(f"  max Li-to-nearest-void dist = {dmax:.3f} A, max(d1/d2) = {rmax:.3f}")
    print(f"  spread inside same orbit: max={max(spreads):.4f}, >0.005 count={sum(s>0.005 for s in spreads)}")
    print(f"  lowest 10 orbits dE (eV/cell) & g_i: {[(round(float(e-E[0]),4), int(gi)) for e, gi in zip(E[:10], g[:10])]}")
    for T in (723, 823):
        f_unm = share(E, g, T)
        Em, gm = merged(E, g, 0.003)
        f_mrg = share(Em, gm, T)
        f_g0_only = -KB * T * np.log(g[0]) / 4.0
        f_no_sym = share(E, np.ones_like(g), T)
        f_no_sym_mrg = share(Em, np.ones(len(Em)), T)
        # Fraction of F_partial coming purely from single-ground-state 96-fold symmetry factor:
        frac_g0_unm = f_g0_only / f_unm * 100.0
        frac_g0_mrg = f_g0_only / f_mrg * 100.0
        # Effective number of orbits contributing: Z / g_0
        Z_over_g0_unm = (g * np.exp(-(E - E[0]) / (KB * T))).sum() / g[0]
        Z_over_g0_mrg = (np.array(gm) * np.exp(-(np.array(Em) - Em[0]) / (KB * T))).sum() / gm[0]
        print(f"  T={T}K:")
        print(f"    unmerged={f_unm:+.4f}, merged(3meV)={f_mrg:+.4f} eV/fu (merged orbits={len(Em)})")
        print(f"    SINGLE ground-state symmetry term -kT*ln(g0={g[0]})/4 = {f_g0_only:+.4f} eV/fu ({frac_g0_unm:.1f}% of unm, {frac_g0_mrg:.1f}% of mrg!)")
        print(f"    WITHOUT global |G|=96 factor (g_i/96): unm={f_unm - (-KB*T*np.log(96)/4):+.4f}, mrg={f_mrg - (-KB*T*np.log(96)/4):+.4f} eV/fu")
        print(f"    Effective orbit multiplicity Z/g0: unm={Z_over_g0_unm:.2f}, mrg={Z_over_g0_mrg:.2f}")

print("\n=== 3. SENSITIVITY OF CHOICE A TO UMA ENERGY ERRORS & SCALE COMPRESSION ===")
E_h, g_h, _ = DATA["host"]
Em_h, gm_h = merged(E_h, g_h, 0.003)
Em_h, gm_h = np.array(Em_h), np.array(gm_h)
dE_h = E_h - E_h[0]
dEm_h = Em_h - Em_h[0]

# Check actual UMA vs DFT energy splittings on host and Li7!
print("Empirical UMA vs DFT splittings on v0, v1, v2 (eV/cell):")
uma_dict = {r["task"]: r for r in REC}
for base in ("Li7", "host"):
    eu = np.array([uma_dict[f"{base}/v{i}"]["E"] for i in range(3)])
    esp = np.array([DFT[f"{base}/s{i}"]["E"] for i in range(3)])
    eu -= eu[0]; esp -= esp[0]
    ratios = [esp[i]/eu[i] if abs(eu[i]) > 1e-4 else np.nan for i in (1, 2)]
    print(f"  {base:5s}: dE_UMA={np.round(eu,4)}, dE_DFT_sp={np.round(esp,4)}, DFT/UMA ratio={[round(x,3) for x in ratios]}")
    # Also relaxed DFT x0 vs x1
    x0, x1 = DFT[f"{base}/x0"], DFT[f"{base}/x1"]
    s0, s1 = x0["src"], x1["src"]
    du_rx = uma_dict[f"{base}/v{s1}"]["E"] - uma_dict[f"{base}/v{s0}"]["E"]
    dd_rx = x1["E"] - x0["E"]
    print(f"         relaxed DFT (v{s1}-v{s0}): dE_UMA={du_rx:+.4f}, dE_DFT_rx={dd_rx:+.4f}, ratio={dd_rx/du_rx:.3f}")

print("\nScale-factor sensitivity (if true DFT splittings = alpha * dE_UMA) for host at 823 K:")
lo_823_rule = GAUGE["gauge"]["eps_host"]["823"]["lo"]
W_rest = np.sqrt(0.12**2 + 3*0.10**2 + 2*0.05**2 + 0.15**2)
for alpha in (0.7, 0.85, 1.0, 1.15, 1.30, 1.50, 2.00, 3.00):
    fu = share(alpha * dE_h, g_h, 823)
    fm = share(alpha * dEm_h, gm_h, 823)
    w_m = W_rest + 2 * max(0.0, -0.15 - (lo_823_rule + (-0.06 - fm)))
    print(f"  alpha={alpha:4.2f}: unmerged={fu:+.4f}, merged={fm:+.4f} eV/fu -> W(merged)={w_m:.4f} eV")

print("\nJensen bias from zero-mean Gaussian UMA noise (sigma eV/cell) on host at 823 K (2000 MC draws):")
rng = np.random.default_rng(42)
for sig in (0.02, 0.05, 0.08, 0.10, 0.15):
    draws_u = [share(dE_h + rng.normal(0, sig, len(dE_h)), g_h, 823) for _ in range(2000)]
    draws_m = [share(dEm_h + rng.normal(0, sig, len(dEm_h)), gm_h, 823) for _ in range(2000)]
    print(f"  sigma={sig:.2f} eV/cell: unm mean={np.mean(draws_u):+.4f} [5%-95%: {np.quantile(draws_u,0.05):+.4f}, {np.quantile(draws_u,0.95):+.4f}] | mrg mean={np.mean(draws_m):+.4f} [5%-95%: {np.quantile(draws_m,0.05):+.4f}, {np.quantile(draws_m,0.95):+.4f}]")

print("\nMissed ground state sensitivity: what if true E0 is Delta eV/cell BELOW found E0 (with g0=96)?")
# If a missed ground state lies Delta below found E0, then E_i - E_true_0 = dE_i + Delta, so all found terms are suppressed by exp(-Delta/kT)!
for delta in (0.0, 0.05, 0.10, 0.15, 0.20):
    # True E0 + found states shifted up by delta
    E_aug = np.concatenate([[0.0], dEm_h + delta])
    g_aug = np.concatenate([[96.0], gm_h])
    f_aug = share(E_aug, g_aug, 823)
    print(f"  missed E0 deeper by {delta:.2f} eV/cell: F_partial(with missed E0)={f_aug:+.4f} eV/fu (vs claimed merged {share(dEm_h, gm_h, 823):+.4f}; bias={f_aug - share(dEm_h, gm_h, 823):+.4f})")

print("\n=== 4. EXACT W ARITHMETIC CHECK ===")
print(f"W_REST = {W_rest:.6f} eV")
print(f"eps_host[823]['lo'] (at -0.06) = {lo_823_rule:+.6f} eV/fu")
print(f"eps_host[723]['lo'] (at -0.06*723/823={-0.06*723/823:.4f}) = {GAUGE['gauge']['eps_host']['723']['lo']:+.6f} eV/fu")
for label, a823, a723 in [
    ("Current rule (-0.06)", -0.06, -0.06*723/823),
    ("Choice A merged", share(Em_h, gm_h, 823), share(*merged(E_h, g_h, 0.003), 723)),
    ("Choice A unmerged", share(E_h, g_h, 823), share(E_h, g_h, 723)),
    ("Choice A merged (NO global |G|=96)", share(Em_h, gm_h, 823) + KB*823*np.log(96)/4, share(*merged(E_h, g_h, 0.003), 723) + KB*723*np.log(96)/4),
    ("Choice A unmerged (NO global |G|=96)", share(E_h, g_h, 823) + KB*823*np.log(96)/4, share(E_h, g_h, 723) + KB*723*np.log(96)/4),
]:
    lo8 = lo_823_rule + (-0.06 - a823)
    lo7 = GAUGE["gauge"]["eps_host"]["723"]["lo"] + (-0.06*723/823 - a723)
    addW = 2 * max(0.0, -0.15 - lo8)
    W = W_rest + addW
    print(f"  {label:36s}: a823={a823:+.4f} -> eps_lo(823)={lo8:+.4f} (723:{lo7:+.4f}) -> addW={addW:.4f} -> W={W:.4f} eV")
