"""B9: the results folder is a link to another file system than the run folder ('out_dir is inside run_dir' holds for its name).  Before, a round
of answers was collected in the results folder and took its name there in one step; now it is collected in the command's folder in the run
folder, so 'mv' has to copy.  Several status calls at once, many times; and one of them looked at from outside while it renames.

    python3 b9_other_fs.py --tree new | old
"""
from __future__ import annotations

import argparse
import collections
import os
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

import common
from b_lib import Site


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--rounds", type=int, default=40)
    ap.add_argument("--same", action="store_true", help="control: the results folder is an ordinary folder")
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    s = Site(t, drv, t._v28_cut(drv, ["R1"], env=drv.env_record()), states={"999123": "TIMEOUT"})
    other = None
    if not a.same:
        other = Path(tempfile.mkdtemp(prefix="atkb9_", dir=os.environ["COAT_ATK_WORK"]))
        shutil.copytree(s.out, other / "out")
        shutil.rmtree(s.out)
        s.out.symlink_to(other / "out")
        assert os.stat(s.out).st_dev != os.stat(s.run).st_dev
    acc = s.out / "job_accounting.txt"
    tally: collections.Counter = collections.Counter()
    stop, seen = [False], collections.Counter()

    def look():
        while not stop[0]:
            try:
                b = acc.read_bytes()
                seen["whole" if b == b"999123 TIMEOUT\n" else "empty" if not b else "another text"] += 1
            except FileNotFoundError:
                seen["not there"] += 1
    env = dict(s.env)
    for i in range(a.rounds):
        # the state changes from round to round, so that the file is replaced every time
        acc.write_text("999123 PENDING\n" if i % 2 else "", encoding="utf-8")
        th = threading.Thread(target=look)
        stop[0] = False
        th.start()
        ps = [subprocess.Popen(["bash", str(t.RUNNER), "status"], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(4)]
        out = [p.communicate(timeout=120) for p in ps]
        stop[0] = True
        th.join()
        end = acc.read_text() if acc.exists() else None
        tally["in the end: " + ("the answer" if end == "999123 TIMEOUT\n" else "no file" if end is None else repr(end))] += 1
        for p, (_o, e) in zip(ps, out):
            tally[f"status rc={p.returncode}"] += 1
            if e.strip():
                tally["stderr: " + e.strip().splitlines()[0].split("/")[0][:60] + " ... " + e.strip().splitlines()[0].rsplit(":", 1)[-1][:40]] += 1
        assert not [x for x in s.false_lines() if x[1].split()[-1] not in ("PENDING",)], s.false_lines()
        time.sleep(0.01)
    print(f"tree={a.tree} results {'in the run folder' if a.same else 'on another file system'} rounds={a.rounds} of 4 status calls: {dict(sorted(tally.items()))}")
    print(f"      what a reader saw meanwhile: {dict(sorted(seen.items()))}")
    s.close()
    if other:
        shutil.rmtree(other, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
