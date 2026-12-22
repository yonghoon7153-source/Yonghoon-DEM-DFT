"""D2: small sentence checks - record_note in a TECH summary, the reserve after NOT_STARTED, evaluate-only without a trace of the note."""
from common import *
with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
    out = Path(td) / "out"
    receipt = str(out / AID["R4"] / "attempt_1" / drv.RECEIPT_NAME)
    pid = os.fork()
    if pid == 0:
        real = os.replace
        def rep(a, b, *x, **y):
            real(a, b, *x, **y)
            if str(b) == receipt: os._exit(9)
        with fake_arm(), mock.patch.object(os, "replace", rep):
            drv._run_one_worker((SPEC["R4"], str(out), 1, None))
        os._exit(0)
    os.waitpid(pid, 0)
    def make(sp, att):
        if sp["tag"] == "R9":
            return T.make_receipt(drv, "R9", vals=VALS["R9"], core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
        return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
    with fake_arm(make):
        drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", ",".join(AID[t] for t in TAGS if t != "R4")])
    s = json.loads((out / drv.SUMMARY_NAME).read_text())
    print(VNAME, "summary", s["verdict"], "| record_note anywhere in it:", "record_note" in json.dumps(s), "| the arm cut before its run record's ending:", s["arms"][AID["R4"]])
