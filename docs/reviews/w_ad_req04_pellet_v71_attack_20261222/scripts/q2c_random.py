#!/usr/bin/env python3
"""Q2c: random differences of every kind inside held-back cells; every outgoing byte compared.  Reported: the columns through which a difference shows.

usage: q2c_random.py SEED N
"""
import random
import sys
import time
from collections import Counter

from atk import *
from q2_leak import HOLD_KINDS, changed, history

A, B = HOLDS
RUN_LEVEL = {
    "coefficient_mismatch": lambda r, g: r._replace(bonds=rep(r.bonds, g.randrange(8), F_rc_nN=str(1000 * g.random()))),
    "no S3 dump": lambda r, g: r._replace(S3_dump_sha256=None),
    "no original face list": lambda r, g: r._replace(face_list=None),
    "original count wrong": lambda r, g: r._replace(face_list=(g.randrange(1, 14), r.face_list[1])),
    "unknown pressure word": lambda r, g: r._replace(pressure_history=str(g.random())),
    "force source failed": lambda r, g: r._replace(force_source="bond_local_force"),
    "2.5 not settled": lambda r, g: hold(r, A, records=r.holds[A].records[:-1]),
    "2.5 not settled (last out)": lambda r, g: hold(r, A, records=r.holds[A].records[:-1] + ((END[A], "2.6", "2.6"),)),
    "setup missing (comparison)": lambda r, g: r._replace(setup=(None, g.randrange(1, 99), "1e-05")),
}


def shake(r, g, both):
    """Change what is only inside: forces of the held hold(s), hashes, plate records (still settled), virial, sign of forces, setup of the comparison arm."""
    for s in ((A, B) if both else (A,)):
        if g.random() < 0.7:
            r = hold(r, s, forces={b: tuple(None if x is None else repr(float(x) * 1.0) if r.arm == "main" else repr(g.uniform(-5, 5)) for x in v) for b, v in r.holds[s].forces.items()})
        r = hold(r, s, dump_sha256=t.sha(str(g.random())) if r.holds[s].dump_sha256 else None)
        w = g.uniform(0.0001, 0.003)
        r = hold(r, s, records=tuple((m, p, v) if k < 5 or k == len(r.holds[s].records) - 1 else (m, repr(float(p) * (1 + g.uniform(-w, w) / 50)), repr(float(v) * (1 + g.uniform(-w, w) / 50)))
                                     for k, (m, p, v) in enumerate(r.holds[s].records)))
    r = r._replace(S3_dump_sha256=t.sha(str(g.random())) if r.S3_dump_sha256 else None)
    return r


if __name__ == "__main__":
    g, N = random.Random(int(sys.argv[1])), int(sys.argv[2])
    t0, n, tally, eg = time.time(), 0, Counter(), {}
    bonds = [b for b, *_x in t.BONDS]
    for _ in range(N):
        if time.time() - t0 > 80:
            break
        X = g.choice(BEDKEYS)
        level = g.random() < 0.5
        kind = g.choice([k for k in (RUN_LEVEL if level else HOLD_KINDS) if X == KC or "comparison" not in k])
        gone = g.sample(bonds, g.randrange(0, 5))              # broken by the end of 3.0 (the same in both histories when 3.0 leaves)
        res = []
        for _h in (0, 1):
            if level:
                gone = g.sample(bonds, g.randrange(0, 6))      # both holds are held: the whole history may differ
            early = tuple(b for b in gone if g.random() < 0.5)
            runs = history(X, early=early, late=tuple(b for b in gone if b not in early))
            r = shake(runs[X], g, level)
            runs[X] = RUN_LEVEL[kind](r, g) if level else HOLD_KINDS[kind](r)
            got = look(runs)
            res.append((got, pack(runs).files, early, tuple(gone)))
        (g1, f1, e1, d1), (g2, f2, e2, d2) = res
        held = [s for s in HOLDS if g1[X, s][0] != "GO" and g2[X, s][0] != "GO"]
        if A not in held or (level and B not in held):
            tally["not a pair of held cells"] += 1
            continue
        n += 1
        if f1 == f2:
            tally["same bytes"] += 1
            continue
        cols = sorted({c for w in changed(f1, f2) if ":" in w for c in w.split(": ", 1)[1].split(",")} - {"text", "faces_sha256", "table_sha256", "sentences_sha256", "face_list_ref"})
        key = (("run held" if level else "2.5 held") + f" · {kind}", "main" if X[0] == "main" else "comparison", ",".join(cols))
        tally["differs"] += 1
        eg.setdefault(key, []).append((e1, d1, e2, d2, sorted(g1[X, A][1]), sorted(g2[X, A][1])))
    print(dict(tally), "pairs", n, f"{time.time() - t0:.0f} s")
    for k, v in sorted(eg.items()):
        print(len(v), k, "e.g.", v[0])
