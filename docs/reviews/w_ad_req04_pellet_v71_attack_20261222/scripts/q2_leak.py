#!/usr/bin/env python3
"""Q2: does anything about a held-back 2.5 MPa cell get out?  Two histories that differ only inside that cell; every outgoing byte compared.

Bed 100/311.  The run X has the same final net at 3.0 in both histories (same bonds broken by then); only WHEN they broke (2.5 or 3.0 interval), or what the 2.5 dump says, differs.
"""
import itertools

from atk import *

A, B = HOLDS
ALIVE = ("1.0", "0.5", "0.05", "0.05")


def history(X, early=(), late=(), base=None):
    """Run X with these bonds broken in the 2.5 interval / in the 3.0 interval; the dumps hold exactly the bonds that are alive (forces of the clean generator)."""
    runs = bed() if base is None else dict(base)
    r = runs[X]
    kp = 1
    shift = 1e-4 if X[3] == "0.56" else 0.0
    f = {b: tuple(wb.canon(x * (1 + shift)) for x in ((-1) ** m * (3.0 + m + kp), 0.4 + 0.1 * m, 0.02 * (m + 1), 0.01 * (m + 2))) for m, (b, *_r) in enumerate(t.BONDS)}
    r = r._replace(breaks=tuple((b, 9000 + 10 * b) for b in early) + tuple((b, 20000 + 10 * b) for b in late))
    r = hold(r, A, forces={b: v for b, v in f.items() if b not in early})
    r = hold(r, B, forces={b: v for b, v in f.items() if b not in early + late})
    runs[X] = r
    return runs


HOLD_KINDS = {
    "no dump at 2.5": lambda r: hold(r, A, dump_sha256=None),
    "dump of another step": lambda r: hold(r, A, dump_step=END[A] - 100),
    "no normal force read (all)": lambda r: all_forces(r, A, lambda b, v: (None,) + v[1:]),
    "one normal force not read (bond 37)": lambda r: fset(r, A, max(r.holds[A].forces), 0, None),
    "dump empty": lambda r: hold(r, A, forces={}),
    "stranger in the dump": lambda r: hold(r, A, forces={**r.holds[A].forces, 99: ALIVE}),
    "dump lists all S3 bonds, no value": lambda r: hold(r, A, forces={b: (None,) * 4 for b, *_x in t.BONDS}),
    "dump lists all S3 bonds, 0 for the dead": lambda r: hold(r, A, forces={**{b: ("0.0",) * 4 for b, *_x in t.BONDS}, **r.holds[A].forces}),
    "unknown rho word at 2.5": lambda r: hold(r, A, rho_class="?"),
    "S3 step after the first record": lambda r: r._replace(S3_step=5101),
    "non-finite force (comparison arm)": lambda r: fset(r, A, max(r.holds[A].forces), 1, "nan"),
}


def out(runs, kind, X):
    runs = dict(runs)
    runs[X] = HOLD_KINDS[kind](runs[X])
    got = look(runs)
    return got, pack(runs).files


def changed(f1, f2):
    """Which files / columns differ."""
    what = []
    for n in sorted(set(f1) | set(f2)):
        if f1.get(n) != f2.get(n):
            if n not in f1 or n not in f2:
                what.append(f"{n}: only in one")
                continue
            if n.endswith(".csv"):
                (cols, a), (_c, b) = t.read_csv(f1[n]), t.read_csv(f2[n])
                what.append(n.replace("P100_s311_", "") + ": " + ",".join(sorted({c for x, y in zip(a, b) for c in cols if x[c] != y[c]})))
            else:
                what.append(n.replace("P100_s311_", "") + ": text")
    return what


if __name__ == "__main__":
    total = same = 0
    for X in (KM["0.28"], KM["0.56"], KM["0.11"], KC):
        print("=====", X)
        for kind in HOLD_KINDS:
            if "comparison" in kind and X != KC:
                continue
            for name, h1, h2 in (("bond 36 broke before / after the end of 2.5", dict(early=(36,)), dict(late=(36,))),
                                 ("33 then 31  /  31 then 33", dict(early=(33,), late=(31,)), dict(early=(31,), late=(33,))),
                                 ("33+31 both early / both late", dict(early=(33, 31)), dict(late=(33, 31)))):
                g1, f1 = out(history(X, **h1), kind, X)
                g2, f2 = out(history(X, **h2), kind, X)
                ok = g1[X, A][0] != "GO" and g2[X, A][0] != "GO" and g1[X, B][0] == g2[X, B][0] == "GO"
                total += 1
                if f1 == f2 and ok:
                    same += 1
                    continue
                print(f"{kind:42s} | {name:44s} | 2.5: {g1[X, A][0]} {sorted(g1[X, A][1])} / {g2[X, A][0]} {sorted(g2[X, A][1])} · 3.0: {g1[X, B][0]}/{g2[X, B][0]}")
                for w in changed(f1, f2):
                    print("        differs:", w[:260])
    print(f"pairs {total} · every outgoing byte the same {same}")
