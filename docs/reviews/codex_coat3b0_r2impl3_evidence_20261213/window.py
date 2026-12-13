"""Short algebra only, no simulation. Compare frozen PINCH window function with the r2 gate."""
import json, sys, copy
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'scripts'))
import test_coating_mpm_stage3b_r2 as t
r=t.r2
a='S3B0R2_C36_MU50_DT36_S202'
s=next(z for z in r.build_stage3b0_r2_specs() if z['arm_id']==a)
pn,dw,_,_=r.build_stage3b_r2_phases(s['dt_eff'])
scale=r.cm.SIGMA_Y*r.cm.D_SE*3.0
n,dt=pn[1:3]
data=dict(arm=a,total=n,dt=dt,zero_steps=n//4,solver_calls=0,cases=[])
for value in [.5,.49,.495]:
    z=t._make_valid_3b0_r2_suite()[a]
    j=dt*scale*value
    p=j/dt/scale
    dts=[dt]*n
    ps=[0.]*(n//4)+[p]*(n-n//4)
    z['blade_projection_diag']['PINCH'].update(n_jbn_positive=n-n//4,max_jbn=j)
    z['I_pinch']=float(np.sum(np.asarray(ps)*np.asarray(dts)))
    row=dict(plateau=p,peak_jbn=j,normalization=scale,integral=z['I_pinch'])
    widths={'P_bar_W':1.,'P_bar_W_half':.5,'P_bar_W_double':2.}
    for key,factor in widths.items():
        w=factor*r.s3b.W_C309
        assert w < (n-n//4)*dt
        z[key]=r.s3b.s2c._exact_pinch_window_stats(dts,ps,w)['max_p_blade_window_mean_over_sy']
        row[key]=dict(measured=z[key],relative_error=z[key]/p-1.)
    chk=r._verify_arm_spec_and_ledger_r2(z,s,require_tcoh_20=False)
    row.update(verified=chk['pass'],errors=chk['errors'])
    for key in widths:z[key]=p
    row['exact_algebra_verified']=r._verify_arm_spec_and_ledger_r2(z,s,require_tcoh_20=False)['pass']
    data['cases'].append(row)
print(data)
Path('window.json').write_bytes((json.dumps(data,indent=2,allow_nan=False)+'\n').encode())
