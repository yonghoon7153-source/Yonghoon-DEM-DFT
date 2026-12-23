"""B3: the run folder is a file system of its own (tmpfs in a mount namespace) with room for only a few more pages or a few more names.  A
submitting command is given; then there is room again and a person goes on as usual (status, release when the lock stays, the same
command).  Must hold: a batch file that was submitted is whole; in the end one job computes the attempt and the set passes; a command
that ended with rc 0 has submitted; 'nothing was submitted' is true when it is said.

    python3 b3_full.py --tree new --kind one
"""
from __future__ import annotations

import argparse
import collections
import os
import re
import shutil
import subprocess
import sys

import common
from b1_pairs import kind


def main() -> int:
    if os.environ.get("ATK_NS") != "1":
        os.environ["ATK_NS"] = "1"
        os.execvp("unshare", ["unshare", "-m", sys.executable, "-B", *sys.argv])
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--kind", choices=("launch", "one", "nine"), default="one")
    ap.add_argument("--pages", type=int, default=10)
    ap.add_argument("--names", type=int, default=12)
    ap.add_argument("--show", type=int, default=3)
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    n = {"launch": 0, "one": 1, "nine": 2}[a.kind]
    cmd = t._v29_kinds(drv)[n][2]
    s = kind(t, drv, n)
    s.keep()
    run = str(s.run)
    tally: collections.Counter = collections.Counter()
    shown: collections.Counter = collections.Counter()

    def limits(size: int, names: int) -> None:
        subprocess.run(["mount", "-o", f"remount,size={size},nr_inodes={names}", run], check=True)
    trials = [("pages", p) for p in range(a.pages + 1)] + [("names", i) for i in range(a.names + 1)]
    for what, free in trials:
        shutil.rmtree(s.root / "jobs")
        shutil.copytree(s.root / "keep_jobs", s.root / "jobs")
        subprocess.run(["mount", "-t", "tmpfs", "-o", "size=64m,nr_inodes=100000", "tmpfs", run], check=True)
        try:
            shutil.copytree(s.root / "keep_run", run, dirs_exist_ok=True)
            v = os.statvfs(run)
            used, used_i = v.f_blocks - v.f_bfree, v.f_files - v.f_ffree
            page = v.f_frsize
            limits((used + (free if what == "pages" else 1000)) * page, used_i + (free if what == "names" else 1000))
            p = s.sh(*cmd)
            first = (p.returncode, s.slurm.submitted())
            last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
            limits(64 << 20, 100000)
            bad = []
            if p.returncode == 0 and first[1] != ["700001"]:
                bad.append(("RC0_WITHOUT_JOB", first))
            if "nothing was submitted" in last and first[1]:
                bad.append(("SAID_NOTHING_SUBMITTED", (first, last)))
            for j in first[1]:
                txt = s.slurm.script(j)
                if a.tree == "new" and not txt.endswith(" --line-end\n") or not txt.startswith("#" + chr(33) + "/bin/bash\n") or txt.count("#SBATCH") != 11:
                    bad.append(("CUT_FILE_SUBMITTED", txt[-120:]))
            say = [(cmd[0], p.returncode)]
            q = s.sh("status")
            say.append(("status", q.returncode))
            if s.false_lines():
                bad.append(("FALSE_STATE", s.false_lines()))
            for _ in range(3):
                if (s.run / ".s3r3_submitting").exists():
                    q = s.sh("release", other=True)   # with the same number it would take itself for the command at work
                    say.append(("release", q.returncode))
                q = s.sh(*cmd)
                say.append((cmd[0], q.returncode))
                if q.returncode == 0 or re.search(r"already", q.stdout):
                    break
            sub = s.slurm.submitted()
            ran = []

            def make(sp, att):
                ran.append(sp["tag"])
                return t.make_receipt(drv, sp["tag"], vals=t.s202_values()[sp["tag"]], attempt=att)
            rcs = [t._v28_job(drv, s.slurm, j, make)[0] for j in sub]
            verdict = t._v28_verdict(drv, s.out)
            want = {"launch": 9, "one": 1, "nine": 9}[a.kind]
            if len(ran) != want or verdict != drv.VERDICT_PASS:
                bad.append(("END", (sub, rcs, len(ran), verdict)))
            left = [x for x in s.left()]
            if left:
                bad.append(("LEFT", left))
            print(f"free {what}={free:2d}: rc={first[0]} jobs={first[1]} then {say} -> {sub} computed={len(ran)} {verdict} | {last[:150]}{'' if not bad else '   <-- ' + str([b for b, _ in bad])}", flush=True)
            for b, why in bad:
                tally[b] += 1
                if shown[b] < a.show:
                    shown[b] += 1
                    print(f"   -- {b}: {why}", flush=True)
        finally:
            subprocess.run(["umount", run], check=True)
    print(f"tree={a.tree} kind={a.kind} trials={len(trials)} found={dict(tally)}")
    s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
