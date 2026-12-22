"""The late first run of an arm that never started: its submission is cut, the job is over (node failure) before 'release'."""
import h29, os, signal, tempfile
from pathlib import Path
from h29 import T, drv, ids, show, last
for how in ("number recorded (control)", "number lost"):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        rest = [t for t in T.TAGS if t != "R4"]
        slurm, run, out, env = T._v28_folder(drv, Path(td), T._v28_done(drv, rest, vals=T.s202_values()))
        T._v29_slurm(slurm); slurm.over(T._V28_LAUNCH, "COMPLETED")
        cmd = ("rerun", "--arm", ids["R4"], *T._V28_GO)
        if how.startswith("number recorded"):
            p = T._rsh(env, *cmd); print("==", how, "|", last(p)[:120])
        else:
            with T._v29_held(slurm, env, cmd) as p:
                os.killpg(p.pid, signal.SIGKILL); p.wait(timeout=60)
            print("==", how, "| submitted:", slurm.submitted())
        # the job starts, the node dies: a start record only
        a = T.run_record(drv, "R4", env=drv.env_record(), cause="STARTED", job_id="700001", earlier_job_states={T._V28_LAUNCH: "COMPLETED"})
        T._v2_write(drv, out, {"R4": [{"attempt": 1, "receipt": None, "run_record": a}]})
        slurm.over("700001", "NODE_FAIL")
        show("release", T._rsh(env, "release"))
        p = T._rsh(env, *cmd); show("the same command", p)
        print("submitted:", slurm.submitted())
        fin = drv.resolve_suite(drv.load_out(out), accounting=drv.load_accounting(out))["per_arm"][ids["R4"]]
        print("R4 reads:", fin["class"], fin.get("next_action"), fin["tech_reasons"][:1], "| accounting file:", drv.load_accounting(out))
