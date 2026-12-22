"""A5: real process pool, one worker dies by SIGKILL (as an out-of-memory kill) while (i) the others compute, (ii) one other writes
its endings slowly.  Runs in its own PID namespace; signals only to this script's own grandchildren.  Does the driver end, what is
on disk?"""
from common import *
import signal, multiprocessing
MODE = sys.argv[1]
root = Path(sys.argv[2]); out = root / "out"
def children(pid):
    r = subprocess.run(["ps", "-o", "pid=", "--ppid", str(pid)], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]
def driver():
    def arm(sp, att):
        (root / f"pid_{sp['tag']}").write_text(str(os.getpid()))
        if MODE == "ending" and sp["tag"] == "R1":
            time.sleep(1.0)                                    # returns first
        elif sp["tag"] == "R9":
            time.sleep(60)
        else:
            for _ in range(600):
                time.sleep(0.05)
        return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
    real_sync = os.fsync
    def slow_sync(fd):
        if MODE == "ending" and (root / "pid_R1").is_file() and (root / "pid_R1").read_text() == str(os.getpid()) and time.time() - T0 > 0.9:
            time.sleep(1.5)                                    # a slow storage while R1 writes its endings
        real_sync(fd)
    T0 = time.time()
    with fake_arm(arm, quiet=False), mock.patch.object(os, "fsync", slow_sync):
        sys.argv = ["x"]
        rc = drv.main(["--run", "--out", str(out), "--workers", "4", "--arms", ",".join(AID[t] for t in ("R1", "R4", "R7", "R9"))])
    return rc
pid = os.fork()
if pid == 0:
    code = 1
    try:
        sys.stdout = open(root / "driver.log", "w"); sys.stderr = open(root / "driver.err", "w")
        code = driver()
    except BaseException as e:  # noqa: BLE001
        print("DRIVER RAISED", type(e).__name__, e, flush=True)
        code = 1
    finally:
        sys.stdout.flush(); sys.stderr.flush()
        os._exit(code if isinstance(code, int) else 1)
t0 = time.time()
while not (root / "pid_R9").is_file():
    time.sleep(0.02)
time.sleep(2.2 if MODE == "ending" else 1.0)
victim = int((root / "pid_R9").read_text())
assert victim > 1 and victim != os.getpid() and victim != pid and victim in children(pid)
os.kill(victim, signal.SIGKILL)
while True:
    p, st = os.waitpid(pid, os.WNOHANG)
    if p:
        break
    if time.time() - t0 > 90:
        print("HANG: driver still alive after 90 s; children", children(pid))
        os.kill(pid, signal.SIGKILL); os.waitpid(pid, 0); st = None
        break
    time.sleep(0.1)
print(VNAME, MODE, "driver exit", None if st is None else os.waitstatus_to_exitcode(st), f"after {time.time()-t0:.1f} s")
print("   log:", (root / "driver.log").read_text().strip().splitlines()[-3:])
for t in ("R1", "R4", "R7", "R9"):
    at = out / AID[t] / "attempt_1"
    rr = json.loads((at / "run_record.json").read_text()) if (at / "run_record.json").is_file() else {}
    print("   ", t, rr.get("cause"), (at / "arm_receipt.json").is_file(), {a: state(out, t, {"900001": a})["cls"] for a in ("OUT_OF_MEMORY", "FAILED")})
print("    summary:", (out / "r3_summary.json").is_file())
