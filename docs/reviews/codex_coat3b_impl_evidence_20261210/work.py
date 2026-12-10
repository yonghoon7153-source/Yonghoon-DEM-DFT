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
def run():
    r=b.run_stage3b_cluster_arm(eng,spec,custom_phases=phases)
    g=r["ledger_summary"]
    a=r["adhesion"]
    ok=(r["status"]=="COMPLETE" and g["max_identity_rel_residual"]<=1e-12 and
          all(g[k] for k in ("d_coh_sign_ok","d_xfer_sign_ok","d_pl_sign_ok")) and
          g["sum_pos_subproj"]==0 and r["min_j_bn"]>=0 and r["min_am_jn_node"]>=0 and
          min(a[k] for k in ("contacted_particles_max","active_coh_particles_max","cum_D_coh"))>0 and
          r["tensile_stability_diag"]["neighbor_spacing_le_2h"] and
          not r["tensile_stability_diag"]["internal_empty_cells"])
    return {"ledger":g,"adhesion":a,"unit_active_fixture_pass":bool(ok)}
data={"original":run()}
old=cm._bilinear_traction_only
def muted(*args,**kwargs):return 0.*old(*args,**kwargs)
try:
    cm._bilinear_traction_only=muted
    data["unit_mutation_disable_P2G_adhesive_force_only"]=run()
finally:
    cm._bilinear_traction_only=old
print(json.dumps(data,sort_keys=True,indent=2,allow_nan=False))
