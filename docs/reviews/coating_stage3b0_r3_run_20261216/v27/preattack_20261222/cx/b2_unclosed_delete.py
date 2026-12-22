"""B2: the worker is killed right after its receipt landed (note not closed) - the receipt says FAIL.  Then the receipt ALONE is removed
(the hash note is untouched)."""
from common import *
def fail(sp, att):
    return T.make_receipt(drv, sp["tag"], vals={**VALS[sp["tag"]], "P_dwell": 0.0}, attempt=att)
with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
    out = Path(td) / "out"
    with fake_arm():
        drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", ",".join(AID[t] for t in TAGS if t != "R4")])
    receipt = str(out / AID["R4"] / "attempt_1" / drv.RECEIPT_NAME)
    pid = os.fork()
    if pid == 0:
        real = os.replace
        def rep(a, b, *x, **y):
            real(a, b, *x, **y)
            if str(b) == receipt: os._exit(9)
        with fake_arm(fail), mock.patch.object(os, "replace", rep):
            drv._run_one_worker((SPEC["R4"], str(out), 1, None))
        os._exit(0)
    os.waitpid(pid, 0)
    acc = {"900001": "TIMEOUT"}
    print(VNAME, "cut after the receipt landed :", state(out, "R4", acc)["cls"], verdict(out, acc)[0], [w["file"] for w in json.loads((out / AID["R4"] / "attempt_1.record_hashes.json").read_text())["writes"]])
    os.unlink(receipt)
    s = state(out, "R4", acc)
    print(VNAME, "the receipt alone removed    :", s["cls"], s["why"], "rerun", s["rerun"], "faults", drv.load_out(out)[AID["R4"]][0]["binding"]["faults"])
