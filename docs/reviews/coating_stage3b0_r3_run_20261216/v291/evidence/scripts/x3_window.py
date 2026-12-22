"""CA29-04, b5 with one difference: the starting job lands its record some seconds later, while the other one is asked (b5 itself holds the
first job back until the second has answered: on v2.9.1 it waits for START_WAIT_S)."""
import h29, os, tempfile, time, sys, threading
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids, show, last
wait_s = float(sys.argv[1])
rest = [t for t in T.TAGS if t not in ("R1", "R2", "R4")]
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env = T._v28_folder(drv, Path(td), T._v28_done(drv, rest, vals=T.s202_values()))
    T._v29_slurm(slurm); slurm.over(T._V28_LAUNCH, "COMPLETED")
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
            with mock.patch.object(drv.AttemptWriter, "write", write), mock.patch.object(drv, "make_summary"): code = T._v28_job(drv, slurm, "700001")[0]
        finally: os._exit(code)
    slurm.queued("700001", "RUNNING")
    while not there.exists(): time.sleep(0.02)
    print("job 700001 (R1) is starting:", sorted(p.name for p in (out / ids["R1"]).iterdir() if not p.name.startswith(".")), "records:", len(list((out / ids["R1"] / "attempt_1").iterdir())))
    p = T._rsh(env, "rerun", "--arm", ids["R4"], *T._V28_GO); print("the operator asks for a third arm (R4) at that moment: rc", p.returncode, "|", last(p)[:260])
    threading.Timer(wait_s, gate.touch).start(); t0 = time.monotonic()
    rc, said = T._v28_job(drv, slurm, "700002")
    print(f"job 700002 (R2) starts now; R1's record lands {wait_s:.0f} s later: rc", rc, f"after {time.monotonic() - t0:.0f} s |", said.strip().splitlines()[-1][:160])
    os.waitpid(pid, 0); slurm.over("700001", "COMPLETED"); slurm.over("700002", "COMPLETED")
    p = T._rsh(env, "rerun", "--arm", ids["R4"], *T._V28_GO); print("R4 again, a moment later: rc", p.returncode, last(p)[:110])
