"""Independent flat punch, same width at all phases. Local units um and GPa.
Pure solid periodic layer, laterally fixed, no granular packing.
From rest F=I everywhere; finite-speed load to prescribed closure then fixed walls.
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
print('cells phase width_cells Mach hold npt nload p_lid p_floor error_pct KE_over_W plastic_over_W unsolved lost beyond_floor_pct beyond_lid_pct final_error_height_um')
def test(c,phase,nx,mach,steps):
    w=nx/c
    h=(c+phase)/c
    initial=h/J
    bed=e.bed_from_bodies([e.Box((0.,0.,0.),(w,w,initial))],materials=(se,),friction=((.5,),),
                          box_um=(w,w,2.),cells_per_um=c,lid_um=initial)
    s=e.Engine(bed,transfer='double',touch_rule='local_gap',wall_touch_rule='local_gap',book_stops=True)
    n=math.floor((initial-h)/(w*mach*cp*s.dt))
    s.run(n,-mach*cp)
    dist=s.z_lid-bed.z_floor-h/w
    assert 0<=dist<=mach*cp*s.dt
    s.run(1,-dist/s.dt)
    load=s.frame()
    s.damping=.05*math.pi*cp*s.dt/(bed.z_lid0-bed.z_floor)
    s.run(steps-1000,0.)
    wait=s.frame()
    s.run(1000,0.)
    tail=s.frame()
    read=s.readings()
    assert abs(tail['lid_height_um']-h)<1.e-9
    assert abs(tail['p_floor_gpa']-tail['p_lid_gpa'])<.001
    vals=[1000*tail['p_lid_gpa'],1000*tail['p_floor_gpa'],100*(tail['p_lid_gpa']/.3-1),
          tail['e_kinetic']/tail['w_lid'],tail['d_plastic']/tail['w_lid'],
          sum(f['unsolved'] for f in (load,wait,tail)),tail['surface_points_lost'],
          read['beyond_floor_pct'][0],read['beyond_lid_pct'][0],tail['lid_height_um']-h]
    print(c,phase,nx,mach,steps,len(bed.x),n+1,*('%.10g'%v for v in vals))
    return vals
for c,n in ((8,8260),(12,12380),(14,14440)):
    for phase in (.499,.501):
        test(c,phase,4,.005,n)
for size,mach in ((4,.0025),(8,.005),(4,.001)):
    for phase in (.499,.501):
        test(12,phase,size,mach,12380)
