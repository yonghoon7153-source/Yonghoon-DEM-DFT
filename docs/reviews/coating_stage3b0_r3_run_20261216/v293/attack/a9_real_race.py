"""A9: no gate and no plan - real processes at the same time.  N 'jobs' (each a process that runs the tool's --run for all nine arms with nine
forked workers, attempt 1, a marker of its own, so that nothing but the attempt folders keeps them apart) are let go together; every
worker sleeps for a random moment round its storage requests, and some requests report an error (done or not done).  The arm function is a
stand-in that writes one line for every call.  Must hold in every round: no arm is computed twice; every arm that was computed is whole
(hash note, receipt, one job's records) and is the one of the job that computed it.

    python3 a9_real_race.py --tree new --rounds 60 --jobs 3 [--errors 0.02]
"""
from __future__ import annotations

import argparse
import collections
import errno
import io
import json
import os
import random
import shutil
import sys
import tempfile
import time
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import common


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--rounds", type=int, default=20)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--errors", type=float, default=0.0)
    ap.add_argument("--seconds", type=float, default=1e9)
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    vals = t.s202_values()
    canned = {x: t.make_receipt(drv, x, vals=vals[x], attempt=1) for x in t.TAGS}
    tally: collections.Counter = collections.Counter()
    t0 = time.time()
    done = 0
    for r in range(a.rounds):
        if time.time() - t0 > a.seconds:
            break
        done += 1
        root = Path(tempfile.mkdtemp(prefix="atkr_", dir="/dev/shm" if os.path.isdir("/dev/shm") else None))
        out, calls = root / "out", root / "calls"
        go = time.time() + 0.6
        pids = []
        for j in range(a.jobs):
            pid = os.fork()
            if pid == 0:
                code = 0
                try:
                    job = str(700001 + j)
                    real_rename, real_mkdir, real_replace = os.rename, Path.mkdir, os.replace

                    def shaky(fn, pick):
                        def f(*x, **kw):
                            rnd = random.Random(os.urandom(8))
                            if "attempt_1" not in str(x[pick]):
                                return fn(*x, **kw)
                            time.sleep(rnd.choice((0, 0, 0.0005, 0.002, 0.006)))
                            bad = rnd.random() < a.errors
                            if bad and rnd.random() < 0.5:
                                raise OSError(errno.EIO, "synthetic, not done")
                            res = fn(*x, **kw)
                            time.sleep(rnd.choice((0, 0, 0.0005, 0.002)))
                            if bad:
                                raise OSError(errno.EIO, "synthetic, done")
                            return res
                        return f

                    def make(sp, att):
                        with open(calls, "a", encoding="utf-8") as fh:
                            fh.write(f"{sp['arm_id']} {job}\n")
                        time.sleep(random.random() * 0.01)
                        return canned[sp["tag"]]
                    say = io.StringIO()
                    with t._v27_arm(drv, make, job=job), mock.patch.object(os, "rename", shaky(real_rename, 1)), mock.patch.object(Path, "mkdir", shaky(real_mkdir, 0)), \
                            mock.patch.object(os, "replace", shaky(real_replace, 1)), mock.patch.object(drv, "make_summary", lambda *x, **k: {}), \
                            mock.patch.object(drv, "START_WAIT_S", 0.0), redirect_stdout(say), redirect_stderr(say):
                        time.sleep(max(0.0, go - time.time()))
                        code = drv.main(["--run", "--mark", str(root / f"job_{j}.txt"), "--out", str(out), "--workers", "9", "--attempt", "1", "--arms", "all"] + (["--line-end"] if a.tree == "new" else []))
                    (root / f"rc_{j}").write_text(str(code))
                except BaseException as exc:  # noqa: BLE001
                    (root / f"rc_{j}").write_text(f"{type(exc).__name__}: {exc}")
                os._exit(0)
            pids.append(pid)
        for pid in pids:
            os.waitpid(pid, 0)
        did = collections.Counter(ln.split()[0] for ln in calls.read_text().splitlines()) if calls.exists() else {}
        by = {ln.split()[0]: ln.split()[1] for ln in calls.read_text().splitlines()} if calls.exists() else {}
        tally["arms computed once"] += sum(1 for v in did.values() if v == 1)
        tally["ARMS COMPUTED TWICE"] += sum(1 for v in did.values() if v > 1)
        inp = drv.load_out(out)
        for aid in by:
            atts = inp.get(aid) or []
            ok = len(atts) == 1 and not atts[0]["binding"]["faults"] and (atts[0]["run_record"] or {}).get("job_id") == by[aid]
            whole = ok and isinstance(atts[0]["receipt"], dict) and atts[0]["binding"]["closed"]
            tally["whole" if whole else "own records, an ending is missing (its own error)" if ok else "NOT WHOLE"] += 1
            if not ok and tally["NOT WHOLE"] <= 3:
                print("   not whole:", aid, by[aid], did[aid], [(x["binding"], (x["run_record"] or {}).get("job_id")) for x in atts], sorted(p.name for p in (out / aid).iterdir()))
        for aid, atts in inp.items():
            if aid not in by and atts:
                tally["name taken, nothing computed"] += 1
        for f in root.glob("rc_*"):
            tally[f"job ended with {f.read_text()[:60]}"] += 1
        shutil.rmtree(root, ignore_errors=True)
    print(f"tree={a.tree} rounds={done} jobs={a.jobs} errors={a.errors} seconds={time.time() - t0:.0f} {json.dumps(dict(sorted(tally.items())))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
