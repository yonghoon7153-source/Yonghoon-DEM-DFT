#!/usr/bin/env python3
"""Attack 8 / 9: the locked program against the engine with the old rule on another small bed than the author's, and past the end of loading.

Bed: 3 x 3 x 4.5 um, 4 AM of 1.5 um, SE 1 um, 4 cells, seed 102 (the author compared 2.5 x 2.5 x 3 um, seed 101, loading steps 1 - 1000 only).  Target 0.15 GPa,
Mach 0.04, hold 200 (reference steps), walls and lid program as registered (floor k_floor, lid linear, two-stage servo).  One CPU thread.
  old        run_am_3way_benchmark, unchanged; its default damp_unload = 0.05 slows every grid speed by 1 / (1 + c) in each step of hold and opening
  new        run_bed with contact_rule 'legacy_pairwise', as the engine's own lid program does it (damping 0 is the only setting for all phases)
  new+damp   the same loop, damping c switched on from the end of loading as in the old program
Reported: load curve difference, pressure at the end of the hold, detach step, height of the bed (99.5 % of the points, old definition) and springback.
"""
import json
import math
import sys

import numpy as np

from lab import OUT, eng, write

BED = dict(lx_um=3.0, ly_um=3.0, lz_um=4.5, d_am_um=1.5, n_am_target=4, seed=102, cells_per_d_se=4)
TARGET, MACH, HOLD = 0.15, 0.04, 200


def old_run(path):
    import taichi as ti
    init = ti.init
    ti.init = lambda **k: init(cpu_max_num_threads=1, **k)
    r = eng.old.run_am_3way_benchmark("ref", am_model="full_mpm", arch="cpu", mu_am_se=0.25, platen_mach=MACH, target_gpa=TARGET, hold_steps=HOLD, trace_every_frames=1, dens_gen="lab20261014",
                                      floor_bc="k_floor", lid_bc="linear", lid_control="two_stage_servo", **BED)
    json.dump(r, open(path, "w"), default=float)


def bed_height(sim):
    z = sim.points()
    am = sim.bed.body < sim.bed.info["n_am"]
    return max(np.percentile(z[am, 2], 99.5), np.percentile(z[~am, 2], 99.5))


def new_run(damped):
    eng.start("cpu", 1)
    bed = eng.bed_from_packing(old_colours=True, mu_am_se=0.25, **BED)
    sim = eng.Engine(bed, contact_rule="legacy_pairwise")
    clk = eng.clock(bed, platen_mach=MACH, hold_steps=HOLD)
    sch = eng.LidSchedule(target_gpa=TARGET, v_wall=clk["v_wall"], dt=sim.dt, z_lid0=bed.z_lid0, z_floor=bed.z_floor, dx=bed.dx, solid_volume=bed.solid_volume(), box_area=bed.area, hold_steps=clk["hold_steps_eff"],
                          max_load_steps=160000, max_unload_steps=clk["max_unload_steps_eff"], detach_confirm_steps=clk["detach_confirm_steps_target"], detach_rest_steps=clk["detach_extra_steps_target"], stop_after="unload")
    c = eng.s3d.compute_rayleigh_damp_coeff(0.05, clk["cfl_se"]["c_p"], max(bed.z_lid0 - bed.z_floor, bed.dx), sim.dt)
    sim.run(1, 0.0)                                  # the old program's warm-up step
    sim.frame()
    rows, h_load = [], None
    while not sch.done:
        n, v = sch.plan()
        phase = sch.phase
        sim.damping = c if damped and phase != "load" else 0.0
        sim.run(n, v, sch.move)
        fr = sim.frame()
        sch.update(sim.z_lid, fr["p_lid_gpa"], fr["p_lid_max_gpa"])
        rows.append((dict(load=0, hold=1, unload=2)[phase], sim.steps - 1, fr["lid_height_um"], fr["p_lid_gpa"], fr["p_floor_gpa"], fr["e_kinetic"] / max(fr["w_lid"], 1e-30)))
        if phase == "hold" and sch.phase == "unload":
            h_load = bed_height(sim)
    h = bed_height(sim)
    return np.array(rows), dict(p_lid_hold_end=rows[[i for i, r in enumerate(rows) if r[0] == 1][-1]][3], bed_height_hold_end=h_load, bed_height_end=h, springback_pct=100 * (h / h_load - 1), **sch.report(), damping_per_step=c if damped else 0.0)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--old":
        return old_run(sys.argv[2])
    import subprocess
    p = OUT / "a9_old_receipt.json"
    subprocess.run([sys.executable, "-W", "ignore", __file__, "--old", str(p)], check=True, stdout=subprocess.DEVNULL)
    o = json.loads(p.read_text())
    tr = {(t["phase"].split("_")[0], t["step"]): t for t in o["trace"]}
    ref = dict(p_lid_hold_end=o["p_top_hold_end_gpa"], bed_height_hold_end=o["z_bed_load_um"], bed_height_end=o["z_bed_unload_um"], springback_pct=o["springback_pct"], steps_load=o["steps_load"], steps_hold=o["steps_hold"],
               steps_unload=o["steps_unload"], detach_step=o["detach_step"], detached=o["detached"], recontacts=o["recontact_event_count"], solid_fraction_undeformed=o["phi_at_target"], solid_fraction_registered_definition=o["phi_deformed_j_load"])
    res = dict(old=ref)
    for damped in (False, True):
        r, s = new_run(damped)
        name = "new_with_old_damping" if damped else "new"
        load = [(abs(q[3] - tr[("load", int(q[1]))]["p_top_gpa"])) for q in r if q[0] == 0 and ("load", int(q[1])) in tr]
        s["largest_lid_pressure_difference_while_loading_gpa"] = float(max(load))
        res[name] = s
        np.savetxt(OUT / f"a9_{name}.csv", r, delimiter=",", fmt="%.6g", header="phase,step,lid_um,p_lid,p_floor,kinetic_over_lid_work", comments="")
        print(name, json.dumps(s, default=float), flush=True)
    print("old", json.dumps(ref), flush=True)
    write("a9_old_hold", dict(bed=BED, target_gpa=TARGET, mach=MACH, results=res))
    o["trace"] = None
    p.unlink()


if __name__ == "__main__":
    main()
