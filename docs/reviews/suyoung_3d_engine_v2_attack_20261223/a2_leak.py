#!/usr/bin/env python3
"""Attack 3 / 10: does a wall hold back a body that another body presses into it?  (SE between an AM sphere and the floor)

One SE sphere (1 um, registered) on the floor under the lower cap of a 6 um AM sphere whose flat back stands at the lid; the lid presses until the
apex of the AM is --stop cells above the floor, slowed to a quarter over the last half cell, then the load reached is held with the lid program's servo for --hold steps.  The floor is a rigid plane at height 0, so no material may
be below it.  Reported after every 100 steps: lid load, SE volume below the floor plane (share of the SE volume, points x their volume), deepest SE
point and deepest AM point below the floor (cells), height of the AM apex.
"""
import argparse

import numpy as np

from lab import OUT, bed_from_clouds, cap_points, cap_surface, eng, Guide, sphere_body, write


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", type=int, default=8)
    ap.add_argument("--wall", required=True)
    ap.add_argument("--stop", type=float, default=2.0, help="height of the AM apex above the floor where the lid stops (cells)")
    ap.add_argument("--hold", type=int, default=4000)
    ap.add_argument("--mach", type=float, default=0.01)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    eng.start("cpu", 1)
    se, am = eng.material_se(), eng.material_am()
    v, h = a.mach * eng.wave_speeds(se)[0], 1.0 / a.cells
    W, R, Ra, depth, half = 2.5, 0.5, 3.0, 1.2, 1.0
    W = round(W * a.cells) / a.cells
    at, g0 = (0.5 * W, 0.5 * W), 0.6 * h
    c = (*at, 1.0 + 2 * g0 + Ra)
    m, area = cap_surface(c, Ra, depth, half, -1, a.cells)
    bodies = [dict(x=cap_points(c, Ra, depth, half, -1, a.cells), mx=m, ma=area, curv=1 / Ra, material=0, v=(0, 0, -v)), sphere_body((*at, R + g0), R, a.cells, 1, (0, 0, -0.5 * v))]
    top = depth + 1.0 + 2 * g0
    bed = bed_from_clouds(bodies, materials=(am, se), friction=((0.25, 0.25), (0.25, 0.0)), box_um=(W, W, top + 0.2), cells_per_um=a.cells, lid_um=top)
    sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule=a.wall)
    guide, rows = Guide(sim), []
    is_se = bed.body == 1

    def look(phase, fr):
        z = (sim.x.to_numpy()[:, 2] * bed.nx - bed.k_floor)                        # cells above the floor
        apex = (sim.z_lid - bed.z_floor) * bed.nx - depth * a.cells
        rows.append((phase, sim.steps, apex, fr["p_lid_gpa"] * W * W, fr["p_floor_gpa"] * W * W, float((z[is_se] < 0).mean()), float(-min(0.0, z[is_se].min())), float(-min(0.0, z[~is_se].min())),
                     float(z[~is_se].min()), fr["remainder"] / max(fr["w_lid"], 1e-30), fr["d_slip"] / max(fr["w_lid"], 1e-30)))

    def upright():
        mean = guide.means()[0]
        mean[:, :2] = 0.0
        guide.set(mean)
    while (sim.z_lid - bed.z_floor) * bed.nx - depth * a.cells > a.stop:
        sim.run(20, -v if (sim.z_lid - bed.z_floor) * bed.nx - depth * a.cells > a.stop + 0.5 else -0.25 * v)
        fr = sim.frame()
        upright()
        if sim.steps % 100 == 0:
            look(0, fr)
    n0, p0, p = sim.steps, float(np.mean([q[3] for q in rows[-5:]])) / W ** 2, fr["p_lid_gpa"]
    while sim.steps < n0 + a.hold:
        sim.run(20, eng.old.compute_two_stage_servo_velocity(p, p0, 0.25 * v, 0.5))       # the lid program's own servo keeps the load of the stop
        fr = sim.frame()
        p = fr["p_lid_gpa"]
        upright()
        if (sim.steps - n0) % 100 == 0:
            look(1, fr)
    r = np.array(rows)
    name = f"a2_leak_{a.cells}c_{a.wall}_stop{a.stop:g}{a.tag}"
    np.savetxt(OUT / f"{name}.csv", r, delimiter=",", fmt="%.6g", header="hold,step,am_apex_cells_by_lid,lid_load_GPa_um2,floor_load_GPa_um2,se_volume_share_below_floor,se_deepest_cells,am_deepest_cells,am_lowest_point_cells,remainder_over_w,slip_over_w", comments="")
    s, e = r[r[:, 0] == 0][-1], r[-1]
    keys = ("step", "lid_load", "floor_load", "se_share_below_floor", "se_deepest_cells", "am_deepest_cells", "am_lowest_point_cells", "slip_over_w")
    pick = lambda q: dict(zip(keys, (float(q[i]) for i in (1, 3, 4, 5, 6, 7, 8, 10))))
    write(name, dict(inputs=vars(a), at_lid_stop=pick(s), at_end_of_hold=pick(e)))
    print(name, "\n stop", pick(s), "\n end ", pick(e), flush=True)


if __name__ == "__main__":
    main()
