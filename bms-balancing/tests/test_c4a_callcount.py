"""REIL C4-A 호출 계수기 자체 검증 T16a–j (요청서 v4 §6-1 의 T16 표 · §6-2 · §7 b0 ③) — 대상 시험이 아니다 (RED 에서도 통과가 기대).

계수기 (`tests/c4a_callcount.py`) 를 켠 **실행 모드** 세션에서만 돈다 (`cc` fixture — 없으면 실패 · 건너뛰지 않는다). 양성 경로 (세어짐) 는 이
세션에서 감싼 지점마다 무해한 실제 호출을 일부러 내고, 그 nodeid 의 원장 계수 · 실행용 표의 상한 · 허용 프로그램이 아래 `SELF_EXPECT` 와
정확히 같은지 본다 (`SELF_EXPECT` 가 허용표 ALLOW_A_TABLE 의 이 파일 행 · 기대표 EXPECT_A_selfcheck 의 계수의 원천 — b0 에서 이 파일의 AST 로
옮긴다). 부정 경로 (차단 · 실패 · 세션 멈춤 · 수집 전 / 첫 시험 전 중단) 는 계수기를 켠 **하위 pytest** (tmp 의 자체 허용표 · 자체 원장 · 이
세션에서는 분리 해석기 K3 한 번 · 프로그램 `subpytest`) 안에서 일으키고, 그 하위 실행의 기록 (종료 코드 · CALLS · 원장 · nodeid 결과) 을
대조해 통과한다 — 이 세션에서는 차단이 일어나지 않는다.

하위 pytest 는 시간 초과에도 죽이지 않는다 (이 세션의 K4 를 쓰지 않는다 — 실패로 남기고, 같은 프로세스 그룹이라 바깥 실행기의 그룹 정리가
거둔다). 하위 pytest 는 `-B` · `-p no:cacheprovider` · tmp 의 `pytest.ini` · `--rootdir` 로 저장소 conftest · 캐시와 떨어져 돈다.
"""
from __future__ import annotations

import hashlib
import json
import multiprocessing
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

BMS = Path(__file__).resolve().parents[1]
PLUGIN = "tests.c4a_callcount"
KINDS = ("K1", "K2", "K3", "K4", "K5", "K6", "K7")
SUB_TIMEOUT_S = 180.0

#: T16d 양성 — 분리 해석기 자식 (`python -I <스크립트>`) 이 돌리는 스크립트. 이 바이트의 sha256 이 허용표 programs.selfcheck_script_d (b0 에서 AST
#: 상수로 계산). 자식 안의 git · python 손주는 계수 범위 밖이다 (세지 않는다).
SCRIPT_D = '''import subprocess, sys
r = subprocess.run(["git", "--version"], capture_output=True)
g = subprocess.Popen([sys.executable, "-I", "-B", "-c", "pass"])
g.wait()
print("child-d", r.returncode, g.returncode)
'''

#: T16d 부정 (그룹) — 새 세션 자식이 손주 (10 s 잠) 를 남기고 바로 끝난다 → 그 그룹에 살아 있는 구성원이 남는다
GCODE = ("import subprocess, sys; g = subprocess.Popen([sys.executable, '-I', '-B', '-c', 'import time; time.sleep(10)'], "
         "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); print(g.pid, flush=True)")

#: T16j 의 하위 pytest 사례 (매개변수 nodeid 마다 하위 pytest 한 번 = K3 1)
J_CASES = ("no_mode", "allow_sha_mismatch", "collect_with_run_table", "run_with_collect_table", "run_with_table_arg", "table_slot_wrong_kind",
           "collect_table_nonzero", "collect_table_rows", "table_sha_mismatch", "nodeids_sha_mismatch", "collect_without_collect_only",
           "nodeid_swap", "nodeid_order", "run_selfcheck_not_first", "unmatched_row", "collect_selfcheck_order", "disallowed_skip",
           "selfcheck_failure_stops", "corrupt_line", "end_without_reserve", "session_end_gap")

#: 자체 검증 시험마다 일부러 내는 실제 호출 수 (예약 = 반환 + 예외 + 미종료 · 차단 0) · 미종료 · K3 허용 프로그램 — 허용표 · 기대표의 원천
SELF_EXPECT = {
    "test_t16_0_the_counter_is_active_in_run_mode_and_this_row_matches_the_table": {"id": "T16", "K": {}, "programs": []},
    "test_t16a_parent_paths_count_exactly": {
        "id": "T16a", "K": {"K1": 1, "K2": 1, "K3": 2, "K4": 1, "K5": 1, "K6": 1}, "programs": ["git", "selfcheck_python_c_pass"]},
    "test_t16a_xlsx_parsers_are_blocked_in_a_counted_subsession": {"id": "T16a", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16b_late_imported_defaults_and_from_imports_point_to_the_wrappers": {
        "id": "T16b", "K": {"K3": 1, "K4": 1}, "programs": ["selfcheck_python_c_pass"]},
    "test_t16b_an_alias_to_an_original_object_stops_the_subsession_before_any_test": {"id": "T16b", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16c_fork_child_calls_go_to_the_parent_ledger_under_the_same_nodeid": {
        "id": "T16c", "K": {"K1": 1, "K3": 1, "K5": 1}, "programs": ["selfcheck_python_c_pass"]},
    "test_t16c_a_sigkilled_child_reservation_without_an_end_counts_as_run": {
        "id": "T16c", "K": {"K1": 1, "K4": 1, "K5": 1}, "programs": [], "unfinished": {"K1": 1}},
    "test_t16c_a_child_without_a_start_record_fails_the_subsession_nodeid": {"id": "T16c", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16c_a_child_alive_at_teardown_fails_the_subsession_nodeid": {"id": "T16c", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16d_an_isolated_child_is_counted_by_creation_program_end_and_empty_group": {
        "id": "T16d", "K": {"K3": 1}, "programs": ["selfcheck_script_d"]},
    "test_t16d_a_program_outside_the_allowed_set_is_blocked": {"id": "T16d", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16d_a_group_member_left_alive_fails_the_subsession_nodeid": {"id": "T16d", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16e_setup_call_teardown_and_module_fixture_attribution": {"id": "T16e", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16e_a_call_during_collection_is_blocked_and_stops_before_any_test": {"id": "T16e", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16e_a_call_outside_any_nodeid_is_blocked_in_the_session_bucket": {"id": "T16e", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16f_a_disallowed_kind_is_blocked_before_the_original_runs": {"id": "T16f", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16g_the_second_call_over_a_limit_and_git_without_k3_are_blocked": {"id": "T16g", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16g_git_without_k6_is_blocked_even_with_k3_left": {"id": "T16g", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16h_spawn_and_forkserver_starts_are_blocked": {"id": "T16h", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16i_a_swallowed_block_still_fails_the_nodeid_and_stops_the_session": {"id": "T16i", "K": {"K3": 1}, "programs": ["subpytest"]},
    "test_t16j_a_collect_then_run_chain_writes_and_accepts_the_run_table": {"id": "T16j", "K": {"K3": 2}, "programs": ["subpytest"]},
    "test_t16j_bindings_tables_and_ledgers_fail_closed": {"id": "T16j", "K": {"K3": 1}, "programs": ["subpytest"], "params": "J_CASES"},
}

# ---------------------------------------------------------------- 하위 pytest 의 시험 원문 (@이름@ 자리에 repr 값을 넣는다)
SRC_A_XLSX = '''import json
from pathlib import Path

REC = Path(@REC@)
MISSING = @MISSING@


def test_xlsx():
    import openpyxl
    import pandas
    got = {}
    for name, fn in (("pandas.read_excel", pandas.read_excel), ("openpyxl.load_workbook", openpyxl.load_workbook)):
        try:
            fn(MISSING)
            got[name] = "returned"
        except BaseException as e:  # noqa: BLE001 — 차단 (CallBlocked) 인지 원 함수의 FileNotFoundError 인지 기록한다
            got[name] = type(e).__name__
    REC.write_text(json.dumps(got), encoding="utf-8")
'''

SRC_B_ALIAS = '''import os
import subprocess

import scipy.optimize

RAW_POPEN = subprocess.Popen.__bases__[0]


def keep_kill(k=os.kill.__wrapped__):
    return k


def keep_minimize(*, m=scipy.optimize.minimize.__wrapped__):
    return m


class Holder:
    killpg = os.killpg.__wrapped__


def test_never_runs():
    pass
'''

HELPER_B = '''import os
import subprocess
import sys
from os import kill


def run_default(argv, popen=subprocess.Popen):
    p = popen(argv)
    return p.wait(timeout=60)
'''

SRC_C_NOSTART = '''import multiprocessing
import os


class NoBoot(multiprocessing.get_context("fork").Process):
    def _bootstrap(self, parent_sentinel=None):
        os._exit(0)


def test_nostart():
    p = NoBoot()
    p.start()
    p.join(30)
    assert p.exitcode == 0
'''

SRC_C_ALIVE = '''import multiprocessing
import time


def _sleep():
    time.sleep(3)


def test_alive():
    p = multiprocessing.get_context("fork").Process(target=_sleep)
    p.start()
'''

SRC_D_PROG = '''import json
import subprocess
import sys
from pathlib import Path

REC = Path(@REC@)


def test_prog():
    got = {}
    for name, argv in (("python_c_other", [sys.executable, "-I", "-B", "-c", "print(1)"]), ("true", ["/bin/true"])):
        try:
            subprocess.run(argv, capture_output=True)
            got[name] = "returned"
        except BaseException as e:  # noqa: BLE001
            got[name] = type(e).__name__
    REC.write_text(json.dumps(got), encoding="utf-8")
'''

SRC_D_GROUP = '''import subprocess
import sys
from pathlib import Path

REC = Path(@REC@)
CODE = @CODE@


def test_group():
    p = subprocess.Popen([sys.executable, "-I", "-B", "-c", CODE], start_new_session=True, stdout=subprocess.PIPE)
    out, _ = p.communicate(timeout=60)
    REC.write_text(out.decode().strip(), encoding="utf-8")
'''

SRC_E_PHASES = '''import os

import pytest


@pytest.fixture(scope="module")
def modfix():
    os.kill(os.getpid(), 0)
    yield
    os.kill(os.getpid(), 0)


@pytest.fixture
def fnfix():
    os.kill(os.getpid(), 0)
    yield
    os.kill(os.getpid(), 0)


def test_a(modfix, fnfix):
    os.kill(os.getpid(), 0)


def test_b(modfix):
    pass
'''

SRC_E_COLLECT = '''import os

os.kill(os.getpid(), 0)


def test_e():
    pass
'''

SRC_E_CONFTEST = '''import os


def pytest_runtest_logstart(nodeid, location):
    os.kill(os.getpid(), 0)
'''

SRC_E_SESSION = '''def test_s():
    pass
'''

SRC_F = '''import subprocess
import sys

MARK = @MARK@


def test_f1():
    subprocess.run([sys.executable, "-I", "-B", "-c", "open(%r, 'w').write('ran')" % MARK])


def test_f2():
    pass
'''

SRC_G1 = '''import json
import os
import subprocess
import sys
from pathlib import Path

REC = Path(@REC@)


def test_g1():
    got = []
    for name, fn in (("kill_1", lambda: os.kill(os.getpid(), 0)), ("kill_2", lambda: os.kill(os.getpid(), 0)),
                     ("python_c_pass", lambda: subprocess.run([sys.executable, "-I", "-B", "-c", "pass"])),
                     ("git_without_k3", lambda: subprocess.run(["git", "--version"], capture_output=True))):
        try:
            fn()
            got.append([name, "returned"])
        except BaseException as e:  # noqa: BLE001
            got.append([name, type(e).__name__])
    REC.write_text(json.dumps(got), encoding="utf-8")
'''

SRC_G2 = '''import json
import subprocess
from pathlib import Path

REC = Path(@REC@)


def test_g2():
    try:
        subprocess.run(["git", "--version"], capture_output=True)
        got = "returned"
    except BaseException as e:  # noqa: BLE001
        got = type(e).__name__
    REC.write_text(json.dumps(got), encoding="utf-8")
'''

SRC_H = '''import json
import multiprocessing
from pathlib import Path

REC = Path(@REC@)


def test_h():
    got = {}
    for method in ("spawn", "forkserver"):
        p = multiprocessing.get_context(method).Process(target=None)
        try:
            p.start()
            got[method] = ["returned", p.pid]
        except BaseException as e:  # noqa: BLE001
            got[method] = [type(e).__name__, p.pid]
    REC.write_text(json.dumps(got), encoding="utf-8")
'''

SRC_I = '''import os


def test_i1():
    try:
        os.kill(os.getpid(), 0)
    except BaseException:  # noqa: BLE001 — 차단을 일부러 삼킨다
        pass


def test_i2():
    pass
'''

SRC_J_SELF = '''def test_self():
    pass
'''

SRC_J_SELF_FAIL = '''def test_self():
    assert False, "자체 검증 실패 (시험 주입)"
'''

SRC_J = '''import os


def test_one():
    os.kill(os.getpid(), 0)


def test_two():
    pass


def test_three():
    pass
'''

SRC_J_SKIP = '''import pytest

pytest.skip("모듈 단위 건너뜀 (시험 주입)", allow_module_level=True)
'''

SRC_J_CORRUPT = '''import tests.c4a_callcount as cc


def test_corrupt():
    with open(cc.ledger_path(), "ab") as f:
        f.write(b"{not json\\n")
'''

SRC_J_END = '''import json
import os
import time

import tests.c4a_callcount as cc


def test_end():
    cur = cc.current()
    tok = cc.process_token()
    line = {"ev": "end", "res": tok + "#999999", "kinds": ["K4"], "bucket": cur["bucket"], "phase": cur["phase"], "pid": os.getpid(),
            "ppid": os.getppid(), "main": os.getpid(), "ptok": tok, "t": time.monotonic(), "outcome": "returned", "exc": None,
            "extra": {}}
    with open(cc.ledger_path(), "ab") as f:
        f.write((json.dumps(line) + "\\n").encode("utf-8"))
'''

SRC_J_GAP = '''import json
import os

import tests.c4a_callcount as cc


def test_gap():
    os.kill(os.getpid(), 0)
    rows = [json.loads(x) for x in open(cc.ledger_path(), encoding="utf-8").read().splitlines()]
    res = [r for r in rows if r["ev"] == "reserve"][-1]
    end = [r for r in rows if r["ev"] == "end" and r["res"] == res["res"]][-1]
    n = max(r["aseq"] for r in rows if r["ev"] in ("reserve", "block")) + 2
    fres = dict(res, aseq=n, res=res["ptok"] + "#" + str(n))
    fend = dict(end, res=fres["res"])
    with open(cc.ledger_path(), "ab") as f:
        for x in (fres, fend):
            f.write((json.dumps(x, ensure_ascii=False) + "\\n").encode("utf-8"))
'''


# ---------------------------------------------------------------- 도구
@pytest.fixture
def cc():
    """계수기 모듈 — `-p tests.c4a_callcount` 로 이미 적재된 것만 쓴다 (여기서 import 하면 감싸기를 새로 설치하게 된다 — 하지 않는다)."""
    m = sys.modules.get(PLUGIN)
    assert m is not None and m.is_active(), "계수기 (-p tests.c4a_callcount · --c4a-mode run) 없이 자체 검증을 돌리지 않는다"
    return m


def _z() -> dict:
    return {k: 0 for k in KINDS}


def _lim(**kw) -> dict:
    d = _z()
    d.update(kw)
    return d


def _src(template: str, **values) -> str:
    out = template
    for k, v in values.items():
        out = out.replace(f"@{k}@", repr(v))
    assert not re.search(r"@[A-Z_]+@", out), out
    return out


def _check_mine(cc, request) -> None:
    """이 nodeid 의 원장 = SELF_EXPECT (종류별 예약 · 미종료 · 차단 0) · 실행용 표의 이 nodeid 상한 · K3 프로그램 = SELF_EXPECT (허용표 ↔ 기대표 결속)."""
    e = SELF_EXPECT[request.node.originalname]
    b = request.node.nodeid
    assert cc.current() == {"bucket": b, "phase": "call"}
    t = cc.tally(b)
    want = {k: e["K"].get(k, 0) for k in KINDS}
    assert {k: t[k]["reserved"] for k in KINDS} == want, (t, want)
    assert {k: t[k]["blocked"] for k in KINDS} == _z(), t
    assert {k: t[k]["unfinished"] for k in KINDS} == {k: e.get("unfinished", {}).get(k, 0) for k in KINDS}, t
    assert cc.limits_for(b) == want, (cc.limits_for(b), want)
    assert sorted(cc.programs_for(b)) == sorted(e["programs"]), cc.programs_for(b)


def _jbytes(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")


def _put(tmp: Path, name: str, obj) -> tuple:
    b = _jbytes(obj)
    (tmp / name).write_bytes(b)
    return tmp / name, hashlib.sha256(b).hexdigest()


def _nodes(tmp: Path, ids) -> list:
    return [f"{tmp / 'inner'}/{n}" for n in ids]


def _run_table(rows, *, programs=None, selfcheck_file="") -> dict:
    """손으로 만든 실행용 표 (C4A_ALLOW_RUN) — 계수기의 표 생성 코드를 쓰지 않는다 (fixture 가 진실을 가리지 않게)."""
    ids = [n for n, _, _ in rows]
    return {"kind": "C4A_ALLOW_RUN", "schema": "c4a-allow-v1", "kinds": list(KINDS), "source_table_sha256": "0" * 64,
            "source_collect_sha256": "0" * 64, "nodeids": ids,
            "nodeids_sha256": hashlib.sha256("".join(f"{n}\n" for n in ids).encode("utf-8")).hexdigest(),
            "buckets": {"collect": _z(), "session": _z()}, "programs": dict(programs or {}),
            "allow": {n: {"limits": lim, "programs": list(pr), "row": None} for n, lim, pr in rows}, "selfcheck_file": selfcheck_file,
            "note": "자체 검증 하위 pytest 의 손으로 만든 실행용 표"}


def _ftable(rows, *, selfcheck_file="test_inner_self.py", skips=(), programs=None) -> dict:
    return {"kind": "C4A_ALLOW_TABLE", "schema": "c4a-allow-v1", "kinds": list(KINDS), "buckets": {"collect": _z(), "session": _z()},
            "programs": dict(programs or {}), "allowed_collect_skips": list(skips), "selfcheck_file": selfcheck_file,
            "rows": [{"file": f, "function": fn, "limits": lim, "programs": list(pr)} for f, fn, lim, pr in rows]}


def _ctable(**over) -> dict:
    t = {"kind": "C4A_ALLOW_COLLECT", "schema": "c4a-allow-v1", "kinds": list(KINDS), "buckets": {"collect": _z(), "session": _z()}, "rows": []}
    t.update(over)
    return t


def _run_args(tmp: Path, table: dict, ids, *, extra=()) -> list:
    p, s = _put(tmp, "ALLOW_RUN.json", table)
    return ["--c4a-mode", "run", "--c4a-allow", p, "--c4a-allow-sha256", s, "--c4a-calls", tmp / "calls", *extra, *_nodes(tmp, ids)]


def _sub(tmp: Path, files: dict, tail, *, tag: str = "sub", timeout: float = SUB_TIMEOUT_S) -> SimpleNamespace:
    """계수기를 켠 하위 pytest 한 번 — 이 세션의 K3 하나 (프로그램 subpytest). tmp/inner 의 파일 · 자체 표 · 자체 원장. 죽이지 않는다 (K4 0)."""
    inner = tmp / "inner"
    inner.mkdir(parents=True, exist_ok=True)
    (inner / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    for name, text in files.items():
        (inner / name).write_text(text, encoding="utf-8")
    argv = [sys.executable, "-B", "-m", "pytest", "-p", PLUGIN, "-p", "no:cacheprovider", "-q", "-rA", "-c", str(inner / "pytest.ini"),
            "--rootdir", str(inner), *[str(x) for x in tail]]
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    out, err = tmp / f"{tag}.stdout.log", tmp / f"{tag}.stderr.log"
    with open(out, "wb") as fo, open(err, "wb") as fe:
        p = subprocess.Popen(argv, cwd=str(BMS), env=env, stdout=fo, stderr=fe)
        rc = p.wait(timeout=timeout)
    o, e = out.read_text(encoding="utf-8", errors="replace"), err.read_text(encoding="utf-8", errors="replace")
    return SimpleNamespace(rc=rc, out=o, err=e, tail=f"rc={rc}\n--- stdout\n{o[-3000:]}\n--- stderr\n{e[-3000:]}")


def _calls(calls: Path):
    found = sorted(calls.glob("CALLS_*_A.json")) if calls.is_dir() else []
    assert len(found) <= 1, found
    return json.loads(found[0].read_text(encoding="utf-8")) if found else None


def _bucket(c: dict, nodeid: str) -> dict:
    """하위 실행 CALLS 의 버킷 요약 — 호출이 없던 버킷은 원장 파일이 없어 빠진다 (그때는 모두 0)."""
    b = c["buckets"].get(nodeid)
    if b is None:
        return {"kinds": {k: dict.fromkeys(("attempts", "reserved", "blocked", "returned", "raised", "unfinished"), 0) for k in KINDS},
                "blocks": [], "phases": {}}
    return b


def _wait_gone(pid: int, limit: float = 30.0) -> bool:
    """/proc 로만 본다 (죽이지 않는다) — 소멸 또는 좀비."""
    t_end = time.monotonic() + limit
    while time.monotonic() < t_end:
        try:
            s = Path(f"/proc/{pid}/stat").read_bytes()
        except FileNotFoundError:
            return True
        if s[s.rindex(b")") + 2:].split()[0] in (b"Z", b"X"):
            return True
        time.sleep(0.1)
    return False


def _child_k1_k3():
    import scipy.optimize as so
    so.minimize(lambda x: (x[0] - 1.0) ** 2 + (x[1] + 0.5) ** 2, [0.0, 0.0], method="COBYQA")
    subprocess.run([sys.executable, "-I", "-B", "-c", "pass"], check=True)


def _child_slow_k1(marker):
    import scipy.optimize as so

    def f(x):
        Path(marker).write_text("in-objective", encoding="utf-8")
        time.sleep(60)
        return float(x[0] ** 2 + x[1] ** 2)
    so.minimize(f, [0.5, 0.5], method="COBYQA")


# ---------------------------------------------------------------- T16 머리
def test_t16_0_the_counter_is_active_in_run_mode_and_this_row_matches_the_table(cc, request):
    """[T16 · 통과 기대] 실행 모드 · 감싼 자리가 모두 감싸기 (설치 상태 문제 0) · 원본은 따로 보관 (`__wrapped__` · Popen 은 원 클래스의 하위
    클래스) · 지금 귀속 = 이 nodeid 의 call · 이 nodeid 의 표 행 (모든 K 0) = SELF_EXPECT."""
    import multiprocessing.process

    import openpyxl
    import pandas
    import pymoo.optimize
    import scipy.optimize
    orig = cc.originals()
    assert cc.mode() == "run" and cc.is_active() and cc.integrity_problems() == []
    assert subprocess.Popen is cc.CountedPopen and issubclass(cc.CountedPopen, orig["subprocess.Popen"])
    for label, now in (("os.kill", os.kill), ("os.killpg", os.killpg), ("scipy.optimize.minimize", scipy.optimize.minimize),
                       ("pymoo.optimize.minimize", pymoo.optimize.minimize), ("openpyxl.load_workbook", openpyxl.load_workbook),
                       ("pandas.read_excel", pandas.read_excel),
                       ("multiprocessing.process.BaseProcess.start", multiprocessing.process.BaseProcess.start),
                       ("multiprocessing.process.BaseProcess._bootstrap", multiprocessing.process.BaseProcess._bootstrap)):
        assert now is not orig[label] and getattr(now, "__wrapped__", None) is orig[label], label
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16a 부모 경로
def test_t16a_parent_paths_count_exactly(cc, request):
    """[T16a · 통과 기대] 감싼 지점마다 실제 호출 1 회 — 합성 이차식의 COBYQA (K1) · 작은 합성 pymoo NSGA2 (K2) · `python -I -c pass` (K3) ·
    `git --version` (K3 + K6 — 한 줄이 둘을 함께 쓴다) · 빈 target 의 fork Process.start (K5 · 자식 시작 / 끝 기록) · 그 자식에 `os.kill(pid, 0)`
    (K4) → 계수 정확 (SELF_EXPECT)."""
    import pymoo.optimize
    import scipy.optimize
    from pymoo.algorithms.moo.nsga2 import NSGA2
    from pymoo.core.problem import ElementwiseProblem
    from pymoo.termination import get_termination

    r1 = scipy.optimize.minimize(lambda x: (x[0] - 1.0) ** 2 + (x[1] + 0.5) ** 2, [0.0, 0.0], method="COBYQA")
    assert r1.x.shape == (2,)

    class Two(ElementwiseProblem):
        def __init__(self):
            super().__init__(n_var=2, n_obj=2, xl=[0.0, 0.0], xu=[1.0, 1.0])

        def _evaluate(self, x, out, *args, **kwargs):
            out["F"] = [x[0] ** 2 + x[1] ** 2, (x[0] - 1.0) ** 2 + x[1] ** 2]

    r2 = pymoo.optimize.minimize(Two(), NSGA2(pop_size=8), get_termination("n_gen", 2), seed=1, verbose=False)
    assert r2.F is not None
    assert subprocess.run([sys.executable, "-I", "-B", "-c", "pass"]).returncode == 0
    assert subprocess.run(["git", "--version"], capture_output=True).returncode == 0
    p = multiprocessing.get_context("fork").Process()
    p.start()
    os.kill(p.pid, 0)
    p.join(60)
    assert p.exitcode == 0
    rows = cc.read_ledger()
    git = [x for x in rows if x["ev"] == "reserve" and "K6" in x["kinds"]]
    assert len(git) == 1 and git[0]["kinds"] == ["K3", "K6"] and git[0]["detail"]["program"] == "git"
    assert [x["ev"] for x in rows if x["pid"] == p.pid] == ["child_start", "child_end"]
    _check_mine(cc, request)


def test_t16a_xlsx_parsers_are_blocked_in_a_counted_subsession(cc, tmp_path, request):
    """[T16a · 통과 기대 — 부정 경로는 하위 pytest] `pandas.read_excel` · `openpyxl.load_workbook` (없는 경로) → 둘 다 CallBlocked (원 함수가
    돌았다면 FileNotFoundError) · K7 시도 2 · 예약 0 · 차단 2 · 그 nodeid 실패 · 세션 멈춤."""
    rec = tmp_path / "rec_xlsx.json"
    ids = ["test_inner_a.py::test_xlsx"]
    files = {"test_inner_a.py": _src(SRC_A_XLSX, REC=str(rec), MISSING=str(tmp_path / "absent.xlsx"))}
    r = _sub(tmp_path, files, _run_args(tmp_path, _run_table([(ids[0], _z(), [])]), ids))
    assert r.rc == 2, r.tail
    assert json.loads(rec.read_text(encoding="utf-8")) == {"pandas.read_excel": "CallBlocked", "openpyxl.load_workbook": "CallBlocked"}
    c = _calls(tmp_path / "calls")
    k7 = _bucket(c, ids[0])["kinds"]["K7"]
    assert (k7["attempts"], k7["reserved"], k7["blocked"]) == (2, 0, 2), k7
    assert c["results"][ids[0]]["call"]["outcome"] == "failed" and c["stopped"] and c["ok"] is False
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16b 별칭
def test_t16b_late_imported_defaults_and_from_imports_point_to_the_wrappers(cc, tmp_path, request):
    """[T16b · 통과 기대] 설치 뒤 적재한 모듈의 기본인자 (`popen=subprocess.Popen`) · from-import (`from os import kill`) 는 감싸기를 가리키고 (원본
    아님) 그 별칭으로 낸 호출이 세어진다 (K3 1 · K4 1)."""
    import importlib.util
    p = tmp_path / "c4a_alias_helper_b.py"
    p.write_text(HELPER_B, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("c4a_alias_helper_b", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    orig = cc.originals()
    assert mod.kill is os.kill and mod.kill is not orig["os.kill"]
    assert mod.run_default.__defaults__[0] is subprocess.Popen is cc.CountedPopen
    assert mod.run_default.__defaults__[0] is not orig["subprocess.Popen"]
    assert mod.run_default([sys.executable, "-I", "-B", "-c", "pass"]) == 0
    mod.kill(os.getpid(), 0)
    _check_mine(cc, request)


def test_t16b_an_alias_to_an_original_object_stops_the_subsession_before_any_test(cc, tmp_path, request):
    """[T16b · 통과 기대 — 하위 pytest] 대상 이름 (`test_c4a*`) 모듈이 보관된 원본을 직접 묶음 (전역 · `__defaults__` · `__kwdefaults__` · 클래스
    속성) → 별칭 감사가 수집 뒤 · 첫 시험 전에 잡아 세션 거부 (반환 4 · 시험 0 · 네 자리 모두 기록)."""
    ids = ["test_c4a_inner_alias.py::test_never_runs"]
    r = _sub(tmp_path, {"test_c4a_inner_alias.py": SRC_B_ALIAS}, _run_args(tmp_path, _run_table([(ids[0], _z(), [])]), ids))
    assert r.rc == 4 and "별칭 감사" in r.err, r.tail
    c = _calls(tmp_path / "calls")
    assert c["head"]["stage"] == "REJECTED" and c["results"] == {} and c["ok"] is False
    assert sorted(a["where"] for a in c["alias_audit"]) == sorted([
        "test_c4a_inner_alias.RAW_POPEN", "test_c4a_inner_alias.keep_kill.__defaults__[0]",
        "test_c4a_inner_alias.keep_minimize.__kwdefaults__['m']", "test_c4a_inner_alias.Holder.killpg"]), c["alias_audit"]
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16c fork
def test_t16c_fork_child_calls_go_to_the_parent_ledger_under_the_same_nodeid(cc, request):
    """[T16c · 통과 기대] fork 자식 안의 K1 (COBYQA) · K3 (`python -I -c pass`) 가 부모 원장에 같은 nodeid · 단계 (call) 로 · 자식 시작 / 끝 기록 ·
    부모의 K5 끝 줄의 자식 pid = 자식 시작 기록의 pid."""
    p = multiprocessing.get_context("fork").Process(target=_child_k1_k3)
    p.start()
    p.join(120)
    assert p.exitcode == 0
    me = request.node.nodeid
    rows = cc.read_ledger()
    kid = [x for x in rows if x["pid"] == p.pid]
    assert {x["ev"] for x in kid} == {"child_start", "reserve", "end", "child_end"}
    assert all(x["bucket"] == me and x["phase"] == "call" for x in kid)
    assert sorted(k for x in kid if x["ev"] == "reserve" for k in x["kinds"]) == ["K1", "K3"]
    k5 = [x for x in rows if x["ev"] == "end" and x["kinds"] == ["K5"]]
    assert len(k5) == 1 and k5[0]["extra"]["child_pid"] == p.pid and k5[0]["pid"] == os.getpid()
    _check_mine(cc, request)


def test_t16c_a_sigkilled_child_reservation_without_an_end_counts_as_run(cc, tmp_path, request):
    """[T16c · 통과 기대] fork 자식이 감싼 minimize 안 (목적 함수) 에서 SIGKILL (부모 K4 1) → 자식의 K1 예약은 끝 없이 남고 (미종료 1 — 실행으로
    센다) 자식 끝 기록 없음 · exitcode −9 — 신호로 끝난 fork 자식의 미종료라 허용된다."""
    marker = tmp_path / "in_objective"
    p = multiprocessing.get_context("fork").Process(target=_child_slow_k1, args=(str(marker),))
    p.start()
    t_end = time.monotonic() + 60
    while not marker.exists() and time.monotonic() < t_end:
        time.sleep(0.02)
    assert marker.exists(), "자식이 감싼 minimize 안 (목적 함수) 에 닿지 않았다"
    p.kill()
    p.join(30)
    assert p.exitcode == -signal.SIGKILL
    assert [x["ev"] for x in cc.read_ledger() if x["pid"] == p.pid] == ["child_start", "reserve"]
    _check_mine(cc, request)


def test_t16c_a_child_without_a_start_record_fails_the_subsession_nodeid(cc, tmp_path, request):
    """[T16c · 통과 기대 — 하위 pytest] `_bootstrap` 을 덮어쓴 fork 자식 (계수기 시작 기록 없이 os._exit(0)) → teardown 에서 그 nodeid 실패
    ("시작 기록") · 세션 멈춤."""
    ids = ["test_inner_c_nostart.py::test_nostart"]
    r = _sub(tmp_path, {"test_inner_c_nostart.py": SRC_C_NOSTART}, _run_args(tmp_path, _run_table([(ids[0], _lim(K5=1), [])]), ids))
    assert r.rc == 2, r.tail
    c = _calls(tmp_path / "calls")
    res = c["results"][ids[0]]
    assert res["call"]["outcome"] == "passed" and res["teardown"]["outcome"] == "failed", res
    assert any("시작 기록" in x for x in res["teardown"]["c4a"]), res
    assert _bucket(c, ids[0])["kinds"]["K5"]["reserved"] == 1 and c["ok"] is False
    _check_mine(cc, request)


def test_t16c_a_child_alive_at_teardown_fails_the_subsession_nodeid(cc, tmp_path, request):
    """[T16c · 통과 기대 — 하위 pytest] join 하지 않은 fork 자식 (3 s 잠) 이 teardown 에 살아 있음 → 그 nodeid 실패 · 세션 멈춤."""
    ids = ["test_inner_c_alive.py::test_alive"]
    r = _sub(tmp_path, {"test_inner_c_alive.py": SRC_C_ALIVE}, _run_args(tmp_path, _run_table([(ids[0], _lim(K5=1), [])]), ids))
    assert r.rc == 2, r.tail
    c = _calls(tmp_path / "calls")
    res = c["results"][ids[0]]
    assert res["teardown"]["outcome"] == "failed" and any("살아 있는 fork 자식" in x for x in res["teardown"]["c4a"]), res
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16d 분리 해석기
def test_t16d_an_isolated_child_is_counted_by_creation_program_end_and_empty_group(cc, tmp_path, request):
    """[T16d · 통과 기대] `python -I <스크립트>` (새 세션) — 생성 K3 1 · 프로그램 = 스크립트 바이트 sha (selfcheck_script_d) · 자식 안의 git ·
    python 손주는 세지 않는다 (K6 0 · "계수 범위 밖" 표시) · 끝 · 그룹 빔은 teardown 의 계수기 확인이 본다."""
    script = tmp_path / "child_d.py"
    script.write_bytes(SCRIPT_D.encode("utf-8"))
    p = subprocess.Popen([sys.executable, "-I", "-B", str(script)], start_new_session=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = p.communicate(timeout=120)
    assert p.returncode == 0 and out.decode().split() == ["child-d", "0", "0"], (out, err)
    rows = cc.read_ledger()
    res = [x for x in rows if x["ev"] == "reserve"]
    assert len(res) == 1 and res[0]["kinds"] == ["K3"] and res[0]["detail"]["cls"] == "python_script"
    assert res[0]["detail"]["script_sha256"] == hashlib.sha256(SCRIPT_D.encode("utf-8")).hexdigest()
    assert res[0]["detail"]["program"] == "selfcheck_script_d"
    end = [x for x in rows if x["ev"] == "end"]
    assert len(end) == 1 and end[0]["extra"]["child_pid"] == p.pid and end[0]["extra"]["pgid"] == p.pid
    assert "세지 않는다" in end[0]["extra"]["out_of_scope"]
    _check_mine(cc, request)


def test_t16d_a_program_outside_the_allowed_set_is_blocked(cc, tmp_path, request):
    """[T16d · 통과 기대 — 하위 pytest] 허용 프로그램이 `python -I -c pass` 뿐인 nodeid 에서 다른 `-c` 코드 · `/bin/true` → 둘 다 차단 ("허용 밖
    프로그램") · 예약 0 · 그 nodeid 실패."""
    rec = tmp_path / "rec_prog.json"
    ids = ["test_inner_d_prog.py::test_prog"]
    prog = {"pass": {"class": "python_c", "code_sha256": hashlib.sha256(b"pass").hexdigest()}}
    files = {"test_inner_d_prog.py": _src(SRC_D_PROG, REC=str(rec))}
    r = _sub(tmp_path, files, _run_args(tmp_path, _run_table([(ids[0], _lim(K3=2), ["pass"])], programs=prog), ids))
    assert r.rc == 2, r.tail
    assert json.loads(rec.read_text(encoding="utf-8")) == {"python_c_other": "CallBlocked", "true": "CallBlocked"}
    b = _bucket(_calls(tmp_path / "calls"), ids[0])
    assert (b["kinds"]["K3"]["reserved"], b["kinds"]["K3"]["blocked"]) == (0, 2)
    assert all("허용 밖 프로그램" in x["cause"] for x in b["blocks"]) and len(b["blocks"]) == 2
    _check_mine(cc, request)


def test_t16d_a_group_member_left_alive_fails_the_subsession_nodeid(cc, tmp_path, request):
    """[T16d · 통과 기대 — 하위 pytest] 새 세션 자식이 손주 (10 s 잠) 를 남기고 끝남 → teardown 의 그룹 확인 (5 s) 에서 살아 있는 구성원 →
    그 nodeid 실패. 손주는 죽이지 않고 스스로 끝날 때까지 /proc 로 기다린다."""
    rec = tmp_path / "rec_group.txt"
    ids = ["test_inner_d_group.py::test_group"]
    prog = {"gcode": {"class": "python_c", "code_sha256": hashlib.sha256(GCODE.encode("utf-8")).hexdigest()}}
    files = {"test_inner_d_group.py": _src(SRC_D_GROUP, REC=str(rec), CODE=GCODE)}
    r = _sub(tmp_path, files, _run_args(tmp_path, _run_table([(ids[0], _lim(K3=1), ["gcode"])], programs=prog), ids))
    try:
        assert r.rc == 2, r.tail
        res = _calls(tmp_path / "calls")["results"][ids[0]]
        assert res["teardown"]["outcome"] == "failed" and any("살아 있는 구성원" in x for x in res["teardown"]["c4a"]), res
    finally:
        if rec.exists() and rec.read_text(encoding="utf-8").strip().isdigit():
            assert _wait_gone(int(rec.read_text(encoding="utf-8").strip())), "손주가 끝나지 않았다"
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16e 단계 귀속
def test_t16e_setup_call_teardown_and_module_fixture_attribution(cc, tmp_path, request):
    """[T16e · 통과 기대 — 하위 pytest] 함수 fixture (setup · teardown) · 본문 · 모듈 fixture (처음 세운 nodeid 의 setup · 마지막 nodeid 의 teardown)
    의 K4 가 그 단계로 귀속 · 수집 · 세션 버킷 0 · 전부 통과."""
    ids = ["test_inner_e_phases.py::test_a", "test_inner_e_phases.py::test_b"]
    table = _run_table([(ids[0], _lim(K4=4), []), (ids[1], _lim(K4=1), [])])
    r = _sub(tmp_path, {"test_inner_e_phases.py": SRC_E_PHASES}, _run_args(tmp_path, table, ids))
    assert r.rc == 0, r.tail
    c = _calls(tmp_path / "calls")
    assert c["ok"] is True and c["head"]["stage"] == "GREEN"
    assert _bucket(c, ids[0])["phases"] == {"setup": {"K4": 2}, "call": {"K4": 1}, "teardown": {"K4": 1}}
    assert _bucket(c, ids[1])["phases"] == {"teardown": {"K4": 1}}
    assert all(not (b == "session" or b.startswith("collect:")) or v["kinds"]["K4"]["attempts"] == 0 for b, v in c["buckets"].items())
    _check_mine(cc, request)


def test_t16e_a_call_during_collection_is_blocked_and_stops_before_any_test(cc, tmp_path, request):
    """[T16e · 통과 기대 — 하위 pytest] 모듈 import 중 (수집) 의 K4 → collect 버킷 상한 0 → 차단 · 수집 오류 · 첫 시험 전 중단 (반환 4 · 시험 0)."""
    ids = ["test_inner_e_collect.py::test_e"]
    r = _sub(tmp_path, {"test_inner_e_collect.py": SRC_E_COLLECT}, _run_args(tmp_path, _run_table([(ids[0], _lim(K4=1), [])]), ids))
    assert r.rc == 4, r.tail
    c = _calls(tmp_path / "calls")
    assert c["head"]["stage"] == "REJECTED" and c["results"] == {}
    k4 = _bucket(c, "collect:test_inner_e_collect.py")["kinds"]["K4"]
    assert (k4["reserved"], k4["blocked"]) == (0, 1), c["buckets"].keys()
    _check_mine(cc, request)


def test_t16e_a_call_outside_any_nodeid_is_blocked_in_the_session_bucket(cc, tmp_path, request):
    """[T16e · 통과 기대 — 하위 pytest] setup · call · teardown 밖의 hook (conftest 의 pytest_runtest_logstart) 의 K4 → session 버킷 상한 0 → 차단 ·
    세션 실패 (반환 3 — 내부 오류) · 시험 결과 0."""
    ids = ["test_inner_e_session.py::test_s"]
    files = {"conftest.py": SRC_E_CONFTEST, "test_inner_e_session.py": SRC_E_SESSION}
    r = _sub(tmp_path, files, _run_args(tmp_path, _run_table([(ids[0], _lim(K4=1), [])]), ids))
    assert r.rc == 3, r.tail
    c = _calls(tmp_path / "calls")
    k4 = _bucket(c, "session")["kinds"]["K4"]
    assert (k4["reserved"], k4["blocked"]) == (0, 1) and c["ok"] is False and ids[0] not in c["results"]
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16f 사전 차단
def test_t16f_a_disallowed_kind_is_blocked_before_the_original_runs(cc, tmp_path, request):
    """[T16f · 통과 기대 — 하위 pytest] K3 상한 0 인 nodeid 의 Popen (돌았다면 표지 파일을 만들 코드) → 표지 없음 (원 함수 미실행) · 시도 1 · 차단
    1 · 예약 0 · 원인 (종류 · nodeid · 단계 · pid · argv · 그때 수) 보존 · 그 nodeid 실패 · 세션 멈춤 (다음 nodeid 미실행)."""
    mark = tmp_path / "MARK_RAN"
    ids = ["test_inner_f.py::test_f1", "test_inner_f.py::test_f2"]
    files = {"test_inner_f.py": _src(SRC_F, MARK=str(mark))}
    r = _sub(tmp_path, files, _run_args(tmp_path, _run_table([(ids[0], _z(), []), (ids[1], _z(), [])]), ids))
    assert r.rc == 2, r.tail
    assert not mark.exists(), "차단된 호출의 원 함수가 돌았다"
    c = _calls(tmp_path / "calls")
    b = _bucket(c, ids[0])
    k3 = b["kinds"]["K3"]
    assert (k3["attempts"], k3["blocked"], k3["reserved"]) == (1, 1, 0)
    blk = b["blocks"][0]
    assert "K3 상한 0" in blk["cause"] and blk["phase"] == "call" and blk["detail"]["func"] == "subprocess.Popen"
    assert blk["detail"]["argv0"] == sys.executable and blk["counts"]["K3"] == {"reserved": 0, "blocked": 0}
    assert c["results"][ids[0]]["call"]["exc_type"] == "CallBlocked" and ids[1] not in c["results"] and c["stopped"]
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16g 상한
def test_t16g_the_second_call_over_a_limit_and_git_without_k3_are_blocked(cc, tmp_path, request):
    """[T16g · 통과 기대 — 하위 pytest] 상한 K4 1 · K3 1 · K6 1: 둘째 K4 차단 · python 으로 K3 를 다 쓴 뒤 git → K6 이 남았어도 K3 가 없어 차단
    (git 한 줄은 K3 · K6 를 함께 시도)."""
    rec = tmp_path / "rec_g1.json"
    ids = ["test_inner_g1.py::test_g1"]
    prog = {"pass": {"class": "python_c", "code_sha256": hashlib.sha256(b"pass").hexdigest()}, "git": {"class": "git"}}
    files = {"test_inner_g1.py": _src(SRC_G1, REC=str(rec))}
    r = _sub(tmp_path, files, _run_args(tmp_path, _run_table([(ids[0], _lim(K3=1, K4=1, K6=1), ["pass", "git"])], programs=prog), ids))
    assert r.rc == 2, r.tail
    assert json.loads(rec.read_text(encoding="utf-8")) == [["kill_1", "returned"], ["kill_2", "CallBlocked"], ["python_c_pass", "returned"],
                                                          ["git_without_k3", "CallBlocked"]]
    b = _bucket(_calls(tmp_path / "calls"), ids[0])
    k = b["kinds"]
    assert (k["K4"]["reserved"], k["K4"]["blocked"], k["K3"]["reserved"], k["K3"]["blocked"], k["K6"]["reserved"], k["K6"]["blocked"]) == (
        1, 1, 1, 1, 0, 1), k
    assert [x["cause"].split(" ")[0] for x in b["blocks"]] == ["K4", "K3"] and b["blocks"][1]["kinds"] == ["K3", "K6"]
    _check_mine(cc, request)


def test_t16g_git_without_k6_is_blocked_even_with_k3_left(cc, tmp_path, request):
    """[T16g · 통과 기대 — 하위 pytest] 상한 K3 2 · K6 0: git → K3 가 남았어도 K6 이 없어 차단 (반대 방향)."""
    rec = tmp_path / "rec_g2.json"
    ids = ["test_inner_g2.py::test_g2"]
    files = {"test_inner_g2.py": _src(SRC_G2, REC=str(rec))}
    r = _sub(tmp_path, files, _run_args(tmp_path, _run_table([(ids[0], _lim(K3=2), ["git"])], programs={"git": {"class": "git"}}), ids))
    assert r.rc == 2, r.tail
    assert json.loads(rec.read_text(encoding="utf-8")) == "CallBlocked"
    b = _bucket(_calls(tmp_path / "calls"), ids[0])
    assert (b["kinds"]["K3"]["blocked"], b["kinds"]["K6"]["blocked"], b["kinds"]["K3"]["reserved"]) == (1, 1, 0)
    assert b["blocks"][0]["cause"].startswith("K6 상한 0")
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16h spawn / forkserver
def test_t16h_spawn_and_forkserver_starts_are_blocked(cc, tmp_path, request):
    """[T16h · 통과 기대 — 하위 pytest] spawn · forkserver 문맥의 Process.start → 허용표 (K5 2) 와 무관하게 차단 · 원 start 미실행 (pid 없음)."""
    rec = tmp_path / "rec_h.json"
    ids = ["test_inner_h.py::test_h"]
    files = {"test_inner_h.py": _src(SRC_H, REC=str(rec))}
    r = _sub(tmp_path, files, _run_args(tmp_path, _run_table([(ids[0], _lim(K5=2), [])]), ids))
    assert r.rc == 2, r.tail
    assert json.loads(rec.read_text(encoding="utf-8")) == {"spawn": ["CallBlocked", None], "forkserver": ["CallBlocked", None]}
    b = _bucket(_calls(tmp_path / "calls"), ids[0])
    assert (b["kinds"]["K5"]["reserved"], b["kinds"]["K5"]["blocked"]) == (0, 2)
    assert [x["detail"]["context"] for x in b["blocks"]] == ["spawn", "forkserver"] and all("fork 만" in x["cause"] for x in b["blocks"])
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16i 삼킴
def test_t16i_a_swallowed_block_still_fails_the_nodeid_and_stops_the_session(cc, tmp_path, request):
    """[T16i · 통과 기대 — 하위 pytest] 차단 예외를 `except BaseException` 으로 삼킨 시험도 그 nodeid 는 실패 (원장이 정한다) · 세션 멈춤."""
    ids = ["test_inner_i.py::test_i1", "test_inner_i.py::test_i2"]
    r = _sub(tmp_path, {"test_inner_i.py": SRC_I}, _run_args(tmp_path, _run_table([(ids[0], _z(), []), (ids[1], _z(), [])]), ids))
    assert r.rc == 2, r.tail
    c = _calls(tmp_path / "calls")
    call = c["results"][ids[0]]["call"]
    assert call["outcome"] == "failed" and call["exc_type"] is None and any("차단" in x for x in call["c4a"]), call
    assert ids[1] not in c["results"] and c["stopped"]
    _check_mine(cc, request)


# ---------------------------------------------------------------- T16j 원장 · 허용표 · 모드 결속
def test_t16j_a_collect_then_run_chain_writes_and_accepts_the_run_table(cc, tmp_path, request):
    """[T16j · 통과 기대 — 하위 pytest 둘] 수집 모드 (함수표 · 수집 전용 표) → NODEIDS_A (수집 순서 · 자체 검증 먼저) · 실행용 ALLOW_A (kind
    C4A_ALLOW_RUN · source_table_sha256 · nodeids · nodeids_sha256 = NODEIDS_A 바이트 · 함수 행 ↔ nodeid · 대응 없는 nodeid 0) · B1_RECORD_A
    (입력 두 sha · 결과 sha · 매핑 불일치 0) → 같은 파일 · 같은 sha 로 실행 모드 (전체 = GREEN) 통과 · 계수 = 표."""
    calls1, calls2 = tmp_path / "calls_collect", tmp_path / "calls_run"
    files = {"test_inner_self.py": SRC_J_SELF, "test_inner_j.py": SRC_J}
    fp, fsha = _put(tmp_path, "F.json", _ftable([("test_inner_j.py", "test_one", _lim(K4=1), [])]))
    cp, csha = _put(tmp_path, "C.json", _ctable())
    r1 = _sub(tmp_path, files, ["--collect-only", "--c4a-mode", "collect", "--c4a-allow", cp, "--c4a-allow-sha256", csha, "--c4a-table", fp,
                                "--c4a-table-sha256", fsha, "--c4a-calls", calls1, tmp_path / "inner" / "test_inner_self.py",
                                tmp_path / "inner" / "test_inner_j.py"], tag="collect")
    assert r1.rc == 0, r1.tail
    ids = ["test_inner_self.py::test_self", "test_inner_j.py::test_one", "test_inner_j.py::test_two", "test_inner_j.py::test_three"]
    nb = (calls1 / "NODEIDS_A.txt").read_bytes()
    assert nb == "".join(f"{n}\n" for n in ids).encode("utf-8")
    rb = (calls1 / "ALLOW_A.json").read_bytes()
    run, rsha = json.loads(rb), hashlib.sha256(rb).hexdigest()
    assert run["kind"] == "C4A_ALLOW_RUN" and run["nodeids"] == ids and run["nodeids_sha256"] == hashlib.sha256(nb).hexdigest()
    assert (run["source_table_sha256"], run["source_collect_sha256"]) == (fsha, csha)
    assert run["allow"][ids[1]] == {"limits": _lim(K4=1), "programs": [], "row": "test_inner_j.py::test_one"}
    assert all(run["allow"][n] == {"limits": _z(), "programs": [], "row": None} for n in ids if n != ids[1])
    b1 = json.loads((calls1 / "B1_RECORD_A.json").read_text(encoding="utf-8"))
    assert b1["ok"] is True and b1["result_table"]["sha256"] == rsha and b1["mapping"]["unmatched_rows"] == []
    assert (b1["inputs"]["table"]["sha256"], b1["inputs"]["allow_collect"]["sha256"]) == (fsha, csha)
    assert b1["collected"]["nodeids_sha256"] == run["nodeids_sha256"] and b1["skipped"] == []
    c1 = _calls(calls1)
    assert c1["head"]["stage"] == "COLLECT" and c1["ok"] is True and c1["head"]["result_table"]["sha256"] == rsha
    r2 = _sub(tmp_path, files, ["--c4a-mode", "run", "--c4a-allow", calls1 / "ALLOW_A.json", "--c4a-allow-sha256", rsha, "--c4a-calls", calls2,
                                *_nodes(tmp_path, ids)], tag="run")
    assert r2.rc == 0, r2.tail
    c2 = _calls(calls2)
    assert c2["head"]["stage"] == "GREEN" and c2["ok"] is True and c2["head"]["allow"]["sha256"] == rsha
    assert _bucket(c2, ids[1])["kinds"]["K4"]["reserved"] == 1 and set(c2["results"]) == set(ids)
    assert all(c2["results"][n][w]["outcome"] == "passed" for n in ids for w in ("setup", "call", "teardown"))
    _check_mine(cc, request)


def _pre_stop(r, calls: Path, word: str) -> None:
    """수집 전 중단 — 반환 4 · 원인 문구 · 계수 폴더를 만들지 않았다 (아무것도 돌지 않았다)."""
    assert r.rc == 4, r.tail
    assert word in r.err, (word, r.tail)
    assert not calls.exists(), "수집 전 중단인데 계수 폴더가 생겼다"


def _first_stop(r, calls: Path, word: str) -> None:
    """첫 시험 전 중단 — 반환 4 · CALLS_REJECTED · 시험 결과 0 · 모든 버킷 시도 0 (실제 호출 0)."""
    assert r.rc == 4, r.tail
    c = _calls(calls)
    assert c is not None and c["head"]["stage"] == "REJECTED" and c["ok"] is False and c["results"] == {}, r.tail
    assert any(word in p for p in c["problems"]), c["problems"]
    assert all(v["kinds"][k]["attempts"] == 0 for v in c["buckets"].values() for k in KINDS)


def _b1_stop(r, calls: Path, word: str) -> None:
    """수집 모드 (b1) 의 멈춤 — 반환 4 · B1_RECORD ok false · 실행용 ALLOW_A 없음 · NODEIDS_A 는 기록으로 남음 · CALLS_COLLECT ok false."""
    assert r.rc == 4, r.tail
    b1 = json.loads((calls / "B1_RECORD_A.json").read_text(encoding="utf-8"))
    assert b1["ok"] is False and b1["result_table"] is None and any(word in p for p in b1["problems"]), b1["problems"]
    assert not (calls / "ALLOW_A.json").exists() and (calls / "NODEIDS_A.txt").exists()
    c = _calls(calls)
    assert c["head"]["stage"] == "COLLECT" and c["ok"] is False


@pytest.mark.parametrize("case", J_CASES)
def test_t16j_bindings_tables_and_ledgers_fail_closed(cc, tmp_path, request, case):
    """[T16j · 통과 기대 — 사례마다 하위 pytest 하나] 모드 인자 없음 · 표 sha 불일치 · 수집 모드에 실행용 표 · 실행 모드에 수집 전용 표 · 실행 모드에
    --c4a-table · 함수표 자리에 다른 kind · 수집 전용 표의 0 아닌 K · nodeid 행 · 함수표 sha 불일치 · nodeids_sha256 불일치 · --collect-only 없는
    수집 모드 → 수집 전 중단 / 같은 수의 nodeid 바꿔치기 · 순서 바뀜 · 자체 검증이 먼저가 아님 → 첫 시험 전 중단 / 대응 없는 표 행 · 수집 순서 ·
    허용 밖 건너뜀 → b1 멈춤 / 자체 검증 실패 → 대상 전에 멈춤 / 손상 줄 · 예약 없는 끝 → 그 nodeid 실패 / 시도 번호 빈자리 → 세션 끝 대조 실패.
    중단 사례는 모두 실제 호출 0."""
    calls = tmp_path / "calls"
    files = {"test_inner_self.py": SRC_J_SELF, "test_inner_j.py": SRC_J}
    ids = ["test_inner_self.py::test_self", "test_inner_j.py::test_one", "test_inner_j.py::test_two"]
    run = _run_table([(ids[0], _z(), []), (ids[1], _lim(K4=1), []), (ids[2], _z(), [])], selfcheck_file="test_inner_self.py")
    ftab = _ftable([("test_inner_j.py", "test_one", _lim(K4=1), [])])
    order = [tmp_path / "inner" / "test_inner_self.py", tmp_path / "inner" / "test_inner_j.py"]

    def collect_args(ctab, ft, files_order, *, collect_only=True, csha=None, fsha=None, allow=None):
        cp, cs = _put(tmp_path, "C.json", ctab) if allow is None else allow
        fp, fs = _put(tmp_path, "F.json", ft)
        return [*(["--collect-only"] if collect_only else []), "--c4a-mode", "collect", "--c4a-allow", cp, "--c4a-allow-sha256", csha or cs,
                "--c4a-table", fp, "--c4a-table-sha256", fsha or fs, "--c4a-calls", calls, *files_order]

    if case == "no_mode":
        rp, rs = _put(tmp_path, "R.json", run)
        r = _sub(tmp_path, files, ["--c4a-allow", rp, "--c4a-allow-sha256", rs, "--c4a-calls", calls, *_nodes(tmp_path, ids)])
        _pre_stop(r, calls, "--c4a-mode")
    elif case == "allow_sha_mismatch":
        rp, _ = _put(tmp_path, "R.json", run)
        r = _sub(tmp_path, files, ["--c4a-mode", "run", "--c4a-allow", rp, "--c4a-allow-sha256", "1" * 64, "--c4a-calls", calls,
                                   *_nodes(tmp_path, ids)])
        _pre_stop(r, calls, "sha256")
    elif case == "collect_with_run_table":
        r = _sub(tmp_path, files, collect_args(None, ftab, order, allow=_put(tmp_path, "R.json", run)))
        _pre_stop(r, calls, "C4A_ALLOW_RUN")
    elif case == "run_with_collect_table":
        cp, cs = _put(tmp_path, "C.json", _ctable())
        r = _sub(tmp_path, files, ["--c4a-mode", "run", "--c4a-allow", cp, "--c4a-allow-sha256", cs, "--c4a-calls", calls, *_nodes(tmp_path, ids)])
        _pre_stop(r, calls, "C4A_ALLOW_COLLECT")
    elif case == "run_with_table_arg":
        fp, fs = _put(tmp_path, "F.json", ftab)
        r = _sub(tmp_path, files, _run_args(tmp_path, run, ids, extra=("--c4a-table", fp, "--c4a-table-sha256", fs)))
        _pre_stop(r, calls, "--c4a-table")
    elif case == "table_slot_wrong_kind":
        r = _sub(tmp_path, files, collect_args(_ctable(), _ctable(), order))
        _pre_stop(r, calls, "--c4a-table 의 kind")
    elif case == "collect_table_nonzero":
        bad = _ctable(buckets={"collect": _lim(K4=1), "session": _z()})
        r = _sub(tmp_path, files, collect_args(bad, ftab, order))
        _pre_stop(r, calls, "0 이어야")
    elif case == "collect_table_rows":
        bad = _ctable(rows=[{"nodeid": ids[1], "limits": _lim(K4=1)}])
        r = _sub(tmp_path, files, collect_args(bad, ftab, order))
        _pre_stop(r, calls, "nodeid 행")
    elif case == "table_sha_mismatch":
        r = _sub(tmp_path, files, collect_args(_ctable(), ftab, order, fsha="2" * 64))
        _pre_stop(r, calls, "함수표")
    elif case == "nodeids_sha_mismatch":
        r = _sub(tmp_path, files, _run_args(tmp_path, dict(run, nodeids_sha256="0" * 64), ids))
        _pre_stop(r, calls, "nodeids_sha256")
    elif case == "collect_without_collect_only":
        r = _sub(tmp_path, files, collect_args(_ctable(), ftab, order, collect_only=False))
        _pre_stop(r, calls, "--collect-only")
    elif case == "nodeid_swap":
        r = _sub(tmp_path, files, _run_args(tmp_path, run, [ids[0], ids[1], "test_inner_j.py::test_three"]))
        _first_stop(r, calls, "부분집합")
    elif case == "nodeid_order":
        r = _sub(tmp_path, files, _run_args(tmp_path, run, [ids[0], ids[2], ids[1]]))
        _first_stop(r, calls, "부분집합")
    elif case == "run_selfcheck_not_first":
        swapped = _run_table([(ids[1], _lim(K4=1), []), (ids[0], _z(), []), (ids[2], _z(), [])], selfcheck_file="test_inner_self.py")
        r = _sub(tmp_path, files, _run_args(tmp_path, swapped, [ids[1], ids[0], ids[2]]))
        _first_stop(r, calls, "먼저가 아니다")
    elif case == "unmatched_row":
        ft = _ftable([("test_inner_j.py", "test_one", _lim(K4=1), []), ("test_inner_j.py", "test_missing", _z(), [])])
        r = _sub(tmp_path, files, collect_args(_ctable(), ft, order))
        _b1_stop(r, calls, "대응 없는 함수표 행")
    elif case == "collect_selfcheck_order":
        r = _sub(tmp_path, files, collect_args(_ctable(), ftab, list(reversed(order))))
        _b1_stop(r, calls, "먼저가 아니다")
    elif case == "disallowed_skip":
        r = _sub(tmp_path, dict(files, **{"test_inner_skip.py": SRC_J_SKIP}),
                 collect_args(_ctable(), ftab, [*order, tmp_path / "inner" / "test_inner_skip.py"]))
        _b1_stop(r, calls, "건너뜀")
    elif case == "selfcheck_failure_stops":
        r = _sub(tmp_path, dict(files, **{"test_inner_self.py": SRC_J_SELF_FAIL}), _run_args(tmp_path, run, ids))
        assert r.rc == 2, r.tail
        c = _calls(calls)
        assert c["results"][ids[0]]["call"]["outcome"] == "failed" and ids[1] not in c["results"] and ids[2] not in c["results"]
        assert "자체 검증 실패" in c["stopped"] and _bucket(c, ids[1])["kinds"]["K4"]["attempts"] == 0
    elif case == "corrupt_line":
        kid = ["test_inner_k.py::test_corrupt"]
        r = _sub(tmp_path, {"test_inner_k.py": SRC_J_CORRUPT}, _run_args(tmp_path, _run_table([(kid[0], _z(), [])]), kid))
        assert r.rc == 2, r.tail
        call = _calls(calls)["results"][kid[0]]["call"]
        assert call["outcome"] == "failed" and any("원장 손상" in x for x in call["c4a"]), call
    elif case == "end_without_reserve":
        kid = ["test_inner_k.py::test_end"]
        r = _sub(tmp_path, {"test_inner_k.py": SRC_J_END}, _run_args(tmp_path, _run_table([(kid[0], _z(), [])]), kid))
        assert r.rc == 2, r.tail
        res = _calls(calls)["results"][kid[0]]
        assert res["call"]["outcome"] == "passed" and res["teardown"]["outcome"] == "failed", res
        assert any("예약 없는 끝" in x for x in res["teardown"]["c4a"]), res
    elif case == "session_end_gap":
        kid = ["test_inner_k.py::test_gap"]
        r = _sub(tmp_path, {"test_inner_k.py": SRC_J_GAP}, _run_args(tmp_path, _run_table([(kid[0], _lim(K4=2), [])]), kid))
        assert r.rc == 1, r.tail
        c = _calls(calls)
        assert all(c["results"][kid[0]][w]["outcome"] == "passed" for w in ("setup", "call", "teardown"))
        assert c["ok"] is False and any("시도 번호" in p for p in c["problems"]), c["problems"]
    else:
        raise AssertionError(case)
    _check_mine(cc, request)
