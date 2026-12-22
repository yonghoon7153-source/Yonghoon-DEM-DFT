"""The lock folder cannot be made because the file system has no room for one more name (tmpfs with a limited number of inodes; run with
unshare -m), and: the results folder on a read-only file system, status."""
import h29, os, signal, tempfile, sys, subprocess, shutil
from pathlib import Path
from h29 import T, drv, ids, show, last
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    root = Path(td)
    label, suite, cmd = T._v29_kinds(drv)[0]
    slurm, run, out, env = T._v29_folder(drv, root, suite)
    out.mkdir()
    keep = root / "keep"; shutil.copytree(run, keep)
    subprocess.run(["mount", "-t", "tmpfs", "-o", "size=8m,nr_inodes=64", "tmpfs", str(run)], check=True)
    try:
        for p in keep.iterdir(): (shutil.copytree if p.is_dir() else shutil.copy2)(p, run / p.name)
        n = 0
        while True:
            try: (run / "out" / f"slurm_{n}.out").touch(); n += 1
            except OSError as exc: print("no room for another name after", n, "files:", exc.strerror); break
        p = T._rsh(env, *cmd); show("start", p)
        p = T._rsh(env, "release"); show("release", p)
        p = T._rsh(env, *cmd); print("start again -> rc", p.returncode, "|", last(p)[:200])
        print("submitted", slurm.submitted(), "lock", (run / T._V29_LOCK).exists())
    finally:
        subprocess.run(["umount", str(run)], check=False)
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    root = Path(td)
    slurm, run, out, env = T._v28_folder(drv, root, T._v28_cut(drv, ["R1"]))
    slurm.over(T._V28_LAUNCH, "TIMEOUT"); T._rsh(env, "status")
    keep = root / "keep"; shutil.copytree(out, keep)
    subprocess.run(["mount", "-t", "tmpfs", "-o", "size=8m", "tmpfs", str(out)], check=True)
    try:
        for p in keep.iterdir(): (shutil.copytree if p.is_dir() else shutil.copy2)(p, out / p.name)
        subprocess.run(["mount", "-o", "remount,ro", str(out)], check=True)
        slurm.queued(T._V28_LAUNCH, "RUNNING")
        p = T._rsh(env, "status"); show("status, results folder read-only, the launch runs again", p)
        print("the folder's current answer:", drv.load_accounting(out), "| --rerun-check:", T._v27_cli(drv, "--rerun-check", "--out", str(out), "--arm", ids["R1"]))
        p = T._rsh(env, "rerun", "--arm", ids["R1"], *T._V28_GO); print("rerun -> rc", p.returncode, "|", [l for l in p.stdout.splitlines() if l.startswith("STOP")], "submitted", slurm.submitted())
    finally:
        subprocess.run(["umount", str(out)], check=False)
