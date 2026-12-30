"""When two pressed balls first touch sideways: engine (runs of side_gap.py) against finite elements (fe_bulge_24.json).      python compare.py FOLDER"""
import json
from pathlib import Path
import sys

import numpy as np

F = np.array(json.loads((Path(__file__).resolve().parent / "fe_bulge_24.json").read_text())["rows"])
print("cells | gap g/R (both sides together, cells) | shift | finite elements: flattening | engine: flattening (thickness of the ball) at the first push, at 2 % of the lid speed | gap left then (cells)")
for c in (8, 12, 16):
    for g in (0.01, 0.02, 0.03, 0.05):
        for s in ("0", "0.5"):
            r = np.load(Path(sys.argv[1]) / f"side_{c}_{g:g}_{s}_0.005.npz")["rows"]
            thick = r[:, 0] - r[:, 6] - r[:, 7]                                          # um = parts of the diameter; what of the ball stands behind lid and floor has not been pressed away
            at = [np.flatnonzero(r[:, 5] > q) for q in (0.001, 0.02)]
            want = f"{np.interp(g, F[:, 3], F[:, 0]):.3f}"
            print(f"{c:3d} | {g:.2f} ({2 * g * 0.5 * c:.2f}) | {s:>3s} | {want} | " + (" · ".join(f"{thick[k[0]]:.3f}" for k in at) + " | " + " · ".join(f"{r[k[0], 2] * c:+.3f}" for k in at) if len(at[1]) else f"no touch up to {thick[-1]:.3f} | {r[-1, 2] * c:+.3f}"))
