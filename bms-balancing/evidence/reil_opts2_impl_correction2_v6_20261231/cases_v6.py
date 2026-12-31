"""2b 구현 요청서 v6 의 계산 근거 8 — 거부 · 보류 경우의 목록. 구현이 아니다 (judge_model_v6.py 의 경우를 그대로 읽어 적는다).

경우마다 바탕 기록과 바꾼 칸을 글로 옮겨 적지 않고, 바꾸기 앞뒤의 두 기록을 견주어 다른 칸을 모두 적는다. 파일의 sha256 을 적은 칸
(END_RECORD.records_before_end.files 등) 은 그 뒤에 맞추므로 여기 없다. '다시 지음' 은 실행 하나를 그 꼴로 처음부터 지은 것이라 견줄 바탕이 없다 — 행의 상태나 미실행의 결정이
바뀌면 셈 · unit 의 판정 · 유효성 · 인계까지 실행기의 규칙대로 따라 바뀐 기록이다.

맨 뒤는 같은 기록들에 현행 판정기 (docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt) 의 항목 가운데 기록만으로 정해지는 스물셋을 대 본 것이다. 판정기를 부르지 않고
그 식을 글에서 옮겨 적었다. 폴더 시험은 '나머지 항목은 모두 참' 을 단언하므로, 폴더로 보는 경우에서는 스물셋이 모두 참이어야 한다.

usage (저장소 뿌리에서): python3 -I -B …/cases_v6.py"""
import gc
import importlib.util
import multiprocessing
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


J = load("judge_model_v6")
F = load("facts_v6")
GROUPS = tuple(J.CASES.items())                                        # 맨 앞의 묶음만 폴더의 사본으로도 본다


def task_of(rec, path):
    """그 칸이 행의 것이면 작업 번호 · 감시 줄이면 wave · 이름에 unit 이 있으면 그 unit · 아니면 None."""
    if path[0] == "STORE_A" and path[1] == "phase_a" and len(path) > 3:
        return f"작업 {rec['STORE_A']['phase_a'][path[2]][path[3]]['task_id']}"
    if path[0] == "ROWS_A" and path[1] == "rows" and len(path) > 2:
        return f"작업 {rec['ROWS_A']['rows'][path[2]]['task_id']}"
    if path[0] == "SUPERVISOR_A":
        return f"wave {rec['SUPERVISOR_A'][path[1]]['wave']}" if len(path) > 1 else None
    return next((k for k in path if k in J.UNITS), None)


def spots(base, rec):
    """→ {파일: {칸의 이름: [자리]}} — 바꾸기 앞뒤에서 다른 칸 전부. 행의 칸은 두 파일의 이름을 같게 줄인다."""
    out = {}
    for f in ("mat",) + J.PARTS:
        for path, _, _ in F.diff(base[f], rec[f], (f,)):
            name = ".".join(map(str, path[1:])) if f == "mat" else F.pattern(path)[len(f):].lstrip(".") or "(파일 전체)"
            name = name.replace("phase_a.<unit>[].", "행의 ").replace("rows[].", "행의 ")
            out.setdefault("재료" if f == "mat" else f, {}).setdefault(name, []).append(task_of(base, path))
    return out


def told(names):
    """칸들을 같은 자리끼리 묶어 적는다."""
    by = {}
    for name, where in names.items():
        some = [w for w in dict.fromkeys(where) if w]
        at = "" if not some else " · ".join(some) if len(some) <= 3 else f"{some[0]} … {some[-1]} 의 {len(some)} 곳"
        by.setdefault(at, []).append(name + (f" ×{len(where)}" if len(where) > max(1, len(some)) else ""))
    return " / ".join((f"[{at}] " if at else "") + " · ".join(ns) for at, ns in by.items())


def one(case):
    name, want, base, _ = case
    rec, pin = J.build(case)
    what = " · ".join(f"{'시작점' if k == 'start_match' else '옵션'} " + ("보류 " + " + ".join(f"{no} {check}" + f" ({where})" * bool(where) for no, check, where in w) if type(w[0]) is tuple else f"거부 {w[0]} {w[1]}" + (f" ({w[2]})" if w[2:] and w[2] else ""))
                      for k, w in want.items())
    lines = [f"{name} — {what} — 바탕 {base or '다시 지음'}" + (" — 판정기의 고정값 둘도 바꾼 봉인에 맞춤" if pin not in (J.PIN_SMALL, J.PIN) else "")]
    if base is not None:
        by = {}
        for f, names in spots((J.FULL if base in J.FULL else J.NORMAL)[base](), rec).items():
            by.setdefault(told(names), []).append(f)
        assert by, name
        lines += [f"   {' · '.join(fs)}: {text}" for text, fs in by.items()]
    return "\n".join(lines)


def deep(doc, key):
    """그 키의 값 전부 — 어느 깊이에 있든 (판정기 v3 의 deep_values)."""
    if isinstance(doc, dict):
        return [v for k, v in doc.items() if k == key] + [x for v in doc.values() for x in deep(v, key)]
    return [x for v in doc for x in deep(v, key)] if isinstance(doc, list) else []


def current_items(rec):
    """현행 항목 가운데 기록만으로 정해지는 것 → {이름: 참 · 거짓} (판정기 v3 :422–:607 의 식)."""
    end, meta, pc, lines, ri, counts, warn = (rec[k] for k in ("END_RECORD", "META", "PRECHECK", "SUPERVISOR_A", "ROW_INTEGRITY_A", "COUNTS", "WARNINGS"))
    child, post, size, val, ho, stage = meta["child"], meta["postcheck"], meta["check4"], end["validity"], end["handoff"], meta["stage"]
    plan, seen = counts["plan_counts"]["phase_a"], end["counts_for_validity"]
    called = [x for x in lines if x["supervise_called"] is True]
    sections = deep(rec["HEADER"], "section_sha256") + deep(rec["IDENTITY"], "section_sha256") + [pc["approval"]["section_sha256"]]
    p4 = {q["unit"] for x in lines if type(x["post_checks"]) is list for q in x["post_checks"] if q["check"] == "P4"}
    p5 = {u: v["p5"] for x in lines for u, v in x["units"].items()}
    ours = sorted(u for u in ho["units"] if ri["units"].get(u, {}).get("integrity_ok") is True and u not in p4 and p5.get(u) == "WITHIN_900")
    heads = [meta["records"][k]["out"] for k in ("head_start", "head_end")]
    whole = {"unaccounted_units": [], "unaccounted_runs": 0, "row_count_mismatch": 0}
    return {
        "meta.stage": stage["complete"] is True and len(stage["terms"]) == 6 and all(v is True for v in stage["terms"].values()),
        "meta.precheck_ok": meta["precheck_ok"] is True, "meta.postcheck": post["ok"] is True and post["problems"] == [],
        "meta.errors": meta["errors"] == [] and meta["first_error"] is None, "meta.child_started": child["started"] is True and meta["launched"] is True,
        "meta.child_rc": child["rc"] == 0 and child["timed_out"] is False, "meta.child_group_empty": child["group"]["status"] == "empty",
        "meta.child_deadline": child["deadline_hit"] is False, "meta.child_errors": child["errors"] == [], "meta.head_unchanged": len(heads[0]) == 40 and heads[0] == heads[1],
        "phase_a.run_files": ("SUPERVISOR_A" in rec) and (end["waves"] == 0 or lines != []),
        "phase_a.counts": counts["identities"] == {"units": True, "runs": True} and J.eq({k: plan[k] for k in whole}, whole)
        and J.eq({k: seen[k] for k in whole}, whole) and seen["plan_units_missing_from_store"] == [],
        "phase_a.row_integrity": ri["ok"] is True and all(v["integrity_ok"] is True and v["structural"] == [] for v in ri["units"].values()),
        "phase_a.store_a": end["store_publish"]["ok"] is True and end["store_publish"]["sha256"] == end["records_before_end"]["files"]["STORE_A.json"],
        "phase_a.warnings": len(warn["keys"]) <= 50 and type(warn["keys_overflow"]) is int and warn["keys_overflow"] >= 0,
        "phase_a.supervisor_lines": len(lines) == end["waves"],
        "phase_a.cleanup": all(type(x["supervise_called"]) is bool for x in lines) and all(x.get("owned_alive_after") == 0 and x.get("drain_ok") is True for x in called),
        "phase_a.approval_binding": pc["ok"] is True and pc["approval_problems"] == [],
        "phase_a.validity_separate": type(val["valid"]) is bool and type(val["reasons"]) is list and "experiment" in end,
        "phase_a.post_checks": all(type(x["post_checks"]) is list and all(q["check"] in J.CHECKS for q in x["post_checks"]) for x in lines),
        "phase_a.check4": size["ok"] is True and type(size["bytes"]) is int and size["limit"] == 2 ** 30 and size["bytes"] <= 2 ** 30,
        "phase_a.section_unchanged": len(set(sections)) == 1,
        "phase_a.handoff": not set(ho["units"]) & set(ho["excluded"]) and (val["valid"] is True or ho["units"] == []) and ours == sorted(ho["units"]) and meta["handoff_allowed"] is True}


def false_items(at):
    head, i = at
    rec = J.NORMAL[i]() if head is None else J.build(dict(GROUPS)[head][i])[0]
    got = current_items(rec)
    return len(got), [k for k, ok in got.items() if not ok]


def main():
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        for head, cases in GROUPS:
            print(f"== {head} {len(cases)}")
            print("\n".join(pool.map(nth, [(head, i) for i in range(len(cases))])))
        print(f"모두 {sum(len(c) for _, c in GROUPS)}")
        print("== 같은 기록에서 현행 항목")
        rows = [(None, name) for name in J.NORMAL] + [(head, i) for head, cases in GROUPS for i in range(len(cases))]
        got = dict(zip(rows, pool.map(false_items, rows)))
    size = {n for n, _ in got.values()}
    assert len(size) == 1
    in_folder = [(None, name) for name in J.FOLDER_ACCEPT] + [(GROUPS[0][0], i) for i in range(len(GROUPS[0][1]))]
    assert not [at for at in in_folder if got[at][1]]
    print(f"기록만으로 정해지는 항목 {size.pop()} — 폴더로 보는 정상 {len(J.FOLDER_ACCEPT)} 과 받지 않는 것 {len(GROUPS[0][1])} 에서 모두 참")
    print("나머지에서 거짓인 항목이 있는 것:")
    for (head, i), (_, bad) in got.items():
        if bad:
            print(f"   {'정상 ' + i if head is None else '받지 않는 것 ' + dict(GROUPS)[head][i][0]}: {' · '.join(bad)}")


def nth(at):
    return one(dict(GROUPS)[at[0]][at[1]])


if __name__ == "__main__":
    gc.disable()
    main()
