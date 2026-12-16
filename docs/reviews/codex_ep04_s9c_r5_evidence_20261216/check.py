"""Read-only EP04 S9c cross-check. Run at the reviewed tree root with ZIP and extracted bundle directory."""
from pathlib import Path
import math, csv, hashlib, json, os, re, subprocess, sys, zipfile
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8",newline="\n")
P=Path.cwd()
root=Path("docs/avi/ep04_mpm")
Z,B=map(Path,sys.argv[1:3])
pin="e3bd329365666b3a48a1988973d6a9079e28eb69"
os.environ['GIT_NO_LAZY_FETCH']='1'
def sha(x): return hashlib.sha256(x).hexdigest()
def git(*args): return subprocess.check_output(['git','-c','safe.directory='+P.as_posix(),*args])
def read(x): return Path(x).read_text(encoding='utf8')
def blob(x): return git('rev-parse',x).decode().strip()
def rows(s): return [x[2:-2].split(' | ') for x in s.splitlines() if x.startswith('| ') and x.endswith(' |')]
def tab(s): return list(csv.DictReader(s.splitlines(),delimiter=chr(9)))
def sec(s):
    m,f=s.split(':')
    return int(m)*60+float(f)
def close(a,b): return abs(a-b)<=0.005001
def ck(label,bad):
    print(label,'differences',len(bad),bad[:6])
    assert not bad
assert sha(Z.read_bytes())=='c83b20f15efc268d8de55fcbcba20b7f0ce5a951c6212678cd538162279dee10'
print('zip',Z.stat().st_size,sha(Z.read_bytes()))
mf=B/'MANIFEST.sha256'
assert sha(mf.read_bytes())=='36ea13f0465baf80e29132801ab46615efc4b5340577544e27fb3228169e10b0'
rows_m=[r.split('  ',1) for r in read(mf).splitlines()]
names={n for _,n in rows_m}
assert len(rows_m)==len(names)==1251
assert {x.relative_to(B).as_posix() for x in B.rglob('*') if x.is_file()}==names|{mf.name}
with zipfile.ZipFile(Z) as z:
    zp=[n for n in z.namelist() if not n.endswith('/')]
    assert len(zp)==1252 and {B.name+'/'+n for n in names|{mf.name}}==set(zp)
    for h,n in rows_m+[[sha(mf.read_bytes()),mf.name]]:
        assert sha(z.read(B.name+'/'+n))==sha((B/n).read_bytes())==h
assert read(B/'00_listen/ep04_final_r5.mp4.sha256').split()[0]=='5c0b839c0f2867b18194afa36b0f2e1d9decd6f97ed5bc6ca9ce812f8017c595'
print('manifest',sha(mf.read_bytes()),len(names),'all bytes agree. MP4 reference only')
s=read(B/'04_cards/card_paths.md')
records=re.findall(r'^\| \d+ \| `((?:docs|scripts)/[A-Za-z0-9_./-]+)`',s,re.M)
cards=re.findall(r'^\| \d+ \| `([a-z0-9_]+)`',s,re.M)
assert len(records)==25 and len(cards)==11
paths=records+[(root/n).as_posix() for n in ('brief.md','DECISIONS.md','scenes.json','script.md','sources.md')]+['docs/avi/tools/ban_sweep_files.py','docs/reviews/claims.json']
fr=B/'08_frames_0p5s'
sc=json.loads(read(B/'02_scenes/scenes.json'))
tl=json.loads(read(B/'02_scenes/timeline_r5.json'))
at=json.loads(read(B/'02_scenes/audio_timing_r5.json'))
st=read(B/'02_scenes/scene_table_r5.md')
sn=read(B/'03_numbers/screen_numbers_r5.md')
tx=read(B/'03_numbers/screen_text_r5.tsv')
src=read(B/'03_numbers/sources.md')
qa=read(B/'05_qualifiers/qualifiers.md')

for n in ['01_script/script.md','02_scenes/scenes.json','03_numbers/sources.md']:
    a=(B/n).read_bytes()
    assert a==git('show',pin+':'+(root/Path(n).name).as_posix())
    print('git',Path(n).name,sha(a))
# Only the listed identifiers, and only at this exact authenticated bundle digest.
for i,k in enumerate(cards+records,1):
    cells=next(x for x in rows(s) if x[1].strip(chr(96))==k)
    if i<=11:
        obj=':litdb/papers/'+k+'.md'
        assert {blob(v+obj) for v in ['7044ddf6c','1d3deda75','cf132d10e']}=={cells[3].strip(chr(96))}
        assert sha(git('show','7044ddf6c'+obj)).startswith(cells[-1].strip(chr(96)))
    else:
        assert blob(pin+':'+k)==blob('164c71716:'+k)
        assert blob(pin+':'+k).startswith(cells[-1].strip(chr(96)))
print('card identifiers and SHA prefixes 11/11 across three revisions. Record blobs 25/25')
lines=tl['lines']
shots=tl['shots']
caps=tl['captions']
SL=[x for y in sc['scenes'] for x in y['lines']]
assert [len(sc['scenes']),len(lines),len(shots),len(caps)]==[16,120,41,295]
assert len(SL)==len(at['lines'])==len(lines)
script=read(B/'01_script/script.md')
assert all(x['text'] in script and x['say'] in script for x in lines)
for l,a,b in zip(lines,SL,at['lines']):
    assert l['id']==a['id']==b['id']
    assert all(l[k]==a[k] for k in ['text','say'])
    assert all(close(l[k],b[k]) for k in ['t0','t1'])
    assert [x['text'] for x in caps if x['line']==a['id']]==a['captions']
    row=next(r for r in rows(st) if r[0].strip(chr(96))==a['id'])
    assert close(sec(row[1]),l['t0']) and close(sec(row[2]),l['t1']) and close(float(row[3]),l['pause']) and row[4]==a['text']
def stm(u): return sec(u[3:].replace(',','.'))
srt=read(B/'01_script/ep04_r5.srt').strip().split('\n\n')
assert len(srt)==len(caps)
deltas=[]
for i,(c,r) in enumerate(zip(caps,srt),1):
    a,t,*v=r.splitlines()
    t1,t2=map(stm,t.split(' --> '))
    assert int(a)==i and c['text']=='\n'.join(v)
    for k,t in [('on',t1),('off',t2)]:
        if abs(c[k]-t)>0.0005: deltas.append((i,k,c[k],t))
print('SRT vs timeline endpoint delta >0.5 ms',len(deltas),'captions',len({d[0] for d in deltas}), 'distinct boundaries',len(set((d[2],d[3]) for d in deltas)), 'max ms',round(max(abs(d[2]-d[3]) for d in deltas)*1000,3))
print('SRT vs timeline, unique boundaries',sorted(set((d[2],d[3]) for d in deltas)))
print('30fps first eligible frame changes',sorted({(x,y) for _,_,x,y in deltas if math.ceil(round(x*1000)*30/1000)!=math.ceil(round(y*1000)*30/1000)}))
print('scene text, audio timing, scene table 120/120, caption and SRT wording 295/295')
idx=tab(read(fr/'_index.tsv'))
assert len(idx)==len(list(fr.glob('t*.jpg')))==1199
bad=[]
def pick(seq,left,right,t,key,default=''):
    return next((a[key] for a in seq if a[left]<=t<a[right]),default)
for j,r in enumerate(idx):
    t=j/2
    assert r['file']==f't{t:06.1f}.jpg' and int(r['frame_n'])==15*j and float(r['t_s'])==sec(r['t'])==t
    with Image.open(fr/r['file']) as im:
        assert im.size==(960,540)
        im.load()
    want=[pick(shots,'t_start','t_end',t,k) for k in ('scene','id')]+[pick(lines,'t0','t1',t,'id','(쉼)'),pick(caps,'on','off',t,'text')]
    for k,value in zip(['scene','shot','speaking_line','caption_on_screen'],want):
        if r[k]!=value: bad.append((j,k))
print('1199 rows using left-closed right-open serialized timeline; exceptions',bad)
assert bad==[(223,'caption_on_screen')]
assert any(c['off']==111.5 and c['text']==idx[223]['caption_on_screen'] for c in caps)
print('t0111.5 previous line exactly on rounded boundary; check JPEG visually')
assert [(q['id'],y['id']) for y in sc['scenes'] for q in y['shots']]==[(q['id'],q['scene']) for q in shots]
for q in shots:
    rr=next(r for r in rows(st) if r[0]==q['id'])
    files=[j['file'] for j in idx if j['shot']==q['id']]
    a,b=q['t_start'],q['t_end']
    assert all(close(v,w) for v,w in zip([a,b,b-a],[sec(rr[1]),sec(rr[2]),float(rr[3])])) and all(f in rr[4] for f in (files[0],files[-1])),q['id']
print('shot intervals and image endpoints 41/41')
T=tab(tx)
E={e['id']:(e,y['id'],q['id']) for y in sc['scenes'] for q in y['shots'] for e in q['elements'] if 'type' in e}
visible={k for k,(a,_,_) in E.items() if a['type'] in ('number','text','source') or a.get('label')}
assert len(T)==251 and visible=={r['element'] for r in T}
bad=[]
for v in T:
    i=v['element']
    e,scene,shot=E[i]
    w=e.get('text',e.get('label'))
    if e['type']=='number':
        w=(format(e['value'],'.'+str(e.get('decimals',0))+'f').replace('-','−')+' '+e['unit']).strip()
    if (scene,shot,e['type'],w.replace('\n',' ⏎ '))!=(v['scene'],v['shot'],v['kind'],v['text']): bad.append(i)
    assert bool(re.search('[0-9]',w))==bool(v['has_digit'])
    assert close(sec(v['t_in']),float(v['t_in_s'])) and close(sec(v['t_out']),float(v['t_out_s']))
ck('251 screen strings',bad)
Lmap={l['id']:l for l in lines}
Qmap={l['id']:l for l in shots}
def anchor(z,t0,pattern='[^가-힣]'):
    m=re.fullmatch(r'([^~+-]+)(?:~(.+?))?([+-][0-9.]+)?',z)
    k,w,d=m.groups()
    a=float(d or 0)
    if k=='shot': return t0+a
    l=Lmap[k]
    if not w: return l['t0']+a
    base=re.sub(pattern,'',l['say'])
    assert re.sub(pattern,'',w) in base
    return l['t0']+a+(l['t1']-l['t0'])*base.find(re.sub(pattern,'',w))/len(base)
errors=[]
for v in T:
    i=v['element']
    q=Qmap[v['shot']]
    e=E[i][0]
    on=anchor(e['at'],q['t_start'])
    if e.get('out'): off=anchor(e['out'],q['t_start'])
    else:
        off=max(Qmap[s['id']]['t_end'] for y in sc['scenes'] for s in y['shots']
                if any(m['id']==i for m in s['elements']))
        if off==shots[-1]['t_end']: off=math.ceil(off*sc['fps'])/sc['fps']
    if not close(float(v['t_in_s']),on) or not close(float(v['t_out_s']),off): errors.append(i)
ck('251 inferred on/off times (spoken Hangul offsets; displayed hundredths)',errors)
print('s09 highlight swap inferred s',round(anchor(E['s09_hl'][0]['at'],0),4))
A=[r for r in T if r['has_digit'] and not r['element'].startswith('nav_')]
L=[l for l in lines if re.search('[0-9]',l['text'])]
nm=[r for r in rows(sn) if r[0].isdigit()]
assert len(A)==89 and len(L)==39 and len(nm)==128
def md(x):return x.replace('|','∣')
for i,(r,v) in enumerate(zip(nm,A)):
    assert r[1:3]==[v['scene'],v['shot']] and r[3].strip(chr(96))==v['element'] and r[4:]==[v['t_in'],v['t_out'],md(v['text'])],i
for i,(r,l) in enumerate(zip(nm[89:],L)):
    assert r[1]==l['scene'] and r[2].strip(chr(96))==l['id'] and close(sec(r[3]),l['t0']) and close(sec(r[4]),l['t1']) and r[5:]==[md(l['text']),md(l['say'])],i
clips=[r for r in rows(sn) if r[0].strip(chr(96)).startswith('clip_')]
assert len(clips)==len(sc['overlay_clips'])==5
for r,c in zip(clips,sc['overlay_clips']):
    l,u=c['at'].split('+')
    onset=next(x['t0'] for x in lines if x['id']==l)+float(u)
    assert [r[0].strip(chr(96)),r[1],r[2].strip(chr(96)),r[4]]==[c['id'],c['shot'],c['at'],Path(c['src']).name] and close(sec(r[3]),onset)
print('digit indexes 89/89, 39/39 and clip anchors 5/5. Spelled counts not indexed:',[x['id'] for x in lines if x['id'] in ['s11_l04','s12_l04','s12_l05','s14_l05'] and x not in L])
qn=[r for r in rows(src) if re.match('s[0-9]',r[0])]
qs=qa.split('### Q')[1:]
assert len(qn)==len(qs)==38
ck('qualifier column',[i for i,(a,b) in enumerate(zip(qn,qs),1) if not all(a[k] in b for k in (0,1,2,4,5))])
assert qa.split('## 3.')[1].split('\n',1)[1].strip() in read(root/'brief.md')
print('brief section 4 match')

# Numeric audit. These are arithmetic checks on reported inputs, no solver or rendering.
def R(n):
    assert n in [2,3,5,7]
    return json.loads(git('show',pin+':'+records[n-1]))
print('L06 recovery %, SE, AM full and shortened AM inputs:',*[round((b/a-1)*100,6) for a,b in [(0.588,0.5975),(0.276875,0.29875),(0.2769,0.2988)]])
print('s07_ds dots',len(E['s07_ds'][0]['points']))
print('s10 percentages',*[round(100*(x-1),1) for x in [0.7977,0.8110,0.7056]])
y=R(7)['analysis']['k10_analysis']
ratios=[round(r['p_S']/r['p_F05'],6) for g in ['g12','g16','g20'] for h in ['0.86','0.90']
        for r in y['pressure_ratios_S_over_F05'][g][h]['per_seed'].values()]
assert ratios==[round(E[f's11_r{i}{j}'][0]['h']/260,6) for i in range(3) for j in range(6)]
order=0
for k in ['101','202','303']:
    def q(m): return y['richardson_9_series']['K10_'+m+'_s'+k]['phi_d_native25_target']['q']
    order+=sum(a>b>c for a,b,c in zip(q('F00'),q('F05'),q('S')))
points=[round(d['phi_d_native25'],4) for d in y['g20_f00_cb20_per_seed'].values()]
assert points==[round(0.90+(p[0]-700)/6000,4) for p in E['s11_ours'][0]['points']]
print('s11 bars match',len(ratios),'range',min(ratios),max(ratios),'order',order,'points',points)
for i in (2,3):
    r=R(i)
    am=100*(1-r['kappa_actual'])
    print('R%02d'%i,'AM target, solid actual, initial box actual, recovery %',
          100*(1-r['kappa_target']),round(am,6),round(r['phi0']*am,6),round(100*(r['h_sep']/r['h_u']-1),6))
    assert round(am)!=round(100*(1-r['kappa_target']))
x=R(5)
print('R05',x['am_model'],'grains/fields',[(x['n_'+k],x['k_'+k]) for k in ['am','se']])
assert x['n_fields']==x['k_am']+x['k_se']<x['n_am']+x['n_se']
print('s13 voxel void %',*[round(x['voxel_'+k]['eps_voxel']*100,1) for k in ('load','unload')])
print('s14 compared to unshifted %',*[round(100*abs(b-a)/a,5) for a,b in [(7.3205,6.8834),(7.3202,6.9972)]])
for trio in [(-.2085,.0722,-.3008),(-.0691,-.0672,-.3008)]:
    assert abs(sum(trio)+.4371)<1e-10
    print('s14 components / delta %',*[round(100*z/(-.4371),4) for z in trio])
for name in ['s08_nb2','s10_src2','s10_n1','s10_n2','s12_next','s14_n','s14_src1']:
    row=next(r for r in T if r['element']==name)
    print(name,row['t_in'],row['t_out'],sum(float(row['t_in_s'])<=float(j['t_s'])<float(row['t_out_s']) for j in idx),'samples in interval')
print('s09 timing',E['s09_hl0'][0]['out'],E['s09_hl'][0]['at'],[(x['on'],x['off']) for x in caps if x['line']=='s09_l05'])
cer=json.loads(read(B/'09_watch/cer.json'))['read_numbers']
assert len(cer['top'])==cer['spans']==35
assert cer['sub']+cer['dele']+cer['ins']==cer['distance']
print('ASR alignment groups',cer['spans'],'rate from edit counts',cer['distance'],cer['ref_chars'],round(100*cer['distance']/cer['ref_chars'],2))
audience='\n'.join([r['text'] for r in T]+[l['say'] for l in lines]+['\n'.join(srt),read(B/'09_watch/transcript.md')])
sig=r'\b(?:job|arm|seed|stage|wave)[_ #:-]*\d|(?:\d{1,3}\.){3}\d{1,3}|\S+@\w+\.\w+|(?:[A-Za-z]:\\)|\b[a-f0-9]{9,40}\b'
print('public text broad signature hits',len(re.findall(sig,audience,re.I)))
texts=['01_script/script.md','01_script/ep04_r5.srt','02_scenes/scenes.json','02_scenes/scene_table_r5.md','03_numbers/screen_text_r5.tsv','03_numbers/screen_numbers_r5.md','09_watch/transcript.md','09_watch/evidence.md']
r=subprocess.run([sys.executable,'-I','-X','utf8',str(P/'docs/avi/tools/ban_sweep_files.py'),*texts],cwd=B,capture_output=True)
assert r.returncode==0
print(r.stdout.decode().strip())
