"""COAT3B-IMPL4 F4. Isolated 12c unit fixture. No production runs."""
from pathlib import Path
import sys, json
import numpy as np
sys.path.insert(0,str(Path.cwd()/"scripts"))
import coating_mpm_stage3b as b
cm=b.cm
eng=cm.load_engine()
dt=cm.dt_cfl(12)
spec=dict(arm_id="I2_UNIT",registration=b.STAGE3B1_REGISTRATION,study_scope="T3B3_TEST",
          cells=12,seed=202,mu=.5,w_star=.003,w_ad=.003*cm.SIGMA_Y*cm.D_SE,
          sigma_c=.5*cm.SIGMA_Y,contact_mode="legacy_node",dt_nominal=dt,dt_eff=dt,n_sub=1,limit_s=300.)
phases=[(tag,n,dt,0.,speed*cm.V_B) for tag,n,speed in [
 ("PINCH",450,-6.), ("DWELL",20,0.), ("RELEASE",250,6.), ("HOLD_FREE",180,0.)]]
from unittest.mock import patch
from math import fsum
update=cm.eval_bilinear_cohesive_step
def run(div=1,disabled=False,muted=False):
    pairs=[]
    data=[]
    transitions=[]
    last=None
    def observe(*a,**kw):
        nonlocal last
        out=update(*a,**kw)
        fr=sys._getframe(1)
        if fr.f_code.co_name=='_run_multifield_7disk_core':
            g=fr.f_locals
            f=g['f_coh_applied']
            prev,nxt=g['v_prev'],g['v']
            dt0=g['dt_ph']
            dx=nxt*dt0
            t0=g['t_n_cur'];t1=out[0];ap=g['coh_ap']
            n1=g['dx_n']/g['r_n'][:,None]
            f1=-(t1*ap)[:,None]*n1
            if disabled or muted: f1[:]=0
            if last is not None: transitions.append(float(np.max(abs(f-last))))
            last=f1
            pairs.append([-float(np.sum(f*dx)),-float(np.sum((f+f1)*dx))*.5,-float(np.sum(f*(prev+nxt)*.5))*dt0])
            mask=((t0!=0)|(t1!=0)) & (ap>0)
            if mask.any():
                data.append(np.column_stack([v[mask] for v in (g['delta_c_cur'],g['delta_c_next'],ap,t0,t1,a[3],a[4],out[3],out[4],-np.sum(f*dx,axis=1))]))
        return out
    with patch.object(cm,'eval_bilinear_cohesive_step',observe):
        r=b.run_stage3b_cluster_arm(eng,dict(spec,dt_nominal=dt/div,dt_eff=dt/div),
              custom_phases=[(p,n*div,q/div,vx,vy) for p,n,q,vx,vy in phases],
              _disable_p2g_coh_force_for_test=disabled)
    assert len(pairs)==900*div
    a=r["adhesion"];g=r["ledger_summary"]
    ref=a["cum_D_coh"]+g["e_coh_end"]
    post,trap,mid=[fsum(v) for v in zip(*pairs)]
    assert a['im07_status']=='RATIFIED_IM07_Q1_VECTOR_TRAPEZOIDAL_20261211'
    assert a['coh_work_formula']=='v232_ratified_vector_trapezoidal_p2g_applied'
    assert a['cum_w_coh_open']==a['cum_w_coh_open_trap_ratified']
    assert a['cum_e_coh_exit']==0.0
    assert abs(abs(trap/ref-1)-a['coh_work_balance_rel_err'])<1.e-12
    assert np.allclose([post,trap,mid],[a['cum_w_coh_open_registered_v22'],a['cum_w_coh_open_trap_ratified'],a['cum_w_coh_open_mid_vel_diag']],rtol=1e-12,atol=1e-21)
    vals=dict(status=r["status"],steps=r["steps_done"],opening_ref=ref,
      work_v22_left=post,work_mid=mid,work_trap=trap,work_reported=a['cum_w_coh_open'],
      signed_pct_v22_left=100*(post/ref-1),signed_pct_trap=100*(trap/ref-1),signed_pct_mid=100*(mid/ref-1),
      rel_error_reported=a["coh_work_balance_rel_err"],registered_res=g["max_registered_identity_rel_residual"],
      n_shared=len(transitions),im07_status=a['im07_status'],max_abs_next_force_discrepancy=max(transitions),
      L_c_jn_total=r["L_c_jn_total"],L_c_jn_dwell_half_diag=r["L_c_jn_dwell_half_diag"],
      normal_mode=r["se_se_normal_mode"],n_separation=len(r["per_disk_separation"]))
    return vals,np.concatenate(data)
if __name__=='__main__':
    dest=Path(sys.argv[1])
    dest.mkdir(exist_ok=True)
    tag=sys.argv[2]
    if tag=='muted':
        old=cm._bilinear_traction_only
        def muted(*args,**kwargs):return 0.*old(*args,**kwargs)
        with patch.object(cm,"_bilinear_traction_only",muted):
            obj,pts=run(muted=True)
    elif tag=='disabled':obj,pts=run(disabled=True)
    else:obj,pts=run(int(tag))
    np.save(dest/(tag+'.npy'),pts,allow_pickle=False)
    (dest/(tag+'.json')).write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(tag, obj)
