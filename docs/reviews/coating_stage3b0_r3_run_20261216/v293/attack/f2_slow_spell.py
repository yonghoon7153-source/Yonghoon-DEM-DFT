"""F2 as a story of its own, without the step explorer.  The file server is slow for a moment: the call that puts the attempt folder under its
name (v2.9.3: the rename of the worker's own folder; v2.9.2: mkdir) and the next two changing requests of the same worker report a
time-out, and the server does all three afterwards, in the order in which it got them.  Looking at files goes on as usual.

Shown: what the worker's log says, what stands there when the server is through, whether the arm may run again.  Stand-in arm function.

    python3 f2_slow_spell.py --tree new | old [--late 3]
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
    ap.add_argument("--late", type=int, default=3)
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    sp = drv.spec_by_tag()["R9"]
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        t._v2_write(drv, out, {"R9": [t.TestR3V291Start._limit(drv)]})
        at = out / sp["arm_id"] / "attempt_2"
        queue: list = []
        begun = []

        def slow(name, real, is_first=lambda *x, **kw: False, short=lambda p: Path(p).name.split(".own.")[0][:28]):
            def call(*x, **kw):
                if is_first(*x, **kw):
                    begun.append(1)
                if begun and len(begun) <= a.late:
                    if not is_first(*x, **kw):
                        begun.append(1)
                    queue.append((f"{name} {' -> '.join(short(p) for p in x[:2] if isinstance(p, (str, Path)))}", lambda: real(*x, **kw)))
                    if len(queue) == a.late:
                        begun.extend([1] * a.late)       # the spell is over: the next request is answered in time
                    raise OSError(errno.ETIMEDOUT, "synthetic: no answer in time")
                return real(*x, **kw)
            return call
        ran, log = [], io.StringIO()

        def make(spec, att):
            ran.append(att)
            return t.make_receipt(drv, spec["tag"], vals=t.s202_values()[spec["tag"]], attempt=att)
        with contextlib.ExitStack() as st:
            st.enter_context(t._v27_arm(drv, make, job="700001"))
            st.enter_context(mock.patch.object(os, "rename", slow("rename", os.rename, lambda x, y, **kw: Path(y) == at)))
            st.enter_context(mock.patch.object(Path, "mkdir", slow("mkdir", Path.mkdir, lambda self, *x, **kw: self == at and not kw.get("exist_ok"))))
            for n in ("unlink", "rmdir"):
                st.enter_context(mock.patch.object(Path, n, slow(n, getattr(Path, n))))
            st.enter_context(contextlib.redirect_stdout(log))
            res = drv._run_one_worker((sp, str(out), 2, None))[1]
        print(f"tree={a.tree}: the worker returned {res}, computed {ran}")
        for ln in log.getvalue().strip().splitlines():
            print("   log:", ln[:320])
        for what, do in queue:
            try:
                do()
                print("   the server does it now:", what)
            except OSError as exc:
                print(f"   the server refuses it now ({errno.errorcode[exc.errno]}):", what)
        ask = {k: v for k, v in drv.rerun_allowed(drv.load_out(out), sp["arm_id"], accounting={}).items() if k in ("allowed", "reason")}
        print("   under the attempt's name now:", sorted(x.name for x in at.iterdir()) if at.is_dir() else "nothing", "| may the arm run again:", ask)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
