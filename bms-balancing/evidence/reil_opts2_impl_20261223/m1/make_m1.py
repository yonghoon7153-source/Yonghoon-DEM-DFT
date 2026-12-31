"""M1 의 네 파일을 만든다 — 시험을 부르지 않고 시험 파일의 글자 (AST) 와 커밋된 기록에서만 (요청서 v6 §6-3 · §7-1 의 M1).
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_20261223/m1/make_m1.py [--check]
  EXPECTED_NODEIDS.txt  기대 이름 642 = 2026-12-08 의 352 (그대로) + 새 시험 226 + C5 44 + C6 20 — 실행 순서대로 한 줄에 하나
  ALLOW_TABLE.json      호출 허용표 — 2026-12-08 의 78 행의 상한은 그대로 · K1 행 (새 시험) · C5 행을 더함 · 프로그램 하나를 더하고 하나의 바이트를 고침 · 고친 시험의 새 바이트
  ALLOW_COLLECT.json    수집 중의 상한 (모두 0) — 2026-12-08 의 파일 그대로
  --check : 쓰지 않고, 폴더의 파일이 지금 만든 것과 같은지 본다 (다르면 1)
RED_EXPECT.json 은 `make_red.py`, 네 파일과 시험 파일의 sha256 을 묶는 M1.json 은 `freeze.py` 가 만든다."""
import ast
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BMS = HERE.parents[2]
OLD = BMS / "evidence" / "reil_c4a_impl_20261208"
OLD_NODEIDS_SHA = "fe85bd735f209a9ab4c4c645e0f9258c8941aee4d58f5488ca88c7df64097378"
OLD_TABLE_SHA = "dd58887f"
NEW, C5, C6 = "tests/test_reil_c4a_opts2.py", "tests/test_reil_c5_pilot.py", "tests/test_reil_c6_profile.py"
KINDS = ("K1", "K2", "K3", "K4", "K5", "K6", "K7")


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- 시험 이름 — 글자에서
class Text:
    """시험 파일 하나의 글 — 매개변수의 값과 이름을 부르지 않고 읽는다."""

    def __init__(self, rel):
        self.rel, self.tree = rel, ast.parse((BMS / rel).read_text(encoding="utf-8"))
        self.names = {t.id: n.value for n in self.tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}

    def value(self, node):
        """매개변수 목록에 나오는 식만 — 상수 · 목록 · 튜플 · 사전 (열쇠만) · 다른 이름 · list(…)."""
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -self.value(node.operand)
        if isinstance(node, (ast.List, ast.Tuple)):
            out = []
            for x in node.elts:
                out += self.value(x.value) if isinstance(x, ast.Starred) else [self.value(x)]
            return out
        if isinstance(node, ast.Dict):
            return [self.value(k) for k in node.keys]
        if isinstance(node, ast.Name) and node.id in self.names:
            return self.value(self.names[node.id])
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "list" and len(node.args) == 1:
            return self.value(node.args[0])
        return Ellipsis                                                 # 글자로는 모르는 값 — 이름이 필요하면 아래에서 멈춘다

    def ids(self, mark):
        args = [a.strip() for a in mark.args[0].value.split(",")]
        values, given = self.value(mark.args[1]), next((self.value(k.value) for k in mark.keywords if k.arg == "ids"), None)
        if given is not None:
            assert len(given) == len(values), (self.rel, mark.lineno)
            return given
        out = []
        for i, v in enumerate(values):
            row = v if len(args) > 1 else [v]
            assert len(row) == len(args), (self.rel, mark.lineno, v)
            out.append("-".join(x if isinstance(x, str) and x else str(x) if isinstance(x, (int, float, bool)) or x is None else f"{a}{i}" for a, x in zip(args, row)))
        return out

    def nodeids(self):
        out = []
        for fn in self.tree.body:
            if not (isinstance(fn, ast.FunctionDef) and fn.name.startswith("test_")):
                continue
            marks = [d for d in fn.decorator_list if isinstance(d, ast.Call) and ast.unparse(d.func) == "pytest.mark.parametrize"]
            assert len(marks) == len(fn.decorator_list), (self.rel, fn.name)
            tails = [[]]
            for m in reversed(marks):                                    # 함수에 가까운 것이 앞에 온다
                tails = [t + [i] for t in tails for i in self.ids(m)]
            out += [f"{self.rel}::{fn.name}" + (f"[{'-'.join(t)}]" if t else "") for t in tails]
        assert len(out) == len(set(out)), self.rel
        return out


def expected_nodeids():
    old = (OLD / "b1/calls/NODEIDS_A.txt").read_bytes()
    assert sha(old) == OLD_NODEIDS_SHA
    parts = [old.decode("utf-8").split("\n")[:-1], *(Text(rel).nodeids() for rel in (NEW, C5, C6))]
    assert [len(p) for p in parts] == [352, 226, 44, 20], [len(p) for p in parts]
    return [n for p in parts for n in p]


# ---------------------------------------------------------------- 호출 허용표
def limits(**k):
    return dict(dict.fromkeys(KINDS, 0), **k)


def new_rows():
    """요청서 §6-1 의 K1 칸과 §6-3 의 C5 표."""
    def row(file, fn, basis, programs=(), **k):
        text = Text(file)
        at = next(n for n in text.tree.body if isinstance(n, ast.FunctionDef) and n.name == fn)
        return {"basis": basis, "file": file, "function": fn, "limits": limits(**k), "lines": [at.lineno, at.end_lineno], "programs": list(programs), "rules": [],
                "source": "요청서 v6 §6-1 · §6-3 (docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md)"}
    one = "h.run_phase_a · h.run_local 을 시작점마다 한 번 — 가짜 util 이 첫 평가에서 끝낸다"
    rows = [row(NEW, "test_t02_the_first_fun_argument_equals_the_prediction", one, K1=64), row(NEW, "test_t02_branch_values_and_their_neighbours", one, K1=56),
            row(NEW, "test_t07_first_call_error_keeps_x_first", one, K1=1), row(NEW, "test_t07_structural_partial_keeps_x_first", one, K1=1), row(NEW, "test_t07_a_partly_fixed_box", one, K1=1)]
    names = [n.name for n in Text(C5).tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
    whole = lambda head: next(n for n in names if n.startswith(head))      # 표는 이름의 앞머리로 적혀 있다
    for head in ("test_02_util_error", "test_02_an_error_inside_scipy", "test_02_structural_errors", "test_02_an_error_in_our_own_wrapper", "test_02_a_reeval_error", "test_02_unknown_option_warning",
                 "test_03_nonfinite"):
        rows.append(row(C5, whole(head), "실행 하나 — minimize 한 번", K1=1))
    for head, k1 in (("test_04_all_runs_complete", 4), ("test_04_a_stop_before_start", 3), ("test_04_the_measurement_boundary", 6)):
        rows.append(row(C5, whole(head), "작업자 둘 (fork) · 종료 신호는 작업자마다 많아야 둘", K1=k1, K4=4, K5=2))
    rows.append(row(C5, whole("test_05_global_stops"), "작업자 둘 · 스스로에게 SIGKILL 둘 · 부모의 종료 신호 · 소유하지 않은 프로세스의 정리", ("c5_sleeper",), K1=4, K3=1, K4=5, K5=2))
    rows.append(row(C5, whole("test_07_git_state"), "git 둘", ("git",), K3=2, K6=2))
    rows.append(row(C5, whole("test_08_runs_and_reeval"), "실행 둘", K1=2))
    return rows


def allow_table():
    raw = (OLD / "b0/ALLOW_A_TABLE.json").read_bytes()
    assert sha(raw).startswith(OLD_TABLE_SHA)
    t = json.loads(raw)
    old_limits = [(r["file"], r["function"], r["limits"], r["programs"]) for r in t["rows"]]
    script = next(n.value for n in Text("tests/test_c4a_callcount.py").tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "SCRIPT_D")
    code = eval(compile(ast.Expression(script), "SCRIPT_D", "eval"), {"__builtins__": {}})      # 글자만 이은 상수다 (부르는 것 없음)
    code = code.encode("utf-8") if isinstance(code, str) else code
    assert (len(code), sha(code)) == (204, "9937e96f14c16f182833e4cb9878030347754f7566e66b4d499f20f5436ca99c")
    t["programs"]["selfcheck_script_d"] = dict(t["programs"]["selfcheck_script_d"], bytes=204, sha256=sha(code), source="tests/test_c4a_callcount.py SCRIPT_D 상수 (`-B` 를 더한 바이트 — 요청서 v6 §6-2 · AE3)")
    sleeper = [c.args[0].elts[2].value for c in ast.walk(Text(C5).tree) if isinstance(c, ast.Call) and ast.unparse(c.func) == "subprocess.Popen"]
    assert len(sleeper) == 1
    t["programs"]["c5_sleeper"] = {"class": "python_c", "code_sha256": sha(sleeper[0].encode("utf-8")), "source": f"{C5} test_05_global_stops_end_only_owned_workers — python -c ({sleeper[0]!r})"}
    t["rows"] += new_rows()
    assert [(r["file"], r["function"], r["limits"], r["programs"]) for r in t["rows"][:78]] == old_limits and len(old_limits) == 78
    t["title"] = "REIL 옵션 v2 (2b) 의 함수 단위 실제 호출 허용표 — 2026-12-08 의 표에 새 시험과 C5 시험의 행을 더한 것 (요청서 v6 §6-3 · 원장 §239)"
    t["generator"] = {"file": "make_m1.py", "run": "python3 -I -B bms-balancing/evidence/reil_opts2_impl_20261223/m1/make_m1.py", "sha256": sha(Path(__file__).read_bytes()), "bytes": len(Path(__file__).read_bytes())}
    t["based_on"] = {"path": "evidence/reil_c4a_impl_20261208/b0/ALLOW_A_TABLE.json", "sha256": sha(raw), "rows": 78}
    for rel in (*t["sources"], NEW, C5, C6):
        b = (BMS / rel).read_bytes()
        t["sources"][rel] = {"bytes": len(b), "path": rel, "sha256": sha(b)}
    return t


def made():
    collect = (OLD / "b0/ALLOW_COLLECT_A.json").read_bytes()
    table = (json.dumps(allow_table(), ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")
    return {"EXPECTED_NODEIDS.txt": "".join(n + "\n" for n in expected_nodeids()).encode("utf-8"), "ALLOW_TABLE.json": table, "ALLOW_COLLECT.json": collect}


def main(argv):
    files, bad = made(), 0
    k1 = sum(r["limits"]["K1"] * sum(n.partition("[")[0] == f"{r['file']}::{r['function']}" for n in files["EXPECTED_NODEIDS.txt"].decode().split("\n"))
             for r in json.loads(files["ALLOW_TABLE.json"])["rows"] if r["file"] == NEW)
    assert k1 == 371, k1
    for name, b in files.items():
        p = HERE / name
        if argv == ["--check"]:
            same = p.is_file() and p.read_bytes() == b
            bad += not same
            print(name, "같다" if same else "다르다", sha(b))
        else:
            p.write_bytes(b)
            print(name, len(b), sha(b))
    print("새 시험의 K1 합", k1, "· 행", len(json.loads(files["ALLOW_TABLE.json"])["rows"]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
