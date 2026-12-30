"""Isolate stop accounting on the Book fixture. No change to the solver or the test file.
DEVELOPMENT_DATA_ONLY / physics_result=false. Two spheres, one CPU thread.
"""
from cuts import E,S,np
from ledger import W,accounted
def one(thick,flag,speed):
    E.start("cpu",threads=1)
    se=E.material_se(sigma_y_gpa=.426)
    shapes=[E.Sphere((.6,.75,.5),.5,0),E.Sphere((1.85,.75,.5),.5,1)]
    b=E.bed_from_bodies(shapes,materials=(E.material_am(),se),friction=np.full((2,2),.5),
                        box_um=(2.5,1.5,1.4),cells_per_um=8,lid_um=1.)
    cp=E.wave_speeds(se)[0]
    press=.005*cp
    if thick:b=S.with_plates(b,thick,1.,-press)
    sim=S.ShearEngine(b,mu_floor=1.,mu_lid=1.,transfer='double',book_stops=flag,
                      touch_rule='local_gap',wall_touch_rule='local_gap')
    sim.run(round(.1/(b.lx_um*press*sim.dt)),-press)
    sim.damping=E.s3d.compute_rayleigh_damp_coeff(.05,cp,b.z_lid0-b.z_floor,sim.dt)
    sim.upright=True
    sim.run(200,0.)
    a=sim.frame()
    sim.side_v=(speed*cp,0.)
    failures=a['unsolved']
    while sim.lid_shear[0]<.15:
        sim.run(20,0.)
        f=sim.frame()
        failures+=f['unsolved']
    r0=a['remainder']/W(a)
    r1=f['remainder']/W(f)
    dr=(W(f)-W(a))-(accounted(f)-accounted(a))
    assert abs((f['remainder']-a['remainder'])-dr)<1e-13
    print("plates",thick,"book_stops",flag,"side Mach",speed,"steps",f["steps"],
          "R/W percent before %.6f after %.6f stop %.6f shear-only dR/Wside %.6f"%
          (100*r0,100*r1,100*f["d_stop"]/W(f),100*dr/f["w_side"]),"unsolved",failures)
    return sim.state(),f
if __name__=="__main__":
    for t,speed in ((0,.004),(3,.004),(3,.0025)):
        x,a=one(t,False,speed)
        y,b=one(t,True,speed)
        changed=[k for k in x if x[k].tobytes()!=y[k].tobytes()]
        balance=a['remainder']-b['remainder']-b['d_stop']
        print("  changed arrays",changed,"Roff-Ron-stop",balance)
        assert set(changed)=={"sums"} and abs(balance)<1.e-13
