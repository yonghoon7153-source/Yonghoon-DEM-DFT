"""Offline unit-level adversarial cases. Sealed G records, synthetic H; NO solver run."""
import contextlib
import copy
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

import numpy as np

sys.path.insert(0, "scripts")
import test_suyoung_3d_wave1h as t
import suyoung_3d_wave1h as w
import suyoung_3d_wave1g as g


def emit(tag, **fields):
    print(json.dumps(dict(case=tag, **fields), sort_keys=True, allow_nan=False))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cli(*args):
    s = io.StringIO()
    with contextlib.redirect_stdout(s):
        rc = w.main(list(map(str, args)))
    return rc, json.loads(s.getvalue())


def possible(row):
    # Necessary only, using the stored decimal precision of each input.
    x, y, z = (row[k] for k in ("phi_se_voxel", "sigma_se_rel_fv", "tau2_bulk_fv"))
    return (x-5e-6)/(y+5e-7) <= z+5e-5 and (x+5e-6)/(y-5e-7) >= z-5e-5


def provenance(p, name):
    return dict(input_npz=dict(name=name+".npz", bytes=p["npz_bytes"],
                              sha256=p["npz_sha256"], sha256_after=p["npz_sha256"]),
                tools=dict(wave1h_tool_sha256=sha(w.__file__), wave1g_tool_sha256=sha(g.__file__),
                           producer_sha256=copy.deepcopy(w.WAVE1H_PRODUCER_SHA256)))


def edit(obj, path, value):
    *ks, last = path.split("/")
    for k in ks:
        obj = obj[int(k) if isinstance(obj, list) else k]
    if value is None:
        del obj[last]
    else:
        obj[last] = value


temp = tempfile.TemporaryDirectory()
root = Path(temp.name)
ram = dict(host_mem_avail_bytes=100*2**30)
a = list(t._four_receipts(w))
bind, errors = {}, {}
tools = ["suyoung_3d_"+s+".py" for s in ("wave1h", "wave1g", "am_benchmark", "stage4_dev")] + ["additives.py"]
emit("source", **{s:sha("scripts/"+s) for s in tools})
for i, name, hn in [(0,t.G1,t.H1), (2,t.G3,t.H2)]:
    p = w.WAVE1H_REUSE_12C[name]
    rp, tp = (Path(p[k]) for k in ("sealed_receipt_relpath","sealed_t16_relpath"))
    raw, sealed = (json.loads(f.read_bytes()) for f in (rp,tp))
    a[i] = w.assemble_eval_input_w1h(raw, sealed)
    done = dict(s.split("=",1) for s in (Path(w._STAGE1_REL)/"out_wave1g/done"/(name+".done")).read_text().splitlines() if "=" in s)
    r1 = t._flag_map(g.build_arm_cli_args(name, out_dir=Path("out_wave1g")))
    rc, args = cli("PRINT_ARM_ARGS","--arm",hn,"--out-dir","out_w1h")
    r2 = t._flag_map(args)
    diff = sorted(k for k in r1.keys() | r2.keys() if r1.get(k)!=r2.get(k))
    assert diff == ["--cells","--label","--name","--out","--save-state"]
    emit("args", seed=p["seed"], n_flags=len(r1), different=diff, rc=rc,
         friction={key:[raw[key],float(r2["--"+key.replace("_","-")][0])] for key in ("mu_se_se","mu_am_se","mu_am_am")})
    height = (sealed["window_box"][1]-sealed["window_box"][0])*240
    checks = dict(receipt=sha(rp)==p["repo_masked_receipt_sha256"], t16=sha(tp)==p["t16_sha256"],
                  raw_digest_record=done["json_sha256"]==p["raw_receipt_sha256"],
                  size=int(done["npz_bytes"])==p["npz_bytes"],
                  state=raw["state_npz_sha256"]==p["npz_sha256"]==done["npz_sha256"],
                  pack=raw["pack_sha256"]==p["pack_sha256"])
    assert all(checks.values())
    s = int(done["wall_s"])
    emit("sealed", seed=p["seed"], matches=checks, compatible=sum(map(possible,sealed["offsets"])),
         h_dx=height, nz=round(height), fv_pct=100*((round(height)-1)/height-1),
         wall_s=s, ru_maxrss_kb=int(done["ru_maxrss_kb"]), steps_load=raw["steps_load"],
         total=sum(raw["steps_"+k] for k in ("load","hold","unload")), h_init=raw["h_bed_init_um"],
         scaled_hours=[s/3600*ratio for ratio in (1.10*1.578*.99,1.22*1.595*.99)])
    def verify(r=rp, u=tp, f=None):
        return w.verify_reuse_12c_inputs(name,receipt_path=r,t16_path=u,npz_path=f)
    errors[name] = verify()
    bad = root/"altered"
    bad.write_bytes(rp.read_bytes()+b" ")
    e1 = bool(verify(r=bad))
    bad.write_bytes(tp.read_bytes()+b" ")
    e2 = bool(verify(u=bad))
    emit("pins", seed=p["seed"], omitted_npz_errors=errors[name], reject_receipt=e1, reject_t16=e2, reject_fake_npz=bool(verify(f=bad)))
    # Deliberate replay of frozen t16 to isolate the binding check, not a recomputation.
    replay = copy.deepcopy(sealed)
    replay.update(w1h_test_only=False, w1h_provenance=provenance(p,name))
    for field,val in (("",None),("offsets/1/tau2_bulk_fv",sealed["offsets"][1]["tau2_bulk_fv"]+.0001),
                      ("w1h_provenance/input_npz/sha256","f"*64),("rc",2),
                      ("w1h_provenance/input_npz/sha256_after","f"*64),("w1h_provenance/tools/wave1h_tool_sha256","e"*64)):
        y = copy.deepcopy(replay)
        if field:
            edit(y,field,val)
        z = w.check_reuse_binding_w1h(sealed,y,arm_name=name)
        if not field:
            bind[name]=z
        emit("binding", seed=p["seed"], mutation=field, compared=z["n_fields_compared"], status=z["status"], reasons=z["reasons"])


def tiny(h, path, z=None, nx=280):
    np.savez(path, nx=[nx], ny=[280], lx_um=[20.], ly_um=[20.], cells_per_d_se=[14],
             arm_name=h["name"], seed=[h["seed"]], pack_sha256=h["pack_sha256"],
             am_model="full_mpm", mu_am_se=[.25], platen_mach=[.0025],
             z_after_load=[h["z_after_load_box"] if z is None else z], z_floor_box=[h["z_floor_box"]],
             se_pts_load=[[.2,.2,.1]], am_pts_load=[[.4,.4,.1]])


def link(h, path):
    h["state_npz_sha256"] = sha(path)
    tb = h["tau2_geom16"]
    tb["w1h_provenance"] = provenance(dict(npz_sha256=sha(path),npz_bytes=path.stat().st_size),h["name"])
    tb["w1h_window"] = w.window_record_w1h(*tb["window_box"],nx=280,lx_um=20.)
    tb.update(g.aggregate_tau2_geom16_w1g(tb["offsets"]))


p1, p2 = root/(t.H1+".npz"), root/(t.H2+".npz")
for i,path in ((1,p1),(3,p2)):
    a[i].update(mu_se_se=0.,mu_am_am=.25,grid=[280,280,269])
    tiny(a[i],path)
    link(a[i],path)


def vote(tag, arms, path=p1, mem=100, **more):
    y = w.evaluate_w1h_refine_12c_14c(*arms,reuse_binding=bind,reuse_inputs=errors,npz_h1=path,npz_h2=p2,
                                     ram_preflight_override=dict(host_mem_avail_bytes=mem*2**30))
    emit(tag, **{k:y[k] for k in ("mechanical_verdict","transport_verdict","tech_reasons","mech_reasons","transport_reasons","both_go")},
         rel202=y["seeds"]["s202"]["rel_tau2_geom16"], **more)
    return y


assert vote("baseline",a)["both_go"]
for field,val in (("mu_se_se",.25),("mu_am_am",0.), ("tau2_geom16/arm",t.H2), ("tau2_geom16/rc",2),
                  ("tau2_geom16/w1h_provenance/input_npz/sha256_after","f"*64),
                  ("tau2_geom16/w1h_provenance/tools/wave1h_tool_sha256","f"*64),
                  ("tau2_geom16/w1h_provenance/input_npz/sha256","f"*64),
                  ("tau2_geom16/vox_nx",240), ("tau2_geom16/r_gb",1), ("tau2_geom16/state","unload"),
                  ("tau2_geom16/window_box",[.025,.54]),("ke_am_over_wext_target",None),
                  ("p_top_at_target_gpa",None),("tau2_geom16/c1r_roll/status","FAIL")):
    b = copy.deepcopy(a)
    edit(b[1],field,val)
    vote("single:"+field,b)
b = copy.deepcopy(a)
b[1]["grid"][1] = b[1]["tau2_geom16"]["vox_ny"] = 240
vote("paired_y_240",b,npz_ny=280,voxel_load_ny=b[1]["voxel_load"]["vox_grid"][1])
b = copy.deepcopy(a)
link(b[1],p2)
vote("H2_file_both_seeds",b,path=p2)
b = copy.deepcopy(a)
h=b[1]
h.update(z_after_load_box=.555357,z_lid_load_target_um=10.60714)
h["trace"][-1]["z_lid_um"]=10.60714
h["voxel_load"]["vox_grid"][2]=149
h["tau2_geom16"]["window_box"][1]=.5553570
q=root/"rounding.npz"
tiny(h,q,.5553572)
link(h,q)
vote("cross_layer",b,path=q,npz_nz=round((.5553572-h["z_floor_box"])*280),t16_nz=h["tau2_geom16"]["w1h_window"]["nz_used"])
vote("mem40",a,mem=40)
b = copy.deepcopy(a)
b[3] = t._four_receipts(w,t_h2=3.5)[3]
b[3].update(mu_se_se=0.,mu_am_am=.25,grid=[280,280,269])
link(b[3],p2)
tb = b[3]["tau2_geom16"]
for new in (3.5,3.9):
    row = tb["offsets"][1]
    row["tau2_bulk_fv"] = new
    tb.update(g.aggregate_tau2_geom16_w1g(tb["offsets"]))
    raw_gm = math.prod(o["tau2_bulk_fv"] for o in tb["offsets"])**(1/16)
    vote("row_1_"+str(new),b,row=row,possible=possible(row),geom=tb["tau2_geom16"],independent=raw_gm,
         expected_rel=abs(raw_gm/a[2]["tau2_geom16"]["tau2_geom16"]-1))
for v in (4.59,4.5901):
    z=t.TestEvaluator()._eval(w,*t._four_receipts(w,t_h1=v))
    emit("strict_fixture_5.1",tau=v,transport=z["transport_verdict"])
for first,last in ((.799,.785),(.785,.799)):
    b = copy.deepcopy(a)
    tb = b[3].pop("tau2_geom16")
    del b[3]["phi_deformed_j_load"]
    target = root/"dup.json"
    target.write_text(json.dumps(b[3])[:-1]+f',"phi_deformed_j_load":{first},"phi_deformed_j_load":{last}'+'}',encoding="utf-8")
    b[3] = w.assemble_eval_input_w1h(g._safe_load_json(target),tb)
    vote("duplicate_phi_"+str(first),b)
for mode in ("nonperc","nonconv","bad_origin","bad_c1r","negative_ke","mixed"):
    b = copy.deepcopy(a)
    tb=b[1]["tau2_geom16"]
    if mode=="nonperc":
        tb["offsets"][1].update(se_percolating=False,tau2_bulk_fv=None,sigma_se_rel_fv=0.)
        tb.update(g.aggregate_tau2_geom16_w1g(tb["offsets"]))
    if mode=="nonconv":
        tb["offsets"][1].update(fv_converged=False)
    if mode=="bad_origin":
        b[1]["voxel_load"]["tau2_bulk_fv"]+=.0001
    if mode=="bad_c1r":
        tb["c1r_roll"]["rel_tau2_raw"]=2e-6
    if mode=="negative_ke":
        b[1]["ke_am_over_wext_target"]=-.1
    if mode=="mixed":
        b[3]["phi_deformed_j_load"]=.799
        tb["state"]="bad"
    vote(mode,b)
for free0,free1,idx in ((15075,20480,1),(15076,20480,1),(22000,20479,1),(22000,20480,1),(22000,10240,0),(22000,10240,1)):
    rows=g.parse_nvidia_smi_csv(f"0,GPU-A,24576,{free0}\n1,GPU-B,24576,{free1}")
    r=w.evaluate_assigned_gpu_vram_preflight_w1h(14,assigned_device_id=str(idx),nvidia_smi_rows=rows)
    cap=max(2,min(18,round(min(.85*24576,.9*free0)/1024,1)))
    emit("vram", free=[free0,free1],device=idx,ok=r["ok"],row0=r["row0_is_assigned"],cap=r["producer_init_cap_gb"],independent=cap)
for mode in ("right","wrong_expected","other_seed","no_expected","fractional_grid","changed"):
    f = root/"state.npz"
    tiny(a[3] if mode=="other_seed" else a[1],f,nx=280.5 if mode=="fractional_grid" else 280)
    def sentinel(*args,**kwargs):
        if mode=="changed":
            with f.open("ab") as stream:
                stream.write(b"x")
        return dict(status="SENTINEL",rc=0)
    with patch.object(g,"run_tau2_geom16_from_npz_w1g",side_effect=sentinel) as mocked:
        expected={"no_expected":None,"wrong_expected":"f"*64}.get(mode,sha(f))
        r=w.run_tau2_geom16_from_npz_w1h(f, arm_name=t.H1,expect_npz_sha256=expected,ram_preflight_override=ram)
    emit("intake:"+mode,called=mocked.call_count,rc=r["rc"],status=r["status"],exposes_dir=str(root) in json.dumps(r))
rc,obj=cli("PRINT_ARM_ARGS","--arm",t.H1,"--out-dir","../CANARY")
emit("reject_echo",rc=rc,echoed="CANARY" in json.dumps(obj))
target=root/"old.json"
target.write_text('{"status":"OK"}',encoding="utf-8")
rc,out=cli("RUN_TAU2_16","--arm",t.H1,"--npz",root/"absent.npz","--out",target)
emit("failed_rerun",rc=rc,old_ok=json.loads(target.read_text())["status"]=="OK",
     refused=target.with_name("old.json.refused.json").exists(),directory_in_reason=str(root) in str(out.get("reason")))
temp.cleanup()
