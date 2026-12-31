"""Independent vertical ray casting and finite-volume current for A4.
Companion to independent.py. Only input is the supplied surface points.
No nearest-vertex sign test, empirical rim factor or grain coarse solve.
"""
from independent import np, read, FILES, solve, dot, sys

def crossing(surface,N,h,offset):
    # For every projected triangle, enumerate the columns covered by its box.
    q=(surface.p-offset)/h-.5
    low=np.ceil(q[:,:,:2].min(axis=1)).astype(int)
    high=np.floor(q[:,:,:2].max(axis=1)).astype(int)
    count=high-low+1
    many=np.prod(count,axis=1)
    face=np.repeat(np.arange(len(q)),many)
    sub=np.arange(len(face))-np.repeat(np.cumsum(many)-many,many)
    ix,iy=low[face].T+np.array(divmod(sub,count[face,1]))
    a,b,c=q[face].transpose(1,0,2)
    ba,ca=b-a,c-a
    det=ba[:,0]*ca[:,1]-ba[:,1]*ca[:,0]
    safe=np.where(det==0.,1.,det)
    u=((ix-a[:,0])*ca[:,1]-(iy-a[:,1])*ca[:,0])/safe
    v=((iy-a[:,1])*ba[:,0]-(ix-a[:,0])*ba[:,1])/safe
    z=a[:,2]+u*ba[:,2]+v*ca[:,2]
    ok=(u>=0)&(v>=0)&(u+v<=1)&(det!=0)
    x=ix[ok]
    y=iy[ok]
    layer=np.ceil(z[ok]).astype(int)
    # Closed surface. Enter below a voxel centre, leave above it.
    corner=np.array([x.min(),y.min(),layer.min()])
    shape=np.array([x.max(),y.max(),layer.max()])-corner+1
    events=np.zeros(shape,dtype=np.int16)
    np.add.at(events,tuple(np.array([x,y,layer])-corner[:,None]),-np.sign(det[ok]).astype(int))
    winding=np.cumsum(events,axis=2)
    assert not winding[:,:,-1].any()
    a=np.argwhere(winding!=0)+corner
    return np.ravel_multi_index(tuple(a[(a[:,2]>=0)&(a[:,2]<N[2])].T%N[:,None]),N)

def field(L,cell,active,surf,scale,phase,carrier="SE"):
    N=np.rint(L*scale/cell).astype(int)
    h=L/N
    offset=h*np.array([phase,phase,0.])
    def dists(grains,xyz):
        result=np.empty(len(xyz))
        order=np.argsort(grains)
        for band in np.split(order,np.flatnonzero(np.diff(grains[order]))+1):
            if not len(band): continue
            s=surf[grains[band[0]]]
            pts=xyz[band].copy()
            pts[:,:2]-=np.rint((pts[:,:2]-s.c[:2])/L[:2])*L[:2]
            result[band]=s.dist(pts)
        return result
    def centres(index):
        return (np.column_stack(np.unravel_index(index,N))+.5)*h+offset
    labels=np.full(np.prod(N),-1,np.int32)
    overlap=0
    for j,s in enumerate(surf):
        ix=crossing(s,N,h,offset)
        dup=labels[ix]>=0
        overlap+=int(dup.sum())
        labels[ix[~dup]]=j
        if dup.any():
            ids=ix[dup]
            xyz=centres(ids)
            wins=dists(np.full(len(ids),j),xyz)<dists(labels[ids],xyz)
            labels[ids[wins]]=j
    phase_labels=labels.copy()
    phase_labels[active[labels]]=-1
    sites=np.flatnonzero(phase_labels>=0)
    block=np.full(labels.size,-1,np.int32)
    block[sites]=np.arange(len(sites))
    block=block.reshape(N)
    iz=sites%N[2]
    scale_z=np.prod(h[:2])/h[2]
    allowed=.05*cell
    rods=[]
    w=[]
    total_shut=0
    for dim in range(3):
        if dim==2:
            first,next_=block[:,:,:-1],block[:,:,1:]
        else:
            first,next_=block,np.roll(block,-1,axis=dim)
        ok=(first>=0)&(next_>=0)
        i,j=first[ok],next_[ok]
        a,b=labels[sites[i]],labels[sites[j]]
        keep=a==b
        at=np.flatnonzero(~keep)
        pts=centres(sites[i[at]])
        pts[:,dim]+=.5*h[dim]
        keep[at]=(dists(a[at],pts)+dists(b[at],pts))<=allowed
        total_shut+=int((~keep).sum())
        rods.append(np.column_stack([i[keep],j[keep]]))
        w.append(np.full(keep.sum(),h.prod()/h[dim]**2))
    edges=np.vstack(rods)
    weight=np.concatenate(w)
    print("  voxels",N.tolist(),"phase",phase,carrier,len(sites),"overlap",overlap,"closed",total_shut)
    ans=[]
    for start,stop in [(0,N[2]),(round(N[2]*.25),round(N[2]*.75))]:
        bot,top=np.zeros(len(sites)),np.zeros(len(sites))
        for depth,current in [(start,bot),(stop-1,top)]:
            ids=np.flatnonzero(iz==depth)
            if start==0:
                xyz=centres(sites[ids])
                xyz[:,2]=0. if depth==0 else L[2]
                ids=ids[dists(labels[sites[ids]],xyz)<=allowed]
            current[ids]=2*scale_z
        m=(iz>=start)&(iz<stop)
        in_band=m[edges].all(1)
        G=solve(edges[in_band],weight[in_band],bot,top,1.-(iz+.5-start)/(stop-start))
        ans.append(float(G*(stop-start)*h[2]/(L[0]*L[1])))
        print("  z cut",start,stop,"f",ans[-1])
    return np.array(ans)

if __name__=="__main__":
    beds=[read(name) for name in FILES]
    for arg in sys.argv[1:] or ["2:0","2:0.5","3:0","3:0.5","4:0"]:
        n,shift=map(float,arg.split(":"))
        print("TEST",arg)
        ab=[field(*d,n,shift) for d in beds]
        print("ratio open/held f_z, f_z_inside",*(ab[1]/ab[0]))
