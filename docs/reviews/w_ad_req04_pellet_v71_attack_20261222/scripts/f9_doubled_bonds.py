#!/usr/bin/env python3
"""Every bond of the bed listed twice (same pair, same radius, new number, own force row) in all four runs: each contact read from both sides.
Text 6-3-6: "결합 = MDR 이 힘을 내는 쌍 하나 · 면 = 그 두 입자 사이" -> one pair cannot carry two bonds of the same radius.  A doubled FACE pair is refused (`face_pair`), a doubled BOND pair is not."""
from atk import *
def twice(r):
    b2=r.bonds+tuple(b._replace(bond_id=b.bond_id+100) for b in r.bonds)
    r=r._replace(bonds=b2,breaks=r.breaks+tuple((b+100,m) for b,m in r.breaks))
    for s in HOLDS: f=r.holds[s].forces; r=hold(r,s,forces={**f,**{b+100:v for b,v in f.items()}})
    return r
for name,runs in (("clean",bed()),("every bond twice",{k:twice(r) for k,r in bed().items()})):
    got=look(runs); p=pack(runs); row=[x for x in t.read_csv(p.files["P100_s311_W0.56_main__hold_2p5__table.csv"])[1] if (x["orient_bin"],x["population"],x["rows"])==("all","inner","all_faces")][0]
    print(f"{name:18s} GO {sum(v[0]=='GO' for v in got.values())}/8 · phi p50 {float(row['phi_p50']):.4f} p90 {float(row['phi_p90']):.4f} · sigma p50 {float(row['sigma_face_p50_MPa']):.2f} MPa · phi_area_total {float(row['phi_area_total']):.4f} · labels {[l[:34] for l in row['labels'].split(';')]}")
