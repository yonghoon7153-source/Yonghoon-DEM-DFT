#!/usr/bin/env python3
"""How far apart (+) or overlapped (-) are the surfaces that push on each other in a pressed bed?  DEVELOPMENT_DATA_ONLY, physics_result false.

Reads a state file of the small bed (suyoung_3d_engine_v2.py RUN with the numbers below), does the grid part of one step at the lid's
standing height, and collects for every pair that pushes: kind, bodies at the node, measured distance of the surfaces there (cells, without
the lead).  Percentiles are weighted with the push.  With --frames it also keeps a short table of the run.

  python3 bed_gaps.py STATE.npz [--frames RUN.json]
The run behind out/bed_small.*:  RUN --cells 6 --seed 101 --lx 4 --ly 4 --lz 5.5 --d-am 2 --n-am 4 --target-gpa 0.3 --mach 0.02 --hold-steps 4000
    --damp-hold 0 --damp-unload 0 --touch local_gap --wall-touch local_gap --colours 4 16 --list-fraction 1.0 --stop-after unload --threads 1
    (state: end of the hold).  out/mirror_history/bed_small.* is the same run with the wall rule 'mirror', which the engine no longer has
"""
import argparse
import csv
import json

import numpy as np

import common

BED = dict(cells_per_d_se=6, seed=101, lx_um=4.0, ly_um=4.0, lz_um=5.5, d_am_um=2.0, n_am_target=4)
COLOURS = (4, 16)
AT = (0.05, 0.25, 0.50, 0.75, 0.95)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("state")
    ap.add_argument("--wall-touch", choices=("none", "local_gap"), default="local_gap")
    ap.add_argument("--frames", default=None)
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    eng = common.engine()
    eng.start("cpu", threads=1)
    bed = eng.bed_from_packing(**BED)
    sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule=a.wall_touch, n_colours=COLOURS)
    sim.load(a.state, allow_change="only read, not gone on with")
    sim.substep(0.0)                                                          # the lists of this step are read below
    tip = {k: eng.TIP_LEAD * bed.dx * bed.body_curvature[bed.body_material == m][0] for m, k in enumerate(("AM", "SE"))}      # part of the lead inside p_gap
    ns = sim.ns
    nq = ns.n_q[None]
    n_b, b0, p0 = ns.q_nb.to_numpy(), ns.q_b0.to_numpy(), ns.q_p0.to_numpy()
    push, allow, gap, colour = ns.p_lam.to_numpy(), ns.p_allow.to_numpy(), sim.p_gap.to_numpy(), ns.b_colour.to_numpy()
    rows = {}
    for q in range(nq):
        p = p0[q]
        for i in range(n_b[q]):
            for j in range(i + 1, n_b[q]):
                if allow[p] < 1e29:
                    k = sorted("AM" if colour[b0[q] + s] < COLOURS[0] else "SE" for s in (i, j))
                    rows.setdefault(("-".join(k), "2 bodies" if n_b[q] == 2 else "3 or more"), []).append((push[p], gap[p] + tip[k[0]] + tip[k[1]]))
                p += 1
    total, res = sum(np.array(r)[:, 0].sum() for r in rows.values()), {}
    for k, r in sorted(rows.items()):
        r = np.array(r)
        r = r[r[:, 0] > 0]
        if len(r):
            r = r[np.argsort(r[:, 1])]
            c = np.cumsum(r[:, 0]) / r[:, 0].sum()
            res[", ".join(k)] = dict(pushing=len(r), share_of_push=round(float(r[:, 0].sum() / total), 4), distance_cells_5_25_50_75_95_percent=[round(float(r[np.searchsorted(c, f), 1]), 3) for f in AT])
    if a.frames:
        run, f = json.loads(open(a.frames).read())["parts"][-1], eng.read_frames(a.frames)
        for q in f:
            for wall in ("floor", "lid"):
                q[f"am_behind_{wall}_pct"], q[f"se_behind_{wall}_pct"] = q[f"beyond_{wall}_pct"]
        keep = ("steps", "phase", "lid_height_um", "p_lid_gpa", "p_floor_gpa", "p_inside_gpa", "am_share_lid", "am_share_inside", "am_share_floor", "porosity", "solid_fraction", "am_behind_floor_pct", "se_behind_floor_pct",
                "am_behind_lid_pct", "se_behind_lid_pct", "w_lid", "e_kinetic", "e_elastic", "d_plastic", "d_friction", "d_slip", "d_damping", "remainder", "unsolved")
        with open(f"{a.out}/bed_small.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(keep)
            w.writerows([[f"{q[k]:.6g}" if isinstance(q[k], float) else q[k] for k in keep] for q in f[::3] + f[-1:]])
        res["run"] = dict(status=run["status"], schedule=run["schedule"], steps=f[-1]["steps"], unsolved=sum(q["unsolved"] for q in f), node_solves=sum(q["iterated"] for q in f), surface_points_lost=max(q["surface_points_lost"] for q in f),
                          slip_over_lid_work=f[-1]["d_slip"] / f[-1]["w_lid"], remainder_over_lid_work=f[-1]["remainder"] / f[-1]["w_lid"], code_sha256=run["settings"]["code_sha256"])
    common.write("bed_small", a.out, dict(bed=BED, touch_rule="local_gap", wall_touch_rule=a.wall_touch, state="end of the hold"), "none (what the rule leaves behind in a bed)", res, {})


if __name__ == "__main__":
    main()
