"""Local CPU initial arrays and clock only. No integration or device initialization."""
import gc
import inspect
import json
import math
import sys

sys.path.insert(0, "scripts")
import suyoung_3d_am_benchmark as bm
import suyoung_3d_wave1g as g

for n, seed in ((12, 202), (14, 101), (14, 202)):
    c = dict(g.WAVE1G_COMMON_SPEC, seed=seed, cells_per_d_se=n, platen_mach=.0025,
             grid_origin_shift_dx=(0., 0., 0.))

    def call(fn):
        return fn(**{k: v for k, v in c.items() if k in inspect.signature(fn).parameters})

    a = call(bm.prepare_shifted_3way_initial_state)
    clk = call(bm.compute_3way_physical_clock_schedule)
    r = {k: a[k] for k in "nx ny nz dx dx_um n_pts n_pts_se n_pts_am n_fields z_floor_box z_floor_base_cells h_bed_init_um".split()}
    grid = a["nx"], a["ny"], a["nz"]
    nodes = math.prod(grid)
    low = 104*a["n_pts"] + 336*nodes
    x, m = {12:(480,254), 14:(560,300)}[n]
    ram = (8*x*x*(14*m+10*(m-1))+56*a["n_pts"])/2**30
    r.update(cells=n, seed=seed, nodes=nodes, pack=a["pack"]["pack_sha256"],
             k_floor=bm.resolve_k_floor(a["z_floor_base_cells"], 0), clock=clk,
             hold=clk["dt"]*clk["hold_steps_eff"], stabilization=clk["dt"]*clk["detach_extra_steps_target"],
             vram_bytes=low, vram_GiB=low/2**30, ram_floor_GiB=ram, ram_guard_GiB=math.ceil(2.5*ram/8)*8,
             producer_estimate=bm.s3d.estimate_vram_bytes(*grid, a["n_pts"], n_fields=12, fp_bytes=4, has_grad=True))
    print(json.dumps(r, sort_keys=True, default=float), flush=True)
    del a
    gc.collect()
