"""Check the six ideal lattices (no relaxation).  Periodic cubic translations
are enumerated explicitly in units of a/4.  Never treats an unmeasured hop as
a barrier.  Graph length here counts edges only, not time or kinetics.
"""
from common import *
import argparse,collections as co, math,itertools as it,gzip
import numpy as np
p=argparse.ArgumentParser()
p.add_argument('out',type=Path,nargs='?',default=Path('out'));a=p.parse_args()
terms=jsonf(a.out/'key_terms.json');M=json.loads(gzip.decompress(Path('data/ledger.json.gz').read_bytes()))
scale=M['a']/4
tet=np.array([[0,2,2],[2,0,2],[2,2,0]],int)
def xyz(n):
    B=np.array(list(it.product(range(n),repeat=3)),int)@tet
    return np.concatenate((B+1,B-1)), n*tet
def cell(n,site):
    pts,H=xyz(n)
    dop=(np.zeros(3,int) if site=='4a' else pts[0])
    li=list(range(int(site=='8c'),len(pts)))
    # For signed axes of the cubic point group, retain mappings that keep
    # both sublattices. A twofold sign change preserves the 8c site symmetry.
    inv=np.linalg.inv(H)
    def mod(P):return np.rint((np.asarray(P)@inv%1)*4*n).astype(int)%(4*n)
    tab={tuple(x):i for i,x in enumerate(mod(pts))}
    assert len(tab)==len(pts)
    ops=[]
    for signs in it.product([-1,1],repeat=3):
        if site=='8c' and math.prod(signs)<0:continue
        for perm in it.permutations(range(3)):
            rot=(pts-dop)[:,perm]*signs+dop
            op=tuple(tab[tuple(x)] for x in mod(rot))
            assert set(op)==set(range(len(pts)))
            ops.append(op)
    assert len(set(ops))==(48 if site=='4a' else 24)
    shifts=np.array(list(it.product(range(-3,4),repeat=3)))@H
    def d2(p):
        near=pts-p
        dd=near[:,None,:]+shifts[None,:,:]
        return np.einsum('ijk,ijk->ij',dd,dd).min(axis=1)
    dist=d2(dop)
    DD=np.stack([d2(p) for p in pts])
    shells=sorted(set(map(int,dist[li])))
    def shell(i):return shells.index(int(dist[i]))+1
    def canon(v):return min(tuple(sorted(g[i] for i in v)) for g in ops)
    def far(v,w):
        keep=[i for i in v if i!=w]
        pool=sorted(set(li)-set(keep))
        Q=np.stack([dist]+[DD[i] for i in keep])
        mn=Q.min(axis=0)
        sm=np.sqrt(Q).sum(axis=0)
        cands=[i for i in pool if mn[i]==mn[pool].max()]
        candsum=[i for i in cands if sm[i]+1e-9>=sm[cands].max()]
        pick=min(candsum,key=lambda i:(canon(keep+[i]),i))
        nb=[j for j in pool if DD[pick,j]==4]
        Hmin={i:min(mn[i],mn[pick]) for i in nb}
        h=[i for i in nb if Hmin[i]==max(Hmin.values())]
        hs=[i for i in h if sm[i]+1e-9>=sm[h].max()]
        to=min(hs,key=lambda i:(canon(keep+[i]),i))
        return pick,to,len(cands),len(candsum),float(scale*np.sqrt(mn[pick])),float(scale*np.sqrt(mn[to]))
    def dist_edges(v,target):
        goal=canon(target)
        seen={canon(v)}
        q=co.deque([(tuple(v),0)])
        while q:
            vs,k=q.popleft()
            if canon(vs)==goal:return k
            for w in vs:
                for j in li:
                    if j in vs or DD[w,j]!=4:continue
                    u=canon([j if i==w else i for i in vs])
                    if u not in seen:
                        seen.add(u);q.append((u,k+1))
        return None
    return shell,canon,far,dist_edges,li,dist
by={};cens={}
for n in [3,4]:
    cells={s:cell(n,s) for s in ('4a','8c')}
    for ele,t in terms['cells'][str(n)].items():
        site=t['key'].split('_')[-1];shell,canon,far,D,li,dist=cells[site]
        V=t['V']
        for r in t['releases']:
            j,h,nmax,nsum,dm,dto=far(V,r[1])
            assert r[2]==j and math.isclose(dm,r[6],abs_tol=1e-7)
        w=t['released_w'];R=sorted([v for v in V if v!=w]+[t['dest']])
        j,h,nmax,nsum,dm,dto=far(V,w)
        assert [j,h]==t['far_hop']
        assert all(shell(x)==1 and shell(y)==2 for _,x,y in t['escapes'])
        res=dict(canonical_C=canon(V),canonical_R=canon(R),C_shells={str(x):shell(x) for x in V},
           release_origin=w,escape_origin=[x[1] for x in t['escapes']],destination=j,far_hop_to=h,
           far_min_A=dm,far_end_min_A=dto,tied_maxmin=nmax,tied_after_sum=nsum,
           min_100_edges_to_any_symmetric_R=D(V,R),dopant_per_formula=1/n**3,
           nominal_vacancy_site_fraction=len(V)/(2*n**3),omitted_escape=not t['escapes'])
        if t['escapes']:
            _,x,y=t['escapes'][0];after=sorted([v for v in V if v!=x]+[y])
            res.update(canonical_after_escape=canon(after),min_more_edges_from_escape=D(after,R))
        if n==3:
            ids={tuple(map(int,r[1].split('|V')[1].split('.'))):r for r in M['config'] if r[0]==t['key']}
            raw=co.Counter(canon(combo) for combo in it.combinations(li,len(V)))
            assert set(ids)==set(raw)
            cens[ele]=dict(inequivalent=len(raw),all=sum(raw.values()),used=sum(r[2]=='ok' for r in ids.values()))
            q=sorted((r[3],oid) for oid,r in ids.items() if r[2]=='ok')
            assert q[0][1]==canon(V)
            res.update(runner_up=q[1][1],runner_up_shells=[shell(x) for x in q[1][1]],
                       A=[r['orbit'] for r in terms['A'][ele]['A']])
            if len(V)==1:
                res['single_vacancy_series']=[dict(orbit=i[0],multiplicity=raw[i],shell=shell(i[0]),
                    d_A=float(scale*np.sqrt(dist[i[0]])),E_minus_C=z-q[0][0]) for z,i in q]
        by[ele+'_'+str(n)]=res
assert by['Zn_3']['runner_up_shells']==[1] and by['Zn_3']['omitted_escape']
for n in (3,4):
    for el in ('Al','Ga'):
        x=by[el+'_'+str(n)]
        assert x['release_origin'] not in x['escape_origin'] and x['min_more_edges_from_escape']>0
out=dict(units='Angstrom, eV; geometric connectivity in ideal lattice only',
         six_classes=cens,lattice=by)
save(a.out/'geometry.json',out)
print(cens)
for k,t in by.items():
    print(k,t['C_shells'],t.get('runner_up_shells'),t['min_100_edges_to_any_symmetric_R'],t.get('min_more_edges_from_escape'),t['tied_maxmin'],t['tied_after_sum'])
