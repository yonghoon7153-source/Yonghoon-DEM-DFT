"""A16: first launch, one arm's start could not be recorded at the reserve (the good case: no trace).  Which runner command starts it?"""
from common import *
with tempfile.TemporaryDirectory(dir=W / "out") as td:
    td = Path(td)
    fake = T._FakeSlurm(td); run = td / "run"; run.mkdir()
    (run / ".s3r3_stage_marker").write_text(T.REGISTRATION + "\n"); (run / "jobid.txt").write_text("999123\n"); (run / "launched.txt").write_text("all\n")
    (run / ".s3r3_probe_status").write_text("LAUNCH_OK\n")
    fake.set("jrc", "1"); out = run / "out"
    T._v2_write(drv, out, {t: [T._v2_att(drv, t, 1, vals=VALS, env=drv.env_record())] for t in TAGS if t != "R1"})
    (out / AID["R1"]).mkdir()
    env = T._renv(td, fake, run)
    def sh(*a):
        p = T._rsh(env, *a); return p.returncode, (p.stdout.strip().splitlines() or [p.stderr[-200:]])[-1][:170]
    print(VNAME, "rerun --arm R1 :", sh("rerun", "--arm", AID["R1"], "--confirm-first-author-go", "--confirm-dft-notified"))
    print(VNAME, "start          :", sh("start", "--confirm-first-author-go", "--confirm-dft-notified", "--confirm-r2-hold-sealed"))
    with fake_arm():
        r = cli("--run", "--out", str(out), "--workers", "1", "--attempt", "1", "--arms", AID["R1"])
    print(VNAME, "by hand: --run --attempt 1 --arms R1: rc", r[0], verdict(out)[0])
