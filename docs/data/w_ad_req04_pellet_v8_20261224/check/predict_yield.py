"""What yield stress would the other method (sphere DEM with the MDR contact law, pellet v8: yield 0.20 GPa, friction 0.3) need for a porosity of 11.5 % at 300 MPa?
Density by mass with the original sphere volumes, for the whole bed and for its inner part (2 µm off each plate, as stage 3 reads it)."""
import csv, json, math, sys
from pathlib import Path
import numpy as np
B, R0 = Path(sys.argv[1]), 0.5
P = np.array([10, 30, 100, 200, 300, 400.])
def cap(h): h = np.clip(h, 0, 2 * R0); return math.pi * h * h * (3 * R0 - h) / 3                 # volume of a sphere below a plane at height h above its lowest point
out = {'whole': [], 'inner': []}
for b in range(1, 10):
    w, n = [], []
    for p in P:
        f = B / f'bed{b}' / 'try1'; st = json.load(open(f / f'P{int(p):03d}_state.json')); L, H = st['L_um'], st['H_um']
        z = np.array([float(r['z_um']) for r in csv.DictReader(open(f / f'P{int(p):03d}_atoms.tsv'), delimiter='\t')])
        w.append(len(z) * 4 / 3 * math.pi * R0 ** 3 / (L * L * H)); lo, hi = 2.0, H - 2.0
        n.append((cap(hi - (z - R0)) - cap(lo - (z - R0))).sum() / (L * L * (hi - lo)))
    out['whole'].append(w); out['inner'].append(n)
for k, v in out.items():
    v = np.array(v); print(k, 'porosity % (middle of nine) at', dict(zip(P.astype(int).tolist(), np.round(100 * (1 - np.median(v, 0)), 2).tolist())))
    for eps in (0.10, 0.115, 0.13):
        ps = np.array([np.interp(1 - eps, d, P) for d in v]); Y = 0.20 * 300 / ps
        print(f'   porosity {100*eps:.1f} % is reached at {np.median(ps):.0f} MPa ({ps.min():.0f}–{ps.max():.0f}) -> yield for 300 MPa, if only P/yield matters: {np.median(Y):.3f} GPa ({Y.min():.3f}–{Y.max():.3f})')
