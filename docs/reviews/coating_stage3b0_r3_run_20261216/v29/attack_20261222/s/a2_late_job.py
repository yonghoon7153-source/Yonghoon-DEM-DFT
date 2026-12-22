"""sbatch gives up ('Socket timed out'), the queue is asked at once and has no such job yet, the controller makes the job a few
seconds later.  Same thing: the lock folder is removed by hand while the job waits (the change's own test does this for one arm)."""
import h29, os, signal, json, tempfile, sys, subprocess
from pathlib import Path
from h29 import T, drv, ids, show, last
how, kind = sys.argv[1], int(sys.argv[2])
def late(slurm):
    """mode late: the client ends with an error; the controller registers the job 1 s after the queue was asked."""
    d = slurm.d
    T._mkexe(slurm.fake.bin / "sbatch", f'for a in "$@"; do last="$a"; done\nn=$(cat "{d}/next"); echo $((n + 1)) > "{d}/next"\ncp "$last" "{d}/pending_script"\n'
      f'( for i in $(seq 1 600); do if [ -f "{d}/asked" ]; then break; fi; sleep 0.05; done; sleep 1; cp "{d}/pending_script" "{d}/script_$n"; echo PENDING > "{d}/queue_$n" ) >/dev/null 2>&1 &\n'
      'echo "sbatch: error: Batch job submission failed: Socket timed out on send/recv operation" >&2; exit 1\n')
    sq = (slurm.fake.bin / "squeue").read_text()
    (slurm.fake.bin / "squeue").write_text(sq.replace('    exit 0 ;;\nesac', f'    [ -f "{d}/pending_script" ] && touch "{d}/asked"\n    exit 0 ;;\nesac'))
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    label, suite, cmd = T._v29_kinds(drv)[kind]
    print("===", label, "|", how)
    slurm, run, out, env = T._v29_folder(drv, Path(td), suite)
    real_sbatch = (slurm.fake.bin / "sbatch").read_text()
    if how == "late":
        late(slurm)
        p = T._rsh(env, *cmd); show("the command", p)
        import time; time.sleep(2.5)
        T._mkexe(slurm.fake.bin / "sbatch", real_sbatch.split("\n", 1)[1])
    else:
        with T._v29_held(slurm, env, cmd) as p:
            os.killpg(p.pid, signal.SIGKILL); p.wait(timeout=60)
        import shutil; shutil.rmtree(run / T._V29_LOCK)
    mark = T._v29_mark(run, suite, drv)
    print("queue has:", slurm.submitted(), "| lock:", (run / T._V29_LOCK).is_dir(), "| marker:", mark.exists())
    p = T._rsh(env, *cmd); show("the same command again (job waits)", p)
    show("release", T._rsh(env, "release"))
    show("status", T._rsh(env, "status"))
    print("submitted:", slurm.submitted(), "marker:", mark.read_text().strip() if mark.exists() else None)
    slurm.queued("700001", "RUNNING")
    p = T._rsh(env, *cmd); print("the same command while it runs -> rc", p.returncode, "|", last(p)[:160])
