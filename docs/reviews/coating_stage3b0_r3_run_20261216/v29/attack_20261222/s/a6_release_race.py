"""Two 'release' commands overlap (the queue answers slowly); in between the first one is done and the submission is made again.
The slower release removes the lock of that new submission."""
import h29, os, signal, tempfile, sys, subprocess, time
from pathlib import Path
from h29 import T, drv, ids, show, last
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    root = Path(td)
    label, suite, cmd = T._v29_kinds(drv)[1]
    slurm, run, out, env = T._v29_folder(drv, root, suite)
    d = slurm.d
    # the first submission is cut before anything was accepted
    with T._v29_held(slurm, env, cmd, "before") as p:
        os.killpg(p.pid, signal.SIGKILL); p.wait(timeout=60)
    print("cut before it was accepted: submitted", slurm.submitted(), "lock", (run / T._V29_LOCK).is_dir())
    # one queue answer is slow: it is taken now (no such job) and arrives when slow_go is there
    sq = slurm.fake.bin / "squeue"; real = sq.read_text()
    T._mkexe(sq, f'if [ -f "{d}/slow" ]; then case "$*" in *"-n "*) rm -f "{d}/slow"; touch "{d}/slow_asked"; for i in $(seq 1 1200); do if [ -f "{d}/slow_go" ]; then break; fi; sleep 0.05; done; exit 0 ;; esac; fi\n' + real.split("\n", 1)[1])
    (d / "slow").touch()
    slow = subprocess.Popen(["bash", str(T.RUNNER), "release"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    while not (d / "slow_asked").exists(): time.sleep(0.05)
    p = T._rsh(env, "release"); print("second release (fast) -> rc", p.returncode, "|", last(p))
    with T._v29_held(slurm, env, cmd, "before") as first:      # the submission is made again and waits in sbatch
        print("rerun again: at work, lock", (run / T._V29_LOCK).is_dir())
        (d / "slow_go").touch(); said = slow.communicate(timeout=60)[0]
        print("the slow release ends -> rc", slow.returncode, "|", said.strip().splitlines()[-1], "| lock of the running submission:", (run / T._V29_LOCK).is_dir())
        p = T._rsh(env, *cmd); print("the same rerun from the other terminal -> rc", p.returncode, "|", last(p)[:140])
        (d / "release").touch(); s1 = first.stdout.read(); first.wait(timeout=60)
        print("the first rerun ends -> rc", first.returncode, "|", s1.strip().splitlines()[-1][:200])
    print("jobs submitted for the one attempt:", slurm.submitted(), "| marks:", {f.name: f.read_text().strip() for f in run.iterdir() if ".jobid" in f.name})
