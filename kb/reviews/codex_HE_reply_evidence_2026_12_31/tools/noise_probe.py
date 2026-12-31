"""Seed replay and two shuffle nulls. Uses the pinned author solver, with a second tally for any ties.
Only the reviewed equilibrium LP is used. Requires a Linux-like multiprocessing environment with fork.
This file does not run any electronic structure, ML, ranking or other campaign program.
"""
from he_common import *
import os
for z in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[z]='1'
from multiprocessing import get_context
sys.path.insert(0,str(ROOT/'tools/cascade'))
import neutral_recalc as n
import mp_snapshot
import numpy as np
from collections import Counter
def one(j):
    h=n.shuffled(H,j%200,None if j<200 else PHASES)
    @__import__('functools').lru_cache(None)
    def e(f,l):return h.react(parse(f),parse(CLOSED[l]))[0]
    a=b=touched=ties=tol=0
    for s in OX:
        x,m,_,p,u,*_=case(s)
        if s in NEW and all(e(x,l)>e(m,l) for l in SIDES):a+=1
        d=[e(p,l)-e(u,l) for l in SIDES]
        if min(d)>0:b+=1
        if min(d)>1e-9:tol+=1
        if min(d)>=0 and OX[s]['site']=='Li':touched+=1
        if min(d)>0 and OX[s]['site']=='P':touched+=1
        ties+=int(0 in d)
    return [a,touched,b,tol,ties]
def main(path,workers):
    global H,PHASES
    H=n.snapshot(str(DB),'GGA_GGA+U');PHASES=mp_snapshot.Snapshot(str(DB)).phases('GGA_GGA+U')
    stats={}
    for key,times in [('bands',1.),('bands_2x',2.)]:
        need=n.need_bands(ROWS,n.VOLTS if times==1 else ())
        arr=n.bands(H,need,draws=200,jobs=workers,times=times)
        assert set(arr)==set(V[key])
        diff=[];cnt=0
        for f in arr:
            assert set(arr[f])==set(V[key][f])
            for lane,dd in arr[f].items():
                assert len(dd)==len(V[key][f][lane])==200
                for i,(m,q) in enumerate(zip(dd,V[key][f][lane])):
                    cnt+=1
                    if m!=q:diff.append([f,lane,i,m,q])
        stats[key]=dict(n=cnt,changed=len(diff),examples=diff[:3]);print(key,stats[key],flush=True)
    with get_context('fork').Pool(workers) as p:vals=p.map(one,range(400),chunksize=3)
    for key,rows in [('by_formula',vals[:200]),('by_structure',vals[200:])]:
        take=lambda i,how:sum(how(r[i]) for r in rows)
        sc=dict(V1_ge_27=take(0,lambda x:x>=27),V1_29=take(0,lambda x:x==29),V2_as_code_ge_33=take(1,lambda x:x>=33),V2_ge_33=take(2,lambda x:x>=33),V2_36=take(2,lambda x:x==36),V2_ge_33_with_tol=take(3,lambda x:x>=33),both_as_code=sum(r[0]>=27 and r[1]>=33 for r in rows),tied_pairs=sum(r[4] for r in rows),different_trial_counts=sum(r[1]!=r[2] for r in rows))
        print(key,sc,flush=True);stats[key]=dict(summary=sc,per_trial=rows)
    stats['columns']=['V1','V2_author_predicate','V2_strict_positive','V2_positive_gt_1e-9','V2_any_exact_tie_pairs']
    stats['noise_scope']='One normal deviate per surviving reduced composition. Draw common to all samples and lanes. Only phases within 0.12 eV/atom. Shuffles test base signs, not stability to the noise draws.'
    save(stats,path)
if __name__=='__main__':main(sys.argv[1],int(os.environ.get('HE_JOBS','3')))
