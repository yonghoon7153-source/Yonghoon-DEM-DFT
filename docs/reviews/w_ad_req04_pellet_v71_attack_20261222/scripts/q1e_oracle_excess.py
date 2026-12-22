#!/usr/bin/env python3
"""Q1e: a bed-wide fault (excess of one component, or a non-finite force, or another executable) + 1-2 random defects: module against the text oracle.

Prints, for every class of second defect, how many cases let cells leave as GO that the text holds.  usage: q1e_oracle_excess.py SEED N
"""
import random
import sys
import time
from collections import Counter

from atk import *
from q1_defects import catalogue
from q1c_pairs import extra
from q1d_oracle import compare, flat

wb.check_run = __import__("q1c_pairs")._real                   # no memo here

if __name__ == "__main__":
    rng, N = random.Random(int(sys.argv[1])), int(sys.argv[2])
    D, E = catalogue(), extra()
    WIDE = list(E) * 2 + ["f25_nan", "f30_nan", "f25_inf", "f30_inf", "exe_other", "mpi_other", "dt_other"] * 2
    base, t0, tally, seen = bed(), time.time(), Counter(), {}
    names = [n for n in D if not n.startswith(("INPUT_A",))]
    for _ in range(N):
        if time.time() - t0 > 80:
            break
        runs = dict(base)
        w, wk = rng.choice(WIDE), rng.choice([KM["0.28"], KM["0.56"]])
        runs[wk] = {**D, **E}[w](runs[wk])
        tag = []
        for _k in range(rng.choice((1, 1, 2))):
            name, key = rng.choice(names), rng.choice(BEDKEYS)
            if runs[key] is None or isinstance(runs[key], list):
                continue
            try:
                runs[key] = D[name](runs[key])
            except Exception:                                  # noqa: BLE001
                continue
            tag.append((name, "same" if key == wk else "other"))
        mod, txt, leaves, stays, word, why = compare(flat(runs.values()), whole_run=False)
        tally["n"] += 1
        if leaves:
            tally["LEAVES"] += 1
            seen.setdefault(tuple(sorted({n for n, _ in tag})), []).append((w, tag, len(leaves), sorted(txt[leaves[0]][1])))
        tally["STAYS"] += bool(stays)
    print(dict(tally), f"{time.time() - t0:.0f} s")
    for k, v in sorted(seen.items(), key=lambda x: (len(x[0]), x[0])):
        print(f"{len(v):3d} {' + '.join(k):45s} e.g. {v[0]}")
