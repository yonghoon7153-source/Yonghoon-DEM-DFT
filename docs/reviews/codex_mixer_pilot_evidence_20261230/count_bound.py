"""Degree-preserving diagnostic at the level of reported counts, NOT a physical bed.
Keep each SE's incident edge count to large AM particles, all other edges unchanged.
Find the lower bound on the CV by balancing large-AM column sums under these constraints.
"""
import sys
import numpy as np
from scene_check import source, frames, strict, cv

def balance(scene):
    typ,r,x=scene
    e=typ==3
    p=typ==1
    i,j,_=strict(x[e],r[e],x[p],r[p])
    n=p.sum()
    actual=np.bincount(j,minlength=n)
    # Order rows by SE. One continuous round-robin allocation. Every row keeps its sum.
    row=np.sort(i)
    col=np.arange(len(row))%n
    assert np.unique(row*n+col).size==len(row)
    assert np.array_equal(np.bincount(row),np.bincount(i))
    out=np.bincount(col,minlength=n)
    assert sum(actual)==sum(out)
    assert np.ptp(out)<=1
    # A transfer between two column sums with difference >1 strictly decreases sum of squares.
    q,s=divmod(len(row),int(n))
    lower=np.sqrt((s/n)*(1-s/n))/(q+s/n)
    assert abs(cv(out)-lower)<1.e-12
    return [cv(actual),cv(out),np.mean(out==0)]
if __name__=='__main__':
    with source(sys.argv[1]) as z:
        print('DEVELOPMENT_DATA_ONLY. Graph feasibility only. No coordinates assigned; no DEM inference.')
        print('Same uncoated SE degrees to 9 um AM, unchanged SE-SE and small-AM edges, constant radii.')
        print('cl, on and projected index invariant. Bare large-AM fraction and its contact CV can vary.')
        a=np.array([balance(f) for f in frames(z,'U')])
        print('Motion U, 10 samples. CV actual mean, count lower bound mean and max, balanced bare mean:')
        print(*('%.8f'%v for v in [a[:,0].mean(),a[:,1].mean(),a[:,1].max(),a[:,2].mean()]))
