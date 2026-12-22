"""The file system of the run folder is full at the moment the job number is written down (a real, small tmpfs in a mount
namespace of this script; run it with: unshare -m).  argv: kind (0 launch, 1 one arm)  when-release (queued | over)"""
import h29, os, signal, json, tempfile, sys, subprocess, shutil
from pathlib import Path
from h29 import T, drv, ids, show, last
kind, when = int(sys.argv[1]), sys.argv[2]
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    root = Path(td)
    label, suite, cmd = T._v29_kinds(drv)[kind]
    print("===", label, "| release is given while the job is", when)
    slurm, run, out, env = T._v29_folder(drv, root, suite)
    keep = root / "keep"; shutil.copytree(run, keep)
    subprocess.run(["mount", "-t", "tmpfs", "-o", "size=8m", "tmpfs", str(run)], check=True)
    try:
        for p in keep.iterdir():
            (shutil.copytree if p.is_dir() else shutil.copy2)(p, run / p.name)
        mark = T._v29_mark(run, suite, drv)
        real = (slurm.fake.bin / "sbatch").read_text()
        # another user of the file system fills it while sbatch is at work
        T._mkexe(slurm.fake.bin / "sbatch", real.split("\n", 1)[1] + f'\ndd if=/dev/zero of="{run}/other_users_data" bs=4096 2>/dev/null\nexit 0\n')
        p = T._rsh(env, *cmd); show("the command (disk fills up during sbatch)", p)
        (slurm.fake.bin / "sbatch").write_text(real)
        print("marker:", mark.exists(), "bytes", mark.stat().st_size if mark.exists() else None, "| lock:", (run / T._V29_LOCK).is_dir(), "| submitted:", slurm.submitted())
        (run / "other_users_data").unlink()
        if when == "cancelled":
            slurm.over("700001", "CANCELLED")
        if when == "over":
            slurm.queued("700001", "RUNNING")
            if kind == 0:
                rc, said = T._v28_job(drv, slurm, "700001"); print("job 700001 ran: rc", rc, "verdict", T._v28_verdict(drv, out))
                slurm.over("700001", "COMPLETED")
            else:
                slurm.over("700001", "CANCELLED")     # cancelled while it waited: nothing recorded, may be made again
        show("release (space is there again)", T._rsh(env, "release"))
        print("marker:", mark.exists(), "bytes", mark.stat().st_size if mark.exists() else None, "| lock:", (run / T._V29_LOCK).is_dir())
        show("the same command again", T._rsh(env, *cmd))
        show("status", T._rsh(env, "status"))
        show("release", T._rsh(env, "release"))
        p = T._rsh(env, *cmd); print("the same command, third time -> rc", p.returncode, "|", last(p)[:250])
        if kind == 0:
            show("bundle", T._rsh(env, "bundle")); show("summary", T._rsh(env, "summary"))
            show("rerun R1", T._rsh(env, "rerun", "--arm", ids["R1"], *T._V28_GO))
        print("submitted:", slurm.submitted())
    finally:
        subprocess.run(["umount", str(run)], check=False)
