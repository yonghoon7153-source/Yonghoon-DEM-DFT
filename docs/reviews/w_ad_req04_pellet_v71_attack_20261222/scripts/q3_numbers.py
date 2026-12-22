#!/usr/bin/env python3
"""Q3: outgoing numbers against the independent recalculation, on the module's own campaign and on my own random beds.   usage: q3_numbers.py SEED SECONDS"""
import random
import sys
import time
import traceback

import recalc
from atk import *
from gen import make_bed

SHAPES = {
    "plain": {},
    "tiny and huge areas": dict(area=lambda g: 10 ** g.uniform(-9, 3)),
    "very tiny areas": dict(area=lambda g: 10 ** g.uniform(-16, -1)),
    "equal areas and radii": dict(area=lambda g: g.choice((0.1, 0.2, 0.4)), radius=lambda g: g.choice((0.05, 0.1, 0.2))),
    "all radii equal": dict(area=lambda g: 0.2, radius=lambda g: 0.1),
    "no unbonded face": dict(p_bond=1.1, n_zero=0, n_nofaces=0),
    "all faces unbonded": dict(p_bond=-1, n_zero=2, n_nofaces=3),
    "edges of the orientation bins": dict(zdir=(0.866, 0.5, 0.8659999999999999, 0.8660000000000001, 0.49999999999999994, 0.5000000000000001, -0.866, -0.5, 1.0, 0.0)),
    "many two- and three-bond faces": dict(p_bond=0.95, p_multi=0.9),
    "wide radii": dict(radius=lambda g: 10 ** g.uniform(-3, -0.4)),
    "big cells": dict(n_in=9, n_ed=9),
}


def one(rng, shape):
    kw = SHAPES[shape]
    if shape == "one face only (plates)":
        pass
    runs, n = make_bed(rng, **kw)
    rows = list(runs.values())
    rng.shuffle(rows)
    p = wb.package(PLAN._replace(n_particles=n), rows, TESTS)
    return rows, p


if __name__ == "__main__":
    rng, limit = random.Random(int(sys.argv[1])), float(sys.argv[2])
    t0 = time.time()
    if sys.argv[1] == "0":
        rows = list(t.campaign().values())
        bad, go, ex, al = recalc.check_package(rows, pack(rows).files, t.SEEDS)
        print("the module's own campaign: GO cells", go, "disagreements", len(bad), bad[:3], "correctly rounded letters", ex, "of", al, f"{time.time() - t0:.0f} s")
    tally, shown = {}, 0
    names = list(SHAPES)
    k = 0
    while time.time() - t0 < limit:
        shape = names[k % len(names)]
        k += 1
        state = rng.getstate()
        try:
            rows, p = one(rng, shape)
        except Exception:                                      # noqa: BLE001
            tally.setdefault(shape, [0, 0, 0, 0, 0, 0])[5] += 1
            if shown < 3:
                shown += 1
                traceback.print_exc(limit=3)
            continue
        bad, go, ex, al = recalc.check_package(rows, p.files, t.SEEDS)
        x = tally.setdefault(shape, [0, 0, 0, 0, 0, 0])
        x[0] += 1; x[1] += go; x[2] += len(bad); x[3] += ex; x[4] += al                                                   # noqa: E702
        if bad and shown < 6:
            shown += 1
            print("DISAGREE", shape, bad[:3])
        if not go and shown < 3:
            shown += 1
            print("no GO:", shape, {v["reasons"] for v in recalc.csv_rows(p.files["verdicts.csv"])[1] if v["verdict"] != "N/A" or "missing" not in v["reasons"]})
    print(f"{'shape':34s} beds · GO cells · disagreements · letters correctly rounded / all · crashes")
    for s, x in tally.items():
        print(f"{s:34s} {x[0]:4d} {x[1]:5d} {x[2]:4d}   {x[3]} / {x[4]}   {x[5]}")
