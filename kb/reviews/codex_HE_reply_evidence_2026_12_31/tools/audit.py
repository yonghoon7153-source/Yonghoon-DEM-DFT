"""Recount the five tests from stored values before any display rounding.
The original scripts are never imported. Paired contrasts use the same draw ID.
Only the scientific quantities in the HE request are analyzed. Ranking fields are not used.
"""
from he_common import *
import numpy as np,lzma
from collections import Counter
def tally(a):return dict(Counter(a))
def finite(x):
    assert type(x) in (float,int) and math.isfinite(x)
    return x
def energy(f,l,which='values'):return finite(V[which][f][l][0])
def diff(f,g,l,which='values'):return 1000*(energy(f,l,which)-energy(g,l,which))
def ds(f,g,l,key='bands'):
    return np.asarray(V[key][f][l])-np.asarray(V[key][g][l])
def stable(f,g,l,key='bands'):
    return int(np.count_nonzero(ds(f,g,l,key)*diff(f,g,l)>0))
def compare(value,number,field,tol=0.0050001):
    if number is None: assert value=='',(value,field)
    else:assert abs(float(value)-number)<tol,(field,value,number)
def metric(xs):
    xs=list(xs);return {'n':len(xs),'min_median_max':triple(xs)}
def audit(path):
    out={}
    card=PROP/'cascade_neutral_recalc_estimand_2026_12_28.json'
    ledger=read(PROP/'cascade_neutral_recalc_result_2026_12_28.json')
    tool=ROOT/'tools/cascade/neutral_recalc.py'
    assert V['tool_sha256']==sha(tool) and V['roster_sha256']==sha(ROSTER)
    assert sha(card)==ledger['card_sha256']
    assert sha(RAW/'values.json')==ledger['원자료']['values_sha256']==read(RAW/'reading.json')['values_sha256']
    assert sha(RAW/'reading.json')==ledger['원자료']['reading_sha256']
    for row in (DB/'SHA256SUMS').read_text('utf8').splitlines():
        if not row.strip():continue
        h,name=row.split();assert sha(DB/name.strip('*'))==h
    assert (V['draws'],V['seed'],V['sigma_eV'],V['mp'])==(200,20261228,.024,DB.name)
    assert set(V['values'])==set(FORM.values())
    assert all(set(cols)==set(ALL_LANES)|{'self'} for cols in V['values'].values())
    out['sha256']={str(p.relative_to(ROOT).as_posix()):sha(p) for p in (tool,ROSTER,RAW/'values.json',RAW/'reading.json',card,DB/'SHA256SUMS')}
    out['length_checks']={}
    for key in ['bands','bands_2x']:
        need={HOST:set(SIDES)}
        for s in OX:
            x,m,o,p,u,*_=case(s)
            for f in [p,u]:need.setdefault(f,set(SIDES))
            for f in [x,m]:need[f]=set(SIDES+NI if key=='bands' else SIDES)
        assert set(V[key])==set(need)
        size=0
        for f in need:
            assert set(V[key][f])==need[f]
            for v in V[key][f].values():
                assert len(v)==200 and all(finite(r)==r for r in v);size+=len(v)
        out['length_checks'][key]=size
    charge=dict(Li=1,P=5,O=-2,S=-2,Cl=-1,I=-1,F=-1,Br=-1,N=-3)
    oldfile=PROP/'cascade_interface_90.jsonl'
    assert sha(oldfile)==read(ROSTER)['source_sha256']
    old={r['species']:parse(r['formula']) for l in oldfile.read_text('utf8').splitlines() if (r:=json.loads(l)).get('cathode')=='LNO'}
    assert set(old)==set(DGN)
    bad=[];changed=[];valid=[]
    for s,r in DGN.items():
        raw=old[s];m=r['metal'];q=r['q']
        pre=parse(s)
        an=r['family'];qt=-pre[an]*charge[an]/pre[m or 'Li']
        assert abs(q-qt)<1.e-9 and raw==parse(r['old_formula'])
        val=charge|({m:q} if m else {})
        bal=lambda c:sum(val[a]*n for a,n in c.items())
        oldq=bal(raw);assert abs(oldq-r['old_charge'])<1.e-6
        if abs(oldq)>1.e-6:bad.append(s)
        if raw!=parse(FORM[s]):changed.append(s)
        assert r['changed']==(s in changed)
        if r['changed']:assert parse(FORM[s+'/old'])==raw
        if m:
            assert raw[m]==r['n'] and r['site']==('P' if raw['P']<4 else 'Li')
        assert abs(bal(parse(FORM[s])))<1e-9
        valid.append(s)
    for e in ROWS:
        if e['kind']=='old':continue
        m=e.get('metal')
        val=charge|({m:e['q']} if m else {})
        assert abs(sum(val[a]*n for a,n in parse(e['formula']).items()))<1.e-7
    out['formulas']={'old_not_neutral':len(bad),'total_changed':len(changed),'neutral_changed':len(set(changed)-set(bad)),'neutral_designs':len(valid),'n_oxides':len(OX),'n_distinct_elements':len({e['metal'] for e in OX.values()}),'new_n_distinct_elements':len({OX[s]['metal'] for s in NEW}),'table_site':tally(r['site'] for r in OX.values()),'n_counts':tally(r['n'] for r in OX.values())}
    dtab=csvrows(PROP/'cascade_neutral_recalc_2026_12_28_designs.csv')
    assert len(dtab)==91 and {c['precursor'] for c in dtab}==set(DGN)
    for c in dtab:
        s=c['precursor'];f=FORM[s]
        assert f==c['formula'] and int(c['composition_changed'])==int(s in changed)
        for side,name in zip(SIDES,['cathode','li_metal']):
            compare(c[name+'_vs_host_meV_per_atom'],diff(f,HOST,side),s)
            compare(c[name+'_vs_host_old_formula'],diff(FORM[s+'/old'],HOST,side) if s in changed else None,s)
    oxfile=csvrows(PROP/'cascade_neutral_recalc_2026_12_28_oxides.csv')
    ot={v['oxide']:v for v in oxfile}
    assert len(ot)==len(oxfile)==36 and set(ot)==set(OX)
    # Test r2SCAN coverage independently using the full local snapshot and GGA products.
    with lzma.open(DB/'thermo_r2SCAN.jsonl.xz','rt') as t:
        r2names={z[1] for row in t if isinstance(z:=json.loads(row),list)}
    missing={}
    for e in ROWS:
        if e['kind'] in ['host','design','metal_only']:
            f=e['formula'];item=V['values'][f]
            names={n for z in [item['self'],item['half'][2],item['li'][2]] for n,_ in z}
            if names-r2names:missing[f]=sorted(names-r2names)
            assert (f in V['r2scan'])==(f not in missing)
    assert missing==V['r2scan_missing']
    out['tables_checked']=dict(designs_in_scope=91,oxide_rows=36,ranking_checked=False)
    rows={};missing_r2={};grid={}
    for s,e in OX.items():
        x,m,a,p,u,po,lo=case(s)
        n=e['n'];q=e['q'];k=e['k'];c=ot[s]
        assert (int(c['n_oxygen']),int(c['seen_before_the_card']),c['metal'],c['site_counted'])==(k,int(s not in NEW),e['metal'],e['site'])
        assert set(parse(s))=={e['metal'],'O'}
        assert (n,k)==(parse(s)[e['metal']],parse(s)['O'])
        for f,lt,pt,wt in [(x,parse(m)['Li'],parse(m)['P'],k),(m,parse(x)['Li'],parse(x)['P'],0),(a,24,4,k),(p,24+(5-q)*n,4-n,0),(u,24-q*n,4,0),(po,24+(5-q)*n,4-n,k),(lo,24-q*n,4,k)]:
            ref={'Li':lt,'P':pt,'S':20-wt,'Cl':4}
            if wt:ref['O']=wt
            if f!=a:ref[e['metal']]=n
            assert ref==parse(f),(s,f,ref)
        assert sum(parse(p).values())==sum(parse(u).values())+4*n
        rows[s]=dict(site=e['site'],seen=s in SEEN,k=k,n=n,q=q)
        if x in missing or m in missing:missing_r2[s]=sorted(set(missing.get(x,[])+missing.get(m,[])))
        for l,pref in zip(SIDES,['cathode','li_metal']):
            d=diff(x,m,l);alone=diff(a,HOST,l);st=diff(p,u,l)
            dto=diff(x,HOST,l);dm=diff(m,HOST,l);dr=None if s in missing_r2 else diff(x,m,l,'r2scan')
            assert abs(dto-dm-d)<1.e-8 and alone>0
            keep=stable(x,m,l);ks=stable(p,u,l)
            row=dict(O=d,site=st,alone=alone,total=dto,M_plus_balance=dm,r2=dr,ratio=d/alone,r2ratio=None if dr is None else dr/d,percent=100*d/abs(1000*energy(HOST,l)),O_n=keep,site_n=ks,O_2x_n=stable(x,m,l,'bands_2x'),site_2x_n=stable(p,u,l,'bands_2x'),total_n=stable(x,HOST,l),total_pos=int((ds(x,HOST,l)>0).sum()),direct_site_oxide=diff(po,lo,l))
            rows[s][l]=row
            for label,num in [('oxygen_share_meV_per_atom',d),('metal_share_meV_per_atom',dm),('oxygen_alone_meV_per_atom',alone),('total_vs_host_meV_per_atom',dto),('oxygen_share_r2SCAN_meV_per_atom',dr),('oxygen_sign_holds',keep/200),('oxygen_sign_holds_2x_error',row['O_2x_n']/200),('metal_on_P_vs_host_meV_per_atom',diff(p,HOST,l)),('metal_on_Li_vs_host_meV_per_atom',diff(u,HOST,l))]:
                compare(c[pref+'_'+label],num,(s,label),1.e-8 if 'holds' in label else 0.0050001)
        v={};grid[s]=v
        for l in NI:
            if all(1.e-6<V['values'][f][l][1]<1-1.e-6 for f in [x,m]):
                d=diff(x,m,l);v[l]=dict(O=d,O_div_k=d/k,positive_stable_n=stable(x,m,l))
        assert len(v)==int(c['voltage_points_used'])
        for f,h in [(min,'min'),(max,'max')]:
            compare(c['oxygen_share_'+h+'_2.50_4.25V_meV_per_atom'],f(z['O'] for z in v.values()),s)
        # oxygen-bearing phase(s), not just the presence of a phosphate anywhere in the system
        ox=lambda dec:sorted({v for v,w in dec if 'O' in v and w>0})
        rows[s]['O_before']=ox(V['values'][x]['self'])
        rows[s]['O_after_Li']=ox(V['values'][x]['li'][2])
        assert sorted(z.split(':')[0] for z in c['oxygen_in'].split(' + '))==rows[s]['O_before']
    def both(s,fn):return all(fn(rows[s][l]) for l in SIDES)
    eligible=[s for s in NEW if len(grid[s])>=6]
    rset=[s for s in NEW if s not in missing_r2]
    def result(ks,fn):
        ng=[s for s in sorted(ks) if not fn(s)]
        return dict(count=f'{len(ks)-len(ng)}/{len(ks)}',misses=ng)
    v12345={
        'V1_oxygen':result(NEW,lambda s:both(s,lambda a:a['O']>0 and a['O_n']>=190)),
        'V2_site':result(OX,lambda s:both(s,lambda a:a['site']>0 and a['site_n']>=190)),
        'V3_voltage':result(eligible,lambda s:all(e['O']>0 and e['positive_stable_n']>=190 for e in grid[s].values())),
        'V4_functional':result(rset,lambda s:both(s,lambda a:a['r2']*a['O']>0)),
        'V5_additive':result(NEW,lambda s:both(s,lambda a:abs(a['ratio']-1)<=.25))}
    assert 3*len(rset)>=2*len(NEW)
    for k,a in v12345.items():
        b=read(RAW/'reading.json')[k]
        assert a['count']==b['count'] and a['misses']==b['misses']
        matches=[val for key,val in resultfile.items() if key.startswith(k[:2]+'_')]
        assert len(matches)==1 and matches[0]['수']==a['count']
    out['tests']=v12345
    out['V4_missing']={s:missing_r2[s] for s in NEW if s in missing_r2}
    out['V4_ratios']={l:triple(rows[s][l]['r2ratio'] for s in rset) for l in SIDES}
    out['V5_sensitivity']= {str(d):result(NEW,lambda s:both(s,lambda a:abs(a['ratio']-1)<=d)) for d in [.20,.25,.30]}
    out['V5_closest_to_boundary']=min((abs(abs(rows[s][l]['ratio']-1)-.25),s,l) for s in NEW for l in SIDES)
    out['V5_summaries']={l:triple(rows[s][l]['ratio'] for s in NEW) for l in SIDES}
    out['volts']=dict(by_count=tally(len(grid[s]) for s in NEW),O=metric(v['O'] for s in NEW for v in grid[s].values()),O_div_k=metric(v['O_div_k'] for s in NEW for v in grid[s].values()),min_n=min(v['positive_stable_n'] for s in NEW for v in grid[s].values()))
    out['O_phases']=dict(before=tally('/'.join(x['O_before']) for x in rows.values()),new_before=tally('/'.join(rows[s]['O_before']) for s in NEW),after_li=tally('/'.join(x['O_after_Li']) for x in rows.values()))
    out['cohorts']={}
    for name,g in [('primary',NEW),('all',sorted(OX)),('old',sorted(SEEN))]:
        out['cohorts'][name]={l:{k:triple(rows[s][l][k] for s in g) for k in ['O','site','O_n','site_n','O_2x_n','site_2x_n','percent']} for l in SIDES}
        out['cohorts'][name]['both_O_with_95pct']=result(g,lambda s:both(s,lambda x:x['O']>0 and x['O_n']>=190))
    out['D']={}
    for l in SIDES:
        out['D'][l]=dict(positive=sum(rows[s][l]['total']>0 for s in OX),not95=[s for s in OX if rows[s][l]['total_n']<190],min_abs=min((abs(rows[s][l]['total']),s) for s in OX))
    for k,fn in [('positive',lambda t:t['total']>0),('positive95',lambda t:t['total']>0 and t['total_n']>=190)]:
        out['D']['both_'+k]=sorted(s for s in OX if both(s,fn))
    # The D uncertainty test is post hoc. Use the entire common draw for the whole cohort.
    out['D']['distribution_n_positive_in_both_per_draw']=tally(map(int,np.sum([np.logical_and(*(ds(FORM[s],HOST,l)>0 for l in SIDES)) for s in OX],axis=0)))
    out['D']['joint95']=sum(bool(np.mean(np.logical_and(*(ds(FORM[s],HOST,l)>0 for l in SIDES)))>=.95) for s in OX)
    out['other_cathodes']={l:{'O_count':sum(diff(FORM[s],FORM[s+'/metal'],l)>0 for s in NEW),'P_Li_count':sum(diff(case(s)[3],case(s)[4],l)>0 for s in OX)} for l in ['full','half_co','full_co']}
    out['data']=rows;out['grid']=grid
    save(out,path)
    for k in ['formulas','tests','cohorts','O_phases','volts','D','V4_missing','V4_ratios','V5_summaries','V5_closest_to_boundary','other_cathodes']:print(k,out[k])
if __name__=='__main__':
    resultfile=read(PROP/'cascade_neutral_recalc_result_2026_12_28.json')['1_판정']
    audit(sys.argv[1])
