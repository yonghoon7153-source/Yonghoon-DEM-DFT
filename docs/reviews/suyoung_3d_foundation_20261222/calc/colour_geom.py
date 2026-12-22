# Geometry arithmetic only (no simulation): rebuild the producer's initial packing + colours and count same-colour neighbours
# (a) as placed, (b) after an affine z squeeze to the recorded bed height (no rearrangement assumed).
import sys, json
sys.dont_write_bytecode = True
REPO = sys.argv[1]
sys.path.insert(0, REPO + "/scripts")
import numpy as np
import suyoung_3d_am_benchmark as bm
import suyoung_3d_stage4_dev as s3d

PINS = {101: "60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c",
        202: "99f8d3601eb82bd3646490025cf2d06a758e9712cca34eb153d7509fb842ce68"}
LX = LY = 20.0; LZ = 18.0

def mic(d):
    d = d.copy(); d[..., 0] -= np.round(d[..., 0]/LX)*LX; d[..., 1] -= np.round(d[..., 1]/LY)*LY; return d

def pairs(c, r, col, cut_gap):
    n = len(c); out = dict(all=0, same=0)
    for i in range(n-1):
        d = mic(c[i+1:] - c[i]); dist = np.sqrt((d*d).sum(1)); gap = dist - (r[i] + r[i+1:])
        m = gap < cut_gap
        out["all"] += int(m.sum()); out["same"] += int((m & (col[i+1:] == col[i])).sum())
    return out

res = {}
for seed in (101, 202):
    p = bm.generate_composite_3d_packing(seed=seed, dens_gen="lab20261014")
    assert p["pack_sha256"] == PINS[seed], "pack hash mismatch"
    ac, ar, sc, sr = p["am_centers_um"], p["am_radii_um"], p["se_centers_um"], p["se_radii_um"]
    acol, nac, _ = s3d.color_spheres_k(ac, ar, LX, LY, cutoff_extra=0.5, periodic_xy=True)
    scol, nsc, _ = s3d.color_spheres_k(sc, sr, LX, LY, cutoff_extra=0.5, periodic_xy=True)
    row = dict(am_colours_used=nac, se_colours_used=nsc, n_am=len(ac), n_se=len(sc))
    for lab, h in (("placed_18.0um", 18.0), ("affine_to_10.7um", 10.7)):
        f = h/LZ
        ac2 = ac*np.array([1, 1, f]); sc2 = sc*np.array([1, 1, f])
        for name, c, r, col in (("SE-SE", sc2, sr, scol), ("AM-AM", ac2, ar, acol)):
            for g in (0.0, 0.0714, 0.0833, 0.125):
                row[f"{lab}|{name}|gap<{g}"] = pairs(c, r, col, g)
    res[seed] = row
print(json.dumps(res, indent=1))
