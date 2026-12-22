import os
from pathlib import Path
from unittest import mock
from h29 import T, drv
def lost(slurm, jid):
    """the job starts by its own script (its number first), lands the start record of every arm and is gone (as _v291_node_lost of the tests)"""
    def started(task):
        spec, out, attempt, reason, states = task
        at = Path(out) / spec["arm_id"] / f"attempt_{attempt}"; at.mkdir(parents=True)
        drv.AttemptWriter(at).write(drv.RUN_RECORD_NAME, drv.build_run_record(spec["arm_id"], attempt=attempt, cause="STARTED", env_key=drv.env_key(drv.env_record()),
            input_pin=drv.code_pin(), job_id=os.environ["SLURM_JOB_ID"], env_change_reason=reason, earlier_job_states=states))
        return spec["arm_id"], "LOST"
    slurm.queued(jid, "RUNNING")
    with mock.patch.object(drv, "_run_one_worker", started), mock.patch.object(drv, "make_summary", side_effect=SystemExit(137)):
        try: T._v28_job(drv, slurm, jid)
        except SystemExit: pass
def show(title, p):
    ls = [l for l in p.stdout.splitlines() if l.startswith(("STOP", "SUBMITTED", "STATUS", "BUNDLED", "RELEASED", "OK no", "CHECK_STOP")) or "NOTE" in l]
    print(f"{title}: rc {p.returncode}"); [print("      " + l.strip()[:260]) for l in ls[-2:]]
