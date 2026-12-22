"""A2: the disk fills while the arms compute (real tmpfs, stand-in arm).  greedy = another writer that keeps appending, so the
space given back by the reserve is taken at once.  What does the evaluator say about the arm afterwards (job state COMPLETED)?"""
from common import *
import signal
mnt = W / "mnt"
GREEDY = "import os,sys,time\nf=open(sys.argv[1],'ab',buffering=0)\nb=b'x'*4096\nwhile True:\n  try:\n    f.write(b)\n  except OSError:\n    pass\n"
def one(greedy, n_arms=3):
    subprocess.run(["mount", "-t", "tmpfs", "-o", "size=4096k", "tmpfs", str(mnt)], check=True)
    g = None
    try:
        out = mnt / "out"
        out.mkdir()
        flag = W / "out" / "a2_started"
        flag.unlink(missing_ok=True)
        def arm(sp, att):
            time.sleep(1.2)     # the disk is filled meanwhile
            return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
        fill = [None]
        import threading
        def filler():
            time.sleep(0.6)
            if greedy:
                fill[0] = subprocess.Popen([sys.executable, "-c", GREEDY, str(mnt / "other_dump")])
            else:
                subprocess.run(["bash", "-c", f"cat /dev/zero > {mnt}/other_dump 2>/dev/null"])
        th = threading.Thread(target=filler); th.start()
        log = open(out / "slurm_900001.out", "w")      # the job's own output file is in the same folder (runner: --output=$OUT/slurm_%j.out)
        arms = ",".join(AID[t] for t in ("R1", "R4", "R7")[:n_arms])
        with fake_arm(arm, quiet=False), contextlib.redirect_stdout(log), contextlib.redirect_stderr(io.StringIO()):
            try:
                rc = drv.main(["--run", "--out", str(out), "--workers", "3", "--arms", arms])
            except BaseException as e:  # noqa: BLE001
                rc = f"RAISED:{type(e).__name__}:{e}"
        log.close()
        th.join()
        if fill[0] is not None:
            fill[0].kill(); fill[0].wait()
        (mnt / "other_dump").unlink(missing_ok=True)
        res = {}
        for t in ("R1", "R4", "R7")[:n_arms]:
            at = out / AID[t] / "attempt_1"
            rr = json.loads((at / "run_record.json").read_text())
            st = state(out, t, {"900001": "COMPLETED"})
            res[t] = (rr["cause"], (at / "arm_receipt.json").is_file(), st["cls"], [w for w in st["why"] if "DIFFERS" not in w][:1], st["rerun"])
        return rc, res
    finally:
        if g: g.kill()
        subprocess.run(["umount", str(mnt)], check=True)
for greedy in (False, True, True, True, True):
    print(VNAME, "greedy writer" if greedy else "disk full, nobody else writing", one(greedy))
