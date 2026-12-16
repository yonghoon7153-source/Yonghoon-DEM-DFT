"""Local controls for the 12c binding and the v0.5 general number rule."""
import sys, tempfile, json
from pathlib import Path
from decimal import Decimal as D
from unittest.mock import patch
from copy import deepcopy
import numpy as np
sys.path.insert(0,"scripts")
import test_suyoung_3d_wave1h as t
import suyoung_3d_wave1h as h

def check(arm,x,y,case):
    r=h.check_reuse_binding_w1h(x,y,arm_name=arm,run_id=t.TEST_RUN_ID)
    print(case, r["status"], r["n_fields_compared"], r["reasons"])
    return r

def test(root):
    prior = h.WAVE1H_TOOL_VERSION == "v0.4"
    print(h.WAVE1H_TOOL_VERSION)
    av,pins,_=t._cli_full_setup(h,root)
    with patch.object(h,"WAVE1H_REUSE_12C",pins):
        for seed,arm in ((101,t.G1),(202,t.G3)):
            def read(suffix):
                return json.loads(Path(av[av.index(f"--r{seed}-"+suffix)+1]).read_bytes())
            a=read('t16')
            b=read('recomputed-t16')
            print("seed",seed)
            assert "w1h_window" not in b and check(arm,a,b,"absent")["status"]=="OK"
            for val in (h.WAVE1H_WINDOW_RULE,"intersect",None):
                r=check(arm,a,dict(b,w1h_window=dict(rule=val)),str(val))
                assert (r["status"]=="OK")==(prior or val==h.WAVE1H_WINDOW_RULE)
            bad=deepcopy(b)
            bad['window_box'][1]+=0.001
            assert check(arm,a,bad,'top')['status']=='TECH_ERROR'
            bad=deepcopy(b)
            bad['offsets'][15]['ox_dx']+=0.1
            assert check(arm,a,bad,'offset15')['status']=='TECH_ERROR'
            for i in (0,1):
                recs=deepcopy([a,b])
                recs[i]["c1r_roll"]["rel_tau2_raw"]=D('1e-400')
                r=check(arm,*recs,"underflow-"+str(i))
                assert prior or r["n_fields_compared"]==0 and r["status"]=="TECH_ERROR"
            val=b['offsets'][0]['tau2_bulk_fv']
            alt=deepcopy(b)
            alt['offsets'][0]['tau2_bulk_fv']=D(str(val))
            check(arm,a,alt,'equal-decimal-vs-float')
    if prior:
        return
    for x in ("0","0e-400","-0.0","1e-400","0.30","4.5900000000000001"):
        v=D(x)
        print('raw',x, h.raw_number_code_w1h(v))
    print("numpy",np.__version__,"python",sys.version.split()[0])
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        test(Path(d))
