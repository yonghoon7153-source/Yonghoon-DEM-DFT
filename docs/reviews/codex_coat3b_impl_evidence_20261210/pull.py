"""Short active 12c test. Observe weak interface work separately from the global residual."""
import sys,json,math
from pathlib import Path
import numpy as np
from unittest.mock import patch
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

update=cm.eval_bilinear_cohesive_step
def check(div):
    terms=[]
    def obs(*a,**kw):
        out=update(*a,**kw)
        fr=sys._getframe(1)
        if fr.f_code.co_name=='_run_multifield_7disk_core':
            g=fr.f_locals
            w=0.
            if np.any(g['act_coh']):
                w=-float(np.sum(g['f_coh']*g['v']))*g['dt_ph']
            terms.append([w,float(out[1]-g['e_coh_cur']+out[2])])
        return out
    with patch.object(cm,'eval_bilinear_cohesive_step',obs):
        r=b.run_stage3b_cluster_arm(eng,dict(spec,dt_eff=dt/div,dt_nominal=dt/div),custom_phases=[(p,n*div,d/div,vx,vy) for p,n,d,vx,vy in phases])
    assert len(terms)==900*div
    w,u=np.array(terms).T
    logger=r['ledger_summary']
    return dict(steps=len(terms),status=r['status'],work_opposing_contact_force=math.fsum(w),
         delta_storage_plus_damage=math.fsum(u),abs_signed_diff_over_total=abs(math.fsum(w-u))/math.fsum(u),
         sum_abs_diff_over_variation=math.fsum(abs(w-u))/math.fsum(abs(u)),
         ledger_storage_plus_damage=logger['cum_D_coh']+logger['e_coh_end'],
         id_res=logger['max_identity_rel_residual'])
print(json.dumps({str(i):check(i) for i in (1,2)},sort_keys=True,indent=2))
