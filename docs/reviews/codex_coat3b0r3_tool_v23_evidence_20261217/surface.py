"""Synthetic receipts and controls only. Run at the pinned tree root with the test environment."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json, copy, math, tempfile
from pathlib import Path
d=t._drv()
t.setUpModule()
def show(label,**kw):
    print(label,json.dumps(kw,sort_keys=True,ensure_ascii=False))

sp=d.spec_by_tag()["R1"]
aid=sp["arm_id"]
for raw,rc in [("TIMEOUT|",0),("TIMEOUT|",1),("TIMEOUT2|",0),("TIMEOUT|9",0),("T1IMEOUT",0),("TIMEOUT OTHER",0)]:
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        fake=t._FakeSlurm(root)
        run=root/"run"
        run.mkdir()
        (run/".s3r3_stage_marker").write_text(t.REGISTRATION+"\n")
        env=t._renv(root,fake,run)
        jid="999123"
        (run/"jobid.txt").write_text(jid+"\n")
        fake.set("jrc","1")
        rr=t.run_record(d,"R1",cause="STARTED",job_id=jid)
        out=run/"out"
        arm=out/aid/"attempt_1"
        arm.mkdir(parents=True)
        (arm/d.RUN_RECORD_NAME).write_text(json.dumps(rr))
        t._mkexe(fake.bin/"sacct","echo '"+raw+"'\nexit "+str(rc)+"\n")
        status=t._rsh(env,"status")
        acc=d.load_accounting(out)
        res=d.classify_attempt(None,rr,sp,accounting=acc)
        allow=d.rerun_allowed(d.load_out(out),aid,accounting=acc)
        show(raw,sacct_rc=rc,status=status.returncode,state=acc.get(jid),cls=res["class"],allowed=allow["allowed"],submitted=fake.calls())
with tempfile.TemporaryDirectory() as td:
    from tarfile import open as tar
    p=Path(td)
    out=p/"out"
    s={j:[t._v2_att(d,j,1)] for j in t.TAGS}
    s["R7"]=[t._v2_nan_load(d,"R7",1)]
    t._v2_write(d,out,s)
    for key in ["clean","gates","wall_s","env","code_sha256"]:
        summary=d.make_summary(out,wall_s=0)
        assert "gates" not in summary
        x={"gates":{"P_dwell":0.1234}}
        if key=="gates": summary.update(x)
        elif key!="clean": summary[key]=x
        vr=d.verify_summary(summary,d.load_out(out))
        d._atomic_write_json(out/d.SUMMARY_NAME,summary)
        pkg=p/(key+".tgz")
        rc,msg=d.make_bundle(out_dir=out,run_dir=p,dest=pkg,partial=False,extra_paths=[],deny_tokens=[])
        match=False
        if rc==0:
            with tar(pkg) as archive:
                match=any(b"0.1234" in archive.extractfile(m).read() for m in archive if m.name.endswith(d.SUMMARY_NAME))
        show(key,verdict=summary["verdict"],verified=vr["pass"],bundle=rc,inside=match,msg=msg.split()[0])
t.tearDownModule()
