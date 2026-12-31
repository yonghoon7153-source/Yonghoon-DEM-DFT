"""Post hoc formula support and sensitivity checks. No raw MP correction is reconstructed.
All tests use the independent dual formulation, no API calls. Affine terms are artificial
diagnostics; scaling a target phase here is NOT the MP2020 uncorrection.
"""
from he_common import *
from dual import Chem,unit
import lzma
def norm(c):return tuple(sorted((k,round(float(v)/sum(c.values()),9)) for k,v in c.items()))
def snapshot(therm):
    with lzma.open(DB/f'thermo_{therm}.jsonl.xz','rt') as f:
        return [b for line in f if isinstance(b:=json.loads(line),list)]
def subset(base,phases):
    # New object for each perturbation so cached matrices cannot leak across cases.
    c=object.__new__(Chem)
    c.db=phases;c.li=min(e/a['Li'] for el,a,e in phases if el=={'Li'})
    return c
def cnt(g,sel,fn):return {l:sum(fn(g[s][l]) for s in sel) for l in SIDES}
def main(path):
    A=Chem();B=Chem('r2SCAN')
    sr=snapshot('r2SCAN');sg=snapshot('GGA_GGA+U')
    rn={norm(x[2]) for x in sr};gn={norm(x[2]) for x in sg};support=rn&gn
    byidg={x[0] for x in sg};byidr={x[0] for x in sr}
    # Require shared normalized stoichiometry, but not a common structure. These are formula-level tests only.
    common_A=subset(A,[ph for ph in A.db if norm(ph[1]) in support])
    common_B=subset(B,[ph for ph in B.db if norm(ph[1]) in support])
    same_id=byidg&byidr
    id_A=subset(A,[ph for ph,p in zip(A.db,sg,strict=True) if p[0] in same_id])
    id_B=subset(B,[ph for ph,p in zip(B.db,sr,strict=True) if p[0] in same_id])
    affine=subset(A,[(names,c,e+.4*c.get('S',0)-.5*c.get('O',0)) for names,c,e in A.db])
    p4=norm(parse('Li3P1O4'))
    def perturb(s):
        return subset(A,[(n,c,e+(s*sum(c.values()) if norm(c)==p4 else 0.)) for n,c,e in A.db])
    src={s for s in NEW if all(f in V['r2scan'] for f in case(s)[:2])}
    selected=sorted(src);nmiss={}
    for s in sorted(set(NEW)-src):
        missing={p for f in case(s)[:2] for p in V['r2scan_missing'].get(f,[])}
        nmiss[s]={p:sorted({z[1] for z in sr if norm(z[2]) in {norm(x[2]) for x in sg if x[1]==p}}) for p in missing}
    results={};summary={}
    for name,table in [('gga',A),('r2',B),('common_gga',common_A),('common_r2',common_B),('id_gga',id_A),('id_r2',id_B),('uniform_shift',affine),('phosphate_lower_48',perturb(-.048)),('phosphate_raise_48',perturb(.048))]:
        sel=selected if name in ('common_r2','r2','common_gga','id_gga','id_r2') else NEW
        data={}
        for s in sel:
            x,m,*_=case(s)
            data[s]={l:1000*(table.rx(x,CLOSED[l])-table.rx(m,CLOSED[l])) for l in SIDES}
        results[name]=data
        summary[name]=dict(n=len(sel),both_positive=sum(min(v.values())>0 for v in data.values()),range={l:triple(q[l] for q in data.values()) for l in SIDES})
    for x,y in [('uniform_shift','gga'),('common_gga','gga'),('common_r2','r2'),('id_gga','gga'),('id_r2','r2')]:
        summary[x]['max_shift_from_native_meV_atom']=max(abs(results[x][s][l]-results[y][s][l]) for s in results[x] for l in SIDES)
    assert summary['uniform_shift']['max_shift_from_native_meV_atom']<1.e-5
    meta=dict(n_gga_formulas=len(gn),n_r2_formulas=len(rn),n_shared_formula=len(support),n_shared_material_id=len(same_id),missing_formula_match_in_r2=nmiss)
    print(meta);print(summary)
    save(dict(caution='Post hoc. Mixed energies use the same snapshot, never mixing two functionals within one hull. ID matching is not a structure proof. Noise and uniform shifts are not actual correction withdrawal.',meta=meta,summary=summary,O_meV_per_mixed_atom=results),path)
if __name__=='__main__':main(sys.argv[1])
