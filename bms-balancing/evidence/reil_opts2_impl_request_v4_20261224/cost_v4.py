"""2b 구현 요청서 v4 의 계산 근거 6 — 오래 걸릴 시험 셋의 시간. 구현이 아니다.

판정기 v4 를 부를 자리에 모형의 판정 함수를 넣고, 묶음마다 한 프로세스로 처음부터 끝까지 돌려 잰다 (세 묶음은 나란히 돈다). 판정기 v4 의 시간이 아니라 일의 양을
가늠하는 값이다.

usage (저장소 뿌리에서): python3 -I -B …/cost_v4.py"""
import importlib.util
import multiprocessing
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
    for make in J.NORMAL.values():
        assert all(v[0] for v in J.judge(make()).values())
        n += 1
    for case in J.FOLDER_REFUSE + J.DIRECT_REFUSE + J.MORE_REFUSE:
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


def fields(J):
    ft = load("field_table_v4")
    jobs = ft.all_jobs(ft.paths())
    for _, job in jobs:
        ft.outcome(job)
    return len(jobs)


def facts(J):
    fv, n = load("facts_v4"), 0
    pairs, pinned = fv.PAIRS, fv.PINNED
    for one in pairs + pinned:                                          # 사실 하나의 기록만 들고 있는다 (모두 들고 있으면 3 GiB 를 넘는다)
        fv.PAIRS, fv.PINNED = [x for x in pairs if x is one], [x for x in pinned if x is one]
        fv.STATE.clear()
        fv.prepare()
        jobs = fv.for_test()
        assert jobs and all(fv.trial(j) != "받아들임" for j in jobs)
        n += len(jobs)
    return n


PARTS = {"직접 부르기 (정상 · 거부 · 깨짐 · 전체 크기)": direct, "칸 하나씩": fields, "사실의 자리를 일부만": facts}


def one(name):
    t = time.perf_counter()
    n = PARTS[name](load("judge_model_v4"))
    return name, n, time.perf_counter() - t, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024


def main():
    print(f"파이썬 {platform.python_version()} · 묶음마다 한 프로세스")
    with multiprocessing.get_context("spawn").Pool(len(PARTS), maxtasksperchild=1) as pool:
        for name, n, s, mib in pool.imap(one, list(PARTS)):
            print(f"{name}: 기록 {n:,} · {s:.0f} s · 가장 많이 쓴 기억 장치 {mib:,} MiB", flush=True)


if __name__ == "__main__":
    main()
