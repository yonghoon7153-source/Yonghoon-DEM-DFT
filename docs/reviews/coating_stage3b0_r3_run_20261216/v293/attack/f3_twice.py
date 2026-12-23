"""F3: the last request of an undo is done a second time, after its good answer (a file server that has no memory of what it has answered -
after a take-over, or an old transport without a reply cache - gets a second copy of the request late).  Worker A's start cannot be
recorded and is undone; worker C makes the attempt and finishes it; then the second copy of A's last request arrives.
v2.9.3: that request is a rename of the attempt folder, whatever is in it.  Before: the removal of an empty folder.

    python3 f3_twice.py --tree new | old
"""
from __future__ import annotations

import argparse
import contextlib
import errno
import io
import os
import tempfile
from pathlib import Path
from unittest import mock

import common


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    sp = drv.spec_by_tag()["R9"]
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        t._v2_write(drv, out, {"R9": [t.TestR3V291Start._limit(drv)]})
        arm = out / sp["arm_id"]
        at = arm / "attempt_2"
        last, ran = [], []
        real_rename, real_replace, real_rmdir = os.rename, os.replace, os.rmdir

        def rename(x, y, *r, **kw):
            real_rename(x, y, *r, **kw)
            if Path(x) == at:
                last.append(("rename attempt_2 -> " + Path(y).name[:19] + "...", lambda: real_rename(x, y)))

        def rmdir(p, *r, **kw):
            res = real_rmdir(p, *r, **kw)
            if Path(str(p)).name == "attempt_2":
                last.append(("rmdir attempt_2", lambda: real_rmdir(at)))
            return res

        def replace(x, y, *r, **kw):
            if os.environ.get("SLURM_JOB_ID") == "700001" and str(y).endswith(drv.RUN_RECORD_NAME):
                raise OSError(errno.EIO, "synthetic")
            return real_replace(x, y, *r, **kw)

        def make(spec, att):
            ran.append(os.environ["SLURM_JOB_ID"])
            return t.make_receipt(drv, spec["tag"], vals=t.s202_values()[spec["tag"]], attempt=att)

        def work(job):
            log = io.StringIO()
            with t._v27_arm(drv, make, job=job), contextlib.redirect_stdout(log), mock.patch.object(os, "rename", rename), \
                    mock.patch.object(os, "rmdir", rmdir), mock.patch.object(os, "replace", replace):
                return drv._run_one_worker((sp, str(out), 2, None))[1]

        def says():
            fin = drv.resolve_suite(drv.load_out(out), accounting={})["per_arm"][sp["arm_id"]]
            return fin["class"], (fin.get("tech_reasons") or [])[:2], sorted(p.name[:22] for p in arm.iterdir() if "attempt_2" in p.name)
        print("A:", work("700001"), "| its last request:", last[-1][0] if last else "-")
        print("C:", work("700002"), "| computed by", ran, "| the arm is", says())
        what, again = last[0]
        try:
            again()
            print(f"the second copy of '{what}': done")
        except OSError as exc:
            print(f"the second copy of '{what}': refused ({errno.errorcode[exc.errno]})")
        print("afterwards the arm is", says())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
