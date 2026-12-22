#!/usr/bin/env python3
"""Attack 2: does a pore-free bed come out pore-free?  Soft grains pressed until nothing is left between them.

2 x 2 (x LAYERS) SE spheres of 1 um, registered material, simple cubic, periodic sides, between the lid and the floor, friction 0; all sideways neighbours are
other bodies.  The lid presses with MACH x SE wave until --to GPa.  At several times the yield stress no pore can be left (every face of a grain is flat
against a neighbour), so   solid volume (points x det F) / (area x lid height)  must reach 1.  What is missing is made by the touch rule.
Reported at lid pressures 0.3, 0.6, 1, 2 GPa: 1 - that ratio = pores made by the rule ('deformed' definition of the registered solid fraction),
porosity as the lid program writes it, colours needed, list use, bodies per node.
--tip / --edge: other values of the two leads (engine constants 0.35 / 0.235), to see where the pores come from.
"""
import argparse

import numpy as np

from lab import OUT, bed_from_clouds, eng, sphere_body, write


def det(sim):
    F = sim.F.to_numpy().astype(np.float64) + np.eye(3)
    return np.linalg.det(F)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", type=int, required=True)
    ap.add_argument("--layers", type=int, default=1)
    ap.add_argument("--wall", default="mirror")
    ap.add_argument("--touch", default="local_gap")
    ap.add_argument("--mach", type=float, default=0.02)
    ap.add_argument("--to", type=float, default=2.0)
    ap.add_argument("--tip", type=float, default=None)
    ap.add_argument("--edge", type=float, default=None)
    ap.add_argument("--tag", default="")
    ap.add_argument("--save", action="store_true", help="states for a3_overlap.py")
    a = ap.parse_args()
    if a.tip is not None:
        eng.TIP_LEAD = a.tip
    if a.edge is not None:
        eng.EDGE_LEAD = a.edge
    eng.start("cpu", 1)
    se = eng.material_se()
    v = a.mach * eng.wave_speeds(se)[0]
    H = float(a.layers)
    bodies = [sphere_body((0.27 + i, 0.31 + j, 0.5 + k), 0.5, a.cells, 0, (0, 0, -v * (0.5 + k) / H)) for k in range(a.layers) for i in range(2) for j in range(2)]
    bed = bed_from_clouds(bodies, materials=(se,), friction=((0.0,),), box_um=(2.0, 2.0, H + 0.1), cells_per_um=a.cells, lid_um=H)
    sim = eng.Engine(bed, touch_rule=a.touch, wall_touch_rule=a.wall)
    vol = bed.body_pvol[bed.body]
    rows, at, want = [], {}, [0.3, 0.6, 1.0, 2.0]
    p5 = []
    while True:
        sim.run(20, -v)
        try:
            fr = sim.frame()
        except eng.EngineStop as exc:
            print("stop", exc)
            break
        p5 = (p5 + [0.5 * (fr["p_lid_gpa"] + fr["p_floor_gpa"])])[-5:]
        p, h = float(np.mean(p5)), sim.z_lid - bed.z_floor
        por = 1.0 - bed.solid_volume() / (bed.area * h)
        row = [sim.steps, h * bed.lx_um / H, p, por]
        if want and p >= want[0]:
            J = det(sim)
            z = sim.x.to_numpy()[:, 2]
            out = float(vol[(z < bed.z_floor) | (z > sim.z_lid)].sum() / vol.sum())
            at[want.pop(0)] = dict(height=row[1], porosity_lid_program=por, pores_left_deformed=1.0 - float((vol * J).sum() / (bed.area * h)), mean_J=float((vol * J).sum() / vol.sum()), beyond_the_walls=out,
                                   slip_over_w=fr["d_slip"] / fr["w_lid"], remainder_over_w=fr["remainder"] / fr["w_lid"], unsolved=fr["unsolved"], list_use=fr["list_use"])
            if a.save:
                np.savez_compressed(OUT.parent / "states" / f"a3_{a.cells}c_{a.layers}l_{a.wall}{a.tag}_{list(at)[-1]:g}.npz", x=sim.points(), body=bed.body, mx=sim._um(sim.mx.to_numpy()), mbody=bed.mbody, F=sim.F.to_numpy(), pvol=vol * bed.lx_um ** 3,
                                    height=h * bed.lx_um, box=(bed.lx_um, bed.ly_um), cells=a.cells, mx0=bed.mx * bed.lx_um, p=p)
            print(a.cells, a.wall, a.tag, f"{p:.3f}", {k: round(q, 4) for k, q in at[list(at)[-1]].items()}, flush=True)
        rows.append(row)
        if p >= a.to or not want or h * bed.lx_um / H < 0.35:
            break
    name = f"a3_closure_{a.cells}c_{a.layers}l_{a.wall}{a.tag}"
    np.savetxt(OUT / f"{name}.csv", np.array(rows), delimiter=",", fmt="%.6g", header="step,height_per_layer_um,pressure_gpa,porosity_lid_program", comments="")
    write(name, dict(inputs=vars(a), leads=[eng.EDGE_LEAD, eng.TIP_LEAD], at_pressure_gpa=at))


if __name__ == "__main__":
    main()
