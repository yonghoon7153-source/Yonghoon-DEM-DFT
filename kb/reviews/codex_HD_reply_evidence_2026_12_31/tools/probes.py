"""HD / pinned software, entirely synthetic response data.
Only the 2a..2f input identities/species and pre-announced widths are real.
This module NEVER calls a calculator, runs a job or reads a binder output.
Each check is a fingerprint of observed behaviour, not an assertion that it is desirable.
"""
from pathlib import Path
import sys, os, re, contextlib, io, runpy, json, tempfile, hashlib, math, copy
from unittest.mock import patch
D=Path(__file__).resolve().parents[1]
R=D/'snapshot'
T=R/'tools/zn'
sys.path.insert(0,str(T))
sys.modules["pyscf"]=None
VBASE=R/'kb/reviews/claude_HD_repro_2026_12_30'
out={}
def log(key,data,test):
    if not test:
        raise AssertionError((key,data))
    out[key]=data
def put(path,obj):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes((json.dumps(obj,ensure_ascii=False,indent=1,allow_nan=False)+'\n').encode('utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def records():
    with contextlib.redirect_stdout(io.StringIO()) as f:
        g=runpy.run_path(str(VBASE/'judges.py'))
    assert f.getvalue()==(VBASE/'judges.out').read_text(encoding='utf-8')
    return g
def chain():
    g=records()
    C,Rk,W=g['C'],g['R'],g['W']
    A=C.sets()
    val={v[0][8]:(k,v[1]) for k,v in A.items() if re.match(r'zn_step2[a-f]_',v[0])}
    assert set(val)==set('abcdef')
    def rows(letters):
        base={r["종"]:r for a in g['world'](g['CALM']) for r in a['species']}
        docs=[]
        for k in letters:
            h,nn=val[k]
            rr=[]
            for n in nn:
                r=copy.deepcopy(base[n])
                if n=='zn_paa3rr_m':r.update(g['wid'](.07))
                if k in 'bc':r['고른_것'].pop('카드',None)
                if r['답']:r['답']['잡']='fq'
                rr.append(r)
            docs.append({'schema':'zn_funnel_read/v1','seal_sha256':h,'species':rr})
        return docs
    def row(docs,letter,n):
        return next(r for d in docs if d['seal_sha256']==val[letter][0] for r in d['species'] if r['종']==n)
    def evidence(docs,water=None):
        d=C.read(docs,A,W if water is None else water)
        return {'status':d['말'].split(' —')[0], 'table':'표_eV' in d,'n_double':len(d.get('두_배로_늘린_종',{})), 'visible':any('ΔE' in x for x in C.show(d))}
    yes='사슬 3 으로 굳힌다'
    for key,letters,fixed,show in [('C00_all','adef',True,True),('C01_without_mandatory_2f','ade',True,True),
            ('C02_without_mandatory_2e','adf',False,True),('C03_missing_species','ae',False,False),
            ('C04_only_small_runs','abc',False,True)]:
        d=evidence(rows(letters));log(key,d,(d['status']==yes)==fixed and d['table']==d['visible']==show)
    docs=rows('adef')
    docs[-1]['species'].pop()
    t=evidence(docs);log('C05_partial_2f',t,t['status']==yes and t['n_double']==4)
    # A full dose of starts under the new rule alone does not meet the requirement to pool both sets.
    d=rows('adef')
    d[1]['species']=[r for r in d[1]['species'] if not r['종'].startswith('i3_')]
    t=evidence(d);log('C06_I3_old_rows_absent',t,t['status']==yes and t['n_double']==1)
    d=rows('adef')
    n='i3_paa3rr_h'; row(d,'f',n)['답']['G']+=0.1/C.EV
    row(d,'d',n).update(g['wid'](None))
    t=evidence(d); who=C.merge(d,A)[0][n]
    log('C07_selected_old_lacks_width',{'result':t,'selected_old':who['봉인']==val['d'][0],'width_from_new':who['폭']},t['status']==yes and who['봉인']==val['d'][0] and who['폭'] is not None)
    d=rows('adef')
    n2='zn_paa2r_m'
    row(d,'d',n2)['고른_것']['줄임']['훑기_폭_eV']=.20
    t=evidence(d);log('C08_reduced_wide_card_narrow',t,t['status']==yes)
    for tag,v in [('negative',-.01),('boolean',False),('missing',None)]:
        d=rows('adef');row(d,'d',n2).update(g['wid'](v))
        t=evidence(d);log('C09_width_'+tag,t,(t['status']==yes)==(v is not None) and t['table'])
    bad=rows('adef');row(bad,'d',n2)['답']['G']=math.nan
    try:evidence(bad)
    except C.Refuse as err:log('C10_nonfinite_species_refused','refused', '수가 아니다' in str(err))
    else:raise AssertionError('nonfinite accepted')
    d=rows('adef')
    row(d,'d',n2)['답']['G']+=.5/C.EV
    ctrl=evidence(d)
    ww={**W,'w6':(W['w6'][0],math.nan)}
    t=evidence(d,ww);log('C11_bad_water_G_masks_change',{'finite':ctrl,'nan':t},ctrl['status'].startswith('사슬 4') and t['status']==yes)
    d=rows('adef')
    for letter in 'df':
        for n3 in ('i3_paa2r_h','i3_paa3rr_h'):
            row(d,letter,n3).update({'답':None,'버린_것':{'opt A1':'꼴이 바뀜 (i3_away)'}},**g['wid'](None))
    t=evidence(d);log('C12_both_away',t,t['status']==yes)
    # A failed re-read leaves the earlier ready file available to the receiving tool.
    with tempfile.TemporaryDirectory() as tmp, patch.object(C,'water',return_value=W):
        f=Path(tmp)/'decision.json'
        def invoke(docs):
            paths=[]
            for i,d in enumerate(docs):
                p=Path(tmp)/(str(i)+'.json');put(p,d);paths.append(str(p))
            with contextlib.redirect_stdout(io.StringIO()) as buf,patch.object(sys,'argv',['chain','read',*paths,'--json',str(f)]):
                rc=C.main()
            return [rc,'ΔE' in buf.getvalue()]
        full=invoke(rows('adef'));old=sha(f)
        pending=rows('adef');row(pending,'f','i3_paa2r_h')['남은_잡']=['A2 진동']
        wait=invoke(pending);same=old==sha(f)
        accepted=Rk.fixed(str(f)) is None
        log('C13_stale_cli_chain_to_rank',{'full_rc_table':full,'pending_rc_table':wait,'same_old_file':same,'accepted_by_rank':accepted},full==[0,True] and wait==[0,False] and same and accepted)
        put(f,{'말':yes+' — earlier experiment','안_끝난_종':['pending']})
        log('C14_text_only_gate','accepted',Rk.fixed(str(f)) is None)
    # Changing only the argument order of 2d and 2f can select a different E when G ties.
    d=rows('adef');row(d,'f','i3_paa3rr_h')['답']['E']+=.2/C.EV
    ss=[evidence(seq)['status'] for seq in (d,list(reversed(d)))]
    log("C15_exact_G_tie_order",ss,ss[0]==yes and ss[1].startswith('사슬 4'))
    # No real values enter this table, labels use the two original preregistered controls.
    return out
def rank():
    g=records()
    Z,V,but,acid,ion=g['R'],g['V'],g['but'],g['ACID'],g['ION']
    E=Z.P.EV
    def result(v,pair=acid):
        q=Z.judge(v)
        y=next(i for i in q['순서'] if (i['앞'],i['뒤'])==pair)
        return y['말'].split(' —')[0], (' —' in y['말'])
    def confirm(v,ligand='paa3rr_h',width=.01,sign=-1):
        return {**v,ligand+'_w4_out1':dict.fromkeys(Z.K,0.0)|{'G':sign*.15/E,'폭':width},'pvdf_w4_out1':dict.fromkeys(Z.K,0.0)|{'폭':width}}
    v=V(bias=.60,coo=-.30)
    a,b=[result(confirm(x,'paa3rr_m'),ion) for x in [v,but(v,'so4_w5_out1',폭=.70)]]
    log('R01_sulfate_narrow_to_broad',[a,b],a[0]=='갈리지 않는다' and b==('앞이 낫다',False))
    m=confirm(but(V(other=.01),'zn_paa3mm_h',폭=.40)); b=result(m)
    log('R02_ignored_mm',b,b==('앞이 낫다',False))
    for tag,w in [('broad',.9),('missing',None)]:
        b=result(g['five'](-.10,w)); log('R03_sixth_'+tag,b,b==('앞이 낫다',False))
    v=V(coo=.55,pvdf=.35)
    b=result(confirm(v,'paa3rr_m',sign=1),ion)
    log('R04_reverse_mixed_gap_inside_048',b,b==('뒤가 낫다',False))
    v=V(coo=-.19,pvdf=.35)
    v['zn_paa3rr_m']['반지름E']+=.27/E
    b=result(confirm(v,'paa3rr_m'),ion)
    log('R05_separate_passes_joint_reverses',{'individual':b,'combined_sign_changes':True,'scope':'only if both effects co-occur, not a validated correction'},b==('앞이 낫다',False) and -.54+.27+Z.DELTA>0)
    v=confirm(V())
    v['zn_paa3rr_h']['폭']=.12
    b=result(v)
    log('R06_no_doubling_proof',b,b==('앞이 낫다',False))
    v=confirm(V());v['pvdf_w5']['폭']=None
    log('R07_missing_main_width',result(v),result(v)[0]=='아직')
    # Trace a failed/non-primary row through values. Only known() is replaced, to avoid any real raw reference.
    other=confirm(V())
    def raw(n,d):
        return {'종':n,'답':{'E':d['E'],'G':d['G'],'폭':d['폭']},'덧잡':{'rz':{'E':d['반지름E']},'hy':{'E':d['혼성E']}},'남은_잡':[],'버린_것':{}}
    st={'종':[raw(n,other[n]) for n in ('w6','h2o','w5_out1')]}
    temp=[raw(n,x) for n,x in other.items() if n not in ('w6','h2o','w5_out1')]
    def reconstructed():
        with patch.object(Z.B,'known',return_value={'w6':other['w6'],'coo':dict.fromkeys(Z.K,0.)|{'폭':.01}}):
            return Z.values(st,{'종':temp})
    assert result(reconstructed())==('앞이 낫다',False)
    pv=next(r for r in temp if r['종']=='pvdf_w5')
    pv.update(답=None,덧잡={})
    for tag,reason in [('freq','허수 모드'),('other_coordination','꼴이 바뀜 (w4o1_F1)'),('failed','미수렴')]:
        pv['버린_것']={'fq A1' if tag=='freq' else 'opt A1':reason}
        y=reconstructed()
        b=Z.table(y)['PVDF']
        log('R08_falloff_'+tag,{'marked_fallen':bool(b.get('떨어짐')),'order':result(y)},b.get('떨어짐')==['pvdf'])
    pv['남은_잡']=['A1 진동']
    log('R09_incomplete_excluded',result(reconstructed()),result(reconstructed())[0]=='아직')
    for q in (False,-.5):
        v=but(confirm(V()),'pvdf_w5',폭=q)
        log('R10_width_'+str(q),result(v),result(v)==('앞이 낫다',False))
    return out

def iodine():
    import zn_iodine as I
    # Real geometry reader, original isolated starting geometry, plus a synthetic displaced iodine.
    start=R/'db/inputs/zn_binder_cluster_2026_12_23/starts/pvdf3.xyz'
    fragment=I.read_xyz(str(start));pos=max(fragment,key=lambda t:t[1][0])[1]
    def at(shift):
        return fragment+[('I',[pos[0]+shift+d,*pos[1:]]) for d in (0.,2.7)]
    geom=at(4.99);facts=I.facts(geom);dist=min(facts['닿은_원자_Å'].values())
    log('I00_geometry_cut',{'4.99':I.shape(geom),'5.01':I.shape(at(5.01)),'nearest':dist}, I.shape(geom)=='i2' and I.shape(at(5.01))=='i2_away' and abs(dist-4.99)<.001)
    # Construct the actual type "given" extra results. Failed s8 is soft in zn_strip.py.
    def given(ok):
        spec={'name':'pvdf','받은_값':{'E':0.,'G':0.,'폭':.01},**I.spec('pvdf')}
        obj=object.__new__(I.Iodine);obj.look='fixture';obj.start=lambda *args:fragment
        obj.row=lambda ss,k,tag:{'ok':k!='s8' or ok,'E':0.,'why':[] if k!='s8' or ok else ['SMD18 failed']}
        return obj.plan(spec)
    more=given(False);assert more[0]==[]
    assert more[1]['덧잡']['s8']['됨'] is False
    def rw(n,E=0.,G=0.,info=None,wide=.01):
        return {'종':n,'남은_잡':[],'고른_것':{},'버린_것':{},'답':{'E':E,'G':G,'폭':wide,'요오드':info},'덧잡':{'hy':{'E':E,'됨':True,'까닭':''},'gs':{'E':E,'됨':True,'까닭':''}}}
    def doc(ok=True,info=facts,sgn=1.,wide=.01):
        ref={**given(ok)[1],'남은_잡':[]}
        return {'종':[ref,rw('i2'),rw('i2_pvdf',sgn*.4/I.EV,sgn*.4/I.EV,info,wide)]}
    def statement(r):return next(t['말'] for t in r['토막'] if t['X']=='i2' and t['토막']=='pvdf')
    # Redirect only the earlier isolated iodine reference into a temporary directory containing synthetic data.
    with tempfile.TemporaryDirectory() as tmp,patch.object(I,'RAW_I2','old/i2.xyz'),patch.object(I,'RAW_I3','old3/i3.xyz'),patch.object(I.P,'REPO',tmp):
        prev=Path(tmp)/'old/receipt.json'
        put(prev,{'summary':{'E':0.}})
        def read(d):return I.judge(I.values([d]))
        bad,good=read(doc(False)),read(doc())
        log('I01_SMD18_failure',{'plan_no_pending':more[0]==[],'s8_status':more[1]['덧잡']['s8']['됨'],'reported':statement(bad),'success_control':statement(good),'missing_from_delta_map':'pvdf' not in bad['SMD18_차_eV']},statement(bad)==statement(good)=='밀려난다' and 'pvdf' not in bad['SMD18_차_eV'])
        log('I02_missing_geometry',statement(read(doc(info=None))),statement(read(doc(info=None)))=='밀려난다')
        log('I03_width_None',statement(read(doc(wide=None))),statement(read(doc(wide=None)))=='아직')
        red=doc();red['종'][-1]['고른_것']={'카드':{'훑기_폭_eV':None},'줄임':{'훑기_폭_eV':.01}}
        log('I04_one_selection_width_absent',statement(read(red)),statement(read(red))=='밀려난다')
        log('I05_warning_bound',statement(read(doc(False,sgn=-1))),statement(read(doc(False,sgn=-1)))=='붙는다')
        log('I06_valid_input_width_invalid',statement(read(doc(wide=-.1))),statement(read(doc(wide=-.1)))=='밀려난다')
        v=I.values([doc()]);v['i2']['혼성E']=float('nan')
        try:I.judge(v)
        except I.Refuse:log('I07_nan_control','refused',True)
        else:raise AssertionError('NaN was accepted')
        put(prev,{'summary':{'E':.01/I.EV}})
        z=read(doc());warn=any("멈추고" in line for line in I.show(z))
        log('I08_reference_stop_only_warning',{'warning':warn,'verdict':statement(z)},warn and statement(z)=='밀려난다')
        # Read CLI control path with mock returned records only. No cluster or quantum code.
        root=Path(tmp)/'zn_step6b_2099_12_31';put(root/'FUNNEL.json',{'없는_종':{}})
        to=Path(tmp)/'answers.json'
        with patch.object(sys,'argv',['iodine','read',str(root),'--work',tmp,'--json',str(to)]),patch.object(I.F,'read',return_value=(doc()['종'],'a'*64)),patch.object(I.P,'lines',return_value=[]),contextlib.redirect_stdout(io.StringIO()):
            rc=I.main()
        log('I09_mock_reader_reference_stop_cli',{'exit':rc,'wrote':to.is_file()},rc==0 and to.is_file())
        z2=doc();z2['종'][-1]['버린_것']={'opt B2':'✗ 요오드가 갈라짐'}
        put(prev,{'summary':{'E':0.}})
        log('I10_split_in_losers',statement(read(z2)),statement(read(z2))=='밀려난다')
        lost={'종':'i2_pvdf','답':None,'버린_것':{'opt A1':'꼴이 바뀜 (i2_away)','opt B1':'✗ 요오드가 갈라짐'},'남은_잡':[]}
        log('I11_mixed_reject_control',I.one(lost)['없음'],I.one(lost)['없음']=='손으로')
    # No inference of actual chemistry from these routing labels.
    fake=object.__new__(I.Iodine)
    route={}
    for n in ('pvdf','zn_paa3rr_m','i2_pvdf','i2_zn_paa3rr_m'):
        sp={'name':n,**I.spec(n)}
        route[n]={k:fake.job(sp,k,'R1')['env'] for k in sp['extra'] if k!='gs'}
    log('I12_auxiliary_job_env',route,route['pvdf']['hy']=='smd' and route['i2_pvdf']['hy']=='smd18')
    return out
def esp():
    import zn_esp as E
    e1,e2=E.ASK
    assert e1[0]=='paa_h' and e2[0]=='pvdf'
    def raw(name,k,x=None):
        m,b,s=E.HOW[k];g=name.split('__')[0];site=dict(E.ASK)[g]
        return {'이름':name,'범함수':m,'기저':b,'등치면':s,'전하':0,'V_s,min':x if x is not None else -9.,'V_s,max':20.,'자리':({site:{'min':[[x,0]]}} if x is not None else {}),'등뼈':'test','쌍극자_D':1.,'점':2,'맞춤의_어긋남_최대':0.}
    def tbl(k,a,b):return E.table({g:raw(g,k,x) for g,x in zip(('paa_h','pvdf'),(a,b))})
    base={k:tbl(k,-10.,-22.) for k in E.HOW}
    win='pvdf 쪽이 더 음이다'
    assert E.order(base,*E.ASK)[0]==win
    log('E00_single_conformer',win,base['main']['pvdf']['배좌']==1)
    for k in ('iso','hybrid'):
        t={**base,k:tbl(k,-14.,-14.)}
        words=[E.order(t,*a)[0] for a in (E.ASK,E.ASK[::-1])]
        log('E01_tie_'+k,words,words[0]==win and words[1]=='순서를 말하지 않는다')
        t={**base,k:tbl(k,-30.,-13.)}
        log('E02_reversal_'+k,E.order(t,*E.ASK)[0],E.order(t,*E.ASK)[0]=='순서를 말하지 않는다')
        t={**base,k:tbl(k,math.nan,-13.)}
        log('E03_missing_finite_'+k,E.order(t,*E.ASK)[0],E.order(t,*E.ASK)[0]==win)
    with tempfile.TemporaryDirectory() as td:
        d=Path(td); pick={'토막':{}}
        for n,x in [('paa_h',-10.),('paa_h__rr_B2',None),('pvdf',-22.)]:
            g=n.split('__')[0]
            rec=pick['토막'].setdefault(g,{'전하':0,'배좌':{}})
            f=d/(n+'.xyz')
            ref=R/'db/inputs/zn_binder_cluster_2026_12_23/starts'/('pvdf3.xyz' if g=='pvdf' else 'paa3_rr.xyz')
            f.write_bytes(ref.read_bytes());rec['배좌'][n]={'파일_sha256':sha(f)}
            for k in E.needs(g,n,rec):put(d/k/(n+'.json'),raw(n,k,x))
        put(d/'PICK.json',pick)
        result=E.gather([td]);t=result['표'][e1[0]];present=t['자리'][e1[1]]['낮은']['보인_배좌']
        log('E04_missing_site_gather',{'n':t['배좌'],'visible':present,'reported':result['순서']['말']},present==1 and t['배좌']==2 and result['순서']['말']==win)
        # Swap one site file to a new XYZ of same element count, update only the structure list.
        f=d/'paa_h.xyz';ls=f.read_text().splitlines()
        a=ls[-1].split();a[1]=str(float(a[1])+.05);ls[-1]=' '.join(a);f.write_bytes(('\n'.join(ls)+'\n').encode())
        pick['토막']['paa_h']['배좌']['paa_h']['파일_sha256']=sha(f);put(d/'PICK.json',pick)
        with patch.object(E,'density',side_effect=AssertionError('No DFT allowed')):
            reused=E.run(td,say=lambda *a,**k:None)
        z=E.gather([td]);log('E05_old_JSON_new_XYZ',{'reused':reused,'unchanged':z['순서']==result['순서']},reused and z['순서']==result['순서'])
        put(d/'main/paa_h__rr_B2.json',raw('paa_h__rr_B2','main',10.04))
        hit=E.gather([td])['벌어진_것']
        log('E06_unrounded_width_20.04_no_hold',hit,not hit)
        # Stop with the earlier readout still on disk.
        target=d/'result.json'
        def cli():
            with contextlib.redirect_stdout(io.StringIO()) as b,patch.object(sys,'argv',['esp','read',td,'--json',str(target)]):
                rc=E.main()
            return rc,('순서:' in b.getvalue())
        rc,has=cli();assert rc==0
        old=sha(target)
        put(d/'main/paa_h__rr_B2.json',raw('paa_h__rr_B2','main',10.2))
        rc,has=cli()
        log('E07_broad_stop_keeps_old_cli',{'rc':rc,'printed_order':has,'prior_on_disk':target.exists() and sha(target)==old},rc==1 and has and sha(target)==old)
    return out
if __name__=='__main__':
    s=sys.argv[1]
    result=globals()[s]()
    put(D/'out'/('negative_'+s+'.json'),{'synthetic_only':True,'checks':len(result),'observations':result})
    print(s,len(result),'observations reproduced')
