"""Local observables only. No solver or dispatch. Usage: python -B paired.py REVIEW_TREE"""
import copy, json, math,sys,tempfile,contextlib,io
from pathlib import Path
from unittest.mock import patch
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
import test_coating_mpm_stage3b_r2 as f
r=f.r2
arm='S3B0R2_C36_MU50_DT36_S202'
spec={s['arm_id']:s for s in r.build_stage3b0_r2_specs()}
suite=f._make_valid_3b0_r2_suite()
def phases(s):return r.build_stage3b_r2_phases(s['dt_eff'])
scale=r.cm.SIGMA_Y*r.cm.D_SE*3.0
for name,a in suite.items():
    pin,dwell,rel,hf=phases(spec[name])
    a.update(I_pinch=pin[1]*pin[2]*.5,P_bar_W=.5,P_bar_W_half=.5,P_bar_W_double=.5,P_dwell=.5)
    for phase in (pin,dwell):
        a['blade_projection_diag'][phase[0]].update(n_jbn_positive=phase[1],max_jbn=phase[2]*scale*.5)
src=suite[arm]
pn,dw,re,hf=phases(spec[arm])
den=scale*dw[2]
def new():return copy.deepcopy(src)
def evaluate(rec):
    ev=r.evaluate_stage3b0_r2_suite({**suite,arm:rec})
    return dict(accepted=ev['gates']['G3B0-R2-L'],verdict=ev['verdict'],summary_consistent=r.verify_stage3b0_r2_summary_consistency(ev,ev)['pass'])
def mutate(a,tag):
    d=a['blade_projection_diag']['DWELL']
    n_half=dw[1]-(dw[1]//2)
    lim=d['max_jbn']*min(1.,d['n_jbn_positive']/n_half)/den
    return dict(test=tag,P_dwell=a['P_dwell'],positive=d['n_jbn_positive'],max_jbn=d['max_jbn'],dwell_mean_bound=lim,**evaluate(a))
results=[mutate(new(),'constant_pressure_control')]
a=new()
a['blade_projection_diag']['DWELL'].update(n_jbn_positive=0,max_jbn=0.)
a['P_dwell']=0.
results.append(mutate(a,'zero_hold'))
a['P_dwell']=.5
results.append(mutate(a,'change_pressure_only'))
for label,positive,ratio in [('max_below_mean',dw[1],.8),('one_impulse',1,1)]:
    a=new()
    a['blade_projection_diag']['DWELL'].update(n_jbn_positive=positive,max_jbn=.5*den*ratio)
    results.append(mutate(a,label))
tail={}
for tag,field,value in [('cohesion','per_disk_tail_active_coh_max',[1]+[0]*6),('no_angle','bar_theta_react_total_deg',None),('n_missing','n_unobserved',None)]:
    a=new()
    if value is None:del a[field]
    else:a[field]=value
    tail[tag]=evaluate(a)
a=new()
a['adhesion']['enabled']=True
tail['wrong_enabled']=evaluate(a)
assert r.s3b.classify_disk_3cat(False,[0],[1])=='ATTACHED'
all_ex=[]
for n0 in [1,re[1],re[1]+1,re[1]+hf[1]]:
    a=new()
    step=pn[1]+dw[1]+n0
    t=pn[1]*pn[2]+dw[1]*dw[2]+min(n0,re[1])*re[2]+max(n0-re[1],0)*hf[2]
    end='RELEASE' if n0<=re[1] else 'HOLD_FREE'
    a.update(n_separated=0,n_domain_exit=7,per_disk_categories=['DOMAIN_EXIT']*7,status='COMPLETE_ALL_EXITED')
    a['ledger_summary']['cum_E_exit']=7*3e-7
    for d in range(7):
        a['exited_disks'][str(d)]=dict(disk_id=d,exit_time=t,exit_phase=end,exit_step=step,com_v=[.01,0],ke_trans_d=1e-7,ke_affine_d=1e-7,ke_apic_d=2e-7,u_el_d=1e-7,e_coh_d=0.,delta_e_exit_d=3e-7)
        a['per_disk_separation'][d]=dict(disk_id=d,outcome_category='DOMAIN_EXIT',exit_step=step,exit_phase=end)
    diag=a['blade_projection_diag']
    diag['RELEASE'].update(steps=min(n0,re[1]),n_jbn_positive=1)
    diag['HOLD_FREE']['steps']=max(n0-re[1],0)
    case=dict(end=end,step=step,release_calls=diag['RELEASE']['steps'],hold_free_calls=diag['HOLD_FREE']['steps'],correct=evaluate(a))
    diag[end]['steps']-=1
    case['one_less']=evaluate(a)
    assert case['correct']['accepted'] and not case['one_less']['accepted']
    all_ex.append(case)
control=r.evaluate_stage3b0_r2_suite(suite)
assert control['verdict']=='3B0_R2_PASS'
checks=[]
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()),patch.object(r,'run_stage3b_r2_cluster_arm',side_effect=AssertionError) as solver:
    base=Path(tmp)
    for name,a in suite.items():
        (base/name).mkdir()
        (base/name/'arm_receipt.json').write_text(json.dumps(a),encoding='utf8')
    pub=base/'stage3b0_r2_summary.json'
    target=base/'stage3b1_r2_summary.json'
    txt=json.dumps(control)
    for label,val in [('missing',None),('malformed','{'),('duplicate','{"verdict":"3B0_R2_HOLD",'+txt[1:]),('explicit_hold',json.dumps({**control,'verdict':'3B0_R2_HOLD'})),('valid',txt)]:
        if val is not None:pub.write_text(val,encoding='utf8')
        target.write_text('{"verdict":"3B1_R2_PASS"}',encoding='utf8')
        with patch.object(r,'_run_one_3b_r2_worker',side_effect=RuntimeError('worker_stub')) as worker:
            rc=r.main(['--run-3b1-r2','--out',tmp,'--base-3b0-r2-dir',tmp,'--allow-no-git','--workers','1'])
        sm=json.loads(target.read_bytes())
        checks.append(dict(case=label,rc=rc,mock_entries=worker.call_count,reason=sm.get('reason'),verdict=sm['verdict']))
        assert worker.call_count==int(label=='valid') and sm['verdict']=='3B1_R2_HOLD'
    assert not solver.call_count
data=dict(input_kind='synthetic constant-pressure controls, not a physical trajectory',dt_dw=dw[2],load_divisor=den,dwell_samples=dw[1]-dw[1]//2,pressure=results,tail=tail,all_exit=all_ex,prereq=checks,solver_calls=0)
Path('paired.json').write_bytes((json.dumps(data,indent=2,allow_nan=False)+'\n').encode())
print(results,tail,checks)
