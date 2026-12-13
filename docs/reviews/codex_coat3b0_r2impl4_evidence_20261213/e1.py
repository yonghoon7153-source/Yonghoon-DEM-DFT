"""Usage: python -B e1.py TREE. Validation of synthetic receipts only."""
from pathlib import Path
import math,sys,json,copy
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'scripts'))
import test_coating_mpm_stage3b_r2 as t
r=t.r2
rows={}
def probe(label,rec,sp,expected):
    result=r._verify_arm_spec_and_ledger_r2(rec,sp,require_tcoh_20=sp['w_ad']>0)
    rows[label]=dict(expected=expected,observed=result['pass'],errors=result['errors'])
for s in r.build_stage3b0_r2_specs():
    a=t._make_valid_r2_receipt(s)
    a['adhesion'].update(w_ad=0., w_star=0.,active_coh_particles_max=0,ruptured_particles_end=0,max_E_coh=0.,cum_e_coh_exit=0.,cum_D_coh_per_disk=[0.]*7)
    probe(s['arm_id'],a,s,True)
for part in ('adhesion','ledger_summary'):
    for v in ['absent',None,False,'0',float('nan'),-1e-5,1e-5,1e-15,math.nextafter(1e-15,math.inf)]:
        b=copy.deepcopy(a)
        if v=='absent':del b[part]['cum_D_coh']
        else:b[part]['cum_D_coh']=v
        probe(part+'.cum_D_coh='+str(v),b,s,v==1e-15)
for key in ('w_ad','w_star','active_coh_particles_max','ruptured_particles_end','max_E_coh','cum_e_coh_exit','cum_D_coh_per_disk'):
    for sign in (-1,1):
        b=copy.deepcopy(a)
        b['adhesion'][key]=sign if 'particles' in key else [sign*1e-5]+[0.]*6 if key.endswith('per_disk') else sign*1e-5
        probe(key+'_sign'+str(sign),b,s,False)
for s in r.build_stage3b1_r2_specs(include_cond_w1e4=True):
    a=t._make_valid_r2_receipt(s,n_attached=1,bar_theta_eps=12.)
    a['adhesion'].update(w_ad=s['w_ad'],w_star=s['w_star'],active_coh_particles_max=5,ruptured_particles_end=1,max_E_coh=1e-6,cum_e_coh_exit=0.,cum_D_coh_per_disk=[1e-6]+[0.]*6,cum_D_coh=1e-6)
    a['ledger_summary']['cum_D_coh']=1e-6
    probe(s['arm_id'],a,s,True)
for d in (-2e-12,-.5e-12,.5e-12,2e-12):
    b=copy.deepcopy(a)
    b['adhesion']['cum_D_coh']*=1+d
    probe('positive_w_relative_delta_'+str(d),b,s,abs(d)<1e-12)
m={k:v for k,v in rows.items() if v['observed']!=v['expected']}
print(len(rows),m)
Path('e1.json').write_bytes((json.dumps(dict(count=len(rows),mismatch_count=len(m),cases=rows),indent=2,allow_nan=False)+'\n').encode())
