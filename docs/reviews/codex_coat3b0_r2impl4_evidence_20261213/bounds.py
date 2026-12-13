"""PINCH synthetic window controls across seven specs. No solver or dispatch."""
import json, sys, math, tempfile, io, contextlib, copy
import numpy as np
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'scripts'))
import test_coating_mpm_stage3b_r2 as t
r=t.r2
S=r.cm.SIGMA_Y*r.cm.D_SE*3.
W=r.s3b.W_C309
widths={'P_bar_W_half':W/2,'P_bar_W':W,'P_bar_W_double':2*W}
specs={z['arm_id']:z for z in r.build_stage3b0_r2_specs()}
suite=t._make_valid_3b0_r2_suite()
aid='S3B0R2_C36_MU50_DT36_S202'
def build(rec, key, k, height):
    pn,dw,_,_=r.build_stage3b_r2_phases(specs[key]['dt_eff'])
    n,dt=pn[1:3]
    rec['blade_projection_diag']['DWELL'].update(n_jbn_positive=dw[1],max_jbn=dw[2]*S*.5)
    n2=dw[1]-dw[1]//2
    rec['dwell_second_half_diag']=dict(steps=n2,jbn_sum=n2*dw[2]*S*.5)
    rec['P_dwell']=.5
    J=height*dt*S
    p=J/dt/S
    rec['blade_projection_diag']['PINCH'].update(n_jbn_positive=k,max_jbn=J)
    dts=np.full(n,dt)
    ps=np.zeros(n)
    ps[-k:]=p
    rec['I_pinch']=float(np.sum(ps*dts))
    bounds={}
    for field,w in widths.items():
        rec[field]=r.s3b.s2c._exact_pinch_window_stats(dts,ps,w)['max_p_blade_window_mean_over_sy']
        exact=p*min(1.,k*dt/w)
        bounds[field]=dict(bound=exact,actual=rec[field],relative_error=rec[field]/exact-1.)
    return bounds
def check(a,k):
    return r._verify_arm_spec_and_ledger_r2(a,specs[k],require_tcoh_20=False)
rows=[]
for key in specs:
    pn=r.build_stage3b_r2_phases(specs[key]['dt_eff'])[0]
    n,dt=pn[1:3]
    for k,height in [(1,.5),(625,1.),(n-n//4,.49),(n-n//4,.495),(n-n//4,.5),(n,.5)]:
        z=suite[key]
        bounds=build(z,key,k,height)
        test=check(z,key)
        Reject=0
        for field,details in bounds.items():
            value=z[field]
            above=details['bound']*(1+2e-10)
            c=check({**z,field:above},key)
            Reject+=int(not c['pass'] and field+'_exceeds_blade_impulse_upper_bound' in c['errors'])
        rows.append(dict(id=key,k=k,n=n,height=height,verified=test['pass'],errors=test['errors'],max_abs_relative_error=max(abs(item['relative_error']) for item in bounds.values()),above_rejected=Reject))
def evaluate(x,tag):
    summary=r.evaluate_stage3b0_r2_suite(x)
    with tempfile.TemporaryDirectory() as td,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()),patch.object(r.cm,'load_engine',side_effect=RuntimeError('not_cached')),patch.object(r,'run_stage3b_r2_cluster_arm',side_effect=AssertionError) as solver:
        folder=Path(td)
        for key,z in x.items():
            (folder/key).mkdir()
            (folder/key/'arm_receipt.json').write_text(json.dumps(z),encoding='utf8')
        (folder/'stage3b0_r2_summary.json').write_text(json.dumps(summary),encoding='utf8')
        try:
            cached=r._run_one_3b_r2_worker((specs[aid],td))[1]==x[aid]
        except RuntimeError:
            cached=False
        with patch.object(r,'_run_one_3b_r2_worker',side_effect=RuntimeError('mock stop')) as worker:
            rc=r.main(['--run-3b1-r2','--out',td,'--base-3b0-r2-dir',td,'--allow-no-git','--workers','1'])
        assert not solver.call_count
    return dict(case=tag,verdict=summary['verdict'],gates=summary['gates'],cached=cached,child_stub_entries=worker.call_count,rc_after_refusal_or_immediate_mock_stop=rc)
cases=[evaluate(suite,'constant_control')]
traces=[]
pn=r.build_stage3b_r2_phases(specs[aid]['dt_eff'])[0]
for k in [1,625]:
    a=copy.deepcopy(suite[aid])
    limits=build(a,aid,k,.55*W/(k*pn[2]))
    traces.append(dict(k=k,peak_J=a['blade_projection_diag']['PINCH']['max_jbn'],I_pinch=a['I_pinch'],windows=limits,altered_W=.5))
    cases.append(evaluate({**suite,aid:a},'actual_'+str(k)))
    cases.append(evaluate({**suite,aid:{**a,'P_bar_W':.5}},'lower_only_W_'+str(k)))
data=dict(solver_calls=0,synthetic=True,S=S,W=W,arm=aid,dt=pn[2],control_count=len(rows),controls_verified=sum(row['verified'] for row in rows),window_count=3*len(rows),above_rejected=sum(row['above_rejected'] for row in rows),max_error=max(row['max_abs_relative_error'] for row in rows),paired_inputs=traces,cases=cases)
print(data)
data['controls']=rows
Path('bounds.json').write_bytes((json.dumps(data,indent=2,allow_nan=False)+'\n').encode())
