"""C4. From the checked-out root: python -B <path>/tail_step.py. Short CPU fixtures only."""
import sys, math, json, copy
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0, str(Path('scripts').resolve()))
import coating_mpm_stage3b as b
import coating_mpm_stage3a as a
import test_coating_mpm_stage3b as fixtures
eng=a.load_engine()
dt=a.dt_cfl(12)
geo=b.build_stage3b_cluster_geometry(seed=202,cells=12)
xc=geo["se_centers"][:,0]
left,right=map(int,(np.argmin(xc),np.argmax(xc)))
orig=b._check_stencil_bounds_per_disk
prj=b._project_am_node_jn_with_raw_min
spec=dict(arm_id="SYNTHETIC_ONE_STEP",registration=b.STAGE3B0_REGISTRATION,
          study_scope="I3_SYNTHETIC",cells=12,seed=202,mu=.5,w_star=0.,w_ad=0.,
          sigma_c=.5*a.SIGMA_Y,contact_mode="legacy_node",dt_nominal=dt,dt_eff=dt,n_sub=1,limit_s=120)
def control(ex,minimum=-.0125):
    probes=[]
    def mock_projection(*args,**kwargs):
        st,jn,raw_min=prj(*args,**kwargs)
        f=sys._getframe(1).f_locals
        mask=f["fids_grid"]==0
        jn[:]=0.
        jn[mask]=1.
        probes.append(int(mask.sum()))
        return st,jn,minimum if len(probes)==1 else 0.
    def detector(*args):return ex
    with patch.object(b,'_check_stencil_bounds_per_disk',detector),patch.object(b,'_project_am_node_jn_with_raw_min',mock_projection):
        r=b.run_stage3b_cluster_arm(eng,spec,custom_phases=[("HOLD_FREE",1,dt,0,0)])
    assert minimum==r['min_am_jn_node_raw']==r['min_am_jn_node'] and r['min_am_jn_node_cleaned_diag']>=0.
    return dict(calls=probes,raw=r['min_am_jn_node_raw'],clean=r['min_am_jn_node_cleaned_diag'],min_jn=r['min_am_jn_node'],tail=r["per_disk_tail_am_jn_max"],separations=len(r["per_disk_separation"]),cats=r["per_disk_categories"],steps=r["steps_done"])
d=dict(control=control([]),one=control([0]),everyone=control(list(range(7))))
assert d['control']['tail'][0]>0 and all(sum(d[k]['tail'])==0 for k in ('one','everyone'))
assert all(r['min_jn']==-.0125 and r['separations']==7 for r in d.values())
# Isolate the numerical deadband in the real per-node impulse helper.
from types import SimpleNamespace
def stub(xy,mass,gv,*args,**kwargs):
    gv[:,0]=[-.000000000000001,1.]
    return {}
with patch.object(b.pilot,'project_disk_se_contact',stub):
    _,jnc,v=prj(np.array([[1.,0.],[1.,0.]]),np.ones(2),np.zeros((2,2)),SimpleNamespace(x=np.zeros(2)),dt,200)
assert v==-1e-15 and list(jnc)==[0.,1.]
d['deadband']={'injected_min':-1e-15,'other_node':1.,'reported_min':v,'cleaned':jnc.tolist(),'receipt':control([],minimum=v)}
print(json.dumps(d,sort_keys=True,indent=2))
