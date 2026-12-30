"""The same flat layer as the reviewer's (confined, one grain thick or n layers), but pressed the way stages 3 and 4 press: the lid is moved until the load is 300 MPa and held there by the load.
Asked: how far the resting height lies from the exact one, in cells, for resting places all over a cell."""
import sys,math,numpy as np
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[3]/'scripts')); import suyoung_3d_engine_v2 as e
e.start('cpu',threads=1); se=e.material_se(sigma_y_gpa=.426); cp=e.wave_speeds(se)[0]; M=se.e_gpa*(1-se.nu)/(1+se.nu)/(1-2*se.nu); lo,hi=.98,1.
for _ in range(60):
    mid=.5*(lo+hi); lo,hi=(mid,hi) if -M*math.log(mid)/mid>.300 else (lo,mid)
J=mid
def trial(c,n,phase):
    w=4/c; h=(c*n+phase)/c; H=h/J; bodies=[e.Box((0.,0.,H*i/n),(w,w,H*(i+1)/n)) for i in range(n)]
    bed=e.bed_from_bodies(bodies,materials=(se,),friction=((.5,),),box_um=(w,w,H+1.),cells_per_um=c,lid_um=H); s=e.Engine(bed,transfer='double',touch_rule='local_gap',wall_touch_rule='local_gap',**({} if n==1 else dict(n_colours=(min(3,n),))))
    v=.005*cp; s.run(max(1,math.floor((H-h)*c*.90/(v*s.dt*c))),-v); s.damping=.05*math.pi*cp*s.dt/(bed.z_lid0-bed.z_floor); k=(M/(H*c))                     # GPa per cell of lid way
    for j in range(170 if n==1 else 420):
        f=s.frame(); miss=.300-.5*(f['p_lid_gpa']+f['p_floor_gpa']) if j else .03; s.run(100,-max(-.2*v,min(.2*v,.12*miss/k/c*1./(100*s.dt)*c/c)))
    q=[]; 
    for j in range(20): s.run(50,0.); f=s.frame(); q.append((f['p_lid_gpa']*1e3,f['p_floor_gpa']*1e3,s.readings()['p_inside_gpa']*1e3))
    q=np.mean(q,0); z=(s.z_lid-bed.z_floor); exact=h*c+ (300-q[0])/1e3/k; got=z*w*c if z<5 else z
    return got,exact,q
if __name__=='__main__':
    c,n=int(sys.argv[1]),int(sys.argv[2])
    for ph in map(float,sys.argv[3:]):
        g,x,q=trial(c,n,ph); print(f'{c} 칸 · {n} 층 · 정답 자리 {ph:+.2f} 칸 | 멈춘 높이 − 정답 = {g-x:+.4f} 칸 | 판 {q[0]:.1f} · 바닥 {q[1]:.1f} · 안쪽 {q[2]:.1f} MPa',flush=True)
