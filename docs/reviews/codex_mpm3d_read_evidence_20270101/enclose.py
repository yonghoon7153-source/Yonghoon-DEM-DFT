"""A1. Enclose the exact 0.05 contact fraction ON THE SUPPLIED FACETS.
No overlap or other surface. At triangle centroid c, all distances to the
other solid are in [d(c)-radius,d(c)+radius] by the triangle inequality.
Subdivide only undecided faces. Bounds include 1e-9 padding for float evaluation.
"""
from geometry import np, give, pi, A
from conserved import rescale
from independent import norm,Surface,fib
from scipy.spatial import ConvexHull

def tri_set(u):
    return {tuple(t) for t in np.sort(ConvexHull(u).simplices,axis=1)}

def check(a):
    case=[]
    axis=np.array([0.,0.,1.])
    for r,sign in ((24.,1.),(4.,-1.)):
        j,cap=rescale(r,a,a)
        u=A.directions(int(np.ceil(4*pi*r**2/.7**2)))
        assert tri_set(fib(len(u)))==tri_set(u)
        x=u*r*j
        x[:,2]=sign*(np.minimum(x[:,2],cap.height)-cap.height)
        # Use the lower pole on the second sphere so that directions and
        # points correspond under a compression with no spatial reflection.
        if sign<0: x[:,2]=np.maximum(u[:,2]*r*j,-cap.height)+cap.height
        case.append((u,x+[75.,75.,60.],r))
    assert case[0][1][:,2].max()<=case[1][1][:,2].min()
    read=give(case)
    got=read["coverage"]
    p,q=[Surface(pts,(150.,150.),1.) for _,pts,_ in case]
    assert not (read['left_behind'] or p.fixed or q.fixed)
    print("radii 24 4, conserved volumes, nominal a",a,"D flat",2*rescale(24.,a,a)[1].a,
          "tool",got,"surface areas ratio correction cancels",p.area.sum())
    tri=p.p
    area=p.area
    total=p.area.sum()
    confirmed=0.
    for depth in range(12):
        centroid=tri.mean(axis=1)
        radius=norm(tri-centroid[:,None,:]).max(axis=1)+1e-9
        at=norm(centroid-q.c)<=q.R+radius+.05
        dist=np.full(len(tri),np.inf)
        dist[at]=np.abs(q.dist(centroid[at]))
        confirmed+=area[dist+radius<=.05].sum()
        uncertain=(dist-radius<=.05)&(dist+radius>.05)
        lo=confirmed/total
        hi=(confirmed+area[uncertain].sum())/total
        if depth>=6:
            print(depth,"bounds",lo,hi,"min equal-area D",2*np.sqrt(confirmed/pi),
                  "minimum shortfall %",100*(1-got/lo))
        if depth>=9 and hi-lo<lo*.004: break
        aa,bb,cc=tri[uncertain].transpose(1,0,2)
        ab,bc,ca=.5*(aa+bb),.5*(bb+cc),.5*(cc+aa)
        tri=np.concatenate([np.stack(t,axis=1) for t in ((aa,ab,ca),(bb,bc,ab),(cc,ca,bc),(ab,bc,ca))])
        area=np.tile(.25*area[uncertain],4)
    assert got<.90*lo<hi
if __name__=="__main__":
    check(2.4)
