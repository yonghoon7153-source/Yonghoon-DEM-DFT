"""Synthetic CLI only. Never open a production state file."""
from contextlib import redirect_stdout, redirect_stderr
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch
import io, json, os, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0,"scripts")
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t

def log(name,**items):
    print(json.dumps(dict(case=name,**items),sort_keys=True,allow_nan=False))

def rule():
    # Independent shortest unique float64 spellings via NumPy's Dragon4.
    vals=set()
    for n in (0,1,2**10,2**52,2**53,2**54,2**60,10**18+100,10**18+128,10**23,10**100,10**307):
        vals.update(n+k for k in range(-140,141))
    vals |= {-n for n in vals}
    passed=below=0
    for n in sorted(vals):
        short=D(np.format_float_scientific(np.float64(n),unique=True,trim="-"))
        want=None if D(n)==short else "raw_number_not_float64"
        verdicts=[h.raw_number_code_w1h(v) for v in (n,D(f"{n}.0"),D(f"{n}e0"))]
        assert verdicts==[want]*3, (n,short,verdicts)
        passed+=int(want is None)
        if abs(n)<2**53:
            assert want is None
            below+=1
    log("shortest",distinct=len(vals),tokens=3*len(vals),accepted_values=passed,below53=below,disagreements=0)
    for tok in ("-0","0","0e-400","-0.0","0.000000e500","-1e-400"):
        print(tok,h.raw_number_code_w1h(D(tok)))

def cli(root):
    av,pins,_=t._cli_full_setup(h,root)
    src=Path(av[av.index("--h1-receipt")+1])
    saved=src.read_bytes()
    def invoke(argv):
        with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
            rc=h.main(argv)
        assert not err.getvalue() and "CANARY" not in out.getvalue()
        return rc,json.loads(out.getvalue())
    with patch.object(h,"WAVE1H_REUSE_12C",pins), patch.object(g,"probe_live_ram_budget",return_value=t.RAM):
        for tok in ("0","-0.0","0e-400","-1e-400",'["-1e-400"]','{"text":"-1e-400"}','"-1e-400"',
                    "1e-7","0.009999","0.010000","0.01000001"):
            r=json.loads(saved)
            r["ke_am_over_wext_target"]="TOKEN"
            r["CANARY_extra"]="CANARY"
            src.write_text(json.dumps(r).replace('"TOKEN"',tok))
            rc,console=invoke(av)
            raw=(root/"eval.json").read_bytes()
            assert b"CANARY" not in raw
            v=json.loads(raw)
            assert rc==console["rc"] and "mechanical_verdict" not in console
            log("json",token=tok,rc=rc,both=v["both_go"],m=v["mechanical_verdict"],t=v["transport_verdict"],tech=v["tech_reasons"])
            assert v["both_go"]==(tok in ("0","-0.0","0e-400","0.009999"))
        src.write_bytes(saved)
        assert invoke(av)[0]==0
        a=av.copy()
        a[a.index("--h1-receipt")+1]+="/."
        assert invoke(a)[0]==0
        log("input-dot",normalized=(Path(str(src)+"/.")==src),rc=0)
        for cmd in [av,["VERIFY_REUSE","--arm",t.G1,"--receipt","missing","--t16","missing","--out","-"],
                    ["RUN_TAU2_16","--arm",t.H1,"--npz","missing","--out","-"]]:
            marker=root/"marker"
            marker.write_bytes(b"unchanged")
            before={p.name:p.read_bytes() for p in root.iterdir() if p.is_file()}
            for suffix in ("/","//","/.","/./.","/..","/../","/x/..","//.//"):
                a=cmd.copy()
                a[a.index("--out")+1]=str(marker)+suffix
                rc,c=invoke(a)
                assert rc==2 and c["reason_codes"]==["output_write_failed:output_path_without_name"]
                assert {p.name:p.read_bytes() for p in root.iterdir() if p.is_file()}==before
            log("no-name",cmd=cmd[0],refused=8,changed_files=0)

def pipes():
    tool=[sys.executable,"-B","scripts/suyoung_3d_wave1h.py"]
    for args in (["--bad"],["EVAL_W1H","--bad"],["VERIFY_REUSE"]):
        for buffered in (True,False):
            env=dict(os.environ)
            env.pop("PYTHONUNBUFFERED",None)
            if not buffered:
                env["PYTHONUNBUFFERED"]="1"
            ctl=subprocess.run(tool+args,capture_output=True,env=env)
            assert ctl.returncode==2 and not ctl.stdout and b"usage:" in ctl.stderr
            rd,wr=os.pipe()
            os.close(rd)
            try:
                ret=subprocess.run(tool+args,stdout=subprocess.PIPE,stderr=wr,env=env)
            finally:
                os.close(wr)
            obj=json.loads(ret.stdout)
            log("broken-stderr",args=args,buffered=buffered,control=ctl.returncode,rc=ret.returncode,
                step=obj["step"],status=obj["status"],record=obj.get("rc"),reason=obj["reason_codes"])
            assert obj["status"]=="OUTPUT_WRITE_FAILED" and obj["step"]=="CLI"

if __name__=="__main__":
    rule()
    with tempfile.TemporaryDirectory() as folder:
        cli(Path(folder))
    pipes()
