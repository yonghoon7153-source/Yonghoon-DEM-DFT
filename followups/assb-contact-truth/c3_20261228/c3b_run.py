"""C3b — 느린 입자 지도 186 회. 설계서 DESIGN_C3_v1.md §3 · §7 ② (a) (b) · ③ · ④ · 읽기 §12-2 의 9–12. 진단 전용 · 인용 금지.
사용: c3b_run.py <큰 출력 폴더> <요약 표 폴더>   — 중단 규칙에 걸리면 rc 3 (표는 그대로 남긴다)"""
import csv
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c3_protocol as R  # noqa: E402

V_CMP, W0 = 3.5, 0.1
LEVELS = (0.05, 0.5, 0.95)
SLOWER = {"rw": R.RW, "fw": tuple(v for v in R.FW if 0 < v < 1)}   # 덜 느린 것부터. f_w 1 (= 본체) 과 0 (= 끊김) 은 자리를 찾는 데 쓰지 않는다
# 설계서 §3-4 의 예측 (100 을 넘는 칸은 100 으로 적힌 그대로)
PRED = {"O1": (19, 58, 88, 100, 100, 100, 9, 22, 45, 74, 100, 100), "O2": (9, 44, 82, 100, 100, 100, 9, 21, 41, 68, 98, 100), "O3": (4, 32, 75, 99, 100, 100, 9, 21, 38, 64, 95, 100),
        "O4": (3, 24, 66, 94, 100, 100, 9, 21, 35, 59, 92, 100), "O5": (4, 37, 78, 99, 100, 100, 9, 21, 38, 64, 95, 100), "O6": (3, 21, 63, 93, 100, 100, 9, 21, 38, 64, 95, 100),
        "O7": (3, 18, 74, 100, 100, 100, 9, 21, 34, 53, 87, 100), "O8": (3, 18, 53, 83, 94, 98, 9, 21, 33, 45, 65, 88), "O9": (15, 50, 86, 100, 100, 100, 13, 25, 44, 74, 100, 100),
        "O10": (3, 18, 53, 83, 94, 98, 9, 21, 33, 45, 66, 94), "O11": (0, 11, 39, 83, 100, 100, 6, 18, 33, 56, 89, 100), "O12": (0, 0, 0, 30, 69, 91, 0, 4, 17, 29, 41, 60)}


def dump(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else [])
        w.writeheader()
        w.writerows(rows)


def same_time_dv(a, b) -> tuple[float, int]:
    """구간마다 같은 시각끼리의 최대 전압 차 (둘 다 3.5 V 이상 · 구간 끝처럼 시각이 다른 점은 뺀다)"""
    worst, n = 0.0, 0
    for (ta, va), (tb, vb) in zip(a, b):
        ib = {float(t): k for k, t in enumerate(tb)}
        for i, t in enumerate(ta):
            k = ib.get(float(t))
            if k is not None and va[i] >= V_CMP and vb[k] >= V_CMP:
                worst, n = max(worst, abs(float(va[i]) - float(vb[k]))), n + 1
    return worst, n


def main() -> int:
    big, tab = Path(sys.argv[1]), Path(sys.argv[2])
    big.mkdir(parents=True, exist_ok=True)
    t0, runs = time.time(), R.b_runs()
    with Pool(4) as p:
        res = {r["id"]: r for r in p.imap_unordered(R.b_solve, sorted(runs, key=lambda r: r["op"] in ("O11", "O12", "O4"), reverse=True), chunksize=1)}
    with open(big / "c3b_runs.jsonl", "w", encoding="utf-8") as fh:
        for r in runs:
            fh.write(json.dumps(res[r["id"]], ensure_ascii=False, default=lambda o: o.tolist()) + "\n")
    find = lambda op, w, kind, v, scale=1.0: next(res[r["id"]] for r in runs if (r["op"], r["w"], r["kind"], r["value"]) == (op, w, kind, v) and abs(r["scale"] - scale) < 1e-12)
    ref = {op: find(op, W0, "fw", 1.0) for op in R.OPS}
    cyc, M = [], {}
    for r in runs:
        a = res[r["id"]]
        head = {k: r[k] for k in ("id", "op", "w", "kind", "value", "scale")}
        if a["error"]:
            cyc.append(dict(head, cycle=None, Qc=None, Qd=None, CE=None, cv_share=None, end_cur=None, end_cur_chg=None, x_slow=None, x_body=None, M=None, M_over_w=None, li=None, error=a["error"]))
            continue
        for k, c in enumerate(a["cycles"]):
            m = None if r["w"] == 0 or ref[r["op"]]["error"] else 1 - c["Qd"] / ref[r["op"]]["cycles"][k]["Qd"]
            M[r["id"], k + 1] = m
            cyc.append(dict(head, cycle=k + 1, **{x: c[x] for x in ("Qc", "Qd", "CE", "cv_share", "end_cur", "end_cur_chg", "x_slow", "x_body")}, M=m, M_over_w=None if m is None else m / r["w"], li=a["li"], error=None))
    dump(tab / "c3b_cycles.csv", cyc)
    name = {(r["op"], r["w"], r["kind"], r["value"]): r["id"] for r in runs if r["scale"] == 1.0}
    mw = lambda op, w, kind, v, k=3: None if (name[op, w, kind, v], k) not in M else M[name[op, w, kind, v], k] / w
    rows = []
    for op in R.OPS:
        for i, (kind, v) in enumerate([("rw", v) for v in SLOWER["rw"]] + [("fw", v) for v in SLOWER["fw"]]):
            m = [mw(op, W0, kind, v, k) for k in (1, 2, 3)]
            rows.append(dict(op=op, kind=kind, value=v, M_over_w_1=m[0], M_over_w_2=m[1], M_over_w_3=m[2], predicted=PRED[op][i] / 100, diff=None if m[2] is None else m[2] - PRED[op][i] / 100,
                             M_over_w_3_w02=mw(op, 0.2, kind, v) if (op, 0.2, kind, v) in name else None))
    dump(tab / "c3b_map.csv", rows)
    cross = []
    for op in R.OPS:
        for kind, vals in SLOWER.items():
            for k in (1, 2, 3):
                m = [mw(op, W0, kind, v, k) for v in vals]
                for lv in LEVELS:
                    lo, hi = (None, None) if None in m else R.crossing(vals, m, lv)
                    cross.append(dict(op=op, kind=kind, cycle=k, level=lv, less_slow=lo, slower=hi, undecided=None in m))
    dump(tab / "c3b_crossings.csv", cross)
    # 중단 규칙
    stops, chk = [], {"2a": [], "2b": []}
    fails = [r["id"] for r in runs if res[r["id"]]["error"]]
    if len(fails) > 0.05 * len(runs):
        stops.append("4")
    li = max([res[r["id"]]["li"] for r in runs if not res[r["id"]]["error"]], default=None)
    if li is None or li > 1e-6:
        stops.append("3")
    for op in R.CHECK_OPS:
        a, n1, z, n9 = ref[op], find(op, 0.0, "none", None), find(op, W0, "fw", 0.0), find(op, 0.0, "none", None, 1 / 0.9)
        if any(x["error"] for x in (a, n1, z, n9)):
            chk["2a"].append(dict(op=op, error=True)), chk["2b"].append(dict(op=op, error=True)), stops.append("2")
            continue
        da = max(abs(x[q] - y[q]) for x, y in zip(a["cycles"], n1["cycles"]) for q in ("Qc", "Qd"))
        db = max(abs(x[q] - 0.9 * y[q]) for x, y in zip(z["cycles"], n9["cycles"]) for q in ("Qc", "Qd"))
        dv, n = same_time_dv(z["trace"], n9["trace"])
        chk["2a"].append(dict(op=op, dQ=da)), chk["2b"].append(dict(op=op, dQ=db, dV=dv, points=n))
        if da > 1e-6:
            stops.append("2a")
        if db > 1e-6 or dv > 1e-6 or n < 100:
            stops.append("2b")
    d = [r for r in rows if r["diff"] is not None]
    capped = [min(max(r["M_over_w_3"], 0), 1) - r["predicted"] for r in d]
    out = {"runs": len(runs), "failed": fails, "elapsed_s": round(time.time() - t0, 1), "li_max": li, "check_2a": chk["2a"], "check_2b": chk["2b"], "stops": sorted(set(stops)),
           "prediction_max_abs_diff_pp": {k: 100 * max((abs(x) for x, r in zip(capped, d) if r["kind"] == k), default=0) for k in ("rw", "fw")}}
    (tab / "c3b_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 3 if stops else 0


if __name__ == "__main__":
    sys.exit(main())
