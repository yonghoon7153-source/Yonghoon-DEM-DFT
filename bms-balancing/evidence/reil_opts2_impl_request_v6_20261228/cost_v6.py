"""2b 구현 요청서 v6 의 계산 근거 9 — 오래 걸릴 시험 여섯의 시간. 구현이 아니다.

판정기 v4 를 부를 자리에 모형의 판정 함수를 넣고, 묶음마다 한 프로세스로 처음부터 끝까지 돌려 잰다 (코어 수만큼 나란히 돈다). 모형이 같은 내용을 다시 계산하지 않는 지름길은 끈다
(`PLAIN` — 판정기 v4 에는 그 지름길이 없다). 판정기 v4 의 시간이 아니라 일의 양을 가늠하는 값이다. 여기 없는 시험의 시간은 들어 있지 않다.

usage (저장소 뿌리에서): python3 -I -B …/cost_v6.py"""
import importlib.util
import multiprocessing
import os
import platform
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def direct(J):
    n = 0
    for name, make in J.NORMAL.items():
        assert J.holds(J.wanted_of(name), J.judge(make()))
        n += 1
    for tag, cases in J.CASES.items():
        for case in cases if "전체 크기" not in tag else ():
            assert J.holds(case[1], J.judge(*J.build(case)))
            n += 1
    whole = J.NORMAL["complete"]()
    for name in J.PARTS:
        for value in (None, {}, [], "글", 0):
            J.judge({k: v for k, v in whole.items() if k != name} if value is None else dict(whole, **{name: value}))
            n += 1
    for make in J.FULL.values():
        assert all(v[0] for v in J.judge(make(), J.PIN).values())
        n += 1
    return n


def far_rows(J):
    """줄인 표 밖의 unit 의 완료 행을 고친 전체 크기의 경우 — 경우마다 바탕 기록의 사본을 고친다."""
    n = 0
    for case in next(cases for tag, cases in J.CASES.items() if "전체 크기" in tag):
        assert J.holds(case[1], J.judge(*J.build(case)))
        n += 1
    return n


def on_the_joined_table(J):
    """wave 일곱인 이은 표로 다시 지은 정상 기록과 경우 — 바탕까지 다시 짓는다."""
    again = [*J.NORMAL, *(i for i, case in enumerate(J.EVERY) if case not in J.PARTIAL_REFUSE + J.WIDE_REFUSE)]
    for job in again:
        J.on_joined(job)
    return len(again)


def fields(J):
    ft = load("field_table_v6")
    seen = ft.paths()
    jobs, late = ft.all_jobs(seen) + ft.all_jobs(ft.paths(ft.HELD_BASES, seen)), ft.late_jobs()
    for _, job in jobs:
        ft.outcome(job)
    for _, job in late:                                                # 줄마다 있는 파일 넷의 뒤쪽 wave — 이은 표에서
        ft.on_joined(job)
    return len(jobs) + len(late)


def facts(J):
    fv, n = load("facts_v6"), 0
    for fact in fv.prepare(fv.facts_of()):                              # 사실 하나의 기록만 들고 있는다 (한 프로세스가 모두 들고 있으면 3 GiB 를 넘는다)
        jobs = fv.for_test([fact])
        assert jobs and all(fv.trial(j) != "받음" for j in jobs)
        n += len(jobs)
    return n


def copies(J):
    cv, n, seen = load("copies_v6"), 0, set()
    for name in cv.BASES:
        for easy, part in enumerate(cv.groups(name)):
            for names, (v, at) in part[2].items():
                if (easy, names) in seen:
                    continue
                seen.add((easy, names))
                for x in names:
                    for p in dict.fromkeys((at[x][0], at[x][-1])):
                        cv.judged(cv.record(name), [p], cv.other(v))
                        n += 1
    return n


PARTS = {"칸 하나씩": fields, "사실의 자리를 일부만": facts, "사본의 자리를 하나씩": copies, "직접 부르기 (정상 · 거부와 보류 · 깨짐 · 전체 크기의 정상)": direct, "이은 표로 다시 (정상 · 거부와 보류)": on_the_joined_table, "줄인 표 밖의 완료 행 (전체 크기)": far_rows}


def one(name):
    t = time.perf_counter()
    J = load("judge_model_v6")
    J.PLAIN = True
    n = PARTS[name](J)
    return name, n, time.perf_counter() - t, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024


def main():
    print(f"파이썬 {platform.python_version()} · 묶음마다 한 프로세스 · 지름길 없이")
    with multiprocessing.get_context("spawn").Pool(min(len(PARTS), os.cpu_count() or 1), maxtasksperchild=1) as pool:
        for name, n, s, mib in pool.imap(one, list(PARTS)):
            print(f"{name}: 기록 {n:,} · {s:.0f} s · 가장 많이 쓴 기억 장치 {mib:,} MiB", flush=True)


if __name__ == "__main__":
    main()
