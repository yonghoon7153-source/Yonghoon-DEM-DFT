"""Synthetic receipts and controls only. Run at the pinned tree root with the test environment."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json, copy, math, tempfile
from pathlib import Path
d=t._drv()
t.setUpModule()
def show(label,**kw):
    print(label,json.dumps(kw,sort_keys=True,ensure_ascii=False))

import subprocess
vals=t.s202_values()
new=dict(env=t._V2_NEW_ENV,reason="synthetic_change")
def arm(tag,i,**kw):
    return t._v2_att(d,tag,i,**kw)
def fresh():
    return {u:[arm(u,1,vals=vals),arm(u,2,vals=vals,**new)] for u in t.TAGS}
def check(label,s):
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        t._v2_write(d,p,{k:v[:1] for k,v in s.items()})
        one=d.load_out(p)
        before=d.evaluate_r3(one)
        allowed=d.env_change_allowed_now(one,current_key=d.env_key(new["env"]))
        t._v2_write(d,p,{k:v[1:] for k,v in s.items()})
        two=d.load_out(p)
        z=d.resolve_suite(two)
        ev=d.make_summary(p,wall_s=0)
        aid=d.spec_by_tag()["R3"]["arm_id"]
        def cli(mode):
            child=subprocess.run([sys.executable,"-I",d.__file__,mode,"--out",str(p)],capture_output=True)
            ans=json.loads(child.stdout)
            return [child.returncode,ans.get("verdict",ans.get("pass"))]
        show(label,evaluate_only=cli("--evaluate-only"),verify_out=cli("--verify-out"),before=before["verdict"],allowed=allowed["allowed"],errors=allowed["errors"],
             plan=z["plan"]["valid"],R3=[x["class"] for x in z["results"][aid]],
             R3picked=z["per_arm"][aid].get("final_attempt"),verdict=ev["verdict"],
             gates="gates" in ev,verified=d.verify_summary(ev,two)["pass"],
             classes=[x["class"] for x in z["per_arm"].values()])
s=fresh()
s["R1"][0]=t._v2_nan_load(d,"R1",1)
check("valid",s)
def first_fail(u):
    return arm(u,1,vals={**vals,u:{**vals[u],"P_dwell":0.0}})
s["R3"][0]=first_fail("R3")
check("old_FAIL_then_OK",s)
s["R3"][1]=t._v2_nan_load(d,"R3",2,**new)
check("old_FAIL_then_TECH_ARM",s)
s["R3"][1]=arm("R3",2,receipt=False,cause="TIME_LIMIT",**new)
check("old_FAIL_then_TECH_RESOURCE",s)
s["R3"][1]=arm("R3",2,**new)
s["R3"][1]["receipt"]["physics_result"]=True
check("old_FAIL_then_TECH_TOOL",s)
s["R3"][1]=arm("R3",2,**new)
for u in ("R2","R3","R4","R5","R6"): s[u][0]=first_fail(u)
check("five_old_FAIL",s)
s=fresh()
s["R3"][0]=arm("R3",1,vals={**vals,"R3":{**vals["R3"],"P_dwell":vals["R3"]["P_dwell"]*1.8}})
check("old_C_HOLD_no_TECH",s)
s=fresh()
s["R3"][0]["receipt"]["physics_result"]=True
check("old_TECH_TOOL_same_pin",s)
t.tearDownModule()
