import csv, json, math, sys
from collections import defaultdict
B=sys.argv[1]
T={}
for r in csv.DictReader(open(B+'/table.csv',encoding='utf-8')):
    T[r['bed'],int(r['P_MPa']),r['population'],r['orient'],r['rows'],float(r['W_Jm2'])]=r
mine={}; side={}; holds={}
for b in range(1,10):
    d=json.load(open(f'bed{b}.json')); side[b]=d['side']; holds[b]=d['holds']
    for l in d['lines']: mine[l['bed'],l['P_MPa'],l['population'],l['orient'],l['rows'],l['W_Jm2']]=l
print('rows: table',len(T),'mine',len(mine),'same keys',set(T)==set(mine))
cols=[c for c in next(iter(mine.values())) if c not in('bed','P_MPa','population','orient','rows','W_Jm2')]
print('%-22s %8s %12s %s'%('column','cells','largest diff','where'))
for c in cols:
    worst=(0,None,None,None); n=0; nn=0
    for k,m in mine.items():
        t=T[k][c]; v=m[c]
        if t in('N/A','') or v is None:
            nn+= (t in('N/A',''))!=(v is None); continue
        t=float(t); n+=1
        d=abs(v-t) if c.startswith(('n_','open_c','open_a','apart')) else abs(v-t)/max(abs(t),1e-12) if t or v else 0
        if d>worst[0]: worst=(d,k,t,v)
    print('%-22s %8d %12.3g %s%s'%(c,n,worst[0],worst[1:] if worst[1] else '','  N/A differs %d'%nn if nn else ''))
print('cell volumes / box: %.12f .. %.12f'%(min(s['vol'] for b in side for s in side[b].values()),max(s['vol'] for b in side for s in side[b].values())))
print('power centres off their plane, largest',max(s['off'] for b in side for s in side[b].values()),' contact distance vs positions',max(s['dist'] for b in side for s in side[b].values()),' contacts without a face',sum(s['noface'] for b in side for s in side[b].values()))
