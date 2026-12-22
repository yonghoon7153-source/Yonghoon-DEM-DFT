#!/usr/bin/env python3
"""fe_plastic.py in its elastic limit against the author's hertz_reference.json (force / Hertz of the same sphere)."""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
f = HERE.parent / "suyoung_3d_engine_v2_20261222/known_solutions/hertz_reference.json"
ref = json.loads(f.read_text())
x, y = np.array(ref["flattening_per_side_over_R"]), np.array(ref["nu_0.25"]["force_over_hertz"])
r = json.loads((HERE / "out/fe_elastic_check.json").read_text())
rows = np.array(r["rows"])
d, F = rows[:, 0], rows[:, 1] * r["yield_gpa"] * 4.0
mine = F / (4 / 3 * r["e"] / (1 - r["nu"] ** 2) * d ** 1.5)
theirs = np.interp(np.sqrt(d), np.sqrt(x), y)
for a, b, c in zip(d, mine, theirs):
    print(f"flattening / R {a:.3f}   mine / Hertz {b:.4f}   author / Hertz {c:.4f}   {100 * (b / c - 1):+.2f} %")
