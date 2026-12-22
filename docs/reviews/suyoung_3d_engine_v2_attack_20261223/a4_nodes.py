#!/usr/bin/env python3
"""Attack 4 / 7: "numbers and colours play no part in the answer, bit for bit".

  ties        four equal SE spheres on the floor, one AM sphere (1.6 um) above their middle, mirror-symmetric on the grid, registered friction, pressed 400 steps.  Nodes on the mirror planes
              hold two SE bodies of equal mass, and 'heaviest first' has nothing to order them by but the colour.  Same bed, other colours (set in the state, as in the author's test).
  shaken      the same bed with every coordinate moved by one float32 step (no ties): how large is the change of rounding alone?
"""
import json

import numpy as np

from lab import eng, write


def stack():
    AM, SE = eng.material_am(), eng.material_se()
    S, a = eng.Sphere, 0.5 + 1.0 / 64
    bodies = [S((2.0, 2.0, 1.63), 0.8, 0)] + [S((2.0 + i * a, 2.0 + j * a, 0.52), 0.5, 1) for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1))]
    return eng.bed_from_bodies(bodies, materials=(AM, SE), friction=((0.25, 0.25), (0.25, 0.0)), box_um=(4.0, 4.0, 3.0), cells_per_um=8, lid_um=2.44)


def press(bed, colour, wall):
    sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule=wall)
    if colour is not None:
        sim.set_state(dict(sim.state(), colour=np.array(colour, dtype=np.int32)))
    cp, _ = eng.wave_speeds(eng.material_se())
    p, ties = [], 0
    for _ in range(20):
        sim.run(20, -0.03 * cp)
        fr = sim.frame()
        p.append(fr["p_lid_gpa"])
    ns = sim.ns
    nq = ns.n_q[None]
    nb, b0, m = ns.q_nb.to_numpy()[:nq], ns.q_b0.to_numpy()[:nq], ns.b_m.to_numpy()
    for q in np.flatnonzero(nb >= 3):
        k = m[b0[q]:b0[q] + nb[q]]
        ties += bool((np.diff(k) == 0).any())
    return sim.state()["x"], np.array(p), ties, int((nb >= 3).sum())


def main():
    eng.start("cpu", 1)
    res = {}
    for wall in ("mirror", "local_gap"):
        x0, p0, ties, many = press(stack(), None, wall)
        out = dict(nodes_of_three_or_more_in_the_last_step=many, of_these_with_two_equal_masses=ties, lid_pressure_gpa=float(p0[-1]))
        for name, bed, colour in (("other_colours", stack(), [0, 3, 1, 4, 2]), ("shaken", eng.shake(stack(), 1), None)):
            x, p, _, _ = press(bed, colour, wall)
            out[name] = dict(coordinates_bit_equal=float((x == x0).mean()), largest_difference_cells=float(np.abs(x - x0).max() * 32), largest_pressure_difference_gpa=float(np.abs(p - p0).max()))
        res[f"ties, wall {wall}"] = out
        print(json.dumps({wall: out}), flush=True)
    write("a4_nodes", dict(results=res))


if __name__ == "__main__":
    main()
