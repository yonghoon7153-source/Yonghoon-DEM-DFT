#!/usr/bin/env python3
"""Q5: single sentences of 7-3 .. 7-5 against the module."""
import random
from atk import *
A,B=HOLDS
def v(runs,k,s): x=look(runs)[k,s]; return f"{x[0]} {sorted(x[1])}"
print("(1) L480: words not known, records out of order, non-finite force ... '모두 input_defect = 그 런의 기술 HOLD'  -> both cells of the run")
for name,key,fn in (("unknown rho word at 2.5",KM["0.56"],lambda r:hold(r,A,rho_class="?")),("rho word missing at 2.5",KM["0.56"],lambda r:hold(r,A,rho_class=None)),
                    ("3.0 records start before the 2.5 hold ends",KM["0.56"],lambda r:hold(r,B,records=tuple((m-300,p,q) for m,p,q in r.holds[B].records),dump_step=END[B]-300)),
                    ("S3 step after the first record of 2.5",KM["0.56"],lambda r:r._replace(S3_step=5101)),
                    ("non-finite F_s at 2.5, comparison arm",KC,lambda r:fset(r,A,37,1,"nan")),("infinite F_n at 3.0, comparison arm",KC,lambda r:fset(r,B,37,0,"inf"))):
    runs=bed(); runs[key]=fn(runs[key]); n=[f for f in pack(runs).files if f.startswith(wb.run_id(*key)+"__")]
    print(f"   {name:46s} 2.5: {v(runs,key,A):28s} 3.0: {v(runs,key,B):28s} files of the run that leave: {len(n)}")
print("(2) inside table, GO rows: labels / face_list_ref (7-3: 'labels = 그 칸의 표지 전부' · 'face_list_ref = 면 사본 이름 + sha256'; only the S3 rows are fixed to N/A)")
p=pack(bed()); rows=t.read_csv(p.inside)[1]
print("   ",{(r["state"],r["handover"],r["labels"],r["face_list_ref"]) for r in rows})
print("(3) L482: a record before the band entry whose p_vir cannot be read (P_plate is there, so the entry is known)")
runs=bed(); r=runs[KM["0.56"]]; x=r.holds[A].records; runs[KM["0.56"]]=hold(r,A,records=((x[0][0],x[0][1],"nan"),)+x[1:]); print("    first ramp record, p_vir nan ->",v(runs,KM["0.56"],A),"/",v(runs,KM["0.56"],B))
print("(4) L485 reasons 'all of them': an excess in a bed that is also held for another dt")
runs=bed(); runs[KM["0.28"]]=fset(runs[KM["0.28"]],A,36,1,"1.9")._replace(setup=runs[KM["0.28"]].setup[:2]+("1e-05",)); print("   ",v(runs,KM["0.28"],A))
print("(5) 7-5: '2.5 의 세 파일은 3.0 구간에서 무엇이 끊겼든 바이트까지 같다'")
rng=random.Random(9); base=pack(bed()).files; diff=0; n=0
for _ in range(60):
    runs=bed()
    for k in BEDKEYS:
        r=runs[k]; alive=[b for b in r.holds[A].forces]; gone=rng.sample(alive,rng.randint(0,5))
        ev=tuple(e for e in r.breaks if e[1]<=END[A])+tuple((b,rng.randint(END[A]+1,END[B])) for b in gone)
        f={b:q for b,q in r.holds[A].forces.items() if b not in gone}
        runs[k]=hold(r._replace(breaks=ev),B,forces=f)
    f=pack(runs).files; n+=1
    diff+=any(f.get(m)!=base[m] for m in base if "hold_2p5" in m)
print("    random 3.0 histories",n,"· a 2.5 file changed in",diff)
runs=bed(); runs[KM["0.28"]]=fset(runs[KM["0.28"]],B,37,1,"9.0"); a=pack(runs).files
r=runs[KM["0.28"]]; g={b:q for b,q in r.holds[B].forces.items() if b!=36}; runs[KM["0.28"]]=hold(r._replace(breaks=((36,20000),)),B,forces=g); b=pack(runs).files
print("    with an excess in the 3.0 dump of W 0.28: 2.5 files",sum("hold_2p5" in m for m in a),"· same input, one bond of that run breaks in the 3.0 interval:",sum("hold_2p5" in m for m in b))
print("(6) blank or unreadable text in a force cell of a main run (L480 '빈칸 ... = 그 런의 기술 HOLD')")
for val in ("","-","abc"):
    runs=bed(); runs[KM["0.28"]]=fset(runs[KM["0.28"]],A,37,1,val); got=look(runs); print(f"    {val!r}: cells held {sum(x[0]!='GO' for x in got.values())} of 8 · other run: {v(runs,KM['0.56'],B)}")
