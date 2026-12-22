"""CA29-02 to its end: the launch was accepted after its command had ended (kill <pid> / kill -9 <pid> and an early release); then the job starts."""
import h29, os, signal, tempfile, time
from pathlib import Path
from h29 import T, drv, ids, show, last
for sig in (signal.SIGTERM, signal.SIGKILL):
    for then in ("it runs", "it is cancelled while it waits"):
        with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
            slurm, run, out, env = T._v29_folder(drv, Path(td), None)
            with T._v29_held(slurm, env, T._V28_START, "before") as p:
                os.kill(p.pid, sig); p.wait(timeout=60)
                if sig == signal.SIGKILL: print("   release at once:", last(T._rsh(env, "release"))[:120])
            T._v291_until(lambda: slurm.submitted())
            print(f"== the runner ended by {sig.name}, sbatch went on: queue has {slurm.submitted()}, {then}")
            p = T._rsh(env, *T._V28_START); print("   start while it waits -> rc", p.returncode, "|", [l.strip() for l in p.stdout.splitlines() if "FAIL" in l][0][:190])
            print("   status:", last(T._rsh(env, "status"))[:90])
            if then == "it runs":
                slurm.queued("700001", "RUNNING"); rc, _ = T._v28_job(drv, slurm, "700001")
                print("   the job starts and ends: rc", rc, "| jobid.txt:", (run / "jobid.txt").read_text().strip() if (run / "jobid.txt").exists() else None)
                slurm.over("700001", "COMPLETED")
                print("   status:", last(T._rsh(env, "status"))[:120])
                p = T._rsh(env, "bundle"); print("   bundle -> rc", p.returncode, last(p)[:80])
            else:
                slurm.over("700001", "CANCELLED")
            p = T._rsh(env, *T._V28_START); print("   start -> rc", p.returncode, "|", [l for l in p.stdout.splitlines() if l.startswith(("STOP", "SUBMITTED"))][-1][:120], "| submitted", slurm.submitted())
