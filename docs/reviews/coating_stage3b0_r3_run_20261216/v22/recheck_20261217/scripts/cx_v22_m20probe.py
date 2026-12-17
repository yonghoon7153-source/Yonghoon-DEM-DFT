"""M20 probe (v2.2 only): is a core_return record at a domain_exit_info SUB-path caught by anything other than the
sub-path part of _NON_FLOAT_RETURN_LEAF_RE?  The regex is patched IN THIS PROCESS ONLY (no file changed)."""
import re
from _common import T, drv, short, emit, VER

nf, make_receipt, classify = T.nf, T.make_receipt, T.classify
orig = drv._NON_FLOAT_RETURN_LEAF_RE
cases = {
    "exit_null_record_domain_exit_info.phase": (None, "domain_exit_info.phase"),
    "exit_null_record_domain_exit_info[0]": (None, "domain_exit_info[0]"),
}


def with_exit(c):
    c["domain_exit_info"] = {"phase": "RELEASE", "step": 12345, "disk_ids": [3]}


for label, (mut, path) in cases.items():
    for tag, rx in (("v22", orig), ("M20", (re.compile(r"domain_exit_info"),) + tuple(orig[1:]))):
        drv._NON_FLOAT_RETURN_LEAF_RE = rx
        rec = make_receipt(drv, "R7", extra_records=[nf(path)])
        emit(f"{label}:{tag}", short(classify(drv, "R7", rec)))
for path in ("domain_exit_info.phase", "domain_exit_info.step"):
    for tag, rx in (("v22", orig), ("M20", (re.compile(r"domain_exit_info"),) + tuple(orig[1:]))):
        drv._NON_FLOAT_RETURN_LEAF_RE = rx
        try:
            rec = make_receipt(drv, "R7", core_mut=with_exit, extra_records=[nf(path)])
            emit(f"exit_dict_record_{path}:{tag}", short(classify(drv, "R7", rec)))
        except Exception as e:   # make_receipt may refuse an exit dict the r2 verifier does not reproduce
            emit(f"exit_dict_record_{path}:{tag}", {"error": f"{type(e).__name__}: {e}"[:200]})
drv._NON_FLOAT_RETURN_LEAF_RE = orig
