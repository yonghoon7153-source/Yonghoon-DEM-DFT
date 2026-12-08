"""REIL C4-A 호출 계수기 (요청서 v4 §3 I7 · §6-2 · §7 b0–c · §9-6) — pytest `-p tests.c4a_callcount` 로만 켠다 · b0 에서 완성 (골격 아님).

모드 둘 (기본 모드 없음 · v4 정정 V3-N1):
  수집 (b1)     pytest --collect-only -q -p tests.c4a_callcount --c4a-mode collect --c4a-allow ALLOW_COLLECT_A.json --c4a-allow-sha256 <hex>
                       --c4a-table ALLOW_A_TABLE.json --c4a-table-sha256 <hex> --c4a-calls <새 폴더> <파일 …>
  실행 (b2 · c)  pytest -p tests.c4a_callcount --c4a-mode run --c4a-allow ALLOW_A.json --c4a-allow-sha256 <hex> --c4a-calls <새 폴더> <nodeid …>

세는 것: K1 `scipy.optimize.minimize` · K2 `pymoo.optimize.minimize` · K3 `subprocess.Popen` 생성 (`subprocess.run` 도 지난다) · K4 `os.kill` ·
`os.killpg` (multiprocessing 의 terminate / kill 도 `os.kill`) · K5 multiprocessing `Process.start` (fork 문맥만 — spawn / forkserver 는 허용표와
무관하게 차단) · K6 argv[0] 밑이름이 `git` 인 K3 (K6 ⊂ K3 · git 하나가 둘을 함께 쓴다) · K7 xlsx 해석 (`openpyxl.load_workbook` ·
`pandas.read_excel` · 같은 함수 객체의 별칭 `openpyxl.open` · `openpyxl.reader.excel.load_workbook` · `pandas.io.excel(._base).read_excel` 포함 ·
모든 곳 0). 감싸기는 분류 · 예약 · 기록만 하고 허용된 호출의 인자 · 반환 · 예외는 바꾸지 않는다 (Popen 은 하위 클래스 — isinstance 보존).

설치 = 이 모듈의 import (`-p` 사전 적재 — 최초 conftest · 수집 전). 그때 대상 모듈 (`scripts.*` · `tests.test_reil_c4*` · `tests.test_c4a*` 와
pytest (prepend · `tests/` 에 `__init__` 없음) 가 실제로 쓰는 밑이름 `test_reil_c4*` · `test_c4a*`) 이 이미 있으면 중단한다.

호출 전 순서 (감싼 함수 안 · 원 함수 전): 분류 (종류 · git 이면 K3 + K6 · K3 의 argv 분류 · K5 의 문맥) → 잠금 (프로세스 안 잠금 + 그 버킷
원장의 `fcntl.flock` · 원장은 호출마다 새로 연다 — fork 자식이 부모와 파일 설명을 나누지 않는다 · 자식의 프로세스 안 잠금은
`os.register_at_fork` 로 새로 만든다) → 확인 (남은 상한 — K3 · K6 둘 다 · K3 프로그램 · 원장 손상) → reserve 한 줄 (한 번의 write) → 풀기 →
원 함수 → end 한 줄 (returned · raised) / 위반이면 block 한 줄 (원인 · 그때의 예약 / 차단 수) → `CallBlocked` (BaseException 하위 — `except
Exception` 에 잡히지 않는다 · **원 함수는 실행되지 않는다** · 원장 쓰기가 실패해도 차단한다).

부모는 setup · call · teardown 보고마다 그 nodeid 원장을 읽어 block · 손상 줄이 있으면 그 보고를 실패로 바꾸고 `session.shouldstop` 을 건다
(대상 코드가 `except BaseException` 으로 차단을 삼켜도 실패는 원장이 정한다). teardown 보고에서는 fork 자식 (살아 있음 · 시작 / 끝 기록) ·
분리 해석기 자식 (끝 · 새 세션 그룹 빔 — 5 s 안 · 좀비 = 끝남) · 버킷 대조 · 설치 상태를 본다. 세션 끝 대조 (보조): 버킷 · 종류마다 예약 ≤ 상한 ·
예약 = 반환 + 예외 + 미종료 (미종료는 신호로 끝난 fork 자식의 것만) · 프로세스마다 시도 번호 1..n 빈자리 없음 (= 시도 = 예약 + 차단).

세지 않는 것 (§9-6 · 이 모듈이 주장하지 않는 것): 분리 해석기 자식 (Popen 의 python · git) 안의 호출 · 손주 · git 내부 프로세스 — 생성 ·
프로그램 신원 · 종료 · 그룹 빔까지만 본다 ("계수 범위 밖" 목록) · K1–K7 밖의 프로세스 생성 경로 (os.fork 직접 · os.system · os.spawn* ·
os.posix_spawn* · os.exec* · pty · asyncio 하위 프로세스 · multiprocessing Pool / Manager / resource_tracker — 대상 범위의 정적 대조 0 은
ALLOW_A_TABLE.json 에) · 감싸기 전에 다른 이름으로 원본을 잡은 별칭 (설치 시점 확인 · 별칭 감사가 막는다). setup / call / teardown 밖의
hook (logstart 등) 의 호출은 session 버킷 (상한 0) 이다.

출력 (`--c4a-calls` 폴더 — 없거나 빈 폴더만): `ledger/<sha>.jsonl` (버킷마다 원장) · 수집 모드 `NODEIDS_A.txt` · `ALLOW_A.json` (실행용 표 ·
문제 0 일 때만) · `B1_RECORD_A.json` · 실행마다 `CALLS_<COLLECT | RED | GREEN | REJECTED | RUN>_A.json`. 거부 (수집 전 · 첫 시험 전) 는 pytest 의
UsageError (반환 4) 다.

이 모듈을 import 하면 바로 감싸기가 설치된다 — pytest `-p` 밖에서 import 하지 않는다.
"""
from __future__ import annotations

import fcntl
import functools
import hashlib
import importlib
import inspect
import json
import os
import re
import stat
import sys
import threading
import time
import types
from pathlib import Path

import pytest

# ======================================================================== 상수
SCHEMA = "c4a-allow-v1"
CALLS_SCHEMA = "c4a-calls-v1"
B1_SCHEMA = "c4a-b1-record-v1"
KINDS = ("K1", "K2", "K3", "K4", "K5", "K6", "K7")
KIND_COLLECT, KIND_TABLE, KIND_RUN = "C4A_ALLOW_COLLECT", "C4A_ALLOW_TABLE", "C4A_ALLOW_RUN"
MODES = ("collect", "run")
SESSION = "session"
COLLECT_PREFIX = "collect:"
LEDGER_DIR = "ledger"
FILE_NODEIDS, FILE_ALLOW_RUN, FILE_B1 = "NODEIDS_A.txt", "ALLOW_A.json", "B1_RECORD_A.json"
#: launcher 시험 415–419 와 같은 기준 — 분리 해석기 자식 · 그 그룹의 끝을 기다리는 최대 시간 (좀비 = 끝난 것)
END_GRACE_S = 5.0
POLL_S = 0.05
EVENTS = ("reserve", "end", "block", "child_start", "child_end")
OUTCOMES = ("returned", "raised")
PROGRAM_CLASSES = ("git", "python_c", "python_c_suffix", "python_script", "python_m")
HEX64 = re.compile(r"[0-9a-f]{64}")
OUT_OF_SCOPE = ("분리 해석기 자식 안의 호출 · 손주 · git 내부 프로세스는 세지 않는다 (요청서 v4 §3 I7 · §9-6) — 생성 · 프로그램 신원 · 종료 · "
                "그룹 빔만 본다")
#: 파이썬 해석기의 인자 없는 짧은 옵션 (묶음 허용 — 예 `-IB`)
_PY_FLAGS = frozenset("bBdEhiIOPqsSuvVx")


# ======================================================================== 설치 전 확인 — 대상 모듈이 이미 있으면 중단
_TARGET = re.compile(r"^(?:scripts(?:\..*)?|(?:tests\.)?test_reil_c4.*|(?:tests\.)?test_c4a.*)$")


def is_target_module(name: str) -> bool:
    """v4 I7 (235–236) 의 대상 모듈 — `scripts.*` · `tests.test_reil_c4*` · `tests.test_c4a*`. `tests/` 에 `__init__` 이 없어 pytest (prepend) 는
    시험 파일을 밑이름 (`test_reil_c4…` · `test_c4a…`) 으로 적재하므로 두 표기를 다 본다."""
    return bool(_TARGET.match(name))


_PRELOADED = sorted(n for n, m in list(sys.modules.items()) if m is not None and is_target_module(n))
if _PRELOADED:
    raise pytest.UsageError("c4a 계수기 — 설치 (플러그인 import) 전에 대상 모듈이 이미 적재돼 있다 · 중단 (fail-closed): "
                            + ", ".join(_PRELOADED[:12]))

import multiprocessing  # noqa: E402 — 설치 전 확인 뒤
import multiprocessing.context  # noqa: E402
import multiprocessing.process  # noqa: E402
import posix  # noqa: E402
import subprocess  # noqa: E402

import openpyxl  # noqa: E402
import openpyxl.reader.excel  # noqa: E402
import pandas  # noqa: E402
import pandas.io.excel  # noqa: E402
import pymoo.optimize  # noqa: E402
import scipy.optimize  # noqa: E402

if getattr(os.kill, "_c4a", None) or getattr(subprocess.Popen, "_c4a", None):
    raise pytest.UsageError("c4a 계수기 — 감싸기가 이미 설치돼 있다 (이 모듈의 두 번째 적재 — 다른 이름의 사본?) · 중단")


# ======================================================================== 작은 도구
def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def nodeids_bytes(nodeids) -> bytes:
    """NODEIDS_A.txt 의 바이트 꼴 — nodeid 마다 한 줄 (UTF-8 · 줄 끝 `\\n` · 수집 순서). 실행용 표의 `nodeids_sha256` 은 이 바이트의 sha256."""
    return "".join(f"{n}\n" for n in nodeids).encode("utf-8")


def json_bytes(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True, default=str) + "\n").encode("utf-8")


def zero_limits() -> dict:
    return {k: 0 for k in KINDS}


def _utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _pos_int(v) -> bool:
    return _int(v) and v > 0


def _hex64(v) -> bool:
    return isinstance(v, str) and HEX64.fullmatch(v) is not None


def _qual(f):
    if f is None:
        return None
    return f"{getattr(f, '__module__', '?')}.{getattr(f, '__qualname__', repr(f)[:80])}"


def _write_new(path: Path, data: bytes) -> None:
    """덮어쓰지 않는다 (x 모드)."""
    with open(path, "xb") as f:
        f.write(data)


_PLUGIN_PATH = Path(__file__).resolve()
_PLUGIN_BYTES = _PLUGIN_PATH.read_bytes()
PLUGIN_ID = {"path": str(_PLUGIN_PATH), "sha256": sha256_bytes(_PLUGIN_BYTES), "bytes": len(_PLUGIN_BYTES)}


# ======================================================================== 상태 (모듈 전역 — fork 자식이 물려받는다)
class CallBlocked(BaseException):
    """계수기의 사전 차단 — BaseException 하위 (`except Exception` 에 잡히지 않는다). 원 함수는 실행되지 않았다. 원인은 원장의 block 줄에."""


_MAIN_PID = os.getpid()
_PTOK = f"{_MAIN_PID}@main"
_PLOCK = threading.Lock()
_ASEQ = 0
_CUR = {"bucket": SESSION, "phase": SESSION}
_STATE: dict = {"mode": None, "ledger_dir": None, "calls_dir": None, "config": None, "session": None, "stage": None, "run": None,
                "table": None, "bucket_limits": None, "programs": {}, "selfcheck_file": "", "problems": [], "stopped": None,
                "alias_audit": None, "b1": None, "start_utc": None, "allow_path": None, "allow_sha": None, "allow_kind": None,
                "table_path": None, "table_sha": None}
_ORIG: dict = {}          # 표시 → 원본 객체 (별칭 감사 · 자체 검증용)
_INSTALLED: list = []     # (소유 객체, 이름, 표시, 감싸기) — 설치 상태 확인
_PRE_BLOCKS: list = []    # pytest_configure 전 (원장 없음) 의 차단
_WRITE_FAILS: list = []   # 이 프로세스의 원장 쓰기 실패 (예약 · 차단 · 끝)
_PROCS: dict = {}         # 버킷 → 부모가 시작한 Process (teardown 에 끝 · exitcode 확인 뒤 놓는다)
_FORK_EXIT: dict = {}     # 버킷 → {자식 pid: exitcode}
_REPORTED: set = set()    # 보고에 이미 반영한 block 줄 (버킷 · ptok · aseq)
_RESULTS: dict = {}       # nodeid → {단계: 결과}
_RECON: dict = {}         # nodeid → teardown 대조
_ENTERED: dict = {}       # 원장 파일 이름 → 버킷 (부모가 들어간 버킷 · session 은 아래 ledger_name 정의 뒤에 넣는다)
_COLLECT = {"errors": [], "skips": []}


def _enter(bucket: str, phase: str):
    prev = (_CUR["bucket"], _CUR["phase"])
    _CUR["bucket"], _CUR["phase"] = bucket, phase
    _ENTERED[ledger_name(bucket)] = bucket
    return prev


def _leave(prev) -> None:
    _CUR["bucket"], _CUR["phase"] = prev


def _after_fork_child() -> None:
    """fork 자식 — 프로세스 안 잠금을 새로 만들고 시도 번호 · 프로세스 표지를 새로 잡는다 (원장은 호출마다 새로 연다 — 부모와 파일 설명을 나누지
    않는다). 현재 버킷 · 단계 · 원장 폴더는 물려받는다 (자식의 호출은 같은 nodeid · 단계로 같은 원장에 쓴다)."""
    global _PLOCK, _ASEQ, _PTOK
    _PLOCK = threading.Lock()
    _ASEQ = 0
    _PTOK = f"{os.getpid()}@{time.time_ns()}"
    _PROCS.clear()
    _WRITE_FAILS.clear()


# ======================================================================== 원장
def ledger_name(bucket: str) -> str:
    return hashlib.sha256(bucket.encode("utf-8")).hexdigest()[:32] + ".jsonl"


_ENTERED[ledger_name(SESSION)] = SESSION


def ledger_path(bucket: str | None = None) -> Path:
    d = _STATE["ledger_dir"]
    if d is None:
        raise RuntimeError("c4a 계수기가 준비되지 않았다 (pytest_configure 전)")
    return d / ledger_name(_CUR["bucket"] if bucket is None else bucket)


def process_token() -> str:
    """이 프로세스의 표지 (원장 줄의 `ptok` · 예약 번호 `res` = `<ptok>#<aseq>`) — pid 재사용과 섞이지 않게 fork 자식은 시각을 붙인다."""
    return _PTOK


def _read_all(fd: int) -> bytes:
    out, off = [], 0
    while True:
        b = os.pread(fd, 1 << 16, off)
        if not b:
            return b"".join(out)
        out.append(b)
        off += len(b)


def _line(entry: dict) -> bytes:
    return (json.dumps(entry, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str) + "\n").encode("utf-8")


def _append(fd: int, entry: dict) -> None:
    data = _line(entry)
    n = os.write(fd, data)
    if n != len(data):
        raise OSError(f"원장 줄 쓰기가 잘렸다 ({n} / {len(data)} B)")


def _base(kinds, detail) -> dict:
    global _ASEQ
    _ASEQ += 1
    e = {"bucket": _CUR["bucket"], "phase": _CUR["phase"], "pid": os.getpid(), "ppid": os.getppid(), "main": _MAIN_PID, "ptok": _PTOK,
         "aseq": _ASEQ, "t": time.monotonic(), "detail": dict(detail)}
    if kinds is not None:
        e["kinds"] = list(kinds)
    return e


def _line_problem(e) -> str | None:
    """원장 한 줄의 형식 — 틀리면 이유 (손상 줄)."""
    if not isinstance(e, dict):
        return "객체가 아니다"
    ev = e.get("ev")
    if ev not in EVENTS:
        return f"ev {ev!r}"
    for k in ("bucket", "phase", "ptok"):
        if not isinstance(e.get(k), str):
            return f"{k} 형식"
    for k in ("pid", "main"):
        if not _pos_int(e.get(k)):
            return f"{k} 형식"
    if not _int(e.get("ppid")) or e["ppid"] < 0:   # 부모가 다른 pid 이름공간이면 0 일 수 있다
        return "ppid 형식"
    t = e.get("t")
    if not isinstance(t, (int, float)) or isinstance(t, bool):
        return "t 형식"
    if ev in ("reserve", "block", "end"):
        ks = e.get("kinds")
        if not isinstance(ks, list) or not ks or any(k not in KINDS for k in ks) or len(set(ks)) != len(ks):
            return "kinds 형식"
    if ev in ("reserve", "block"):
        if not _pos_int(e.get("aseq")) or not isinstance(e.get("detail"), dict):
            return "aseq · detail 형식"
    if ev == "reserve" and e.get("res") != f"{e['ptok']}#{e['aseq']}":
        return "res 형식 (<ptok>#<aseq>)"
    if ev == "block" and not isinstance(e.get("cause"), str):
        return "cause 형식"
    if ev == "end":
        if not isinstance(e.get("res"), str) or e.get("outcome") not in OUTCOMES or not isinstance(e.get("extra"), dict):
            return "end 형식"
        if e.get("exc") is not None and not isinstance(e.get("exc"), str):
            return "exc 형식"
    if ev in ("child_start", "child_end") and not isinstance(e.get("detail"), dict):
        return "detail 형식"
    if ev == "child_end" and not _int(e.get("exitcode")):
        return "exitcode 형식"
    return None


def parse_ledger(data: bytes) -> tuple:
    """원장 바이트 → (줄 목록, 손상 목록). 줄 끝 없는 마지막 조각 · JSON 아님 · 형식 틀림 = 손상."""
    entries, probs = [], []
    if not data:
        return entries, probs
    parts = data.split(b"\n")
    if parts[-1] == b"":
        parts = parts[:-1]
    else:
        probs.append(f"마지막 줄이 줄바꿈으로 끝나지 않는다 ({len(parts[-1])} B)")
    for i, raw in enumerate(parts, 1):
        try:
            e = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as ex:
            probs.append(f"{i} 줄 JSON 아님 ({ex.__class__.__name__})")
            continue
        why = _line_problem(e)
        if why:
            probs.append(f"{i} 줄 {why}")
            continue
        entries.append(e)
    return entries, probs


def _load_bucket(bucket: str) -> tuple:
    """부모의 확인용 읽기 (공유 잠금) — 파일이 없으면 줄 0."""
    try:
        fd = os.open(str(ledger_path(bucket)), os.O_RDONLY | os.O_CLOEXEC)
    except FileNotFoundError:
        return [], []
    try:
        fcntl.flock(fd, fcntl.LOCK_SH)
        data = _read_all(fd)
    finally:
        os.close(fd)
    return parse_ledger(data)


def read_ledger(bucket: str | None = None) -> list:
    """자체 검증용 — 버킷 (기본: 지금 버킷) 원장의 줄. 손상이 있으면 예외."""
    entries, probs = _load_bucket(_CUR["bucket"] if bucket is None else bucket)
    if probs:
        raise RuntimeError(f"원장 손상: {probs[:3]}")
    return entries


def _tally(entries) -> dict:
    t = {"reserved": dict.fromkeys(KINDS, 0), "blocked": dict.fromkeys(KINDS, 0)}
    for e in entries:
        if e["ev"] in ("reserve", "block"):
            for k in e["kinds"]:
                t["reserved" if e["ev"] == "reserve" else "blocked"][k] += 1
    return t


# ======================================================================== 표 조회
def limits_for(bucket: str | None = None) -> dict:
    b = _CUR["bucket"] if bucket is None else bucket
    bl = _STATE["bucket_limits"]
    if _STATE["mode"] is None or bl is None:
        return zero_limits()
    if b == SESSION:
        return dict(bl["session"])
    if b.startswith(COLLECT_PREFIX):
        return dict(bl["collect"])
    run = _STATE["run"]
    if run is not None and b in run["allow"]:
        return dict(run["allow"][b]["limits"])
    return zero_limits()


def programs_for(bucket: str | None = None) -> list:
    b = _CUR["bucket"] if bucket is None else bucket
    run = _STATE["run"]
    if run is not None and b in run["allow"]:
        return list(run["allow"][b]["programs"])
    return []


# ======================================================================== K3 — argv 분류 · 프로그램 대조
def _public(info: dict) -> dict:
    return {k: v for k, v in info.items() if not k.startswith("_")}


def _python_argv(rest: list, cwd) -> dict:
    """해석기 뒤 인자 → python_c (코드 sha) · python_m (모듈 · 나머지) · python_script (경로 · 그때 바이트 sha) · other."""
    i = 0
    while i < len(rest):
        t = rest[i]
        if t == "-c":
            if i + 1 >= len(rest):
                return {"cls": "other", "why": "-c 뒤 코드 없음"}
            cb = rest[i + 1].encode("utf-8", "surrogateescape")
            return {"cls": "python_c", "code_sha256": sha256_bytes(cb), "code_bytes": len(cb), "code_head": rest[i + 1][:80], "_code": cb}
        if t == "-m":
            if i + 1 >= len(rest):
                return {"cls": "other", "why": "-m 뒤 모듈 없음"}
            return {"cls": "python_m", "module": rest[i + 1], "rest_head": [x[:200] for x in rest[i + 2:i + 40]], "_rest": list(rest[i + 2:])}
        if t in ("-W", "-X", "--check-hash-based-pycs"):
            i += 2
            continue
        if (t.startswith("-W") or t.startswith("-X")) and len(t) > 2:
            i += 1
            continue
        if t.startswith("-") and len(t) > 1 and not t.startswith("--") and set(t[1:]) <= _PY_FLAGS:
            i += 1
            continue
        if t.startswith("-"):
            return {"cls": "other", "why": f"모르는 해석기 인자 {t!r}"}
        p = Path(t)
        if not p.is_absolute():
            p = Path(cwd or os.getcwd()) / p
        try:
            b = p.read_bytes()
        except OSError as e:
            return {"cls": "python_script", "script": str(p), "script_sha256": None, "why": f"스크립트 읽기 실패 ({e.__class__.__name__})"}
        return {"cls": "python_script", "script": str(p), "script_sha256": sha256_bytes(b), "script_bytes": len(b)}
    return {"cls": "other", "why": "스크립트 · -c · -m 이 없다"}


def _classify_popen(args, kwargs) -> dict:
    """Popen 호출 → 분류 (git · 이 해석기의 -c / -m / 스크립트 · other). 이 해석기 = sys.executable 문자열 그대로 (봉인 venv 의 python 으로 돈다)."""
    try:
        ba = _POPEN_SIG.bind(None, *args, **kwargs)
    except TypeError as e:
        return {"cls": "other", "why": f"Popen 인자 결속 실패 ({e})", "git": False}
    a = ba.arguments
    raw = a.get("args")
    if not isinstance(raw, (str, bytes, os.PathLike, list, tuple)):
        # 반복자를 먼저 소비하면 원 Popen 이 빈 인자를 받는다 — 분류하지 않고 차단 쪽으로 (fail-closed)
        return {"cls": "other", "why": f"argv 가 목록 · 튜플 · 문자열 · 경로가 아니다 ({type(raw).__name__})", "git": False}
    try:
        argv = [os.fsdecode(raw)] if isinstance(raw, (str, bytes, os.PathLike)) else [os.fsdecode(x) for x in raw]
    except TypeError as e:
        return {"cls": "other", "why": f"argv 형식 ({e})", "git": False}
    cwd = a.get("cwd")
    info = {"argv0": argv[0] if argv else None, "argv_head": [x[:200] for x in argv[:12]], "argc": len(argv),
            "cwd": None if cwd is None else os.fsdecode(cwd), "start_new_session": bool(a.get("start_new_session", False)),
            "process_group": a.get("process_group"), "git": bool(argv) and os.path.basename(argv[0]) == "git"}
    if a.get("shell", False):
        return dict(info, cls="other", why="shell=True")
    if a.get("executable") is not None:
        return dict(info, cls="other", why=f"executable 인자 {os.fsdecode(a['executable'])!r}")
    if not argv:
        return dict(info, cls="other", why="빈 argv")
    if info["git"]:
        return dict(info, cls="git")
    if argv[0] != sys.executable:
        return dict(info, cls="other", why=f"argv[0] {argv[0]!r} — git · 이 해석기 ({sys.executable}) 밖")
    return dict(info, **_python_argv(argv[1:], info["cwd"]))


def _contains_run(seq: list, run: list) -> bool:
    n = len(run)
    return n == 0 or any(seq[i:i + n] == run for i in range(len(seq) - n + 1))


def program_matches(info: dict, spec: dict) -> bool:
    c = spec.get("class")
    if c == "git":
        return info.get("cls") == "git"
    if c == "python_c":
        return info.get("cls") == "python_c" and info.get("code_sha256") == spec.get("code_sha256")
    if c == "python_c_suffix":
        if info.get("cls") != "python_c":
            return False
        b, n = info.get("_code") or b"", spec.get("suffix_bytes")
        if not _pos_int(n) or len(b) < n or sha256_bytes(b[-n:]) != spec.get("suffix_sha256"):
            return False
        try:
            head = b[:-n].decode("utf-8")
        except UnicodeDecodeError:
            return False
        return re.fullmatch(spec.get("head_fullmatch", "(?!)"), head) is not None
    if c == "python_script":
        return info.get("cls") == "python_script" and info.get("script_sha256") is not None and info.get("script_sha256") == spec.get("sha256")
    if c == "python_m":
        return (info.get("cls") == "python_m" and info.get("module") == spec.get("module")
                and _contains_run(info.get("_rest") or [], list(spec.get("require_args") or [])))
    return False


def _program_allowed(info, bucket) -> tuple:
    names = programs_for(bucket)
    specs = _STATE["programs"] or {}
    for name in names:
        spec = specs.get(name)
        if spec is not None and program_matches(info or {}, spec):
            return True, name, None
    i = info or {}
    ident = i.get("why") or i.get("code_sha256") or i.get("script_sha256") or i.get("module") or i.get("argv0")
    return False, None, f"{i.get('cls')} ({ident}) — 이 nodeid 의 허용 {names}"


# ======================================================================== 호출 전 · 뒤
class _Token:
    __slots__ = ("res", "kinds", "bucket")

    def __init__(self, res, kinds, bucket):
        self.res, self.kinds, self.bucket = res, kinds, bucket


def _check(kinds, popen_info, tal, bucket) -> tuple:
    """남은 상한 (K3 · K6 은 둘 다) · K3 프로그램 → (원인 또는 None, 맞은 프로그램 이름)."""
    lim = limits_for(bucket)
    for k in kinds:
        if tal["reserved"][k] + 1 > lim[k]:
            rest = {kk: lim[kk] - tal["reserved"][kk] for kk in kinds}
            return f"{k} 상한 {lim[k]} — 이미 예약 {tal['reserved'][k]} (시도 종류 {list(kinds)} · 남은 상한 {rest})", None
    if "K3" in kinds:
        ok, name, why = _program_allowed(popen_info, bucket)
        if not ok:
            return f"K3 허용 밖 프로그램 — {why}", None
        return None, name
    return None, None


def _block_text(entry: dict) -> str:
    return (f"c4a 계수기 차단 — {entry.get('kinds')} · {entry.get('bucket')} · 단계 {entry.get('phase')} · pid {entry.get('pid')} · "
            f"{entry.get('cause')} (원 함수는 실행하지 않았다)")


def _before(kinds, detail, *, popen_info=None, force_cause=None) -> _Token:
    """분류 뒤 · 원 함수 전: 잠금 → 확인 → reserve (통과) 또는 block + CallBlocked (위반 · 원 함수 미실행)."""
    with _PLOCK:
        base = _base(kinds, detail)
        bucket = base["bucket"]
        if _STATE["ledger_dir"] is None:
            entry = dict(base, ev="block", cause=force_cause or "계수기 준비 전 (pytest_configure 전 · 표 없음) — 모든 K 0", counts=None)
            _PRE_BLOCKS.append(entry)
        else:
            entry, counts = None, None
            try:
                fd = os.open(str(ledger_path(bucket)), os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_CLOEXEC, 0o644)
            except OSError as e:
                entry = dict(base, ev="block", cause=force_cause or f"원장 열기 실패 ({e.__class__.__name__}: {e})", counts=None)
                _WRITE_FAILS.append({"bucket": bucket, "what": "block", "entry": entry, "error": f"{e.__class__.__name__}: {e}"})
            else:
                try:
                    cause = force_cause
                    try:
                        fcntl.flock(fd, fcntl.LOCK_EX)
                        found, probs = parse_ledger(_read_all(fd))
                        tal = _tally(found)
                        counts = {k: {"reserved": tal["reserved"][k], "blocked": tal["blocked"][k]} for k in KINDS}
                        if cause is None and probs:
                            cause = f"원장 손상 — {probs[0]}"
                        if cause is None:
                            cause, prog = _check(kinds, popen_info, tal, bucket)
                            if prog is not None:
                                base["detail"]["program"] = prog
                        if cause is None:
                            res = dict(base, ev="reserve", res=f"{base['ptok']}#{base['aseq']}")
                            try:
                                _append(fd, res)
                                return _Token(res["res"], list(kinds), bucket)
                            except OSError as e:
                                cause = f"예약 기록 실패 ({e.__class__.__name__}: {e}) — 기록하지 못한 호출은 내보내지 않는다"
                    except Exception as e:  # noqa: BLE001 — 잠금 · 읽기 · 계수기 자신의 오류도 차단 (fail-closed)
                        cause = cause or f"계수기 확인 오류 ({e.__class__.__name__}: {e})"
                    entry = dict(base, ev="block", cause=cause, counts=counts)
                    try:
                        _append(fd, entry)
                    except OSError as e:
                        _WRITE_FAILS.append({"bucket": bucket, "what": "block", "entry": entry, "error": f"{e.__class__.__name__}: {e}"})
                finally:
                    os.close(fd)   # flock 도 함께 풀린다
    raise CallBlocked(_block_text(entry))


def _after(tok: _Token, outcome: str, *, exc=None, extra=None) -> None:
    """원 함수 뒤 — end 한 줄 (returned · raised). 실패는 기록만 (원 예외를 가리지 않는다 · 부모 대조가 실패로 정한다)."""
    with _PLOCK:
        entry = {"ev": "end", "res": tok.res, "kinds": list(tok.kinds), "bucket": tok.bucket, "phase": _CUR["phase"], "pid": os.getpid(),
                 "ppid": os.getppid(), "main": _MAIN_PID, "ptok": _PTOK, "t": time.monotonic(), "outcome": outcome,
                 "exc": None if exc is None else type(exc).__name__, "extra": dict(extra or {})}
        try:
            fd = os.open(str(ledger_path(tok.bucket)), os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_CLOEXEC, 0o644)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
                _append(fd, entry)
            finally:
                os.close(fd)
        except Exception as e:  # noqa: BLE001
            _WRITE_FAILS.append({"bucket": tok.bucket, "what": "end", "entry": entry, "error": f"{e.__class__.__name__}: {e}"})


def _child_event(ev: str, detail: dict, exitcode=None) -> None:
    """fork 자식의 시작 · 끝 기록 (물려받은 버킷 · 단계). 시작 기록 실패는 예외 → popen_fork 의 finally 가 os._exit(1) (대상 실행 없음)."""
    with _PLOCK:
        entry = {"ev": ev, "bucket": _CUR["bucket"], "phase": _CUR["phase"], "pid": os.getpid(), "ppid": os.getppid(), "main": _MAIN_PID,
                 "ptok": _PTOK, "t": time.monotonic(), "detail": dict(detail)}
        if ev == "child_end":
            entry["exitcode"] = exitcode
        fd = os.open(str(ledger_path(entry["bucket"])), os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_CLOEXEC, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            _append(fd, entry)
        finally:
            os.close(fd)


# ======================================================================== /proc
def _proc_stat(pid: int):
    """(상태 · pgrp · starttime) 또는 None (소멸). 그 밖 읽기 오류는 그대로 올린다 (관측 불능을 끝으로 보지 않는다)."""
    try:
        b = Path(f"/proc/{pid}/stat").read_bytes()
    except (FileNotFoundError, ProcessLookupError):
        return None
    rest = b[b.rindex(b")") + 2:].split()
    return rest[0].decode("ascii"), int(rest[2]), int(rest[19])


def _starttime(pid):
    try:
        st = _proc_stat(pid)
    except Exception:  # noqa: BLE001
        return None
    return None if st is None else st[2]


def _alive(pid: int, starttime) -> bool:
    st = _proc_stat(pid)
    if st is None or (starttime is not None and st[2] != starttime):
        return False       # 소멸 · pid 재사용
    return st[0] not in ("Z", "X")


def _group_alive(pgid: int) -> tuple:
    alive, errors = [], []
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            st = _proc_stat(int(d.name))
        except Exception as e:  # noqa: BLE001
            errors.append(f"{d.name}: {e.__class__.__name__}")
            continue
        if st is not None and st[1] == pgid and st[0] not in ("Z", "X"):
            alive.append(int(d.name))
    return alive, errors


def _end_checks(children: list, deadline: float) -> list:
    """분리 해석기 자식 — 끝났는가 · 새 세션 · 그룹으로 띄웠으면 그 그룹에 살아 있는 구성원이 없는가 (기한까지 기다림)."""
    pending = list(children)
    while True:
        status = []
        for c in pending:
            try:
                a = _alive(c["pid"], c.get("starttime"))
                g, errs = _group_alive(c["pgid"]) if _pos_int(c.get("pgid")) else ([], [])
            except Exception as e:  # noqa: BLE001
                status.append((c, f"관측 오류 {e.__class__.__name__}: {e}"))
                continue
            if errs:
                status.append((c, f"그룹 관측 오류 {errs[:3]}"))
            elif a:
                status.append((c, "자식이 끝나지 않았다"))
            elif g:
                status.append((c, f"그룹 {c['pgid']} 에 살아 있는 구성원 {g[:5]}"))
        if not status or time.monotonic() >= deadline:
            return [f"분리 해석기 자식 pid {c['pid']} ({c.get('cls')}) — {why}" for c, why in status]
        pending = [c for c, _ in status]
        time.sleep(POLL_S)


# ======================================================================== 감싸기
def _wrap_func(orig, kind: str, label: str, detail_fn=None):
    @functools.wraps(orig)
    def counted(*args, **kwargs):
        detail = {"func": label}
        if detail_fn is not None:
            try:
                detail.update(detail_fn(args, kwargs))
            except Exception:  # noqa: BLE001 — 요약 실패는 분류를 바꾸지 않는다
                detail["detail_error"] = True
        tok = _before((kind,), detail)
        try:
            out = orig(*args, **kwargs)
        except BaseException as e:
            _after(tok, "raised", exc=e)
            raise
        _after(tok, "returned")
        return out

    counted._c4a = kind
    return counted


def _k1_detail(args, kwargs) -> dict:
    return {"method": str(kwargs.get("method"))[:40]}


def _k4_detail(args, kwargs) -> dict:
    pid = args[0] if args else None
    sig = args[1] if len(args) > 1 else None
    return {"target": pid if _int(pid) else repr(pid)[:40], "sig": int(sig) if isinstance(sig, int) else repr(sig)[:40]}


_ORIG_POPEN = subprocess.Popen
_POPEN_SIG = inspect.signature(_ORIG_POPEN.__init__)


class CountedPopen(_ORIG_POPEN):
    """K3 (git 이면 + K6) — 생성 전에 분류 · 확인 · 예약 (위반이면 원 생성 없음). 하위 클래스라 isinstance(…, 원 Popen) 이 그대로다."""

    _c4a = "K3"

    def __init__(self, *args, **kwargs):
        info = _classify_popen(args, kwargs)
        kinds = ("K3", "K6") if info.get("git") else ("K3",)
        tok = _before(kinds, {"func": "subprocess.Popen", **_public(info)}, popen_info=info)
        try:
            super().__init__(*args, **kwargs)
        except BaseException as e:
            _after(tok, "raised", exc=e)
            raise
        pid, pg = self.pid, info.get("process_group")
        if info.get("start_new_session"):
            pgid = pid
        elif _int(pg) and pg >= 0:
            pgid = pid if pg == 0 else pg
        else:
            pgid = None
        _after(tok, "returned", extra={"child_pid": pid, "pgid": pgid, "starttime": _starttime(pid), "cls": info.get("cls"),
                                       "out_of_scope": OUT_OF_SCOPE})


_ORIG_START = multiprocessing.process.BaseProcess.start
_ORIG_BOOT = multiprocessing.process.BaseProcess._bootstrap


def _start_method(proc) -> str:
    m = getattr(proc, "_start_method", None)
    if m is None:
        m = multiprocessing.context._default_context.get_start_method(allow_none=False)
    return str(m)


@functools.wraps(_ORIG_START)
def _counted_start(self):
    """K5 — fork 문맥만 (spawn / forkserver 는 자식에 계수기가 없어 허용표와 무관하게 차단 · 원 start 미실행)."""
    method = _start_method(self)
    detail = {"func": "multiprocessing.process.BaseProcess.start", "context": method, "target": _qual(getattr(self, "_target", None)),
              "name": getattr(self, "name", None)}
    force = None if method == "fork" else f"{method} 문맥 — fork 만 허용 (자식에 계수기 없음 · 허용표와 무관하게 차단)"
    tok = _before(("K5",), detail, force_cause=force)
    try:
        _ORIG_START(self)
    except BaseException as e:
        _after(tok, "raised", exc=e)
        raise
    pid = self.pid
    _after(tok, "returned", extra={"child_pid": pid, "starttime": _starttime(pid), "context": method})
    if os.getpid() == _MAIN_PID:
        _PROCS.setdefault(tok.bucket, []).append(self)


_counted_start._c4a = "K5"


@functools.wraps(_ORIG_BOOT)
def _counted_bootstrap(self, *args, **kwargs):
    """fork 자식 안 — 시작 기록 (실패하면 대상 실행 없이 끝) → 원 _bootstrap → 끝 기록 (exitcode). 신호로 죽으면 끝 기록이 없다."""
    _child_event("child_start", {"name": getattr(self, "name", None), "target": _qual(getattr(self, "_target", None))})
    code = _ORIG_BOOT(self, *args, **kwargs)
    try:
        _child_event("child_end", {}, exitcode=code if _int(code) else -999)
    except BaseException:  # noqa: BLE001 — 끝 기록 실패는 부모 대조가 실패로 정한다
        pass
    return code


_counted_bootstrap._c4a = "K5"


def _install_attr(owner, attr: str, label: str, wrapper) -> None:
    setattr(owner, attr, wrapper)
    _INSTALLED.append((owner, attr, label, wrapper))


def _install() -> None:
    w = _wrap_func(scipy.optimize.minimize, "K1", "scipy.optimize.minimize", _k1_detail)
    _ORIG["scipy.optimize.minimize"] = scipy.optimize.minimize
    _install_attr(scipy.optimize, "minimize", "scipy.optimize.minimize", w)
    w = _wrap_func(pymoo.optimize.minimize, "K2", "pymoo.optimize.minimize")
    _ORIG["pymoo.optimize.minimize"] = pymoo.optimize.minimize
    _install_attr(pymoo.optimize, "minimize", "pymoo.optimize.minimize", w)
    _ORIG["subprocess.Popen"] = _ORIG_POPEN
    _install_attr(subprocess, "Popen", "subprocess.Popen", CountedPopen)
    for name in ("kill", "killpg"):
        orig = getattr(os, name)
        w = _wrap_func(orig, "K4", f"os.{name}", _k4_detail)
        _ORIG[f"os.{name}"] = orig
        _install_attr(os, name, f"os.{name}", w)
        if getattr(posix, name, None) is orig:
            _install_attr(posix, name, f"posix.{name}", w)
    _ORIG["multiprocessing.process.BaseProcess.start"] = _ORIG_START
    _install_attr(multiprocessing.process.BaseProcess, "start", "multiprocessing.process.BaseProcess.start", _counted_start)
    _ORIG["multiprocessing.process.BaseProcess._bootstrap"] = _ORIG_BOOT
    _install_attr(multiprocessing.process.BaseProcess, "_bootstrap", "multiprocessing.process.BaseProcess._bootstrap", _counted_bootstrap)
    try:
        pandas_base = importlib.import_module("pandas.io.excel._base")
    except ImportError:
        pandas_base = None
    for label, owners in (("openpyxl.load_workbook", ((openpyxl, "load_workbook"), (openpyxl, "open"), (openpyxl.reader.excel, "load_workbook"))),
                          ("pandas.read_excel", ((pandas, "read_excel"), (pandas.io.excel, "read_excel"), (pandas_base, "read_excel")))):
        orig = getattr(owners[0][0], owners[0][1])
        w = _wrap_func(orig, "K7", label)
        _ORIG[label] = orig
        for owner, attr in owners:
            if owner is not None and getattr(owner, attr, None) is orig:
                _install_attr(owner, attr, f"{owner.__name__}.{attr}", w)
    os.register_at_fork(after_in_child=_after_fork_child)


_install()


def integrity_problems() -> list:
    """설치 상태 — 감싼 자리가 지금도 감싸기인가 (시험이 바꿔 놓고 되돌리지 않으면 계수 밖 창이 생긴다)."""
    return [f"{label} 가 계수 감싸기가 아니다 ({type(getattr(owner, attr, None)).__name__})"
            for owner, attr, label, w in _INSTALLED if getattr(owner, attr, None) is not w]


def originals() -> dict:
    """자체 검증용 — 보관한 원본 객체 (표시 → 객체) 사본."""
    return dict(_ORIG)


def installed() -> list:
    return [label for _, _, label, _ in _INSTALLED]


# ======================================================================== 별칭 감사
def alias_audit() -> list:
    """수집 뒤 · 첫 시험 전 — 적재된 대상 모듈의 전역 · 함수 `__defaults__` · `__kwdefaults__` · 클래스 속성 (한 단계 안의 목록 · 사전 · partial 포함)
    이 보관한 원본 객체를 가리키면 그 자리 (미계측 별칭)."""
    originals_by_id = {id(o): (label, o) for label, o in _ORIG.items()}
    found = []

    def hit(where, v) -> bool:
        r = originals_by_id.get(id(v))
        if r is not None and r[1] is v:
            found.append({"where": where, "original": r[0]})
            return True
        return False

    def scan(where, v, depth) -> None:
        if hit(where, v) or depth <= 0:
            return
        if isinstance(v, (list, tuple, set, frozenset)):
            for i, x in enumerate(list(v)[:512]):
                scan(f"{where}[{i}]", x, depth - 1)
        elif isinstance(v, dict):
            for k, x in list(v.items())[:512]:
                scan(f"{where}[{k!r}]", x, depth - 1)
        elif isinstance(v, functools.partial):
            scan(f"{where}.func", v.func, 0)
            for i, x in enumerate(v.args):
                scan(f"{where}.args[{i}]", x, 0)
            for k, x in (v.keywords or {}).items():
                scan(f"{where}.keywords[{k!r}]", x, 0)

    def scan_func(where, f) -> None:
        for i, d in enumerate(getattr(f, "__defaults__", None) or ()):
            scan(f"{where}.__defaults__[{i}]", d, 1)
        for k, d in (getattr(f, "__kwdefaults__", None) or {}).items():
            scan(f"{where}.__kwdefaults__[{k!r}]", d, 1)

    for name, mod in sorted(list(sys.modules.items()), key=lambda kv: kv[0]):
        if mod is None or not is_target_module(name):
            continue
        try:
            g = dict(vars(mod))
        except TypeError:
            continue
        for k, v in g.items():
            w = f"{name}.{k}"
            scan(w, v, 1)
            if isinstance(v, types.FunctionType):
                scan_func(w, v)
            elif isinstance(v, type) and getattr(v, "__module__", None) == name:
                for ck, cv in list(vars(v).items()):
                    cw = f"{w}.{ck}"
                    scan(cw, cv, 1)
                    f = cv.__func__ if isinstance(cv, (staticmethod, classmethod)) else cv
                    if isinstance(f, types.FunctionType):
                        scan_func(cw, f)
    return found


# ======================================================================== 대조
def reconcile_bucket(bucket: str, entries: list, *, limits: dict, fork_exit: dict) -> dict:
    """버킷 하나 — 예약 = 반환 + 예외 + 미종료 · 끝은 예약 하나에 하나 · 예약 ≤ 상한 · 미종료는 신호로 끝난 fork 자식의 것만 · fork 자식의
    시작 / 끝 기록 · 알 수 없는 프로세스 0. 차단은 따로 (`blocks` — 보고 단계에서 이미 실패로 반영)."""
    kinds = {k: dict.fromkeys(("attempts", "reserved", "blocked", "returned", "raised", "unfinished"), 0) for k in KINDS}
    probs, blocks, phases, oos = [], [], {}, []
    reserves, ends, starts, finishes, k5 = {}, {}, {}, {}, {}
    pids = set()
    for e in entries:
        pids.add(e["pid"])
        if e["bucket"] != bucket:
            probs.append(f"다른 버킷의 줄 ({e['bucket']})")
        if e["main"] != _MAIN_PID:
            probs.append(f"다른 세션의 줄 (main {e['main']})")
        ev = e["ev"]
        if ev == "reserve":
            if e["res"] in reserves:
                probs.append(f"예약 번호 중복 {e['res']}")
            reserves[e["res"]] = e
            for k in e["kinds"]:
                kinds[k]["reserved"] += 1
                ph = phases.setdefault(e["phase"], {})
                ph[k] = ph.get(k, 0) + 1
        elif ev == "block":
            for k in e["kinds"]:
                kinds[k]["blocked"] += 1
            blocks.append({"kinds": e["kinds"], "phase": e["phase"], "pid": e["pid"], "ptok": e["ptok"], "aseq": e["aseq"],
                           "cause": e["cause"], "detail": e["detail"], "counts": e.get("counts")})
        elif ev == "end":
            ends.setdefault(e["res"], []).append(e)
        elif ev == "child_start":
            starts.setdefault(e["pid"], []).append(e)
        else:
            finishes.setdefault(e["pid"], []).append(e)
    for res, lst in ends.items():
        r = reserves.get(res)
        if r is None:
            probs.append(f"예약 없는 끝 {res}")
            continue
        if len(lst) != 1:
            probs.append(f"끝이 {len(lst)} 줄 {res}")
        e = lst[0]
        if e["kinds"] != r["kinds"] or e["pid"] != r["pid"] or e["ptok"] != r["ptok"]:
            probs.append(f"예약-끝 종류 · 프로세스 불일치 {res}")
        for k in r["kinds"]:
            kinds[k]["returned" if e["outcome"] == "returned" else "raised"] += 1
        x = e.get("extra") or {}
        if e["outcome"] == "returned" and _pos_int(x.get("child_pid")):
            if "K5" in r["kinds"]:
                k5[x["child_pid"]] = x
            if "K3" in r["kinds"]:
                oos.append({"pid": x["child_pid"], "pgid": x.get("pgid"), "starttime": x.get("starttime"), "cls": x.get("cls"),
                            "program": (r["detail"] or {}).get("program"), "by_pid": r["pid"], "note": x.get("out_of_scope", OUT_OF_SCOPE)})
    children = []
    for cp, x in k5.items():
        st, fi = starts.get(cp, []), finishes.get(cp, [])
        code = fork_exit.get(cp)
        children.append({"pid": cp, "start_records": len(st), "end_records": len(fi), "exitcode_observed": code,
                         "exitcode_recorded": fi[0]["exitcode"] if fi else None, "context": x.get("context")})
        if len(st) != 1:
            probs.append(f"fork 자식 pid {cp} 의 시작 기록 {len(st)} 줄 (1 이어야 한다)")
        if len(fi) > 1:
            probs.append(f"fork 자식 pid {cp} 의 끝 기록 {len(fi)} 줄")
        if not fi and not (_int(code) and code < 0):
            probs.append(f"fork 자식 pid {cp} 의 끝 기록이 없는데 신호 종료가 아니다 (관측 exitcode {code})")
    for cp in starts:
        if cp not in k5:
            probs.append(f"K5 기록 없는 자식 시작 pid {cp}")
    for res, r in reserves.items():
        if res in ends:
            continue
        for k in r["kinds"]:
            kinds[k]["unfinished"] += 1
        pid, code = r["pid"], fork_exit.get(r["pid"])
        if not (pid in k5 and not finishes.get(pid) and _int(code) and code < 0):
            probs.append(f"끝 없는 예약 {res} ({r['kinds']} · pid {pid}) — 미종료는 신호로 끝난 fork 자식의 것만 허용")
    for pid in sorted(pids):
        if pid != _MAIN_PID and pid not in k5:
            probs.append(f"알 수 없는 프로세스 pid {pid} 의 줄 (부모의 K5 기록 없음)")
    for k in KINDS:
        kinds[k]["attempts"] = kinds[k]["reserved"] + kinds[k]["blocked"]
        if kinds[k]["reserved"] > limits.get(k, 0):
            probs.append(f"{k} 예약 {kinds[k]['reserved']} > 상한 {limits.get(k, 0)}")
    return {"kinds": kinds, "limits": dict(limits), "blocks": blocks, "phases": phases, "fork_children": children, "out_of_scope": oos,
            "problems": probs}


def tally(bucket: str | None = None) -> dict:
    """자체 검증용 — 버킷 (기본: 지금 버킷) 의 종류별 시도 · 예약 · 차단 · 반환 · 예외 · 미종료."""
    b = _CUR["bucket"] if bucket is None else bucket
    entries = read_ledger(b)
    return reconcile_bucket(b, entries, limits=limits_for(b), fork_exit=_FORK_EXIT.get(b, {}))["kinds"]


def _fork_checks(bucket: str) -> list:
    """부모가 시작한 fork 자식 — 끝났는가 (mp 의 poll 로 거두며 exitcode 를 본다 · 살아 있으면 실패)."""
    reasons, codes = [], _FORK_EXIT.setdefault(bucket, {})
    for p in _PROCS.pop(bucket, []):
        try:
            code = p.exitcode
        except Exception as e:  # noqa: BLE001
            reasons.append(f"fork 자식 pid {p.pid} 관측 오류 {e.__class__.__name__}: {e}")
            codes[p.pid] = None
            continue
        codes[p.pid] = code
        if code is None:
            reasons.append(f"teardown 에 살아 있는 fork 자식 pid {p.pid}")
    return reasons


def _take_write_fails(bucket: str) -> list:
    out = [w for w in _WRITE_FAILS if w["bucket"] == bucket]
    _WRITE_FAILS[:] = [w for w in _WRITE_FAILS if w["bucket"] != bucket]
    return [f"원장 쓰기 실패 ({w['what']}) — {w['error']}" for w in out]


def _phase_end_reasons(nodeid: str, when: str) -> list:
    reasons = []
    if when == "teardown":
        reasons += _fork_checks(nodeid)
    try:
        entries, probs = _load_bucket(nodeid)
    except Exception as e:  # noqa: BLE001
        return reasons + [f"원장 읽기 실패 {e.__class__.__name__}: {e}"]
    reasons += [f"원장 손상 — {p}" for p in probs[:5]]
    for e in entries:
        if e["ev"] == "block":
            key = (e["bucket"], e["ptok"], e["aseq"])
            if key not in _REPORTED:
                _REPORTED.add(key)
                reasons.append(f"차단 — {e['kinds']} · 단계 {e['phase']} · pid {e['pid']} · {e['cause']}")
    reasons += _take_write_fails(nodeid)
    if when == "teardown":
        rec = reconcile_bucket(nodeid, entries, limits=limits_for(nodeid), fork_exit=_FORK_EXIT.get(nodeid, {}))
        reasons += _end_checks(rec["out_of_scope"], time.monotonic() + END_GRACE_S)
        _RECON[nodeid] = rec
        reasons += rec["problems"]
        reasons += [f"설치 상태 — {x}" for x in integrity_problems()]
    return reasons


def _stop(session, why: str) -> None:
    if session is not None and not session.shouldstop:
        session.shouldstop = why
    if not _STATE["stopped"]:
        _STATE["stopped"] = why


def _fail_report(rep, reasons: list) -> None:
    text = "c4a 계수기 — " + " | ".join(reasons)
    if hasattr(rep, "wasxfail"):
        del rep.wasxfail
    if rep.outcome != "failed":
        rep.outcome = "failed"
        rep.longrepr = text
    else:
        rep.sections.append(("c4a 계수기", text))


def _is_selfcheck(nodeid: str) -> bool:
    f = _STATE["selfcheck_file"]
    return bool(f) and nodeid.startswith(f"{f}::")


# ======================================================================== 표 읽기 · 형식
def read_table(path: Path, want_sha) -> tuple:
    """표 파일 → (문서 또는 None, 바이트 sha, 문제). sha 인자 형식 → 일반 파일 → 바이트 sha = 인자 → JSON 객체 (sha 가 다르면 내용을 읽지 않는다)."""
    if not _hex64(want_sha):
        return None, None, [f"{path}: sha256 인자 형식 (소문자 16 진 64 자): {want_sha!r}"]
    try:
        st = os.lstat(path)
    except OSError as e:
        return None, None, [f"{path}: 없음 ({e.__class__.__name__})"]
    if not stat.S_ISREG(st.st_mode):
        return None, None, [f"{path}: 일반 파일이 아니다 (링크 · 폴더)"]
    b = Path(path).read_bytes()
    sha = sha256_bytes(b)
    if sha != want_sha:
        return None, sha, [f"{path}: sha256 {sha} ≠ 인자 {want_sha}"]
    try:
        doc = json.loads(b.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        return None, sha, [f"{path}: JSON 아님 ({e.__class__.__name__})"]
    if not isinstance(doc, dict):
        return None, sha, [f"{path}: 객체가 아니다"]
    return doc, sha, []


def _limits_problems(lim, where: str) -> list:
    if not isinstance(lim, dict) or set(lim) != set(KINDS):
        return [f"{where}: limits 의 키는 K1–K7 정확히"]
    bad = [k for k in KINDS if not _int(lim[k]) or lim[k] < 0]
    if bad:
        return [f"{where}: limits {bad} 는 0 이상 정수 (bool 아님)"]
    probs = []
    if lim["K6"] > lim["K3"]:
        probs.append(f"{where}: K6 {lim['K6']} > K3 {lim['K3']} (K6 ⊂ K3)")
    if lim["K7"] != 0:
        probs.append(f"{where}: K7 {lim['K7']} — R6 은 모든 곳 0")
    return probs


def _bucket_problems(b, where: str) -> list:
    if not isinstance(b, dict) or set(b) != {"collect", "session"}:
        return [f"{where}: buckets 는 collect · session 둘 정확히"]
    probs = []
    for name in ("collect", "session"):
        lim = b[name]
        if not isinstance(lim, dict) or set(lim) != set(KINDS):
            probs.append(f"{where}: 버킷 {name} 의 키는 K1–K7 정확히")
            continue
        for k in KINDS:
            if not _int(lim[k]) or lim[k] != 0:
                probs.append(f"{where}: 버킷 {name} 의 {k} = {lim[k]!r} — 0 이어야 한다 (R7)")
    return probs


def _program_spec_problems(name, spec) -> list:
    if not isinstance(name, str) or not name or not isinstance(spec, dict) or spec.get("class") not in PROGRAM_CLASSES:
        return [f"프로그램 {name!r}: class ∈ {PROGRAM_CLASSES}"]
    c = spec["class"]
    if c == "python_c" and not _hex64(spec.get("code_sha256")):
        return [f"프로그램 {name}: code_sha256"]
    if c == "python_c_suffix":
        if not _hex64(spec.get("suffix_sha256")) or not _pos_int(spec.get("suffix_bytes")) or not isinstance(spec.get("head_fullmatch"), str):
            return [f"프로그램 {name}: suffix_sha256 · suffix_bytes · head_fullmatch"]
        try:
            re.compile(spec["head_fullmatch"])
        except re.error as e:
            return [f"프로그램 {name}: head_fullmatch ({e})"]
    if c == "python_script" and not _hex64(spec.get("sha256")):
        return [f"프로그램 {name}: sha256"]
    if c == "python_m" and (not isinstance(spec.get("module"), str) or not isinstance(spec.get("require_args"), list)
                            or not all(isinstance(x, str) for x in spec["require_args"])):
        return [f"프로그램 {name}: module · require_args"]
    return []


def _programs_problems(programs) -> list:
    if not isinstance(programs, dict):
        return ["programs 는 사전"]
    probs = []
    for name, spec in programs.items():
        probs += _program_spec_problems(name, spec)
    return probs


def validate_collect_table(doc: dict) -> list:
    """수집 전용 표 (`C4A_ALLOW_COLLECT`) — 키 정확히 · collect · session 버킷 K1–K7 = 0 · nodeid 행 0."""
    probs = []
    extra = set(doc) - {"kind", "schema", "kinds", "buckets", "rows", "note"}
    if extra:
        probs.append(f"수집 전용 표에 모르는 키 {sorted(extra)} (nodeid 행 · 실행용 키는 둘 수 없다)")
    if doc.get("schema") != SCHEMA or doc.get("kinds") != list(KINDS):
        probs.append(f"수집 전용 표: schema {SCHEMA} · kinds K1–K7")
    probs += _bucket_problems(doc.get("buckets"), "수집 전용 표")
    if doc.get("rows", []) != []:
        probs.append("수집 전용 표에 nodeid 행이 있다 (0 이어야 한다)")
    return probs


def validate_function_table(doc: dict) -> list:
    """함수표 (`C4A_ALLOW_TABLE`) — 행 (파일 · 함수 · limits · programs) · 규칙 · 버킷 0 · 프로그램 · 허용 건너뜀 · 자체 검증 파일."""
    need = {"kind", "schema", "kinds", "buckets", "rows", "programs", "allowed_collect_skips", "selfcheck_file"}
    probs = [f"함수표에 {k} 가 없다" for k in sorted(need - set(doc))]
    if probs:
        return probs
    if doc["schema"] != SCHEMA or doc["kinds"] != list(KINDS):
        probs.append(f"schema {SCHEMA} · kinds K1–K7")
    probs += _bucket_problems(doc["buckets"], "함수표")
    probs += _programs_problems(doc["programs"])
    if not isinstance(doc["allowed_collect_skips"], list) or not all(isinstance(x, str) for x in doc["allowed_collect_skips"]):
        probs.append("allowed_collect_skips 는 문자열 목록")
    if not isinstance(doc["selfcheck_file"], str):
        probs.append("selfcheck_file 은 문자열")
    rows, seen = doc["rows"], set()
    if not isinstance(rows, list):
        return probs + ["rows 는 목록"]
    for i, r in enumerate(rows):
        if not isinstance(r, dict) or not isinstance(r.get("file"), str) or not isinstance(r.get("function"), str):
            probs.append(f"행 {i}: file · function")
            continue
        where = f"행 {r['file']}::{r['function']}"
        key = (r["file"], r["function"])
        if key in seen:
            probs.append(f"{where}: 중복")
        seen.add(key)
        probs += _limits_problems(r.get("limits"), where)
        pr = r.get("programs")
        if not isinstance(pr, list) or not all(isinstance(x, str) and x in (doc["programs"] if isinstance(doc["programs"], dict) else {})
                                                for x in pr):
            probs.append(f"{where}: programs 는 programs 의 이름 목록")
        elif isinstance(r.get("limits"), dict) and _int(r["limits"].get("K3")) and r["limits"]["K3"] > 0 and not pr:
            probs.append(f"{where}: K3 > 0 인데 허용 프로그램이 없다")
    return probs


def validate_run_table(doc: dict) -> list:
    """실행용 표 (`C4A_ALLOW_RUN`) — source_table_sha256 · nodeids (순서 목록) · nodeids_sha256 (= 목록 바이트 sha · 다시 계산) · nodeid 마다
    limits · programs · 버킷 0."""
    need = {"kind", "schema", "kinds", "source_table_sha256", "source_collect_sha256", "nodeids", "nodeids_sha256", "buckets", "programs",
            "allow", "selfcheck_file"}
    probs = [f"실행용 표에 {k} 가 없다" for k in sorted(need - set(doc))]
    if probs:
        return probs
    if doc["schema"] != SCHEMA or doc["kinds"] != list(KINDS):
        probs.append(f"schema {SCHEMA} · kinds K1–K7")
    for k in ("source_table_sha256", "source_collect_sha256", "nodeids_sha256"):
        if not _hex64(doc[k]):
            probs.append(f"{k} 형식")
    ids = doc["nodeids"]
    if not isinstance(ids, list) or not ids or not all(isinstance(n, str) and n for n in ids) or len(set(ids)) != len(ids):
        return probs + ["nodeids 는 비지 않은 · 겹치지 않는 문자열 목록"]
    got = sha256_bytes(nodeids_bytes(ids))
    if got != doc["nodeids_sha256"]:
        probs.append(f"nodeids_sha256 {doc['nodeids_sha256']} ≠ nodeids 목록 바이트 (NODEIDS_A.txt 꼴) 의 sha256 {got}")
    probs += _bucket_problems(doc["buckets"], "실행용 표")
    probs += _programs_problems(doc["programs"])
    if not isinstance(doc["selfcheck_file"], str):
        probs.append("selfcheck_file 은 문자열")
    allow = doc["allow"]
    if not isinstance(allow, dict) or set(allow) != set(ids):
        return probs + ["allow 의 키 = nodeids 정확히"]
    names = doc["programs"] if isinstance(doc["programs"], dict) else {}
    for n in ids:
        a = allow[n]
        if not isinstance(a, dict):
            probs.append(f"allow[{n}] 형식")
            continue
        probs += _limits_problems(a.get("limits"), f"allow[{n}]")
        pr = a.get("programs")
        if not isinstance(pr, list) or not all(isinstance(x, str) and x in names for x in pr):
            probs.append(f"allow[{n}]: programs 는 programs 의 이름 목록")
    return probs


def nodeid_function_key(nodeid: str) -> tuple:
    """nodeid → (파일, 시험 함수) — 매개변수 nodeid 는 `[...]` 를 떼어 함수 행을 물려받는다."""
    file, _, rest = nodeid.partition("::")
    return file, re.sub(r"\[.*\]\Z", "", rest, flags=re.S)


def map_rows(items: list, table: dict) -> tuple:
    """함수표 행 ↔ 수집 nodeid. 대응 없는 nodeid = 모든 K 0 · 대응 없는 표 행 = 문제 (b1 멈춤)."""
    rows = {(r["file"], r["function"]): r for r in table["rows"]}
    hits = {k: [] for k in rows}
    allow = {}
    for n in items:
        key = nodeid_function_key(n)
        r = rows.get(key)
        if r is None:
            allow[n] = {"limits": zero_limits(), "programs": [], "row": None}
        else:
            allow[n] = {"limits": dict(r["limits"]), "programs": list(r["programs"]), "row": f"{key[0]}::{key[1]}"}
            hits[key].append(n)
    unmatched = [f"{f}::{fn}" for (f, fn), v in hits.items() if not v]
    return allow, {f"{f}::{fn}": len(v) for (f, fn), v in hits.items()}, unmatched


def _is_subsequence(items: list, ids: list) -> bool:
    pos = {n: i for i, n in enumerate(ids)}
    last = -1
    for n in items:
        i = pos.get(n)
        if i is None or i <= last:
            return False
        last = i
    return True


def _selfcheck_order_problems(items: list, selfcheck_file: str, *, require: bool) -> list:
    if not selfcheck_file:
        return []
    pre = f"{selfcheck_file}::"
    idx_s = [i for i, n in enumerate(items) if n.startswith(pre)]
    idx_o = [i for i, n in enumerate(items) if not n.startswith(pre)]
    if require and not idx_s:
        return [f"자체 검증 nodeid ({pre}…) 가 수집되지 않았다"]
    if idx_s and idx_o and max(idx_s) > min(idx_o):
        return [f"자체 검증 nodeid 가 다른 nodeid 보다 먼저가 아니다 — 인자에 {selfcheck_file} 를 먼저 둔다 (b2 의 '자체 검증 먼저' · "
                f"'같은 상대 순서' 가 함께 서려면 NODEIDS_A 에서 자체 검증이 먼저여야 한다)"]
    return []


def _calls_dir_problems(calls: Path) -> list:
    try:
        st = os.lstat(calls)
    except FileNotFoundError:
        return []
    if not stat.S_ISDIR(st.st_mode):
        return [f"--c4a-calls {calls} 가 폴더가 아니다 (링크 포함)"]
    if any(calls.iterdir()):
        return [f"--c4a-calls {calls} 가 비어 있지 않다 — 새 폴더만 (덮어쓰지 않는다)"]
    return []


def _outside_item_attempts() -> dict:
    """수집 · 세션 버킷 (어느 nodeid 에도 속하지 않음) 의 시도 — 모두 0 이어야 한다 (R7)."""
    out = {}
    for name, b in sorted(_ENTERED.items(), key=lambda kv: kv[1]):
        if b != SESSION and not b.startswith(COLLECT_PREFIX):
            continue
        entries, probs = _load_bucket(b)
        n = sum(1 for e in entries if e["ev"] in ("reserve", "block"))
        if n or probs:
            out[b] = {"attempts": n, "ledger_problems": probs[:5]}
    if _PRE_BLOCKS:
        out["(pytest_configure 전)"] = {"attempts": len(_PRE_BLOCKS), "ledger_problems": []}
    return out


# ======================================================================== pytest hook
def pytest_addoption(parser) -> None:
    g = parser.getgroup("c4a", "REIL C4-A 호출 계수기 (요청서 v4 §3 I7)")
    g.addoption("--c4a-mode", dest="c4a_mode", choices=MODES, default=None, help="collect (b1) | run (b2 · c) — 기본 모드 없음")
    g.addoption("--c4a-allow", dest="c4a_allow", default=None, help="수집 모드: ALLOW_COLLECT_A.json · 실행 모드: ALLOW_A.json")
    g.addoption("--c4a-allow-sha256", dest="c4a_allow_sha256", default=None, help="--c4a-allow 파일 바이트의 sha256")
    g.addoption("--c4a-table", dest="c4a_table", default=None, help="수집 모드만: 함수표 ALLOW_A_TABLE.json (수집 끝 매핑에만)")
    g.addoption("--c4a-table-sha256", dest="c4a_table_sha256", default=None, help="--c4a-table 파일 바이트의 sha256")
    g.addoption("--c4a-calls", dest="c4a_calls", default=None, help="원장 · 출력 폴더 (없거나 빈 폴더)")


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config) -> None:
    """수집 전 확인 (하나라도 다르면 수집 전 중단 · fail-closed): ① 표 바이트 sha ↔ 인자 (수집 모드는 함수표도) ② kind ↔ 모드 ③ 수집 전용 표
    버킷 0 · nodeid 행 0 ④ 실행 모드의 `--c4a-table` 거부 · 실행용 표의 source_table_sha256 · nodeids · nodeids_sha256 (다시 계산) ⑤ 모드 인자."""
    _STATE["config"] = config
    opt = config.getoption
    mode = opt("c4a_mode")
    if mode not in MODES:
        raise pytest.UsageError("c4a 계수기 — 수집 전 중단: --c4a-mode 가 없다 (collect | run · 기본 모드 없음)")
    inv = Path(config.invocation_params.dir)

    def path_of(v):
        return None if v is None else (Path(v) if Path(v).is_absolute() else inv / v)

    allow, allow_sha = path_of(opt("c4a_allow")), opt("c4a_allow_sha256")
    table, table_sha = path_of(opt("c4a_table")), opt("c4a_table_sha256")
    calls = path_of(opt("c4a_calls"))
    collectonly = bool(config.getoption("collectonly"))
    probs = []
    if allow is None or allow_sha is None:
        probs.append("--c4a-allow · --c4a-allow-sha256 가 둘 다 있어야 한다")
    if calls is None:
        probs.append("--c4a-calls 가 없다")
    if mode == "collect":
        if not collectonly:
            probs.append("수집 모드는 --collect-only 로만 돈다")
        if table is None or table_sha is None:
            probs.append("수집 모드는 --c4a-table · --c4a-table-sha256 가 있어야 한다")
    else:
        if table is not None or table_sha is not None:
            probs.append("실행 모드에 --c4a-table · --c4a-table-sha256 은 거부 (함수표는 b1 의 매핑에만)")
        if collectonly:
            probs.append("실행 모드에 --collect-only 는 거부")
    if _PRE_BLOCKS:
        probs.append(f"pytest_configure 전 호출 {len(_PRE_BLOCKS)} — 모두 차단했다")
    probs += [f"설치 상태 — {x}" for x in integrity_problems()]
    if calls is not None:
        probs += _calls_dir_problems(calls)
    doc = tdoc = None
    sha = tsha = None
    if allow is not None and allow_sha is not None:
        doc, sha, why = read_table(allow, allow_sha)
        probs += why
        if doc is not None:
            want = KIND_COLLECT if mode == "collect" else KIND_RUN
            if doc.get("kind") != want:
                probs.append(f"--c4a-allow 의 kind {doc.get('kind')!r} ≠ {want} (모드 {mode})")
            else:
                probs += validate_collect_table(doc) if mode == "collect" else validate_run_table(doc)
    if mode == "collect" and table is not None and table_sha is not None:
        tdoc, tsha, why = read_table(table, table_sha)
        probs += [f"함수표 — {w}" for w in why]
        if tdoc is not None:
            if tdoc.get("kind") != KIND_TABLE:
                probs.append(f"--c4a-table 의 kind {tdoc.get('kind')!r} ≠ {KIND_TABLE}")
            else:
                probs += [f"함수표 — {w}" for w in validate_function_table(tdoc)]
    if probs:
        raise pytest.UsageError("c4a 계수기 — 수집 전 중단: " + " · ".join(probs))
    calls.mkdir(parents=True, exist_ok=True)
    (calls / LEDGER_DIR).mkdir()
    _STATE.update(mode=mode, calls_dir=calls, allow_path=allow, allow_sha=sha, allow_kind=doc["kind"], table_path=table, table_sha=tsha,
                  table=tdoc, run=doc if mode == "run" else None, bucket_limits=doc["buckets"],
                  programs=dict(doc["programs"]) if mode == "run" else {},
                  selfcheck_file=(doc["selfcheck_file"] if mode == "run" else tdoc["selfcheck_file"]),
                  stage="COLLECT" if mode == "collect" else "RUN", start_utc=_utc())
    _STATE["ledger_dir"] = calls / LEDGER_DIR    # 마지막 — 이때부터 호출이 원장에 간다


def pytest_sessionstart(session) -> None:
    _STATE["session"] = session


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_make_collect_report(collector):
    """수집 귀속 — `collect:<노드>` (상한 0). 모듈 import · 매개변수화 · 하위 conftest 적재가 여기서 일어난다."""
    prev = _enter(f"{COLLECT_PREFIX}{collector.nodeid or collector.path}", "collect")
    try:
        return (yield)
    finally:
        _leave(prev)


def pytest_collectreport(report) -> None:
    if _STATE["mode"] is None:
        return
    if report.failed:
        _COLLECT["errors"].append({"nodeid": report.nodeid, "longrepr": str(report.longrepr)[-800:]})
    elif report.skipped:
        _COLLECT["skips"].append(report.nodeid)


@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session) -> None:
    """수집 끝 — 별칭 감사 · 설치 상태 · 수집 / 세션 버킷 0 · 수집 오류 → 수집 모드: NODEIDS_A · ALLOW_A · B1_RECORD_A / 실행 모드: nodeid 목록 ·
    순서 대조 (c = 같음 · b2 = 같은 상대 순서의 부분집합) · 자체 검증 먼저 — 하나라도 어긋나면 첫 시험 전 중단."""
    _STATE["session"] = session
    if _STATE["mode"] is None:
        return
    items = [it.nodeid for it in session.items]
    audit = alias_audit()
    _STATE["alias_audit"] = audit
    probs = []
    if audit:
        probs.append(f"별칭 감사 — 원본 객체를 가리키는 자리 {len(audit)}: " + ", ".join(f"{a['where']} → {a['original']}" for a in audit[:6]))
    probs += [f"설치 상태 — {x}" for x in integrity_problems()]
    outside = _outside_item_attempts()
    if outside:
        probs.append(f"수집 · 세션 단계 호출 > 0 (R7): {outside}")
    if _COLLECT["errors"]:
        probs.append(f"수집 오류 {len(_COLLECT['errors'])}: {[e['nodeid'] for e in _COLLECT['errors'][:5]]}")
    if _STATE["mode"] == "collect":
        _finish_collect(items, probs)
    else:
        _finish_run(items, probs)


def _finish_collect(items: list, probs: list) -> None:
    table, calls = _STATE["table"], _STATE["calls_dir"]
    bad_skips = [s for s in _COLLECT["skips"] if s not in table["allowed_collect_skips"]]
    if bad_skips:
        probs.append(f"허용 밖 수집 건너뜀 {bad_skips} (허용 {table['allowed_collect_skips']})")
    probs += _selfcheck_order_problems(items, table["selfcheck_file"], require=True)
    if not items:
        probs.append("수집된 nodeid 0")
    allow, row_hits, unmatched = map_rows(items, table)
    if unmatched:
        probs.append(f"대응 없는 함수표 행 {len(unmatched)}: {unmatched[:6]}")
    nb = nodeids_bytes(items)
    _write_new(calls / FILE_NODEIDS, nb)
    result = None
    if not probs:
        run = {"kind": KIND_RUN, "schema": SCHEMA, "kinds": list(KINDS), "source_table_sha256": _STATE["table_sha"],
               "source_collect_sha256": _STATE["allow_sha"], "nodeids": items, "nodeids_sha256": sha256_bytes(nb),
               "buckets": {"collect": zero_limits(), "session": zero_limits()}, "programs": table["programs"], "allow": allow,
               "selfcheck_file": table["selfcheck_file"],
               "note": "b1 의 계수기 (수집 모드) 가 함수표 행 ↔ 수집 nodeid 를 매핑해 쓴 실행용 표 (요청서 v4 §7 b1) — 손으로 고치지 않는다"}
        rb = json_bytes(run)
        _write_new(calls / FILE_ALLOW_RUN, rb)
        result = {"path": str(calls / FILE_ALLOW_RUN), "sha256": sha256_bytes(rb), "bytes": len(rb), "kind": KIND_RUN}
    b1 = {"kind": "C4A_B1_RECORD", "schema": B1_SCHEMA, "ok": not probs, "problems": probs, "utc": _utc(), "plugin": PLUGIN_ID,
          "inputs": {"allow_collect": {"path": str(_STATE["allow_path"]), "sha256": _STATE["allow_sha"], "kind": KIND_COLLECT},
                     "table": {"path": str(_STATE["table_path"]), "sha256": _STATE["table_sha"], "kind": KIND_TABLE}},
          "collected": {"n": len(items), "nodeids_file": str(calls / FILE_NODEIDS), "nodeids_sha256": sha256_bytes(nb),
                        "set_sha256": sha256_bytes(nodeids_bytes(sorted(items)))},
          "result_table": result,
          "mapping": {"rows": len(table["rows"]), "row_hits": row_hits, "unmatched_rows": unmatched, "mismatch": len(unmatched),
                      "nodeids_without_row": sum(1 for n in items if allow[n]["row"] is None)},
          "skipped": list(_COLLECT["skips"]), "allowed_skips": list(table["allowed_collect_skips"]), "collect_errors": list(_COLLECT["errors"]),
          "selfcheck_file": table["selfcheck_file"], "alias_audit": _STATE["alias_audit"], "outside_item_attempts": _outside_item_attempts()}
    _write_new(calls / FILE_B1, json_bytes(b1))
    _STATE["b1"] = b1
    if probs:
        _STATE["problems"] += probs
        raise pytest.UsageError("c4a 계수기 — 수집 (b1) 중단: " + " · ".join(probs))


def _finish_run(items: list, probs: list) -> None:
    ids = _STATE["run"]["nodeids"]
    stage = "REJECTED"
    if not items:
        probs.append("수집된 nodeid 0")
    elif items == ids:
        stage = "GREEN"
    elif _is_subsequence(items, ids):
        stage = "RED"
    else:
        known = set(ids)
        outside = [n for n in items if n not in known][:5]
        probs.append(f"수집된 nodeid 가 실행용 표의 목록과 같지도 · 같은 상대 순서의 부분집합도 아니다 (표 밖 {outside} · 수집 {len(items)} · "
                     f"표 {len(ids)})")
    probs += _selfcheck_order_problems(items, _STATE["run"]["selfcheck_file"], require=False)
    if probs:
        _STATE["stage"] = "REJECTED"
        _STATE["problems"] += probs
        raise pytest.UsageError("c4a 계수기 — 첫 시험 전 중단: " + " · ".join(probs))
    _STATE["stage"] = stage


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_setup(item):
    prev = _enter(item.nodeid, "setup")
    try:
        return (yield)
    finally:
        _leave(prev)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_call(item):
    prev = _enter(item.nodeid, "call")
    try:
        return (yield)
    finally:
        _leave(prev)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_teardown(item, nextitem):
    prev = _enter(item.nodeid, "teardown")
    try:
        return (yield)
    finally:
        _leave(prev)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """단계 보고마다 그 nodeid 원장 — block · 손상 · 쓰기 실패 (teardown 은 + 자식 · 대조 · 설치 상태) 가 있으면 보고를 실패로 · 세션 멈춤.
    자체 검증 nodeid 가 실패하면 대상 nodeid 전에 세션을 멈춘다."""
    rep = yield
    if _STATE["mode"] != "run":
        return rep
    try:
        reasons = _phase_end_reasons(item.nodeid, call.when)
    except Exception as e:  # noqa: BLE001 — 계수기 자신의 오류도 실패 (fail-closed)
        reasons = [f"계수기 확인 오류 {e.__class__.__name__}: {e}"]
    if reasons:
        _fail_report(rep, reasons)
        _stop(item.session, f"c4a 계수기 — {item.nodeid} ({call.when}): {reasons[0]}")
    if rep.failed and _is_selfcheck(item.nodeid):
        _stop(item.session, f"c4a 자체 검증 실패 — {item.nodeid} ({call.when}) · 대상 nodeid 전에 멈춘다")
    exc, where = call.excinfo, None
    if exc is not None:
        try:
            tb = exc.traceback
            if len(tb):
                last = tb[-1]
                where = f"{last.path}:{last.lineno + 1}:{last.name}"
        except Exception:  # noqa: BLE001
            where = None
    _RESULTS.setdefault(item.nodeid, {})[call.when] = {"outcome": rep.outcome, "exc_type": None if exc is None else exc.typename,
                                                       "exc_where": where, "c4a": reasons}
    return rep


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus) -> None:
    """세션 끝 대조 (보조 — 차단을 대신하지 않는다) · CALLS_<단계>_A.json. 어긋나면 세션 실패 (반환 0 이었으면 1)."""
    if _STATE["mode"] is None or _STATE["ledger_dir"] is None:
        return
    name = f"CALLS_{_STATE['stage']}_A.json"
    try:
        rec = _session_record(session, exitstatus)
        _write_new(_STATE["calls_dir"] / name, json_bytes(rec))
        ok = rec["ok"]
    except Exception as e:  # noqa: BLE001 — 끝 기록 자체가 실패하면 세션 실패
        ok = False
        sys.stderr.write(f"C4A_CALLCOUNT 끝 기록 실패 {e.__class__.__name__}: {e}\n")
    if not ok and int(session.exitstatus) == 0:
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
    sys.stderr.write("C4A_CALLCOUNT " + json.dumps({"stage": _STATE["stage"], "ok": ok, "calls": str(_STATE["calls_dir"] / name)},
                                                   ensure_ascii=False) + "\n")


def _session_record(session, exitstatus) -> dict:
    probs = list(_STATE["problems"])
    if _PRE_BLOCKS:
        probs.append(f"pytest_configure 전 차단 {len(_PRE_BLOCKS)}")
    for b in list(_PROCS):
        probs += [f"{b}: {r}" for r in _fork_checks(b)]
    known = dict(_ENTERED)
    files = sorted(p.name for p in _STATE["ledger_dir"].iterdir())
    unknown = [f for f in files if f not in known]
    if unknown:
        probs.append(f"알 수 없는 원장 파일 {unknown[:5]}")
    buckets, per_tok, children = {}, {}, []
    for fname in files:
        if fname not in known:
            continue
        b = known[fname]
        entries, lprobs = _load_bucket(b)
        rec = reconcile_bucket(b, entries, limits=limits_for(b), fork_exit=_FORK_EXIT.get(b, {}))
        probs += [f"{b}: 원장 손상 — {p}" for p in lprobs[:5]] + [f"{b}: {p}" for p in rec["problems"]]
        if rec["blocks"]:
            probs.append(f"{b}: 차단 {len(rec['blocks'])} — {rec['blocks'][0]['cause']}")
        for e in entries:
            if e["ev"] in ("reserve", "block"):
                per_tok.setdefault(e["ptok"], {"pids": set(), "aseq": []})
                per_tok[e["ptok"]]["pids"].add(e["pid"])
                per_tok[e["ptok"]]["aseq"].append(e["aseq"])
        children += rec["out_of_scope"]
        data = (_STATE["ledger_dir"] / fname).read_bytes()
        buckets[b] = dict(rec, ledger=f"{LEDGER_DIR}/{fname}", ledger_sha256=sha256_bytes(data), ledger_lines=data.count(b"\n"),
                          ledger_problems=lprobs[:20])
    for tok, v in sorted(per_tok.items()):
        s = sorted(v["aseq"])
        if s != list(range(1, len(s) + 1)):
            probs.append(f"프로세스 {tok} 의 시도 번호가 1..n 이 아니다 (빈자리 · 중복 — 시도 ≠ 예약 + 차단): {s[:20]}")
        if len(v["pids"]) != 1:
            probs.append(f"프로세스 표지 {tok} 에 pid 여럿 {sorted(v['pids'])}")
    probs += _end_checks(children, time.monotonic() + END_GRACE_S)
    for nid, phases in _RESULTS.items():
        for when, r in phases.items():
            if r["c4a"]:
                probs.append(f"{nid} ({when}): 계수기 사유 {r['c4a'][:3]}")
    probs += [f"원장 쓰기 실패 {w['bucket']} ({w['what']}): {w['error']}" for w in _WRITE_FAILS]
    probs += [f"설치 상태 — {x}" for x in integrity_problems()]
    items = [it.nodeid for it in (session.items or [])]
    config = _STATE["config"]
    table = None
    if _STATE["mode"] == "collect":
        table = {"path": str(_STATE["table_path"]), "sha256": _STATE["table_sha"], "kind": KIND_TABLE}
    head = {"kind": "C4A_CALLS", "schema": CALLS_SCHEMA, "stage": _STATE["stage"], "mode": _STATE["mode"],
            "allow": {"path": str(_STATE["allow_path"]), "sha256": _STATE["allow_sha"], "kind": _STATE["allow_kind"]}, "table": table,
            "result_table": (_STATE["b1"] or {}).get("result_table"), "calls_dir": str(_STATE["calls_dir"]), "plugin": PLUGIN_ID,
            "python": sys.executable, "pytest": pytest.__version__, "argv": [str(a) for a in config.invocation_params.args],
            "cwd": str(config.invocation_params.dir), "main_pid": _MAIN_PID, "start_utc": _STATE["start_utc"], "end_utc": _utc(),
            "exitstatus": int(exitstatus), "selfcheck_file": _STATE["selfcheck_file"]}
    return {"head": head, "ok": not probs, "problems": probs, "stopped": _STATE["stopped"], "buckets": buckets,
            "results": _RESULTS, "not_run": [n for n in items if n not in _RESULTS], "items": items,
            "alias_audit": _STATE["alias_audit"], "pre_configure_blocks": _PRE_BLOCKS, "collect": _COLLECT,
            "installed": installed(), "out_of_scope_note": OUT_OF_SCOPE}


# ======================================================================== 자체 검증용 조회
def is_active() -> bool:
    return _STATE["mode"] == "run" and _STATE["ledger_dir"] is not None


def mode():
    return _STATE["mode"]


def current() -> dict:
    return {"bucket": _CUR["bucket"], "phase": _CUR["phase"]}
