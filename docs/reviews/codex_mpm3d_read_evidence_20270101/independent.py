"""Independent surface quadrature, contact graph and voxel current on the two 111-grain files.
No repo reader, test helper, engine or output is imported. Distances in micrometres.
Use: python3 independent.py 1 3 5. Companion independent_flow.py uses the same raw coordinates.
"""
from pathlib import Path
import sys, math
import numpy as np
from scipy.spatial import cKDTree, ConvexHull
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import cg
ROOT=Path(__file__).resolve().parents[3]
BEDS=ROOT/"docs/data/suyoung_3d_transport_20261231"
FILES=("bed_held_300MPa.npz","bed_opened_50MPa_nothing_tied.npz")
PI=math.pi

def dot(a,b):
    return np.einsum("...i,...i->...",a,b)

def norm(a):
    return np.sqrt(dot(a,a))

def unit(x):
    return x/np.maximum(1.e-30,norm(x)[...,None])

def fib(n):
    i=np.arange(n)+.5
    z=1-2*i/n
    rho=np.sqrt(1-z*z)
    t=i*(1+5**.5)*PI
    return np.stack([rho*np.cos(t),rho*np.sin(t),z],axis=1)

class Surface:
    def __init__(self,x,box,cell):
        # Unwrap each axis at the widest empty arc. No circular-mean estimator.
        p=x.copy()
        for k,b in enumerate(box):
            y=np.sort(p[:,k]%b)
            cut=y[(np.diff(y,append=y[0]+b).argmax()+1)%len(y)]
            p[:,k]=(p[:,k]-cut)%b+cut
            p[:,k]-=b*math.floor(p[:,k].mean()/b)
        u=fib(len(p))
        kn=cKDTree(u).query(u,k=8)[1][:,1:]
        # Geometric median filter: majority of 7 original neighbours at least
        # 1.5 cells away. Replace only flagged points with local affine fits.
        gone=np.median(norm(p[:,None]-p[kn]),axis=1)>1.5*cell
        self.fixed=int(gone.sum())
        for j in np.flatnonzero(gone):
            ids=kn[j,~gone[kn[j]]]
            assert len(ids)>=3
            # First-order fit in the original tangent plane at that marker.
            w=u[ids]-(u[ids]@u[j])[:,None]*u[j]
            p[j]=np.linalg.lstsq(np.c_[np.ones(len(w)),w],p[ids],rcond=1e-10)[0][0]
        hull=ConvexHull(u)
        tri=hull.simplices.copy()
        a,b,c=u[tri].transpose(1,0,2)
        flip=dot(np.cross(b-a,c-a),a)<0
        tri[flip]=tri[flip,::-1]
        self.xyz=p
        self.p=p[tri]
        self.c=p.mean(0)
        self.R=norm(p-self.c).max()
        self.origin=self.p.mean(1)
        self.tree=cKDTree(self.origin)
        self.farthest=norm(self.p-self.origin[:,None]).max()
        a,b,c=self.p.transpose(1,0,2)
        nn=np.cross(b-a,c-a)
        self.area=norm(nn)*.5
        self.normals=unit(nn)
        self.vol=dot(a-self.c,nn).sum()/6
        assert self.vol>0
        # Angle-weighted vertex pseudonormals, summed unit normals on edges.
        n=np.zeros_like(p)
        for i in range(3):
            side1=unit(self.p[:,(i+1)%3]-self.p[:,i])
            side2=unit(self.p[:,(i+2)%3]-self.p[:,i])
            np.add.at(n,tri[:,i],self.normals*np.arccos(np.clip(dot(side1,side2),-1.,1.))[:,None])
        self.vert=n[tri]
        self.edgen=self.normals[:,None,:]+self.normals[hull.neighbors]
        self.edgen[flip]=self.edgen[flip,::-1]

    def dist(self,x,k=8):
        # Closest point by projecting onto each face and all three closed edges.
        # Certify the search using a bound on distance from face to its centroid.
        result=np.empty(len(x))
        for j in range(0,len(x),4096):
            y=x[j:j+4096]
            ans=np.empty(len(y))
            left=np.arange(len(y))
            k0=k
            while len(left):
                count=min(k0,len(self.p))
                d,ind=self.tree.query(y[left],k=count)
                v=self.closest(y[left],ind)
                ans[left]=v
                if count==len(self.p): break
                left=left[np.abs(v)+self.farthest>=d[:,-1]]
                k0*=2
            result[j:j+len(y)]=ans
        return result

    def closest(self,q,ind):
        p=self.p[ind]
        x=q[:,None,:]
        fn=self.normals[ind]
        height=dot(x-p[:,:,0],fn)
        best=np.full(ind.shape,np.inf)
        face=np.ones(ind.shape,bool)
        for i in range(3):
            start=p[:,:,i]
            edge=p[:,:,(i+1)%3]-start
            v=x-start
            # Component of v along the third vertex, orthogonal to edge.
            face &= dot(v,np.cross(fn,edge))>=0
            t=np.clip(dot(v,edge)/np.maximum(dot(edge,edge),1.e-30),0.,1.)
            y=v-edge*t[...,None]
            d=norm(y)
            update=d<abs(best)
            normal=np.where((t==0.)[...,None],self.vert[ind,i],
                            np.where((t==1.)[...,None],self.vert[ind,(i+1)%3],self.edgen[ind,(i+2)%3]))
            best[update]=np.copysign(d[update],dot(normal,y)[update])
        best[face]=height[face]
        return best[np.arange(len(q)),abs(best).argmin(1)]

def read(name):
    with np.load(BEDS/name,allow_pickle=False) as d:
        L=np.r_[d['sides_um'],float(d['lid_um'])]
        cell=float(d['cell_um'])
        active=d['is_am'].astype(bool)
        surf=[Surface(d['points_um'][d['body']==g],L[:2],cell) for g in range(len(active))]
    print("BED",name,len(surf),sum(s.fixed for s in surf),"estimated outliers",
          "solid (unscaled triangle volume)",sum(s.vol for s in surf)/L.prod())
    return L,cell,active,surf

def solve(edges,weight,bot,top,initial):
    # Independent grounded symmetric solve. Two terminal contributions
    # enforce a prescribed (1,0) drop at half spacing. Filter components first.
    n=len(bot)
    if not len(edges):
        assert not np.any((bot>0)&(top>0))
        return 0.
    i,j=edges.T
    graph=coo_matrix((weight,(i,j)),shape=(n,n)).tocsr()
    cc=connected_components(graph,directed=False)[1]
    mask=np.isin(cc,np.intersect1d(cc[bot>0],cc[top>0]))
    if not mask.any(): return 0.
    adj=(graph+graph.T)[mask][:,mask].tocsr()
    b=bot[mask]
    t=top[mask]
    d=np.asarray(adj.sum(axis=0)).ravel()+b+t
    A=diags(d)-adj
    v,info=cg(A,b,x0=initial[mask],rtol=2.e-10,atol=0.,M=diags(1/d),maxiter=5000)
    assert not info
    P=float(b@((1-v)**2)+t@(v*v)+.5*adj.data@((v[np.repeat(np.arange(len(v)),np.diff(adj.indptr))]-v[adj.indices])**2))
    err=max(abs(b@(1-v)-P),abs(t@v-P))/P
    print("   through",len(v),"flux error",f"{err:.2g}")
    assert err<2.e-5
    return P

def quad_points(n):
    # Subdivide all faces into n^2 congruent triangles, midpoint of each.
    out=[]
    for i in range(n):
        for j in range(n-i):
            for h in ([1/3,2/3] if i+j<n-1 else [1/3]):
                x,y=(i+h)/n,(j+h)/n
                out.append([x,y,1-x-y])
    assert len(out)==n*n
    return np.array(out)

def areas(L,cell,active,surf,n):
    S=len(surf)
    w=quad_points(n)
    areas=np.zeros((S,S+2))
    total=np.array([s.area.sum() for s in surf])
    centroid=np.array([s.c for s in surf])
    radii=np.array([s.R for s in surf])
    tol=.05*cell
    for i,s in enumerate(surf):
        x=np.einsum("ij,kjl->kil",w,s.p).reshape(-1,3)
        d=np.minimum(x[:,2],L[2]-x[:,2])
        partner=np.where(x[:,2]<L[2]/2,S,S+1)
        for shift in np.array([(i*L[0],j*L[1],0.) for i in (-1,0,1) for j in (-1,0,1)]):
            near=norm(centroid+shift-s.c)<radii+s.R+tol
            near[i]=False
            for j in np.flatnonzero(near):
                t=surf[j]
                at=np.flatnonzero(norm(x-(shift+t.c))<=t.R+tol)
                if len(at)==0: continue
                depth=t.dist(x[at]-shift)
                win=depth<d[at]
                d[at[win]]=depth[win]
                partner[at[win]]=j
        mask=d<=tol
        areas[i]=np.bincount(partner[mask],np.repeat(s.area/len(w),len(w))[mask],minlength=S+2)
    both=areas[:,:S]
    se=~active
    cov=both[active][:,se].sum()/(total[active].sum()-both[active][:,active].sum()-areas[active,S:].sum())
    ss=both[se][:,se].sum()/2
    print("   q",n,"coverage",cov,"area_SE_SE",ss,"AM side",both[active][:,se].sum(),"SE side",both[se][:,active].sum())
    pair=(both+both.T)*.5
    i,j=np.where(np.triu(pair>0,1)&se[:,None]&se[None,:])
    g=2*np.sqrt(pair[i,j]/PI)
    plates=4*np.sqrt(areas[:,S:]/PI)*se[:,None]
    f=solve(np.stack([i,j],axis=1),g,plates[:,0],plates[:,1],1-centroid[:,2]/L[2])*L[2]/(L[0]*L[1])
    print("   SE graph",f)
    return np.array([cov,ss,f])

if __name__=="__main__":
    beds=[read(name) for name in FILES]
    for q in map(int,sys.argv[1:] or (1,3,5)):
        ans=[areas(*data,q) for data in beds]
        print("quadrature n =",q,"ratio open/held: AM coverage, SE-SE, network",ans[1]/ans[0])
