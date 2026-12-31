"""Exploratory stress test for continuous voltage language.
Rebuild the frozen per-formula perturbations directly from the compressed MP records.
Use dual LP to check the stored grid and lower-bound the *entire* interval difference, as in interval.py.
Distinguish oxygen's sign from whether the minimizing mixture actually needs both components.
This is a post-result diagnostic. It does not alter the original eight-point rule.
"""
from he_common import *
from dual import Chem,comp,vec,atoms,np
from interval import trial,endpoint
from multiprocessing import get_context
import os,lzma
def setup():
    global choices,muindex
    best={}
    with lzma.open(DB/'thermo_GGA_GGA+U.jsonl.xz','rt') as h:
        for text in h:
            a=json.loads(text)
            if not isinstance(a,list):continue
            f=tuple(sorted((k,round(v/a[3],7)) for k,v in a[2].items()))
            if f not in best or best[f][5]>a[5]:best[f]=a
    choices=sorted(best.values(),key=lambda q:q[1])
    muindex=next(i for i,v in enumerate(choices) if set(v[2])=={'Li'})
def check(j):
    z=np.random.default_rng([20261228,j]).normal(0,.024,len(choices))
    chem=object.__new__(Chem)
    chem.db=[(set(p[2]),p[2],(p[5]+z[i])*p[3]) for i,p in enumerate(choices) if p[6] is not None and p[6]<=.12]
    chem.li=choices[muindex][5]+z[muindex]
    b='LiNiO2';bounds=[];worst=0;not_interior=[];signlosses=[];vgrid=[float(v.split('@')[1]) for v in NI]
    for s in NEW:
        x,m,*_=case(s)
        for f in [x,m]:
            for key,v in zip(NI,vgrid):
                g=chem.rx(f,b,v);err=abs(V['bands'][f][key][j]-g)
                worst=max(worst,err)
                if min(endpoint(chem,f,v),endpoint(chem,b,v))-g<1.e-8:
                    not_interior.append([s,'oxide' if f==x else 'metal',key])
        for a,c in zip(vgrid,vgrid[1:]):
            todo=[(a,c,0)];ans=[]
            while todo:
                left,right,level=todo.pop();z0=chem.rx(x,b,left);z1=chem.rx(x,b,right)
                y=trial(chem,m,b,left,right,z0,z1)
                if y>1.e-7:ans.append(y)
                elif level>=12:
                    ans.append(y);signlosses.append([s,left,right,y])
                else:
                    mid=(left+right)/2
                    todo.append((left,mid,level+1));todo.append((mid,right,level+1))
            bounds.append((min(ans),s,a))
    assert worst<5.01e-7,(j,worst)
    for k in [Chem.mat,Chem.onset,Chem.F,Chem.rx]:k.cache_clear()
    return dict(draw=j,max_grid_abs_error_eV=round(worst,12),minimum_lower_bound_eV=min(bounds),not_strict_interior_on_grid=not_interior,uncertified=signlosses)
def run(path):
    with get_context('spawn').Pool(int(os.environ.get('HE_JOBS','3')),initializer=setup) as pool:
        res=[]
        for i,d in enumerate(pool.imap_unordered(check,range(200))):
            res.append(d)
            if (i+1)%20==0:print(i+1,flush=True)
    res.sort(key=lambda e:e['draw'])
    lo=min((r['minimum_lower_bound_eV'],r['draw']) for r in res)
    misses=[(r['draw'],x) for r in res for x in r['uncertified']]
    edge=[(r['draw'],x[0],x[2]) for r in res for x in r['not_strict_interior_on_grid']]
    from collections import Counter
    g=Counter((s,v) for i,s,v in set(edge));c=Counter(s for i,s in {(i,s) for i,s,v in edge})
    summary=dict(draws=len(res),n_intervals=len(res)*len(NEW)*7,oxygen_lower_bound_eV_per_nonLi=lo,n_unsupported_intervals=len(misses),n_noninterior_either_on_grid=len(set(edge)),by_grid_pair={s+' '+v:n for (s,v),n in sorted(g.items())},draws_with_one_or_more_noninterior_for_oxide=dict(sorted(c.items())),grid_comparisons=200*len(NEW)*8*2)
    print(summary)
    save(dict(summary=summary,draws=res),path)
if __name__=='__main__':run(sys.argv[1])
