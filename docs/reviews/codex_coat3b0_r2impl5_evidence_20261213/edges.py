"""Independent F1 tests, receipts and a synthetic pressure history only. Argument: isolated tree."""
from pathlib import Path
import sys, json, copy, math
from decimal import Decimal as D
import numpy as np
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'scripts'))
import test_coating_mpm_stage3b_r2 as t
r=t.r2
W=r.s3b.W_C309
S=r.cm.SIGMA_Y*r.cm.D_SE*3.
keys=('P_bar_W_half','P_bar_W','P_bar_W_double')
def adjacent(v):
    a,b,c=map(lambda x:D(str(x)),v)
    slack=D('1.0000000001')
    return max(a/2,c)<=b*slack and b<=min(a,c*2)*slack
out=[]
checks=0
for sp in r.build_stage3b0_r2_specs():
    rec=t._make_valid_r2_receipt(sp)
    n,dt=r.build_stage3b_r2_phases(sp['dt_eff'])[0][1:3]
    assert dt<W/2 and n*dt>2*W
    def verify(vals,k,J,I):
        cp=copy.deepcopy(rec)
        cp.update(dict(zip(keys,vals)))
        cp['blade_projection_diag']['PINCH'].update(n_jbn_positive=k,max_jbn=J)
        cp['I_pinch']=I
        return r._verify_arm_spec_and_ledger_r2(cp,sp,require_tcoh_20=False)
    edges=[]
    for eps in (0.,5e-11,2e-10):
        q=1.+eps
        for j,vals in enumerate(((1.*q,.5,.375),(.5,.5*q,.375),(.75,.5,.25/q),(.75,.5,.5*q))):
            status=verify(vals,n,1.5*dt*S,1.5*dt*n)
            expected=adjacent(vals)
            assert expected==status['pass']==(eps<=1e-10),(eps,j,status)
            if not expected:
                assert status['errors']==['P_bar_W_inconsistent_with_P_bar_W_'+('half' if j<2 else 'double')]
            edges.append([j,eps,expected,status['pass']])
    pulse=[]
    J=.8*S*dt
    for pos in (0,n//2,n-1):
        p=np.zeros(n)
        p[pos]=J/dt/S
        vals=[r.s3b.s2c._exact_pinch_window_stats(np.full(n,dt),p,w)['max_p_blade_window_mean_over_sy'] for w in (W/2,W,2*W)]
        ref=[float(D(str(J))/D(str(S))/D(str(w))) for w in (W/2,W,2*W)]
        diff=max(abs(v/z-1.) for v,z in zip(vals,ref))
        assert adjacent(vals) and diff<1e-10 and verify(vals,1,J,J/S)['pass']
        # All three means scaled together: pairwise checks alone would pass.
        half=[x/2 for x in vals]
        bad=verify(half,1,J,J/S)
        assert adjacent(half) and not bad['pass']
        assert sorted(bad['errors'])==sorted(k+'_mismatch_single_pinch_impulse' for k in keys)
        pulse.append(dict(index=pos,original=True,scaled=False,relative_error=diff))
    zeros=[]
    for vals in ((0.,0.,0.),(0.,.5,.5),(.5,0.,.5),(.5,.5,0.)):
        allzero=not any(vals)
        z=verify(vals,0 if allzero else n,0. if allzero else S*dt,0. if allzero else n*dt)
        assert z['pass']==allzero
        zeros.append(z['pass'])
    checks+=len(edges)+len(pulse)*2+len(zeros)
    out.append(dict(arm=sp['arm_id'],n=n,dt=dt,edges=edges,single=pulse,zero_cases=zeros))
result=dict(steps_simulated=0,arms=len(out),checks=checks,edge_rows='index 0..3 for lower/upper half-W and lower/upper W-double. Then excess, predicted and actual.',zero_rows='ledger only: all zero, then half, W and double zero separately',max_rel=max(d['relative_error'] for a in out for d in a['single']),cases=out)
assert checks==154
Path('edges.json').write_bytes((json.dumps(result,indent=2,allow_nan=False)+'\n').encode())
print(checks,result['max_rel'])
