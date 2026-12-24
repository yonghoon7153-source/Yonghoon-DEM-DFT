import sys, json
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[3]/'scripts'))
import numpy as np
import suyoung_3d_engine_gpu2_judge as J
r=J.Return(sys.argv[1],only_diagnosis=True)
r.not_started=['gate_v0_shake','num_shake']
print({k:v['status'] for k,v in r.items.items()})
for name,item in r.plan['items'].items():
    if r.items[name]['status']!='DONE': continue
    try:
        dict(problem=r._problem,bed=r._bed,volume=r._volume).get(item['kind'],lambda *_:None)(name,item)
    except J.Refused as e: print('REFUSED',name,e)
    except AttributeError as e: print('attr',name,e)
names=('num_base','num_again','num_renumber')
beds={q:J.reading(r,q) for q in names}
print(J.bed_table(r,beds)); 
runs={q:J.pressing(r.frames(q)) for q in names}
for a,b in (('num_base','num_again'),('num_base','num_renumber'),('num_again','num_renumber')):
    d=J.difference(runs[a],runs[b]); print(a,b,'rms %.4g kPa · largest %.4g kPa'%(1e6*d[0],1e6*d[1]), d[2:] if len(d)>2 else '')
def clock():
    for n,rec in r.items.items():
        if rec['status']=='DONE' and r.plan['items'][n]['kind'] in('problem','bed'):
            q=r._clock(n); slow=[c['median_s_per_step'] for c in q if c['steps']]
            print('%-26s points %11s steps %8d  median ms %.2f  engine min %.1f  all min %.1f'%(n,f"{max(c['points'] for c in q):,}",sum(c['steps'] for c in q),1e3*slow[-1],sum(c['engine_s'] for c in q)/60,sum(a.get('seconds',0) for a in rec['attempts'])/60))
clock()
for q,b in beds.items(): print(q,'unsolved',b['unsolved'],'of',b['solves'],'lost',b['lost'])
f=r.frames('num_base'); print(len(f),sorted(f[-1])[:80])
