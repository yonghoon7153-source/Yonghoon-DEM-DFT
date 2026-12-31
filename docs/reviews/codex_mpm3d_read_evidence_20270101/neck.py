"""Circular opening in a centred round bar. All lengths in engine cells.
Translate the whole physical shape relative to the mesh. Report the error
against the physical opening first, then condition on the realised area.
The series and self-normalised control are those in the pin's neck test.
"""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import suyoung_3d_transport as T

def reference(a, b, length, section):
    if not a: return math.inf,math.inf
    e=a/b
    constr=(1-1.40925*e+.29591*e**3+.05254*e**5+.02105*e**7)/(2*a)
    return constr,constr+length/section

def compute(d,h,s,b=8):
    length=3*b
    W=2*b+4
    grid=T.Grid((W,W),0.,length,h)
    x,y,z=[(np.arange(n)+.5)*a-L/2 for n,a,L in zip(grid.n,grid.h,grid.size)]
    r=np.hypot(x[:,None]-s[0]*h,y[None,:]-s[1]*h)
    mask=(r<=b)
    aperture=r<d/2
    nm=int(aperture.sum())
    label=np.where(mask[:,:,None],(z>0).astype(int),-1)
    k=np.arange(label.size).reshape(grid.n)
    lo,hi=k[...,0][mask],k[...,-1][mask]
    three=[]
    for axis in range(3):
        left=[slice(None)]*3
        left[axis]=slice(None,-1)
        i=k[tuple(left)]
        j=np.roll(k,-1,axis)[tuple(left)]
        ok=(label.flat[i]>=0)&(label.flat[j]>=0)
        i,j=i[ok],j[ok]
        diff=label.flat[i]!=label.flat[j]
        xx,yy,_=np.unravel_index(i,k.shape)
        free=(~diff)|aperture[xx,yy]
        three.append(T.Faces(i,j,diff,np.ones(i.size),free))
    cut=T.joined(T.with_rims(three,grid.n),label,lo,hi)
    connected=T.live(cut)
    assert bool(connected.any())==bool(nm)
    got=T.through(cut.only(connected),grid)['f'] if nm else 0.
    R=length/(got*W*W) if got else math.inf
    RN,RT=reference(d/2,b,length,math.pi*b*b)
    sec=mask.sum()*grid.face[2]
    a=math.sqrt(nm*grid.face[2]/math.pi)
    RA,Rall=reference(a,b,length,sec)
    return [d,h,d/h,*s,nm,2*a,100*((R-length/sec)/RN-1),
             (100*((R-length/sec)/RA-1) if nm else math.nan),
             100*(RT/R-1),(100*(Rall/R-1) if nm else math.nan)]
print('bar radius=8 length=24 RIM=',T.RIM)
print('Dengine voxel Dvoxel sx sy faces Deff err_neck_nom% err_neck_area% err_f_nom% err_f_area%')
for h,diam in ((1.,[2,3,4,5,6]),(.5,[1,1.5,2,2.5,3,4,4.2,5,6]),(.25,[2,4])):
    for d in diam:
        rows=[compute(d,h,s) for s in ((0.,0.),(.23,.37),(.5,.5),(.5,0.))]
        for row in rows:print(*('%g'%v for v in row))
        arr=np.array(rows)
        print('range D',d,'h',h,'f_nom',*('%g'%v for v in [arr[:,9].min(),arr[:,9].max()]),'max |Rneck_nom| %g, |Rneck_area| %g'%(max(abs(arr[:,7])),max(abs(arr[:,8]))))
