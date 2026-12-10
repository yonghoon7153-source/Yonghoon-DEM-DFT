"""Instrument only the four dry probes. No registered run."""
import json,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path.cwd()/'scripts'))
import coating_mpm_stage3b as b
original=b.run_stage3b_cluster_arm
obs=[]
def observe(*a,**kw):
    value=original(*a,**kw)
    obs.append({k:value.get(k) for k in ('arm_id','status','steps_done','I_pinch','pinch_dwell_completed','ms_per_step')})
    return value
with patch.object(b,'run_stage3b_cluster_arm',observe):
    timings=b.run_stage3b_dry_timing(b.cm.load_engine())
print(json.dumps(dict(probes=obs,output=timings),sort_keys=True,indent=2))