#!/usr/bin/env python3
"""A disk that is really full under the r3 worker (DEVELOPMENT_DATA_ONLY; a stand-in arm function, no arm is computed).

Run from the root of a tree that has the v2.7 test file (its helpers are used), as root, in a private mount name space:

    unshare -m python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/full_disk.py <empty folder>

A 512 KB tmpfs is mounted on <empty folder>.  Another writer fills it to the last byte at the given moment.  Printed: how the
worker ended, the files of the attempt, the class of the arm without and with the job's accounting state, and whether the
evaluator allows a rerun."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
import os  # noqa: E402

import scripts.test_coating_mpm_stage3b0_r3 as T  # noqa: E402

DRV = T._drv()
SPEC = DRV.spec_by_tag()["R4"]


def fill(p: Path) -> None:
    """Every free byte of the file system goes into one file."""
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_APPEND)
    for n in (4096, 256, 1):
        try:
            while True:
                os.write(fd, os.urandom(n))
        except OSError:
            pass
    os.close(fd)


def run(mnt: Path, label: str, *, at_start: bool = False, reserve: int | None = None) -> None:
    subprocess.run(["mount", "-t", "tmpfs", "-o", "size=512k", "tmpfs", str(mnt)], check=True)
    try:
        out = mnt / "out"
        out.mkdir()

        def arm(sp, att):
            rec = T.make_receipt(DRV, sp["tag"], vals=T.s202_values()[sp["tag"]], attempt=att)
            fill(mnt / "other_writer.bin")
            return rec

        def work():
            if at_start:
                fill(mnt / "other_writer.bin")
            if reserve is not None:
                DRV.WRITE_RESERVE_BYTES = reserve
            with T._v27_arm(DRV, arm):
                DRV._run_one_worker((SPEC, str(out), 1, None))
        code = T._v27_child(work)
        files = sorted(p.relative_to(out).as_posix().replace(SPEC["arm_id"], "<R4>") + f" {p.stat().st_size} B"
                       for p in out.rglob("*") if p.is_file())
        free = os.statvfs(mnt)
        print(f"== {label}")
        print(f"   worker {'came to its end' if code == 0 else 'stopped by an exception'} · free bytes now {free.f_bavail * free.f_bsize}")
        print(f"   files: {files}")
        for name, acc in (("no accounting state", None), ("COMPLETED", {T._V27_JOB: "COMPLETED"}), ("TIMEOUT", {T._V27_JOB: "TIMEOUT"})):
            if not files:
                print("   no attempt on disk")
                break
            st = T._v27_state(DRV, out, "R4", acc)
            print(f"   {name}: class {st['cls']} · cause {st['cause']} · next {st['next']} · rerun {st['rerun']} · {st['reasons']}")
    finally:
        subprocess.run(["umount", str(mnt)], check=True)


def main() -> int:
    mnt = Path(sys.argv[1]).resolve()
    print(f"tool sha256 {T._sha256(Path(DRV.__file__))[:16]} · RUN_RECORD_SCHEMA {DRV.RUN_RECORD_SCHEMA}")
    run(mnt, "the disk is filled while the arm runs")
    run(mnt, "the disk is filled while the arm runs, only 8 KB held back", reserve=8192)
    run(mnt, "the disk is filled while the arm runs, nothing held back (as if the space given back were taken by another writer)", reserve=0)
    run(mnt, "the disk is full before the start", at_start=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
