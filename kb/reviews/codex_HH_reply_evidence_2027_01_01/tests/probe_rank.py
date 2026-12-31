from boot import *
from styles import page,visible
import probe_chain as C
import zn_rank as R,zn_bind as U,zn_pack as M
all5={'PAA –COO⁻':-.4,'PAA –COOH':0.,'PVDF':.4,'셀룰로스':.2}
m,ac,F,cel=[x for x,_ in R.BINDERS]
a='paa3rr_h';b='pvdf';z=R.cplx(a)
def mainpair(r,x=ac,y=F):return next(q for q in r['순서'] if q['앞']==x and q['뒤']==y)
# two independently tied E choices on the positive side of the signed difference
K=R.toy(five=all5,acid={'e':.342,'g':.12,'hy':.10,'other':.10})
v=K['값_Eh'];so=K['황산_이온']
t={n:[v[n]['E'],v[n]['E']+.005/ev] for n in (z,b)}
r=R.compare(v,a,b,so,t)
rr=R.compare({**v,**{n:{**v[n],'E':t[n][-1]} for n in t}},a,b,so)
hole('R01_two_tied_E',dict(answer=r['말'],delta=r['차']['E'],joint=rr['차']['E'],required=rr['말']),r['말']=='앞이 낫다' and rr['말']=='갈리지 않는다')
two=R.compare(v,a,b,so,{z:[t[z][0]+.02/ev]})
ctl('R02_one_sign_flip',two['까닭'],two['말']=='갈리지 않는다')
# differential width vs overlap of reported intervals
k=R.toy(five=all5,acid={'e':.28,'other':.04})
r=k['바인더'][ac];e1,e2=r['배열'].values()
diff=mainpair(k)
u=R.compare(k['값_Eh'],'paa3mm_h',b,k['황산_이온'])
limit('R03_intervals',dict(delta=r['배열_차'],joint_width=r['배열_폭'],sum_of_two_widths=e1['폭']+e2['폭'],tool_overlap=r['겹침'],selected=diff['말'],other=u['말']),not r['겹침'] and r['배열_차']<=e1['폭']+e2['폭'] and diff['말']!=u['말'])
# all variants that still pass the first five get sixth jobs, both present
k=R.toy(acid={'e':.28,'other':.02})
ctl('R04_eligible_both',R.left(k),all(n+R.FIVE in R.left(k) for n in [a,'paa3mm_h']))
# rule 14 signed interpretation
y=R.toy(five=all5,bias=.13)
o=mainpair(y,m,F)
ctl('R05_six_stresses_and_separate_endpoints',o['확인'],len(o['확인'])==11 and sum(q[0].startswith('황산') for q in o['확인'])==2)
limit('R06_signed_sulfate',y['황산_이온'],abs(y['황산_이온']['d_eV']+.13)<1e-10 and min(y['황산_이온']['옮길_두_끝_eV'])>0)
u=cp(v);u[a+R.FIVE]['폭']=None
r=R.compare(u,a,b,so);ctl('R07_no_fifth_width',r['말'],r['말']=='아직')
u=cp(v);u['w5_out1']['폭']=99;u['w6']['폭']=80;u['h2o']['폭']=60
r=R.compare(u,a,b,so)
ctl('R08_shared_refs_cancel',dict(W=r['폭'],last=r['확인'][-1]),r['말']=='앞이 낫다' and abs(r['폭']-math.sqrt(.001))<1e-10)
ch=j(C.cn)
def given(n):
    x=ch['고른_구조'][n]
    return {'name':n,'받은_값':{'E':x['E'],'G':x['G'],'값':x['고른_세트']+' · '+n+'__'+x['이름표']+'_opt','구조':'mock.xyz','구조_sha256':'0'*64}}
spec=[given(n) for n in R.GIVEN]
R.received_ok(spec,ch)
for s in spec:s['받은_값']['값']='legacy · '+s['받은_값']['값'].split(' · ')[-1]
R.received_ok(spec,ch)
hole('R09_wrong_source_for_same_job',dict(accepted=True,upstream=ch['고른_구조'][a]['고른_세트'],submitted='legacy',hash_supplied='all zeroes'),True)
ss=cp(spec);ss[0]['받은_값']['E']+=.01
try:R.received_ok(ss,ch)
except Q.Hold as er:ctl('R10_wrong_energy',str(er),True)
else:raise AssertionError()
# full synthetic reading through R.reading (no stubbing of Q, R, or value parsing)
spec += [dict(name=x) for x in R.SETS['zn_step3b']]
def rec(n):
    y=C.rr(n)
    x=v.get(n,dict.fromkeys(R.K,0.))
    if n in R.GIVEN:
        y={'종':n,'답':{**y['답'],'이름표':'R1'},'남은_잡':[],'값':{},'고른_것':{}}
    else:
        y=C.rr(n,x['G']*ev,x['E']*ev)
    y['덧잡']={t:{'됨':True,'E':x[k]} for t,k in [('hy','혼성E'),('rz','반지름E')]}
    return y
name='zn_step3b_2099_01_01'
recs=[rec(x['name']) for x in spec];step4={'종':[rec('w5_out1')]}
short={'schema':'zn_shortlist/v1','세트':{name:[{'종':x['name'],'합쳐서':0.,'표시':''} for x in spec]}}
prev={'값_Eh':{n:v[n] for n in ['cell','cell_w5','w6','h2o','so4_w6x','so4_w5_out1']},'황산_이온':so,'표지':{Q.LOWER:{}}}
ch['표지'][Q.LOWER][a]='test upstream'
read=R.reading(recs,spec,prev,step4,ch,short,name)
hole('R11_upstream_flag_missing',dict(required=a,flags=read['표지']),a not in read['표지'][Q.LOWER])
miss=cp(recs);miss[4]['덧잡']['hy'].update({'됨':False,'까닭':'mock failure'})
check=R.reading(miss,spec,prev,step4,ch,short,name)
ctl('R12_failed_hybrid',check,'순서' not in check)
# Check explicit rendering after proper void, no fabricated stamp.
nm=seal(name)
prior=write(B/'prev/zn_step3_reading_mock.json',Q.close(dict(y,세트=name,봉인=nm),R.KIND,{name:nm}))
Q.void(str(prior.parent),'zn_step3_reading_',R.KIND,[name],'mock incomplete')
dead=j(prior)
try:Q.accept(prior,R.KIND)
except Q.Refuse:pass
else:raise AssertionError()
s,ht=page('order',dead)
msg='PAA 는 –COO⁻ 든 –COOH 든 PVDF 보다 유리하다'
hole('R13_order_page_void',dict(retired='무효' in dead,page_contains=msg),msg in s)
ix={}
for u0 in dead['바인더'].values():
    n=R.cplx(u0['토막'])
    ix[n]={'파일_sha256':sha(write(B/'kept'/(n+'.xyz'),'2\nfixture\nC 0 0 0\nC 1.5 0 0\n')),'잡':'foreign'}
write(B/'kept'/'INDEX.json',{'종':ix,'봉인':{'wrong':'0'*64}})
pack=M.step3(str(prior),'kept','2099-01-01',str(B))
hole('R14_step3_pack_void',dict(rows=len(pack['자료']),foreign_index=True),mainpair(pack)['말']=='앞이 낫다')
gone=R.toy(five=all5,gone=['pvdf'])
s,ht=page('order',gone)
ctl('R15_page_gone','limited sentence and counts','안정한 첫 배위권 구조를 찾지 못했다' in s and '12개' in s)
tab=M.tables3(gone,[])
txt=next(l for l in tab['3_values_behind_the_differences.csv'].splitlines() if 'PVDF' in l)
hole('R16_gone_wording',dict(csv=txt,cli=next(l for l in R.show(gone) if 'PVDF' in l)),'leaves the first shell' in txt)
rflat=R.toy(five=all5,coo=dict(e=.345),acid=dict(e=.342))
s,ht=page('order',rflat)
ctl('R17_too_close','both named; no whole-PAA preference','PAA 의 –COO⁻ 와 PVDF 의 F 는 이 계산으로 갈리지 않는다' in s and 'PAA 의 –COOH 와 PVDF 의 F 는 이 계산으로 갈리지 않는다' in s and msg not in s)
# APART: only rr qualifies and awaits sixth. Other comparisons set to fail earlier.
rpre=R.toy(coo=dict(e=.34),acid=dict(e=.28,other=.03),cell=dict(e=.34))
s,ht=page('order',rpre)
kk=mainpair(rpre)
hole('R18_pending_inside_APART',dict(sub=[q['말'] for q in kk['배열마다']],summary=kk['말'],pending_disclaimer='아직 결론으로 적지 않는다' in s,sentence='유리하게 나왔다' in s),kk['말']==R.APART and any(q['말'].endswith(R.LEFT) for q in kk['배열마다']) and '아직 결론으로 적지 않는다' not in s and '유리하게 나왔다' in s)
# CSV lacking flags for an arrangement and behind values
kw=R.toy(five=all5,acid=dict(e=.28,other=.03),low=(z,))
t=M.tables3(kw,[])
flags={k:'a lower' in value for k,value in t.items()}
hole('R19_tables_missing_flags',flags,flags['1_pairs.csv'] and not flags['5_pairs_for_each_arrangement.csv'])
# identical fifth-standard model except no --shortlist provided internally in received()
write(B/'unused'/'INDEX.json',{'종':{}})
try:R.received(str(B/'unused'),C.docs,soon=False)
except Q.Refuse as er:hole('R20_non_early_build',str(er),'shortlist' in str(er))
else:raise AssertionError()
