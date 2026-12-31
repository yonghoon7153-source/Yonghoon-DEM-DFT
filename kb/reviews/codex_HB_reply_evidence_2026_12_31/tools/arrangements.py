"""Offline A and B diagnostics. No potential evaluation. Uses the author's site assignments,
and checks their multiplicity, weighting, slope sensitivity and finite-subset assumptions.
Optional arg 2 = output of recalc.py (defaults to evidence/out/recalc.json)."""
from pathlib import Path
import sys,math,json,itertools
from collections import Counter,defaultdict
import numpy as np
BASE=Path(__file__).resolve().parents[1]
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else BASE/'snapshot'
rc=json.loads((Path(sys.argv[2]) if len(sys.argv)>2 else BASE/'out/recalc.json').read_text(encoding='utf8'))
sys.path.insert(0,str(root/'kb/reviews/claude_HB_repro_2026_12_30'))
import arrangement_bound as A
K=8.617333262e-5
G=A.group()
assert len(G)==96 and set(tuple(a[b]) for a in G for b in G)==set(map(tuple,G))
out={'full_permutation_closure':len(G)**2,'scope':'static-energy labels under ideal operations, not measured multiplicities. Grouped slopes are diagnostics only.'}
L=np.load(root/'kb/reviews/claude_HA_repro_2026_12_29/ladder_model.npz')
iu=np.triu_indices(116,1)
near=np.unpackbits(L['near'])[:len(iu[0])].astype(bool)
def adjustW(val):
    lo=rc['base']['T']['823']['eps'][0]-.06-val
    return rc['base']['W0']+2*max(0,-.15-lo)
def conf(energy,deg,T,zero=None):
    es=np.asarray(energy,dtype=float)
    e=es.min() if zero is None else zero
    return -K*T*np.log(np.sum(np.array(deg)*np.exp((e-es)/(K*T))))/4
def lab(x,sym):
    x=np.asarray(x)
    s=np.asarray(sym)
    d=A.mic(x[s=='P'][:,None]-A.FRAME[None,:4])
    j=np.argmin(np.linalg.norm(d,axis=2),axis=1)
    assert len(set(j))==4
    y=A.near(x[s=='Li']-d[np.arange(4),j].mean(axis=0),A.V)
    w=tuple(sorted(np.argmin(y,axis=1)))
    assert len(set(w))==len(w)
    ordered=np.sort(y,axis=1)
    return w,float(min(ordered[:,1]-ordered[:,0]))
def regress(x,y,groups):
    m,b=np.polyfit(x,y,1)
    return dict(n=len(x),orbits=len(set(groups)),slope=m,correlation=np.corrcoef(x,y)[0,1],resid_sd_cell=(y-b-m*x).std())
for name in ['Li7','host']:
    s=L[name+'_site'].astype(float)
    pair=np.zeros((116,116))
    pair[iu]=np.where(near,6.,L[name+'_pair'])
    def pred(a):
        k=np.asarray(a)
        return s[k].sum()+pair[np.ix_(k,k)].sum()
    def orbit(w):
        return {tuple(sorted(g[list(w)])) for g in G}
    best={}
    energies=defaultdict(list)
    deg={}
    raw_count=0; distinct_input=0; duplicated_heads=0; ambiguous=0;failed=0
    keychain={}
    v={}
    for r in A.REC:
        c,t=r['task'].split('/')
        if c!=name:continue
        if t[0]=='v':
            v[t]=r
            continue
        if t[0] not in 'rh':continue
        if t[0]=='h':
            duplicated_heads+=int(any(r['E']==q['E'] and r['pos']==q['pos'] for q in r['q']))
        for a in [r]+r.get('q',[]):
            raw_count+=1
            failed+=int(r['state']!='ok' or a['fmax']>=.010001)
            w,g=lab(a['pos'],r['sym'])
            ambiguous+=int(g<.02)
            images=orbit(w)
            k=min(images)
            best[w]=min(best.get(w,1e6),a['E'])
            energies[k].append(a['E'])
            deg[k]=len(images)
            keychain[w]=k
    E=[min(t) for t in energies.values()]
    counts=[deg[k] for k in energies]
    d=out[name]={'records_with_repeated_head':raw_count,'repeated_hop_bests':duplicated_heads,'records_without_repeated_head':raw_count-duplicated_heads,
                 'inadmissible':failed,'distinct_label':len(best),'orbits':len(E),'copies':sum(counts),'within_orbit_energy_spread':max(max(y)-min(y) for y in energies.values()),'records_nearest_two_within_0.02A':ambiguous}
    e2,g2=A.merged(E,counts)
    d['A']={T:dict(as_sent=conf(E,counts,T),merged=conf(e2,g2,T),one_per_orbit=conf(E,np.ones(len(E)),T),one_per_merged=conf(e2,np.ones(len(e2)),T),only_direct_labels=conf(list(best.values()),np.ones(len(best)),T)) for T in (723,823)}
    d['merged_orbits']=len(e2)
    if name=='host':
        d['A_W']={k:adjustW(x) for k,x in dict(d['A'][823],literal_minus_012=-.12).items()}
        delta=.26
        d['missing_state_demo']={'description':'one hypothetical unobserved minimum 0.26 eV per cell lower (unit multiplicity). Not a fitted gap.',
            'fixed_old_zero':conf([*e2,min(e2)-delta],[*g2,1],823,zero=min(e2)),
            'moving_zero':conf([*e2,min(e2)-delta],[*g2,1],823)}
    vv={}
    for t,r in sorted(v.items()):
        w,g=lab(r['pos'],r['sym'])
        im=orbit(w)
        vv[t]=dict(copies=len(im),canonical_label=list(map(int,min(im))),nearest_gap=g,nearest_orbit_in_A=min(im) in energies,
                 dFv_823=rc['spectra_per_cell'][name+'/'+t]['F']['823']-rc['spectra_per_cell'][name+'/v0']['F']['823'])
    d['vib']=vv
    d['distinct_v_orbits']=len({tuple(v['canonical_label']) for v in vv.values()})
    # Conditional two known stationary structures only. Illustration; do NOT add to an already counted term.
    rel=rc['candidates_eV_cell'][name]['relaxed_second_minus_selected']
    eq=vv['v0']['canonical_label']==vv['v2']['canonical_label']
    assert not eq
    d['illustration_two_relaxed_cells']={T:dict(no_degeneracy=conf([0,rel['after_plus_vib'][str(T)]],[1,1],T,0.),with_ideal_degeneracy=conf([0,rel['after_plus_vib'][str(T)]],[vv['v0']['copies'],vv['v2']['copies']],T,0.)) for T in (723,823)}
    # B. OLS on labels as supplied, then a one-orbit-one-vote comparison plus cluster resampling.
    x0=np.array([pred(w) for w in best])
    y0=np.array(list(best.values()))
    groups0=np.array([list(energies).index(keychain[w]) for w in best])
    ok=x0<x0.min()+5
    x,y,grp=x0[ok],y0[ok],groups0[ok]
    md=regress(x,y,grp)
    md.update(total=len(best),excluded=int(sum(~ok)),dE_of_lowest_omitted=float(min(y0[~ok])-min(y0)) if not ok.all() else None,
              retained_y0_rank_in_pred=int(np.argsort(x).tolist().index(int(np.argmin(y))))+1)
    ix=np.unique(grp)
    ids=[np.flatnonzero(grp==i) for i in ix]
    md['one_per_orbit_mean_x_min_y']=regress(np.array([x[I].mean() for I in ids]),np.array([min(y[I]) for I in ids]),ix)
    md['max_spread_pred_within_one_orbit']=max(np.ptp(x[I]) for I in ids)
    rng=np.random.default_rng(0)
    slopes=[]
    for batch in rng.integers(len(ids),size=(1500,len(ids))):
        q=np.concatenate([ids[i] for i in batch])
        slopes.append(np.polyfit(x[q],y[q],1)[0])
    md['orbit_resampled_05_95']=np.quantile(slopes,[.05,.95]).tolist()
    md['by_retained_energy_window_from_UMA_min']={}
    for win in (.10,.20,.30,.50):
        q=(y<=min(y)+win)
        if sum(q)>2:md['by_retained_energy_window_from_UMA_min'][win]=regress(x[q],y[q],grp[q])
    d['B']=md
print(json.dumps(out,indent=2,ensure_ascii=False,default=lambda x:x.item(),allow_nan=False))
