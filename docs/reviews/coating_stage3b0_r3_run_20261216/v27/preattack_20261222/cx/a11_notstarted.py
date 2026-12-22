"""A11: ONE failed storage operation (EIO / ENOSPC / ESTALE) while the start is recorded - 'nothing computed' - first run and rerun."""
from common import *
import errno, builtins
def limit_r9(sp, att):
    v = VALS[sp["tag"]]
    if sp["tag"] == "R9" and att == 1:
        return T.make_receipt(drv, "R9", vals=v, core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
    return T.make_receipt(drv, sp["tag"], vals=v, attempt=att)
def failing_replace(k, no):
    n, real = [0], os.replace
    def rep(a, b, *x, **y):
        n[0] += 1
        if n[0] == k: raise OSError(no, os.strerror(no))
        return real(a, b, *x, **y)
    return rep
for label, k in (("the reserve", 1), ("the hash note of the start record", 2), ("the start record", 3)):
    with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
        out = Path(td) / "out"
        with fake_arm(limit_r9):
            drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", "all"])
        before = state(out, "R9")
        log = io.StringIO()
        with fake_arm(limit_r9, job="900002", quiet=False), mock.patch.object(os, "replace", failing_replace(k, errno.EIO)), contextlib.redirect_stdout(log):
            rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--attempt", "2", "--arms", AID["R9"]])
        said = [ln for ln in log.getvalue().splitlines() if ln.startswith("[NOT_STARTED]")]
        after = state(out, "R9")
        with fake_arm(limit_r9, job="900003"):
            again2 = cli("--run", "--out", str(out), "--workers", "1", "--attempt", "2", "--arms", AID["R9"])
            again3 = cli("--run", "--out", str(out), "--workers", "1", "--attempt", "3", "--arms", AID["R9"])
        print(f"{VNAME} failed: {label}\n    before: {before['cls']} rerun {before['rerun']} | rc {rc} {said}\n    left: {sorted(p.name for p in (out / AID['R9']).iterdir() if 'attempt_2' in p.name)}"
              f"\n    after: {after['cls']} {after['next']} {after['why'][:2]} rerun {after['rerun']} ({after['rerun_reason']})\n    the storage is fine again: --attempt 2 rc {again2[0]}, --attempt 3 rc {again3[0]} -> {verdict(out)[0]}")
