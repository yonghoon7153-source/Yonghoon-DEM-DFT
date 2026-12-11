"""Read-only CPU initialization, clock and field-size check; run from the target checkout."""
import gc
import hashlib
import inspect
import json
import math
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path("scripts").resolve()))
import suyoung_3d_am_benchmark as b

seed_hashes = {101:"60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c",
               202:"99f8d3601eb82bd3646490025cf2d06a758e9712cca34eb153d7509fb842ce68",
               303:"55ca334789c3980137893007cb19023c52f81aba06ae608e0f86833172b0a6ad"}
pins = {"suyoung_3d_am_benchmark.py":"76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
        "suyoung_3d_stage4_dev.py":"3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
        "additives.py":"e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a"}
for name, sha in pins.items():
    assert hashlib.sha256((Path("scripts")/name).read_bytes()).hexdigest() == sha
out = {}
totals = {10:(10651795,14479360), 12:(18255475,25020672)}
for name, seed, c, mach, shift in (("G0",101,10,.0025,0.),("G1",101,12,.0025,0.),
        ("G2",202,10,.0025,0.),("G3",202,12,.0025,0.),("G4",101,10,.00125,0.),
        ("G5",101,10,.0025,.125),("G6",303,10,.0025,0.)):
    xy=(shift,shift,0.)
    state = b.prepare_shifted_3way_initial_state(am_model="full_mpm",cells_per_d_se=c,
                seed=seed,dens_gen="lab20261014",grid_origin_shift_dx=xy)
    clk = b.compute_3way_physical_clock_schedule(am_model="full_mpm",lx_um=20.,d_se_um=1.,
                cells_per_d_se=c,e_se_gpa=22.06,nu_se=.36,e_am_gpa=140.,nu_am=.25,
                platen_mach=mach,hold_steps=400,max_unload_steps=16000,dens_gen="lab20261014")
    grid=[state[k] for k in ["nx","ny","nz"]]
    b.validate_bc_modes("k_floor","linear",xy,cells_per_d_se=c,lx_um=20)
    floor=b.resolve_k_floor(state["z_floor_base_cells"],xy[2])
    assert floor*state["dx"] == state["z_floor_box"]
    assert floor == {10:5,12:6}[c] and math.isclose(state["z_floor_box"],.025,rel_tol=1e-15)
    assert state["pack"]["pack_sha256"]==seed_hashes[seed]
    assert (state["n_pts_se"],state["n_pts_am"])==totals[c]
    n=state["n_pts"];nf=state["n_fields"]; ng=math.prod(grid)
    vram=b.s3d.estimate_vram_bytes(*grid,n,n_fields=nf,fp_bytes=4,has_grad=True)
    field_bytes=104*n + 28*ng*nf
    assert round(field_bytes/1e9,3) == vram["total_est_gb"]
    assert max(n*9,3*nf*ng) < 2**31
    out[name]=dict(seed=seed,cells=c,shift=list(xy),grid=grid,per_field_grid_nodes=ng,
       n_points=n,n_am_points=state["n_pts_am"],n_se_points=state["n_pts_se"],
       k_am=state["k_am"],k_se=state["k_se"],n_am=state["n_am"],n_se=state["n_se"],pack_sha256=state["pack"]["pack_sha256"],
       k_floor=floor,z_floor_box=state["z_floor_box"],dx_um=state["dx_um"],vram=vram,
       field_bytes=field_bytes,field_gib=field_bytes/2**30,pct_of_24_gib=100*field_bytes/(24*2**30),
       max_scalar_elements_single_dense_field=max(n*9,3*nf*ng),max_bytes_single_field=max(n*9,3*nf*ng)*4,
       dt=clk["dt"],target_hold=clk["hold_time_phys_target"],eff_hold_steps=clk["hold_steps_eff"],
       eff_hold_time=clk["hold_steps_eff"]*clk["dt"],max_unload_steps_eff=clk["max_unload_steps_eff"],
       r_gb=[b.compute_dimensionless_rgb(3e-6,s,state["dx_um"]) for s in (.3,1.)])
    del state
    gc.collect()
receipt=json.loads(Path("docs/data/suyoung_3d_wave1f_20261211/return_402802/out/w1f_m3_mu25_v0025_10c_s101.json").read_bytes())
fv_limit=inspect.signature(b._solve_tau2_fv_numpy).parameters["maxiter"].default
assert fv_limit==5000
print(json.dumps(dict(arms=out,frozen_fv_default_maxiter=fv_limit, frozen_gpu_default_cap=inspect.signature(b.run_am_3way_benchmark).parameters["gpu_mem_gb"].default,
    g0_steps_load=receipt["steps_load"],g0_iters=receipt["voxel_load"].get("fv_iters"), g0_grid=receipt["grid"],
    percolation_and_cg_at_12c="not_observed", init_only=True,gpu_runs=0),indent=2,ensure_ascii=True))
