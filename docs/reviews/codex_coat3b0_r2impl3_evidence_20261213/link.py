"""Local POSIX mock controls. Pass the isolated input tree as the only argument."""
from pathlib import Path
import sys, hashlib
prior=Path(sys.argv[1]).resolve()/'docs/reviews/codex_coat3b0_r2impl_evidence_20261213/r5.py'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='5ab02bd105bb48765a03a5e8c7c92311968bebb7de711ef6add0617d0385b631'
src=prior.read_text()
setup=src[:src.index('    for name, q in ')] + src[src.index('    suite = synthetic()'):src.index('    changed_gates = ')]
assert 'mock("sbatch"' in setup and 'spawn_mock' in setup
tests=r"""
    rows=[]
    import math,copy
    scale=r2.cm.SIGMA_Y*r2.cm.D_SE*3
    W=r2.s3b.W_C309
    by_id={spec['arm_id']:spec for spec in r2.build_stage3b0_r2_specs()}
    for key,rec in suite.items():
        pn,dw,_,_=r2.build_stage3b_r2_phases(by_id[key]['dt_eff'])
        rec.update(I_pinch=pn[1]*pn[2]*.5,P_bar_W=.5,P_bar_W_half=.5,P_bar_W_double=.5,P_dwell=.5)
        for ph in (pn,dw):
            rec['blade_projection_diag'][ph[0]].update(n_jbn_positive=ph[1],max_jbn=ph[2]*scale*.5)
        n=dw[1]-dw[1]//2
        rec['dwell_second_half_diag']=dict(steps=n,jbn_sum=n*dw[2]*scale*.5)
        rec['adhesion'].update(active_coh_particles_max=0,w_ad=0.,w_star=0.,max_E_coh=0.,cum_D_coh=0.)
        (results/key/'arm_receipt.json').write_text(dump(rec))
    def check(name,rec,regen=True):
        arm.write_text(dump(rec))
        if regen:
            ev=r2.evaluate_stage3b0_r2_suite({**suite,arm_id:rec})
            ev['arm_statuses']=pass_summary['arm_statuses']
            summary.write_text(dump(ev))
        if archive.exists():archive.unlink()
        rc,out,events=invoke('bundle')
        row=dict(case=name,rc=rc,success_label='BUNDLED' in out,events=events)
        if archive.exists():
            report,files=archive_report(archive)
            row.update(report)
            found=json.loads(files[base['ARM_REL']])
            assert found==rec and files[summary.name]==summary.read_bytes()
            row.update(cum_D=found['adhesion']['cum_D_coh'],ledger_D=found['ledger_summary']['cum_D_coh'],P_bar_W=found['P_bar_W'],I_over_W=found['I_pinch']/W)
        rows.append(row)
        print(name,row,flush=True)
    check('baseline',suite[arm_id])
    bad=copy.deepcopy(suite[arm_id])
    bad['adhesion']['cum_D_coh']=1e-5
    check('cum_D_coh_only',bad,False)
    pn=r2.build_stage3b_r2_phases(by_id[arm_id]['dt_eff'])[0]
    dt=pn[2]
    rec=copy.deepcopy(suite[arm_id])
    rec['blade_projection_diag']['PINCH'].update(n_jbn_positive=1,max_jbn=.5*dt*scale)
    rec['I_pinch']=.5*dt
    for name,width in [('P_bar_W',W),('P_bar_W_half',.5*W),('P_bar_W_double',2*W)]:
        rec[name]=rec['I_pinch']/width
    check('single_pulse',rec)
    rec['P_bar_W']=.5
    check('single_pulse_changed_P_bar_W',rec)
    Path('link.json').write_text(json.dumps(dict(production=0,real_scheduler=0,arm_id=arm_id,cases=rows),indent=2)+'\n')
"""
exec(compile(setup+tests,'local_mock','exec'))
