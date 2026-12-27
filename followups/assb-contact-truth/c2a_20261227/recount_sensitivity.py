"""세는 검산 (recount_c2a3.py count) 이 표의 잘못을 정말 잡는지 — 표 폴더의 사본에서 한 곳씩 바꾸고 어긋남이 잡히는지 본다. 하나라도 놓치면 rc 1. 진단 전용 · 인용 금지.
바꾸는 곳: 공식 표 열셋의 모든 열에서 한 칸씩 · 줄 하나 빠짐 · 줄 하나 겹침 · 열 하나 빠짐, 요약 (summary.json · s11.json) 의 모든 값을 하나씩 · 목록에서 하나 빠짐 · 빈 목록에 하나 더해짐.
사용: python -B recount_sensitivity.py <묶음 폴더> <작업 폴더>"""
import copy
import csv
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if os.environ.get("RECOUNT_SHIM"):                                                                    # 고치기 전 검산을 같은 시험에 거는 길 (RED 기록용)
    sys.path.insert(0, os.environ["RECOUNT_SHIM"])
    import old_count as R  # noqa: E402
else:
    import recount_c2a3 as R  # noqa: E402

TABLES = ["split_width_map.csv", "cells_s0.csv", "cells_s0p375.csv", "cells_s0p5.csv", "cells_s1.csv", "rule5_n0.csv", "rule2b.csv", "crb_ratio.csv", "c1a_cross.csv", "multistart.csv",
          "multistart_map.csv", "two_way.csv", "s11.csv"]
SUMMARIES = ["summary.json", "s11.json"]


def other(v):
    """조금 다른 값 — 수는 0.1 % 또는 1, 참거짓은 반대, 글은 한 글자 더."""
    if v in ("True", "False"):
        return "False" if v == "True" else "True"
    try:
        x = float(v)
    except ValueError:
        return v + "x"
    return str(int(v) + 1) if re.fullmatch(r"-?\d{1,5}", v) else f"{x * 1.001 if x else 1e-3:.6g}"     # 여섯 자리 정수로 적힌 실수에 1 을 더하면 적힌 자릿수보다 작다


def table_mutants(name, rng):
    with open(HERE / "tables" / name, encoding="utf-8") as fh:
        r = list(csv.reader(fh))
    for j, col in enumerate(r[0]):
        q = copy.deepcopy(r)
        i = int(rng.integers(1, len(r)))
        q[i][j] = other(q[i][j])
        yield f"{name} · {col} 한 칸 ({i} 째 줄: {r[i][j]} → {q[i][j]})", q
    i = int(rng.integers(1, len(r)))
    yield f"{name} · {i} 째 줄이 빠짐", r[:i] + r[i + 1:]
    yield f"{name} · {i} 째 줄이 겹침", r + [r[i]]
    j = int(rng.integers(0, len(r[0])))
    yield f"{name} · 열 '{r[0][j]}' 이 빠짐", [x[:j] + x[j + 1:] for x in r]


def leaves(x, path=()):
    """요약의 값 하나하나와 목록 하나하나의 자리."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, (*path, k))
    elif isinstance(x, list):
        yield path, "목록"
        for i, v in enumerate(x):
            yield from leaves(v, (*path, i))
    else:
        yield path, "값"


def summary_mutants(name):
    q0 = json.loads((HERE / "tables" / name).read_text(encoding="utf-8"))
    for path, kind in leaves(q0):
        q = copy.deepcopy(q0)
        at = q
        for k in path[:-1]:
            at = at[k]
        v = at[path[-1]]
        if kind == "목록":
            at[path[-1]] = v[:-1] if v else ["x"]
        elif isinstance(v, bool):
            at[path[-1]] = not v
        elif isinstance(v, int):
            at[path[-1]] = v + 1
        elif isinstance(v, float):
            at[path[-1]] = v * 1.001 if v else 1e-3
        else:
            at[path[-1]] = str(v) + "x"
        yield f"{name} · {' / '.join(map(str, path))} ({kind})", q


def main():
    M, work, rng = R.load(sys.argv[1]), Path(sys.argv[2]), np.random.default_rng(20261227)
    work.mkdir(parents=True, exist_ok=True)
    for f in (HERE / "tables").iterdir():                                                             # 바꾸지 않는 표는 원본을 가리킨다
        if f.name.startswith("recount_"):                                                             # 검산이 쓰는 파일은 잇지 않는다 (원본에 쓰게 된다)
            continue
        p = work / f.name
        p.unlink(missing_ok=True)
        p.symlink_to(f)
    base = R.compare(M, work)[1]
    print(f"바꾸지 않은 표: {'어긋남 없음' if base else '**어긋남**'}", flush=True)
    n, missed, by = 0, [], {}
    for name, gen in [(t, table_mutants(t, rng)) for t in TABLES] + [(t, summary_mutants(t)) for t in SUMMARIES]:
        p = work / name
        by[name] = [0, 0]
        for what, q in gen:
            p.unlink()
            if name.endswith(".csv"):
                with open(p, "w", newline="", encoding="utf-8") as fh:
                    csv.writer(fh).writerows(q)
            else:
                p.write_text(json.dumps(q, ensure_ascii=False), encoding="utf-8")
            ok = R.compare(M, work, only=name)[1]
            n += 1
            by[name][0] += 1
            by[name][1] += not ok
            if ok:
                missed.append(what)
        p.unlink()
        p.symlink_to(HERE / "tables" / name)
        print(f"{name}: 바꾼 것 {by[name][0]} · 잡음 {by[name][1]}", flush=True)
    for m in missed[:60]:
        print("놓침 ·", m)
    print(f"바꾼 표 {n} 개 가운데 {n - len(missed)} 개 잡음 · 그대로인 표는 {'통과' if base else '**실패**'}")
    return 0 if base and not missed else 1


if __name__ == "__main__":
    sys.exit(main())
