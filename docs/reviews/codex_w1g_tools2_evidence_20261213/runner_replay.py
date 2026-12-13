"""POSIX-only runner audit. Only local mock queue, devices and producer are invoked."""
import copy
import hashlib

import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile

from decimal import Decimal, InvalidOperation
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
artifact = repo / "docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211"
runner = artifact / "w1g_run.sh"
scripts = repo / "scripts"
sys.path.insert(0,str(scripts))
import suyoung_3d_wave1g as tool

def executable(path, body):
    path.write_text(body)
    path.chmod(0o755)

def command(args, env, cwd):
    proc=subprocess.run(args,cwd=cwd,env=env,text=True,capture_output=True,timeout=70)
    return proc.returncode, proc.stdout+proc.stderr

def neutral_tree(tar):
    return all(m.uid==0 and m.gid==0 and not m.uname and not m.gname for m in tar.getmembers())

def numeric_spelling(token):
    try:
        return Decimal(token)
    except InvalidOperation:
        return token

evidence = {}
with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp); fake=base/"fake_bin"; fake.mkdir()
    run=base/"run"; run.mkdir(); out=base/"out"
    # Static fixture programs; no process submitted to any scheduler.
    executable(fake/"sinfo", '#!/bin/sh\nprintf "%s\\n" "rtx3090|up|14-00:00:00|2|idle|0/80/0/80"\n')
    executable(fake/"squeue", '#!/bin/sh\ncase " $* " in *" -n "*) exit 0 ;; esac\nprintf "%s\\n" "${QUEUE_ROWS:-}"\n')
    executable(fake/"sbatch", '#!/bin/sh\nprintf "called\\n" >> "$SUBMIT_LOG"\nprintf "990001\\n"\n')
    executable(fake/"nvidia-smi", '#!/bin/sh\nprintf "%s\\n" "0, GPU-a, 24576, 22528" "1, GPU-b, 24576, ${GPU1_FREE:-22528}"\n')
    fixture=base/"synthetic_producer.py"
    executable(fixture, '''import json, os, sys
from pathlib import Path
args=sys.argv[1:]
if args[0]=="U10_UNIT":
    sys.exit(0)
assert args[0]=="RUN_3WAY"
def get(k):
    return args[args.index(k)+1]
p=Path(os.environ["CALL_LOG"])
with p.open("a") as f:
    f.write(json.dumps(args)+"\\n")
if os.environ.get("STUB_FAIL")=="yes":
    sys.exit(23)
import hashlib, numpy as np
npz=Path(get("--save-state"))
np.savez(npz,tiny=np.arange(4),name=np.array([get("--name")]))
Path(get("--out")).write_text(json.dumps({"synthetic":True,"name":get("--name"),"physics_result":False,"state_npz_sha256":hashlib.sha256(npz.read_bytes()).hexdigest()}))
''')
    pyshim=fake/"testpy"
    executable(pyshim,'''#!/bin/sh
case "$1" in
    */suyoung_3d_am_benchmark.py) shift; exec "$REAL_TEST_PY" "$TEST_PRODUCER" "$@" ;;
esac
if [ "$1" = "-" ]; then
    case "${2:-}" in
        */suyoung_3d_am_benchmark.py) shift 2; exec "$REAL_TEST_PY" - "$TEST_PRODUCER" "$@" ;;
    esac
fi
exec "$REAL_TEST_PY" "$@"
''')
    calls=base/"calls"; submits=base/"submits"
    env={**os.environ, "PATH":str(fake)+":"+os.environ["PATH"], "PYTHONDONTWRITEBYTECODE":"1",
         "RUN_DIR":str(run),"CODE_ROOT":str(repo),"OUT_DIR":str(out),"PY_VENV":str(pyshim),"REAL_TEST_PY":sys.executable,
         "TEST_PRODUCER":str(fixture), "CALL_LOG":str(calls),"SUBMIT_LOG":str(submits),
         "GPU_LANES":"2","ASSIGNED_GPU_IDS":"0,1","CUDA_VISIBLE_DEVICES":"0,1","OPENBLAS_NUM_THREADS":"1"}
    def action(args, **changes):
        return command(["bash",str(runner),*args],{**env,**changes},base)
    def submissions():
        return len(submits.read_text().splitlines()) if submits.exists() else 0
    def run_batch(n, **changes):
        # PY_VENV wraps both child producer entry methods before this script runs.
        return command(["bash",str(run/f"w1g_stage{n}.sbatch")],{**env,**changes},base)
    def records():
        return [json.loads(i) for i in calls.read_text().splitlines()] if calls.exists() else []
    assert action(["check"])[0]==0
    assert action(["check"],QUEUE_ROWS="bad row")[0]!=0
    assert action(["check"],QUEUE_ROWS="rtx3090-5 16 gres/gpu:rtx3090=4")[0]!=0
    assert action(["check"],GPU1_FREE="6144")[0]!=0
    assert action(["start-stage1"])[0]!=0
    assert action(["start-stage1","--confirm-first-author-go"])[0]==0
    evidence["s1_submission_control"]=submissions()
    rc,msg=run_batch(1,STUB_FAIL="yes")
    flags=list((out/"done").glob("*.done"))
    failure={"batch_rc":rc,"stage_done":"WAVE1G_STAGE_DONE" in msg,
             "mock_producer_calls":len(records()), "failed_done_files":sum("rc=23\n" in p.read_text() for p in flags),
             "arm_json":len(list(out.glob("w1g_*.json"))),"arm_npz":len(list(out.glob("w1g_*.npz")))}
    assert failure["mock_producer_calls"]==3
    failure.update(failed_markers=len(list((out/"failed").glob("*.failed"))),done_count=len(flags),stage_failed="WAVE1G_STAGE_FAILED" in msg)
    failure["strict_before_resume_rc"]=action(["bundle"])[0]
    failure["partial_before_resume_rc"]=action(["bundle-partial"])[0]
    manifest=out/"bundle_manifest.json"
    failure["partial_class"]=json.loads(manifest.read_bytes())["bundle_class"]
    with tarfile.open(run/"w1g_partial_bundle.tgz") as tar:
        failure["partial_neutral"]=neutral_tree(tar)
    assert rc==1 and not flags and failure["failed_markers"]==3 and failure["stage_failed"]
    n=len(records()); rc,msg=run_batch(1);failure["resume_rc"]=rc;failure["resume_calls"]=len(records())-n
    bundlerc,bundlemsg=action(["bundle"]); failure["bundle_rc"]=bundlerc;failure["bundle_ok"]="BUNDLED_OK" in bundlemsg
    assert failure["strict_before_resume_rc"]==2 and failure["partial_before_resume_rc"]==0
    assert failure["resume_calls"]==3 and rc==0 and bundlerc==0
    evidence["all_arms_failed"]=failure
    npz=sorted(out.glob("w1g_*.npz"))[0]
    jp=npz.with_suffix(".json"); dp=out/"done"/(npz.stem+".done")
    rawj,rawn=jp.read_bytes(),npz.read_bytes()
    meta=dict(ln.split("=",1) for ln in dp.read_text().splitlines() if "=" in ln)
    assert meta["json_sha256"]==hashlib.sha256(rawj).hexdigest()
    assert int(meta["npz_bytes"])==len(rawn)
    evidence["c7_revalidation"]={}
    for mode in ("intact","npz_byte_flip","npz_one_byte","json_changed","npz_absent"):
        if mode=="npz_byte_flip": npz.write_bytes(bytes([rawn[0]^1])+rawn[1:])
        if mode=="npz_one_byte": npz.write_bytes(b"X")
        if mode=="npz_absent": npz.rename(base/"detached.npz")
        if mode=="json_changed": jp.write_text(json.dumps({**json.loads(rawj),"phi_deformed_j_load":0.999}))
        obs={"npz_actual_bytes":npz.stat().st_size if npz.exists() else None,
             "npz_recorded_bytes":int(meta["npz_bytes"]),
             "json_sha_matches_done":meta["json_sha256"]==hashlib.sha256(jp.read_bytes()).hexdigest(),
             "npz_sha_matches_json":npz.exists() and hashlib.sha256(npz.read_bytes()).hexdigest()==json.loads(jp.read_bytes())["state_npz_sha256"]}
        if mode!="npz_absent":
            n=len(records()); rc,msg=run_batch(1)
            obs.update(resume_rc=rc,producer_calls=len(records())-n,stage_done="WAVE1G_STAGE_DONE" in msg)
        r,m=action(["bundle"]);obs["bundle_rc"]=r
        if r==0:
            with tarfile.open(run/"w1g_return_bundle.tgz") as tf:
                man=json.loads(tf.extractfile("bundle_manifest.json").read())
                obs.update(bundle_class=man["bundle_class"],verified_count=len(man["verified_arms"]))
        evidence["c7_revalidation"][mode]=obs
        npz.write_bytes(rawn); jp.write_bytes(rawj)
    conf=["start-stage2","--confirm-stage1-go","--confirm-first-author-go"]
    hold=out/"stage1_verdict.json"
    hold.write_text(json.dumps({"mechanical_verdict":"GO","transport_verdict":"SCIENTIFIC_HOLD","stage2_eligible":False}))
    n=submissions();explicit=action(conf+["--stage1-verdict",str(hold)])[0]
    assert explicit!=0 and submissions()==n
    omitted=action(conf)[0]
    evidence["stage2_scientific_hold"]={"explicit_rc":explicit,"verdict_argument_omitted_rc":omitted,"omitted_fake_submissions":submissions()-n}
    assert action(["start-stage2","--confirm-first-author-go"])[0]!=0
    from test_suyoung_3d_wave1g import _make_valid_arm_receipt as make, _make_valid_g0_evidence as ev
    seal=repo/"docs/data/suyoung_3d_wave1f_20261211"
    g0=tool.attach_g0_tau2_from_w1f_aggregate(seal/"tau2_geom16_all8.json",seal/"return_402802/out/w1f_m3_mu25_v0025_10c_s101.json")
    def compute(v):
        return tool.evaluate_w1g_refine_stage1(g0,make("w1g_m3_mu25_v0025_12c_s101",tau2_g16=5.27),
                       make("w1g_m3_mu25_v0025_10c_s202",tau2_g16=5.),make("w1g_m3_mu25_v0025_12c_s202",tau2_g16=v),g0_evidence=ev())
    g=compute(4.75); b=compute(4.5)
    assert g["stage2_eligible"] and b["transport_verdict"]=="SCIENTIFIC_HOLD"
    mut=copy.deepcopy(g); mut["seeds"]["s202"]["transport_verdict"]="SCIENTIFIC_HOLD"
    stitched=copy.deepcopy(g); stitched["seeds"]["s202"]=b["seeds"]["s202"]
    cases={"missing_file":None,"hold":b,"tech":{**g,"mechanical_verdict":"TECH_ERROR"},
           "physics":{**g,"physics_result":True},"reasons":{**g,"tech_reasons":["incomplete"]},
           "nested_hold_only":mut,"actual_s202_at_strict_tie_in_go":stitched,
           "g0_errors":{**g,"g0_evidence_errors":["missing"]},"other_stage":{**g,"stage":2},
           "other_gate":{**g,"gate":"EVAL_W1G_SHIFT_10C"},"go":g}
    evidence["c8_verdict_check"]={}
    for name,v in cases.items():
        pp=base/(name+".json")
        if v is not None: pp.write_text(json.dumps(v))
        n=submissions();r,m=action(conf+["--stage1-verdict",str(pp)])
        obs={"rc":r,"mock_submissions":submissions()-n}
        if v:
            ss=v["seeds"]["s202"]
            obs.update(aggregate=v["transport_verdict"],s202=ss["transport_verdict"],s202_rel=ss["rel_tau2_geom16"],
                       n_errors_g0=len(v["g0_evidence_errors"]),s202_reasons=ss["transport_reasons"])
        evidence["c8_verdict_check"][name]=obs
    assert r==0
    for n in (1,2):
        assert command(["bash","-n",str(run/f"w1g_stage{n}.sbatch")],env,base)[0]==0
    happy=base/"happy"
    before=len(records())
    for n in (1,2):
        rc,msg=run_batch(n,OUT_DIR=str(happy));assert rc==0 and "WAVE1G_STAGE_DONE" in msg
    actual=records()[before:]
    plans={}
    for row in actual:
        name=row[row.index("--name")+1]
        expected=tool.build_arm_cli_args(name,out_dir=happy,arch="cuda")
        plans[name]=list(map(numeric_spelling,row))==list(map(numeric_spelling,expected))
    assert len(plans)==6 and all(plans.values())
    evidence["nominal_producer_argv_matches"]=dict(sorted(plans.items()))
    staged_receipts=list((happy/"done").glob("*.done"))
    evidence["nominal_stub"]={"ru_maxrss_kb_present":all(any(l.startswith("ru_maxrss_kb=") and int(l.split("=")[1])>0 for l in p.read_text().splitlines()) for p in staged_receipts),
        "receipts":len(staged_receipts),"env_json_exists":(happy/"env_wave1g.json").exists()}
    r,m=action(["bundle"],OUT_DIR=str(happy)); assert r==0 and "BUNDLED_OK" in m
    with tarfile.open(run/"w1g_return_bundle.tgz") as tar:
        d={e.name:tar.extractfile(e).read() for e in tar.getmembers() if e.isfile()}
        hashes={name:dig for dig,name in (line.split("  ",1) for line in d["SHA256SUMS.txt"].decode().splitlines())}
        evidence["nominal_bundle"]={"neutral_owner":neutral_tree(tar),"self_excluded_checksum_match":set(hashes)==set(d)-{"SHA256SUMS.txt"} and all(hashlib.sha256(d[n]).hexdigest()==v for n,v in hashes.items())}
    privacy_token="".join(("i","b","b"))
    testfile=happy/"neutral.log";testfile.write_text(privacy_token+"-master");assert action(["bundle"],OUT_DIR=str(happy))[0]!=0;testfile.unlink()
    testfile=happy/(privacy_token+"-master.log");testfile.write_text("neutral");assert action(["bundle"],OUT_DIR=str(happy))[0]!=0;testfile.unlink()
    with tarfile.open(base/"metadata.tgz","w:gz") as tf:
        item=tarfile.TarInfo("neutral.txt"); item.uname=privacy_token+"-master";tf.addfile(item,io.BytesIO(b""))
    scan=tool.scan_archive_and_tree_hygiene(tgz_path=base/"metadata.tgz")
    assert not scan["ok"];evidence["hygiene_refusals"]={"log":True,"member_or_filename":True,"tar_uname":True}
    env_ram={k:str(v*(1<<30)) for k,v in (("W1G_OVERRIDE_HOST_AVAIL_BYTES",80),("W1G_OVERRIDE_CGROUP_AVAIL_BYTES",64),("W1G_OVERRIDE_SLURM_LIMIT_BYTES",64),("W1G_OVERRIDE_RSS_BYTES",2),("W1G_OVERRIDE_RLIMIT_AS_BYTES",50),("W1G_OVERRIDE_VMSIZE_BYTES",36))}
    assert action(["post-cpu-check","12c_layer2"],**env_ram)[0]==2
    paste=base/"paste";paste.mkdir()
    rc,msg=command(["bash",str(artifact/"w1g_block.txt")],{**env,"RUN_DIR":str(paste)},base)
    assert rc==0 and "CHECK_OK" in msg and (paste/"w1g_run.sh").read_bytes()==runner.read_bytes()
    rc,msg=command([sys.executable,str(scripts/"make_suyoung_3d_wave1g_block.py"),"--check"],env,base)
    assert rc==0 and "SYNC_OK" in msg
    evidence["t7_controls"]={"registered_fake_workflow":True,"paste_md5_equal":True,"bash_n_generated":2,"s1_36h_96G":"--time=36:00:00" in (run/"w1g_stage1.sbatch").read_text() and "--mem=96G" in (run/"w1g_stage1.sbatch").read_text(),"post_cpu_refusal_rc":2}
print(json.dumps(evidence,sort_keys=True,indent=2))
