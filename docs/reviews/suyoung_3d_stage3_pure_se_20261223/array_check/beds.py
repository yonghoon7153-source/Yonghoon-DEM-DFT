#!/usr/bin/env python3
"""Random SE beds of the engine beside the lattices the elements can answer exactly.  DEVELOPMENT_DATA_ONLY, physics_result false.

usage: beds.py FOLDER NAME=yield ...     reads FOLDER/NAME/*.frames.jsonl (parts in order), prints mean floor pressure / yield stress in windows of solid fraction while pressing.
Lattices: cubic with closed sides (die_12), cubic pressed all round (iso_sc_8), face-centred cubic pressed all round (iso_fcc_12)."""
import glob, json, sys
from pathlib import Path
import numpy as np
here = Path(__file__).resolve().parent
AT = np.arange(0.845, 0.99, 0.01)
def fe(n):
    r = json.loads((here / (n + ".json")).read_text())["rows"]
    D, p = np.array([q["D"] for q in r]), np.array([q["p_lid"] for q in r]) / 0.30
    out = []
    for a in AT:
        m = np.abs(D - a) <= 0.012
        out.append(np.polyfit(D[m] - a, p[m], 1)[1] if m.sum() > 2 and D.min() <= a <= D.max() else np.nan)
    return out
line = lambda n, v: print(n.ljust(30) + "".join("   -  " if not np.isfinite(x) else "%6.2f" % x for x in v))
print("solid fraction".ljust(30) + "".join("%6.3f" % x for x in AT)); line("elements: cubic, closed sides", fe("die_12")); line("elements: cubic, all round", fe("iso_sc_8")); line("elements: fcc, all round", fe("iso_fcc_12"))
for q in sys.argv[2:]:
    n, sy = q.split("="); f = []
    for p in sorted(glob.glob("%s/%s/*.frames.jsonl" % (sys.argv[1], n))):
        f += [json.loads(l) for l in open(p) if l.strip().endswith("}")]
    f = [k for k in f if k["phase"] == "load"]
    D, p = np.array([1 - k["porosity"] for k in f]), np.array([k["p_floor_gpa"] for k in f]) / float(sy)
    line("engine " + n, [p[np.abs(D - a) <= 0.005].mean() if (np.abs(D - a) <= 0.005).sum() > 2 else np.nan for a in AT])
