#!/usr/bin/env python3
"""Extra diagnostics: UMA pressures, why host/v1 F_vib is -0.459 eV lower,
why max_frame_distortion=1.57 A in arrangement_bound.py, and combinatorics of COUNT_PAIR."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import gzip
import itertools
import json
import math
import numpy as np

RAW = f"{_REPO_ROOT}/db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901"
INP = f"{_REPO_ROOT}/db/inputs/cascade_metal_site_2026_12_29"
uma = {r["task"]: r for r in (json.loads(l) for l in gzip.open(f"{RAW}/uma.jsonl.gz", "rt"))}
dft = {r["job"]: r for r in (json.loads(l) for l in gzip.open(f"{RAW}/dft.jsonl.gz", "rt"))}
C = json.load(open(f"{INP}/cells.json"))

print("=== 1. UMA PRESSURES, PUSHES, AND ENERGIES OF PHONON TASKS ===")
for t in ("Li7/v0", "Li7/v1", "Li7/v2", "host/v0", "host/v1", "host/v2", "beta/v0", "Li2S/v0", "LiCl/v0"):
    r = uma[t]
    print(f"  {t:8s}: E={r['E']:11.6f}, P_UMA={r['P']:+7.3f} GPa, V={r['V']:7.2f}, fmax={r['fmax']:.5f}, src={r.get('src')}, push={r.get('push')}")

print("\n=== 2. COMPARE host/v0, host/v1, host/v2 PHONON FREQUENCY DISTRIBUTIONS ===")
for i in range(3):
    t = f"host/v{i}"
    f = np.concatenate([np.asarray(b) for b in uma[t]["freq_THz"]])
    qs = np.quantile(f, [0.0, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0])
    # Check Li-S, Li-Cl, Li-Li minimum distances in relaxed structure
    pos = np.asarray(uma[t]["pos"])
    sym = np.asarray(uma[t]["sym"])
    cell = np.asarray(C["cell"])
    inv = np.linalg.inv(cell)
    d = (pos[:, None] - pos[None]) @ inv
    r = np.linalg.norm((d - np.round(d)) @ cell, axis=-1)
    np.fill_diagonal(r, 99.0)
    li = sym == "Li"; s = sym == "S"; cl = sym == "Cl"; p = sym == "P"
    print(f"  {t}: mean={f.mean():.3f} THz, quantiles(0,5,10,25,50,75,90,100%)={np.round(qs,2)}")
    print(f"          min dists (A): Li-Li={r[np.ix_(li,li)].min():.3f}, Li-S={r[np.ix_(li,s)].min():.3f}, Li-Cl={r[np.ix_(li,cl)].min():.3f}, P-S={r[np.ix_(p,s)].min():.3f}")
    # Check how much of dF_vib(v1 - v0) comes from modes < 3 THz vs 3-6 vs > 6 THz
    if i == 0:
        f_ref = np.sort(f)
    else:
        f_cur = np.sort(f)
        KB, H = 8.617333262e-5, 4.135667696e-3
        def fmode(v, T):
            e = np.maximum(v, 0.5) * H
            return e/2 + KB*T*np.log1p(-np.exp(-e/(KB*T)))
        df823 = (fmode(f_cur, 823) - fmode(f_ref, 823)) / 8.0 # 8 q-points -> cell contribution
        for lo, hi in ((0, 2), (2, 4), (4, 8), (8, 12), (12, 30)):
            m = (f_ref >= lo) & (f_ref < hi)
            print(f"          band [{lo:2d},{hi:2d}) THz ({m.sum():4d} modes/8q): sum dF(823)={df823[m].sum():+.4f} eV/cell")

print("\n=== 3. WHY WAS max_frame_distortion = 1.5723 A IN arrangement_bound.py? ===")
FRAME = np.array(C["frame_pos"])[:28]
CELL = np.array(C["cell"])
SYM = np.array(C["frame_sym"])[:28]
INV = np.linalg.inv(CELL)
A0 = CELL[0, 0]
def mic(d):
    f = d @ INV
    return (f - np.round(f)) @ CELL
def near(X, Y):
    return np.linalg.norm(mic(X[:, None] - Y[None]), axis=-1)

# Check ideal F-43m positions of P(4b), Cl(4a), S_free(4d), S_PS4(16e)
print("Frame fractional coords (relative to FRAME[0]):")
frac = ((FRAME - FRAME[0]) @ INV) % 1.0
for idx in range(28):
    if idx < 12 or idx >= 24:
        print(f"  {idx:2d} {SYM[idx]:2s}: {np.round(frac[idx], 4)}")
# Check distortion by species across all 96 ops
max_by_sp = {"P": 0.0, "Cl": 0.0, "S_free": 0.0, "S_ps4": 0.0}
p_pos = FRAME[:4]
for pe in itertools.permutations(range(3)):
    for sg in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)):
        for t in ((0, 0, 0), (0, 0.5, 0.5), (0.5, 0, 0.5), (0.5, 0.5, 0)):
            move = lambda X: (X - FRAME[0])[:, pe] * np.array(sg) + np.array(t) * A0 + FRAME[0]
            df = near(move(FRAME), FRAME)
            j = df.argmin(1)
            dmin = df[np.arange(28), j]
            for i in range(28):
                sp = SYM[i]
                if sp == "S":
                    sp = "S_free" if near(FRAME[i:i+1], p_pos).min() > 3.0 else "S_ps4"
                max_by_sp[sp] = max(max_by_sp[sp], float(dmin[i]))
print("Max symmetry mismatch by sublattice (A):", {k: round(v, 4) for k, v in max_by_sp.items()})

# Check if the 96 ops actually match F-43m on the IDEALIZED frame (check why S_ps4 moved 1.57 A!)
# Wait: in F-43m, P is at 4b (1/2,1/2,1/2), Cl at 4a (0,0,0), S_free at 4d (3/4,3/4,3/4), S_ps4 at 16e (x,x,x) with x~0.62!
# If a permutation has det=-1 (odd permutation with even sign flips), in Td that's a mirror plane -> leaves (x,x,x) invariant!
# WAIT: What if FRAME[0] is P at 4b, and an odd permutation flips the tetrahedron orientation?!
for pe in ((0,1,2), (1,0,2)):
    for sg in ((1,1,1),):
        move = lambda X: (X - FRAME[0])[:, pe] * np.array(sg) + FRAME[0]
        df = near(move(FRAME), FRAME)
        j = df.argmin(1)
        print(f"  pe={pe}, sg={sg}: max_err={df[np.arange(28), j].max():.4f} A, det={np.linalg.det(np.eye(3)[list(pe)]*sg):+.0f}")

print("\n=== 4. CHECK HOST/Li7 ORBIT SYMMETRY & MERGING ARTIFACT ===")
# Print top 15 orbits of host with their exact dE, g, and which tasks found them
V = np.array(C["voids"])
ops = set()
for pe in itertools.permutations(range(3)):
    for sg in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)):
        for t in ((0, 0, 0), (0, 0.5, 0.5), (0.5, 0, 0.5), (0.5, 0.5, 0)):
            move = lambda X: (X - FRAME[0])[:, pe] * np.array(sg) + np.array(t) * A0 + FRAME[0]
            g = near(move(V), V).argmin(1)
            ops.add(tuple(g))
G = np.array(sorted(ops))

REC = [json.loads(ln) for ln in gzip.open(f"{RAW}/uma.jsonl.gz", "rt")]
for cell in ("host", "Li7"):
    got = {}
    for r in REC:
        c, _, n = r["task"].partition("/")
        if c != cell or n[0] not in "rh": continue
        for e, pos in [(r["E"], r["pos"])] + [(q["E"], q["pos"]) for q in r.get("q", [])]:
            pos, s = np.array(pos), np.array(r["sym"])
            d = mic(pos[s == "P"][:, None] - FRAME[None, :4]); j = np.linalg.norm(d, axis=-1).argmin(1)
            k = near(pos[s == "Li"] - d[np.arange(4), j].mean(0), V).argmin(1)
            im = {tuple(sorted(g[k])) for g in G}
            got.setdefault(min(im), [[], len(im)])[0].append(e)
    rows = sorted((min(v[0]), max(v[0])-min(v[0]), v[1], len(v[0])) for v in got.values())
    e0 = rows[0][0]
    print(f"\nTop 12 orbits of {cell}:")
    for idx, (e, sp, gi, cnt) in enumerate(rows[:12]):
        print(f"  #{idx:2d}: dE={e-e0:+.5f} eV/cell, spread={sp:.4f}, g={gi:2d}, hits={cnt:3d}")
