"""C3c — 다시 붙이기 판독의 truth 444 개와 안 누른 가지 126 개를 푼다 (N0 와 'D_s 만 느린' N4 는 truth 자체가 안 누른 가지라 두 번 풀어 견준다 — 18 개). 설계서 DESIGN_C3_v1.md §4-1 · §4-4 · §7 ② (c) (d) · ③ · ④. 진단 전용 · 인용 금지.
사용: c3c_run.py <큰 출력 폴더> <요약 표 폴더>   — 중단 규칙에 걸리면 rc 3"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c3_ledger as L  # noqa: E402
import c3_protocol as R  # noqa: E402
from c3b_run import dump  # noqa: E402

HEAD = ("id", "group", "app", "soc", "t1", "qb", "D", "body", "fbody", "fr", "rw", "fw", "cancel")
VAL = ("error", "xc", "xhold", "D2", "D10", "Grem", "G", "Grem357", "G357", "Qb", "Qa", "Qb357", "Qa357", "V1", "V2", "V10", "g", "g357", "u357", "li", "time_s")


def main() -> int:
    big, tab = Path(sys.argv[1]), Path(sys.argv[2])
    big.mkdir(parents=True, exist_ok=True)
    t0, ts, fam = time.time(), R.truths(), {}
    for t in ts:
        fam.setdefault(R.front_key(t), []).append(t)
    with Pool(4) as p:
        res = {k: v for d in p.imap_unordered(R.solve_family, sorted(fam.values(), key=len, reverse=True), chunksize=1) for k, v in d.items()}
    un = {k: v for k, v in res.items() if k.endswith("안 누름")}
    rows = [dict({k: t[k] for k in HEAD}, n_ret=len(t["ret"]), **{k: res[t["id"]].get(k) for k in VAL}, ret=json.dumps(res[t["id"]].get("ret"))) for t in ts]
    for r in rows:
        ok = r["error"] is None
        ret = json.loads(r["ret"]) if ok else []
        r["step_mV"] = L.step_mV(r["qb"], r["xc"], ret) if ok else None                     # 다 쉰 계단 (누르기 직전 본체의 실제 조성을 넣음)
        r["G_formula"], r["Grem_formula"] = (L.g_full(ret), L.g_rem(r["app"], ret)) if ok else (None, None)
    with open(big / "c3c_rows.jsonl", "w", encoding="utf-8") as fh:
        for t, r in zip(ts, rows):
            fh.write(json.dumps(dict({k: v for k, v in r.items() if k != "ret"}, ret=res[t["id"]].get("ret"), trace=res[t["id"]].get("trace")), ensure_ascii=False, default=lambda o: o.tolist()) + "\n")
        for k, v in sorted(un.items()):
            fh.write(json.dumps(dict(v, id=k, group="안 누름"), ensure_ascii=False, default=lambda o: o.tolist()) + "\n")
    dump(tab / "c3c_truths.csv", rows)
    dump(tab / "c3c_unpressed.csv", [{k: (id_ if k == "id" else v.get(k)) for k in ("id", "error", "xc", "V1", "V2", "V10", "g", "g357", "Qb", "li")} for id_, v in sorted(un.items())])
    # 중단 규칙
    stops, fails = [], [r["id"] for r in rows if r["error"]]
    ok = [r for r in rows if not r["error"]]
    li = max([r["li"] for r in ok] + [v["li"] for v in un.values()], default=None)
    again = {k: v for k, v in un.items() if v["id"] != k}                                              # 안 누른 가지가 곧 truth 인 것 (N0 · 'D_s 만 느린' N4) — 같은 가지를 따로 두 번 푼 셈이다
    twice = [max(float(np.max(np.abs(np.asarray(res[r["id"]]["trace"][1]) - np.asarray(again[r["id"] + "|안 누름"]["trace"][1])))), abs(r["g"] - again[r["id"] + "|안 누름"]["g"])) for r in ok if r["id"] + "|안 누름" in again]
    dd = [r for r in ok if r["group"] in ("G1", "G2", "G3", "G4") and r["fr"] == 1.0]
    wf, wr = max(dd, key=lambda r: abs(r["G"] - r["G_formula"])), max(dd, key=lambda r: abs(r["Grem"] - r["Grem_formula"]))
    if len(fails) > 0.05 * len(ts):
        stops.append("4")
    if li is None or li > 1e-6:
        stops.append("3")
    if len(again) != 18 or not twice or max(twice) > 1e-9:
        stops.append("2c")
    if abs(wf["G"] - wf["G_formula"]) > 2e-3 or abs(wr["Grem"] - wr["Grem_formula"]) > 2e-3:
        stops.append("2d")
    out = {"truths": len(ts), "unpressed": len(un) - len(again), "solved_twice": len(again), "families": len(fam), "failed": fails, "elapsed_s": round(time.time() - t0, 1), "li_max": li, "check_2c": {"rows": len(twice), "max": max(twice, default=None)},
           "check_2d": {"rows": len(dd), "G": [wf["id"], wf["G"] - wf["G_formula"]], "Grem": [wr["id"], wr["Grem"] - wr["Grem_formula"]]}, "stops": stops}
    (tab / "c3c_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 3 if stops else 0


if __name__ == "__main__":
    sys.exit(main())
