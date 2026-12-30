"""When does a pressed ball first touch its neighbour?  Two equal electrolyte balls (1 um, yield 0.426 GPa) side by side between smooth floor and lid, a gap of 2 g between them; both bulge, and touch
when each has bulged by g.  The test problem of a review (README.md), with two balls in place of a ball and walls.  Engine as it is: scripts/suyoung_3d_engine_v2.py, Taichi, seconds to minutes.
DEVELOPMENT_DATA_ONLY.     python side_gap.py CELLS G_OVER_R SHIFT OUT_FOLDER [MACH]          (one processor thread)
Every 20 steps: flattening of one side / R, way of the two middles apart, gap of the surface points, half width of the balls, speed of the middles apart / lid speed, how far surface points stand behind lid and floor."""
import os
from pathlib import Path
import sys
import time

import numpy as np

REPO = Path(__file__).resolve().parents[3]
cells, g, shift, out = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), Path(sys.argv[4])
mach = float(sys.argv[5]) if len(sys.argv) > 5 else 0.005
os.environ.setdefault("ATTACK_OUT", str(out / "lab"))
sys.path.insert(0, str(REPO / "docs/reviews/suyoung_3d_engine_v2_attack_20261223"))
from lab import Guide, bed_from_clouds, eng, sphere_body  # noqa: E402

R, yield_gpa = 0.5, 0.426
eng.start("cpu", 1)
se = eng.material_se(sigma_y_gpa=yield_gpa)
v, h = mach * eng.wave_speeds(se)[0], 1 / cells
Wx, Wy = round(3.25 * cells) / cells, round(1.75 * cells) / cells
mid = np.array([0.5 * Wx + shift * h, 0.5 * Wy + shift * h])
bodies = [sphere_body((mid[0] + s * (R + g * R), mid[1], R), R, cells, 0, (0, 0, -0.5 * v)) for s in (-1, 1)]
bed = bed_from_clouds(bodies, materials=(se,), friction=((0.5,),), box_um=(Wx, Wy, 1.2), cells_per_um=cells, lid_um=1.0)
sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule="local_gap", n_colours=(2,))
guide, um, rows, t = Guide(sim), bed.lx_um, [], time.time()
c0 = guide.centres()[0]
ones = [np.flatnonzero(bed.mbody == b) for b in (0, 1)]
while True:
    height = (sim.z_lid - bed.z_floor) * um
    c, mean = guide.centres()[0], guide.means()[0]
    m = sim.mx.to_numpy().astype(float) * um
    left, right = (m[k] for k in ones)
    rows.append([1.0 - height, (c[1, 0] - c[0, 0] - c0[1, 0] + c0[0, 0]) * um, right[:, 0].min() - left[:, 0].max(), c[0, 0] * um - left[:, 0].min(), right[:, 0].max() - c[1, 0] * um, 0.5 * (mean[1, 0] - mean[0, 0]) / v,
                 m[:, 2].max() - sim.z_lid * um, bed.z_floor * um - m[:, 2].min()])
    if height < 0.75:
        break
    sim.run(20, -v)
    fr = sim.frame()
rows = np.array(rows)
out.mkdir(parents=True, exist_ok=True)
np.savez_compressed(out / f"side_{cells}_{g:g}_{shift:g}_{mach:g}.npz", rows=rows, cells=cells, g=g, shift=shift, mach=mach)
at = np.flatnonzero(rows[:, 5] > 0.02)
print(cells, g, shift, mach, f"frames {len(rows)}", f"first touch at a flattening of {rows[at[0], 0]:.4f}, surface points {rows[at[0], 2] * cells:+.3f} cells apart" if len(at) else "no touch", f"end: middles {rows[-1, 1] * cells:.3f} cells farther apart, points {rows[-1, 2] * cells:+.3f} cells, half width {rows[-1, 3]:.4f} {rows[-1, 4]:.4f} um, points behind lid {rows[-1, 6] * cells:+.3f} and floor {rows[-1, 7] * cells:+.3f} cells · {time.time() - t:.0f} s", flush=True)
