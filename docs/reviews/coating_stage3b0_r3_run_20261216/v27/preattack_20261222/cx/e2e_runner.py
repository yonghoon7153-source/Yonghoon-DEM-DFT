"""E2E: the honest flow through the real runner on fake Slurm, no outage: first job (R1's worker killed at the wall time) -> status ->
rerun -> the submitted script runs -> status -> bundle.  And the same with the rerun job cancelled while it still waits."""
from common import *
for cancelled in (False, True):
    with tempfile.TemporaryDirectory(dir=W / "out") as td:
        td = Path(td)
        fake = T._FakeSlurm(td); run = td / "run"; run.mkdir()
        (run / ".s3r3_stage_marker").write_text(T.REGISTRATION + "\n"); (run / "jobid.txt").write_text("999123\n"); (run / "launched.txt").write_text("all\n")
        fake.set("jrc", "1"); out = run / "out"
        env0 = {t: [T._v2_att(drv, t, 1, vals=VALS, env=drv.env_record())] for t in TAGS if t != "R1"}
        env0["R1"] = [{"attempt": 1, "receipt": None, "run_record": T.run_record(drv, "R1", cause="STARTED", job_id="999123")}]
        T._v2_write(drv, out, env0)
        env = T._renv(td, fake, run)
        T._mkexe(fake.bin / "sacct", 'case "$*" in *999555*) echo "' + ("CANCELLED by 1000|" if cancelled else "COMPLETED|") + '" ;; *) echo "TIMEOUT|" ;; esac\n')
        T._mkexe(fake.bin / "sbatch", f'echo "$*" >> "{fake.sbatch_log}"\nfor a in "$@"; do last="$a"; done\ncp "$last" "{td}/submitted.sbatch"\necho 999555\n')
        def sh(*a):
            p = T._rsh(env, *a); return p.returncode, (p.stdout.strip().splitlines() or [p.stderr[-200:]])[-1][:170]
        go = ("rerun", "--arm", AID["R1"], "--confirm-first-author-go", "--confirm-dft-notified")
        print(VNAME, "cancelled while waiting" if cancelled else "no outage")
        print("   status", sh("status")[0], "| rerun", sh(*go))
        if not cancelled:
            argv = [ln for ln in (td / "submitted.sbatch").read_text().splitlines() if " --run " in ln][0].split(" --run ", 1)[1].replace('"', "").split()
            with fake_arm(job="999555"):
                r = cli("--run", *argv)
            print("   job rc", r[0], "| status", sh("status")[1]); print("   bundle", sh("bundle"))
        else:
            print("   status", sh("status")[1]); print("   evaluator:", cli("--rerun-check", "--out", str(out), "--arm", AID["R1"])[1].strip()); print("   rerun again:", sh(*go))
