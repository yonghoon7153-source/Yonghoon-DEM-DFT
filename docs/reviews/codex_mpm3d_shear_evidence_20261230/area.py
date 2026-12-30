"""C2 and B3. Same starting strip width, different empty space. Match target load, report realized loads.
DEVELOPMENT_DATA_ONLY / physics_result=false. No registered bed. Strips repeat along y.
"""
from cuts import E,S,np
import math
def setup(width):
    E.start("cpu",threads=1)
    mat=E.material_se(sigma_y_gpa=.426)
    lx,ly=width/8,.5
    block=E.Box((lx/2-.25,0,0),(lx/2+.25,ly,1.))
    source=E.bed_from_bodies([block],materials=(mat,),friction=[[.5]],box_um=(lx,ly,1.5),cells_per_um=8,lid_um=1.)
    b=S.with_plates(source,3,1.)
    sim=S.ShearEngine(b,mu_floor=1.,mu_lid=1.,transfer='double',touch_rule='local_gap',wall_touch_rule='local_gap')
    cp=E.wave_speeds(mat)[0]
    close=.004*width/4
    n=math.ceil(close/(lx*.0025*cp*sim.dt))
    sim.run(n,-close/(lx*n*sim.dt))
    sim.damping=.02
    sim.upright=True
    sim.run(400,0.)
    sim.frame()
    sim.damping=E.s3d.compute_rayleigh_damp_coeff(.05,cp,b.z_lid0-b.z_floor,sim.dt)
    sim.run(20,0.)
    initial=sim.frame()['p_lid_gpa']
    return sim,.0025*cp,initial

def step(sim,v,ema):
    cmd=E.old.compute_two_stage_servo_velocity(ema,.1,v,10.)
    sim.run(20,cmd)
    row=sim.frame()
    p=row['p_lid_gpa']
    return ema+(p-ema)/40, [p,row['p_floor_gpa'],sim.readings()['p_inside_gpa'],row['unsolved']]
def go(width):
    sim,v,ema=setup(width)
    base=[]
    for i in range(300):
        ema,r=step(sim,v,ema)
        base.append(r)
    state=sim.state()
    print("width",width,"initial area fraction",4/width,"last 50 preparation frames MPa (lid, floor, inside)",np.round(1000*np.mean(base[-50:],axis=0)[:3],4).tolist(),
          "unsolved (controlled)",int(sum(r[3] for r in base)))
    mask=sim.bed.body==0
    start=sim.points()[mask]
    z=start[:,2]-start[:,2].mean()
    count=math.ceil(.04*(sim.z_lid-sim.bed.z_floor-6*sim.bed.dx)/(v*20*sim.dt))
    for ratio in (0,1):
        sim.set_state(state)
        sim.side_v=(v*ratio,0.)
        g0=sim.bed_shear[0]
        c=ema
        path=[]
        for i in range(count):
            c,r=step(sim,v,c)
            path.append(r)
        q=np.asarray(path)
        dx=sim.points()[mask,0]-start[:,0]
        dx-=sim.bed.lx_um*np.rint(dx/sim.bed.lx_um)
        g=sim.lid_shear[0]
        received=sim.bed_shear[0]-g0
        print("  speed ratio",ratio,"steps",count*20,"mean lid, floor, inside MPa",np.round(1000*q[:,:3].mean(0),4).tolist(),
              "lid span MPa",np.round(1000*np.array([q[:,0].min(),q[:,0].max()]),3).tolist(),
              "unsolved",int(q[:,3].sum()),"gamma_lid",g,"gamma_bed",received,
              "by slope and by displacement", (received/g,(z@dx)/(z@z)/g) if g else None)
if __name__=="__main__":
    for width in (4,8,16):
        go(width)
