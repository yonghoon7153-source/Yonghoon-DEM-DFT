"""Independent flat punch, same width at all phases. Local units um and GPa.
Pure solid periodic layers, laterally fixed, no granular packing.
Exact static strain or motion from stress-free state to prescribed height.
DEVELOPMENT_DATA_ONLY, physics_result false.
"""
from pathlib import Path
import sys, math
import numpy as np
sys.path.insert(0,str(Path.cwd()/'scripts'))
import suyoung_3d_engine_v2 as e
e.start('cpu',threads=1)
se=e.material_se(sigma_y_gpa=.426)
cp=e.wave_speeds(se)[0]
M=se.e_gpa*(1.-se.nu)/(1.+se.nu)/(1.-2*se.nu)
lo,hi=.98,1.
for _ in range(60):
    mid=.5*(lo+hi)
    if -M*math.log(mid)/mid>.300: lo=mid
    else: hi=mid
J=mid
print('flat manufactured layer, J',J,'M GPa',M,'unconstrained lateral motion excluded')
print('height_um layers initialisation endpoint p_lid p_floor interior KE_over_reference_elastic unsolved lost')
def trial(layers,height,load,intervals):
    c=12
    w=3./c
    initial=height/J if load else height
    # Tiling the plane instead of sampling a whole bed. No lateral or tangential mismatch.
    bodies=[e.Box((0.,0.,initial*i/layers),(w,w,initial*(i+1)/layers)) for i in range(layers)]
    bed=e.bed_from_bodies(bodies,materials=(se,),friction=((.5,),),
                          box_um=(w,w,12.),cells_per_um=c,lid_um=initial)
    if not load:
        bed.body_pvol[:]/=J
    s=e.Engine(bed,transfer='double',touch_rule='local_gap',wall_touch_rule='local_gap',
               n_colours=(min(3,layers),))
    if load:
        n=math.ceil((initial-height)/(w*.005*cp*s.dt))
        s.run(n,-(initial-height)/(n*s.dt*w))
        s.frame()
    else:
        F1=np.zeros_like(bed.C)
        F1[:,2,2]=J-1.
        s.F.from_numpy(F1)
    assert abs((s.z_lid-bed.z_floor)*w-height)<1e-8
    s.damping=.05*math.pi*cp*s.dt/(bed.z_lid0-bed.z_floor)
    Uref=.5*M*math.log(J)**2*bed.solid_volume()
    end=0
    for n in intervals:
        s.run(n,0.)
        end+=n
        f=s.frame()
        print(height,layers,('motion' if load else 'static'),end,
              *('%.8g'%x for x in (1000*f['p_lid_gpa'],1000*f['p_floor_gpa'],1000*s.readings()['p_inside_gpa'],
                                    f['e_kinetic']/Uref,f['unsolved'],f['surface_points_lost'])))
for h in (9.,9.+4.501/12):
    for m in (1,9):
        trial(m,h,False,[20,380,600,2000,1000])
trial(9,9.+4.501/12,True,[20,380,600,3000,7380,1000])
