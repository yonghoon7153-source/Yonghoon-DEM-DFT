"""Floating x piece. A non-winding strip of 7 by 69 by 78 voxels.
A pore column breaks the periodic x path. Split into two labels with ZERO
boundary resistance. A gradient-cancelling corrector is exact. No pressure plates.
"""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_3d_transport as T
from scipy.sparse import diags

def example(n=7,ny=69,nz=78,step=4,hz=.06260031324120849):
    grid=T.Grid(((n+1)/16,ny/16),0.,nz*hz,1/16)
    assert grid.n==(n+1,ny,nz)
    ix=np.arange(n*ny*nz).reshape(n,ny,nz)
    grain=(ix//(ny*nz)//step).ravel()
    F=[]
    for k in range(3):
        s=[slice(None)]*3
        if k!=1:s[k]=slice(None,-1)
        i=ix[tuple(s)].ravel()
        j=np.roll(ix,-1,k)[tuple(s)].ravel()
        a=T.Faces(i,j,grain[i]!=grain[j],np.ones(len(i)),np.ones(i.shape,bool))
        a.rims=np.zeros_like(i)
        F.append(a)
    net=T.Net(F,grain,ix.ravel()%nz,i[:0],i[:0])
    nall=len(grain)
    w=T.weights(F,grid,0.)
    a=T.laplace(F,w,nall)
    i,j=F[0].below,F[0].above
    h=grid.h[0]
    b=np.bincount(j,w[0]*h,nall)-np.bincount(i,w[0]*h,nall)
    xtrue=np.repeat(np.arange(n)*h,ny*nz)
    assert np.allclose(a@xtrue,b,rtol=0,atol=1e-15)
    print("x strip",n,ny,nz,"hz",grid.h[2],"no z through",not T.live(net).any(),"G exact x = 0")
    def drift(group):
        z=a.tocoo()
        small=T.coo_matrix((z.data,(group[z.row],group[z.col]))).tocsr()
        s=float(np.asarray(small.sum(1)).sum())
        print("  groups",1+int(group.max()),"coarse sum",s,"threshold",1.e-9*a.diagonal().max(),
              "classified tied?",s>1e-9*a.diagonal().max())
    drift(grain)
    try:
        print("  unmodified along x",T.along(0,net,grid))
    except RuntimeError as e:
        print("  unmodified along x",str(e))
    print("  unmodified along y",T.along(1,net,grid))
    A=T.laplace(F,w,nall)
    for title,g,ref in [("one group",np.zeros_like(grain),False),("one physical gauge",grain,True)]:
        if not ref:drift(g)
        mat=A+diags(np.r_[A[0,0],np.zeros(nall-1)]) if ref else A
        x,steps,left=T.solved(mat,b,np.zeros(nall),T.RESIDUAL,g)
        true_res=np.linalg.norm(A@x-b)/np.linalg.norm(b)
        print(" ",title,"steps",steps,"left",left,"direct residual",true_res,
              "x flux",np.dot(w[0],x[i]-x[j]+h)*h/grid.size.prod(),
              "max error of gradient",np.abs(x[i]-x[j]+h).max())
        assert true_res<1e-7
    print("  sum b and largest row sum defect",b.sum(),abs(A@np.ones(nall)).max())
if __name__=="__main__":
    example()
    example(hz=.0625)
