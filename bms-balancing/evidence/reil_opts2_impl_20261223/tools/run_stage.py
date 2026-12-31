"""COBYQA 옵션 v2 의 구현 (순서의 2b) — 단계 실행기. 요청서 v6 §7-1 – §7-4 · 정정 기록 §4 (M8 의 상한) · 원장 §239. 표준 라이브러리만 쓴다.

부름 한 번이 실행 하나다. 순서는 언제나 같다.
  1 멈춤 표지 · 같은 이름의 기록 · 앞 단계의 기록 · 고정한 바이트를 본다 (어긋나면 아무것도 쓰지 않고 거부한다).
  2 네 식별 (게이트 · 대조기 · env_profile.py · 옛 봉인의 MANIFEST) 의 바이트를 본다.
  3 시작 기록을 쓰고, 저장소 뿌리에서 고치지 않은 게이트를 새 보고서 파일로 한 번 부른다.
  4 통과 (§7-2 의 뜻) 일 때만 명령을 띄운다. 아니면 멈춤 표지를 남긴다 — 표지가 있으면 어떤 실행도 시작하지 않는다.
  5 명령이 끝나면 남은 자손을 보고 끝 기록을 쓴다.
기록 실행은 단계마다 한 번이고 다시 하지 않는다. 개발 실행은 합쳐서 20 번 · 게이트를 넣어 60 분까지이고, 판정에 쓰지 않는다.

usage (저장소 뿌리에서):
  /usr/bin/python3.11 -I -B bms-balancing/evidence/reil_opts2_impl_20261223/tools/run_stage.py <m0 | m2 | m3 | m5 | m6 | m7 | m8 | end> [--detach]
  … run_stage.py dev <pytest | venv | system> <인자 …>
rc: 0 = 명령이 기대한 값으로 끝남 (개발 실행은 명령이 끝남 · end 는 게이트 통과) · 1 = 돌았으나 멈출 일이 생김 · 2 = 거부 (시작하지 않음 · 쓴 것 0) ·
    3 = 게이트나 식별이 통과가 아님 (명령의 시작 0 · 멈춤 표지) · 4 = 게이트가 끝났을 때 남은 시간이 없음 (개발 실행 · 명령의 시작 0)
"""
import ctypes
import hashlib
import json
import math
import os
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

SP0 = "/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad"      # 재구축한 환경이 있는 곳 — 여기에는 쓰지 않는다
R = SP0 + "/reil_env18"
WORK = "/tmp/claude-0/s/949229781174/scratchpad/reil_opts2_run"                                         # SP₀ 와 R 밖의 새 폴더 — TMPDIR · MPLCONFIGDIR
EV = "evidence/reil_opts2_impl_20261223"
SEAL_V2, NS = "reil_c6_opts2_20261223", "reil_c6_rebuild_20261124"
CHECKS = ("pins", "interpreter", "deb", "libc", "records", "installed", "unlisted", "seal")
CALLCOUNT_TEST, CALLCOUNT_SHA = "tests/test_c4a_callcount.py", "60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da"      # §6-2 에 미리 적은 바이트
FILES = tuple(f"tests/test_{n}.py" for n in ("c4a_callcount", "reil_c4_0a", "reil_c4_0a_fix", "reil_c4_0b1", "reil_c4_0b1_fix", "reil_c4_0b1_fix2", "reil_c4_0b2", "reil_c4_0b2_fix", "reil_c4e",
                                             "reil_c4e1_launch", "reil_c4e1_runner", "reil_c4e_fix", "reil_c4a", "reil_c4a_opts2", "reil_c5_pilot", "reil_c6_profile"))
RED_FILES = tuple(f"tests/test_{n}.py" for n in ("c4a_callcount", "reil_c4_0b2", "reil_c4a", "reil_c4a_opts2", "reil_c5_pilot", "reil_c6_profile"))
DEV_MAX, DEV_TOTAL_S, DEV_ONE_S = 20, 3600.0, 1800.0
GATE_LIMIT_S, KILL_WAIT_S, GONE_WAIT_S = 600, 10, 5.0
FONT_CODE = ("import json, sys, time\n"
             "t = time.monotonic()\n"
             "import matplotlib, matplotlib.font_manager as fm\n"
             "print(json.dumps({'matplotlib': matplotlib.__version__, 'cachedir': matplotlib.get_cachedir(), 'n_ttf': len(fm.fontManager.ttflist), 'n_afm': len(fm.fontManager.afmlist),\n"
             "                  'elapsed_s': round(time.monotonic() - t, 3), 'executable': sys.executable, 'isolated': sys.flags.isolated, 'dont_write_bytecode': sys.dont_write_bytecode}))\n")


class Refused(Exception):
    """시작하지 않는다 — 아무것도 쓰지 않았다."""


def production_plan():
    repo = Path(__file__).resolve().parents[4]
    return {"repo": repo, "cwd": repo / "bms-balancing", "ev": repo / "bms-balancing" / EV, "work": Path(WORK), "python": R + "/venv/bin/python", "system": "/usr/bin/python3.11", "pytest_t": R + "/pytest_t",
            "gate": ["/usr/bin/python3.11", "-I", "-B", "bms-balancing/scripts/reil_c4a_env_gate.py"], "gate_sha": "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9",
            "identities": {"bms-balancing/scripts/reil_c4a_env_gate.py": "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9",
                           "bms-balancing/scripts/reil_c4_env_reseal_check.py": "b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787",
                           "degradation-degeneracy/tools/env_profile.py": "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563",
                           f"bms-balancing/{NS}/MANIFEST.json": "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"},
            "stages": stages, "gate_limit_s": GATE_LIMIT_S, "callcount_sha": CALLCOUNT_SHA}


# ---------------------------------------------------------------- 단계마다 고정한 명령 · 환경 · 시간 상한
def pytest_argv(p, mode, allow, allow_sha, calls, files, extra=()):
    return [p["python"], "-B", "-m", "pytest", *(("--collect-only", "-q") if mode == "collect" else ("-rA",)), "-p", "no:cacheprovider", "-p", "tests.c4a_callcount", "--rootdir", str(p["cwd"]),
            "--c4a-mode", mode, "--c4a-allow", allow, "--c4a-allow-sha256", allow_sha, *extra, "--c4a-calls", calls, *files]


def stages(p):
    """단계의 이름 → {argv: 부를 때 만드는 함수, limit_s, expect_rc, after: 앞 단계, pytest, env: 더하는 환경 변수, makes: 새로 만들 폴더 (cwd 에서), out: 명령이 만드는 폴더}."""
    def m1():
        return load(p["ev"] / "m1/M1.json")

    def m2():
        return load(p["ev"] / "m2/calls/B1_RECORD_A.json")["result_table"]["sha256"]
    run = lambda name, files: lambda: pytest_argv(p, "run", f"{EV}/m2/calls/ALLOW_A.json", m2(), f"{EV}/{name}/calls", files)
    seal = lambda *words: lambda: [p["python"], "-B", "scripts/reil_c6_profile.py", *words]
    return {"m0": {"argv": lambda: [p["python"], "-I", "-B", "-c", FONT_CODE], "limit_s": 120, "expect_rc": 0, "after": None},
            "m2": {"argv": lambda: pytest_argv(p, "collect", f"{EV}/m1/ALLOW_COLLECT.json", m1()["files"][f"{EV}/m1/ALLOW_COLLECT.json"], f"{EV}/m2/calls", FILES,
                                               ("--c4a-table", f"{EV}/m1/ALLOW_TABLE.json", "--c4a-table-sha256", m1()["files"][f"{EV}/m1/ALLOW_TABLE.json"])),
                   "limit_s": 120, "expect_rc": 0, "after": "m0", "pytest": True},
            "m3": {"argv": run("m3", RED_FILES), "limit_s": 600, "expect_rc": 1, "after": "m2", "pytest": True},
            "m5": {"argv": seal("emit-v2", SEAL_V2), "limit_s": 180, "expect_rc": 0, "after": "m3", "out": (SEAL_V2,)},
            "m6": {"argv": seal("check-v2", SEAL_V2), "limit_s": 180, "expect_rc": 0, "after": "m5"},
            "m7": {"argv": seal("check", NS), "limit_s": 180, "expect_rc": 0, "after": "m6"},
            "m8": {"argv": run("m8", FILES), "limit_s": 15000, "expect_rc": 0, "after": "m7", "pytest": True, "makes": (f"{EV}/fix_outcome", f"{EV}/t2_points"),
                   "env": {"REIL_C4_FIX_EVIDENCE": f"{EV}/fix_outcome", "REIL_C4_FIX_STEP": "opts2_green", "REIL_OPTS2_EVIDENCE": f"{EV}/t2_points"}}}


def base_env(p, *, tests, tmp, mpl):
    env = {"HOME": "/root", "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(tmp), "MPLCONFIGDIR": str(mpl)}
    return dict(env, PYTHONPATH=p["pytest_t"]) if tests else env


# ---------------------------------------------------------------- 작은 도구
def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def put(path, value):
    """새 파일로만 쓰고 디스크까지 내린다."""
    data = value if isinstance(value, bytes) else (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")
    with open(path, "xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    fd = os.open(Path(path).parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def told(path, start):
    raw = Path(path).read_bytes()
    return {"path": os.path.relpath(path, start), "bytes": len(raw), "sha256": sha(raw)}


def listing(root):
    """그 폴더의 파일 모두 — 링크는 따라가지 않고 링크라고 적는다."""
    out = []
    for q in sorted(Path(root).rglob("*")):
        if q.is_symlink():
            out.append({"path": str(q.relative_to(root)), "link": os.readlink(q)})
        elif q.is_file():
            out.append(told(q, root))
    return out


def git(p, *words):
    return subprocess.run(["git", "-C", str(p["repo"]), *words], capture_output=True, text=True, check=True).stdout


def tree_state(p):
    """HEAD · 커밋하지 않은 것 (근거 폴더에서는 .gitignore 에 가려 보이지 않는 출력 파일까지) · 인덱스에 올라간 것."""
    hidden = [x for x in git(p, "status", "--porcelain", "--untracked-files=all", "--ignored=matching", "--", f"bms-balancing/{EV}").splitlines() if x.startswith("!!")]
    return {"head": git(p, "rev-parse", "HEAD").strip(), "changed": git(p, "status", "--porcelain", "--untracked-files=all").splitlines() + hidden, "staged": git(p, "diff", "--cached", "--name-only").splitlines()}


# ---------------------------------------------------------------- 게이트
def judge_gate(rc, timed_out, raw, tool_sha):
    """게이트 한 번의 답 — pass · void (무효) · hold (보류) · usage (rc 2) 와 까닭 (§7-2 의 표)."""
    if timed_out or rc is None or rc < 0:
        return "hold", ["시간 초과" if timed_out else f"신호 종료 ({rc})"]
    if rc == 2:
        return "usage", ["rc 2 — 사용법이나 이미 있는 보고서 파일"]
    try:
        rep = json.loads(raw) if raw is not None else None
    except ValueError:
        rep = None
    if not isinstance(rep, dict):
        return "hold", ["보고서가 없거나 읽히지 않음"]
    checks = rep.get("checks") if isinstance(rep.get("checks"), dict) else {}
    found = [q.get("code") if isinstance(q, dict) else None for c in checks.values() if isinstance(c, dict) and isinstance(c.get("problems"), list) for q in c["problems"]]
    real = sorted({str(code) for code in found if code != "TOOL_ERROR"})
    if real:                                                                # 읽히는 문제 가운데 하나라도 도구 오류가 아니면 무효다 (rc 가 1 이든 3 이든)
        return "void", real
    if rep.get("tool_sha256") not in (tool_sha, None):
        return "void", [f"게이트의 바이트 {rep.get('tool_sha256')}"]
    if "tool_error" in rep:
        return "hold", [f"게이트 자신의 예외: {rep['tool_error']}"]
    shape = (rep.get("kind") == "C4A_ENV_GATE" and rep.get("tool_sha256") == tool_sha and set(checks) == set(CHECKS) and all(isinstance(c, dict) and type(c.get("ok")) is bool and type(c.get("n_problems")) is int and isinstance(c.get("problems"), list) for c in checks.values()))
    if found or not shape:
        return "hold", ["문제가 모두 도구 오류" if found else "보고서의 꼴이 다름"]
    if rc == 0 and rep.get("ok") is True and all(c["ok"] is True and c["n_problems"] == 0 for c in checks.values()):
        return "pass", []
    return "hold", [f"보고서가 저와 어긋남 (rc {rc} · ok {rep.get('ok')})"]


def call_gate(p, name):
    """저장소 뿌리에서 게이트를 한 번 — 원문과 종료 상태를 gates/ 에 남긴다."""
    gates = p["ev"] / "gates"
    gates.mkdir(parents=True, exist_ok=True)
    report, t0, begun = gates / f"{name}.json", time.monotonic(), utc()
    with open(gates / f"{name}.stdout.log", "xb") as so, open(gates / f"{name}.stderr.log", "xb") as se:
        rc, timed_out, _ = wait_for(subprocess.Popen([*p["gate"], "--out", str(report)], cwd=str(p["repo"]), env={"HOME": "/root", "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}, stdin=subprocess.DEVNULL, stdout=so, stderr=se,
                                                     start_new_session=True), p["gate_limit_s"])
    raw = report.read_bytes() if report.is_file() else None
    verdict, why = judge_gate(rc, timed_out, raw, p["gate_sha"])
    out = {"argv": [*p["gate"], "--out", str(report)], "rc": rc, "timed_out": timed_out, "start_utc": begun, "end_utc": utc(), "elapsed_s": round(time.monotonic() - t0, 3), "verdict": verdict, "why": why,
           "report": None if raw is None else told(report, p["ev"]), "stdout": told(gates / f"{name}.stdout.log", p["ev"]), "stderr": told(gates / f"{name}.stderr.log", p["ev"])}
    put(gates / f"{name}.rc.txt", f"{rc}\n".encode())
    return out


# ---------------------------------------------------------------- 명령 하나
def wait_for(proc, limit_s):
    """끝날 때까지 기다린다 — 상한을 넘기면 그 무리에 TERM, 그래도 남으면 KILL."""
    try:
        return proc.wait(timeout=limit_s), False, []
    except subprocess.TimeoutExpired:
        sent = []
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(proc.pid, sig)
                sent.append(sig.name)
            except ProcessLookupError:
                pass
            try:
                return proc.wait(timeout=KILL_WAIT_S), True, sent
            except subprocess.TimeoutExpired:
                continue
        return None, True, sent


def adopt():
    """고아가 된 자손이 이 프로세스의 자식이 되게 한다 (prctl PR_SET_CHILD_SUBREAPER) — 새 세션으로 달아난 것도 보인다."""
    if ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0) != 0:
        raise Refused("PR_SET_CHILD_SUBREAPER 를 켜지 못했다")


def family(pid):
    """pid 아래에서 살아 있는 프로세스 — (pid, 부모, 상태, 명령)."""
    seen = {}
    for name in os.listdir("/proc"):
        if name.isdigit():
            try:
                head, _, rest = Path(f"/proc/{name}/stat").read_text(errors="replace").rpartition(")")
                state, parent = rest.split()[:2]
                seen[int(name)] = (int(parent), state, Path(f"/proc/{name}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip() or head.partition("(")[2])
            except (OSError, ValueError):
                continue
    out, front = [], [pid]
    while front:
        front = [k for k, (parent, _, _) in seen.items() if parent in front]
        out += [{"pid": k, "parent": seen[k][0], "state": seen[k][1], "cmd": seen[k][2][:300]} for k in front if seen[k][1] != "Z"]
    return out


def leftovers():
    """명령이 끝난 뒤에도 남은 자손 — 끝나 가는 것은 잠깐 기다린다. 남은 것은 적은 뒤 끝낸다 (모두 이 도구가 띄운 것의 자손이다)."""
    end = time.monotonic() + GONE_WAIT_S
    while True:
        try:
            while os.waitpid(-1, os.WNOHANG)[0]:
                pass
        except ChildProcessError:
            pass
        left = family(os.getpid())
        if not left or time.monotonic() > end:
            break
        time.sleep(0.05)
    for one in left:
        try:
            os.kill(one["pid"], signal.SIGKILL)
        except ProcessLookupError:
            pass
    end = time.monotonic() + GONE_WAIT_S
    while left and time.monotonic() < end:                                  # 끝낸 것을 거둔다
        try:
            if not os.waitpid(-1, os.WNOHANG)[0]:
                time.sleep(0.05)
        except ChildProcessError:
            break
    return left


def launch(p, argv, env, limit_s, out):
    t0, begun = time.monotonic(), utc()
    with open(out / "stdout.log", "xb") as so, open(out / "stderr.log", "xb") as se:
        rc, timed_out, sent = wait_for(subprocess.Popen(argv, cwd=str(p["cwd"]), env=env, stdin=subprocess.DEVNULL, stdout=so, stderr=se, start_new_session=True), limit_s)
    return {"launched": True, "launch_utc": begun, "command_end_utc": utc(), "elapsed_s": round(time.monotonic() - t0, 3), "rc": rc, "timed_out": timed_out, "killed_by": sent, "descendants": leftovers(),
            "stdout": told(out / "stdout.log", p["ev"]), "stderr": told(out / "stderr.log", p["ev"])}


# ---------------------------------------------------------------- 시작하기 전에 보는 것
def stop(p, name, kind, why):
    """멈춤 표지 — 이것이 있으면 그 뒤의 어떤 실행도 시작하지 않는다. 지우는 것은 이 도구가 하지 않는다."""
    if not (p["ev"] / "STOP.json").exists():
        put(p["ev"] / "STOP.json", {"run": name, "kind": kind, "why": why, "utc": utc()})


def refuse_if_stopped(p):
    if os.path.lexists(p["ev"] / "STOP.json"):
        raise Refused(f"멈춤 표지가 있다 — {(p['ev'] / 'STOP.json').read_text(encoding='utf-8')[:300]}")


def identity_problems(p):
    out = []
    for rel, want in p["identities"].items():
        q = p["repo"] / rel
        got = sha(q.read_bytes()) if q.is_file() and not q.is_symlink() else None
        if got != want:
            out.append(f"{rel}: {got} ≠ {want}")
    return out


def pinned_problems(p):
    """M1 에서 고정한 바이트 (시험 · 허용표 · 기대 목록) 가 그대로인가."""
    pinned = load(p["ev"] / "m1/M1.json")["files"]
    if not pinned:
        return ["m1/M1.json 의 목록이 비었다"]
    return [rel for rel, want in pinned.items() if not (p["cwd"] / rel).is_file() or sha((p["cwd"] / rel).read_bytes()) != want]


def callcount_problem(p, argv):
    """계수기의 자체 시험 파일이 드는 명령이면, 그 파일은 `-B` 를 더한 바이트여야 한다 (§7-3). 폴더를 주거나 아무 파일도 주지 않은 것도 드는 것으로 본다."""
    if "pytest" not in argv:
        return None
    words = argv[argv.index("pytest") + 1:]
    paths = [w.partition("::")[0] for w, before in zip(words, ["", *words]) if before != "--rootdir"]
    whole = any((p["cwd"] / w).is_dir() and (p["cwd"] / CALLCOUNT_TEST).resolve().is_relative_to((p["cwd"] / w).resolve()) for w in paths if w)
    if not whole and any(w.endswith(".py") for w in paths) and not any(os.path.basename(w) == os.path.basename(CALLCOUNT_TEST) for w in paths):
        return None
    q = p["cwd"] / CALLCOUNT_TEST
    got = sha(q.read_bytes()) if q.is_file() else None
    return None if got == p["callcount_sha"] else f"{CALLCOUNT_TEST} 의 바이트 {got} — `-B` 를 더한 것 ({p['callcount_sha'][:8]}…) 이 아니다"


def font_cache(p):
    """M0 에서 만든 글꼴 캐시 — (폴더, 그때 적은 목록)."""
    end = load(p["ev"] / "m0/end.json")
    if end.get("rc") != 0 or not end.get("mpl_after"):
        raise Refused("M0 의 글꼴 캐시 기록이 없거나 비었다")
    return p["work"] / "mpl", end["mpl_after"]


# ---------------------------------------------------------------- 기록 실행
def recorded(p, name):
    spec, out = p["stages"](p)[name], p["ev"] / name
    refuse_if_stopped(p)
    if os.path.lexists(out) or any((p["ev"] / "gates").glob(f"{name}.*")):
        raise Refused(f"{name} 의 기록이 이미 있다 — 다시 하지 않는다")
    if spec["after"]:
        if not (p["ev"] / spec["after"] / "end.json").is_file():
            raise Refused(f"앞 단계 {spec['after']} 의 끝 기록이 없다")
        before = load(p["ev"] / spec["after"] / "end.json")
        if before.get("ok") is not True:
            raise Refused(f"앞 단계 {spec['after']} 이 기대대로 끝나지 않았다")
    state = tree_state(p)
    if state["changed"]:
        raise Refused(f"깨끗한 커밋이 아니다 — {state['changed'][:5]}")
    for rel in (*spec.get("makes", ()), *spec.get("out", ())):
        if os.path.lexists(p["cwd"] / rel):
            raise Refused(f"{rel} 이 이미 있다")
    if name == "m0":
        mpl, cache = p["work"] / "mpl", None
        if os.path.lexists(mpl):
            raise Refused(f"글꼴 캐시 폴더가 이미 있다 — {mpl}")
    else:
        if pinned_problems(p):
            raise Refused(f"M1 에서 고정한 바이트와 다르다 — {pinned_problems(p)[:5]}")
        mpl, cache = font_cache(p)
        if listing(mpl) != cache:
            raise Refused("글꼴 캐시가 M0 에 적은 것과 다르다")
    argv = spec["argv"]()
    if callcount_problem(p, argv):
        raise Refused(callcount_problem(p, argv))
    tmp = p["work"] / f"tmp_{name}"
    if os.path.lexists(tmp):
        raise Refused(f"임시 폴더가 이미 있다 — {tmp}")
    adopt()
    if not identified(p, name):
        return 3
    out.mkdir(parents=True)
    return begin(p, name, {"kind": "OPTS2_RECORDED_RUN", "run": name, "argv": argv, "env": dict(base_env(p, tests=spec.get("pytest", False), tmp=tmp, mpl=mpl), **spec.get("env", {})), "cwd": str(p["cwd"]),
                           "limit_s": spec["limit_s"], "expect_rc": spec["expect_rc"], "mpl_before": cache, "tree": state}, out, (tmp, *(() if cache else (mpl,)), *(p["cwd"] / rel for rel in spec.get("makes", ()))),
                 [p["cwd"] / rel for rel in (*spec.get("makes", ()), *spec.get("out", ()))])


def identified(p, name):
    """네 식별 가운데 하나라도 다르거나 없으면 멈춤 표지를 남긴다 (게이트의 부름 0)."""
    bad = identity_problems(p)
    if bad:
        stop(p, name, "void", bad)
        print(json.dumps({"run": name, "gate": "void", "why": bad, "launched": False}, ensure_ascii=False))
    return not bad


def begin(p, name, start, out, new_dirs, made, t0=None):
    """시작 기록 → 게이트 → 명령 → 끝 기록. t0 가 오면 (개발 실행) 상한은 게이트까지 넣어 그때부터 센 마감이다."""
    deadline, t0 = t0 is not None, time.monotonic() if t0 is None else t0
    put(out / "start.json", dict(start, start_utc=utc(), tool_sha256=sha(Path(__file__).read_bytes()), runner={"executable": sys.executable, "version": sys.version.split()[0]}))
    gate = call_gate(p, name)
    end = {"kind": start["kind"] + "_END", "run": name, "gate": gate, "launched": False}
    left = start["limit_s"] - (time.monotonic() - t0 if deadline else 0)
    if gate["verdict"] != "pass":
        stop(p, name, gate["verdict"], gate["why"])
        rc = 3
    elif left <= 0:
        end["why_not"] = "게이트가 끝났을 때 남은 시간이 없다"
        rc = 4
    else:
        for d in new_dirs:
            d.mkdir(parents=True)
        end.update(launch(p, start["argv"], start["env"], left, out))
        end["mpl_after"] = listing(start["env"]["MPLCONFIGDIR"])
        end["made"] = {os.path.relpath(d, p["cwd"]): listing(d) for d in made}
        trouble = [w for w, yes in (("시간 상한을 넘김", end["timed_out"]), ("남은 자손 프로세스", end["descendants"]), ("글꼴 캐시가 바뀜", start["mpl_before"] is not None and end["mpl_after"] != start["mpl_before"]),
                                    (f"종료 값 {end['rc']} (기대 {start.get('expect_rc')})", start["kind"] == "OPTS2_RECORDED_RUN" and end["rc"] != start["expect_rc"])) if yes]
        end["trouble"], end["ok"] = trouble, not trouble
        if trouble:
            stop(p, name, "trouble", trouble)
        rc = 1 if trouble else 0
    end.update(end_utc=utc(), total_s=round(time.monotonic() - t0, 3), files=[x for x in listing(out) if x["path"] != "start.json"], staged_after=git(p, "diff", "--cached", "--name-only").splitlines())
    put(out / "end.json", end)
    print(json.dumps({"run": name, "gate": gate["verdict"], "why": gate["why"], "launched": end["launched"], "rc": end.get("rc"), "elapsed_s": end.get("elapsed_s"), "total_s": end["total_s"], "trouble": end.get("trouble")}, ensure_ascii=False))
    return rc


def last_gate(p):
    """M9 의 끝 게이트 — 명령은 없다."""
    refuse_if_stopped(p)
    if any((p["ev"] / "gates").glob("end.*")):
        raise Refused("끝 게이트의 기록이 이미 있다")
    if not (p["ev"] / "m8/end.json").is_file():
        raise Refused("m8 의 끝 기록이 없다")
    if not identified(p, "end"):
        return 3
    gate = call_gate(p, "end")
    if gate["verdict"] != "pass":
        stop(p, "end", gate["verdict"], gate["why"])
    print(json.dumps({"run": "end", "gate": gate["verdict"], "why": gate["why"]}, ensure_ascii=False))
    return 0 if gate["verdict"] == "pass" else 3


# ---------------------------------------------------------------- 개발 실행
def dev_tally(p):
    """지금까지의 개발 실행 — (번호의 목록, 쓴 시간의 합). 색인 · 폴더 · 게이트 원문의 번호가 1 부터 빈 곳 없이 서로 같지 않으면 거부한다."""
    dev = p["ev"] / "dev"
    index = [json.loads(line)["n"] for line in (dev / "INDEX.jsonl").read_text(encoding="utf-8").splitlines()] if (dev / "INDEX.jsonl").is_file() else []
    folders = sorted(q.name for q in dev.iterdir() if q.name != "INDEX.jsonl") if dev.is_dir() else []
    gates = sorted({q.name.partition(".")[0] for q in (p["ev"] / "gates").glob("dev_*")})
    want = [f"{k:02d}" for k in range(1, len(index) + 1)]
    if index != list(range(1, len(index) + 1)) or folders != want or gates != [f"dev_{w}" for w in want]:
        raise Refused(f"개발 실행의 번호가 서로 다르다 — 색인 {index} · 폴더 {folders} · 게이트 {gates}")
    used = 0.0
    for w in want:
        start, end = (load(dev / w / f"{x}.json") if (dev / w / f"{x}.json").is_file() else {} for x in ("start", "end"))
        spent = end["total_s"] if "total_s" in end else start.get("limit_s", DEV_ONE_S)      # 끝 기록이 없으면 그 실행의 상한을, 시작 기록조차 없으면 1,800 s 를 쓴 것으로 센다
        if type(spent) not in (int, float) or not math.isfinite(spent) or spent < 0:
            raise Refused(f"개발 실행 {w} 의 시간이 {spent!r} 이다")
        used += spent
    return index, used


def development(p, kind, words):
    refuse_if_stopped(p)
    t0 = time.monotonic()
    index, used = dev_tally(p)
    n, limit = len(index) + 1, min(DEV_TOTAL_S - used, DEV_ONE_S)
    if n > DEV_MAX:
        raise Refused(f"개발 실행은 {DEV_MAX} 번까지다")
    if limit <= 0:
        raise Refused(f"개발 실행의 시간을 다 썼다 — {used:.1f} s")
    mpl, cache = font_cache(p)
    if listing(mpl) != cache:
        raise Refused("글꼴 캐시가 M0 에 적은 것과 다르다")
    heads = {"pytest": [p["python"], "-B", "-m", "pytest", "-p", "no:cacheprovider", "--rootdir", str(p["cwd"])], "venv": [p["python"], "-B"], "system": [p["system"], "-I", "-B"]}
    if kind not in heads or not words:
        raise Refused("dev <pytest | venv | system> <인자 …>")
    argv = [*heads[kind], *words]
    if callcount_problem(p, argv):
        raise Refused(callcount_problem(p, argv))
    if (p["ev"] / "m1/M1.json").is_file() and pinned_problems(p):
        raise Refused(f"M1 에서 고정한 바이트와 다르다 — {pinned_problems(p)[:5]}")
    if kind == "venv" and any(w.startswith("emit") for w in words) and (not os.path.isabs(words[-1]) or Path(words[-1]).resolve().is_relative_to(p["repo"].resolve())):
        raise Refused("개발 실행의 emit 은 저장소 밖에만 쓴다")
    adopt()
    name = f"dev_{n:02d}"
    out, tmp = p["ev"] / "dev" / f"{n:02d}", p["work"] / f"tmp_{name}"
    if os.path.lexists(tmp):
        raise Refused(f"임시 폴더가 이미 있다 — {tmp}")
    state = tree_state(p)
    if not identified(p, name):
        return 3
    (p["ev"] / "dev").mkdir(parents=True, exist_ok=True)
    with open(p["ev"] / "dev/INDEX.jsonl", "ab") as f:                      # 무엇보다 먼저 — 번호와 시각을 디스크까지
        f.write((json.dumps({"n": n, "utc": utc(), "kind": kind, "argv": argv}, ensure_ascii=False) + "\n").encode("utf-8"))
        f.flush()
        os.fsync(f.fileno())
    out.mkdir()
    copy = out / "mpl"
    shutil.copytree(mpl, copy)                                              # 한 방향 — 개발 실행의 캐시는 되돌려 쓰지 않는다
    rel = f"{EV}/dev/{n:02d}"
    env = dict(base_env(p, tests=kind == "pytest", tmp=tmp, mpl=copy), REIL_C4_FIX_EVIDENCE=f"{rel}/fix_outcome", REIL_C4_FIX_STEP=name, REIL_OPTS2_EVIDENCE=f"{rel}/t2_points")
    return begin(p, name, {"kind": "OPTS2_DEV_RUN", "run": name, "n": n, "argv": argv, "env": env, "cwd": str(p["cwd"]), "limit_s": limit, "used_before_s": round(used, 3), "mpl_before": listing(copy), "tree": state},
                 out, (tmp, out / "fix_outcome", out / "t2_points"), [], t0=t0)


# ---------------------------------------------------------------- 부름
def detach(p, name):
    """세션을 떼어 뒤에서 돌린다 — 부른 쪽이 끝나도 이어진다. 이 도구의 출력은 작업 폴더의 파일로 간다."""
    p["work"].mkdir(parents=True, exist_ok=True)
    log = p["work"] / f"{name}.{int(time.time())}.runner.log"
    if os.fork():
        os._exit(0)
    os.setsid()
    if os.fork():
        os._exit(0)
    fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    os.dup2(os.open(os.devnull, os.O_RDONLY), 0)
    os.dup2(fd, 1)
    os.dup2(fd, 2)


def main(argv, p=None):
    p = production_plan() if p is None else p
    if not (sys.flags.isolated and sys.dont_write_bytecode) or os.path.realpath(sys.executable) != "/usr/bin/python3.11":
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    try:
        if len(argv) >= 2 and argv[0] == "dev":
            return development(p, argv[1], argv[2:])
        if argv[1:] not in ([], ["--detach"]) or not argv or argv[0] not in (*p["stages"](p), "end"):
            raise Refused(__doc__.split("usage")[1])
        if argv[1:]:
            detach(p, argv[0])
        return last_gate(p) if argv[0] == "end" else recorded(p, argv[0])
    except Refused as why:
        print(f"거부 — 시작하지 않는다: {why}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
