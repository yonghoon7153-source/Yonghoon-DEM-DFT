"""C3a — 장부 15,552 사례 × 용량 오차 넷 × 1,000 뽑기 (오차와 흩어짐이 다 0 이면 한 번). 설계서 §2 · 읽기 고정 §12-2. 진단 전용 · 인용 금지.
사용: c3a_run.py <큰 표 폴더> <요약 표 폴더>   — 규칙 ②(e) (오차 0 · H1 · H2 의 L3′ · L4 가 참값을 놓침) 에 걸리면 rc 3"""
import csv
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c3_ledger as L  # noqa: E402

NDRAW = 1000
MET = ("false_death", "false_comfort", "contradiction", "width", "lower_pos")
KEY = tuple(L.AXES)


def work(c: dict) -> list[dict]:
    out = []
    for s in L.S_Q:
        o = L.judge_case(c, s, 1 if s == 0 and c["s_cell"] == 0 else NDRAW)
        base = {**{k: c[k] for k in KEY}, "s_Q": s, "bundle": o["bundle"]}
        out += [dict(base, rule=r, **o[r]) for r in ("L3", "L3p", "L4")]
        if o["H3"]:
            out += [dict(base, bundle="H3", rule="L4", **o["H3"]), dict(base, bundle="H3", rule="L3p", **o["L3"])]     # H3: r₀ 를 안 빼므로 L3′ = L3
    return out


def dump(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    big, tab = Path(sys.argv[1]), Path(sys.argv[2])
    big.mkdir(parents=True, exist_ok=True)
    t0, cs = time.time(), L.cases()
    with Pool(4) as p:
        rows = [r for rr in p.imap(work, cs, chunksize=64) for r in rr]
    dump(big / "c3a_cases.csv", rows)
    # 묶음 × 규칙 (판정은 묶음 전체) · 보조로 오차 × 흩어짐마다
    verdict, tb, tn = {}, [], []
    for h in ("H1", "H2", "H3", "H4", "H5"):
        for rule in ("L3", "L3p", "L4"):
            sel = [r for r in rows if r["bundle"] == h and r["rule"] == rule]
            if not sel:
                continue
            v = L.bundle_verdict(sel)
            worst = {m: max(sel, key=lambda r: r[m]) for m in MET[:3]}
            tb.append(dict(bundle=h, rule=rule, n=v["n"], usable=v["usable"], **{f"max_{m}": v[m] for m in MET[:3]},
                           mean_width=sum(r["width"] or 0 for r in sel) / sum(r["width"] is not None for r in sel), mean_lower_pos=sum(r["lower_pos"] for r in sel) / len(sel),
                           **{f"worst_{m}": " · ".join(str(worst[m][k]) for k in KEY + ("s_Q",)) if v[m] > 0 else "" for m in MET[:3]}))
            if rule == "L4":
                verdict[h] = v
            for s in L.S_Q:
                for sc in L.AXES["s_cell"]:
                    q = [r for r in sel if r["s_Q"] == s and r["s_cell"] == sc]
                    vv, wid = L.bundle_verdict(q), [r["width"] for r in q if r["width"] is not None]
                    tn.append(dict(bundle=h, rule=rule, s_Q=s, s_cell=sc, n=vv["n"], usable=vv["usable"], **{f"max_{m}": vv[m] for m in MET[:3]},
                                   over_death=sum(r["false_death"] > L.LIMIT for r in q), over_comfort=sum(r["false_comfort"] > L.LIMIT for r in q), over_contra=sum(r["contradiction"] > L.LIMIT for r in q),
                                   mean_width=sum(wid) / len(wid) if wid else None, mean_lower_pos=sum(r["lower_pos"] for r in q) / len(q)))
    dump(tab / "c3a_bundles.csv", tb)
    dump(tab / "c3a_by_noise.csv", tn)
    # 점 규칙 (오차 · 흩어짐 0)
    zero, tp = [c for c in cs if c["s_cell"] == 0], []
    for a in L.CONTACT:
        for b in L.DEATH:
            q = [L.nominal(c) for c in zero if c["contact"] == a and c["death"] == b]
            tp.append(dict(contact=a, death=b, n=len(q), l1_wrong=sum(map(L.l1_wrong, q)), l2_wrong=sum(map(L.l2_wrong, q))))
    dump(tab / "c3a_points.csv", tp)
    # 규칙 ②(e)
    miss = [r for r in rows if r["s_Q"] == 0 and r["s_cell"] == 0 and r["bundle"] in ("H1", "H2") and r["rule"] in ("L3p", "L4") and (r["false_death"] or r["false_comfort"] or r["contradiction"])]
    out = {"cases": len(cs), "rows": len(rows), "elapsed_s": round(time.time() - t0, 1), "zero_noise_misses_H1_H2": len(miss), "verdict_L4": verdict, "sentences": L.sentences(verdict)}
    (tab / "c3a_summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 3 if miss else 0


if __name__ == "__main__":
    sys.exit(main())
