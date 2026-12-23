"""C2: no file that the submitting command writes can be longer than N bytes (RLIMIT_FSIZE, its signal ignored: the write is short, the next
one fails) - the batch file, the answers, the job number, the lock's note, each cut at N.  Then the limit is gone and a person goes on.
Must hold: whatever went to sbatch is whole; no state or number that is only the beginning of the true one counts; in the end one
job computes and the set passes.

    python3 c2_short.py --tree new --kind one --step 25
"""
from __future__ import annotations

import argparse
import collections
import resource
import signal
import subprocess

import common
from b1_pairs import kind


def counted(s) -> list:
    """The false lines that somebody would count: a line that was cut inside the number or the state names no state (the tool's reader and
    the runner compare whole words) - it is shown apart."""
    return [x for x in s.false_lines() if x[1].split()[-1] in (*s.drv.JOB_END_STATES, "RUNNING", "PENDING", "REQUEUED", "SUSPENDED", "COMPLETING")]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--kind", choices=("launch", "one", "nine"), default="one")
    ap.add_argument("--step", type=int, default=25)
    ap.add_argument("--upto", type=int, default=1300)
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    n = {"launch": 0, "one": 1, "nine": 2}[a.kind]
    cmd = t._v29_kinds(drv)[n][2]
    s = kind(t, drv, n)
    s.keep()
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    tally: collections.Counter = collections.Counter()
    small = list(range(0, 30)) if a.kind == "one" else [3, 7]
    for lim in sorted(set(small + list(range(0, a.upto, a.step)))):
        s.back()
        p = subprocess.run(s.argv(cmd), env=s.env, capture_output=True, text=True, timeout=300, restore_signals=False,
                           preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (lim, lim)))
        sub = s.slurm.submitted()
        bad = []
        for j in sub:
            txt = s.slurm.script(j)
            # the stand-in sbatch copies under the same limit: what counts is the file it was given
            given = [f for f in s.run.glob("*.sbatch")]
            whole = [f for f in given if f.read_text(encoding="utf-8").endswith(" --line-end\n")]
            if len(whole) != len(given):
                bad.append("CUT_FILE_SUBMITTED")
        if counted(s):
            bad.append(f"FALSE_STATE {counted(s)}")
        if s.false_lines():
            tally["(a cut accounting line that names no state was stored)"] += 1
        for m in s.run.glob("*jobid*"):
            if m.is_file() and m.read_text(encoding="utf-8").strip() not in ("999123", "700001", ""):
                bad.append(f"NUMBER {m.name} {m.read_text(encoding='utf-8')!r}")
        last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
        tally[f"rc={p.returncode} jobs={len(sub)} {last[:60]}"] += 1
        q = s.sh("status")
        if counted(s):
            bad.append(f"FALSE_STATE_AFTER {counted(s)}")
        if not sub:
            for _ in range(2):
                if (s.run / ".s3r3_submitting").exists():
                    s.sh("release", other=True)
                q = s.sh(*cmd)
                if q.returncode == 0:
                    break
            if s.slurm.submitted() != ["700001"]:
                bad.append(f"NOT_AGAIN {q.stdout[-300:]}")
        for b in bad:
            tally[f"BAD {b[:200]} at limit {lim}"] += 1
    print(f"tree={a.tree} kind={a.kind}")
    for k, v in sorted(tally.items()):
        print(f"  {v:4d}  {k}")
    s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
