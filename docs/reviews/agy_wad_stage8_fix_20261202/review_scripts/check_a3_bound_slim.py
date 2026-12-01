"""Slim, flushing version of the P1-S8-4 probe (bulk+Holm network vs solid voxel).
Usage: python3 -I -B check_a3_bound_slim.py <new_scripts_dir> <old_scripts_dir> <mode>
mode = synth | column
"""
import importlib.util
import math
import sys
import time
from pathlib import Path

import numpy as np

new_dir = Path(sys.argv[1]).resolve()
old_dir = Path(sys.argv[2]).resolve()
mode = sys.argv[3]
sys.path.insert(0, str(new_dir))
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage8_postproc_A1_A3 as s8  # noqa: E402

ptbl = s2.build_pair_table_custom()


def p(*a):
    print(*a, flush=True)


if mode == "synth":
    spec = importlib.util.spec_from_file_location("s8_old", old_dir / "carbon_peel_stage8_postproc_A1_A3.py")
    s8_old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s8_old)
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
        for dx in (0.05, 0.035):
            t0 = time.perf_counter()
            r = s8.compute_A3_pore_and_relative_conductance(box, atoms, pairs, ptbl, dx_um=dx)
            p(f"{label:12s} dx={dx:.3f} n_pairs={len(pairs):4d} voxel={r['sigma_solid_voxel_dimless']:.5f} "
              f"net={r['sigma_bulk_plus_holm_net_dimless']:.5f} ratio={r['net_over_voxel_ratio']} "
              f"grid={r['voxel_grid']} t={time.perf_counter()-t0:.1f}s")
else:
    r1, r2 = 0.125, 0.070
    Reff = r1 * r2 / (r1 + r2)
    _, _, _, g, E = ptbl[(1, 2)]
    a0 = (9.0 * math.pi * g * Reff ** 2 / E) ** (1.0 / 3.0)
    d0 = a0 * a0 / (3.0 * Reff)
    p(f"CNF-CB a0={a0*1e3:.3f}nm delta0={d0*1e3:.4f}nm")
    for delta_fac in (1.0, 4.0):
        delta = d0 * delta_fac
        for dx in (0.035, 0.020):
            for shift in (0.0, 0.33, 0.66):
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
                t0 = time.perf_counter()
                res = s8.compute_A3_pore_and_relative_conductance(boxc, atoms, pairs, ptbl, dx_um=dx)
                p(f"delta={delta*1e3:6.3f}nm dx={dx:.3f} shift={shift:.2f} voxel={res['sigma_solid_voxel_dimless']:.6f} "
                  f"net={res['sigma_bulk_plus_holm_net_dimless']:.6f} ratio={res['net_over_voxel_ratio']} "
                  f"grid={res['voxel_grid']} t={time.perf_counter()-t0:.1f}s")
