"""Ctrl-C during sbatch, and a second one while the EXIT trap waits for the queue.  argv: signal 1, signal 2, accepted | before"""
import h29, os, signal, tempfile, sys, subprocess, time
from pathlib import Path
from h29 import T, drv, ids, show, last
s1, s2, mode = getattr(signal, sys.argv[1]), getattr(signal, sys.argv[2]), {"accepted": "hold", "before": "before"}[sys.argv[3]]
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    root = Path(td)
    label, suite, cmd = T._v29_kinds(drv)[1]
    slurm, run, out, env = T._v29_folder(drv, root, suite)
    d = slurm.d; sq = slurm.fake.bin / "squeue"; real = sq.read_text()
    T._mkexe(sq, f'if [ -f "{d}/reached" ] && [ -f "{d}/slowq" ]; then case "$*" in *"-n "*) touch "{d}/trap_asks"; sleep 4 ;; esac; fi\n' + real.split("\n", 1)[1])
    (d / "slowq").touch()
    with T._v29_held(slurm, env, cmd, mode) as p:
        os.killpg(p.pid, s1)
        t = time.time()
        while not (d / "trap_asks").exists() and time.time() - t < 20: time.sleep(0.02)
        time.sleep(0.3)
        if p.poll() is None: os.killpg(p.pid, s2)
        rc = p.wait(timeout=60); took = time.time() - t
        said = p.stdout.read()
    (d / "slowq").unlink()
    mark = T._v29_mark(run, suite, drv)
    print(f"=== {s1.name} then {s2.name} ({sys.argv[3]}): rc {rc} after {took:.1f} s | submitted {slurm.submitted()} | marker {mark.read_text().strip() if mark.exists() else None} | lock {(run / T._V29_LOCK).is_dir()}")
    print("    said:", said.strip().splitlines()[-1][:170])
    p = T._rsh(env, *cmd); print("    same command -> rc", p.returncode, "|", last(p)[:130])
    p = T._rsh(env, "release"); print("    release -> rc", p.returncode, "|", last(p)[:130])
    p = T._rsh(env, *cmd); print("    same command -> rc", p.returncode, "|", last(p)[:130], "| submitted", slurm.submitted())
