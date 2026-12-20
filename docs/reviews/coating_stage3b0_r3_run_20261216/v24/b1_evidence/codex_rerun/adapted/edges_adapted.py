"""Synthetic receipts and controls only. Run at the pinned tree root with the test environment."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json, copy, math, tempfile
from pathlib import Path
d=t._drv()
t.setUpModule()
def show(label,**kw):
    print(label,json.dumps(kw,sort_keys=True,ensure_ascii=False))

import inspect
import linemap  # scratch adaptation: the v2.3 line is found by content (identical text) in this copy
def altered(fn,line,a,b):
    src,first=inspect.getsourcelines(fn)
    line=linemap.mapped(d.__file__,line)
    assert a in src[line-first]
    src[line-first]=src[line-first].replace(a,b,1)
    scope=vars(d).copy()
    exec("".join(src),scope)
    return scope[fn.__name__]
fn="compute_pinched_subset_and_lambdas"
args=(d.R2_FILE_REL,347,fn,"invalid per-disk input at disk 3","POST_LOOP",
      [{"fn":fn,"raised":"ValueError","nonfinite":[dict(field="ke_per_disk",index=4)]}],[])
show("adjacent_disk",actual=d.postloop_derived(*args),mutant=altered(d.postloop_derived,1407,'== d','in (d,d+1)')(*args))
st=d.prelaunch_rule(*(t._probe_rec(c,d.C0_PROBE_MS[c]) for c in (36,48)),workers=9,slurm_mem_gb=32.,steps=200)
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"probe.json"
    for line,k,v,mem,a,b in [(4188,"probe_seed",202.,32.,"is not int","not in (float,int)"),
                            (4208,"probe_seed",202,-32.,"float(slurm_mem_gb)","abs(float(slurm_mem_gb))")]:
        p.write_text(json.dumps(dict(st,**{k:v})))
        show(str(line),actual=d.read_probe(p,for_launch=True,slurm_mem_gb=mem),mutant=altered(d.read_probe,line,a,b)(p,for_launch=True,slurm_mem_gb=mem))
kw=dict(extra_records=t.chain_step("j_bn","PINCH",1,1),core_mut=t.null_blade_sums)
z=t._v2_att(d,"R7",1,**kw)
def attempt(fn):
    real=d.record_receipt_problems
    try:
        d.record_receipt_problems=fn
        return d.classify_attempt(z["receipt"],z["run_record"],d.spec_by_tag()["R7"])["class"]
    finally:d.record_receipt_problems=real
show("pinch1",actual=attempt(d.record_receipt_problems),mutant=attempt(altered(d.record_receipt_problems,2306,'phase == "PINCH"','phase == "PINCH" and ps > 1')))
t.tearDownModule()
