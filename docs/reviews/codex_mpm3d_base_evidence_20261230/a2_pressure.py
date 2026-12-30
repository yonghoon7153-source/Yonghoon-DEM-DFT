"""Uniform equilibrium at 300 MPa, plane periodic sides, zero lid speed, local_gap.
DEVELOPMENT_DATA_ONLY, physics_result false. Reference volume and configuration match.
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

from scipy.optimize import brentq
p=.300
G=se.e_gpa/(2*(1+se.nu))
M=2*G*(1-se.nu)/(1-2*se.nu)
J=brentq(lambda s:-M*math.log(s)/s-p,.9,1.)
assert abs(2*G*math.log(J))<se.sigma_y_gpa
print("J=%.12f equilibrium p=%.6f GPa, M=%.10f GPa"%(J,p,M))
print("c phase solid inner/target initial; lid/target floor/target, interior/target at each interval")
for c,phase in [(12,0.),(12,.499),(12,.501),(12,.90),(8,.501),(16,.501)]:
    w=4/c
    h=(c+phase)/c
    b=e.bed_from_bodies([e.Box((0,0,0),(w,w,h))],materials=(se,),friction=((.5,),),
                        box_um=(w,w,2),cells_per_um=c,lid_um=h)
    b.body_pvol[:] /= J
    s=e.Engine(b,transfer='double',touch_rule='local_gap',wall_touch_rule='local_gap')
    F=np.zeros_like(b.C)
    F[:,2,2]=J-1.
    s.F.from_numpy(F)
    r=s.readings()
    print('%d %.3f %.9f %.9f'%(c,phase,r['solid_fraction'],r['p_inside_gpa']/p))
    assert abs(r['solid_fraction']-1.)<1e-6
    lid=bot=0.
    for end in (1,20,200,1000,3000):
        steps=end-s.steps
        s.run(steps,0.)
        f=s.frame()
        a=f['p_lid_gpa']/p
        d=f['p_floor_gpa']/p
        lid+=a*steps
        bot+=d*steps
        print(' interval_end %4d lid %.8f floor %.8f interior %.8f avg_since_0 %.8f %.8f'%(end,a,d,s.readings()['p_inside_gpa']/p,lid/end,bot/end))
