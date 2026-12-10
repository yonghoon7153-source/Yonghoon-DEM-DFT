"""From isolated repository root run python -B path/to/normal.py. No stepping."""
from pathlib import Path
import sys, math, json
import numpy as np
sys.path.insert(0, str(Path.cwd()/"scripts"))
import coating_mpm_stage3b as b
cm=b.cm
eng=cm.load_engine()
g=cm.grid_of(12)
nn=(g+1)**2
h=1/g
dt=cm.dt_cfl(12)
floor=eng.fresh(b.s2c.driver.FLOOR_PATH, "indep_phys_floor")
kernel=eng.fresh(b.s2c.driver.KERNEL_PATH,"indep_phys_kernel")
pr=eng.gap.GapProjector(kernel)
def pair(angle,shift,over=.1):
    rad=math.radians(angle)
    n=np.array([math.cos(rad),math.sin(rad)])
    t=np.array([-n[1],n[0]])
    center=np.asarray(shift)*h + np.array([.5,.5])
    pos=center+np.array([[-1],[1]])*(cm.R_SE-over*h/2)*n
    xv=[cm.seed_single_disk_r3(c,12) for c in pos]
    x=np.concatenate([q[0] for q in xv])
    vol=np.concatenate([q[1] for q in xv])
    ids=np.repeat(np.arange(2),len(x)//2)
    bdry=b.cl.build_cluster_boundary(floor,x,ids,pos,cm.R_SE,False)
    node,w,dw,off=eng.solver.model.stencil(x,g)
    idx,slot=np.unique((ids[:,None]*nn+node).ravel(),return_inverse=True)
    m=np.bincount(slot,weights=(vol[:,None]*w).ravel())
    grad=np.array([np.bincount(slot,weights=(-vol[:,None]*dw[:,:,d]).ravel()) for d in (0,1)]).T
    f=idx//nn
    gv=(.5-f[:,None])*cm.V_B*n
    pre=gv.copy()
    pr.project(bdry,dt,f,idx%nn,m,grad,gv,pos,0.)
    impulse=(m[:,None]*(pre-gv))[f==0]
    net=impulse.sum(axis=0)
    sel=np.linalg.norm(impulse,axis=1)>np.linalg.norm(net)*1.e-8
    local=impulse[sel]
    if len(local)==0:return None
    deg=np.degrees(np.arctan2(abs(local@t),local@n))
    worst=deg.argmax()
    v=np.sum(w[:,:,None]*gv[slot.reshape(w.shape)],axis=1)
    tang=abs((v[ids==0].mean(axis=0)-v[ids==1].mean(axis=0))@t)
    return dict(angle=angle,shift_h=shift,overlap_h=over,net_angle=math.degrees(math.atan2(abs(net@t),net@n)),
                tan_ratio=abs(net@t)/np.linalg.norm(net),relative_transverse_disp_per_step=dt*tang,
                n_active=len(local),worst_active_local_deg=deg[worst],
                worst_impulse_over_net=np.linalg.norm(local[worst])/np.linalg.norm(net),
                local_gt_5deg=int((deg>5).sum()),
                impulse_fraction_gt_5deg=(local[deg>5]@n).sum()/(net@n))
q=b.check_c307_section3_6_normals(eng,cells=12)
ref=[pair(a,[0,0]) for a in (0,22.5,30,45)]
assert all(abs(u['tan_ratio']-q['per_angle'][f"{u['angle']:g}deg"]['mu00']['tan_over_norm'])<1e-10 for u in ref)
rows=[pair(i/2,[dx,dy]) for i in range(91) for dx,dy in ((0,0),(.25,.25),(.25,0),(.5,.5),(.5,0))]
rows=[r for r in rows if r]
paper={"centered":ref,"reported":q,"same_overlap_0_to_45_half_degree_x_five_shifts":{
    "N":len(rows),"net_gt_5deg":len([r for r in rows if r['net_angle']>5]),
    "worst":max(rows,key=lambda r:r["net_angle"])},
    "normal_angle_probe":{str(a):b.check_c307_section3_6_normal_angle(np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]),np.array([1.,0.])) for a in [5,6]}}
print(json.dumps(paper,allow_nan=False,sort_keys=True,indent=2))
