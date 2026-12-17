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

def obs_rec(p):return t.nf(p,site="observer",reason="NONFINITE_OBSERVER")
ls=t._v2_att(d,"R7",1)["receipt"]["core_result_raw"]["ledger_summary"]
show("baseline",**{k:ls.get(k,"absent") for k in ("cum_D_c","cum_w_b","sum_pos_blade","sum_pos_subproj")})
twice("explicit finite",core_mut=lambda c:c["ledger_summary"].update(cum_D_c=0.),extra_records=[step("K_before","+inf"),step("w_blade","-inf")])
twice("F3",obs_mut=lambda o:o.update(sum_pos_blade_observed=math.nan),records=[obs_rec("sum_pos_blade_observed")])
for name,fields in [("F4",("sum_pos_blade","sum_pos_subproj","cum_D_c")),("F5",("sum_pos_blade",)),("F6",("cum_D_c",))]:
    twice(name,core_mut=lambda c:c["ledger_summary"].update({k:math.nan for k in fields}),obs_mut=lambda o:o.update(sum_pos_blade_observed=ls["sum_pos_blade"]))
    if name in ("F4","F5"):
        twice(name+" with row",core_mut=lambda c:c["ledger_summary"].update({k:math.nan for k in fields}),**t._v22_obs_finite(d))
for k in [math.inf,math.nan]:
    w=1.-k-0.
    show("arithmetic",before=str(k),w=str(w),positive=str(max(w,0.0)),cum_D_c=str(0.-(0.+0.+w+0.)))
show("finite_to_inf",total=str(sum([1e308,1e308])))
t.tearDownModule()
