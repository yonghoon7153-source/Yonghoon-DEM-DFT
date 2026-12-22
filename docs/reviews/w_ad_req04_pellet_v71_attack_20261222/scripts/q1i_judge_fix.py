#!/usr/bin/env python3
"""Every released pair of q1c judged by the text oracle: does the text hold a cell that leaves?   argv: part n_parts"""
import glob, sys, time, json
from collections import Counter
import oracle
from atk import *
from q1_defects import catalogue
from q1c_pairs import extra
wb.check_run=__import__("q1c_pairs")._real
D={**catalogue(),**extra()}; base=bed(); K={"0.11":KM["0.11"],"0.28":KM["0.28"],"0.56":KM["0.56"],"cmp":KC}
todo=[]
for f in sorted(glob.glob("out/q1c_[0-7].txt")):
    for l in open(f,encoding="utf-8"):
        if l.startswith("REL"):
            a,b=l[4:].split(" | "); p,q,how=a.split(" ",2)
            for x in b.split(): w=x.split(":")[0].split("+"); todo.append((p,q,how.strip(),w[0],w[1]))
part,n=int(sys.argv[1]),int(sys.argv[2]); mine=todo[part::n]; t0=time.time(); c=Counter(); bad=Counter()
def flat(runs):
    out=[]
    for r in runs: out += [] if r is None else r if isinstance(r,list) else [r]
    return out
for p,q,how,a,b in mine:
    if time.time()-t0>84: break
    runs=dict(base); runs[K[a]]=D[p](runs[K[a]]); runs[K[b]]=D[q](runs[K[b]]) if how=="same run" else D[q](base[K[b]])
    rows=flat(runs.values()); mod={(x.key,x.state):x.verdict for x in wb.decide(PLAN,rows,TESTS) if x.key[1:3]==BED}
    txt=oracle.verdicts(rows,t.SEEDS,TESTS,8,whole_run=False)
    v=[k for k in mod if mod[k]=="GO" and txt[k][0]!="GO"]; c["judged"]+=1
    if v: c["text holds"]+=1; bad[q]+=1
    else: c["text agrees"]+=1
json.dump([dict(c),dict(bad),len(todo)],open(f"out/q1ifix_{part}.json","w")); print(part,dict(c),"of",len(mine),"all",len(todo))
