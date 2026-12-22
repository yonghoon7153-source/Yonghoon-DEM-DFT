#!/usr/bin/env python3
"""Attack 1: is the contact force the same for every direction of the contact on the grid?  (the author pressed along z only)

Twelve pairs of equal SE spheres (registered, friction 0) in one box, far from walls and from each other: six directions, two places on the grid each.  Every 5 steps each sphere is
given its mean speed back (+- half the closing speed along the line of the pair, nothing sideways, no spin); what had to be given back is the contact force.  All pairs feel the
same thing, so the force at the same approach d must be the same for all.  Reported: force / (Y D^2) at d / (2R) = flattening of one side / R (as in a1), spread over the directions.
--elastic: AM spheres that do not yield, d from the finite elements' small depths.
"""
import argparse

import numpy as np

from lab import OUT, bed_from_clouds, eng, Guide, sphere_body, write

DIRS = dict(z=(0, 0, 1), x=(1, 0, 0), xy=(1, 1, 0), xz=(1, 0, 1), xyz=(1, 1, 1), any=(0.27, 0.53, 0.80))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", type=int, default=8)
    ap.add_argument("--mach", type=float, default=0.02, help="closing speed / SE wave")
    ap.add_argument("--to", type=float, default=0.22)
    ap.add_argument("--elastic", action="store_true")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    eng.start("cpu", 1)
    mat = eng.Material("AM_elastic", 140.0, 0.25, 1e6, 4.85 / 1.64) if a.elastic else eng.material_se()
    unit = mat.sigma_y_gpa if not a.elastic else 1.0
    v, h, rng = a.mach * eng.wave_speeds(mat)[0], 1.0 / a.cells, np.random.default_rng(5)
    bodies, lines = [], []
    for k in range(2):
        for i, (name, d) in enumerate(DIRS.items()):
            n = np.array(d, float) / np.linalg.norm(d)
            mid = np.array([1.25 + 2.5 * (i % 3), 1.25 + 2.5 * (i // 3) + 5.0 * k, 1.5]) + (rng.uniform(-0.5, 0.5, 3) * h if k else 0.0)
            gap = 0.6 * h
            for s in (-1, 1):
                bodies.append(sphere_body(mid + s * (0.5 + 0.5 * gap) * n, 0.5, a.cells, 0, tuple(-s * 0.5 * v * n)))
            lines.append((name, k, n))
    bed = bed_from_clouds(bodies, materials=(mat,), friction=((0.0,),), box_um=(7.5, 10.0, 3.0), cells_per_um=a.cells, lid_um=3.0)
    sim = eng.Engine(bed, touch_rule="local_gap", n_colours=(2,))
    guide = Guide(sim)
    N = np.array([q[2] for q in lines])
    want = np.repeat(N, 2, axis=0) * np.tile([[0.5], [-0.5]], (len(lines), 1)) * v

    def dist():
        c = guide.centres()[0]
        d = c[1::2] - c[0::2]
        for ax, side in ((0, 1.0), (1, sim.ly)):
            d[:, ax] -= np.round(d[:, ax] / side) * side
        return np.linalg.norm(d, axis=1) * bed.lx_um
    rows, d1 = [], dist()
    while d1.max() > 1.0 - 2 * a.to * 0.5:
        d0 = d1
        sim.run(5, 0.0)
        if sim.steps % 100 == 0:
            sim.frame()
        d1 = dist()
        give = guide.set(want)                                                  # momentum given back (box units)
        f = 0.5 * ((give[0::2] - give[1::2]) * N).sum(1) / (5 * sim.dt) * bed.lx_um ** 2
        rows.append(np.r_[(1.0 - 0.5 * (d0 + d1)), f / unit])
    r, m = np.array(rows), len(lines)
    at = (0.05, 0.10, 0.15, 0.20)
    tab = {}
    for j, (name, k, _) in enumerate(lines):
        x, f = r[:, j], np.convolve(r[:, m + j], np.ones(9) / 9, "same")
        tab[f"{name}{k}"] = [float(np.interp(q, x, f)) for q in at]
    t = np.array(list(tab.values()))
    res = dict(inputs=vars(a), flattening_of_one_side_over_R=at, force_over_Y_D2=tab, mean=t.mean(0), smallest_over_mean=t.min(0) / t.mean(0), largest_over_mean=t.max(0) / t.mean(0), points=sim.n_pts, steps=sim.steps)
    write(f"a1b_tilt_{a.cells}c{'_elastic' if a.elastic else ''}{a.tag}", res)
    np.savetxt(OUT / f"a1b_tilt_{a.cells}c{'_elastic' if a.elastic else ''}{a.tag}.csv", r[::4], delimiter=",", fmt="%.5g", header=",".join([f"d_{q[0]}{q[1]}" for q in lines] + [f"f_{q[0]}{q[1]}" for q in lines]), comments="")
    for k, q in tab.items():
        print(k, " ".join(f"{p:.4f}" for p in q))
    print("mean", t.mean(0).round(4), "min/mean", (t.min(0) / t.mean(0)).round(3), "max/mean", (t.max(0) / t.mean(0)).round(3), "steps", sim.steps, flush=True)


if __name__ == "__main__":
    main()
