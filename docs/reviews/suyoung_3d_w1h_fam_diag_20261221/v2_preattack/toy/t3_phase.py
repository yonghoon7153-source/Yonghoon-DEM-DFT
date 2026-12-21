"""usage: t3_phase.py state.npz n_phase steps  - PURE lid-phase test on one compacted toy bed: the whole bed, lid and floor are moved by a
fraction of a cell through the grid (nothing else changes), the same servo holds the target, then f_AM (force) and S_R0 (static mass share) are read."""
import sys, numpy as np, toy2d_b as T
from math import floor
path, n, steps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
def weight(g, dx, L):
    X = L - np.asarray(g) / dx; b = np.floor(X - .5); f = X - b; o = 0.0
    for k, w in enumerate((.5 * (1.5 - f) ** 2, .75 - (f - 1) ** 2, .5 * (f - .5) ** 2)): o = o + w * np.clip(b + k + .5 - L, 0, 1)
    return o
def S(s, dx=None, L=None):
    dx = dx or s.dx; L = s.zl / s.dx if L is None else L
    e = s.m * weight(s.zl - s.x[:, 1], dx, L); return e[s.am].sum() / e.sum()
rows = []
for j in range(n):
    s = T.restore(path); sh = j / n * s.dx; s.lf = s.zf / s.dx + j / n          # floor with the mirrored linear weight, moved with the bed
    s.x[:, 1] += sh; s.zl += sh; s.zf += sh
    S0 = S(s); s.hold(steps); h = np.array([(a[1], a[3], a[4]) for a in s.hist]); q = h[len(h) // 2:]
    rows.append((j / n, (s.zl / s.dx) % 1, q[:, 2].mean(), q[:, 2].std(), S0, S(s), q[:, 1].mean(), s.top_gaps().min(), s.zl - s.zf))
    print("shift %.2f end phase %.3f | f_AM mean %.4f sd %.4f last %.4f | S_R0 at start %.4f end %.4f | p %.4f | top AM gap %+.4f um | lid %.4f" % (rows[-1][:4] + (h[-1, 2],) + rows[-1][4:]), flush=True)
r = np.array(rows); print("range over phases: f_AM %.4f · S_R0 (same cloud, start) %.4f · S_R0 (after re-equilibration) %.4f" % (np.ptp(r[:, 2]), np.ptp(r[:, 4]), np.ptp(r[:, 5])))
np.save(path.replace(".npz", "_phase.npy"), r)
