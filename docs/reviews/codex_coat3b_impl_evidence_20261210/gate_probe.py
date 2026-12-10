"""Synthetic only. Run from the pinned checkout root. No physical stepping."""
import contextlib, copy, io, json, math, sys, tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path.cwd() / "scripts"))
import coating_mpm_stage3b as b
import numpy as np

def specdict(items):
    return {sp["arm_id"]:sp for sp in items}
S0=specdict(b.build_stage3b0_specs())
S1=specdict(b.build_stage3b1_specs())
base_id="S3B0_C36_MU50_DT36_S202"
fine="S3B0_C36_MU50_DT36H_S202"
s1="S3B1_C36_MU50_W3e3_SC05_S202"
low="S3B1_C36_MU50_W3e4_SC05_S202"
def observation(sp):
    r={key:sp[key] for key in ("arm_id","registration","study_scope","mu","cells","seed","w_ad","sigma_c","w_star","contact_mode","dt_eff","dt_nominal")}
    n=int(sp["w_star"]>=0.001)
    r.update(label="DEVELOPMENT_DATA_ONLY",physics_result=False,stage3_go=False,three_dimensional_go=False,
        status="COMPLETE",pinch_dwell_completed=True,steps_done=sp["planned_steps"],sim_time=10.3794007586,
        min_j_bn=0.0,min_am_jn_node=0.0,I_pinch=1.,P_dwell=1.,P_bar_W=1.,P_bar_W_half=1.,P_bar_W_double=1.,
        L_c_jn_total=.1,L_c_theta_total=.2,e_tot_release_start_cluster=1.e-5,ke_release_start_cluster=2.e-7,
        n_attached=n,n_separated=7-n,n_domain_exit=0,per_disk_categories=["ATTACHED"]*n+["SEPARATED"]*(7-n),
        per_disk_tail_am_jn_max=[0.]*7,per_disk_tail_active_coh_max=[n]+[0]*6,exited_disks=[],
        bar_theta_react_total_deg=dict.fromkeys(["eps_half","eps","eps_double"],10.*n),
        theta_gap_total_deg={"eps":12.*n},adhesion={"n_sub":sp["n_sub"],"T_coh_over_dt_eff":sp["T_coh_over_dt_eff"],"cum_D_coh":1.e-8*n},
        ledger_summary={"max_w_b":1.e-4,"max_Pi":0.,"sum_pos_subproj":0.,"d_xfer_sign_ok":True,"d_pl_sign_ok":True,
           "d_coh_sign_ok":True,"max_identity_rel_residual":2.e-16,"cum_E_exit":0.,"cum_D_coh":1.e-8*n,"cum_D_pl":1.e-6,"cum_D_xfer":1.e-6})
    return r
a0={k:observation(v) for k,v in S0.items()}
a1={k:observation(v) for k,v in S1.items()}
report={"scope":"DEVELOPMENT_DATA_ONLY","synthetic_only":True,"production_steps":0,"probes":{}}
def check(label,expected,fun):
    try:
        ev=fun()
        json.dumps(ev,allow_nan=False)
        actual=ev["verdict"]
        row={"gates":ev["gates"]}
        if "cond_3b1b_w1e4_triggered" in ev:row["conditional"]=ev["cond_3b1b_w1e4_triggered"]
    except Exception as exc:
        actual=type(exc).__name__
        row={}
    report["probes"][label]={"expected":expected,"observed":actual,**row}
def q0(label,field,value,expected="3B0_HOLD",ledger=False):
    d=copy.deepcopy(a0)
    rec=d[base_id]["ledger_summary"] if ledger else d[base_id]
    if value is ...: del rec[field]
    else:rec[field]=value
    check(label,expected,lambda:b.evaluate_stage3b0_suite(d))
def q1(label,field,value,expected="3B1_HOLD",which=None,key=s1):
    d=copy.deepcopy(a1)
    rec=d[key][which] if which else d[key]
    if value is ...:del rec[field]
    else:rec[field]=value
    check(label,expected,lambda:b.evaluate_stage3b1_suite(d,a0))
check("control0","3B0_PASS",lambda:b.evaluate_stage3b0_suite(a0))
check("control1","3B1_PASS",lambda:b.evaluate_stage3b1_suite(a1,a0))
for k,v,tag in [("sum_pos_subproj",5e-14,"strict_zero"),("d_pl_sign_ok","false","string_false"),
                ("d_xfer_sign_ok",float("nan"),"nan_flag"),("d_xfer_sign_ok",...,"missing_flag"),
                ("cum_D_coh",None,"null_cohesive_term"),("cum_E_exit",...,"missing_exit_energy"),
                ("cum_D_xfer",-1.0,"contradictory_transfer_sign"),("max_identity_rel_residual",float("nan"),"nan_residual")]:
    q0("base_"+tag,k,v,ledger=True)
q0("base_incomplete","steps_done",1)
q0("base_wrong_id","arm_id",fine)
q0("base_wrong_label","physics_result",True)
q0("base_no_window_report","P_bar_W_half",None)
q0("base_contradictory_exit","status","COMPLETE_ALL_EXITED")
q0("base_badstatus","status","TIME_LIMIT")
q0("base_unknown_category","per_disk_categories",["X"]*7)
q0("base_unhashable_category","per_disk_categories",[{}]+["SEPARATED"]*6)
q0("base_missing_attachment","n_attached",None)
q0("base_nonzero_tail","per_disk_tail_am_jn_max",[.1]+[0.]*6)
q0("base_bad_convergence","I_pinch",1.051)
for v in (0.95,1.05,1.050000001):
    t=copy.deepcopy(a0)
    for r in t.values():r["I_pinch"]=v
    t[fine]["I_pinch"]=1.0
    check("decimal_tie_"+str(v),"3B0_PASS" if v<=1.05 else "3B0_HOLD",lambda:b.evaluate_stage3b0_suite(t))
d=copy.deepcopy(a0)
d[base_id]=None
check("base_receipt_null","3B0_HOLD",lambda:b.evaluate_stage3b0_suite(d))
d=copy.deepcopy(a0)
d[fine]["I_pinch"]=2.
check("only_convergence_bad","3B0_HOLD",lambda:b.evaluate_stage3b0_suite(d))
check("chain_prior_failed_convergence","3B1_HOLD",lambda:b.evaluate_stage3b1_suite(a1,d))
check("chain_prior_one_receipt","3B1_HOLD",lambda:b.evaluate_stage3b1_suite(a1,{base_id:a0[base_id]}))
q1("sweep_missing_Dcoh","cum_D_coh",...,which="ledger_summary")
q1("sweep_negative_Dcoh","cum_D_coh",-1.,which="ledger_summary")
q1("sweep_nan_sign","d_coh_sign_ok",float("nan"),which="ledger_summary")
q1("sweep_nan_mu","mu",float("nan"))
q1("sweep_Tcoh_below","T_coh_over_dt_eff",19.9,which="adhesion")
q1("sweep_Tcoh_subtol","T_coh_over_dt_eff",19.9999999999995,which="adhesion")
q1("sweep_Tcoh_tie","T_coh_over_dt_eff",20.,"3B1_PASS",which="adhesion")
q1("sweep_theta_nan","eps",float("nan"),which="bar_theta_react_total_deg")
q1("sweep_theta_signed","eps",-0.5,which="bar_theta_react_total_deg",key=low)
q1("sweep_theta_360plus","eps",361.,which="bar_theta_react_total_deg",key="S3B1_C36_MU50_W3e2_SC05_S202")
q1("sweep_strict_minus_one","eps",9.,"3B1_PASS",which="bar_theta_react_total_deg")
q1("sweep_below_minus_one","eps",8.999999,which="bar_theta_react_total_deg")
q1("sweep_sigma_3","eps",13.,"3B1_PASS",which="bar_theta_react_total_deg",key="S3B1_C36_MU50_W3e3_SC10_S202")
q1("sweep_sigma_above_3","eps",13.001,which="bar_theta_react_total_deg",key="S3B1_C36_MU50_W3e3_SC10_S202")
q1("sweep_dt_above_3","eps",13.001,which="bar_theta_react_total_deg",key=s1+"_DT2")
d1=copy.deepcopy(a1)
d1[low].update(n_attached=1,n_separated=6,per_disk_categories=["ATTACHED"]+["SEPARATED"]*6,per_disk_tail_active_coh_max=[1]+[0]*6)
check("conditional_expected_true","3B1_PASS",lambda:b.evaluate_stage3b1_suite(d1,a0))
report["omega"]={"trigger_default":b.evaluate_stage3b1_suite(a1,a0)["cond_3b1b_w1e4_triggered"],"conditional_spec_count":len(b.build_stage3b1_specs(include_cond_w1e4=True))}
degrees={"seam":[179.5,-179.5],"two_islands":[0.,1.,10.,11.],"full_circle":list(range(360)),"singleton":[0.],"nonfinite":[float("nan"),0.]}
report["angles_deg"]={k:b.compute_occupied_angular_coverage_deg(np.radians(v),gap_rad=math.radians(2.)) for k,v in degrees.items()}
report["windows"]={}
for k in (.5,1.,2.):
    w=k*b.W_C309
    val=b.s2c._exact_pinch_window_stats([1.,.3,1.],[0,2.,0],w)["max_p_blade_window_mean_over_sy"]
    report["windows"][str(k)]={"W":w,"got":val,"analytic":2*min(.3,w)/w}
report["normalization"]=b.cm.SIGMA_Y*b.cm.D_SE*3.
report["lambda_example"]=b.evaluate_stage3b1_suite(a1,a0)["details"]["lambda_dual"][s1]
def nodal(deg,weights):
    ph=np.radians(np.array(deg))
    xy=b.AM_CENTER + b.cm.R_AM*np.column_stack((np.sin(ph),np.cos(ph)))
    return b.cm.compute_lc_jn(xy,np.array(weights,dtype=float),b.AM_CENTER,b.cm.R_AM)
report["contact_length_example"]={"same_final_frame":nodal([0.,1.],[1.,1.]),"earlier_plus_final":nodal([-2.,0.,1.],[1.,1.,1.])}
report["classification"]={"empty_tail":b.classify_disk_3cat(False,[],[]),"nan_tail":b.classify_disk_3cat(False,[float("nan")],[0]),"point":b.classify_disk_3cat(False,[1.],[0])}
def block(*a,**kw):
    raise RuntimeError("solver execution forbidden")
with tempfile.TemporaryDirectory() as td,patch.object(b,"_run_multifield_7disk_core",block),patch.object(b,"run_stage3b_cluster_arm",block):
    root=Path(td)
    d=copy.deepcopy(a0)
    d[base_id]["steps_done"]=1
    out=root/"a"; out1=root/"b"
    def store(rows,folder):
        for k,v in rows.items():
            p=folder/k/"arm_receipt.json"
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(json.dumps(v,allow_nan=False),encoding="utf-8")
    store(d,out)
    log=io.StringIO()
    with contextlib.redirect_stdout(log):
        _,cached=b._run_one_3b_worker((S0[base_id],str(out)))
    report["cache"]={"skip_verified":"SKIP-VERIFIED" in log.getvalue(),"steps_done":cached["steps_done"],"planned":S0[base_id]["planned_steps"]}
    def evaluate(folder,stage):
        with contextlib.redirect_stdout(io.StringIO()):
            rc=b.main(["--evaluate-only","--run-"+stage,"--out",str(folder),"--base-3b0-dir",str(out),"--allow-no-git"])
        j=json.loads((folder/("stage"+stage+"_summary.json")).read_text(encoding="utf-8"))
        return {"rc":rc,"verdict":j["verdict"],"gates":j["gates"]}
    report["evaluate_only"]={"truncated_cache":evaluate(out,"3b0")}
    d=copy.deepcopy(a0)
    d[base_id]["ledger_summary"]["sum_pos_subproj"]=5.e-14
    store(d,out)
    report["evaluate_only"]["positive_projection"]=evaluate(out,"3b0")
    d=copy.deepcopy(a0)
    d[fine]["I_pinch"]=2.
    store(d,out);store(a1,out1)
    report["evaluate_only"]["prior"]=evaluate(out,"3b0")
    report["evaluate_only"]["next"]=evaluate(out1,"3b1")
# Only arithmetic and a stub, including the 36c geometry helper. No dry trajectory is run.
def short_read(*args,**kwargs):
    return dict(status="TIME_LIMIT",steps_done=1,ms_per_step=1.,I_pinch=0.,pinch_dwell_completed=False)
with patch.object(b,"run_stage3b_cluster_arm",side_effect=short_read) as mock:
    dry=b.run_stage3b_dry_timing(None)
    report["dry_stub"]={"fixture":short_read(),"probe_count":mock.call_count,"output":dry}
sys.stdout.buffer.write((json.dumps(report,allow_nan=False,sort_keys=True,indent=2)+"\n").encode())
