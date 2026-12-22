#!/usr/bin/env python3
"""Attack 2: the two numbers of the lead "depend on the B-spline only".  Do they depend on how the contact plane lies on the grid?

The author's edge_model.py puts the contact plane on a layer of nodes and looks at one row of them.  Here the same kinematics (surfaces close at speed 1, a node is locked when the mean
gap measured there minus the lead is used up, a surface point moves with the B-spline mean of its nodes, nothing else) with the plane at an angle to the grid and at any height between
the layers: two dimensions, all nodes within reach of the surface.  Wedge: gap = slope x distance along the surface.  Printed: gap (+) / overlap (-) left behind per unit slope.
"""
import json
from pathlib import Path

import numpy as np
import scipy.sparse as sp


def weight(d):
    a = np.abs(d)
    return np.where(a < 0.5, 0.75 - a * a, np.where(a < 1.5, 0.5 * (1.5 - a) ** 2, 0.0))


def wedge(lead, angle, off, n=24, spacing=0.05, dt=0.01, per_slope_lead=True):
    s = np.arange(-6, n + 6, spacing) + spacing / 2
    t = np.radians(angle)
    p = np.column_stack([s * np.cos(t), s * np.sin(t)]) + np.asarray(off)
    base = np.floor(p - 0.5).astype(int)
    rows, cols, val, ids = [], [], [], {}
    for i in range(3):
        for k in range(3):
            q = base + [i, k]
            w = weight(p[:, 0] - q[:, 0]) * weight(p[:, 1] - q[:, 1])
            c = [ids.setdefault(tuple(g), len(ids)) for g in q]
            rows.append(np.arange(len(p))), cols.append(c), val.append(w)
    N = sp.csr_matrix((np.concatenate(val), (np.concatenate(rows), np.concatenate(cols))), shape=(len(p), len(ids)))
    W = N.T.tocsr()
    tot = np.asarray(W.sum(1)).ravel()
    gap = s + 1.0
    locked = np.zeros(len(ids), bool)
    for _ in range(int(1.2 * n / dt)):
        locked |= (W @ gap) / np.maximum(tot, 1e-12) - lead <= 0
        gap = gap - dt * (N @ np.where(locked, 0.0, 1.0))
    use = (s > 5) & (s < n - 8)
    return float(gap[use].mean()), float(gap[use].min()), float(gap[use].max())


if __name__ == "__main__":
    rng = np.random.default_rng(3)
    res = {}
    for lead in (0.0, 0.235):
        for angle in (0, 10, 26.565, 45):
            r = np.array([wedge(lead, angle, (rng.random() if angle else 0.0, o)) for o in (0.0, 0.25, 0.5)])
            res[f"lead {lead}, plane at {angle:g} degrees"] = dict(mean=round(float(r[:, 0].mean()), 3), by_height_of_the_plane=r[:, 0].round(3).tolist(), smallest_largest=[round(float(r[:, 1].min()), 3), round(float(r[:, 2].max()), 3)])
            print(lead, angle, res[f"lead {lead}, plane at {angle:g} degrees"], flush=True)
    json.dump(res, open(Path(__file__).resolve().parent / "out" / "a2_lead_direction.json", "w"), indent=1)
