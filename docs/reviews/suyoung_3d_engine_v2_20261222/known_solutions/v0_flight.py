#!/usr/bin/env python3
"""V0: one elastic sphere flies and spins freely.  DEVELOPMENT_DATA_ONLY, physics_result false.  Written before the first run.

Inputs   SE elasticity (E 22.06 GPa, nu 0.36), yield never reached; diameter 16 cells, periodic box 24 cells; flight speed
         (0.05, 0.02, -0.004) x pressure wave speed, spin axis (0, 0.6, 0.8), rim speed 0.05 x wave speed; one full turn
         (about 5,000 steps), during which the sphere passes the periodic boundary twice
Measured momentum, angular momentum (points + their local motion), distance of every point from the centre, surface points
Lines    [design V0] change of the momentum <= 1e-5;  "the shape stays": largest change of a point's distance from the centre
         <= 0.02 cell (number fixed before the run, same as in the test)
"""
import argparse
import math

import numpy as np

import common

CELLS, STEPS_TURN = 16, None
LINE_P, LINE_SHAPE = 1e-5, 0.02


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default="cpu")
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    eng = common.engine()
    eng.start(a.arch, 1 if a.arch == "cpu" else None)
    mat = eng.Material("SE_elastic", 22.06, 0.36, 1e6, 1.0)
    cp, _ = eng.wave_speeds(mat)
    R_box = 0.5 / 1.5
    omega = 0.05 * cp / R_box
    bed = eng.bed_from_bodies([eng.Sphere((0.9, 0.75, 1.0), 0.5, 0, velocity=(0.05 * cp, 0.02 * cp, -0.004 * cp), spin=(0.0, 0.6 * omega, 0.8 * omega))], materials=(mat,),
                              friction=((0.0,),), box_um=(1.5, 1.5, 2.0), cells_per_um=CELLS, lid_um=1.95)
    sim = eng.Engine(bed)

    def spin():
        x = sim._around(sim.points() - sim.body_centre(0)) / bed.lx_um
        v, C = sim.v.to_numpy().astype(float), sim.C.to_numpy().astype(float)
        L = np.cross(x, v - v.mean(0)).sum(0) + 0.25 * sim.dx ** 2 * np.stack([C[:, 2, 1] - C[:, 1, 2], C[:, 0, 2] - C[:, 2, 0], C[:, 1, 0] - C[:, 0, 1]], 1).sum(0)
        return L

    fr = sim.frame()
    p0, L0, r0, e0 = fr["momentum"], spin(), sim.body_shape(0), fr["e_kinetic"]
    steps, rows = int(math.ceil(2 * math.pi / (omega * sim.dt))), []
    for i in range(10):
        sim.run(steps // 10, 0.0)
        fr = sim.frame()
        rows.append((sim.steps * omega * sim.dt / 2 / math.pi, np.abs(fr["momentum"] - p0).max() / np.linalg.norm(p0), np.linalg.norm(spin() - L0) / np.linalg.norm(L0),
                     np.abs(sim.body_shape(0) - r0).max() * CELLS, np.abs(sim.marker_radius(0) - 0.5).max() * CELLS, fr["e_kinetic"] / e0 - 1))
        print("turn %.2f momentum %.1e spin %.1e shape %.4f cell surface points %.4f cell energy %+.1e" % rows[-1], flush=True)
    r = np.array(rows)
    res = dict(points=sim.n_pts, steps=sim.steps, turns=float(r[-1, 0]), momentum_change=float(r[:, 1].max()), spin_change=float(r[:, 2].max()), shape_cells=float(r[:, 3].max()),
               surface_points_cells=float(r[:, 4].max()), kinetic_energy_change=float(r[-1, 5]), wall_load=float(fr["p_lid_gpa"] + fr["p_floor_gpa"]))
    common.write("v0_flight", a.out, dict(cells_per_diameter=CELLS, flight_mach=[0.05, 0.02, -0.004], rim_mach=0.05), dict(momentum=LINE_P, shape_cells=LINE_SHAPE), res,
                 {"V0": bool(res["momentum_change"] <= LINE_P and res["shape_cells"] <= LINE_SHAPE)})


if __name__ == "__main__":
    main()
