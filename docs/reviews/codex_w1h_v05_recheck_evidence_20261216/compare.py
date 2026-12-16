"""Compare two pinned versions using only disposable official synthetic test cases."""
import sys, tempfile, json
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,"scripts")
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t

def run(root):
    av,pins,_=t._cli_full_setup(h,root)
    f=Path(av[av.index("--h1-receipt")+1])
    orig=f.read_bytes()
    def eval_token(rec,tok):
        f.write_bytes(json.dumps(rec).replace('"TOKEN"',tok).encode())
        with patch.object(h,"WAVE1H_REUSE_12C",pins),patch.object(g,"probe_live_ram_budget",return_value=t.RAM), \
             redirect_stdout(StringIO()),redirect_stderr(StringIO()):
            rc=h.main(av)
        v=json.loads((root/"eval.json").read_bytes())
        print(tok,rc,v["mechanical_verdict"],v["transport_verdict"],v["tech_reasons"])
    print(h.WAVE1H_TOOL_VERSION)
    for tok in ("1000000000000000100","1000000000000000100.0","1000000000000000128","1000000000000000128.0"):
        eval_token(dict(json.loads(orig),w_ext_load="TOKEN"),tok)
    for z in ("0.554564","0.554565","0.5545650000000001","0.554566"):
        rec=json.loads(orig)
        last=[r for r in rec["trace"] if r.get("phase")=="load_target"][-1]
        last["z_lid_um"]=10.5911
        floor,lx=rec["z_floor_box"],rec["box_um"][0]
        exact=abs((D(z)-D(str(floor)))*D(str(lx))-D("10.5911"))
        delta=abs((float(z)-floor)*lx-10.5911)
        assert D(z)==D(repr(float(z)))
        print("height",floor,lx,"delta",exact,delta,"within",exact<=D("0.0002"),delta<=0.0002)
        rec["z_at_target_box"]="TOKEN"
        eval_token(rec,z)
with tempfile.TemporaryDirectory() as root:
    run(Path(root))
