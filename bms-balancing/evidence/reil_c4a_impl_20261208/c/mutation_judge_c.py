"""judge_c.judge 의 변이 검사 — 진짜 GREEN 입력 (M00) 은 문제 0 · 하나씩 고친 입력 (M01–M16) 은 모두 문제로 잡혀야 한다 (판정 도구가 눈을 뜨고 있는가).
입력 파일은 읽기만 한다 (고친 것은 메모리 안의 사본). GREEN 기록 (calls/CALLS_GREEN_A.json · stdout.log · run.json) 이 있어야 돈다.
기록은 이 파일 옆 mutation_judge_c.json (x 모드). usage: /usr/bin/python3.11 -I -B mutation_judge_c.py
"""
import copy
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("judge_c", HERE / "judge_c.py")
J = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(J)
TARGET = "tests/test_reil_c4a.py::"


def _first(inp, pred):
    return next(n for n in inp["calls"]["items"] if pred(n))


def m01(inp):
    inp["calls"]["results"][_first(inp, lambda n: n.startswith(TARGET))]["call"]["outcome"] = "failed"


def m02(inp):
    inp["calls"]["results"][_first(inp, lambda n: "test_reil_c4_0b2.py::" in n)]["call"]["outcome"] = "skipped"


def m03(inp):
    n = inp["calls"]["items"][-1]
    inp["calls"]["items"].pop()
    inp["calls"]["results"].pop(n)


def m04(inp):
    it = inp["calls"]["items"]
    it[50], it[51] = it[51], it[50]


def m05(inp):
    bn = sorted(inp["calls"]["buckets"])[0]
    inp["calls"]["buckets"][bn].setdefault("kinds", {}).setdefault("K3", {})["blocked"] = 1


def m06(inp):
    n = _first(inp, lambda n: n.startswith(TARGET))
    inp["calls"]["buckets"][n] = {"kinds": {"K3": {"attempts": 1, "blocked": 0, "raised": 0, "reserved": 1, "returned": 1, "unfinished": 0}}}


def m07(inp):
    n = _first(inp, lambda n: "test_t16j_bindings_tables_and_ledgers_fail_closed[" in n)
    inp["calls"]["buckets"][n]["kinds"]["K3"]["reserved"] += 1


def m08(inp):
    inp["calls"]["head"]["stage"] = "RED"


def m09(inp):
    inp["calls"]["ok"] = False


def m10(inp):
    inp["calls"]["collect"]["skips"] = list(inp["calls"]["collect"].get("skips") or []) + ["tests/test_reil_c4e.py"]


def m11(inp):
    t = inp["out_txt"].rstrip("\n").rsplit("\n", 1)
    inp["out_txt"] = t[0] + "\n" + t[1].replace(" passed, ", " passed, 1 failed, ", 1) + "\n"


def m12(inp):
    inp["run"]["fix_outcome"] = []


def m13(inp):
    inp["calls"]["head"]["allow"]["sha256"] = "0" * 64


def m14(inp):
    inp["run"]["rc"] = 1


def m15(inp):
    inp["calls"]["results"][_first(inp, lambda n: "test_reil_c4e1_launch.py::" in n)]["teardown"]["c4a"] = ["가짜 사유"]


def m16(inp):
    inp["calls"]["alias_audit"] = [{"where": "scripts.reil_c4a_run.x", "original": "subprocess.Popen"}]


MUTANTS = [("M01", m01, "대상 nodeid 하나의 call failed"), ("M02", m02, "회귀 nodeid 하나의 call skipped"), ("M03", m03, "마지막 nodeid 가 빠짐"),
           ("M04", m04, "nodeid 둘의 순서가 바뀜"), ("M05", m05, "버킷 하나에 K3 차단 1"), ("M06", m06, "대상 nodeid 에 K3 예약 1 (상한 0)"),
           ("M07", m07, "자체 검증 매개 nodeid 하나의 K3 예약 + 1"), ("M08", m08, "계수기 머리 stage RED"), ("M09", m09, "계수기 ok false"),
           ("M10", m10, "허용 밖 모듈의 수집 건너뜀"), ("M11", m11, "stdout 끝줄에 1 failed"), ("M12", m12, "회귀 기록 fix_outcome 없음"),
           ("M13", m13, "sha 사슬 — 계수기 머리의 실행용 표 sha 가 다름"), ("M14", m14, "run rc 1"), ("M15", m15, "teardown 에 계수기 사유"),
           ("M16", m16, "별칭 감사 한 줄")]


def main():
    if sys.executable != "/usr/bin/python3.11" or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("시스템 /usr/bin/python3.11 -I -B 로 부른다", file=sys.stderr)
        return 2
    out = HERE / "mutation_judge_c.json"
    if out.exists():
        print(f"이미 있음 — 하지 않는다: {out.name}", file=sys.stderr)
        return 2
    base = J.load_inputs()
    p0, _ = J.judge(copy.deepcopy(base))
    cases = [{"id": "M00", "what": "진짜 GREEN 입력", "expect": "문제 0", "problems": p0[:5], "n_problems": len(p0), "ok": not p0}]
    for mid, fn, what in MUTANTS:
        inp = copy.deepcopy(base)
        fn(inp)
        probs, _ = J.judge(inp)
        cases.append({"id": mid, "what": what, "expect": "문제 ≥ 1", "problems": probs[:5], "n_problems": len(probs), "ok": bool(probs)})
    rep = {"kind": "C4A_C_JUDGE_MUTATION", "ok": all(c["ok"] for c in cases), "n": len(cases), "killed": sum(1 for c in cases[1:] if c["ok"]),
           "judge_sha256": hashlib.sha256((HERE / "judge_c.py").read_bytes()).hexdigest(),
           "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "inputs_sha256": base["shas"], "cases": cases}
    with open(out, "x", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, sort_keys=True, indent=1)
        f.write("\n")
    for c in cases:
        print(c["id"], "ok" if c["ok"] else "FAIL", c["n_problems"], (c["problems"][0][:110] if c["problems"] else ""))
    print(json.dumps({"ok": rep["ok"], "n": rep["n"], "killed": rep["killed"]}))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
