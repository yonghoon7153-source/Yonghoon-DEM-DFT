"""S2. Cross-check the recorded chain. No access to any scheduler or state file."""
from pathlib import Path
from datetime import datetime,timedelta
import csv, hashlib, json, sys
sys.stdout.reconfigure(encoding="utf-8",newline="\n")
H=Path("docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783")
G=Path("docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783")
P=H/"post_v07"
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8").strip()
def kst(s):return datetime.fromisoformat(s.rstrip("Z"))+timedelta(hours=9)
def local(s):return datetime.fromisoformat(s)
e=read(P/"eval_w1h.json")
assert e["label"]=="DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014"
def scope(d):
    assert d["label"]==e["label"]
    assert all(d[k] is False for k in ("physics_result","stage3_go","three_dimensional_go"))
assert e["numbers_withheld"] is False
for ev in (e,read(P/"eval_w1h.detail.json")):
    scope(ev)
    assert ev["tool_version"]=="v0.7" and ev["tool_pins_ok"] is True
    assert ev["contact_area_role"]=="diagnostic_only" and ev["window_rule"]=="own_window_each_arm"
    assert all(ev[k] is False for k in ("auto_extend_16c","contact_area_gated","z_alignment_tested","auto_rerun_on_recontact","both_go"))
    assert ev["check_scope"]=="FULL" and ev["run_stamp_scope"]=="THIS_RUN"
    for key,v in (("completion_class","PASS"),("npz_checked",True),("unload_fv_status","UNLOAD_FV_OK_REPORT_ONLY")):
        assert ev[key]==dict.fromkeys(["r101","r202","h1","h2"],v)
print("sealed records: scope, flags, FULL, THIS_RUN, 4 PASS, 4 checked, unload report only")
jobs=[line.split() for line in text(H/"jobs_w1h_v07.txt").splitlines()]
assert len(jobs)==len(set(x[0] for x in jobs))==len(set(x[1] for x in jobs))==5
assert text(P/"cancelled_v01_held.txt").endswith("412127 412128 412129")
rows=list(csv.DictReader(text(P/"sacct_w1h_v07.txt").splitlines(),delimiter="|"))
acc={line["JobID"]:line for line in rows}
assert len(acc)==len(rows)==10
assert len(list((H/"done").glob("*.done")))==2
tasks=["r101","r202","h1","h2","eval"]
assert [x[0] for x in jobs]==["418730","418731","418732","418733","420783"]
npz=set()
elapsed=["04:15:57","03:43:11","06:40:53","05:59:18","00:00:28"]
for i,(task,(jid,name,submitted)) in enumerate(zip(tasks,jobs)):
    a=acc[jid]
    assert a["JobName"]==name and local(a["Submit"])==kst(submitted)
    assert name=="w1h7_"+("t16_" if task.startswith("h") else "")+task
    for line in (a,acc[jid+".batch"]):
        assert line["State"]=="COMPLETED" and line["ExitCode"]=="0:0" and line["Elapsed"]==elapsed[i]
        hh,mm,ss=map(int,elapsed[i].split(":"))
        assert local(line["End"])-local(line["Start"])==timedelta(hours=hh,minutes=mm,seconds=ss)
    start=text(P/(task+".utc_start"))
    end=text(P/(task+".utc_end"))
    log=text(H/"logs"/f"{name}_{jid}.out").splitlines()
    assert [l for l in log if f"TASK={task} RC=" in l]==[log[-1]]==[f"TASK={task} RC=0 END_UTC={end}"]
    assert local(a["Start"])<=kst(start)<kst(end)==local(a["End"])
    print(task,jid,a["Submit"],a["Start"],a["End"],a["Elapsed"],"task marker OK")
    if task=="eval":
        assert max(acc[x[0]]["End"] for x in jobs[:4])<a["Submit"]
        break
    s="s101" if i%2==0 else "s202"
    reuse=i<2
    n=e["seeds"][s]["arm_12c" if reuse else "arm_14c"]
    f=(G/"out_wave1g" if reuse else H/"out_w1h")/(n+".json")
    r=read(f)
    t=read(P/(("t16_recompute_" if reuse else "t16_")+n+".json"))
    scope(t)
    ram=t["ram_preflight_w1h"]
    assert ram["ok"] is True and ram["rc"]==0 and ram["required_gib"]==(32 if reuse else 56)
    assert ram["eff_avail_bytes"]>=ram["required_bytes"]==ram["required_gib"]*2**30
    assert t["arm"]==r["name"]==n and t["w1h_test_only"] is False
    assert t["w1h_tool_version"]=="v0.7" and t["rc"]==0
    assert t["w1h_run"]==dict(run_id=e["run_id"],wave1h_tool_sha256=e["adopted_tools"]["wave1h_tool_sha256"])
    p=t["w1h_provenance"]
    assert p["env"]["slurm_job_id"]==jid and start<=p["utc_start"]<=p["utc_end"]<=end
    assert p["tool_version"]=="v0.7" and p["tools"]==e["adopted_tools"]
    assert p["manifest_checked"] is True and p["npz_identity_checked"] is True
    assert p["expect_npz_sha256_checked"] is (not reuse)
    z=p["input_npz"]
    assert z["name"]==n+".npz" and z["bytes"]==z["bytes_after"]>0
    assert z["sha256"]==z["sha256_after"]==r["state_npz_sha256"]
    npz.add(z["sha256"])
    if reuse:
        v=read(P/("verify_reuse_"+n+".json"))
        assert v["arm"]==n and v["npz_checked"] is True and v["errors"]==[] and v["status"]=="OK"
    else:
        scope(r)
        done=dict(l.split("=",1) for l in text(H/"done"/(n+".done")).splitlines())
        gid=str(412123+i-2)
        assert done["arm"]==n and done["rc"]=="0" and done["status"]==r["status"]=="AM_3WAY_PASS"
        assert done["slurm_job_id"]==gid and done["utc_start"].startswith("2026-12-15")
        assert done["json_sha256"]==hashlib.sha256(f.read_bytes()).hexdigest()
        assert done["npz_sha256"]==z["sha256"] and int(done["npz_bytes"])==z["bytes"]
        assert text(H/"logs"/f"w1h_{task}_{gid}.out").splitlines()[-1].startswith(f"W1H_GPU_DONE arm={n} rc=0 status=AM_3WAY_PASS ")
        assert done["utc_end"]<submitted
        print("done",gid,"receipt digest OK")
    print("  state receipt vs provenance before/after",z["sha256"],z["bytes"],"required GiB",ram["required_gib"],"explicit expected digest",p["expect_npz_sha256_checked"])
assert len(npz)==4
print("OK: digest records only, not raw NPZ")
