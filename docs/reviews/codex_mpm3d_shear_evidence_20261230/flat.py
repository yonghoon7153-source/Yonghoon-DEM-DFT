"""Matched synthetic starts. Plate transfer versus pressure and controller on a 3x3x8 periodic column.
This isolates the shear window, not the registered packing. DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from cuts import E,np
import test_suyoung_3d_shear_dev as T

def run(target):
    E.start("cpu",threads=1)
    sim,mat,_=T.pressed(cells=8,p=target,off=0.,plates=3,sigma_y=.426,mu_plate=1.,
                        mu_floor=1.,mu_lid=1.,transfer="double",settle=600)
    b=sim.bed
    cp=E.wave_speeds(mat)[0]
    sim.damping=E.s3d.compute_rayleigh_damp_coeff(.05,cp,b.z_lid0-b.z_floor,sim.dt)
    sim.upright=True
    ref=sim.state()
    dirs=sim.bed.body==0
    start=sim.points()[dirs]
    z=start[:,2]-start[:,2].mean()
    for gain,window in [(10.,40),(.5,40),(.5,1)]:
        sim.set_state(ref)
        sim.side_v=(.0025*cp,0.)
        p=target
        trace=[]
        while sim.lid_shear[0]<.10:
            u=E.old.compute_two_stage_servo_velocity(p,target,.0025*cp,gain)
            sim.run(20,u)
            fr=sim.frame()
            p+=(fr['p_lid_gpa']-p)/window
            trace.append((fr['p_lid_gpa'],fr['p_floor_gpa'],sim.readings()['p_inside_gpa'],fr["unsolved"],fr['at_limit_lid']))
            if len(trace)>150:raise AssertionError
        a=np.asarray(trace)
        r=sim.points()[dirs,0]-start[:,0]
        r-=np.rint(r/b.lx_um)*b.lx_um
        lid=sim.lid_shear[0]
        print("target",target,"kp",gain,"window",window,"frames",len(a),"lid",lid,
              "transfer by v, x",sim.bed_shear[0]/lid,(z@r)/(z@z)/lid,"mean (lid, floor, inside) MPa",np.round(a[:,:3].mean(0)*1000,3).tolist(),
              "wall span MPa",np.round(1000*np.array([a[:,0].min(),a[:,0].max()]),3).tolist(),
              "mean limit",round(a[:,4].mean(),5),"unsolved",int(a[:,3].sum()))
if __name__=="__main__":
    for p in (.1,.3):run(p)
