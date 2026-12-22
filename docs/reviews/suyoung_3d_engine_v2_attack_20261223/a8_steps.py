#!/usr/bin/env python3
"""Attack 8: is the default --max-load-steps 160000 of the command line enough for the planned runs?  No MPM: the engine's own clock and LidSchedule, driven with a pressure of zero.

Registered bed (20 x 20 x 18 um, 16 AM + 2555 SE), --mach 0.0025 as in notes section 9; the lid starts half a cell above the highest grain (old program, z_lid_init).
  where the lid is when 160,000 loading steps are used up;   steps to a lid height of 10.7, 10.0, 9.2 um at full lid speed.  From 0.75 of the target on the lid goes at a quarter of
  that speed, so the true numbers are larger.
"""
import json
import math

import numpy as np

from lab import eng, write

old, res = eng.old, {}
for seed in (101, 202):
    pack = old.generate_composite_3d_packing(seed=seed, dens_gen="lab20261014")
    top = max((pack["am_centers_um"][:, 2] + pack["am_radii_um"]).max(), (pack["se_centers_um"][:, 2] + pack["se_radii_um"]).max())
    solid = 4 / 3 * math.pi * float((pack["am_radii_um"] ** 3).sum() + (pack["se_radii_um"] ** 3).sum())
    for cells in (8, 12, 14):
        clk = old.compute_3way_physical_clock_schedule(am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=cells, e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=0.0025, dens_gen="lab20261014")
        start, per_step = top + 0.5 / cells, clk["v_wall"] * clk["dt"] * 20.0
        sch = eng.LidSchedule(target_gpa=0.30, v_wall=clk["v_wall"], dt=clk["dt"], z_lid0=(start + 0.5) / 20.0, z_floor=0.5 / 20.0, dx=1.0 / (20 * cells), solid_volume=solid / 20.0 ** 3, box_area=1.0, hold_steps=clk["hold_steps_eff"], max_load_steps=160000,
                              max_unload_steps=clk["max_unload_steps_eff"], detach_confirm_steps=clk["detach_confirm_steps_target"], detach_rest_steps=clk["detach_extra_steps_target"], stop_after="hold")
        z = (start + 0.5) / 20.0
        while not sch.done:
            n, v = sch.plan()
            for _ in range(n):
                z = sch.move(z, v)
            sch.update(z, 0.0, 0.0)
        h = (z - 0.5 / 20.0) * 20.0
        res[f"s{seed} {cells} cells"] = dict(lid_start_um=round(float(start), 3), lid_height_after_160000_steps_um=round(h, 3), porosity_there=round(1 - solid / 400.0 / h, 3), steps_to_height={str(q): int(math.ceil((start - q) / per_step)) for q in (10.7, 10.0, 9.2)},
                                             hold_steps=clk["hold_steps_eff"], reached_target=sch.report()["reached_target"], done=sch.done)
        print(f"s{seed}", cells, json.dumps(res[f"s{seed} {cells} cells"]))
write("a8_steps", dict(default_max_load_steps=160000, mach=0.0025, results=res))
