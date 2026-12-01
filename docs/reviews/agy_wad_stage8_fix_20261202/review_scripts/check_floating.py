"""Floating-cluster probe for NEW A3 solvers (voxel Laplace + bulk/Holm network).
A straight open channel (known answer f = eps) plus one floating 2x2x2 pore island that touches
neither Dirichlet plane.  Expected: f unchanged (island carries no flux).
Usage: python3 -I -B check_floating.py <scripts_dir>
"""
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage8_postproc_A1_A3 as s8  # noqa: E402

warnings.simplefilter("always")

m = np.zeros((16, 16, 16), dtype=bool)
m[:, 4:8, 4:8] = True             # straight channel along z
eps0 = float(np.mean(m))
f0 = s8._solve_voxel_diffusion_axis(m, axis=0)
print(f"channel only : eps={eps0:.5f} f={f0:.5f} tau2={eps0/f0:.5f}")

m2 = m.copy()
m2[7:9, 11:13, 11:13] = True       # floating 2x2x2 island (not touching z=0/z=15, not touching channel)
eps2 = float(np.mean(m2))
with warnings.catch_warnings(record=True) as w:
    f2 = s8._solve_voxel_diffusion_axis(m2, axis=0)
print(f"+ floating 2x2x2 island: f={f2:.5f} (expected {f0:.5f}); tau2={eps2/f2 if f2>0 else float('inf'):.5f}; "
      f"warnings={[str(x.message)[:60] for x in w]}")

m3 = m.copy()
m3[7, 12, 12] = True               # floating single voxel (diag=0 path)
f3 = s8._solve_voxel_diffusion_axis(m3, axis=0)
print(f"+ floating single voxel: f={f3:.5f} (expected {f0:.5f})")

# network: 3-sphere column bottom->top plus one floating touching pair
ptbl = s2.build_pair_table_custom()
r = 0.10
dz = 1.92 * r
atoms = [[1, 3, 0.3, 0.3, 0.10, r], [2, 3, 0.3, 0.3, 0.10 + dz, r], [3, 3, 0.3, 0.3, 0.10 + 2 * dz, r]]
pairs = [(1, 2, 3, 3, dz, 1.0), (2, 3, 3, 3, dz, 1.0)]
A = np.array(atoms, dtype=float)
zlo = float(np.min(A[:, 4] - A[:, 5])) + 0.05
zhi = float(np.max(A[:, 4] + A[:, 5])) - 0.05
g0 = s8._solve_bulk_plus_holm_network_dimensionless(A, pairs, ptbl, zlo, zhi, 0.36)
print(f"network column only: sigma={g0:.6f}")
# add a floating touching pair at mid height, far in x (not bottom/top, not touching column)
atoms2 = atoms + [[4, 3, 0.05, 0.05, 0.10 + dz, 0.03], [5, 3, 0.05 + 0.058, 0.05, 0.10 + dz, 0.03]]
pairs2 = pairs + [(4, 5, 3, 3, 0.058, 1.0)]
A2 = np.array(atoms2, dtype=float)
with warnings.catch_warnings(record=True) as w:
    g2 = s8._solve_bulk_plus_holm_network_dimensionless(A2, pairs2, ptbl, zlo, zhi, 0.36)
print(f"network + floating pair: sigma={g2:.6f} (expected {g0:.6f}); warnings={[str(x.message)[:60] for x in w]}")
