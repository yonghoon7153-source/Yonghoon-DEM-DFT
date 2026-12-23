"""How much of the solid volume of a pressed bed lies twice in the same place?  Every point carries its volume (V0 x det F) to a grid of the engine's own cell size with the engine's weights;
a full cell without overlap gets 1, two bodies in the same place more.  Counted: volume above 1 (overlap), and the pore volume that is left when it is taken out.
usage: overlap_bed.py CELLS LX N_BALLS state.npz ..."""
import sys, json
import numpy as np
cells, lx, nb = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
for f in sys.argv[4:]:
    z = np.load(f, allow_pickle=True)
    X = z["x"] * lx * cells; F = z["F"]; n = len(X); per = n // nb
    assert per * nb == n, (n, nb)
    J = np.linalg.det(F.astype(np.float64) + np.eye(3)); V = np.pi / 6 / per * J * cells ** 3          # in cells
    nx = int(round(lx * cells)); lo = int(np.floor(X[:, 2].min())) - 2; nz = int(np.ceil(X[:, 2].max())) - lo + 3
    body = np.arange(n) // per
    base = np.floor(X - 0.5).astype(int); fx = X - base
    w = np.stack([0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2])
    tot = np.zeros((nx, nx, nz)); big = np.zeros((nx, nx, nz)); cur = np.zeros((nx, nx, nz)); nbod = np.zeros((nx, nx, nz))
    for b in range(nb):
        s = slice(b * per, (b + 1) * per); cur[:] = 0
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    np.add.at(cur, ((base[s, 0] + i) % nx, (base[s, 1] + j) % nx, base[s, 2] + k - lo), w[i, s, 0] * w[j, s, 1] * w[k, s, 2] * V[s])
        tot += cur; big = np.maximum(big, cur); nbod += cur > 1e-3
    solid = V.sum()
    over = np.maximum(tot - 1, 0)
    one = over[nbod == 1].sum(); two = over[nbod == 2].sum(); more = over[nbod > 2].sum()
    zt = X[:, 2]
    fr = z["frame"] if "frame" in z else None
    print("%s: solid %.1f um3, mean J %.4f | above 1: %.2f %% of the solid (nodes with one ball %.2f, two %.2f, three or more %.2f) | largest filling %.2f" % (
        "/".join(f.split("/")[-2:]), solid / cells ** 3, J.mean(), 100 * over.sum() / solid, 100 * one / solid, 100 * two / solid, 100 * more / solid, tot.max()))
