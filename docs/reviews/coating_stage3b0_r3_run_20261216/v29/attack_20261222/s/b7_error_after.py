"""test_149's sweep with one change: the k-th storage operation of the start is DONE and then reports an error (the change's test raises before it)."""
import h29, os, sys, tempfile, errno, shutil
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids
aid = ids["R9"]
limit = T._v2_att(drv, "R9", 1, vals=T.s202_values(), env=drv.env_record(), cause="TIME_LIMIT", core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
def failing(k, exc, names):
    n = [0]; ro, rs, rr, rm = open, os.fsync, os.replace, Path.mkdir
    def hit(what):
        n[0] += 1
        if n[0] == k: names.append(what); raise exc
    def op(p, mode="r", *a, **kw):
        fh = ro(p, mode, *a, **kw)
        if "w" in mode:
            try: hit("open for writing")
            except BaseException: fh.close(); raise
        return fh
    def sync(fd): rs(fd); hit("fsync")
    def rep(a, b, *x, **y): rr(a, b, *x, **y); hit("rename to " + (".reserve" if ".reserve" in Path(str(b)).name else Path(str(b)).name))
    def mk(self, *a, **kw): rm(self, *a, **kw); hit("mkdir " + self.name[:10])
    return [mock.patch.object(drv, "open", op, create=True), mock.patch.object(os, "fsync", sync), mock.patch.object(os, "replace", rep), mock.patch.object(Path, "mkdir", mk)]
print("tool", drv.__file__.split("attack29/")[1])
for att, first in ((1, {}), (2, {"R9": [limit]})):
    for k in range(1, 40):
        with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
            out = Path(td) / "out"; T._v2_write(drv, out, first); before = T._v28_snap(out / aid); names = []
            res, log = T.TestR3V28Start._work(drv, out, "R9", att, failing(k, OSError(errno.EIO, "synthetic"), names))
            if res != "NOT_STARTED": print(f"  attempt {att}: k={k} -> {res} ({names})"); break
            now = T._v28_snap(out / aid)
            if now != before:
                ra = drv.rerun_allowed(drv.load_out(out), aid)
                print(f"  attempt {att}: k={k} {names}: NOT_STARTED, left {sorted(set(now) - set(before))}, the arm may run again: {ra['allowed']} | the log names it: {'could not be removed' in log}")
