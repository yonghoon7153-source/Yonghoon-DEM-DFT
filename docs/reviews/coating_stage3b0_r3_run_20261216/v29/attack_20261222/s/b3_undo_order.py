"""Two jobs of one attempt (the first one's sbatch answer was lost).  Worker 1 made the folder, its start record is refused by the storage; it
takes back its folder, and - as a second step - its hash note.  Worker 2 makes the same attempt between the two steps."""
import h29, os, sys, tempfile, errno, io, contextlib, shutil
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids
spec = drv.spec_by_tag()["R9"]; aid = ids["R9"]
limit = T._v2_att(drv, "R9", 1, vals=T.s202_values(), env=drv.env_record(), cause="TIME_LIMIT", core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
for att, what in ((1, "worker 2 is cut by the wall time later"), (2, "worker 2 is cut by the wall time later"), (2, "worker 2 finishes later")):
    name = f"attempt_{att}"
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        out = Path(td) / "out"; T._v2_write(drv, out, {"R9": [limit]} if att == 2 else {}); out.mkdir(exist_ok=True)
        gate, reached = Path(td) / "gate", Path(td) / "reached"
        def second():
            def arm(_e, _s, **_k):
                import time
                reached.touch()
                while not gate.exists(): time.sleep(0.02)
                if what.startswith("worker 2 is cut"): os._exit(66)
                return T.make_receipt(drv, "R9", vals=T.s202_values()["R9"], attempt=att)
            with T._v27_arm(drv, job="700002"), mock.patch.object(drv, "run_r3_arm", arm):
                return 0 if drv._run_one_worker((spec, str(out), att, None))[1] == "COMPLETE" else 3
        real_rm, real_rep, pid = shutil.rmtree, os.replace, []
        def rm(p, *a, **k):
            real_rm(p, *a, **k)
            if Path(p).name == name:          # worker 1 has just removed its folder; its note is still there or not?
                print("  between the two steps, in the arm folder:", sorted(x.name for x in (out / aid).iterdir()))
                note = drv.record_hashes_path(out / aid / name)
                # worker 2 has looked for the folder before it was made (its environment record and pin take tens of ms) - from there on:
                exists = Path.exists
                c = os.fork()
                if c == 0:
                    first = [2]
                    def ex(self):
                        if first[0] and self.name in (name, note.name): first[0] -= 1; return False
                        return exists(self)
                    code = 7
                    try:
                        with mock.patch.object(Path, "exists", ex), mock.patch.object(shutil, "rmtree", real_rm), mock.patch.object(os, "replace", real_rep): code = second()
                    finally: os._exit(code)
                pid.append(c)
                import time
                while not reached.exists(): time.sleep(0.02)
        def rep(a, b, *x, **y):
            if str(b).endswith(name + "/" + drv.RUN_RECORD_NAME): raise OSError(errno.ENOSPC, "synthetic")
            return real_rep(a, b, *x, **y)
        log = io.StringIO()
        with T._v27_arm(drv, job="700001"), contextlib.redirect_stdout(log), mock.patch.object(shutil, "rmtree", rm), mock.patch.object(os, "replace", rep):
            res = drv._run_one_worker((spec, str(out), att, None))[1]
        a2 = drv.load_out(out)[aid][-1]
        print(f"attempt {att}:", what, "| worker 1:", res, "| while worker 2 computes:", sorted(p.name for p in (out / aid).iterdir() if not p.name.startswith(".")), a2["binding"]["faults"])
        gate.touch(); _p, st = os.waitpid(pid[0], 0)
        fin = drv.resolve_suite(drv.load_out(out), accounting={"700002": "TIMEOUT"})["per_arm"][aid]
        print("  worker 2 ended", os.waitstatus_to_exitcode(st), "| the arm reads:", fin["class"], fin.get("next_action"), fin["tech_reasons"][:1])
        if what.startswith("worker 2 is cut"):   # the same cut without worker 1
            with tempfile.TemporaryDirectory(dir=str(h29.A29)) as t2:
                o2 = Path(t2) / "out"; T._v2_write(drv, o2, {"R9": [*([limit] if att == 2 else []), {"attempt": att, "receipt": None, "run_record": T.run_record(drv, "R9", attempt=att, env=drv.env_record(), cause="STARTED", job_id="700002")}]})
                f2 = drv.resolve_suite(drv.load_out(o2), accounting={"700002": "TIMEOUT"})["per_arm"][aid]; print("  the same cut without worker 1:", f2["class"], f2.get("next_action"))
