"""Independent geometry controls. All lengths in engine cells. No force simulation."""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from math import pi, sqrt, hypot
import suyoung_3d_contact_area as A

def marks(r,step):
    n=math.ceil(4*pi*r*r/step**2)
    i=np.arange(n)+.5
    z=1-2*i/n
    t=pi*(1+sqrt(5))*i
    return np.column_stack((np.sqrt(1-z*z)*np.cos(t), np.sqrt(1-z*z)*np.sin(t), z))

def give(bodies,**kw):
    u,points,radii=zip(*bodies)
    return A.read(np.vstack(points),np.repeat(np.arange(len(u)),list(map(len,u))),
                  np.arange(len(u))==0,np.vstack(u),radii,(150.,150.),1.,**kw)

class Crown:
    """Cap flattened to radius a, then an optional parabolic blend out to b.
    q is radial position. The depth from the flat increases monotonically."""
    def __init__(self,R,a,b):
        self.R,self.a,self.b=R,a,b
        self.zb=sqrt(R**2-b**2)
        self.c=b/(2*self.zb*(b-a)) if b>a else 0.
        self.height=self.zb+self.c*(b-a)**2

    def depth(self,q):
        return self.c*max(0,q-self.a)**2 if q<=self.b else self.height-sqrt(max(0,self.R**2-q**2))

    def area(self,stop=None):
        q=self.R if stop is None else stop
        arc=quad(lambda x:2*pi*x*hypot(1,2*self.c*(x-self.a)),self.a,min(self.b,q),epsabs=1e-12)[0]
        cap=2*pi*self.R*(self.zb-sqrt(max(0,self.R**2-q*q))) if q>self.b else 0.
        return pi*self.a**2+arc+cap+(2*pi*self.R**2 if stop is None else 0.)

    def near_area(self,other=None,limit=.05,gap=0.):
        # By axial symmetry the nearest point lies on the same meridian.
        # Beyond the flat, the minimizer on the other solid has radius in [a,q].
        def dist(q):
            d=self.depth(q)+gap
            if other is None or q==self.a:
                return d
            y=min(q,other.R)
            def f(t):
                return hypot(q-t,d+other.depth(t))
            return min(f(self.a),f(y),minimize_scalar(f,method="bounded",bounds=(self.a,y),
                                                      options={"xatol":1e-12}).fun)
        if gap>limit:
            return 0.
        q=brentq(lambda x:dist(x)-limit,self.a,self.R)
        return self.area(q)

    def sample(self,step,normal,origin):
        u=marks(self.R,step)
        p=u*self.R
        z=p@normal
        q=np.linalg.norm(p-z[:,None]*normal,axis=1)
        at=(z>0)&(q<self.b)
        p[at]+=(self.height-np.array([self.depth(x) for x in q[at]])-z[at])[:,None]*normal
        return u,p-self.height*normal+origin,self.R

def pct(x,y):
    return 100*(x/y-1)

def cases():
    place=np.array([75.,75.,30.])
    print("R_am R_se diameter blend step axis gap  exact_area read_area error_%  exact_coverage read_coverage error_%  back")
    for a,b,r,ss in [(1,1,4,[.70]),(1.5,1.5,4,[.70]),(2,2,4,[.70,.35]),
                     (2.4,2.4,4,[.70,.35,.175,.0875]),(2.4,2.4,8,[.70,.35]),
                     (2.4,2.4,24,[.70]),(2.4,3,4,[.70,.35,.175]),
                     (2.4,3,8,[.70,.35]),(2.4,3,24,[.70]),(3,3,4,[.70]),
                     (.4,.4,4,[.70])]:
        x,y=Crown(r,a,b),Crown(4.,a,b)
        for step in ss:
            for name,n in zip(["z","tilted"],([0,0,1],[3,4,5])):
                normal=np.array(n)/np.linalg.norm(n)
                for gap in ([0.,.04,.06] if a==2.4 and r==4 and step==.7 else [0.]):
                    ref=x.near_area(y,gap=gap)
                    avg=(ref+y.near_area(x,gap=gap))/2
                    cov=ref/x.area()
                    if r==4 and a==b and gap==0 and a<2.8:
                        # Independent closed form for this contact band on two identical caps.
                        assert abs(ref-(pi*a*a+2*pi*r*(2*r*.05+.05**2)/(4*x.height)))<1e-9
                    s=give([x.sample(step,normal,place),y.sample(step,-normal,place+normal*gap)])
                    got=s["area_um2"]["AM-SE"]
                    print(r,4,round(2*a,4),round(b-a,4),step,name,gap,
                          f"{avg:.7f} {got:.7f} {pct(got,avg) if avg else '-'} {cov:.9f} {s['coverage']:.9f}",
                          pct(s['coverage'],cov) if cov else '-', s['left_behind'])
    print("plate R4, diameter, step, exact_0.05, measured, error_%")
    for a in (.4,1.,1.5,2,2.4,3.):
        x=Crown(4,a,a)
        ref=x.near_area()
        assert abs(ref-(pi*a*a+2*pi*4*.05))<1e-9
        for step in [.7,.35]:
            got=give([x.sample(step,np.array([0.,0.,-1.]),place)],floor_um=place[2])['grains'][0]['touches_floor_um2']
            print(2*a,step,ref,got,pct(got,ref))

def triple():
    # A ball partitioned into three equal azimuthal sectors. Pair contacts
    # are half discs of radius R sharing the z axis. On the *outer* sphere
    # add the band of angular width arcsin(limit/r_xy) next to either cut.
    R=6.
    limit=.05
    r=R/(3**(1/3))
    z0=sqrt(R**2-(limit/math.sin(pi/3))**2)
    outer=4*R*(quad(lambda z:math.asin(limit/sqrt(R**2-z**2)),0,z0,epsabs=1e-11)[0]+(R-z0)*pi/3)
    ref=(pi*R**2+outer)/(pi*R**2+4*pi*R**2/3)
    print("triple: step ref_cov cov error_% ref_per_pair pair_areas n_back")
    for step in [.7,.35,.175]:
        out=[]
        for phi in np.arange(3)*2*pi/3:
            unit=lambda t:np.array([math.cos(t),math.sin(t),0.])
            o=.45*R*unit(phi)
            u=marks(r,step)
            length=np.sqrt((u@o)**2+R*R-o@o)-u@o
            for sign in (-1,1):
                n=unit(phi+sign*5*pi/6)
                length=np.minimum(length,(-o@n)/np.maximum(u@n,1e-15))
            p=o+length[:,None]*u
            out.append((u,p+20.,r))
        res=give(out)
        print(step,ref,res["coverage"],pct(res["coverage"],ref), (pi*R**2+outer)/2,
              [round(e["area_um2"],5) for e in res["pairs"]], res["left_behind"])

def directional():
    # Isotropic diagonal is not an isotropic second moment.
    v=np.ones(3)/sqrt(3.)
    n=Crown(4,2.4,2.4)
    pt=np.array([75.,75.,35.])
    s=give([n.sample(.35,v,pt),n.sample(.35,-v,pt)])
    for k in ["centres","normals"]:
        mat=np.array(s[k]["AM-SE"])
        print(k,"111 axis, diagonal",mat.diagonal(),"xz",mat[0,2],"eigenvalues",np.linalg.eigvalsh(mat))

if __name__=="__main__":
    cases()
    triple()
    directional()
