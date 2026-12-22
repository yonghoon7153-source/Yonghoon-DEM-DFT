#!/usr/bin/env python3
"""V2: laterally confined block pressed through yield.  DEVELOPMENT_DATA_ONLY, physics_result false.  Written before the first run.

The block fills the periodic box, so it can only become shorter: uniaxial strain.  By hand, with e = ln(h / h0) < 0 and the engine's
law (Kirchhoff stress from log strain, von Mises without hardening):
  elastic                     tau = (lambda + 2 mu) e
  beyond |e| = Y / (2 mu)     tau = (lambda + 2 mu / 3) e - 2/3 Y         lid pressure = -tau / exp(e)
Inputs   registered SE: E 22.06 GPa, nu 0.36, Y 0.30 GPa (yields at e = -0.0185); 4 x 4 cells wide, HEIGHT cells high; lid speed
         MACH x pressure wave speed, start with the matching even squeeze speed; the wall touch rules of the engine
Measured lid and floor pressure of a frame; e of the middle half of the block (material points, middle of the frame); also e from the
         lid height, which contains what the walls themselves give way (reported, no line)
Lines    [design V2] stress off by <= 1 % for |e| from 0.004 to the end (0.04), lid and floor
"""
import argparse
import math

import numpy as np

import common

LINE, FROM, TO = 0.01, 0.004, 0.04


def hand(e, mat):
    mu, lam = mat.e_gpa / 2 / (1 + mat.nu), mat.e_gpa * mat.nu / (1 + mat.nu) / (1 - 2 * mat.nu)
    tau = np.where(-e > mat.sigma_y_gpa / 2 / mu, (lam + 2 * mu / 3) * e - 2 / 3 * mat.sigma_y_gpa, (lam + 2 * mu) * e)
    return -tau / np.exp(e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--height-cells", type=int, default=16)
    ap.add_argument("--mach", type=float, default=0.0005)
    ap.add_argument("--wall-touch", choices=("none", "local_gap", "mirror"), required=True)
    ap.add_argument("--arch", default="cpu")
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    eng = common.engine()
    eng.start(a.arch, 1 if a.arch == "cpu" else None)
    mat = eng.material_se()
    cp, _ = eng.wave_speeds(mat)
    h, v = a.height_cells / 8.0, a.mach * cp
    bed = eng.bed_from_bodies([eng.Box((0.0, 0.0, 0.0), (0.5, 0.5, h), 0, squeeze=v / (h / 0.5))], materials=(mat,), friction=((0.0,),), box_um=(0.5, 0.5, h + 1.0),
                              cells_per_um=8, lid_um=h)
    sim = eng.Engine(bed, wall_touch_rule=a.wall_touch)
    z0 = sim.points()[:, 2]
    low, high = np.abs(z0 - 0.25 * h) < 0.1, np.abs(z0 - 0.75 * h) < 0.1
    l0 = z0[high].mean() - z0[low].mean()

    def strain():
        z = sim.points()[:, 2]
        return math.log((z[high].mean() - z[low].mean()) / l0)

    old, rows = 0.0, []
    while old > -TO:
        z1 = sim.z_lid
        sim.run(20, -v)
        fr, e = sim.frame(), strain()
        rows.append((0.5 * (old + e), fr["p_lid_gpa"], fr["p_floor_gpa"], math.log(0.5 * (z1 + sim.z_lid - 2 * bed.z_floor) * bed.lx_um / h), fr["remainder"] / fr["w_lid"], fr["d_plastic"] / fr["w_lid"]))
        old = e
    r = np.array(rows)
    use = -r[:, 0] >= FROM
    lid, floor = r[use, 1] / hand(r[use, 0], mat) - 1, r[use, 2] / hand(r[use, 0], mat) - 1
    gives = (r[:, 0] - r[:, 3]) * a.height_cells                     # what lid and floor together give way, cells
    res = dict(points=sim.n_pts, steps=sim.steps, lid_worst=float(np.abs(lid).max()), floor_worst=float(np.abs(floor).max()), lid_mean=float(lid.mean()), floor_mean=float(floor.mean()),
               walls_give_way_cells={f"e={q:g}": round(float(np.interp(q, -r[:, 0], gives)), 4) for q in (0.004, 0.01, 0.02, 0.04)},
               ledger_left_over=float(r[-1, 4]), plastic_share=float(r[-1, 5]))
    common.write(f"v2_block_{a.height_cells}c_wall-{a.wall_touch}", a.out, dict(material=vars(mat), height_cells=a.height_cells, mach=a.mach, wall_touch_rule=a.wall_touch),
                 f"|p / p_hand - 1| <= {LINE} for {FROM} <= |e| <= {TO}", res, {"V2": bool(max(res["lid_worst"], res["floor_worst"]) <= LINE)})
    np.savetxt(f"{a.out}/v2_block_{a.height_cells}c_wall-{a.wall_touch}.csv", r[:: max(1, len(r) // 100)], delimiter=",", fmt="%.6g",
               header="e_middle,p_lid_gpa,p_floor_gpa,e_from_lid_height,remainder_over_w_lid,plastic_over_w_lid", comments="")


if __name__ == "__main__":
    main()
