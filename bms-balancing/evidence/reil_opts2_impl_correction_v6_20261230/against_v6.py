"""2b 구현 요청서 v6 의 정정 — 고친 모형의 답을 요청서 v6 의 모형 (그 근거 폴더에 커밋된 그대로) 의 답과 견준 것. 구현이 아니다.

고친 모형이 지은 기록 (정상 · 받지 않아야 하는 경우) 을 두 판정 함수에 그대로 넣어, 답이나 걸린 확인이 다른 것을 모두 적는다. 거꾸로 v6 의 모형이 지은 정상 기록도 고친 판정 함수에 넣어 본다 — 거기서 거부되는 것은
v6 때 우리가 지어낸 값이 최적화기가 돌려줄 수 없는 수였던 것이다.

usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/against_v6.py"""
import gc
import importlib.util
import marshal
import multiprocessing
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SENT = HERE.parent / "reil_opts2_impl_request_v6_20261228"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


assert (HERE / "loop_v6.py").read_bytes() == (SENT / "loop_v6.py").read_bytes()      # 감시 고리의 모사는 그대로다
WAS = load("judge_model_as_sent", SENT / "judge_model_v6.py")
J = load("judge_model_v6", HERE / "judge_model_v6.py")
RECORDS = [*J.NORMAL, *J.FULL, *range(len(J.EVERY))]
OLD = {**WAS.NORMAL, **WAS.FULL, **{c[0]: c for c in WAS.EVERY}}          # 이름 → v6 의 모형이 짓는 법


def cells(a, b, at=""):
    """두 값에서 다른 칸 — (자리, 옛 값, 새 값)."""
    if type(a) is dict and type(b) is dict:
        return [v for k in sorted({*a, *b}) for v in cells(a.get(k), b.get(k), f"{at}.{k}")]
    if type(a) is list and type(b) is list and len(a) == len(b):
        return [v for i, (x, y) in enumerate(zip(a, b)) for v in cells(x, y, f"{at}[{i}]")]
    return [] if marshal.dumps(a, 2) == marshal.dumps(b, 2) else [(at, a, b)]


def why(theirs, rec):
    """내용이 바뀐 기록의 행에서 무엇이 바뀌었나 → {까닭: 행의 수}. 나머지 파일의 칸은 거기서 계산되는 사본이다."""
    old, by = {r["task_id"]: r for r in WAS.rows_of(theirs)[0]}, Counter()
    for r in J.rows_of(rec)[0]:
        some = [(at, a, b, type(a) is type(b) is float and a == a and b == b and a != b) for at, a, b in cells(old.get(r["task_id"], {}), r)]
        tags = {"돌려준 점의 끝자리": any(num and at.endswith((".x[2]", ".x[3]")) and abs(a - b) < 1e-15 for at, a, b, num in some), "유한하지 않은 평가 2,000 번 → 1,000 번": any(at.endswith(".n_nonfinite") and (a, b) == (2000, 1000) for at, a, b, _ in some),
                "제곱근이 아니던 값": any(num and at.endswith((".value", ".J_V", ".J_D")) and 0 < abs(b / a - 1) < 1e-4 for at, a, b, num in some)}
        by.update([k for k, v in tags.items() if v] or ["다른 행으로"] * any(at.split(".")[1] not in ("t_start", "t_end", "wall") for at, *_ in some))
    return by


def one(what):
    """→ (이름, v6 의 답, 고친 모형의 답, 정상 기록이면 두 모형이 한 확인의 모음, 그 이름이 v6 에도 있고 내용이 바뀌었으면 까닭 — 아니면 None)"""
    if type(what) is str:
        rec, pin, name = (J.FULL if what in J.FULL else J.NORMAL)[what](), J.WHOLE[what], what
    else:
        (rec, pin), name = J.build(J.EVERY[what]), J.EVERY[what][0]
    used, old = (set(), set()), OLD.get(name)
    theirs = None if old is None else WAS.build(old)[0] if type(old) is tuple else old()
    return name, WAS.judge(rec, pin, used=used[0]), J.judge(rec, pin, used=used[1]), used, None if theirs is None or marshal.dumps(theirs, 2) == marshal.dumps(rec, 2) else why(theirs, rec)


def old_normal(name):
    return name, J.judge(WAS.NORMAL[name](), WAS.PIN_SMALL)


def main():
    assert WAS.PIN.keys() == J.PIN.keys() and all(WAS.eq(WAS.PIN[k], J.PIN[k]) for k in J.PIN)
    with multiprocessing.get_context("fork").Pool(J.WORKERS) as pool:
        got = pool.map(one, RECORDS, chunksize=2)
        old = pool.map(old_normal, WAS.NORMAL, chunksize=2)
    before = {c[0]: c[1] for c in WAS.EVERY}
    normal, cases = got[:len(J.NORMAL) + len(J.FULL)], got[len(J.NORMAL) + len(J.FULL):]
    for title, some, known in ((f"정상 기록 {len(normal)}", normal, {*WAS.NORMAL, *WAS.FULL}), (f"받지 않아야 하는 경우 {len(cases)}", cases, set(before))):
        by = Counter((answer(was), answer(now)) for _, was, now, *_ in some)
        print(f"== {title} (v6 에도 있던 이름 {sum(name in known for name, *_ in some)}) — " + " · ".join(f"v6 {a} → 지금 {b} {k}" for (a, b), k in sorted(by.items())))
        odd = [(name, was, now) for name, was, now, *_ in some if name in known and J.show(was) != J.show(now)]
        print(f"  있던 이름 가운데 두 규칙의 답이나 걸린 확인이 다른 것 {len(odd)}")
        for name, was, now in odd:
            print(f"   {name}: v6 {J.show(was)} → {J.show(now)}")
        rebuilt = {name: by for name, *_, by in some if by is not None}
        print(f"  있던 이름 가운데 기록의 내용이 바뀐 것 {len(rebuilt)}: {' · '.join(rebuilt)}")
        print("  바뀐 까닭마다 기록의 수 — " + " · ".join(f"{k} {v}" for k, v in Counter(k for by in rebuilt.values() for k in by).most_common()) + f" · 까닭이 둘인 기록 {sum(len(by) > 1 for by in rebuilt.values())}")
        for name, by in rebuilt.items():
            print(f"   {name}: " + " · ".join(f"{k} (행 {v})" for k, v in by.items()))
        new = [(name, was, now) for name, was, now, *_ in some if name not in known]
        print(f"  새 이름 {len(new)} — " + " · ".join(f"v6 {a} → 지금 {b} {k}" for (a, b), k in sorted(Counter((answer(was), answer(now)) for _, was, now in new).items())))
        for name, was, now in new:
            print(f"   {name}: v6 {J.show(was)} → {J.show(now)}")
    same = [name for name, was, now, *_ in cases if name not in before and J.show(was) == J.show(now)]
    print(f"== 새 경우 가운데 v6 의 규칙으로도 답이 같은 것 {len(same)} — 규칙이 아니라 시험이 없던 것이다: {' · '.join(same)}")
    moved = [(c[0], before[c[0]], c[1]) for c in J.EVERY if c[0] in before and before[c[0]] != c[1]]
    print(f"== v6 의 경우 {len(before)} 는 모두 그 이름으로 남아 있다 {set(before) <= {c[0] for c in J.EVERY}} — 등록한 답이나 먼저 걸리는 확인을 바꾼 것 {len(moved)}")
    for name, a, b in moved:
        print(f"   {name}: {a} → {b}")
    ends = Counter(answer(v) for _, v in old)
    print(f"== v6 의 모형이 지은 정상 기록 {len(old)} 을 고친 판정기에 넣으면 — " + " · ".join(f"{k} {v}" for k, v in sorted(ends.items())))
    for name, v in old:
        if answer(v) == "거부" or answer(v) != answer(WAS.judge(WAS.NORMAL[name](), WAS.PIN_SMALL)):
            print(f"   {name}: {J.show(v)}")
    ours, theirs = (set().union(*(g[3][k] for g in got)) for k in (1, 0))
    print(f"== 확인의 목록 — v6 {len(theirs)} · 고친 모형 {len(ours)} · v6 에만 있는 것 {len(theirs - ours)} · 고친 모형에만 있는 것 {len(ours - theirs)}")
    for v in sorted(theirs ^ ours, key=str):
        print(f"   {'v6' if v in theirs else '고친 모형'} 에만: " + " ".join(str(x) for x in v if x != ""))


def answer(got):
    return next((k for k in ("거부", "보류") if any(v[5] == k for v in got.values())), "받음")


if __name__ == "__main__":
    gc.disable()
    main()
