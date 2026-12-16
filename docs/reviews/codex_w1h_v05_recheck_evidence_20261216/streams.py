"""Fresh private temporary directory per output-path probe. No real inputs or jobs."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0,"scripts")
import test_suyoung_3d_wave1h as t

cmd=[sys.executable,"-B",str(Path("scripts/suyoung_3d_wave1h.py").resolve())]
verify=["VERIFY_REUSE","--arm",t.G1,"--receipt","missing","--t16","missing"]
run=["RUN_TAU2_16","--arm",t.H1,"--npz","missing"]
for task in (verify,run):
    for path in (".","","..","/","marker/.","marker/","marker/.."):
        with tempfile.TemporaryDirectory() as td:
            marker=Path(td)/"marker"
            original=b"synthetic"
            marker.write_bytes(original)
            ret=subprocess.run(cmd+task+["--out",path],cwd=td,capture_output=True,check=False)
            obj=json.loads(ret.stdout)
            new=sorted(x.name for x in Path(td).iterdir() if x!=marker)
            print("path",task[0],repr(path),"rc",ret.returncode,obj["status"],obj.get("reason_codes"),
                  "stderr_bytes",len(ret.stderr),"marker_same",marker.read_bytes()==original,"extra",new)
            if path in (".","","..","/","marker/.."):
                assert obj["status"]=="OUTPUT_WRITE_FAILED" and ret.returncode==2 and not ret.stderr
                assert marker.read_bytes()==original and not new

def broken(args,buffered,merge=False):
    env=dict(os.environ)
    env.pop("PYTHONUNBUFFERED",None)
    if not buffered:
        env["PYTHONUNBUFFERED"]="1"
    with tempfile.TemporaryDirectory() as td:
        rr,ww=os.pipe()
        os.close(rr)
        try:
            ret=subprocess.run(cmd+args,env=env,cwd=td,stdout=ww,stderr=ww if merge else subprocess.PIPE)
        finally:
            os.close(ww)
    err=ret.stderr or b""
    print("pipe",args,"buffered",buffered,"merged",merge,"rc",ret.returncode,
          "fixed",b"OUTPUT_WRITE_FAILED" in err,"ignored",b"Exception ignored" in err,
          "trace",b"Traceback" in err,"path",os.fsencode(cmd[2]) in err)
    if args==["--check-w1h"]:
        assert ret.returncode==2 and (merge or json.loads(err)["status"]=="OUTPUT_WRITE_FAILED")
for buf in (True,False):
    for args in (["--check-w1h"],[],["--help"],["EVAL_W1H","-h"]):
        broken(args,buf)
    broken(["--check-w1h"],buf,True)
