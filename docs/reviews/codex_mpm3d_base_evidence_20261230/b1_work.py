"""Normal/tangential work in a periodic, confined column, fixed lid height.
DEVELOPMENT_DATA_ONLY, physics_result false. No bed or aggregate results.
"""
from pathlib import Path
import sys
import math
import itertools
import numpy as np
sys.path.insert(0, str(Path.cwd() / "scripts"))
import suyoung_3d_engine_v2 as e
e.start("cpu", threads=1)
se = e.material_se(sigma_y_gpa=0.426)
cp = e.wave_speeds(se)[0]
u = cp*0.005

import suyoung_3d_shear_dev as sh
from scipy.optimize import brentq
G=se.e_gpa/(2*(1+se.nu))
la=G*2*se.nu/(1-2*se.nu)
J=brentq(lambda s:-(la+2*G)*math.log(s)/s-.300,.9,1.)
def energies(s,V):
    v=s.v.to_numpy().astype(float)
    C=s.C.to_numpy().astype(float)
    E=np.log(np.linalg.svd(s.F.to_numpy().astype(float)+np.eye(3),compute_uv=False))
    k=.5*V*se.rho*((v*v).sum()+s.dx**2*(C*C).sum()/4.)
    el=V*(G*(E*E).sum()+.5*la*(E.sum(axis=1)**2).sum())
    return np.array([k,el])
def work(h,mu):
    c=12
    w=4./c
    bed=e.bed_from_bodies([e.Box((0.,0.,0.),(w,w,h/c))],materials=(se,),friction=((.5,),),
                          box_um=(w,w,2.),cells_per_um=c,lid_um=h/c)
    bed.body_pvol[:]/=J
    s=sh.ShearEngine(bed,transfer='double',touch_rule='local_gap',wall_touch_rule='local_gap',
                     book_stops=True,mu_lid=mu,mu_floor=mu)
    F=np.zeros_like(bed.C)
    F[:,2,2]=J-1.
    s.F.from_numpy(F)
    # Decay of initial wall transients; no damping during side motion.
    s.damping=.02
    s.run(1500,0.)
    s.damping=0.
    initial=s.frame()
    k0=energies(s,bed.body_pvol[0])
    vel=np.array([.6,.8])*cp*.001
    s.side_v=tuple(vel)
    nc=math.ceil(.08*(s.z_lid-bed.z_floor)/(np.linalg.norm(vel)*s.dt*20))
    rows=[]
    for _ in range(nc):
        s.run(20,0.)
        q=s.frame()
        rows.append([q['shear_lid_gpa']@vel/np.linalg.norm(vel),
                     -q['shear_floor_gpa']@vel/np.linalg.norm(vel),
                     q['p_lid_gpa'],q['slipping_lid'],q['p_floor_gpa']])
    rows=np.array(rows)
    tau,floor,pl,slip,pf=rows[-nc//4:].mean(axis=0)
    assert np.max(rows[:,0]-mu*rows[:,2])<1.e-7
    W=math.fsum(rows[:,0])*np.linalg.norm(vel)*20*s.dt*bed.area
    k1=energies(s,bed.body_pvol[0])
    diff=lambda key:q[key]-initial[key]
    losses=[diff(k) for k in ['d_rub','d_plastic','d_stop','d_slip','d_friction','d_damping']]
    R=W-sum(k1-k0)-sum(losses)
    print('cells=%.3f mu=%.3g steps=%d late lid/floor MPa %.6f %.6f shear MPa %.6f %.6f tau/Yshear=%.7f cap_fraction=%.7f'%(
        h,mu,20*nc,1000*pl,1000*pf,1000*tau,1000*floor,tau*math.sqrt(3)/.426,slip))
    print('W=%.10g W_relative_error=%.3g; fractions dK dU rub plastic stop gap pair damp residual reported_residual'%(
        W,diff('w_side')/W-1.),*('%.8g'%(v/W) for v in [*(k1-k0),*losses,R,diff('remainder')]))
    print('command gamma=%.7f mass-slope gamma=%.7f'%(np.linalg.norm(s.side_travel)/(s.z_lid-s.bed.z_floor),np.linalg.norm(q['bed_shear'])))
    assert abs(W-diff('w_side'))<1.e-6*W
    assert abs(R-diff('remainder'))<1.e-3*W
for mu in (.30,1.5):
    for h in (12.,11.55,11.5001):
        work(h,mu)
