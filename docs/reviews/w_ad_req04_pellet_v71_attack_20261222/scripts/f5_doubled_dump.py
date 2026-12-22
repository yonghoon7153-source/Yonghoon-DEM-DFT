#!/usr/bin/env python3
"""F5: doubled / mixed-up files that the input itself gives away.
Text: reason `no_hold_end_dump` = "유지 끝 걸음의 덤프가 없다"; 4-1: the hold-end dump carries the step and the four strengths (which go with W), so the dumps of two holds, or of two W runs,
cannot be the same bytes.  The same sha256 twice = at least one of the two dumps is not there."""
import oracle
from atk import *
A,B=HOLDS; X,Y=KM["0.28"],KM["0.56"]
def line(name,runs):
    got=look(runs); p=pack(runs)
    w=t.read_csv(p.inside)[1]
    word={(r["W_Jm2"],r["state"][-3:]):(r["s4_wcheck"],r["s4_wcheck_components"]) for r in w if r["arm"]=="main" and r["state"]!="S3"}
    print(f"{name:98s} GO {sum(x[0]=='GO' for x in got.values())}/8 · W check 0.28@2.5 {word['0.28','2p5']}")
line("clean bed",bed())
# the true dump of W 0.56 differs by 10 % (a leak of W into the forces) but the file of W 0.28 is read twice
runs=bed(); runs[Y]=all_forces(all_forces(runs[Y],A,lambda b,v:tuple(repr(float(x)*1.1) for x in v)),B,lambda b,v:tuple(repr(float(x)*1.1) for x in v)); line("W leaks into the forces (+10 % in W 0.56)",runs)
runs=bed(); runs[Y]=runs[Y]._replace(holds=dict(runs[X].holds)); line("same leak, but the two dumps of W 0.28 are read for W 0.56 as well (same two sha256)",runs)
runs=bed(); r=runs[X]; runs[X]=hold(r,B,dump_sha256=r.holds[A].dump_sha256,forces=r.holds[A].forces); line("the 2.5 dump is read again as the 3.0 dump of the same run (same sha256)",runs)
runs=bed(); r=runs[X]; runs[X]=hold(r,A,dump_sha256=r.S3_dump_sha256); line("the S3 dump is given as the 2.5 dump (same sha256)",runs)
print()
# another bed's face list / flags in one of the runs of the bed
runs=bed(); o=bed("100","313")["main","100","313","0.28"]; runs[X]=runs[X]._replace(faces=o.faces,face_list=o.face_list); line("W 0.28 has the face list of seed 313 (areas differ, same pairs; own count and fingerprint)",runs)
p=pack(runs); f={n.split("_W")[1].split("_")[0]:t.read_csv(b)[1] for n,b in p.files.items() if "main__hold_2p5__faces" in n}
pair=lambda w:{(r["i"],r["j"]):float(r["phi_f"]) for r in f[w]}
a,b=pair("0.28"),pair("0.56"); print("      phi of the same unbroken bed, W 0.28 against W 0.56: largest ratio",round(max(a[k]/b[k] for k in a if b[k]),4),"(text 6-3-4: without breaks phi does not depend on W)")
runs=bed(); runs[KC]=bed("100","313")["comp_fixed025","100","313","0.11"]._replace(seed="311"); line("comparison arm of seed 313 named 311",runs)
runs=bed(); r=runs[X]; runs[X]=r._replace(particles=rep(r.particles,0,boundary=True)); line("W 0.28 has particle 1 marked as a plate cell, the other runs of the bed do not",runs)
p=pack(runs)
print("      inner faces: ",{n:[r["n_face"] for r in t.read_csv(b)[1] if (r["orient_bin"],r["population"],r["rows"])==("all","inner","all_faces")][0] for n,b in p.files.items() if "main__hold_2p5__table" in n})
