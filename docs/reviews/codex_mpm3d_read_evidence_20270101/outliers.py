"""A2. Coherent deformations and two contacts at a threshold of 0.05 cell."""
from geometry import marks, give, np, A
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull

def pole(r,side=1):
    u=marks(r,.7)
    rot=Rotation.align_vectors([0.,0.,float(side)],u[0])[0]
    return rot.apply(u)

def away(tri,c):
    # Exact distance from a point to the union of closed triangles:
    # screen on each plane, otherwise the nearest of its three edges.
    p=tri-c
    a,b,d=p.transpose(1,0,2)
    n=np.cross(b-a,d-a)
    n/=np.linalg.norm(n,axis=1)[:,None]
    good=np.ones(len(n),bool)
    edge=[]
    for j in range(3):
        start=p[:,j]
        v=p[:,(j+1)%3]-start
        t=np.clip((-start*v).sum(1)/(v*v).sum(1),0.,1.)
        edge.append(np.linalg.norm(start+v*t[:,None],axis=1))
        good &=(np.cross(v,-start)*n).sum(1)>=0
    return min(np.min(edge),np.min(abs((a*n).sum(1))[good],initial=np.inf))

def main():
    # Smooth, strictly convex and exactly volume preserving. No missing markers.
    for r in (3.,4.,8.):
        u=marks(r,.7)
        for stretch in (1.,2.,3.,4.,5.,6.,7.,8.,10.,12.):
            p=u*r / np.sqrt(stretch)
            p[:,0]*=stretch**1.5
            p+=75
            mesh=A.Mesh(u)
            md=np.linalg.norm(p-A.median_around(p,mesh.ring),axis=1)
            got=A.read(p,np.zeros(len(p),int),[True],u,[r],(400.,400.),1.)
            print("affine",int(r),int(stretch),"max_offset",round(md.max(),5),
                  "moved",got["left_behind"],"V/V0",round(got["grains"][0]["volume_of_ball"],6))
            if got['left_behind']: break
    r=4.
    small=2.
    u=pole(r)
    v=pole(small,-1)
    h=3.2
    for sign in (-1,1):
        # Axial displacement of a cap. x,y fixed, all top faces still single valued.
        p=r*u
        p[:,2]=np.minimum(p[:,2],h)
        p[:,2]+=sign*1.65*np.exp(-np.sum(p[:,:2]**2,axis=1)/.18**2)*(p[:,2]>0.)
        q=np.array([0.,0.,h+small+.01+max(0,sign)*1.65])
        shift=np.array([25.,25.,25.])
        # Upper polyhedron lies in the sphere; a positive lower bound > limit
        # therefore excludes *every* pair of contacts before the repair.
        lower=away(p[ConvexHull(u).simplices],q)-small
        upper=np.linalg.norm(p[0]-(q+small*v[0]))
        mesh=A.Mesh(u)
        fixed,flag=A.brought_back(p,mesh.ring,1.5)
        post=away(fixed[mesh.tri],q)-small
        s=give([(u,p+shift,r),(v,q+small*v+shift,small)])
        print("dimple" if sign<0 else "tip","min_gap_before_bounds",lower,upper,
              "tolerance",.05,"moved",np.flatnonzero(flag),"apex",p[0,2],"to",fixed[0,2],
              "post_lower_bound",post,"back",s["left_behind"],"contacts",s["contacts"]["AM-SE"],
              "measured_area",s["area_um2"]["AM-SE"])
        assert s["left_behind"]==1
        if sign<0: assert lower>.05
        else: assert upper<.05 and post>.05
if __name__=="__main__": main()
