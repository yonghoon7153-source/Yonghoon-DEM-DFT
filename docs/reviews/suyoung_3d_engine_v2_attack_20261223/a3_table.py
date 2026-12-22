#!/usr/bin/env python3
"""Lattice of a3_closure.py read at exactly the same pressure: porosity of the lid program at 0.20 - 0.40 GPa (running mean over seven frames, then linear)."""
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent / "out"
res = {}
for f in sorted(OUT.glob("a3_closure_*.csv")):
    r = np.genfromtxt(f, delimiter=",", names=True)
    p, h = (np.convolve(r[k], np.ones(7) / 7, "valid") for k in ("pressure_gpa", "height_per_layer_um"))
    row = {}
    for q in (0.20, 0.25, 0.30, 0.40):
        i = int(np.argmax(p >= q))
        row[f"{q:.2f} GPa"] = round(100 * (1 - np.pi / 6 / float(np.interp(q, p[i - 1:i + 1], h[i - 1:i + 1]))), 2)
    res[f.stem.replace("a3_closure_", "")] = row
    print(f.stem, row)
(OUT / "a3_table.json").write_text(json.dumps(dict(what="porosity in % at equal pressure", rows=res), indent=1) + "\n")
