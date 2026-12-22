#!/usr/bin/env python3
"""A real tessellation (scripts/req04_area_ratio.py tessellate, periodic x y, two plates) as input: does good geometry pass, and are the numbers right?  argv: seed n_points"""
import math, random, sys, time
import numpy as np
sys.path.insert(0,"<SCRATCH>/wt_p71atk/scripts")
import req04_area_ratio as ar
import oracle, recalc
from atk import *
seed,N=int(sys.argv[1]),int(sys.argv[2]); rng=np.random.default_rng(seed); L=(N/ (0.62/(math.pi/6)))**(1/3)*1.0
pos=[]
while len(pos)<N:                                                # points not closer than 0.8 (periodic in x, y)
    p=rng.uniform((0,0,0.4),(L,L,L-0.4)); ok=True
    for q in pos:
        d=p-q; d[:2]-=L*np.round(d[:2]/L)
        if d@d<0.62**2: ok=False; break
    if ok: pos.append(p)
pos=np.array(pos); t0=time.time(); tes=ar.tessellate(pos,L,L,0.0,L)
faces=[]; g=random.Random(seed)
for m,((i,j),f) in enumerate(sorted(tes["faces"].items())):
    d=pos[j]-pos[i]; d[:2]-=L*np.round(d[:2]/L); s=float(np.linalg.norm(d)); n=d/s
    n=n/np.linalg.norm(n)
    faces.append(wb.RawFace(m+1,int(i)+1,int(j)+1,repr(float(f["area"])),repr(s),tuple(repr(float(x)) for x in n),("1.0","1.0",repr(round(float(pos[i][2]),6)))))
flags=[bool(x) for x in tes["boundary_cell"]]
areas=sorted(float(f.A_GB_um2) for f in faces); print(f"points {N} faces {len(faces)} plate cells {sum(flags)} smallest areas {areas[:3]} · tool's volume closure {tes['check']['volume_closure_rel']:.1e}")
bonds=[(k+1,f.i,f.j,round(g.uniform(0.02,0.35),4)) for k,f in enumerate(f for f in faces if float(f.d_um)<1.05 and float(f.A_GB_um2)>0)]
runs={}
for arm,W in [("main",W) for W in WS]+[("comp_fixed025","0.11")]:
    req=[repr(a) if arm=="main" else "0.25" for *_x,a in bonds]; used=[repr(float(x)) for x in oracle.bins([oracle.num(x) for x in req])]
    rc={u:"%.12e"%t.map_bpm_bond(E_GPa=22.06,nu=0.356,R_um=0.5,a_um=float(u),W_Jm2=float(W)).f_rc_micro for u in set(used)}
    ev=[] if W=="0.56" else [(b,g.choice((9000,20000))) for b,*_x in g.sample(bonds,7 if W=="0.11" else 0)]
    h={}
    for s in HOLDS:
        dead={b for b,m in ev if m<=END[s]}; h[s]=wb.Hold(t.records(s),END[s],t.sha(arm+W+s),{b:(repr(1.0+b%7),"0.5","0.1","0.1") for b,*_x in bonds if b not in dead},"qualified")
    r=wb.RunInput(arm,"100","311",W,tuple(wb.Particle(p+1,"0.5",flags[p]) for p in range(N)),tuple(faces),tuple(wb.RawBond(b,i,j,q,u,rc[u]) for (b,i,j,_a),q,u in zip(bonds,req,used)),tuple(ev),t.S3_STEP,t.sha("S3"+arm+W),h,(t.sha("l"),8,"2.5e-05"),"dump_rebuild","MDR")
    runs[arm,"100","311",W]=r._replace(face_list=(len(faces),oracle.fingerprint(faces)))
plan=PLAN._replace(n_particles=N); t0=time.time(); p=pack(runs,plan=plan); t1=time.time()
got=look(runs,plan=plan); bad,go,ex,al=recalc.check_package(list(runs.values()),p.files,t.SEEDS)
print(f"bonds {len(bonds)} · GO {sum(v[0]=='GO' for v in got.values())}/8 · why {sorted({w for v in got.values() for w in v[1]})} · package {t1-t0:.1f} s · disagreements {len(bad)} {bad[:2]} · letters correctly rounded {ex}/{al}")
