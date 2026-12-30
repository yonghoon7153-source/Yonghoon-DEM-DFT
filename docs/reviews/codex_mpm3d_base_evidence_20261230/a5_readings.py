"""Only 22 files in stage 3 /readings. No imported engine, scheduler or judge.
DEVELOPMENT_DATA_ONLY, physics_result false. Fractions below use percentage points.
"""
from decimal import Decimal as D, getcontext
from pathlib import Path
from collections import defaultdict
import json, hashlib
getcontext().prec=48
folder=Path("docs/data/suyoung_3d_stage3_20261229/returned/out/readings/")
R={}
profiles={}
err=[]
grid=defaultdict(list)
hashes=set()
for path in sorted(folder.glob("*.json")):
    a=json.loads(path.read_bytes(),parse_float=D)
    k=a['run']; t=a['spec']; p=a['profile']; m=a['still']
    assert path.stem==k==t['run'] and k not in R
    assert not a['physics_result'] and a['transfer']=='double' and a['fast_math'] is False
    hashes.add(a['engine_sha256'])
    assert m['met'] and all(297<=m[f]<=303 for f in ('floor_mpa','lid_mpa'))
    assert abs(m['floor_mpa']-m['lid_mpa'])<=3 and m['porosity_change_pct']<=D('.1')
    assert m['to_step']-m['from_step']==10000 and m['to_step']==a['steps_hold']
    z=p['edges_um']; v=p['solid_um3']; h=a['height_um']; w=p['side_um']; cut=p['cut_um']
    assert len(z)==len(v)+1 and cut==2 and all(y>x for x,y in zip(z,z[1:]))
    i=min(range(len(z)),key=lambda j:abs(z[j]-cut))
    j=min(range(len(z)),key=lambda j:abs(z[j]-h+cut))
    assert max(abs(z[i]-cut),abs(z[j]-h+cut),abs(z[-1]-h))<D('1e-7')
    inside=100*(1-sum(v[i:j])/w**2/(h-2*cut))
    whole=100*(1-(sum(v)+p['below_floor_um3']+p['above_lid_um3'])/w**2/h)
    err.append(max(abs(a['inner_pct']-inside),abs(a['whole_pct']-whole)))
    R[k]=a
    profiles[k]=inside
    print(k,'y',t['sy'],'mu',t['mu'],'inner %.10f whole %.10f solid %.10f'%(inside,whole,a['solid_fraction']))
    if k.startswith('mu'): grid[t['mu'],t['sy']].append(k)
print('files',len(R),'max print residual pp %.10g'%max(err),'engine',sorted(hashes))
assert len(R)==22 and len(hashes)==1 and max(err)<D('1e-6')
def mean(a):return sum(a)/len(a)
def bracket(mu,target,field="inner_pct",one=False):
    vals=[]
    for (m,y),keys in sorted(grid.items()):
        if m!=mu: continue
        assert len(keys)==(3 if mu else 1)
        z=[profiles[k] if field=='profile' else R[k][field] for k in keys if not one or k.endswith('p1')]
        vals.append((D(y),mean(z)))
    for (a,x),(b,y) in zip(vals,vals[1:]):
        assert y>=x-D('.5')
        if x<=target<=y:
            fitted=(a.ln()+(b.ln()-a.ln())*(target-x)/(y-x)).exp()
            print('fit',mu,target,field,'p1_only',one,'bracket',a,b,'phi %.10f %.10f Y %.12f rounded %s'%(x,y,fitted,f'{fitted:.3g}'))
            return fitted
    raise AssertionError
Y=bracket(D('.5'),D('11.5'))
assert f'{Y:.3g}'=='0.426'
assert abs(Y-bracket(D('.5'),D('11.5'),'profile'))<D('1e-7')
trial=[R['confirm_p%d'%i]['inner_pct'] for i in (1,2,3)]
assert 9<=min(trial)<=max(trial)<=14 and D('10.5')<=mean(trial)<=D('12.5')
assert all(R['confirm_p%d'%i]['spec']['sy']==D(f'{Y:.3g}') for i in (1,2,3))
print('confirm mean %.10f min %.10f max %.10f'%(mean(trial),min(trial),max(trial)))
anchor=min([y for m,y in grid if m],key=lambda y:abs(y.ln()-Y.ln()))
assert anchor==D('.40')
for s,t,lim in [('q_cells16','q_cells12',1),('q_side20','q_side10',1),('q_height20','q_side10',1),
                ('q_slow','mu05_y40_p1',D('.5')),('q_hold2','mu05_y40_p1',D('.5'))]:
    assert all(R[k]['spec']['sy']==anchor for k in (s,t))
    delta=R[s]['inner_pct']-R[t]['inner_pct']
    print(s,'minus',t,'delta %.12f limit %.3f margin %.12f'%(delta,lim,lim-abs(delta)))
    assert abs(delta)<=lim
assert R['q_hold2']['steps_hold']==2*R['mu05_y40_p1']['steps_hold']
for m in (10,13):bracket(D('.5'),D(m))
bracket(D('.5'),D('11.5'),'whole_pct')
x=bracket(D('.5'),D('11.5'),one=True)
y=bracket(D(0),D('11.5'),one=True)
print('same seed mu=0 minus mu=.5, GPa %.10f, relative %.7f%%'%(y-x,100*(y/x-1)))
print('grid 8 minus 12, side10, pp %.10f'%(R['q_side10']['inner_pct']-R['mu05_y40_p1']['inner_pct']))
