#!/usr/bin/env python3
"""Attack 6: volume of the grains as drawn by their own surface points, against the volume the material points believe in (sum of pvol x det F), and how
much of the space between the walls is claimed by two grains or by none.  Reads states saved by a3_closure.py --save.  NumPy + SciPy only.

The surface points of a sphere are joined to triangles as they were made (convex hull of the first directions); the closed surface moves with them.
A sample point is inside a grain when it is nearer to the centre than the surface in that direction.
"""
import json
import math
import sys

import numpy as np
from scipy.spatial import ConvexHull, cKDTree


def tris(p0):
    h = ConvexHull(p0)
    t = h.simplices.copy()
    n = np.cross(p0[t[:, 1]] - p0[t[:, 0]], p0[t[:, 2]] - p0[t[:, 0]])
    flip = (n * p0[t].mean(1)).sum(1) < 0
    t[flip] = t[flip][:, ::-1]
    return t


def volume(p, t):
    return float(np.einsum("ij,ij->i", p[t[:, 0]], np.cross(p[t[:, 1]], p[t[:, 2]])).sum() / 6)


def inside(q, p, t):
    """Grains stay star-shaped about their centre: distance to the centre against the surface distance in that direction (four nearest surface points)."""
    c = p.mean(0)
    r = np.linalg.norm(p - c, axis=1)
    d = q - c
    s = np.linalg.norm(d, axis=1)
    far, i = cKDTree((p - c) / r[:, None]).query(d / np.maximum(s, 1e-12)[:, None], k=4)
    w = 1.0 / (far ** 2 + 1e-9)
    return s < (w * r[i]).sum(1) / w.sum(1)


def study(path, spacing=0.25):
    d = np.load(path)
    L, cells, height = d["box"], int(d["cells"]), float(d["height"])
    J = np.linalg.det(d["F"].astype(float) + np.eye(3))
    bodies, h = [], spacing / cells
    for b in range(int(d["body"].max()) + 1):
        on = d["mbody"] == b
        p0, p = d["mx0"][on].copy(), d["mx"][on].copy()
        for q in (p0, p):
            for a in (0, 1):
                q[:, a] = q[0, a] + (q[:, a] - q[0, a] + 0.5 * L[a]) % L[a] - 0.5 * L[a]
        c0 = p0.mean(0)
        t = tris(p0 - c0)
        r = float(np.linalg.norm(p0 - c0, axis=1).mean())
        v0 = volume(p0 - c0, t)
        bodies.append(dict(p=p, t=t, geo=volume(p - p.mean(0), t) * (4 / 3 * math.pi * r ** 3) / v0, believed=float((d["pvol"] * J)[d["body"] == b].sum())))
    n = [int(round(L[0] / h)), int(round(L[1] / h))]
    z = np.arange(-0.15, height + 0.15, h)
    ax = [(np.arange(n[0]) + 0.5) * L[0] / n[0], (np.arange(n[1]) + 0.5) * L[1] / n[1], z]
    g = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    count = np.zeros(len(g), int)
    for b in bodies:
        p = b["p"]
        lo, hi = p.min(0), p.max(0)
        c = 0.5 * (lo + hi)
        q = g.copy()
        for a in (0, 1):
            q[:, a] = c[a] + (q[:, a] - c[a] + 0.5 * L[a]) % L[a] - 0.5 * L[a]
        near = np.flatnonzero(((q >= lo) & (q <= hi)).all(1))
        count[near[inside(q[near], p, b["t"])]] += 1
    dv = L[0] / n[0] * L[1] / n[1] * h
    box = float(L[0] * L[1] * height)
    within = (g[:, 2] > 0) & (g[:, 2] < height)
    return dict(state=path.split("/")[-1], pressure=float(d["p"]), geo_volume_over_believed=round(sum(b["geo"] for b in bodies) / sum(b["believed"] for b in bodies), 4),
                believed_over_box=round(sum(b["believed"] for b in bodies) / box, 4), claimed_by_two_over_box=round(float((count[within] - 1).clip(0).sum()) * dv / box, 4),
                claimed_by_none_over_box=round(float((count[within] == 0).sum()) / within.sum(), 4))


if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(json.dumps(study(f)), flush=True)
