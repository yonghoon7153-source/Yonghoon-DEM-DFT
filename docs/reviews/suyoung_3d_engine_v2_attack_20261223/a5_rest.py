#!/usr/bin/env python3
"""Attack 3: a pressed bed left alone.  Does its pressure or energy go up by itself?

The tiny bed of a8_cli.py (4 cells, 3 x 3 um, 4 AM of 1.5 um) or the author's small bed is taken from the end of its loading, the lid stands still for STEPS steps.  Every 1000 steps: lid and floor pressure (mean of
the last 200 steps), kinetic energy, elastic energy, energy made by walls (d_slip) and the remainder, all over the lid work of the loading; mean ln det F; grain volume beyond
the walls and SE volume inside the AM spheres (points x their volume).
"""
import argparse

import numpy as np

from lab import OUT, eng, write


def inside_am(sim, bed):
    """SE volume nearer to an AM centre than the AM radius - 0 (AM stay spheres to 1e-3) and beyond lid / floor, over the box volume between the walls."""
    x, h = sim.points(), (sim.z_lid - bed.z_floor) * bed.lx_um
    v = bed.body_pvol[bed.body] * bed.lx_um ** 3
    n_am = int((bed.body_material == 0).sum())
    se = bed.body >= n_am
    hit = np.zeros(len(x), bool)
    for a in range(n_am):
        d = sim._around(x - sim.body_centre(a))
        hit |= se & ((d ** 2).sum(1) < (bed.lx_um / bed.body_curvature[a]) ** 2)
    box = bed.lx_um * bed.ly_um * h
    out = (x[:, 2] < 0) | (x[:, 2] > h)
    return float(v[hit].sum() / box), float(v[out].sum() / box)


def lost(sim, bed):
    """Surface points farther than 1.5 cells (in some axis) from every material point of their body: body, height above the floor, lid height, distance to the nearest point (cells)."""
    x, m, c = sim.points() / bed.lx_um * bed.nx, sim._um(sim.mx.to_numpy()) / bed.lx_um * bed.nx, []
    for b in range(len(bed.body_material)):
        q = x[bed.body == b]
        for i in np.flatnonzero(bed.mbody == b):
            d = np.abs(q - m[i])
            d[:, 0] = np.minimum(d[:, 0], bed.nx - d[:, 0])
            d[:, 1] = np.minimum(d[:, 1], bed.ny - d[:, 1])
            far = d.max(1).min()
            if far > 1.3:
                c.append(dict(body=b, material="AM" if bed.body_material[b] == 0 else "SE", height_cells=float(m[i][2]), lid_cells=float((sim.z_lid - bed.z_floor) * bed.nx), nearest_point_cells=float(far)))
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wall", required=True)
    ap.add_argument("--steps", type=int, default=30000)
    ap.add_argument("--target", type=float, default=0.30)
    ap.add_argument("--mach", type=float, default=0.02)
    ap.add_argument("--cells", type=int, default=4)
    ap.add_argument("--porosity", type=float, default=None, help="press to this porosity instead of to the target pressure")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    eng.start("cpu", 1)
    bed = eng.bed_from_packing(cells_per_d_se=a.cells, seed=102, lx_um=3.0, ly_um=3.0, lz_um=4.5, d_am_um=1.5, n_am_target=4)
    sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule=a.wall, n_colours=(4, 16))
    v = eng.clock(bed, platen_mach=a.mach)["v_wall"]
    p, phase = [], "load"
    por = lambda: 1.0 - bed.solid_volume() / (bed.area * (sim.z_lid - bed.z_floor))
    while (len(p) < 3 or min(p[-3:]) < a.target) if a.porosity is None else por() > a.porosity:          # a single hit of a flying grain can fool the first way; the second presses to a height
        sim.run(20, (-v if not p or p[-1] < 0.75 * a.target else -0.25 * v) if a.porosity is None else -v if por() > a.porosity + 0.02 else -0.25 * v)
        fr = sim.frame()
        p.append(fr["p_lid_gpa"])
    w0, n0, rows, keep = fr["w_lid"], sim.steps, [], []
    base = {k: fr[k] for k in ("d_slip", "remainder", "e_elastic", "d_plastic", "d_friction")}
    unsolved = iterated = 0
    stopped = None
    while sim.steps < n0 + a.steps:
        sim.run(20, 0.0)
        try:
            fr = sim.frame()
        except eng.EngineStop as exc:
            stopped = dict(stop=str(exc), steps_at_rest=sim.steps - n0, lost_points=lost(sim, bed))
            print(stopped, flush=True)
            break
        unsolved, iterated = unsolved + fr["unsolved"], iterated + fr["iterated"]
        keep.append((fr["p_lid_gpa"], fr["p_floor_gpa"], fr["e_kinetic"]))
        if (sim.steps - n0) % 1000 == 0:
            m = np.mean(keep[-10:], 0)
            ov, out = inside_am(sim, bed)
            F = sim.F.to_numpy().astype(float) + np.eye(3)
            skin = np.concatenate([(sim.marker_radius(b) - bed.lx_um / bed.body_curvature[b]) * a.cells for b in range(bed.info["n_am"])])       # surface points of the AM: cells off their sphere
            rows.append((sim.steps - n0, m[0], m[1], m[2] / w0, (fr["e_elastic"] - base["e_elastic"]) / w0, (fr["d_slip"] - base["d_slip"]) / w0, (fr["remainder"] - base["remainder"]) / w0, (fr["d_plastic"] - base["d_plastic"]) / w0,
                         float(np.log(np.linalg.det(F)).mean()), ov, out, fr["lid_by_body_gpa"][:bed.info["n_am"]].sum() / max(fr["lid_by_body_gpa"].sum(), 1e-30), float(skin.mean()), float(np.abs(skin).max())))
            print(" ".join(f"{q:.5g}" for q in rows[-1]), "lost", fr["surface_points_lost"], flush=True)
    r = np.array(rows)
    name = f"a5_rest_{a.cells}c_{a.wall}{a.tag}"
    np.savetxt(OUT / f"{name}.csv", r, delimiter=",", fmt="%.6g", comments="", header="steps_at_rest,p_lid,p_floor,kinetic_over_w,elastic_change_over_w,slip_over_w,remainder_over_w,plastic_over_w,mean_ln_det_F,se_inside_am_over_box,beyond_walls_over_box,am_share_lid,am_surface_points_mean_off_cells,am_surface_points_worst_off_cells")
    pick = lambda q: dict(steps=float(q[0]), p_lid=float(q[1]), p_floor=float(q[2]), kinetic=float(q[3]), elastic=float(q[4]), slip=float(q[5]), remainder=float(q[6]), ln_det_F=float(q[8]), se_inside_am=float(q[9]), beyond_walls=float(q[10]), am_share=float(q[11]), am_surface_points_off_cells=[float(q[12]), float(q[13])])
    res = dict(inputs=vars(a), end_of_loading=dict(p_lid=float(np.mean(p[-3:])), steps=n0, porosity=1 - bed.solid_volume() / (bed.area * (sim.z_lid - bed.z_floor))), first=pick(r[0]), middle=pick(r[len(r) // 2]), last=pick(r[-1]), stopped=stopped, surface_points_lost_in_last_frame=fr["surface_points_lost"], lowest_p=float(r[:, 1].min()), unsolved=unsolved, iterated=iterated)
    write(name, res)
    print(name, res, flush=True)


if __name__ == "__main__":
    main()
