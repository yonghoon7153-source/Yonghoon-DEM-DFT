"""A8: every pair of storage failures (i-th and j-th primitive operation of the writer fail: open / write / fsync / replace /
unlink), for ENOSPC and EIO, plus 'every operation from the i-th on fails' and windows.  Honest interruptions must never leave a
hash fault, and a landed receipt must be judged."""
from common import *
import errno, builtins, itertools
real_open, real_sync, real_replace, real_unlink = builtins.open, os.fsync, os.replace, Path.unlink
class Ctl:
    n = 0; fail = lambda self, k: False; err = errno.ENOSPC; on = False; log = []
    def hit(self, what):
        if not self.on: return False
        self.n += 1
        self.log.append(what)
        return self.fail(self.n)
C = Ctl()
class F:
    def __init__(s, fh): s.fh = fh
    def write(s, d):
        if C.hit("write"):
            s.fh.write(d[: len(d) // 2]); s.fh.flush(); raise OSError(C.err, "synthetic")
        return s.fh.write(d)
    def __enter__(s): return s
    def __exit__(s, *a): s.fh.close()
    def __getattr__(s, k): return getattr(s.fh, k)
def o(p, mode="r", *a, **k):
    if "w" in mode:
        if C.hit("open"): raise OSError(C.err, "synthetic")
        return F(real_open(p, mode, *a, **k))
    return real_open(p, mode, *a, **k)
def sy(fd):
    if C.hit("fsync"): raise OSError(C.err, "synthetic")
    real_sync(fd)
def rp(a, b, *x, **y):
    if C.hit("replace"): raise OSError(C.err, "synthetic")
    return real_replace(a, b, *x, **y)
def rp_late(a, b, *x, **y):          # the rename is done on the server, the answer is an error
    r = real_replace(a, b, *x, **y)
    if C.hit("replace"): raise OSError(C.err, "synthetic late")
    return r
bad, tally, memo = [], {}, {}
REC = {t: T.make_receipt(drv, t, vals=VALS[t]) for t in ("R4",)}
def once(fail, err, late=False):
    C.n, C.fail, C.err, C.log, C.on = 0, fail, err, [], True
    with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
        out = Path(td) / "out"
        with fake_arm(lambda sp, att: REC[sp["tag"]]), mock.patch.object(drv, "open", o, create=True), mock.patch.object(os, "fsync", sy), \
                mock.patch.object(os, "replace", rp_late if late else rp):
            try:
                r = drv._run_one_worker((SPEC["R4"], str(out), 1, None))
            except BaseException as e:  # noqa: BLE001
                r = ("RAISED", type(e).__name__)
        C.on = False
        arm = out / AID["R4"]
        key = tuple(sorted((p.relative_to(out).as_posix(), p.read_bytes()) for p in out.rglob("*") if p.is_file() and not p.name.startswith("."))) if out.is_dir() else ()
        key = (key, (arm / "attempt_1").is_dir())
        if key not in memo:
            rr = arm / "attempt_1" / "run_record.json"
            memo[key] = ((arm / "attempt_1" / "arm_receipt.json").is_file(), json.loads(rr.read_text())["cause"] if rr.is_file() else None,
                         state(out, "R4", {"900001": "COMPLETED"}) if (arm / "attempt_1").is_dir() else {"cls": "no attempt", "why": []})
        rec, cause, st = memo[key]
        return r, rec, cause, st, C.n
_, rec, cause, st, N = once(lambda k: False, errno.ENOSPC)
print(VNAME, "operations of a clean attempt:", N, C.log)
cases = []
for err in (errno.ENOSPC, errno.EIO):
    for late in (False, True):
        for i in range(1, N + 1):
            cases.append((f"{errno.errorcode[err]} late={late} only {i}", (lambda k, i=i: k == i), err, late))
            cases.append((f"{errno.errorcode[err]} late={late} from {i} on", (lambda k, i=i: k >= i), err, late))
            for j in range(i + 1, N + 6):
                cases.append((f"{errno.errorcode[err]} late={late} {i} and {j}", (lambda k, i=i, j=j: k in (i, j)), err, late))
            for w in (3, 5, 8):
                cases.append((f"{errno.errorcode[err]} late={late} {i}..{i+w-1}", (lambda k, i=i, w=w: i <= k < i + w), err, late))
for label, fail, err, late in cases:
    r, rec, cause, st, n = once(fail, err, late)
    k = (rec, cause, st["cls"], tuple(x for x in st["why"] if "DIFFERS" not in x)[:1])
    tally.setdefault(k, []).append(label)
    if any("RECORD_" in w and w.startswith("RECORD_") for w in st["why"]) or (rec and st["cls"] != "OK") or r[0] == "RAISED":
        bad.append((label, r, k))
print("cases", len(cases))
for k, v in sorted(tally.items(), key=str):
    print("  receipt", k[0], "| cause", k[1], "|", k[2], k[3], "|", len(v), "e.g.", v[0])
print("bad:", len(bad))
for b in bad[:12]:
    print("   ", b)

print("single failures (the operation really fails):")
for i in range(1, N + 1):
    r, rec, cause, st, n = once(lambda k, i=i: k == i, errno.ENOSPC, False)
    print("   op", i, C.log[i-1], "| receipt", rec, "| cause", cause, "|", st["cls"], [w for w in st["why"] if "DIFFERS" not in w][:1], "| rerun", st.get("rerun"))
