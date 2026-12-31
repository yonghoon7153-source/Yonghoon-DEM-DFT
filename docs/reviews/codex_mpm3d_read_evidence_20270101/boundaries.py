"""Manufactured FV controls with direct conductance answers.
Weights 1 inside a grain. No repeats through z and no conduction across pores.
"""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_3d_transport as T

def make(a,ends=True,close=False):
    g=T.Grid(a.shape[:2],0.,a.shape[2],1.)
    ids=np.arange(a.size).reshape(a.shape)
    face=[]
    for k in range(3):
        sl=[slice(None)]*3
        if k==2:sl[2]=slice(None,-1)
        i,j=ids[tuple(sl)].ravel(),np.roll(ids,-1,axis=k)[tuple(sl)].ravel()
        ok=(a.flat[i]>=0)&(a.flat[j]>=0)
        i,j=i[ok],j[ok]
        pen=a.flat[i]!=a.flat[j]
        f=T.Faces(i,j,pen,np.ones(len(i)),~pen if close and k==2 else np.ones(len(i),bool))
        face.append(f)
    floor,lid=[ids[...,s][a[...,s]>=0] for s in (0,-1)]
    if not ends: lid=lid[:0]
    return T.joined(T.with_rims(face,a.shape),a,floor,lid),g

def read(a,length=0.,**kw):
    n,g=make(a,**kw)
    inside,part=T.inside(n,g,length)
    m=T.live(n)
    flow=T.through(n.only(m),g,length) if m.any() else {'f':0.,'f_inner':None}
    return np.array([T.along(k,n,g,length)['f'] for k in (0,1)]+[flow['f'],flow['f_inner'],inside,part],float)

def compare(label,row,expect):
    print(label,*(f"{x:.10g}" for x in row))
    np.testing.assert_allclose(row,expect,atol=1e-7,rtol=1e-7,equal_nan=True)
print("columns x y z inner inside cut_fraction")
full=np.zeros((12,6,12),int)
a=full.copy()
a[...,:6]=1
compare('series_z',read(a,1.5),[1,1,12/13.5,6/7.5,6/7.5,1])
a=full.copy()
a[...,:2]=1
compare('contact_outside_cut',read(a,1.5),[1,1,12/13.5,1,1,1])
compare('no_lid',read(full,ends=False),[1,1,0,np.nan,1,1])
a=full.copy()
a[:6,:,:]=1
for offset in [0,1,5,8]:
    compare('two_periodic_seams_'+str(offset),read(np.roll(a,offset,axis=0),1.5),[12/15,1,1,1,1,1])
a=full.copy()
a[3,:,:]=-1
compare('x_cut',read(a),[0.,11/12,11/12,11/12,11/12,11/12])
# Changing ONLY the condition one face outside the half-bed:
# an exterior crack changes the copied rim multiplier of a tangential face.
a=-np.ones((6,4,8),int)
a[1:3,:,1:3]=0
a[2,:,3:6]=0
a[1,:,1]=1
for shut in (False,True):
    n,g=make(a,close=shut)
    m=(n.layer>=2)&(n.layer<6)
    inner=n.only(m)
    print('shut exterior face',shut,'cut voxels',m.sum(),'rim counts in cut',[f.rims.sum().item() for f in inner.faces],'inside',T.inside(n,g)[0])
