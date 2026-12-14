"""W1G-S1-RES-1214. Run at the fixed repository root using Python -B.
Only recovered JSON, digests, registered assembly and the evaluation CLI.
No state-file read, solver invocation, threshold edits or invented inputs.
"""
from decimal import Decimal as D, getcontext
from itertools import product
from pathlib import Path
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("Assertions required")
getcontext().prec = 70
base = Path("docs/data/suyoung_3d_wave1g_stage1_20261214")
r = base / "return_406783"
o, p = r / "out_wave1g", r / "post_stage1"
f = Path("docs/data/suyoung_3d_wave1f_20261211")
tool = Path("scripts/suyoung_3d_wave1g.py")
reg = Path("docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md")
launcher = reg.with_name("w1g_run.sh")
g0name = "w1f_m3_mu25_v0025_10c_s101"
arms = [g0name] + ["w1g_m3_mu25_v0025_" + s for s in ("12c_s101", "10c_s202", "12c_s202")]
g0path = f / "return_402802/out" / (g0name + ".json")
aggpath = f / "tau2_geom16_all8.json"
evpath = p / "g0_c1r_and_floor_evidence.json"
evalpath = p / "eval_stage1.json"
assembler = p / "assemble_w1g_stage1.py"
out = {"request_id":"W1G-S1-RES-1214", "pin":"d3f201e9415c2c211f32c4174e44936ee04f62ac",
       "mode":"repository_replay_only", "npz_rehashed_here":False, "pre_mask_files_available":False}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def unique(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs)
    return obj

def finite(s):
    val = float(s)
    assert math.isfinite(val)
    return val

def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_float=finite, parse_constant=finite)

def canon(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))

def dec(val):
    assert type(val) in (int, float)
    return D(str(val))

def manifest(name):
    data, marked = {}, set()
    for line in (r / name).read_text("utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        h, path, flag = re.fullmatch(r"([0-9a-f]{64})  (\S+)(  \(가림\))?", line).groups()
        assert path not in data
        data[path] = h
        if flag:
            marked.add(path)
    return data, marked

raw, marked = manifest("RAW_SHA256_BEFORE_MASK.txt")
current, unused = manifest("SHA256SUMS.txt")
files = {x.relative_to(r).as_posix():x for x in r.rglob("*") if x.is_file()
         and x not in (r/"RAW_SHA256_BEFORE_MASK.txt", r/"SHA256SUMS.txt")}
assert (base/"README.md").is_file()
assert not unused and len(files) == 27 and current == {n:sha(x) for n,x in files.items()}
assert raw.keys() == current.keys()
assert marked == {n for n in raw if raw[n] != current[n]}
assert marked == {start + arm + ".json" for arm in arms[1:] for start in ("out_wave1g/", "post_stage1/eval_in_")}
for x in files.values():
    if x.suffix == ".json":
        read(x)
assert sha(tool) == "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a"
assert sha(assembler) == "07cde733308f9eb3a60fa7c90ee695a32201c32a8c1f0850d9dee4af298fc0aa"
out["review_read_hashes"] = {x.name:sha(x) for x in (reg,launcher,tool,assembler,base/"README.md",
    r/"SHA256SUMS.txt",r/"RAW_SHA256_BEFORE_MASK.txt",evalpath,evpath,g0path,aggpath)}
out["inventory"] = dict(repository_sha_ok=len(files), matching_both_lists=21, different_tagged=sorted(marked),
                        external_manifest_in_stage1=(base/"npz_external_manifest.json").exists())
for key, src in (("eval",evalpath),("g0ev",evpath)):
    assert (p/"logs"/("stdout_"+key+".json")).read_bytes() == src.read_bytes()
assert len(list((p/"logs").glob("*.out"))) == 5
for log in (p/"logs").glob("*.out"):
    assert re.findall(r"\bRC=(\d+)\b",log.read_text("utf-8")) == ["0"]
out["post_task_rc0"] = 5

g0, agg, ev, sealed = [read(x) for x in (g0path,aggpath,evpath,evalpath)]
assert sha(g0path) == ev["receipt_sha256"] == "496f5f2cd4890197d59f9794921ae4d7a84de520b9383f913bd972bba0b4e656"
assert sha(aggpath) == "1c00450fd57b1c37bc6d9d2e0621cab754ad805aff2f3d0a1e9132a7e7323f9e"
fext = read(f/"npz_external_manifest.json")["files"][g0name+".npz"]
inp, = [it for it in agg["inputs"] if it["role"] == g0name]
g0row, = [it for it in agg["results"] if it["arm"] == g0name]
g0sha = "0d6edd8d57e9050eb26cf36c4e0f2503fc2c60cc5a796d984e6299f400c1c3a1"
assert g0sha == g0["state_npz_sha256"] == ev["npz_sha256_before"] == ev["npz_sha256_after"] == fext["sha256"]
assert all(inp[k] == g0sha for k in ("sha256","sha256_expected","sha256_after")) and inp["sha256_ok"] is True
assert fext["bytes"] == ev["npz_bytes"] == 520283381 and ev["rc"] == 0 and ev["arm"] == g0name
assert ev["floor_se_and_am_ok"] is True and min(ev["z_min_se_minus_z_floor_dx"],ev["z_min_am_minus_z_floor_dx"]) >= -0.6
assert ev['ram_preflight']['ok'] is True
assert len(fext["bc_keys_checked"]) == 9 and fext["bc_mismatches"] == []
out["g0_record"] = {"npz_sha256_declared":g0sha, "npz_bytes":ev["npz_bytes"],
                    "floor_distances_dx":[ev["z_min_se_minus_z_floor_dx"],ev["z_min_am_minus_z_floor_dx"]]}
blocks = [g0row["tau2_geom16"]]
recs = [g0]
ins = []
out["new_arm_bindings"] = {}
for i, arm in enumerate(arms[1:], 1):
    recfile = o/(arm+".json")
    tfile = p/("t16_"+arm+".json")
    efile = p/("eval_in_"+arm+".json")
    ins.append(efile)
    orig, block, aug = map(read,(recfile,tfile,efile))
    meta = unique([x.split("=",1) for x in (o/"done"/(arm+".done")).read_text("utf-8").splitlines()])
    assert meta["arm"] == arm == orig["name"] == block["arm"] and meta["rc"] == "0"
    assert meta["json_sha256"] == raw["out_wave1g/"+arm+".json"]
    assert meta["npz_sha256"] == orig["state_npz_sha256"] and int(meta["npz_bytes"]) > 0
    assert type(block["rc"]) is int and block["rc"] == 0 and block["state"] == "load" and dec(block["r_gb"]) == 0
    assert block["ram_preflight"]["ok"] is True and block["ram_preflight"]["rc"] == 0
    assert (p/"logs"/f"stdout_g{i}.json").read_bytes() == tfile.read_bytes()
    assert recfile.read_bytes().count(b'~/') == efile.read_bytes().count(b'~/') == 1
    assert orig["save_state_path"].startswith("~/") and orig["save_state_path"].endswith(arm+".npz")
    assert "tau2_geom16" not in orig
    insblock = aug.pop("tau2_geom16")
    assert canon(aug) == canon(orig)
    parity = insblock.pop("origin_parity")
    assert canon(insblock) == canon(block)
    assert parity["topology_parity"] == "MATCH_PERCOLATING" and parity["status"] == "OK" and dec(parity["abs_diff"]) == 0
    assert [block["vox_nx"],block["vox_ny"]] == orig["grid"][:2]
    for coord, key in zip(block["window_box"],("z_floor_box","z_after_load_box"),strict=True):
        assert abs(dec(coord)-dec(orig[key])) <= D("0.0000005")
    recs.append(orig)
    blocks.append(block)
    out["new_arm_bindings"][f"G{i}"] = dict(done_to_raw_sha=True, declared_npz_sha256=meta["npz_sha256"],
        declared_npz_bytes=int(meta["npz_bytes"]), masked_receipt_vs_eval_fields_equal=True, t16_content_preserved=True,
        t16_top_level_digest_keys=sorted(k for k in block if "sha256" in k))
assert recs[0]["pack_sha256"] == recs[1]["pack_sha256"] == ev["pack_sha256"]
assert recs[2]["pack_sha256"] == recs[3]["pack_sha256"] != recs[0]["pack_sha256"]

# Independent arithmetic from stored 16 rows. Decimal logs, never the printed four-place means.
phases = list(product((0,.25,.5,.75), repeat=2))
def gm(block):
    rows = block["offsets"]
    assert [(r["ox_dx"],r["oy_dx"]) for r in rows] == phases
    assert all(r["fv_converged"] is True and r["se_percolating"] is True for r in rows)
    assert block["n_offsets"] == block["n_percolating"] == block["n_converged"] == 16
    assert block["status"] == "OK"
    val = (sum(dec(r["tau2_bulk_fv"]).ln() for r in rows)/16).exp()
    assert abs(val - dec(block["tau2_geom16"])) < D("1e-12")
    return val
def rel(a,b):
    return abs(a-b)/max(a,b)

target = D("0.30")
per_arm, ts = {}, []
pressure = [f"p_{side}_{phase}_gpa" for phase in ("at_target","hold_last25") for side in ("top","bot")]
for i,(rec,b) in enumerate(zip(recs,blocks,strict=True)):
    cells = 10 if i in (0,2) else 12
    assert rec["name"] == arms[i] and rec["cells_per_d_se"] == cells and rec["seed"] == (101 if i<2 else 202)
    assert rec["platen_mach"] == .0025 and rec["grid"][:2] == [cells*20]*2
    assert rec["am_model"] == "full_mpm" and rec["mu_am_se"] == .25
    assert rec["reached_target"] is True and rec["status"] == "AM_3WAY_PASS" and rec["nonfinite_count"] == 0
    assert all(rec[key] is False for key in ("physics_result","stage3_go","three_dimensional_go"))
    bc = dict(bc_fix_generation="w1f_route_ii_bc_v2",floor_bc="k_floor",lid_bc="linear",lid_control="two_stage_servo",
              floor_plane_k=cells//2, floor_plane_box=.025,lid_slow_trigger_frac=.75,lid_slow_factor=.25,lid_servo_kp=.5)
    assert set(bc)==set(fext["bc_keys_checked"]) and all(rec[k]==v for k,v in bc.items())
    assert dec(rec["target_gpa"])==target and dec(rec["w_ext_load"])>0
    assert all(0<=dec(rec[k])<D("0.01") for k in ("ke_am_over_wext_target","ke_se_over_wext_target"))
    dev = max(abs(dec(rec[k])-target)/target for k in pressure)
    assert dev<D("0.15")
    ts.append(gm(b))
    vl=rec["voxel_load"]
    origin = b["offsets"][0]
    assert vl["fv_converged"] is True and vl["se_percolating"] is True
    assert dec(vl["tau2_bulk_fv"]) == dec(origin["tau2_bulk_fv"])
    cr = (ev if i==0 else b)["c1r_roll"]
    assert cr["arm"]==arms[i] and cr["status"]=="WITHIN_TOL_FULL_F64"
    assert 0<dec(cr["rel_tau2_raw"])<=dec(cr["tol"])==D("1e-6") and dec(cr["abs_phi_raw"])==0
    assert cr["receipt_display_match"]=="EXACT_RECEIPT_4DP_5DP"
    per_arm[f"G{i}"] = dict(name=rec["name"],tau2_geom16=str(+ts[i])[:19], origin_tau2=vl["tau2_bulk_fv"],
        n_converged=16,n_percolating=16,phi=rec["phi_deformed_j_load"],f_am=rec["f_am_top_hold_end"],
        max_pressure_deviation=float(dev),c1r=cr,bc9_receipt_ok=True,top_box=rec["z_after_load_box"])
out["independent_arms"]=per_arm
pairs={}
for seed, i in (("s101",0),("s202",2)):
    a,z = recs[i:i+2]
    dp, df = (abs(dec(z[k])-dec(a[k])) for k in ("phi_deformed_j_load","f_am_top_hold_end"))
    dt = rel(ts[i],ts[i+1])
    gaps = [(dec(z[k])-dec(a[k]))/target for k in pressure]
    par = max(map(abs,gaps+[(gaps[0]+gaps[1])/2,(gaps[2]+gaps[3])/2]))
    assert par<D("0.1") and df<D("0.05")
    mechanical = "GO" if dp<D("0.01") else "SCIENTIFIC_HOLD"
    transport = "GO" if dt<D("0.10") else "SCIENTIFIC_HOLD"
    q = sealed["seeds"][seed]
    assert mechanical==q["mechanical_verdict"] and transport==q["transport_verdict"]
    assert dp==dec(q["d_phi_deformed_j_load"]) and df==dec(q["d_f_am_top_hold_end"])
    assert abs(dt-dec(q["rel_tau2_geom16"])) < D("1e-15")
    assert abs(par-dec(max(q["pair_pressure_parity"].values()))) < D("1e-15")
    assert dec(z["phi_deformed_j_load"])>dec(a["phi_deformed_j_load"]) and ts[i+1]<ts[i]
    assert abs(dec(z["z_after_load_box"])-dec(a["z_after_load_box"])) > D("1e-4")
    pairs[seed] = dict(d_phi=str(dp),d_f_am=str(df),rel_tau2=float(dt),mechanical=mechanical,
                       transport=transport,pressure_max=float(par),require_match_expected="REFUSED_WINDOW_MISMATCH")
out["pairs"]=pairs
for dimension in ("mechanical","transport"):
    assert not all(v[dimension]=="GO" for v in pairs.values()) and sealed[dimension+"_verdict"]=="SCIENTIFIC_HOLD"
assert sealed["stage2_eligible"] is False
assert sealed["mech_reasons"] == [f"s202:d_phi={D(pairs['s202']['d_phi']):.6f}>=0.01"]
assert sealed["transport_reasons"] == [f"s202:rel_tau2_geom16={pairs['s202']['rel_tau2']:.6f}>=0.1"]
old, = [it for it in agg["results"] if it["arm"]=="w1f_m3_mu25_v0025_8c_s101"]
out["wave1f_s101_ref_rel"]=float(rel(gm(old["tau2_geom16"]),ts[0]))

# Independent data checks above precede the unmodified assembler and JSON-only CLI.
def run_json(args):
    s = subprocess.run([sys.executable,"-B","-X","utf8",*map(str,args)],capture_output=True,check=True)
    return s.stdout.replace(b"\r\n", b"\n")
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td)
    for x in p.glob("t16_*.json"):
        shutil.copyfile(x,tmp/x.name)
    std=run_json([assembler,"scripts",o,tmp])
    assert std==(p/"logs/stdout_assemble.txt").read_bytes()
    assert all((tmp/z.name).read_bytes()==z.read_bytes() for z in ins)
    args=[tool,"EVAL_STAGE1","--g0",g0path,"--g0-agg",aggpath,"--g0-evidence",evpath,
          "--g1",tmp/ins[0].name,"--g2",tmp/ins[1].name,"--g3",tmp/ins[2].name,"--out",tmp/"result.json"]
    std = run_json(args)
    assert std == (tmp/"result.json").read_bytes() == evalpath.read_bytes()
    out["replay"]=dict(assembled_byte_equal=3,eval_sha256=sha(tmp/"result.json"),json_only_rc=0,
                       output_byte_equal=True,mech=sealed["mech_reasons"],transport=sealed["transport_reasons"],
                       stage2_eligible=sealed["stage2_eligible"],tech=sealed["tech_reasons"],
                       g0_errors=sealed["g0_evidence_errors"],completion=sealed["completion_class"],
                       unload=sealed["unload_fv_status"])
sys.path.insert(0,"scripts")
import suyoung_3d_wave1g as frozen
ok, prod, errs = frozen.verify_producer_pins()
assert ok and not errs
out["producer_pins"]=prod
expected = ("tool_sha256","case_plan_sha256","producer_sha256","inputs","registry_sha256","results","derived")
out["absent_in_eval"]=[k for k in expected if k not in sealed]
assert "inputs" not in sealed and not sealed["g0_evidence_errors"] and not sealed["tech_reasons"]
assert all(sealed[k] is False for k in ("physics_result","stage3_go","three_dimensional_go","stage2_eligible","contact_area_gated","z_alignment_tested","auto_rerun_on_recontact"))
assert sealed["contact_area_role"]=="diagnostic_only"
out["missing_hash_keys_in_entire_eval"] = not re.search(r'"[^"]*sha256[^"]*"\s*:',evalpath.read_text("utf-8"))
# Only a format diagnostic. The CLI returns a verdict, without a complete P201 receipt.
def no_results(_):
    raise AssertionError("No results array was expected in the verdict")
test=frozen.verify_w1g_receipt_integrity(sealed,expected_roles=tuple(arms),recompute_derived=no_results)
assert any("inputs_empty_or_missing" in why for why in test["reasons"])
assert any("missing_raw_results" in why for why in test["reasons"])
out["p201_format_test"]={"rc":test["rc"],"reasons":test["reasons"]}
assert test["rc"] == 2
out["hygiene"]={}
for label, folder in (("returned_tree",r),("with_readme",base)):
    h=frozen.scan_archive_and_tree_hygiene(folder)
    out["hygiene"][label]={k:h[k] for k in ("rc","status","n_violations")}
pattern=frozen._FORBIDDEN_HYGIENE_RE
hits=[(i,len(pattern.findall(line))) for i,line in enumerate((base/"README.md").read_text("utf-8").splitlines(),1) if pattern.search(line)]
out["hygiene"]["readme_hit_lines_and_counts"]=hits
assert all(not pattern.search(x.name) and not pattern.search(x.read_text(encoding="utf-8")) for x in r.rglob("*") if x.is_file())
out["hygiene"]["all_return_files_including_out_clear"]=True
assert out["hygiene"]["returned_tree"]["rc"]==0 and out["hygiene"]["with_readme"]["rc"]==2
print(json.dumps(out,indent=2,ensure_ascii=True,sort_keys=True,allow_nan=False))
