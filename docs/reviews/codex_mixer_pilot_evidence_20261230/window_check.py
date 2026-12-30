"""Independent two spherical caps and a separate check against the published routine.
Only aggregates, no coordinates or rows. DEVELOPMENT_DATA_ONLY.
"""
import sys, itertools, importlib.util, math
import numpy as np
from scipy.spatial import cKDTree
from scene_check import source, frames, CG, RUN, STOP, RDIR

def region(w,shift):
    # Work in micrometres. Diameter w. Leave the entire spherical probe inside the cylinder.
    R=w/2
    D=12580/151.4
    L=2517/151.4
    x0,y0,z0=shift
    centers=[]
    for a in range(-4,5):
        x=(a+x0)*R
        if abs(x)>L-R+1e-10: continue
        for i,j in itertools.product(range(math.ceil(2*D/R)+1),repeat=2):
            y,z=-D+(i+y0)*R,-D+(j+z0)*R
            if math.hypot(y,z)<=D-R+1e-10: centers.append((x,y,z))
    return np.asarray(centers)

def lens(R,r,d):
    # Volumes in units of pi/3. Two caps meet at depth x in the larger ball.
    v=4*np.minimum(R,r)**3
    both=(d>abs(R-r))&(d<R+r)
    v[d>=R+r]=0.
    a=d[both]; b=r[both]
    x=(R**2-b**2+a*a)/(2*a)
    h1=R-x; h2=b-a+x
    v[both]=h1*h1*(3*R-h1)+h2*h2*(3*b-h2)
    return v

def smoke():
    # Equal unit spheres at distance 1 have intersection 5*pi/12.
    assert np.allclose(lens(1,np.array([.5,1,1,2,1]),np.array([.5,1.,2.,0.,0.])),[.5,1.25,0.,4.,4.])
    assert np.allclose(lens(2,np.array([1.]),np.array([2.])),lens(1,np.array([2.]),np.array([2.])))

def cell(scene,w,shift=(0,0,0),cut=.30):
    t,r0,x=scene
    r=r0/CG; x=x/CG
    rc=np.where(t==1,4.5,np.where(t==2,2.,0.))
    rc=np.minimum(r,rc)
    C=region(w,shift)
    R=w/2
    z=cKDTree(C).sparse_distance_matrix(cKDTree(x),R+max(r),output_type='coo_matrix')
    b,j,d=z.row,z.col,z.data
    full=lens(R,r[j],d)
    core=lens(R,rc[j],d)
    def volume(v):
        return np.bincount(b,weights=v,minlength=len(C))
    allsolid=volume(full)
    ok=allsolid>cut*4*R**3
    free=volume(full*(t[j]==3))
    se=allsolid-volume(core)
    def cv(x):
        return x.std()/x.mean()
    assert ok.sum()>1
    q=se[ok]/allsolid[ok]
    qfree=free[ok]/allsolid[ok]
    qcore=free[ok]/(allsolid[ok]-se[ok]+free[ok])
    # Random-composition proxy used by uni.py. It is not a permutation of this frame.
    fraction=1-(rc/r)**3
    phi=np.average(fraction,weights=r**3)
    g=4*np.sum((r**3*(fraction-phi))**2)/np.sum(r**3)
    rand=np.sqrt(np.mean(g/allsolid[ok]))/phi
    return np.array([ok.sum(),cv(q),cv(qfree),cv(qcore),rand,cv(q)/rand,q.mean()])

def compare(z):
    spec=importlib.util.spec_from_file_location('ref',RDIR/'uni.py')
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    errors=[]
    tests=[((0,0,0),.30),((0,.5,0),.30),((0,0,.5),.30),((0,.5,.5),.30),
           ((.5,0,0),.30),((0,0,0),.25),((0,0,0),.35)]
    print('Derived region audit; sphere diameter 20 micrometres. No per-frame or private input rows.')
    print('motion/stop, group, diameter, retained n, CV(tot), CV(free/all solids), CV(free/(core+free)), baseline, mean ratio, mean SE fraction')
    for mode,mapping in [('motion',RUN),('stop',STOP)]:
        for key in mapping:
            stop=mode=='stop'
            prefix=('stop/' if stop else 'frames/')+mapping[key]+'_'
            names=sorted(k for k in z.namelist() if k.startswith(prefix) and k.endswith('.npz'))
            values=[]
            for n,sc in zip(names,frames(z,key,stop),strict=True):
                with z.open(n) as fp:
                    test=ref.frame(fp,key.startswith('X'))
                base=[]
                for w in (15,20,30):
                    v=cell(sc,w)
                    errors.append([abs(v[i]-test[w][k]) for i,k in [(0,'n'),(1,'cv'),(4,'rnd'),(6,'mean')]])
                    base.append(v)
                other=[cell(sc,20,s,h) for s,h in tests[1:]]
                values.append(base+other)
            v=np.asarray(values)
            for i,w in enumerate((15,20,30)):
                print(mode,key,w,*['%.6f'%k for k in v[:,i,:].mean(0)])
            print('20 means: reference; transverse shift y/z/yz; axial half-pitch; cutoff .25/.35',
                *['%.6f'%p for p in v[:,[1,3,4,5,6,7,8],1].mean(axis=0)])
    err=np.asarray(errors)
    print('cross checks vs uni.py same scenes',len(err),'max abs difference n,cv,random,mean',
          *['%.6g'%p for p in err.max(0)])
    assert np.all(err<1.e-10)
if __name__=='__main__':
    smoke()
    with source(sys.argv[1]) as z:
        compare(z)
