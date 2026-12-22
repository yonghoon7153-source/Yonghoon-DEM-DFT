"""EXP 5.  The look-again loop of the job's guard.  R2's worker is between its folder and its first record while the first run of R1 starts.
argv: never | undone | term | damaged | foreign | itself | nine"""
from c291 import *
from unittest import mock
import threading
case = sys.argv[1]; WAIT, LOOK = 3.0, 0.3
with tmp() as td:
    rest = [t for t in TAGS if t not in ("R1", "R2")]
    suite = T._v28_done(drv, rest, vals=VALS)
    if case == "nine": suite = T._v28_cut(drv, TAGS, env=T._V2_OLD_ENV)
    if case == "itself": suite = {**T._v28_done(drv, [t for t in TAGS if t != "R1"], vals=VALS), **T._v28_cut(drv, ["R1"], env=drv.env_record())}
    f = F(td, 2 if case == "nine" else 1, suite=suite)
    if case not in ("nine",): f.slurm.over(T._V28_LAUNCH, "TIMEOUT" if case == "itself" else "COMPLETED")
    cmd = f.cmd if case == "nine" else ("rerun", "--arm", ids["R1"], *T._V28_GO)
    p = f.sh(*cmd); print("submitted:", p.returncode, last(p)[:90]); J = f.jobs()[-1]; n = 2 if case in ("nine", "itself") else 1
    other = f.out / ids["R1" if case == "itself" else "R2"] / f"attempt_{n}"; other.mkdir(parents=True)
    f.slurm.queued(J, "RUNNING"); t0 = time.time()
    pid = os.fork()
    if pid == 0:
        code = 7
        try:
            def make(sp, att):
                with open(f.log, "a") as fh: fh.write(f"{sp['tag']} {att} {J}\n")
                return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
            with mock.patch.object(drv, "START_WAIT_S", WAIT), mock.patch.object(drv, "START_LOOK_S", LOOK):
                code, said = T._v28_job(drv, f.slurm, J, make); (f.td / f"said_{J}").write_text(said)
        finally: os._exit(code)
    time.sleep(1.0)
    print("  while it looks again: marker", f.number(), "| status:", last(f.sh("status"))[:120])
    if case == "undone": other.rmdir()
    elif case == "term": os.kill(pid, signal.SIGTERM)
    elif case == "damaged": (other / "run_record.json").write_text("{\"half\": ")
    elif case == "foreign": (f.out / "copy_of_an_arm" / "attempt_1").mkdir(parents=True); other.rmdir()
    st = os.waitpid(pid, 0)[1]; rc = os.waitstatus_to_exitcode(st)
    f.slurm.over(J, "CANCELLED" if rc < 0 else "COMPLETED" if rc == 0 else "FAILED")
    print(f"  {case}: the job ended rc {rc} after {time.time() - t0:.1f} s | {f.said(J)[:200]} | computed {f.computed()} | marker {f.number()} | faults {f.faults()}")
    if other.exists() and not any(other.iterdir()): other.rmdir(); print("  (the empty folder is taken away)")
    if case == "damaged": shutil.rmtree(other); print("  (the damaged folder is taken away)")
    if case == "foreign": shutil.rmtree(f.out / "copy_of_an_arm")
    end = f.close(); print("  then by commands:", end or "ends in " + f.end, "| computed", f.computed(), f.faults())
