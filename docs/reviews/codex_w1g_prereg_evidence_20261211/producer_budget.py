"""CPU-only mocked memory census and direct shape bounds; from the isolated checkout."""
import ast
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0,str(Path("scripts").resolve()))
import suyoung_3d_am_benchmark as b

source=Path("scripts/suyoung_3d_am_benchmark.py").read_text(encoding="utf8")
tree=ast.parse(source)
run=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="run_am_3way_benchmark")
name_reads=[n.lineno for n in ast.walk(run) if isinstance(n,ast.Name) and n.id=="max_load_steps"]
bound_uses=sorted((n.lineno,type(n.ctx).__name__) for n in ast.walk(run) if isinstance(n,ast.Name) and n.id=="max_load_frames")
assert name_reads==[4819] and bound_uses==[(4819,"Store"),(4846,"Load")]
run_dir=Path("docs/data/suyoung_3d_wave1f_20261211/return_402802/out")
job=json.loads((run_dir/"wave1f_run_status.json").read_bytes()); arm="w1f_m3_mu25_v0025_10c_s101"
q=json.loads((run_dir/(arm+".json")).read_bytes())
assert q["steps_load"]==204560 and q["voxel_load"]["fv_iters"]==1164
assert job["arms"][arm]["gpu_dev"]=="1"
with patch("subprocess.check_output", return_value="24576, 2048, 22528\n24576, 18432, 6144\n"):
    sampled=b.s3d.query_gpu_mem_mb()
cap=min(18,round(min(sampled["total_mb"]*.85,sampled["free_mb"]*.90)/1024,1))
assert sampled["free_mb"]==22528 and cap==18
n12=43276147;ngrid=12*240*240*232
amount=104*n12+7*4*ngrid
largest_count=max(9*n12,3*ngrid)
print(json.dumps(dict(
 field_allocation_lower_bytes=amount,field_gb_decimal=amount/1e9,field_gib=amount/2**30,
 capacity_percent_of_24_GiB=100*amount/(24*2**30),table_claim_percent=37.5,
 largest_single_field_scalar_count=largest_count,max_individual_field_bytes=4*largest_count,
 all_individual_field_sizes_below_signed_32bit_elements=True, hardware_runtime_validation="unmeasured at 12c",
 max_load_steps_read_at=name_reads,max_frames_variables=bound_uses,old_cap=480000,proposed_cap=600000,
 archived_G0_load_steps=q["steps_load"], archived_G0_fv_iterations=q["voxel_load"]["fv_iters"],
 archived_G0_field_estimate_gb=q["vram_est"]["total_est_gb"],
 archived_G0_lane=job["arms"][arm]["gpu_dev"],
 archived_G0_used_mib_from_producer=q["gpu_mem_after_alloc"]["used_mb"],
 synthetic_gpu_census=dict(reported_row="first", selected_device_index=1,
 recorded_free_mib=sampled["free_mb"], assigned_free_mib=6144,
 derived_cap_gb=cap, assigned_free_bytes=6144*2**20),
 note="Allocation estimate counts particle/grid fields. Memory telemetry and cap should be bound to the actual assigned device."), indent=2))
