from boot import *
import probe_chain as C
import probe_rank as RR
import zn_iodine as I,zn_pack as M
from styles import page
import importlib
importlib.invalidate_caches()
from lines import iodine_page as pg
# Only a mock tree with invented filenames, SPs, conformers and references is in P.REPO.
assert Path(I.P.REPO).resolve()==B.resolve()
for f0 in (I.RAW_I2,I.RAW_I3):
    assert B.resolve() in (B/f0).resolve().parents
    write((B/f0).parent/'receipt.json',{'summary':{'E':0.}})
ch=j(C.cn)
ch['표지'][Q.LOWER]['i3_paa3rr_m']='test'
prev={'값_Eh':{n:{'E':0.,'G':0.,'폭':.001} for n in I.THIRD},'표지':{Q.LOWER:{'cell':'test'}}}
given=I.received(ch,prev)
n0='i2_paa3rr_m'
def make(n):
    sp=I.spec(n)
    E,G=0.,0.
    if n in I.PIECE or n in I.STEP2:E=given[n]['E']*ev;G=given[n]['G']*ev
    elif n==n0:E,G=-.49,-.60+I.P.STD_1M
    elif I.NAME.fullmatch(n):E,G=0.,.025
    rec=C.rr(n,G,E)
    if sp['mode']=='given':
        rec.update(고른_것={},값={},답={'이름표':'R1','잡':None,'E':E/ev,'G':G/ev})
    if n in I.X:rec=C.rr(n,0.,0.);rec.update(고른_것={},값={},답={'이름표':'R1','잡':'fq','E':0.,'G':0.})
    if n=='i3_2paa3rr_h':
        rec.update(고른_것={},값={},답={'이름표':'R1','잡':'opt','E':0.,'G':None})
    if n==n0:rec=C.rr(n,G,E,G,-.47)
    if I.NAME.fullmatch(n):
        rec['답']['요오드']={'I–I_Å':[2.68] if n.startswith('i2') else [2.9,2.9],'닿은_원자_Å':{'C':3.2}}
    rec['덧잡']={k:{'됨':True,'E':E/ev,'D4':0.,'까닭':''} for k in sp['extra']}
    rec['단일점_최저의_xTB_순위']={'A':1,'B':1}
    return rec
N=[n+'_2099_01_01' for n in I.SETS]
seals={nm:seal(nm) for nm in N}
parts=[(nm,[make(n) for n in I.of(nm)[1]],[]) for nm in N]
species=[dict(name=n,**I.spec(n),받은_값={**given[n],'값':str(given[n]['세트'])+' · '+str(given[n]['잡'])} if n in given else None) for nm in N for n in I.of(nm)[1]]
short={'schema':'zn_shortlist/v1','세트':{nm:[{'종':n,'표시':'','합쳐서':0.} for n in I.of(nm)[1]] for nm in N}}
def raw(ds,n):return next(y for _,rows,_ in ds for y in rows if y['종']==n)
def rd(ds=parts,sp=species):return I.reading(ds,sp,ch,prev,short)
def row(r,x='i2',pn=I.ION):return next(t for t in r['토막'] if (t['X'],t['토막'])==(x,pn))
def seal6(r):return Q.close(dict(r,봉인=seals,세트=' + '.join(N)),I.KIND,{**C.seals,**seals},[str(C.cn)])
r=rd()
ctl('I01_full_read',[len(r[k]) for k in ('종','토막','짝')],[len(r[k]) for k in ('종','토막','짝')]==[19,10,20])
en=row(r)
alt=cp(parts);raw(alt,n0).update()
row2=raw(alt,n0);row2['답']['E']=row2['값']['B1']['E'];row2['답']['이름표']='B1';row2['값'].pop('A1')
opposite=row(rd(alt))
hole('I02_tie_drops_correction',dict(answer=en['말'],E=en['결합']['E'],tie=en['결합']['같은_ΔE'],alternative=opposite['말'],why=opposite['까닭']),en['말']==I.GOOD and opposite['말']==I.EVEN)
s,html=page('iodine',seal6(r))
a=pg.ready(r)
q=pg.say('i2',I.ION,en)[0]
hole('I03_tie_reaches_page',q,q in s and q.startswith(I.GOOD))
u=next(v for v in r['짝'] if (v['X'],v['앞'],v['뒤'])==('i2','pvdf',I.ION))
v=next(v for v in rd(alt)['짝'] if (v['X'],v['앞'],v['뒤'])==('i2','pvdf',I.ION))
hole('I04_tie_pair',dict(primary=u['말'],other=v['말'],why=v['까닭']),u['말']!=I.TIE and v['말']==I.TIE)
ls=cp(parts);bad=raw(ls,'i2_pvdf');bad.update(답=None,값={},버린_것={'opt A1':'꼴이 바뀜 (i2_away)','opt B1':'꼴이 바뀜 (i2_away)','sp B2':'failed'})
for w in bad['고른_것'].values():w.update(진동={'A':[],'B':[]},묶음의_최저_G={'A':None,'B':None},훑기_폭_eV=None)
gone=rd(ls);tx=row(gone,'i2','pvdf');s,_=page('iodine',seal6(gone))
hole('I05_SP_failure_not_counted',dict(returned=tx['말'],census=tx['결합']['수'],page='이완해 본 모양 2개가 모두' in s),tx['말']==I.NONE and tx['결합']['수']['실패']==0)
bad['버린_것']['opt B1']='✗ 요오드가 갈라짐'
x=row(rd(ls),'i2','pvdf')
ctl('I06_mixed_hold',x['말'],x['말']==I.HOLD)
ls=cp(parts);sp2=cp(species)
for item in sp2:
    if item['name']=='pvdf':item['받은_값']['값']='legacy · pvdf__Z9_po'
claimed=rd(ls,sp2)
hole('I07_wrong_PVDF_label',claimed.get('말'),'토막' in claimed)
for n,k in [('pvdf','s8'),(n0,'hy'),('i2_zn_paa3rr_m','rz')]:
    ls=cp(parts);raw(ls,n)['덧잡'][k].update(됨=False,E=None,까닭='failed');w=rd(ls)
    nheld=sum(t['말']==I.HOLD for t in w['토막']);heldp=sum(t['말']==I.HOLD for t in w['짝'])
    ctl('I08_missing_'+k,dict(rows=nheld,pairs=heldp),nheld==(2 if k=='s8' else 1) and heldp==nheld*4)
    try:pg.ready(w)
    except SystemExit:ctl('I09_page_stops_'+k,'refused',True)
    else:raise AssertionError()
    if k=='hy':
        btab=M.tables6(w,[])['1_binding.csv']
        hint=next(l for l in btab.splitlines() if 'no contact was left' in l)
        hole('I10_CSV_hold_wrong_reason',hint,'no contact was left' in hint)
ls=cp(parts);raw(ls,n0)['덧잡']['hy'].update(됨=False,까닭='failed')
hi=row(rd(ls))
hole('I11_failed_but_has_numeric',hi['말'],hi['말']==I.GOOD)
ls=cp(parts);raw(ls,n0)['답']['요오드']={}
ctl('I12_contact_missing',row(rd(ls))['말'],row(rd(ls))['말']==I.HOLD)
ls=cp(parts);raw(ls,n0)['답']['요오드']['닿은_원자_Å']={'O':None}
tx=row(rd(ls));hole('I13_null_contact',dict(accepted=tx['말'],contact=tx['결합']['요오드']),tx['말']==I.GOOD)
ls=cp(parts);raw(ls,'i3')['답']['E']=.002/ev
w=rd(ls);rows=[u['말'] for u in w['토막'] if u['X']=='i3']
ctl('I14_bad_ref',rows,rows==[I.HOLD]*5)
limit('I15_bad_ref_secondary',dict(a=w['사슬_둘'],gauge=w['기준']),w['사슬_둘']['둘째_사슬을_더할_때'] is not None and w['기준'] is None)
ls=cp(parts);raw(ls,'i2_cell')['버린_것']['opt A2']='✗ 요오드가 갈라짐'
for sel in raw(ls,'i2_cell')['고른_것'].values():sel['이완']['A'].append('A2')
x=rd(ls);coll=M.tables6(x,[])['1_binding.csv']
hole('I16_split_count_not_exported',dict(stored=row(x,'i2','cell')['결합']['갈라진_것'],header=coll.splitlines()[0]),'split' not in coll and row(x,'i2','cell')['결합']['갈라진_것']==1)
w=cp(parts);obj=raw(w,n0);obj['버린_것']={'fq B1':'imaginary'};obj['값'].pop('B1')
for u in obj['고른_것'].values():u['묶음의_최저_G']['B']=None;u['훑기_폭_eV']=None
x=rd(w);rt=row(x)
ctl('I17_one_group_only',dict(verdict=rt['말'],other=row(x,'i2','pvdf')['말']),rt['말']==I.HOLD and row(x,'i2','pvdf')['말']!=I.HOLD)
r2=row(r,'i3','paa3rr_m')
hole('I18_inherited_counts',dict(pre=ch['센_수']['i3_paa3rr_m'],post=r2['결합']['수'],post_splits=r2['결합']['갈라진_것']),r2['결합']['수'] is None)
ctl('I19_inherited_flags',r['표지'],set(r['표지'][Q.LOWER])>={'i3_paa3rr_m','i2_paa3rr_h','cell'})
u=cp(r['값_Eh']);u['i2']['폭']=.99
pa=I.bind(u,'i2','pvdf');pb=I.bind(u,'i2',I.ION)
wi=I.pair(pa,pb,'pvdf',I.ION)['폭']
ctl('I20_lone_X_cancel',dict(row=pa['폭'],pair=wi),pa['폭']>=.99 and wi<.01)
# A physically identical filename from an unrelated run is used despite both a different runner seal and receipt seal.
legacy=B/'old';job='pvdf__A1_opt';z=legacy/job/job
wrsha=sha(write(str(z)+'.out','old output'))
write(str(z)+'_final.xyz','2\nmock\nC 0 0 0\nC 1.5 0 0\n')
write(legacy/'RUNNER.json',{'seal':'8'*64});write(z.parent/'receipt.json',{'state':'done','seal_sha256':'8'*64,'out_sha256':wrsha})
doc=Q.close({'세트':RR.name,'봉인':RR.nm,'종':[C.rr('pvdf')]},RR.R.KIND,{RR.name:RR.nm})
at,g=I.picked({'pvdf':(doc,[str(legacy)])})('pvdf')
hole('I21_picked_wrong_runner',dict(reported=g['값'],actual_wrong=True),g['값'].startswith(RR.name))
