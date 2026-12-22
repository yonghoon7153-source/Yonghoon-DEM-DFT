#!/usr/bin/env python3
"""Q1b: a confirmed excess of the W check (bed must be HOLD, all eight cells) together with ONE more defect.

Text (G-S4-4): any component over 0.5 % = `fail`, the whole bed is HOLD; an excess that follows from the bonds both runs have read is an excess
whatever else is missing.  A pair = two main runs without a break since S3.  Here W 0.28 and W 0.56 are unbroken in both holds.
The excess: F_s of the boundary bond 36 (+1.0 on ~0.9, limit 0.004) in W 0.28, at one hold.  Then each defect of the catalogue is put on W 0.28 (the run
with the excess) or on W 0.56 (its partner).  Listed: every case where cells of the bed leave as GO although the excess can still be read from the input.
"""
from atk import *
from q1_defects import catalogue

X, Y = KM["0.28"], KM["0.56"]


def flat(runs):
    out = []
    for r in runs.values():
        out += [] if r is None else r if isinstance(r, list) else [r]
    return out


def readable(r, s):
    """By hand from the raw input: the run has no break up to the end of hold s, its dump of that step is there, and bond 36 and every inner bond have F_s."""
    try:
        if any(m <= END[s] for b, m in r.breaks if m > 0):
            return False
        h = r.holds[s]
        ok = h.dump_step == END[s] and isinstance(h.dump_sha256, str)
        return ok and all(h.forces[b][1] is not None and float(h.forces[b][1]) == float(h.forces[b][1]) for b in (31, 32, 33, 34, 35, 36))
    except Exception:                                          # noqa: BLE001
        return False


if __name__ == "__main__":
    D = catalogue()
    n = bad = 0
    for s in HOLDS:
        runs = bed()
        runs[X] = fset(runs[X], s, 36, 1, "1.9")
        assert {v[0] for v in look(runs).values()} == {"HOLD"} and all("wcheck_fail" in v[1] for v in look(runs).values())
        for where, key in (("run with the excess", X), ("its partner", Y)):
            for name, d in D.items():
                runs = bed()
                runs[X] = fset(runs[X], s, 36, 1, "1.9")
                runs[key] = d(runs[key])
                got = look(flat(runs))
                n += 1
                go = sorted(short(k) for k, v in got.items() if v[0] == "GO")
                if go:
                    both = [r[0] if isinstance(r, list) else r for r in (runs[X], runs[Y])]
                    seen = all(r is not None and readable(r, s) for r in both)
                    bad += seen
                    own = got.get((key, s), ("-", {}))
                    print(f"{'STILL READABLE' if seen else 'not readable  '} | excess at {s} | {name:20s} on {where:20s} | GO {len(go)}: {' '.join(go)} | {own[0]} {sorted(own[1])}")
    print(f"cases {n} · bed leaves although the excess is still in the input {bad}")
