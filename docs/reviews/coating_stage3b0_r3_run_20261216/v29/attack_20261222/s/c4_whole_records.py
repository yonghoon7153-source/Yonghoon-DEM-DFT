"""Every honest way another arm's run can end or be cut (made by the tool's own worker): is the first run of an arm that never started allowed?"""
import h29, os, tempfile, errno, signal, contextlib, io
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids
spec = drv.spec_by_tag()["R8"]; aid = ids["R8"]; J = T._V28_LAUNCH
rest = [t for t in T.TAGS if t not in ("R7", "R8")]
def ask(out, st):
    inp = drv.load_out(out); acc = {J: st}
    ra = drv.rerun_allowed(inp, ids["R7"], accounting=acc); fin = drv.resolve_suite(inp, accounting=acc)["per_arm"][aid]
    return ra["allowed"], ra.get("reason"), fin["class"], fin.get("next_action"), (inp[aid][-1]["binding"]["faults"] if inp.get(aid) else None)
def go(label, make=None, patches=(), kill=None, st="COMPLETED"):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        out = Path(td) / "out"; T._v2_write(drv, out, T._v28_done(drv, rest, vals=T.s202_values()))
        def child():
            with T._v27_arm(drv, make, job=J), contextlib.ExitStack() as es:
                for p in patches: es.enter_context(p())
                if kill is not None:
                    es.enter_context(mock.patch.object(os, "replace", T._v27_at_replace(*kill, lambda: os.kill(os.getpid(), signal.SIGKILL))))
                drv._run_one_worker((spec, str(out), 1, None))
            return 0
        T._v27_child(child)
        a = ask(out, st)
        print(f"{label:62s} R7 first run: {a[0]!s:5s} {a[1] or '':28s} | R8: {a[2]} {a[3]} {a[4]}")
def raiser(exc):
    def m(_s, _a): raise exc
    return m
def status(st, **kw):
    return lambda sp, att: T.make_receipt(drv, sp["tag"], vals=T.s202_values()[sp["tag"]], attempt=att, core_mut=lambda c: c.update(status=st, pinch_dwell_completed=False))
def enospc(name, n=1):
    real = os.replace; c = [0]
    def rep(a, b, *x, **y):
        if str(b).endswith(name):
            c[0] += 1
            if c[0] == n: raise OSError(errno.ENOSPC, "synthetic")
        return real(a, b, *x, **y)
    return lambda: mock.patch.object(os, "replace", rep)
go("ended normally")
go("time limit receipt", status("TIME_LIMIT"))
go("MemoryError in the arm", raiser(MemoryError()))
go("SIGTERM in the arm", raiser(drv.TerminationSignal("SIGTERM")), st="CANCELLED")
go("an exception of the tool in the arm", raiser(ValueError("x")))
go("the receipt refused by the storage", None, [enospc(drv.RECEIPT_NAME)])
go("the run record's ending refused by the storage", None, [enospc(drv.RUN_RECORD_NAME, 2)])
for k, what in ((1, "reserve"), (2, "hash note of the start"), (3, "start record"), (4, "hash note of the receipt"), (5, "receipt"), (6, "hash note of the ending"), (7, "ending"), (8, "closing note")):
    for when in ("before", "after"):
        go(f"killed {when} the {what} landed", None, (), (k, when), "NODE_FAIL")
