"""Pilot (DEVELOPMENT_DATA_ONLY): one layer of touching SE balls (2 x 2, periodic sides) between floor and lid.  Without friction floor and lid are planes of symmetry, so this is the
cubic array of any number of layers, but no layer can slide on another (two layers did: sc_array.py).  usage: one_layer.py CELLS MACH YIELD"""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
import suyoung_3d_engine_v2 as eng
cells, mach, sy = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
eng.start("cpu", threads=1)
bed = eng.bed_from_bodies([eng.Sphere((0.5 + i, 0.5 + j, 0.5), 0.5, 0) for j in range(2) for i in range(2)], materials=(eng.material_se(sigma_y_gpa=sy),), friction=[[0.0]], box_um=(2, 2, 2), cells_per_um=cells, lid_um=1.0)
bed.info.update(d_se_um=1.0, n_se=4, n_am=0, cells_per_d_se=cells)
name = f"one_{cells}c_m{mach:g}_y{sy:g}"
r = eng.run_bed(bed, Path(sys.argv[4] if len(sys.argv) > 4 else ".") / name, name=name, target_gpa=0.6, platen_mach=mach, stop_after="load", state_every_steps=1000000, engine_options=dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap"))
f = r["frames"]; D = np.array([1 - q["porosity"] for q in f]); p = np.array([(q["p_lid_gpa"] + q["p_floor_gpa"]) / 2 for q in f]) / sy
print(name, r["parts"][-1]["status"], "steps", f[-1]["steps"], "last solid %.3f" % D[-1])
