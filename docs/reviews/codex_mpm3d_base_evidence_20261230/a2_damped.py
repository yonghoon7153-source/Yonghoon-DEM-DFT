"""Hold damping ratio 0.05. Cold start vs prescribed equilibrium. Periodic solid column with known pressure.
Local test only. DEVELOPMENT_DATA_ONLY, physics_result false.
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

from scipy.optimize import brentq
p=.300
G=se.e_gpa/(2*(1+se.nu))
M=2*G*(1-se.nu)/(1-2*se.nu)
J=brentq(lambda s:-M*math.log(s)/s-p,.9,1.)
print("E=%.3f nu=%.2f Y=%.3f p=%.3f J=%.12g yield_check=%.10g"%(se.e_gpa,se.nu,se.sigma_y_gpa,p,J,-2*G*math.log(J)))
print("zeta=.05 during hold, damping=zeta*pi*cp*dt/H0")
print("c height_um phase mode n_load n_hold factor_coeff predicted_mpa lid1_mpa floor1_mpa lid20_mpa floor20_mpa end_lid_mpa end_floor_mpa")
for c,length,phase in [(12,10,.499),(12,10,.501),(8,1,.499),(8,1,.501),(12,1,.501),(16,1,.501)]:
    h=length+phase/c
    w=4./c
    for mode in (['stress','motion'] if length<=1.1 else ['stress']):
        initial=h/J if mode=='motion' else h
        b=e.bed_from_bodies([e.Box((0,0,0),(w,w,initial))],materials=(se,),friction=((.5,),),
                            box_um=(w,w,initial+1),cells_per_um=c,lid_um=initial)
        if mode=='stress': b.body_pvol[:] /= J
        s=e.Engine(b,transfer='double',touch_rule='local_gap',wall_touch_rule='local_gap')
        n=0
        if mode=='stress':
            H=np.zeros_like(b.C)
            H[:,2,2]=J-1.
            s.F.from_numpy(H)
        else:
            n=math.ceil((initial-h)/(w*u*s.dt))
            s.run(n,-(initial-h)/(w*s.dt*n))
            s.frame()
        assert abs((s.z_lid-b.z_floor)*w-h)<1.e-9
        s.damping=.05*math.pi*cp*s.dt/(b.z_lid0-b.z_floor)
        # Pure 1D quadratic stencil sum on the held lid side. Reference at initial stress only.
        H=h*c
        dz=H/round(2*H)
        z=(np.arange(round(2*H))+.5)*dz
        j=math.floor(H+.5)
        delta=j+np.arange(4)[None,:]-z[:,None]
        a=np.abs(delta)
        weights=np.where(a<.5,.75-a*a,.5*np.maximum(0,1.5-a)**2)
        pred=300*(4*dz*np.sum(delta*weights))/(1+s.damping) if mode=='stress' else None
        s.run(1,0.)
        f=s.frame()
        s.run(19,0.)
        q=s.frame()
        first=lambda k:f[k]*1000.
        mean=lambda k:(f[k]+19*q[k])*50.
        keys=['p_lid_gpa','p_floor_gpa']
        short=length<=1.1
        steps=10000 if short else (1000 if mode=='motion' else 200)
        s.run(steps-20,0.)
        s.frame()
        s.run(1000 if short else 200,0.)
        d=s.frame()
        print(c,length,phase,mode,n,steps+(1000 if short else 200),
              '%.9g'%s.damping,'%.6f'%pred if pred is not None else '-',*('%.6f'%v for v in [*(first(k) for k in keys),*(mean(k) for k in keys),*(1000*d[k] for k in keys)]))
