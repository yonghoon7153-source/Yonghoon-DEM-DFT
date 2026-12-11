"""Receipt mutations of the registered exit and separation fields only, no engine calls."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path('scripts').resolve()))
import coating_mpm_stage3b as b
import test_coating_mpm_stage3b as t
out={}
for label in ("positive","entry_null","missing_exit_time","missing_exit_com_v","contradictory_exit_phase","separation_step_past_end","separation_time_negative","negative_ledger_res","missing_separation_com_v","missing_exit_energy"):
    rr=t._make_synthetic_3b0_results()
    r=rr["S3B0_C36_MU50_DT36_S202"]
    x=r['exited_disks']
    y=r['per_disk_separation']
    if label=="entry_null": x["5"]=None
    if label=="missing_exit_time": x["5"].pop("exit_time")
    if label=="missing_exit_com_v": x["5"].pop("com_v")
    if label=="contradictory_exit_phase": y[5]["exit_phase"]="PINCH"
    if label=="separation_step_past_end": y[0]["separation_step"]=r['steps_done']+1
    if label=="separation_time_negative": y[0]["separation_time"]=-1.
    if label=="negative_ledger_res": r["ledger_summary"]["max_registered_identity_rel_residual"]=-1.
    if label=="missing_separation_com_v": y[0].pop("separation_com_v")
    if label=="missing_exit_energy": x["5"].pop("ke_apic_d")
    try:
        result=b.evaluate_stage3b0_suite(rr)
        out[label]=result['verdict']
    except Exception as exc:
        out[label]=[type(exc).__name__,str(exc)]
print(json.dumps(out,sort_keys=True,indent=2))
