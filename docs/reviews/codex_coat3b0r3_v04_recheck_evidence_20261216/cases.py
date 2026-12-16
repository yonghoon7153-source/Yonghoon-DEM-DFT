"""COAT3B0R3 v0.4. Pure expressions, frozen functions and fabricated records.
No integration. Expected dispositions are readings of the draft, not r3 output.
"""
import ast
import itertools
import math
from pathlib import Path
import sys
from unittest.mock import patch, Mock

sys.path.insert(0, 'scripts')
import numpy as np
import coating_mpm_stage3a as a
import coating_mpm_stage3b as b
import coating_mpm_stage3b_r2 as r
import coating_mpm_stage3b0_c0_diag as c

print('Python',sys.version.split()[0],'NumPy',np.__version__)
print('Q1. Actual frozen expressions, no engine')
src=Path(r.__file__).read_text(encoding='utf8')
tree=ast.parse(src)
def expr(line):
    choices=[n.value for n in ast.walk(tree)
             if isinstance(n,ast.Assign) and n.lineno==line]
    if not choices:
        choices=[v for n in ast.walk(tree) if isinstance(n,ast.Dict)
                 for v in n.values if v.lineno==line]
    one,=choices
    return compile(ast.Expression(one),'r2_expr','eval')
for ln,field,is_array in [(593,'u_el_release_start_per_disk',True),
                           (594,'L_c_theta_total',False),
                           (611,'L_c_jn_per_disk',True),
                           (612,'L_c_jn_total',False)]:
    result=[]
    for v in (1.,math.nan,math.inf,-math.inf):
        values=b._sanitize_json({field: ([v]*7 if is_array else v)})
        try:
            y=eval(expr(ln),{'res':values})
            assert v==1. and y==values[field]
            result.append('ok')
        except TypeError:
            assert not math.isfinite(v)
            result.append('TypeError')
    print(ln,field,'finite/nan/inf/-inf',*result)

def last_error(fn,*args):
    try:
        fn(*args)
    except ValueError as ex:
        t=ex.__traceback__
        while t.tb_next:
            t=t.tb_next
        return (t.tb_lineno,str(ex))
    raise AssertionError('ValueError absent')
for x,y in [(0.52,math.nan),(math.nan,0.01),(0.52,-0.01),(0.521,0.01)]:
    obs=last_error(r.compute_lc_jn_corrected_lattice,np.array([[x,.22],[.54,.22]]),
                   np.array([.01,y]),50)
    print('DWELL x, J',x,y,obs)
    assert (obs[0]==215)==(not math.isfinite(x+y))
for z in (math.nan,-1.):
    obs=last_error(r.compute_pinched_subset_and_lambdas,[0]*7,[0.]*7,[0.]*7,[z]+[0.]*6,0.,0.)
    print('RELEASE KE',z,obs)
    assert obs[0]==347
for x,y,expected in [(1.,1.,True),(1.,2.,False),(math.nan,1.,False),(math.inf,1.,False),
                     (1.,math.inf,True),(1.,-math.inf,True),(math.inf,math.inf,False)]:
    flag=eval(expr(517),dict(ke_sum=x,kp_cur_l=y))
    print(517,x,y,flag,'sanitized kp',b._sanitize_json(y))
    assert flag is expected

print('Q2. Eligibility by arithmetic only. All other prerequisites assumed true.')
hist=list(itertools.product(range(3),repeat=9))
allowed=[row for row in hist if 2 not in row]
assert len(allowed)==2**9 and all(max(row)+1<=2 for row in allowed)
print('attempt vectors',len(hist),'admit',len(allowed),'deny',len(hist)-len(allowed))
sample=(2,1,1,1,1,1,1,1,1)
print('would reach',max(sample)+1,'eligible',sample in allowed)
key=('NONFINITE','KE','RELEASE',1,'nan')
print('same error, different environments',('E0',key)==('E1',key))
print('same inputs, different error markers',key==key[:-1]+('+inf',))
spec=r.build_stage3b0_r2_specs()[0]
phases=r.build_stage3b_r2_phases(spec['dt_eff'])
args=(None,[1.],None,0.,*phases[0][-2:],phases[0][2],600)
for err in (MemoryError, ArithmeticError):
    obs=c.DiagObserver(phases,a.SIGMA_Y)
    with patch.object(c.cm,'grid_ke',side_effect=err):
        projection=Mock(return_value=(0.,0.))
        obs.wrap(projection)(*args)
        print('additional',err.__name__,'C0 internal errors',obs.internal_errors)
        assert projection.call_count==1 and obs.internal_errors==1
    obs=c.DiagObserver(phases,a.SIGMA_Y)
    with patch.object(c.cm,'grid_ke',return_value=0.):
        try:
            obs.wrap(Mock(side_effect=err))(*args)
        except err:
            print('projection',err.__name__,'propagated, internal errors',obs.internal_errors)
            assert obs.internal_errors==0
        else:
            raise AssertionError('projection exception swallowed')
    with patch.object(r,'_verify_locked_upstream_hashes',side_effect=err), \
         patch.object(b,'_run_multifield_7disk_core',side_effect=AssertionError('blocked')) as blocked:
        try:
            r.run_stage3b_r2_cluster_arm(None,spec)
        except RuntimeError as e:
            print('lock wrapper',str(e),'cause',e.__cause__,'context',e.__context__)
            assert err.__name__ in str(e) and e.__cause__ is e.__context__ is None
        else:
            raise AssertionError('lock error lost')
        blocked.assert_not_called()
print('Q3. Same-phase swaps, frozen C0 observer')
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

# All permutations, including a second triple that crosses one rounding boundary.
# These are synthetic positive increments, not simulated velocities.
for xs in [(u,2*u,4*u),(2.**-56,2.**-109,2.**-109)]:
    orders=set(itertools.permutations(xs))
    totals=set()
    counts=set()
    for seq in orders:
        total=0.
        for val in seq:
            total+=val
        totals.add(total.hex())
        counts.add(sum(val>1e-12*max(abs(W),7*a.U_REF) for val in seq))
    print('permutations',len(orders),'sequential totals',sorted(totals),'violations',sorted(counts))
    assert counts=={0}
assert len(totals)==2

# Order-sensitive 1-ULP witness with a fixed maximum and position.
# Fabricated stationary rows: W_b=0, K_before=0, K_after=w. e_ref floor
# assumed active with positive max_w_b below that floor, other sums zero.
lim=(7*a.U_REF)*1e-12
x=lim*24/100
epsilon=math.ulp(x)*9/16
z=lim-x
def snap(seq):
    ob=c.DiagObserver([('DWELL',5,.1,0.,0.)],a.SIGMA_Y)
    assert a.blade_work_step(0.,0.,0.,0.)==0.
    for val in seq:
        ob._on_step((0.,0.),0.,val,[1.],0.,0.,.1)
    st=ob.per_phase['DWELL']
    assert ob.sum_pos_blade==st['sum_w_blade_positive']
    return (ob.sum_pos_blade,st['max_at_phase_step'],sum(v>lim for v in seq))
a0=snap((epsilon,epsilon,x,z))
a1=snap((x,epsilon,epsilon,z))
assert a0[1:]==a1[1:]==(4,0)
assert a0[0]==lim and a1[0]==math.nextafter(lim,math.inf)
print('limit',lim.hex(),'original',a0[0].hex(),'permuted',a1[0].hex(),
      'same max step',a0[1],'violations',a0[2],'unchanged phase ledger matches',a1[0]==a0[0])

print('Q4. Scale and sign controls')
for raw in [(1.01,1.,1.),(1.03,1.,1.),(1.10332,1.03332,1.)]:
    tests=set()
    for e in (-900,0,900):
        out=r._eval_gc1_scale_invariant(*(math.ldexp(v,e) for v in raw))
        s10=abs(out['d2'])<=(0.05/1.5)*abs(out['x'][2])
        approx=abs(out['d2'])<=.0333*abs(out['x'][2])
        tests.add((out['R'],out['ord_ok'],out['sat_ok'],out['ga_ok'],s10,approx))
    assert len(tests)==1
    y=tests.pop()
    print(raw,'R ord sat ga exact printed',*y)
    if raw[1]==1.:
        assert y[:4]==(None,False,raw[0]==1.01,True)
    else:
        assert y[1] and y[-2:]==(True,False)
for denom in (0.,-0.,1.,5e-324):
    result=r._rel_pair_strict(.4901,denom)
    assert not result['pass']
    print('S9',denom,result.get('reason'),result['rel_diff'])
    if not denom:
        assert result['reason']=='ZERO_DENOMINATOR'
# Evaluate only the source guard on fabricated coordinates.
node,=[n for n in ast.walk(ast.parse(Path(b.__file__).read_text(encoding='utf8')))
       if isinstance(n,ast.If) and n.lineno==1399]
guard=compile(ast.Module([node],type_ignores=[]),'guard','exec')
for pos in (1.5,math.nan):
    try:
        exec(guard,dict(x=np.array([[pos,.5]]),np=np,steps_done=1,arm_id='X'))
    except ArithmeticError:
        assert math.isnan(pos)
        print('L1399 nonfinite: ArithmeticError before exit check')
    else:
        assert pos==1.5
        print('L1399 finite outlier: guard passes')

print('Q5. Is the load itself nonfinite?')
window=b.s2c._exact_pinch_window_stats
for ps in [[.1,math.nan,.2],[.1]*4+[math.nan],[.1,math.nan,.2,.2,.2]]:
    o=window([.1]*len(ps),ps,.15)
    print('p',ps,'best',o['max_p_blade_window_mean_over_sy'],'tail',o['p_blade_pinch_tail_mean_over_sy'])
def pin_obs(bad_ke=False,bad_j=False):
    dt=b.W_C309/2
    ob=c.DiagObserver([('PINCH',5,dt,0.,-1.)],a.SIGMA_Y)
    for i in range(5):
        jn=math.nan if (bad_j and i==1) else .1*dt*ob.norm
        ke=math.nan if (bad_ke and i==1) else 0.
        ob._on_step((jn,0.),0.,ke,[1.],0.,-1.,dt)
    return ob
clean=pin_obs()
bad=pin_obs(True)
other=pin_obs(False,True)
assert math.isnan(bad.sum_pos_blade) and clean.pinch_ps==bad.pinch_ps
assert clean.per_phase['PINCH']['calls']==other.per_phase['PINCH']['calls']==5
assert other.per_phase['PINCH']['n_jbn_positive']==4
print('nan J: calls,positive',other.calls,other.per_phase['PINCH']['n_jbn_positive'])
ref=clean.report({})['pinch_window']
assert ref==bad.report({})['pinch_window']
print('nan Kafter only: sum',bad.sum_pos_blade,'normal loads unchanged',
      clean.pinch_ps==bad.pinch_ps,'W/2,W,2W',*[ref[k]['max_mean'] for k in ('W_half','W','W_double')])
val=ref['W']['max_mean']
for saved in (val,math.nextafter(val,math.inf)):
    equal=bad.report({'P_bar_W':saved})['consistency']['P_bar_W_bit_equal']
    print('saved',saved.hex(),'bit_equal',equal)
    assert equal==(saved==val)
original=b._sanitize_json
depth=0
visits=[]
def trace(x):
    global depth
    visits.append((depth,'NaN' in str(x).replace('nan','NaN')))
    depth+=1
    try:
        return original(x)
    finally:
        depth-=1
with patch.object(b,'_sanitize_json',trace):
    assert b._sanitize_json({'a':[math.nan]})=={'a':[None]}
print('subtrees containing NaN',visits)
assert sum(hit for _,hit in visits)==3 and sum(hit and d==0 for d,hit in visits)==1
floor=.5/1.15
assert math.ulp(floor)>1e-30
sample=r._eval_gc1_scale_invariant(1.01,1.,1.)
forced=dict(sample,ord_ok=True,R=None)
print('min spacing for near-zero d2 and order guard',math.ulp(floor),
      'synthetic dict only',forced['ord_ok'],forced['R'])
print('ALL ASSERTIONS PASSED; simulation steps = 0')
