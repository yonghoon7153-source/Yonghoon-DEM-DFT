"""C3c — 판정. c3c_run.py 가 남긴 줄을 읽어 (접근 × SOC × 잡음 묶음) 열여덟 칸을 판정한다. 설계서 DESIGN_C3_v1.md §4-5 – §4-8 · 읽기 §12-2 의 19–23. 진단 전용 · 인용 금지.
사용: c3c_judge_run.py <c3c_rows.jsonl> <요약 표 폴더> [판정에서 뺄 id 를 한 줄에 하나씩 적은 파일]"""
import json
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c3_judge as J  # noqa: E402
import c3_ledger as L  # noqa: E402
import c3_protocol as R  # noqa: E402
from c3b_run import dump  # noqa: E402

COMBOS = ((10, 10), (10, 2), (2, 10), (2, 2))                    # 첫째가 주 판독 · 나머지는 보조
# 설계서 §4-8 의 예측 (낙관 · 보통 · 비관)
PRED = {("chg", "0.8"): ((100, 100, 100), (1e-6,) * 3), ("chg", "0.5"): ((10, 30, 30), (1e-6,) * 3), ("chg", "0.2"): ((10, 10, 10), (1e-6,) * 3),
        ("dis", "0.8"): ((3, 3, 10), (1e-2, 1e-3, 1e-3)), ("dis", "0.5"): ((10, 10, 30), (1e-4,) * 3), ("dis", "0.2"): ((30, 30, 100), (1e-6,) * 3)}
PRED_READ = {("chg", "0.8", "낙관"), ("chg", "0.8", "보통"), ("chg", "0.5", "보통"), ("chg", "0.5", "비관"), ("dis", "0.2", "낙관"), ("dis", "0.2", "보통")}
KEEP = ("app", "soc", "noise", "t1", "t2", "status", "readable", "rule1a", "r_P", "f_P", "r_star", "r_star_solved", "rung2", "rung3", "rung4")


def solved_or_none(app, g, nz, t2):
    """한 몫 (0.05) 만 있는 truth 의 푼 값 — 도달 비율이 몫에 따라 바뀌지 않는다고 놓는다"""
    ret = g["ret"]
    return J.r_star_solved(app, g["xc"], g["qb"], {L.g_full(ret): J._D(g, t2) / L.step_mV(g["qb"], g["xc"], ret)}, nz, t2)


def one(job):
    """접근 × SOC 하나 — 잡음 묶음 셋 × 읽는 때 넷"""
    app, soc, good, need_all, exclude = job
    cells, rate, slow, det, off, cover = [], [], [], [], [], []
    for nz in J.NOISE:
        for t1, t2 in COMBOS:
            sel = [r for r in good if r["t1"] == t1]
            c = J.judge_cell(good, app, soc, nz, need_all[t1], t1, t2, exclude)
            cells.append(dict({k: c[k] for k in KEEP}, missing=" ".join(c["missing"]), fail_a=" ".join(c["fail_a"]), max_rung2=max(c["rates2"].values(), default=None), max_rung2_id=max(c["rates2"], key=c["rates2"].get, default=None),
                              min_cover=min((v["cover"] for v in c["cover"].values() if v), default=None), n_cover=sum(1 for v in c["cover"].values() if v)))
            for r in sel:
                true, s = J.claim_is_true(r), J.SIGN[app]
                push = s * (-1 if true else 1)
                rate.append(dict(id=r["id"], group=r["group"], app=app, soc=soc, noise=nz, t1=t1, t2=t2, claim_true=true, D=J._D(r, t2), G=r["G"], p_drawn=J.rate_row(r, nz, t2), p_closed=J.p_claim(app, J._D(r, t2), r["G"], r["xc"], r["qb"], nz, t2, push),
                                 p2_drawn=J.rate2_row(r, nz, t2)))
            for r in (r for r in sel if r["group"] in ("N2", "N3")):
                slow.append(dict(id=r["id"], group=r["group"], app=app, soc=soc, noise=nz, t1=t1, t2=t2, rw=r["rw"], fw=r["fw"], D=J._D(r, t2), toward_claim=J.SIGN[app] * J._D(r, t2) > 0, p_false=J.rate_row(r, nz, t2), x_hold=r["xhold"], xc=r["xc"],
                                 lagged=J.lagged(app, r["xhold"], r["xc"]), w_flip=J.w_flip(app, r["xhold"], r["xc"], nz, t2)))
            for fr in (1.0, 0.1):
                g = [r for r in sel if r["group"] == "G1" and r["fr"] == fr and J.claim_is_true(r)]
                if len(g) < 4:                                   # 풀리지 않은 줄이 있으면 검출 한계를 적지 않는다
                    continue
                d = {L.g_full(r["ret"]): J.rate_row(r, nz, t2) for r in g}
                reach = {L.g_full(r["ret"]): J._D(r, t2) / L.step_mV(r["qb"], r["xc"], r["ret"]) for r in g}
                det.append(dict(kind=f"G1 f_r {fr:g}", app=app, soc=soc, noise=nz, t1=t1, t2=t2, r_star_grid=J.r_star_grid(d), r_star_solved=J.r_star_solved(app, g[0]["xc"], g[0]["qb"], reach, nz, t2), reach_at_0_05=reach[0.05], p_at_0_05=d[0.05]))
            for r in (r for r in sel if r["group"] in ("G5", "G6") and J.claim_is_true(r)):
                det.append(dict(kind=r["id"].split("|", 4)[0] + " " + " ".join(r["id"].split("|")[4:]), app=app, soc=soc, noise=nz, t1=t1, t2=t2, r_star_grid=None, r_star_solved=solved_or_none(app, r, nz, t2),
                                reach_at_0_05=J._D(r, t2) / L.step_mV(r["qb"], r["xc"], r["ret"]), p_at_0_05=J.rate_row(r, nz, t2)))
            n0 = next((r for r in sel if r["group"] == "N0"), None)
            if (t1, t2) == (10, 10) and n0:
                s = J.SIGN[app]
                for mv in (5.0, 10.0):                            # 가정 밖의 어긋남 (규칙 4 의 확인용)
                    off.append(dict(app=app, soc=soc, noise=nz, offset_mV=mv, p_drawn=J.rate(app, n0["D10"] + s * mv, n0["G"], n0["xc"], n0["qb"], nz, t2, 0, n0["id"] + f"|어긋남{mv:g}"), p_closed=J.p_claim(app, n0["D10"], n0["G"], n0["xc"], n0["qb"], nz, t2, s, delta=mv)))
            if (t1, t2) == (10, 10):
                cover += [dict(id=i, app=app, soc=soc, noise=nz, n=v and v["n"], cover=v and v["cover"], side=v and v["side"]) for i, v in c["cover"].items()]
    return cells, rate, slow, det, off, cover


def main() -> int:
    src, tab = Path(sys.argv[1]), Path(sys.argv[2])
    exclude = set(Path(sys.argv[3]).read_text(encoding="utf-8").split("\n")) - {""} if len(sys.argv) > 3 else set()
    rows = [r for r in map(json.loads, src.read_text(encoding="utf-8").splitlines()) if r["group"] != "안 누름"]
    ts = R.truths()
    here = lambda q, a, s: (q["app"], q["soc"]) == (a, s)
    jobs = [(a, s, [{k: v for k, v in r.items() if k != "trace"} for r in rows if here(r, a, s) and not r["error"]], {t1: [t["id"] for t in ts if here(t, a, s) and t["t1"] == t1] for t1 in (2, 10)}, exclude) for a in R.APPS for s in R.SOCS]
    with Pool(4) as p:
        parts = p.map(one, jobs, chunksize=1)
    cells, rate, slow, det, off, cover = ([x for q in parts for x in q[i]] for i in range(6))
    for nm, r in (("cells", cells), ("rates", rate), ("slow", slow), ("detect", det), ("offset", off), ("cover", cover)):
        dump(tab / f"c3c_{nm}.csv", r)
    main_ = [c for c in cells if (c["t1"], c["t2"]) == (10, 10)]
    cmp_ = []
    for c in main_:
        i, (pr, pf) = list(J.NOISE).index(c["noise"]), PRED[c["app"], c["soc"]]
        cmp_.append(dict(app=c["app"], soc=c["soc"], noise=c["noise"], r_P=c["r_P"], r_P_pred=pr[i], f_P=c["f_P"], f_P_pred=pf[i], readable=c["readable"], readable_pred=(c["app"], c["soc"], c["noise"]) in PRED_READ))
    dump(tab / "c3c_against_prediction.csv", cmp_)
    out = {"excluded": sorted(exclude), "main": {"cells": len(main_), "status": dict(Counter(c["status"] for c in main_)), "readable": [[c["app"], c["soc"], c["noise"], c["r_P"]] for c in main_ if c["readable"]], "rung2": sum(c["rung2"] for c in main_), "rung3": sum(c["rung3"] for c in main_), "rung4": sum(c["rung4"] for c in main_)},
           "readable_by_combo": {f"t1 {a} t2 {b}": sum(c["readable"] for c in cells if (c["t1"], c["t2"]) == (a, b)) for a, b in COMBOS},
           "worst_drawn_minus_closed": max((abs(r["p_drawn"] - r["p_closed"]) for r in rate), default=None)}
    (tab / "c3c_judge_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
