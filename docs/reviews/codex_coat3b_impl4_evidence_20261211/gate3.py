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
    r.update(se_se_normal_mode="com_centerline",exited_disks={},sim_time=b.T_TOTAL_STAGE3B,tail_window_steps=math.ceil(b.TAIL_WINDOW_TIME/b.build_stage3b_phases(sp["dt_eff"])[-1][2]))
    r["ledger_summary"].update(max_registered_step_identity_rel_residual=2e-16,max_registered_cum_identity_rel_residual=2e-16,max_registered_identity_rel_residual=2e-16)
    r["per_disk_separation"]=[dict(disk_id=d,outcome_category=cat,separation_step=sp['planned_steps'],separation_time=r['sim_time'],separation_phase="HOLD_FREE",separation_ke=.000001,separation_com_v=[0.,.01]) if cat=="SEPARATED" else dict(disk_id=d,outcome_category=cat) for d,cat in enumerate(r["per_disk_categories"])]
    return r
a0={k:observation(v) for k,v in S0.items()}
a1={k:observation(v) for k,v in S1.items()}
report={"scope":"DEVELOPMENT_DATA_ONLY","synthetic_only":True,"production_steps":0,"probes":{}}
def check(label,expected,fun):
    try:
        ev=fun()
        json.dumps(ev,allow_nan=False)
        actual=ev["verdict"]
        row={"gates":ev.get("gates",{}),"reason":ev.get("reason")}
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
d1[low]["per_disk_separation"][0]={"disk_id":0,"outcome_category":"ATTACHED"}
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
calls=[]
class CallBlocked(RuntimeError): pass
def block(*a,**kw):
    calls.append("attempted_but_blocked")
    raise CallBlocked("solver execution forbidden")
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
    try:
        with contextlib.redirect_stdout(log):
            _,cached=b._run_one_3b_worker((S0[base_id],str(out)))
    except CallBlocked:
        cached={"steps_done":None}
    report["cache"]={"new_calls_blocked":len(calls),"skip_verified":"SKIP-VERIFIED" in log.getvalue(),"steps_done":cached["steps_done"],"planned":S0[base_id]["planned_steps"]}
    def evaluate(folder,stage):
        with contextlib.redirect_stdout(io.StringIO()):
            rc=b.main(["--evaluate-only","--run-"+stage,"--out",str(folder),"--base-3b0-dir",str(out),"--allow-no-git"])
        j=json.loads((folder/("stage"+stage+"_summary.json")).read_text(encoding="utf-8"))
        return {"rc":rc,"verdict":j["verdict"],"gates":j.get("gates",{}),"reason":j.get("reason")}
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
    def launch_check(folder):
        with patch.object(b,"_run_one_3b_worker",side_effect=block) as worker,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            try: code=b.main(["--run-3b1","--workers","1","--out",str(out1),"--base-3b0-dir",str(folder),"--allow-no-git"])
            except Exception as e: code=type(e).__name__
            return dict(rc=code,attempts=worker.call_count)
    sub=root/'subset'
    store({base_id:a0[base_id]},sub)
    report["cli_prereq"]={"convergence_failed":launch_check(out),"partial":launch_check(sub)}
    store(a0,out)
    report["cli_prereq"]["control_with_fake_worker"]=launch_check(out)
    with contextlib.redirect_stdout(io.StringIO()):
        _,valid=b._run_one_3b_worker((S0[base_id],str(out)))
    report["cache"]["control_steps"]=valid["steps_done"]
    for mut in ("null","bad_category","bad_status"):
        d=copy.deepcopy(a0)
        if mut=="null":d[base_id]=None
        if mut=="bad_category":d[base_id]["per_disk_categories"][0]={}
        if mut=="bad_status":d[base_id]["status"]=[]
        fn=out/'stage3b0_summary.json'
        if fn.exists():fn.unlink()
        store(d,out)
        try:obs=evaluate(out,"3b0")
        except Exception as e:obs=type(e).__name__
        report["evaluate_only"][mut]={"outcome":obs,"published":fn.exists()}
    report["extra"]={}
    def replay(label,dx,expected,which=base_id):
        store(dx,out)
        with contextlib.redirect_stdout(io.StringIO()) as lg:
            try: b._run_one_3b_worker((S0[which],str(out)))
            except CallBlocked: pass
        try: result=evaluate(out,"3b0")["verdict"]
        except Exception as e: result=type(e).__name__
        report["extra"][label]={"expected":expected,"observed":result,"cache_skip":"SKIP-VERIFIED" in lg.getvalue()}
    ex=copy.deepcopy(a0)
    rr=ex[base_id]
    last=rr["steps_done"]
    rr.update(n_separated=6,n_domain_exit=1)
    rr["per_disk_categories"][6]="DOMAIN_EXIT"
    rr["exited_disks"]={"6":dict(disk_id=6,exit_step=last,exit_phase="HOLD_FREE",exit_time=rr["sim_time"],com_v=[.01,.02],ke_trans_d=3e-7,ke_affine_d=1e-7,ke_apic_d=4e-7,u_el_d=1e-7,e_coh_d=0.,delta_e_exit_d=5e-7)}
    rr["ledger_summary"]["cum_E_exit"]=5e-7
    rr["per_disk_separation"][6]=dict(disk_id=6,outcome_category="DOMAIN_EXIT",exit_step=last,exit_phase="HOLD_FREE")
    replay("positive_exit",ex,"3B0_PASS")
    for key,val in [("exit_time",...),("com_v",...),("exit_time",-1.0),("com_v",["unknown",None]),("exit_phase","PINCH"),("exit_step",last+1),("ke_apic_d",8e-7)]:
        dd=copy.deepcopy(ex); z=dd[base_id]["exited_disks"]["6"]
        if val is ...: del z[key]
        else: z[key]=val
        replay(("delete_" if val is ... else "wrong_")+key,dd,"3B0_HOLD")
    dd=copy.deepcopy(ex)
    dd[base_id]["exited_disks"]["6"]["exit_step"]=dd[base_id]["per_disk_separation"][6]["exit_step"]=1
    replay("step_one_is_not_hold_free",dd,"3B0_HOLD")
    dd=copy.deepcopy(ex)
    dd[base_id]["per_disk_separation"][6]["exit_phase"]="PINCH"
    replay("conflicting_exit_phase",dd,"3B0_HOLD")
    for key,val in [("separation_time",-1.),("separation_step",last+1),("separation_com_v",None)]:
        dd=copy.deepcopy(ex)
        dd[base_id]["per_disk_separation"][0][key]=val
        replay("wrong_"+key,dd,"3B0_HOLD")
    for k in ("W_half","W","W_double"):
        for which in a0:
            d=copy.deepcopy(a0)
            del d[which]["P_bar_"+k]
            report["extra"]["window_delete_"+k+"_"+which]={"observed":b.evaluate_stage3b0_suite(d)["verdict"],"expected":"3B0_HOLD"}
    for val in [.94999,0.0]:
        dd=copy.deepcopy(a0)
        if val:
            for r in dd.values():r["I_pinch"]=val
            dd[fine]["I_pinch"]=1.0
        else:dd[fine]["I_pinch"]=0.
        replay("boundary_"+str(val),dd,"3B0_HOLD")
    for val in (1e-12,1.001e-12,-1.0):
        dd=copy.deepcopy(a0)
        dd[base_id]["ledger_summary"]["max_registered_identity_rel_residual"]=val
        replay("registered_"+str(val),dd,"3B0_PASS" if val==1e-12 else "3B0_HOLD")
    for mut in ("null","bad_category","bad_status"):
        store(a0,out)
        assert evaluate(out,"3b0")["verdict"]=="3B0_PASS"
        old=(out/"stage3b0_summary.json").read_bytes()
        dd=copy.deepcopy(a0)
        if mut=="null": dd[base_id]=None
        if mut=="bad_category":dd[base_id]["per_disk_categories"][0]={}
        if mut=="bad_status":dd[base_id]["status"]=[]
        store(dd,out)
        try:obs=evaluate(out,"3b0")["verdict"]
        except Exception as e:obs=type(e).__name__
        report["extra"]["stale_"+mut]={"observed":obs,"expected":"3B0_HOLD","previous_pass_unchanged":old==(out/"stage3b0_summary.json").read_bytes()}
    # C1: old gate_recheck with one valid exit, seven exits, type and exact time adversarial tests.
    last_dt=b.build_stage3b_phases(S0[base_id]["dt_eff"])[-1][2]
    report['clock']={'step':last,'dt':last_dt,'time':rr['sim_time'],'recomputed_with_accumulation':sum(q for ph,n,q,vx,vy in b.build_stage3b_phases(S0[base_id]['dt_eff']) for _ in range(n))}
    allout=copy.deepcopy(ex)
    ra=allout[base_id]
    ra.update(n_separated=0,n_domain_exit=7,status="COMPLETE_ALL_EXITED",per_disk_categories=["DOMAIN_EXIT"]*7)
    ra["exited_disks"]={str(i):dict(rr["exited_disks"]["6"],disk_id=i) for i in range(7)}
    ra["per_disk_separation"]=[dict(rr["per_disk_separation"][6],disk_id=i) for i in range(7)]
    ra['ledger_summary']['cum_E_exit']=7*5e-7
    replay("all_exit",allout,"3B0_PASS")
    for field in ('ke_trans_d','ke_affine_d','ke_apic_d','u_el_d','e_coh_d','delta_e_exit_d'):
        for val,kind in [(None,'null'),(True,'bool'),(-1.,'neg')]:
            d=copy.deepcopy(ex)
            d[base_id]['exited_disks']['6'][field]=val
            replay("invalid_"+field+"_"+kind,d,"3B0_HOLD")
    for what in ('exit','separation'):
        for field,val in [('entry',None),('entry',True),('v',[.01,True]),('v',[.01]),('v',['0.01',0.02]),('time',-1.0),('time',True)]:
            d=copy.deepcopy(ex)
            cd=d[base_id]
            events,key=(cd['exited_disks'],'6') if what=='exit' else (cd['per_disk_separation'],0)
            if field=='entry':events[key]=val
            else:events[key][(what+'_time') if field=='time' else ('com_v' if what=='exit' else 'separation_com_v')]=val
            replay(what+'_'+field+'_'+str(val),d,'3B0_HOLD')
        for frac in (0,0.2,0.249,0.251,1):
            d=copy.deepcopy(ex)
            cd=d[base_id]
            event=cd['exited_disks']['6'] if what=='exit' else cd['per_disk_separation'][0]
            event[what+'_time']-=frac*last_dt
            replay(what+'_same_phase_time_minus_'+str(frac)+'dt',d,'3B0_HOLD' if frac else '3B0_PASS')
    # C2: seed a real prior pass for each mutation, intercept all actual dispatch.
    report['publication']={}
    for case in ('corrupt_json','missing_arm','base_eval_exception','base_worker_exception','sweep_worker_exception',
                 'sweep_eval_exception','sweep_prereq_failure','sweep_prereq_overflow','sweep_prereq_exception',
                 'base_bad_lock','sweep_bad_lock'):
        is1=case.startswith('sweep')
        stage='3b1' if is1 else '3b0'
        target=out1 if is1 else out
        published=target/('stage'+stage+'_summary.json')
        store(a0,out);store(a1,out1)
        assert evaluate(target,stage)['verdict']==stage.upper()+'_PASS'
        prev=published.read_bytes()
        path=out/base_id/'arm_receipt.json'
        if case=='corrupt_json':path.write_text('{"status":')
        if case=='missing_arm':path.unlink()
        if case=='sweep_prereq_failure':
            d=copy.deepcopy(a0);d[fine]['I_pinch']=2.;store(d,out)
        if case=='sweep_prereq_overflow':
            d=copy.deepcopy(a0);d[base_id]['per_disk_separation'][0]['separation_com_v'][0]=10**310;store(d,out)
        with contextlib.ExitStack() as stack:
            worker=stack.enter_context(patch.object(b,'_run_one_3b_worker',side_effect=block))
            if case in ('base_eval_exception','sweep_prereq_exception'):
                stack.enter_context(patch.object(b,'evaluate_stage3b0_suite',side_effect=ValueError('synthetic')))
            if case=='sweep_eval_exception':
                stack.enter_context(patch.object(b,'evaluate_stage3b1_suite',side_effect=ValueError('synthetic')))
            if case.endswith('bad_lock'):
                stack.enter_context(patch.object(b,'LOCKED_STAGE3A_SHA256','0'*64))
            args=['--run-'+stage,'--workers','1','--out',str(target),'--base-3b0-dir',str(out),'--allow-no-git']
            if not ('worker' in case or 'prereq' in case): args.append('--evaluate-only')
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                try: rc=b.main(args)
                except Exception as exc:rc=type(exc).__name__
            after=json.loads(published.read_bytes())
            report['publication'][case]={'rc':rc,'verdict':after['verdict'],'reason':after.get('reason'),'worker_calls':worker.call_count,'prior_pass_retained':prev==published.read_bytes()}
    report['clock']['max_sequential_float_error_by_arm']={}
    for arm,sp in S0.items():
        sequential=0.0
        previous=0.0
        maximum=0.0
        for phase,n,dt,vx,vy in b.build_stage3b_phases(sp['dt_eff']):
            for i in range(1,n+1):
                sequential+=dt
                if phase in ('RELEASE','HOLD_FREE'):
                    maximum=max(maximum,abs(sequential-(previous+i*dt)))
            previous+=n*dt
        report['clock']['max_sequential_float_error_by_arm'][arm]=maximum
    for path,mut in [('exit','exit_time'),('separation','separation_time'),('exit','exit_step'),('separation','separation_step')]:
        d=copy.deepcopy(ex)
        cd=d[base_id]
        event=cd['exited_disks']['6'] if path=='exit' else cd['per_disk_separation'][0]
        event[mut]=str(event[mut])
        replay('as_string_'+mut,d,'3B0_HOLD')
    for path in ('exit','separation'):
        d=copy.deepcopy(ex)
        cd=d[base_id]
        event=cd['exited_disks']['6'] if path=='exit' else cd['per_disk_separation'][0]
        event[path+'_time']-=0.2*last_dt
        report['clock']['example_time']=event[path+'_time']
    for key in ('max_registered_step_identity_rel_residual','max_registered_cum_identity_rel_residual'):
        for val in (-1.,1.e-12,1.001e-12):
            d=copy.deepcopy(ex)
            ls=d[base_id]['ledger_summary']
            ls[key]=val
            ls['max_registered_identity_rel_residual']=max(val,2e-16)
            replay(key+'_'+str(val),d,'3B0_PASS' if val==1.e-12 else '3B0_HOLD')
    d=copy.deepcopy(ex)
    d[base_id]['ledger_summary']['max_registered_identity_rel_residual']=9e-13
    replay('aggregate_larger_than_both_components',d,'3B0_HOLD')
    d=copy.deepcopy(ex)
    d[base_id]['ledger_summary']['max_registered_step_identity_rel_residual']=8.e-16
    replay('aggregate_smaller_than_one_component',d,'3B0_HOLD')
# Algebraic IM-03 counterexample: accumulated work 1e-4 before a zero-work step.
e0=0.;wb=1e-4;e_before=wb;e_after=e_before+6e-17;step_work=0.
escale=max(e0,7*b.cm.U_REF)
err=abs(e_after-e_before-step_work)
reg_step=err/max(escale,abs(step_work))
old_step=err/(abs(e_after)+abs(e_before)+abs(step_work))
reg_cum=abs(e_after-e0-wb)/max(escale,abs(wb))
ls=copy.deepcopy(a0[base_id]["ledger_summary"])
ls.update(max_w_b=wb,max_Pi=err,max_identity_rel_residual=old_step,max_registered_identity_rel_residual=reg_step,max_registered_step_identity_rel_residual=reg_step,max_registered_cum_identity_rel_residual=reg_cum,
          max_step_identity_rel_residual=old_step,max_cum_identity_rel_residual=old_step,cum_D_xfer=0.,cum_D_pl=0.,cum_D_coh=0.)
report["step_counterexample"]=dict(scope="arithmetic_only",pre_step_energy=e_before,post_step_energy=e_after,
                                e_scale=escale,step_work=step_work,cumulative_work=wb,legacy_step=old_step,
                                registered_cumulative=reg_cum,registered_step=reg_step,verified=b._verify_finite_gl(ls)["pass"])
# Only arithmetic and a stub, including the 36c geometry helper. No dry trajectory is run.
def short_read(*args,**kwargs):
    return dict(status="TIME_LIMIT",steps_done=1,ms_per_step=1.,I_pinch=0.,pinch_dwell_completed=False)
with patch.object(b,"run_stage3b_cluster_arm",side_effect=short_read) as mock:
    dry=b.run_stage3b_dry_timing(None)
    report["dry_stub"]={"fixture":short_read(),"probe_count":mock.call_count,"output":dry}
sys.stdout.buffer.write((json.dumps(report,allow_nan=False,sort_keys=True,indent=2)+"\n").encode())


