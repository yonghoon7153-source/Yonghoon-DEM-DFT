"""Single-contact behavioral check of NEW A1 (area + JKR works) at delta = delta0 (zero-load JKR overlap).
Usage: python3 -I -B check_a1_single.py <scripts_dir>
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage8_postproc_A1_A3 as s8  # noqa: E402

ptbl = s2.build_pair_table_custom()
A = 4.0
for t2, W in ((2, 0.332), (3, 0.493)):
    r1, r2 = 0.125, {2: 0.070, 3: 0.030}[t2]
    R = r1 * r2 / (r1 + r2)
    _, _, _, g, E = ptbl[(1, t2)]
    a0 = (9.0 * math.pi * g * R ** 2 / E) ** (1.0 / 3.0)
    d0 = a0 * a0 / (3.0 * R)
    atoms = np.array([[1, 1, 1.0, 1.0, 0.5, r1], [2, t2, 1.0, 1.0, 0.5 + r1 + r2 - d0, r2]], dtype=float)
    pairs = [(1, 2, 1, t2, r1 + r2 - d0, 1.0)]
    rec = {"G_dem_J_m2": 0.01, "G_dem_grip_J_m2": 0.012, "break_location": "mixed"}
    out = s8.compute_A1_energy_decomposition(rec, atoms, pairs, ptbl, A, W_cc=0.332, W_agc=0.493)
    exp_area = math.pi * a0 * a0 / A
    exp_fl = 0.441260 * W * math.pi * (a0 * 1e-6) ** 2 / (A * 1e-12) * 1e3
    exp_fg = 0.636680 * W * math.pi * (a0 * 1e-6) ** 2 / (A * 1e-12) * 1e3
    print(f"pair 1-{t2}: A_real/A_nom={out['A_real_over_A_nom_inter']:.5e} (exp {exp_area:.5e})  "
          f"G_jkr_fl={out['G_jkr_force_ctrl_inter_mJm2']:.5f} (exp {exp_fl:.5f})  "
          f"G_jkr_fg={out['G_jkr_fixed_grip_inter_mJm2']:.5f} (exp {exp_fg:.5f})  "
          f"ref_used={out['ref_zone_used']}  residual={out['G_unattributed_residual_mJm2']}  "
          f"(= G_dem - G_jkr_fg: {10.0 - out['G_jkr_fixed_grip_ref_mJm2']:.4f})")
