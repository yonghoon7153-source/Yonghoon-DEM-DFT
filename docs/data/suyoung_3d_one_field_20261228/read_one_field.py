"""Read the shared-field runs against a run of block 1 (new06, new08): porosity and load share at the end of the hold, and the curve in between.
  python read_one_field.py RUNDIR REFERENCE.frames.jsonl [NAME ...]"""
import json
import sys
from pathlib import Path

import numpy as np

d, ref = Path(sys.argv[1]), Path(sys.argv[2])


def frames(f):
    return [json.loads(x) for x in open(f)]


def at(rows, key, value, want):
    """want where key first reaches value during loading (straight line between two smoothed frames)."""
    load = [r for r in rows if r["phase"] == "load"]
    k = np.convolve([r[key] for r in load], np.ones(9) / 9, "valid")
    w = np.convolve([r[want] for r in load], np.ones(9) / 9, "valid")
    i = int(np.argmax(k >= value))
    return float("nan") if k.max() < value or i == 0 else float(np.interp(value, k[i - 1:i + 1], w[i - 1:i + 1]))


names = sys.argv[3:] or sorted({f.name.split(".")[0] for f in d.glob("*.frames.jsonl")})
REF = ref.name.split(".")[0] + " (block 1)"
rows = {REF: frames(ref)}
for n in names:
    rows[n] = [r for f in sorted(d.glob(n + ".part*.frames.jsonl")) for r in frames(f)]
print(f"{'run':18s} {'steps':>6s} {'phase':>5s} {'lid GPa':>8s} {'porosity %':>10s} {'AM share':>9s}   porosity % at 30 100 200 280 MPa (floor and lid mean)")
for n, r in rows.items():
    for x in r:
        x["p_mean"] = 0.5 * (x["p_lid_gpa"] + x["p_floor_gpa"])
        x["por"] = 100 * x["porosity"]
    e = r[-1]
    a = e["am_share_inside"]
    print(f"{n:18s} {e['steps']:6d} {e['phase']:>5s} {e['p_lid_gpa']:8.4f} {e['por']:10.2f} {a if a is None else round(a, 3)!s:>9s}   " + " ".join(f"{at(r, 'p_mean', p, 'por'):6.2f}" for p in (0.03, 0.10, 0.20, 0.28)))
print("\npressure needed for the same solid fraction, over " + REF)
for n, r in rows.items():
    if n == REF:
        continue
    print(f"{n:18s} " + "  ".join(f"{s:.2f}: {at(r, 'solid_fraction', s, 'p_mean') / at(rows[REF], 'solid_fraction', s, 'p_mean'):5.2f}" for s in (0.70, 0.75, 0.80, 0.85)))
