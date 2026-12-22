"""A11b: the empty attempt folder of a rerun that never started: what the server says and what the returned copy (partial bundle) says."""
from common import *
import errno
def limit_r9(sp, att):
    v = VALS[sp["tag"]]
    if sp["tag"] == "R9" and att == 1:
        return T.make_receipt(drv, "R9", vals=v, core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
    return T.make_receipt(drv, sp["tag"], vals=v, attempt=att)
with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
    out = Path(td) / "out"
    with fake_arm(limit_r9):
        drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", "all"])
    n, real = [0], os.replace
    def rep(a, b, *x, **y):
        n[0] += 1
        if n[0] == 2: raise OSError(errno.ENOSPC, "No space left on device")
        return real(a, b, *x, **y)
    with fake_arm(limit_r9, job="900002"), mock.patch.object(os, "replace", rep):
        drv.main(["--run", "--out", str(out), "--workers", "1", "--attempt", "2", "--arms", AID["R9"]])
    print(VNAME, "on the server       :", {k: v for k, v in state(out, "R9").items() if k in ("cls", "next", "rerun")})
    rc, line = drv.make_bundle(out_dir=out, run_dir=Path(td), dest=Path(td) / "p.tgz", partial=True, extra_paths=[], deny_tokens=[])
    with tarfile.open(Path(td) / "p.tgz") as tf: tf.extractall(Path(td) / "back", filter="data")
    print(VNAME, "in the returned copy:", {k: v for k, v in state(Path(td) / "back", "R9").items() if k in ("cls", "next", "rerun")}, "|", line.split(" sha256")[0])
