"""F2. Replay previous E2 cases with the four required omissions. POSIX mock queue, no real devices, producer calls, or scheduler submissions."""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

repo=Path(sys.argv[1]).resolve()
runner=repo/"docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh"
assert hashlib.sha256(runner.read_bytes()).hexdigest()=="54b82c8aee24511381253768b7e73ef93e64cf10ee3d5a491d55e41de7158b82"
sys.path.insert(0,str(repo/"scripts"))
import suyoung_3d_wave1g as m
from test_suyoung_3d_wave1g import _make_valid_arm_receipt as make, _make_valid_g0_evidence as ev
seal=repo/"docs/data/suyoung_3d_wave1f_20261211"
g0=m.attach_g0_tau2_from_w1f_aggregate(seal/"tau2_geom16_all8.json",seal/"return_402802/out/w1f_m3_mu25_v0025_10c_s101.json")
def stage1(v):
    return m.evaluate_w1g_refine_stage1(g0,make("w1g_m3_mu25_v0025_12c_s101",tau2_g16=5.27),
        make("w1g_m3_mu25_v0025_10c_s202",tau2_g16=5.),make("w1g_m3_mu25_v0025_12c_s202",tau2_g16=v),g0_evidence=ev())
go=stage1(4.75)
hold=stage1(4.5)
assert go["stage2_eligible"] and not hold["stage2_eligible"]
assert go["seeds"]["s202"]["transport_verdict"]=="GO"
assert hold["seeds"]["s202"]["transport_verdict"]=="SCIENTIFIC_HOLD"
assert go["seeds"]["s202"]["rel_tau2_geom16"]==0.05
assert hold["seeds"]["s202"]["rel_tau2_geom16"]==0.1
assert go["contact_area_role"]=="diagnostic_only"
dumps=lambda d:json.dumps(d,ensure_ascii=True,separators=(',',':'))
expected={}
for key,other in [("s101","s202"),("s202","s101")]:
    for label in ["duplicated","missing_tag","null_tag","missing_arm","bad_reason","hold"]:
        d=copy.deepcopy(go)
        sd=d["seeds"][key]
        if label=="duplicated": d["seeds"][key]=copy.deepcopy(d["seeds"][other])
        elif label=="missing_tag": del sd["seed_tag"]
        elif label=="null_tag": sd["seed_tag"]=None
        elif label=="missing_arm": del d["seeds"][key]
        elif label=="bad_reason": sd["tech_reasons"]=["invalid"]
        else: sd["transport_verdict"]="SCIENTIFIC_HOLD"
        expected[key+"_"+label]=dumps(d)
d=copy.deepcopy(go)
d["seeds"]["s202"]["seed_tag"]="s101"
d["seeds"]["s101"]["seed_tag"]="s202"
expected["swapped_tags"]=dumps(d)
d=copy.deepcopy(go)
d["seeds"]["s303"]={**d["seeds"]["s101"],"seed_tag":"s303"}
expected["extra_seed"]=dumps(d)
for suffix,value in [("bool",True),("float",1.),("str","1")]:
    expected["stage_"+suffix]=dumps({**go,"stage":value})
for token in ("1e400","-1e400","NaN","Infinity","-Infinity"):
    expected["nf_"+token]=dumps(go).replace('"rel_tau2_geom16":0.05','"rel_tau2_geom16":'+token,1)
    assert expected["nf_"+token]!=dumps(go)
for k in ["z_alignment_tested","contact_area_gated","auto_rerun_on_recontact","physics_result","three_dimensional_go","stage3_go"]:
    expected[k+"_true"]=dumps({**go,k:True})
expected["g0_error"]=dumps({**go,"g0_evidence_errors":["bad"]})
expected["actual_hold"]=dumps(hold)
expected["missing_path"]=None
expected["malformed"]="{"
adjacent={}
for k in ["z_alignment_tested","contact_area_gated","auto_rerun_on_recontact","contact_area_role"]:
    assert k in go
    adjacent["omit_"+k]=dumps({key:v for key,v in go.items() if key!=k})
needle='"seed_tag":"s202"'
for before in (True,False):
    extra='"seed_tag":"s101"'
    adjacent["duplicate_seed_tag_wrong_"+("first" if before else "last")]=dumps(go).replace(needle,extra+','+needle if before else needle+','+extra,1)
needle='"s202":'+dumps(go["seeds"]["s202"])
extra='"s202":'+dumps(hold["seeds"]["s202"])
assert dumps(go).count(needle)==1
for before in (True,False):
    adjacent["duplicate_s202_hold_"+("first" if before else "last")]=dumps(go).replace(needle,extra+','+needle if before else needle+','+extra,1)
assert all(d!=dumps(go) for d in adjacent.values())
assert len(adjacent)==8 and len(expected)==32
for label, raw in adjacent.items():
    if not label.startswith("duplicate_"):
        assert label[5:] not in json.loads(raw)
        continue
    repeats=[]
    def seen_pairs(pairs):
        obj={}
        for key,item in pairs:
            if key in obj:
                repeats.append(key)
            obj[key]=item
        return obj
    parsed=json.loads(raw,object_pairs_hook=seen_pairs)
    assert repeats==["s202" if "s202" in label else "seed_tag"]
    assert (parsed==go)==label.endswith("_first")
scope_types={}
for k in ("z_alignment_tested","contact_area_gated","auto_rerun_on_recontact"):
    for variant,val in [("null",None),("zero",0),("text","false")]:
        scope_types[k+"_"+variant]=dumps({**go,k:val})
for variant,val in [("null",None),("wrong","not_diagnostic_only"),("false",False)]:
    scope_types["contact_area_role_"+variant]=dumps({**go,"contact_area_role":val})
assert len(scope_types)==12
evidence={}
with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)
    fake=base/"mock"
    fake.mkdir()
    calls=base/"events"
    env={**os.environ,"PATH":str(fake)+":"+os.environ["PATH"],"PYTHONDONTWRITEBYTECODE":"1",
       "RUN_DIR":str(base/"run"),"CODE_ROOT":str(repo),"OUT_DIR":str(base/"out"),"PY_VENV":sys.executable,
       "SUBMIT_LOG":str(calls),"GPU_LANES":"2","ASSIGNED_GPU_IDS":"0,1","CUDA_VISIBLE_DEVICES":"","OPENBLAS_NUM_THREADS":"1"}
    for name,body in {"sinfo":'echo "rtx3090|up|14-00:00:00|2|idle|0/80/0/80"',
        "squeue":"exit 0","sbatch":'echo called >> "$SUBMIT_LOG"; echo 990001',
        "nvidia-smi":'echo "0, GPU-a, 24576, 22528"; echo "1, GPU-b, 24576, 22528"'}.items():
        p=fake/name
        p.write_text("#!/bin/sh\n"+body+"\n")
        p.chmod(0o755)
        assert shutil.which(name,path=env["PATH"])==str(p)
    def count():
        return len(calls.read_text().splitlines()) if calls.exists() else 0
    for group,d in [("required",expected),("adjacent",adjacent),("scope_types",scope_types),("control",{"go":dumps(go)})]:
        results={}
        for name,txt in d.items():
            path=base/(name+".json")
            if txt is not None:path.write_text(txt,encoding="utf8")
            n=count()
            r=subprocess.run(["bash",str(runner),"start-stage2","--confirm-stage1-go","--confirm-first-author-go",
                "--stage1-verdict",str(path)],cwd=base,env=env,capture_output=True,text=True,timeout=30)
            results[name]={"rc":r.returncode,"mock_submissions":count()-n}
        evidence[group]=results
    assert all(obs=={"rc":2,"mock_submissions":0} for obs in evidence["required"].values())
    assert all(obs=={"rc":2,"mock_submissions":0} for obs in evidence["adjacent"].values()),evidence["adjacent"]
    assert all(obs=={"rc":2,"mock_submissions":0} for obs in evidence["scope_types"].values())
    assert count()==1
    assert evidence["control"]["go"]=={"rc":0,"mock_submissions":1},r.stdout
print(json.dumps(evidence,sort_keys=True,indent=2))
