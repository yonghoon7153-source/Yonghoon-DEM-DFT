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
    executable(fixture, '''import json, os, sys, base64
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
text=json.dumps(rec)
if "BAD_FIELD" in os.environ:
    text=base64.b64decode(os.environ["BAD_FIELD"]).decode()
Path(get("--out")).write_text(text)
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
    import base64
    assert run_batch(1)[0]==0
    assert action(["bundle"])[0]==0
    tar=run/"w1g_return_bundle.tgz"
    def file_set():
        with tarfile.open(tar) as tf:
            m={p.name:tf.extractfile(p).read() for p in tf.getmembers()}
            sums={n:h for h,n in (row.split("  ",1) for row in m["SHA256SUMS.txt"].decode().splitlines())}
            assert set(sums)==set(m)-{"SHA256SUMS.txt"}
            assert all(hashlib.sha256(m[n]).hexdigest()==sums[n] for n in sums)
            return set(m)
    baseline=file_set()
    jp=next(out.glob("w1g_*_12c_s101.json"))
    dp=out/"done"/(jp.stem+".done")
    clean=jp.read_bytes()
    for group in ("partial","failed","notrun","other"):
        child=out/group/"stale"
        child.mkdir(parents=True,exist_ok=True)
        (child/jp.name).write_bytes(clean)
        (child/dp.name).write_bytes(dp.read_bytes())
    assert action(["bundle"])[0]==0 and file_set()==baseline
    evidence["nested"]={"unverified_injected":8,"strict_tar_and_sums_added":0}
    rec=json.loads(clean)
    malformed={
        "dup_true_false":'{"physics_result":true,'+clean.decode()[1:],
        "nf":'{"extra":NaN,'+clean.decode()[1:],
        "overflow":'{"extra":1e400,'+clean.decode()[1:],
        "missing":json.dumps({k:v for k,v in rec.items() if k!="physics_result"}),
    }
    for mode,text in malformed.items():
        raw=text.encode()
        jp.write_bytes(raw)
        dp.write_text(dp.read_text().replace(hashlib.sha256(clean).hexdigest(),hashlib.sha256(raw).hexdigest()))
        assert hashlib.sha256(raw).hexdigest() in dp.read_text()
        br,_=action(["bundle"])
        assert br==2 and not tar.exists()
        n=len(records())
        rr,_=run_batch(1,BAD_FIELD=base64.b64encode(raw).decode())
        attempts=len(records())-n
        assert rr==1 and attempts==1 and not dp.is_file() and jp.read_bytes()==raw
        n=len(records())
        assert run_batch(1)[0]==0 and len(records())-n==1 and jp.read_bytes()==clean
        assert action(["bundle"])[0]==0 and baseline==file_set()
        evidence[mode]=dict(resealed_bundle_rc=br,verify_done_retry_calls=attempts,verify_outputs_rc=rr,clean_restored=True)
print(json.dumps(evidence,indent=2,sort_keys=True))
