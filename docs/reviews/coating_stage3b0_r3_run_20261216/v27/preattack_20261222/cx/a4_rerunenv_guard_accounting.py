"""A4: the nine-arm environment change after a first run cut by the wall time: the same blank accounting round at the start."""
from common import *
OLD, NEW = T._V2_OLD_ENV, T._V2_NEW_ENV
import copy
with tempfile.TemporaryDirectory(dir=W / "out") as td:
    td = Path(td)
    fake = T._FakeSlurm(td)
    run = td / "run"; run.mkdir()
    (run / ".s3r3_stage_marker").write_text(T.REGISTRATION + "\n")
    (run / "jobid.txt").write_text("999123\n")
    fake.set("jrc", "1")
    out = run / "out"
    T._v2_write(drv, out, {t: [{"attempt": 1, "receipt": None, "run_record": T.run_record(drv, t, env=OLD, cause="STARTED", job_id="999123")}] for t in TAGS})
    env = T._renv(td, fake, run)
    def sacct(ans, rc=0):
        T._mkexe(fake.bin / "sacct", (f'echo "{ans}"\n' if ans else "") + f"exit {rc}\n")
    def sh(*a):
        p = T._rsh(env, *a)
        return p.returncode, p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr.strip()[-200:]
    genv = ("rerun-env", "--reason", "synthetic_change", "--confirm-first-author-go", "--confirm-dft-notified", "--confirm-env-change")
    T._mkexe(fake.bin / "sbatch", f'echo "$*" >> "{fake.sbatch_log}"\nfor a in "$@"; do last="$a"; done\ncp "$last" "{td}/submitted.sbatch"\necho 999777\n')
    sacct("TIMEOUT|")
    print(VNAME, "1 status           ", sh("status")[0], drv.load_accounting(out))
    print(VNAME, "2 rerun-env        ", sh(*genv))
    sacct("", 1)
    print(VNAME, "3 status, no sacct ", sh("status")[0], drv.load_accounting(out))
    line = [ln for ln in (td / "submitted.sbatch").read_text().splitlines() if " --run " in ln][0]
    argv = line.split(" --run ", 1)[1].replace('"', "").split()
    with fake_arm(job="999777"), mock.patch.object(drv, "env_record", lambda: copy.deepcopy(NEW)):
        res = cli("--run", *argv)
    print(VNAME, "4 the job's --run  ", res[0], res[1].strip()[-260:])
    sacct("TIMEOUT|")
    print(VNAME, "5 status, sacct ok ", sh("status")[0], drv.load_accounting(out))
    print(VNAME, "6 rerun-env again  ", sh(*genv))
