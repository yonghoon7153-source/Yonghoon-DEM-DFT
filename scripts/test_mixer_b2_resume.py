#!/usr/bin/env python3
"""Tests for the mixer B2 resume block (docs/data/mixer_b2_resume_20261208/) — fake Slurm + fake LIGGGHTS dry run.

  python3 scripts/test_mixer_b2_resume.py                       # all groups
  python3 scripts/test_mixer_b2_resume.py --python <python3.8>  # run the TOOL with another interpreter (ibb conda may be 3.8)
  python3 scripts/test_mixer_b2_resume.py --log FILE            # write the dry-run transcript (temp paths replaced by <tmp>)
  python3 scripts/test_mixer_b2_resume.py --keep                # keep the temp trees

Groups
  S  static: block freshness, DEM1 paste rules (no bang, no tab, no CR, quoted heredocs, md5 gate), base64 payload =
     scripts/make_mixer_resume.py bytes, embedded constants = committed B2 receipts, no ibb address / home path in new files
  U  unit: walltime rule, dump overlap diff (identical / differs / truncated), checkpoint parity, progress rule
     L = max(log, last complete dump), dump completeness, restart header reader = scripts/mixer_exact_frames.py
  D  dry run 1 (main): the block installs the tool and runs find; find stops; prepare; smoke (one FAIL, one retry);
     start only after all three smoke PASS; live monitors collect; resumed returns checked the way the operator's
     LOCAL step checks a return; overlap report; sbatch audit
  E  dry run 2: older-checkpoint choice, prepare refused while find has a problem, start --no-monitor,
     collect stops (fr_pair sha / API / bundle format), manual collect = RECOVERY_ONLY
  R  dry run 3 = the 12-08 ibb find numbers: log.liggghts of all three arms ends at 6,830,000 (thermo lines buffered and
     lost at the TIMEOUT kill) while the dumps go on to 214 / 222 / 210 frames; a/b sizes and times as find printed them,
     dump times from the observed minutes per frame (24.79 / 12.86 / 8.69).  Progress L must come from the dumps
     (CLAUDE.md resume checklist (1)); then prepare, smoke (copy folder with the stale log), start (--time), collect;
     plus stops: checkpoint written after the last dump, forged restart header, restart time outside its dumps
  M  scripts/make_mixer_resume.py --selftest

Nothing here talks to a real scheduler: sbatch / squeue / sacct / ldd / mpirun / lmp_mpi are fakes in a temp PATH.
"""
import argparse
import base64
import calendar
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import time

REPO = Path(__file__).resolve().parents[1]
KIT = REPO / "docs/data/mixer_b2_resume_20261208"
TOOL = KIT / "mixer_b2_resume.py"
WRAP = KIT / "mb2r.sh"
BLOCK = KIT / "block.txt"
MAKE_BLOCK = KIT / "make_block.py"
MMR = REPO / "scripts/make_mixer_resume.py"
LIBS = ("mixer_b1_pair_ibb.py", "mixer_rotation_n0_ibb.py", "mixer_e0_pilot_ibb.py")
JOB_START = REPO / "docs/reviews/mixer_first8_launch_preparation_20261106/job_start.py.txt"
LADDER = REPO / "docs/reviews/mixer_ladder_pair_20261124/ladder.py"
PLANNED = REPO / "docs/reviews/mixer_first8_launch_preparation_20261106/planned_assets"
SUPP = REPO / "docs/reviews/agy_supp_20261206/04_mixer_b2"
B2S4_RETURN = REPO / "docs/data/mixer_b2s4_return_20261208"
AMEND = REPO / "docs/reviews/mixer_b2_multiseed_20261202/amendment_resume_draft_20261208.md"
TESTPIN = "0123456789abcdef0123456789abcdef01234567"
DE = 32976
RUN_TOTAL = 7716595

RESULTS = []
TRANSCRIPT = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(("  ✓ " if ok else "  ✗ ") + name + ("" if ok or not detail else "\n      — " + str(detail)[-1500:]), flush=True)
    return bool(ok)


def skip(name, why):
    print("  · " + name + " — 건너뜀: " + why, flush=True)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha_b(data):
    return hashlib.sha256(data).hexdigest()


def jdump(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


# ───────────────────────── fake programs ─────────────────────────
FAKE_LMP = r'''#!@PY@
# fake LIGGGHTS for scripts/test_mixer_b2_resume.py — only the commands the B2 decks use
import hashlib, json, math, os, sys, time


def logical(text):
    out, cur = [], ""
    for raw in text.split("\n"):
        line, q, cut = raw, False, None
        for i, ch in enumerate(line):
            if ch == '"':
                q = not q
            elif ch == "#" and not q:
                cut = i
                break
        if cut is not None:
            line = line[:cut]
        line = line.rstrip()
        if line.endswith("&"):
            cur += line[:-1] + " "
            continue
        cur += line
        if cur.strip():
            out.append(cur.strip())
        cur = ""
    return out


def main():
    args = sys.argv[1:]
    deck = args[args.index("-in") + 1]
    logname = args[args.index("-log") + 1] if "-log" in args else "log.liggghts"
    stop_at = int(os.environ.get("FAKE_STOP_AT_STEP") or 0)
    t0 = os.environ.get("FAKE_T0")
    sps = float(os.environ.get("FAKE_SPS") or 0.0245)
    parts = os.getcwd().split(os.sep)
    diverge = parts[-1] in (os.environ.get("FAKE_DIVERGE") or "").split(",")
    bad = ""
    for item in (os.environ.get("FAKE_BAD") or "").split(","):
        if ":" in item:
            who, what = item.split(":", 1)
            if who in parts:
                bad = what
    lf = None if logname == "none" else open(logname, "w")

    def out(s):
        sys.stdout.write(s + "\n")
        sys.stdout.flush()
        if lf:
            lf.write(s + "\n")
            lf.flush()

    st = {"step": 0, "atoms": 0, "token": "orig", "resume": None}
    thermo = [5000]
    restart, dumps, pending, variables = [], [], [], {}

    def h():
        return int(hashlib.sha256(st["token"].encode()).hexdigest()[:8], 16) % 997

    def line(step):
        ke = 1.0e-6 * (1.5 + math.sin(step * 1.0e-5 + h()))
        rke = 2.0e-7 * (1.5 + math.cos(step * 1.0e-5 + h()))
        atoms = st["atoms"]
        if st["resume"] == step and bad == "nan":
            ke = float("nan")
        if st["resume"] == step and bad == "atoms":
            atoms -= 1
        return "%8d %8d %14.8g %14.8g %14.8g" % (step, atoms, ke, rke, 2.4e-8)

    def touch(path, step):
        t = float(t0) + step * sps if t0 else time.time()
        os.utime(path, (t, t))

    def header(step, atoms):
        # LIGGGHTS-PUBLIC 3.x write_restart.cpp header(): (flag int32, value) from byte 0, little-endian
        import struct

        def fi(flag, v):
            return struct.pack("<ii", flag, v)

        def fs(flag, s):
            b = s.encode() + b"\0"
            return struct.pack("<ii", flag, len(b)) + b
        grid = (4, 5, 1, 0, 0, 0, 0, 0, 2, 2, 2, 2, 2, 2)  # PROCGRID x3, NEWTON x2, PERIODIC x3, BOUNDARY x6
        return (fs(0, "LIGGGHTS-PUBLIC 3.x (fake)") + fi(1, 4) + fi(2, 4) + fi(3, 8) + fs(4, "si")
                + struct.pack("<iq", 5, step) + fi(6, 3) + fi(7, 20)
                + b"".join(fi(8 + i, v) for i, v in enumerate(grid)) + fs(22, "granular") + struct.pack("<iq", 23, atoms))

    def write_restart(path, step):
        body = json.dumps({"fake_restart": 1, "step": step, "atoms": st["atoms"], "token": st["token"], "pad": "x" * 4096})
        with open(path, "wb") as f:
            f.write(header(step, st["atoms"]) + b"\nFAKEJSON\n" + body.encode())
        touch(path, step)

    def write_dump(pattern, step):
        path = pattern.replace("*", str(step))
        hh = h()
        rows = []
        for i in range(1, st["atoms"] + 1):
            typ = 1 if i <= 6 else (2 if i <= 8 else 3)
            vals = [0.01 * math.sin(0.37 * i + 1.0e-6 * step + 0.001 * hh * k) for k in range(1, 10)]
            rad = {1: 6.813e-4, 2: 3.028e-4, 3: 7.57e-5}[typ]
            rows.append("%d %d %s %.17g" % (i, typ, " ".join("%.17g" % v for v in vals), rad))
        with open(path, "w") as f:
            f.write("ITEM: TIMESTEP\n%d\nITEM: NUMBER OF ATOMS\n%d\nITEM: BOX BOUNDS ff ff ff\n" % (step, st["atoms"]))
            f.write("-0.0144707 0.0144707\n-0.0144707 0.0144707\n-0.0144707 0.0144707\n")
            f.write("ITEM: ATOMS id type x y z vx vy vz fx fy fz radius\n")
            f.write("\n".join(rows) + ("\n" if rows else ""))
        touch(path, step)

    def run(target):
        if pending:
            st["atoms"] += sum(pending)
            del pending[:]
        out("Setting up run at step %d" % st["step"])
        out("Step Atoms KinEng c_rke Volume")
        out(line(st["step"]))
        if bad == "error" and st["resume"] is not None:
            out("ERROR: fake failure after resume")
            sys.exit(1)
        ev = {target}

        def mult(e):
            return range((st["step"] // e + 1) * e, target + 1, e)
        ev.update(mult(thermo[0]))
        for e, _ in dumps:
            ev.update(mult(e))
        if restart:
            ev.update(mult(restart[0]))
        begin = st["step"]
        for s in sorted(ev):
            if s <= begin:
                continue
            if stop_at and s > stop_at:
                sys.exit(143)
            st["step"] = s
            for e, pat in dumps:
                if s % e == 0:
                    write_dump(pat, s)
            if restart and s % restart[0] == 0:
                name = restart[1] if restart[3] == 0 else restart[2]
                restart[3] = 1 - restart[3]
                write_restart(name, s)
            if s % thermo[0] == 0 or s == target:
                out(line(s))
        out("Loop time of 1.0 on 20 procs for %d steps with %d atoms" % (target - begin, st["atoms"]))

    out("LIGGGHTS (fake for tests)")
    for cmd in logical(open(deck, encoding="utf-8").read()):
        t = cmd.split()
        kw = t[0]
        if kw == "create_box":
            st.update(step=0, atoms=0)
        elif kw == "read_restart":
            if not os.path.isfile(t[1]):
                out("ERROR: cannot open restart file " + t[1])
                sys.exit(1)
            raw = open(t[1], "rb").read()
            cut = raw.find(b"\nFAKEJSON\n")
            if cut < 0:
                out("ERROR: not a restart file " + t[1])
                sys.exit(1)
            d = json.JSONDecoder().raw_decode(raw[cut + 10:].decode("utf-8", "replace"))[0]
            st.update(step=d["step"], atoms=d["atoms"], token=d["token"] + ("+r" if diverge else ""), resume=d["step"])
        elif kw == "variable" and len(t) >= 4 and t[2] == "equal" and t[3] == "step":
            variables[t[1]] = 1
        elif kw == "print":
            text = cmd.split(None, 1)[1].strip().strip('"')
            for name in variables:
                text = text.replace("${%s}" % name, str(st["step"] + (1 if bad == "resume_step" else 0)))
            out(text)
        elif kw == "shell" and t[1:2] == ["mkdir"]:
            for d in t[2:]:
                os.makedirs(d, exist_ok=True)
        elif kw == "fix" and len(t) > 3 and t[3] == "mesh/surface":
            f = t[t.index("file") + 1]
            if not os.path.isfile(f):
                out("ERROR: cannot open mesh file " + f)
                sys.exit(1)
        elif kw == "fix" and len(t) > 3 and t[3] == "insert/pack":
            pending.append(int(t[t.index("particles_in_region") + 1]))
        elif kw == "thermo":
            thermo[0] = int(t[1])
        elif kw == "restart":
            restart[:] = [int(t[1]), t[2], t[3], 0]
        elif kw == "write_restart":
            write_restart(t[1], st["step"])
        elif kw == "dump":
            dumps.append((int(t[4]), t[5]))
        elif kw == "run":
            n = int(t[1])
            run(n if "upto" in t[2:] else st["step"] + n)
    out("Total wall time: 0:00:01")


main()
'''

FAKE_MPIRUN = r'''#!@PY@
import os, sys
a = sys.argv[1:]
if a[:5] != ["--oversubscribe", "--bind-to", "none", "-np", "20"] or len(a) < 6:
    sys.stderr.write("fake mpirun: unexpected arguments %r\n" % (a,))
    sys.exit(97)
os.execv(sys.executable, [sys.executable, a[5]] + a[6:])
'''

FAKE_SBATCH = r'''#!@PY@
import json, os, re, subprocess, sys, time
from pathlib import Path
S = Path(os.environ["FAKE_SLURM_STATE"])
args = sys.argv[1:]
with open(S / "sbatch_calls.jsonl", "a") as f:
    f.write(json.dumps({"argv": args, "t": time.time()}) + "\n")
if os.environ.get("FAKE_SBATCH_FAIL") == "1":
    sys.stderr.write("sbatch: error: fake refusal\n")
    sys.exit(1)
opts, flags, script = {}, set(), None
for x in args:
    if x.startswith("--"):
        k, eq, v = x[2:].partition("=")
        if eq:
            opts[k] = v
        else:
            flags.add(k)
    else:
        script = x


def bad(msg):
    sys.stderr.write("sbatch: error: " + msg + "\n")
    sys.exit(1)


if "parsable" not in flags or "no-requeue" not in flags:
    bad("flags")
for k, v in (("partition", "cpu"), ("qos", "cpu-60"), ("nodes", "1"), ("ntasks", "20"), ("cpus-per-task", "1")):
    if opts.get(k) != v:
        bad(k)
m = re.fullmatch(r"(\d+)-(\d\d):(\d\d):(\d\d)", opts.get("time", ""))
if not m:
    bad("time format")
sec = int(m.group(1)) * 86400 + int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))
if sec > 5 * 86400 or sec <= 0:
    bad("time limit")
if not script or not os.path.isfile(script):
    bad("script")
if not os.path.isdir(opts.get("chdir", "")):
    bad("chdir")
nid = S / "next_id"
jid = int(nid.read_text()) if nid.exists() else 500001
nid.write_text(str(jid + 1))
job = {"id": str(jid), "name": opts["job-name"], "state": "PENDING", "exit_code": "0:0", "cpus": 20,
       "qos": opts["qos"], "partition": opts["partition"], "submit": time.time(), "start": None, "end": None,
       "chdir": opts["chdir"], "output": opts["output"], "error": opts["error"], "script": script,
       "time": opts["time"], "time_s": sec}
(S / "jobs").mkdir(exist_ok=True)
(S / "jobs" / (str(jid) + ".json")).write_text(json.dumps(job))
subprocess.Popen([sys.executable, str(Path(__file__).with_name("fake_slurm_runner.py")), str(jid)],
                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                 start_new_session=True, env=dict(os.environ))
print(jid)
'''

FAKE_RUNNER = r'''#!@PY@
import json, os, subprocess, sys, time
from pathlib import Path
S = Path(os.environ["FAKE_SLURM_STATE"])
jid = sys.argv[1]
p = S / "jobs" / (jid + ".json")


def save(job):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(job))
    os.replace(tmp, p)


job = json.loads(p.read_text())
time.sleep(0.2)
job.update(state="RUNNING", start=time.time())
save(job)
env = dict(os.environ)
env.update(SLURM_JOB_ID=jid, SLURM_NTASKS="20", SLURM_JOB_PARTITION=job["partition"], SLURM_JOB_QOS=job["qos"],
           SLURM_CPUS_PER_TASK="1", SLURM_JOB_NUM_NODES="1", SLURM_JOB_NAME=job["name"])
limit = float(os.environ.get("FAKE_JOB_LIMIT_S") or 600)
with open(job["output"], "w") as o, open(job["error"], "w") as e:
    try:
        rc = subprocess.run(["bash", job["script"]], cwd=job["chdir"], stdout=o, stderr=e, env=env,
                            timeout=limit).returncode
        state, code = ("COMPLETED" if rc == 0 else "FAILED"), "%d:0" % rc
    except subprocess.TimeoutExpired:
        state, code = "TIMEOUT", "0:0"
job.update(state=state, exit_code=code, end=time.time())
save(job)
'''

FAKE_SQUEUE = r'''#!@PY@
import json, os, sys, time
from pathlib import Path
S = Path(os.environ["FAKE_SLURM_STATE"])
a = sys.argv[1:]
if os.environ.get("FAKE_SQUEUE_FAIL") == "1":
    sys.stderr.write("slurm_load_jobs error: Socket timed out on send/recv operation\n")
    sys.exit(1)
jobs = []
if (S / "jobs").is_dir():
    for p in sorted((S / "jobs").glob("*.json")):
        try:
            j = json.loads(p.read_text())
        except ValueError:
            continue
        if j["state"] in ("PENDING", "RUNNING"):
            jobs.append(j)
for item in (os.environ.get("FAKE_SQUEUE_EXTRA") or "").split(";"):
    if item.strip():
        i, n, st, c, q, pa = item.split("|")
        jobs.append({"id": i, "name": n, "state": st, "cpus": int(c), "qos": q, "partition": pa, "start": None})


def el(j):
    if not j.get("start"):
        return "0:00"
    s = int(time.time() - j["start"])
    return "%d:%02d" % (s // 60, s % 60)


if "-j" in a:
    jid = a[a.index("-j") + 1]
    hit = [j for j in jobs if j["id"] == jid]
    if hit:
        print(hit[0]["state"])
        sys.exit(0)
    sys.stderr.write("slurm_load_jobs error: Invalid job id specified\n")
    sys.exit(1)
fmt = a[a.index("-o") + 1]
for j in jobs:
    s = fmt
    for k, v in (("%i", j["id"]), ("%j", j["name"]), ("%T", j["state"]), ("%C", str(j["cpus"])),
                 ("%q", j["qos"]), ("%P", j["partition"]), ("%M", el(j)), ("%L", "1:00:00")):
        s = s.replace(k, v)
    print(s)
'''

FAKE_SACCT = r'''#!@PY@
import json, os, sys, time
from pathlib import Path
S = Path(os.environ["FAKE_SLURM_STATE"])
a = sys.argv[1:]
jid = a[a.index("-j") + 1]
fmt = ""
for i, x in enumerate(a):
    if x.startswith("--format="):
        fmt = x.split("=", 1)[1]
    elif x in ("-o", "--format"):
        fmt = a[i + 1]
fields = fmt.split(",")
p = S / "jobs" / (jid + ".json")
if not p.exists():
    sys.exit(0)
j = json.loads(p.read_text())


def iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t)) if t else "Unknown"


def elapsed():
    if j.get("elapsed"):
        return j["elapsed"]
    if j.get("start"):
        e = int((j.get("end") or time.time()) - j["start"])
        return "%d-%02d:%02d:%02d" % (e // 86400, e % 86400 // 3600, e % 3600 // 60, e % 60)
    return "00:00:00"


rows = [{"id": jid, "state": j["state"], "exit": j.get("exit_code", "0:0")}]
if j["state"] != "PENDING":
    rows.append({"id": jid + ".batch", "state": "CANCELLED" if j["state"] == "TIMEOUT" else j["state"],
                 "exit": "0:15" if j["state"] == "TIMEOUT" else j.get("exit_code", "0:0")})
for row in rows:
    vals = {"JobIDRaw": row["id"], "State": row["state"], "ExitCode": row["exit"], "Elapsed": elapsed(),
            "Start": iso(j.get("start")), "End": iso(j.get("end")), "AllocCPUS": "20", "NNodes": "1", "MaxRSS": ""}
    print("|".join(vals.get(f.split("%")[0], "") for f in fields))
'''

FAKE_LDD = r'''#!@PY@
import os
print("\tlinux-vdso.so.1 (0x00007ffc12345000)")
print("\tlibfake.so.1 => %s (0x00007f0000000000)" % os.environ["FAKE_LDD_LIB"])
'''

BASHRC = r'''# fake .bashrc for scripts/test_mixer_b2_resume.py
conda() {
  if [ "$1" = activate ]; then
    p="$HOME/miniconda3/envs/$2"
    if [ -d "$p" ]; then export CONDA_PREFIX="$p"; export PATH="$p/bin:$PATH"; return 0; fi
    echo "EnvironmentNameNotFound: $2" >&2; return 1
  fi
  return 1
}
'''


# ───────────────────────── fixture ─────────────────────────
ARMS = {  # arm: (wave, role, ratio, seed, job, stop step, seconds per step, return dir)
    "B2S3U": (2, "U", 0.1, 86028121, "384761", 7070000, 13.5 * 60 / DE, "collection_57dsc2ir"),
    "B2S4U": (3, "U", 0.1, 104395301, "393709", 7330000, 12.97 * 60 / DE, "collection_p_rbtdpq"),
    "B2S4C": (3, "C", 1.0, 104395301, "393710", 6930000, 13.71 * 60 / DE, "collection_h_ut6s8u"),
}
SEEDS = {2: (86028121, 86028157), 3: (104395301, 104395303)}
WAVE_ARMS = {2: {"B2S3C": 1.0, "B2S3U": 0.1}, 3: {"B2S4C": 1.0, "B2S4U": 0.1}}


def kst(text):
    """'MM-DD HH:MM:SS' in 2026, Korea time (UTC+9) -> epoch seconds."""
    day, clock = text.split()
    mo, da = (int(x) for x in day.split("-"))
    hh, mi, ss = (int(x) for x in clock.split(":"))
    return calendar.timegm((2026, mo, da, hh, mi, ss, 0, 0, 0)) - 9 * 3600


#: What find printed on ibb on 12-08 (coordinator relay, no paths): per arm the two restart files (the step each holds
#: under the alternation rule, bytes, mtime in Korea time), the last thermo step of log.liggghts and the observed
#: minutes per frame.  The B2S4 jobs and the B2S3U job were killed by the 48 h limit; the logs lost their buffered tail.
IBB1208 = {
    "B2S3U": dict(log_last=6830000, mpf=24.79, frames=214, last_dump=7056864,
                  restart={"restart/a.bin": (7000000, 31442225, "12-05 19:21:51"),
                           "restart/b.bin": (6800000, 30333521, "12-05 16:53:30")}),
    "B2S4U": dict(log_last=6830000, mpf=12.86, frames=222, last_dump=7320672,
                  restart={"restart/a.bin": (7000000, 31088785, "12-08 09:47:59"),
                           "restart/b.bin": (7200000, 31263121, "12-08 11:09:52")}),
    "B2S4C": dict(log_last=6830000, mpf=8.69, frames=210, last_dump=6924960,
                  restart={"restart/a.bin": (6600000, 30825041, "12-08 10:41:55"),
                           "restart/b.bin": (6800000, 30816977, "12-08 11:25:56")}),
}


def fake_restart_step(path):
    raw = Path(path).read_bytes()
    cut = raw.find(b"\nFAKEJSON\n")
    return json.JSONDecoder().raw_decode(raw[cut + 10:].decode("utf-8", "replace"))[0]["step"]


def fixture_deck(role, wave):
    raw = (PLANNED / ("PRECAL_R1_B2_" + role) / "in.mixer").read_text(encoding="utf-8")
    pairs = [("particles_in_region 842 ", "particles_in_region 8 "), ("particles_in_region 99158 ", "particles_in_region 42 "),
             ("insert/pack seed 32452843 ", "insert/pack seed %d " % SEEDS[wave][0]),
             ("insert/pack seed 32452867 ", "insert/pack seed %d " % SEEDS[wave][1])]
    for old, new in pairs:
        assert raw.count(old) == 1, old
        raw = raw.replace(old, new)
    return raw


def fr_pair_double(wave):
    """Test double of the multiseed fr_pair.py (not in the repo): ladder.py's collect machinery + fr/seed fields."""
    text = LADDER.read_text(encoding="utf-8")
    arms = tuple(sorted(WAVE_ARMS[wave], key=lambda a: a[-1] == "C"))
    old = 'ARMS = ("L020", "L050")'
    assert text.count(old) == 1
    text = text.replace(old, "ARMS = %r" % (arms,))
    old = 'ratio=read(ROOT/"release.json")["arms"][arm],'
    assert text.count(old) == 1
    text = text.replace(old, old + 'fr=read(ROOT/"release.json")["fr"],seed=read(ROOT/"release.json")["seed"],')
    return "# TEST DOUBLE of the B2 multiseed fr_pair.py (scripts/test_mixer_b2_resume.py)\n" + text


class Fixture:
    def __init__(self, tmp, py, variant=""):
        self.tmp = tmp
        self.py = py
        self.variant = variant
        self.home = tmp / "home"
        self.bin = tmp / "fakebin"
        self.slurm = tmp / "slurm"
        self.prefix = self.home / "miniconda3/envs/myenv"
        self.lmp = self.home / "LIGGGHTS-PUBLIC/src/lmp_mpi"
        self.profile_path = tmp / "profile.json"
        self.arms = dict(ARMS)
        if variant == "older":
            wave, role, ratio, seed, job, _, sps, rdir = self.arms["B2S4C"]
            self.arms["B2S4C"] = (wave, role, ratio, seed, job, 6800000, sps, rdir)
        self.roots = {}

    def env(self, **extra):
        e = {"HOME": str(self.home), "USER": "tester", "LOGNAME": "tester", "LANG": "C.UTF-8", "TZ": "KST-9",
             "PATH": str(self.bin) + ":" + os.environ.get("PATH", "/usr/bin:/bin"),
             "FAKE_SLURM_STATE": str(self.slurm), "MB2R_PROFILE": str(self.profile_path), "MB2R_POLL": "0.3",
             "FAKE_LDD_LIB": str(self.prefix / "lib/libfake.so.1"), "TMPDIR": str(self.tmp / "t")}
        e.update({k: v for k, v in extra.items() if v is not None})
        return e

    def write_prog(self, path, text, mode=0o755):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.replace("@PY@", sys.executable), encoding="utf-8")
        path.chmod(mode)

    def run_dir(self, arm):
        return self.roots[arm] / "arms" / arm / ("MIXER_B2_" + arm)

    def rs(self, arm):
        return self.roots[arm] / "arms" / arm / "resume_20261208"

    def build(self):
        (self.tmp / "t").mkdir(parents=True, exist_ok=True)
        self.slurm.mkdir(parents=True)
        for name, text in (("sbatch", FAKE_SBATCH), ("squeue", FAKE_SQUEUE), ("sacct", FAKE_SACCT), ("ldd", FAKE_LDD),
                           ("fake_slurm_runner.py", FAKE_RUNNER)):
            self.write_prog(self.bin / name, text)
        (self.prefix / "bin").mkdir(parents=True)
        (self.prefix / "lib").mkdir()
        (self.prefix / "conda-meta").mkdir()
        self.write_prog(self.prefix / "bin/mpirun", FAKE_MPIRUN)
        os.symlink(self.py, str(self.prefix / "bin/python3"))
        (self.prefix / "lib/libfake.so.1").write_bytes(b"\x7fELF fake library for tests\n" * 8)
        self.write_prog(self.lmp, FAKE_LMP)
        (self.home / ".bashrc").write_text(BASHRC, encoding="utf-8")
        mpi = (self.prefix / "bin/mpirun").resolve()
        lmp = self.lmp.resolve()
        runtime_ref = {"binary_sha256": sha(lmp), "mpi_sha256": sha(mpi),
                       "libraries": {"libfake.so.1": sha(self.prefix / "lib/libfake.so.1")}, "packages": []}
        prof = {"label": "test", "bundle_pin": TESTPIN, "make_mixer_resume_sha256": sha(MMR),
                "lib": {"lib/" + n: sha(REPO / "scripts" / n) for n in LIBS},
                "dump_every": DE, "expected_frames": 234, "np": 20, "arms": {}}
        prof["lib"]["lib/job_start.py.txt"] = sha(JOB_START)
        stls = {n: (PLANNED / "PRECAL_R1_B2_U" / n).read_bytes() for n in ("Drum.stl", "Front.stl", "Back.stl")}
        for wave in (2, 3):
            root = self.home / ("mixer-b2-w%d-%s" % (wave, "1203" if wave == 2 else "1206"))
            (root / "lib").mkdir(parents=True)
            for n in LIBS:
                shutil.copyfile(REPO / "scripts" / n, root / "lib" / n)
            shutil.copyfile(JOB_START, root / "lib/job_start.py.txt")
            (root / "worker.sh").write_text("# placeholder worker for tests\n", encoding="utf-8")
            (root / "fr_pair.py").write_text(fr_pair_double(wave), encoding="utf-8")
            jdump(root / "control/runtime_reference.json", runtime_ref)
            for arm, ratio in WAVE_ARMS[wave].items():
                a = root / "assets" / arm
                a.mkdir(parents=True)
                (a / "in.mixer").write_text(fixture_deck(arm[-1], wave), encoding="utf-8")
                jdump(a / "deck_meta.json", {"deck_file": "in.mixer", "arm": arm, "test": True})
                for n, b in stls.items():
                    (a / n).write_bytes(b)
            files = {}
            for p in sorted(root.rglob("*")):
                if p.is_file():
                    files[p.relative_to(root).as_posix()] = sha(p)
            rel = {"B2_ref_source_sha256": "0" * 64, "NP": 20, "account_cap": 60, "arms": WAVE_ARMS[wave],
                   "dump_every": DE, "eval_rev2_frames_1based": [134, 233], "expected_frames": 234, "files": files,
                   "fr": 0.0827, "hours": 48, "max_pair_cpus": 40, "pin": TESTPIN,
                   "prereg": "docs/reviews/mixer_b2_multiseed_20261202/preregistration.md", "rpm": 76.67653377936789,
                   "seed": SEEDS[wave][0], "t0_ordinal": 34, "wave": wave}
            jdump(root / "release.json", rel)
            jdump(root / "authorization.json", {"token": "GO_TEST", "levels": WAVE_ARMS[wave], "seed": SEEDS[wave][0],
                                                "release": TESTPIN})
            jdump(root / "pair_intent.json", {"arms": sorted(WAVE_ARMS[wave]), "token": "GO_TEST"})
            for arm in WAVE_ARMS[wave]:
                self.roots[arm] = root
        for arm, (wave, role, ratio, seed, job, stop, sps, rdir) in self.arms.items():
            self.build_arm(arm, wave, ratio, seed, job, stop, sps, rdir, runtime_ref, mpi, lmp, prof)
            if self.variant == "ibb1208":
                self.ibb_state(arm)
        decoy = self.home / "old_copy"
        (decoy / "arms/B2S3U/MIXER_B2_B2S3U").mkdir(parents=True)
        jdump(decoy / "release.json", {"pin": "f" * 40, "arms": {"B2S3U": 0.1}})
        jdump(decoy / "arms/B2S3U/submission.json", {"case": "MIXER_B2_B2S3U", "job_id": "111"})
        jdump(self.profile_path, prof)

    def build_arm(self, arm, wave, ratio, seed, job, stop, sps, rdir, runtime_ref, mpi, lmp, prof):
        root = self.roots[arm]
        ctx = root / "arms" / arm
        run = ctx / ("MIXER_B2_" + arm)
        shutil.copytree(str(root / "assets" / arm), str(run))
        jdump(ctx / "control/runtime_reference.json", runtime_ref)
        approval = {"np": 20, "gate": "MAP_CASE_GO", "execution_authorized": True, "case": "MIXER_B2_" + arm,
                    "case_dir": str(run), "binary": {"path": str(lmp), "sha256": sha(lmp)},
                    "mpi_launcher": {"path": str(mpi), "sha256": sha(mpi)}}
        jdump(ctx / "control/approval.json", approval)
        for n in ("policy", "sources", "qualification", "scope", "preflight"):
            jdump(ctx / "control" / (n + ".json"), {"fixture": n})
        (ctx / "runner.sbatch").write_text("#!/bin/bash\n# fixture runner\n", encoding="utf-8")
        jdump(run / "submission.claim.json", {"approval_sha256": sha(ctx / "control/approval.json")})
        jdump(ctx / "submission.json", {"case": "MIXER_B2_" + arm, "job_id": job})
        jdump(ctx / "submit_response.json", {"rc": 0, "stdout": job + "\n", "stderr": ""})
        argv = [str(mpi), "--oversubscribe", "--bind-to", "none", "-np", "20", str(lmp), "-in", "in.mixer"]
        jdump(run / "job_start.json", {"job_id": job, "approval_sha256": sha(ctx / "control/approval.json"),
                                        "case": "MIXER_B2_" + arm, "argv": argv, "start_unix": time.time() - 50 * 3600})
        env = self.env(FAKE_STOP_AT_STEP=str(stop), FAKE_T0=str(time.time() - 60 * 3600), FAKE_SPS=repr(sps))
        with open(run / "simulator.stdout", "w") as o, open(run / "simulator.stderr", "w") as e:
            rc = subprocess.run([sys.executable, str(lmp), "-in", "in.mixer"], cwd=str(run), env=env, stdout=o,
                                stderr=e).returncode
        assert rc == 143, (arm, rc)
        frames = len(list((run / "post").glob("mix_*.liggghts")))
        (ctx / "evidence/preflight").mkdir(parents=True)
        (ctx / "evidence/preflight/df.stdout").write_text("fixture\n", encoding="utf-8")
        record = {"case": "MIXER_B2_" + arm, "role": arm, "ratio": ratio, "fr": 0.0827, "seed": seed,
                  "release_pin": TESTPIN, "job_id": job, "job_end_id": None, "label": "DEVELOPMENT_DATA_ONLY",
                  "scheduler": {"job_id": job, "state": "TIMEOUT", "exit_code": "0:0",
                                "raw": [job, "TIMEOUT", "0:0", "2-00:00:09", "2026-12-06T12:15:04", "2026-12-08T12:15:07"]},
                  "runner_rc": None, "frame_count": frames, "exact_frame_names": False, "post_runtime_matches": True,
                  "w9": "UNKNOWN_TIME", "post_runtime_error": None, "post_start_unix": 1796699732.3,
                  "post_finished_unix": 1796699743.1, "job_end_unix": None, "disposition": "TECH_MISSING_TIMEOUT",
                  "return_ready": False}
        jdump(ctx / "evidence" / (rdir + ".json"), record)
        out = ctx / rdir
        out.mkdir()
        hashes = {}
        for n in ("b2_report.tar.gz", "b2_full_result.tar.gz"):
            data = (n + arm).encode() * 50
            (out / n).write_bytes(data)
            hashes[n] = sha_b(data)
        (out / "SHA256SUMS").write_text("".join("%s  %s\n" % (h, n) for n, h in hashes.items()), encoding="ascii")
        jdump(ctx / "return.json", dict(record, directory=rdir, archive_hashes=hashes))
        (self.slurm / "jobs").mkdir(exist_ok=True)
        jdump(self.slurm / "jobs" / (job + ".json"),
              {"id": job, "name": "mx" + arm, "state": "TIMEOUT", "exit_code": "0:0", "cpus": 20, "qos": "cpu-60",
               "partition": "cpu", "start": time.time() - 50 * 3600, "end": time.time() - 2 * 3600,
               "elapsed": "2-00:00:09"})
        prof["arms"][arm] = {"wave": wave, "seed": seed, "ratio": ratio, "fr": 0.0827,
                             "deck": sha(run / "in.mixer"), "meta": sha(run / "deck_meta.json"),
                             "fr_pair": sha(root / "fr_pair.py"), "job": job, "state": "TIMEOUT", "frames": frames,
                             "return_dir": rdir, "report": hashes["b2_report.tar.gz"],
                             "full": hashes["b2_full_result.tar.gz"]}

    def ibb_state(self, arm):
        """Make the run folder look like what find saw on ibb on 12-08 (IBB1208): restart sizes and times, dump times
        from the observed minutes per frame through the two checkpoint times, and a log.liggghts that stops at the last
        thermo line that reached the file (6,830,000) plus the first bytes of the next one (a block-buffer cut)."""
        spec = IBB1208[arm]
        run = self.run_dir(arm)
        anchors = []
        for f, (step, size, when) in spec["restart"].items():
            p = run / f
            assert fake_restart_step(p) == step, (arm, f, fake_restart_step(p), step)
            os.truncate(str(p), size)
            t = kst(when)
            os.utime(str(p), (t, t))
            anchors.append((step, t))
        (s_old, t_old), (s_new, t_new) = sorted(anchors)
        sps = spec["mpf"] * 60.0 / DE

        def at(s):
            if s <= s_old:
                return t_old + (s - s_old) * sps
            if s >= s_new:
                return t_new + (s - s_new) * sps
            return t_old + (s - s_old) * (t_new - t_old) / float(s_new - s_old)
        dumps = sorted((run / "post").glob("mix_*.liggghts"), key=lambda q: int(q.name[4:-9]))
        assert len(dumps) == spec["frames"] and int(dumps[-1].name[4:-9]) == spec["last_dump"], (arm, len(dumps))
        for q in dumps:
            s = at(int(q.name[4:-9]))
            os.utime(str(q), (s, s))
        log = run / "log.liggghts"
        text = log.read_text(encoding="utf-8")
        m = re.search(r"^ +%d +\d+ .*\n" % spec["log_last"], text, re.M)
        assert m and m.end() < len(text), arm
        log.write_text(text[:m.end()] + text[m.end():m.end() + 6], encoding="utf-8")

    # ── tool calls ──
    def tool(self, *args, timeout=300, **extra):
        r = subprocess.run(["bash", str(self.home / "mixer_b2_resume_20261208/mb2r.sh")] + list(args),
                           env=self.env(**extra), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           universal_newlines=True, timeout=timeout)
        TRANSCRIPT.append("$ mb2r.sh " + " ".join(args) + "   (rc " + str(r.returncode) + ")\n" +
                          r.stdout.replace(str(self.tmp), "<tmp>"))
        return r

    def run_block(self):
        r = subprocess.run(["bash", str(BLOCK)], env=self.env(), cwd=str(self.home), stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, universal_newlines=True, timeout=300)
        TRANSCRIPT.append("$ bash block.txt   (rc " + str(r.returncode) + ")\n" + r.stdout.replace(str(self.tmp), "<tmp>"))
        return r

    def sbatch_calls(self):
        p = self.slurm / "sbatch_calls.jsonl"
        if not p.exists():
            return []
        return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]

    def job(self, jid):
        p = self.slurm / "jobs" / (str(jid) + ".json")
        return json.loads(p.read_text()) if p.exists() else None

    def wait_jobs(self, jids, limit=120):
        t = time.time()
        while time.time() - t < limit:
            if all((self.job(j) or {}).get("state") in ("COMPLETED", "FAILED", "TIMEOUT") for j in jids):
                return True
            time.sleep(0.2)
        return False


def calls_named(fx, prefix):
    out = []
    for c in fx.sbatch_calls():
        name = [x for x in c["argv"] if x.startswith("--job-name=")]
        if name and name[0].split("=", 1)[1].startswith(prefix):
            out.append(c)
    return out


def opt(call, key):
    hit = [x for x in call["argv"] if x.startswith("--" + key + "=")]
    return hit[0].split("=", 1)[1] if hit else None


def no_state(fx):
    return all(not fx.rs(a).exists() for a in fx.arms)


def codes(text):
    m = re.findall(r"^STOP codes=(\S+)", text, re.M)
    return set(m[-1].split(",")) if m else set()


def load_tool():
    saved = os.environ.pop("MB2R_PROFILE", None)
    try:
        import runpy
        return runpy.run_path(str(TOOL), run_name="mb2r_under_test")
    finally:
        if saved is not None:
            os.environ["MB2R_PROFILE"] = saved


# ───────────────────────── S: static ─────────────────────────
def group_s():
    print("── S 정적 (블록 · DEM1 규칙 · 상수) ──")
    ok = all(p.is_file() for p in (TOOL, WRAP, BLOCK, MAKE_BLOCK))
    check("S1 도구 · 감싸개 · 블록 · 블록 생성기가 있다", ok, [str(p.relative_to(REPO)) for p in (TOOL, WRAP, BLOCK, MAKE_BLOCK) if not p.is_file()])
    if not ok:
        return
    for p in (TOOL, WRAP, BLOCK):
        data = p.read_bytes()
        check("S2 %s — 느낌표 · 탭 · CR 없음" % p.name, b"\x21" not in data and b"\t" not in data and b"\r" not in data,
              [i + 1 for i, ln in enumerate(data.split(b"\n")) if b"\x21" in ln or b"\t" in ln][:10])
    r = subprocess.run([sys.executable, str(MAKE_BLOCK), "--check"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       universal_newlines=True)
    check("S3 block.txt = 지금 소스로 다시 만든 블록 (make_block.py --check)", r.returncode == 0, r.stdout)
    text = BLOCK.read_text(encoding="utf-8")
    lines = text.split("\n")
    check("S4a 블록 첫 줄 = set +H", lines[0] == "set +H", lines[0])
    # walk the block the way bash reads it: outside a heredoc body every line is a command; a body ends at its delimiter
    opens, bodies, shell_lines, i = [], {}, [], 0
    while i < len(lines):
        ln = lines[i]
        if "<<" in ln:
            opens.append(ln)
            m = re.search(r"> (\S+) <<'([A-Z0-9_]+)'$", ln)
            if not m:
                break
            j = lines.index(m.group(2), i + 1)
            bodies[m.group(1).rsplit("/", 1)[-1]] = (ln, "\n".join(lines[i + 1:j]) + "\n")
            i = j + 1
            continue
        shell_lines.append(ln)
        i += 1
    quoted = all(re.search(r"<<'([A-Z0-9_]+)'$", ln) for ln in opens)
    check("S4b heredoc 구분자 전부 따옴표 · 셋 (도구 · 감싸개 · make_mixer_resume base64)", quoted and len(opens) == 3
          and len(bodies) == 3, opens)
    gate = [ln for ln in shell_lines if ln.startswith("if ") and "md5sum" in ln]
    check("S4c md5 게이트 한 줄 · 통과하면 find · 아니면 아무것도 안 함", len(gate) == 1 and "mb2r.sh find" in gate[0]
          and "아무것도 안 함" in gate[0], gate)
    md5s = dict(re.findall(r"md5sum < \S+/(\S+) \| cut -c1-32\)\" = ([0-9a-f]{32})", gate[0] if gate else ""))
    want = {}
    for name, (opener, body) in bodies.items():
        data = base64.b64decode(body) if opener.startswith("base64") else body.encode("utf-8")
        want[name] = hashlib.md5(data).hexdigest()
        if opener.startswith("base64"):
            check("S4d base64 묶음 = scripts/make_mixer_resume.py 바이트 그대로", data == MMR.read_bytes())
        else:
            src = TOOL if name == TOOL.name else WRAP
            check("S4e 블록 안 %s = 리포 파일 바이트 그대로" % name, data == src.read_bytes())
    check("S4f 게이트 md5 = 세 파일 내용의 md5", md5s == want, (md5s, want))
    tool = load_tool()
    emb = tool.get("EMBEDDED", {})
    check("S5a 내장 make_mixer_resume sha256 = 리포 파일", emb.get("make_mixer_resume_sha256") == sha(MMR))
    check("S5b 내장 lib 해시 = scripts/ 의 세 파일 + job_start.py.txt (= B2 묶음 release 의 lib 해시)",
          emb.get("lib") == dict({"lib/" + n: sha(REPO / "scripts" / n) for n in LIBS}, **{"lib/job_start.py.txt": sha(JOB_START)}))
    rel3 = json.loads((SUPP / "B2S3U_sanitized/release.json").read_text())
    col3 = json.loads((SUPP / "B2S3U_sanitized/collection_57dsc2ir.json").read_text())
    rel4 = json.loads((SUPP / "B2S4_bundle_release.json").read_text())
    arms = emb.get("arms", {})
    ok3 = (arms.get("B2S3U", {}).get("deck") == rel3["files"]["assets/B2S3U/in.mixer"]
           and arms["B2S3U"].get("meta") == rel3["files"]["assets/B2S3U/deck_meta.json"]
           and arms["B2S3U"].get("fr_pair") == rel3["files"]["fr_pair.py"]
           and arms["B2S3U"].get("seed") == rel3["seed"] == col3["seed"] and arms["B2S3U"].get("wave") == rel3["wave"]
           and arms["B2S3U"].get("ratio") == rel3["arms"]["B2S3U"] and arms["B2S3U"].get("job") == col3["job_id"]
           and arms["B2S3U"].get("frames") == col3["frame_count"] and arms["B2S3U"].get("state") == col3["scheduler"]["state"]
           and emb.get("bundle_pin") == rel3["pin"] == rel4["pin"] == col3["release_pin"])
    check("S5c 내장 B2S3U 상수 = 위생 영수증 (release · collection_57dsc2ir)", ok3)
    status = (SUPP / "mixer_b2_status_and_evidence.md").read_text(encoding="utf-8")
    row = [ln for ln in status.splitlines() if ln.startswith("| `B2S3U`")]
    check("S5d 내장 B2S3U 회수 묶음 해시 = 상태 문서 표", bool(row) and arms["B2S3U"].get("report", "") in row[0]
          and arms["B2S3U"].get("full", "") in row[0])
    ok4 = all(arms.get(a, {}).get("deck") == rel4["files"]["assets/%s/in.mixer" % a]
              and arms[a].get("meta") == rel4["files"]["assets/%s/deck_meta.json" % a]
              and arms[a].get("fr_pair") == rel4["files"]["fr_pair.py"] and arms[a].get("seed") == rel4["seed"]
              and arms[a].get("wave") == rel4["wave"] and arms[a].get("ratio") == rel4["arms"][a] for a in ("B2S4U", "B2S4C"))
    check("S5e 내장 B2S4U · B2S4C 상수 = B2S4 묶음 release", ok4)
    if B2S4_RETURN.is_dir():
        txt = (B2S4_RETURN / "README.md").read_text(encoding="utf-8")
        ok = True
        for a, f in (("B2S4U", "collection_p_rbtdpq.json"), ("B2S4C", "collection_h_ut6s8u.json")):
            c = json.loads((B2S4_RETURN / a / f).read_text())
            ok = ok and arms[a]["job"] == c["job_id"] and arms[a]["frames"] == c["frame_count"]
            ok = ok and arms[a]["return_dir"] + ".json" == f and arms[a]["report"] in txt and arms[a]["full"] in txt
        check("S5f 내장 B2S4 회수 상수 = 12-08 B2S4 회수 영수증", ok)
    else:
        skip("S5f 내장 B2S4 회수 상수 = 12-08 B2S4 회수 영수증", "이 가지에 그 기록 폴더가 아직 없다 (본 가지의 12-08 기록 커밋)")
    forbid = [r"/home/", r"/lustre/", r"\bssh\b", r"\bIBBP?=", r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", r"yonghoon"]
    hits = []
    for p in sorted(KIT.rglob("*")) + ([AMEND] if AMEND.exists() else []):
        if p.is_file():
            t = p.read_text(encoding="utf-8", errors="replace")
            for pat in forbid:
                for m in re.finditer(pat, t):
                    hits.append("%s: %s" % (p.name, m.group(0)))
    check("S6 새 파일에 ibb 주소 · 포트 · 계정 · 홈 절대 경로 없음", not hits, hits[:10])


# ───────────────────────── U: unit ─────────────────────────
def write_dump(path, step, rows, cols="id type x y z vx vy vz fx fy fz radius"):
    lines = ["ITEM: TIMESTEP", str(step), "ITEM: NUMBER OF ATOMS", str(len(rows)), "ITEM: BOX BOUNDS ff ff ff",
             "-1 1", "-1 1", "-1 1", "ITEM: ATOMS " + cols]
    lines += [" ".join(str(v) for v in r) for r in rows]
    Path(path).write_text("\n".join(lines) + "\n", encoding="ascii")


def group_u(tmp):
    print("── U 단위 (시간 규칙 · 겹침 대조 · 짝수/홀수 규칙) ──")
    if not TOOL.is_file():
        check("U0 도구가 있다", False, "docs/data/mixer_b2_resume_20261208/mixer_b2_resume.py 없음")
        return
    t = load_tool()
    wall = t["walltime"]
    check("U1 시간 규칙 22 장 × 13.5 분 × 2 + 60 분 → 0-11:00:00", wall(22, 13.5)[0] == "0-11:00:00", wall(22, 13.5))
    check("U1 16 장 × 12.97 → 0-08:00:00 · 28 장 × 13.71 → 0-14:00:00",
          wall(16, 12.97)[0] == "0-08:00:00" and wall(28, 13.71)[0] == "0-14:00:00")
    try:
        wall(400, 13.5)
        check("U1 상한 (2 일) 을 넘으면 멈춤", False)
    except t["Stop"]:
        check("U1 상한 (2 일) 을 넘으면 멈춤", True)
    d = tmp / "dumps"
    d.mkdir()
    rows = [[i, 1, 0.1 * i, 0.2, 0.3, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 0.5] for i in range(1, 6)]
    write_dump(d / "a", 100, rows)
    write_dump(d / "b", 100, rows)
    diff = t["dump_diff"]
    r = diff(d / "a", d / "b")
    check("U2 같은 덤프 → 위치 · 속도 · 힘 최대 차 0 · id 같음", r["ids_same"] and r["max_abs"]["position"] == 0.0
          and r["max_abs"]["velocity"] == 0.0 and r["max_abs"]["force_total"] == 0.0, r)
    rows2 = [list(x) for x in rows]
    rows2[2][2] += 1.5e-3
    rows2[4][6] -= 2.5e-2
    write_dump(d / "c", 100, rows2)
    r = diff(d / "a", d / "c")
    check("U2 다른 덤프 → 최대 |Δx| 1.5e-3 · |Δv| 2.5e-2 · 다른 원자 수", abs(r["max_abs"]["position"] - 1.5e-3) < 1e-12
          and abs(r["max_abs"]["velocity"] - 2.5e-2) < 1e-12 and r["n_atoms_differ"]["position"] == 1
          and r["n_atoms_differ"]["velocity"] == 1, r)
    check("U2 접선력 · 토크 = 원자 덤프에 없음으로 적는다 (실패 아님)", r["tangential_force"] == "not in dump"
          and r["torque"] == "not in dump", r)
    (d / "e").write_text((d / "a").read_text()[:-40], encoding="ascii")
    try:
        diff(d / "a", d / "e")
        check("U2 잘린 덤프 → 읽기 오류로 보고", False)
    except (ValueError, t["Stop"]):
        check("U2 잘린 덤프 → 읽기 오류로 보고", True)
    par = t["parity_file"]
    check("U3 짝수/홀수 규칙: 7,000,000 → a.bin · 7,200,000 → b.bin · 6,600,000 → a.bin (첫 쓰기 = a)",
          par(7000000, 200000, "restart/a.bin", "restart/b.bin") == "restart/a.bin"
          and par(7200000, 200000, "restart/a.bin", "restart/b.bin") == "restart/b.bin"
          and par(6600000, 200000, "restart/a.bin", "restart/b.bin") == "restart/a.bin")
    run = tmp / "disk/arms/B2S3U/MIXER_B2_B2S3U"
    run.mkdir(parents=True)
    arm = t["Arm"]("B2S3U", run)
    (run / "small.bin").write_bytes(b"x" * 1000)
    ok_small = "free_bytes" in t["disk_check"](arm, "test")
    v = os.statvfs(str(run))
    with open(str(run / "sparse.bin"), "wb") as f:
        f.truncate(v.f_bavail * v.f_frsize)
    try:
        t["disk_check"](arm, "test")
        check("U4 빈 공간 검사: 작은 폴더 통과 · 빈 공간만큼 큰 (sparse) 폴더면 [disk] 로 멈춤", False)
    except t["Stop"] as e:
        check("U4 빈 공간 검사: 작은 폴더 통과 · 빈 공간만큼 큰 (sparse) 폴더면 [disk] 로 멈춤", ok_small and e.codes == ("disk",), e.codes)


def load_mmr():
    import importlib.util
    spec = importlib.util.spec_from_file_location("mmr_under_test", str(MMR))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def exact_frames_header_reader():
    """restart_header from scripts/mixer_exact_frames.py, lifted out by AST (that module imports numpy / scipy / the readers)."""
    import ast
    src = (REPO / "scripts/mixer_exact_frames.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    parts = [ast.get_source_segment(src, n) for n in tree.body
             if (isinstance(n, ast.FunctionDef) and n.name == "restart_header")
             or (isinstance(n, ast.Assign) and any(getattr(x, "id", "") == "_HDR" for x in n.targets))]
    ns = {"struct": struct}
    exec("\n\n".join(parts), ns)
    return ns["restart_header"]


def restart_header_bytes(step, natoms=50, style="granular", flags=None, units="si", nprocs=20, tail=b"\x5a" * 64):
    def fi(f, v):
        return struct.pack("<ii", f, v)

    def fs(f, s):
        b = s.encode() + b"\0"
        return struct.pack("<ii", f, len(b)) + b
    fl = list(range(24)) if flags is None else flags
    grid = (4, 5, 1, 0, 0, 0, 0, 0, 2, 2, 2, 2, 2, 2)
    return (fs(fl[0], "LIGGGHTS-PUBLIC 3.x (test)") + fi(fl[1], 4) + fi(fl[2], 4) + fi(fl[3], 8) + fs(fl[4], units)
            + struct.pack("<iq", fl[5], step) + fi(fl[6], 3) + fi(fl[7], nprocs)
            + b"".join(fi(fl[8 + i], v) for i, v in enumerate(grid)) + fs(fl[22], style)
            + struct.pack("<iq", fl[23], natoms) + tail)


def group_u2(tmp):
    print("── U 단위 2 (진행 step 규칙 · 덤프 온전성 · restart 머리) ──")
    try:
        m = load_mmr()
    except Exception as e:  # noqa: BLE001
        check("U5 make_mixer_resume 를 불러온다", False, repr(e))
        return
    ps = getattr(m, "progress_step", None)
    check("U5 진행 L = max(로그 마지막 thermo, 끝까지 쓰인 마지막 덤프) · 출처 표지",
          ps is not None and ps(6830000, 7056864) == (7056864, "dump") and ps(7060000, 7056864) == (7060000, "log")
          and ps(None, 7056864) == (7056864, "dump") and ps(6830000, None) == (6830000, "log") and ps(None, None) == (None, None),
          "progress_step 없음" if ps is None else [ps(6830000, 7056864), ps(7060000, 7056864)])
    if ps is not None:
        cc = m.choose_checkpoint
        rot = 1121213
        bad = []
        for kill in range(rot + 200000, RUN_TOTAL, 977):
            l_th, l_dp = (kill // 5000) * 5000, (kill // DE) * DE
            if cc(ps(l_th, l_dp)[0], 200000, 5000, rot) != cc(l_th, 200000, 5000, rot):
                bad.append(kill)
        check("U5 로그가 끝까지 있으면 (끊긴 step 까지 thermo 줄이 다 있으면) 새 규칙 = 옛 규칙 — 끊긴 step %d 곳 전부"
              % len(range(rot + 200000, RUN_TOTAL, 977)), not bad, bad[:5])
        got = [cc(ps(6830000, x)[0], 200000, 5000, rot) for x in (7056864, 7320672, 6924960)]
        check("U5 12-08 ibb 세 팔: 덤프 7,056,864 · 7,320,672 · 6,924,960 → 7,000,000 · 7,200,000 · 6,800,000 (최신)",
              got == [(7000000, "newest"), (7200000, "newest"), (6800000, "newest")], got)
    dc = getattr(m, "dump_complete", None)
    lcd = getattr(m, "last_complete_dump", None)
    if dc is None or lcd is None:
        check("U6 덤프 온전성 함수 (dump_complete · last_complete_dump) 가 있다", False, "없음")
    else:
        d = tmp / "post"
        d.mkdir()
        rows = [[i, 1, 0.1 * i, 0.2, 0.3, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 0.5] for i in range(1, 6)]
        for s in (32976, 65952, 98928):
            write_dump(d / ("mix_%d.liggghts" % s), s, rows)
        full = (d / "mix_98928.liggghts").read_text()
        cases = {"끝까지": (full, (98928, 5)), "줄 중간에서 잘림": (full[:-7], None), "마지막 개행 없음": (full[:-1], None),
                 "원자 줄 하나 모자람": (full[:full.rstrip("\n").rfind("\n") + 1], None),
                 "원자 줄 하나 더": (full + "6 1 0 0 0 0 0 0 0 0 0 0.5\n", None),
                 "파일 안 step 이 이름과 다름": (full.replace("\n98928\n", "\n98929\n", 1), None),
                 "덤프가 아님": ("x", None), "빈 파일": ("", None)}
        got = {}
        for label, (text, want) in cases.items():
            q = tmp / "c" / "mix_98928.liggghts"
            q.parent.mkdir(exist_ok=True)
            q.write_text(text)
            got[label] = dc(str(q))
        check("U6 덤프 온전성: 끝까지 쓰인 것만 (step, 원자 수) · 잘림 · 개행 없음 · 줄 수 · step 다름 · 덤프 아님 → None",
              all(got[k] == cases[k][1] for k in cases), got)
        (d / "mix_98928.liggghts").write_text(full[:len(full) // 2])
        r = lcd([str(x) for x in d.glob("mix_*.liggghts")])
        check("U6 마지막 덤프가 반쯤 쓰였으면 그 앞 장 (65,952) · 덜 쓰인 장 이름을 적는다",
              r is not None and r.get("step") == 65952 and r.get("natoms") == 5 and r.get("incomplete") == ["mix_98928.liggghts"], r)
    rh = getattr(m, "restart_header", None)
    if rh is None:
        check("U7 restart 머리 읽기 (restart_header) 가 있다", False, "없음")
    else:
        ref = exact_frames_header_reader()
        q = tmp / "r.bin"
        variants = {"정상": restart_header_bytes(7000000), "bigint step 큼": restart_header_bytes(123456789012),
                    "플래그 순서 다름": restart_header_bytes(7000000, flags=[0, 1, 2, 3, 4, 6, 5, 7] + list(range(8, 24))),
                    "매직 문자열로 시작 (새 LAMMPS)": b"LammpS RestartT\0" + restart_header_bytes(7000000),
                    "짧다": restart_header_bytes(7000000)[:40], "units 길이 0": restart_header_bytes(7000000, units="")}
        same, rows = True, {}
        for label, data in variants.items():
            q.write_bytes(data)
            try:
                a = rh(str(q))["step"]
            except ValueError:
                a = "ValueError"
            try:
                b = ref(str(q))["ntimestep"]
            except ValueError:
                b = "ValueError"
            rows[label] = (a, b)
            same = same and a == b
        check("U7 restart 머리 step = scripts/mixer_exact_frames.py 의 읽기와 같다 (정상 · 이상 여섯 가지)",
              same and rows["정상"] == (7000000, 7000000) and rows["플래그 순서 다름"][0] == "ValueError", rows)
        q.write_bytes(restart_header_bytes(7000000, natoms=99876))
        n1 = rh(str(q)).get("natoms")
        q.write_bytes(restart_header_bytes(7000000, style="hybrid"))
        n2 = rh(str(q)).get("natoms")
        q.write_bytes(restart_header_bytes(7000000, flags=list(range(23)) + [99]))
        n3 = rh(str(q)).get("natoms")
        check("U7 머리 원자 수 = ATOM_STYLE 바로 뒤가 NATOMS 일 때만 (hybrid · 다른 플래그 → 모름 = None)",
              (n1, n2, n3) == (99876, None, None), (n1, n2, n3))


# ───────────────────────── D: dry run 1 ─────────────────────────
def mutate_find(fx, label, code, change, restore, expect_rc=2, **extra):
    change()
    try:
        r = fx.tool("find", **extra)
    finally:
        restore()
    got = codes(r.stdout)
    check("D2 find 멈춤 — %s → [%s] · 아무것도 안 씀 · sbatch 0" % (label, code),
          r.returncode == expect_rc and code in got and no_state(fx) and not fx.sbatch_calls(), (r.returncode, got, r.stdout[-1200:]))


def group_d(py, keep):
    print("── D 시험 운전 1 (가짜 Slurm · 가짜 LIGGGHTS) ──")
    TRANSCRIPT.append("════════ D 시험 운전 1 — 로그가 끝까지 있는 원 런 (진행 L = 로그) ════════")
    tmp = Path(tempfile.mkdtemp(prefix="mb2r_d_"))
    try:
        fx = Fixture(tmp, py)
        fx.build()
        fr = {a: fx.arms[a][5] // DE for a in fx.arms}
        check("D0 고정물: 원 런 프레임 214 · 222 · 210 (TIMEOUT 흉내)", (fr["B2S3U"], fr["B2S4U"], fr["B2S4C"]) == (214, 222, 210), fr)
        r = fx.run_block()
        check("D1 블록 붙여넣기 (bash block.txt) → md5 게이트 통과 → find rc 0 · 세 팔", r.returncode == 0 and "FIND_DONE ok=3" in r.stdout,
              r.stdout[-2500:])
        out = r.stdout
        for arm, ck, f, which, mv, rw in (("B2S3U", 7000000, "restart/a.bin", "newest", 2, 22),
                                         ("B2S4U", 7200000, "restart/b.bin", "newest", 4, 16),
                                         ("B2S4C", 6800000, "restart/b.bin", "newest", 4, 28)):
            check("D1 %s 체크포인트 %d ← %s (%s) · 옮길 덤프 %d · 다시 쓸 장 %d" % (arm, ck, f, which, mv, rw),
                  ("FIND_OK arm=%s ckpt=%d file=%s which=%s" % (arm, ck, f, which)) in out
                  and re.search(r"FIND_OK arm=%s .* move=%d rewrite=%d " % (arm, mv, rw), out) is not None, out[-2500:])
        check("D1 다른 설치 사본 (pin 다름) 은 무시하고 알린다", "old_copy" in out and "무시" in out)
        check("D1 find 는 아무것도 안 바꿨다 (상태 폴더 없음 · log.lmp 없음 · sbatch 0)",
              no_state(fx) and not any((fx.run_dir(a) / "log.lmp").exists() for a in fx.arms) and not fx.sbatch_calls())
        # ── stops ──
        deck = fx.run_dir("B2S4U") / "in.mixer"
        keepb = deck.read_bytes()
        mutate_find(fx, "덱 한 줄 바뀜 (B2S4U)", "deck_sha", lambda: deck.write_bytes(keepb + b"# x\n"), lambda: deck.write_bytes(keepb))
        ret = fx.roots["B2S3U"] / "arms/B2S3U/return.json"
        keepr = ret.read_bytes()

        def bad_ret():
            j = json.loads(keepr)
            j["archive_hashes"]["b2_report.tar.gz"] = "0" * 64
            ret.write_text(json.dumps(j))
        mutate_find(fx, "회수 영수증 묶음 해시 다름 (B2S3U)", "return_hash", bad_ret, lambda: ret.write_bytes(keepr))
        jp = fx.slurm / "jobs/393710.json"
        keepj = jp.read_bytes()

        def running():
            j = json.loads(keepj)
            j.update(state="RUNNING", end=None)
            jp.write_text(json.dumps(j))
        mutate_find(fx, "원 잡이 아직 RUNNING (B2S4C)", "orig_state", running, lambda: jp.write_bytes(keepj))
        mutate_find(fx, "squeue 실패 (큐가 비었다고 보지 않는다)", "squeue", lambda: None, lambda: None, FAKE_SQUEUE_FAIL="1")
        dump = fx.run_dir("B2S4C") / "post/mix_6924960.liggghts"
        aside = tmp / "aside_dump"
        mutate_find(fx, "덤프 한 장 빠짐 (B2S4C)", "frames", lambda: shutil.move(str(dump), str(aside)),
                    lambda: shutil.move(str(aside), str(dump)))
        bb = fx.run_dir("B2S4U") / "restart/b.bin"
        keepbb, st = bb.read_bytes(), bb.stat()

        def trunc():
            bb.write_bytes(keepbb[:10])
            os.utime(str(bb), (st.st_atime, st.st_mtime))

        def untrunc():
            bb.write_bytes(keepbb)
            os.utime(str(bb), (st.st_atime, st.st_mtime))
        mutate_find(fx, "restart b.bin 이 잘림 (B2S4U)", "restart_size", trunc, untrunc)
        a3, b3 = fx.run_dir("B2S3U") / "restart/a.bin", fx.run_dir("B2S3U") / "restart/b.bin"
        sa, sb = a3.stat(), b3.stat()

        def swap():
            os.utime(str(a3), (sb.st_atime, sb.st_mtime))
            os.utime(str(b3), (sa.st_atime, sa.st_mtime))

        def unswap():
            os.utime(str(a3), (sa.st_atime, sa.st_mtime))
            os.utime(str(b3), (sb.st_atime, sb.st_mtime))
        mutate_find(fx, "a/b 시각이 짝수/홀수 규칙과 어긋남 (B2S3U)", "parity", swap, unswap)
        dup = fx.home / "backup/mixer-b2-w3-copy"
        mutate_find(fx, "같은 설치가 두 곳 (B2S4)", "ambiguous", lambda: shutil.copytree(str(fx.roots["B2S4U"]), str(dup)),
                    lambda: shutil.rmtree(str(fx.home / "backup")))
        keepl = fx.lmp.read_bytes()
        mutate_find(fx, "LIGGGHTS 바이너리가 바뀜", "binary_sha", lambda: fx.lmp.write_bytes(keepl + b"# changed\n"),
                    lambda: fx.lmp.write_bytes(keepl))
        w2 = fx.roots["B2S3U"]
        hidden = tmp / "outside_home_w2"
        mutate_find(fx, "B2S3U 설치가 HOME 아래에 없음", "missing", lambda: os.rename(str(w2), str(hidden)),
                    lambda: os.rename(str(hidden), str(w2)))
        log = fx.run_dir("B2S3U") / "log.liggghts"
        keeplog = log.read_bytes()
        post3, aside3 = fx.run_dir("B2S3U") / "post", tmp / "aside_post_b2s3u"

        def early_log():
            kept = [ln for ln in keeplog.decode().split("\n") if not re.match(r"^ +(\d+) +\d+ ", ln) or int(ln.split()[0]) <= 1000000]
            log.write_text("\n".join(kept) + "\n")
            shutil.move(str(post3), str(aside3))
            post3.mkdir()
            for k in (1, 2, 30):
                shutil.copy2(str(aside3 / ("mix_%d.liggghts" % (k * DE))), str(post3))

        def late_log():
            log.write_bytes(keeplog)
            shutil.rmtree(str(post3))
            shutil.move(str(aside3), str(post3))
        mutate_find(fx, "로그 · 덤프가 회전 시작 전에 끝남 (B2S3U)", "ckpt_rule", early_log, late_log)
        r = fx.tool("find")
        check("D2 되돌린 뒤 find 다시 rc 0", r.returncode == 0 and "FIND_DONE ok=3" in r.stdout, r.stdout[-1500:])
        # ── refusals before prepare ──
        r = fx.tool("start")
        check("D3 prepare 전 start 거부 · sbatch 0", r.returncode == 2 and "not_prepared" in codes(r.stdout) and not fx.sbatch_calls(), r.stdout[-800:])
        r = fx.tool("smoke")
        check("D3 prepare 전 smoke 거부 · sbatch 0", r.returncode == 2 and "not_prepared" in codes(r.stdout) and not fx.sbatch_calls(), r.stdout[-800:])
        # ── prepare ──
        r = fx.tool("prepare")
        check("D4 prepare rc 0 · 세 팔", r.returncode == 0 and r.stdout.count("PREPARE_OK ") == 3 and "PREPARE_DONE" in r.stdout, r.stdout[-2000:])
        for arm, ck, f, moved in (("B2S3U", 7000000, "restart/a.bin", [213, 214]),
                                  ("B2S4U", 7200000, "restart/b.bin", [219, 220, 221, 222]),
                                  ("B2S4C", 6800000, "restart/b.bin", [207, 208, 209, 210])):
            run = fx.run_dir(arm)
            rec = json.loads((run / "resume_receipt.json").read_text()) if (run / "resume_receipt.json").exists() else {}
            names = ["mix_%d.liggghts" % (k * DE) for k in moved]
            ok = (rec.get("checkpoint_step") == ck and rec.get("checkpoint_file") == f and rec.get("target") == RUN_TOTAL
                  and rec.get("dumps_moved") == names and rec.get("dumps_moved_to") == "post_pre_resume_%d" % ck
                  and (run / ("restart/resume_from_%d.bin" % ck)).read_bytes() == (run / f).read_bytes()
                  and (run / "log.lmp").read_bytes() == (run / "log.liggghts").read_bytes()
                  and (run / "in.resume").is_file() and (fx.rs(arm) / "prepare.json").is_file()
                  and sorted(os.listdir(str(run / ("post_pre_resume_%d" % ck)))) == sorted(names)
                  and len(list((run / "post").glob("mix_*.liggghts"))) == moved[0] - 1)
            check("D4 %s 영수증 ckpt %d · %s · 목표 %d · 뒤 덤프 %d 장 보존 (지우지 않음) · 체크포인트 사본" % (arm, ck, f, RUN_TOTAL, len(moved)), ok, rec)
        check("D4 prepare 는 잡을 안 띄웠다 (sbatch 0)", not fx.sbatch_calls())
        before = {a: (fx.rs(a) / "prepare.json").read_bytes() for a in fx.arms}
        r = fx.tool("prepare")
        check("D4 prepare 두 번째 = 그대로 (PREPARE_SKIP ×3 · 기록 안 바뀜)", r.returncode == 0 and r.stdout.count("PREPARE_SKIP ") == 3
              and all((fx.rs(a) / "prepare.json").read_bytes() == before[a] for a in fx.arms), r.stdout[-1500:])
        r = fx.tool("find")
        check("D4 prepare 뒤 find 도 rc 0 (상태 = PREPARED)", r.returncode == 0 and r.stdout.count("phase=PREPARED") == 3, r.stdout[-1500:])
        # ── start before smoke ──
        r = fx.tool("start")
        check("D5 시험 전 start 거부 · sbatch 0", r.returncode == 2 and "smoke_not_passed" in codes(r.stdout) and not fx.sbatch_calls(), r.stdout[-800:])
        # ── smoke ──
        r = fx.tool("smoke", FAKE_SQUEUE_EXTRA="777|other|RUNNING|20|cpu-60|cpu")
        check("D6 cpu-60 에 20 코어가 이미 있으면 시험도 안 낸다 (60 초과) · sbatch 0",
              r.returncode == 2 and "capacity" in codes(r.stdout) and not fx.sbatch_calls(), r.stdout[-800:])
        r = fx.tool("smoke", FAKE_SQUEUE_EXTRA="779|mxsB2S3U|PENDING|20|cpu-60|cpu")
        check("D6 같은 이름 잡이 큐에 있으면 안 낸다 · sbatch 0", r.returncode == 2 and "same_name" in codes(r.stdout) and not fx.sbatch_calls(), r.stdout[-800:])
        r = fx.tool("smoke", FAKE_SQUEUE_EXTRA="778|gpujob|RUNNING|20|rtx3090-5|rtx3090", FAKE_BAD="B2S4U:nan")
        sm = calls_named(fx, "mxs")
        check("D7 시험 제출 셋 (GPU qos 잡은 cpu-60 에 안 셈) · 이름 mxs<팔> · 30 분", r.returncode == 0 and r.stdout.count("SMOKE_SUBMITTED ") == 3
              and len(sm) == 3 and len(fx.sbatch_calls()) == 3 and all(opt(c, "time") == "0-00:30:00" for c in sm), r.stdout[-1500:])
        jids = re.findall(r"SMOKE_SUBMITTED arm=\S+ job=(\d+)", r.stdout)
        fx.wait_jobs(jids)
        r = fx.tool("smoke")
        check("D8 시험 판정: B2S3U PASS · B2S4U FAIL (첫 thermo 줄 nan = G3) · B2S4C PASS",
              "SMOKE_PASS arm=B2S3U" in r.stdout and re.search(r"SMOKE_FAIL arm=B2S4U .*gates=\S*G3", r.stdout) is not None
              and "SMOKE_PASS arm=B2S4C" in r.stdout and "SMOKE_ALL_PASS" not in r.stdout, r.stdout[-2000:])
        res = json.loads((fx.rs("B2S3U") / "smoke_1_result.json").read_text())
        check("D8 B2S3U 시험 기록: RESUME_STEP 7000000 = 체크포인트 · 원자 50 = 원 로그 · thermo 유한 · 목표 7005000 도달",
              res.get("result") == "PASS" and res.get("resume_step") == 7000000 and res.get("atoms") == 50
              and res.get("atoms_original") == 50 and res.get("reached_target") is True, res)
        n_calls = len(fx.sbatch_calls())
        r = fx.tool("start")
        check("D9 시험 하나라도 실패면 start 거부 · 새 sbatch 0", r.returncode == 2 and "smoke_not_passed" in codes(r.stdout)
              and len(fx.sbatch_calls()) == n_calls, r.stdout[-800:])
        r = fx.tool("smoke", "--retry", "B2S3U")
        check("D9 통과한 팔은 --retry 거부", r.returncode == 2 and len(fx.sbatch_calls()) == n_calls, r.stdout[-600:])
        r = fx.tool("smoke", "--retry", "B2S4U", FAKE_SQUEUE_EXTRA="880|mxsB2S3U|RUNNING|20|cpu-60|cpu")
        jid = re.findall(r"SMOKE_SUBMITTED arm=B2S4U job=(\d+) attempt=2", r.stdout)
        check("D10 실패한 팔만 --retry (시도 2 · 새 폴더 · 다른 팔 시험이 큐에 있어도 됨)", r.returncode == 0 and len(jid) == 1
              and len(fx.sbatch_calls()) == n_calls + 1 and (fx.rs("B2S4U") / "smoke_2").is_dir(), r.stdout[-800:])
        fx.wait_jobs(jid)
        r = fx.tool("smoke")
        check("D10 다시 판정 → 셋 다 PASS", "SMOKE_ALL_PASS" in r.stdout and r.stdout.count("SMOKE_PASS ") == 3, r.stdout[-1500:])
        n_calls = len(fx.sbatch_calls())
        check("D10 여기까지 sbatch = 시험 잡만 (mxs 4 · mxr 0)", len(calls_named(fx, "mxs")) == 4 and not calls_named(fx, "mxr") and n_calls == 4)
        # ── start ──
        r = fx.tool("start", FAKE_SQUEUE_EXTRA="881|mxsB2S4C|RUNNING|20|cpu-60|cpu")
        check("D11 시험 잡이 아직 큐에 있으면 start 안 함 [same_name] · sbatch 0", r.returncode == 2 and "same_name" in codes(r.stdout)
              and len(fx.sbatch_calls()) == n_calls, r.stdout[-800:])
        r = fx.tool("start", FAKE_DIVERGE="MIXER_B2_B2S4C")
        rs = calls_named(fx, "mxr")
        times = {opt(c, "job-name"): opt(c, "time") for c in rs}
        check("D11 start → 재개 잡 셋 (mxr<팔> · 20 코어씩 · 60) · 감시자 셋", r.returncode == 0 and r.stdout.count("START_SUBMITTED ") == 3
              and len(rs) == 3, r.stdout[-1500:])
        check("D11 --time = 남은 장 × 관측 분/장 × 2 + 60 분 (올림) — 11 · 8 · 14 시간",
              times == {"mxrB2S3U": "0-11:00:00", "mxrB2S4U": "0-08:00:00", "mxrB2S4C": "0-14:00:00"}, times)
        check("D11 재개 잡 출력 = 새 이름 (원 slurm.stdout · log.liggghts 를 덮지 않음)",
              all(opt(c, "output").endswith("/slurm.resume.stdout") for c in rs))
        t0 = time.time()
        while time.time() - t0 < 180 and not all((fx.rs(a) / "return.json").exists() for a in fx.arms):
            time.sleep(0.3)
        check("D12 감시자가 세 잡 끝에 바로 회수 (return.json 셋)", all((fx.rs(a) / "return.json").exists() for a in fx.arms),
              [(a, (fx.rs(a) / "monitor.log").read_text()[-600:] if (fx.rs(a) / "monitor.log").exists() else "") for a in fx.arms])
        for arm, ck, nf_o, nf_r, ident in (("B2S3U", 7000000, 212, 22, True), ("B2S4U", 7200000, 218, 16, True),
                                          ("B2S4C", 6800000, 206, 28, False)):
            verify_return(fx, arm, ck, nf_o, nf_r, ident, live=True)
        r = fx.tool("collect")
        check("D13 collect = 이미 회수 → 요약만 (rc 0 · 새 묶음 없음)", r.returncode == 0 and r.stdout.count("RETURN arm=") == 3
              and all(len(list((fx.roots[a] / "arms" / a).glob("collection_resume_*"))) == 1 for a in fx.arms), r.stdout[-1500:])
        r = fx.tool("status")
        check("D13 status rc 0 · 세 팔 COLLECTED", r.returncode == 0 and r.stdout.count("phase=COLLECTED") == 3, r.stdout[-1500:])
        r = fx.tool("watch")
        check("D13 watch rc 0 · 이 잡 셋만 (mxr 셋)", r.returncode == 0 and all(a in r.stdout for a in fx.arms), r.stdout[-1500:])
        n = len(fx.sbatch_calls())
        r = fx.tool("start")
        check("D14 start 다시 = 이미 제출 → 아무것도 안 냄", r.returncode == 0 and r.stdout.count("START_SKIP ") == 3 and len(fx.sbatch_calls()) == n, r.stdout[-800:])
        calls = fx.sbatch_calls()
        names = [opt(c, "job-name") for c in calls]
        first_r = min(i for i, nme in enumerate(names) if nme.startswith("mxr"))
        check("D15 sbatch 감사: 시험 4 (mxs) → 재개 3 (mxr) · 그 밖 0 · 재개는 시험 넷 뒤",
              len(calls) == 7 and all(nme.startswith("mxs") for nme in names[:first_r]) and first_r == 4
              and sorted(names[4:]) == ["mxrB2S3U", "mxrB2S4C", "mxrB2S4U"], names)
        alive = []
        for a in fx.arms:
            mj = fx.rs(a) / "monitor.json"
            if mj.exists():
                pid = json.loads(mj.read_text())["pid"]
                for _ in range(50):
                    try:
                        os.kill(pid, 0)
                    except OSError:
                        break
                    time.sleep(0.1)
                else:
                    alive.append(pid)
        check("D16 감시자는 회수 뒤 스스로 끝났다", not alive, alive)
        for pid in alive:
            try:
                os.kill(pid, 15)
            except OSError:
                pass
    finally:
        if keep:
            print("   (남김: " + str(tmp) + ")")
        else:
            shutil.rmtree(str(tmp), ignore_errors=True)


def verify_return(fx, arm, ck, nf_o, nf_r, identical, live, tag="D12"):
    """The operator template's LOCAL check, applied to a resumed return + resume-specific checks."""
    ctx = fx.roots[arm] / "arms" / arm
    r = json.loads((fx.rs(arm) / "return.json").read_text())
    folder = r.get("directory", "")
    out = ctx / folder
    h = {}
    if (out / "SHA256SUMS").exists():
        h = {n: v for v, n in (s.split("  ", 1) for s in (out / "SHA256SUMS").read_text().splitlines())}
    ok = (set(h) == {"b2_report.tar.gz", "b2_full_result.tar.gz"} and r["archive_hashes"] == h
          and all(sha(out / n) == v for n, v in h.items()) and r["role"] == arm and r["case"] == "MIXER_B2_" + arm
          and r["release_pin"] == TESTPIN and re.fullmatch(r"collection_[a-zA-Z0-9_]+", folder) is not None)
    embedded = None
    if ok:
        with tarfile.open(str(out / "b2_report.tar.gz")) as t:
            embedded = json.load(t.extractfile("arms/" + arm + "/evidence/" + folder + ".json"))
            members = t.getnames()
    ok = ok and embedded == {k: v for k, v in r.items() if k not in ("directory", "archive_hashes")}
    ok = ok and r["job_id"] == r["scheduler"]["job_id"]
    check(tag + " %s 회수 = 운영자 LOCAL 검사 통과 (SHA256SUMS · 묶음 안 영수증 = return.json · 잡 번호)" % arm, ok, r)
    tmpl = json.loads((ctx / "evidence" / (fx.arms[arm][7] + ".json")).read_text())
    check(tag + " %s 기록 열쇠 = 원 TIMEOUT 기록 열쇠 그대로 + resume 하나" % arm,
          list(r) == list(tmpl) + ["resume", "directory", "archive_hashes"], list(r))
    want_w9 = "LIVE_TERMINAL_MATCH" if live else "RECOVERY_ONLY"
    want_disp = "COMPLETE" if live else "TECH_MISSING"
    check(tag + " %s COMPLETED 0:0 · runner_rc 0 · 234 장 정확 · W9 %s · %s" % (arm, want_w9, want_disp),
          r["scheduler"]["state"] == "COMPLETED" and r["scheduler"]["exit_code"] == "0:0" and r["runner_rc"] == 0
          and r["frame_count"] == 234 and r["exact_frame_names"] is True and r["w9"] == want_w9
          and r["disposition"] == want_disp and r["return_ready"] is (want_disp == "COMPLETE")
          and r["job_end_id"] == r["job_id"], {k: r[k] for k in ("scheduler", "runner_rc", "frame_count", "w9", "disposition")})
    res = r.get("resume", {})
    ov = res.get("overlap", {})
    check(tag + " %s resume 표지: RESUMED_FROM_CHECKPOINT · 원 잡 · ckpt %d · 원 %d 장 + 재개 %d 장 · 원 회수 묶음 해시" % (arm, ck, nf_o, nf_r),
          res.get("label") == "RESUMED_FROM_CHECKPOINT" and res.get("original_job_id") == fx.arms[arm][4]
          and res.get("checkpoint_step") == ck and res.get("frames_from_original") == nf_o and res.get("frames_from_resume") == nf_r
          and res.get("original_return", {}).get("archive_hashes", {}).get("b2_report.tar.gz") ==
          json.loads((fx.profile_path).read_text())["arms"][arm]["report"], res)
    if identical:
        check(tag + " %s 겹침 대조: 보존한 덤프 = 다시 쓴 덤프 (cmp 같음 · 최대 차 0)" % arm,
              ov.get("identical") == ov.get("frames") and ov.get("differs") == 0 and ov.get("frames", 0) > 0, ov)
    else:
        check(tag + " %s 겹침 대조: 다름을 보고 (실패 아님 · 최대 |Δx| · |Δv| · |Δf| > 0 · 접선력/토크 = 덤프에 없음)" % arm,
              ov.get("differs") == ov.get("frames") and ov.get("frames", 0) > 0 and ov.get("max_abs", {}).get("position", 0) > 0
              and ov.get("max_abs", {}).get("velocity", 0) > 0 and ov.get("tangential_force") == "not in dump"
              and r["disposition"] == want_disp, ov)
    check(tag + " %s 전체 묶음: 끝 장 · 보존 폴더 · 재개 로그 · 원 로그 그대로" % arm,
          True if not ok else all(n in tarfile.open(str(out / "b2_full_result.tar.gz")).getnames() for n in (
              "MIXER_B2_%s/post/mix_7716384.liggghts" % arm, "MIXER_B2_%s/post_pre_resume_%d/%s" % (arm, ck, res.get("overlap", {}).get("items", [{}])[0].get("frame", "?")),
              "MIXER_B2_%s/log.resume.liggghts" % arm, "MIXER_B2_%s/log.liggghts" % arm, "MIXER_B2_%s/job_end.resume.json" % arm)))
    if ok:
        check(tag + " %s 보고 묶음: 원 증거 목록 + 재개 기록 (prepare · 시험 · start · 겹침)" % arm,
              any(m.endswith("resume_20261208/prepare.json") for m in members)
              and any(m.endswith("resume_20261208/start.json") for m in members)
              and any("/resume_20261208/overlap_" in m for m in members)
              and "release.json" in members and any(m.endswith("control/approval.json") for m in members), members[:40])


# ───────────────────────── E: dry run 2 ─────────────────────────
def group_e(py, keep):
    print("── E 시험 운전 2 (하나 앞 체크포인트 · 감시자 없이 · collect 멈춤 · 수동 회수) ──")
    TRANSCRIPT.append("════════ E 시험 운전 2 — B2S4C 가 체크포인트 step 에서 끊김 (하나 앞) · 감시자 없이 · collect 멈춤 ════════")
    tmp = Path(tempfile.mkdtemp(prefix="mb2r_e_"))
    try:
        fx = Fixture(tmp, py, variant="older")
        fx.build()
        r = fx.run_block()
        check("E1 B2S4C 가 체크포인트 step 에서 끊김 → 하나 앞 6,600,000 ← restart/a.bin (older)",
              r.returncode == 0 and "FIND_OK arm=B2S4C ckpt=6600000 file=restart/a.bin which=older" in r.stdout
              and re.search(r"FIND_OK arm=B2S4C .* move=6 rewrite=34 ", r.stdout) is not None, r.stdout[-2000:])
        deck = fx.run_dir("B2S3U") / "in.mixer"
        keepb = deck.read_bytes()
        deck.write_bytes(keepb + b"# x\n")
        try:
            r = fx.tool("prepare")
        finally:
            deck.write_bytes(keepb)
        check("E2 find 문제가 있으면 prepare 도 멈춘다 · 영수증 없음",
              r.returncode == 2 and "deck_sha" in codes(r.stdout) and not any((fx.run_dir(a) / "resume_receipt.json").exists() for a in fx.arms),
              r.stdout[-800:])
        r = fx.tool("prepare")
        check("E3 prepare rc 0", r.returncode == 0, r.stdout[-800:])
        rec = json.loads((fx.run_dir("B2S4C") / "resume_receipt.json").read_text())
        check("E3 B2S4C 영수증 = older · a.bin · 6,600,000 · 덤프 6 장 보존", rec.get("checkpoint_choice") == "older"
              and rec.get("checkpoint_file") == "restart/a.bin" and rec.get("checkpoint_step") == 6600000
              and len(rec.get("dumps_moved", [])) == 6, rec)
        r = fx.tool("smoke")
        jids = re.findall(r"SMOKE_SUBMITTED arm=\S+ job=(\d+)", r.stdout)
        fx.wait_jobs(jids)
        r = fx.tool("smoke")
        check("E4 시험 셋 PASS", "SMOKE_ALL_PASS" in r.stdout, r.stdout[-1200:])
        r = fx.tool("start", "--no-monitor")
        jids = re.findall(r"START_SUBMITTED arm=\S+ job=(\d+)", r.stdout)
        check("E5 start --no-monitor → 잡 셋 · 감시자 없음", r.returncode == 0 and len(jids) == 3
              and not any((fx.rs(a) / "monitor.json").exists() for a in fx.arms), r.stdout[-1000:])
        fx.wait_jobs(jids)
        root = fx.roots["B2S4U"]
        frp = root / "fr_pair.py"
        keepf = frp.read_bytes()
        profile = fx.profile_path.read_bytes()
        frp.write_bytes(keepf + b"# drift\n")
        r = fx.tool("collect")
        frp.write_bytes(keepf)
        check("E6 collect 멈춤 — fr_pair.py 가 릴리스와 다름 [fr_pair_sha] · 묶음 안 만듦",
              r.returncode == 2 and "fr_pair_sha" in codes(r.stdout) and not (fx.rs("B2S4U") / "return.json").exists(), r.stdout[-1000:])

        def with_profile_fr(text):
            frp.write_text(text, encoding="utf-8")
            p = json.loads(profile)
            for a in ("B2S4U", "B2S4C"):
                p["arms"][a]["fr_pair"] = sha(frp)
            fx.profile_path.write_text(json.dumps(p))
        src = keepf.decode()
        with_profile_fr(src.replace("def classify(state, normal, frames_ok, w9):", "def classify_renamed(state, normal, frames_ok, w9):"))
        r = fx.tool("collect")
        check("E7 collect 멈춤 — fr_pair 에 classify 가 없음 [fr_pair_api] (원 함수 없이 새 꼴을 만들지 않는다)",
              r.returncode == 2 and "fr_pair_api" in codes(r.stdout) and not (fx.rs("B2S4U") / "return.json").exists(), r.stdout[-1000:])
        line = 'evidence.extend(p for p in sorted((ctx/"evidence").rglob("*")) if p.is_file())'
        assert src.count(line) == 1
        with_profile_fr(src.replace(line, "pass"))
        r = fx.tool("collect")
        check("E8 collect 멈춤 — 원 보고 묶음 증거 목록이 기준과 다름 [fr_pair_format] · 없는 줄을 적는다",
              r.returncode == 2 and "fr_pair_format" in codes(r.stdout) and "evidence.extend" in r.stdout
              and not (fx.rs("B2S4U") / "return.json").exists(), r.stdout[-1000:])
        frp.write_bytes(keepf)
        fx.profile_path.write_bytes(profile)
        r = fx.tool("collect")
        check("E9 수동 collect → 회수 셋 (감시자가 없었으니 W9 = RECOVERY_ONLY → TECH_MISSING, 원 B2S3 와 같은 규칙)",
              r.returncode == 0 and r.stdout.count("RETURN arm=") == 3 and "w9=RECOVERY_ONLY" in r.stdout, r.stdout[-1500:])
        for arm, ck, nf_o, nf_r in (("B2S3U", 7000000, 212, 22), ("B2S4U", 7200000, 218, 16), ("B2S4C", 6600000, 200, 34)):
            verify_return(fx, arm, ck, nf_o, nf_r, True, live=False)
    finally:
        if keep:
            print("   (남김: " + str(tmp) + ")")
        else:
            shutil.rmtree(str(tmp), ignore_errors=True)


# ───────────────────────── R: dry run 3 (the 12-08 ibb numbers) ─────────────────────────
R_EXPECT = {  # arm: (ckpt, file, frames kept from the original, frames re-written, preserved dumps, --time)
    "B2S3U": (7000000, "restart/a.bin", 212, 22, [213, 214], "0-20:00:00"),
    "B2S4U": (7200000, "restart/b.bin", 218, 16, [219, 220, 221, 222], "0-08:00:00"),
    "B2S4C": (6800000, "restart/b.bin", 206, 28, [207, 208, 209, 210], "0-10:00:00"),
}


def mutate_r(fx, label, want, change, restore, absent=(), **extra):
    change()
    try:
        r = fx.tool("find", **extra)
    finally:
        restore()
    got = codes(r.stdout)
    check("R2 find 멈춤 — %s → %s · 아무것도 안 씀 · sbatch 0" % (label, "+".join(sorted(want))),
          r.returncode == 2 and set(want) <= got and not (set(absent) & got) and no_state(fx) and not fx.sbatch_calls(),
          (r.returncode, sorted(got), r.stdout[-1500:]))
    return r


def group_r(py, keep):
    print("── R 시험 운전 3 (12-08 ibb 숫자: 로그가 6,830,000 에서 끝남 · 덤프는 더 감) ──")
    TRANSCRIPT.append("════════ R 시험 운전 3 — 12-08 ibb find 숫자 그대로 (로그 끝 6,830,000 · restart 크기 · 시각 · 분/장 24.79 · 12.86 · 8.69) ════════")
    tmp = Path(tempfile.mkdtemp(prefix="mb2r_r_"))
    try:
        fx = Fixture(tmp, py, variant="ibb1208")
        fx.build()
        r = fx.run_block()
        out = r.stdout
        check("R1 블록 → find rc 0 · 세 팔 (12-08 ibb 그대로: 로그 끝 6,830,000 · 덤프 214 · 222 · 210 장)",
              r.returncode == 0 and "FIND_DONE ok=3" in out, out[-3000:])
        for arm, (ck, f, nf_o, nf_r, kept, wall) in R_EXPECT.items():
            spec = IBB1208[arm]
            pat = (r"FIND_OK arm=%s ckpt=%d file=%s which=newest log=6830000 dump=%d L=%d src=dump .*move=%d rewrite=%d "
                   r".*mpf=%.2f time=%s " % (arm, ck, re.escape(f), spec["last_dump"], spec["last_dump"], len(kept), nf_r,
                                            spec["mpf"], wall))
            check("R1 %s 체크포인트 %s ← %s · 진행 L = 덤프 %s (로그 6,830,000) · 다시 쓸 장 %d (%d–234) · 보존 %d · --time %s"
                  % (arm, format(ck, ","), f, format(spec["last_dump"], ","), nf_r, nf_o + 1, len(kept), wall),
                  re.search(pat, out) is not None, [ln for ln in out.splitlines() if ln.startswith("FIND_OK arm=" + arm)])
        check("R1 find 가 두 출처를 다 찍고 어느 쪽을 썼는지 적는다",
              out.count("로그 마지막 thermo  6,830,000") == 3 and "마지막 온전한 덤프  7,056,864" in out
              and "진행 L              7,320,672 ← 덤프" in out and "진행 L              6,924,960 ← 덤프" in out, out[-3000:])
        check("R1 restart 줄 = 크기 · 시각 · 머리 step (find 가 찍은 그대로)",
              "restart/a.bin       31,442,225 B · 12-05 19:21:51 · 머리 step 7,000,000" in out
              and "restart/b.bin       30,333,521 B · 12-05 16:53:30 · 머리 step 6,800,000" in out
              and "restart/b.bin       31,263,121 B · 12-08 11:09:52 · 머리 step 7,200,000" in out
              and "restart/a.bin       30,825,041 B · 12-08 10:41:55 · 머리 step 6,600,000" in out, out[-3000:])
        check("R1 원자 수 = 덤프 앞뒤 · 머리 (원 로그에 그 step 줄이 없어도)", out.count("atoms=50 ") == 3, out[-2000:])
        check("R1 find 는 아무것도 안 바꿨다", no_state(fx) and not fx.sbatch_calls())
        # ── stops on this state ──
        run4 = fx.run_dir("B2S4U")
        aside = tmp / "aside_b2s4u"
        prof_keep = fx.profile_path.read_bytes()
        ctx4 = fx.roots["B2S4U"] / "arms/B2S4U"
        ret4, ev4 = ctx4 / "return.json", ctx4 / "evidence" / (fx.arms["B2S4U"][7] + ".json")
        keep_ret, keep_ev = ret4.read_bytes(), ev4.read_bytes()

        def window():
            aside.mkdir()
            for k in (219, 220, 221, 222):
                shutil.move(str(run4 / "post" / ("mix_%d.liggghts" % (k * DE))), str(aside))
            pj = json.loads(prof_keep)
            pj["arms"]["B2S4U"]["frames"] = 218
            fx.profile_path.write_text(json.dumps(pj))
            for path, raw in ((ret4, keep_ret), (ev4, keep_ev)):
                j = json.loads(raw)
                j["frame_count"] = 218
                path.write_text(json.dumps(j))

        def unwindow():
            for q in aside.iterdir():
                shutil.move(str(q), str(run4 / "post"))
            aside.rmdir()
            fx.profile_path.write_bytes(prof_keep)
            ret4.write_bytes(keep_ret)
            ev4.write_bytes(keep_ev)
        rr = mutate_r(fx, "체크포인트 7,200,000 이 마지막 덤프 (218) 뒤에 쓰임 (B2S4U · 로그도 늦음) — 짝수/홀수 · 머리가 어긋남",
                      {"parity", "restart_header"}, window, unwindow)
        check("R2 그 멈춤 문구가 원인을 짚는다 (마지막 덤프 뒤에 쓰인 체크포인트)", "마지막 덤프 뒤" in rr.stdout, rr.stdout[-1500:])
        d14 = fx.run_dir("B2S3U") / "post/mix_7056864.liggghts"
        keep14, st14 = d14.read_bytes(), d14.stat()

        def half():
            d14.write_bytes(keep14[:len(keep14) // 2])
            os.utime(str(d14), (st14.st_atime, st14.st_mtime))

        def unhalf():
            d14.write_bytes(keep14)
            os.utime(str(d14), (st14.st_atime, st14.st_mtime))
        half()
        try:
            r = fx.tool("find")
        finally:
            unhalf()
        check("R3 마지막 덤프 (214) 가 반쯤 쓰임 → 그 앞 장 7,023,888 로 L · 체크포인트 그대로 7,000,000 · 덜 쓰인 장을 적는다",
              r.returncode == 0 and re.search(r"FIND_OK arm=B2S3U ckpt=7000000 file=restart/a\.bin which=newest log=6830000 "
                                              r"dump=7023888 L=7023888 src=dump .*move=2 rewrite=22 ", r.stdout) is not None
              and "덜 쓰인 덤프 1 장: mix_7056864.liggghts" in r.stdout and no_state(fx), r.stdout[-2500:])
        a3 = fx.run_dir("B2S3U") / "restart/a.bin"
        keep_a3, st_a3 = a3.read_bytes(), a3.stat()

        def forge():
            data = bytearray(keep_a3)
            i = data.find(struct.pack("<iq", 5, 7000000))
            data[i:i + 12] = struct.pack("<iq", 5, 7200000)
            a3.write_bytes(bytes(data))
            os.utime(str(a3), (st_a3.st_atime, st_a3.st_mtime))

        def unforge():
            a3.write_bytes(keep_a3)
            os.utime(str(a3), (st_a3.st_atime, st_a3.st_mtime))
        mutate_r(fx, "a.bin 머리 step 을 7,200,000 으로 바꿈 (B2S3U · 크기 · 시각 그대로)", {"restart_header"}, forge, unforge,
                 absent={"parity"})
        b4c = fx.run_dir("B2S4C") / "restart/b.bin"
        st_b = b4c.stat()
        t206 = (fx.run_dir("B2S4C") / ("post/mix_%d.liggghts" % (206 * DE))).stat().st_mtime
        mutate_r(fx, "b.bin 시각이 그 앞 덤프 (206) 보다 이름 (B2S4C · a.bin 보다는 늦어 최신 그대로)", {"restart_mtime"},
                 lambda: os.utime(str(b4c), (st_b.st_atime, t206 - 60)), lambda: os.utime(str(b4c), (st_b.st_atime, st_b.st_mtime)),
                 absent={"parity", "restart_header"})
        r = fx.tool("find")
        check("R3 되돌린 뒤 find 다시 rc 0", r.returncode == 0 and "FIND_DONE ok=3" in r.stdout, r.stdout[-1500:])
        # ── make_mixer_resume.py alone on a copy of each run folder (same rule) ──
        for arm, (ck, f, nf_o, nf_r, kept, wall) in R_EXPECT.items():
            cp = tmp / "mmr_copy" / arm
            shutil.copytree(str(fx.run_dir(arm)), str(cp))
            shutil.copy2(str(cp / "log.liggghts"), str(cp / "log.lmp"))
            rr = subprocess.run([sys.executable, str(MMR), str(cp)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                universal_newlines=True, timeout=300)
            rec = json.loads((cp / "resume_receipt.json").read_text()) if (cp / "resume_receipt.json").exists() else {}
            check("R4 make_mixer_resume.py 만으로 (%s): ckpt %s ← %s · 진행 = 덤프 %s · 보존 %d 장"
                  % (arm, format(ck, ","), f, format(IBB1208[arm]["last_dump"], ","), len(kept)),
                  rr.returncode == 0 and rec.get("checkpoint_step") == ck and rec.get("checkpoint_file") == f
                  and rec.get("checkpoint_choice") == "newest" and rec.get("progress_source") == "dump"
                  and rec.get("progress_step") == IBB1208[arm]["last_dump"] and rec.get("last_logged_step") == 6830000
                  and rec.get("dumps_moved") == ["mix_%d.liggghts" % (k * DE) for k in kept]
                  and (rec.get("restart_header_steps") or {}).get(f) == ck, (rr.stdout[-800:], rec))
            shutil.rmtree(str(cp))
        # ── the chain ──
        r = fx.tool("prepare")
        check("R5 prepare rc 0 · 세 팔", r.returncode == 0 and r.stdout.count("PREPARE_OK ") == 3, r.stdout[-2000:])
        for arm, (ck, f, nf_o, nf_r, kept, wall) in R_EXPECT.items():
            run = fx.run_dir(arm)
            rec = json.loads((run / "resume_receipt.json").read_text()) if (run / "resume_receipt.json").exists() else {}
            pr = json.loads((fx.rs(arm) / "prepare.json").read_text()) if (fx.rs(arm) / "prepare.json").exists() else {}
            names = ["mix_%d.liggghts" % (k * DE) for k in kept]
            check("R5 %s prepare 기록: ckpt %s · %s · 진행 덤프 %s · 보존 %s" % (arm, format(ck, ","), f, format(IBB1208[arm]["last_dump"], ","),
                                                                     ", ".join(str(k) for k in kept)),
                  rec.get("checkpoint_step") == ck and rec.get("checkpoint_file") == f and rec.get("dumps_moved") == names
                  and pr.get("progress", {}).get("source") == "dump" and pr.get("progress", {}).get("step") == IBB1208[arm]["last_dump"]
                  and pr.get("progress", {}).get("log_step") == 6830000 and pr.get("original_atoms") == 50
                  and sorted(os.listdir(str(run / ("post_pre_resume_%d" % ck)))) == sorted(names), (rec, pr.get("progress")))
        r = fx.tool("find")
        check("R5 prepare 뒤 find rc 0 (PREPARED · 같은 체크포인트)", r.returncode == 0 and r.stdout.count("phase=PREPARED") == 3
              and all(("FIND_OK arm=%s ckpt=%d " % (a, R_EXPECT[a][0])) in r.stdout for a in R_EXPECT), r.stdout[-2000:])
        r = fx.tool("smoke")
        jids = re.findall(r"SMOKE_SUBMITTED arm=\S+ job=(\d+)", r.stdout)
        check("R6 시험 제출 셋 (복사 폴더의 로그는 6,830,000 에서 끝난 그대로)", r.returncode == 0 and len(jids) == 3, r.stdout[-1500:])
        fx.wait_jobs(jids)
        r = fx.tool("smoke")
        check("R6 시험 판정 셋 다 PASS", "SMOKE_ALL_PASS" in r.stdout, r.stdout[-2000:])
        for arm, (ck, f, nf_o, nf_r, kept, wall) in R_EXPECT.items():
            d = fx.rs(arm) / "smoke_1"
            sr = json.loads((d / "smoke_receipt.json").read_text()) if (d / "smoke_receipt.json").exists() else {}
            res = json.loads((fx.rs(arm) / "smoke_1_result.json").read_text()) if (fx.rs(arm) / "smoke_1_result.json").exists() else {}
            check("R6 %s 시험: 진행 증거 = 보존한 마지막 덤프 (--progress-dump) · RESUME_STEP %s · 원자 50 · 덤프는 시험 폴더에 안 넣음"
                  % (arm, format(ck, ",")),
                  sr.get("checkpoint_step") == ck and str(sr.get("progress_dump", "")).endswith(
                      "post_pre_resume_%d/mix_%d.liggghts" % (ck, IBB1208[arm]["last_dump"]))
                  and res.get("result") == "PASS" and res.get("resume_step") == ck and res.get("atoms_original") == 50
                  and not list((d / "post").glob("*")), (sr, res.get("gates_failed")))
        r = fx.tool("start")
        rs = calls_named(fx, "mxr")
        times = {opt(c, "job-name"): opt(c, "time") for c in rs}
        check("R7 start → --time = 남은 장 × 관측 분/장 (24.79 · 12.86 · 8.69) × 2 + 60 분 (올림) → 20 · 8 · 10 시간",
              r.returncode == 0 and times == {"mxr" + a: R_EXPECT[a][5] for a in R_EXPECT}, (times, r.stdout[-1200:]))
        t0 = time.time()
        while time.time() - t0 < 180 and not all((fx.rs(a) / "return.json").exists() for a in fx.arms):
            time.sleep(0.3)
        for arm, (ck, f, nf_o, nf_r, kept, wall) in R_EXPECT.items():
            if not (fx.rs(arm) / "return.json").exists():
                check("R8 %s 감시자가 회수했다 (return.json)" % arm, False, "없음")
                continue
            verify_return(fx, arm, ck, nf_o, nf_r, True, live=True, tag="R8")
            rj = json.loads((fx.rs(arm) / "return.json").read_text())
            prog = (rj.get("resume") or {}).get("progress") or {}
            check("R8 %s 회수 기록 resume.progress = 로그 6,830,000 · 덤프 %s → 덤프" % (arm, format(IBB1208[arm]["last_dump"], ",")),
                  prog.get("log_step") == 6830000 and prog.get("step") == IBB1208[arm]["last_dump"] and prog.get("source") == "dump", prog)
        for a in fx.arms:
            mj = fx.rs(a) / "monitor.json"
            if mj.exists():
                pid = json.loads(mj.read_text())["pid"]
                for _ in range(50):
                    try:
                        os.kill(pid, 0)
                    except OSError:
                        break
                    time.sleep(0.1)
                else:
                    try:
                        os.kill(pid, 15)
                    except OSError:
                        pass
    finally:
        if keep:
            print("   (남김: " + str(tmp) + ")")
        else:
            shutil.rmtree(str(tmp), ignore_errors=True)


def group_m():
    print("── M make_mixer_resume.py --selftest ──")
    r = subprocess.run([sys.executable, str(MMR), "--selftest"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       universal_newlines=True, timeout=600)
    check("M1 make_mixer_resume.py --selftest rc 0", r.returncode == 0 and "전부 통과" in r.stdout, r.stdout[-1500:])


def main():
    ap = argparse.ArgumentParser(description="B2 resume block tests (fake Slurm + fake LIGGGHTS)")
    ap.add_argument("--python", default=sys.executable, help="interpreter that runs the tool (python3 in the fake conda env)")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--log", default="")
    ap.add_argument("--only", default="SUDERM")
    a = ap.parse_args()
    py = str(Path(a.python).resolve())
    print("도구 인터프리터 = " + subprocess.run([py, "-c", "import sys; print(sys.version.split()[0])"],
                                              stdout=subprocess.PIPE, universal_newlines=True).stdout.strip())
    if "S" in a.only:
        group_s()
    tmp = Path(tempfile.mkdtemp(prefix="mb2r_u_"))
    try:
        if "U" in a.only:
            group_u(tmp)
            group_u2(tmp)
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)
    if "D" in a.only:
        if TOOL.is_file() and BLOCK.is_file():
            group_d(py, a.keep)
        else:
            check("D 시험 운전 1 — 도구 · 블록이 있다", False, "없음")
    if "E" in a.only:
        if TOOL.is_file() and BLOCK.is_file():
            group_e(py, a.keep)
        else:
            check("E 시험 운전 2 — 도구 · 블록이 있다", False, "없음")
    if "R" in a.only:
        if TOOL.is_file() and BLOCK.is_file():
            group_r(py, a.keep)
        else:
            check("R 시험 운전 3 — 도구 · 블록이 있다", False, "없음")
    if "M" in a.only:
        group_m()
    if a.log:
        Path(a.log).write_text("\n".join(TRANSCRIPT) + "\n", encoding="utf-8")
    n_ok = sum(1 for _, ok in RESULTS if ok)
    print("\n%s  %d/%d" % ("✓ 전부 통과" if n_ok == len(RESULTS) else "✗ 실패 %d" % (len(RESULTS) - n_ok), n_ok, len(RESULTS)))
    return 0 if n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
