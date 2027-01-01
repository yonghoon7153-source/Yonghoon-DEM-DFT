"""단계 실행기와 기록 확인 도구의 자가 시험 (요청서 v6 §7-2 의 목록 · M0). 가짜 저장소 · 가짜 게이트 · 가짜 명령만 쓴다 — 2b 의 코드 · 재구축한 환경 · 진짜 게이트는 부르지 않는다.

시나리오마다 새 임시 폴더에 작은 저장소를 만들고, 단계 실행기를 따로 띄워 (진짜와 같은 `python3.11 -I -B`) 종료 값 · 게이트의 부름 수 · 명령의 시작 수 · 멈춤 표지를 본다.
usage: /usr/bin/python3.11 -I -B selftest.py [시나리오의 앞머리 …]    rc 0 = 모두 기대대로
"""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_records", HERE / "check_records.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
S = C.S
REAL = HERE.parents[2]                                                      # bms-balancing — 옛 봉인과 사전 등록한 바이트의 사본을 가짜 저장소에 놓는 데에만 읽는다
PY = "/usr/bin/python3.11"

GATE = '''import hashlib, json, sys, time
from pathlib import Path
here, out = Path(__file__).resolve().parent, sys.argv[sys.argv.index("--out") + 1]
with open(here / "gates.txt", "a") as f: f.write(out + "\\n")
mode = (here / "gate_mode.txt").read_text().strip()
names = ("pins", "interpreter", "deb", "libc", "records", "installed", "unlisted", "seal")
rep = {"kind": "C4A_ENV_GATE", "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "started_utc": "", "checks": {n: {"ok": True, "n_problems": 0, "problems": []} for n in names}, "ok": True}
from datetime import datetime, timezone
rep["started_utc"] = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
def problem(name, code):
    rep["checks"][name] = {"ok": False, "n_problems": 1, "problems": [{"code": code, "msg": ""}]}; rep["ok"] = False
rc = 0
if mode == "rc1": problem("deb", "DEB_VERSION"); rc = 1
if mode == "rc2": sys.exit(2)
if mode == "rc3": problem("deb", "TOOL_ERROR"); rc = 3
if mode == "rc3_mixed": problem("deb", "TOOL_ERROR"); problem("libc", "LIBC"); rc = 3
if mode == "rc0_with_a_problem": rep["checks"]["deb"]["problems"] = [{"code": "DEB_VERSION", "msg": ""}]
if mode == "rc0_with_a_tool_error": rep["checks"]["deb"]["problems"] = [{"code": "TOOL_ERROR", "msg": ""}]
if mode == "rc0_count_only": rep["checks"]["deb"]["n_problems"] = 1
if mode == "rc0_not_ok": rep["ok"] = False
if mode == "rc1_nothing_wrong": rc = 1
if mode == "seven_checks": del rep["checks"]["seal"]
if mode == "nine_checks": rep["checks"]["more"] = {"ok": True, "n_problems": 0, "problems": []}
if mode == "other_kind": rep["kind"] = "C4A_ENV"
if mode == "other_tool": rep["tool_sha256"] = "0" * 64
if mode == "no_tool": del rep["tool_sha256"]
if mode == "own_error": rep = {"kind": "C4A_ENV_GATE", "ok": False, "tool_error": "OSError: x"}; rc = 3
if mode.startswith("sleep"): time.sleep(float(mode.split()[1]))
if mode == "signal":
    import os, signal; os.kill(os.getpid(), signal.SIGKILL)
if mode == "not_json": open(out, "x").write("{")
elif mode != "no_report":
    with open(out, "x") as f: json.dump(rep, f)
if mode == "late":
    import signal; signal.signal(signal.SIGTERM, lambda *a: sys.exit(0)); time.sleep(30)
sys.exit(rc)
'''

COMMAND = '''#!/usr/bin/python3.11 -IB
import hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
from datetime import datetime, timezone
here, a = Path(__file__).resolve().parent, sys.argv[1:]
with open(here / "starts.txt", "a") as f: f.write(json.dumps(a)[:300] + "\\n")
how = json.loads((here / "command_mode.json").read_text())
sha = lambda b: hashlib.sha256(b).hexdigest()
put = lambda q, v: (q.parent.mkdir(parents=True, exist_ok=True), q.write_text(json.dumps(v)))
if how.get("sleep"): time.sleep(how["sleep"])
if how.get("orphan"): subprocess.Popen(["/usr/bin/sleep", "30"], start_new_session=True)
if how.get("stage_file"): subprocess.run(["git", "add", "-f", how["stage_file"]], check=True)
if how.get("touch_font"): (Path(os.environ["MPLCONFIGDIR"]) / "more.json").write_text("x")
if a[:3] == ["-I", "-B", "-c"]: (Path(os.environ["MPLCONFIGDIR"]) / "fontlist.json").write_text("fonts"); print("font")
ev = Path("evidence/reil_opts2_impl_20261223")
if "pytest" in a and "--c4a-calls" in a:
    calls, mode = Path(a[a.index("--c4a-calls") + 1]), a[a.index("--c4a-mode") + 1]
    ids = (ev / "m1/EXPECTED_NODEIDS.txt").read_text().splitlines()
    if mode == "collect":
        run = {"nodeids": ids}
        put(calls / "ALLOW_A.json", run)
        (calls / "NODEIDS_A.txt").write_text("".join(n + "\\n" for n in (ids[:-1] if how.get("lost_name") else ids)))
        put(calls / "B1_RECORD_A.json", {"ok": True, "problems": [], "collect_errors": [], "skipped": ["tests/skipped.py"], "mapping": {"mismatch": 0}, "result_table": {"sha256": sha((calls / "ALLOW_A.json").read_bytes())}})
    else:
        green = len([x for x in a if x.endswith(".py")]) == 16
        expect = {r["id"]: r for r in json.loads((ev / "m1/RED_EXPECT.json").read_text())}
        items = ids if green else list(expect)
        fine = {"outcome": "passed", "exc_type": None, "exc_where": None, "c4a": []}
        results = {n: {w: dict(fine) for w in ("setup", "call", "teardown")} for n in items}
        text = ""
        if not green:
            text = "=================================== FAILURES ===================================\\n"
            for n, r in expect.items():
                if r["exc_type"]:
                    results[n]["call"] = {"outcome": "failed", "exc_type": r["exc_type"], "exc_where": os.getcwd() + "/" + r["where"], "c4a": []}
                    side = "_" * max((78 - len(n.split("::")[1])) // 2, 1)
                    text += side + " " + n.split("::")[1] + " " + side + "\\n    x\\nE       " + r["exc_type"] + ": " + (r["key"] or "x") + "\\n"
            text += "=========================== short test summary info ============================\\n"
        print(text)
        (calls / "ledger").mkdir(parents=True)
        buckets = {}
        for n in items:
            q = calls / "ledger" / (sha(n.encode())[:32] + ".jsonl"); q.write_text(n)
            buckets[n] = {"ledger": "ledger/" + q.name, "ledger_sha256": sha(q.read_bytes()), "kinds": {"K1": {"reserved": how.get("k1", {}).get(n, 0)}}}
        head = {"stage": "GREEN" if green else "RED", "mode": "run", "exitstatus": 0 if green else 1, "argv": a[a.index("pytest") + 1:], "calls_dir": str(calls.resolve()), "cwd": os.getcwd(), "python": str(Path(sys.argv[0]))}
        rec = {"head": head, "ok": True, "problems": [], "stopped": None, "not_run": [], "items": items, "results": results, "buckets": buckets, "collect": {"errors": [], "skips": ["tests/skipped.py"]}}
        put(calls / ("CALLS_GREEN_A.json" if green else "CALLS_RED_A.json"), rec)
        if green:
            Path(os.environ["REIL_C4_FIX_EVIDENCE"], "outcome.json").write_text("{}")
            for n, k in how["k1"].items():
                x = [0.5, 1.0, 0.25, 0.75]
                put(Path(os.environ["REIL_OPTS2_EVIDENCE"]) / (sha(n.encode())[:8] + ".json"), {"id": n, "points": [{"k": i, "argument": x, "x_first": x, "x_base": x, "reference": x} for i in range(k)]})
if a[1:3] == ["scripts/reil_c6_profile.py", "emit-v2"]:
    out = Path(a[3]); out.mkdir()
    for q in Path("reil_c6_rebuild_20261124").iterdir(): shutil.copyfile(q, out / q.name)
    for n in ("COBYQA_OPTIONS.json", "MANIFEST.json"): shutil.copyfile("evidence/reil_opts2_impl_request_20261223/expected_v2_" + n, out / n)
    print("emit OK")
if a[1:3] in (["scripts/reil_c6_profile.py", "check-v2"], ["scripts/reil_c6_profile.py", "check"]): print("check OK")
sys.exit(how.get("rc", 1 if "pytest" in a and "run" in a and len([x for x in a if x.endswith(".py")]) == 6 else 0))
'''


def plan(root):
    """가짜 저장소의 계획 — 단계의 명령을 짓는 함수는 진짜의 것이다."""
    repo, cwd = root / "repo", root / "repo/bms-balancing"
    ids = {f"bms-balancing/scripts/id{k}.txt": S.sha(f"identity {k}".encode()) for k in range(3)} | {f"bms-balancing/{S.NS}/MANIFEST.json": "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"}
    return {"repo": repo, "cwd": cwd, "ev": cwd / S.EV, "work": root / "work", "python": str(root / "command"), "system": str(root / "command"), "pytest_t": str(root / "pytest_t"), "gate": [PY, "-I", "-B", str(root / "gate.py")],
            "gate_sha": S.sha(GATE.encode()), "identities": ids, "stages": lambda p: {k: dict(v, limit_s=json.loads((root / "command_mode.json").read_text()).get("limit_s", v["limit_s"])) for k, v in S.stages(p).items()},
            "gate_limit_s": 2, "callcount_sha": S.sha(b"with -B"), "n_names": 12, "skipped": ["tests/skipped.py"], "base": (root / "base.txt").read_text() if (root / "base.txt").exists() else "HEAD"}


class World:
    def __init__(self):
        self.root = Path(tempfile.mkdtemp(prefix="opts2_selftest_", dir=os.environ.get("TMPDIR") or None))
        (self.root / "gate.py").write_text(GATE)
        (self.root / "command").write_text(COMMAND)
        (self.root / "command").chmod(0o755)
        self.names = [f"tests/test_{'reil_c4a_opts2' if k < 6 else 'reil_c4a'}.py::test_{k}{'_whose_name_is_longer_than_the_eighty_columns_of_a_title_line_in_the_output' if k == 1 else ''}[x-{k}]" for k in range(12)]
        self.k1 = dict(zip(self.names, (64, 64, 64, 64, 56, 56)))
        self.gate("pass")
        self.command()
        p = self.p = plan(self.root)
        shutil.copytree(REAL / S.NS, p["cwd"] / S.NS)
        shutil.copytree(REAL / "evidence/reil_opts2_impl_request_20261223", p["cwd"] / "evidence/reil_opts2_impl_request_20261223")
        for rel, text in {**{f"scripts/id{k}.txt": f"identity {k}" for k in range(3)}, **{f: "x" for f in S.FILES}, S.CALLCOUNT_TEST: "with -B", "scripts/reil_c4_h.py": "old", "scripts/other.py": "old"}.items():
            q = p["cwd"] / rel
            q.parent.mkdir(parents=True, exist_ok=True)
            q.write_text(text)
        p["ev"].mkdir(parents=True)
        (p["ev"] / "README.txt").write_text("x")
        self.git("init", "-q")
        self.git("config", "user.email", "x")
        self.git("config", "user.name", "x")
        self.commit()
        (self.root / "base.txt").write_text(subprocess.run(["git", "-C", str(p["repo"]), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip())
        self.p = plan(self.root)

    def git(self, *words):
        subprocess.run(["git", "-C", str(self.p["repo"]), *words], check=True, capture_output=True)

    def commit(self):
        self.git("add", "-A", "-f")
        self.git("commit", "-q", "--allow-empty", "-m", "x")

    def gate(self, mode):
        (self.root / "gate_mode.txt").write_text(mode)

    def command(self, **how):
        (self.root / "command_mode.json").write_text(json.dumps(dict({"k1": self.k1}, **how)))

    def run(self, *words):
        r = subprocess.run([PY, "-I", "-B", str(HERE / "selftest.py"), "--one", str(self.root), *words], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": "/root", "LANG": "C.UTF-8"})
        self.err = r.stderr
        return r.returncode

    def count(self, name):
        q = self.root / name
        return len(q.read_text().splitlines()) if q.exists() else 0

    def seen(self, *words):
        """실행기를 한 번 부르고 본 것 — (종료 값, 게이트의 부름, 명령의 시작, 멈춤 표지의 갈래)."""
        g, c = self.count("gates.txt"), self.count("starts.txt")
        rc = self.run(*words)
        q = self.p["ev"] / "STOP.json"
        return rc, self.count("gates.txt") - g, self.count("starts.txt") - c, json.loads(q.read_text())["kind"] if q.exists() else None

    def font(self):
        assert self.run("m0") == 0, self.err
        self.commit()
        return self

    def pinned(self):
        """M1 의 자리 — 시험과 허용표와 기대 목록의 바이트를 고정한다."""
        ev, m1 = self.p["ev"], self.p["ev"] / "m1"
        m1.mkdir()
        (m1 / "ALLOW_COLLECT.json").write_text("{}")
        (m1 / "ALLOW_TABLE.json").write_text("[]")
        (m1 / "EXPECTED_NODEIDS.txt").write_text("".join(n + "\n" for n in self.names))
        rows = [{"id": n, "phase": "call", "exc_type": "KeyError", "where": "tests/test_reil_c4a_opts2.py:7:test_x", "key": "'x_first'"} if k % 2 else {"id": n, "phase": None, "exc_type": None, "where": None, "key": None}
                for k, n in enumerate(self.names[:8])]
        (m1 / "RED_EXPECT.json").write_text(json.dumps(rows))
        rels = [*S.FILES, *(f"{S.EV}/m1/{n}" for n in ("ALLOW_COLLECT.json", "ALLOW_TABLE.json", "EXPECTED_NODEIDS.txt", "RED_EXPECT.json"))]
        (m1 / "M1.json").write_text(json.dumps({"files": {r: S.sha((self.p["cwd"] / r).read_bytes()) for r in rels}}))
        self.commit()
        return self

    def through(self, last):
        """m2 부터 last 까지 — 모두 기대대로."""
        for name in ("m2", "m3", "m5", "m6", "m7", "m8", "end"):
            assert self.run(name) == 0, (name, self.err)
            if name == "m5":
                C.main(["w1"], self.p)
            self.commit()
            if name == last:
                break
        return self

    def problems(self, *names):
        """확인 도구가 낸 문제 — 이름마다의 목록."""
        out = []
        for name in names:
            try:
                out += C.stage_problems(self.p, name, {})
            except Exception as exc:                                        # 읽지 못한 것도 문제다 (main 과 같다)
                out.append(f"{type(exc).__name__}: {exc}")
        return out

    def rewrite(self, rel, change):
        """기록 하나를 고쳐 다시 적는다."""
        q = self.p["ev"] / rel
        doc = json.loads(q.read_text())
        change(doc)
        q.write_text(json.dumps(doc))

    def resigned(self, name, rel, change):
        """단계의 산출을 고치고 끝 기록의 목록까지 맞춰 다시 적는다 — 해시만 보는 확인은 지나간다."""
        self.rewrite(rel, change)
        self.rewrite(f"{name}/end.json", lambda d: d.update(files=[x for x in S.listing(self.p["ev"] / name) if x["path"] not in ("start.json", "end.json")]))

    def dev_before(self, *spent, start=True, folder=True, gate=True):
        """지난 개발 실행을 손으로 지어 둔다 — spent 마다 total_s (None 이면 끝 기록 없음)."""
        ev = self.p["ev"]
        (ev / "dev").mkdir(exist_ok=True)
        with open(ev / "dev/INDEX.jsonl", "a") as f:
            for n, s in enumerate(spent, 1):
                f.write(json.dumps({"n": n, "utc": "x", "kind": "pytest", "argv": []}) + "\n")
                if folder:
                    (ev / f"dev/{n:02d}").mkdir()
                    if start:
                        (ev / f"dev/{n:02d}/start.json").write_text(json.dumps({"limit_s": 100.0}))
                    if s is not None:
                        (ev / f"dev/{n:02d}/end.json").write_text(json.dumps({"total_s": s}))
                if gate:
                    (ev / f"gates/dev_{n:02d}.rc.txt").write_text("0\n")
        return self


CASES = {}


def case(name):
    def keep(f):
        assert name not in CASES, name
        CASES[name] = f
        return f
    return keep


def same(got, want):
    return got == want, f"{got} · 기대 {want}"


# ---------------------------------------------------------------- 게이트의 답 (기록 실행 m0 로 본다)
for mode, want in {"pass": (0, 1, 1, None), "rc1": (3, 1, 0, "void"), "rc2": (3, 1, 0, "usage"), "rc3": (3, 1, 0, "hold"), "rc3_mixed": (3, 1, 0, "void"), "rc0_with_a_problem": (3, 1, 0, "void"), "rc0_with_a_tool_error": (3, 1, 0, "hold"),
                   "rc0_count_only": (3, 1, 0, "hold"), "rc0_not_ok": (3, 1, 0, "hold"), "rc1_nothing_wrong": (3, 1, 0, "hold"), "no_report": (3, 1, 0, "hold"), "not_json": (3, 1, 0, "hold"), "seven_checks": (3, 1, 0, "hold"),
                   "nine_checks": (3, 1, 0, "hold"), "other_kind": (3, 1, 0, "hold"), "other_tool": (3, 1, 0, "void"), "no_tool": (3, 1, 0, "hold"), "own_error": (3, 1, 0, "hold"), "signal": (3, 1, 0, "hold"), "sleep 5": (3, 1, 0, "hold"), "late": (3, 1, 0, "hold")}.items():
    def gate_case(mode=mode, want=want):
        w = World()
        w.gate(mode)
        return same(w.seen("m0"), want)
    CASES[f"게이트 {mode}"] = gate_case


@case("네 식별 가운데 하나가 다름")
def _():
    out = []
    for k in range(4):
        w = World()
        q = w.p["repo"] / list(w.p["identities"])[k]
        q.write_text("changed")
        w.commit()
        out.append(w.seen("m0"))
    return same(out, [(3, 0, 0, "void")] * 4)


@case("네 식별 가운데 하나가 없음 · 개발 실행")
def _():
    w = World().font()
    (w.p["repo"] / list(w.p["identities"])[1]).unlink()
    return same((w.seen("dev", "system", "x"), (w.p["ev"] / "dev").exists()), ((3, 0, 0, "void"), False))


@case("멈춤 표지가 있음 — 기록 · 개발 · 끝 게이트")
def _():
    w = World().font().pinned()
    (w.p["ev"] / "STOP.json").write_text('{"kind": "hold"}')
    w.commit()
    return same([w.seen("m2"), w.seen("dev", "system", "x"), w.seen("end")], [(2, 0, 0, "hold")] * 3)


@case("같은 이름의 기록이 있음")
def _():
    w, u, v = World().font(), World().font(), World().font()
    shutil.rmtree(u.p["ev"] / "m0")                                          # 게이트의 원문만 남은 것
    for q in (v.p["ev"] / "gates").iterdir():                                # 단계의 폴더만 남은 것
        q.unlink()
    for x in (u, v):
        shutil.rmtree(x.p["work"])
        x.commit()
    return same([x.seen("m0") for x in (w, u, v)], [(2, 0, 0, None)] * 3)


@case("앞 단계의 기록이 없음 · 기대대로 끝나지 않음")
def _():
    w = World().font().pinned()
    a = w.seen("m3")
    w.command(rc=5)
    b, c = w.seen("m2"), (w.commit(), w.seen("m3"))[1]
    (w.p["ev"] / "STOP.json").unlink()                                       # 누가 멈춤 표지를 지워도
    w.commit()
    return same([a, b, c, w.seen("m3")], [(2, 0, 0, None), (1, 1, 1, "trouble"), (2, 0, 0, "trouble"), (2, 0, 0, None)])


@case("깨끗한 커밋이 아님")
def _():
    w, v = World(), World()
    (w.p["cwd"] / "scripts/reil_c4_h.py").write_text("new")
    (v.p["repo"] / ".gitignore").write_text("*.log\n")
    v.commit()
    (v.p["ev"] / "left.log").write_text("x")                                 # .gitignore 에 가려 보이지 않는 출력
    return same([w.seen("m0"), v.seen("m0")], [(2, 0, 0, None)] * 2)


@case("M1 에서 고정한 바이트와 다름 — 기록 · 개발")
def _():
    w = World().font().pinned()
    (w.p["cwd"] / S.FILES[3]).write_text("changed")
    w.commit()
    return same([w.seen("m2"), w.seen("dev", "system", "x")], [(2, 0, 0, None)] * 2)


@case("`-B` 를 더하기 전의 계수기 시험 파일이 든 실행")
def _():
    w = World().font()
    (w.p["cwd"] / S.CALLCOUNT_TEST).write_text("without")
    dev = [w.seen("dev", "pytest", *words) for words in ((S.CALLCOUNT_TEST,), (S.CALLCOUNT_TEST + "::test_x",), ("tests",), ("-q",), ("tests/test_reil_c4a.py", S.CALLCOUNT_TEST), ("--c4a-mode", "run", "."))]
    other = w.seen("dev", "pytest", "tests/test_reil_c4a.py")
    w.commit()
    w.pinned()
    return same((dev, other, w.seen("m2")), ([(2, 0, 0, None)] * 6, (0, 1, 1, None), (2, 0, 0, None)))


@case("시간 상한을 넘긴 명령")
def _():
    w = World()
    w.command(sleep=20, limit_s=1)
    t = time.monotonic()
    got = w.seen("m0")
    end = json.loads((w.p["ev"] / "m0/end.json").read_text())
    return same((got, end["timed_out"], end["killed_by"], time.monotonic() - t < 15), ((1, 1, 1, "trouble"), True, ["SIGTERM"], True))


@case("남은 자손 프로세스 — 새 세션으로 달아난 것까지")
def _():
    w = World()
    w.command(orphan=True)
    got = w.seen("m0")
    end = json.loads((w.p["ev"] / "m0/end.json").read_text())
    left = [x["pid"] for x in end["descendants"]]
    return same((got, len(left), any(Path(f"/proc/{k}").exists() for k in left)), ((1, 1, 1, "trouble"), 1, False))


@case("종료 값이 기대와 다른 기록 실행")
def _():
    w = World()
    w.command(rc=1)
    return same(w.seen("m0"), (1, 1, 1, "trouble"))


@case("글꼴 캐시가 실행 앞에 · 실행 동안 바뀜")
def _():
    w, v = World().font().pinned(), World().font().pinned()
    (w.p["work"] / "mpl/fontlist.json").write_text("other")
    v.command(touch_font=True)
    return same([w.seen("m2"), w.seen("dev", "system", "x"), v.seen("m2")], [(2, 0, 0, None), (2, 0, 0, None), (1, 1, 1, "trouble")])


@case("시간을 넘긴 개발 실행 · 자손이 남은 개발 실행")
def _():
    w, v = World().font().dev_before(1800.0, 1798.5), World().font()
    w.command(sleep=20)
    v.command(orphan=True)
    return same([w.seen("dev", "system", "x"), v.seen("dev", "system", "x")], [(1, 1, 1, "trouble")] * 2)


# ---------------------------------------------------------------- 개발 실행의 횟수와 시간
@case("개발 실행 21 번째")
def _():
    w, v = World().font().dev_before(*[1.0] * 20), World().font().dev_before(*[1.0] * 19)
    return same([w.seen("dev", "system", "x"), v.seen("dev", "system", "x")], [(2, 0, 0, None), (0, 1, 1, None)])


@case("누적 60 분 초과")
def _():
    w, v = World().font().dev_before(1800.0, 1800.0), World().font().dev_before(1800.0, 1700.0)
    a = [w.seen("dev", "system", "x"), v.seen("dev", "system", "x")]
    return same((a, 99 < json.loads((v.p["ev"] / "dev/03/start.json").read_text())["limit_s"] <= 100), ([(2, 0, 0, None), (0, 1, 1, None)], True))


@case("끝 기록이 없는 개발 폴더는 그 실행의 상한을 다 쓴 것")
def _():
    w = World().font().dev_before(None, 5.0)
    got = w.seen("dev", "system", "x")
    return same((got, json.loads((w.p["ev"] / "dev/03/start.json").read_text())["used_before_s"]), ((0, 1, 1, None), 105.0))


@case("시작 기록조차 없는 개발 폴더는 1,800 s")
def _():
    w = World().font().dev_before(None, start=False)
    got = w.seen("dev", "system", "x")
    v = World().font().dev_before(None, None, start=False)
    return same((got, json.loads((w.p["ev"] / "dev/02/start.json").read_text())["used_before_s"], v.seen("dev", "system", "x")), ((0, 1, 1, None), 1800.0, (2, 0, 0, None)))


@case("지우거나 건너뛴 개발 번호")
def _():
    a, b, c, d, e = (World().font().dev_before(1.0, 1.0, 1.0) for _ in range(5))
    shutil.rmtree(a.p["ev"] / "dev/02")
    lines = (b.p["ev"] / "dev/INDEX.jsonl").read_text().splitlines()
    (b.p["ev"] / "dev/INDEX.jsonl").write_text("\n".join([lines[0], lines[2]]) + "\n")
    (c.p["ev"] / "gates/dev_02.rc.txt").unlink()
    (d.p["ev"] / "dev/03").rename(d.p["ev"] / "dev/04")
    shutil.copy(b.p["ev"] / "dev/INDEX.jsonl", e.p["ev"] / "dev/INDEX.jsonl")      # 색인만 번호를 건너뛰고 폴더와 게이트는 둘로 이어진 것
    shutil.rmtree(e.p["ev"] / "dev/03")
    (e.p["ev"] / "gates/dev_03.rc.txt").unlink()
    return same([x.seen("dev", "system", "x") for x in (a, b, c, d, e)], [(2, 0, 0, None)] * 5)


@case("`gates/` 에만 남은 20 번째 개발 실행")
def _():
    w = World().font().dev_before(*[1.0] * 19)
    (w.p["ev"] / "gates/dev_20.json").write_text("{}")
    return same(w.seen("dev", "system", "x"), (2, 0, 0, None))


@case("게이트가 남은 시간을 다 쓴 실행")
def _():
    w = World().font().dev_before(1800.0, 1799.5)
    w.gate("sleep 1")
    got = w.seen("dev", "pytest", "tests/test_reil_c4a.py")
    end = json.loads((w.p["ev"] / "dev/03/end.json").read_text())
    return same((got, end["launched"], end["total_s"] >= 1, w.seen("dev", "system", "x")), ((4, 1, 0, None), False, True, (2, 0, 0, None)))


@case("판정기만 부르는 개발 실행")
def _():
    w = World().font()
    a = w.seen("dev", "system", "docs/judge.py")
    left = ((w.p["ev"] / "dev/INDEX.jsonl").read_text().count("\n"), (w.p["ev"] / "dev/01/end.json").exists(), (w.p["ev"] / "gates/dev_01.json").exists())
    v = World().font().dev_before(*[1.0] * 20)
    x = World().font()
    x.gate("rc1")
    y = World().font().dev_before(1800.0, 1800.0)
    return same((a, left, [u.seen("dev", "system", "docs/judge.py")[2] for u in (v, x, y)]), ((0, 1, 1, None), (1, True, True), [0, 0, 0]))


@case("음수나 유한하지 않은 시간")
def _():
    got = []
    for bad in (-1.0, float("nan"), float("inf"), "3", True):
        got.append(World().font().dev_before(1.0, bad).seen("dev", "system", "x"))
    return same(got, [(2, 0, 0, None)] * 5)


@case("개발 실행의 emit 은 저장소 밖에만")
def _():
    w = World().font()
    return same([w.seen("dev", "venv", "scripts/reil_c6_profile.py", "emit-v2", x) for x in ("out", str(w.p["cwd"] / "out"))], [(2, 0, 0, None)] * 2)


# ---------------------------------------------------------------- 처음부터 끝까지 · 확인 도구
@case("처음부터 끝까지 — 확인 도구가 문제 0")
def _():
    w = World().font()
    dev = w.seen("dev", "pytest", "tests/test_reil_c4a.py")
    w.commit()
    w.pinned().through("end")
    return same((dev, w.problems("m0", "m2", "m3", "m5", "m6", "m7", "m8", "end", "dev", "frozen")), ((0, 1, 1, None), []))


@case("M8 을 승인한 상한으로 — 그 상한 하나만 다르다 (AO1)")
def _():
    w = World().font().pinned().through("m7")
    rc = w.run("m8", "--approved")
    w.commit()
    a, b, start = w.p, C.M8.approved(w.p), json.loads((w.p["ev"] / "m8/start.json").read_text())
    x, y = a["stages"](a), b["stages"](b)
    moved = {k: {n for n in y[k] if n != "argv" and y[k][n] != x[k][n]} for k in y if {n for n in y[k] if n != "argv" and y[k][n] != x[k][n]}}
    return same((rc, start["limit_s"], start["argv"] == x["m8"]["argv"](), moved, {n for n in b if n != "stages" and b[n] != a[n]}, list(x) == list(y), C.stage_problems(b, "m8", {}), w.problems("m8")),
                (0, 28800, True, {"m8": {"limit_s"}}, set(), True, [], ["고정한 명령이 아니다"]))


@case("M8 의 상한 — 확인 도구의 진짜 계획과 부르는 파일 (AO1)")
def _():
    a, b = S.production_plan(), C.plan()
    told = subprocess.run([PY, "-I", "-B", str(HERE / "run_m8.py"), "m3"], capture_output=True, text=True)
    return same(({k: v["limit_s"] for k, v in b["stages"](b).items()}, {n for n in b if n != "stages" and b[n] != a[n]}, told.returncode, told.stdout),
                ({"m0": 120, "m2": 120, "m3": 600, "m5": 180, "m6": 180, "m7": 180, "m8": 28800}, set(), 2, ""))


@case("떼어서 돌린 것도 끝 기록을 남김")
def _():
    w = World()
    rc = w.run("m0", "--detach")
    for _ in range(100):
        if (w.p["ev"] / "m0/end.json").exists():
            break
        time.sleep(0.1)
    return same((rc, w.problems("m0")), (0, []))


def green(name, change, *, raw=None):
    def f():
        w = World().font().pinned().through("m8")
        if raw:
            raw(w)
        else:
            w.resigned("m8", "m8/calls/CALLS_GREEN_A.json", lambda d: change(d, w))
        found = w.problems("m8")
        return bool(found), f"{len(found)} — {found[:1]}"
    CASES[f"GREEN: {name}"] = f


green("이름 하나가 빠짐", lambda d, w: (d["items"].remove(w.names[4]), d["results"].pop(w.names[4])))
green("이름은 있는데 결과가 없음", lambda d, w: d["results"].pop(w.names[4]))
green("이름 중복", lambda d, w: d["items"].append(w.names[4]))
green("차례가 바뀜", lambda d, w: d["items"].reverse())
green("마지막 이름의 실행 단계가 빠짐", lambda d, w: d["results"][w.names[-1]].pop("call"))
green("정리 단계가 빠짐", lambda d, w: d["results"][w.names[3]].pop("teardown"))
green("떨어진 이름", lambda d, w: d["results"][w.names[3]]["call"].update(outcome="failed", exc_type="AssertionError"))
green("중단 까닭이 적힘", lambda d, w: d.update(stopped="차단"))
green("돌지 않은 이름이 적힘", lambda d, w: d.update(not_run=[w.names[-1]]))
green("문제가 적힘", lambda d, w: d.update(problems=["x"]))
green("적힌 종료 값이 1", lambda d, w: d["head"].update(exitstatus=1))
green("실제 종료 값이 1", None, raw=lambda w: w.rewrite("m8/end.json", lambda d: d.update(rc=1)))
green("RED 의 결과를 GREEN 으로 다시 씀", None, raw=lambda w: (
    (w.p["ev"] / "m8/calls/CALLS_GREEN_A.json").write_text(json.dumps(dict((red := json.loads((w.p["ev"] / "m3/calls/CALLS_RED_A.json").read_text())), items=w.names, head=dict(red["head"], stage="GREEN", exitstatus=0), results={
        n: {k: {"outcome": "passed", "exc_type": None, "exc_where": None, "c4a": []} for k in ("setup", "call", "teardown")} for n in w.names}))), w.resigned("m8", "m8/calls/CALLS_GREEN_A.json", lambda d: None)))
green("개발 기록을 기록 실행으로 바꿔침", None, raw=lambda w: (w.command(), shutil.move(w.p["ev"] / "m8", w.root / "kept"), w.run("dev", "pytest", "tests/test_reil_c4a.py"), shutil.copytree(w.p["ev"] / "dev/01", w.p["ev"] / "m8"),
                                                             shutil.copytree(w.root / "kept/calls", w.p["ev"] / "m8/calls")))
green("다른 폴더에 적은 기록", lambda d, w: d["head"].update(calls_dir="/x"))
green("건너뛴 파일이 하나 더", lambda d, w: d["collect"]["skips"].append("tests/x.py"))
green("호출 원장 하나가 없음", None, raw=lambda w: (next((w.p["ev"] / "m8/calls/ledger").iterdir()).unlink(), w.resigned("m8", "m8/calls/CALLS_GREEN_A.json", lambda d: None)))
green("첫 인자가 예측과 끝자리 하나 다른 점", None, raw=lambda w: (lambda q: (q.write_text(q.read_text().replace("0.25", "0.25000000000000006", 1)), w.rewrite("m8/end.json", lambda d: d["made"].update({f"{S.EV}/t2_points": S.listing(w.p["cwd"] / f"{S.EV}/t2_points")}))))(
    next((w.p["cwd"] / f"{S.EV}/t2_points").iterdir())))
green("점 하나가 빠짐", None, raw=lambda w: (lambda q: (q.write_text(json.dumps((lambda d: dict(d, points=d["points"][1:]))(json.loads(q.read_text())))), w.rewrite("m8/end.json", lambda d: d["made"].update({f"{S.EV}/t2_points": S.listing(w.p["cwd"] / f"{S.EV}/t2_points")}))))(
    next((w.p["cwd"] / f"{S.EV}/t2_points").iterdir())))
green("출력 파일이 나중에 바뀜", None, raw=lambda w: (w.p["ev"] / "m8/stdout.log").write_text("x"))


def record(name, last, change, *names):
    def f():
        w = World().font().pinned().through(last)
        change(w)
        found = w.problems(*names)
        return bool(found), f"{len(found)} — {found[:1]}"
    CASES[f"기록: {name}"] = f


record("수집한 이름 하나가 빠짐", "m2", lambda w: ((w.p["ev"] / "m2/calls/NODEIDS_A.txt").write_text("".join(n + "\n" for n in w.names[1:])), w.resigned("m2", "m2/calls/B1_RECORD_A.json", lambda d: None)), "m2")
record("RED 의 예외형이 다름", "m3", lambda w: w.resigned("m3", "m3/calls/CALLS_RED_A.json", lambda d: d["results"][w.names[1]]["call"].update(exc_type="TypeError")), "m3")
record("RED 의 난 줄이 다름", "m3", lambda w: w.resigned("m3", "m3/calls/CALLS_RED_A.json", lambda d: d["results"][w.names[1]]["call"].update(exc_where=str(w.p["cwd"]) + "/tests/test_reil_c4a_opts2.py:8:test_x")), "m3")
record("RED 의 칸의 이름이 다름", "m3", lambda w: ((w.p["ev"] / "m3/stdout.log").write_text((w.p["ev"] / "m3/stdout.log").read_text().replace("x_first", "x_base", 1)),
                                         w.rewrite("m3/end.json", lambda d: d.update(stdout=S.told(w.p["ev"] / "m3/stdout.log", w.p["ev"]))), w.resigned("m3", "m3/calls/CALLS_RED_A.json", lambda d: None)), "m3")
record("RED 에서 통과해야 할 것이 떨어짐", "m3", lambda w: w.resigned("m3", "m3/calls/CALLS_RED_A.json", lambda d: d["results"][w.names[0]]["call"].update(outcome="failed", exc_type="KeyError")), "m3")
record("RED 에서 떨어져야 할 것이 통과", "m3", lambda w: w.resigned("m3", "m3/calls/CALLS_RED_A.json", lambda d: d["results"][w.names[1]]["call"].update(outcome="passed", exc_type=None, exc_where=None)), "m3")
record("후보 봉인의 바이트 하나", "m5", lambda w: ((w.p["cwd"] / S.SEAL_V2 / "PROFILE.json").write_text("{}"), w.rewrite("m5/end.json", lambda d: d["made"].update({S.SEAL_V2: S.listing(w.p["cwd"] / S.SEAL_V2)}))), "m5")
record("차이표에 없는 차이", "m5", lambda w: w.rewrite("m5/W1_DIFF.json", lambda d: d["cells"].pop()), "m5")
record("check 가 OK 가 아님", "m6", lambda w: ((w.p["ev"] / "m6/stdout.log").write_text("check FAIL (1)\n"), w.rewrite("m6/end.json", lambda d: d.update(stdout=S.told(w.p["ev"] / "m6/stdout.log", w.p["ev"]), files=[x for x in S.listing(w.p["ev"] / "m6") if x["path"] not in ("start.json", "end.json")]))), "m6")
record("게이트의 원문을 통과로 고쳐 적음", "m2", lambda w: w.rewrite("gates/m2.json", lambda d: d["checks"]["deb"].update(info="x")), "m2")
record("게이트의 원문이 통과가 아닌데 답만 통과", "m2", lambda w: (w.rewrite("gates/m2.json", lambda d: d["checks"]["deb"].update(ok=False, n_problems=1, problems=[{"code": "DEB_VERSION"}])),
                                                        w.rewrite("m2/end.json", lambda d: d["gate"].update(report=S.told(w.p["ev"] / "gates/m2.json", w.p["ev"])))), "m2")
record("시작 기록의 명령이 다름", "m2", lambda w: w.rewrite("m2/start.json", lambda d: d["argv"].append("-x")), "m2")
record("시작 기록의 환경이 다름", "m2", lambda w: w.rewrite("m2/start.json", lambda d: d["env"].update(TMPDIR="/tmp")), "m2")
record("인덱스에 올라간 파일", "m2", lambda w: w.rewrite("m2/end.json", lambda d: d.update(staged_after=["x"])), "m2")
record("띄운 것이 게이트보다 앞", "m2", lambda w: w.rewrite("m2/end.json", lambda d: d.update(launch_utc="2000")), "m2")
record("바꾸면 안 되는 파일이 바뀜", "m2", lambda w: ((w.p["cwd"] / "scripts/other.py").write_text("new"), w.commit()), "frozen")
record("바꾸면 안 되는 새 파일", "m2", lambda w: (w.p["cwd"] / "scripts/new.py").write_text("new"), "frozen")
record("M1 뒤에 시험을 고침", "m2", lambda w: ((w.p["cwd"] / S.FILES[13]).write_text("new"), w.commit()), "frozen")
record("개발 실행의 폴더 하나가 없음", "m2", lambda w: (w.command(), w.run("dev", "system", "x"), w.run("dev", "system", "x"), shutil.rmtree(w.p["ev"] / "dev/01")), "dev")
record("개발 실행의 합이 60 분을 넘음", "m2", lambda w: (w.command(), w.run("dev", "system", "x"), w.rewrite("dev/01/end.json", lambda d: d.update(total_s=3601.0))), "dev")
record("개발 실행의 게이트가 통과가 아님", "m2", lambda w: (w.command(), w.run("dev", "system", "x"), w.rewrite("gates/dev_01.json", lambda d: d["checks"]["deb"].update(ok=False, n_problems=1, problems=[{"code": "DEB_VERSION"}]))), "dev")
record("개발 실행의 명령이 색인과 다름", "m2", lambda w: (w.command(), w.run("dev", "system", "x"), w.rewrite("dev/01/start.json", lambda d: d["argv"].append("y"))), "dev")
record("시간 상한을 넘긴 실행", "m2", lambda w: w.rewrite("m2/end.json", lambda d: d.update(elapsed_s=122.0, total_s=130.0)), "m2")
record("자손이 남은 실행", "m2", lambda w: w.rewrite("m2/end.json", lambda d: d.update(descendants=[{"pid": 1}])), "m2")
record("끝 게이트의 원문이 통과가 아님", "end", lambda w: w.rewrite("gates/end.json", lambda d: d["checks"]["deb"].update(ok=False, n_problems=1, problems=[{"code": "DEB_VERSION"}])), "end")
record("끝 게이트가 GREEN 보다 앞", "end", lambda w: (w.rewrite("m8/end.json", lambda d: d.update(end_utc="9999"))), "end")


def main(argv):
    if argv[:1] == ["--one"]:
        root = Path(argv[1])
        if argv[-1] == "--approved":
            return S.main(argv[2:-1], C.M8.approved(plan(root)))
        return S.main(argv[2:], plan(root))
    names = [n for n in CASES if not argv or any(n.startswith(a) for a in argv)]

    def one(name):
        t = time.monotonic()
        try:
            ok, said = CASES[name]()
        except Exception as exc:
            ok, said = False, f"{type(exc).__name__}: {exc}"
        return name, bool(ok), said, round(time.monotonic() - t, 2)
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(one, names))
    for name, ok, said, _ in rows:
        print(f"{'같음' if ok else '다름'} {name} — {said}")
    print(f"시나리오 {len(rows)} — 기대대로 {sum(r[1] for r in rows)} · 아닌 것 {sum(not r[1] for r in rows)} · 도구 {S.sha((HERE / 'run_stage.py').read_bytes())} · {S.sha((HERE / 'check_records.py').read_bytes())}")
    return 0 if rows and all(r[1] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
