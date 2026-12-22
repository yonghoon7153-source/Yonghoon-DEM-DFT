"""EXP 10.  One job number started twice (a requeue in spite of --no-requeue): one after the other and at the same moment, for each kind, dying at different points."""
from c291 import *
from unittest import mock
for kind in (0, 1, 2):
    for how in ("dies right after its number", "dies in its first arm", "is finished", "both at once", "both at once, no number yet"):
        with tmp() as td:
            f = F(td, kind); p = f.submit("late" if "no number" in how else None); j = f.jobs()[-1]
            if how.startswith("both"):
                pids = []
                for i in range(2):
                    pid = os.fork()
                    if pid == 0:
                        code = 7
                        try:
                            def make(sp, att):
                                with open(f.log, "a") as fh: fh.write(f"{sp['tag']} {att} {j}\n")
                                time.sleep(0.02); return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
                            code, said = T._v28_job(drv, f.slurm, j, make); (f.td / f"said_{j}.{i}").write_text(said)
                        except BaseException as exc: (f.td / f"said_{j}.{i}").write_text(f"RAISED {type(exc).__name__} {exc}")
                        finally: os._exit(code)
                    pids.append(pid)
                rcs = [os.waitstatus_to_exitcode(os.waitpid(p, 0)[1]) for p in pids]; f.slurm.over(j, "COMPLETED")
                said = [(f.td / f"said_{j}.{i}").read_text().strip().splitlines()[-1][:80] for i in range(2)]
            else:
                if how.startswith("dies right"):
                    pid = os.fork()
                    if pid == 0:
                        with mock.patch.object(drv, "run_attempt_problems", lambda *a, **k: os._exit(66)): T._v28_job(drv, f.slurm, j)
                        os._exit(9)
                    os.waitpid(pid, 0); rcs = [66]
                else: rcs = [f.job(j, cut=how.startswith("dies in"))]
                n1 = f.number(); rcs.append(f.job(j)); said = [n1, f.said(j)[:110]]
                if how.startswith("dies in"): f.slurm.over(j, "NODE_FAIL")
            print(f"  {f.label}, job {j} {how}: rcs {rcs} | {said} | computed {len(f.computed())} | {f.faults() or 'no fault'} | {f.close() or 'ends in ' + f.end}", flush=True)
