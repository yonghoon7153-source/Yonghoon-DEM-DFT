"""Closed-form coupled impulse and loss checks. DEVELOPMENT_DATA_ONLY, physics_result false."""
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

import suyoung_3d_shear_dev as d
# lower particle 0 cannot see the wall, transmits 2u. Particle 1 takes 2.5u normal.
# The lid slides: T=.3*2.5u=.75u. If both stuck to each other they would leave at .25u,
# demanding .50u on the lower one, more than .2*2u. Therefore lower .20u, upper .35u.
for speed,expected_t,expected in [(2.,.75,[.20,.35]),(.10,.30,[.1,.1]),(-2.,-.75,[-.20,-.35])]:
    nodes=d.WallNodes(8,20,20,mu_floor=.17,mu_lid=.30,book_stops=True)
    nodes.side[None]=(speed*u,0.)
    q=dict(m=[2.,1.],v=np.array([[0.,0.,1.],[0.,0.,.5]])*u,n=[[0,0,1]],mu=[.20],allow=[0],lid=(1.,[4*u,0.]))
    rows=[q, dict(m=[1.,1.],v=np.array([[.3,-.2,1.],[.3,-.2,.25]])*u,n=[[1,0,0]],mu=[.50],allow=[4*u],lid=(1.,[0.,0.])),
          dict(m=[1.,1.],v=np.array([[.3,-.2,-1.],[.3,-.2,-.25]])*u,n=[[1,0,0]],mu=[.50],allow=[4*u],floor=[0.,0.])]
    nodes.put(rows)
    old=nodes.b_old.to_numpy()
    old[:6]=np.vstack([r['v'] for r in rows])
    nodes.b_old.from_numpy(old)
    nodes.solve(0.)
    out=nodes.get()
    ans=out[0]
    print('w/u',speed,'iter',ans['sweeps'],'lam/u %.8f lid/u %.8f Tx/u %.8f pair_tau_x/u %.8f'%(ans['lam'][0]/u,ans['lid'][1]/u,ans['rub_lid'][1,0]/u,ans['tau'][0,0]/u),
          'final_vx/u',np.round(ans['v'][:,0]/u,8))
    assert ans['solved'] and abs(ans['lam'][0]/u-2)<1e-5 and abs(ans['lid'][1]/u-2.5)<1e-5
    assert max(abs(ans['v'][:,0]/u-expected))<1e-5 and abs(ans['rub_lid'][1,0]/u-expected_t)<1e-5
    def KE(v,m): return .5*np.dot(m,(v*v).sum(axis=1))
    kin=sum(KE(a['v'],r['m'])-KE(r['v'],r['m']) for r,a in zip(rows,out))/u**2
    W=nodes.s_side[None]/u**2
    losses=np.array([f[None] for f in (nodes.s_friction,nodes.s_rub,nodes.s_slip,nodes.s_stop)])/u**2
    err=W-kin-losses.sum()
    excess=max(max(np.linalg.norm(a['rub_'+w],axis=1)-mu*a[w]) for a in out for w,mu in [('lid',.30),('floor',.17)])/u
    print('combined rows delta_KE %.10g W %.10g pair_rub wall_rub gap stop'% (kin,W),
          np.round(losses,10),'energy_residual/u^2 %.9g max_over_own_cone/u %.9g'%(err,excess))
    assert abs(err)<1e-6 and excess<1e-12
    print('independent lid ratios',np.round(np.linalg.norm(out[1]['rub_lid'],axis=1)/out[1]['lid'],8),
          'floor',np.round(np.linalg.norm(out[2]['rub_floor'],axis=1)/out[2]['floor'],8))
# At exactly mu p the body can be sticking, even though the counter says "slipping".
nodes=d.WallNodes(1,1,1,mu_lid=.25)
nodes.side[None]=(.25,0.)
nodes.put([dict(m=[1.],v=[[0.,0.,1.]],n=[],mu=[],allow=[],lid=(1.,[0.]))])
nodes.solve(0.)
a=nodes.get()[0]
print("edge: slip speed",abs(.25-a['v'][0,0]),"reported slipping",nodes.s_lid_slips[None]/nodes.s_lid[None],"rub",nodes.s_rub[None])
