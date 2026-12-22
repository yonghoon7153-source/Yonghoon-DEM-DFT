#!/usr/bin/env python3
"""Attack 1 / 10: the AM share of a wall load when SE is caught between the AM and the wall.

One AM grain of 6 um (its lower cap, 1.0 um deep, radius 1.6 um, flat back at the lid) comes down on seven SE grains of 1 um that lie on the floor (one under the apex, six
around it, 1.02 um apart), registered materials and friction.  The floor is what a lid is in the bed: a rigid plane that reads the load of every grain.
At floor loads of 1, 2, 4 ... 20 GPa um2 (one AM of the planned beds carries about 10 - 20): AM share of the floor load, height of the AM apex by the lid, SE volume
below the floor plane, SE volume inside the AM sphere.  Same load, other cells: the answers must agree if the read-out is to mean the bed and not the grid.
"""
import argparse
import math

import numpy as np

from lab import OUT, bed_from_clouds, cap_points, cap_surface, eng, Guide, sphere_body, write


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", type=int, required=True)
    ap.add_argument("--wall", required=True)
    ap.add_argument("--mach", type=float, default=0.02)
    ap.add_argument("--to", type=float, default=20.0)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    eng.start("cpu", 1)
    se, am = eng.material_se(), eng.material_am()
    v, h = a.mach * eng.wave_speeds(se)[0], 1.0 / a.cells
    W, Ra, depth, half, g0 = 4.0, 3.0, 1.0, 1.6, 0.6 / a.cells
    at = np.array([2.03, 1.98])
    c = (*at, 1.0 + 2 * g0 + Ra)
    m, area = cap_surface(c, Ra, depth, half, -1, a.cells)
    bodies = [dict(x=cap_points(c, Ra, depth, half, -1, a.cells), mx=m, ma=area, curv=1 / Ra, material=0, v=(0, 0, -v)), sphere_body((*at, 0.5 + g0), 0.5, a.cells, 1)]
    for k in range(6):
        w = 0.2 + k * math.pi / 3
        bodies.append(sphere_body((at[0] + 1.02 * math.cos(w), at[1] + 1.02 * math.sin(w), 0.5 + g0), 0.5, a.cells, 1))
    top = depth + 1.0 + 2 * g0
    bed = bed_from_clouds(bodies, materials=(am, se), friction=((0.25, 0.25), (0.25, 0.0)), box_um=(W, W, top + 0.2), cells_per_um=a.cells, lid_um=top)
    sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule=a.wall, n_colours=(1, 7))
    guide, vol = Guide(sim), bed.body_pvol[bed.body] * W ** 3
    v_se = float(vol[bed.body > 0].sum())
    want, at_load, rows, last = [q for q in (1.0, 2.0, 4.0, 6.0, 8.0, 10.0, 15.0, 20.0) if q <= a.to], {}, [], []
    while want:
        sim.run(20, -v)
        fr = sim.frame()
        mean = guide.means()[0]
        mean[0, :2] = 0.0                                                   # the AM grain is held upright and in place by its bed
        guide_v = mean.copy()
        x = sim.v.to_numpy()
        on = bed.body == 0
        x[on, :2] -= x[on, :2].mean(0)
        sim.v.from_numpy(x)
        fl = fr["floor_by_body_gpa"] * W * W
        last = (last + [fl])[-5:]
        f = np.mean(last, 0)
        apex = ((sim.z_lid - bed.z_floor) * W - depth) * a.cells
        rows.append((sim.steps, apex, f.sum(), f[0], fr["p_lid_gpa"] * W * W))
        if f.sum() >= want[0]:
            p = sim.points()
            ca = p[on].mean(0)
            cz = ca[2] + ((np.array(c) - bodies[0]["x"].mean(0))[2])
            r = np.linalg.norm(p - np.array([ca[0], ca[1], cz]), axis=1)
            at_load[want.pop(0)] = dict(am_share=float(f[0] / f.sum()), apex_cells=float(apex), apex_um=float(apex / a.cells), se_below_floor=float(vol[~on & (p[:, 2] < 0)].sum() / v_se), se_inside_am=float(vol[~on & (r < Ra)].sum() / v_se),
                                        lid_over_floor=float(fr["p_lid_gpa"] / fr["p_floor_gpa"]), unsolved=fr["unsolved"])
            print(a.cells, a.wall, round(float(f.sum()), 2), {k: round(q, 4) for k, q in at_load[list(at_load)[-1]].items()}, flush=True)
        if apex < -1.5 * a.cells / 8:
            break
    name = f"a10_film_{a.cells}c_{a.wall}{a.tag}"
    np.savetxt(OUT / f"{name}.csv", np.array(rows)[::3], delimiter=",", fmt="%.6g", header="step,apex_cells,floor_load_GPa_um2,floor_load_on_am,lid_load", comments="")
    write(name, dict(inputs=vars(a), at_floor_load=at_load))


if __name__ == "__main__":
    main()
