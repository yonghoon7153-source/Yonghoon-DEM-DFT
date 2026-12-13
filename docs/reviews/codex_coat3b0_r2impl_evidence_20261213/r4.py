"""Local approved short diagnostic only. No actual arm. Synthetic failures and budget edges."""
from pathlib import Path
from unittest.mock import patch
import contextlib,io,sys,math,json,copy,os
for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[name]='1'
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
import coating_mpm_stage3b_r2 as r
def action(arg):
    assert arg in ('--dry-bench','--check-3b0-r2','--check-3b1-r2')
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc=r.main([arg])
    return rc,json.loads(buf.getvalue())
def store():
    Path("r4.json").write_bytes((json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode())
rc0,c0=action('--check-3b0-r2')
rc1,c1=action('--check-3b1-r2')
assert (rc0,rc1)==(0,0) and c0['n_arms']==7 and c1['n_arms']==9 and c0['zero_t0_halo_and_phi_b_all'] is True
assert sorted(c0['planned_steps'].values())==[35107]+[52660]*4+[70213,105319]
assert c1['max_n_sub']==2 and c1['min_T_coh_over_dt_eff']>=20
sweep=r.build_stage3b1_r2_specs(include_cond_w1e4=True)
assert len(sweep)==10 and sweep[-1]['n_sub']==3 and sweep[-1]['planned_steps']==157978
assert all(s['T_coh_over_dt_eff']>=20 for s in sweep)
counts=[30,30,180,30]
observed=[]
orig=r.run_stage3b_r2_cluster_arm
def observe(engine,spec,**kw):
    planned=kw.get('n_steps_override') or sum(x[1] for x in kw['custom_phases'])
    assert spec['arm_id'].startswith('DRY_R2_') and planned==counts[len(observed)]
    raw=orig(engine,spec,**kw)
    observed.append({k:raw.get(k) for k in ('cells','steps_done','I_pinch','elapsed_s','ms_per_step','status')})
    return raw
with patch.object(r,'run_stage3b_r2_cluster_arm',observe):
    rc,dry=action('--dry-bench')
assert rc==0 and dry['status']=='DRY_BENCH_OK' and [z['steps_done'] for z in observed]==counts
assert all(z['elapsed_s']>0 and z['status']=='COMPLETE' and math.isclose(z['ms_per_step'],1000*z['elapsed_s']/z['steps_done']) for z in observed)
assert all(z['I_pinch']>0 for z in observed[2:])
def estimate(rec,d):
    a,b,c,f=[x['ms_per_step'] for x in rec]
    est=max(a,a*c/b,f)
    assert math.isclose(est,d['conservative_ms_per_step_36c'])
    for name,n in [('1x',52660),('dt2',105319)]:
        assert abs(est*n/3600000.-d[f'est_hours_36c_{name}_{n}'])<=.0050000001
    assert d['fits_36h_budget'] is (est*105319/3600000.<36)
estimate(observed,dry)
report=dict(check0=c0,check1=c1,conditional_n_sub=sweep[-1]['n_sub'],probes=observed,dry=dry,local_only=True)
def fake(data):
    with patch.object(r.cm,'load_engine',return_value=None),patch.object(r,'run_stage3b_r2_cluster_arm',side_effect=data):
        return action('--dry-bench')
attacks=[]
for q in range(4):
    changes=[('status','TIME_LIMIT'),('steps_done',counts[q]-1),('elapsed_s',0.),('ms_per_step',float('nan')),('steps_done',True),('ms_per_step',-1.),('elapsed_s',float('inf')),('result',None)]
    if q>=2:changes.extend([('I_pinch',0.),('I_pinch',-1.),('I_pinch',float('nan'))])
    for slot,value in changes:
        data=copy.deepcopy(observed)
        if slot=='result':data[q]=value
        else:data[q][slot]=value
        rc,t=fake(data)
        assert rc==2 and t['status']=='DRY_BENCH_FAIL' and t['fits_36h_budget'] is False and t['probe_errors']
        attacks.append([q,slot,str(value),rc,t['status']])
report['injected_errors']=attacks
edges=[]
for ms in [400.478,1230.,1231.,1500.]:
    data=[dict(x,ms_per_step=ms,elapsed_s=ms*x['steps_done']/1000) for x in observed]
    rc,t=fake(data)
    estimate(data,t)
    edges.append([ms,t['est_hours_36c_1x_52660'],t['est_hours_36c_dt2_105319'],t['fits_36h_budget'],t['status'],rc])
report['budget_edges_ms_1x_half_fit_status_rc']=edges
# Supplemental checks: malformed timings where both numbers separately look finite and positive.
data=[dict(x,ms_per_step=100.,elapsed_s=100.*x['steps_done']/1000) for x in observed]
data[-1]['elapsed_s']=45.
rc,t=fake(data)
report['synthetic_inconsistent_timing']=dict(ms_reported=100.,ms_from_elapsed=1500.,hours_from_elapsed=1500*105319/3600000,
        fit=t.get('fits_36h_budget'),status=t['status'],rc=rc)
store()
print('CHECK 7,9', c1['min_T_coh_over_dt_eff'],'DRY',dry,'reject',len(attacks),edges)
