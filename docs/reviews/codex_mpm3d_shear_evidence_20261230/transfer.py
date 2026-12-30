"""C2. Compare transferred slope and motion measured from particle displacements.
DEVELOPMENT_DATA_ONLY / physics_result=false. One CPU thread. No registered packing.
"""
import math
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path.cwd()/"scripts"))
import test_suyoung_3d_shear_dev as T
S,E=T.S,T.E

def sample(sim,mat,servo,span=.08):
    # Single bed body of equal-mass points. Plate points excluded without using the layer kernel.
    b=sim.bed
    keep=b.body==0
    r0=sim.points()[keep]
    z=r0[:,2]-r0[:,2].mean()
    g0=sim.bed_shear[0]
    g_l=sim.lid_shear[0]
    cp=E.wave_speeds(mat)[0]
    sim.damping=E.s3d.compute_rayleigh_damp_coeff(.05,cp,b.z_lid0-b.z_floor,sim.dt)
    sim.upright=True
    sim.side_v=(.003*cp,0.)
    load=.3
    records=[]
    while sim.lid_shear[0]-g_l < span:
        v=E.old.compute_two_stage_servo_velocity(load,.3,.002*cp,.5) if servo else 0.
        sim.run(20,v)
        r=sim.frame()
        load=r['p_lid_gpa']
        records.append((load,sim.readings()['p_inside_gpa'],r['shear_lid_gpa'][0],r["unsolved"]))
        if len(records)>300:raise AssertionError("step budget")
    a=np.array(records)
    dx=(sim.points()[keep,0]-r0[:,0])
    dx-=b.lx_um*np.rint(dx/b.lx_um)
    nominal=sim.lid_shear[0]-g_l
    by_x=(z@dx)/(z@z)
    return [nominal,(sim.bed_shear[0]-g0)/nominal,by_x/nominal,
            *list(1000*a.mean(axis=0)[:3]),1000*load,int(a[:,3].sum())]

def solid(n,mu,off):
    E.start("cpu",threads=1)
    sim,mat,_=T.pressed(cells=8,off=off,p=.3,sigma_y=.426,plates=n,mu_plate=mu,transfer='double',mu_floor=1.,mu_lid=1.)
    return sample(sim,mat,True)

def open_side(n,mu,width,mode):
    # Fewer grains per unit horizontal area. Matched closure, NOT matched load.
    E.start("cpu",threads=1)
    se=E.material_se(sigma_y_gpa=.426)
    lx,ly=width/8, (10/8 if mode=="ball" else 4/8)
    if mode=="ball":
        bodies=[E.Sphere((lx/2,ly/2,.5),.5)]
    else:
        # footprint of width four cells, periodic y. Void is added along x.
        bodies=[E.Box((lx/2-.25,0,0),(lx/2+.25,ly,1.))]
    b=E.bed_from_bodies(bodies,materials=(se,),friction=[[.5]],box_um=(lx,ly,1.5),cells_per_um=8,lid_um=1.)
    b=S.with_plates(b,n,mu)
    sim=S.ShearEngine(b,mu_floor=1.,mu_lid=1.,transfer="double",touch_rule="local_gap",wall_touch_rule="local_gap")
    cp=E.wave_speeds(se)[0]
    close=.08 if mode=="ball" else .012
    count=math.ceil(close/(.005*cp*sim.dt*lx))
    sim.run(count,-close/(count*sim.dt*lx))
    sim.damping=.02
    sim.upright=True
    sim.run(600,0.)
    sim.frame()
    return sample(sim,se,False,.055)

def show(name,vals):
    print(name,"%.7f %.6f %.6f %.4f %.4f %.4f %.4f %d"%tuple(vals),flush=True)

if __name__=="__main__":
    print("kind plate_cells mu offset/width_cells gamma_lid slope/lid displacement/lid mean_lid_MPa mean_inside_MPa mean_tau_MPa last_lid_MPa unsolved")
    for n,mu,off in [(3,1.,-.45),(3,1.,0.),(3,1.,.25),(0,1.,-.45),(2,1.,-.45),(2,1.,.25),(3,.5,-.45),(3,.1,-.45),(3,0.,-.45)]:
        show(f"solid {n} {mu} {off}",solid(n,mu,off))
    for mode,width,n,mu in [("strip",4,3,1.),("strip",8,3,1.),("strip",16,3,1.),("strip",16,2,1.),
                           ("ball",10,3,1.),("ball",16,3,1.),("ball",10,3,.05)]:
        show(f"{mode} {n} {mu} {width}",open_side(n,mu,width,mode))
    for off in (-.50,-.49,-.25,.375,.49,.50,.51,.52):
        show(f"solid 3 1.0 {off}",solid(3,1.,off))
