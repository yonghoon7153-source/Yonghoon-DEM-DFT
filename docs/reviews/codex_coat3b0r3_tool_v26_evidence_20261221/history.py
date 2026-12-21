"""All fixtures are synthetic. Re-evaluate on disk, never launch."""
import sys
from pathlib import Path
import tempfile
from unittest.mock import patch
from scripts import test_coating_mpm_stage3b0_r3 as t
d = t._drv()
A, B = t._V2_OLD_ENV, t._V2_NEW_ENV
print(sys.version.split()[0])
def flow(title, one, two=None, arm='R1'):
    data = t._v24_flow(d, one, two)
    r = data['per_arm'][arm]
    print(title, 'prior', data['before'], 'arm', r['class'], r.get('next_action'),
          'verdict', data['verdict'], 'evaluate/verify/bundle', data['evaluate_only'][0],
          data['verify_out'][0], data['bundle'][0], 'archive',
          (data['archive_summary'] or {}).get('verdict'))

def first(env):
    return {k:t._v2_att(d,k,1,env=env) for k in t.TAGS}
arms = first(A)
w = 4e-17
arms['R7'] = t._v2_att(d,'R7',1,core_mut=lambda c:t.set_ledger_positive(c,blade=w))
obs = arms['R7']['receipt']['observer']
q = obs['positive_rows'][0]
obs.update(n_viol_b=1,viol_rows=[{k:q[k] for k in ('phase','phase_step','step','w_blade','w_b')}],
           ratio_max_b=d.la_b_ratio(w,q['w_b'],obs['e_scale_observed']))
flow('L-A(b) control',arms,arm='R7')
obs['n_viol_b'] = 0
flow('L-A(b) changed one counter',arms,arm='R7')

def before(arms):
    with tempfile.TemporaryDirectory() as td, patch.object(d,'env_record', lambda:dict(B)):
        t._v2_write(d,Path(td),t._v24_as_lists(arms))
        inputs = d.load_out(Path(td))
        arm = d.spec_by_tag()['R1']['arm_id']
        r = d.resolve_suite(inputs)['per_arm'][arm]
        rc = d.rerun_allowed(inputs,arm)
        print('pre', r['class'],r.get('next_action'), (r.get('tech_reasons') or [])[:2],
              'rerun in B',rc['allowed'], rc.get('reason'))
for mode in ('same','different','closed'):
    arms = first(B)
    if mode == 'closed':
        seq = [t._v2_nan_load(d,'R1',1),t._v24_fail(d,'R1',2,env=B)]
    else:
        seq = [t._v2_att(d,'R1',1,env=A if mode=='different' else B)]
        seq[0]['receipt']['physics_result'] = True
    for a in seq:
        t._make_old_pin(d,a['receipt'],a['run_record'])
    arms['R1'] = seq
    before(arms)
    flow(mode,arms,{'R1':t._v2_att(d,'R1',len(seq)+1,env=B)})
for mode in ('same-pin PASS','same-pin FAIL'):
    arms = first(B)
    arms['R1'] = t._v2_nan_load(d,'R1',1)
    fn = t._v24_fail if mode.endswith('FAIL') else t._v2_att
    flow(mode,arms,{'R1':fn(d,'R1',2,env=B)})

only = {'R1':t._v2_att(d,'R1',1,env=A)}
old = only['R1']
old['receipt']['physics_result'] = True
t._make_old_pin(d,old['receipt'],old['run_record'])
before(only)
late = first(B)
late['R1'] = t._v2_att(d,'R1',2,env=B)
flow('one older, other eight arrive later',only,late)
