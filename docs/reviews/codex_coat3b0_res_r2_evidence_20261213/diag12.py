"""Optional R6 reduced 12c laboratory diagnostic only. No registered arm, cache, CLI run or solver writes."""
import sys,os,math,json,hashlib
from pathlib import Path
from unittest.mock import patch
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
assert hashlib.sha256((root/'scripts/coating_mpm_stage3b.py').read_bytes()).hexdigest()=='b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31'
import coating_mpm_stage3b as b
import numpy as np
cm=b.cm
seed=202
c=12
g=b.build_stage3b_cluster_geometry(seed=seed,cells=c)
dt=cm.dt_cfl(c)
v=cm.V_B
phases=[]
for name,duration,vy in [('PINCH',(.585-.440)/v,-v),('DWELL',1.,0.),('RELEASE',(.520-.440)/v,v),('HOLD_FREE',2.,0.)]:
    n=math.ceil(duration/dt)
    phases.append((name,n,duration/n,0.,vy))
observed={k:[] for k,*_ in phases}
motion={}
dwell={}
original=b.pilot.project_top_blade_unilateral
def observe(*a,**kw):
    q=original(*a,**kw)
    view=sys._getframe(1).f_locals
    phase=view['pname']
    j=float(q[0])
    observed[phase].append(j)
    if phase=='RELEASE' and view['ph_step']==1:
        kin=[]
        for k in range(7):
            sel=view['se_ids']==k
            kin.append(float(cm.apic_ke(view['vol'][sel],view['v'][sel],view['affine'][sel],view['h'])))
        motion.update(ke_per_disk=kin)
    return q
oldlc=cm.compute_lc_jn
def observe_lc(xy,j,*args,**kw):
    result=oldlc(xy,j,*args,**kw)
    frame=sys._getframe(1).f_locals
    if 'jn_d' in frame and j is frame['jn_d']:
        dwell[int(frame['d_orig'])]=dict(n_nodes=int((j>0).sum()),length=float(result))
    return result
engine=cm.load_engine()
with patch.object(b.pilot,'project_top_blade_unilateral',observe),patch.object(cm,'compute_lc_jn',observe_lc):
    data=b._run_multifield_7disk_core(engine,arm_id='R6_DIAGNOSTIC_ONLY',registration='UNREGISTERED_DIAGNOSTIC_ONLY',
        study_scope='DIAGNOSTIC_ONLY',cells=c,seed=seed,mu=0.5,w_ad=0.,sigma_c=cm.SIGMA_C_DEFAULT,dt_nominal=dt,
        phases=phases,y_blade0=.585,y_b_end_snap=.440,limit_s=600.,enable_ledger=True,
        **{k:g[k] for k in ['x','vol','se_ids','se_centers','am_center','bmask','ap','per_disk_pairs']})
assert all(len(observed[k])==n for k,n,*_ in phases), (data['status'],data['steps_done'])
info={key:data[key] for key in ['status','steps_done','I_pinch','P_bar_W','P_dwell','L_c_jn_total','L_c_jn_per_disk',
    'theta_react_dwell_end_deg','ke_over_e_tot_release_start','u_el_release_start_per_disk','bar_theta_react_total_deg',
    'n_separated','n_attached','n_domain_exit','max_abs_y_blade_err_dwell']}
info.update(scope='R6_DIAGNOSTIC_ONLY',physics_result=False,seed=seed,cells=c,numpy=np.__version__,dt=dt,
    max_registered_cum_res=data['ledger_summary']['max_registered_cum_identity_rel_residual'],
    disk_support=dwell,blade_projection={k:dict(steps=len(vals),n_jbn_positive=sum(j>0 for j in vals),max_jbn=max(vals)) for k,vals in observed.items()})
ids=[k for k,l in enumerate(info['L_c_jn_per_disk']) if l>0]
info["pinched_ids"]=ids
info["elastic_gt_1e_6_ids"]=[k for k,u in enumerate(data['u_el_release_start_per_disk']) if u>1e-6]
if ids:
    kin=sum(motion['ke_per_disk'][k] for k in ids)
    el=sum(info['u_el_release_start_per_disk'][k] for k in ids)
    info.update(u_el_pinched=el,ke_pinched=kin,ke_over_ke_plus_el_pinched=kin/(kin+el))
assert abs(sum(motion["ke_per_disk"])-data['ke_release_start_cluster'])<1e-15
for name,n,dt_ph,_,_ in phases:
    if name=='DWELL':
        ps=np.array(observed[name])/(dt_ph*cm.SIGMA_Y*cm.D_SE*3.)
        block=ps[n//2:]
        info["dwell_second_half"]=dict(samples=len(block),mean=float(block.mean()),minimum=float(block.min()),maximum=float(block.max()),cv=float(block.std()/block.mean()))
        assert abs(float(block.mean())-info['P_dwell'])<1e-12
Path("diag12.json").write_bytes((json.dumps(info,indent=2,allow_nan=False)+"\n").encode())
print(data['status'],data['steps_done'])
