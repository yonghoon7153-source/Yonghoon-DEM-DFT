from boot import *
import zn_chain as C,zn_funnel as F
def plan():
    sp={'name':'paa3rr_h','kind':'L','main':'free','mode':'both','tags':[dict(batch=b,tag=b+'1',same_as=None,rank=1) for b in 'AB']}
    geom=[('C',(0.,0.,0.)),('C',(1.53,0.,0.))]
    L,r=F.plan(sp,lambda k,t:dict(ok=True,E=(.004 if t=='A1' else 0.)/ev,G=0.,vmin=5.),lambda k,t:geom,lambda t:geom)
    assert L==[]
    want=min(r['값'],key=lambda t:(r['값'][t]['G'],r['값'][t]['E'],t))
    hole('C01_funnel_equal_G',dict(winner=r['답']['이름표'],expected=want),r['답']['이름표']!=want)
plan()
sets=list(Q.CHAIN_SETS)+['zn_step2g_mock','zn_step2h_mock']
a,d,e,f,g,h=sets
N={a:[x for x in C.NEED if 'paa1' in x or x in ('i3','paa3rr_m','zn_paa3rr_m')]}
N[d]=[x for x in C.NEED if x not in N[a]]
N[e]=Q.CHAIN_SETS[e];N[f]=Q.CHAIN_SETS[f]
N[g]=[x for x in C.MORE if not x.startswith('i3_')];N[h]=[x for x in C.MORE if x.startswith('i3_')]
seals={s:seal(s) for s in sets}
for s,ns in N.items():
    write(B/'db/inputs'/s/'FUNNEL.json',{'species':[dict(name=n,K=1 if n=='i3' else 960 if s==e else 240 if s in (f,h) else 480 if n.startswith('zn_') else 120,q=0,env='fake') for n in ns]})
known=C.sets()
assert set(known)==set(seals.values())
ref=Path(C.RAW0)
assert B in ref.resolve().parents
for nm in ['h2o_r2_smd','zn_w6_r2_smd','zn_w5_w1_r2_smd']:
    write(ref/nm/'receipt.json',{'summary':{'E':0.,'G':0.}})
def rr(n,G=0.,E=0.,bG=None,bE=None):
    gs=[G/ev,(G+.001 if bG is None else bG)/ev];es=[E/ev,(E+.001 if bE is None else bE)/ev]
    v={b+'1':{'E':es[k],'G':gs[k],'잡':'fq'} for k,b in enumerate('AB')}
    pick={'이완':{'A':['A1'],'B':['B1']},'진동':{'A':['A1'],'B':['B1']},'묶음의_최저_G':dict(zip('AB',gs)),'훑기_폭_eV':abs(gs[0]-gs[1])*ev}
    w={'줄임':cp(pick),'카드':cp(pick)}
    if n=='i3':
        w={};v={'R1':{'잡':'opt','E':0.,'G':None}}
    t=min(v,key=lambda k:(v[k]['G'],v[k]['E'],k))
    return {'종':n,'남은_잡':[],'답':dict(v[t],이름표=t),'값':v,'고른_것':w,'민_것':{},'버린_것':{}}
docs=[{'schema':'zn_funnel_read/v1','seal_sha256':seals[s],'species':[rr(n,.08 if n=='zn_paa2r_m' else 0.) for n in ns]} for s,ns in N.items()]
sh={'schema':'zn_shortlist/v1','세트':{s:[{'종':n,'합쳐서':0.,'표시':''} for n in q if n!='i3'] for s,q in N.items()}}
def row(ds,n,st=None):
    return next(r for o in ds if not st or o['seal_sha256']==seals[st] for r in o['species'] if r['종']==n)
def rd(ds=docs,s=sh):return C.read(ds,known=known,short=s)
r=rd()
ctl('C02_four_complete',r['말'],r['말'].startswith('사슬 3'))
ctl('C03_four_truncated',rd(docs[:-1])['말'],'표_eV' not in rd(docs[:-1]))
n='zn_paa4rrr_m'
dd=cp(docs);y=row(dd,n);y.update(rr(n,.06,.00,.04,.01))
base=rd(dd)
ctl('C04_lower_B_changes_verdict',base['말'],base['말'].startswith('사슬 3'))
del y['값']['B1'];y['답']=dict(y['값']['A1'],이름표='A1')
bad=rd(dd)
hole('C05_missing_B_value_summary_left',dict(before=base['말'],after=bad['말'],reported_width=bad['표_eV']['사슬 4 –COO⁻']['폭']['Zn']),bad['말'].startswith('사용자'))
dd=cp(docs);y=row(dd,n);y['버린_것']={'fq B1':'failed'};y['값'].pop('B1')
for x in y['고른_것'].values():
    x['묶음의_최저_G']['B']=None;x['훑기_폭_eV']=None
ctl('C06_marked_missing_width',rd(dd)['말'],'표_eV' not in rd(dd))
dd=cp(docs);row(dd,n).update(rr(n,.07))
xi='i3_paa4rrr_m';row(dd,xi).update(rr(xi,0.,-.051,0.,-.049))
r=rd(dd);d2=cp(dd);row(d2,xi).update(rr(xi,0.,-.049,.001,-.051))
hole('C07_tied_individual_reason',dict(reported=r['말'],other=rd(d2)['말']), 'I₃⁻ 결합' in r['말'] and 'I₃⁻ 결합' not in rd(d2)['말'])
row(dd,n).update(rr(n));ctl('C08_tie_overall_held',rd(dd)['말'],'표_eV' not in rd(dd))
s2=cp(sh);x=next(x for x in s2['세트'][g] if x['종']==n);x['합쳐서']=.09
hole('C09_shortlist_contradiction',dict(row=cp(x),flags=rd(docs,s2)['표지']),n not in rd(docs,s2)['표지'][Q.LOWER])
x['표시']=Q.LOWER;ctl('C10_flag_present',rd(docs,s2)['표지'],n in rd(docs,s2)['표지'][Q.LOWER])
dd=cp(docs);row(dd,xi).update(rr(xi,0.,0.,.08,.02))
ctl('C11_four_I_large_width',rd(dd)['두_배로_늘린_종'][xi],'표_eV' in rd(dd) and rd(dd)['두_배로_늘린_종'][xi]['폭_eV']>.05)
def gone(y):
    y.update(답=None,값={},버린_것={'opt A1':'꼴이 바뀜 (i3_away)','opt B1':'꼴이 바뀜 (i3_away)'})
    for x in y['고른_것'].values():
        x.update(진동={'A':[],'B':[]},묶음의_최저_G={'A':None,'B':None},훑기_폭_eV=None)
dd=cp(docs);gone(row(dd,xi));r=rd(dd)
ctl('C12_one_detached',r['말'],r['말'].startswith('사용자'))
for ss in (d,f):gone(row(dd,'i3_paa3rr_m',ss))
r=rd(dd);ctl('C13_both_detached',r['변화_3→4_eV'],r['말'].startswith('사슬 3'))
row(dd,xi)['버린_것']['sp B2']='failed'
ctl('C14_failure_blocks_gone',rd(dd)['말'],'표_eV' not in rd(dd))
work=B/'keep';job=n+'__A1_opt';z=work/job/job
shaout=sha(write(str(z)+'.out','mock job'))
write(work/'RUNNER.json',{'seal':seals[g]});write(z.parent/'receipt.json',{'seal_sha256':seals[g],'state':'done','out_sha256':shaout})
def keep(pos):
    write(str(z)+'_final.xyz','2\nfixture\nC 0 0 0\nC '+pos+' 0 0\n')
    return C.keep(docs,[work],B/('copy'+pos),only=[n])[n]
k1=keep('1.5')
rcpath=z.parent/'receipt.json'
in_receipt=sha(str(z)+'_final.xyz')
write(rcpath,dict(j(rcpath),final_xyz_sha256=in_receipt))
k2=keep('1.8')
hole('C15_keep_swapped_xyz_no_list',dict(output_same=k1['출력_sha256']==k2['출력_sha256'],receipt_no_longer_matches=sha(str(z)+'_final.xyz')!=in_receipt,xyz_changed=k1['파일_sha256']!=k2['파일_sha256']),k1['파일_sha256']!=k2['파일_sha256'])
write(work/'SHA256SUMS',shaout+'  '+job+'/'+job+'.out\n'+in_receipt+'  '+job+'/'+job+'_final.xyz\n')
ctl('C15b_list_rejects_wrong_xyz',False,not C.whole(str(z),shaout))
rdir=B/'reading'; cn=rdir/'zn_step2_chain_reading_test.json'
def chaincli(ds=docs,short=sh):
    fs=[write(rdir/(str(i)+'.json'),q) for i,q in enumerate(ds)]
    return cli('zn_chain','read',*fs,'--json',cn,'--shortlist',write(rdir/'short.json',short))
rc,stdout,err=chaincli()
ctl('C16_CLI',rc,rc==0 and Q.accept(cn,C.KIND)['말'].startswith('사슬 3'))
child=write(rdir/'child.json',Q.close({'ok':True},'dependent',seals,[str(cn)]))
rc,stdout,err=chaincli(short={'schema':'obsolete'})
hole('C17_stale_rejected_input',dict(rc=rc,still_valid=bool(Q.accept(cn,C.KIND))),rc==2)
rc,stdout,err=chaincli(docs[:-1])
ctl('C18_normal_incomplete_withdrawal',dict(rc=rc,retired='무효' in j(cn)),rc==3 and '무효' in j(cn))
hole('C19_parent_ignored',dict(parent_invalid='무효' in j(cn),child_accepted=Q.accept(child,'dependent')['ok']),sha(cn)!=j(child)['확정']['받은_판독'][cn.name])
rc,stdout,err=chaincli()
assert rc==0
for k in ['old','edited','seal']:
    y=j(cn)
    if k=='old':y['확정']['규칙']='legacy';y['확정']['지문']=Q.stamp(y)
    elif k=='edited':y['말']='changed'
    else:y['확정']['세트'][a]='1'*64;y['확정']['지문']=Q.stamp(y)
    try:Q.accept(None,C.KIND,doc=y)
    except Q.Refuse as ex:ctl('C20_'+k,str(ex),True)
    else:raise AssertionError(k)
