"""GREEN 의 오래 걸리는 여섯 묶음을 지금 기계에서 표본으로 잰다 — 정정 기록 2 의 모형 (지름길 없이). 묶음마다 차례를 섞어 정해 둔 시간만 돌리고 전체로 늘린다. 저장소의 시험과 구현은 부르지 않는다."""
import importlib.util, multiprocessing, os, random, sys, time
from pathlib import Path
E = Path("/home/user/Yonghoon-DEM-DFT/bms-balancing/evidence/reil_opts2_impl_correction2_v6_20261231"); SPAN = 75.0
REF = {"fields": 2688, "facts": 1339, "copies": 913, "direct": 625, "joined": 1228, "far": 225}      # 2026-12-30 의 cost_v6 (s)
WHOLE = {"fields": 10693, "facts": 6067, "copies": 3335, "direct": 1113, "joined": 972, "far": 105}


def load(n):
    s = importlib.util.spec_from_file_location(n, E / f"{n}.py"); m = sys.modules[n] = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def jobs_of(J, part, rnd):
    """(부르면 기록 몇을 판정하는 일) 을 섞은 차례로."""
    if part == "fields":
        ft = load("field_table_v6"); a, b = ft.all_jobs(ft.paths()), ft.late_jobs()
        todo = [(ft.outcome, j) for _, j in a] + [(ft.on_joined, j) for _, j in b]; rnd.shuffle(todo)
        for name in {j[0] for _, j in a}:                              # 바탕은 먼저 지어 둔다 (전체에서는 한 번씩만 짓는다)
            ft.outcome(next(j for _, j in a if j[0] == name))
        for f, j in todo:
            yield lambda f=f, j=j: (f(j), 1)[1]
    elif part == "facts":
        fv = load("facts_v6"); facts = list(fv.facts_of()); rnd.shuffle(facts)
        for fact in fv.prepare(facts):
            yield lambda fact=fact: len([fv.trial(j) for j in fv.for_test([fact])])
    elif part == "copies":
        cv = load("copies_v6"); names = list(cv.BASES); rnd.shuffle(names)
        for name in names:
            for part2 in cv.groups(name):
                items = list(part2[2].items()); rnd.shuffle(items)
                for ns, (v, at) in items[:4]:
                    yield lambda name=name, v=v, at=at, x=ns[0]: (cv.judged(cv.record(name), [at[x][0]], cv.other(v)), 1)[1]
    elif part == "joined":
        again = [*J.NORMAL, *(i for i, c in enumerate(J.EVERY) if c not in J.PARTIAL_REFUSE + J.WIDE_REFUSE)]; rnd.shuffle(again)
        for j in again:
            yield lambda j=j: (J.on_joined(j), 1)[1]
    else:
        cases = [c for t, cs in J.CASES.items() for c in cs if ("전체 크기" in t) is (part == "far")]; rnd.shuffle(cases)
        for c in cases:
            yield lambda c=c: (J.judge(*J.build(c)), 1)[1]


def one(part):
    J = load("judge_model_v6"); J.PLAIN = True
    n, t0 = 0, None
    for job in jobs_of(J, part, random.Random(7)):
        t0 = time.perf_counter() if t0 is None else t0
        n += job()
        if time.perf_counter() - t0 > SPAN:
            break
    s = time.perf_counter() - t0
    return part, n, s, s / n * WHOLE[part]


if __name__ == "__main__":
    parts = sys.argv[1:] or list(REF)
    with multiprocessing.get_context("spawn").Pool(min(4, os.cpu_count()), maxtasksperchild=1) as pool:
        for part, n, s, whole in pool.imap_unordered(one, parts):
            print(f"{part}: 표본 {n} · {s:.0f} s · 전체로 늘리면 {whole:,.0f} s · 12-30 의 {REF[part]:,} s 의 {whole / REF[part]:.2f} 배", flush=True)
