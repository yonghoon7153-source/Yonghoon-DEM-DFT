"""EXP 6.  What v2.8 / v2.9 can leave in a run folder, used with v2.9.1.   argv: files | lock"""
from c291 import *
OLD_RUNNER = Path(os.environ["A29"]) / "tree/docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh"
def plain_script(f, j):
    """the job's batch file as v2.9 wrote it: no --mark"""
    s = f.slurm.script(j); (f.d / f"script_{j}").write_text(re.sub(r' --mark "[^"]*"', "", s)); assert "--mark" not in f.slurm.script(j)
if sys.argv[1] == "files":
    for name, make in {"finished launch, jobid.txt empty, launched.txt there": lambda f: ((f.run / "jobid.txt").write_text(""), (f.run / "launched.txt").write_text("all\n")),
                       "finished launch, jobid.txt there, launched.txt missing": lambda f: (f.run / "launched.txt").unlink(missing_ok=True),
                       "finished launch, neither": lambda f: ((f.run / "jobid.txt").unlink(), (f.run / "launched.txt").unlink(missing_ok=True))}.items():
        with tmp() as td:
            f = F(td, 1, suite=T._v28_done(drv, TAGS, vals=VALS)); f.slurm.over(T._V28_LAUNCH, "COMPLETED"); make(f)
            print("==", name)
            for c in (("status",), ("bundle",), ("bundle-partial",), ("summary",), ("start", *T._V28_START[1:]), ("rerun", "--arm", ids["R1"], *T._V28_GO), ("release",)):
                p = f.sh(*c); print("  ", c[0], "rc", p.returncode, "|", ([l for l in p.stdout.splitlines() if l.startswith(("STOP", "BUNDLED", "STATUS", "SUMMARY", "OK no"))] or [last(p)])[-1][:230])
    for name, make in {"nothing started, launched.txt there, jobid.txt empty": lambda f: ((f.run / "jobid.txt").write_text(""), (f.run / "launched.txt").write_text("all\n")),
                       "nothing started, launched.txt there, no jobid.txt": lambda f: (f.run / "launched.txt").write_text("all\n")}.items():
        with tmp() as td:
            f = F(td, 0); make(f); print("==", name)
            p = f.sh("bundle"); print("   bundle rc", p.returncode, last(p)[:100])
            p = f.sh(*f.cmd); print("   start rc", p.returncode, "| marker", f.number(), f.jobs()); print("   then:", f.close() or "ends in " + f.end, f.faults())
else:
    for kind in (0, 1):
        for then in ("waits", "is cut", "is done"):
            with tmp() as td:
                f = F(td, kind)
                assert f.submit().returncode == 0; f.slurm.over("700001", "CANCELLED")        # an older job of this submission, over
                old = f.td / "old_r3_run.sh"
                # v2.9's own runner, killed in sbatch after the job was accepted: its lock has no 'had=' line and the older number is still in the marker
                t = OLD_RUNNER.read_text(); a = re.search(r"^([0-9a-f]{64})  scripts/coating_mpm_stage3b0_r3.py$", t, re.M).group(1); b = re.search(r"^([0-9a-f]{64})  scripts/coating_mpm_stage3b0_r3.py$", SRC, re.M).group(1)
                old.write_text(t.replace(a, b)); (f.d / "mode").write_text("hold\n")
                p = subprocess.Popen(["bash", str(old), *f.cmd], env=f.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                while not (f.d / "reached").exists() and p.poll() is None: time.sleep(0.02)
                os.killpg(p.pid, signal.SIGKILL); p.wait(); (f.d / "mode").unlink(); (f.d / "reached").unlink()
                j = f.jobs()[-1]; plain_script(f, j)
                print(f"== {f.label}: v2.9 cut in sbatch; lock {(f.run / T._V29_LOCK / 'what').read_text().split()[:2]}, marker {f.number()} (over), the new job {j} {then}")
                if then == "is cut": f.job(j, cut=True)
                elif then == "is done": f.job(j)
                p = f.sh("release"); print("   release (v2.9.1) rc", p.returncode, last(p)[:110], "| marker", f.number())
                p = f.sh(*f.cmd); print("   the same command rc", p.returncode, [l for l in p.stdout.splitlines() if l.startswith(("STOP", "SUBMITTED", "CHECK_STOP"))][-1][:140], "| marker", f.number())
                print("   then:", f.close() or "ends in " + f.end, "|", f.faults())
