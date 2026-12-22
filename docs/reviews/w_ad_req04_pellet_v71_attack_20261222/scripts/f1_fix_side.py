#!/usr/bin/env python3
"""Does the trial fix (fix3/scripts) change anything for good input?  Same bytes for the clean and the mixed campaign; which single defects hold more cells than before."""
import hashlib, os, subprocess, sys
CODE='''
import hashlib,sys
from atk import *
from q1_defects import catalogue
def flat(runs):
    out=[]
    for r in runs: out += [] if r is None else r if isinstance(r,list) else [r]
    return out
h=lambda f:hashlib.sha256(b"".join(n.encode()+hashlib.sha256(b).digest() for n,b in sorted(f.items()))).hexdigest()[:16]
print("clean",h(pack(t.campaign()).files)); print("mixed",h(pack(t.mixed_campaign()).files))
base=bed()
for n,d in catalogue().items():
    for k in BEDKEYS:
        g=look(flat([d(r) if q==k else r for q,r in base.items()])); print(n,k[0][:4],k[3],sum(v[0]=="GO" for v in g.values()))
'''
def run(mod): return subprocess.run([sys.executable,"-c",CODE],env=dict(os.environ,ATK_MOD=mod),capture_output=True,text=True).stdout.split("\n")
a,b=run("tree/scripts"),run("fix3/scripts")
print(a[0],"/",b[0]); print(a[1],"/",b[1])
d=[(x,y.split()[-1]) for x,y in zip(a[2:],b[2:]) if x!=y]; print("single defects whose bed loses cells with the fix:",len(d)); 
from collections import defaultdict
m=defaultdict(list)
for x,y in d: n,arm,W,g=x.split(); m[n].append(f"{arm}{W}:{g}->{y}")
for n,v in m.items(): print("  ",n,*v)
