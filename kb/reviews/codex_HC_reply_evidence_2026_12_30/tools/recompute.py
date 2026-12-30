"""Independent Stage 1 read. No repository module, ranking or score is used as input.
After constructing the full result only, compare with the frozen reference.
Energies in eV, pressures in GPa, lengths in Angstrom. Run from HC_evidence.
"""
import collections as co, hashlib, itertools as it, gzip, json, math, sys
from pathlib import Path
from scipy.optimize import linprog
from common import *

out=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
out.mkdir(exist_ok=True,parents=True)
body=gzip.decompress(Path('data/ledger.json.gz').read_bytes())
assert hashlib.sha256(body).hexdigest()==jsonf('data/source_pins.json')['ledger_plain_sha256']
M=json.loads(body);del body
cut=M['threshold'];T=cut['rank_tie'];B=M['B0'];a=M['a']
assert M['g0_pass'] is True and M['g1']=='pass'
assert all(M['decisions'][k]==v for k,v in [('D10','frobenius'),('D14','leader'),('D09','formula'),('D13','both')])
g2=M['g2']['formula_eV_cluster']
assert abs(g2-8.617333262145e-5*M['g2']['T_ref_K']*math.log(1/M['g2']['x_ref']))<1e-9
def tier(x):return 1 if x<=g2 else 2 if x<=cut['G2_ceiling'] else 3
def close(x,y,tol=1e-8):
    if not math.isclose(x,y,rel_tol=1e-11,abs_tol=tol):raise AssertionError((x,y,x-y))
def element(k):return k.split('_')[0]
def vacs(oid):
    v=oid.split('|V')[1]
    return [] if v=='-' else list(map(int,v.split('.')))
roster={q['element']+'_'+q['site']:q for q in M['roster']}
cfg=co.defaultdict(list)
for row in it.chain(M['config'],M['reference']):cfg[row[0]].append(row)
assert set(roster)==set(cfg)
for f in M['families']:
    L=sorted(r[1] for r in cfg[f['key']])
    assert len(L)==len(set(L))==f['n'] and hashlib.sha256('\n'.join(L).encode()).hexdigest()[:16]==f['orbits'],f
assert len(M['config'])==33224 and len(M['families'])==44
cfgok={};group=co.defaultdict(list)
for k,rr in cfg.items():
    assert len(rr)==roster[k]['n_searched'] and len(rr)==len({r[1] for r in rr})
    assert all(r[2] in ('ok','flagged') for r in rr)
    use=sorted([r for r in rr if r[2]=='ok'], key=lambda r:(r[3],r[1]))
    assert use and all(r[6] and not r[7] and math.isfinite(r[3]) for r in use)
    cfgok[k]=use;group[element(k)].append(k)
def cell(k,n):
    if n==3:
        _,o,_,e,s,*_=cfgok[k][0]
        return o,e,s,vacs(o)
    r=M['big'][k+'@4']
    assert r['state']=='ok' and r['cstar']==cfgok[k][0][1]
    return r['orbit'],r['energy'],r['stress_GPa'],r['V']
def comp(k,n):
    r=roster[k];ds=r['element'].split('+')
    return dict({'Li':2*n**3-r['k_V']-int('8c' in r['site']),'S':n**3-int('4a' in r['site'])},**dict.fromkeys(ds,1))
ph=M['phases'];dropped=sorted(pid for pid,x in ph.items() if not 2/3<=x[4]<=1.5)
assert len(ph)==930 and all(x[3]=='ok' for x in ph.values())
def phaseval(pid):
    return M['host'] if pid=='mp-1153' else ph[pid][2]/ph[pid][1]
def mixture(k,n,drop=()):
    c=comp(k,n);syskey='-'.join(sorted(c))
    use=[pid for pid in M['phase_ids_by_system'][syskey] if pid not in dropped and pid not in drop]
    # Include polymorphs. Independent primal, with per-element mass balance and dual slack check.
    assert all(set(ph[i][0])<=set(c) for i in use)
    A=[[ph[i][0].get(el,0) for i in use] for el in c]
    b=list(c.values());energies=list(map(phaseval,use))
    lp=linprog(energies,A_eq=A,b_eq=b,bounds=(0,None),method='highs-ds')
    if not lp.success:
        if drop:return None
        raise RuntimeError(lp.message)
    w={p:float(v) for p,v in zip(use,lp.x) if v>1e-9}
    for el in c:close(sum(ph[i][0].get(el,0)*x for i,x in w.items()),c[el])
    close(sum(phaseval(i)*v for i,v in w.items()),lp.fun)
    assert min(lp.lower.marginals)>-1e-7
    return dict(e=float(lp.fun),phases=w,formulas={i:ph[i][-1] for i in w})
def level(k,n):
    o,e,s,V=cell(k,n)
    mean=sum(s[i][i] for i in range(3))/3
    dev=math.sqrt(sum((s[i][j]-(mean if i==j else 0))**2 for i,j in it.product(range(3),repeat=2)))
    mix=mixture(k,n);E1=e-mix['e']
    shift=mean**2*(n*a)**3/4/(2*B)*6.241509e-3
    return dict(n=n,orbit=o,actualV=V,cell=e,mixture=mix,E1raw=E1,E1corr=E1-shift,P=-mean,sdev=dev,
                G3=(abs(mean)>cut['G3_P'] or dev>cut['G3_sdev']),tier=tier(E1-shift))
levels={k:level(k,3) for k in roster}
updated={k:level(k,4) if v['G3'] else v for k,v in levels.items()}
chosen={el:min(keys,key=lambda k:updated[k]['E1corr']) for el,keys in group.items()}
refs={el:updated[key]['tier'] for el,key in chosen.items() if roster[key]['group']=='ref'}
assert refs['Se']==1
new={el:k for el,k in chosen.items() if roster[k]['group'] not in ('ref','internal')}
iso=[el for el,k in new.items() if not roster[k]['k_V']]
excluded=[el for el,k in new.items() if el not in iso and updated[k]['tier']==3]
eligible={el:k for el,k in new.items() if el not in iso+excluded}
elkv={el:roster[k]['k_V'] for el,k in eligible.items()}
def e3e2(k,n):
    name=k+'@'+str(n);oid,c,s,vs=cell(k,n)
    releases=[r for r in M['release'] if r[0]==name]
    assert len(releases)==len(vs) and sorted(r[1] for r in releases)==sorted(vs)
    assert all(r[4] in ('ok','flagged') for r in releases)
    u=sorted((q for q in releases if q[4]=='ok'),key=lambda r:(r[5],r[7]))
    w=u[0];E2=c-w[5];assert E2<=0
    P=[p for p in M['paths'] if p['key']==name and p['kind'] in ('escape','far')]
    assert P and all(p['state']=='ok' and p['converged'] and not p['flags'] and all(map(math.isfinite,p['path'])) for p in P),(k,n)
    far,=[p for p in P if p['kind']=='far']
    assert far['start']==w[2] and (far['w'] is None or w[1]==far['w'])
    esc=sorted([(max(p['path'])-p['path'][0],p['start'],p['end']) for p in P if p['kind']=='escape'])
    path=far['path'];assert 0<path.index(max(path))<len(path)-1
    ini,end=path[0],path[-1];KRA=max(path)-(ini+end)/2
    term=-E2+KRA;ex=esc[0][0] if esc else None
    val=term if ex is None else max(term,ex)
    return dict(key=k,n=n,cstar=oid,V=vs,E_C=c,E_R=w[5],released_w=w[1],dest=w[2],dmin=w[6],orbit_R=w[7],
                E2=E2,E3_escape_min=ex,escapes=esc,E3_far_KRA=KRA,far_hop=[far['start'],far['end']],d_end=end-ini,
                far_asymmetric=abs(end-ini)>cut['far_asym'],CI_initial_minus_R=ini-w[5],forward_from_R=max(path)-ini,
                far_term=term,E_eff=val,far_minus_escape=None if ex is None else term-ex,
                release_gap=None if len(u)==1 else u[1][5]-w[5],releases=u,
                far_saddle_from_C=max(path)-c,branch_source_matches=bool(esc and esc[0][1]==w[1]))
probe=chosen['Zr'];z3,z4=[e3e2(probe,n) for n in [3,4]]
g4={'E2':abs(z4['E2']-z3['E2'])>cut['G4_E2'],'dE3':abs((z4['E3_escape_min']-z4['E3_far_KRA'])-(z3['E3_escape_min']-z3['E3_far_KRA']))>cut['G4_E3'],
    'far_KRA':abs(z4['E3_far_KRA']-z3['E3_far_KRA'])>cut['G4_E3']}
assert all(g4.values())
v={n:{e:e3e2(k,n) for e,k in eligible.items()} for n in (3,4)}
def order(scores):
    s=sorted(scores,key=lambda e:(scores[e],e));groups=[]
    for e in s:
        if groups and scores[e]-scores[groups[-1][0]]<T:groups[-1].append(e)
        else:groups.append([e])
    slate=[e for g in groups for e in sorted(g,key=lambda e:(-elkv[e],updated[eligible[e]]['E1corr'],e))]
    near=[p for p in it.combinations(s,2) if abs(scores[p[0]]-scores[p[1]])<T]
    return dict(raw=s,leader_groups=groups,queue=slate,pairwise_near=near,
                cross_leader=[p for p in near if not any(set(p)<=set(g) for g in groups)])
orders={n:order({el:r['E_eff'] for el,r in V.items()}) for n,V in v.items()}
q=orders[4]['queue'];top=q[:5]
size={}
for el in q:
    r=v[3][el];t=v[4][el]
    # Same species. Subtract 37 host formula units so each endpoint difference conserves composition.
    C=t['E_C']-r['E_C']-37*M['host'];R=t['E_R']-r['E_R']-37*M['host']
    close(R-C,r['E2']-t['E2'])
    size[el]=dict(delta_key=t['E_eff']-r['E_eff'],delta_binding=R-C,delta_KRA=t['E3_far_KRA']-r['E3_far_KRA'],
                  C4_C3_minus_37H=C,R4_R3_minus_37H=R)
dc=size['Mg']['C4_C3_minus_37H']-size['Zn']['C4_C3_minus_37H'];dr=size['Mg']['R4_R3_minus_37H']-size['Zn']['R4_R3_minus_37H']
mgzn=dict(C_Mg_minus_Zn=dc,R_Mg_minus_Zn=dr,delta_binding_Mg_minus_Zn=dr-dc,
          contributions=dict(C=-dc/(dr-dc),R=dr/(dr-dc)))
adj={n:order({e:(r['far_saddle_from_C'] if r['E3_escape_min'] is None else max(r['E3_escape_min'],r['far_saddle_from_C'])) for e,r in V.items()}) for n,V in v.items()}
def separated(i,j,n):return v[n][i]['E_eff']-v[n][j]['E_eff']
def pairs(pool):
    ans={}
    for i,j in it.combinations(pool,2):
        d=separated(i,j,3);f=separated(i,j,4)
        ans[i+'-'+j]=dict(U3=d,U4=f,separated3=abs(d)>T,separated4=abs(f)>T,
                     separated_both=abs(d)>T and abs(f)>T,
                     reversal=abs(d)>T and abs(f)>T and d*f<0,raw_flip=d*f<0)
    return ans
allpairs=pairs(q);p5=pairs(top)
def psummary(p):return {k:sum(t[k] for t in p.values()) for k in ('separated3','separated4','separated_both','reversal','raw_flip')}
alts={};phase_risk={}
for e in q:
    k=eligible[e];rr=cfgok[k]
    aa=[dict(orbit=r[1],rel=r[3]-rr[0][3],coords=r[5]) for r in rr[1:]]
    near=[r for r in aa if r['rel']<=cut['G0_1_rel_mae']]
    A=near or aa[:1]
    assert A and all(r['coords'] for r in A)
    alts[e]=dict(second=aa[0],within=len(near),A=A)
    old=levels[k]; win=[pid for pid in old['mixture']['phases'] if pid!='mp-1153']
    alt=mixture(k,3,win)
    phase_risk[e]=dict(direct=old['mixture'],without_winning_nonhost=alt,
         penalty=None if alt is None else alt['e']-old['mixture']['e'],
         tier3_margin=cut['G2_ceiling']-old['E1corr'],
         can_cross_R7_inside_R3=old['E1corr']+cut['G0_5_E1_abs']>cut['G2_ceiling'])

# The saved rank is opened only now. Comparisons are against independent readouts.
ref=jsonf('data/reference_rank.json')
assert ref['manifest_sha256']==M['seal'] and ref['plan_sha256']==M['plan']
assert ref['probe']==probe and g4==ref['g4']['exceeded'] and sorted(ref['volume_dropped'])==dropped
assert set(ref['states'])==set(cfg)
for k,row in ref['states'].items():
    close(row['E1_corr_333']['value'],levels[k]['E1corr'])
    close(row['E1_raw']['value'],updated[k]['E1raw'])
    assert row['E1_cell']==updated[k]['n']
    ww={p['material_id']:p['alpha'] for p in row['decomposition']}
    assert set(ww)==set(updated[k]['mixture']['phases']), (k,ww)
    for pid,y in ww.items():close(y,updated[k]['mixture']['phases'][pid])
rk=ref['ranking']
for r in rk['ranked']+rk['out_of_ranking']+rk['references']+rk['isoelectronic']:
    k=chosen[r['element']]
    assert r['state']==roster[k]['site'] and r['G2_tier']==updated[k]['tier']
    close(r['E1_corr']['value'],updated[k]['E1corr'])
for r in rk['ranked']:
    e=r['element']; close(r['E_eff'],v[4][e]['E_eff'])
    assert r['k_V']==elkv[e] and r['orbit_cstar']==v[3][e]['cstar']
assert [r['element'] for r in rk['ranked']]==q and rk['stage2']==top
assert not rk['held'] and set(excluded)=={r['element'] for r in rk['out_of_ranking']}
assert set(iso)=={r['element'] for r in rk['isoelectronic'] if r['group']=='iso'}
receipt=dict(n_cfg=len(M['config']),states=sorted(co.Counter(t[2] for t in M['config']).items()),
             n_phases=len(ph),volume_dropped=dropped,n_fam=len(roster),n_new=len(new),
             n_cohorts=len(M['families']),n_ref_records=len(M['reference']),n_E1_verified=len(cfg),n_key_verified=len(q),
             new_iso=iso,excluded=excluded,refs=refs,probe=probe,g4=g4,stress_redo=[k for k in cfg if levels[k]['G3']],
             queue=q,stage2=top,A_total=sum(len(alts[x]['A']) for x in top),counts_pairs_all=psummary(allpairs),counts_pairs_top5=psummary(p5),
             layer_risk=[e for e in top if phase_risk[e]['can_cross_R7_inside_R3']],detailed_registration='D09 formula / D10 Frobenius / D13 both / D14 leader')
save(out/'rank_check.json',receipt)
save(out/'e1_states.json',dict(small=levels,used=updated,chosen=chosen,reference_alternatives=phase_risk))
save(out/'key_terms.json',dict(G4probe=[z3,z4],cells=v,order=orders,pairs=allpairs,delta=size,MgZn=mgzn,A=alts,
              diagnostic_directional_only=adj,thresholds=cut))
print('Verified',receipt)
print('D14',[(n,x['leader_groups'],x['cross_leader']) for n,x in orders.items()])
print('same-w check', {n:{e:[v[n][e]['released_w'], [x[1] for x in v[n][e]['escapes']]] for e in q} for n in (3,4)})
print('diagnostic only',[(n,x['raw'],x['leader_groups']) for n,x in adj.items()])
