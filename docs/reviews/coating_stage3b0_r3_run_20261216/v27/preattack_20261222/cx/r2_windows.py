"""R2: two numbers of the record - the length of the window between the receipt's landing and the next hash note ('마이크로초 창'), and the
number of tool lines between the arm's return and the worker's return (test_143: '130 줄 사건')."""
from common import *
import statistics
def window(root):
    ts = []
    for i in range(30):
        with tempfile.TemporaryDirectory(dir=root) as td:
            marks = []
            real = os.replace
            def rep(a, b, *x, **y):
                real(a, b, *x, **y); marks.append((time.perf_counter(), Path(b).name))
            with fake_arm(), mock.patch.object(os, "replace", rep):
                drv._run_one_worker((SPEC["R4"], str(Path(td) / "out"), 1, None))
            k = [i for i, m in enumerate(marks) if m[1] == drv.RECEIPT_NAME][0]
            ts.append((marks[k + 1][0] - marks[k][0]) * 1e3)
    return statistics.median(ts), max(ts)
for name, root in (("memory disk", "/dev/shm"), ("this machine's disk", str(W / "out"))):
    m, x = window(root); print(f"{VNAME} receipt landed -> next note landed: {name}: median {m:.2f} ms, max {x:.2f} ms")
def lines():
    n = [None, 0]
    def at(frame, ev, _a):
        if ev == "line" and n[0] is not None: n[1] += 1
        return at
    def arm(sp, att):
        r = T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att); n[0] = 0; return r
    with tempfile.TemporaryDirectory(dir="/dev/shm") as td, fake_arm(arm):
        sys.settrace(lambda f, _e, _a: at if f.f_code.co_filename == drv.__file__ else None)
        try: drv._run_one_worker((SPEC["R4"], str(Path(td) / "out"), 1, None))
        finally: sys.settrace(None)
    return n[1]
print(VNAME, "tool line events from the arm's return to the worker's return:", lines())
