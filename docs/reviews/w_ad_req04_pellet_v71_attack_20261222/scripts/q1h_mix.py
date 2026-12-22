#!/usr/bin/env python3
"""Runs of different seeds / pressures under each other's names; what the 3.0 copy fixes about a held 2.5 cell."""
from atk import *
from collections import Counter
C=t.campaign()
def swap(a,b):
    runs=dict(C); ra,rb=runs[a],runs[b]
    runs[a]=rb._replace(P_fab_MPa=a[1],seed=a[2]); runs[b]=ra._replace(P_fab_MPa=b[1],seed=b[2]); return runs
for name,a,b in (("W 0.28 of seeds 311 and 313 exchanged",("main","100","311","0.28"),("main","100","313","0.28")),("W 0.28 of 10 and 400 MPa exchanged",("main","10","211","0.28"),("main","400","401","0.28")),
                 ("comparison runs of seeds 311 and 313 exchanged",("comp_fixed025","100","311","0.11"),("comp_fixed025","100","313","0.11")),("comparison runs of 10 and 400 MPa exchanged",("comp_fixed025","10","211","0.11"),("comp_fixed025","400","401","0.11"))):
    p=wb.package(PLAN,list(swap(a,b).values()),TESTS); v=t.read_csv(p.files["verdicts.csv"])[1]
    note=""
    if a[0]!="main":
        f=lambda k:{(r["i"],r["j"]):r["A_GB_um2"] for r in t.read_csv(p.files[wb.run_id(*k)+"__hold_2p5__faces.csv"])[1]}
        x,y=f(a),f(("main",)+a[1:3]+("0.11",)); note=f"· faces of the comparison copy with the same area as the main copy of that bed: {sum(x[k]==y.get(k) for k in x)} of {len(x)}"
    print(f"{name:48s}",dict(Counter(r["verdict"] for r in v)),note)
print()
print("a held 2.5 cell seen from the 3.0 copy of the same run (clean campaign, main + comparison, bed 100/311): faces without a break in the 3.0 copy = known exactly at 2.5")
p=pack(bed()).files
for k in BEDKEYS:
    a={r["face_id"]:r for r in t.read_csv(p[wb.run_id(*k)+"__hold_3p0__faces.csv"])[1]}; b={r["face_id"]:r for r in t.read_csv(p[wb.run_id(*k)+"__hold_2p5__faces.csv"])[1]}
    sure=[i for i in a if a[i]["n_broken_cum"]=="0"]
    print("  ",short((k,HOLDS[0]))[:5],"faces",len(a),"· fixed exactly",len(sure),"· right",sum(a[i]["phi_f"]==b[i]["phi_f"] for i in sure),"· breaks at 3.0",sum(int(r["n_broken_cum"]) for r in a.values()))
