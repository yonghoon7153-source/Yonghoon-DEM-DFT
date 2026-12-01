"""T4 robustness: known spherical pore, vary sub-voxel center offset and grid n; report 2*max(EDT) error.
Usage: python3 -I -B check_t4_robust.py <new_scripts_dir>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import carbon_peel_stage8_postproc_A1_A3 as s8  # noqa: E402

R = 0.25
worst = (0.0, None)
rows = []
for n in (20, 30, 40, 50, 80):
    dx = 1.0 / n
    g = (np.arange(n) + 0.5) * dx
    zz, xx, yy = np.meshgrid(g, g, g, indexing="ij")
    for off in (0.0, 0.25, 0.5):
        c = 0.5 + off * dx
        pore = ((zz - c) ** 2 + (xx - c) ** 2 + (yy - c) ** 2) <= R * R
        d = s8.compute_pore_diameter_stats(pore, dx, dx, dx)["inscribed_max_diameter_nm"]
        err = (d - 500.0) / 500.0
        rows.append((n, dx * 1e3, off, d, err))
        if abs(err) > abs(worst[0]):
            worst = (err, (n, off))
for r in rows:
    print(f"n={r[0]:3d} dx={r[1]:6.1f}nm off={r[2]:.2f}  D_max={r[3]:7.1f}nm  err={100*r[4]:+6.2f}%")
print("worst:", worst)
