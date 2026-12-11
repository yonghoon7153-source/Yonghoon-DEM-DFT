"""Independent consumer checks. Run with a reviewed tree argument. No production runner is invoked."""
from pathlib import Path
import contextlib
import copy
import hashlib
import io
import json
import math
import subprocess
import sys
import tempfile
from decimal import Decimal

repo = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(repo / "scripts"))
import suyoung_3d_wave1g as g
from test_suyoung_3d_wave1g import _make_valid_arm_receipt as make, _make_valid_g0_evidence as evidence

sealed = repo / "docs/data/suyoung_3d_wave1f_20261211"
g0name = "w1f_m3_mu25_v0025_10c_s101"
receipt = sealed / "return_402802/out" / (g0name + ".json")
agg = sealed / "tau2_geom16_all8.json"
original = json.loads(receipt.read_bytes())
aggregate = json.loads(agg.read_bytes())
matched = [r for r in aggregate["results"] if r["arm"] == g0name]
assert len(matched) == 1
block = matched[0]["tau2_geom16"]
independent_gm = math.exp(math.fsum(math.log(r["tau2_bulk_fv"]) for r in block["offsets"])/16)
attached = g.attach_g0_tau2_from_w1f_aggregate(agg,receipt)
assert abs(independent_gm - 5.588107571809236) < 1e-12
assert abs(attached["tau2_geom16"]["tau2_geom16"] - independent_gm) < 1e-12
names = [g0name,"w1g_m3_mu25_v0025_12c_s101","w1g_m3_mu25_v0025_10c_s202","w1g_m3_mu25_v0025_12c_s202"]
def arm(i, **kw):
    return make(names[i],**kw)
def inputs():
    return [copy.deepcopy(attached), arm(1,tau2_g16=5.27), arm(2,tau2_g16=5), arm(3,tau2_g16=4.75)]
def cli(arms, ev, malformed=False, bad_npz=False):
    with tempfile.TemporaryDirectory() as td_raw:
        td=Path(td_raw)
        cmd=[sys.executable,"-B",str(repo/"scripts/suyoung_3d_wave1g.py"),"EVAL_STAGE1"]
        for label,obj in zip(["g0","g1","g2","g3","g0-evidence"], [*arms,ev]):
            p=td/(label+".json")
            p.write_text(json.dumps(obj),encoding="utf8")
            if malformed and label=="g3":
                p.write_text("{incomplete",encoding="utf8")
            cmd += ["--"+label,str(p)]
        if bad_npz:
            npz=td/'state.npz'
            npz.write_bytes(b'unreadable fixture')
            cmd += ['--g1-npz',str(npz)]
        dest=td/"out.json"
        dest.write_text('{"transport_verdict":"GO","mechanical_verdict":"GO","stage2_eligible":true,"previous_output":true}',encoding="utf8")
        proc=subprocess.run(cmd+["--out",str(dest)],capture_output=True)
        out=json.loads(dest.read_bytes())
        return {"rc":proc.returncode,"previous_output":out.get("previous_output",False),
                "transport":out["transport_verdict"],"mechanics":out["mechanical_verdict"],"eligible":out["stage2_eligible"],
                "traceback":b"Traceback" in proc.stderr,"s202_rel":out.get("seeds",{}).get("s202",{}).get("rel_tau2_geom16")}

def origin(perc=True,conv=True,t=5.5):
    return {"se_percolating":perc,"fv_converged":conv,"tau2_bulk_fv":t if perc else None}
origin_rows = [(origin(),origin(),"OK"),(origin(False),origin(False),"SCIENTIFIC_HOLD"),
               (origin(False),origin(),"TECH_ERROR"),(origin(conv=False),origin(),"TECH_ERROR")]
o=[g.evaluate_origin_cpu_gpu_parity(a,b) for a,b,_ in origin_rows]
assert [r["status"] for r in o]==[s for a,b,s in origin_rows]
def roll(value, per=True):
    return dict(fv_converged=True,se_percolating=per,tau2_raw=value,tau2_bulk_fv=round(value,4) if value else None,
                phi_se_raw=.3131,phi_se_voxel=.3131)
roll_err=g.evaluate_c1r_roll_w1g(roll(5.588100),roll(5.588130))
roll_np=g.evaluate_c1r_roll_w1g(roll(None,False),roll(None,False))
assert roll_err["status"]=="TECH_ERROR" and roll_err["receipt_display_match"]=="EXACT_RECEIPT_4DP_5DP"
assert roll_np["status"]=="SCIENTIFIC_HOLD_NON_PERCOLATING"

out={}
out["sealed_g0"]={"receipt_sha256":hashlib.sha256(receipt.read_bytes()).hexdigest(),
   "aggregate_sha256":hashlib.sha256(agg.read_bytes()).hexdigest(),"npz_digest_declaration":original["state_npz_sha256"],
   "raw_npz_examined":False,"signed_evidence_fixture":"synthetic, not a physical NPZ verification",
   "unique_rows":len(matched),"independent_geomean":independent_gm}
out["origin_four_dispositions"]=o
out["c1r_full_precision"]=roll_err
out["c1r_nonpercolating"]=roll_np
out["stage1"]={}
stage=out["stage1"]
control = inputs()
ev=evidence()
stage["good"]=cli(control,ev)
assert stage["good"]["eligible"]
stage["corrupt_json"]=cli(control,ev,malformed=True)
assert not stage["corrupt_json"]["previous_output"] and stage["corrupt_json"]["rc"]==2
for key in ["origin_parity","c1r_roll"]:
    a=inputs()
    del a[2]["tau2_geom16"][key]
    stage["missing_"+key]=cli(a,ev)
a=inputs()
a[2]["voxel_load"]["tau2_bulk_fv"]+=.01
stage["origin_claim_conflicts_with_actual"]=cli(a,ev)
stage["missing_g0_evidence"]=cli(control,None)
wrong_ev=copy.deepcopy(ev)
wrong_ev["c1r_roll"]["arm"]="w1f_m3_mu25_v0025_8c_s101"
stage["g0_wrong_role"]=cli(control,wrong_ev)
for key in ["missing_origin_parity","missing_c1r_roll","origin_claim_conflicts_with_actual","missing_g0_evidence","g0_wrong_role"]:
    assert stage[key]["rc"]==2
a=inputs()
a[3]=arm(3,tau2_g16=4.5)
stage["ten_pct_tie"]=cli(a,ev)
a[3]["tau2_geom16"]["tau2_geom16"]=4.50004
stage["ten_pct_scalar_only_change"]=cli(a,ev)
out["ten_pct_offset_oracle"]={"raw_10c":5,"raw_12c":4.5,"ratio":"0.1","expected_stage2_eligible":False}
a=inputs()
a[2]["tau2_geom16"]["offsets"]=[copy.deepcopy(a[2]["tau2_geom16"]["offsets"][0]) for _ in range(16)]
stage["all_16_offsets_at_origin"]=cli(a,ev)
a=inputs()
a[2]["tau2_geom16"]["c1r_roll"]["rel_tau2_raw"]=0.125
stage["new_arm_exact_with_residual_one_eighth"]=cli(a,ev)
bad_ev=copy.deepcopy(ev)
bad_ev["c1r_roll"]["rel_tau2_raw"]=0.125
stage["g0_exact_with_residual_one_eighth"]=cli(control,bad_ev)
a=inputs()
a[1]["phi_deformed_j_load"]=float(Decimal(str(a[0]["phi_deformed_j_load"]))+Decimal("0.02"))
stage["g0_sealed_comparison"]=cli(a,ev)
a[0]["phi_deformed_j_load"]=a[1]["phi_deformed_j_load"]
stage["g0_single_field_changed_same_evidence"]=cli(a,ev)
out["g0_comparison_values"]={"original_sealed_phi":original["phi_deformed_j_load"],"g1_phi":a[1]["phi_deformed_j_load"],"changed_g0_phi":a[0]["phi_deformed_j_load"]}
a=inputs()
del a[3]["tau2_geom16"]["offsets"][1]["phi_se_voxel"]
stage["missing_one_offset_phi"]=cli(a,ev)
a=inputs()
a[1]["p_top_at_target_gpa"]=0.33
a[0]["p_top_at_target_gpa"]=0.30
par=g._pair_pressure_parity(a[0],a[1])
out["exact_pressure_tie"]={"reasons":par[0],"max_rel":par[1]["p_top_at_target_rel_target"]}
a=inputs()
a[3]=arm(3,load_perc=False)
stage["six_case3_one_nonperc"]=cli(a,ev)
a[1]=arm(1,load_perc=False)
stage["six_case4_both_nonperc"]=cli(a,ev)
a[3]=arm(3,load_fv_conv=False)
stage["six_case5_nonperc_and_technical"]=cli(a,ev)
fake_0=arm(0,tau2_g16=5)
for role,name,func in [("qs","w1g_m3_mu25_v00125_10c_s101",g.evaluate_w1g_qs_10c),("shift","w1g_m3_mu25_v0025_10c_shxy",g.evaluate_w1g_shift_10c)]:
    observed=func(fake_0,make(name,tau2_g16=4.75),g0_evidence=ev)
    out[role+"_five_percent_tie"]={"mechanics":observed["mechanical_verdict"],"transport":observed["transport_verdict"]}
a=inputs()
stage["unreadable_declared_npz"]=cli(a,ev,bad_npz=True)
for wrong in [None, [], "x"]:
    aa=inputs()
    aa[3]=wrong
    obs=cli(aa,ev)
    assert obs["rc"]==2 and not obs["eligible"]
out["invalid_whole_receipt_types_rejected"]=3
print(json.dumps(out,indent=2,sort_keys=True))
