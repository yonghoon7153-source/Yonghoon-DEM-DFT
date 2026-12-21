"""Run after routes.py b normal and touch.py b normal single repeat on the same build."""
from PIL import Image
from pathlib import Path
import json
stats={}
for k in ['home','review','reviewlisten','reviewquestion','reviewreport','advisorlisten','advisorquestion','single','repeat','preprepeat','liverepeat']:
 key='b'+k
 rows=json.load(open(key+'.json'))
 jacket=k in ['review','reviewlisten','reviewquestion','preprepeat','liverepeat']
 expect='jacket' if jacket else 'labcoat'
 # Capture starts before pressing Finish. The feedback voice control only exists on the report.
 first=next(i for i,x in enumerate(rows) if x[1]) if k=='reviewreport' else 0
 assert rows and all(x[4]==expect for x in rows[first:]),k
 # The home coat shader omits wear altogether. Check the actual blue ID badge instead.
 coatOnly=k in ['home','repeat','single']
 samples=[(i,r) for i,r in enumerate(rows) if i>=first and isinstance(r[2],list) and r[6] and (r[10] or coatOnly)]
 assert len(samples)>=3,k
 check=[s for i,s in samples if s[0]-rows[0][0]>600]
 assert check and all((coatOnly and s[10] is None) or abs(s[10][2]-int(jacket))<.01 for s in check),(k,check[-1][10])
 for i,r in samples:
  im=Image.open(key+f'{i:02d}.png').convert('RGBA')
  if coatOnly:
   assert sum(b>r+50 and b>g+25 and alpha>220 for r,g,b,alpha in im.crop((134,253,186,319)).getdata())>90,(k,i)
  body=im.crop((80,244,240,315))
  assert sum(body.getchannel('A').histogram()[220:])>900 and body.convert('L').getextrema()[1]>70,(k,i)
 stats[k]=dict(frames=len(samples),outfit=expect)
 s=stats[k]
 assert len(set(round(x[6][1],1) for _,x in samples))>=2,k
 if k in ['home','review','reviewreport']:
  voice=[(i,x) for i,x in samples if x[1]=='읽기 멈추기']
  s['mouth']=len(set(round(x[2][1],2) for i,x in voice))
  assert s['mouth']>=3 and max(x[2][1] for i,x in voice)>.12,(k,s)
  end=max(x[1] for x in json.load(open(key+'events.json')) if x[0]=='end')
  rest=[x for i,x in samples if x[0]>end+1300]
  assert rest and all(x[3]=='용순이, 기본' and x[2][1]<.02 and x[2][2]>.1 and x[2][0]<.1 for x in rest),(k,rest[-1:] )
  s['rest']=len(rest)
  inds=[voice[0][0],max(voice,key=lambda a:a[1][2][1])[0],min(voice,key=lambda a:a[1][2][1])[0],samples[-1][0]]
 elif k.endswith('repeat') or k=='single':
  s['taps']=sum(e[0]=='pointerup' for e in json.load(open(key+'time.json')))
  s['smile']=max(x[2][0] for i,x in samples)
  s['puff']=max(x[-1][1] for i,x in samples)
  assert .3<s['smile']<=.861 and max(x[9][-1] for i,x in samples)<=.451,(k,s)
  assert rows[-1][2][:2]==[0,0] and abs(rows[-1][2][2]-samples[0][1][2][2])<.025 and rows[-1][-1][1]==0,k
  if k=='single':assert s['puff']==0
  else:
   assert s['puff']>.8,(k,s)
   peak=max(i for i,x in samples if x[-1][1]>.8)
   assert any(.02<x[-1][1]<.8 for i,x in samples if i>peak),k
  inds=[samples[0][0],max(samples,key=lambda a:a[1][2][0])[0],max(samples,key=lambda a:a[1][-1][1])[0],samples[-1][0]]
 else:inds=[samples[int((len(samples)-1)*i/3)][0] for i in range(4)]
 s['picks']=sorted(set(inds))
 print(k,s)
json.dump(stats,open('frames.json','w'))
