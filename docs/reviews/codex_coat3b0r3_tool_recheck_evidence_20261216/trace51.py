"""Trace only the official tiny test's input up to the worker pool, then stop before any work."""
from pathlib import Path
from unittest.mock import patch
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from scripts import test_coating_mpm_stage3b0_r3 as t
d=t._drv()
before=[]
class StopTrace(Exception):
    pass
class StopPool:
    def __init__(self,**kw):
        self.options=kw
    def __enter__(self):
        return self
    def __exit__(self,*args):
        return False
    def map(self,fn,tasks):
        assert fn is d._run_one_worker
        for sp,*_ in tasks:
            before.append((sp["tag"], sp["seed"],sp["planned_steps"],tuple(p[1] for p in sp["phases"])))
        raise StopTrace
case=t.TestR3RunPath("test_51_run_path_plumbing_with_tiny_phases")
with patch.object(d.concurrent.futures,"ProcessPoolExecutor",StopPool):
    try:
        case.debug()
    except StopTrace:
        pass
assert len(before)==9
for entry in sorted(before):
    print(*entry)
print("test_51 per-call scheduled steps by seed",dict(sorted(Counter(s for _,s,n,_ in before for k in range(n)).items())))
print("intercepted before workers; this trace runs no simulation")
