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
    r1 = {"R9": [t.TestR3V291Start._limit(drv)]}            # the first attempt ended by its own wall limit: one rerun is allowed
    for which in ("the first mkdir of the attempt folder by the writer", "control: no error"):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            t._v2_write(drv, out, r1)
            at = out / sp["arm_id"] / "attempt_2"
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
                res = drv._run_one_worker((sp, str(out), 2, None))[1]
            there = at.exists()
            for do in late:
                do()
            print(f"== {which}")
            print("   the worker returned", res, "| computed:", ran)
            for ln in log.getvalue().strip().splitlines():
                print("   log:", ln[:330])
            print("   attempt_2 when the worker had ended:", there, "| after the late mkdir:", at.is_dir(), sorted(x.name for x in at.iterdir()) if at.is_dir() else "")
            with mock.patch.object(drv, "env_record", lambda e=drv.env_record(): dict(e)):
                inp = drv.load_out(out)
                fin = drv.resolve_suite(inp, accounting={})["per_arm"][sp["arm_id"]]
                print("   evaluator:", fin["class"], (fin.get("tech_reasons") or [])[:3], "next:", fin.get("next_action"), "| rerun:", drv.rerun_allowed(inp, sp["arm_id"], accounting={}))
            with t._v27_arm(drv, make, job="700002"), contextlib.redirect_stdout(log):
                print("   the next worker of attempt 2:", drv._run_one_worker((sp, str(out), 2, None))[1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
