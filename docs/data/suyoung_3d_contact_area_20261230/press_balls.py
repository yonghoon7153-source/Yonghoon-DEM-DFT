"""Balls whose contact is known from finite elements, pressed by the engine (one CPU thread, seconds to minutes).  DEVELOPMENT_DATA_ONLY.

    python press_balls.py sese|amse CELLS SHIFT OUT_FOLDER [MACH]
sese  two electrolyte balls (1 um) on top of each other between two smooth walls          -> fe_flat.json (a rigid flat plate = the mirror plane between two equal balls)
amse  one electrolyte ball between two faces of active-material balls of 6 um, friction 0.5 -> fe_active_material.json
SHIFT: how far the axis lies from a grid line (cells).  Kept at a flattening of 0.05 .. 0.30 R of one side: the surface points (um, height above the floor).
The finite elements: python docs/reviews/suyoung_3d_engine_v2_attack_20261223/fe_plastic.py --rigid inf|6 --mu 0|0.5 --mesh 24 --yield-gpa 0.426 --to 0.40 --step 0.005 --out .."""
import os
from pathlib import Path
import sys

import numpy as np

REPO = Path(__file__).resolve().parents[3]
os.environ.setdefault("ATTACK_OUT", sys.argv[4])
sys.path.insert(0, str(REPO / "docs/reviews/suyoung_3d_engine_v2_attack_20261223"))
from lab import Guide, bed_from_clouds, cap_points, cap_surface, eng, sphere_body  # noqa: E402

kind, cells, shift, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), Path(sys.argv[4])
mach, at_flat, yield_gpa, R = float(sys.argv[5]) if len(sys.argv) > 5 else 0.005, (0.05, 0.10, 0.15, 0.20, 0.25, 0.30), 0.426, 0.5
eng.start("cpu", 1)
se, am = eng.material_se(sigma_y_gpa=yield_gpa), eng.material_am()
v, h = mach * eng.wave_speeds(se)[0], 1 / cells
g0, W = 0.6 * h, round({"sese": 1.75, "amse": 2.5}[kind] * cells) / cells
at = np.array([0.5 * W + shift * h] * 2)
if kind == "sese":
    bodies, top = [sphere_body((*at, R + 0.5 * g0), R, cells, 1, (0, 0, -0.25 * v)), sphere_body((*at, 3 * R + 1.5 * g0), R, cells, 1, (0, 0, -0.75 * v))], 2.0 + 2 * g0
else:
    depth, half, Ra = 1.2, 1.0, 3.0
    low, up = (*at, depth - Ra), (*at, depth + 1.0 + 2 * g0 + Ra)

    def cap(c, side, vz):
        m, a = cap_surface(c, Ra, depth, half, side, cells)
        return dict(x=cap_points(c, Ra, depth, half, side, cells), mx=m, ma=a, curv=1 / Ra, material=0, v=(0, 0, vz))
    bodies, top = [cap(low, +1, 0.0), sphere_body((*at, depth + g0 + R), R, cells, 1, (0, 0, -0.5 * v)), cap(up, -1, -v)], 2 * depth + 1.0 + 2 * g0
bed = bed_from_clouds(bodies, materials=(am, se), friction=((0.5, 0.5), (0.5, 0.5)), box_um=(W, W, top + 0.2), cells_per_um=cells, lid_um=top)
sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule="local_gap", n_colours=(0, 2) if kind == "sese" else (2, 1))
guide, um, kept, todo = Guide(sim), bed.lx_um, {}, list(at_flat)
c0, _ = guide.centres()


def flattened():
    z = guide.centres()[0][:, 2] * um
    return (1.0 - (z[1] - z[0])) / 2 / R if kind == "sese" else (1.0 - (z[2] - z[0] - (c0[2, 2] - c0[0, 2]) * um + 1.0 + 2 * g0)) / 2 / R


while todo:
    sim.run(20, -v)
    sim.frame()
    mean = guide.means()[0]
    want = mean.copy()
    want[:, :2] = 0.0
    if kind == "amse":
        want[0], want[2], want[1] = 0.0, (0, 0, -v), (0, 0, mean[1, 2])
    guide.set(want)
    while todo and flattened() >= todo[0]:
        q = todo.pop(0)
        m = sim.mx.to_numpy().astype(float)
        m[:, 2] -= bed.z_floor
        kept.update({f"mx_{q:.2f}": m * um, f"d_{q:.2f}": flattened(), f"up_{q:.2f}": (guide.centres()[0] - c0)[:, 2] * um, f"lid_{q:.2f}": (sim.z_lid - bed.z_floor) * um})
out.mkdir(parents=True, exist_ok=True)
np.savez_compressed(out / f"{kind}_{cells}_{shift:g}.npz", body=bed.mbody, kind=kind, cells=cells, W=W, am_centre=np.array([low, up]) if kind == "amse" else np.zeros((0, 3)), **kept)
