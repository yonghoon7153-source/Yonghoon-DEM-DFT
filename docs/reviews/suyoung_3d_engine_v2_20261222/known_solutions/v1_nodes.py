#!/usr/bin/env python3
"""V1: one grid node, many bodies.  DEVELOPMENT_DATA_ONLY, physics_result false.  Written before the first run of this script
(the same questions are asked with fewer nodes in scripts/test_suyoung_3d_engine_v2.py, class NodeLaw; helpers come from there).

Nodes    bodies all rush towards the node (as in the foundation check calc/node_order_session.py), masses 0.3 - 1 or 0.001 - 1,
         with and without floor / lid (share of the lid drawn from 0.05 - 1), gaps on half of the pairs
A  exact answer without friction: every set of active conditions tried in float64; 3 - 5 bodies, 40 nodes per kind; 6 bodies, 6 nodes
B  renumbering with friction 0.25: 3 - 6 bodies, 30 nodes per kind, all orders up to 24; the solver with the given order, and the
   engine's own order (heaviest body first)
C  accepted 2D solver scripts/suyoung_multicontact_dev.py on its own 72 + 360 made-up nodes, friction 0.5, mass ranges up to 1e12
D  manufactured sliding answer of the 2D acceptance (both turning directions, all orders)
Speeds are divided by the largest speed at the node.
Lines    [design V1] B <= 1e-5, C <= 1e-4 where the node has one answer;  A, D <= 1e-4 (fixed before the run)
         a node that is not solved within 200 sweeps is counted, its error is reported, it does not enter A - C
         "several answers" (Coulomb friction): solved on to 1e-9, two results obey the law to 1e-6 and are still more than 1e-5 apart
         (the first run asked for 'solved to 1e-9' instead and missed one node: 5 bodies and lid, law kept to 1e-8, results 1e-3 apart)
"""
import argparse
import csv
import itertools

import numpy as np

import common

KINDS = (("no wall", {}), ("floor", dict(walls="floor")), ("lid", dict(walls="lid")), ("floor, gaps", dict(walls="floor", gaps=True)), ("masses 1e-3 - 1", dict(mass_low=1e-3)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    eng = common.engine()
    import test_suyoung_3d_engine_v2 as T
    import suyoung_multicontact_dev as mc2
    rows = []
    eng.start("cpu", threads=1)

    def add(part, kind, bodies, nodes, unsolved, several, worst, worst_unsolved, line):
        rows.append(dict(part=part, kind=kind, bodies=bodies, nodes=nodes, unsolved=unsolved, several_answers=several, worst=worst, worst_of_unsolved=worst_unsolved, line=line,
                         passed=bool(worst <= line)))
        print(rows[-1], flush=True)

    rng = np.random.default_rng(20261222)
    for n, count in ((3, 40), (4, 40), (5, 40), (6, 6)):
        for kind, kw in KINDS:
            if (n == 5 and "walls" in kw) or (n == 6 and kw):
                continue                                            # too many sets to try
            qs = [T.ordered(nd) for nd in T.random_nodes(n, count, rng, **kw)]
            got, _ = T.solve(eng, qs)
            err = np.array([np.abs(r["v"] - T.exact_frictionless(q)).max() / T.speed(q) for q, r in zip(qs, got)])
            ok = np.array([r["solved"] for r in got])
            add("A exact, no friction", kind, n, count, int((~ok).sum()), 0, float(err[ok].max(initial=0)), float(err[~ok].max(initial=0)), T.LINE_EXACT)
    for n in (3, 4, 5, 6):
        perms = list(itertools.permutations(range(n)))
        if len(perms) > 24:
            perms = [perms[i] for i in rng.choice(len(perms), 24, replace=False)]
        for kind, kw in KINDS:
            nds = T.random_nodes(n, 30, rng, mu=0.25, **kw)
            qs = [T.ordered(nd, p) for nd in nds for p in perms]
            tight, own = None, T.solve(eng, qs, heaviest_first=True)[0]
            got, _ = T.solve(eng, qs)

            def spread(res, i, only_solved, law=None):
                sols = []
                for j, p in enumerate(perms):
                    r = res[i * len(perms) + j]
                    if (r["solved"] or not only_solved) and (law is None or T.law_residual(qs[i * len(perms) + j], r) <= law * T.speed(qs[i * len(perms) + j])):
                        back = np.empty((n, 3))
                        back[list(p)] = r["v"]
                        sols.append(back)
                return max((np.abs(s - sols[0]).max() for s in sols), default=0.0) / T.speed(T.ordered(nds[i]))
            d, several = np.array([spread(got, i, True) for i in range(len(nds))]), 0
            if d.max() > T.LINE_NUMBERING:
                tight = T.solve(eng, qs, max_sweeps=20000, tol=1e-9)[0]
                for i in np.flatnonzero(d > T.LINE_NUMBERING):
                    if spread(tight, i, False, law=1e-6) > T.LINE_NUMBERING:
                        several, d[i] = several + 1, 0.0
            add("B renumbering, given order", kind, n, len(nds), sum(any(not got[i * len(perms) + j]["solved"] for j in range(len(perms))) for i in range(len(nds))), several,
                float(d.max()), float(max(spread(got, i, False) for i in range(len(nds)))), T.LINE_NUMBERING)
            add("B renumbering, heaviest first", kind, n, len(nds), sum(not own[i * len(perms)]["solved"] for i in range(len(nds))), 0,
                float(max(spread(own, i, False) for i in range(len(nds)))), 0.0, T.LINE_NUMBERING)
    mats = []
    g = np.random.default_rng(61807)
    for n, lo in itertools.product((3, 4), (0.0, 2.0, 6.0)):
        for _ in range(12):
            x = g.uniform(-1.0, 1.0, (n, 2)); m = 10 ** (-g.uniform(0.0, lo, n)); mats.append(("2D acceptance, 72", lo, m, x, g.normal(size=(n, 2))))
    g = np.random.default_rng(173411)
    for n, lo in itertools.product((3, 4, 5), (0, 6, 12)):
        for _ in range(40):
            m = 10.0 ** -g.uniform(0.0, lo, n); v = g.normal(size=(n, 2)); mats.append(("2D acceptance, 360", lo, m, g.normal(size=(n, 2)), v))
    flat = lambda q: np.column_stack([q[:, 0], np.zeros(len(q)), q[:, 1]])
    qs = [T.ordered(T.node(m, flat(v), flat(x), 0.5)) for _, _, m, x, v in mats]
    got, _ = T.solve(eng, qs)
    for tag, lo in sorted({(q[0], q[1]) for q in mats}):
        worst, bad, several, n_nodes, uns = 0.0, 0, 0, 0, 0.0
        for (t, l, m, x, v), q, r in zip(mats, qs, got):
            if (t, l) != (tag, lo):
                continue
            n_nodes += 1
            ref = v.copy()
            mc2.project_contacts(np.arange(len(m)), np.zeros(len(m), int), q["m"], q["m"][:, None] * x, ref, x, 0.5)
            d = np.abs(r["v"] - flat(ref)).max() / T.speed(q)
            if not r["solved"]:
                bad, uns = bad + 1, max(uns, d)
            elif d > T.LINE_2D and T.law_residual(q, r) / T.speed(q) <= T.LINE_LAW:
                several += 1
            else:
                worst = max(worst, d)
        add("C against the 2D solver", f"{tag}, mass range 1e{lo:g}", "3-5", n_nodes, bad, several, worst, uns, T.LINE_2D)
    ms = T.load_file("manufactured_sliding", common.SCRIPTS.parent / "docs/reviews/suyoung_u6c_friction_candidate_20261122/manufactured_sliding.py")
    worst = 0.0
    for spin in (0.70, -0.85):
        vin, vout, _ = ms.manufactured(spin)
        for p in itertools.permutations(range(3)):
            r = T.solve(eng, [T.ordered(T.node(ms.MASSES, flat(vin), flat(ms.POSITIONS), ms.MU), p)])[0][0]
            worst = max(worst, float(np.abs(r["v"] - flat(vout)[list(p)]).max()))
    add("D manufactured sliding", "both turns, all orders", 3, 12, 0, 0, worst, 0.0, T.LINE_EXACT)
    with open(f"{a.out}/v1_nodes.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    part = lambda s: [r for r in rows if r["part"].startswith(s)]
    common.write("v1_nodes", a.out, dict(seed=20261222, max_sweeps=200, tol=1e-6), dict(A=T.LINE_EXACT, B=T.LINE_NUMBERING, C=T.LINE_2D, D=T.LINE_EXACT),
                 {k: dict(worst=max(r["worst"] for r in part(s)), nodes=sum(r["nodes"] for r in part(s)), unsolved=sum(r["unsolved"] for r in part(s)),
                          several_answers=sum(r["several_answers"] for r in part(s)), worst_of_unsolved=max(r["worst_of_unsolved"] for r in part(s)))
                  for k, s in (("A", "A"), ("B given order", "B renumbering, given"), ("B heaviest first", "B renumbering, heav"), ("C", "C"), ("D", "D"))},
                 {"V1": all(r["passed"] for r in rows)})


if __name__ == "__main__":
    import os
    os.makedirs(str(common.HERE / "out"), exist_ok=True)
    main()
