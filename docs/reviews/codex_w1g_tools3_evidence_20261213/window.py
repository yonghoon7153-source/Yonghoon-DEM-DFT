"""Malformed exposure windows only. Metadata probes, no production paths."""
from pathlib import Path
from unittest.mock import patch
import numpy as np
import io,contextlib,json,tempfile,sys
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'scripts'))
import suyoung_3d_wave1g as m
def safe_load(b):
    def bad(v):raise ValueError(v)
    return json.loads(b,parse_constant=bad)
def write_meta(f,n,kw):
    a=dict(lx_um=1.,ly_um=1.,z_floor_box=.05,z_after_load=.55,nx=n,ny=n)
    a.update(kw)
    np.savez(f,**{k:[v] for k,v in a.items()})
results={}
with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    a,b,out=(root/(name+ext) for name,ext in [('p','.npz'),('q','.npz'),('res','.json')])
    for mode in ["require_match","intersect"]:
        for side in [10,12]:
            for i,(key,value) in enumerate([("z_after_load",float("nan")),("z_floor_box",float("inf")),("lx_um",0.),("ly_um",-1.),("z_after_load",.05),("z_after_load",.04)]):
                for n,f in [(10,a),(12,b)]: write_meta(f,n,{key:value} if n==side else {})
                out.write_text('{"rc":0,"stale":true}',encoding='utf8')
                with patch.object(m,"run_tau2_geom16_from_npz_w1g",side_effect=RuntimeError("unexpected projection")) as proj, patch.object(m,"probe_live_ram_budget",return_value={"host_mem_avail_bytes":64<<30}),contextlib.redirect_stdout(io.StringIO()) as capture:
                    rc=m.main(["RUN_CPU_DECOMP","--npz-10c",str(a),"--npz-12c",str(b),"--out",str(out),"--seed-label","synthetic","--common-window-mode",mode])
                rec=safe_load(out.read_bytes())
                assert rc==rec["rc"]==2 and rec==safe_load(capture.getvalue()) and "stale" not in rec
                assert rec["status"]=="REFUSED_WINDOW_MISMATCH" and not proj.call_count
                assert rec["common_window_box"] is None
                if i<2:assert rec["windows_box"][int(side==12)][int(i==0)] is None
                results[f"{side}_{mode}_{i}_{key}"]={"input":str(value),"rc":rc,"status":rec["status"],"calls":proj.call_count,"replaced":True}
print(json.dumps(results,indent=2,sort_keys=True))
