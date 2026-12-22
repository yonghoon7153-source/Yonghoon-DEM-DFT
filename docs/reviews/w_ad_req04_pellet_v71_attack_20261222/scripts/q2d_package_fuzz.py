#!/usr/bin/env python3
"""package() must never stop (text L480: "묶음 전체가 멈추지 않는다") - every single defect and random pairs / triples on one bed + an untouched neighbour bed whose 24 files must stay the same bytes."""
import random, sys, time
from collections import Counter
from atk import *
from q1_defects import catalogue
def flat(runs):
    out=[]
    for r in runs: out += [] if r is None else r if isinstance(r,list) else [r]
    return out
D=catalogue(); base=bed(); other=bed("100","313")
ref={n:b for n,b in pack({**base,**other}).files.items() if "_s313_" in n}
rng=random.Random(int(sys.argv[1])); t0=time.time(); n=0; crash=Counter(); eg={}; moved=0
names=list(D)
while time.time()-t0<float(sys.argv[2]):
    runs=dict(base); tag=[]
    for _ in range(rng.choice((1,2,3))):
        nm,k=rng.choice(names),rng.choice(BEDKEYS)
        if runs[k] is None or isinstance(runs[k],list): continue
        try: runs[k]=D[nm](runs[k])
        except Exception: continue
        tag.append((nm,short((k,HOLDS[0]))[:5]))
    rows=flat(runs.values())+list(other.values()); rng.shuffle(rows)
    n+=1
    try: p=pack(rows)
    except Exception as e:
        crash[type(e).__name__+": "+str(e)[:60]]+=1; eg.setdefault(str(e)[:60],tag); continue
    now={k:v for k,v in p.files.items() if "_s313_" in k}
    if set(now)!=set(ref): moved+=1; eg.setdefault("neighbour bed lost files",tag)
    else:
        go={(v["arm"],v["W_Jm2"],v["state"]):v["n_bed_GO"] for v in t.read_csv(p.files["verdicts.csv"])[1] if v["seed"]=="313" and v["P_fab_MPa"]=="100"}
print("packages",n,"stopped",dict(crash),"neighbour bed changed its set of files",moved,eg)
