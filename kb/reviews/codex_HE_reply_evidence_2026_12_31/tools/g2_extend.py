"""HE audit: repeat the frozen G2 construction on ALL non-legacy GGA formulas.
No DFT, MLP, MP API or cluster. Python + numpy + pymatgen. Entries keep the energy as in the snapshot.
Output path is optional. Original command's HE scope is derived from pinned file lines 556-561.
"""
from pathlib import Path
import sys, os, math, json,lzma,re,itertools, hashlib, warnings, time, collections,importlib.metadata as meta
for var in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[var]='1'
BASE=Path(__file__).resolve().parents[1]
R=BASE/'snapshot'
V=json.loads((R/'db/raw/cascade_neutral_recalc_2026_12_28/values.json').read_text('utf-8'))
rows=json.loads((R/'db/properties/cascade_neutral_roster_2026_12_28.json').read_text('utf-8'))['rows']
S0={'host','design','metal_only','anion_only'}
prior={r['formula'] for r in rows if r['kind'] in S0}
new={r['formula'] for r in rows if r['kind']=='site_swap'} - prior
sw={r['formula'] for r in rows if r['kind']=='site_swap' and r['name'].endswith('/metal')}
lanes=[('half','Li0.5NiO2',None),('li','Li',None),('full','LiNiO2',None),('half_co','Li0.5CoO2',None),('full_co','LiCoO2',None)]+[(f'{l}@{v:.2f}',c,v) for c,l in [('LiNiO2','ni'),('LiCoO2','co')] for v in (2.50,2.75,3.,3.25,3.5,3.75,4.,4.25)]
def init():
    global P,GP,Element,Composition,I,GI,Entry,DB
    from pymatgen.analysis.phase_diagram import PhaseDiagram as P, GrandPotentialPhaseDiagram as GP
    from pymatgen.core import Element, Composition
    from pymatgen.analysis.interface_reactions import InterfacialReactivity as I,GrandPotentialInterfacialReactivity as GI
    from pymatgen.entries.computed_entries import ComputedEntry as Entry
    warnings.filterwarnings('ignore')
    DB={}
    for k in ['GGA_GGA+U','r2SCAN']:
        with lzma.open(R/f'db/raw/mp_snapshot_2026_09_28/thermo_{k}.jsonl.xz','rt') as t:
            DB[k]=[(set(b[2]),b) for line in t if isinstance(b:=json.loads(line),list)]
def work(obj):
    (pool,chem),cases=obj
    st=set(chem)
    ents=[Entry(Composition(b[2]),b[5]*b[3],entry_id=b[0]+'-'+pool) for a,b in DB[pool] if a<=st]
    pd=P(ents)
    mu=min(e.energy_per_atom for e in ents if e.composition.reduced_formula=='Li')
    v=V['values' if pool=='GGA_GGA+U' else 'r2scan']
    gp={}; out=[]
    for f,(key,elec,vt) in cases:
        c,d=Composition(f),Composition(elec)
        if vt is None:ir=I(c,d,pd,use_hull_energy=True)
        else:
            if vt not in gp:gp[vt]=GP(ents,{Element('Li'):mu-vt})
            ir=GI(c,d,gp[vt],pd_non_grand=pd,include_no_mixing_energy=True,use_hull_energy=True)
        val=min(float(x[2]) for x in ir.get_kinks())
        assert math.isfinite(val)
        out.append([pool,f,key,round(val,12),round(abs(val-v[f][key][0]),12)])
    return out
def main():
    import multiprocessing as mp
    want=collections.defaultdict(list)
    for k,forms,what in [('GGA_GGA+U',prior|new,lanes),('r2SCAN',set(V['r2scan']),lanes[:2])]:
        for f in sorted(forms):
            for a in what:
                c=tuple(sorted(set(re.findall('[A-Z][a-z]?',f+a[1]))|{'Li'}))
                want[k,c].append((f,a))
    tasks=sorted(want.items(),key=lambda v:(not any(f in new for f,_ in v[1]),-len(v[1]),v[0]))
    results=[];jobs=int(os.environ.get('HE_JOBS','2'));started=time.time()
    with mp.get_context('spawn').Pool(jobs,initializer=init) as pool:
        for n,x in enumerate(pool.imap_unordered(work,tasks),1):
            results.extend(x)
            if n%15==0 or n==len(tasks):print('chemical systems',n,'/',len(tasks),'points',len(results),'elapsed',int(time.time()-started),flush=True)
    def stats(x):return dict(n=len(x),max_abs_eV_per_atom=max(y[4] for y in x),over=sum(y[4]>2e-5 for y in x),worst=max(x,key=lambda y:y[4])[:3])
    r2=[v for v in results if v[0]=='r2SCAN']
    g=[v for v in results if v[0]!='r2SCAN']
    out=dict(versions={n:meta.version(n) for n in ('pymatgen','numpy','scipy')},original_set=stats([v for v in g if v[1] in prior]),additional_swaps=stats([v for v in g if v[1] in new]),missing_V2=stats([v for v in g if v[1] in new&sw and v[2] in ('half','li')]),r2_check=stats(r2),n_swapped_metal_formulas=len(sw),n_missing_swapped_metal_formulas=len(sw-prior),n_missing_swapped_all=len(new),n_original_formulas=len(prior))
    print(json.dumps(out))
    assert len(g)==(len(prior)+len(new))*21 and len(r2)==len(V['r2scan'])*2
    out['columns']=['table','formula','lane','pmg_eV_per_atom_or_nonLi_atom','absolute_deviation_from_stored']
    out['points']=sorted(results)
    if len(sys.argv)>1: Path(sys.argv[1]).write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8',newline='\n')
    assert all(x[4]<=2e-5 for x in results)
if __name__=='__main__':main()
