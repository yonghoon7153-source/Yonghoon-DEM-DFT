"""Independent, standard library only. Python 3.10+. No calculator or network.
Run: python geometry.py [path-to-cd0a03148-tree]
Default tree: ../source relative to this file. Uses the specific cubic P1 CIF.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
from math import dist, sqrt
from pathlib import Path
import json
import sys

root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source'
def read(relpath):
    b = (root/'db'/relpath).read_bytes()
    print(relpath, sha256(b).hexdigest())
    return b.decode('utf8')

cif = read('structures/comp1_V0_k444.cif')
designs = json.loads(read('properties/space_htcs_designs.json'))['designs']
card = json.loads(read('properties/space_htcs_estimand_2026_12_22.json'))
machine = next(v for k,v in card.items() if k.startswith('machine'))
assert len(designs)==len({d['id'] for d in designs})==76
assert len({d['M'] for d in designs})==58
assert sum(d['shortlist_ok'] for d in designs)==48
controls = {d['id']:d['class'] for d in machine['controls']}
cells = Counter()
group = defaultdict(list)
elig = defaultdict(list)
sizes = Counter()
for d in designs:
    m,q,kid = d['M'],d['q'],d['id']
    assert len(d['cells'])==1+int(q in (3,4))
    assert {c['site'] for c in d['cells']}==({'Li'} if q<3 else {'Li','P'} if q<5 else {'P'})
    status = 'map' if kid not in controls else 'record' if controls[kid]=='기록만' else 'gate'
    if d['shortlist_ok']:
        elig[status].append(kid)
    for c in d['cells']:
        p = 4-int(c['site']=='P')
        expected = {'Li':44-q-5*p,'P':p,'S':20,'Cl':4,m:1}
        assert expected==c['counts'] and sum(expected.values())==c['n_atoms']
        sizes[c['n_atoms']] += 1
        cells[status] += 1
        group[c['site']+str(q)].append((kid,status))
assert cells==dict(gate=19,record=5,map=98)
print('cell counts',dict(cells),'atoms:frequency',dict(sorted(sizes.items())))
print('eligible',[(k,len(v)) for k,v in sorted(elig.items())], 'eligible record ids',elig['record'])
print('G5 doubled-host sizes by site',[(d['id'],c['site'],52+c['n_atoms']) for d in designs
       if d['id'] in ('Ag1','Si4','Y3') for c in d['cells']])

rows = [line.split() for line in cif.splitlines() if line.strip()]
a,b,c = [float(row[1]) for row in rows if row[0].startswith('_cell_length')]
assert a==b==c and all(float(row[1])==90 for row in rows if row[0].startswith('_cell_angle'))
sites = defaultdict(list)
for row in rows:
    if row[0] in ('S','Cl','Li','P'):
        assert float(row[2])==float(row[6])==1
        sites[row[0]].append(tuple(a*float(x) for x in row[3:6]))
assert {e:len(v) for e,v in sites.items()}==dict(Li=24,P=4,S=20,Cl=4)
Li,P = sites['Li'],sites['P']
an = sites['S']+sites['Cl']

def sub(u,v):
    return tuple(x-y for x,y in zip(u,v))
def dot(u,v):
    return sum(x*y for x,y in zip(u,v))
def cross(u,v):
    x,y,z = u
    X,Y,Z = v
    return (y*Z-z*Y,z*X-x*Z,x*Y-y*X)
def pbc(u,v):
    return sqrt(sum(((x-y+a/2)%a-a/2)**2 for x,y in zip(u,v)))

# Structural predicate counterexample only. Li1 -> hypothetical monovalent
# dopant leaves P and anion positions unchanged. Then swap one free S with
# one Cl, leaving the box unchanged. Neither operation simulates a trajectory.
def g2_ps(sites_s):
    return [sum(pbc(p,s)<2.5 for s in sites_s) for p in P]
assert g2_ps(sites['S'])==[4]*4
swaps=[(i+1,j+1) for i,s in enumerate(sites['S']) for j,cl in enumerate(sites['Cl'])
       if g2_ps(sites['S'][:i]+[cl]+sites['S'][i+1:])==[4]*4]
print('G2 P-S counts before',g2_ps(sites['S']),'and after swapping S17 with Cl1',
      g2_ps(sites['S'][:16]+[sites['Cl'][0]]+sites['S'][17:]),
      'volume ratio 1, S/Cl swaps passing both geometry tests',len(swaps))
assert (17,1) in swaps

# Every point lies within half a grid diagonal of a grid node. Hence R bounds
# empty-ball radius and 2R bounds the distance between any two sphere contacts.
# Enumerate every 4-contact ball (no Delaunay package), anchoring the least
# indexed of its four anions in the central box, retaining empty spheres.
n=12
R=max(min(pbc(v,z) for z in an) for v in product([a*i/n for i in range(n)],repeat=3))+sqrt(3)*a/(2*n)
assert 2*R < a  # one image per species/site index in a ball, no shifts beyond +/-1
holes=[]
for i,origin in enumerate(an):
    neighbors=[]
    for v in an[i+1:]:
        for shift in product([-a,0,a], repeat=3):
            point=sub(v,shift)
            if dist(origin,point)<=2*R:
                neighbors.append(sub(point,origin))
    for u,v,w in combinations(neighbors,3):
        if max(dist(u,v),dist(v,w),dist(w,u))>2*R:
            continue
        x,y,z=cross(v,w),cross(w,u),cross(u,v)
        det=dot(u,x)
        if abs(det)<1e-9:
            continue
        r=[val/2/det for val in (dot(u,u),dot(v,v),dot(w,w))]
        delta=[dot(r,t) for t in zip(x,y,z)]
        radius=sqrt(dot(delta,delta))
        if radius>R:
            continue
        center=tuple((s+d)%a for s,d in zip(origin,delta))
        if all(pbc(z,center)>=radius-1e-8 for z in an) and all(pbc(z,center)>1e-7 for z in holes):
            holes.append(center)
def retained(threshold):
    return [h for h in holes if min(pbc(h,v) for v in Li)>=threshold and min(pbc(h,v) for v in P)>=2.6]
empty=retained(2)
print('empty-ball bound %.6f A'%R, 'holes',len(holes),'empty at 1.9/2.0/2.2 A',[len(retained(t)) for t in (1.9,2,2.2)])
assert len(holes)==136 and retained(1.9)==empty==retained(2.2) and len(empty)==28

# Fit cubic signed permutations anchored at each possible Cl1 image. Retain
# bijections with max error <= 0.2 A on the host and <= 0.4 A on the holes.
def match(points,rot,offset):
    distances,indices=zip(*(min((pbc(sub(rot(v),offset),w),j) for j,w in enumerate(points)) for v in points))
    return max(distances) if len(set(indices))==len(points) else float('inf'),indices

ops=[]
errors=[]
for perm in permutations(range(3)):
    for sign in product((-1,1),repeat=3):
        def rot(v):
            return tuple(v[i]*s for i,s in zip(perm,sign))
        for target in sites['Cl']:
            offset=sub(rot(sites['Cl'][0]),target)
            maps=[match(pts,rot,offset) for pts in (sites['Cl'],P,sites['S'],Li)]
            err=max(x for x,m in maps)
            if err<=.2:
                hole_err,hp=match(empty,rot,offset)
                assert hole_err<=.4
                errors.append(err)
                ops.append((maps[3][1],maps[1][1],hp))
assert len(set(ops))==len(ops)==16
for g,h in product(ops,repeat=2):
    assert tuple(tuple(u[j] for j in v) for u,v in zip(g,h)) in ops
print('operations by host tolerance (A), fixed Cl anchoring',[(tol,sum(e<=tol for e in errors)) for tol in (1e-4,.001,.01,.2)])
print('largest accepted host mismatch (A)',round(max(errors),7))
print('type,designs,gate_cells,unsym,orbits,near_all,near_any,mixed_all_orbits,mixed_any_orbits,base_coverage_pct')
for label in ('Li1','Li2','Li3','Li4','P3','P4','P5','P6','P7','host'):
    site=0 if label.startswith('Li') or label=='host' else 1
    target=[Li,P][site]
    src=2 if label in ('P3','P4','host') else 0
    pool=[Li,P,empty][src]
    k=1 if label=='host' else int(label[-1])-1 if site==0 else abs(5-int(label[-1]))
    orbit=defaultdict(set)
    for m,pos in enumerate(target):
        for vs in combinations(range(len(pool)),k):
            if site==src and m in vs: continue
            if src==2 and k==2 and pbc(pool[vs[0]],pool[vs[1]])<2: continue
            key=min((g[site][m],tuple(sorted(g[src][i] for i in vs))) for g in ops)
            orbit[key].add((m,vs))
    # For each orbit test all members. "All near" requires each compensator
    # within 4.5 A of M. "Any near" requires >=1 compensator within 4.5 A.
    near=[]
    for criterion in [all,any]:
        flags=[{criterion(pbc(target[m],pool[v])<=4.5 for v in vs) for m,vs in members} for members in orbit.values()]
        near.append((flags.count({True}),sum(len(v)>1 for v in flags)))
    N=len(orbit)
    print(label,len(group[label]),sum(s=='gate' for _,s in group[label]),
          sum(map(len,orbit.values())),N,*(v[0] if k and label!='host' else '-' for v in near),
          *(v[1] for v in near),round(100*min(40,N)/N,3) if label!='host' else '-',sep=',')
    assert N==machine['geometry']['서로_다른_배치'].get(label,45)
    if N>40 and label!='host':
        # Illustrative sampling only: select 20 near uniformly, then 20
        # remaining uniformly, without replacement, one vote per orbit.
        for rule,(b,mixed) in zip(('all','any'),near):
            assert mixed==0 and b>=20
            far=20/(N-20)
            close=20/b+(1-20/b)*far
            print('  %s-near inclusion near=%.6f far=%.6f'%(rule,close,far))

print('doubled-host examples: integer rows, shortest starting M image (A)')
for rows in (((2,0,0),(0,1,0),(0,0,1)),((1,1,0),(1,0,1),(0,1,1))):
    assert abs(dot(cross(*rows[:2]),rows[2]))==2
    # First lattice contains a unit vector. Second is even-parity and
    # contains (1,1,0), so squared lengths are bounded below by 1 and 2.
    shortest2=min(sum(dot(v,col)**2 for col in zip(*rows)) for v in product((-1,0,1),repeat=3) if any(v))
    print(rows, round(a*sqrt(shortest2),6))
