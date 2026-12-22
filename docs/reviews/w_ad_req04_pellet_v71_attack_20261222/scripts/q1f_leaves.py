#!/usr/bin/env python3
"""Q1f: every leaf of the input of one run x every 'missing-like' or odd value: is the run still GO?  (three runs: with breaks, without, comparison arm)

A leaf the text needs (G-S4-1 .. 6) that is missing must not leave as GO.  Lines printed = the run (or one of its two cells) still leaves.
"""
from atk import *

NAN, INF = float("nan"), float("inf")
BAD = [("None", None), ("nan", NAN), ("'nan'", "nan"), ("''", ""), ("'N/A'", "N/A"), ("inf", INF), ("-inf", -INF), ("0", 0), ("'0.0'", "0.0"), ("-1", -1), ("True", True), ("False", False),
       ("()", ()), ("'-'", "-"), ("DELETE", "DELETE")]


def leaves(r):
    """(path, setter) for every leaf of a RunInput."""
    out = []

    def seq(name, get, put, m, depth):
        out.append((f"{name}[{m}]", lambda v: put(tuple(get()[:m]) + (() if v == "DELETE" else (v,)) + tuple(get()[m + 1:]))))

    for f in ("arm", "P_fab_MPa", "seed", "W_Jm2", "S3_step", "S3_dump_sha256", "force_source", "pressure_history", "face_list", "setup", "breaks", "bonds", "faces", "particles", "holds"):
        out.append((f, lambda v, f=f: None if v == "DELETE" else r._replace(**{f: v})))
    for f in ("setup", "face_list"):
        for m in range(len(getattr(r, f))):
            seq(f, lambda f=f: getattr(r, f), lambda x, f=f: r._replace(**{f: x}), m, 0)
    for m, e in enumerate(r.breaks):
        for q in (0, 1):
            out.append((f"breaks[{m}][{q}]", lambda v, m=m, q=q, e=e: r._replace(breaks=r.breaks[:m] + (tuple(e[:q]) + (() if v == "DELETE" else (v,)) + tuple(e[q + 1:]),) + r.breaks[m + 1:])))
    for what, rows in (("particles", (0, 7)), ("faces", (0, len(r.faces) - 1)), ("bonds", (0, 7))):
        for m in rows:
            row = getattr(r, what)[m]
            for f in row._fields:
                out.append((f"{what}[{m}].{f}", lambda v, what=what, m=m, f=f: None if v == "DELETE" else r._replace(**{what: rep(getattr(r, what), m, **{f: v})})))
                if isinstance(getattr(row, f), tuple):
                    for q in range(3):
                        out.append((f"{what}[{m}].{f}[{q}]", lambda v, what=what, m=m, f=f, q=q, x=getattr(row, f): r._replace(**{what: rep(getattr(r, what), m, **{f: x[:q] + (() if v == "DELETE" else (v,)) + x[q + 1:]})})))
    for s in HOLDS:
        h = r.holds[s]
        for f in h._fields:
            out.append((f"{s}.{f}", lambda v, s=s, f=f: None if v == "DELETE" else hold(r, s, **{f: v})))
        for m in (0, 3, 50, len(h.records) - 1):
            for q in range(3):
                out.append((f"{s}.records[{m}][{q}]", lambda v, s=s, m=m, q=q, h=h: hold(r, s, records=h.records[:m] + (h.records[m][:q] + (() if v == "DELETE" else (v,)) + h.records[m][q + 1:],) + h.records[m + 1:])))
        for b in (32, 37):
            for q in range(4):
                out.append((f"{s}.forces[{b}][{q}]", lambda v, s=s, b=b, q=q, h=h: hold(r, s, forces={**h.forces, b: h.forces[b][:q] + (() if v == "DELETE" else (v,)) + h.forces[b][q + 1:]})))
    return out


if __name__ == "__main__":
    n = 0
    for key in (KM["0.56"], KM["0.11"], KC):
        base = bed()
        for path, put in leaves(base[key]):
            stay = {}
            for name, v in BAD:
                try:
                    r = put(v)
                except Exception:                              # noqa: BLE001
                    continue
                if r is None:
                    continue
                n += 1
                try:
                    got = {(c.key, c.state): c.verdict for c in wb.decide(PLAN, [r if k == key else x for k, x in base.items()], TESTS)}
                except Exception as exc:                       # noqa: BLE001
                    print("CRASH", key, path, name, repr(exc))
                    continue
                go = tuple(s[-3:] for s in HOLDS if got[key, s] == "GO")
                if go:
                    stay.setdefault(go, []).append(name)
            for go, names in stay.items():
                print(f"{'cmp' if key[0] != 'main' else 'W' + key[3]:6s} {path:28s} GO at {'+'.join(go):8s} with {' '.join(names)}")
    print("inputs tried", n)
