"""S1 and S4. Independent arithmetic on stored JSON, no project imports or state files."""
import sys, json, math, itertools
from fractions import Fraction as F
from decimal import Decimal as D, getcontext
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8",newline="\n")
getcontext().prec=80
H=Path("docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783")
G=Path("docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783")
P=H/"post_v07"
def read(p):return json.loads(p.read_bytes(),parse_float=D)
e=read(P/"eval_w1h.json")
prior=read(G/"post_stage1/eval_stage1.json")
def near(x,y,tol=D("2e-14")):
    assert abs(x-y)<tol,(x,y)
def pct_test(a,b):
    return min(a,b)>max(a,b)*F(9,10)**16
assert [pct_test(F(1),F(v,10000)**16) for v in (8999,9000,9001)]==[False,False,True]
print("strict relative test at 10.01%,10%,9.99%: HOLD,HOLD,GO")
def rel(a,b):return abs(a-b)/max(a,b)
def geom(t):
    vals=[i['tau2_bulk_fv'] for i in t['offsets']]
    assert len(vals)==16 and min(vals)>0
    prod=math.prod(map(F,vals))
    return (D(prod.numerator)/D(prod.denominator)).sqrt().sqrt().sqrt().sqrt(),prod
def topress(r):
    x={}
    for t in ("at_target","hold_last25"):
        a,b=[r[f"p_{j}_{t}_gpa"] for j in ("top","bot")]
        x.update({f"p_{j}_{t}":v for j,v in zip(("top","bot","mean"),(a,b,(a+b)/2))})
    return x
def check_arm(s,grid,g):
    n=f"w1{'h' if grid==14 else 'g'}_m3_mu25_v0025_{grid}c_{s}"
    a=f"arm_{grid}c"
    assert n==g[a]
    if grid==12:
        r=read(G/"out_wave1g"/(n+".json"))
        t=read(G/"post_stage1"/("t16_"+n+".json"))
        rr=read(P/("t16_recompute_"+n+".json"))
        assert all(rr[k]==v for k,v in t.items() if k!="ram_preflight")
    else:
        r=read(H/"out_w1h"/(n+".json"))
        t=read(P/("t16_"+n+".json"))
    assert r["status"]=="AM_3WAY_PASS" and len(r["verdict"])==7 and all(v is True for v in r["verdict"].values())
    assert r["reached_target"] and r["detached"] and r["detach_stabilization_complete"] and not r["recontact_after_detach"]
    assert r["nonfinite_count"]==r["recontact_event_count"]==r["detach_extra_steps_remaining"]==0
    assert r["voxel_load"]["contact_area_role"]=="diagnostic_only"
    nx=20*grid
    z0,z1=t["window_box"]
    assert t["state"]=="load" and t["r_gb"]==0 and t["vox_nx"]==t["vox_ny"]==nx
    assert r["grid"][:2]==[nx,nx] and r["floor_plane_k"]==grid//2 and r["floor_bc"]=="k_floor"
    assert r["z_floor_box"]==r["floor_plane_box"]==D("0.025") and r["z_floor_um"]==D("0.5")
    assert abs(z0-r["z_floor_box"])<=D("1e-6") and abs(z1-r["z_after_load_box"])<=D("1e-6")
    window=g["window"][a]
    nz=round((z1-z0)*nx)
    assert window["rule"]=="own_window_each_arm" and window["window_box"]==[z0,z1] and window["nz_used"]==nz
    assert r["voxel_load"]["vox_grid"]==[nx,nx,nz]
    near(window["fv_span_um"],D(nz-1)*20/nx)
    q=g["qc"][a]
    p=topress(r)
    vals={k+"_gpa":abs(v-D("0.30"))/D("0.30") for k,v in p.items() if "mean" not in k}
    assert set(vals)==set(q["p_target_rel_devs"]) and max(vals.values())<D(".15")
    for k,v in vals.items():near(v,q["p_target_rel_devs"][k])
    target,=[z for z in r["trace"] if z["phase"]=="load_target"]
    hold=[z for z in r["trace"] if z["phase"]=="hold_servo"]
    assert hold[-1]["f_am_top"]==r["f_am_top_hold_end"]
    lx,ly,_=map(float,r["box_um"])
    prev=float(target["z_lid_um"])
    w=0.
    for point in hold:
        z=float(point["z_lid_um"])
        w+=float(point["p_top_gpa"])*(ly/lx)*((prev-z)/lx)
        prev=z
    wl=r["w_ext_load"]
    assert w==float(q["w_ext_hold_est"]) and w/float(wl)==float(q["w_ext_hold_over_load"])
    assert q["hold_servo_max_abs_v_over_vslow"]==r["hold_servo_max_abs_v_over_vslow"]
    ke=[]
    for k in ("ke_am","ke_se"):
        f=r[k+"_over_wext_target"]
        assert 0<=f<D("0.01")
        eps=D("5e-9")
        assert (target[k]-eps)/(wl+eps)<=f+D("5e-7") and (target[k]+eps)/(wl-eps)>=f-D("5e-7")
        ke.append(str(f))
    off={(u["ox_dx"],u["oy_dx"]):u for u in t["offsets"]}
    assert set(off)==set(itertools.product([D(i)/4 for i in range(4)],repeat=2))
    assert t["n_offsets"]==t["n_converged"]==t["n_percolating"]==16
    assert all(z["se_percolating"] is True and z["fv_converged"] is True for z in [*off.values(),r["voxel_load"]])
    origin=off[0,0]["tau2_bulk_fv"]
    assert origin==r["voxel_load"]["tau2_bulk_fv"]==t["tau2_single"]
    c=t["c1r_roll"]
    assert c["status"]=="WITHIN_TOL_FULL_F64" and 0<=c["rel_tau2_raw"]<=D(".000001") and 0<=c["abs_phi_raw"]<=D(".000001")
    gm,prod=geom(t)
    near(gm,t["tau2_geom16"])
    near(gm,g[f"tau2_geom16_{grid}c"])
    print(s,grid,"grid,nz",nx,nz,"floor limit (not actual min)",f"{z0-D('.6')/nx:.9f}",
          "4P",*[p[k] for k in p if "mean" not in k],"max_dev%",f"{max(vals.values())*100:.7f}",max(vals,key=vals.get))
    print("KE",*ke,"hold/work",q["w_ext_hold_over_load"],"servo",q["hold_servo_max_abs_v_over_vslow"],
          "origin",f"{origin:.4f}","16/16; C1R",c["rel_tau2_raw"],c["abs_phi_raw"],"geom",f"{gm:.15f}")
    return r,p,gm,prod
seen=set()
for s in ("s101","s202"):
    g=e["seeds"][s]
    assert g["reuse_binding_status"]=="OK" and not g["tech_reasons"]
    r,p,x,u=check_arm(s,12,g)
    h,q,y,v=check_arm(s,14,g)
    assert r["pack_sha256"]==h["pack_sha256"] and r["pack_sha256"] not in seen
    seen.add(r["pack_sha256"])
    diffs={k+"_rel_target":abs(p[k]-q[k])/D(".30") for k in p}
    assert set(diffs)==set(g["pair_pressure_parity"]) and max(diffs.values())<D(".1")
    for k,z in diffs.items():near(z,g["pair_pressure_parity"][k])
    print("pack",r["pack_sha256"],"pair max%",f"{100*max(diffs.values()):.7f}","all six",*[f"{z:.9f}" for z in diffs.values()])
    a,b="phi_deformed_j_load","f_am_top_hold_end"
    da,db=abs(r[a]-h[a]),abs(r[b]-h[b])
    assert da==g["d_"+a] and db==g["d_"+b]
    near(rel(x,y),g["rel_tau2_geom16"])
    m="GO" if da<D(".01") and db<D(".05") else "SCIENTIFIC_HOLD"
    tr="GO" if pct_test(u,v) else "SCIENTIFIC_HOLD"
    assert (m,tr)==(g["mechanical_verdict"],g["transport_verdict"])
    print(s,"phi",r[a],h[a],f"{da:.5f}","f_am",r[b],h[b],f"{db:.4f}","rel",f"{rel(x,y):.12f}",m,tr)
    old=prior["seeds"][s]
    assert old["rel_tau2_geom16"]>rel(x,y) and old["d_"+a]>da
    print("prior reference only",s,f"{100*old['rel_tau2_geom16']:.3f}%",old["d_"+a])
    if s=="s202":
        oldname="w1g_m3_mu25_v0025_10c_s202.json"
        before=read(G/"out_wave1g"/oldname)
        z,_=geom(read(G/"post_stage1"/("t16_"+oldname)))
        near(rel(z,x),old["rel_tau2_geom16"])
        assert abs(before[a]-r[a])==old["d_"+a]
        print("s202 prior 10c f_am",before[b])
print("OK")
