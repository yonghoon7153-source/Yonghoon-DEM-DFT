"""Independent, synthetic records only. Run from the pinned repository root."""
import sys
from copy import deepcopy
import numpy as np
from scripts import test_coating_mpm_stage3b0_r3 as t
try:
    from numpy._core._exceptions import _ArrayMemoryError as ArrayOOM
except ImportError:
    from numpy.core._exceptions import _ArrayMemoryError as ArrayOOM

d = t._drv()
print(sys.version.split()[0], np.__version__, 'core loop', d._core_loop())
def run(name, atts):
    out = t._v25_r7(d, atts)
    c = out['att'][0]
    print(name, c['class'], (c.get('tech_reasons_tool') or [])[:2],
          'final', out['r7']['class'], out['verdict'], 'verify', out['verified'], out['verify_rc'])

run('clean', [t._v2_att(d, 'R7', 1)])
w = 4e-17
a = t._v2_att(d, 'R7', 1, core_mut=lambda c:t.set_ledger_positive(c, blade=w))
o = a['receipt']['observer']
q = o['positive_rows'][0]
e = o['e_scale_observed']
print('blade', w, 'W_b', q['w_b'], 'scale', e, 'limit', 1e-12 * max(e, abs(q['w_b'])),
      'violation', d.la_b_violation(w, q['w_b'], e), 'a', d.judge_la(a['receipt'])['a']['class'])
o.update(n_viol_b=1, viol_rows=[{k:q[k] for k in ('phase','phase_step','step','w_blade','w_b')}],
         ratio_max_b=d.la_b_ratio(w, q['w_b'], e))
run('count=1', [a])
o['n_viol_b'] = 0
run('count=0 only', [a])
o.update(viol_rows=[], ratio_max_b=0.)
run('all b indicators zero', [a])

def twice(label, ex, **kw):
    run(label, [t._v26_exc_att(d, deepcopy(ex), i, calls=t._R7_R5, **kw) for i in (1,2)])
twice('kernel control', t._v25_kx())
twice('missing calls', t._v25_kx(), drop=('real_projection_calls',))
twice('extra=0', t._v25_kx(), obs_extra={'extra_observation_calls':0})
twice('wrong phase counts', t._v25_kx(), obs_extra={'calls_by_phase':{'PINCH':t._R7_R5}})
twice('no core line', t._v25_kx(first_repo_line=1))
twice('empty list message', t._v25_kx(message=[]))
twice('normal memory', t._v25_kx(type='MemoryError'))
err = ArrayOOM((1,), np.dtype("float64"))
print(type(err).__name__, 'is MemoryError', isinstance(err, MemoryError))
twice('array memory', t._v25_kx(type=type(err).__name__, message=str(err)))

def at(field, kind):
    return t.nf_step(field,'PINCH',9,9,kind)
for k in ('K_before','K_after'):
    run(k+' positive infinity -> blade -inf',
        [t._v2_att(d,'R7',i,core_mut=lambda c:c['ledger_summary'].update(cum_D_c=float('inf')),
                   extra_records=[at(k,'+inf'),at('w_blade','-inf')]) for i in (1,2)])
def twin(i, drop):
    nan = float('nan')
    def obs_rec(k, kind):
        return t.nf(k,kind,site='observer',reason='NONFINITE_OBSERVER')
    b = t._v2_att(d,'R7',i,core_mut=lambda c:c.update(P_bar_W=nan),
                  obs_mut=lambda o:(o['loads_observed'].update(P_bar_W=nan),
                                    o.update(pinch_window={'W':{'max_mean':nan, 'full_coverage':True}})),
                  records=[t.nf('P_bar_W'),obs_rec('loads_observed.P_bar_W','nan'),
                           obs_rec('pinch_window.W.max_mean','+inf')])
    b['receipt']['nonfinite_dropped'] = drop
    return b
for n in (0,1):
    run('inconsistent twins, dropped='+str(n), [twin(i,n) for i in (1,2)])
