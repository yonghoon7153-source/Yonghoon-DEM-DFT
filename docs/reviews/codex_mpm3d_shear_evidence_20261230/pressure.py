"""Flat SE layer, 300 MPa. Actual load-controlled steps after a controlled starting height.
DEVELOPMENT_DATA_ONLY / physics_result=false. No production bed.
"""
import numpy as np
from cuts import E, S
import test_suyoung_3d_shear_dev as T

def test(plate,off):
    E.start("cpu",threads=1)
    sim,mat,_=T.pressed(cells=8,off=off,p=.30,settle=600,sigma_y=.426,plates=plate,mu_plate=1.,
                        transfer='double',mu_floor=1.,mu_lid=1.)
    cp=E.wave_speeds(mat)[0]
    h=sim.z_lid
    sim.upright=True
    # At fixed height compare 3 levels of damping on the same state.
    coeff=E.s3d.compute_rayleigh_damp_coeff(.05,cp,sim.bed.z_lid0-sim.bed.z_floor,sim.dt)
    initial=sim.state()
    locked=[]
    for c in [0.,.05,coeff]:
        sim.set_state(initial)
        sim.damping=c
        sim.run(200,0.)
        f=sim.frame()
        locked.append([f['p_lid_gpa']*1000,sim.readings()['p_inside_gpa']*1000])
    print("plate",plate,"offset",off,"c %.9f"%coeff,"fixed lid/inside MPa (0, .05 direct, recipe)",np.round(locked,3).tolist())
    # Last locked case is the initial condition. The servo sees the previous height frame.
    ema=f['p_lid_gpa']
    samples=[]
    for i in range(360):
        v=E.old.compute_two_stage_servo_velocity(ema,.3,.0025*cp,10.)
        sim.run(20,v)
        f=sim.frame()
        ema+=(f['p_lid_gpa']-ema)/40.
        samples.append([1000*f['p_lid_gpa'],1000*f['p_floor_gpa'],1000*sim.readings()['p_inside_gpa'],
                        (sim.z_lid-h)/sim.bed.dx, f["unsolved"]])
    a=np.asarray(samples[-60:])
    print("  final 60 frames: lid floor inside MPa dH_cells (vs original compressed stack) unsolved mean",np.round(a.mean(0),6).tolist(),
          "lid range",np.round([a[:,0].min(),a[:,0].max()],3).tolist(),"inside range",np.round([a[:,2].min(),a[:,2].max()],3).tolist(),
          "inside error_pct %.4f"%(a[:,2].mean()/3-100),"unsolved total",int(np.sum(np.asarray(samples)[:,4])))

if __name__=='__main__':
    for plate,offs in [(3,[0.,-.45,.49,.51,.53]),(0,[.49,.51])]:
        for off in offs: test(plate,off)
