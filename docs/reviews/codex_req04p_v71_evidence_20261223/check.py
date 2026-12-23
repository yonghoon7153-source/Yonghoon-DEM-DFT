"""Synthetic data only. From the repository root run run.py independent."""
from collections import Counter
import csv
from fractions import Fraction as F
import io
import math
from pathlib import Path
import platform
import sys
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import numpy as np
import req04_weak_boundary as w
import test_req04_weak_boundary as t

print("Python", platform.python_version(), "numpy", np.__version__)
S,T = w.HOLDS
bed = {k:r for k,r in t.campaign().items() if k[1:3] == ("10","211")}
A,B,C,D = bed
assert (B[3],C[3],D[0]) == ("0.28","0.56","comp_fixed025")

def pack(d, plan=t.PLAN):
    return w.package(plan, list(d.values()), t.TESTS)

def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))

def one(p,k,s):
    return next(x for x in rows(p.files["verdicts.csv"]) if x["run_id"]==w.run_id(*k) and x["state"]==s)

def show(p):
    return (dict(sorted(Counter(row["verdict"] for row in rows(p.files["verdicts.csv"])
                                if row["reasons"]!="run_missing").items())),len(p.files)-1)

def inner(p,k,s):
    return next(x for x in rows(p.inside) if x["run_id"]==w.run_id(*k) and x["state"]==s
                and x["population"]=="inner" and x["orient_bin"]=="all" and x["rows"]=="all_faces")

def shear(r,s,b,value):
    f=dict(r.holds[s].forces)
    f[b]=f[b][:1]+(value,)+f[b][2:]
    return t.with_hold(r,s,forces=f)

print("campaigns", [len(pack(d).files) for d in (t.campaign(),t.mixed_campaign())])
print("columns",len(w.VERDICT_COLUMNS),len(w.INSIDE_VERDICT_COLUMNS))
print("honest subsets",[(m,show(pack({k:bed[k] for i,k in enumerate(bed) if (m>>i)&1}))) for m in range(1,16)])
print("percent", [w._percent(F(x),F(y)) for x,y in [(0,1),(1,5001),(1,2112),(99999,100000),(1,1)]])

print("ONE-SIDED INNER VALUE")
# Necessary bound for any passing completion when no inner ID is missing on both sides.
b=bed[B].holds[S].forces
c=bed[C].holds[S].forces
K=max(abs(F(q[i][1])) for q in (b,c) for i in (31,32,33,34,35) if q is not c or i!=31)
upper=max(K,abs(F(b[31][1]))*200/199)
print("known",b[31][1],"K",K,"conditional max D",upper,"bound",upper/200)
for val in ("0.9040004","0.904000401","1.0"):
    delta=abs(F(val)-F(b[36][1]))
    print("id36",val,"delta",delta,"excess over conditional bound",delta-upper/200)
    z=shear(bed[C],S,36,val)
    for j,x in ((37,None),(31,None),(31,"0.4"),(31,"1.0"),(31,"1000.0")):
        p=pack({**bed,C:shear(z,S,j,x)})
        print("missing or set",j,x,show(p),repr(one(p,C,S)["reasons"]),inner(p,C,S)["s4_wcheck_components"])
    p=pack({**bed,B:shear(bed[B],S,31,None),C:shear(z,S,31,None)})
    print("both missing; large common value possible",show(p))
    print("completion 1000 on both sides",show(pack({**bed,B:shear(bed[B],S,31,"1000.0"),C:shear(z,S,31,"1000.0")})))

print("STEP TYPES")
def shifted(r,mode):
    def cast(i):
        v=42000+i
        if mode=="one" and v==57700:
            return np.uint16(v)
        if mode=="chunk":
            return np.uint16(v) if v<65536 else np.uint32(v)
        if mode=="wide":
            return np.uint32(v)
        return v
    holds={s:h._replace(records=tuple((cast(i),a,b) for i,a,b in h.records),
                        dump_step=cast(h.dump_step)) for s,h in r.holds.items()}
    return r._replace(S3_step=cast(r.S3_step),breaks=tuple((j,cast(i)) for j,i in r.breaks),holds=holds)
for v in (None,"1.0"):
    z=bed[C] if v is None else shear(bed[C],T,36,v)
    for mode in ("int","wide","one","chunk"):
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            d={k:shifted(r,mode if k==C else "int") for k,r in {**bed,C:z}.items()}
            rr=d[C].holds[T].records
            end,why=w.settle(rr,"3.0",57400)
            p=pack(d)
            print(v,mode,"steps_valid",all(w._is_step(i) for i,_,_ in rr),
                  "end",int(end),why,"dump",int(d[C].holds[T].dump_step),show(p),repr(one(p,C,T)["reasons"]),
                  sorted({str(item.message) for item in ws}))

print("CLOSURE O24")
r,plan,ring=t.TestV71.grid()
def grid(z):
    return [(cell.state,cell.verdict,sorted(cell.why)) for cell in w.decide(plan,[z],t.TESTS) if cell.checked]
print("full",grid(r),"ring removed old mark",grid(r._replace(faces=tuple(f for f in r.faces if f.face_id not in ring))))
for u,v in (("0.9025","0.902500000005415"),("0.90253","0.9025300000054152")):
    faces=[f._replace(A_GB_um2=v if f.face_id==ring[0] else u) for f in r.faces]
    assert all(w.canon(x)==x for x in (u,v))
    z=t.from_the_area_tool(r,faces)
    q=abs(F(u)-F(v))/(5*F(u)+F(v))
    fl=abs(float(u)-float(v))/math.fsum([float(u)]*5+[float(v)])
    print(u,v,"exact ratio",q,float(q),"expect",("GO" if q<=F(1,10**12) else "HOLD"),
          "float",fl,"actual",grid(z),show(pack({D:z},plan)))

print("DISCLOSURE")
# Every S3 bond has a face; the external count and geometric exclusions
# then leave no unobserved off-face survivor.
seven={k:r._replace(bonds=tuple(x for x in r.bonds if x.bond_id!=38),
        holds={s:h._replace(forces={i:v for i,v in h.forces.items() if i!=38}) for s,h in r.holds.items()})
       for k,r in bed.items()}
print("all on faces baseline",show(pack(seven)))
def scenario(m,raw=False):
    r=seven[D]
    events=tuple((i,9000+i) for i in range(31,38) if i not in (31,33))
    if m=="dead":
        events+=((33,21000),)
    r=r._replace(breaks=events)
    r=t.with_hold(r,S,forces={i:r.holds[S].forces[i] for i in (31,33)})
    f={31:(None,)+r.holds[T].forces[31][1:]}
    if m=="read":
        f[33]=r.holds[T].forces[33]
    r=t.with_hold(r,T,forces=f)
    return r if raw else pack({**seven,D:r})

a,b,c=[scenario(m) for m in ("dead","read","lost")]
for p in (a,b,c):
    print("public",one(p,D,S)["verdict"],one(p,D,T)["verdict"],one(p,D,T)["reasons"],
          "inside phi",inner(p,D,T)["phi_area_total"])
print("one reason, two histories: same files",a.files==b.files)
print("changed files when both reasons",sorted(k for k in c.files if c.files[k]!=a.files[k]))
table=rows(c.files[one(c,D,S)["table_file"]])
for x in table:
    if x["orient_bin"]=="all" and x["rows"]=="all_faces":
        print("S external",*(x[k] for k in ("population","n_bond_S3","n_break_cum_since_S3","n_excluded_geom",
                                             "frac_excluded_geom_S3","A_face_um2","phi_area_total")))
print("T reconstructed from S",2*math.pi*0.25**2/1.34)
assert one(c,D,S)["verdict"]=="GO" and one(c,D,T)["verdict"]=="HOLD"
print("table reasons S",table[0]["exclusion_reasons"])
faces=rows(c.files[one(c,D,S)["faces_file"]])
active=[(f["face_id"],f["n_alive"],f["phi_f"]) for f in faces if int(f["n_alive"])]
print("S faces still bonded",active)
assert sum(int(x[1]) for x in active)==2
assert inner(c,D,S)["phi_area_total"]==inner(c,D,T)["phi_area_total"]
print("T phi = S phi, every face",all(x["phi_f"]==w.canon(y.phi) for x,y in zip(
    sorted(faces,key=lambda z:int(z["face_id"])),
    sorted(w.face_records(w.check_run(scenario("lost",True),t.TESTS,8).run,T),key=lambda z:z.face.face_id))))
# Other control: no normals at first hold; second hold identical.
def previous(step):
    r=bed[D]._replace(breaks=((34,step),(35,25700)))
    r=t.with_hold(r,S,forces={i:(None,)+u[1:] for i,u in bed[B].holds[S].forces.items() if i!=34 or step>15400})
    return pack({**bed,D:r})
p,q=previous(15400),previous(15500)
print("old channel identical outside",p.files==q.files,"inside differs",p.inside_verdicts!=q.inside_verdicts)

print("DIGEST IDENTITY")
r=bed[D]
r=r._replace(bonds=tuple(x for x in r.bonds if x.bond_id!=32),
             holds={s:h._replace(forces={i:v for i,v in h.forces.items() if i!=32}) for s,h in r.holds.items()})
for same in (False,True):
    z=r._replace(arm="main",S3_dump_sha256=r.S3_dump_sha256 if same else t.sha("separate"),
                 holds={s:h._replace(dump_sha256=t.sha("different"+s)) for s,h in r.holds.items()})
    p=pack({A:z,D:r})
    print("S3 same digest",same,show(p),repr(one(p,A,S)["reasons"]),repr(one(p,D,S)["reasons"]))
x=w.face_record(*t.two_bond_face(["0.25"],"0.19634954084936204","0.28"),S,"0.28")
print("last digit",x.phi,x.G,x.G>0.28)

print("B2 genuine omissions versus additional defects")
ex=shear(bed[C],S,36,"1.0")
dead=ex._replace(breaks=((37,9000),),holds={s:h._replace(forces={i:v for i,v in h.forces.items() if i!=37}) for s,h in ex.holds.items()})
for label,z in [("absent",None),("other_step",t.with_hold(ex,S,dump_step=15300)),("confirmed_break",dead),
                ("no_source",ex._replace(force_source="bond_local_force")),("no_S3",ex._replace(bonds=(),holds={s:h._replace(forces={}) for s,h in ex.holds.items()})),
                ("S3_step_NaN",ex._replace(S3_step=math.nan)),("partial_window",t.with_hold(ex,S,records=ex.holds[S].records[1:])),
                ("missing_row",t.with_hold(ex,S,forces={i:v for i,v in ex.holds[S].forces.items() if i!=37}))]:
    inputs=dict(bed)
    if z is None:
        del inputs[C]
    else:
        inputs[C]=z
    p=pack(inputs)
    print(label,show(p),"C",repr(one(p,C,S)["reasons"]),"neighbor",repr(one(p,B,S)["reasons"]))

print("PA71-09 comparison-only discrepancy")
for label,z in [("dt",bed[D]._replace(setup=bed[D].setup[:2]+("1e-05",))),
                ("mpi",bed[D]._replace(setup=(t.sha("lmp"),16,"2.5e-05"))),
                ("R",bed[D]._replace(particles=(bed[D].particles[0]._replace(R_um="0.52"),)+bed[D].particles[1:]))]:
    print(label,show(pack({**bed,D:z})))
