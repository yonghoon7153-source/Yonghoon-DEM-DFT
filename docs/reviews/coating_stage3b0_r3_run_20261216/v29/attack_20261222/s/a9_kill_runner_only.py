"""The runner hangs in sbatch (slow controller); the operator ends the runner's own process from another terminal (kill <pid>).  sbatch
itself goes on and the job is accepted a moment later.  argv: kind, signal"""
import h29, os, signal, tempfile, sys, time
from pathlib import Path
from h29 import T, drv, ids, show, last
kind, sig = int(sys.argv[1]), getattr(signal, sys.argv[2])
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    label, suite, cmd = T._v29_kinds(drv)[kind]
    slurm, run, out, env = T._v29_folder(drv, Path(td), suite)
    mark = T._v29_mark(run, suite, drv)
    with T._v29_held(slurm, env, cmd, "before") as p:
        os.kill(p.pid, sig); rc = p.wait(timeout=60)
        print("===", label, "| runner ended by", sig.name, "rc", rc, "| lock:", (run / T._V29_LOCK).is_dir(), "| submitted at that moment:", slurm.submitted())
        if (run / T._V29_LOCK).is_dir(): show("release at once", T._rsh(env, "release"))
        (slurm.d / "release").touch()
        for _ in range(100):
            if slurm.submitted(): break
            time.sleep(0.05)
    print("sbatch went on: queue has", slurm.submitted(), "| lock:", (run / T._V29_LOCK).is_dir(), "| marker:", mark.exists())
    show("the same command", T._rsh(env, *cmd)); show("release", T._rsh(env, "release")); show("status", T._rsh(env, "status"))
    print("marker:", mark.read_text().strip() if mark.exists() else None, "| submitted:", slurm.submitted())
