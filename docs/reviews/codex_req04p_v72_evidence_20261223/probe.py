"""Synthetic v7.2 checks only. No solver, job, dump or result input."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
import io
import itertools as it
from pathlib import Path
import platform
import sys
import warnings

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import req04_weak_boundary as w
import test_req04_weak_boundary as t

print("Python",platform.python_version(),"NumPy",np.__version__)
S,T = w.HOLDS
base = {k:r for k,r in t.campaign().items() if k[1:3]==("10","211")}
A,B,C,D = base
assert (B[3],C[3],D[0]) == ("0.28","0.56","comp_fixed025")

def rows(b):
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))

def pack(bed):
    return w.package(t.PLAN,list(bed.values()),t.TESTS)

def active(p):
    return {(r["run_id"],r["state"]):r for r in rows(p.files["verdicts.csv"])
            if r["run_id"] in {w.run_id(*k) for k in base}}

def at(p,k,s):
    return active(p)[w.run_id(*k),s]

def count(p):
    v = Counter(r["verdict"] for r in active(p).values())
    assert sum(v.values())==8 and len(p.files)==1+3*v["GO"]
    return v["GO"],v["HOLD"],v["N/A"]

def force(r,s,func):
    return t.with_hold(r,s,forces=func(dict(r.holds[s].forces)))

def field(r,s,k,values):
    return force(r,s,lambda f:{i:v[:k]+(values[i],)+v[k+1:] if i in values else v for i,v in f.items()})

def code(p):
    return sorted({x["reasons"] for x in active(p).values()})

print("101 GO HOLD NA, number of support files, public reasons")
assert count(pack(base))==(8,0,0)
for text in ("0.904000399","0.9040004","0.904000401"):
    over = 200*abs(F(text)-F("0.9")) > F("0.80008")
    z = field(base[C],S,1,{36:text})
    for mode in ("complete","one","same_id_both","all_C","all_C_but_one","comp_only"):
        now = dict(base)
        now[C] = z
        ids = set(z.holds[S].forces)
        if mode in ("one","same_id_both"):
            now[C] = field(z,S,1,{31:None})
        if mode=="same_id_both":
            now[B] = field(base[B],S,1,{31:None})
        if mode.startswith("all_C"):
            now[C] = field(z,S,1,dict.fromkeys(ids if mode=="all_C" else ids-{36}))
        if mode=="comp_only":
            now[D] = field(base[D],S,1,{35:None})
        p = pack(now)
        damaged = mode in ("one","same_id_both","all_C_but_one")
        fail = over and mode in ("complete","comp_only")
        want = (0,8,0) if damaged or fail else (6,2,0) if mode=="comp_only" else (8,0,0)
        print(text,mode,count(p),len(p.files)-1,code(p))
        assert count(p)==want
        assert ("wcheck_fail" in at(p,B,S)["reasons"]) == fail
        assert ("wcheck_tech_hold" in at(p,B,S)["reasons"]) == damaged
        if mode=="all_C":
            row = next(r for r in rows(p.inside) if r["run_id"]==w.run_id(*B) and r["state"]==S)
            assert row["s4_wcheck_components"]=="normal_only"

print("102 mixed-width end crossing and event at end vs end+1")
def offset(r,delta,wide):
    def conv(v):
        n = int(v)+delta
        return n if not wide else next(typ(n) for typ in (np.uint16,np.uint32,np.int64,np.uint64)
                                       if n<=np.iinfo(typ).max)
    return r._replace(S3_step=conv(r.S3_step),breaks=tuple((i,conv(s)) for i,s in r.breaks),
                      holds={s:h._replace(records=tuple((conv(i),p,v) for i,p,v in h.records),
                                          dump_step=conv(h.dump_step)) for s,h in r.holds.items()})

with warnings.catch_warnings():
    warnings.simplefilter("error")
    for ceiling in (2**16,2**32,2**63):
        delta = ceiling-20000
        for late,over in it.product((0,1),(0,1)):
            b = dict(base)
            r = base[D]._replace(breaks=((34,15400+late),(35,25700)))
            if late:
                r = force(r,S,lambda f:{**f,34:base[B].holds[S].forces[34]})
            b[D] = r
            if over:
                b[C] = field(base[C],T,1,{36:"0.904000401"})
            a,d = [{k:offset(r,delta,width) for k,r in b.items()} for width in (False,True)]
            p,q = pack(a),pack(d)
            end,why = w.settle(d[C].holds[T].records,"3.0",d[C].holds[S].dump_step)
            print(ceiling,late,over,end,count(q),"all bytes equal",p==q)
            assert not why and type(end) is int and end==25700+delta
            assert p==q and count(q)==((0,8,0) if over else (8,0,0))
            if not over:
                faces = rows(q.files[at(q,D,S)["faces_file"]])
                assert sum(int(f["n_alive"]) for f in faces)==6+late

print("103 fixed-point oracle, central cell, 6 different neighbours, signed normals")
def cell(axis,scale,gap):
    # Total 10**15 fixed-point units.  +gap on one face, -gap on its opposite.
    out = []
    for k in range(3):
        for sign in (-1,1):
            num = 10**15//(4 if k==axis else 8) + sign*gap*(k==axis)
            n = tuple(str(float(sign*(k==j))) for j in range(3))
            out.append((1,len(out)+2,str(Decimal(num).scaleb(scale-15)),n))
    return out

n = 0
for axis,scale,gap,plate in it.product(range(3),(-5,0,4),range(495,506),(False,True)):
    faces = cell(axis,scale,gap)
    expect = (axis<2 or not plate) and 2*abs(gap)*10**12 > 10**15
    cells = {i:(plate if i==1 else False) for i in range(1,8)}
    for ordered in (faces,faces[::-1],[(j,i,a,tuple(str(-float(x)) for x in nv)) for i,j,a,nv in faces]):
        assert (1 in w.open_cells(cells,ordered))==expect
        n+=1
print("central cell checks",n,"differences 0")
f = cell(0,0,500)
print("equality, registered default vs explicit Fraction vs legacy float, central open?",
      [1 in w.open_cells(cells,f,*args) for args in ((),(F(1,10**12),),(1e-12,))])
print("legacy float exactly",F(1e-12),"below registered tolerance",F(1e-12)<F(1,10**12))

print("103 full grid and fresh copy, |v-u|/(5u+v) vs 1e-12")
r,plan,ring = t.TestV71.grid()
for u,v in [("0.999999999999",s) for s in
            ("1.0000000000049998","1.000000000005","1.0000000000050002")]:
    assert w.canon(u)==u and w.canon(v)==v
    signed = 10**12 * abs(Decimal(v)-Decimal(u)) - 5*Decimal(u)-Decimal(v)
    z = t.from_the_area_tool(r,[face._replace(A_GB_um2=v if face.face_id==ring[0] else u) for face in r.faces])
    both = [c.verdict for c in w.decide(plan,[z],t.TESTS) if c.checked]
    p = w.package(plan,[z],t.TESTS)
    reread = [len(w.read_face_copy(data,sha256(data).hexdigest()))
              for name,data in p.files.items() if name.endswith("__faces.csv")]
    print("u,v",u,v,"residual",signed,"verdicts",both,"files",len(p.files)-1,"fresh faces",reread)
    assert (both,len(p.files)-1,reread)==((["GO"]*2,6,[99,99]) if signed<=0 else (["HOLD"]*2,0,[]))

print("104 all public bytes, 3 independent inner bonds, 27 histories, either hold hidden")
ids = (31,33,35)
runs = {}
for k,r in base.items():
    f = {i:base[C if k==C else B].holds[S].forces[i] for i in ids}
    runs[k] = r._replace(bonds=tuple(b for b in r.bonds if b.bond_id in ids),
                         breaks=(),holds={s:h._replace(forces=f) for s,h in r.holds.items()})
assert count(pack(runs))==(8,0,0)
def manifest(files):
    return tuple(sorted((n,sha256(data).hexdigest()) for n,data in files.items()))
def hide(r,s,mode):
    f = dict(r.holds[s].forces)
    if mode in ("lost","two","three"):
        f.pop(min(f))
    if mode in ("unread","two","three"):
        f = {i:(None,)+v[1:] for i,v in f.items()}
    if mode in ("unknown","three"):
        f[77] = ("1.0",)*4
    return t.with_hold(r,s,forces=f)

for target,blocked in it.product((D,B),(S,T)):
    groups = defaultdict(dict)
    equal = 0
    for hist in it.product((0,1,2),repeat=3):  # 0 before S, 1 between S and T, 2 survives T
        times = dict(zip(ids,hist))
        ev = tuple((b,(9000,21000)[h]) for b,h in times.items() if h<2)
        r = runs[target]._replace(breaks=ev)
        for j,s in enumerate((S,T)):
            r = force(r,s,lambda f:{i:v for i,v in f.items() if times[i]>j})
        other = T if blocked==S else S
        visible = tuple(sorted(r.holds[other].forces))
        hidden = tuple(sorted(r.holds[blocked].forces))
        p = pack({**runs,target:hide(r,blocked,"unknown")})
        assert count(p)==(7,1,0) and at(p,target,other)["verdict"]=="GO"
        assert at(p,target,blocked)["reasons"]=="survivor_dump_fault"
        inside = next(x for x in rows(p.inside) if x["run_id"]==w.run_id(*target)
                      and x["state"]==blocked and x["population"]=="inner"
                      and x["orient_bin"]=="all" and x["rows"]=="all_faces")
        groups[visible][hidden] = (manifest(p.files),inside["phi_area_total"])
        if target==D and hidden:
            for mode in ["lost","unread"]+(["two","three"] if len(hidden)>1 else []):
                q = pack({**runs,target:hide(r,blocked,mode)})
                assert q.files==p.files
                equal+=1
    assert sum(len(g) for g in groups.values())==27
    assert len(groups)==8
    assert all(len({m for m,v in g.values()})==1 for g in groups.values())
    levels = sorted((len(g),len({v for m,v in g.values()})) for g in groups.values())
    print(target[0],blocked,"(histories, hidden phi levels) per visible subset",levels,
          "extra fault combinations byte-equal",equal)
    assert levels==[(1,1)]+[(2,2)]*3+[(4,3 if target==D else 4)]*3+[(8,4 if target==D else 8)]
print("OK")
