"""A3: honest rerun, fake Slurm.  first job TIMEOUT -> status -> rerun submitted (allowed) -> one status round while sacct does not
answer (the recommended `watch -n 30 ... status` goes on) -> the rerun job starts now (its own --run guard reads the accounting
file) -> sacct answers again -> can the arm be rerun?"""
from common import *
env_tools = T._renv
with tempfile.TemporaryDirectory(dir=W / "out") as td:
    td = Path(td)
    fake = T._FakeSlurm(td)
    run = td / "run"; run.mkdir()
    (run / ".s3r3_stage_marker").write_text(T.REGISTRATION + "\n")
    (run / "jobid.txt").write_text("999123\n")
    fake.set("jrc", "1")                      # the first job left the queue
    out = run / "out"
    # nine arms of the first job: eight finished, R1's worker was killed at the wall time (start record only)
    suite = {t: [T._v2_att(drv, t, 1, vals=VALS, env=drv.env_record())] for t in TAGS if t != "R1"}
    suite["R1"] = [{"attempt": 1, "receipt": None, "run_record": T.run_record(drv, "R1", cause="STARTED", job_id="999123")}]
    T._v2_write(drv, out, suite)
    env = T._renv(td, fake, run)
    def sacct(ans, rc=0):
        T._mkexe(fake.bin / "sacct", (f'echo "{ans}"\n' if ans else "") + f"exit {rc}\n")
    def sh(*a):
        p = T._rsh(env, *a)
        return p.returncode, p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr.strip()[-200:]
    go = ("rerun", "--arm", AID["R1"], "--confirm-first-author-go", "--confirm-dft-notified")
    sacct("TIMEOUT|")
    print(VNAME, "1 status           ", sh("status"), drv.load_accounting(out))
    fake_n = '999555'
    T._mkexe(fake.bin / "sbatch", f'echo "$*" >> "{fake.sbatch_log}"\nfor a in "$@"; do last="$a"; done\ncp "$last" "{td}/submitted.sbatch"\necho {fake_n}\n')
    print(VNAME, "2 rerun            ", sh(*go))
    sacct("", 1)                                              # slurmdbd does not answer for a moment
    print(VNAME, "3 status, no sacct ", sh("status"), drv.load_accounting(out))
    # the rerun job starts: exactly the submitted script, with the arm function replaced by a stand-in through a wrapper driver
    line = [ln for ln in (td / "submitted.sbatch").read_text().splitlines() if " --run " in ln][0]
    argv = line.split(" --run ", 1)[1].replace('"', "").split()
    with fake_arm(job=fake_n):
        res = cli("--run", *argv)
    print(VNAME, "4 the job's --run  ", res[0], res[1].strip()[-160:])
    print(VNAME, "  attempts on disk :", sorted(p.name for p in (out / AID["R1"]).iterdir()))
    sacct("TIMEOUT|")
    print(VNAME, "5 status, sacct ok ", sh("status"), drv.load_accounting(out))
    print(VNAME, "  evaluator says   ", cli("--rerun-check", "--out", str(out), "--arm", AID["R1"]))
    print(VNAME, "6 rerun again      ", sh(*go))
    print(VNAME, "  sbatch calls     ", fake.calls())
