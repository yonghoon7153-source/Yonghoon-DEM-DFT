"""Recompute the F4 signed percentage decomposition. See opening4.py for samples."""
from pathlib import Path
import json, sys, math
import numpy as np
p=Path(sys.argv[1])
record={}
for tag in ('1','2','4','disabled','muted'):
    row=json.loads((p/(tag+'.json')).read_bytes())
    record[tag]=row
    if not tag.isdigit():
        assert row['work_v22_left']==row['work_trap']==row['work_mid']==0
        assert row['rel_error_reported']==1
        continue
    d0,d1,A,t0,t1,m0,b0,m1,b1,reg=np.load(p/(tag+'.npy'),allow_pickle=False).T
    # Active step-particle pairs with traction at either end.
    # E+D uses old and new stored energy plus exact damage increment.
    ref=row['opening_ref']
    sy=.04
    sc=.5*sy
    wad=.003*sy*.06
    df=2*wad/sc
    dp=.2*df
    Q=0.5*A*(t1*d1-t0*d0)+A*(wad/(df-dp))*np.maximum(0,np.minimum(m1,df)-np.maximum(m0,dp))
    assert abs(math.fsum(Q)/ref-1)<1e-11
    dd=d1-d0
    secant=.5*A*(t1-t0)*dd
    geo=A*t0*dd-reg
    kink=Q-.5*A*(t1+t0)*dd
    growing=(b1>b0)
    def pct(arr): return math.fsum(arr)/ref*100
    assert not np.any((dd<0)&growing)
    def stats(mask):
        return dict(n=int(mask.sum()),secant=pct(secant[mask]),geom=pct(geo[mask]),kink=pct(kink[mask]))
    row['decomp_pct_E_minus_left']=dict(
        rising_without_damage=stats((dd>=0)&~growing),softening_or_rupture=stats(growing),
        unloading=stats(dd<0),
        geometry=pct(geo),kink=pct(kink),total=pct(Q-reg))
    row['corners_pct_E_minus_scalar_trap']=dict(
        zero=stats((d0<0)&(d1>0)),peak=stats((m0<dp)&(m1>dp)),
        rupture=stats((m0<df)&(m1>=df)),all=stats(np.ones(len(A),dtype=bool)))
    row['relative_difference_if_omit_unloading_pp']=pct(secant[dd<0])
    row['scalar_trap_minus_vector_trap_pct']=pct(.5*A*(t1+t0)*dd)-row['work_trap']/ref*100
    row['pct_ref_minus_left']=pct(Q-reg)
    row['pct_ref_minus_scalar_trap']=pct(kink)
    row['pct_scalar_minus_vector_traps_direct']=100*math.fsum([math.fsum(.5*A*(t1+t0)*dd),-row['work_trap']])/ref
    assert abs(row['pct_scalar_minus_vector_traps_direct']+pct(kink)+row['signed_pct_trap'])<1e-10
    row['five_terms_sum_pct']=math.fsum([pct(secant[(dd>=0)&~growing]),pct(secant[growing]),pct(secant[dd<0]),pct(geo),pct(kink)])
    assert abs(row['five_terms_sum_pct']-row['pct_ref_minus_left'])<1e-10
    assert row['n_shared']==row['steps']-1 and row['max_abs_next_force_discrepancy']==0
    assert abs(pct(Q-reg)+row['signed_pct_v22_left'])<1e-10
record["orders_abs"]={key:[math.log2(abs(record[t][key]/record[u][key])) for t,u in [('1','2'),('2','4')]]
                      for key in ('signed_pct_v22_left','signed_pct_mid','signed_pct_trap')}
assert abs(record['1']['signed_pct_trap'])>abs(record['2']['signed_pct_trap'])>abs(record['4']['signed_pct_trap'])
print(json.dumps(record,sort_keys=True,indent=2,allow_nan=False))
