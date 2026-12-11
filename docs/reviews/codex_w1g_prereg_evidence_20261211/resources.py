"""Run from the isolated checkout. A 12x10x8 toy call inventories live arrays; no FV or GPU run."""
import ast
import hashlib
import inspect
import json
import math
from pathlib import Path
from unittest.mock import patch
import numpy as np

base = Path("docs/data/suyoung_3d_wave1f_20261211")
out = base/"return_402802/out"
def read(p):
    return json.loads(p.read_bytes())
runner = read(out/"wave1f_run_status.json")["arms"]
sizes = read(base/"npz_external_manifest.json")["files"]
names = ["6c_s101","8c_s101","10c_s101","8c_s202","8c_s303","8c_shxy","8c_half_s101"]
measure = {}
for suffix in names:
    prefix = "w1f_m3_mu25_v0025_"
    arm = prefix+suffix if "half" not in suffix else "w1f_m3_mu25_v00125_8c_s101"
    r = read(out/(arm+".json"))
    measure[suffix] = dict(seconds=runner[arm]["wall_s"],steps=r["steps_load"],nz=r["voxel_load"]["vox_grid"][2],
        compressed_bytes=sizes[arm+".npz"]["bytes"],load_iters=r["voxel_load"]["fv_iters"],
        unload_iters=r["voxel_unload"]["fv_iters"],initial_height_um=r["h_bed_init_um"],points=r["n_points_total"])
def m(arm,key):
    return measure[arm][key]
def exponent(key,first,second):
    return math.log(m(f"{second}c_s101",key)/m(f"{first}c_s101",key))/math.log(second/first)
g1_h = m("10c_s101","seconds")*(12/10)**exponent("seconds",8,10)/3600
g0_h = m("10c_s101","seconds")/3600
g0_s = m("10c_s101","steps")
g1_s = g0_s*(12/10)**exponent("steps",8,10)
actual = {}
for label,arm,hours,steps,cells,nzbase in [
    ("G1","8c_s101",g1_h,g1_s,12,"10c_s101"),
    ("G2","8c_s202",g0_h,g0_s,10,"8c_s202"),
    ("G3","8c_s202",g1_h,g1_s,12,"8c_s202"),
    ("G4","8c_half_s101",g0_h,g0_s,10,"8c_half_s101"),
    ("G5","8c_shxy",g0_h,g0_s,10,"8c_shxy"),
    ("G6","8c_s303",g0_h,g0_s,10,"8c_s303")]:
    estimated_steps = steps*m(arm,"steps")/m("8c_s101","steps")
    estimated_hours = hours*m(arm,"seconds")/m("8c_s101","seconds")
    actual[label] = dict(hours=estimated_hours,steps=estimated_steps,
         headroom=600000/estimated_steps,
         nz_forecast=round(m(nzbase,"nz")*cells/int(nzbase.split("c")[0])),
         bytes_by_point_ratio=m("10c_s101","compressed_bytes")*(43276147 if cells==12 else 25131155)/25131155)
stages = {}
for stage,arms in [("stage1",["G1","G2","G3"]),("stage2",["G4","G5","G6"])]:
    stages[stage] = dict(arm_hours=sum(actual[n]["hours"] for n in arms),npz_bytes=sum(actual[n]["bytes_by_point_ratio"] for n in arms))
lane1 = [actual["G1"]["hours"]+actual["G2"]["hours"],actual["G3"]["hours"]]
old_max_gpu_measure = {a:m(a,"unload_iters") for a in ("10c_s101","8c_half_s101")}
# Inspect the actual frozen Co-Area function while keeping the grid tiny.
script = Path("scripts/suyoung_3d_am_benchmark.py")
source = script.read_bytes()
assert hashlib.sha256(source).hexdigest()=="76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de"
node = next(v for v in ast.parse(source).body if isinstance(v,ast.FunctionDef) and v.name=="_compute_coarea_contact_metrics")
api={"np":np}
exec(compile(ast.Module(body=[node],type_ignores=[]),script.name,"exec"),api)
original_sum=np.sum
snapshots=[]
shape=(12,10,8)
def capture(arg,*args,**kwargs):
    ctx=inspect.currentframe().f_back
    if ctx.f_code.co_name==node.name:
        resident={id(v):v for v in ctx.f_locals.values() if isinstance(v,np.ndarray)}
        resident[id(arg)]=arg
        counts=[sum(v.shape==s and v.dtype==np.float64 for v in resident.values()) for s in (shape,shape[:2]+(shape[2]-1,))]
        snapshots.append(dict(line=ctx.f_lineno,full=counts[0],one_z_short=counts[1]))
    return original_sum(arg,*args,**kwargs)
x=np.linspace(0,1,num=math.prod(shape)).reshape(shape)
with patch.object(np,"sum",capture):
    api[node.name](x.copy(),np.flip(x).copy(),0.1)
at_peak=max(snapshots,key=lambda r:r["full"]+r["one_z_short"])
assert at_peak["full"]==14 and at_peak["one_z_short"]>=10,at_peak
def coarea(nz):
    return 480**2*8*(at_peak["full"]*2*nz+at_peak["one_z_short"]*(2*nz-1))
Nse,Nam=18255475,25020672
N=Nse+Nam
load_nz=127
seed_nz=round(m("10c_s101","initial_height_um")*12)
n_load=240*240*load_nz
n_seed=240*240*seed_nz
# Layers are distinct. The following are lower bounds at one call site, not estimated operating-system RSS.
# 1F caller: original and shifted float64 clouds plus 64-bit SE/AM IDs.
load_lb = coarea(load_nz)+2*24*N+8*N
# End-state arrays (1F 1778-83,1844); initial-state fields (benchmark 3540-82);
# f64 initial arrays (1F 1813-16,1862); caller arrays (benchmark 1318-1401).
layer2_live=dict(end_arrays=12*n_load+28*Nam+8*Nse,
    initial_arrays=20*Nse+4*Nam+24*N,
    initial_promoted_and_argument=12*Nse+24*Nam,
    voxel_caller=32*Nse+13*N+44*n_seed)
r=dict(input_receipts=measure,exponents_time={"6to8":exponent("seconds",6,8),"8to10":exponent("seconds",8,10)},
    prediction_model="scale s101 time and steps independently by the 8c-to-10c log slope, then multiply by the measured 8c condition ratio; rounded nz geometry projection only",
    projected_arms=actual,stages=stages,stage1_two_lanes_h=lane1,
    stage1_three_lane_h=max(actual[n]["hours"] for n in ("G1","G2","G3")),
    stage1_registered_range_upper_hours_two_lanes=25.5,stage1_registered_range_upper_hours_three_lanes=20.5,
    prior_slurm_memory_request_is_peak_RSS=False,prior_elapsed_h=57327/3600,
    old_unload_iters=old_max_gpu_measure,fv_limit=5000,unload_12c_linear_illustration=1.2*old_max_gpu_measure["10c_s101"],
    backend="matrix-free NumPy Jacobi-CG storing full-grid vectors",tiny_coarea_observation=at_peak,
    coarea_bytes_load=coarea(load_nz),bound_offset_bytes=load_lb,
    seed_nz_illustrative=seed_nz,layer2_coarea_bytes=coarea(seed_nz),layer2_live_bytes=layer2_live,
    layer2_estimated_floor_bytes=coarea(seed_nz)+sum(layer2_live.values()),raw_12c_peak_RSS_measured=False,
    gpu_8p991GB_fraction_of_24GiB=8.991e9/(24*2**30),
    archive_excludes_reused_g0_bytes=520283381,
    cpu_passes_stage1_offset_plus_C1R_all4=4*(16+1),cpu_passes_stage1_offset_plus_C1R_if_reusing16_for_G0=3*17+1)
print(json.dumps(r,indent=2,sort_keys=True))
