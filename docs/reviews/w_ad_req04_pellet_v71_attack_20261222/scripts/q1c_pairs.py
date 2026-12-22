#!/usr/bin/env python3
"""Q1c: every pair of defects in one bed.  A cell that defect A alone (or B alone) holds back must not leave when both are there.

`check_run` of the module is memoised per run object (it depends on the run alone); the bed check and the merging are the module's own.
usage: q1c_pairs.py part n_parts
"""
import copy
import itertools
import sys
import time

from atk import *
from q1_defects import catalogue

_real, _memo = wb.check_run, {}


def _cached(ri, tests, n_particles=wb.N_PARTICLES):
    if id(ri) not in _memo:
        _memo[id(ri)] = (ri, _real(ri, tests, n_particles))
    c = copy.copy(_memo[id(ri)][1])
    c.why = {s: {r: dict(b) for r, b in v.items()} for s, v in c.why.items()}
    c.qual = {s: dict(q) for s, q in c.qual.items()}
    return c


wb.check_run = _cached
ONE = {}                                                       # a plan with one bed only would be another plan: keep the 36, but only one bed is filled


def cells(runs):
    out = []
    for r in runs:
        out += [] if r is None else r if isinstance(r, list) else [r]
    keys = {(r.arm, r.P_fab_MPa, r.seed, r.W_Jm2) for r in out}
    v = {(c.key, c.state): c for c in wb.decide(PLAN, out, TESTS) if c.key[1:3] == BED}
    return {k: ("absent" if k[0] not in keys else c.verdict, tuple(sorted(c.why))) for k, c in v.items()}


def extra():
    """Defects of the bed: an excess (both holds x four components x inner / boundary bond)."""
    E = {}
    for s in HOLDS:
        for k, c in enumerate(("Fn", "Fs", "tb", "tt")):
            for b, where in ((32, "inner"), (36, "edge")):
                E[f"EXCESS_{s[-3:]}_{c}_{where}"] = lambda r, s=s, k=k, b=b: fset(r, s, b, k, str(float(r.holds[s].forces[b][k]) * 1.5 + 9)) if b in r.holds[s].forces else r
    return E


if __name__ == "__main__":
    part, n_parts = int(sys.argv[1]), int(sys.argv[2])
    D = {**catalogue(), **extra()}
    base = bed()
    single = {}                                                # (name, key) -> changed run
    alone = {}
    for name, d in D.items():
        for key in BEDKEYS:
            single[name, key] = d(base[key])
            alone[name, key] = cells([single[name, key] if k == key else r for k, r in base.items()])
    bedwide = [p for p, v in alone.items() if sum(x[0] in ("HOLD", "N/A") for (k, _s), x in v.items() if k != p[1])]     # holds more than its own run
    if part == 0:
        print("placements", len(single), "· hold more than their own run:", len(bedwide), sorted({p[0] for p in bedwide}))
    t0, n, bad = time.time(), 0, {}
    todo = [(p, q) for p in bedwide for q in single if p != q][part::n_parts]
    for p, q in todo:
        if p[1] == q[1]:
            try:
                r = single[p] if not isinstance(single[p], list) and single[p] is not None else None
                if r is None:
                    continue
                both = [D[q[0]](r)]
            except Exception:                                  # noqa: BLE001   (the second change needs what the first took away)
                continue
            runs = [both[0] if k == p[1] else x for k, x in base.items()]
        else:
            runs = [single[p] if k == p[1] else single[q] if k == q[1] else x for k, x in base.items()]
        got = cells(runs)
        n += 1
        out = [k for k, v in got.items() if v[0] == "GO" and alone[p][k][0] in ("HOLD", "N/A")]
        if out:
            bad.setdefault((p[0], q[0], "same run" if p[1] == q[1] else "other run"), []).append((p[1][3] if p[1][0] == "main" else "cmp", q[1][3] if q[1][0] == "main" else "cmp", len(out)))
        if len(_memo) > 4000:
            keep = {id(x) for x in base.values()} | {id(x) for v in single.values() if v is not None for x in (v if isinstance(v, list) else [v])}
            for i in [i for i in _memo if i not in keep]:
                del _memo[i]
        if time.time() - t0 > 80:
            print("TIME", n, "of", len(todo))
            break
    print(f"part {part}/{n_parts}: pairs {n} · released {sum(len(v) for v in bad.values())}")
    for k, v in sorted(bad.items()):
        print("REL", *k, "|", " ".join(f"{a}+{b}:{m}" for a, b, m in v))
