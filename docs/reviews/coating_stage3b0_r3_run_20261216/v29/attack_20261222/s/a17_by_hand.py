"""After CA29-01: what a person can do by hand today - the number is in every run record and in the name of out/slurm_<number>.out."""
import h29, os, signal, tempfile, json
from pathlib import Path
from h29 import T, drv, ids, last
for how in ("completed", "node failure"):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        slurm, run, out, env = T._v29_folder(drv, Path(td), None)
        with T._v29_held(slurm, env, T._V28_START) as p: os.killpg(p.pid, signal.SIGKILL); p.wait(timeout=60)
        if how == "completed": T._v28_job(drv, slurm, "700001"); slurm.over("700001", "COMPLETED")
        else: T._v2_write(drv, out, T._v28_cut(drv, T.TAGS, env=drv.env_record(), job="700001")); slurm.over("700001", "NODE_FAIL")
        T._rsh(env, "release")
        n = {json.loads(f.read_text())["job_id"] for f in out.glob("S3B0R3_*/attempt_1/run_record.json")}
        (run / "jobid.txt").write_text(n.pop() + "\n"); (run / "launched.txt").write_text("all\n")
        if how == "completed": q = T._rsh(env, "bundle")
        else: q = T._rsh(env, "rerun", "--arm", ids["R1"], *T._V28_GO)
        print(how, "| both files written by hand ->", q.args[2], "rc", q.returncode, last(q)[:100])
