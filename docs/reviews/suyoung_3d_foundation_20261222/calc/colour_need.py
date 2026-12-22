# Geometry arithmetic only (no simulation). How many colours would a "pressed-neighbour-aware" colouring need?
# Graph = pairs close in the placed bed OR in an affine z-squeezed bed (18.0 -> 10.7 um). The real bed rearranges, so this is an indication only.
import sys, json
sys.dont_write_bytecode = True
REPO = sys.argv[1]
sys.path.insert(0, REPO + "/scripts")
import numpy as np
import suyoung_3d_am_benchmark as bm
import suyoung_3d_stage4_dev as s3d
LX = LY = 20.0

def adj(c, r, extra):
    n = len(c); a = np.zeros((n, n), bool)
    for i in range(n):
        d = c - c[i]; d[:, 0] -= np.round(d[:, 0]/LX)*LX; d[:, 1] -= np.round(d[:, 1]/LY)*LY
        a[i] = (d*d).sum(1) <= (r + r[i] + extra)**2
    np.fill_diagonal(a, False); return a

def greedy(a):
    n = len(a); order = np.argsort(-a.sum(1), kind="stable"); col = np.full(n, -1)
    for i in order:
        used = set(col[a[i]].tolist()); c = 0
        while c in used: c += 1
        col[i] = c
    return int(col.max()+1), col

out = {}
for seed in (101, 202):
    p = bm.generate_composite_3d_packing(seed=seed, dens_gen="lab20261014")
    for nm, c, r in (("AM", p["am_centers_um"], p["am_radii_um"]), ("SE", p["se_centers_um"], p["se_radii_um"])):
        c = np.asarray(c, float); r = np.asarray(r, float)
        used0 = s3d.color_spheres_k(c, r, LX, LY, cutoff_extra=0.5, periodic_xy=True)[1]
        row = {"producer_colours": int(used0)}
        for extra in (0.25, 0.5):
            g = adj(c, r, 0.5)
            for h in (16.0, 14.0, 12.0, 10.7):
                g |= adj(c*np.array([1, 1, h/18.0]), r, extra)
            row[f"path_aware_margin_{extra}um"] = greedy(g)[0]
        out[f"s{seed}_{nm}"] = row
print(json.dumps(out, indent=1))
