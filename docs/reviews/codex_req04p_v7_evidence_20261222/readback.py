"""Read the v7 synthetic CSVs as a recipient. Do not use the module's statistics."""
from probe import w, t, C, M, S, T, bed, files, rows, bykey, sha, F, D, view
from decimal import localcontext
from collections import Counter
from itertools import product
from math import pi, isclose
from pathlib import Path
import platform
import re
import random

U = ("pore_nbr", "geo_only", "broken")
bins = ("all","nz_ge_0.866","nz_0.5_0.866","nz_lt_0.5")
kinds = ("inner", "boundary")
indices = ("all_faces","bonded_faces")
metrics = (("phi_f","phi",""),("sigma_face_MPa","sigma_face","_MPa"),("G_face_Jm2","G_face","_Jm2"))
NA = "N/A"


def assert_close(x,y):
    assert isclose(float(x),float(y),rel_tol=1e-12,abs_tol=0), (x,y)


def grouped(vals, k):
    # Slow reference: enumerate candidate values, sum areas up to each.
    return min(x for x,_ in vals if 100*sum(a for y,a in vals if y<=x)>=k*sum(a for _,a in vals))


def check_cell(data, v, tally):
    payload = []
    for tag in ("faces", "table", "sentences"):
        blob = data[v[tag+"_file"]]
        assert sha(blob)==v[tag+"_sha256"]
        payload.append(blob)
    ff, rr = map(rows, payload[:2])
    assert (len(rr),len(payload[2].decode().splitlines()))==(16,8)
    assert len(ff[0])==39 and len(rr[0])==70
    assert not {"n_break_S4_interval","n_entry_alive"} & set(rr[0])
    assert len({x["face_id"] for x in ff})==len(ff)
    assert len({(r["population"],r["orient_bin"],r["rows"]) for r in rr})==16
    for x in ff:
        bond = lambda col: x[col].split(";") if x[col] else []
        names,radii,limits = bond("bond_ids"),bond("a_used_um"),bond("F_rc_nN")
        assert len(names)==len(radii)==len(limits)==len(bond("a_req_um"))==int(x["n_alive"])
        area = F(x["A_GB_um2"])
        assert_close(x["phi_f"],pi*float(sum((F(u)**2 for u in radii),F(0))/area))
        assert_close(x["sigma_face_MPa"],sum(map(F,limits),F(0))/area/1000)
        assert_close(x["G_face_Jm2"],F(x["W_Jm2"])*F(x["phi_f"]))
        assert int(x["n_bond_S3"])==len(names)+int(x["n_broken_cum"])
        z = abs(F(x["n_z"]))
        assert x["orient_bin"]==bins[1 if z>=F(866,1000) else 2 if z>=F(1,2) else 3]
        tally["faces"]+=1
    for r in rr:
        pop,side,selection=r["population"],r["orient_bin"],r["rows"]
        same=[x for x in ff if x["population"]==pop and side in ("all", x["orient_bin"])]
        for a,b in [("n_broken_cum","n_break_cum_since_S3"),("n_bond_S3","n_bond_S3")]:
            assert sum(int(x[a]) for x in same)==int(r[b])
        used=[x for x in same if selection=="all_faces" or x["bond_ids"]]
        area=sum((F(x["A_GB_um2"]) for x in used),F(0))
        n=len(used)
        assert n==int(r["n_face"])
        assert_close(area,r["A_face_um2"])
        assert sum(bool(x["bond_ids"]) for x in same)==int(r["n_face_bonded"])
        assert sum(int(x["n_alive"])>1 for x in used)==int(r["n_face_multi_bond"])
        assert sum(F(x["phi_f"])>1 for x in used)==int(r["n_face_phi_gt1"])
        assert r["face_list_ref"]==v["faces_file"]+":sha256="+v["faces_sha256"]
        for c in U:
            for wt in ("count","area"):
                col = r[f"ub_{c}_{wt}_frac"]
                if pop=="boundary" or selection!="all_faces" or not n:
                    assert col==NA
                else:
                    group=[F(x["A_GB_um2"]) for x in used if x["face_class"]==c]
                    assert_close(col,F(len(group),n) if wt=="count" else sum(group)/area)
        countflags,areaflags=set(),set()
        for col,stub,suffix in metrics:
            vals=sorted((F(x[col]),F(x["A_GB_um2"])) for x in used)
            for k in (10,50,90):
                kc,ka=stub+f"_p{k}",stub+f"_aw_p{k}"
                if not n:
                    assert r[kc+suffix]==r[ka+suffix]==NA
                else:
                    j=(n*k+99)//100
                    q=grouped(vals,k)
                    assert F(r[kc+suffix])==vals[j-1][0] and F(r[ka+suffix])==q
                    if j==1: countflags.add(kc+"=q_eq_min")
                    if j==n: countflags.add(kc+"=q_eq_max")
                    if q==vals[0][0]: areaflags.add(ka+"=qa_eq_min")
                    if q==vals[-1][0]: areaflags.add(ka+"=qa_eq_max")
                tally["q_including_na"]+=2
        for flags,name in [(countflags,"q_flags"),(areaflags,"qa_flags")]:
            assert set(filter(None,r[name].split(";")))==flags
        if n:
            total=lambda cap: sum(F(x["A_GB_um2"])*min(F(x["phi_f"]),cap) for x in used)/area
            assert_close(total(10**40),r["phi_area_total"])
            assert_close(total(1),r["phi_area_total_cap1"])
            if F(r["phi_area_total_cap1"])>1:
                tally["cap_above_one"]+=1
                if tally["cap_above_one"]==1:
                    print("cap > 1", v["faces_file"],side,pop,selection,
                          [(x["face_id"],x["A_GB_um2"],x["phi_f"]) for x in used],
                          "expected",total(1),"actual",r["phi_area_total_cap1"])
        else:
            assert r["phi_area_total"]==r["phi_area_total_cap1"]==NA
        tally["rows"]+=1


def readback():
    for label,group in (("clean",t.campaign()), ("mixed",t.mixed_campaign())):
        data=files(group).files
        vs=rows(data["verdicts.csv"])
        tally=Counter()
        assert len(vs)==72 and len(vs[0])==17
        for v in vs:
            tally[v["verdict"]]+=1
            if v["verdict"]=="GO":
                check_cell(data,v,tally)
            else:
                assert not any(v[x+"_file"] for x in ("faces","table","sentences"))
        assert len(data)==1+3*tally["GO"]
        print(label, "file count",len(data),sorted(tally.items()))


def circle():
    # 3 x 3 x 4 cartesian face graph, periodic x and y, z walls.
    # A row of three unbonded x faces closes a cycle. Remove before hashing.
    pid=lambda x,y,z:1+x+3*y+9*z
    faces,bonds,cycle=[],[],[]
    particles=[]
    force=w.critical_force_nN("0.25","0.11")
    for x,y,z in product(range(3), range(3), range(4)):
        u=pid(x,y,z)
        particles.append(w.Particle(u,"0.5",z in (0,3)))
        for axis in range(3):
            if axis==2 and z==3: continue
            pos=[x,y,z]
            pos[axis]+=1
            v=pid(pos[0]%3,pos[1]%3,pos[2])
            n=tuple(str(int(k==axis)*(1 if u<v else -1)) for k in range(3))
            coords=tuple(str(D("0.95")*(D(i)+D("0.5")*(1+int(k==axis)))) for k,i in enumerate((x,y,z)))
            i,j=sorted((u,v))
            f=w.RawFace(len(faces)+1,i,j,"0.9025","0.95",n,coords)
            faces.append(f)
            if axis==0 and y==0 and z==1: cycle.append(f.face_id)
            elif not (axis==0 and (x,y,z)==(0,0,2)):
                bonds.append(w.RawBond(len(bonds)+1,i,j,"0.25","0.25",force))
    plan=t.PLAN._replace(n_particles=len(particles))
    r=bed[C]
    holds={s:h._replace(forces={b.bond_id:("1","1","1","1") for b in bonds}) for s,h in r.holds.items()}
    for n in (0,1,3):
        keep=[f for f in faces if f.face_id not in cycle[:n]]
        r=r._replace(particles=particles,faces=keep,bonds=bonds,holds=holds,breaks=())
        p=w.package(plan,[r],t.TESTS)
        v=bykey(p,C,S)
        print("missing cycle faces",n, v["verdict"], v["reasons"] or "-")
        if v["faces_file"]:
            line=next(x for x in rows(p.files[v["table_file"]]) if x["orient_bin"]=="nz_lt_0.5" and x["population"]=="inner" and x["rows"]=="all_faces")
            print("inner horizontal n, p10, area p10",line["n_face"],line["phi_p10"],line["phi_aw_p10"])
            blob=p.files[v["faces_file"]]
            if n==0: old=sha(blob)
            if n==3:
                try: w.read_face_copy(blob,old)
                except w.WeakBoundaryError as e: print("old digest",e.reason)
                print("current digest read",len(w.read_face_copy(blob,sha(blob))))


def mathchecks():
    rng=random.Random(1222)
    total=0
    largest=F(0)
    for i in range(36):
        a=[str(D(rng.randint(1,4999))/10000) for _ in range(50)]
        z=w.log_radius_bins(a,"0.5")
        for x,y in zip(a,z.a_used):
            ratio=abs(F(y)/F(x)-1)
            assert ratio<=F(1,50)
            total+=1
            largest=max(largest,ratio)
    print("log bins", total, "max error", float(largest))
    for pair in (("0.1","0.10404"),("0.096117","0.1"),("0.1000000000001","0.1000000000002"),("0.1","0.104040000000001"),("0.05","0.25")):
        z=w.log_radius_bins(pair,"0.5")
        print(pair,z.a_used,"MDR area factors", [float((F(y)/F(x))**2) for x,y in zip(pair,z.a_used)],
              "ideal lower violated", any(F(y)*102<F(x)*100 for x,y in zip(pair,z.a_used)))
    print("exact percentile ties",[(k,w.area_quantiles([0,0,1],[str(k/100),"0.0",str((100-k)/100)])[k].value) for k in (10,50,90)])
    print("p50 distinction", [w.area_quantiles([0,1],[a,"1"])[50].value for a in ("0.9999999999999999","1")])
    print("pair counts for 0..3 broken", [sum(1 for x in range(3-b) for y in range(x)) for b in range(4)])
    for version in ("v6_20261221","v7_20261222"):
        reg=Path("docs/reviews/w_ad_req04_pellet_prereg_draft_"+version+".md")
        lines=reg.read_text(encoding="utf8").splitlines()
        print(version, sha(reg.read_bytes()),len(lines))
        for key in ("H4","H13"):
            counts=[len(re.findall(r"(?<![A-Za-z0-9])"+key+r"(?!\d)",s)) for s in lines]
            print(key,sum(counts),sum(bool(x) for x in counts))


if __name__=="__main__":
    print("Python",platform.python_version(),"synthetic only")
    readback()
    circle()
    mathchecks()
