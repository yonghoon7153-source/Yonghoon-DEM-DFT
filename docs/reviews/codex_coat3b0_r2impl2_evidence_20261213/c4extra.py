"""Additional C4 controls. Run python -B c4extra.py SOURCE > c4extra.json. Synthetic only."""
import sys
from pathlib import Path
from unittest.mock import patch
import json, warnings, math, contextlib, io
import numpy as np

sys.path.insert(0, str(Path(sys.argv[1]).resolve()/'scripts'))
import coating_mpm_stage3b_r2 as r

def check_types():
    a = dict(g=300, xy=[[.5,.4],[151/300,.4]], jn=[1.,1.], node_ids=[150*301+120,151*301+120])
    lat = r.compute_lc_jn_corrected_lattice
    expect = lat(**a)
    assert expect["n_dir"] == 2
    for dt in (np.int16, np.int64, np.uint64, np.float64):
        assert lat(**{**a, "jn": np.asarray(a["jn"], dtype=dt)}) == expect
    bad = {
        "g_bool": {"g": np.bool_(True)},
        "g_int": {"g": np.int32(300)},
        "mixed_bool": {"jn": [np.bool_(True), 1.0]},
        "J_numeric_text": {"jn": [1, '1.0']},
        "xy_scalar_text": {"xy": [[.5,.4], [151/300, '0.4']]},
        "xy_row_text": {"xy": [np.asarray(['0.5', '0.4']), [151/300,.4]]},
        "real_object": {"jn": np.array([1., 1.], dtype=object)},
        "complex_zero_imaginary": {"jn": np.array([1.+0j, 1.])},
        "complex_inf_imaginary": {"xy": np.asarray([[complex(.5,math.inf),.4],[151/300,.4]])},
        "node_id_string": {"node_ids": list(map(str, a["node_ids"]))},
        "node_id_bool": {"node_ids": [a["node_ids"][0], np.bool_(False)]},
        "node_id_integral_float": {"node_ids": np.asarray(a["node_ids"],dtype=float)},
        "node_id_too_large": {"node_ids": [a["node_ids"][0], 2**64]},
    }
    out={}
    for name, kw in bad.items():
        with warnings.catch_warnings(record=True) as obs:
            warnings.simplefilter('always')
            try:
                lat(**{**a,**kw})
            except Exception as exc:
                status = type(exc).__name__
            else:
                status = "accepted"
            out[name] = [status,len(obs)]
    return out

def check_gc():
    # Each integer triple is exactly representable down to the least positive subnormal.
    ret = []
    for x in [(84,95,100),(95,96,100),(98,99,100),(100,100,100),(90,97,100),(90,94,100),
              (18157,19000,20000),(18158,19000,20000),(18156,19000,20000)]:
        ref=r.cm.evaluate_gc_ladder_posthoc(*x)
        count=0
        for p in range(-1074,1024-max(x).bit_length()+1):
            triple=[math.ldexp(v,p) for v in x]
            got=r._eval_gc1_scale_invariant(*triple)
            expected=r.s3b._sanitize_json(ref)
            assert got["x"]==triple and got["d1"]==triple[1]-triple[0] and got["d2"]==triple[2]-triple[1]
            for name,val in expected.items():
                if name not in ('d1','d2','x'):
                    assert val==got[name],(name,x,p)
            count+=1
        ret.append(dict(input=x,exact_comparisons=count,verdict=got["pass"],R=got["R"]))
    for x in [(.095,.096,.1),(9.5e-33,9.6e-33,1e-32)]:
        result=r._eval_gc1_scale_invariant(*x)
        assert not result["pass"] and not result['sat_ok'] and not result['ord_ok']
        ret.append(dict(input=x,verdict=False,R=result["R"]))
    return ret

def check_clock():
    threshold=36*3600000/105319
    rows=[]
    for case,reported,measured in [
        ('within',threshold-.001,threshold-.001),
        ('over',threshold+.001,threshold+.001),
        ('prior',100.,1500.),
        ('straddling_tolerance',threshold-.0005,threshold+.0005),
        ('nonfinite_derived',100.,1e308)]:
        raw=[dict(status='COMPLETE',steps_done=n,ms_per_step=m,elapsed_s=n*m/1000,I_pinch=j)
             for m,n,j in [(100.,30,0.),(100.,30,0.),(100.,180,.1),(reported,30,.1)]]
        raw[-1]['elapsed_s']=measured*(30/1000)
        assert math.isfinite(raw[-1]['elapsed_s'])
        out=io.StringIO()
        with patch.object(r.cm,'load_engine',return_value=None), \
                patch.object(r,'run_stage3b_r2_cluster_arm',side_effect=raw),contextlib.redirect_stdout(out):
            rc=r.main(['--dry-bench'])
        snap=json.loads(out.getvalue())
        rows.append(dict(case=case,reported_ms=reported,measured_s=raw[-1]['elapsed_s'],
                         rc=rc,verdict=snap['status'],fits=snap['fits_36h_budget'],
                         errors=snap['probe_errors'],over_from_measured=measured>=threshold))
    return rows

print(json.dumps(dict(types=check_types(),gc=check_gc(),clock=check_clock()), allow_nan=False,indent=2))
