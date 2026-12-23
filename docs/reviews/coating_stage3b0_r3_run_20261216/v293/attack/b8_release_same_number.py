"""B8: the process number once more.  A submitting command is gone for good right before it asks sbatch; its note names its process number.
'release' looks whether that command is still at work (ps -p <number>) - from a login node on which 'release' itself has that number
(every command is number 2 in a PID namespace of its own here), and from one on which it has another.

    python3 b8_release_same_number.py --tree new | old
"""
from __future__ import annotations

import argparse

import common
from b1_pairs import kind


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    cmd = t._v29_kinds(drv)[1][2]
    s = kind(t, drv, 1)
    s.keep()
    k = next(n for n, _line, _d, text in s.steps(*cmd) if "sbatch --parsable" in text)
    s.back()
    s.at(k, cmd, lambda: None, gone=True)
    print(f"tree={a.tree}: rerun is gone before step {k} (sbatch); submitted: {s.slurm.submitted()}")
    for who, other in (("release, its own number is the noted one", False), ("the same again", False), ("release with another number", True)):
        p = s.sh("release", other=other)
        print(f"   {who}: rc={p.returncode} {p.stdout.strip().splitlines()[-1][:150]}")
    s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
