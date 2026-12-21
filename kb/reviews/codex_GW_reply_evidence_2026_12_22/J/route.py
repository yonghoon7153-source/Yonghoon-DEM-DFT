"""Mock reactions and integrity checks on closed aggregate references. No re-ranking."""
from pathlib import Path
import ast, collections, json, sys
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source').resolve()
sys.path.insert(0,str(root/'tools/space'))
import htcs_designs as h
source=root/'tools/oxidation/sei_product_gaps.py'
body=[n for n in ast.parse(source.read_text(encoding='utf8')).body if isinstance(n,ast.FunctionDef) and n.name=='products_of']
exec(compile(ast.Module(body=body,type_ignores=[]),str(source),'exec'))
print('Toy balanced input M2SO. The full M budget is 2, only elemental M is classified metal here.')
for a in (.01,.04):
    rxn=f'M2SO -> {a} M + {a} S + {1-a} MS + MO'
    print(rxn,products_of(rxn,drop_open=False),a/2,'flag',a/2>=.01)
for ax,src in h.SHAPE_SRC.items():
    v,f=h.load_axis(src,root)
    exact=h.sealed_exact_cells(f)
    by=collections.defaultdict(list)
    for item in exact:
        by[tuple(sorted(h.frac_formula(f[item]).items()))].append(item)
    g=collections.Counter(h.shape_key(form) for form in f.values())
    sp=h.spectator_spread(v,f)
    print(ax,'shapes',len(g),'singletons',sum(n==1 for n in g.values()),'expected split under random permutations',(len(g)-1)/(len(v)-1))
    print('groups folded',len(sp),'exact compositions among those groups',[xs for xs,_ in sp if len({tuple(sorted(h.frac_formula(f[s]).items())) for s in xs})==1])
    print('widths exactly 0?',all(w==0 for _,w in sp),'max abs width (meV/atom)',max(w for _,w in sp))
    print('G7 exact rows',len(exact),'unique physical inputs',len(by),'duplicates',[xs for xs in by.values() if len(xs)>1])
    print('folded with host only',[xs for xs,_ in sp if all(set(h.frac_formula(f[s]))<=set('Li P S F Cl Br I'.split()) for s in xs)])
