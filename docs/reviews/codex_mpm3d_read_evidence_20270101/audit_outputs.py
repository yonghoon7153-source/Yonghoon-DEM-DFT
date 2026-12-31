"""Mechanical consistency checks on the raw transcripts shipped with this review.
Never imports the measured code. Execute last, after saving all the *.txt inputs."""
from pathlib import Path
import ast
import math
import re
P=Path(__file__).resolve().parent
def lines(name):
    return (P/(name+".txt")).read_text(encoding="utf-8").splitlines()
def only(name,start):
    found=[s for s in lines(name) if s.startswith(start)]
    assert len(found)==1,(name,start,len(found))
    return found[0]
print("DEVELOPMENT_DATA_ONLY physics_result=false")
total=0
for name,n in [('test_summary',33),('transport',21),('shear',14)]:
    assert only(name,'Ran ').startswith('Ran %d tests'%n) and only(name,'OK')=='OK'
    total+=n
print('Official tests',total,'sum. Resource warning reported separately.',only('test_summary','rc '))
# Readback in held/open order.
rows=lines("readbacks")
ref=[]
for j,s in enumerate(rows):
    if not s.startswith('touch 0.05 '): continue
    amin=ast.literal_eval(s.split("areas ")[1].split(" back")[0])
    se=ast.literal_eval(rows[j+1][3:])
    am=ast.literal_eval(rows[j+2][3:])
    ref.append([float(s.split()[3]),amin['SE-SE'],se['network'],se['f_z'],se['f_z_inside'],am['f_z'],am['f_z_inside']])
quad=[[float(s.split()[i]) for i in (3,5)] for s in lines("independent") if s.startswith('   q 5 ')]
graph=[float(s.split()[-1]) for s in lines("independent") if s.startswith("   SE graph")][-2:]
def raw(name,key):
    r=lines(name)
    at=r.index(key)
    return [float(s.split()[-1]) for s in r[at+1:] if s.startswith("  z cut")][:4]
se=raw("independent_flow","TEST 4:0")
am=raw("electronic","AM only, scale and phase 4 0.0")
alt=[quad[j]+[graph[j]]+se[2*j:2*j+2]+am[2*j:2*j+2] for j in range(2)]
print("A4: metric, pinned_held, pinned_open, pinned_ratio, independent_held, independent_open, independent_ratio, relative_difference_%")
for j,metric in enumerate(['coverage','SE-SE','SE_graph','SE_z','SE_inside','AM_z','AM_inside']):
    a,b=[q[j] for q in ref]
    u,v=[q[j] for q in alt]
    r=b/a
    z=v/u
    delta=100*(z/r-1) if r else None
    print(metric,*(f"{x:.9f}" for x in (a,b,r,u,v,z)),f"{delta:+.5f}" if r else 'undefined')
    if j<5: assert abs(delta)<10
def axis(row):
    return row.split()[0] in {'x','y','z'} if row.strip() else False
solves=[s.split() for s in lines("budgets") if axis(s)]
print('true residual checks',len(solves),'max steps/true-scaled-residual/relative-work-error',
      *[max(float(s[j]) for s in solves) for j in (3,5,7)])
assert len(solves)==30
data=only('enclose','10 bounds').split()
val=float(only('enclose','radii').split('tool ')[1].split()[0])
assert val<.9*float(data[2])<float(data[3]) and float(data[7])>=4
assert only("butt","0.0 5.25 0.5 ").split()[6:11]==['[10]','0','0','0.0','0.0']
assert float(only("hairpin","PIN through").split()[-1])>100.
assert only("fourteen","shown finite").endswith("104 []")
assert '3.3e-05 left' in only('floating','  unmodified along x NOT_READ')
assert only('selection','registered forecast box at .01 intervals; all pass 50; tolerance 100').endswith("{'none': 5456}")
frames=[s.split() for s in lines('pads') if re.match(r'^\d+ load ',s)][-3:]
assert len(frames)==3
assert all(min(float(f[4]),float(f[5]))>=100 and float(f[6])<100 for f in frames)
assert float(only('pads','end of load A separation in cells mx').split()[-1])>16
print('P1 geometric bounds / butt / series / stage transition: reproduced in transcripts')
