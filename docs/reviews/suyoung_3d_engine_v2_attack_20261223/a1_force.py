#!/usr/bin/env python3
"""Attack 1: contact force of yielding and unequal bodies against an outside answer (fe_plastic.py), at the cell sizes of the planned beds.

Columns between floor and lid, registered materials:
  wall    one SE sphere (1 um)                                   -> flat rigid plate (finite elements)
  sese    two SE spheres on top of each other, friction 0        -> the same answer (mirror plane)
  amse    SE sphere between two AM caps of 6 um curvature, friction 0.25 (AM: 1.2 um deep, radius 1.0 um, flat backs on floor and lid)
                                                                 -> rigid sphere 6 R, Coulomb 0.25 (finite elements)
Speed: lid at MACH x SE pressure wave, bodies start with their share of it; sideways motion and spin of every body removed every 20 steps.
Measured: F = mean of lid and floor load / (Y D^2) against the flattening of one contact side / R; for 'sese' the pair side is
(2R - distance of the centres) / 2 / R; for 'amse' (D - distance of the two AM apexes) / 2 / R.
"""
import argparse

import numpy as np

from lab import OUT, bed_from_clouds, cap_points, cap_surface, eng, Guide, sphere_body, write


def run(kind, cells, wall, mach, to, shift, touch="local_gap", tip=None, edge=None, threads=1):
    if tip is not None:
        eng.TIP_LEAD = tip
    if edge is not None:
        eng.EDGE_LEAD = edge
    eng.start("cpu", threads)
    se, am = eng.material_se(), eng.material_am()
    v = mach * eng.wave_speeds(se)[0]
    h = 1.0 / cells
    g0 = 0.6 * h
    W = {"wall": 1.75, "sese": 1.75, "amse": 2.5}[kind]
    W = round(W * cells) / cells
    at = np.array([0.5 * W + shift[0] * h, 0.5 * W + shift[1] * h])
    R = 0.5
    if kind == "wall":
        bodies = [sphere_body((*at, R + g0), R, cells, 1, (0, 0, -0.5 * v))]
        top = 1.0 + 2 * g0
    elif kind == "sese":
        bodies = [sphere_body((*at, R + 0.5 * g0), R, cells, 1, (0, 0, -0.25 * v)), sphere_body((*at, 3 * R + 1.5 * g0), R, cells, 1, (0, 0, -0.75 * v))]
        top = 2.0 + 2 * g0
    else:
        depth, half, Ra = 1.2, 1.0, 3.0
        low, up = (*at, depth - Ra), (*at, depth + 1.0 + 2 * g0 + Ra)
        def cap(c, side, vz):
            m, a = cap_surface(c, Ra, depth, half, side, cells)
            return dict(x=cap_points(c, Ra, depth, half, side, cells), mx=m, ma=a, curv=1 / Ra, material=0, v=(0, 0, vz))
        bodies = [cap(low, +1, 0.0), sphere_body((*at, depth + g0 + R), R, cells, 1, (0, 0, -0.5 * v)), cap(up, -1, -v)]
        top = 2 * depth + 1.0 + 2 * g0
    bed = bed_from_clouds(bodies, materials=(am, se), friction=((0.25, 0.25), (0.25, 0.0)), box_um=(W, W, top + 0.2), cells_per_um=cells, lid_um=top)
    n_col = (0, len(bodies)) if kind != "amse" else (2, 1)
    sim = eng.Engine(bed, touch_rule=touch, wall_touch_rule=wall, n_colours=n_col)
    guide = Guide(sim)
    c0, _ = guide.centres()
    rows, area = [], W * W
    um = bed.lx_um

    def flat():
        z = guide.centres()[0][:, 2] * um
        lid = (sim.z_lid - bed.z_floor) * um
        if kind == "wall":
            return (1.0 - lid) / 2 / R
        if kind == "sese":
            return (1.0 - (z[1] - z[0])) / 2 / R
        return (1.0 - (z[2] - z[0] - (c0[2, 2] - c0[0, 2]) * um + 1.0 + 2 * g0)) / 2 / R / 1.0
    d1 = flat()
    while d1 < to:
        d0 = d1
        sim.run(20, -v)
        fr = sim.frame()
        d1 = flat()
        mean = guide.means()[0]
        want = mean.copy()
        want[:, :2] = 0.0
        guide.set(want)
        rows.append((0.5 * (d0 + d1), 0.5 * (fr["p_lid_gpa"] + fr["p_floor_gpa"]) * area / se.sigma_y_gpa, fr["p_lid_gpa"], fr["p_floor_gpa"], fr["remainder"] / max(fr["w_lid"], 1e-30), fr["d_slip"] / max(fr["w_lid"], 1e-30)))
    return np.array(rows), sim, guide


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=("wall", "sese", "amse"), required=True)
    ap.add_argument("--cells", type=int, required=True)
    ap.add_argument("--wall", default="mirror")
    ap.add_argument("--touch", default="local_gap")
    ap.add_argument("--mach", type=float, default=0.01)
    ap.add_argument("--to", type=float, default=0.36)
    ap.add_argument("--shift", type=float, nargs=2, default=(0.0, 0.0))
    ap.add_argument("--tip", type=float, default=None)
    ap.add_argument("--edge", type=float, default=None)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    r, sim, _ = run(a.kind, a.cells, a.wall, a.mach, a.to, a.shift, a.touch, a.tip, a.edge)
    name = f"a1_{a.kind}_{a.cells}c_{a.wall}{a.tag}"
    np.savetxt(OUT / f"{name}.csv", r, delimiter=",", fmt="%.6g", header="flattening_of_one_side_over_R,force_over_Y_D2,p_lid,p_floor,remainder_over_w_lid,slip_over_w_lid", comments="")
    at = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35)
    val = [float(np.mean(r[np.abs(r[:, 0] - q) <= 0.01, 1])) if (np.abs(r[:, 0] - q) <= 0.01).any() else None for q in at]
    write(name, dict(inputs=vars(a), points=sim.n_pts, steps=sim.steps, flattening=at, force_over_Y_D2=val, leads=[eng.EDGE_LEAD, eng.TIP_LEAD]))
    print(name, " ".join("-" if q is None else f"{q:.4f}" for q in val), "steps", sim.steps, "points", sim.n_pts, flush=True)


if __name__ == "__main__":
    main()
