#!/usr/bin/env python3
"""Q3b: special small beds + extreme areas and ids, through the whole package, against the recalculation."""
import itertools, random, traceback
import recalc, oracle
from atk import *

def bed4(faces, bonds, n_in, n, P="100", seed="311", breaks=(), Ws=("0.11","0.28","0.56"), fid=None, scale=1.0, pid=lambda p:p, bid=lambda b:b):
    """faces = [(i, j, A text, n)], bonds = [(id, i, j, a)]"""
    out={}
    raw=tuple(wb.RawFace((fid or (lambda m:m+1))(m),pid(i),pid(j),A,"0.97" if any((b[1],b[2])==(i,j) for b in bonds) else "1.2",tuple(nn),("1.0","2.0","3.0")) for m,(i,j,A,nn) in enumerate(faces))
    for arm,W in [("main",W) for W in Ws]+[("comp_fixed025","0.11")]:
        req=[a if arm=="main" else "0.25" for *_x,a in bonds]
        used=[repr(float(x)) for x in oracle.bins([oracle.num(x) for x in req])]
        rb=tuple(wb.RawBond(bid(b),pid(i),pid(j),q,u,"%.12e"%t.map_bpm_bond(E_GPa=22.06,nu=0.356,R_um=0.5,a_um=float(u),W_Jm2=float(W)).f_rc_micro) for (b,i,j,_a),q,u in zip(bonds,req,used))
        holds={}
        for s in HOLDS:
            dead={b for b,st in breaks if st<=END[s]}
            holds[s]=wb.Hold(t.records(s),END[s],t.sha(arm+W+s),{bid(b):("1.0","0.1","0.1","0.1") for b,*_ in bonds if b not in dead},"none")
        r=wb.RunInput(arm,P,seed,W,tuple(wb.Particle(pid(p),"0.5",p>n_in) for p in range(1,n+1)),raw,rb,tuple((bid(b),st) for b,st in breaks),t.S3_STEP,t.sha("S3"+arm+W),holds,(t.sha("lmp"),8,"2.5e-05"),"dump_rebuild","MDR")
        out[arm,P,seed,W]=r._replace(face_list=(len(raw),oracle.fingerprint(raw)))
    return out

Z=("0.0","0.0","1.0")
CASES={
 "one face only, both cells at a plate, bonded": bed4([(1,2,"0.3",Z)],[(1,1,2,"0.1")],0,2),
 "one inner face (chain of four cells), bonded": bed4([(1,2,"0.3",Z),(1,3,"0.3",("0.0","0.0","-1.0")),(2,4,"0.3",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4),
 "one inner face, its bond breaks at 2.5": bed4([(1,2,"0.3",Z),(1,3,"0.3",("0.0","0.0","-1.0")),(2,4,"0.3",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4,breaks=((1,9000),)),
 "one inner face, unbonded; bond only at the plate": bed4([(1,2,"0.3",Z),(1,3,"0.3",("0.0","0.0","-1.0")),(2,4,"0.3",Z)],[(2,1,3,"0.2")],2,4),
 "all bonds gone at 2.5 (nothing alive)": bed4([(1,2,"0.3",Z),(1,3,"0.3",("0.0","0.0","-1.0")),(2,4,"0.3",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4,breaks=((1,9000),(2,9100))),
 "equal phi from different radii and areas (0.1/0.1 and 0.2/0.4)": bed4([(1,2,"0.1",Z),(1,3,"0.1",("0.0","0.0","-1.0")),(2,4,"0.1",Z),(3,4,"0.4",Z)],[(1,1,2,"0.1"),(2,3,4,"0.2")],2,4),
 "area 1e-30": bed4([(1,2,"1e-30",Z),(1,3,"1e-30",("0.0","0.0","-1.0")),(2,4,"1e-30",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4),
 "area 1e-290": bed4([(1,2,"1e-290",Z),(1,3,"1e-290",("0.0","0.0","-1.0")),(2,4,"1e-290",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4),
 "area 1e-300 (smallest number the module takes)": bed4([(1,2,"1e-300",Z),(1,3,"1e-300",("0.0","0.0","-1.0")),(2,4,"1e-300",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4),
 "area 1e300": bed4([(1,2,"1e300",Z),(1,3,"1e300",("0.0","0.0","-1.0")),(2,4,"1e300",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4),
 "area 4e300 (their sum is above the largest number the module writes)": bed4([(1,2,"4e300",Z),(1,3,"4e300",("0.0","0.0","-1.0")),(2,4,"4e300",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4),
 "face number 10**18 (19 digits)": bed4([(1,2,"0.3",Z),(1,3,"0.3",("0.0","0.0","-1.0")),(2,4,"0.3",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4,fid=lambda m:10**18+m),
 "face number 10**18 - 1 (18 digits)": bed4([(1,2,"0.3",Z),(1,3,"0.3",("0.0","0.0","-1.0")),(2,4,"0.3",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4,fid=lambda m:10**18-1-m),
 "bond number 2**63 (64-bit hash)": bed4([(1,2,"0.3",Z),(1,3,"0.3",("0.0","0.0","-1.0")),(2,4,"0.3",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4,bid=lambda b:2**63+b),
 "particle number 10**18": bed4([(1,2,"0.3",Z),(1,3,"0.3",("0.0","0.0","-1.0")),(2,4,"0.3",Z)],[(1,1,2,"0.1"),(2,1,3,"0.2")],2,4,pid=lambda p:10**18+p),
}
if __name__=="__main__":
    for name,runs in CASES.items():
        n=len(next(iter(runs.values())).particles)
        plan=PLAN._replace(n_particles=n)
        got={short(k):v for k,v in look(runs,plan=plan).items()}
        go=[k for k,v in got.items() if v[0]=="GO"]
        why=sorted({w for v in got.values() for w in v[1]})
        try:
            p=pack(runs,plan=plan)
        except Exception as exc:
            print(f"{name:72s} decided GO {len(go)} {why} -> package() STOPS: {exc!r}")
            continue
        bad,g,ex,al=recalc.check_package(list(runs.values()),p.files,t.SEEDS)
        s=p.files.get("P100_s311_W0.11_comp_fixed025__hold_2p5__sentences.txt",b"").decode().split("\n")[0]
        print(f"{name:72s} GO {len(go)} {why} · disagreements {len(bad)} {bad[:1]}")
        if s: print("      ", s[s.index("φ 의"):s.index(" (W ")])
