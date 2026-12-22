"""A9: a status call that was stopped (Ctrl-C of the recommended watch) after it wrote its first line leaves its round file; a later
status call with the same process number appends to it instead of starting empty.  Also: two status calls that overlap (the older
answer lands last), and a store that fails twice."""
from common import *
import signal
with tempfile.TemporaryDirectory(dir=W / "out") as td:
    td = Path(td)
    fake = T._FakeSlurm(td); run = td / "run"; run.mkdir()
    (run / ".s3r3_stage_marker").write_text(T.REGISTRATION + "\n"); (run / "jobid.txt").write_text("999123\n")
    (run / "rerun_X_attempt_2.jobid").write_text("999555\n")
    fake.set("jrc", "1")
    out = run / "out"
    at = out / AID["R1"] / "attempt_1"; at.mkdir(parents=True)
    T._tool_write(drv, at, [(drv.RUN_RECORD_NAME, T.run_record(drv, "R1", cause="STARTED", job_id="999123"))])
    env = T._renv(td, fake, run)
    # 1. stopped in the middle: the first job answered TIMEOUT, the second query hangs, then the process is killed
    T._mkexe(fake.bin / "sacct", 'case "$*" in *999555*) sleep 30 ;; *) echo "TIMEOUT|" ;; esac\n')
    p = subprocess.Popen(["bash", str(T.RUNNER), "status"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    time.sleep(1.5); os.killpg(p.pid, signal.SIGTERM); p.wait()
    left = [x.name for x in out.iterdir() if x.name.startswith(".job_accounting_round")]
    print("left after a stopped status:", [x.replace(str(p.pid), "<pid>") for x in left], (out / left[0]).read_text().strip() if left else "")
    # 2. the job runs again (requeued) and a later status call happens to get the same process number
    fake.set("jrc", "0"); fake.set("state", "RUNNING")
    T._mkexe(fake.bin / "sacct", "exit 1\n")
    wrap = td / "same_pid.sh"
    wrap.write_text(f'mv "{out}/{left[0]}" "{out}/.job_accounting_round.$$" 2>/dev/null\nexec bash "{T.RUNNER}" status\n')
    q = subprocess.run(["bash", str(wrap)], env=env, capture_output=True, text=True)
    print("later status, same pid:", q.stdout.strip().splitlines()[-1][:70], "| accounting file:", drv.load_accounting(out))
    print("rerun-check:", cli("--rerun-check", "--out", str(out), "--arm", AID["R1"]))
    # 3. control: another pid
    q = T._rsh(env, "status")
    print("control, a fresh pid :", q.stdout.strip().splitlines()[-1][:70], "| accounting file:", drv.load_accounting(out))
    # 4. two overlapping rounds: A asks while the first job still runs, hangs on the second job; B starts later, sees TIMEOUT, ends first
    flag = td / "second"
    T._mkexe(fake.bin / "sacct", f'case "$*" in *999555*) if [ -e "{flag}" ]; then echo "COMPLETED|"; else touch "{flag}"; sleep 3; echo "COMPLETED|"; fi ;; *) echo "TIMEOUT|" ;; esac\n')
    # the first job: in the queue for A, gone for B; the rerun job is gone for both
    T._mkexe(fake.bin / "squeue", f'case "$*" in *999555*) exit 1 ;; *"-j "*) if [ -e "{flag}" ]; then exit 1; else echo RUNNING; exit 0; fi ;; *) exit 0 ;; esac\n')
    a = subprocess.Popen(["bash", str(T.RUNNER), "status"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    b = T._rsh(env, "status"); acc_b = drv.load_accounting(out)
    a.wait()
    print("overlap: after the newer round:", acc_b, "| after the older round landed last:", drv.load_accounting(out))
    # 5. nothing can be stored nor set aside
    (out / "job_accounting.txt").write_text("999123 TIMEOUT\n")
    T._mkexe(fake.bin / "squeue", 'case "$*" in *"-j "*) echo RUNNING; exit 0 ;; *) exit 0 ;; esac\n')
    T._mkexe(fake.bin / "mv", "exit 1\n")
    q = T._rsh(env, "status")
    print("every mv refused: rc", q.returncode, "|", drv.load_accounting(out))
