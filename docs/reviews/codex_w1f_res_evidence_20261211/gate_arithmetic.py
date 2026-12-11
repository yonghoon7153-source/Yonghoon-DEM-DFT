"""From the reviewed checkout: python -B gate_arithmetic.py (standard library)."""
from pathlib import Path
from decimal import Decimal
from statistics import fmean, stdev
from math import exp, log, log2, isclose, fsum
import hashlib
import json

root=Path("docs/data/suyoung_3d_wave1f_20261211")
returns=root/"return_402802/out"
load=lambda p: json.loads(p.read_bytes())
D=lambda v: Decimal(str(v))
arms=[
 "w1f_gpu_bitcheck_legacy_8c_s101","w1f_m3_mu25_v0025_8c_s101","w1f_m3_mu25_v00125_8c_s101",
 "w1f_m3_mu25_v0025_10c_s101","w1f_m3_mu25_v0025_8c_shxy","w1f_m3_mu25_v0025_8c_s202",
 "w1f_m3_mu25_v0025_8c_s303","w1f_m3_mu25_v0025_6c_s101","w1f_m3_mu00_v0025_8c_s101"]
priorpath=Path("docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md")
fields=("p_top_at_target","p_bot_at_target","p_top_hold_last25","p_bot_hold_last25")
recs=[load(returns/(a+".json")) for a in arms]
off=load(root/"tau2_geom16_all8.json")
tau={}
valid={}
for arm in off["results"]:
    rows=arm["tau2_geom16"]["offsets"]
    valid[arm["arm"]]=len(rows)==16 and len({(r["ox_dx"],r["oy_dx"]) for r in rows})==16 and all(
        r["fv_converged"] is True and r["se_percolating"] is True and r["sigma_se_rel_fv"]>0 and r["tau2_bulk_fv"]>0 for r in rows)
    tau[arm["arm"]]=exp(fmean([log(r["tau2_bulk_fv"]) for r in rows]))
assert len(tau)==8 and all(valid.values())

def read(k,i):
    return tau[arms[i]] if k=="tau2_geom16" else recs[i][k]
def difference(k,i,j):
    return float(abs(D(read(k,i))-D(read(k,j))))
def relative(k,i,j):
    return float(abs(D(read(k,i))-D(read(k,j)))/max(D(read(k,i)),D(read(k,j))))

qc={}
mech={}
technical={}
for i,r in enumerate(recs):
    assert r["name"]==arms[i] and r["label"]=="DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014"
    assert all(r[k] is False for k in ("physics_result","stage3_go","three_dimensional_go"))
    assert r["status"]=="AM_3WAY_PASS" and all(v is True for v in r["verdict"].values())
    assert r["recontact_event_count"]==r["nonfinite_count"]==0 and r["recontact_after_detach"] is False
    assert r["seed"]=={5:202,6:303}.get(i,101) and r["cells_per_d_se"]=={3:10,7:6}.get(i,8)
    assert r["mu_am_se"]==(0 if i==8 else .25) and r["platen_mach"]==(.00125 if i==2 else .0025)
    assert r["grid_origin_shift_dx"]==([.125,.125,0] if i==4 else [0,0,0])
    assert r["box_um"]==[20,20,18] and (r["am_model"],r["n_am"],r["n_se"],r["n_fields"],r["target_gpa"])==("full_mpm",16,2555,12,.30)
    technical[i]=True
    if i==0:continue
    assert r["bc_fix_generation"]=="w1f_route_ii_bc_v2"
    assert (r["floor_bc"],r["lid_bc"],r["lid_control"],r["lid_slow_trigger_frac"],r["lid_slow_factor"],r["lid_servo_kp"])==("k_floor","linear","two_stage_servo",.75,.25,.5)
    assert r.get("lid_ramp_cells") is None and r["floor_plane_k"]==r["cells_per_d_se"]//2 and r["floor_plane_box"]==r["z_floor_box"]
    assert r["voxel_load"]["downsample_used"]==1 and r["voxel_load"]["se_grain_ids_valid"] is True and r["voxel_load"]["fv_converged"] is True
    p={f+"_gpa":difference_p for f in fields for difference_p in [float(abs(D(r[f+"_gpa"])-D(".30"))/D(".30"))]}
    stage=[s for s in r["trace"] if s["phase"]=="hold_servo"]
    ts=[s for s in r["trace"] if s["phase"]=="load_target"][-1]
    assert ts["p_top_gpa"]==r["p_top_at_target_gpa"] and ts["p_bot_gpa"]==r["p_bot_at_target_gpa"]
    z=[ts["z_lid_um"]]+[s["z_lid_um"] for s in stage]
    lx,ly,_=r["box_um"]
    wh=fsum((a-b)/lx*ly/lx*s["p_top_gpa"] for a,b,s in zip(z,z[1:],stage))
    qc[i]=dict(p_target_rel_devs=p,w_ext_hold_est=wh,w_ext_hold_over_load=wh/r["w_ext_load"],hold_servo_max_abs_v_over_vslow=r["hold_servo_max_abs_v_over_vslow"])
    mech[i]=r["reached_target"] is True and max(p.values())<.15 and all(0<=r[k]<.01 for k in ("ke_am_over_wext_target","ke_se_over_wext_target"))

def pair(i,j):
    out={k+"_rel_target":float(abs(D(recs[i][k+"_gpa"])-D(recs[j][k+"_gpa"]))/D(".30")) for k in fields}
    for ph in ["at_target","hold_last25"]:
        avg=[(D(recs[n]["p_top_"+ph+"_gpa"])+D(recs[n]["p_bot_"+ph+"_gpa"]))/2 for n in (i,j)]
        out["p_mean_"+ph+"_rel_target"]=float(abs(avg[0]-avg[1])/D(".30"))
    return out

def deltas(i,j):
    return dict(d_phi_deformed_j_load=difference("phi_deformed_j_load",i,j),d_f_am_top_hold_end=difference("f_am_top_hold_end",i,j),rel_tau2_geom16=relative("tau2_geom16",i,j))
def verdict(condition):
    return "GO" if condition else "SCIENTIFIC_HOLD"
qs=deltas(1,2)
a,b=(recs[n] for n in (1,2))
for col,name in [("v_wall","v_wall_ratio"),("lid_v_slow","v_slow_ratio")]:
    qs[name]=b[col]/a[col]
    assert .49<=qs[name]<=.51
qs["t_hold_phys_rel_diff"]=abs(a["t_hold_phys"]-b["t_hold_phys"])/a["t_hold_phys"]
assert qs["t_hold_phys_rel_diff"]<=.005 and all(recs[n]["pack_sha256"]==a["pack_sha256"] for n in (2,3,4,7))
for component in ["am","se"]:
    k="ke_"+component
    q=a[k+"_over_wext_target"]/b[k+"_over_wext_target"]
    qs[k+"_reduction_ratio"]=q
    qs[k+"_speed_exponent"]=log2(q)
qs["ke_sliding_mixed_flag"]=min(qs["ke_am_reduction_ratio"],qs["ke_se_reduction_ratio"])<3
def pass_pair(d,par,dp,df):
    return max(par.values())<.10 and d["d_phi_deformed_j_load"]<dp and d["d_f_am_top_hold_end"]<df
par=pair(1,2)
Q={"mechanical_verdict":verdict(mech[1] and mech[2] and pass_pair(qs,par,.01,.05)),"transport_verdict":verdict(qs["rel_tau2_geom16"]<.05),"primary":qs,"secondary":{"phi_at_target_diff":difference("phi_at_target",1,2),"f_am_top_at_target_diff":difference("f_am_top_at_target",1,2)},"pair_pressure_parity":par,"qc":{"arm1":qc[1],"arm2":qc[2]}}
ref,shift=deltas(1,3),deltas(1,4)
pairs=[pair(1,3),pair(1,4)]
ref["pair_pressure_parity"]=pairs[0]
shift["pair_pressure_parity"]=pairs[1]
ratio={k:difference(k,7,1)/difference(k,1,3) for k in ("tau2_geom16","phi_deformed_j_load","f_am_top_hold_end")}
shift["abs_dh_over_dx8"]=difference("z_lid_load_target_um",1,4)/a["dx_um"]
shift["shift_dx_diag_flag"]=shift["d_phi_deformed_j_load"]>=.005 and .35<=shift["abs_dh_over_dx8"]<=.65
G={"mechanical_verdict":verdict(all(mech[i] for i in (1,3,4)) and pass_pair(ref,pairs[0],.01,.05) and pass_pair(shift,pairs[1],.005,.03)),
   "transport_verdict":verdict(ref["rel_tau2_geom16"]<.10 and shift["rel_tau2_geom16"]<.05),
   "refinement":ref,"shift_xy_0125":shift,"report_only_6c_R":ratio,"z_alignment_tested":False}
z=(1,5,6)
packs=len({recs[n]["pack_sha256"] for n in z})
assert packs==3 and [recs[i]["seed"] for i in z]==[101,202,303]
P={"arm%d_arm%d"%(i,j):pair(i,j) for i,j in ((1,5),(1,6),(5,6))}
stats={}
for k in ["phi_deformed_j_load","phi_at_target","f_am_top_hold_end","f_am_top_at_target","p_top_hold_last25_gpa","p_bot_hold_last25_gpa","tau2_geom16"]:
    vec=[read(k,i) for i in z]
    stats[k]={"mean":fmean(vec),"sd":stdev(vec),"cv_pct":100*stdev(vec)/fmean(vec)}
L=[log(read("tau2_geom16",i)) for i in z]
stats.update(tau2_log_mean=fmean(L),tau2_log_sd=stdev(L),tau2_geom_mean=exp(fmean(L)),tau2_geom_sd_factor=exp(stdev(L)))
S={"mechanical_verdict":verdict(all(mech[i] for i in z) and all(max(v.values())<.10 for v in P.values())),
   "transport_verdict":verdict(all(valid[arms[i]] for i in z)),"n_distinct_packs":packs,"stats":stats,"pair_pressure_parities":P}
record={"preregistration":priorpath.as_posix(),"prereg_sha256":hashlib.sha256(priorpath.read_bytes()).hexdigest(),"independent_gates":{"qs":Q,"grid_shift":G,"seeds":S},"all_arm_qc":qc,"mech_pass_by_arm":mech,"technical_identity_by_arm":technical,
"registered_thresholds":{"qs_phi_f_tau":[.01,.05,.05],"refinement_phi_f_tau":[.01,.05,.10],"shift_phi_f_tau":[.005,.03,.05],"pressure_arm_pair":[.15,.10],"ke_max_exclusive":.01,"speed_inclusive":[.49,.51],"hold_relative_max_inclusive":.005}}
record["compared_leaves"]={}
def compare(observed,expected,path,rows):
    if isinstance(observed,dict):
        for k,v in observed.items():compare(v,expected[k],path+"."+k,rows)
    elif type(observed) in (float,int):
        assert type(expected) in (float,int) and isclose(observed,expected,rel_tol=5e-14,abs_tol=1e-14),(path,observed,expected)
        rows.append((path,abs(observed-expected)))
    else:
        assert type(observed)==type(expected) and observed==expected,(path,observed,expected)
        rows.append((path,0.))
for tag,result in record["independent_gates"].items():
    rows=[]
    compare(result,load(root/("eval_w1f_"+tag+".json")),tag,rows)
    record["compared_leaves"][tag]={"count":len(rows),"max_abs_difference":max(d for _,d in rows)}
record["hold_over_load_range"]= [fun(q["w_ext_hold_over_load"] for q in qc.values()) for fun in (min,max)]
assert len(qc)==8 and all(mech.values())
print(json.dumps(record,indent=2,sort_keys=True,allow_nan=False))