"""Orders of the steps of two REAL runner commands that have the same process number ($$), as on two login nodes: two subshells of one bash.
Each is let on by one command at a time (DEBUG trap over two fifos) - every command that touches a file, asks the queue or the accounting, or
submits; the fake sacct also stops between the opening of its answer file and the answer.

    python3 -B l1_same_number.py TREE STORY MODE ORDERS SEED [-v]
STORY  failed = 'status' and 'rerun' of R1 while the launch (job 999123) FAILED and the late first run of R9 (job 700001) is over by TIMEOUT:
                no rerun of R1 may be submitted, and no accounting text may give a job the other one's state
       twice  = the same 'rerun' of R1 twice, the launch over by TIMEOUT: one submission, on its own answers
MODE   hang   = one command stops before its step k while the other goes its whole way, for every k and both ways round (ORDERS, SEED not used)
       grid   = one stops before its step k, the other before its step m, then the first goes to its end, then the other: ORDERS pairs drawn
       three  = for every pair of places from the first accounting query on, both ways round: one stops before its step k, the other before
                its step m, the first goes one step, the other to its end, then the first (the order of R3V9C-P101 is one of them)
       random = who goes on is drawn at every step
Fake Slurm; the evaluator's answer is the rule for an arm cut with its job (only a resource end of the launch gives a rerun); the pins and the
driver's self-check answer at once.  Nothing is computed."""
import collections, hashlib, os, random, re, select, shutil, subprocess, sys, tempfile, time
from pathlib import Path

TREE, STORY, MODE, ORDERS, SEED = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
RUNNER = TREE / "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh"
R1, R9 = "S3B0R3_C18_MU50_DT36_S404", "S3B0R3_C48_MU50_DT48H_S404"
GO = ("--confirm-first-author-go", "--confirm-dft-notified")
AGAIN = ("rerun", "--arm", R1, *GO)
TRUTH = {"999123": "FAILED", "700001": "TIMEOUT"} if STORY == "failed" else {"999123": "TIMEOUT"}
CMDS = {"a": ("status",) if STORY == "failed" else AGAIN, "b": AGAIN}
HOOK = r'''
A_NL=$'\n'
exec 8> "$A_OUT" 9<> "$A_IN"
set -o functrace
trap 'case "$BASH_COMMAND" in *ACC_ROUND*|*SQ_ERR*|*SACCT_OUT*|*SUBMIT_ACC*|*\"\$copy\"*|*\"\$cur\"*|*SUBMIT_LOCK*|*sbatch\ *|*sacct\ *|*squeue\ *|*rerun-check*|*\"\$mark\"*|*\"\$new\"*|*\"\$acc\"*|*CALL*|*mktemp*|*history*) printf "%s\n" "${BASH_COMMAND%%"$A_NL"*}" >&8; IFS= read -r A_TOK <&9 ;; esac' DEBUG
'''


def exe(p, body):
    p.write_text("#" + chr(33) + "/bin/bash\n" + body, encoding="utf-8")
    p.chmod(0o755)


def folder(root):
    run, d, b = root / "run", root / "jobs", root / "bin"
    for p in (run / "out", d, b):
        p.mkdir(parents=True)
    (run / ".s3r3_stage_marker").write_text("coating_stage3b0_r3_7disk_baseline_20261216_v1\n")
    (run / "jobid.txt").write_text("999123\n")
    if STORY == "failed":
        (run / f"rerun_{R9}_attempt_1.jobid").write_text("700001\n")
    for j, s in TRUTH.items():
        (d / f"state_{j}").write_text(s + "\n")
    (d / "next").write_text("700002\n")
    asked = 'j=$(printf "%s" "$*" | sed "s/.*-j //; s/ .*//")\n'
    exe(b / "sinfo", 'echo "cpu*|up|14-00:00:00|4|mix|100/508/0/608"\n')
    exe(b / "squeue", 'case "$*" in *"-n "*) exit 0 ;; *"%q %C"*) echo "cpu-60 20"; exit 0 ;; esac\necho "slurm_load_jobs error: Invalid job id specified" >&2\nexit 1\n')
    exe(b / "sacct", asked + 'printf "%s\\n" "sacct answers for $j" >&8; IFS= read -r t <&9\n'   # its answer file is open, nothing is in it yet
        f'case "$*" in *JobID,State*) printf "%s|" "$j"; cat "{d}/state_$j" ;; *) sed "s/$/|/" "{d}/state_$j" ;; esac\n')
    exe(b / "sbatch", f'for a in "$@"; do last="$a"; done\nn=$(cat "{d}/next")\necho $((n + 1)) > "{d}/next"\ncp "$last" "{d}/script_$n"\necho "$n"\n')
    exe(b / "py", 'case "$*" in\n *--rerun-check*) f=$(printf "%s" "$*" | sed "s/.*--accounting //; s/ .*//")\n'
        '  s=$(awk \'$1 == "999123" {print $2}\' "$f" 2>/dev/null)\n'
        '  case "$s" in TIMEOUT|CANCELLED|OUT_OF_MEMORY|NODE_FAIL|PREEMPTED|BOOT_FAIL|DEADLINE) echo "RERUN_ALLOWED attempt=2"; exit 0 ;; esac\n'
        '  echo "RERUN_REFUSED reason=NEXT_ACTION_FIX_TOOL_NEW_PIN"; exit 2 ;;\n *) exit 3 ;;\nesac\n')
    src = RUNNER.read_text(encoding="utf-8")
    assert src.count("set -u\n\n") == 1 and src.count("trap on_exit EXIT\n") == 1
    src = src.replace("set -u\n\n", "set -u\n" + HOOK + "\n", 1)
    src = src.replace("trap on_exit EXIT\n", "verify_code_pins() { return 0; }\ndriver_check() { return 0; }\ntrap on_exit EXIT\n")
    (root / "stepped.sh").write_text(src, encoding="utf-8")


class Side:
    def __init__(self, name, live):
        self.name, self.o, self.i = name, live / f"o_{name}", live / f"i_{name}"
        for p in (self.o, self.i):
            os.mkfifo(p)
        self.fo, self.fi = os.open(self.o, os.O_RDONLY | os.O_NONBLOCK), os.open(self.i, os.O_RDWR)
        self.buf, self.at, self.rc, self.n = b"", None, None, 0

    def wait(self):
        """until it stands before its next step, or has ended"""
        end = time.time() + 60
        while b"\n" not in self.buf:
            select.select([self.fo], [], [], 0.05)
            try:
                self.buf += os.read(self.fo, 4096)
            except BlockingIOError:
                pass
            if time.time() > end:
                raise SystemExit(f"{self.name} does not come to a step")
        line, self.buf = self.buf.split(b"\n", 1)
        self.at = line.decode()
        if self.at.startswith("END "):
            self.rc = int(self.at[4:])

    def step(self):
        self.n += 1
        os.write(self.fi, b"\n")
        self.wait()

    def close(self):
        os.close(self.fo)
        os.close(self.fi)


PAIR = r'''
side() { local s=$1; shift; ( export A_OUT="$L/o_$s" A_IN="$L/i_$s"; source "$L/stepped.sh" "$@" ) > "$L/said_$s" 2>&1; printf 'END %s\n' "$?" > "$L/o_$s"; }
n=$1; shift; x=("${@:1:n}"); shift "$n"
side a "${x[@]}" &
side b "$@" &
wait
'''


def one(base, live, choose):
    if live.exists():
        shutil.rmtree(live)
    shutil.copytree(base, live)
    for p in (live / "bin").iterdir():
        p.write_text(p.read_text(encoding="utf-8").replace(str(base), str(live)), encoding="utf-8")
    run = live / "run"
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("S3R3_")}, "PATH": f"{live / 'bin'}:{os.environ['PATH']}", "L": str(live),
           "S3R3_RUN_DIR": str(run), "S3R3_CODE_DIR": str(TREE), "S3R3_PY": str(live / "bin/py"), "USER": "tester"}
    sides = {s: Side(s, live) for s in "ab"}
    p = subprocess.Popen(["bash", "-c", PAIR, "x", str(len(CMDS["a"])), *CMDS["a"], *CMDS["b"]], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    trail = []
    for s in sides.values():
        s.wait()
    while True:
        on = [s for s in sides.values() if s.rc is None]
        if not on:
            break
        s = choose(sides, on)
        trail.append(f"{s.name} ({CMDS[s.name][0]}): {s.at[:150]}")
        s.step()
    p.wait(timeout=60)
    for s in sides.values():
        s.close()
    bad = []
    made = sorted(f.name.split("_")[1] for f in (live / "jobs").glob("script_*"))
    if len(made) > (STORY == "twice"):
        bad.append(f"SUBMITTED {len(made)}")
    if STORY == "twice" and not made:
        bad.append("NOTHING SUBMITTED")
    for f in run.rglob("*"):
        if f.is_file() and "accounting" in f.name:
            for ln in f.read_text().splitlines():
                m = re.search(r"\b(999123|700001) ([A-Z_]+)$", ln)
                if m and TRUTH.get(m.group(1)) != m.group(2):
                    bad.append("A WRONG STATE IN " + ("the history" if "history" in f.name else "the answers of a submission" if f.name.endswith(".accounting.txt") else "the current accounting"))
    if (run / ".s3r3_submitting").exists():
        bad.append("THE LOCK IS LEFT")
    left = [f.name for f in [*run.iterdir(), *(run / "out").iterdir()] if re.match(r"\.s3r3_(call|submit_acc|squeue|sacct)|\.job_accounting_round|.*\.new", f.name)]
    if left:
        bad.append("TEMPORARY FILES ARE LEFT")
    rcs = {CMDS[s][0] + "_" + s: sides[s].rc for s in "ab"}
    return sorted(set(bad)), trail, rcs, {s: sides[s].n for s in "ab"}


def three(first, k, m):
    other = "b" if first == "a" else "a"

    def choose(sides, on):
        names = {s.name: s for s in on}
        if first in names and sides[first].n < k:
            return names[first]
        if other in names and sides[other].n < m:
            return names[other]
        if first in names and sides[first].n < k + 1:
            return names[first]
        return names.get(other) or names[first]
    return choose


def hang(first, k, m=10 ** 9):
    other = "b" if first == "a" else "a"

    def choose(sides, on):
        names = {s.name: s for s in on}
        if first in names and sides[first].n < k:
            return names[first]
        if other in names and sides[other].n < m:
            return names[other]
        return names.get(first) or names[other]
    return choose


def drawn(rng):
    w, sleep = {"a": rng.random() + .05, "b": rng.random() + .05}, {"a": 0, "b": 0}

    def choose(sides, on):
        awake = [s for s in on if sleep[s.name] <= 0] or on
        for s in on:
            sleep[s.name] -= 1
        s = rng.choices(awake, [w[x.name] for x in awake])[0]
        if rng.random() < .1:
            sleep[s.name] = rng.randint(2, 40)
        return s
    return choose


rng, t0, tally, wrong, example, seen = random.Random(SEED), time.time(), collections.Counter(), collections.Counter(), {}, set()
with tempfile.TemporaryDirectory(dir=os.environ.get("W1_TMP") or None) as td:
    base, live = Path(td) / "base", Path(td) / "live"
    base.mkdir()
    folder(base)
    _bad, _trail, _rcs, most = one(base, live, hang("a", 10 ** 9))   # one after the other: how many steps each has
    if MODE == "hang":
        plans = [(f, k) for f in "ab" for k in range(most[f] + 1)]
    elif MODE == "grid":
        plans = []
        for _ in range(ORDERS):
            f = rng.choice("ab")
            plans.append((f, rng.randint(0, most[f]), rng.randint(1, most["b" if f == "a" else "a"])))
    elif MODE == "three":
        start = {s: next(i for i, t in enumerate(x for x in _trail if x.startswith(s + " ")) if "sacct -n" in t) for s in "ab"}
        plans = [("three", f, k, m) for f, o in ("ab", "ba") for k in range(start[f], most[f]) for m in range(start[o], most[o] + 1)]
    else:
        plans = [None] * ORDERS
    for plan in plans:
        bad, trail, rcs, _n = one(base, live, drawn(rng) if plan is None else three(*plan[1:]) if plan[0] == "three" else hang(*plan))
        tally["orders"] += 1
        tally["steps"] += len(trail)
        seen.add(hash(tuple(trail)))
        tally[str(rcs)] += 1
        for b in bad:
            wrong[b] += 1
            if b not in example or len(trail) < len(example[b][1]):
                example[b] = (plan, trail)
version = "v2.9.3" if "own_folder" in RUNNER.read_text(encoding="utf-8") else "v2.9.2"
version += f" (r3_run.sh md5 {hashlib.md5(RUNNER.read_bytes()).hexdigest()[:8]})"
print(f"{version}, {STORY}, {MODE}, seed {SEED}: {tally.pop('orders')} orders ({len(seen)} different), {tally.pop('steps')} steps (alone: {most}); exit codes {dict(tally)}; wrong: {dict(wrong) or 0} | {time.time() - t0:.0f} s", flush=True)
for b, (plan, trail) in example.items():
    print(f"  shortest: {b}: plan {plan}")
    if "-v" in sys.argv:
        print("     " + "\n     ".join(trail))
