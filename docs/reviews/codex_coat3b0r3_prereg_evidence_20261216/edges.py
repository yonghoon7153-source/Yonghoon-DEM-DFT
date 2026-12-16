"""Synthetic records and scalar witnesses only. No MPM step or r3 implementation."""
import sys, math, json
import numpy as np
sys.path.insert(0,'scripts')
import coating_mpm_stage3a as a
import coating_mpm_stage3b as b
import coating_mpm_stage3b_r2 as r
from test_coating_mpm_stage3b_r2 import _make_valid_r2_receipt as fixture

# Q2. One legal synthetic completion under the frozen r2 field contract.
sp=r.build_stage3b0_r2_specs()[0]
assert sp['seed']==202 and sp['cells']==36 and sp['dt_eff']==a.dt_cfl(36)/2
ph=r.build_stage3b_r2_phases(sp['dt_eff'])
n=sp['planned_steps']
validate=lambda x:r._verify_arm_spec_and_ledger_r2(x,sp,require_tcoh_20=False)
assert validate(fixture(sp))['pass']
for pad in [0,1,ph[-1][1]]:
    rec=fixture(sp)
    end=n-pad
    phase='HOLD_FREE' if pad<ph[-1][1] else 'RELEASE'
    rec.update(status='COMPLETE_ALL_EXITED',n_separated=0,n_domain_exit=7,
               per_disk_categories=['DOMAIN_EXIT']*7,per_disk_separation=[])
    rec['blade_projection_diag']['HOLD_FREE']['steps']-=pad
    for i in range(7):
        common=dict(disk_id=i, exit_step=end, exit_phase=phase)
        rec['exited_disks'][str(i)]=dict(**common,exit_time=r.T_TOTAL_STAGE3B_R2-pad*ph[-1][2],
            com_v=[0.,.001],ke_trans_d=1e-8,ke_affine_d=0.,ke_apic_d=1e-8,u_el_d=0.,e_coh_d=0.,delta_e_exit_d=1e-8)
        rec['per_disk_separation'].append(dict(**common,outcome_category='DOMAIN_EXIT'))
    rec['ledger_summary']['cum_E_exit']=7e-8
    calls=sum(rec['blade_projection_diag'][p[0]]['steps'] for p in ph)
    res=validate(rec)
    print('exit',end,'frozen contract',res['pass'],res.get('errors'),'counts',0,0,7,
          'actual calls',calls,'clock',n,'draft L259 equality',calls==n)
    assert res['pass'] and calls==end
    if pad==1:
        rec['blade_projection_diag']['HOLD_FREE']['steps']+=1
        print('claim full calls',validate(rec)['errors'])
        assert not validate(rec)['pass']

# Isolate fields triggered by a legitimate stop; this is NOT a run.
for cause in ['TIME_LIMIT','DOMAIN_EXIT_PINCH']:
    x=fixture(sp)
    x.update(status=cause,steps_done=99,sim_time=99*ph[0][2],tail_window_steps=0,
             pinch_dwell_completed=False,n_separated=0,n_unobserved=7,per_disk_categories=['UNOBSERVED']*7)
    print('stop-prefix',cause,'derived only',
          [e for e in validate(x)['errors'] if e.startswith(('steps_done','sim_time','tail_window_steps','pinch_dwell_not'))],
          'n_unobserved',x['n_unobserved'])
print('R9 99-step prefix vs plan', 99,sum(p[1] for p in r.build_stage3b_r2_phases(a.dt_cfl(48)/2)))
# Q2. Nonfinite records after the actual r2 sanitizer, not examples from production.
def packed(field,z):
    return json.dumps(b._sanitize_json({field:z}),allow_nan=False)
for key in ['P_bar_W','P_dwell','sum_pos_blade']:
    same=[packed(key,z) for z in (math.nan,math.nan)]
    different=[packed(key,z) for z in (math.nan,math.inf)]
    assert same==different and packed(key,-math.inf)==packed(key,None)==same[0]
    print(key,'NaN/NaN',same,'NaN/+inf',different,'distinguishable?',same!=different)
print('one blade NaN',max(math.nan,0.),math.nan>1e-12,'sum == recomputed sum?',math.nan==math.nan)
ls=fixture(sp)['ledger_summary']
for x in (False,0,None,'false',True):
    data=dict(ls,d_pl_sign_ok=x)
    if x is None: del data['d_pl_sign_ok']
    print('sign',repr(x),b._verify_finite_gl(data)['errors'])
for k,t in [('max_Pi',ls['max_w_b']*.01),('max_identity_rel_residual',1e-12),('cum_D_pl',-1e-10*ls['max_w_b']),
            ('cum_D_xfer',-1e-10*ls['max_w_b']),('cum_D_coh',-1e-12*ls['max_w_b']),
            ('cum_D_coh',1e-15),('cum_E_exit',0.)]:
    outside=math.nextafter(t,math.inf if t>0 else -math.inf)
    ok=b._verify_finite_gl(dict(ls,**{k:t}))['pass']
    err=b._verify_finite_gl(dict(ls,**{k:outside}))['errors']
    print('inclusive',k,t,ok,'next outside',err)
    assert ok and err
# Q1. L-A isolated arithmetic, zero blade work, testing only the stated inequalities.
u=1e-12*(7*a.U_REF)
m=1e-12*ls['max_w_b']
print('limits',m,u)
for label,blade,other in [('zero',[0.],0.),('split4',[.9*u]*4,0.),('net',[2*u-3*u],0.),
        ('off blade',[0.],2*u),('off over',[0.],2*m),('at b',[u],0.),('at a',[0.],m),
        ('boundary',[0.,math.nextafter(u,math.inf)],0.),('last',[0.,0.,1.1*u],0.)]:
    print(label,'a,b',other+sum(max(x,0.) for x in blade)<=m, max(blade)<=u)
for xs in [[2.**-74,2.**-73,2.**-72],[2.**-73,2.**-74,2.**-72]]:
    total=0.
    for x in xs: total+=x
    print('permuted',xs,'calls',len(xs),'sum',total.hex(),'max',max(xs).hex(),'argmax',xs.index(max(xs))+1)
print('order sensitivity',((1.+2**-53)+2**-53).hex(),(1.+(2**-53+2**-53)).hex())
for k in (0.,2.**-18):
    for sign in (-1,1):
        delta=u*(1+sign*1e-9)
        print('K0',k,'delta',delta,'measured', (k+delta)-k, 'exceeds b?',(k+delta)-k>u)
# Q3: equal scalar after changing just one velocity by one ulp.
gv=np.array([[1.,0.],[2.**-30,0.]])
alt=gv.copy();alt[1,0]=math.nextafter(gv[1,0],math.inf)
print('one ulp',gv[1,0].hex(),alt[1,0].hex(),'KE',*[a.grid_ke(np.ones(2),v) for v in (gv,alt)],'same bytes',gv.tobytes()==alt.tobytes())
# Q7. Two tolerance conventions in the text, one field only.
v=.5735647494682893;w=v+8e-13
print('geometry comparison',v,w,'strict relative',abs(v-w)<=1e-12*abs(v),'test07',abs(v-w)<=1e-12*max(1.,abs(v)))
g=r.build_stage3b_r2_cluster_geometry(404,18)
pts=np.array(g['se_centers']);rev=pts[::-1].copy()
print('ID reversal identical ordered centers?',np.array_equal(pts,rev),'same set?',sorted(map(tuple,pts))==sorted(map(tuple,rev)))

# Q4-Q5, Q11-Q12: small examples against the frozen functions and the proposed scalar window.
def ratio(h,p):
    x,y,z=h
    return (x**p-y**p)/(y**p-z**p) if p else math.log(x/y)/math.log(y/z)
def inv(h,R):
    lo,hi=-4.,8.
    for _ in range(60):
        mid=(lo+hi)/2.
        if ratio(h,mid)<R: lo=mid
        else: hi=mid
    return (lo+hi)/2.
for h in [(4,3,2),(6,4,3)]:
    print('R',h,[(p,ratio(h,p)) for p in [0,.5,1,3]],
          'inverse',[(z,inv(h,z)) for z in [.843,1.677,6.974749717625045]])
print('fixed d2 remaining error ratio',[(p,(1.5**p-1)/((4/3)**p-1)) for p in [.5,1.]])
def witness(label,x):
    g=r._eval_gc1_scale_invariant(*x)
    print(label,tuple(x),{k:g.get(k) for k in ['ga_ok','sat_ok','ord_ok','R','d1_rel','d2_rel','reason']},
          'f2' if 'ga_ok' in g else 'no fields',
          g.get('ga_ok') and (g['sat_ok'] or (g['ord_ok'] and g['R']>=1.677)))
witness('equal drops',[.50,.49,.48])
witness('diverges at h->0',[1+.04*h+.36/h for h in [6.,4.,3.]])
witness('honest slow',[1+.4*h**.25 for h in [6.,4.,3.]])
witness('sat oscillation',[100.,102.,100.])
witness('exact ga',[17.,19.,20.])
witness('beyond ga',[17.,math.nextafter(19.,0.),20.])
witness('exact first jump',[16.,19.,20.])
witness('beyond first jump',[math.nextafter(16.,0.),19.,20.])
witness('between floor and theoretical',[1.0803253,1.03,1.])
for f in [1.,2.**-200,2.**200]:
    witness('ldexp',[17*f,19*f,20*f])
for triple in [(1.,1.,1.),(1.01,1.,1.),(1.03,1.,1.),(0.,0.,0.),(1.,math.nan,1.)]:
    witness('degenerate',triple)
print('3A raw tiny d2 R',a.evaluate_gc_ladder_posthoc(17e-35,19e-35,20e-35)['R'])
for x,y in [(1.05,1.),(1.05+9e-13,1.),(1.05+1.1e-12,1.),(0.,0.),(-1.,-1.),(math.inf,1.)]:
    print('time pair',x,y,r._rel_pair_strict(x,y))
t=[.75,.5,.375]
x0=[1.1,1.04,1.]
rows=[[v+.08*(dt/mul)**2 for v,dt in zip(x0,t)] for mul in [1.,2.]]
for row in rows: witness('time-grid coupling',row)
print('time diffs, hypothetical 48q included',[r._rel_pair_strict(x,y) for x,y in zip(*rows)])
print('proxy gap',r._rel_pair_strict(1.,1.),r._rel_pair_strict(1.,.93))
print('time bias 10pct',r._rel_pair_strict(1.1,1+.1*math.sqrt(.5)))
print('S9 denominator test',.052/1.,.052/1.052)
print('S9 minimax lower bounds are in source.txt')
