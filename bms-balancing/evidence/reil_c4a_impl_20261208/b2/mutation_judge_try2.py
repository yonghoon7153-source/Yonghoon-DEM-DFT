"""judge_b2_try2.judge 의 변이 검사 — 진짜 입력 (M00) 은 문제 0 · 하나씩 고친 입력 (M01–M16) 은 모두 문제로 잡혀야 한다 (판정 도구가 눈을 뜨고 있는가).
입력 파일은 읽기만 한다 (고친 것은 메모리 안의 사본). M08 은 1 차의 이름 끝 (co_name) 만으로는 못 잡는 꼴 — 2 차의 qualname 검사가 살아 있는지 본다.
기록은 이 파일 옆 mutation_judge_try2.json (x 모드). usage: /usr/bin/python3.11 -I -B mutation_judge_try2.py
"""
import ast
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("judge_b2_try2", HERE / "judge_b2_try2.py")
J = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(J)


def first(inp, pred):
    return next(n for n in inp["calls"]["items"] if pred(n))


def param_ids(inp):
    return [n for n in inp["calls"]["items"] if n.split("::", 1)[1].startswith("test_t16j_bindings_tables_and_ledgers_fail_closed[")]


def target(inp, pred=lambda e: True):
    return next(e for e in inp["exp"]["targets"]["entries"] if pred(e))


def drop(inp, n):
    inp["calls"]["items"].remove(n)
    inp["calls"]["results"].pop(n)
    inp["calls"]["buckets"].pop(n, None)


def m01(inp):                                               # 매개 자체 검증 하나가 빠짐
    drop(inp, param_ids(inp)[3])


def m02(inp):                                               # 매개 자체 검증에 목록 밖 nodeid 하나가 더 있음
    ids = param_ids(inp)
    extra = ids[0].rsplit("[", 1)[0] + "[extra_case]"
    i = inp["calls"]["items"].index(ids[-1]) + 1
    inp["calls"]["items"].insert(i, extra)
    inp["calls"]["results"][extra] = copy.deepcopy(inp["calls"]["results"][ids[-1]])


def m03(inp):                                               # 매개 자체 검증 둘의 순서가 바뀜
    ids, it = param_ids(inp), inp["calls"]["items"]
    a, b = it.index(ids[1]), it.index(ids[2])
    it[a], it[b] = it[b], it[a]


def m04(inp):                                               # 매개 자체 검증 하나의 K3 예약이 1 → 2
    n = param_ids(inp)[5]
    inp["calls"]["buckets"][n]["kinds"]["K3"]["reserved"] = 2


def m05(inp):                                               # exact 자체 검증 하나의 call 이 failed
    n = first(inp, lambda n: n.startswith("tests/test_c4a_callcount.py::") and "[" not in n)
    inp["calls"]["results"][n]["call"]["outcome"] = "failed"


def m06(inp):                                               # 대상 하나의 예외 형이 RuntimeError
    inp["calls"]["results"][target(inp)["nodeid"]]["call"]["exc_type"] = "RuntimeError"


def m07(inp):                                               # 대상 하나의 기대 메시지와 stdout 이 어긋남
    target(inp)["message"] += "_x"


def m08(inp):                                               # 대상 `_WarnBox.__init__` 의 줄이 같은 이름 (co_name) 의 다른 함수 줄로 — 이름 끝만 보면 통과
    e = target(inp, lambda e: e["skeleton"]["qualname"] == "_WarnBox.__init__")
    f = e["skeleton"]["file"]
    tree = ast.parse(inp["sources"][f].decode("utf-8"))
    cands = [n.lineno for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == "__init__"
             and J.qualname_at(tree, n.body[0].lineno) not in (None, "_WarnBox.__init__")]
    if cands:
        line = sorted(cands)[0]
        moved_to = J.qualname_at(tree, line)
    else:                                                   # 같은 이름이 없으면 다른 함수의 raise 줄 (이름은 그대로 둔다)
        line = next(n.lineno for n in ast.walk(tree) if isinstance(n, ast.Raise) and J.qualname_at(tree, n.lineno) != "_WarnBox.__init__")
        moved_to = J.qualname_at(tree, line)
    r = inp["calls"]["results"][e["nodeid"]]["call"]
    path, _, name = r["exc_where"].rsplit(":", 2)
    r["exc_where"] = f"{path}:{line}:{name}"
    inp["_m08"] = {"nodeid": e["nodeid"], "moved_to_line": line, "moved_to_qualname": moved_to, "co_name_kept": name,
                   "same_name_other_def_found": bool(cands),
                   "try1_checks_would_pass": path.endswith("bms-balancing/" + f) and name == e["skeleton"]["qualname"].split(".")[-1]}


def m09(inp):                                               # 대상 하나에 실제 호출 시도 1
    n = target(inp)["nodeid"]
    inp["calls"]["buckets"][n] = {"kinds": {"K1": {"attempts": 1, "blocked": 1, "raised": 0, "reserved": 0, "returned": 0, "unfinished": 0}}}


def m10(inp):                                               # 계수기 ok false
    inp["calls"]["ok"] = False


def m11(inp):                                               # stdout 끝줄 90 failed, 43 passed
    t = inp["out_txt"].rstrip("\n").rsplit("\n", 1)
    inp["out_txt"] = t[0] + "\n" + t[1].replace("91 failed, 42 passed", "90 failed, 43 passed") + "\n"


def m12(inp):                                               # 대상 하나가 자체 검증보다 앞에
    it = inp["calls"]["items"]
    n = target(inp)["nodeid"]
    it.remove(n)
    it.insert(0, n)


def m13(inp):                                               # 골격 파일 바이트가 b0 봉인과 다름
    f = "scripts/reil_c4a_run.py"
    inp["sources"][f] = inp["sources"][f] + b"\n"


def m14(inp):                                               # 수집 오류 하나
    inp["calls"]["collect"]["errors"] = ["tests/test_reil_c4a.py: ImportError"]


def m15(inp):                                               # 대상 하나의 call 이 passed (예상 밖 통과)
    r = inp["calls"]["results"][target(inp)["nodeid"]]["call"]
    r.update({"outcome": "passed", "exc_type": None, "exc_where": None})


def m16(inp):                                               # 계수기 머리의 실행용 표 sha 가 다름
    inp["calls"]["head"]["allow"]["sha256"] = "0" * 64


MUTANTS = [("M01", m01, "매개 자체 검증 하나가 빠짐"), ("M02", m02, "매개 자체 검증에 목록 밖 nodeid 하나가 더 있음"),
           ("M03", m03, "매개 자체 검증 둘의 순서가 바뀜"), ("M04", m04, "매개 자체 검증 하나의 K3 예약 1 → 2"),
           ("M05", m05, "exact 자체 검증 하나의 call 이 failed"), ("M06", m06, "대상 하나의 예외 형이 RuntimeError"),
           ("M07", m07, "대상 하나의 기대 메시지와 stdout 이 어긋남"),
           ("M08", m08, "대상 _WarnBox.__init__ 의 기록 줄을 다른 함수의 줄로 옮기고 co_name 은 그대로 — 파일 · 이름 끝 (1 차의 검사) 만 보면 통과하는 꼴 (옮긴 곳 = m08 칸)"),
           ("M09", m09, "대상 하나에 실제 호출 시도 1"), ("M10", m10, "계수기 ok false"), ("M11", m11, "stdout 끝줄 90 failed, 43 passed"),
           ("M12", m12, "대상 하나가 자체 검증보다 앞에"), ("M13", m13, "골격 파일 바이트가 b0 봉인과 다름"), ("M14", m14, "수집 오류 하나"),
           ("M15", m15, "대상 하나의 call 이 passed (예상 밖 통과)"), ("M16", m16, "계수기 머리의 실행용 표 sha 가 다름")]


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    out = HERE / "mutation_judge_try2.json"
    if out.exists():
        print(f"이미 있음 — 하지 않는다: {out.name}", file=sys.stderr)
        return 2
    base = J.load_inputs()
    p0, _ = J.judge(copy.deepcopy(base))
    cases = [{"id": "M00", "expect": "문제 0", "problems": p0, "ok": not p0}]
    for mid, fn, what in MUTANTS:
        inp = copy.deepcopy(base)
        fn(inp)
        note = inp.pop("_m08", None)
        probs, _ = J.judge(inp)
        row = {"id": mid, "what": what, "expect": "문제 ≥ 1", "problems": probs[:5], "n_problems": len(probs), "ok": bool(probs)}
        if note:
            row["m08"] = note
        cases.append(row)
    rep = {"kind": "C4A_B2_JUDGE_MUTATION", "ok": all(c["ok"] for c in cases), "n": len(cases), "killed": sum(1 for c in cases[1:] if c["ok"]),
           "judge_sha256": hashlib.sha256((HERE / "judge_b2_try2.py").read_bytes()).hexdigest(),
           "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "inputs_sha256": base["shas"], "cases": cases}
    with open(out, "x", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    for c in cases:
        print(c["id"], "ok" if c["ok"] else "FAIL", (c.get("n_problems", len(c["problems"]))), (c["problems"][0][:110] if c["problems"] else ""))
    print(json.dumps({"ok": rep["ok"], "n": rep["n"], "killed": rep["killed"]}))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
