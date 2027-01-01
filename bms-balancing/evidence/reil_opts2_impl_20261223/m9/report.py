"""결과 보고서의 수를 기록에서 읽어 넣는다 (요청서 v6 §7-2 의 확인 도구 — '기록에 없는 값을 손으로 적지 않는다'). 틀 `RESULT.tpl.md` 의 {{이름}} 을 채운다.
usage (저장소 뿌리에서): /usr/bin/python3.11 -I -B bms-balancing/evidence/reil_opts2_impl_20261223/m9/report.py [--write]
--write 는 보고서와 `CODE.diff` (승인 때의 커밋에서 지금까지 — 스크립트 일곱 · 고친 시험 다섯 · 판정기와 외곽의 v3 → v4) 를 쓴다. 없으면 지금 문서가 기록에서 다시 만든 것과 같은지만 본다. 기록 확인 도구 (`tools/check_records.py all`) 가 문제를 하나라도 적으면 쓰지 않는다. 표준 라이브러리만 · 2b 의 코드를 부르지 않는다."""
import contextlib
import importlib.util
import io
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV, BMS = HERE.parent, HERE.parents[2]
REPO = BMS.parent
DOC = BMS / "docs/REIL_COBYQA_OPTS_IMPL_RESULT_20270101.md"
SCRIPTS = ("reil_c6_profile", "reil_c5_pilot", "reil_c4_e3a", "reil_c4_h", "reil_c4_hb", "reil_c4a_run", "reil_c4a_launch")
PAIRS = (("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", "docs/REIL_C4A_JUDGE_DRAFT_v4_20261223.py.txt"), ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", "docs/REIL_C4A_OUTER_DRAFT_v4_20261223.py.txt"))
WHAT = {"m0": "글꼴 캐시", "m2": "수집", "m3": "RED — 구현 전 여섯 파일", "m5": "`emit-v2` — 후보 봉인", "m6": "`check-v2`", "m7": "옛 봉인 `check NS`", "m8": "GREEN — 16 파일"}


def tool(name):
    sys.path.insert(0, str(EV / "tools"))
    spec = importlib.util.spec_from_file_location(name, EV / "tools" / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S, C = tool("run_stage"), tool("check_records")
read = lambda rel: json.loads((EV / rel).read_text(encoding="utf-8"))
git = lambda *words: subprocess.run(["git", "-C", str(REPO), *words], capture_output=True, check=True).stdout
short = lambda x: f"`{x[:8]}…`"
num = lambda v, k=1: f"{v:,.{k}f}"


def records():
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        rc = C.main(["all"])
    return rc, said.getvalue().strip().splitlines()


def gate_row(name):
    g = read(f"gates/{name}.json")
    good = sum(c["ok"] is True for c in g["checks"].values()) if isinstance(g["checks"], dict) else sum(c["ok"] is True for c in g["checks"])
    rc = (EV / f"gates/{name}.rc.txt").read_text(encoding="utf-8").split()[0]
    return f"{good} / {len(g['checks'])} 같음 · rc {rc}"


def run_table():
    rows = ["| 순서 | 단계 | 직전 게이트 | 종료 값 (기대) | 걸린 시간 / 상한 | 남은 자손 | 출력 (B) · 오류 출력 (B) |", "|---|---|---|---|---|---|---|"]
    for i, (name, what) in enumerate(WHAT.items(), 1):
        a, b = read(f"{name}/start.json"), read(f"{name}/end.json")
        rows.append(f"| {i} | {name.upper()} {what} | {gate_row(name)} | {b['rc']} ({a['expect_rc']}) | {num(b['elapsed_s'])} s / {a['limit_s']:,} s | {len(b['descendants'])} | {b['stdout']['bytes']:,} · {b['stderr']['bytes']:,} |")
    return "\n".join([*rows, f"| 끝 | 끝 게이트 | {gate_row('end')} | — | — | — | — |"])


def code_table():
    rows = ["| 파일 | 앞 | 지금 | 빠진 줄 · 더한 줄 |", "|---|---|---|---|"]
    for name in [f"scripts/{n}.py" for n in SCRIPTS]:
        was, now = git("show", f"{C.BASE}:bms-balancing/{name}"), (BMS / name).read_bytes()
        plus, minus, _ = git("diff", "--numstat", C.BASE, "--", f"bms-balancing/{name}").decode().split("\t")
        rows.append(f"| `{name}` | {short(S.sha(was))} | {short(S.sha(now))} | {minus} · {plus} |")
    for old, name in PAIRS:
        b = (BMS / name).read_bytes()
        plus, minus = count(BMS / old, BMS / name)
        rows.append(f"| `{name}` (새 파일 — v3 의 사본에서) | — | {short(S.sha(b))} · {len(b):,} B | {minus} · {plus} |")
    return "\n".join(rows)


def count(a, b):
    """두 파일의 더한 줄 · 빠진 줄."""
    import difflib
    x, y = (p.read_text(encoding="utf-8").splitlines() for p in (a, b))
    ops = [op for op in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if op[0] != "equal"]
    return sum(l - k for *_, k, l in ops), sum(j - i for _, i, j, *_ in ops)


def seal_table():
    d = read("m5/W1_DIFF.json")
    rows = ["| 파일 | 옛 봉인 | 후보 봉인 | |", "|---|---|---|---|"]
    rows += [f"| `{n}` | {short(h['old'])} | {short(h['new'])} | {'같은 바이트' if h['old'] == h['new'] else '**다름** (등록 값과 같음)'} |" for n, h in d["files"].items()]
    cells = ["| 다른 칸 | 옛 값 | 새 값 |", "|---|---|---|"] + [f"| `{c['file']}` · `{c['cell']}` | {c['old'] if len(str(c['old'])) < 20 else short(str(c['old']))} | {c['new'] if len(str(c['new'])) < 20 else short(str(c['new']))} |" for c in d["cells"]]
    return "\n".join(rows) + "\n\n" + "\n".join(cells)


def dev_table():
    said = json.loads((HERE / "DEV_WORDS.json").read_text(encoding="utf-8"))
    rows = ["| 번호 | 무엇 | 종료 값 | 게이트까지 넣은 시간 | 본 것 |", "|---|---|---|---|---|"]
    index = (EV / "dev/INDEX.jsonl").read_text(encoding="utf-8").splitlines()
    assert sorted(said) == [f"{k:02d}" for k in range(1, len(index) + 1)], "개발 실행마다의 글이 색인과 다르다"
    for k in sorted(said):
        e = read(f"dev/{k}/end.json")
        rows.append(f"| {k} | {said[k][0]} | {e['rc']} | {num(e['total_s'])} s | {said[k][1]} |")
    return "\n".join(rows)


def values():
    rc, told = records()
    assert rc == 0, "\n".join(told)
    facts = json.loads(told[-1])
    told[-1] = json.dumps({k: v for k, v in facts.items() if k != "changed_files"}, ensure_ascii=False, sort_keys=True)      # 바뀐 파일의 수는 커밋이 늘 때마다 달라지므로 보고서에 적지 않는다
    red, green = read("m3/calls/CALLS_RED_A.json"), read("m8/calls/CALLS_GREEN_A.json")
    expect, allow = read("m1/RED_EXPECT.json"), read("m2/calls/ALLOW_A.json")
    kinds = Counter(r["exc_type"] or "통과" for r in expect)
    new = "tests/test_reil_c4a_opts2.py::"
    k1 = lambda calls, mine=None: sum(b["kinds"]["K1"]["reserved"] for n, b in calls["buckets"].items() if mine is None or n.startswith(new) is mine)
    cap = sum(b["limits"]["K1"] for b in allow["allow"].values())
    head = lambda n: read(f"{n}/start.json")["tree"]["head"]
    points = [x for q in sorted((EV / "t2_points").glob("*.json")) for x in json.loads(q.read_text(encoding="utf-8"))["points"]]
    other, end = [x for x in points if x["x_first"] != x["given"]], read("m8/end.json")
    return {"RUNS": run_table(), "CODE": code_table(), "SEAL": seal_table(), "DEV": dev_table(), "FACTS": "\n".join(f"    {x}" for x in told),
            "NAMES": facts["names"], "RED_NAMES": len(expect), "RED_FAILED": facts["red_failed"], "RED_PASSED": kinds["통과"],
            "RED_KINDS": " · ".join(f"{k} {n}" for k, n in kinds.most_common() if k != "통과"), "GREEN_NAMES": facts["green_names"], "GREEN_PHASES": f"{3 * facts['green_names']:,}",
            "GREEN_S": num(end["elapsed_s"], 0), "GREEN_LIMIT": f"{read('m8/start.json')['limit_s']:,}", "GREEN_HEAD": head("m8")[:8], "RED_HEAD": head("m3")[:8], "SEAL_HEAD": head("m5")[:8],
            "K1": f"{k1(green):,}", "K1_CAP": f"{cap:,}", "K1_RED": f"{k1(red):,}", "K1_RED_NEW": k1(red, True), "K1_RED_OLD": k1(red, False), "K1_NEW": k1(green, True), "BLOCKED": sum(v["blocked"] for b in green["buckets"].values() for v in b["kinds"].values()),
            "POINTS": len(points), "DIFFERENT": len(other), "MOVED": sum(any(k != "그대로" for k in x["branch"]) for x in other), "LAST_DIGIT": sum(all(k == "그대로" for k in x["branch"]) for x in other), "DEV_N": facts["dev_runs"], "DEV_S": num(facts["dev_seconds"], 0),
            "MANIFEST": S.sha((BMS / S.SEAL_V2 / "MANIFEST.json").read_bytes()), "OPTIONS": S.sha((BMS / S.SEAL_V2 / "COBYQA_OPTIONS.json").read_bytes()),
            "M1": S.sha((EV / "m1/M1.json").read_bytes()), "JUDGE": S.sha((BMS / "docs/REIL_C4A_JUDGE_DRAFT_v4_20261223.py.txt").read_bytes()), "PROBLEMS": facts["problems"],
            "HAPPENED": (HERE / "HAPPENED.md").read_text(encoding="utf-8").strip()}


def code_diff():
    """바뀐 코드 — 두 창이 대상 커밋만 가지고도 앞뒤를 견줄 수 있게."""
    old = ["test_c4a_callcount", "test_reil_c4_0b2", "test_reil_c4a", "test_reil_c5_pilot", "test_reil_c6_profile"]
    out = git("diff", "--no-ext-diff", "--no-color", C.BASE, "--", *[f"bms-balancing/scripts/{n}.py" for n in SCRIPTS], *[f"bms-balancing/tests/{n}.py" for n in old])
    for a, b in PAIRS:
        r = subprocess.run(["git", "diff", "--no-ext-diff", "--no-color", "--no-index", "--", a, b], cwd=BMS, capture_output=True)
        assert r.returncode == 1, (a, b, r.stderr)
        out += r.stdout
    return out


def main(argv):
    v, text = values(), (HERE / "RESULT.tpl.md").read_text(encoding="utf-8")
    text = text.replace("{{HAPPENED}}", v["HAPPENED"])                     # 그 글 안에도 채울 자리가 있다
    for k in set(re.findall(r"\{\{(\w+)\}\}", text)):
        text = text.replace("{{%s}}" % k, str(v[k]))
    diff = code_diff()
    if argv == ["--write"]:
        DOC.write_text(text, encoding="utf-8")
        (HERE / "CODE.diff").write_bytes(diff)
    same = DOC.is_file() and DOC.read_text(encoding="utf-8") == text and (HERE / "CODE.diff").read_bytes() == diff
    print("보고서가 기록에서 다시 만든 것과", "같다" if same else "다르다", len(text.encode("utf-8")), "B")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
