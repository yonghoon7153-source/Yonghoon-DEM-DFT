from pathlib import Path
from statistics import median
import json,hashlib,re
def get(k):return json.load(open(k+'.json'))
def read(k):return Path(k+'.log').read_text()
assert hashlib.sha256(Path('criteria.md').read_bytes()).hexdigest()==Path('criteria.sha256').read_text().split()[0]
for name in ('pre','post'):
 a=[list(map(float,re.findall(r'[0-9.]+',line)[1:])) for line in read(name).splitlines()]
 assert len(a)==3
 vals=[median(row) for row in zip(*a)]
 scores=[]
 for i,(v,levels) in enumerate(zip(vals,[[500,800,1200],[2000,3000,4500],[24,18,12],[4e6,6e6,8e6],[1000,1500,2500]])):
  scores.append(next((n for n,t in zip([5,3,1],levels) if (v>=t if i==2 else v<=t)),0))
 print(name,vals,scores,sum(scores))
assert len(get('newaxe'))==7 and not any(get('newaxe').values())
assert len(get('layout'))==42 and all(not t[1] and not t[2] and t[3]==int(k.split('-')[0][-3:]) for k,t in get('layout').items())
print('layout',sum(v[0] for v in get('layout').values()))
assert len(get('postax'))==7
for k,v in get('postax').items():
 assert v['focus'].startswith('MAIN') and v['tree'][0][0]=='main'
 assert all(x[1] for x in v['tree'] if x[0]!='status')
 print(k,' > '.join(x[1] for x in v['tree'] if x[0] in ('heading','searchbox','button','textbox'))[:92])
assert len(get('frames'))==11
print('frames',sum(v['frames'] for v in get('frames').values()))
for k in ('features','auto','silence','more','routes','wardrobe','contexts','recovery','touch','audit','layout','ax'):
 s=read(k)
 assert 'ERROR' not in s and 'FAIL' not in s and 'Traceback' not in s,k
 if k in ['features','auto','silence','more','routes']:assert s.strip().endswith('PASS'),k
assert 'recovered []' in read('recovery')
assert read('contexts').count('PASS')==5
assert read('wardrobe').count('PASS')==5
assert 'pass 218' in read('tests') and 'fail 0' in read('tests')
print('PASS')
