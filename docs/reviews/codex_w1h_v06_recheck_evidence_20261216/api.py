"""Wave 1H A-9. Only disposable official fixtures and one-field API changes."""
from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple
from unittest.mock import patch
import io, json, sys, tempfile
import numpy as np
sys.path.insert(0,"scripts")
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t

def log(name, **kw):
    print(json.dumps(dict(case=name,**kw),sort_keys=True,allow_nan=False))

class Reading(NamedTuple):
    text: str
    def __float__(self):
        return float(self.text)

class Printed(NamedTuple):
    text: str
    def __float__(self):
        return float(self.text)
    def __str__(self):
        return self.text

class Counted(float):
    count=0
    def __float__(self):
        type(self).count+=1
        return super().__float__()

KE='ke_am_over_wext_target'
TAU='tau2_bulk_fv'
def result(name,args,kw,field,val):
    a=deepcopy(args)
    if field==TAU:
        item=a[1]["tau2_geom16"]["offsets"][1]
    elif field=="pack_sha256":
        item=a[0]
    else:
        item=a[1]
    item[field]=val
    Counted.count=0
    sink={}
    use=dict(kw,detail_sink=sink)
    with patch.object(g,"_check_arm_mechanical",wraps=g._check_arm_mechanical) as mech, \
         patch.object(g,"classify_w1g_arm_completion",wraps=g.classify_w1g_arm_completion) as comp, \
         patch.object(g,"_tau2_pair_rel_w1g",wraps=g._tau2_pair_rel_w1g) as tau, \
         patch.object(h,"read_npz_identity_w1h",wraps=h.read_npz_identity_w1h) as npz:
        try:
            y=h.evaluate_w1h_refine_12c_14c(*a,**use)
        except Exception as e:
            import traceback
            trace=[(Path(z.filename).name,z.lineno) for z in traceback.extract_tb(e.__traceback__) if "suyoung" in z.filename]
            log(name,field=field,raw=h.raw_number_code_w1h(val),error=type(e).__name__,trace=trace)
            return
    assert y["physics_result"] is y["stage3_go"] is y["three_dimensional_go"] is False
    assert not y["contact_area_gated"] and y["contact_area_role"]=="diagnostic_only"
    assert "CANARY" not in json.dumps(y)
    log(name,field=field,raw=h.raw_number_code_w1h(val),gates=[y["mechanical_verdict"],y["transport_verdict"]],
        both=y["both_go"],action=y["next_step"],codes=y["tech_reasons"],scope=y["check_scope"],
        run=y["run_stamp_scope"],mechanical_h1=any(c.args[0] is a[1] for c in mech.call_args_list),
        completion_h1=any(c.args[1] is a[1] for c in comp.call_args_list),states=npz.call_count,
        tau_pairs=[c.kwargs["prefix"] for c in tau.call_args_list],float_calls_counted=Counted.count,
        rel_present=sink["seeds"]["s101"]["rel_tau2_geom16"] is not None)
    return y

def probe(root):
    argv,pins,_=t._cli_full_setup(h,root)
    with patch.object(h,"WAVE1H_REUSE_12C",pins),patch.object(g,"probe_live_ram_budget",return_value=t.RAM):
        with patch.object(h,"evaluate_w1h_refine_12c_14c",wraps=h.evaluate_w1h_refine_12c_14c) as call, \
             redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
            assert h.main(argv)==0
            a,kw=call.call_args
        assert not kw["input_errors"]
        for name,x in [("zero",0),("neg-real",-1e-6),("exact-neg",D("-1e-400")),
                       ("plain-tuple",("-1e-400",)),("named-neg",Reading("-1e-400")),
                       ("named-neg-off-grid",Reading("-0.0000001")),("named-round",Reading("0.0000001")),
                       ("array",np.array(D("-1e-400"))),("counted",Counted(0.0))]:
            y=result(name,a,kw,KE,x)
            if name=="zero": assert y["both_go"] and y["check_scope"]=="FULL"
        result("status-array",a,kw,"status",np.array(["PASS","PASS"]))
        result("pack-array",a,kw,"pack_sha256",np.array(["a","b"]))
        result("str-scalar",a,kw,"CANARY_extra",np.str_("CANARY"))
    # Test 62 arithmetic control. No state-file pins or checks claimed here.
    rid=t.TEST_RUN_ID
    a=t._four_receipts(h,t_h1=4.59,run_id=rid)
    kw=dict(reuse_binding={z:dict(status="OK",run_id=rid) for z in (t.G1,t.G3)},
            reuse_inputs={t.G1:[],t.G3:[]},run_id=rid)
    for s in ("4.59","4.5900000000000001"):
        x=Printed(s)
        p=F("5.10")**16
        q=F("4.59")**15*F(s)
        log("exact-product",source=s,as_float=repr(float(x)),places=-D(s).as_tuple().exponent,
            compare=(q*10**16>p*9**16)-(q*10**16<p*9**16))
        result("decimal-"+s,a,kw,TAU,D(s))
        result("printed-"+s,a,kw,TAU,x)
    result("array-overflow",a,kw,TAU,np.array(10**400,dtype=object))
    result("counted-row",a,kw,TAU,Counted(4.59))
    result("extended-array",a,kw,TAU,np.array(D("4.5900000000000001")))
    result("np64",a,kw,TAU,np.float64("4.59"))

if __name__=="__main__":
    print("tool",h.WAVE1H_TOOL_VERSION,"python",sys.version.split()[0],"numpy",np.__version__)
    with tempfile.TemporaryDirectory() as directory:
        probe(Path(directory))
