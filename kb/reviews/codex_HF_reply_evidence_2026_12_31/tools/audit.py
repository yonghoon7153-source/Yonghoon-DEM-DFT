"""HF: independent audit of input bytes, chemistry labels and geometry. No geometry generation/DFT."""
from pathlib import Path
from collections import Counter
import os,sys,json,csv,hashlib,math,re,itertools
root=Path(__file__).resolve().parents[1]/"snapshot"
base=root/"db/inputs/sib_reduction_2026_12_30"
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):return json.loads(p.read_text('utf8'))
def save(d,n): (out/n).write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8',newline='\n')
def csvfile(rows,n):
    with (out/n).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n'); w.writeheader(); w.writerows(rows)
def atoms(fname):
    ls=fname.read_text('ascii').splitlines(); assert len(ls)==int(ls[0])+2
    a=[r.split() for r in ls[2:]]; assert all(len(i)==4 for i in a)
    xyz=[tuple(map(float,r[1:])) for r in a];assert all(math.isfinite(c) for p in xyz for c in p)
    return [r[0] for r in a],xyz
def carbonyl(P,cab):
    if not cab:return None
    o,c,a,b=cab
    def ang(i,j):
        u=math.dist(P[i],P[c]);v=math.dist(P[j],P[c]);w=math.dist(P[i],P[j])
        return math.degrees(math.acos(max(-1,min(1,(u*u+v*v-w*w)/(2*u*v)))))
    return round(sum(ang(i,j) for i,j in ((o,a),(a,b),(b,o))),4)
def signat(z,p):
    d={}
    for i,j in itertools.combinations(range(len(z)),2):
        d.setdefault(''.join(sorted([z[i],z[j]])),[]).append(math.dist(p[i],p[j]))
    return [r for k in sorted(d) for r in sorted(d[k])]
def near(x,v,allids):
    return min(math.dist(v[x],v[y]) for y in allids)
def fmt(kv):return ' '.join(f'{k}:{v}' for k,v in sorted(kv.items()))
doc=get(base/'SET.json'); card=get(root/'db/properties/sib_reduction_order_estimand_2026_12_30.json')
sp={s['name']:s for s in doc['species']};st={t['id']:t for t in doc['starts']}; assert len(sp)==len(doc['species']) and len(st)==len(doc['starts'])
assert doc['rule']==card['machine_checks'] and doc['단계']==1
required={'SET.json'}|{'starts/'+n+'.xyz' for n in st}
manifest=(base/'SHA256SUMS').read_text('ascii').splitlines()
assert len(manifest)==len(required)==172
assert {q.relative_to(base).as_posix() for q in base.rglob('*') if q.is_file()}==required|{'SHA256SUMS'}
assert {r[66:] for r in manifest}==required and all(r[:64]==h(base/r[66:]) for r in manifest)
pins=(root/'tools/sib/red_start.sh').read_text('utf8').split('PINS="')[1].split('"')[0].splitlines()
assert all(h(root/q[66:])==q[:64] for q in pins)
znu={'Li':3,'Na':11,'P':15,'F':9,'C':6,'O':8,'H':1}
expected={'ec':'C3H4O3','pc':'C4H6O3','fec':'C3H3FO3','vc':'C3H2O3','dmc':'C3H6O3','emc':'C4H8O3','mfdmc':'C3H5FO3','dfdmc':'C3H4F2O3','tfdmc':'C3H3F3O3'}
def formula(x):return Counter({k:int(n or 1) for k,n in re.findall('([A-Z][a-z]?)([0-9]*)',x)})
def ds(p,i,j):return round(math.dist(p[i],p[j]),5)
items=[];sums=[];supp={};met=[];same=[]
for name,s in sp.items():
    z=s['atoms']; ions=[i for i,x in enumerate(z) if x in ['Li','Na']]; assert ions==s['metal']
    if s['mol_name']=='pf6':
        assert Counter(z)==formula('Na2PF6' if len(ions)==2 else 'Na3P2F12')
    else:
        assert Counter(z)==formula(expected[s['mol_name']]+(s['cation'] or ''))
    srows=[x for x in st.values() if x['species']==name]; vs=[]
    tgt=set(s['bonds'])-set(s['same']);ts=Counter(x['bond'] for x in srows if x['kind']=='t')
    os_=Counter(x['bond'] for x in srows if x['kind']=='o')
    fs=[i for i,e in enumerate(z) if e=='F'];ox=[i for i,e in enumerate(z) if e=='O']
    for x in srows:
        f=base/('starts/'+x['id']+'.xyz'); elems,p=atoms(f); assert elems==z
        q=int(bool(ions))-(x['mult']==2)
        assert x['q']==q and x['mult'] in (1,2) and (sum(znu[e] for e in z)-q)%2==x['mult']-1
        assert (x['kind']=='z' or (x['kind']=='p')==(x['mult']==1))
        cf=sorted([(ds(p,i,j),j,i) for i in range(len(z)) if z[i]=='C' for j in fs if ds(p,i,j)<1.75])
        cut={k:ds(p,i,j) for k,(i,j,r0) in s['bonds'].items() if ds(p,i,j)>r0*1.30}
        near_of=[near(i,p,fs+ox) for i in ions];met.extend((d,x['id'],z[i]) for i,d in zip(ions,near_of))
        for i,d in zip(ions,near_of): assert d<=doc['rule']['touch'][z[i]]
        closestC=tuple(round(near(i,p,[j for j,e in enumerate(z) if e=='C']),4) for i in ions) if ions and ox else ()
        ca=s['carbonyl']
        te=x['bond']; bond=s['bonds'].get(te)
        row={'id':x['id'],'species':name,'state_seed':x['kind'],'target':te,'q':q,'mult':x['mult'],'natoms':len(z),
          'angle_sum':carbonyl(p,ca),'metals_nearest_OF_A':' '.join('%.4f'%d for d in near_of),
          'metal_to_carbonylO_A':ds(p,0,ca[0]) if ca and ions else None,
          'metal_to_nearest_ring_or_alkoxy_O_A':round(near(0,p,ca[2:]),4) if ca and ions else None,
          'metal_to_nearest_F_A':round(min(near(i,p,fs) for i in ions),5) if ions and fs else None,
          'metal_closer_to_C_than_OF':int(any(d<e for d,e in zip(closestC,near_of))) if closestC else None,
          'target_distance_A':ds(p,bond[0],bond[1]) if bond else None,
          'over_1p30':','.join(cut),'C_F_under_1p75':len(cf),'C_F_keys':sum(z[i]=='F' or z[j]=='F' for i,j,r in s['bonds'].values()) if ca else None}
        items.append(row)
        if len(ions)>1:
            def classes(P):
                return {k:sorted(round(math.dist(p[j],p[a]),4) for a in ions) for k,(i,j,r) in s['bonds'].items() if i==P}
            sites=[i for i,e in enumerate(z) if e=='P']
            ch=[classes(i) for i in sites]
            sup={'P_sites_0based':sites,'P_F_to_sorted_Na_A':ch,'Na_touching_each_F_within_2p60':[{k:sum(v<=2.60 for v in rr) for k,rr in c.items()} for c in ch]}
            if len(sites)==2:
                sup['P1_P2_max_sorted_shell_F_Na_discrepancy_A']=round(max(abs(v-u) for a,b in zip(sorted(ch[0].values()),sorted(ch[1].values())) for v,u in zip(a,b)),5)
                sup['P1_P2_sorted_Na_discrepancy_A']=round(max(abs(a-b) for a,b in zip(*(sorted(math.dist(p[j],p[a]) for a in ions) for j in sites))),5)
            supp[x['id']]=sup
        if x['kind']=='t':vs.append((x['id'],signat(z,p)))
    for (a,x),(b,y) in itertools.combinations(vs,2):
        e=math.sqrt(sum((v-u)**2 for v,u in zip(x,y))/len(x))
        if e<0.05: same.append([a,b,round(e,6)])
    sums.append(dict(species=name,n=len(srows),n_atoms=len(z),n_ions=len(ions),kinds=fmt(Counter(x['kind'] for x in srows)),ts=fmt(ts),o=fmt(os_),sites_without_ts=' '.join(sorted(tgt-set(ts))) if ions else '',ts_but_no_o=' '.join(sorted(set(ts)-set(os_))),ref=s['cc']))
csvfile(items,'structures.csv');csvfile(sums,'coverage.csv')
data=dict(n_species=len(sp),n_starts=len(st),n_atoms_minmax=[min(len(s['atoms']) for s in sp.values()),max(len(s['atoms']) for s in sp.values())],
   n_metal_starts=sum(bool(i['metals_nearest_OF_A']) for i in items),n_metal_centers_checked=len(met),n_shell_pins=len(pins),
   sha256=h(base/'SHA256SUMS'),card_sha256=h(root/'db/properties/sib_reduction_order_estimand_2026_12_30.json'),
   nearestOF_max={m:max((round(d,6),n) for d,n,c in met if c==m) for m in ['Na','Li']},
   when_nearest_C_closer=[z['id'] for z in items if z['metal_closer_to_C_than_OF']],
   count_kinds=Counter(x['kind'] for x in st.values()),
   FEC=[{k:q[k] for k in ['id','metal_to_nearest_F_A','metal_to_carbonylO_A','target_distance_A','over_1p30']} for q in items if q['species']=='na_fec'],
   pfcases=supp,near_repeat_ts_per_generator_global_rms=same,
   all_T_bond_ids_requiring_o=len([(s,k) for s in sp for k in set(x['bond'] for x in st.values() if x['species']==s and x['kind']=='t')]),
   bonds_with_TS_seed_without_matched_o={s['species']:s['ts_but_no_o'] for s in sums if s['ts_but_no_o']},
   g0_CF={z['species']:[z['C_F_under_1p75'],z['C_F_keys']] for z in items if z['species'].startswith('g0_') and z['mult']==1})
save(data,'audit.json')
print(json.dumps({k:v for k,v in data.items() if k not in ['FEC','pfcases']},indent=1,ensure_ascii=False))
