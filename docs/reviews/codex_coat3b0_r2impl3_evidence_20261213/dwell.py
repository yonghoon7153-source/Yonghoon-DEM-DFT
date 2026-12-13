"""RI-02, synthetic single-pulse DWELL. No solver or launch. Pass the review tree as argv[1]."""
from pathlib import Path
from unittest.mock import patch
import copy,json,contextlib,io,sys,tempfile
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
import test_coating_mpm_stage3b_r2 as t
r=t.r2
a='S3B0R2_C36_MU50_DT36_S202'
b=t._make_valid_3b0_r2_suite()
specs={s['arm_id']:s for s in r.build_stage3b0_r2_specs()}
scale=r.cm.SIGMA_Y*r.cm.D_SE*3
mu=1e-4
for name,z in b.items():
    pn,dw,_,_=r.build_stage3b_r2_phases(specs[name]['dt_eff'])
    z.update(I_pinch=.5*pn[1]*pn[2],P_bar_W=.5,P_bar_W_half=.5,P_bar_W_double=.5,P_dwell=mu)
    z['blade_projection_diag']['PINCH'].update(n_jbn_positive=pn[1],max_jbn=.5*pn[2]*scale)
    z['blade_projection_diag']['DWELL'].update(n_jbn_positive=dw[1],max_jbn=mu*dw[2]*scale)
    N=dw[1]-dw[1]//2
    z['dwell_second_half_diag']=dict(steps=N,jbn_sum=mu*dw[2]*scale*N)
base=b[a]
N=base['dwell_second_half_diag']['steps']
S=base['dwell_second_half_diag']['jbn_sum']
J=2*S
base['blade_projection_diag']['DWELL'].update(n_jbn_positive=1,max_jbn=J)
results=[]
def probe(case,p,peak=J,keep=True,k=1):
    z=copy.deepcopy(base)
    z['blade_projection_diag']['DWELL'].update(n_jbn_positive=k,max_jbn=peak)
    z['P_dwell']=p
    if keep:z['dwell_second_half_diag']['jbn_sum']=p/mu*S
    else:del z['dwell_second_half_diag']
    suite={**b,a:z}
    ev=r.evaluate_stage3b0_r2_suite(suite)
    with tempfile.TemporaryDirectory() as tmp,contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()),patch.object(r.cm,'load_engine',side_effect=RuntimeError('cache miss')),patch.object(r,'run_stage3b_r2_cluster_arm',side_effect=AssertionError) as solver:
        out=Path(tmp)
        for aid,v in suite.items():
            (out/aid).mkdir()
            (out/aid/'arm_receipt.json').write_text(json.dumps(v),encoding='utf8')
        (out/'stage3b0_r2_summary.json').write_text(json.dumps(ev),encoding='utf8')
        try:
            cached=r._run_one_3b_r2_worker((specs[a],tmp))[1]==z
        except RuntimeError:
            cached=False
        with patch.object(r,'_run_one_3b_r2_worker',side_effect=RuntimeError('mock stop')) as worker:
            rc=r.main(['--run-3b1-r2','--out',tmp,'--base-3b0-r2-dir',tmp,'--allow-no-git','--workers','1'])
            calls=worker.call_count
        assert solver.call_count==0
    results.append(dict(case=case,k=k,peak=peak,N=N,P_dwell=p,tail=z.get('dwell_second_half_diag'),cached=cached,verdict=ev['verdict'],gates=ev['gates'],mock_prereq_entries=calls,rc_after_mock_stop_or_refusal=rc))
probe('sole_pulse_before_half',0.)
probe('sole_pulse_after_half',mu*2)
probe('two_pulses_one_in_each_half',mu,k=2)
probe('sole_pulse_valid_lower_peak',mu,peak=S)
probe('sole_pulse_impossible_half_peak',mu)
probe('legacy_sole_pulse_before_half',0.,keep=False)
probe('legacy_only_mean_changed',mu,keep=False)
assert results[0]['verdict']==results[1]['verdict']=='3B0_R2_HOLD'
assert results[2]['verdict']==results[3]['verdict']=='3B0_R2_PASS'
record=dict(arm=a,only_possible_means_when_k1_and_peak_J=[0.,mu*2],J=J,solver_calls=0,synthetic=True,cases=results)
Path('dwell.json').write_bytes((json.dumps(record,indent=2,allow_nan=False)+'\n').encode())
for row in results:print(row)
