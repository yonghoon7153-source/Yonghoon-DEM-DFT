"""POSIX-only runner audit. Only local mock queue, devices and producer are invoked."""
import json, os, subprocess, sys, tempfile
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
artifact = repo / "docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211"
runner = artifact / "w1g_run.sh"
def executable(path, body):
    path.write_text(body)
    path.chmod(0o755)

def command(args, env, cwd):
    proc=subprocess.run(args,cwd=cwd,env=env,text=True,capture_output=True,timeout=70)
    return proc.returncode, proc.stdout+proc.stderr

evidence = {}
with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp); fake=base/"fake_bin"; fake.mkdir()
    run=base/"run"; run.mkdir(); out=base/"out"
    # Static fixture programs; no process submitted to any scheduler.
    executable(fake/"sinfo", '#!/bin/sh\nprintf "%s\\n" "rtx3090|up|14-00:00:00|2|idle|0/80/0/80"\n')
    executable(fake/"squeue", '#!/bin/sh\ncase " $* " in *" -n "*) exit 0 ;; esac\nprintf "%s\\n" "${QUEUE_ROWS:-}"\n')
    executable(fake/"sbatch", '#!/bin/sh\nprintf "called\\n" >> "$SUBMIT_LOG"\nprintf "990001\\n"\n')
    executable(fake/"nvidia-smi", '''#!/bin/sh
free=22528
if [ "$FAKE_LOW" = always ] || { [ "$FAKE_LOW" = late ] && [ -f "$U10_SIGNAL" ]; }; then free=1024; fi
echo "0, GPU-a, 24576, $free"
echo "1, GPU-b, 24576, 22528"
echo "2, GPU-c, 24576, 22528"
''')
    fixture=base/"synthetic_producer.py"
    executable(fixture, '''import json, os, sys
from pathlib import Path
args=sys.argv[1:]
if args[0]=="U10_UNIT":
    Path(os.environ["U10_SIGNAL"]).touch()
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
         "GPU_LANES":"2","ASSIGNED_GPU_IDS":"1,2","CUDA_VISIBLE_DEVICES":"1,2","U10_SIGNAL":str(base/"u10"),"OPENBLAS_NUM_THREADS":"1"}
    def action(args, **changes):
        return command(["bash",str(runner),*args],{**env,**changes},base)
    def submissions():
        return len(submits.read_text().splitlines()) if submits.exists() else 0
    def run_batch(n, **changes):
        # PY_VENV wraps both child producer entry methods before this script runs.
        return command(["bash",str(run/f"w1g_stage{n}.sbatch")],{**env,**changes},base)
    def records():
        return [json.loads(i) for i in calls.read_text().splitlines()] if calls.exists() else []
    evidence["low_submit_check"]=action(["check"],FAKE_LOW="always")[0]
    assert evidence["low_submit_check"]!=0
    assert action(["start-stage1","--confirm-first-author-go"])[0]==0
    for mode in ("always","late","healthy"):
        path=base/mode
        before=len(records())
        rc,msg=run_batch(1,FAKE_LOW=mode,OUT_DIR=str(path))
        details=[]
        for vr in sorted(path.glob("vram_*.json")):
            obj=json.loads(vr.read_text())
            details.append({"where":"lane" if vr.name.startswith("vram_lane") else "arm","rc":obj["rc"],"cap":obj["producer_init_cap_gb"],"assigned_free":obj["assigned_free_mib"]})
        n=len(records())-before
        evidence[mode]={"rc":rc,"calls":n,"stage_done":"WAVE1G_STAGE_DONE" in msg,"preflights":details}
        assert n==(3 if mode=="healthy" else 0) and rc==(0 if mode=="healthy" else 1),evidence
        assert len(details)==(2 if mode=="always" else 5),evidence
    print(json.dumps(evidence,indent=2,sort_keys=True))
