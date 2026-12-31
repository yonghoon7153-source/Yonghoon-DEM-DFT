"""HE follow-up to sentence C, exploratory, unperturbed coefficients only.
A reaction minimum g(V) has a linear maximization formulation with mu_Li = mu0 - V.
Consequently g is concave in V. For each subinterval replace g_ox by its endpoint chord,
a lower bound, and maximize g_noO minus this affine chord by one LP over the whole subinterval.
A negative maximum certifies g_ox > g_noO there to numerical LP tolerance. Do the same for
each pure endmember versus each mixed result to rule out an inactive electrode.
No interpolation assumption, no extrapolation to any noise draws or new chemistry.
"""
from he_common import *
from dual import Chem,comp,vec,atoms,opt,np
def trial(chem,a,b,low,hi,chord_lo,chord_hi):
    el=tuple(sorted(set(dict(comp(a)))|set(dict(comp(b)))|{'Li'}))
    A,e=chem.mat(el)
    na,nb=[atoms(c)-dict(comp(c))['Li'] for c in (a,b)]
    x,y=vec(a,el),vec(b,el)
    lhs=np.vstack([np.c_[A,np.zeros(len(e))],np.r_[-x,na],np.r_[-y,nb]])
    rhs=np.r_[e,-chem.F(a),-chem.F(b)]
    bnds=[(chem.li-hi,chem.li-low) if i=='Li' else (None,None) for i in el+('t',)]
    slope=(chord_hi-chord_lo)/(hi-low)
    obj=[slope if i=='Li' else 0. for i in el]+[1.]
    return (chord_lo+slope*(chem.li-low))-opt(obj,lhs,rhs,bnds)
def endpoint(c,f,v):
    return (c.F(f,v)-c.F(f))/(atoms(f)-dict(comp(f))['Li'])
def cover(c,s,f,g,b,l,r,kind,depth=0):
    ref=lambda v:c.rx(f,b,v) if kind=='oxygen' else endpoint(c,f,v)
    m=trial(c,g,b,l,r,ref(l),ref(r))
    # Also check several explicitly evaluated points satisfy the computed bound.
    sample=[ref(v)-c.rx(g,b,v) for v in (l,(l+r)/2.,r)]
    assert m<=min(sample)+1.e-7
    if m>1.e-7 or depth>=12 or min(sample)<=1.e-7:
        return [[s,kind,l,r,round(m*1000,8),round(min(sample)*1000,8)]]
    return sum((cover(c,s,f,g,b,j,k,kind,depth+1) for j,k in [(l,(l+r)/2.),((l+r)/2.,r)]),[])
def main(path):
    c=Chem(); b='LiNiO2';data=[]
    for s in NEW:
        x,m,*_=case(s)
        for j in range(7):
            l,r=2.50+j*.25,2.75+j*.25
            for kind,f,g in [('oxygen',x,m),('self_X',x,x),('self_M',m,m),('electrode_X',b,x),('electrode_M',b,m)]:
                data.extend(cover(c,s,f,g,b,l,r,kind))
    tags=sorted({q[1] for q in data})
    summary={k:dict(n=len(v),min_bound=min(v,key=lambda r:r[4]),uncertified=sum(r[4]<=1.e-4 for r in v)) for k in tags if (v:=[r for r in data if r[1]==k])}
    print(summary)
    save(dict(summary=summary,scope='Post hoc numerical lower bounds using all unperturbed GGA+U snapshot entries, in meV per non-Li atom. Not a proof for all perturbations.',columns=['precursor','contrast','low_V','high_V','certified_LP_lower_bound','min_of_3_checks'],records=data),path)
if __name__=='__main__':main(sys.argv[1])
