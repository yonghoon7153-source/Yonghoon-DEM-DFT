"""Control to CA29-04: two reruns (attempt 2) that start together, and the nine-arm change beside nothing: is an arm's own rerun touched by another arm's
start window?"""
import h29, os, tempfile, time
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids, last
cur = drv.env_record()
rest = [t for t in T.TAGS if t not in ("R1", "R5")]
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env = T._v28_folder(drv, Path(td), {**T._v28_done(drv, rest, vals=T.s202_values()), **T._v28_cut(drv, ["R1", "R5"], env=cur)})
    T._v29_slurm(slurm); slurm.over(T._V28_LAUNCH, "TIMEOUT")
    for t in ("R1", "R5"): print("submitted", t, T._rsh(env, "rerun", "--arm", ids[t], *T._V28_GO).returncode)
    gate, there = Path(td) / "gate", Path(td) / "there"; real = drv.AttemptWriter.write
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
    while not there.exists(): time.sleep(0.02)
    rc, said = T._v28_job(drv, slurm, "700002"); print("R5's rerun while R1's is starting: rc", rc, said.strip().splitlines()[-1][:120])
    gate.touch(); print("R1's rerun: rc", os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), "| verdict", T._v28_verdict(drv, out))
