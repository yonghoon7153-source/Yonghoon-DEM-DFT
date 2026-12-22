"""How long the pieces take here."""
import sys, os; sys.path.insert(0, os.environ["A29"] + "/s")
import time; t=time.time()
import h29, tempfile
from pathlib import Path
from h29 import T, drv, ids, last
print("load", round(time.time()-t,2), drv.__file__)
def tm(label, f):
    t=time.time(); r=f(); print(label, round(time.time()-t,2)); return r
with tempfile.TemporaryDirectory(dir=os.environ["C291"]) as td:
    slurm, run, out, env = T._v29_folder(drv, Path(td), None)
    p = tm("start", lambda: T._rsh(env, *T._V28_START)); print(p.returncode, last(p))
    print(slurm.script("700001"))
    print("marker", repr((run/"jobid.txt").read_text()), sorted(x.name for x in run.iterdir()))
    slurm.queued("700001","RUNNING")
    r = tm("job", lambda: T._v28_job(drv, slurm, "700001")); print(r[0], r[1][-200:])
    slurm.over("700001","COMPLETED")
    p = tm("status", lambda: T._rsh(env, "status")); print(p.returncode, last(p))
    p = tm("bundle", lambda: T._rsh(env, "bundle")); print(p.returncode, last(p))
    p = tm("partial", lambda: T._rsh(env, "bundle-partial")); print(p.returncode, last(p))
    p = tm("summary", lambda: T._rsh(env, "summary")); print(p.returncode, last(p))
    p = tm("release", lambda: T._rsh(env, "release")); print(p.returncode, last(p))
