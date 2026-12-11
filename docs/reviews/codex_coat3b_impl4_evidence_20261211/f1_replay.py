"""F1. Isolated synthetic receipt replay. No physics solver is loaded or run."""
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch
import copy, io, json, sys, tempfile
sys.path.insert(0,str(Path.cwd()/"scripts"))
import coating_mpm_stage3b as b
import test_coating_mpm_stage3b as t
specs={s["arm_id"]:s for s in b.build_stage3b0_specs()}
arms=t._make_synthetic_3b0_results()
aid="S3B0_C36_MU50_DT36_S202"
assert b.TIME_STEP_FP_TOL==1e-9
clocks={}
for k,s in specs.items():
    clock=0.; elapsed=0.; n_seen=0; err=0.; at=0
    for ph,n,dt,_,_ in b.build_stage3b_phases(s["dt_eff"]):
        for i in range(1,n+1):
            clock+=dt
            if ph in ("RELEASE","HOLD_FREE"):
                discrepancy=abs(clock-(elapsed+i*dt))
                if discrepancy>err: err=discrepancy; at=n_seen+i
        n_seen+=n; elapsed+=n*dt
    assert n_seen==s["planned_steps"] and err < 2.e-11
    clocks[k]=dict(steps=n_seen,max_abs_err=err,at_step=at,sequential_end=clock,phase_sum=elapsed)
report=dict(synthetic_only=True,production_steps=0,arm=aid,tolerance=b.TIME_STEP_FP_TOL,clocks=clocks,rows=[])
class Blocked(Exception):pass
with tempfile.TemporaryDirectory() as d,patch.object(b,"run_stage3b_cluster_arm",side_effect=AssertionError) as solver:
    root=Path(d)
    def write(k,row):
        f=root/k/"arm_receipt.json"
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps(row,allow_nan=False),encoding="utf-8")
    for k,v in arms.items():write(k,v)
    def probe(r,name,want):
        write(aid,r)
        log=io.StringIO()
        with redirect_stdout(log), redirect_stderr(io.StringIO()):
            with patch.object(b.cm,"load_engine",side_effect=Blocked) as eng:
                try: b._run_one_3b_worker((specs[aid],str(root)))
                except Blocked: pass
            rc=b.main(["--evaluate-only","--run-3b0","--out",str(root),"--allow-no-git"])
        pub=json.loads((root/"stage3b0_summary.json").read_bytes())
        skipped="SKIP-VERIFIED" in log.getvalue()
        row=dict(name=name,expect_pass=want,cache_skip=skipped,eval_rc=rc,verdict=pub["verdict"],guard_hits=eng.call_count)
        row["match"]=(skipped==want and (row["guard_hits"]==int(not want)) and pub["verdict"]==("3B0_PASS" if want else "3B0_HOLD") and rc==0)
        report["rows"].append(row)
    probe(arms[aid],"positive",True)
    for ph in ("RELEASE","HOLD_FREE"):
        period=next(q for name,n,q,vx,vy in b.build_stage3b_phases(specs[aid]["dt_eff"]) if name==ph)
        for role in ("exit","separation"):
            variants=("nominal","fp_minus","fp_plus","dt_minus_0.2","dt_minus_0.249","text_vx","text_vy","text_time","text_step","huge_vx","huge_vy","huge_time","huge_step","bool_v","outside_tol")
            for case in variants:
                r=copy.deepcopy(arms[aid]); e=r["exited_disks"]["5"] if role=="exit" else r["per_disk_separation"][0]
                timekey=role+"_time"; stepkey=role+"_step"; phasekey=role+"_phase"; vkey="com_v" if role=="exit" else "separation_com_v"
                if ph=="HOLD_FREE":
                    e[stepkey]=r["steps_done"]; e[timekey]=clocks[aid]["phase_sum"];e[phasekey]=ph
                    if role=="exit":r["per_disk_separation"][5].update(exit_step=e[stepkey],exit_phase=ph)
                else:assert e[phasekey]==ph
                if case.startswith("dt_minus_"):e[timekey]-=float(case.split("_")[-1])*period
                if case.startswith("fp_"):e[timekey]+=2e-11 if case=="fp_plus" else -2e-11
                if case=="outside_tol":e[timekey]-=1.1e-9
                if case=="bool_v":e[vkey][0]=True
                if case.startswith(("text_","huge_")):
                    field=case.split("_")[-1]
                    key={"time":timekey,"step":stepkey,"vx":vkey,"vy":vkey}[field]
                    cvt=str if case.startswith("text") else lambda _:10**310
                    if key==vkey:
                        j=int(field=="vy");e[vkey][j]=cvt(e[vkey][j])
                    else:e[key]=cvt(e[key])
                probe(r,ph+"."+role+"."+case,case in ("nominal","fp_minus","fp_plus"))
    assert solver.call_count==0
report.update(n=len(report["rows"]),matched=sum(row["match"] for row in report["rows"]),max_clock_error=max(row["max_abs_err"] for row in clocks.values()))
print(json.dumps(report,indent=2,sort_keys=True,allow_nan=False))
assert report["n"]==report["matched"]
