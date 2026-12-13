"""Narrow control. Execute beside r3.py using a disposable current directory, argv[1] the input tree."""
import contextlib,io,json,math,tempfile
from pathlib import Path
from unittest.mock import patch
with contextlib.redirect_stdout(io.StringIO()):
    import r3 as t
r=t.r
s=t.specs[t.base]
ph=r.build_stage3b_r2_phases(s['dt_eff'])
hf=ph[-1]
assert hf[0]=='HOLD_FREE'
n=min(hf[1],math.ceil(r.s3b.TAIL_WINDOW_TIME/hf[2]))
assert n==t.good[t.base]['tail_window_steps']==695
rows=[]
with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()), \
     patch.object(r,'run_stage3b_r2_cluster_arm',side_effect=AssertionError) as solver:
    folder=Path(td)
    for aid,x in t.good.items():
        t.put(folder/aid/'arm_receipt.json',x)
    for field in ['control','tail_window_steps','min_am_jn_node_raw','I_pinch','P_dwell','P_bar_W_double','per_disk_tail_am_jn_max']:
        v=t.good[t.base].copy()
        if field=='tail_window_steps':
            v[field]=1
        elif field!='control':
            del v[field]
        hit=t.cached(folder,v)
        cli=t.publish(folder)
        saved=r._load_json_strict(folder/'stage3b0_r2_summary.json')
        fresh=r.evaluate_stage3b0_r2_suite({**t.good,t.base:v})
        assert fresh['verdict']==saved['verdict']
        check=r.verify_stage3b0_r2_summary_consistency(saved,fresh)
        rows.append(dict(input=field,cache_skip=hit,cli_rc=cli[0],verdict=cli[1],gates=saved['gates'],verified_summary=check['pass']))
    assert solver.call_count==0
print(json.dumps(dict(arm=t.base,hf_steps=hf[1],dt_hf=hf[2],window=r.s3b.TAIL_WINDOW_TIME,required_steps=n,solver_runs=0,results=rows),indent=2))