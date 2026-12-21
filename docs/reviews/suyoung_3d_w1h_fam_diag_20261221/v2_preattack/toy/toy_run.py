"""Toy box through the LOCKED producer (CPU) - synthetic only, not a Wave 1H configuration.
usage: toy_run.py cells sz seed mach out_prefix [max_load_steps]"""
import sys, os, json, time
S = "<scratch>"
sys.path.insert(0, S + "/wt_fd2attack/scripts")
import suyoung_3d_am_benchmark as b
cells, sz, seed, mach, out = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
mls = int(sys.argv[6]) if len(sys.argv) > 6 else 200000
geo = json.loads(os.environ.get("TOY_GEO", '{"lx":5.0,"lz":9.0,"dam":4.0,"nam":2}'))
t = time.time()
kfloor = (sz == int(sz))
r = b.run_am_3way_benchmark(
    name="toy", am_model="full_mpm", lx_um=geo["lx"], ly_um=geo["lx"], lz_um=geo["lz"], d_am_um=geo["dam"], d_se_um=1.0,
    am_wt_frac=0.80, n_am_target=geo["nam"], cells_per_d_se=cells, target_gpa=0.30, platen_mach=mach,
    mu_se_se=0.0, mu_am_se=0.25, mu_am_am=0.25, damp_load_dev=0.0, damp_unload=0.05,
    max_load_steps=mls, hold_steps=400, max_unload_steps=20, trace_every_frames=1,
    save_state_path=out + ".npz", grid_origin_shift_dx=[0.0, 0.0, sz], seed=seed, arch="cpu", dens_gen="lab20261014",
    floor_bc=("k_floor" if kfloor else "legacy"), lid_bc="linear", lid_control="two_stage_servo",
    lid_slow_trigger_frac=0.75, lid_slow_factor=0.25, lid_servo_kp=0.5)
json.dump(r, open(out + ".json", "w"))
print("done", cells, sz, seed, mach, "sec", round(time.time() - t), "steps", r["steps_load"], r["steps_hold"], "npts", r["n_points_se"], r["n_points_am"],
      "f_end", r["f_am_top_hold_end"], "p_end", r["p_top_hold_end_gpa"])
