"""A5. A single continuous, unit, one-voxel wire with two U-turns.
Endpoint flux and total dissipation coincide after k steps, BEFORE convergence.
Use k=20000 for the unmodified through() and its actual default ceiling.
No patched solver or weights. Exact answer is a series sum, including two half cells.
"""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_3d_transport as T

def bend(k,H,full):
    lo,hi=H//2-k,H//2+k
    assert lo>k//4 and H>2*k
    # From z=0 rise to layer hi, go two voxels right, descend 2*k, two
    # right, finish at the lid. Nonadjacent vertical legs, no shortcut.
    grid=T.Grid((6.,2.),0.,float(H),1.)
    label=np.full(grid.n,-1,int)
    label[0,0,:hi+1]=0
    label[1,0,hi]=0
    label[2,0,lo:hi+1]=0
    label[3,0,lo]=0
    label[4,0,lo:]=0
    ix=np.arange(label.size).reshape(label.shape)
    faces=T.neighbours(label,np.array([True]),[],grid,(6.,2.),.05)
    walls=[np.array([ix[0,0,0]]),np.array([ix[4,0,-1]])]
    net=T.joined(T.with_rims(faces,grid.n),label,*walls)
    assert T.live(net).all()
    n=len(net.layer)
    w=T.weights(net.faces,grid,0.)
    assert all((a==1).all() for a in w)
    assert n==H+4*k+4 and sum(len(a) for a in w)==n-1
    assert np.all(np.bincount(np.concatenate([f.below for f in net.faces]+[f.above for f in net.faces]+[net.floor,net.lid]))==2)
    exact=H/(n*12.)
    print('k',k,'H',H,'lo,hi',lo,hi,'vertices',n,'edges',n-1,'R_series',n,'exact fz',exact)
    floor=2.*np.bincount(net.floor,minlength=n)
    lid=2.*np.bincount(net.lid,minlength=n)
    A=T.laplace(net.faces,w,n,floor+lid)
    u=1.-(net.layer+.5)/H
    if full:
        # Production code as shipped; no changes to cap, checks or state.
        q=T.through(net,grid)
        f=q['f']
        print("PIN through accepted fz",f,"steps",q["steps"],"error %",100*(f/exact-1))
    x,it,left=T.solved(A,floor,u,T.RESIDUAL,net.grain,most=k)
    actual=floor-A@x
    energy=(floor@(1-x)**2+lid@x**2+sum((x[F.below]-x[F.above])@(x[F.below]-x[F.above]) for F in net.faces))
    rederived=energy*H/12
    print('iteration',it,'recursive left',left,'target',T.RESIDUAL,'nonzero node residuals',int((actual!=0).sum()),
          'worst flux defect',np.abs(actual).max())
    print('in,out,work',floor@(1-x),lid@x,energy,'energy f',rederived,
          'flow test',max(abs(floor@(1-x)-energy),abs(lid@x-energy))<=T.FLOW*energy)
    points=np.flatnonzero(label.ravel()==0)
    mid=np.searchsorted(points,ix[2,0,H//2])
    print('true current',1/n,'computed downward current in middle segment',x[mid+1]-x[mid])
    if full: assert abs(f-rederived)<1e-12 and left>T.RESIDUAL
    else:
        q=T.through(net,grid)
        print('tiny control with normal budget',q["steps"],q['f'],'vs exact',exact)
        assert abs(q["f"]-exact)<1e-10

if __name__=="__main__":
    bend(4,16,False)
    bend(20000,65536,True)
