"""Synthetic receipts and controls only. Run at the pinned tree root with the test environment."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json, copy, math, tempfile
from pathlib import Path
d=t._drv()
t.setUpModule()
def show(label,**kw):
    print(label,json.dumps(kw,sort_keys=True,ensure_ascii=False))

import subprocess
def run(out):
    p=subprocess.run([sys.executable,"-I",d.__file__,"--evaluate-only","--out",str(out)],capture_output=True)
    v=json.loads(p.stdout) if p.stdout.strip() else {}
    return dict(rc=p.returncode,error=p.stderr.decode().splitlines()[-1].split(":")[0] if p.stderr else "",verdict=v.get("verdict"),gates="gates" in v)
for field,val in [("reason",{}),("env",{}),("reason","bad reason!"),("label",True)]:
    with tempfile.TemporaryDirectory() as td:
        out=Path(td)
        s={u:[t._v2_att(d,u,1)] for u in t.TAGS}
        t._v2_write(d,out,s)
        before=run(out)
        target=out/d.spec_by_tag()["R1"]["arm_id"]/"attempt_1"
        p=target/d.RUN_RECORD_NAME
        a=json.loads(p.read_bytes())
        if field=="reason":a["env_change_reason"]=val
        if field=="label":a["physics_result"]=val
        if field=="env":
            p=next(f for f in target.glob("*.json") if f!=p)
            a=json.loads(p.read_bytes())
            a["env_key"]["python_version"]=val
        p.write_text(json.dumps(a))
        after=run(out)
        show(field+str(val),before=before,after=after)
t.tearDownModule()
