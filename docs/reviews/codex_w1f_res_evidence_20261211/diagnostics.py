"""R4 offline comparison. Run from the isolated repository root with NumPy."""
import json
import math
import sys
from decimal import Decimal
from pathlib import Path

REPO = Path.cwd()
BASE = Path("docs/data/suyoung_3d_wave1f_20261211")
OUT = BASE / "return_402802/out"
def read(p):
    return json.loads(p.read_bytes())

sys.path.insert(0, str(REPO / "scripts"))
import suyoung_3d_wave1f as frozen

order = ["w1f_gpu_bitcheck_legacy_8c_s101"] + ["w1f_m3_"+s for s in (
    "mu25_v0025_8c_s101","mu25_v00125_8c_s101","mu25_v0025_10c_s101",
    "mu25_v0025_8c_shxy","mu25_v0025_8c_s202","mu25_v0025_8c_s303",
    "mu25_v0025_6c_s101","mu00_v0025_8c_s101")]
arms = [read(OUT / (n+".json")) for n in order]
assert [r["name"] for r in arms] == order
qdata = read(BASE / "arm8_mu00_and_q2_lid_diag.json")
bit = read(BASE / "arm0_gpu_bitcheck_vs_w1e.json")
rgb = read(BASE / "analyze_state_rgb_12cases.json")
layer = read(BASE / "layer2_coverage_interface_all8.json")
geo = read(BASE / "tau2_geom16_all8.json")
out = {}
for j in (qdata, bit, rgb, layer):
    assert (j["physics_result"],j["stage3_go"],j["three_dimensional_go"]) == (False,False,False)
    assert j["label"].startswith("DEVELOPMENT_DATA_ONLY")
w1e = list(Path("docs/data").glob("suyoung_3d_wave1e_*20261208/return_399839/out/w1e_m3_mu25_v0025_8c_s101.json"))
assert len(w1e)==1
older = read(w1e[0])
a0 = arms[0]
comparison = {k:[r[k] if k in r else r["voxel_load"][k] for r in (a0,older)] for k in bit["comparison"]}
assert comparison == bit["comparison"]
assert a0["pack_sha256"] == older["pack_sha256"] == bit["pack_sha256"]
new,old = comparison["tau2_bulk_fv"]
diff = abs(new-old)
dmax = 100*diff/max(abs(old),abs(new))
assert round(dmax,6)==bit["tau2_rel_diff_pct"] and bit["diagnostic_s3_gpu_atomic_band_pct"]==[0.004,1.63]
assert bit["within_s3_gpu_atomic_band"] is (0.004<=dmax<=1.63)
out["arm0"] = dict(columns=len(comparison), comparison=comparison, pack_equal=True,
    diff_pct_over_larger=dmax,diff_pct_over_previous=100*diff/old)

def cell_rows(title):
    lines = (BASE/"README.md").read_text(encoding="utf-8").splitlines()
    pos = next(i for i,l in enumerate(lines) if l.startswith("### "+title+" "))
    stop = next((i for i,l in enumerate(lines[pos+1:],pos+1) if l.startswith("### ") or l.startswith("## ")),len(lines))
    return {l.split("|")[1].strip().strip("`"):[s.replace("*","").replace("`","").strip() for s in l.split("|")[2:-1]] for l in lines[pos:stop] if l.startswith("| `w1f_")}

qrows=cell_rows("3-4.")
q2={}
decimal_mismatches=[]
for name,r in zip(order,arms):
    latch=r.get("lid_stage2_latch_step")
    trace=[x for x in r["trace"] if x["phase"] in {"load","load_target"}]
    assert all(b["step"]>a["step"] for a,b in zip(trace,trace[1:]))
    events=[(a["step"],b["step"],(Decimal(str(b["p_top_gpa"]))-Decimal(str(a["p_top_gpa"])))*1000,
             a["p_top_gpa"],b["p_top_gpa"]) for a,b in zip(trace,trace[1:])]
    pre = [e for e in events if latch is None or e[1]<=latch]
    post=events[len(pre):]
    segments=dict(all_load=events,stage1=pre,stage2_transient=post[:12],stage2_steady=post[12:])
    calc=frozen.analyze_lid_spikes_split(r["trace"],dx_um=r["dx_um"],latch_step=latch,
                                          transient_frames=12,n_perm=2000,rng_seed=0)
    assert calc == qdata["q2_lid_spikes_split"][name], name
    brief = {}
    for role, rows in segments.items():
        ref = calc[role]
        ns = [sum(e[2]>=lim for e in rows) for lim in (4,8,12)]
        maxdiff=float(max((e[2] for e in rows),default=0))
        assert len(rows)==ref["n_transitions"] and abs(maxdiff-ref["max_dpt_mpa"])<1e-8
        vals=[ref[f"ge_{lim}mpa"]["n"] for lim in (4,8,12)]
        if ns!=vals:decimal_mismatches.append([name,role,ns,vals])
        brief[role]=dict(rows=len(rows),max_mpa=maxdiff,ge_4_8_12=ns,
            events_ge8=[[a,b,float(d),p0,p1] for a,b,d,p0,p1 in rows if d>=8])
    s1,tr,st=[brief[k] for k in ("stage1","stage2_transient","stage2_steady")]
    cells=["—" if latch is None else str(latch),
        f"{s1['max_mpa']:.2f} MPa ({s1['ge_4_8_12'][1]})",
        f"{tr['max_mpa']:.2f} MPa ({tr['ge_4_8_12'][1]} / {tr['ge_4_8_12'][2]})",
        f"{st['max_mpa']:.2f} MPa ({st['ge_4_8_12'][0]} / {st['ge_4_8_12'][1]})"]
    assert qrows[name]==cells,(name,qrows[name],cells)
    q2[name] = dict(latch_step=latch, frozen_all_fields_equal=True, stages=brief, table=cells)
assert len(qrows)==len(q2)==9 and not decimal_mismatches
out["q2"]=q2
out["route_ii_ge8_counts"]={s:sum(q2[n]["stages"][s]["ge_4_8_12"][1] for n in order[1:]) for s in ("stage1","stage2_transient","stage2_steady")}
out["readme_q2_scope_counterexample"]=q2[order[8]]["stages"]["stage1"]["events_ge8"]

lrows=cell_rows("3-3.")
Lout={}
def match(x,y):return math.isclose(x,y,abs_tol=1e-12,rel_tol=1e-12)
for n,r in zip(order[1:],arms[1:]):
    l1,l2=layer["layer1"][n],layer["layer2"][n]
    for obj in (layer,l1,l2):
        assert obj["contact_area_role"]=="diagnostic_only" and obj["contact_area_gated"] is False
    l1_paired={}
    for key in ["load","unload"]:
        vox=r["voxel_"+key]
        assert vox["contact_area_role"]=="diagnostic_only"
        assert all(vox[k]==value for k,value in l1[key].items())
        l1_paired[key]=len(l1[key])
    assert l2["status"]=="OK" and l2["seed_guard"]=={"rc":0,"status":"OK","reasons":[]}
    dx=1/r["cells_per_d_se"]
    c=l2["am_se_face_count"]/l2["am_free_surface_face_count"]
    assert match(c,l2["C_end_0"]) and match(l2["delta_C"],c-l2["C_seed_0"])
    assert l2["am_se_face_count"] == sum(l2["am_se_face_dir_counts"])
    for sides,area in (("am_se_face_count","am_se_area_raw_um2"),("se_se_face_count","se_se_area_raw_um2")):
        assert match(l2[sides]*dx**2,l2[area]),(n,sides,dx,l2[area])
    cells=[f"{l1['load'][k]:.6f}" for k in ["a_real_over_a_am","a_real_voxel_adj_over_a_am"]]+[
        f"{l2['C_seed_0']:.6f}",f"{c:.6f}",f"{l2['delta_C']:+.6f}",f"{l2['am_se_area_raw_um2']:.4f}",f"{l2['am_se_area_coarea_um2']:.4f}",
        f"{l2['se_se_pair_count']:,} ({l2['se_se_area_raw_um2']:.2f})"]
    assert lrows[n]==cells,(n,lrows[n],cells)
    Lout[n] = dict(receipt_fields_checked=l1_paired,table=cells,diagnostic_only=True,face_area_and_coverage_consistent=True)
assert len(Lout)==len(lrows)==8
out['layers']=Lout
out['layer2_schema']=sorted(set.intersection(*(set(v) for v in layer['layer2'].values())))
assert all(not any('proxy' in k.lower() or 'cv_pct' in k.lower() or 'offset' in k.lower()
                   for k in row) for row in layer['layer2'].values())
assert all('se_se_a_eq_over_dx_median' in row and not any('quantile' in k or 'hist' in k or 'distribution' in k
           for k in row) for row in layer['layer2'].values())

def gm(name):
    item=next(a for a in geo["results"] if a["arm"]==name)
    return math.exp(math.fsum(math.log(row["tau2_bulk_fv"]) for row in item["tau2_geom16"]["offsets"])/16)
mu,base=arms[8],arms[1]
t8,t1=gm(order[8]),gm(order[1])
a8=dict(arm8_name=order[8],arm1_name=order[1],
    tau2_geom16_mu00=t8,tau2_geom16_mu25=t1,tau2_rel_change_pct=round(100*(t8/t1-1),4))
for k in ['phi_deformed_j_load','phi_at_target','f_am_top_hold_end']:
    a8['d_'+k]=round(mu[k]-base[k],5)
for tag,name,arm in [('mu00',order[8],mu),('mu25',order[1],base)]:
    for k in ['C_end_0','delta_C']: a8[k+'_'+tag]=layer['layer2'][name][k]
    a8['springback_pct_'+tag]=arm['springback_pct']
assert a8==qdata["arm8_vs_arm1"]
out['mu_difference']=a8
out['coverage_ratio']=a8['C_end_0_mu00']/a8['C_end_0_mu25']

rrows=cell_rows("3-2.")
rout={}
for n,r in zip(order[1:5],arms[1:5]):
    rcase=rgb["cases"][n]
    assert set(rcase)=={"r_gb_0","rasr_3e-6_sig0p3","rasr_3e-6_sig1p0"}
    dx=r["dx_um"]
    vox=r["voxel_load"]
    cells=[f"{dx:.3f}",f"{vox['tau2_bulk_fv']:.4f}"]
    state=[]
    for k,sigma in [("r_gb_0",None),("rasr_3e-6_sig0p3",0.3),("rasr_3e-6_sig1p0",1.)]:
        v=rcase[k]
        assert v['se_percolating'] is v['fv_converged'] is v['se_grain_ids_valid'] is True
        assert v['dx_um']==dx and v['phi_se_voxel']==vox['phi_se_voxel']
        rgb_calc=0 if sigma is None else 3e-6*sigma/(dx*1e-6)
        assert match(v['r_gb'],rgb_calc)
        if sigma is None:
            for col,value in v.items():assert vox.get(col)==value,(n,col,vox.get(col),value)
        else:
            assert v['sigma_bulk_s_m']==sigma and v['r_asr_ohm_m2']==3e-6
            cells.append(f"r_gb={v['r_gb']:.1f} → {v['tau2_bulk_fv']:.4f} (σ_rel={v['sigma_se_rel_fv']:.6f})")
        attainable=(v['phi_se_voxel']+.5e-5)/(v['sigma_se_rel_fv']-.5e-6)
        lower=(v['phi_se_voxel']-.5e-5)/(v['sigma_se_rel_fv']+.5e-6)
        assert lower-.5e-4<=v['tau2_bulk_fv']<=attainable+.5e-4
        state.append(dict(r_gb=rgb_calc,phi=v['phi_se_voxel'],sigma_rel=v['sigma_se_rel_fv'],tau=v['tau2_bulk_fv']))
    assert cells==rrows[n],(n,cells,rrows[n])
    rout[n]=dict(cases=state,table=cells,percolating_converged_valid=3)
assert len(rrows)==len(rout)==4
out['rgb']=rout
out['rgb_ref_abs_diff_pct_over_base']={k:100*abs(rgb["cases"][order[1]][k]['tau2_bulk_fv']-rgb["cases"][order[3]][k]['tau2_bulk_fv'])/rgb["cases"][order[1]][k]['tau2_bulk_fv'] for k in ("rasr_3e-6_sig0p3","rasr_3e-6_sig1p0")}
print(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=True,allow_nan=False))
