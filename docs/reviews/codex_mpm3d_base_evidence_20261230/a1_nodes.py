"""Independent impulse solutions, per node. DEVELOPMENT_DATA_ONLY, physics_result false."""
from pathlib import Path
import sys
import math
import itertools
import numpy as np
sys.path.insert(0, str(Path.cwd() / "scripts"))
import suyoung_3d_engine_v2 as e
e.start("cpu", threads=1)
se = e.material_se(sigma_y_gpa=0.426)
cp = e.wave_speeds(se)[0]
u = cp*0.005

# Approach velocity u at both ends.  A separating, inactive long pair has 4u slack.
def chain(r, mu=.5, tangent=0.):
    return dict(m=[1., r, 1.], v=u*np.array([[tangent,0,1],[0,0,0],[-tangent,0,-1]]),
                n=[[0,0,1]]*3, mu=[mu]*3, allow=[0, 4*u, 0])
def on_wall(r):
    return dict(m=[1., r], v=np.zeros((2,3)), n=[[0,0,1]], mu=[.5], allow=[0], lid=(1.,[4*u,0]))
def residual(q,ans):
    err = comp = excess = slip = 0.
    for k,(a,b) in enumerate(itertools.combinations(range(len(q['m'])),2)):
        n = np.array(q['n'][k])
        rel = ans['v'][a] - ans['v'][b]
        gap_rate = q['allow'][k] - n@rel
        lam, tau = ans['lam'][k], ans['tau'][k]
        err = max(err,-gap_rate/u,-lam/u)
        comp = max(comp,abs(lam*gap_rate)/(u*u))
        excess = max(excess,(np.linalg.norm(tau)-lam*q['mu'][k])/u)
        t = rel-(n@rel)*n
        if np.linalg.norm(t)>1e-5*u:
            slip=max(slip, np.linalg.norm(tau-lam*q['mu'][k]*t/np.linalg.norm(t))/u)
    if 'lid' in q:
        for j, w, v in zip(ans['lid'], q['lid'][1], ans['v']):
            err=max(err,(v[2]+u-w)/u,-j/u)
            comp=max(comp,abs(j*(v[2]+u-w))/(u*u))
    return np.array([err,comp,excess,slip])

cases=[]
for r in (1.,.1,.02,.01,.005,.001):
    for wall in (False,True):
        cases.append(('lid' if wall else 'chain',r,on_wall(r) if wall else chain(r)))
cases.extend([('stick',1.,chain(1.,tangent=.25)), ('slide',1.,chain(1.,tangent=1.))])
print('u=%.12g; expected lam01/u=1, lid/u=1+r or 0; signed tau01_x/u=0, stick .25, slide .5'%u)
print('cap case r sweeps solved lambda01/u lid/u tau01_x/u normal_violation/u comp/u^2 cone_excess/u slip_error/u')
for cap in (200,20000):
    ns=e.NodeSystem(32,96,96,max_sweeps=cap)
    ns.put([q for _,_,q in cases])
    ns.solve(-u)
    out=ns.get()
    print('flagged',ns.totals()['unsolved'])
    for (case,r,q),a in zip(cases,out):
        vals=[a['lam'][0]/u,a['lid'].sum()/u,a['tau'][0,0]/u,*residual(q,a)]
        print(cap,case,r,a['sweeps'],int(a['solved']),*('%.10g'%x for x in vals))
        assert vals[5]<1e-8
        if cap==20000 or r>=.1:
            assert a['solved'] and abs(vals[0]-1.)<2e-6 and max(vals[3:])<3e-6
            assert abs(vals[2]-{'stick':.25,'slide':.5}.get(case,0.))<2e-6
        if cap==200 and r==.001:
            assert not a['solved'] and vals[0]<.5 and vals[3]>.5
# A 3-body check on rotated, equal-mass, force-balanced directions, including ordering.
n=np.array([.6,0,.8])
ps=list(itertools.permutations(range(3)))
records=[]
for order in ps:
    ids=list(order)
    pairs=list(itertools.combinations(ids,2))
    records.append(dict(m=[1.]*3,v=np.outer([1-i for i in ids],n)*u,
                        n=[n*np.sign(j-i) for i,j in pairs],mu=[.5]*3,
                        allow=[4*u if abs(j-i)==2 else 0 for i,j in pairs]))
ns.put(records)
ns.solve(0.)
print('rotated, six orders max |v|/u %.10g'%max(np.max(np.abs(a['v']))/u for a in ns.get()))
