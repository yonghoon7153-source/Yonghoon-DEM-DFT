"""The command's output goes into a pipe (| tee log); Ctrl-C / a closed connection ends tee as well, and the EXIT trap writes into a
closed pipe.  argv: kind, signal name"""
import h29, os, signal, tempfile, sys, subprocess, time, shlex
from pathlib import Path
from h29 import T, drv, ids, show, last
kind, sig = int(sys.argv[1]), getattr(signal, sys.argv[2])
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    root = Path(td)
    label, suite, cmd = T._v29_kinds(drv)[kind]
    slurm, run, out, env = T._v29_folder(drv, root, suite)
    (slurm.d / "mode").write_text("hold\n")
    line = "bash " + " ".join(shlex.quote(c) for c in (str(T.RUNNER), *cmd)) + f" | tee {root}/log.txt"
    p = subprocess.Popen(["bash", "-c", line], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(1200):
        if (slurm.d / "reached").exists(): break
        time.sleep(0.05)
    (slurm.d / "mode").unlink()
    os.killpg(p.pid, sig)
    p.wait(timeout=60)
    for _ in range(100):      # the runner itself may outlive the wrapper
        r = subprocess.run(["pgrep", "-g", str(p.pid)], capture_output=True, text=True).stdout.split()
        if not r: break
        time.sleep(0.05)
    (slurm.d / "release").touch()
    mark = T._v29_mark(run, suite, drv)
    print("===", label, sig.name, "| submitted:", slurm.submitted(), "| marker:", mark.read_text().strip() if mark.exists() else None, "| lock left:", (run / T._V29_LOCK).is_dir(),
          "| left:", sorted(f.name for f in run.iterdir() if f.name.startswith(".s3r3_sub")))
    print("    log:", (root / "log.txt").read_text().strip().splitlines()[-1][:200])
    p = T._rsh(env, *cmd); print("    same command -> rc", p.returncode, "|", last(p)[:260])
    p = T._rsh(env, "release"); print("    release -> rc", p.returncode, "|", last(p)[:200])
    print("    marks:", {f.name: f.read_text().strip() for f in run.iterdir() if ".jobid" in f.name or f.name.startswith("jobid")})
