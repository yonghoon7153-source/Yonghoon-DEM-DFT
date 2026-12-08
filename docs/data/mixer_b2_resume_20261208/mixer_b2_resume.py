# mixer_b2_resume.py — 믹서 B2 시간초과 세 팔 (B2S3U · B2S4U · B2S4C) 을 각자의 체크포인트에서 끝까지 잇는다 (ibb · qos cpu-60)
#   bash ~/mixer_b2_resume_20261208/mb2r.sh find       런 폴더 셋을 찾아 덱 · 회수 영수증 · restart · 로그 · 덤프 · Slurm 대조 (읽기만)
#   bash ~/mixer_b2_resume_20261208/mb2r.sh prepare    make_mixer_resume.py → in.resume · 영수증 · 체크포인트 뒤 덤프 보존 (띄우지 않음)
#   bash ~/mixer_b2_resume_20261208/mb2r.sh smoke      시험 잡 셋 (5000 스텝 · NP 20) 제출 → 다시 부르면 판정 · 실패한 팔만 --retry <팔>
#   bash ~/mixer_b2_resume_20261208/mb2r.sh start      세 팔 시험이 모두 통과한 뒤에만 — 재개 잡 셋 (20 코어씩 = 60) + 팔마다 감시자
#   watch -n 30 bash ~/mixer_b2_resume_20261208/mb2r.sh watch   ·   status   ·   collect (회수 묶음 · 겹침 대조)
"""Finish the three timed-out mixer B2 arms (B2S3U job 384761, B2S4U 393709, B2S4C 393710) from their own
checkpoints on ibb (qos cpu-60, NP 20 each) with scripts/make_mixer_resume.py (shipped next to this file).

Order (each step refuses to run if the step before it is not done):
  find     locate the run folders under $HOME (no hard-coded paths) and check them against the committed release
           and receipts; print the checkpoint the resume would use.  Read only (writes a path cache next to the tool).
           Progress L = max(last thermo step of log.liggghts, last complete dump) — a TIMEOUT kill loses the log's
           buffered tail (12-08: all three logs end at 6,830,000) — then the make_mixer_resume.py rule; cross-checks
           that stop on any disagreement: alternation (parity) rule, restart headers (LIGGGHTS 3.x), restart times
           between the dumps around the step each file holds, a/b size, atom count (log line / dumps / header).
  prepare  copy log.liggghts to log.lmp (the name make_mixer_resume.py reads) and run make_mixer_resume.py on the run
           folder: in.resume, resume_receipt.json, a copy of the checkpoint, dumps after the checkpoint moved (kept)
           to post_pre_resume_<ckpt>/.  Never launches.
  smoke    one short job per arm in a COPY of the run folder (make_mixer_resume.py --smoke-steps 5000, the same
           lmp_mpi and mpirun as the original job, NP 20).  Call again to judge it: G1 RESUME_STEP = checkpoint,
           G2 atom count = original count at the checkpoint, G3 first thermo line finite, plus job completed, target
           step reached and no ERROR line.  No automatic retry; --retry ARM re-runs one failed arm.
  start    only when the latest smoke of all three arms passed: one resume job per arm (20 cores, 60 in all),
           --time = frames left x observed minutes per frame x 2 + 60 min, rounded up to the hour, at most 2 days.
           A detached monitor per arm collects as soon as its job ends (live W9), like the original controller.
  watch    one screen for this job set (watch -n 30)
  status   phase of each arm from its own records
  collect  build the return archives the original B2 controller builds (b2_report.tar.gz, b2_full_result.tar.gz,
           SHA256SUMS, collection json) with the bundle's own lib/ and fr_pair.py functions, plus a 'resume' block
           and the overlap check (preserved pre-resume dumps vs re-written frames: cmp, max position, velocity and
           force differences).  A difference is reported, not treated as a failure.  If the original packaging code
           is missing or differs from the reference, it stops and says exactly what is missing.

Labels: DEVELOPMENT_DATA_ONLY (as the original runs) + resume.label RESUMED_FROM_CHECKPOINT.  The tool never cancels a
job and never opens b2_report.tar.gz or computes a mixing value.
"""
import argparse
import hashlib
import importlib.util
import inspect
import json
import math
import os
from pathlib import Path
import re
import runpy
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

TOOL = "mixer_b2_resume/2 (2026-12-08)"
STATE = "resume_20261208"
ORDER = ("B2S3U", "B2S4U", "B2S4C")
NP = 20
CAP = 60
QOS = "cpu-60"
PARTITION = "cpu"
SMOKE_STEPS = 5000
SMOKE_TIME = "0-00:30:00"
MARGIN_MIN = 60
WALL_CAP_MIN = 2 * 24 * 60
MPF_LO, MPF_HI = 5.0, 60.0
SIZE_TOL = 0.2
MAXDEPTH = 6
POLL = float(os.environ.get("MB2R_POLL") or 45)
SQUEUE_FAIL_LIMIT = 30
MONITOR_LIMIT_S = 7 * 86400
TERMINAL = {"COMPLETED", "FAILED", "CANCELLED", "TIMEOUT", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED", "BOOT_FAIL",
            "DEADLINE", "REVOKED", "SPECIAL_EXIT"}
PRUNE = {"arms", "post", "restart", "logs", "lib", "assets", "control", "evidence", "conda-meta", "node_modules",
         "__pycache__", "LIGGGHTS-PUBLIC", "miniconda3", "anaconda3", "miniforge3", "mambaforge"}
HERE = Path(__file__).resolve().parent
MMR_PATH = HERE / "make_mixer_resume.py"
CACHE = HERE / "located.json"

#: Values taken from the committed B2 records (12-06 agy supplement: B2S3U sanitized release / collection and the
#: status table; B2S4 bundle release; 12-08 B2S4 return receipts).  scripts/test_mixer_b2_resume.py S5 checks them.
EMBEDDED = {
    "label": "embedded-20261208",
    "bundle_pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
    "make_mixer_resume_sha256": "0505c5035f080b438bfc912a7853a23735304cdb9d36368125f3a6bcd67022bf",
    "lib": {
        "lib/mixer_b1_pair_ibb.py": "02b61efb9fdd6c6296cd6669e3885e665befad3e9bad47b8a54e0aa42eb72458",
        "lib/mixer_rotation_n0_ibb.py": "db75434568338845bcdfd357d9608d0788ded31b4c90fae36cf68f5668b4cfff",
        "lib/mixer_e0_pilot_ibb.py": "dc31f871701cab595905d99fad1cd9377f02e24989b48c1175732e92ec82107e",
        "lib/job_start.py.txt": "5e140635336be247ee3a776be58b2b3eb8679562c02bfc9cb593e27c24276b91",
    },
    "dump_every": 32976,
    "expected_frames": 234,
    "np": 20,
    "arms": {
        "B2S3U": {"wave": 2, "seed": 86028121, "ratio": 0.1, "fr": 0.0827,
                  "deck": "9e559b1067bcf5a926237416fed22967dfc7c8b641cb69559bdd6a57c77c6d30",
                  "meta": "ea42b62e1f6c64c1df5148e70db61f3656ac3832c2f272f81dbafec3d64227dd",
                  "fr_pair": "58a96f0f58c0d27613caf0e0d2e384c1aa547de896366c0fa0fa3869dcbb6625",
                  "job": "384761", "state": "TIMEOUT", "frames": 214, "return_dir": "collection_57dsc2ir",
                  "report": "b45dc48a514816abd6370e74bc77da45172d0c1b6e6541ca04db18d1377a7eb0",
                  "full": "09fe5ea513621d80aa5b88ba3b1f4d9ba4d11b4cbd989d1392527d182c86f0bf"},
        "B2S4U": {"wave": 3, "seed": 104395301, "ratio": 0.1, "fr": 0.0827,
                  "deck": "286d58e7618e9fb1d23313eda63c7d105ec8224a8ce734f03d82f1b4d2d63014",
                  "meta": "5473c03bfbfe6ec286d2244105ee23a76f3231e6edd85edad7a8b76a62f68b53",
                  "fr_pair": "f74713a302702ed9b7f28a3e881a191dc54f8f8baf8cc9d3f5427fd91db9ed6b",
                  "job": "393709", "state": "TIMEOUT", "frames": 222, "return_dir": "collection_p_rbtdpq",
                  "report": "955d162101cf70ee238f8454236331d1136ad45080c811aa700619a2c1b1486a",
                  "full": "bdd74d2d19421fa53722c6452e137f8e7ff2f9c67526b0678334f77091d87e19"},
        "B2S4C": {"wave": 3, "seed": 104395301, "ratio": 1.0, "fr": 0.0827,
                  "deck": "13c4764614f10a8c405e3ff2ce57b39b381937ea02d2707f55890e083f856a3a",
                  "meta": "7bdd5ceafc91f268d0e814de6683124bc62d889f0ba775a4187fdb9bc08e9a02",
                  "fr_pair": "f74713a302702ed9b7f28a3e881a191dc54f8f8baf8cc9d3f5427fd91db9ed6b",
                  "job": "393710", "state": "TIMEOUT", "frames": 210, "return_dir": "collection_h_ut6s8u",
                  "report": "b2496f970709f72983f8604c95a786b127819e0a111e26d400ea939374934110",
                  "full": "94b439d83fa2c9eb313a1d61509d1b4492c476baa8def7d8b58f3aa9453582f9"},
    },
}

#: The original controller's packaging, as the 11-24 ladder controller writes it (docs/reviews/mixer_ladder_pair_20261124/
#: ladder.py collect).  The multiseed fr_pair.py is not in the repo; collect requires these lines in it (whitespace
#: ignored) before it reuses its archive / classify functions — otherwise it stops instead of inventing a format.
REF_LINES = (
    'full=out/"b2_full_result.tar.gz"',
    'report=out/"b2_report.tar.gz"',
    'archive(ctx,full,sorted(p for p in run.rglob("*") if p.is_file()))',
    'evidence=[ROOT/"release.json",ROOT/"authorization.json",ROOT/"pair_intent.json",ctx/"control/approval.json",',
    'ctx/"runner.sbatch",run/"submission.claim.json"]',
    'evidence.extend(p for p in sorted((ctx/"control").glob("*.json")) if p not in evidence)',
    'evidence.extend(p for p in sorted((ctx/"evidence").rglob("*")) if p.is_file())',
    'evidence.extend(p for p in (ctx/"submission.json",ctx/"submit_response.json",run/"job_start.json",run/"job_end.json") if p.exists())',
    'archive(ROOT,report,evidence)',
    'hashes={p.name:base["sha"](p) for p in (report,full)}',
)
RECORD_KEYS = ("case", "role", "ratio", "fr", "seed", "release_pin", "job_id", "job_end_id", "label", "scheduler",
               "runner_rc", "frame_count", "exact_frame_names", "post_runtime_matches", "w9", "post_runtime_error",
               "post_start_unix", "post_finished_unix", "job_end_unix", "disposition", "return_ready")


class Stop(Exception):
    """A refusal with problem codes."""

    def __init__(self, msg, codes=("stop",)):
        Exception.__init__(self, msg)
        self.codes = tuple(codes)


def need(ok, msg, code="stop"):
    if not ok:
        raise Stop(msg, (code,))


def load_profile():
    p = os.environ.get("MB2R_PROFILE") or ""
    if p:
        raw = Path(p).read_bytes()
        prof = json.loads(raw.decode("utf-8"))
        prof["_label"] = "TEST:" + hashlib.sha256(raw).hexdigest()[:12]
        return prof
    prof = json.loads(json.dumps(EMBEDDED))
    prof["_label"] = "embedded"
    return prof


PROFILE = load_profile()
HOME = (os.environ.get("HOME") or "").rstrip("/")
HOMES = sorted({h for h in (HOME, os.path.realpath(HOME).rstrip("/") if HOME else "") if h}, key=len, reverse=True)
DISK_SLACK = 2 * 1024 ** 3


# ───────────────────────── small helpers ─────────────────────────
def show(p):
    """Path for the screen: the home part (also its resolved form) becomes ~, so pasted output carries no home path."""
    s = str(p)
    for h in HOMES:
        if s == h or s.startswith(h + "/"):
            return "~" + s[len(h):]
    return s


def tree_bytes(path):
    return sum(p.stat().st_size for p in Path(path).rglob("*") if p.is_file() and not p.is_symlink())


def disk_check(arm, why):
    """A resumed run rewrites ~10 % of the frames and its full archive is about the size of the run folder."""
    size = tree_bytes(arm.run)
    v = os.statvfs(str(arm.ctx))
    free = v.f_bavail * v.f_frsize
    want = int(1.2 * size) + DISK_SLACK
    need(free >= want, "%s: 빈 공간 %.1f GB < 필요 %.1f GB (%s · 런 폴더 %.1f GB)" % (arm.name, free / 1e9, want / 1e9, why, size / 1e9), "disk")
    return dict(free_bytes=free, run_bytes=size, required_bytes=want)


def say(msg=""):
    print(msg, flush=True)


def sha_file(p):
    h = hashlib.sha256()
    with open(str(p), "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_json(p):
    return json.loads(Path(p).read_bytes().decode("utf-8"))


def put_x(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("x", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())


def put_replace(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(str(tmp), str(p))


def run(argv, timeout=120):
    return subprocess.run([str(a) for a in argv], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True, timeout=timeout)


def stamp(t=None):
    return time.strftime("%m-%d %H:%M:%S", time.localtime(time.time() if t is None else t))


def tail(text, n=6):
    return " | ".join([ln for ln in (text or "").strip().splitlines() if ln.strip()][-n:])


def walltime(frames_left, mpf):
    """--time for a resume job: frames x minutes per frame x 2 + 60 min, rounded up to the hour, at most 2 days."""
    minutes = frames_left * mpf * 2.0 + MARGIN_MIN
    total = int(math.ceil(minutes / 60.0)) * 60
    need(total <= WALL_CAP_MIN, "계산한 --time %.0f 분이 상한 %d 분 (2 일) 을 넘는다 — 장당 시간이 이상하다" % (minutes, WALL_CAP_MIN), "walltime")
    d, rem = divmod(total, 1440)
    h, m = divmod(rem, 60)
    return "%d-%02d:%02d:00" % (d, h, m), minutes


def parity_file(step, every, fa, fb):
    """Which of the two alternating checkpoint files holds `step` in an uninterrupted run: the first write is fa."""
    return fa if (step // every) % 2 == 1 else fb


def wall_seconds(token):
    token = (token or "").strip()
    days, clock = (token.split("-", 1) if "-" in token else ("0", token))
    parts = clock.split(":")
    if not (days.isdigit() and len(parts) == 3 and all(x.isdigit() for x in parts)):
        return None
    return int(days) * 86400 + int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])


# ───────────────────────── scheduler ─────────────────────────
def squeue_rows():
    user = os.environ.get("USER") or ""
    need(user, "USER 환경변수가 없다", "env")
    last = ""
    for i in range(3):
        try:
            r = run(["squeue", "-h", "-u", user, "-o", "%i|%j|%T|%C|%q|%P|%M|%L"], 60)
        except (OSError, subprocess.SubprocessError) as e:
            last = str(e)
        else:
            if r.returncode == 0:
                rows = []
                for line in r.stdout.splitlines():
                    if not line.strip():
                        continue
                    c = [x.strip() for x in line.split("|")]
                    need(len(c) == 8 and c[3].isdigit(), "squeue 줄을 못 읽었다: " + line, "squeue")
                    rows.append(dict(id=c[0], name=c[1], state=c[2], cpus=int(c[3]), qos=c[4], partition=c[5],
                                     elapsed=c[6], left=c[7]))
                return rows
            last = (r.stderr or r.stdout).strip()
        if i < 2:
            time.sleep(3)
    raise Stop("squeue 가 세 번 실패했다 — 큐가 비었다고 보지 않는다 (" + last + ")", ("squeue",))


def sacct_text(jid):
    for i in range(3):
        try:
            r = run(["sacct", "-n", "-P", "-j", jid, "--format=JobIDRaw,State,ExitCode,Elapsed,Start,End"], 60)
        except (OSError, subprocess.SubprocessError):
            r = None
        if r is not None and r.returncode == 0:
            return r.stdout
        if i < 2:
            time.sleep(3)
    raise Stop("sacct 가 세 번 실패했다 (잡 " + jid + ")", ("sacct",))


def terminal_row(text, jid):
    """Same parsing as the bundle's base['terminal']: exactly one row for the job id, state in TERMINAL."""
    rows = [ln.split("|") for ln in text.splitlines() if ln.split("|")[0] == jid]
    if not len(rows) == 1 or len(rows[0]) < 3:
        return None
    r = rows[0]
    state = r[1].split()[0].rstrip("+") if r[1].strip() else ""
    return dict(job_id=jid, state=state, exit_code=r[2], raw=r) if state in TERMINAL else None


def state_row(text, jid):
    rows = [ln.split("|") for ln in text.splitlines() if ln.split("|")[0] == jid]
    if not len(rows) == 1 or len(rows[0]) < 3:
        return None
    r = rows[0]
    return dict(job_id=jid, state=r[1].split()[0].rstrip("+") if r[1].strip() else "", exit_code=r[2], raw=r)


def capacity(rows, n_new, names):
    clash = sorted(r["name"] + " (" + r["id"] + ")" for r in rows if r["name"] in names)
    need(not clash, "같은 이름 잡이 큐에 있다: " + ", ".join(clash) + " — 끝난 뒤 다시", "same_name")
    used = sum(r["cpus"] for r in rows if r["qos"] in (QOS, "") and r["state"] not in TERMINAL)
    need(used + NP * n_new <= CAP, "cpu-60 에 이미 %d 코어 — %d 를 더하면 %d > %d · 비면 다시" % (used, NP * n_new, used + NP * n_new, CAP), "capacity")
    return used


def sbatch(argv, err_path):
    r = run(argv, 90)
    Path(err_path).write_text("argv: " + " ".join(shlex.quote(a) for a in argv) + "\nrc: " + str(r.returncode) +
                              "\nstdout: " + r.stdout + "\nstderr: " + r.stderr, encoding="utf-8")
    m = re.fullmatch(r"([0-9]+)(;[\w.-]+)?", r.stdout.strip())
    need(r.returncode == 0 and m is not None, "sbatch 응답이 불확실하다 (rc " + str(r.returncode) + ": " + tail(r.stderr, 3) +
         ") — 자동 재시도 안 함 · status 로 확인", "sbatch")
    return m.group(1)


# ───────────────────────── bundle code ─────────────────────────
_LIB = {}


def load_mmr():
    need(MMR_PATH.is_file(), "make_mixer_resume.py 가 도구 옆에 없다: " + show(MMR_PATH), "mmr")
    got = sha_file(MMR_PATH)
    need(got == PROFILE["make_mixer_resume_sha256"], "make_mixer_resume.py sha256 이 다르다 (" + got[:12] +
         "…) — 블록을 다시 붙여넣을 것", "mmr")
    spec = importlib.util.spec_from_file_location("mb2r_make_mixer_resume", str(MMR_PATH))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_lib(root):
    key = str(root)
    if key not in _LIB:
        for rel, want in PROFILE["lib"].items():
            p = root / rel
            need(p.is_file() and not p.is_symlink(), "묶음 lib 파일이 없다: " + show(p), "lib_sha")
            got = sha_file(p)
            need(got == want, rel + " sha256 이 릴리스와 다르다 (" + got[:12] + "…)", "lib_sha")
        _LIB[key] = runpy.run_path(str(root / "lib/mixer_b1_pair_ibb.py"))
    return _LIB[key]


def load_fr(arm):
    p = arm.root / "fr_pair.py"
    need(p.is_file() and not p.is_symlink(), arm.name + ": fr_pair.py 가 없다 — 원 회수 코드 없이 같은 묶음을 만들 수 없다", "fr_pair_missing")
    got = sha_file(p)
    need(got == arm.prof["fr_pair"], arm.name + ": fr_pair.py sha256 이 릴리스와 다르다 (" + got[:12] + "…)", "fr_pair_sha")
    text = re.sub(r"\s+", "", p.read_text(encoding="utf-8"))
    missing = [ln for ln in REF_LINES if re.sub(r"\s+", "", ln) not in text]
    need(not missing, arm.name + ": fr_pair.py 의 회수 묶음 구성이 기준 (11-24 ladder.py collect) 과 다르다 — 같은 꼴을 재현할 수 없어 "
         "멈춘다.  fr_pair.py 에 없는 줄: " + "  |  ".join(missing), "fr_pair_format")
    try:
        ns = runpy.run_path(str(p), run_name="mb2r_fr_pair")
    except Exception as e:
        raise Stop(arm.name + ": fr_pair.py 를 불러오지 못했다: " + repr(e), ("fr_pair_api",))
    gaps = []
    for name, params in (("archive", ["root", "path", "inputs"]), ("classify", ["state", "normal", "frames_ok", "w9"])):
        fn = ns.get(name)
        if not callable(fn):
            gaps.append(name + " 없음")
            continue
        got = list(inspect.signature(fn).parameters)
        if not got == params:
            gaps.append(name + " 인자 (" + ", ".join(got) + ")")
    need(not gaps, arm.name + ": fr_pair.py 에 원 회수 함수가 없거나 다르다: " + " · ".join(gaps) + " — 원 묶음 꼴을 재현할 수 없어 멈춘다",
         "fr_pair_api")
    return ns


# ───────────────────────── locating ─────────────────────────
class Arm:
    def __init__(self, name, run):
        self.name = name
        self.run = Path(run).resolve()
        self.ctx = self.run.parent
        self.root = self.ctx.parent.parent
        self.rs = self.ctx / STATE
        self.case = "MIXER_B2_" + name
        self.prof = PROFILE["arms"][name]


def identity_gaps(name, run):
    root = run.parent.parent.parent
    why = []
    try:
        rel = read_json(root / "release.json")
    except (OSError, ValueError):
        return ["release.json 못 읽음"]
    if not rel.get("pin") == PROFILE["bundle_pin"]:
        why.append("릴리스 pin 다름")
    if name not in (rel.get("arms") or {}):
        why.append("릴리스 팔 목록에 없음")
    try:
        sub = read_json(run.parent / "submission.json")
    except (OSError, ValueError):
        sub = {}
    if not str(sub.get("job_id")) == PROFILE["arms"][name]["job"]:
        why.append("원 잡 번호 다름")
    return why


def walk(top):
    top = Path(top).resolve()
    base = len(top.parts)
    found = {a: [] for a in ORDER}
    for dirpath, dirnames, filenames in os.walk(str(top)):
        d = Path(dirpath)
        depth = len(d.parts) - base
        if "arms" in dirnames and "release.json" in filenames:
            for a in ORDER:
                r = d / "arms" / a / ("MIXER_B2_" + a)
                if r.is_dir() and not any(x.is_symlink() for x in (d / "arms", d / "arms" / a, r)):
                    found[a].append(r.resolve())
        keep = []
        if depth < MAXDEPTH:
            for n in dirnames:
                if n in PRUNE or n.startswith((".", "post", "restart", "collection_", "smoke_", "resume_")):
                    continue
                if (d / n).is_symlink():
                    continue
                keep.append(n)
        dirnames[:] = sorted(keep)
    return found


def locate(search_root, use_cache=False):
    """Returns {arm: Arm}; raises Stop(missing / ambiguous).  Prints ignored candidates."""
    if use_cache and CACHE.is_file():
        try:
            c = read_json(CACHE)
            arms = {a: Arm(a, c[a]) for a in ORDER}
            if all(x.run.is_dir() and not identity_gaps(a, x.run) for a, x in arms.items()):
                return arms
        except (OSError, ValueError, KeyError):
            pass
    found = walk(search_root)
    arms, problems = {}, []
    for a in ORDER:
        good, bad = [], []
        for r in found[a]:
            gaps = identity_gaps(a, r)
            (bad if gaps else good).append((r, gaps))
        for r, gaps in bad:
            say("  무시: %s (%s)" % (show(r), " · ".join(gaps)))
        if not good:
            problems.append(("missing", "%s: 런 폴더를 못 찾았다 (%s 아래 깊이 %d · arms/%s/MIXER_B2_%s · 릴리스 pin · 원 잡 %s)"
                             % (a, show(search_root), MAXDEPTH, a, a, PROFILE["arms"][a]["job"])))
        elif len(good) > 1:
            problems.append(("ambiguous", "%s: 같은 설치가 둘 이상이다 — %s" % (a, " · ".join(show(r) for r, _ in good))))
        else:
            arms[a] = Arm(a, good[0][0])
    if problems:
        raise Stop("\n".join("⛔ [%s] %s" % p for p in problems), tuple(p[0] for p in problems))
    try:
        put_replace(CACHE, {a: str(arms[a].run) for a in ORDER})
    except OSError:
        pass
    return arms


# ───────────────────────── phase / records ─────────────────────────
def smoke_state(arm):
    p = arm.rs / "smoke.json"
    return read_json(p) if p.is_file() else {"attempts": []}


def smoke_result(arm, n):
    p = arm.rs / ("smoke_%d_result.json" % n)
    return read_json(p) if p.is_file() else None


def phase(arm):
    if (arm.rs / "return.json").is_file():
        return "COLLECTED"
    if (arm.rs / "start.json").is_file():
        return "STARTED"
    rec = (arm.run / "resume_receipt.json").is_file()
    prep = (arm.rs / "prepare.json").is_file()
    if rec and not prep:
        return "RECEIPT_WITHOUT_RECORD"
    if not rec:
        return "FRESH"
    att = smoke_state(arm)["attempts"]
    if not att:
        return "PREPARED"
    res = smoke_result(arm, att[-1]["n"])
    if res is None:
        return "SMOKE_SUBMITTED"
    return "SMOKE_PASS" if res["result"] == "PASS" else "SMOKE_FAIL"


# ───────────────────────── inspection ─────────────────────────
def frame_name(k, de):
    return "mix_%d.liggghts" % (k * de)


def original_dumps(arm, de, nfr, ckpt):
    """k -> Path of the ORIGINAL run's frame k (1..nfr).  Before prepare: post/.  After prepare: post/ up to the checkpoint
    and post_pre_resume_<ckpt>/ after it (prepare moved them there; the resume job re-writes those names in post/)."""
    out = {}
    moved = arm.run / ("post_pre_resume_%d" % ckpt) if ckpt is not None else None
    for k in range(1, nfr + 1):
        q = (moved if (ckpt is not None and k * de > ckpt) else arm.run / "post") / frame_name(k, de)
        if q.is_file():
            out[k] = q
    return out


def progress_record(F):
    """What prepare.json keeps of the progress decision (later phases recompute it and compare)."""
    return dict(log_step=F.get("log_step"), dump_step=F.get("dump_step"), dump_file=F.get("dump_file"),
                dump_incomplete=F.get("dump_incomplete") or [], step=F.get("progress"), source=F.get("progress_src"))


def inspect_arm(arm, mmr, rows, args):
    """All checks for one arm → (facts, problems).  Read only."""
    P = []
    F = {"arm": arm.name, "phase": phase(arm)}
    prof = arm.prof

    def chk(ok, code, msg):
        if not ok:
            P.append((code, "%s: %s" % (arm.name, msg)))
        return ok

    ph = F["phase"]
    chk(not ph == "RECEIPT_WITHOUT_RECORD", "receipt", "resume_receipt.json 은 있는데 이 도구의 prepare 기록이 없다 — 손으로 돌린 재개? 멈춘다")
    try:
        rel = read_json(arm.root / "release.json")
    except (OSError, ValueError) as e:
        P.append(("release_file", "%s: release.json 을 못 읽었다 (%s)" % (arm.name, e)))
        return F, P
    F["release"] = {k: rel.get(k) for k in ("pin", "wave", "seed", "fr", "NP", "dump_every", "expected_frames")}
    chk(rel.get("pin") == PROFILE["bundle_pin"], "release_pin", "릴리스 pin 이 기록과 다르다")
    chk((rel.get("arms") or {}).get(arm.name) == prof["ratio"], "release_value", "릴리스의 비 (ratio) 가 기록과 다르다")
    for key, want in (("seed", prof["seed"]), ("wave", prof["wave"]), ("fr", prof["fr"]), ("NP", NP),
                      ("dump_every", PROFILE["dump_every"]), ("expected_frames", PROFILE["expected_frames"])):
        chk(rel.get(key) == want, "release_value", "릴리스 %s = %r (기록 %r)" % (key, rel.get(key), want))
    files = rel.get("files") or {}
    drift = []
    for name, h in sorted(files.items()):
        p = arm.root / name
        if not (p.is_file() and not p.is_symlink() and sha_file(p) == h):
            drift.append(name)
    chk(not drift, "release_file", "릴리스 파일이 바뀌었거나 없다: " + ", ".join(drift[:6]))
    chk(files.get("assets/%s/in.mixer" % arm.name) == prof["deck"], "deck_sha", "릴리스의 덱 sha256 이 기록과 다르다")
    chk(files.get("fr_pair.py") == prof["fr_pair"], "fr_pair_sha", "릴리스의 fr_pair.py sha256 이 기록과 다르다")
    for rel_name, want in PROFILE["lib"].items():
        chk(files.get(rel_name) == want, "lib_sha", "릴리스의 %s sha256 이 기록과 다르다" % rel_name)
    deck_p = arm.run / "in.mixer"
    deck_ok = chk(deck_p.is_file() and sha_file(deck_p) == prof["deck"], "deck_sha",
                  "런 폴더의 in.mixer sha256 이 릴리스 기록 (%s…) 과 다르다" % prof["deck"][:12])
    F["deck_sha"] = sha_file(deck_p) if deck_p.is_file() else None
    meta_p = arm.run / "deck_meta.json"
    chk(meta_p.is_file() and sha_file(meta_p) == prof["meta"], "meta_sha", "deck_meta.json sha256 이 기록과 다르다")
    for stl in ("Drum.stl", "Front.stl", "Back.stl"):
        want = files.get("assets/%s/%s" % (arm.name, stl))
        chk((arm.run / stl).is_file() and sha_file(arm.run / stl) == want, "stl_sha", stl + " 이 릴리스와 다르다")
    # original submission + timed-out return
    try:
        sub = read_json(arm.ctx / "submission.json")
    except (OSError, ValueError):
        sub = {}
    chk(sub.get("case") == arm.case and str(sub.get("job_id")) == prof["job"], "sub_mismatch", "submission.json 이 원 잡 %s 과 다르다" % prof["job"])
    try:
        ret = read_json(arm.ctx / "return.json")
    except (OSError, ValueError):
        ret = {}
    want_h = {"b2_report.tar.gz": prof["report"], "b2_full_result.tar.gz": prof["full"]}
    ok_ret = (ret.get("role") == arm.name and ret.get("case") == arm.case and str(ret.get("job_id")) == prof["job"]
              and (ret.get("scheduler") or {}).get("state") == prof["state"] and ret.get("disposition") == "TECH_MISSING_TIMEOUT"
              and ret.get("frame_count") == prof["frames"] and ret.get("directory") == prof["return_dir"]
              and ret.get("return_ready") is False)
    chk(ok_ret, "return_mismatch", "return.json 이 기록 (원 잡 %s · TIMEOUT · %d 장 · %s) 과 다르다" % (prof["job"], prof["frames"], prof["return_dir"]))
    chk(ret.get("archive_hashes") == want_h, "return_hash", "회수 영수증의 묶음 해시가 기록과 다르다")
    sums = arm.ctx / prof["return_dir"] / "SHA256SUMS"
    try:
        lines = set(sums.read_text(encoding="ascii").splitlines())
    except (OSError, UnicodeDecodeError):
        lines = set()
    chk(lines == {h + "  " + n for n, h in want_h.items()}, "sums_mismatch", "원 회수 폴더의 SHA256SUMS 가 기록과 다르다")
    if args.hash_archives:
        for n, h in want_h.items():
            p = arm.ctx / prof["return_dir"] / n
            chk(p.is_file() and sha_file(p) == h, "return_hash", n + " 바이트가 해시와 다르다 (내용은 열지 않았다)")
    try:
        tmpl = read_json(arm.ctx / "evidence" / (prof["return_dir"] + ".json"))
    except (OSError, ValueError):
        tmpl = None
    chk(tmpl == {k: v for k, v in ret.items() if k not in ("directory", "archive_hashes")}, "template_mismatch",
        "evidence/%s.json 이 return.json 과 다르다" % prof["return_dir"])
    F["template_keys"] = list(tmpl) if isinstance(tmpl, dict) else []
    unknown = [k for k in F["template_keys"] if k not in RECORD_KEYS]
    chk(not unknown, "template_mismatch", "원 기록에 이 도구가 채울 줄 모르는 열쇠가 있다: " + ", ".join(unknown))
    # original job start / approval / runtime identity
    try:
        js = read_json(arm.run / "job_start.json")
        ap = read_json(arm.ctx / "control/approval.json")
    except (OSError, ValueError):
        js, ap = {}, {}
    argv = js.get("argv") or []
    shape = (len(argv) == 9 and argv[1:6] == ["--oversubscribe", "--bind-to", "none", "-np", str(NP)]
             and argv[7:] == ["-in", "in.mixer"])
    chk(shape and str(js.get("job_id")) == prof["job"], "job_start", "job_start.json 이 원 잡 · 원 명령 꼴과 다르다")
    chk(js.get("approval_sha256") == (sha_file(arm.ctx / "control/approval.json") if (arm.ctx / "control/approval.json").is_file() else None),
        "approval", "job_start.json 의 승인 sha256 이 control/approval.json 과 다르다")
    binary = Path(argv[6]) if shape else None
    mpi = Path(argv[0]) if shape else None
    if shape:
        chk((ap.get("binary") or {}).get("path") == argv[6] and (ap.get("mpi_launcher") or {}).get("path") == argv[0],
            "approval", "승인 기록의 lmp_mpi · mpirun 경로가 원 명령과 다르다")
        chk(binary.is_file() and sha_file(binary) == (ap.get("binary") or {}).get("sha256"), "binary_sha",
            "lmp_mpi 가 원 잡 승인 기록 (sha256) 과 다르다 — 같은 바이너리로만 잇는다")
        chk(mpi.is_file() and sha_file(mpi) == (ap.get("mpi_launcher") or {}).get("sha256"), "mpi_sha",
            "mpirun 이 원 잡 승인 기록 (sha256) 과 다르다")
    F["binary"] = str(binary) if binary else None
    F["mpi"] = str(mpi) if mpi else None
    F["bin_sha"] = (ap.get("binary") or {}).get("sha256")
    F["mpi_sha"] = (ap.get("mpi_launcher") or {}).get("sha256")
    prefix = os.environ.get("CONDA_PREFIX") or ""
    which = shutil.which("mpirun")
    F.update(env_ok=bool(prefix and which and mpi and Path(which).resolve() == mpi.resolve()), conda_prefix=prefix,
             mpirun_which=which)
    chk(not (arm.run / "job_end.json").exists(), "job_end_present", "원 run 에 job_end.json 이 있다 — 시간초과 런이 아니다")
    # scheduler
    try:
        term = terminal_row(sacct_text(prof["job"]), prof["job"])
    except Stop as e:
        term = None
        P.append(("sacct", "%s: %s" % (arm.name, e)))
    F["original_sched"] = term
    chk(term is not None and term["state"] == prof["state"], "orig_state",
        "원 잡 %s 의 sacct 상태가 %s 가 아니다 (%s)" % (prof["job"], prof["state"], (term or {}).get("state", "끝나지 않음")))
    chk(not any(r["id"] == prof["job"] for r in rows), "orig_active", "원 잡 %s 가 아직 큐에 있다" % prof["job"])
    if not deck_ok:
        return F, P
    # deck plan
    deck_text = deck_p.read_text(encoding="utf-8")
    try:
        every, fa, fb, thermo = mmr.deck_params(deck_text)
        _, info0 = mmr.transform(deck_text, "X", 0)
    except SystemExit as e:
        P.append(("deck_params", "%s: make_mixer_resume 가 덱을 못 읽었다 — %s" % (arm.name, e)))
        return F, P
    m = re.search(r"^dump \S+ all custom (\d+) post/mix_\*\.liggghts", deck_text, re.M)
    de = int(m.group(1)) if m else 0
    chk(de == PROFILE["dump_every"], "dump_every", "덱의 덤프 간격 %d ≠ %d" % (de, PROFILE["dump_every"]))
    if not de == PROFILE["dump_every"]:
        return F, P
    run_total, rot = info0["run_total"], info0["rotation_start"]
    chk(run_total // de == PROFILE["expected_frames"], "frame_total", "덱 run 합 %d 이 %d 장을 내지 않는다" % (run_total, PROFILE["expected_frames"]))
    F.update(every=every, files=[fa, fb], thermo=thermo, run_total=run_total, rotation_start=rot, dump_every=de)
    nfr = prof["frames"]
    post = arm.run / "post"
    pr = None
    if not ph == "FRESH":
        try:
            pr = read_json(arm.rs / "prepare.json")
        except (OSError, ValueError):
            pr = None
    orig = original_dumps(arm, de, nfr, pr.get("checkpoint_step") if pr else None)
    # progress L = max(last thermo line in log.liggghts, last complete original dump) — CLAUDE.md resume checklist (1):
    # a TIMEOUT kill loses the log's buffered tail (12-08: all three logs end at 6,830,000) while dumps are whole files
    log = arm.run / "log.liggghts"
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    l_th = mmr.last_thermo_step(text)
    ld = mmr.last_complete_dump([str(p) for p in orig.values()]) or {}
    l_dp = ld.get("step")
    L, src = mmr.progress_step(l_th, l_dp)
    F.update(log_step=l_th, dump_step=l_dp, dump_file=Path(ld["file"]).name if ld.get("file") else None,
             dump_natoms=ld.get("natoms"), dump_incomplete=list(ld.get("incomplete") or []), progress=L, progress_src=src)
    if not chk(L is not None, "progress", "log.liggghts 에 thermo 줄이 없고 끝까지 쓰인 원 덤프도 없다"):
        return F, P
    chk(len(F["dump_incomplete"]) <= 1, "dump_incomplete", "끝까지 안 쓰인 늦은 덤프가 %d 장 (%s) — 끊긴 순간의 한 장보다 많다"
        % (len(F["dump_incomplete"]), ", ".join(F["dump_incomplete"][:4])))
    lmp_copy = arm.run / "log.lmp"
    if lmp_copy.exists():
        chk(lmp_copy.read_bytes() == log.read_bytes(), "log_copy", "log.lmp 가 log.liggghts 사본이 아니다 (make_mixer_resume 가 읽는 이름)")
    try:
        ckpt, which = mmr.choose_checkpoint(L, every, thermo, rot)
    except SystemExit as e:
        P.append(("ckpt_rule", "%s: %s" % (arm.name, e)))
        return F, P
    F.update(ckpt=ckpt, which=which)
    atoms = {}
    for ln in text.splitlines():
        mm = re.match(r"^ +(\d+) +(\d+) ", ln)
        if mm and int(mm.group(1)) == ckpt:
            atoms["log"] = int(mm.group(2))
    kb = max((k for k in orig if k * de <= ckpt), default=None)
    ka = min((k for k in orig if k * de > ckpt), default=None)
    hb = mmr.dump_header(str(orig[kb])) if kb is not None else None
    ha = mmr.dump_header(str(orig[ka])) if ka is not None else None
    F["atoms_dumps"] = [[kb, hb[1] if hb else None], [ka, ha[1] if ha else None]]
    if hb and ha and hb[1] == ha[1]:
        atoms["dumps"] = hb[1]
    pa, pb = arm.run / fa, arm.run / fb
    if ph in ("FRESH", "PREPARED", "SMOKE_SUBMITTED", "SMOKE_PASS", "SMOKE_FAIL"):
        if not chk(pa.is_file() and pb.is_file() and pa.stat().st_size > 0 and pb.stat().st_size > 0, "restart_missing",
                   "체크포인트 %s · %s 가 없거나 비었다" % (fa, fb)):
            return F, P
        sa, sb = pa.stat(), pb.stat()
        heads = mmr.restart_headers(str(arm.run), (fa, fb))
        F["restart"] = {f: {"bytes": s.st_size, "mtime": s.st_mtime, "header_step": (heads[f] or {}).get("step"),
                            "header_natoms": (heads[f] or {}).get("natoms")} for f, s in ((fa, sa), (fb, sb))}
        newest, older = (fa, fb) if sa.st_mtime >= sb.st_mtime else (fb, fa)
        chosen = newest if which == "newest" else older
        other = older if chosen == newest else newest
        par = parity_file(ckpt, every, fa, fb)
        F.update(file=chosen, newest=newest, parity=par)
        why = "파일이 손댄 것일 수 있다"
        if orig and (arm.run / newest).stat().st_mtime > orig[max(orig)].stat().st_mtime:
            why = ("최신 %s 은 마지막 덤프 뒤에 쓰였다: 그 체크포인트는 덤프 · 로그 어느 쪽 증거로도 확인되지 않는다 "
                   "(쓴 직후 죽었을 수 있다 · 하나 앞을 쓸지는 손으로 판단 — 이 도구는 자동으로 고르지 않는다)" % newest)
        chk(chosen == par, "parity", "시각으로 고른 체크포인트 %s 와 짝수/홀수 규칙 (첫 쓰기 = %s) 의 %s 가 다르다 — %s"
            % (chosen, fa, par, why))
        for msg in mmr.header_problems(heads, chosen, other, ckpt, every, which):
            P.append(("restart_header", "%s: %s" % (arm.name, msg)))
        held = {chosen: ckpt, other: ckpt - every if which == "newest" else ckpt + every}
        bracket = []
        for f, S in held.items():
            mt = (arm.run / f).stat().st_mtime
            k0 = max((k for k in orig if k * de < S), default=None)
            k1 = min((k for k in orig if k * de > S), default=None)
            t0 = orig[k0].stat().st_mtime if k0 is not None else None
            t1 = orig[k1].stat().st_mtime if k1 is not None else None
            if t0 is not None and t0 > mt:
                P.append(("restart_mtime", "%s: %s (step %s 를 담았어야) 의 시각 %s 이 그 앞 덤프 %s (%s) 보다 이르다"
                          % (arm.name, f, format(S, ","), stamp(mt), frame_name(k0, de), stamp(t0))))
            if t1 is not None and t1 < mt:
                P.append(("restart_mtime", "%s: %s (step %s 를 담았어야) 의 시각 %s 이 그 뒤 덤프 %s (%s) 보다 늦다"
                          % (arm.name, f, format(S, ","), stamp(mt), frame_name(k1, de), stamp(t1))))
            bracket.append([f, S, k0, k1, (t0 is None or t0 <= mt) and (t1 is None or mt <= t1)])
        F["restart_bracket"] = bracket
        chk(abs(sa.st_size - sb.st_size) <= SIZE_TOL * max(sa.st_size, sb.st_size), "restart_size",
            "a/b 크기가 20 %% 넘게 다르다 (%d vs %d) — 쓰다 잘린 파일일 수 있다" % (sa.st_size, sb.st_size))
        if heads.get(chosen) and heads[chosen].get("natoms") is not None:
            atoms["header"] = heads[chosen]["natoms"]
        try:
            mmr.transform(deck_text, chosen, ckpt)
        except SystemExit as e:
            P.append(("transform", "%s: 재개 덱 변환 실패 — %s" % (arm.name, e)))
    vals = sorted(set(atoms.values()))
    F["atoms_src"] = atoms
    F["original_atoms"] = vals[0] if len(vals) == 1 else None
    chk(len(vals) == 1, "atoms", "체크포인트 step %d 의 원자 수를 정할 수 없다 (%s)" % (
        ckpt, "출처끼리 다르다 " + json.dumps(atoms) if vals else "원 로그에 그 step 줄이 없고 앞뒤 덤프 원자 수가 다르거나 없다"))
    all_names = {frame_name(k, de) for k in range(1, nfr + 1)}
    after = {frame_name(k, de) for k in range(1, nfr + 1) if k * de > ckpt}
    before = all_names - after
    names = {p.name for p in post.glob("mix_*.liggghts")} if post.is_dir() else set()
    moved_dir = arm.run / ("post_pre_resume_%d" % ckpt)
    F.update(frames_post=len(names), move=len(after), move_names=sorted(after, key=lambda s: int(s[4:-9])))
    if ph == "FRESH":
        chk(names == all_names, "frames", "post/ 덤프가 회수 영수증의 %d 장과 다르다 (지금 %d · 빠짐 %s · 더 있음 %s)"
            % (nfr, len(names), sorted(all_names - names)[:3], sorted(names - all_names)[:3]))
        chk(not any(x.name.startswith("post_pre_resume_") for x in arm.run.iterdir()), "moved",
            "post_pre_resume_* 폴더가 이미 있다 — 손으로 돌린 재개?")
    else:
        try:
            rec = read_json(arm.run / "resume_receipt.json")
        except (OSError, ValueError):
            rec = {}
        if pr is not None:
            chk(rec.get("checkpoint_step") == ckpt == pr.get("checkpoint_step") and rec.get("checkpoint_file") == pr.get("checkpoint_file"),
                "receipt", "resume_receipt.json / prepare 기록 / 진행 L 계획의 체크포인트가 서로 다르다")
            chk(pr.get("progress") == progress_record(F) and rec.get("progress_step") == L and rec.get("progress_source") == src,
                "receipt", "진행 L 의 출처 (로그 %s · 덤프 %s) 가 prepare 기록과 다르다" % (l_th, l_dp))
            chk(pr.get("original_atoms") == F["original_atoms"], "receipt", "원자 수가 prepare 기록과 다르다")
            chk(sha_file(arm.run / "resume_receipt.json") == pr.get("resume_receipt_sha256"), "receipt", "resume_receipt.json 이 prepare 뒤 바뀌었다")
            chk((arm.run / "in.resume").is_file() and sha_file(arm.run / "in.resume") == pr.get("in_resume_sha256"), "receipt", "in.resume 이 prepare 뒤 바뀌었다")
            moved = set(os.listdir(str(moved_dir))) if moved_dir.is_dir() else set()
            chk(moved == after, "moved", "post_pre_resume_%d/ 의 덤프가 체크포인트 뒤 %d 장과 다르다" % (ckpt, len(after)))
            if ph in ("PREPARED", "SMOKE_SUBMITTED", "SMOKE_PASS", "SMOKE_FAIL"):
                chk(names == before, "frames", "post/ 덤프가 체크포인트까지의 %d 장과 다르다 (지금 %d)" % (len(before), len(names)))
                for f in (fa, fb):
                    st = (pr.get("restart") or {}).get(f) or {}
                    if (arm.run / f).is_file():
                        cur = (arm.run / f).stat()
                        chk(cur.st_size == st.get("bytes") and abs(cur.st_mtime - st.get("mtime", 0)) < 1e-3, "receipt",
                            f + " 가 prepare 뒤 바뀌었다")
            else:
                chk(before <= names, "frames", "post/ 에 체크포인트까지의 원 덤프가 빠졌다")
    # minutes per frame
    if pr is not None and args.min_per_frame is None:
        mpf, basis = pr.get("min_per_frame"), pr.get("min_per_frame_basis")
    else:
        mt = {k: q.stat().st_mtime for k, q in orig.items()}
        rotk = [k for k in sorted(mt) if k * de > rot][-21:]
        iv = [mt[b] - mt[a] for a, b in zip(rotk, rotk[1:]) if b == a + 1]
        if len(iv) >= 5 and min(iv) > 0:
            mpf, basis = statistics.median(iv) / 60.0, "덤프 시각 (마지막 %d 간격 중앙값)" % len(iv)
        else:
            raw = (term or {}).get("raw") or []
            sec = wall_seconds(raw[3]) if len(raw) > 3 else None
            mpf, basis = (sec / nfr / 60.0 if sec else None), "sacct 경과 ÷ 장 수"
        if args.min_per_frame is not None:
            mpf, basis = float(args.min_per_frame), "--min-per-frame (손으로)"
    F.update(mpf=mpf, mpf_basis=basis)
    if chk(mpf is not None and MPF_LO <= mpf <= MPF_HI, "mpf", "장당 시간 %s 분이 %g–%g 밖이거나 못 쟀다 (--min-per-frame 로 줄 수 있다)" % (mpf, MPF_LO, MPF_HI)):
        F["frames_from_original"] = ckpt // de
        F["frames_to_write"] = PROFILE["expected_frames"] - ckpt // de
        F["steps_to_run"] = run_total - ckpt
        try:
            F["walltime"], F["wall_minutes"] = walltime(F["frames_to_write"], mpf)
        except Stop as e:
            P.append((e.codes[0], "%s: %s" % (arm.name, e)))
    return F, P


def inspect_all(args, mmr, need_env=False, use_cache=False):
    arms = locate(args.search_root, use_cache=use_cache)
    rows = squeue_rows()
    facts, problems = {}, []
    for a in ORDER:
        F, P = inspect_arm(arms[a], mmr, rows, args)
        facts[a] = F
        problems.extend(P)
        if need_env and not F.get("env_ok"):
            problems.append(("env", "%s: conda 환경 / mpirun 이 원 잡과 다르다 (CONDA_PREFIX %s · which mpirun %s · 원 %s) — mb2r.sh 로 부를 것"
                             % (a, show(F.get("conda_prefix") or "없음"), show(F.get("mpirun_which") or "없음"), show(F.get("mpi") or "?"))))
    return arms, facts, problems, rows


def stop_with(problems):
    for code, msg in problems:
        say("⛔ [%s] %s" % (code, msg))
    raise Stop("문제 %d 건 — 아무것도 바꾸지 않았다" % len(problems), tuple(dict.fromkeys(c for c, _ in problems)))


# ───────────────────────── find ─────────────────────────
def print_arm(arm, F):
    say("── %s (wave %s · seed %s · ratio %s) ── %s" % (arm.name, arm.prof["wave"], arm.prof["seed"], arm.prof["ratio"], show(arm.run)))
    say("  단계                %s" % F.get("phase"))
    say("  덱 sha256           %s…  (릴리스 기록 %s…)" % ((F.get("deck_sha") or "?")[:16], arm.prof["deck"][:16]))
    s = F.get("original_sched") or {}
    raw = s.get("raw") or []
    say("  원 잡               %s  %s %s  %s" % (arm.prof["job"], s.get("state", "?"), s.get("exit_code", ""), raw[3] if len(raw) > 3 else ""))
    say("  원 회수 영수증      %s · TECH_MISSING_TIMEOUT · %d 장" % (arm.prof["return_dir"], arm.prof["frames"]))
    def num(v):
        return "없음" if v is None else format(v, ",")
    for f in F.get("files") or []:
        st = (F.get("restart") or {}).get(f)
        if st:
            say("  %-19s %s B · %s · 머리 step %s" % (f, format(st["bytes"], ","), stamp(st["mtime"]),
                                                      num(st.get("header_step")) if st.get("header_step") is not None else "못 읽음 (대조 안 함)"))
    if "log_step" in F:
        say("  로그 마지막 thermo  %s (log.liggghts — 잡이 죽으면 버퍼에 남은 끝 줄은 날아갈 수 있다)" % num(F["log_step"]))
        say("  마지막 온전한 덤프  %s%s" % (num(F.get("dump_step")), " (%s · 원자 %s)" % (F["dump_file"], F.get("dump_natoms")) if F.get("dump_file") else ""))
        if F.get("dump_incomplete"):
            say("  덜 쓰인 덤프 %d 장: %s (건너뜀)" % (len(F["dump_incomplete"]), ", ".join(F["dump_incomplete"])))
    if F.get("progress") is not None:
        say("  진행 L              %s ← %s (규칙 ① 의 L = 둘 중 큰 값)" % (num(F["progress"]), "덤프" if F.get("progress_src") == "dump" else "로그"))
    if F.get("ckpt") is not None:
        br = F.get("restart_bracket") or []
        say("  체크포인트          %s ← %s (%s · 짝수/홀수 규칙 %s · 덤프 시각 사이 %s)" % (
            format(F["ckpt"], ","), F.get("file", "?"), F.get("which"), F.get("parity", "?"),
            ("예" if all(x[4] for x in br) else "아님") if br else "-"))
        src = F.get("atoms_src") or {}
        names = {"log": "원 로그 그 step 줄", "dumps": "앞뒤 덤프 %s · %s" % tuple(x[1] for x in F.get("atoms_dumps") or [[0, "?"], [0, "?"]]),
                 "header": "restart 머리"}
        say("  원자 수             %s (%s)" % (F.get("original_atoms"), " · ".join(names[k] if k == "dumps" else "%s %s" % (names[k], v)
                                                                                 for k, v in src.items()) or "출처 없음"))
        mv = F.get("move_names") or []
        say("  덤프 (post/)        %d 장 · 체크포인트 뒤 %d 장 → post_pre_resume_%d/ (보존)%s" % (
            F.get("frames_post", 0), len(mv), F["ckpt"], (" · " + ", ".join(mv[:4]) + (" …" if len(mv) > 4 else "")) if mv else ""))
    if F.get("mpf") is not None:
        say("  장당 시간           %.2f 분 (%s)" % (F["mpf"], F.get("mpf_basis")))
    if F.get("frames_to_write") is not None:
        k0 = F["frames_from_original"]
        say("  다시 쓸 장          %d 장 (%d–%d) · 남은 step %s · 예상 --time %s" % (
            F["frames_to_write"], k0 + 1, PROFILE["expected_frames"], format(F["steps_to_run"], ","), F.get("walltime", "?")))
    say("  환경                CONDA_PREFIX %s · mpirun %s" % (show(F.get("conda_prefix") or "없음"), "원 잡과 같음" if F.get("env_ok") else "다름/없음"))


def cmd_find(args):
    mmr = load_mmr()
    say("[mb2r %s] 프로필 %s · 찾기 %s (깊이 %d) · 읽기만" % (stamp(), PROFILE["_label"], show(args.search_root), MAXDEPTH))
    arms, facts, problems, rows = inspect_all(args, mmr)
    for a in ORDER:
        print_arm(arms[a], facts[a])
    if problems:
        stop_with(problems)
    for a in ORDER:
        F = facts[a]
        say("FIND_OK arm=%s ckpt=%d file=%s which=%s log=%s dump=%s L=%d src=%s atoms=%s frames=%d move=%d rewrite=%d steps=%d "
            "mpf=%.2f time=%s phase=%s" % (
                a, F["ckpt"], F.get("file", "-"), F["which"], F.get("log_step"), F.get("dump_step"), F["progress"], F["progress_src"],
                F["original_atoms"], arm_frames(F), F["move"], F["frames_to_write"], F["steps_to_run"], F["mpf"], F["walltime"],
                F["phase"]))
    say("FIND_DONE ok=3")
    say("아무것도 바꾸지 않았다.  다음 = bash ~/mixer_b2_resume_20261208/mb2r.sh prepare")
    return 0


def arm_frames(F):
    return F.get("frames_post", 0)


# ───────────────────────── prepare ─────────────────────────
def cmd_prepare(args):
    mmr = load_mmr()
    say("[mb2r %s] prepare — make_mixer_resume.py 로 재개 덱 · 영수증 (띄우지 않는다)" % stamp())
    arms, facts, problems, rows = inspect_all(args, mmr)
    if problems:
        stop_with(problems)
    for a in ORDER:
        arm, F = arms[a], facts[a]
        if not F["phase"] == "FRESH":
            say("PREPARE_SKIP arm=%s phase=%s (이미 준비됨 — 그대로)" % (a, F["phase"]))
            continue
        src, dst = arm.run / "log.liggghts", arm.run / "log.lmp"
        if not dst.exists():
            shutil.copy2(str(src), str(dst))
        r = run([sys.executable, "-I", "-B", str(MMR_PATH), str(arm.run)], 900)
        need(r.returncode == 0, "%s: make_mixer_resume.py 실패 (rc %d) — %s" % (a, r.returncode, tail(r.stdout + r.stderr)), "mmr_failed")
        rec = read_json(arm.run / "resume_receipt.json")
        backup = arm.run / (rec.get("checkpoint_backup") or "-")
        ok = (rec.get("checkpoint_step") == F["ckpt"] and rec.get("checkpoint_file") == F["file"]
              and rec.get("checkpoint_choice") == F["which"] and rec.get("target") == F["run_total"]
              and rec.get("progress_step") == F["progress"] and rec.get("progress_source") == F["progress_src"]
              and rec.get("last_logged_step") == F["log_step"] and rec.get("last_complete_dump_step") == F["dump_step"]
              and rec.get("rotation_start") == F["rotation_start"] and rec.get("smoke_steps") is None
              and sorted(rec.get("dumps_moved") or []) == sorted(F["move_names"])
              and backup.is_file() and backup.read_bytes() == (arm.run / F["file"]).read_bytes())
        need(ok, "%s: make_mixer_resume 영수증이 find 의 계획과 다르다 — 멈춘다 (영수증 = %s)" % (a, show(arm.run / "resume_receipt.json")), "receipt")
        restart = {}
        for f in F["files"]:
            st = (arm.run / f).stat()
            restart[f] = {"bytes": st.st_size, "mtime": st.st_mtime, "sha256": sha_file(arm.run / f)}
        record = dict(tool=TOOL, tool_sha256=sha_file(Path(__file__)), profile=PROFILE["_label"], arm=a, case=arm.case,
                      run_dir=str(arm.run), original_job=arm.prof["job"], checkpoint_step=F["ckpt"], checkpoint_file=F["file"],
                      checkpoint_choice=F["which"], checkpoint_backup=rec["checkpoint_backup"], checkpoint_sha256=sha_file(backup),
                      restart=restart, resume_receipt_sha256=sha_file(arm.run / "resume_receipt.json"),
                      in_resume_sha256=sha_file(arm.run / "in.resume"), log_liggghts_sha256=sha_file(src),
                      dumps_moved=rec.get("dumps_moved"), dumps_moved_to=rec.get("dumps_moved_to"), run_total=F["run_total"],
                      rotation_start=F["rotation_start"], original_atoms=F["original_atoms"], atoms_sources=F["atoms_src"],
                      progress=progress_record(F), restart_bracket=F.get("restart_bracket"),
                      frames_from_original=F["frames_from_original"], frames_to_write=F["frames_to_write"],
                      steps_to_run=F["steps_to_run"], min_per_frame=F["mpf"], min_per_frame_basis=F["mpf_basis"],
                      binary=F["binary"], mpi=F["mpi"], bin_sha=F["bin_sha"], mpi_sha=F["mpi_sha"],
                      make_mixer_resume_sha256=PROFILE["make_mixer_resume_sha256"], mmr_stdout=r.stdout.strip(),
                      prepared_unix=time.time())
        put_x(arm.rs / "prepare.json", record)
        say("PREPARE_OK arm=%s ckpt=%d file=%s moved=%d receipt=%s" % (a, F["ckpt"], F["file"], len(rec.get("dumps_moved") or []),
                                                                     record["resume_receipt_sha256"][:12]))
    say("PREPARE_DONE")
    say("다음 = bash ~/mixer_b2_resume_20261208/mb2r.sh smoke   (잡을 낸다 — 시험 셋, 각 20 코어 · 30 분 한도)")
    return 0


# ───────────────────────── job scripts ─────────────────────────
def job_script(kind, cwd, deck, log, out, err, start_name, end_name, binary, mpi, bin_sha, mpi_sha, deck_sha, case):
    q = shlex.quote
    argv = [str(mpi), "--oversubscribe", "--bind-to", "none", "-np", str(NP), str(binary), "-in", deck, "-log", log]
    lines = [
        "#" + chr(33) + "/bin/bash",
        "# mixer B2 " + kind + " job — written by mixer_b2_resume.py (" + TOOL + "); do not edit",
        "set -u",
        "umask 077",
        "cd -- " + q(str(cwd)) + " || exit 2",
        "BIN=" + q(str(binary)),
        "MPI=" + q(str(mpi)),
        "IN=" + q(deck),
        "LOG=" + q(log),
        "OUT=" + q(out),
        "ERR=" + q(err),
        "START=" + q(start_name),
        "END=" + q(end_name),
        "for f in \"$LOG\" \"$OUT\" \"$ERR\" \"$START\" \"$END\"; do",
        "  if [ -e \"$f\" ]; then echo \"HOLD: not fresh $f\" >&2; exit 2; fi",
        "done",
        "got=$(sha256sum \"$BIN\" | cut -c1-64)",
        "[ \"$got\" = " + q(bin_sha) + " ] || { echo \"HOLD: lmp_mpi changed\" >&2; exit 2; }",
        "got=$(sha256sum \"$MPI\" | cut -c1-64)",
        "[ \"$got\" = " + q(mpi_sha) + " ] || { echo \"HOLD: mpirun changed\" >&2; exit 2; }",
        "got=$(sha256sum \"$IN\" | cut -c1-64)",
        "[ \"$got\" = " + q(deck_sha) + " ] || { echo \"HOLD: deck changed\" >&2; exit 2; }",
        "[ \"${SLURM_NTASKS:-}\" = " + str(NP) + " ] || { echo \"HOLD: SLURM_NTASKS\" >&2; exit 2; }",
        "jid=${SLURM_JOB_ID:-}",
        "case \"$jid\" in ''|*[^0-9]*) echo \"HOLD: not a Slurm job\" >&2; exit 2;; esac",
        "printf '{\"job_id\": \"%s\", \"case\": \"%s\", \"kind\": \"%s\", \"argv\": %s, \"start_unix\": %s}\\n' \"$jid\" "
        + q(case) + " " + q(kind) + " " + q(json.dumps(argv)) + " \"$(date +%s.%N)\" > \"$START\"",
        "export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1",
        "\"$MPI\" --oversubscribe --bind-to none -np " + str(NP) + " \"$BIN\" -in \"$IN\" -log \"$LOG\" > \"$OUT\" 2> \"$ERR\"",
        "rc=$?",
        "if [ \"$rc\" = 0 ]; then st=EXITED_REQUIRES_QUALIFICATION; else st=TECH_HOLD; fi",
        "printf '{\"job_id\": \"%s\", \"returncode\": %d, \"end_unix\": %s, \"state\": \"%s\"}\\n' \"$jid\" \"$rc\" "
        "\"$(date +%s.%N)\" \"$st\" > \"$END\"",
        "exit \"$rc\"",
    ]
    return "\n".join(lines) + "\n"


def sbatch_argv(name, cwd, wall, out, err, script):
    return ["sbatch", "--parsable", "--no-requeue", "--partition=" + PARTITION, "--qos=" + QOS, "--nodes=1",
            "--ntasks=" + str(NP), "--cpus-per-task=1", "--time=" + wall, "--job-name=" + name, "--chdir=" + str(cwd),
            "--output=" + str(out), "--error=" + str(err), str(script)]


def runtime_pre(arm, F, label):
    lib = load_lib(arm.root)
    rep = lib["base"]["runtime"](arm.ctx, Path(F["binary"]).resolve(), Path(F["mpi"]).resolve(),
                                 Path(os.environ["CONDA_PREFIX"]).resolve(), label)
    need(rep["matches"], "%s: 런타임 (lmp_mpi · mpirun · ldd 라이브러리) 이 원 runtime_reference.json 과 다르다 — %s"
         % (arm.name, [m.get("name") for m in rep.get("mismatches", [])][:5]), "runtime")
    return rep


# ───────────────────────── smoke ─────────────────────────
THERMO5 = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$")


def judge_smoke(arm, att):
    d = Path(att["dir"])
    jid = att["job_id"]
    term = terminal_row(sacct_text(jid), jid)
    if term is None:
        return None
    sr = read_json(d / "smoke_receipt.json")
    ck = sr["checkpoint_step"]
    target = ck + SMOKE_STEPS
    text = ""
    for n in ("log.smoke.liggghts", "smoke.stdout"):
        if (d / n).is_file():
            text = (d / n).read_text(encoding="utf-8", errors="replace")
            if text.strip():
                break
    end = read_json(d / "smoke_end.json") if (d / "smoke_end.json").is_file() else {}
    lines = text.splitlines()
    rs = [i for i, ln in enumerate(lines) if re.match(r"^RESUME_STEP \d+\s*$", ln)]
    resume_step = int(lines[rs[0]].split()[1]) if len(rs) == 1 else None
    first = None
    steps = set()
    if rs:
        hdr = [i for i in range(rs[0], len(lines)) if lines[i].split()[:2] == ["Step", "Atoms"]]
        for i in range(hdr[0] + 1 if hdr else len(lines), len(lines)):
            mm = THERMO5.match(lines[i])
            if mm:
                if first is None:
                    first = mm.groups()
                steps.add(int(mm.group(1)))
    vals = []
    if first is not None:
        for x in first[2:]:
            try:
                vals.append(float(x))
            except ValueError:
                vals.append(float("nan"))
    pr = read_json(arm.rs / "prepare.json")
    orig = pr.get("original_atoms")
    g1 = resume_step == ck == pr["checkpoint_step"]
    g2 = first is not None and int(first[1]) == orig and int(first[0]) == ck
    g3 = first is not None and len(vals) == 3 and all(math.isfinite(v) for v in vals)
    done = term["state"] == "COMPLETED" and term["exit_code"] == "0:0" and end.get("returncode") == 0 and str(end.get("job_id")) == jid
    reached = target in steps
    no_err = not any(ln.startswith("ERROR") for ln in lines)
    gates = [g for g, ok in (("G1", g1), ("G2", g2), ("G3", g3), ("JOB", done), ("TARGET", reached), ("ERROR", no_err)) if not ok]
    info = {}
    log = (arm.run / "log.lmp").read_text(encoding="utf-8", errors="replace").splitlines()
    oline = [ln for ln in log if re.match(r"^ +%d +\d+ " % ck, ln)]
    if not oline:
        info["original_log_line_at_checkpoint"] = "absent (the original log ends before the checkpoint)"
    if oline and first is not None:
        o = oline[0].split()
        info["first_line_equal_to_original"] = " ".join(o) == " ".join(first)
        for key, col in (("rel_diff_ke", 2), ("rel_diff_rke", 3)):
            try:
                a_, b_ = float(first[col]), float(o[col])
            except (ValueError, IndexError):
                continue
            if math.isfinite(a_) and math.isfinite(b_):
                info[key] = abs(a_ - b_) / max(abs(b_), 1e-300)
    return dict(n=att["n"], job_id=jid, scheduler=term, runner_rc=end.get("returncode"), checkpoint_step=ck,
                resume_step=resume_step, first_thermo=list(first) if first else None,
                atoms=int(first[1]) if first else None, atoms_original=orig, reached_target=reached, no_error_line=no_err,
                gates_failed=gates, result="PASS" if not gates else "FAIL", info_reported_only=info,
                judged_unix=time.time(), tool=TOOL)


def submit_smoke(arm, F, n):
    d = arm.rs / ("smoke_%d" % n)
    d.mkdir(parents=True, exist_ok=False)
    for name in ("in.mixer", "log.lmp", "deck_meta.json", "Drum.stl", "Front.stl", "Back.stl"):
        shutil.copy2(str(arm.run / name), str(d / name))
    (d / "restart").mkdir()
    (d / "post").mkdir()
    for f in F["files"]:
        shutil.copy2(str(arm.run / f), str(d / f))
    pr = read_json(arm.rs / "prepare.json")
    prog = pr.get("progress") or {}
    argv = [sys.executable, "-I", "-B", str(MMR_PATH), str(d), "--smoke-steps", str(SMOKE_STEPS)]
    if prog.get("source") == "dump":
        ev = arm.run / ("post_pre_resume_%d" % pr["checkpoint_step"]) / prog["dump_file"]
        need(ev.is_file(), "%s: 진행 증거 덤프 %s 가 없다 (prepare 가 옮긴 자리)" % (arm.name, show(ev)), "receipt")
        argv += ["--progress-dump", str(ev)]
    r = run(argv, 900)
    need(r.returncode == 0, "%s: 시험 덱 만들기 실패 — %s" % (arm.name, tail(r.stdout + r.stderr)), "mmr_failed")
    sr = read_json(d / "smoke_receipt.json")
    need(sr.get("checkpoint_step") == pr["checkpoint_step"] and sr.get("checkpoint_file") == pr["checkpoint_file"]
         and sr.get("target") == pr["checkpoint_step"] + SMOKE_STEPS and sr.get("progress_step") == prog.get("step")
         and sr.get("progress_source") == prog.get("source"), "%s: 시험 덱의 체크포인트 · 진행 L 이 prepare 와 다르다" % arm.name, "receipt")
    script = arm.rs / ("smoke_%d.sbatch" % n)
    script.write_text(job_script("smoke", d, "in.smoke", "log.smoke.liggghts", "smoke.stdout", "smoke.stderr",
                                 "smoke_start.json", "smoke_end.json", pr["binary"], pr["mpi"], pr["bin_sha"], pr["mpi_sha"],
                                 sha_file(d / "in.smoke"), arm.case), encoding="utf-8")
    jid = sbatch(sbatch_argv("mxs" + arm.name, d, SMOKE_TIME, d / "slurm.stdout", d / "slurm.stderr", script),
                 arm.rs / ("smoke_%d.sbatch.reply" % n))
    st = smoke_state(arm)
    st["attempts"].append(dict(n=n, dir=str(d), job_id=jid, submitted_unix=time.time(), checkpoint_step=pr["checkpoint_step"],
                               prepare_receipt_sha256=pr["resume_receipt_sha256"], in_smoke_sha256=sha_file(d / "in.smoke"),
                               script_sha256=sha_file(script)))
    put_replace(arm.rs / "smoke.json", st)
    say("SMOKE_SUBMITTED arm=%s job=%s attempt=%d" % (arm.name, jid, n))
    return jid


def cmd_smoke(args):
    mmr = load_mmr()
    say("[mb2r %s] smoke — 시험 잡 (체크포인트 + %d 스텝 · NP %d · 원 lmp_mpi · mpirun)" % (stamp(), SMOKE_STEPS, NP))
    arms, facts, problems, rows = inspect_all(args, mmr, need_env=True)
    not_ready = [a for a in ORDER if facts[a]["phase"] in ("FRESH", "RECEIPT_WITHOUT_RECORD")]
    if not_ready:
        problems.append(("not_prepared", "prepare 먼저: " + ", ".join(not_ready)))
    started = [a for a in ORDER if facts[a]["phase"] in ("STARTED", "COLLECTED")]
    if started:
        problems.append(("already_started", "이미 재개 잡을 낸 팔 — 시험 안 함: " + ", ".join(started)))
    if problems:
        stop_with(problems)
    states = {a: smoke_state(arms[a]) for a in ORDER}
    submit = []
    if args.retry:
        need(args.retry in ORDER, "--retry 는 B2S3U · B2S4U · B2S4C 중 하나", "retry_not_allowed")
        att = states[args.retry]["attempts"]
        last = smoke_result(arms[args.retry], att[-1]["n"]) if att else None
        need(not att or (last is not None and last["result"] == "FAIL"), "%s: 마지막 시험이 실패가 아니다 (통과했거나 아직 판정 전) — --retry 안 함"
             % args.retry, "retry_not_allowed")
        submit = [args.retry]
    elif all(not states[a]["attempts"] for a in ORDER):
        submit = list(ORDER)
    if submit:
        capacity(rows, len(submit), {"mxs" + a for a in submit} | {"mxr" + a for a in ORDER})
        for a in submit:
            runtime_pre(arms[a], facts[a], "resume_smoke_runtime_pre_%d" % time.time_ns())
        for a in submit:
            submit_smoke(arms[a], facts[a], len(states[a]["attempts"]) + 1)
        say("판정 = 몇 분 뒤 같은 명령 (bash ~/mixer_b2_resume_20261208/mb2r.sh smoke).  자동 재시도 없음.")
        return 0
    allpass = True
    for a in ORDER:
        att = states[a]["attempts"]
        if not att:
            allpass = False
            say("SMOKE_NONE arm=%s (시험 없음 — --retry %s 로 낸다)" % (a, a))
            continue
        last = att[-1]
        res = smoke_result(arms[a], last["n"])
        if res is None:
            res = judge_smoke(arms[a], last)
            if res is None:
                allpass = False
                srow = state_row(sacct_text(last["job_id"]), last["job_id"])
                say("SMOKE_PENDING arm=%s job=%s state=%s" % (a, last["job_id"], (srow or {}).get("state", "?")))
                continue
            put_x(arms[a].rs / ("smoke_%d_result.json" % last["n"]), res)
        if res["result"] == "PASS":
            say("SMOKE_PASS arm=%s job=%s attempt=%d RESUME_STEP=%s atoms=%s first=%s" % (
                a, res["job_id"], res["n"], res["resume_step"], res["atoms"], " ".join(res["first_thermo"] or [])))
        else:
            allpass = False
            say("SMOKE_FAIL arm=%s job=%s attempt=%d gates=%s (G1 RESUME_STEP · G2 원자 수 · G3 thermo 유한)" % (
                a, res["job_id"], res["n"], ",".join(res["gates_failed"])))
    if allpass:
        say("SMOKE_ALL_PASS")
        say("다음 = bash ~/mixer_b2_resume_20261208/mb2r.sh start   (재개 잡 셋 · 20 코어씩 = 60)")
    return 0


# ───────────────────────── start ─────────────────────────
def cmd_start(args):
    mmr = load_mmr()
    say("[mb2r %s] start — 재개 잡 (세 팔 시험이 모두 통과한 뒤에만)" % stamp())
    arms, facts, problems, rows = inspect_all(args, mmr, need_env=True)
    fresh = [a for a in ORDER if facts[a]["phase"] in ("FRESH", "RECEIPT_WITHOUT_RECORD")]
    if fresh:
        problems.append(("not_prepared", "prepare 먼저: " + ", ".join(fresh)))
    if problems:
        stop_with(problems)
    todo = [a for a in ORDER if not facts[a]["phase"] in ("STARTED", "COLLECTED")]
    for a in ORDER:
        if a not in todo:
            say("START_SKIP arm=%s phase=%s (이미 제출 — 다시 내지 않는다)" % (a, facts[a]["phase"]))
    if not todo:
        return 0
    bad = []
    for a in ORDER:
        arm = arms[a]
        att = smoke_state(arm)["attempts"]
        res = smoke_result(arm, att[-1]["n"]) if att else None
        pr = read_json(arm.rs / "prepare.json")
        if res is None or not res["result"] == "PASS":
            bad.append("%s 시험 %s" % (a, "없음/판정 전" if res is None else "실패"))
        elif not att[-1]["prepare_receipt_sha256"] == pr["resume_receipt_sha256"]:
            bad.append("%s 시험이 지금 prepare 와 묶이지 않는다" % a)
    if bad:
        stop_with([("smoke_not_passed", "세 팔 시험이 모두 통과해야 start: " + " · ".join(bad))])
    capacity(rows, len(todo), {"mxs" + a for a in ORDER} | {"mxr" + a for a in todo})
    disk = {}
    for a in todo:
        pr = read_json(arms[a].rs / "prepare.json")
        need(sha_file(arms[a].run / pr["checkpoint_backup"]) == pr["checkpoint_sha256"], "%s: 체크포인트 사본이 prepare 뒤 바뀌었다" % a, "receipt")
        disk[a] = disk_check(arms[a], "재개 덤프 + 회수 묶음")
        runtime_pre(arms[a], facts[a], "resume_runtime_pre_%d" % time.time_ns())
    for a in todo:
        arm = arms[a]
        pr = read_json(arm.rs / "prepare.json")
        mpf = float(args.min_per_frame) if args.min_per_frame is not None else pr["min_per_frame"]
        wall, minutes = walltime(pr["frames_to_write"], mpf)
        script = arm.rs / "resume.sbatch"
        script.write_text(job_script("resume", arm.run, "in.resume", "log.resume.liggghts", "simulator.resume.stdout",
                                     "simulator.resume.stderr", "job_start.resume.json", "job_end.resume.json", pr["binary"],
                                     pr["mpi"], pr["bin_sha"], pr["mpi_sha"], pr["in_resume_sha256"], arm.case), encoding="utf-8")
        jid = sbatch(sbatch_argv("mxr" + a, arm.run, wall, arm.run / "slurm.resume.stdout", arm.run / "slurm.resume.stderr", script),
                     arm.rs / "resume.sbatch.reply")
        att = smoke_state(arm)["attempts"][-1]
        put_x(arm.rs / "start.json", dict(tool=TOOL, arm=a, job_id=jid, walltime=wall, wall_minutes=minutes, min_per_frame=mpf,
                                          frames_to_write=pr["frames_to_write"], checkpoint_step=pr["checkpoint_step"],
                                          smoke_attempt=att["n"], smoke_job=att["job_id"], script_sha256=sha_file(script),
                                          conda_prefix=os.environ.get("CONDA_PREFIX"), submitted_unix=time.time(),
                                          monitor=not args.no_monitor, disk=disk[a]))
        mon = "none"
        if not args.no_monitor:
            log = open(str(arm.rs / "monitor.log"), "ab")
            p = subprocess.Popen([sys.executable, "-I", "-B", str(Path(__file__).resolve()), "_monitor", "--arm", a,
                                  "--run-dir", str(arm.run)], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                 start_new_session=True, close_fds=True)
            log.close()
            put_replace(arm.rs / "monitor.json", dict(pid=p.pid, job_id=jid, started_unix=time.time()))
            mon = str(p.pid)
        say("START_SUBMITTED arm=%s job=%s time=%s monitor=%s" % (a, jid, wall, mon))
    say("감시 = watch -n 30 bash ~/mixer_b2_resume_20261208/mb2r.sh watch   ·   끝나면 감시자가 바로 회수 (collect 는 확인용)")
    return 0


# ───────────────────────── overlap check ─────────────────────────
GROUPS = (("position", ("x", "y", "z")), ("velocity", ("vx", "vy", "vz")), ("force_total", ("fx", "fy", "fz")),
          ("torque", ("tqx", "tqy", "tqz")), ("omega", ("omegax", "omegay", "omegaz")))


def parse_dump(path):
    """LAMMPS/LIGGGHTS custom dump → (step, columns, {id: (type, radius, floats of the GROUPS columns present)}).

    Only the compared columns are kept, as floats (a 100,000-atom frame stays a few tens of MB)."""
    with open(str(path), "r", encoding="ascii") as f:
        need(f.readline().strip() == "ITEM: TIMESTEP", "ITEM: TIMESTEP 이 첫 줄이 아니다", "dump")
        step = int(f.readline())
        need(f.readline().strip() == "ITEM: NUMBER OF ATOMS", "ITEM: NUMBER OF ATOMS 이 없다", "dump")
        n = int(f.readline())
        head = f.readline()
        need(head.startswith("ITEM: BOX BOUNDS"), "ITEM: BOX BOUNDS 이 없다", "dump")
        for _ in range(3):
            f.readline()
        head = f.readline()
        need(head.startswith("ITEM: ATOMS "), "ITEM: ATOMS 줄이 없다", "dump")
        cols = head.split()[2:]
        need("id" in cols, "id 열이 없다", "dump")
        idx = cols.index("id")
        want = [c for _, cs in GROUPS for c in cs if all(x in cols for x in cs)]
        wi = [cols.index(c) for c in want]
        ti = cols.index("type") if "type" in cols else None
        ri = cols.index("radius") if "radius" in cols else None
        data = {}
        for ln in f:
            if not ln.strip():
                continue
            p = ln.split()
            need(len(p) == len(cols), "열 수가 다른 줄 (잘린 덤프?)", "dump")
            key = int(p[idx])
            need(key not in data, "같은 id 두 번", "dump")
            data[key] = (p[ti] if ti is not None else None, p[ri] if ri is not None else None,
                         tuple(float(p[x]) for x in wi))
    need(len(data) == n, "원자 줄 %d ≠ NUMBER OF ATOMS %d (잘린 덤프?)" % (len(data), n), "dump")
    return step, cols, want, data


def dump_diff(a, b):
    """Numeric comparison of two dumps of the same step: max |difference| per column group, atoms that differ."""
    sa, ca, wa, da = parse_dump(a)
    sb, cb, wb, db = parse_dump(b)
    res = dict(step_a=sa, step_b=sb, atoms_a=len(da), atoms_b=len(db), columns_same=ca == cb, ids_same=set(da) == set(db),
               max_abs={}, n_atoms_differ={}, tangential_force="not in dump", torque="not in dump")
    common = sorted(set(da) & set(db))
    for g, cs in GROUPS:
        if all(c in wa for c in cs) and all(c in wb for c in cs):
            ia, ib = [wa.index(c) for c in cs], [wb.index(c) for c in cs]
            mx, nd = 0.0, 0
            for key in common:
                va, vb = da[key][2], db[key][2]
                d = max(abs(va[x] - vb[y]) for x, y in zip(ia, ib))
                mx = max(mx, d)
                nd += 1 if d > 0 else 0
            res["max_abs"][g] = mx
            res["n_atoms_differ"][g] = nd
            if g == "torque":
                res["torque"] = mx
    res["type_differ"] = sum(1 for key in common if not da[key][0] == db[key][0])
    res["radius_differ"] = sum(1 for key in common if not da[key][1] == db[key][1])
    return res


def overlap_check(arm, pr):
    names = pr.get("dumps_moved") or []
    kept = arm.run / (pr.get("dumps_moved_to") or "-")
    items = []
    for name in names:
        a, b = kept / name, arm.run / "post" / name
        it = dict(frame=name, step=int(name[4:-9]))
        if not a.is_file():
            it["cmp"] = "missing_preserved"
        elif not b.is_file():
            it["cmp"] = "missing_rewritten"
        else:
            r = run(["cmp", str(a), str(b)], 300)
            if r.returncode == 0:
                it["cmp"] = "identical"
            elif r.returncode == 1:
                it["cmp"] = "differs"
                mm = re.search(r"differ: (?:byte|char) (\d+), line (\d+)", r.stdout)
                if mm:
                    it["first_difference"] = {"byte": int(mm.group(1)), "line": int(mm.group(2))}
            else:
                it["cmp"] = "error"
                it["cmp_error"] = (r.stderr or r.stdout).strip()
            if it["cmp"] in ("identical", "differs"):
                try:
                    it["numeric"] = dump_diff(a, b)
                except (Stop, ValueError, UnicodeDecodeError) as e:
                    it["numeric"] = {"error": str(e)}
        items.append(it)
    mx = {}
    for it in items:
        for g, v in ((it.get("numeric") or {}).get("max_abs") or {}).items():
            mx[g] = max(mx.get(g, 0.0), v)
    count = {k: sum(1 for it in items if it["cmp"] == k) for k in ("identical", "differs")}
    return dict(frames=len(items), identical=count["identical"], differs=count["differs"],
                missing=sum(1 for it in items if it["cmp"].startswith("missing")),
                error=sum(1 for it in items if it["cmp"] == "error"), max_abs=mx,
                tangential_force="not in dump", torque=("not in dump" if "torque" not in mx else mx["torque"]),
                note="reported, not a pass/fail gate: periodic LIGGGHTS restarts carry contact history one step older "
                     "than an uninterrupted run, so the resumed segment may diverge from the run that timed out",
                items=items)


# ───────────────────────── collect ─────────────────────────
def collect_arm(arm, live):
    start_rec = read_json(arm.rs / "start.json")
    jid = start_rec["job_id"]
    pr = read_json(arm.rs / "prepare.json")
    lib = load_lib(arm.root)
    fr = load_fr(arm)
    base, rot = lib["base"], lib["rotation"]
    ret0 = read_json(arm.ctx / "return.json")
    tmpl = read_json(arm.ctx / "evidence" / (arm.prof["return_dir"] + ".json"))
    keys = list(tmpl)
    unknown = [k for k in keys if k not in RECORD_KEYS]
    need(not unknown, "%s: 원 기록 열쇠 %s 를 채울 줄 모른다 — 같은 꼴을 재현할 수 없어 멈춘다" % (arm.name, unknown), "template_mismatch")
    rel = read_json(arm.root / "release.json")
    with lib["collection_lease"](arm.ctx):
        if (arm.rs / "return.json").exists():
            return read_json(arm.rs / "return.json")
        acct = rot["account"](jid)
        terminal = base["terminal"](acct, jid)
        need(terminal is not None, "%s: 재개 잡 %s 이 아직 끝나지 않았다 (sacct)" % (arm.name, jid), "not_terminal")
        disk_check(arm, "회수 묶음")
        out = Path(tempfile.mkdtemp(prefix="collection_resume_", dir=str(arm.ctx)))
        start = time.time()
        error = None
        try:
            report = base["runtime"](arm.ctx, Path(pr["binary"]).resolve(), Path(pr["mpi"]).resolve(),
                                     Path(os.environ["CONDA_PREFIX"]).resolve(), out.name + "_post")
            match = report["matches"]
        except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as exc:
            match, error = False, str(exc)
        endp = arm.run / "job_end.resume.json"
        end = read_json(endp) if endp.is_file() else {}
        frames = [p.name for p in (arm.run / "post").glob("mix_*.liggghts")]
        exact = rot["frames_ok"](frames)
        w9 = lib["w9_status"](match, live, end.get("end_unix"), start)
        disposition = fr["classify"](terminal["state"], rot["completed"](acct, jid, end), exact, w9)
        overlap = overlap_check(arm, pr)
        put_x(arm.rs / ("overlap_%s.json" % out.name), overlap)
        values = dict(case=arm.case, role=arm.name, ratio=rel["arms"][arm.name], fr=rel.get("fr"), seed=rel.get("seed"),
                      release_pin=rel["pin"], job_id=jid, job_end_id=end.get("job_id"), label="DEVELOPMENT_DATA_ONLY",
                      scheduler=terminal, runner_rc=end.get("returncode"), frame_count=len(frames), exact_frame_names=exact,
                      post_runtime_matches=match, w9=w9, post_runtime_error=error, post_start_unix=start,
                      post_finished_unix=time.time(), job_end_unix=end.get("end_unix"), disposition=disposition,
                      return_ready=disposition == "COMPLETE")
        record = {k: values[k] for k in keys}
        att = smoke_state(arm)["attempts"][-1]
        record["resume"] = dict(
            label="RESUMED_FROM_CHECKPOINT", tool=TOOL, tool_sha256=sha_file(Path(__file__)),
            make_mixer_resume_sha256=PROFILE["make_mixer_resume_sha256"], original_job_id=arm.prof["job"],
            original_return=dict(directory=ret0.get("directory"), archive_hashes=ret0.get("archive_hashes"),
                                 disposition=ret0.get("disposition"), frame_count=ret0.get("frame_count")),
            checkpoint_step=pr["checkpoint_step"], checkpoint_file=pr["checkpoint_file"], checkpoint_choice=pr["checkpoint_choice"],
            progress=pr.get("progress"),
            checkpoint_sha256=pr["checkpoint_sha256"], resume_receipt_sha256=pr["resume_receipt_sha256"],
            in_resume_sha256=pr["in_resume_sha256"], frames_from_original=pr["frames_from_original"],
            frames_from_resume=PROFILE["expected_frames"] - pr["frames_from_original"],
            smoke=dict(attempt=att["n"], job_id=att["job_id"], result=(smoke_result(arm, att["n"]) or {}).get("result")),
            walltime=start_rec["walltime"], live_monitor=bool(live),
            overlap={k: v for k, v in overlap.items() if not k == "note"},
            note="trajectory after the checkpoint comes from the resume job; it may differ from an uninterrupted run "
                 "(periodic restart contact history is one step older). Pre-resume dumps of the overlap frames are kept "
                 "in " + str(pr.get("dumps_moved_to")) + "/.")
        put_x(arm.ctx / "evidence" / (out.name + ".json"), record)
        full = out / "b2_full_result.tar.gz"
        rep = out / "b2_report.tar.gz"
        run_files = sorted(p for p in arm.run.rglob("*") if p.is_file())
        fr["archive"](arm.ctx, full, run_files)
        evidence = [arm.root / "release.json", arm.root / "authorization.json", arm.root / "pair_intent.json",
                    arm.ctx / "control/approval.json", arm.ctx / "runner.sbatch", arm.run / "submission.claim.json"]
        evidence.extend(p for p in sorted((arm.ctx / "control").glob("*.json")) if p not in evidence)
        evidence.extend(p for p in sorted((arm.ctx / "evidence").rglob("*")) if p.is_file())
        evidence.extend(p for p in (arm.ctx / "submission.json", arm.ctx / "submit_response.json", arm.run / "job_start.json",
                                    arm.run / "job_end.json") if p.exists())
        extra = [p for p in sorted(arm.rs.rglob("*")) if p.is_file() and not p.is_symlink() and not p.name == "monitor.log"
                 and not p.name.endswith(".tmp") and not any(x in ("restart", "post") for x in p.relative_to(arm.rs).parts[1:-1])]
        extra.extend(p for p in (arm.run / "resume_receipt.json", arm.run / "in.resume", arm.run / "job_start.resume.json",
                                 arm.run / "job_end.resume.json") if p.exists())
        evidence.extend(p for p in extra if p not in evidence)
        fr["archive"](arm.root, rep, evidence)
        hashes = {p.name: base["sha"](p) for p in (rep, full)}
        (out / "SHA256SUMS").write_text("".join("%s  %s\n" % (h, n) for n, h in hashes.items()), encoding="ascii")
        lib["publish_return"](arm.rs, dict(record, directory=out.name, archive_hashes=hashes))
    return read_json(arm.rs / "return.json")


def return_line(arm, r):
    ov = (r.get("resume") or {}).get("overlap") or {}
    mx = ov.get("max_abs") or {}
    say("RETURN arm=%s job=%s state=%s w9=%s disposition=%s frames=%s overlap=identical:%s,differs:%s" % (
        arm.name, r["job_id"], r["scheduler"]["state"], r["w9"], r["disposition"], r["frame_count"], ov.get("identical"), ov.get("differs")))
    say("  겹침 대조 (보존한 재개 전 덤프 ↔ 다시 쓴 같은 step 덤프 · 판정 아님): %s 장 · 같음 %s · 다름 %s · 최대 |Δx| %s · |Δv| %s · |Δf| %s · 접선력 · 토크 = 원자 덤프에 없음"
        % (ov.get("frames"), ov.get("identical"), ov.get("differs"), fmt(mx.get("position")), fmt(mx.get("velocity")), fmt(mx.get("force_total"))))
    say("  묶음 = %s/%s/ (SHA256SUMS · b2_report.tar.gz · b2_full_result.tar.gz) · 포인터 = %s" % (
        show(arm.ctx), r["directory"], show(arm.rs / "return.json")))


def fmt(v):
    return "-" if v is None else ("0" if v == 0 else "%.3g" % v)


def cmd_collect(args):
    say("[mb2r %s] collect — 원 B2 회수 꼴 (b2_report · b2_full_result · SHA256SUMS · collection json) + resume 표지 + 겹침 대조" % stamp())
    arms = locate(args.search_root, use_cache=True)
    rc = 0
    for a in ORDER:
        arm = arms[a]
        if (arm.rs / "return.json").is_file():
            r = read_json(arm.rs / "return.json")
            out = arm.ctx / r["directory"]
            sums = {}
            if (out / "SHA256SUMS").is_file():
                sums = {n: h for h, n in (ln.split("  ", 1) for ln in (out / "SHA256SUMS").read_text(encoding="ascii").splitlines())}
            ok = sums == r["archive_hashes"] and all((out / n).is_file() for n in sums)
            return_line(arm, r)
            if not ok:
                say("⛔ [return_files] %s: SHA256SUMS / 묶음 파일이 return.json 과 다르다" % a)
                rc = 2
            continue
        if not (arm.rs / "start.json").is_file():
            say("COLLECT_NONE arm=%s (재개 잡을 내지 않았다)" % a)
            continue
        jid = read_json(arm.rs / "start.json")["job_id"]
        if terminal_row(sacct_text(jid), jid) is None:
            srow = state_row(sacct_text(jid), jid)
            say("COLLECT_WAIT arm=%s job=%s state=%s" % (a, jid, (srow or {}).get("state", "?")))
            continue
        need(os.environ.get("CONDA_PREFIX"), "CONDA_PREFIX 가 없다 — mb2r.sh 로 부를 것", "env")
        try:
            r = collect_arm(arm, live=False)
        except BlockingIOError:
            say("COLLECT_BUSY arm=%s (감시자가 회수하는 중)" % a)
            continue
        return_line(arm, r)
    return rc


# ───────────────────────── monitor ─────────────────────────
def cmd_monitor(args):
    arm = Arm(args.arm, args.run_dir)
    st = read_json(arm.rs / "start.json")
    jid = st["job_id"]
    lib = load_lib(arm.root)
    base, rot = lib["base"], lib["rotation"]
    say("[mb2r monitor %s] %s 잡 %s 감시 시작 (간격 %.1f 초)" % (stamp(), arm.name, jid, POLL))
    fails, missing_since, t0 = 0, None, time.monotonic()
    while True:
        need(time.monotonic() - t0 < MONITOR_LIMIT_S, "감시 한도 (%d 일) — 잡은 취소하지 않았다 · 회수 = collect" % (MONITOR_LIMIT_S // 86400), "monitor_limit")
        try:
            q = base["command"](["squeue", "-h", "-j", jid, "-o", "%T"], 60)
        except (OSError, subprocess.SubprocessError) as e:
            q = None
            err = str(e)
        if q is None or not (q.returncode == 0 or base["squeue_reports_absent"](q)):
            fails += 1
            need(fails <= SQUEUE_FAIL_LIMIT, "squeue 가 %d 번 잇달아 실패 — 감시 멈춤 (회수 = collect)" % fails, "squeue")
            say("squeue 실패 %d (%s)" % (fails, err if q is None else tail(q.stderr, 2)))
            time.sleep(max(POLL, 1.0))
            continue
        fails = 0
        state = q.stdout.strip()
        if not state or state.split()[0] in TERMINAL:
            try:
                acct = rot["account"](jid)
            except ValueError:
                acct = ""
            if base["terminal"](acct, jid):
                break
            missing_since = missing_since or time.monotonic()
            need(time.monotonic() - missing_since < 600, "sacct 가 10 분 동안 끝 상태를 주지 않는다 — 감시 멈춤 (회수 = collect)", "sacct")
        else:
            missing_since = None
        n = sum(1 for _ in (arm.run / "post").glob("mix_*.liggghts"))
        say("JOB_ID=%s QUEUE=%s FRAMES=%d" % (jid, state or "-", n))
        time.sleep(POLL)
    r = collect_arm(arm, live=True)
    return_line(arm, r)
    return 0


# ───────────────────────── watch / status ─────────────────────────
def last_step_of(path):
    if not path.is_file():
        return None
    last = None
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        mm = re.match(r"^ +(\d+) +\d+ ", ln)
        if mm:
            last = int(mm.group(1))
    return last


def monitor_alive(arm):
    p = arm.rs / "monitor.json"
    if not p.is_file():
        return "-"
    pid = read_json(p)["pid"]
    try:
        os.kill(pid, 0)
    except OSError:
        return "끝남"
    return "살아 있음 (%d)" % pid


def cmd_watch(args):
    arms = locate(args.search_root, use_cache=True)
    try:
        rows = {r["id"]: r for r in squeue_rows()}
        qerr = ""
    except Stop as e:
        rows, qerr = {}, str(e)
    say("[mb2r watch %s] 이 잡 셋만 (재개 mxr<팔> · 시험 mxs<팔>)%s" % (stamp(), ("  ⚠ " + qerr) if qerr else ""))
    say("%-6s %-16s %-9s %-11s %-10s %-10s %-9s %-11s %-14s %s" % ("팔", "단계", "잡", "큐", "경과", "남음", "다시 쓴 장", "마지막 step", "감시자", "회수"))
    for a in ORDER:
        arm = arms[a]
        ph = phase(arm)
        jid, kind = "-", ""
        if (arm.rs / "start.json").is_file():
            jid, kind = read_json(arm.rs / "start.json")["job_id"], "resume"
        elif smoke_state(arm)["attempts"]:
            jid, kind = smoke_state(arm)["attempts"][-1]["job_id"], "smoke"
        q = rows.get(jid)
        qs = q["state"] if q else ("-" if jid == "-" else "큐에 없음")
        written, last = "-", None
        if (arm.rs / "prepare.json").is_file():
            pr = read_json(arm.rs / "prepare.json")
            n = sum(1 for p in (arm.run / "post").glob("mix_*.liggghts") if int(p.name[4:-9]) > pr["checkpoint_step"])
            written = "%d/%d" % (n, pr["frames_to_write"])
            last = last_step_of(arm.run / "log.resume.liggghts") if kind == "resume" else None
            if kind == "smoke":
                last = last_step_of(Path(smoke_state(arm)["attempts"][-1]["dir"]) / "log.smoke.liggghts")
        ret = "-"
        if (arm.rs / "return.json").is_file():
            r = read_json(arm.rs / "return.json")
            ret = "%s · %s" % (r["disposition"], r["w9"])
        say("%-6s %-16s %-9s %-11s %-10s %-10s %-9s %-11s %-14s %s" % (
            a, ph, ("%s %s" % (kind[:1], jid)) if kind else jid, qs, q["elapsed"] if q else "-", q["left"] if q else "-",
            written, format(last, ",") if last else "-", monitor_alive(arm), ret))
    return 0


def cmd_status(args):
    arms = locate(args.search_root, use_cache=True)
    say("[mb2r status %s] 프로필 %s" % (stamp(), PROFILE["_label"]))
    for a in ORDER:
        arm = arms[a]
        ph = phase(arm)
        bits = ["phase=%s" % ph]
        if (arm.rs / "prepare.json").is_file():
            pr = read_json(arm.rs / "prepare.json")
            bits.append("ckpt=%d (%s)" % (pr["checkpoint_step"], pr["checkpoint_file"]))
            bits.append("moved=%d" % len(pr.get("dumps_moved") or []))
        for att in smoke_state(arm)["attempts"]:
            res = smoke_result(arm, att["n"])
            bits.append("smoke%d=%s:%s" % (att["n"], att["job_id"], res["result"] if res else "판정 전"))
        if (arm.rs / "start.json").is_file():
            st = read_json(arm.rs / "start.json")
            bits.append("resume=%s (%s)" % (st["job_id"], st["walltime"]))
        if (arm.rs / "return.json").is_file():
            r = read_json(arm.rs / "return.json")
            ov = (r.get("resume") or {}).get("overlap") or {}
            bits.append("return=%s/%s frames=%s overlap=%s same,%s differ" % (r["disposition"], r["w9"], r["frame_count"], ov.get("identical"), ov.get("differs")))
        say("STATUS arm=%s %s" % (a, " ".join(bits)))
        say("  %s" % show(arm.run))
    return 0


# ───────────────────────── main ─────────────────────────
def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        say("".join(open(__file__, encoding="utf-8").readlines()[:6]).rstrip())
        return 0
    ap = argparse.ArgumentParser(description="mixer B2 timed-out arms: resume from checkpoints (ibb, qos cpu-60)")
    ap.add_argument("cmd", choices=("find", "prepare", "smoke", "start", "watch", "status", "collect", "_monitor"))
    ap.add_argument("--search-root", default=os.environ.get("HOME") or ".", help="where to look for the B2 installations (default HOME)")
    ap.add_argument("--retry", default=None, help="smoke: re-run the smoke of one arm whose last smoke failed")
    ap.add_argument("--no-monitor", action="store_true", help="start: no detached monitor (then W9 cannot be LIVE)")
    ap.add_argument("--min-per-frame", type=float, default=None, help="override the observed minutes per frame")
    ap.add_argument("--hash-archives", action="store_true", help="find: also hash the original return archives")
    ap.add_argument("--arm", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--run-dir", default=None, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if any(k.startswith(("SLURM_", "SBATCH_", "SALLOC_", "SRUN_")) and not k == "SLURM_CONF" for k in os.environ):
        say("⛔ [env] Slurm 할당 안에서 부르지 말 것 (SLURM_* 환경변수) — 로그인 노드에서")
        say("STOP codes=env")
        return 2
    fn = {"find": cmd_find, "prepare": cmd_prepare, "smoke": cmd_smoke, "start": cmd_start, "watch": cmd_watch,
          "status": cmd_status, "collect": cmd_collect, "_monitor": cmd_monitor}[args.cmd]
    try:
        return fn(args)
    except Stop as e:
        say("⛔ " + str(e))
        say("STOP codes=" + ",".join(e.codes))
        return 2


if __name__ == "__main__":
    sys.exit(main())
