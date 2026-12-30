"""Equilibrium pressure average versus force path. DEVELOPMENT_DATA_ONLY, physics_result false."""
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

from scipy.optimize import brentq
am=e.material_am()
mats=(se,am)
def stretch(m,p):
    K=m.e_gpa/(3*(1-2*m.nu))
    return brentq(lambda f:-3*K*math.log(f)/f**3-p,.9,1.1)
for axis,portion in ((0,.25),(2,.5),(2,.25)):
    # Reference positions could be separately stress-free. Given hydrostatic pressure,
    # analytically the two current tractions at the interface are equal.
    d=1.
    lo=np.zeros(3)
    hi=np.ones(3)
    b1=hi.copy(); b1[axis]=portion
    b2=lo.copy(); b2[axis]=portion
    b=e.bed_from_bodies([e.Box(lo,b1,material=1),e.Box(b2,hi,material=0)],materials=mats,
                        friction=np.full((2,2),.5),box_um=(d,d,d),cells_per_um=12,lid_um=d)
    f=np.array([stretch(m,.3) for m in mats])
    mat=b.body_material[b.body]
    b.body_pvol[:]/=f[b.body_material]**3
    s=e.Engine(b,transfer='double',touch_rule='local_gap',wall_touch_rule='local_gap')
    s.F.from_numpy(((f[mat]-1)[:,None,None]*np.eye(3)).astype('f4'))
    r=s.readings()
    inside=portion if axis==0 else 2*max(0.,portion-.25)
    top=portion if axis==0 else 0.
    print('axis %d AM_width %.2f analytical AM inside=%.5f lid=%.5f p=.300 solid=1 -> read %.8f %.8f GPa %.9f ref_void=%.8f'%(
        axis,portion,inside,top,r['share_inside'][1],r['p_inside_gpa'],r['solid_fraction'],1-b.solid_volume()))
    assert abs(r['share_inside'][1]-inside)<1e-4 and abs(r['p_inside_gpa']-.3)<1e-4 and abs(r['solid_fraction']-1)<1e-6
    if axis==0:
        s.run(1,0.)
        q=s.frame()
        print('one step lid and floor, measured AM lid ratio',*(round(x,8) for x in
            (q['p_lid_gpa'],q['p_floor_gpa'],q['lid_by_body_gpa'][0]/q['p_lid_gpa'])))
        s.F.fill(0.)
        assert np.isnan(s.readings()['share_inside']).all()
        # One component in tension with the total compressive.
        t=[stretch(se,.30),stretch(am,-.01)]
        s.F.from_numpy(((np.array(t)[mat]-1)[:,None,None]*np.eye(3)).astype('f4'))
        r=s.readings()
        print('mixed signs p_inside=%.9g undefined=%s'%(r['p_inside_gpa'],np.isnan(r['share_inside']).all()))
        assert np.isnan(r['share_inside']).all()
