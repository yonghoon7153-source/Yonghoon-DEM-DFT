"""Offline R1-R7 stress cases. No electronic structure calculation.
--live ROOT TARGETS: call the inspected checkout itself. With no flags, use
the gate functions and read_out/read_lines copied unmodified at export;
only the EOS/LP infrastructure is stubbed in that mode. Synthetic data only.
"""
from common import *
import argparse,collections,hashlib,sys,re,gzip,types,math,itertools as it
import numpy as np
p=argparse.ArgumentParser()
p.add_argument('--live',nargs=2,metavar=('ROOT','TARGETS'))
p.add_argument('--out',type=Path,default=Path('out'))
a=p.parse_args()
m=json.loads(gzip.decompress(Path('data/ledger.json.gz').read_bytes()))
dec=m['decisions'];thr=m['threshold']
ctx={'dec':dec}
if a.live:
    root=Path(a.live[0]).resolve()
    f=root/'tools/doping/li2s_stage2.py'
    assert sha(f)==jsonf('data/source_pins.json')['tools/doping/li2s_stage2.py']
    sys.path.insert(0,str(f.parent))
    import li2s_stage2 as L
    T=jsonf(a.live[1])
    assert T['manifest_sha256']==m['seal']
    subset=lambda d,n:{k:d[k] for k in n.split() if k in d}
    R=subset(T,'manifest_sha256 cell_A known_phases counts redo_at_444 eos')
    R['targets']=[dict(subset(t,'key rank tag element k_V win comp uma orbit n_escape'),
                second=subset(t['second'],'none orbit'),rel=subset(t['rel'],'self w orbit'),
                escape=[subset(h,'hop_id') for h in t['escape']]) for t in T['targets']]
    R['calib']=[subset(c,'name E_ini_eV escape_eV hop_id') for c in T['calib']]
    R['controls']=[subset(c,'tag key') for c in T['controls']]
    jobs=L.jobs_of(T)
    R['inventory']=[subset(j,'job kind deps') for j in jobs]
    R['constants']={k:getattr(L,k) for k in 'ARR_EV SIGN_MIN TIE_EV FORCE_MAX CAL_EV GAP_EV AXES'.split()}
    R['sha']=sha(f)
    lines=f.read_text('utf8').splitlines(keepends=True)
    raw=''.join(lines[529:544]+lines[778:903])
    R['slice_sha']=hashlib.sha256(raw.encode()).hexdigest()
    Path('data/stage2_excerpt.txt').write_bytes(raw.encode())
    save('data/judge_inputs.json',R)
else:
    R=T=jsonf('data/judge_inputs.json')
    assert R['sha']==jsonf('data/source_pins.json')['tools/doping/li2s_stage2.py']
    # All the fixtures have zero electronic stress. Their fixed mixture has
    # two phases with a unique non-negative solution. Solve it independently.
    class S:
        @staticmethod
        def e1_record(Ec,comp,ph,n,**kw):
            assert np.max(np.abs(kw['stress_GPa']))==0 and n==1
            elems=sorted(comp)
            A=np.array([[p['counts'].get(e,0) for p in ph] for e in elems],float)
            b=np.array([comp[e] for e in elems])
            coeff=np.linalg.lstsq(A,b,rcond=None)[0].round(8)
            assert np.linalg.matrix_rank(A)==len(ph) and np.allclose(A@coeff,b) and min(coeff)>=0
            raw=float(Ec['value']-sum(x*p['energy'] for x,p in zip(coeff,ph)))
            return dict(E1_raw={'value':raw},E1_corr={'value':raw if kw['B0_GPa'] is not None else None})
        @staticmethod
        def is_ok(q):return q['value'] is not None
        @staticmethod
        def g2_tier(ee,_):
            v=ee['value']
            return 1 if v<=m['g2']['formula_eV_cluster'] else 2 if v<=thr['G2_ceiling'] else 3
    def fit(T,done):
        return (40,None) if all(done.get('B0_'+str(i),{}).get('state')=='ok' for i in range(1,8)) else (None,'missing')
    L=types.ModuleType('gate_slice')
    L.__dict__.update(S=S,re=re,np=np,fit_b0=fit,mask=str,**T['constants'])
    src=Path('data/stage2_excerpt.txt')
    assert sha(src)==T['slice_sha']
    exec(compile(src.read_bytes(),str(src),'exec'),L.__dict__)

assert len(R['inventory'])==59
jobs={j['job']:j for j in R['inventory']}
q=[t['element'] for t in T['targets']]
assert q==['Zn','Al','Ga','Mg','Cl']
h={t['element']:t['uma']['E_eff'] for t in T['targets']}
mid=(min(h.values())+max(h.values()))/2
def tv(e):return dict(status='ok',unit='eV/cell',value=e)
def fixture(name):
    # No mock outputs are written in a production format or to the repository.
    done={}
    def add(job,**result):
        assert job in jobs
        done[job]={'state':'ok','result':result}
    for i,x in enumerate(T['eos']['fractions'],1):
        add('B0_'+str(i),energy_eV=12*((x**(-2/3)-1)**2))
    if name=='no_B0':done['B0_3']={'state':'failed'}
    for c in T['calib']:
        add('CAL_'+c['name'].upper(),energy_eV=c['E_ini_eV']+c['escape_eV']+(.06 if name=='cal_miss' else 0),
            max_force_eV_A=(.40 if name=='cal_large_force' else .02))
    for t in T['targets']:
        u,e=t['uma'],t['element']
        g=t['tag'].upper()+'_'
        U=0.
        for w in t['win']:
            mid0=w['material_id']
            v=T['known_phases'].get(mid0,-5*sum(T['counts'][mid0].values()))
            if mid0 not in T['known_phases']:add('VC_'+re.sub('[^a-z0-9]','_',mid0.lower()),energy_eV_fu=v)
            U+=w['alpha']*v
        ec=U+u['E1_raw']+(.03 if name=='R7_Ga' and e=='Ga' else 0.)
        change=0.
        if name=='six_inversions':change=(.099 if e in ('Mg','Zn') else -.099)
        if name=='all_tied':change=mid-h[e]
        if name=='joint_axes':change=(.099 if e in ('Mg','Zn') else -.099)
        if name=='R3_miss' and e=='Cl':change=.13
        er=ec-u['E2']+(change if name=='joint_axes' else 0.)
        # R3 tests only the symmetric KRA. One end can sit above the sampled image.
        if name=='lower_R' and e=='Zn':er=ec-.08
        end=er+2*(u['E3_far_KRA']+.08) if name=='peak_below_end' and e=='Zn' else er
        add(g+'CSTAR',energy=tv(ec),first_scf_eV=ec+.02,stress_GPa=[[0,0,0]]*3)
        add(g+'REL',energy=tv(er))
        add(g+'FAREND',energy=tv(end))
        add(g+'FAR',energy_eV=(er+end)/2+u['E3_far_KRA']+change,max_force_eV_A=.35 if name=='force_fail' and e=='Zn' else .02)
        add(g+'SECOND',energy_eV=ec+(.02-.07 if name=='R4_fail' and e=='Zn' else .06))
        if name=='no_SECOND' or (name=='one_SECOND_failed' and e=='Zn'):
            done[g+'SECOND']={'state':'failed'}
        for j in range(len(t['escape'])):
            add(g+'ESC'+str(j+1),energy_eV=ec+u['E3_escape_min'],max_force_eV_A=.35 if name=='esc_fail' and e=='Mg' else .02)
    assert all(not jobs[t['tag'].upper()+'_REL']['deps'] or (t['tag'].upper()+'_SECOND' not in jobs[t['tag'].upper()+'_REL']['deps']) for t in T['targets'])
    # NSCF and controls have no bearing on R5/R6. A chip missing its gap is allowed.
    return done
def case(n):
    d=fixture(n)
    res=L.read_out(ctx,T,d)
    res['R2_tags']=L.rule2(T,d)
    eligible=[r['key'] for r in res['targets'] if 'E_eff' in r['dft']]
    res['eligible_by_R6']=eligible
    res['T1_synthetic_endpoint_check']={k:d['T1_FAR']['result']['energy_eV']-d['T1_'+k]['result']['energy']['value'] for k in ['REL','FAREND']}
    res['T1_synthetic_R_minus_C']=d['T1_REL']['result']['energy']['value']-d['T1_CSTAR']['result']['energy']['value']
    res['headlines']=[s for s in L.read_lines(res) if 'R6' in s]
    res.pop('B0_GPa');res.pop('B0_why')
    return res
names='control six_inversions all_tied joint_axes no_SECOND one_SECOND_failed no_B0 R4_fail R7_Ga R3_miss force_fail esc_fail cal_miss cal_large_force peak_below_end lower_R'.split()
z={n:case(n) for n in names}
for name,r in z.items():
    print(name,r['n_confirmed'],len(r['eligible_by_R6']),r['order']['pairs'],len(r['order']['flips']),r['order']['say'])
for n in ('six_inversions','all_tied','control','joint_axes','R7_Ga'):assert z[n]['n_confirmed']==5,n
assert len(z['six_inversions']['order']['flips'])==6
assert len(z['all_tied']['order']['dft_groups'])==1
for n in ('no_SECOND','no_B0','all_tied','R7_Ga','R3_miss'):
    assert z[n]['order']['say']=='순서가 유지된다' and z[n]['order']['pairs']==6
assert z['no_SECOND']['n_confirmed']==z['no_B0']['n_confirmed']==0
assert z['R7_Ga']['targets'][2]['dft']['tier']==3 and 'Ga_8c' in z['R7_Ga']['eligible_by_R6']
assert z['R4_fail']['order']['left_out']==['Zn_8c'] and z['force_fail']['order']['left_out']==['Zn_8c']
assert z['esc_fail']['order']['left_out']==['Mg_8c']
assert z['cal_miss']['order']['pairs']==0
assert z['cal_large_force']['R1']['pass'] and z['cal_large_force']['R2_tags']==[]
assert z['peak_below_end']['n_confirmed']==5 and z['peak_below_end']['T1_synthetic_endpoint_check']['FAREND']<0
assert z['lower_R']['T1_synthetic_R_minus_C']<0 and 'E2' in z['lower_R']['targets'][0]['off'] and 'Zn_8c' in z['lower_R']['eligible_by_R6']
# R6 tests use the primary protocol. A second, independent arithmetic pass
# explicitly compares strict confirmation vs the published R6 rule.
for n,r in z.items():
    vals={t['key']:t['uma']['E_eff'] for t in T['targets']}
    pairs=collections.Counter()
    for i,j in it.combinations(r['targets'],2):
        du=vals[i['key']]-vals[j['key']]
        if abs(du)<=L.TIE_EV:continue
        if any('E_eff' not in x['dft'] for x in (i,j)):pairs['no_numeric_key']+=1;continue
        de=i['dft']['E_eff']-j['dft']['E_eff']
        pairs['tie' if abs(de)<=L.TIE_EV else 'same' if du*de>0 else 'reversed']+=1
        if any(x['verdict']=='확인 못 함' or x['dft'].get('tier') not in (1,2) for x in (i,j)):pairs['held_or_excluded']+=1
    assert pairs['reversed']==len(r['order']['flips'])
    r['auditor_counts']=dict(pairs)
def rounder(x):
    if isinstance(x,float):return 0 if abs(x)<1e-8 else round(x,8)
    if isinstance(x,list):return list(map(rounder,x))
    if isinstance(x,dict):return {k:rounder(v) for k,v in x.items()}
    return x
bundle=dict(scope="Synthetic response tests ONLY, no Stage 2 measurements",cases=rounder(z))
where=a.out/('live_probes.json' if a.live else 'offline_probes.json')
save(where,bundle)
if not a.live and Path('out/live_probes.json').is_file():
    assert jsonf(where)==jsonf('out/live_probes.json')
    print('Offline gate excerpt = live calls (including every recorded ruling, numeric fields rounded to 8 decimals).')
