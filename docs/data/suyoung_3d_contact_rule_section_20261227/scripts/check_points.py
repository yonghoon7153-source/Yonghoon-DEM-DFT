"""The drawn surfaces of one cut with the material points beside the plane on top (every point within a quarter cell of it): do they lie inside?  Scratch."""
import sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from finish import load

axis, at, x0 = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
bed, S = load()
keys = ("old_held", "old_released", "new_held", "new_released")
W, P = bed.period[1 - axis], bed.period[axis]
fig, ax = plt.subplots(2, 2, figsize=(15, 9.5))
for a, k in zip(ax.flat, keys):
    s, inside, all_ = S[k], 0, 0
    for b in range(bed.n):
        L = s.loops(b, axis, at)
        x = s.x[bed.pts_of[b]]
        for sh in (-P, 0, P):
            m = np.abs(x[:, axis] + sh - at) < 0.25 * bed.cell
            q = x[m][:, [1 - axis, 2]]
            if len(q):
                hit = np.zeros(len(q), bool)
                for l in L:
                    hit ^= MPath(l).contains_points(q)
                inside += int(hit.sum()); all_ += len(q)
                for sx in (-W, 0, W):
                    a.plot(q[:, 0] + sx, q[:, 1], ".", ms=4, color="0.55" if bed.is_am[b] else plt.cm.tab20(b % 20))
        for l in L:
            for sx in (-W, 0, W):
                a.fill(l[:, 0] + sx, l[:, 1], fc="none", ec="k", lw=0.9)
    a.set_xlim(x0, x0 + W); a.set_ylim(-0.15, s.lid + 0.2); a.set_aspect("equal"); a.axhline(0, color="k", lw=.7); a.axhline(s.lid, color="k", lw=.7)
    a.set_title(f"{k}: {inside} of {all_} points inside the surface of their own grain", fontsize=10)
    print(k, inside, all_)
plt.tight_layout(); plt.savefig("check_points_on_cut.png", dpi=75)
