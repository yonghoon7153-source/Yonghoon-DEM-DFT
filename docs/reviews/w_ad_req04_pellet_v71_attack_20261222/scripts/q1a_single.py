#!/usr/bin/env python3
"""Q1a: every single defect alone, in each of the four runs of a bed: which cells stay GO, and why the others do not."""
from atk import *
from q1_defects import catalogue


def flat(runs):
    out = []
    for r in runs.values():
        out += [] if r is None else r if isinstance(r, list) else [r]
    return out


if __name__ == "__main__":
    D = catalogue()
    base = look(bed())
    print("clean bed:", {short(k): v[0] for k, v in base.items()})
    crash = []
    for name, d in D.items():
        line = []
        for key in BEDKEYS:
            runs = bed()
            try:
                runs[key] = d(runs[key])
                got = look(flat(runs))
            except Exception as exc:                           # noqa: BLE001
                crash.append((name, key, repr(exc)))
                line.append("CRASH")
                continue
            here = {k: v for k, v in got.items()}
            go = sorted(short(k) for k, v in here.items() if v[0] == "GO")
            own = {st[-3:]: (here[key, st][0], "+".join(f"{a}{sorted(b)}" if any(b) else a for a, b in sorted(here[key, st][1].items()))) for st in HOLDS if (key, st) in here}
            line.append(f"GO {len(go)}/8 own={own}")
        same = len(set(line)) == 1
        print(f"{name:22s} " + (line[0] if same else " || ".join(f"[{'cmp' if k[0] != 'main' else k[3]}] {x}" for k, x in zip(BEDKEYS, line))))
    print("crashes:", crash)
