#!/usr/bin/env python3
"""Why one sphere between plates comes out some 4 % too soft: how far a wall gives way.  One dimension, NumPy, no engine.
DEVELOPMENT_DATA_ONLY, physics_result false.  A look for the cause, no pass line.

A bar (quadratic B-splines, two points per cell, log strain, constrained modulus of the registered SE) is pressed between floor and lid.
"Gives way" = lid travel that is not found as strain in the middle half of the bar, in cells, both walls together.
  node    the engine's rule 'local_gap': every node at or beyond the wall plane is held (closing speed <= measured gap / dt).  The nodes at the
          wall stand still, but the material half a cell inside still moves with a share of the first free node, so the last layer is squeezed
          more than the rest
  plane   an attempt to mend it: hold the interpolated speed at the wall plane instead, and give the reaction to the three nodes with the
          weights they have there
  mirror  another attempt: the wall is the mirror image of the body.  The points near the wall are also carried to the grid mirrored at the wall
          plane, and body and image meet at every node like two bodies (no closing beyond twice the measured gap).  It was in the engine as
          wall rule 'mirror' for a day and was taken out: the image does not know the push of a neighbour, so the wall fed energy into a held
          bed and let an AM grain reach the wall through the SE below it (attack of 2026-12-23, EV2A-04, EV2A-08)
The engine's floor always lies on a layer of nodes; the lid passes through all positions.
"""
import argparse
import json
import math

import numpy as np

import common


def weight(d):
    a = np.abs(d)
    return np.where(a < 0.5, 0.75 - a * a, np.where(a < 1.5, 0.5 * (1.5 - a) ** 2, 0.0))


def press(rule, floor, height=16, mach=0.0005, to=0.04, e_gpa=22.06, nu=0.36):
    M = e_gpa * (1 - nu) / (1 + nu) / (1 - 2 * nu)
    c, half = math.sqrt(M), 0.5                                    # half: volume = mass of a point
    dt, v0 = 0.2 / c, mach * c
    x, lid = floor + (np.arange(2 * height) + 0.5) * half, floor + height
    k = np.arange(int(lid) + 6)
    strain, v, C = np.zeros(2 * height), -v0 * (x - floor) / height, np.full(2 * height, -v0 / height)
    skin = np.array([floor, lid])                                  # the two surface points
    a, b = (int(np.argmin(np.abs(x - (floor + q * height)))) for q in (0.25, 0.75))
    L0, rows, step = x[b] - x[a], [], 0
    while True:
        lid -= v0 * dt
        strain += np.log1p(dt * C)
        N, d = weight(x[:, None] - k), k - x[:, None]
        m = (N * half).sum(0)
        on = m > 1e-9
        inv = np.where(on, 1.0 / np.maximum(m, 1e-9), 0.0)
        g = (N * (half * v[:, None] + (half * C - dt * half * 4 * M * strain)[:, None] * d)).sum(0) * inv
        force, P = [], half * C - dt * half * 4 * M * strain
        for z, sign, speed, gap in ((floor, 1.0, 0.0, skin[0] - floor), (lid, -1.0, -v0, lid - skin[1])):
            limit = speed - sign * max(gap, 0.0) / dt
            if rule == "node":
                hold = on & ((k <= z + 1e-9) if sign > 0 else (k + 0.5 > z)) & (sign * (g - limit) < 0)
                force.append(float((m * np.abs(limit - g))[hold].sum() / dt))
                g = np.where(hold, limit, g)
            elif rule == "mirror":
                Ni, di = weight((2 * z - x)[:, None] - k), k - (2 * z - x)[:, None]
                mi = (Ni * half).sum(0)
                both = on & (mi > 1e-9)
                gi = np.where(both, (Ni * (half * (2 * speed - v)[:, None] + P[:, None] * di)).sum(0) / np.maximum(mi, 1e-9), 0.0)
                close = np.where(both, np.maximum(sign * (gi - g) - 2 * max(gap, 0.0) / dt, 0.0), 0.0)
                J = close / (inv + 1.0 / np.maximum(mi, 1e-9)) * both
                force.append(float(J.sum() / dt))
                g = g + sign * J * inv
            else:
                w = np.where(on, weight(z - k), 0.0)
                R = max(0.0, sign * (limit * w.sum() - (w * g).sum())) / (w * w * inv).sum()
                force.append(R / dt)
                g = g + sign * R * w * inv
        v, C = (N * g).sum(1), 4 * (N * g * d).sum(1)
        x = x + dt * v
        w = weight(skin[:, None] - k) * on
        skin = skin + dt * (w * g).sum(1) / w.sum(1)
        if step % 50 == 0:
            e = math.log((x[b] - x[a]) / L0)
            rows.append((-e, (e - math.log((lid - floor) / height)) * height, force[0] / (-M * e / math.exp(e)) if e < -1e-4 else 1.0))
            if -e > to:
                return np.array(rows)
        step += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    res = {}
    for rule in ("node", "plane", "mirror"):
        for floor in (4.0, 4.3):
            r = press(rule, floor)
            res[f"{rule}, floor {floor - 4:g} cell above a node"] = {f"{q:g}": round(float(np.interp(q, r[:, 0], r[:, 1])), 4) for q in (0.01, 0.02, 0.04)}
            print(rule, floor, res[f"{rule}, floor {floor - 4:g} cell above a node"], "floor force / hand", round(float(np.interp(0.04, r[:, 0], r[:, 2])), 4), flush=True)
    common.write("wall_give_1d", a.out, dict(height_cells=16, mach=0.0005), "none (look for a cause)", dict(both_walls_give_way_cells_at_strain=res), {})


if __name__ == "__main__":
    main()
