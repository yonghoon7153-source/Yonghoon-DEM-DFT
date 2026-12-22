"""A6: node failure + Slurm's default requeue: the same job (same id) runs the same line again.  The guard refuses (rc 2), so the
job's last state is FAILED, not NODE_FAIL.  What does the evaluator say about the nine cut arms?"""
from common import *
with tempfile.TemporaryDirectory(dir=W / "out") as td:
    out = Path(td) / "out"
    # the first run cut dead right after the nine start records (all processes gone)
    for t in TAGS:
        d = out / AID[t] / "attempt_1"; d.mkdir(parents=True)
        T._tool_write(drv, d, [(drv.RUN_RECORD_NAME, T.run_record(drv, t, cause="STARTED", job_id="900001"))])
    with fake_arm(job="900001"):
        again = cli("--run", "--out", str(out), "--workers", "9", "--attempt", "1", "--arms", "all")
    print(VNAME, "the requeued job's --run:", again[0], again[1].strip()[:110])
    for st in ("NODE_FAIL", "FAILED"):
        print("   accounting", st, {k: v for k, v in state(out, "R1", {"900001": st}).items() if k in ("cls", "next", "rerun", "rerun_reason")})
txt = (ROOT / "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh").read_text()
print("   sbatch script has --no-requeue:", "requeue" in txt.split("SBATCH_EOF")[1])
