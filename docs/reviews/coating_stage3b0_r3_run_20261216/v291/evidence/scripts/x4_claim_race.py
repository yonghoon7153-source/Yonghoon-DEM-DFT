"""Many processes want the marker of one submission at the same moment: the tool's claim_submission with different job numbers and one runner's
record_submission (its own text, in bash).  Exactly one number may win, and only that job may go on.  Every answer about the marker takes up to
5 ms more, as on a network file system: what a process has read may be old when it acts.
argv: rounds [no_turn | not_first] - the two wrong ways the stress has to find: without the turn folder (the plan to the letter), and in the
turn but without making the marker first (the first version of this tool)."""
import h29, os, sys, tempfile, errno, re, subprocess, time, collections, random
from pathlib import Path
from unittest import mock
from h29 import T, drv
rounds, N, way = int(sys.argv[1]), 6, (sys.argv[2:] or ["as_written"])[0]
real_mkdir, real_touch, real_link = Path.mkdir, Path.touch, os.link
def mkdir(self, *a, **k): return None if way == "no_turn" and self.name.endswith(".turn") else real_mkdir(self, *a, **k)
def touch(self, *a, **k): return None if way == "not_first" else real_touch(self, *a, **k)
src = T.RUNNER.read_text(encoding="utf-8")
fns = "\n".join(re.search(rf"^{f}\(\) \{{\n.*?^\}}\n", src, re.S | re.M).group(0) for f in ("marker_number", "marker_turn", "record_submission"))
if way == "not_first":
    for line in ('( set -C; : > "$mark" ) 2>/dev/null\n', '[ -e "$mark" ] && '):
        assert fns.count(line) == 1, line
        fns = fns.replace(line, ":\n" if line.endswith("\n") else "")
for what in ("no marker", "a marker without a number", "no marker, no hard links", "a marker without a number, no hard links", "no marker, every second link fails"):
    tally = collections.Counter()
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        d = Path(td)
        if "no hard links" in what: T._mkexe(d / "ln", "exit 1\n")
        if "every second" in what: T._mkexe(d / "ln", 'if [ $((RANDOM % 2)) -eq 0 ]; then exit 1; fi\nexec /bin/ln "$@"\n')
        if way == "no_turn": T._mkexe(d / "mkdir", "exit 0\n")
        for n in range(rounds):
            r = d / f"r{n}"; r.mkdir(); mark = r / "jobid.txt"
            if what.startswith("a marker"): mark.touch()
            go = time.time() + 0.03
            sh = subprocess.Popen(["bash", "-c", fns + f'while [ "$(date +%s%N)" -lt {int(go * 1e9)} ]; do :; done; record_submission "$1" 700099; exit $?', "x", str(mark)],
                                  env=dict(os.environ, PATH=f"{d}:{os.environ['PATH']}"))
            pids = []
            real_number = drv.marker_number
            for i in range(N if n % 3 else 2):
                rng = random.Random(1000 * n + i)
                def slow(m, rng=rng):
                    r = real_number(m); time.sleep(rng.uniform(0.0, 0.005)); return r
                def link(a, b, rng=rng, **k):
                    if "no hard links" in what: raise OSError(errno.EPERM, "Operation not permitted")
                    if "every second" in what and rng.random() < 0.5: raise OSError(errno.EIO, "synthetic")
                    return real_link(a, b, **k)
                pid = os.fork()
                if pid == 0:
                    code = 9
                    try:
                        with mock.patch.object(os, "link", link), mock.patch.object(Path, "mkdir", mkdir), mock.patch.object(Path, "touch", touch):
                            at = go + rng.choice((0.0, 0.0, 0.01, 0.02, 0.03))
                            while time.time() < at: pass
                            drv.marker_number = slow
                            code = 0 if drv.claim_submission(mark, str(700001 + i)) is None else 2
                    finally: os._exit(code)
                pids.append(pid)
            rcs = [os.waitstatus_to_exitcode(os.waitpid(p, 0)[1]) for p in pids]; rb = sh.wait()
            number = drv.marker_number(mark)
            go_on = [str(700001 + i) for i, c in enumerate(rcs) if c == 0]
            tally["the marker holds " + ("a job's number" if number in go_on else "the runner's" if number == "700099" else str(number))] += 1
            if len(go_on) > 1: tally["TWO JOBS GO ON"] += 1
            if go_on and go_on != [number]: tally["A JOB GOES ON WITHOUT ITS NUMBER"] += 1
            if (rb == 0) != (number == "700099"): tally["THE RUNNER IS WRONG ABOUT ITS NUMBER"] += 1
            if [p.name for p in r.iterdir()] not in (["jobid.txt"], []): tally["something is left over"] += 1
    print(f"{way}, {what}: {rounds} rounds, {N} jobs and one runner: {dict(tally)}", flush=True)
