#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 — 침대 아홉을 나란히 누르고 · 보고 · 한 파일로 모은다 (개발 자료 · physics_result = false).

    python3 scripts/req04_v8_run.py check   --lmp <실행본>                                      실행본의 판 · 패키지 · 숫자표 (침대 없음)
    python3 scripts/req04_v8_run.py known   --lmp <실행본> --out <새 폴더>                       알려진 답 (등록하지 않은 두 구 · 작은 침대)
    python3 scripts/req04_v8_run.py all     --lmp … --out … --go "1저자 GO YYYY-MM-DD" --seal …   등록 침대 아홉 (이미 끝난 침대는 건너뛴다)
    python3 scripts/req04_v8_run.py status  --out …                                            어디까지 왔나 · 남은 시간
    python3 scripts/req04_v8_run.py stop    --out …                                            멈추기 (도는 침대만 끊긴다)
    python3 scripts/req04_v8_run.py collect --out …                                            판정하고 한 파일로
    연습 = all 에 --rehearsal 200:3 (작은 침대 셋 · 등록하지 않은 시드와 압력 · GO 와 봉인이 필요 없다)

- 침대 하나 = 프로세스 하나 = 코어 하나.  나란히 도는 수 = 코어 − 2 · 많아야 아홉.
- 끊긴 침대는 all 을 다시 치면 처음부터 다시 누른다 (같은 시드 = 같은 답).  끝난 침대와 '기술 중지' 로 멈춘 침대는 다시 누르지 않는다.
- 끊긴 시도의 폴더는 지우지 않는다 (try1, try2 …).
"""
from __future__ import annotations

import argparse
import datetime
import fcntl
import gzip
import json
import math
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import time
import traceback
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import req04_f0_runner as R  # noqa: E402
import req04_v8_judge as judge  # noqa: E402
import req04_v8_press as press  # noqa: E402
from req04_v8_press import NUMBERS, Case, numbers_of, registered_case, rehearsal_case  # noqa: E402,F401

FOLDER = "docs/reviews/w_ad_req04_v8_20261223"
KNOWN_FILE = FOLDER + "/known_small_bed.json"
SEEDS = "docs/reviews/w_ad_req04_pellet_seal_20261223/seeds.tsv"
#: 봉인 목록에 모두 있어야 하는 파일 — 도구 · 글 · 시드 · 시험 (붙여 넣는 블록이 꺼내는 파일과 같다)
SEALED_FILES = judge.TOOLS + (press.REG_DOC, SEEDS, KNOWN_FILE, FOLDER + "/to_requester.md", "scripts/req04_v8_pull.py", "scripts/req04_f0_known.py", "scripts/test_req04_v8.py", "scripts/test_req04_v8_run.py",
                              "scripts/test_req04_f0_runner.py", "scripts/req03_trackb_twosphere.py", "scripts/req03_trackb_pellet_runner.py", R.REG_DOC)
SELF = [sys.executable, "-B", os.path.abspath(__file__)]
MOST, SPARE = 9, 2                                             # 나란히 많아야 · 남겨 두는 코어
CAP_HOURS, CAP_GB = 8.0, 4.0                                   # 침대마다의 잠정 상한


# ───────────────────────── 시간 어림 ─────────────────────────

#: 등록 크기의 연습 침대 하나 (등록하지 않은 시드 · 2026-12-24 · 클라우드 한 코어) 가 실제로 걸린 것: 압력 → 그 유지가 끝난 걸음 · 초
_MEASURED = ((0, 0, 0), (9, 415000, 1092), (28, 554900, 1644), (90, 749900, 2482), (190, 939300, 3451), (290, 1043100, 4103), (390, 1106300, 4564))
_MEASURED_ON = (2112, 12.0)                                    # 그 침대의 구 수 · 상자


def _between(table, x: float) -> float:
    """잰 점 사이는 곧게 잇고, 끝 너머는 마지막 두 점의 기울기로."""
    (a, u), (b, v) = next(((p, q) for p, q in zip(table, table[1:]) if x <= q[0]), table[-2:])
    return u + (v - u) * (x - a) / (b - a)


def expected(case: Case) -> List[Tuple[int, float, float]]:
    """멈춤마다 (압력, 그 유지가 끝나는 걸음, 거기까지의 초) — [추정].  걸음은 침대 높이에, 초는 높이 × 구 수에 비례한다."""
    N, L = _MEASURED_ON
    tall = (case.N / case.L_um ** 2) / (N / L ** 2)
    return [(P, tall * _between([(m[0], m[1]) for m in _MEASURED], P), tall * case.N / N * _between([(m[0], m[2]) for m in _MEASURED], P)) for P in case.all_stops()]


def fraction(curve, stop, inside: float) -> float:
    """지금 단계 (stop 으로 가는 중이거나 유지 중) 에서 inside 걸음을 왔을 때, 침대 전체 시간 가운데 지난 몫.
    단계가 어림보다 오래 걸려도 그 단계의 97 % 에서 멈춘다 — 남은 단계의 몫은 늘 남는다."""
    k = [c[0] for c in curve].index(stop)
    s0, t0 = (curve[k - 1][1], curve[k - 1][2]) if k else (0.0, 0.0)
    return (t0 + min(0.97, inside / (curve[k][1] - s0)) * (curve[k][2] - t0)) / curve[-1][2]


def seconds_left(curve, f: float, elapsed: float) -> float:
    """이 침대에 남은 시간 — 이 기계에서 지금까지 걸린 시간으로 (아직 이르면 표의 어림으로)."""
    return elapsed * (1.0 - f) / f if f > 0.03 else curve[-1][2] * (1.0 - f)


def queue_left(running: Sequence[float], n_waiting: int, each: float, workers: int) -> float:
    """기다리는 침대까지 다 끝나는 데 남은 시간: 먼저 비는 자리에 다음 침대가 들어간다."""
    seats = sorted(list(running) + [0.0] * max(0, workers - len(running)))
    for _ in range(n_waiting):
        seats[0] += each
        seats.sort()
    return seats[-1] if seats else 0.0


def span(seconds: float) -> str:
    return f"{max(1, round(seconds / 60))} 분" if seconds < 5400 else f"{seconds / 3600:.1f} 시간"


def workers_for(cores: int) -> int:
    return min(MOST, max(1, cores - SPARE))


def _numbers(case: Case) -> dict:
    return R.registered_numbers() if case.name == "registered" else press.small_numbers(case.N, case.L_um)


# ───────────────────────── 문 ─────────────────────────

def need_lammps(path: Optional[str]) -> dict:
    """등록 판의 LAMMPS 이고 GRANULAR 가 있어야 한다."""
    f = R.lammps_facts([R.need_file(path or "", "LAMMPS 실행본")], Path.cwd())
    if not f["is_pin_version"] or "GRANULAR" not in f["packages"]:
        raise R.Refuse(f"등록 판의 LAMMPS 가 아니다: {f['version'] or '판을 말하지 않는다'} (등록 = {R.PIN_VERSION} · GRANULAR " + ("있음" if "GRANULAR" in f["packages"] else "없음") + ")")
    return f


def need_seal(path: Optional[str]) -> Dict[str, str]:
    """봉인 목록 (sha256 두 칸 이름) 이 도구 · 글 · 시드를 모두 담고, 지금 파일과 하나도 다르지 않아야 한다."""
    try:
        sums = {n: h for h, n in (ln.split("  ", 1) for ln in Path(path or "").read_text(encoding="utf-8").splitlines() if ln)}
    except (OSError, ValueError):
        raise R.Refuse("봉인 목록이 없다 — 1저자가 비준하고 봉인이 원격 가지에 올라간 뒤에 시작한다")
    off = [f for f in SEALED_FILES if sums.get(f) != (R.sha256(R.ROOT / f) if (R.ROOT / f).is_file() else "")]
    if off:
        raise R.Refuse(f"봉인과 다른 파일이 있다: {' · '.join(off[:3])}" + (f" 외 {len(off) - 3}" if len(off) > 3 else ""))
    return {f: sums[f] for f in SEALED_FILES}


class Lock:
    """한 폴더에 한 묶음만.  침대 프로세스가 이 자물쇠를 물려받으므로, 묶음 프로세스만 죽어도 도는 침대가 있는 동안은 잠겨 있다."""

    def __init__(self, out: Path, name: str = ".lock"):
        self.path = Path(out) / name
        self.fd = None

    def take(self) -> bool:
        fd = os.open(str(self.path), os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd)
            return False
        self.fd = fd
        return True


def is_running(out: Path) -> bool:
    if not (Path(out) / ".lock").is_file():
        return False
    lock = Lock(out)
    if lock.take():
        os.close(lock.fd)
        return False
    return True


# ───────────────────────── 침대 하나 ─────────────────────────

def run_bed(a, case: Case) -> int:
    """침대 하나를 처음부터 끝까지.  영수증 · 지문은 끝에만 생긴다 — 없으면 끊긴 것이다."""
    seed = dict(case.beds)[a.label]
    home = Path(a.out) / "beds" / a.label
    folder = R.new_folder(home / f"try{len(judge.attempts(home)) + 1}")
    t0 = time.time()
    R.write_json(folder / "started.json", {"time": t0})
    state, reason, ctx = "stopped", "", None
    try:
        ctx = R.Context("v8", case.name, _numbers(case), press.v8_choices(), a.lmp, folder, CAP_HOURS, CAP_GB, "", a.go or "")
        press.press_bed(ctx, folder, seed, case.all_stops())
        state = "finished"
    except (R.TechnicalStop, R.Refuse) as exc:
        reason = str(exc)
    except Exception as exc:                                   # 자세한 줄은 기록 밖 (화면 기록) 에만 — 개인 경로가 들어 있을 수 있다
        traceback.print_exc()
        reason = f"실행기가 멈췄다: {type(exc).__name__}"
    R.write_json(folder / "receipt.json", {
        "label": judge.LABEL, "physics_result": False, "case": case.name, "state": state, "reason": reason, "bed": a.label, "seed": seed, "attempt": int(folder.name[3:]), "go": a.go or "",
        "started_utc": datetime.datetime.fromtimestamp(t0, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "seconds": round(time.time() - t0, 1), "numbers": numbers_of(case), "choices": press.v8_choices(),
        "lammps": ctx.facts if ctx else {}, "machine": R.machine_facts(), "python": platform.python_version(), "tools": judge.tool_sums()})
    files = sorted(p for p in folder.rglob("*") if p.is_file())                                 # 마지막에 한 번에 생긴다 — 있으면 끝난 침대다
    R.write_text(folder / "SHA256SUMS.new", "".join(f"{R.sha256(p)}  {p.relative_to(folder).as_posix()}\n" for p in files))
    os.replace(folder / "SHA256SUMS.new", folder / "SHA256SUMS")
    print(f"{a.label}: " + ("끝" if state == "finished" else f"기술 중지 — {reason}"))
    return 0 if state == "finished" else 3


def _ours(pid, out: Path) -> bool:
    """그 번호의 프로세스가 정말 이 폴더의 것인가 (재부팅 뒤에는 다른 프로그램의 번호일 수 있다)."""
    try:
        words = Path(f"/proc/{int(pid)}/cmdline").read_bytes().split(b"\0")
    except (OSError, ValueError):
        return False
    return str(out).encode() in words


def bed_state(out: Path, label: str, active: Sequence[str]) -> dict:
    """waiting · running · cut · finished · stopped."""
    tries = judge.attempts(Path(out) / "beds" / label)
    if label in active and tries:
        return {"state": "running", "folder": tries[-1]}
    if not tries:
        return {"state": "waiting"}
    if (tries[-1] / "SHA256SUMS").is_file():
        rec = json.loads((tries[-1] / "receipt.json").read_text(encoding="utf-8"))
        return {"state": rec["state"], "folder": tries[-1], "reason": rec["reason"], "seconds": rec["seconds"]}
    return {"state": "cut", "folder": tries[-1]}


# ───────────────────────── 묶음 ─────────────────────────

def _case_of(a) -> Case:
    return rehearsal_case(a.rehearsal) if a.rehearsal else registered_case()


def _saved(out: Path) -> Tuple[Case, dict]:
    """시작할 때 적어 둔 묶음과 지금 도는 침대."""
    try:
        now = json.loads((Path(out) / "now.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise R.Refuse("이 폴더에서는 아직 시작한 것이 없다")
    return (rehearsal_case(now["rehearsal"]) if now["rehearsal"] else registered_case()), now


def run_all(a) -> int:
    case = _case_of(a)
    if case.name == "registered":
        R.read_go(a.go)
        need_seal(a.seal)
    need_lammps(a.lmp)
    workers = a.workers or workers_for(os.cpu_count() or 1)
    if not 1 <= workers <= MOST:
        raise R.Refuse(f"나란히 도는 수는 1–{MOST} 이다")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    lock = Lock(out)
    if not lock.take():
        raise R.Refuse("이미 도는 중이다 — status 로 보세요")
    if (out / "now.json").is_file() and _saved(out)[0] != case:
        raise R.Refuse("이 폴더는 다른 묶음의 것이다")
    (out / "logs").mkdir(exist_ok=True)
    states = {b: bed_state(out, b, ())["state"] for b, _ in case.beds}
    left = [b for b, _ in case.beds if states[b] in ("waiting", "cut")]
    active: Dict[str, subprocess.Popen] = {}

    def show() -> None:
        R.write_json(out / "now.json", {"rehearsal": a.rehearsal or "", "pid": os.getpid(), "workers": workers, "active": {b: p.pid for b, p in active.items()}, "waiting": list(left)})

    def leave(*_):
        for p in active.values():
            p.terminate()
        sys.exit(4)
    signal.signal(signal.SIGTERM, leave)
    signal.signal(signal.SIGHUP, signal.SIG_IGN)
    show()
    print(f"침대 {len(case.beds)} · 이미 끝난 것 {sum(s == 'finished' for s in states.values())} · 지금 누를 것 {len(left)} · 나란히 {workers}", flush=True)
    while left or active:
        while left and len(active) < workers:
            label = left.pop(0)
            with open(out / "logs" / f"{label}.log", "a", encoding="utf-8") as log:
                active[label] = subprocess.Popen(SELF + ["bed", "--label", label, "--lmp", a.lmp, "--out", str(out)] + (["--go", a.go] if a.go else []) + (["--rehearsal", a.rehearsal] if a.rehearsal else []),
                                                 stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, pass_fds=(lock.fd,))
            show()
        time.sleep(0.5)
        for label in [b for b, p in active.items() if p.poll() is not None]:
            rc = active.pop(label).returncode
            show()
            print(f"{time.strftime('%H:%M')} {label}: " + {0: "끝", 3: "기술 중지"}.get(rc, f"죽었다 (신호나 종료값 {rc})"), flush=True)
    done = [bed_state(out, b, ())["state"] for b, _ in case.beds]
    print("다 끝났다 — collect 로 모으세요" if all(s == "finished" for s in done) else "끝나지 않은 침대가 있다 — status 를 보세요", flush=True)
    return 0 if all(s == "finished" for s in done) else 1


def stop_all(out: Path) -> int:
    _, now = _saved(out)
    if not is_running(out):
        print("도는 것이 없다")
        return 0
    for pid in [now["pid"]] + list(now["active"].values()):
        if _ours(pid, out):
            os.kill(int(pid), signal.SIGTERM)
    for _ in range(60):
        time.sleep(0.25)
        if not is_running(out):
            print("멈췄다.  start 줄을 다시 치면 끝난 침대는 건너뛰고 이어진다")
            return 0
    print("아직 멈추지 않았다 — 조금 뒤 status 로 보세요")
    return 1


def _where(folder: Path) -> tuple:
    """(지금 단계의 압력, 그 단계에서 온 걸음, 온전한 마지막 기록) — 쓰이는 중인 줄은 건너뛴다."""
    try:
        text = (folder / "records.tsv").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None, 0, {}
    lines = [ln.split("\t") for ln in text[:text.rfind("\n") + 1].splitlines()]
    if len(lines) < 2 or len(lines[-1]) != len(lines[0]):
        return None, 0, {}
    last, k = dict(zip(lines[0], lines[-1])), lines[0].index("phase")
    target = last["phase"].partition("_")[2]
    before = [int(ln[0]) for ln in lines[1:] if ln[k].partition("_")[2] != target]
    return int(target), int(last["step"]) - (before[-1] if before else 0), last


def show_status(out: Path) -> int:
    case, now = _saved(out)
    run = is_running(out)
    orphans = run and not _ours(now["pid"], out)
    active = now["active"] if run else ()
    curve, rows, left = expected(case), [], []
    st = {b: bed_state(out, b, active) for b, _ in case.beds}
    if run:                                                    # 도는 동안에는 끊긴 침대도 차례를 기다리는 것이다
        for b in now["waiting"]:
            st[b] = {"state": "waiting"}
    for b, _seed in case.beds:
        s = st[b]
        if s["state"] == "running":
            stop, inside, r = _where(s["folder"])
            try:
                spent = time.time() - json.loads((s["folder"] / "started.json").read_text(encoding="utf-8"))["time"]
            except (OSError, ValueError):
                spent = 0.0
            f = fraction(curve, stop, inside) if r else 0.0
            left.append(seconds_left(curve, f, spent))
            where = "구를 놓는 중" if not r else f"{stop} MPa " + ("에서 유지 중" if r["phase"].startswith("hold") else f"로 누르는 중 (지금 {float(r['P_top_MPa']):.3g} MPa)")
            rows.append(f"  {b}  도는 중 · {where} · {100 * f:.0f} % · 남은 시간 약 {span(left[-1])}")
        elif s["state"] == "finished":
            rows.append(f"  {b}  끝 ({span(s['seconds'])} 걸림)")
        elif s["state"] == "stopped":
            rows.append(f"  {b}  멈춤 — {s['reason']} (다시 누르지 않는다)")
        elif s["state"] == "cut":
            rows.append(f"  {b}  끊김 (다시 시작하면 이 침대는 처음부터)")
        else:
            rows.append(f"  {b}  기다림")
    n = {k: sum(s["state"] == k for s in st.values()) for k in ("finished", "running", "waiting", "cut", "stopped")}
    done = [s["seconds"] for s in st.values() if s["state"] == "finished"]
    each = sum(done) / len(done) if done else curve[-1][2]
    head = ("연습 · " if case.name == "rehearsal" else "") + f"침대 {len(case.beds)} 가운데 끝 {n['finished']}"
    if run:
        head = "도는 중 — " + head + f" · 도는 침대 {n['running']} · 기다림 {n['waiting']}" + (f" · 멈춤 {n['stopped']}" if n["stopped"] else "") + f" · 남은 시간 약 {span(queue_left(left, n['waiting'], each, now['workers']))} (어림)"
        if orphans:
            rows.append("  → 시작한 프로그램이 죽었다.  도는 침대는 끝까지 간다 · 그 뒤 start 줄을 다시 치면 나머지가 이어진다")
    elif n["finished"] == len(case.beds):
        head = "다 끝났다 — " + head + " · 이제 collect"
    else:
        head = "멈춰 있다 — " + head + "".join(f" · {w} {n[k]}" for k, w in (("cut", "끊긴 침대"), ("waiting", "아직 안 누른 침대"), ("stopped", "기술 중지")) if n[k])
        rows.append("  → 끊긴 것과 안 누른 것은 start 줄을 다시 치면 이어진다" if n["cut"] + n["waiting"] else "  → 기술 중지는 스스로 다시 하지 않는다: collect 로 모아 까닭을 보낸다")
    print("\n".join([head] + rows))
    return 0


def collect(out: Path) -> int:
    """다시 세어 판정하고 · 완결이면 표를 만들고 · 필요한 파일만 지문과 함께 한 파일로."""
    case, _ = _saved(out)
    if is_running(out):
        raise R.Refuse("아직 도는 중이다 — 끝난 뒤에 모은다")
    lock = Lock(out, ".collect")
    if not lock.take():
        raise R.Refuse("이미 모으는 중이다")
    try:
        return _collect(Path(out), case)
    finally:
        os.close(lock.fd)


def _collect(out: Path, case: Case) -> int:
    """만드는 동안의 폴더와 파일은 숨은 이름이고, 다 된 것만 보낼 이름을 갖는다 — 끊기면 다음 번이 지우고 처음부터 다시 만든다."""
    home, part = out.parent / ".req04_v8_collecting", out.parent / ".req04_v8_collecting.tar.gz"
    shutil.rmtree(home, ignore_errors=True)
    print(f"다시 세는 중 (침대마다 약 {'반 분' if case.N > 1000 else '몇 초'}) …", flush=True)
    v = judge.judge_set(out / "beds", case, say=lambda s: print(s, flush=True))
    judge.write_result(v, R.new_folder(home))
    for label, _seed in case.beds:
        tries = judge.attempts(out / "beds" / label)
        if tries:
            for name in judge.needed_files(case) + ["SHA256SUMS"]:
                if (tries[-1] / name).is_file():
                    dst = home / "beds" / label / tries[-1].name / name
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(tries[-1] / name, dst)
    files = sorted(p for p in home.rglob("*") if p.is_file())
    R.write_text(home / "SHA256SUMS", "".join(f"{R.sha256(p)}  {p.relative_to(home).as_posix()}\n" for p in files))

    def plain(t):
        t.uid = t.gid = t.mtime = 0
        t.uname = t.gname = ""
        return t
    with open(part, "wb") as fo, gzip.GzipFile(filename="", mode="wb", fileobj=fo, compresslevel=6, mtime=0) as z, tarfile.open(fileobj=z, mode="w") as t:
        for p in sorted(home.rglob("*")):
            if p.is_file():
                t.add(p, arcname=f"req04_v8/{p.relative_to(home).as_posix()}", filter=plain)
    made = [re.fullmatch(r"req04_v8_result_([0-9]+)\.tar\.gz", p.name) for p in out.parent.iterdir()]     # 사본처럼 이름이 다른 파일은 세지 않는다
    n = 1 + max([0] + [int(m.group(1)) for m in made if m])
    tar = out.parent / f"req04_v8_result_{n}.tar.gz"
    os.replace(part, tar)
    shutil.rmtree(home)
    print(judge.words(v))
    print(f"보낼 파일: {tar} · {tar.stat().st_size / 1e6:.1f} MB\n  sha256 {R.sha256(tar)}")
    return 0 if v["ending"] == "complete" else 1


# ───────────────────────── 점검 · 알려진 답 ─────────────────────────

def show_check(a) -> int:
    f = need_lammps(a.lmp)
    doc = (R.ROOT / press.REG_DOC).read_text(encoding="utf-8")
    off = [k for k, (_, text) in NUMBERS.items() if text not in doc]
    m = R.machine_facts()
    curve = expected(registered_case())
    n = workers_for(os.cpu_count() or 1)
    print("숫자: " + (f"등록 글과 모두 맞다 ({len(NUMBERS)} 칸)" if not off else f"어긋남 {off}"))
    print(f"기계: 코어 {m['cores']} · 남은 메모리 {m['mem_available_gb']:g} GB · 파이썬 {platform.python_version()} → 나란히 {n} 침대 · 다 끝나는 데 약 {span(queue_left([], 9, curve[-1][2], n))} (어림)")
    print(f"실행본: {f['version']} · GRANULAR 있음 · sha256 {f['sha256'][:12]}…")
    return 1 if off else 0


SMALL = {"N": 100, "L_um": 4.0, "seed": 777, "stages": ((9, 1.0), (90, 1.0)), "hold": 2000}                       # 알려진 답 침대 — 등록하지 않은 수 · 시드 · 압력 · 속도
CLOSE = {"density_mass": 1e-3, "side_MPa": 0.02, "area_um2": 5e-3, "covered_um2": 5e-3}                            # 상대 허용 · 쌍 수와 면 수는 둘까지


def small_bed(lmp: str, folder: Path) -> Dict[str, dict]:
    """작은 침대 하나를 끝까지 (놓기 → 누르기 → 멈춤 → 면 → 몫) 돌려 멈춤마다 몇 숫자로 줄인다."""
    num = R.check_numbers(dict(press.small_numbers(SMALL["N"], SMALL["L_um"]), hold_S1_steps=SMALL["hold"]))
    ctx = R.Context("v8", "known", num, press.v8_choices(), lmp, R.new_folder(folder), 0.5, 4.0)
    out = press.press_bed(ctx, ctx.folder, SMALL["seed"], [], SMALL["stages"])
    got = {}
    for st in out["states"]:
        r = press.faces_of(ctx.folder, st["P_MPa"], save=False)
        got[str(st["P_MPa"])] = {"density_mass": st["density_mass"], "side_MPa": st["p_vir_xx_yy_zz_MPa"][0], "n_push": st["n_push"], "n_faces": r["check"]["n_faces"], "area_um2": math.fsum(c[4] for c in r["contacts"] if c[3] > 0.0),
                                 "covered_um2": math.fsum(x["share"] * x["area"] for x in r["rows"]), "settled": st["hold"]["in_band"] and st["hold"]["quiet"], "closed": not r["check"]["failed"]}
    return got


def known(a) -> int:
    """두 구의 닫힌 답 (v7.2 의 알려진 답 가운데 접촉 쪽) + 작은 침대가 이 저장소에 적힌 답과 같은가."""
    import req04_f0_known as K
    need_lammps(a.lmp)
    out, rep, t0 = R.new_folder(Path(a.out)), K.Report(), time.time()
    a.mpi = ""
    K.two_bodies(a, out, rep)
    want, got = json.loads((R.ROOT / KNOWN_FILE).read_text(encoding="utf-8"))["stops"], small_bed(a.lmp, out / "small_bed")
    for P, w in want.items():
        g = got.get(P, {})
        off = [k for k, tol in CLOSE.items() if not abs(g.get(k, math.inf) - w[k]) <= tol * abs(w[k])] + [k for k in ("n_push", "n_faces") if not abs(g.get(k, 10 ** 9) - w[k]) <= 2] + [k for k in ("settled", "closed") if not g.get(k)]
        rep.check(f"작은 침대 {P} MPa: 밀도 · 옆 압력 · 접촉 · 면 · 덮인 넓이", not off, f"어긋남 {off} · 잰 값 {g}" if off else f"쌍 {g['n_push']} · 면 {g['n_faces']}")
    bad = sum(not r["ok"] for r in rep.rows)
    print(f"알려진 답: {len(rep.rows) - bad} / {len(rep.rows)} 맞음 · {time.time() - t0:.0f} 초")
    return 1 if bad else 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["check", "known", "all", "bed", "status", "stop", "collect"])
    ap.add_argument("--lmp", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--go")
    ap.add_argument("--seal")
    ap.add_argument("--rehearsal", default="")
    ap.add_argument("--workers", type=int, default=0)
    ap.add_argument("--label", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    try:
        if a.what == "check":
            return show_check(a)
        if not a.out:
            raise R.Refuse("--out 이 있어야 한다")
        if a.what == "known":
            return known(a)
        if a.what == "all":
            return run_all(a)
        if a.what == "bed":
            return run_bed(a, _case_of(a))
        return {"status": show_status, "stop": stop_all, "collect": collect}[a.what](Path(a.out))
    except R.Refuse as exc:
        print(f"거부: {exc}", file=sys.stderr)
        return 2
    except R.TechnicalStop as exc:
        print(f"기술 중지: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
