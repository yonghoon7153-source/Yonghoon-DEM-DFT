"""The bed of block 1 (seed 101, 4 AM of 2 um, 24 SE of 1 um) as plain arrays, for the drawing.  Scratch."""
import sys
import numpy as np
sys.path.insert(0, "<리포>/scripts")
import suyoung_3d_engine_v2 as eng
cells, seed, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
eng.start("cpu", 1)
b = eng.bed_from_packing(cells_per_d_se=cells, seed=seed, lx_um=4.0, ly_um=4.0, lz_um=5.5, d_am_um=2.0, n_am_target=4)
um = lambda a: (np.asarray(a, float) - np.array([0, 0, b.z_floor])) * b.lx_um
np.savez(out, x=um(b.x), body=b.body, mx=um(b.mx), mbody=b.mbody, marea=b.marea, body_material=b.body_material, body_pvol=b.body_pvol, radius_um=b.lx_um / b.body_curvature,
         nx=b.nx, ny=b.ny, nz=b.nz, k_floor=b.k_floor, z_floor=b.z_floor, z_lid0=b.z_lid0, lx_um=b.lx_um, ly_um=b.ly_um, fingerprint=b.fingerprint(materials=False), pack=b.info["pack_sha256"], porosity_start=b.info["porosity_start"],
         friction=b.friction, solid_volume=b.solid_volume(), area=b.area)
print(cells, seed, len(b.x), len(b.mx), b.info, "lid0 um", (b.z_lid0 - b.z_floor) * b.lx_um, "friction", b.friction.tolist())
for m in b.materials: print(m)
