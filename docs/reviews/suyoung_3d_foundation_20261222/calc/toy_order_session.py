"""My own reproduction (not the helper's code path) of the toy comparison: the locked program's text, once as it is, once with the two
loops over the field pairs running backwards; one CPU thread, so the only difference is the order in which pairs are solved.
usage: toy_order.py <repo> <fwd|back> <target_gpa> <out.json>"""
import json, os, sys, time, types, hashlib
repo, mode, target, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
sys.dont_write_bytecode = True; sys.path.insert(0, repo + "/scripts")
import taichi as ti
_i = ti.init
ti.init = lambda **k: _i(**dict(k, cpu_max_num_threads=1))
p = repo + "/scripts/suyoung_3d_am_benchmark.py"; text = open(p, encoding="utf-8").read()
assert hashlib.sha256(text.encode()).hexdigest().startswith("76d0cf3a")
if mode == "back":
    a = "                for a in ti.static(range(n_fields)):\n                    ma = grid_m[a, i, j, k]"
    b = "                        for b in ti.static(range(a + 1, n_fields)):"
    assert text.count(a) == 1 and text.count(b) == 1
    text = text.replace(a, a.replace("range(n_fields)", "range(n_fields - 1, -1, -1)")).replace(b, b.replace("range(a + 1, n_fields)", "range(n_fields - 1, a, -1)"))
tmp = out + ".prog.py"; open(tmp, "w", encoding="utf-8").write(text)
import importlib.util
spec = importlib.util.spec_from_file_location("prog", tmp); m = importlib.util.module_from_spec(spec); sys.modules["prog"] = m; spec.loader.exec_module(m)
t = time.time()
r = m.run_am_3way_benchmark("toy", am_model="full_mpm", lx_um=2.5, ly_um=2.5, lz_um=3.0, d_am_um=1.2, n_am_target=4, seed=101, dens_gen="lab20261014",
    mu_am_se=0.25, platen_mach=0.015, arch="cpu", target_gpa=target, cells_per_d_se=4, max_load_steps=6000, hold_steps=30, max_unload_steps=60,
    trace_every_frames=5, floor_bc="k_floor", lid_bc="linear", lid_control="two_stage_servo", grid_origin_shift_dx=[0.0, 0.0, 0.0])
q = {k: r.get(k) for k in ("status", "reached_target", "steps_load", "f_am_top_at_target", "f_am_top_hold_end", "f_am_bot_at_target", "phi_deformed_j_load", "p_top_hold_end_gpa")}
q["mode"], q["target"], q["wall"] = mode, target, round(time.time() - t, 1); json.dump(q, open(out, "w")); print(json.dumps(q))
