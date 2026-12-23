# d3read.py — 믹서 D3 탐색 팔 R1_B3 짝 판독 블록의 도구 (ibb · partition cpu · qos cpu-60 · 2 코어 · 잡 하나)
#   보정 전 탐색 — 미보정 · 개발 자료 · 판정 아님 (precal-map-1104)
#   bash ~/mixer_d3_r1b3_readout_20261223/d3read.sh check     읽기만 — 두 팔 폴더 · E0 · 파이썬 · 큐 · 공간
#   bash ~/mixer_d3_r1b3_readout_20261223/d3read.sh start     다시 확인하고 잡 하나를 낸다 (한 번 · 다시 읽으려면 start --again)
#   bash ~/mixer_d3_r1b3_readout_20261223/d3read.sh status    잡 상태 · 어디까지 (값 없음)
#   bash ~/mixer_d3_r1b3_readout_20261223/d3read.sh show      끝난 뒤 — 상태 코드 · sha256 · out.tgz 자리 (값 없음)
"""Readout of one finished pair of drum-mixing runs, PRECAL_R1_B3_U (job 435177) and PRECAL_R1_B3_C (job 435178).

What it does
  check   reads only: the files the block unpacked, the two case folders against the returned receipts (names and sizes
          of the 234 dumps per arm, sha256 of deck, metadata, log and job records), the E0 reference (job 366423, found
          the way the B2 mixing block finds it), numpy and scipy, the queue and the free space.
          Last line = CHECK_OK or STOP codes=...
  start   the same checks again, then one Slurm job.
  job     (inside Slurm) 1. the checks once more and the sha256 of all 468 dumps against the shipped receipts;
          2. a copy of the four E0 files; 3. scripts/mixer_precal_map_readout.py read, unchanged, with the nine approved
          observer modules, E0, the N0 receipt and the cell table; 4. one out.tgz: the reading tool's own JSON, a receipt
          of what was read, one dump list per arm, SHA256SUMS.
          If the bytes are not those of the receipts the reading tool is not started.  If the reading tool refuses, or an
          arm is technical, that is the result: it is packed and named by its code.
It computes no value of its own and judges nothing.  Screens show counts, codes and sha256 only.  It never cancels a job
and never submits twice by itself.
"""
import argparse
import gzip
import hashlib
import importlib
import io
import json
import os
from pathlib import Path
import re
import resource
import shlex
import shutil
import stat
import subprocess
import sys
import tarfile
import threading
import time
import zlib
from concurrent.futures import ThreadPoolExecutor

TOOL = "d3read/1 (2026-12-23)"
HEADER = ["DEVELOPMENT_DATA_ONLY", "PRECAL_MAP", "NOT_A_VERDICT"]
NAME = "보정 전 탐색 — 미보정 · 개발 자료 · 판정 아님"
MAP_ID = "precal-map-1104"
LABEL_LINE = " ".join(HEADER) + " · " + NAME + " · " + MAP_ID
ME = Path(__file__).resolve()
HERE = ME.parent
BUNDLE = HERE / "bundle"
RUNS = HERE / "runs"
READ_TOOL = "scripts/mixer_precal_map_readout.py"
JOB_NAME = "mxd3read"
PARTITION = "cpu"
QOS = "cpu-60"
CAP = 60
CPUS = 2
WALL = "0-03:00:00"
WALL_S = 3 * 3600
PACK_MARGIN_S = 600
NEED_BYTES = 1024 ** 3
SBATCH_TIMEOUT_S = 3600
ARMS = ("U", "C")
TERMINAL = {"COMPLETED", "FAILED", "CANCELLED", "TIMEOUT", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED", "BOOT_FAIL", "DEADLINE"}
#  E0 찾기 = 혼합지수 블록 (mixer_b2_mixing.py) 과 같은 깊이 · 같은 건너뛸 이름 + 이 블록 자신의 폴더
E0_MAXDEPTH = 9
E0_PRUNE = {"arms", "post", "restart", "logs", "lib", "assets", "control", "evidence", "observer", "runs", "stage",
            "conda-meta", "node_modules", "site-packages", "__pycache__", "miniconda3", "anaconda3", "miniforge3",
            "mambaforge", "pkgs", "envs"}
E0_PRUNE_PREFIX = (".", "post", "restart", "collection_", "smoke_", "mixer_b2_readout_", "mixer_b2_mixing_",
                   "mixer_d3_r1b3_readout_")
HOME = (os.environ.get("HOME") or "").rstrip("/")
HOMES = sorted({h for h in (HOME, os.path.realpath(HOME).rstrip("/") if HOME else "") if h}, key=len, reverse=True)


class Refuse(Exception):
    """A stop with a code.  The text never carries a value of the runs."""

    def __init__(self, text, code):
        Exception.__init__(self, text)
        self.code = code


# ───────────────────────── 작은 것들 ─────────────────────────
def say(text=""):
    sys.stdout.flush()
    sys.stdout.buffer.write((text + "\n").encode("utf-8", "replace"))
    sys.stdout.buffer.flush()


def sha_b(data):
    return hashlib.sha256(data).hexdigest()


def digest_file(p, kind="sha256"):
    h = hashlib.new(kind)
    with open(str(p), "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def plain_size(p):
    """Size of a regular file; None when it is missing, a link, a folder or a device."""
    try:
        st = os.lstat(str(p))
    except OSError:
        return None
    return st.st_size if stat.S_ISREG(st.st_mode) else None


def plain_dir(p):
    try:
        return stat.S_ISDIR(os.lstat(str(p)).st_mode)
    except OSError:
        return False


def stamp(p):
    st = os.lstat(str(p))
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def read_json(p):
    return json.loads(Path(p).read_bytes().decode("utf-8"))


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1, allow_nan=False) + "\n"


def show(p):
    s = str(p)
    for h in HOMES:
        if s == h or s.startswith(h + "/"):
            return "~" + s[len(h):]
    return s


def mask(text):
    """Home path (both spellings) and account name out of a text."""
    s = str(text)
    for h in HOMES:
        s = s.replace(h, "~")
    for user in sorted({os.environ.get("USER") or "", os.environ.get("LOGNAME") or ""}, key=len, reverse=True):
        if len(user) >= 3:
            s = re.sub(r"(^|[^A-Za-z0-9_])%s(?=[^A-Za-z0-9_]|$)" % re.escape(user), r"\1<account>", s)
        elif user:
            s = re.sub(r"(?<=/)%s(?=/|$)" % re.escape(user), "<account>", s)
    return s


def some(names, n=3):
    names = list(names)
    return ", ".join(names[:n]) + (" … %d 개" % len(names) if len(names) > n else "")


# ───────────────────────── 꾸러미 (블록이 푼 파일) ─────────────────────────
def load_bundle():
    """(pins, {path: sha256}, problems) — bundle/ holds exactly the files of bundle.md5, and pins.json names the same bytes."""
    want, have = {}, set()
    try:
        for line in (HERE / "bundle.md5").read_text(encoding="ascii").splitlines():
            h, rel = line.split("  ", 1)
            want[rel] = h
        for d, dirs, files in os.walk(str(BUNDLE)):
            have |= {(Path(d) / n).relative_to(BUNDLE).as_posix() for n in files}
            have |= {(Path(d) / n).relative_to(BUNDLE).as_posix() for n in dirs if (Path(d) / n).is_symlink()}
        extra = sorted(have - set(want))
        if extra:
            return None, {}, [("bundle", "블록이 풀지 않은 파일이 bundle 에 있다: %s — 치운 뒤 다시" % some(extra))]
        bad = [rel for rel in sorted(want) if plain_size(BUNDLE / rel) is None or not digest_file(BUNDLE / rel, "md5") == want[rel]]
        if bad or not want:
            raise Refuse("꾸러미 파일이 없거나 블록이 푼 것과 다르다: " + some(bad), "bundle")
        pins = read_json(BUNDLE / "pins.json")
        shas = {rel: digest_file(BUNDLE / rel) for rel in sorted(want)}
        if not {k: v for k, v in shas.items() if not k == "pins.json"} == pins["payload"]:
            raise Refuse("꾸러미 파일의 sha256 이 pins.json 과 다르다", "bundle")
        if not (pins["header"] == HEADER and pins["name"] == NAME and pins["map_id"] == MAP_ID):
            raise Refuse("pins.json 의 표지가 다르다", "bundle")
        return pins, shas, []
    except Refuse as exc:
        return None, {}, [(exc.code, str(exc) + " — 블록을 다시 붙인다")]
    except (OSError, ValueError, KeyError) as exc:
        return None, {}, [("bundle", "꾸러미를 읽을 수 없다 (%s) — 블록을 다시 붙인다" % type(exc).__name__)]


def dump_list(arm):
    """The shipped receipt of one arm: [(step, name, bytes, sha256)] in step order."""
    rows = []
    for line in (BUNDLE / "receipts" / arm / "post_manifest.tsv").read_text(encoding="ascii").splitlines()[1:]:
        name, size, sha = line.split("\t")
        rows.append((int(name[4:-9]), name, int(size), sha))
    return sorted(rows)


def used_steps(pins):
    b = pins["frames"]["bin1"]
    return [pins["frames"]["t0_step"]] + list(range(b["first"], b["last"] + 1, b["spacing"]))


# ───────────────────────── 두 팔 폴더 ─────────────────────────
def case_dir(pins, arm):
    return Path(HOME) / pins["root"] / "cases" / pins["arms"][arm]["case"]


def inspect_arm(pins, arm):
    """(facts, problems): small files by sha256, dumps by name, kind and size.  Reads only."""
    e, other = pins["arms"][arm], pins["arms"]["C" if arm == "U" else "U"]
    d, problems = case_dir(pins, arm), []
    facts = dict(dir=d, files={}, dumps_ok=0, dumps=0, bytes=0)
    if not plain_dir(d) or not plain_dir(d / "post"):
        return facts, [("case_missing", "%s: 폴더가 없거나 링크다 (%s · 그 안의 post)" % (e["case"], show(d)))]
    swapped, bad = [], []
    for rel, want in e["files"].items():
        got = digest_file(d / rel) if plain_size(d / rel) is not None else None
        facts["files"][rel] = got
        if not got == want:
            (swapped if got is not None and got == other["files"][rel] else bad).append(rel)
    if swapped:
        problems.append(("arm_swapped", "%s 폴더에 %s 의 파일이 있다 (U · C 가 바뀜): %s" % (e["case"], other["case"], some(swapped, 6))))
    if bad:
        problems.append(("case_files", "%s: 회수 영수증과 다르거나 없다: %s" % (e["case"], some(bad, 6))))
    want = {name: size for _, name, size, _ in dump_list(arm)}
    have = {x.name for x in os.scandir(str(d / "post"))}
    missing, extra = sorted(set(want) - have), sorted(have - set(want))
    kind, size = [], []
    for name in sorted(set(want) & have):
        n = plain_size(d / "post" / name)
        if n is None:
            kind.append(name)
        elif not n == want[name]:
            size.append(name)
        else:
            facts["dumps_ok"] += 1
    facts.update(dumps=len(want), bytes=sum(want.values()))
    for code, names, what in (("frame_missing", missing, "영수증에 있는 덤프가 없다"), ("frame_extra", extra, "영수증에 없는 파일이 post 에 있다"),
                              ("frame_kind", kind, "보통 파일이 아닌 덤프"), ("frame_size", size, "크기가 영수증과 다른 덤프")):
        if names:
            problems.append((code, "%s: %s — %d 개 (%s)" % (e["case"], what, len(names), some(names))))
    return facts, problems


# ───────────────────────── E0 기준 (혼합지수 블록과 같은 법) ─────────────────────────
def e0_walk(e0, top):
    top = Path(top).resolve()
    base = len(top.parts)
    folders, archives = [], []
    for dirpath, dirnames, filenames in os.walk(str(top)):
        d = Path(dirpath)
        if "in.mixer" in filenames and plain_size(d / "in.mixer") == e0["sizes"]["in.mixer"]:
            folders.append(d)
        if e0["archive_name"] in filenames and plain_size(d / e0["archive_name"]) == e0["archive_bytes"]:
            archives.append(d / e0["archive_name"])
        keep = []
        if len(d.parts) - base < E0_MAXDEPTH:
            keep = [n for n in dirnames if not (n in E0_PRUNE or n.startswith(E0_PRUNE_PREFIX) or (d / n).is_symlink())]
        dirnames[:] = sorted(keep)
    return sorted(folders), sorted(archives)


def e0_folder_ok(e0, d):
    return all(plain_size(Path(d) / rel) == e0["sizes"][rel] and digest_file(Path(d) / rel) == sha for rel, sha in e0["files"].items())


def locate_e0(e0, top):
    """A folder with the four recorded E0 files, else the full archive of the recorded size, else nothing."""
    folders, archives = e0_walk(e0, top)
    good = [d for d in folders if e0_folder_ok(e0, d)]
    if good:
        return dict(source="folder", folder=good[0], count=len(good), archives=archives)
    if archives:
        return dict(source="archive", folder=None, count=0, archives=archives)
    return dict(source="missing", folder=None, count=0, archives=[])


class HashReader(io.RawIOBase):
    """sha256 of the archive bytes while they are unpacked."""

    def __init__(self, f):
        io.RawIOBase.__init__(self)
        self.f, self.h = f, hashlib.sha256()

    def readable(self):
        return True

    def readinto(self, b):
        data = self.f.read(len(b))
        b[:len(data)] = data
        self.h.update(data)
        return len(data)


def copy_stream(src, dst):
    """Copy to a new file and push it to the disk; wait_steady compares the copy with the record afterwards."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(str(dst), "xb") as g:
        shutil.copyfileobj(src, g, 1 << 20)
        g.flush()
        os.fsync(g.fileno())


def e0_from_archive(e0, path, dst):
    want = {e0["archive_prefix"] + rel: rel for rel in e0["files"]}
    got = set()
    with open(str(path), "rb") as raw:
        hr = HashReader(raw)
        try:
            with gzip.GzipFile(fileobj=io.BufferedReader(hr, 1 << 20), mode="rb") as gz:
                with tarfile.open(fileobj=gz, mode="r|") as tar:
                    for m in tar:
                        rel = want.get(m.name)
                        if rel is None:
                            continue
                        if rel in got or not m.isfile():
                            raise Refuse("E0 묶음의 파일이 둘이거나 보통 파일이 아니다: " + rel, "e0_archive")
                        copy_stream(tar.extractfile(m), dst / rel)
                        got.add(rel)
        except (tarfile.TarError, EOFError, OSError, zlib.error) as exc:
            raise Refuse("E0 묶음을 읽을 수 없다 (%s)" % type(exc).__name__, "e0_archive")
        while hr.read(1 << 20):
            pass
    if not (hr.h.hexdigest() == e0["archive_sha256"] and got == set(want.values())):
        raise Refuse("E0 묶음이 수령 기록과 다르다", "e0_archive")


def wait_steady(items, sleep=time.sleep, pause=1.0, rounds=60):
    """The observer refuses a file whose times change while it reads it, and the shared file system may correct the times of
    a fresh copy a moment later (seen once: job 402169, one arm of the B2 mixing block).  Read the copies back until two
    rounds in a row see the same times."""
    last = None
    for _ in range(rounds):
        now = []
        for p, sha in items:
            a = stamp(p)
            if not digest_file(p) == sha:
                raise Refuse("E0 사본이 수령 기록과 다르다: " + Path(p).name, "e0_file")
            now.append((a, stamp(p)))
        if now == last and all(a == b for a, b in now):
            return
        last = now
        sleep(pause)
    raise Refuse("E0 사본의 파일 시각이 멈추지 않는다", "e0_file")


def stage_e0(e0, found, stage):
    """Copy the four E0 files into the run folder and return that folder."""
    final = stage / "E0" / e0["case"]
    if found["source"] == "folder":
        for rel, size in e0["sizes"].items():
            src = Path(found["folder"]) / rel
            if not plain_size(src) == size:
                raise Refuse("E0 파일이 없거나 크기가 다르다: " + rel, "e0_file")
            with open(str(src), "rb") as f:
                copy_stream(f, final / rel)
    else:
        last = Refuse("E0 묶음이 없다", "e0_missing")
        for i, cand in enumerate(found["archives"]):
            tmp = stage / "E0" / ("try%d" % i)
            try:
                e0_from_archive(e0, Path(cand), tmp / e0["case"])
            except Refuse as exc:
                last = exc
                shutil.rmtree(str(tmp), ignore_errors=True)
                continue
            os.rename(str(tmp / e0["case"]), str(final))
            last = None
            break
        if last is not None:
            raise last
    wait_steady([(final / rel, sha) for rel, sha in e0["files"].items()])
    return final


# ───────────────────────── 파이썬 · 큐 · 공간 ─────────────────────────
def versions():
    out = dict(python=sys.version.split()[0])
    for name in ("numpy", "scipy"):
        try:
            out[name] = getattr(importlib.import_module(name), "__version__", "unknown")
        except ImportError:
            out[name] = None
    return out


def one_thread_env():
    return dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")


def run_cmd(argv, timeout=120, env=None):
    r = subprocess.run([str(a) for a in argv], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                       timeout=timeout, env=env)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def queue_rows():
    user = os.environ.get("USER") or ""
    last = "USER 가 비어 있다"
    for i in range(3 if user else 0):
        try:
            rc, out, err = run_cmd(["squeue", "-h", "-u", user, "-o", "%i|%j|%T|%C|%q|%P|%M|%L"], 60)
        except (OSError, subprocess.SubprocessError) as exc:
            last = type(exc).__name__
        else:
            rows = [[x.strip() for x in ln.split("|")] for ln in out.splitlines() if ln.strip()]
            if rc == 0 and all(len(c) == 8 and c[3].isdigit() for c in rows):
                return [dict(id=c[0], name=c[1], state=c[2], cpus=int(c[3]), qos=c[4]) for c in rows]
            last = "답을 읽을 수 없다 (rc %d)" % rc
        if i < 2:
            time.sleep(2)
    raise Refuse("squeue 를 읽지 못했다 — 빈 큐로 보지 않는다 (%s)" % last, "squeue")


def disk_problem(free):
    return [] if free >= NEED_BYTES else [("disk", "남은 공간 %d MB < %d MB" % (free // 1024 ** 2, NEED_BYTES // 1024 ** 2))]


def run_numbers():
    names = [p.name for p in RUNS.iterdir()] if RUNS.is_dir() else []
    return sorted(int(n[5:]) for n in names if re.fullmatch(r"read_[1-9][0-9]*", n))


# ───────────────────────── check · start ─────────────────────────
def gather(again=False, quiet=False):
    """Everything check and start look at.  Returns (found E0, problems, the CHECK_OK line); writes nothing."""
    line = (lambda text: None) if quiet else say
    pins, shas, problems = load_bundle()
    if problems:
        return None, problems, ""
    line("[d3read] %s · bundle=%s" % (TOOL, pins["bundle"]))
    say("확인하는 중 — 집 폴더에서 E0 를 찾느라 몇 분 걸릴 수 있다")
    env = versions()
    have = bool(env["numpy"]) and bool(env["scipy"])
    observer = "-"
    if not have:
        problems.append(("env", "이 파이썬에 numpy · scipy 가 없다 (conda 환경 myenv 또는 D3READ_PY)"))
    else:
        try:
            rc, out, err = run_cmd([sys.executable, "-I", "-B", "-X", "utf8", BUNDLE / READ_TOOL, "check-observer", "--observer",
                                    BUNDLE / "scripts"], 600, one_thread_env())
        except (OSError, subprocess.SubprocessError) as exc:
            rc = type(exc).__name__
        observer = "ok" if rc == 0 else "refused"
        if not rc == 0:
            problems.append(("observer", "판독 도구가 관측기 아홉 모듈을 읽지 못한다 (rc %s)" % rc))
    line("CHECK_TOOLS bundle=ok files=%d observer=%s" % (len(shas), observer))
    dumps_ok = 0
    for arm in ARMS:
        facts, bad = inspect_arm(pins, arm)
        problems += bad
        dumps_ok += facts["dumps_ok"]
        e = pins["arms"][arm]
        same = {rel: "ok" if facts["files"].get(rel) == sha else "differs" for rel, sha in e["files"].items()}
        line("CHECK_ARM %s job=%s dumps=%d/%d deck=%s meta=%s log=%s job_end=%s gb=%d" % (
            e["case"], e["job"], facts["dumps_ok"], pins["frames"]["count"], same["in.mixer"], same["deck_meta.json"], same["log.liggghts"],
            same["job_end.json"], facts["bytes"] // 10 ** 9))
    found = locate_e0(pins["e0"], Path(HOME))
    line("CHECK_E0 source=%s folders=%d archives=%d case=%s job=%s" % (
        found["source"], found["count"], len(found["archives"]), pins["e0"]["case"], pins["e0"]["job"]))
    if found["source"] == "missing":
        problems.append(("e0_missing", "E0 기준 (%s · 잡 %s) 을 집 폴더에서 못 찾았다 — 기록과 같은 네 파일 폴더도, 기록과 같은 크기의 %s 도 없다" % (
            pins["e0"]["case"], pins["e0"]["job"], pins["e0"]["archive_name"])))
    line("CHECK_ENV python=ok numpy=%s scipy=%s" % ("ok" if env["numpy"] else "missing", "ok" if env["scipy"] else "missing"))
    bad_env = sorted(k for k in os.environ if k.startswith("SBATCH_"))
    if bad_env:
        problems.append(("scheduler_env", "요청을 바꾸는 변수가 있다: %s — unset 한 뒤 다시" % some(bad_env)))
    try:
        rows = queue_rows()
        same_name = [r for r in rows if r["name"] == JOB_NAME]
        used = sum(r["cpus"] for r in rows if r["qos"] in (QOS, "") and r["state"] not in TERMINAL)
        line("CHECK_QUEUE same_name=%d cpu60_used=%d new=%d cap=%d" % (len(same_name), used, CPUS, CAP))
        if same_name:
            problems.append(("same_name", "이름이 %s 인 잡이 큐에 있다 — 끝날 때까지 기다린다" % JOB_NAME))
        if used + CPUS > CAP:
            problems.append(("capacity", "cpu-60 에서 이미 %d 코어 · %d 를 더하면 %d 를 넘는다 — 자리가 나면 다시" % (used, CPUS, CAP)))
    except Refuse as exc:
        problems.append((exc.code, str(exc)))
    v = os.statvfs(str(HERE))
    line("CHECK_DISK free_gb=%d need_gb=%d" % (v.f_bavail * v.f_frsize // 1024 ** 3, NEED_BYTES // 1024 ** 3))
    problems += disk_problem(v.f_bavail * v.f_frsize)
    nums = run_numbers()
    line("CHECK_RUNS used_names=%s" % (",".join("read_%d" % n for n in nums) or "-"))
    if nums and not again:
        problems.append(("previous_run", "read_%d 이 이미 있다 — status · show 로 본다.  새로 읽으려면 start --again (앞 폴더는 그대로 둔다)" % nums[-1]))
    return found, problems, "CHECK_OK arms=%d dumps=%d e0=%s" % (len(ARMS), dumps_ok, found["source"])


def stop(problems):
    for code, text in problems:
        say("⛔ [%s] %s" % (code, text))
    codes = []
    for code, _ in problems:
        if code not in codes:
            codes.append(code)
    say("STOP codes=" + ",".join(codes))
    return 2


def cmd_check(args):
    say(LABEL_LINE)
    found, problems, ok_line = gather()
    if problems:
        return stop(problems)
    say("다음 = bash %s/d3read.sh start   (잡 하나를 낸다)" % show(HERE))
    say(ok_line)
    return 0


def job_script(run):
    q = shlex.quote
    return "\n".join([
        "#" + chr(33) + "/bin/bash",
        "# written by d3read.py (%s) - one readout job, do not edit" % TOOL,
        "set -u",
        "umask 077",
        "cd -- " + q(str(run)) + " || exit 2",
        "export HOME=" + q(HOME),
        "export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1",
        "exec " + q(sys.executable) + " -I -B -X utf8 " + q(str(ME)) + " job --run-dir " + q(str(run)),
    ]) + "\n"


def cmd_start(args):
    say(LABEL_LINE)
    found, problems, ok_line = gather(again=args.again, quiet=True)
    if problems:
        return stop(problems)
    say(ok_line)
    nums = run_numbers()
    run = RUNS / ("read_%d" % (nums[-1] + 1 if nums else 1))
    RUNS.mkdir(exist_ok=True)
    try:
        run.mkdir()
    except FileExistsError:
        return stop([("previous_run", "%s 이 방금 생겼다 — 다른 start 가 돌고 있는지 본다" % run.name)])
    plan = dict(header=HEADER, schema="d3read_plan/1", tool=TOOL, tool_sha256=digest_file(ME), bundle_md5_sha256=digest_file(HERE / "bundle.md5"),
                run=run.name, earlier_runs=nums, created_unix=time.time(),
                e0=dict(source=found["source"], folder=str(found["folder"]) if found["folder"] is not None else None,
                        archives=[str(p) for p in found["archives"]]))
    (run / "plan.json").write_text(dumps(plan), encoding="utf-8")
    (run / "job.sh").write_text(job_script(run), encoding="utf-8")
    argv = ["sbatch", "--parsable", "--no-requeue", "--partition=" + PARTITION, "--qos=" + QOS, "--nodes=1", "--ntasks=1",
            "--cpus-per-task=%d" % CPUS, "--time=" + WALL, "--job-name=" + JOB_NAME, "--chdir=" + str(run),
            "--output=" + str(run / "slurm.out"), "--error=" + str(run / "slurm.err"), str(run / "job.sh")]
    try:
        rc, out, err = run_cmd(argv, SBATCH_TIMEOUT_S)
    except (OSError, subprocess.SubprocessError) as exc:
        rc, out, err = None, "", type(exc).__name__
    m = re.fullmatch(r"([0-9]+)(;[\w.-]+)?", out.strip())
    if not (rc == 0 and m):
        (run / "sbatch.reply").write_text("rc %s\n%s\n%s\n" % (rc, out, err), encoding="utf-8")
        return stop([("sbatch", "sbatch 가 거절했거나 답이 분명하지 않다 (rc %s) — 다시 내지 않는다.  squeue 와 %s 를 본다" % (
            rc, show(run / "sbatch.reply")))])
    (run / "start.json").write_text(dumps(dict(header=HEADER, job_id=m.group(1), run=run.name, submitted_unix=time.time(),
                                              request=argv[1:10])), encoding="utf-8")
    say("START_OK job=%s run=%s" % (m.group(1), show(run)))
    say("다음 = bash %s/d3read.sh status   ·   끝나면 bash %s/d3read.sh show" % (show(HERE), show(HERE)))
    return 0


# ───────────────────────── status · show ─────────────────────────
def latest_run():
    nums = run_numbers()
    return RUNS / ("read_%d" % nums[-1]) if nums else None


def job_state(jid):
    for argv, pick in ((["sacct", "-n", "-P", "-j", jid, "--format=JobIDRaw,State,ExitCode,Elapsed,Start,End"], "sacct"),
                       (["squeue", "-h", "-j", jid, "-o", "%T"], "squeue")):
        try:
            rc, out, err = run_cmd(argv, 60)
        except (OSError, subprocess.SubprocessError):
            continue
        for ln in out.splitlines() if rc == 0 else []:
            c = ln.split("|")
            if pick == "squeue" and ln.strip():
                return ln.split()[0], "-"
            if pick == "sacct" and c[0] == jid and len(c) >= 3 and c[1].split():
                return c[1].split()[0].rstrip("+"), c[2]
    return "UNKNOWN", "-"


def cmd_status(args):
    say(LABEL_LINE)
    run = latest_run()
    if run is None:
        say("STATUS no read started")
        return 0
    if not (run / "start.json").is_file():
        say("STATUS run=%s not submitted (sbatch.reply 를 본다)" % show(run))
        return 0
    jid = read_json(run / "start.json")["job_id"]
    state, code = job_state(jid)
    try:
        p = read_json(run / "progress.json")
    except (OSError, ValueError):
        p = dict(stage="-", done=0, total=0)
    say("STATUS job=%s state=%s exit=%s stage=%s dumps=%d/%d outputs=%s run=%s" % (
        jid, state, code, p["stage"], p["done"], p["total"], "yes" if (run / "out.tgz").is_file() else "no", show(run)))
    return 0


def result_lines(run):
    rec = read_json(run / "out" / "receipt.json")
    yes = {True: "same", False: "differ", None: "-"}
    lines = ["READ status=%s codes=%s" % (rec["status"], ",".join(rec["codes"]) or "-")]
    if rec["status"] == "NOT_READ" and not rec["codes"] == ["job_error"]:
        lines += ["⛔ " + r for r in rec["reasons"]]
    for arm in ARMS:
        e = rec["arms"].get(arm)
        if e is None:
            continue
        fr, used = e.get("frames") or {}, e.get("used") or {}
        lines.append("READ_ARM %s job=%s dumps=%s/%s receipts=%s status=%s codes=%s used=%s used_receipts=%s" % (
            e["case"], e["job"], fr.get("same_count", "-"), fr.get("count", "-"), yes[fr.get("same_as_receipt")], e["read_status"] or "-",
            ",".join(e["read_codes"]) or "-", used.get("count", "-"), yes[used.get("same_as_receipt")]))
    if rec["e0"]:
        lines.append("READ_E0 source=%s receipts=%s" % (rec["e0"]["source"], yes[rec["e0"]["same_as_receipt"]]))
    for ln in (run / "out" / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if not ln.startswith("#"):
            lines.append("SHA256 " + ln)
    if (run / "out.tgz").is_file():
        lines.append("OUT_TGZ %s  %s" % (digest_file(run / "out.tgz"), show(run / "out.tgz")))
    return lines


def cmd_show(args):
    say(LABEL_LINE)
    run = latest_run()
    if run is None or not (run / "out.tgz").is_file():
        jid = read_json(run / "start.json")["job_id"] if run is not None and (run / "start.json").is_file() else None
        say("SHOW nothing finished yet (%s)" % ("job %s state=%s · 끝났는데도 이 줄이면 %s 의 slurm.out · slurm.err 를 세션에 준다" % (
            jid, job_state(jid)[0], show(run)) if jid else "start 를 먼저"))
        return 2
    for ln in result_lines(run):
        say(ln)
    say("가져올 것 = 위 out.tgz 하나 (값은 올린 뒤에 처음 연다)")
    return 0


# ───────────────────────── 잡 안 ─────────────────────────
class Progress:
    def __init__(self, run, total):
        self.path, self.lock = run / "progress.json", threading.Lock()
        self.stage, self.done, self.total, self.last = "start", 0, total, 0.0
        self.put(True)

    def put(self, now=False):
        if now or time.time() - self.last > 2:
            self.last = time.time()
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(dict(stage=self.stage, done=self.done, total=self.total)) + "\n", encoding="ascii")
            os.replace(str(tmp), str(self.path))

    def to(self, stage):
        with self.lock:
            self.stage = stage
            self.put(True)

    def tick(self):
        with self.lock:
            self.done += 1
            self.put()


def hash_dumps(folder, rows, pool, prog):
    """[(bytes, sha256)] of the dumps on disk, in the order of rows; (None, None) for a file that cannot be read."""
    def one(row):
        try:
            got = os.lstat(str(folder / row[1])).st_size, digest_file(folder / row[1])
        except OSError:
            got = None, None
        prog.tick()
        return got
    return list(pool.map(one, rows))


def read_limit(pins, elapsed_s):
    """Seconds the reading tool may take: its own limit, or what is left of the job after keeping time to pack."""
    return max(1, min(pins["limits"]["read_timeout_s"], WALL_S - PACK_MARGIN_S - elapsed_s))


def run_read_tool(pins, run, e0_dir, limit_s):
    """scripts/mixer_precal_map_readout.py read — as it is, one process, one thread.  Returns the facts of the call."""
    out = run / "out" / "readout.json"
    argv = [sys.executable, "-I", "-B", "-X", "utf8", str(BUNDLE / READ_TOOL), "read", "--pair", pins["pair"],
            "--observer", str(BUNDLE / "scripts"), "--u", str(case_dir(pins, "U")), "--c", str(case_dir(pins, "C")),
            "--reference", str(e0_dir), "--n0", str(BUNDLE / pins["n0"]["path"]), "--cells", str(BUNDLE / pins["cells"]["path"]),
            "--out", str(out)]
    t = time.time()
    with open(str(run / "read.out"), "wb") as fo, open(str(run / "read.err"), "wb") as fe:
        p = subprocess.Popen(argv, stdout=fo, stderr=fe, stdin=subprocess.DEVNULL, cwd=str(run), env=one_thread_env())
        try:
            rc = p.wait(timeout=limit_s)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            rc = None
    seconds = time.time() - t
    text = {k: mask((run / ("read." + k)).read_bytes().decode("utf-8", "replace")) for k in ("out", "err")}
    call = dict(command="read --pair %s" % pins["pair"], rc=rc, screen=text["out"].splitlines()[:40], stderr_tail=text["err"][-2000:],
                out_sha256=digest_file(out) if out.is_file() else None)
    return call, seconds


def read_outcome(run, call):
    """(status, codes, result or None) of the reading tool as it ended.  Nothing is repaired or read again."""
    out = run / "out" / "readout.json"
    if call["rc"] is None:
        return "READ_FAILED", ["read_timeout"], None
    if out.is_file():
        try:
            d = read_json(out)
            ok = d["header"] == HEADER and list(d)[0] == "header" and type(d["codes"]) is list and set(d["arms"]) == set(ARMS)
            ok = ok and (call["rc"] == 0) == (d["status"] == "OK") and call["rc"] in (0, 2)
            said = [ln[11:] for ln in call["screen"] if ln.startswith("out_sha256=")]
            if ok and said in ([], [call["out_sha256"]]):
                return str(d["status"]), [str(c) for c in d["codes"]], d
        except (ValueError, KeyError, TypeError, IndexError):
            pass
        return "READ_FAILED", ["read_output"], None
    if call["rc"] == 2:                                  # 짝을 읽기 전 거부 — 도구는 화면에 {status, code, reason} 만 남긴다
        try:
            d = json.loads("\n".join(call["screen"][1:]))
            if d["status"] == "REFUSED":
                return "REFUSED", [str(d["code"])], None
        except (ValueError, KeyError, TypeError):
            pass
    return "READ_FAILED", ["read_crashed"], None


def used_facts(pins, arm, blk, rows):
    """The dumps, deck, metadata, log and E0 files the reading tool says it used, against the receipts."""
    if blk.get("status") == "OK":
        prov = blk["provenance"]
        frames, inputs = prov["frames"], prov["inputs"]
        want = {step: sha for step, _, _, sha in rows}
        steps = used_steps(pins)
        digest = sha_b("".join("%d %s\n" % (s, want[s]) for s in steps).encode("ascii"))
        expect = {"run/post/mix_%d.liggghts" % s: want[s] for s in steps}
        expect.update({"run/" + f: pins["arms"][arm]["files"][f] for f in ("in.mixer", "deck_meta.json", "log.liggghts")})
        expect.update({"e0/" + rel: sha for rel, sha in pins["e0"]["files"].items()})
        same = frames["count"] == len(steps) and frames["step_sha256_list_digest"] == digest and inputs == expect
        return dict(count=frames["count"], first_step=frames["first_step"], last_step=frames["last_step"],
                    digest=frames["step_sha256_list_digest"], same_as_receipt=same)
    return None


def write_dump_list(run, arm, rows, seen, inputs):
    lines = ["# " + LABEL_LINE, "\t".join(("name", "bytes", "sha256", "same_as_receipt", "read_by_tool"))]
    for (step, name, size, sha), (n, got) in zip(rows, seen):
        lines.append("\t".join((name, str(n), str(got), "yes" if (n, got) == (size, sha) else "no",
                                "yes" if "run/post/" + name in inputs else "no")))
    (run / "out" / ("frames_%s.tsv" % arm)).write_text("\n".join(lines) + "\n", encoding="utf-8")


def pack(run, rec):
    """Mask, receipt, SHA256SUMS, out.tgz — in that order."""
    out = run / "out"
    for p in sorted(out.iterdir()):
        raw = p.read_bytes()
        clean = mask(raw.decode("utf-8", "replace")).encode("utf-8")
        if not clean == raw:
            rec["masked"].append(dict(file=p.name, sha256_original=sha_b(raw), sha256_packed=sha_b(clean)))
            p.write_bytes(clean)
    (out / "receipt.json").write_text(mask(dumps(rec)), encoding="utf-8")
    names = sorted(p.name for p in out.iterdir())
    (out / "SHA256SUMS").write_text("".join(["# " + LABEL_LINE + "\n"] + ["%s  %s\n" % (digest_file(out / n), n) for n in names]),
                                    encoding="utf-8")
    tmp = run / "out.tgz.part"
    with open(str(tmp), "wb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as t:
                for n in names + ["SHA256SUMS"]:
                    data = (out / n).read_bytes()
                    ti = tarfile.TarInfo("out/" + n)
                    ti.size, ti.mode, ti.mtime = len(data), 0o644, 0
                    t.addfile(ti, io.BytesIO(data))
    os.replace(str(tmp), str(run / "out.tgz"))


def job_body(run, plan, rec, cpus):
    """The work of the job.  Fills rec; raises Refuse when the reading tool must not be started."""
    pins, shas, problems = load_bundle()
    rec["tools"] = {"d3read.py": digest_file(ME), "d3read.sh": digest_file(HERE / "d3read.sh")}
    rec["tools"].update({"bundle/" + k: v for k, v in shas.items()})
    if problems or not (plan["tool_sha256"] == rec["tools"]["d3read.py"] and plan["bundle_md5_sha256"] == digest_file(HERE / "bundle.md5")):
        raise Refuse((problems or [("", "start 뒤에 도구나 꾸러미가 바뀌었다")])[0][1], "bundle")
    rec.update(bundle=pins["bundle"], pair=pins["pair"], plan=pins["plan"], records=pins["records"],
               n0=dict(case=pins["n0"]["case"], job=pins["n0"]["job"], path=pins["n0"]["path"], sha256=shas[pins["n0"]["path"]]),
               cells=dict(path=pins["cells"]["path"], sha256=shas[pins["cells"]["path"]]))
    t = time.time()
    rows = {arm: dump_list(arm) for arm in ARMS}
    prog = Progress(run, sum(len(r) for r in rows.values()))
    prog.to("files")
    found_bad = []
    for arm in ARMS:
        facts, bad = inspect_arm(pins, arm)
        e = pins["arms"][arm]
        rec["arms"][arm] = dict(case=e["case"], job=e["job"], files=facts["files"], frames=None, used=None, read_status=None, read_codes=[])
        found_bad += bad
    if found_bad:
        raise_all(found_bad)
    prog.to("sha256")
    seen = {}
    with ThreadPoolExecutor(max_workers=max(1, cpus)) as pool:
        for arm in ARMS:
            seen[arm] = hash_dumps(case_dir(pins, arm) / "post", rows[arm], pool, prog)
            differ = [r[1] for r, s in zip(rows[arm], seen[arm]) if not s == (r[2], r[3])]
            rec["arms"][arm]["frames"] = dict(count=len(rows[arm]), same_count=len(rows[arm]) - len(differ), bytes=sum(r[2] for r in rows[arm]),
                                              receipt_sha256=shas["receipts/%s/post_manifest.tsv" % arm], same_as_receipt=not differ,
                                              differ=differ[:20])
            write_dump_list(run, arm, rows[arm], seen[arm], {})
            if differ:
                found_bad.append(("dump_sha256", "%s: sha256 이 영수증과 다른 덤프 %d 장 (%s)" % (rec["arms"][arm]["case"], len(differ), some(differ))))
    rec["job"]["verify_s"] = round(time.time() - t, 1)
    if found_bad:
        raise_all(found_bad)
    prog.to("e0")
    e0_dir = stage_e0(pins["e0"], plan["e0"], run / "stage")
    rec["e0"] = dict(case=pins["e0"]["case"], job=pins["e0"]["job"], source=plan["e0"]["source"],
                     files={rel: digest_file(e0_dir / rel) for rel in pins["e0"]["files"]})
    rec["e0"]["same_as_receipt"] = rec["e0"]["files"] == pins["e0"]["files"]
    prog.to("read")
    call, seconds = run_read_tool(pins, run, e0_dir, read_limit(pins, time.time() - rec["job"]["started_unix"]))
    rec["read_tool"] = call
    rec["job"].update(read_s=round(seconds, 1), read_peak_rss_mb=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024)
    rec["status"], rec["codes"], result = read_outcome(run, call)
    if result is not None:
        for arm in ARMS:
            blk = result["arms"][arm]
            a = rec["arms"][arm]
            a.update(read_status=blk["status"], read_codes=[str(c) for c in blk["codes"]], used=used_facts(pins, arm, blk, rows[arm]))
            if a["used"] is not None and not a["used"]["same_as_receipt"]:
                rec.update(status="READ_FAILED", codes=[c for c in rec["codes"] if not c == "used_files"] + ["used_files"])
            write_dump_list(run, arm, rows[arm], seen[arm], (blk.get("provenance") or {}).get("inputs") or {})
    after = load_bundle()
    if after[2] or not after[1] == shas:
        rec.update(status="READ_FAILED", codes=rec["codes"] + ["bundle_changed"])
    prog.to("pack")


def raise_all(problems):
    exc = Refuse(" / ".join(text for _, text in problems), problems[0][0])
    exc.codes = []
    for code, _ in problems:
        if code not in exc.codes:
            exc.codes.append(code)
    raise exc


def cmd_job(args):
    jid = os.environ.get("SLURM_JOB_ID") or ""
    run = Path(args.run_dir or "/nonexistent")
    if not (jid.isdigit() and (run / "plan.json").is_file() and not (run / "out").exists()):
        say(LABEL_LINE)
        return stop([("not_in_job", "이 단계는 start 가 낸 잡 안에서만 돈다")])
    t0 = time.time()
    cpus = int(os.environ.get("SLURM_CPUS_PER_TASK") or "1")
    say(LABEL_LINE)
    say("[d3read job %s] %s · %s" % (jid, TOOL, run.name))
    (run / "out").mkdir()
    rec = dict(header=HEADER, name=NAME, map_id=MAP_ID, schema="mixer_d3_r1b3_readout_receipt/1", registered=None, execution_authorized=False,
               note="무엇을 읽었는지만 적는다 — 값은 readout.json 에만 있다", bundle=None, pair=None, plan=None, status="NOT_READ", codes=[], reasons=[],
               arms={}, e0=None, n0=None, cells=None, read_tool=None,
               job=dict(slurm_job_id=jid, run=run.name, partition=PARTITION, qos=QOS, cpus=cpus, started_unix=t0),
               runtime=versions(), tools={}, records=None, masked=[])
    try:
        job_body(run, read_json(run / "plan.json"), rec, cpus)
    except Refuse as exc:
        rec.update(status="NOT_READ", codes=list(getattr(exc, "codes", [exc.code])), reasons=[mask(exc)])
    except Exception as exc:                              # 뜻밖의 실패도 묶어서 돌려준다
        rec.update(status="READ_FAILED" if rec["read_tool"] else "NOT_READ", codes=["job_error"],
                   reasons=[mask("%s: %s" % (type(exc).__name__, exc))[:600]])
    rec["job"]["elapsed_s"] = round(time.time() - t0, 1)
    pack(run, rec)
    shutil.rmtree(str(run / "stage"), ignore_errors=True)
    try:
        p = read_json(run / "progress.json")
        (run / "progress.json").write_text(json.dumps(dict(p, stage="done")) + "\n", encoding="ascii")
    except (OSError, ValueError):
        pass
    for ln in result_lines(run):
        say(ln)
    say("READ_DONE")
    return 0


# ───────────────────────── main ─────────────────────────
def main(argv=None):
    ap = argparse.ArgumentParser(prog="d3read.sh", description="믹서 D3 탐색 팔 R1_B3 짝 판독 (개발 자료 · 판정 아님)")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("check", help="읽기만")
    s = sub.add_parser("start", help="다시 확인하고 잡 하나")
    s.add_argument("--again", action="store_true", help="앞 판을 두고 새 폴더로 한 번 더 읽는다")
    sub.add_parser("status", help="잡 상태")
    sub.add_parser("show", help="끝난 뒤 상태 코드 · sha256 · out.tgz")
    j = sub.add_parser("job", help="잡 안에서만")
    j.add_argument("--run-dir")
    args = ap.parse_args(argv)
    fn = dict(check=cmd_check, start=cmd_start, status=cmd_status, show=cmd_show, job=cmd_job).get(args.cmd)
    if fn is None:
        ap.print_help()
        return 2
    if not HOME:
        return stop([("env", "HOME 이 비어 있다")])
    try:
        return fn(args)
    except OSError as exc:
        return stop([("io", "파일을 읽거나 쓰지 못했다: " + mask(exc))])


if __name__ == "__main__":
    sys.exit(main())
