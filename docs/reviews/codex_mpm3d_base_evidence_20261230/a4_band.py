"""Closed vs half-open height cuts. Synthetic point snapshots, no bed press.
DEVELOPMENT_DATA_ONLY, physics_result false. Lengths in um.
"""
import sys,math
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0,str(Path.cwd()/'scripts'))
import suyoung_3d_engine_v2 as e
import suyoung_3d_stage4_run as r
import make_suyoung_3d_stage4_block as mk
p=mk.plan()
e.start('cpu',threads=1)
mats=(e.material_am(),e.material_se(sigma_y_gpa=.426))
def linear_scale(m):
    K=m.e_gpa/(3*(1-2*m.nu))
    return brentq(lambda t:-3*K*math.log(t)/t**3-.3,.95,1.)
stretch=np.array(list(map(linear_scale,mats)))
print('Analytic volume fraction=1, pressure=.300 GPa, AM share=.5 throughout height')
print('c cells points on_top_cut on_bottom_cut inside recount mean_agrees share_diff verdict')
for c in (8,12,14):
    w=4./c
    for height in (9*c,9*c+1):
        h=height/c
        b=e.bed_from_bodies([e.Box((0,0,0),(w/2,w,h),material=0),e.Box((w/2,0,0),(w,w,h),material=1)],
                   materials=mats,friction=np.full((2,2),.5),box_um=(w,w,11.),cells_per_um=c,lid_um=h)
        b.info['n_am']=1
        b.body_pvol[:]/=stretch**3
        s=e.Engine(b,transfer='double',touch_rule='local_gap',wall_touch_rule='local_gap')
        s.F.from_numpy(((stretch[b.body]-1.)[:,None,None]*np.eye(3)).astype('f4'))
        z=(s.x.to_numpy()[:,2]-b.z_floor)*w
        table=r.loads(b,z,s.F.to_numpy(),h)
        a,q=r.share_of(table,w*w)
        read=s.readings()
        x,t=read['share_inside'][0],read['p_inside_gpa']
        av=dict(share=x,solid=read['solid_fraction'],p_inside_gpa=t,p_lid_gpa=.300)
        why=r.why_not_read(p,av,dict(am_share_inside=x,p_inside_gpa=t),a,q)
        assert abs(x-a)<.001
        print(c,height,len(z),np.sum(z==.75*h),np.sum(z==.25*h),'%.8f %.8f'%(t,q),abs(t/.3-1)<=.01,
              '%.9g'%abs(x-a),why or 'read')
