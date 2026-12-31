"""Reads one of the small beds that lie beside this file (surface points of 111 pressed grains: AM 2 um x 16, SE 1 um x 95, 4 x 4 x 9.3 um, 6 cells across an SE grain).  DEVELOPMENT_DATA_ONLY.

    python docs/data/suyoung_3d_transport_20261231/open_bed.py bed_held_300MPa.npz [voxel in cells, default 0.5]

In the file: points_um (surface points, floor at z = 0), body (grain of each), is_am, radius_um (of the grain before pressing), sides_um (periodic box), cell_um, lid_um.  The points of a grain
stand in the order in which the tool made them on the ball (directions)."""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
import suyoung_3d_contact_area as A  # noqa: E402
import suyoung_3d_transport as T  # noqa: E402

with np.load(HERE / sys.argv[1], allow_pickle=False) as z:
    given = dict(points_um=z["points_um"], body=z["body"], is_am=z["is_am"], radius_um=z["radius_um"], sides_um=tuple(float(q) for q in z["sides_um"]), cell_um=float(z["cell_um"]), floor_um=0.0, lid_um=float(z["lid_um"]))
given["made"] = np.vstack([A.directions(k) for k in np.bincount(given["body"])])
c = A.read(**given)
print(f"height {given['lid_um']:.3f} um · coverage of AM {100 * c['coverage']:.2f} % · areas (um2) " + " · ".join(f"{k} {v:.2f} ({c['contacts'][k]} contacts)" for k, v in c["area_um2"].items()) + f" · points brought back {c['left_behind']}")
for kind, q in T.read(**given, voxel=float(sys.argv[2]) if len(sys.argv) > 2 else 0.5, axes="xyz", contacts=c)["carriers"].items():
    a = q["answers"][0]
    print(f"{kind}: part of the volume {q['part']:.4f} · f_z {a['f_z']:.4f} (inside {a['f_z_inside']:.4f}) · f_x {a['f_x']:.4f} · f_y {a['f_y']:.4f}")
