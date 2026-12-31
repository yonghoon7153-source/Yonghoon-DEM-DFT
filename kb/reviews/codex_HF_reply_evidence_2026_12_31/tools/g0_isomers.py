"""HF. Check fluorine substitution at each terminal carbon from coordinates (no chemistry libraries).
SI Fig. S1 & main Fig. 1 of Zhang et al. are visual ground truth; SI S9 gives numeric targets.
We do not infer identity from a formula or from SET.json bond labels.
"""
import ast,sys,math,json,hashlib
from pathlib import Path
from collections import Counter
if not __debug__:raise RuntimeError('do not disable assertions')
root=Path(__file__).resolve().parents[1]/'snapshot';out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
src=root/'db/inputs/sib_reduction_2026_12_30'
d=json.loads((src/'SET.json').read_text('utf8'))
mol={s['name']:s for s in d['species']}
py=ast.parse((root/'tools/sib/red_starts.py').read_text('utf8'))
SMI=next(ast.literal_eval(n.value) for n in py.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='SMI')
# Manually transcribed fluorination patterns, low to high. FEC is cyclic, treated separately.
SI={'fec':[0,1],'mfdmc':[0,1],'dfdmc':[1,1],'tfdmc':[1,2]}
SI_S9={'fec':-.12,'mfdmc':-.23,'dfdmc':.14,'tfdmc':.36}
assert d['rule']['g0']==SI_S9
rows=[]
for x in d['starts']:
    if not x['species'].startswith('g0_'):continue
    p=src/'starts'/(x['id']+'.xyz'); lines=p.read_text('ascii').splitlines()
    atoms=[ln.split() for ln in lines[2:]]
    xyz=[tuple(map(float,e[1:])) for e in atoms];labels=[e[0] for e in atoms]
    carbons=[i for i,t in enumerate(labels) if t=='C']
    ds=lambda i,j:math.dist(xyz[i],xyz[j])
    neighbors={i:[j for j,e in enumerate(labels) if e=='O' and ds(i,j)<1.72] for i in carbons}
    cn=next(i for i in carbons if len(neighbors[i])==3)
    others=[i for i in carbons if i!=cn];assert len(others)==2
    assert all(len(neighbors[i])==1 for i in others)
    grp={i:[] for i in others};dist=[]
    for j,e in enumerate(labels):
        if e!='F':continue
        a,b,c=sorted((ds(j,i),i) for i in carbons)
        assert a[0]<1.75 and b[0]>1.9 and a[1] in others
        dist.append([round(a[0],6),round(b[0],6)])
        grp[a[1]].append(j)
    obs=sorted(map(len,grp.values()))
    nm=mol[x['species']]['mol_name']
    rows.append(dict(id=x['id'],charge=x['q'],sealed_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),counts=Counter(labels),
        CF_nearest_and_nextC_A=dist,CF_sites_by_C_0based=grp,observed=obs,reference=SI[nm],same=(obs==SI[nm]),generator_SMILES=SMI[nm]))
assert len(rows)==15
bad=[t['id'] for t in rows if not t['same']]
assert len(bad)==8 and all(t['same']==(t['id'].split('__')[0] in ['g0_fec','g0_mfdmc']) for t in rows)
data=dict(citation='Zhang et al. https://doi.org/10.1002/qua.26886. Main Fig 1; SI Fig S1 and Table S9.',
          method='3 O neighbors identify the carbonyl carbon. Assign each F to its unique nearest C. No calculation of potentials.',
          same_numeric_targets=True,reviewed_connectivity=SI,affected=bad,rows=rows)
(out/'g0_isomers.json').write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8',newline='\n')
for r in rows: print(r['id'],r['generator_SMILES'],r['observed'],r['reference'],r['same'])
print('G0: 15 sealed inputs compared,',len(bad),'mismatches. Numeric targets match S9.')
