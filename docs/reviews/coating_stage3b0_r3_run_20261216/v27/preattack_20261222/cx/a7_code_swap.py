"""A7: the code folder is replaced (new tool version unpacked) while an arm of the older pin still computes.  The start record keeps
the pin of the start, the receipt hashes the files at the end."""
from common import *
import json
drvfile = ROOT / "scripts" / "coating_mpm_stage3b0_r3.py"
keep = drvfile.read_bytes()
with tempfile.TemporaryDirectory(dir=W / "out") as td:
    out = Path(td) / "out"
    def arm(sp, att):
        drvfile.write_bytes(keep + b"# a newer tool version, unpacked into the same code folder\n")
        return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
    try:
        with fake_arm(arm):
            drv._run_one_worker((SPEC["R9"], str(out), 1, None))
        at = out / AID["R9"] / "attempt_1"
        rr, rec = (json.loads((at / n).read_text()) for n in ("run_record.json", "arm_receipt.json"))
        print(VNAME, "pins equal:", rr["input_pin"] == rec["input_pin"], state(out, "R9"))
    finally:
        drvfile.write_bytes(keep)
