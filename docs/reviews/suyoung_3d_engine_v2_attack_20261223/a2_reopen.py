#!/usr/bin/env python3
"""Attack 2: flat contact faces, opened and closed again.  Two SE spheres (registered, friction 0, 8 cells) between lid and floor (mirror) are pressed until each contact side is flattened by
0.2 R, the lid opens until nothing touches, stops the grains, and comes back.  Read from the surface points of the two faces (within 0.15 um of the axis): their distance when the force
goes to zero, and when it comes back.  0 would be right for faces; the engine closes TIP_LEAD x (1/R1 + 1/R2) early, with the radii as the spheres were made: 0.175 cell at 8 cells.
"""
import argparse
import json

import numpy as np

from lab import bed_from_clouds, eng, Guide, sphere_body, write


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", type=int, nargs="+", default=[8, 14])
    a = ap.parse_args()
    res = {}
    for cells in a.cells:
        eng.start("cpu", 1)
        se, W, R = eng.material_se(), 14.0 / 8.0, 0.5
        W = round(W * cells) / cells
        v, g0 = 0.01 * eng.wave_speeds(se)[0], 0.6 / cells
        at = (0.5 * W, 0.5 * W)
        bed = bed_from_clouds([sphere_body((*at, R + 0.5 * g0), R, cells, 0, (0, 0, -0.25 * v)), sphere_body((*at, 3 * R + 1.5 * g0), R, cells, 0, (0, 0, -0.75 * v))], materials=(se,), friction=((0.0,),),
                              box_um=(W, W, 2.4), cells_per_um=cells, lid_um=2.0 + 2 * g0)
        sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule="mirror")
        guide = Guide(sim)

        def look():
            z = guide.centres()[0][:, 2] * W
            low, up = sim.surface_points(0), sim.surface_points(1)
            near = lambda q: np.hypot(q[:, 0] - at[0], q[:, 1] - at[1]) < 0.15
            face = up[near(up) & (up[:, 2] < z[1] - 4.0 / cells / 2), 2].mean() - low[near(low) & (low[:, 2] > z[0] - 4.0 / cells / 2), 2]
            top, bottom = low[near(low)], up[near(up)]
            return (1 - (z[1] - z[0])) / 2 / R, float((bottom[:, 2].min() - top[:, 2].max()) * cells), float((np.median(np.sort(bottom[:, 2])[: max(3, len(bottom) // 3)]) - np.median(np.sort(top[:, 2])[-max(3, len(top) // 3):])) * cells)

        def pair_push():
            ns = sim.ns
            q0, nb, p0 = ns.n_q[None], ns.q_nb.to_numpy(), ns.q_p0.to_numpy()
            two = np.flatnonzero(nb[:q0] == 2)
            return float(ns.p_lam.to_numpy()[p0[two]].sum()) / sim.dt * W * W                     # GPa um2

        def go(speed, still=False):
            sim.run(20, speed)
            sim.frame()
            m = guide.means()[0]
            m[:, :2] = 0.0
            if still:
                m[:] = 0.0
            guide.set(m)
        while look()[0] < 0.2:
            go(-v)
        top_push, faces = pair_push(), look()[2]
        while pair_push() > 0.0:
            go(+v)
        opened = look()[2]
        for _ in range(40):
            go(+v)
        # both grains at rest, upper one brought back by hand at a tenth of the lid speed (no lid in reach)
        go(0.0, still=True)
        back = None
        for _ in range(4000):
            want = np.array([[0, 0, 0], [0, 0, -0.5 * v]])
            guide.set(want)
            sim.run(10, 0.0)
            f = pair_push()
            if f > 1e-3 * top_push:
                back = look()[2]
                break
        res[cells] = dict(push_at_the_end_of_pressing_GPa_um2=top_push, faces_apart_while_pressed_cells=faces, faces_apart_when_the_push_ends_cells=opened, faces_apart_when_it_begins_again_cells=back, lead_of_the_tip_part_cells=2 * eng.TIP_LEAD / (R * cells))
        print(cells, json.dumps(res[cells]), flush=True)
    write("a2_reopen", dict(results=res))


if __name__ == "__main__":
    main()
