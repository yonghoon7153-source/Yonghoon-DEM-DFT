"""Independent F3 and F5 adjudication. Run from the isolated tree after the two unchanged probes."""
from pathlib import Path
from copy import deepcopy
import json, math, sys
sys.path.insert(0,str(Path('scripts').resolve()))
import coating_mpm_stage3b as b
import test_coating_mpm_stage3b as t
evidence=Path(__file__).resolve().parent
gate=json.loads((evidence/'gate3.json').read_bytes())
raw=json.loads((evidence/'raw_consistency.json').read_bytes())
pub=gate['publication']
assert len(pub)==11
for name,r in pub.items():
    assert not r['prior_pass_retained']
    assert r['verdict']==('3B1_HOLD' if name.startswith('sweep') else '3B0_HOLD')
    assert r['rc']==(0 if name in ('corrupt_json','missing_arm') else 2)
    assert r['worker_calls']==int(name.endswith('worker_exception'))
assert len(gate['probes'])==44 and all(d['expected']==d['observed'] for d in gate['probes'].values())
assert not gate['step_counterexample']['verified']
for label in ('aggregate_larger_than_both_components','aggregate_smaller_than_one_component'):
    assert gate['extra'][label]['cache_skip'] is False and gate['extra'][label]['observed']=='3B0_HOLD'
assert {k:v['verdict'] for k,v in raw.items()}==dict(baseline='3B0_PASS',inconsistent_alias='3B0_HOLD',consistent_negative='3B0_HOLD')
legacy=[k for k,v in gate['extra'].items() if v['expected']!=v['observed']]
assert legacy==['registered_1e-12']
a=t._make_synthetic_3b0_results()
rows={}
def probe(tag,st,cu,ag,want):
    copy=deepcopy(a)
    row=next(iter(copy.values()))
    ls=row['ledger_summary']
    ls.update(max_registered_step_identity_rel_residual=st,max_registered_cum_identity_rel_residual=cu,max_registered_identity_rel_residual=ag)
    v=b.evaluate_stage3b0_suite(copy)['verdict']
    r=b._verify_finite_gl(ls)
    assert r['pass'] is want and v==('3B0_PASS' if want else '3B0_HOLD')
    rows[tag]=dict(step=st,cum=cu,aggregate=ag,gate=r['pass'],verdict=v,errors=r.get('errors',[]))
above=math.nextafter(1e-12,math.inf)
for tag,st,cu,ag,ok in [
    ('legacy_inconsistent',2e-16,2e-16,1e-12,False),
    ('aggregate_higher',2e-16,2e-16,9e-13,False),
    ('aggregate_lower',8e-16,2e-16,2e-16,False),
    ('step_equal',1e-12,2e-16,1e-12,True),
    ('cum_equal',2e-16,1e-12,1e-12,True),
    ('both_equal',1e-12,1e-12,1e-12,True),
    ('step_above',above,2e-16,above,False),
    ('cum_above',2e-16,above,above,False),
    ('zeros',0.,0.,0.,True),
]:
    probe(tag,st,cu,ag,ok)
print(json.dumps(dict(publication_holds=11,prior_pass_retained=0,raw_cases=3,old_expected_superseded=legacy,extra_rows=len(gate['extra']),residual_controls=rows),sort_keys=True,indent=2))
