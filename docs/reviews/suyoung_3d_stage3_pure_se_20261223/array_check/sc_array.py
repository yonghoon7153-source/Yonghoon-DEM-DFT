"""Pilot (DEVELOPMENT_DATA_ONLY): touching SE spheres on a cubic lattice (2 x 2 x 2, periodic sides) pressed flat by the lid.  By symmetry every sphere is
one sphere in a square die: the answer has no packing in it, only the grid.  Pressure against solid fraction for several grids."""
import sys, json, math
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
import suyoung_3d_engine_v2 as eng
cells, mach, sy = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
eng.start("cpu", threads=1)
c = [(0.5 + i, 0.5 + j, 0.5 + k) for k in range(2) for j in range(2) for i in range(2)]
bed = eng.bed_from_bodies([eng.Sphere(q, 0.5, 0) for q in c], materials=(eng.material_se(sigma_y_gpa=sy),), friction=[[0.0]], box_um=(2, 2, 3), cells_per_um=cells, lid_um=2.0)
bed.info.update(d_se_um=1.0, n_se=8, n_am=0, cells_per_d_se=cells)
name = f"sc_{cells}c_m{mach:g}_y{sy:g}"
r = eng.run_bed(bed, Path(sys.argv[4] if len(sys.argv) > 4 else ".") / name, name=name, target_gpa=1.2, platen_mach=mach, stop_after="load", engine_options=dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap"))
f = r["frames"]
D = np.array([1 - q["porosity"] for q in f]); p = np.array([(q["p_lid_gpa"] + q["p_floor_gpa"]) / 2 for q in f])
print(name, r["parts"][-1]["status"], "steps", f[-1]["steps"])
for a in (0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.88, 0.90, 0.92, 0.94):
    m = np.abs(D - a) < 0.006
    if m.any(): print(f"  D {a:.2f}  pressure / yield stress {p[m].mean() / sy:.3f}   (lid {1e3 * np.mean([f[i]['p_lid_gpa'] for i in np.flatnonzero(m)]):.0f}, floor {1e3 * np.mean([f[i]['p_floor_gpa'] for i in np.flatnonzero(m)]):.0f} MPa)")
