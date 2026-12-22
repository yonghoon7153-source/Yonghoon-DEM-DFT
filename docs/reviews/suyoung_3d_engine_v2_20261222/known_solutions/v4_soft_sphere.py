#!/usr/bin/env python3
"""V4 (extra, not on the list of this task): one soft SE sphere pressed flat between floor and lid.  DEVELOPMENT_DATA_ONLY, physics_result
false.  Written before the first run.

There is no outside solution here (design: to be registered apart), only the change with the cells.
Inputs   registered SE: E 22.06 GPa, nu 0.36, yield 0.30 GPa, no hardening; diameter 1 um = CELLS cells; box 1.75 diameters wide, periodic;
         frictionless walls, rules 'local_gap' and 'none' (the first run, out/mirror_history, had 'mirror' instead of 'local_gap'; that rule
         is no longer in the engine); lid Mach 0.01 of the SE wave, sphere starts with half the lid speed, gap 1 cell on both sides for
         'local_gap', 3 cells for 'none'; pressed until the height is 0.70 of the diameter
Measured mean of lid and floor load / (Y D^2) against flattening = 1 - height / diameter, at 0.05, 0.10, ... 0.30, each the mean over
         +- 0.01 of flattening
Lines    [design V4] change between two cell sizes <= 5 %: applied to 12 and 24 cells at every flattening listed; 8 and 16 cells are
         reported against 24
"""
import argparse
import json

import numpy as np

import common

AT = (0.05, 0.10, 0.15, 0.20, 0.25, 0.30)
LINE, WIDTH, MACH = 0.05, 1.75, 0.01


def press(eng, cells, wall):
    eng.start("cpu", 1)
    mat = eng.material_se()
    cp, _ = eng.wave_speeds(mat)
    v, g = MACH * cp, (1.0 if wall != "none" else 3.0) / cells
    bed = eng.bed_from_bodies([eng.Sphere((0.5 * WIDTH, 0.5 * WIDTH, 0.5 + g), 0.5, 0, velocity=(0.0, 0.0, -0.5 * v))], materials=(mat,), friction=((0.0,),),
                              box_um=(WIDTH, WIDTH, 1.1 + 2.0 * g), cells_per_um=cells, lid_um=1.0 + 2.0 * g)
    sim, rows = eng.Engine(bed, wall_touch_rule=wall), []
    height = lambda: (sim.z_lid - bed.z_floor) * bed.lx_um
    while height() > 0.685:
        h = height()
        sim.run(20, -v)
        fr = sim.frame()
        rows.append((1.0 - 0.5 * (h + height()), 0.5 * (fr["p_lid_gpa"] + fr["p_floor_gpa"]) * WIDTH ** 2 / mat.sigma_y_gpa, fr["remainder"] / max(fr["w_lid"], 1e-30)))
    r = np.array(rows)
    return [float(r[np.abs(r[:, 0] - q) <= 0.01, 1].mean()) for q in AT], float(r[-1, 2]), sim.n_pts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    eng = common.engine()
    force = {}
    for wall in ("local_gap", "none"):
        for cells in (8, 12, 16, 24):
            force[f"{wall} {cells}"], left, n = press(eng, cells, wall)
            print(wall, cells, n, " ".join(f"{q:.4f}" for q in force[f"{wall} {cells}"]), f"ledger left over {left:+.3f}", flush=True)
    off = {k: [round(p / q - 1.0, 4) for p, q in zip(f, force[k.split()[0] + " 24"])] for k, f in force.items() if not k.endswith(" 24")}
    res = dict(flattening=AT, load_over_yield_times_d2=force, against_24_cells=off, none_over_local_gap_24=[round(p / q, 4) for p, q in zip(force["none 24"], force["local_gap 24"])])
    common.write("v4_soft_sphere", a.out, dict(cells=[8, 12, 16, 24], mach=MACH, box_diameters=WIDTH), f"|F12 / F24 - 1| <= {LINE} at every flattening listed", res,
                 {f"V4 {w}": bool(max(abs(q) for q in off[f"{w} 12"]) <= LINE) for w in ("local_gap", "none")})
    print(json.dumps(off))


if __name__ == "__main__":
    main()
