"""Read the actual 171-start set with the repository's fake_red output generator.
All energies, modes, spins and receipts are SYNTHETIC. No ORCA or g-xTB.
Usage: python -B tools/probes.py out. Writes only to out and a disposable local folder.
A successful assertion in a negative probe records observed behavior at the reviewed pin.
"""
from pathlib import Path
import sys,os,math,io,contextlib,copy,re,json,tempfile,subprocess
if not __debug__: raise RuntimeError("run without -O")
base=Path(__file__).resolve().parents[1]
root=base/'snapshot'
sys.path.insert(0,str(root/'tools/sib'))
import red_orca as r, fake_red as fake
src=root/'db/inputs/sib_reduction_2026_12_30'
out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def store(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def writetxt(p,t):p.write_text(t,encoding='utf-8',newline='\n')
def spin(s,j):
    return [float(i==j) for i in range(len(s['atoms']))]
def mockplan(s,x):
    id=x['id'];n=s['name']; k=x['kind']; bond=x['bond']
    if k=='z':
        return dict(E=(-(r.RULE['g0_ref']+r.RULE['g0'][n[3:]])/r.EV if x['q']==-1 else 0.0))
    index=int(re.search('__.[0-9]+',id)[0][3:])
    b=-35.0-{'na_fec':1.5,'li_fec':6,'na_emc':2.0}.get(n,0.0)
    off={'p':0,'b':b,'o':b-4,'t':b+6+(0 if bond in ('e1','f6') else 6)}[k]+3*(index-1)
    c={'E':off/r.KCAL,'스핀':spin(s,s['carbonyl'][1] if s['carbonyl'] else s['mol'][0])}
    if k=='b': c['수준']={'lam':(40-off)/r.KCAL}
    if k=='t': c['떨림']=s['bonds'][bond][:2]
    return c
def mkpath(name,suffix):
    return w/name/(name+suffix)
def fakejob(run,x,lv,c=None,transform=None):
    name,inp=run.text(x,lv)
    d=w/name;d.mkdir(exist_ok=True)
    fin=mkpath(name,'.inp'); fout=mkpath(name,'.out')
    writetxt(fin,inp)
    cfg=copy.deepcopy(config[x['id']])
    if c:cfg.update(c)
    store(plan,{name:cfg})
    buff=io.StringIO()
    old=sys.argv
    try:
        sys.argv=[fake.__file__,str(fin)]
        with contextlib.redirect_stdout(buff):rc=fake.main()
    finally:sys.argv=old
    raw=buff.getvalue()
    if transform:raw=transform(raw)
    writetxt(fout,raw)
    rec=dict(schema='sib_red_receipt/v1',job=name,state='done',rc=rc,out_sha256=r.sha(fout),core_sha256=r.Z.sha_text(inp))
    store(d/'receipt.json',rec)
    run.memo.pop(name,None)
    row=run.read(x,lv,rec)
    if row['ok'] and lv in r.OPTS:
        parsed=r.Z.parse_out(raw);writetxt(mkpath(name,'_final.xyz'),r.xyz_text(parsed['geom'] or parsed['geom_last'],name))
    rec.update(state='done' if row['ok'] else 'failed',code=row['code'],why=row['why'] or None,summary={k:v for k,v in row.items() if k not in ('code','why')})
    store(d/'receipt.json',rec)
    return row
def read():return r.Run(str(src),str(w),look='read')
def cli(name):
    f=temp/(name+'.json')
    env=os.environ.copy();env.update(PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1")
    y=subprocess.run([sys.executable,'-B',str(root/'tools/sib/red_orca.py'),'read',str(src),'--work',str(w),'--json',str(f)],
                     capture_output=True,encoding='utf-8',env=env,timeout=120)
    assert y.returncode==0,y.stderr
    keep=[line for line in y.stdout.splitlines() if ('na_ec ↔ na_fec:' in line or '· 다 끝난' in line or '· 기준 계산' in line or '속껍질' in line or '1 단계의 짝' in line)]
    return load(f),dict(rc=y.returncode,text=keep)
def summ(A):
    return dict(left=sum(A['남은_잡'].values()),gates={k:g['ok'] for k,g in A['게이트'].items()},
        ref={k:[v['ok'],len(v['짝'])] for k,v in A['게이트'].get('G2',{}).get('값',{}).items()},
        pair=A['짝'].get('na_ec ↔ na_fec'),basis_includes_na_ec_b='na_ec b' in A['게이트'].get('속껍질',{}).get('값',{}))
@contextlib.contextmanager
def undo(names):
    dirs=[w/n for n in names];data={p:p.read_bytes() for d in dirs for p in d.glob('*')}
    try:yield
    finally:
        for d in dirs:
            for p in d.glob('*'):
                if p not in data:p.unlink()
        for p,b in data.items():p.write_bytes(b)
def job(n,change=None,transform=None):
    id,lv=n.rsplit('.',1)
    return fakejob(read(),xmap[id],lv,change,transform)
def lev(n,d):
    id,lv=n.rsplit('.',1);return job(n,{'수준':{lv:d/r.EV}})
def bad_receipts(R):
    return sorted(n for n in R if not R[n]['ok'])
def record(label,d):
    reports[label]=d
    print(label,json.dumps(d,ensure_ascii=False)[:470],flush=True)
reports={}
with tempfile.TemporaryDirectory(dir=out,prefix='.mock_') as dirname:
    temp=Path(dirname);w=temp/'w';w.mkdir();plan=temp/'plan.json'
    os.environ.pop('FAKE_RED_LOG',None);os.environ['FAKE_RED']=str(plan)
    run=read();xmap={x['id']:x for x in run.doc['starts']}
    config={k:mockplan(run.sp[x['species']],x) for k,x in xmap.items()}
    jobs={}
    for s in run.sp.values():
        for phase in range(4):
            tasks=run.plan(s)
            if not tasks:break
            for x,lv in tasks:
                name=x['id']+'.'+lv
                assert name not in jobs,name
                jobs[name]=fakejob(run,x,lv)
        assert not run.plan(s)
    A,meta=cli('control');ctrl=summ(A)
    record('C0_control',dict(sealed=run.seal,n_starts=len(config),n_mock_outputs=len(jobs),failed=bad_receipts(jobs),**ctrl,cli=meta))
    assert len(config)==171 and ctrl['left']==0 and all(ctrl['gates'].values()) and len(ctrl['gates'])==6 and ctrl['ref']['m']==[True,6] and ctrl['pair']['판정']=='가르지 못한다'
    # Inconsistent reference masked by a two-functional mean.
    nm=['na_fec__b1.m','na_fec__t1_e1.m','na_fec__b1.mg','na_fec__t1_e1.mg','na_fec__b1.vg']
    with undo(nm):
        for name in nm[:-1]:assert lev(name,-.24)['ok']
        I,meta=cli('G2_m_failed')
        sh=summ(I)
        record('A1_rejected_m_used',dict(**sh,cli=meta))
        assert sh['ref']['m']==[False,6] and sh['ref']['v']==[True,6] and sh['gates']['G2'] and sh['pair']['판정']=='뒤가 먼저'
        assert lev(nm[-1],.24)['ok']
        J,meta=cli('G2_both_failed')
        sh=summ(J)
        record('A2_both_failed',dict(**sh,cli=meta))
        assert not sh['gates']['G2'] and sh['pair']['판정']=='뒤가 먼저'
    name='na_ec__b1.vf'
    with undo([name]):
        row=job(name,{'스핀':spin(run.sp['na_ec'],0)})
        sh=summ(r.analyse(read()))
        record('A3_core_false_clear',dict(basis_failure=row['code'],**sh))
        assert row['code']=='state' and sh['gates']['속껍질'] and not sh['basis_includes_na_ec_b'] and sh['left']==0 and sh['pair']['main'] is not None
    with undo([name]):
        assert lev(name,.1)['ok'];sh=summ(r.analyse(read()))
        record('A4_core_explicit_red_pair_unchanged',sh)
        assert not sh['gates']['속껍질'] and sh['pair']==ctrl['pair']
    # All requested CC inputs exist, but software classifies an SCF failure as a discarded candidate.
    nm=['na_ec__t1_e1.x4','na_fec__b1.x4','na_emc__b1.x4','na_emc__t1_e1.x4']
    with undo(nm):
        drops=[job(n,{'모드':'scf'})['code'] for n in nm]
        sh=summ(r.analyse(read()))
        record('A5_empty_reference',dict(dropped=drops,**sh))
        assert sh['ref']=={'v':[True,0],'m':[True,0]} and sh['gates']['G2'] and sh['left']==0
    with undo(['g0_fec__ze1.z','g0_fec__ze2.z']):
        for n in ['g0_fec__ze1.z','g0_fec__ze2.z']:lev(n,.20)
        sh=summ(r.analyse(read()))
        record('A6_G0_red_pair_unchanged',sh);assert not sh['gates']['G0'] and sh['pair']==ctrl['pair']
    # Same real start, arm spin on Na vs a pure H-H mock mode with zero projection on every tracked heavy bond.
    n='na_ec__t1_c1.t'
    with undo([n]):
        row=job(n,{'떨림':[7,8],'스핀':spin(run.sp['na_ec'],0)})
        record('B1_H_only_Na_spin_t',dict(state=row['state'],ok=row['ok'],spin=row['꼴']['금속_스핀'],warning=row.get('말')))
        assert row['ok'] and row['state']=='t:c1'
    n='na_fec__t1_f.t'
    assert jobs[n]['state']=='t:f' and 'c2' in jobs[n]['꼴']['끊김']
    record('B2_FEC_t_crosscut',dict(state=jobs[n]['state'],extra_geometry_flags=jobs[n]['꼴']['끊김'],ok=jobs[n]['ok']))
    with undo(['na_ec__b1.g']):
        row=job('na_ec__b1.g',{'스핀':spin(run.sp['na_ec'],10)})
        record('B3_H_spin_b',dict(ok=row['ok'],state=row['state'],mol=row['꼴']['분자_스핀']))
        assert row['state']=='b'
    def changed_geom(id,i,vector):
        a=r.read_xyz(str(src/'starts'/(id+'.xyz')))
        a[i][1][:]=vector
        f=temp/(id+'_modified.xyz');writetxt(f,r.xyz_text(a));return str(f)
    with undo(['na3_pf6_2__p1.g']):
        fn=changed_geom('na3_pf6_2__p1',1,[30,30,30]);row=job('na3_pf6_2__p1.g',{'꼴':fn})
        sh=summ(r.analyse(read()))
        record('B4_Na2_outside_contact',dict(state=row['state'],G5=sh['gates']['G5'],seen=row['꼴']['금속_이웃']))
        assert row['ok'] and sh['gates']['G5']
    # Explicitly stretch an unindexed C-F in each of the bare G0 molecules.
    for key in ['dfdmc','tfdmc']:
        species='g0_'+key;id=species+'__ze1';s=run.sp[species];ix=next(i for i,e in enumerate(s['atoms']) if e=='F' and all(i not in v[:2] for v in s['bonds'].values()))
        with undo([id+'.z']):
            fn=changed_geom(id,ix,[30,30,30]);row=job(id+'.z',{'꼴':fn,'E':config[id]['E']-.001/r.EV})
            G=r.analyse(read())['게이트']['G0']
            record('B5_detached_'+key,dict(ignored_atom_0based=ix,state=row['state'],G0=G['ok'],included_in_G0=abs(G['값'][key]-r.RULE['g0'][key]-.001)<1e-5))
            assert row['state']=='z' and G['ok'] and abs(G['값'][key]-r.RULE['g0'][key]-.001)<1e-5
    # Same receipt mechanism and stored input. Only output text or the materialized parent changes.
    trials=[
        ('C1_missing_Epsilon','na_ec__p1.v',None,lambda t:re.sub(r'^  Epsilon +\.\.\. +[0-9.]+$','',t,flags=re.M)),
        ('C2_G0_missing_solvent','g0_fec__ze1.z',{'모드':'nosolv'},None),
        ('C3_no_CC_spin','na_ec__b1.c3',{'모드':'nospin'},None),
        ('C4_different_thermo','na_ec__p1.g',None,lambda t:t.replace('298.15K','500.00K').replace('...     True','...     False')),
        ('C5_mixed_run','na_ec__p1.v',None,lambda t:t+'\nProgram Version 6.1.1\nFINAL SINGLE POINT ENERGY -101.5000000000\n'),
        ('C6_different_echo','na_ec__p1.v',None,lambda t:t.replace('wB97X-V','B3LYP'))]
    for key,n,c,tr in trials:
        with undo([n]):
            row=job(n,c,tr)
            record(key,dict(accepted=row['ok'],eps=row.get('eps'),picked_appended_energy=(row['E']==-101.5 if key.startswith('C5') else None)))
            assert row['ok']
            if key.startswith('C1'): assert row['eps'] is None
            if key.startswith('C5'): assert row['E']==-101.5
    # Parent final xyz changed after optimization but before downstream single points. Recreate all derived inputs.
    nm=[n for n in jobs if n.startswith('na_ec__b1.')]
    with undo(nm):
        f=mkpath('na_ec__b1.g','_final.xyz');a=r.read_xyz(str(f));a[0][1][0]+=4.;writetxt(f,r.xyz_text(a))
        for n in nm:
            if not n.endswith('.g'): assert job(n)['ok']
        sh=summ(r.analyse(read()))
        record('C7_final_xyz_changed_before_SP',dict(reread_complete=sh['left']==0,all_gates_ok=all(sh['gates'].values()),n_dependent=len(nm)-1))
        assert sh['left']==0 and all(sh['gates'].values())
    # If G3 fails, the same slot is still returned. Keep synthetic data isolated.
    nm=['li_fec__b1.v','li_fec__b1.m','li_fec__b1.vf','li_fec__t1_e1.v','li_fec__t1_e1.m','li_fec__t1_e1.vf']
    with undo(nm):
        for n in nm:lev(n,.36)
        sh=summ(r.analyse(read()))
        record('A7_Li_gate_red',sh)
        assert not sh['gates']['G3 FEC ↔ EC (Li)'] and sh['pair']==ctrl['pair']
    # Atom positions in the parent's p state outside the threshold, via a simulated completed optimization.
    with undo(['na_ec__p1.g']):
        fn=changed_geom('na_ec__p1',0,[30,30,30])
        row=job('na_ec__p1.g',{'꼴':fn})
        # At this point the reader should also reject the stale single-point inputs. Regenerate them.
        nms=[n for n in jobs if n.startswith('na_ec__p1.') and n!='na_ec__p1.g']
        with undo(nms):
            for n in nms:assert job(n)['ok']
            sh=summ(r.analyse(read()));record('A8_G5_invalid_structure_retained',sh)
            assert not sh['gates']['G5'] and sh['left']==0 and sh['pair']['main'] is not None
    # Missing levels: distinguish intentional sampling from a full 2x3x2x2 test.
    record('D0_factorial',dict(tested=len(r.COMBO),claimed=2*3*2*2,lv=sorted(set(z[0] for z in r.COMBO)),missing=['M06-2X @10','M06-2X @65']))
    assert len(r.COMBO)==16
    nm=['na_ec__b2.g','na_ec__b2.v','na_ec__b2.m']
    with undo(nm):
        job(nm[0],{'E':-34.5/r.KCAL})
        todo=[(x['id'],lv) for x,lv in read().plan(run.sp['na_ec'])]
        assert sorted(todo)==[('na_ec__b2','m'),('na_ec__b2','v')]
        for n in nm[1:]:assert job(n,{'E':-37./r.KCAL})['ok']
        H=r.analyse(read());tt=H['상태']['na_ec'];winner=r.low(tt['b'],'v')[1]
        v=next(iter(H['전위']['na_ec'].values()))
        record('D1_mixed_b',dict(refined_winner=winner['id'],no_lambda=winner['lam'] is None,lam_source=tt['b'][0]['id'],winner_keys=sorted(winner.keys()),lam_used=v['lam_in'] is not None,all_gates_ok=all(s['ok'] for s in H['게이트'].values())))
        assert winner['id']=='na_ec__b2' and winner['lam'] is None and v['lam_in'] is not None
    # The selected transition changes at the refined level. Its CC reference was never requested.
    nm=['na_fec__t1_f.v','na_fec__t1_f.m','na_fec__t1_f.vf']
    with undo(nm):
        for n in nm:assert lev(n,-.32)['ok']
        H=r.analyse(read());v=next(iter(H['전위']['na_fec'].values()));chosen=H['상태']['na_fec']['t:f'][0]
        record('D2_TS_ref_mismatch',dict(winner=v['결합'],CC_for_this_TS='c3' in chosen,G2=H['게이트']['G2']['ok']))
        assert v['결합']=='f' and 'c3' not in chosen and H['게이트']['G2']['ok']
    # Salt path: a nominal o start can close into an intact anion-centred radical.
    nm=['na2_pf6__o1_f6.g']
    names=[nm[0]]+['na2_pf6__o1_f6.'+lv for lv in ('v','m','vf','v10','v65','lam')]
    with undo(names):
        end=str(src/'starts/na2_pf6__p1.xyz')
        row=job(nm[0],{'꼴':end})
        for x,lv in read().plan(run.sp['na2_pf6']):
            assert x['id']=='na2_pf6__o1_f6'
            job(x['id']+'.'+lv,{'E':(3.5 if lv=='lam' else -1.8)/r.EV})
        H=r.analyse(read());v=next(iter(H['전위']['na2_pf6'].values()))
        record('D3_salt_b_from_o',dict(state=row['state'],computed_U1=v['U1'] is not None,uses_new_step=v['U1']==v['U_on'],changed_formula=v['U_on']!=v['U2']))
        assert row['state']=='b' and v['U_on']!=v['U2']
    # Negative reorganization from a swapped or different-minimum single point still yields a finite number.
    with undo(['na_ec__b1.lam']):
        row=job('na_ec__b1.lam',{'E':-.6/r.EV,'수준':{}})
        H=r.analyse(read());v=next(iter(H['전위']['na_ec'].values()))
        record('D4_negative_lambda',dict(negative_inner=v['lam_in']<0,negative_total=v['lam_in']+.5<0,finite_U1=math.isfinite(v['U1']),finite_onset=math.isfinite(v['U_on'])))
        assert v['lam_in']+.5<0 and math.isfinite(v['U_on'])
    # The carbonyl is not listed as an edge in the set. Simulated severe C=O elongation, intact C-O labels.
    n='na_ec__b1.g';ss=run.sp['na_ec']
    with undo([n]):
        a=r.read_xyz(src/'starts/na_ec__b1.xyz');o,c,*_=ss['carbonyl']
        fn=changed_geom('na_ec__b1',o,[y+2.5*(x-y) for x,y in zip(a[o][1],a[c][1])])
        row=job(n,{'꼴':fn});record('B6_untracked_carbonyl',dict(state=row['state'],distance=row['꼴']['CO'],cuts=row['꼴']['끊김']))
        assert row['꼴']['CO']>2.5 and row['state']=='b'
    # Low-lying refined t candidates can be tied by clipping both below b.
    nm=['na_ec__t1_e1.v','na_ec__t1_c1.v']
    with undo(nm):
        lev(nm[0],-.30);lev(nm[1],-.46)
        v=next(iter(r.analyse(read())['전위']['na_ec'].values()))
        record('D5_max_clipping',dict(all_negative=all(e<0 for e in v['장벽'].values()),picked=v['결합'],minimum_before_clipping=min(v['장벽'],key=v['장벽'].get)))
        assert all(e<0 for e in v['장벽'].values()) and v['결합']!=min(v['장벽'],key=v['장벽'].get)
    assert summ(r.analyse(read()))==ctrl
store(out/'probes.json',dict(warning='All energies, modes, spins and receipts are SYNTHETIC. No ORCA or g-xTB; no material predictions.',probes=reports))
print('Completed and restored. Synthetic observations:',len(reports))
