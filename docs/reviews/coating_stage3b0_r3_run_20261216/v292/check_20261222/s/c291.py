"""Shared harness of this check: the copied tree of v2.9.1 (h29.py loads it), fake Slurm, stand-in arm.  A copy of the runner can be SUSPENDED before
its k-th simple command counted from the lock's mkdir (DEBUG trap), so that jobs and other commands act exactly there."""
import os, sys
sys.path.insert(0, os.environ["A29"] + "/s")
import h29, subprocess, time, tempfile, collections, json, shutil, io, contextlib, re, signal
from pathlib import Path
from h29 import T, drv, ids, last
C = Path(os.environ["C291"]); TAGS = list(T.TAGS); VALS = T.s202_values()
assert "tree291b" in drv.__file__ or os.environ.get("OLD_TREE"), drv.__file__
if not hasattr(drv, "marker_number"):   # v2.9, only to compare
    def _mn(p):
        t = p.read_text().split("\n")[0].strip() if p.is_file() else ""
        return t if t.isdigit() else None
    drv.marker_number = _mn
START = "mkdir \\\"\\$SUBMIT_LOCK\\\""
HOOK = r'''
set -o functrace
A_N=0; A_ON=0
trap 'if [ "$BASH_SUBSHELL" -eq 0 ]; then case "$BASH_COMMAND" in "mkdir \"\$SUBMIT_LOCK\""*) A_ON=1 ;; esac; if [ "$A_ON" = 1 ]; then A_N=$((A_N + 1)); if [ "$A_N" -eq "${A_K:-0}" ]; then printf "%s\n" "${FUNCNAME[0]:-main}: $BASH_COMMAND" > "$A_WHERE.w"; command mv "$A_WHERE.w" "$A_WHERE"; while [ ! -e "$A_GO" ]; do command sleep 0.01; done; fi; fi; fi' DEBUG
'''
if os.environ.get("RUNNER_COPY"): T.RUNNER = Path(os.environ["RUNNER_COPY"])      # a changed runner, to try a fix
SRC = T.RUNNER.read_text(encoding="utf-8")
assert SRC.count("set -u\n\n") == 1
STEPPED = SRC.replace("set -u\n\n", "set -u\n" + HOOK + "\n", 1)

def tmp(): return tempfile.TemporaryDirectory(dir=str(C))

_CHECK = [None]
def check_json():
    """The driver's --check answer, asked once (nothing of a submission depends on it)."""
    if _CHECK[0] is None:
        f = C / "check.json"
        if not f.exists():
            p = subprocess.run([sys.executable, "-I", str(h29.TREE / "scripts/coating_mpm_stage3b0_r3.py"), "--check"], capture_output=True, text=True)
            assert p.returncode == 0, p.stdout[-300:]
            f.write_text(p.stdout)
        _CHECK[0] = f
    return _CHECK[0]

class F:
    """One run folder with its fake Slurm.  kind 0 = the launch, 1 = one arm (R1, attempt 2), 2 = the nine-arm change."""
    def __init__(self, td, kind, *, suite="kind"):
        self.td = Path(td); self.kind = kind
        self.label, s, self.cmd = T._v29_kinds(drv)[kind]
        self.suite = s if suite == "kind" else suite
        self.slurm, self.run, self.out, self.env = T._v29_folder(drv, self.td, self.suite)
        self.mark = T._v29_mark(self.run, self.suite, drv)
        self.d = self.slurm.d; self.log = self.td / "computed.log"; self.log.write_text("")
        T._mkexe(self.td / "py", f'case "$*" in *"coating_mpm_stage3b0_r3.py --check"*) cat "{check_json()}"; exit 0 ;; esac\nexec "{self.env["S3R3_PY"]}" "$@"\n')
        self.env = dict(self.env, S3R3_PY=str(self.td / "py"))
        # one more way of sbatch: late = accepted, an error is reported, and the queue does not show the job yet
        sb = self.slurm.fake.bin / "sbatch"; t = sb.read_text()
        assert t.count(f'echo PENDING > "{self.d}/queue_$n"\n') == 1
        sb.write_text(t.replace(f'echo PENDING > "{self.d}/queue_$n"\n', f'[ "$m" = late ] || echo PENDING > "{self.d}/queue_$n"\n')
                      .replace('case "$m" in lost*)', 'case "$m" in lost*|late)'))
        self.stepped = self.td / "stepped.sh"; self.stepped.write_text(STEPPED, encoding="utf-8")
        self.tags = TAGS if kind != 1 else ["R1"]; self.att = 1 if kind == 0 else 2
    def sh(self, *c, **kw):
        return subprocess.run(["bash", str(T.RUNNER), *c], env=dict(self.env, **kw), capture_output=True, text=True, timeout=80, stdin=subprocess.DEVNULL)
    def submit(self, mode=None, cmd=None):
        if mode: (self.d / "mode").write_text(mode + "\n")
        p = self.sh(*(cmd or self.cmd)); (self.d / "mode").unlink(missing_ok=True); return p
    def number(self): return drv.marker_number(self.mark)
    def lock(self): return (self.run / T._V29_LOCK).exists()
    def jobs(self): return self.slurm.submitted()
    def job(self, jid, state=None, cut=False):
        """The job starts by its own script and ends; cut = it is gone inside the first arm it computes (its start records are there)."""
        self.slurm.queued(jid, "RUNNING")
        pid = os.fork()
        if pid == 0:
            code = 7
            try:
                def make(sp, att):
                    with open(self.log, "a") as fh: fh.write(f"{sp['tag']} {att} {jid}\n")
                    if cut: os._exit(66)
                    return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
                code, said = T._v28_job(drv, self.slurm, jid, make); (self.td / f"said_{jid}").write_text(said)
            except BaseException as exc: (self.td / f"said_{jid}").write_text(f"RAISED {type(exc).__name__} {exc}")
            finally: os._exit(code)
        rc = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
        self.slurm.over(jid, state or {0: "COMPLETED", 66: "NODE_FAIL"}.get(rc, "FAILED")); return rc
    def said(self, jid): p = self.td / f"said_{jid}"; return (p.read_text().strip().splitlines() or [""])[-1] if p.exists() else ""
    def computed(self): return [tuple(l.split()) for l in self.log.read_text().splitlines()]
    def marks(self): return {drv.marker_number(p) for p in [self.run / "jobid.txt", *self.run.glob("rerun_*.jobid")]} - {None}
    def record_jobs(self):
        got = set()
        for f in self.out.glob("S3B0R3_*/attempt_*/run_record.json"):
            with contextlib.suppress(ValueError): got.add(json.loads(f.read_text())["job_id"])
        return got
    def faults(self):
        """What must hold after anything: an attempt is computed once; whatever was computed has its job's number in a marker that is read."""
        bad = []
        c = collections.Counter((t, a) for t, a, _j in self.computed())
        if any(n > 1 for n in c.values()): bad.append(f"COMPUTED TWICE {[k for k, n in c.items() if n > 1][:3]}")
        lost = self.record_jobs() - self.marks()
        if lost: bad.append(f"RECORDS OF JOB {sorted(lost)} BUT THE MARKERS HOLD {sorted(self.marks())}")
        return bad
    def paused(self, k, act, cmd=None):
        """The command, suspended before its k-th step while act(where) is done.  -> (result, where or None)"""
        w, go = self.td / "where", self.td / "go"
        for p in (w, go): p.unlink(missing_ok=True)
        p = subprocess.Popen(["bash", str(self.stepped), *(cmd or self.cmd)], env=dict(self.env, A_K=str(k), A_WHERE=str(w), A_GO=str(go)),
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, stdin=subprocess.DEVNULL)
        where = None
        try:
            t = time.time()
            while p.poll() is None and not w.exists() and time.time() - t < 60: time.sleep(0.005)
            if w.exists(): where = w.read_text().strip(); act(where)
        finally: go.touch()
        out = p.communicate(timeout=60)[0]
        return subprocess.CompletedProcess(p.args, p.returncode, out, ""), where
    def truth(self):
        """what an accounting asked for every job would say"""
        return {p.name.split("_", 1)[1]: p.read_text().strip().strip("|") for p in self.d.glob("state_*")}
    def close(self):
        """Everything answers and nothing waits any more.  By the true end of every job: every run the rules allow must be possible by the runner's commands
        alone; then the folder's own verdict and classes are those of the truth, and it is bundled.  -> '' or what is stuck"""
        for j in self.jobs():
            if (self.d / f"queue_{j}").exists(): self.job(j)
        def ask(*c):
            before = set(self.jobs()); p = self.sh(*c); new = sorted(set(self.jobs()) - before)
            if p.returncode or not new: return " | ".join([l for l in p.stdout.splitlines() if l.startswith("STOP")][-1:] or ["?"])[:230]
            self.job(new[0]); return ""
        for _ in range(5):
            if self.lock():
                p = self.sh("release")
                if p.returncode: return "release: " + last(p)[:200]
            st = self.sh("status")
            if st.returncode: return "status rc %d %s" % (st.returncode, last(st)[:120])
            inp = drv.load_out(self.out); any_att = any(inp.values())
            if self.kind == 0 and not any_att or self.kind == 2 and not any(a["attempt"] == 2 for v in inp.values() for a in v):
                why = ask(*self.cmd)
                if why: return "the same command: " + why
                continue
            todo = [t for t in TAGS if drv.rerun_allowed(inp, ids[t], accounting=self.truth())["allowed"]]
            if not todo: break
            for t in todo:
                why = ask("rerun", "--arm", ids[t], *T._V28_GO)
                if why: return f"rerun {t} is allowed by the rules, but: {why}"
        else: return "no end after five rounds"
        inp, acc, tr = drv.load_out(self.out), drv.load_accounting(self.out), self.truth()
        here, true = [{k: (v["class"], v.get("next_action")) for k, v in drv.resolve_suite(inp, accounting=x)["per_arm"].items()} for x in (acc, tr)]
        if here != true: return "classes differ from the truth: " + str([(k[-20:], here[k], true[k]) for k in here if here[k] != true[k]][:2])
        v, vt = [drv.evaluate_r3(inp, accounting=x)["verdict"] for x in (acc, tr)]
        if v != vt: return f"verdict {v}, by the truth {vt}"
        whole = all(a and isinstance(a[-1]["receipt"], dict) for a in inp.values()) and len(inp) == 9
        b = self.sh("bundle") if whole else self.sh("bundle-partial")
        if b.returncode and whole: self.sh("summary"); b = self.sh("bundle")
        self.end = v
        return "" if b.returncode == 0 else f"bundle rc {b.returncode} {last(b)[:150]}"
    def cls(self, t):
        return drv.resolve_suite(drv.load_out(self.out), accounting=drv.load_accounting(self.out))["per_arm"][ids[t]]
