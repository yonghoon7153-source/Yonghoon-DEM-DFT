"""E2. Reuse only mock infrastructure. Compare a flat and a nonuniform 625-step pulse."""
from pathlib import Path
import sys,hashlib,contextlib,io,math,copy
from unittest.mock import patch
prior=Path(sys.argv[1]).resolve()/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213/r5.py'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='5ab02bd105bb48765a03a5e8c7c92311968bebb7de711ef6add0617d0385b631'
src=prior.read_text()
setup=src[:src.index('    for name, q in ')] + src[src.index('    suite = synthetic()'):src.index('    changed_gates = ')]
assert 'mock("sbatch"' in setup and 'spawn_mock' in setup
tests=r"""
    specs={sp['arm_id']:sp for sp in r2.build_stage3b0_r2_specs()}
    S=r2.cm.SIGMA_Y*r2.cm.D_SE*3.
    W=r2.s3b.W_C309
    for key,a in suite.items():
        pn,dw,_,_=r2.build_stage3b_r2_phases(specs[key]['dt_eff'])
        a.update(P_dwell=.5,I_pinch=.5*pn[1]*pn[2],P_bar_W=.5,P_bar_W_half=.5,P_bar_W_double=.5)
        for ph in (pn,dw):
            a['blade_projection_diag'][ph[0]].update(n_jbn_positive=ph[1],max_jbn=.5*ph[2]*S)
        N=dw[1]-dw[1]//2
        a['dwell_second_half_diag']=dict(steps=N,jbn_sum=.5*dw[2]*S*N)
        a['adhesion'].update(active_coh_particles_max=0,w_ad=0.,w_star=0.,max_E_coh=0.,cum_D_coh=0.,cum_D_coh_per_disk=[0.]*7)
        (results/key/'arm_receipt.json').write_text(dump(a))
    spec=specs[arm_id]
    pn=r2.build_stage3b_r2_phases(spec['dt_eff'])[0]
    n,dt=pn[1:3]
    k=625
    assert 2*W<n*dt and k*dt<W/2.
    def check(rec,tag):
        arm.write_text(dump(rec))
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()),patch.object(r2,'run_stage3b_r2_cluster_arm',side_effect=AssertionError('unexpected physics')) as solver:
            with patch.object(r2.cm,'load_engine',side_effect=RuntimeError('no_engine')) as engine:
                try:r2._run_one_3b_r2_worker((spec,str(results)))
                except RuntimeError as e:assert str(e)=='no_engine'
            cli=r2.main(['--run-3b0-r2','--evaluate-only','--out',str(results),'--allow-no-git'])
            published=json.loads(summary.read_bytes())
            calc=r2.evaluate_stage3b0_r2_suite({**suite,arm_id:rec})
            match=r2.verify_stage3b0_r2_summary_consistency(published,calc)['pass']
            with patch.object(r2,'_run_one_3b_r2_worker',side_effect=RuntimeError('stub_stop')) as worker:
                child=r2.main(['--run-3b1-r2','--out',str(temp/'followup'),'--base-3b0-r2-dir',str(results),'--allow-no-git','--workers','1'])
            assert solver.call_count==0
        if archive.exists(): archive.unlink()
        rc,out,events=invoke('bundle')
        assert not events
        row=dict(tag=tag,W_mean=rec['P_bar_W'],W_half_mean=rec['P_bar_W_half'],W_double_mean=rec['P_bar_W_double'],
                 cached=engine.call_count==0,cli=cli,verdict=published['verdict'],gates=published['gates'],
                 consistent=match,child_calls=worker.call_count,child_rc_after_mock_stop_or_block=child,
                 bundle_rc=rc,archive_present=archive.exists())
        if archive.exists():
            rep,files=archive_report(archive)
            assert rep['manifest_exact'] and rep['sha256sum_rc']==0 and json.loads(files[base['ARM_REL']])==rec
            row.update(rep)
        return row
    rows=[]
    for peak in (1.,1.2):
        z=copy.deepcopy(suite[arm_id])
        raw=[0.]*(n-k)+[1.]*(k-1)+[peak]
        j=[p*dt*S for p in raw]
        p=[x/dt/S for x in j]
        z['blade_projection_diag']['PINCH'].update(n_jbn_positive=sum(v>0 for v in j),max_jbn=max(j))
        z['I_pinch']=math.fsum(j)/S
        for name,width in [('P_bar_W',W),('P_bar_W_half',W/2),('P_bar_W_double',2*W)]:
            val=r2.s3b.s2c._exact_pinch_window_stats([dt]*n,p,width)['max_p_blade_window_mean_over_sy']
            assert math.isclose(val*width,z['I_pinch'],rel_tol=1e-10)
            z[name]=val
        a=check(z,'frozen_windows')
        bad={**z,'P_bar_W':.5}
        assert [f for f in z if bad[f]!=z[f]]==['P_bar_W']
        b=check(bad,'one_field_replaced')
        rows.append(dict(peak=peak,Jmax=max(j),I_pinch=z['I_pinch'],count_bound=min(max(j)/(dt*S),k*max(j)/(S*W)),double_window_bound=2*z['P_bar_W_double'],normal=a,mutated=b))
    dst=dict(synthetic=True,production=0,real_scheduler_calls=0,arm_id=arm_id,n=n,k=k,dt=dt,W=W,S=S,
             construction='n-k zero pressures, k-1 unit values, final value peak. Other arms 0.5. Child stub raises at entry.',cases=rows)
    Path('bands.json').write_text(json.dumps(dst,indent=2,allow_nan=False)+'\n')
    for row in rows:print(row)
"""
exec(compile(setup+tests,'local_check','exec'))
