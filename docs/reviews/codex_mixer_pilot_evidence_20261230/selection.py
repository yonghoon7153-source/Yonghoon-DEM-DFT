"""MIXPILOT-1230: sensitivity to which contacts are removed, not a new run.
No hypothesis of material transport. Only the SE-SE graph on a measured frame is retained.
"""
from scene_check import source, frames, strict, thin, CG
from scipy.spatial import cKDTree
from scipy.optimize import brentq
import sys
import numpy as np

def removal(f):
    t,r,x=f
    e=t==3
    p=t==1
    s=t==2
    n=int(e.sum())
    i,j,_=strict(x[e],r[e],x[e],r[e],True)
    deg=np.bincount(np.r_[i,j],minlength=n)
    spaces=[]
    for role in (p,s):
        dist=cKDTree(x[role]).query(x[e])[0]
        spaces.append((dist-r[e]-r[role][0])/CG)
    gap=np.minimum(*spaces)
    order=np.argsort(gap,kind='stable')
    base=np.mean(deg>0)

    def by_rule(use):
        kept=np.zeros(n,dtype=bool)
        kept[use]=True
        link=kept[i]&kept[j]
        touched=np.zeros(n,dtype=bool)
        touched[i[link]]=True
        touched[j[link]]=True
        return touched.sum()/len(use)

    res=[]
    assert abs(by_rule(order)-base)<1e-14
    for idx,m in ((25,9296),(50,6198)):
        # No replacement. The two sorted deletion rules are alternatives, not bounds.
        assert gap[order[n-m-1]]!=gap[order[n-m]]
        assert gap[order[m-1]]!=gap[order[m]]
        h=brentq(lambda d:p.sum()*((4.5+d)**3-4.5**3)+s.sum()*((2.+d)**3-8.)-(n-m),0.,1.)
        res.append([base,thin(deg,m),by_rule(order[n-m:]),by_rule(order[:m]),
                  np.mean(gap<h),float((gap<h).sum()>(n-m))])
    return res

def main(z,next_x):
    print('DEVELOPMENT_DATA_ONLY, fixed-vertex deletion diagnostics. Not a physical shell injection.')
    print('First four columns: % mobile nonisolated. Fifth: % that would geometrically intersect the larger AM.')
    print('Last column: scenes requiring more moves than deletions if no overlaps were allowed.')
    print('arm %nominal unmodified random remove-near-first remove-far-first overlap-marginal #infeasible')
    for arm in ['U','C']:
        y=np.array([removal(f) for f in frames(z,arm)])
        for pc,sub in zip((25,50),y.transpose(1,0,2),strict=True):
            print(arm,pc,*['%.6f'%v for v in 100*sub[:,:-1].mean(axis=0)],int(sub[:,-1].sum()))
            actual=next_x['X'+str(pc)]
            print('actual less null in percentage points of total SE: random, near-first, far-first',
                  *['%+.6f'%v for v in (100-pc)*(actual-sub[:,1:4].mean(0))])
if __name__=='__main__':
    from scene_check import rec
    with source(sys.argv[1]) as z:
        next_x={a:np.mean([rec(*f)['cl'] for f in frames(z,a)]) for a in ['X25','X50']}
        main(z,next_x)
