"""F1: a request of this worker that can still reach the attempt's name after it was given back.

_atomic_write_bytes makes the folder of what it writes first (path.parent.mkdir(parents=True, exist_ok=True)).  For the attempt's own
records that is the attempt folder itself, right after the rename and again before every record.  One such mkdir reports an error and is
done later (the model of _undo_start: 'a request may still be done after its error').  The worker undoes its start, gives the name back,
says that nothing was computed - and then the mkdir is done: an empty folder without an owner's mark stands under the attempt's name.

Shown: what the worker says, what stands there, what the evaluator says about the arm afterwards.  Stand-in arm function.

    python3 f1_late_mkdir.py --tree new | old
"""
from __future__ import annotations

import argparse
import contextlib
import errno
import io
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
    done8 = {x: [t._v2_att(drv, x, 1, vals=t.s202_values(), env=drv.env_record())] for x in t.TAGS if x != "R9"}
    for atts in done8.values():
        atts[0]["run_record"]["job_id"] = "700001"
    for which, n, first in (("rerun: the first attempt ended by its own wall limit", 2, {"R9": [t.TestR3V291Start._limit(drv)]}),
                            ("launch: the other eight arms finish, the job ends COMPLETED", 1, done8),
                            ("control: rerun, no error", 2, {"R9": [t.TestR3V291Start._limit(drv)]})):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            t._v2_write(drv, out, first)
            at = out / sp["arm_id"] / f"attempt_{n}"
            real, late, hit = Path.mkdir, [], []

            def mkdir(self, *x, **kw):
                # the writer's mkdir has exist_ok; the previous version's own mkdir of the folder has not
                if self == at and kw.get("exist_ok") and not hit and not which.startswith("control"):
                    hit.append(1)
                    late.append(lambda: real(self, *x, **kw))
                    raise OSError(errno.ETIMEDOUT, "synthetic: the server's answer did not come")
                return real(self, *x, **kw)
            ran = []

            def make(spec, att):
                ran.append(att)
                return t.make_receipt(drv, spec["tag"], vals=t.s202_values()[spec["tag"]], attempt=att)
            log = io.StringIO()
            with t._v27_arm(drv, make, job="700001"), mock.patch.object(Path, "mkdir", mkdir), contextlib.redirect_stdout(log):
                res = drv._run_one_worker((sp, str(out), n, None))[1]
            there = at.exists()
            ask = lambda: {k: v for k, v in drv.rerun_allowed(drv.load_out(out), sp["arm_id"], accounting={"700001": "COMPLETED"}).items() if k != "guide"}  # noqa: E731
            before = ask()
            for do in late:
                do()
            print(f"== {which}")
            print("   the worker returned", res, "| computed:", ran)
            for ln in log.getvalue().strip().splitlines():
                print("   log:", ln[:330])
            print(f"   attempt_{n} when the worker had ended:", there, "| after the late mkdir:", at.is_dir(), sorted(x.name for x in at.iterdir()) if at.is_dir() else "")
            print("   may the arm run again?  before the late mkdir:", before, "| after it:", ask())
            with t._v27_arm(drv, make, job="700002"), contextlib.redirect_stdout(log):
                print(f"   the next worker of attempt {n}:", drv._run_one_worker((sp, str(out), n, None))[1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
