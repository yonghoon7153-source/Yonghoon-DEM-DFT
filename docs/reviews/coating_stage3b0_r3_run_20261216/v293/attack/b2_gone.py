"""B2: a submitting command is gone for good (its PID namespace ends: reboot, lost node) before its k-th simple command; then what a person
does next: status, the same command again, release when a STOP line names it, the same command again.  In the end the one job runs
(stand-in arms).  Must hold: no false accounting line; exactly one submission; its job computes and the set passes; no lock stays.

    python3 b2_gone.py --tree new --kind one --every 1
"""
from __future__ import annotations

import argparse
import collections
import time

import common
from b1_pairs import kind
from b_lib import pick


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--kind", choices=("launch", "one", "nine"), default="one")
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--from-line", type=int, default=0, help="only places from this line of the runner on")
    ap.add_argument("--seconds", type=float, default=1e9)
    ap.add_argument("--show", type=int, default=2)
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    n = {"launch": 0, "one": 1, "nine": 2}[a.kind]
    cmd = t._v29_kinds(drv)[n][2]
    s = kind(t, drv, n)
    tally: collections.Counter = collections.Counter()
    shown: collections.Counter = collections.Counter()
    t0 = time.time()
    try:
        s.keep()
        steps = s.steps(*cmd)
        assert s.last.returncode == 0, s.last.stdout[-500:]
        text = {k: (line, c) for k, line, _d, c in steps}
        # the submission begins where the command makes its own folder / takes the lock; before that it only looks
        places = [k for k in pick(steps) if text[k][0] >= a.from_line][a.offset::a.every]
        print(f"tree={a.tree} kind={a.kind}: {len(steps)} simple commands, {len(places)} places tried", flush=True)
        done = 0
        for k in places:
            if time.time() - t0 > a.seconds:
                break
            s.back()
            _rc, said, stopped = s.at(k, cmd, lambda: None, gone=True)
            if not stopped:
                tally["not reached"] += 1
                continue
            done += 1
            before = s.slurm.submitted()
            say = []
            p = s.sh("status")
            say.append(("status", p.returncode))
            lies = s.false_lines()
            for _ in range(3):
                p = s.sh(*cmd)
                say.append((cmd[0], p.returncode))
                if p.returncode == 0 or "already" in p.stdout or "job id is already recorded" in p.stdout:
                    break
                if (s.run / ".s3r3_submitting").exists():
                    q = s.sh("release", other=True)   # with the same number it would take itself for the command at work
                    say.append(("release", q.returncode))
                    if before:
                        break
            sub = s.slurm.submitted()
            bad = []
            if lies or s.false_lines():
                bad.append(("FALSE_STATE", lies or s.false_lines()))
            if sub != ["700001"]:
                bad.append(("SUBMISSIONS", sub))
            if (s.run / ".s3r3_submitting").exists():
                bad.append(("LOCK_STAYS", say))
            call = [x for x in s.left() if x.startswith(".s3r3_call")]
            if len(call) > 1:
                bad.append(("LEFT", call))
            tally[f"own folders left={len(call)}"] += 1
            if sub:
                rc, log = t._v28_job(drv, s.slurm, sub[-1])
                v = t._v28_verdict(drv, s.out)
                if (rc, v) != (0, drv.VERDICT_PASS):
                    bad.append(("JOB", (rc, v, log[-300:])))
            tally[" ".join(f"{c}:{r}" for c, r in say)] += 1
            for b, why in bad:
                tally[b] += 1
                if shown[b] < a.show:
                    shown[b] += 1
                    print(f"-- {b}: gone at step {k} (line {text[k][0]}: {text[k][1][:110]}): {why}; {say}")
                    print("     said:", said.strip().splitlines()[-2:], flush=True)
                    print("     last:", p.stdout.strip().splitlines()[-2:], flush=True)
        print(f"tree={a.tree} kind={a.kind} places={done} seconds={time.time() - t0:.0f} {dict(sorted(tally.items()))}", flush=True)
    finally:
        s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
