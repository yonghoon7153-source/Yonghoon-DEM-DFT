"""F1: the one request of a worker that names the attempt folder itself and is not looked for when a start is undone.

_atomic_write_bytes makes the folder of what it writes first (path.parent.mkdir(parents=True, exist_ok=True)); for the attempt's own records
that is attempt_<n>.  The folder is there, so an error of that system call is swallowed by pathlib (exist_ok, is_dir) and nobody hears of
it.  If the request is done late all the same ('a request may still be done after its error', _undo_start), and the start fails for ANOTHER
reason and is undone, an empty folder without an owner's mark stands under the attempt's name afterwards.  So: two errors, and a request
that is overtaken by later ones.  (My first version of this script raised the error from Path.mkdir itself; one error seemed enough then.
That was wrong: pathlib would have swallowed it.)

    python3 f1_late_mkdir.py --tree new | old
"""
from __future__ import annotations

import argparse
import contextlib
import errno
import io
import os
import pathlib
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
    for which, second in (("one error: the mkdir is late", False), ("two errors: the mkdir is late, and the first record is refused", True)):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            t._v2_write(drv, out, {"R9": [t.TestR3V291Start._limit(drv)]})
            at = out / sp["arm_id"] / "attempt_2"
            real, real_replace, late, hit = os.mkdir, os.replace, [], []

            def mkdir(p, *x, **kw):
                if Path(p) == at and at.is_dir() and not hit:      # the writer's: the folder is there already
                    hit.append(1)
                    late.append(lambda: real(p, *x, **kw))
                    raise OSError(errno.ETIMEDOUT, "synthetic: the answer did not come")
                return real(p, *x, **kw)

            def replace(x, y, *r, **kw):
                if second and Path(y) == at / drv.RUN_RECORD_NAME:
                    raise OSError(errno.ENOSPC, "synthetic")
                return real_replace(x, y, *r, **kw)
            ran = []

            def make(spec, att):
                ran.append(att)
                return t.make_receipt(drv, spec["tag"], vals=t.s202_values()[spec["tag"]], attempt=att)
            log = io.StringIO()
            with contextlib.ExitStack() as st:
                st.enter_context(t._v27_arm(drv, make, job="700001"))
                st.enter_context(mock.patch.object(os, "mkdir", mkdir))
                if hasattr(pathlib, "_NormalAccessor"):
                    st.enter_context(mock.patch.object(pathlib._NormalAccessor, "mkdir", staticmethod(mkdir)))
                st.enter_context(mock.patch.object(os, "replace", replace))
                st.enter_context(contextlib.redirect_stdout(log))
                res = drv._run_one_worker((sp, str(out), 2, None))[1]
            there = at.exists()
            ask = lambda: {k: v for k, v in drv.rerun_allowed(drv.load_out(out), sp["arm_id"], accounting={}).items() if k in ("allowed", "reason")}  # noqa: E731
            before = ask()
            for do in late:
                with contextlib.suppress(FileExistsError):
                    do()
            print(f"== {which}\n   the worker returned {res} | computed: {ran}")
            for ln in log.getvalue().strip().splitlines():
                print("   log:", ln[:330])
            print("   attempt_2 when the worker had ended:", there, "| after the late mkdir:", at.is_dir(), sorted(x.name for x in at.iterdir()) if at.is_dir() else "")
            print("   may the arm run again?  before the late mkdir:", before, "| after it:", ask())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
