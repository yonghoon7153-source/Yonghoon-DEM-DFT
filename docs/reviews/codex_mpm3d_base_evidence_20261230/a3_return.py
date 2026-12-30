"""Known constitutive tests. No free-boundary solution is inferred from prescribed point paths.
DEVELOPMENT_DATA_ONLY, physics_result false. Pressure and shear in GPa.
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

G=se.e_gpa/(2*(1+se.nu))
K=se.e_gpa/(3*(1-2*se.nu))
Y=se.sigma_y_gpa
I=np.eye(3)
b=e.bed_from_bodies([e.Box((.125,.125,.125),(.375,.375,.375))],materials=(se,),friction=((.5,),),
                    box_um=(.5,.5,.5),cells_per_um=12,lid_um=.5)
s=e.Engine(b,transfer="double",touch_rule="local_gap",wall_touch_rule="local_gap")
N=len(b.x)
def drive(step,n):
    s.F.fill(0.)
    s.C.from_numpy(np.ascontiguousarray(np.broadcast_to(step/s.dt,(N,3,3)),dtype='f4'))
    for _ in range(n):
        s._p2g(s.nz)
    return I+s.F.to_numpy().astype(float)

def stress(F):
    U,sv,_=np.linalg.svd(F)
    L=np.log(sv)
    dev=L-L.mean(axis=-1,keepdims=True)
    tau=2*G*((U*dev[...,None,:])@U.swapaxes(-1,-2))+K*L.sum(axis=-1)[...,None,None]*I
    return np.linalg.det(F),math.sqrt(6)*G*np.linalg.norm(dev,axis=-1),tau

def independent(step,n):
    # Double precision spectral return using exponentials and full elastic F.
    F=I
    for _ in range(n):
        U,a,Vt=np.linalg.svd((I+step)@F)
        mean=np.log(np.linalg.det((I+step)@F))/3
        d=np.log(a)-mean
        d *= min(1., Y/(math.sqrt(6)*G*max(np.linalg.norm(d),1e-30)))
        F=(U*np.exp(mean+d))@Vt
    return F

print('confined: Jref Jtest Jrel_err eq_Y_ratio tauZZ_ref tauZZ_test; shear: same and tauXZ_ref tauXZ_test')
for n in (1000,4000):
    for axis in (2,0):
        A=np.zeros((3,3))
        A[axis,2]=math.expm1(-.5/n) if axis==2 else 4./n
        F=drive(A,n)[0]
        R=independent(A,n)
        J,eq,T=stress(F)
        J0,_,T0=stress(R)
        print(('compression' if axis==2 else 'shear'),n,*('%.11g'%v for v in [J0,J,J/J0-1,eq/Y,T0[axis,2],T[axis,2]]))
        if axis==2:
            assert abs(T0[2,2]-(K*(-.5)-2*Y/3))<1e-9
        assert abs(J/J0-1)<1.e-3 and abs(eq/Y-1)<1.e-3
# Full plastic shell, log radius t=ln(r/b) from -ln2 to zero, radial axis e_r=(.6,0,.8).
# tau_r=K log(J)-2Y/3, tau_t=tau_r+Y, sigma=tau/J.
# d sigma_r/d t=2Y/J, sigma_r(b)=0 give x=log(J)-2Y/(3K)=1-sqrt(1-4Y*t/K).
# The prescribed stretches attain this J with deviatoric direction (-2,1,1).
t=np.linspace(-math.log(2.),0.,N)
x=1.-np.sqrt(1.-4.*Y*t/K)
L=x+2.*Y/(3*K)
J0=np.exp(L)
P=-K*x[0]/J0[0]
er=np.array([.6,0.,.8])
Prr=np.outer(er,er)
for n in (200,1000):
    Ar=np.expm1((L/3-.12)/n)
    At=np.expm1((L/3+.06)/n)
    A=Ar[:,None,None]*Prr+At[:,None,None]*(I-Prr)
    F=drive(A,n)
    J,eq,T=stress(F)
    sigma=T/J[:,None,None]
    sr=er@sigma@er
    st=(np.trace(sigma,axis1=1,axis2=2)-sr)*.5
    int_p=float(np.sum((st[1:]-sr[1:]+st[:-1]-sr[:-1])*np.diff(t)))
    print('shell n=%d points=%d p_exact=%.10g p_boundary=%.10g p_integral=%.10g sigma_r_outer=%.9g max_dJrel=%.9g max_deqrel=%.9g'%(
        n,N,P,-sr[0],int_p,sr[-1],max(abs(J/J0-1)),max(abs(eq/Y-1))))
    assert max(abs(eq/Y-1))<.001 and max(abs(J/J0-1))<.001 and abs(int_p/P-1)<.001
# Larger than the incremental regime. This is not a production step.
A=np.zeros((3,3))
A[0,2]=1.
J,eq,T=stress(drive(A,1)[0])
print('outside_increment_range gamma=1 in one step J=%.10g tau_eq_over_Y=%.10g'%(J,eq/Y))
