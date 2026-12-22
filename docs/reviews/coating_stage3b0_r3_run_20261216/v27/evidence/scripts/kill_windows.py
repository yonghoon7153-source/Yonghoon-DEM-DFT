#!/usr/bin/env python3
"""What the r3 worker leaves when it is cut dead at every rename it makes, and how the evaluator reads it
(DEVELOPMENT_DATA_ONLY; a stand-in arm function, no arm is computed).

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/kill_windows.py

Run from the root of a tree that has the v2.7 test file (its helpers are used); os._exit in a forked child = no clean-up, as
SIGKILL.  One line per cut: files, class with the job's accounting state TIMEOUT / COMPLETED / unknown."""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
import os  # noqa: E402
from unittest import mock  # noqa: E402

import scripts.test_coating_mpm_stage3b0_r3 as T  # noqa: E402

DRV = T._drv()
SPEC = DRV.spec_by_tag()["R4"]


def main() -> int:
    print(f"tool sha256 {T._sha256(Path(DRV.__file__))[:16]}")
    for k in range(1, 40):
        code = 0
        for when in ("before", "after"):
            with tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"

                def work():
                    with T._v27_arm(DRV), mock.patch.object(os, "replace", T._v27_at_replace(k, when, lambda: os._exit(9))):
                        DRV._run_one_worker((SPEC, str(out), 1, None))
                code = T._v27_child(work)
                files = sorted(p.relative_to(out / SPEC["arm_id"]).as_posix() for p in (out / SPEC["arm_id"]).rglob("*")
                               if p.is_file() and not p.name.startswith("."))
                cells = []
                for name in ("TIMEOUT", "COMPLETED", None):
                    st = T._v27_state(DRV, out, "R4", {T._V27_JOB: name} if name else None)
                    cells.append(f"{name or 'unknown'}: {st['cls']} {st['next'] or ''} {','.join(st['reasons'][:1])}".strip())
                print(f"cut {when} rename {k} (exit {code}) · {files or 'no file'} · cause {st['cause']} · " + " | ".join(cells))
        if code == 0:
            break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
