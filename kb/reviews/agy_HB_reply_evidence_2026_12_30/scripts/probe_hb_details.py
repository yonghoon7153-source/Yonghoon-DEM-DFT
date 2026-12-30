#!/usr/bin/env python3
"""Detailed physics checks: host/Li7 G(T) rank flips, beta symmetry, host r00 vs minimum, arrangement_bound decomposition, rules consistency."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import gzip, json, math, os
import numpy as np

REPO = _REPO_ROOT
INP = os.path.join(REPO, "db/inputs/cascade_metal_site_2026_12_29")
RAW = os.path.join(REPO, "db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901")

KB_EV = 1.380649e-23 / 1.602176634e-19
H_EVTHZ = 6.62607015e-34 * 1e12 / 1.602176634e-19

uma = {r["task"]: r for r in map(json.loads, filter(None, gzip.open(os.path.join(RAW, "uma.jsonl.gz"), "rt").read().splitlines()))}
dft = {r["job"]: r for r in map(json.loads, filter(None, gzip.open(os.path.join(RAW, "dft.jsonl.gz"), "rt").read().splitlines()))}
cells = json.load(open(os.path.join(INP, "cells.json")))
starts = json.load(open(os.path.join(INP, "starts.json")))

def fvib(freq, T, floor=0.5):
    def f(v):
        hw = np.maximum(np.asarray(v, float), floor) * H_EVTHZ
        return 0.5*hw if T==0 else 0.5*hw + KB_EV*T*np.log(-np.expm1(-hw/(KB_EV*T)))
    s = [f(q) for q in freq]
    return float(sum(x.sum() for x in s) + np.mean([x[:3].sum() for x in s[1:]])) / len(freq)

print("=" * 80)
print("1. FULL G(T) = E_DFT + F_vib(T) COMPARISON ACROSS v0, v1, v2 (Li7 AND host)")
print("=" * 80)
for c in ("Li7", "host"):
    print(f"\n[{c}] (per 4-fu cell, and per fu in parens):")
    ref_g823 = None
    for vi in range(3):
        u = uma[f"{c}/v{vi}"]
        s = dft[f"{c}/s{vi}"]
        x_jobs = [dft[f"{c}/x{xi}"] for xi in range(2) if f"{c}/x{xi}" in dft and dft[f"{c}/x{xi}"]["src"] == vi]
        e_dft = x_jobs[0]["E"] if x_jobs else s["E"]
        p_dft = x_jobs[0]["P"] if x_jobs else s["P"]
        # Pressure corr at B=27.1 avg of 21.7/32.5
        pcorr = sum(p_dft**2 * s["V"] / (2*b) / 160.21766 for b in (21.7, 32.5)) / 2
        e_pc = e_dft - pcorr
        f0 = fvib(u["freq_THz"], 0)
        f723 = fvib(u["freq_THz"], 723)
        f823 = fvib(u["freq_THz"], 823)
        g0 = e_pc + f0
        g723 = e_pc + f723
        g823 = e_pc + f823
        if vi == 0:
            ref_e, ref_f823, ref_g723, ref_g823 = e_pc, f823, g723, g823
        tag = "RELAX" if x_jobs else "SP   "
        allf = np.concatenate([np.asarray(q) for q in u["freq_THz"]])
        print(f"  v{vi} ({tag}): dE_UMA={u['E']-uma[f'{c}/v0']['E']:+.4f}, dE_DFT_pc={e_pc-ref_e:+.4f}, P_UMA={u['P']:+.3f}, P_DFT={p_dft:+.3f}, "
              f"dF823={f823-ref_f823:+.4f} ({(f823-ref_f823)/4:+.4f}/fu), dG723={g723-ref_g723:+.4f}, dG823={g823-ref_g823:+.4f} ({(g823-ref_g823)/4:+.4f}/fu)")
        # Frequency histogram of v{vi}
        bins = [0, 1, 2, 3, 5, 8, 12, 20]
        hist, _ = np.histogram(allf, bins=bins)
        print(f"      freq hist {bins}: {hist.tolist()} | mean={allf.mean():.3f} THz, geom={math.exp(np.log(allf).mean()):.3f} THz")

print("\n" + "=" * 80)
print("2. HOST r00 (ORIGINAL comp1_V0_k444.xyz) vs SEARCH MINIMUM")
print("=" * 80)
r00 = uma["host/r00"]
e_min_h = min(uma[t]["E"] for t in uma if t.startswith("host/r") or t.startswith("host/h"))
print(f"  host/r00 (start kind={starts['host'][0]['kind']}): E_UMA={r00['E']:.6f} eV/cell, above UMA min by {r00['E'] - e_min_h:+.4f} eV/cell ({(r00['E']-e_min_h)/4:+.4f} eV/fu)")
r_es_h = sorted((uma[f"host/r{k:02d}"]["E"], k) for k in range(24))
r_es_7 = sorted((uma[f"Li7/r{k:02d}"]["E"], k) for k in range(24))
e_min_7 = min(uma[t]["E"] for t in uma if t.startswith("Li7/r") or t.startswith("Li7/h"))
print(f"  host best of 24 r-only starts: r{r_es_h[0][1]:02d} E={r_es_h[0][0]:.6f} (still {r_es_h[0][0]-e_min_h:+.4f} eV/cell above ladder min!)")
print(f"  host worst of 24 r-only starts: r{r_es_h[-1][1]:02d} E={r_es_h[-1][0]:.6f} ({r_es_h[-1][0]-e_min_h:+.4f} eV/cell above ladder min)")
print(f"  Li7  best of 24 r-only starts: r{r_es_7[0][1]:02d} E={r_es_7[0][0]:.6f} ({r_es_7[0][0]-e_min_7:+.4f} eV/cell above ladder min)")
print(f"  Li7  worst of 24 r-only starts: r{r_es_7[-1][1]:02d} E={r_es_7[-1][0]:.6f} ({r_es_7[-1][0]-e_min_7:+.4f} eV/cell above ladder min)")

print("\n" + "=" * 80)
print("3. BETA-Li3PS4 x0 vs x1 SYMMETRY & INVERSION CHECK")
print("=" * 80)
b_cell = np.array(cells["beta"]["cell"], float)
b_inv = np.linalg.inv(b_cell)
b_sym = np.array(cells["beta"]["sym"])
print(f"  beta cell lengths: {np.linalg.norm(b_cell, axis=1).round(5)} A, angles: {np.degrees(np.arccos([np.dot(b_cell[i],b_cell[j])/(np.linalg.norm(b_cell[i])*np.linalg.norm(b_cell[j])) for i,j in ((1,2),(0,2),(0,1))])).round(3)} deg")
for lbl in ("beta/x0", "beta/x1"):
    pos = np.array(dft[lbl]["pos"])
    frac = (pos @ b_inv) % 1.0
    # Check inversion symmetry around (0,0,0) (with tolerance)
    inv_errs = []
    for i in range(len(pos)):
        f_inv = (-frac[i]) % 1.0
        same = np.where(b_sym == b_sym[i])[0]
        df = frac[same] - f_inv
        df -= np.round(df)
        d = np.linalg.norm(df @ b_cell, axis=1).min()
        inv_errs.append(d)
    # Check mirror y = 1/4 or 3/4 (Pnma has mirror at y = 1/4, 3/4!)
    mir_errs = []
    for i in range(len(pos)):
        f_m = np.array([frac[i, 0], (0.5 - frac[i, 1]) % 1.0, frac[i, 2]])
        same = np.where(b_sym == b_sym[i])[0]
        df = frac[same] - f_m
        df -= np.round(df)
        d = np.linalg.norm(df @ b_cell, axis=1).min()
        mir_errs.append(d)
    print(f"  {lbl}: max inversion-center err = {max(inv_errs):.4f} A, max y-mirror err = {max(mir_errs):.4f} A")

print("\n" + "=" * 80)
print("4. ARRANGEMENT_BOUND DECOMPOSITION (GLOBAL SYMMETRY g0=24 vs EXCITED MINIMA)")
print("=" * 80)
for T in (723, 823):
    kT = KB_EV * T
    print(f"  T={T} K: -kT*ln(24)/4 = {-kT*math.log(24)/4:+.4f} eV/fu, -kT*ln(96)/4 = {-kT*math.log(96)/4:+.4f} eV/fu")
# Note from arrangement_bound.out:
# host 823 K: total = -0.142 (merged -0.124); Li7 823 K: total = -0.099 (merged -0.092)
print(f"  host 823 K: total=-0.142 (merged -0.124) -> minus g0=24 (-0.0563): excited only = {-0.142 + KB_EV*823*math.log(24)/4:+.4f} (merged {-0.124 + KB_EV*823*math.log(24)/4:+.4f}) eV/fu")
print(f"  Li7  823 K: total=-0.099 (merged -0.092) -> minus g0=24 (-0.0563): excited only = {-0.099 + KB_EV*823*math.log(24)/4:+.4f} (merged {-0.092 + KB_EV*823*math.log(24)/4:+.4f}) eV/fu")

print("\n" + "=" * 80)
print("5. COMPARE PHONON DOS / FREQUENCY DISTRIBUTIONS (Li7 vs beta vs Li2S)")
print("=" * 80)
for c, t in [("Li7", "Li7/v0"), ("beta", "beta/v0"), ("Li2S", "Li2S/v0"), ("host", "host/v0"), ("LiCl", "LiCl/v0")]:
    fq = uma[t]["freq_THz"]
    # Build effective full spectrum with Gamma replacement for bands
    arrs = [np.asarray(q, float) for q in fq]
    all_f = np.concatenate(arrs)
    # Count fraction of modes in bands: <2, 2-4, 4-6, 6-10, 10-14, >14 THz
    bins = [0, 2, 4, 6, 10, 14, 20]
    h, _ = np.histogram(all_f, bins=bins)
    fracs = 100.0 * h / len(all_f)
    print(f"  {c:<5} (nQ={len(fq):2d}, nat={uma[t]['n']:2d}): band % [0-2,2-4,4-6,6-10,10-14,14-20] = {[round(x,1) for x in fracs]}")
