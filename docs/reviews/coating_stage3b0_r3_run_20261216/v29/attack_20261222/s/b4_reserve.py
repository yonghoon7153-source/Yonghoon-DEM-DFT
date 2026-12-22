"""Reserve files: one that cannot be removed after a start that failed, and reserves left by killed workers - do they count as anything?"""
import h29, os, tempfile, errno, io, contextlib, signal, time
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids
aid = ids["R9"]; spec = drv.spec_by_tag()["R9"]
limit = T._v2_att(drv, "R9", 1, vals=T.s202_values(), env=drv.env_record(), cause="TIME_LIMIT", core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    out = Path(td) / "out"; T._v2_write(drv, out, {"R9": [limit]})
    real_un, real_mk = Path.unlink, Path.mkdir
    def un(self, *a, **k):
        if ".reserve." in self.name: raise OSError(errno.EIO, "synthetic")
        return real_un(self, *a, **k)
    def mk(self, *a, **k):
        if self.name == "attempt_2": raise OSError(errno.ENOSPC, "synthetic")
        return real_mk(self, *a, **k)
    log = io.StringIO()
    with T._v27_arm(drv), contextlib.redirect_stdout(log), mock.patch.object(Path, "unlink", un), mock.patch.object(Path, "mkdir", mk):
        res = drv._run_one_worker((spec, str(out), 2, None))[1]
    print("said:", log.getvalue().strip().splitlines()[-1])
    ra = drv.rerun_allowed(drv.load_out(out), aid); print("the arm may run now:", ra["allowed"], ra.get("next_attempt"))
# a worker killed at each point of its start: what stays, what it counts as, and the next run
for point in ("reserve", "mkdir", "note", "record", "arm"):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        out = Path(td) / "out"; T._v2_write(drv, out, {"R9": [limit]})
        real_rep, real_mk = os.replace, Path.mkdir
        def rep(a, b, *x, **y):
            r = real_rep(a, b, *x, **y); n = Path(str(b)).name
            if (point == "reserve" and ".reserve." in n) or (point == "note" and n.endswith(".record_hashes.json")) or (point == "record" and n == drv.RUN_RECORD_NAME): os.kill(os.getpid(), signal.SIGKILL)
            return r
        def mk2(self, *a, **k):
            r = real_mk(self, *a, **k)
            if point == "mkdir" and self.name == "attempt_2": os.kill(os.getpid(), signal.SIGKILL)
            return r
        def child():
            with T._v27_arm(drv, (lambda sp, att: os.kill(os.getpid(), signal.SIGKILL)) if point == "arm" else None, job="700001"), mock.patch.object(os, "replace", rep), mock.patch.object(Path, "mkdir", mk2):
                drv._run_one_worker((spec, str(out), 2, None))
            return 0
        rc = T._v27_child(child)
        left = sorted(p.name[:26] for p in (out / aid).iterdir() if not p.name.startswith("attempt_1"))
        inp = drv.load_out(out); fin = drv.resolve_suite(inp, accounting={"700001": "TIMEOUT"})["per_arm"][aid]
        ra = drv.rerun_allowed(inp, aid, accounting={"700001": "TIMEOUT"})
        rc2, line = drv.make_bundle(dest=Path(td) / "p.tgz", partial=True, out_dir=out, run_dir=Path(td), extra_paths=[], deny_tokens=[])
        print(f"killed after {point:7s}: exit {rc} | left {left} | attempts {[a['attempt'] for a in inp[aid]]} {fin['class']} {fin.get('next_action')} | next {ra['allowed']} {ra.get('next_attempt')} | partial bundle rc {rc2}")
