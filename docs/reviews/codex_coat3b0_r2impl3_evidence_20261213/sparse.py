"""Synthetic pressure, cohesion and deep-detail checks. Usage: python -B sparse.py TREE > sparse.json"""
import copy, sys, contextlib, io, json, math, tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'scripts'))
import test_coating_mpm_stage3b_r2 as test
r=test.r2
scale=r.cm.SIGMA_Y*r.cm.D_SE*3.
W=r.s3b.W_C309
arm='S3B0R2_C36_MU50_DT36_S202'
spec={s['arm_id']:s for s in r.build_stage3b0_r2_specs()}
suite=test._make_valid_3b0_r2_suite()
# Replace synthetic load columns with consistent constant pressure and direct DWELL observables.
for key,rec in suite.items():
    pn,dw,_,_=r.build_stage3b_r2_phases(spec[key]['dt_eff'])
    rec.update(I_pinch=pn[1]*pn[2]*.5,P_bar_W=.5,P_bar_W_half=.5,P_bar_W_double=.5,P_dwell=.5)
    for ph in (pn,dw):
        rec['blade_projection_diag'][ph[0]].update(n_jbn_positive=ph[1],max_jbn=ph[2]*scale*.5)
    n=dw[1]-(dw[1]//2)
    rec['dwell_second_half_diag']=dict(steps=n,jbn_sum=n*dw[2]*scale*.5)
    rec['adhesion'].update(active_coh_particles_max=0,w_ad=0.,w_star=0.,max_E_coh=0.)
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,allow_nan=False),encoding='utf8')
def run(rec,case):
    write(base/arm/'arm_receipt.json',rec)
    verify=r._verify_arm_spec_and_ledger_r2(rec,spec[arm],require_tcoh_20=False)
    with patch.object(r.cm,'load_engine',side_effect=RuntimeError('engine_block')) as engine:
        try:r._run_one_3b_r2_worker((spec[arm],str(base)))
        except RuntimeError as er: assert str(er)=='engine_block'
    rc=r.main(['--run-3b0-r2','--evaluate-only','--out',str(base),'--allow-no-git'])
    assert rc==0
    summary=json.loads((base/'stage3b0_r2_summary.json').read_bytes())
    expected=r.evaluate_stage3b0_r2_suite({**suite,arm:rec})
    ok=r.verify_stage3b0_r2_summary_consistency(summary,expected)['pass']
    with patch.object(r,'_run_one_3b_r2_worker',side_effect=RuntimeError('stop_at_dispatch')) as worker:
        child_rc=r.main(['--run-3b1-r2','--out',str(base),'--base-3b0-r2-dir',str(base),'--allow-no-git','--workers','1'])
    child=json.loads((base/'stage3b1_r2_summary.json').read_bytes())
    return dict(case=case,valid=verify['pass'],errors=verify['errors'],cache_reused=not engine.call_count,eval_verdict=summary['verdict'],gates=summary['gates'],consistent=ok,child_stub_calls=worker.call_count,child_rc=child_rc,child_reason=child['reason'])
def fresh():return copy.deepcopy(suite[arm])
pn,dw,_,_=r.build_stage3b_r2_phases(spec[arm]['dt_eff'])
dt=pn[2]; steps=pn[1]
dts=[dt]*steps
ps=[0.]*steps
ps[steps//2]=.5
a=fresh()
a['blade_projection_diag']['PINCH'].update(n_jbn_positive=1,max_jbn=.5*dt*scale)
a['I_pinch']=math.fsum(p*dt for p in ps)
windows={}
for name,width in [('P_bar_W',W),('P_bar_W_half',.5*W),('P_bar_W_double',2*W)]:
    a[name]=r.s3b.s2c._exact_pinch_window_stats(dts,ps,width)['max_p_blade_window_mean_over_sy']
    windows[name]=a[name]
    assert math.isclose(a[name]*width,a['I_pinch'],rel_tol=1e-11)
evidence=dict(steps=steps,dt=dt,W=W,Jmax=.5*dt*scale,k=1,I_pinch=a['I_pinch'],computed=windows,upper_by_impulse=a['I_pinch']/W,altered_P_bar_W=.5,exceedance=.5*W/a['I_pinch'])
with tempfile.TemporaryDirectory() as tmp,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()),patch.object(r,'run_stage3b_r2_cluster_arm',side_effect=AssertionError) as solver:
    base=Path(tmp)
    for key,rec in suite.items():write(base/key/'arm_receipt.json',rec)
    cases=[run(fresh(),'constant'),run(a,'one_pulse')]
    a['P_bar_W']=.5
    cases.append(run(a,'one_pulse_change_P_bar_W_only'))
    a=fresh()
    a['adhesion']['cum_D_coh']=1e-5
    a['ledger_summary']['cum_D_coh']=1e-5
    cases.append(run(a,'nonzero_D_both_views'))
    a['ledger_summary']['cum_D_coh']=0.
    cases.append(run(a,'nonzero_D_change_ledger_only'))
    for field in ['active_coh_particles_max','max_E_coh','w_ad']:
        a=fresh()
        a['adhesion'][field]=1 if field=='active_coh_particles_max' else 1e-5
        cases.append(run(a,'adhesion.'+field))
    a=fresh();a['dwell_second_half_diag']['jbn_sum']*=.99
    cases.append(run(a,'direct_dwell_disagreement'))
    a=fresh();a['per_disk_tail_active_coh_max'][0]=1
    cases.append(run(a,'tail_cohesion'))
    a=fresh();a['blade_projection_diag']['DWELL'].update(n_jbn_positive=0,max_jbn=0.)
    a['P_dwell']=a['dwell_second_half_diag']['jbn_sum']=0.
    cases.append(run(a,'zero_dwell_hold'))
    assert solver.call_count==0
def leaves(x,key=()):
    if isinstance(x,dict):
        for k,v in x.items():yield from leaves(v,key+(k,))
    elif isinstance(x,list) and x:
        for k,v in enumerate(x):yield from leaves(v,key+(k,))
    else:yield (key,x)
def checksummary(data):
    ref=r.evaluate_stage3b0_r2_suite(data)
    counts={}
    for p,v in leaves(ref['details']):
        altered=copy.deepcopy(ref)
        node=altered['details']
        for k in p[:-1]:node=node[k]
        node[p[-1]]=None if v is not None else 'null'
        ok=r.verify_stage3b0_r2_summary_consistency(altered,ref)['pass']
        assert not ok,p
        counts[p[0]]=counts.get(p[0],0)+1
    return dict(verdict=ref['verdict'],all_rejected=counts)
out=dict(production_calls=0,child_stub='raises at dispatch, 1 call denotes permission',id=arm,pulse=evidence,cases=cases,summary_mutations=[checksummary(suite),checksummary({**suite,arm:a})])
print(json.dumps(out,indent=2,allow_nan=False))
