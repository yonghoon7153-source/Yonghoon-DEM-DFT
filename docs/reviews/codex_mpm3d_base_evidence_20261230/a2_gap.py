"""First-step impulse at a known interface. DEVELOPMENT_DATA_ONLY, physics_result false.
Velocity jump u, no overlap, no prior elastic strain. Measure impulses, not final bulk stress.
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

print("c shape axial angle phase grid_gap N eligible hit Jn/Jclosed Jn/Jtouch min_allowed/u")
for c in (12,8,16):
    for shape in ('plane','sphere'):
        bodies=([e.Box((1.,1.,.5),(2.,2.,1.5)), e.Box((1.,1.,1.5),(2.,2.,2.5))] if shape=='plane'
                else [e.Sphere((1.5,1.5,z),.5) for z in (1.,2.)])
        b=e.bed_from_bodies(bodies,materials=(se,),friction=((.5,),),
                            box_um=(3,3,3),cells_per_um=c,lid_um=3.)
        s=e.Engine(b,transfer="double",touch_rule="local_gap",wall_touch_rule="local_gap")
        mid=np.array([.5,.5,.5+b.z_floor])
        assert u*s.dt/b.dx<.002
        print('approach/step %.9g cell'%(u*s.dt/b.dx))
        for ratio,angle,phase in ([(1.,a,ph) for a in (0,22.5,45) for ph in (0.,.37)] if shape=='plane'
                                  else [(f,0,p) for f in (1.,.8,.6) for p in (0.,.37)]):
            t=math.radians(angle)
            R=np.array([[math.cos(t),0.,math.sin(t)],[0.,1.,0.],[-math.sin(t),0.,math.cos(t)]])
            normal=R[:,2]
            M=R@np.diag([ratio**-.5,ratio**-.5,ratio])
            O=mid+[0,0,b.dx*phase]
            for gap in (0.,.01,.05,.10,.20):
                def points(P,body):
                    return (P-mid)@M.T+O+np.outer(body-.5,normal)*gap*b.dx
                s.x.from_numpy(points(b.x,b.body))
                s.mx.from_numpy(points(b.mx,b.mbody))
                s.v.from_numpy(np.outer(.5-b.body,normal*u).astype('f4'))
                s.F.fill(0.)
                s.C.fill(0.)
                lid=s.z_lid*s.inv_dx
                s._p2g(s.nz)
                s._grid_speeds(s.nz,0.)
                assert s._find_nodes(lid,s.nz)!=1
                s._surface_sums()
                s._allowances(lid)
                ns=s.ns
                ns.solve(0.)
                n=ns.n_q[None]
                at=np.array(np.unravel_index(ns.q_at.to_numpy()[:n],(s.nx,s.ny,s.nz))).T
                loc=(at*b.dx-O)@R*b.lx_um
                use=(ns.q_nb.to_numpy()[:n]==2)
                if shape=='plane':
                    # Central patch only. No data from the free sides in this estimate.
                    use &= np.max(abs(loc[:,:2]),axis=1)<=.20
                ib=ns.q_b0.to_numpy()[:n][use]
                ip=ns.q_p0.to_numpy()[:n][use]
                m=ns.b_m.to_numpy().astype(float)
                able=np.minimum(m[ib],m[ib+1])>s.cut_contact
                ip,ib=ip[able],ib[able]
                assert len(ip)>0
                reduced=1./(1./m[ib]+1./m[ib+1])
                sign=1-2*ns.b_colour.to_numpy()[ib]
                impulse=ns.p_lam.to_numpy()[ip,None]*ns.p_n.to_numpy()[ip]+ns.p_tau.to_numpy()[ip]
                j=float((sign*(impulse@normal)).sum())
                closed=u*sum(reduced)
                if gap==0.:
                    touch=j
                print('%2d %s %.1f %4.1f %.2f %.2f %d %d %d %.8f %.8f %.6g'%(
                      c,shape,ratio,angle,phase,gap,sum(use),len(ip),sum(ns.p_lam.to_numpy()[ip]>0),
                      j/closed,j/touch if touch>0 else float("nan"),min(ns.p_allow.to_numpy()[ip])/u))
                if shape=='plane' and angle==0:
                    assert abs(j/closed-(1. if gap==0 else 0.))<.001
