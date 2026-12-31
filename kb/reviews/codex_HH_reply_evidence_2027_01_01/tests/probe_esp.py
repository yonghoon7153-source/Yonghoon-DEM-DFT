from boot import *
import probe_chain as C,probe_rank as RR
import zn_esp as A,base64
from lines import esp_page as ep
from styles import page
S=B/'es' # all inputs below are synthetic, including result grids
P=S/'maps'
for f in ('pvdf','paa_h','cell','paa_m','bar_0','bar_-1'):
    write(P/(f+'.png'),base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="))
refpath=S/'reference.json'
parents=Q.close({'세트':RR.name,'봉인':RR.nm,'종':[C.rr('pvdf')]},RR.R.KIND,{RR.name:RR.nm},[str(C.cn)])
write(refpath,parents)
work=S/'opt'
def opt(tag,diff,h):
    job='pvdf__'+tag+'_opt'
    pre=work/job/job
    txt='THE OPTIMIZATION HAS CONVERGED\nFINAL ENERGY EVALUATION AT THE STATIONARY POINT\nFINAL SINGLE POINT ENERGY %.12f\n****ORCA TERMINATED NORMALLY****\n'%(diff/ev)
    h1=sha(write(str(pre)+'.out',txt))
    write(str(pre)+'_final.xyz',f'2\nfake\nC 0 0 0\nC {1.51+diff} 0 0\n')
    write(pre.parent/'receipt.json',{'state':'done','out_sha256':h1,'seal_sha256':h})
def pick(dest):
    return A.pick(str(S/dest),[f'{RR.name}={refpath}={work}'],['pvdf'],str(C.cn))['pvdf']['배좌']
old='9'*64
write(work/'RUNNER.json',{'seal':old})
opt('A1',0.,old);opt('Z9',.03,old)
x=pick('old')
hole('M01_old_worktree_and_stray_tag',list(x),set(x)=={'pvdf','pvdf__Z9'})
os.rename(work/'pvdf__Z9_opt',S/'quarantine')
write(work/'RUNNER.json',{'seal':RR.nm})
opt('A1',0.,RR.nm);opt('B1',-.11,RR.nm)
r=cp(parents['종'][0]);r['값']['B1']['E']=-.11/ev
write(refpath,Q.close({'세트':RR.name,'봉인':RR.nm,'종':[r]},RR.R.KIND,{RR.name:RR.nm},[str(C.cn)]))
x=pick('edge')
limit('M02_G_min_outside_electronic_window',{n:t['최저에서_eV'] for n,t in x.items()},x['pvdf']['최저에서_eV']>.10 and len(x)==2)
def mock(name='pool',groups=tuple(A.GROUPS),**opts):
    dest=S/name
    u=A.toy(**opts)
    parts={g:cp(u['토막'][g]) for g in groups}
    for g,d in parts.items():
        for ix,(nm,y) in enumerate(d['배좌'].items()):
            y.update(세트=RR.name,파일_sha256=sha(write(dest/(nm+'.xyz'),f'2\nsynthetic\nC 0 0 0\nC {1.4+ix*.1} 0 0\n')))
            for k in A.needs(g,nm,d):
                row=cp(u['배좌'][nm]);s={}
                for nm1,(lo,hi) in row.pop('자리').items():
                    s[nm1]={}
                    if lo!=None:s[nm1]['min']=[[lo,0]]
                    if hi!=None:s[nm1]['max']=[[hi,1]]
                if g in ('pvdf','paa_h') and k!='main':
                    for site,col in u[{'iso':'표_0.002','hybrid':'표_혼성'}[k]][g]['자리'].items():
                        if '낮은' in col:s[site]['min']=[[col['낮은']['값'],0]]
                    row['V_s,min']=min(o['min'][0][0] for o in s.values() if 'min' in o)
                row.update(자리=s,이름=nm,전하=d['전하'],쌍극자_D=1.,점=20,맞춤의_어긋남_최대=.001,구조_sha256=y['파일_sha256'])
                row['범함수'],row['기저'],row['등치면']=A.HOW[k]
                write(dest/k/(nm+'.json'),row)
    write(dest/'PICK.json',{'schema':'zn_esp_pick/v2','규칙':Q.RULE,'받은_것':{'사슬_길이':sha(C.cn),'판독':{RR.name:parents['확정']['지문']},'세트':{RR.name:RR.nm}},'토막':parts})
    return dest
def outpath(d):return S/(A.STARTS+d.name+'.json')
def rd(d):
    x=outpath(d)
    rc,o,err=cli('zn_esp','read',d,'--json',x)
    return rc,o,j(x) if x.exists() else {}
d=mock('full',ion_top=31)
rc,o,r=rd(d)
ctl('M03_complete',dict(code=rc,word=r.get('순서')),rc==0 and ep.ready(r)[0])
s,ht=page('esp',r,'--maps',P,day=8)
hole('M04_area_language_without_area',dict(ion_max=r['표']['paa_m']['V_s,max']['값'],claimed='겉면이 거의 다 음이다.' in s,least_negative='least negative point' in s), '겉면이 거의 다 음이다.' in s and 'least negative point' in s)
hole('M05_unlinked_images','identical 1x1 png for all six assets',ht.count('iVBORw0KGgo')>=6)
dd=mock('partial',('paa_h','pvdf'))
rc,o,r=rd(dd)
try:ep.ready(r)
except SystemExit:stopped=True
else:stopped=False
hole('M06_incomplete_closed',dict(rc=rc,keys=list(r['토막']),word=r['순서'],page_stopped=stopped),rc==0 and 'paa_h 쪽이 더 음이다' in o and bool(Q.accept(outpath(dd),A.KIND)) and stopped)
drop=mock('wide',f=(-21.,-41.01,-17.))
rc,o,r=rd(drop)
ctl('M07_wide_stop',dict(code=rc,has_table='겉면 전체' in o),rc==3 and not r and '겉면 전체' not in o)
rc,o,err=cli('zn_esp','table',drop/'main','--json',S/'diagnostic.json')
hole('M08_side_table_when_stopped',dict(rc=rc,has_table='겉면 전체' in o),rc==0 and (S/'diagnostic.json').is_file() and '겉면 전체' in o)
u=j(drop/'PICK.json');del u['토막']['pvdf']['배좌']['pvdf__A2'];write(drop/'PICK.json',u)
rc,o,r=rd(drop)
hole('M09_removed_outlier',dict(rc=rc,still_on_disk=(drop/'main/pvdf__A2.json').exists(),order=r.get('순서')),rc==0 and ep.ready(r)[0])
one=mock('once',alone=True)
rc,o,r=rd(one)
ctl('M10_one_shape',r['순서'],rc==0 and A.LONE in r['순서']['까닭'])
u=j(one/'PICK.json');s0=u['토막']['pvdf']['배좌'];s0['pvdf__COPY']=cp(s0['pvdf'])
write(one/'PICK.json',u)
shutil.copyfile(one/'pvdf.xyz',one/'pvdf__COPY.xyz');write(one/'main/pvdf__COPY.json',dict(j(one/'main/pvdf.json'),이름='pvdf__COPY'))
rc,o,r=rd(one)
s,_=page('esp',r,'--maps',P,day=8)
hole('M11_duplicate_shape',dict(rc=rc,reported=r['표']['pvdf']['배좌'],unique=len({v['파일_sha256'] for v in s0.values()}),word=r['순서']),rc==0 and ep.ready(r)[0] and 'PAA –COOH 의 C=O 쪽 겉면이 PVDF 의 F 쪽보다 더 음이다.' in s)
u['받은_것']['판독']={};u['받은_것']['사슬_길이']='x'
write(one/'PICK.json',u)
rc,o,r=rd(one)
hole('M12_no_parent_digests',r['받은_것'],rc==0 and ep.ready(r)[0])
u['먼저_모음']=True;write(one/'PICK.json',u)
rc,o,r=rd(one)
hole('M13_early_stale',dict(rc=rc,stale=bool(Q.accept(outpath(one),A.KIND))),rc==2)
fpath=d/'main/pvdf.json'
write(fpath,dict(j(fpath),구조_sha256='0'*64));rc,o,r=rd(d)
ctl('M14_edited_single_point',dict(rc=rc,void='무효' in r),rc==3 and '무효' in r)
for nm,opt in [('M15_gap_equal',dict(a=(-26.,-26.,-26.),f=(-21.,-21.,-21.))),('M16_overlap',dict(a=(-35.,-36.,-28.))),('M17_iso_tie',dict(iso=(-30.,-30.))),('M18_hybrid_reversed',dict(hybrid=(-25.,-28.)))]:
    r=A.toy(**opt)
    ctl(nm,r['순서'],not ep.ready(r)[0])

# Retain only 2 rows in the official shape list for F, of which the G minimum is outside the E window.
ex=mock('outside')
u=j(ex/'PICK.json')
rs=u['토막']['pvdf']['배좌']
for i,n in enumerate(list(rs)):
    if i>1:rs.pop(n);continue
    rs[n]['최저에서_eV']=.11 if n=='pvdf' else 0.
write(ex/'PICK.json',u)
rc,o,r=rd(ex)
p=(r.get('표') or {}).get('pvdf',{})
hole('M19_one_inside_window',dict(rc=rc,window_count=sum(z['최저에서_eV']<=.10 for z in rs.values()),counted=p.get('배좌'),word=r.get('순서')),rc==0 and p.get('배좌')==2 and ep.ready(r)[0])
