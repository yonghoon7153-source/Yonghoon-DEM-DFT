"""Independent boundary checks. Synthetic records, no time integration or r3 tool."""
from collections import Counter
from unittest.mock import patch
import json
import math
import sys

sys.path.insert(0, 'scripts')
import coating_mpm_stage3a as a
import coating_mpm_stage3b0_c0_diag as c
import coating_mpm_stage3b as b
import coating_mpm_stage3b_r2 as r
from test_coating_mpm_stage3b_r2 import _make_valid_r2_receipt as fixture

spec = r.build_stage3b0_r2_specs()[0]
assert (spec['seed'], spec['cells'], spec['dt_eff']) == (202, 36, a.dt_cfl(36)/2)
phases = r.build_stage3b_r2_phases(spec['dt_eff'])
labels = [name for name, n, *_ in phases for _ in range(n)]
n = len(labels)
dur = [(name, size, dt) for name, size, dt, *_ in phases]
bounds = []
offset = 0
for name, size, dt in dur:
    bounds.append((offset+1, offset+size))
    offset += size
assert n == 105319

def check(x):
    return r._verify_arm_spec_and_ledger_r2(x, spec, require_tcoh_20=False)

print('Q1 synthetic final clocks. Validator = frozen r2.')
for end in (105318, 105319, 91964, 61641):
    rec = fixture(spec)
    rec.update(status='COMPLETE_ALL_EXITED', n_separated=0, n_domain_exit=7,
               per_disk_categories=['DOMAIN_EXIT']*7, per_disk_separation=[])
    cutoff = Counter(labels[:end])
    for name, _, _ in dur:
        rec['blade_projection_diag'][name]['steps'] = cutoff[name]
    release = rec['blade_projection_diag']['RELEASE']
    release['n_jbn_positive'] = min(release['n_jbn_positive'], cutoff['RELEASE'])
    elapsed = sum(max(0, min(end, hi)-lo+1)*dt for (lo, hi), (_, _, dt) in zip(bounds, dur))
    for disk in range(7):
        common = dict(disk_id=disk, exit_step=end, exit_phase=labels[end-1])
        rec['exited_disks'][str(disk)] = dict(**common, exit_time=elapsed, com_v=[0., .001],
             ke_trans_d=1e-8, ke_affine_d=0., ke_apic_d=1e-8, u_el_d=0., e_coh_d=0., delta_e_exit_d=1e-8)
        rec['per_disk_separation'].append(dict(**common, outcome_category='DOMAIN_EXIT'))
    rec['ledger_summary']['cum_E_exit'] = 7e-8
    before = check(rec)
    rec['blade_projection_diag']['HOLD_FREE']['steps'] += 1
    after = check(rec)
    print('exit', end, 'clock', n, 'steps', [cutoff[nm] for nm, *_ in dur],
          'errors', before['errors'], 'inflate by 1', after['errors'])
    assert before['pass'] and not after['pass']

for case, clock, last, actual in [('pre500',499,[],499), ('post500',500,[],500),
      ('preDWELL',54962,[],54962), ('endDWELL',61640,[],61640),
      ('preRELEASE',61640,[],61640), ('six exit then timeout',91970,[91964]*6,91970),
      ('all exit then timeout',91970,[91958+i for i in range(7)],91964)]:
    t = max(last) if len(last)==7 else clock
    formula = [max(0,min(hi,t)-lo+1) for lo,hi in bounds]
    actual_hist = Counter(labels[:actual])
    assert formula == [actual_hist[name] for name, *_ in dur] and sum(formula)==actual
    print(case, 'clock',clock,'calls',t,formula)
print('Q2-4 static-rule witnesses only, no r3 evaluation')
for why in ('TIME_LIMIT','DOMAIN_EXIT_PINCH'):
    q=fixture(spec)
    q.update(status=why,steps_done=99,sim_time=99*dur[0][2],tail_window_steps=0,
             pinch_dwell_completed=False,n_unobserved=7,n_separated=0)
    print(why,'completion checks excluded', [e for e in check(q)['errors']
          if e.startswith(('steps_done','sim_time','tail_window_steps','pinch_dwell_not'))])
for field in ['P_bar_W','P_dwell','sum_pos_blade']:
    raw = [math.nan, math.nan, math.inf, -math.inf, None]
    visible = [json.dumps(b._sanitize_json({field:v}),allow_nan=False) for v in raw]
    keys = [('NONFINITE', field, 'PINCH', 500, v.hex()) for v in raw[:-1]]
    assert len(set(visible)) == 1 and keys[0]==keys[1] and len(set(keys))==3
    print(field,'returned',visible[0], 'kinds before conversion',[key[-1] for key in keys])
print('missing vs empty', b._sanitize_json({}), b._sanitize_json({'q':None}))
print('intermediate min lost before sanitizer',min(0.,math.nan))
print('derived KE comparison with NaN', abs(math.fsum([math.nan,0.])-0.) <= 1e-12)
print('exception resource covered by except Exception',issubclass(MemoryError,Exception))
# Observer-only stub. No call to any projection, run driver or numerical step.
for problem in (MemoryError,ArithmeticError):
    obs = c.DiagObserver(phases,a.SIGMA_Y)
    with patch.object(c.cm,'grid_ke',side_effect=problem):
        identity = obs.wrap(lambda *args: (0.,0.))
        assert identity(None,[1.],None,0.,*phases[0][-2:],phases[0][2],600)==(0.,0.)
    print('C0 observer synthetic',problem.__name__,'errors',obs.internal_errors,'returned normally')
    assert obs.internal_errors==1
print('same-pin options: R1 and R9 starts before environment change', [2,1],
      'if all repeated',[2+1,1+1], 'max allowed',2)

print('Q5 same-phase swaps. Tuple = (whole,local,Jn,Jt,Kbefore,Kafter,W,w,nodes)')
u, k = 2.**-74, 2.**-22
vx, vy = phases[0][-2:]
j = -u/vy
W = a.blade_work_step(j,0.,vx,vy)
assert W == u and math.ulp(k)==u
def row(i,m):
    return (i,i,j,0.,k,k+(m+1)*u,W,m*u,9)
base = [row(1,1),row(2,2),row(3,4)]
only_w = [base[0][:7]+(2*u,9), base[1][:7]+(u,9), base[2]]
swap_lines = [base[1], base[0], base[2]]
paired = [row(1,2),row(2,1),row(3,4)]
def stats(rows):
    agg = 0.
    for x in rows:
        agg += x[7]
    top = max(rows,key=lambda z:z[7])
    return (len(rows),agg.hex(),(top[7].hex(),top[1]),
            sum(x[7]>1e-12*max(abs(x[6]),7*a.U_REF) for x in rows))
def checks(rows):
    numeric = all(a.blade_work_step(x[2],x[3],vx,vy).hex()==x[6].hex()
               and ((x[5]-x[4])-x[6]).hex()==x[7].hex() for x in rows)
    order = all(1<=x[0]==x[1]<=54962 for x in rows) and all(x[0]<y[0] for x,y in zip(rows,rows[1:]))
    return numeric,order,stats(rows)==stats(base)
print('unit',u.hex(),'Jn',j.hex(),'W',W.hex(),'count/sum/(max,step)/violations',stats(base))
for name, x in [('control',base),('w only',only_w),('whole rows',swap_lines),('Kafter+w',paired)]:
    print(name, [v[7]/u for v in x], 'identity/order/aggregate',checks(x))
assert not all(checks(only_w)) and not all(checks(swap_lines))
assert paired != base and all(checks(paired)) and stats(paired)[-1]==0
assert [x[:5] for x in paired]==[x[:5] for x in base]

def observed(rows):
    obs = c.DiagObserver(phases,a.SIGMA_Y)
    for line in rows:
        obs._on_step(line[2:4],line[4],line[5],[1.]*9,vx,vy,phases[0][2])
    return vars(obs)
assert observed(base)==observed(paired)
print('C0 synthetic positive records: all observer attributes equal')
for val,raw in [(0.,0.), (0.,math.nextafter(0.,1.)), (1.,1.+5e-13), (1.,1.+2e-12)]:
    q=fixture(spec)
    q.update(min_am_jn_node=val,min_am_jn_node_raw=raw)
    print('min vs raw',val,raw,check(q)['errors'])
for x in [(1.01,1.,1.),(1.03,1.,1.),(1.10332,1.03332,1.),(1.0803253,1.03,1.)]:
    g=r._eval_gc1_scale_invariant(*x)
    print('GC',x,'R',g['R'],'ord',g['ord_ok'],'sat',g['sat_ok'],'ga',g['ga_ok'],
          'd2rel',g['d2_rel'],'S10 widths exact/printed',g['d2_rel']<=.05/1.5,g['d2_rel']<=.0333)
print('S9 pair 1 vs 1.052',.052/1.,.052/1.052,'zero',r._rel_pair_strict(1.,0.)['reason'])
