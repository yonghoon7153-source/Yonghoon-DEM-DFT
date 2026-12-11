"""Run at the root of the isolated review checkout. CPU metadata and arithmetic only."""
import ast
import codecs
import hashlib
import json
import re
import subprocess
from decimal import Decimal as D
from pathlib import Path

repo = Path.cwd()
d = Path("docs/data/suyoung_3d_wave1f_20261211")
out = d/"return_402802/out"
spec = Path("docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md")
source_tip = "6c6c31245f3b8418aa6e5e4d5b4e321a74c7c9df"
previous = "a81419f017bc9675dfbcc121572af1900f9e78ec"
name = "w1f_m3_mu25_v0025_10c_s101"
receipt_file = out/(name+".json")
aggregate_file = d/"tau2_geom16_all8.json"
def read(path):
    return json.loads(path.read_bytes(),parse_float=D)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def git(*args):
    return subprocess.check_output(["git","-c","safe.directory="+repo.as_posix(),*args]).decode().strip()
def checks(path):
    return dict((row.split(maxsplit=1)[1].removeprefix("./"),row.split(maxsplit=1)[0]) for row in path.read_text(encoding="utf8").splitlines() if row)
text = spec.read_text(encoding="utf8")
receipt,aggregate,external = read(receipt_file),read(aggregate_file),read(d/"npz_external_manifest.json")["files"][name+".npz"]
local,returned = checks(d/"SHA256SUMS.txt"),checks(out/"SHA256SUMS")
matches = dict(receipt=digest(receipt_file),aggregate=digest(aggregate_file),external_digest_declaration=external["sha256"])
assert all(text.count(value)==1 for value in matches.values())
assert matches["receipt"] == local[receipt_file.relative_to(d).as_posix()] == returned[name+".json"]
assert matches["aggregate"] == local[aggregate_file.name]
assert matches["external_digest_declaration"] == returned[name+".npz"] == receipt["state_npz_sha256"]
inputs = [v for v in aggregate["inputs"] if v["role"] == name]
assert len(inputs)==1 and inputs[0]["sha256_expected"]==inputs[0]["sha256_after"]==inputs[0]["sha256"]==external["sha256"]
rows = {v["arm"]:v["tau2_geom16"] for v in aggregate["results"]}
assert len(rows)==len(aggregate["results"])==8 and rows[name]["n_converged"]==rows[name]["n_percolating"]==16
assert rows[name]["tau2_single"]==receipt["voxel_load"]["tau2_bulk_fv"]
c1r=[k for k,v in rows.items() if "c1r_roll" in v]
assert c1r==["w1f_m3_mu25_v0025_8c_s101"] and rows[c1r[0]]["c1r_roll"]["status"]=="EXACT"
code_file=Path("scripts/suyoung_3d_wave1f.py")
code=code_file.read_text(encoding="utf8")
assert '"max_load_steps": 480000' in code and receipt["steps_load"]==204560
assert "max_load_steps" not in receipt and receipt["name"]==name and receipt["seed"]==101
assert receipt["label"]=="DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014"
assert receipt["pack_sha256"] in text and all(v in text for v in ("w1f_route_ii_bc_v2","600000","WAVE1F_LABEL"))
target=D("5.10")
def compare(a,b):
    return abs(a-b)/max(a,b)
true_t=rows[name]["tau2_geom16"]
other_t=rows[c1r[0]]["tau2_geom16"]
role_demo=[compare(v,target) for v in (true_t,other_t)]
assert role_demo[0]<D(".10")<=role_demo[1]
# Near the boundary a hypothetical 0.27% upward fluctuation of the reference can move a classification.
near=D('5.035')
sensitivity=[compare(v,near) for v in (true_t,true_t*D('1.0027'))]
assert sensitivity[0]<D('.1')<=sensitivity[1]
# Check correction surface by name and hashes, without consulting any protected result contents.
changed=git("diff","--name-status",previous,source_tip).splitlines()
assert all(row.startswith("A\t") and row.split("\t")[1].startswith(("docs/reviews/codex_review_w1f_res2_", "docs/reviews/codex_w1f_res2_evidence_", "docs/reviews/codex_w1g_prereg_request_", "docs/reviews/suyoung_3d_wave1g_10c12c_conv_", "docs/collab/agy_to_claude/")) for row in changed)
assert not Path("scripts/suyoung_3d_wave1g.py").exists()
producers={p:digest(Path(p)) for p in ("scripts/suyoung_3d_am_benchmark.py","scripts/suyoung_3d_stage4_dev.py","scripts/additives.py","scripts/suyoung_3d_wave1f.py")}
assert all(v in text for v in producers.values())
assert all(git("rev-parse",previous+":"+p)==git("rev-parse",source_tip+":"+p) for p in producers)
raw=spec.read_bytes()
alias=read(next(out.glob("env*json")))["machine_alias"]
patterns={"machine_alias":r"(?i)(?<![a-z0-9])"+re.escape(alias)+r"(?![a-z0-9])",
"private_home":r"(?i)(?:[\\/](?:h"+"ome|us"+"ers|ro"+"ot)[\\/]|~[\\/])",
"drive":r"(?i)\b[a-z]:[\\/]","email":r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}",
"ipv4":r"(?<![\w.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![\w.])",
"scope_escalation":r'(?i)(?:physics_result|stage3_go|three_dimensional_go|z_alignment_tested|contact_area_gated)\s*[=:]\s*true'}
hyg={"CR":raw.count(b"\r"),"BOM":int(raw.startswith(codecs.BOM_UTF8)),**{k:len(re.findall(p,text)) for k,p in patterns.items()}}

# Compare complete identifier tokens with fingerprints of the four operator aliases.
# The publishable output reveals only the number of matches.
private_alias_fingerprints = ['55c1abb13f20d83dd3599db2c8febd3c3796799e626ea8706b0e87af8a44d59c', 'c532183478699ec1785050b2835e646c5066c70e92229591119ae7dd42414021', 'f367c8425a6d61697f0f9ea168c322be9009e80a1c65484da9a7a9c7acc31aa6', 'f8e0095506b9988416c331f1a44a063089ff5666c860af3ba16b70896b3d1418']
tokens = re.findall(r"[A-Za-z0-9]+",text.lower())
hyg["known_cluster_alias_tokens"] = sum(hashlib.sha256(token.encode()).hexdigest() in private_alias_fingerprints for token in tokens)
hyg["explicit_login_or_address_port"] = len(re.findall(r"(?:https?://[^/\s]+:[0-9]{2,5}|[A-Za-z0-9._-]+@[A-Za-z0-9.-]+:)",text))

assert not any(hyg.values()),hyg
assert all(x in text for x in ("C_seed(0)","C_end(0)","A_raw","A_coarea","SE-SE pairs","a_eq/dx","C_end_rigid_proxy","개별 등가접촉반경 전체 분포","16-위상","비식별 범용 러너","위생 위반 자동 차단"))
# Independent regeneration of the three-point Richardson exponent in section 5.
vals=[rows["w1f_m3_mu25_v0025_"+str(c)+"c_s101"]["tau2_geom16"] for c in (6,8,10)]
ratio=(vals[0]-vals[1])/(vals[1]-vals[2])
lo,hi=D('.01'),D(8)
for _ in range(80):
    p=(lo+hi)/2
    v=(D(6)**(-p)-D(8)**(-p))/(D(8)**(-p)-D(10)**(-p))
    if v<ratio:lo=p
    else:hi=p
p=(lo+hi)/2
forecast=vals[2]+(vals[2]-vals[1])*(D(12)**(-p)-D(10)**(-p))/(D(10)**(-p)-D(8)**(-p))
print(json.dumps(dict(pins=matches, size=external["bytes"],npz_binary_hashed=False,npz_in_seal=bool(list(d.rglob("*.npz"))),G0_label=receipt["label"],G0_pack=receipt["pack_sha256"],steps_load=receipt["steps_load"],old_cap_in_case_plan=480000,load_cap_recorded_in_G0_receipt=False,correct_G0_tau=true_t,selected_8c_tau=other_t,C1R_saved_only=c1r,C1R_of_G0_saved=False,role_binding_demo=dict(hypothetical_12c=target,correct_rel=role_demo[0],wrong_row_rel=role_demo[1]),nondeterminism_illustration=dict(hypothetical_12c=near,base=sensitivity[0],ref_plus_point27pct=sensitivity[1],empirical_repeatability_estimate=False),W1F_se_floor_dx=external["z_min_se_minus_z_floor_dx"],W1F_am_floor_dx=external["z_min_am_minus_z_floor_dx"],locked_hashes=producers,added_paths_only=len(changed),scope_hygiene=hyg,prior_diagnostic_forecast=dict(p=p,twelve=forecast,rel=compare(vals[2],forecast))),default=str,indent=2))
