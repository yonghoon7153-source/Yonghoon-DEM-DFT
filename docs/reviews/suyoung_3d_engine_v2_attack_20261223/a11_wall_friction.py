#!/usr/bin/env python3
"""Attack 5: walls carry no friction in either wall rule.  What would the registered AM friction (0.25) at floor and lid change?

The tiny bed (4 cells, 3 x 3 x 4.5 um, 4 AM of 1.5 um, seed 102) between two stiff plates (AM material, 0.75 um = 3 cells thick, filling the periodic box) that lie on the engine's own
frictionless floor and lid.  Run once with friction 0 and once with 0.25 between plates and grains; everything else is the same.  Lid at Mach MACH, slowed to a quarter from 0.5 of the
target on, until the mean of lid and floor over fifty frames (1,000 steps) is 0.30 GPa.  Read at the same pressure: porosity of the bed between the plates, AM share of the push on the lower face of the upper plate and on the
upper face of the lower plate (normal impulses of the pairs, vertical part).
"""
import argparse
import json

import numpy as np

from lab import OUT, eng, write


def run(mu, seed, mach, target, cells):
    eng.start("cpu", 1)
    pack = eng.old.generate_composite_3d_packing(lx_um=3.0, ly_um=3.0, lz_um=4.5, d_am_um=1.5, n_am_target=4, seed=seed, dens_gen="lab20261014")
    am, se = eng.material_am(), eng.material_se()
    t = 0.75
    S = eng.Sphere
    bodies = [S((*c[:2], c[2] + t), r, 0) for c, r in zip(pack["am_centers_um"], pack["am_radii_um"])] + [S((*c[:2], c[2] + t), r, 1) for c, r in zip(pack["se_centers_um"], pack["se_radii_um"])]
    bodies += [eng.Box((0, 0, 0), (3.0, 3.0, t), 2), eng.Box((0, 0, 4.5 + t), (3.0, 3.0, 4.5 + 2 * t), 2, velocity=(0.0, 0.0, -mach * eng.wave_speeds(se)[0]))]
    n_am, n_se = pack["n_am"], pack["n_se"]
    bed = eng.bed_from_bodies(bodies, materials=(am, se, am), friction=((0.25, 0.25, mu), (0.25, 0.0, mu), (mu, mu, 0.0)), box_um=(3.0, 3.0, 4.5 + 2 * t + 0.25), cells_per_um=cells, lid_um=4.5 + 2 * t)
    sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule="mirror", n_colours=(4, 16, 2), list_fraction=2.0)
    v = mach * eng.wave_speeds(se)[0]
    solid = float(sum(4 / 3 * np.pi * b.radius_um ** 3 for b in bodies[:-2]))
    p, shares, curve = [], [], []
    level = lambda n: float(np.mean(p[-n:])) if p else 0.0                     # mean of lid and floor over n frames: the heavy plates swing
    while (level(50) < target or len(p) < 50) and sim.steps < 40000:
        sim.run(20, -v if level(50) < 0.5 * target else -0.25 * v)
        fr = sim.frame()
        p.append(0.5 * (fr["p_lid_gpa"] + fr["p_floor_gpa"]))
        # who pushes on the plates (last step of the frame)
        ns, nq = sim.ns, sim.ns.n_q[None]
        nb, b0, p0, col, lam, n = (q.to_numpy() for q in (ns.q_nb, ns.q_b0, ns.q_p0, ns.b_colour, ns.p_lam, ns.p_n))
        push = np.zeros((2, 2))                     # plate (lower, upper) x (AM, SE)
        low, up = sim.b_colour[len(bodies) - 2], sim.b_colour[len(bodies) - 1]
        for q in np.flatnonzero(nb[:nq] >= 2):
            k = p0[q]
            c = col[b0[q]:b0[q] + nb[q]]
            for i in range(nb[q]):
                for j in range(i + 1, nb[q]):
                    if lam[k] > 0 and (c[i] >= 20) != (c[j] >= 20):
                        plate, grain = (c[i], c[j]) if c[i] >= 20 else (c[j], c[i])
                        push[0 if plate == low else 1, 0 if grain < 4 else 1] += lam[k] * abs(n[k][2])
                    k += 1
        curve.append((sim.steps, (sim.z_lid - bed.z_floor) * 3.0 - 2 * t, p[-1]))
        shares.append(push[:, 0] / np.maximum(push.sum(1), 1e-30))
    np.savetxt(OUT / f"a11_curve_mu{mu:g}.csv", np.array(curve)[::4], delimiter=",", fmt="%.5g", header="step,bed_height_um,pressure_gpa", comments="")
    lower = (sim.points()[bed.body == len(bodies) - 2, 2].mean() - 0.0) + 0.5 * t
    upper = sim.points()[bed.body == len(bodies) - 1, 2].mean() - 0.5 * t
    h = upper - lower
    s = np.mean(shares[-10:], 0)
    return dict(plate_friction=mu, seed=seed, pressure=level(50), bed_height_um=float(h), porosity=float(1 - solid / 9.0 / h), am_share_upper_plate=float(s[1]), am_share_lower_plate=float(s[0]), steps=sim.steps,
                reached=bool(level(50) >= target), n_am=n_am, n_se=n_se)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mach", type=float, default=0.01)
    ap.add_argument("--target", type=float, default=0.30)
    ap.add_argument("--cells", type=int, default=4)
    ap.add_argument("--seeds", type=int, nargs="+", default=[102])
    ap.add_argument("--friction", type=float, nargs="+", default=[0.0, 0.25])
    a = ap.parse_args()
    res = []
    for seed in a.seeds:
        for mu in a.friction:
            res.append(run(mu, seed, a.mach, a.target, a.cells))
            print(json.dumps(res[-1]), flush=True)
    write("a11_wall_friction", dict(inputs=vars(a), runs=res))


if __name__ == "__main__":
    main()
