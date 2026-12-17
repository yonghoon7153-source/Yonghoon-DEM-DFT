"""Synthetic receipts and controls only. Run at the pinned tree root with the test environment."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json, copy, math, tempfile
from pathlib import Path
d=t._drv()
t.setUpModule()
def show(label,**kw):
    print(label,json.dumps(kw,sort_keys=True,ensure_ascii=False))

def pair(label,atts,tag="R7"):
    s={j:[t._v2_att(d,j,1)] for j in t.TAGS}
    s[tag]=atts
    aid=d.spec_by_tag()[tag]["arm_id"]
    inp={d.spec_by_tag()[j]["arm_id"]:k for j,k in s.items()}
    first=d.resolve_suite(inp)["results"][aid][0]
    v=t._v21_suite(d,s)
    end=v["per_arm"][tag]
    show(label,first=first["class"],reasons=first["tech_reasons_tool"][:2],final=end["class"],
         det=end.get("deterministic_fail",False),verdict=v["verdict"],gates="gates" in v["summary"],verified=v["verified"],verify_rc=v["verify_rc"])
    return v["summary"]
def twice(lab,**kw):
    return pair(lab,[t._v2_att(d,"R7",i,**kw) for i in (1,2)])
def step(k,kind):
    return t.nf_step(k,"PINCH",9,9,kind)
for b,w,fix in [("+inf","-inf",False),("nan","-inf",True),("+inf","-inf",True),("nan","nan",False)]:
    twice("K_before="+b+" w="+w+" cum_D_c="+("inf" if fix else "finite"),
          extra_records=[step("K_before",b),step("w_blade",w)],
          core_mut=(lambda c:c["ledger_summary"].update(cum_D_c=math.inf)) if fix else None)
twice("H7 test_79",extra_records=[step("W_b","+inf"),step("w_blade","-inf")])
for label,ex,records in [
    ("in step",t._v23_kernel_ex(),[]),
    ("in step core_return",t._v23_kernel_ex(),[t.nf("per_disk_separation[0].separation_ke")]),
    ("in step r2_return",t._v23_kernel_ex(),[t.nf("per_disk_separation[0].separation_ke",site="r2_return")]),
    ("in step -1",dict(t._v23_kernel_ex(),phase_step=-1),[])]:
    attempts=[]
    for i in (1,2):
        rec,rr=t._v23_exc_receipt(d,"R7",records,calls=t._R7_R5,ex=ex,attempt=i)
        attempts.append(dict(attempt=i,receipt=rec,run_record=rr))
    pair(label,attempts)
leaf="per_disk_separation[2].separation_ke"
for label,records in [("correct_site",[t.nf(leaf)]),("wrong_site",[t.nf(leaf,site="r2_return")]),
                      ("conflict",[t.nf(leaf),t.nf(leaf,"+inf")]),("reason",[t.nf(leaf,reason="NONFINITE_OBSERVER")])]:
    twice(label,core_mut=lambda c:c["per_disk_separation"][2].update(separation_ke=math.nan),records=records)
def obs_rec(p):return t.nf(p,site="observer",reason="NONFINITE_OBSERVER")
for w in ("W","W_half","W_double"):
    def mirror(o):
        o["pinch_window"]={x:dict(max_mean=o["loads_observed"]["P_bar_"+x],full_coverage=True) for x in ("W","W_half","W_double")}
        o["pinch_window"][w]["max_mean"]=math.nan
    twice("finite load but NaN "+w,obs_mut=mirror,records=[obs_rec("pinch_window."+w+".max_mean")])
for val in (None,-1.,1.,math.nan):
    kw={}
    if val is not None:
        kw["obs_mut"]=lambda o:o["per_phase"]["PINCH"].update(max_w_blade_positive=val)
        if math.isnan(val):kw["records"]=[obs_rec("per_phase.PINCH.max_w_blade_positive")]
    a=[t._v2_att(d,"R3",i,**kw) for i in ((1,2) if "records" in kw else (1,))]
    s=pair("max "+str(val),a,"R3")
    if s["verdict"]==d.VERDICT_PASS:
        ph=s["report_only"]["per_arm"]["R3"]["blade_positive_work_by_phase"]["PINCH"]
        show("published",count=ph["n_w_blade_positive"],total=ph["sum_w_blade_positive"],maximum=ph["max_w_blade_positive"])
for key in (False,None,"SYNTH_CPU"):
    env=dict(t._V2_OLD_ENV,cpu_model=key)
    pair("cpu_model="+str(key),[t._v2_nan_load(d,"R7",i,env=env) for i in (1,2)])
t.tearDownModule()
