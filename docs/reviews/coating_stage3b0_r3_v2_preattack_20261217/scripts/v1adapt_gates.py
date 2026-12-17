import sys, math, json, copy, tempfile, tarfile, contextlib, io
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path.cwd() / "scripts"))
import test_coating_mpm_stage3b0_r3 as f

d = f._drv()
def say(case, **kw):
    print(json.dumps(dict(case=case, **kw), ensure_ascii=True, sort_keys=True, allow_nan=False))
def build():
    vals=f.s202_values()
    return {t:f.make_receipt(d,t,vals=vals[t]) for t in f.TAGS}

base=build()
aid=base["R7"]["arm_id"]
for name in ["control","n_viol=-1","n_viol=1","n_viol=True","ratio=99","clear","drop1","drop-1","pos_step=None","NEG_eps=None","NEG_tail=False","NEG_eps=1e-12","load_minus","count_overflow"]:
    recs=copy.deepcopy(base)
    r=recs["R7"]
    o=r["observer"]
    c=r["core_result_raw"]
    if name.startswith("n_viol="):
        o["n_viol_b"]={"n_viol=-1":-1,"n_viol=1":1,"n_viol=True":True}[name]
    if name=="ratio=99":
        o["ratio_max_b"]=99.
    if name in ["clear","drop1","drop-1"]:
        assert len(o["positive_rows"])==1
        o["positive_rows"]=[]
        o["positive_rows_dropped"]={"clear":0,"drop1":1,"drop-1":-1}[name]
    if name=="pos_step=None":
        o["per_phase"]["PINCH"]["max_at_phase_step"]=None
    if name=="NEG_eps=None":
        c["bar_theta_react_total_deg"]["eps"]=None
    if name=="NEG_tail=False":
        c["per_disk_tail_am_jn_max"][0]=False
    if name=="NEG_eps=1e-12":
        c["bar_theta_react_total_deg"]["eps"]=1.e-12
    if name=="load_minus":
        o["loads_observed"]["I_pinch"]=c["I_pinch"]=-1.e-6
    if name=="count_overflow":
        o["n_viol_b"]=10**310
    try:
        r7=f.classify(d,"R7",r)
        s=d.evaluate_r3(f.suite_input(d,recs))
        say(name, arm=r7["class"], reasons=r7["tech_reasons"][:3],fail=r7["fail_reasons"][:3],verdict=s["verdict"],
            judge_b=d.judge_la(r)["b"]["pass"], L=(s.get("gates") or {}).get("G3B0-R3-L"))
    except Exception as e:
        say(name, exception=type(e).__name__)

with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    out=root/"out"
    for tag, r in base.items():
        a=out/r["arm_id"]/"attempt_1"
        a.mkdir(parents=True)
        (a/d.RECEIPT_NAME).write_text(json.dumps(r))
        (a/d.RUN_RECORD_NAME).write_text(json.dumps(f.run_record(d,tag)))
    s=d.make_summary(out,wall_s=1.)
    sp=out/d.SUMMARY_NAME
    assert s["verdict"]==d.VERDICT_PASS
    rp=out/aid/"attempt_1"/d.RECEIPT_NAME
    for variant in ("broken","n_viol=-1","max_at_phase_step=null","label_error"):
        r=copy.deepcopy(base["R7"])
        if variant=="n_viol=-1":
            r["observer"]["n_viol_b"]=-1
        if variant=="max_at_phase_step=null":
            r["observer"]["per_phase"]["PINCH"]["max_at_phase_step"]=None
        if variant=="label_error":
            r["physics_result"]=True
        rp.write_text("{" if variant=="broken" else json.dumps(r))
        s=d.make_summary(out,wall_s=1.)
        assert json.loads(sp.read_text())["verdict"]==s["verdict"]
        with contextlib.redirect_stdout(io.StringIO()):
            rc=d.main(["--verify-out","--out",str(out)])
        say("disk_"+variant,verdict=s["verdict"],verify=rc,comparison_fields=sorted(set(s)&{"details","gates","report_only","hypothetical_table"}))
    nf=f.make_receipt(d,"R7",vals=f.s202_values()["R7"],core_mut=lambda c:c.update(P_bar_W=math.nan),
                      obs_mut=lambda o:o["loads_observed"].update(P_bar_W=math.nan))
    rp.write_text(json.dumps(nf,allow_nan=False))
    s=d.make_summary(out,wall_s=1.)
    say("unmodified_tech",verdict=s["verdict"],reasons=s["reasons"],comparison_fields=sorted(set(s)&{"gates","report_only"}))
    # A TECH receipt set with stale comparison fields added to the published summary only.
    assert s["verdict"]==d.VERDICT_TECH
    s["gates"]={"G3B0-R3-L":True,"G3B0-R3-NEG":True,"G3B0-R3-C":True}
    s["report_only"]={"P_bar_W_time_pair_18c":{"rel_diff":0.06234}}
    sp.write_text(json.dumps(s))
    with contextlib.redirect_stdout(io.StringIO()):
        vr=d.main(["--verify-out","--out",str(out)])
    dest=root/"test.tgz"
    rc, _=d.make_bundle(out_dir=out,run_dir=root,dest=dest,partial=False,extra_paths=[],deny_tokens=[])
    if not dest.exists():
        say("tech_plus_old_fields",verify=d.verify_summary(s,d.load_out(out))["pass"],verify_cli_rc=vr,bundle_rc=rc,archive="NOT_WRITTEN")
    else:
     with tarfile.open(dest) as tf:
         x=json.load(tf.extractfile(d.SUMMARY_NAME))
     say("tech_plus_old_fields",verify=d.verify_summary(s,d.load_out(out))["pass"],verify_cli_rc=vr,bundle_rc=rc,
         archived=x["verdict"],included=x["report_only"])
    rp.write_text(json.dumps(base["R7"]))
    assert d.make_summary(out,wall_s=1.)["verdict"]==d.VERDICT_PASS
    with patch.object(d,"evaluate_r3",side_effect=RuntimeError("mock")):
        try:
            d.make_summary(out,wall_s=1.)
        except RuntimeError:
            say("exception_inside_make_summary",exists=sp.exists())
