"""Independent arithmetic only, no stepping."""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'scripts'))
import coating_mpm_stage3b as b
c=36
r=.03
pts={(i,j) for i in range(-c,c) for j in range(-c,c) if (2*i+1)**2+(2*j+1)**2 < 4*c*c}
edge=[(i,j) for i,j in pts if not {(i-1,j),(i+1,j),(i,j-1),(i,j+1)}.issubset(pts)]
m=math.pi*r*r/len(pts)
ar=math.tau*r/len(edge)
obs=[]
v=b.cm.V_B
for s in b.build_stage3b0_specs()+b.build_stage3b1_specs(include_cond_w1e4=True):
    dt=s["dt_nominal"]
    sc=s["sigma_c"]
    w=s["w_ad"]
    t=math.tau*math.sqrt(m*.4*w/(ar*sc**2)) if w else None
    n=max(1,math.ceil(20*dt/t)) if w else 1
    q=dt/n
    steps=sum(math.ceil(a/q) for a in [.055/v,1.,.075/v,2.])
    assert n==s['n_sub'] and steps==s['planned_steps']
    if w: assert math.isclose(t/q,s["T_coh_over_dt_eff"],rel_tol=1.e-13)
    obs.append(dict(arm_id=s['arm_id'],n=n,steps=steps,periods_in_steps=t/q if t else None))
print(json.dumps(dict(points=len(pts),edge=len(edge),obs=obs),sort_keys=True,indent=2))