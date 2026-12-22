#!/usr/bin/env python3
"""F6: bonds that find no face drop out of phi and sigma; the outgoing sentences and labels do not say so (only `exclusion_reasons` / `frac_excluded_geom_S3` of the table do).
The face list is that of the same bed with the particle numbers of the tool shifted by one (closed cells, own count and fingerprint in order) - the case the text itself names in section 12
("다른 침대의 면 목록 ... frac_excluded_geom_S3 가 커지는 것으로만 보인다")."""
import oracle
from atk import *
def shifted(r):
    m={1:2,2:3,3:4,4:1,5:6,6:7,7:8,8:5}; out=[]
    for f in r.faces:
        i,j=m[f.i],m[f.j]; n=f.n
        if i>j: i,j=j,i; n=tuple(repr(-float(x)) if float(x) else x for x in n)
        out.append(f._replace(i=i,j=j,n=n))
    return r._replace(faces=tuple(out),face_list=(len(out),oracle.fingerprint(out)))
def show(name,runs):
    got=look(runs); p=pack(runs); k="P100_s311_W0.56_main__hold_2p5"
    row=[r for r in t.read_csv(p.files[k+"__table.csv"])[1] if (r["orient_bin"],r["population"],r["rows"])==("all","inner","all_faces")][0]
    s=p.files[k+"__sentences.txt"].decode().split("\n")[0]
    print(f"{name}: GO {sum(x[0]=='GO' for x in got.values())}/8 · inner faces {row['n_face']} · bonded {row['n_face_bonded']} · phi p10/50/90 {row['phi_p10'][:5]} {row['phi_p50'][:5]} {row['phi_p90'][:5]} · phi_area_total {float(row['phi_area_total']):.3f} · exclusion_reasons {row['exclusion_reasons']} · frac {row['frac_excluded_geom_S3']}")
    print("   sentence:",s[s.index("결합 없는 면 = 수"):s.index("(시드")],"...",s[s.index("계수 구간"):s.index(").  전 접촉")])
    print("   labels:",row["labels"]); print("   the words 'no_face' or '면이 없는' in sentences / labels / face copy:", any(w in b.decode() for n,b in p.files.items() if n.startswith(k) and not n.endswith("table.csv") for w in ("no_face","면이 없는","면 없는")))
runs=bed(); show("right face list  ",runs)
show("shifted face list",{k:shifted(r) for k,r in runs.items()})
# only a bond without a face breaks
runs=bed(); K=KM["0.56"]; r=runs[K]; r=r._replace(breaks=((38,9000),))
for s in HOLDS: r=hold(r,s,forces={b:v for b,v in r.holds[s].forces.items() if b!=38})
runs[K]=r; p=pack(runs); rows=t.read_csv(p.files["P100_s311_W0.56_main__hold_2p5__table.csv"])[1]
print("only the face-less bond 38 breaks: n_break_cum in all 16 rows",{x["n_break_cum_since_S3"] for x in rows},"· n_bond_S3 inner+boundary",sum(int(x["n_bond_S3"]) for x in rows if x["orient_bin"]=="all" and x["rows"]=="all_faces"),"of 8 · label:",[l for l in rows[0]["labels"].split(";") if "파단" in l])
