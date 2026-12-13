"""Replay only the receipt evaluator. Test the legacy ledger comparison on deep copies."""
import json,sys,hashlib,copy
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
import coating_mpm_stage3b as b
p=root/'docs/data/coating_stage3b0_20261213'
s=json.loads((p/'stage3b0_summary.json').read_bytes())
arms={f.parent.name:json.loads(f.read_bytes()) for f in sorted(p.glob('S3B0_*/arm_receipt.json'))}
assert len(arms)==7 and all(a['arm_id']==i and a['w_ad']==0 and a['status']=='COMPLETE' for i,a in arms.items())
assert {i:a['status'] for i,a in arms.items()}==s['arm_statuses']
for a in [s,*arms.values()]:
    assert a['label']=='DEVELOPMENT_DATA_ONLY'
    assert all(a[k] is False for k in ('physics_result','stage3_go','three_dimensional_go'))
    assert a['design_decision_note']==s['design_decision_note']
ev=b.evaluate_stage3b0_suite(arms)
canon=lambda a:json.dumps(a,allow_nan=False,sort_keys=True,separators=(',',':')).encode()
r=b.verify_stage3b0_summary_consistency(s,ev)
assert r['pass'] and ev['verdict']=='3B0_HOLD' and not r['errors']
assert canon(ev)==canon({k:s[k] for k in ev})
arm=next(iter(arms))
field='max_registered_identity_rel_residual'
old=arms[arm]['ledger_summary'][field]
x={}
for k,new in [('unchanged',old),('above',old+8e-16),('below',old-8e-16),('relative_1e-13',old*(1+1e-13))]:
    t=copy.deepcopy(arms)
    ls=t[arm]['ledger_summary']
    ls[field]=new
    result=b._verify_finite_gl(ls)
    suite=b.evaluate_stage3b0_suite(t)
    diff=abs(new-old)
    x[k]=dict(original=old,variant=new,abs_diff=diff,as_absolute_1e_minus_15=diff<=1e-15,
            as_relative_1e_minus_15=diff<=1e-15*max(old,new),gl_check=result,G3B0_L=suite['gates']['G3B0-L'])
    assert result['pass']==suite['gates']['G3B0-L']==(k in ('unchanged','relative_1e-13'))
c24=arms['S3B0_C24_MU50_DT24_S202']
out=dict(eval_keys=sorted(ev),canonical_sha256=hashlib.sha256(canon(ev)).hexdigest(),exact_all_eval_keys=True,
         consistency=r,verdict=ev['verdict'],gates=ev['gates'],ledger_test_arm=arm,tests=x,
         c24={k:c24[k] for k in ['P_dwell','L_c_jn_per_disk','theta_react_dwell_end_deg','per_disk_separation']})
Path('official.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
print(r,ev['gates'],arm)
