"""B1: two commands at once with the same process number.  One of them (A) is stopped before its k-th simple command, the other (B)
goes its whole way, A goes on.  k = every place of A (loops cut short), or every n-th of them.

    python3 b1_pairs.py --tree new --pair p101_status_rerun --every 1

Must hold: every line of every accounting text in the run folder is a true answer for its job; the evaluator's refusal stands
(p101: the launch FAILED, so R1 may not run again); an allowed attempt is submitted once; nothing is left behind.
"""
from __future__ import annotations

import argparse
import collections
import time

import common
from b_lib import Site, pick


def p101(t, drv) -> Site:
    """The launch FAILED: R1 has its start record only, R2 ... R8 are done, R9 never started and got its first run later, which is
    over by TIMEOUT."""
    s = Site(t, drv, {**t._v28_done(drv, t.TAGS[1:8]), **t._v28_cut(drv, ["R1"], env=drv.env_record())}, states={"999123": "FAILED"})
    p = s.sh("rerun", "--arm", drv.spec_by_tag()["R9"]["arm_id"], *t._V28_GO)
    assert p.returncode == 0, p.stdout[-600:]
    (s.d / "queue_700001").unlink()
    assert t._v28_job(drv, s.slurm, "700001")[0] == 0
    s.slurm.over("700001", "TIMEOUT")
    s.truth["700001"] = {"TIMEOUT"}
    return s


def kind(t, drv, n: int) -> Site:
    label, suite, _cmd = t._v29_kinds(drv)[n]
    return Site(t, drv, suite, launch=None if suite is None else "999123", states={} if suite is None else {"999123": "TIMEOUT"})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--pair", required=True)
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--from-step", type=int, default=0)
    ap.add_argument("--seconds", type=float, default=1e9)
    ap.add_argument("--show", type=int, default=2)
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    r1 = drv.spec_by_tag()["R1"]["arm_id"]
    again = ("rerun", "--arm", r1, *t._V28_GO)
    kinds = {n: t._v29_kinds(drv)[n][2] for n in range(3)}
    sites = {"p101": lambda: p101(t, drv), "launch": lambda: kind(t, drv, 0), "one": lambda: kind(t, drv, 1), "nine": lambda: kind(t, drv, 2)}
    pairs = {
        # name: (folder, A, B, submissions wanted in the end)
        "p101_status_rerun": ("p101", ("status",), again, ["700001"]),
        "p101_rerun_status": ("p101", again, ("status",), ["700001"]),
        "p101_rerun_rerun": ("p101", again, again, ["700001"]),
        "one_status_rerun": ("one", ("status",), kinds[1], ["700001"]),
        "one_rerun_status": ("one", kinds[1], ("status",), ["700001"]),
        "one_rerun_rerun": ("one", kinds[1], kinds[1], ["700001"]),
        "nine_env_env": ("nine", kinds[2], kinds[2], ["700001"]),
        "nine_env_status": ("nine", kinds[2], ("status",), ["700001"]),
        "launch_start_start": ("launch", kinds[0], kinds[0], ["700001"]),
        "launch_start_status": ("launch", kinds[0], ("status",), ["700001"]),
        "one_status_status": ("one", ("status",), ("status",), []),
        "one_release_rerun": ("one", ("release",), kinds[1], ["700001"]),
    }
    where, A, B, want = pairs[a.pair]
    s = sites[where]()
    tally: collections.Counter = collections.Counter()
    shown: collections.Counter = collections.Counter()
    t0 = time.time()
    try:
        s.keep()
        steps = s.steps(*A)
        base = s.last
        text = {n: (line, depth, cmd) for n, line, depth, cmd in steps}
        places = [k for k in pick(steps) if k > a.from_step][::a.every]
        print(f"tree={a.tree} pair={a.pair}: A alone rc={base.returncode}, {len(steps)} simple commands, {len(places)} places tried", flush=True)
        done = 0
        for k in places:
            if time.time() - t0 > a.seconds:
                break
            s.back()
            got = {}

            def act():
                p = s.sh(*B)
                got["b"], got["said_b"] = p.returncode, p.stdout + p.stderr
            rc, said, stopped = s.at(k, A, act)
            done += 1
            bad = []
            if s.false_lines():
                bad.append(("FALSE_STATE", s.false_lines()))
            if s.slurm.submitted() != want:
                bad.append(("SUBMISSIONS", (s.slurm.submitted(), "wanted", want)))
            if s.left():
                bad.append(("LEFT", s.left()))
            tally[f"rc A={rc} B={got['b']}"] += 1
            for b, why in bad:
                tally[b] += 1
                if shown[b] < a.show:
                    shown[b] += 1
                    print(f"-- {b} with A stopped at step {k} (line {text[k][0]}: {text[k][2][:110]}): {why}")
                    print("     A said:", said.strip().splitlines()[-2:])
                    print("     B said:", got["said_b"].strip().splitlines()[-2:], flush=True)
        print(f"tree={a.tree} pair={a.pair} places={done} seconds={time.time() - t0:.0f} {dict(sorted(tally.items()))}", flush=True)
    finally:
        s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
