"""Area that the reader finds on the balls of press_balls.py / area of finite elements, for several limits (cells).   python compare.py FOLDER"""
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
import suyoung_3d_contact_area as A  # noqa: E402

LIMITS = (0.0, 0.05, 0.1, 0.25)
fe = {k: np.array(json.loads((HERE / f).read_text())["rows"]) for k, f in (("sese", "fe_flat.json"), ("amse", "fe_active_material.json"))}
print("kind cells shift | flattening / R | area of finite elements um2 | reader / finite elements at a limit of", " ".join(f"{q:g}" for q in LIMITS), "cells")
for f in sorted(Path(sys.argv[1]).glob("*se_*.npz"), key=lambda q: (q.name.split("_")[0], int(q.name.split("_")[1]), q.name)):
    z = np.load(f)
    kind, cells, W, body = str(z["kind"]), int(z["cells"]), float(z["W"]), z["body"]
    for q in sorted(k[3:] for k in z.files if k.startswith("mx_")):
        d, p = float(z[f"d_{q}"]), z[f"mx_{q}"]
        true = math.pi * (0.5 * np.interp(d, fe[kind][:, 0], fe[kind][:, 2])) ** 2
        if kind == "sese":
            g = A.read(p, body, [False] * 2, np.vstack([A.directions(k) for k in np.bincount(body)]), [0.5, 0.5], (W, W), 1 / cells, floor_um=0.0, lid_um=float(z[f"lid_{q}"]), also=LIMITS)
            got = [g["area_at_um2"][f"{t:g}"]["SE-SE"] for t in LIMITS]
        else:                                                                         # the active material as the ball that it is: only the side of the electrolyte is read
            mine = p[body == 1]
            mesh = A.Mesh(A.directions(len(mine)))
            place, c = A.in_one_piece(mine, (W, W))
            place = place + [*(W * np.round((W / 2 - c[:2]) / W)), 0]
            skin, up = A.Skin(place, place.mean(0), mesh), z[f"up_{q}"]
            far = np.minimum(*(np.linalg.norm(place - (z["am_centre"][i] + [0, 0, up[b]]), axis=1) - 3.0 for i, b in ((0, 0), (1, 2)))) * cells
            got = [0.5 * float((A.part_below(far[mesh.tri] - t) * skin.area).sum()) for t in LIMITS]
        print(f"{kind} {cells:3d} {f.stem.split('_')[2]:>4s} | {d:.3f} | {true:.4f} | " + " ".join(f"{x / true:5.2f}" for x in got))
