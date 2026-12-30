"""Two free slabs with parallel faces meet (the reviewer's A2-2), faces tilted by a given angle.  Asked is not the first impulse of all but how much PRESSURE the pair carries at which true gap:
from the momentum of one slab, averaged over 12 steps."""
import sys,math,numpy as np
H=__import__('pathlib').Path(__file__).resolve(); sys.path[:0]=[str(H.parents[3]/'scripts'),str(H.parents[1]/'agy_mpm3d_base_evidence_20261230')]
import suyoung_3d_engine_v2 as eng, importlib.util as iu, io, contextlib
s=iu.spec_from_file_location('a2',sys.path[1]+'/attack_a2_local_gap.py'); src=open(s.origin,encoding='utf-8').read(); ns={}; i=src.index('def make_closed_slab'); j=src.index('def test_tilted_planes'); exec('import numpy as np\n'+src[i:j],ns); slab=ns['make_closed_slab']
eng.start('cpu',threads=1); m=eng.material_se(sigma_y_gpa=10.); rho=m.rho if hasattr(m,'rho') else m.density
def go(cells,deg,rule='local_gap',mach=.005):
    lx,ly,lz=4.,1.,4.; nx,ny,nz=int(lx*cells),int(ly*cells),int(lz*cells)+12; dx=1/nx; kf=4; zf=kf*dx; a=math.radians(deg); n=np.array([math.sin(a),0,math.cos(a)]); t=np.array([-math.cos(a),0,math.sin(a)]); ctr=np.array([2.013,.5,2.021]); cp=eng.wave_speeds(m)[0]; v0=mach*cp; g0=.55/cells
    A=slab(ctr,n,t,-.60-g0,-g0,.90,ly,cells); B=slab(ctr,n,t,g0,.60+g0,.90,ly,cells); L=lambda q:(q/lx+np.array([0,0,zf])); x=np.vstack([L(A[0]),L(B[0])]); mx=np.vstack([L(A[1]),L(B[1])])
    for q in (x,mx): q[:,0]%=1.; q[:,1]%=ly/lx
    v=np.zeros((len(x),3),np.float32); v[:len(A[0])]=v0*n; v[len(A[0]):]=-v0*n
    bed=eng.Bed(lx_um=lx,ly_um=ly,nx=nx,ny=ny,nz=nz,k_floor=kf,z_lid0=zf+3.8/lx,materials=(m,),friction=np.array([[0.]]),x=x,v=v,C=np.zeros((len(x),3,3),np.float32),body=np.array([0]*len(A[0])+[1]*len(B[0]),np.int32),body_material=np.array([0,0],np.int32),
        body_pvol=np.array([A[2]/lx**3/len(A[0]),B[2]/lx**3/len(B[0])]),body_accel=np.zeros((2,3)),body_curvature=np.zeros(2),mx=mx,mbody=np.array([0]*len(A[1])+[1]*len(B[1]),np.int32),marea=np.array([A[3]/lx**2/len(A[1])]*len(A[1])+[B[3]/lx**2/len(B[1])]*len(B[1])))
    e=eng.Engine(bed,contact_rule='simultaneous',touch_rule=rule,wall_touch_rule='none',transfer='double',damping=0.); mass=rho*A[2]; area=1.8*ly; q0=float((e.v.to_numpy()[:len(A[0])]@n).mean()); out={}; lowest=9; pmax=0
    for k in range(400):
        e.run(12,0.); q1=float((e.v.to_numpy()[:len(A[0])]@n).mean()); p=1e3*mass*(q0-q1)/(area*12*e.dt*lx); q0=q1; M=e._um(e.mx.to_numpy())-ctr; ta=M@t; ua=M@n; w=np.abs(ta)<.45; one=bed.mbody==0; near=np.abs(ua)<.3
        gap=(ua[w&~one&near].mean()-ua[w&one&near].mean())*cells; lowest=min(lowest,gap); pmax=max(pmax,p)
        for lim in (.5,5,20,60): 
            if p>lim and lim not in out: out[lim]=gap
        if q1<0: break
    print(f'{cells:2d} 칸 · {deg:4.1f}° · {rule:9s} | 힘이 이만큼 실릴 때의 실제 틈 (칸): '+' · '.join(f'{l:g} MPa {out[l]:+.3f}' if l in out else f'{l:g} MPa —' for l in (.5,5,20,60))+f' | 가장 가까울 때 {lowest:+.3f} (최고 {pmax:.0f} MPa)',flush=True)
for q in sys.argv[1:]:
    c,d=q.split(':'); go(int(c),float(d))
