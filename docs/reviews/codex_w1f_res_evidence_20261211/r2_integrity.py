"""Re-execute only the frozen integrity verifier with an offset-level callback.
Run from the isolated checkout root. r2_offsets.py provides the independent decimal audit.
"""
import copy
import json
import math
import sys
from pathlib import Path
sys.path.insert(0,str(Path("scripts").resolve()))
import suyoung_3d_wave1f as frozen

data = Path("docs/data/suyoung_3d_wave1f_20261211")
source = json.loads((data / "tau2_geom16_all8.json").read_bytes())
def derived(rows):
    result={}
    for item in rows:
        rows16=item["tau2_geom16"]["offsets"]
        v=[r["tau2_bulk_fv"] for r in rows16]
        mean=math.fsum(v)/len(v)
        sample_sd=math.sqrt(math.fsum((t-mean)**2 for t in v)/(len(v)-1))
        percolating=sum(r["se_percolating"] is True and r["sigma_se_rel_fv"]>0 and r["tau2_bulk_fv"]>0 for r in rows16)
        converged=sum(r["fv_converged"] is True for r in rows16)
        assert len(v)==16 and percolating==converged==16
        result[item["arm"]]=dict(status="OK",tau2_geom16=math.exp(math.fsum(math.log(t) for t in v)/len(v)),
             tau2_single=v[0],cv_pct=100*sample_sd/mean,n_percolating=percolating,n_converged=converged)
    return result
registered=tuple(k for k in frozen.WAVE1F_REGISTERED_ARMS if k.startswith("w1f_m3_"))
def check(obj):
    raw=frozen.verify_w1f_receipt_integrity(obj,expected_input_roles=registered,recompute_derived=derived)
    return {k:raw[k] for k in ("rc","status","reasons")}
obs=check(source)
assert obs==source["w1es0_p201_check"]==dict(rc=0,status="OK",reasons=[])
damaged=copy.deepcopy(source)
damaged["results"][0]["tau2_geom16"]["offsets"][1]["tau2_bulk_fv"]+=0.01
neg=check(damaged)
assert neg["rc"]==2 and any("derived_mismatch" in s for s in neg["reasons"])
print(json.dumps(dict(registered_roles=list(registered),actual=obs,synthetic_negative=neg),indent=2,sort_keys=True))

