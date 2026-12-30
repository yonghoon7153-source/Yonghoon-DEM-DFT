"""Counterfactuals on fixed contacts only. A deleted mobile particle's material goes into
the equal-thickness shell. This preserves SE volume, not contact mechanics or geometry.
The generated shells do not create edges. Not independent DEM replications.
"""
from scipy.optimize import brentq
import numpy as np, sys
from scene_check import source, frames, CG, strict, cv

def count(f):
    t,r,x=f
    p=t==1; b=t==2; a=t==3
    i,j,_=strict(x[a],r[a],x[p],r[p])
    return i,j,np.array([sum(p),sum(b),sum(a)]),np.mean((r[p]/CG)**3-4.5**3)

def replicate(samples,seed=1230,reps=512):
    rng=np.random.Generator(np.random.PCG64(seed))
    for target in ['X25','X50']:
        results=[]
        for u,obs in zip(samples['U'],samples[target],strict=True):
            i,j,(P,S,N),_=u
            iy,jy,(Py,Sy,m),h_obs=obs
            assert P==Py and S==Sy
            b=np.bincount(j,minlength=P)
            y=np.bincount(jy,minlength=P)
            radii=np.array([4.5,2.])
            d=brentq(lambda d:np.dot([P,S],(radii+d)**3-radii**3)-(N-m),0,1)
            h=(radii[0]+d)**3-radii[0]**3
            assert abs(P*h+S*((radii[1]+d)**3-radii[1]**3)-(N-m))<1e-7
            # E[population variance across P] with simple random retention of m out of N.
            f=m/N
            rj=np.bincount(i,minlength=N).astype(float)
            corr=f*(1-f)*N/(N-1)
            v=f**2*np.var(b)+corr*((b-b*b/N).mean()-np.var(rj)*N/P**2)
            sd_over_mean=np.sqrt(v)/(f*b.mean()+h)
            # Direct finite-population randomization, holding the original trace fixed.
            k=np.ones(N,dtype=bool)
            values=[]
            for rep in range(reps):
                k.fill(True)
                k[rng.choice(N,N-m,replace=False)]=False
                yi=np.bincount(j[k[i]],minlength=P)
                values.append([cv(yi+h),cv(yi),np.var(yi),yi.mean()])
            values=np.array(values)
            assert abs(values[:,3].mean()-b.mean()*f)<.12
            assert abs(values[:,2].mean()/v-1)<.05
            results.append([cv(b),cv(y),cv(y+h_obs),cv(y+h),sd_over_mean,*values[:,:2].mean(axis=0),
                          cv(y+h_obs)/cv(y),y.mean()/(y.mean()+h_obs),cv(y+h_obs)-values[:,0].mean()])
        arr=np.asarray(results)
        print(target,'U; X mobile; X total from radii; X total via exact conservation; null sqrt(E[var])/(E[mean]+h); null E[CV total]; null E[CV mobile]; actual ratio; identity; actual - null')
        print('means',*('%.7f'%v for v in arr.mean(axis=0)))
        print('time samples X total CV below deletion reference',sum(arr[:,-1]<0),'out of',len(arr))
        assert max(abs(arr[:,7]-arr[:,8]))<1.e-12
        print('absolute last contrast / gap from U',abs(arr[:,-1].mean())/abs((arr[:,0]-arr[:,2]).mean()))
    # Equal-size components can be entirely different at the same nonisolation fraction.
    print('12 vertices, six isolated pairs vs one 12-cycle: nonisolated fraction 1 vs 1, largest 1/6 vs 1.')
    print('Nominal duration difference (%), 2 turns at 146 then 1 at 77 vs 2 at 77:',
          100*((2/146+1/77)/(2/77)-1))
if __name__=='__main__':
    with source(sys.argv[1]) as z:
        print('DEVELOPMENT_DATA_ONLY, contact graph only. PCG64(1230); 512 removals per snapshot.')
        replicate({k:[count(v) for v in frames(z,k)] for k in ['U','X25','X50']})
