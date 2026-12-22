"""Different commands from a second terminal while one submission is open; S3R3_JOB_NAME given to one command only."""
import h29, os, signal, tempfile
from pathlib import Path
from h29 import T, drv, ids, show, last
cur = drv.env_record()
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    rest = [t for t in T.TAGS if t not in ("R1", "R5")]
    slurm, run, out, env = T._v28_folder(drv, Path(td), {**T._v28_done(drv, rest, vals=T.s202_values()), **T._v28_cut(drv, ["R1", "R5"], env=cur)})
    slurm.over(T._V28_LAUNCH, "TIMEOUT"); T._v29_slurm(slurm)
    A = ("rerun", "--arm", ids["R1"], *T._V28_GO); B = ("rerun", "--arm", ids["R5"], *T._V28_GO)
    with T._v29_held(slurm, env, A) as p:
        for c in (B, ("status",), ("release",), ("summary",), ("bundle-partial",), T._V28_START):
            q = T._rsh(env, *c); print(f"{c[0]:15s} rc {q.returncode} | {last(q)[:150]}")
        (slurm.d / "release").touch(); said = p.stdout.read(); p.wait(timeout=60)
    print("first command:", p.returncode, said.strip().splitlines()[-1][:90])
    q = T._rsh(env, *B); print("the other arm afterwards: rc", q.returncode, last(q)[:80], "| submitted", slurm.submitted(), "| names", [next(l for l in slurm.script(j).splitlines() if "job-name" in l)[10:] for j in slurm.submitted()])
    for j in slurm.submitted():
        rc, _ = T._v28_job(drv, slurm, j); slurm.over(j, "COMPLETED"); print("job", j, "rc", rc)
    print("verdict", T._v28_verdict(drv, out), last(T._rsh(env, "bundle"))[:60])
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env = T._v29_folder(drv, Path(td), None)
    with T._v29_held(slurm, dict(env, S3R3_JOB_NAME="mine"), T._V28_START) as p: os.killpg(p.pid, signal.SIGKILL); p.wait(timeout=60)
    q = T._rsh(env, "release"); print("launch under S3R3_JOB_NAME=mine, cut; release without the variable: rc", q.returncode, last(q), "|", (run / "jobid.txt").read_text().strip())
