"""Continuous shapes keep *exactly* the initial volumes and marker counts.
The axes and grid positions are fixed before sampling. Distances in engine cells.
"""
from geometry import np, give, pi, Crown, sqrt, quad
from independent import Surface,quad_points,norm
def rescale(r,a,b):
    x=Crown(r,a,b)
    vol=2*pi*r**3/3+2*pi*quad(lambda t:t*(x.height-x.depth(t)),0,r,points=[a,b],epsabs=1.e-10)[0]
    j=(4*pi*r**3/(3*vol))**(1/3)
    return j,Crown(r*j,a*j,b*j)
def case(r,a,b,n,order):
    place=np.array([75.,75.,60.])
    bodies=[]
    n=np.array(n,dtype=float)/np.linalg.norm(n)
    am_j,am=rescale(r,a,b)
    se_j,se=rescale(4.,a,b)
    for R,di,scale,crown in [(r,n,am_j,am),(4.,-n,se_j,se)]:
        u,p,_=crown.sample(scale*.7,di,place)
        assert len(u)==int(np.ceil(4*pi*R*R/.7**2))
        bodies.append((u,p,R))
    assert min(am.a,se.a)*2>=4.
    run=give(bodies)
    exact=am.near_area(se)/am.area()
    first,other=[Surface(t[1],(150.,150.),1.) for t in bodies]
    assert not (first.fixed or other.fixed or run["left_behind"])
    # Only triangles that can reach the other surface within the limit.
    keep=norm(first.origin-other.c)<=other.R+.05+first.farthest
    w=quad_points(order)
    pts=np.einsum("ij,kjl->kil",w,first.p[keep]).reshape(-1,3)
    chosen=other.dist(pts)<=.05
    fine=chosen.reshape(-1,order**2).mean(axis=1)@first.area[keep]/first.area.sum()
    print(r,a,b,n,order,"Dflat",min(am.a,se.a)*2,"n",*[len(u[0]) for u in bodies],
          "coverage continuous facets tool",exact,fine,run["coverage"],
          "tool vs continuous, tool vs facets (%)",100*(run["coverage"]/exact-1),100*(run['coverage']/fine-1))
if __name__=="__main__":
    for r in (4.,24.):
        for a,b in ((2.,2.),(2.4,2.4),(2.4,3.)):
            for n in ([0,0,1],[3,4,5]):
                case(r,a,b,n,16)
