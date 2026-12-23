#!/usr/bin/env python3
"""Tests of GPU stage 2 of the Suyoung 3D engine v2: the paste-in block 2c, the runner of a job, the judge.  DEVELOPMENT_DATA_ONLY, physics_result false.

No cluster and no GPU: a small stand-in for Slurm (below, SLURM) that really starts the jobs, in their order, sends the early SIGTERM to the batch shell alone and cuts them at the
time limit.

  Blocks      the finished block is what the generator makes, keeps the rules, names the files of its commit; blocks 1 and 2, which have run, stay as they were pasted
  Paste       the block in an empty home: writes, checks, submits nothing; damaged paste, wrong versions, no room: nothing is submitted.  Other jobs in the queue: told, never a
              reason to refuse; ours hang in two chains, never more than two at a time, and jobs that are not ours are not touched
  Runner      with a stand-in for the engine: cut and gone on, ended without a word, more room, step limit, failure, what is not started after a failure, another plan in
              the folder, what is packed; precise arithmetic and the transfer asked for and not got; a gate that is met, not met, broken, and not asked twice; the diagnosis
  Judge       made-up returns of the real plans: every line met, every line missed, incomplete and foreign returns refused; beds made differently are not compared
  Commands    (needs Taichi) every command of the real plans is understood by the program it is for
  EndToEnd    (slow, needs Taichi) block 2c at tiny size on one processor thread, pasted, submitted beside other jobs, cut again and again, gone on, collected, judged; the beds
              that were cut have the same numbers, bit for bit, as beds that ran through; one job meets a made-up bad momentum at its gate

  python scripts/test_suyoung_3d_engine_gpu2.py                 all but the slow part (Taichi parts only where Taichi is installed)
  python scripts/test_suyoung_3d_engine_gpu2.py --slow          all, about 25 minutes.  GPU2_TEST_PYTHON = interpreter with the versions of the cluster (else this one)
  python scripts/test_suyoung_3d_engine_gpu2.py --keep FOLDER --slow EndToEnd       leaves the trial in FOLDER
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import pty
import re
import select
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
SLOW = "--slow" in sys.argv or os.environ.get("SUYOUNG_GPU2_SLOW") == "1"
KEEP = None
SERVER_PYTHON = os.environ.get("GPU2_TEST_PYTHON", sys.executable)
WITH_TAICHI = subprocess.run([SERVER_PYTHON, "-c", "import taichi"], capture_output=True).returncode == 0
HERE_TAICHI = importlib.util.find_spec("taichi") is not None

import make_suyoung_3d_engine_gpu2_blocks as mk  # noqa: E402
import suyoung_3d_engine_gpu2_judge as jd  # noqa: E402
import suyoung_3d_engine_gpu2_run as rn  # noqa: E402

# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# A stand-in for the cluster
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

SLURM = r'''#!@PYTHON@
"""sbatch, squeue, sacct, scancel and sinfo in one file (the name it is called by decides).  A job is really run, in the folder it was submitted from."""
import fcntl, json, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path
D = Path(os.environ["FAKE_SLURM"])
me = Path(sys.argv[0]).name
def book(change=None):
    with open(D / "lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        f = D / "jobs.json"
        jobs = json.loads(f.read_text()) if f.exists() else {}
        out = change(jobs) if change else None
        if change:
            (D / "jobs.new").write_text(json.dumps(jobs))
            os.replace(D / "jobs.new", f)
        return jobs, out
with open(D / "calls.txt", "a") as fh:
    fh.write(me + " " + " ".join(sys.argv[1:]) + "\n")
def show(job, fmt):
    t = time.time()
    v = dict(i=job["id"], j=job["name"], T=job["state"], q=job["qos"], C=str(job["cpus"]), D="1", b="gres/gpu:rtx3090:1", M=str(int(t - job.get("start", t))) + "s", l=job["time"], r="Dependency" if job["after"] else "None")
    return re.sub(r"%([a-zA-Z])", lambda m: str(v.get(m.group(1), "?")), fmt)
def option(name, args, default=None):
    for i, a in enumerate(args):
        if a == name:
            return args[i + 1]
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return default
if me == "sbatch":
    args = sys.argv[1:]
    if any(q in args for q in os.environ.get("FAKE_SBATCH_FAILS", "").split(",")):          # names of lanes
        sys.exit("sbatch: error: made up")
    at = next(i for i, a in enumerate(args) if not a.startswith("-"))
    script, rest = Path(args[at]).resolve(), args[at + 1:]
    head = dict(re.findall(r"^#SBATCH (--?[A-Za-z-]+)[= ](\S+)", script.read_text(), re.M))
    def add(jobs):
        n, after = str(990001 + len(jobs)), option("--dependency", args[:at], "")
        assert re.fullmatch(r"(afterany:99\d{4})?", after) and after[9:] in ["", *jobs], after
        jobs[n] = dict(id=n, after=after[9:], name=option("--job-name", args[:at], head.get("--job-name")), state="PENDING", qos=head["--qos"], cpus=int(head["--cpus-per-task"]), time=head["--time"], signal=head["--signal"], out=head["--output"], cwd=os.getcwd(), args=rest)
        shutil.copy(script, D / f"spool_{n}.sh")
        return n
    n = book(add)[1]
    print(n)
    sys.stdout.flush()
    if os.environ.get("FAKE_SLURM_RUNS"):
        subprocess.Popen([sys.executable, "-B", str(D / "bin" / "supervise"), n], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
elif me == "supervise":
    n = sys.argv[1]
    while True:
        def seat(jobs):
            if not jobs[n]["state"] == "PENDING":
                return "gone"
            if jobs[n]["after"] and jobs[jobs[n]["after"]]["state"] in ("PENDING", "RUNNING"):
                return None
            busy = sum(j["state"] == "RUNNING" for j in jobs.values())
            if busy < int(os.environ.get("FAKE_SEATS", "1")):
                jobs[n].update(state="RUNNING", start=time.time(), beside=busy)
                return "seat"
        got = book(seat)[1]
        if got == "gone":
            sys.exit(0)
        if got:
            break
        time.sleep(0.2)
    job = book()[0][n]
    limit, lead = float(os.environ.get("FAKE_LIMIT_S", "1e9")), float(os.environ.get("FAKE_LEAD_S", "20"))
    assert job["signal"].startswith("B:TERM@"), job["signal"]
    log = Path(job["cwd"]) / job["out"].replace("%x", job["name"]).replace("%j", n)
    env = dict(os.environ, SLURM_JOB_ID=n, SLURM_SUBMIT_DIR=job["cwd"], CUDA_VISIBLE_DEVICES="0")
    with open(log, "wb") as fh:
        p = subprocess.Popen(["bash", str(D / f"spool_{n}.sh"), *job["args"]], cwd=job["cwd"], env=env, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
    book(lambda jobs: jobs[n].update(pid=p.pid))
    t0, warned, state = time.time(), False, None
    while p.poll() is None:
        t = time.time() - t0
        if t > limit - lead and not warned:
            (os.killpg if os.environ.get("FAKE_SIGNAL_ALL") else os.kill)(p.pid, signal.SIGTERM)       # B: the batch shell alone (or, asked for, every process of the job)
            warned = True
        if t > limit and state is None:
            state = "TIMEOUT"
            os.killpg(p.pid, signal.SIGTERM)               # to every process of the job
        time.sleep(0.05)
    book(lambda jobs: jobs[n].update(state=state or ("COMPLETED" if p.returncode == 0 else "FAILED"), end=time.time(), code=p.returncode))
elif me == "squeue":
    if os.environ.get("FAKE_SQUEUE_FAILS"):
        sys.exit(1)
    args, jobs = sys.argv[1:], book()[0]
    name, only = option("-n", args), option("-j", args)
    for job in jobs.values():
        if job["state"] in ("PENDING", "RUNNING") and (name is None or job["name"] == name) and (only is None or job["id"] in only.split(",")):
            print(show(job, option("-o", args)))
    if name is None and only is None and os.environ.get("FAKE_SQUEUE_MORE"):
        print(os.environ["FAKE_SQUEUE_MORE"])
elif me == "sacct":
    assert "-j" in sys.argv, "sacct without job numbers"
    ids = option("-j", sys.argv[1:]).split(",")
    for n, job in book()[0].items():
        if n in ids:
            print("|".join([n, job["name"], job["state"], str(int(job.get("end", time.time()) - job.get("start", time.time()))), f"{job.get('code', 0)}:0", "a", "b", "c", "cpu=20,gres/gpu=1"]))
elif me == "scancel":
    args = sys.argv[1:]
    job = book()[0][args[-1]]                                # KeyError: a job that is not in this book, not ours
    if args[0] == "--state=PENDING":
        book(lambda jobs: jobs[args[-1]].update(state="CANCELLED") if jobs[args[-1]]["state"] == "PENDING" else None)
    else:
        assert "--batch" in args and "--signal=TERM" in args and job["state"] == "RUNNING", (args, job)
        os.kill(job["pid"], signal.SIGTERM)
elif me == "sinfo":
    if os.environ.get("FAKE_SINFO") == "fails":
        sys.exit(1)
    print(os.environ.get("FAKE_SINFO", "nodeA mix 40/40/0/80 gpu:rtx3090:4 gpu:rtx3090:2(IDX:0-1)\nnodeB mix 60/20/0/80 gpu:rtx3090:4 gpu:rtx3090:3(IDX:0-2)"))
elif me == "curl":
    if os.environ.get("FAKE_CURL_FAILS"):
        sys.exit(22)
    m = re.fullmatch(r"https://raw\.githubusercontent\.com/someone/somewhere/([0-9a-f]{40})/(.+)", sys.argv[-1])
    assert m and m.group(1) == "@COMMIT@", sys.argv[-1]             # the files of that commit are those of this tree (test_code_is_that_of_the_commit)
    shutil.copy(Path("@ROOT@") / m.group(2), option("-o", sys.argv[1:]))
elif me == "df":
    print("Filesystem 1024-blocks Used Available Capacity Mounted on\nfake 1 1 " + os.environ.get("FAKE_FREE_KB", str(400 * 1048576)) + " 1% /")
elif me == "nvidia-smi":
    print("NVIDIA GeForce RTX 3090, 570.124.06, 24576, 24000")
'''


class Cluster:
    """A home folder with ~/gpu-venv and the commands of a cluster in front of the PATH."""

    def __init__(self, folder, python, **env):
        self.home = Path(folder)
        self.d, venv = self.home / "slurm", self.home / "gpu-venv" / "bin"
        for q in (self.d / "bin", venv, self.home / "tmp"):
            q.mkdir(parents=True)
        body = SLURM.replace("@PYTHON@", sys.executable).replace("@COMMIT@", mk.COMMITS[mk.NOW]).replace("@ROOT@", str(ROOT))
        for name in ("sbatch", "supervise", "squeue", "sacct", "scancel", "sinfo", "curl", "df", "nvidia-smi"):
            (self.d / "bin" / name).write_text(body)
            (self.d / "bin" / name).chmod(0o755)
        (venv / "python").write_text(python)
        (venv / "python").chmod(0o755)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("SLURM_", "FAKE_", "GPU2_"))}
        self.env.update(HOME=str(self.home), USER="acct1234", LOGNAME="acct1234", PATH=f"{self.d / 'bin'}:{os.environ['PATH']}", FAKE_SLURM=str(self.d), PY="/not/this/one", TMPDIR=str(self.home / "tmp"), PYTHONDONTWRITEBYTECODE="1", **env)

    def sh(self, text, **env):
        return subprocess.run(["bash", "-c", text], env=dict(self.env, **env), cwd=self.home, capture_output=True, text=True, timeout=1200)

    def paste(self, text, **env):
        return subprocess.run(["bash"], input=text, env=dict(self.env, **env), cwd=self.home, capture_output=True, text=True, timeout=1200)

    def tool(self, words, **env):
        return self.sh(f"bash ~/{mk.RUN_FOLDER}/gpu2_tool.sh {words}", **env)

    def calls(self, name):
        f = self.d / "calls.txt"
        return [q for q in f.read_text().splitlines() if q.split()[0] == name] if f.exists() else []

    def jobs(self):
        f = self.d / "jobs.json"
        return json.loads(f.read_text()) if f.exists() else {}

    def wait(self, seconds=600):
        t0 = time.time()
        while any(q["state"] in ("PENDING", "RUNNING") for q in self.jobs().values()):
            if time.time() - t0 > seconds:
                raise AssertionError(f"the jobs did not end: {self.jobs()}")
            time.sleep(0.2)


# A stand-in for ~/gpu-venv/bin/python in the fast tests: tells the versions of the cluster, does everything else with this interpreter.
SHIM = """#!/bin/bash
case "$*" in *GPU2_VERSIONS*) echo "GPU2_VERSIONS ${FAKE_VERSIONS:-3.10.20 1.26.4 1.7.3}"; exit 0;; esac
exec "%s" "$@"
""" % sys.executable


def real_block():
    return (mk.FOLDER / f"block{mk.NOW}.txt").read_text(encoding="utf-8")


def with_repository(text):
    """What the session does before it hands the block over."""
    assert text.count("GPU2_REPO='<계정>/<저장소>'") == 1
    return text.replace("GPU2_REPO='<계정>/<저장소>'", "GPU2_REPO='someone/somewhere'")


class Temp(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="gpu2_")
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Blocks(Temp):
    def test_finished_block_is_what_the_generator_makes(self):
        with mock.patch("sys.stdout", io.StringIO()) as said:
            self.assertEqual(mk.main(["--check"]), 0, said.getvalue())

    def test_blocks_that_have_run_stay_as_they_were_pasted(self):
        for name, md5 in mk.PASTED.items():
            self.assertEqual(hashlib.md5((mk.FOLDER / name).read_bytes()).hexdigest(), md5, name)
        self.assertIn(mk.PASTED["block2.txt"], (mk.FOLDER / "run.md").read_text(encoding="utf-8"))
        earlier = "".join((mk.FOLDER / q).read_text(encoding="utf-8") for q in mk.PASTED)
        self.assertNotIn(mk.RUN_FOLDER, earlier)                                                              # nothing of the new block collides with them
        self.assertNotIn(mk.JOBNAME, earlier)
        self.assertNotIn(mk.CODE_TGZ, earlier)

    def test_rules_of_a_block(self):
        text = real_block()
        self.assertTrue(text.startswith("set +H\nGPU2_REPO='<계정>/<저장소>'\n"))
        self.assertEqual([c for c in (chr(33), "\t", "\r") if c in text], [])
        self.assertEqual(text.count("<계정>/<저장소>"), 1)
        names = re.findall(r"(?m)^\s*cat\b.*<<(\S+)$", text)                                  # here-documents: the files, and the list of the code inside the tool
        self.assertEqual((len(names), [q for q in names if not re.fullmatch(r"'\w+'", q)]), (5, []))
        self.assertEqual(mk.lint_block(), [])
        last = text.rstrip("\n").splitlines()[-1]
        self.assertIn("md5sum -c", last)
        self.assertRegex(last, r'gpu2_tool\.sh" check;')
        self.assertNotIn("start", last)                                                     # a block never submits
        self.assertLess(len(text.encode()), 80_000)

    def test_lint_sees_what_must_not_be_there(self):
        good = "echo a\n"
        self.assertEqual(mk.lint("gpu2_tool.sh", good), [])
        for bad in ("echo a" + chr(33) + "\n", "echo\ta\n", "echo a\r\n", "echo a", "if true; then\n", "GPU2_X_END\n", "scp me" + "@some.where.org:x\n", "ping 10." + "1.2.3\n", "# " + "가" * 1400 + "\n", "cd /" + "home/x\n", "cl" + "aude\n"):
            self.assertNotEqual(mk.lint("gpu2_tool.sh", bad), [], bad)
        self.assertNotEqual(mk.lint("gpu2_run.py", "x = (\n"), [])

    def test_code_is_that_of_the_commit(self):
        """Of block 2c: the files of this tree.  Of all three, where the history is there: those of the commit the block reads."""
        self.assertEqual(mk.check_code(), [])
        for q in ("CODE", "CODE_NOW"):
            with mock.patch.dict(getattr(mk, q), {"scripts/additives.py": "0" * 64}):
                if q == "CODE_NOW" or mk.of_commit(mk.COMMITS[1], "scripts/additives.py"):
                    self.assertTrue(any("additives.py" in q for q in mk.check_code()))
        self.assertNotEqual(mk.CODE_NOW[mk.ENGINE], mk.CODE[mk.ENGINE])
        same = {k: v for k, v in mk.CODE_NOW.items() if k not in (mk.ENGINE, mk.DIAGNOSIS)}
        self.assertEqual(same, {k: mk.code_of(2)[k] for k in same})                          # the known problems, the old program and the table of the processor are those of block 2, byte for byte

    def test_code_file_is_the_same_every_time(self):
        a = mk.code_tgz()
        self.assertEqual(a, mk.code_tgz())
        with tarfile.open(fileobj=io.BytesIO(a), mode="r:gz") as tf:
            self.assertEqual({m.name: hashlib.sha256(tf.extractfile(m).read()).hexdigest() for m in tf}, mk.code_of(mk.NOW))
        with self.assertRaises(Exception):
            jd.Return(io.BytesIO(a))

    def test_the_plan_has_what_was_asked(self):
        p1, p2 = mk.plan(1), mk.plan(2)
        opt = {name: jd.options(q) for p in (p1, p2) for name, q in p["items"].items()}
        self.assertEqual([opt[q]["--cells"] for q in ("new06", "new08", "new12", "new16", "old06", "old08", "old12", "new08_slow")], "6 8 12 16 6 8 12 8".split())
        self.assertEqual({opt[q]["--mach"] for q in ("new06", "new08", "new12", "new16", "old06", "old08", "old12")}, {"0.0025"})
        self.assertEqual(float(opt["new08_slow"]["--mach"]), 0.0025 / 2)
        for q, o in opt.items():
            if (p1["items"].get(q) or p2["items"].get(q))["kind"] == "bed":
                self.assertEqual((o["--target-gpa"], o["--damp-hold"], o["--hold-steps"]), ("0.30", "0.05", "400"), q)
        self.assertEqual((opt["num_base_open"]["--damp-unload"], opt["num_base_open0"]["--damp-unload"]), ("0.05", "0"))
        self.assertEqual(p2["items"]["num_base_open0"]["opens"], "num_base")
        self.assertEqual([opt[f"v3_{q}_84"]["--cells"] for q in ("two", "one")], ["84", "84"])
        same = lambda q: [a for a in p2["items"][q]["args"]]
        self.assertEqual(same("num_base"), same("num_again"))
        self.assertEqual(same("num_renumber"), same("num_base") + ["--renumber", "1"])
        self.assertEqual(same("num_shake"), same("num_base") + ["--shake", "1"])
        for p in (p1, p2, mk.plan("2c")):
            self.assertEqual(sorted(q for v in p["lanes"].values() for q in v), sorted(p["items"]))
            self.assertFalse(p["physics_result"])
            self.assertIn("DEVELOPMENT_DATA_ONLY", p["label"])

    def test_the_plan_of_block_1_is_the_one_that_ran(self):
        """Job 436469 ran it on 2026-12-23; its return can be judged as long as this stays."""
        ran = json.loads((ROOT / "docs/data/suyoung_3d_gpu2_b1_436469_20261223/small/plan.json").read_text())
        self.assertEqual(mk.plan(1), ran)

    def test_the_plan_of_block_2_is_the_one_that_was_pasted(self):
        text = (mk.FOLDER / "block2.txt").read_text(encoding="utf-8")
        pasted = re.search(r"plan\.json\" <<'(\w+)'\n(.*?)\1\n", text, re.S).group(2)
        self.assertEqual(mk.plan(2), json.loads(pasted))

    def test_block_2_asks_at_a_gate_and_computes_precisely(self):
        p = mk.plan(2)
        self.assertEqual(p["lanes"], dict(base=["gate_v0_base", "gate_v2", "gate_v3", "gate_small", "num_base", "num_base_open", "num_base_open0", "springback"], again=["gate_v0_again", "num_again"],
                                          renumber=["gate_v0_renumber", "num_renumber"], shake=["gate_v0_shake", "num_shake"]))
        self.assertEqual({name: q["env"] for name, q in p["items"].items()}, {name: dict(TI_FAST_MATH="0") for name in p["items"]})
        self.assertEqual([name for name, q in p["items"].items() if q.get("gate")], [name for name in p["items"] if name.startswith("gate_")])
        self.assertTrue(all(q["kind"] == "bed" or name == "springback" for name, q in p["items"].items() if not q.get("gate")))
        asked = lambda q: (q["script"], q["args"])
        one = mk.plan(1)["items"]
        for lane in p["lanes"]:
            self.assertEqual(asked(p["items"][f"gate_v0_{lane}"]), asked(one["v0"]))                         # the same problems as in block 1, word for word
        self.assertEqual([asked(p["items"][q]) for q in ("gate_v2", "gate_v3", "gate_small")], [asked(one[q]) for q in ("v2", "v3_two_24", "v7_base")])
        self.assertEqual(p["code"]["files"], {**mk.CODE, p["items"]["gate_small"]["cpu_file"]: "52e9e7c4929cb7c0f0d00b8ec6d5d41e34a6e60c7da6e6819def6d7772315eb1"})

    def test_what_block_2_computes_has_not_changed(self):
        """Fingerprint of the items of block 2 before block 1 ran.  New: the gates, and with which arithmetic."""
        beds = {name: {k: v for k, v in q.items() if k not in ("env", "about_steps")} for name, q in mk.plan(2)["items"].items() if not q.get("gate")}
        self.assertEqual(hashlib.sha256(json.dumps(beds, sort_keys=True).encode()).hexdigest(), "bfdd1f2d021e5cb3c0dd529f203792bd373bd0236a9eedae40b1139ec9b91619")

    def test_block_2c_is_block_2_with_the_fixed_engine(self):
        """Item for item, setting for setting: only the transfer (and the size of the card's pool) is new, in every item alike; and two items in front that hold nothing back."""
        for tiny in (False, True):                                                                            # the trial asks at the same gates by the same lines
            p, before = mk.plan("2c", tiny), mk.plan(2, tiny)
            new = [q for q in p["items"] if q not in before["items"]]
            self.assertEqual((new, p["lanes"]), (["diagnosis", "probe"], dict(before["lanes"], base=[*new, *before["lanes"]["base"]])))
            for name, q in before["items"].items():
                now = json.loads(json.dumps(p["items"][name]))
                self.assertEqual("springback" if name == "springback" else rn.asked_transfer(now), "springback" if name == "springback" else "double", name)
                now.pop("transfer", None)
                if q["kind"] == "bed":
                    at = now["args"].index("--transfer")
                    del now["args"][at:at + 2]
                    now["args"][now["args"].index("--gpu-mem-gb") + 1] = "9"
                self.assertEqual(now, q, name)
            self.assertFalse([q for q in new if p["items"][q].get("gate") or p["items"][q].get("must")])
            self.assertEqual({rn.asked_fast_math(q) for q in p["items"].values()}, {False})
        d, probe = (mk.plan("2c")["items"][q] for q in new)
        self.assertTrue((ROOT / mk.ENGINE_DIR / "known_solutions" / d["script"]).samefile(ROOT / mk.DIAGNOSIS))
        self.assertIsNone(rn.asked_transfer(d))                                                               # it chooses itself: that is what it compares
        self.assertEqual({k: v for k, v in jd.options(probe).items() if k != "--max-frames"}, jd.options(mk.plan("2c")["items"]["num_base"]))

    def test_the_block_says_where_block_2_stopped(self):
        for words in ("문 넷", "운동량", "5.2–5.3e-05", "1e-05", "고친 엔진"):
            self.assertIn(words, mk.SAID_NOW)
        self.assertGreaterEqual(real_block().count(mk.SAID_NOW), 2)                                           # at the top of the block, and on the screen of the tool

    def test_documents_name_the_block_and_the_times(self):
        run, plan = ((mk.FOLDER / q).read_text(encoding="utf-8") for q in ("run.md", "plan2c.md"))
        self.assertIn(hashlib.md5(real_block().encode()).hexdigest(), run)
        self.assertIn(f"bash ~/{mk.RUN_FOLDER}/gpu2_tool.sh start\n", run)
        for words in ("48.7 ms", "3.2–4.3 시간", "7.8 GB", "[추정]", "TI_FAST_MATH=0", "--transfer double", "선은 옮기지 않는다", "10⁻⁵", "DEVELOPMENT_DATA_ONLY", "physics_result: false"):
            self.assertIn(words, plan)

    def test_the_lines_are_those_of_the_plan(self):
        """The numbers of the judge stand in plan.md as well; nobody can move one alone."""
        text = (mk.FOLDER / "plan.md").read_text(encoding="utf-8")
        for words in ("10⁻⁵", "0.02 칸", "1 %", "5 %", "95 %", "< 0.01", "< 0.05", "1.47 %", "3.75 %", "0.1 MPa", "3 배 안", "DEVELOPMENT_DATA_ONLY", "physics_result: false"):
            self.assertIn(words, text)
        self.assertEqual(jd.LINES, dict(momentum=1e-5, shape_cells=0.02, block_stress=0.01, sphere_force=0.05, work_back=0.95, settled_solid=0.01, settled_share=0.05, gpu_cpu_mpa=0.1))
        self.assertEqual({k: jd.LINES[k] for k in rn.LINES}, rn.LINES)                                        # the gate asks with the numbers of the judge
        self.assertEqual(set(jd.LINES) - set(rn.LINES), {"settled_solid", "settled_share"})
        self.assertEqual(jd.BY_LUCK, 3.0)
        out = mk.ROOT / mk.ENGINE_DIR / "known_solutions" / "out"
        for name, worst in (("two", "1.47 %"), ("one", "3.75 %")):
            c = json.loads((out / f"v3_{name}_48c_pair-local_gap_wall-local_gap.json").read_text())["result"]["worst_against_fe"]
            self.assertEqual(f"{100 * c:.2f} %", worst)


# What another calculation of the same account looks like in the queue: three cards at work, three more waiting behind them.
OTHERS = "777001|dft_a|RUNNING|rtx3090-5|60|1|gres/gpu:rtx3090:3\n777002|dft_b|PENDING|rtx3090-5|60|1|gres/gpu:rtx3090:3"


class Paste(Temp):
    def cluster(self, **env):
        return Cluster(self.d / "home", SHIM, **env)

    def ready(self, **env):
        c = self.cluster(**env)
        r = c.paste(with_repository(real_block()))
        self.assertIn("✅ 점검 모두 통과", r.stdout, r.stdout + r.stderr)
        return c

    def sent(self, c):
        """[(lane, job it waits for)] of all submissions so far."""
        return [(q.split()[-1] if q.split()[-1] != "--retry" else q.split()[-2], (re.search(r"--dependency=afterany:(\d+)", q) or [None, None])[1]) for q in c.calls("sbatch")]

    def ended(self, c, *numbers, state="COMPLETED"):
        f = c.d / "jobs.json"
        jobs = json.loads(f.read_text())
        for n in numbers:
            jobs[n]["state"] = state
        f.write_text(json.dumps(jobs))

    def test_paste_writes_checks_and_submits_nothing(self):
        c = self.cluster()
        r = c.paste(with_repository(real_block()))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("✅ 점검 모두 통과", r.stdout)
        self.assertIn(f"내는 줄: bash ~/{mk.RUN_FOLDER}/gpu2_tool.sh start\n", r.stdout)
        self.assertNotIn("⛔", r.stdout)
        run = c.home / mk.RUN_FOLDER
        for name, text in mk.files().items():
            self.assertEqual((run / name).read_text(encoding="utf-8"), text, name)
        for name, want in mk.code_of(mk.NOW).items():
            self.assertEqual(hashlib.sha256((run / "code" / name).read_bytes()).hexdigest(), want)
        self.assertEqual(len(c.calls("curl")), len(mk.code_of(mk.NOW)))
        self.assertIn(mk.SAID_NOW, r.stdout)
        self.assertEqual(c.calls("sbatch") + c.calls("scancel"), [])
        self.assertNotIn(str(c.home), r.stdout)                                          # no name of the machine on the screen
        self.assertNotIn("acct1234", r.stdout)
        self.assertNotIn("node", r.stdout.replace("노드", ""))
        r = c.paste(with_repository(real_block()))                                       # once more: the code is there already
        self.assertIn("✅ 점검 모두 통과", r.stdout)
        self.assertEqual(len(c.calls("curl")), len(mk.code_of(mk.NOW)))

    def test_paste_into_a_terminal(self):
        """As it is really done: the text goes into an interactive shell with line editing and history, through a terminal."""
        c = Cluster(self.d / "terminal", SHIM)
        ours, theirs = pty.openpty()
        p = subprocess.Popen(["bash", "--norc", "--noprofile", "-i"], stdin=theirs, stdout=theirs, stderr=theirs, env=dict(c.env, TERM="xterm", PS1="$ ", PS2="> "), cwd=c.home, start_new_session=True)
        os.close(theirs)
        left, seen, t0 = (with_repository(real_block()) + "exit\n").encode(), b"", time.time()
        while time.time() - t0 < 120:
            can_read, can_write, _ = select.select([ours], [ours] if left else [], [], 1.0)
            if can_read:
                try:
                    seen += os.read(ours, 65536)
                except OSError:                                                          # the shell has gone
                    break
            if can_write:
                left = left[os.write(ours, left[:512]):]
        p.wait(30)
        os.close(ours)
        said = seen.decode("utf-8", "replace")
        self.assertIn("✅ 점검 모두 통과", said, said[-1500:])
        self.assertIsNone(re.search(r"^⛔", said, re.M))                                    # (the shell also shows the line of the gate itself, further to the right)
        for name, text in mk.files().items():
            self.assertEqual((c.home / mk.RUN_FOLDER / name).read_text(encoding="utf-8"), text, name)
        self.assertEqual(c.calls("sbatch"), [])

    def test_damaged_paste_does_nothing(self):
        text = with_repository(real_block())
        at = text.index("def more_room")
        for damaged in (text[:at] + text[at + 1:], text.replace("--mach\", \"0.0025", "--mach\", \"0.0024", 1), text.replace("--transfer\", \"double", "--transfer\", \"single", 1)):
            self.assertNotEqual(damaged, text)
            c = Cluster(self.d / f"h{hashlib.md5(damaged.encode()).hexdigest()}", SHIM)
            r = c.paste(damaged)
            self.assertIn("붙여넣기가 깨짐", r.stdout)
            self.assertEqual((c.calls("squeue"), c.calls("curl"), c.calls("sbatch")), ([], [], []))

    def test_code_from_the_tar_file_or_a_clear_word(self):
        c = self.cluster()
        r = c.paste(real_block())                                                            # the name of the repository was not filled in
        self.assertIn("코드가 없음", r.stdout)
        self.assertEqual(c.calls("curl"), [])
        (c.home / mk.CODE_TGZ).write_bytes(mk.code_tgz()[:-9] + b"123456789")
        self.assertIn("코드가 없음", c.tool("check").stdout)                                   # another file under that name
        (c.home / mk.CODE_TGZ).write_bytes(mk.code_tgz())
        r = c.tool("check")
        self.assertIn("✅ 점검 모두 통과", r.stdout)
        self.assertEqual(c.calls("curl"), [])
        f = c.home / mk.RUN_FOLDER / "code/scripts/additives.py"
        f.write_text(f.read_text() + "# changed\n")
        (c.home / mk.CODE_TGZ).unlink()
        self.assertIn("코드가 없음", c.tool("start").stdout)                                   # changed code is not run
        self.assertEqual(c.calls("sbatch"), [])

    def test_what_keeps_a_job_back(self):
        c = self.ready()
        cases = {"판 다름": dict(FAKE_VERSIONS="3.11.9 1.26.4 1.7.3"), "판 다름 ": dict(FAKE_VERSIONS="3.10.20 2.0.0 1.7.3"), "squeue 실패": dict(FAKE_SQUEUE_FAILS="1"), "디스크 여유": dict(FAKE_FREE_KB=str(44 * 1048576)),
                 "sbatch 실패": dict(FAKE_SBATCH_FAILS="base")}
        for word, env in cases.items():
            r = c.tool("start", **env)
            self.assertIn(word.strip(), r.stdout, r.stdout + r.stderr)
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("✅ 냄", r.stdout)
        self.assertEqual(c.jobs(), {})
        self.assertEqual(c.tool("start nonsense").returncode, 2)

    def test_two_chains_beside_other_jobs(self):
        """Another calculation holds three cards and has three more waiting: told, not refused.  Ours hang in two chains, whatever becomes of the job in front."""
        c = self.ready(FAKE_SQUEUE_MORE=OTHERS, FAKE_SINFO="nodeA mix 0/80/0/80 gpu:rtx3090:4 gpu:rtx3090:4(IDX:0-3)")
        r = c.tool("start")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("다른 잡: 3 장 도는 중 · 3 장 몫 기다림 / 우리 잡: 0 장 도는 중 · 0 장 몫 기다림 (한도 5 장", r.stdout)
        self.assertIn("지금 쓸 수 있는 RTX 3090 0 장", r.stdout)
        self.assertEqual(self.sent(c), [("base", None), ("again", None), ("renumber", "990001"), ("shake", "990002")])
        self.assertIn("✅ 냄: job 990003 (eng2c_renumber) · job 990001 다음에 시작", r.stdout)
        self.assertIn(mk.LOOK_NOW, r.stdout)
        self.assertEqual({q["name"] for q in c.jobs().values()}, {f"eng2c_{q}" for q in mk.plan("2c")["lanes"]})
        self.assertEqual(c.calls("scancel"), [])
        r = c.tool("start")                                                                 # once more: they are all there already
        self.assertIn("같은 이름 잡이 이미 큐에 있음", r.stdout)
        self.assertEqual((r.returncode, len(c.calls("sbatch"))), (1, 4))
        self.assertIn("아직 큐에 있음", c.tool("collect").stdout)
        said = c.tool("status").stdout
        self.assertRegex(said, r"990003 eng2c_renumber PENDING .*Dependency")
        for lane in mk.plan("2c")["lanes"]:
            self.assertRegex(said, rf"(?m)^  {lane} +– 아직")                                                    # the gates, one line each, before anything else of the runner
        self.assertIn("3.2–4.3 시간", said)
        job = (c.d / "spool_990001.sh").read_text()
        for line in ("#SBATCH --partition=rtx3090", "#SBATCH --qos=rtx3090-5", "#SBATCH -N 1", "#SBATCH --gres=gpu:rtx3090:1", "#SBATCH --cpus-per-task=20", "#SBATCH --time=24:00:00", "#SBATCH --signal=B:TERM@600", "#SBATCH --no-requeue",
                     "#SBATCH --deadline=2027-01-02T00:00:00", "#SBATCH --output=logs/%x_%j.out"):
            self.assertIn(line + "\n", job)
        c2 = Cluster(self.d / "no_sinfo", SHIM, FAKE_SINFO="fails")
        self.assertIn("✅ 점검 모두 통과", c2.paste(with_repository(real_block())).stdout)                    # not to know the free cards keeps nothing back

    def test_what_is_left_goes_behind_the_end_of_our_lines(self):
        c = self.ready()
        r = c.tool("start", FAKE_SBATCH_FAILS="renumber")                                   # the third is refused: the first two go on, the rest is for the same line again
        self.assertEqual((r.returncode, [q for q, _ in self.sent(c)]), (1, ["base", "again", "renumber"]))
        self.assertIn("sbatch 실패 (renumber): sbatch: error: made up", r.stdout)
        self.assertIn("이미 건 2 개는 그대로 간다", r.stdout)
        self.assertEqual(len(c.jobs()), 2)
        c.tool("start")
        self.assertEqual(self.sent(c)[3:], [("renumber", "990001"), ("shake", "990002")])
        self.ended(c, "990001", "990002", "990004")                                         # one line is over (its bed was cut), in the other the last job still runs
        c.tool("start")
        self.assertEqual(self.sent(c)[5:], [("base", None), ("again", "990003"), ("shake", "990005")])           # the first starts at once, the next behind the one that runs
        self.ended(c, "990005", "990006", "990007")
        c.tool("start shake")                                                               # chosen by name
        self.assertEqual(self.sent(c)[8:], [("shake", None)])
        # someone took one of ours out of the queue by hand: the end of its line is the job before it, not simply the last number
        c = Cluster(self.d / "by_hand", SHIM)
        c.paste(with_repository(real_block()))
        c.tool("start")
        self.ended(c, "990003", state="CANCELLED")
        c.tool("start")
        self.assertEqual(self.sent(c)[4:], [("renumber", "990001")])

    def test_stop_touches_only_ours(self):
        c = self.ready(FAKE_SQUEUE_MORE=OTHERS)
        self.assertIn("낸 기록이 없음", c.tool("stop").stdout)
        c.tool("start")
        f = c.d / "jobs.json"
        jobs, sleeper = json.loads(f.read_text()), subprocess.Popen(["sleep", "60"])
        self.addCleanup(sleeper.kill)
        jobs["990001"].update(state="RUNNING", pid=sleeper.pid)
        f.write_text(json.dumps(jobs))
        with open(c.home / mk.RUN_FOLDER / "jobs.txt", "a") as fh:
            fh.write("777001 base t start -\n")                                               # a number that is not ours, written by whatever mistake
        r = c.tool("stop")
        self.assertEqual(sorted(q.split()[1:] for q in c.calls("scancel")), sorted([["--state=PENDING", q] for q in ("990002", "990003", "990004")] + [["--batch", "--signal=TERM", "990001"]]))
        self.assertEqual([q.split()[-1] for q in c.calls("scancel")][-1], "990001")          # first those that wait: they would start as soon as the running one ends
        self.assertEqual(sleeper.wait(10), -signal.SIGTERM)
        self.assertIn("지움 (시작 전): job 990003 (renumber)", r.stdout)

    def test_never_more_than_two_at_a_time(self):
        """The jobs really run here, with four cards free: two chains, and a job that fails does not hold the next one up."""
        c = Cluster(self.d / "runs", SHIM, FAKE_SLURM_RUNS="1", FAKE_SEATS="4")
        c.paste(with_repository(real_block()))
        (c.home / mk.RUN_FOLDER / "gpu2_run.py").write_text("import sys, time\nif sys.argv[1] == 'lanes':\n    print('base again renumber shake')\nelse:\n    time.sleep(0.6)\n    sys.exit(4 if sys.argv[2] == 'base' else 0)\n")
        self.assertEqual(c.tool("start").returncode, 0)
        c.wait(60)
        j = {q["name"][6:]: q for q in c.jobs().values()}
        self.assertEqual({k: (q["state"], q["code"]) for k, q in j.items()}, dict(base=("FAILED", 4), again=("COMPLETED", 0), renumber=("COMPLETED", 0), shake=("COMPLETED", 0)))
        self.assertEqual(max(q["beside"] for q in j.values()), 1)                            # at most one other of ours was running when a job began
        self.assertGreaterEqual(j["renumber"]["start"], j["base"]["end"])
        self.assertGreaterEqual(j["shake"]["start"], j["again"]["end"])


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

STAND_IN = '''
"""Stand-in for the engine: the same files, words and exit codes, no computing.  Behaviour by the name of the run."""
import argparse, json, os, signal, sys, time
from pathlib import Path
CODE_SHA256 = "x"
class Engine:
    n_pts, steps, n_lost = 7, 0, {None: 0}
    def __init__(self, transfer="single"): self.transfer = transfer if not os.environ.get("DEAF") else "single"
    def frame(self): return dict(stop=self.n_lost[None] > 5, surface_points_lost=self.n_lost[None])
    def run(self, n, v=0.0):
        time.sleep(float(os.environ.get("STEP_S", "0.002"))); self.steps += n
class bed: pass
def start(arch="cpu", threads=None, gpu_mem_gb=None): pass
class RunFiles:
    def __init__(self, rec): self.rec = rec
    def begin(self, head, entry): self.rec["parts"].append(entry); return entry
def bed_from_packing(**k): return k
def run_bed(b, out, engine_options=None, **k): return dict(b, options=engine_options, **k)
def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("cmd")
    for k in ("--name", "--out", "--arch", "--resume"): ap.add_argument(k)
    ap.add_argument("--frames", type=int, default=30); ap.add_argument("--list-fraction", type=float, default=1.0); ap.add_argument("--colours", type=int, nargs=2, default=[4, 9]); ap.add_argument("--stop-after", default="hold"); ap.add_argument("--transfer", default="single")
    a = ap.parse_args(argv)
    came = []; signal.signal(signal.SIGTERM, lambda n, _: came.append(n))
    start(a.arch)
    d = Path(a.out); r = d / f"{a.name}.json"
    rec = json.loads(r.read_text()) if r.exists() else dict(parts=[])
    if rec["parts"] and not a.resume: print("RUN_EXISTS", file=sys.stderr); return 2
    n = len(rec["parts"]) + 1; me = RunFiles(rec).begin({}, dict(part=n, frames=f"{a.name}.part{n}.frames.jsonl", status="RUNNING", used_to_step=None, settings=dict(transfer=a.transfer)))
    sim = Engine(a.transfer); state = json.loads(Path(a.resume).read_text()) if a.resume else dict(done=0)
    done = state["done"] if a.stop_after == state.get("phase", a.stop_after) else 0
    if a.colours[1] < state.get("colours", 0): print("STATE_WITH_MORE_COLOURS", file=sys.stderr); return 2
    def save(what, status, code):
        p = d / f"{a.name}.part{n}.state_{what}.npz"; p.write_text(json.dumps(dict(done=done, phase=a.stop_after, colours=a.colours[1])))
        me.update(status=status, used_to_step=done); rec.update(status=status, go_on_from=p.name, exit_code=code); r.write_text(json.dumps(rec)); return code
    if a.name == "crowded" and a.colours[1] < 12 and not a.resume: print("COLOURS_NOT_ENOUGH: needed now AM 3, SE 11; there 4, 9", file=sys.stderr); return 4
    rec.update(status="RUNNING", go_on_from=Path(a.resume).name if a.resume else None); r.write_text(json.dumps(rec))
    with open(d / me["frames"], "a") as fh:
        while done < a.frames:
            sim.run(20)
            if came: return save(f"stopped_step_{done}", "ENDED_BY_SIGNAL: 15", 143)
            done += 1; fh.write(json.dumps(dict(steps=done, part=n)) + "\\n"); fh.flush()
            if done == 5: save("step_5", "RUNNING", None)
            if a.name == "hungry" and done == 12 and a.list_fraction < 1.5: return save(f"stopped_step_{done}", "LIST_FULL: nodes, bodies, pairs needed now (9, 9, 9), room (8, 8, 8): list_fraction 1.30 at least, it was 1", 4)
            if a.name == "short": return save(f"stopped_step_{done}", "TARGET_NOT_REACHED: 0.1 of 0.3 GPa after 9 loading steps", 3)
            if a.name.startswith("broken") and done == 7 and not Path("mended").exists(): me["status"] = "SURFACE_POINTS_LOST: 9 of 9"; rec.update(status=me["status"], exit_code=5); r.write_text(json.dumps(rec)); return 5
            if a.name == "silent" and done == 3 and not Path("mended").exists(): os._exit(137)
    return save(f"end_{a.stop_after}", "OK", 0)
'''


FLIGHT = '''
"""Stand-in for V0: the numbers it is told to have."""
import argparse, os, common
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--arch"); ap.add_argument("--out"); a = ap.parse_args()
    eng = common.engine(); eng.start(a.arch); eng.Engine().run(20)
    if os.environ.get("BREAKS"): raise RuntimeError("made up")
    common.write("v0_flight", a.out, {}, {}, dict(momentum_change=float(os.environ.get("MOMENTUM", "1.1e-6")), shape_cells=0.0128), {})
'''
DIAGNOSIS = '''
"""Stand-in for the diagnosis: chooses the transfer itself, writes after every part, may break off in the middle."""
import argparse, os, common
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--arch"); ap.add_argument("--out"); a = ap.parse_args()
    eng = common.engine(); eng.start(a.arch); res = dict(complete=False, flights={}, account=dict(steps=2, **{k: dict(mean=v, uncertainty=1e-10) for k, v in dict(weights=0.0, sums=1e-10, quotient=float(os.environ.get("QUOTIENT", "-8.5e-9")), light=-8e-10, gather=-7e-10, all=-1e-8, all_with_transfer_double=1e-11).items()}))
    for name, transfer, slope in (("as_it_is", "single", -1e-8), ("true_quotient", "single", float(os.environ.get("TRUE", "-1.5e-9"))), ("double", "double", 1e-11)):
        eng.Engine(transfer).run(20)
        res["flights"][name] = dict(momentum_per_step=slope, spin_per_step=slope, ms_per_step=1.13 if transfer == "single" else 1.31)
        common.write("card_diagnosis", a.out, {}, {}, res, {})
        if os.environ.get("BREAKS_OFF"): raise RuntimeError("made up")
    common.write("card_diagnosis", a.out, {}, {}, dict(res, complete=True), {})
'''
SMALL_BED = '''
"""Stand-in for the small bed: the committed table of the processor, a little louder, or cut short."""
import argparse, os, common
from pathlib import Path
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--arch"); ap.add_argument("--out"); ap.add_argument("--run"); a = ap.parse_args()
    eng = common.engine(); eng.start(a.arch); eng.Engine().run(20)
    rows = (Path(__file__).parent / "out/small.csv").read_text().splitlines()
    more = float(os.environ.get("LOUDER", "0"))
    body = [",".join([q.split(",")[0], repr(float(q.split(",")[1]) + more), *q.split(",")[2:]]) for q in rows[2:]][:int(os.environ.get("FRAMES", "360"))]
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / "v7_base.csv").write_text("\\n".join(rows[:2] + body) + "\\n")
'''


class Runner(Temp):
    """Everything of the runner but the engine."""

    def setUp(self):
        super().setUp()
        self.run_ = self.d / "run"
        (self.run_ / "code/scripts").mkdir(parents=True)
        (self.run_ / "logs").mkdir()
        shutil.copy(HERE / "suyoung_3d_engine_gpu2_run.py", self.run_ / "gpu2_run.py")
        (self.run_ / "code/scripts/suyoung_3d_engine_v2.py").write_text(STAND_IN)
        (self.run_ / "code/scripts/taichi.py").write_text("import os, types\ncfg = types.SimpleNamespace(arch='Arch.x64', fast_math=os.environ.get('TI_FAST_MATH') != '0' or bool(os.environ.get('STUBBORN')))\n")
        known = self.run_ / "code" / mk.ENGINE_DIR / "known_solutions"
        (known / "out").mkdir(parents=True)
        shutil.copy(ROOT / mk.ENGINE_DIR / "known_solutions/common.py", known)
        shutil.copy(ROOT / mk.ENGINE_DIR / "known_solutions/out/v7_base_pair-local_gap_wall-local_gap.csv", known / "out/small.csv")
        (known / "v0_flight.py").write_text(FLIGHT)
        (known / "v7_numbering.py").write_text(SMALL_BED)
        (known / "diagnosis.py").write_text(DIAGNOSIS)
        self.go = "import sys; sys.path.insert(0, '.'); import gpu2_run as g; g.door = lambda p, lane: []; sys.exit(g.main(sys.argv[1:]))"

    def plan(self, lanes, **items):
        bed = lambda *a, **k: dict(kind="bed", args=list(a), **k)
        self.items = {q: dict(bed(), **items.get(q, {})) for v in lanes.values() for q in v}
        (self.run_ / "plan.json").write_text(json.dumps(dict(label="L", physics_result=False, stage=1, arch="cpu", code=dict(files={}), lanes=lanes, items=self.items)))

    def start(self, *words, **env):
        return subprocess.Popen([sys.executable, "-B", "-c", self.go, *words], cwd=self.run_, env=dict(os.environ, SLURM_JOB_ID="1", **env), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def call(self, *words, **env):
        p = self.start(*words, **env)
        said = p.communicate(timeout=120)[0]
        return p.returncode, said

    def item(self, name):
        return json.loads((self.run_ / f"out/items/{name}.json").read_text())

    def frames(self, name):
        rec = json.loads((self.run_ / f"out/beds/{name}.json").read_text())
        return [json.loads(q) for p in rec["parts"] for q in (self.run_ / "out/beds" / p["frames"]).read_text().splitlines()]

    def test_all_items_in_their_order_and_not_twice(self):
        self.plan(dict(x=["one", "two"]))
        self.assertEqual(self.call("lanes"), (0, "x\n"))
        code, said = self.call("job", "x")
        self.assertEqual(code, 0, said)
        self.assertEqual([self.item(q)["status"] for q in ("one", "two")], ["DONE", "DONE"])
        self.assertEqual([f["steps"] for f in self.frames("one")], list(range(1, 31)))
        self.assertEqual(json.loads((self.run_ / "out/clock/one.1.json").read_text())["steps"], 600)
        left = sorted(p.name for p in (self.run_ / "out/beds").glob("*.npz"))
        self.assertEqual(left, ["one.part1.state_end_hold.npz", "two.part1.state_end_hold.npz"])        # states on the way are gone, those at the end of a phase stay
        self.assertEqual(self.item("one")["states"][0]["sha256"], hashlib.sha256((self.run_ / "out/beds" / left[0]).read_bytes()).hexdigest())
        code, said = self.call("job", "x")
        self.assertEqual((code, len(self.item("one")["attempts"]), self.call("lanes")[1]), (0, 1, "\n"))

    def test_cut_and_gone_on(self):
        self.plan(dict(x=["one", "two"]), one=dict(args=["--frames", "150"]))
        for k in range(12):
            p = self.start("job", "x", STEP_S="0.02")
            t0 = time.time()
            while time.time() - t0 < 1.5 and p.poll() is None:
                time.sleep(0.02)
            if p.poll() is None:
                p.terminate()
            said = p.communicate(timeout=60)[0]
            self.assertIn(p.returncode, (0, rn.CUT), said)
            if p.returncode == 0:
                break
            self.assertEqual(json.loads((self.run_ / "out/lanes/x.json").read_text())["status"], "CUT")
            self.assertEqual(self.call("lanes")[1], "x\n")
        self.assertGreater(k, 0, "it was never cut")
        self.assertEqual([f["steps"] for f in self.frames("one")], list(range(1, 151)))                   # nothing twice, nothing left out
        self.assertEqual([f["steps"] for f in self.frames("two")], list(range(1, 31)))
        self.assertTrue(any(a.get("cut") for a in self.item("one")["attempts"]))

    def test_a_signal_between_two_items_ends_the_job(self):
        self.plan(dict(x=["one", "two"]))
        with mock.patch.multiple(rn, RUN=self.run_, OUT=self.run_ / "out", BEDS=self.run_ / "out/beds", door=lambda p, lane: []), mock.patch("builtins.print"):
            with mock.patch.object(rn, "run_item", side_effect=lambda name, item, arch, came, child: (rn.note(dict(rn.ledger(name), status="DONE")), came.append(15))):
                self.assertEqual(rn.job("x"), rn.CUT)
        self.assertEqual((self.item("one")["status"], (self.run_ / "out/items/two.json").exists()), ("DONE", False))

    def test_ended_without_a_word(self):
        """The machine went down: no end is written anywhere.  Before the first state the bed starts anew (the engine refuses a used name), after it the bed goes on."""
        self.plan(dict(x=["silent"]))
        self.call("job", "x")
        self.assertEqual(self.item("silent")["status"], "FAILED")                                          # the job itself lived on and saw it: that is a failure, told as such
        self.assertIn("exit_code", self.item("silent")["attempts"][0])
        (self.run_ / "mended").write_text("")
        rec = self.item("silent")
        (self.run_ / "out/items/silent.json").write_text(json.dumps(dict(rec, status="RUNNING")))           # as if the job had died with it
        self.assertEqual(self.call("lanes")[1], "x\n")
        code, said = self.call("job", "x")
        self.assertEqual((code, self.item("silent")["status"]), (0, "DONE"), said)
        self.assertEqual(len(list((self.run_ / "out/put_aside").iterdir())), 1)
        self.assertEqual([f["steps"] for f in self.frames("silent")], list(range(1, 31)))

    def test_another_plan_in_the_same_folder(self):
        """A newer block pasted over an older run: results of two plans are never mixed."""
        self.plan(dict(x=["one"]))
        self.go = self.go.replace("g.door = lambda p, lane: []", "g.subprocess.run = lambda *a, **k: type('R', (), dict(stdout='PROBE {\"arch\": \"x64\", \"svd_error\": 0.0, \"sum\": 499500.0}'))()")
        p = json.loads((self.run_ / "plan.json").read_text())
        p.update(versions=["%d.%d" % sys.version_info[:2], np.__version__, "1.7.3"], memory_mib=0)
        (self.run_ / "plan.json").write_text(json.dumps(p))
        self.go = self.go.replace("sys.exit", "g.importlib.metadata.version = lambda q: dict(numpy='%s', taichi='1.7.3')[q]; sys.exit" % np.__version__)
        code, said = self.call("job", "x")
        self.assertEqual(code, 0, said)
        self.assertEqual((self.run_ / "out/plan.sha256").read_text().strip(), hashlib.sha256((self.run_ / "plan.json").read_bytes()).hexdigest())
        before = sorted((q.name, q.read_bytes()) for q in (self.run_ / "out").rglob("*") if q.is_file())
        p["items"]["one"]["args"] = ["--frames", "31"]
        (self.run_ / "plan.json").write_text(json.dumps(p))
        for words in (("lanes",), ("job", "x"), ("pack", "r.tgz")):
            code, said = self.call(*words)
            self.assertNotEqual(code, 0)
            self.assertIn("다른 계획으로 낸 결과가 있다", said)
        self.assertEqual(sorted((q.name, q.read_bytes()) for q in (self.run_ / "out").rglob("*") if q.is_file()), before)

    def test_more_room(self):
        self.plan(dict(x=["hungry", "crowded"]))
        code, said = self.call("job", "x")
        self.assertEqual(code, 0, said)
        self.assertEqual(self.item("hungry")["room"], {"list-fraction": [1.74]})
        self.assertEqual([f["steps"] for f in self.frames("hungry")], list(range(1, 31)))
        self.assertEqual(self.item("crowded")["room"], dict(colours=[4, 13]))
        self.assertEqual([a["exit_code"] for a in self.item("crowded")["attempts"]], [4, 0])
        self.assertFalse(rn.more_room("SURFACE_POINTS_LOST", dict(room={})))

    def test_what_follows_a_bed_has_its_room(self):
        """The engine does not take a state into a run with fewer colours: the opening of a bed that got more on the way starts with as many."""
        self.plan(dict(x=["crowded", "crowded_open", "crowded_open0"]), crowded_open=dict(name="crowded", after=["crowded"], args=["--stop-after", "unload"]),
                  crowded_open0=dict(opens="crowded", after=["crowded"], args=["--stop-after", "unload"]))
        code, said = self.call("job", "x")
        self.assertEqual(code, 0, said + self.item("crowded_open").get("why", ""))
        self.assertEqual([len(self.item(q)["attempts"]) for q in ("crowded", "crowded_open", "crowded_open0")], [2, 1, 1])

    def test_used_up_limit_is_an_answer(self):
        self.plan(dict(x=["short", "one"]))
        self.assertEqual(self.call("job", "x")[0], 0)
        self.assertEqual([self.item(q)["status"] for q in ("short", "one")], ["NOT_REACHED", "DONE"])
        self.assertEqual([q["file"] for q in self.item("short")["states"]], ["short.part1.state_stopped_step_1.npz"])     # with more steps it could go on from there

    def test_failures(self):
        self.plan(dict(x=["broken1", "one", "broken2", "two"], y=["broken3", "after3", "three"]), broken2=dict(must=True), after3=dict(after=["broken3"]))
        code, said = self.call("job", "x")
        self.assertEqual(code, 1, said)
        self.assertEqual([self.item(q)["status"] for q in ("broken1", "one", "broken2")], ["FAILED", "DONE", "FAILED"])
        self.assertIn("SURFACE_POINTS_LOST", self.item("broken1")["why"])
        self.assertFalse((self.run_ / "out/items/two.json").exists())                                       # nothing after a 'must' that failed
        self.assertEqual(self.call("job", "y")[0], 1)
        self.assertEqual((self.item("three")["status"], (self.run_ / "out/items/after3.json").exists()), ("DONE", False))
        self.assertEqual(self.call("lanes")[1], "\n")                                                        # a failure is not tried again by itself
        self.assertEqual(self.call("job", "x")[0], 1)
        self.assertEqual(len(self.item("broken1")["attempts"]), 1)
        self.assertEqual(self.call("lanes", "--retry")[1], "x y\n")
        (self.run_ / "mended").write_text("")
        self.assertEqual(self.call("job", "x", "--retry")[0], 0)
        self.assertEqual([self.item(q)["status"] for q in ("broken1", "broken2", "two")], ["DONE"] * 3)
        p = json.loads((self.run_ / "plan.json").read_text())
        self.assertEqual(rn.blocked(p, dict(broken1="DONE", one="DONE", broken2="FAILED", two="NEW", broken3="FAILED", after3="NEW", three="NEW")), ["two", "after3"])

    PRECISE = dict(TI_FAST_MATH="0")
    GATE = dict(kind="problem", script="v0_flight.py", args=[], gate=True, env=PRECISE)

    def test_the_child_says_which_arithmetic_it_has(self):
        """Asked for per item, looked up in the child after Taichi has started, written into clock, receipt and ledger."""
        self.plan(dict(x=["one", "two", "ball"]), one=dict(env=self.PRECISE), ball=dict(self.GATE, gate=False))
        self.assertEqual(self.call("job", "x")[0], 0)
        read = lambda q: json.loads((self.run_ / "out" / q).read_text())
        self.assertEqual([read(f"clock/{q}.1.json")["fast_math"] for q in ("one", "two", "ball")], [False, True, False])
        self.assertEqual([read(f"beds/{q}.json")["parts"][0]["fast_math"] for q in ("one", "two")], [False, True])
        self.assertIs(read("ball/v0_flight.json")["fast_math"], False)
        self.assertEqual([self.item(q)["fast_math"] for q in ("one", "two", "ball")], [False, True, False])

    def test_precise_arithmetic_asked_for_and_not_got(self):
        self.plan(dict(x=["one", "ball", "two"]), one=dict(env=self.PRECISE), ball=dict(self.GATE, gate=False))
        code, said = self.call("job", "x", STUBBORN="1")
        self.assertEqual(code, 1, said)
        self.assertEqual([self.item(q)["status"] for q in ("one", "ball", "two")], ["FAILED", "FAILED", "DONE"])
        for q in ("one", "ball"):
            self.assertIn("OTHER_ARITHMETIC", self.item(q)["why"])
        self.assertEqual(json.loads((self.run_ / "out/clock/one.1.json").read_text())["steps"], 0)             # it stopped before its first step
        self.assertFalse((self.run_ / "out/beds/one.json").exists())
        self.assertFalse((self.run_ / "out/ball/v0_flight.json").exists())

    def test_the_engines_say_which_transfer_they_have(self):
        """Asked for per item: a known problem gets it from the runner (its script does not know of it), a bed on its command line.  Told by the engines that ran, not by what was
        asked; another one than asked for is a failure, at a gate too."""
        double = dict(self.GATE, gate=False, transfer="double")
        lanes, items = dict(x=["plain", "ball", "bed", "other"]), dict(plain=dict(double, transfer=None), ball=double, bed=dict(args=["--transfer", "double"]))
        self.plan(lanes, **items)
        self.assertEqual(self.call("job", "x")[0], 0)
        read = lambda q: json.loads((self.run_ / "out" / q).read_text())
        self.assertEqual([self.item(q)["transfer"] for q in lanes["x"]], ["single", "double", "double", "single"])
        self.assertEqual([read(f"clock/{q}.1.json")["transfer"] for q in lanes["x"]], ["single", "double", "double", "single"])
        self.assertEqual([read(f"{q}/v0_flight.json")["transfer"] for q in ("plain", "ball")], ["single", "double"])
        shutil.rmtree(self.run_ / "out")
        self.plan(dict(x=["gate", "one"], y=["bed"]), gate=dict(self.GATE, transfer="double"), bed=items["bed"])
        self.assertEqual([self.call("job", lane, DEAF="1")[0] for lane in "xy"], [rn.SHUT, 1])
        for q in ("gate", "bed"):
            self.assertEqual(self.item(q)["status"], "FAILED")
            self.assertIn("OTHER_TRANSFER: single, double asked for", self.item(q)["why"])
        self.assertEqual(self.call("job", "x", "--retry")[0], 0)
        self.assertEqual(self.call("lanes")[1], "\n")
        rec = self.item("gate")                                                                               # met, but by another engine than the one asked for now
        (self.run_ / "out/items/gate.json").write_text(json.dumps(dict(rec, transfer="single")))
        self.assertEqual(self.call("lanes")[1], "x\n")

    def test_the_diagnosis_is_told_and_keeps_nothing_back(self):
        """Its numbers stand on the screen as soon as they are there; when it breaks off, what it had comes home and the gates are asked all the same."""
        d = dict(kind="problem", script="diagnosis.py", args=[], env=self.PRECISE, diagnosis=True)

        def go(**env):
            shutil.rmtree(self.run_ / "out", ignore_errors=True)
            self.plan(dict(x=["diagnosis", "gate", "one"]), diagnosis=d, gate=self.GATE)
            return self.call("job", "x", **env)
        code, said = go()
        self.assertEqual(code, 0, said)
        self.assertEqual(self.item("diagnosis")["transfer"], "double + single")
        said = self.call("status")[1]
        for words in ("지금 그대로 -1.0e-08", "나눗셈만 바르게 -1.5e-09", "고친 엔진 +1.0e-11", "나눗셈 -8.5e-09", "까닭 = 나눗셈", "1.13 → 1.31 ms"):
            self.assertIn(words, said)
        f = self.run_ / "out/diagnosis/card_diagnosis.json"
        f.write_text(f.read_text()[:300])                                                                      # looked at while it is being written
        code, said = self.call("status")
        self.assertEqual(code, 0, said)
        self.assertIn("아직 모름", said)
        go(QUOTIENT="-1e-10", TRUE="-9.6e-9")
        self.assertIn("하나로 가르지 못함", self.call("status")[1])
        code, said = go(BREAKS_OFF="1")
        self.assertEqual((code, [self.item(q)["status"] for q in ("diagnosis", "gate", "one")]), (1, ["FAILED", "DONE", "DONE"]), said)
        self.assertIn("아직 모름", self.call("status")[1])
        self.assertIn("실패: diagnosis", self.call("pack", "r.tgz")[1])
        with tarfile.open(self.run_ / "r.tgz") as tf:
            self.assertEqual(list(json.loads(tf.extractfile("out/diagnosis/card_diagnosis.json").read())["result"]["flights"]), ["as_it_is"])
        go(MOMENTUM="5e-5")                                                                                    # a gate that stays shut: the diagnosis comes home too
        self.assertIn("문을 못 넘음: gate", self.call("pack", "r.tgz")[1])
        with tarfile.open(self.run_ / "r.tgz") as tf:
            self.assertTrue(json.loads(tf.extractfile("out/diagnosis/card_diagnosis.json").read())["result"]["complete"])

    def test_the_first_steps_tell_the_time_of_an_arm(self):
        self.plan(dict(x=["probe"]), probe=dict(times_the_arms=200000))
        self.assertNotIn("팔 하나", self.call("status")[1])
        self.assertEqual(self.call("job", "x")[0], 0)
        self.assertRegex(self.call("status")[1], r"등록 침대의 처음 600 걸음: 걸음마다 \d+\.\d ms → 팔 하나 약 \d+\.\d 시간 \(20 만 걸음으로 친 산술\)")
        self.assertIn("걸음마다 60.0 ms · 카드 메모리 8.8 GiB → 팔 하나 약 3.3 시간", rn.arm_words(dict(steps=200, median_s_per_step=0.06, card_memory_used_mib=9011), 200000))

    def test_which_cause_the_numbers_name(self):
        """The rule of plan2c.md: the part of the step that carries two thirds of the loss, and only when making the quotient true agrees with it."""
        def d(quotient, sums, true, lost=-1e-8, **more):
            part = lambda q: dict(mean=q, uncertainty=0.0)
            return dict(dict(account=dict(quotient=part(quotient), sums=part(sums), all=part(lost)), flights={k: dict(momentum_per_step=q) for k, q in (("as_it_is", lost), ("true_quotient", true))}), **more)
        for words, q in (("나눗셈", d(-8.5e-9, 1e-10, -1.5e-9)), ("단정밀도 합", d(1e-10, -8.5e-9, -1.0e-8)), ("하나로 가르지 못함", d(-8.5e-9, 1e-10, -9e-9)), ("하나로 가르지 못함", d(-5e-9, -4e-9, -5e-9)), ("하나로 가르지 못함", d(math.nan, 0.0, -1e-9)),
                         ("되풀이되지 않음", d(-1e-9, 0.0, -1e-9, lost=-1.5e-9)), ("아직 모름", d(-8.5e-9, 1e-10, -1.5e-9, flights={})), ("아직 모름", dict(flights={}))):
            self.assertIn(words, rn.cause(q), q)

    def lanes_with_gates(self):
        self.plan(dict(x=["gate", "one"], y=["gate_y", "two"]), gate=self.GATE, gate_y=self.GATE, one=dict(env=self.PRECISE, args=["--frames", "150"]), two=dict(env=self.PRECISE))

    def test_a_gate_that_is_met_is_not_asked_again(self):
        self.lanes_with_gates()
        self.assertRegex(self.call("status")[1], r"(?m)^  x +– 아직")
        p, t0 = self.start("job", "x", STEP_S="0.02"), time.time()
        while time.time() - t0 < 30 and not list((self.run_ / "out/beds").glob("one.part1.frames.jsonl")):
            time.sleep(0.02)
        p.terminate()
        p.communicate(timeout=60)
        self.assertEqual((p.returncode, self.item("gate")["status"], self.item("one")["status"]), (rn.CUT, "DONE", "CUT"))
        self.assertEqual([(q["item"], q["met"]) for q in self.item("gate")["lines"]], [("V0 운동량의 변화", True), ("V0 모양의 변화", True)])
        said = self.call("status")[1]
        self.assertRegex(said, r"(?m)^  x +✅ 넘음 .*운동량의 변화 1\.1e-06")
        self.assertIn("정밀한 셈", said)
        code, said = self.call("job", "x")                                                                    # goes on: the bed, not the gate
        self.assertEqual((code, self.item("one")["status"], len(self.item("gate")["attempts"])), (0, "DONE", 1), said)
        self.assertEqual([f["steps"] for f in self.frames("one")], list(range(1, 151)))

        rec = self.item("gate")                                                                               # met, but with another arithmetic than the one asked for now
        (self.run_ / "out/items/gate.json").write_text(json.dumps(dict(rec, fast_math=True)))
        self.assertEqual(self.call("lanes")[1].split("\n")[0], "x y")
        self.assertEqual(self.call("job", "x")[0], 0)
        self.assertEqual((len(self.item("gate")["attempts"]), self.item("gate")["fast_math"], len(self.item("one")["attempts"])), (2, False, 2))

    def test_a_job_cut_at_its_gate_asks_there_again(self):
        self.lanes_with_gates()
        with mock.patch.multiple(rn, RUN=self.run_, OUT=self.run_ / "out", BEDS=self.run_ / "out/beds"):
            rn.note(dict(rn.ledger("gate"), status="CUT", attempts=[dict(cut=True, seconds=1.0)]))
        self.assertEqual(self.call("job", "x")[0], 0)
        self.assertEqual((self.item("gate")["status"], len(self.item("gate")["attempts"]), self.item("one")["status"]), ("DONE", 2, "DONE"))

    def test_a_gate_that_is_not_met_closes_its_lane(self):
        for bad in ("5.2e-5", "nan"):
            shutil.rmtree(self.run_ / "out", ignore_errors=True)
            self.lanes_with_gates()
            code, said = self.call("job", "x", MOMENTUM=bad)
            self.assertEqual((code, self.item("gate")["status"]), (rn.SHUT, "NOT_MET"), said)
            self.assertFalse((self.run_ / "out/items/one.json").exists())
            self.assertFalse(list((self.run_ / "out/beds").glob("one*")))
            self.assertEqual(json.loads((self.run_ / "out/lanes/x.json").read_text())["status"], "GATE_NOT_MET")
            said = self.call("status")[1]
            self.assertRegex(said, r"(?m)^  x +⛔ 못 넘음 .*운동량의 변화 " + ("5\\.2e-05" if bad == "5.2e-5" else "nan") + r".*1e-05.*등록 침대는 시작하지 않았다")
            self.assertRegex(said, r"(?m)^  y +– 아직")
            self.assertRegex(said, r"(?m)^  one +NEW .*문이 닫혀 시작하지 않음")
            r = subprocess.run([sys.executable, "-B", "-c", self.go, "lanes"], cwd=self.run_, capture_output=True, text=True)
            self.assertEqual(r.stdout, "y\n")                                                                 # closed is closed: the same line starts nothing there
            self.assertIn("x: 문을 못 넘어 닫혀 있음", r.stderr)
            self.assertNotIn("retry", r.stderr)                                                               # asking again and again until it passes is not for the person at the screen
            self.assertEqual(self.call("job", "x")[0], rn.SHUT)
            self.assertEqual(len(self.item("gate")["attempts"]), 1)
        self.assertEqual(self.call("job", "y")[0], 0)                                                         # the other lane has a gate of its own
        code, said = self.call("pack", "r.tgz")                                                               # that is a whole answer: it can come home
        self.assertEqual(code, 0, said)
        self.assertIn("문을 못 넘음: gate", said)
        with tarfile.open(self.run_ / "r.tgz") as tf:
            man = json.loads(tf.extractfile("MANIFEST.json").read())
        self.assertEqual((man["complete"], man["not_met"], man["blocked"], man["failed"]), (True, ["gate"], ["one"], []))
        self.assertEqual(self.call("lanes", "--retry")[1].split("\n")[0], "x")
        self.assertEqual(self.call("job", "x", "--retry")[0], 0)
        self.assertEqual([self.item(q)["status"] for q in ("gate", "one")], ["DONE", "DONE"])

    def test_a_gate_that_breaks_down_closes_its_lane_too(self):
        self.lanes_with_gates()
        code, said = self.call("job", "x", BREAKS="1")
        self.assertEqual((code, self.item("gate")["status"]), (rn.SHUT, "FAILED"), said)
        self.assertFalse((self.run_ / "out/items/one.json").exists())
        self.assertEqual(json.loads((self.run_ / "out/lanes/x.json").read_text())["status"], "GATE_BROKE_DOWN")
        self.assertRegex(self.call("status")[1], r"(?m)^  x +⛔ .*스스로 멈춤.*등록 침대는 시작하지 않았다")
        code, said = self.call("job", "y", STUBBORN="1")                                                      # fast arithmetic at a gate that asks for the precise one
        self.assertEqual((code, self.item("gate_y")["status"]), (rn.SHUT, "FAILED"), said)
        self.assertIn("OTHER_ARITHMETIC", self.item("gate_y")["why"])

    def test_the_small_bed_at_the_gate(self):
        """Against the committed table of the processor, by the line and the code of the judge; a bed that stopped early is no answer."""
        gate = dict(self.GATE, script="v7_numbering.py", args=["--run", "base"], cpu_file=f"{mk.ENGINE_DIR}/known_solutions/out/small.csv")
        for env, status, words in ((dict(), "DONE", "0 kPa"), (dict(LOUDER="9e-5"), "DONE", "90 kPa"), (dict(LOUDER="1.1e-4"), "NOT_MET", "110 kPa"), (dict(FRAMES="200"), "FAILED", "200 프레임에서 멈춤")):
            shutil.rmtree(self.run_ / "out", ignore_errors=True)
            self.plan(dict(x=["gate", "one"]), gate=gate)
            code, said = self.call("job", "x", **env)
            rec = self.item("gate")
            self.assertEqual((code, rec["status"]), (0 if status == "DONE" else rn.SHUT, status), said)
            self.assertIn(words, rec["lines"][0]["value"] if status == "DONE" else rec["why"])

    def test_time_left(self):
        words = "load step 100000 height 12.000 um lid 0.0120 floor 0.0110 GPa unsolved 0 painted 1 0.050 s/step"
        self.assertAlmostEqual(rn.hours_left(words, 200000), 100000 * 0.050 / 3600)
        for no in (words.replace("load", "hold"), words.replace("100000", "210000"), "[Taichi] Starting on arch=cuda", ""):
            self.assertIsNone(rn.hours_left(no, 200000))
        self.assertIsNone(rn.hours_left(words, None))

    def test_opening_from_the_same_state_twice(self):
        self.plan(dict(x=["num", "num_open", "num_open0"]), num_open=dict(name="num", after=["num"], args=["--stop-after", "unload"]), num_open0=dict(opens="num", after=["num"], args=["--stop-after", "unload"]))
        code, said = self.call("job", "x")
        self.assertEqual(code, 0, said)
        resumed = {q: self.item(q)["attempts"][0]["command"][-1] for q in ("num_open", "num_open0")}
        self.assertEqual(set(resumed.values()), {"out/beds/num.part1.state_end_hold.npz"})
        self.assertEqual(sorted(p.name for p in (self.run_ / "out/beds").glob("*.npz")), ["num.part1.state_end_hold.npz", "num.part2.state_end_unload.npz", "num_open0.part1.state_end_unload.npz"])

    def test_old_rule_goes_through_the_engines_own_command_line(self):
        sys.path.insert(0, str(self.run_ / "code/scripts"))
        self.addCleanup(sys.path.remove, str(self.run_ / "code/scripts"))
        spec = importlib.util.spec_from_file_location("stand_in", self.run_ / "code/scripts/suyoung_3d_engine_v2.py")
        eng = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(eng)
        eng.main = lambda argv: self.got.append((argv, eng.run_bed(eng.bed_from_packing(cells=3), "o", engine_options=dict(touch_rule="none"), name="n"))) or 0
        self.got = []
        with mock.patch.dict(sys.modules, dict(suyoung_3d_engine_v2=eng)), mock.patch.object(rn, "write_clock"):
            self.assertEqual(rn.bed(True, "c", ["RUN"]), 0)
        self.assertEqual(self.got[0][1], dict(cells=3, old_colours=True, options=dict(contact_rule="legacy_pairwise"), name="n"))
        s = eng.Engine()
        s.n_lost = {None: 9}
        self.assertEqual(s.frame(), dict(stop=False, surface_points_lost=9))                                 # surface points play no part in that rule: counted, no stop

    def test_pack_takes_the_names_out(self):
        self.plan(dict(x=["one", "two"]))
        self.assertIn("NOT_FINISHED (덜 끝남): one two", self.call("pack", "r.tgz")[1])
        self.call("job", "x")
        home = self.d / "home_of_acct1234"
        home.mkdir()
        (self.run_ / "logs/eng_1.out").write_text(f"warning at {home}/x.py, {self.run_.resolve()}/y, user acct1234 on nodeA17 and nodeB3 (acct12345 is another word)\n")
        (self.run_ / ".hosts.x.1").write_text("nodeA17\n")
        (self.run_ / ".hosts.y.2").write_text("nodeB3.cluster\n")
        env = dict(HOME=str(home), USER="acct1234", LOGNAME="acct1234")
        code, said = self.call("pack", "r.tgz", **env)
        self.assertEqual(code, 0, said)
        with tarfile.open(self.run_ / "r.tgz") as tf:
            files = {m.name: (m, tf.extractfile(m).read()) for m in tf}
        self.assertEqual(files["logs/eng_1.out"][1].decode(), "warning at ~/x.py, <run>/y, user <user> on <host> and <host> (acct12345 is another word)\n")
        self.assertTrue(all((m.uid, m.gid, m.uname, m.gname) == (0, 0, "", "") for m, _ in files.values()))
        self.assertFalse([q for q in files if q.endswith(".npz")])
        man = json.loads(files["MANIFEST.json"][1])
        self.assertTrue(man["complete"])
        self.assertEqual([q["file"] for q in man["states_left_on_the_server"]], ["one.part1.state_end_hold.npz", "two.part1.state_end_hold.npz"])
        sums = dict(reversed(q.split("  ")) for q in files["SHA256SUMS"][1].decode().splitlines())
        self.assertEqual(sums, {q: hashlib.sha256(raw).hexdigest() for q, (_, raw) in files.items() if q != "SHA256SUMS"})
        (self.run_ / "out/beds/one.json").write_text("{")
        self.assertIn("NOT_READABLE", self.call("pack", "r.tgz", **env)[1])

    def test_the_clock_changes_nothing(self):
        """Places and centres read once per step: the arrays are those of the engine, and cannot be written into by mistake."""
        class Sim:
            steps, n_pts, reads = 0, 3, 0

            def run(self, n):
                self.steps += n

            def points(self):
                self.reads += 1
                return np.arange(9.0).reshape(3, 3) + self.steps

            def body_centre(self, b):
                return self.points()[b] * 2.0
        eng = type("E", (), dict(Engine=Sim))
        seen = rn.watch(eng, places=True)
        s = Sim()
        for _ in range(3):
            s.run(20)
            for _ in range(4):
                np.testing.assert_array_equal(s.points(), np.arange(9.0).reshape(3, 3) + s.steps)
                np.testing.assert_array_equal(s.body_centre(1), 2.0 * (np.arange(3.0, 6.0) + s.steps))
            s.body_centre(1)[0] = -1.0                                                                      # the caller's own copy
        self.assertEqual((s.reads, sum(n for n, _ in seen["runs"])), (3, 60))
        with self.assertRaises(ValueError):
            s.points()[0, 0] = 1.0


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

GATE_ITEMS = {"v0_flight.py": ["V0 운동량의 변화", "V0 모양의 변화"], "v2_block.py": ["V2 응력 (손으로 푼 해와의 가장 큰 차)"], "v7_numbering.py": ["작은 침대: GPU 와 CPU 의 뚜껑 압력 차"],
              "v3_spheres.py": ["V3 공 둘 24 칸: 힘 ↔ 유한요소 (2 칸부터 가장 큰 차)", "V5 같은 공 둘을 눌렀다 떼기: 되돌아온 일"]}


def gate_not_met(lane, momentum=5.2e-5, stage=2):
    """Change of a made-up return of block 2 or 2c: the ball of this lane lost too much momentum, and nothing after it was started."""
    def change(f):
        gate, names = f"gate_v0_{lane}", mk.plan(stage)["lanes"][lane]
        f[f"out/{gate}/v0_flight.json"]["result"].update(momentum_change=momentum)
        rec = f[f"out/items/{gate}.json"]
        rec.update(status="NOT_MET", why="V0 운동량의 변화")
        rec["lines"][0]["met"] = False
        for name in names[names.index(gate) + 1:]:
            for k in [k for k in f if re.match(rf"out/(items|clock|beds|logs)/{name}\.|out/{name}/", k)]:
                del f[k]
    return change


def made_up_diagnosis(engine):
    """What card_diagnosis.py would write if its expectations came true."""
    part = lambda q: dict(mean=q, uncertainty=4e-10)
    flights = dict(as_it_is=-1.0e-8, true_quotient=-1.5e-9, double_sums=2.5e-8, double_sums_true_quotient=-1.6e-9, double=-8e-12, double_and_point_speeds=3.6e-11, mixed_points=-9.7e-9, no_spin=-2.3e-8, other_mass=4.1e-9)
    return dict(problem="card_diagnosis", engine_sha256=engine, inputs={}, transfer="double + single", result=dict(
        complete=True, reciprocal=dict(numbers=8388608, too_small=0.13, too_large=0.0, mean_error=-6.0e-9, mean_error_of_the_nearest=1e-11, worst_in_last_digits=0.98),
        reciprocal_at_the_node_masses=dict(numbers=100000, too_small=0.12, too_large=0.0, mean_error=-8.4e-9, mean_error_of_the_nearest=1e-11, worst_in_last_digits=0.9),
        reciprocal_at_the_exact_node_masses=dict(numbers=100000, too_small=0.0, too_large=0.0, mean_error=2.6e-8, mean_error_of_the_nearest=2.6e-8, worst_in_last_digits=0.4),
        account=dict(steps=100, weights=part(-5e-11), sums=part(2e-10), quotient=part(-8.5e-9), light=part(-9e-10), gather=part(-8e-10), all=part(-1.005e-8), all_with_transfer_double=part(-6e-11)),
        flights={k: dict(points=17256, steps=2000, momentum_per_step=q, spin_per_step=None if k == "no_spin" else 0.8 * q, momentum_change=abs(2000 * q), ms_per_step=1.13 if "double" not in k else 1.31) for k, q in flights.items()}))


def made_up_return(folder, stage, change=lambda f: None):
    """A return of the real plan with made-up numbers that meet every line.  change: last touch on the files {name: object or text} before they are packed."""
    p = mk.plan(stage)
    f, ref = {"plan.json": p}, mk.ROOT / mk.ENGINE_DIR / "known_solutions" / "out"
    arch, engine = "cuda" if p["arch"] == "cuda" else "x64", p["code"]["files"][mk.ENGINE]
    for lane, names in p["lanes"].items():
        f[f"out/door.{lane}.json"] = dict(ok=True, arch_wanted=p["arch"], versions=["3.10.20", "1.26.4", "1.7.3"], probe=dict(arch=arch))
        f[f"out/lanes/{lane}.json"] = dict(status="DONE")
    for name, q in p["items"].items():
        f[f"out/items/{name}.json"] = dict(item=name, status="DONE", why="", states=[], attempts=[dict(log=f"{name}.1.log", seconds=60.0, exit_code=0)])
        f[f"out/logs/{name}.1.log"] = "Ran 54 tests in 200.1s\n\nOK (skipped=11)\n" if q["kind"] == "tests" else "done\n"
        opt = jd.options(q)
        if q["kind"] in ("problem", "bed"):
            f[f"out/clock/{name}.1.json"] = dict(arch=arch, points=1000, steps=400, engine_s=1.0, median_s_per_step=0.0025, **({} if stage == 1 else dict(fast_math=False)),
                                                 **(dict(transfer=rn.asked_transfer(q) or "double + single", card_memory_used_mib=9011) if stage == "2c" else {}))
        if q["kind"] == "volume":
            f[f"out/{name}/{name}.json"] = dict(arch=arch, steps=int(q["args"][0]), drift_of_ln_det_f_per_yielding_step=-6.1e-7, spread_between_points=1e-7)
        elif q["kind"] == "springback":
            f[f"out/{name}/{name}.json"] = dict(opened={e: dict(springback_pct=s, damp_unload=c) for e, s, c in (("num_base", 12.0, 0.05), ("num_base_open0", 31.0, 0.0))})
        elif q.get("diagnosis"):
            f[f"out/{name}/card_diagnosis.json"] = made_up_diagnosis(engine)
        elif q["kind"] == "problem" and q["script"] == "v7_numbering.py":
            text = (ref / "v7_base_pair-local_gap_wall-local_gap.csv").read_text().splitlines()
            shift = dict(base=0.0, again=3e-7, renumber1=2e-7, renumber2=1e-7, renumber3=2.5e-7, shake1=3.5e-7, shake2=2e-7, shake3=1e-7)[name[3:] if name.startswith("v7_") else "base"]
            rows = [r.split(",") for r in text[2:]]
            f[f"out/{name}/v7_{opt['--run']}_pair-local_gap_wall-local_gap.csv"] = "\n".join(text[:2] + [",".join([r[0], f"{float(r[1]) + 1e-7 + shift:.10g}", *r[2:]]) for r in rows]) + "\n"
        elif q["kind"] == "problem":
            stem = q.get("cpu") or q.get("coarser") or "v3_two_24c_pair-none_wall-local_gap"
            d = json.loads((ref / f"{stem}.json").read_text())
            d["engine_sha256"] = engine
            if q["script"] == "v3_spheres.py":
                d["problem"] = f"v3_{opt['--problem']}_{opt['--cells']}c_pair-{opt['--touch']}_wall-local_gap"
                d["inputs"].update(cells_per_diameter=int(opt["--cells"]), mach=float(opt["--mach"]), touch_rule=opt["--touch"], start_gap_cells=float(opt.get("--start-gap", 3.0)))
                if name in ("v3_two_84", "v3_one_84"):
                    d["result"]["worst_against_fe"] *= 0.7
                f[f"out/{name}/{d['problem']}.csv"] = (ref / f"{stem}.csv").read_text()
            f[f"out/{name}/{d['problem']}.json"] = d
        elif q["kind"] == "bed":
            made_up_bed(f, p, name, q, opt, arch)
        if q.get("gate"):                                                                                    # as the runner writes it
            lines = [dict(item=i, line="", value="", met=True) for i in GATE_ITEMS[q["script"]]]
            f[f"out/items/{name}.json"].update(fast_math=False, lines=lines, **(dict(transfer="double") if stage == "2c" else {}))
    change(f)
    root = Path(folder) / f"made_up_{time.time_ns()}"
    for name, doc in f.items():
        g = root / name
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(doc if isinstance(doc, str) else json.dumps(doc))
    (root / "gpu2_run.py").write_text("")
    target = root / f"gpu2_b{stage}_return.tgz"
    with mock.patch.multiple(rn, RUN=root, OUT=root / "out"), mock.patch.dict(os.environ, HOME=str(root / "nobody"), USER="zz", LOGNAME="zz"), mock.patch("getpass.getuser", return_value="zz"), mock.patch("socket.gethostname", return_value="zz"), mock.patch("sys.stdout", io.StringIO()):
        rn.pack(target, partial=True)
    return target


def made_up_bed(f, p, name, q, opt, arch):
    cells, engine_name = int(opt["--cells"]), q.get("name", name)
    solid = 0.80 + {6: 0.0, 8: 0.02, 12: 0.03, 16: 0.036}.get(cells, 0.0) - (0.2 if q.get("old_rule") else 0.0)
    wobble = dict(num_again=3e-7, num_renumber=2e-7, num_shake=4e-7).get(name, 0.0)
    settings = dict(target_gpa=float(opt["--target-gpa"]), platen_mach=float(opt["--mach"]), hold_steps=int(opt["--hold-steps"]), damp_hold=0.05, damp_unload=float(opt["--damp-unload"]) if "--damp-unload" in opt else None,
                    **(dict(transfer=opt["--transfer"], slow_at=0.75, slow_factor=0.25, servo_kp=0.5) if p["stage"] == "2c" else {}), code_sha256=p["code"]["files"][mk.ENGINE], old_program_sha256=mk.CODE["scripts/suyoung_3d_am_benchmark.py"], contact="legacy_pairwise" if q.get("old_rule") else "simultaneous", touch=opt["--touch"], wall_touch=opt["--wall-touch"],
                    material_1_SE_e_gpa=22.06, material_1_SE_sigma_y_gpa=0.30, material_0_AM_e_gpa=140.0)

    def frame(step, phase, h, press):
        return dict(steps=step, phase=phase, lid_height_um=h, p_lid_gpa=press, p_floor_gpa=press, solid_fraction=solid, porosity=1.0 - solid + 0.01, am_share_lid=None if q.get("old_rule") else 0.6, am_share_inside=0.9 - 0.005 * cells,
                    am_share_floor=None if q.get("old_rule") else 0.3, beyond_floor_pct=[0.0, 0.5], beyond_lid_pct=[0.0, 0.6], unsolved=0, iterated=100, surface_points_lost=0)
    load = [frame(20 * (i + 1), "load", 5.5 - 0.01 * i, 0.30 * (i / 299.0) ** 3 + wobble * math.sin(i)) for i in range(300)]
    hold = [frame(6000 + 20 * (i + 1), "hold", 2.51, 0.28) for i in range(5)]
    opened = [frame(6100 + 20 * (i + 1), "unload", 2.51 + 0.02 * i, max(0.0, 0.28 - 0.1 * i)) for i in range(6)]
    told = {} if p["stage"] == 1 else dict(fast_math=False)
    part = lambda n, run, frames, status, ended: dict(told, v_wall=6.0 * float(opt["--mach"]), part=n, run=run, id=f"{run}{n}", frames=f"{run}.part{n}.frames.jsonl", status=status, arch=arch, settings=settings, used_to_step=frames[-1]["steps"], last_step=frames[-1]["steps"], schedule=dict(ended=ended, detached=ended == "unload"))
    text = lambda frames: "".join(json.dumps(q) + "\n" for q in frames)
    if name == "probe":
        parts, load = [part(1, engine_name, load[:10], "MAX_FRAMES", None)], load[:10]
        f[f"out/beds/{engine_name}.part1.frames.jsonl"] = text(load)
    elif opt["--stop-after"] == "unload":
        first = dict(part(1, "num_base", hold, "OK", "hold"), settings=dict(settings, damp_unload=None))
        parts = [first, part(2, engine_name, opened, "OK", "unload")]
        f[f"out/beds/{engine_name}.part2.frames.jsonl"] = text(opened)
    else:
        parts = [part(1, engine_name, load + hold, "OK", "hold")]
        f[f"out/beds/{engine_name}.part1.frames.jsonl"] = text(load + hold)
    f[f"out/beds/{engine_name}.json"] = dict(name=engine_name, status=parts[-1]["status"], bed=dict(q["bed"]), parts=parts)


class Judge(Temp):
    def judged(self, stage, change=lambda f: None):
        t, text, verdict, r = jd.report(made_up_return(self.d, stage, change))
        return {q["item"]: q["met"] for q in t.rows}, text, verdict

    def refused(self, stage, change, word):
        with self.assertRaises(jd.Refused) as c:
            jd.report(made_up_return(self.d, stage, change))
        self.assertIn(word, str(c.exception))

    def test_the_load_share_of_am_is_the_one_inside(self):
        """Settled on 2026-12-23: read inside the bed; lid and floor stand next to it and never in its place.  The old program's 0.763 was read at the lid."""
        for stage, bed, row in ((1, "new08", "0.860 (0.600 · 0.300)"), (1, "old08", "0.860 (– · –)"), (2, "num_base", "0.860 (0.600 · 0.300)")):
            t, text, _, _ = jd.report(made_up_return(self.d, stage))
            self.assertIn("| AM 하중 몫: 안쪽 (뚜껑 · 바닥) |", text)
            self.assertTrue(any(q.startswith(f"| {bed} (") and "유지 끝" in q and f"| {row} |" in q for q in text.splitlines()), text)
        row = next(q for q in t.rows if q["part"] == "옛 값과" and "AM 하중 몫" in q["item"])
        self.assertEqual(row["item"], "AM 하중 몫 (침대 안쪽 · 유지 끝)")
        self.assertTrue(row["value"].startswith("0.860 "), row)
        self.assertIn("뚜껑 0.600 (옛 프로그램의 뚜껑 0.763) · 바닥 0.300", row["value"])
        self.assertIsNone(row["met"])
        self.assertFalse([q["item"] for q in t.rows if "뚜껑의 AM" in q["item"]])

    def test_the_tables_name_the_bed_that_was_run(self):
        for tiny, stage, bed, words in ((False, 1, "new08", "4 × 4 × 5.5 µm · AM 4 · SE 24 · 씨앗 101"), (False, 2, "num_base", "20 × 20 × 18 µm · AM 16 · SE 2,555 · 씨앗 101"), (True, 1, "new08", "2.5 × 2.5 × 3 µm · AM 4 · ")):
            self.assertIn(words, jd.bed_words(mk.plan(stage, tiny)["items"][bed]))
        self.assertIn("### C 의 표 — 작은 침대 (4 × 4 × 5.5 µm · AM 4 · SE 24 · 씨앗 101)\n", self.judged(1)[1])
        self.assertIn("### 네 팔 — 등록 침대 (20 × 20 × 18 µm · AM 16 · SE 2,555 · 씨앗 101)\n", self.judged(2)[1])

    def test_block_1_all_met(self):
        met, text, verdict = self.judged(1)
        lines = [q for q in met.values() if q is not None]
        self.assertEqual((len(lines), all(lines)), (13, True), text)
        self.assertIn("걸음마다 2.5 ms → 블록 2 의 팔 하나 약 0.1 시간", text)
        self.assertIn("블록 2 를 열 수 있다", verdict)
        self.assertIn("43 개 통과", text)
        self.assertIn("새 규칙: 12 ↔ 16 칸 · 유지 끝 고체 몫 | '가라앉음' = 차 < 0.01 | 차 0.0060 → 가라앉음", text)
        self.assertIn("옛 규칙: 8 ↔ 12 칸 · 유지 끝 고체 몫 | '가라앉음' = 차 < 0.01 | 차 0.0100 → ", text)
        self.assertIn("판 속도 0.50 배 → 유지 끝 고체 몫 +0.0000", text)
        self.assertIn("DEVELOPMENT_DATA_ONLY", text)
        self.assertNotIn("실행기는 지금 이 트리의 것과 다르다", text)
        other = self.d / "other_runner.py"
        other.write_text("")
        with mock.patch.object(rn, "__file__", str(other)):
            self.assertIn("실행기는 지금 이 트리의 것과 다르다", self.judged(1)[1])                                  # told, not refused: items and code are the same
        self.assertRegex(text, r"\| new16 \| 1,000 \| 400 \| 2\.50 \|")

    def test_block_2_all_met(self):
        met, text, verdict = self.judged(2)
        lines = [q for q in met.values() if q is not None]
        self.assertEqual((len(lines), all(lines)), (13, True), text)                                          # 6 at the gate of the first job, 2 at each of the others, 1 numbering
        self.assertIn("선 13 개 가운데 13 개를 넘었다", verdict)
        for lane in ("base", "again", "renumber", "shake"):
            self.assertIn(f"| 문 · {lane} | V0 운동량의 변화 · {lane} | ≤ 1e-05 | 2.5e-06 (CPU 2.5e-06) | 예 |", text)
        self.assertIn("정밀한 셈", text.splitlines()[3])                                                       # with which arithmetic: at the top
        self.assertIn("감쇠 0.05 → 12.0 % · 감쇠 0 → 31.0 %", text)
        self.assertIn("0.8200 ↔ 옛 프로그램 0.7327", text)

    def test_block_2c_all_met(self):
        met, text, verdict = self.judged("2c")
        lines = [q for q in met.values() if q is not None]
        self.assertEqual((len(lines), all(lines)), (13, True), text)                                          # the lines of block 2, not one more or less
        self.assertEqual({q for q in met if met[q] is not None}, {q for q, m in self.judged(2)[0].items() if m is not None})
        self.assertIn("선 13 개 가운데 13 개를 넘었다", verdict)
        self.assertIn("옮김: 모두 배정밀도 (double", text.splitlines()[4])
        for words in ("### 까닭 재기", "**까닭 = 나눗셈 (운동량 ÷ 질량)**", "| 나눗셈 | -8.5e-09 | 4e-10 |", "| 지금 그대로 | -1.0e-08 | -8.0e-09 | 1.13 |", "| 고친 엔진 | -8.0e-12 |", "| 회전 없음 | -2.3e-08 | – |",
                      "끝자리가 작게 틀림 13.0 % · 크게 틀림 0.0 %", "걸음마다 2.5 ms · 카드 메모리 8.8 GiB"):
            self.assertIn(words, text)
        self.assertNotIn("### 까닭 재기", self.judged(2)[1])

    def test_the_diagnosis_comes_home_in_every_case(self):
        """Broken off in the middle: what it had is shown, and the rest is judged.  No gate met: shown too.  A return that is not finished: refused, but for the diagnosis alone."""
        def broke_off(f):
            f["out/items/diagnosis.json"].update(status="FAILED", why="RuntimeError: made up")
            q = f["out/diagnosis/card_diagnosis.json"]["result"]
            q.update(complete=False, flights={k: q["flights"][k] for k in ("as_it_is",)})
        met, text, verdict = self.judged("2c", broke_off)
        self.assertIn("까닭 = 아직 모름", text)
        self.assertIn("RuntimeError: made up", text)
        self.assertIn("선 13 개 가운데 13 개를 넘었다", verdict)                                                  # it has no line, and takes none away
        met, text, _ = self.judged("2c", lambda f: (f["out/items/diagnosis.json"].update(status="FAILED", why="OUT_OF_MEMORY"), f.pop("out/diagnosis/card_diagnosis.json")))
        self.assertIn("아무것도 적지 못했다", text)

        def all_shut(f):
            for lane in mk.plan("2c")["lanes"]:
                gate_not_met(lane, stage="2c")(f)
        met, text, _ = self.judged("2c", all_shut)
        self.assertEqual(sum(q is False for q in met.values()), 4)
        self.assertIn("**까닭 = 나눗셈 (운동량 ÷ 질량)**", text)
        cut = made_up_return(self.d, "2c", lambda f: f["out/items/num_shake.json"].update(status="CUT"))
        with self.assertRaisesRegex(jd.Refused, "NOT_FINISHED: num_shake"):
            jd.report(cut)
        run = lambda *a: subprocess.run([sys.executable, "-B", str(HERE / "suyoung_3d_engine_gpu2_judge.py"), str(cut), *a], capture_output=True, text=True)
        self.assertEqual((run().returncode, run().stdout), (2, ""))
        self.assertIn("--diagnosis", run().stderr)
        r = run("--diagnosis")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("**까닭 = 나눗셈 (운동량 ÷ 질량)**", r.stdout)
        self.assertNotIn("넘었나", r.stdout)                                                                  # nothing else is judged

    def test_beds_made_with_another_transfer_are_not_compared(self):
        receipt = lambda name, q: lambda f: [p["settings"].update(transfer=q) for p in f[f"out/beds/{name}.json"]["parts"]]
        clock = lambda name, q: lambda f: f[f"out/clock/{name}.1.json"].update(transfer=q)
        self.refused("2c", receipt("num_again", "single"), "OTHER_TRANSFER: num_again")
        self.refused("2c", lambda f: (receipt("num_shake", "single")(f), clock("num_shake", "single")(f)), "OTHER_TRANSFER: num_shake")
        self.refused("2c", clock("gate_v0_renumber", "single"), "OTHER_TRANSFER: gate_v0_renumber")
        self.refused("2c", clock("gate_small", "double + single"), "OTHER_TRANSFER: gate_small")
        self.refused("2c", lambda f: [p["settings"].pop("transfer") for p in f["out/beds/num_base.json"]["parts"]], "OTHER_TRANSFER: num_base")
        self.refused("2c", lambda f: f["out/beds/num_renumber.json"]["parts"][0]["settings"].update(slow_factor=0.5), "OTHER_SETTINGS: num_renumber")
        # a plan of the future that asks for both kinds: told, and the two are not laid side by side
        plan = mk.plan("2c")
        at = plan["items"]["num_again"]["args"].index("--transfer")
        plan["items"]["num_again"]["args"][at + 1] = "single"

        def mixed(f):
            f["plan.json"] = plan
            receipt("num_again", "single")(f), clock("num_again", "single")(f)
        with self.assertRaisesRegex(jd.Refused, "DIFFERENT_TRANSFER: not compared: num_base double, num_again single"):
            jd.report(made_up_return(self.d, "2c", mixed), expected=plan)

    def test_returns_of_different_blocks_are_told_apart(self):
        self.refused("2c", lambda f: f["plan.json"].update(stage=2), "ANOTHER_PLAN")
        self.refused("2c", lambda f: f["out/gate_v0_base/v0_flight.json"].update(engine_sha256=mk.CODE[mk.ENGINE]), "ANOTHER_ENGINE")
        self.refused("2c", lambda f: f["out/beds/num_base.json"]["parts"][0]["settings"].update(code_sha256=mk.CODE[mk.ENGINE]), "OTHER_SETTINGS")
        self.refused(2, lambda f: f["out/gate_v0_base/v0_flight.json"].update(engine_sha256=mk.CODE_NOW[mk.ENGINE]), "ANOTHER_ENGINE")

    def test_what_came_home_from_block_1(self):
        """The shared lines over the recorded results of job 436469 give the recorded table, word for word."""
        D = ROOT / "docs/data/suyoung_3d_gpu2_b1_436469_20261223"
        rows, it, ref = {q["item"]: q for q in json.loads((D / "judge_b1.json").read_text())["rows"]}, mk.plan(1)["items"], ROOT / mk.ENGINE_DIR / "known_solutions/out"
        for name, file in (("v0", "v0_flight"), ("v2", "v2_block_16c_wall-local_gap"), ("v3_two_24", "v3_two_24c_pair-local_gap_wall-local_gap_unload")):
            got = rn.known_lines(it[name], json.loads((D / f"small/{file}.json").read_text())["result"], cpu=json.loads((ref / f"{it[name]['cpu']}.json").read_text())["result"])
            for q in got:
                self.assertEqual({k: rows[q["item"]][k] for k in ("item", "line", "value", "met")}, q)
        self.assertEqual([q["met"] for q in rn.known_lines(it["v0"], json.loads((D / "small/v0_flight.json").read_text())["result"])], [False, True])

    def test_the_gate_and_the_judge_ask_with_one_number(self):
        q = dict(momentum_change=2.5e-6, shape_cells=0.0128)
        self.assertTrue(all(k["met"] for k in rn.known_lines(mk.plan(2)["items"]["gate_v0_base"], q)))
        with mock.patch.dict(rn.LINES, momentum=1e-6):                                                        # moved in one place, moved in both
            self.assertFalse(rn.known_lines(mk.plan(2)["items"]["gate_v0_base"], q)[0]["met"])
            self.assertFalse(self.judged(1)[0]["V0 운동량의 변화"])

    def test_a_gate_that_was_not_met(self):
        met, text, verdict = self.judged(2, gate_not_met("again"))
        self.assertIs(met["V0 운동량의 변화 · again"], False)
        self.assertEqual([k for k, v in met.items() if v is False], ["V0 운동량의 변화 · again"])
        self.assertIn("again: 문을 못 넘어 등록 침대를 시작하지 않았다", text)
        self.assertNotIn("번호만 바꾼 짝", text)                                                                # there are no four beds to compare
        self.assertIn("문이 닫혔거나 앞의 것이 실패해 시작하지 않은 것: num_again", text)
        self.assertIn("| num_base (", text)                                                                   # what did run is shown
        met, text, _ = self.judged(2, gate_not_met("base"))
        self.assertIs(met["V0 운동량의 변화 · base"], False)
        self.assertNotIn("V2 응력", " ".join(met))                                                             # the rest of that gate was not asked either

        def broke_down(f):
            gate_not_met("shake")(f)
            f["out/items/gate_v0_shake.json"].update(status="FAILED", why="RuntimeError: made up")
            f["out/items/gate_v0_shake.json"].pop("lines")
            del f["out/gate_v0_shake/v0_flight.json"]
        met, text, _ = self.judged(2, broke_down)
        self.assertIn("기술 실패: RuntimeError: made up", text)
        self.assertIn("shake: 문의 시험이 스스로 멈춰 등록 침대를 시작하지 않았다", text)

    def test_the_gate_must_agree_with_the_judge(self):
        """A bed that ran although its ball was too slow, or a verdict of the runner that the numbers do not bear out: not judged."""
        def slow(f):
            f["out/gate_v0_shake/v0_flight.json"]["result"].update(momentum_change=5.2e-5)
        self.refused(2, slow, "GATE_DIFFERS: gate_v0_shake")

        def closed_for_nothing(f):
            gate_not_met("again", momentum=2e-6)(f)
        self.refused(2, closed_for_nothing, "GATE_DIFFERS: gate_v0_again")

        def another_line(f):                                                                                  # shut as it should be, but the record blames the other line
            gate_not_met("again")(f)
            for q, met in zip(f["out/items/gate_v0_again.json"]["lines"], (True, False)):
                q["met"] = met
        self.refused(2, another_line, "GATE_DIFFERS: gate_v0_again")

        def went_on_all_the_same(f):                                                                          # the record knows that the line was not met, and the bed ran
            slow(f)
            f["out/items/gate_v0_shake.json"]["lines"][0]["met"] = False
        self.refused(2, went_on_all_the_same, "NOT_FINISHED")                                                  # the runner itself does not count such a gate as met

        def shut_all_the_same(f):                                                                             # marked as not met, although its lines and its numbers are
            closed_for_nothing(f)
            f["out/items/gate_v0_again.json"]["lines"][0]["met"] = True
        self.refused(2, shut_all_the_same, "GATE_DIFFERS: gate_v0_again")

    def test_the_arithmetic_is_told_and_never_mixed(self):
        self.assertIn("적지 않았다", self.judged(1)[1].splitlines()[3])                                          # the runner of block 1 did not write it yet
        self.refused(2, lambda f: f["out/clock/num_again.1.json"].update(fast_math=True), "OTHER_ARITHMETIC: num_again")
        self.refused(2, lambda f: f["out/clock/gate_v0_base.1.json"].update(fast_math=True), "OTHER_ARITHMETIC: gate_v0_base")
        self.refused(2, lambda f: f["out/clock/num_again.1.json"].pop("fast_math"), "OTHER_ARITHMETIC: num_again")
        self.refused(2, lambda f: f["out/beds/num_shake.json"]["parts"][0].update(fast_math=True), "OTHER_ARITHMETIC: num_shake")

        def all_told(f, but=()):
            for k in f:
                if k.startswith("out/clock/"):
                    f[k]["fast_math"] = k.split("/")[2].split(".")[0] not in but
                elif re.fullmatch(r"out/beds/\w+\.json", k):
                    for q in f[k]["parts"]:
                        q["fast_math"] = k.split("/")[2].split(".")[0] not in but
        met, text, _ = self.judged(1, all_told)
        self.assertIn("빠른 셈", text.splitlines()[3])
        for one in ("v7_renumber2", "new12", "old08", "new08_slow"):                                           # two beds made with different ones are not compared
            self.refused(1, lambda f: all_told(f, but=(one,)), "DIFFERENT_ARITHMETIC")
        self.assertIn("셈이 섞여", self.judged(1, lambda f: all_told(f, but=("v3_one_84",)))[1].splitlines()[3])     # not compared with anything: told

    def test_every_line_can_be_missed(self):
        def result(name, **new):
            def change(f):
                f[next(q for q in f if q.startswith(f"out/{name}/") and q.endswith(".json"))]["result"].update(new)
            return change

        def louder(name, by):
            def change(f):
                k = next(q for q in f if q.startswith(f"out/{name}/v7_"))
                head, rows = f[k].splitlines()[:2], [q.split(",") for q in f[k].splitlines()[2:]]
                f[k] = "\n".join(head + [",".join([r[0], f"{float(r[1]) + by:.10g}", *r[2:]]) for r in rows]) + "\n"
            return change

        def everywhere(by):
            return lambda f: [louder(q, by)(f) for q in ("v7_base", "v7_again", "v7_renumber1", "v7_renumber2", "v7_renumber3", "v7_shake1", "v7_shake2", "v7_shake3")]
        cases = {"빠른 시험": lambda f: f.update({"out/logs/tests.1.log": "Ran 54 tests in 9s\n\nFAILED (failures=1)\n"}), "V0 운동량": result("v0", momentum_change=2e-5), "V0 모양": result("v0", shape_cells=0.021), "V2 응력": result("v2", floor_worst=0.0101),
                 "V3 공 둘 24 칸": result("v3_two_24", worst_against_fe=0.051), "V5": result("v3_two_24", work_back=0.94), "V5 ": result("v3_two_24", lowest_lid_load=-1e-9), "번호만 바꾼 짝": lambda f: [louder(f"v7_renumber{i}", 3e-6)(f) for i in (1, 2, 3)],
                 "작은 침대: GPU 와 CPU": everywhere(1.1e-4), "V3 공 둘 84 칸": result("v3_two_84", worst_against_fe=0.06), "V3 공 둘: 48 칸보다": result("v3_two_84", worst_against_fe=0.02),
                 "V3 공 하나 (벽) 84 칸": result("v3_one_84", worst_against_fe=0.06), "V3 공 하나 (벽): 48 칸보다": result("v3_one_84", worst_against_fe=0.04)}
        cases.update({"V2 응력 ": result("v2", floor_worst=math.nan), "번호만 바꾼 짝 ": louder("v7_shake2", math.nan), "V0 모양 ": result("v0", shape_cells=math.nan)})           # what is no number never passes

        def stopped_while_pressing(f):
            q = f["out/v3_two_24/v3_two_24c_pair-local_gap_wall-local_gap.json"]["result"]
            q.update(stopped="SURFACE_POINTS_LOST: 9 of 9 while pressing, d = 2.50 cells")
            [q.pop(k) for k in ("work_back", "lowest_lid_load", "lid_load_at_end")]
        cases["V5  "] = stopped_while_pressing
        for what, change in cases.items():
            met, text, verdict = self.judged(1, change)
            missed = [q for q, m in met.items() if m is False]
            self.assertTrue(any(q.startswith(what.strip()) for q in missed), (what, missed))
            self.assertLessEqual(len(missed), 2, (what, missed))
            self.assertIn("블록 2 를 열지 않는다", verdict)

        # Settled on 2026-12-23 before any result: the line between card and processor comes from the use of the pressure, not from the
        # shaken pairs; a miss of the numbering line that luck also gives stays a miss, but does not keep block 2 shut.
        met, text, verdict = self.judged(1, everywhere(4e-7))
        self.assertTrue(met["작은 침대: GPU 와 CPU 의 뚜껑 압력 차"], text)
        self.assertIn("블록 2 를 열 수 있다", verdict)
        met, text, verdict = self.judged(1, lambda f: [louder(f"v7_renumber{i}", 3e-7)(f) for i in (1, 2, 3)])
        self.assertEqual([q for q, m in met.items() if m is False], ["번호만 바꾼 짝 (뚜껑 압력 차의 평균 제곱근)"])
        self.assertIn("운으로도 나오는 크기", text)
        self.assertIn("블록 2 를 열 수 있다", verdict)
        self.assertIn("번호 줄은 못 넘음", verdict)

        def numbers_matter(f):
            k = "out/beds/num_renumber.part1.frames.jsonl"
            f[k] = "".join(json.dumps(dict(q, p_lid_gpa=q["p_lid_gpa"] + 1e-4)) + "\n" for q in map(json.loads, f[k].splitlines()))
        met, text, _ = self.judged(2, numbers_matter)
        self.assertEqual([k for k, m in met.items() if m is False], ["번호만 바꾼 짝 (뚜껑 압력 차의 평균 제곱근)"])
        self.assertIn("운으로 보기 어렵다", text)

    def test_a_failure_is_told_not_refused(self):
        def change(f):
            f["out/items/v3_one_84.json"].update(status="FAILED", why="SURFACE_POINTS_LOST: 9 of 9")
            for q in [q for q in f if q.startswith("out/v3_one_84/")]:
                del f[q]
        met, text, verdict = self.judged(1, change)
        self.assertIn("기술 실패: SURFACE_POINTS_LOST", text)
        self.assertIn("블록 2 를 열지 않는다", verdict)
        fails = lambda *names: lambda f: [f[f"out/items/{q}.json"].update(status="FAILED", why="CRASHED") for q in names]
        for names, opens in ((("new12",), False), (("probe",), False), (("v7_shake3",), False), (("old08", "old12", "volume", "v3_two_84_old"), True)):       # what only the old program does keeps nothing back
            met, text, verdict = self.judged(1, fails(*names))
            self.assertIn("기술 실패: CRASHED", text)
            self.assertEqual("블록 2 를 열 수 있다" in verdict, opens, names)

        def first_one_fails(f):
            for q in [q for q in f if q.startswith("out/") and not q.startswith("out/door") and "tests" not in q]:
                del f[q]
            f["out/items/tests.json"].update(status="FAILED", why="1 test failed")
        met, text, verdict = self.judged(1, first_one_fails)
        self.assertIn("앞의 것이 실패해 시작하지 않은 것: v0, v2", text)
        self.assertFalse(any(met.values()))
        self.assertIn("블록 2 를 열지 않는다", verdict)

    def test_a_bed_that_stopped_early(self):
        def change(f):
            k = "out/v7_shake2/v7_shake2_pair-local_gap_wall-local_gap.csv"
            f[k] = "\n".join(f[k].splitlines()[:200]) + "\n"
        met, text, _ = self.judged(1, change)
        self.assertIn("198 프레임에서 멈춤", text)

        def short(f):
            f["out/items/new16.json"].update(status="NOT_REACHED")
            f["out/beds/new16.json"]["parts"][0].update(status="TARGET_NOT_REACHED: 0.1 of 0.3 GPa", schedule=dict(ended=None))
        met, text, _ = self.judged(1, short)
        self.assertIn("새 규칙: 12 ↔ 16 칸 | 읽기 | 값 없음", text)
        self.assertIn("못 닿고 끝남", text)

    def test_incomplete_returns_are_refused(self):
        gone = lambda name: lambda f: f.pop(name)
        self.refused(1, lambda f: f["out/items/new16.json"].update(status="CUT"), "NOT_FINISHED: new16")
        self.refused(1, gone("out/items/v2.json"), "NOT_FINISHED: v2")
        self.refused(1, gone("out/beds/new12.json"), "MISSING")
        self.refused(1, gone("out/clock/v0.1.json"), "MISSING")
        self.refused(1, lambda f: f.update({"out/beds/new12.part1.frames.jsonl": f["out/beds/new12.part1.frames.jsonl"][:-300]}), "FRAMES_MISSING")
        self.refused(1, lambda f: f.update({"out/beds/new12.part1.frames.jsonl": "\n".join(q for i, q in enumerate(f["out/beds/new12.part1.frames.jsonl"].splitlines()) if i != 77) + "\n"}), "FRAMES_MISSING")
        self.refused(2, lambda f: f["out/beds/num_shake.json"]["parts"][0].update(schedule=dict(ended="load"), status="ENDED_BY_SIGNAL: 15"), "NOT_FINISHED: num_shake")
        good = made_up_return(self.d, 2)
        for cut in (good.read_bytes()[:-2000], b"", b"not a tar file"):
            f = self.d / "cut.tgz"
            f.write_bytes(cut)
            with self.assertRaises(jd.Refused):
                jd.report(f)

    def test_foreign_returns_are_refused(self):
        self.refused(1, lambda f: f["plan.json"]["items"]["new16"]["args"].append("--threads"), "ANOTHER_PLAN")
        self.refused(1, lambda f: f["out/door.b1.json"].update(probe=dict(arch="x64")), "ANOTHER_PROCESSOR")
        self.refused(1, lambda f: f["out/clock/v3_two_84.1.json"].update(arch="x64"), "ANOTHER_PROCESSOR")
        self.refused(1, lambda f: f["out/door.b1.json"].update(versions=["3.10.20", "2.0.0", "1.7.3"]), "OTHER_VERSIONS")
        self.refused(1, lambda f: f["out/v0/v0_flight.json"].update(engine_sha256="0" * 64), "ANOTHER_ENGINE")
        self.refused(1, lambda f: f["out/v3_two_84/v3_two_84c_pair-local_gap_wall-local_gap.json"]["inputs"].update(mach=0.02), "OTHER_INPUTS")
        self.refused(1, lambda f: f["out/beds/new08.json"]["bed"].update(pack_sha256="0" * 64), "ANOTHER_BED")
        self.refused(1, lambda f: f["out/beds/old08.json"]["parts"][0]["settings"].update(contact="simultaneous"), "OTHER_SETTINGS")
        self.refused(2, lambda f: f["out/beds/num_renumber.json"]["bed"].pop("renumbered"), "ANOTHER_BED")
        self.refused(2, lambda f: f["out/beds/num_again.json"]["bed"].update(shaken=1), "ANOTHER_BED")
        self.refused(2, lambda f: f["out/beds/num_base.json"]["parts"][0].update(arch="x64"), "ANOTHER_PROCESSOR")
        self.refused(2, lambda f: f["out/beds/num_base_open0.json"]["parts"][1]["settings"].update(damp_unload=0.05), "OTHER_SETTINGS")
        self.refused(1, lambda f: f.update({"plan.json": mk.plan(1, tiny=True)}), "ANOTHER_PLAN")                 # a trial made here is not a return

    def test_changed_files_are_refused(self):
        good = made_up_return(self.d, 1)

        def again(how):
            with tarfile.open(good) as tf:
                files = {m.name: tf.extractfile(m).read() for m in tf}
            how(files)
            out = self.d / "again.tgz"
            with tarfile.open(out, "w:gz") as tf:
                for name, raw in files.items():
                    ti = tarfile.TarInfo(name)
                    ti.size = len(raw)
                    tf.addfile(ti, io.BytesIO(raw))
            with self.assertRaises(jd.Refused) as c:
                jd.report(out)
            return str(c.exception)
        name = "out/v0/v0_flight.json"
        self.assertIn("FILES_CHANGED: " + name, again(lambda f: f.update({name: f[name].replace(b"2.46", b"1.46")})))
        self.assertIn("FILES_CHANGED: more.txt", again(lambda f: f.update({"more.txt": b""})))
        self.assertIn("FILES_CHANGED: " + name, again(lambda f: f.pop(name)))
        self.assertIn("MISSING: SHA256SUMS", again(lambda f: f.pop("SHA256SUMS")))
        self.assertIn("UNEXPECTED_MEMBER", again(lambda f: f.update({"../x": b""})))

    def test_command_line(self):
        good = made_up_return(self.d, 1)
        for args, want in (([str(good), "--save", str(self.d / "saved")], 0), ([str(self.d / "nothing.tgz")], 2), ([str(good), "--tiny"], 2)):
            r = subprocess.run([sys.executable, "-B", str(HERE / "suyoung_3d_engine_gpu2_judge.py"), *args], capture_output=True, text=True)
            self.assertEqual(r.returncode, want, r.stdout[-500:] + r.stderr[-500:])
        self.assertIn("| 부분 | 항목 | 선 | 값 | 넘었나 |", (self.d / "saved/judge_b1.md").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((self.d / "saved/judge_b1.json").read_text())["physics_result"], False)
        r = subprocess.run([sys.executable, "-B", str(HERE / "suyoung_3d_engine_gpu2_judge.py"), str(good), "--reference", str(self.d)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_difference_at_the_same_height(self):
        h = np.linspace(5.0, 2.0, 301)
        p = lambda h: 0.1 * (5.0 - h) ** 2
        self.assertEqual(jd.difference((h, p(h)), (h, p(h))), (0.0, 0.0))
        rms, top = jd.difference((h, p(h)), (h, p(h) + 3e-7))
        self.assertAlmostEqual(rms, 3e-7, delta=1e-12)
        other = np.concatenate([h[:150], h[149] - 0.0025 * np.arange(1, 500)])                                  # this lid slowed down one frame earlier: other heights, same bed
        self.assertLess(jd.difference((h, p(h)), (other, p(other)))[0], 2e-6)
        f = [dict(phase="load", lid_height_um=q, p_lid_gpa=0.1) for q in (3.0, 2.0, 2.0, 2.0)] + [dict(phase="hold", lid_height_um=1.9, p_lid_gpa=0.1)]
        self.assertEqual(jd.pressing(f)[0].tolist(), [3.0, 2.0])


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

@unittest.skipUnless(HERE_TAICHI, "Taichi not installed")
class Commands(Temp):
    """The commands of the real plans, given to the real programs, which are stopped before they compute."""

    def test_every_command_is_understood(self):
        import suyoung_3d_engine_v2 as eng

        class Enough(Exception):
            pass
        seen, of_2 = {}, {}
        for stage in (1, 2, "2c"):
            p, of_2 = mk.plan(stage), dict(seen)                                                             # at the end: what block 2 asked for, before 2c takes its names
            for name, q in p["items"].items():
                if q["kind"] == "bed":
                    got = {}
                    with mock.patch.object(eng, "start", lambda *a: got.update(start=a)), mock.patch.object(eng, "bed_from_packing", lambda **k: got.update(make=k) or k), mock.patch.object(eng, "renumber", lambda b, s: got.update(renumber=s)), \
                            mock.patch.object(eng, "shake", lambda b, s: got.update(shake=s)), mock.patch.object(eng, "run_bed", lambda b, out, **k: got.update(run=k) or dict(exit_code=0, parts=[{k: 0 for k in ("run", "part", "status", "go_on_from", "schedule", "wall_s", "s_per_step")}])), mock.patch("builtins.print"):
                        self.assertEqual(eng.main(["RUN", "--name", name, "--out", "out/beds", "--arch", p["arch"], *q["args"]]), 0)
                    seen[name] = got
                elif q["kind"] == "problem":
                    argv = [q["script"], "--arch", p["arch"], "--out", "o", *q["args"]]
                    folder = ROOT / mk.ENGINE_DIR / "known_solutions"
                    with mock.patch.object(sys, "path", [str(folder), *sys.path]), mock.patch.object(sys, "argv", argv), mock.patch.object(eng, "start", mock.Mock(side_effect=Enough)) as start, mock.patch("os.makedirs"):
                        with self.assertRaises(Enough):
                            rn.load_script(folder / q["script"]).main()
                    self.assertEqual(start.call_args[0][0], "cuda")
                    seen[name] = start.call_args[0]
        make, run = seen["num_shake"]["make"], seen["num_shake"]["run"]
        self.assertEqual((seen["num_shake"]["shake"], seen["num_renumber"]["renumber"], seen["num_base"].get("shake"), seen["num_base"].get("renumber")), (1, 1, None, None))
        self.assertEqual([make[k] for k in ("cells_per_d_se", "seed", "lx_um", "ly_um", "lz_um", "d_am_um", "n_am_target", "mu_am_am", "mu_am_se", "mu_se_se")], [8, 101, 20.0, 20.0, 18.0, 6.0, 16, 0.25, 0.25, 0.0])
        self.assertEqual([run[k] for k in ("target_gpa", "platen_mach", "stop_after", "hold_steps", "damp_hold", "damp_unload", "max_load_steps", "state_every_steps", "max_frames", "allow_change")], [0.30, 0.0025, "hold", 400, 0.05, None, None, 5000, None, None])
        self.assertEqual({k: run[k] for k in eng.LID_PROGRAM}, dict(slow_at=0.75, slow_factor=0.25, servo_kp=0.5))
        options = dict(touch_rule="local_gap", wall_touch_rule="local_gap", list_fraction=0.35)
        self.assertEqual([q["num_shake"]["run"]["engine_options"] for q in (of_2, seen)], [dict(options, transfer=k) for k in ("single", "double")])
        self.assertEqual([q["num_shake"]["start"] for q in (of_2, seen)], [("cuda", None, 9.0), ("cuda", None, 12.0)])
        for name in ("num_base", "num_again", "num_renumber", "num_shake", "num_base_open", "num_base_open0"):          # nothing else is different
            a, b = (json.loads(json.dumps({k: v for k, v in q[name].items() if k != "start"}, default=str)) for q in (of_2, seen))
            for q in (a, b):
                q["run"]["engine_options"].pop("transfer")
                q["run"].pop("name")
            self.assertEqual(a, b, name)
        self.assertEqual(seen["diagnosis"], ("cuda", None))
        self.assertEqual((seen["num_base_open"]["run"]["damp_unload"], seen["num_base_open0"]["run"]["damp_unload"], seen["num_base_open"]["run"]["stop_after"]), (0.05, 0.0, "unload"))
        self.assertEqual((seen["new16"]["make"]["cells_per_d_se"], seen["new16"]["make"]["lx_um"], seen["new08_slow"]["run"]["platen_mach"], seen["probe"]["run"]["max_frames"]), (16, 4.0, 0.00125, 10))
        self.assertEqual(seen["v3_two_84"], ("cuda", 1, 4.0))
        self.assertEqual({seen[q][0] for q in seen if q.startswith("gate_") or q == "diagnosis"}, {"cuda"})
        self.assertEqual(len([q for q in seen if q.startswith("gate_")]), 7)

    def test_the_real_taichi_obeys_or_the_run_stops(self):
        """TI_FAST_MATH=0 reaches Taichi and the receipt of the engine; a Taichi that computes fast all the same stops the run before its first step.  The transfer stands in both too."""
        run = self.d / "run"
        (run / "code").mkdir(parents=True)
        (run / "code/scripts").symlink_to(HERE)
        shutil.copy(HERE / "suyoung_3d_engine_gpu2_run.py", run / "gpu2_run.py")
        bed = ["bed", "--clock", "clock.json", "--", "RUN", "--name", "b", "--arch", "cpu", *mk.plan("2c", tiny=True)["items"]["num_again"]["args"], "--list-fraction", "3", "--max-frames", "1"]
        stubborn = "import sys, taichi as ti; i = ti.init; ti.init = lambda **k: i(**k, fast_math=True); sys.path.insert(0, '.'); import gpu2_run as g; sys.argv[0] = 'gpu2_run.py'; sys.exit(g.main(sys.argv[1:]))"
        for out, start, env, told in (("precise", ["gpu2_run.py"], dict(TI_FAST_MATH="0"), False), ("as_it_is", ["gpu2_run.py"], {}, True), ("stubborn", ["-c", stubborn], dict(TI_FAST_MATH="0"), None)):
            env = dict({k: v for k, v in os.environ.items() if k != "TI_FAST_MATH"}, TI_OFFLINE_CACHE_FILE_PATH=str(self.d / "cache"), **env)
            r = subprocess.run([sys.executable, "-B", *start, *bed, "--out", out], cwd=run, env=env, capture_output=True, text=True, timeout=600)
            if told is None:
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("OTHER_ARITHMETIC", r.stderr)
                self.assertFalse((run / out).exists())
            else:
                self.assertEqual(r.returncode, 0, r.stdout[-800:] + r.stderr[-800:])
                self.assertIs(json.loads((run / out / "b.json").read_text())["parts"][0]["fast_math"], told)
                self.assertIs(json.loads((run / "clock.json").read_text())["fast_math"], told)
                self.assertEqual([json.loads((run / out / "b.json").read_text())["parts"][0]["settings"]["transfer"], json.loads((run / "clock.json").read_text())["transfer"]], ["double", "double"])

    def test_the_known_problems_get_the_transfer(self):
        """The real ball, the real runner: the script is untouched, its engine has the transfer asked for, and the result says so."""
        run = self.d / "run"
        (run / "code").mkdir(parents=True)
        for name in ("scripts", "docs"):
            (run / "code" / name).symlink_to(ROOT / name)
        shutil.copy(HERE / "suyoung_3d_engine_gpu2_run.py", run / "gpu2_run.py")
        lost = {}
        for transfer in ("single", "double"):
            r = subprocess.run([sys.executable, "-B", "gpu2_run.py", "problem", "v0_flight.py", "--clock", "clock.json", "--transfer", transfer, "--set", "CELLS=6", "--", "--out", transfer], cwd=run,
                               env=dict(os.environ, TI_FAST_MATH="0", TI_OFFLINE_CACHE_FILE_PATH=str(self.d / "cache")), capture_output=True, text=True, timeout=600)
            self.assertEqual(r.returncode, 0, r.stdout[-800:] + r.stderr[-800:])
            d = json.loads((run / transfer / "v0_flight.json").read_text())
            self.assertEqual((d["transfer"], json.loads((run / "clock.json").read_text())["transfer"]), (transfer, transfer))
            lost[transfer] = d["result"]["momentum_change"]
        self.assertLess(lost["double"], 0.2 * lost["single"])

    def test_the_beds_are_those_of_the_plan(self):
        import suyoung_3d_engine_v2 as eng
        made = {}
        for stage, tiny in ((1, False), (1, True), (2, True), ("2c", True)):
            for name, q in mk.plan(stage, tiny)["items"].items():
                if q["kind"] == "bed" and not (name == "probe" and not tiny):                                   # the registered bed itself: 12.8 million points, checked once by hand (trial.md)
                    o = jd.options(q)
                    key = tuple(o[k] for k in ("--cells", "--lx", "--ly", "--lz", "--d-am", "--n-am", "--seed"))
                    if key not in made:
                        made[key] = eng.bed_from_packing(cells_per_d_se=int(o["--cells"]), seed=int(o["--seed"]), lx_um=float(o["--lx"]), ly_um=float(o["--ly"]), lz_um=float(o["--lz"]), d_am_um=float(o["--d-am"]), n_am_target=int(o["--n-am"])).info
                    self.assertEqual({k: made[key][k] for k in q["bed"] if k not in ("renumbered", "shaken")}, {k: v for k, v in q["bed"].items() if k not in ("renumbered", "shaken")}, name)


def same_as_in_one_go(test, back, ref, name):
    """Compares the frames of a run in a return with those of the same run in one go; returns what was compared, in words."""
    of_a_step = ("nodes_one", "nodes_two", "nodes_three_or_more", "weak_normals", "pairs_without_surface_points")          # counts of the last step alone; they are not in the state
    one = [json.loads(q) for q in (ref / f"{name}.part1.frames.jsonl").read_text().splitlines()]
    two = [f for f in back.frames(name) if f["phase"] != "unload"]
    ends = {q["used_to_step"] for q in back.receipt(name)["parts"][:-1]}                                             # a part that ended with the last step of a frame: the next one writes the record of that frame
    room = lambda rec: {q["list_fraction"] for q in rec["parts"]}
    other_room = room(back.receipt(name)) != room(json.loads((ref / f"{name}.json").read_text()))                    # list_use = the used part of the room
    drop = lambda f: {k: v for k, v in f.items() if not (k == "list_use" and other_room) and not (f["steps"] in ends and k in of_a_step)}
    test.assertEqual(len(one), len(two), name)
    for a, b in zip(two, one):
        test.assertEqual(drop(a), drop(b), name)
    cut = sum(f["steps"] in ends for f in two)
    return (f"{name}: {len(one)} frames, {len(back.receipt(name)['parts'])} parts in the return, 1 in the run in one go: every number the same" + (", but for list_use (the room was another one on purpose)" if other_room else "")
            + (f", but for the {len(of_a_step)} counts of a last step in {cut} frame(s) that a part ended with" if cut else ""))


BAD_MOMENTUM = '''
"""Only in the trial: after the ball of the lane named in FAKE_BAD_MOMENTUM has flown, its result gets the momentum that block 1 measured on the card."""
import atexit, json, os, sys
from pathlib import Path
def spoil():
    f = Path("out") / f"gate_v0_{os.environ['FAKE_BAD_MOMENTUM']}" / "v0_flight.json"
    if "v0_flight.py" in sys.argv + getattr(sys, "orig_argv", []) and f"out/gate_v0_{os.environ['FAKE_BAD_MOMENTUM']}" in getattr(sys, "orig_argv", []) and f.is_file():
        d = json.loads(f.read_text())
        d["result"]["momentum_change"] = 5.2421859808851035e-05
        f.write_text(json.dumps(d))
if os.environ.get("FAKE_BAD_MOMENTUM"):
    atexit.register(spoil)
'''


@unittest.skipUnless(SLOW and WITH_TAICHI, "slow part (--slow), needs Taichi")
class EndToEnd(Temp):
    """The whole way at tiny size.  The numbers mean nothing; that they come back, whole and the same, is what is tested."""

    def setUp(self):
        super().setUp()
        if KEEP:
            self.d = Path(KEEP) / self._testMethodName
            shutil.rmtree(self.d, ignore_errors=True)
            self.d.mkdir(parents=True)
        want = mk.VERSIONS
        r = subprocess.run([SERVER_PYTHON, "-c", "import importlib.metadata as m, sys; print('%d.%d' % sys.version_info[:2], m.version('numpy'), m.version('taichi'))"], capture_output=True, text=True)
        self.versions = r.stdout.split()
        shim = f'#!/bin/bash\nexec "{SERVER_PYTHON}" "$@"\n'
        self.patch = mock.patch.object(mk, "VERSIONS", self.versions) if self.versions != want else mock.patch.object(mk, "VERSIONS", want)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.c = Cluster(self.d / "home", shim, FAKE_SLURM_RUNS="1", FAKE_SEATS="4")
        (self.d / "made_up").mkdir()
        (self.d / "made_up/sitecustomize.py").write_text(BAD_MOMENTUM)
        self.c.env["PYTHONPATH"] = str(self.d / "made_up")
        self.addCleanup(self.stop_all)
        self.said = []

    def stop_all(self):
        """After a test that broke off: the jobs of this stand-in end as at a time limit."""
        for q in self.c.jobs().values():
            if q["state"] == "RUNNING" and q.get("pid"):
                os.kill(q["pid"], signal.SIGTERM)

    def say(self, what, r):
        self.said.append(f"$ {what}\n{r.stdout}{r.stderr}")
        return r

    def through(self, limits, **env):
        """Pastes, submits, lets the time limit cut the jobs, submits again with the same line until nothing is left.  Returns how many times something was cut."""
        r = self.say("(block 2c pasted)", self.c.paste(with_repository(mk.block(tiny=True))))
        self.assertIn("✅ 점검 모두 통과", r.stdout, r.stdout + r.stderr)
        self.assertEqual(self.c.jobs(), {})
        for i, limit in enumerate(limits):
            to_all = dict(FAKE_SIGNAL_ALL="1") if i % 2 else {}                                                  # both ways a queue may send it
            r = self.say(f"start    (time limit {limit} s, SIGTERM {20} s before, to {'every process' if to_all else 'the batch shell'})", self.c.tool("start", FAKE_LIMIT_S=str(limit), **to_all, **env))
            if "낼 것이 없음" in r.stdout:
                break
            self.assertIn("✅ 냄", r.stdout, r.stdout + r.stderr)
            self.c.wait(1200)
            self.say("status", self.c.tool("status"))
        self.assertIn("낼 것이 없음", r.stdout, "\n".join(self.said))
        r = self.say("collect", self.c.tool("collect"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        run = self.c.home / mk.RUN_FOLDER
        return run, run / "gpu2_b2c_return.tgz", sum(a.get("cut", False) for p in (run / "out/items").glob("*.json") for a in json.loads(p.read_text())["attempts"])

    def compare_with_an_uncut_run(self, run, names):
        """Every number of every frame of a bed that was cut = those of the same command in one go (one processor thread repeats bit for bit)."""
        p, ref = mk.plan("2c", tiny=True), self.d / "in_one_go"
        env = dict(self.c.env, TI_SKIP_VERSION_CHECK="ON", TI_OFFLINE_CACHE_FILE_PATH=str(self.d / "cache_in_one_go"))
        for name in names:
            q = p["items"][name]
            cmd = [SERVER_PYTHON, "-B", str(run / "gpu2_run.py"), "bed", "--clock", str(self.d / "c.json"), "--", "RUN", "--name", name, "--out", str(ref), "--arch", "cpu", *q["args"], "--list-fraction", "3"]
            r = subprocess.run(cmd, env=dict(env, **q.get("env", {})), capture_output=True, text=True, timeout=900)
            self.assertEqual(r.returncode, 0, r.stdout[-800:] + r.stderr[-800:])
        back = jd.Return(run / "gpu2_b2c_return.tgz", tiny=True)
        for name in names:
            self.said.append(same_as_in_one_go(self, back, ref, name))
        return back

    def finish(self, tgz, *more):
        r = self.say("judge", subprocess.run([sys.executable, "-B", str(HERE / "suyoung_3d_engine_gpu2_judge.py"), str(tgz), "--tiny", *map(str, more)], capture_output=True, text=True))
        if KEEP:
            (self.d / "said.txt").write_text("\n".join(self.said), encoding="utf-8")
        if self.versions == mk.VERSIONS and "GPU2_TEST_PYTHON" in os.environ:                                              # else the plan of this trial names other versions than the judge expects
            self.assertIn(r.returncode, (0, 1), r.stdout[-500:] + r.stderr[-500:])
        return r

    def test_block_2c(self):
        """Another calculation stands in the queue all the time, and four cards are free: ours never take more than two.  The ball of the job 'again' first gets the momentum
        that blocks 1 and 2 measured on the card: its gate stays shut, the job behind it in the same line goes on, the others go through, and the return is whole and can be
        judged.  Then that gate is asked again."""
        self.c.env["FAKE_SQUEUE_MORE"] = OTHERS
        run, tgz, cuts = self.through([60, 260, 210, 60, 100, 60, 60, 60] + [90] * 10 + [900] * 4, FAKE_BAD_MOMENTUM="again")       # cut in the diagnosis, at a gate, in the small bed, in the beds; the long ones: for a busy machine
        self.assertGreaterEqual(cuts, 4, "\n".join(self.said))
        item = lambda q: json.loads((run / f"out/items/{q}.json").read_text())
        seen = "\n".join(self.said)
        self.assertEqual(max(q["beside"] for q in self.c.jobs().values()), 1, seen)
        self.assertIn("다른 잡: 3 장 도는 중 · 3 장 몫 기다림", seen)
        self.assertEqual(self.c.calls("scancel"), [])
        self.assertEqual(item("gate_v0_again")["status"], "NOT_MET")
        self.assertRegex(seen, r"(?m)^  again +⛔ 못 넘음 .*운동량의 변화 5\.2e-05.*등록 침대는 시작하지 않았다")
        self.assertRegex(seen, r"(?m)^  shake +✅ 넘음 ")
        self.assertFalse(list((run / "out/beds").glob("num_again*")))
        found = item("diagnosis")
        self.assertEqual((found["status"], found["attempts"][0]["cut"], item("probe")["status"]), ("DONE", True, "DONE"))                         # cut in the middle, done again
        self.assertRegex(seen, r"까닭 = (줄어듦이|하나로|나눗셈|단정밀도)")                                              # forty steps of a coarse ball are noise: which one, says nothing
        self.assertEqual(set(json.loads((run / "out/diagnosis/card_diagnosis.json").read_text())["result"]["flights"]), set(rn.FLIGHTS))
        self.assertRegex(seen, r"등록 침대의 처음 200 걸음: 걸음마다 ")
        with mock.patch.object(jd.mk, "VERSIONS", self.versions):
            t, text, verdict, _ = jd.report(tgz, tiny=True)
        self.assertEqual([q["item"] for q in t.rows if q["met"] is False], ["V0 운동량의 변화 · again"], text)
        self.assertIn("again: 문을 못 넘어 등록 침대를 시작하지 않았다", text)
        self.assertIn("### 까닭 재기", text)
        self.say("judge (one gate not met)", subprocess.run([sys.executable, "-B", str(HERE / "suyoung_3d_engine_gpu2_judge.py"), str(tgz), "--tiny"], capture_output=True, text=True))
        before = {q: len(item(q)["attempts"]) for q in ("diagnosis", "probe", "gate_v0_base", "gate_v2", "gate_v3", "gate_small", "gate_v0_renumber", "gate_v0_shake")}

        for i in range(6):                                                                                     # the same gate once more, now with the ball as it flies
            r = self.say(f"start again{' retry' if i == 0 else ''}    (without the made-up momentum)", self.c.tool(f"start again{' retry' if i == 0 else ''}", FAKE_LIMIT_S="75"))
            if "낼 것이 없음" in r.stdout:
                break
            self.c.wait()
        self.say("status", self.c.tool("status"))
        self.assertEqual((item("gate_v0_again")["status"], item("num_again")["status"]), ("DONE", "DONE"), "\n".join(self.said))
        self.assertEqual(self.say("collect", self.c.tool("collect")).returncode, 0)

        cut_beds = [q for q in ("num_base", "num_again", "num_renumber", "num_shake") if any(a.get("cut") for a in item(q)["attempts"])]
        self.assertTrue(cut_beds)
        for q, n in before.items():                                                                            # what is done, a gate that was met too, is not asked again when its job goes on
            rec = item(q)
            self.assertEqual((rec["status"], len(rec["attempts"]), [a.get("cut") for a in rec["attempts"]][-1]), ("DONE", n, False), q)
        self.said.append(f"cut and gone on: beds {', '.join(cut_beds)}; times each item before the beds was started: {before} (more than once only where the cut came while it ran, or where its lists had to grow)")
        back = self.compare_with_an_uncut_run(run, ["num_base", "num_again", "num_renumber", "num_shake"])
        self.assertEqual({back.arithmetic(q) for q in back.items if q != "springback"}, {False})
        self.assertEqual({back.transfer(q) for q in back.items if q not in ("springback", "diagnosis")}, {"double"})
        start = [next(q["used_to_step"] for q in reversed(back.receipt(name)["parts"]) if q["settings"]["damp_unload"] is None) for name in ("num_base_open", "num_base_open0")]
        self.assertEqual(start[0], start[1])                                                                            # both openings from the same end of the hold
        more = {q: item(q)["room"] for q in ("num_base", "num_again", "num_renumber", "num_shake")}
        self.assertTrue(all("list-fraction" in q for q in more.values()), more)                                          # the lists were too short on the way: stopped, given more, gone on, same numbers
        self.said.append(f"room given on the way: {more}")
        t, text, verdict, r = jd.report(tgz, tiny=True)
        self.assertIn("감쇠 0.05 →", text)
        self.assertIn("감쇠 0 →", text)
        self.assertEqual([q["item"] for q in t.rows if q["met"] is False], [], text)                                     # every gate, and the numbering: one thread, other numbers, same answer to the bit
        self.assertIn("정밀한 셈", text.splitlines()[3])
        self.assertIn("배정밀도", text.splitlines()[4])
        with self.assertRaises(jd.Refused):                                                                             # never taken for a return of the cluster
            jd.report(tgz)
        self.said.append(text)
        self.finish(tgz)

    def test_stopped_by_the_tool_and_what_a_dead_node_leaves(self):
        """'stop' ends a job with its state saved.  A copy of the run folder, taken while the job runs, is what stays on the disk when the node goes down at that moment:
        the copy goes on from its last state and comes to the same numbers as the original."""
        self.say("(block 2c pasted)", self.c.paste(with_repository(mk.block(tiny=True))))
        run = self.c.home / mk.RUN_FOLDER
        beds = run / "out/beds"

        def until(lines, after=0):
            """Until the newest part of the run (a later one than 'after') has this many frames; returns its number.  (The first part stops at once: its lists are too short on purpose.)"""
            t0 = time.time()
            while True:
                part, f = max(((int(q.name.split(".part")[1].split(".")[0]), q) for q in beds.glob("num_again.part*.frames.jsonl")), default=(0, None))
                if part > after and f.read_bytes().count(b"\n") >= lines:
                    return part
                self.assertLess(time.time() - t0, 180, f"part {part}")
                time.sleep(0.05)
        r = self.say("start again", self.c.tool("start again"))
        self.assertIn("✅ 냄", r.stdout, r.stdout + r.stderr)
        stopped = until(30)
        r = self.say("stop", self.c.tool("stop"))
        self.assertIn("SIGTERM 보냄", r.stdout, r.stdout + r.stderr)
        self.c.wait()
        rec = json.loads((beds / "num_again.json").read_text())
        self.assertEqual((rec["status"], rec["exit_code"]), ("ENDED_BY_SIGNAL: 15", 143))
        self.say("start again", self.c.tool("start again"))
        until(45, after=stopped)
        other = Cluster(self.d / "after_the_node_died", (self.c.home / "gpu-venv/bin/python").read_text(), FAKE_SLURM_RUNS="1")
        shutil.copytree(run, other.home / mk.RUN_FOLDER, ignore=shutil.ignore_patterns("*.tmp", "ticache"))
        self.c.wait()                                                                                       # the original runs through
        dead = other.home / mk.RUN_FOLDER / "out"
        self.assertEqual(json.loads((dead / "beds/num_again.json").read_text())["status"], "RUNNING")
        r = self.say("status (after the node died)", other.tool("status"))
        self.assertRegex(r.stdout, r"eng2c_again 없음")
        self.say("start again (after the node died)", other.tool("start again"))
        other.wait()
        self.assertEqual(json.loads((dead / "items/num_again.json").read_text())["status"], "DONE", "\n".join(self.said))
        parts = json.loads((dead / "beds/num_again.json").read_text())["parts"]
        self.assertEqual([q["status"].split(":")[0] for q in parts], ["LIST_FULL", "ENDED_BY_SIGNAL", "NO_END_WRITTEN", "OK"])

        def frames(folder):
            made = type("Made", (), dict(files={f"out/beds/{p.name}": p.read_bytes() for p in folder.glob("*.jsonl")}, receipt=lambda self, name: json.loads((folder / f"{name}.json").read_text())))()
            return jd.Return.frames(made, "num_again")
        self.assertEqual(frames(dead / "beds"), frames(beds))
        self.assertEqual([len(json.loads((q / "items/gate_v0_again.json").read_text())["attempts"]) for q in (run / "out", dead)], [1, 1])       # met once in this folder: not asked again, there or here
        self.said.append(f"after the node died: {len(frames(beds))} frames, parts {[(q['status'].split(':')[0], q['used_to_step']) for q in parts]}: every number as in the run that went on")
        if KEEP:
            (self.d / "said.txt").write_text("\n".join(self.said), encoding="utf-8")


def main():
    global KEEP
    if "--keep" in sys.argv:
        at = sys.argv.index("--keep")
        KEEP = str(Path(sys.argv[at + 1]).resolve())
        del sys.argv[at:at + 2]
    unittest.main(argv=[a for a in sys.argv if a != "--slow"], verbosity=1)


if __name__ == "__main__":
    main()
