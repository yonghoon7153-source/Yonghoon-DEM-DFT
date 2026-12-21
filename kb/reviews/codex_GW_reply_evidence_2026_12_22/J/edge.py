"""Small, offline synthetic tests. No model, jobs, phase downloads or release decisions."""
import ast, sys, math, itertools, json, statistics, collections
from pathlib import Path
from fractions import Fraction
import numpy as np
from ase.data import atomic_numbers
ROOT=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source').resolve()
def defs(path,names):
    text=(ROOT/path).read_text(encoding="utf8")
    body=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert len(body)==len(names)
    exec(compile(ast.Module(body=body,type_ignores=[]),path,'exec'),globals())
defs('tools/cascade/dissolution_energy.py', ['select_candidates','select_shell','shell_lp'])
print('Mock phases A, B, AB. Energies here are artificial algebra inputs only.')
ab=[{'material_id':mid,'formula_pretty':'AB','energy_above_hull':eh,'theoretical':th,'nsites':2,'deprecated':False} for mid,eh,th in (('low',.02,True),('obs',.15,False))]
sel=select_shell(ab,.1)
print('window=0.10 selection',[(d['material_id'],d['reason']) for d in sel])
print('null hull observation retained?',bool(select_shell([dict(ab[1],energy_above_hull=None)],.1)))
target={'A':1,'B':1}
base=[dict(name=k,counts={k:1},energy=0.) for k in target]
for name,ds in [('card literal 0.10',ab[:1]),('existing helper',sel)]:
    phases=base+[dict(name=d['material_id'],counts=target,energy={'low':-1,'obs':-2}[d['material_id']]) for d in ds]
    res=shell_lp(target,phases)
    print(name,res['winner'],'artificial objective',res['E_min_eV'])
# mass-balanced at full precision, nonzero residual from reporting rounded coefficient
x=shell_lp({'A':1},[dict(name='A3',counts={'A':3},energy=0)])
print('A3 coefficient',x['winner'][0]['alpha'],'reported balance residual',3*x['winner'][0]['alpha']-1)
print('Rank 5 combinations for nominal pool sizes',[(n,math.comb(n,5)) for n in (50,100,150)])
class LastStep:
    def __init__(self,*a,**kw): pass
    def run(self,**kw): self.n=kw["steps"];return True
    def get_number_of_steps(self):return self.n
FIRE=LastStep
CellFilter=lambda x:x
class Empty: pass
defs('tools/doping/run_uma_screening.py',['relax_structure'])
print('Mock FIRE returns True at limit, helper reports',relax_structure(Empty(),None,steps=1500)[1:])
C=json.loads((ROOT/'db/properties/space_htcs_estimand_2026_12_22.json').read_text(encoding='utf8'))['machine (도구가 읽는 칸)']
D=json.loads((ROOT/'db/properties/space_htcs_designs.json').read_text(encoding='utf8'))['designs']
print('Identifiers',len(D),'elements',len(set(d['M'] for d in D)), 'eligible',sum(d['shortlist_ok'] for d in D))
controls={d['id'] for d in C['controls']}
qrows=collections.defaultdict(list)
for d in D:
    if d['shortlist_ok']:qrows[d['M']].append(d['q'])
print('Eligible M count',len(qrows),'multiple-eligible-q only',{k:v for k,v in qrows.items() if len(v)>1})
print('Ni same element as in cathode',[(d['id'],d['shortlist_ok']) for d in D if d['M']=='Ni'])
for name,rows in [('all',D),('stage3 only',[d for d in D if d['id'] not in controls]),('eligible only',[d for d in D if d['shortlist_ok']])]:
    qs=collections.defaultdict(list)
    for d in rows:qs[d['q']].append(d['q']*atomic_numbers[d['M']]/20)
    xs=sum(qs.values(),[])
    pool=(sum(sum((x-statistics.mean(v))**2 for x in v) for v in qs.values())/(len(xs)-len(qs)))**.5
    iqr=float(np.diff(np.quantile(xs,[.25,.75],method='linear'))[0])
    print('qZ/20 toy all rows valid, G6, even w=.2:',name,len(rows),'IQR>=2w?',iqr>=.4,'SD>=w?',pool>=.2)
# Stricter U=0 implies all 3 good before 8 poor, so b's Mg-Zn and c automatic.
# choose the 5 target negatives among 8. Al must be inserted before their first position.
p=sum((Fraction(3+min(v),12) for v in itertools.combinations(range(1,9),5)),Fraction())/math.comb(8,5)/math.comb(11,3)
print('one-column U=0 with b,c exactly',p)
print('ideal homogeneous entropy vs one-M finite fixed cell combinatorics, P5 and Li1 only, absolute difference in w_floor units')
for n in [4,24]:
    print(n,(n-1)*math.log(n/(n-1))*8.617333e-5*823/.1)
print('All shortcut results are mathematical counterexamples only.')
