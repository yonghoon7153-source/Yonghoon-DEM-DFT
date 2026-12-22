"""One first run is just starting (its folder is made, its start record is on the way) when the next one is asked for / starts: through the runner."""
import h29, os, tempfile, time, sys
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids, show, last
rest = [t for t in T.TAGS if t not in ("R1", "R2", "R4")]
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env = T._v28_folder(drv, Path(td), T._v28_done(drv, rest, vals=T.s202_values()))
    if hasattr(T, "_v29_slurm"): T._v29_slurm(slurm)
    slurm.over(T._V28_LAUNCH, "COMPLETED")
    for t in ("R1", "R2"):
        p = T._rsh(env, "rerun", "--arm", ids[t], *T._V28_GO); print("submitted", t, "rc", p.returncode, last(p)[:90])
    gate, there = Path(td) / "gate", Path(td) / "there"
    real = drv.AttemptWriter.write
    def write(self, name, obj):
        there.touch()
        while not gate.exists(): time.sleep(0.02)
        return real(self, name, obj)
    pid = os.fork()
    if pid == 0:
        code = 9
        try:
            with mock.patch.object(drv.AttemptWriter, "write", write): code = T._v28_job(drv, slurm, "700001")[0]
        finally: os._exit(code)
    slurm.queued("700001", "RUNNING")
    while not there.exists(): time.sleep(0.02)
    print("job 700001 (R1) is starting:", sorted(p.name for p in (out / ids["R1"]).iterdir() if not p.name.startswith(".")), "records:", len(list((out / ids["R1"] / "attempt_1").iterdir())))
    rc, said = T._v28_job(drv, slurm, "700002"); print("job 700002 (R2) starts now: rc", rc, "|", said.strip().splitlines()[-1][:230])
    slurm.over("700002", "COMPLETED" if rc == 0 else "FAILED")
    p = T._rsh(env, "rerun", "--arm", ids["R4"], *T._V28_GO); print("the operator asks for the third arm (R4) at that moment: rc", p.returncode, "|", last(p)[:250])
    gate.touch(); os.waitpid(pid, 0); slurm.over("700001", "COMPLETED")
    p = T._rsh(env, "rerun", "--arm", ids["R2"], *T._V28_GO); print("R2 again, a moment later: rc", p.returncode, last(p)[:110])
