import random, math
from fractions import Fraction as F
from decimal import Decimal
from atk import *
from gen import make_bed
rng=random.Random(0)
seen=0
for k in range(400):
    runs,n=make_bed(rng, p_bond=rng.choice((0.6,1.1)))
    r=runs["main","100","311","0.11"]
    c=wb.check_run(r,TESTS,n)
    box=c.why[HOLDS[0]].get("face_list_open")
    if box:
        seen+=1
        cells={p.pid:p.boundary for p in r.particles}
        op=wb.open_cells(cells,((f.i,f.j,f.A_GB_um2,f.n) for f in r.faces if float(f.A_GB_um2)))
        for p in op[:2]:
            v=[sum(F(Decimal(f.A_GB_um2))*F(Decimal(f.n[q]))*((f.i==p)-(f.j==p)) for f in r.faces) for q in range(3)]
            A=sum(F(Decimal(f.A_GB_um2)) for f in r.faces if p in (f.i,f.j))
            print(k,box,"cell",p,"plate" if cells[p] else "inside","faces",sum(p in (f.i,f.j) for f in r.faces),"rel",[float(x/A) if A else None for x in v])
        if seen>8: break
print("held",seen,"of",k+1)
