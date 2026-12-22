#!/usr/bin/env python3
"""Where the two numbers of the touch rule's lead come from (engine: EDGE_LEAD 0.235, TIP_LEAD 0.35): kinematics of a contact edge.
No material, no force, no engine.  DEVELOPMENT_DATA_ONLY, physics_result false.

Two surfaces close at speed 1.  A grid node is locked when the distance measured there (mean over the surface with the B-spline weights
of the node) minus the lead is used up; a surface point moves with the B-spline mean of its nodes.  So points beside the last locked node
keep sinking in while the next node is still open.  What is left behind: gap (+) or overlap (-).
  wedge   gap = slope x distance: left behind in cells per unit slope
  bowl    gap = curvature / 2 x r^2 (two spheres: curvature = 1 / R1 + 1 / R2): left behind in cells^2 x curvature, rings r = 0-1, 1-2 ... cells
The lead that leaves nothing behind depends on the B-spline only, not on cells, speed or material.
"""
import json
from pathlib import Path

import numpy as np

EDGE_LEAD, TIP_LEAD = 0.235, 0.35


def weight(d):
    a = np.abs(d)
    return np.where(a < 0.5, 0.75 - a * a, np.where(a < 1.5, 0.5 * (1.5 - a) ** 2, 0.0))


def wedge(lead, n=30, spacing=0.05, dt=0.004):
    x = np.arange(-6, n + 6, spacing) + spacing / 2                # surface points along the surface
    nodes = np.arange(-4, n + 5).astype(float)
    N = weight(x[:, None] - nodes[None, :])
    W = N / N.sum(axis=0, keepdims=True)
    gap, locked = x + 1.0, nodes < -1
    for _ in range(int(1.2 * n / dt)):
        locked = locked | (W.T @ gap - lead <= 0)
        gap = gap - dt * (N @ np.where(locked, 0.0, 1.0))
    return float(gap[(x > 6) & (x < n - 8)].mean())


def bowl(edge, tip, off=(0.0, 0.0), r_max=6.0, spacing=0.25, dt=0.01):
    side = r_max + 3
    x, nodes = np.arange(-side, side, spacing) + spacing / 2, np.arange(-int(side) - 1, int(side) + 2).astype(float)
    Nx, Ny = weight(x[:, None] - off[0] - nodes[None]), weight(x[:, None] - off[1] - nodes[None])
    Wx, Wy = Nx / np.maximum(Nx.sum(0), 1e-9), Ny / np.maximum(Ny.sum(0), 1e-9)
    X, Y = np.meshgrid(x, x, indexing="ij")
    gap = 0.5 * (X ** 2 + Y ** 2) + 0.15                          # curvature 1; everything scales with it
    lead = edge * np.hypot(*np.meshgrid(nodes + off[0], nodes + off[1], indexing="ij")) + tip
    locked = np.zeros(lead.shape, bool)
    for _ in range(int(0.5 * r_max ** 2 / dt)):
        locked |= Wx.T @ gap @ Wy - lead <= 0
        gap = gap - dt * (Nx @ np.where(locked, 0.0, 1.0) @ Ny.T)
    r = np.hypot(X, Y)
    return [round(float(gap[(r >= a) & (r < a + 1)].mean()), 3) for a in range(int(r_max) - 1)]


def main():
    places = ((0.0, 0.0), (0.5, 0.5), (0.25, 0.1))
    res = dict(label="DEVELOPMENT_DATA_ONLY / SUYOUNG3D_ENGINE_V2 / EDGE_MODEL", physics_result=False,
               wedge_left_behind={f"lead {q:g}": round(wedge(q), 4) for q in (0.0, 0.125, EDGE_LEAD, 0.5)}, wedge_points_0_7_apart=round(wedge(0.0, spacing=0.7), 4),
               bowl_no_lead=[bowl(0.0, 0.0, p) for p in places], bowl_edge_lead_only=[bowl(EDGE_LEAD, 0.0, p) for p in places],
               bowl_both_leads=[bowl(EDGE_LEAD, TIP_LEAD, p) for p in places], centre_on_grid=places)
    out = Path(__file__).resolve().parent / "out"
    out.mkdir(exist_ok=True)
    (out / "edge_model.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
