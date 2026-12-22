"""The attempt's folder is made, but the call that made it reports an error (a network file system whose reply was lost:
EIO / ETIMEDOUT on a soft mount, EEXIST when the request was sent again)."""
import h29, os, sys, tempfile, errno, io, contextlib
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids
import pathlib
def odd(code):
    real = pathlib.Path.mkdir
    def mk(self, *a, **kw):
        r = real(self, *a, **kw)
        if self.name.startswith("attempt_"):
            raise (FileExistsError if code == errno.EEXIST else OSError)(code, os.strerror(code), str(self))
        return r
    return mock.patch.object(pathlib.Path, "mkdir", mk)
limit = T._v2_att(drv, "R9", 1, vals=T.s202_values(), env=drv.env_record(), cause="TIME_LIMIT",
                  core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
print("tool", drv.__file__.split("attack29/")[1])
for att, first in ((1, {}), (2, {"R9": [limit]})):
    for code in (errno.EIO, errno.ETIMEDOUT, errno.EEXIST):
        with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
            out = Path(td) / "out"
            done = T._v28_done(drv, [t for t in T.TAGS if t not in ("R9", "R4")], vals=T.s202_values())
            T._v2_write(drv, out, {**done, **first})
            log = io.StringIO()
            with T._v27_arm(drv), contextlib.redirect_stdout(log), odd(code):
                res = drv._run_one_worker((drv.spec_by_tag()["R9"], str(out), att, None))[1]
            left = sorted(p.name for p in (out / ids["R9"]).iterdir())
            inp = drv.load_out(out)
            ra = drv.rerun_allowed(inp, ids["R9"], accounting={T._V28_LAUNCH: "COMPLETED"})
            other = drv.rerun_allowed(inp, ids["R4"], accounting={T._V28_LAUNCH: "COMPLETED"})
            print(f"attempt {att} {errno.errorcode[code]:9s}: {res} | said: {log.getvalue().strip().splitlines()[-1][:140]!r}")
            print(f"      left in the arm folder: {left} | R9 may run: {ra['allowed']} {ra.get('next_attempt')} {ra.get('reason')} | the never-started R4 may run: {other['allowed']} {other.get('reason')}")
