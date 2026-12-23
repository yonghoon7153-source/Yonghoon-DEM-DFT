"""B4 · B6 · B7: the command's own folder.
  B4  the run folder cannot be written by this user (another user asks for the status); mktemp is not there; mktemp prints nothing with rc 0;
      mktemp prints a path that is no folder: what status and a submitting command do, against the version before
  B6  another command's one-day cleaning takes the folder of a submitting command that is still at work (it was suspended for two days),
      at every place of that command where files are handled
  B7  what stays in the run folder after every command

    python3 b4_b6_folder.py --tree new
"""
from __future__ import annotations

import argparse
import collections
import os
import shutil
import subprocess
import time

import common
from b1_cross import HOT
from b1_pairs import kind


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--seconds", type=float, default=1e9)
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    cmd = t._v29_kinds(drv)[1][2]
    s = kind(t, drv, 1)
    s.keep()

    def line(p) -> str:
        return (p.stdout.strip().splitlines() or ["-"])[-1][:190].replace(str(s.run), "<run>")
    print("== B4")
    assert s.sh("status").returncode == 0
    s.root.chmod(0o755)
    mine = s.root / "r3_run_copy.sh"
    shutil.copy(t.RUNNER, mine)
    mine.chmod(0o755)
    for who, pre in (("another user", ["setpriv", "--reuid=65534", "--regid=65534", "--clear-groups"]), ("the owner", [])):
        p = subprocess.run([*pre, "bash", str(mine), "status"], env=dict(s.env, HOME="/", USER="tester"), capture_output=True, text=True)
        acc = s.out / "job_accounting.txt"
        print(f"   {who}, status: rc={p.returncode} {line(p)}\n      {len(p.stderr.splitlines())} lines on stderr; accounting now: {acc.read_text()!r}")
    # a mktemp that says nothing with rc 0 is not tried any more: CALL is empty then and the files go to the top of the file system
    for what, body in (("mktemp fails", "exit 1\n"), ("mktemp gives a path that is no folder", 'echo "/nowhere/x"\n'),
                       ("mktemp gives one and the same existing folder", f'mkdir -p "{s.run}/.s3r3_call.same"; echo "{s.run}/.s3r3_call.same"\n')):
        s.back()
        t._mkexe(s.slurm.fake.bin / "mktemp", body)
        p, q = s.sh("status"), s.sh(*cmd)
        acc = (s.out / "job_accounting.txt")
        print(f"   {what}: status rc={p.returncode} {line(p)[:80]} recorded={acc.read_text().split() if acc.exists() else '-'} | rerun rc={q.returncode} jobs={s.slurm.submitted()} {line(q)[:140]} | left {s.left()}")
        (s.slurm.fake.bin / "mktemp").unlink()
    print("== B7")
    for c in (("check",), ("status",), ("summary",), ("bundle-partial",), ("release",), ("nonsense",), cmd):
        s.back()
        before = {x.name for x in s.run.iterdir()}
        p = s.sh(*c)
        print(f"   {c[0]:15s} rc={p.returncode} new names in the run folder: {sorted({x.name for x in s.run.iterdir()} - before)}")
    if a.tree == "old":
        s.close()
        return 0
    print("== B6")
    s.back()
    steps = [(n, ln, tx) for n, ln, _d, tx in s.steps(*cmd) if HOT.search(tx)]
    tally: collections.Counter = collections.Counter()
    t0 = time.time()
    done = 0
    for n, ln, tx in steps[::a.every]:
        if time.time() - t0 > a.seconds:
            break
        s.back()
        done += 1

        def act():
            for f in s.run.glob(".s3r3_call.*"):
                os.utime(f, (time.time() - 2 * 86400,) * 2)
            s.sh("status", other=True)
        rc, said, _w = s.at(n, cmd, act)
        first = s.slurm.submitted()
        ok = not s.false_lines() and len(first) <= 1
        if (s.run / ".s3r3_submitting").exists():
            s.sh("release", other=True)
        q = s.sh(*cmd)
        ok = ok and s.slurm.submitted() == ["700001"] and not (s.run / ".s3r3_submitting").exists()
        for j in s.slurm.submitted():
            ok = ok and s.slurm.script(j).endswith(" --line-end\n")
        rcj = t._v28_job(drv, s.slurm, "700001")[0]
        ok = ok and rcj == 0 and t._v28_verdict(drv, s.out) == drv.VERDICT_PASS
        last = (said.strip().splitlines() or ["-"])[-1]
        tally[f"{'ok ' if ok else 'BAD'} rc={rc} jobs={len(first)} {last[:70]}"] += 1
        if not ok:
            print(f"   BAD at step {n} (line {ln}: {tx[:100]}): rc={rc} {last[:200]} then {line(q)}")
    print(f"   places={done} of {len(steps)}")
    for k, v in sorted(tally.items()):
        print(f"   {v:4d}  {k}")
    s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
