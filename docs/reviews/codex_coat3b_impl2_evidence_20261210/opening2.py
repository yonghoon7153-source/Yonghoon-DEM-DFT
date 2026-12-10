"""Short 12c unit fixture only. Do not use this script as a launcher."""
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
          sigma_c=.5*cm.SIGMA_Y,contact_mode="legacy_node",dt_nominal=dt,dt_eff=dt,n_sub=1,limit_s=180.)
phases=[(tag,n,dt,0.,speed*cm.V_B) for tag,n,speed in [
 ("PINCH",450,-6.), ("DWELL",20,0.), ("RELEASE",250,6.), ("HOLD_FREE",180,0.)]]
from unittest.mock import patch
from math import fsum
update=cm.eval_bilinear_cohesive_step
def run(div=1,disabled=False):
    pairs=[]
    def observe(*a,**kw):
        out=update(*a,**kw)
        fr=sys._getframe(1)
        if fr.f_code.co_name=='_run_multifield_7disk_core':
            g=fr.f_locals
            f=g['f_coh_applied']
            prev,nxt=g['v_prev'],g['v']
            pairs.append([-float(np.sum(f*vel))*g['dt_ph'] for vel in (prev,nxt,(prev+nxt)/2)])
        return out
    with patch.object(cm,'eval_bilinear_cohesive_step',observe):
        r=b.run_stage3b_cluster_arm(eng,dict(spec,dt_nominal=dt/div,dt_eff=dt/div),
              custom_phases=[(p,n*div,q/div,vx,vy) for p,n,q,vx,vy in phases],
              _disable_p2g_coh_force_for_test=disabled)
    assert len(pairs)==900*div
    a=r["adhesion"];g=r["ledger_summary"]
    ref=a["cum_D_coh"]+g["e_coh_end"]
    old,post,mid=[fsum(v) for v in zip(*pairs)]
    return dict(status=r["status"],steps=r["steps_done"],opening_ref=ref,
      work_previous=old,work_registered=post,work_mid=mid,work_reported=a['cum_w_coh_open'],
      rel_error_registered=abs(post/ref-1.),rel_error_mid=abs(mid/ref-1.),
      rel_error_reported=a["coh_work_balance_rel_err"],registered_res=g["max_registered_identity_rel_residual"],
      L_c_jn_total=r["L_c_jn_total"],L_c_jn_dwell_half_diag=r["L_c_jn_dwell_half_diag"],
      normal_mode=r["se_se_normal_mode"],n_separation=len(r["per_disk_separation"]))
data={"base":run(),"zero_force_hook":run(disabled=True),"half_dt":run(2)}
old=cm._bilinear_traction_only
def muted(*args,**kwargs):return 0.*old(*args,**kwargs)
with patch.object(cm,"_bilinear_traction_only",muted):
    data["zero_force_prior_mutation"]=run()
print(json.dumps(data,sort_keys=True,indent=2,allow_nan=False))
