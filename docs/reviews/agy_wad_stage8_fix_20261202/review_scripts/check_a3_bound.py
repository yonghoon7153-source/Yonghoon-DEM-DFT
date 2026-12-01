"""P1-S8-4 probe: is sigma_bulk+Holm network <= solid voxel continuum on (a) the old module self-test
synthetic beds, (b) realistic-overlap columns (delta = delta0 JKR zero-load) with lateral/vertical grid shifts.
Usage: python3 -I -B check_a3_bound.py <new_scripts_dir> <old_scripts_dir>
Imports the NEW A3 functions; borrows only the OLD self-test bed generator + pair reconstruction (geometry only).
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

new_dir = Path(sys.argv[1]).resolve()
old_dir = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(new_dir))
import carbon_peel_stage1_run as s1  # noqa: E402
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage8_postproc_A1_A3 as s8  # noqa: E402

# load old module under a different name just to reuse reconstruct_pairs_from_atoms (pure geometry)
spec = importlib.util.spec_from_file_location("s8_old", old_dir / "carbon_peel_stage8_postproc_A1_A3.py")
s8_old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s8_old)

ptbl = s2.build_pair_table_custom()

print("== (a) old self-test synthetic beds with NEW A3 ==")
rng = np.random.default_rng(42)
box = (0.0, 1.0, 0.0, 1.0, 0.0, 1.2)
for label, z_comp in [("Pouch_synth", 0.99), ("Mold_synth", 0.94)]:
    atoms_list = []
    aid = 1
    for y0 in (0.25, 0.75):
        for k in range(4):
            atoms_list.append([aid, 1, 0.12 + 0.24 * k, y0, 0.13 + (0.05 if label == "Pouch_synth" else 0.01) * (k % 2), 0.125])
            aid += 1
    for ix in range(6):
        for iy in range(6):
            for iz in range(5):
                x = (ix + 0.5) / 6.0 + rng.uniform(-0.005, 0.005)
                y = (iy + 0.5) / 6.0 + rng.uniform(-0.005, 0.005)
                z = 0.322 + iz * 0.138 * z_comp + rng.uniform(-0.002, 0.002)
                atoms_list.append([aid, 2, x % 1.0, y % 1.0, z, 0.070])
                aid += 1
    atoms = np.asarray(atoms_list, dtype=np.float64)
    pairs = s8_old.reconstruct_pairs_from_atoms(box, atoms, ptbl)
    for dx in (0.05, 0.035, 0.020):
        r = s8.compute_A3_pore_and_relative_conductance(box, atoms, pairs, ptbl, dx_um=dx)
        print(f"{label:12s} dx={dx:.3f} n_pairs={len(pairs):4d} voxel={r['sigma_solid_voxel_dimless']:.5f} "
              f"net={r['sigma_bulk_plus_holm_net_dimless']:.5f} ratio={r['net_over_voxel_ratio']}")

print("== (b) realistic-overlap columns (CNF-CB alternating, delta = delta0 of the pair) ==")
r1, r2 = 0.125, 0.070
Reff = r1 * r2 / (r1 + r2)
_, _, _, g, E = ptbl[(1, 2)]
a0 = (9.0 * math.pi * g * Reff ** 2 / E) ** (1.0 / 3.0)
d0 = a0 * a0 / (3.0 * Reff)
worst = None
for delta_fac in (1.0, 2.0, 4.0):
    delta = d0 * delta_fac
    for dx in (0.020, 0.035):
        for shift in np.linspace(0.0, 1.0, 6):
            atoms_list, pairs = [], []
            z = 0.2
            rr = [r1, r2] * 3
            tt = [1, 2] * 3
            x0 = 0.3 + shift * dx
            y0 = 0.3 + 0.37 * shift * dx
            for k in range(6):
                if k > 0:
                    z += rr[k - 1] + rr[k] - delta
                atoms_list.append([k + 1, tt[k], x0, y0, z, rr[k]])
                if k > 0:
                    pairs.append((k, k + 1, tt[k - 1], tt[k], rr[k - 1] + rr[k] - delta, 1.0))
            atoms = np.asarray(atoms_list, dtype=np.float64)
            boxc = (0.0, 0.6, 0.0, 0.6, 0.0, z + 0.3)
            res = s8.compute_A3_pore_and_relative_conductance(boxc, atoms, pairs, ptbl, dx_um=dx)
            rat = res["net_over_voxel_ratio"]
            print(f"delta={delta*1e3:6.3f}nm dx={dx:.3f} shift={shift:.2f} voxel={res['sigma_solid_voxel_dimless']:.6f} "
                  f"net={res['sigma_bulk_plus_holm_net_dimless']:.6f} ratio={rat}")
            if rat is not None and (worst is None or rat > worst[0]):
                worst = (rat, delta, dx, shift)
print("max ratio seen:", worst)
