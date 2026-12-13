"""POSIX-only runner audit. Only local mock queue, devices and producer are invoked."""
import shutil
import hashlib

import json
import os
import subprocess
import sys
import tarfile
import tempfile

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
rec={"synthetic":True,"name":get("--name"),"physics_result":False,"state_npz_sha256":hashlib.sha256(npz.read_bytes()).hexdigest()}
mode=os.environ.get("DECLARATION","ok")
if mode=="missing": del rec["state_npz_sha256"]
if mode=="null": rec["state_npz_sha256"]=None
if mode=="wrong": rec["state_npz_sha256"]="0"*64
Path(get("--out")).write_text(json.dumps(rec))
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
    for binary in ("sinfo","squeue","sbatch","nvidia-smi"):
        assert Path(shutil.which(binary,path=env["PATH"])) == fake/binary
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
    assert action(["start-stage1","--confirm-first-author-go"])[0]==0
    evidence["d3_producer_digest"]={}
    for mode in ("missing","null","wrong"):
        alt=base/("decl_"+mode)
        adr={"DECLARATION":mode,"OUT_DIR":str(alt)}
        r1,msg=run_batch(1,**adr)
        done=len(list((alt/"done").glob("*.done")))
        br,_=action(["bundle"],**adr)
        n=len(records())
        r2,m=run_batch(1,**adr)
        evidence["d3_producer_digest"][mode]={"initial_batch_rc":r1,"done":done,"strict_bundle_rc":br,
            "resume_rc":r2,"resume_calls":len(records())-n}
    conf=["start-stage2","--confirm-stage1-go","--confirm-first-author-go"]
    from test_suyoung_3d_wave1g import _make_valid_arm_receipt as make, _make_valid_g0_evidence as ev
    seal=repo/"docs/data/suyoung_3d_wave1f_20261211"
    g0=tool.attach_g0_tau2_from_w1f_aggregate(seal/"tau2_geom16_all8.json",seal/"return_402802/out/w1f_m3_mu25_v0025_10c_s101.json")
    def compute(v):
        return tool.evaluate_w1g_refine_stage1(g0,make("w1g_m3_mu25_v0025_12c_s101",tau2_g16=5.27),
                       make("w1g_m3_mu25_v0025_10c_s202",tau2_g16=5.),make("w1g_m3_mu25_v0025_12c_s202",tau2_g16=v),g0_evidence=ev())
    g=compute(4.75); b=compute(4.5)
    assert g["stage2_eligible"] and b["transport_verdict"]=="SCIENTIFIC_HOLD"
    vp=base/"go.json"; vp.write_text(json.dumps(g))
    assert action(conf+["--stage1-verdict",str(vp)])[0]==0 and submissions()==2
    def bundle(path,partial=False):
        tgz=run/("w1g_partial_bundle.tgz" if partial else "w1g_return_bundle.tgz")
        rc,log=action(["bundle-partial" if partial else "bundle"],OUT_DIR=str(path))
        result={"rc":rc,"bundled_ok":"BUNDLED_OK" in log,"incomplete_refusal":"BUNDLE_REFUSED_INCOMPLETE" in log,
                "present":[n for n,p in (("tar",tgz),("manifest",path/"bundle_manifest.json"),("sha",path/"SHA256SUMS.txt")) if p.exists()]}
        if tgz.is_file():
            with tarfile.open(tgz) as tf:
                files={f.name:tf.extractfile(f).read() for f in tf.getmembers() if f.isfile()}
                man=json.loads(files["bundle_manifest.json"])
                hashes={n:v for v,n in (row.split("  ",1) for row in files["SHA256SUMS.txt"].decode().splitlines())}
                receipts={n:json.loads(b) for n,b in files.items() if Path(n).name.startswith('w1g_') and n.endswith('.json')}
                assert all(hashlib.sha256(files[n]).hexdigest()==v for n,v in hashes.items())
                assert neutral_tree(tf) and set(hashes)==set(files)-{"SHA256SUMS.txt"}
                assert (path/"SHA256SUMS.txt").read_bytes()==files["SHA256SUMS.txt"]
                assert (path/"bundle_manifest.json").read_bytes()==files["bundle_manifest.json"]
                assert len(files)==len(tf.getmembers()) and len(hashes)==len(files["SHA256SUMS.txt"].decode().splitlines())
                assert all(files[n]==(path/n).read_bytes() for n in hashes)
                quarantined=[n for n in files if n.startswith("partial/")]
                listed=[n for n in hashes if n.startswith("partial/")]
                assert sorted(quarantined)==sorted(listed)
                result.update(partial_in_tar=len(quarantined), partial_in_sums=len(listed),
                    n_json_receipts=len(receipts),neutral_ownership=True,all_member_hashes_ok=True,
                    all_top_level_verified=set(n for n in receipts if "/" not in n)==set(k+".json" for k in man['verified_arms']),
                    verified=len(man["verified_arms"]),stages=man["complete_stages"],kind=man["bundle_class"],
                    verified_json_count=sum(n[:-5] in man['verified_arms'] for n in receipts),
                    extra_receipts=[n.split("/")[0]+"/.../"+Path(n).name for n in receipts if "/" in n],
                    tainted_paths=[n.split("/")[0]+"/.../"+Path(n).name for n,d in receipts.items() if d.get("phi_deformed_j_load")==0.999])
        return result
    happy=base/'happy'; two=base/'only_stage2'
    for n in (1,2):
        r,log=run_batch(n,OUT_DIR=str(happy))
        assert r==0 and 'WAVE1G_STAGE_DONE' in log
        evidence[f"positive_{n*3}"]=bundle(happy)
    assert run_batch(2,OUT_DIR=str(two))[0]==0
    evidence['only_stage2']=bundle(two)
    evidence['six_damage']={}
    for role in ("12c_s101","10c_s303"):
        npz=next(happy.glob("w1g_*_"+role+".npz"))
        jp=npz.with_suffix(".json"); dp=happy/"done"/(npz.stem+".done"); lp=happy/"arm_logs"/(npz.stem+".log")
        owned=[p for p in happy.rglob("*") if p.is_file() and npz.stem in p.name]
        assert set([npz,jp,dp,lp])<=set(owned)
        raw={p:p.read_bytes() for p in owned}
        for mode in ("json_changed","npz_byte_flip","npz_absent","all_deleted","missing_digest","null_digest","wrong_digest"):
            prior=bundle(happy)
            assert prior["rc"]==0 and prior["verified"]==6 and len(prior["present"])==3
            if mode=="npz_byte_flip": npz.write_bytes(bytes([raw[npz][0]^1])+raw[npz][1:])
            if mode=="npz_absent": npz.unlink()
            if mode=="json_changed": jp.write_text(json.dumps({**json.loads(raw[jp]),"phi_deformed_j_load":0.999}))
            if mode=="all_deleted":
                for p in owned: p.unlink()
            if mode.endswith("digest"):
                o=json.loads(raw[jp])
                if mode=='missing_digest':del o['state_npz_sha256']
                else:o["state_npz_sha256"]=None if mode=='null_digest' else "0"*64
                jp.write_text(json.dumps(o))
                dp.write_text(dp.read_text().replace(hashlib.sha256(raw[jp]).hexdigest(),hashlib.sha256(jp.read_bytes()).hexdigest()))
            evidence['six_damage'][role+'_'+mode]=bundle(happy)
            if mode=="all_deleted":evidence["partial"]=bundle(happy,True)
            for p,b in raw.items():p.write_bytes(b)
    for name in ["w1g_unregistered.json","done/unregistered.done"]:
        assert bundle(happy)["verified"]==6
        q=happy/name; q.write_text("{}")
        evidence[name]=bundle(happy)
        q.unlink()
    npz=next(happy.glob("w1g_*_12c_s101.npz"))
    jp=npz.with_suffix(".json")
    dp=happy/"done"/(npz.stem+".done")
    raw=jp.read_bytes()
    jp.write_text(json.dumps({**json.loads(raw),"phi_deformed_j_load":0.999}))
    damaged_bytes=jp.read_bytes()
    evidence['single_change']={"before_resume":bundle(happy)}
    n=len(records()); r,log=run_batch(1,OUT_DIR=str(happy))
    evidence['single_change'].update(resume_rc=r,producer_calls=len(records())-n,after_resume=bundle(happy),restored=jp.read_bytes()==raw)
    change=evidence["single_change"]
    assert change["before_resume"]["rc"]==2 and not change["before_resume"]["present"]
    assert r==0 and change["producer_calls"]==1 and change["restored"]
    quarantined=list((happy/"partial").rglob(jp.name))
    assert len(quarantined)==1 and quarantined[0].read_bytes()==damaged_bytes
    change["disk_quarantine_byte_match"]=True
    after=change["after_resume"]
    assert after["rc"]==0 and after["bundled_ok"] and after["kind"]=="verified_complete"
    assert after["partial_in_tar"]==after["partial_in_sums"]==0
    assert after["verified"]==after["verified_json_count"]==after["n_json_receipts"]==6
    assert after["extra_receipts"]==after["tainted_paths"]==[]
    assert after["all_top_level_verified"]
    retired=quarantined[0].relative_to(happy).as_posix()
    strict_archive=run/"w1g_return_bundle.tgz"
    with tarfile.open(strict_archive) as tf:
        assert not any(tf.extractfile(m).read()==damaged_bytes for m in tf.getmembers() if m.isfile())
    change["strict_tainted_byte_match_count"]=0
    change["partial_after_resume"]=partial=bundle(happy,True)
    assert partial["rc"]==0 and partial["kind"]=="partial_incomplete"
    assert partial["partial_in_tar"]==partial["partial_in_sums"]>0
    assert len(partial["extra_receipts"])==len(partial["tainted_paths"])==1
    with tarfile.open(run/"w1g_partial_bundle.tgz") as tf:
        assert tf.extractfile(retired).read()==damaged_bytes
        sums={name:h for h,name in (s.split("  ",1) for s in tf.extractfile("SHA256SUMS.txt").read().decode().splitlines())}
        assert sums[retired]==hashlib.sha256(damaged_bytes).hexdigest()
    change["partial_tainted_receipt_byte_match"]=True
    change["strict_after_partial"]=again=bundle(happy)
    assert again==after
    evidence["resealed_digest_resume"]={}
    for mode in ("missing","null","wrong"):
        o=json.loads(raw)
        if mode=="missing":del o["state_npz_sha256"]
        else:o["state_npz_sha256"]=None if mode=="null" else "0"*64
        jp.write_text(json.dumps(o))
        dp.write_text(dp.read_text().replace(hashlib.sha256(raw).hexdigest(),hashlib.sha256(jp.read_bytes()).hexdigest()))
        n=len(records()); r,log=run_batch(1,OUT_DIR=str(happy))
        evidence["resealed_digest_resume"][mode]={"resume_rc":r,"producer_calls":len(records())-n,"restored":jp.read_bytes()==raw}
for key in ("positive_3","positive_6","only_stage2"):
    control=evidence[key]
    assert control["rc"]==0 and control["verified_json_count"]==control["verified"]==(6 if key=="positive_6" else 3)
    assert control["kind"]=="verified_complete" and control["all_top_level_verified"]
for group in ("d3_producer_digest","resealed_digest_resume"):
    assert set(evidence[group])=={"missing","null","wrong"}
for obs in evidence["d3_producer_digest"].values():
    assert (obs["initial_batch_rc"],obs["done"],obs["strict_bundle_rc"],obs["resume_calls"],obs["resume_rc"])==(1,0,2,3,1)
for obs in evidence["resealed_digest_resume"].values():
    assert obs==dict(producer_calls=1,resume_rc=0,restored=True)
assert len(evidence["six_damage"])==14
for obs in [*evidence["six_damage"].values(),evidence["w1g_unregistered.json"],evidence["done/unregistered.done"]]:
    assert obs["rc"]==2 and obs["incomplete_refusal"] and obs["present"]==[]
print(json.dumps(evidence,indent=2,sort_keys=True))
