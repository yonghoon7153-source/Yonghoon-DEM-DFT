from boot import *
import probe_chain as C,probe_rank as RR,probe_iodine as II
import zn_chain as ZC, zn_bind as U, zn_rank as R, zn_pack as M,zn_iodine as I
from styles import page
import itertools,random
work=B/'special'
# Geometry required by chain_page.touch. All structures are placeholders.
for c in ['paa1','paa2r','paa3rr','paa4rrr']:
    write(work/('zn_'+c+'_m.xyz'),'8\nmock\nZn 0 0 0\nO 2 0 0\nC 3.25 0 0\nO -2 0 0\nO 0 2 0\nO 0 -2 0\nO 0 0 2\nO 0 0 -2\n')
ds=cp(C.docs);xi='i3_paa4rrr_m'
C.gone(C.row(ds,xi))
for ss in (C.d,C.f):C.gone(C.row(ds,'i3_paa3rr_m',ss))
r=C.rd(ds)
s,ht=page('chain',Q.close(r,ZC.KIND,C.seals),'--kept',work)
m='다섯 값이 모두';z='이 값의 변화는 볼 수 없다'
hole('X01_5_changes_for_4',dict(both=m in s and z in s,gone_label='붙지 않는다' in s),m in s and z in s)
tab=M.tables2(dict(r,더_낮은_꼴이_남아_있을_수_있는_종=[]),[])[M.CHANGE2[True]]
x=next(t for t in tab.splitlines() if 'not bound at either length' in t)
hole('X02_not_evaluable_as_yes',x,x.endswith('yes'))
C.row(ds,xi)['버린_것'].pop('opt B1')
r=C.rd(ds)
hole('X03_all_gone_with_survivor',dict(census=r['센_수'][xi],word=r['변화_3→4_eV']['I₃⁻ 결합 –COO⁻']),r['센_수'][xi]['남은_것']==1 and r['변화_3→4_eV']['I₃⁻ 결합 –COO⁻']=='둘 다 안 붙음')
r=cp(RR.recs);t=next(y for y in r if y['종']=='pvdf_w5')
t.update(답=None,값={},버린_것={'opt A1':'꼴이 바뀜 (w5o0_-)'},덧잡={})
for d in t['고른_것'].values():d.update(진동={'A':[],'B':[]},묶음의_최저_G={'A':None,'B':None},훑기_폭_eV=None)
x=R.reading(r,RR.spec,RR.prev,RR.step4,RR.ch,RR.short,RR.name)
t=x['바인더']['PVDF']['떨어짐']['pvdf']
hole('X04_PVDF_away_with_survivor',t,t['남은_것']==1 and t['떨어진_것']==1)
H=C.ref/'h2o_r2_smd/receipt.json'; W=C.ref/'zn_w6_r2_smd/receipt.json'
step={'종':[RR.rec(n) for n in ('h2o','w6','coo_w5')]}
for r in step['종']:
    r['답'].update(E=0.,G=0.)
for f,tag,txt in [(H,'water_E','{"summary":{"E":NaN,"G":0.0}}'),(W,'w6_G','{"summary":{"E":0.0,"G":NaN}}')]:
    keep=f.read_bytes()
    try:
        write(f,txt)
        z=U.sane(U.known(step,j(C.cn)))
        hole('X05_nan_'+tag,{'stage3':z['w6']['G'],'returned':True},bool(z))
        ctl('X06_chain_nan_'+tag,ZC.read(C.docs,C.known,short=C.sh)['말'],'표_eV' not in ZC.read(C.docs,C.known,short=C.sh))
    finally:write(f,keep)
# Two distinct tags have identical prefix? only the terminal seal label is compared.
sp=cp(RR.spec);sp[0]['받은_값']['E']=float('nan')
R.received_ok(sp,RR.ch)
hole('X07_rank_nan_in_manifest','received_ok accepted NaN',True)
# name changed but the species are exactly the same
try:R.received_ok([{**s,'받은_값':{**s['받은_값'],'값':'other__Z9_po'}} if s['name'] in R.GIVEN else s for s in sp],RR.ch)
except Q.Hold as er:ctl('X08_foreign_job_rank',str(er),True)
else:raise AssertionError()
sp=cp(II.species);next(s for s in sp if s['name']=='paa3rr_h')['받은_값']['E']=float('nan')
I.agreed(sp,II.given)
hole('X09_I_nan_in_manifest','agreed accepted NaN',True)
# The case here is an internal call, isolating the second read without changing the CLI.
d0=cp(II.parts);rr=II.raw(d0,'i2_cell');rr['답']['G']=None
try:II.rd(d0)
except TypeError as ex:limit('X10_null_G_late_exception',str(ex),True)
else:raise AssertionError()
# No numerical example from the study is used for the stress tests.
rng=random.Random(305012)
def oracle(plus,minus,widths):
    ns=set(plus+minus)
    c={n:plus.count(n)-minus.count(n) for n in ns}
    return max(math.sqrt(sum(v*v*abs(c.get(n,0)) for n,v in widths.items())),sum(y*widths[n] for n,y in c.items() if y>0),-sum(y*widths[n] for n,y in c.items() if y<0))
for tt in range(600):
    a,b=rng.sample([n for k,ns in R.BINDERS for n in ns],2)
    for fn,cmplx in [(R.EX,R.cplx),(R.FV,lambda n:n+R.FIVE)]:
        plus,minus=[cmplx(a),b],[a,cmplx(b)]
        w={n:rng.random() for n in plus+minus+['w6','h2o','w5_out1']}
        v={n:dict(dict.fromkeys(U.K,rng.uniform(-.1,.05)),폭=u) for n,u in w.items()}
        if tt%2:del v['w6'],v['h2o'],v['w5_out1']
        x=U.gap(v,fn(a),fn(b))
        assert math.isclose(x['폭'],oracle(plus,minus,w),abs_tol=1e-12)
        assert math.isclose(x['G'],ev*(sum(v[n]['G'] for n in plus)-sum(v[n]['G'] for n in minus)),abs_tol=1e-12)
    x=rng.choice(list(I.X));a,b=rng.sample(list(I.PIECE),2)
    vs=cp(II.r['값_Eh']);plus=[x+'_'+a,b];minus=[a,x+'_'+b]
    w={n:rng.random() for n in plus+minus+[x]}
    for n,u in w.items():vs[n]['폭']=u
    a1,b1=I.bind(vs,x,a),I.bind(vs,x,b)
    y=I.pair(a1,b1,a,b)
    assert math.isclose(y['폭'],oracle(plus,minus,w),abs_tol=1e-12)
    assert math.isclose(y['차']['G'],ev*(sum(vs[n]['G'] for n in plus)-sum(vs[n]['G'] for n in minus)),abs_tol=1e-12)
    assert math.isclose(a1['폭'],oracle([x+'_'+a],[a,x],w),abs_tol=1e-12)
ctl('X11_width_oracle',{'main':600,'sixth':600,'iodine_pairs':600,'iodine_rows':600},True)
# Enumerate the Cartesian product of joint alternative choices for each shared-L case. Avoid exact decimal endpoints.
casecounts=[]
for tt in range(32):
    ds=cp(C.docs)
    for i in [C.a,C.d,C.e,C.f,C.g,C.h]:
        for n in C.N[i]:
            if n=='i3':continue
            f0=lambda :rng.uniform(-.035,.035)
            C.row(ds,n,i).update(C.rr(n,f0(),f0(),f0(),f0()))
    v,_=ZC.merge(ds,C.known)
    a=3;key='바꿔_본_것';xs,always,some=ZC.swing(v,a,key)
    entries=[tuple(set(v[pre+c+'_'+s][key])) for s in 'hm' for c in ('paa3rr','paa4rrr') for pre in ('','zn_','i3_')]
    evs=[]
    for k in itertools.product(*entries):
        h,z,i,j=k[0:3],k[3:6],k[6:9],k[9:12]
        diff=lambda v,u,idx,pos:ev*((u[pos][idx]-u[0][idx])-(v[pos][idx]-v[0][idx]))
        x,y=diff(h,z,0,1),diff(i,j,0,1)
        evs.append([x,y,y-x,diff(h,z,1,2),diff(i,j,1,2)])
    casecounts.append(len(evs))
    ok=[max(map(abs,e))<=.05 for e in evs]
    assert (always,some)==(all(ok),any(ok))
    assert all(max(abs(u-min(a)),abs(vv-max(a)))<1e-12 for (u,vv),a in zip(xs.values(),zip(*evs)))
ctl('X12_chain_sensitivity_oracle',dict(cases=32,total=sum(casecounts),first=min(casecounts),largest=max(casecounts)),True)
for n,opt,want in [('agree',(.07,.03),'맞는다'),('gray',(.12,.03),'보류'),('disagree',(.14,.03),'어긋난다')]:
    r=U.sulfate({'G':U.EXP+opt[0],'폭':opt[1]})
    ctl('X13_sulfate_'+n,r['말'],r['말']==want)

import shortlist_check as SC
u=B/'shortlist'
tags=[dict(tag=g+str(t),rank=t,same_as=None) for g in 'AB' for t in range(1,14)]
write(u/'FUNNEL.json',dict(species=[dict(name='species',tags=tags)]))
for tag in tags:
    t=tag['tag']
    fn=u/('species__'+t+'_sp')/'receipt.json'
    if t=='A1':alpha=fn
    write(fn,dict(state='failed' if t=='A1' else 'done',summary=dict(E=({'A1':-.2,'A13':-.09}.get(t,0.))/ev)))
bad=SC.check(u,[u])[0]
alpha.unlink();clean=SC.check(u,[u])[0]
hole('X14_shortlist_failed_job',dict(failed_counted=bad,excluded=clean),not bad['표시'] and clean['표시']==Q.LOWER)
sched=R.left(RR.rpre)
limit('X15_sixth_subselection',dict(queued=sched,sub=[t['토막'] for t in RR.kk['배열마다']]),len(sched)>0)

# A locally known legacy 4-unit set, NOT the planned set. It has half the required number of starts.
old='zn_step2h_2098_01_01'
os0=seal(old)
fil=B/'db/inputs'/old/'FUNNEL.json'
sp0=C.j(B/'db/inputs'/C.h/'FUNNEL.json')
for x in sp0['species']:x['K']=120
write(fil,sp0)
ds=cp(C.docs); ds[-1]['seal_sha256']=os0
sh=cp(C.sh);sh['세트'][old]=sh['세트'].pop(C.h)
res=ZC.read(ds,known=ZC.sets(),short=sh)
rc,log,err=C.chaincli(ds,sh)
closed_doc=Q.accept(C.cn,ZC.KIND)
hole('X16_nonregistered_four_unit_I3',dict(old=old,K=120,required=ZC.TWICE,closed=res['말'],cli_code=rc,accepted=old in closed_doc['확정']['세트']),res['말'].startswith('사슬 3') and rc==0 and old in closed_doc['확정']['세트'])
# Intact schema and local fingerprint but absent required set map.
r=Q.close(cp(C.r),ZC.KIND,{})
probe=Q.accept(None,ZC.KIND,doc=r)
hole('X17_empty_seal_table',dict(rule=probe['확정']['규칙'],sets=probe['확정']['세트']),not probe['확정']['세트'])
# Single-tag deletion without adjusting the reported winner in a two-group record.
ds=cp(C.docs);t=C.row(ds,'zn_paa4rrr_m');t.update(C.rr('zn_paa4rrr_m',.06,.0,.04,.01))
t['값'].pop('B1')
try:checked=C.rd(ds)
except Q.Refuse as err:ctl('X18_referenced_winner_absent',str(err),'값' in str(err))
else:raise AssertionError(checked['말'])

# Same as C05, now through CLI -> accept -> actual handoff API rather than only a function call.
t['답']=dict(t['값']['A1'],이름표='A1')
rc,log,err=C.chaincli(ds,C.sh)
qacc=Q.accept(C.cn,ZC.KIND)
hole('X19_C05_closed_by_cli',dict(code=rc,accepted_answer=qacc['말']),rc==0 and qacc['말'].startswith('사용자'))
# Some commands print per-species diagnostics before a table is ready. This is not a full table.
import zn_strip
rawlines='\n'.join(zn_strip.lines(cp(II.raw(II.parts,II.n0))))
limit('X20_per_species_before_full_gate',dict(shows_width='훑기 폭' in rawlines,summary=rawlines[:260]),'훑기 폭' in rawlines)
