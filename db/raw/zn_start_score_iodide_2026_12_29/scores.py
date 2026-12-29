#!/usr/bin/env python3
"""scores.py — 2 단계에서 DFT 로 넘긴 시작 구조마다, 고를 때 쓴 xTB 점수가 DFT 단일점의 차례와 얼마나 맞나 (종마다).

  python3 scores.py --xtb /절대/xtb --work <풀어 둔 작업 폴더 …> --out scores.csv [--jobs 4]      구조마다 xTB 단일점 넷 → 표
  python3 scores.py --table scores.csv                                                       표만 다시 (계산 없음)

작업 폴더 = zn_collect.py --unpack 이 푼 것 (db/raw/zn_step2a_2026_12_24 · db/raw/zn_step2d_2026_12_28 의 여섯). xTB 는 zn_search.py 가 부르는 것과 같은 판이다.
두 점수: 물의 몫만 다르다 — 고를 때 쓴 것 = g-xTB 기체 + (GFN2 CPCM-X 물 − GFN2 기체) · 견줄 것 = g-xTB 기체 + (GFN2 ALPB 물 − GFN2 기체).
CSV 의 값은 그 종에서 DFT 단일점이 가장 낮은 구조를 0 으로 잡은 eV 다 (종 사이를 견주는 값이 아니다 · 결합 에너지가 아니다).
⛔ 못 하는 것: 넘기지 않은 구조의 DFT 값은 모른다. 48 개는 첫 점수로 이미 추린 것이라 상관이 실제보다 낮게 나올 수 있다 (추린 범위가 좁다).
"""
import argparse
import csv
import glob
import json
import multiprocessing
import os
import re
import sys

EV = 27.211386245988
HOW = {"gx": ["--gxtb"], "g2": ["--gfn", "2"], "g2x": ["--gfn", "2", "--cpcmx", "water"], "g2a": ["--gfn", "2", "--alpb", "water"]}


def repo():
    d = os.path.dirname(os.path.abspath(__file__))
    while not os.path.exists(os.path.join(d, "tools/zn/zn_search.py")):
        if d == "/":
            raise SystemExit("저장소 안에서 부른다")
        d = os.path.dirname(d)
    return d


def one(j):
    xtb, n, tag, q, a, e = j
    import zn_search as Z
    r = [Z.call(xtb, a, q, h) for h in HOW.values()]
    return n, tag, e, [x[0] if x else None for x in r]


def table(rows):
    import statistics as st
    by = {}
    for r in rows:
        by.setdefault(r["species"], []).append((float(r["dft_eV"]), float(r["score_cpcmx_eV"]), float(r["score_alpb_eV"])))
    out = [f"{'종':<14s} {'짝':>3s}   {'상관 CPCM-X':>10s} {'ALPB':>6s}   {'남은 차 CPCM-X':>10s} {'ALPB':>6s}   {'넷이 놓치는 폭 CPCM-X':>14s} {'ALPB':>6s}   DFT 폭 (eV)"]
    for n, v in by.items():
        d, c, a = zip(*v); k = lambda s: sorted(range(len(v)), key=lambda i: s[i])[:4]; res = lambda s: st.pstdev([x - y for x, y in zip(s, d)])
        cor = lambda s: st.correlation(s, d)
        out.append(f"{n:<14s} {len(v):3d}   {cor(c):+10.2f} {cor(a):+6.2f}   {res(c):10.3f} {res(a):6.3f}   {min(d[i] for i in k(c)) - min(d):14.3f} {min(d[i] for i in k(a)) - min(d):6.3f}   {max(d) - min(d):.2f}")
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--xtb"); ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--out"); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--table"); a = ap.parse_args()
    if a.table:
        print("\n".join(table(list(csv.DictReader(open(a.table, encoding="utf-8")))))); return 0
    sys.path.insert(0, os.path.join(repo(), "tools/zn"))
    import zn_search as Z
    todo = []
    for w in a.work:
        for d in sorted(glob.glob(os.path.join(w, "*_sp"))):
            n, tag = re.fullmatch(r"(.+)__(\w+)_sp", os.path.basename(d)).groups(); r = json.load(open(os.path.join(d, "receipt.json"), encoding="utf-8"))
            x = glob.glob(os.path.join(d, "*_start.xyz"))
            if r.get("state") == "done" and r["summary"].get("E") is not None and len(x) == 1:
                at = [(p[0], tuple(map(float, p[1:4]))) for p in (ln.split() for ln in open(x[0], encoding="utf-8").read().split("\n")[2:]) if len(p) >= 4]
                todo.append((os.path.abspath(a.xtb), n, tag, Z.parse_name(n)["q"], at, r["summary"]["E"]))
    got = {}
    with multiprocessing.Pool(a.jobs) as p:
        for n, tag, e, r in p.imap_unordered(one, todo):
            if None not in r:
                got.setdefault(n, []).append((e, tag, r[0] + r[2] - r[1], r[0] + r[3] - r[1]))
    rows = []
    for n in sorted(got):
        v = sorted(got[n]); z = v[0]
        rows += [{"species": n, "tag": t, "dft_eV": f"{(e - z[0]) * EV:.4f}", "score_cpcmx_eV": f"{(c - z[2]) * EV:.4f}", "score_alpb_eV": f"{(s - z[3]) * EV:.4f}"} for e, t, c, s in v]
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(f"구조 {len(rows)} / {len(todo)}"); print("\n".join(table(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
