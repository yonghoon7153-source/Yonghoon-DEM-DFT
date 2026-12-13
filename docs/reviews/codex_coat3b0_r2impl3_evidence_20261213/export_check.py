"""Synthetic C3-09 window and dual-ledger checks through the real bundle path. No dispatch."""
import sys, hashlib, math
from pathlib import Path
old=Path(sys.argv[1]).resolve()/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213/r5.py'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='5ab02bd105bb48765a03a5e8c7c92311968bebb7de711ef6add0617d0385b631'
src=old.read_text()
setup=src[:src.index('    for name, q in ')] + src[src.index('    suite = synthetic()'):src.index('    changed_gates = ')]
assert 'mock("sbatch"' in setup and 'spawn_mock' in setup
extra=r"""
    from copy import deepcopy
    reg={row['arm_id']:row for row in r2.build_stage3b0_r2_specs()}
    scale=r2.cm.SIGMA_Y*r2.cm.D_SE*3.
    w=r2.s3b.W_C309
    for name,a in suite.items():
        pn,dw,_,_=r2.build_stage3b_r2_phases(reg[name]['dt_eff'])
        a.update(I_pinch=.5*pn[1]*pn[2],P_bar_W=.5,P_bar_W_half=.5,P_bar_W_double=.5,P_dwell=.5)
        a['adhesion'].update(active_coh_particles_max=0,w_ad=0.,cum_D_coh=0.)
        a['ledger_summary']['cum_D_coh']=0.
        for phase in (pn,dw):
            a['blade_projection_diag'][phase[0]].update(n_jbn_positive=phase[1],max_jbn=.5*phase[2]*scale)
        count=dw[1]-dw[1]//2
        a['dwell_second_half_diag']=dict(steps=count,jbn_sum=.5*count*dw[2]*scale)
        (results/name/'arm_receipt.json').write_text(dump(a))
    a=deepcopy(suite[arm_id])
    tests=[]
    def send(tag,rec):
        arm.write_text(dump(rec))
        ev=r2.evaluate_stage3b0_r2_suite({**suite,arm_id:rec})
        summary.write_text(dump(ev))
        if archive.exists():archive.unlink()
        rc,out,calls=invoke('bundle')
        assert not calls
        row=dict(tag=tag,verdict=ev['verdict'],gates=ev['gates'],rc=rc,published=archive.exists())
        if archive.exists():
            details,files=archive_report(archive)
            assert json.loads(files[base['ARM_REL']])==rec and details['manifest_exact']
            row.update(details)
        tests.append(row)
    send('control',a)
    a['ledger_summary']['cum_D_coh']=a['adhesion']['cum_D_coh']=1e-5
    send('nonzero_both',a)
    a['ledger_summary']['cum_D_coh']=0.
    send('change_ledger_only',a)
    a=deepcopy(suite[arm_id])
    a['adhesion']['active_coh_particles_max']=1
    send('one_active_particle',a)
    a=deepcopy(suite[arm_id])
    pn=r2.build_stage3b_r2_phases(reg[arm_id]['dt_eff'])[0]
    n,dt=pn[1:3]
    k=int(.45*w/dt)
    J=scale*dt
    a['blade_projection_diag']['PINCH'].update(n_jbn_positive=k,max_jbn=J)
    # Last k steps at unit pressure. All earlier steps have zero impulse.
    p=[0.]*(n-k)+[1.]*k
    a['I_pinch']=math.fsum(pressure*dt for pressure in p)
    values={}
    for key,width in [('P_bar_W',w),('P_bar_W_half',.5*w),('P_bar_W_double',2*w)]:
        m=r2.s3b.s2c._exact_pinch_window_stats([dt]*n,p,width)['max_p_blade_window_mean_over_sy']
        ub=min(J/(dt*scale),k*J/(scale*width))
        assert math.isclose(m,ub,rel_tol=1e-10)
        a[key]=m
        values[key]=dict(width=width,measured=m,upper_bound=ub)
    send('plateau',a)
    a['P_bar_W']=.5
    send('change_P_bar_W_only',a)
    evidence=dict(mock_only=True,arm_id=arm_id,n=n,k=k,dt=dt,scale=scale,Jmax=J,I_pinch=a['I_pinch'],windows=values,replaced_P_bar_W=.5,archive_tests=tests)
    Path('export_check.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print([(t['tag'],t['verdict'],t['rc']) for t in tests],values)
"""
exec(compile(setup+extra,'local_return','exec'))
